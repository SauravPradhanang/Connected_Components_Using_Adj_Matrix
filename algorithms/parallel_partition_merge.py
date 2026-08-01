"""
Parallel Partition-and-Merge Connected Components algorithm.
"""

from typing import List, Generator, Dict, Any, Tuple
import os
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np
from utils import DisjointSet


def _compute_local_partition_cc(args: Tuple[int, int, np.ndarray]) -> List[List[int]]:
    """
    Top-level target function for parallel process execution.
    Computes local connected components for a partition given by start_idx to end_idx.
    """
    start_idx, end_idx, sub_matrix = args
    n_local = end_idx - start_idx
    if n_local <= 0:
        return []

    visited = [False] * n_local
    local_components = []
    adj_list = [np.nonzero(sub_matrix[i])[0] for i in range(n_local)]

    for i in range(n_local):
        if not visited[i]:
            comp = []
            stack = [i]
            visited[i] = True
            while stack:
                curr = stack.pop()
                comp.append(curr + start_idx)  # Map to global vertex index

                for nbr in adj_list[curr]:
                    nbr = int(nbr)
                    if not visited[nbr]:
                        visited[nbr] = True
                        stack.append(nbr)
            local_components.append(comp)

    return local_components


def parallel_partition_merge_cc(
    adj_matrix: np.ndarray,
    num_workers: int = None
) -> List[List[int]]:
    """
    Parallel Partition-and-Merge algorithm for Connected Components.

    1. Partition Phase: Divide vertices into P partitions. Run local CC in parallel.
    2. Merge Phase: Use Disjoint Set Union (DSU) to combine local components and
       process cross-partition edges.

    :param adj_matrix: N x N symmetric binary adjacency matrix
    :param num_workers: Number of parallel processes/workers (default: os.cpu_count())
    :return: List of global connected components
    """
    num_vertices = adj_matrix.shape[0]
    if num_vertices == 0:
        return []

    if num_workers is None:
        num_workers = max(1, os.cpu_count() or 4)

    # Cap workers at num_vertices if N is small
    num_workers = min(num_workers, num_vertices)

    # 1. Divide vertices into P partitions
    partition_size = (num_vertices + num_workers - 1) // num_workers
    tasks = []
    partition_bounds = []

    for p in range(num_workers):
        start_idx = p * partition_size
        end_idx = min(num_vertices, (p + 1) * partition_size)
        if start_idx < end_idx:
            sub_matrix = adj_matrix[start_idx:end_idx, start_idx:end_idx]
            tasks.append((start_idx, end_idx, sub_matrix))
            partition_bounds.append((start_idx, end_idx))

    # Run partition phase in parallel
    if num_vertices >= 250 and num_workers > 1:
        with ThreadPoolExecutor(max_workers=num_workers) as executor:
            local_results = list(executor.map(_compute_local_partition_cc, tasks))
    else:
        local_results = [_compute_local_partition_cc(t) for t in tasks]

    # 2. Merge Phase using DSU
    dsu = DisjointSet(num_vertices)

    # Unite intra-partition components
    for partition_comps in local_results:
        for comp in partition_comps:
            root = comp[0]
            for node in comp[1:]:
                dsu.union(root, node)

    # Check cross-partition edges
    num_parts = len(partition_bounds)
    for i in range(num_parts):
        start_i, end_i = partition_bounds[i]
        for j in range(i + 1, num_parts):
            start_j, end_j = partition_bounds[j]
            # Extract submatrix of edges connecting partition i and partition j
            cross_sub = adj_matrix[start_i:end_i, start_j:end_j]
            rows, cols = np.nonzero(cross_sub)
            for r, c in zip(rows, cols):
                u = start_i + int(r)
                v = start_j + int(c)
                dsu.union(u, v)

    return dsu.get_components()


def parallel_partition_merge_visualizer_steps(
    adj_matrix: np.ndarray,
    num_workers: int = 2
) -> Generator[Dict[str, Any], None, None]:
    """
    Step-by-step generator for Parallel Partition-and-Merge visualizer animation.

    Yields state dictionaries containing:
      - 'partition_map': Dict mapping vertex -> partition_id
      - 'local_components': Dict mapping partition_id -> list of local component lists
      - 'dsu': DisjointSet state or components
      - 'active_edge': tuple (u, v) currently being merged or None
      - 'phase': ('partition', 'local_cc', 'merge_intra', 'merge_inter', 'done')
      - 'description': status string
    """
    num_vertices = adj_matrix.shape[0]
    num_workers = max(1, min(num_workers, num_vertices))
    partition_size = (num_vertices + num_workers - 1) // num_workers

    partition_bounds = []
    partition_map = {}
    for p in range(num_workers):
        start_idx = p * partition_size
        end_idx = min(num_vertices, (p + 1) * partition_size)
        if start_idx < end_idx:
            partition_bounds.append((start_idx, end_idx))
            for v in range(start_idx, end_idx):
                partition_map[v] = p

    yield {
        "partition_map": dict(partition_map),
        "local_components": {},
        "all_components": [],
        "active_nodes": [],
        "active_edge": None,
        "phase": "partition",
        "description": f"Phase 1: Divided graph into {len(partition_bounds)} partitions across parallel workers.",
    }

    # Compute local components
    local_components = {}
    tasks = []
    for p, (start_idx, end_idx) in enumerate(partition_bounds):
        sub = adj_matrix[start_idx:end_idx, start_idx:end_idx]
        comps = _compute_local_partition_cc((start_idx, end_idx, sub))
        local_components[p] = comps

        yield {
            "partition_map": dict(partition_map),
            "local_components": {k: list(v) for k, v in local_components.items()},
            "all_components": [],
            "active_nodes": list(range(start_idx, end_idx)),
            "active_edge": None,
            "phase": "local_cc",
            "description": f"Phase 1: Worker {p+1} finished local CC on Partition {p+1} (vertices {start_idx}..{end_idx-1}). Found {len(comps)} local components.",
        }

    # Initialize DSU for Merge Phase
    dsu = DisjointSet(num_vertices)

    yield {
        "partition_map": dict(partition_map),
        "local_components": {k: list(v) for k, v in local_components.items()},
        "all_components": dsu.get_components(),
        "active_nodes": [],
        "active_edge": None,
        "phase": "merge_intra",
        "description": "Phase 2: Initializing Merge Phase (DSU). Uniting intra-partition local components.",
    }

    for p, comps in local_components.items():
        for comp in comps:
            root = comp[0]
            for node in comp[1:]:
                dsu.union(root, node)
                yield {
                    "partition_map": dict(partition_map),
                    "local_components": {k: list(v) for k, v in local_components.items()},
                    "all_components": dsu.get_components(),
                    "active_nodes": [root, node],
                    "active_edge": (root, node),
                    "phase": "merge_intra",
                    "description": f"Merging intra-partition vertices {root} and {node} in Partition {p+1}.",
                }

    yield {
        "partition_map": dict(partition_map),
        "local_components": {k: list(v) for k, v in local_components.items()},
        "all_components": dsu.get_components(),
        "active_nodes": [],
        "active_edge": None,
        "phase": "merge_inter",
        "description": "Phase 2: Checking cross-partition edges between distinct partitions.",
    }

    num_parts = len(partition_bounds)
    for i in range(num_parts):
        start_i, end_i = partition_bounds[i]
        for j in range(i + 1, num_parts):
            start_j, end_j = partition_bounds[j]
            cross_sub = adj_matrix[start_i:end_i, start_j:end_j]
            rows, cols = np.nonzero(cross_sub)
            for r, c in zip(rows, cols):
                u = start_i + int(r)
                v = start_j + int(c)
                merged = dsu.union(u, v)
                if merged:
                    yield {
                        "partition_map": dict(partition_map),
                        "local_components": {k: list(v) for k, v in local_components.items()},
                        "all_components": dsu.get_components(),
                        "active_nodes": [u, v],
                        "active_edge": (u, v),
                        "phase": "merge_inter",
                        "description": f"Cross-partition edge detected between Node {u} (Part {i+1}) and Node {v} (Part {j+1}). Merged components!",
                    }

    yield {
        "partition_map": dict(partition_map),
        "local_components": {k: list(v) for k, v in local_components.items()},
        "all_components": dsu.get_components(),
        "active_nodes": [],
        "active_edge": None,
        "phase": "done",
        "description": f"Parallel Partition-and-Merge complete! Total components: {len(dsu.get_components())}",
    }
