import unittest
from contextlib import redirect_stdout
from io import StringIO
from sys import getrecursionlimit

from src.graph import build_graph
from src.traversal import bfs, dfs


SAMPLE_EDGES = ((0, 1, 2), (0, 2, 5), (1, 2, 1), (1, 3, 4), (2, 4, 3), (3, 4, 2))
DISCONNECTED_EDGES = ((0, 1, 2), (1, 2, 1), (3, 4, 3))


class TraversalTests(unittest.TestCase):
    def assert_traversal(self, graph, start, result, expected_order, expected_edges):
        self.assertEqual(result, {
            "visit_order": expected_order,
            "tree_edges": expected_edges,
        })
        order = result["visit_order"]
        tree_edges = result["tree_edges"]
        self.assertIsInstance(result, dict)
        self.assertIsInstance(order, list)
        self.assertIsInstance(tree_edges, list)
        self.assertEqual(order[0], start)
        self.assertTrue(all(type(vertex) is int for vertex in order))
        self.assertEqual(len(order), len(set(order)))
        self.assertEqual(len(tree_edges), len(order) - 1)
        self.assertEqual([child for _, child in tree_edges], order[1:])

        positions = {vertex: index for index, vertex in enumerate(order)}
        graph_pairs = {(u, v) for u, v, _ in graph.edges}
        for edge in tree_edges:
            self.assertIsInstance(edge, tuple)
            parent, child = edge
            self.assertIs(type(parent), int)
            self.assertIs(type(child), int)
            self.assertIn((min(parent, child), max(parent, child)), graph_pairs)
            self.assertLess(positions[parent], positions[child])

    def test_sample_dfs_tc01(self):
        graph = build_graph(5, SAMPLE_EDGES)
        self.assert_traversal(
            graph, 0, dfs(graph, 0),
            [0, 1, 2, 4, 3], [(0, 1), (1, 2), (2, 4), (4, 3)],
        )

    def test_sample_bfs_tc02(self):
        graph = build_graph(5, SAMPLE_EDGES)
        self.assert_traversal(
            graph, 0, bfs(graph, 0),
            [0, 1, 2, 3, 4], [(0, 1), (0, 2), (1, 3), (2, 4)],
        )

    def test_nonzero_start(self):
        graph = build_graph(5, SAMPLE_EDGES)
        self.assert_traversal(
            graph, 3, dfs(graph, 3),
            [3, 1, 0, 2, 4], [(3, 1), (1, 0), (0, 2), (2, 4)],
        )
        self.assert_traversal(
            graph, 3, bfs(graph, 3),
            [3, 1, 4, 0, 2], [(3, 1), (3, 4), (1, 0), (1, 2)],
        )

    def test_disconnected_graph_tc03(self):
        graph = build_graph(6, DISCONNECTED_EDGES)
        cases = (
            (0, [0, 1, 2], [(0, 1), (1, 2)]),
            (3, [3, 4], [(3, 4)]),
            (5, [5], []),
        )
        for search in (dfs, bfs):
            for start, order, edges in cases:
                with self.subTest(search=search.__name__, start=start):
                    self.assert_traversal(graph, start, search(graph, start), order, edges)

    def test_graphs_without_edges(self):
        for search in (dfs, bfs):
            for n, start in ((1, 0), (4, 2)):
                with self.subTest(search=search.__name__, n=n):
                    graph = build_graph(n, [])
                    self.assert_traversal(graph, start, search(graph, start), [start], [])

    def test_traversal_is_independent_of_edge_weights(self):
        graph = build_graph(4, [(0, 1, 7), (0, 2, 6), (1, 3, 8)])
        reweighted = build_graph(4, [(0, 1, 9), (0, 2, -3), (1, 3, 0)])
        cases = (
            (dfs, [0, 1, 3, 2], [(0, 1), (1, 3), (0, 2)]),
            (bfs, [0, 1, 2, 3], [(0, 1), (0, 2), (1, 3)]),
        )
        for search, order, edges in cases:
            with self.subTest(search=search.__name__):
                self.assert_traversal(graph, 0, search(graph, 0), order, edges)
                self.assert_traversal(reweighted, 0, search(reweighted, 0), order, edges)

    def test_cycle_discovery_has_no_duplicate_vertices(self):
        graph = build_graph(4, [(3, 0, 1), (2, 3, 1), (0, 1, 1), (1, 2, 1)])
        self.assert_traversal(graph, 0, dfs(graph, 0), [0, 1, 2, 3], [(0, 1), (1, 2), (2, 3)])
        self.assert_traversal(graph, 0, bfs(graph, 0), [0, 1, 3, 2], [(0, 1), (0, 3), (1, 2)])

    def test_diamond_backtracking_and_bfs_first_parent(self):
        records = [(0, 4, 1), (2, 3, 1), (0, 2, 1), (1, 3, 1), (0, 1, 1)]
        for edges in (records, reversed(records)):
            graph = build_graph(5, edges)
            self.assert_traversal(
                graph, 0, dfs(graph, 0),
                [0, 1, 3, 2, 4], [(0, 1), (1, 3), (3, 2), (0, 4)],
            )
            self.assert_traversal(
                graph, 0, bfs(graph, 0),
                [0, 1, 2, 4, 3], [(0, 1), (0, 2), (0, 4), (1, 3)],
            )

    def test_invalid_start_raises_value_error(self):
        graph = build_graph(3, [])
        for search in (dfs, bfs):
            for start in (-1, graph.n, graph.n + 1, True, False, "0", 0.0, None):
                with self.subTest(search=search.__name__, start=start):
                    with self.assertRaisesRegex(ValueError, "Start vertex"):
                        search(graph, start)

    def test_dfs_handles_chain_longer_than_recursion_limit(self):
        n = getrecursionlimit() + 50
        tree_edges = [(u, u + 1) for u in range(n - 1)]
        graph = build_graph(n, ((u, v, 1) for u, v in tree_edges))
        self.assert_traversal(graph, 0, dfs(graph, 0), list(range(n)), tree_edges)

    def test_repeated_calls_are_deterministic_silent_and_do_not_mutate_graph(self):
        for search in (dfs, bfs):
            with self.subTest(search=search.__name__):
                graph = build_graph(5, SAMPLE_EDGES)
                adjacency = [neighbors.copy() for neighbors in graph.adjacency]
                edges = graph.edges.copy()
                output = StringIO()
                with redirect_stdout(output):
                    first = search(graph, 0)
                    second = search(graph, 0)
                self.assertEqual(output.getvalue(), "")
                self.assertEqual(first, second)
                self.assertEqual(graph.n, 5)
                self.assertEqual(graph.adjacency, adjacency)
                self.assertEqual(graph.edges, edges)


if __name__ == "__main__":
    unittest.main()
