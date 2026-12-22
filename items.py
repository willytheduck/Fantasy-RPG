class Item:
    def __init__(self, name, kind, value, price, desc):
        self.name = name
        self.kind = kind
        self.value = value
        self.price = price
        self.desc = desc


ITEMS = {
    "Star-berry Tea": Item("Star-berry Tea", "heal", 12, 10, "Restores 12 HP."),
    "Iron Spoon": Item(
        "Iron Spoon", "weapon", 2, 20, "+2 attack. A questionable weapon."
    ),
    "Patchwork Cloak": Item(
        "Patchwork Cloak", "armor", 1, 30, "+1 defense. Slightly warm."
    ),
    "Wood": Item("Wood", "material", 0, 2, "Sturdy. Smells like a forest."),
    "Stone": Item("Stone", "material", 0, 2, "A rock. It's a good rock."),
    "Wooden Axe": Item("Wooden Axe", "tool", 1, 0, "Chops trees faster."),
    "Wooden Hoe": Item("Wooden Hoe", "tool", 1, 0, "Tills soil for planting"),
    "Wooden Pickaxe": Item("Wooden Pickaxe", "tool", 1, 0, "Breaks rocks and ore."),
    "Radish Seed": Item(
        "Radish Seed", "seed", 0, 4, "Plant in tilled soil. Ready in 1 day."
    ),
    "Carrot Seed": Item(
        "Carrot Seed", "seed", 0, 8, "Plant in tilled soil. Ready in 2 days."
    ),
    "Corn Seed": Item(
        "Corn Seed", "seed", 0, 15, "Plant in tilled soil. Ready in 3 days"
    ),
    "Radish": Item(
        "Radish", "crop", 0, 8, "Crunchy and a little spicy. Can be eaten raw."
    ),
    "Carrot": Item(
        "Carrot",
        "crop",
        0,
        18,
        "Sweet and very orange. Good for eyesight. Can be eaten raw.",
    ),
    "Corn": Item(
        "Corn", "crop", 0, 40, "Big. Heavy. Spooky. Proud of itself. Bitter outside."
    ),
    "Radish Salad": Item("Radish Salad", "heal", 10, 0, "Restores 10 HP. Crunchy."),
    "Carrot Stew": Item(
        "Carrot Stew", "heal", 20, 0, "Restores 20 HP. Warm and filling."
    ),
    "Corn Pie": Item("Corn Pie", "heal", 35, 0, "Restores 35 HP. Slightly spooky.."),
    "Ash Heart": Item("Ash Heart", "ingredient", 0, 0, "Still warm. Hums faintly."),
    "Moss Heart": Item(
        "Moss Heart", "ingredient", 0, 0, "Soft, green and weirdly calm."
    ),
    "Frost Core": Item(
        "Frost Core", "ingredient", 0, 0, "Cold enough to hurt. Beautiful though."
    ),
    "Copper Ore": Item("Copper Ore", "material", 0, 6, "Reddish and a bit warm."),
    "Iron Ore": Item("Iron Ore", "material", 0, 10, "Heavy and dull. Good for tools."),
    "Silver Ore": Item("Silver Ore", "material", 0, 16, "Shiny. It knows it."),
    "Copper Sword": Item(
        "Copper Sword", "weapon", 4, 0, "+4 attack. Warm from the forge."
    ),
    "Copper Armor": Item("Copper Armor", "armor", 2, 0, "+2 defense. Clanky."),
    "Iron Sword": Item("Iron Sword", "weapon", 7, 0, "+7 attack. Honest and heavy."),
    "Iron Armor": Item("Iron Armor", "armor", 4, 0, "+4 defense. Very serious."),
    "Silver Sword": Item(
        "Silver Sword", "weapon", 10, 0, "+10 attack. Practically glows."
    ),
    "Silver Armor": Item("Silver Armor", "armor", 6, 0, "+6 defense. Fancy.."),
    "Gatherer's Plate": Item(
        "Gatherer's Plate",
        "armor",
        9,
        0,
        "+9 defense. Made from everything you gathered.",
    ),
    "Sunberry Seed": Item(
        "Sunberry Seed", "seed", 0, 10, "Plant in lower farm beds. Sweet but bland."
    ),
    "Lemon Seed": Item(
        "Lemon Seed", "seed", 0, 12, "Plant in lower farm beds. Sour (teto no like)"
    ),
    "Pepper Seed": Item(
        "Pepper Seed", "seed", 0, 14, "Plant in lower farm beds. Spicy..."
    ),
    "Nightcap Spore": Item(
        "Nightcap Spore", "seed", 0, 16, "Grows in lower beds. Will die if raw"
    ),
    "Bitter Seed": Item(
        "Bitter Seed", "seed", 0, 18, "Grows in lower beds. Inedible raw."
    ),
    "Sunberry": Item(
        "Sunberry", "crop", 3, 18, "Sweet and juicy but bland. Safe to eat raw."
    ),
    "Sour Lemon": Item(
        "Sour Lemon", "crop", 2, 22, "Sharp citrus and sour. Safe to eat raw."
    ),
    "Ember Pepper": Item(
        "Ember Pepper", "crop", 2, 26, "HOT HOT! Can be eaten raw in a pinch"
    ),
    "Nightcap Shroom": Item(
        "Nightcap Shroom", "ingredient", 0, 28, "Poisonous raw! Slice for potions :D"
    ),
    "Bitter Root": Item(
        "Bitter Root", "ingredient", 0, 30, "Too bitter raw. Blend into potions."
    ),
    "Sunberry Tart": Item(
        "Sunberry Tart", "heal", 18, 0, "Restored 18 HP. Sweet and flaky."
    ),
    "Ember Soup": Item("Ember Soup", "heal", 28, 0, "Restores 28 HP. Warms your toes."),
    "Watering Can": Item(
        "Watering Can", "tool", 1, 0, "Waters planted crops to speed growth."
    ),
    "Compost": Item(
        "Compost", "material", 0, 6, "Rich fertilizer. Cuts crop grow time! (yeh)"
    ),
    "Thruster": Item("Thruster", "ingredient", 0, 0, "A heavy rocket engine nozzle."),
    "Hull Plate": Item(
        "Hull Plate", "ingredient", 0, 0, "Heat-resistant alloy plating."
    ),
    "Control Chip": Item(
        "Control Chip", "ingredient", 0, 0, "Navigation chip for spaceflight."
    ),
    "Rocket Fuel": Item(
        "Rocket Fuel", "material", 0, 0, "Refined fuel. Needs 5+ to launch. (wooo)"
    ),
    "Oil Detector": Item(
        "Oil Detector", "tool", 1, 25, "Use [I] or [F] to sense nearby oil ore."
    ),
    "Lunar Ore": Item(
        "Lunar Ore", "material", 0, 24, "Pale crater ore from the moon (ooo magik)"
    ),
    "Martian Ore": Item(
        "Martian Ore",
        "material",
        0,
        36,
        "Dense crimson ore from Mars (looks like a rock :v)",
    ),
    "Lunar Armor": Item("Lunar Armor", "armor", 12, 0, "+12 defense. Can it fly?"),
    "Astral Blade": Item(
        "Astral Blade", "weapon", 15, 0, "+15 attack. Looks liek a sword hm"
    ),
    "Cosmic Aegis": Item(
        "Cosmic Aegis", "armor", 18, 0, "+18 defense. Can you fight cosmic garou?"
    ),
}
for base in ("Radish Salad", "Carrot Stew", "Corn Pie", "Sunberry Tart", "Ember Soup"):
    it = ITEMS[base]
    g_hp = int(it.value * 1.5)
    s_hp = max(4, int(it.value * 0.7))
    ITEMS["Golden " + base] = Item(
        "Golden " + base,
        "heal",
        g_hp,
        0,
        "Restores " + str(g_hp) + " HP. Masterfully cooked! (wow)",
    )
    ITEMS["Scorched " + base] = Item(
        "Scorched " + base,
        "heal",
        s_hp,
        0,
        "Restores " + str(s_hp) + " HP. A bit charred... but still ok.",
    )

TOOL_TYPE = {
    "Wooden Axe": "axe",
    "Wooden Hoe": "hoe",
    "Wooden Pickaxe": "pickaxe",
    "Watering Can": "can",
}
INGREDIENT_META = {
    "Radish": {
        "flavor": "spicy",
        "color": (220, 80, 110),
        "edible_raw": True,
        "raw_heal": 2,
        "potency": 4,
    },
    "Carrot": {
        "flavor": "sweet",
        "color": (240, 140, 40),
        "edible_raw": True,
        "raw_heal": 3,
        "potency": 5,
    },
    "Corn": {
        "flavor": "sweet",
        "color": (240, 140, 40),
        "edible_raw": False,
        "raw_heal": 0,
        "potency": 8,
    },
    "Sunberry": {
        "flavor": "sweet",
        "color": (255, 190, 60),
        "edible_raw": True,
        "raw_heal": 2,
        "potency": 7,
    },
    "Sour Lemon": {
        "flavor": "sour",
        "color": (240, 230, 70),
        "edible_raw": True,
        "raw_heal": 2,
        "potency": 7,
    },
    "Ember Pepper": {
        "flavor": "spicy",
        "color": (235, 65, 50),
        "edible_raw": True,
        "raw_heal": 2,
        "potency": 8,
    },
    "Nightcap Shroom": {
        "flavor": "sour",
        "color": (160, 80, 220),
        "edible_raw": False,
        "raw_heal": 0,
        "potency": 11,
    },
    "Bitter Root": {
        "flavor": "bitter",
        "color": (150, 95, 65),
        "edible_raw": False,
        "raw_heal": 0,
        "potency": 12,
    },
}
HEAL_VERB = {"Star-berry Tea": "drink"}


def tool_power(inventory, tool):
    best = 0
    for n, t in TOOL_TYPE.items():
        if t == tool and inventory.get(n, 0) > 0:
            best = max(best, ITEMS[n].value)
    return best


def ownd_of_kind(inventory, kind):
    return [n for n, it in ITEMS.items() if it.kind == kind and inventory.get(n, 0) > 0]


def count_kind(inventory, kind):
    return sum(inventory.get(n, 0) for n, it in ITEMS.items() if it.kind == kind)


def use_item(player, name):
    it = ITEMS[name]
    s = player.stats

    if it.kind == "heal":
        if s.hp >= s.max_hp:
            return False, "You're at full HP.", 0
        restored = min(it.value, s.max_hp - s.hp)
        s.heal(restored)
        player.inventory[name] -= 1
        verb = HEAL_VERB.get(name, "eat")
        return (
            True,
            "You " + verb + " the " + name + ". Restored " + str(restored) + " HP!",
            restored,
        )
    if name in INGREDIENT_META:
        meta = INGREDIENT_META[name]
        if not meta["edible_raw"]:
            return False, "Inedible raw! Slice or cook it first.", 0
        if s.hp >= s.max_hp:
            return False, "You're at full HP.", 0
        restored = min(meta["raw_heal"], s.max_hp - s.hp)
        s.heal(restored)
        player.inventory[name] -= 1
        return (
            True,
            "You ate the raw " + name + ". +" + str(restored) + " HP.",
            restored,
        )

    if it.kind in ("weapon", "armor"):
        slot = it.kind
        old = player.equipment.get(slot)
        if old == name:
            return False, "You already have the " + name + " equipped.", 0
        if slot == "weapon":
            if old:
                s.attack -= ITEMS[old].value
            s.attack += it.value
            stat = "ATK"
        else:
            if old:
                s.defense -= ITEMS[old].value
            s.defense += it.value
            stat = "DEF"
        player.equipment[slot] = name
        return True, "You equipped the " + name + "! +" + str(it.value) + " " + stat, 0
    if name == "Oil Detector":
        return True, "SCAN_OIL", 0
    if it.kind == "tool":
        return False, "Tools work when you press E near their target.", 0
    return False, "You can't use that.", 0


ROCKET_PARTS = ("Thruster", "Hull Plate", "Control Chip")


def has_rocket(inv):
    return all(inv.get(p, 0) > 0 for p in ROCKET_PARTS)
