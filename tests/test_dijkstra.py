import unittest
from pathlib import Path

from src.dijkstra import dijkstra
from src.graph import build_graph


TEST_DATA = Path(__file__).resolve().parents[1] / "test_data"


def load_fixture(name):
    lines = (TEST_DATA / name).read_text(encoding="utf-8").splitlines()
    n, _ = map(int, lines[0].split())
    edges = [tuple(map(int, line.split())) for line in lines[1:]]
    return build_graph(n, edges)


class DijkstraTests(unittest.TestCase):
    def test_tc09_sample_shortest_path(self):
        self.assertEqual(
            dijkstra(load_fixture("sample.txt"), 0, 4),
            {"status": "success", "path": [0, 1, 2, 4], "total_weight": 6},
        )

    def test_tc10_rejects_negative_edge(self):
        with self.assertRaisesRegex(
            ValueError, "^Dijkstra cannot process negative edge weights\\.$"
        ):
            dijkstra(load_fixture("negative.txt"), 0, 3)

    def test_tc11_unreachable_destination(self):
        self.assertEqual(
            dijkstra(load_fixture("disconnected.txt"), 0, 4),
            {"status": "unreachable", "path": [], "total_weight": None},
        )

    def test_tc12_tied_shortest_paths_are_deterministic(self):
        graph = load_fixture("tie.txt")
        first = dijkstra(graph, 0, 3)
        second = dijkstra(graph, 0, 3)

        self.assertEqual(first, second)
        self.assertEqual(first["status"], "success")
        self.assertEqual(first["total_weight"], 2)
        self.assertEqual(first["path"], [0, 1, 3])

    def test_tc13_zero_weight_shortest_path(self):
        self.assertEqual(
            dijkstra(load_fixture("zero_weight.txt"), 0, 2),
            {"status": "success", "path": [0, 1, 2], "total_weight": 0},
        )

    def test_tc14_single_vertex_and_same_source_destination(self):
        self.assertEqual(
            dijkstra(load_fixture("single_vertex.txt"), 0, 0),
            {"status": "success", "path": [0], "total_weight": 0},
        )

    def test_rejects_invalid_source_and_destination(self):
        graph = load_fixture("sample.txt")
        for vertex in (-1, graph.n, 1.0, "1", None, True, False):
            with self.subTest(source=vertex):
                with self.assertRaises(ValueError):
                    dijkstra(graph, vertex, 0)
            with self.subTest(destination=vertex):
                with self.assertRaises(ValueError):
                    dijkstra(graph, 0, vertex)

    def test_checks_all_negative_edges_before_same_vertex_result(self):
        graph = build_graph(3, [(1, 2, -1)])
        with self.assertRaisesRegex(
            ValueError, "^Dijkstra cannot process negative edge weights\\.$"
        ):
            dijkstra(graph, 0, 0)

    def test_does_not_modify_graph(self):
        graph = load_fixture("sample.txt")
        original_edges = list(graph.edges)
        original_adjacency = [list(neighbors) for neighbors in graph.adjacency]

        dijkstra(graph, 0, 4)

        self.assertEqual(graph.edges, original_edges)
        self.assertEqual(graph.adjacency, original_adjacency)


if __name__ == "__main__":
    unittest.main()
