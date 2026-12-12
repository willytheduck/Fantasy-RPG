import random
import pygame
from settings import *
from items import ITEMS
from recipes import RECIPES, can_craft, craft
from audio import audio
from utils import load_image

class CookScene:
    def __init__(self,ft):
        self.ft = ft
        self.player= None
        self.cur = 0
        self.msg = ""
        self.done = False
        self.steams = []
        self.pot_t = 0.0
        self.pot_img = load_image("Cooking Pot Big.png", (64,64))
        self.cook_btn = pygame.Rect(W-126,H-34, 110,22)
    def open(self,player):
        self.player = player
        self.cur = 0
        self.msg = ""
        self.done = False
        self.steams = []
        self.pot_t = 0.0
    def recipes(self):
        return RECIPES.get("Kitchen", [])
    def cook_sel(self):
        recs = self.recipes()
        if not recs:
            return
        res, needs = recs[self.cur]
        ok, msg = craft(self.player, res, needs)
        self.msg = msg
        if ok:
            audio.play("cook")
            self.pot_t = 0.45
            for _ in range(12):
                self.steams.append([355 + random.uniform(-16,16), 118, random.uniform(22,42), random.uniform(0.5, 0.9)])
            else:
                audio.play("deny")
    def handle_event(self,ev,sz):
        recs = self.recipes()
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_q, pygame.K_ESCAPE):
                self.done = True
            elif ev.key in (pygame.K_w, pygame.K_UP) and recs:
                self.cur = (self.cur - 1) % len(recs)
                self.msg = ""
                audio.play("select")
            elif ev.key in (pygame.K_s, pygame.K_DOWN) and recs:
                self.cur = (self.cur + 1) % len(recs)
                self.msg = ""
                audio.plaY("select")
            elif ev.key in (pygame.K_e, pygame.K_RETURN):
                self.cook_sel()
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            mx, my = ev.pos
            sw,sh = sz
            p = pygame.Vector2(mx*W/max(1,sw), my * H/max(1,sh))
            if self.cook_btn.collidepoint(p):
                self.cook_sel()
            else:
                for i in range(len(recs)):
                    if pygame.Rect(18, 46 + i *20, 220,18).collidepoint(p):
                        self.cur = i
                        self.msg = ""
                        audio.play("select")
                        break
    def update(self,dt):
        if self.pot_t > 0:
            self.pot_t = max(0.0, self.pot_t - dt)
        if random.random() < 0.08:
            self.steams.append([355 + random.uniform(-12,12), 116, random.uniform(14,24), 0.7])
        ns = []
        for s in self.steams:
            s[1] -= s[2] * dt
            s[3] -= dt
            if s[3] > 0:
                ns.append(s)
        self.steams = ns
    def draw(self,surf):
        surf.fill((28,20,22))
        pygame.draw.rect(surf, (48,34,32), (10,10,W-20,H-20))
        pygame.draw.rect(surf, (110, 75, 55), (10,10,W-20,H-20),2)
        surf.blit(self.ft.render("Kitchen Stove - Cook Meals", False, DIALOGUE_NC), (18,18))
        recs = self.recipes()
        for i, (res, needs) in enumerate(recs):
            sel = i == self.cur
            ok = can_craft(self.player.inventory, needs)
            col = DIALOGUE_NC if sel else (TXT_COLOR if ok else (130,130,145))
            owned = self.player.inventory.get(res, 0)
            txt = ("> " if sel else " ") + res + " (x" + str(owned) + ")"
            surf.blit(self.ft.render(txt, False, col), (18,48 + i * 20))
        # Cooking pot on the right
        px, py = 255,138
        if self.pot_t > 0:
            py += int(random.uniform(-2,2))
        if self.pot_img:
            surf.blit(self.pot_img, self.pot_img.get_rect(center=(px,py)))
        else:
            pygame.draw.ellipse(surf, (235, 120, 40), (px - 22, py + 16, 44, 12))
            pygame.draw.rect(surf, (70, 75, 90), (px - 26, py - 18,52,36))
            pygame.draw.ellipse(surf, (170,110,60), (px-24,py-24,48,12))
        for sx, sy, _, sl in self.steams:
            pygame.draw.circle(surf, (220, 220, 235), (int(sx), int(sy)), 3 if sl > 0.35 else 2)
        #Recipe
        if recs:
            res, needs = recs[self.cur]
            box = pygame.Rect(18, H - 84, 310, 48)
            pygame.draw.rect(surf, (18, 15,25), box)
            pygame.draw.rect(surf, DIALOGUE_BORDER, box, 1)
            surf.blit(self.ft.render(ITEMS[res].desc, False, TXT_COLOR), (box.x + 6, box.y + 6))
            parts = [n + " " + str(self.player.inventory.get(n, 0)) + "/" + str(c) for n, c in needs.items()]
            surf.blit(self.ft.render("Needs: " + ", ".join(parts), False, DIALOGUE_NC), (box.x+6, box.y+24))
        if self.msg:
            surf.blit(self.ft.render(self.msg, False, DIALOGUE_NC), (18,H-28))
        else:
            surf.blit(self.ft.render("W/S   E/Click cook   Q exit", False, (100,180,200)), (18, H - 28))
        ok = bool(recs and can_craft(self.player.inventory, recs[self.cur][1]))
        col = DIALOGUE_NC if ok else (110,110,125)
        pygame.draw.rect(surf, (20,18,30), self.cook_btn)
        pygame.draw.rect(surf, col, self.cook_btn, 1)
        img = self.ft.render("Cook [E]", False, col)
        surf.blit(img, img.get_rect(center=self.cook_btn.center))