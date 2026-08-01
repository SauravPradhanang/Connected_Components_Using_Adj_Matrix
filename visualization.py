"""
Interactive GUI Application for Connected Components Visualization.
Built using Python Tkinter.
Supports graph drawing, custom adjacency matrix input, step-by-step playback,
and parallel partition coloring.
"""

import math
import time
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import List, Dict, Tuple, Optional
import numpy as np

from graph_generator import generate_adjacency_matrix, parse_matrix_from_string, matrix_to_string
from utils import validate_adjacency_matrix
from algorithms import (
    dfs_connected_components_visualizer_steps,
    bfs_connected_components_visualizer_steps,
    parallel_partition_merge_visualizer_steps,
    dfs_connected_components,
    bfs_connected_components,
    parallel_partition_merge_cc,
)

# Color Palettes for Components & Partitions
COMPONENT_COLORS = [
    "#4e79a7", "#f28e2b", "#e15759", "#76b7b2", "#59a14f",
    "#edc949", "#af7aa1", "#ff9da7", "#9c755f", "#bab0ac"
]

PARTITION_COLORS = [
    "#e83e8c", "#20c997", "#fd7e14", "#6f42c1", "#007bff", "#17a2b8"
]


class ConnectedComponentsVisualizer(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Connected Components Visualizer - COMP 314")
        self.geometry("1150 => 750".replace(" => ", "x"))
        self.minsize(950, 650)
        self.configure(bg="#1e1e2e")

        # Core Graph State
        self.adj_matrix: np.ndarray = generate_adjacency_matrix(6, density=0.3, seed=42)
        self.node_positions: Dict[int, Tuple[float, float]] = {}
        self.selected_node: Optional[int] = None

        # Animation State
        self.generator = None
        self.is_playing: bool = False
        self.current_step_state: Optional[Dict] = None
        self.step_count: int = 0
        self.start_exec_time: float = 0.0
        self.elapsed_time_ms: float = 0.0

        # UI Setup
        self._setup_styles()
        self._build_gui()
        self._recalculate_circular_positions()
        self._draw_graph()

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        # Configure custom colors
        style.configure(".", background="#1e1e2e", foreground="#cdd6f4", font=("Helvetica", 10))
        style.configure("TFrame", background="#1e1e2e")
        style.configure("TLabel", background="#1e1e2e", foreground="#cdd6f4", font=("Helvetica", 10))
        style.configure("Header.TLabel", font=("Helvetica", 13, "bold"), foreground="#89b4fa")
        style.configure("Status.TLabel", font=("Consolas", 10), foreground="#a6e3a1")

        style.configure("TButton", font=("Helvetica", 10, "bold"), padding=6, background="#313244", foreground="#cdd6f4")
        style.map("TButton", background=[("active", "#45475a")], foreground=[("active", "#ffffff")])

        style.configure("Accent.TButton", background="#89b4fa", foreground="#11111b")
        style.map("Accent.TButton", background=[("active", "#b4befe")])

        style.configure("TMenubutton", background="#313244", foreground="#cdd6f4")

    def _build_gui(self):
        # Header Title Frame
        header_frame = ttk.Frame(self, padding=10)
        header_frame.pack(side=tk.TOP, fill=tk.X)

        title_lbl = ttk.Label(
            header_frame,
            text="Sequential vs Parallel Connected Components Visualizer",
            style="Header.TLabel"
        )
        title_lbl.pack(side=tk.LEFT)

        # Main Layout: Left Control Sidebar, Right Canvas
        main_container = ttk.Frame(self, padding=10)
        main_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Sidebar Controls (Left)
        sidebar = ttk.Frame(main_container, width=320, padding=10)
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        sidebar.pack_propagate(False)

        # 1. Graph Controls Group
        lbl_g_group = ttk.Label(sidebar, text="Graph Setup", font=("Helvetica", 11, "bold"), foreground="#f9e2af")
        lbl_g_group.pack(anchor=tk.W, pady=(0, 5))

        btn_rand = ttk.Button(sidebar, text="🎲 Random Graph", command=self._on_random_graph)
        btn_rand.pack(fill=tk.X, pady=3)

        btn_matrix = ttk.Button(sidebar, text="📋 Edit Adjacency Matrix", command=self._on_edit_matrix)
        btn_matrix.pack(fill=tk.X, pady=3)

        btn_clear = ttk.Button(sidebar, text="🗑️ Clear Graph", command=self._on_clear_graph)
        btn_clear.pack(fill=tk.X, pady=3)

        ttk.Separator(sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        # 2. Algorithm Choice Group
        lbl_algo = ttk.Label(sidebar, text="Algorithm Selection", font=("Helvetica", 11, "bold"), foreground="#f9e2af")
        lbl_algo.pack(anchor=tk.W, pady=(0, 5))

        self.algo_var = tk.StringVar(value="Sequential DFS")
        algo_combo = ttk.Combobox(
            sidebar,
            textvariable=self.algo_var,
            values=["Sequential DFS", "Sequential BFS", "Parallel Partition-and-Merge"],
            state="readonly"
        )
        algo_combo.pack(fill=tk.X, pady=3)

        # Parallel Workers Selector
        w_frame = ttk.Frame(sidebar)
        w_frame.pack(fill=tk.X, pady=3)
        ttk.Label(w_frame, text="Parallel Workers (P):").pack(side=tk.LEFT)
        self.workers_var = tk.IntVar(value=2)
        spn_workers = ttk.Spinbox(w_frame, from_=2, to=8, textvariable=self.workers_var, width=5)
        spn_workers.pack(side=tk.RIGHT)

        ttk.Separator(sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        # 3. Animation Controls Group
        lbl_anim = ttk.Label(sidebar, text="Animation Controls", font=("Helvetica", 11, "bold"), foreground="#f9e2af")
        lbl_anim.pack(anchor=tk.W, pady=(0, 5))

        controls_btn_frame = ttk.Frame(sidebar)
        controls_btn_frame.pack(fill=tk.X, pady=5)

        self.btn_play = ttk.Button(controls_btn_frame, text="▶ Play", style="Accent.TButton", command=self._on_play)
        self.btn_play.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        self.btn_pause = ttk.Button(controls_btn_frame, text="⏸ Pause", command=self._on_pause)
        self.btn_pause.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        self.btn_step = ttk.Button(controls_btn_frame, text="⏭ Step", command=self._on_step)
        self.btn_step.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        btn_reset = ttk.Button(sidebar, text="🔄 Reset Animation", command=self._on_reset_anim)
        btn_reset.pack(fill=tk.X, pady=3)

        # Speed Slider
        spd_frame = ttk.Frame(sidebar)
        spd_frame.pack(fill=tk.X, pady=10)
        ttk.Label(spd_frame, text="Speed (Delay ms):").pack(anchor=tk.W)
        self.speed_scale = ttk.Scale(spd_frame, from_=50, to=1500, value=400)
        self.speed_scale.pack(fill=tk.X, pady=2)

        ttk.Separator(sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        # Instructions / Help
        lbl_help = ttk.Label(sidebar, text="Canvas Interaction:", font=("Helvetica", 10, "bold"), foreground="#89b4fa")
        lbl_help.pack(anchor=tk.W)
        help_text = "• Left-click space: Add Node\n• Click 2 nodes: Toggle Edge\n• Drag nodes to reposition"
        ttk.Label(sidebar, text=help_text, font=("Helvetica", 9), foreground="#a6adc8").pack(anchor=tk.W)

        # Right Panel: Canvas & Status Display
        right_panel = ttk.Frame(main_container)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Metrics Banner
        metrics_frame = ttk.Frame(right_panel, padding=5)
        metrics_frame.pack(side=tk.TOP, fill=tk.X)

        self.lbl_comp_count = ttk.Label(metrics_frame, text="Components: 0", font=("Helvetica", 11, "bold"), foreground="#a6e3a1")
        self.lbl_comp_count.pack(side=tk.LEFT, padx=10)

        self.lbl_time = ttk.Label(metrics_frame, text="Execution Time: 0.00 ms", font=("Helvetica", 11, "bold"), foreground="#89b4fa")
        self.lbl_time.pack(side=tk.LEFT, padx=10)

        self.lbl_status = ttk.Label(metrics_frame, text="Status: Ready", style="Status.TLabel")
        self.lbl_status.pack(side=tk.RIGHT, padx=10)

        # Graph Canvas
        self.canvas = tk.Canvas(right_panel, bg="#11111b", highlightthickness=1, highlightbackground="#313244")
        self.canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Bind mouse canvas actions
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        self.canvas.bind("<B1-Motion>", self._on_canvas_drag)

        # Description bar below canvas
        self.lbl_desc = ttk.Label(
            right_panel,
            text="Welcome! Click 'Play' or 'Step' to visualize algorithm execution.",
            font=("Consolas", 10),
            foreground="#f5e0dc",
            padding=5
        )
        self.lbl_desc.pack(side=tk.BOTTOM, fill=tk.X)

    def _recalculate_circular_positions(self):
        N = self.adj_matrix.shape[0]
        if N == 0:
            self.node_positions = {}
            return

        w = max(400, self.canvas.winfo_width())
        h = max(400, self.canvas.winfo_height())
        cx, cy = w / 2.0, h / 2.0
        radius = min(cx, cy) - 60

        self.node_positions = {}
        for i in range(N):
            angle = (2 * math.pi * i / N) - (math.pi / 2)
            x = cx + radius * math.cos(angle)
            y = cy + radius * math.sin(angle)
            self.node_positions[i] = (x, y)

    def _draw_graph(self):
        self.canvas.delete("all")

        N = self.adj_matrix.shape[0]
        if N == 0:
            return

        # Ensure node positions exist
        if len(self.node_positions) != N:
            self._recalculate_circular_positions()

        # Parse animation step state (if active)
        state = self.current_step_state or {}
        visited_nodes = state.get("visited", set())
        active_curr = state.get("current_node", None)
        active_nodes = state.get("active_nodes", [])
        active_edge = state.get("active_edge", None)
        partition_map = state.get("partition_map", {})
        all_components = state.get("all_components", [])

        # Build component color mapping
        node_comp_color = {}
        for idx, comp in enumerate(all_components):
            color = COMPONENT_COLORS[idx % len(COMPONENT_COLORS)]
            for node in comp:
                node_comp_color[node] = color

        # Draw Edges first (underneath nodes)
        for i in range(N):
            for j in range(i + 1, N):
                if self.adj_matrix[i][j] == 1:
                    x1, y1 = self.node_positions[i]
                    x2, y2 = self.node_positions[j]
                    
                    # Default edge style
                    edge_color = "#45475a"
                    width = 2
                    
                    # Highlight active edge
                    if active_edge and ((i == active_edge[0] and j == active_edge[1]) or (i == active_edge[1] and j == active_edge[0])):
                        edge_color = "#f9e2af"
                        width = 4

                    self.canvas.create_line(x1, y1, x2, y2, fill=edge_color, width=width, tags="edge")

        # Draw Nodes
        node_radius = 20
        for i in range(N):
            x, y = self.node_positions[i]

            # Base color selection
            fill_color = "#313244"
            outline_color = "#cdd6f4"
            outline_width = 2

            # Partition outline
            if i in partition_map:
                p_id = partition_map[i]
                outline_color = PARTITION_COLORS[p_id % len(PARTITION_COLORS)]
                outline_width = 3

            # Component color fill
            if i in node_comp_color:
                fill_color = node_comp_color[i]

            # Active/Visited overrides
            if i == active_curr or i in active_nodes:
                fill_color = "#f9e2af"
                outline_color = "#fab387"
                outline_width = 4
            elif i in visited_nodes and i not in node_comp_color:
                fill_color = "#585b70"

            # Selection border (manual click)
            if self.selected_node == i:
                outline_color = "#f38ba8"
                outline_width = 4

            # Render Circle
            self.canvas.create_oval(
                x - node_radius, y - node_radius,
                x + node_radius, y + node_radius,
                fill=fill_color, outline=outline_color, width=outline_width,
                tags=f"node_{i}"
            )

            # Render Vertex ID Label
            lbl_color = "#11111b" if fill_color != "#313244" else "#cdd6f4"
            self.canvas.create_text(x, y, text=str(i), fill=lbl_color, font=("Helvetica", 11, "bold"))

    # Event Handlers
    def _on_canvas_click(self, event):
        x, y = event.x, event.y
        N = self.adj_matrix.shape[0]

        # Check if user clicked an existing node
        clicked_node = None
        for i in range(N):
            nx, ny = self.node_positions[i]
            if math.hypot(x - nx, y - ny) <= 22:
                clicked_node = i
                break

        if clicked_node is not None:
            if self.selected_node is None:
                self.selected_node = clicked_node
            elif self.selected_node == clicked_node:
                self.selected_node = None
            else:
                # Toggle edge between selected_node and clicked_node
                u, v = self.selected_node, clicked_node
                val = 1 - self.adj_matrix[u][v]
                self.adj_matrix[u][v] = val
                self.adj_matrix[v][u] = val
                self.selected_node = None
                self._on_reset_anim()
        else:
            # Clicked empty space: Add new node
            new_matrix = np.zeros((N + 1, N + 1), dtype=int)
            new_matrix[:N, :N] = self.adj_matrix
            self.adj_matrix = new_matrix
            self.node_positions[N] = (float(x), float(y))
            self.selected_node = None
            self._on_reset_anim()

        self._draw_graph()

    def _on_canvas_drag(self, event):
        if self.selected_node is not None:
            self.node_positions[self.selected_node] = (float(event.x), float(event.y))
            self._draw_graph()

    def _on_random_graph(self):
        N = simpledialog.askinteger("Random Graph", "Enter number of vertices (3 to 30):", initialvalue=8, minvalue=3, maxvalue=30)
        if N:
            self.adj_matrix = generate_adjacency_matrix(N, density=0.25)
            self._on_reset_anim()
            self._recalculate_circular_positions()
            self._draw_graph()

    def _on_clear_graph(self):
        self.adj_matrix = np.zeros((0, 0), dtype=int)
        self.node_positions = {}
        self.selected_node = None
        self._on_reset_anim()
        self._draw_graph()

    def _on_edit_matrix(self):
        win = tk.Toplevel(self)
        win.title("Adjacency Matrix Input")
        win.geometry("500x400")
        win.configure(bg="#1e1e2e")

        ttk.Label(win, text="Paste or type Adjacency Matrix (space/comma or [[..]] format):", font=("Helvetica", 10, "bold")).pack(pady=5)

        txt = tk.Text(win, bg="#11111b", fg="#cdd6f4", insertbackground="#cdd6f4", font=("Consolas", 11), wrap=tk.NONE)
        txt.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        txt.insert("1.0", matrix_to_string(self.adj_matrix))

        def submit():
            val = txt.get("1.0", tk.END)
            try:
                mat = parse_matrix_from_string(val)
                self.adj_matrix = mat
                self._on_reset_anim()
                self._recalculate_circular_positions()
                self._draw_graph()
                win.destroy()
                messagebox.showinfo("Success", f"Valid {mat.shape[0]}x{mat.shape[0]} matrix loaded successfully!")
            except Exception as e:
                messagebox.showerror("Invalid Matrix Input", str(e), parent=win)

        ttk.Button(win, text="Apply Matrix", style="Accent.TButton", command=submit).pack(pady=10)

    # Animation Control Logic
    def _init_generator(self):
        algo = self.algo_var.get()
        if algo == "Sequential DFS":
            self.generator = dfs_connected_components_visualizer_steps(self.adj_matrix)
        elif algo == "Sequential BFS":
            self.generator = bfs_connected_components_visualizer_steps(self.adj_matrix)
        else:
            w = self.workers_var.get()
            self.generator = parallel_partition_merge_visualizer_steps(self.adj_matrix, num_workers=w)

        self.step_count = 0
        self.start_exec_time = time.perf_counter()

    def _on_reset_anim(self):
        self.is_playing = False
        self.generator = None
        self.current_step_state = None
        self.step_count = 0
        self.elapsed_time_ms = 0.0
        self.lbl_comp_count.config(text="Components: 0")
        self.lbl_time.config(text="Execution Time: 0.00 ms")
        self.lbl_status.config(text="Status: Reset", foreground="#a6e3a1")
        self.lbl_desc.config(text="Animation reset. Click 'Play' or 'Step'.")
        self._draw_graph()

    def _on_step(self):
        if self.generator is None:
            self._init_generator()

        try:
            state = next(self.generator)
            self.step_count += 1
            self.current_step_state = state
            self.elapsed_time_ms = (time.perf_counter() - self.start_exec_time) * 1000

            comps = state.get("all_components", [])
            self.lbl_comp_count.config(text=f"Components: {len(comps)}")
            self.lbl_time.config(text=f"Execution Time: {self.elapsed_time_ms:.2f} ms")
            self.lbl_status.config(text=f"Status: Running (Step {self.step_count})", foreground="#f9e2af")
            self.lbl_desc.config(text=state.get("description", ""))

            self._draw_graph()
            return True
        except StopIteration:
            self.is_playing = False
            self.lbl_status.config(text="Status: Complete ✅", foreground="#a6e3a1")
            return False

    def _on_play(self):
        if not self.is_playing:
            self.is_playing = True
            self.lbl_status.config(text="Status: Playing ▶", foreground="#a6e3a1")
            self._play_loop()

    def _on_pause(self):
        self.is_playing = False
        self.lbl_status.config(text="Status: Paused ⏸", foreground="#f9e2af")

    def _play_loop(self):
        if self.is_playing:
            has_more = self._on_step()
            if has_more:
                delay = int(self.speed_scale.get())
                self.after(delay, self._play_loop)
            else:
                self.is_playing = False


if __name__ == "__main__":
    app = ConnectedComponentsVisualizer()
    app.mainloop()
