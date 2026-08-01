# Project Prompt: Sequential vs Parallel Connected Components

## Objective

Create a Python project that compares sequential and parallel algorithms
for finding connected components in an undirected graph represented
using an adjacency matrix.

## Part 1: Performance Comparison

### Algorithms

Implement:

**Sequential** 1. DFS-based Connected Components 2. BFS-based Connected
Components

**Parallel** 1. Parallel Partition-and-Merge Connected Components
algorithm

### Requirements

-   Use adjacency matrix as the primary graph representation.
-   Generate graphs of varying sizes (e.g. 100, 250, 500, 1000, 2000,
    5000 vertices).
-   Support configurable graph density.
-   Ensure every algorithm produces identical connected components.
-   Run each experiment at least 10 times and compute average execution
    time.
-   Save raw and averaged results to CSV.

### Performance Evaluation

Produce: - Execution time table. - Average execution time. - Speedup
(parallel vs sequential). - Efficiency (optional). - Line graph
comparing execution time. - Log-scale graph if appropriate. -
Theoretical time-complexity comparison and discussion.

### Report Outputs

Save:

    results/
        raw_results.csv
        average_results.csv
        timing_plot.png
        timing_log_plot.png
        speedup_plot.png

The report should include methodology, hardware specifications,
observations, limitations, and conclusion.

------------------------------------------------------------------------

## Part 2: Interactive Visualization

Create a separate Tkinter or Pygame application.

### Input Methods

#### A. Draw Graph

-   Add vertices with mouse click.
-   Connect vertices by selecting two nodes.
-   Delete/reset graph.
-   Run selected algorithm.

#### B. Adjacency Matrix

-   Paste or type adjacency matrix.
-   Validate input.
-   Generate graph automatically.

### Visualization

Support: - Sequential DFS - Sequential BFS - Parallel
Partition-and-Merge

Show: - Current node(s) - Visited nodes - Current connected component -
Parallel partitions using different colors - Merge phase animation -
Final connected components

Include: - Play - Pause - Step - Reset - Animation speed slider

Display: - Number of connected components - Execution time - Algorithm
name

------------------------------------------------------------------------

## Suggested Structure

``` text
project/
│
├── algorithms/
│   ├── dfs.py
│   ├── bfs.py
│   └── parallel_partition_merge.py
├── benchmark.py
├── graph_generator.py
├── visualization.py
├── utils.py
├── results/
└── report/
```

## Code Quality

-   Modular design
-   Type hints
-   Docstrings
-   Error handling
-   Reproducible experiments
-   Clear comments where necessary
