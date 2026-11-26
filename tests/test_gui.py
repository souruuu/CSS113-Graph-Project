"""Exercise the desktop controls and inspect what Tk actually drew."""

import io
import math
import runpy
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from src.dijkstra import dijkstra
from src.display import format_result
from src.graph import build_graph, load_graph
from src.kruskal import kruskal
from src.prim import prim
from src.traversal import bfs, dfs

try:
    import tkinter as tk
except ModuleNotFoundError as exc:
    if exc.name not in ("tkinter", "_tkinter"):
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
        self.root.withdraw()
        self.stdout = io.StringIO()
        self.enterContext(patch("sys.stdout", self.stdout))
        self.callback_errors = []
        self.root.report_callback_exception = lambda *info: self.callback_errors.append(info)

    def tearDown(self):
        try:
            self.root.update_idletasks()
            for widget in self.root.winfo_children():
                if not isinstance(widget, tk.Toplevel):
                    widget.destroy()
            self.assertFalse(self.root.winfo_children(), "A tooltip survived closing the graph window")
            self.assertFalse(self.root.tk.call("after", "info"), "A timer survived closing the graph window")
        finally:
            self.root.destroy()
        self.assertEqual(self.callback_errors, [])

    def window(self, filename=None):
        path = DATA / filename if filename else None
        return gui.GraphWindow(self.root, path)

    def test_startup_uses_sample_and_valid_vertex_defaults(self):
        app = self.window()
        self.assertEqual(app.source.get(), "sample.txt")
        self.assertEqual(app.status.get(), "Vertex 4 • Degree 2 • Neighbors 2, 3")
        self.assertIn("Total weight: 6", app.output.get("1.0", "end"))
        self.assertIsNotNone(app.animation_job)
        self.assertEqual((app.start.get(), app.end.get()), ("0", "4"))
        self.assertTrue(app.run_button.enabled)
        app.load_file(DATA / "single_vertex.txt")
        self.assertEqual(app.end.get(), "0")

    def test_startup_without_bundled_sample(self):
        with patch.object(gui, "FIXTURES", DATA / "absent"):
            app = self.window()
        self.assertIsNone(app.graph)
        self.assertFalse(app.run_button.enabled)
        self.assertFalse(app.error.get())

    def test_entry_point_accepts_optional_file(self):
        for argv in ([], [str(DATA / "sample.txt")]):
            with self.subTest(argv=argv), patch.object(gui.tk, "Tk", return_value=self.root), \
                    patch.object(gui, "GraphWindow", wraps=gui.GraphWindow) as window:
                self.root.after_idle(self.root.quit)
                gui.main(argv)
                self.assertIs(window.call_args.args[0], self.root)
                path = window.call_args.args[1]
                self.assertEqual(str(path) if path else None, argv[0] if argv else None)
                for widget in self.root.winfo_children():
                    widget.destroy()

    def test_fixture_load_replaces_canvas_and_summary(self):
        app = self.window("sample.txt")
        for name, n, m in (("sample.txt", 5, 6), ("single_vertex.txt", 1, 0),
                           ("disconnected.txt", 6, 3)):
            with self.subTest(name=name):
                app.load_file(DATA / name)
                self.assertEqual(app.graph.n, n)
                noun = "vertex" if n == 1 else "vertices"
                self.assertEqual(app.summary.get(), f"{n} {noun} • {m} edges")
                self.assertEqual(len(app.canvas.find_withtag("node")), n)
                self.assertEqual(len(app.canvas.find_withtag("edge")), m)
                self.assertEqual(len(app.canvas.find_withtag("weight")), m)
                self.assertFalse(app.error.get())

    def test_vertex_fields_follow_selected_algorithm(self):
        app = self.window("sample.txt")
        for name in ("Dijkstra", "Prim", "Kruskal", "DFS", "BFS"):
            with self.subTest(name=name):
                app.radios[name].invoke()
                self.assertEqual(app.start_entry["state"] == "normal", name != "Kruskal")
                self.assertEqual(app.end_entry["state"] == "normal", name == "Dijkstra")
                self.assertEqual([key for key, b in app.radios.items() if b.primary], [name])

    def test_run_actions_match_shared_formatter_and_edges(self):
        app = self.window("sample.txt")
        graph = load_graph(DATA / "sample.txt")
        cases = [
            ("DFS", {"start": 1}, dfs(graph, 1)),
            ("BFS", {"start": 1}, bfs(graph, 1)),
            ("Dijkstra", {"source": 1, "destination": 4}, dijkstra(graph, 1, 4)),
            ("Prim", {"start": 1}, prim(graph, 1)),
            ("Kruskal", {}, kruskal(graph)),
        ]
        for name, args, result in cases:
            with self.subTest(name=name):
                app.radios[name].invoke()
                app.start.set("1")
                app.end.set("4")
                app.run_button.invoke()
                self.assertIsNotNone(app.animation_job)
                self.assertTrue(app.canvas.find_withtag("wave"))
                app.finish_animation()
                self.assertIsNone(app.animation_job)
                self.assertFalse(app.canvas.find_withtag("wave"))
                self.assertTrue(self.stdout.getvalue().endswith(format_result(name, args, result) + "\n"))
                self.assertEqual(app.output.get("1.0", "end-1c"), format_result(name, args, result))
                self.assertEqual(str(app.output["state"]), "disabled")
                order = result.get("visit_order", result.get("path", []))
                edges = result.get("tree_edges", result.get("edges", list(zip(order, order[1:]))))
                expected = {f"edge-{min(u,v)}-{max(u,v)}" for u, v, *_ in edges}
                actual = {tag for item in app.canvas.find_withtag("highlight")
                          for tag in app.canvas.gettags(item) if tag.startswith("edge-")}
                self.assertEqual(actual, expected)
                colors = gui.PATH_GLOW if name == "Dijkstra" else gui.SKY_GLOW
                for i, color in enumerate(colors):
                    layer = app.canvas.find_withtag(f"layer-{i}")
                    self.assertEqual(len(layer), len(expected))
                    for item in layer:
                        self.assertEqual(float(app.canvas.itemcget(item, "width")), (15, 8, 3.5)[i])
                        self.assertEqual(app.canvas.itemcget(item, "fill"), color)
                        self.assertEqual(app.canvas.itemcget(item, "state"), "normal")
                badges = set(app.canvas.find_withtag("step"))
                self.assertEqual(len(badges), len(order))
                for number, vertex in enumerate(order, 1):
                    badge, = badges.intersection(app.canvas.find_withtag(f"vertex-{vertex}"))
                    self.assertEqual(app.canvas.itemcget(badge, "text"), f"#{number}")

    def test_prim_uses_selected_start_and_marks_it_on_the_canvas(self):
        app = self.window("sample.txt")
        cases = (
            ("sample.txt", 0, "mst", 8, {(0, 1), (1, 2), (2, 4), (3, 4)}),
            ("sample.txt", 2, "mst", 8, {(0, 1), (1, 2), (2, 4), (3, 4)}),
            ("disconnected.txt", 4, "msf", 6, {(0, 1), (1, 2), (3, 4)}),
        )
        for filename, start, status, weight, edges in cases:
            with self.subTest(filename=filename, start=start):
                app.load_file(DATA / filename)
                app.radios["Prim"].invoke()
                self.assertIn(f"0 to {app.graph.n - 1}", app.hint.get())
                app.start_entry.delete(0, "end")
                app.start_entry.insert(0, str(start))
                prim_spy = Mock(wraps=prim)
                with patch.dict(gui.ALGORITHMS, {"Prim": prim_spy}):
                    app.run_button.invoke()
                prim_spy.assert_called_once_with(app.graph, start=start)
                self.assertFalse(app.error.get())
                output = app.output.get("1.0", "end-1c")
                self.assertIn(f"Arguments: start={start}", output)
                self.assertIn(f"Status: {status}", output)
                self.assertIn(f"Total weight: {weight}", output)
                marker, = app.canvas.find_withtag("role")
                self.assertEqual(app.canvas.itemcget(marker, "text"), "Start")
                self.assertIn(f"vertex-{start}", app.canvas.gettags(marker))
                x1, y1, x2, y2 = app.canvas.coords("ripple")
                x, y = app.points[start]
                self.assertAlmostEqual((x1 + x2) / 2, x)
                self.assertAlmostEqual((y1 + y2) / 2, y)
                app.finish_animation()
                highlighted = {tag for item in app.canvas.find_withtag("highlight")
                               for tag in app.canvas.gettags(item) if tag.startswith("edge-")}
                self.assertEqual(highlighted, {f"edge-{u}-{v}" for u, v in edges})

    def test_prim_rejects_invalid_start_and_recovers_on_next_run(self):
        app = self.window("sample.txt")
        app.radios["Prim"].invoke()
        for value, message in (("abc", "Start vertex must be an integer."),
                               ("-1", "Start vertex must be between 0 and 4."),
                               ("5", "Start vertex must be between 0 and 4.")):
            with self.subTest(value=value):
                app.start.set(value)
                prim_spy = Mock(wraps=prim)
                with patch.dict(gui.ALGORITHMS, {"Prim": prim_spy}):
                    app.run_button.invoke()
                prim_spy.assert_not_called()
                self.assertEqual(app.error.get(), message)
                self.assertFalse(app.output.get("1.0", "end-1c"))
                self.assertFalse(app.canvas.find_withtag("highlight"))
                app.start.set("2")
                app.run_button.invoke()
                self.assertFalse(app.error.get())
                self.assertIn("Arguments: start=2", app.output.get("1.0", "end-1c"))
                self.assertTrue(app.canvas.find_withtag("highlight"))

    def test_forest_and_unreachable_results(self):
        app = self.window("disconnected.txt")
        for name in ("Prim", "Kruskal"):
            app.radios[name].invoke()
            app.run_button.invoke()
            app.finish_animation()
            self.assertIn("Status: msf", app.output.get("1.0", "end-1c"))
            self.assertEqual(len(app.canvas.find_withtag("highlight")), 3)
        app.radios["Dijkstra"].invoke()
        app.end.set("4")
        app.run_button.invoke()
        self.assertIn("No path found", app.output.get("1.0", "end-1c"))
        self.assertFalse(app.canvas.find_withtag("highlight"))

    def test_invalid_startup_and_recovery(self):
        app = self.window("missing-file.txt")
        self.assertIn("missing-file.txt", app.error.get())
        self.assertIsNone(app.graph)
        app.load_file(DATA / "sample.txt")
        graph = app.graph
        app.load_file(DATA / "invalid_edge_count.txt")
        self.assertIn("edge count", app.error.get().lower())
        self.assertIs(app.graph, graph)
        app.run_button.invoke()
        self.assertFalse(app.error.get())

    def test_invalid_vertex_and_negative_weight_are_inline(self):
        app = self.window("negative.txt")
        app.radios["Dijkstra"].invoke()
        for start, end, message in (("abc", "0", "integer"), ("0", "99", "0"),
                                    ("0", "1", "negative edge weights")):
            with self.subTest(start=start, end=end):
                app.start.set(start)
                app.end.set(end)
                app.run_button.invoke()
                self.assertIn(message, app.error.get())
                self.assertFalse(app.canvas.find_withtag("highlight"))
        app.radios["BFS"].invoke()
        app.run_button.invoke()
        self.assertFalse(app.error.get())

    def test_sum_exceeding_digit_limit_recovers(self):
        limit = sys.get_int_max_str_digits()
        if not limit:
            self.skipTest("Interpreter digit limit is disabled")
        weight = 9 * 10 ** (limit - 1)
        graph = build_graph(3, [(0, 1, weight), (1, 2, weight)])
        with patch("src.gui.load_graph", return_value=graph):
            app = self.window("large.txt")
        app.radios["Dijkstra"].invoke()
        app.end.set("2")
        app.run_button.invoke()
        self.assertIn("limit", app.error.get().lower())
        self.assertFalse(app.canvas.find_withtag("highlight"))
        app.radios["DFS"].invoke()
        app.run_button.invoke()
        self.assertIn("Visit order", app.output.get("1.0", "end-1c"))

    def test_reset_keeps_graph_and_output(self):
        app = self.window("sample.txt")
        graph = app.graph
        app.run_button.invoke()
        before = app.output.get("1.0", "end-1c")
        app.reset_button.invoke()
        self.assertIsNone(app.animation_job)
        self.assertFalse(app.canvas.find_withtag("wave"))
        self.assertIs(app.graph, graph)
        self.assertFalse(app.canvas.find_withtag("highlight"))
        self.assertFalse(app.canvas.find_withtag("step"))
        self.assertEqual(len(app.canvas.find_withtag("node")), 5)
        self.assertEqual(app.output.get("1.0", "end-1c"), before)

    def test_copy_uses_exact_output_and_acknowledges(self):
        app = self.window("sample.txt")
        app.run_button.invoke()
        with patch.object(self.root, "clipboard_clear") as clear, \
                patch.object(self.root, "clipboard_append") as append:
            app.copy_button.invoke()
        clear.assert_called_once_with()
        append.assert_called_once_with(app.output.get("1.0", "end-1c"))
        self.assertEqual(app.copy_button.title, "Copied ✓")
        app.radios["BFS"].invoke()
        self.assertEqual(app.copy_button.title, "Copy Output")

    def test_inspector_reads_incident_neighbors(self):
        app = self.window("sample.txt")
        node = app.canvas.find_withtag("node")[0]
        x, y = app.canvas.coords(node)
        event = tk.Event()
        event.widget = app.canvas
        event.x, event.y = x, y
        app._inspect(event)
        self.assertIn("Vertex 0", app.status.get())
        self.assertIn("Degree 2", app.status.get())
        self.assertIn("Neighbors 1, 2", app.status.get())
        self.assertIsInstance(app.popup, tk.Toplevel)
        self.assertIn("Degree  2", app.tip_text["text"])
        self.assertTrue(app.canvas.find_withtag("hover"))
        tip = app.popup
        app._clear_hover()
        self.assertFalse(tip.winfo_exists())
        self.assertFalse(app.canvas.find_withtag("hover"))

    def test_hover_selects_nearest_vertex_in_overlapping_graph_after_resize(self):
        graph = build_graph(12, [(v, v + 1, 1) for v in range(11)])
        with patch.object(gui, "load_graph", return_value=graph):
            app = self.window("path.txt")
        app.reset_highlight()
        self.root.geometry("860x580")
        self.root.deiconify()
        self.root.update()
        self.assertEqual((self.root.winfo_width(), self.root.winfo_height()), (860, 580))
        small_points = list(app.points)
        x, y = map(round, small_points[1])
        node_2 = app.canvas.find_withtag("node")[2]
        self.assertIn(node_2, app.canvas.find_overlapping(x - 2, y - 2, x + 2, y + 2))
        for geometry in ("860x580", "1060x740"):
            with self.subTest(geometry=geometry):
                self.root.geometry(geometry)
                self.root.update()
                if geometry != "860x580":
                    self.assertNotEqual(app.points, small_points)
                    self.assertIsNone(app.popup)
                x, y = map(round, app.points[0])
                app.canvas.event_generate("<Motion>", x=x - 30, y=y - 30)
                self.assertIsNone(app.popup)
                self.assertFalse(app.canvas.find_withtag("hover"))
                for vertex in (1, 2):
                    x, y = map(round, app.points[vertex])
                    app.canvas.event_generate("<Motion>", x=x, y=y)
                    self.assertEqual(app.tip_text["text"],
                                     f"Vertex {vertex} · UNVISITED\nDegree  2\n"
                                     f"Neighbors  {vertex - 1}, {vertex + 1}")
                    self.assertEqual(app.status.get(),
                                     f"Vertex {vertex} • Degree 2 • Neighbors {vertex - 1}, {vertex + 1}")
        self.root.geometry("1200x900")
        self.root.update()
        item = next(item for item in app.canvas.find_withtag("edge-1-2")
                    if "weight" in app.canvas.gettags(item))
        x, y = map(round, app.canvas.coords(item))
        app.canvas.event_generate("<Motion>", x=x, y=y)
        self.assertEqual(app.tip_text["text"], "Edge (1 — 2) · Weight: 1\nInactive")

    def test_hover_distance_edge_weight_and_control_hint(self):
        app = self.window("sample.txt")
        app.select("Dijkstra")
        app.run()
        app.finish_animation()
        event = tk.Event()
        event.widget = app.canvas
        event.x, event.y = app.points[4]
        app._inspect(event)
        self.assertIn("Vertex 4 · VISITED #4", app.tip_text["text"])
        self.assertIn("Shortest Distance: 6", app.tip_text["text"])
        item = next(i for i in app.canvas.find_withtag("edge-0-1")
                    if "weight" in app.canvas.gettags(i))
        event.x, event.y = app.canvas.coords(item)
        app._inspect(event)
        self.assertIn("Edge (0 — 1) · Weight: 2", app.tip_text["text"])
        self.assertIn("Active", app.tip_text["text"])
        # Native crossing events are only delivered to a mapped widget.
        self.root.deiconify()
        self.root.update()
        app.run_button.event_generate("<Enter>")
        self.assertIn("Enter", app.tip_text["text"])
        app.run_button.event_generate("<Leave>")
        self.assertIsNone(app.popup)

    def test_animation_advances_and_cancels_on_destroy(self):
        app = self.window("sample.txt")
        app.run()
        # Drive each scheduled callback via Tcl's event loop.
        timeout = self.root.after(2000, self.root.quit)
        def check_progress():
            if app.lit_edges:
                self.root.quit()
            else:
                self.root.after(gui.FRAME_MS, check_progress)
        self.root.after(gui.FRAME_MS, check_progress)
        self.root.mainloop()
        self.root.after_cancel(timeout)
        self.assertGreaterEqual(len(app.lit_edges), 1)
        self.assertLess(len(app.lit_edges), len(app.route))
        self.assertIn(app.route[0][1], app.lit_nodes)
        event = tk.Event()
        event.widget = app.canvas
        event.x, event.y = app.points[0]
        app._inspect(event)
        tip = app.popup
        job = app.animation_job
        app.banner.master.destroy()
        self.assertFalse(tip.winfo_exists())
        self.assertIsNone(app.animation_job)
        self.assertNotIn(job, self.root.tk.call("after", "info"))

    def test_natural_completion_and_replacing_an_active_run(self):
        app = self.window("sample.txt")
        app.run()
        first_job = app.animation_job
        app.select("Dijkstra")
        self.assertNotIn(first_job, self.root.tk.call("after", "info"))
        app.end.set("1")
        app.run()
        self.root.after(600, self.root.quit)
        self.root.mainloop()
        self.assertIsNone(app.animation_job)
        self.assertEqual(app.lit_edges, {(0, 1)})
        self.assertFalse(app.canvas.find_withtag("wave"))

    def test_backdrop_cards_and_selector_layout(self):
        app = self.window()
        self.root.deiconify()
        self.root.update()
        self.assertEqual(app.backdrop.type(app.background_id), "image")
        self.assertNotEqual(app.ambient.get(0, 0), app.ambient.get(95, 63))
        self.assertEqual(len(app.panels), 2)
        self.assertEqual((app.ambient.width(), app.ambient.height()), (96, 64))
        self.assertEqual(float(self.root.attributes("-alpha")), 1.0)
        for item, image in app.cards:
            self.assertEqual(app.backdrop.type(item), "image")
            self.assertTrue(image.transparency_get(0, 0))
            self.assertFalse(image.transparency_get(48, 48))
        sidebar = app.backdrop.coords(app.sidebar_id)
        graph, console = map(app.backdrop.coords, app.panels)
        self.assertLess(sidebar[0], graph[0])
        self.assertEqual(graph[0], console[0])
        self.assertLess(graph[1], console[1])
        for i, button in enumerate(app.radios.values()):
            self.assertEqual(int(button.grid_info()["row"]), i // 3)
            self.assertLess(button.winfo_rootx(), app.canvas.winfo_rootx())

    def test_pill_click_only_fires_on_release_inside(self):
        app = self.window()
        self.root.deiconify()
        self.root.update()
        button = app.radios["BFS"]
        button.event_generate("<Enter>")
        self.assertTrue(button.hover)
        self.assertIsInstance(app.popup, tk.Toplevel)
        button.event_generate("<ButtonPress-1>", x=10, y=10)
        self.assertTrue(button.pressed)
        self.assertEqual(app.algorithm.get(), "Dijkstra")
        button.event_generate("<ButtonRelease-1>", x=-4, y=10)
        self.assertEqual(app.algorithm.get(), "Dijkstra")
        self.assertFalse(button.pressed)
        button.event_generate("<ButtonPress-1>", x=10, y=10)
        button.event_generate("<ButtonRelease-1>", x=10, y=10)
        self.assertEqual(app.algorithm.get(), "BFS")

    def test_frames_reuse_items_ease_the_trail_and_pulse_on_arrival(self):
        app = self.window()
        app.run_button.invoke()
        canvas = app.canvas
        scene = canvas.find_all()
        self.assertEqual(gui.FRAME_MS, 8)
        u, v = app.route[0]
        x, y = app.points[u]
        dest_x, dest_y = app.points[v]

        def tick():
            self.root.after_cancel(app.animation_job)
            now = app.wave_start + (app.frame + 1.01) / 120
            with patch("src.gui.time.perf_counter", return_value=now):
                app._advance()
            self.assertEqual(canvas.find_all(), scene)

        before = canvas.coords(app.ripple)
        tick()
        self.assertGreater(canvas.coords(app.ripple)[2], before[2])
        t = 1 / gui.FRAMES_PER_EDGE
        ease = t * t * (3 - 2 * t)
        hx, hy = x + (dest_x-x)*ease, y + (dest_y-y)*ease
        for item in app.trail:
            self.assertEqual(canvas.coords(item), [x, y, hx, hy])
        self.assertEqual(canvas.coords(app.comet), [hx, hy])
        self.assertEqual(app.orbs["comet"].width(), 28)
        for _ in range(gui.FRAMES_PER_EDGE-1):
            tick()
        self.assertEqual(canvas.itemcget(app.pulse, "state"), "normal")
        pulse_before = canvas.coords(app.pulse)
        tick()
        self.assertGreater(canvas.coords(app.pulse)[2], pulse_before[2])
        nodes = canvas.find_withtag("node")
        self.assertEqual(canvas.type(nodes[0]), "image")
        self.assertEqual(app.orbs["Start"].width(), 74)
        app.finish_animation()
        self.assertEqual(canvas.find_withtag("node"), nodes)
        self.assertFalse(canvas.find_withtag("pulse"))
        self.assertFalse(canvas.find_withtag("ripple"))

    def test_late_frame_catches_up_without_losing_edges(self):
        app = self.window()
        app.run()
        self.root.after_cancel(app.animation_job)
        with patch("src.gui.time.perf_counter", return_value=app.wave_start + .26):
            app._advance()
        self.assertEqual(app.frame, 31)
        self.assertEqual(len(app.lit_edges), 2)

    def test_slider_moves_between_rows_and_reset_cancels_it(self):
        app = self.window()
        self.root.deiconify()
        self.root.update()
        app.select("Prim")
        origin = app.slide_position
        self.assertIsNotNone(origin)
        self.root.after(65, self.root.quit)
        self.root.mainloop()
        self.assertNotEqual(app.slide_position, origin)
        app.reset_highlight()
        self.assertIsNone(app.slide_job)
        self.assertTrue(all(button.slider is None for button in app.radios.values()))

    def test_release_spring_overshoots_then_settles(self):
        self.assertEqual(gui.spring(0), 0)
        self.assertGreater(gui.spring(.2), 1)
        self.assertEqual(gui.spring(1), 1.0)

    def test_single_vertex_ripple_and_cleanup(self):
        app = self.window("single_vertex.txt")
        self.assertTrue(app.canvas.find_withtag("ripple"))
        self.assertFalse(app.route)
        app.finish_animation()
        self.assertFalse(app.canvas.find_withtag("ripple"))
        self.assertIsNone(app.animation_job)
        self.assertEqual(app.canvas.itemcget("role", "text"), "Start / End")
        app.run()
        app.run_button.set_hover(True)
        app.run_button.rebound()
        app.reset_highlight()
        self.assertFalse(self.root.tk.call("after", "info"))
        self.assertIsNone(app.popup)

    def test_layout_center_circle_and_rings(self):
        for n, ring_count in ((1, 1), (2, 1), (12, 1), (13, 2), (40, 3)):
            with self.subTest(n=n):
                points = gui.node_positions(n, 640, 400)
                self.assertEqual(len(set(points)), n)
                radii = {round(math.hypot(x - 320, y - 200), 4) for x, y in points}
                self.assertEqual(len(radii), ring_count)
                if n == 1:
                    self.assertEqual(points, [(320, 200)])
                self.assertNotEqual(points, gui.node_positions(n, 720, 480))


class GuiEnvironmentTests(unittest.TestCase):
    def test_missing_tkinter_skips_widget_tests(self):
        with patch.dict(sys.modules, {"tkinter": None}):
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
                self.assertIn("display", result.skipped[0][1].lower())
        with patch.object(tk, "Tk", side_effect=tk.TclError("unexpected Tk application error")):
            result = GraphWindowTests("test_startup_uses_sample_and_valid_vertex_defaults").run()
        self.assertEqual(len(result.errors), 1)
        self.assertIn("unexpected Tk application error", result.errors[0][1])


if __name__ == "__main__":
    unittest.main()
