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

        dx = random.choice([-4, -3, -2, 2, 3, 4])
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
    ellipses = create_ellipses(platforms, level)
    create_jump_edges(graph, ellipses)
    prune_passing_edges(graph, platforms)
    create_platform_edges(platforms, graph)

    print("Total platforms: ", platform_count)
    print("Total attempts: ", attempts)

    print("Total nodes: ", graph.graph.vcount())
    print("Total edges: ", graph.graph.ecount())
    print("Total ellipses: ", len(ellipses) * 3)

    # nodes = graph.get_nodes()
    # for node in nodes:
    #     print(f"Neighbors of node {node.index}: {graph.get_node_neighbors(node.index)}")
    #     # print(f"Attributes of node {node.index}: {node.attributes()}")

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
    n1 = graph.create_node((x, y - 1), left=True)

    if length == 1:
        n1["right_node"] = True
        n2 = n1
    else:
        n2 = graph.create_node((x + length - 1, y - 1), right=True)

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
        "left_node": n1.index,
        "right_node": n2.index,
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
                    landing_node = graph.create_node((x, y - 1), landing=True)
                else:
                    landing_node = graph.get_node_by_pos((x, y - 1))
                    landing_node["landing_node"] = True

                bidirectional = abs(y - node["pos"][1]) <= 4
                graph.create_edge(node.index, landing_node.index, bidirectional)
                break

        node = graph.get_node_by_id(platform["right_node"])
        x = node["pos"][0] + 1

        for y in range(node["pos"][1] + 1, HEIGHT):
            if level[y][x] == "G":
                if not graph.node_exists((x, y - 1)):
                    landing_node = graph.create_node((x, y - 1), landing=True)
                else:
                    landing_node = graph.get_node_by_pos((x, y - 1))
                    landing_node["landing_node"] = True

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
                node_index = temp.index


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
        elif tile_x != source_x:
            intermediate_tiles.append((tile_x, tile_y))

    ellipse["blocking_tiles"] = blocking_tiles
    ellipse["intermediate_tiles"] = intermediate_tiles
    # print("Number of blocking tiles: ", len(ellipse["blocking_tiles"]))


def create_jump_edges(graph, ellipses):
    for ellipse in ellipses:
        source_tile_x, source_tile_y = ellipse["source_tile_index"]
        source_node = graph.get_node_by_pos((source_tile_x, source_tile_y - 1))

        for tile_x, tile_y in ellipse["intermediate_tiles"]:
            # if not graph.node_exists((tile_x, tile_y - 1)):
            #     print("No destination node:", (tile_x, tile_y - 1))
            #     continue

            if graph.node_exists((tile_x, tile_y - 1)):
                destination_node = graph.get_node_by_pos((tile_x, tile_y - 1))

                if graph.edge_exists(source_node, destination_node):
                    continue

                if destination_node["landing_node"] and not (
                    destination_node["left_node"] or destination_node["right_node"]
                ):
                    continue

                if abs(tile_x - source_tile_x) == 6 and tile_y == source_tile_y:
                    if len(ellipse["blocking_tiles"]) == 0:
                        graph.create_edge(source_node, destination_node)
                    else:
                        continue
                else:
                    graph.create_edge(source_node, destination_node)


# This function prunes edges that passes through platforms
def prune_passing_edges(graph, platforms):
    nodes = graph.get_nodes()

    for platform in platforms:
        if platform["length"] == 1:
            continue

        left_node = graph.get_node_by_id(platform["left_node"])
        right_node = graph.get_node_by_id(platform["right_node"])

        # Pruning edges from left node
        for node_id in graph.get_node_neighbors(left_node.index):
            node = graph.get_node_by_id(node_id)

            if left_node["pos"][0] - node["pos"][0] < 0:
                if (node.index == right_node.index) or (
                    left_node["pos"][0] - node["pos"][0] == -1
                ):
                    continue
                else:
                    if graph.edge_exists(left_node.index, node.index):
                        graph.delete_edge(left_node.index, node.index)
                        print(f"Pruned edge {left_node.index}->{node.index}")

                    if graph.edge_exists(node.index, left_node.index):
                        print(f"Pruned edge {node.index}->{left_node.index}")
                        graph.delete_edge(node.index, left_node.index)

        # Pruning edges from right node
        for node_id in graph.get_node_neighbors(right_node.index):
            node = graph.get_node_by_id(node_id)

            if node["pos"][0] - right_node["pos"][0] < 0:
                if (node == left_node) or (node["pos"][0] - right_node["pos"][0] == -1):
                    continue
                else:
                    if graph.edge_exists(right_node.index, node.index):
                        graph.delete_edge(right_node.index, node.index)

                    if graph.edge_exists(node.index, right_node.index):
                        graph.delete_edge(node.index, right_node.index)


def generate_room_platforms(
    room_graph,
    level,
    meta,
    min_platforms=8,
    max_platforms=12,
    max_attempts=100,
):
    """Place platforms inside each room in a rasterized dungeon graph.

    Room coordinates are mapped to matrix indices using rasterizer metadata.
    The existing platform validity, platform-record, and jump-edge algorithms
    are reused. Returns the updated matrix, a LevelGraph, and platforms keyed
    by room node ID.
    """
    if min_platforms < 1 or max_platforms < min_platforms:
        raise ValueError("Platform count limits must satisfy 1 <= min <= max.")
    if max_attempts < 0:
        raise ValueError("max_attempts cannot be negative.")

    platform_graph = LevelGraph()
    all_platforms = []
    platforms_by_room = {}
    min_x = meta["min_x"]
    min_y = meta["min_y"]
    row_count = len(level)
    column_count = max((len(row) for row in level), default=0)

    for room_id, attrs in room_graph.nodes(data=True):
        # Match graph_to_char_matrix's room-bound snapping exactly.
        col_start = int(round(float(attrs["x"]))) - min_x + 1
        col_end = int(round(float(attrs["x"]) + float(attrs["width"]))) - min_x
        row_start = int(round(float(attrs["y"]))) - min_y + 1
        row_end = int(round(float(attrs["y"]) + float(attrs["height"]))) - min_y

        col_start = max(0, col_start)
        col_end = min(column_count, col_end)
        row_start = max(0, row_start)
        row_end = min(row_count, row_end)
        room_width = col_end - col_start
        room_height = row_end - row_start

        if room_width < 1 or room_height < 1:
            platforms_by_room[room_id] = []
            continue

        room_platforms = []
        room_target = random.randint(min_platforms, max_platforms)
        root_length = min(4, room_width)
        root_x = col_start + (room_width - root_length) // 2
        root_y = max(row_start, row_end - 2)

        # Only seed rooms whose selected root location is still floor.
        if not all(level[root_y][x] == "." for x in range(root_x, root_x + root_length)):
            floor_cells = [
                (x, y)
                for y in range(row_start, row_end)
                for x in range(col_start, col_end)
                if level[y][x] == "."
            ]
            if not floor_cells:
                platforms_by_room[room_id] = []
                continue
            root_x, root_y = random.choice(floor_cells)
            root_length = min(root_length, col_end - root_x)
            while root_length > 1 and not all(
                level[root_y][x] == "." for x in range(root_x, root_x + root_length)
            ):
                root_length -= 1

        create_platform(root_x, root_y, root_length, level)
        root = store_platform(root_x, root_y, root_length, 0, platform_graph)
        root["room_id"] = room_id
        room_platforms.append(root)
        all_platforms.append(root)
        active_platforms = [root]

        attempts = 0
        while len(room_platforms) < room_target and attempts < max_attempts:
            attempts += 1
            if not active_platforms:
                break

            dx = random.choice([-4, -3, -2, 2, 3, 4])
            dy = random.randint(-2, 2)
            platform_length = random.randint(1, min(4, room_width))
            parent = random.choice(active_platforms)

            if dx < 0:
                new_x = parent["x"] + dx - platform_length
            else:
                new_x = parent["x"] + dx + parent["length"]
            new_y = parent["y"] + dy

            if (
                new_x < col_start
                or new_x + platform_length > col_end
                or new_y < row_start
                or new_y >= row_end
            ):
                continue
            if not all(level[new_y][x] == "." for x in range(new_x, new_x + platform_length)):
                continue
            if not valid_platform(new_x, new_y, platform_length, room_platforms):
                continue

            create_platform(new_x, new_y, platform_length, level)
            platform = store_platform(
                new_x, new_y, platform_length, 0, platform_graph
            )
            platform["room_id"] = room_id
            room_platforms.append(platform)
            all_platforms.append(platform)

            parent["connected"] += 1
            if parent["connected"] >= 2:
                active_platforms.remove(parent)
            active_platforms.append(platform)

        platforms_by_room[room_id] = room_platforms

    if all_platforms:
        ellipses = create_ellipses(all_platforms, level)
        create_jump_edges(platform_graph, ellipses)
        prune_passing_edges(platform_graph, all_platforms)
        create_platform_edges(all_platforms, platform_graph)

    return level, platform_graph, platforms_by_room
