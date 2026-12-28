import os
import sys
import random
import pygame
from settings import *


def get_resource_dir():
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


IMAGE_DIR = os.path.join(get_resource_dir(), "assets", "images")
_image_cache = {}


def load_image(filename, size=None):
    key = (filename, size)
    if key in _image_cache:
        return _image_cache[key]
    path = os.path.join(IMAGE_DIR, filename)
    if not os.path.exists(path):
        return None
    img = pygame.image.load(path).convert_alpha()
    if size is not None:
        if img.get_width() > size[0] or img.get_height() > size[1]:
            img = pygame.transform.smoothscale(img, size)
        else:
            img = pygame.transform.scale(img, size)
    _image_cache[key] = img
    return img



_shadow_cache = {}


def draw_shadow(surface, camera, rect):
    w = rect.width
    h = max(4, rect.width // 3)
    key = (w, h)
    # to save my CPU
    if key not in _shadow_cache:
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.ellipse(s, SHADOW_COLOR, (0, 0, w, h))
        _shadow_cache[key] = s
    x = rect.x - int(camera.x)
    y = rect.bottom - h // 2 - int(camera.y)
    surface.blit(_shadow_cache[key], (x, y))


class ScreenShake:
    def __init__(self):
        self.time = 0.0
        self.duration = 0.1
        self.power = 0

    def start(self, power=4, time=0.25):
        # power = how many px it can move (fades out)
        self.power = power
        self.time = time
        self.duration = time

    def update(self, dt):
        if self.time > 0:
            self.time -= dt

    def offset(self):
        if self.time <= 0:
            return (0, 0)
        p = self.power * (self.time / self.duration)
        return (int(random.uniform(-p, p)), int(random.uniform(-p, p)))


shake = ScreenShake()
