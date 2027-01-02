import sys
import pygame
from TBR import cfg
from TBR.term import Term, hp_bar
from TBR.crt import CRTFrame
from TBR.game import TBRGame

pygame.init()
try:
    from audio import audio
    audio.init()
except Exception:
    pass
screen = pygame.display.set_mode((cfg.W*cfg.SCALE, cfg.H*cfg.SCALE))
pygame.display.set_caption("TBR Arcade - Test")
canvas = pygame.Surface((cfg.W, cfg.H))
clock = pygame.time.Clock()
term = Term()
crt = CRTFrame()
game = TBRGame(fast="--fast" in sys.argv, debug="--debug" in sys.argv)
game.open()

while not game.done:
    dt = clock.tick(cfg.FPS)/1000.0
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            game.done = True
        elif ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                game.done = True
            else:
                game.handle_key(ev.key, ev.unicode)
    keys = pygame.key.get_pressed()
    game.update(keys,dt)
    game.draw()

    sx,sy = game.shake_off
    scaled = pygame.transform.scale(game.canvas, screen.get_size())
    screen.fill((0,0,0))
    screen.blit(scaled, (sx*cfg.SCALE, sy*cfg.SCALE))
    pygame.display.flip()
pygame.quit()