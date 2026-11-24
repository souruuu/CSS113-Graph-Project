"""Kruskal's algorithm for a weighted undirected graph."""

from src.dsu import DisjointSet
from src.graph import Graph


def kruskal(graph: Graph) -> dict[str, object]:
    """Return the minimum spanning tree or forest of ``graph``.

    The graph's canonical edge list is processed by increasing weight.  An
    edge is selected only when it merges two previously separate components.
    Disconnected graphs produce a minimum spanning forest that includes every
    isolated vertex.
    """
    disjoint_set = DisjointSet(graph.n)
    selected_edges: list[tuple[int, int, int]] = []

    for u, v, weight in sorted(graph.edges, key=lambda edge: (edge[2], edge[0], edge[1])):
        if disjoint_set.union(u, v):
            selected_edges.append((u, v, weight))

    components_by_root: dict[int, list[int]] = {}
    for vertex in range(graph.n):
        root = disjoint_set.find(vertex)
        components_by_root.setdefault(root, []).append(vertex)

    components = sorted(components_by_root.values(), key=lambda component: component[0])
    component_count = len(components)

    return {
        "status": "mst" if component_count == 1 else "msf",
        "edges": selected_edges,
        "total_weight": sum(weight for _, _, weight in selected_edges),
        "component_count": component_count,
        "components": components,
    }
