from settings import *
from items import ITEMS


class Stats:
    def __init__(self, name, max_hp, attack, defense, xp=0, coins=0):
        self.name = name
        self.max_hp = max_hp
        self.hp = max_hp
        self.attack = attack
        self.defense = defense
        self.xp_reward = xp  # when enemy killd
        self.coin_reward = coins
        self.intro = ""  # message when the fight starts (enemy)
        self.hit_txt = "attacks"  # how the enemy atk
        self.boss = False
        self.special = None  # boss special atk info
        self.scaled = False

    def is_alive(self):
        return self.hp > 0

    def take_dmg(self, amount):
        self.hp = max(0, self.hp - amount)

    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)


# placeholder
ENEMY_TYPE = {
    "Glowmoth": {
        "hp": 12,
        "attack": 4,
        "defense": 0,
        "xp": 5,
        "coins": 3,
        "color": (240, 200, 80),
        "intro": "* Glowmoth flutters in circles, lighting up the cave.",
        "hit": "bumps into you with a flash",
    },
    "Mossling": {
        "hp": 20,
        "attack": 5,
        "defense": 2,
        "xp": 8,
        "coins": 5,
        "color": (90, 150, 90),
        "intro": "* Mossling is very confused. It thinks you are a rock.",
        "hit": "rolls over you",
    },
    "Dusty Knight": {
        "hp": 28,
        "attack": 7,
        "defense": 2,
        "xp": 8,
        "coins": 9,
        "color": (150, 150, 170),
        "intro": "* Dusty Knight clanks forward. It forgot what it was guarding.",
        "hit": "swings a rusty sword",
    },
    "Warden of Ash": {
        "hp": 70,
        "attack": 8,
        "defense": 3,
        "xp": 30,
        "coins": 50,
        "color": (200, 90, 60),
        "size": 32,
        "boss": True,
        "intro": "* The Warden of Ash looms over the ember. It looks more sad than scary.",
        "hit": "swings a heavy, ash-covered fist",
        "special": {
            "every": 3,
            "charge": "* The Warden gathers cold ash into its fist...",
            "hit": "slams down its ash-hammer",
            "mult": 2,
        },
    },
    "Sporeling": {
        "hp": 26,
        "attack": 9,
        "defense": 3,
        "xp": 9,
        "coins": 6,
        "color": (170, 120, 190),
        "intro": "* Sporeling puffs out a little cloud of spores. Achooo.. (bless you)",
        "hit": "bonks you with its cap",
    },
    "Vine Snapper": {
        "hp": 34,
        "attack": 11,
        "defense": 4,
        "xp": 11,
        "coins": 8,
        "color": (60, 140, 70),
        "intro": "* Vine Snapper snaps at the air. It misses you by a mile.",
        "hit": "snaps at you with thorny jaws",
    },
    "Mosswood Matron": {
        "hp": 110,
        "attack": 15,
        "defense": 5,
        "xp": 40,
        "coins": 60,
        "color": (70, 150, 100),
        "size": 32,
        "boss": True,
        "intro": "* The Mosswood Matron has grown here for centuries. She just wants a nap.",
        "hit": "swings a mossy branch",
        "special": {
            "every": 3,
            "charge": "* The Matron draws water up through her roots...",
            "hit": "lashes out with a thorned root",
            "mult": 2,
        },
    },
    "Frost Wisp": {
        "hp": 40,
        "attack": 14,
        "defense": 4,
        "xp": 12,
        "coins": 9,
        "color": (150, 200, 255),
        "intro": "* Frost Wisp drifts closer. Your breath fogs up.",
        "hit": "chills you with a gust",
    },
    "Icicle Knight": {
        "hp": 50,
        "attack": 15,
        "defense": 6,
        "xp": 14,
        "coins": 12,
        "color": (120, 160, 210),
        "intro": "* Icicle Knight creaks. Is that frost on its armor, or just old rust?",
        "hit": "stabs with an icicle lance",
    },
    "Frostbound Colossus": {
        "hp": 160,
        "attack": 19,
        "defense": 7,
        "xp": 55,
        "coins": 90,
        "color": (110, 150, 200),
        "size": 32,
        "boss": True,
        "intro": "* The Frostbound Colossus is stuck mid-step, just like the Keep. It looks very tired.",
        "hit": "brings down a frozen fist",
        "special": {
            "every": 3,
            "charge": "* The Colossus gathers ice around its fist...",
            "hit": "crashes down with a glacier-fist",
            "mult": 2,
        },
    },
    "The Hush": {
        "hp": 200,
        "attack": 24,
        "defense": 8,
        "xp": 80,
        "coins": 150,
        "color": (90, 70, 120),
        "size": 32,
        "boss": True,
        "intro": "* The hush fills the furnace like a held breath. It doesn't want to fight. It just forgor how to stop being quiet.",
        "hit": "presses down with a heavy silence",
        "special": {
            "every": 3,
            "charge": "* The Hush gathers every quiet moment into one long breath...",
            "hit": "exhales a wave of silence",
            "mult": 2,
        },
    },
    "Crater Hopper": {
        "hp": 58,
        "attack": 18,
        "defense": 7,
        "xp": 18,
        "coins": 15,
        "color": (185, 190, 210),
        "intro": "* Crater Hopper bounces in low gravity! (boing boing)",
        "hit": "slams down with a moon-rock headbutt",
    },
    "Lunar Titan": {
        "hp": 220,
        "attack": 26,
        "defense": 10,
        "xp": 90,
        "coins": 160,
        "color": (205, 210, 235),
        "size": 32,
        "boss": True,
        "intro": "* The lunar Titan guards the silent craters. (shhhh)",
        "hit": "swings a meteoric arm (shing shing)",
        "special": {
            "every": 3,
            "charge": "* The Lunar Titan pulls moon dust into orbit... (kirby)",
            "hit": "drops a crater-slam",
            "mult": 2,
        },
    },
    "Red Stalker": {
        "hp": 75,
        "attack": 22,
        "defense": 9,
        "xp": 24,
        "coins": 22,
        "color": (215, 90, 60),
        "intro": "* Red Stalker emerges from the rust storm!",
        "hit": "slashes with iron claws (shing shing)",
    },
    "Mars Overlord": {
        "hp": 280,
        "attack": 32,
        "defense": 13,
        "xp": 130,
        "coins": 220,
        "color": (225, 70, 45),
        "size": 32,
        "boss": True,
        "intro": "* The Mars Overlord towers over the crimson sand.",
        "hit": "strikes with a molet spear (undyne??)",
        "special": {
            "every": 3,
            "charge": "* The Mars Overlord ignites the red dust...",
            "hit": "KABOOOM",
            "mult": 2.2,
        },
    },
}


def make_enemy_stats(kind, player=None):
    d = ENEMY_TYPE[kind]
    hp = d["hp"]
    atk = d["attack"]
    dfn = d["defense"]
    xp = d["xp"]
    coins = d["coins"]
    is_boss = d.get("boss", False)
    scaled = False
    if player is not None:
        w = player.equipment.get("weapon")
        a = player.equipment.get("armor")
        w_atk = ITEMS[w].value if w in ITEMS else 0
        a_def = ITEMS[a].value if a in ITEMS else 0
        reb = player.reb
        if is_boss:
            add_hp = int(
                w_atk * BOSS_SCALE_HP + a_def * BOSS_SCALE_ARM + reb * BOSS_REB_HP
            )
            add_atk = w_atk // 3 + reb * 2
            add_def = w_atk // 3 + reb
        else:
            add_hp = int(w_atk * SCALE_HP + reb * REB_HP)
            add_atk = int(w_atk * SCALE_ATK) + reb
            add_def = w_atk // 4 + reb
        if add_hp > 0 or add_atk > 0 or add_def > 0:
            scaled = True
            hp += add_hp
            atk += add_atk
            dfn += add_def
            xp += (w_atk // 2) + reb * 2
            coins += (w_atk // 2) + reb * 3
    s = Stats(kind, hp, atk, dfn, xp, coins)
    s.intro = d["intro"]
    s.hit_txt = d["hit"]
    s.boss = is_boss
    s.special = d.get("special")
    s.scaled = scaled
    return s
