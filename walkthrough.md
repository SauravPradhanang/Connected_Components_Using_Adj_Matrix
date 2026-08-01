# Project Walkthrough: Sequential vs Parallel Connected Components

We have implemented the full Python project comparing sequential (DFS, BFS) and parallel (Partition-and-Merge) algorithms for finding connected components in undirected graphs represented as adjacency matrices.

---

## 1. Project Architecture & Directory Structure

```text
Connected_Components/
├── algorithms/
│   ├── __init__.py                   # Package exports
│   ├── dfs.py                        # Sequential DFS algorithm & visualization step generator
│   ├── bfs.py                        # Sequential BFS algorithm & visualization step generator
│   └── parallel_partition_merge.py   # Parallel Partition-and-Merge algorithm & step generator
├── graph_generator.py                # Graph generation (adjacency matrices, density, seed, matrix parser)
├── benchmark.py                      # Automated benchmarking suite, CSV logger & plot generator
├── visualization.py                  # Interactive Tkinter GUI application
├── utils.py                          # Disjoint Set Union (DSU), matrix validation & verification helpers
├── results/                          # Output CSV data & Matplotlib plots
│   ├── raw_results.csv
│   ├── average_results.csv
│   ├── timing_plot.png
│   ├── timing_log_plot.png
│   └── speedup_plot.png
├── report/                           # Comprehensive analytical report
│   └── report.md
└── Connected_Components_Project_Prompt.md
```

---

## 2. Key Components Implemented

### A. Graph Representation & Utilities ([utils.py](file:///d:/College/Year_III_Sem_II/COMP_314/Project/Connected_Components/utils.py))
- **`DisjointSet`**: Disjoint Set Union (DSU / Union-Find) with path compression and rank optimization.
- **`validate_adjacency_matrix`**: Enforces square, symmetric $N \times N$ matrix constraints with $0$ main diagonal and binary $\{0, 1\}$ values.
- **`verify_components_equal`**: Validates component equivalence regardless of search order.

### B. Graph Generator ([graph_generator.py](file:///d:/College/Year_III_Sem_II/COMP_314/Project/Connected_Components/graph_generator.py))
- **`generate_adjacency_matrix(num_vertices, density, seed)`**: Generates random symmetric binary adjacency matrices.
- **`parse_matrix_from_string(text)`**: Flexible matrix parser supporting Python literals `[[0,1],[1,0]]` or space/comma separated lines.

### C. Algorithms Package ([algorithms/](file:///d:/College/Year_III_Sem_II/COMP_314/Project/Connected_Components/algorithms/))
- **DFS ([dfs.py](file:///d:/College/Year_III_Sem_II/COMP_314/Project/Connected_Components/algorithms/dfs.py))**: High-performance stack-based DFS traversal + generator for step-by-step Tkinter animation.
- **BFS ([bfs.py](file:///d:/College/Year_III_Sem_II/COMP_314/Project/Connected_Components/algorithms/bfs.py))**: Queue-based BFS traversal (`collections.deque`) + generator for step-by-step Tkinter animation.
- **Parallel Partition & Merge ([parallel_partition_merge.py](file:///d:/College/Year_III_Sem_II/COMP_314/Project/Connected_Components/algorithms/parallel_partition_merge.py))**: Divides $V$ into $P$ partitions, computes local CC in parallel workers, and merges cross-partition edges using DSU. Includes step-by-step animation generator with partition boundary coloring.

### D. Benchmarking & Plotting Suite ([benchmark.py](file:///d:/College/Year_III_Sem_II/COMP_314/Project/Connected_Components/benchmark.py))
- Evaluates DFS, BFS, and Parallel algorithms across graph sizes ($N = 100, 250, 500, 1000, 2000, 5000$).
- Performs 10 runs per configuration, validates 100% component output equivalence, and calculates mean, standard deviation, and speedup.
- Exports results to `results/raw_results.csv` and `results/average_results.csv`.
- Generates `results/timing_plot.png`, `results/timing_log_plot.png`, and `results/speedup_plot.png`.

### E. Interactive Visualization App ([visualization.py](file:///d:/College/Year_III_Sem_II/COMP_314/Project/Connected_Components/visualization.py))
- **Drawing Mode**: Mouse click empty space to add vertices; click two nodes to toggle undirected edge.
- **Adjacency Matrix Mode**: Edit and load custom matrices with real-time error checking.
- **Controls**: Play, Pause, Step forward, Reset animation, and Speed Slider.
- **Visuals**: Distinct partition colors, component color assignment, active node/edge highlights, and real-time execution metrics.

### F. Analytical Report ([report/report.md](file:///d:/College/Year_III_Sem_II/COMP_314/Project/Connected_Components/report/report.md))
- Theoretical complexity breakdown, empirical timing evaluation, hardware specifications, and algorithm limitations.

---

## 3. Verification & How to Run

### Run Benchmark Suite
To re-run benchmarks and update CSV files and plots in `results/`:
```bash
python benchmark.py
```

### Launch Interactive GUI Application
To open the interactive visualizer application:
```bash
python visualization.py
```
