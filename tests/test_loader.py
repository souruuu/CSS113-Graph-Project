import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.graph import Graph, build_graph, load_graph


FIXTURES = Path(__file__).resolve().parents[1] / "test_data"


class GraphLoaderTests(unittest.TestCase):
    def setUp(self):
        self.directory = Path(self.enterContext(TemporaryDirectory()))

    def write_graph(self, content):
        path = self.directory / "graph.txt"
        path.write_text(content, encoding="utf-8")
        return path

    def test_valid_fixtures_match_graph_builder(self):
        cases = (
            ("sample.txt", 5, [
                (0, 1, 2), (0, 2, 5), (1, 2, 1), (1, 3, 4), (2, 4, 3), (3, 4, 2),
            ]),
            ("disconnected.txt", 6, [(0, 1, 2), (1, 2, 1), (3, 4, 3)]),
            ("negative.txt", 4, [(0, 1, -4), (1, 2, 2), (2, 3, -1), (0, 3, 7)]),
            ("zero_weight.txt", 3, [(0, 1, 0), (1, 2, 0), (0, 2, 2)]),
            ("single_vertex.txt", 1, []),
            ("tie.txt", 4, [(0, 1, 1), (0, 2, 1), (1, 3, 1), (2, 3, 1)]),
        )
        for filename, n, edges in cases:
            with self.subTest(filename=filename):
                graph = load_graph(FIXTURES / filename)
                expected = build_graph(n, edges)
                self.assertIsInstance(graph, Graph)
                self.assertEqual(graph.n, n)
                self.assertCountEqual(graph.edges, edges)
                self.assertEqual(graph.adjacency, expected.adjacency)

    def test_invalid_fixtures_report_the_cause(self):
        cases = (
            ("invalid_duplicate.txt", "Duplicate undirected edge"),
            ("invalid_self_loop.txt", "Self-loop"),
            ("invalid_vertex.txt", "Vertex ID out of range"),
            ("invalid_edge_count.txt", "expected 2 records, found 1"),
        )
        for filename, cause in cases:
            with self.subTest(filename=filename):
                with self.assertRaisesRegex(ValueError, cause) as error:
                    load_graph(FIXTURES / filename)
                self.assertIn(filename, str(error.exception))

    def test_whitespace_paths_and_canonical_orientation(self):
        path = self.write_graph("\n  \t\n 5\t2 \n\n2   0 -3\n \t\n4\t2\t0\n\n")
        for input_path in (path, str(path)):
            with self.subTest(path_type=type(input_path)):
                graph = load_graph(input_path)
                self.assertEqual(graph.n, 5)
                self.assertCountEqual(graph.edges, [(0, 2, -3), (2, 4, 0)])
                self.assertEqual(graph.adjacency, [
                    [(2, -3)], [], [(0, -3), (4, 0)], [], [(2, 0)],
                ])

    def test_multiple_vertices_without_edges(self):
        graph = load_graph(self.write_graph("3 0\n\n"))
        self.assertEqual(graph.n, 3)
        self.assertEqual(graph.adjacency, [[], [], []])
        self.assertEqual(graph.edges, [])

    def test_missing_header(self):
        for content in ("", "\n  \t\n"):
            with self.subTest(content=content):
                with self.assertRaisesRegex(ValueError, "missing graph header"):
                    load_graph(self.write_graph(content))

    def test_invalid_headers_report_physical_line(self):
        headers = ("3", "3 2 1", "three two", "3 1.0", "0 0", "-1 0", "3 -1", "3 4")
        for header in headers:
            with self.subTest(header=header):
                with self.assertRaisesRegex(ValueError, "header at line 3"):
                    load_graph(self.write_graph(f"\n\t\n{header}\n"))

    def test_malformed_edges_report_physical_line(self):
        for record in ("1 2", "1 2 3 4", "1 2 3.5", "# comment", "1 2 3 # note"):
            with self.subTest(record=record):
                with self.assertRaisesRegex(ValueError, "edge record at line 5"):
                    load_graph(self.write_graph(f"\n3 2\n0 1 2\n\t\n{record}\n"))

    def test_rejects_extra_nonblank_records(self):
        for record in ("1 2 4", "# comment"):
            with self.subTest(record=record):
                with self.assertRaisesRegex(ValueError, "extra record at line 4"):
                    load_graph(self.write_graph(f"3 1\n0 1 2\n\n{record}\n"))

    def test_rejects_nonblank_edge_when_header_declares_zero(self):
        with self.assertRaisesRegex(ValueError, "expected 0 records"):
            load_graph(self.write_graph("3 0\n0 1 5\n"))

    def test_missing_file_and_directory_path_preserve_io_cause(self):
        for path in (self.directory / "missing.txt", self.directory):
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, "cannot read graph file") as error:
                    load_graph(path)
                self.assertIn(str(path), str(error.exception))
                self.assertIsInstance(error.exception.__cause__, OSError)

    def test_invalid_utf8_preserves_decode_cause(self):
        path = self.directory / "encoded.txt"
        path.write_bytes(b"2 1\n0 1 \xff\n")
        with self.assertRaisesRegex(ValueError, "invalid UTF-8") as error:
            load_graph(path)
        self.assertIn(path.name, str(error.exception))
        self.assertIsInstance(error.exception.__cause__, UnicodeDecodeError)


if __name__ == "__main__":
    unittest.main()
