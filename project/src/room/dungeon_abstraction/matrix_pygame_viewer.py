"""Display a character-matrix dungeon in a pannable Pygame window."""

import math
import sys
from collections.abc import Sequence

import pygame


WINDOW_SIZE = (1100, 800)
TILE_SIZE = 18
CAMERA_SPEED = 600  # pixels per second
HUD_HEIGHT = 36

BACKGROUND_COLOR = (22, 25, 31)
FLOOR_COLOR = (43, 91, 132)
WALL_COLOR = (220, 225, 232)
PLATFORM_COLOR = (255, 196, 61)
UNKNOWN_COLOR = (220, 90, 110)
HUD_COLOR = (35, 40, 48)
TEXT_COLOR = (240, 243, 247)


def render_matrix(
    matrix: Sequence[Sequence[str]],
    window_size: tuple[int, int] = WINDOW_SIZE,
    tile_size: int = TILE_SIZE,
) -> None:
    """Render ``#`` walls, ``.`` floors, and ``G`` platforms, panning with WASD.

    Whitespace cells are left as the background, so the matrix should use a
    whitespace character for empty space and ``.`` for room floors.
    """
    if not matrix or not any(matrix):
        raise ValueError("The dungeon matrix must contain at least one cell.")
    if tile_size <= 0:
        raise ValueError("tile_size must be greater than zero.")

    row_count = len(matrix)
    column_count = max(len(row) for row in matrix)
    if column_count == 0:
        raise ValueError("The dungeon matrix must contain at least one column.")

    screen_width, screen_height = window_size
    viewport_height = max(1, screen_height - HUD_HEIGHT)
    map_width = column_count * tile_size
    map_height = row_count * tile_size
    max_camera_x = max(0, map_width - screen_width)
    max_camera_y = max(0, map_height - viewport_height)
    camera_x = max_camera_x / 2
    camera_y = max_camera_y / 2

    pygame.init()
    screen = pygame.display.set_mode(window_size)
    pygame.display.set_caption("Dungeon Matrix Viewer")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 22)
    running = True

    try:
        while running:
            delta_time = clock.tick(60) / 1000

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False

            keys = pygame.key.get_pressed()
            movement = pygame.Vector2(
                int(keys[pygame.K_d]) - int(keys[pygame.K_a]),
                int(keys[pygame.K_s]) - int(keys[pygame.K_w]),
            )
            if movement.length_squared() > 0:
                movement = movement.normalize() * CAMERA_SPEED * delta_time
                camera_x = min(max_camera_x, max(0, camera_x + movement.x))
                camera_y = min(max_camera_y, max(0, camera_y + movement.y))

            screen.fill(BACKGROUND_COLOR)

            first_column = max(0, int(camera_x // tile_size))
            last_column = min(
                column_count, math.ceil((camera_x + screen_width) / tile_size)
            )
            first_row = max(0, int(camera_y // tile_size))
            last_row = min(
                row_count, math.ceil((camera_y + viewport_height) / tile_size)
            )

            for row_index in range(first_row, last_row):
                row = matrix[row_index]
                y = round(row_index * tile_size - camera_y)
                for column_index in range(first_column, last_column):
                    cell = row[column_index] if column_index < len(row) else " "
                    if cell.isspace():
                        continue

                    if cell == "#":
                        color = WALL_COLOR
                    elif cell == ".":
                        color = FLOOR_COLOR
                    elif cell == "G":
                        color = PLATFORM_COLOR
                    else:
                        color = UNKNOWN_COLOR

                    x = round(column_index * tile_size - camera_x)
                    pygame.draw.rect(screen, color, (x, y, tile_size, tile_size))

            pygame.draw.rect(
                screen,
                HUD_COLOR,
                (0, screen_height - HUD_HEIGHT, screen_width, HUD_HEIGHT),
            )
            help_text = font.render(
                f"WASD: pan camera   ESC: quit   |   Matrix: {column_count} x {row_count}",
                True,
                TEXT_COLOR,
            )
            screen.blit(help_text, (12, screen_height - HUD_HEIGHT + 9))
            pygame.display.flip()
    finally:
        pygame.quit()


if __name__ == "__main__":
    # Allow this file to preview a matrix previously written by main.py.
    from pathlib import Path

    matrix_path = Path(__file__).parent / "temp" / "matrix.txt"
    if not matrix_path.exists():
        print(f"Dungeon matrix not found: {matrix_path}", file=sys.stderr)
        raise SystemExit(1)

    matrix = [list(line.rstrip("\n")) for line in matrix_path.read_text().splitlines()]
    render_matrix(matrix)