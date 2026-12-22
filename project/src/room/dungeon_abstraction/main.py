from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from dungeon_core import Dungeon
from matrix_rasterizer import graph_to_char_matrix, matrix_to_string
from matrix_pygame_viewer import render_matrix
from level.container_generator import generate_room_platforms

# 1. Generate Dungeon Object
dungeon = Dungeon(center=(0, 0), radius=200)
dungeon.generate_rooms(num_rooms=20, min_size=15, max_size=35)
dungeon.separate_rooms()
dungeon.filter_main_rooms(min_w=25, min_h=25)
dungeon.build_mst()
dungeon.pack_along_mst(min_shared_edge=20.0)
graph = dungeon.finalize_graph()

# 2. Convert the dungeon into a 2D character matrix. Keep empty space distinct
# from room floors so the matrix viewer can render the dungeon silhouette.
grid, meta = graph_to_char_matrix(
    graph, padding=2, door_width=8, empty_char=" "
)
grid, platform_graph, platforms_by_room = generate_room_platforms(graph, grid, meta)

matrix_path = Path(__file__).parent / "temp" / "matrix.txt"
matrix_path.write_text(matrix_to_string(grid) + "\n")

# 3. Render the matrix in a pannable Pygame window.
print(
    "Generated platforms:",
    sum(len(platforms) for platforms in platforms_by_room.values()),
)
render_matrix(grid)
