import tkinter as tk
from tkinter import simpledialog
from PIL import Image, ImageTk
import numpy as np
import time

import main
import tamagotchi
import os, csv

pet = None

def load_pet_tk():
    global pet
    if not os.path.exists("blob_save.csv"):
        pet = tamagotchi.Tamagotchi("Blob")
        pet.save_pet()
    else:
        try:
            with open("blob_save.csv", "r") as f:
                reader = csv.reader(f)
                next(reader)
                data = next(reader)
            pet = tamagotchi.Tamagotchi(data[0])
            pet.species = data[1]
            pet.hunger = int(float(data[2]))
            pet.health = int(float(data[3]))
            pet.happiness = int(float(data[4]))
            pet.speed = int(float(data[5]))
            pet.personality = data[6]
            pet.age = int(float(data[7]))
            pet.birthday = float(data[8])
            pet.last_interaction = time.time()
            pet.interaction_count = int(float(data[10]))
        except Exception:
            pet = tamagotchi.Tamagotchi("Blob")
            pet.save_pet()

root = tk.Tk()
root.title("TAMBLOBBCHI")
root.configure(bg="#1a120d")
root.resizable(False, False)

vitesse_var = tk.IntVar(value=5)
pixels_str = tk.StringVar(value="0")
faim_str = tk.StringVar(value="50")
sante_str = tk.StringVar(value="50")
joie_str = tk.StringVar(value="50")
nom_str = tk.StringVar(value="Blob")

photo_image = None
tag_markers = "markers"

main_frame = tk.Frame(root, bg="#1a120d", padx=20, pady=20)
main_frame.pack()

w, h = main.res
canvas = tk.Canvas(main_frame, width=w, height=h, bg="#1a120d", highlightthickness=2, highlightbackground="#4a2e1f", cursor="crosshair")
canvas.grid(row=0, column=0, sticky="nsew")

def clic_gauche(event):
    x, y = event.x, event.y
    if (x, y) in main.obstacle_pixels:
        return
    main.cities.add((x, y))
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            nx, ny = x + dx, y + dy
            if 0 <= nx < main.res[0] and 0 <= ny < main.res[1]:
                main.img[ny, nx] = [0.2, 0.6, 1.0]
                main.pheromone[ny, nx] += 0.5

def clic_droit(event):
    x, y = event.x, event.y
    if (x, y) in main.obstacle_pixels:
        return
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            nx, ny = x + dx, y + dy
            if 0 <= nx < main.res[0] and 0 <= ny < main.res[1]:
                main.obstacle_pixels.add((nx, ny))
                main.img[ny, nx] = [0.20, 0.10, 0.10]

canvas.bind("<Button-1>", clic_gauche)
canvas.bind("<Button-3>", clic_droit)

panel = tk.Frame(main_frame, bg="#1d140f", width=240, highlightbackground="#4a2e1f", highlightthickness=1, padx=16, pady=20)
panel.grid(row=0, column=1, sticky="nsew", padx=(20, 0))
panel.grid_propagate(False)

tk.Label(panel, text="TAMBLOBBCHI", bg="#1d140f", fg="#ff8c42", font=("Courier", 20, "bold")).pack(pady=4)
tk.Frame(panel, bg="#4a2e1f", height=1).pack(fill="x", pady=8)

row1 = tk.Frame(panel, bg="#1d140f")
row1.pack(fill="x", pady=4)
pixel_badge = tk.Frame(row1, bg="#2a1a12", highlightbackground="#4a2e1f", highlightthickness=1)
pixel_badge.pack(side="left", expand=True, fill="both")
tk.Label(pixel_badge, textvariable=pixels_str, bg="#2a1a12", fg="#ff8c42", font=("Courier", 16, "bold")).pack(pady=(6, 0))
tk.Label(pixel_badge, text="PIXELS", bg="#2a1a12", fg="#a66a3f", font=("Courier", 7)).pack(pady=(0, 6))

tk.Frame(panel, bg="#4a2e1f", height=1).pack(fill="x", pady=8)

tk.Label(panel, text="VITESSE", bg="#1d140f", fg="#a66a3f", font=("Courier", 8), anchor="w").pack(fill="x")
scale_row = tk.Frame(panel, bg="#1d140f")
scale_row.pack(fill="x")
scale = tk.Scale(scale_row, variable=vitesse_var, from_=1, to=10, orient="horizontal", showvalue=False, bg="#1d140f", fg="#ff8c42", troughcolor="#4a2e1f", activebackground="#ffb066", highlightthickness=0, bd=0, sliderlength=18, width=8)
scale.pack(side="left", fill="x", expand=True)
tk.Label(scale_row, textvariable=vitesse_var, bg="#1d140f", fg="#ff8c42", font=("Courier", 10, "bold"), width=6, anchor="e").pack(side="left")

tk.Frame(panel, bg="#4a2e1f", height=1).pack(fill="x", pady=8)

nom_frame = tk.Frame(panel, bg="#1d140f")
nom_frame.pack(fill="x", pady=(0, 4))
lbl_name = tk.Label(nom_frame, textvariable=nom_str, bg="#1d140f", fg="#ffe0c2", font=("Courier", 12, "bold"))
lbl_name.pack(side="left")

def demander_nom():
    nouveau_nom = simpledialog.askstring("Bienvenue", "Quel est le nom de votre blob ?", parent=root)
    if nouveau_nom and pet:
        pet.name = nouveau_nom
        pet.save_pet()
        nom_str.set(f"{pet.name} ({pet.species})")


stats_frame = tk.Frame(panel, bg="#1d140f")
stats_frame.pack(fill="x", pady=4)

faim_badge = tk.Frame(stats_frame, bg="#2a1a12", highlightbackground="#4a2e1f", highlightthickness=1)
faim_badge.pack(side="left", expand=True, fill="both", padx=1)
tk.Label(faim_badge, textvariable=faim_str, bg="#2a1a12", fg="#ff8c42", font=("Courier", 12, "bold")).pack(pady=(4, 0))
tk.Label(faim_badge, text="FAIM", bg="#2a1a12", fg="#a66a3f", font=("Courier", 7)).pack(pady=(0, 4))

sante_badge = tk.Frame(stats_frame, bg="#2a1a12", highlightbackground="#4a2e1f", highlightthickness=1)
sante_badge.pack(side="left", expand=True, fill="both", padx=1)
tk.Label(sante_badge, textvariable=sante_str, bg="#2a1a12", fg="#ff8c42", font=("Courier", 12, "bold")).pack(pady=(4, 0))
tk.Label(sante_badge, text="SANTÉ", bg="#2a1a12", fg="#a66a3f", font=("Courier", 7)).pack(pady=(0, 4))

joie_badge = tk.Frame(stats_frame, bg="#2a1a12", highlightbackground="#4a2e1f", highlightthickness=1)
joie_badge.pack(side="left", expand=True, fill="both", padx=1)
tk.Label(joie_badge, textvariable=joie_str, bg="#2a1a12", fg="#ff8c42", font=("Courier", 12, "bold")).pack(pady=(4, 0))
tk.Label(joie_badge, text="JOIE", bg="#2a1a12", fg="#a66a3f", font=("Courier", 7)).pack(pady=(0, 4))

def exec_action(action):
    if not pet: return
    if action == "feed":
        pet.feed()
    elif action == "heal":
        pet.heal()
    elif action == "play":
        pet.play()
    pet.save_pet()
    faim_str.set(str(pet.hunger))
    sante_str.set(str(pet.health))
    joie_str.set(str(pet.happiness))

actions_frame = tk.Frame(panel, bg="#1d140f")
actions_frame.pack(fill="x", pady=4)

def creer_bouton(parent, texte, cmd, bg_color="#2a1a12"):
    btn = tk.Button(parent, text=texte, command=cmd, bg=bg_color, fg="#ffe0c2", activebackground="#3a2418", activeforeground="#ffe0c2", relief="flat", bd=0, font=("Courier", 10), cursor="hand2", padx=10, pady=6, highlightthickness=1, highlightbackground="#4a2e1f", highlightcolor="#4a2e1f")
    btn.bind("<Enter>", lambda e: btn.config(bg="#3a2418"))
    btn.bind("<Leave>", lambda e: btn.config(bg=bg_color))
    return btn

btn_repas = creer_bouton(actions_frame, "REPAS", lambda: exec_action("feed"))
btn_repas.pack(side="left", expand=True, padx=2)

btn_soin = creer_bouton(actions_frame, "SOIN", lambda: exec_action("heal"))
btn_soin.pack(side="left", expand=True, padx=2)

btn_jeu = creer_bouton(actions_frame, "JEU", lambda: exec_action("play"))
btn_jeu.pack(side="left", expand=True, padx=2)

tk.Frame(panel, bg="#4a2e1f", height=1).pack(fill="x", pady=8)

def reset_simulation():
    main.reset()
    load_pet_tk()

btn_reset = tk.Button(panel, text="RESET", command=reset_simulation, bg="#7a3e1d", fg="#ffe0c2", activebackground="#a6542a", activeforeground="#ffe0c2", relief="flat", bd=0, font=("Courier", 10), cursor="hand2", padx=10, pady=6, highlightthickness=1, highlightbackground="#ff8c42")
btn_reset.pack(fill="x", pady=4)

def toggle_view():
    main.view_mode = "pheromone" if main.view_mode == "blob" else "blob"
    rafraichir_affichage()

btn_vue = creer_bouton(panel, "VUE BLOB / PHERO", toggle_view)
btn_vue.pack(fill="x", pady=4)

def rafraichir_affichage():
    global photo_image
    if main.view_mode == "blob":
        arr_uint8 = (main.img * 255).clip(0, 255).astype(np.uint8)
    else:
        pher_img = np.zeros((h, w, 3))
        max_pher = max(1e-5, np.max(main.pheromone))
        norm = main.pheromone / max_pher
        pher_img[:, :, 0] = norm
        pher_img[:, :, 1] = norm
        arr_uint8 = (pher_img * 255).clip(0, 255).astype(np.uint8)

    pil_img = Image.fromarray(arr_uint8, mode="RGB")
    photo_image = ImageTk.PhotoImage(pil_img)

    canvas.create_image(0, 0, anchor="nw", image=photo_image, tags="bg")
    canvas.tag_lower("bg")

    canvas.delete(tag_markers)
    r = 5
    for (px, py) in main.cities:
        canvas.create_oval(px-r, py-r, px+r, py+r, fill="#ffb84d", outline="white", width=1, tags=tag_markers)

def tick():
    global pet
    main.step(vitesse_var.get())
    rafraichir_affichage()
    
    pixels_count = len(main.pixels)
    pixels_str.set(f"{pixels_count:,}".replace(",", " "))

    if pet and time.time() - pet.last_interaction > 5:
        pet.hunger += 1
        pet.health -= 1
        pet.happiness -= 1
        pet.check_limits()
        pet.last_interaction = time.time()
        pet.save_pet()
        
        if pet.hunger >= 100 or pet.health <= 0 or pet.happiness <= 0:
            print(f"{pet.name} est mort... Réinitialisation.")
            pet = tamagotchi.Tamagotchi("Nouvel ami")
            pet.save_pet()
            nom_str.set(f"{pet.name} ({pet.species})")
            demander_nom()
            main.reset()
            rafraichir_affichage()
    if pet:
        faim_str.set(str(pet.hunger))
        sante_str.set(str(pet.health))
        joie_str.set(str(pet.happiness))

    root.after(30, tick)



load_pet_tk()
if pet: nom_str.set(f"{pet.name} ({pet.species})")
if not os.path.exists("blob_save.csv"):
    demander_nom()
root.after(100, tick)
root.mainloop()