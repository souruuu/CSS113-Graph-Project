import unittest
from collections import Counter

from src.graph import Graph, build_graph


class GraphBuilderTests(unittest.TestCase):
    def assert_graph(self, graph, n, expected_edges):
        self.assertIsInstance(graph, Graph)
        self.assertEqual(graph.n, n)
        self.assertEqual(len(graph.adjacency), n)
        self.assertCountEqual(graph.edges, expected_edges)

        pairs = set()
        expected_entries = Counter()
        for u, v, weight in graph.edges:
            self.assertTrue(0 <= u < v < n)
            self.assertNotIn((u, v), pairs)
            pairs.add((u, v))
            expected_entries[u, v, weight] += 1
            expected_entries[v, u, weight] += 1

        actual_entries = Counter()
        for u, neighbors in enumerate(graph.adjacency):
            neighbor_ids = [v for v, _ in neighbors]
            self.assertEqual(neighbor_ids, sorted(neighbor_ids))
            actual_entries.update((u, v, weight) for v, weight in neighbors)
        self.assertEqual(actual_entries, expected_entries)

    def test_sample_graph(self):
        edges = [(0, 1, 2), (0, 2, 5), (1, 2, 1), (1, 3, 4), (2, 4, 3), (3, 4, 2)]
        graph = build_graph(5, edges)

        self.assert_graph(graph, 5, edges)
        self.assertEqual(graph.adjacency, [
            [(1, 2), (2, 5)],
            [(0, 2), (2, 1), (3, 4)],
            [(0, 5), (1, 1), (4, 3)],
            [(1, 4), (4, 2)],
            [(2, 3), (3, 2)],
        ])

    def test_single_vertex(self):
        graph = build_graph(1, [])
        self.assert_graph(graph, 1, [])
        self.assertEqual(graph.adjacency, [[]])

    def test_multiple_vertices_without_edges(self):
        graph = build_graph(3, ())
        self.assert_graph(graph, 3, [])
        self.assertEqual(graph.adjacency, [[], [], []])
        self.assertIsNot(graph.adjacency[0], graph.adjacency[1])

    def test_disconnected_graph_with_isolated_vertices(self):
        edges = ((0, 1, 2), (3, 4, 3))
        graph = build_graph(6, edges)
        self.assert_graph(graph, 6, edges)
        self.assertEqual(graph.adjacency[2], [])
        self.assertEqual(graph.adjacency[5], [])

    def test_preserves_signed_integer_weights(self):
        for weight in (-4, 0, 2**100):
            with self.subTest(weight=weight):
                self.assert_graph(build_graph(2, [(0, 1, weight)]), 2, [(0, 1, weight)])

    def test_canonicalizes_reversed_edge(self):
        self.assert_graph(build_graph(3, [(2, 0, 5)]), 3, [(0, 2, 5)])

    def test_neighbor_order_is_independent_of_input_order(self):
        edges = [(0, 3, 8), (2, 0, 5), (1, 0, 2)]
        first = build_graph(4, edges)
        second = build_graph(4, reversed(edges))
        expected_edges = [(0, 1, 2), (0, 2, 5), (0, 3, 8)]

        self.assert_graph(first, 4, expected_edges)
        self.assert_graph(second, 4, expected_edges)
        self.assertEqual(first.adjacency[0], [(1, 2), (2, 5), (3, 8)])
        self.assertEqual(first.adjacency, second.adjacency)

    def test_accepts_generator_and_single_pass_iterable(self):
        edges = [(0, 1, 2), (1, 2, 3)]

        class SinglePassEdges:
            def __iter__(self):
                if hasattr(self, "iterator"):
                    raise AssertionError("Edges iterated more than once")
                self.iterator = iter(edges)
                return self.iterator

        self.assert_graph(build_graph(3, (edge for edge in edges)), 3, edges)
        self.assert_graph(build_graph(3, SinglePassEdges()), 3, edges)

    def test_input_records_and_graph_are_independent(self):
        record = [2, 0, -1]
        edges = [record, [1, 0, 2]]
        expected = [(0, 2, -1), (0, 1, 2)]
        graph = build_graph(3, edges)

        self.assertEqual(edges, [[2, 0, -1], [1, 0, 2]])
        record[2] = 99
        edges.clear()
        self.assert_graph(graph, 3, expected)

    def test_rejects_invalid_vertex_count(self):
        for n in (0, -1, 3.0, "3", None, False, True):
            with self.subTest(n=n):
                with self.assertRaisesRegex(ValueError, "Vertex count"):
                    build_graph(n, [])

    def test_rejects_out_of_range_vertex_ids(self):
        for edge in ((-1, 1, 2), (0, -1, 2), (3, 1, 2), (0, 3, 2)):
            with self.subTest(edge=edge):
                with self.assertRaisesRegex(ValueError, "out of range"):
                    build_graph(3, [edge])

    def test_rejects_non_integer_vertex_ids(self):
        for vertex in (0.0, "0", None, False, True):
            for edge in ((vertex, 2, 4), (2, vertex, 4)):
                with self.subTest(edge=edge):
                    with self.assertRaisesRegex(ValueError, "Vertex IDs"):
                        build_graph(3, [edge])

    def test_rejects_non_integer_weights(self):
        for weight in (1.0, "1", None, False, True):
            with self.subTest(weight=weight):
                with self.assertRaisesRegex(ValueError, "weight"):
                    build_graph(2, [(0, 1, weight)])

    def test_rejects_self_loop(self):
        with self.assertRaisesRegex(ValueError, "Self-loop"):
            build_graph(3, [(1, 1, 2)])

    def test_rejects_duplicate_pairs_regardless_of_orientation_or_weight(self):
        for duplicate in ((0, 2, 5), (2, 0, 5), (0, 2, 9), (2, 0, 9)):
            with self.subTest(duplicate=duplicate):
                with self.assertRaisesRegex(ValueError, "Duplicate"):
                    build_graph(3, [(0, 2, 5), duplicate])

    def test_rejects_wrong_number_of_edge_fields(self):
        for edge in ((), (0, 1), (0, 1, 2, 3)):
            with self.subTest(edge=edge):
                with self.assertRaisesRegex(ValueError, "Edge record 2"):
                    build_graph(3, [(0, 1, 2), edge])

    def test_rejects_malformed_edge_records(self):
        for edge in (None, 12, "012", b"\x00\x01\x02", {0, 1, 2}, {0: 0, 1: 1, 2: 2}):
            with self.subTest(edge=edge):
                with self.assertRaisesRegex(ValueError, "Edge record 1"):
                    build_graph(3, [edge])

    def test_rejects_invalid_edge_collection(self):
        for edges in (None, 42, "", b""):
            with self.subTest(edges=edges):
                with self.assertRaisesRegex(ValueError, "Edges must be"):
                    build_graph(3, edges)

    def test_enforces_simple_graph_capacity(self):
        edges = [(0, 1, 5), (0, 2, 6), (1, 2, 7)]
        self.assert_graph(build_graph(3, edges), 3, edges)
        with self.assertRaises(ValueError):
            build_graph(3, [*edges, (2, 1, 8)])


if __name__ == "__main__":
    unittest.main()
