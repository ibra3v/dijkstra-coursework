import random
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from dijkstra import build_graph, dijkstra


ROOT = Path(__file__).resolve().parent


def bellman_ford(vertex_count, edges, source):
    distances = [None] * (vertex_count + 1)
    distances[source] = 0
    for _ in range(vertex_count - 1):
        for start, end, weight in edges:
            if distances[start] is None:
                continue
            candidate = distances[start] + weight
            if distances[end] is None or candidate < distances[end]:
                distances[end] = candidate
    return distances


class DijkstraTests(unittest.TestCase):
    def test_improvement_and_unreachable_vertex(self):
        graph = build_graph(5, [(1, 2, 8), (1, 3, 2), (3, 2, 1), (2, 4, 4)])
        result = dijkstra(graph, 1)
        self.assertEqual(result.distance[1:], [0, 3, 2, 7, None])
        self.assertEqual(result.path_to(4), [1, 3, 2, 4])
        self.assertIsNone(result.path_to(5))
        self.assertEqual(result.settled, [1, 3, 2, 4])

    def test_single_vertex(self):
        result = dijkstra(build_graph(1, []), 1)
        self.assertEqual(result.distance[1], 0)
        self.assertEqual(result.path_to(1), [1])

    def test_zero_cycle_parallel_arcs_and_tie(self):
        edges = [(1, 2, 6), (1, 2, 0), (1, 3, 0), (2, 1, 0), (2, 4, 1), (3, 4, 1)]
        result = dijkstra(build_graph(4, edges), 1)
        self.assertEqual(result.distance[1:], [0, 0, 0, 1])
        self.assertEqual(result.path_to(4), [1, 2, 4])

    def test_directed_arcs(self):
        graph = build_graph(2, [(1, 2, 3)])
        self.assertIsNone(dijkstra(graph, 2).path_to(1))

    def test_invalid_vertices_and_weight(self):
        with self.assertRaisesRegex(ValueError, "отрицательный вес"):
            build_graph(2, [(1, 2, -1)])
        with self.assertRaisesRegex(ValueError, "диапазоне"):
            build_graph(2, [(1, 3, 0)])
        graph = build_graph(2, [])
        with self.assertRaisesRegex(ValueError, "начальная вершина"):
            dijkstra(graph, 0)
        with self.assertRaisesRegex(ValueError, "целевая вершина"):
            dijkstra(graph, 1).path_to(3)

    def test_matches_bellman_ford_and_route_costs(self):
        generator = random.Random(4416)
        for case in range(100):
            count = generator.randint(1, 12)
            edges = [(a, b, generator.randint(0, 25))
                     for a in range(1, count + 1) for b in range(1, count + 1)
                     if generator.random() < 0.26]
            source = generator.randint(1, count)
            weights = {(a, b): weight for a, b, weight in edges}
            with self.subTest(case=case):
                result = dijkstra(build_graph(count, edges), source)
                self.assertEqual(result.distance, bellman_ford(count, edges, source))
                for target, distance in enumerate(result.distance[1:], 1):
                    path = result.path_to(target)
                    if distance is None:
                        self.assertIsNone(path)
                    else:
                        self.assertEqual((path[0], path[-1]), (source, target))
                        self.assertEqual(len(path), len(set(path)))
                        self.assertEqual(sum(weights[a, b] for a, b in zip(path, path[1:])), distance)


class ConsoleTests(unittest.TestCase):
    def run_program(self, *args):
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(ROOT / "main.py"), *args],
            cwd=ROOT, capture_output=True, encoding="utf-8", check=False,
        )

    def test_demo(self):
        result = self.run_program("--steps")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("1 (0) -> 3 (2) -> 2 (3) -> 4 (5) -> 5 (8) -> 6 (8)", result.stdout)
        self.assertIn("1 -> 3 -> 2 -> 4 -> 5 -> 6", result.stdout)
        self.assertIn("нет пути", result.stdout)

    def test_target_filter(self):
        result = self.run_program("examples/demo.txt", "1", "--target", "5")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip().splitlines()[-1].split(),
                         "5 8 1 -> 3 -> 2 -> 4 -> 5".split())
        self.assertEqual(len(result.stdout.strip().splitlines()), 3)

    def test_bad_input(self):
        result = self.run_program("examples/invalid.txt", "1")
        self.assertEqual(result.returncode, 2)
        self.assertIn("отрицательный вес", result.stderr)
        self.assertEqual(result.stdout, "")
        with TemporaryDirectory() as directory:
            graph = Path(directory) / "bad.txt"
            graph.write_text("2 2\n1 2 3\n", encoding="utf-8")
            result = self.run_program(str(graph), "1")
            self.assertEqual(result.returncode, 2)
            self.assertIn("число строк с дугами", result.stderr)


if __name__ == "__main__":
    unittest.main()
