import random
import math
from scipy.spatial import Delaunay
from collections import deque
import networkx as nx


class Room:

    def __init__(self, id, x, y, width, height):
        self.id = id
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def center(self):
        return (self.x + self.width / 2, self.y + self.height / 2)

    def overlaps(self, other, padding=0):
        return (
            self.x - padding < other.x + other.width + padding
            and self.x + self.width + padding > other.x - padding
            and self.y - padding < other.y + other.height + padding
            and self.y + self.height + padding > other.y - padding
        )

    def to_dict(self):
        return {
            "id": self.id,
            "x": round(self.x, 2),
            "y": round(self.y, 2),
            "width": self.width,
            "height": self.height,
            "center": (round(self.center()[0], 2), round(self.center()[1], 2)),
        }



class Dungeon:

    def __init__(self, center=(400, 400), radius=300):
        self.center = center
        self.radius = radius
        self.rooms = []
        self.main_rooms = []
        self.edges = []
        self.graph = {}

    def generate_rooms(self, num_rooms, min_size, max_size):
        self.rooms = []
        for i in range(num_rooms):
            w = random.randint(min_size, max_size)
            h = random.randint(min_size, max_size)
            r = self.radius * math.sqrt(random.random())
            theta = random.uniform(0, 2 * math.pi)

            x = round(self.center[0] + r * math.cos(theta) - w / 2.0)
            y = round(self.center[1] + r * math.sin(theta) - h / 2.0)
            self.rooms.append(Room(i, x, y, w, h))

    def separate_rooms(self, push_strength=2.0, max_iterations=1000):
        for _ in range(max_iterations):
            separated = True
            for i in range(len(self.rooms)):
                for j in range(i + 1, len(self.rooms)):
                    r1, r2 = self.rooms[i], self.rooms[j]
                    if r1.overlaps(r2):
                        separated = False
                        c1, c2 = r1.center(), r2.center()
                        dx, dy = c1[0] - c2[0], c1[1] - c2[1]
                        dist = math.hypot(dx, dy)

                        if dist == 0:
                            nx, ny = 1.0, 0.0
                        else:
                            nx, ny = round(dx / dist), round(dy / dist)

                        r1.x += nx * push_strength
                        r1.y += ny * push_strength
                        r2.x -= nx * push_strength
                        r2.y -= ny * push_strength
            if separated:
                break

    def filter_main_rooms(self, min_w, min_h):
        self.main_rooms = [
            r for r in self.rooms if r.width >= min_w and r.height >= min_h
        ]
        for idx, room in enumerate(self.main_rooms):
            room.id = idx

    def build_mst(self):
        """Computes Delaunay triangulation and Kruskal's MST on separated rooms."""
        self.edges = []
        if len(self.main_rooms) < 2:
            return self.edges

        candidate_graph = nx.Graph()
        for room in self.main_rooms:
            cx, cy = room.center()
            candidate_graph.add_node(
                room.id,
                x=round(room.x, 2),
                y=round(room.y, 2),
                width=room.width,
                height=room.height,
                center=(round(cx, 2), round(cy, 2)),
            )

        if len(self.main_rooms) == 2:
            c0 = self.main_rooms[0].center()
            c1 = self.main_rooms[1].center()
            candidate_graph.add_edge(0, 1, weight=round(math.hypot(c1[0] - c0[0], c1[1] - c0[1]), 2))
        else:
            points = [room.center() for room in self.main_rooms]
            tri = Delaunay(points)
            for simplex in tri.simplices:
                for i in range(3):
                    u = int(self.main_rooms[int(simplex[i])].id)
                    v = int(self.main_rooms[int(simplex[(i + 1) % 3])].id)

                    if u != v and not candidate_graph.has_edge(u, v):
                        cu = self.main_rooms[u].center()
                        cv = self.main_rooms[v].center()
                        candidate_graph.add_edge(
                            u, v, weight=round(math.hypot(cv[0] - cu[0], cv[1] - cu[1]), 2)
                        )

        mst = nx.minimum_spanning_tree(candidate_graph, weight="weight")
        self.edges = [tuple(sorted((int(u), int(v)))) for u, v in mst.edges()]
        return self.edges


    def pack_along_mst(self, min_shared_edge=20.0, slide_step=4.0):
        if len(self.main_rooms) < 2:
            return

        tree = nx.Graph()
        tree.add_nodes_from(r.id for r in self.main_rooms)
        tree.add_edges_from(self.edges)

        cx = sum(r.center()[0] for r in self.main_rooms) / len(self.main_rooms)
        cy = sum(r.center()[1] for r in self.main_rooms) / len(self.main_rooms)
        root = min(
            self.main_rooms,
            key=lambda r: math.hypot(r.center()[0] - cx, r.center()[1] - cy),
        )

        placed = {root.id}
        queue = deque([root.id])

        while queue:
            parent_id = queue.popleft()
            parent = self.main_rooms[parent_id]

            for child_id in tree.neighbors(parent_id):
                if child_id in placed:
                    continue

                child = self.main_rooms[child_id]
                self._snap_child_to_parent(parent, child, placed, min_shared_edge, slide_step)
                placed.add(child_id)
                queue.append(child_id)
    
    def _snap_child_to_parent(self, parent, child, placed_ids, min_overlap, slide_step):
        """Finds a non-overlapping position for `child` flush against one of `parent`'s 4 edges."""
        pcx, pcy = parent.center()
        ccx, ccy = child.center()
        dx, dy = ccx - pcx, ccy - pcy

        # Rank preferred walls based on child's original angle relative to parent
        sides = []
        if abs(dx) >= abs(dy):
            sides.append("right" if dx >= 0 else "left")
            sides.append("bottom" if dy >= 0 else "top")
            sides.append("top" if dy >= 0 else "bottom")
            sides.append("left" if dx >= 0 else "right")
        else:
            sides.append("bottom" if dy >= 0 else "top")
            sides.append("right" if dx >= 0 else "left")
            sides.append("left" if dx >= 0 else "right")
            sides.append("top" if dy >= 0 else "bottom")

        placed_rooms = [self.main_rooms[pid] for pid in placed_ids]

        for side in sides:
            candidates = self._generate_wall_candidates(
                parent, child, side, min_overlap, slide_step
            )
            for cand_x, cand_y in candidates:
                child.x, child.y = cand_x, cand_y
                if not any(
                    child.overlaps(other, padding=-1) for other in placed_rooms
                ):
                    return

    def _generate_wall_candidates(self, parent, child, side, min_overlap, slide_step):
        """Generates candidate (x, y) positions along `side` sorted closest to child's original center."""
        candidates = []
        orig_cx, orig_cy = child.center()

        if side in ("left", "right"):
            fixed_x = (
                (parent.x - child.width)
                if side == "left"
                else (parent.x + parent.width)
            )
            min_y = parent.y - child.height + min_overlap
            max_y = parent.y + parent.height - min_overlap
            if min_y > max_y:
                mid_y = parent.y + round((parent.height - child.height) / 2.0)
                return [(fixed_x, mid_y)]

            y = min_y
            while y <= max_y:
                candidates.append((fixed_x, y))
                y += slide_step
            candidates.sort(
                key=lambda pos: abs((pos[1] + child.height / 2.0) - orig_cy)
            )

        else:  # top or bottom
            fixed_y = (
                (parent.y - child.height)
                if side == "top"
                else (parent.y + parent.height)
            )
            min_x = parent.x - child.width + min_overlap
            max_x = parent.x + parent.width - min_overlap
            if min_x > max_x:
                mid_x = parent.x + round((parent.width - child.width) / 2.0)
                return [(mid_x, fixed_y)]

            x = min_x
            while x <= max_x + 1e-6:
                candidates.append((x, fixed_y))
                x += slide_step
            candidates.sort(key=lambda pos: abs((pos[0] + child.width / 2.0) - orig_cx))

        return candidates

    def finalize_graph(self):
        g = nx.Graph()
        for room in self.main_rooms:
            cx, cy = room.center()
            g.add_node(
                room.id,
                x=round(room.x, 2),
                y=round(room.y, 2),
                width=room.width,
                height=room.height,
                center=(round(cx, 2), round(cy, 2)),
            )

        for id1, id2 in self.edges:
            r1, r2 = self.main_rooms[id1], self.main_rooms[id2]
            c1, c2 = r1.center(), r2.center()

            g.add_edge(
                id1,
                id2,
                weight=round(math.hypot(c2[0] - c1[0], c2[1] - c1[1]), 2),
                shared_edge=self._compute_shared_edge(r1, r2)
            )

        self.graph = g
        return self.graph

    def _compute_shared_edge(self, r1, r2, eps=1e-2):
        """Returns the line segment [(x1, y1), (x2, y2)] where two touching rooms meet."""
        if abs((r1.x + r1.width) - r2.x) <= eps or abs((r2.x + r2.width) - r1.x) <= eps:
            wall_x = r2.x if abs((r1.x + r1.width) - r2.x) <= eps else r1.x
            y_start = max(r1.y, r2.y)
            y_end = min(r1.y + r1.height, r2.y + r2.height)
            if y_end > y_start:
                return [
                    (round(wall_x, 2), round(y_start, 2)),
                    (round(wall_x, 2), round(y_end, 2)),
                ]

        if (
            abs((r1.y + r1.height) - r2.y) <= eps
            or abs((r2.y + r2.height) - r1.y) <= eps
        ):
            wall_y = r2.y if abs((r1.y + r1.height) - r2.y) <= eps else r1.y
            x_start = max(r1.x, r2.x)
            x_end = min(r1.x + r1.width, r2.x + r2.width)
            if x_end > x_start:
                return [
                    (round(x_start, 2), round(wall_y, 2)),
                    (round(x_end, 2), round(wall_y, 2)),
                ]

        return None
