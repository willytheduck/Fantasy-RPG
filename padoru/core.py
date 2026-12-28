from settings import TILE_SIZE
from world import World
from npc import NPC
from chest import Chest
from nodes import ResourceNode
from plot import Plot, CROPS
from items import ITEMS, INGREDIENT_META, HEAL_VERB
from recipes import RECIPES
from audio import audio
from padoru import cfg, map_data, data, boss, gift
from padoru.portal import Portal
from stats import ENEMY_TYPE
from story import BOSSES
from enemy import OverworldEnemy
from orders import ADVENTURES


def init_flags(flags):
    flags.setdefault("padoru_talked", False)
    flags.setdefault("padoru_boss", False)
    flags.setdefault("advent_day", 0)


def reg_all():
    # always regis
    data.reg_data(
        ITEMS,
        INGREDIENT_META,
        HEAL_VERB,
        CROPS,
        RECIPES,
        include_recipes=cfg.PADORU_EVENT,
    )
    boss.reg_all(ENEMY_TYPE, BOSSES, ITEMS)
    gift.reg_gift(ITEMS, RECIPES, ADVENTURES)


def is_portal(door):
    return isinstance(door, Portal)


def pick_music(area):
    if cfg.PADORU_EVENT and area == "padoru":
        return "padoru"
    return "town" if area in ("town", "farm") else "dungeon"


def make_padoru_plots():
    spots = [
        (13, 6),
        (15, 6),
        (17, 6),
        (13, 8),
        (15, 8),
        (17, 8),
    ]
    return [Plot(c * TILE_SIZE, r * TILE_SIZE, winter=True) for c, r in spots]


def install(areas, flags, toast, open_shop=None, player=None, get_day=None):
    if not cfg.PADORU_EVENT:
        return

    def guide_done():
        if not flags.get("padoru_talked"):
            flags["padoru_talked"] = True
            audio.play("chime")
            toast("North: kitchen, stall & garden. East: frost hall!")
        return None

    def advent_lines():
        day = get_day() if get_day else 1
        last = int(flags.get("advent_day", 0))
        if day <= last:
            return [
                "* You already opened today's Advent!",
                "* Come back tomorrow (Day " + str(last + 1) + ")!",
            ]
        return [
            "* A shiny daily Advent Box sits in the snow!",
            "* Go open it for a festive suprise!",
        ]

    def advent_done():
        day = get_day() if get_day else 1
        last = int(flags.get("advent_day", 0))
        if player is not None and day > last:
            flags["advent_day"] = day
            got = gift.advent_reward(player)
            audio.play("chime")
            toast("Advent Gift: +" + got + "!")
        return None

    def rematch_lines():
        if not flags.get("padoru_boss"):
            return ["* A dusty spin dial. Maybe defeat Nero Padoru first?"]
        alive = any(e.kind == "NERO PADORU" for e in areas["padoru"]["enemies"])
        if alive:
            return ["* Nero Padoru is already spinnin right there!"]
        return [
            "* Crank the dial back up to 110%?",
            "* Nero Padoru will respawn for a rematch!",
        ]

    def rematch_done():
        if not flags.get("padoru_boss"):
            return None
        cur = areas["padoru"]["enemies"]
        if not any(e.kind == "NERO PADORU" for e in cur):
            cur.append(OverworldEnemy(31 * TILE_SIZE, 12 * TILE_SIZE, "NERO PADORU"))
            audio.play("spin")
            toast("NERO PADORU REMATCH IS READY!")
        return None

    # town port (locked til boss1)
    town_portal = Portal(
        20,
        6,
        2,
        2,
        "padoru",
        (5, 12),
        "Padoru Portal",
        lock_fn=lambda: not cfg.portal_open(flags),
        lock_lines=[
            "* Not Padoru Padoru enough. It's still sealed.",
            "* Accept the Elder's quest and defeat the Warden of Ash first.",
        ],
        bounce=(0, 24),
    )
    areas["town"]["doors"].append(town_portal)

    npcs = [
        NPC(
            7 * TILE_SIZE,
            11 * TILE_SIZE,
            "Jingle",
            lambda: map_data.guide_lines(flags, player),
            (220, 65, 75),
            on_done=guide_done,
            marker=lambda: not flags.get("padoru_talked"),
        ),
        # same stations so yeh
        NPC(
            20 * TILE_SIZE,
            9 * TILE_SIZE,
            "Cutting Board",
            None,
            (190, 140, 80),
            station="Cutting Board",
            action="Slice",
            sprite="Cutting.png",
        ),
        NPC(
            22 * TILE_SIZE,
            9 * TILE_SIZE,
            "Cooking Pot",
            None,
            (200, 90, 60),
            station="Cooking",
            action="Cook",
            sprite="Cooking.png",
        ),
        NPC(
            8 * TILE_SIZE,
            15 * TILE_SIZE,
            "Gift Table",
            None,
            (220, 75, 95),
            station="Gift Table",
            action="Wrap",
        ),
        NPC(
            5 * TILE_SIZE,
            15 * TILE_SIZE,
            "Advent Box",
            advent_lines,
            (245, 200, 75),
            on_done=advent_done,
            action="Open",
            sprite="Gift.png",
            marker=lambda: (get_day() if get_day else 1)
            > int(flags.get("advent_day", 0)),
        ),
        NPC(
            31 * TILE_SIZE,
            9 * TILE_SIZE,
            "Spin Dial",
            rematch_lines,
            (145, 195, 245),
            on_done=rematch_done,
            action="Spin",
        ),
    ]
    if open_shop is not None:
        npcs.append(
            NPC(
                21 * TILE_SIZE,
                4 * TILE_SIZE,
                "Snow Stall",
                lambda: [
                    "* Fresh winter seeds & warm greetings!",
                    "* Take a peek at the stall.",
                ],
                (120, 210, 240),
                on_done=open_shop,
                action="Shop",
            )
        )

    # isolated
    areas["padoru"] = {
        "world": World(
            map_data.PADORU_MAP,
            cfg.PADORU_FLOOR,
            cfg.PADORU_WALL_TOP,
            cfg.PADORU_WALL_FRONT,
            floor_tiles=("STile.png",) * 10
            + ("STile1.png", "STile2.png"),  # currently art
            wall_tile="FrostW3.png",
            wall_tiles={
                "tl": "FrostW1.png",
                "tr": "FrostW2.png",
                "l": "FrostW4.png",
                "r": "FrostW5.png",
                "b": "FrostW7.png",
            },
        ),
        "npcs": npcs,
        "enemies": [
            OverworldEnemy(14 * TILE_SIZE, 19 * TILE_SIZE, "Snow Goblin"),
            OverworldEnemy(17 * TILE_SIZE, 15 * TILE_SIZE, "Gift Slime"),
            OverworldEnemy(21 * TILE_SIZE, 16 * TILE_SIZE, "Jingle Mimic"),
            OverworldEnemy(21 * TILE_SIZE, 21 * TILE_SIZE, "Snow Goblin"),
            OverworldEnemy(31 * TILE_SIZE, 12 * TILE_SIZE, "NERO PADORU"),
        ],
        "chests": [
            Chest(17 * TILE_SIZE, 4 * TILE_SIZE, coins=35, item="Cocoa Seed"),
            Chest(14 * TILE_SIZE, 21 * TILE_SIZE, coins=50, item="Hot Cocoa"),
        ],
        "doors": [
            Portal(
                2,
                12,
                2,
                2,
                "town",
                (20, 9),
                "Cinderwick",
                col_outer=(255, 215, 100),
                col_core=(220, 90, 65),
            ),
        ],
        "spawn": (5, 12),
        "resources": [
            ResourceNode(3 * TILE_SIZE, 10 * TILE_SIZE, "Tree"),
            ResourceNode(3 * TILE_SIZE, 15 * TILE_SIZE, "Tree"),
        ],
        "plots": make_padoru_plots(),
    }
