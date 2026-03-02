import taichi as ti
import numpy as np
import random
from noise import pnoise2

ti.init(arch=ti.cuda, device_memory_GB=16)


res = (700, 700)
gui = ti.GUI("Pleins de pixels qui vont dans tous les sens", res=res) 

# GUI ELEMENTS 
speed_iteration = gui.slider('Iteration Speed', 1, 25000, step=1)

#okay = gui.button('OK')  <-- bouton sur taichi gui

alpha = 1.0
beta = 1.0
evaporation = 0.99 
decay = 0.01
visibilite = 1/distance_to_target

img = np.zeros((res[1], res[0], 3)) # Crée une image vide de la taille spécifiée par res, avec trois canaux de couleur (R, G, B) initialisés à zéro (noir). La forme de l'image est (hauteur, largeur, 3), où 3 correspond aux trois canaux de couleur.
pheromone = np.zeros((res[1], res[0])) # Crée une matrice de phéromones vide de la même taille que l'image, initialisée à zéro. 
start = (res[0]//2, res[1]//2) # Définit les coordonnées de départ pour la propagation des pixels, en utilisant le centre de l'image (res[0]//2, res[1]//2) comme point de départ.

pixels = {start} # res[0]//2, res[1]//2 est le centre de la fenetre
frontier = [start]
pher = pheromone[start[1], start[0]] 
vis = 1.0 # ou une heuristique, ex: 1 / distance_to_target # Calcul du poids selon la formule ACO w = (pher ** alpha) * (vis ** beta) weights.append(w)


obstacle_pixels = set()

nx, ny = list(pixels)[0]

weights = []
if (nx, ny) in obstacle_pixels:
    weights.append(0) 


w = pher ** alpha 
weights.append(w)


x0, y0 = list(pixels)[0]
img[y0, x0] = [1.0, 1.0, 1.0] # Colorie le pixel central en blanc
#speed_iteration=900 # Nombre d'itérations pour chaque frame, cette variable sert à controler la vitesse de propagration des pixels, plus elle est élevée, plus les pixels se propagent rapidement à travers l'image.

cities = []  # liste des villes placées par l'utilisateur

obstacles= [] # liste des obstacles placés par l'utilisateur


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

def draw_obstacles():
    for pos in obstacles:
        x, y = pos
        gui.rect(
            (x - square_size / 2, y - square_size / 2),
            (x + square_size / 2, y + square_size / 2),
            color=0xFF0000
        )

def place_obstacle():
    if gui.get_event(ti.GUI.PRESS):
        if gui.event.key == ti.GUI.RMB:
            #print(cities) #pour debug à supprimer apres
            obstacles.append(gui.get_cursor_pos())


def place_city():
    if gui.get_event(ti.GUI.PRESS):
        if gui.event.key == ti.GUI.LMB:
            #print(cities) #pour debug à supprimer apres
            cities.append(gui.get_cursor_pos())

def is_border(x, y):
    for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
        if (x+dx, y+dy) not in pixels:
            return True
    return False

def calculer_poids(py,px):
    poids = (pheromone ** alpha) * (visibilite ** beta) #visibilite = 1/longueur entre indice i,j

generate_perlin_obstacles(scale=0.01, threshold=0.004) # Genere les obstacles avant la boucle principale

while gui.running:
    #print(img)
    #print(frontier)
    #print(pixels)
    '''
    if speed_iteration.value > 900:
        print("Too much iterations, please reduce the speed iteration to avoid crashing the program.")
    else:
        print(f"Iteration speed: {speed_iteration.value}")
    '''
    for _ in range(int(speed_iteration.value)):

        if not frontier:
            break
        
        #pher = pheromone[py, px] # Récupère la quantité de phéromones à la position actuelle du pixel (px, py) à partir de la matrice de phéromones. Cette valeur peut être utilisée pour influencer le choix de la direction de propagation des pixels en fonction de la quantité de phéromones présentes dans les différentes directions.
        #pher += decay # Ajoute une quantité de phéromones à la position actuelle du pixel (px, py) en utilisant la variable decay pour contrôler la quantité de phéromones déposées. Cette opération simule le dépôt de phéromones par les pixels lors de leur propagation, ce qui peut influencer les choix futurs des pixels en fonction de la quantité de phéromones présentes dans les différentes directions.
        #pheromone *= evaporation (1-rho) # Applique une évaporation des phéromones sur toute la matrice de phéromones en multipliant chaque valeur par un facteur d'évaporation (1 - evaporation). Cette opération simule l'évaporation naturelle des phéromones au fil du temps, ce qui peut aider à éviter que les pixels ne soient trop influencés par des chemins précédemment explorés et encourage la découverte de nouveaux chemins.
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

    place_city()
    place_obstacle()
    gui.set_image(img)
    draw_cities()  
    draw_obstacles()
    gui.show()
