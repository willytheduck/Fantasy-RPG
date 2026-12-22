# winter week yippee (disable after approved!)
WINTER_EVENT = True

# areas winter part
SNOW_AREAS = ("padoru", "town", "dungeon")

# temp arts
PADORU_FLOOR = (210, 224, 240)
PADORU_WALL_TOP = (130, 155, 195)
PADORU_WALL_FRONT = (85, 108, 148)
PORTAL_COL = (120, 215, 255)
PORTAL_CORE = (255, 110, 130)
PORTAL_RIM = (42, 24, 34)

# Overdrive (might need it for later)
OD_MAX = 100
OD_ATK_GAIN = 20


# rule for portal unlock
def portal_open(flags):
    return bool(flags.get("quest_accepted") and flags.get("boss1"))
