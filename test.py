import taichi as ti
import numpy as np
import random
from noise import pnoise2

# ---------- INITIALISATION FENETRE + GRILLES ET VARIABLES -----------------

# GPU et calculs
ti.init(arch=ti.cuda, device_memory_GB=16)

# Fenetre et GUI
res = (700, 700)
gui = ti.GUI("PHYSARUM", res=res)
img = np.zeros((res[1], res[0], 3)) # Grille de taille res^2

#champ vectoriel
img_field = ti.Vector.field(3, dtype=ti.f32, shape=res)
zoomed_field = ti.Vector.field(3, dtype=ti.f32, shape=res)

#zoom
zoom_facteur = 1.0
centre_x, centre_y = 0.5, 0.5
last_mouse_pos = None

speed_iteration = gui.slider('Iteration Speed', 1, 2500000, step=1)
view_mode = "blob"  # "blob" ou "pheromone"

cities = set()  # liste des villes placées par l'utilisateur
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
evaporation = 0.999 #vitesse evaporation

x0, y0 = start
img[y0, x0] = [1.0, 1.0, 1.0]  # colorie le pixel central en blanc

max_pixels = 10000 #Nombre maximal de pixels pour le blob
square_size = 4 / res[0]


# -------------- FONCTIONS --------------------------

'''
def render_zoom(zoom, cx, cy, img, res):
    h, w = res[1], res[0]
    # Vectorized zoom mapping; avoids Python loops over 490K pixels for huge speedup.
    ys = np.arange(h, dtype=np.float32) / h
    xs = np.arange(w, dtype=np.float32) / w
    uu, vv = np.meshgrid(xs, ys)

    wx = (uu - 0.5) / zoom + cx
    wy = (vv - 0.5) / zoom + cy

    ix = np.floor(wx * w).astype(np.int32)
    iy = np.floor(wy * h).astype(np.int32)

    mask = (ix >= 0) & (ix < w) & (iy >= 0) & (iy < h)

    zoomed = np.zeros((h, w, 3), dtype=np.float32)
    if np.any(mask):
        zoomed[mask] = img[iy[mask], ix[mask]]

    return zoomed


def screen_to_world(u, v):
    x = (u - 0.5) / zoom_facteur + centre_x
    y = (v - 0.5) / zoom_facteur + centre_y
    return x, y
'''

def draw_cities():
    for pos in cities:
        x, y = pos
        nx = (x/res[0] - centre_x) * zoom_facteur + 0.5
        ny = (y/res[1] - centre_y) * zoom_facteur + 0.5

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

def place_city():
    if gui.get_event(ti.GUI.PRESS):
        if gui.event.key == ti.GUI.LMB:
            # Récupère la position du curseur (0-1)
            fy, fx = gui.get_cursor_pos()
            '''
            wx, wy = screen_to_world(fx, fy)
            '''
            # Convertit en coordonnées entières dans l'image
            x = int(fx * res[0])
            y = int(fy * res[1])  # inversion de l'axe y pour correspondre à l'image

            # Ajoute la ville
            cities.add((x, y))

            # Dessine le flocon d'avoine (carré 5x5 bleu clair)
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    nx = x + dx
                    ny = y + dy
                    if 0 <= nx < res[0] and 0 <= ny < res[1]:
                        img[ny, nx] = [0.2, 0.6, 1.0]  # bleu clair

            # Petit nuage de phéromones autour du flocon
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    nx = x + dx
                    ny = y + dy
                    if 0 <= nx < res[0] and 0 <= ny < res[1]:
                        pheromone[ny, nx] += 2
                        img[ny, nx] = [0.2, 0.6, 1.0]  # bleu clair

def is_border(x, y):
    for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
        if (x+dx, y+dy) not in pixels:
            return True
    return False
'''
def flocon_avoine_atteint(new_x, new_y, cities, pheromone, intensity):
    global max_pixels
    pheromone[new_y, new_x] += 5.0  #augmentation pheromone
    intensity[(new_x, new_y)] = 5.0  #reinitialisation
    max_pixels += 100 #augmentation du nombre de pixels max pour le blob
    cities.discard((new_x, new_y)) #supprime la ville atteinte de la liste des villes
    # mise à jour visuelle immédiate
    img[new_y, new_x] = [0.3 + 0.7 * intensity[(new_x, new_y)], 
                         0.3 + 0.7 * intensity[(new_x, new_y)], 
                         0.0]
'''



def flocon_avoine_atteint(new_x, new_y, cities, pheromone, intensity):
    global max_pixels
    pheromone[new_y, new_x] += 5.0
    intensity[(new_x, new_y)] = 5.0
    max_pixels += 100
    # Au lieu de supprimer tout de suite, on marque l'âge
    flocons_hit_age[(new_x, new_y)] = 0
    # On peut garder la couleur bleu clair
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            nx, ny = new_x + dx, new_y + dy
            if 0 <= nx < res[0] and 0 <= ny < res[1]:
                img[ny, nx] = [0.2, 0.6, 1.0]
'''
def movement(px, py, voisins):
    weights = []

    for vx, vy in voisins:
        # bruit de base (exploration)
        w = 0.2

        # attraction vers villes (si elles existent)
        if cities:
            # Calcule la distance vers la ville la plus proche
            min_dist = min(np.sqrt((vx - cx)**2 + (vy - cy)**2) for cx, cy in cities)
            w += 1.0 / (min_dist + 1)

        # attraction phéromone
        w += pheromone[vy, vx] * 0.05

        weights.append(w)

    return random.choices(voisins, weights=weights, k=1)[0]
'''

def movement(px, py, voisins):
    best_w = -1
    best_voisin = None
    for vx, vy in voisins:
        x0, y0 = max(0, vx-1), max(0, vy-1)
        x1, y1 = min(res[0], vx+2), min(res[1], vy+2)
        local_pher = np.mean(pheromone[y0:y1, x0:x1])

        w = 0.1 + local_pher * 10.0  # facteur plus élevé pour phéromone

        if cities:
            min_dist = min((vx-cx)**2 + (vy-cy)**2 for cx,cy in cities)
            w += 5.0 / (np.sqrt(min_dist) + 1)

        # exploration aléatoire pour éviter les trous
        w *= random.uniform(0.8, 1.2)

        if w > best_w:
            best_w = w
            best_voisin = (vx, vy)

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

def diffuse_pheromones():
    global pheromone
    pheromone = (
        pheromone +
        np.roll(pheromone, 1, axis=0) +
        np.roll(pheromone, -1, axis=0) +
        np.roll(pheromone, 1, axis=1) +
        np.roll(pheromone, -1, axis=1) +
        np.roll(pheromone, 1, axis=(0,1)) +  # diagonales
        np.roll(pheromone, -1, axis=(0,1))
    ) / 7.0

def frontier_pheromone_score(frontier, pheromone):
    scores = {}
    for x, y in frontier:
        x0, y0 = max(0, x-1), max(0, y-1)
        x1, y1 = min(pheromone.shape[1], x+2), min(pheromone.shape[0], y+2)
        local_pher = np.mean(pheromone[y0:y1, x0:x1])
        scores[(x, y)] = local_pher
    return scores

#Initialisation des obstacles
generate_perlin_obstacles(scale=0.05, threshold=0.06) # Genere les obstacles avant la boucle principale

# ------------------------- BOUCLE PRINCIPALE ------------------------------
while gui.running:

    # ---- TRAITER LES CLICS EN PREMIER ----
    for e in gui.get_events(gui.PRESS):
        if e.key == ti.GUI.ESCAPE:
            gui.running = False
        elif e.key == 'b':  # toggle vue blob / pheromone
            view_mode = "pheromone" if view_mode == "blob" else "blob"
        elif e.key == ti.GUI.LMB:
            fy, fx = gui.get_cursor_pos()
            x, y = int(fx*res[0]), int(fy*res[1])
            cities.add((x, y))
        '''
        elif e.key == ti.GUI.UP:
            zoom_facteur *= 1.2

        elif e.key == ti.GUI.DOWN:
            zoom_facteur *= 0.8
        '''
        # dessiner le flocon directement dans img
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                nx, ny = x+dx, y+dy
                if 0 <= nx < res[0] and 0 <= ny < res[1]:
                    img[ny, nx] = [0.2, 0.6, 1.0]  # bleu clair
                    pheromone[ny, nx] += 0.5
    

    if gui.is_pressed(ti.GUI.RMB):
        mx, my = gui.get_cursor_pos()
        if last_mouse_pos is not None:
            mdx = mx - last_mouse_pos[0]
            mdy = my - last_mouse_pos[1]
            pan_speed = 1.0  # reduced for smoother panning, not teleporting
            centre_x -= mdy * pan_speed / zoom_facteur  # swapped: vertical mouse -> horizontal pan
            centre_y -= mdx * pan_speed / zoom_facteur  # swapped: horizontal mouse -> vertical pan
        last_mouse_pos = (mx, my)
    else:
        last_mouse_pos = None


    for _ in range(int(speed_iteration.value)):
        '''
        # Supprimer progressivement si le blob dépasse max_pixels
        if len(pixels) >= max_pixels:
            weakest_pixel = min(pixels, key=lambda p: intensity.get(p, 0))
            pixels.discard(weakest_pixel)
            intensity.pop(weakest_pixel, None) 
            frontier.discard(weakest_pixel)
            img[weakest_pixel[1], weakest_pixel[0]] = [0.0, 0.0, 0.0]
        '''
        if not frontier:
            break

        # Choix d'un pixel à la frontière
        #px, py = random.choice(tuple(pixels))

        scores = frontier_pheromone_score(frontier, pheromone)
        px, py = random.choices(list(scores.keys()), weights=[v+0.1 for v in scores.values()])[0]

        if not is_border(px, py):
            frontier.discard((px, py))
            break

        voisins = [(px+1, py), (px-1, py), (px, py+1), (px, py-1)]
        voisins = [n for n in voisins if 0 <= n[0] < res[0] and 0 <= n[1] < res[1]
                   and n not in pixels and n not in obstacle_pixels]

        if not voisins:
            frontier.discard((px, py))
            continue

        new_x, new_y = movement(px, py, voisins)

        if not (0 <= new_x < res[0] and 0 <= new_y < res[1]):
            continue

        #Vérifie si le blob atteint un flocon
        if (new_x, new_y) in cities:
            flocon_avoine_atteint(new_x, new_y, cities, pheromone, intensity)

        if (new_x, new_y) in obstacle_pixels or (new_x, new_y) in pixels:
            continue

        pixels.add((new_x, new_y))
        frontier.add((new_x, new_y))
        intensity[(new_x, new_y)] = 1.0
        pheromone[new_y, new_x] += 1.0

    diffuse_pheromones()
    pheromone *= evaporation

    # Mise à jour visuelle corrélée blob + phéromone
    to_remove = []
    sample_pixels = random.sample(list(frontier), min(1000000, len(frontier)))

    for x, y in sample_pixels:
        # Evaporation de l'intensité
        intensity[(x, y)] *= evaporation
        inten = intensity[(x, y)]

        # Phéromone moyenne locale
        pher_val = np.mean([pheromone[ny, nx] 
                            for nx in range(max(0, x-1), min(res[0], x+2))
                            for ny in range(max(0, y-1), min(res[1], y+2))])

        # Corrélation pondérée
        w_inten, w_pher = 0.6, 0.4
        vis_val = min(1.0, w_inten * inten + w_pher * pher_val)

        # Mise à jour visuelle

        # Intensité du blob
        inten = intensity.get((x, y), 0.0)

        # Phéromone moyenne locale (voisinage 3x3)
        pher_val = np.mean([pheromone[ny, nx]
                            for nx in range(max(0, x-1), min(res[0], x+2))
                            for ny in range(max(0, y-1), min(res[1], y+2))])

        # Corrélation pondérée : on peut ajuster w1, w2 selon l’effet voulu
        w_inten, w_pher = 0.6, 0.4
        vis_val = w_inten * inten + w_pher * pher_val

        # Clamp pour rester dans [0,1]
        vis_val = min(vis_val, 1.0)

        #img[y, x] = [0.3 + 0.7 * vis_val, 0.3 + 0.7 * vis_val, 0.0]

        img[y, x] = [0.3 + 0.7 * vis_val, 0.3 + 0.7 * vis_val, 0.0]  # jaune plus ou moins intense

        if inten < 0.05:
            to_remove.append((x, y))

    # Suppression progressive des pixels faibles
    for p in to_remove:
        frontier.discard(p)
        intensity.pop(p, None)
        if p in frontier:
            frontier.remove(p)
        img[p[1], p[0]] = [0.0, 0.0, 0.0]


    to_remove_flocons = []
    for pos, age in flocons_hit_age.items():
        flocons_hit_age[pos] += 1
        if flocons_hit_age[pos] > 600:
            to_remove_flocons.append(pos)

    for pos in to_remove_flocons:
        flocons_hit_age.pop(pos)
        cities.discard(pos)
        x, y = pos
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                nx, ny = x + dx, y + dy
                if 0 <= nx < res[0] and 0 <= ny < res[1]:
                    img[ny, nx] = [0.0, 0.0, 0.0]

    '''
    img_field.from_numpy(img)


    zoomed_field = render_zoom(zoom_facteur, centre_x, centre_y, img, res)
    '''
    if view_mode == "blob":
        display_img = img
    elif view_mode == "pheromone":
        # Création d'une image temporaire pour visualiser les phéromones
        pher_img = np.zeros((res[1], res[0], 3))
        max_pher = np.max(pheromone) if np.max(pheromone) > 0 else 1.0
        norm_pher = pheromone / max_pher
        pher_img[:, :, 0] = norm_pher  # rouge
        pher_img[:, :, 1] = norm_pher  # vert pour jaune
        pher_img[:, :, 2] = 0          # bleu
        display_img = pher_img

    place_city()
    gui.set_image(display_img)
    draw_cities()
    gui.show()