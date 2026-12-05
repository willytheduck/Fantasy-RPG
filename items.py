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
    "Stone": Item("Stone", "material", 0,2, "A rock. It's a good rock."),
    "Wooden Axe": Item("Wooden Axe", "tool", 1,0, "Chops trees faster."),
    "Wooden Hoe": Item("Wooden Hoe", "tool", 1,0,"Tills soil for planting"),
    "Wooden Pickaxe": Item("Wooden Pickaxe", "tool", 1,0, "Breaks rocks and ore."),
    "Radish Seed": Item("Radish Seed", "seed", 0,4,"Plant in tilled soil. Ready in 1 day."),
    "Carrot Seed": Item("Carrot Seed", "seed", 0,8,"Plant in tilled soil. Ready in 2 days."),
    "Pumpkin Seed": Item("Pumpkin Seed", "seed", 0,15,"Plant in tilled soil. Ready in 3 days"),
    "Radish": Item("Radish", "crop", 0,8,"Crunchy and a little spicy."),
    "Carrot": Item("Carrot", "crop", 0,18, "Sweet and very orange. Good for eyesight."),
    "Pumpkin": Item("Pumpkin", "crop", 0,40,"Big. Heavy. Spooky. Proud of itself"),
    "Radish Salad": Item("Radish Salad", "heal", 10,0,"Restores 10 HP. Crunchy."),
    "Carrot Stew": Item("Carrot Stew", "heal", 20,0, "Restores 20 HP. Warm and filling."),
    "Pumpkin Pie": Item("Pumpkin Pie", "heal", 35,0, "Restores 35 HP. Slightly spooky.."),
    "Ash Heart": Item("Ash Heart", "ingredient", 0,0,"Still warm. Hums faintly."),
    "Moss Heart": Item("Moss Heart", "ingredient", 0,0, "Soft, green and weirdly calm."),
    "Frost Core": Item("Frost Core", "ingredient", 0,0, "Cold enough to hurt. Beautiful though."),
    "Copper Ore": Item("Copper Ore", "material", 0,6,"Reddish and a bit warm."),
    "Iron Ore": Item("Iron Ore", "material", 0,10, "Heavy and dull. Good for tools."),
    "Silver Ore": Item("Silver Ore", "material", 0,16, "Shiny. It knows it."),
    "Copper Sword": Item("Copper Sword", "weapon", 4, 0, "+4 attack. Warm from the forge."),
    "Copper Armor": Item("Copper Armor", "armor", 2,0,"+2 defense. Clanky."),
    "Iron Sword": Item("Iron Sword", "weapon", 7,0,"+7 attack. Honest and heavy."),
    "Iron Armor": Item("Iron Armor", "armor", 4,0, "+4 defense. Very serious."),
    "Silver Sword": Item("Silver Sword", "weapon", 10,0, "+10 attack. Practically glows."),
    "Silver Armor": Item("Silver Armor", "armor", 6,0, "+6 defense. Fancy.."),
    "Gatherer's Plate": Item("Gatherer's Plate", "armor", 9,0,"+9 defense. Made from everything you gathered.")
}

TOOL_TYPE = {
    "Wooden Axe": "axe",
    "Wooden Hoe": "hoe",
    "Wooden Pickaxe": "pickaxe",
}
HEAL_VERB ={"Star-berry Tea": "drink"}

def tool_power(inventory, tool):
    best = 0
    for n, t in TOOL_TYPE.items():
        if t == tool and inventory.get(n,0)>0:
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
            "You "+ verb + " the " + name + ". Restored " + str(restored) + " HP!",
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
    if it.kind == "tool":
        return False, "Tools work when you press E near their target.", 0
    return False, "You can't use that.", 0
