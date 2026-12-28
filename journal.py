import pygame
from settings import *
from items import INGREDIENT_META
from stats import ENEMY_TYPE
from enemy import SPRITE_MAP
from utils import load_image
from audio import audio

ALL_COMBO = [
    ("sweet", "Pure Sweet"),
    ("sour", "Pure Sour"),
    ("spicy", "Pure Spicy"),
    ("bitter", "Pure Bitter"),
    ("sour+sweet", "Sweet + Sour"),
    ("spicy+sweet", "Sweet + Spicy"),
    ("sour+spicy", "Spicy + Sour"),
    ("bitter+sweet", "Sweet + Bitter"),
    ("bitter+sour", "Sour + Bitter"),
    ("bitter+spicy", "Spicy + Bitter"),
]
TABS = ("Combos", "Ingredients", "Bestiary")


class JournalScene:
    def __init__(self, ft):
        self.ft = ft
        self.tab = 0
        self.top = 0

    def open(self, player):
        self.tab = 0
        self.top = 0

    def _row_count(self):
        if self.tab == 0:
            return len(ALL_COMBO)
        if self.tab == 1:
            return len(INGREDIENT_META)
        return len(ENEMY_TYPE)

    def handle_key(self, key):
        if key in (pygame.K_a, pygame.K_LEFT):
            self.tab = (self.tab - 1) % len(TABS)
            self.top = 0
            audio.play("select")
        elif key in (pygame.K_d, pygame.K_RIGHT):
            self.tab = (self.tab + 1) % len(TABS)
            self.top = 0
            audio.play("select")
        elif key in (pygame.K_w, pygame.K_UP):
            self.top = max(0, self.top - 1)
            audio.play("select")
        elif key in (pygame.K_s, pygame.K_DOWN):
            self.top = min(max(0, self._row_count() - 8), self.top + 1)
            audio.play("select")
        elif key in (pygame.K_q, pygame.K_j, pygame.K_ESCAPE):
            return True
        return False

    def _enemy_icon(self, kind, d):
        mapped = SPRITE_MAP.get(kind)
        spr = (
            (load_image(mapped, (12, 12)) if mapped else None)
            or load_image(kind + ".png", (12, 12))
            or load_image(kind.replace(" ", "_") + ".png", (12, 12))
            or load_image(kind.replace("The ", "") + ".png", (12, 12))
        )
        if spr:
            return spr
        s = pygame.Surface((12, 12))
        s.fill(d["color"])
        return s

    def draw(self, surf, player):
        box = pygame.Rect(W // 2 - 170, 20, 340, 224)
        bg = pygame.Surface(box.size, pygame.SRCALPHA)
        bg.fill(DIALOGUE_BG)
        surf.blit(bg, box.topleft)
        pygame.draw.rect(surf, DIALOGUE_BORDER, box, 1)
        j = player.journal
        surf.blit(
            self.ft.render("Journal & Bestiary", False, DIALOGUE_NC),
            (box.x + 8, box.y + 6),
        )
        stats = (
            "Best: "
            + str(j.get("best_score", 0))
            + "%  Served: "
            + str(j.get("served", 0))
        )
        st_img = self.ft.render(stats, False, TXT_COLOR)
        surf.blit(st_img, (box.right - st_img.get_width() - 8, box.y + 6))
        tx = box.x + 8
        for i, lbl in enumerate(TABS):
            col = DIALOGUE_NC if i == self.tab else (140, 140, 160)
            img = self.ft.render(lbl, False, col)
            surf.blit(img, (tx, box.y + 22))
            tx += img.get_width() + 16
        y = box.y + 42
        if self.tab == 0:
            combos = j.get("combos", {})
            for key, label in ALL_COMBO[self.top : self.top + 8]:
                rec = combos.get(key)
                if rec:
                    stars = "*" * rec["tier"]
                    txt = stars + " " + label + " -> " + rec["name"]
                    right = "x" + str(rec["made"])
                    col = DIALOGUE_NC
                else:
                    txt = "    " + label + " -> ???"
                    right = ""
                    col = (120, 120, 140)
                surf.blit(self.ft.render(txt, False, col), (box.x + 8, y))
                if right:
                    r_img = self.ft.render(right, False, TXT_COLOR)
                    surf.blit(r_img, (box.right - r_img.get_width() - 8, y))
                y += 18
        elif self.tab == 1:
            items = list(INGREDIENT_META.items())[self.top : self.top + 8]
            for name, m in items:
                pygame.draw.circle(surf, m["color"], (box.x + 14, y + 5), 4)
                raw = "Safe raw" if m["edible_raw"] else "TOXIC raw"
                txt = name + " [" + m["flavor"].upper() + "]"
                surf.blit(self.ft.render(txt, False, TXT_COLOR), (box.x + 24, y))
                r_col = (120, 220, 140) if m["edible_raw"] else (240, 100, 100)
                r_img = self.ft.render(raw, False, r_col)
                surf.blit(r_img, (box.right - r_img.get_width() - 8, y))
                y += 18
        else:
            kills = j.get("kills", {})
            entries = list(ENEMY_TYPE.items())[self.top : self.top + 8]
            for kind, d in entries:
                n = kills.get(kind, 0)
                if n > 0:
                    surf.blit(self._enemy_icon(kind, d), (box.x + 8, y + 1))
                    btag = " [B]" if d.get("boss") else ""
                    info = (
                        kind
                        + btag
                        + "  HP"
                        + str(d["hp"])
                        + " A"
                        + str(d["attack"])
                        + " D"
                        + str(d["defense"])
                    )
                    surf.blit(
                        self.ft.render(
                            info, False, DIALOGUE_NC if d.get("boss") else TXT_COLOR
                        ),
                        (box.x + 24, y),
                    )
                    r_img = self.ft.render("x" + str(n), False, (120, 235, 145))
                    surf.blit(r_img, (box.right - r_img.get_width() - 8, y))
                else:
                    pygame.draw.rect(surf, (45, 42, 60), (box.x + 8, y + 1, 12, 12))
                    surf.blit(
                        self.ft.render("??? (undefeated)", False, (120, 120, 140)),
                        (box.x + 24, y),
                    )
                y += 18
        hint = self.ft.render("W/S scroll  A/D tab  J/Q close", False, DIALOGUE_BORDER)
        surf.blit(hint, (box.x + 8, box.bottom - 14))
