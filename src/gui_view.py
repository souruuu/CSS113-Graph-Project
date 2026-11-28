"""Tk widgets and the retained graph scene for the desktop visualizer."""

import math
import tkinter as tk
from tkinter import font, ttk

from src.gui_layout import circular_order, connected_components, layout_graph, place_weights
from src.gui_raster import circle_tile, dense_backdrop, png, stroke_tile

SURFACE = "#FFFFFF"
SHELL = "#F3F5F8"
RAIL = "#F6F7F9"
CANVAS = "#FAFBFD"
INK = "#172033"
MUTED = "#56677F"
BORDER = "#E2E8F0"
CONTROL_BORDER = "#C8D4E3"
ACCENT = "#2563EB"
ACCENT_DARK = "#194EC9"
ACCENT_LIGHT = "#DBEAFE"
EDGE = "#94A3B8"
DISABLED = "#64748B"
SUCCESS = "#15803D"
ERROR = "#B91C1C"
ERROR_BG = "#FEF2F2"
ERROR_BORDER = "#F2C4C4"
SPACE_XS, SPACE_SM, SPACE_MD, SPACE_LG = 4, 8, 12, 16
UI = "Segoe UI"
MONO = "Consolas"


def configure_styles(root):
    families = {name.casefold() for name in font.families(root)}
    ui = UI if UI.casefold() in families else font.nametofont("TkDefaultFont", root=root).actual("family")
    mono = MONO if MONO.casefold() in families else font.nametofont("TkFixedFont", root=root).actual("family")
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", font=(ui, 10), foreground=INK, background=SURFACE)
    style.configure("TFrame", background=SURFACE)
    style.configure("Shell.TFrame", background=SHELL)
    style.configure("Rail.TFrame", background=RAIL)
    style.configure("TLabel", background=SURFACE, foreground=INK)
    style.configure("Title.TLabel", font=(ui, 17, "bold"))
    style.configure("Section.TLabel", font=(ui, 11, "bold"))
    style.configure("HeaderMeta.TLabel", foreground=MUTED, font=(ui, 9))
    style.configure("RailSection.TLabel", background=RAIL, font=(ui, 11, "bold"))
    style.configure("RailMuted.TLabel", background=RAIL, foreground=MUTED, font=(ui, 9))
    style.configure("MetricLabel.TLabel", foreground=MUTED, font=(ui, 10))
    style.configure("ResultState.TLabel", foreground=MUTED)
    style.configure("Success.TLabel", foreground=SUCCESS, font=(ui, 9, "bold"))
    style.configure("ResultError.TLabel", foreground=ERROR, font=(ui, 9, "bold"))
    style.configure("Metric.TLabel", foreground=INK, font=(ui, 21, "bold"))
    style.configure("Sequence.TLabel", foreground=INK, font=(ui, 17, "bold"))
    style.configure("ErrorIcon.TLabel", background=ERROR_BG, foreground=ERROR, font=(ui, 11, "bold"))
    style.configure("FieldError.TLabel", background=ERROR_BG, foreground=ERROR,
                    font=(ui, 9), padding=(SPACE_XS, 2))
    style.configure("TButton", padding=(SPACE_SM, 4), foreground=INK, background=SURFACE,
                    bordercolor=CONTROL_BORDER, lightcolor=SURFACE, darkcolor=SURFACE, focuscolor=ACCENT)
    style.map("TButton", foreground=[("disabled", DISABLED)],
              bordercolor=[("focus", ACCENT), ("active", EDGE)],
              background=[("disabled", RAIL), ("pressed", ACCENT_LIGHT), ("active", CANVAS)])
    style.configure("Primary.TButton", padding=(SPACE_MD, 6), font=(ui, 10, "bold"),
                    background=ACCENT, bordercolor=ACCENT, lightcolor=ACCENT, darkcolor=ACCENT,
                    foreground=SURFACE, focuscolor="#D8E7FF", focusthickness=1)
    style.map("Primary.TButton",
              foreground=[("disabled", MUTED), ("!disabled", SURFACE)],
              background=[("disabled", SHELL), ("pressed", ACCENT_DARK), ("active", ACCENT_DARK)],
              bordercolor=[("disabled", BORDER), ("focus", ACCENT_DARK), ("active", ACCENT_DARK)],
              lightcolor=[("disabled", SHELL), ("active", ACCENT_DARK)],
              darkcolor=[("disabled", SHELL), ("active", ACCENT_DARK)])
    for name, background, weight in (("Raw.TButton", SHELL, "bold"), ("Reset.TButton", RAIL, "normal")):
        style.configure(name, padding=(SPACE_SM, 3), font=(ui, 9, weight), background=background,
                        bordercolor=background, lightcolor=background, darkcolor=background)
        style.map(name, foreground=[("disabled", DISABLED), ("!disabled", MUTED)],
                  bordercolor=[("focus", ACCENT)],
                  background=[("pressed", ACCENT_LIGHT), ("active", SURFACE)])
    style.configure("TRadiobutton", padding=(SPACE_SM, 3), background=RAIL, foreground=INK,
                    indicatorbackground=SURFACE, indicatorforeground=ACCENT_DARK, indicatorsize=11,
                    indicatorcolor=EDGE, indicatormargin=(0, 0, SPACE_SM, 0), focuscolor=ACCENT)
    style.map("TRadiobutton", background=[("pressed", "#CFE2FC"), ("selected active", "#D3E5FF"),
                                          ("selected", ACCENT_LIGHT), ("focus", SURFACE),
                                          ("active", "#EDF3FB")],
              foreground=[("disabled", DISABLED), ("selected", ACCENT_DARK)],
              font=[("selected", (ui, 10, "bold"))],
              indicatorbackground=[("selected", ACCENT)])
    style.configure("TEntry", padding=(SPACE_SM, 4), fieldbackground=SURFACE,
                    bordercolor=CONTROL_BORDER, lightcolor=SURFACE, darkcolor=SURFACE)
    style.map("TEntry", bordercolor=[("invalid", ERROR), ("focus", ACCENT)],
              fieldbackground=[("invalid", ERROR_BG), ("disabled", RAIL)],
              foreground=[("disabled", DISABLED)])
    style.configure("TCombobox", padding=(SPACE_SM, 3), fieldbackground=SURFACE,
                    background=SURFACE, bordercolor=CONTROL_BORDER, lightcolor=SURFACE, darkcolor=SURFACE,
                    arrowcolor=MUTED)
    style.map("TCombobox", bordercolor=[("focus", ACCENT), ("active", CONTROL_BORDER)],
              fieldbackground=[("disabled", SHELL), ("readonly", SURFACE)],
              selectbackground=[("readonly", SURFACE)], selectforeground=[("readonly", INK)])
    style.configure("TScrollbar", background=BORDER, troughcolor=SHELL, gripcount=0,
                    bordercolor=SHELL, lightcolor=SHELL, darkcolor=SHELL, arrowcolor=MUTED, width=12)
    return ui, mono


def line_icon(parent, kind):
    """Draw a small noninteractive mark using the same colors as the graph."""
    scale = float(parent.tk.call("tk", "scaling")) / (96 / 72)
    size = (28 if kind == "graph" else 18) * scale
    icon = tk.Canvas(parent, width=round(size), height=round(size), bg=SURFACE,
                     borderwidth=0, highlightthickness=0, takefocus=False)
    if kind == "graph":
        nodes = ((14, 5), (5, 22), (23, 22))
        for (x, y), (u, v) in zip(nodes, nodes[1:] + nodes[:1]):
            icon.create_line(x*scale, y*scale, u*scale, v*scale, width=1.8*scale, fill=ACCENT)
        for x, y in nodes:
            icon.create_oval((x-3)*scale, (y-3)*scale, (x+3)*scale, (y+3)*scale,
                             width=1.8*scale, fill=SURFACE, outline=ACCENT)
    else:
        corners = (4, 2, 11, 2, 15, 6, 15, 16, 4, 16, 4, 2)
        icon.create_line(*(point*scale for point in corners), width=1.3*scale, fill=MUTED)
        icon.create_line(11*scale, 2*scale, 11*scale, 6*scale, 15*scale, 6*scale,
                         width=1.3*scale, fill=MUTED)
    return icon


class ReadOnlyText(ttk.Frame):
    """Keep a fixed scrollbar gutter so wrapping does not change when it appears."""

    def __init__(self, master, *, height, face, foreground=INK, background=SURFACE, focus=False,
                 gutter="Shell.TFrame", border=None, wrap="word", mark=None, pad=(7, 3)):
        super().__init__(master, style=gutter)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.text = tk.Text(self, height=height, width=1, wrap=wrap, font=face,
                            bg=background, fg=foreground, padx=pad[0], pady=pad[1],
                            state="disabled", takefocus=focus, relief="flat", borderwidth=0,
                            highlightthickness=int(focus), highlightbackground=border or BORDER,
                            highlightcolor=ACCENT, cursor="arrow")
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.text.yview)
        self.columnconfigure(1, minsize=self.scrollbar.winfo_reqwidth())
        # Base the allocation on the text. The scrollbar's minimum height
        # must not grow the panel just enough to hide the scrollbar again.
        self.configure(height=self.text.winfo_reqheight())
        self.grid_propagate(False)
        self.text.grid(sticky="nsew")
        self.scrollbar.grid(row=0, column=1, sticky="ns")
        self.text.configure(yscrollcommand=self._scroll)
        self.value = ""
        if mark:
            ttk.Label(self, text=mark, style="ErrorIcon.TLabel").grid(row=0, column=0, sticky="nw")
            self.text.grid_configure(padx=(22, 0))

    def _scroll(self, first, last):
        self.scrollbar.set(first, last)
        visible = float(first) > 0 or float(last) < 1
        if visible != bool(self.scrollbar.winfo_manager()):
            (self.scrollbar.grid if visible else self.scrollbar.grid_remove)()

    def set(self, value):
        if self.value == value:
            return
        self.value = value
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", value)
        self.text.configure(state="disabled")
        self.text.yview_moveto(0)


class GraphScene(ttk.Frame):
    """Retain edge and node items across resize and update their coordinates/styles."""

    def __init__(self, master, ui, on_inspect):
        super().__init__(master)
        # The workspace allocates the viewport. A scrollbar must not change
        # this frame's requested size and trigger the inverse layout again.
        self.grid_propagate(False)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(self, width=1, height=1, bg=CANVAS, bd=0, highlightthickness=1,
                                highlightbackground=BORDER, highlightcolor=ACCENT, takefocus=False)
        self.canvas.grid(sticky="nsew")
        self.vertical = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.horizontal = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        self.vertical.grid(row=0, column=1, sticky="ns")
        self.horizontal.grid(row=1, column=0, sticky="ew")
        self.canvas.configure(yscrollcommand=self.vertical.set, xscrollcommand=self.horizontal.set)
        for scrollbar in (self.vertical, self.horizontal):
            scrollbar.grid_remove()
        self.bind("<Configure>", self._queue_resize)
        self.canvas.bind("<Motion>", self._pointer)
        self.canvas.bind("<Button-1>", self._pointer)
        self.canvas.bind("<Leave>", lambda _: self.inspect(None))
        self.canvas.bind("<MouseWheel>", self._wheel)
        self.canvas.bind("<Shift-MouseWheel>", self._wheel_horizontal)
        self.canvas.bind("<Destroy>", self._destroy)
        self.on_inspect = on_inspect
        self.base_radius = max(18, font.Font(master, family=ui, size=10).metrics("linespace") // 2 + 9)
        self.radius = self.base_radius
        self.node_font = font.Font(master, family=ui, size=12, weight="bold")
        self.caption_font = font.Font(master, family=ui, size=9, weight="bold")
        self.caption_height = self.caption_font.metrics("linespace")
        self.weight_font = font.Font(master, family=ui, size=10, weight="bold")
        self.grid_image = None
        self.grid_item = None
        self.edge_faces = {}
        self.node_faces = {}
        self.stroke_photos = {}
        self.node_photos = {}
        self.edge_layer = None
        self.edge_layer_photo = None
        self.smooth = False
        self.fit_compact = False
        self.graph = None
        self.groups = ()
        self.points = {}
        self.extent = (1, 1)
        self.edge_items = {}
        self.edge_width = 1.5
        self.node_items = {}
        self.weight_items = {}
        self.inspectable_items = {}
        self.weight_values = {}
        self.weight_sizes = {}
        self.geometry = None
        self.resize_job = None
        self.selected = set()
        self.lit_edges = set()
        self.lit_nodes = set()
        self.roles = {}
        self.badges = {}
        self.hover_target = None

    def _wheel(self, event):
        if self.vertical.winfo_ismapped():
            self.canvas.yview_scroll(-1 if event.delta > 0 else 1, "units")
        return "break"

    def _wheel_horizontal(self, event):
        if self.horizontal.winfo_ismapped():
            self.canvas.xview_scroll(-1 if event.delta > 0 else 1, "units")
        return "break"

    def _queue_resize(self, _):
        if self.resize_job is None:
            self.resize_job = self.after_idle(self._settle_resize)

    def _cancel_resize(self):
        if self.resize_job is not None:
            self.after_cancel(self.resize_job)
            self.resize_job = None

    def _settle_resize(self):
        self.resize_job = None
        self.redraw()

    def _destroy(self, _):
        self._cancel_resize()
        self.stroke_photos.clear()
        self.node_photos.clear()
        self.grid_image = self.edge_layer_photo = None

    def load(self, graph, weights):
        self.graph = graph
        self.groups = connected_components(graph.adjacency) if graph else ()
        if len(self.groups) == 1:
            self.groups = (circular_order(self.groups[0], graph.edges),)
        self.canvas.delete("all")
        self.grid_item = None
        self.edge_faces.clear()
        self.node_faces.clear()
        self.stroke_photos.clear()
        self.edge_layer = self.edge_layer_photo = None
        self.fit_compact = False
        # Only resizes can translate existing items. A fresh graph's items
        # start at the origin even when it has the same geometry as before.
        self.points = {}
        self.geometry = None
        self.edge_items.clear()
        self.node_items.clear()
        self.weight_items.clear()
        self.inspectable_items.clear()
        self.weight_values.clear()
        self.weight_sizes.clear()
        self.hover_target = None
        self.smooth = graph is not None and graph.n <= 8
        if graph:
            self.radius = self.base_radius + (4 if self.smooth else 0)
            self.node_font.configure(size=14 if self.smooth else 12)
            sizes = {}
            height = self.weight_font.metrics("linespace") + 5
            self.edge_width = 1 if len(graph.edges) > 48 else 2
            for (u, v, _), weight in zip(graph.edges, weights):
                edge = u, v
                caption = weight if len(weight) <= 12 else weight[:5] + "…" + weight[-4:]
                self.weight_values[edge] = caption
                if caption not in sizes:
                    sizes[caption] = (self.weight_font.measure(caption) + 12, height)
                self.weight_sizes[edge] = sizes[caption]
                self.edge_items[edge] = self.canvas.create_line(
                    0, 0, 0, 0, fill="" if self.smooth else EDGE, width=self.edge_width,
                    capstyle="butt" if self.edge_width == 1 else "round", tags="edge")
                self.inspectable_items[self.edge_items[edge]] = edge
                if self.smooth:
                    self.edge_faces[edge] = self.canvas.create_image(0, 0, anchor="nw", tags="edge-face")
            for vertex in range(graph.n):
                oval = self.canvas.create_oval(0, 0, 0, 0, fill="" if self.smooth else SURFACE,
                                               outline="" if self.smooth else EDGE, width=2, tags="node")
                if self.smooth:
                    self.node_faces[vertex] = self.canvas.create_image(0, 0, tags="node")
                name = self.canvas.create_text(0, 0, text=str(vertex), font=self.node_font,
                                               fill=INK, tags="node")
                backing = self.canvas.create_rectangle(0, 0, 0, 0, fill=CANVAS, outline="",
                                                        state="hidden", tags="caption")
                caption = self.canvas.create_text(0, 0, font=self.caption_font, fill=ACCENT_DARK,
                                                  anchor="n", state="hidden", tags="caption")
                self.node_items[vertex] = oval, name, caption, backing
        self.set_result()
        self.canvas.xview_moveto(0)
        self.canvas.yview_moveto(0)
        self.redraw()

    def fit_view(self):
        if self.graph is None:
            return
        if not self.fit_compact:
            self.fit_compact = True
            self.geometry = None
            self.redraw()
            self.update_idletasks()
        for viewport, span, visible in (
            (self.canvas.xview_moveto, self.extent[0], self.canvas.winfo_width()),
            (self.canvas.yview_moveto, self.extent[1], self.canvas.winfo_height()),
        ):
            viewport(max(0, span - visible + 2) / (2 * span))

    def _draw_grid(self, width, height):
        if self.graph.n > 8:
            return
        photo = self.grid_image
        if photo is None or width > photo.width() or height > photo.height():
            # Cache a single tile-backed image. Graph edges and hit targets
            # remain real Canvas items, independently of the background.
            width, height = ((max(256, size) + 255) // 256 * 256 for size in (width, height))
            period = max(16, round(16 * float(self.tk.call("tk", "scaling"))))
            base = bytes.fromhex(CANVAS[1:])
            dots = bytes.fromhex("E5ECF6")
            line = base * width
            dotted = ((base * 10 + dots * 2 + base * (period - 12))
                      * ((width + period - 1) // period))[:width * 3]
            rows = [dotted if y % period in (10, 11) else line for y in range(height)]
            data = f"P6\n{width} {height}\n255\n".encode() + b"".join(rows)
            self.grid_image = tk.PhotoImage(master=self.canvas, data=data, format="PPM")
        if self.grid_item is None:
            self.grid_item = self.canvas.create_image(0, 0, anchor="nw", image=self.grid_image)
            self.canvas.tag_lower(self.grid_item)
        elif self.grid_image is not photo:
            self.canvas.itemconfigure(self.grid_item, image=self.grid_image)

    def redraw(self):
        width, height = self.winfo_width(), self.winfo_height()
        if min(width, height) < 30 or self.geometry == (width, height):
            return
        self.geometry = width, height
        cv = self.canvas
        if self.graph is None:
            cv.delete("empty")
            cv.create_text(width / 2, height / 2, text="Open a graph or choose an example.",
                           fill=MUTED, font=self.caption_font, tags="empty")
            return
        self.inspect(None)
        previous, previous_extent = self.points, self.extent
        view_w, view_h = width-2, height-2
        self.points, self.extent = layout_graph(self.groups, view_w, view_h, self.radius,
                                                caption_height=self.caption_height, compact=self.fit_compact)
        scroll_y = self.extent[1] > view_h
        scroll_x = self.extent[0] > view_w
        if scroll_y or scroll_x:
            # Shrink the layout area by the scrollbar gutters before placing
            # any items. A second axis may need scrolling after the first bar.
            for _ in range(2):
                area_w = view_w-(self.vertical.winfo_reqwidth() if scroll_y else 0)
                area_h = view_h-(self.horizontal.winfo_reqheight() if scroll_x else 0)
                self.points, self.extent = layout_graph(self.groups, area_w, area_h, self.radius,
                                                        caption_height=self.caption_height, compact=self.fit_compact)
                needed_y, needed_x = self.extent[1] > area_h, self.extent[0] > area_w
                if (needed_y, needed_x) == (scroll_y, scroll_x):
                    break
                scroll_y, scroll_x = needed_y, needed_x
        for scrollbar, needed in ((self.vertical, scroll_y), (self.horizontal, scroll_x)):
            if needed != bool(scrollbar.winfo_manager()):
                (scrollbar.grid if needed else scrollbar.grid_remove)()
        if self.extent != previous_extent or not previous:
            cv.configure(scrollregion=(0, 0, *self.extent))
        self._draw_grid(*self.extent)
        if self._translate_dense_scene(previous):
            return
        self._draw_dense_edges()
        self.stroke_photos.clear()
        for edge, item in self.edge_items.items():
            cv.coords(item, *self.points[edge[0]], *self.points[edge[1]])
            if self.smooth:
                self._style_edge(edge)
        for vertex, (oval, name, caption, _) in self.node_items.items():
            x, y = self.points[vertex]
            r = self.radius
            cv.coords(oval, x-r, y-r, x+r, y+r)
            cv.coords(name, x, y)
            cv.coords(caption, x, y+r+3)
            if self.smooth:
                self._style_node(vertex)
            else:
                self._position_caption(vertex)
        self._place_labels()

    def _draw_dense_edges(self):
        if not 120 < len(self.edge_items) <= 5000:
            return
        backdrop = dense_backdrop(self.points, self.edge_items, CANVAS, EDGE)
        if backdrop is None:
            if self.edge_layer is None:
                return
            self.canvas.delete(self.edge_layer)
            self.edge_layer = self.edge_layer_photo = None
        else:
            x, y, data = backdrop
            self.edge_layer_photo = tk.PhotoImage(master=self.canvas, format="PPM", data=data)
            if self.edge_layer is None:
                self.edge_layer = self.canvas.create_image(x, y, anchor="nw", image=self.edge_layer_photo)
                self.canvas.tag_lower(self.edge_layer, "edge")
            else:
                self.canvas.coords(self.edge_layer, x, y)
                self.canvas.itemconfigure(self.edge_layer, image=self.edge_layer_photo)
        for edge, item in self.edge_items.items():
            visible = self.edge_layer is None or edge in self.lit_edges or self.hover_target == ("edge", edge)
            self.canvas.itemconfigure(item, state="normal" if visible else "hidden")

    def _translate_dense_scene(self, previous):
        """Pan a retained dense scene when its node geometry only translated."""
        if len(self.edge_items) <= 120 or not previous:
            return False
        replace_labels = len(self.weight_items) != min(48, len(self.selected))
        first = next(iter(previous))
        x, y = previous[first]
        dx, dy = self.points[first][0]-x, self.points[first][1]-y
        if any(not (math.isclose(self.points[v][0]-a, dx, abs_tol=1e-6)
                    and math.isclose(self.points[v][1]-b, dy, abs_tol=1e-6))
               for v, (a, b) in previous.items()):
            return False
        for background, _ in self.weight_items.values():
            left, top, right, bottom = self.canvas.bbox(background)
            if (left+dx < 3 or top+dy < 3 or right+dx > self.extent[0]-3
                    or bottom+dy > self.extent[1]-3):
                replace_labels = True
                break
        if dx or dy:
            self.canvas.move("all", dx, dy)
        if replace_labels:
            self._place_labels()
        return True

    def _caption(self, vertex):
        parts = [self.roles.get(vertex, "")]
        if vertex in self.badges:
            parts.append(f"#{self.badges[vertex]}")
        return " · ".join(part for part in parts if part)

    def _place_labels(self):
        if not self.points:
            return
        cv = self.canvas
        obstacles = []
        for vertex, (x, y) in self.points.items():
            radius = self.radius + 4
            obstacles.append((x-radius, y-radius, x+radius, y+radius))
            label = self._caption(vertex)
            if label:
                half = self.caption_font.measure(label) / 2 + 4
                obstacles.append((x-half, y+radius, x+half,
                                  y+radius+self.caption_height+3))
        edge_count = len(self.edge_items)
        if edge_count <= 120:
            edges = self.edge_items
        else:
            edges = sorted(self.selected)
        labels = place_weights(self.points, edges, self.weight_sizes, self.extent, obstacles, self.selected,
                               limit=48 if edge_count > 48 else edge_count, on_edge=self.smooth)
        for edge in self.weight_items.keys() - labels.keys():
            for item in self.weight_items.pop(edge):
                self.inspectable_items.pop(item)
                cv.delete(item)
        for edge, (x, y) in labels.items():
            w, h = self.weight_sizes[edge]
            if edge not in self.weight_items:
                background = cv.create_rectangle(0, 0, 0, 0, fill=SURFACE, outline="", tags="weight-box")
                text = cv.create_text(0, 0, text=self.weight_values[edge], fill=INK,
                                      font=self.weight_font, tags="weight")
                self.weight_items[edge] = background, text
                self.inspectable_items[background] = self.inspectable_items[text] = edge
            background, text = self.weight_items[edge]
            cv.coords(background, x-w/2, y-h/2, x+w/2, y+h/2)
            cv.coords(text, x, y)
            cv.itemconfigure(background, fill=ACCENT_LIGHT if edge in self.lit_edges else SURFACE)
            cv.itemconfigure(text, fill=ACCENT_DARK if edge in self.lit_edges else INK)
        cv.tag_raise("node")
        cv.tag_raise("caption")

    def set_result(self, selected=(), roles=None, badges=None):
        self.inspect(None)
        if not (selected or roles or badges or self.selected or self.roles or self.badges
                or self.lit_edges or self.lit_nodes):
            return
        previous_edges = self.lit_edges.copy()
        previous_nodes = self.lit_nodes | self.roles.keys()
        previous_captions = self.badges.keys() | self.roles.keys()
        self.lit_edges.clear()
        self.lit_nodes.clear()
        self.selected = set(selected)
        self.roles = roles or {}
        self.badges = badges or {}
        for edge in previous_edges:
            if edge in self.edge_items:
                self._style_edge(edge)
        for vertex in previous_nodes | previous_captions | self.roles.keys():
            if vertex in self.node_items:
                self._style_node(vertex)
        self._place_labels()

    def _style_edge(self, edge):
        lit = edge in self.lit_edges
        hover = self.hover_target == ("edge", edge)
        cv = self.canvas
        item = self.edge_items[edge]
        color = ACCENT_DARK if hover else ACCENT if lit else EDGE
        width = 5.5 if hover else 4.5 if lit else self.edge_width
        cv.itemconfigure(item, fill="" if self.smooth else color, width=width,
                         state="hidden" if self.edge_layer is not None and not (hover or lit) else "normal")
        if self.smooth and self.points:
            key = edge, color, width
            tile = self.stroke_photos.get(key)
            if tile is None:
                x, y, w, h, pixels = stroke_tile(self.points[edge[0]], self.points[edge[1]], width, color)
                tile = self.stroke_photos[key] = (x, y, tk.PhotoImage(master=cv, data=png(w, h, pixels), format="PNG"))
            x, y, photo = tile
            face = self.edge_faces[edge]
            cv.coords(face, x, y)
            cv.itemconfigure(face, image=photo)
            if hover or lit:
                cv.tag_raise(face, "edge-face")
        if edge in self.weight_items:
            box, label = self.weight_items[edge]
            cv.itemconfigure(box, fill=ACCENT_LIGHT if lit or hover else SURFACE)
            cv.itemconfigure(label, fill=ACCENT_DARK if lit or hover else INK)
        if hover or lit:
            # Keep edges below every weight marker and vertex.
            cv.tag_raise(item, "edge")

    def _style_node(self, vertex):
        oval, _, caption, backing = self.node_items[vertex]
        lit = vertex in self.lit_nodes
        role = vertex in self.roles
        hover = self.hover_target == ("vertex", vertex)
        fill = ACCENT_LIGHT if lit or role else SURFACE
        outline = ACCENT_DARK if hover else ACCENT if lit or role else EDGE
        width = 3 if hover or lit or role else 2
        if self.smooth and self.points:
            key = self.radius, width, fill, outline
            if key not in self.node_photos:
                size, pixels = circle_tile(*key)
                self.node_photos[key] = tk.PhotoImage(master=self.canvas, data=png(size, size, pixels), format="PNG")
            face = self.node_faces[vertex]
            self.canvas.coords(face, *map(round, self.points[vertex]))
            self.canvas.itemconfigure(face, image=self.node_photos[key])
        self.canvas.itemconfigure(oval, fill="" if self.smooth else fill,
                                  outline="" if self.smooth else outline, width=width)
        label = self._caption(vertex) if lit or role else ""
        self.canvas.itemconfigure(caption, text=label, state="normal" if label else "hidden")
        self.canvas.itemconfigure(backing, state="normal" if label else "hidden")
        self._position_caption(vertex)

    def _position_caption(self, vertex):
        _, _, caption, backing = self.node_items[vertex]
        box = self.canvas.bbox(caption)
        if box is not None:
            self.canvas.coords(backing, *box)

    def highlight(self, edges=(), vertices=()):
        for edge in edges:
            if edge not in self.lit_edges:
                self.lit_edges.add(edge)
                self._style_edge(edge)
        for vertex in vertices:
            if vertex not in self.lit_nodes:
                self.lit_nodes.add(vertex)
                self._style_node(vertex)

    def inspect(self, target):
        if target == self.hover_target:
            return
        previous = self.hover_target
        self.hover_target = target
        for change in (previous, target):
            if change is None:
                continue
            kind, value = change
            if kind == "vertex" and value in self.node_items:
                self._style_node(value)
            elif kind == "edge" and value in self.edge_items:
                self._style_edge(value)
        self.on_inspect(target)

    def _pointer(self, event):
        cv = self.canvas
        self.inspect(self.hit_target(cv.canvasx(event.x), cv.canvasy(event.y)))

    def hit_target(self, x, y):
        nearest = min(((math.hypot(x-a, y-b), v) for v, (a, b) in self.points.items()), default=None)
        if nearest is not None and nearest[0] <= self.radius:
            return "vertex", nearest[1]
        cv = self.canvas
        # The weight is intentionally offset from its line. It remains a
        # usable hit target even when several edges meet nearby.
        for item in reversed(cv.find_overlapping(x-1, y-1, x+1, y+1)):
            if item in self.inspectable_items and "edge" not in cv.gettags(item):
                return "edge", self.inspectable_items[item]
        # Geometry, rather than stacking order, resolves close/crossing edges.
        nearest = (7, None)
        if self.smooth or self.edge_layer is not None:
            candidates = self.edge_items
        else:
            candidates = sorted({self.inspectable_items[item] for item in cv.find_overlapping(x-7, y-7, x+7, y+7)
                                 if item in self.inspectable_items})
        for edge in candidates:
            x1, y1 = self.points[edge[0]]
            x2, y2 = self.points[edge[1]]
            if not (min(x1, x2)-7 <= x <= max(x1, x2)+7
                    and min(y1, y2)-7 <= y <= max(y1, y2)+7):
                continue
            dx, dy = x2-x1, y2-y1
            t = max(0, min(1, ((x-x1)*dx+(y-y1)*dy)/(dx*dx+dy*dy)))
            distance = math.hypot(x-(x1+t*dx), y-(y1+t*dy))
            if distance < nearest[0]:
                nearest = distance, edge
        return ("edge", nearest[1]) if nearest[1] is not None else None
