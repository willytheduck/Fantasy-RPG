import math
import random
import pygame
from settings import *
from audio import audio
from save import has_save


class TitleScreen:
    def __init__(self, ft):
        self.ft = ft
        self.big = pygame.font.Font(None, 44)
        self.options = (
            ["Continue", "New Game", "Controls", "Quit"]
            if has_save()
            else ["New Game", "Controls", "Quit"]
        )
        self.cursor = 0
        self.show_controls = False
        self.t = 0.0
        self.embers = [self.new_ember(True) for _ in range(40)]

    def new_ember(self, anywhere=False):
        x = random.uniform(0, W)
        y = random.uniform(0, H) if anywhere else H + 4
        speed = random.uniform(12, 40)
        size = random.choice([1, 1, 2])
        return [x, y, speed, size]

    def update(self, dt):
        self.t += dt
        for e in self.embers:
            e[1] -= e[2] * dt
            e[0] += math.sin(self.t * 2 + e[2]) * 6 * dt
            if e[1] < -4:
                e[0], e[1], e[2], e[3] = self.new_ember()

    def handle_key(self, key):
        if self.show_controls:
            self.show_controls = False
            audio.play("confirm")
            return None
        if key in (pygame.K_w, pygame.K_UP):
            self.cursor = (self.cursor - 1) % len(self.options)
            audio.play("select")
        elif key in (pygame.K_s, pygame.K_DOWN):
            self.cursor = (self.cursor + 1) % len(self.options)
            audio.play("select")
        elif key in (pygame.K_e, pygame.K_RETURN):
            audio.play("confirm")
            choice = self.options[self.cursor]
            if choice == "Continue":
                return "continue"
            if choice == "New Game":
                return "start"
            if choice == "Controls":
                self.show_controls = True
            if choice == "Quit":
                return "quit"
        return None

    def draw(self, surface):
        surface.fill((12, 8, 20))
        for x, y, speed, size in self.embers:
            shade = int(120 + speed * 3)
            pygame.draw.rect(
                surface, (255, min(255, shade), 60), (int(x), int(y), size, size)
            )
        bob = int(math.sin(self.t * 2) * 3)
        title = self.big.render(GAME_TITLE, False, DIALOGUE_NC)
        shadow = self.big.render(GAME_TITLE, False, (90, 40, 20))
        r = title.get_rect(center=(W // 2, 70 + bob))
        surface.blit(shadow, r.move(2, 2))
        surface.blit(title, r)
        sub = self.ft.render("a tiny fantasy RPG", False, (180, 170, 200))
        surface.blit(sub, sub.get_rect(center=(W // 2, 105)))
        if self.show_controls:
            lines = [
                "W A S D    move",
                "E    talk / open / confirm",
                "I    open your bag",
                "J    open Journal & Bestiary",
                "Q    close menus / leave the shop",
                "F5   save your game (also autosaves)",
                "In battle:  A / D choose,  E confirm",
                "",
                "Press any key",
            ]
            y = 128
            for line in lines:
                img = self.ft.render(line, False, TXT_COLOR)
                surface.blit(img, img.get_rect(center=(W // 2, y)))
                y += 14
        else:
            y = 150
            for i, opt in enumerate(self.options):
                sel = i == self.cursor
                color = DIALOGUE_NC if sel else TXT_COLOR
                img = self.ft.render(("> " if sel else " ") + opt, False, color)
                surface.blit(img, img.get_rect(center=(W // 2, y)))
                y += 22
            hint = self.ft.render("W/S move    E select", False, (140, 140, 160))
            surface.blit(hint, hint.get_rect(center=(W // 2, H - 16)))
