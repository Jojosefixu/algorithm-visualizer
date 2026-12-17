# Reading the web version (index.html) if you know Python

The web version follows the same design as the Python version, so you can learn it by comparing the two side by side. All the logic is in the `<script>` tag at the bottom of `index.html`.

## JavaScript you need, translated to Python

| JavaScript | Python | Notes |
| --- | --- | --- |
| `const x = 5;` / `let x = 5;` | `x = 5` | `const` can't be reassigned, `let` can. Semicolons end statements. |
| `if (a > b) { ... } else { ... }` | `if a > b: ... else: ...` | Braces `{ }` replace indentation. |
| `for (let i = 0; i < n; i++) { ... }` | `for i in range(n): ...` | `i++` means `i += 1`. |
| `while (j > 0) { ... }` | `while j > 0: ...` | |
| `===` / `!==` | `==` / `!=` | Always use the triple form in JS. |
| `&&`, `\|\|`, `!` | `and`, `or`, `not` | |
| `function name(a) { return a; }` | `def name(a): return a` | |
| `x => x * 2` | `lambda x: x * 2` | Arrow functions are short functions. |
| `function* sort() { yield ...; }` | `def sort(): yield ...` | The `*` marks a generator. |
| `yield* helper()` | `yield from helper()` | |
| `gen.next()` returns `{value, done}` | `next(gen)` raises `StopIteration` at the end | |
| `[1, 2, 3]`, `a.length`, `a.push(x)`, `a.pop()` | `[1, 2, 3]`, `len(a)`, `a.append(x)`, `a.pop()` | |
| `a.slice(lo, hi)` | `a[lo:hi]` | |
| `new Set()`, `s.add(x)`, `s.has(x)` | `set()`, `s.add(x)`, `x in s` | |
| `new Map()`, `m.set(k, v)`, `m.get(k)` | `{}`, `d[k] = v`, `d.get(k)` | |
| `` `n = ${n}` `` | `f"n = {n}"` | Template strings are like f-strings. |
| `Math.floor(x)`, `Math.random()` | `math.floor(x)`, `random.random()` | |
| `setTimeout(tick, ms)` | `root.after(ms, tick)` | Run a function later. |

## Where things are in index.html, and the matching Python

| Web version (JavaScript) | Python version | What it does |
| --- | --- | --- |
| `SORT_GEN.bubble`, `.insertion`, `.selection`, `.merge`, `.quick` | `bubble_sort`, `insertion_sort`, ... in `algorithms.py` | The sorting algorithms |
| `PATH_GEN.bfs`, `.dfs`, `.dijkstra` | `bfs`, `dfs`, `dijkstra` in `algorithms.py` | The pathfinding algorithms |
| `trace` | `_trace_path` | Walks back from the goal to build the path |
| `step`, `tick`, `play`, `stop`, `resetRun` | `step`, `tick`, `toggle_play`, `stop`, `reset_run` | Play, pause, step and speed |
| `applySort`, `applyPath` | `apply_sort_event`, `apply_path_event` | Turn events into colours |
| `ALGS` | `INFO` | Complexity and explanations |

Small differences to know about:

- Events are objects in JS (`{c: [i, j]}` for compare, `{s: ...}` swap, `{w: ...}` write, `{d: ...}` done, `{v: ...}` visit, `{f: ...}` frontier, `{p: ...}` path) and tuples in Python (`("compare", i, j)`).
- Grid cells are a single number in JS (`row * cols + col`) and a `(row, col)` tuple in Python.
- The JS Dijkstra finds the cheapest cell by scanning a set, which is simpler but O(V²). The Python version uses a heap for O((V + E) log V). Good to mention if asked about efficiency.
- The drawing is HTML elements styled with CSS in JS, and a Tkinter `Canvas` in Python.

## Suggested way to study it

1. Read `bubble_sort` in Python, then `SORT_GEN.bubble` in JS. They line up almost line for line.
2. Do the same for `bfs`, then `dijkstra`.
3. Read `step` and `tick` in both to see how the generators are driven.
4. Change one thing in each version, such as the colours or the weight cost, and run it to check you understand it.
5. Add an algorithm of your own to both versions (heap sort or A* search are good choices). That part is entirely yours to talk about in interviews.
