import taichi as ti
import numpy as np
import random
from noise import pnoise2

ti.init(arch=ti.cuda, device_memory_GB=16)

res = (700, 700)

img = np.zeros((res[1], res[0], 3)) # Crée une image vide de la taille spécifiée par res, avec trois canaux de couleur (R, G, B) initialisés à zéro (noir). La forme de l'image est (hauteur, largeur, 3), où 3 correspond aux trois canaux de couleur.

start = (res[0]//2, res[1]//2) # Définit les coordonnées de départ pour la propagation des pixels, en utilisant le centre de l'image (res[0]//2, res[1]//2) comme point de départ.

pixels = {start} # res[0]//2, res[1]//2 est le centre de la fenetre
frontier = [start]

x0, y0 = list(pixels)[0]
img[y0, x0] = [1.0, 1.0, 1.0] # Colorie le pixel central en blanc

cities = []  # liste des villes placées par l'utilisateur

obstacles= [] # liste des obstacles placés par l'utilisateur

obstacle_pixels = set()

square_size = 4 / res[0]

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

def step(speed_iteration_value):
    for _ in range(int(speed_iteration_value)):

        if not frontier:
            break
        
        idx = random.randrange(len(frontier))  # Choisit un index aléatoire dans la liste des pixels de la frontière 
        px, py = frontier[idx]  # Choisit un pixel aléatoire parmi les pixels déjà colorés en blanc (en choisissant une position aléatoire dans la liste frontiers, a la frontiere de la zone colorée  )
        direction = random.choice([(1,0), (-1,0), (0,1), (0,-1)])  # Choisit une direction aléatoire parmi les quatre directions possibles (droite, gauche, bas, haut)
        new_x, new_y = px + direction[0], py + direction[1] # Calcule les nouvelles coordonnées du pixel en fonction de la direction choisie (en ajoutant les composantes de la direction aux coordonnées actuelles du pixel)
        
        if not (0 <= new_x < res[0] and 0 <= new_y < res[1]): # Vérifie si les nouvelles coordonnées sont dans les limites de l'image et superieures ou égales à 0
            continue

        if (new_x, new_y) in obstacle_pixels: # Si le pixel est sur un obstacle, il ne peut pas être coloré en blanc
            continue

        if (new_x, new_y) in pixels:  # vérifie si le nouveau pixel n'est pas déjà coloré en blanc, dans ou pas la liste pixels
            continue

        pixels.add((new_x, new_y)) # ajoute le nouveau pixel à la liste
        frontier.append((new_x, new_y)) # ajoute le nouveau pixel à la liste des pixels de la frontière pour être considéré dans les prochaines itérations
        img[new_y, new_x] = [1.0, 1.0, 1.0] # Colorie le pixel en blanc

        if not is_border(new_x, new_y): # Vérifie si le nouveau pixel est à la frontière de la zone colorée (en vérifiant les pixels adjacents)
            frontier.pop(idx) # Si le nouveau pixel n'est pas à la frontière, il est retiré de la liste des pixels de la frontière pour ne plus être considéré dans les prochaines itérations

def reset():
    global img, pixels, frontier, obstacle_pixels, cities, obstacles
    img[:] = 0
    pixels.clear()
    frontier.clear()
    obstacle_pixels.clear()
    cities.clear()
    obstacles.clear()
    cx, cy = res[0] // 2, res[1] // 2
    pixels.add((cx, cy))
    frontier.append((cx, cy))
    img[cy, cx] = [1.0, 1.0, 1.0]
    generate_perlin_obstacles(scale=0.01, threshold=0.004)

generate_perlin_obstacles(scale=0.01, threshold=0.004) # Genere les obstacles avant la boucle principale