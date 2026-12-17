from dungeon_core import Dungeon
from matrix_rasterizer import graph_to_char_matrix, matrix_to_string
from dungeon_visualize import visualize_nx_graph
from random import randint

# 1. Generate Dungeon Object
dungeon = Dungeon(center=(0, 0), radius=200)
dungeon.generate_rooms(num_rooms=20, min_size=15, max_size=35)
dungeon.separate_rooms()
dungeon.filter_main_rooms(min_w=25, min_h=25)
dungeon.build_mst()
dungeon.pack_along_mst(min_shared_edge=20.0)
graph = dungeon.finalize_graph()

# 2. Visualize on matplotlib
visualize_nx_graph(graph)

# 3. Convert the dungeon into 2D character matrix.
grid, meta = graph_to_char_matrix(graph, padding=2, door_width=8)

with open("./temp/matrix.txt", "w") as f:
    print(matrix_to_string(grid), file=f)
