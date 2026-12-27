import random
import pygame
from settings import *
from items import ITEMS
from recipes import RECIPES, can_craft
from audio import audio
from utils import load_image, shake
from quests import track as q_track


class CookScene:
    def __init__(self, ft):
        self.ft = ft
        self.player = None
        self.cur = 0
        self.msg = ""
        self.done = False
        self.steams = []
        self.pot_t = 0.0
        self.phase = "pick"
        self.target = None
        self.needle = 0.0
        self.ndir = 1
        self.nspeed = 1.45
        self.zone = (0.39, 0.61)
        self.pot_img = load_image("Cooking Pot Big.png", (64, 64)) or load_image(
            "Cooking.png", (64, 64)
        )
        self.cook_btn = pygame.Rect(W - 126, H - 34, 110, 22)
        self.bar = pygame.Rect(272, 198, 166, 12)

    def open(self, player):
        self.player = player
        self.cur = 0
        self.msg = ""
        self.done = False
        self.steams = []
        self.pot_t = 0.0
        self.phase = "pick"
        self.target = None

    def recipes(self):
        return RECIPES.get("Kitchen", [])

    def start_heat(self):
        recs = self.recipes()
        if not recs:
            return
        res, needs = recs[self.cur]
        if not can_craft(self.player.inventory, needs):
            self.msg = "Not enough ingredients. (go grab some)"
            audio.play("deny")
            return
        for n, c in needs.items():
            self.player.inventory[n] -= c
        self.target = res
        self.phase = "heat"
        self.needle = 0.0
        self.ndir = 1
        self.msg = "Hit [E] or Click inside GREEN! (gl)"
        audio.play("confirm")

    def stop_heat(self):
        if self.zone[0] <= self.needle <= self.zone[1]:
            out = "Golden " + self.target
            self.msg = "GOLDEN! Cooked " + out + "!"
            audio.play("combo3")
            shake.start(2, 0.14)
            scol = (255, 225, 100)
        elif 0.18 <= self.needle <= 0.82:
            out = self.target
            self.msg = "Cooked " + out + "!"
            audio.play("cook")
            scol = (230, 230, 240)
        else:
            out = "Scorched " + self.target
            self.msg = "Scorched! Got " + out + "."
            audio.play("hazard")
            scol = (150, 120, 120)
        self.player.inventory[out] = self.player.inventory.get(out, 0) + 1
        qd = q_track(self.player, "cook", self.target, 1)
        if qd:
            self.msg += " [Quest ready!]"
        self.pot_t = 0.45
        for _ in range(14):
            self.steams.append(
                [
                    355 + random.uniform(-16, 16),
                    118,
                    random.uniform(22, 42),
                    random.uniform(0.5, 0.9),
                    scol,
                ]
            )
        self.phase = "pick"
        self.target = None

    def handle_event(self, ev, sz):
        recs = self.recipes()
        if self.phase == "heat":
            if ev.type == pygame.KEYDOWN and ev.key in (
                pygame.K_e,
                pygame.K_RETURN,
                pygame.K_SPACE,
            ):
                self.stop_heat()
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self.stop_heat()
            return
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
                audio.play("select")
            elif ev.key in (pygame.K_e, pygame.K_RETURN):
                self.start_heat()
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            mx, my = ev.pos
            sw, sh = sz
            p = pygame.Vector2(mx * W / max(1, sw), my * H / max(1, sh))
            if self.cook_btn.collidepoint(p):
                self.start_heat()
            else:
                for i in range(len(recs)):
                    if pygame.Rect(18, 44 + i * 16, 220, 15).collidepoint(p):
                        self.cur = i
                        self.msg = ""
                        audio.play("select")
                        break

    def update(self, dt):
        if self.pot_t > 0:
            self.pot_t = max(0.0, self.pot_t - dt)
        if self.phase == "heat":
            self.needle += self.ndir * self.nspeed * dt
            if self.needle >= 1.0:
                self.needle = 1.0
                self.ndir = -1
            elif self.needle <= 0.0:
                self.needle = 0.0
                self.ndir = 1
        if random.random() < 0.08:
            self.steams.append(
                [
                    355 + random.uniform(-12, 12),
                    116,
                    random.uniform(14, 24),
                    0.7,
                    (220, 220, 235),
                ]
            )
        ns = []
        for s in self.steams:
            s[1] -= s[2] * dt
            s[3] -= dt
            if s[3] > 0:
                ns.append(s)
        self.steams = ns

    def draw(self, surf):
        surf.fill((28, 20, 22))
        pygame.draw.rect(surf, (48, 34, 32), (10, 10, W - 20, H - 20))
        pygame.draw.rect(surf, (110, 75, 55), (10, 10, W - 20, H - 20), 2)
        surf.blit(
            self.ft.render("Kitchen Stove - Cook Meals", False, DIALOGUE_NC), (18, 18)
        )
        recs = self.recipes()
        for i, (res, needs) in enumerate(recs):
            sel = i == self.cur
            ok = can_craft(self.player.inventory, needs)
            col = DIALOGUE_NC if sel else (TXT_COLOR if ok else (130, 130, 145))
            owned = self.player.inventory.get(res, 0)
            gold = self.player.inventory.get("Golden " + res, 0)
            gtxt = " +" + str(gold) + "G" if gold > 0 else ""
            txt = ("> " if sel else " ") + res + " (x" + str(owned) + gtxt + ")"
            surf.blit(self.ft.render(txt, False, col), (18, 44 + i * 16))
        # Cooking pot on the right
        px, py = 355, 130
        if self.pot_t > 0 or self.phase == "heat":
            py += int(random.uniform(-1, 1))
        if self.pot_img:
            surf.blit(self.pot_img, self.pot_img.get_rect(center=(px, py)))
        else:
            pygame.draw.ellipse(surf, (235, 120, 40), (px - 22, py + 16, 44, 12))
            pygame.draw.rect(surf, (70, 75, 90), (px - 26, py - 18, 52, 36))
            pygame.draw.ellipse(surf, (170, 110, 60), (px - 24, py - 24, 48, 12))
        for sx, sy, _, sl, scol in self.steams:
            pygame.draw.circle(surf, scol, (int(sx), int(sy)), 3 if sl > 0.35 else 2)
        # heat timing
        if self.phase == "heat":
            b = self.bar
            pygame.draw.rect(surf, (165, 55, 55), b)
            mid = pygame.Rect(b.x + int(b.w * 0.18), b.y, int(b.w * 0.64), b.h)
            pygame.draw.rect(surf, (220, 185, 65), mid)
            gold_r = pygame.Rect(
                b.x + int(b.w * self.zone[0]),
                b.y,
                int(b.w * (self.zone[1] - self.zone[0])),
                b.h,
            )
            pygame.draw.rect(surf, (80, 210, 115), gold_r)
            pygame.draw.rect(surf, DIALOGUE_BORDER, b, 1)
            nx = b.x + int(b.w * self.needle)
            pygame.draw.rect(surf, (255, 255, 255), (nx - 2, b.y - 3, 4, b.h + 6))
        # Recipe
        if recs:
            res, needs = recs[self.cur]
            box = pygame.Rect(18, H - 84, 310, 48)
            pygame.draw.rect(surf, (18, 15, 25), box)
            pygame.draw.rect(surf, DIALOGUE_BORDER, box, 1)
            surf.blit(
                self.ft.render(ITEMS[res].desc, False, TXT_COLOR),
                (box.x + 6, box.y + 6),
            )
            parts = [
                n + " " + str(self.player.inventory.get(n, 0)) + "/" + str(c)
                for n, c in needs.items()
            ]
            surf.blit(
                self.ft.render("Needs: " + ", ".join(parts), False, DIALOGUE_NC),
                (box.x + 6, box.y + 24),
            )
        if self.msg:
            surf.blit(self.ft.render(self.msg, False, DIALOGUE_NC), (18, H - 28))
        else:
            surf.blit(
                self.ft.render(
                    "W/S pick   E/Click cook   Q exit", False, (180, 180, 200)
                ),
                (18, H - 28),
            )
        ok = self.phase == "heat" or bool(
            recs and can_craft(self.player.inventory, recs[self.cur][1])
        )
        col = DIALOGUE_NC if ok else (110, 110, 125)
        pygame.draw.rect(surf, (20, 18, 30), self.cook_btn)
        pygame.draw.rect(surf, col, self.cook_btn, 1)
        lbl = "Stir! [E]" if self.phase == "heat" else "Cook [E]"
        img = self.ft.render(lbl, False, col)
        surf.blit(img, img.get_rect(center=self.cook_btn.center))
