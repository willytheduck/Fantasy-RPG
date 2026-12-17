import random
import pygame
import math
from settings import *
from audio import audio
from utils import load_image, shake

SPACE_CFG = {
    "moon": {"dur": 15.0, "fuel": FUEL_MIN, "rate": 0.65, "spd": 85, "col": (180,185,200)},
    "mars": {"dur": 24.0, "fuel": FUEL_MARS, "rate": 0.45, "spd": 115, "col": (215,115,75)},
    "hole": {"dur": 18.0, "fuel": FUEL_HOLE, "rate": 0.35, "spd": 135, "col": (165,85,235)},
}
class Bullet:
    def __init__(self,x,y):
        self.pos = pygame.Vector2(x,y)
        self.vel = pygame.Vector2(0,-260)
    def upd(self,dt):
        self.pos += self.vel * dt
class Asteroid:
    def __init__(self,x,spd, big=False, tint=(140,130,125)):
        self.pos = pygame.Vector2(x,-16)
        self.vel = pygame.Vector2(random.uniform(-22,22), spd + random.uniform(-15,25))
        self.r = random.randint(12,16) if big else random.randint(7,10)
        self.hp = 2 if big else 1
        self.col = tint
class Spark:
    def __init__(self,pos,col):
        ang = random.uniform(0, math.tau)
        spd = random.uniform(35,120)
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(math.cos(ang) * spd,math.sin(ang)*spd)
        self.col = col
        self.life = random.uniform(0.2, 0.45)
    def upd(self,dt):
        self.life -= dt
        self.pos += self.vel * dt
class SpaceScene:
    def __init__(self, ft):
        self.ft = self.ft
        self.big = pygame.font.Font(None, 26)
        self.spr = load_image("Space_Rocket.png", (20,24))
        self.player = None
        self.dest = "moon"
        self.phase = "fly"
        self.outcome = None
        self.done = False
        self.pos = pygame.Vector2(W//2, H-40)
        self.hull = 5
        self.max_hull = 5
        self.inv = 0.0
        self.fire_cd = 0.0
        self.spawn_cd = 0.5
        self.t = 0.0
        self.dur = 15.0
        self.fuel_goal = 5
        self.bullets = []
        self.rocks = []
        self.sparks = []
        self.stars = []
        self.kills = 0
        self.bonus_fuel = 0
        self.bonus_coins = 0
        self.banner = ""
    def open(self, dest,player):
        self.player = player
        self.dest = dest
        cfg = SPACE_CFG[dest]
        self.dur = cfg["dur"]
        self.fuel_goal = cfg["fuel"]
        self.phase = "fly"
        self.outcome = None
        self.done = False
        self.pos = pygame.Vector2(W//2, H -36)
        self.hull = 5
        self.max_hull = 5
        self.inv = 0.0
        self.fire_cd = 0.0
        self.spawn_cd = 0.6
        self.t = 0.0
        self.bullets = []
        self.rocks = []
        self.sparks = []
        self.kills = 0
        self.bonus_fuel = 0
        self.bonus_coins = 0
        self.banner = ""
        self.stars = [
            [random.uniform(0,W), random.uniform(0, H), random.uniform(25,95), random.choice((1,1,2))]
            for _ in range(55)
        ]
    def fire(self):
        self.bullets.append(Bullet(self.pos.x, self.pos.y - 12))
        self.fire_cd = 0.18
        audio.play("laser")
    def spawn_rock(self):
        cfg = SPACE_CFG[self.dest]
        big = random.random() < (0.45 if self.dest != "moon" else 0.25)
        x = random.uniform(18, W - 18)
        self.rocks.append(Asteroid(x, cfg["spd"], big, cfg["col"]))
    def update(self,dt,keys):
        for s in self.stars:
            s[1] += s[2] *dt
            if s[1] > H:
                s[0] = random.uniform(0,W)
                s[1] = -2
        for sp in self.sparks:
            sp.upd(dt)
        self.sparks = [sp for sp in self.sparks if sp.life > 0]
        if self.phase != "fly":
            return
        self.t += dt
        if self.inv > 0:
            self.inv -= dt
        if self.fire_cd >0:
            self.fire_cd -= dt
        mv = pygame.Vector2(0,0)
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            mv.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            mv.x += 1
        if keys[pygame.K_s] or keys[pygame.K_UP]:
            mv.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            mv.y += 1
        if mv.length_squared() > 0:
            mv = mv.normalize()
        self.pos += mv*145*dt
        self.pos.x = max(14, min(W-14, self.pos.x))
        self.pos.y = max(46, min(H-18,self.pos.y))
        #shoot with e or space
        if (keys[pygame.K_SPACE] or keys[pygame.K_e]) and self.fire_cd <= 0:
            self.fire()
        self.spawn_cd -= dt
        if self.spawn_cd <= 0:
            self.spawn_rock()
            self.spawn_cd = SPACE_CFG[self.dest]["rate"] *random.uniform(0.75,1.2)
        for b in self.bullets:
            b.upd(dt)
        self.bullets = [b for b in self.bullets if b.pos.y > - 10]
        for r in self.rocks:
            r.pos += r.vel *dt
        self.rocks = [r for r in self.rocks if r.pos.y < H + 24]
        self.check_hits()
        if self.hull <= 0:
            self.finish_flight(False)
        elif self.t >= self.dur:
            self.finish_flight(True)
    def burst(self,pos,col,n=8):
        for _ in range(n):
            self.sparks.append(Spark(pos,col))
    def check_hits(self):
        dead_b = set()
        for bi, b in enumerate(self.bullets):
            for r in self.rocks:
                if r.hp > 0 and (b.pos - r.pos).length()<=r.r+3:
                    dead_b.add(bi)
                    r.hp -= 1
                    self.burst(b.pos,(255,220,110),4)
                    if r.hp <= 0:
                        self.kills += 1
                        self.burst(r.pos, r.col, 10)
                        audio.play("hit")
                        self.bonus_coins += 2
                        if random.random() < 0.20:
                            fn = 2 if random.random() < DBL_ROCKET else 1
                            self.bonus_fuel += fn
                    else:
                        audio.play("select")
                    break
        if dead_b:
            self.bullets = [b for i, b in enumerate(self.bullets) if i not in dead_b]
        self.rocks = [r for r in self.rocks if r.hp > 0]
        if self.inv > 0:
            return
        for r in list(self.rocks):
            if (self.pos - r.pos).length() <= r.r + 7:
                self.hull -= 1
                self.inv = 1.1
                r.hp = 0
                self.burst(self.pos, (255,90,70), 14)
                audio.play("hurt")
                shake.start(5, 0.3)
                break
        self.rocks = [r for r in self.rocks if r.hp > 0]
    def finish_flight(self,win):
        self.phase = "over"
        self.outcome = "win" if win else "lose"
        if win:
            self.player.coins += self.bonus_coins
            if self.bonus_fuel > 0:
                self.player.gather("Rocket Fuel", self.bonus_fuel)
            audio.play("chest")
            if self.dest == "moon":
                self.banner = "ARRIVED AT THE MOON!! (YIPPEE)"
            elif self.dest == "mars":
                self.banner = "ARRIVED AT MARS!! (MARSSS)"
            else:
                self.banner = "OUUU SHIIIT TOO FAR NOOooooo...."
        else:
            audio.play("deny")
            self.banner = "HULL REACHED! RETURNING HOME..."