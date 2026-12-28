from world import build_rooms


def build_padoru():
    rooms = [
        (2, 9, 8, 8),  # entry (plaza)
        (13, 3, 10, 8),  # north (garden)
        (13, 14, 10, 9),  # south (frost hall mobs)
        (26, 8, 8, 10),  # east (boss area)
    ]
    links = [(0, 1), (0, 2), (1, 3), (2, 3)]
    pillars = [(15, 5), (20, 5), (15, 16), (20, 20), (28, 10), (28, 15)]
    return build_rooms(rooms, links, pillars, cols=36, rows=26)


PADORU_MAP = build_padoru()


def guide_lines(flags, player=None):
    if flags.get("padoru_boss"):
        lines = [
            "* The padoruin finally calmed down... mostly.",
            "* Enjoy the snow while this dimension stays open!",
        ]
        if player is not None:
            j = player.journal
            lines.append(
                "* Stats - Nero wins: "
                + str(j.get("padoru_kills", 0))
                + " | Best combo: x"
                + str(j.get("best_combo", 0))
            )
        return lines
    if flags.get("padoru_talked"):
        return [
            "* Check north for the kitchen stations and winter garden.",
            "* Head east through the frost hall when you're ready!",
        ]
    return [
        "* Hashire Sori Yo Kaze No You Ni Tsukimihara wo Padoru Padoru~",
        "* Yokoso watashi no padoru sekai e!",
        "* Someone spin too much that the holiday spin meter past 100%",
        "* The north room has a Cutting Board & Cooking Pot ready.",
    ]
