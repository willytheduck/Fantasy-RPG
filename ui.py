import pygame
from settings import *
from items import ITEMS, use_item
from audio import audio
from recipes import RECIPES, RECIPE_LOCK, craft, can_craft
from story import flags


class DialogueBox:
    def __init__(self, ft):
        self.ft = ft
        self.active = False
        self.name = ""
        self.lines = []
        self.index = 0
        self.chars = 0.0

    def start(self, name, lines):
        self.name = name
        self.lines = lines
        self.index = 0
        self.chars = 0.0
        self.active = True

    def current(self):
        return self.lines[self.index]

    def done_type(self):
        return int(self.chars) >= len(self.current())

    def advance(self):
        # 1st press finish line, 2nd press go next
        if not self.done_type():
            self.chars = len(self.current())
        else:
            self.index += 1
            self.chars = 0.0
            if self.index >= len(self.lines):
                self.active = False

    def update(self, dt):
        if self.active and not self.done_type():
            before = int(self.chars)
            self.chars += TXT_SPEED * dt
            after = int(self.chars)
            if after > before and after % 3 == 0:
                audio.play("blip")

    def wrap(self, txt, max_w):
        words = txt.split(" ")
        lines = []
        cur = ""
        for w in words:
            test = w if not cur else cur + " " + w
            if self.ft.size(test)[0] <= max_w:
                cur = test
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        return lines

    def draw(self, surface):
        if not self.active:
            return
        box = pygame.Rect(8, H - 62, W - 16, 54)
        bg = pygame.Surface(box.size, pygame.SRCALPHA)
        bg.fill(DIALOGUE_BG)
        surface.blit(bg, box.topleft)
        pygame.draw.rect(surface, DIALOGUE_BORDER, box, 1)
        name = self.ft.render(self.name, False, DIALOGUE_NC)
        surface.blit(name, (box.x + 6, box.y + 4))

        # wrap full line then reveal letter by letter
        wrapd = self.wrap(self.current(), box.width - 12)
        remainin = int(self.chars)
        y = box.y + 18
        for line in wrapd:
            if remainin <= 0:
                break
            part = line[:remainin]
            surface.blit(self.ft.render(part, False, TXT_COLOR), (box.x + 6, y))
            remainin -= len(line) + 1
            y += 11
        if self.done_type():
            hint = self.ft.render("[E]", False, DIALOGUE_NC)
            surface.blit(hint, (box.right - hint.get_width() - 6, box.bottom - 12))


class ShopMenu:
    def __init__(
        self, ft, stock, title="Smoldering Spoon", sell_kinds=("crop", "material")
    ):
        self.ft = ft
        self.stock = stock
        self.title = title
        self.sell_kinds = sell_kinds
        self.mode = "buy"
        self.cursor = 0
        self.message = ""

    def reset(self):
        self.mode = "buy"
        self.cursor = 0
        self.message = ""

    def sell_names(self, player):
        return [
            n
            for n, it in ITEMS.items()
            if it.kind in self.sell_kinds
            and it.price > 0
            and player.inventory.get(n, 0) > 0
        ][:8]

    def count(self, player):
        return len(self.stock) if self.mode == "buy" else len(self.sell_names(player))

    def switch_mode(self):
        self.mode = "sell" if self.mode == "buy" else "buy"
        self.cursor = 0
        self.message = ""
        audio.play("select")

    def move(self, d, player):
        n = self.count(player)
        if n:
            self.cursor = (self.cursor + d) % n
            audio.play("select")
        self.message = ""

    def act(self, player):
        if self.mode == "buy":
            name, price, _ = self.stock[self.cursor]
            if player.coins >= price:
                player.coins -= price
                player.inventory[name] = player.inventory.get(name, 0) + 1
                self.message = "Bought " + name + "!"
                audio.play("confirm")
            else:
                self.message = "Not enough coins... (broke boi)"
                audio.play("deny")
        else:
            names = self.sell_names(player)
            if not names:
                self.message = "Nothing to sell."
                audio.play("deny")
                return
            self.cursor = min(self.cursor, len(names) - 1)
            name = names[self.cursor]
            price = ITEMS[name].price
            player.coins += price
            player.inventory[name] -= 1
            self.message = "Sold " + name + " (+" + str(price) + "c)"

    def draw(self, surface, player):
        if self.mode == "buy":
            rows = list(self.stock)
        else:
            rows = [(n, ITEMS[n].price, ITEMS[n].desc) for n in self.sell_names(player)]
        self.cursor = min(self.cursor, max(0, len(rows) - 1))
        h = 82 + 14 * max(1, len(rows))
        box = pygame.Rect(W // 2 - 130, 30, 260, h)
        bg = pygame.Surface(box.size, pygame.SRCALPHA)
        bg.fill(DIALOGUE_BG)
        surface.blit(bg, box.topleft)
        pygame.draw.rect(surface, DIALOGUE_BORDER, box, 1)
        title = self.ft.render(self.title, False, DIALOGUE_NC)
        surface.blit(title, (box.x + 8, box.y + 6))
        coins = self.ft.render("Coins: " + str(player.coins), False, TXT_COLOR)
        surface.blit(coins, (box.right - coins.get_width() - 8, box.y + 6))
        tx = box.x + 8
        for label, m in (("Buy", "buy"), ("Sell", "sell")):
            color = DIALOGUE_NC if self.mode == m else (140, 140, 160)
            img = self.ft.render(label, False, color)
            surface.blit(img, (tx, box.y + 20))
            tx += img.get_width() + 14
        y = box.y + 36
        if not rows:
            surface.blit(
                self.ft.render("Nothing to sell.", False, TXT_COLOR), (box.x + 8, y)
            )
        for i, (name, price, desc) in enumerate(rows):
            color = DIALOGUE_NC if i == self.cursor else TXT_COLOR
            prefix = "> " if i == self.cursor else "  "
            owned = player.inventory.get(name, 0)
            surface.blit(self.ft.render(prefix + name, False, color), (box.x + 8, y))
            right = self.ft.render(
                str(price) + "c  (x" + str(owned) + ")", False, color
            )
            surface.blit(right, (box.right - right.get_width() - 8, y))
            y += 14
        if rows:
            surface.blit(
                self.ft.render(rows[self.cursor][2], False, TXT_COLOR),
                (box.x + 8, box.bottom - 38),
            )
        if self.message:
            surface.blit(
                self.ft.render(self.message, False, DIALOGUE_NC),
                (box.x + 8, box.bottom - 26),
            )
        hint = self.ft.render(
            "W/S move   A/D buy-sell   E ok   Q leave", False, DIALOGUE_BORDER
        )
        surface.blit(hint, (box.x + 8, box.bottom - 14))


TABS = [
    ("All", None),
    ("Food", ("heal",)),
    ("Brews", "potions"),
    ("Gear", ("weapon", "armor")),
    ("Mats", ("material", "ingredient", "crop", "seed")),
    ("Tools", ("tool",)),
]
VISIBLE = 7


class InventoryMenu:
    def __init__(self, ft):
        self.ft = ft
        self.cursor = 0
        self.top = 0
        self.tab = 0
        self.message = ""

    def reset(self):
        self.cursor = 0
        self.top = 0
        self.tab = 0
        self.message = ""

    def switch_tab(self, d):
        self.tab = (self.tab + d) % len(TABS)
        self.cursor = 0
        self.top = 0
        self.message = ""
        audio.play("select")

    def move(self, d, player):
        names = self.names(player)
        if names:
            self.cursor = (self.cursor + d) % len(names)
            audio.play("select")
        self.message = ""

    def use(self, player, scan_fn=None):
        if TABS[self.tab][1] == "potions":
            bs = self.brews(player)
            if not bs:
                return
            self.cursor = min(self.cursor, len(bs) - 1)
            b = bs[self.cursor]
            if b["heal"] <= 0:
                self.message = (
                    "Combat/Order brew! Use it in battler or sell to get moneh!"
                )
                audio.play("deny")
                return
            s = player.stats
            if s.hp >= s.max_hp:
                self.message = "You're at full HP. (wow)"
                audio.play("deny")
                return
            got = min(b["heal"], s.max_hp - s.hp)
            s.heal(got)
            b["count"] -= 1
            player.clean_potions()
            self.message = "Drank " + b["name"] + "! +" + str(got) + " HP"
            audio.play("heal")
            return
        names = self.names(player)
        if not names:
            return
        self.cursor = min(self.cursor, len(names) - 1)
        used, msg, amount = use_item(player, names[self.cursor])
        if msg == "SCAN_OIL":
            self.message = scan_fn() if scan_fn else "Nothing detected."
            audio.play("confirm")
            return
        self.message = msg
        if used:
            audio.play("heal" if amount > 0 else "confirm")
        else:
            audio.play("deny")
        names = self.names(player)
        self.cursor = min(self.cursor, max(0, len(names) - 1))

    def draw(self, surface, player):
        is_brew = TABS[self.tab][1] == "potions"
        bs = self.brews(player) if is_brew else []
        names = [b["name"] for b in bs] if is_brew else self.names(player)
        self.cursor = min(self.cursor, max(0, len(names) - 1))
        if self.cursor < self.top:
            self.top = self.cursor
        if self.cursor >= self.top + VISIBLE:
            self.top = self.cursor - VISIBLE + 1
        box = pygame.Rect(W // 2 - 150, 24, 300, 210)
        bg = pygame.Surface(box.size, pygame.SRCALPHA)
        bg.fill(DIALOGUE_BG)
        surface.blit(bg, box.topleft)
        pygame.draw.rect(surface, DIALOGUE_BORDER, box, 1)

        surface.blit(
            self.ft.render("Inventory", False, DIALOGUE_NC), (box.x + 8, box.y + 6)
        )
        coins = self.ft.render("Coins: " + str(player.coins), False, TXT_COLOR)
        surface.blit(coins, (box.right - coins.get_width() - 8, box.y + 6))

        s = player.stats
        info = (
            "LV "
            + str(player.lvl)
            + "   HP "
            + str(s.hp)
            + "/"
            + str(s.max_hp)
            + "   ATK "
            + str(s.attack)
            + "   DEF "
            + str(s.defense)
        )
        surface.blit(self.ft.render(info, False, TXT_COLOR), (box.x + 8, box.y + 22))

        tx = box.x + 8
        for i, (label, _) in enumerate(TABS):
            color = DIALOGUE_NC if i == self.tab else (140, 140, 160)
            img = self.ft.render(label, False, color)
            surface.blit(img, (tx, box.y + 36))
            tx += img.get_width() + 14
        y = box.y + 54
        if not names:
            surface.blit(
                self.ft.render("Nothing here.", False, TXT_COLOR), (box.x + 8, y)
            )
        shown = names[self.top : self.top + VISIBLE]
        for j, name in enumerate(shown):
            idx = self.top + j
            sel = idx == self.cursor
            color = DIALOGUE_NC if sel else TXT_COLOR
            prefix = "> " if sel else "  "
            if is_brew:
                b = bs[idx]
                pygame.draw.circle(surface, b["color"], (box.x + 12, y + 5), 3)
                surface.blit(
                    self.ft.render(prefix + name, False, color), (box.x + 16, y)
                )
                cnt = self.ft.render("x" + str(b["count"]), False, color)
            else:
                tag = (
                    "   [equipped]"
                    if player.equipment.get(ITEMS[name].kind) == name
                    else ""
                )
                surface.blit(
                    self.ft.render(prefix + name + tag, False, color), (box.x + 8, y)
                )
                cnt = self.ft.render("x" + str(player.inventory[name]), False, color)
            surface.blit(cnt, (box.right - cnt.get_width() - 8, y))
            y += 14
        # scroll hint
        if self.top > 0:
            surface.blit(
                self.ft.render("^", False, DIALOGUE_NC), (box.right - 14, box.y + 54)
            )
        if self.top + VISIBLE < len(names):
            surface.blit(
                self.ft.render("v", False, DIALOGUE_NC),
                (box.right - 14, box.y + 54 + 14 * (VISIBLE - 1)),
            )
        if names:
            if is_brew:
                b = bs[self.cursor]
                desc = (
                    "HP+"
                    + str(b["heal"])
                    + "  ATK+"
                    + str(b["atk"])
                    + "  DEF-"
                    + str(b["def_shred"])
                    + "  ("
                    + ("*" * b["tier"])
                    + ")"
                )
            else:
                desc = ITEMS[names[self.cursor]].desc
            surface.blit(
                self.ft.render(desc, False, TXT_COLOR), (box.x + 8, box.bottom - 52)
            )
        if self.message:
            surface.blit(
                self.ft.render(self.message, False, DIALOGUE_NC),
                (box.x + 8, box.bottom - 38),
            )
        hint = self.ft.render(
            "W/S move  A/D tab  E use  I/Q close", False, DIALOGUE_BORDER
        )
        surface.blit(hint, (box.x + 8, box.bottom - 14))

    def brews(self, player):
        return [p for p in player.potions if p["count"] > 0]

    def names(self, player):
        kinds = TABS[self.tab][1]
        if kinds == "potions":
            return [p["name"] for p in self.brews(player)]
        return [
            n
            for n, it in ITEMS.items()
            if player.inventory.get(n, 0) > 0 and (kinds is None or it.kind in kinds)
        ]


class CraftMenu:
    def __init__(self, ft):
        self.ft = ft
        self.station = ""
        self.recipes = []
        self.cursor = 0
        self.message = ""

    def open(self, station):
        self.station = station
        self.recipes = [
            r
            for r in RECIPES.get(station, [])
            if RECIPE_LOCK.get(r[0]) is None or flags[RECIPE_LOCK[r[0]]]
        ]
        self.cursor = 0
        self.message = ""

    def move(self, d):
        if not self.recipes:
            return
        self.cursor = (self.cursor + d) % len(self.recipes)
        self.message = ""
        audio.play("select")

    def make(self, player):
        if not self.recipes:
            return
        result, needs = self.recipes[self.cursor]
        ok, msg = craft(player, result, needs)
        self.message = msg
        audio.play("confirm" if ok else "deny")

    def draw(self, surface, player):
        h = 96 + 14 * max(1, len(self.recipes))
        box = pygame.Rect(W // 2 - 150, 24, 300, h)
        bg = pygame.Surface(box.size, pygame.SRCALPHA)
        bg.fill(DIALOGUE_BG)
        surface.blit(bg, box.topleft)
        pygame.draw.rect(surface, DIALOGUE_BORDER, box, 1)
        surface.blit(
            self.ft.render(self.station, False, DIALOGUE_NC), (box.x + 8, box.y + 6)
        )
        y = box.y + 26
        for i, (result, needs) in enumerate(self.recipes):
            sel = i == self.cursor
            if sel:
                color = DIALOGUE_NC
            elif can_craft(player.inventory, needs):
                color = TXT_COLOR
            else:
                color = (150, 150, 160)
            prefix = "> " if sel else " "
            surface.blit(self.ft.render(prefix + result, False, color), (box.x + 8, y))
            owned = self.ft.render(
                "(x" + str(player.inventory.get(result, 0)) + ")", False, color
            )
            surface.blit(owned, (box.right - owned.get_width() - 8, y))
            y += 14
        if self.recipes:
            result, needs = self.recipes[self.cursor]
            surface.blit(
                self.ft.render(ITEMS[result].desc, False, TXT_COLOR),
                (box.x + 8, box.bottom - 64),
            )
            parts = [
                n + " " + str(player.inventory.get(n, 0)) + "/" + str(c)
                for n, c in needs.items()
            ]
            surface.blit(
                self.ft.render("Needs: " + ", ".join(parts[:2]), False, TXT_COLOR),
                (box.x + 8, box.bottom - 52),
            )
            if len(parts) > 2:
                surface.blit(
                    self.ft.render("       " + ", ".join(parts[2:]), False, TXT_COLOR),
                    (box.x + 8, box.bottom - 40),
                )
        if self.message:
            surface.blit(
                self.ft.render(self.message, False, DIALOGUE_NC),
                (box.x + 8, box.bottom - 28),
            )
        hint = self.ft.render("W/S move    E craft    Q leave", False, DIALOGUE_BORDER)
        surface.blit(hint, (box.x + 8, box.bottom - 14))


DESTINATION = [
    ("moon", "Moon", FUEL_MIN, "Low-gravity craters. 50% fuel-rich ore!"),
    ("mars", "Mars", FUEL_MARS, "Red frontier! Top=tier space ore & enemies."),
    (
        "endless",
        "Endless Space",
        FUEL_MIN,
        "Fly forever! Pass 100 dist to Rebirth at anytime :D.",
    ),
    (
        "hole",
        "Black Hole",
        FUEL_HOLE,
        "Point of no return! restarts with rebirth perks.",
    ),
]


class LaunchMenu:
    def __init__(self, ft):
        self.ft = ft
        self.cursor = 0
        self.msg = ""

    def reset(self):
        self.cursor = 0
        self.msg = ""

    def move(self, d):
        self.cursor = (self.cursor + d) % len(DESTINATION)
        self.msg = ""
        audio.play("select")

    def launch(self, player):
        key, name, cost, _ = DESTINATION[self.cursor]
        fuel = player.inventory.get("Rocket Fuel", 0)
        if fuel < cost:
            self.msg = "Need " + str(cost) + " Rocket Fuel! (Have " + str(fuel) + ")"
            audio.play("deny")
            return None
        player.inventory["Rocket Fuel"] -= cost
        audio.play("confirm")
        return key

    def draw(self, surface, player):
        fuel = player.inventory.get("Rocket Fuel", 0)
        box = pygame.Rect(W // 2 - 155, 28, 310, 192)
        bg = pygame.Surface(box.size, pygame.SRCALPHA)
        bg.fill(DIALOGUE_BG)
        surface.blit(bg, box.topleft)
        pygame.draw.rect(surface, DIALOGUE_BORDER, box, 1)
        surface.blit(
            self.ft.render("Spaceship Launchpad", False, DIALOGUE_NC),
            (box.x + 8, box.y + 6),
        )
        best = "    Best:" + str(player.space_best) + "m" if player.space_best else ""
        reb = "    Rebirth:" + str(player.reb) if player.reb else ""
        ftxt = "Fuel: " + str(fuel) + reb + best
        f_img = self.ft.render(ftxt, False, TXT_COLOR)
        surface.blit(f_img, (box.right - f_img.get_width() - 8, box.y + 6))
        y = box.y + 32
        for i, (key, name, cost, _) in enumerate(DESTINATION):
            sel = i == self.cursor
            can = fuel >= cost
            shown = "???" if (key == "hole" and not can) else name
            col = DIALOGUE_NC if sel else (TXT_COLOR if can else (130, 130, 145))
            prefix = "> " if sel else "  "
            surface.blit(self.ft.render(prefix + shown, False, col), (box.x + 10, y))
            c_img = self.ft.render(str(cost) + " Fuel", False, col)
            surface.blit(c_img, (box.right - c_img.get_width() - 10, y))
            y += 20
        key, _, _, desc = DESTINATION[self.cursor]
        if key == "hole" and fuel < FUEL_HOLE:
            desc = "An impossible gravity anomaly... needs 100 Fuel."
        surface.blit(
            self.ft.render(desc, False, TXT_COLOR), (box.x + 8, box.bottom - 52)
        )
        if self.msg:
            surface.blit(
                self.ft.render(self.msg, False, DIALOGUE_NC),
                (box.x + 8, box.bottom - 34),
            )
        hint = self.ft.render(
            "W/S pick    E launch    Q cancel", False, DIALOGUE_BORDER
        )
        surface.blit(hint, (box.x + 8, box.bottom - 14))
