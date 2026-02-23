import random
import time
import os

class Player:
    def __init__(self):
        self.health = 100
        self.max_health = 100
        self.attack = 15
        self.defense = 10
        self.gold = 0
        self.level = 1
        self.xp = 0
        self.inventory = []
        self.position = [0, 0]
    
    def heal(self, amount):
        self.health = min(self.health + amount, self.max_health)
    
    def take_damage(self, amount):
        self.health -= amount
        return self.health > 0
    
    def add_xp(self, amount):
        self.xp += amount
        if self.xp >= self.level * 100:
            self.level_up()
    
    def level_up(self):
        self.level += 1
        self.xp = 0
        self.max_health += 20
        self.health = self.max_health
        self.attack += 5
        self.defense += 3
        print(f"
=== Niveau {self.level} atteint! ===
")
        print("Stats améliorées: PV max {self.max_health}, Attaque {self.attack}, Défense {self.defense}
")

class Enemy:
    def __init__(self, name, health, attack, defense, xp_reward, gold_reward):
        self.name = name
        self.health = health
        self.max_health = health
        self.attack = attack
        self.defense = defense
        self.xp_reward = xp_reward
        self.gold_reward = gold_reward
    
    def take_damage(self, amount):
        self.health -= amount
        return self.health > 0

class Item:
    def __init__(self, name, description, effect):
        self.name = name
        self.description = description
        self.effect = effect

class Dungeon:
    def __init__(self, size):
        self.size = size
        self.grid = [[None for _ in range(size)] for _ in range(size)]
        self.generate_dungeon()
        self.player_start = [0, 0]
        self.exit_pos = [size-1, size-1]
    
    def generate_dungeon(self):
        # Place enemies, items and obstacles randomly
        for i in range(self.size):
            for j in range(self.size):
                rand = random.random()
                if rand < 0.1:  # 10% chance for enemy
                    self.grid[i][j] = self.generate_enemy()
                elif rand < 0.15:  # 5% chance for item
                    self.grid[i][j] = self.generate_item()
                elif rand < 0.2:  # 5% chance for obstacle
                    self.grid[i][j] = "obstacle"
    
    def generate_enemy(self):
        enemies = [
            ("Gobelin", 30, 10, 5, 20, 15),
            ("Orc", 50, 15, 10, 35, 25),
            ("Araignée géante", 25, 12, 3, 15, 10),
            ("Squelette", 40, 13, 8, 30, 20),
            ("Dragon", 100, 25, 20, 100, 50)
        ]
        enemy_data = random.choice(enemies)
        return Enemy(*enemy_data)
    
    def generate_item(self):
        items = [
            ("Potion de soin", "Restaure 30 PV", lambda p: p.heal(30)),
            ("Potion de force", "+10 d'attaque pendant un combat", None),
            ("Épée légendaire", "Augmente l'attaque de 10", lambda p: setattr(p, 'attack', p.attack + 10)),
            ("Bouclier solide", "Augmente la défense de 5", lambda p: setattr(p, 'defense', p.defense + 5))
        ]
        item_data = random.choice(items)
        return Item(*item_data)

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def display_map(dungeon, player):
    clear_screen()
    print("
=== DONJON ===
")
    for i in range(dungeon.size):
        for j in range(dungeon.size):
            if [i, j] == player.position:
                print("P", end=" ")
            elif [i, j] == dungeon.exit_pos:
                print("E", end=" ")
            elif dungeon.grid[i][j] == "obstacle":
                print("#", end=" ")
            elif isinstance(dungeon.grid[i][j], Enemy):
                print("M", end=" ")
            elif isinstance(dungeon.grid[i][j], Item):
                print("I", end=" ")
            else:
                print(".", end=" ")
        print()
    
    print("
Légende: P = Vous, E = Sortie, M = Monstre, I = Objet, # = Obstacle")
    print(f"
PV: {player.health}/{player.max_health} | Niveau: {player.level} | XP: {player.xp}/{player.level * 100} | Or: {player.gold}")
    print("
Commandes: z (haut), s (bas), q (gauche), d (droite), i (inventaire), x (quitter)")

def combat(player, enemy):
    clear_screen()
    print(f"
=== COMBAT CONTRE {enemy.name.upper()} ===")
    print(f"
{enemy.name}: PV {enemy.health}/{enemy.max_health}, Attaque {enemy.attack}, Défense {enemy.defense}")
    
    while True:
        print(f"
Vos PV: {player.health}/{player.max_health}")
        print("
1. Attaquer")
        print("2. Utiliser un objet")
        print("3. Fuir (50% de chance)")
        
        choice = input("
Choix: ")
        
        if choice == "1":
            # Player attack
            damage = max(1, player.attack - enemy.defense // 2)
            enemy.take_damage(damage)
            print(f"
Vous infligez {damage} points de dégâts!")
            
            if not enemy.health > 0:
                print(f"
Vous avez vaincu le {enemy.name}!")
                player.gold += enemy.gold_reward
                player.add_xp(enemy.xp_reward)
                print(f"Vous gagnez {enemy.gold_reward} pièces d'or et {enemy.xp_reward} XP!")
                input("
Appuyez sur Entrée pour continuer...")
                return True
            
            # Enemy attack
            damage = max(1, enemy.attack - player.defense // 2)
            player.take_damage(damage)
            print(f"Le {enemy.name} vous inflige {damage} points de dégâts!")
            
            if not player.health > 0:
                print("
Vous avez été vaincu...")
                return False
        
        elif choice == "2":
            use_item(player)
        
        elif choice == "3":
            if random.random() < 0.5:
                print("
Vous réussissez à fuir!")
                input("
Appuyez sur Entrée pour continuer...")
                return True
            else:
                print("
Échec de la fuite!")
                # Enemy attack when fleeing fails
                damage = max(1, enemy.attack - player.defense // 2)
                player.take_damage(damage)
                print(f"Le {enemy.name} vous inflige {damage} points de dégâts!")
                
                if not player.health > 0:
                    print("
Vous avez été vaincu...")
                    return False
        
        else:
            print("
Choix invalide!")

def use_item(player):
    if not player.inventory:
        print("
Votre inventaire est vide!")
        return
    
    print("
=== INVENTAIRE ===")
    for i, item in enumerate(player.inventory, 1):
        print(f"{i}. {item.name}: {item.description}")
    
    print(f"{len(player.inventory)+1}. Retour")
    
    try:
        choice = int(input("
Choix: ")) - 1
        if choice == len(player.inventory):
            return
        elif 0 <= choice < len(player.inventory):
            item = player.inventory.pop(choice)
            if item.effect:
                item.effect(player)
                print(f"
Vous utilisez {item.name}!")
            else:
                print("
Cet objet ne peut pas être utilisé maintenant.")
        else:
            print("
Choix invalide!")
    except ValueError:
        print("
Entrée invalide!")

def game_loop():
    player = Player()
    dungeon = Dungeon(8)  # 8x8 dungeon
    
    print("
=== DUNGEON EXPLORER ===")
    print("
Vous êtes un aventurier explorant un donjon dangereux.")
    print("Trouvez la sortie tout en survivant aux monstres et en collectant des trésors!")
    input("
Appuyez sur Entrée pour commencer...")
    
    while True:
        display_map(dungeon, player)
        
        # Check if player reached the exit
        if player.position == dungeon.exit_pos:
            print("
Félicitations! Vous avez trouvé la sortie du donjon!")
            print(f"
Score final: Niveau {player.level}, Or {player.gold}, XP {player.xp}")
            break
        
        # Check player health
        if player.health <= 0:
            print("
Game Over! Vous avez été vaincu...")
            break
        
        # Get player input
        move = input("
Action: ").lower()
        
        new_position = player.position.copy()
        
        if move == "z" and new_position[0] > 0:
            new_position[0] -= 1
        elif move == "s" and new_position[0] < dungeon.size - 1:
            new_position[0] += 1
        elif move == "q" and new_position[1] > 0:
            new_position[1] -= 1
        elif move == "d" and new_position[1] < dungeon.size - 1:
            new_position[1] += 1
        elif move == "i":
            use_item(player)
            continue
        elif move == "x":
            print("
Merci d'avoir joué!")
            break
        else:
            print("
Commande invalide ou mouvement impossible!")
            continue
        
        # Check what's in the new position
        cell_content = dungeon.grid[new_position[0]][new_position[1]]
        
        if cell_content == "obstacle":
            print("
Il y a un obstacle sur votre chemin!")
        else:
            player.position = new_position
            
            if isinstance(cell_content, Enemy):
                print(f"
Vous rencontrez un {cell_content.name}!")
                result = combat(player, cell_content)
                if result:
                    dungeon.grid[new_position[0]][new_position[1]] = None
                else:
                    break
            
            elif isinstance(cell_content, Item):
                print(f"
Vous trouvez {cell_content.name}!")
                player.inventory.append(cell_content)
                dungeon.grid[new_position[0]][new_position[1]] = None
                input("
Appuyez sur Entrée pour continuer...")

if __name__ == "__main__":
    game_loop()