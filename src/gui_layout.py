"""Deterministic presentation geometry for the graph canvas."""

import math
from itertools import combinations


def connected_components(adjacency):
    """Group vertices for display without changing the graph or its ordering."""
    seen = set()
    groups = []
    for vertex in range(len(adjacency)):
        if vertex in seen:
            continue
        seen.add(vertex)
        pending = [vertex]
        group = []
        while pending:
            current = pending.pop()
            group.append(current)
            for neighbor, _ in adjacency[current]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    pending.append(neighbor)
        groups.append(tuple(sorted(group)))
    return tuple(groups)


def circular_order(vertices, edges):
    """Improve a small ring by reversing arcs that strictly reduce crossings."""
    if not 4 <= len(vertices) <= 8:
        return vertices
    chords = [(u, v) for u, v, _ in edges]
    pairs = [(u, v, x, y) for (u, v), (x, y) in combinations(chords, 2)
             if len({u, v, x, y}) == 4]

    def crossings(order):
        position = {vertex: index for index, vertex in enumerate(order)}
        count = 0
        for u, v, x, y in pairs:
            left, right = sorted((position[u], position[v]))
            count += (left < position[x] < right) != (left < position[y] < right)
        return count

    ordered = vertices
    score = crossings(ordered)
    # Keep the first vertex at the top. Index order breaks ties between
    # equally good improvements, and a tie with the current ring keeps it.
    for _ in range(4):
        if score == 0:
            break
        best = ordered
        for left, right in combinations(range(1, len(ordered)), 2):
            candidate = ordered[:left] + ordered[left:right + 1][::-1] + ordered[right + 1:]
            candidate_score = crossings(candidate)
            if candidate_score < score:
                best, score = candidate, candidate_score
        if best == ordered:
            break
        ordered = best
    if ordered != vertices and ordered[-1] < ordered[1]:
        ordered = ordered[:1] + ordered[:0:-1]
    return ordered


def _rings(count, spacing):
    if count == 1:
        return [(1, 0)]
    if count <= 12:
        return [(count, spacing / (2 * math.sin(math.pi / count)))]
    rings = [(1, 0)]
    remaining = count - 1
    while remaining:
        radius = len(rings) * spacing
        capacity = int(math.pi / math.asin(spacing / (2 * radius)))
        used = min(remaining, capacity)
        rings.append((used, radius))
        remaining -= used
    return rings


def layout_graph(components, width, height, node_radius, *, caption_height=18, compact=False):
    """Center small graphs and expand the scrollable extent when they need more room."""
    spacing = 2 * node_radius + (14 if compact else 26)
    margin = node_radius + (24 if compact else 31)
    groups = []
    for vertices in components:
        rings = _rings(len(vertices), spacing + (20 if len(components) > 1 else 0))
        if 3 <= len(vertices) <= 12:
            rings[0] = (len(vertices), max(rings[0][1], node_radius * 4))
        side = math.ceil(2 * (rings[-1][1] + margin))
        groups.append((vertices, rings, side))

    def place(vertices, rings, center, min_radius=0):
        offset = 0
        for index, (count, radius) in enumerate(rings):
            if count == len(vertices) and count > 1:
                radius = max(radius, min_radius)
            for slot in range(count):
                angle = math.tau * (slot + (0.5 if index % 2 else 0)) / count
                if count != 2:
                    angle -= math.pi / 2
                points[vertices[offset + slot]] = (center[0] + radius * math.cos(angle),
                                                    center[1] + radius * math.sin(angle))
            offset += count

    points = {}
    if not groups:
        return points, (width, height)
    if len(groups) == 1:
        vertices, rings, side = groups[0]
        if 3 <= len(vertices) <= 8:
            # Preserve actual chord spacing and fit a true circle. The lower
            # half needs more room for role and order captions than the top.
            count = len(vertices)
            # Larger font metrics need extra chord space, even when the
            # node faces themselves fit in a tightly packed ring.
            minimum = max(spacing / (2 * math.sin(math.pi / count)),
                          node_radius * 3 + 4 * max(0, caption_height - 15))
            lower = math.cos(math.pi / count) if count % 2 else 1
            inset = node_radius + 8
            below = node_radius + caption_height + 7
            width = max(width, math.ceil(2 * (minimum + margin)))
            height = max(height, math.ceil(2 * max(minimum + inset, minimum * lower + below)))
            radius = min(width / 2 - margin, height / 2 - inset, (height / 2 - below) / lower, 230)
            place(vertices, [(count, radius)], (width / 2, height / 2))
            return points, (width, height)
        width, height = max(width, side), max(height, side)
        radius = max(0, min(width, height) / 2 - margin)
        place(vertices, rings, (width / 2, height / 2), min(radius, 230))
        return points, (width, height)

    # Place complete components on shelves. Real space between shelves and tiles
    # distinguishes components, including singleton vertices.
    gap = 18
    row_limit = max(width, max(side for _, _, side in groups),
                    int(math.sqrt(sum((side + gap)**2 for _, _, side in groups)) * 1.2))
    rows = []
    row, used, depth = [], 0, 0
    for group in groups:
        side = group[2]
        if row and used + gap + side > row_limit:
            rows.append((row, used, depth))
            row, used, depth = [], 0, 0
        used += side + (gap if row else 0)
        depth = max(depth, side)
        row.append(group)
    rows.append((row, used, depth))
    required_height = sum(depth for _, _, depth in rows) + gap * (len(rows) - 1)
    width = max(width, max(used for _, used, _ in rows))
    height = max(height, required_height)
    y = (height - required_height) / 2
    for row, used, depth in rows:
        x = (width - used) / 2
        for vertices, rings, side in row:
            place(vertices, rings, (x + side / 2, y + depth / 2))
            x += side + gap
        y += depth + gap
    return points, (width, height)


def place_weights(points, edges, sizes, extent, obstacles, selected=(), *, limit=64, on_edge=False):
    """Return readable label centers, prioritizing selected edges in stable order."""
    if not sizes or limit <= 0:
        return {}
    selected = set(selected)
    cells = {}
    width, height = extent

    def cell_keys(box):
        left, top, right, bottom = box
        for x in range(int(left // 48), int(right // 48) + 1):
            for y in range(int(top // 48), int(bottom // 48) + 1):
                yield x, y

    def occupy(box):
        for key in cell_keys(box):
            cells.setdefault(key, []).append(box)

    def overlaps(box, found):
        a, b, c, d = box
        return any(a < right and c > left and b < bottom and d > top
                   for left, top, right, bottom in found)

    for box in obstacles:
        occupy(box)

    labels = {}
    for edge in sorted(edges, key=lambda edge: edge not in selected):
        if len(labels) >= limit:
            break
        x, y = points[edge[0]]
        x2, y2 = points[edge[1]]
        dx, dy = x2 - x, y2 - y
        length = math.hypot(dx, dy)
        # Allow for the Canvas rectangle outline and integer bbox rounding.
        half_w, half_h = (dimension / 2 + 2 for dimension in sizes[edge])
        center = None
        # Give scaled weight boxes room to clear a neighboring role caption.
        wide_offset = half_h + 18
        offsets = (11, -11, 19, -19)
        shifts = (0, *offsets) if on_edge else (*offsets, 0)
        for fraction in (0.5, 0.38, 0.62, 0.27, 0.73, 0.2, 0.8):
            for shift in (*shifts, wide_offset, -wide_offset):
                xx = x + fraction * dx - shift * dy / length
                yy = y + fraction * dy + shift * dx / length
                box = xx-half_w, yy-half_h, xx+half_w, yy+half_h
                if (box[0] >= 3 and box[1] >= 3 and box[2] <= width-3 and box[3] <= height-3
                        and not any(overlaps(box, cells.get(key, ())) for key in cell_keys(box))):
                    center = xx, yy
                    occupy(box)
                    break
            if center is not None:
                labels[edge] = center
                break
    return labels
