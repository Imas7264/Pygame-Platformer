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
    """Converts a dungeon graph into a character matrix."""

    # 1. Compute world bounding box across all rooms
    min_x = math.floor(min(float(a["x"]) for _, a in graph.nodes(data=True))) - padding
    min_y = math.floor(min(float(a["y"]) for _, a in graph.nodes(data=True))) - padding
    max_x = (
        math.ceil(
            max(float(a["x"]) + float(a["width"]) for _, a in graph.nodes(data=True))
        )
        + padding
    )
    max_y = (
        math.ceil(
            max(float(a["y"]) + float(a["height"]) for _, a in graph.nodes(data=True))
        )
        + padding
    )

    cols = max(1, max_x - min_x + 1)
    rows = max(1, max_y - min_y + 1)

    # Initialize grid with empty_char (".")
    matrix = [[empty_char for _ in range(cols)] for _ in range(rows)]

    def to_col(wx: float) -> int:
        return int(round(wx)) - min_x

    def to_row(wy: float) -> int:
        return int(round(wy)) - min_y

    def in_bounds(r: int, c: int) -> bool:
        return 0 <= r < rows and 0 <= c < cols

    # 2. Stamp each room: interior floor + "#" perimeter walls
    for _, attrs in graph.nodes(data=True):
        x0 = float(attrs["x"])
        y0 = float(attrs["y"])
        x1 = x0 + float(attrs["width"])
        y1 = y0 + float(attrs["height"])

        c_start, c_end = to_col(x0), to_col(x1)
        r_start, r_end = to_row(y0), to_row(y1)

        for r in range(r_start, r_end + 1):
            for c in range(c_start, c_end + 1):
                if not in_bounds(r, c):
                    continue
                is_border = r == r_start or r == r_end or c == c_start or c == c_end
                if is_border:
                    matrix[r][c] = wall_char
                else:
                    matrix[r][c] = floor_char

    # 3. Carve openings along shared edges so connected rooms link up
    half_door = max(1, door_width // 2)

    for _, _, edge_attrs in graph.edges(data=True):
        shared = edge_attrs.get("shared_edge")
        if not shared or len(shared) != 2:
            continue

        (sx1, sy1), (sx2, sy2) = shared
        c1, r1 = to_col(float(sx1)), to_row(float(sy1))
        c2, r2 = to_col(float(sx2)), to_row(float(sy2))

        # Vertical shared wall (constant x / col)
        if abs(c1 - c2) <= 1:
            wall_c = c1
            r_lo, r_hi = min(r1, r2), max(r1, r2)
            mid_r = (r_lo + r_hi) // 2
            open_start = max(r_lo, mid_r - half_door)
            open_end = min(r_hi, mid_r + half_door)

            for r in range(open_start, open_end + 1):
                for dc in (-1, 0, 1):
                    nc = wall_c + dc
                    if in_bounds(r, nc) and matrix[r][nc] == wall_char:
                        matrix[r][nc] = door_char

        # Horizontal shared wall (constant y / row)
        elif abs(r1 - r2) <= 1:
            wall_r = r1
            c_lo, c_hi = min(c1, c2), max(c1, c2)
            mid_c = (c_lo + c_hi) // 2
            open_start = max(c_lo, mid_c - half_door)
            open_end = min(c_hi, mid_c + half_door)

            for c in range(open_start, open_end + 1):
                for dr in (-1, 0, 1):
                    nr = wall_r + dr
                    if in_bounds(nr, c) and matrix[nr][c] == wall_char:
                        matrix[nr][c] = door_char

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
