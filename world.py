import random
import pygame
from settings import *
from utils import load_image


def build_town(cols=50, rows=30):
    grid = [["." for _ in range(cols)] for _ in range(rows)]
    for c in range(cols):
        grid[0][c] = "#"
        grid[rows - 1][c] = "#"
    for r in range(rows):
        grid[r][0] = "#"
        grid[r][cols - 1] = "#"
    # 2x2 pillars
    for pc, pr in [(8, 6), (38, 6), (8, 20), (38, 20), (23, 13)]:
        for dr in range(2):
            for dc in range(2):
                grid[pr + dr][pc + dc] = "#"
    return ["".join(row) for row in grid]


def carve_rect(grid, x, y, w, h):
    for r in range(y, y + h):
        for c in range(x, x + w):
            grid[r][c] = "."


def carve_path(grid, a, b, width=2):
    x1, y1 = a
    x2, y2 = b
    for c in range(min(x1, x2), max(x1, x2) + 1):
        carve_rect(grid, c, y1, 1, width)
    for r in range(min(y1, y2), max(y1, y2) + 1):
        carve_rect(grid, x2, r, width, 1)


def build_rooms(rooms, links, pillars, cols=50, rows=36):
    grid = [["#" for _ in range(cols)] for _ in range(rows)]
    for x, y, w, h in rooms:
        carve_rect(grid, x, y, w, h)
    centers = [(x + w // 2, y + h // 2) for x, y, w, h in rooms]
    for a, b in links:
        carve_path(grid, centers[a], centers[b])
    for pc, pr in pillars:
        grid[pr][pc] = "#"
    return ["".join(row) for row in grid]


def build_dungeon():
    rooms = [
        (2, 13, 8, 8),  # entrance
        (16, 4, 10, 8),  # 1 north room
        (16, 22, 10, 8),  # 2 south room
        (32, 13, 10, 9),  # 3 middle room
        (38, 25, 9, 8),  # 4 boss room
        (36, 2, 10, 6),  # 5 treasure room
    ]
    links = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (3, 5)]
    pillars = [(18, 5), (24, 5), (18, 24), (24, 28), (34, 15), (34, 20)]
    return build_rooms(rooms, links, pillars)


def build_grotto():
    rooms = [
        (2, 13, 8, 8),  # 0 entrance
        (14, 3, 9, 7),  # 1 north-west
        (14, 26, 9, 7),  # 2 south-west
        (26, 14, 8, 8),  # 3 center
        (38, 3, 9, 8),  # 4 north-west
        (38, 24, 9, 9),  # 5 boss room
    ]
    links = [(0, 1), (1, 4), (0, 2), (2, 5), (0, 3)]
    pillars = [(28, 16), (31, 19), (17, 5), (20, 8), (17, 28), (20, 31)]
    return build_rooms(rooms, links, pillars)


def build_frost():
    rooms = [
        (2, 13, 8, 8),  # 0 entrance
        (14, 13, 7, 8),  # 1 hub
        (25, 4, 8, 7),  # 2 north
        (25, 25, 8, 7),  # 3 south
        (37, 2, 9, 7),  # 4 north-east
        (37, 26, 9, 7),  # 5 south-east (ore)
        (38, 13, 9, 9),  # 6 boss room
    ]
    links = [(0, 1), (1, 2), (1, 3), (2, 4), (3, 5), (1, 6)]
    pillars = [(16, 15), (18, 19), (40, 15), (44, 19), (40, 19), (44, 15)]
    return build_rooms(rooms, links, pillars)


def build_furnace():
    rooms = [
        (2, 13, 8, 8),  # 0 etrance
        (16, 8, 22, 18),  # 1 furnace hall (boss)
    ]
    links = [(0, 1)]
    pillars = [(20, 11), (33, 11), (20, 22), (33, 22)]
    return build_rooms(rooms, links, pillars)


def build_farm(cols=30, rows=20):
    grid = [["." for _ in range(cols)] for _ in range(rows)]
    for c in range(cols):
        grid[0][c] = "#"
        grid[rows - 1][c] = "#"
    for r in range(rows):
        grid[r][0] = "#"
        grid[r][cols - 1] = "#"
    return ["".join(row) for row in grid]


def build_moon():
    rooms = [
        (2, 13, 8, 8),  # entrance
        (14, 5, 10, 8),  # north
        (14, 22, 10, 8),  # south
        (28, 13, 9, 9),  # middle
        (40, 13, 8, 9),  # boss crater
    ]
    links = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)]
    pillars = [(17, 7), (20, 10), (17, 25), (20, 27), (32, 17)]
    return build_rooms(rooms, links, pillars)


def build_mars():
    rooms = [
        (2, 13, 8, 8),  # entrance
        (14, 13, 8, 8),  # hub
        (26, 4, 9, 8),  # north
        (26, 24, 9, 8),  # south
        (39, 12, 9, 10),  # boss citadel
    ]
    links = [(0, 1), (1, 2), (1, 3), (2, 4), (3, 4)]
    pillars = [(17, 15), (19, 18), (30, 27), (41, 14), (41, 19)]
    return build_rooms(rooms, links, pillars)


TOWN_MAP = build_town()
DUNGEON_MAP = build_dungeon()
FARM_MAP = build_farm()
GROTTO_MAP = build_grotto()
FROST_MAP = build_frost()
FURNACE_MAP = build_furnace()
MOON_MAP = build_moon()
MARS_MAP = build_mars()


class World:
    def __init__(
        self,
        tile_map,
        floor_color=FLOOR_COLOR,
        wall_top=WALL_TOP_COLOR,
        wall_front=WALL_FRONT_COLOR,
        floor_tiles=(),
        wall_tile=None,
        edge_floors=None,
        wall_tiles=None,
    ):
        self.tile_map = tile_map
        self.cols = len(tile_map[0])
        self.rows = len(tile_map)
        self.width = self.cols * TILE_SIZE
        self.height = self.rows * TILE_SIZE
        self.floor_color = floor_color
        self.wall_top = wall_top
        self.wall_front = wall_front
        self.floor_imgs = [
            img
            for n in floor_tiles
            if (img := load_image(n, (TILE_SIZE, TILE_SIZE))) is not None
        ]
        self.wall_img = (
            load_image(wall_tile, (TILE_SIZE, TILE_SIZE)) if wall_tile else None
        )
        self.edge_left = (
            load_image(edge_floors[0], (TILE_SIZE, TILE_SIZE)) if edge_floors else None
        )
        self.edge_right = (
            load_image(edge_floors[1], (TILE_SIZE, TILE_SIZE)) if edge_floors else None
        )
        self.wall_imgs = {
            k: load_image(v, (TILE_SIZE, TILE_SIZE))
            for k, v in (wall_tiles or {}).items()
        }

    def is_inner_wall(self, c, r):
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if not self.is_wall(c + dc, r + dr):
                    return False
        return True

    def is_wall(self, col, row):
        if col < 0 or row < 0 or col >= self.cols or row >= self.rows:
            return True
        return self.tile_map[row][col] == "#"

    def collides(self, rect):
        left = rect.left // TILE_SIZE
        right = (rect.right - 1) // TILE_SIZE
        top = rect.top // TILE_SIZE
        bottom = (rect.bottom - 1) // TILE_SIZE
        for r in range(top, bottom + 1):
            for c in range(left, right + 1):
                if self.is_wall(c, r):
                    return True
        return False

    def draw_floor(self, surface, camera):
        cam_x, cam_y = int(camera.x), int(camera.y)
        start_col = max(0, cam_x // TILE_SIZE)
        end_col = min(self.cols, (cam_x + W) // TILE_SIZE + 1)
        start_row = max(0, cam_y // TILE_SIZE)
        end_row = min(self.rows, (cam_y + H) // TILE_SIZE + 1)
        for r in range(start_row, end_row):
            for c in range(start_col, end_col):
                if self.tile_map[r][c] != "#":
                    x = c * TILE_SIZE - cam_x
                    y = r * TILE_SIZE - cam_y
                    if self.edge_left and self.is_wall(c - 1, r):
                        surface.blit(self.edge_left, (x, y))
                    elif self.edge_right and self.is_wall(c + 1, r):
                        surface.blit(self.edge_right, (x, y))
                    elif self.floor_imgs:
                        idx = (c * 73 + r * 151) % len(self.floor_imgs)
                        surface.blit(self.floor_imgs[idx], (x, y))
                    else:
                        pygame.draw.rect(
                            surface, self.floor_color, (x, y, TILE_SIZE, TILE_SIZE)
                        )

    def draw_wall(self, surface, camera, c, r):
        x = c * TILE_SIZE - int(camera.x)
        y = r * TILE_SIZE - int(camera.y)
        top_y = y - WALL_HEIGHT
        if (self.wall_img or self.wall_imgs) and self.is_inner_wall(c, r):
            pygame.draw.rect(surface, (22, 18, 30), (x, top_y, TILE_SIZE, TILE_SIZE))
            return
        below_is_wall = r + 1 < self.rows and self.tile_map[r + 1][c] == "#"
        if not below_is_wall:
            pygame.draw.rect(
                surface, self.wall_front, (x, top_y + TILE_SIZE, TILE_SIZE, WALL_HEIGHT)
            )
        img = self.wall_img
        if self.wall_imgs:
            up = self.is_wall(c, r - 1)
            left = self.is_wall(c - 1, r)
            right = self.is_wall(c + 1, r)
            if not up and not left:
                img = self.wall_imgs.get("tl") or img
            elif not up and not right:
                img = self.wall_imgs.get("tr") or img
            elif not left:
                img = self.wall_imgs.get("l") or img
            elif not right:
                img = self.wall_imgs.get("r") or img
            elif not below_is_wall:
                img = self.wall_imgs.get("b") or img
        if img:
            surface.blit(img, (x, top_y))
        else:
            pygame.draw.rect(surface, self.wall_top, (x, top_y, TILE_SIZE, TILE_SIZE))
            if not self.is_wall(c, r - 1):
                pygame.draw.rect(surface, (235, 245, 255), (x, top_y, TILE_SIZE, 2))
                if not below_is_wall:
                    pygame.draw.rect(
                        surface, (50, 62, 88), (x, top_y + TILE_SIZE - 1, TILE_SIZE, 1)
                    )

    def wall_items(self, surface, camera):
        cam_x, cam_y = int(camera.x), int(camera.y)
        start_col = max(0, cam_x // TILE_SIZE)
        end_col = min(self.cols, (cam_x + W) // TILE_SIZE + 1)
        start_row = max(0, cam_y // TILE_SIZE)
        end_row = min(self.rows, (cam_y + H + WALL_HEIGHT) // TILE_SIZE + 1)
        items = []
        for r in range(start_row, end_row):
            for c in range(start_col, end_col):
                if self.tile_map[r][c] == "#":
                    items.append(
                        (
                            (r + 1) * TILE_SIZE,
                            lambda c=c, r=r: self.draw_wall(surface, camera, c, r),
                        )
                    )
        return items

    def random_tile(self, blocked, tries=40):
        for _ in range(tries):
            c = random.randint(1, self.cols - 2)
            r = random.randint(1, self.rows - 2)
            if self.is_wall(c, r):
                continue
            cand = pygame.Rect(c * TILE_SIZE, r * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            if any(cand.colliderect(b) for b in blocked):
                continue
            return c * TILE_SIZE, r * TILE_SIZE
        return None
