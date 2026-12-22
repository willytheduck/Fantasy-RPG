from items import ITEMS

RECIPES = {
    "Workbench": [
        ("Wooden Axe", {"Wood": 3}),
        ("Wooden Hoe", {"Wood": 4}),
        ("Wooden Pickaxe", {"Wood": 5}),
        ("Watering Can", {"Wood": 3, "Stone": 2}),
        ("Compost", {"Wood": 2}),
        ("Oil Detector", {"Wood": 2, "Stone": 3}),
    ],
    "Kitchen": [
        ("Radish Salad", {"Radish": 2}),
        ("Carrot Stew", {"Carrot": 2, "Radish": 1}),
        ("Corn Pie", {"Corn": 1, "Carrot": 1}),
        ("Sunberry Tart", {"Sunberry": 2}),
        ("Ember Soup", {"Ember Pepper": 2, "Carrot": 1}),
    ],
    "Forge": [
        ("Copper Sword", {"Copper Ore": 3, "Wood": 2}),
        ("Copper Armor", {"Copper Ore": 4, "Wood": 1}),
        ("Iron Sword", {"Iron Ore": 4, "Copper Ore": 1, "Wood": 2}),
        ("Iron Armor", {"Iron Ore": 5, "Wood": 2}),
        ("Silver Sword", {"Silver Ore": 4, "Iron Ore": 2}),
        ("Silver Armor", {"Silver Ore": 5, "Iron Ore": 2}),
        ("Gatherer's Plate", {"Silver Ore": 6, "Iron Ore": 2}),
        ("Lunar Armor", {"Lunar Ore": 5, "Silver Ore": 2}),
        ("Astral Blade", {"Martian Ore": 4, "Lunar Ore": 3}),
        ("Cosmic Aegis", {"Martian Ore": 6, "Lunar Ore": 6, "Silver Ore": 4}),
    ],
}

RECIPE_LOCK = {"Gatherer's Plate": "collector_done"}


def can_craft(inventory, needs):
    return all(inventory.get(n, 0) >= c for n, c in needs.items())


def craft(player, result, needs):
    if (
        ITEMS[result].kind in ("tool", "weapon", "armor")
        and player.inventory.get(result, 0) > 0
    ):
        return False, "You already have a " + result + "."
    if not can_craft(player.inventory, needs):
        return False, "Not enough materials."
    for n, c in needs.items():
        player.inventory[n] -= c
    player.inventory[result] = player.inventory.get(result, 0) + 1
    return True, "Crafted " + result + "!"
