from items import ITEMS, ROCKET_PARTS, has_rocket
from settings import FUEL_MIN, FUEL_MARS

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
    "furnace_open": False,
    "rocket_built": False,
    "moon_unlocked": False,
    "mars_unlocked": False,
    "space_talked": False,
    "moon_boss": False,
    "mars_boss": False,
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
    if flags["furnace_open"]:
        return [
            "* The furnace door is open. The Keep's fire spirit is down there somewhere.",
            "* Be careful, little one. The silence down there is heavy. But is isn't evil.",
        ]
    if flags["boss1"] and flags["boss2"] and flags["boss3"]:
        return [
            "* Is that... the Ash Heart? The Moss Heart? The Frost Core?!",
            "* Three warm things from three quiet places. The Keep's furnace has been waiting for exactly this.",
            "* I'll carry then down to the cellar. The furnace door will open for you.",
            "* But something has settled in the furnace, little one. Something very quiet.",
        ]
    if flags["quest_accepted"]:
        return [
            "* The Keep is still silent. Three places hold what it lost: the Hollow Cave, the Mossy Grotto and the Frost Mine.",
            "* Each one guards a heart. Bring all three back to me.",
            "* And remember: you can always talk to monsters. Sometimes that's stronger than a sword.",
            "* Check the Cutting Board, Cooking Pot, and Adventurer Counter in town to brew potions and earn coins.",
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
        if not flags["rocket_built"]:
            return "Quest: Help the Scientist build a rocket!"
        return "Space unlocked! Explore & gather fuel"
    if flags["has_ember"]:
        return "Quest: Return the ember to the Elder"
    if flags["furnace_open"]:
        return "Quest: Face the silence in the furnace"
    if flags["quest_accepted"]:
        if flags["boss1"] and flags["boss2"] and flags["boss3"]:
            return "Quest: Show the three hearts to the Elder"
        hearts = sum(1 for k in ("boss1", "boss2", "boss3") if flags[k])
        return "Quest: Find the three hearts (" + str(hearts) + "/3)"
    return "Quest: Talk to the Elder"


BOSSES = {
    "Warden of Ash": {
        "flag": "boss1",
        "drop": "Ash Heart",
        "lines": [
            "* The Warden of Ash crumbles into warm, quiet ash.",
            "* It was only keeping something warm. You can almost hear it say sorry.",
            "* In the ash lies a glowing lump. (You got the Ash Heart!)",
            "* Far away, a mossy crack in the town wall creaks open. (Mossy Grotto unlocked (nice!).)",
        ],
    },
    "Mosswood Matron": {
        "flag": "boss2",
        "drop": "Moss Heart",
        "lines": [
            "* The Mosswood Matron sighs and settles into the soil for a nap.",
            "* Something soft and green glows where she stood. (You got the Moss Heart!)",
            "* A cold wind whistles from the old mine shaft in town. (Frost Mine unlocked. (GG!).)",
        ],
    },
    "Frostbound Colossus": {
        "flag": "boss3",
        "drop": "Frost Core",
        "lines": [
            "* The frostbound Colossus finally takes its next step, and the ice cracks.",
            "* It melts into a quiet puddle. A cold crystal remains. (You got the Frost Core!)",
            "* Three hearts. The Elder will want to hear about this. ",
        ],
    },
    "The Hush": {
        "flag": "has_ember",
        "lines": [
            "* The Hush lets out its long, held breath.",
            "* It was never angry. The keep was silent for so long that the silence forgor how to leave.",
            "* In the furnace, a tiny ember glows. The three hearts warm it, and it hums like a kettle.",
            "* You carefully pick it up. (Quest updated.)",
        ],
    },
    "Lunar Titan": {
        "flag": "moon_boss",
        "drop": "Lunar Ore",
        "lines": [
            "* The Lunar Titan crumbles into glowing moonstone (oo shiny..)",
            "* You gather some pure Lunar Ore from its core!",
        ],
    },
    "Mars Overlord": {
        "flag": "mars_boss",
        "drop": "Martian Ore",
        "lines": [
            "* The Mars Overlord kneels in the red dust.",
            "* Its crimson core cools into rich Martian Ore!",
        ],
    },
}


# name, price, desc
SHOP_STOCK = [
    (ITEMS[n].name, ITEMS[n].price, ITEMS[n].desc)
    for n in ("Star-berry Tea", "Iron Spoon", "Patchwork Cloak", "Oil Detector")
]


def gardener_lines():
    if not flags["got_seeds"]:
        return [
            "* Oh, a new face on the farm! The soil is gooood, it just needs a hoe...",
            "* Here, take these radish seeds. (You received 3 Radish Seeds Wooo!)",
            "* Plant regular seed up top, and special alchemy seeds in the purpble beds below!",
            "* A day here is 24 real life minutes, so be patient alright!",
        ]
    return [
        "* Crops need time, not talent. Sell me what you grow!",
        "* Or buy seeds. Everything starts as a seed..",
    ]


SEED_STOCK = [
    (ITEMS[n].name, ITEMS[n].price, ITEMS[n].desc)
    for n in (
        "Radish Seed",
        "Carrot Seed",
        "Corn Seed",
        "Sunberry Seed",
        "Lemon Seed",
        "Pepper Seed",
        "Nightcap Spore",
        "Bitter Seed",
        "Compost",
    )
]

COLLECTOR_GOALS = [
    ("Wood", 25),
    ("Stone", 15),
    ("Radish", 10),
    ("Carrot", 8),
    ("Corn", 5),
    ("Copper Ore", 10),
    ("Iron Ore", 10),
    ("Silver Ore", 10),
]
ARCADE_PRIZES = [
    (1000, "Star-berry Tea", 3),
    (2500, "Carrot Stew", 2),
    (5000, "Corn Pie", 2),
]


def scientist_lines(player):
    inv = player.inventory
    fuel = inv.get("Rocket Fuel", 0)
    if flags["rocket_built"]:
        return [
            "* The rocket is fueled and huming on the pad!",
            "* You have "
            + str(fuel)
            + " Rocket Fuel. (Need "
            + str(FUEL_MIN)
            + " for Moon, "
            + str(FUEL_MARS)
            + " for Mars.)",
        ]
    if has_rocket(inv):
        return [
            "* Wait a sec... are those a Thruster, Hull Plate, and Control Ship?!",
            "* I've ever build a spaceship using those parts. And I can finish it right away!",
            "* Remember: you need at least "
            + str(FUEL_MIN)
            + " Rocket Fuel to make it through the asteroids.",
        ]
    if not flags["space_talked"]:
        return [
            "* Greetings my friend! I'm the town Scientiest, and that frame beside me is a Spaceship.",
            "* To finish it, I need 3 parts: a Thruster, a Hull Plate, and a Control Ship.",
            "* Monsters in the caves drop em! You'll also need at least "
            + str(FUEL_MIN)
            + " Rocket Fuel from oil rocks or enemies.",
        ]
    parts = [p + " " + str(min(inv.get(p, 0), 1)) + "/1" for p in ROCKET_PARTS]
    return [
        "* Still missing rocket ingredients! Check the caves and fight monsters:",
        "* "
        + "   ".join(parts)
        + "   (Fuel: "
        + str(fuel)
        + "/"
        + str(FUEL_MIN)
        + " min)",
    ]
