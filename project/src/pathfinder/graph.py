import igraph


class LevelGraph:
    def __init__(self):
        self.graph = igraph.Graph(directed=True)

    # Creates a node in the graph where pos is the tile position tuple (x,y) and right, left and landing are flags that specifies the type(s) the node is of.
    def create_node(self, pos, left=False, right=False, landing=False):
        node = self.graph.add_vertex(
            pos=pos, left_node=left, right_node=right, landing_node=landing
        )
        return node

    def create_edge(self, source, destination, bidirectional=True):
        self.graph.add_edge(source, destination)

        if bidirectional:
            self.graph.add_edge(destination, source)

    def get_nodes(self):
        return self.graph.vs

    def get_edges(self):
        return self.graph.es

    def node_exists(self, pos):
        return "pos" in self.graph.vertex_attributes() and pos in self.graph.vs["pos"]

    def edge_exists(self, source, destination):
        return self.graph.are_adjacent(source, destination)

    def get_node_by_id(self, node_id):
        return self.graph.vs[node_id]

    def get_node_by_pos(self, pos):

        for node in self.graph.vs:
            if node["pos"] == pos:
                return node

        return None

    def get_node_neighbors(self, node_id):
        return list(set(self.graph.neighbors(node_id, mode="out")))

    def delete_edge(self, source, destination):
        self.graph.delete_edges([(source, destination)])

    def apply_bfs(self, start_node, mode="OUT"):
        return set(self.graph.bfs(start_node, mode=mode)[0])


# graph = LevelGraph()

# n1 = graph.create_node((10, 20))
# n2 = graph.create_node((10, 40))
# graph.create_edge(n1, n2)
# print(graph.graph.vcount())
# print(graph.graph.ecount())
