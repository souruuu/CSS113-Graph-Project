"""Tests for the DSU and Kruskal minimum spanning forest implementation."""

import unittest

from src.dsu import DisjointSet
from src.graph import build_graph
from src.kruskal import kruskal


class DisjointSetTests(unittest.TestCase):
    def test_union_merges_groups_and_rejects_cycle(self):
        disjoint_set = DisjointSet(4)

        self.assertTrue(disjoint_set.union(0, 1))
        self.assertTrue(disjoint_set.union(2, 3))
        self.assertTrue(disjoint_set.union(1, 2))
        self.assertFalse(disjoint_set.union(0, 3))
        self.assertEqual(disjoint_set.find(0), disjoint_set.find(3))

    def test_find_compresses_a_path(self):
        disjoint_set = DisjointSet(4)
        disjoint_set.parent = [0, 0, 1, 2]
        disjoint_set.group_size = [4, 1, 1, 1]

        self.assertEqual(disjoint_set.find(3), 0)
        self.assertEqual(disjoint_set.parent[3], 0)
        self.assertEqual(disjoint_set.parent[2], 0)

    def test_rejects_invalid_sizes_and_vertices(self):
        for size in (-1, 1.0, True):
            with self.subTest(size=size):
                with self.assertRaisesRegex(ValueError, "Size"):
                    DisjointSet(size)

        disjoint_set = DisjointSet(2)
        for vertex in (-1, 2, 0.0, True):
            with self.subTest(vertex=vertex):
                with self.assertRaisesRegex(ValueError, "Vertex"):
                    disjoint_set.find(vertex)


class KruskalTests(unittest.TestCase):
    def test_sample_graph_returns_mst(self):
        graph = build_graph(
            5,
            [(0, 1, 2), (0, 2, 5), (1, 2, 1), (1, 3, 4), (2, 4, 3), (3, 4, 2)],
        )

        self.assertEqual(
            kruskal(graph),
            {
                "status": "mst",
                "edges": [(1, 2, 1), (0, 1, 2), (3, 4, 2), (2, 4, 3)],
                "total_weight": 8,
                "component_count": 1,
                "components": [[0, 1, 2, 3, 4]],
            },
        )

    def test_disconnected_graph_returns_forest_with_isolated_vertex(self):
        graph = build_graph(6, [(0, 1, 2), (1, 2, 1), (3, 4, 3)])

        self.assertEqual(
            kruskal(graph),
            {
                "status": "msf",
                "edges": [(1, 2, 1), (0, 1, 2), (3, 4, 3)],
                "total_weight": 6,
                "component_count": 3,
                "components": [[0, 1, 2], [3, 4], [5]],
            },
        )

    def test_negative_weights_are_supported(self):
        graph = build_graph(4, [(0, 1, -4), (1, 2, 2), (2, 3, -1), (0, 3, 7)])

        result = kruskal(graph)

        self.assertEqual(result["status"], "mst")
        self.assertEqual(result["total_weight"], -3)
        self.assertEqual(result["edges"], [(0, 1, -4), (2, 3, -1), (1, 2, 2)])

    def test_tie_breaking_is_deterministic(self):
        graph = build_graph(4, [(0, 1, 1), (0, 2, 1), (1, 3, 1), (2, 3, 1)])

        self.assertEqual(
            kruskal(graph)["edges"],
            [(0, 1, 1), (0, 2, 1), (1, 3, 1)],
        )

    def test_zero_weight_edges_are_selected(self):
        graph = build_graph(3, [(0, 1, 0), (1, 2, 0), (0, 2, 2)])

        self.assertEqual(kruskal(graph)["total_weight"], 0)

    def test_single_vertex_is_an_empty_mst(self):
        graph = build_graph(1, [])

        self.assertEqual(
            kruskal(graph),
            {
                "status": "mst",
                "edges": [],
                "total_weight": 0,
                "component_count": 1,
                "components": [[0]],
            },
        )


if __name__ == "__main__":
    unittest.main()
