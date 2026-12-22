import pygame
from settings import *
from stats import Stats
from utils import load_image


class Player:
    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.size = PLAYER_SIZE
        self.coins = 0
        self.inventory = {}
        self.stats = Stats("Hero", 30, 6, 2)
        self.xp = 0
        self.lvl = 1
        self.equipment = {"weapon": None, "armor": None}
        self.farm_xp = 0
        self.farm_lvl = 1
        self.collected = {}
        self.arcade_best = 0
        self.arcade_prizes = []
        self.sprite = load_image("Hero.png", (self.size, self.size))
        self.potions = []
        self.journal = {"combos": {}, "best_score": 0, "served": 0}
        self.rep = 0
        self.reb = 0
        self.last_day = 1
        self.space_best = 0

    def rect(self):
        return pygame.Rect(int(self.pos.x), int(self.pos.y), self.size, self.size)

    def xp_to_next(self):
        return XP_PER_LVL * self.lvl

    def farm_xp_tonext(self):
        return FARM_XPPLVL * self.farm_lvl

    def gain_farmxp(self, amount):
        self.farm_xp += amount
        lvls = 0
        while self.farm_xp >= self.farm_xp_tonext():
            self.farm_xp -= self.farm_xp_tonext()
            self.farm_lvl += 1
            lvls += 1
        return lvls

    def dup_chance(self):
        return min(DUP_MAX, DUP_PLVL * self.farm_lvl)

    def gain_xp(self, amount):
        gain = {"levels": 0, "hp": 0, "atk": 0, "def": 0}
        self.xp += amount
        while self.xp >= self.xp_to_next():
            self.xp -= self.xp_to_next()
            self.lvl += 1
            s = self.stats
            s.max_hp += LVL_HP
            s.hp = min(s.max_hp, s.hp + LVL_HP)
            s.attack += LVL_ATK
            gain["levels"] += 1
            gain["hp"] += LVL_HP
            gain["atk"] += LVL_ATK
            if self.lvl % LVL_DEF_EVERY == 0:
                s.defense += 1
                gain["def"] += 1
        return gain

    def blocked(self, world, npcs):
        r = self.rect()
        if world.collides(r):
            return True
        for npc in npcs:
            if r.colliderect(npc.rect()):
                return True
        return False

    def update(self, keys, dt, world, npcs=()):
        move = pygame.Vector2(0, 0)
        if keys[pygame.K_w]:
            move.y -= 1
        if keys[pygame.K_s]:
            move.y += 1
        if keys[pygame.K_a]:
            move.x -= 1
        if keys[pygame.K_d]:
            move.x += 1
        if move.length() > 0:
            move = move.normalize()
        velocity = move * PLAYER_SPEED * dt

        # mov x, undo if hit wall
        self.pos.x += velocity.x
        if self.blocked(world, npcs):
            self.pos.x -= velocity.x
        # mov y, undo if hit wall
        self.pos.y += velocity.y
        if self.blocked(world, npcs):
            self.pos.y -= velocity.y

    def draw(self, surface, camera):
        r = self.rect()
        r.x -= int(camera.x)
        r.y -= int(camera.y)
        if self.sprite:
            surface.blit(self.sprite, r.topleft)
        else:
            pygame.draw.rect(surface, PLAYER_COLOR, r)

    def gather(self, name, n=1):
        self.inventory[name] = self.inventory.get(name, 0) + n
        self.collected[name] = self.collected.get(name, 0) + n

    def add_potion(self, potion):
        for p in self.potions:
            if (
                p["name"] == potion["name"]
                and p["tier"] == potion["tier"]
                and p["heal"] == potion["heal"]
                and p["atk"] == potion["atk"]
                and p["def_shred"] == potion["def_shred"]
            ):
                p["count"] += potion.get("count", 1)
                return
        self.potions.append(potion)

    def clean_potions(self):
        self.potions = [p for p in self.potions if p["count"] > 0]

    def farm_mult(self):
        return 1.0 + REB_FARM * self.reb

    def mine_mult(self):
        return 1 + REB_MINE * self.reb

    def hand_mine(self):
        return self.reb > 0

    def reset_reb(self):
        self.reb += 1
        self.coins = 0
        self.inventory.clear()
        self.equipment = {"weapon": None, "armor": None}
        self.xp = 0
        self.lvl = 1
        self.stats = Stats("Hero", 30, 6, 2)
        self.farm_xp = 0
        self.farm_lvl = 1
        self.collected = {}
        self.potions = []
        self.last_day = 1
