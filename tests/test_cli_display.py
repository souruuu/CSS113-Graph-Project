import io
import sys
import types
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from src.display import format_result
from src.main import main


TEST_DATA = Path(__file__).resolve().parents[1] / "test_data"


class DisplayTests(unittest.TestCase):
    def test_formats_traversal_name_arguments_order_and_tree_edges(self):
        text = format_result(
            "DFS",
            {"start": 0},
            {"visit_order": [0, 1, 3], "tree_edges": [(0, 1), (1, 3)]},
        )

        self.assertIn("Algorithm: DFS", text)
        self.assertIn("Arguments: start=0", text)
        self.assertIn("Visit order: 0 -> 1 -> 3", text)
        self.assertIn("Tree edges: (0, 1), (1, 3)", text)

    def test_formats_dijkstra_unreachable_without_weight(self):
        text = format_result(
            "Dijkstra",
            {"source": 0, "destination": 4},
            {"status": "unreachable", "path": [], "total_weight": None},
        )

        self.assertIn("No path found", text)
        self.assertNotIn("Total weight", text)
        self.assertNotIn("0", text.split("No path found", 1)[1])

    def test_formats_msf_warning_count_components_and_isolated_vertex(self):
        result = {
            "status": "msf",
            "edges": [(0, 1, 2)],
            "total_weight": 2,
            "component_count": 2,
            "components": [[0, 1], [2]],
        }
        text = format_result("Prim", {"start": 0}, result)

        self.assertIn("Graph is disconnected; MST does not exist", text)
        self.assertIn("Component count: 2", text)
        self.assertIn("Components: [0, 1]; [2]", text)
        self.assertIn("Total weight: 2", text)

    def test_formats_mst_and_kruskal_arguments(self):
        text = format_result(
            "Kruskal",
            {},
            {
                "status": "mst",
                "edges": [(0, 1, 3)],
                "total_weight": 3,
                "component_count": 1,
                "components": [[0, 1]],
            },
        )

        self.assertIn("Algorithm: Kruskal", text)
        self.assertIn("Arguments: none", text)
        self.assertIn("MST edges: (0, 1, 3)", text)
        self.assertNotIn("Graph is disconnected", text)


class CliTests(unittest.TestCase):
    def test_tc16_runs_each_menu_option_returns_to_menu_and_exits(self):
        traversal = types.ModuleType("src.traversal")
        traversal.dfs = lambda graph, start: {
            "visit_order": [start], "tree_edges": []
        }
        traversal.bfs = traversal.dfs

        prim = types.ModuleType("src.prim")
        prim.prim = lambda graph, start: {
            "status": "mst", "edges": [], "total_weight": 0,
            "component_count": 1, "components": [[0, 1, 2, 3, 4]],
        }

        kruskal = types.ModuleType("src.kruskal")
        kruskal.kruskal = lambda graph: {
            "status": "mst", "edges": [], "total_weight": 0,
            "component_count": 1, "components": [[0, 1, 2, 3, 4]],
        }

        # Dijkstra consumes both source and destination before the next menu choice.
        user_inputs = iter(
            ["1", "0", "2", "0", "3", "0", "4", "4", "0", "5", "0", "0"]
        )
        output = io.StringIO()
        from src.main import load_graph

        with (
            patch.dict(sys.modules, {
                "src.traversal": traversal,
                "src.prim": prim,
                "src.kruskal": kruskal,
            }),
            patch("builtins.input", side_effect=lambda _prompt="": next(user_inputs)),
            patch("src.main.load_graph", wraps=load_graph) as graph_loader,
            redirect_stdout(output),
        ):
            exit_code = main([str(TEST_DATA / "sample.txt")])

        self.assertEqual(exit_code, 0)
        graph_loader.assert_called_once_with(str(TEST_DATA / "sample.txt"))
        shown = output.getvalue()
        for name in ("DFS", "BFS", "Dijkstra", "Prim", "Kruskal"):
            self.assertIn(f"Algorithm: {name}", shown)
        self.assertGreaterEqual(shown.count("0. Exit"), 6)

    def test_invalid_menu_and_vertex_inputs_return_to_menu(self):
        traversal = types.ModuleType("src.traversal")
        traversal.dfs = lambda graph, start: {
            "visit_order": [start], "tree_edges": []
        }
        user_inputs = iter(["not a number", "1", "99", "0"])
        output = io.StringIO()
        with (
            patch.dict(sys.modules, {"src.traversal": traversal}),
            patch("builtins.input", side_effect=lambda _prompt="": next(user_inputs)),
            redirect_stdout(output),
        ):
            exit_code = main([str(TEST_DATA / "sample.txt")])

        self.assertEqual(exit_code, 0)
        self.assertIn("Invalid menu choice", output.getvalue())
        self.assertIn("Vertex must be between 0 and 4", output.getvalue())

    def test_invalid_vertex_text_returns_to_menu(self):
        traversal = types.ModuleType("src.traversal")
        traversal.dfs = lambda graph, start: {
            "visit_order": [start], "tree_edges": []
        }
        user_inputs = iter(["1", "not an integer", "0"])
        output = io.StringIO()
        with (
            patch.dict(sys.modules, {"src.traversal": traversal}),
            patch("builtins.input", side_effect=lambda _prompt="": next(user_inputs)),
            redirect_stdout(output),
        ):
            exit_code = main([str(TEST_DATA / "sample.txt")])

        self.assertEqual(exit_code, 0)
        self.assertIn("Invalid start vertex: enter an integer", output.getvalue())

    def test_negative_dijkstra_reports_error_then_returns_to_menu(self):
        user_inputs = iter(["3", "0", "3", "0"])
        output = io.StringIO()
        with (
            patch("builtins.input", side_effect=lambda _prompt="": next(user_inputs)),
            redirect_stdout(output),
        ):
            exit_code = main([str(TEST_DATA / "negative.txt")])

        self.assertEqual(exit_code, 0)
        self.assertIn("Dijkstra cannot process negative edge weights.", output.getvalue())

    def test_missing_algorithm_module_is_reported_without_crashing(self):
        output = io.StringIO()
        user_inputs = iter(["1", "0", "0"])
        with (
            patch.dict(sys.modules, {"src.traversal": None}),
            patch("builtins.input", side_effect=lambda _prompt="": next(user_inputs)),
            redirect_stdout(output),
        ):
            exit_code = main([str(TEST_DATA / "sample.txt")])

        self.assertEqual(exit_code, 0)
        self.assertIn("traversal module is waiting for teammate integration", output.getvalue())

    def test_invalid_graph_file_exits_nonzero_with_reason(self):
        output = io.StringIO()
        with redirect_stderr(output):
            exit_code = main([str(TEST_DATA / "does-not-exist.txt")])

        self.assertNotEqual(exit_code, 0)
        self.assertIn("does-not-exist.txt", output.getvalue())


if __name__ == "__main__":
    unittest.main()
