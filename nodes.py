import random
import pygame
from settings import *
from items import tool_power
from utils import load_image

NODE_TYPE = {
    "Tree": {
        "hp": 6,
        "tool": "axe",
        "hand_ok": True, #able to chop but slow
        "drop": "Wood",
        "amount": (1,3),
        "action": "Chop",
        "color": (50,120,50),
        "respawn": 120,
    },
    "Rock": {
        "hp": 6,
        "tool": "pickaxe",
        "hand_ok": False,
        "drop": "Stone",
        "amount": (1,2),
        "action": "Mine",
        "color": (130,130,140),
        "respawn": 180,
    },
    "Copper Ore": {
        "hp": 8, "tool": "pickaxe", "hand_ok": False,
        "drop": "Copper Ore", "amount": (1,2), "action": "Mine",
        "color": (200,120,70), "respawn": 240,
    },
    "Iron Ore": {
        "hp": 10, "tool": "pickaxe", "hand_ok": False,
        "drop": "Iron Ore", "amount": (1,2), "action": "Mine",
        "color": (170,170,185), "respawn": 300,
    },
    "Silver Ore": {
        "hp": 12, "tool": "pickaxe", "hand_ok": False,
        "drop": "Silver Ore", "amount": (1,2), "action": "Mine",
        "color": (210,225,245), "respawn": 360,
    }
}

class ResourceNode:
    def __init__(self,x,y,kind):
        self.pos = pygame.Vector2(x,y)
        self.kind = kind
        self.name = kind
        d = NODE_TYPE[kind]
        self.size = TILE_SIZE
        self.max_hp = d["hp"]
        self.hp = self.max_hp
        self.depleted = False
        self.respawn_left = 0.0
        self.hit_time = -1000
        if kind == "Tree":
            filename = random.choice(("Tree.png", "Tree1.png"))
        else:
            filename = kind.replace(" ", "_") + ".png"
        self.sprite = load_image(filename, (self.size, self.size))
        if self.sprite is None:
            self.sprite = pygame.Surface((self.size, self.size))
            self.sprite.fill(d["color"])
            if kind == "Tree":
                pygame.draw.rect(self.sprite, (100,70,40), (6,10,4,6))
            elif kind.endswith("Ore"):
                pygame.draw.rect(self.sprite, (255,255,255), (3,4,3,3))
                pygame.draw.rect(self.sprite, (255,255,255), (9,9,3,3))
    def rect(self):
        return pygame.Rect(int(self.pos.x), int(self.pos.y), self.size, self.size)
    def action_label(self):
        return "[E] " + NODE_TYPE[self.kind]["action"]
    def hit(self,player):
        d = NODE_TYPE[self.kind]
        power = tool_power(player.inventory, d["tool"])
        if power == 0 and not d["hand_ok"]:
            return False, "You need a " + d["tool"] + "."
        dmg = 1 + 2 *power
        self.hp -= dmg
        self.hit_time = pygame.time.get_ticks()
        if self.hp > 0:
            return True, None
        self.depleted = True
        self.respawn_left = d["respawn"]
        lo, hi = d["amount"]
        n = random.randint(lo, hi)
        player.gather(d["drop"], n)
        return True, "+" + str(n) + " " +d["drop"]
    def update(self, dt, player_rect=None):
        if not self.depleted:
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
            ox = 1 if (now//40) % 2 == 0 else -1
        surface.blit(self.sprite, (int(self.pos.x)-int(camera.x)+ox, int(self.pos.y)-int(camera.y)),)
        