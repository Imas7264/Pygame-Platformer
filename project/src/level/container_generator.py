import pygame
import random
from pathfinder.graph import LevelGraph
from settings import (
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
    TILE_SIZE,
    SPEED,
    JUMP_STRENGTH,
    GRAVITY,
)

WIDTH = WINDOW_WIDTH // TILE_SIZE
HEIGHT = WINDOW_HEIGHT // TILE_SIZE
BOUND_X = 1
BOUND_Y_UPPER = 2
BOUND_Y_LOWER = 1


# Main function for populating the container
def populate_container():
    level = []
    graph = LevelGraph()

    # Boundary generation
    for row in range(HEIGHT):
        if row == 0 or row == HEIGHT - 1:
            level.append("#" * WIDTH)
        else:
            level.append("#" + (" " * (WIDTH - 2)) + "#")

    level = [list(row) for row in level]

    player_x, player_y = WIDTH // 3, HEIGHT // 2
    level[player_y][player_x] = "P"

    floor_row = player_y + 2
    floor_length = 4
    level = create_platform(player_x, floor_row, floor_length, level)

    # Platform generation
    platform = store_platform(player_x, floor_row, floor_length, 0, graph)
    platforms = [
        platform,
    ]
    active_platforms = [
        platform,
    ]

    platform_count = random.randint(8, 12)

    attempts = 0
    while len(platforms) <= platform_count - 1 and attempts <= 100:
        attempts += 1

        dx = random.choice([-5, -4, -3, -2, 2, 3, 4, 5])
        dy = random.randint(-2, 2)
        platform_length = random.randint(1, 4)

        parent = random.choice(active_platforms)

        if dx < 0:
            new_x = parent["x"] + dx - platform_length
        else:
            new_x = parent["x"] + dx + parent["length"]

        new_y = parent["y"] + dy

        if new_x < 2 or new_x + platform_length > WIDTH - 2:
            continue

        if new_y < 2 or new_y > HEIGHT - 2:
            continue

        if valid_platform(new_x, new_y, platform_length, platforms):
            level = create_platform(new_x, new_y, platform_length, level)

            platform = store_platform(new_x, new_y, platform_length, 0, graph)
            platforms.append(platform)

            active_platforms.append(platform)
            parent["connected"] += 1

            if parent["connected"] == 2:
                active_platforms.remove(parent)
        else:
            continue

    create_landing_nodes_and_edges(platforms, graph, level)
    create_platform_edges(platforms, graph)
    ellipses = create_ellipses(platforms, level)
    level = mark_nodes(graph, level)

    print("Total platforms: ", platform_count)
    print("Total attempts: ", attempts)

    print("Total nodes: ", graph.graph.vcount())
    print("Total edges: ", graph.graph.ecount())
    print("Total ellipses: ", len(ellipses) * 3)

    level = ["".join(row) for row in level]

    return level, graph, ellipses


# PLATFORM MANAGEMENT
# Checks if the given platform coordinates are valid or not i.e. within the player's reach but outside all existing platforms' boundary
def valid_platform(x, y, length, platforms) -> bool:
    for platform in platforms:
        if (
            (x + length - 1 >= platform["bound_x"][0] and x <= platform["bound_x"][1])
            and (y <= platform["bound_y"][0] and y >= platform["bound_y"][1])
        ) or (
            (
                platform["x"] + platform["length"] - 1 >= x - BOUND_X
                and platform["x"] <= x + length
            )
            and (
                platform["y"] <= y + BOUND_Y_LOWER
                and platform["y"] >= y - BOUND_Y_UPPER
            )
        ):
            return False

    return True


# Marks the ground tiles for the given platform in the final level layout
def create_platform(x, y, length, level):
    for i in range(length):
        level[y][x + i] = "G"

    return level


# Stores the platform as a dictionary for other uses
def store_platform(x, y, length, connected, graph):
    n1 = graph.create_node((x, y - 1)).index

    if length == 1:
        n2 = n1
    else:
        n2 = graph.create_node((x + length - 1, y - 1)).index

    platform = {
        # Tile's index in level layout
        "x": x,
        "y": y,
        # Tile's center in screen coordinates
        "x_pos": x * TILE_SIZE + TILE_SIZE // 2,
        "y_pos": y * TILE_SIZE + TILE_SIZE // 2,
        "length": length,
        "connected": connected,  # No. of plaforms reachable from this platform <max=2>
        "bound_x": (x - BOUND_X, x + length),  # Boundary for x coordinate
        "bound_y": (y + BOUND_Y_LOWER, y - BOUND_Y_UPPER),  # Boundary for y coordinate
        "left_node": n1,
        "right_node": n2,
    }

    return platform


# GRAPH MANAGEMENT
# Creates graph nodes at the end of platforms and on tiles where the player can reach by falling straight down(landing nodes) and connect the landing nodes to source via graph edges
def create_landing_nodes_and_edges(platforms, graph, level):
    for platform in platforms:
        node = graph.get_node_by_id(platform["left_node"])
        x = node["pos"][0] - 1

        for y in range(node["pos"][1] + 1, HEIGHT):
            if level[y][x] == "G":
                if not graph.node_exists((x, y - 1)):
                    landing_node = graph.create_node((x, y - 1))
                else:
                    landing_node = graph.get_node_by_pos((x, y - 1))

                bidirectional = abs(y - node["pos"][1]) <= 4
                graph.create_edge(node.index, landing_node.index, bidirectional)
                break

        node = graph.get_node_by_id(platform["right_node"])
        x = node["pos"][0] + 1

        for y in range(node["pos"][1] + 1, HEIGHT):
            if level[y][x] == "G":
                if not graph.node_exists((x, y - 1)):
                    landing_node = graph.create_node((x, y - 1))
                else:
                    landing_node = graph.get_node_by_pos((x, y - 1))

                bidirectional = abs(y - node["pos"][1]) <= 4
                graph.create_edge(node.index, landing_node.index, bidirectional)
                break


# Connects all the nodes on each platform via bidirectional edges
def create_platform_edges(platforms, graph):
    for platform in platforms:
        node_index = platform["left_node"]
        y = platform["y"] - 1
        for x in range(platform["x"] + 1, platform["x"] + platform["length"]):
            if graph.node_exists((x, y)):
                temp = graph.get_node_by_pos((x, y))
                graph.create_edge(node_index, temp.index)
                node = temp


# Draws the edges on screen for visualization fo the graph that is being created. This is used solely for debugging and understanding
def draw_edges(screen, graph):
    for edge in graph.get_edges():
        source = graph.get_node_by_id(edge.source)
        destination = graph.get_node_by_id(edge.target)

        source_pos = (
            source["pos"][0] * TILE_SIZE + TILE_SIZE // 2,
            source["pos"][1] * TILE_SIZE + TILE_SIZE // 2,
        )

        destination_pos = (
            destination["pos"][0] * TILE_SIZE + TILE_SIZE // 2,
            destination["pos"][1] * TILE_SIZE + TILE_SIZE // 2,
        )

        pygame.draw.line(screen, (255, 0, 0), source_pos, destination_pos, 2)


# Marks the graph nodes in the level layout for visualization. This is used solely for debugging and understanding
def mark_nodes(graph, level):
    for node in graph.get_nodes():
        pos = node["pos"]
        level[pos[1]][pos[0]] = "M"
        level[pos[1]][pos[0]] = "M"

    return level


def create_ellipses(platforms, level):
    ellipses = []

    # Left node ellipses
    for platform in platforms:
        x = (platform["x"] - 3) * TILE_SIZE + TILE_SIZE // 2
        y = platform["y"] * TILE_SIZE + TILE_SIZE // 2
        ellipse = {
            "source_tile_index": (platform["x"], platform["y"]),
            "source_tile_pos": (platform["x_pos"], platform["y_pos"]),
            "center": (x, y),
            "widths": (TILE_SIZE * 7, TILE_SIZE * 6, TILE_SIZE * 5),
            "heights": (TILE_SIZE * 9, TILE_SIZE * 8, TILE_SIZE * 7),
        }
        add_candidate_tiles(ellipse, level)
        classify_candidate_tiles(ellipse)
        ellipses.append(ellipse)

    # Right node ellipses
    for platform in platforms:
        x = ((platform["x"] + platform["length"] - 1) + 3) * TILE_SIZE + TILE_SIZE // 2
        y = platform["y"] * TILE_SIZE + TILE_SIZE // 2
        ellipse = {
            "source_tile_index": (
                platform["x"] + platform["length"] - 1,
                platform["y"],
            ),
            "source_tile_pos": (
                platform["x_pos"] + TILE_SIZE * (platform["length"] - 1),
                platform["y_pos"],
            ),
            "center": (x, y),
            "widths": (TILE_SIZE * 7, TILE_SIZE * 6, TILE_SIZE * 5),
            "heights": (TILE_SIZE * 9, TILE_SIZE * 8, TILE_SIZE * 7),
        }
        add_candidate_tiles(ellipse, level)
        classify_candidate_tiles(ellipse)
        ellipses.append(ellipse)

    return ellipses


def add_candidate_tiles(ellipse, level):
    source_x, source_y = ellipse["source_tile_index"]
    center_x, center_y = ellipse["center"]

    outer_width = ellipse["widths"][0]
    outer_height = ellipse["heights"][0]

    a = outer_width / 2
    b = outer_height / 2

    # Bounding rectangle of the outer ellipse
    min_x = int((center_x - a) // TILE_SIZE)
    max_x = int((center_x + a) // TILE_SIZE)

    min_y = int((center_y - b) // TILE_SIZE)
    max_y = int((center_y + b) // TILE_SIZE)

    # Clamping rectangles to avoid indexing errors
    min_x = max(0, min_x)
    max_x = min(len(level[0]) - 1, max_x)

    min_y = max(0, min_y)
    max_y = min(len(level) - 1, max_y)

    candidates = []

    for tile_y in range(min_y, max_y + 1):
        for tile_x in range(min_x, max_x + 1):
            # If it is not a ground tile then ignore this position
            if level[tile_y][tile_x] != "G":
                continue

            # Exclude tiles below the source
            if tile_y > source_y:
                continue

            # Calculate tile centre in pixels
            px = tile_x * TILE_SIZE + TILE_SIZE // 2
            py = tile_y * TILE_SIZE + TILE_SIZE // 2

            # Check whether tile centre lies inside outer ellipse
            value = ((px - center_x) ** 2 / a**2) + ((py - center_y) ** 2 / b**2)

            if value < 1:
                candidates.append((tile_x, tile_y))

    ellipse["candidate_tiles"] = candidates


def classify_candidate_tiles(ellipse):
    source_x, source_y = ellipse["source_tile_index"]
    center_x, center_y = ellipse["center"]
    middle_width = ellipse["widths"][1]
    middle_height = ellipse["heights"][1]

    a = middle_width / 2
    b = middle_height / 2

    blocking_tiles = []
    intermediate_tiles = []

    for tile_x, tile_y in ellipse["candidate_tiles"]:

        px = tile_x * TILE_SIZE + TILE_SIZE // 2
        py = tile_y * TILE_SIZE + TILE_SIZE // 2

        value = ((px - center_x) ** 2 / a**2) + ((py - center_y) ** 2 / b**2)

        if value >= 1 and tile_y != source_y:
            blocking_tiles.append((tile_x, tile_y))
        else:
            intermediate_tiles.append((tile_x, tile_y))

    ellipse["blocking_tiles"] = blocking_tiles
    ellipse["intermediate_tiles"] = intermediate_tiles
    # print("Number of blocking tiles: ", len(ellipse["blocking_tiles"]))


def draw_ellipses(screen, ellipses):
    # print(ellipses)
    # test = 5
    # counter = 0
    for ellipse in ellipses:
        center = ellipse["center"]
        widths = ellipse["widths"]
        heights = ellipse["heights"]
        colors = ["red", "yellow", "blue"]
        for i in range(3):
            rect = pygame.Rect(
                center[0] - widths[i] // 2,
                center[1] - heights[i] // 2,
                widths[i],
                heights[i],
            )
            pygame.draw.ellipse(screen, colors[i], rect, 1)

        # draw_candidate_tiles(screen, ellipse["candidate_tiles"])
        draw_classified_tiles(screen, ellipse)

        # counter += 1
        # if counter == test:
        #     break


def draw_candidate_tiles(screen, candidates):
    overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)

    for tile_x, tile_y in candidates:
        rect = pygame.Rect(tile_x * TILE_SIZE, tile_y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        pygame.draw.rect(overlay, (255, 165, 0), rect)

    screen.blit(overlay, (0, 0))


def draw_classified_tiles(screen, ellipse):
    overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)

    for tile_x, tile_y in ellipse["blocking_tiles"]:
        rect = pygame.Rect(tile_x * TILE_SIZE, tile_y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        pygame.draw.rect(overlay, (255, 0, 0), rect)

    for tile_x, tile_y in ellipse["intermediate_tiles"]:
        rect = pygame.Rect(tile_x * TILE_SIZE, tile_y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        pygame.draw.rect(overlay, (255, 165, 0), rect)

    screen.blit(overlay, (0, 0))


def draw_ellipse(screen, center, width, height, color="red"):
    rect = pygame.Rect(center[0] - width // 2, center[1] - height // 2, width, height)
    pygame.draw.ellipse(screen, color, rect, 2)
