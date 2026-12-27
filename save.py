import json
import os
import sys
from nodes import ResourceNode


def get_base_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


SAVE_PATH = os.path.join(get_base_dir(), "savegame.json")


def has_save():
    return os.path.exists(SAVE_PATH)


def write_save(player, flags, areas, current_area, defeated, play_time):
    player.clean_potions()
    s = player.stats
    opened = []
    nodes = {}
    daily_node = {}
    plots = {}
    for name, area in areas.items():
        for ch in area["chests"]:
            if ch.opened:
                opened.append([name, int(ch.pos.x), int(ch.pos.y)])
        nodes[name] = [
            [n.depleted, n.respawn_left, n.hp, n.has_oil]
            for n in area["resources"]
            if not n.daily
        ]
        daily_node[name] = [
            [int(n.pos.x), int(n.pos.y), n.kind, n.has_oil, n.hp]
            for n in area["resources"]
            if n.daily and not n.depleted
        ]
        plots[name] = [
            [p.state, p.seed, p.planted_at, p.watered, p.fert] for p in area["plots"]
        ]
    data = {
        "version": 3,
        "area": current_area,
        "pos": [player.pos.x, player.pos.y],
        "coins": player.coins,
        "inventory": player.inventory,
        "xp": player.xp,
        "level": player.lvl,
        "equipment": player.equipment,
        "collected": player.collected,
        "farm_xp": player.farm_xp,
        "farm_lvl": player.farm_lvl,
        "arcade_best": player.arcade_best,
        "arcade_prizes": player.arcade_prizes,
        "stats": {
            "hp": s.hp,
            "max_hp": s.max_hp,
            "attack": s.attack,
            "defense": s.defense,
        },
        "flags": flags,
        "defeated": defeated,
        "opened_chests": opened,
        "nodes": nodes,
        "last_day": player.last_day,
        "plots": plots,
        "play_time": play_time,
        "potions": player.potions,
        "journal": player.journal,
        "rep": player.rep,
        "reb": player.reb,
        "space_best": player.space_best,
        "daily_nodes": daily_node,
    }
    try:
        with open(SAVE_PATH, "w") as f:
            json.dump(data, f)
        return True
    except OSError:
        return False


def read_save():
    try:
        with open(SAVE_PATH) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def apply_save(data, player, flags, areas, defeated):
    player.coins = data["coins"]
    player.inventory.clear()
    player.inventory.update(data["inventory"])
    player.xp = data["xp"]
    player.lvl = data["level"]
    player.equipment.update(data["equipment"])
    player.collected = data.get("collected", {})
    player.farm_xp = data.get("farm_xp", 0)
    player.farm_lvl = data.get("farm_lvl", 1)
    player.arcade_best = data.get("arcade_best", 0)
    player.arcade_prizes = data.get("arcade_prizes", [])
    st = data["stats"]
    player.stats.hp = st["hp"]
    player.stats.max_hp = st["max_hp"]
    player.stats.attack = st["attack"]
    player.stats.defense = st["defense"]
    player.journal = data.get("journal", {"combos": {}, "best_score": 0, "served": 0})
    player.potions = data.get("potions", [])
    player.clean_potions()
    player.rep = data.get("rep", 0)
    player.reb = data.get("reb", 0)
    player.space_best = data.get("space_best", 0)
    player.last_day = data.get("last_day", 1)
    flags.update(data["flags"])
    defeated.clear()
    defeated.extend(data["defeated"])
    for area_name, x, y in data["defeated"]:
        if area_name not in areas:
            continue
        enemies = areas[area_name]["enemies"]
        for e in list(enemies):
            if int(e.pos.x) == x and int(e.pos.y) == y:
                enemies.remove(e)
    for area_name, x, y in data["opened_chests"]:
        if area_name not in areas:
            continue
        for ch in areas[area_name]["chests"]:
            if int(ch.pos.x) == x and int(ch.pos.y) == y:
                ch.opened = True
    for name, rows in data.get("nodes", {}).items():
        if name in areas:
            base = [n for n in areas[name]["resources"] if not n.daily]
            areas[name]["resources"] = base
            for node, row in zip(base, rows):
                node.depleted, node.respawn_left, node.hp = row[:3]
                node.has_oil = row[3] if len(row) > 3 else False
    for name, rows in data.get("daily_nodes", {}).items():
        if name in areas:
            for x, y, kind, oil, hp in rows:
                n = ResourceNode(x, y, kind, has_oil=oil, daily=True)
                n.hp = hp
                areas[name]["resources"].append(n)
    for name, rows in data.get("plots", {}).items():
        if name in areas:
            for plot, row in zip(areas[name]["plots"], rows):
                plot.state, plot.seed, plot.planted_at = row[:3]
                plot.watered = row[3] if len(row) > 3 else False
                plot.fert = row[4] if len(row) > 4 else False
    return data["area"], data["pos"], data["play_time"]
