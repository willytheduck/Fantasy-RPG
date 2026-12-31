import pygame
from TBR import cfg
from TBR.term import Term, hp_bar
from TBR.crt import CRTFrame

pygame.init()
screen = pygame.display.set_mode((cfg.W*cfg.SCALE, cfg.H*cfg.SCALE))
pygame.display.set_caption("TBR Arcade - Test")
canvas = pygame.Surface((cfg.W, cfg.H))
clock = pygame.time.Clock()
term = Term()
crt = CRTFrame()

def on_name(ans):
    name = ans.title() if ans else "Frisk"
    term.say(f"{name} HP {hp_bar(30,30)}", col=cfg.BORDER)
    term.menu(
        "Choose difficulty:",
        ["Easy", "Normal", "TRUE"],
        lambda idx: term.say(f"Selected mode #{idx+1}!", col=cfg.ACCENT)
    )
term.say("Bla bla bla bla bla bla.", slow=True)
term.ask("Name you fallen human (Enter for 'Frisk'): ", on_done=on_name)
running = True
while running:
    dt = clock.tick(cfg.FPS)/1000.0
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            running = False
        elif ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                running = False
            else:
                term.handle_key(ev.key, ev.unicode)
    term.update(dt)
    crt.update(dt)
    canvas.fill(cfg.BEZEL)
    term.draw(canvas)
    crt.draw(canvas)
    scaled = pygame.transform.scale(canvas, screen.get_size())
    screen.fill((0,0,0))
    screen.blit(scaled, (crt.off[0]*cfg.SCALE,crt.off[1]*cfg.SCALE))
    pygame.display.flip()
pygame.quit()