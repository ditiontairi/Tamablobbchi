import taichi as ti
import numpy as np
import random
from noise import pnoise2

ti.init(arch=ti.cuda, device_memory_GB=16)


res = (1080, 1080)
gui = ti.GUI("Pleins de pixels qui vont dans tous les sens", res=res) 
img = np.zeros((res[1], res[0], 3)) # Crée une image vide de la taille spécifiée par res, avec trois canaux de couleur (R, G, B) initialisés à zéro (noir). La forme de l'image est (hauteur, largeur, 3), où 3 correspond aux trois canaux de couleur.

# GUI ELEMENTS 
speed_iteration = gui.slider('Iteration Speed', 1, 25000, step=1)

cities = set()  # liste des villes placées par l'utilisateur


start = (res[0]//2, res[1]//2) # Définit les coordonnées de départ pour la propagation des pixels, en utilisant le centre de l'image (res[0]//2, res[1]//2) comme point de départ.
intensity = {}
intensity[start] = 1.0

evaporation = 0.998 #vitesse evaporation

pheromone = 0.70 #pheromone

obstacle_pixels = set()

max_pixels = 10000

square_size = 4 / res[0]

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


def place_city():
    if gui.get_event(ti.GUI.PRESS):
        if gui.event.key == ti.GUI.LMB:
            #print(cities) #pour debug à supprimer apres
            cities.add(gui.get_cursor_pos())


def is_border(x, y):
    for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
        if (x+dx, y+dy) not in pixels:
            return True
    return False

def move_ants():
    poids_left = 0.0
    poids_right = 0.0
    poids_mid = 0.0
    
    ant = (px, py)
    if ant in obstacle_pixels:
        return (0.0, 0.0, 0.0)
    if poids_mid > poids_left and poids_mid > poids_right:
        return (0.0, 1.0, 0.0)
    if poids_left > poids_mid and poids_left > poids_right:
        return (1.0, 0.0, 0.0)
    if poids_right > poids_mid and poids_right > poids_left:
        return (0.0, 0.0, 1.0)
        
    pass

def pheromone_evaporation():
    for x,y in pheromone:
        pheromone[x,y] *= evaporation

        blur = (pheromone[x, y] + pheromone[x-1, y] + pheromone[x+1, y] + 
        pheromone[x, y-1] + pheromone[x, y+1]) / 5.0

        pheromone[x, y] = pheromone[x, y] * 0.9 + blur * 0.9

def intensity_weight(pos, city_pos):
    # Dans ta boucle principale, avant de choisir le voisin :

# Distance entre la frontière actuelle et la ville la plus proche
    dist_to_city = float('inf')
    if cities:
        for city in cities:
          d = np.sqrt((px - city[0])**2 + (py - city[1])**2)
          if d < dist_to_city:
             dist_to_city = d

#LA LOGIQUE DE CHOIX
    if cities and dist_to_city < 250: # Rayon de détection : s'il est assez près, il "voit" la ville
    # MODE BIAISÉ : il est attiré par la ville
        scores = [(1.0 / (np.sqrt((v[0] - city[0])**2 + (v[1] - city[1])**2) + 0.1))**2 for v in voisins]
        new_x, new_y = random.choices(voisins, weights=scores, k=1)[0]
    else:
    # MODE EXPLORATION : hasard (le début du blob)
     new_x, new_y = random.choice(voisins)

#Initialisation du 1er pixel
generate_perlin_obstacles(scale=0.01, threshold=0.05) # Genere les obstacles avant la boucle principale

# Choix aléatoire du pixel de départ hors obstacles
while True:
    start = (random.randint(0, res[0]-1), random.randint(0, res[1]-1))
    if start not in obstacle_pixels:
        break

# Initialisation des structures
pixels = {start}
frontier = [start]
intensity = {start: 1.0}

x0, y0 = start
img[y0, x0] = [1.0, 1.0, 1.0]  # colorie le pixel central en blanc

while gui.running:
    for _ in range(int(speed_iteration.value)):

        if not frontier:
            break
        
        #Décision aleatoire du pixel a la frontiere

        idx = random.randrange(len(frontier))  # Choisit un index aléatoire dans la liste des pixels de la frontière 
        px, py = frontier[idx]  # Choisit un pixel aléatoire parmi les pixels déjà colorés en blanc (en choisissant une position aléatoire dans la liste frontiers, a la frontiere de la zone colorée)


        voisins = [(px+1, py), (px-1, py), (px, py+1), (px, py-1)]
        voisins = [n for n in voisins if 0 <= n[0] < res[0] and 0 <= n[1] < res[1] and n not in pixels and n not in obstacle_pixels]

        if not voisins:
            frontier.pop(idx)  # Si le pixel n'a pas de voisins valides, il est retiré de la liste des pixels de la frontière pour ne plus être considéré dans les prochaines itérations
            continue

        new_x, new_y = random.choice(voisins)

        if not (0 <= new_x < res[0] and 0 <= new_y < res[1]): # Vérifie si les nouvelles coordonnées sont dans les limites de l'image et superieures ou égales à 0
            continue
        
        if (new_x, new_y) in cities:
            pass

        if (new_x, new_y) in obstacle_pixels: # Si le pixel est sur un obstacle, il ne peut pas être coloré en blanc
            continue

        if (new_x, new_y) in pixels:  # vérifie si le nouveau pixel n'est pas déjà coloré en blanc, dans ou pas la liste pixels
            continue

        pixels.add((new_x, new_y)) # ajoute le nouveau pixel à la liste
        frontier.append((new_x, new_y)) # ajoute le nouveau pixel à la liste des pixels de la frontière pour être considéré dans les prochaines itérations
        intensity[(new_x, new_y)] = 1.0

        val = intensity.get((new_x, new_y), 0.5)  # si le pixel n’a pas encore d’intensité, prend 0.5
        img[new_y, new_x] = [0.3 + 0.7 * val, 0.3 + 0.7 * val, 0.0]  # jaune selon l’intensité

        if not is_border(new_x, new_y): # Vérifie si le nouveau pixel est à la frontière de la zone colorée (en vérifiant les pixels adjacents)
            frontier.pop(idx) # Si le nouveau pixel n'est pas à la frontière, il est retiré de la liste des pixels de la frontière pour ne plus être considéré dans les prochaines itérations
        
        #if len(pixels) > max_pixels:
        #    sorted(intensity[pixels], key=lambda x: intensity[x])
        #    pass

    '''
        to_remove = set()
        for p in pixels:
            intensity[p] *= evaporation

            if intensity[p] < 0.05:
                to_remove.add(p)

        for p in to_remove:
            pixels.remove(p)
            if p in frontier:
                frontier.remove(p)
            intensity.pop(p, None)
            img[p[1], p[0]] = [0.0, 0.0, 0.0]
    '''

    place_city()
    gui.set_image(img)
    draw_cities()  
    gui.show()
