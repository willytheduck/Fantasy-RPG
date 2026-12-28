import math
import random
import pygame
from settings import *
from items import INGREDIENT_META
from audio import audio
from utils import load_image, shake
from quests import track as q_track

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


def ease_back(t):
    t = max(0.0, min(1.0, t))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * pow(t - 1.0, 3) + c1 * pow(t - 1.0, 2)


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


class Drop:
    def __init__(self, pos, vel, col, r, life=0.55, grav=220.0):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.col = col
        self.r = r
        self.life = life
        self.max_life = life
        self.grav = grav

    def upd(self, dt):
        self.life -= dt
        self.vel.y += self.grav * dt
        self.pos += self.vel * dt

    def draw(self, surf):
        r = max(1, int(self.r * (self.life / self.max_life)))
        pygame.draw.circle(surf, self.col, (int(self.pos.x), int(self.pos.y)), r)


class Pop:
    def __init__(self, txt, x, y, col, dur=0.75):
        self.txt = txt
        self.pos = pygame.Vector2(x, y)
        self.col = col
        self.t = 0.0
        self.dur = dur

    def upd(self, dt):
        self.t += dt
        self.pos.y -= 20 * dt

    def dead(self):
        return self.t >= self.dur

    def draw(self, surf, ft):
        p = min(1.0, self.t / 0.22)
        eb = ease_back(p)
        sx = 1.35 + (1.0 - 1.35) * eb
        sy = 0.65 + (1.0 - 0.65) * eb
        img = ft.render(self.txt, False, self.col)
        sh = ft.render(self.txt, False, (0, 0, 0))
        w = max(1, int(img.get_width() * sx))
        h = max(1, int(img.get_height() * sy))
        s_img = pygame.transform.scale(img, (w, h))
        s_sh = pygame.transform.scale(sh, (w, h))
        r = s_img.get_rect(center=(int(self.pos.x), int(self.pos.y)))
        surf.blit(s_sh, r.move(1, 1))
        surf.blit(s_img, r)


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
        self.spr = (
            load_image(name + ".png", (24, 24))
            or (
                load_image("Candy_Cane.png", (24, 24)) if name == "Sugar Cane" else None
            )
            or fb_sprite(name, haz)
        )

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
    def __init__(self, ft):
        self.ft = ft
        self.player = None
        self.phase = "select"
        self.done = False
        self.toast_msg = ""
        self.cur = 0
        self.top = 0
        self.batch = []
        self.pend = []
        self.teles = []
        self.items = []
        self.halves = []
        self.trail = []
        self.pm = None
        self.good = 0
        self.bad = 0
        self.splat = pygame.Surface((W, H), pygame.SRCALPHA)
        self.drops = []
        self.drips = []
        self.pops = []
        self.hitstop = 0.0
        self.kick = pygame.Vector2(0, 0)
        self.sw_hits = 0
        self.sw_t = 0.0
        self.qscore = 60
        self.w_cd = 0.0
        self.hover = None
        self.btn_t = 0.0
        self.go_btn = pygame.Rect(W - 126, H - 34, 110, 22)
        self.clr_btn = pygame.Rect(W - 210, H - 34, 76, 22)
        self.sliced_names = []
        self.fill = 0.0
        self.corked = False
        self.cork_y = 20.0
        self.cork_t = 0.0
        self.bubs = []
        self.brew = None
        self.ok_btn = pygame.Rect(W // 2 - 48, H - 36, 96, 22)

    def open(self, player):
        self.player = player
        self.phase = "select"
        self.done = False
        self.toast_msg = ""
        self.cur = 0
        self.top = 0
        self.batch = []
        self.pend = []
        self.teles = []
        self.items = []
        self.halves = []
        self.trail = []
        self.pm = None
        self.good = 0
        self.bad = 0
        self.splat.fill((0, 0, 0, 0))
        self.drops = []
        self.drips = []
        self.pops = []
        self.hitstop = 0.0
        self.kick = pygame.Vector2(0, 0)
        self.sw_hits = 0
        self.sw_t = 0.0
        self.qscore = 60
        self.w_cd = 0.0
        self.hover = None
        self.btn_t = 0.0
        self.sliced_names = []
        self.fill = 0.0
        self.corked = False
        self.cork_y = 20.0
        self.cork_t = 0.0
        self.bubs = []
        self.brew = None
        self.ok_btn = pygame.Rect(W // 2 - 48, H - 36, 96, 22)

    def owned(self):
        return [n for n in INGREDIENT_META if self.player.inventory.get(n, 0) > 0]

    def add(self, name):
        if len(self.batch) >= MAX_BATCH:
            audio.play("deny")
            return
        if self.player.inventory.get(name, 0) - self.batch.count(name) <= 0:
            audio.play("deny")
            return
        self.batch.append(name)
        audio.play("select")

    def q_tier(self):
        if self.qscore >= 80:
            return 3, "Pure Nectar", (255, 215, 90)
        if self.qscore >= 45:
            return 2, "Clean", (120, 220, 160)
        return 1, "Sloppy", (190, 140, 110)

    def spawn_splat(self, pos, col, haz=False):
        n = 16 if haz else random.randint(18, 25)
        for _ in range(n):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(45, 165)
            vel = pygame.Vector2(math.cos(ang) * spd, math.sin(ang) * spd - 40)
            self.drops.append(
                Drop(pos, vel, col, random.randint(2, 4), random.uniform(0.35, 0.65))
            )
            # paint
        for _ in range(7):
            sx = int(pos.x + random.uniform(-18, 18))
            sy = int(pos.y + random.uniform(-16, 16))
            if 14 <= sx <= W - 14 and 14 <= sy <= H - 14:
                pygame.draw.circle(
                    self.splat, (*col, 160), (sx, sy), random.randint(2, 5)
                )
                if random.random() < 0.45:
                    self.drips.append(
                        [
                            float(sx),
                            float(sy),
                            min(H - 14, sy + random.randint(10, 28)),
                            random.uniform(12, 24),
                            col,
                        ]
                    )

    def start_cut(self):
        if not self.batch:
            audio.play("deny")
            return
        for name in self.batch:
            self.player.inventory[name] -= 1
        self.phase = "cut"
        self.pend = []
        self.teles = []
        self.items = []
        self.halves = []
        self.trail = []
        self.drops = []
        self.drips = []
        self.pops = []
        self.splat.fill((0, 0, 0, 0))
        self.pm = None
        self.good = 0
        self.bad = 0
        self.hitstop = 0.0
        self.kick = pygame.Vector2(0, 0)
        self.sw_hits = 0
        self.sw_t = 0.0
        self.qscore = 60
        self.sliced_names = []
        self.fill = 0.0
        self.corked = False
        self.cork_y = 20.0
        self.cork_t = 0.0
        self.bubs = []
        self.brew = None
        self.ok_btn = pygame.Rect(W // 2 - 48, H - 36, 96, 22)
        t = 0.25
        for name in self.batch:
            self.pend.append([t, name, random.uniform(80, W - 80), False])
            t += random.uniform(0.35, 0.55)
        for _ in range(random.choice((1, 2))):
            hx = random.uniform(90, W - 90)
            ht = random.uniform(0.5, max(0.7, t - 0.2))
            self.pend.append([ht, random.choice(list(HAZARDS.keys())), hx, True])
        audio.play("confirm")

    def handle_event(self, ev, sz):
        if self.phase == "select":
            names = self.owned()
            if ev.type == pygame.MOUSEMOTION:
                p = mtcanvas(ev.pos, sz)
                old = self.hover
                if self.go_btn.collidepoint(p):
                    self.hover = "go"
                elif self.clr_btn.collidepoint(p):
                    self.hover = "clr"
                else:
                    self.hover = None
                if self.hover != old:
                    self.btn_t = 0.0
            elif ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_q, pygame.K_ESCAPE):
                    self.done = True
                elif ev.key in (pygame.K_w, pygame.K_UP) and names:
                    self.cur = (self.cur - 1) % len(names)
                    audio.play("select")
                    self._sync_top()
                elif ev.key in (pygame.K_s, pygame.K_DOWN) and names:
                    self.cur = (self.cur + 1) % len(names)
                    audio.play("select")
                    self._sync_top()
                elif ev.key == pygame.K_e and names:
                    self.add(names[self.cur])
                elif ev.key == pygame.K_BACKSPACE and self.batch:
                    self.batch.pop()
                    audio.play("select")
                elif ev.key == pygame.K_RETURN:
                    self.start_cut()
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                p = mtcanvas(ev.pos, sz)
                if self.go_btn.collidepoint(p):
                    self.start_cut()
                elif self.clr_btn.collidepoint(p) and self.batch:
                    self.batch.clear()
                    audio.play("select")
                else:
                    for i, name in enumerate(names[self.top : self.top + 8]):
                        if pygame.Rect(16, 44 + i * 20, 220, 18).collidepoint(p):
                            self.cur = self.top + i
                            self.add(name)
                            break
        elif self.phase == "cut":
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self.pm = mtcanvas(ev.pos, sz)
                self.trail.append([self.pm, 0.14])
                self.sw_hits = 0
                self.sw_t = 0.0
            elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                self.pm = None
                self.sw_hits = 0
                self.sw_t = 0.0
            elif ev.type == pygame.MOUSEMOTION and pygame.mouse.get_pressed()[0]:
                cur = mtcanvas(ev.pos, sz)
                self.trail.append([cur, 0.14])
                if self.pm is not None:
                    dist = (cur - self.pm).length()
                    if dist > 12 and self.w_cd <= 0:
                        audio.play("whoosh")
                        self.w_cd = 0.12
                    if dist > 1.5:
                        self.cut_seg(self.pm, cur)
                self.pm = cur
        elif self.phase == "bottle":
            if ev.type == pygame.KEYDOWN and ev.key in (
                pygame.K_e,
                pygame.K_RETURN,
                pygame.K_SPACE,
            ):
                self.cork_it()
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                p = mtcanvas(ev.pos, sz)
                if self.corked or self.ok_btn.collidepoint(p) or self.fill >= 0.95:
                    self.cork_it()

    def cut_seg(self, a, b):
        vec = b - a
        for it in self.items:
            if not it.cut and seg_hit(a, b, it.pos, it.r):
                it.cut = True
                self.halves.extend(split(it.spr, it.pos, vec))
                if it.haz:
                    self.bad += 1
                    self.sw_hits = 0
                    self.qscore = max(0, self.qscore - 25)
                    self.hitstop = 0.06
                    self.kick = (
                        vec.normalize()
                        if vec.length_squared() > 0
                        else pygame.Vector2(1, 0)
                    ) * 5
                    shake.start(5, 0.25)
                    self.spawn_splat(it.pos, (165, 65, 200), True)
                    self.pops.append(
                        Pop("-25% TOXIC!", it.pos.x, it.pos.y - 8, (255, 85, 85))
                    )
                    audio.play("hazard")
                else:
                    self.good += 1
                    self.sliced_names.append(it.name)
                    self.sw_hits += 1
                    self.sw_t = 0.16
                    col = INGREDIENT_META[it.name]["color"]
                    self.spawn_splat(it.pos, col, False)
                    # apex precision bonus
                    pts = 12 + (8 if abs(it.vel.y) < 90 else 0)
                    self.qscore = min(100, self.qscore + pts)
                    audio.play("squelch")
                    if self.sw_hits >= 2:
                        self.qscore = min(100, self.qscore + 10)
                        self.hitstop = 0.05
                        self.kick = (
                            vec.normalize()
                            if vec.length_squared() > 0
                            else pygame.Vector2(1, 0)
                        ) * 4
                        shake.start(3, 0.16)
                        lbl = (
                            str(self.sw_hits)
                            + "x "
                            + ("JUICY CRIT! (nice)" if self.sw_hits >= 3 else "SLICE!")
                        )
                        self.pops.append(
                            Pop(lbl, it.pos.x, it.pos.y - 12, (255, 220, 90))
                        )
                        for _ in range(10):
                            ang = random.uniform(0, math.tau)
                            self.drops.append(
                                Drop(
                                    it.pos,
                                    pygame.Vector2(math.cos(ang), math.sin(ang)) * 130,
                                    (255, 235, 130),
                                    2,
                                    0.3,
                                    0.0,
                                )
                            )
                            c_sfx = (
                                "combo3"
                                if self.sw_hits >= 4
                                else ("combo2" if self.sw_hits == 3 else "combo1")
                            )
                        audio.play(c_sfx)

    def update(self, dt):
        if self.phase == "bottle":
            self.upd_bottle(dt)
            return
        if self.phase == "select":
            self.btn_t = min(1.0, self.btn_t + dt * 5)
            return
        if self.phase != "cut":
            return
        if self.w_cd > 0:
            self.w_cd -= dt
        if self.sw_t > 0:
            self.sw_t -= dt
            if self.sw_t <= 0:
                self.sw_hits = 0
        self.kick *= max(0.0, 1.0 - 14 * dt)
        for pt in self.trail:
            pt[1] -= dt
        self.trail = [pt for pt in self.trail if pt[1] > 0]
        # for freezing flyin items & particles for a few frame
        if self.hitstop > 0:
            self.hitstop -= dt
            return
        # drips slowly slide down the splater surface
        ndrips = []
        for d in self.drips:
            x, y, max_y, spd, col = d
            ny = y + spd * dt
            pygame.draw.line(
                self.splat, (*col, 150), (int(x), int(y)), (int(x), int(ny)), 2
            )
            if ny < max_y:
                d[1] = ny
                ndrips.append(d)
        self.drips = ndrips
        for dr in self.drops:
            dr.upd(dt)
        self.drops = [dr for dr in self.drops if dr.life > 0]
        for p in self.pops:
            p.upd(dt)
        self.pops = [p for p in self.pops if not p.dead()]
        rest = []
        for row in self.pend:
            row[0] -= dt
            if row[0] <= 0:
                _, name, x, haz = row
                if haz:
                    self.teles.append([0.5, name, x])
                else:
                    self.items.append(FlyItem(name, x, False))
            else:
                rest.append(row)
        self.pend = rest
        trest = []
        for t in self.teles:
            t[0] -= dt
            if t[0] <= 0:
                self.items.append(FlyItem(t[1], t[2], True))
            else:
                trest.append(t)
        self.teles = trest

        kept = []
        for it in self.items:
            it.upd(dt)
            if it.off() and not it.cut and not it.haz:
                self.qscore = max(0, self.qscore - 15)
                self.pops.append(
                    Pop("MISSED! (rip)", it.pos.x, H - 24, (220, 120, 120))
                )
            elif not it.cut and not it.off():
                kept.append(it)
        self.items = kept
        for h in self.halves:
            h.upd(dt)
        self.halves = [h for h in self.halves if not h.off()]
        if (
            not self.pend
            and not self.teles
            and not self.items
            and not self.halves
            and not self.pops
        ):
            if not self.sliced_names:
                self.toast_msg = "Nothing sliced! No potion made."
                self.done = True
            else:
                self.start_bottle()

    def draw(self, surf):
        surf.fill((34, 24, 20))
        ox, oy = int(self.kick.x), int(self.kick.y)
        board = pygame.Rect(10 + ox, 10 + oy, W - 20, H - 20)
        pygame.draw.rect(surf, (145, 98, 60), board)
        pygame.draw.rect(surf, (95, 60, 34), board, 3)
        if self.phase == "select":
            self.draw_sel(surf)
        elif self.phase == "cut":
            surf.blit(self.splat, (ox, oy))
            self.draw_cut(surf)
        elif self.phase == "bottle":
            surf.blit(self.splat, (0, 0))
            self.draw_bottle(surf)

    def draw_sel(self, surf):
        ov = pygame.Surface((W - 20, H - 20), pygame.SRCALPHA)
        ov.fill((15, 12, 22, 185))
        surf.blit(ov, (10, 10))
        surf.blit(
            self.ft.render("Cutting Board - Pick 1 - 4 Items", False, DIALOGUE_NC),
            (18, 18),
        )
        names = self.owned()
        if not names:
            surf.blit(
                self.ft.render("No sliceable crops or items in bag!", False, TXT_COLOR),
                (18, 52),
            )
        for i, name in enumerate(names[self.top : self.top + 8]):
            idx = self.top + i
            sel = idx == self.cur
            avail = self.player.inventory[name] - self.batch.count(name)
            col = DIALOGUE_NC if sel else (TXT_COLOR if avail > 0 else (120, 120, 130))
            flav = INGREDIENT_META[name]["flavor"].upper()
            txt = ("> " if sel else " ") + name + " [" + flav + "] x" + str(avail)
            surf.blit(self.ft.render(txt, False, col), (18, 46 + i * 20))
        if self.top > 0:
            surf.blit(self.ft.render("^", False, DIALOGUE_NC), (238, 46))
        if self.top + 8 < len(names):
            surf.blit(self.ft.render("v", False, DIALOGUE_NC), (238, 186))
        tray = pygame.Rect(256, 44, 206, 150)
        pygame.draw.rect(surf, (25, 20, 35), tray)
        pygame.draw.rect(surf, DIALOGUE_BORDER, tray, 1)
        surf.blit(
            self.ft.render(
                "Batch (" + str(len(self.batch)) + "/" + str(MAX_BATCH) + "):",
                False,
                DIALOGUE_NC,
            ),
            (tray.x + 8, tray.y + 8),
        )
        for j, name in enumerate(self.batch):
            surf.blit(
                self.ft.render(str(j + 1) + ". " + name, False, TXT_COLOR),
                (tray.x + 8, tray.y + 28 + j * 16),
            )
        for key, r, lbl, act in (
            ("clr", self.clr_btn, "Clear", bool(self.batch)),
            ("go", self.go_btn, "Start [Enter]", bool(self.batch)),
        ):
            col = DIALOGUE_NC if act else (100, 100, 115)
            dr = (
                r.inflate(4, 2)
                if (act and self.hover == key and ease_back(self.btn_t) > 0.5)
                else r
            )
            pygame.draw.rect(surf, (20, 18, 30), dr)
            pygame.draw.rect(surf, col, dr, 1)
            img = self.ft.render(lbl, False, col)
            surf.blit(img, img.get_rect(center=dr.center))
        hint = self.ft.render(
            "W/S pick    E/Click add    Backspace undo    Q exit",
            False,
            (180, 180, 200),
        )
        surf.blit(hint, (18, H - 28))

    def draw_cut(self, surf):
        for t, _, x in self.teles:
            if int(t * 16) % 2 == 0:
                warn = pygame.Rect(int(x) - 10, H - 28, 20, 16)
                pygame.draw.rect(surf, (220, 50, 50), warn)
                pygame.draw.rect(surf, (255, 220, 220), warn, 1)
                mk = self.ft.render("!", False, (255, 255, 255))
                surf.blit(mk, mk.get_rect(center=warn.center))
        for it in self.items:
            it.draw(surf)
        for h in self.halves:
            h.draw(surf)
        for dr in self.drops:
            dr.draw(surf)
        for i in range(1, len(self.trail)):
            p1, _ = self.trail[i - 1]
            p2, life = self.trail[i]
            ratio = min(1.0, life / 0.14)
            a, b = (int(p1.x), int(p1.y)), (int(p2.x), int(p2.y))
            pygame.draw.line(surf, (120, 210, 255), a, b, max(1, int(5 * ratio)))
            pygame.draw.line(surf, (255, 255, 255), a, b, max(1, int(2 * ratio)))
        for p in self.pops:
            p.draw(surf, self.ft)
        hud = self.ft.render(
            "Swipe to Slice!    Sliced: " + str(self.good), False, TXT_COLOR
        )
        surf.blit(hud, (16, 14))
        # Juice meter
        _, tname, tcol = self.q_tier()
        bar = pygame.Rect(W - 126, 16, 110, 8)
        pygame.draw.rect(surf, (25, 20, 30), bar)
        fill = int(bar.w * self.qscore / 100)
        if fill > 0:
            pygame.draw.rect(surf, tcol, (bar.x, bar.y, fill, bar.h))
        pygame.draw.rect(surf, DIALOGUE_BORDER, bar, 1)
        qlbl = self.ft.render(tname + "(" + str(self.qscore) + "%)", False, tcol)
        surf.blit(qlbl, (bar.right - qlbl.get_width(), 27))

    def make_brew(self):
        flav_pts = {"sweet": 0, "sour": 0, "spicy": 0, "bitter": 0}
        cols = []
        for name in self.sliced_names:
            m = INGREDIENT_META[name]
            flav_pts[m["flavor"]] += m["potency"]
            cols.append(m["color"])
        n = len(cols)
        col = [sum(c[i] for c in cols) // n for i in range(3)]
        tier, tname, _ = self.q_tier()
        mult = 1.0 if tier == 1 else (1.4 if tier == 2 else 1.75)
        if self.bad > 0:
            mult *= max(0.5, 1.0 - 0.15 * self.bad)
        heal = int(flav_pts["sweet"] * 1.5 * mult) if flav_pts["sweet"] > 0 else 0
        bit = flav_pts["bitter"] // 2
        def_shred = (
            min(6, max(1, int((flav_pts["sour"] // 7) * mult)))
            if flav_pts["sour"] > 0
            else 0
        )
        atk = (
            min(8, max(1, int(((flav_pts["spicy"] + bit) // 7) * mult)))
            if (flav_pts["spicy"] + bit) > 0
            else 0
        )
        if tier == 3:
            if heal > 0:
                heal += 4
            if atk > 0:
                atk += 1
            if def_shred > 0:
                def_shred += 1
        flavs = [f for f in ("sweet", "sour", "spicy", "bitter") if flav_pts[f] > 0]
        ftag = "-".join(f.title() for f in flavs)
        prefix = "Bitter " if self.bad > 0 else ""
        return {
            "name": prefix + tname + " " + ftag + " Brew",
            "flavors": flavs,
            "tier": tier,
            "heal": heal,
            "atk": atk,
            "def_shred": def_shred,
            "color": col,
            "count": 1,
        }

    def start_bottle(self):
        self.phase = "bottle"
        self.brew = self.make_brew()
        self.fill = 0.0
        self.corked = False
        self.cork_y = 26.0
        self.cork_t = 0.0
        self.bubs = []

    def cork_it(self):
        if self.corked:
            self.player.add_potion(self.brew)
            qd = q_track(self.player, "brew", None, 1)
            if qd:
                self.toast_msg += " [Quest ready!]"
            j = self.player.journal
            j["best_score"] = max(j.get("best_score", 0), self.qscore)
            key = "+".join(sorted(self.brew["flavors"]))
            rec = j["combos"].get(key)
            if rec is None:
                j["combos"][key] = {
                    "name": self.brew["name"],
                    "tier": self.brew["tier"],
                    "made": 1,
                }
            else:
                rec["made"] += 1
                if self.brew["tier"] >= rec["tier"]:
                    rec["tier"] = self.brew["tier"]
                    rec["name"] = self.brew["name"]
            self.toast_msg = "Brewed: " + self.brew["name"] + "!"
            self.done = True
            return
        if self.fill >= 0.95:
            self.corked = True
            self.cork_t = 0.0
            audio.play("cork")
            if self.brew["tier"] == 3:
                audio.play("combo3")

    def upd_bottle(self, dt):
        if not self.corked:
            self.fill = min(1.0, self.fill + 0.75 * dt)
            if random.random() < 0.35 and self.fill > 0.1:
                self.bubs.append(
                    [
                        W // 2 + random.uniform(-16, 16),
                        178 - 64 * self.fill * random.random(),
                        random.uniform(18, 34),
                        random.randint(2, 3),
                    ]
                )
        else:
            self.cork_t = min(1.0, self.cork_t + dt * 4)
            self.cork_y = 26.0 + (98.0 - 26.0) * ease_back(self.cork_t)
        nb = []
        for b in self.bubs:
            b[1] -= b[2] * dt
            if b[1] > 180 - 66 * self.fill:
                nb.append(b)
        self.bubs = nb

    def draw_bottle(self, surf):
        ov = pygame.Surface((W - 20, H - 20), pygame.SRCALPHA)
        ov.fill((12, 10, 20, 175))
        surf.blit(ov, (10, 10))
        b = self.brew
        cx = W // 2
        if not self.corked and self.fill < 1.0:
            pygame.draw.line(surf, b["color"], (cx, 36), (cx, 106), 4)
        # flask
        flask = pygame.Rect(cx - 24, 114, 48, 70)
        neck = pygame.Rect(cx - 10, 100, 20, 16)
        pygame.draw.rect(surf, (35, 40, 58), flask)
        pygame.draw.rect(surf, (35, 40, 58), neck)
        # rise blend liquid
        lh = int((flask.h - 4) * self.fill)
        if lh > 0:
            liq = pygame.Rect(flask.x + 2, flask.bottom - 2 - lh, flask.w - 4, lh)
            pygame.draw.rect(surf, b["color"], liq)
        for bx, by, _, br in self.bubs:
            pygame.draw.circle(surf, (255, 255, 255), (int(bx), int(by)), br, 1)
        pygame.draw.rect(surf, (210, 225, 245), flask, 2)
        pygame.draw.rect(surf, (210, 225, 245), neck, 2)
        # cork ani
        if self.corked:
            cork = pygame.Rect(cx - 8, int(self.cork_y), 16, 12)
            pygame.draw.rect(surf, (175, 125, 75), cork)
            pygame.draw.rect(surf, (110, 75, 40), cork, 1)
        stars = "*" * b["tier"]
        ttl = self.ft.render(stars + " " + b["name"] + " " + stars, False, DIALOGUE_NC)
        surf.blit(ttl, ttl.get_rect(center=(cx, 24)))
        parts = []
        if b["heal"] > 0:
            parts.append("Heal +" + str(b["heal"]))
        if b["atk"] > 0:
            parts.append("ATK +" + str(b["atk"]))
        if b["def_shred"] > 0:
            parts.append("Enemy DEF -" + str(b["def_shred"]))
        st = self.ft.render("   ".join(parts), False, TXT_COLOR)
        surf.blit(st, st.get_rect(center=(cx, 204)))
        lbl = (
            "Bottle It! [E]"
            if self.corked
            else ("Cork It! [E]" if self.fill >= 0.95 else "Filling...")
        )
        col = DIALOGUE_NC if (self.corked or self.fill >= 0.95) else (120, 120, 140)
        pygame.draw.rect(surf, (20, 18, 30), self.ok_btn)
        pygame.draw.rect(surf, col, self.ok_btn, 1)
        img = self.ft.render(lbl, False, col)
        surf.blit(img, img.get_rect(center=self.ok_btn.center))

    def _sync_top(self):
        if self.cur < self.top:
            self.top = self.cur
        if self.cur >= self.top + 8:
            self.top = self.cur - 7
