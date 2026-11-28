"""Desktop graph explorer. Run with python -m src.gui [graph_file]."""

import argparse
import ctypes
from pathlib import Path
import re
import sys
import tkinter as tk
from tkinter import filedialog, ttk

from src.dijkstra import dijkstra
from src.display import format_result
from src.graph import load_graph
from src.gui_view import (ACCENT, BORDER, EDGE, ERROR, ERROR_BG, ERROR_BORDER, MUTED, RAIL, SHELL,
                          SPACE_XS, SPACE_SM, SPACE_MD, SPACE_LG, SURFACE, GraphScene,
                          ReadOnlyText, configure_styles, line_icon)
from src.kruskal import kruskal
from src.prim import prim
from src.traversal import bfs, dfs

FIXTURES = Path(__file__).resolve().parents[1] / "test_data"
EXAMPLES = {"Sample": "sample", "Disconnected": "disconnected", "Negative weights": "negative",
            "Equal weights": "tie", "Zero weights": "zero_weight", "Single vertex": "single_vertex"}
ALGORITHMS = {"DFS": dfs, "BFS": bfs, "Dijkstra": dijkstra, "Prim": prim, "Kruskal": kruskal}
DESCRIPTIONS = {"DFS": "Depth-first search", "BFS": "Breadth-first search", "Dijkstra": "Shortest path",
                "Prim": "Minimum spanning tree", "Kruskal": "Minimum spanning tree"}
INSPECT_HINT = "Point at a node or edge, or enter a vertex ID or edge (e.g. 0-1)."
PARAMETERS_CHANGED = "Parameters changed. Run the algorithm to calculate a new result."


def _canonical(u, v):
    return min(u, v), max(u, v)


class GraphWindow:
    """Coordinate the current graph, form, result and display jobs."""

    def __init__(self, root, path=None):
        self.root = root
        self.graph = None
        self.active_path = None
        self.result = {}
        self.arguments = {}
        self.route = []
        self.animation_job = None
        self.copy_timer = None
        self.frame = 0
        self.highlighting = False
        self._updating_inputs = False
        self._selected = "Dijkstra"
        self._final_vertices = ()
        self._edge_weights = {}
        self._pinned_target = None
        self.algorithm = tk.StringVar(root, self._selected)
        self.start = tk.StringVar(root, "0")
        self.end = tk.StringVar(root, "0")
        self.source = tk.StringVar(root, "No file loaded")
        self.file_details = tk.StringVar(root, "Choose a graph file")
        self.example = tk.StringVar(root)
        self.summary = tk.StringVar(root, "No graph loaded")
        self.hint = tk.StringVar(root, "Open a graph to enable calculation.")
        self.status = tk.StringVar(root)
        self.error = tk.StringVar(root)
        self.field_error = tk.StringVar(root)
        self.legend = tk.StringVar(root)
        self.result_status = tk.StringVar(root, "Load a graph to get started.")
        self.raw_expanded = True
        self._raw_preference = None
        self.query = tk.StringVar(root)
        self.ui, self.mono = configure_styles(root)
        root.title("Graph Visualizer")
        root.minsize(860, 580)
        root.geometry("1060x740")
        root.configure(bg=SURFACE)
        self._build()
        self._edit_traces = [
            (var, var.trace_add("write", lambda *_, key=key: self._argument_changed(key)))
            for key, var in (("start", self.start), ("end", self.end))
        ]
        self._escape_binding = root.bind("<Escape>", self._escape, add=True)
        self.page.bind("<Destroy>", self._destroy)
        self.select(self._selected)
        if path is None and (FIXTURES / "sample.txt").is_file():
            path = FIXTURES / "sample.txt"
        if path is not None and self.load_file(path):
            self.run()

    def _build(self):
        page = self.page = ttk.Frame(self.root)
        page.pack(fill="both", expand=True)
        page.columnconfigure(0, weight=1)
        page.rowconfigure(2, weight=1)
        header = ttk.Frame(page, padding=(SPACE_LG, 5))
        header.grid(row=0, sticky="ew")
        header.columnconfigure(1, weight=1)
        line_icon(header, "graph").grid(row=0, column=0, rowspan=2, padx=(0, SPACE_SM))
        ttk.Label(header, text="Graph Visualizer", style="Title.TLabel").grid(row=0, column=1, sticky="w")
        ttk.Label(header, text="CSS113 · Data Structures & Algorithms", style="HeaderMeta.TLabel").grid(
            row=1, column=1, sticky="w")
        ttk.Label(header, textvariable=self.summary).grid(row=0, column=2, sticky="se")
        self.graph_kind = ttk.Label(header, style="HeaderMeta.TLabel")
        self.graph_kind.grid(row=1, column=2, sticky="ne")

        self.banner = ReadOnlyText(page, height=2, face=(self.ui, 10), foreground=ERROR,
                                   background=ERROR_BG, focus=True, border=ERROR_BORDER, mark="!")
        self.banner.grid(row=1, column=0, sticky="ew", padx=SPACE_MD, pady=(SPACE_XS, 0))
        self.banner.grid_remove()
        body = tk.Frame(page, bg=BORDER, borderwidth=0)
        body.grid(row=2, column=0, sticky="nsew")
        body.columnconfigure(2, weight=1)
        body.rowconfigure(0, weight=1)
        self._build_sidebar(body)
        self._build_workspace(body)

    def _build_sidebar(self, parent):
        side = self.sidebar = ttk.Frame(parent, style="Rail.TFrame", padding=(SPACE_MD, SPACE_SM))
        side.grid(row=0, column=0, sticky="nsew", pady=(1, 0))
        tk.Frame(parent, bg=BORDER, width=1).grid(row=0, column=1, sticky="ns")
        side.columnconfigure(0, weight=1)
        side.rowconfigure(3, weight=1)

        # Only the bounded controls viewport scrolls. The action row is fixed.
        self.side_viewport = tk.Canvas(side, width=220, height=1, highlightthickness=0, bg=RAIL)
        self.side_viewport.grid(row=0, column=0, sticky="nsew")
        self.side_scroll = ttk.Scrollbar(side, orient="vertical", command=self.side_viewport.yview)
        self.side_viewport.configure(yscrollcommand=self.side_scroll.set)
        gutter = self.side_scroll.winfo_reqwidth()
        side.columnconfigure(1, minsize=gutter)
        controls = ttk.Frame(self.side_viewport, style="Rail.TFrame", padding=(0, 0, SPACE_XS, 0))
        self.side_content = self.side_viewport.create_window(0, 0, anchor="nw", window=controls)
        self.controls = controls
        self.side_viewport.bind("<Configure>", self._fit_controls)
        controls.bind("<Configure>", self._fit_controls)
        side.bind("<Configure>", self._fit_controls)
        controls.columnconfigure(0, weight=1)
        ttk.Label(controls, text="Graph source", style="RailSection.TLabel").grid(row=0, sticky="w")
        card = tk.Frame(controls, bg=SURFACE, highlightthickness=1, highlightbackground=BORDER,
                        padx=SPACE_SM, pady=SPACE_XS)
        card.grid(row=1, sticky="ew", pady=SPACE_XS)
        card.columnconfigure(1, weight=1)
        line_icon(card, "file").grid(row=0, column=0, rowspan=2, padx=(0, SPACE_XS))
        self.filename = ReadOnlyText(card, height=1, face=(self.ui, 10, "bold"), focus=True,
                                     gutter="TFrame", border=SURFACE, wrap="char", pad=(1, 0))
        self.filename.grid(row=0, column=1, sticky="ew")
        self.filename.set(self.source.get())
        ttk.Label(card, textvariable=self.file_details, style="HeaderMeta.TLabel").grid(row=1, column=1, sticky="w")
        self.browse_button = ttk.Button(controls, text="Open graph file…", command=self.browse)
        self.browse_button.grid(row=2, sticky="ew")
        values = [label for label, stem in EXAMPLES.items() if (FIXTURES / (stem + ".txt")).is_file()]
        self.examples = ttk.Combobox(controls, width=1, font=(self.ui, 10), state="readonly" if values else "disabled",
                                     values=values, textvariable=self.example)
        self.example.set("Example graphs")
        self.examples.grid(row=3, sticky="ew", pady=(SPACE_XS, 0))
        self.examples.bind("<<ComboboxSelected>>", self._pick_example)
        tk.Frame(controls, height=1, bg=BORDER).grid(row=4, sticky="ew", pady=(6, 4))

        ttk.Label(controls, text="Algorithm", style="RailSection.TLabel").grid(row=5, sticky="w", pady=(0, 2))
        self.radios = {}
        for row, name in enumerate(ALGORITHMS, start=6):
            button = ttk.Radiobutton(controls, text=name, value=name, variable=self.algorithm,
                                     command=lambda name=name: self.select(name))
            button.grid(row=row, sticky="ew")
            self.radios[name] = button
        self.algorithm_note = ttk.Label(controls, style="RailMuted.TLabel")
        self.algorithm_note.grid(row=11, sticky="w", padx=(SPACE_SM, 0))
        tk.Frame(controls, height=1, bg=BORDER).grid(row=12, sticky="ew", pady=(6, 3))
        ttk.Label(controls, text="Parameters", style="RailSection.TLabel").grid(row=13, sticky="w")
        form = self.form = ttk.Frame(controls, style="Rail.TFrame")
        form.grid(row=14, sticky="ew", pady=(2, 1))
        form.columnconfigure((0, 1), weight=1, uniform="arguments")
        self.start_label = ttk.Label(form, text="Source", style="RailMuted.TLabel")
        self.start_label.grid(row=0, column=0, sticky="w")
        self.end_label = ttk.Label(form, text="Destination", style="RailMuted.TLabel")
        self.end_label.grid(row=0, column=1, sticky="w", padx=(SPACE_XS, 0))
        self.start_entry = ttk.Entry(form, textvariable=self.start, width=3, font=(self.ui, 10))
        self.start_entry.grid(row=1, column=0, sticky="ew")
        self.end_entry = ttk.Entry(form, textvariable=self.end, width=3, font=(self.ui, 10))
        self.end_entry.grid(row=1, column=1, sticky="ew", padx=(SPACE_XS, 0))
        form.rowconfigure(0, minsize=self.start_label.winfo_reqheight())
        form.rowconfigure(1, minsize=self.start_entry.winfo_reqheight())
        self.no_parameters = ttk.Label(form, text="No parameters required", style="RailMuted.TLabel")
        self.no_parameters.grid(row=0, column=0, columnspan=2, rowspan=2, sticky="w")
        self.no_parameters.grid_remove()
        self.hint_label = ttk.Label(controls, textvariable=self.hint, style="RailMuted.TLabel", wraplength=216)
        self.hint_label.grid(row=15, sticky="w")
        self.field_message = ttk.Label(controls, textvariable=self.field_error,
                                       style="FieldError.TLabel", wraplength=204)
        self.field_message.grid(row=16, sticky="ew", pady=(SPACE_XS, 0))
        self.field_message.grid_remove()

        def bind_controls(widget):
            widget.bind("<MouseWheel>", self._scroll_controls, add=True)
            for child in widget.winfo_children():
                bind_controls(child)

        bind_controls(controls)
        for widget in (self.filename.text, self.browse_button, self.examples, *self.radios.values(),
                       self.start_entry, self.end_entry):
            widget.bind("<FocusIn>", lambda event: self._reveal(event.widget), add=True)
        self.side_viewport.bind("<MouseWheel>", self._scroll_controls)
        self.run_button = ttk.Button(side, text="Run Dijkstra", style="Primary.TButton", command=self.run)
        action_inset = (0, gutter + SPACE_XS)
        self.run_button.grid(row=1, column=0, columnspan=2, sticky="ew", padx=action_inset,
                             pady=(5, 2))
        self.reset_button = ttk.Button(side, text="Reset highlight", style="Reset.TButton", command=self.reset_highlight)
        self.reset_button.grid(row=2, column=0, columnspan=2, sticky="ew", padx=action_inset)
        for control in (*self.radios.values(), self.browse_button, self.run_button, self.reset_button):
            control.bind("<Return>", self._invoke_focused)
        self.start_entry.bind("<Return>", self._run_from_entry)
        self.end_entry.bind("<Return>", self._run_from_entry)

    def _build_workspace(self, parent):
        work = self.workspace = ttk.Frame(parent, padding=(SPACE_LG, 5))
        work.grid(row=0, column=2, sticky="nsew", pady=(1, 0))
        work.columnconfigure(0, weight=1)
        work.rowconfigure(1, weight=9, minsize=72)
        work.rowconfigure(7, weight=1, minsize=32)

        graph_header = ttk.Frame(work)
        graph_header.grid(row=0, sticky="ew", pady=(0, SPACE_XS))
        graph_header.columnconfigure(0, weight=1)
        ttk.Label(graph_header, text="Graph", style="Section.TLabel").grid(row=0, column=0, sticky="w")
        self.fit_button = ttk.Button(graph_header, text="Fit to view", command=lambda: self.renderer.fit_view())
        self.fit_button.grid(row=0, column=1, sticky="e")
        self.fit_button.bind("<Return>", self._invoke_focused)

        self.renderer = GraphScene(work, self.ui, self._update_inspector)
        self.renderer.grid(row=1, sticky="nsew")
        self.canvas = self.renderer.canvas
        legend_row = ttk.Frame(work)
        legend_row.grid(row=2, sticky="ew", pady=(SPACE_XS, 0))
        legend_row.columnconfigure(4, weight=1)
        self.legend_items = []
        for index in range(2):
            swatch = tk.Canvas(legend_row, width=22, height=11, bg=SURFACE, borderwidth=0,
                               highlightthickness=0, takefocus=False)
            line = swatch.create_line(0, 5, 21, 5, fill=EDGE, width=2)
            swatch.grid(row=0, column=2 * index, padx=(0, SPACE_XS))
            label = ttk.Label(legend_row, style="HeaderMeta.TLabel")
            label.grid(row=0, column=2 * index + 1, padx=(0, SPACE_MD))
            self.legend_items.append((swatch, line, label))
        self.legend_note = ttk.Label(legend_row, text="Hover to inspect", style="HeaderMeta.TLabel")
        self.legend_note.grid(row=0, column=4, sticky="e")

        detail = ttk.Frame(work)
        detail.grid(row=3, sticky="ew", pady=(2, 0))
        detail.columnconfigure(0, weight=1)
        self.inspector = ReadOnlyText(detail, height=1, face=(self.ui, 9), foreground=MUTED,
                                      focus=True, gutter="TFrame", border=SURFACE, pad=(0, 1))
        self.inspector.grid(row=0, column=0, sticky="ew")
        self.query_entry = ttk.Entry(detail, textvariable=self.query, width=7, font=(self.ui, 10))
        self.query_entry.grid(row=0, column=1, padx=(SPACE_XS, SPACE_XS))
        self.query_entry.bind("<Return>", self._inspect_query)
        self.inspect_button = ttk.Button(detail, text="Inspect", command=self._inspect_query)
        self.inspect_button.grid(row=0, column=2)
        self.inspect_button.bind("<Return>", self._invoke_focused)
        tk.Frame(work, height=1, bg=BORDER).grid(row=4, sticky="ew", pady=(SPACE_XS, 2))

        result_header = ttk.Frame(work)
        result_header.grid(row=5, sticky="ew")
        result_header.columnconfigure(0, weight=1)
        ttk.Label(result_header, text="Result", style="Section.TLabel").grid(row=0, column=0, sticky="w")
        self.result_feedback = ttk.Label(result_header, text="Pending", style="HeaderMeta.TLabel")
        self.result_feedback.grid(row=0, column=1, sticky="e")

        summary_panel = ttk.Frame(result_header)
        summary_panel.grid(row=1, column=0, columnspan=2, sticky="ew")
        summary_panel.columnconfigure(0, weight=1)
        summary_panel.rowconfigure(0, weight=1)
        self.result_state_label = ttk.Label(summary_panel, textvariable=self.result_status, style="ResultState.TLabel")
        self.result_state_label.grid(row=0, column=0, sticky="ew")
        self.metrics = ttk.Frame(summary_panel)
        self.metrics.grid(row=0, column=0, sticky="ew")
        self.metrics.grid_remove()
        self.result_cells = []
        for column in range(3):
            cell = ttk.Frame(self.metrics)
            cell.grid(row=0, column=column, sticky="nw", padx=(0, SPACE_SM))
            label = ttk.Label(cell, style="MetricLabel.TLabel")
            label.grid(sticky="w")
            value = ttk.Label(cell, style="Metric.TLabel")
            value.grid(sticky="w")
            self.result_cells.append((cell, label, value))
        summary_panel.configure(height=label.winfo_reqheight() + value.winfo_reqheight() + 4)
        summary_panel.grid_propagate(False)

        raw_bar = ttk.Frame(work, style="Shell.TFrame")
        raw_bar.grid(row=6, sticky="ew", pady=(2, 0))
        raw_bar.columnconfigure(1, weight=1)
        self.raw_toggle = ttk.Button(raw_bar, text="⌄  Raw output", style="Raw.TButton", command=self.toggle_raw)
        self.raw_toggle.grid(row=0, column=0, sticky="w")
        self.copy_button = ttk.Button(raw_bar, text="Copy output", style="Raw.TButton", command=self.copy_output)
        self.copy_button.grid(row=0, column=2, sticky="e")
        for button in (self.raw_toggle, self.copy_button):
            button.bind("<Return>", self._invoke_focused)
        self.raw = ReadOnlyText(work, height=2, face=(self.mono, 9), background=SHELL, focus=True,
                                border=SHELL, pad=(SPACE_SM, 2))
        self.raw.grid(row=7, sticky="nsew")
        self.output = self.raw.text
        work.bind("<Configure>", self._wrap_workspace)

    def _wrap_workspace(self, event):
        width = event.width
        if width != getattr(self, "_workspace_width", None):
            self._workspace_width = width
            self.result_state_label.configure(wraplength=max(1, width - 2 * SPACE_LG))
        self._apply_raw_policy()

    def toggle_raw(self):
        self._raw_preference = not self.raw_expanded
        self._apply_raw_policy()

    def _apply_raw_policy(self):
        auto_compact = (bool(self.banner.winfo_manager())
                        and 1 < self.workspace.winfo_height() < 470
                        and float(self.root.tk.call("tk", "scaling")) >= 1.8)
        expanded = not auto_compact if self._raw_preference is None else self._raw_preference
        if expanded == self.raw_expanded:
            return
        self.raw_expanded = expanded
        if self.raw_expanded:
            self.raw.grid()
            self.workspace.rowconfigure(7, weight=1, minsize=32)
            self.raw_toggle.configure(text="⌄  Raw output")
        else:
            self.raw.grid_remove()
            self.workspace.rowconfigure(7, weight=0, minsize=0)
            self.raw_toggle.configure(text="›  Raw output")

    @staticmethod
    def _invoke_focused(event):
        event.widget.invoke()
        return "break"

    def _run_from_entry(self, _):
        self.run_button.invoke()
        return "break"

    def _escape(self, _):
        if self.animation_job is not None:
            self.finish_animation()
            return "break"
        return None

    def _fit_controls(self, _):
        cv = self.side_viewport
        if cv.winfo_width() < 2:
            return
        width = cv.winfo_width()
        if int(cv.itemcget(self.side_content, "width")) != width:
            cv.itemconfigure(self.side_content, width=width)
        height = self.controls.winfo_reqheight()
        if self.sidebar.winfo_height() > 1:
            actions = self.run_button.winfo_reqheight() + self.reset_button.winfo_reqheight()
            available = self.sidebar.winfo_height() - (2 * SPACE_SM + 7 + actions)
            requested = max(1, min(height, available))
            if int(cv.cget("height")) != requested:
                cv.configure(height=requested)
        region = f"0 0 {width} {height}"
        if cv.cget("scrollregion") != region:
            cv.configure(scrollregion=region)
        if height > int(cv.cget("height")):
            if not self.side_scroll.winfo_manager():
                self.side_scroll.grid(row=0, column=1, sticky="ns")
            self._reveal(self.root.focus_get())
        else:
            if self.side_scroll.winfo_manager():
                self.side_scroll.grid_remove()
            if cv.yview()[0] > 0:
                cv.yview_moveto(0)

    def _reveal(self, widget):
        if widget is None or not str(widget).startswith(str(self.controls) + "."):
            return
        cv = self.side_viewport
        offset = widget.winfo_rooty() - self.controls.winfo_rooty()
        view_top = cv.canvasy(0)
        height = self.controls.winfo_reqheight()
        bottom = offset + widget.winfo_height()
        if widget in (self.start_entry, self.end_entry) and widget.instate(["invalid"]):
            message_bottom = self.field_message.winfo_rooty() - self.controls.winfo_rooty()
            message_bottom += self.field_message.winfo_height()
            if message_bottom - offset < cv.winfo_height():
                bottom = max(bottom, message_bottom)
        if offset < view_top:
            cv.yview_moveto(max(0, offset-3) / height)
        elif bottom > view_top + cv.winfo_height():
            cv.yview_moveto(max(0, bottom - cv.winfo_height()+3) / height)

    def _scroll_controls(self, event):
        self.side_viewport.yview_scroll(-1 if event.delta > 0 else 1, "units")
        return "break"

    def browse(self):
        path = filedialog.askopenfilename(parent=self.root, title="Open graph",
                                          filetypes=[("Graph files", "*.txt"), ("All files", "*")])
        if path and self.load_file(path):
            self.example.set("Choose an example")

    def _pick_example(self, _):
        stem = EXAMPLES.get(self.example.get())
        if stem:
            self.load_file(FIXTURES / (stem + ".txt"))
        self.example.set("Choose an example")

    def load_file(self, path):
        path = Path(path)
        try:
            graph = load_graph(path)
            weights = [str(weight) for _, _, weight in graph.edges]
        except (OSError, ValueError) as exc:
            active = f"Still using {self.source.get()}." if self.graph else "No graph is loaded."
            reason = str(exc).removeprefix(f"cannot read graph file {path}: ").removeprefix(f"{path}: ")
            self._show_error(f"Unable to load {self._compact(path.name, 36)}. {self._compact(active, 76)}"
                             f"\n{reason}\nFile: {path.absolute()}")
            return False
        self.graph = graph
        self.active_path = path
        self._edge_weights = {(u, v): weight for (u, v, _), weight in zip(graph.edges, weights)}
        self.source.set(path.name)
        self.filename.set(path.name)
        self.file_details.set("Weighted · Undirected")
        self.graph_kind.configure(text="Weighted · Undirected")
        self.summary.set(f"{graph.n} {'vertex' if graph.n == 1 else 'vertices'}  ·  "
                         f"{len(weights)} {'edge' if len(weights) == 1 else 'edges'}")
        self._updating_inputs = True
        try:
            self.start.set("0")
            self.end.set(str(min(4, graph.n-1)))
        finally:
            self._updating_inputs = False
        self._show_error("")
        self._clear_result("Run the selected algorithm to show its result.")
        self.query.set("")
        self.renderer.load(graph, weights)
        self._sync_controls()
        return True

    def select(self, name):
        changed = name != self._selected
        self._selected = name
        self.algorithm.set(name)
        if changed:
            self._show_error("")
            self._clear_result(f"{name} selected. Run the algorithm to update the graph.")
        self._sync_controls()

    def _sync_controls(self):
        available = self.graph is not None
        name = self._selected
        has_start = name != "Kruskal"
        has_end = name == "Dijkstra"
        self.start_label.configure(text="Source" if has_end else "Start vertex")
        for widgets, shown in (((self.start_label, self.start_entry), has_start),
                               ((self.end_label, self.end_entry), has_end),
                               ((self.no_parameters,), not has_start)):
            for widget in widgets:
                (widget.grid if shown else widget.grid_remove)()
        if has_start:
            self.start_entry.grid_configure(columnspan=1 if has_end else 2)
        self.start_entry.configure(state="normal" if available and has_start else "disabled")
        self.end_entry.configure(state="normal" if available and has_end else "disabled")
        self.run_button.configure(text=f"Run {name}")
        self.algorithm_note.configure(text=DESCRIPTIONS[name])
        for button in (self.run_button, self.fit_button, self.inspect_button, self.query_entry):
            button.state(["!disabled" if available else "disabled"])
        self.reset_button.state(["!disabled" if self.highlighting else "disabled"])
        self.copy_button.state(["!disabled" if self.result else "disabled"])
        if not available:
            self.hint.set("Open a graph to enable calculation.")
        elif not has_start:
            self.hint.set("Uses the whole graph.")
        else:
            self.hint.set(f"Valid vertex IDs: 0–{self.graph.n - 1}")
        self._update_inspector(self.renderer.hover_target)

    def _argument_changed(self, key):
        if self._updating_inputs or self.graph is None or self._selected == "Kruskal":
            return
        if key == "end" and self._selected != "Dijkstra":
            return
        self._show_error("")
        self._clear_result(PARAMETERS_CHANGED)

    def _show_error(self, message, field=None):
        self.error.set(message)
        self.banner.set(message)
        (self.banner.grid if message and field is None else self.banner.grid_remove)()
        self._apply_raw_policy()
        self.start_entry.state(["invalid" if field is self.start_entry else "!invalid"])
        self.end_entry.state(["invalid" if field is self.end_entry else "!invalid"])
        self.field_error.set(message if field is not None else "")
        (self.field_message.grid if field is not None else self.field_message.grid_remove)()
        if field is not None:
            field.focus_set()
        if not self.result:
            self.result_feedback.configure(text="Error" if message else "Pending",
                                           style="ResultError.TLabel" if message else "HeaderMeta.TLabel")

    def _clear_result(self, message):
        self._cancel_animation()
        self._finish_copy()
        self.result, self.arguments = {}, {}
        self.route = []
        self._final_vertices = ()
        self.frame = 0
        self.highlighting = False
        self._pinned_target = None
        self.renderer.set_result()
        self.raw.set("")
        self.result_status.set(message)
        self.result_feedback.configure(text="Pending", style="HeaderMeta.TLabel")
        self.result_state_label.grid()
        self.metrics.grid_remove()
        self.copy_button.state(["disabled"])
        self.reset_button.state(["disabled"])
        self._update_legend()
        self._update_inspector(None)

    def _vertex(self, value, title):
        try:
            vertex = int(value)
        except ValueError:
            raise ValueError(f"{title} must be an integer.") from None
        if not 0 <= vertex < self.graph.n:
            raise ValueError(f"{title} must be between 0 and {self.graph.n - 1}.")
        return vertex

    def run(self):
        if self.graph is None:
            return
        name = self._selected
        field = None
        try:
            if name == "Kruskal":
                args = {}
            else:
                field = self.start_entry
                start = self._vertex(self.start.get(), "Source vertex" if name == "Dijkstra" else "Start vertex")
                if name == "Dijkstra":
                    field = self.end_entry
                    end = self._vertex(self.end.get(), "Destination vertex")
                    args = {"source": start, "destination": end}
                else:
                    args = {"start": start}
            field = None
            result = ALGORITHMS[name](self.graph, **args)
            text = format_result(name, args, result)
        except ValueError as exc:
            self._clear_result("Calculation could not complete. Check the message above.")
            self._show_error(str(exc), field)
            return
        self._clear_result("")
        self._show_error("")
        self.arguments, self.result = args, result
        self.highlighting = True
        self.route = self._steps(name, result)
        self._display_result(name, result, text)
        roles = {args["start"]: "Start"} if "start" in args else {}
        if name == "Dijkstra":
            u, v = args["source"], args["destination"]
            roles = {u: "Source / destination"} if u == v else {u: "Source", v: "Destination"}
        order = result.get("visit_order", result.get("path", []))
        badges = {vertex: index for index, vertex in enumerate(order, 1)}
        self._final_vertices = tuple(dict.fromkeys([*order, *(v for group in result.get("components", ()) for v in group)]))
        selected = tuple(edge for edge, _ in self.route if edge is not None)
        self.renderer.set_result(selected, roles, badges)
        self._update_legend()
        self._sync_controls()
        if sys.stdout is not None:
            print(text)
        if len(self.route) > 1:
            self._advance()
        else:
            self.finish_animation()

    def _steps(self, name, result):
        if name in ("DFS", "BFS"):
            order = result["visit_order"]
            parent = {v: u for u, v in result["tree_edges"]}
            return [(_canonical(parent[v], v) if v in parent else None, (v,)) for v in order]
        if name == "Dijkstra":
            path = result["path"]
            return [(None, (path[0],)), *[(_canonical(u, v), (v,)) for u, v in zip(path, path[1:])]] if path else []
        return [(_canonical(u, v), (u, v)) for u, v, _ in result["edges"]]

    def _display_result(self, name, result, text):
        metrics = []
        feedback = "Success"
        if name in ("DFS", "BFS"):
            heading = f"{name} · Search tree"
            order = result["visit_order"]
            metrics = [("Visit order", self._format_sequence(order), "Sequence.TLabel"),
                       ("Visited vertices", str(len(order)), "Metric.TLabel"),
                       ("Tree edges", str(len(result["tree_edges"])), "Metric.TLabel")]
        elif name == "Dijkstra":
            path = result["path"]
            heading = "Dijkstra · Shortest path" if path else "Dijkstra · No path found"
            if path:
                metrics = [("Shortest path", self._format_sequence(path), "Sequence.TLabel"),
                           ("Total weight", self._compact(result["total_weight"], 12), "Metric.TLabel")]
            else:
                feedback = "No path"
        else:
            forest = result["status"] == "msf"
            kind = "Minimum spanning forest (MSF)" if forest else "Minimum spanning tree (MST)"
            heading = f"{name} · {kind}"
            feedback = "Success · MSF" if forest else "Success · MST"
            metrics = [("Total weight", self._compact(result["total_weight"], 12), "Metric.TLabel"),
                       ("Selected edges", str(len(result["edges"])), "Metric.TLabel"),
                       ("Components", str(result["component_count"]), "Metric.TLabel")]
        self.result_status.set(heading)
        self.result_feedback.configure(text=feedback, style="Success.TLabel" if metrics else "HeaderMeta.TLabel")
        for index, (cell, label, value) in enumerate(self.result_cells):
            if index < len(metrics):
                caption, content, style = metrics[index]
                label.configure(text=caption)
                value.configure(text=content, style=style)
                self.metrics.columnconfigure(index, weight=2 if style == "Sequence.TLabel" else 1)
                cell.grid()
            else:
                self.metrics.columnconfigure(index, weight=0)
                cell.grid_remove()
        if metrics:
            self.result_state_label.grid_remove()
            self.metrics.grid()
        self.raw.set(text)

    @classmethod
    def _format_sequence(cls, values):
        preview = values if len(values) <= 5 else [*values[:3], "…", values[-1]]
        return " → ".join(cls._compact(value, 8) for value in preview)

    @staticmethod
    def _compact(value, width=18):
        text = str(value)
        return text if len(text) <= width else text[:width-7] + "…" + text[-6:]

    def _update_legend(self):
        name = self._selected
        active = ""
        if not self.result or not self.highlighting:
            text = "Vertex IDs and edge weights"
        elif name in ("DFS", "BFS"):
            text = "# Visit order  ·  Thick line: search tree  ·  Start"
            active = "Search tree" if self.route else ""
        elif name == "Dijkstra":
            text = ("# Path order  ·  Thick line: shortest path"
                    if self.result["status"] == "success" else "Source / destination  ·  No path")
            if any(edge for edge, _ in self.route):
                active = "Shortest path"
        else:
            kind = self.result["status"].upper()
            text = f"Thick line: {kind} result edges"
            active = f"{kind} edges" if self.route else ""
            if name == "Prim":
                text += "  ·  Start: origin"
        # Keep legend height independent of label placement. Otherwise a
        # changed legend can resize the canvas and undo the very placement.
        if len(self._edge_weights) > 48:
            text += "  ·  Some weights hidden; inspect any edge"
        first, second = self.legend_items
        first[0].itemconfigure(first[1], fill=ACCENT if active else EDGE, width=3 if active else 2)
        first[2].configure(text=active or "Graph edges")
        if active:
            second[0].grid()
            second[2].configure(text="Other edges")
            second[2].grid()
        else:
            second[0].grid_remove()
            second[2].grid_remove()
        self.legend_note.configure(text="Some weights hidden" if len(self._edge_weights) > 48 else "Hover to inspect")
        self.legend.set(text)

    def _advance(self):
        self.animation_job = None
        edge, vertices = self.route[self.frame]
        self.renderer.highlight((edge,) if edge is not None else (), vertices)
        self.frame += 1
        if self.frame == len(self.route):
            self.finish_animation()
        else:
            delay = max(18, min(115, 2000 // len(self.route)))
            self.animation_job = self.root.after(delay, self._advance)

    def _cancel_animation(self):
        if self.animation_job is not None:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None

    def finish_animation(self):
        self._cancel_animation()
        for edge, vertices in self.route[self.frame:]:
            self.renderer.highlight((edge,) if edge is not None else (), vertices)
        self.renderer.highlight(vertices=self._final_vertices)
        self.frame = len(self.route)

    def reset_highlight(self):
        if not self.highlighting:
            return
        self._cancel_animation()
        self.highlighting = False
        self.route = []
        self._final_vertices = ()
        self._pinned_target = None
        self.renderer.set_result()
        self.reset_button.state(["disabled"])
        self._update_legend()
        self._update_inspector(None)

    def copy_output(self):
        if self.result:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.raw.value)
            self._finish_copy()
            self.copy_button.configure(text="Copied")
            self.copy_timer = self.root.after(1100, self._finish_copy)

    def _finish_copy(self):
        if self.copy_timer is not None:
            self.root.after_cancel(self.copy_timer)
            self.copy_timer = None
        self.copy_button.configure(text="Copy output")

    def vertex_details(self, vertex):
        neighbors = self.graph.adjacency[vertex]
        ids = ", ".join(str(v) for v, _ in neighbors) or "none"
        return f"Vertex {vertex} · Degree {len(neighbors)} · Neighbors: {ids}"

    def _update_inspector(self, hovered):
        target = hovered or self._pinned_target
        if target is None:
            text = INSPECT_HINT if self.graph else "Load a graph to inspect its vertices and edges."
        elif target[0] == "vertex":
            text = self.vertex_details(target[1])
        else:
            u, v = target[1]
            text = f"Edge {u}–{v} · Weight: {self._edge_weights[(u, v)]}"
        self.status.set(text)
        self.inspector.set(text)

    def _inspect_query(self, _=None):
        if self.graph is None:
            return "break"
        query = self.query.get().strip()
        match = re.fullmatch(r"([0-9]+)(?:\s*[-–,]\s*([0-9]+))?", query)
        try:
            if match:
                u = int(match[1])
                if match[2] is None and u < self.graph.n:
                    self._pinned_target = "vertex", u
                    self.renderer.inspect(None)
                    self._update_inspector(None)
                    return "break"
                if match[2] is not None:
                    edge = _canonical(u, int(match[2]))
                    if edge in self._edge_weights:
                        self._pinned_target = "edge", edge
                        self.renderer.inspect(None)
                        self._update_inspector(None)
                        return "break"
        except ValueError:
            pass
        self._pinned_target = None
        self.renderer.inspect(None)
        message = "No matching vertex or edge. Use an ID or two endpoints (e.g. 0-1)."
        self.status.set(message)
        self.inspector.set(message)
        return "break"

    def _destroy(self, _):
        self._cancel_animation()
        if self.copy_timer is not None:
            self.root.after_cancel(self.copy_timer)
            self.copy_timer = None
        for variable, trace in self._edit_traces:
            variable.trace_remove("write", trace)
        self.root.unbind("<Escape>", self._escape_binding)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Explore a weighted graph.")
    parser.add_argument("graph_file", nargs="?", type=Path)
    args = parser.parse_args(argv)
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass
    root = tk.Tk()
    GraphWindow(root, args.graph_file)
    root.mainloop()


if __name__ == "__main__":
    main()
