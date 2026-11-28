"""Geometry and label policy tests that do not require a desktop."""

import math
import unittest
from itertools import combinations

from src.gui_layout import circular_order, layout_graph, place_weights
from src.gui_raster import circle_tile, dense_backdrop, stroke_tile


class GraphGeometryTests(unittest.TestCase):
    def test_small_ring_reduces_crossings_and_keeps_first_vertex_at_top(self):
        vertices = (0, 1, 2, 3, 4)
        edges = ((0, 1, 2), (0, 2, 5), (1, 2, 1), (1, 3, 4), (2, 4, 3), (3, 4, 2))
        ordered = circular_order(vertices, edges)
        self.assertEqual(ordered, (0, 1, 3, 4, 2))
        self.assertEqual(circular_order(vertices, reversed(edges)), ordered)

    def test_ring_retains_order_when_crossings_are_tied_or_graph_is_large(self):
        square = (0, 1, 2, 3)
        complete = [(u, v, 1) for u, v in combinations(square, 2)]
        self.assertEqual(circular_order(square, complete), square)
        large = tuple(range(9))
        self.assertEqual(circular_order(large, [(0, 2, 1), (1, 3, 1)]), large)

    def test_single_vertex_is_centered(self):
        points, extent = layout_graph(((0,),), 500, 300, 20)
        self.assertEqual(extent, (500, 300))
        self.assertEqual(points, {0: (250, 150)})

    def test_small_connected_vertices_share_a_radius(self):
        points, extent = layout_graph((tuple(range(5)),), 500, 300, 20)
        radii = {round(math.dist(point, (250, 150)), 5) for point in points.values()}
        self.assertEqual(extent, (500, 300))
        self.assertEqual(len(radii), 1)
        self.assertGreater(min(math.dist(a, b) for a, b in combinations(points.values(), 2)), 40)

    def test_compact_ring_leaves_space_for_vertex_captions(self):
        points, extent = layout_graph((tuple(range(5)),), 500, 170, 18, caption_height=15)
        self.assertEqual(extent, (500, 170))
        self.assertGreaterEqual(min(math.dist(a, b) for a, b in combinations(points.values(), 2)), 62 - 1e-6)
        self.assertTrue(all(y + 18 + 4 + 15 <= extent[1] for _, y in points.values()))

    def test_components_and_large_graph_keep_distinct_vertices(self):
        groups = (tuple(range(100)), (100, 101), (102,))
        points, extent = layout_graph(groups, 310, 170, 23)
        self.assertEqual(len(points), 103)
        self.assertTrue(all(23 <= x <= extent[0]-23 and 23 <= y <= extent[1]-23
                            for x, y in points.values()))
        self.assertGreaterEqual(min(math.dist(a, b) for a, b in combinations(points.values(), 2)), 46)
        self.assertEqual(layout_graph(groups, 310, 170, 23), (points, extent))

    def test_labels_avoid_obstacles_and_prefer_selected_weights(self):
        points = {0: (40, 80), 1: (200, 80), 2: (40, 84), 3: (200, 84)}
        edges = [(0, 1), (2, 3)]
        blocked = [(95, 56, 142, 105)]
        boxes = place_weights(points, edges, {(0, 1): (24, 16), (2, 3): (24, 16)},
                              (240, 150), blocked, {(2, 3)}, limit=1)
        self.assertEqual(list(boxes), [(2, 3)])
        x, y = boxes[(2, 3)]
        self.assertTrue(x+12 <= 95 or x-12 >= 142 or y+8 <= 56 or y-8 >= 105)

    def test_round_graph_shapes_have_partial_coverage_at_their_edges(self):
        _, _, _, _, line = stroke_tile((10, 6), (25, 18), 4.5, "#2563EB")
        _, circle = circle_tile(22, 3, "#DBEAFE", "#2563EB")
        for pixels in (line, circle):
            opacity = set(pixels[3::4])
            self.assertTrue({0, 255} <= opacity)
            self.assertTrue(any(0 < alpha < 255 for alpha in opacity))

    def test_dense_backdrop_covers_each_segment_and_respects_budget(self):
        points = {0: (10, 10), 1: (14, 10), 2: (14, 14)}
        edges = [(0, 1), (1, 2)]
        x, y, data = dense_backdrop(points, edges, "#FFFFFF", "#000000")
        header, dimensions, maximum, pixels = data.split(b"\n", 3)
        width, _ = map(int, dimensions.split())
        self.assertEqual((header, maximum), (b"P6", b"255"))
        for u, v in [(12, 10), (14, 12)]:
            index = ((v-y)*width + u-x)*3
            self.assertEqual(pixels[index:index+3], b"\x00\x00\x00")
        self.assertIsNone(dense_backdrop(points, edges, "#FFFFFF", "#000000", pixel_budget=1))


if __name__ == "__main__":
    unittest.main()
