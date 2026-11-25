import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from src.display import format_result
from src.graph import build_graph, load_graph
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

    def test_formats_bfs_tree_edges_and_start_argument(self):
        text = format_result(
            "BFS",
            {"start": 2},
            {"visit_order": [2, 0, 3], "tree_edges": [(2, 0), (2, 3)]},
        )

        self.assertIn("Algorithm: BFS", text)
        self.assertIn("Arguments: start=2", text)
        self.assertIn("Tree edges: (2, 0), (2, 3)", text)

    def test_formats_connected_prim_and_disconnected_kruskal_edges(self):
        connected = format_result(
            "Prim",
            {"start": 0},
            {
                "status": "mst",
                "edges": [(0, 1, 2)],
                "total_weight": 2,
                "component_count": 1,
                "components": [[0, 1]],
            },
        )
        disconnected = format_result(
            "Kruskal",
            {},
            {
                "status": "msf",
                "edges": [(0, 1, 2)],
                "total_weight": 2,
                "component_count": 2,
                "components": [[0, 1], [2]],
            },
        )

        self.assertIn("Arguments: start=0", connected)
        self.assertIn("MST edges: (0, 1, 2)", connected)
        self.assertNotIn("Graph is disconnected", connected)
        self.assertIn("Arguments: none", disconnected)
        self.assertIn("MSF edges: (0, 1, 2)", disconnected)
        self.assertIn("Components: [0, 1]; [2]", disconnected)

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
        # Dijkstra consumes both source and destination before the next menu choice.
        user_inputs = iter(
            ["1", "0", "2", "0", "3", "0", "4", "4", "0", "5", "0", "0"]
        )
        output = io.StringIO()
        with (
            patch("builtins.input", side_effect=lambda _prompt="": next(user_inputs)),
            patch("src.main.load_graph", wraps=load_graph) as graph_loader,
            redirect_stdout(output),
        ):
            exit_code = main([str(TEST_DATA / "sample.txt")])

        self.assertEqual(exit_code, 0)
        graph_loader.assert_called_once()
        shown = output.getvalue()
        for name in ("DFS", "BFS", "Dijkstra", "Prim", "Kruskal"):
            self.assertIn(f"Algorithm: {name}", shown)
        self.assertIn("Visit order: 0 -> 1 -> 2 -> 4 -> 3", shown)
        self.assertIn("Visit order: 0 -> 1 -> 2 -> 3 -> 4", shown)
        self.assertIn("Path: 0 -> 1 -> 2 -> 4", shown)
        self.assertIn("Total weight: 6", shown)
        self.assertEqual(shown.count("Total weight: 8"), 2)
        self.assertGreaterEqual(shown.count("0. Exit"), 6)

    def test_invalid_menu_and_vertex_inputs_return_to_menu(self):
        user_inputs = iter(["not a number", "1", "99", "0"])
        output = io.StringIO()
        with (
            patch("builtins.input", side_effect=lambda _prompt="": next(user_inputs)),
            redirect_stdout(output),
        ):
            exit_code = main([str(TEST_DATA / "sample.txt")])

        self.assertEqual(exit_code, 0)
        self.assertIn("Invalid menu choice", output.getvalue())
        self.assertIn("Vertex must be between 0 and 4", output.getvalue())

    def test_invalid_vertex_text_returns_to_menu(self):
        user_inputs = iter(["1", "not an integer", "0"])
        output = io.StringIO()
        with (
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

    def test_disconnected_mst_algorithms_display_real_forest_components(self):
        output = io.StringIO()
        user_inputs = iter(["4", "0", "5", "0"])
        with (
            patch("builtins.input", side_effect=lambda _prompt="": next(user_inputs)),
            redirect_stdout(output),
        ):
            exit_code = main([str(TEST_DATA / "disconnected.txt")])

        self.assertEqual(exit_code, 0)
        shown = output.getvalue()
        self.assertEqual(shown.count("Graph is disconnected; MST does not exist"), 2)
        self.assertEqual(shown.count("Component count: 3"), 2)
        self.assertEqual(shown.count("Components: [0, 1, 2]; [3, 4]; [5]"), 2)

    def test_invalid_graph_file_exits_nonzero_with_reason(self):
        output = io.StringIO()
        with redirect_stderr(output):
            exit_code = main([str(TEST_DATA / "does-not-exist.txt")])

        self.assertNotEqual(exit_code, 0)
        self.assertIn("does-not-exist.txt", output.getvalue())

    def test_malformed_graph_file_exits_nonzero_with_parse_error(self):
        output = io.StringIO()
        with tempfile.TemporaryDirectory() as temp_dir:
            invalid_path = Path(temp_dir) / "invalid.txt"
            invalid_path.write_text("not a graph\n", encoding="utf-8")
            with redirect_stderr(output):
                exit_code = main([str(invalid_path)])

        self.assertNotEqual(exit_code, 0)
        self.assertIn("Failed to load graph:", output.getvalue())
        self.assertIn("invalid graph header", output.getvalue())

    def test_eof_during_vertex_input_exits_cleanly(self):
        for inputs in (["1", EOFError], ["3", "0", EOFError]):
            with self.subTest(inputs=inputs):
                output = io.StringIO()
                errors = io.StringIO()
                with (
                    patch("builtins.input", side_effect=inputs),
                    redirect_stdout(output),
                    redirect_stderr(errors),
                ):
                    exit_code = main([str(TEST_DATA / "sample.txt")])

                self.assertEqual(exit_code, 0)
                self.assertNotIn("Traceback", errors.getvalue())

    def test_oversized_weight_formatting_reports_error_and_returns_to_menu(self):
        digit_limit = sys.get_int_max_str_digits()
        if digit_limit == 0:
            self.skipTest("Integer string conversion limit is disabled")
        graph = build_graph(2, [(0, 1, 10 ** digit_limit)])
        cases = (
            (["3", "0", "1", "0"], "Dijkstra"),
            (["4", "0", "0"], "Prim"),
            (["5", "0"], "Kruskal"),
        )

        for inputs, algorithm_name in cases:
            with self.subTest(algorithm=algorithm_name):
                user_inputs = iter(inputs)
                output = io.StringIO()
                with (
                    patch("src.main.load_graph", return_value=graph),
                    patch("builtins.input", side_effect=lambda _prompt="": next(user_inputs)),
                    redirect_stdout(output),
                ):
                    exit_code = main(["oversized-weight.txt"])

                self.assertEqual(exit_code, 0)
                self.assertIn("Error: Exceeds the limit", output.getvalue())


if __name__ == "__main__":
    unittest.main()
