"""Small transparent graph tiles and the cached dense-edge backdrop."""

import math
import struct
import zlib


def _chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data)))


def png(width, height, pixels):
    """Encode tightly packed, straight-alpha RGBA for Tk's PNG decoder."""
    stride = width * 4
    rows = b"".join(b"\0" + pixels[start:start + stride]
                    for start in range(0, len(pixels), stride))
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
            + _chunk(b"IDAT", zlib.compress(rows, 1)) + _chunk(b"IEND", b""))


def _coverage(distance, radius):
    return max(0, min(255, round(255 * (radius + 0.5 - distance))))


def stroke_tile(start, end, width, color):
    """Rasterize a round-ended stroke with fractional pixel coverage."""
    x1, y1 = start
    x2, y2 = end
    radius = width / 2
    reach = math.ceil(radius + 1)
    left = math.floor(min(x1, x2)) - reach
    top = math.floor(min(y1, y2)) - reach
    w = math.ceil(max(x1, x2)) + reach - left
    h = math.ceil(max(y1, y2)) + reach - top
    pixels = bytearray(w * h * 4)
    rgb = bytes.fromhex(color[1:])
    dx, dy = x2 - x1, y2 - y1
    length_squared = dx*dx + dy*dy
    transpose = abs(dy) > abs(dx)
    major_start, minor_start, major_delta, minor_delta = (
        (y1, x1, dy, dx) if transpose else (x1, y1, dx, dy))
    major_origin, minor_origin, major_size, minor_size = (
        (top, left, h, w) if transpose else (left, top, w, h))
    cross_reach = math.ceil((radius + 0.5) * math.sqrt(2))
    for major in range(major_size):
        offset = major + major_origin + 0.5 - major_start
        estimate = (max(0, min(1, offset / major_delta)) if major_delta else 0)
        middle = math.floor(minor_start + estimate * minor_delta - minor_origin)
        for minor in range(max(0, middle - cross_reach), min(minor_size, middle + cross_reach + 1)):
            other = minor + minor_origin + 0.5 - minor_start
            projection = (offset * major_delta + other * minor_delta) / length_squared if length_squared else 0
            fraction = max(0, min(1, projection))
            distance = math.hypot(offset - fraction*major_delta, other - fraction*minor_delta)
            alpha = _coverage(distance, radius)
            if alpha:
                x, y = (minor, major) if transpose else (major, minor)
                i = (y*w+x)*4
                pixels[i:i + 4] = rgb + bytes((alpha,))
    return left, top, w, h, pixels


def circle_tile(radius, width, fill, outline):
    """Cover the outer edge and interpolate color at the inner stroke edge."""
    size = 2 * radius + 4
    center = size / 2
    inside = bytes.fromhex(fill[1:])
    border = bytes.fromhex(outline[1:])
    pixels = bytearray(size * size * 4)
    for y in range(size):
        for x in range(size):
            distance = math.hypot(x + 0.5 - center, y + 0.5 - center)
            alpha = _coverage(distance, radius)
            if alpha:
                interior = _coverage(distance, radius - width)
                color = bytes((a*interior + b*(255-interior) + 127)//255 for a, b in zip(inside, border))
                i = (y*size+x)*4
                pixels[i:i + 4] = color + bytes((alpha,))
    return size, pixels


def dense_backdrop(points, edges, background, stroke, *, pixel_budget=1_600_000):
    """Batch native one-pixel inactive edges into a reusable opaque Tk image."""
    xs, ys = zip(*points.values())
    left, top = math.floor(min(xs)) - 2, math.floor(min(ys)) - 2
    width, height = math.ceil(max(xs)) - left + 3, math.ceil(max(ys)) - top + 3
    count = width * height
    if count > pixel_budget:
        return None
    ink = bytes.fromhex(stroke[1:])
    pixels = bytearray(bytes.fromhex(background[1:]) * count)
    mapped = {key: (round(x-left), round(y-top)) for key, (x, y) in points.items()}
    for u, v in edges:
        x, y = mapped[u]
        x2, y2 = mapped[v]
        dx, dy = abs(x2-x), -abs(y2-y)
        sx, sy = (1 if x < x2 else -1), (1 if y < y2 else -1)
        error = dx + dy
        while True:
            index = (y * width + x) * 3
            pixels[index:index + 3] = ink
            if (x, y) == (x2, y2):
                break
            doubled = 2 * error
            if doubled >= dy:
                error += dy
                x += sx
            if doubled <= dx:
                error += dx
                y += sy
    return left, top, f"P6\n{width} {height}\n255\n".encode() + pixels
