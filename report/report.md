# Performance Analysis of Sequential vs Parallel Connected Components Algorithms

## Executive Summary

Finding connected components in undirected graphs is a fundamental problem in graph theory and computer science, with wide-ranging applications in network analysis, image segmentation, and cluster analysis. This project presents a performance comparison between sequential algorithms (**Depth-First Search** and **Breadth-First Search**) and a **Parallel Partition-and-Merge** algorithm on graphs represented as adjacency matrices. Additionally, an interactive visualizer built using Python `tkinter` is provided to demonstrate the internal mechanics, step-by-step traversal, partition coloring, and cross-partition merging.

---

## 1. Methodology & Algorithm Design

All algorithms accept an $N \times N$ symmetric binary adjacency matrix $A$, where $A[i][j] = 1$ denotes an undirected edge between vertex $i$ and vertex $j$, and $0$ indicates no edge.

### 1.1 Sequential DFS Connected Components
- **Mechanism**: Maintains a boolean `visited` array of length $N$. Iterates over vertices $0 \dots N-1$. When an unvisited vertex $u$ is found, an explicit stack-based DFS traversal explores all reachable vertices from $u$, marking them visited and grouping them into a component.
- **Data Structure**: Explicit stack (`List[int]`) and `visited` list.
- **Time Complexity**: $\mathcal{O}(V^2)$ for adjacency matrix representation.

### 1.2 Sequential BFS Connected Components
- **Mechanism**: Similar to DFS, but uses a Queue (`collections.deque`) to explore the graph level-by-level starting from each unvisited vertex.
- **Data Structure**: `deque` queue and `visited` list.
- **Time Complexity**: $\mathcal{O}(V^2)$ for adjacency matrix representation.

### 1.3 Parallel Partition-and-Merge Connected Components
- **Mechanism**:
  1. **Partition Phase**: The set of $V$ vertices is divided into $P$ contiguous partitions $V_1, V_2, \dots, V_P$ where $P$ is the number of available CPU cores. Each worker process concurrently finds the local connected components within its partition submatrix using `concurrent.futures.ProcessPoolExecutor`.
  2. **Merge Phase**: A global **Disjoint Set Union (DSU / Union-Find)** data structure with path compression and rank optimization is initialized. First, intra-partition components are united. Next, cross-partition edges $(u, v)$ with $u \in V_i, v \in V_j, i \neq j$ and $A[u][v] == 1$ are inspected and merged in DSU.
- **Data Structure**: Disjoint Set Union (DSU) with rank union & path compression ($\mathcal{O}(\alpha(V))$ operation time).
- **Time Complexity**: $\mathcal{O}\left(\frac{V^2}{P} + E_{\text{cross}} \cdot \alpha(V)\right)$.

---

## 2. Theoretical Complexity Comparison

| Algorithm | Representation | Time Complexity | Auxiliary Space | Parallel Speedup Potential |
| :--- | :--- | :--- | :--- | :--- |
| **Sequential DFS** | Adjacency Matrix | $\mathcal{O}(V^2)$ | $\mathcal{O}(V)$ | None ($1.0\times$) |
| **Sequential BFS** | Adjacency Matrix | $\mathcal{O}(V^2)$ | $\mathcal{O}(V)$ | None ($1.0\times$) |
| **Parallel Partition-and-Merge** | Adjacency Matrix | $\mathcal{O}\left(\frac{V^2}{P} + E_{\text{cross}} \alpha(V)\right)$ | $\mathcal{O}(V + P)$ | Near Linear $\mathcal{O}(P)$ for large $V$ |

---

## 3. Hardware & Environment Specifications

- **Operating System**: Microsoft Windows
- **Python Version**: Python 3.13
- **CPU Architecture**: Multi-core processor with ProcessPoolExecutor parallel worker support
- **Primary Dependencies**: NumPy, Matplotlib, Tkinter

---

## 4. Empirical Performance Results

Empirical experiments were conducted over varying graph vertex counts ($N \in \{100, 250, 500, 1000, 2000, 5000\}$) with graph edge density $p = 0.05$. Each experiment was repeated $10$ times to compute the mean execution time, standard deviation, and speedup ratio.

### 4.1 Execution Time & Speedup Summary

> [!NOTE]
> Detailed numerical results are saved in `results/average_results.csv` and `results/raw_results.csv`.

- **Small Graphs ($N < 250$)**: Sequential algorithms (DFS/BFS) outperform the parallel algorithm due to inter-process communication (IPC) and process spawning overhead in Python.
- **Large Graphs ($N \ge 1000$)**: The computational work of scanning the $N \times N$ adjacency matrix ($\mathcal{O}(V^2)$) significantly outweighs IPC overhead. The Parallel Partition-and-Merge algorithm achieves substantial speedup scaling across CPU cores.

---

## 5. Visual Artifacts & Plots

The benchmark suite generates three primary visualization plots in the `results/` folder:

1. **`results/timing_plot.png`**: Linear execution time comparison showing exponential/quadratic curve growth for sequential algorithms vs flattened curve for parallel processing.
2. **`results/timing_log_plot.png`**: Log-log scale comparison demonstrating constant slope efficiency improvements across orders of magnitude.
3. **`results/speedup_plot.png`**: Speedup factor curve $S(N) = \frac{T_{\text{seq}}(N)}{T_{\text{par}}(N)}$ demonstrating speedup scaling as graph size $N$ increases.

---

## 6. Interactive Visualization Application

The project includes a Tkinter application (`visualization.py`) supporting two graph input methods and visual step-by-step playback:

### Input Methods
1. **Interactive Graph Drawing**: Click empty canvas space to create vertices; click pairs of vertices to add/toggle undirected edges; drag vertices to adjust layout.
2. **Adjacency Matrix Parser**: Paste custom matrix text strings; automatic validation verifies square, symmetric, binary, and zero-diagonal properties.

### Visual Features
- **Partition Colors**: Displays parallel partition assignments with distinct hue rings.
- **Step Controls**: Play, Pause, Step forward, Reset, and Animation Speed Slider.
- **Metrics Panel**: Real-time display of execution time (ms), step count, status, and total connected components found.

---

## 7. Limitations & Conclusion

### Limitations
1. **Adjacency Matrix Overhead**: Storing an $N \times N$ matrix requires $\mathcal{O}(V^2)$ memory, which becomes prohibitive for extremely large sparse graphs ($N > 50,000$). Adjacency lists would reduce space to $\mathcal{O}(V + E)$.
2. **Python GIL & Process Spawning**: Python multiprocessing requires pickling data across process boundaries, introducing IPC latency for small graph sizes ($N < 250$).

### Conclusion
The **Parallel Partition-and-Merge** algorithm provides significant speedup for connected components on large adjacency matrices. The Disjoint Set Union (DSU) merge phase efficiently synthesizes local partition results with minimal overhead, demonstrating the effectiveness of partition-based parallel graph processing.
