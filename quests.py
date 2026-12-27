import random
import pygame
from settings import *
from items import ITEMS
from audio import audio

PADORU_NAMES = ("Snow Goblin", "Gift Slime", "Jingle Mimic", "NERO PADORU")
POOL =  [
    {
        "id": "kill3",
        "kind": "kill",
        "title": "Monster Sweep",
        "desc": "Defeat 3 enemies anywhere.",
        "goal": 3,
        "coins": 45,
        "items": [("Rocket Fuel", 2)],
    },
    {
        "id": "chop5",
        "kind": "chop",
        "title": "Timber Run",
        "desc": "Chop 5 Wood from trees.",
        "goal": 5,
        "coins": 30,
        "items": [("Compost", 2)],
    },
    {
        "id": "mine4",
        "kind": "mine",
        "title": "Deep Delve",
        "desc": "Mine 4 Stone or Ore.",
        "goal": 4,
        "coins": 40,
        "items": [("Rocket Fuel", 2)],
    },
    {
        "id": "harv3",
        "kind": "harvest",
        "title": "Fresh Harvest",
        "desc": "Harvest 3 crops.",
        "goal": 3,
        "coins": 45,
        "items": [("Sunberry Seed", 2)],
    },
    {
        "id": "cook2",
        "kind": "cook",
        "title": "Warm Kitchen",
        "desc": "Cook 2 meals at the stove.",
        "goal": 2,
        "coins": 50,
        "items": [("Rocket Fuel", 2)],
    },
    {
        "id": "wkill2",
        "kind": "wkill",
        "title": "Frost Patrol",
        "desc": "Defeat 2 Padoru enemies",
        "goal": 2,
        "coins": 55,
        "items": [("Gift Wrap", 3)],
        "winter": True,
    },
    {
        "id": "nero1",
        "kind":"padoru_kill",
        "title": "Stop the Spin!",
        "desc": "Defeat NERO PADORU once.",
        "goal": 1,
        "coins": 120,
        "items": [("Rocket Fuel", 3), ("Gift Wrap", 4)],
        "winter": True,
    },
]

REROLL_COST = 25

def _roll_list(winter=False):
    avail = [q for q in POOL if (not q.get("winter") or winter)]
    chosen = random.sample(avail, min (3, len(avail)))
    return [
        {
            "id": q["id"],
            "kind": q["kind"],
            "title": q["title"],
            "desc": q["desc"],
            "goal": q["goal"],
            "prog": 0,
            "coins": q["coins"],
            "items": [list(x) for x in q["items"]],
            "claimed": False,
        }
        for q in chosen
    ]
def ensure(player, day, winter=False):
    j = player.journal
    st = j.get("quests")
    if not st or st.get("day") != day:
        st = {"day": day, "list": _roll_list(winter), "rerolls": 0}
        j["quests"] = st
    return st
def track(player,kind,target=None, amt=1):
    st =player.journal.get("quests")
    if not st:
        return None
    keys = [kind]
    if kind == "kill" and target in PADORU_NAMES:
        keys.append("wkill")
    if kind == "kill" and target == "NERO PADORU":
        keys.append("padoru_kill")
    done_title = None
    for q in st["list"]:
        if q["claimed"] or q["prog"] >= q["goal"]:
            continue
        if q["kind"] in keys:
            q["prog"] = min(q["goal"], q["prog"]+amt)
            if q["prog"] >= q["goal"]:
                done_title = q["title"]
    return done_title
def ready_count(player):
    st = player.journal.get("quests")
    if not st:
        return 0
    return sum(1 for q in st["list"] if not q["claimed"] and q["prog"] >= q["goal"])
class QuestBoard:
    def __init__(self,ft):
        self.ft = ft
        self.cur = 0
        self.msg = ""
    def open(self,player,day,winter=False):
        ensure(player,day,winter)
        self.cur = 0
        self.msg = ""
    def claim (self,player,day,winter=False):
        st = ensure(player,day,winter)
        q = st["list"][self.cur]
        if q["claimed"]:
            self.msg = "Already claimed!"
            audio.play("deny")
            return
        if q["prog"] < q["goal"]:
            self.msg = "Not done yet (" + str(q["prog"]) + "/" + str(q["goal"]) + ")."
            audio.play("deny")
            return
        q["claimed"] = True
        player.coins += q["coins"]
        got = ["+" + str(q["coins"]) + "c"]
        for name, n in q["items"]:
            if name in ITEMS:
                player.inventory[name] = player.inventory.get(name,0)+n
                got.append("+" + str(n) + " " + name)
        audio.play("levelup")
        self.msg = "Claimed: " + ", ".join(got)
    def reroll(self,player,day,winter=False):
        st = ensure(player,day,winter)
        if player.coins < REROLL_COST:
            self.msg = "Need " + str(REROLL_COST) + "c to reroll!"
            audio.play("deny")
            return
        player.coins -= REROLL_COST
        st["list"] = _roll_list(winter)
        st["rerolls"] = st.get("rerolls", 0) + 1
        self.cur = 0
        audio.play("confirm")
        self.msg = "Frash quests posted! (-" + str(REROLL_COST) + "c)"
    def handle_key(self,key,player,day,winter=False):
        st = ensure(player,day,winter)
        if key in (pygame.K_w, pygame.K_UP):
            self.cur = (self.cur - 1)%len(st["list"])
            self.msg = ""
            audio.play("select")
        elif key in (pygame.K_s, pygame.K_DOWN):
            self.cur = (self.cur + 1) % len(st["list"])
            self.msg = ""
            audio.play("select")
        elif key in (pygame.K_e, pygame.K_RETURN):
            self.claim(player, day, winter)
        elif key == pygame.K_r:
            self.reroll(player,day,winter)
        elif key in (pygame.K_q, pygame.K_ESCAPE):
            return True
        return False