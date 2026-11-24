"""Tests for Prim's minimum spanning tree and forest implementation."""

import unittest

from src.graph import build_graph
from src.prim import prim


class PrimTests(unittest.TestCase):
    def test_sample_graph_returns_mst(self):
        graph = build_graph(
            5,
            [(0, 1, 2), (0, 2, 5), (1, 2, 1), (1, 3, 4), (2, 4, 3), (3, 4, 2)],
        )

        self.assertEqual(
            prim(graph, 0),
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
            prim(graph, 0),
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

        result = prim(graph, 0)

        self.assertEqual(result["status"], "mst")
        self.assertEqual(result["total_weight"], -3)
        self.assertEqual(len(result["edges"]), 3)

    def test_tie_breaking_is_deterministic(self):
        graph = build_graph(4, [(0, 1, 1), (0, 2, 1), (1, 3, 1), (2, 3, 1)])

        self.assertEqual(
            prim(graph, 0)["edges"],
            [(0, 1, 1), (0, 2, 1), (1, 3, 1)],
        )

    def test_zero_weight_edges_are_selected(self):
        graph = build_graph(3, [(0, 1, 0), (1, 2, 0), (0, 2, 2)])

        self.assertEqual(prim(graph, 0)["total_weight"], 0)

    def test_single_vertex_is_an_empty_mst(self):
        graph = build_graph(1, [])

        self.assertEqual(
            prim(graph, 0),
            {
                "status": "mst",
                "edges": [],
                "total_weight": 0,
                "component_count": 1,
                "components": [[0]],
            },
        )

    def test_invalid_start_is_rejected(self):
        graph = build_graph(2, [(0, 1, 1)])

        for start in (-1, 2, 0.0, True):
            with self.subTest(start=start):
                with self.assertRaisesRegex(ValueError, "Start vertex"):
                    prim(graph, start)


if __name__ == "__main__":
    unittest.main()
