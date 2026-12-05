from items import ITEMS
RECIPES = {
    "Workbench": [
        ("Wooden Axe", {"Wood": 3}),
        ("Wooden Hoe", {"Wood": 4}),
        ("Wooden Pickaxe", {"Wood": 5}),
    ],
    "Kitchen": [
        ("Radish Salad", {"Radish": 2}),
        ("Carrot Stew", {"Carrot": 2, "Radish": 1}),
        ("Pumpkin Pie", {"Pumpkin": 1, "Carrot": 1}),
    ],
}

def can_craft(inventory, needs):
    return all(inventory.get(n,0)>=c for n, c in needs.items())

def craft(player,result,needs):
    if ITEMS[result].kind == "tool" and player.inventory.get(result, 0)>0:
        return False, "You already have a " + result + "."
    if not can_craft(player.inventory, needs):
        return False, "Not enough materials."
    for n, c in needs.items():
        player.inventory[n] -= c
    player.inventory[result] = player.inventory.get(result, 0) + 1
    return True, "Crafted " + result + "!"