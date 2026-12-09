import json
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


def visualize_dungeon_json(
    json_source,
    title="Dungeon Graph",
    room_color="#4ea8de",
    edge_color="#ffd166",
    bg_color="#1b1f24",
    save_path=None,
):
    if isinstance(json_source, (str, Path)):
        with open(json_source, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = json_source

    rooms = data.get("rooms", {})
    edges = data.get("edges", [])

    fig, ax = plt.subplots(figsize=(8, 8))
    # fig.patch.set_facecolor(bg_color)
    ax.set_facecolor(bg_color)

    # Normalize keys in case JSON serialized integer IDs as strings
    room_lookup = {int(rid): info for rid, info in rooms.items()}

    # 1. Draw rooms
    for rid, info in room_lookup.items():
        d = info["data"]
        rect = Rectangle(
            (d["x"], d["y"]),
            d["width"],
            d["height"],
            facecolor=room_color,
            edgecolor="#ffffff",
            linewidth=1.2,
            alpha=0.85,
            zorder=2,
        )
        ax.add_patch(rect)

        cx, cy = d.get("center", (d["x"] + d["width"] / 2, d["y"] + d["height"] / 2))
        ax.text(
            cx,
            cy,
            str(rid),
            color="#ffffff",
            fontsize=9,
            fontweight="bold",
            ha="center",
            va="center",
            zorder=4,
        )

    # 2. Draw edges between connected rooms
    drawn_edges = set()
    for edge in edges:
        id1, id2 = int(edge[0]), int(edge[1])
        key = tuple(sorted((id1, id2)))
        if key in drawn_edges or id1 not in room_lookup or id2 not in room_lookup:
            continue
        drawn_edges.add(key)

        d1 = room_lookup[id1]["data"]
        d2 = room_lookup[id2]["data"]
        c1 = d1.get("center", (d1["x"] + d1["width"] / 2, d1["y"] + d1["height"] / 2))
        c2 = d2.get("center", (d2["x"] + d2["width"] / 2, d2["y"] + d2["height"] / 2))

        ax.plot(
            [c1[0], c2[0]],
            [c1[1], c2[1]],
            color=edge_color,
            linewidth=1.8,
            zorder=3,
        )

    # 3. Match screen-style top-left origin and aspect ratio
    ax.set_aspect("equal", adjustable="box")
    ax.invert_yaxis()
    ax.autoscale_view()
    ax.set_title(title, color="#ffffff", pad=12)
    ax.tick_params(colors="#adb5bd")
    for spine in ax.spines.values():
        spine.set_edgecolor("#495057")

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, facecolor=bg_color)
    plt.show()

if __name__ == "__main__":
    visualize_dungeon_json("./dungeon_graph.json")