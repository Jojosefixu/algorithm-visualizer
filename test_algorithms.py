"""
Tests for algorithms.py.  Run with:  python -m unittest test_algorithms.py
"""

import random
import unittest

import algorithms as alg


def run(generator):
    """Run a generator to the end and return every event it produced."""
    return list(generator)


class SortingTests(unittest.TestCase):
    def test_every_sort_sorts(self):
        rng = random.Random(1)
        for name, sort in alg.SORTS.items():
            for n in (0, 1, 2, 7, 50):
                values = [rng.randint(1, 100) for _ in range(n)]
                expected = sorted(values)
                events = run(sort(values))
                self.assertEqual(values, expected, f"{name} failed on n={n}")
                self.assertEqual(events[-1], ("finish",))

    def test_already_sorted_input(self):
        for name, sort in alg.SORTS.items():
            values = list(range(30))
            run(sort(values))
            self.assertEqual(values, list(range(30)), name)

    def test_bubble_sort_stops_early_on_sorted_input(self):
        events = run(alg.bubble_sort(list(range(20))))
        comparisons = sum(1 for e in events if e[0] == "compare")
        self.assertEqual(comparisons, 19)       # one pass: n - 1 comparisons

    def test_selection_sort_makes_at_most_n_minus_1_swaps(self):
        values = [random.randint(1, 100) for _ in range(40)]
        swaps = sum(1 for e in run(alg.selection_sort(values)) if e[0] == "swap")
        self.assertLessEqual(swaps, 39)


class PathfindingTests(unittest.TestCase):
    def result(self, events):
        for e in events:
            if e[0] in ("result", "no_path"):
                return e
        return None

    def test_open_grid_shortest_path(self):
        grid = alg.Grid(9, 15)
        expected = abs(grid.end[1] - grid.start[1])   # straight line along the middle row
        for search in (alg.bfs, alg.dijkstra):
            self.assertEqual(self.result(run(search(grid))), ("result", expected, expected))

    def test_dijkstra_never_costs_more_than_bfs(self):
        rng = random.Random(7)
        for _ in range(30):
            grid = alg.Grid(15, 25)
            grid.random_maze(rng=rng)
            bfs_result = self.result(run(alg.bfs(grid)))
            dij_result = self.result(run(alg.dijkstra(grid)))
            self.assertEqual(bfs_result[0], dij_result[0])   # both find a path, or neither
            if dij_result[0] == "result":
                self.assertLessEqual(dij_result[2], bfs_result[2])
                dfs_result = self.result(run(alg.dfs(grid)))
                self.assertGreaterEqual(dfs_result[1], bfs_result[1])

    def test_blocked_goal(self):
        grid = alg.Grid(9, 15)
        r, c = grid.end
        grid.walls |= {(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)}
        for search in alg.PATHFINDERS.values():
            self.assertEqual(self.result(run(search(grid))), ("no_path",))


if __name__ == "__main__":
    unittest.main()
