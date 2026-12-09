import json
from dungeon_core import Dungeon


def main():
    dungeon = Dungeon(center=(400, 400), radius=300)
    dungeon.generate_rooms(num_rooms=20, min_size=40, max_size=90)
    dungeon.separate_rooms()
    dungeon.filter_main_rooms(min_w=60, min_h=60)
    dungeon.build_mst()
    dungeon.pack_along_mst(min_shared_edge=20.0)

    graph, edges = dungeon.export_graph()

    print(f"Total Selected Rooms: {len(graph)}")
    print(f"Total Connections (Edges): {len(edges)}\n")

    for room_id, info in graph.items():
        d = info["data"]
        print(
            f"Room {room_id} | Pos: ({d['x']}, {d['y']}) | "
            f"Size: ({d['width']}x{d['height']}) | Connections: {info['connections']}"
        )

    with open("dungeon_graph.json", "w", encoding="utf-8") as f:
        json.dump({"rooms": graph, "edges": edges}, f, indent=4)


if __name__ == "__main__":
    main()
