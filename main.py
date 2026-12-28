import math
import pygame
import save
import story
from settings import *
from player import Player
from world import (
    World,
    TOWN_MAP,
    DUNGEON_MAP,
    FARM_MAP,
    GROTTO_MAP,
    FROST_MAP,
    FURNACE_MAP,
    MOON_MAP,
    MARS_MAP,
)
from npc import NPC
from enemy import OverworldEnemy
from chest import Chest
from door import Door
from stats import make_enemy_stats, ENEMY_TYPE
from battle import Battle
from utils import draw_shadow, shake
from ui import DialogueBox, ShopMenu, InventoryMenu, CraftMenu, LaunchMenu
from ending import EndingScreen
from audio import audio
from title import TitleScreen
from story import flags
from plot import Plot, make_farm_plots, clock_txt
from items import ownd_of_kind, has_rocket, ROCKET_PARTS
from peak.game import PeakGame
from cutting import CuttingBoardScene
from cooking import CookScene
from counter import CounterScene
from journal import JournalScene
from nodes import ResourceNode, spawn_daily
from plot import Plot, make_farm_plots, clock_txt, current_day
from space import SpaceScene
from padoru import (
    cfg as p_cfg,
    audio_fx as p_sfx,
    fx as p_fx,
    core as p_core,
    data as p_data,
)
from quests import QuestBoard, ensure as q_ensure, ready_count as q_ready

pygame.init()
audio.init()
p_sfx.reg_sfx(audio)
screen = pygame.display.set_mode((W * SCALE, H * SCALE))
pygame.display.set_caption(GAME_TITLE)
canvas = pygame.Surface((W, H))
clock = pygame.time.Clock()
ft = pygame.font.Font(None, 16)
arcade = PeakGame()

player = Player(3 * TILE_SIZE, 5 * TILE_SIZE)
dialogue = DialogueBox(ft)
shop = ShopMenu(ft, story.SHOP_STOCK)
seed_shop = ShopMenu(ft, story.SEED_STOCK, "Garden Stall", ("crop",))
p_core.reg_all()
padoru_shop = ShopMenu(ft, p_data.SEED_STOCK, "Snow Stall", ("crop",))


def open_padoru_shop():
    global active_shop
    active_shop = padoru_shop
    padoru_shop.reset()
    return "shop"


active_shop = shop
seed_sel = None
inv_menu = InventoryMenu(ft)
launch_menu = LaunchMenu(ft)
craft_menu = CraftMenu(ft)
cutting_board = CuttingBoardScene(ft)
ending = EndingScreen(ft)
title = TitleScreen(ft)
cook_scene = CookScene(ft)
counter_scene = CounterScene(ft)
journal_scene = JournalScene(ft)
space_scene = SpaceScene(ft)
quest_board = QuestBoard(ft)
snow = p_fx.SnowFX()
camera = pygame.Vector2(0, 0)
state = "title"
talking_to = None
play_time = 0.0

# battle info
battle = None
battle_enemy = None
battle_stats = None
encounter_timer = 0.0
flash = pygame.Surface((W, H), pygame.SRCALPHA)
flash.fill((255, 255, 255, 150))

# save info
defeated_enemies = []
toast_txt = ""
toast_timer = 0.0


def toast(txt):
    global toast_txt, toast_timer
    toast_txt = txt
    toast_timer = 2.0


def do_save(show=False):
    ok = save.write_save(
        player, flags, areas, current_area, defeated_enemies, play_time
    )
    if show:
        toast("Game saved." if ok else "Couldn't save the game.")


HEARTS = ("Ash Heart", "Moss Heart", "Frost Core")


def elder_done():
    if not flags["quest_accepted"]:
        flags["quest_accepted"] = True
        player.coins += 25
    elif (
        flags["boss1"]
        and flags["boss2"]
        and flags["boss3"]
        and not flags["furnace_open"]
    ):
        for h in HEARTS:
            player.inventory[h] = max(0, player.inventory.get(h, 0) - 1)
        flags["furnace_open"] = True
        toast("The furnace door in town is open!")
    elif flags["has_ember"] and not flags["finished"]:
        flags["finished"] = True
        return "ending"
    return None


def start_arcade():
    global state
    if audio.ready:
        pygame.mixer.music.stop()
    audio.music_name = None
    arcade.open(player.arcade_best)
    state = "arcade"


def finish_arcade():
    global state
    coins = arcade.coins_due
    arcade.coins_due = 0
    player.coins += coins
    player.arcade_best = max(player.arcade_best, arcade.best)
    won = []
    for score, item, n in story.ARCADE_PRIZES:
        if player.arcade_best >= score and score not in player.arcade_prizes:
            player.arcade_prizes.append(score)
            player.inventory[item] = player.inventory.get(item, 0) + n
            won.append(str(n) + " " + item)
    msg = "Arcade: +" + str(coins) + " coins"
    if won:
        msg += "  Prize: " + ", ".join(won)
    toast(msg)
    state = "town"
    do_save()


def goals_complete():
    return all(player.collected.get(n, 0) >= c for n, c in story.COLLECTOR_GOALS)


def collector_lines():
    if flags["collector_done"]:
        return [
            "* A true gatherer! The Gatherer's Plate is yours to forge.",
            "* Tell the blacksmith I sent you.",
        ]
    if goals_complete():
        return [
            "* You've gathered everything on my list. Impressive!",
            "* I'll tell the blacksmith the secret of the Gatherer's Plate.",
        ]
    lines = [
        "* I collect collectors. Show me you can really gather, and I'll share a secret armor recipe."
    ]
    parts = [
        n + " " + str(min(player.collected.get(n, 0), c)) + "/" + str(c)
        for n, c in story.COLLECTOR_GOALS
    ]
    for i in range(0, len(parts), 3):
        lines.append("* " + "   ".join(parts[i : i + 3]))
    return lines


def collector_done():
    if goals_complete() and not flags["collector_done"]:
        flags["collector_done"] = True
        toast("New recipe at the Forge: Gatherer's Plate!")
    return None


def scientist_done():
    flags["space_talked"] = True
    if not flags["rocket_built"] and has_rocket(player.inventory):
        for p in ROCKET_PARTS:
            player.inventory[p] -= 1
        flags["rocket_built"] = True
        toast("Rocket built! Double fuel chance is now 20%!")
        launch_menu.reset()
        return "launch"
    if flags["rocket_built"]:
        launch_menu.reset()
        return "launch"
    return None


def do_launch(dest):
    global state
    space_scene.open(dest, player)
    state = "space"


def shop_done():
    global active_shop
    active_shop = shop
    shop.reset()
    return "shop"


def gardener_done():
    global active_shop
    if not flags["got_seeds"]:
        flags["got_seeds"] = True
        player.inventory["Radish Seed"] = player.inventory.get("Radish Seed", 0) + 3
    active_shop = seed_shop
    seed_shop.reset()
    return "shop"


def current_seed():
    owned = ownd_of_kind(player.inventory, "seed")
    if not owned:
        return None
    return seed_sel if seed_sel in owned else owned[0]


def cycle_seed():
    global seed_sel
    owned = ownd_of_kind(player.inventory, "seed")
    if not owned:
        toast("You have no seeds. (broke boi)")
        return
    cur = current_seed()
    seed_sel = owned[(owned.index(cur) + 1) % len(owned)]
    audio.play("select")
    toast("Seed: " + seed_sel)


def scan_oil():
    if player.inventory.get("Oil Detector", 0) <= 0:
        return "You need an Oil Detector."
    pc = pygame.Vector2(player.rect().center)
    best = None
    best_d = 999999
    for r in resources:
        if not r.depleted and r.has_oil:
            d = pc.distance_to(pygame.Vector2(r.rect().center))
            if d < best_d:
                best_d = d
                best = r
    if best is None:
        return "Oil Detector: No oil rock in this area."
    tiles = max(1, int(best_d // TILE_SIZE))
    return "Oil Detector: Oil rock is ~" + str(tiles) + " tiles away!"


# areas
areas = {
    "town": {
        "world": World(
            TOWN_MAP,
            floor_tiles=("Tile.png", "Tile.png", "Tile.png", "Tile1.png", "Tile2.png"),
        ),
        "npcs": [
            NPC(
                14 * TILE_SIZE,
                8 * TILE_SIZE,
                "Elder",
                story.elder_lines,
                on_done=elder_done,
                marker=lambda: not flags["quest_accepted"]
                or (
                    flags["boss1"]
                    and flags["boss2"]
                    and flags["boss3"]
                    and not flags["furnace_open"]
                )
                or (flags["has_ember"] and not flags["finished"]),
            ),
            NPC(
                30 * TILE_SIZE,
                16 * TILE_SIZE,
                "Shopkeeper",
                story.shop_lines,
                (220, 170, 60),
                on_done=shop_done,
            ),
            NPC(
                6 * TILE_SIZE,
                8 * TILE_SIZE,
                "Workbench",
                None,
                (140, 100, 60),
                station="Workbench",
                action="Craft",
            ),
            NPC(
                10 * TILE_SIZE,
                11 * TILE_SIZE,
                "Cutting Board",
                None,
                (190, 140, 80),
                station="Cutting Board",
                action="Slice",
                sprite="Cutting.png",
            ),
            NPC(
                8 * TILE_SIZE,
                11 * TILE_SIZE,
                "Cooking Pot",
                None,
                (200, 90, 60),
                station="Cooking",
                action="Cook",
                sprite="Cooking.png",
            ),
            NPC(
                16 * TILE_SIZE,
                20 * TILE_SIZE,
                "Forge",
                None,
                (120, 120, 140),
                station="Forge",
                action="Smith",
            ),
            NPC(
                30 * TILE_SIZE,
                22 * TILE_SIZE,
                "Collector",
                collector_lines,
                (200, 120, 220),
                on_done=collector_done,
                marker=lambda: goals_complete() and not flags["collector_done"],
            ),
            NPC(
                22 * TILE_SIZE,
                22 * TILE_SIZE,
                "Arcade",
                None,
                (60, 200, 120),
                station="Arcade",
                action="Play",
            ),
            NPC(
                12 * TILE_SIZE,
                11 * TILE_SIZE,
                "Counter",
                None,
                (100, 180, 220),
                station="Counter",
                action="serve",
            ),
            NPC(
                34 * TILE_SIZE,
                9 * TILE_SIZE,
                "Scientist",
                lambda: story.scientist_lines(player),
                (230, 230, 245),
                on_done=scientist_done,
                marker=lambda: (not flags["space_talked"])
                or (not flags["rocket_built"] and has_rocket(player.inventory)),
            ),
            NPC(
                36 * TILE_SIZE,
                8 * TILE_SIZE,
                "Spaceship",
                None,
                (170, 180, 195),
                station="Spaceship",
                action="Launch",
                size=32,
            ),
        ],
        "plots": [],
        "enemies": [],
        "chests": [],
        "doors": [
            Door(
                47,
                14,
                2,
                2,
                "dungeon",
                (5, 16),
                "Hollow Cave",
                lock_flag="quest_accepted",
                lock_lines=[
                    "* A dark cave mouth yawns in front of you.",
                    "* Maybe you should talk to the Elder first.",
                ],
                bounce=(-24, 0),
            ),
            Door(1, 14, 2, 2, "farm", (25, 9), "Farm"),
            Door(
                24,
                1,
                2,
                2,
                "grotto",
                (5, 16),
                "Mossy Grotto",
                lock_flag="boss1",
                lock_lines=[
                    "* Damp air drifts out of a mossy crack in the wall.",
                    "* Maybe you should talk to the Elder first.",
                ],
                bounce=(0, 24),
            ),
            Door(
                24,
                27,
                2,
                2,
                "frost",
                (5, 16),
                "Frost Mine",
                lock_flag="boss2",
                lock_lines=[
                    "* A cold wind whistles out of an old mine shaft.",
                    "* Maybe you should talk to the Elder first.",
                ],
                bounce=(0, -24),
            ),
            Door(
                40,
                27,
                2,
                2,
                "furnace",
                (5, 16),
                "Keep Furnace",
                lock_flag="furnace_open",
                lock_lines=[
                    "* A heavy iron door. It's cold to the touch",
                    "* Maybe the Elder knows how to open it.",
                ],
                bounce=(0, -24),
            ),
        ],
        "spawn": (3, 5),
        "resources": [
            ResourceNode(5 * TILE_SIZE, 10 * TILE_SIZE, "Tree"),
            ResourceNode(6 * TILE_SIZE, 12 * TILE_SIZE, "Tree"),
            ResourceNode(12 * TILE_SIZE, 15 * TILE_SIZE, "Rock"),
        ],
    },
    "dungeon": {
        "world": World(
            DUNGEON_MAP,
            DUNGEON_FLOOR,
            DUNGEON_WALL_TOP,
            DUNGEON_WALL_FRONT,
            floor_tiles=("Dungeon1.png",),
            edge_floors=("Dungeon.png", "Dungeon2.png"),
            wall_tile="DungeonW3.png",
            wall_tiles={
                "tl": "DungeonW1.png",
                "tr": "DungeonW2.png",
                "l": "DungeonW4.png",
                "r": "DungeonW5.png",
                "b": "DungeonW7.png",
            },
        ),
        "npcs": [],
        "enemies": [
            OverworldEnemy(20 * TILE_SIZE, 6 * TILE_SIZE, "Glowmoth"),
            OverworldEnemy(23 * TILE_SIZE, 10 * TILE_SIZE, "Mossling"),
            OverworldEnemy(19 * TILE_SIZE, 27 * TILE_SIZE, "Glowmoth"),
            OverworldEnemy(23 * TILE_SIZE, 24 * TILE_SIZE, "Mossling"),
            OverworldEnemy(36 * TILE_SIZE, 14 * TILE_SIZE, "Glowmoth"),
            OverworldEnemy(35 * TILE_SIZE, 18 * TILE_SIZE, "Mossling"),
            OverworldEnemy(40 * TILE_SIZE, 19 * TILE_SIZE, "Dusty Knight"),
            OverworldEnemy(39 * TILE_SIZE, 4 * TILE_SIZE, "Dusty Knight"),
            OverworldEnemy(41 * TILE_SIZE, 28 * TILE_SIZE, "Warden of Ash"),
        ],
        "chests": [
            Chest(8 * TILE_SIZE, 14 * TILE_SIZE, item="Star-berry Tea"),
            Chest(17 * TILE_SIZE, 10 * TILE_SIZE, coins=15),
            Chest(25 * TILE_SIZE, 23 * TILE_SIZE, coins=10, item="Star-berry Tea"),
            Chest(43 * TILE_SIZE, 3 * TILE_SIZE, coins=30, item="Patchwork Cloak"),
        ],
        "doors": [
            Door(2, 16, 2, 2, "town", (45, 14), "Cinderwick"),
        ],
        "spawn": (5, 16),
        "resources": [
            ResourceNode(8 * TILE_SIZE, 18 * TILE_SIZE, "Copper Ore"),
            ResourceNode(5 * TILE_SIZE, 14 * TILE_SIZE, "Copper Ore"),
            ResourceNode(22 * TILE_SIZE, 9 * TILE_SIZE, "Copper Ore"),
            ResourceNode(21 * TILE_SIZE, 26 * TILE_SIZE, "Copper Ore"),
            ResourceNode(38 * TILE_SIZE, 6 * TILE_SIZE, "Copper Ore"),
            ResourceNode(42 * TILE_SIZE, 6 * TILE_SIZE, "Copper Ore"),
        ],
        "plots": [],
    },
    "farm": {
        "world": World(FARM_MAP, floor_tiles=("Tile.png", "Tile.png", "Tile1.png")),
        "npcs": [
            NPC(
                22 * TILE_SIZE,
                6 * TILE_SIZE,
                "Gardener",
                story.gardener_lines,
                (120, 200, 120),
                on_done=gardener_done,
            ),
        ],
        "enemies": [],
        "chests": [],
        "doors": [
            Door(27, 9, 2, 2, "town", (4, 14), "Cinderwick"),
        ],
        "spawn": (25, 9),
        "resources": [
            ResourceNode(3 * TILE_SIZE, 14 * TILE_SIZE, "Tree"),
            ResourceNode(4 * TILE_SIZE, 16 * TILE_SIZE, "Tree"),
        ],
        "plots": make_farm_plots(),
    },
    "grotto": {
        "world": World(GROTTO_MAP, GROTTO_FLOOR, GROTTO_WALL_TOP, GROTTO_WALL_FRONT),
        "npcs": [],
        "enemies": [
            OverworldEnemy(16 * TILE_SIZE, 6 * TILE_SIZE, "Sporeling"),
            OverworldEnemy(21 * TILE_SIZE, 4 * TILE_SIZE, "Sporeling"),
            OverworldEnemy(16 * TILE_SIZE, 30 * TILE_SIZE, "Vine Snapper"),
            OverworldEnemy(21 * TILE_SIZE, 28 * TILE_SIZE, "Sporeling"),
            OverworldEnemy(29 * TILE_SIZE, 15 * TILE_SIZE, "Vine Snapper"),
            OverworldEnemy(32 * TILE_SIZE, 20 * TILE_SIZE, "Sporeling"),
            OverworldEnemy(41 * TILE_SIZE, 6 * TILE_SIZE, "Vine Snapper"),
            OverworldEnemy(44 * TILE_SIZE, 8 * TILE_SIZE, "Vine Snapper"),
            OverworldEnemy(42 * TILE_SIZE, 28 * TILE_SIZE, "Mosswood Matron"),
        ],
        "chests": [
            Chest(22 * TILE_SIZE, 4 * TILE_SIZE, coins=29, item="Star-berry Tea"),
            Chest(22 * TILE_SIZE, 30 * TILE_SIZE, coins=15, item="Iron Ore"),
            Chest(44 * TILE_SIZE, 9 * TILE_SIZE, coins=40, item="Iron Ore"),
            Chest(32 * TILE_SIZE, 15 * TILE_SIZE, coins=10, item="Carrot Stew"),
        ],
        "doors": [Door(2, 16, 2, 2, "town", (24, 4), "Cinderwich")],
        "spawn": (5, 16),
        "resources": [
            ResourceNode(15 * TILE_SIZE, 8 * TILE_SIZE, "Iron Ore"),
            ResourceNode(15 * TILE_SIZE, 28 * TILE_SIZE, "Iron Ore"),
            ResourceNode(27 * TILE_SIZE, 20 * TILE_SIZE, "Iron Ore"),
            ResourceNode(40 * TILE_SIZE, 7 * TILE_SIZE, "Iron Ore"),
            ResourceNode(44 * TILE_SIZE, 5 * TILE_SIZE, "Iron Ore"),
        ],
        "plots": [],
    },
    "frost": {
        "world": World(FROST_MAP, FROST_FLOOR, FROST_WALL_TOP, FROST_WALL_FRONT),
        "npcs": [],
        "enemies": [
            OverworldEnemy(15 * TILE_SIZE, 14 * TILE_SIZE, "Frost Wisp"),
            OverworldEnemy(19 * TILE_SIZE, 15 * TILE_SIZE, "Frost Wisp"),
            OverworldEnemy(28 * TILE_SIZE, 7 * TILE_SIZE, "Icicle Knight"),
            OverworldEnemy(26 * TILE_SIZE, 9 * TILE_SIZE, "Frost Wisp"),
            OverworldEnemy(28 * TILE_SIZE, 28 * TILE_SIZE, "Icicle Knight"),
            OverworldEnemy(30 * TILE_SIZE, 26 * TILE_SIZE, "Frost Wisp"),
            OverworldEnemy(41 * TILE_SIZE, 5 * TILE_SIZE, "Icicle Knight"),
            OverworldEnemy(41 * TILE_SIZE, 29 * TILE_SIZE, "Icicle Knight"),
            OverworldEnemy(44 * TILE_SIZE, 30 * TILE_SIZE, "Frost Wisp"),
            OverworldEnemy(42 * TILE_SIZE, 17 * TILE_SIZE, "Frostbound Colossus"),
        ],
        "chests": [
            Chest(31 * TILE_SIZE, 5 * TILE_SIZE, coins=30, item="Silver Ore"),
            Chest(31 * TILE_SIZE, 30 * TILE_SIZE, coins=30, item="Corn Pie"),
            Chest(44 * TILE_SIZE, 3 * TILE_SIZE, coins=50, item="Silver Ore"),
            Chest(44 * TILE_SIZE, 31 * TILE_SIZE, coins=40, item="Iron Ore"),
        ],
        "doors": [Door(2, 16, 2, 2, "town", (24, 25), "Cinderwich")],
        "spawn": (5, 16),
        "resources": [
            ResourceNode(20 * TILE_SIZE, 19 * TILE_SIZE, "Iron Ore"),
            ResourceNode(14 * TILE_SIZE, 13 * TILE_SIZE, "Iron Ore"),
            ResourceNode(26 * TILE_SIZE, 6 * TILE_SIZE, "Silver Ore"),
            ResourceNode(26 * TILE_SIZE, 27 * TILE_SIZE, "Silver Ore"),
            ResourceNode(39 * TILE_SIZE, 4 * TILE_SIZE, "Silver Ore"),
            ResourceNode(43 * TILE_SIZE, 7 * TILE_SIZE, "Silver Ore"),
            ResourceNode(39 * TILE_SIZE, 28 * TILE_SIZE, "Silver Ore"),
            ResourceNode(43 * TILE_SIZE, 30 * TILE_SIZE, "Silver Ore"),
        ],
        "plots": [],
    },
    "furnace": {
        "world": World(
            FURNACE_MAP, FURNACE_FLOOR, FURNACE_WALL_TOP, FURNACE_WALL_FRONT
        ),
        "npcs": [],
        "enemies": [OverworldEnemy(28 * TILE_SIZE, 15 * TILE_SIZE, "The Hush")],
        "chests": [Chest(8 * TILE_SIZE, 14 * TILE_SIZE, coins=40, item="Corn Pie")],
        "doors": [Door(2, 16, 2, 2, "town", (40, 25), "Cinderwich")],
        "spawn": (5, 16),
        "resources": [],
        "plots": [],
    },
    "moon": {
        "world": World(MOON_MAP, MOON_FLOOR, MOON_WALL_TOP, MOON_WALL_FRONT),
        "npcs": [],
        "enemies": [
            OverworldEnemy(16 * TILE_SIZE, 8 * TILE_SIZE, "Crater Hopper"),
            OverworldEnemy(21 * TILE_SIZE, 7 * TILE_SIZE, "Crater Hopper"),
            OverworldEnemy(16 * TILE_SIZE, 23 * TILE_SIZE, "Crater Hopper"),
            OverworldEnemy(21 * TILE_SIZE, 24 * TILE_SIZE, "Crater Hopper"),
            OverworldEnemy(30 * TILE_SIZE, 15 * TILE_SIZE, "Crater Hopper"),
            OverworldEnemy(34 * TILE_SIZE, 19 * TILE_SIZE, "Crater Hopper"),
            OverworldEnemy(43 * TILE_SIZE, 16 * TILE_SIZE, "Lunar Titan"),
        ],
        "chests": [
            Chest(22 * TILE_SIZE, 11 * TILE_SIZE, coins=60, item="Lunar Ore"),
            Chest(15 * TILE_SIZE, 23 * TILE_SIZE, coins=50, item="Rocket Fuel"),
        ],
        "doors": [Door(2, 16, 2, 2, "town", (35, 11), "Return to Earth")],
        "spawn": (5, 16),
        "resources": [
            ResourceNode(7 * TILE_SIZE, 15 * TILE_SIZE, "Lunar Ore", has_oil=True),
            ResourceNode(7 * TILE_SIZE, 19 * TILE_SIZE, "Lunar Ore"),
            ResourceNode(15 * TILE_SIZE, 10 * TILE_SIZE, "Lunar Ore", has_oil=True),
            ResourceNode(22 * TILE_SIZE, 6 * TILE_SIZE, "Lunar Ore"),
            ResourceNode(15 * TILE_SIZE, 27 * TILE_SIZE, "Lunar Ore", has_oil=True),
            ResourceNode(22 * TILE_SIZE, 28 * TILE_SIZE, "Lunar Ore"),
        ],
        "plots": [],
    },
    "mars": {
        "world": World(MARS_MAP, MARS_FLOOR, MARS_WALL_TOP, MARS_WALL_FRONT),
        "npcs": [],
        "enemies": [
            OverworldEnemy(16 * TILE_SIZE, 18 * TILE_SIZE, "Red Stalker"),
            OverworldEnemy(20 * TILE_SIZE, 14 * TILE_SIZE, "Red Stalker"),
            OverworldEnemy(28 * TILE_SIZE, 6 * TILE_SIZE, "Red Stalker"),
            OverworldEnemy(32 * TILE_SIZE, 9 * TILE_SIZE, "Red Stalker"),
            OverworldEnemy(28 * TILE_SIZE, 29 * TILE_SIZE, "Red Stalker"),
            OverworldEnemy(32 * TILE_SIZE, 25 * TILE_SIZE, "Red Stalker"),
            OverworldEnemy(44 * TILE_SIZE, 16 * TILE_SIZE, "Mars Overlord"),
        ],
        "chests": [
            Chest(33 * TILE_SIZE, 10 * TILE_SIZE, coins=90, item="Martian Ore"),
            Chest(27 * TILE_SIZE, 30 * TILE_SIZE, coins=75, item="Rocket Fuel"),
        ],
        "doors": [Door(2, 16, 2, 2, "town", (35, 11), "Return to Earth")],
        "spawn": (5, 16),
        "resources": [
            ResourceNode(7 * TILE_SIZE, 15 * TILE_SIZE, "Martian Ore", has_oil=True),
            ResourceNode(7 * TILE_SIZE, 19 * TILE_SIZE, "Martian Ore"),
            ResourceNode(27 * TILE_SIZE, 9 * TILE_SIZE, "Martian Ore", has_oil=True),
            ResourceNode(33 * TILE_SIZE, 5 * TILE_SIZE, "Martian Ore"),
            ResourceNode(27 * TILE_SIZE, 25 * TILE_SIZE, "Martian Ore", has_oil=True),
            ResourceNode(33 * TILE_SIZE, 29 * TILE_SIZE, "Martian Ore"),
        ],
        "plots": [],
    },
}
if p_cfg.PADORU_EVENT:
    p_core.init_flags(flags)
    p_core.install(
        areas, flags, toast, open_padoru_shop, player, lambda: current_day(play_time)
    )
BASE_ENEMIES = {
    name: [(int(e.pos.x), int(e.pos.y), e.kind) for e in area["enemies"]]
    for name, area in areas.items()
}


def respawn_mobs():
    defeated_enemies[:] = [
        [a, x, y]
        for a, x, y in defeated_enemies
        if any(
            bx == x and by == y and ENEMY_TYPE[k].get("boss")
            for bx, by, k in BASE_ENEMIES.get(a, [])
        )
    ]
    for name, rows in BASE_ENEMIES.items():
        cur = areas[name]["enemies"]
        pos_set = {(int(e.pos.x), int(e.pos.y)) for e in cur}
        for x, y, kind in rows:
            if ENEMY_TYPE[kind].get("boss"):
                continue
            if (x, y) not in pos_set:
                cur.append(OverworldEnemy(x, y, kind))


def trigger_rebirth():
    global play_time
    player.reset_reb()
    for k in flags:
        flags[k] = False
    defeated_enemies.clear()
    play_time = 0.0
    for name, area in areas.items():
        for ch in area["chests"]:
            ch.opened = False
        for p in area["plots"]:
            p.state = "empty"
            p.seed = None
            p.planted_at = 0.0
            p.watered = False
            p.fert = False
        area["resources"] = [n for n in area["resources"] if not n.daily]
        for n in area["resources"]:
            n.depleted = False
            n.respawn_left = 0.0
            n.hp = n.max_hp
        area["enemies"] = [
            OverworldEnemy(x, y, k) for x, y, k in BASE_ENEMIES.get(name, [])
        ]
    enter_area("town")
    do_save()
    toast("REBIRTH #" + str(player.reb) + "! Farm/Mine faster + Hand-mine ores! (wow)")


current_area = "town"
world = areas["town"]["world"]
npcs = areas["town"]["npcs"]
enemies = areas["town"]["enemies"]
chests = areas["town"]["chests"]
doors = areas["town"]["doors"]
resources = areas["town"]["resources"]
plots = areas["town"]["plots"]


def enter_area(name, spawn=None):
    global current_area, world, npcs, enemies, chests, doors, resources, plots
    area = areas[name]
    current_area = name
    world = area["world"]
    npcs = area["npcs"]
    enemies = area["enemies"]
    chests = area["chests"]
    doors = area["doors"]
    resources = area["resources"]
    plots = area["plots"]
    sx, sy = spawn if spawn else area["spawn"]
    player.pos = pygame.Vector2(sx * TILE_SIZE, sy * TILE_SIZE)
    if name == "town" and player.stats.hp < player.stats.max_hp:
        player.stats.hp = player.stats.max_hp
        toast("Cinderwick's warmth restores your HP.")


def find_nearby():
    zone = player.rect().inflate(16, 16)
    pc = pygame.Vector2(player.rect().center)
    best = None
    best_d = 9999
    for thing in npcs + chests + resources + plots:
        if isinstance(thing, Chest) and thing.opened:
            continue
        if isinstance(thing, ResourceNode) and thing.depleted:
            continue
        if zone.colliderect(thing.rect()):
            d = pc.distance_to(pygame.Vector2(thing.rect().center))
            if d < best_d:
                best = thing
                best_d = d
    return best


running = True
while running:
    dt = clock.tick(FPS) / 1000
    if state not in ("ending", "title"):
        play_time += dt
        day = current_day(play_time)
        if day > player.last_day:
            player.last_day = day
            spawn_daily(areas, current_area, player.rect())
            respawn_mobs()
            q_ensure(player, day, p_cfg.PADORU_EVENT)
            toast("Day " + str(day) + ": New trees & rocks sprouted!")
        for a_name, a in areas.items():
            pr = player.rect() if a_name == current_area else None
            for r in a["resources"]:
                r.update(dt, pr)
    if toast_timer > 0:
        toast_timer -= dt
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if state == "cutting_board":
            cutting_board.handle_event(event, screen.get_size())
            continue
        if state == "cooking":
            cook_scene.handle_event(event, screen.get_size())
            continue
        if state == "counter":
            counter_scene.handle_event(event, screen.get_size())
            continue
        if event.type == pygame.KEYDOWN:
            if state == "title":
                result = title.handle_key(event.key)
                if result == "start":
                    state = "town"
                    q_ensure(player, current_day(play_time), p_cfg.PADORU_EVENT)
                elif result == "continue":
                    data = save.read_save()
                    loaded = False
                    if data:
                        try:
                            area_name, pos, play_time = save.apply_save(
                                data, player, flags, areas, defeated_enemies
                            )
                            if area_name not in areas:
                                area_name = "town"
                                pos = (3 * TILE_SIZE, 5 * TILE_SIZE)
                            enter_area(area_name)
                            q_ensure(player, current_day(play_time), p_cfg.PADORU_EVENT)
                            player.pos = pygame.Vector2(pos[0], pos[1])
                            loaded = True
                        except (KeyError, TypeError, ValueError):
                            loaded = False
                    state = "town"
                    toast(
                        "Game loaded."
                        if loaded
                        else "Save file unreadable, starting fresh.."
                    )
                elif result == "quit":
                    running = False
            elif state == "town":
                if event.key == pygame.K_e:
                    thing = find_nearby()
                    if thing and isinstance(thing, Plot):
                        ok, msg = thing.interact(player, current_seed(), play_time)
                        audio.play("hit" if ok else "deny")
                        if msg:
                            toast(msg)
                    elif thing and isinstance(thing, ResourceNode):
                        ok, msg = thing.hit(player)
                        audio.play("hit" if ok else "deny")
                        if msg:
                            toast(msg)
                    elif thing:
                        if isinstance(thing, NPC) and thing.station == "Arcade":
                            start_arcade()
                        elif (
                            isinstance(thing, NPC) and thing.station == "Cutting Board"
                        ):
                            cutting_board.open(player)
                            state = "cutting_board"
                        elif isinstance(thing, NPC) and thing.station == "Cooking":
                            cook_scene.open(player)
                            state = "cooking"
                        elif isinstance(thing, NPC) and thing.station == "Counter":
                            counter_scene.open(player)
                            state = "counter"
                        elif isinstance(thing, NPC) and thing.station == "Spaceship":
                            if not flags["rocket_built"]:
                                toast(
                                    "Talk to the Scientist to build the rocket first!"
                                )
                                audio.play("deny")
                            else:
                                launch_menu.reset()
                                state = "launch"
                        elif isinstance(thing, NPC) and thing.station:
                            craft_menu.open(thing.station)
                            state = "craft"
                        else:
                            talking_to = thing
                            if isinstance(thing, Chest):
                                dialogue.start("Chest", thing.open(player))
                                audio.play("chest")
                            else:
                                dialogue.start(thing.name, thing.get_lines())
                            state = "dialogue"
                elif event.key == pygame.K_i:
                    inv_menu.reset()
                    state = "inventory"
                elif event.key == pygame.K_j:
                    journal_scene.open(player)
                    state = "journal"
                elif event.key == pygame.K_q:
                    quest_board.open(player, current_day(play_time), p_cfg.PADORU_EVENT)
                    state = "quests"
                elif event.key == pygame.K_F5:
                    do_save(True)
                elif event.key == pygame.K_r:
                    cycle_seed()
                elif event.key == pygame.K_f:
                    toast(scan_oil())
                    audio.play(
                        "confirm"
                        if player.inventory.get("Oil Detector", 0) > 0
                        else "deny"
                    )
                elif DEBUG and p_cfg.PADORU_EVENT and event.key == pygame.K_4:
                    enter_area("padoru", (27, 12))  # for testing
                    toast("DEBUG: Boss Arena!")
                elif DEBUG and event.key == pygame.K_5:
                    player.stats.heal(999)
                elif DEBUG and event.key == pygame.K_6:
                    for t in (
                        "Wooden Axe",
                        "Wooden Hoe",
                        "Wooden Pickaxe",
                        "Watering Can",
                    ):
                        player.inventory[t] = 1
                elif DEBUG and event.key == pygame.K_7:
                    player.inventory["Wood"] = player.inventory.get("Wood", 0) + 10
                elif DEBUG and event.key == pygame.K_8:
                    play_time += DAY_LEN  # skip a day
                elif DEBUG and event.key == pygame.K_9:
                    for s in ("Radish Seed", "Carrot Seed", "Corn Seed"):
                        player.inventory[s] = player.inventory.get(s, 0) + 5
                elif DEBUG and event.key == pygame.K_0:
                    for c in ("Radish", "Carrot", "Corn"):
                        player.inventory[c] = player.inventory.get(c, 0) + 5
                elif DEBUG and event.key == pygame.K_1:
                    for n in ("Copper Ore", "Iron Ore", "Silver Ore", "Wood"):
                        player.inventory[n] = player.inventory.get(n, 0) + 10
                elif DEBUG and event.key == pygame.K_2:
                    for n, c in story.COLLECTOR_GOALS:
                        player.collected[n] = c
                elif DEBUG and event.key == pygame.K_3:
                    for k in ("boss1", "boss2", "boss3"):
                        flags[k] = True
                    for h in HEARTS:
                        player.inventory[h] = 1
                elif DEBUG and event.key == pygame.K_F1:
                    for n, c in (
                        ("Silver Sword", 1),
                        ("Silver Armor", 1),
                        ("Gatherer's Plate", 1),
                        ("Corn Pie", 6),
                    ):
                        player.inventory[n] = player.inventory.get(n, 0) + c
                elif DEBUG and event.key == pygame.K_F2:
                    for n in (
                        "Sunberry",
                        "Sour Lemon",
                        "Ember Pepper",
                        "Nightcap Shroom",
                        "Bitter Root",
                    ):
                        player.inventory[n] = player.inventory.get(n, 0) + 5
                    for s in (
                        "Sunberry Seed",
                        "Lemon Seed",
                        "Pepper Seed",
                        "Nightcap Spore",
                        "Bitter Seed",
                    ):
                        player.inventory[s] = player.inventory.get(s, 0) + 3
                elif DEBUG and event.key == pygame.K_F3:
                    for p in ("Thruster", "Hull Plate", "Control Chip"):
                        player.inventory[p] = player.inventory.get(p, 0) + 1
                elif DEBUG and event.key == pygame.K_F4:
                    player.inventory["Rocket Fuel"] = (
                        player.inventory.get("Rocket Fuel", 0) + 100
                    )
                    toast("DEBUG: +100 Rocket Fuel")
                elif DEBUG and event.key == pygame.K_F6:
                    for n in ("Lunar Ore", "Martian Ore", "Silver Ore"):
                        player.inventory[n] = player.inventory.get(n, 0) + 10
                    toast("DEBUG: +10 Space Ores (check Forge!!)")
                elif DEBUG and p_cfg.PADORU_EVENT and event.key == pygame.K_F7:
                    enter_area("padoru")
                    toast("DEBUG: Padoru Dimension!")
                elif DEBUG and p_cfg.PADORU_EVENT and event.key == pygame.K_F8:
                    for n in (
                        "Cocoa Seed",
                        "Mint Seed",
                        "Frost Berry Seed",
                        "Sugar Cane Seed",
                    ):
                        player.inventory[n] = player.inventory.get(n, 0) + 3
                    for n in ("Cocoa Bean", "Mint Leaf", "Frost Berry", "Sugar Cane"):
                        player.inventory[n] = player.inventory.get(n, 0) + 4
                    player.inventory["Gift Wrap"] = (
                        player.inventory.get("Gift Wrap", 0) + 10
                    )
                    toast("DEBUG: +Winter seeds & ingredient")
            elif state == "dialogue":
                if event.key == pygame.K_e:
                    dialogue.advance()
                    if not dialogue.active:
                        nxt = (
                            talking_to.on_done()
                            if talking_to and talking_to.on_done
                            else None
                        )
                        if nxt == "ending":
                            ending.start(player, play_time)
                        state = nxt or "town"
                        do_save()
            elif state == "shop":
                if event.key in (pygame.K_w, pygame.K_UP):
                    active_shop.move(-1, player)
                elif event.key in (pygame.K_s, pygame.K_DOWN):
                    active_shop.move(1, player)
                elif event.key in (
                    pygame.K_a,
                    pygame.K_LEFT,
                    pygame.K_d,
                    pygame.K_RIGHT,
                ):
                    active_shop.switch_mode()
                elif event.key in (pygame.K_e, pygame.K_RETURN):
                    active_shop.act(player)
                elif event.key in (pygame.K_q, pygame.K_ESCAPE):
                    state = "town"
                    do_save()
            elif state == "craft":
                if event.key in (pygame.K_w, pygame.K_UP):
                    craft_menu.move(-1)
                elif event.key in (pygame.K_s, pygame.K_DOWN):
                    craft_menu.move(1)
                elif event.key in (pygame.K_e, pygame.K_RETURN):
                    craft_menu.make(player)
                elif event.key in (pygame.K_q, pygame.K_ESCAPE):
                    state = "town"
                    do_save()
            elif state == "launch":
                if event.key in (pygame.K_w, pygame.K_UP):
                    launch_menu.move(-1)
                elif event.key in (pygame.K_s, pygame.K_DOWN):
                    launch_menu.move(1)
                elif event.key in (pygame.K_e, pygame.K_RETURN):
                    dest = launch_menu.launch(player)
                    if dest:
                        do_launch(dest)
                elif event.key in (pygame.K_q, pygame.K_ESCAPE):
                    state = "town"
            elif state == "space":
                space_scene.handle_key(event.key)
            elif state == "inventory":
                if event.key in (pygame.K_w, pygame.K_UP):
                    inv_menu.move(-1, player)
                elif event.key in (pygame.K_s, pygame.K_DOWN):
                    inv_menu.move(1, player)
                elif event.key in (pygame.K_e, pygame.K_RETURN):
                    inv_menu.use(player, scan_oil)
                elif event.key in (pygame.K_a, pygame.K_LEFT):
                    inv_menu.switch_tab(-1)
                elif event.key in (pygame.K_d, pygame.K_RIGHT):
                    inv_menu.switch_tab(1)
                elif event.key in (pygame.K_q, pygame.K_i, pygame.K_ESCAPE):
                    state = "town"
                    do_save()
            elif state == "journal":
                if journal_scene.handle_key(event.key):
                    state = "town"
            elif state == "quests":
                if quest_board.handle_key(
                    event.key, player, current_day(play_time), p_cfg.PADORU_EVENT
                ):
                    state = "town"
                    do_save()
            elif state == "combat":
                battle.handle_key(event.key)
                if DEBUG and event.key == pygame.K_F9:
                    battle.chill = 3
                    battle.earworm = 3
                    battle.od = 100
                    toast("DEBUG: CHILL+EARWORM+100 OD")
            elif state == "arcade":
                arcade.handle_key(event.key)
            elif state == "ending":
                if ending.ready():
                    if event.key == pygame.K_e:
                        state = "town"
                    elif event.key == pygame.K_q:
                        running = False
    if state == "combat" and battle.result:
        res = battle.result
        story_lines = None
        if res == "win":
            enemies.remove(battle_enemy)
            defeated_enemies.append(
                [current_area, int(battle_enemy.pos.x), int(battle_enemy.pos.y)]
            )
            if battle_stats.boss:
                info = story.BOSSES.get(battle_stats.name)
                if info:
                    flags[info["flag"]] = True
                    drop = info.get("drop")
                    if drop:
                        player.inventory[drop] = player.inventory.get(drop, 0) + 1
                    story_lines = info["lines"]
                do_save()
            do_save()
        elif res == "flee":
            battle_enemy.cooldown = 2.5
        elif res == "lose":
            player.stats.hp = player.stats.max_hp
            battle_enemy.cooldown = 2.5
            enter_area("town")
        battle = None
        battle_enemy = None
        state = "town"
        if story_lines:
            talking_to = None
            dialogue.start("Ember", story_lines)
            state = "dialogue"

    keys = pygame.key.get_pressed()
    canvas.fill(BG_COLOR)
    # upd
    if state == "town":
        solids = [r for r in resources if not r.depleted]
        player.update(keys, dt, world, npcs + chests + solids)
        if p_cfg.PADORU_EVENT:
            snow.update(dt, current_area)
        # doors
        for d in doors:
            if player.rect().colliderect(d.rect()):
                if d.locked():
                    player.pos += pygame.Vector2(d.bounce)
                    talking_to = d
                    dialogue.start(d.label, d.lock_lines)
                    state = "dialogue"
                else:
                    audio.play("portal" if p_core.is_portal(d) else "door")
                    enter_area(d.target, d.spawn)
                    do_save()
                break
    if state == "town":
        for e in enemies:
            e.update(dt)
        for e in enemies:
            if e.can_trigger() and player.rect().colliderect(e.rect()):
                battle_enemy = e
                battle_stats = make_enemy_stats(e.kind, player)
                encounter_timer = 0.7
                audio.play("encounter")
                state = "encounter"
                break
    elif state == "dialogue":
        dialogue.update(dt)
    elif state == "encounter":
        encounter_timer -= dt
        if encounter_timer <= 0:
            battle = Battle(ft, player, battle_stats, battle_enemy.sprite)
            state = "combat"
    elif state == "combat":
        battle.update(dt)
    elif state == "arcade":
        arcade.update(keys)
        arcade.draw()
        if arcade.done:
            finish_arcade()
    elif state == "ending":
        ending.update(dt)
    elif state == "title":
        title.update(dt)
    elif state == "cutting_board":
        cutting_board.update(dt)
        if cutting_board.done:
            if cutting_board.toast_msg:
                toast(cutting_board.toast_msg)
            state = "town"
            do_save()
    elif state == "cooking":
        cook_scene.update(dt)
        if cook_scene.done:
            state = "town"
            do_save()
    elif state == "counter":
        counter_scene.update(dt)
        if counter_scene.done:
            state = "town"
            do_save()
    elif state == "space":
        space_scene.update(dt, keys)
        if space_scene.done:
            state = "town"
            if space_scene.outcome == "win" and space_scene.dest == "hole":
                trigger_rebirth()
            else:
                if space_scene.outcome == "win":
                    if space_scene.dest == "moon":
                        flags["moon_unlocked"] = True
                        enter_area("moon")
                        toast(
                            "Landed on Moon! +"
                            + str(space_scene.bonus_coins)
                            + "c +"
                            + str(space_scene.bonus_fuel)
                            + " Fuel"
                        )
                    elif space_scene.dest == "mars":
                        flags["moon_unlocked"] = True
                        flags["mars_unlocked"] = True
                        enter_area("mars")
                        toast(
                            "Landed on Mars! +"
                            + str(space_scene.bonus_coins)
                            + "c +"
                            + str(space_scene.bonus_fuel)
                            + " Fuel"
                        )
                    elif space_scene.dest == "endless":
                        toast(
                            "Endless: "
                            + str(int(space_scene.dist))
                            + "m! (Best "
                            + str(player.space_best)
                            + "m)"
                        )
                else:
                    toast("Returned safely to Cinderwick.")
                do_save()
    # music
    if state == "title":
        audio.music("title")
    elif state == "combat":
        audio.music("boss" if battle_stats.boss else "battle")
    elif state == "ending":
        audio.music("ending")
    elif state == "space":
        audio.music(
            "boss"
            if (space_scene.dest == "hole" or space_scene.hole_passed)
            else "battle"
        )
    elif state != "encounter":
        audio.music(p_core.pick_music(current_area))
    # draw
    if state in (
        "town",
        "dialogue",
        "shop",
        "encounter",
        "inventory",
        "craft",
        "journal",
        "launch",
        "quests",
    ):
        # camera follow player
        camera.x = player.pos.x + player.size / 2 - W / 2
        camera.y = player.pos.y + player.size / 2 - H / 2
        camera.x = max(0, min(camera.x, world.width - W))
        camera.y = max(0, min(camera.y, world.height - H))
        world.draw_floor(canvas, camera)
        for d in doors:
            d.draw(canvas, camera)
        for p in plots:
            p.draw(canvas, camera, play_time, player.farm_mult())
        # shadows
        draw_shadow(canvas, camera, player.rect())
        for npc in npcs:
            draw_shadow(canvas, camera, npc.rect())
        for e in enemies:
            draw_shadow(canvas, camera, e.rect())
        for ch in chests:
            draw_shadow(canvas, camera, ch.rect())
        for r in resources:
            if not r.depleted:
                draw_shadow(canvas, camera, r.rect())
        # depth sort
        items = world.wall_items(canvas, camera)
        items.append((player.rect().bottom, lambda: player.draw(canvas, camera)))
        for npc in npcs:
            items.append((npc.rect().bottom, lambda n=npc: n.draw(canvas, camera)))
        for e in enemies:
            items.append((e.rect().bottom, lambda en=e: en.draw(canvas, camera)))
        for ch in chests:
            items.append((ch.rect().bottom, lambda c=ch: c.draw(canvas, camera)))
        for r in resources:
            if not r.depleted:
                items.append((r.rect().bottom, lambda n=r: n.draw(canvas, camera)))
        items.sort(key=lambda item: item[0])
        for _, draw in items:
            draw()
        if p_cfg.PADORU_EVENT:
            snow.draw(canvas, current_area)
        if p_cfg.PADORU_EVENT:
            p_fx.draw_lights(canvas, current_area)
        if state == "town":
            near = find_nearby()
            # bobbing "!"
            for n in npcs:
                if n is not near and n.marker and n.marker():
                    bob = int(math.sin(pygame.time.get_ticks() / 200) * 2)
                    mk = ft.render("!", False, DIALOGUE_NC)
                    mx = int(n.pos.x - camera.x + n.size / 2 - mk.get_width() / 2)
                    my = int(n.pos.y - camera.y - 12 + bob)
                    canvas.blit(mk, (mx, my))
            # [E] talk
            if near:
                if isinstance(near, Plot):
                    label = near.action_label(
                        play_time, current_seed(), player.farm_mult()
                    )
                elif isinstance(near, Chest):
                    label = "[E] Open"
                elif isinstance(near, ResourceNode):
                    label = near.action_label()
                elif isinstance(near, NPC):
                    label = "[E] " + near.action
                else:
                    label = "[E] Talk"
                prompt = ft.render(label, False, TXT_COLOR)
                px = near.pos.x - camera.x + near.size / 2 - prompt.get_width() / 2
                py = near.pos.y - camera.y - 12
                canvas.blit(prompt, (int(px), int(py)))
            fuel = player.inventory.get("Rocket Fuel", 0)
            ftag = "  Fuel: " + str(fuel) if (flags["space_talked"] or fuel > 0) else ""
            # HUD
            hud = (
                "LV "
                + str(player.lvl)
                + "  HP "
                + str(player.stats.hp)
                + "/"
                + str(player.stats.max_hp)
                + "  XP "
                + str(player.xp)
                + "/"
                + str(player.xp_to_next())
                + "   Coins: "
                + str(player.coins)
                + ftag
            )
            hud_bg = pygame.Surface((310, 48), pygame.SRCALPHA)
            hud_bg.fill((10, 10, 22, 170))
            q_cnt = q_ready(player)
            q_tag = "[Q] Quests(" + str(q_cnt) + ")" if q_cnt > 0 else "[Q] Quests"
            canvas.blit(hud_bg, (2, 2))
            canvas.blit(ft.render(hud, False, TXT_COLOR), (6, 5))
            canvas.blit(ft.render(story.quest_txt(), False, DIALOGUE_NC), (6, 16))
            canvas.blit(
                ft.render(
                    "[I] Bag  [J] Journal  " + q_tag + "   [F5] Save",
                    False,
                    DIALOGUE_NC if q_cnt > 0 else (140, 140, 160),
                ),
                (6, 27),
            )
            seed = current_seed()
            seed_txt = "none"
            if seed:
                seed_txt = seed + " x" + str(player.inventory[seed]) + " [R]"
            farm_txt = (
                "Farm LV "
                + str(player.farm_lvl)
                + " ("
                + str(player.farm_xp)
                + "/"
                + str(player.farm_xp_tonext())
                + ")"
            )
            canvas.blit(
                ft.render(
                    clock_txt(play_time) + "    " + farm_txt + "    Seed: " + seed_txt,
                    False,
                    TXT_COLOR,
                ),
                (6, 38),
            )
        dialogue.draw(canvas)
        if state == "shop":
            active_shop.draw(canvas, player)
        if state == "inventory":
            inv_menu.draw(canvas, player)
        if state == "craft":
            craft_menu.draw(canvas, player)
        if state == "launch":
            launch_menu.draw(canvas, player)
        if state == "journal":
            journal_scene.draw(canvas, player)
        if state == "quests":
            quest_board.draw(canvas, player)
        if state == "encounter" and int(encounter_timer * 10) % 2 == 0:
            canvas.blit(flash, (0, 0))

    elif state == "combat":
        battle.draw(canvas)

    elif state == "ending":
        ending.draw(canvas)

    elif state == "title":
        title.draw(canvas)

    elif state == "cutting_board":
        cutting_board.draw(canvas)

    elif state == "cooking":
        cook_scene.draw(canvas)

    elif state == "counter":
        counter_scene.draw(canvas)

    elif state == "space":
        space_scene.draw(canvas)
    # smal message
    if toast_timer > 0 and state != "title":
        img = ft.render(toast_txt, False, DIALOGUE_NC)
        canvas.blit(img, (W - img.get_width() - 6, 6))

    shake.update(dt)
    if state == "arcade":
        cw, ch = arcade.canvas.get_size()
        k = max(1, screen.get_height() // ch)
        img = pygame.transform.scale(arcade.canvas, (cw * k, ch * k))
        sx, sy = arcade.shake_off
        screen.fill((16, 10, 28))
        screen.blit(
            img,
            (
                (screen.get_width() - img.get_width()) // 2 + int(sx * k),
                (screen.get_height() - img.get_height()) // 2 + int(sy * k),
            ),
        )
    else:
        ox, oy = shake.offset()
        scald = pygame.transform.scale(canvas, screen.get_size())
        screen.fill((0, 0, 0))
        screen.blit(scald, (ox * SCALE, oy * SCALE))
    pygame.display.flip()

pygame.quit()
