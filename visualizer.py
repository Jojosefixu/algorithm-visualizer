"""
visualizer.py - the window, controls and drawing for the Algorithm Visualizer.

Run it with:  python visualizer.py

This file only draws. The algorithms live in algorithms.py and report each
step as an event; App.apply_sort_event() and App.apply_path_event() turn
those events into colours on the canvas.
"""

import math
import random
import tkinter as tk
from tkinter import ttk

import algorithms as alg

CANVAS_W, CANVAS_H = 900, 480
GRID_ROWS, GRID_COLS = 19, 41

# Colours
BACKGROUND = "#1a0f1f"
BAR = "#8f7aa8"          # unsorted
COMPARE = "#ff8fa3"      # being compared
MOVE = "#ffffff"         # being moved
DONE = "#8fe3c8"         # in final place
GRID_LINE = "#3a2742"
WALL = "#8f7aa8"
WEIGHT = "#e0b25a"
FRONTIER = "#5c2c46"
VISITED = "#3e2a63"
PATH = "#ff8fa3"
START = "#8fe3c8"
END = "#ffffff"


class App:
    def __init__(self, root):
        self.root = root
        root.title("Algorithm Visualizer")

        self.mode = tk.StringVar(value="sort")
        self.algorithm = tk.StringVar()
        self.size = tk.IntVar(value=40)
        self.speed = tk.IntVar(value=60)
        self.tool = tk.StringVar(value="wall")

        # Player state
        self.generator = None
        self.playing = False
        self.finished = False
        self.after_id = None

        # Sorting state
        self.original = []
        self.values = []
        self.bars = []
        self.highlighted = []
        self.done = set()
        self.comparisons = 0
        self.moves = 0

        # Pathfinding state
        self.grid = alg.Grid(GRID_ROWS, GRID_COLS)
        self.cell_size = min(CANVAS_W / GRID_COLS, CANVAS_H / GRID_ROWS)
        self.rects = {}
        self.grid_origin = (0, 0)
        self.visited = 0
        self.path_length = None
        self.path_cost = None
        self.no_path = False
        self.dragging = None      # "start", "end", or ("paint", turn_on)

        self.build_ui()
        self.new_array()
        self.set_mode()

    # ------------------------------------------------------------------ UI
    def build_ui(self):
        top = ttk.Frame(self.root, padding=(12, 12, 12, 4))
        top.pack(fill="x")
        ttk.Radiobutton(top, text="Sorting", value="sort", variable=self.mode,
                        command=self.set_mode).pack(side="left")
        ttk.Radiobutton(top, text="Pathfinding", value="path", variable=self.mode,
                        command=self.set_mode).pack(side="left", padx=(8, 16))
        self.algorithm_box = ttk.Combobox(top, textvariable=self.algorithm,
                                          state="readonly", width=22)
        self.algorithm_box.pack(side="left")
        self.algorithm_box.bind("<<ComboboxSelected>>", lambda e: self.on_algorithm_change())
        self.play_button = ttk.Button(top, text="Play", command=self.toggle_play)
        self.play_button.pack(side="left", padx=(12, 4))
        ttk.Button(top, text="Step", command=self.step_once).pack(side="left", padx=4)
        ttk.Button(top, text="Reset", command=self.reset_run).pack(side="left", padx=4)

        options = ttk.Frame(self.root, padding=(12, 4))
        options.pack(fill="x")
        ttk.Label(options, text="Speed").pack(side="left")
        ttk.Scale(options, from_=0, to=100, variable=self.speed,
                  orient="horizontal", length=140).pack(side="left", padx=(6, 18))

        self.sort_options = ttk.Frame(options)
        ttk.Label(self.sort_options, text="Size").pack(side="left")
        ttk.Scale(self.sort_options, from_=8, to=120, variable=self.size,
                  orient="horizontal", length=140,
                  command=lambda v: self.on_size_change()).pack(side="left", padx=6)
        self.size_label = ttk.Label(self.sort_options, text="40", width=4)
        self.size_label.pack(side="left")
        ttk.Button(self.sort_options, text="New array",
                   command=self.on_new_array).pack(side="left", padx=8)

        self.path_options = ttk.Frame(options)
        ttk.Radiobutton(self.path_options, text="Draw walls", value="wall",
                        variable=self.tool).pack(side="left")
        ttk.Radiobutton(self.path_options, text="Draw weights", value="weight",
                        variable=self.tool).pack(side="left", padx=8)
        ttk.Button(self.path_options, text="Random maze",
                   command=self.random_maze).pack(side="left", padx=4)
        ttk.Button(self.path_options, text="Clear board",
                   command=self.clear_board).pack(side="left", padx=4)

        self.canvas = tk.Canvas(self.root, width=CANVAS_W, height=CANVAS_H,
                                bg=BACKGROUND, highlightthickness=0)
        self.canvas.pack(padx=12, pady=8)
        self.canvas.bind("<Button-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", lambda e: setattr(self, "dragging", None))

        bottom = ttk.Frame(self.root, padding=(12, 0, 12, 12))
        bottom.pack(fill="x")
        self.legend_label = ttk.Label(bottom)
        self.legend_label.pack(anchor="w")
        self.stats_label = ttk.Label(bottom, font=("TkDefaultFont", 11, "bold"))
        self.stats_label.pack(anchor="w", pady=(6, 0))
        self.info_label = ttk.Label(bottom, wraplength=CANVAS_W, justify="left")
        self.info_label.pack(anchor="w", pady=(6, 0))

        self.root.bind("<Right>", lambda e: self.step_once())

    def set_mode(self):
        self.stop()
        if self.mode.get() == "sort":
            names = list(alg.SORTS)
            self.path_options.pack_forget()
            self.sort_options.pack(side="left")
            self.legend_label.config(text="Purple: unsorted   Pink: comparing   "
                                          "White: moving   Green: in final place")
        else:
            names = list(alg.PATHFINDERS)
            self.sort_options.pack_forget()
            self.path_options.pack(side="left")
            self.legend_label.config(text="Click and drag to draw. Drag the green start or "
                                          "white goal to move them. Gold cells cost 5 "
                                          "(only Dijkstra uses this).")
        self.algorithm_box.config(values=names)
        self.algorithm.set(names[0])
        self.reset_run()

    def update_info(self):
        info = alg.INFO[self.algorithm.get()]
        self.info_label.config(text=f"{self.algorithm.get()}\n{info['complexity']}\n\n"
                                    f"{info['about']}\n\nWhat to watch: {info['watch']}")

    def update_stats(self):
        if self.mode.get() == "sort":
            n = len(self.values)
            quadratic = n * (n - 1) // 2
            n_log_n = round(n * math.log2(n)) if n > 1 else 0
            text = (f"n = {n}    Comparisons: {self.comparisons}    "
                    f"Swaps and writes: {self.moves}    "
                    f"(for reference: n(n−1)/2 = {quadratic}, n log₂ n ≈ {n_log_n})")
        else:
            open_cells = GRID_ROWS * GRID_COLS - len(self.grid.walls)
            if self.no_path:
                path = "no path: the goal can't be reached"
            elif self.path_length is None:
                path = "path: –"
            else:
                path = f"path length: {self.path_length}    path cost: {self.path_cost}"
            text = f"Cells visited: {self.visited} of {open_cells} open    {path}"
        self.stats_label.config(text=text)

    # -------------------------------------------------------------- player
    def delay_ms(self):
        return 420 * 0.935 ** self.speed.get()   # speed 0 -> 420 ms, speed 100 -> ~0.5 ms

    def make_generator(self):
        if self.mode.get() == "sort":
            return alg.SORTS[self.algorithm.get()](self.values)
        return alg.PATHFINDERS[self.algorithm.get()](self.grid)

    def step(self):
        """Run one step. Returns False when the algorithm has finished."""
        if self.finished:
            return False
        if self.generator is None:
            self.generator = self.make_generator()
        try:
            event = next(self.generator)
        except StopIteration:
            self.finished = True
            self.stop()
            return False
        if self.mode.get() == "sort":
            self.apply_sort_event(event)
        else:
            self.apply_path_event(event)
        return True

    def tick(self):
        delay = self.delay_ms()
        # Tk can't redraw faster than ~15 ms, so at high speed run several steps per frame
        steps = math.ceil(15 / max(delay, 0.3)) if delay < 15 else 1
        for _ in range(steps):
            if not self.step():
                self.update_stats()
                return
        self.update_stats()
        self.after_id = self.root.after(int(max(delay, 15)), self.tick)

    def toggle_play(self):
        if self.playing:
            self.stop()
            return
        if self.finished:
            self.reset_run()
        self.playing = True
        self.play_button.config(text="Pause")
        self.tick()

    def stop(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.playing = False
        self.play_button.config(text="Replay" if self.finished else "Play")

    def step_once(self):
        self.stop()
        if self.finished:
            self.reset_run()
        self.step()
        self.update_stats()

    def reset_run(self):
        self.stop()
        self.generator = None
        self.finished = False
        if self.mode.get() == "sort":
            self.values = self.original[:]
            self.comparisons = self.moves = 0
            self.draw_bars()
        else:
            self.visited = 0
            self.path_length = self.path_cost = None
            self.no_path = False
            self.draw_grid()
        self.stop()
        self.update_info()
        self.update_stats()

    def on_algorithm_change(self):
        self.reset_run()

    # ------------------------------------------------------------- sorting
    def new_array(self):
        n = self.size.get()
        self.original = [random.randint(5, 100) for _ in range(n)]
        self.values = self.original[:]

    def on_new_array(self):
        self.new_array()
        self.reset_run()

    def on_size_change(self):
        n = self.size.get()
        self.size_label.config(text=str(n))
        if n != len(self.original):
            self.on_new_array()

    def bar_coords(self, i):
        width = CANVAS_W / len(self.values)
        height = self.values[i] / 100 * (CANVAS_H - 10)
        return (i * width + 1, CANVAS_H - height, (i + 1) * width - 1, CANVAS_H)

    def draw_bars(self):
        self.canvas.delete("all")
        self.done = set()
        self.highlighted = []
        self.bars = [self.canvas.create_rectangle(*self.bar_coords(i), fill=BAR, width=0)
                     for i in range(len(self.values))]

    def highlight(self, indices, colour):
        for i in self.highlighted:
            self.canvas.itemconfig(self.bars[i], fill=DONE if i in self.done else BAR)
        self.highlighted = list(indices)
        for i in indices:
            self.canvas.itemconfig(self.bars[i], fill=colour)

    def apply_sort_event(self, event):
        kind = event[0]
        if kind == "compare":
            self.comparisons += 1
            self.highlight(event[1:], COMPARE)
        elif kind in ("swap", "write"):
            self.moves += 1
            for i in event[1:]:
                self.canvas.coords(self.bars[i], *self.bar_coords(i))
            self.highlight(event[1:], MOVE)
        elif kind == "done":
            self.done.add(event[1])
            self.canvas.itemconfig(self.bars[event[1]], fill=DONE)
        elif kind == "finish":
            self.highlight([], BAR)
            for i, bar in enumerate(self.bars):
                self.done.add(i)
                self.canvas.itemconfig(bar, fill=DONE)

    # --------------------------------------------------------- pathfinding
    def base_colour(self, cell):
        if cell == self.grid.start:
            return START
        if cell == self.grid.end:
            return END
        if cell in self.grid.walls:
            return WALL
        if cell in self.grid.weights:
            return WEIGHT
        return BACKGROUND

    def draw_grid(self):
        self.canvas.delete("all")
        self.rects = {}
        s = self.cell_size
        x0 = (CANVAS_W - s * GRID_COLS) / 2
        y0 = (CANVAS_H - s * GRID_ROWS) / 2
        self.grid_origin = (x0, y0)
        for r in range(GRID_ROWS):
            for c in range(GRID_COLS):
                cell = (r, c)
                self.rects[cell] = self.canvas.create_rectangle(
                    x0 + c * s, y0 + r * s, x0 + (c + 1) * s, y0 + (r + 1) * s,
                    fill=self.base_colour(cell), outline=GRID_LINE)

    def colour_cell(self, cell, colour):
        if cell not in (self.grid.start, self.grid.end):
            self.canvas.itemconfig(self.rects[cell], fill=colour)

    def apply_path_event(self, event):
        kind = event[0]
        if kind == "frontier":
            self.colour_cell(event[1], FRONTIER)
        elif kind == "visit":
            self.visited += 1
            self.colour_cell(event[1], VISITED)
        elif kind == "path":
            self.colour_cell(event[1], PATH)
        elif kind == "result":
            self.path_length, self.path_cost = event[1], event[2]
        elif kind == "no_path":
            self.no_path = True

    def cell_at(self, x, y):
        x0, y0 = self.grid_origin
        cell = (int((y - y0) // self.cell_size), int((x - x0) // self.cell_size))
        return cell if self.grid.in_bounds(cell) else None

    def on_mouse_down(self, event):
        if self.mode.get() != "path":
            return
        cell = self.cell_at(event.x, event.y)
        if cell is None:
            return
        if self.generator is not None:     # editing clears the previous run
            self.reset_run()
        if cell == self.grid.start:
            self.dragging = "start"
        elif cell == self.grid.end:
            self.dragging = "end"
        else:
            if self.tool.get() == "wall":
                turn_on = cell not in self.grid.walls
            else:
                turn_on = cell not in self.grid.weights
            self.dragging = ("paint", turn_on)
            self.paint(cell)

    def on_mouse_drag(self, event):
        if self.mode.get() != "path" or self.dragging is None:
            return
        cell = self.cell_at(event.x, event.y)
        if cell is None:
            return
        if self.dragging in ("start", "end"):
            if cell in (self.grid.start, self.grid.end) or cell in self.grid.walls:
                return
            old = getattr(self.grid, self.dragging)
            setattr(self.grid, self.dragging, cell)
            self.grid.weights.pop(cell, None)
            for changed in (old, cell):
                self.canvas.itemconfig(self.rects[changed], fill=self.base_colour(changed))
        else:
            self.paint(cell)

    def paint(self, cell):
        if cell in (self.grid.start, self.grid.end):
            return
        turn_on = self.dragging[1]
        if self.tool.get() == "wall":
            self.grid.weights.pop(cell, None)
            if turn_on:
                self.grid.walls.add(cell)
            else:
                self.grid.walls.discard(cell)
        else:
            self.grid.walls.discard(cell)
            if turn_on:
                self.grid.weights[cell] = alg.WEIGHT_COST
            else:
                self.grid.weights.pop(cell, None)
        self.canvas.itemconfig(self.rects[cell], fill=self.base_colour(cell))
        self.update_stats()

    def random_maze(self):
        self.grid.random_maze()
        self.reset_run()

    def clear_board(self):
        self.grid.clear()
        self.reset_run()


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
