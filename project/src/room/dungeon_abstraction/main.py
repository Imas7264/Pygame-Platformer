from dungeon_core import Dungeon
from dungeon_visualize import visualize_nx_graph


# 1. Create a dungeon
dungeon = Dungeon(center=(400, 400), radius=300)
dungeon.generate_rooms(num_rooms=30, min_size=40, max_size=90)
dungeon.separate_rooms()
dungeon.filter_main_rooms(min_w=60, min_h=60)
dungeon.build_mst()
dungeon.pack_along_mst(min_shared_edge=20.0)

# 2. Convert the dungeon to graph
graph = dungeon.finalize_graph()

# 3. Render the dungeon (Directly passes the networkx graph object)
visualize_nx_graph(
    graph,
    show_shared_edges=True,
    show_center_links=True,
    show_edge_weights=False,
)
