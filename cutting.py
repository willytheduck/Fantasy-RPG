import math
import random
import pygame
from settings import *
from items import INGREDIENT_META
from audio import Audio
from utils import load_image

HAZARDS = {
    "Bitter Rind": (95, 70, 50),
    "Volatile Spore": (180, 50, 140),
}
MAX_BATCH = 4
GRAV = 340.0


def mtcanvas(pos, sz):
    mx, my = pos
    sw, sh = sz
    return pygame.Vector2(mx * W / max(1, sw), my * H / max(1, sh))


def seg_hit(a, b, c, r):
    ab = b - a
    lsq = ab.length_squared()
    if lsq == 0:
        return (c - a).length() <= r
    t = max(0.0, min(1.0, (c - a).dot(ab) / lsq))
    return (c - (a + ab * t)).length() <= r


def fb_sprite(name, haz=False):
    s = pygame.Surface((24, 24), pygame.SRCALPHA)
    col = HAZARDS[name] if haz else INGREDIENT_META[name]["color"]
    if haz:
        pygame.draw.circle(s, col, (12, 12), 10)
        pygame.draw.circle(s, (255, 60, 60), (12, 12), 10, 2)
        pygame.draw.line(s, (255, 220, 220), (7, 7), (17, 17), 2)
        pygame.draw.line(s, (255, 220, 220), (17, 7), (7, 17), 2)
    else:
        pygame.draw.circle(s, col, (12, 12), 9)
        pygame.draw.circle(s, (255, 255, 255), (9, 9), 2)
        pygame.draw.rect(s, (70, 160, 70), (10, 1, 4, 4))
    return s


class FlyItem:
    def __init__(self, name, x, haz=False):
        self.name = name
        self.haz = haz
        self.pos = pygame.Vector2(x, H + 14)
        drift = (W * 0.5 - x) * random.uniform(0.35, 0.75) + random.uniform(-25, 25)
        self.vel = pygame.Vector2(drift, random.uniform(-325, -265))
        self.ang = random.uniform(0, 360)
        self.spin = random.uniform(-200, 200)
        self.r = 12
        self.cut = False
        self.spr = load_image(name + ".png", (24, 24)) or fb_sprite(name, haz)

    def upd(self, dt):
        self.vel.y += GRAV * dt
        self.pos += self.vel * dt
        self.ang += self.spin * dt

    def off(self):
        return self.pos.y > H + 28 and self.vel.y > 0

    def draw(self, surf):
        rot = pygame.transform.rotate(self.spr, self.ang)
        surf.blit(rot, rot.get_rect(center=(int(self.pos.x), int(self.pos.y))))


class Half:
    def __init__(self, pos, vel, ang, spin, surf):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.ang = ang
        self.spin = spin
        self.surf = surf

    def upd(self, dt):
        self.vel.y += GRAV * dt
        self.pos += self.vel * dt
        self.ang += self.spin * dt

    def off(self):
        return self.pos.y > H + 28

    def draw(self, surf):
        rot = pygame.transform.rotate(self.surf, self.ang)
        surf.blit(rot, rot.get_rect(center=(int(self.pos.x), int(self.pos.y))))


def split(spr, pos, vec):
    w, h = spr.get_size()
    hw = max(1, w // 2)
    lsurf = pygame.Surface((hw, h), pygame.SRCALPHA)
    lsurf.blit(spr, (0, 0), pygame.Rect(0, 0, hw, h))
    rsurf = pygame.Surface((w - hw, h), pygame.SRCALPHA)
    rsurf.blit(spr, (0, 0), pygame.Rect(hw, 0, w - hw, h))

    ang = math.degrees(math.atan2(-vec.y, vec.x))
    perp = pygame.Vector2(-vec.y, vec.x)
    perp = perp.normalize() if perp.length_squared() > 0 else pygame.Vector2(1, 0)

    return (
        Half(pos - perp * 4, perp * -55 + pygame.Vector2(0, -60), ang, -180, lsurf),
        Half(pos + perp * 4, perp * 55 + pygame.Vector2(0, -60), ang, 180, rsurf),
    )

class CuttingBoardScene:
    def __init__(self,ft):
        self.ft = ft
        self.player = None
        self.phase = "select"
        self.done = False
        self.toast_msg = ""
        self.cur = 0
        self.batch = []
        self.pend = []
        self.teles = []
        self.items = []
        self.halves = []
        self.trail = []
        self.pm = None
        self.good = 0
        self.bad = 0
        self.go_btn = pygame.Rect(W-126, H-34, 110,22)
        self.clr_btn = pygame.Rect(W-210, H-34, 76,22)
    def open(self,player):
        self.player = player
        self.phase = "select"
        self.done = False
        self.toast_msg = ""
        self.cur = 0
        self.batch = []
        self.pend = []
        self.telse = []
        self.items = []
        self.halves = []
        self.trail = []
        self.pm = None
        self.good = 0
        self.bad = 0
    def owned(self):
        return [n for n in INGREDIENT_META if self.player.inventory.get(n,0)>0]
    def add(self,name):
        if len(self.batch)>= MAX_BATCH:
            Audio.play("deny")
            return
        if self.player.inventory.get(name, 0) - self.batch.count(name)<=0:
            Audio.play("deny")
            return
        self.bath.append(name)
        Audio.play("select")

    def start_cut(self):
        if not self.batch:
            Audio.play("deny")
            return
        for name in self.batch:
            self.player.inventory[name] -= 1
        self.phase = "cut"
        self.pend = []
        self.telse = []
        self.trail = []
        self.pm = None
        self.good = 0
        self.bad = 0
        t = 0.25
        for name in self.batch:
            self.pend.append([t,name,random.uniform(80, W-80), False])
            t += random.uniform(0.35, 0.55)
        for _ in range(random.choise((1,2))):
            hx = random.uniform(90,W-90)
            ht = random.uniform(0.5, max(0.7,t-0.2))
            self.pend.append([ht, random.choise(list(HAZARDS.keys())), hx, True])
        Audio.play("confirm")
    def handle_event(self, ev, sz):
        if self.phase == "select":
            names = self.owned()
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_q, pygame.K_ESCAPE):
                    self.done = True
                elif ev.key in (pygame.K_w, pygame.K_UP) and names:
                    self.cur = (self.cur - 1) % len(names)
                    Audio.play("select")
                elif ev.key in (pygame.K_s, pygame.K_DOWN) and names:
                    self.cur = (self.cur + 1) % len(names)
                    Audio.play("select")
                elif ev.key == pygame.K_e and names:
                    self.add(names[self.cur])
                elif ev.key == pygame.K_BACKSPACE and self.batch:
                    self.batch.pop()
                    Audio("select")
                elif ev.key == pygame.K_RETURN:
                    self.start_cut()