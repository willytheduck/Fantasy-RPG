from padoru import cfg, data

SKIL = [
    {
        "id": "flurry",
        "name": "Quick Flurry",
        "cost": 25,
        "hits": 3,
        "mult": 0.65,
        "desc": "3 fast hits! Builds combo. (shing shing shing)",
    },
    {
        "id": "jingle_rush",
        "name": "Jingle Rush",
        "cost": 50,
        "hits": 5,
        "mult": 0.55,
        "shred": 1,
        "desc": "5 hits + Enemy DEF -1! (good buff)",
    },
    {
        "id": "padoru_burst",
        "name": "Padoru Burst",
        "cost": 100,
        "hits": 6,
        "mult": 0.72,
        "clear_all": True,
        "desc": "6 HUGE hits! also clears debuffs (oh mah gah)",
    },
]


def add_od(battle, amount):
    if amount <= 0:
        return 0
    if battle.earworm > 0:
        amount = max(1, amount // 2)
    before = battle.od
    battle.od = min(cfg.OD_MAX, battle.od + amount)
    return battle.od - before


def meal_eff(name):
    return data.PADORU_BUFFS.get(name)


def apply_buf(battle, name):
    eff = meal_eff(name)
    if not eff:
        return []
    notes = []
    clr = eff.get("clears")
    if clr == "chill" and battle.chill > 0:
        battle.chill = 0
        notes.append("Chill cured!(cool)")
    elif clr == "earworm" and battle.earworm > 0:
        battle.earworm = 0
        notes.append("Earworm cured!(wow)")
    if eff.get("clear_all"):
        cleared = False
        if battle.chill > 0:
            battle.chill = 0
            cleared = True
        if battle.earworm > 0:
            battle.earworm = 0
            cleared = True
        if cleared:
            notes.append("All debuffs cured!")
    if eff.get("atk_up", 0) > 0:
        battle.atk_up += eff["atk_up"]
        notes.append("+" + str(eff["atk_up"]) + " ATK")
    if eff.get("od", 0) > 0:
        got = add_od(battle, eff["od"])
        if got > 0:
            notes.append("+" + str(got) + " OD")
    return notes


def tick_round(battle):
    notes = []
    if battle.chill > 0:
        battle.chill -= 1
        if battle.chill == 0:
            notes.append("You thaw'd out.")
    if battle.earworm > 0:
        battle.earworm -= 1
        if battle.hero.hp > 1:
            battle.hero.take_dmg(2)
            notes.append("Earworm echoes (-2 HP).")
        if battle.earworm == 0:
            notes.append("The tune finally stopped.")
    return notes
