import os
import random
import time
import csv

# Variables globales pour le blob
pet_name = ""
pet_species = ""
pet_hunger = 50
pet_health = 50
pet_happiness = 50
pet_speed = 5
pet_personality = ""
pet_age = 0
pet_birthday = 0.0
pet_last_interaction = 0.0
pet_interaction_count = 0

def init_new_pet(name):
    global pet_name, pet_species, pet_hunger, pet_health, pet_happiness
    global pet_speed, pet_personality, pet_age, pet_birthday, pet_last_interaction, pet_interaction_count
    
    pet_name = name
    pet_hunger = 50
    pet_health = 50
    pet_happiness = 50
    pet_species = random.choice(["Blob", "Blobette", "Blobby"])
    pet_speed = random.randint(1, 10)
    pet_personality = random.choice(["Cheerful", "Grumpy", "Lazy", "Energetic"])
    pet_age = 0
    pet_birthday = time.time()
    pet_last_interaction = time.time()
    pet_interaction_count = 0

def check_limits():
    global pet_hunger, pet_health, pet_happiness
    if pet_hunger < 0: pet_hunger = 0
    if pet_hunger > 100: pet_hunger = 100
    if pet_health < 0: pet_health = 0
    if pet_health > 100: pet_health = 100
    if pet_happiness < 0: pet_happiness = 0
    if pet_happiness > 100: pet_happiness = 100

def feed():
    global pet_hunger, pet_happiness, pet_interaction_count, pet_last_interaction
    pet_hunger -= 10
    pet_happiness += 10
    pet_interaction_count += 1
    pet_last_interaction = time.time()
    check_limits()

def heal():
    global pet_health, pet_happiness, pet_interaction_count, pet_last_interaction
    pet_health += 10
    pet_happiness += 5
    pet_interaction_count += 1
    pet_last_interaction = time.time()
    check_limits()

def play():
    global pet_hunger, pet_happiness, pet_interaction_count, pet_last_interaction
    pet_hunger += 10
    pet_happiness += 20
    pet_interaction_count += 1
    pet_last_interaction = time.time()
    check_limits()

def check_stats():
    print(f"Name: {pet_name}")
    print(f"Species: {pet_species}")
    print(f"Age (days): {pet_age}")
    print(f"Birthday: {time.ctime(pet_birthday)}")
    print(f"Personality: {pet_personality}")
    print(f"Speed: {pet_speed}")
    print(f"Hunger: {pet_hunger}")
    print(f"Health: {pet_health}")
    if pet_happiness > 70:
        mood = "Happy"
    elif pet_happiness < 30:
        mood = "Sad"
    else:
        mood = "Neutral"
    print(f"Mood: {mood}")
    print(f"Last Interaction: {time.ctime(pet_last_interaction)}")
    print(f"Interaction Count: {pet_interaction_count}")

def status():
    global pet_name, pet_hunger, pet_health, pet_happiness
    print(f"Name: {pet_name}")
    print(f"Hunger: {pet_hunger}")
    print(f"Health: {pet_health}")

    if pet_happiness > 70:
        mood = "Happy"
    elif pet_happiness < 30:
        mood = "Sad"
    else:
        mood = "Neutral"
    print(f"Mood: {mood}")

def save_pet():
    global pet_name, pet_species, pet_hunger, pet_health, pet_happiness
    global pet_speed, pet_personality, pet_age, pet_birthday, pet_last_interaction, pet_interaction_count
    with open("blob_save.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "name", "species", "hunger", "health", "happiness", "speed", 
            "personality", "age", "birthday", "last_interaction", "interaction_count"
        ])
        writer.writerow([
            pet_name, pet_species, pet_hunger, pet_health, pet_happiness, pet_speed, 
            pet_personality, pet_age, pet_birthday, pet_last_interaction, pet_interaction_count
        ])

def load_pet():
    global pet_name, pet_species, pet_hunger, pet_health, pet_happiness
    global pet_speed, pet_personality, pet_age, pet_birthday, pet_last_interaction, pet_interaction_count
    
    if not os.path.exists("blob_save.csv"):
        init_new_pet("Blobby")
        save_pet()
    else:
        try:
            with open("blob_save.csv", "r") as f:
                reader = csv.reader(f)
                header = next(reader)
                data = next(reader)

            pet_name = data[0]
            pet_species = data[1]
            pet_hunger = int(float(data[2]))
            pet_health = int(float(data[3]))
            pet_happiness = int(float(data[4]))
            pet_speed = int(float(data[5]))
            pet_personality = data[6]
            pet_age = int(float(data[7]))
            pet_birthday = float(data[8])
            pet_last_interaction = time.time() # To keep it alive immediately after load
            pet_interaction_count = int(float(data[10]))
        except Exception as e:
            init_new_pet("Défaut")
            save_pet()

def main():
    global pet_hunger, pet_health, pet_happiness, pet_last_interaction
    load_pet()

    while True:
        if time.time() - pet_last_interaction > 60:
            pet_hunger += 5
            pet_health -= 5
            pet_happiness -= 5
            save_pet()
            
        status()

        action = input("What would you like to do? : ")

        if action == "help":
            print("Available actions: feed, heal, play, save, check_stats, exit")
        elif action == "feed":
            feed()
            save_pet()
        elif action == "heal":
            heal()
            save_pet()
        elif action == "play":
            play()
            save_pet()
        elif action == "check_stats":
            check_stats()
            save_pet()
        elif action == "save":
            save_pet()
            print("Game saved!")
        elif action == "exit":
            print("Bye bye ≽՞•ﻌ•՞≼ ...")
            break
        else:
            print("Available actions: feed, heal, play, save, check_stats,exit")

        if pet_happiness <= 0:
            print(f"{pet_species} {pet_name} fell into depression and died...")
            if os.path.exists("blob_save.csv"):
                os.remove("blob_save.csv")
            print("Game over.")
            break

        elif pet_hunger >= 100 or pet_health <= 0:
            print(f"{pet_species} {pet_name} died of hunger...")
            if os.path.exists("blob_save.csv"):
                os.remove("blob_save.csv")
            print("Game over.")
            break

if __name__ == "__main__":
    main()