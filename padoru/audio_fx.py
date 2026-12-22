WINTER_TONES = {
    "chime": ([(1047, 45), (1319, 55), (1568, 90)], 0.2),
    "portal": ([(392, 60), (523, 60), (784, 90)], 0.22),
    "buff": ([(523, 40), (261, 80), (784, 70)], 0.22),
    "debuff": ([(311, 55), (261, 80)], 0.22),
    "spin": ([(660, 25), (880, 25), (660, 25), (990, 35)], 0.26),
    "overdrive": ([(523, 45), (784, 45), (1047, 45), (1568, 120)], 0.26),
}


def reg_sfx(audio):
    if not audio.ready:
        return
    for name, (notes, vol) in WINTER_TONES.items():
        if name not in audio.sounds:
            s = audio._tone(notes, vol)
            if s is not None:
                audio.sounds[name] = s
