import os
import random
import pygame
from . import cfg

def _find_bezel():
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    path = os.path.join(root, "assets", "images", "TBR_Bezel.png") #for later in the future
    if os.path.exists(path):
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, (cfg.W, cfg.H))
    return None
class CRTFrame:
    def __init__(self):
        self.bezel = _find_bezel()
        self.scan = pygame.Surface((cfg.W, cfg.H), pygame.SRCALPHA)
        for y in range(0, cfg.H, 2):
            pygame.draw.line(self.scan, (0,0,0,32), (0,y), (cfg.W,y))
        self.t = 0.0
        self.dur = 0.1
        self.power = 0
        self.off = (0,0)
        self.boot_t = 0.0
    def boot(self):
        self.boot_t = 0.25
    def shake(self,power=4,dur=0.18):
        self.power = power
        self.t = dur
        self.dur = max(0.01, dur)
    def update(self,dt):
        if self.boot_t > 0:
            self.boot_t = max(0.0, self.boot_t - dt)
        if self.t > 0:
            self.t = max(0.0, self.t - dt)
            p = self.power*(self.t/self.dur)
            self.off = (int(random.uniform(-p,p)), int(random.uniform(-p,p)))
        else:
            self.off = (0,0)
    def draw(self, surf):
        surf.blit(self.scan,(0,0))
        if self.boot_t > 0:
            p = 1.0 - (self.boot_t/0.25)
            b = pygame.Rect(cfg.BOX)
            open_h = max(2, int(b.h*p))
            cy = b.centery
            top_h = max(0, (cy - open_h //2) - b.y)
            bot_y = cy + open_h//2
            bot_h = max(0,b.bottom-bot_y)
            if top_h > 0:
                pygame.draw.rect(surf, (0,0,0), (b.x,b.y,b.w,top_h))
            if bot_h > 0:
                pygame.draw.rect(surf, (0,0,0), (b.x, bot_y,b.w,bot_h))
            pygame.draw.line(surf, cfg.BORDER, (b.x, cy-open_h//2), (b.right,cy-open_h//2))
        if self.bezel:
            surf.blit(self.bezel, (0,0))
            return
        b = pygame.Rect(cfg.BOX)
        #outer LED
        pygame.draw.rect(surf, (46,40,62), (0,0,cfg.W,cfg.H),4)
        pygame.draw.rect(surf, (70,62,92), b.inflate(6,6),2)
        pygame.draw.circle(surf, (80,235,130), (cfg.W - 10, cfg.H - 8), 2)