from items import ITEMS

# mostly temp
flags = {
    "quest_accepted": False,
    "has_ember": False,
    "finished": False,
    "got_seeds": False,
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
        return "Quest complete! Explore freely"
    if flags["has_ember"]:
        return "Quest: Return the ember to the Elder"
    if flags["quest_accepted"]:
        return "Quest: Find the ember in the Hollow Cave"
    return "Quest: Talk to the Elder"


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