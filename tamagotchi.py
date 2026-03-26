import os
import random
import time
import csv

class Tamagotchi:
    def __init__(self, name):
        self.name = name
        self.hunger = 50
        self.health = 50
        self.happiness = 50
        self.species = random.choice(["Blob", "Blobette", "Blobby"])
        self.speed = random.randint(1, 10)
        self.personality = random.choice(["Cheerful", "Grumpy", "Lazy", "Energetic"])
        self.age = 0
        self.birthday = time.time()
        self.last_interaction = time.time()
        self.interaction_count = 0
    
    def check_stats(self):
        print(f"Name: {self.name}")
        print(f"Species: {self.species}")
        print(f"Age (days): {self.age}")
        print(f"Birthday: {time.ctime(self.birthday)}")
        print(f"Personality: {self.personality}")
        print(f"Speed: {self.speed}")
        print(f"Hunger: {self.hunger}")
        print(f"Health: {self.health}")
        if self.happiness > 70:
            self.mood = "Happy"
        elif self.happiness < 30:
            self.mood = "Sad"
        else:
            self.mood = "Neutral"
        print(f"Mood: {self.mood}")
        print(f"Last Interaction: {time.ctime(self.last_interaction)}")
        print(f"Interaction Count: {self.interaction_count}")

    def feed(self):
        self.hunger -= 10
        self.happiness += 10
        self.interaction_count += 1
        self.check_limits()

    def heal(self):
        self.health += 10
        self.happiness += 5
        self.interaction_count += 1
        self.check_limits()

    def play(self):
        self.hunger += 10
        self.happiness += 20
        self.interaction_count += 1
        self.check_limits()

    def check_limits(self):
        self.hunger = max(0, min(100, self.hunger))
        self.health = max(0, min(100, self.health))
        self.happiness = max(0, min(100, self.happiness))

    def status(self):
        print(f"Name: {self.name}")
        print(f"Hunger: {self.hunger}")
        print(f"Health: {self.health}")

        if self.happiness > 70:
            self.mood = "Happy"
        elif self.happiness < 30:
            self.mood = "Sad"
        else:
            self.mood = "Neutral"
        print(f"Mood: {self.mood}")
    
    def save_pet(pet):
        with open("blob_save.csv", "w", newline="") as f:
            writer = csv.writer(f)

            writer.writerow([
                "name",
                "species",
                "hunger",
                "health",
                "happiness",
                "speed",
                "personality",
                "age",
                "birthday",
                "last_interaction",
                "interaction_count"
            ])

            writer.writerow([
                pet.name,
                pet.species,
                pet.hunger,
                pet.health,
                pet.happiness,
                pet.speed,
                pet.personality,
                pet.age,
                pet.birthday,
                pet.last_interaction,
                pet.interaction_count
            ])


def main():
    if not os.path.exists("blob_save.csv"):
        name = input("Enter the blob's name: ")
        pet = Tamagotchi(name)
        pet.save_pet()

    else:
        with open("blob_save.csv", "r") as f:
            reader = csv.reader(f)
            header = next(reader)
            data = next(reader)

        pet = Tamagotchi(data[0])
        pet.species = data[1]
        pet.hunger = int(data[2])
        pet.health = int(data[3])
        pet.happiness = int(data[4])
        pet.speed = int(data[5])
        pet.personality = data[6]
        pet.birthday = float(data[8])
        pet.age = int((time.time() - pet.birthday) / (60 * 60 * 24))
        pet.last_interaction = time.time() #quand on charge le blob c'est le temps actuel pour pas qu'il meurt...
        pet.interaction_count = int(data[10])
        

    while True:
        if time.time() - pet.last_interaction > 60:
            pet.hunger += 5
            pet.health -= 5
            pet.happiness -= 5
            pet.save_pet()
            
        pet.status()

        action = input("What would you like to do? : ")

        if action == "help":
            print("Available actions: feed, heal, play, save, check_stats, exit")
        elif action == "feed":
            pet.feed()
            pet.save_pet()
        elif action == "heal":
            pet.heal()
            pet.save_pet()
        elif action == "play":
            pet.play()
            pet.save_pet()
        elif action == "check_stats":
            pet.check_stats()
            pet.save_pet()
        elif action == "save":
            pet.save_pet()
            print("Game saved!")
        elif action == "exit":
            print("Bye bye ≽՞•ﻌ•՞≼ ...")
            break

        else:
            print("Available actions: feed, heal, play, save, check_stats,exit")

        if pet.happiness <= 0:
            print(f"{pet.species} {pet.name} fell into depression and died...")
            if os.path.exists("blob_save.csv"):
                os.remove("blob_save.csv")
            print("Game over.")
            break

        elif pet.hunger >= 100 or pet.health <= 0:
            print(f"{pet.species} {pet.name} died of hunger...")
            if os.path.exists("blob_save.csv"):
                os.remove("blob_save.csv")
            print("Game over.")
            break

    


if __name__ == "__main__":
    main()