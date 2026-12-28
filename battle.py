import math
import random
import pygame
from settings import *
from items import ITEMS, ownd_of_kind, count_kind, use_item, ROCKET_PARTS
from audio import audio
from story import flags
from utils import shake, load_image
from padoru import (
    cfg as p_cfg,
    skil as p_skil,
    boss as p_boss,
    gift as p_gift,
    fx as p_fx,
)
from quests import track as q_track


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
        self.options = ["Attack", "Skill", "Item", "Run"]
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
        self.od = 0
        self.combo = 0
        self.chill = 0
        self.earworm = 0
        self.skil_cursor = 0
        self.hit_q = []
        self.hit_t = 0.0
        self.hit_lbl = ""
        self.hit_ttl = 0
        self.hit_cnt = 0
        self.round_nt = ""
        self.spin_ang = 0.0
        self.phase_num = 1
        self.sprite_p2 = None
        self.hit_flash = 0.0
        self.snow = p_fx.SnowFX(26) if p_boss.is_winter(enemy) else None
        if p_boss.is_padoru(enemy):
            self.sprite_p2 = load_image(
                "Nero_Padoru_P2.png", (self.sprite_size, self.sprite_size)
            )

    def damage(self, attacker, defender):
        # returns
        atk = attacker.attack + (self.atk_up if attacker is self.hero else 0)
        if attacker is self.hero:
            atk += min(4, self.combo // 3)
            if self.chill > 0:
                atk = max(1, atk - 2)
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
        elif self.phase == "skills":
            if key in (pygame.K_w, pygame.K_UP):
                self.skil_cursor = (self.skil_cursor - 1) % len(p_skil.SKIL)
                audio.play("select")
            elif key in (pygame.K_s, pygame.K_DOWN):
                self.skil_cursor = (self.skil_cursor + 1) % len(p_skil.SKIL)
                audio.play("select")
            elif confirm:
                self.use_skill()
            elif key in (pygame.K_q, pygame.K_ESCAPE):
                self.to_menu()
        elif self.phase == "hitting":
            return
        elif confirm:
            self.advance()

    def choose(self, option):
        if option == "Attack":
            dmg, crit = self.damage(self.hero, self.enemy)
            self.enemy.take_dmg(dmg)
            self.shake = 0.3
            self.hit_flash = 0.08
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
            self.combo += 1
            got_od = p_skil.add_od(self, p_cfg.OD_ATK_GAIN + (4 if crit else 0))
            if got_od > 0:
                self.message += " (+" + str(got_od) + " OD)"
            self.phase = "player_msg"
        elif option == "Skill":
            self.skil_cursor = 0
            audio.play("select")
            self.phase = "skills"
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
            name = entry["name"]
            eff = p_skil.meal_eff(name)
            full_hp = self.hero.hp >= self.hero.max_hp
            can_buff = bool(
                eff
                and (
                    (eff.get("clears") == "chill" and self.chill > 0)
                    or (eff.get("clears") == "earworm" and self.earworm > 0)
                    or (eff.get("od", 0) > 0 and self.od < p_cfg.OD_MAX)
                    or eff.get("atk_up", 0) > 0
                    or (eff.get("clear_all") and (self.chill > 0 or self.earworm > 0))
                )
            )
            if full_hp and can_buff:
                self.player.inventory[name] -= 1
                notes = p_skil.apply_buf(self, name)
                self.message = "* You enjoy " + name + "! (" + ", ".join(notes) + ")"
                audio.play("buff")
                self.phase = "player_msg"
                return
            used, msg, amount = use_item(self.player, name)
            self.message = "* " + msg
            if used:
                self.popups.append(Popup("+" + str(amount), 88, 196, (120, 230, 140)))
                notes = p_skil.apply_buf(self, name)
                if notes:
                    self.message += " (" + ", ".join(notes) + ")"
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
        got_od = p_skil.add_od(self, 8 * b["tier"])
        if got_od > 0:
            effs.append("+" + str(got_od) + " OD")
        if b["tier"] >= 3 and (self.chill > 0 or self.earworm > 0):
            if self.chill > 0:
                self.chill = 0
                effs.append("Chill cured!")
            elif self.earworm > 0:
                self.earworm = 0
                effs.append("Earworm cured!")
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
                g_note = p_gift.roll_drop(self.enemy, self.player)
                qd = q_track(self.player, "kill", name, 1)
                if qd:
                    self.message += " Quest ready: " + qd + "!"
                p_boss.record_stats(self)
                kills = self.player.journal.setdefault("kills", {})
                kills[name] = kills.get(name, 0) + 1
                if g_note:
                    self.message += g_note
                if self.enemy.boss:
                    shake.start(6, 0.5)
                self.phase = "win_msg"
            else:
                self.enemy_turns += 1
                sp = self.enemy.special
                p2_msg = p_boss.check_phase(self)
                if p2_msg:
                    self.message = p2_msg
                    self.popups.append(Popup("PHASE 2!", W // 2, 42, (255, 120, 160)))
                elif sp and self.charging:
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
                    bm = p_boss.boss_move(self)
                    if bm:
                        self.message = bm
                        lbl = "EARWORM!" if "Earworm" in bm else "CHILL!"
                        col = (210, 130, 255) if lbl == "EARWORM!" else (130, 220, 255)
                        self.popups.append(Popup(lbl, 88, 196, col))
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
                            self.message += " Ouuu shiii, a crit!"
                        note = p_boss.mob_debuff(self)
                        if note:
                            self.message += " " + note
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
                notes = p_skil.tick_round(self)
                self.to_menu()
                if notes:
                    self.message = "* " + " ".join(notes)
        elif self.phase == "win_msg":
            self.result = "win"
        elif self.phase == "lose_msg":
            self.result = "lose"
        elif self.phase == "flee_msg":
            self.result = "flee"

    def update(self, dt):
        if self.snow:
            self.snow.update(dt, "padoru")
        if self.shake > 0:
            self.shake -= dt
        self.enemy_hp_shown = approach(self.enemy_hp_shown, self.enemy.hp, 30 * dt)
        self.hero_hp_shown = approach(self.hero_hp_shown, self.hero.hp, 30 * dt)
        spd = p_boss.spin_sped(self)
        if spd > 0:
            self.spin_ang = (self.spin_ang + spd * dt) % 360.0
        self.popups = [p for p in self.popups if p.life > 0]
        if self.phase == "hitting":
            self.hit_t -= dt
            if self.hit_t <= 0 and self.hit_q:
                self._fire_next_hit()
        for p in self.popups:
            p.update(dt)
        if self.hit_flash > 0:
            self.hit_flash = max(0.0, self.hit_flash - dt)

    def draw(self, surface):
        if p_boss.is_winter(self.enemy):
            surface.fill((18, 28, 48))
            pygame.draw.rect(surface, (46, 64, 96), (0, 120, W, H - 120))
        else:
            surface.fill((12, 10, 24))
            pygame.draw.rect(surface, (24, 20, 44), (0, 120, W, H - 120))
        if self.snow:
            self.snow.draw(surface, "padoru")
        # enemy
        name = self.ft.render(self.enemy.name, False, DIALOGUE_NC)
        surface.blit(name, (W // 2 - name.get_width() // 2, 12))
        hp_col = (240,75,145) if self.phase_num >= 2 else (200, 60,60)
        draw_bar(
            surface,
            W // 2 - 40,
            26,
            80,
            6,
            self.enemy_hp_shown,
            self.enemy.max_hp,
            hp_col,
        )
        tag = " [SCALED]" if getattr(self.enemy, "scaled", False) else ""
        st_txt = (
            "ATK " + str(self.enemy.attack) + "  DEF " + str(self.enemy.defense) + tag
        )
        st_col = (255, 190, 90) if tag else (170, 170, 190)
        st_img = self.ft.render(st_txt, False, st_col)
        surface.blit(st_img, (W // 2 - st_img.get_width() // 2, 34))
        # enemy sprite
        if self.phase != "win_msg":
            ox = int(math.sin(self.shake * 60) * 3) if self.shake > 0 else 0
            size = self.sprite_size
            base_y = 98
            pygame.draw.ellipse(
                surface, (0, 0, 0), (W // 2 - size // 2, base_y - 8, size, 12)
            )
            if p_boss.is_padoru(self.enemy):
                cy = base_y - size // 2
                spr = (
                    self.sprite_p2
                    if (self.phase_num >= 2 and self.sprite_p2)
                    else self.sprite
                )
                if self.hit_flash > 0:
                    spr = spr.copy()
                    spr.fill((180,180,180,0), special_flags=pygame.BLEND_RGB_ADD)
                if self.phase_num >= 2 or self.charging:
                    ghost = pygame.transform.rotate(spr, self.spin_ang - 20)
                    ghost.set_alpha(75)
                    surface.blit(ghost, ghost.get_rect(center=(W // 2 + ox, cy)))
                if self.phase_num >= 2:
                    pygame.draw.circle(
                        surface, (255, 110, 140), (W // 2 + ox, cy), size // 2 + 6, 2
                    )
                rot = pygame.transform.rotate(spr, self.spin_ang)
                surface.blit(rot, rot.get_rect(center=(W // 2 + ox, cy)))
            else:
                spr = self.sprite
                if self.hit_flash > 0:
                    spr = spr.copy()
                    spr.fill((180,180,180,0), special_flags=pygame.BLEND_RGB_ADD)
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
        pygame.draw.rect(surface, DIALOGUE_NC if self.phase == "win_msg" else DIALOGUE_BORDER, box, 2 if self.phase == "win_msg" else 1,)
        y = box.y + 8
        if self.phase == "items":
            self.draw_items(surface, box)
        elif self.phase == "skills":
            self.draw_skills(surface, box)
        else:
            y = box.y + 8
            for line in wrap_txt(self.ft, self.message, box.width - 12)[:4]:
                surface.blit(self.ft.render(line, False, TXT_COLOR), (box.x + 6, y))
                y += 12
        if self.phase not in ("menu", "items", "skills", "hitting"):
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
        # if self.atk_up > 0 or self.def_shred > 0:
        btxt = []
        if self.atk_up > 0:
            btxt.append("ATK+" + str(self.atk_up))
        if self.def_shred > 0:
            btxt.append("SH-" + str(self.def_shred))
        if self.chill > 0:
            btxt.append("CHL: " + str(self.chill))
        if self.earworm > 0:
            btxt.append("EAR: " + str(self.earworm))
        if btxt:
            bcol = (
                (140, 220, 255)
                if (self.chill > 0 or self.earworm > 0)
                else (255, 190, 90)
            )
            bimg = self.ft.render(" ".join(btxt), False, bcol)
            surface.blit(bimg, (panel.x + 8, panel.y + 51))
        # od meter
        od_r = pygame.Rect(176, 199, 292, 11)
        if self.od >= p_cfg.OD_MAX:
            od_col = (255, 215, 90) if (pygame.time.get_ticks()//160) % 2 == 0 else (255,215,90)
        else:
            od_col = (95,215,255)
        draw_bar(surface, od_r.x, od_r.y, od_r.w, od_r.h, self.od, p_cfg.OD_MAX, od_col)
        otxt = "OD " + str(self.od) + "/" + str(p_cfg.OD_MAX)
        if self.combo > 0:
            otxt += "   x" + str(self.combo)
        oimg = self.ft.render(otxt, False, TXT_COLOR)
        surface.blit(oimg, (od_r.x + 4, od_r.y))
        # action btns
        for i, opt in enumerate(self.options):
            r = pygame.Rect(176 + i * 74, 214, 70, 28)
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
        elif self.phase in ("items", "skills"):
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

    def use_skill(self):
        sk = p_skil.SKIL[self.skil_cursor]
        if self.od < sk["cost"]:
            self.message = (
                "* Need " + str(sk["cost"]) + " OD! (Have " + str(self.od) + ")"
            )
            audio.play("deny")
            self.phase = "notice"
            return
        self.od -= sk["cost"]
        self.combo += 1
        hits = sk["hits"]
        if self.chill > 0:
            hits = max(1, hits - 1)
        if sk.get("shred", 0) > 0:
            self.def_shred += sk["shred"]
            self.popups.append(
                Popup("-" + str(sk["shred"]) + " DEF", W // 2, 56, (240, 230, 90))
            )
        if sk.get("clear_all"):
            self.chill = 0
            self.earworm = 0
            audio.play("overdrive")
            shake.start(6, 0.3)
        else:
            audio.play("buff")
        self.hit_q = [{"mult": sk["mult"]} for _ in range(hits)]
        self.hit_t = 0.0
        self.hit_lbl = sk["name"]
        self.hit_ttl = 0
        self.hit_cnt = 0
        self.message = "* " + sk["name"] + "!!"
        self.phase = "hitting"

    def _fire_next_hit(self):
        step = self.hit_q.pop(0)
        raw, crit = self.damage(self.hero, self.enemy)
        dmg = max(1, int(raw * step["mult"]))
        self.enemy.take_dmg(dmg)
        self.hit_flash = 0.08
        self.hit_ttl += dmg
        self.hit_cnt += 1
        self.shake = 0.18
        ox = random.randint(-18, 18)
        oy = random.randint(-8, 6)
        col = (255, 215, 100) if crit else (255, 255, 255)
        self.popups.append(
            Popup("-" + str(dmg) + ("!" if crit else ""), W // 2 + ox, 40 + oy, col)
        )
        sfx = (
            "crit"
            if crit
            else (
                "combo3"
                if self.hit_cnt >= 4
                else ("combo2" if self.hit_cnt >= 2 else "combo1")
            )
        )
        audio.play(sfx)
        shake.start(3 if crit else 1, 0.08)
        self.hit_t = 0.13
        if not self.enemy.is_alive() or not self.hit_q:
            self.hit_q.clear()
            self.message = (
                "* "
                + self.hit_lbl
                + " struck "
                + str(self.hit_cnt)
                + "x for "
                + str(self.hit_ttl)
                + " total DMG!"
            )
            self.phase = "player_msg"

    def draw_skills(self, surface, box):
        y = box.y + 6
        for i, sk in enumerate(p_skil.SKIL):
            sel = i == self.skil_cursor
            can = self.od >= sk["cost"]
            col = DIALOGUE_NC if sel else (TXT_COLOR if can else (130, 130, 150))
            left = ("> " if sel else " ") + sk["name"]
            right = str(sk["cost"]) + " OD"
            surface.blit(self.ft.render(left, False, col), (box.x + 6, y))
            r_img = self.ft.render(right, False, col)
            surface.blit(r_img, (box.right - r_img.get_width() - 8, y))
            y += 12
        cur = p_skil.SKIL[self.skil_cursor]
        surface.blit(
            self.ft.render(cur["desc"], False, DIALOGUE_NC),
            (box.x + 6, box.bottom - 14),
        )
