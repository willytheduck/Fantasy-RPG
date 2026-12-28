import random
from items import Item
from padoru import cfg, data

GIFT_ITEMS = [
    Item("Gift Wrap", "material", 0, 8, "Festive paper dropped by winter foes."),
    Item("Candy Blade", "weapon", 9, 0, "+9 ATK. Minty sharp!"),
    Item("Santa Hat", "armor", 11, 0, "+11 DEF. Peak Padoru drip."),  # absolute cinema
    Item("Holiday Feast", "heal", 50, 0, "Heals 50 HP. Cures all & +50 OD! (OP)"),
]
GIFT_RECIPES = [
    ("Candy Blade", {"Gift Wrap": 4, "Sugar Cane": 3}),
    ("Festive Scarf", {"Gift Wrap": 5, "Frost Berry": 2}),
    ("Santa Hat", {"Gift Wrap": 8, "Cocoa Bean": 3, "Mint Leaf": 3}),
    ("Holiday Feast", {"Gift Wrap": 3, "Hot Cocoa": 1, "Peppermint Tea": 1}),
    ("Rocket Fuel", {"Gift Wrap": 3}),
]
DROP_RATE = {
    "Snow Goblin": (0.60, 1, 2),
    "Gift Slime": (1.00, 1, 3),
    "Jingle Mimic": (1.00, 2, 3),
    "NERO PADORU": (1.00, 3, 5),
}


def reg_gift(items, recipes, adventure):
    for it in GIFT_ITEMS:
        items.setdefault(it.name, it)
    data.PADORU_BUFFS.setdefault("Holiday Feast", {"clear_all": True, "od": 50})
    if cfg.PADORU_EVENT:
        recipes["Gift Table"] = list(GIFT_RECIPES)
        if not any(a["who"].startswith("Jingle ") for a in adventure):
            adventure.append(
                {
                    "who": "Jingle (Snow Scout)",
                    "dun": "Padoru Rift",
                    "col": (220, 75, 85),
                }
            )


def roll_drop(enemy, player):
    row = DROP_RATE.get(enemy.name)
    if not row:
        return ""
    chance, lo, hi = row
    if random.random() < chance:
        n = random.randint(lo, hi)
        player.gather("Gift Wrap", n)
        return " +" + str(n) + " Gift Wrap!"
    return ""


def advent_reward(player):
    pool = [
        ("coins", 35, "35 coins"),
        ("item", "Gift Wrap", "2 Gift Wrap", 2),
        ("item", "Hot Cocoa", "1 Hot Cocoa", 1),
        ("item", "Peppermint Tea", "1 Peppermint Tea", 1),
        ("item", "Cocoa Seed", "2 Cocoa Seed", 2),
        ("item", "Frost Berry Seed", "2 Frost Berry Seeds", 2),
    ]
    pick = random.choice(pool)
    if pick[0] == "coins":
        player.coins += pick[1]
        return pick[2]
    player.inventory[pick[1]] = player.inventory.get(pick[1], 0) + pick[3]
    return pick[2]
