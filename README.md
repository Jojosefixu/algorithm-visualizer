# Algorithm Visualizer

**Live web demo:** https://jojosefixu.github.io/algorithm-visualizer/

An interactive desktop app that animates classic algorithms one step at a time.

- **Sorting:** bubble sort, insertion sort, selection sort, merge sort, quick sort
- **Pathfinding:** breadth-first search (BFS), depth-first search (DFS), Dijkstra's algorithm

You can play, pause, step through and change the speed of any algorithm. Live counters compare the work done (comparisons, swaps, cells visited) against the algorithm's time complexity.

## Running it

Requires Python 3.9 or newer. It uses only the standard library (Tkinter for the window), so there is nothing to install.

```
python visualizer.py
```

On some Linux systems Tkinter is a separate package: `sudo apt install python3-tk`.

Run the tests:

```
python -m unittest test_algorithms.py
```

## How to use it

- Choose **Sorting** or **Pathfinding**, pick an algorithm, and press **Play**.
- **Step** (or the → key) runs one step at a time. **Reset** replays the same input, so you can compare algorithms on identical data.
- Sorting: **Size** sets the number of bars and **New array** makes a fresh random list.
- Pathfinding: click and drag to draw walls or weights (gold cells cost 5 to enter). Drag the green start or white goal to move them. **Random maze** fills the board.

## How it works

The project separates the algorithms from the drawing:

| File | What it does |
| --- | --- |
| `algorithms.py` | The algorithms. No drawing code. |
| `visualizer.py` | The window, controls and animation. |
| `test_algorithms.py` | Unit tests for the algorithms. |

Each algorithm is a Python **generator**. Instead of running start to finish, it uses `yield` to pause after every small step and report what it did, for example `("compare", 3, 4)` or `("visit", (5, 10))`. The visualizer calls `next()` on the generator once per animation frame and colours the canvas based on the event. Because of this, the same algorithm code supports play, pause, step-through and any speed.

Implementation notes:

- Quick sort uses the Lomuto partition with the last element as the pivot.
- Merge sort is recursive and uses `yield from` to pass up events from the recursive calls.
- BFS uses a list with a moving head index as a queue, and DFS uses a list as a stack.
- Dijkstra's algorithm uses a min-heap (`heapq`), giving O((V + E) log V) time.

## Complexity

| Algorithm | Best | Average | Worst | Extra space |
| --- | --- | --- | --- | --- |
| Bubble sort | O(n) | O(n²) | O(n²) | O(1) |
| Insertion sort | O(n) | O(n²) | O(n²) | O(1) |
| Selection sort | O(n²) | O(n²) | O(n²) | O(1) |
| Merge sort | O(n log n) | O(n log n) | O(n log n) | O(n) |
| Quick sort | O(n log n) | O(n log n) | O(n²) | O(log n) |
| BFS / DFS | O(V + E) | | | O(V) |
| Dijkstra | O((V + E) log V) | | | O(V) |

## Web version

There is also a browser version with the same features, written in JavaScript so it can run on my portfolio site. Try it at https://jojosefixu.github.io/algorithm-visualizer/ (source: [`algorithm-visualizer/index.html` in my site repository](https://github.com/Jojosefixu/jojosefixu.github.io/blob/main/algorithm-visualizer/index.html)). It follows the same design: the sorting generators are in `SORT_GEN`, the pathfinding generators in `PATH_GEN`, and `applySort` / `applyPath` draw each event, matching `apply_sort_event` / `apply_path_event` here. `JS_GUIDE.md` maps the two versions side by side.
