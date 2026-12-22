import os
import math
import array
import pygame
from settings import *
import sys


def get_resource_dir():
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


SOUND_DIR = os.path.join(get_resource_dir(), "assets", "sounds")


class Audio:
    def __init__(self):
        self.ready = False
        self.sounds = {}
        self.music_name = None

    def init(self):
        if not pygame.mixer.get_init():
            try:
                pygame.mixer.init()
            except pygame.error:
                return
        self.ready = True
        # generate beep
        self.sounds["select"] = self._tone([(880, 35)])
        self.sounds["confirm"] = self._tone([(660, 50), (990, 70)])
        self.sounds["deny"] = self._tone([(180, 120)])
        self.sounds["blip"] = self._tone([(520, 22)], 0.12)
        self.sounds["hit"] = self._tone([(320, 40), (200, 70)])
        self.sounds["crit"] = self._tone([(500, 40), (300, 40), (700, 90)])
        self.sounds["hurt"] = self._tone([(160, 60), (110, 120)])
        self.sounds["heal"] = self._tone([(520, 60), (660, 60), (880, 100)])
        self.sounds["charge"] = self._tone([(200, 120), (260, 120), (330, 180)])
        self.sounds["chest"] = self._tone(
            [(660, 60), (830, 60), (990, 60), (1320, 140)]
        )
        self.sounds["levelup"] = self._tone(
            [(523, 90), (659, 90), (784, 90), (1047, 220)]
        )
        self.sounds["door"] = self._tone([(260, 80), (200, 120)])
        self.sounds["encounter"] = self._tone(
            [(900, 60), (0, 20), (900, 60), (0, 20), (600, 140)]
        )
        self.sounds["whoosh"] = self._tone([(420, 25), (280, 35)], 0.14)
        self.sounds["squelch"] = self._tone([(240, 30), (360, 45), (190, 40)], 0.22)
        self.sounds["combo1"] = self._tone([(523, 55), (659, 80)], 0.22)
        self.sounds["combo2"] = self._tone([(659, 55), (784, 80)], 0.24)
        self.sounds["combo3"] = self._tone([(784, 55), (1047, 110)], 0.26)
        self.sounds["hazard"] = self._tone([(130, 80), (95, 110)], 0.28)
        self.sounds["cork"] = self._tone([(320, 35), (720, 60)], 0.25)
        self.sounds["cook"] = self._tone([(440, 60), (554, 60), (659, 90)], 0.22)
        self.sounds["laser"] = self._tone([(920, 22), (460, 40)], 0.16)
        # real files
        for name in list(self.sounds.keys()):
            for ext in (".wav", ".ogg"):
                path = os.path.join(SOUND_DIR, name + ext)
                if os.path.exists(path):
                    try:
                        self.sounds[name] = pygame.mixer.Sound(path)
                    except pygame.error:
                        pass
                    break

    def _tone(self, notes, volume=0.25):
        init = pygame.mixer.get_init()
        if not init:
            return None
        freq, fmt, channels = init
        if fmt != -16:
            return None
        samples = array.array("h")
        for hz, ms in notes:
            n = int(freq * ms / 1000)
            for i in range(n):
                if hz == 0:
                    v = 0
                else:
                    v = 1 if math.sin(2 * math.pi * hz * i / freq) >= 0 else -1
                fade = 1 - i / n
                val = int(32767 * volume * v * fade)
                for _ in range(channels):
                    samples.append(val)
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, name):
        s = self.sounds.get(name)
        if self.ready and s:
            s.set_volume(SFX_VOLUME)
            s.play()

    def music(self, name):
        if not self.ready or name == self.music_name:
            return
        self.music_name = name
        for ext in (".ogg", ".mp3", ".wav"):
            path = os.path.join(SOUND_DIR, name + ext)
            if os.path.exists(path):
                try:
                    pygame.mixer.music.load(path)
                    pygame.mixer.music.set_volume(MUSIC_VOLUME)
                    pygame.mixer.music.play(-1)
                    return
                except pygame.error:
                    pass
        pygame.mixer.music.stop()


audio = Audio()
