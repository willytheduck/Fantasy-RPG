import math
import random
import pygame
from settings import W, H

#flake count
AREA_STYLE = {
    "padoru": (42, (195,225,255,14)),
    "town": (28, (210, 232, 255,20)),
    "dungeon": (16,(150,195,245,24)),
}
class SnowFX:
    def __init__(self, max_flake=42):
        self.flakes = [self._new(True) for _ in range(max_flake)]
        self.t = 0.0
        self.tints = {}
        for name, (_, rgba) in AREA_STYLE.items():
            ov = pygame.Surface((W,H), pygame.SRCALPHA)
            ov.fill(rgba)
            self.tints[name] = ov
    def _new(self, any_y=False):
        return [
            random.uniform(0,W),
            random.uniform(0,H) if any_y else -2.0,
            random.uniform(14,34), 
            random.uniform(0,6.28),
            random.choice((1,1,2)),
        ]
    def update(self,dt,area):
        if area not in AREA_STYLE:
            return
        self.t += dt
        for f in self.flakes:
            f[1] += f[2] *dt
            f[0] += math.sin(self.t*1.8+f[3]) * 8 * dt
            if f[1] > H+3:
                f[0], f[1], f[2], f[3], f[4] = self._new()
    def draw(self,surf, area):
        style = AREA_STYLE.get(area)
        if not style:
            return
        count, _ = style
        surf.blit(self.tints[area], (0,0))
        for x, y, _, _, sz in self.flakes[:count]:
            pygame.draw.rect(surf, (240,248,255), (int(x), int(y), sz,sz))