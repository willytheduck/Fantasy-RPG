import math
import pygame
from door import Door
from padoru import cfg


class Portal(Door):
    def __init__(
        self,
        col,
        row,
        w,
        h,
        target,
        spawn,
        label,
        col_outer=cfg.PORTAL_COL,
        col_core=cfg.PORTAL_CORE,
        lock_fn=None,
        lock_lines=None,
        bounce=(0, 0),
    ):
        super().__init__(col, row, w, h, target, spawn, label, None, lock_lines, bounce)
        self.col_outer = col_outer
        self.col_core = col_core
        self.lock_fn = lock_fn

    def locked(self):
        if self.lock_fn is not None:
            return bool(self.lock_fn())
        return super().locked()

    def draw(self, surface, camera):
        r = self.area_rect.move(-int(camera.x), -int(camera.y))
        t = pygame.time.get_ticks() / 1000.0
        cx, cy = r.center
        pulse = math.sin(t * 4.0) * 2.0
        glow_sz = max(r.w, r.h) + 20
        glow = pygame.Surface((glow_sz, glow_sz), pygame.SRCALPHA)
        g_c = glow_sz // 2
        rad1 = max(6, int(r.w * 0.56 + pulse))
        rad2 = max(4, int(r.w * 0.36 + pulse * 0.5))
        pygame.draw.circle(glow, (*self.col_outer, 60), (g_c, g_c), rad1 + 5)
        pygame.draw.circle(glow, (*cfg.PORTAL_RIM, 220), (g_c, g_c), rad1 + 1, 2)
        pygame.draw.circle(glow, (*self.col_outer, 200), (g_c, g_c), rad1, 2)
        pygame.draw.circle(glow, (*self.col_core, 210), (g_c, g_c), rad2)
        pygame.draw.circle(glow, (*cfg.PORTAL_RIM, 170), (g_c, g_c), rad2, 1)
        surface.blit(glow, (cx - g_c, cy - g_c))
        for i in range(4):
            ang = t * 2.6 + i * (math.pi / 2)
            px = int(cx + math.cos(ang) * (r.w * 0.52 + 3))
            py = int(cy + math.sin(ang) * (r.h * 0.45 + 2))
            pygame.draw.rect(surface, cfg.PORTAL_RIM, (px - 2, py - 2, 4, 4))
            pygame.draw.rect(surface, (255, 255, 255), (px - 1, py - 1, 2, 2))
