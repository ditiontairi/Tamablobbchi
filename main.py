import taichi as ti
import numpy as np
import random

ti.init(arch=ti.gpu)


res = (700, 700)
gui = ti.GUI("Pleins de pixels qui vont dans tous les sens", res=res) 


img = np.zeros((res[1], res[0], 3)) # Crée une image vide de la taille spécifiée par res, avec trois canaux de couleur (R, G, B) initialisés à zéro (noir). La forme de l'image est (hauteur, largeur, 3), où 3 correspond aux trois canaux de couleur.


pixels = [(res[0]//2, res[1]//2)]   # Commence au centre de l'image, pixels est une liste de tuples (x, y) représentant les positions des pixels colorés en blanc


x0, y0 = pixels[0]
img[y0, x0] = [1.0, 1.0, 1.0]

speed_iteration=900 # Nombre d'itérations pour chaque frame, cette variable sert à controler la vitesse de propagration des pixels, plus elle est élevée, plus les pixels se propagent rapidement à travers l'image.

cities = []  # liste des villes placées par l'utilisateur

square_size = 4 / res[0]

def draw_cities():
    for pos in cities:
        x, y = pos
        gui.rect(
            (x - square_size / 2, y - square_size / 2),
            (x + square_size / 2, y + square_size / 2),
            color=0xFFCC33
        )

def place_city():
    if gui.get_event(ti.GUI.PRESS):
        if gui.event.key == ti.GUI.LMB:
            print(cities) #pour debug à supprimer apres
            cities.append(gui.get_cursor_pos())


while gui.running:
    print(img)
    for i in range(speed_iteration):
        px, py = random.choice(pixels)  # Choisit un pixel aléatoire parmi les pixels déjà colorés en blanc (en choisissant une position aléatoire dans la liste pixels)
        direction = random.choice([(1,0), (-1,0), (0,1), (0,-1)])  # Choisit une direction aléatoire parmi les quatre directions possibles (droite, gauche, bas, haut)
        new_x, new_y = px + direction[0], py + direction[1] # Calcule les nouvelles coordonnées du pixel en fonction de la direction choisie (en ajoutant les composantes de la direction aux coordonnées actuelles du pixel)
        
    
        if 0 <= new_x < res[0] and 0 <= new_y < res[1]: # Vérifie si les nouvelles coordonnées sont dans les limites de l'image et superieures ou égales à 0
            if (new_x, new_y) not in pixels:  # vérifie si le nouveau pixel n'est pas déjà coloré en blanc, si il ne fait pas parti de la liste pixels
                pixels.append((new_x, new_y)) # ajoute le nouveau pixel à la liste
                img[new_y, new_x] = [1.0, 1.0, 1.0] # Colorie le pixel en blanc

    place_city()
    gui.set_image(img)
    draw_cities()  
    gui.show()
