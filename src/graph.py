"""Data model, builder, and file loader for a weighted undirected simple graph."""

from collections.abc import Iterable, Mapping, Set
from os import PathLike


class Graph:
    """Store the edge list and neighbors, initially empty for each vertex."""

    def __init__(self, n: int) -> None:
        self.n = n
        self.adjacency: list[list[tuple[int, int]]] = [[] for _ in range(n)]
        self.edges: list[tuple[int, int, int]] = []


def _is_integer(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def build_graph(n: int, edges: Iterable[Iterable[int]]) -> Graph:
    """Build a graph with canonical edges and ascending neighbor IDs.

    Raise ValueError when the vertex count or an edge is invalid.
    """
    if not _is_integer(n) or n < 1:
        raise ValueError("Vertex count must be an integer greater than zero.")

    if isinstance(edges, (str, bytes, bytearray)):
        raise ValueError("Edges must be an iterable of edge records.")
    try:
        records = enumerate(edges, start=1)
    except TypeError as exc:
        raise ValueError("Edges must be an iterable of edge records.") from exc

    graph = Graph(n)
    seen: set[tuple[int, int]] = set()
    for index, record in records:
        if isinstance(record, (str, bytes, bytearray, Mapping, Set)):
            raise ValueError(f"Edge record {index} must contain (u, v, w) in order.")
        try:
            u, v, weight = record
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Edge record {index} must contain exactly three fields.") from exc

        if not _is_integer(u) or not _is_integer(v):
            raise ValueError(f"Vertex IDs in edge record {index} must be integers.")
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError(f"Vertex ID out of range in edge record {index}.")
        if not _is_integer(weight):
            raise ValueError(f"Edge weight in edge record {index} must be an integer.")
        if u == v:
            raise ValueError(f"Self-loop at vertex {u} in edge record {index}.")

        u, v = min(u, v), max(u, v)
        pair = (u, v)
        if pair in seen:
            raise ValueError(f"Duplicate undirected edge {pair} in edge record {index}.")
        seen.add(pair)

        graph.edges.append((u, v, weight))
        graph.adjacency[u].append((v, weight))
        graph.adjacency[v].append((u, weight))

    for neighbors in graph.adjacency:
        neighbors.sort()
    return graph


def _parse_integer_fields(line: str, count: int, context: str) -> tuple[int, ...]:
    fields = line.split()
    if len(fields) != count:
        raise ValueError(f"{context}: expected exactly {count} fields.")
    try:
        return tuple(int(field) for field in fields)
    except ValueError as exc:
        raise ValueError(f"{context}: all fields must be integers.") from exc


def load_graph(path: str | PathLike[str]) -> Graph:
    """Read a UTF-8 graph file and return a validated Graph.

    Raise ValueError when the file cannot be read or its contents are invalid.
    """
    try:
        with open(path, encoding="utf-8") as source:
            records = (
                (line_number, line)
                for line_number, line in enumerate(source, start=1)
                if line.strip()
            )
            header = next(records, None)
            if header is None:
                raise ValueError("missing graph header.")
            line_number, line = header
            context = f"invalid graph header at line {line_number}"
            n, edge_count = _parse_integer_fields(line, 2, context)
            if n < 1:
                raise ValueError(f"{context}: N must be at least 1.")
            if not 0 <= edge_count <= n * (n - 1) // 2:
                raise ValueError(f"{context}: M must be between 0 and N*(N-1)//2.")

            edges: list[tuple[int, int, int]] = []
            for line_number, line in records:
                if len(edges) == edge_count:
                    raise ValueError(
                        f"edge count mismatch: expected {edge_count} records, "
                        f"found an extra record at line {line_number}."
                    )
                context = f"invalid edge record at line {line_number}"
                u, v, weight = _parse_integer_fields(line, 3, context)
                edges.append((u, v, weight))

            if len(edges) != edge_count:
                raise ValueError(
                    f"edge count mismatch: expected {edge_count} records, found {len(edges)}."
                )

        return build_graph(n, edges)
    except UnicodeDecodeError as exc:
        raise ValueError(f"{path}: invalid UTF-8 in graph file.") from exc
    except OSError as exc:
        raise ValueError(f"cannot read graph file {path}: {exc.strerror or exc}.") from exc
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc
