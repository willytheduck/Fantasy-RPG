from items import ITEMS

# mostly temp
flags = {
    "quest_accepted": False,
    "has_ember": False,
    "finished": False,
    "got_seeds": False,
    "boss1": False,
    "boss2": False,
    "boss3": False,
    "collector_done": False,
}


def elder_lines():
    if flags["finished"]:
        return [
            "* The Keep is walking beautifully. Listen to those iron legs!",
            "* Thank you, little one. Cinderwick will remember you.",
        ]
    if flags["has_ember"]:
        return [
            "* You found it! And it's still warm...",
            "* The Keep shudders. One iron leg lifts, then another. We're moving again!",
            "* Thank you, little one. Come, let's watch it walk.",
        ]
    if flags["quest_accepted"]:
        return [
            "* The Keep is still silent. Head east to the Hollow Cave.",
            "* And remember: you can always talk to monsters. Sometimes that's stronger than a sword.",
        ]
    return [
        "* Ah, a new face! Welcome to Cinderwick, little one.",
        "* Our home is the Wandering Keep, a castle that walks on iron legs. It has carried us across the mountain for a hundred years",
        "* But three nights ago, its fire spirit went quiet. The Keep stopped mid-step. Everyone is... a little nervous.",
        "* The spirit's ember fell into the Hollow Cave to the east. Bring it back, and the Keep will walk again.",
        "* Be careful. The monsters down there aren't evil, just very, very confused.",
        "* Take these coins for supplies. (You received 25 coins.)",
    ]


def shop_lines():
    return [
        "* Yokoso watashi no Smoldering Spoon! Everything here is slightly warm.",
        "* Prices are fair. Mostly (hehe..). Take a look!",
    ]


def quest_txt():
    if flags["finished"]:
        return "Quest complete! NICE! You now can explore freely"
    if flags["has_ember"]:
        return "Quest: Return the ember to the Elder"
    if flags["quest_accepted"]:
        if not flags["boss1"]:
            return "Quest: Search the Hollow Cave"
        if not flags["boss2"]:
            return "Quest: Explore the Mossy Grotto"
        if not flags["boss3"]:
            return "Quest: Explore the Frost Mine"
        return "Quest: Return to the Elder"
    return "Quest: Talk to the Elder"

BOSSES = {
    "Warden of Ash": {
        "flag": "boss1",
        "drop": "Ash Heart",
        "lines": [
            "* The Warden of Ash crumbles into warm, quiet ash.",
            "* It was only keeping something warm. You can almost hear it say sorry.", 
            "* In the ash lies a glowing lump. (You got the Ash Heart!)",
            "* Far away, a mossy crack in the town wall creaks open. (Mossy Grotto unlocked (nice!).)"
        ],
    },
    "Mosswood Matron": {
        "flag": "boss2",
        "drop": "Moss Heart",
        "lines": [
            "* The Mosswood Matron sighs and settles into the soil for a nap.",
            "* Something soft and green glows where she stood. (You got the Moss Heart!)", 
            "* A cold wind whistles from the old mine shaft in town. (Frost Mine unlocked. (GG!).)"
        ],
    },
    "Frostbound Colossus": {
        "flag": "boss3", 
        "drop": "Frost Core",
        "lines": [
            "* The frostbound Colossus finally takes its next step, and the ice cracks.",
            "* It melts into a quiet puddle. A cold crystal remains. (You got the Frost Core!)",
            "* Three hearts. The Elder will want to hear about this. ",
        ]
    }
}


# name, price, desc
SHOP_STOCK = [
    (ITEMS[n].name, ITEMS[n].price, ITEMS[n].desc)
    for n in ("Star-berry Tea", "Iron Spoon", "Patchwork Cloak")
]

def gardener_lines():
    if not flags["got_seeds"]:
        return["* Oh, a new face on the farm! The soil is gooood, it just needs a hoe...",
               "* Here, take these radish seeds. (You received 3 Radish Seeds Wooo!)",
               "* Plant them in tilled soil. A day here is 24 real life minutes, so be patient!",
               ]
    return[
        "* Crops need time, not talent. Sell me what you grow!", 
        "* Or buy seeds. Everything starts as a seed..",
    ]

SEED_STOCK = [
    (ITEMS[n].name, ITEMS[n].price, ITEMS[n].desc)
    for n in ("Radish Seed", "Carrot Seed", "Pumpkin Seed")
]

COLLECTOR_GOALS = [
    ("Wood", 25),
    ("Stone", 15),
    ("Radish", 10),
    ("Carrot", 8),
    ("Pumpkin", 5),
    ("Copper Ore", 10),
    ("Iron Ore", 10),
    ("Silver Ore", 10),
]