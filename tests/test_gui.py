"""Exercise visible behavior, keyboard navigation, and Tk lifecycle."""

from contextlib import redirect_stdout
from copy import deepcopy
import builtins
import io
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
import time
import unittest
from unittest.mock import Mock, patch

from src.display import format_result
from src.graph import build_graph, load_graph
from src.prim import prim

try:
    import tkinter as tk
except ImportError as exc:
    # Some Linux builds re-raise ImportError without the missing module's name.
    original = exc.__cause__ or exc.__context__
    wrapped_missing_extension = (
        exc.name is None
        and isinstance(original, ModuleNotFoundError)
        and original.name == "_tkinter"
    )
    if exc.name not in ("tkinter", "_tkinter") and not wrapped_missing_extension:
        raise
    tk = None
else:
    from src import gui


DATA = Path(__file__).resolve().parents[1] / "test_data"


class GraphWindowTests(unittest.TestCase):
    def setUp(self):
        if tk is None:
            self.skipTest("Tkinter is unavailable")
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            if str(exc).startswith(("no display name", "couldn't connect to display")):
                self.skipTest(f"Tk cannot open a desktop display: {exc}")
            raise
        self.root.tk.call("tk", "scaling", 96 / 72)
        self.root.withdraw()
        self.stdout = self.enterContext(redirect_stdout(io.StringIO()))
        self.callback_errors = []
        self.root.report_callback_exception = lambda *info: self.callback_errors.append(info)

    def tearDown(self):
        try:
            self.root.update_idletasks()
            for child in self.root.winfo_children():
                child.destroy()
            self.assertFalse(self.root.winfo_children())
            self.assertFalse(self.root.tk.call("after", "info"))
        finally:
            self.root.destroy()
        self.assertEqual(self.callback_errors, [])

    def window(self, filename=None, *, mapped=False, scale=1):
        self.root.tk.call("tk", "scaling", 96 / 72 * scale)
        app = gui.GraphWindow(self.root, DATA / filename if filename else None)
        if mapped:
            self.root.deiconify()
            self.settle(app)
        return app

    def settle(self, app):
        self.root.update()
        deadline = time.monotonic() + 2
        while app.renderer.resize_job is not None and time.monotonic() < deadline:
            time.sleep(.004)
            self.root.update()
        self.assertIsNone(app.renderer.resize_job)

    def output(self, app):
        return app.output.get("1.0", "end-1c")

    def test_startup_uses_sample_and_valid_vertex_defaults(self):
        app = self.window()
        self.assertEqual(app.source.get(), "sample.txt")
        self.assertEqual(app.arguments, {"source": 0, "destination": 4})
        self.assertEqual(app.result["path"], [0, 1, 2, 4])
        self.assertIn("Total weight: 6", self.output(app))
        self.assertIsNotNone(app.animation_job)
        self.assertFalse(app.run_button.instate(["disabled"]))
        app.load_file(DATA / "single_vertex.txt")
        self.assertEqual((app.start.get(), app.end.get()), ("0", "0"))

    def test_startup_without_bundled_sample(self):
        with patch.object(gui, "FIXTURES", DATA / "absent"):
            app = self.window()
        self.assertIsNone(app.graph)
        self.assertTrue(app.run_button.instate(["disabled"]))
        self.assertTrue(app.inspect_button.instate(["disabled"]))
        self.assertFalse(app.error.get())

    def test_entry_point_accepts_optional_file(self):
        for argv in ([], [str(DATA / "sample.txt")]):
            with self.subTest(argv=argv), patch.object(gui.tk, "Tk", return_value=self.root), \
                    patch.object(gui, "GraphWindow", wraps=gui.GraphWindow) as window:
                self.root.after_idle(self.root.quit)
                gui.main(argv)
                self.assertIs(window.call_args.args[0], self.root)
                self.assertEqual(window.call_args.args[1], Path(argv[0]) if argv else None)
                for child in self.root.winfo_children():
                    child.destroy()

    def test_fixture_load_replaces_canvas_and_summary(self):
        app = self.window(mapped=True)
        for name, n, m in (("sample.txt", 5, 6), ("single_vertex.txt", 1, 0),
                           ("disconnected.txt", 6, 3)):
            with self.subTest(name=name):
                self.assertTrue(app.load_file(DATA / name))
                self.settle(app)
                self.assertEqual(app.graph.n, n)
                self.assertIn(f"{n} {'vertex' if n == 1 else 'vertices'}", app.summary.get())
                self.assertEqual(len(app.renderer.node_items), n)
                self.assertEqual(len(app.canvas.find_withtag("edge")), m)
                self.assertEqual(len(app.canvas.find_withtag("weight")), m)
                self.assertFalse(app.error.get())

    def test_vertex_fields_follow_selected_algorithm(self):
        app = self.window()
        for name in gui.ALGORITHMS:
            with self.subTest(name=name):
                app.radios[name].invoke()
                self.assertEqual(app.start_entry.instate(["!disabled"]), name != "Kruskal")
                self.assertEqual(app.end_entry.instate(["!disabled"]), name == "Dijkstra")
                self.assertEqual(bool(app.start_entry.winfo_manager()), name != "Kruskal")
                self.assertEqual(bool(app.end_entry.winfo_manager()), name == "Dijkstra")
                self.assertEqual(app.run_button.cget("text"), f"Run {name}")
                self.assertEqual([key for key, button in app.radios.items() if button.instate(["selected"])],
                                 [name])

    def test_run_actions_match_shared_formatter_and_edges(self):
        app = self.window()
        graph = load_graph(DATA / "sample.txt")
        original = deepcopy(vars(app.graph))
        for name, function in gui.ALGORITHMS.items():
            with self.subTest(name=name):
                app.radios[name].invoke()
                app.start.set("1")
                app.end.set("4")
                args = {"source": 1, "destination": 4} if name == "Dijkstra" else (
                    {} if name == "Kruskal" else {"start": 1})
                expected = function(graph, **args)
                text = format_result(name, args, expected)
                app.run_button.invoke()
                self.assertIsNotNone(app.animation_job)
                app.finish_animation()
                self.assertIsNone(app.animation_job)
                self.assertEqual(app.arguments, args)
                self.assertEqual(app.result, expected)
                self.assertEqual(self.output(app), text)
                self.assertTrue(self.stdout.getvalue().endswith(text + "\n"))
                self.assertEqual(str(app.output["state"]), "disabled")
                order = expected.get("visit_order", expected.get("path", []))
                edges = expected.get("tree_edges", expected.get("edges", zip(order, order[1:])))
                self.assertEqual(app.renderer.lit_edges, {tuple(sorted((u, v))) for u, v, *_ in edges})
                for edge in app.renderer.lit_edges:
                    item = app.renderer.edge_items[edge]
                    self.assertGreater(float(app.canvas.itemcget(item, "width")), 2)
                for number, vertex in enumerate(order, 1):
                    caption = app.renderer.node_items[vertex][2]
                    self.assertTrue(app.canvas.itemcget(caption, "text").endswith(f"#{number}"))
                self.assertEqual(vars(app.graph), original)

    def test_prim_uses_selected_start_and_marks_it_on_the_canvas(self):
        app = self.window()
        for filename, start, status, weight, edges in (
            ("sample.txt", 0, "mst", 8, {(0, 1), (1, 2), (2, 4), (3, 4)}),
            ("sample.txt", 2, "mst", 8, {(0, 1), (1, 2), (2, 4), (3, 4)}),
            ("disconnected.txt", 5, "msf", 6, {(0, 1), (1, 2), (3, 4)}),
        ):
            with self.subTest(filename=filename, start=start):
                app.load_file(DATA / filename)
                app.radios["Prim"].invoke()
                app.start.set(str(start))
                spy = Mock(wraps=prim)
                with patch.dict(gui.ALGORITHMS, {"Prim": spy}):
                    app.run_button.invoke()
                spy.assert_called_once_with(app.graph, start=start)
                self.assertEqual(app.result["status"], status)
                self.assertEqual(app.result["total_weight"], weight)
                self.assertEqual(app.canvas.itemcget(app.renderer.node_items[start][2], "text"), "Start")
                app.finish_animation()
                self.assertEqual(app.renderer.lit_edges, edges)
                self.assertIn(start, app.renderer.lit_nodes)

    def test_prim_rejects_invalid_start_and_recovers_on_next_run(self):
        app = self.window()
        app.select("Prim")
        for value, message in (("abc", "Start vertex must be an integer."),
                               ("-1", "Start vertex must be between 0 and 4."),
                               ("5", "Start vertex must be between 0 and 4.")):
            with self.subTest(value=value):
                app.start.set(value)
                with patch.dict(gui.ALGORITHMS, {"Prim": Mock(wraps=prim)}) as algorithms:
                    app.run()
                    algorithms["Prim"].assert_not_called()
                self.assertEqual(app.error.get(), message)
                self.assertEqual(app.field_error.get(), message)
                self.assertTrue(app.start_entry.instate(["invalid"]))
                self.assertFalse(self.output(app))
                self.assertFalse(app.renderer.lit_edges)
                app.start.set("2")
                app.run()
                app.finish_animation()
                self.assertFalse(app.error.get())
                self.assertIn("Arguments: start=2", self.output(app))
                self.assertTrue(app.renderer.lit_edges)

    def test_forest_and_unreachable_results(self):
        app = self.window("disconnected.txt")
        for name in ("Prim", "Kruskal"):
            app.select(name)
            app.run()
            app.finish_animation()
            self.assertIn("Status: msf", self.output(app))
            self.assertEqual(len(app.renderer.lit_edges), 3)
            self.assertEqual(app.renderer.lit_nodes, set(range(6)))
            self.assertIn("MSF result edges", app.legend.get())
            self.assertEqual("Start" in app.legend.get(), name == "Prim")
        app.select("Dijkstra")
        app.run()
        self.assertIn("No path found", self.output(app))
        self.assertIn("No path", app.legend.get())
        self.assertNotIn("Thick line", app.legend.get())
        self.assertFalse(app.renderer.lit_edges)

    def test_structured_summary_changes_with_algorithm_and_clears_on_edit(self):
        app = self.window(mapped=True)
        positions = app.renderer.points.copy()
        self.assertEqual(len(positions), 5)

        def fields():
            return {label.cget("text"): value.cget("text")
                    for cell, label, value in app.result_cells if cell.winfo_manager()}

        self.assertEqual(fields(), {"Shortest path": "0 → 1 → 2 → 4", "Total weight": "6"})
        app.end.set("3")
        self.assertFalse(app.metrics.winfo_manager())
        self.settle(app)
        self.assertEqual(app.renderer.points, positions)
        for name in ("DFS", "BFS"):
            app.select(name)
            self.settle(app)
            self.assertEqual(app.renderer.points, positions)
            app.run()
            self.settle(app)
            self.assertEqual(fields(), {"Visit order": " → ".join(map(str, app.result["visit_order"])),
                                        "Visited vertices": "5", "Tree edges": "4"})
            self.assertEqual(app.renderer.points, positions)
        app.load_file(DATA / "disconnected.txt")
        for name in ("Prim", "Kruskal"):
            app.select(name)
            app.run()
            self.assertIn("Minimum spanning forest (MSF)", app.result_status.get())
            self.assertEqual(fields(), {"Total weight": "6", "Selected edges": "3", "Components": "3"})
        app.select("Dijkstra")
        app.run()
        self.assertFalse(app.metrics.winfo_manager())
        self.assertIn("No path found", app.result_status.get())

    def test_invalid_startup_and_recovery(self):
        app = self.window("missing-file.txt")
        self.assertIn("missing-file.txt", app.error.get())
        self.assertIsNone(app.graph)
        self.assertTrue(app.run_button.instate(["disabled"]))
        self.assertTrue(app.load_file(DATA / "sample.txt"))
        app.run()
        self.assertFalse(app.error.get())

    def test_failed_load_preserves_current_graph_and_run(self):
        app = self.window()
        app.finish_animation()
        graph, result, output = app.graph, app.result, self.output(app)
        edges = app.renderer.lit_edges.copy()
        self.assertFalse(app.load_file(DATA / "invalid_edge_count.txt"))
        self.assertIn("Unable to load invalid_edge_count.txt. Still using sample.txt.", app.error.get())
        self.assertIn("edge count", app.error.get().lower())
        _, reason, location = app.error.get().splitlines()
        self.assertIn("edge count", reason.lower())
        self.assertEqual(location, f"File: {(DATA / 'invalid_edge_count.txt').absolute()}")
        self.assertIs(app.graph, graph)
        self.assertIs(app.result, result)
        self.assertEqual(self.output(app), output)
        self.assertEqual(app.renderer.lit_edges, edges)
        self.assertFalse(app.copy_button.instate(["disabled"]))

    def test_invalid_vertex_and_negative_weight_are_inline(self):
        app = self.window("negative.txt")
        for start, end, message in (("abc", "0", "Source vertex must be an integer."),
                                    ("0", "99", "Destination vertex must be between 0 and 3."),
                                    ("0", "1", "negative edge weights")):
            with self.subTest(start=start, end=end):
                app.start.set(start)
                app.end.set(end)
                app.run()
                self.assertIn(message, app.error.get())
                self.assertFalse(app.renderer.lit_edges)
        app.radios["BFS"].invoke()
        app.run()
        self.assertFalse(app.error.get())
        self.assertIn("Visit order", self.output(app))

    def test_sum_exceeding_digit_limit_recovers(self):
        limit = sys.get_int_max_str_digits()
        if not limit:
            self.skipTest("Interpreter digit limit is disabled")
        weight = 9 * 10 ** (limit - 1)
        graph = build_graph(3, [(0, 1, weight), (1, 2, weight)])
        with patch("src.gui.load_graph", return_value=graph):
            app = self.window("large.txt")
        self.assertIn("limit", app.error.get().lower())
        self.assertFalse(app.renderer.lit_edges)
        app.radios["DFS"].invoke()
        app.run()
        self.assertIn("Visit order", self.output(app))

    def test_editing_arguments_clears_result_until_explicit_run(self):
        app = self.window()
        app.query.set("1")
        app._inspect_query()
        old_job = app.animation_job
        app.end.set("3")
        self.assertEqual(app.result, {})
        self.assertIsNone(app.animation_job)
        self.assertNotIn(old_job, self.root.tk.splitlist(self.root.tk.call("after", "info")))
        self.assertFalse(app.renderer.lit_edges)
        self.assertFalse(app.renderer.roles)
        self.assertFalse(self.output(app))
        self.assertTrue(app.copy_button.instate(["disabled"]))
        self.assertEqual(app.result_status.get(), gui.PARAMETERS_CHANGED)
        self.assertEqual(app.status.get(), gui.INSPECT_HINT)
        app.end.set("4")
        self.assertEqual(app.result, {})
        app.run()
        self.assertEqual(app.result["total_weight"], 6)

    def test_irrelevant_arguments_do_not_invalidate_results(self):
        app = self.window()
        app.select("BFS")
        app.run()
        result = app.result
        app.end.set("9")
        self.assertIs(app.result, result)
        app.select("Kruskal")
        app.run()
        result = app.result
        app.start.set("9")
        self.assertIs(app.result, result)

    def test_reset_keeps_graph_and_output(self):
        app = self.window()
        graph, result, text = app.graph, app.result, self.output(app)
        app.reset_button.invoke()
        self.assertIsNone(app.animation_job)
        self.assertIs(app.graph, graph)
        self.assertIs(app.result, result)
        self.assertEqual(self.output(app), text)
        self.assertFalse(app.renderer.lit_edges)
        self.assertFalse(app.renderer.badges)
        self.assertFalse(app.copy_button.instate(["disabled"]))
        self.assertEqual(len(app.renderer.node_items), 5)

    def test_copy_uses_exact_output_and_acknowledges(self):
        app = self.window()
        with patch.object(self.root, "clipboard_clear") as clear, \
                patch.object(self.root, "clipboard_append") as append:
            app.copy_button.invoke()
        clear.assert_called_once_with()
        append.assert_called_once_with(self.output(app))
        self.assertEqual(app.copy_button["text"], "Copied")
        app.radios["BFS"].invoke()
        self.assertEqual(app.copy_button["text"], "Copy output")
        self.assertFalse(app.copy_timer)

    def test_raw_disclosure_returns_height_to_graph_and_preserves_copy(self):
        app = self.window(mapped=True)
        app.finish_animation()
        raw = app.raw.value
        expanded_height = app.canvas.winfo_height()
        app.raw_toggle.invoke()
        self.settle(app)
        self.assertFalse(app.output.winfo_ismapped())
        self.assertGreater(app.canvas.winfo_height(), expanded_height)
        app.copy_button.invoke()
        self.assertEqual(self.root.clipboard_get(), raw)
        app.raw_toggle.invoke()
        self.settle(app)
        self.assertTrue(app.output.winfo_ismapped())
        self.assertEqual(self.output(app), raw)

    def test_fit_to_view_compacts_geometry_without_changing_result_or_order(self):
        graph = build_graph(20, [(u, v, 4) for u in range(20) for v in range(u + 1, 20)])
        snapshot = deepcopy(vars(graph))
        with patch.object(gui, "load_graph", return_value=graph):
            app = self.window("dense.txt", mapped=True)
        app.finish_animation()
        original_extent = app.renderer.extent
        groups = app.renderer.groups
        items = app.renderer.edge_items.copy(), app.renderer.node_items.copy()
        result = app.result
        app.fit_button.invoke()
        self.settle(app)
        self.assertLess(app.renderer.extent[1], original_extent[1])
        self.assertEqual(app.renderer.groups, groups)
        self.assertEqual((app.renderer.edge_items, app.renderer.node_items), items)
        self.assertIs(app.result, result)
        self.assertEqual(vars(graph), snapshot)
        points = app.renderer.points.copy()
        app.fit_button.invoke()
        self.settle(app)
        self.assertEqual(app.renderer.points, points)

    def test_inspector_reads_incident_neighbors_and_clears_on_leave(self):
        app = self.window(mapped=True)
        x, y = map(round, app.renderer.points[0])
        app.canvas.event_generate("<Motion>", x=x, y=y)
        self.assertIn("Vertex 0 · Degree 2 · Neighbors: 1, 2", app.status.get())
        app.canvas.event_generate("<Leave>")
        self.assertEqual(app.status.get(), gui.INSPECT_HINT)
        self.assertIsNone(app.renderer.hover_target)

    def test_hit_testing_prefers_vertices_and_weight_labels_across_resize(self):
        graph = build_graph(12, [(v, v + 1, 1) for v in range(11)])
        with patch.object(gui, "load_graph", return_value=graph):
            app = self.window("path.txt", mapped=True)
        app.reset_highlight()
        for size in ("860x580", "1060x740"):
            with self.subTest(size=size):
                self.root.geometry(size)
                self.settle(app)
                for vertex in (1, 2):
                    x, y = app.renderer.points[vertex]
                    self.assertEqual(app.renderer.hit_target(x, y), ("vertex", vertex))
                item = app.renderer.weight_items[(1, 2)][1]
                x, y = app.canvas.coords(item)
                self.assertEqual(app.renderer.hit_target(x, y), ("edge", (1, 2)))

    def test_hover_on_same_target_reuses_feedback_without_running_dijkstra(self):
        app = self.window(mapped=True)
        app.finish_animation()
        x, y = map(round, app.renderer.points[1])
        with patch.object(gui, "dijkstra") as algorithm, \
                patch.object(app.inspector, "set", wraps=app.inspector.set) as display:
            app.canvas.event_generate("<Motion>", x=x, y=y)
            app.canvas.event_generate("<Motion>", x=x+1, y=y)
        algorithm.assert_not_called()
        self.assertEqual(display.call_count, 1)

    def test_keyboard_inspection_reaches_hidden_weight(self):
        graph = build_graph(20, [(u, v, 4) for u in range(20) for v in range(u+1, 20)])
        with patch.object(gui, "load_graph", return_value=graph):
            app = self.window("dense.txt", mapped=True)
        self.assertNotIn((1, 3), app.renderer.weight_items)
        app.query.set("3-1")
        app.query_entry.focus_force()
        self.root.update()
        app.query_entry.event_generate("<Return>")
        self.assertEqual(app.status.get(), "Edge 1–3 · Weight: 4")
        app.query.set("1")
        app._inspect_query()
        self.assertIn("Vertex 1 · Degree 19", app.status.get())

    def test_reloading_dense_graph_places_new_items_before_run(self):
        graph = build_graph(20, [(u, v, 4) for u in range(20) for v in range(u + 1, 20)])
        with patch.object(gui, "load_graph", return_value=graph):
            app = self.window("dense.txt", mapped=True)
            self.assertTrue(app.load_file(DATA / "dense.txt"))
            self.settle(app)
            self.assertTrue(app.load_file(DATA / "dense.txt"))
            self.settle(app)
        self.assertFalse(app.result)
        self.assertEqual(app.canvas.coords(app.renderer.node_items[0][1]), list(app.renderer.points[0]))
        u, v = 0, 1
        self.assertEqual(app.canvas.coords(app.renderer.edge_items[u, v]),
                         [*app.renderer.points[u], *app.renderer.points[v]])

    def test_algorithm_keyboard_activates_focused_radio_without_running(self):
        app = self.window(mapped=True)
        app.radios["BFS"].focus_force()
        self.root.update()
        app.radios["BFS"].event_generate("<Return>")
        self.assertEqual(app.algorithm.get(), "BFS")
        self.assertFalse(app.result)
        app.radios["Prim"].focus_force()
        self.root.update()
        app.radios["Prim"].event_generate("<space>")
        app.radios["Prim"].event_generate("<KeyRelease-space>")
        self.root.update()
        self.assertEqual(app.algorithm.get(), "Prim")
        self.assertFalse(app.result)
        app.start_entry.focus_force()
        self.root.update()
        app.start_entry.event_generate("<Return>")
        self.assertEqual(app.result["status"], "mst")

    def test_minimum_layout_reveals_focus_and_keeps_run_visible(self):
        app = self.window(mapped=True, scale=1.5)
        self.root.geometry("860x580")
        self.settle(app)
        app.run_button.focus_force()
        self.root.update()
        app.run_button.event_generate("<Shift-Tab>")
        self.root.update()
        self.assertIs(self.root.focus_get(), app.end_entry)
        top = app.side_viewport.winfo_rooty()
        bottom = top + app.side_viewport.winfo_height()
        self.assertGreaterEqual(app.end_entry.winfo_rooty(), top)
        self.assertLessEqual(app.end_entry.winfo_rooty() + app.end_entry.winfo_height(), bottom)
        self.assertLess(app.run_button.winfo_rooty() + app.run_button.winfo_height(),
                        self.root.winfo_rooty() + self.root.winfo_height())
        app.end_entry.event_generate("<Tab>")
        self.root.update()
        self.assertIs(self.root.focus_get(), app.run_button)

    def test_error_layout_and_long_content_scroll(self):
        app = self.window(mapped=True, scale=1.5)
        self.root.geometry("860x580")
        app.load_file(DATA / ("missing-" * 25 + ".txt"))
        self.settle(app)
        self.assertLessEqual(app.banner.winfo_rooty() + app.banner.winfo_height(), app.sidebar.winfo_rooty())
        self.assertIn("Still using", app.banner.value)
        self.assertTrue(app.banner.scrollbar.winfo_ismapped())
        self.assertEqual(app.banner.text.get("1.0", "end-1c"), app.error.get())
        self.assertFalse(app.raw_expanded)
        expanded_graph_height = app.canvas.winfo_height()
        app.raw_toggle.invoke()
        self.settle(app)
        self.assertTrue(app.raw_expanded)
        self.assertGreater(expanded_graph_height, app.canvas.winfo_height())
        self.assertEqual(app.raw.value, self.output(app))

    def test_unicode_long_filename_is_bounded(self):
        app = self.window(mapped=True)
        initial_height = app.filename.winfo_height()
        with TemporaryDirectory() as folder:
            filename = "กราฟ-" * 14 + ".txt"
            self.assertLessEqual(len(filename.encode("utf-8")), 255)
            path = Path(folder) / filename
            path.write_bytes((DATA / "sample.txt").read_bytes())
            self.assertTrue(app.load_file(path))
        self.settle(app)
        self.assertEqual(app.filename.text.get("1.0", "end-1c"), path.name)
        self.assertEqual(app.filename.winfo_height(), initial_height)

    def test_long_result_and_neighbor_lists_have_scrollbars(self):
        graph = build_graph(100, [(0, v, 1) for v in range(1, 100)])
        with patch.object(gui, "load_graph", return_value=graph):
            app = self.window("star.txt", mapped=True, scale=1.5)
        self.root.geometry("860x580")
        self.settle(app)
        app.select("BFS")
        app.run()
        app.finish_animation()
        app.query.set("0")
        app._inspect_query()
        self.settle(app)
        for panel in (app.raw, app.inspector):
            deadline = time.monotonic() + 0.6
            while not panel.scrollbar.winfo_ismapped() and time.monotonic() < deadline:
                time.sleep(.005)
                self.root.update()
            self.assertTrue(panel.scrollbar.winfo_ismapped(), repr(panel.value))
            self.assertEqual(str(panel.text["state"]), "disabled")
            panel.text.yview_moveto(1)
            self.assertAlmostEqual(panel.text.yview()[1], 1)

    def test_animation_reuses_items_and_naturally_completes(self):
        app = self.window(mapped=True)
        items = app.canvas.find_all()
        self.root.after(650, self.root.quit)
        self.root.mainloop()
        self.assertIsNone(app.animation_job)
        self.assertEqual(app.renderer.lit_edges, {(0, 1), (1, 2), (2, 4)})
        self.assertEqual(set(app.canvas.find_all()), set(items))

    def test_repeat_switch_and_close_cancel_jobs(self):
        app = self.window(mapped=True)
        first = app.animation_job
        app.run()
        self.assertNotEqual(first, app.animation_job)
        self.assertNotIn(first, self.root.tk.splitlist(self.root.tk.call("after", "info")))
        app.select("BFS")
        self.assertIsNone(app.animation_job)
        self.assertFalse(app.result)
        app.run()
        app.load_file(DATA / "tie.txt")
        self.assertIsNone(app.animation_job)
        app.run()
        with patch.object(self.root, "clipboard_clear"), patch.object(self.root, "clipboard_append"):
            app.copy_output()
        self.assertTrue(app.copy_timer)
        app.page.destroy()
        self.assertIsNone(app.animation_job)
        self.assertFalse(self.root.tk.call("after", "info"))
        self.assertFalse(app.renderer.stroke_photos)
        self.assertFalse(app.renderer.node_photos)
        self.assertIsNone(app.renderer.grid_image)

    def test_resize_survives_running_animation_and_keeps_coordinates_on_run(self):
        app = self.window(mapped=True)
        points = app.renderer.points.copy()
        items = app.renderer.edge_items.copy()
        app.select("BFS")
        app.run()
        self.assertEqual(app.renderer.points, points)
        self.root.geometry("860x580")
        self.settle(app)
        self.assertNotEqual(app.renderer.points, points)
        self.assertEqual(app.renderer.edge_items, items)
        app.finish_animation()
        self.assertEqual(len(app.renderer.lit_edges), 4)

    def test_single_vertex_has_combined_role_and_no_dummy_edge(self):
        app = self.window("single_vertex.txt", mapped=True)
        self.assertFalse(app.renderer.edge_items)
        self.assertFalse(app.animation_job)
        caption = app.renderer.node_items[0][2]
        self.assertIn("Source / destination", app.canvas.itemcget(caption, "text"))
        self.assertEqual(app.renderer.lit_nodes, {0})


class GuiEnvironmentTests(unittest.TestCase):
    def test_wrapped_missing_extension_skips_widget_tests(self):
        native_import = builtins.__import__

        def import_with_wrapped_error(name, *args, **kwargs):
            if name == "tkinter":
                try:
                    raise ModuleNotFoundError("No module named '_tkinter'", name="_tkinter")
                except ModuleNotFoundError as exc:
                    raise ImportError(f"{exc}, please install the python3-tk package")
            return native_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=import_with_wrapped_error):
            widget_tests = runpy.run_path(__file__)["GraphWindowTests"]
            result = widget_tests("test_startup_uses_sample_and_valid_vertex_defaults").run()
        self.assertTrue(result.wasSuccessful())
        self.assertEqual(len(result.skipped), 1)
        self.assertIn("Tkinter", result.skipped[0][1])

    def test_unrelated_import_errors_surface(self):
        native_import = builtins.__import__
        for failing_import, error in (
            ("tkinter", ImportError("Tkinter initialization failed")),
            ("tkinter", ModuleNotFoundError("No module named 'dependency'", name="dependency")),
            ("src", ImportError("GUI import failed", name="_tkinter")),
        ):
            def import_with_error(name, *args, **kwargs):
                if name == failing_import:
                    raise error
                if name == "tkinter":
                    return Mock()
                return native_import(name, *args, **kwargs)

            with self.subTest(failing_import=failing_import, error=error), \
                    patch("builtins.__import__", side_effect=import_with_error):
                with self.assertRaises(ImportError) as caught:
                    runpy.run_path(__file__)
                self.assertIs(caught.exception, error)

    def test_missing_tkinter_or_extension_skips_widget_tests(self):
        for name in ("tkinter", "_tkinter"):
            with self.subTest(name=name), patch.dict(sys.modules):
                sys.modules.pop("tkinter", None)
                sys.modules[name] = None
                widget_tests = runpy.run_path(__file__)["GraphWindowTests"]
                result = widget_tests("test_startup_uses_sample_and_valid_vertex_defaults").run()
                self.assertTrue(result.wasSuccessful())
                self.assertEqual(len(result.skipped), 1)
                self.assertIn("Tkinter", result.skipped[0][1])
        native_import = builtins.__import__

        def missing_extension(name, *args, **kwargs):
            if name == "tkinter":
                raise ImportError("Tk shared library is missing", name="_tkinter")
            return native_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=missing_extension):
            widget_tests = runpy.run_path(__file__)["GraphWindowTests"]
            result = widget_tests("test_startup_uses_sample_and_valid_vertex_defaults").run()
        self.assertTrue(result.wasSuccessful())
        self.assertEqual(len(result.skipped), 1)
        self.assertIn("Tkinter", result.skipped[0][1])

    def test_display_init_errors_skip_but_unrelated_tcl_errors_surface(self):
        if tk is None:
            self.skipTest("Tkinter is unavailable for the display error check")
        for message in ("no display name and no $DISPLAY environment variable",
                        'couldn\'t connect to display ":99"'):
            with self.subTest(message=message), patch.object(tk, "Tk", side_effect=tk.TclError(message)):
                result = GraphWindowTests("test_startup_uses_sample_and_valid_vertex_defaults").run()
                self.assertTrue(result.wasSuccessful())
                self.assertEqual(len(result.skipped), 1)
        with patch.object(tk, "Tk", side_effect=tk.TclError("unexpected Tk application error")):
            result = GraphWindowTests("test_startup_uses_sample_and_valid_vertex_defaults").run()
        self.assertEqual(len(result.errors), 1)
        self.assertIn("unexpected Tk application error", result.errors[0][1])


if __name__ == "__main__":
    unittest.main()
