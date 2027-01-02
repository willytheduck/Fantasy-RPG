import pygame
import copy
from . import cfg
from .term import Term, hp_bar
from .crt import CRTFrame
from .items import WEAPON, ARMOR, FOOD
from .player import Player
from .inv import inv_menu
from .enemy import make_enemy
from .story import ROUTES
from .explore import run_route
from .gym import gym
from .battle import Battle
from .atk import enemy_turn
from .end import ending
DIFF = {
    "Easy": (4, 4),
    "Normal": (2, 3),
    "TRUE": (2, 2),
}


class TBRGame:
    def __init__(self, fast=False, debug=False):
        self.canvas = pygame.Surface((cfg.W, cfg.H))
        self.term = Term()
        self.term.fast = fast
        self.crt = CRTFrame()
        self.debug = debug
        self.done = False
        self.coins_due = 0
        self.best = 0
        self.last_ms = 0
        self.p_name = "Frisk"
        self.diff_name = "Normal"
        self.hit_d = 2
        self.dmg_mult = 3
        self.player = None

    @property
    def shake_off(self):
        return self.crt.off

    def open(self, best=0):
        self.best = best
        self.done = False
        self.coins_due = 0
        self.last_ms = pygame.time.get_ticks()
        self.start_title()
        self.crt.boot()

    def start_title(self):
        self.term.clear()
        self.term.rule("=", col=cfg.ACCENT)
        self.term.say(
            "   U N D E R T A L E - I N S P I R E D  R P G   ", col=cfg.ACCENT
        )
        self.term.rule("=", col=cfg.ACCENT)
        self.term.say("A fan-made terminal game inside Cinderwich Arcade! :P")
        self.term.say(
            "Tip: REST once per route in a quiet room. Gym raise STRENGTH.",
            col=cfg.DIM,
        )
        self.term.say("")
        self.term.ask(
            "Name your fallen human (Enter for 'Frisk'): ",
            on_done=self._got_name,
        )

    def _got_name(self, ans):
        low = ans.strip().lower()
        self.debug_run = self.debug
        self.ee_boost = False
        self.ee_hp = 0
        if low in ("gaster", "debug"):
            self.p_name = "Gaster" if low == "gaster" else "Tester"
            self.debug_run = True
            self.term.say(
                "* ...A faint hum echoes in the code. (Route Jump unlocked!)",
                col=cfg.ACCENT
            )
        elif low == "sans":
            self.p_name = "Sans"
            self.term.fast = True
            self.term.say(
                "* hey. i'm too lazy to wait for slow text. (Fast text ON!)",
                col=cfg.BLUE_ATK,
            )
        elif low == "chara":
            self.p_name = "Chara"
            self.ee_boost = True
            self.term.say(
                "* The true name... (+4 STR & Toy Knife at start!)",
                col=cfg.BAD,
            )
        elif low == "papyrus":
            self.p_name = "Papyrus"
            self.ee_hp = 4
            self.term.say(
                "* I'LL ALLOW IT!! NYEH HEH HEH! (+4 Max HP!)",
                col=cfg.ACCENT,
            )
        else:
            self.p_name = ans[:12].title() if ans else "Frisk"
        names = list(DIFF.keys())
        self.term.menu("\nChoose difficulty:", names, self._got_diff)

    def _got_diff(self, idx):
        self.diff_name = list(DIFF.keys())[idx]
        self.hit_d, self.dmg_mult = DIFF[self.diff_name]
        self.player = self._make_player()
        self.player.status(self.term)
        self.term.say("")
        self.term.say(
            f"Ready, {self.p_name}! Mode: {self.diff_name} HP {hp_bar(30,30)}",
            slow=True,
            col=cfg.BORDER,
        )
        self.term.pause("(press Enter to continue, or F10 to exit)", self._after_intro)
        # self.term.timed_ask(
        #     "     test> ", 4.0, lambda a,t,to:self.term.say(f"Got '{a}' in {t:.1f}s (timeout={to})"),
        # )
        self.term.say(
            f"Routes loaded: {len(ROUTES)} ({ROUTES[0].title} -> {ROUTES[-1].title})",
            col=cfg.DIM,
        )

    def _after_intro(self):
        spd = "Fast" if self.term.fast else "Normal"
        self.term.menu(
            "\nWhat would you like to do?",
            ["Start New Run", f"Text Speed: {spd}", "Quit Arcade"],
            self._menu_pick,
        )

    def _menu_pick(self, i):
        if i == 0:
            self.score = 0
            self.player = self._make_player()
            if self.debug_run:
                self.term.menu(
                    "Start route? (debug)",
                    [r.title for r in ROUTES],
                    self._debug_pick_route,
                )
            else:
                self._run_route(0)
        elif i == 1:
            self.term.fast = not self.term.fast
            self._after_intro()
        else:
            self.done = True

    def _run_route(self, idx, snapshot=None):
        if idx >= len(ROUTES):
            ending(self.term, self.player, self._on_ending_done)
            return
        
        if snapshot is None:
            snapshot = copy.deepcopy(self.player)
        def start_battle(enemy, kind, done_cb):
            Battle(
                self.term,
                self.player,
                enemy,
                done_cb,
                dmg_mult=self.dmg_mult,
                crt=self.crt,
                on_enemy_turn=lambda p, en, cb: enemy_turn(
                    self.term, p, en, cb, hit_d=self.hit_d, crt=self.crt
                ),
            ).start()

        def after_route(res):
            if res == "cleared":
                self._add_score(150)
                self._run_route(idx + 1)
                return
            self.term.rule("#", col=cfg.BAD)
            self.term.say(
                "You fell down... but you are filled with D E T E R M I N A T I O N .",
                slow=True,
                col=cfg.ACCENT,
            )
            self.term.rule("#", col=cfg.BAD)
            def on_dead_choice(pick):
                if pick == 0:
                    self.player = copy.deepcopy(snapshot)
                    self._run_route(idx, snapshot)
                else:
                    self.term.say("Game over. Thanks for playing. :D", col=cfg.DIM)
                    self.term.pause("(press Enter)", self.start_title)
            self.term.menu("Continue?", ["Retry this route", "Give up"], on_dead_choice)

        run_route(
            self.term,
            self.player,
            ROUTES[idx],
            idx,
            after_route,
            on_battle=start_battle,
            on_gym=lambda name, st, done: gym(self.term, self.player, name, st, done),
        )

    def handle_key(self, key, uni=""):
        if key == pygame.K_F10:
            self.done = True
            return
        if key == pygame.K_F2:
            self.term.fast = not self.term.fast
            return
        self.term.handle_key(key, uni)

    def update(self, keys=None, dt=None):
        now = pygame.time.get_ticks()
        if dt is None:
            dt = min(0.05, max(0.0, (now - self.last_ms) / 1000.0))
        self.last_ms = now
        self.term.update(dt)
        self.crt.update(dt)

    def draw(self):
        self.canvas.fill(cfg.BEZEL)
        self.term.draw(self.canvas)
        self.crt.draw(self.canvas)
    def _debug_pick_route(self, start):
        def after_boost(boost):
            if boost == 1:
                self.player.strength = 8 + 4 *start
                self.player.max_hp = self.player.hp = 30 + 6 * start
                self.player.weapon = "toy_knife" if start == 0 else "burnt_pan"
                if self.player.weapon not in self.player.wpns_owned:
                    self.player.wpns_owned.append(self.player.weapon)
            self._run_route(start)
        self.term.menu("Boost?", ["No", "Yes"], after_boost)
    def _on_ending_done(self, end_key):
        bonus = 800 if end_key == "pacifist" else 500
        self._add_score(bonus)
        self.term.say(
            f"Arcade Score: {self.score}  (Best: {self.best})  +{self.coins_due} coins for Cinderwick!",
            col=cfg.ACCENT,
        )
        self.term.menu(
            "\nPlay again?",
            ["Yes", "No (Quit Arcade)"],
            lambda i: self.start_title() if i == 0 else setattr(self, "done", True)
        )
    def _add_score(self, pts):
        self.score += pts
        self.best = max(self.best, self.score)
        self.coins_due += pts // 10
    def _make_player(self):
        p = Player(self.p_name)
        if getattr(self, "ee_boost", False):
            p.strength += 4
            p.weapon = "toy_knife"
            if "toy_knife" not in p.wpns_owned:
                p.wpns_owned.append("toy_knife")
        if getattr(self, "ee_hp", 0):
            p.max_hp += self.ee_hp
            p.hp += self.ee_hp
        return p