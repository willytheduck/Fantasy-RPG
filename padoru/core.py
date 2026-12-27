from settings import TILE_SIZE
from world import World
from npc import NPC
from chest import Chest
from nodes import ResourceNode
from plot import Plot, CROPS
from items import ITEMS, INGREDIENT_META, HEAL_VERB
from recipes import RECIPES
from audio import audio
from padoru import cfg, map_data, data, boss
from padoru.portal import Portal
from stats import ENEMY_TYPE
from story import BOSSES
from enemy import OverworldEnemy


def init_flags(flags):
    flags.setdefault("padoru_talked", False)
    flags.setdefault("padoru_boss", False)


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


def install(areas, flags, toast, open_shop=None):
    if not cfg.PADORU_EVENT:
        return

    def guide_done():
        if not flags.get("padoru_talked"):
            flags["padoru_talked"] = True
            audio.play("chime")
            toast("North: kitchen, stall & garden. East: frost hall!")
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
            lambda: map_data.guide_lines(flags),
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
    ]
    if open_shop is not None:
        npcs.append(
            NPC(
                21*TILE_SIZE, 4*TILE_SIZE,
                "Snow Stall",
                lambda: ["* Fresh winter seeds & warm greetings!", "* Take a peek at the stall."],
                (120,210,240),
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
            floor_tiles=(
                "Snow.png",
                "Snow.png",
                "Snow1.png",
                "Snow.png",
            ),  # currently no art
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
            OverworldEnemy(14*TILE_SIZE, 19*TILE_SIZE, "Snow Goblin"),
            OverworldEnemy(17*TILE_SIZE, 15*TILE_SIZE, "Gift Slime"),
            OverworldEnemy(21*TILE_SIZE, 16*TILE_SIZE, "Jingle Mimic"),
            OverworldEnemy(21*TILE_SIZE, 21*TILE_SIZE, "Snow Goblin"),
            OverworldEnemy(31*TILE_SIZE, 12*TILE_SIZE, "NERO PADORU"),
        ],
        "chests": [
            Chest(17 * TILE_SIZE, 4 * TILE_SIZE, coins=35, item="Cocoa Seed"),
            Chest(14*TILE_SIZE, 21*TILE_SIZE, coins=50, item="Hot Cocoa"),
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
