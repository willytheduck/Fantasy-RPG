import random
from items import Item
from audio import audio
from utils import shake
from settings import W
PADORU_LOOT = [
    Item("Jingle Blade", "weapon", 11, 0, "+11 ATK. Jingles on every swing!"), #kagura dance bell
    Item("Festive Scarf", "armor", 8,0, "+8 DEF. Cozy red & gold wool. (makes me wanna sleep)")
]
PADORU_ENEMIES = {
    "Snow Goblin": {
        "hp": 38,
        "attack": 11,
        "defense": 4,
        "xp": 14,
        "coins": 10,
        "color": (120,190,235),
        "intro": "* Snow Goblin pack a suspiciously dense snowball...",
        "hit": "threw you a densed rock x snow ball",
    },
    "Gift Slime": {
        "hp": 46,
        "attack": 12,
        "defense": 5,
        "xp": 16,
        "coins": 14,
        "color": (225,80,95),
        "intro": "* Gift Slime wobbles with a shiny ribbon bow.",
        "hit": "headbutts you with its gift box", #goat
    },
    "Jingle Mimic": {
        "hp": 58,
        "attack": 14,
        "defense": 6,
        "xp": 20,
        "coins": 22,
        "color": (240,195,70),
        "intro": "* It's not a present... it's humming aggressively!. (o no)",
        "hit": "snaps its jingling lid",
    },
    "NERO PADORU": {
        "hp": 210,
        "attack": 19,
        "defense": 7,
        "xp": 92,
        "coins": 180,
        "color": (235,65,85),
        "size": 32,
        "boss": True,
        "intro": "* HASHIRE SORI YO.... NERO PADORU SPINS INTO BATTLE!",
        "hit": "bonks you with a spinnin gift sack",
        "special": {
            "every": 3,
            "charge": "* NERO PADORU revs up a giant SCREAM!!",
            "hit": "TSUKIMIHARA WO PADORU PADORU!!",
            "mult": 2.0,
        },
    },
}

PADORU_BOSS_STORY = {
    "NERO PADORU": {
        "flag": "padoru_boss",
        "drop": "Jingle Blade",
        "lines": [
            "* Nero Padoru finally slows down... and collapses into confetti!",
            "* The relentless holiday spin cycle has ended. (will be back next year)",
            "* Dropped from the gift sack: Jingle Blade! (+11 ATK)",
            "* Jingle in the plaza will want to head bout this!",
        ],
    },
}

def reg_all(enemy_typs, bosses,items):
    enemy_typs.update(PADORU_ENEMIES)
    bosses.update(PADORU_BOSS_STORY)
    for it in PADORU_LOOT:
        items.setdefault(it.name, it)
def is_padoru(enemy):
    return enemy.name == "NERO PADORU"
def spin_sped(battle):
    if not is_padoru(battle.enemy):
        return 0.0
    if battle.charging:
        return 540.0
    return 320.0 if battle.phase_num >= 2 else 110.0
def check_phase(battle):
    if not is_padoru(battle.enemy) or battle.phase_num >= 2:
        return None
    if battle.enemy.hp <= battle.enemy.max_hp//2:
        battle.phase_num = 2
        battle.enemy.attack += 3
        battle.charging = False
        audio.play("overdrive")
        audio.play("spin")
        shake.start(7,0.4)
        return "* PADORU OVERDRIVE!!! Spin  speed maxed & ATK+3!"
    return None
def boss_move(battle):
    if not is_padoru(battle.enemy):
        return None
    p2 = battle.phase_num >= 2
    turns = 4 if p2 else 3
    roll = battle.enemy_turns %4
    if roll == 1:
        battle.earworm = max(battle.earworm, turns)
        dmg, _ = battle.damage(battle.enemy, battle.hero)
        dmg = max(1, int(dmg*0.7))
        battle.hero.take_dmg(dmg)
        audio.play("debuff")
        audio.play("spin")
        shake.start(3,0.2)
        return (
            "* Nero Padoru loops the song!! Earworm (" + str(turns) + "t) & -" + str(dmg) + " HP!"
        )
    if roll == 2:
        battle.chill = max(battle.chill, turns)
        dmg, _ = battle.damage(battle.enemy, battle.hero)
        dmg = max(1, int(dmg*0.75))
        battle.hero.take_dmg(dmg)
        audio.play("debuff")
        shake.start(3,0.2)
        return (
            "* Nero Padoru blasts icy snow!! Chill (" + str(turns) + "t) & -" +str(dmg) + " HP!"
        )
    return None
def mob_debuff(battle):
    if battle.enemy.name == "Snow Goblin" and random.random() < 0.30:
        battle.chill = max(battle.chill, 2)
        audio.play("debuff")
        return "Brrrr! Chilled (2t)!"
    if battle.enemy.name == "Jingle Mimic" and random.random() < 0.30:
        battle.earworm = max(battle.earworm, 2)
        audio.play("debuff")
        return "That tune is stuck! Earworm (2t)!"
    return ""
def is_winter(enemy):
    return enemy.name in PADORU_ENEMIES
def record_stats(battle):
    j = battle.player.journal
    j["best_combo"] = max(j.get("best_combo", 0), battle.combo)
    if is_padoru(battle.enemy):
        j["padoru_kills"] = j.get("padoru_kills", 0) + 1