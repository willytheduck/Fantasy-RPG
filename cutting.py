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
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                p = mtcanvas(ev.pos, sz)
                if self.go_btn.collidepoint(p):
                    self.start_cut()
                elif self.clr_btn.collidepoint(p) and self.batch:
                    self.batch.clear()
                    Audio.play("select")
                else:
                    for i, name in enumerate(names[:8]):
                        if pygame.Rect(16,44+i*20, 220, 18).collidepoint(p):
                            self.cur = i
                            self.add(name)
                            break
            elif self.phase == "cut":
                if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    self.pm = mtcanvas(ev.pos,sz)
                    self.trail.append([self.pm, 0.14])
                elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                    self.pm = None
                elif ev.type == pygame.MOUSEMOTION and pygame.mouse.get_pressed()[0]:
                    cur = mtcanvas(ev.pos, sz)
                    self.trail.append([cur, 0.14])
                    if self.pm is not None and (cur - self.pm). length()>1.5:
                        self.cut_seg(self.pm, cur)
                    self.pm = cur
    def cut_seq(self,a,b):
        vec = b -a
        for it in self.items:
            if not it.cut and seg_hit(a,b,it.pos,it.r):
                it.cut = True
                self.halves.extend(split(it.spr, it.pos, vec))
                if it.haz:
                    self.bad += 1
                    Audio.play("deny")
                else:
                    self.good += 1
                    Audio.play("hit")
    def update(self, dt):
        if self.phase != "cut":
            return
        for pt in self.trail:
            pt[1] -= dt
        self.trail = [pt for pt in self.trail if pt[1]> 0]
        rest = []
        for row in self.pend:
            row[0] -= dt
            if row[0] <= 0:
                _, name, x, haz = row
                if haz:
                    self.teles.append([0.5, name, x])
                else:
                    self.items.append(FlyItem(name,x,False))
            else:
                rest.append(row)
        self.pend = rest
        trest = []
        for t in self.telse:
            t[0] -= dt
            if t[0] <= 0:
                self.items.append(FlyItem(t[1], t[2], True))
            else:
                trest.append(t)
        self.teles = trest
        for it in self.items:
            it.upd(dt)
        self.items = [i for i in self.items if not i.cut and not i.off()]
        if not self.pend and not self.teles and not self.items and not self.halves:
            self.toast_msg = "Sliced " + str(self.good) + " (Hazards: " + str(self.bad) +")"
            self.done = True
    def draw(self,surf):
        surf.fill((34,24,20))
        board = pygame.Rect(10,10,W-20,H-20)
        pygame.draw.rect(surf, (145,98,60), board)
        pygame.draw.rect(surf, (95,60,34), board, 3)
        if self.phase == "select":
            self.draw_sel(surf)
        elif self.phase == "cut":
            self.draw_cut(surf)
    def draw_sel(self,surf):
        ov = pygame.Surface((W-20, H-20), pygame.SRCALPHA)
        ov.fill((15,12,22,185))
        surf.blit(ov, (10,10))
        surf.blit(self.ft.render("Cutting Board - Pick 1 - 4 Items", False, DIALOGUE_NC), (18,18))
        names = self.owned()
        if not names:
            surf.blit(self.ft.render("No sliceable crops or items in bag!", False, TXT_COLOR), (18,52))
        for i, name in enumerate(names[:8]):
            sel = i == self.cur
            avail = self.player.inventory[name] - self.batch.count(name)
            col = DIALOGUE_NC if sel else (TXT_COLOR if avail > 0 else (120,120,130))
            flav = INGREDIENT_META[name]["flavor"].upper()
            txt = ("> " if sel else " ") + name + " [" + flav + "] x" + str(avail)
            surf.blit(self.ft.render(txt, False, col), (18, 46 + i * 20)) 
        tray = pygame.Rect(256,44,206,150)
        pygame.draw.rect(surf, (25,20,35), tray)
        pygame.draw.rect(surf, DIALOGUE_BORDER, tray,1)
        surf.blit(self.ft.render("Batch (" + str(len(self.batch)) + "/" + str(MAX_BATCH) + "):", False, DIALOGUE_NC), (tray.x +8, tray.y + 8))
        for j, name in enumerate(self.batch):
            surf.blit(self.ft.render(str(j+1)+ ". "+name, False, TXT_COLOR), (tray.x+8, tray.y+28+j*16))
        for r, lbl, act in ((self.clr_btn, "Clear", bool(self.batch)), (self.go_btn, "Start [Enter]", bool(self.batch))):
            col = DIALOGUE_NC if act else (100,100,115)
            pygame.draw.rect(surf, (20,18,30),r)
            pygame.draw.rect(surf, col, r, 1)
            img = self.ft.render(lbl, False, col)
            surf.blit(img, img.get_rect(center=r.center))
        hint = self.ft.render("W/S pick    E/Click add    Backspace undo    Q exit", False, (180,180,200))
        surf.blit(hint, (18, H-28))
    def draw_cut(self, surf):
        for t, _, x in self.teles:
            if int(t*16) % 2 == 0:
                warn = pygame.Rect(int(x) - 10, H -28, 20,16)
                pygame.draw.rect(surf, (220,50,50), warn)
                pygame.draw.rect(surf, (255,220,220), warn,1)
                mk = self.ft.render("!", False, (255,255,255))
                surf.blit(mk, mk.get_rect(center=warn.center))
        for it in self.items:
            it.draw(surf)
        for h in self.halves:
            h.draw(surf)
        for i in range(1, len(self.trail)):
            p1, _ = self.trail[i-1]
            p2, life = self.trail[i]
            ratio = min(1.0, life/0.14)
            a,b = (int(p1.x), int(p1.y)), (int(p2.x), int(p2.y))
            pygame.draw.line(surf, (120,210,255), a,b,max(1,int(5*ratio)))
            pygame.draw.line(surf, (255,255,255), a,b, max(1, int(2*ratio)))
        hud = self.ft.render("Hold Left Mouse & Swipe!    Sliced: " + str(self.good), False, TXT_COLOR)
        surf.blit(hud, (16,14))