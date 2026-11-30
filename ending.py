import pygame
from settings import *

EPILOGUE = [
    "* The ember warms the Keep's old furnace.",
    "* One iron leg lifts. Then another.",
    "* Cinderwick walks again, over the mountain and into the morning.",
    "* Somewhere behind you, something hums like a kettle.",
]
LINE_GAP = 2.2  # sec between epi lines


class EndingScreen:
    def __init__(self, ft):
        self.ft = ft
        self.big = pygame.font.Font(None, 32)
        self.t = 0.0
        self.player = None
        self.play_time = 0.0

    def start(self, player, play_time):
        self.t = 0.0
        self.player = player
        self.play_time = play_time

    def update(self, dt):
        self.t += dt

    def ready(self):
        return self.t > LINE_GAP * len(EPILOGUE) + 3.0

    def draw(self, surface):
        surface.fill((10, 8, 20))
        glow = min(1.0, self.t / 12)
        radius = int(20 + 30 * glow)
        pygame.draw.circle(surface, (90, 40, 20), (W // 2, H + 30), radius + 20)
        pygame.draw.circle(surface, (200, 100, 30), (W // 2, H + 30), radius)
        pygame.draw.circle(surface, (255, 200, 90), (W // 2, H + 30), radius // 2)
        shown = min(len(EPILOGUE), int(self.t / LINE_GAP) + 1)
        y = 30
        for i in range(shown):
            img = self.ft.render(EPILOGUE[i], False, TXT_COLOR)
            surface.blit(img, img.get_rect(center=(W // 2, y)))
            y += 22
        if self.t > LINE_GAP * len(EPILOGUE) + 0.5:
            end = self.big.render("THE END", False, DIALOGUE_NC)
            surface.blit(end, end.get_rect(center=(W // 2, 135)))
        if self.ready():
            mins = int(self.play_time // 60)
            secs = int(self.play_time % 60)
            info = (
                "Level "
                + str(self.player.level)
                + "    Coins "
                + str(self.player.coins)
                + "    Time "
                + str(mins)
                + ":"
                + str(secs).zfill(2)
            )
            img = self.ft.render(info, False, TXT_COLOR)
            surface.blit(img, img.get_rect(center=(W // 2, 165)))
            prompt = self.ft.render(
                "[E] Keep exploring    [Q] Quit", False, DIALOGUE_NC
            )
            surface.blit(prompt, prompt.get_rect(center=(W // 2, 192)))
