"""Deterministic traversals of a weighted undirected graph."""

from collections import deque

from src.graph import Graph


def _validate_start(graph: Graph, start: int) -> None:
    if not isinstance(start, int) or isinstance(start, bool) or not 0 <= start < graph.n:
        raise ValueError(f"Start vertex must be an integer from 0 to {graph.n - 1}.")


def dfs(graph: Graph, start: int) -> dict:
    """Return the depth-first visit order and discovery edges from start."""
    _validate_start(graph, start)
    visited = {start}
    visit_order = [start]
    tree_edges: list[tuple[int, int]] = []
    stack = [(start, 0)]

    while stack:
        vertex, next_neighbor_index = stack[-1]
        neighbors = graph.adjacency[vertex]
        if next_neighbor_index == len(neighbors):
            stack.pop()
            continue

        neighbor, _ = neighbors[next_neighbor_index]
        # Resume at the following neighbor when backtracking to this vertex.
        stack[-1] = (vertex, next_neighbor_index + 1)
        if neighbor in visited:
            continue

        visited.add(neighbor)
        visit_order.append(neighbor)
        tree_edges.append((vertex, neighbor))
        stack.append((neighbor, 0))

    return {"visit_order": visit_order, "tree_edges": tree_edges}


def bfs(graph: Graph, start: int) -> dict:
    """Return the breadth-first visit order and discovery edges from start."""
    _validate_start(graph, start)
    visited = {start}
    visit_order: list[int] = []
    tree_edges: list[tuple[int, int]] = []
    queue = deque([start])

    while queue:
        vertex = queue.popleft()
        visit_order.append(vertex)
        for neighbor, _ in graph.adjacency[vertex]:
            if neighbor in visited:
                continue

            visited.add(neighbor)
            tree_edges.append((vertex, neighbor))
            queue.append(neighbor)

    return {"visit_order": visit_order, "tree_edges": tree_edges}
