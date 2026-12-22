# display
W, H = 480, 270
SCALE = 3
FPS = 60

# colors
BG_COLOR = (20, 20, 30)
PLAYER_COLOR = (200, 80, 80)

# player
PLAYER_SIZE = 16
PLAYER_SPEED = 80  # pixels/s

# tiles
TILE_SIZE = 16
FLOOR_COLOR = (60, 90, 60)
WALL_COLOR = (90, 80, 100)

# walls (2.5D)
WALL_HEIGHT = 10
WALL_TOP_COLOR = (120, 110, 135)
WALL_FRONT_COLOR = (70, 60, 85)

# shadows
SHADOW_COLOR = (0, 0, 0, 90)  # last's transparency

# npcs
NPC_SIZE = 16
NPC_COLOR = (80, 140, 220)

# dialogue
TXT_SPEED = 45
DIALOGUE_BG = (10, 10, 25, 220)
DIALOGUE_BORDER = (230, 230, 240)
DIALOGUE_NC = (255, 215, 100)
TXT_COLOR = (255, 255, 255)

# enemies
ENEMY_SIZE = 16

# combat
DMG_VARIANCE = 1
CRIT_CHANCE = 0.10
CRIT_MULT = 1.5

# leveling
XP_PER_LVL = 10
LVL_HP = 7
LVL_ATK = 1
LVL_DEF_EVERY = 2

# chests
CHEST_SIZE = 16

# dungeon colors
DUNGEON_FLOOR = (45, 40, 60)
DUNGEON_WALL_TOP = (85, 75, 100)
DUNGEON_WALL_FRONT = (50, 42, 65)

# audio
MUSIC_VOLUME = 0.5
SFX_VOLUME = 0.6

# title
GAME_TITLE = "Embers of Cinderwick"

# set True turn on testing keys
DEBUG = True

# farming/day clock
DAY_LEN = 24 * 60  # 1 in game day = 24 mins
DAY_SHOUR = 6  # clock shows 06:00
FARM_XPPLVL = 8
DUP_PLVL = 0.05  # +5% dup chance per farmin lvl
DUP_MAX = 0.5

# dungeon 2 (grotto) n dungeon 3 (frost mine) colors
GROTTO_FLOOR = (35, 60, 50)
GROTTO_WALL_TOP = (70, 110, 90)
GROTTO_WALL_FRONT = (40, 70, 58)
FROST_FLOOR = (50, 60, 85)
FROST_WALL_TOP = (130, 160, 200)
FROST_WALL_FRONT = (80, 105, 145)

# furnace(final area)
FURNACE_FLOOR = (60, 35, 30)
FURNACE_WALL_TOP = (130, 70, 50)
FURNACE_WALL_FRONT = (80, 40, 32)

# space & rocket
FUEL_MIN = 5
FUEL_MARS = 10
FUEL_HOLE = 100
ING_DROP = 0.4  # 40% to drop rocket part
OIL_CHANCE = 0.15  # 15% a rock/ore has fuel
OIL_SPACE = 0.5  # 50% an ore has fuel
DBL_BASE = 0.001  # 0.1% to double (hehe)
DBL_ROCKET = 0.20  # 20% double chance with rocket
ENEMY_FUEL = 0.18  # 18% enemy chance for rocket fuel
BOSS_FUEL = 0.50  # 50% boss chance for rocket fuel

# rebirth perks
REB_FARM = 0.5  # +50% crop growth speed/rebirth
REB_MINE = 1  # +1x pick/axe dmg mult/rebirth

# enemy scaling
SCALE_HP = 2.5
SCALE_ATK = 0.5
BOSS_SCALE_HP = 5
BOSS_SCALE_ARM = 3
REB_HP = 8
BOSS_REB_HP = 25
# moon n mars colors
MOON_FLOOR = (75, 78, 92)
MOON_WALL_TOP = (145, 150, 170)
MOON_WALL_FRONT = (95, 100, 118)
MARS_FLOOR = (115, 58, 45)
MARS_WALL_TOP = (185, 95, 65)
MARS_WALL_FRONT = (130, 62, 45)
