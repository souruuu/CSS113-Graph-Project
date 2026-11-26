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
SIDEBAR, GLASS = "#E6F1FB", "#F9FCFF"
SKY_GLOW = ("#C7E9FB", "#67C7F9", "#29A8F5")
PATH_GLOW = ("#BDF4DF", "#5EE2B3", "#22C58E")
FRAME_MS, FRAMES_PER_EDGE = 8, 15
GLOW_WIDTHS = (15, 8, 3.5)
PULSE_FRAMES = 7
NODE_RADIUS = 23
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


@lru_cache(maxsize=8)
def orb_png(face_hex, halo_hex, kind="node"):
    """Box-filter four premultiplied RGBA samples per output pixel."""
    size = 28 if kind == "comet" else 74
    face = bytes.fromhex(face_hex[1:])
    halo = bytes.fromhex(halo_hex[1:])

    def sample(x, y):
        r = math.hypot(x, y)
        if kind == "comet":
            light = math.exp(-(r/4)**2)
            return [c+(255-c)*light for c in halo], math.exp(-(r/7)**2)
        if kind == "halo":
            return halo, .68*math.exp(-((r-28)/4)**2)
        if r > NODE_RADIUS:
            return halo, .53*math.exp(-((r-NODE_RADIUS)/6)**2)
        crescent = math.exp(-((r-20.5)/1.2)**2) * max(0, -(x+y)/30)
        sheen = min(1, crescent + .32*math.exp(-((x+6)**2+(y+10)**2)/160))
        return [c+(255-c)*sheen for c in face], .98

    rows = []
    for y in range(size):
        row = bytearray()
        for x in range(size):
            sums = [0., 0., 0.]
            opacity = 0.
            for dy in (.25, .75):
                for dx in (.25, .75):
                    rgb, alpha = sample(x+dx-size/2, y+dy-size/2)
                    opacity += alpha
                    for channel in range(3):
                        sums[channel] += rgb[channel]*alpha
            row.extend(round(c/opacity) if opacity else 0 for c in sums)
            row.append(round(255*opacity/4))
        rows.append(row)
    return rgba_png(size, size, rows)


def spring(t):
    return 1.0 if t >= 1 else 1.0 - math.exp(-8.5*t)*math.cos(13.5*t)


@lru_cache(maxsize=24)
def blue_pill_png(width, height, pressed, selector):
    radius = height/2-3
    rows = []
    for y in range(height):
        t = y / height
        color = bytes(round((a+(b-a)*t)*(.82 if pressed else 1))
                      for a, b in zip((29,155,240) if selector else (14,165,233), (2,132,199)))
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


@lru_cache(maxsize=8)
def card_template(radius):
    """Rasterize a refracting rim and three offset shadows around a glass face."""
    pad = 10
    edge = pad+radius+6
    width = height = edge*2+17
    layers = ((6, 5, (229,239,249)), (4, 4, (220,233,246)), (2, 3, (210,226,242)))

    def pixel(x, y):
        dx = max(pad+radius-x, x-(width-pad-radius), 0)
        def distance(py):
            dy = max(pad+radius-py, py-(height-pad-radius), 0)
            return math.hypot(dx, dy)-radius
        d = distance(y)
        rgb = [0., 0., 0.]
        alpha = 0.
        for drop, spread, color in layers:
            a = .46 * math.exp(-(max(0, distance(y-drop))/spread)**2)
            alpha = a+(1-a)*alpha
            rgb = [c*a+v*(1-a) for c,v in zip(color,rgb)]
        coverage = max(0, min(1, .5-d))
        rim = math.exp(-((d+.65)/.9)**2)
        shade = (x/width + y/height)/2
        gloss = .6*max(0, 1-2*y/height)**2
        face = .93*coverage
        for i, (base, blue) in enumerate(zip((249,252,255), (184,220,250))):
            tint = base+(255-base)*gloss
            refracted = tint*(1-rim) + (255+(blue-255)*shade)*rim
            rgb[i] = refracted*face + (1-face)*rgb[i]
        alpha = face+(1-face)*alpha
        if alpha < .002:
            return bytes(4)
        return bytes([round(c/alpha) for c in rgb]+[round(255*alpha)])

    rows = []
    for y in range(height):
        left = b"".join(pixel(x+.5, y+.5) for x in range(edge))
        right = b"".join(pixel(x+.5, y+.5) for x in range(width-edge,width))
        rows.append(left + pixel(width/2, y+.5)*(width-2*edge) + right)
    return rows


@lru_cache(maxsize=8)
def card_png(width, height, radius=24):
    # Preserve the rasterized corners at native resolution on resize.
    template = card_template(radius)
    edge = radius + 16
    side = min(edge, width//2)
    top = min(edge, height//2)
    strips = [row[:4*side] + row[4*edge:4*edge+4]*(width-2*side) + row[-4*side:]
              for row in template]
    rows = []
    for y in range(height):
        if y < top:
            source = y
        elif y >= height-top:
            source = len(strips)-(height-y)
        else:
            source = edge + 16*(y-top)//max(1, height-2*top)
        rows.append(strips[source])
    return rgba_png(width, height, rows)


def ambient_image(master):
    """Sample a low-contrast light field once; resize the image only on layout."""
    w, h = 96, 64
    colors = ((205, 229, 250), (234, 244, 253), (214, 243, 238))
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
    return tk.Label(parent, text=text, font=font, fg=color, bg=parent["bg"],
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
        self.rebound_job = None
        self.depth = 0.0
        self.hover_job = None
        self.tint = 0.0
        self.bind("<Destroy>", lambda event: self.stop_motion())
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
            self.stop_rebound()
            self.depth = 1.5
            self.pressed = True
            self.paint()
        return "break"

    def _release(self, event):
        armed = self.pressed
        self.pressed = False
        self.paint()
        if armed and 0 <= event.x < self.winfo_width() and 0 <= event.y < self.winfo_height():
            self.invoke()
        if armed:
            self.rebound()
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

    def stop_rebound(self):
        if self.rebound_job is not None:
            self.after_cancel(self.rebound_job)
            self.rebound_job = None
        self.depth = 0

    def stop_motion(self):
        self.stop_hover()
        self.stop_rebound()
        self.tint = float(self.hover)

    def rebound(self):
        began = time.perf_counter()
        def tick():
            t = (time.perf_counter()-began)/.22
            self.depth = 1.5*(1-spring(t))
            self.paint()
            self.rebound_job = self.after(FRAME_MS, tick) if t < 1 else None
        tick()

    def paint(self, event=None):
        self.delete("all")
        w = max(self.winfo_width(), 2)
        h = max(self.winfo_height(), 2)
        if w < 8 or h < 8:
            return
        active = self.primary and self.slider is None
        fill = ACCENT if active else PAPER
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
        capsule(self, (1, 3, w-1, h), "#BAE6FD" if active else "#D5E4F1")
        if active and self.enabled:
            capsule(self, (0, 0, w, h), "#D9F3FF")
            capsule(self, (1, 1, w-1, h-1), "#A5DFFA")
            inset = 3
        shift = self.depth
        if self.pressed:
            fill = "#075985" if self.primary else "#CBE5F8"
        rim = ACCENT if focused else (PAPER if self.hover and self.enabled else "")
        capsule(self, (inset+shift, inset+shift, w-inset-shift, h-inset), fill, rim)
        if (active and self.enabled) or self.slider is not None:
            shrink = 3 if self.pressed else 0
            key = (w-shrink, h-shrink, self.pressed, self.title in ALGORITHMS)
            if getattr(self, "_gradient_key", None) != key:
                self.gradient = tk.PhotoImage(master=self, data=blue_pill_png(*key))
                self._gradient_key = key
            dx, dy = self.slider or (0, 0)
            self.create_image(dx+shrink/2, dy+shift, anchor="nw", image=self.gradient)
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
        self.buttons = []
        self.orbs = {name: tk.PhotoImage(master=root, data=orb_png(face, halo, kind))
                     for name, face, halo, kind in (
                         ("Unvisited", "#DCE8F5", "#B9D2E7", "node"),
                         ("Start", "#B9F0D8", "#34D399", "node"),
                         ("End", "#FBC7CE", "#FB7185", "node"),
                         ("Visited", "#C9E4FA", "#38BDF8", "node"),
                         ("halo", PAPER, BLUE, "halo"), ("comet", PAPER, "#67D9FA", "comet"))}
        self.tip_image = tk.PhotoImage(master=root, data=card_png(220, 58, 14))
        self.banner = tk.Label(page, textvariable=self.error, bg="#FEF2F2", fg="#991B1B",
                               highlightbackground="#FCA5A5", highlightthickness=1,
                               font=(UI, 10), anchor="w", justify="left", wraplength=700,
                               padx=12, pady=6)
        self.banner_id = page.create_window(0, 0, anchor="nw", window=self.banner, state="hidden")
        self._sidebar(page)
        self._workspace(page)
        page.bind("<Configure>", self._queue_layout)
        self._selection_changed()
        self.return_binding = root.bind("<Return>", self._return_key, add=True)
        self.escape_binding = root.bind("<Escape>", lambda event: self.finish_animation(), add=True)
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
        inner = tk.Frame(self.backdrop, bg=GLASS, bd=0)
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
        left = max(285, self.sidebar_width) + gap
        page.coords(self.sidebar_id, 0, top-margin)
        page.itemconfigure(self.sidebar_id, width=left-gap, height=h-top+margin)
        page.coords(self.seam, left-gap, 0, left-gap, h)
        split = top + round((h-margin-top-gap)*0.66)
        boxes = [(left, top, w-margin, split),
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
        side = tk.Frame(page, bg=SIDEBAR, padx=10, pady=16)
        self.sidebar_id = page.create_window(0, 0, anchor="nw", window=side)
        self.seam = page.create_line(0, 0, 0, 1, fill=PAPER)
        viewport = tk.Canvas(side, bg=SIDEBAR, width=1, highlightthickness=0)
        viewport.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(side, command=viewport.yview)
        viewport.configure(yscrollcommand=scroll.set, yscrollincrement=16)
        body = tk.Frame(viewport, bg=SIDEBAR, padx=5, pady=4)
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
        self.filename = tk.Canvas(body, bg=SIDEBAR, width=80, height=38, highlightthickness=0)
        self.filename.grid(sticky="ew")
        self.browse_button = self._button(self.filename, "Browse...", self.browse,
                                          "Open a graph text file.", width=58, height=26)
        self.browse_button.configure(bg=PAPER, width=self.browse_button.font.measure("Browse...")+14)
        self.browse_button.place(relx=1, x=-10, rely=.5, anchor="e")
        self.filename.bind("<Configure>", self._filename)
        examples = tk.Frame(body, bg=SIDEBAR)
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
        self.sidebar_width = examples.winfo_reqwidth() + 32
        self.badge = label(body, textvariable=self.summary, font=(MONO, 9), color=OUTLINE)
        self.badge.configure(bg=SIDEBAR, fg="#38766E", padx=2, pady=2)
        self.badge.grid(sticky="w")
        section = label(body, "2. Algorithm & Parameters", font=(UI, 11, "bold"), justify="left")
        section.grid(sticky="ew", pady=(18, 4))
        section.bind("<Configure>", lambda event: section.configure(wraplength=event.width))
        segments = tk.Frame(body, bg=SIDEBAR)
        segments.grid(sticky="ew")
        segments.columnconfigure((0, 1, 2), weight=1, uniform="algorithm")
        self.radios = {}
        for i, name in enumerate(ALGORITHMS):
            button = self._button(segments, name, lambda n=name: self.select(n),
                                  f"Select {name}.", width=42)
            button.grid(row=i//3, column=i%3, sticky="ew", padx=1, pady=1)
            self.radios[name] = button
        fields = tk.Frame(body, bg=SIDEBAR)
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
        self.wheel_binding = self.root.bind("<MouseWheel>", scroll_controls, add=True)

    def _button(self, parent, title, command, hint, **options):
        button = Pill(parent, title, command, **options)
        self.buttons.append(button)
        self._hint_bindings(button, hint)
        return button

    def _hint_bindings(self, widget, hint):
        widget.bind("<Enter>", lambda event: self._show_popup(hint, event), add=True)
        widget.bind("<Leave>", lambda event: self._hide_popup(), add=True)

    def _input(self, fields, col, title, variable):
        label(fields, title).grid(row=0, column=col, sticky="w")
        shell = tk.Canvas(fields, bg=SIDEBAR, width=60, height=34, highlightthickness=0)
        shell.grid(row=1, column=col, sticky="ew", padx=(0, 5))
        entry = tk.Entry(shell, textvariable=variable, relief="flat", bd=0, bg=PAPER,
                         disabledbackground=SURFACE, disabledforeground=MUTED,
                         font=(MONO, 10), cursor="hand2", highlightthickness=0)
        entry.place(relx=0.12, rely=0.5, relwidth=0.76, anchor="w")
        def paint(event=None):
            shell.delete("all")
            rim = ACCENT if self.root.focus_get() is entry else ""
            capsule(shell, (1, 1, max(3, shell.winfo_width()-1), 33), PAPER, rim)
        for event in ("<Configure>", "<FocusIn>", "<FocusOut>"):
            (shell if event == "<Configure>" else entry).bind(event, paint)
        self._hint_bindings(entry, f"Enter the {title.lower()} ID.")
        return entry

    def _workspace(self, page):
        view = self._panel()
        header = tk.Frame(view, bg=GLASS)
        header.pack(fill="x", padx=14, pady=9)
        label(header, "Graph", font=(UI, 13, "bold")).pack(side="left")
        legend = tk.Frame(header, bg=GLASS)
        legend.pack(side="right")
        for caption, color in (("Start", START), ("End", END), ("Active", BLUE)):
            label(legend, "●", color=color).pack(side="left", padx=(8, 3))
            label(legend, caption, font=(UI, 9), color=MUTED).pack(side="left")
        self.canvas = tk.Canvas(view, bg=GLASS, highlightthickness=0, width=320, height=160)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._resize)
        self.canvas.bind("<Leave>", lambda event: self._clear_hover())
        for event in ("<Motion>", "<Button-1>"):
            self.canvas.bind(event, self._inspect)
        footer = tk.Canvas(view, bg=GLASS, height=30, highlightthickness=0)
        footer.pack(fill="x")
        details = footer.create_text(12, 15, anchor="w", fill=MUTED, font=(MONO, 9))
        footer.bind("<Configure>", lambda e: footer.coords(details, e.width/2, 15))
        footer.itemconfigure(details, anchor="center")
        self.status.trace_add("write", lambda *_: footer.itemconfigure(details, text=self.status.get()))
        panel = self._panel()
        top = tk.Frame(panel, bg=GLASS)
        top.pack(fill="x", padx=14, pady=7)
        label(top, "Output", font=(UI, 13, "bold")).pack(side="left")
        self.copy_button = self._button(top, "Copy Output", self.copy_output, "Copy the formatted result.", width=108)
        self.copy_button.pack(side="right")
        self.output = tk.Text(panel, bg=GLASS, fg=INK, font=(MONO, 10), height=6, width=1,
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
            t = min(1, (time.perf_counter() - began) / .22)
            ease = spring(t)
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
        available = max(1, w-self.browse_button.winfo_reqwidth()-58)
        lines = math.ceil(font.measure(name)/available) if w > 40 else 1
        height = max(38, lines*font.metrics("linespace")+10)
        if int(c["height"]) != height:
            c.configure(height=height)
        c.delete("all")
        capsule(c, (1, 3, w-1, height), "#D3E3F0")
        capsule(c, (1, 1, w-1, height-3), PAPER)
        y = height/2
        c.create_polygon(12,y-8,19,y-8,24,y-3,24,y+8,12,y+8, fill=SIDEBAR, outline="#7093AE")
        c.create_line(19,y-8,19,y-3,24,y-3, fill="#7093AE")
        c.create_text(31, y, anchor="w", text=name, width=available, font=font, fill=INK)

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
        has_start = name != "Kruskal"
        self.start_entry.configure(state="normal" if has_start else "disabled")
        self.end_entry.configure(state="normal" if name == "Dijkstra" else "disabled")
        for key, button in self.radios.items():
            button.primary = key == name
            button.paint()
        if name == "Kruskal":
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
            if name in ("DFS", "BFS", "Prim"):
                args["start"] = self._vertex(self.start, "Start vertex")
            elif name == "Dijkstra":
                args["source"] = self._vertex(self.start, "Start vertex")
                args["destination"] = self._vertex(self.end, "End vertex")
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
        self.arguments, self.result = args, result
        self.status.set(self.vertex_details(args["destination"]) if "destination" in args else INSPECT_HINT)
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
        if self.result:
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
        self._clear_hover()
        self.redraw()

    def _release_timer(self):
        if self.fine_timer:
            ctypes.windll.winmm.timeEndPeriod(1)
            self.fine_timer = False

    def _stop_jobs(self):
        self._release_timer()
        for button in self.buttons:
            button.stop_motion()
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
        self.root.unbind("<MouseWheel>", self.wheel_binding)
        self.root.unbind("<Return>", self.return_binding)
        self.root.unbind("<Escape>", self.escape_binding)
        # Children have already gone when Tk delivers the page's Destroy event.
        for job in (self.layout_job, self.slide_job, self.animation_job, self.resize_job, self.copy_timer):
            if job is not None:
                self.root.after_cancel(job)
        self.animation_job = self.resize_job = self.copy_timer = None
        self._hide_popup()

    def _show_popup(self, message, event):
        if self.popup is None:
            tip = tk.Toplevel(self.root, bg=SIDEBAR, bd=0, takefocus=False)
            tip.withdraw()
            try:
                tip.overrideredirect(True)
                if sys.platform == "win32":
                    tip.attributes("-transparentcolor", SIDEBAR)
            except tk.TclError:
                pass
            self.tip_canvas = tk.Canvas(tip, bg=SIDEBAR, bd=0, highlightthickness=0)
            self.tip_canvas.pack()
            self.tip_card = self.tip_canvas.create_image(0, 0, image=self.tip_image, anchor="nw")
            self.tip_text = label(self.tip_canvas, justify="left", wraplength=330)
            self.tip_text.configure(bg=GLASS)
            self.tip_text.place(x=24, y=17)
            self.popup = tip
        if self.tip_text["text"] != message:
            self.tip_text.configure(text=message)
            width = max(150, self.tip_text.winfo_reqwidth()+48)
            height = max(58, self.tip_text.winfo_reqheight()+34)
            if (width, height) != (self.tip_image.width(), self.tip_image.height()):
                self.tip_image = tk.PhotoImage(master=self.root, data=card_png(width, height, 14))
            self.tip_canvas.configure(width=width, height=height)
            self.tip_canvas.itemconfigure(self.tip_card, image=self.tip_image)
        x = event.widget.winfo_rootx() + event.x + 16
        y = event.widget.winfo_rooty() + event.y + 20
        tip = self.popup
        x = min(x, self.root.winfo_screenwidth() - self.tip_image.width())
        y = min(y, self.root.winfo_screenheight() - self.tip_image.height())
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

    def vertex_details(self, vertex):
        neighbors = self.graph.adjacency[vertex]
        ids = ", ".join(str(n) for n, _ in neighbors) or "none"
        return f"Vertex {vertex} • Degree {len(neighbors)} • Neighbors {ids}"

    def _hit_target(self, x, y):
        items = self.canvas.find_overlapping(x - 2, y - 2, x + 2, y + 2)
        tags_by_item = [self.canvas.gettags(item) for item in items]
        nearest = (math.inf, None)
        for tags in tags_by_item:
            if "node" in tags:
                vertex = int(tags[1].removeprefix("vertex-"))
                cx, cy = self.points[vertex]
                nearest = min(nearest, (math.hypot(x - cx, y - cy), vertex))
        distance, vertex = nearest
        if distance <= NODE_RADIUS:
            return f"vertex-{vertex}"
        return next((tag for tags in reversed(tags_by_item) for tag in tags
                     if tag.startswith("edge-")), None)

    def _inspect(self, event):
        target = self._hit_target(event.x, event.y)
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
            step = self.badges.get(v) if v in self.lit_nodes else None
            title = f"Vertex {v} · VISITED #{step}" if step else f"Vertex {v} · {state.upper()}"
            self.status.set(self.vertex_details(v))
            message = f"{title}\nDegree  {len(neighbors)}\nNeighbors  {ids}"
            if "source" in self.arguments:
                try:
                    if v not in self.distances:
                        answer = dijkstra(self.graph, self.arguments["source"], v)
                        self.distances[v] = answer["total_weight"]
                    distance = self.distances[v]
                    message += f"\nShortest Distance: {distance if distance is not None else 'Unreachable'}"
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

    @property
    def duration_frames(self):
        return len(self.route)*FRAMES_PER_EDGE + PULSE_FRAMES if self.route else FRAMES_PER_EDGE

    def _make_sprites(self):
        canvas = self.canvas
        self.trail = [canvas.create_line(0, 0, 0, 0, width=w, fill=c, capstyle="round", tags="wave")
                      for w, c in zip(GLOW_WIDTHS, self.glow)]
        self.comet = canvas.create_image(0, 0, image=self.orbs["comet"], tags=("wave", "comet"))
        self.ripple = canvas.create_oval(0, 0, 0, 0, outline=self.glow[0], width=3, tags="ripple")
        self.pulse = canvas.create_oval(0, 0, 0, 0, outline=self.glow[1], width=2,
                                        state="hidden", tags="pulse")

    def _wave(self):
        progress = min(1, self.frame / FRAMES_PER_EDGE)
        source = self.arguments.get("source", self.arguments.get("start", self.route[0][0] if self.route else 0))
        x, y = self.points[source]
        radius = 22 + 23*(1-(1-progress)**2)
        self.canvas.coords(self.ripple, x-radius, y-radius, x+radius, y+radius)
        pale = bytes.fromhex(self.glow[0][1:])
        tint = "#%02x%02x%02x" % tuple(round(c+(255-c)*progress) for c in pale)
        self.canvas.itemconfigure(self.ripple, outline=tint, state="hidden" if progress == 1 else "normal")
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
        if self.route and index and phase < PULSE_FRAMES:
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
                         self.duration_frames)
        for index in range(previous // FRAMES_PER_EDGE, min(len(self.route), self.frame // FRAMES_PER_EDGE)):
            self._light_edge(index)
        if self.frame >= self.duration_frames:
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
        self.frame = self.duration_frames
        self.canvas.delete("wave", "pulse", "ripple")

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
        moving = self.result and self.frame < self.duration_frames
        if moving:
            self._make_sprites()
        for (u, v), weight in self.edge_weights.items():
            self._weight_label(self.points[u], self.points[v], weight, f"edge-{u}-{v}")
        for v, (x, y) in enumerate(self.points):
            node = f"vertex-{v}"
            circle = canvas.create_image(x, y, image=self.orbs["Unvisited"], tags=("node", node))
            number = canvas.create_text(x, y, text=str(v), fill="#1E293B", font=(MONO, 13, "bold"), tags=(node,))
            self.node_items[v] = circle, number
            role = self._vertex_status(v)
            if role in ("Start", "End"):
                caption = "Start / End" if v == self.arguments.get("source") == self.arguments.get("destination") else role
                canvas.create_text(x, y+31, text=caption, fill=MUTED, font=(UI, 9), tags=(node, "role"))
            if v in self.badges:
                canvas.create_text(x+24, y-23, text=f"#{self.badges[v]}", fill=ACCENT,
                                           font=(MONO, 8, "bold"), tags=("step", f"step-{v}", node))
        for i in range(min(len(self.route), self.frame // FRAMES_PER_EDGE)):
            self._light_edge(i)
        if not moving:
            for component in self.result.get("components", []):
                self.lit_nodes.update(component)
        for v in self.node_items:
            self._color_node(v)
        if moving:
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
        pill = capsule(self.canvas, (left, top, right, bottom), PAPER, tags=("pill", edge_tag))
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
