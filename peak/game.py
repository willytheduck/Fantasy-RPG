import pygame
from .settings import *
from .world import World
from . import sound

WHITE = (255, 255, 255)
GOLD = (255, 230, 90)
GREY = (200, 200, 200)
PAUSE_MENU = ["Resume", "Restart", "Quit"]
SCORE_PER_COIN = 150  # min score to get 1 cinderwich coin
COIN_CAP = 25  # maxed coin from a run


def payout(score):
    return min(COIN_CAP, score // SCORE_PER_COIN)


class PeakGame:
    def __init__(self):
        self.ft = pygame.font.Font(None, 20)
        self.big = pygame.font.Font(None, 40)
        self.canvas = pygame.Surface((W, H))
        self.world = World()
        self.state = "title"
        self.menu_i = 0
        self.best_before = 0
        self.paid = 0  # coin count for this run
        self.coins_due = 0  # coin waiting to be handed
        self.dead_seen = False
        self.done = False  # T when player leave arcade
        self.shake_off = (0.0, 0.0)

    @property
    def best(self):
        return self.world.best

    # from cinderwich's main.py
    def open(self, best):
        sound.init()
        self.state = "title"
        self.menu_i = 0
        self.coins_due = 0
        self.done = False
        self.world.reset()
        self.world.best = best
        self.best_before = best
        self.paid = 0
        self.dead_seen = False

    def new_run(self):
        best = self.world.best
        self.world.reset()
        self.world.best = best
        self.best_before = best
        self.paid = 0
        self.dead_seen = False

    def settle(self):
        total = payout(self.world.score)
        if total > self.paid:
            self.coins_due += total - self.paid
            self.paid = total

    def leave(self):
        self.settle()
        sound.music_stop()
        self.done = True

    def handle_key(self, key):
        if key == pygame.K_m:
            sound.toggle_mute()
            return
        w = self.world
        if self.state == "title":
            if key in (pygame.K_SPACE, pygame.K_RETURN):
                self.state = "play"
                sound.play("select")
                sound.music_play()
            elif key == pygame.K_ESCAPE:
                self.leave()
        elif self.state == "play":
            if key == pygame.K_r:
                self.settle()
                self.new_run()
                sound.music_play()
            elif key in (pygame.K_ESCAPE, pygame.K_p):
                if w.dead:
                    self.leave()
                else:
                    self.state, self.menu_i = "paused", 0
                    sound.music_pause()
                    sound.play("select")
        elif self.state == "paused":
            if key in (pygame.K_ESCAPE, pygame.K_p):
                self.state = "play"
                sound.music_unpause()
            elif key in (pygame.K_UP, pygame.K_w):
                self.menu_i = (self.menu_i - 1) % len(PAUSE_MENU)
                sound.play("move")
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.menu_i = (self.menu_i + 1) % len(PAUSE_MENU)
                sound.play("move")
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                choice = PAUSE_MENU[self.menu_i]
                sound.play("select")
                if choice == "Resume":
                    self.state = "play"
                    sound.music_unpause()
                elif choice == "Restart":
                    self.settle()
                    self.new_run()
                    self.state = "play"
                    sound.music_play()
                else:
                    self.leave()
        elif self.state == "won":
            if key == pygame.K_c:
                w.endless = True
                self.state = "play"
                sound.music_play()
            elif key == pygame.K_r:
                self.settle()
                self.new_run()
                self.state = "play"
                sound.music_play()
            elif key == pygame.K_ESCAPE:
                self.leave()

    def update(self, keys):
        w = self.world
        if self.state == "play":
            w.update(keys)
            if w.won and not w.endless:
                self.state = "won"
                self.settle()
                sound.music_stop()
                sound.play("win")
            if w.dead and not self.dead_seen:
                self.dead_seen = True
                sound.music_stop()
            if w.dead:
                self.settle()

    # draw
    def txt(self, msg, y, f=None, color=WHITE):
        img = (f or self.ft).render(msg, False, color)
        self.canvas.blit(img, (W // 2 - img.get_width() // 2, y))

    def dim(self, alpha=150):
        shade = pygame.Surface((W, H), pygame.SRCALPHA)
        shade.fill((0, 0, 0, alpha))
        self.canvas.blit(shade, (0, 0))

    def draw_hud(self):
        w, c = self.world, self.canvas
        c.blit(self.ft.render(f"Score: {w.score}", False, WHITE), (6, 6))
        c.blit(self.ft.render(f"Best: {w.best}", False, WHITE), (6, 20))
        c.blit(self.ft.render(f"{w.height}m {w.zone.name}", False, WHITE), (6, 34))
        if w.player.jetpack > 0:
            fuel = int(60 * w.player.jetpack / JETPACK_FRAMES)
            pygame.draw.rect(c, (60, 60, 60), (6, 48, 60, 6))
            pygame.draw.rect(c, (255, 160, 40), (6, 48, fuel, 6))
        coins = self.ft.render(f"+{payout(w.score)} coins", False, GOLD)
        c.blit(coins, (W - coins.get_width() - 6, 6))
        if w.combo >= 2:
            img = self.ft.render(f"COMBO x{w.combo}", False, GOLD)
            c.blit(img, (W - img.get_width() - 6, 20))

    def draw_pause(self):
        self.dim()
        self.txt("PAUSED", 90, self.big)
        for i, item in enumerate(PAUSE_MENU):
            sel = i == self.menu_i
            y = 150 + i * 20
            self.txt(item, y, self.ft, GOLD if sel else WHITE)
            if sel:
                w_ = self.ft.render(item, False, WHITE).get_width()
                self.canvas.blit(
                    self.ft.render(">", False, GOLD), (W // 2 - w_ // 2 - 14, y)
                )
        self.txt("W/S + Enter  Esc = resume", H - 30, self.ft, GREY)

    def draw_game_over(self):
        w = self.world
        self.dim(170)
        if w.death_cause == "fell":
            self.txt("You fell!", 80, self.big)
        else:
            self.txt("Owh!", 80, self.big)
            self.txt(w.death_cause, 110, self.ft, (220, 160, 160))
        self.txt(f"Score: {w.score}", 145)
        self.txt(f"Height: {w.height}m   Zone: {w.zone.name}", 163)
        if w.best > self.best_before:
            self.txt("NEW BEST!", 195, self.ft, GOLD)
        else:
            self.txt(f"Best: {w.best}", 195)
        self.txt(f"Coins earned: {self.paid}", 215, self.ft, GOLD)
        self.txt("R = try again   Esc = back to town", H - 30, self.ft, GREY)

    def draw_win(self):
        w = self.world
        self.dim(150)
        self.txt("THE PEAK!", 70, self.big, GOLD)
        self.txt("You made it to the top! YAY!", 105)
        secs = w.tick // FPS
        self.txt(f"Score: {w.score}", 140)
        self.txt(f"Time: {secs//60}:{secs%60:02d}", 158)
        self.txt(f"Coins earned: {self.paid}", 176, self.ft, GOLD)
        if w.best > self.best_before:
            self.txt("NEW BEST!", 196, self.ft, GOLD)
        self.txt("C = keep climbing(endless)", 235, self.ft, WHITE)
        self.txt("R = new run   Esc = back to town", 255, self.ft, GREY)

    def draw(self):
        w = self.world
        w.draw(self.canvas)
        if self.state == "title":
            self.txt("PEAK", 100, self.big)
            self.txt("Press SPACE to climb", 150)
            self.txt(f"Best: {w.best}", 175)
            self.txt("A/D or arrows = move  P = pause", H - 44, self.ft, GREY)
            self.txt("M = mute   Esc = back to Cinderwick", H - 30, self.ft, GREY)
            self.txt("150 points = 1 coin (max 25 per run)", H - 16, self.ft, GREY)
        else:
            self.draw_hud()
            if self.state == "play" and not w.dead and w.notice_timer > 0:
                self.txt(w.notice, 70, self.big, GOLD)
                self.txt(w.notice_sub, 98, self.ft, WHITE)
            if self.state == "paused":
                self.draw_pause()
            elif self.state == "won":
                self.draw_win()
            elif w.dead:
                self.draw_game_over()
        self.shake_off = (0.0, 0.0) if self.state == "paused" else w.shake.update()
