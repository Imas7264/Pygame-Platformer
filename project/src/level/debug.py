# This files contains functions for visualizations and debugging. These functions are used solely for understanding

import pygame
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


# Draws the graph nodes and label them with their index.
def draw_graph_nodes(screen, graph):
    font = pygame.font.SysFont("Arial", 12)

    for node in graph.graph.vs:
        x, y = node["pos"]

        px = x * TILE_SIZE + TILE_SIZE // 2
        py = y * TILE_SIZE + TILE_SIZE // 2

        pygame.draw.circle(screen, (0, 100, 255), (px, py), 5)

        text = font.render(str(node.index), True, (255, 255, 255))
        screen.blit(text, (px + 5, py - 15))


# Draws the edges on screen for the given graph.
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


def draw_edge_ids(screen, graph):
    font = pygame.font.Font(None, 18)

    for edge in graph.get_edges():
        source = graph.get_node_by_id(edge.source)["pos"]
        destination = graph.get_node_by_id(edge.target)["pos"]

        start_pos = (
            source[0] * TILE_SIZE + TILE_SIZE // 2,
            source[1] * TILE_SIZE + TILE_SIZE // 2,
        )

        end_pos = (
            destination[0] * TILE_SIZE + TILE_SIZE // 2,
            destination[1] * TILE_SIZE + TILE_SIZE // 2,
        )

        mid_x = (start_pos[0] + end_pos[0]) // 2
        mid_y = (start_pos[1] + end_pos[1]) // 2

        # Offset labels perpendicular to the edge
        dx = end_pos[0] - start_pos[0]
        dy = end_pos[1] - start_pos[1]
        length = max(1, (dx**2 + dy**2) ** 0.5)

        offset_x = -dy / length * 10
        offset_y = dx / length * 10

        label_pos = (int(mid_x + offset_x), int(mid_y + offset_y))

        text = font.render(str(edge.index), True, (255, 255, 0))
        text_rect = text.get_rect(center=label_pos)

        screen.blit(text, text_rect)


# Draws the sets of given ellipses.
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

        # counter += 1
        # if counter == test:
        #     break


# Draws the tiles that are within an ellipse's range.
def draw_candidate_tiles(screen, candidates):
    offset = 10

    for tile_x, tile_y in candidates:
        rect = pygame.Rect(
            tile_x * TILE_SIZE,
            tile_y * TILE_SIZE,
            TILE_SIZE - offset,
            TILE_SIZE - offset,
        )
        pygame.draw.rect(screen, (255, 165, 0), rect)


# For a given ellipse this function draws the tiles classified as blocking with red and the tiles classified as intermediate as orange.
def draw_classified_tiles(screen, ellipse):
    offset = 10

    for tile_x, tile_y in ellipse["blocking_tiles"]:
        rect = pygame.Rect(
            tile_x * TILE_SIZE,
            tile_y * TILE_SIZE,
            TILE_SIZE - offset,
            TILE_SIZE - offset,
        )
        pygame.draw.rect(screen, (255, 0, 0), rect)

    for tile_x, tile_y in ellipse["intermediate_tiles"]:
        rect = pygame.Rect(
            tile_x * TILE_SIZE + offset,
            tile_y * TILE_SIZE + offset,
            TILE_SIZE - offset,
            TILE_SIZE - offset,
        )
        pygame.draw.rect(screen, (255, 165, 0), rect)


def draw_all_classified_tiles(screen, ellipses):
    for ellipse in ellipses:
        draw_classified_tiles(screen, ellipse)


# Draws an ellipse on the screen for the given dimensions, position and colour.
def draw_ellipse(screen, center, width, height, color="red"):
    rect = pygame.Rect(center[0] - width // 2, center[1] - height // 2, width, height)
    pygame.draw.ellipse(screen, color, rect, 2)


# Draws an indexed grid over the entire screen.
def draw_debug_grid(screen, level):
    font = pygame.font.SysFont("Arial", 8)

    for y in range(len(level)):
        for x in range(len(level[0])):

            rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)

            # Draw grid lines
            pygame.draw.rect(screen, (80, 80, 80), rect, 1)

            # Display tile coordinates
            text = font.render(f"{x},{y}", True, (150, 150, 150))
            screen.blit(text, (x * TILE_SIZE + 2, y * TILE_SIZE + 2))
