import pygame
import random
from pathfinder.graph import LevelGraph
from settings import (
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
    TILE_SIZE,
    PLAYER_SIZE,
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

    # platform_count = random.randint(15, 20)
    platform_count = 15

    attempts = 0
    while len(platforms) <= platform_count - 1:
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
    create_platform_edges(platforms, graph)
    create_jump_edges(graph, level)
    # prune_passing_edges(graph, platforms)

    print(
        f"All platforms reachable?: {check_reachability(graph, platforms[0]["left_node"])}"
    )

    print("Total platforms: ", len(platforms))
    print("Total attempts: ", attempts)

    print("Total nodes: ", graph.graph.vcount())
    print("Total edges: ", graph.graph.ecount())

    nodes = graph.get_nodes()
    for node in nodes:
        print(f"Neighbors of node {node.index}: {graph.get_node_neighbors(node.index)}")
        # print(f"Attributes of node {node.index}: {node.attributes()}")

    level = ["".join(row) for row in level]

    return level, graph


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
# Creates graph nodes(landing nodes) at the end of platforms and on tiles where the player can reach by falling straight down and with one tile adjacent to the starting tile and connect the landing nodes to source via graph edges.
def create_landing_nodes_and_edges(platforms, graph, level):
    for platform in platforms:
        # Falling from the left node
        node = graph.get_node_by_id(platform["left_node"])
        xs = (node["pos"][0], node["pos"][0] - 1)
        for x in xs:
            for y in range(node["pos"][1] + 2, HEIGHT):
                if level[y][x] == "G":
                    if not graph.node_exists((x, y - 1)):
                        landing_node = graph.create_node((x, y - 1), landing=True)
                    else:
                        landing_node = graph.get_node_by_pos((x, y - 1))
                        landing_node["landing_node"] = True

                    bidirectional = abs(y - node["pos"][1]) <= 4
                    graph.create_edge(node.index, landing_node.index, bidirectional)
                    break

        # Falling from the right node
        node = graph.get_node_by_id(platform["right_node"])
        xs = (node["pos"][0], node["pos"][0] + 1)
        for x in xs:
            for y in range(node["pos"][1] + 2, HEIGHT):
                if level[y][x] == "G":
                    if not graph.node_exists((x, y - 1)):
                        landing_node = graph.create_node((x, y - 1), landing=True)
                    else:
                        landing_node = graph.get_node_by_pos((x, y - 1))
                        landing_node["landing_node"] = True

                    bidirectional = abs(y - node["pos"][1]) <= 4
                    graph.create_edge(node.index, landing_node.index, bidirectional)
                    break


# Connects all the nodes on each platform via bidirectional edges.
def create_platform_edges(platforms, graph):
    for platform in platforms:
        node_index = platform["left_node"]
        y = platform["y"] - 1
        for x in range(platform["x"] + 1, platform["x"] + platform["length"]):
            if graph.node_exists((x, y)):
                temp = graph.get_node_by_pos((x, y))
                graph.create_edge(node_index, temp.index)
                node_index = temp.index


# This function creates edges between platforms by simulating jumps from the edge nodes of each platform.
def create_jump_edges(graph, level):
    nodes = [
        node for node in graph.get_nodes() if node["left_node"] or node["right_node"]
    ]

    for node in nodes:
        destination_nodes = set()

        player_pos = (
            node["pos"][0] * TILE_SIZE,
            node["pos"][1] * TILE_SIZE + TILE_SIZE - PLAYER_SIZE[1],
        )

        # Test different starting positions
        for offset in range(-PLAYER_SIZE[0] + 1, TILE_SIZE):
            start_pos = (player_pos[0] + offset, player_pos[1])

            # Jump left
            destination_nodes.update(
                simulate_jump(start_pos, -1, level, graph, node.index)
            )

            # Jump right
            destination_nodes.update(
                simulate_jump(start_pos, 1, level, graph, node.index)
            )

        for index in destination_nodes:
            if not graph.edge_exists(node.index, index):
                graph.create_edge(node.index, index, False)


# This function simulates the player's jump(taking into account for collisions) as per the given position and direction for the given level.
def simulate_jump(start_pos, direction, level, graph, source_node):
    player_rect = pygame.Rect(start_pos, PLAYER_SIZE)

    start_y = player_rect.top
    velocity_y = JUMP_STRENGTH

    previous_column = player_rect.centerx // TILE_SIZE
    destination_nodes = set()

    # while player_rect.top <= start_y:
    while True:

        # Horizontal movement
        player_rect.x += direction * SPEED

        # Horizontal collision
        for tile_y in range(
            player_rect.top // TILE_SIZE, (player_rect.bottom - 1) // TILE_SIZE + 1
        ):
            for tile_x in range(
                player_rect.left // TILE_SIZE, (player_rect.right - 1) // TILE_SIZE + 1
            ):
                if not (0 <= tile_y < len(level) and 0 <= tile_x < len(level[0])):
                    continue

                if level[tile_y][tile_x] in ("G", "#"):
                    tile_rect = pygame.Rect(
                        tile_x * TILE_SIZE, tile_y * TILE_SIZE, TILE_SIZE, TILE_SIZE
                    )

                    if player_rect.colliderect(tile_rect):
                        if direction > 0:
                            player_rect.right = tile_rect.left
                        else:
                            player_rect.left = tile_rect.right

        # Apply gravity and vertical movement
        previous_bottom = player_rect.bottom
        velocity_y += GRAVITY
        player_rect.y += velocity_y

        # Check whether the player entered a new column
        current_column = player_rect.centerx // TILE_SIZE

        if current_column != previous_column:
            landing_node = find_landing_node(player_rect, level, graph)

            if landing_node is not None and landing_node.index != source_node:
                destination_nodes.add(landing_node.index)

            previous_column = current_column

        # Vertical collision
        landed = False

        for tile_y in range(
            player_rect.top // TILE_SIZE, (player_rect.bottom - 1) // TILE_SIZE + 1
        ):
            for tile_x in range(
                player_rect.left // TILE_SIZE, (player_rect.right - 1) // TILE_SIZE + 1
            ):
                if not (0 <= tile_y < len(level) and 0 <= tile_x < len(level[0])):
                    continue

                if level[tile_y][tile_x] in ("G", "#"):
                    tile_rect = pygame.Rect(
                        tile_x * TILE_SIZE, tile_y * TILE_SIZE, TILE_SIZE, TILE_SIZE
                    )

                    if player_rect.colliderect(tile_rect):

                        if velocity_y > 0:
                            player_rect.bottom = tile_rect.top
                            landed = True
                            break

                        elif velocity_y < 0:
                            player_rect.top = tile_rect.bottom
                            velocity_y = 0

            if landed:
                break

        if landed:
            break

    return destination_nodes


# This function searches the column where(and below) the player's rectangle is to find landing spots (simulating if the player decides to stop moving mid air)
def find_landing_node(player_rect, level, graph):
    player_y = player_rect.bottom // TILE_SIZE

    # If the player lands on the right edge of the tile
    left_x = player_rect.left // TILE_SIZE

    # If the player lands on the left edge of the tile
    right_x = (player_rect.right - 1) // TILE_SIZE

    for tile_y in range(player_y, len(level)):
        for tile_x in {left_x, right_x}:
            if level[tile_y][tile_x] == "G":
                if graph.node_exists((tile_x, tile_y - 1)):
                    return graph.get_node_by_pos((tile_x, tile_y - 1))
                else:
                    return None

    return None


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
                        # print(f"Pruned edge {left_node.index}->{node.index}")

                    if graph.edge_exists(node.index, left_node.index):
                        # print(f"Pruned edge {node.index}->{left_node.index}")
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


# This function applies BFS on the graph created to determine whether all the platforms/nodes are travesable or not(detecting disconnected and suicide valleys(spider trap kind of concept) components)
def check_reachability(graph, start_node):
    all_nodes = set(node.index for node in graph.get_nodes())

    reachable_nodes = graph.apply_bfs(start_node, mode="OUT")
    returnable_nodes = graph.apply_bfs(start_node, mode="IN")

    unreachable_nodes = all_nodes - reachable_nodes
    suicide_nodes = reachable_nodes - returnable_nodes

    if len(unreachable_nodes) == 0 and len(suicide_nodes) == 0:
        return True

    print(f"Unreachable nodes: {unreachable_nodes}")
    print(f"Suicide nodes: {suicide_nodes}")

    return False
