import pygame
from settings import *
from utils import load_image


class NPC:
    def __init__(
        self,
        x,
        y,
        name,
        get_lines,
        color=NPC_COLOR,
        on_done=None,
        marker=None,
        station=None,
        action="Talk",
        sprite=None,
        size=NPC_SIZE,
    ):
        self.pos = pygame.Vector2(x, y)
        self.name = name
        self.get_lines = get_lines
        self.on_done = on_done
        self.marker = marker  # for bobbing
        self.station = station  # crafting station
        self.action = action  # text [E]
        self.size = size
        fname = sprite or (name + ".png")
        self.sprite = load_image(fname, (self.size, self.size))
        if self.sprite is None:
            self.sprite = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
            if name == "Spaceship":
                # temp
                pygame.draw.rect(
                    self.sprite, (85, 90, 105), (2, self.size - 8, self.size - 4, 6)
                )
                pygame.draw.rect(self.sprite, (210, 220, 235), (10, 8, 12, 18))
                pygame.draw.polygon(
                    self.sprite, (220, 75, 55), [(16, 1), (9, 9), (23, 9)]
                )
                pygame.draw.rect(self.sprite, (90, 200, 250), (14, 13, 4, 4))
            else:
                self.sprite.fill(color)

    def rect(self):
        return pygame.Rect(int(self.pos.x), int(self.pos.y), self.size, self.size)

    def draw(self, surface, camera):
        surface.blit(
            self.sprite,
            (int(self.pos.x) - int(camera.x), int(self.pos.y) - int(camera.y)),
        )
