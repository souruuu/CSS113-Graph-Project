"""Interactive command-line interface for the graph algorithms."""

import argparse
import importlib
import sys
from pathlib import Path

from src import graph as graph_module
from src.display import format_result
from src.dijkstra import dijkstra


def load_graph(path):
    """Load a graph with the project's loader, or use its builder as fallback."""
    loader = getattr(graph_module, "load_graph", None)
    if loader is not None:
        return loader(path)

    source = Path(path)
    try:
        lines = [line.split() for line in source.read_text(encoding="utf-8").splitlines()]
    except OSError as exc:
        raise ValueError(f"Cannot read graph file '{source}': {exc}") from exc

    records = [fields for fields in lines if fields]
    if not records or len(records[0]) != 2:
        raise ValueError("Graph header must contain exactly N and M.")
    try:
        n, declared_edges = map(int, records[0])
    except ValueError as exc:
        raise ValueError("Graph header values N and M must be integers.") from exc
    if declared_edges < 0:
        raise ValueError("Declared edge count M cannot be negative.")

    edge_records = records[1:]
    if len(edge_records) != declared_edges:
        raise ValueError(
            f"Declared {declared_edges} edges but found {len(edge_records)} records."
        )

    edges = []
    for index, fields in enumerate(edge_records, start=1):
        if len(fields) != 3:
            raise ValueError(f"Edge record {index} must contain exactly u, v, and w.")
        try:
            edges.append(tuple(map(int, fields)))
        except ValueError as exc:
            raise ValueError(f"Edge record {index} must contain integers.") from exc

    return graph_module.build_graph(n, edges)


def _prompt_integer(prompt, label):
    while True:
        value = input(prompt).strip()
        try:
            return int(value)
        except ValueError:
            print(f"Invalid {label}: enter an integer.")


def _prompt_vertex(graph, label):
    value = input(f"{label} vertex (0-{graph.n - 1}): ").strip()
    try:
        vertex = int(value)
    except ValueError:
        print(f"Invalid {label} vertex: enter an integer.")
        return None
    if not 0 <= vertex < graph.n:
        print(f"Vertex must be between 0 and {graph.n - 1}.")
        return None
    return vertex


def _menu():
    print("\n1. DFS\n2. BFS\n3. Dijkstra\n4. Prim\n5. Kruskal\n0. Exit")
    return _prompt_integer("Choose an option: ", "menu choice")


def _get_algorithm(choice):
    if choice == 1:
        module_name, function_name = "src.traversal", "dfs"
    elif choice == 2:
        module_name, function_name = "src.traversal", "bfs"
    elif choice == 3:
        return dijkstra
    elif choice == 4:
        module_name, function_name = "src.prim", "prim"
    elif choice == 5:
        module_name, function_name = "src.kruskal", "kruskal"
    else:
        return None

    module = importlib.import_module(module_name)
    return getattr(module, function_name)


def _run_algorithm(choice, graph):
    names = {1: "DFS", 2: "BFS", 3: "Dijkstra", 4: "Prim", 5: "Kruskal"}
    try:
        algorithm = _get_algorithm(choice)
    except ImportError:
        module_name = {1: "traversal", 2: "traversal", 4: "prim", 5: "kruskal"}[choice]
        print(f"The {module_name} module is waiting for teammate integration.")
        return

    if choice in (1, 2, 4):
        start = _prompt_vertex(graph, "start")
        if start is None:
            return
        arguments = {"start": start}
        call_arguments = (graph, start)
    elif choice == 3:
        source = _prompt_vertex(graph, "source")
        if source is None:
            return
        destination = _prompt_vertex(graph, "destination")
        if destination is None:
            return
        arguments = {"source": source, "destination": destination}
        call_arguments = (graph, source, destination)
    else:
        arguments = {}
        call_arguments = (graph,)

    try:
        result = algorithm(*call_arguments)
    except ValueError as exc:
        print(str(exc))
        return

    print(format_result(names[choice], arguments, result))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run graph algorithms interactively.")
    parser.add_argument("graph_file", help="path to the graph input text file")
    args = parser.parse_args(argv)

    try:
        graph = load_graph(args.graph_file)
    except (OSError, ValueError) as exc:
        print(f"Failed to load graph: {exc}", file=sys.stderr)
        return 1

    while True:
        try:
            choice = _menu()
        except EOFError:
            return 0
        if choice == 0:
            return 0
        if choice not in range(1, 6):
            print("Invalid menu choice: choose a number from 0 to 5.")
            continue
        _run_algorithm(choice, graph)


if __name__ == "__main__":
    raise SystemExit(main())
