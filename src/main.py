"""Interactive command-line interface for the graph algorithms."""

import argparse
import sys

from src.display import format_result
from src.dijkstra import dijkstra
from src.graph import load_graph
from src.kruskal import kruskal
from src.prim import prim
from src.traversal import bfs, dfs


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


def _run_algorithm(choice, graph):
    name, algorithm = {
        1: ("DFS", dfs),
        2: ("BFS", bfs),
        3: ("Dijkstra", dijkstra),
        4: ("Prim", prim),
        5: ("Kruskal", kruskal),
    }[choice]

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
        print(format_result(name, arguments, result))
    except ValueError as exc:
        print(f"Error: {exc}")
        return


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
            if choice == 0:
                return 0
            if choice not in range(1, 6):
                print("Invalid menu choice: choose a number from 0 to 5.")
                continue
            _run_algorithm(choice, graph)
        except EOFError:
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
