"""
Benchmarking module for Sequential DFS, Sequential BFS, and Parallel Partition-and-Merge
Connected Components algorithms.
Generates raw and averaged CSV files and performance plots.
"""

import os
import csv
import time
import statistics
from typing import List, Dict, Any, Tuple
import numpy as np
import matplotlib.pyplot as plt

from graph_generator import generate_adjacency_matrix, generate_multi_component_adjacency_matrix
from utils import verify_components_equal
from algorithms import (
    dfs_connected_components,
    bfs_connected_components,
    parallel_partition_merge_cc,
)

# Benchmark Configuration Defaults
DEFAULT_VERTEX_SIZES = [100, 250, 500, 1000, 2000, 5000, 7000, 10000]
DEFAULT_DENSITIES = [0.05]
DEFAULT_NUM_RUNS = 10
DEFAULT_NUM_WORKERS = None  # Set integer (e.g. 4) or None for auto (CPU core count)
RESULTS_DIR = "results"

# Multi-component benchmark defaults
# ~N/10 isolated clusters with dense intra-cluster edges give the parallel
# algorithm clear independent partitions and minimal cross-partition merges.
DEFAULT_MC_INTRA_DENSITY = 0.6   # edge probability inside each cluster


def ensure_results_dir() -> str:
    """Creates the results directory if it does not exist."""
    os.makedirs(RESULTS_DIR, exist_ok=True)
    return RESULTS_DIR


def run_benchmarks(
    vertex_sizes: List[int] = DEFAULT_VERTEX_SIZES,
    densities: List[float] = DEFAULT_DENSITIES,
    num_runs: int = DEFAULT_NUM_RUNS,
    num_workers: int = DEFAULT_NUM_WORKERS
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Executes benchmark matrix evaluations over varying graph sizes and densities.

    :param vertex_sizes: List of vertex counts (N)
    :param densities: List of graph edge densities (p)
    :param num_runs: Number of experiment repetitions per configuration
    :param num_workers: Parallel worker count
    :return: (raw_results, average_results)
    """
    ensure_results_dir()
    raw_results = []
    avg_results = []

    print("==================================================")
    print("STARTING CONNECTED COMPONENTS BENCHMARK SUITE")
    print(f"Vertex Sizes : {vertex_sizes}")
    print(f"Densities    : {densities}")
    print(f"Runs per config: {num_runs}")
    print("==================================================\n")

    for density in densities:
        for N in vertex_sizes:
            print(f"--> Benchmarking N = {N:4d}, density = {density:.2f}...")
            
            algo_timings = {"DFS": [], "BFS": [], "Parallel": []}
            comp_counts = {"DFS": [], "BFS": [], "Parallel": []}

            for run in range(1, num_runs + 1):
                # Generate graph matrix with distinct seed per run
                seed = 1000 * run + N + int(density * 100)
                adj_matrix = generate_adjacency_matrix(N, density, seed=seed)

                # 1. Sequential DFS
                t0 = time.perf_counter()
                c_dfs = dfs_connected_components(adj_matrix)
                t_dfs = time.perf_counter() - t0

                # 2. Sequential BFS
                t0 = time.perf_counter()
                c_bfs = bfs_connected_components(adj_matrix)
                t_bfs = time.perf_counter() - t0

                # 3. Parallel Partition-and-Merge
                t0 = time.perf_counter()
                c_par = parallel_partition_merge_cc(adj_matrix, num_workers=num_workers)
                t_par = time.perf_counter() - t0

                # Sanity check validation across algorithms
                if not (verify_components_equal(c_dfs, c_bfs) and verify_components_equal(c_dfs, c_par)):
                    raise RuntimeError(
                        f"Validation Error! Algorithms produced different component sets for N={N}, run={run}."
                    )

                # Record raw timing data
                for name, t_val, c_val in [("DFS", t_dfs, c_dfs), ("BFS", t_bfs, c_bfs), ("Parallel", t_par, c_par)]:
                    algo_timings[name].append(t_val)
                    comp_counts[name].append(len(c_val))
                    raw_results.append({
                        "run_id": run,
                        "num_vertices": N,
                        "density": density,
                        "algorithm": name,
                        "execution_time_sec": t_val,
                        "num_components": len(c_val),
                    })

            # Calculate averages for current (N, density)
            avg_dfs = statistics.mean(algo_timings["DFS"])
            avg_bfs = statistics.mean(algo_timings["BFS"])
            avg_par = statistics.mean(algo_timings["Parallel"])

            for name in ["DFS", "BFS", "Parallel"]:
                timings = algo_timings[name]
                mean_t = statistics.mean(timings)
                std_t = statistics.stdev(timings) if len(timings) > 1 else 0.0
                min_t = min(timings)
                max_t = max(timings)
                
                speedup_dfs = avg_dfs / mean_t if mean_t > 0 else 1.0
                speedup_bfs = avg_bfs / mean_t if mean_t > 0 else 1.0

                avg_results.append({
                    "num_vertices": N,
                    "density": density,
                    "algorithm": name,
                    "mean_time_sec": mean_t,
                    "std_dev_sec": std_t,
                    "min_time_sec": min_t,
                    "max_time_sec": max_t,
                    "speedup_vs_dfs": speedup_dfs,
                    "speedup_vs_bfs": speedup_bfs,
                    "num_components": int(statistics.mean(comp_counts[name])),
                })

            print(
                f"    [DFS]: {avg_dfs*1000:7.2f} ms | [BFS]: {avg_bfs*1000:7.2f} ms | "
                f"[Parallel]: {avg_par*1000:7.2f} ms | Speedup (vs DFS): {avg_dfs/avg_par:.2f}x"
            )

    return raw_results, avg_results


def run_multi_component_benchmarks(
    vertex_sizes: List[int] = DEFAULT_VERTEX_SIZES,
    intra_density: float = DEFAULT_MC_INTRA_DENSITY,
    num_runs: int = DEFAULT_NUM_RUNS,
    num_workers: int = DEFAULT_NUM_WORKERS
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Benchmark suite using graphs built from many isolated connected components.

    Each graph has ~N/10 small clusters with ``intra_density`` edge probability
    within each cluster and *zero* cross-cluster edges.  This gives the parallel
    algorithm its best-case workload (independent partitions, negligible merge
    overhead) so that speedup over sequential algorithms is clearly visible.

    :param vertex_sizes: List of vertex counts (N)
    :param intra_density: Edge probability inside each cluster
    :param num_runs: Number of repetitions per configuration
    :param num_workers: Parallel worker count
    :return: (raw_results, average_results)
    """
    ensure_results_dir()
    raw_results = []
    avg_results = []

    print("==================================================")
    print("MULTI-COMPONENT BENCHMARK SUITE")
    print(f"Vertex Sizes   : {vertex_sizes}")
    print(f"Intra Density  : {intra_density}")
    print(f"Num Components : ~N/10 (auto)")
    print(f"Runs per config: {num_runs}")
    print("==================================================\n")

    for N in vertex_sizes:
        num_components = max(2, N // 10)
        print(f"--> Benchmarking N = {N:5d}, components = {num_components:4d}, intra_density = {intra_density:.2f}...")

        algo_timings = {"DFS": [], "BFS": [], "Parallel": []}
        comp_counts  = {"DFS": [], "BFS": [], "Parallel": []}

        for run in range(1, num_runs + 1):
            seed = 2000 * run + N + int(intra_density * 100)
            adj_matrix = generate_multi_component_adjacency_matrix(
                N,
                num_components=num_components,
                intra_density=intra_density,
                seed=seed
            )

            # 1. Sequential DFS
            t0 = time.perf_counter()
            c_dfs = dfs_connected_components(adj_matrix)
            t_dfs = time.perf_counter() - t0

            # 2. Sequential BFS
            t0 = time.perf_counter()
            c_bfs = bfs_connected_components(adj_matrix)
            t_bfs = time.perf_counter() - t0

            # 3. Parallel Partition-and-Merge
            t0 = time.perf_counter()
            c_par = parallel_partition_merge_cc(adj_matrix, num_workers=num_workers)
            t_par = time.perf_counter() - t0

            # Sanity check
            if not (verify_components_equal(c_dfs, c_bfs) and verify_components_equal(c_dfs, c_par)):
                raise RuntimeError(
                    f"Validation Error! Algorithms disagree for N={N}, run={run}."
                )

            for name, t_val, c_val in [("DFS", t_dfs, c_dfs), ("BFS", t_bfs, c_bfs), ("Parallel", t_par, c_par)]:
                algo_timings[name].append(t_val)
                comp_counts[name].append(len(c_val))
                raw_results.append({
                    "run_id": run,
                    "num_vertices": N,
                    "num_components": len(c_val),
                    "intra_density": intra_density,
                    "algorithm": name,
                    "execution_time_sec": t_val,
                })

        avg_dfs = statistics.mean(algo_timings["DFS"])
        avg_bfs = statistics.mean(algo_timings["BFS"])
        avg_par = statistics.mean(algo_timings["Parallel"])

        for name in ["DFS", "BFS", "Parallel"]:
            timings = algo_timings[name]
            mean_t = statistics.mean(timings)
            std_t  = statistics.stdev(timings) if len(timings) > 1 else 0.0

            speedup_dfs = avg_dfs / mean_t if mean_t > 0 else 1.0
            speedup_bfs = avg_bfs / mean_t if mean_t > 0 else 1.0

            avg_results.append({
                "num_vertices": N,
                "num_components": int(statistics.mean(comp_counts[name])),
                "intra_density": intra_density,
                "algorithm": name,
                "mean_time_sec": mean_t,
                "std_dev_sec": std_t,
                "min_time_sec": min(timings),
                "max_time_sec": max(timings),
                "speedup_vs_dfs": speedup_dfs,
                "speedup_vs_bfs": speedup_bfs,
            })

        print(
            f"    [DFS]: {avg_dfs*1000:7.2f} ms | [BFS]: {avg_bfs*1000:7.2f} ms | "
            f"[Parallel]: {avg_par*1000:7.2f} ms | Speedup (vs DFS): {avg_dfs/avg_par:.2f}x"
        )

    return raw_results, avg_results


def save_csv_results(
    raw_results: List[Dict[str, Any]],
    avg_results: List[Dict[str, Any]]
) -> Tuple[str, str]:
    """Saves raw and averaged result records to CSV files."""
    ensure_results_dir()
    raw_path = os.path.join(RESULTS_DIR, "raw_results.csv")
    avg_path = os.path.join(RESULTS_DIR, "average_results.csv")

    if raw_results:
        with open(raw_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=raw_results[0].keys())
            writer.writeheader()
            writer.writerows(raw_results)

    if avg_results:
        with open(avg_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=avg_results[0].keys())
            writer.writeheader()
            writer.writerows(avg_results)

    print(f"\nSaved raw results to: {raw_path}")
    print(f"Saved average results to: {avg_path}")
    return raw_path, avg_path


def generate_plots(avg_results: List[Dict[str, Any]]) -> List[str]:
    """
    Generates and saves performance evaluation plots:
      1. timing_plot.png (Linear scale execution time vs vertex count)
      2. timing_log_plot.png (Log scale execution time vs vertex count)
      3. speedup_plot.png (Speedup vs vertex count)
    """
    ensure_results_dir()
    generated_files = []

    # Filter by primary benchmark density (e.g. 0.05 or primary density present)
    densities = sorted(list(set(r["density"] for r in avg_results)))
    primary_density = densities[0] if densities else 0.05

    filtered = [r for r in avg_results if r["density"] == primary_density]

    N_vals = sorted(list(set(r["num_vertices"] for r in filtered)))
    algos = ["DFS", "BFS", "Parallel"]
    styles = {"DFS": ("-o", "#1f77b4"), "BFS": ("-s", "#ff7f0e"), "Parallel": ("-^", "#2ca02c")}

    data_by_algo = {algo: {"N": [], "mean_time": [], "std": [], "speedup": []} for algo in algos}
    for r in filtered:
        algo = r["algorithm"]
        data_by_algo[algo]["N"].append(r["num_vertices"])
        data_by_algo[algo]["mean_time"].append(r["mean_time_sec"])
        data_by_algo[algo]["std"].append(r["std_dev_sec"])
        data_by_algo[algo]["speedup"].append(r["speedup_vs_dfs"])

    # 1. Timing Plot (Linear Scale)
    plt.figure(figsize=(9, 6))
    for algo in algos:
        fmt, color = styles[algo]
        plt.errorbar(
            data_by_algo[algo]["N"],
            data_by_algo[algo]["mean_time"],
            yerr=data_by_algo[algo]["std"],
            fmt=fmt,
            color=color,
            linewidth=2,
            capsize=4,
            label=algo
        )
    plt.title(f"Connected Components Execution Time (Density = {primary_density})", fontsize=13, fontweight="bold")
    plt.xlabel("Number of Vertices (N)", fontsize=11)
    plt.ylabel("Execution Time (seconds)", fontsize=11)
    plt.grid(True, linestyle="--", alpha=0.7)
    plt.legend(fontsize=10)
    plt.tight_layout()
    p1 = os.path.join(RESULTS_DIR, "timing_plot.png")
    plt.savefig(p1, dpi=300)
    plt.close()
    generated_files.append(p1)

    # 2. Timing Plot (Log-Log Scale)
    plt.figure(figsize=(9, 6))
    for algo in algos:
        fmt, color = styles[algo]
        plt.loglog(
            data_by_algo[algo]["N"],
            data_by_algo[algo]["mean_time"],
            fmt,
            color=color,
            linewidth=2,
            label=algo
        )
    plt.title(f"Connected Components Execution Time - Log Scale (Density = {primary_density})", fontsize=13, fontweight="bold")
    plt.xlabel("Number of Vertices (N) [log scale]", fontsize=11)
    plt.ylabel("Execution Time (seconds) [log scale]", fontsize=11)
    plt.grid(True, which="both", linestyle="--", alpha=0.7)
    plt.legend(fontsize=10)
    plt.tight_layout()
    p2 = os.path.join(RESULTS_DIR, "timing_log_plot.png")
    plt.savefig(p2, dpi=300)
    plt.close()
    generated_files.append(p2)

    # 3. Speedup Plot
    plt.figure(figsize=(9, 6))
    par_speedups = data_by_algo["Parallel"]["speedup"]
    plt.plot(
        data_by_algo["Parallel"]["N"],
        par_speedups,
        "-^",
        color="#2ca02c",
        linewidth=2.5,
        markersize=8,
        label="Parallel Partition & Merge Speedup"
    )
    plt.axhline(y=1.0, color="gray", linestyle="--", label="Baseline Sequential (1.0x)")
    plt.title(f"Speedup of Parallel vs Sequential DFS (Density = {primary_density})", fontsize=13, fontweight="bold")
    plt.xlabel("Number of Vertices (N)", fontsize=11)
    plt.ylabel("Speedup Factor (T_seq / T_par)", fontsize=11)
    plt.grid(True, linestyle="--", alpha=0.7)
    plt.legend(fontsize=10)
    plt.tight_layout()
    p3 = os.path.join(RESULTS_DIR, "speedup_plot.png")
    plt.savefig(p3, dpi=300)
    plt.close()
    generated_files.append(p3)

    print(f"Generated benchmark plots: {generated_files}")
    return generated_files


def save_mc_csv_results(
    raw_results: List[Dict[str, Any]],
    avg_results: List[Dict[str, Any]]
) -> Tuple[str, str]:
    """Saves multi-component benchmark results to separate CSV files."""
    ensure_results_dir()
    raw_path = os.path.join(RESULTS_DIR, "mc_raw_results.csv")
    avg_path = os.path.join(RESULTS_DIR, "mc_average_results.csv")

    if raw_results:
        with open(raw_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=raw_results[0].keys())
            writer.writeheader()
            writer.writerows(raw_results)

    if avg_results:
        with open(avg_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=avg_results[0].keys())
            writer.writeheader()
            writer.writerows(avg_results)

    print(f"\nSaved MC raw results to      : {raw_path}")
    print(f"Saved MC average results to  : {avg_path}")
    return raw_path, avg_path


def generate_mc_plots(avg_results: List[Dict[str, Any]]) -> List[str]:
    """
    Generates and saves performance plots for the multi-component benchmark:
      1. mc_timing_plot.png  – linear scale execution time vs vertex count
      2. mc_speedup_plot.png – parallel speedup vs vertex count
    """
    ensure_results_dir()
    generated_files = []

    algos  = ["DFS", "BFS", "Parallel"]
    styles = {"DFS": ("-o", "#1f77b4"), "BFS": ("-s", "#ff7f0e"), "Parallel": ("-^", "#2ca02c")}

    N_vals = sorted(set(r["num_vertices"] for r in avg_results))
    data_by_algo = {a: {"N": [], "mean_time": [], "std": [], "speedup_dfs": []} for a in algos}
    for r in avg_results:
        a = r["algorithm"]
        data_by_algo[a]["N"].append(r["num_vertices"])
        data_by_algo[a]["mean_time"].append(r["mean_time_sec"])
        data_by_algo[a]["std"].append(r["std_dev_sec"])
        data_by_algo[a]["speedup_dfs"].append(r["speedup_vs_dfs"])

    intra_density = avg_results[0]["intra_density"] if avg_results else DEFAULT_MC_INTRA_DENSITY

    # Timing plot
    plt.figure(figsize=(9, 6))
    for algo in algos:
        fmt, color = styles[algo]
        plt.errorbar(
            data_by_algo[algo]["N"],
            data_by_algo[algo]["mean_time"],
            yerr=data_by_algo[algo]["std"],
            fmt=fmt, color=color, linewidth=2, capsize=4, label=algo
        )
    plt.title(
        f"Multi-Component Graph: Execution Time (intra_density={intra_density}, ~N/10 components)",
        fontsize=12, fontweight="bold"
    )
    plt.xlabel("Number of Vertices (N)", fontsize=11)
    plt.ylabel("Execution Time (seconds)", fontsize=11)
    plt.grid(True, linestyle="--", alpha=0.7)
    plt.legend(fontsize=10)
    plt.tight_layout()
    p1 = os.path.join(RESULTS_DIR, "mc_timing_plot.png")
    plt.savefig(p1, dpi=300)
    plt.close()
    generated_files.append(p1)

    # Speedup plot
    plt.figure(figsize=(9, 6))
    plt.plot(
        data_by_algo["Parallel"]["N"],
        data_by_algo["Parallel"]["speedup_dfs"],
        "-^", color="#2ca02c", linewidth=2.5, markersize=8,
        label="Parallel Speedup vs DFS"
    )
    plt.axhline(y=1.0, color="gray", linestyle="--", label="Baseline (1.0x)")
    plt.title(
        f"Parallel Speedup – Multi-Component Graph (intra_density={intra_density}, ~N/10 components)",
        fontsize=12, fontweight="bold"
    )
    plt.xlabel("Number of Vertices (N)", fontsize=11)
    plt.ylabel("Speedup Factor (T_DFS / T_Parallel)", fontsize=11)
    plt.grid(True, linestyle="--", alpha=0.7)
    plt.legend(fontsize=10)
    plt.tight_layout()
    p2 = os.path.join(RESULTS_DIR, "mc_speedup_plot.png")
    plt.savefig(p2, dpi=300)
    plt.close()
    generated_files.append(p2)

    print(f"Generated multi-component plots: {generated_files}")
    return generated_files


if __name__ == "__main__":
    # --- Original (single giant component) benchmark ---
    raw, avg = run_benchmarks()
    save_csv_results(raw, avg)
    generate_plots(avg)

    # --- Multi-component benchmark (favours parallel algorithm) ---
    mc_raw, mc_avg = run_multi_component_benchmarks()
    save_mc_csv_results(mc_raw, mc_avg)
    generate_mc_plots(mc_avg)
