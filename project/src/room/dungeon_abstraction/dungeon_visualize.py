import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import networkx as nx


def visualize_nx_graph(
    graph: nx.Graph,
    title: str = "Dungeon Layout Graph",
    room_fill: str = "#2b5b84",
    room_border: str = "#f1f3f5",
    shared_edge_color: str = "#ffd43b",
    center_link_color: str = "#748ffc",
    bg_color: str = "#16191f",
    show_shared_edges: bool = True,
    show_center_links: bool = False,
    show_edge_weights: bool = False,
    save_path: str | None = None,
):
    """Renders a NetworkX dungeon graph directly onto a Matplotlib canvas."""
    if not isinstance(graph, nx.Graph):
        raise TypeError(
            f"Expected a networkx.Graph instance, got {type(graph).__name__}"
        )

    fig, ax = plt.subplots(figsize=(8, 8))
    fig.patch.set_facecolor(bg_color)
    ax.set_facecolor(bg_color)

    centers = {}

    # 1. Render room rectangles and ID labels from graph nodes
    for node_id, attrs in graph.nodes(data=True):
        x = float(attrs["x"])
        y = float(attrs["y"])
        w = float(attrs["width"])
        h = float(attrs["height"])

        if "center" in attrs and attrs["center"] is not None:
            cx, cy = float(attrs["center"][0]), float(attrs["center"][1])
        else:
            cx, cy = x + w / 2.0, y + h / 2.0

        centers[node_id] = (cx, cy)

        rect = Rectangle(
            (x, y),
            w,
            h,
            facecolor=room_fill,
            edgecolor=room_border,
            linewidth=1.4,
            alpha=0.9,
            zorder=2,
        )
        ax.add_patch(rect)

        ax.text(
            cx,
            cy,
            str(node_id),
            color="#ffffff",
            fontsize=9,
            fontweight="bold",
            ha="center",
            va="center",
            zorder=5,
        )

    # 2. Render graph edges
    for u, v, edge_attrs in graph.edges(data=True):
        if u not in centers or v not in centers:
            continue

        ucx, ucy = centers[u]
        vcx, vcy = centers[v]

        if show_center_links:
            ax.plot(
                [ucx, vcx],
                [ucy, vcy],
                color=center_link_color,
                linestyle="--",
                linewidth=1.1,
                alpha=0.7,
                zorder=3,
            )

        shared = edge_attrs.get("shared_edge")
        if show_shared_edges and shared and len(shared) == 2:
            (sx1, sy1), (sx2, sy2) = shared
            ax.plot(
                [sx1, sx2],
                [sy1, sy2],
                color=shared_edge_color,
                linewidth=3.2,
                zorder=4,
            )

        if show_edge_weights and "weight" in edge_attrs:
            mid_x = (ucx + vcx) / 2.0
            mid_y = (ucy + vcy) / 2.0
            ax.text(
                mid_x,
                mid_y,
                f"{edge_attrs['weight']:.1f}",
                color="#ced4da",
                fontsize=7.5,
                ha="center",
                va="center",
                bbox=dict(
                    boxstyle="round,pad=0.15",
                    facecolor=bg_color,
                    edgecolor="none",
                    alpha=0.75,
                ),
                zorder=6,
            )

    ax.set_aspect("equal", adjustable="box")
    ax.invert_yaxis()
    ax.autoscale_view()
    ax.set_title(title, color="#ffffff", pad=12)
    ax.tick_params(colors="#adb5bd")
    for spine in ax.spines.values():
        spine.set_edgecolor("#343a40")

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, facecolor=bg_color)
    plt.show()
