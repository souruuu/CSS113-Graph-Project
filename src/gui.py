"""Desktop graph explorer. Run with python -m src.gui [graph_file]."""

import argparse
import ctypes
import math
import struct
import zlib
from functools import lru_cache
import sys
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk
from tkinter.font import Font

from src.dijkstra import dijkstra
from src.display import format_result
from src.graph import load_graph
from src.kruskal import kruskal
from src.prim import prim
from src.traversal import bfs, dfs


BG, PAPER, BORDER = "#EEF4FB", "#FFFFFF", "#CBD5E1"
SURFACE, ICE, MINT = "#F8FAFC", "#DCEBFA", "#E0F5F0"
INK, MUTED, OUTLINE = "#0F172A", "#64748B", "#334155"
ACCENT, BLUE, START, END = "#0284C7", "#0EA5E9", "#10B981", "#F43F5E"
SKY_GLOW = ("#BAE6FD", "#38BDF8", "#0284C7", PAPER)
PATH_GLOW = ("#A7F3D0", "#34D399", "#059669", PAPER)
FRAME_MS, FRAMES_PER_EDGE = 8, 15
GLOW_WIDTHS = (16, 9, 3.5, 1.5)
PULSE_FRAMES = 7
UI, MONO = "Segoe UI", "Consolas"
FIXTURES = Path(__file__).resolve().parents[1] / "test_data"
ALGORITHMS = {"DFS": dfs, "BFS": bfs, "Dijkstra": dijkstra, "Prim": prim, "Kruskal": kruskal}
INSPECT_HINT = "Point to a vertex to inspect its neighbors."


def node_positions(count, width, height):
    """Allocate vertices to rings in proportion to each ring's circumference."""
    cx, cy = width / 2, height / 2
    if count == 1:
        return [(cx, cy)]
    radius = max(1, min(cx, cy) - 48)
    rings = 1
    while count > 6 * rings * (rings + 1):
        rings += 1
    points = []
    for ring in range(1, rings + 1):
        through_ring = round(count * ring * (ring + 1) / (rings * (rings + 1)))
        size = through_ring - len(points)
        for slot in range(size):
            angle = math.tau * (slot + (0.5 if ring % 2 == 0 else 0)) / size - math.pi / 2
            points.append((cx + radius * ring / rings * math.cos(angle),
                           cy + radius * ring / rings * math.sin(angle)))
    return points


def rgba_png(width, height, rows):
    """Encode unfiltered RGBA scanlines for Tk's built-in PNG decoder."""
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data)))
    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    pixels = zlib.compress(b"".join(b"\0" + row for row in rows), 2)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", pixels) + chunk(b"IEND", b"")


@lru_cache(maxsize=10)
def orb_png(color, kind):
    size = 28 if kind == "comet" else 96
    rgb = bytes.fromhex(color[1:])
    rows = []
    for y in range(size):
        row = bytearray()
        for x in range(size):
            dx, dy = x+.5-size/2, y+.5-size/2
            r = math.hypot(dx, dy)
            if kind == "comet":
                alpha = math.exp(-(r/7)**2)
                light = math.exp(-(r/3.5)**2)
            elif kind == "halo":
                alpha = .7 * math.exp(-((r-31)/5)**2)
                light = .25
            else:
                coverage = max(0, min(1, 26.5-r))
                alpha = .38 * math.exp(-(max(0, r-26)/8)**2)
                alpha += (.97-alpha)*coverage
                light = coverage*(.23 + .45*math.exp(-((dx+9)**2+(dy+12)**2)/140)
                                  + .22*math.exp(-((r-24)/1.3)**2))
            rim = 0
            if kind == "orb" and color == "#E8F0F8":
                rim = 34 * math.exp(-((r-25)/1.2)**2)
            row.extend(round(max(0, c+(255-c)*light-rim)) for c in rgb)
            row.append(round(255*alpha))
        rows.append(row)
    return rgba_png(size, size, rows)


@lru_cache(maxsize=24)
def blue_pill_png(width, height, pressed):
    radius = height/2-3
    rows = []
    for y in range(height):
        t = y / height
        color = bytes(round((a+(b-a)*t)*(.82 if pressed else 1))
                      for a, b in zip((14,165,233), (37,99,235)))
        row = bytearray()
        for x in range(width):
            dx = max(height/2-x-.5, x+.5-width+height/2, 0)
            distance = math.hypot(dx, y+.5-height/2) - radius
            face = max(0, min(1, .5-distance))
            glow = .47*math.exp(-(max(0, distance)/2)**2)
            alpha = face + (1-face)*glow
            row.extend(round((c*face + g*(1-face)*glow)/alpha) if alpha else 0
                       for c, g in zip(color, (186,230,253)))
            row.append(round(255*alpha))
        rows.append(row)
    return rgba_png(width, height, rows)


def card_png(width, height):
    # Only the corners vary in both axes. Stretch identical center pixels/rows.
    pad, radius = 10, 24
    def pixel(x, y):
        def distance(py):
            dx = max(pad+radius-x, x-(width-pad-radius), 0)
            dy = max(pad+radius-py, py-(height-pad-radius), 0)
            return math.hypot(dx, dy)-radius
        d = distance(y)
        shadow = .20 * math.exp(-(max(0, distance(y-3))/5)**2)
        rim = math.exp(-((d+0.6)/.9)**2) * (1-y/height)
        face = (.91+.09*rim) * max(0, min(1, .5-d))
        alpha = face + (1-face)*shadow
        if alpha < .002:
            return bytes(4)
        return bytes([round((255*face+c*shadow*(1-face))/alpha) for c in (86,119,143)]
                     + [round(255*alpha)])
    edge = min(38, width//2)
    rows = []
    for y in range(height):
        if 38 < y < height-38:
            rows.append(rows[38])
            continue
        left = b"".join(pixel(x+.5, y+.5) for x in range(edge))
        rows.append(left + pixel(width/2, y+.5)*(width-2*edge) +
                    b"".join(left[i:i+4] for i in range(len(left)-4, -1, -4)))
    return rgba_png(width, height, rows)


def ambient_image(master):
    """Sample a low-contrast light field once; resize the image only on layout."""
    w, h = 192, 144
    colors = ((203, 229, 250), (234, 244, 253), (213, 244, 238))
    pixels = bytearray()
    for row in range(h):
        y = row / (h-1)
        for col in range(w):
            x = col / (w-1)
            t = 1.4*x + 0.6*y
            a, b = colors[:2] if t < 1 else colors[1:]
            blend = min(t, 1) if t < 1 else t-1
            cloud = 0.7*math.exp(-14*((x-.25)**2 + (y-.23)**2)) + 0.3*math.exp(-22*((x-.86)**2 + (y-.7)**2))
            for low, high in zip(a, b):
                base = low + (high-low)*blend
                pixels.append(round(base + (255-base)*cloud))
            pixels.append(255)
    rows = (pixels[i:i+w*4] for i in range(0, len(pixels), w*4))
    return tk.PhotoImage(master=master, data=rgba_png(w, h, rows))


def rounded_rect(canvas, box, radius, **options):
    left, top, right, bottom = box
    points = []
    for x, y, start in ((right-radius, top+radius, -90), (right-radius, bottom-radius, 0),
                        (left+radius, bottom-radius, 90), (left+radius, top+radius, 180)):
        for angle in range(start, start+91, 15):
            a = math.radians(angle)
            points.extend((x+radius*math.cos(a), y+radius*math.sin(a)))
    return canvas.create_polygon(points, **options)


def label(parent, text="", *, font=(UI, 10), color=INK, **options):
    return tk.Label(parent, text=text, font=font, fg=color, bg=PAPER,
                    anchor="w", padx=0, pady=0, **options)


def capsule(canvas, box, fill, outline="", tags=()):
    left, top, right, bottom = box
    radius = min(bottom - top, right - left) / 2
    return rounded_rect(canvas, box, radius, fill=fill, outline=outline, tags=tags)



class Pill(tk.Canvas):
    """A focusable canvas button used for commands, samples and segments."""
    def __init__(self, parent, title, command, *, primary=False, width=88, height=32):
        super().__init__(parent, width=width, height=height, bg=parent["bg"],
                         bd=0, relief="flat", highlightthickness=0, takefocus=True)
        self.title, self.command = title, command
        self.font = Font(self, family=UI, size=10)
        self.configure(width=max(width, self.font.measure(title) + 36),
                       height=max(height, self.font.metrics("linespace") + 8))
        self.primary = primary
        self.enabled = True
        self.hover = False
        self.slider = None
        self.hover_job = None
        self.tint = 0.0
        self.bind("<Destroy>", lambda event: self.stop_hover())
        self.bind("<Configure>", self.paint)
        self.bind("<FocusIn>", self.paint)
        self.bind("<FocusOut>", self.paint)
        self.bind("<Enter>", lambda event: self.set_hover(True))
        self.bind("<Leave>", lambda event: self.set_hover(False))
        self.pressed = False
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<ButtonRelease-1>", self._release)
        self.bind("<space>", self._click)
        self.set_enabled(True)

    def _press(self, event):
        if self.enabled:
            self.focus_set()
            self.pressed = True
            self.paint()
        return "break"

    def _release(self, event):
        armed = self.pressed
        self.pressed = False
        self.paint()
        if armed and 0 <= event.x < self.winfo_width() and 0 <= event.y < self.winfo_height():
            self.invoke()
        return "break"

    def _click(self, event):
        if self.enabled:
            self.focus_set()
            self.invoke()
        return "break"

    def invoke(self):
        if self.enabled:
            self.command()

    def set_enabled(self, enabled):
        self.enabled = enabled
        self.configure(cursor="hand2" if enabled else "", takefocus=enabled)
        self.paint()

    def set_hover(self, inside):
        self.hover = inside
        self.stop_hover()
        start = time.perf_counter()
        initial = self.tint

        def fade():
            fraction = min(1, (time.perf_counter() - start) / .09)
            self.tint = initial + (int(inside) - initial) * fraction
            self.paint()
            self.hover_job = self.after(FRAME_MS, fade) if fraction < 1 else None

        fade()

    def stop_hover(self):
        if self.hover_job is not None:
            self.after_cancel(self.hover_job)
            self.hover_job = None

    def paint(self, event=None):
        self.delete("all")
        w = max(self.winfo_width(), 2)
        h = max(self.winfo_height(), 2)
        if w < 8 or h < 8:
            return
        active = self.primary and self.slider is None
        fill = ACCENT if active else SURFACE
        hover_color = "#0989CF" if active else "#DDECFA"
        if self.tint and self.enabled:
            channels = []
            for pos in (1, 3, 5):
                a = int(fill[pos:pos+2], 16)
                b = int(hover_color[pos:pos+2], 16)
                channels.append(round(a + (b-a)*self.tint))
            fill = "#%02x%02x%02x" % tuple(channels)
        if not self.enabled:
            fill = SURFACE
        focused = self.focus_get() is self
        inset = 2
        capsule(self, (1, 3, w-1, h), "#BAE6FD" if active else "#E2E8F0", BORDER)
        if active and self.enabled:
            capsule(self, (0, 0, w, h), "#D9F3FF")
            capsule(self, (1, 1, w-1, h-1), "#A5DFFA")
            inset = 3
        shift = 1 if self.pressed else 0
        if self.pressed:
            fill = "#075985" if self.primary else "#CBE5F8"
        rim = INK if focused else (BLUE if self.hover and self.enabled else BORDER)
        capsule(self, (inset, inset+shift, w-inset, h-inset), fill, rim)
        if (active and self.enabled) or self.slider is not None:
            key = (w, h, self.pressed)
            if getattr(self, "_gradient_key", None) != key:
                self.gradient = tk.PhotoImage(master=self, data=blue_pill_png(*key))
                self._gradient_key = key
            dx, dy = self.slider or (0, 0)
            self.create_image(dx, dy+shift, anchor="nw", image=self.gradient)
            active = abs(dx) < w/2 and abs(dy) < h/2
        text = (PAPER if active else INK) if self.enabled else MUTED
        self.font.configure(weight="bold" if self.primary else "normal")
        self.create_text(w/2, h/2+shift, text=self.title, fill=text, font=self.font)


class GraphWindow:
    def __init__(self, root, path=None):
        self.root = root
        self.graph = None
        self.result = {}
        self.arguments = {}
        self.weights = []
        self.route = []
        self.frame = 0
        self.slide_job = None
        self.slide_position = None
        self.animation_job = None
        self.fine_timer = False
        self.popup = None
        self.hover_target = None
        self.distances = {}
        self.node_items = {}
        self.badges = {}
        self.copy_timer = None
        self.resize_job = None
        self.algorithm = tk.StringVar(root, "Dijkstra")
        self.start = tk.StringVar(root, "0")
        self.end = tk.StringVar(root, "0")
        self.source = tk.StringVar(root, "No file loaded")
        self.summary = tk.StringVar(root)
        self.hint = tk.StringVar(root)
        self.status = tk.StringVar(root)
        self.error = tk.StringVar(root)
        root.title("Graph Algorithm Visualizer")
        try:
            root.attributes("-alpha", 1.0)
        except tk.TclError:
            pass
        root.configure(bg=BG)
        root.minsize(860, 580)
        root.geometry("1060x740")
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TSeparator", background=BORDER)
        style.configure("Vertical.TScrollbar", background=BORDER, troughcolor=SURFACE,
                        bordercolor=PAPER, arrowcolor=MUTED, width=12)
        page = self.backdrop = tk.Canvas(root, bg=BG, highlightthickness=0)
        page.pack(fill="both", expand=True)
        self.ambient = ambient_image(page)
        self.background_id = page.create_image(0, 0, anchor="nw")
        self.panels = []
        self.cards = []
        self.layout_job = None
        self.orbs = {name: tk.PhotoImage(master=root, data=orb_png(color, kind))
                     for name, color, kind in (("Start", START, "orb"), ("End", END, "orb"),
                                               ("Visited", BLUE, "orb"), ("Unvisited", "#E8F0F8", "orb"),
                                               ("halo", BLUE, "halo"), ("comet", BLUE, "comet"),
                                               ("path_comet", START, "comet"))}
        self.banner = tk.Label(page, textvariable=self.error, bg="#FEF2F2", fg="#991B1B",
                               highlightbackground="#FCA5A5", highlightthickness=1,
                               font=(UI, 10), anchor="w", justify="left", wraplength=700,
                               padx=12, pady=6)
        self.banner_id = page.create_window(0, 0, anchor="nw", window=self.banner, state="hidden")
        self._sidebar(page)
        self._workspace(page)
        page.bind("<Configure>", self._queue_layout)
        self._selection_changed()
        root.bind("<Return>", self._return_key)
        root.bind("<Escape>", lambda event: self.finish_animation())
        page.bind("<Destroy>", self._destroy)
        if path is None and (FIXTURES / "sample.txt").is_file():
            path = FIXTURES / "sample.txt"
        if path is not None:
            self.load_file(path)
            if self.graph is not None:
                self.run()

    def _queue_layout(self, event):
        if self.layout_job is not None:
            self.root.after_cancel(self.layout_job)
        self.layout_job = self.root.after_idle(self._layout)

    def _panel(self):
        inner = tk.Frame(self.backdrop, bg=PAPER, bd=0)
        self.cards.append((self.backdrop.create_image(0, 0, anchor="nw"), None))
        self.panels.append(self.backdrop.create_window(0, 0, anchor="nw", window=inner))
        return inner

    def _layout(self, event=None):
        if self.layout_job is not None:
            self.root.after_cancel(self.layout_job)
            self.layout_job = None
        page = self.backdrop
        w, h = page.winfo_width(), page.winfo_height()
        if min(w, h) < 100:
            return
        zoom = (math.ceil(w/self.ambient.width()), math.ceil(h/self.ambient.height()))
        if zoom != getattr(self, "_zoom", None):
            self._zoom = zoom
            self.wallpaper = self.ambient.zoom(*zoom)
            page.itemconfigure(self.background_id, image=self.wallpaper)
        margin, gap = 16, 14
        top = margin
        if self.error.get():
            page.itemconfigure(self.banner_id, width=w-2*margin)
            page.coords(self.banner_id, margin, margin)
            top += self.banner.winfo_reqheight() + 8
        left = margin + max(295, self.sidebar_width) + gap
        split = top + round((h-margin-top-gap)*0.66)
        boxes = [(margin, top, left-gap, h-margin), (left, top, w-margin, split),
                 (left, split+gap, w-margin, h-margin)]
        for i, (window, (x, y, r, b)) in enumerate(zip(self.panels, boxes)):
            item, image = self.cards[i]
            width, height = max(2, r-x+20), max(2, b-y+20)
            if image is None or (image.width(), image.height()) != (width, height):
                image = tk.PhotoImage(master=page, data=card_png(width, height))
                self.cards[i] = item, image
                page.itemconfigure(item, image=image)
            page.coords(item, x-10, y-10)
            page.coords(window, x+12, y+12)
            page.itemconfigure(window, width=max(1,r-x-24), height=max(1,b-y-24))
        page.tag_lower(self.background_id)

    def _sidebar(self, page):
        side = self._panel()
        viewport = tk.Canvas(side, bg=PAPER, width=1, highlightthickness=0)
        viewport.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(side, command=viewport.yview)
        viewport.configure(yscrollcommand=scroll.set, yscrollincrement=16)
        body = tk.Frame(viewport, bg=PAPER, padx=5, pady=4)
        content = viewport.create_window(0, 0, anchor="nw", window=body)

        def fit_controls(event):
            width, height = viewport.winfo_width(), body.winfo_reqheight()
            viewport.itemconfigure(content, width=width)
            viewport.configure(scrollregion=(0, 0, width, height))
            if height > viewport.winfo_height():
                scroll.pack(side="right", fill="y")
            else:
                scroll.pack_forget()
                viewport.yview_moveto(0)

        viewport.bind("<Configure>", fit_controls)
        body.bind("<Configure>", fit_controls)
        body.columnconfigure(0, weight=1)
        label(body, "1. Graph Source", font=(UI, 10, "bold")).grid(sticky="w", pady=(9, 3))
        source_row = tk.Frame(body, bg=PAPER)
        source_row.grid(sticky="ew")
        source_row.columnconfigure(0, weight=1)
        self.filename = tk.Canvas(source_row, bg=PAPER, width=70, height=32, highlightthickness=0)
        self.filename.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self.filename.bind("<Configure>", self._filename)
        self._button(source_row, "Browse...", self.browse, "Open a graph text file.", width=62).grid(row=0, column=1)
        examples = tk.Frame(body, bg=PAPER)
        examples.grid(sticky="ew", pady=4)
        examples.columnconfigure((0, 1, 2), weight=1)
        fixtures = ("sample", "disconnected", "negative", "tie", "zero_weight", "single_vertex")
        for i, stem in enumerate(fixtures):
            path = FIXTURES / (stem + ".txt")
            if path.is_file():
                title = "Single" if stem == "single_vertex" else stem.replace("_", " ").capitalize()
                chip = self._button(examples, title, lambda p=path: self.load_file(p),
                                    f"Open {path.name}", width=36, height=27)
                chip.font.configure(size=9)
                chip.configure(width=chip.font.measure(title)+16)
                chip.grid(row=i//3, column=i%3, sticky="ew")
        self.sidebar_width = examples.winfo_reqwidth() + 54
        self.badge = label(body, textvariable=self.summary, font=(MONO, 9), color=OUTLINE)
        self.badge.configure(bg=MINT, fg="#047857", padx=6, pady=2)
        self.badge.grid(sticky="w")
        ttk.Separator(body).grid(sticky="ew", pady=12)
        section = label(body, "2. Algorithm & Parameters", font=(UI, 11, "bold"), justify="left")
        section.grid(sticky="ew", pady=(0, 4))
        section.bind("<Configure>", lambda event: section.configure(wraplength=event.width))
        segments = tk.Frame(body, bg=PAPER)
        segments.grid(sticky="ew")
        segments.columnconfigure((0, 1, 2), weight=1, uniform="algorithm")
        self.radios = {}
        for i, name in enumerate(ALGORITHMS):
            button = self._button(segments, name, lambda n=name: self.select(n),
                                  f"Select {name}.", width=42)
            button.grid(row=i//3, column=i%3, sticky="ew", padx=1, pady=1)
            self.radios[name] = button
        fields = tk.Frame(body, bg=PAPER)
        fields.grid(sticky="ew", pady=(10, 0))
        fields.columnconfigure((0, 1), weight=1, uniform="vertex")
        self.start_entry = self._input(fields, 0, "Start", self.start)
        self.end_entry = self._input(fields, 1, "End", self.end)
        label(body, textvariable=self.hint, font=(UI, 9), color=MUTED,
              wraplength=265, justify="left").grid(sticky="w", pady=(4, 0))
        label(body, "3. Run / Reset", font=(UI, 11, "bold")).grid(sticky="w", pady=(12, 0))
        self.run_button = self._button(body, "Run Algorithm", self.run,
                                       "Run the selected algorithm (Enter).", primary=True, height=40)
        self.run_button.grid(sticky="ew", pady=(4, 5))
        self.reset_button = self._button(body, "Reset Highlight", self.reset_highlight,
                                         "Clear the graph highlights and keep the output.")
        self.reset_button.grid(sticky="ew")

        def scroll_controls(event):
            if event.widget == viewport or str(event.widget).startswith(str(body)):
                viewport.yview_scroll(-1 if event.delta > 0 else 1, "units")
        self.root.bind("<MouseWheel>", scroll_controls, add=True)

    def _button(self, parent, title, command, hint, **options):
        button = Pill(parent, title, command, **options)
        self._hint_bindings(button, hint)
        return button

    def _hint_bindings(self, widget, hint):
        widget.bind("<Enter>", lambda event: self._show_popup(hint, event), add=True)
        widget.bind("<Leave>", lambda event: self._hide_popup(), add=True)

    def _input(self, fields, col, title, variable):
        label(fields, title).grid(row=0, column=col, sticky="w")
        shell = tk.Canvas(fields, bg=PAPER, width=60, height=34, highlightthickness=0)
        shell.grid(row=1, column=col, sticky="ew", padx=(0, 5))
        entry = tk.Entry(shell, textvariable=variable, relief="flat", bd=0, bg=SURFACE,
                         disabledbackground=SURFACE, disabledforeground=MUTED,
                         font=(MONO, 10), cursor="hand2", highlightthickness=0)
        entry.place(relx=0.12, rely=0.5, relwidth=0.76, anchor="w")
        def paint(event=None):
            shell.delete("all")
            rim = ACCENT if self.root.focus_get() is entry else BORDER
            capsule(shell, (1, 1, max(3, shell.winfo_width()-1), 33), SURFACE, rim)
        for event in ("<Configure>", "<FocusIn>", "<FocusOut>"):
            (shell if event == "<Configure>" else entry).bind(event, paint)
        self._hint_bindings(entry, f"Enter the {title.lower()} ID.")
        return entry

    def _workspace(self, page):
        view = self._panel()
        header = tk.Frame(view, bg=PAPER)
        header.pack(fill="x", padx=14, pady=9)
        label(header, "Graph", font=(UI, 13, "bold")).pack(side="left")
        legend = tk.Frame(header, bg=PAPER)
        legend.pack(side="right")
        for caption, color in (("Start", START), ("End", END), ("Active", BLUE)):
            label(legend, "●", color=color).pack(side="left", padx=(8, 3))
            label(legend, caption, font=(UI, 9), color=MUTED).pack(side="left")
        self.canvas = tk.Canvas(view, bg=PAPER, highlightthickness=0, width=320, height=160)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._resize)
        self.canvas.bind("<Leave>", lambda event: self._clear_hover())
        for event in ("<Motion>", "<Button-1>"):
            self.canvas.bind(event, self._inspect)
        footer = tk.Canvas(view, bg=PAPER, height=30, highlightthickness=0)
        footer.pack(fill="x")
        details = footer.create_text(12, 15, anchor="w", fill=MUTED, font=(MONO, 9))
        footer.bind("<Configure>", lambda e: footer.coords(details, e.width/2, 15))
        footer.itemconfigure(details, anchor="center")
        self.status.trace_add("write", lambda *_: footer.itemconfigure(details, text=self.status.get()))
        panel = self._panel()
        top = tk.Frame(panel, bg=PAPER)
        top.pack(fill="x", padx=14, pady=7)
        label(top, "Output", font=(UI, 13, "bold")).pack(side="left")
        self.copy_button = self._button(top, "Copy Output", self.copy_output, "Copy the formatted result.", width=108)
        self.copy_button.pack(side="right")
        self.output = tk.Text(panel, bg=PAPER, fg=INK, font=(MONO, 10), height=6, width=1,
                              bd=0, highlightthickness=0, wrap="word", padx=14, pady=8, relief="flat", state="disabled")
        self.output.pack(fill="both", expand=True)

    def browse(self):
        path = filedialog.askopenfilename(parent=self.root, title="Open graph",
                                          filetypes=[("Graph files", "*.txt"), ("All files", "*")])
        if path:
            self.load_file(path)

    def select(self, name):
        old = self.radios[self.algorithm.get()]
        start = self.slide_position or (old.winfo_x(), old.winfo_y())
        self.algorithm.set(name)
        self._selection_changed()
        target = self.radios[name]
        if old is target or not target.winfo_ismapped():
            return
        began = time.perf_counter()

        def slide():
            t = min(1, (time.perf_counter() - began) / .18)
            ease = 1 - (1-t)**3
            x = start[0] + (target.winfo_x()-start[0])*ease
            y = start[1] + (target.winfo_y()-start[1])*ease
            self.slide_position = (x, y) if t < 1 else None
            for button in self.radios.values():
                button.slider = (x-button.winfo_x(), y-button.winfo_y()) if t < 1 else None
                button.paint()
            self.slide_job = self.root.after(FRAME_MS, slide) if t < 1 else None

        slide()

    def _show_error(self, message):
        if message == self.error.get():
            return
        self.error.set(message)
        self.backdrop.itemconfigure(self.banner_id, state="normal" if message else "hidden")
        self._layout()

    def _filename(self, event=None):
        c = self.filename
        w = max(30, c.winfo_width())
        name = self.source.get()
        font = Font(c, family=MONO, size=9)
        available = max(1, w-14)
        lines = max(1, math.ceil(font.measure(name)/available))
        height = max(32, (lines+1)*font.metrics("linespace")+8) if lines > 1 and w > 30 else 32
        if int(c["height"]) != height:
            c.configure(height=height)
        c.delete("all")
        capsule(c, (1, 2, w-1, height-2), SURFACE, BORDER)
        c.create_text(w/2, height/2, text=name, width=available, justify="center", font=(MONO, 9), fill=INK)

    def load_file(self, path):
        try:
            graph = load_graph(path)
            weights = [str(w) for _, _, w in graph.edges]
        except (OSError, ValueError) as exc:
            self._show_error(str(exc))
            return
        self.graph, self.weights = graph, weights
        self.source.set(Path(path).name)
        self._filename()
        vertices = "vertex" if graph.n == 1 else "vertices"
        edges = "edge" if len(weights) == 1 else "edges"
        self.summary.set(f"{graph.n} {vertices} • {len(weights)} {edges}")
        self.start.set("0")
        self.end.set(str(min(4, graph.n - 1)))
        self._selection_changed()

    def _selection_changed(self):
        name = self.algorithm.get()
        has_start = name in ("DFS", "BFS", "Dijkstra")
        self.start_entry.configure(state="normal" if has_start else "disabled")
        self.end_entry.configure(state="normal" if name == "Dijkstra" else "disabled")
        for key, button in self.radios.items():
            button.primary = key == name
            button.paint()
        if name == "Prim":
            hint = "Starts at vertex 0 automatically."
        elif name == "Kruskal":
            hint = "Uses the whole graph. No vertices required."
        elif self.graph is None:
            hint = "Load a graph to choose vertices."
        else:
            hint = f"Vertex IDs range from 0 to {self.graph.n - 1}."
        self.hint.set(hint)
        self.run_button.set_enabled(self.graph is not None)
        self._show_error("")
        self._set_output("")
        self.reset_highlight()

    def _set_output(self, text):
        if self.copy_timer is not None:
            self.root.after_cancel(self.copy_timer)
            self.copy_timer = None
        self.copy_button.title = "Copy Output"
        self.copy_button.set_enabled(bool(text))
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled")

    def _return_key(self, event):
        self.run_button.invoke()
        return "break"

    def _vertex(self, field, title):
        try:
            vertex = int(field.get())
        except ValueError:
            raise ValueError(f"{title} must be an integer.") from None
        if not 0 <= vertex < self.graph.n:
            raise ValueError(f"{title} must be between 0 and {self.graph.n - 1}.")
        return vertex

    def run(self):
        if self.graph is None:
            return
        name = self.algorithm.get()
        args = {}
        try:
            if name in ("DFS", "BFS"):
                args["start"] = self._vertex(self.start, "Start vertex")
            elif name == "Dijkstra":
                args["source"] = self._vertex(self.start, "Start vertex")
                args["destination"] = self._vertex(self.end, "End vertex")
            elif name == "Prim":
                args["start"] = 0
            result = ALGORITHMS[name](self.graph, **args)
            text = format_result(name, args, result)
        except ValueError as exc:
            self._set_output("")
            self.reset_highlight()
            self._show_error(str(exc))
            return
        self._stop_jobs()
        self._clear_hover()
        self.frame = 0
        self.distances.clear()
        self.status.set(INSPECT_HINT)
        self.arguments, self.result = args, result
        path = result.get("path", [])
        edges = result.get("tree_edges", result.get("edges", zip(path, path[1:])))
        self.route = [(u, v) for u, v, *_ in edges]
        if name == "Dijkstra":
            self.distances[args["source"]] = 0
            self.distances[args["destination"]] = result["total_weight"]
        self._show_error("")
        self._set_output(text)
        if sys.stdout is not None:  # pythonw may launch without a console.
            print(text)
        self.reset_button.set_enabled(True)
        self.redraw()
        if self.route:
            if sys.platform == "win32":
                try:
                    self.fine_timer = ctypes.windll.winmm.timeBeginPeriod(1) == 0
                except (AttributeError, OSError):
                    pass
            self.wave_start = time.perf_counter()
            self.animation_job = self.root.after(FRAME_MS, self._advance)

    def reset_highlight(self):
        self._stop_jobs()
        self._clear_hover()
        self.route = []
        self.frame = 0
        self.distances.clear()
        self.arguments, self.result = {}, {}
        self.reset_button.set_enabled(False)
        self.status.set(INSPECT_HINT if self.graph else "")
        self.redraw()

    def copy_output(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.output.get("1.0", "end-1c"))
        self.copy_button.title = "Copied ✓"
        self.copy_button.paint()
        if self.copy_timer is not None:
            self.root.after_cancel(self.copy_timer)
        self.copy_timer = self.root.after(1200, self._finish_copy)

    def _finish_copy(self):
        self.copy_timer = None
        self.copy_button.title = "Copy Output"
        self.copy_button.paint()

    def _resize(self, event):
        if self.resize_job is None:
            self.resize_job = self.canvas.after_idle(self._resized)

    def _resized(self):
        self.resize_job = None
        self.redraw()

    def _release_timer(self):
        if self.fine_timer:
            ctypes.windll.winmm.timeEndPeriod(1)
            self.fine_timer = False

    def _stop_jobs(self):
        self._release_timer()
        if self.slide_job is not None:
            self.root.after_cancel(self.slide_job)
            self.slide_job = self.slide_position = None
            for button in self.radios.values():
                button.slider = None
                button.paint()
        for attr in ("animation_job", "resize_job", "copy_timer"):
            job = getattr(self, attr)
            if job is not None:
                self.root.after_cancel(job)
                setattr(self, attr, None)
        if self.copy_button.title != "Copy Output":
            self.copy_button.title = "Copy Output"
            self.copy_button.paint()

    def _destroy(self, event):
        self._release_timer()
        # Children have already gone when Tk delivers the page's Destroy event.
        for job in (self.layout_job, self.slide_job, self.animation_job, self.resize_job, self.copy_timer):
            if job is not None:
                self.root.after_cancel(job)
        self.animation_job = self.resize_job = self.copy_timer = None
        self._hide_popup()

    def _show_popup(self, message, event):
        if self.popup is None:
            tip = tk.Toplevel(self.root, bg="#38BDF8", bd=0, takefocus=False)
            tip.withdraw()
            try:
                tip.overrideredirect(True)
            except tk.TclError:
                pass
            self.tip_text = label(tip, justify="left", wraplength=355)
            self.tip_text.configure(padx=12, pady=8)
            self.tip_text.pack(padx=1, pady=1)
            self.popup = tip
        self.tip_text.configure(text=message)
        x = event.widget.winfo_rootx() + event.x + 16
        y = event.widget.winfo_rooty() + event.y + 20
        tip = self.popup
        x = min(x, self.root.winfo_screenwidth() - self.tip_text.winfo_reqwidth() - 4)
        y = min(y, self.root.winfo_screenheight() - self.tip_text.winfo_reqheight() - 4)
        tip.geometry(f"+{max(0, int(x))}+{max(0, int(y))}")
        if self.root.state() != "withdrawn":
            tip.deiconify()
            tip.lift()

    def _hide_popup(self):
        if self.popup is not None:
            self.popup.destroy()
            self.popup = None

    def _clear_hover(self):
        self.hover_target = None
        self.canvas.delete("hover")
        self._hide_popup()

    def _inspect(self, event):
        tags = [tag for item in reversed(self.canvas.find_overlapping(
                    event.x-2, event.y-2, event.x+2, event.y+2))
                for tag in self.canvas.gettags(item)]
        target = next((t for t in tags if t.startswith(("vertex-", "edge-"))), None)
        if target is None:
            self._clear_hover()
            return
        if self.hover_target != target:
            self._clear_hover()
        self.hover_target = target
        if target.startswith("vertex-"):
            v = int(target.split("-")[1])
            neighbors = self.graph.adjacency[v]
            ids = ", ".join(str(n) for n, _ in neighbors) or "none"
            state = self._vertex_status(v)
            title = f"Vertex {v} · {state}"
            self.status.set(f"Vertex {v} • Degree {len(neighbors)} • Neighbors {ids}")
            message = f"{title}\nDegree  {len(neighbors)}\nNeighbors  {ids}"
            if "source" in self.arguments:
                try:
                    if v not in self.distances:
                        answer = dijkstra(self.graph, self.arguments["source"], v)
                        self.distances[v] = answer["total_weight"]
                    distance = self.distances[v]
                    message += f"\nShortest Distance  {distance if distance is not None else 'Unreachable'}"
                except ValueError as exc:
                    self._show_error(str(exc))
            self._vertex_halo(v)
        else:
            _, u, v = target.split("-")
            u, v = int(u), int(v)
            weight = self.edge_weights[u, v]
            state = "Active" if (u, v) in self.lit_edges else "Inactive"
            message = f"Edge ({u} — {v}) · Weight: {weight}\n{state}"
            self.status.set(f"Edge {u} — {v} • {state}")
        self._show_popup(message, event)

    def _vertex_halo(self, v):
        self.canvas.delete("hover")
        x, y = self.points[v]
        for neighbor, _ in self.graph.adjacency[v]:
            self.canvas.create_line(x, y, *self.points[neighbor], fill="#38BDF8",
                                    width=3, tags="hover")
        self.canvas.create_image(x, y, image=self.orbs["halo"], tags="hover")
        self.canvas.tag_lower("hover", "weight" if self.graph.edges else "node")

    def _vertex_status(self, v):
        if v == self.arguments.get("source", self.arguments.get("start")):
            return "Start"
        if v == self.arguments.get("destination"):
            return "End"
        return "Visited" if v in self.lit_nodes else "Unvisited"

    def _color_node(self, v):
        state = self._vertex_status(v)
        circle, number = self.node_items[v]
        self.canvas.itemconfigure(circle, image=self.orbs[state])
        if v in self.badges:
            self.canvas.itemconfigure(f"step-{v}", state="normal" if v in self.lit_nodes else "hidden")

    def _light_edge(self, i):
        u, v = self.route[i]
        self.canvas.itemconfigure(f"glow-{i}", state="normal")
        self.lit_edges.add((min(u, v), max(u, v)))
        self.lit_nodes.update((u, v))
        self._color_node(u)
        self._color_node(v)

    def _make_sprites(self):
        canvas = self.canvas
        self.trail = [canvas.create_line(0, 0, 0, 0, width=w, fill=c, capstyle="round", tags="wave")
                      for w, c in zip(GLOW_WIDTHS, self.glow)]
        sprite = "path_comet" if "source" in self.arguments else "comet"
        self.comet = canvas.create_image(0, 0, image=self.orbs[sprite], tags=("wave", "comet"))
        self.pulse = canvas.create_oval(0, 0, 0, 0, outline=self.glow[1], width=2,
                                        state="hidden", tags="pulse")

    def _wave(self):
        index, phase = divmod(self.frame, FRAMES_PER_EDGE)
        if index < len(self.route):
            u, v = self.route[index]
            x, y = self.points[u]
            dest_x, dest_y = self.points[v]
            t = phase / FRAMES_PER_EDGE
            ease = t * t * (3.0 - 2.0 * t)
            hx, hy = x + (dest_x-x)*ease, y + (dest_y-y)*ease
            for line in self.trail:
                self.canvas.coords(line, x, y, hx, hy)
            self.canvas.coords(self.comet, hx, hy)
        else:
            self.canvas.itemconfigure("wave", state="hidden")
        if index and phase < PULSE_FRAMES:
            x, y = self.points[self.route[index-1][1]]
            radius = 27 + 12 * phase / PULSE_FRAMES
            self.canvas.coords(self.pulse, x-radius, y-radius, x+radius, y+radius)
            self.canvas.itemconfigure(self.pulse, state="normal")
        else:
            self.canvas.itemconfigure(self.pulse, state="hidden")

    def _advance(self):
        self.animation_job = None
        previous = self.frame
        self.frame = min(int((time.perf_counter()-self.wave_start)*120),
                         len(self.route)*FRAMES_PER_EDGE + PULSE_FRAMES)
        for index in range(previous // FRAMES_PER_EDGE, self.frame // FRAMES_PER_EDGE):
            self._light_edge(index)
        if self.frame >= len(self.route) * FRAMES_PER_EDGE + PULSE_FRAMES:
            self.finish_animation()
            return
        self._wave()
        # Schedule against the frame clock so Tk drawing time does not add drift.
        now = time.perf_counter()
        deadline = self.wave_start + (self.frame + 1) / 120
        delay = max(1, math.ceil((deadline - now) * 1000))
        self.animation_job = self.root.after(delay, self._advance)

    def finish_animation(self):
        """Settle the edges and isolated forest vertices without rebuilding the scene."""
        self._release_timer()
        if self.animation_job is not None:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None
        for i in range(self.frame // FRAMES_PER_EDGE, len(self.route)):
            self._light_edge(i)
        for component in self.result.get("components", []):
            for vertex in component:
                if vertex not in self.lit_nodes:
                    self.lit_nodes.add(vertex)
                    self._color_node(vertex)
        self.frame = len(self.route) * FRAMES_PER_EDGE + PULSE_FRAMES
        self.canvas.delete("wave", "pulse")

    def redraw(self):
        canvas = self.canvas
        canvas.delete("all")
        width, height = canvas.winfo_width(), canvas.winfo_height()
        if width <= 1 or height <= 1:
            width, height = 640, 360
        if self.graph is None:
            canvas.create_text(width/2, height/2, text="Open a graph or choose an example.",
                               fill=MUTED, font=(UI, 11))
            return
        self.points = node_positions(self.graph.n, width, height)
        self.glow = PATH_GLOW if "source" in self.arguments else SKY_GLOW
        order = self.result.get("visit_order", self.result.get("path", []))
        self.edge_weights = {}
        self.lit_edges = set()
        self.lit_nodes = set(order[:1])
        self.badges = {v: i for i, v in enumerate(order, 1)}
        self.node_items.clear()
        for (u, v, _), weight in zip(self.graph.edges, self.weights):
            self.edge_weights[u, v] = weight
            canvas.create_line(*self.points[u], *self.points[v], fill="#BCCCE0", width=2,
                               tags=("edge", f"edge-{u}-{v}"))
        for i, (u, v) in enumerate(self.route):
            tag = f"edge-{min(u,v)}-{max(u,v)}"
            for layer, (size, color) in enumerate(zip(GLOW_WIDTHS, self.glow)):
                tags = (tag, "glow", f"glow-{i}", f"layer-{layer}")
                if layer == 1:
                    tags += ("highlight",)
                canvas.create_line(*self.points[u], *self.points[v], width=size,
                                   fill=color, capstyle="round", tags=tags, state="hidden")
        moving = self.route and self.frame < len(self.route) * FRAMES_PER_EDGE + PULSE_FRAMES
        if moving:
            self._make_sprites()
        for (u, v), weight in self.edge_weights.items():
            self._weight_label(self.points[u], self.points[v], weight, f"edge-{u}-{v}")
        for v, (x, y) in enumerate(self.points):
            node = f"vertex-{v}"
            circle = canvas.create_image(x, y, image=self.orbs["Unvisited"], tags=("node", node))
            number = canvas.create_text(x, y, text=str(v), fill=INK, font=(MONO, 13, "bold"), tags=(node,))
            self.node_items[v] = circle, number
            if v in self.badges:
                badge = canvas.create_text(x+24, y-23, text=f"#{self.badges[v]}", fill=ACCENT,
                                           font=(MONO, 8, "bold"), tags=("step", f"step-{v}", node))
                l, t, r, b = canvas.bbox(badge)
                backing = capsule(canvas, (l-2, t, r+2, b), PAPER, BORDER, (f"step-{v}", node))
                canvas.tag_lower(backing, badge)
        for i in range(self.frame // FRAMES_PER_EDGE):
            self._light_edge(i)
        if not moving:
            for component in self.result.get("components", []):
                self.lit_nodes.update(component)
        for v in self.node_items:
            self._color_node(v)
        if moving:
            canvas.tag_raise(self.pulse)
            canvas.tag_raise("comet")
            self._wave()
        if self.hover_target and self.hover_target.startswith("vertex-"):
            self._vertex_halo(int(self.hover_target.split("-")[1]))

    def _weight_label(self, start, end, weight, edge_tag):
        x, y = start
        dx, dy = end[0] - x, end[1] - y
        length = math.hypot(dx, dy)
        # Slide along the edge if another midpoint already carries a label.
        caption = weight if len(weight) <= 12 else weight[:5] + "…" + weight[-4:]
        item = self.canvas.create_text(0, 0, text=caption, fill=INK, font=(MONO, 9, "bold"), tags=("weight", edge_tag))
        for fraction in (0.5, 0.38, 0.62, 0.28, 0.72):
            self.canvas.coords(item, x + fraction*dx - 8*dy/length, y + fraction*dy + 8*dx/length)
            left, top, right, bottom = self.canvas.bbox(item)
            hits = self.canvas.find_overlapping(left-4, top-1, right+4, bottom+1)
            if not any("pill" in self.canvas.gettags(hit) for hit in hits):
                break
        left, right = left-4, right+4
        shadow = capsule(self.canvas, (left, top+2, right, bottom+2), "#E2E8F0", tags=(edge_tag,))
        self.canvas.tag_lower(shadow, item)
        middle = (top+bottom)/2
        pill = self.canvas.create_polygon(left+4, top, right-4, top, right, top, right, middle,
                                          right, bottom, right-4, bottom, left+4, bottom, left, bottom,
                                          left, middle, left, top, smooth=True, fill=PAPER, outline=BORDER,
                                          tags=("pill", edge_tag))
        self.canvas.tag_lower(pill, item)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Explore a weighted graph.")
    parser.add_argument("graph_file", nargs="?", type=Path)
    args = parser.parse_args(argv)
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass  # Older Windows versions may not provide shcore.
    root = tk.Tk()
    GraphWindow(root, args.graph_file)
    root.mainloop()


if __name__ == "__main__":
    main()
