import pygame
import math
from settings import *
from story import flags

DOOR_THEME = {
    "dungeon": ((255, 165, 85), (125, 62, 42)),  # hollow cave (warm ash)
    "grotto": ((95, 225, 130), (38, 110, 62)),  # mossy grotto (emerald)
    "frost": ((135, 215, 255), (62, 122, 195)),  # frost mine (ice blue)
    "furnace": ((255, 100, 65), (130, 34, 24)),  # keep furnace (ember)
    "farm": ((245, 220, 110), (95, 165, 75)),  # farm (sunny gold)
    "moon": ((205, 215, 235), (110, 120, 145)),  # moon (silver)
    "mars": ((245, 115, 75), (145, 55, 38)),  # mars (crimson)
    "town": ((255, 215, 110), (195, 110, 62)),  # cinderwick
}
RIM_COL = (42, 24, 34)


class Door:
    def __init__(
        self,
        col,
        row,
        w,
        h,
        target,
        spawn,
        label,
        lock_flag=None,
        lock_lines=None,
        bounce=(0, 0),
    ):
        self.area_rect = pygame.Rect(
            col * TILE_SIZE, row * TILE_SIZE, w * TILE_SIZE, h * TILE_SIZE
        )
        self.target = target
        self.spawn = spawn
        self.label = label
        self.lock_flag = lock_flag
        self.lock_lines = lock_lines or ["* It's locked."]
        self.bounce = bounce
        self.on_done = None

    def rect(self):
        return self.area_rect

    def locked(self):
        return self.lock_flag is not None and not flags[self.lock_flag]

    def draw(self, surface, camera):
        r = self.area_rect.move(-int(camera.x), -int(camera.y))
        outer, core = DOOR_THEME.get(self.target, ((180, 175, 210), (70, 65, 95)))
        is_lock = self.locked()
        if is_lock:
            outer = (120, 115, 130)
            core = (40, 35, 52)
        t = pygame.time.get_ticks() / 1000.0
        cx, cy = r.center
        pulse = math.sin(t * 3.4) * (0.8 if is_lock else 2.0)
        sz = max(r.w, r.h) + 20
        glow = pygame.Surface((sz, sz), pygame.SRCALPHA)
        gc = sz // 2
        rad1 = max(6, int(r.w * 0.56 + pulse))
        rad2 = max(4, int(r.w * 0.36 + pulse * 0.5))
        pygame.draw.circle(glow, (*outer, 30 if is_lock else 62), (gc, gc), rad1 + 5)
        pygame.draw.circle(glow, (*RIM_COL, 220), (gc, gc), rad1 + 1, 2)
        pygame.draw.circle(glow, (*outer, 135 if is_lock else 205), (gc, gc), rad1, 2)
        pygame.draw.circle(glow, (*core, 215), (gc, gc), rad2)
        pygame.draw.circle(glow, (*RIM_COL, 175), (gc, gc), rad2, 1)
        surface.blit(glow, (cx - gc, cy - gc))

        # when unlocked
        if not is_lock:
            for i in range(4):
                ang = t * 2.4 + i * (math.pi / 2)
                px = int(cx + math.cos(ang) * (r.w * 0.52 + 3))
                py = int(cy + math.sin(ang) * (r.h * 0.45 + 2))
                pygame.draw.rect(surface, RIM_COL, (px - 2, py - 2, 4, 4))
                pygame.draw.rect(surface, (255, 255, 255), (px - 1, py - 1, 2, 2))
