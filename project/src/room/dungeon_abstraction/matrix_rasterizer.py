import math
import networkx as nx


def graph_to_char_matrix(
    graph: nx.Graph,
    padding: int = 2,
    door_width: int = 8,
    wall_char: str = "#",
    empty_char: str = ".",
    floor_char: str = ".",
    door_char: str = ".",
):
    """Converts Dungeon graph into 2D character Matrix."""
    if not isinstance(graph, nx.Graph):
        raise TypeError(
            f"Expected a networkx.Graph instance, got {type(graph).__name__}"
        )

    if graph.number_of_nodes() == 0:
        return [], {"min_x": 0, "min_y": 0, "width": 0, "height": 0}

    # 1. Snap every room to integer bounds: (c0, r0, c1, r1) inclusive
    snapped_rooms = {}
    for node_id, attrs in graph.nodes(data=True):
        x0 = int(round(float(attrs["x"])))
        y0 = int(round(float(attrs["y"])))
        x1 = int(round(float(attrs["x"]) + float(attrs["width"])))
        y1 = int(round(float(attrs["y"]) + float(attrs["height"])))

        # Ensure every room has at least a 1x1 interior
        if x1 <= x0:
            x1 = x0 + 1
        if y1 <= y0:
            y1 = y0 + 1

        snapped_rooms[node_id] = (x0, y0, x1, y1)

    # 2. Compute grid bounding box from snapped integer rooms
    min_x = min(b[0] for b in snapped_rooms.values()) - padding
    min_y = min(b[1] for b in snapped_rooms.values()) - padding
    max_x = max(b[2] for b in snapped_rooms.values()) + padding
    max_y = max(b[3] for b in snapped_rooms.values()) + padding

    cols = max(1, max_x - min_x + 1)
    rows = max(1, max_y - min_y + 1)

    matrix = [[empty_char for _ in range(cols)] for _ in range(rows)]

    def in_bounds(r: int, c: int) -> bool:
        return 0 <= r < rows and 0 <= c < cols

    # --- PASS 1: Fill room interiors ONLY (never overwrites walls) ---
    for x0, y0, x1, y1 in snapped_rooms.values():
        c_start, c_end = x0 - min_x, x1 - min_x
        r_start, r_end = y0 - min_y, y1 - min_y

        for r in range(r_start + 1, r_end):
            for c in range(c_start + 1, c_end):
                if in_bounds(r, c):
                    matrix[r][c] = floor_char

    # --- PASS 2: Draw single-line perimeter walls for every room ---
    for x0, y0, x1, y1 in snapped_rooms.values():
        c_start, c_end = x0 - min_x, x1 - min_x
        r_start, r_end = y0 - min_y, y1 - min_y

        # Top and bottom walls
        for c in range(c_start, c_end + 1):
            if in_bounds(r_start, c):
                matrix[r_start][c] = wall_char
            if in_bounds(r_end, c):
                matrix[r_end][c] = wall_char

        # Left and right walls
        for r in range(r_start, r_end + 1):
            if in_bounds(r, c_start):
                matrix[r][c_start] = wall_char
            if in_bounds(r, c_end):
                matrix[r][c_end] = wall_char

    # --- PASS 3: Carve openings strictly along the single shared wall line ---
    half_door = max(1, door_width // 2)

    for u, v, edge_attrs in graph.edges(data=True):
        if u not in snapped_rooms or v not in snapped_rooms:
            continue

        ux0, uy0, ux1, uy1 = snapped_rooms[u]
        vx0, vy0, vx1, vy1 = snapped_rooms[v]

        # Check if rooms share a vertical edge (single common column)
        if ux1 == vx0 or vx1 == ux0:
            wall_x = vx0 if ux1 == vx0 else ux0
            y_lo, y_hi = max(uy0, vy0), min(uy1, vy1)
            if y_hi - y_lo >= 2:
                wall_c = wall_x - min_x
                mid_r = ((y_lo + y_hi) // 2) - min_y
                open_start = max((y_lo + 1) - min_y, mid_r - half_door)
                open_end = min((y_hi - 1) - min_y, mid_r + half_door)

                for r in range(open_start, open_end + 1):
                    if in_bounds(r, wall_c):
                        matrix[r][wall_c] = door_char

        # Check if rooms share a horizontal edge (single common row)
        elif uy1 == vy0 or vy1 == uy0:
            wall_y = vy0 if uy1 == vy0 else uy0
            x_lo, x_hi = max(ux0, vx0), min(ux1, vx1)
            if x_hi - x_lo >= 2:
                wall_r = wall_y - min_y
                mid_c = ((x_lo + x_hi) // 2) - min_x
                open_start = max((x_lo + 1) - min_x, mid_c - half_door)
                open_end = min((x_hi - 1) - min_x, mid_c + half_door)

                for c in range(open_start, open_end + 1):
                    if in_bounds(wall_r, c):
                        matrix[wall_r][c] = door_char

    meta = {
        "min_x": min_x,
        "min_y": min_y,
        "width": cols,
        "height": rows,
    }
    return matrix, meta


def matrix_to_string(matrix: list[list[str]]) -> str:
    """Joins a 2D character matrix into a single multi-line string."""
    return "\n".join("".join(row) for row in matrix)
