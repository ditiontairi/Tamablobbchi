import taichi as ti
import numpy as np
import random
from noise import pnoise2

# ---------- INITIALISATION FENETRE + GRILLES ET VARIABLES -----------------

# GPU et calculs
ti.init(arch=ti.cuda, device_memory_GB=16)

# Systeme
res = (700, 700)
gui = ti.GUI("PHYSARUM", res=res)
img = np.zeros((res[1], res[0], 3)) # Grille de taille res^2


speed_iteration = gui.slider('Iteration Speed', 2, 10, step=1)
view_mode = "blob"  # "blob" ou "pheromone"

cities = set()  # liste des villes placées par l'utilisateur
toxic = set()   
intensity = {}
obstacle_pixels = set()
# Dictionnaire pour stocker l'âge des flocons touchés
flocons_hit_age = {}  # (x, y) -> nb d'itérations depuis touche
pheromone = np.zeros((res[1], res[0]), dtype=np.float32) # Grille des pheromones de la taille de la fenetre

# Choix aléatoire du pixel de départ hors obstacles
'''
while True:
    start = (random.randint(0, res[0]-1), random.randint(0, res[1]-1))
    if start not in obstacle_pixels:
        break
'''

start = (res[0]//2, res[1]//2)
# Initialisation des structures
pixels = {start}
frontier = {start}
intensity = {start: 1.0}
evaporation = 0.99 #vitesse evaporation
pheromone_deposit_flocon = 0.5

x0, y0 = start
img[y0, x0] = [1.0, 1.0, 1.0]  # colorie le pixel central en blanc

max_pixels = 3000 #Nombre maximal de pixels pour le blob
px_gain = 300
square_size = 4 / res[0]


# -------------- FONCTIONS --------------------------

def draw_toxic():
    for pos in toxic:
        x, y = pos
        gui.rect(
            (x - square_size / 2, y - square_size / 2),
            (x + square_size / 2, y + square_size / 2),
            color=0xFF3333  # rouge
        )

def draw_cities():
    for pos in cities:
        x, y = pos

        gui.rect(
            (x - square_size / 2, y - square_size / 2),
            (x + square_size / 2, y + square_size / 2),
            color=0xFFCC33
        )

def generate_perlin_obstacles(scale=0.01, threshold=0.15): # Genere des obstacles en utilisant du bruit Perlin
    for y in range(res[1]):
        for x in range(res[0]):
            noise_val = pnoise2(x * scale, y * scale, octaves=4)
            
            if noise_val > threshold:
                obstacle_pixels.add((x, y))
                img[y, x] = [0.0, 0.5, 0.2]  # en vert parce que ca ressort bien sur le noir et le blanc

def is_border(x, y):
    for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
        if (x+dx, y+dy) not in pixels:
            return True
    return False

def flocon_avoine_atteint(new_x, new_y, cities, pheromone, intensity):
    global max_pixels
    pheromone[new_y, new_x] += 5.0
    intensity[(new_x, new_y)] = 5.0
    max_pixels += px_gain
    # Au lieu de supprimer tout de suite, on marque l'âge
    flocons_hit_age[(new_x, new_y)] = 0
    # On peut garder la couleur bleu clair
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            nx, ny = new_x + dx, new_y + dy
            if 0 <= nx < res[0] and 0 <= ny < res[1]:
                img[ny, nx] = [0.2, 0.6, 1.0]

def local_moy(pheromone, x, y):
    s = 0.0
    count = 0
    for dx in [-1, 0, 1]:
        for dy in [-1, 0, 1]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < res[0] and 0 <= ny < res[1]:
                s += pheromone[ny, nx]
                count += 1
    return s / count

def movement(px, py, voisins):
    best_w = -1
    best_voisin = None

    for vx, vy in voisins:
        local_pher = local_moy(pheromone, vx, vy)

        # Attraction phéromone (moins forte)
        w = 0.1 + local_pher * 2.0

        # Attraction vers villes
        if cities:
            min_dist = min((vx-cx)**2 + (vy-cy)**2 for cx, cy in cities)
            w += 3.0 / (min_dist**0.5 + 1)

        density = 0
        for dx, dy in [(1,0), (-1,0), (0,1), (0,-1)]:
            if (vx+dx, vy+dy) in pixels:
                density += 1

        w -= density * 2  

        w *= random.uniform(0.6, 1.4)

        if w > best_w:
            best_w = w
            best_voisin = (vx, vy)

    if best_voisin is None:
        return random.choice(voisins)
    return best_voisin
def update_visu_blob(pixels, intensity, pheromone, img):
    """
    Met à jour la couleur de chaque pixel du blob en fonction de sa propre intensité et des phéromones locales.
    """
    for x, y in pixels:
        # Lire phéromone à ce pixel
        pher_val = pheromone[y, x]

        # Intensité visuelle : combinaison de la valeur actuelle et de la phéromone
        val = intensity.get((x, y), 0.5) + 0.5 * pher_val  # pondération ajustable
        val = min(val, 1.0)  # clamp à 1.0

        # Mise à jour visuelle
        img[y, x] = [0.3 + 0.7 * val, 0.3 + 0.7 * val, 0.0]  # jaune variant selon val

@ti.kernel
def diffuse_pheromones(pheromone: ti.types.ndarray()):
    for y, x in pheromone:
        s = 0.0
        count = 0
        for dy in range(-1,2):
            for dx in range(-1,2):
                nx, ny = x + dx, y + dy
                if 0 <= nx < res[0] and 0 <= ny < res[1]:
                    s += pheromone[ny, nx]
                    count += 1
        pheromone[y, x] = 0.85 * pheromone[y, x] + 0.15 * (s / count)

def frontier_pheromone_score(frontier, pheromone):
    scores = {}
    for x, y in frontier:
        x0, y0 = max(0, x-1), max(0, y-1)
        x1, y1 = min(pheromone.shape[1], x+2), min(pheromone.shape[0], y+2)
        local_pher = np.mean(pheromone[y0:y1, x0:x1])
        scores[(x, y)] = local_pher
    return scores

def update_frontier(pixels, obstacle_pixels, res):
    frontier = set()
    for x, y in pixels:
        for dx, dy in [(1,0), (-1,0), (0,1), (0,-1)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < res[0] and 0 <= ny < res[1]:
                if (nx, ny) not in pixels and (nx, ny) not in obstacle_pixels:
                    frontier.add((x, y))
                    break
    return frontier

@ti.kernel
def update_img(img: ti.types.ndarray(), pheromone: ti.types.ndarray(), intensity_field: ti.types.ndarray()):
    for y, x in img:
        inten = intensity_field[y, x]
        val = 0.6 * inten + 0.4 * pheromone[y, x]
        val = ti.min(val, 1.0)
        img[y, x] = ti.Vector([0.3 + 0.7 * val, 0.3 + 0.7 * val, 0.0])

#Initialisation des obstacles
generate_perlin_obstacles(scale=0.05, threshold=0.06) # Genere les obstacles avant la boucle principale

# ------------------------- BOUCLE PRINCIPALE ------------------------------
while gui.running:

    # ===================== INPUT =====================
    for e in gui.get_events(gui.PRESS):
        if e.key == ti.GUI.ESCAPE:
            gui.running = False

        elif e.key == 'b':
            view_mode = "pheromone" if view_mode == "blob" else "blob"

        elif e.key == ti.GUI.LMB:
            fy, fx = gui.get_cursor_pos()
            x, y = int(fx * res[0]), int(fy * res[1])

            if (x, y) in obstacle_pixels:
                continue

            cities.add((x, y))

            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < res[0] and 0 <= ny < res[1]:
                        img[ny, nx] = [0.2, 0.6, 1.0]
                        pheromone[ny, nx] += 0.5

    # ===================== SIMULATION =====================
    for _ in range(int(speed_iteration.value)):

        # --- émission continue des villes ---
        for (x, y) in cities:
            if (x, y) not in flocons_hit_age:  # seulement si pas encore atteint
                pheromone[y, x] += pheromone_deposit_flocon

        # --- limiter taille blob ---
        if len(pixels) > max_pixels:
            excess = len(pixels) - max_pixels
            weakest = sorted(pixels, key=lambda p: intensity.get(p, 0))[:excess]

            for p in weakest:
                pixels.discard(p)
                frontier.discard(p)
                intensity.pop(p, None)
                img[p[1], p[0]] = [0, 0, 0]

        # --- mise à jour frontier ---
        frontier = update_frontier(pixels, obstacle_pixels, res)
        if not frontier:
            break

        # --- choix du point de départ ---
        scores = frontier_pheromone_score(frontier, pheromone)
        px, py = (
            max(scores, key=scores.get)
            if random.random() < 0.6
            else random.choice(list(frontier))
        )

        # --- voisins valides ---
        voisins = [
            (px + 1, py), (px - 1, py),
            (px, py + 1), (px, py - 1)
        ]
        voisins = [
            (x, y) for x, y in voisins
            if 0 <= x < res[0] and 0 <= y < res[1]
            and (x, y) not in pixels
            and (x, y) not in obstacle_pixels
        ]

        if not voisins:
            continue

        # --- mouvement ---
        new_x, new_y = movement(px, py, voisins)

        # --- interaction ville ---
        if (new_x, new_y) in cities:
            flocon_avoine_atteint(new_x, new_y, cities, pheromone, intensity)

        # --- ajout pixel ---
        if (new_x, new_y) not in pixels:
            pixels.add((new_x, new_y))
            frontier.add((new_x, new_y))
            intensity[(new_x, new_y)] = 1.0
            pheromone[new_y, new_x] += 1.0

    # ===================== PHEROMONES =====================
    diffuse_pheromones(pheromone)
    pheromone *= evaporation

    # ===================== VISUEL BLOB =====================
    to_remove = []

    for x, y in list(pixels):

        inten = intensity.get((x, y), 0.0)
        intensity[(x, y)] *= evaporation

        pher_val = local_moy(pheromone, x, y)

        vis_val = min(1.0, 0.6 * inten + 0.4 * pher_val)

        img[y, x] = [0.3 + 0.7 * vis_val, 0.3 + 0.7 * vis_val, 0.0]

        if inten < 0.05:
            to_remove.append((x, y))

    # --- suppression pixels morts ---
    for p in to_remove:
        pixels.discard(p)
        frontier.discard(p)
        intensity.pop(p, None)
        img[p[1], p[0]] = [0, 0, 0]

    # ===================== FLOCONS =====================
    to_remove_flocons = []

    for pos in flocons_hit_age:
        flocons_hit_age[pos] += 1
        if flocons_hit_age[pos] > 600:
            to_remove_flocons.append(pos)

    for pos in to_remove_flocons:
        flocons_hit_age.pop(pos)
        cities.discard(pos)

    # ===================== AFFICHAGE =====================
    if view_mode == "blob":
        display_img = img
    else:
        pher_img = np.zeros((res[1], res[0], 3))
        max_pher = max(1e-5, np.max(pheromone))
        norm = pheromone / max_pher

        pher_img[:, :, 0] = norm
        pher_img[:, :, 1] = norm
        display_img = pher_img

    gui.set_image(display_img)
    draw_cities()
    gui.show()