from items import Item

PADORU_MEALS = ("Hot Cocoa", "Peppermint Tea", "Frost Berry Tart")
PADORU_BUFFS = {
    "Hot Cocoa": {"clears": "chill", "atk_up": 2, "od": 15},
    "Peppermint Tea": {"clears": "earworm", "od": 30},
    "Frost Berry Tart": {"od": 35, "atk_up": 1},
}

NEW_ITEMS = [  # specific for padoru dimension only (will decide later)
    Item("Cocoa Seed", "seed", 0, 12, "Winter bed only. Rich bitter bean."),
    Item("Mint Seed", "seed", 0, 10, "Winter bed only. Minttyy brrrr."),
    Item(
        "Frost Berry Seed",
        "seed",
        0,
        14,
        "Winter bed only. Sweet + ice + berry good combos.",
    ),
    Item(
        "Sugar Cane Seed",
        "seed",
        0,
        12,
        "Winter bed only. Striped bamboo with pure sugar bomb.",
    ),
    Item("Cocoa Bean", "ingredient", 0, 24, "Too bitter raw. Cook or slice it first!"),
    Item("Mint Leaf", "crop", 2, 20, "Minttyy. Can be eaten raw."),
    Item(
        "Frost Berry",
        "crop",
        4,
        26,
        "Chilly sweet berry. Can be eaten raw just like blueberry but cool.",
    ),
    Item("Sugar Cane", "crop", 3, 22, "Sugar Bomb full of water. Can be eaten raw."),
    Item(
        "Hot Cocoa",
        "heal",
        26,
        0,
        "Heals 26 HP, ahhh a warm chocolate in winter season.",
    ),
    Item(
        "Peppermint Tea",
        "heal",
        22,
        0,
        "Heals 22 HP. What a great tea to clear earworm.",
    ),
    Item("Frost Berry Tart", "heal", 34, 0, "Heals 34 HP. A tart."),
]

NEW_ING_META = {
    "Cocoa Bean": {
        "flavor": "bitter",
        "color": (135, 82, 55),
        "edible_raw": False,
        "raw_heal": 0,
        "potency": 10,
    },
    "Mint Leaf": {
        "flavor": "sour",
        "color": (110, 225, 175),
        "edible_raw": True,
        "raw_heal": 2,
        "potency": 9,
    },
    "Frost Berry": {
        "flavor": "sweet",
        "color": (120, 195, 250),
        "edible_raw": True,
        "raw_heal": 4,
        "potency": 9,
    },
    "Sugar Cane": {
        "flavor": "sweet",
        "color": (240, 100, 120),
        "edible_raw": True,
        "raw_heal": 3,
        "potency": 8,
    },
}

NEW_CROPS = {
    "Cocoa Seed": {
        "crop": "Cocoa Bean",
        "days": 1,
        "xp": 7,
        "color": (135, 82, 55),
        "winter": True,
    },
    "Mint Seed": {
        "crop": "Mint Leaf",
        "days": 1,
        "xp": 6,
        "color": (110, 225, 175),
        "winter": True,
    },
    "Frost Berry Seed": {
        "crop": "Frost Berry",
        "days": 2,
        "xp": 9,
        "color": (120, 195, 250),
        "winter": True,
    },
    "Sugar Cane Seed": {
        "crop": "Sugar Cane",
        "days": 2,
        "xp": 8,
        "color": (240, 100, 120),
        "winter": True,
    },
}

NEW_RECIPES = [
    ("Hot Cocoa", {"Cocoa Bean": 1, "Sugar Cane": 1}),
    ("Peppermint Tea", {"Mint Leaf": 2}),
    ("Frost Berry Tart", {"Frost Berry": 2, "Sugar Cane": 1}),
]

SEED_STOCK = [(it.name, it.price, it.desc) for it in NEW_ITEMS if it.kind == "seed"]


def reg_data(items, ing_meta, heal_verb, crops, recipes, include_recipes=True):
    # alwaus regis
    for it in NEW_ITEMS:
        items.setdefault(it.name, it)
    # var for cookscene
    for base in PADORU_MEALS:
        b = items[base]
        g_hp = int(b.value * 1.5)
        s_hp = max(4, int(b.value * 0.7))
        items.setdefault(
            "Golden " + base,
            Item(
                "Golden " + base,
                "heal",
                g_hp,
                0,
                "Restores " + str(g_hp) + " HP. Masterfully cozy!",
            ),
        )
        items.setdefault(
            "Scorched " + base,
            Item(
                "Scorched " + base,
                "heal",
                s_hp,
                0,
                "Restores " + str(s_hp) + " HP. Extra toasty...",
            ),
        )
        PADORU_BUFFS.setdefault("Golden " + base, PADORU_BUFFS[base])
        PADORU_BUFFS.setdefault("Scorched " + base, PADORU_BUFFS[base])
    for name in ("Hot Cocoa", "Peppermint Tea"):
        heal_verb.setdefault(name, "drink")
        heal_verb.setdefault("Golden " + name, "drink")
        heal_verb.setdefault("Scorched " + name, "drink")
    ing_meta.update(NEW_ING_META)
    crops.update(NEW_CROPS)
    if include_recipes:
        kitchen = recipes.setdefault("Kitchen", [])
        have = {r[0] for r in kitchen}
        for row in NEW_RECIPES:
            if row[0] not in have:
                kitchen.append(row)
