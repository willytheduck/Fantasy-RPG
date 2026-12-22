import math
import random
import pygame
from settings import *
from items import ITEMS, ownd_of_kind, count_kind, use_item, ROCKET_PARTS
from audio import audio
from story import flags
from utils import shake


def wrap_txt(ft, txt, max_w):
    words = txt.split(" ")
    lines = []
    cur = ""
    for w in words:
        test = w if not cur else cur + " " + w
        if ft.size(test)[0] <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def draw_bar(surface, x, y, w, h, value, max_value, color):
    pygame.draw.rect(surface, (60, 20, 20), (x, y, w, h))
    fill = int(w * max(0, value) / max_value)
    if fill > 0:
        pygame.draw.rect(surface, color, (x, y, fill, h))
    pygame.draw.rect(surface, DIALOGUE_BORDER, (x, y, w, h), 1)


def approach(cur, target, step):
    if cur < target:
        return min(target, cur + step)
    return max(target, cur - step)


class Popup:
    def __init__(self, txt, x, y, color, life=0.9):
        self.txt = txt
        self.x = x
        self.y = float(y)
        self.color = color
        self.life = life

    def update(self, dt):
        self.life -= dt
        self.y -= 24 * dt

    def draw(self, surface, ft):
        if self.life < 0.2 and int(self.life * 20) % 2 == 0:
            return
        img = ft.render(self.txt, False, self.color)
        shadow = ft.render(self.txt, False, (0, 0, 0))
        x = int(self.x - img.get_width() // 2)
        y = int(self.y)
        surface.blit(shadow, (x + 1, y + 1))
        surface.blit(img, (x, y))


class Battle:
    def __init__(self, ft, player, enemy, enemy_sprite):
        self.ft = ft
        self.big = pygame.font.Font(None, 24)
        self.player = player
        self.hero = player.stats
        self.enemy = enemy
        self.sprite_size = 64 if enemy.boss else 48
        self.sprite = pygame.transform.scale(
            enemy_sprite, (self.sprite_size, self.sprite_size)
        )
        self.enemy_turns = 0
        self.charging = False
        self.options = ["Attack", "Item", "Run"]
        self.cursor = 0
        self.item_names = []
        self.item_cursor = 0
        self.item_top = 0
        self.phase = "intro"
        self.message = (
            enemy.intro if enemy.intro else "* " + enemy.name + " blocks the way!"
        )
        self.shake = 0.0
        self.popups = []
        self.enemy_hp_shown = float(enemy.hp)
        self.hero_hp_shown = float(self.hero.hp)
        self.result = None  # "win", "lose" or "flee" when the battle is over
        self.item_list = []
        self.atk_up = 0
        self.def_shred = 0

    def damage(self, attacker, defender):
        # returns
        atk = attacker.attack + (self.atk_up if attacker is self.hero else 0)
        dfn = defender.defense - (self.def_shred if defender is self.enemy else 0)
        base = max(1, atk - max(0, dfn))
        dmg = max(1, base + random.randint(-DMG_VARIANCE, DMG_VARIANCE))
        crit = random.random() < CRIT_CHANCE
        if crit:
            dmg = max(dmg + 1, int(dmg * CRIT_MULT))
        return dmg, crit

    def to_menu(self):
        self.message = "* What will you do?"
        self.phase = "menu"

    def handle_key(self, key):
        confirm = key in (pygame.K_e, pygame.K_RETURN)
        if self.phase == "menu":
            if key in (pygame.K_a, pygame.K_LEFT):
                self.cursor = (self.cursor - 1) % len(self.options)
                audio.play("select")
            elif key in (pygame.K_d, pygame.K_RIGHT):
                self.cursor = (self.cursor + 1) % len(self.options)
                audio.play("select")
            elif confirm:
                self.choose(self.options[self.cursor])
        elif self.phase == "items":
            if key in (pygame.K_w, pygame.K_UP):
                self.move_item(-1)
            elif key in (pygame.K_s, pygame.K_DOWN):
                self.move_item(1)
            elif confirm:
                self.use_picked()
            elif key in (pygame.K_q, pygame.K_ESCAPE):
                self.to_menu()
        elif confirm:
            self.advance()

    def choose(self, option):
        if option == "Attack":
            dmg, crit = self.damage(self.hero, self.enemy)
            self.enemy.take_dmg(dmg)
            self.shake = 0.3
            self.message = (
                "* You strike " + self.enemy.name + " for " + str(dmg) + " damage!"
            )
            if crit:
                self.message += " CRITICAL HIT!!!"
            color = (255, 215, 100) if crit else (255, 255, 255)
            self.popups.append(
                Popup("-" + str(dmg) + ("!" if crit else ""), W // 2, 40, color)
            )
            audio.play("crit" if crit else "hit")
            if crit:
                shake.start(3, 0.15)
            self.phase = "player_msg"
        elif option == "Item":
            usable = self.get_items()
            if not usable:
                self.message = "* You have no usable items."
                audio.play("deny")
                self.phase = "notice"  # turn no use
            else:
                self.item_list = usable
                self.item_cursor = 0
                self.item_top = 0
                audio.play("select")
                self.phase = "items"
        elif option == "Run":
            if self.enemy.boss:
                self.message = "* There's no escaping the " + self.enemy.name + "!"
                audio.play("deny")
                self.phase = "notice"  # turn no use
            else:
                self.message = "* You fled."
                self.phase = "flee_msg"

    def move_item(self, d):
        self.item_cursor = (self.item_cursor + d) % len(self.item_list)
        if self.item_cursor < self.item_top:
            self.item_top = self.item_cursor
        if self.item_cursor >= self.item_top + 3:
            self.item_top = self.item_cursor - 2
        audio.play("select")

    def use_picked(self):
        entry = self.item_list[self.item_cursor]
        if entry["kind"] == "food":
            used, msg, amount = use_item(self.player, entry["name"])
            self.message = "* " + msg
            if used:
                self.popups.append(Popup("+" + str(amount), 88, 196, (120, 230, 140)))
                audio.play("heal")
                self.phase = "player_msg"
            else:
                audio.play("deny")
                self.phase = "notice"
            return
        b = entry["brew"]
        pure_heal = (
            b["heal"] > 0 and b["atk"] == 0 and b["def_shred"] == 0 and b["tier"] < 3
        )
        if pure_heal and self.hero.hp >= self.hero.max_hp:
            self.message = "* You r at full HP. (dam)"
            audio.play("deny")
            self.phase = "notice"
            return
        b["count"] -= 1
        self.player.clean_potions()
        effs = []
        if b["heal"] > 0:
            got = min(b["heal"], self.hero.max_hp - self.hero.hp)
            self.hero.heal(got)
            if got > 0:
                effs.append("+" + str(got) + " HP")
                self.popups.append(Popup("+" + str(got), 88, 196, (120, 230, 140)))
        if b["atk"] > 0:
            self.atk_up += b["atk"]
            effs.append("+" + str(b["atk"]) + " ATK")
            self.popups.append(
                Popup("+" + str(b["atk"]) + " ATK", 132, 186, (255, 150, 70))
            )
        if b["def_shred"] > 0:
            self.def_shred += b["def_shred"]
            effs.append("-" + str(b["def_shred"]) + " Enemy DEF")
            self.popups.append(
                Popup("-" + str(b["def_shred"]) + " DEF", W // 2, 54, (240, 230, 90))
            )
        if b["tier"] == 3:
            surge = 4 + b["atk"] + b["def_shred"]
            self.enemy.take_dmg(surge)
            self.shake = 0.25
            effs.append(str(surge) + " Surge DMG!")
            self.popups.append(
                Popup("-" + str(surge) + "!", W // 2, 38, (255, 215, 100))
            )
            audio.play("crit")
        else:
            audio.play("heal")
        self.message = "* You drink " + b["name"] + "! (" + ", ".join(effs) + ")"
        self.phase = "player_msg"

    def draw_items(self, surface, box):
        rows = 3
        y = box.y + 6
        for j, entry in enumerate(self.item_list[self.item_top : self.item_top + rows]):
            sel = (self.item_top + j) == self.item_cursor
            color = DIALOGUE_NC if sel else TXT_COLOR
            if entry["kind"] == "food":
                name = entry["name"]
                left = (
                    ("> " if sel else "  ")
                    + name
                    + " (+"
                    + str(ITEMS[name].value)
                    + " HP)"
                )
                surface.blit(self.ft.render(left, False, color), (box.x + 6, y))
            else:
                b = entry["brew"]
                pygame.draw.circle(surface, b["color"], (box.x + 12, y + 5), 3)
                left = ("> " if sel else " ") + ("*" * b["tier"]) + " " + b["name"]
                surface.blit(self.ft.render(left, False, color), (box.x + 18, y))
            right = self.ft.render("x" + str(entry["cnt"]), False, color)
            surface.blit(right, (box.right - right.get_width() - 22, y))
            y += 12
        if self.item_top > 0:
            surface.blit(
                self.ft.render("^", False, DIALOGUE_NC), (box.right - 12, box.y + 6)
            )
        if self.item_top + rows < len(self.item_list):
            surface.blit(
                self.ft.render("v", False, DIALOGUE_NC), (box.right - 12, box.y + 30)
            )
        # item priview line
        cur = self.item_list[self.item_cursor]
        if cur["kind"] == "food":
            tip = ITEMS[cur["name"]].desc
        else:
            b = cur["brew"]
            parts = []
            if b["heal"] > 0:
                parts.append("HP+" + str(b["heal"]))
            if b["atk"] > 0:
                parts.append("ATK+" + str(b["atk"]))
            if b["def_shred"] > 0:
                parts.append("Enemy DEF-" + str(b["def_shred"]))
            if b["tier"] == 3:
                parts.append("Surge DMG!")
            tip = "  ".join(parts)
        surface.blit(
            self.ft.render(tip, False, DIALOGUE_NC), (box.x + 6, box.bottom - 14)
        )

    def advance(self):
        name = self.enemy.name
        if self.phase in ("intro", "notice"):
            self.to_menu()
        elif self.phase == "player_msg":
            if not self.enemy.is_alive():
                xp = self.enemy.xp_reward
                coins = self.enemy.coin_reward
                self.player.coins += coins
                gain = self.player.gain_xp(xp)
                self.message = (
                    "* "
                    + name
                    + " was defeated! You gain "
                    + str(xp)
                    + " XP and "
                    + str(coins)
                    + " coins."
                )
                if gain["levels"] > 0:
                    txt = "+" + str(gain["hp"]) + " HP, +" + str(gain["atk"]) + " ATK"
                    if gain["def"] > 0:
                        txt += ", +" + str(gain["def"]) + " DEF"
                    self.message += (
                        " LEVEL UP! You are now LV "
                        + str(self.player.lvl)
                        + "! ("
                        + txt
                        + ")"
                    )
                    audio.play("levelup")
                part_p = 1.0 if self.enemy.boss else ING_DROP
                if random.random() < part_p:
                    part = random.choice(ROCKET_PARTS)
                    self.player.gather(part, 1)
                    self.message += " Got " + part + "!"
                fuel_p = BOSS_FUEL if self.enemy.boss else ENEMY_FUEL
                if random.random() < fuel_p:
                    dbl = DBL_ROCKET if flags.get("rocket_built") else DBL_BASE
                    fn = 2 if random.random() < dbl else 1
                    self.player.gather("Rocket Fuel", fn)
                    self.message += (
                        " +" + str(fn) + " Rocket Fuel" + (" (2x!)" if fn == 2 else "!")
                    )
                if self.enemy.boss:
                    shake.start(6, 0.5)
                self.phase = "win_msg"
            else:
                self.enemy_turns += 1
                sp = self.enemy.special
                if sp and self.charging:
                    dmg, crit = self.damage(self.enemy, self.hero)
                    dmg = int(dmg * sp["mult"])
                    self.charging = False
                    self.hero.take_dmg(dmg)
                    self.message = (
                        "* "
                        + name
                        + " "
                        + sp["hit"]
                        + "! You take "
                        + str(dmg)
                        + " damage."
                    )
                    self.popups.append(
                        Popup("-" + str(dmg) + "!", 88, 196, (255, 90, 90))
                    )
                    audio.play("hurt")
                    shake.start(8, 0.4)
                elif sp and self.enemy_turns % sp["every"] == 0:
                    self.charging = True
                    self.message = sp["charge"]
                    audio.play("charge")
                else:
                    dmg, crit = self.damage(self.enemy, self.hero)
                    self.hero.take_dmg(dmg)
                    self.message = (
                        "* "
                        + name
                        + " "
                        + self.enemy.hit_txt
                        + "! You take "
                        + str(dmg)
                        + " damage."
                    )
                    if crit:
                        self.message += " Ouuu shiii, a critical hit!"
                    self.popups.append(
                        Popup(
                            "-" + str(dmg) + ("!" if crit else ""),
                            88,
                            196,
                            (255, 90, 90),
                        )
                    )
                    audio.play("hurt")
                    shake.start(5 if crit else 3, 0.2)
                self.phase = "enemy_msg"
        elif self.phase == "enemy_msg":
            if not self.hero.is_alive():
                self.message = "* You collapsed... The villagers carry you home."
                self.phase = "lose_msg"
            else:
                self.to_menu()
        elif self.phase == "win_msg":
            self.result = "win"
        elif self.phase == "lose_msg":
            self.result = "lose"
        elif self.phase == "flee_msg":
            self.result = "flee"

    def update(self, dt):
        if self.shake > 0:
            self.shake -= dt
        self.enemy_hp_shown = approach(self.enemy_hp_shown, self.enemy.hp, 30 * dt)
        self.hero_hp_shown = approach(self.hero_hp_shown, self.hero.hp, 30 * dt)
        for p in self.popups:
            p.update(dt)
        self.popups = [p for p in self.popups if p.life > 0]

    def draw(self, surface):
        surface.fill((12, 10, 24))
        pygame.draw.rect(surface, (24, 20, 44), (0, 120, W, H - 120))  # floor
        # enemy name + HP bar
        name = self.ft.render(self.enemy.name, False, DIALOGUE_NC)
        surface.blit(name, (W // 2 - name.get_width() // 2, 12))
        draw_bar(
            surface,
            W // 2 - 40,
            26,
            80,
            6,
            self.enemy_hp_shown,
            self.enemy.max_hp,
            (200, 60, 60),
        )
        tag = " [SCALED]" if getattr(self.enemy, "scaled", False) else ""
        st_txt = (
            "ATK " + str(self.enemy.attack) + "  DEF " + str(self.enemy.defense) + tag
        )
        st_col = (255, 190, 90) if tag else (170, 170, 190)
        st_img = self.ft.render(st_txt, False, st_col)
        surface.blit(st_img, (W // 2 - st_img.get_width() // 2, 34))
        # enemy
        if self.phase != "win_msg":
            ox = int(math.sin(self.shake * 60) * 3) if self.shake > 0 else 0
            size = self.sprite_size
            base_y = 98
            pygame.draw.ellipse(
                surface, (0, 0, 0), (W // 2 - size // 2, base_y - 8, size, 12)
            )
            surface.blit(self.sprite, (W // 2 - size // 2 + ox, base_y - size))
            if self.charging:
                pygame.draw.rect(
                    surface,
                    (255, 80, 60),
                    (W // 2 - size // 2 - 3, base_y - size - 3, size + 6, size + 6),
                    2,
                )
        # message box
        box = pygame.Rect(8, 134, W - 16, 60)
        bg = pygame.Surface(box.size, pygame.SRCALPHA)
        bg.fill(DIALOGUE_BG)
        surface.blit(bg, box.topleft)
        pygame.draw.rect(surface, DIALOGUE_BORDER, box, 1)
        y = box.y + 8
        if self.phase == "items":
            self.draw_items(surface, box)
        else:
            y = box.y + 8
            for line in wrap_txt(self.ft, self.message, box.width - 12)[:4]:
                surface.blit(self.ft.render(line, False, TXT_COLOR), (box.x + 6, y))
                y += 12
        if self.phase not in ("menu", "items"):
            hint = self.ft.render("[E]", False, DIALOGUE_NC)
            surface.blit(hint, (box.right - hint.get_width() - 6, box.bottom - 12))
        # hero panel
        panel = pygame.Rect(8, 200, 160, 62)
        pygame.draw.rect(surface, (10, 10, 25), panel)
        pygame.draw.rect(surface, DIALOGUE_BORDER, panel, 1)
        surface.blit(
            self.ft.render("Hero", False, DIALOGUE_NC), (panel.x + 8, panel.y + 8)
        )
        lv = (
            "LV "
            + str(self.player.lvl)
            + "  XP "
            + str(self.player.xp)
            + "/"
            + str(self.player.xp_to_next())
        )
        lv_img = self.ft.render(lv, False, TXT_COLOR)
        surface.blit(lv_img, (panel.right - lv_img.get_width() - 8, panel.y + 8))
        hp_txt = "HP " + str(self.hero.hp) + "/" + str(self.hero.max_hp)
        surface.blit(
            self.ft.render(hp_txt, False, TXT_COLOR), (panel.x + 8, panel.y + 22)
        )
        draw_bar(
            surface,
            panel.x + 8,
            panel.y + 40,
            144,
            8,
            self.hero_hp_shown,
            self.hero.max_hp,
            (80, 200, 120),
        )
        if self.atk_up > 0 or self.def_shred > 0:
            btxt = []
            if self.atk_up > 0:
                btxt.append("ATK+" + str(self.atk_up))
            if self.def_shred > 0:
                btxt.append("SHRED-" + str(self.def_shred))
            bimg = self.ft.render(" ".join(btxt), False, (255, 190, 90))
            surface.blit(bimg, (panel.x + 8, panel.y + 51))
        # action btns
        for i, opt in enumerate(self.options):
            r = pygame.Rect(180 + i * 98, 214, 90, 28)
            active = self.phase == "menu"
            selected = active and i == self.cursor
            if selected:
                border = DIALOGUE_NC
            elif active:
                border = DIALOGUE_BORDER
            else:
                border = (90, 90, 110)
            txt = opt
            if opt == "Item":
                count = count_kind(self.player.inventory, "heal") + sum(
                    p["count"] for p in self.player.potions if p["count"] > 0
                )
                txt += " (" + str(count) + ")"
            pygame.draw.rect(surface, (10, 10, 25), r)
            pygame.draw.rect(surface, border, r, 2 if selected else 1)
            label = self.ft.render(("> " if selected else "") + txt, False, border)
            surface.blit(label, label.get_rect(center=r.center))
        if self.phase == "menu":
            hint = self.ft.render("A/D move    E confirm", False, (140, 140, 160))
            surface.blit(hint, (180, 248))
        elif self.phase == "items":
            hint = self.ft.render("W/S pick  E use  Q back", False, (140, 140, 160))
            surface.blit(hint, (180, 248))
        # popups
        for p in self.popups:
            p.draw(surface, self.big)

    def get_items(self):
        out = [
            {"kind": "food", "name": n, "cnt": self.player.inventory[n]}
            for n in ownd_of_kind(self.player.inventory, "heal")
        ]
        for b in self.player.potions:
            if b["count"] > 0:
                out.append(
                    {"kind": "brew", "brew": b, "name": b["name"], "cnt": b["count"]}
                )
        return out
