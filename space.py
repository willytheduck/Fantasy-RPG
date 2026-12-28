import random
import pygame
import math
from settings import *
from audio import audio
from utils import load_image, shake

SPACE_CFG = {
    "moon": {
        "dur": 15.0,
        "fuel": FUEL_MIN,
        "rate": 0.65,
        "spd": 85,
        "col": (180, 185, 200),
    },
    "mars": {
        "dur": 24.0,
        "fuel": FUEL_MARS,
        "rate": 0.45,
        "spd": 115,
        "col": (215, 115, 75),
    },
    "endless": {
        "dur": 9999.0,
        "fuel": FUEL_MIN,
        "rate": 0.52,
        "spd": 95,
        "col": (150, 175, 225),
    },
    "hole": {
        "dur": 18.0,
        "fuel": FUEL_HOLE,
        "rate": 0.35,
        "spd": 135,
        "col": (165, 85, 235),
    },
}


class Bullet:
    def __init__(self, x, y, vx=0, vy=-260):
        self.pos = pygame.Vector2(x, y)
        self.vel = pygame.Vector2(vx, vy)

    def upd(self, dt):
        self.pos += self.vel * dt


class Asteroid:
    def __init__(self, x, spd, big=False, tint=(140, 130, 125)):
        self.pos = pygame.Vector2(x, -16)
        self.vel = pygame.Vector2(
            random.uniform(-22, 22), spd + random.uniform(-15, 25)
        )
        self.r = random.randint(12, 16) if big else random.randint(7, 10)
        self.hp = 2 if big else 1
        self.col = tint


class Spark:
    def __init__(self, pos, col):
        ang = random.uniform(0, math.tau)
        spd = random.uniform(35, 120)
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(math.cos(ang) * spd, math.sin(ang) * spd)
        self.col = col
        self.life = random.uniform(0.2, 0.45)

    def upd(self, dt):
        self.life -= dt
        self.pos += self.vel * dt


ORB_META = {
    "spread": ("S", (90, 235, 255)),
    "shield": ("+", (95, 235, 130)),
    "magnet": ("M", (255, 210, 75)),
    "fuel": ("F", (255, 145, 55)),
}


class Powerup:
    def __init__(self, pos, kind):
        self.pos = pygame.Vector2(pos)
        self.kind = kind
        self.vel = pygame.Vector2(0, 52)
        self.r = 8

    def upd(self, dt, target=None, pull=False):
        if pull and target is not None:
            d = target - self.pos
            if 0 < d.length() < 150:
                self.pos += d.normalize() * 210 * dt
                return
        self.pos += self.vel * dt


class SpaceScene:
    def __init__(self, ft):
        self.ft = ft
        self.big = pygame.font.Font(None, 26)
        self.spr = load_image("Space_Rocket.png", (20, 24))
        self.player = None
        self.dest = "moon"
        self.phase = "fly"
        self.outcome = None
        self.done = False
        self.pos = pygame.Vector2(W // 2, H - 40)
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
        self.orbs = []
        self.spread_t = 0.0
        self.magnet_t = 0.0
        self.shield = 0
        self.tank = float(FUEL_MIN)
        self.dist = 0.0
        self.hole_prompted = False
        self.hole_passed = False
        self.rebirth_now = False
        self.alert_t = 0.0

    def open(self, dest, player):
        self.player = player
        self.dest = dest
        cfg = SPACE_CFG[dest]
        self.dur = cfg["dur"]
        self.fuel_goal = cfg["fuel"]
        self.phase = "fly"
        self.outcome = None
        self.done = False
        self.pos = pygame.Vector2(W // 2, H - 36)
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
            [
                random.uniform(0, W),
                random.uniform(0, H),
                random.uniform(25, 95),
                random.choice((1, 1, 2)),
            ]
            for _ in range(55)
        ]
        self.orbs = []
        self.spread_t = 0.0
        self.magnet_t = 0.0
        self.shield = 0
        self.tank = float(FUEL_MIN)
        self.dist = 0.0
        self.hole_prompted = False
        self.hole_passed = False
        self.rebirth_now = False
        self.alert_t = 0.0

    def fire(self):
        if self.spread_t > 0:
            for vx, vy in ((-68, -250), (0, -260), (68, -250)):
                self.bullets.append(Bullet(self.pos.x, self.pos.y - 12, vx, vy))
        else:
            self.bullets.append(Bullet(self.pos.x, self.pos.y - 12))
        self.fire_cd = 0.16 if self.spread_t > 0 else 0.18
        audio.play("laser")

    def spawn_rock(self):
        cfg = SPACE_CFG[self.dest]
        ramp = min(75, self.dist * 0.25) if self.dest == "endless" else 0
        big = random.random() < (0.45 if self.dest != "moon" else 0.25)
        x = random.uniform(18, W - 18)
        self.rocks.append(Asteroid(x, cfg["spd"] + ramp, big, cfg["col"]))

    def update(self, dt, keys):
        for s in self.stars:
            s[1] += s[2] * dt
            if s[1] > H:
                s[0] = random.uniform(0, W)
                s[1] = -2
        for sp in self.sparks:
            sp.upd(dt)
        self.sparks = [sp for sp in self.sparks if sp.life > 0]
        if self.phase != "fly":
            return
        self.t += dt
        if self.inv > 0:
            self.inv -= dt
        if self.fire_cd > 0:
            self.fire_cd -= dt
        if self.spread_t > 0:
            self.spread_t = max(0.0, self.spread_t - dt)
        if self.magnet_t > 0:
            self.magnet_t = max(0.0, self.magnet_t - dt)
        if self.alert_t > 0:
            self.alert_t = max(0.0, self.alert_t - dt)
        if self.dest == "endless":
            self.tank = max(0.0, self.tank - 0.42 * dt)
            self.dist += (6.5 + min(6.0, self.dist * 0.015)) * dt
            if int(self.dist) > self.player.space_best:
                self.player.space_best = int(self.dist)
            if self.dist >= 100 and not self.hole_prompted:
                self.hole_prompted = True
                self.hole_passed = True
                self.bonus_coins += 100
                self.bonus_fuel += 5
                self.alert_t = 3.5
                audio.play("levelup")
        mv = pygame.Vector2(0, 0)
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            mv.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            mv.x += 1
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            mv.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            mv.y += 1
        if mv.length_squared() > 0:
            mv = mv.normalize()
        self.pos += mv * 145 * dt
        self.pos.x = max(14, min(W - 14, self.pos.x))
        self.pos.y = max(46, min(H - 18, self.pos.y))
        # shoot with e or space
        if (keys[pygame.K_SPACE] or keys[pygame.K_e]) and self.fire_cd <= 0:
            self.fire()
        self.spawn_cd -= dt
        if self.spawn_cd <= 0:
            self.spawn_rock()
            rate = SPACE_CFG[self.dest]["rate"]
            if self.dest == "endless":
                rate = max(0.22, rate - self.dist * 0.0012)
            self.spawn_cd = rate * random.uniform(0.75, 1.2)
        for b in self.bullets:
            b.upd(dt)
        self.bullets = [
            b for b in self.bullets if -10 < b.pos.y < H and -10 < b.pos.x < W + 10
        ]
        for r in self.rocks:
            r.pos += r.vel * dt
        self.rocks = [r for r in self.rocks if r.pos.y < H + 24]
        for o in self.orbs:
            o.upd(dt, self.pos, self.magnet_t > 0)
        self.orbs = [o for o in self.orbs if o.pos.y < H + 20]
        self.check_hits()
        if self.hull <= 0:
            self.finish_flight(False)
        elif self.dest == "endless" and self.tank <= 0:
            self.finish_flight(True)
        elif self.dest != "endless" and self.t >= self.dur:
            self.finish_flight(True)

    def burst(self, pos, col, n=8):
        for _ in range(n):
            self.sparks.append(Spark(pos, col))

    def check_hits(self):
        mult = 2 if self.magnet_t > 0 else 1
        dead_b = set()
        for bi, b in enumerate(self.bullets):
            for r in self.rocks:
                if r.hp > 0 and (b.pos - r.pos).length() <= r.r + 3:
                    dead_b.add(bi)
                    r.hp -= 1
                    self.burst(b.pos, (255, 220, 110), 4)
                    if r.hp <= 0:
                        self.kills += 1
                        self.burst(r.pos, r.col, 10)
                        audio.play("hit")
                        self.bonus_coins += 2 * mult
                        fuel_drop = 0.25 if self.dest in ("mars", "endless") else 0.20
                        if random.random() < fuel_drop:
                            fn = (2 if random.random() < DBL_ROCKET else 1) * mult
                            self.bonus_fuel += fn
                        if self.dest == "endless" and random.random() < 0.35:
                            self.orbs.append(Powerup(r.pos, "fuel"))
                        elif random.random() < 0.22:
                            kind = random.choice(("spread", "shield", "magnet"))
                            self.orbs.append(Powerup(r.pos, kind))
                    else:
                        audio.play("select")
                    break
        if dead_b:
            self.bullets = [b for i, b in enumerate(self.bullets) if i not in dead_b]
        self.rocks = [r for r in self.rocks if r.hp > 0]
        kept_orbs = []
        for o in self.orbs:
            if (self.pos - o.pos).length() <= o.r + 11:
                audio.play("heal")
                if o.kind == "spread":
                    self.spread_t = 7.5
                elif o.kind == "magnet":
                    self.magnet_t = 8.5
                elif o.kind == "shield":
                    if self.hull < self.max_hull:
                        self.hull += 1
                    else:
                        self.shield = min(2, self.shield + 1)
                elif o.kind == "fuel":
                    add_f = 1.6 * mult
                    self.tank = min(10.0, self.tank + add_f)
                    self.bonus_fuel += 1
            else:
                kept_orbs.append(o)
        self.orbs = kept_orbs
        if self.inv > 0:
            return
        for r in list(self.rocks):
            if (self.pos - r.pos).length() <= r.r + 7:
                r.hp = 0
                if self.shield > 0:
                    self.shield -= 1
                    self.inv = 0.9
                    self.burst(self.pos, (95, 235, 130), 12)
                    audio.play("confirm")
                else:
                    self.hull -= 1
                    self.inv = 1.1
                    self.burst(self.pos, (255, 90, 70), 14)
                    audio.play("hurt")
                    shake.start(5, 0.3)
                break
        self.rocks = [r for r in self.rocks if r.hp > 0]

    def finish_flight(self, win):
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
            elif self.dest == "endless":
                self.banner = "OUT OF FUEL! DIST: " + str(int(self.dist)) + "m"
            else:
                self.banner = "OUUU SHIIIT TOO FAR NOOooooo...."
        else:
            audio.play("deny")
            self.banner = "HULL REACHED! RETURNING HOME..."

    def handle_key(self, key):
        if self.phase == "choice":
            if key in (pygame.K_e, pygame.K_RETURN):
                audio.play("confirm")
                self.rebirth_now = True
                self.done = True
            elif key == pygame.K_c:
                audio.play("select")
                self.hole_passed = True
                self.inv = 1.5
                self.phase = "fly"
        elif self.phase == "over" and key in (
            pygame.K_e,
            pygame.K_RETURN,
            pygame.K_SPACE,
        ):
            audio.play("confirm")
            self.done = True
        elif self.phase == "fly":
            if key == pygame.K_q:
                self.outcome = "lose"
                self.done = True

    def draw(self, surf):
        void = self.dest == "hole" or self.hole_passed
        bg = (16, 8, 20) if void else (8, 10, 22)
        surf.fill(bg)
        # stars
        for x, y, spd, sz in self.stars:
            col = (200, 140, 255) if void else (180, 195, 230)
            h = sz + 4 if void else sz
            pygame.draw.rect(surf, col, (int(x), int(y), sz, h))
        # dest
        prog = min(1.0, self.t / max(0.1, self.dur))
        if self.dest != "endless" and prog > 0.65:
            dy = int(-30 + (prog - 0.65) * 180)
            if self.dest == "moon":
                pygame.draw.circle(surf, (190, 195, 210), (W // 2, dy), 36)
                pygame.draw.circle(surf, (145, 150, 165), (W // 2 - 12, dy - 6), 8)
            elif self.dest == "mars":
                pygame.draw.circle(surf, (210, 95, 55), (W // 2, dy), 40)
                pygame.draw.circle(surf, (165, 65, 40), (W // 2 - 12, dy - 6), 8)
            else:
                pygame.draw.circle(surf, (140, 60, 220), (W // 2, dy + 16), 46, 3)
                pygame.draw.circle(surf, (0, 0, 0), (W // 2, dy + 16), 34)
        # bullet
        for b in self.bullets:
            pygame.draw.rect(
                surf, (120, 235, 255), (int(b.pos.x) - 1, int(b.pos.y) - 6, 3, 9)
            )
        for o in self.orbs:
            lbl, col = ORB_META[o.kind]
            cx, cy = int(o.pos.x), int(o.pos.y)
            pygame.draw.circle(surf, col, (cx, cy), o.r)
            pygame.draw.circle(surf, (255, 255, 255), (cx, cy), o.r, 1)
            t_img = self.ft.render(lbl, False, (15, 15, 25))
            surf.blit(t_img, t_img.get_rect(center=(cx, cy)))
        # asteroid
        for r in self.rocks:
            cx, cy = int(r.pos.x), int(r.pos.y)
            pygame.draw.circle(surf, r.col, (cx, cy), r.r)
            pygame.draw.circle(
                surf, (65, 60, 65), (cx - r.r // 3, cy - r.r // 4), max(2, r.r // 3)
            )
            pygame.draw.circle(surf, (235, 225, 220), (cx, cy), r.r, 1)
        # sparks
        for sp in self.sparks:
            pygame.draw.rect(surf, sp.col, (int(sp.pos.x), int(sp.pos.y), 2, 2))
        # rocket blink when invul
        if self.inv <= 0 or int(self.inv * 14) % 2 == 0:
            rx, ry = int(self.pos.x), int(self.pos.y)
            flm = random.randint(5, 11)
            pygame.draw.polygon(
                surf,
                (255, 165, 50),
                [(rx - 4, ry + 10), (rx + 4, ry + 10), (rx, ry + 10 + flm)],
            )
            if self.shield > 0:
                pygame.draw.circle(surf, (95, 235, 130), (rx, ry), 15, 1)
            if self.spr:
                surf.blit(self.spr, self.spr.get_rect(center=(rx, ry)))
            else:
                pygame.draw.polygon(
                    surf,
                    (220, 75, 55),
                    [(rx, ry - 12), (rx - 7, ry - 2), (rx + 7, ry - 2)],
                )
                pygame.draw.rect(surf, (215, 225, 235), (rx - 6, ry - 2, 12, 13))
                pygame.draw.polygon(
                    surf,
                    (220, 75, 55),
                    [(rx - 6, ry + 5), (rx - 10, ry + 11), (rx - 6, ry + 11)],
                )
                pygame.draw.polygon(
                    surf,
                    (220, 75, 55),
                    [(rx + 6, ry + 5), (rx + 10, ry + 11), (rx + 6, ry + 11)],
                )
                pygame.draw.rect(surf, (100, 215, 255), (rx - 2, ry, 4, 5))
        # Top HUD
        pygame.draw.rect(surf, (12, 12, 24), (0, 0, W, 28))
        pygame.draw.line(surf, DIALOGUE_BORDER, (0, 28), (W, 28), 1)
        surf.blit(self.ft.render("HULL", False, TXT_COLOR), (8, 8))
        for i in range(self.max_hull):
            col = (80, 220, 125) if i < self.hull else (60, 30, 35)
            pygame.draw.rect(surf, col, (42 + i * 12, 8, 9, 10))
        # fuel (progress bar)
        if self.dest == "endless":
            dtxt = (
                "DIST "
                + str(int(self.dist))
                + "m   (Best "
                + str(self.player.space_best)
                + "m)"
            )
            surf.blit(self.ft.render(dtxt, False, DIALOGUE_NC), (125, 8))
            tbar = pygame.Rect(300, 9, 95, 10)
            pygame.draw.rect(surf, (30, 25, 45), tbar)
            pygame.draw.rect(
                surf,
                (255, 145, 55),
                (tbar.x, tbar.y, int(tbar.w * min(1.0, self.tank / 10.0)), tbar.h),
            )
            pygame.draw.rect(surf, DIALOGUE_BORDER, tbar, 1)
            surf.blit(self.ft.render("TANK", False, TXT_COLOR), (402, 8))
        else:
            bar = pygame.Rect(130, 9, 210, 10)
            pygame.draw.rect(surf, (30, 25, 45), bar)
            pygame.draw.rect(
                surf, (255, 185, 65), (bar.x, bar.y, int(bar.w * prog), bar.h)
            )
            pygame.draw.rect(surf, DIALOGUE_BORDER, bar, 1)
            # showin moon checkpoint
            if self.dest == "mars":
                mx = bar.x + bar.w // 2
                pygame.draw.line(
                    surf, (200, 220, 255), (mx, bar.y - 2), (mx, bar.bottom + 2), 1
                )
                if 0.45 < prog < 0.62:
                    pass_img = self.ft.render(
                        "Passin Moon (5 fuel)!", False, (190, 220, 255)
                    )
                    surf.blit(pass_img, pass_img.get_rect(center=(W // 2, 42)))
            fuel_burnt = int(prog * self.fuel_goal)
            f_txt = "FUEL " + str(fuel_burnt) + "/" + str(self.fuel_goal)
            surf.blit(self.ft.render(f_txt, False, DIALOGUE_NC), (348, 8))
        ptags = []
        if self.spread_t > 0:
            ptags.append("SPREAD " + str(int(self.spread_t) + 1) + "s")
        if self.magnet_t > 0:
            ptags.append("2X MAGNET " + str(int(self.magnet_t) + 1) + "s")
        if self.shield > 0:
            ptags.append("SHIELD x" + str(self.shield))
        if ptags:
            surf.blit(
                self.ft.render("   ".join(ptags), False, (120, 235, 255)), (8, 32)
            )
        if (
            self.dest == "endless"
            and 80 <= self.dist < 100
            and int(self.t * 6) % 2 == 0
        ):
            w_img = self.ft.render(
                "APPROACHING BLACK HOLE ALERT (100m)!", False, (220, 140, 255)
            )
            surf.blit(w_img, w_img.get_rect(center=(W // 2, 42)))
        if self.alert_t > 0:
            a_img = self.ft.render(
                "100m BLACK HOLE PASSED! +100c +5 Fuel (Rebirth needs 100 Fuel!)",
                False,
                DIALOGUE_NC,
            )
            surf.blit(a_img, a_img.get_rect(center=(W // 2, 42)))
        if self.phase == "fly":
            r_tip = "    [100m BONUS CLAIMED]" if self.hole_passed else ""
            hint = self.ft.render(
                "WASD Move    SPACE/E Shoot   Q Abort" + r_tip, False, (150, 155, 180)
            )
            surf.blit(hint, (8, H - 14))
        elif self.phase == "choice":
            box = pygame.Rect(W // 2 - 155, H // 2 - 52, 310, 104)
            pygame.draw.rect(surf, (12, 10, 24), box)
            pygame.draw.rect(surf, (185, 110, 255), box, 2)
            t1 = self.big.render("BLACK HOLE REACHED (100m+)", False, DIALOGUE_NC)
            surf.blit(t1, t1.get_rect(center=(W // 2, box.y + 22)))
            t2 = self.ft.render(
                "You can Rebirth now, or keep flyin forever!", False, TXT_COLOR
            )
            surf.blit(t2, t2.get_rect(center=(W // 2, box.y + 46)))
            t3 = self.ft.render(
                "[E] Rebirth Now    [C] Keep Flyin!", False, (120, 235, 160)
            )
            surf.blit(t3, t3.get_rect(center=(W // 2, box.y + 76)))
        else:
            box = pygame.Rect(W // 2 - 145, H // 2 - 48, 290, 96)
            pygame.draw.rect(surf, (12, 10, 24), box)
            pygame.draw.rect(surf, DIALOGUE_NC, box, 2)
            ttl = self.big.render(self.banner, False, DIALOGUE_NC)
            surf.blit(ttl, ttl.get_rect(center=(W // 2, box.y + 22)))
            loot = (
                "Asteroids: "
                + str(self.kills)
                + "   +"
                + str(self.bonus_coins)
                + "c    +"
                + str(self.bonus_fuel)
                + " Fuel"
            )
            l_img = self.ft.render(loot, False, TXT_COLOR)
            surf.blit(l_img, l_img.get_rect(center=(W // 2, box.y + 48)))
            pr = self.ft.render("Press [E] to continue", False, DIALOGUE_NC)
            surf.blit(pr, pr.get_rect(center=(W // 2, box.y + 74)))
