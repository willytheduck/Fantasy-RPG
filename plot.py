import random
import pygame
from settings import *
from items import tool_power
from quests import track as q_track

CROPS = {
    "Radish Seed": {"crop": "Radish", "days": 1, "xp": 3, "color": (220, 80, 110)},
    "Carrot Seed": {"crop": "Carrot", "days": 2, "xp": 6, "color": (240, 140, 40)},
    "Corn Seed": {"crop": "Corn", "days": 3, "xp": 10, "color": (245, 210, 65)},
    "Sunberry Seed": {
        "crop": "Sunberry",
        "days": 1,
        "xp": 5,
        "color": (255, 190, 70),
        "special": True,
    },
    "Lemon Seed": {
        "crop": "Sour Lemon",
        "days": 2,
        "xp": 7,
        "color": (240, 230, 70),
        "special": True,
    },
    "Pepper Seed": {
        "crop": "Ember Pepper",
        "days": 2,
        "xp": 8,
        "color": (235, 65, 50),
        "special": True,
    },
    "Nightcap Spore": {
        "crop": "Nightcap Shroom",
        "days": 3,
        "xp": 11,
        "color": (160, 80, 220),
        "special": True,
    },
    "Bitter Seed": {
        "crop": "Bitter Root",
        "days": 3,
        "xp": 12,
        "color": (150, 95, 65),
        "special": True,
    },
}


def current_day(now):
    t = now + DAY_SHOUR * DAY_LEN / 24
    return int(t // DAY_LEN) + 1


def clock_txt(now):
    t = now + DAY_SHOUR * DAY_LEN / 24
    day = current_day(now)
    hours = (t % DAY_LEN) / DAY_LEN * 24
    return (
        "Day "
        + str(day)
        + " "
        + str(int(hours)).zfill(2)
        + ":"
        + str(int((hours % 1) * 60)).zfill(2)
    )


class Plot:
    def __init__(self, x, y, special=False, winter=False):
        self.pos = pygame.Vector2(x, y)
        self.size = TILE_SIZE
        self.name = "Plot"
        self.special = special
        self.state = "empty"  # empty, tilled, planted
        self.seed = None
        self.planted_at = 0.0  # play_time when planted
        self.watered = False
        self.fert = False
        self.fx_at = -1000
        self.fx_col = (90, 175, 255)
        self.winter = winter

    def rect(self):
        return pygame.Rect(int(self.pos.x), int(self.pos.y), self.size, self.size)

    def growth(self, now, mult=1.0):
        if self.state != "planted":
            return 0.0
        total = (CROPS[self.seed]["days"] * DAY_LEN) / max(1.0, mult)
        return min(1.0, (now - self.planted_at) / total)

    def action_label(self, now, seed, mult=1.0):
        if self.state == "empty":
            return "[E] Till"
        if self.state == "tilled":
            return "[E] Plant"
        g = self.growth(now, mult)
        if g >= 1:
            return "[E] Harvest"
        tag = "" if self.watered else " [E] Water"
        return "Growing " + str(int(g * 100)) + "%" + tag

    def interact(self, player, seed, now):
        if self.state == "empty":
            if tool_power(player.inventory, "hoe") == 0:
                return False, "You need a hoe."
            self.state = "tilled"
            return True, None
        if self.state == "tilled":
            if seed is None:
                return False, "You have no seeds. (Go buy 1)"
            if seed not in CROPS:
                return False, "Uknown seed."
            is_winter = CROPS[seed].get("winter", False)
            if is_winter != self.winter:
                msg = (
                    "Use the winter beds in Padoru!"
                    if is_winter
                    else "Winter beds only take winter seeds!"
                )
                return False, msg
            is_special = CROPS[seed].get("special", False)
            if is_special != self.special:
                msg = (
                    "Use the lower alchemy beds!"
                    if is_special
                    else "Plant regular crops in the upper plots!"
                )
                return False, msg
            player.inventory[seed] -= 1
            self.seed = seed
            self.state = "planted"
            self.planted_at = now
            return True, "Planted " + CROPS[seed]["crop"] + "."
        mult = player.farm_mult()
        g = self.growth(now, mult)
        if g < 1:
            total = (CROPS[self.seed]["days"] * DAY_LEN) / max(1.0, mult)
            rem = max(0.0, total - (now - self.planted_at))
            if not self.watered and tool_power(player.inventory, "can") > 0:
                self.watered = True
                self.planted_at -= rem * 0.4
                self.fx_at = pygame.time.get_ticks()
                self.fx_col = (90, 175, 255)
                return (
                    True,
                    "Watered " + CROPS[self.seed]["crop"] + "! (-40% time) (yeh)",
                )
            if not self.fert and player.inventory.get("Compost", 0) > 0:
                player.inventory["Compost"] -= 1
                self.fert = True
                self.planted_at -= rem * 0.5
                self.fx_at = pygame.time.get_ticks()
                self.fx_col = (150, 210, 80)
                return (
                    True,
                    "Composted " + CROPS[self.seed]["crop"] + "! (-50% time) (YEH)",
                )
            mins = int(rem // 60) + 1
            tip = " (Craft Watering Can/Compost)" if not self.watered else ""
            return False, "Not ready. About " + str(mins) + " min left. (kalm)" + tip
        return True, self.harvest(player)

    def harvest(self, player):
        d = CROPS[self.seed]
        n = 1
        double = random.random() < player.dup_chance()
        if double:
            n = 2
        crop = d["crop"]
        player.gather(crop, n)
        qd = q_track(player, "harvest", crop, n)
        lvls = player.gain_farmxp(d["xp"])
        self.state = "tilled"
        self.seed = None
        self.watered = False
        self.fert = False
        msg = "+" + str(n) + " " + crop
        if double:
            msg += " (double! Lucky..)"
        if lvls > 0:
            msg += "  Farming LV " + str(player.farm_lvl) + "!"
        if qd:
            msg += " [Quest ready!]"
        return msg

    def draw(self, surface, camera, now, mult=1.0):
        x = int(self.pos.x) - int(camera.x)
        y = int(self.pos.y) - int(camera.y)
        r = pygame.Rect(x, y, self.size, self.size)
        if self.state == "empty":
            border = (
                (95, 165, 220)
                if self.winter
                else (95, 65, 115) if self.special else (50, 78, 50)
            )
            pygame.draw.rect(surface, border, r, 1)
            return
        soil_col = (72, 46, 26) if self.watered else (110, 75, 45)
        pygame.draw.rect(surface, soil_col, r)
        pygame.draw.rect(surface, (80, 55, 32), r, 1)
        if self.fert:
            for dx, dy in ((3, 4), (11, 5), (6, 12)):
                pygame.draw.rect(surface, (150, 195, 70), (x + dx, y + dy, 2, 2))
        if self.state == "planted":
            g = self.growth(now, mult)
            stage = 4 if g >= 1 else int(g * 4)
            h = 3 + stage * 2
            w = 2 + stage * 2
            col = CROPS[self.seed]["color"] if stage == 4 else (80, 170, 70)
            pygame.draw.rect(surface, col, (x + 8 - w // 2, y + 14 - h, w, h))
        dt_ms = pygame.time.get_ticks() - self.fx_at
        if 0 <= dt_ms < 450:
            dy = int(dt_ms / 45)
            for dx in (4, 8, 12):
                pygame.draw.rect(surface, self.fx_col, (x + dx, y + 6 - dy, 2, 2))


def make_farm_plots():
    regular = [
        Plot((6 + 2 * i) * TILE_SIZE, (5 + 2 * j) * TILE_SIZE, special=False)
        for j in range(4)
        for i in range(6)
    ]
    alchemy = [
        Plot((6 + 2 * i) * TILE_SIZE, (14 + 2 * j) * TILE_SIZE, special=True)
        for j in range(2)
        for i in range(6)
    ]
    return regular + alchemy
