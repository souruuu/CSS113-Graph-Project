"""Prim's algorithm for a weighted undirected graph."""

import heapq

from src.graph import Graph


def _validate_start(graph: Graph, start: int) -> None:
    if not isinstance(start, int) or isinstance(start, bool) or not 0 <= start < graph.n:
        raise ValueError("Start vertex must be an integer in the graph.")


def prim(graph: Graph, start: int) -> dict[str, object]:
    """Return the minimum spanning tree or forest rooted from ``start``.

    Prim's algorithm builds the component containing ``start`` first.  It then
    starts each remaining disconnected component from its lowest-numbered
    unvisited vertex, so every vertex is represented in the returned forest.
    """
    _validate_start(graph, start)

    visited: set[int] = set()
    selected_edges: list[tuple[int, int, int]] = []
    components: list[list[int]] = []
    next_component_start = start

    while len(visited) < graph.n:
        component: list[int] = []
        heap: list[tuple[int, int, int, int, int]] = []

        visited.add(next_component_start)
        component.append(next_component_start)
        _add_candidate_edges(graph, next_component_start, visited, heap)

        while heap:
            weight, low_vertex, high_vertex, _, destination = heapq.heappop(heap)
            if destination in visited:
                continue

            visited.add(destination)
            component.append(destination)
            selected_edges.append((low_vertex, high_vertex, weight))
            _add_candidate_edges(graph, destination, visited, heap)

        components.append(sorted(component))
        if len(visited) < graph.n:
            next_component_start = next(vertex for vertex in range(graph.n) if vertex not in visited)

    selected_edges.sort(key=lambda edge: (edge[2], edge[0], edge[1]))
    components.sort(key=lambda component: component[0])
    component_count = len(components)

    return {
        "status": "mst" if component_count == 1 else "msf",
        "edges": selected_edges,
        "total_weight": sum(weight for _, _, weight in selected_edges),
        "component_count": component_count,
        "components": components,
    }


def _add_candidate_edges(
    graph: Graph,
    vertex: int,
    visited: set[int],
    heap: list[tuple[int, int, int, int, int]],
) -> None:
    """Add edges from one visited vertex to currently unvisited neighbors."""
    for neighbor, weight in graph.adjacency[vertex]:
        if neighbor not in visited:
            low_vertex, high_vertex = sorted((vertex, neighbor))
            heapq.heappush(
                heap,
                (weight, low_vertex, high_vertex, vertex, neighbor),
            )
