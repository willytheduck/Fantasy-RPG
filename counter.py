import random
import pygame
from settings import *
from orders import make_order, eval_brew, TIER_NAMES
from audio import audio
from utils import shake, load_image


class CounterScene:
    def __init__(self, ft):
        self.ft = ft
        self.player = None
        self.ord = None
        self.cur = 0
        self.phase = "serve"
        self.mood = "great"
        self.react_t = 0.0
        self.react_msg = ""
        self.parts = []
        self.done = False
        self.srv_btn = pygame.Rect(W - 116, H - 34, 100, 22)
        self.nxt_btn = pygame.Rect(W - 224, H - 34, 100, 22)

    def open(self, player):
        self.player = player
        if self.ord is None:
            self.ord = make_order(player.rep)
        self.cur = 0
        self.phase = "serve"
        self.parts = []
        self.done = False

    def brews(self):
        return [p for p in self.player.potions if p["count"] > 0]

    def skip_order(self):
        self.ord = make_order(self.player.rep)
        self.cur = 0
        audio.play("select")

    def serve(self):
        bs = self.brews()
        if not bs:
            audio.play("deny")
            return
        self.cur = min(self.cur, len(bs) - 1)
        b = bs[self.cur]
        b["count"] -= 1
        mood, coins, rep, seed, msg = eval_brew(self.ord, b)
        self.player.coins += coins
        self.player.rep += rep
        self.player.journal["served"] = self.player.journal.get("served", 0) + 1
        self.player.clean_potions()
        if seed:
            self.player.inventory[seed] = self.player.inventory.get(seed, 0) + 1
            msg += "  Tip: +1 " + seed + "!"
        self.mood = mood
        self.react_msg = msg
        self.react_t = 1.6
        self.phase = "react"
        self.parts = []
        if mood in ("great", "spicy", "sour"):
            audio.play("combo2" if mood != "great" else "combo3")
            if mood == "spicy":
                shake.start(3, 0.2)
            pcol = (
                (255, 110, 60)
                if mood == "spicy"
                else ((240, 230, 80) if mood == "sour" else (255, 220, 90))
            )
            for _ in range(18):
                self.parts.append(
                    [
                        110 + random.uniform(-18, 18),
                        100,
                        random.uniform(-55, 55),
                        random.uniform(-85, -25),
                        pcol,
                        random.uniform(0.6, 1.2),
                    ]
                )
        elif mood == "ok":
            audio.play("confirm")
        else:
            audio.play("hazard")
            shake.start(4, 0.25)
            for _ in range(12):
                self.parts.append(
                    [
                        110 + random.uniform(-16, 16),
                        100,
                        random.uniform(-40, 40),
                        random.uniform(-50, -15),
                        (150, 90, 190),
                        0.9,
                    ]
                )

    def handle_event(self, ev, sz):
        bs = self.brews()
        if self.phase == "react":
            if ev.type == pygame.KEYDOWN and ev.key in (
                pygame.K_e,
                pygame.K_RETURN,
                pygame.K_SPACE,
            ):
                self.finish_react()
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self.finish_react()
            return
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_q, pygame.K_ESCAPE):
                self.done = True
            elif ev.key in (pygame.K_w, pygame.K_UP) and bs:
                self.cur = (self.cur - 1) % len(bs)
                audio.play("select")
            elif ev.key in (pygame.K_s, pygame.K_DOWN) and bs:
                self.cur = (self.cur + 1) % len(bs)
                audio.play("select")
            elif ev.key in (pygame.K_e, pygame.K_RETURN):
                self.serve()
            elif ev.key == pygame.K_n:
                self.skip_order()
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            mx, my = ev.pos
            sw, sh = sz
            p = pygame.Vector2(mx * W / max(1, sw), my * H / max(1, sh))
            if self.srv_btn.collidepoint(p):
                self.serve()
            elif self.nxt_btn.collidepoint(p):
                self.skip_order()
            else:
                for i in range(min(7, len(bs))):
                    if pygame.Rect(236, 46 + i * 22, 226, 20).collidepoint(p):
                        self.cur = i
                        audio.play("select")
                        break

    def finish_react(self):
        self.ord = make_order(self.player.rep)
        self.phase = "serve"
        self.parts = []

    def update(self, dt):
        if self.phase != "react":
            return
        self.react_t -= dt
        np = []
        for p in self.parts:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[5] -= dt
            if p[5] > 0:
                np.append(p)
        self.parts = np
        if self.react_t <= 0:
            self.finish_react()

    def draw_face(self, surf, cx, cy):
        who = self.ord["who"].split(" ")[0]
        m = self.mood if self.phase == "react" else "normal"
        spr = load_image(who + "_" + m + ".png", (44, 44)) or load_image(
            who + ".png", (44, 44)
        )
        r = pygame.Rect(cx - 22, cy - 22, 44, 44)
        if spr:
            surf.blit(spr, r.topleft)
        else:
            pygame.draw.rect(surf, self.ord["col"], r)
            pygame.draw.rect(surf, DIALOGUE_BORDER, r, 1)
            if self.phase == "react":
                lbl = self.ft.render(m.upper(), False, TXT_COLOR)
                surf.blit(lbl, lbl.get_rect(center=r.center))

    def draw(self, surf):
        surf.fill((24, 20, 30))
        pygame.draw.rect(surf, (42, 34, 48), (10, 10, W - 20, H - 20))
        pygame.draw.rect(surf, (130, 100, 75), (10, 10, W - 20, H - 20), 2)
        surf.blit(self.ft.render("Adventurer Counter", False, DIALOGUE_NC), (18, 18))
        info = "Coins: " + str(self.player.coins) + "   Rep: " + str(self.player.rep)
        r_img = self.ft.render(info, False, TXT_COLOR)
        surf.blit(r_img, (W - r_img.get_width() - 18, 18))
        cbox = pygame.Rect(18, 44, 206, 174)
        pygame.draw.rect(surf, (20, 18, 30), cbox)
        pygame.draw.rect(surf, DIALOGUE_BORDER, cbox, 1)
        self.draw_face(surf, 110, 88)
        for x, y, _, _, col, _ in self.parts:
            pygame.draw.circle(surf, col, (int(x), int(y)), 3)
        who = self.ft.render(self.ord["who"], False, DIALOGUE_NC)
        surf.blit(who, who.get_rect(center=(cbox.centerx, 126)))
        msg = self.react_msg if self.phase == "react" else self.ord["line"]

        words = msg.split(" ")
        lines, cur = [], ""
        for w in words:
            t = w if not cur else cur + " " + w
            if self.ft.size(t)[0] <= cbox.width - 14:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        yy = 144
        for ln in lines[:4]:
            surf.blit(self.ft.render(ln, False, TXT_COLOR), (cbox.x + 8, yy))
            yy += 13

        bbox = pygame.Rect(232, 44, 230, 174)
        pygame.draw.rect(surf, (20, 18, 30), bbox)
        pygame.draw.rect(surf, DIALOGUE_BORDER, bbox, 1)
        bs = self.brews()
        if not bs:
            surf.blit(
                self.ft.render("No brews! Slice som first.", False, (160, 160, 175)),
                (bbox.x + 8, bbox.y + 12),
            )
        for i, b in enumerate(bs[:7]):
            sel = i == self.cur
            col = DIALOGUE_NC if sel else TXT_COLOR
            y = bbox.y + 8 + i * 22
            pygame.draw.circle(surf, b["color"], (bbox.x + 12, y + 6), 3)
            txt = ("> " if sel else " ") + ("*" * b["tier"]) + " " + b["name"]
            surf.blit(self.ft.render(txt, False, col), (bbox.x + 18, y))
            cnt = self.ft.render("x" + str(b["count"]), False, col)
            surf.blit(cnt, (bbox.right - cnt.get_width() - 8, y))
        if self.phase == "serve":
            for r, lbl, act in (
                (self.nxt_btn, "Next [N]", True),
                (self.srv_btn, "Serve [E]", bool(bs)),
            ):
                col = DIALOGUE_NC if act else (110, 110, 125)
                pygame.draw.rect(surf, (20, 18, 30), r)
                pygame.draw.rect(surf, col, r, 1)
                img = self.ft.render(lbl, False, col)
                surf.blit(img, img.get_rect(center=r.center))
            surf.blit(
                self.ft.render(
                    "W/S pick  E serve  N next  Q exit", False, (180, 180, 200)
                ),
                (18, H - 28),
            )
        else:
            surf.blit(
                self.ft.render(
                    "Press [E] or Click to continue....", False, DIALOGUE_NC
                ),
                (18, H - 28),
            )
