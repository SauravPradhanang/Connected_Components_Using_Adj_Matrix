# Sequential vs Parallel Connected Components

A Python project comparing sequential (**DFS**, **BFS**) and parallel (**Partition-and-Merge**) algorithms for finding connected components in undirected graphs represented using an **adjacency matrix**. Includes an interactive **Tkinter GUI visualizer** and an automated empirical **benchmarking suite** with visualization plots.

---

## 🌟 Key Features

- **Primary Representation**: $N \times N$ symmetric binary adjacency matrices.
- **Algorithms Implemented**:
  1. **Sequential DFS**: Stack-based Depth-First Search.
  2. **Sequential BFS**: Queue-based Breadth-First Search (`collections.deque`).
  3. **Parallel Partition-and-Merge**: Divides $V$ into $P$ partitions, computes local components in parallel workers, and merges cross-partition edges using **Disjoint Set Union (DSU / Union-Find)**.
- **Interactive Tkinter Visualizer (`visualization.py`)**:
  - **Mouse Graph Drawing**: Click empty canvas space to add nodes; click pair of nodes to toggle edges.
  - **Adjacency Matrix Input**: Paste or type custom matrix strings with real-time validation.
  - **Step-by-Step Animation**: Play, Pause, Step forward, Reset, and Animation Speed slider controls.
  - **Partition & Component Colors**: Color-coded partition rings and distinct component highlights.
- **Automated Benchmarking Suite (`benchmark.py`)**:
  - Evaluates graph sizes ($N = 100, 250, 500, 1000, 2000, 5000$).
  - Repetitive runs ($\ge 10$ repetitions per configuration).
  - Validates 100% component output equivalence across all algorithms.
  - Saves raw (`results/raw_results.csv`) and averaged (`results/average_results.csv`) data.
  - Generates linear execution, log-scale, and speedup plots.

---

## 📂 Project Structure

```text
Connected_Components/
├── algorithms/
│   ├── __init__.py                   # Algorithm package exports
│   ├── dfs.py                        # Sequential DFS & visualizer step generator
│   ├── bfs.py                        # Sequential BFS & visualizer step generator
│   └── parallel_partition_merge.py   # Parallel Partition-and-Merge & step generator
├── graph_generator.py                # Synthetic adjacency matrix generator & parser
├── benchmark.py                      # Benchmarking suite & Matplotlib plot generator
├── visualization.py                  # Interactive Tkinter GUI application
├── utils.py                          # Disjoint Set Union (DSU) & matrix validation
├── results/                          # Benchmark CSVs & plot images
│   ├── raw_results.csv
│   ├── average_results.csv
│   ├── timing_plot.png
│   ├── timing_log_plot.png
│   └── speedup_plot.png
├── report/                           # Detailed analytical report
│   └── report.md
├── requirements.txt                  # Python dependencies
└── README.md                         # Project documentation
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher.
- Standard Tkinter library (included with Python installations).

### Installation

Clone the repository and install required packages:
```bash
git clone https://github.com/SauravPradhanang/Connected_Components_Using_Adj_Matrix.git
cd Connected_Components_Using_Adj_Matrix
pip install -r requirements.txt
```

---

## 💻 Usage

### 1. Launch Interactive GUI Visualizer
To interactively draw graphs, paste matrix inputs, and watch step-by-step animations:
```bash
python visualization.py
```

#### GUI Controls:
- **Canvas Left-Click**: Click empty space to create a new node.
- **Select Two Nodes**: Click Node A then Node B to add or remove an undirected edge.
- **Edit Adjacency Matrix**: Click `Edit Adjacency Matrix` to paste matrix text (e.g. `[[0, 1], [1, 0]]`).
- **Animation Controls**: Use `Play`, `Pause`, `Step`, `Reset`, and the `Speed Slider` to step through traversal steps.

### 2. Run Benchmarks & Generate Plots
To evaluate algorithms across graph sizes up to $N = 5000$ vertices and regenerate CSV files and plots:
```bash
python benchmark.py
```

---

## 📊 Benchmark Results & Evaluation

The benchmark suite logs timing data and generates three plots in the `results/` folder:

| Plot | Description |
| :--- | :--- |
| **`results/timing_plot.png`** | Linear scale comparison of execution time vs vertex count ($N$). |
| **`results/timing_log_plot.png`** | Log-log scale comparison demonstrating complexity trends across orders of magnitude. |
| **`results/speedup_plot.png`** | Parallel speedup factor $S(N) = \frac{T_{\text{seq}}(N)}{T_{\text{parallel}}(N)}$ vs vertex count. |

> [!NOTE]
> Read the complete analytical report in [report/report.md](report/report.md) for theoretical complexity proofs and performance discussion.

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).
