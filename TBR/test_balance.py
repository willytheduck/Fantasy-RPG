#welp testing phase just like the old one
import math
from . import items, story, atk, battle as battle_mod, enemy as enemy_mod
WEAPON = items.WEAPON
ARMOR = items.ARMOR
PROGRESS = [
    (3, "toy_knife", "ribbon", 34), #RUINS
    (6, "toy_knife", "bandanna", 38), #SNOWDIN
    (9, "ballet_shoes", "tutu", 43), #WATERFALL
    (12, "empty_gun", "tutu", 48), #HOTLAND
    (15, "real_knife", "tutu", 53), #NEW HOME/PAPYRUS
]
DIV = atk.HIT_D
MULT = battle_mod.PLAYER_DMG_MULT

class Dummy:
    kills = 0
def report():
    print(f"Settings: enemy HIT_D={DIV}, PLAYER_DMG_MULT={MULT}\n")
    seen = []
    for i, route in enumerate(story.ROUTES):
        st, wkey, akey, hp = PROGRESS[min(i, len(PROGRESS) - 1)]
        weapon = WEAPON[wkey]
        armor = ARMOR[akey]
        attack = weapon.dmg + st
        print(f"=== {route.title}   (STR {st}, {weapon.name}, {hp} HP) ===")
        print(f"{'enemy':14} {'HP':>5} {'DEF':>4} {'turns to kill':>14} {'hit dmg':>8} {'hits you take':>14} flags")
        for room in route.rooms:
            if room["kind"] not in ("fight", "boss"):
                continue
            seen.append(room["enemy"])
            e = enemy_mod.make_enemy(room["enemy"], Dummy())
            my_dmg = max(1,attack*MULT-e.defense)
            exp_dmg = my_dmg*0.9*(1+0.12*0.5)
            turns = math.ceil(e.hp/exp_dmg)
            hit = max(1, (e.atk - armor.defense)// DIV) + 0.5
            can_take = math.ceil(hp/hit)
            flags = []
            if turns > 40:
                flags.append("UNKILLABLE")
            if hit >= hp:
                flags.append("ONE-SHOT")
            elif hit >= hp/2:
                flags.append("DEADLY")
            tag = "*" if e.boss else " "
            print(
                f"{tag}{e.name:13} {e.hp:>5} {e.defense:>4} {turns:>14} {hit:>8.1f} {can_take:>14}   {''.join(flags)}"
            )
        print()
    if "papyrus" not in seen:
        print("!! Papyrus isn't in story.py")
if __name__ == "__main__":
    report()