import pygame
from TBR import cfg

pygame.init()
screen = pygame.display.set_mode((cfg.W*cfg.SCALE, cfg.H*cfg.SCALE))
pygame.display.set_caption("TBR Arcade - Test")
canvas = pygame.Surface((cfg.W, cfg.H))
clock = pygame.time.Clock()

running = True
while running:
    dt = clock.tick(cfg.FPS)/1000.0
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            running = False
        elif ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            running = False
    canvas.fill(cfg.BEZEL)
    pygame.draw.rect(canvas, cfg.BG, cfg.BOX)
    pygame.draw.rect(canvas, cfg.BORDER, cfg.BOX, 1)
    scaled = pygame.transform.scale(canvas, screen.get_size())
    screen.blit(scaled, (0,0))
    pygame.display.flip()
pygame.quit()