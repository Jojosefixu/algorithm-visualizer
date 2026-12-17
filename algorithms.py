"""
algorithms.py - the logic behind the Algorithm Visualizer.

There is no drawing code in this file. Every algorithm is written as a
*generator*: a function that uses `yield` to pause after each small step
(a comparison, a swap, visiting a cell) and report what it just did.
The visualizer (visualizer.py) pulls one event at a time with next() and
draws it. Because the logic and the drawing are separate, any algorithm can
be played, paused, sped up, or stepped through without changing its code.

Sorting events:
    ("compare", i, j)   looked at positions i and j
    ("swap", i, j)      swapped positions i and j (already done in the list)
    ("write", k)        wrote a new value into position k (merge sort)
    ("done", k)         position k now holds its final value
    ("finish",)         the whole list is sorted

Pathfinding events:
    ("frontier", cell)  cell was discovered and is waiting to be explored
    ("visit", cell)     cell is being explored now
    ("path", cell)      cell is part of the final path
    ("result", length, cost)   the path was found
    ("no_path",)        the goal cannot be reached
A cell is a (row, column) tuple.
"""

import heapq
import random


# --------------------------------------------------------------------------
# Sorting algorithms. Each one sorts the list `a` in place.
# --------------------------------------------------------------------------

def bubble_sort(a):
    n = len(a)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            yield ("compare", j, j + 1)
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
                yield ("swap", j, j + 1)
        yield ("done", n - 1 - i)      # largest remaining value reached the end
        if not swapped:                 # no swaps means already sorted
            break
    yield ("finish",)


def insertion_sort(a):
    for i in range(1, len(a)):
        j = i
        while j > 0:
            yield ("compare", j - 1, j)
            if a[j - 1] > a[j]:
                a[j - 1], a[j] = a[j], a[j - 1]
                yield ("swap", j - 1, j)
                j -= 1
            else:
                break
    yield ("finish",)


def selection_sort(a):
    n = len(a)
    for i in range(n - 1):
        smallest = i
        for j in range(i + 1, n):
            yield ("compare", smallest, j)
            if a[j] < a[smallest]:
                smallest = j
        if smallest != i:
            a[i], a[smallest] = a[smallest], a[i]
            yield ("swap", i, smallest)
        yield ("done", i)
    yield ("finish",)


def merge_sort(a):
    def sort(lo, hi):                   # sorts a[lo..hi], inclusive
        if lo >= hi:
            return
        mid = (lo + hi) // 2
        yield from sort(lo, mid)
        yield from sort(mid + 1, hi)
        left, right = a[lo:mid + 1], a[mid + 1:hi + 1]
        i = j = 0
        k = lo
        while i < len(left) and j < len(right):
            yield ("compare", min(lo + i, hi), min(mid + 1 + j, hi))
            if left[i] <= right[j]:     # <= keeps equal values in order (stable)
                a[k] = left[i]
                i += 1
            else:
                a[k] = right[j]
                j += 1
            yield ("write", k)
            k += 1
        for value in left[i:] + right[j:]:
            a[k] = value
            yield ("write", k)
            k += 1

    yield from sort(0, len(a) - 1)
    yield ("finish",)


def quick_sort(a):
    def sort(lo, hi):
        if lo > hi:
            return
        if lo == hi:
            yield ("done", lo)
            return
        pivot = a[hi]                   # Lomuto partition: last item is the pivot
        i = lo
        for j in range(lo, hi):
            yield ("compare", j, hi)
            if a[j] < pivot:
                if i != j:
                    a[i], a[j] = a[j], a[i]
                    yield ("swap", i, j)
                i += 1
        if i != hi:
            a[i], a[hi] = a[hi], a[i]
            yield ("swap", i, hi)
        yield ("done", i)               # the pivot is now in its final place
        yield from sort(lo, i - 1)
        yield from sort(i + 1, hi)

    yield from sort(0, len(a) - 1)
    yield ("finish",)


# --------------------------------------------------------------------------
# Pathfinding on a grid
# --------------------------------------------------------------------------

WEIGHT_COST = 5


class Grid:
    """A rectangular grid with walls (impassable) and weights (cost 5 to enter)."""

    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        middle = rows // 2
        self.start = (middle, 3)
        self.end = (middle, cols - 4)
        self.walls = set()
        self.weights = {}

    def in_bounds(self, cell):
        r, c = cell
        return 0 <= r < self.rows and 0 <= c < self.cols

    def neighbors(self, cell):
        """Open neighbours in the order up, right, down, left."""
        r, c = cell
        for dr, dc in ((-1, 0), (0, 1), (1, 0), (0, -1)):
            nxt = (r + dr, c + dc)
            if self.in_bounds(nxt) and nxt not in self.walls:
                yield nxt

    def cost(self, cell):
        return self.weights.get(cell, 1)

    def clear(self):
        self.walls.clear()
        self.weights.clear()

    def random_maze(self, wall_chance=0.27, weight_chance=0.06, rng=random):
        self.clear()
        for r in range(self.rows):
            for c in range(self.cols):
                cell = (r, c)
                if cell in (self.start, self.end):
                    continue
                roll = rng.random()
                if roll < wall_chance:
                    self.walls.add(cell)
                elif roll < wall_chance + weight_chance:
                    self.weights[cell] = WEIGHT_COST


def _trace_path(grid, previous):
    """Follow the `previous` links back from the goal and report the path."""
    if grid.start != grid.end and grid.end not in previous:
        yield ("no_path",)
        return
    path = [grid.end]
    while path[-1] != grid.start:
        path.append(previous[path[-1]])
    path.reverse()
    for cell in path:
        yield ("path", cell)
    total_cost = sum(grid.cost(cell) for cell in path[1:])
    yield ("result", len(path) - 1, total_cost)


def bfs(grid):
    """Breadth-first search: explores in rings using a queue (FIFO)."""
    queue = [grid.start]
    head = 0                            # index of the next item to take
    seen = {grid.start}
    previous = {}
    while head < len(queue):
        cell = queue[head]
        head += 1
        yield ("visit", cell)
        if cell == grid.end:
            break
        for nxt in grid.neighbors(cell):
            if nxt not in seen:
                seen.add(nxt)
                previous[nxt] = cell
                queue.append(nxt)
                yield ("frontier", nxt)
    yield from _trace_path(grid, previous)


def dfs(grid):
    """Depth-first search: follows one direction as far as possible using a stack (LIFO)."""
    stack = [grid.start]
    seen = set()
    previous = {}
    while stack:
        cell = stack.pop()
        if cell in seen:
            continue
        seen.add(cell)
        yield ("visit", cell)
        if cell == grid.end:
            break
        for nxt in reversed(list(grid.neighbors(cell))):
            if nxt not in seen:
                previous[nxt] = cell
                stack.append(nxt)
                yield ("frontier", nxt)
    yield from _trace_path(grid, previous)


def dijkstra(grid):
    """Dijkstra's algorithm: always expands the cheapest known cell, using a min-heap."""
    distance = {grid.start: 0}
    previous = {}
    finished = set()
    heap = [(0, grid.start)]
    while heap:
        dist, cell = heapq.heappop(heap)
        if cell in finished:            # an outdated, more expensive copy
            continue
        finished.add(cell)
        yield ("visit", cell)
        if cell == grid.end:
            break
        for nxt in grid.neighbors(cell):
            if nxt in finished:
                continue
            new_dist = dist + grid.cost(nxt)
            if new_dist < distance.get(nxt, float("inf")):
                distance[nxt] = new_dist
                previous[nxt] = cell
                heapq.heappush(heap, (new_dist, nxt))
                yield ("frontier", nxt)
    yield from _trace_path(grid, previous)


# --------------------------------------------------------------------------
# Names and explanations shown in the app
# --------------------------------------------------------------------------

SORTS = {
    "Bubble sort": bubble_sort,
    "Insertion sort": insertion_sort,
    "Selection sort": selection_sort,
    "Merge sort": merge_sort,
    "Quick sort": quick_sort,
}

PATHFINDERS = {
    "Breadth-first search": bfs,
    "Depth-first search": dfs,
    "Dijkstra's algorithm": dijkstra,
}

INFO = {
    "Bubble sort": {
        "complexity": "Best O(n)   Average O(n²)   Worst O(n²)   Space O(1)   Stable: yes",
        "about": "Walks through the list again and again, swapping neighbours that are "
                 "out of order. After each pass the largest remaining value has bubbled "
                 "to the end.",
        "watch": "The green region on the right grows by one bar per pass. A pass with no "
                 "swaps ends the sort early, which is why the best case is O(n).",
    },
    "Insertion sort": {
        "complexity": "Best O(n)   Average O(n²)   Worst O(n²)   Space O(1)   Stable: yes",
        "about": "Builds a sorted section on the left one item at a time. Each new item "
                 "slides left past every larger item, like sorting cards in your hand.",
        "watch": "Its swap count equals the number of out-of-order pairs, so nearly "
                 "sorted input finishes very quickly.",
    },
    "Selection sort": {
        "complexity": "Best O(n²)   Average O(n²)   Worst O(n²)   Space O(1)   Stable: no",
        "about": "Scans the unsorted part for the smallest value and swaps it to the "
                 "front. It always does the same number of comparisons.",
        "watch": "It compares as much as bubble sort but makes at most n − 1 swaps.",
    },
    "Merge sort": {
        "complexity": "Best O(n log n)   Average O(n log n)   Worst O(n log n)   Space O(n)   Stable: yes",
        "about": "Divide and conquer: split the list in half, sort each half recursively, "
                 "then merge the two sorted halves.",
        "watch": "Small sorted runs appear first, then double in size. There are about "
                 "log₂ n levels of halving and each level does about n work.",
    },
    "Quick sort": {
        "complexity": "Best O(n log n)   Average O(n log n)   Worst O(n²)   Space O(log n)   Stable: no",
        "about": "Picks the last item as a pivot, moves everything smaller to its left, "
                 "and drops the pivot into its final spot. Then it sorts both sides.",
        "watch": "Each pivot turns green when it lands. On already sorted input every "
                 "split is uneven, which is the O(n²) worst case.",
    },
    "Breadth-first search": {
        "complexity": "Time O(V + E)   Space O(V)   Shortest path: only when every step costs the same",
        "about": "Explores every cell one step away, then two steps, and so on, using a "
                 "queue.",
        "watch": "The even, ring-shaped wave. BFS ignores weights, so it may walk "
                 "straight through gold cells.",
    },
    "Depth-first search": {
        "complexity": "Time O(V + E)   Space O(V)   Shortest path: no",
        "about": "Follows one direction as far as it can using a stack, and only "
                 "backtracks at a dead end.",
        "watch": "The long, winding path it returns. DFS explores everything but makes no "
                 "promise about path length.",
    },
    "Dijkstra's algorithm": {
        "complexity": "Time O((V + E) log V)   Space O(V)   Shortest path: yes, with non-negative costs",
        "about": "Always expands the cell with the smallest known distance from the "
                 "start, using a min-heap. Gold weight cells cost 5 to enter.",
        "watch": "The wave slows around weight cells and bends to avoid them. With no "
                 "weights it explores like BFS.",
    },
}
