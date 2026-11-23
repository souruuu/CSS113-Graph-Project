"""Dijkstra's shortest-path algorithm for weighted undirected graphs."""

import heapq


_NEGATIVE_WEIGHT_ERROR = "Dijkstra cannot process negative edge weights."


def _is_integer(value: object) -> bool:
    """Return whether value is an integer vertex ID (excluding bool)."""
    return isinstance(value, int) and not isinstance(value, bool)


def dijkstra(graph, source: int, destination: int) -> dict:
    """Return a shortest path and its weight, or an unreachable result.

    Vertex IDs and all graph edge weights are validated before the search.
    The graph is only read and is never modified.
    """
    if not _is_integer(source) or not 0 <= source < graph.n:
        raise ValueError("Source vertex must be an integer within the graph.")
    if not _is_integer(destination) or not 0 <= destination < graph.n:
        raise ValueError("Destination vertex must be an integer within the graph.")

    # Validate all edges before handling even the source == destination case.
    if any(weight < 0 for _, _, weight in graph.edges):
        raise ValueError(_NEGATIVE_WEIGHT_ERROR)

    if source == destination:
        return {"status": "success", "path": [source], "total_weight": 0}

    distances: list[int | None] = [None] * graph.n
    predecessors: list[int | None] = [None] * graph.n
    distances[source] = 0
    queue: list[tuple[int, int]] = [(0, source)]

    while queue:
        distance, vertex = heapq.heappop(queue)
        if distance != distances[vertex]:
            continue
        if vertex == destination:
            break

        for neighbor, weight in graph.adjacency[vertex]:
            candidate = distance + weight
            known_distance = distances[neighbor]
            if known_distance is None or candidate < known_distance:
                distances[neighbor] = candidate
                predecessors[neighbor] = vertex
                heapq.heappush(queue, (candidate, neighbor))

    if distances[destination] is None:
        return {"status": "unreachable", "path": [], "total_weight": None}

    path = []
    vertex = destination
    while vertex is not None:
        path.append(vertex)
        if vertex == source:
            break
        vertex = predecessors[vertex]
    path.reverse()

    return {
        "status": "success",
        "path": path,
        "total_weight": distances[destination],
    }
