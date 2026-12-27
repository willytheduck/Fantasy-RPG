import random
import pygame
from settings import *
from items import tool_power, ROCKET_PARTS
from story import flags
from utils import load_image
from quests import track as q_track

NODE_TYPE = {
    "Tree": {
        "hp": 6,
        "tool": "axe",
        "hand_ok": True,  # able to chop but slow
        "drop": "Wood",
        "amount": (1, 3),
        "action": "Chop",
        "color": (50, 120, 50),
        "respawn": 120,
    },
    "Rock": {
        "hp": 6,
        "tool": "pickaxe",
        "hand_ok": False,
        "drop": "Stone",
        "amount": (1, 2),
        "action": "Mine",
        "color": (130, 130, 140),
        "respawn": 180,
    },
    "Copper Ore": {
        "hp": 8,
        "tool": "pickaxe",
        "hand_ok": False,
        "drop": "Copper Ore",
        "amount": (1, 2),
        "action": "Mine",
        "color": (200, 120, 70),
        "respawn": 240,
    },
    "Iron Ore": {
        "hp": 10,
        "tool": "pickaxe",
        "hand_ok": False,
        "drop": "Iron Ore",
        "amount": (1, 2),
        "action": "Mine",
        "color": (170, 170, 185),
        "respawn": 300,
    },
    "Silver Ore": {
        "hp": 12,
        "tool": "pickaxe",
        "hand_ok": False,
        "drop": "Silver Ore",
        "amount": (1, 2),
        "action": "Mine",
        "color": (210, 225, 245),
        "respawn": 360,
    },
    "Lunar Ore": {
        "hp": 14,
        "tool": "pickaxe",
        "hand_ok": False,
        "drop": "Lunar Ore",
        "amount": (1, 2),
        "action": "Mine",
        "color": (195, 200, 220),
        "respawn": 240,
    },
    "Martian Ore": {
        "hp": 16,
        "tool": "pickaxe",
        "hand_ok": False,
        "drop": "Martian Ore",
        "amount": (1, 2),
        "action": "Mine",
        "color": (215, 95, 65),
        "respawn": 240,
    },
}


class ResourceNode:
    def __init__(self, x, y, kind, has_oil=False, daily=False):
        self.pos = pygame.Vector2(x, y)
        self.kind = kind
        self.name = kind
        d = NODE_TYPE[kind]
        self.size = TILE_SIZE
        self.max_hp = d["hp"]
        self.hp = self.max_hp
        self.depleted = False
        self.respawn_left = 0.0
        self.hit_time = -1000
        self.has_oil = has_oil
        self.daily = daily
        self.oil_sprite = load_image("Oil_Ore.png", (self.size, self.size))
        if kind == "Tree":
            filename = random.choice(("Tree.png", "Tree1.png"))
        else:
            filename = kind.replace(" ", "_") + ".png"
        self.sprite = load_image(filename, (self.size, self.size))
        if self.sprite is None:
            self.sprite = pygame.Surface((self.size, self.size))
            self.sprite.fill(d["color"])
            if kind == "Tree":
                pygame.draw.rect(self.sprite, (100, 70, 40), (6, 10, 4, 6))
            elif kind.endswith("Ore"):
                pygame.draw.rect(self.sprite, (255, 255, 255), (3, 4, 3, 3))
                pygame.draw.rect(self.sprite, (255, 255, 255), (9, 9, 3, 3))

    def rect(self):
        return pygame.Rect(int(self.pos.x), int(self.pos.y), self.size, self.size)

    def action_label(self):
        return "[E] " + NODE_TYPE[self.kind]["action"]

    def hit(self, player):
        d = NODE_TYPE[self.kind]
        power = tool_power(player.inventory, d["tool"])
        if power == 0 and not d["hand_ok"] and not player.hand_mine():
            return False, "You need a " + d["tool"] + "."
        if power == 0:
            dmg = 1
        else:
            dmg = (1 + 2 * power) * player.mine_mult()
        self.hp -= dmg
        self.hit_time = pygame.time.get_ticks()
        if self.hp > 0:
            return True, None
        self.depleted = True
        self.respawn_left = d["respawn"]
        lo, hi = d["amount"]
        n = random.randint(lo, hi)
        player.gather(d["drop"], n)
        q_kind = "chop" if d["drop"] == "Wood" else "mine"
        qd = q_track(player, q_kind, d["drop"], n)
        msg = "+" + str(n) + " " + d["drop"]
        if qd:
            msg += " [Quest ready!]"
        if d["tool"] == "pickaxe":
            if self.kind in ("Lunar Ore", "Martian Ore"):
                luck = OIL_SPACE
            else:
                has_part = any(player.inventory.get(p, 0) > 0 for p in ROCKET_PARTS)
                luck = 0.05 * (2 if has_part else 1)
            got_fuel = self.has_oil or (random.random() < luck)
            if got_fuel:
                dbl = DBL_ROCKET if flags.get("rocket_built") else DBL_BASE
                fn = 2 if random.random() < dbl else 1
                player.gather("Rocket Fuel", fn)
                msg += "  +" + str(fn) + " Rocket Fuel " + (" (2x!)" if fn == 2 else "")
        return True, msg

    def update(self, dt, player_rect=None):
        if not self.depleted or self.daily:
            return
        self.respawn_left -= dt
        if self.respawn_left > 0:
            return
        if player_rect is not None and player_rect.colliderect(self.rect()):
            return
        self.depleted = False
        self.hp = self.max_hp

    def draw(self, surface, camera):
        if self.depleted:
            return
        now = pygame.time.get_ticks()
        ox = 0
        if now - self.hit_time < 150:
            ox = 1 if (now // 40) % 2 == 0 else -1
        dx = int(self.pos.x) - int(camera.x) + ox
        dy = int(self.pos.y) - int(camera.y)
        if self.has_oil and self.oil_sprite:
            surface.blit(self.oil_sprite, (dx, dy))
        else:
            surface.blit(self.sprite, (dx, dy))
            if self.has_oil:
                # temp
                for px, py in ((3, 4), (10, 6), (6, 11)):
                    pygame.draw.rect(surface, (25, 18, 35), (dx + px, dy + py, 3, 3))


DAILY_RULES = {
    "town": ("Tree", 2, 0.0, 12),
    "farm": ("Tree", 2, 0.0, 10),
    "dungeon": ("Rock", 3, OIL_CHANCE, 14),
    "grotto": ("Rock", 3, OIL_CHANCE, 14),
    "frost": ("Rock", 3, OIL_CHANCE, 14),
    "moon": ("Lunar Ore", 3, OIL_SPACE, 12),
    "mars": ("Martian Ore", 3, OIL_SPACE, 12),
}


def spawn_daily(areas, cur_area, player_rect):
    for name, (kind, count, oil_p, cap) in DAILY_RULES.items():
        if name not in areas:
            continue
        area = areas[name]
        area["resources"] = [
            n for n in area["resources"] if not (n.daily and n.depleted)
        ]
        daily_cnt = sum(1 for n in area["resources"] if n.daily)
        if daily_cnt >= cap:
            continue
        blocked = (
            [x.rect() for x in area["npcs"]]
            + [x.rect() for x in area["chests"]]
            + [x.rect() for x in area["doors"]]
            + [x.rect() for x in area["enemies"]]
            + [x.rect() for x in area["plots"]]
            + [x.rect() for x in area["resources"]]
        )
        if name == cur_area and player_rect is not None:
            blocked.append(player_rect)
        w = area["world"]
        for _ in range(min(count, cap - daily_cnt)):
            pos = w.random_tile(blocked)
            if pos is None:
                break
            oil = random.random() < oil_p
            node = ResourceNode(pos[0], pos[1], kind, has_oil=oil, daily=True)
            area["resources"].append(node)
            blocked.append(node.rect())
