def play(name):
    try:
        from audio import audio
        if audio.ready:
            audio.play(name)
    except Exception:
        pass