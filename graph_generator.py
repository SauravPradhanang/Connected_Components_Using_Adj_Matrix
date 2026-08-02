"""
Graph generator utility for generating synthetic adjacency matrices of varying size and density.
"""

from typing import Optional, Union, List
import numpy as np
from utils import validate_adjacency_matrix
import math


def generate_adjacency_matrix(
    num_vertices: int,
    density: float = 0.1,
    seed: Optional[int] = None
) -> np.ndarray:
    """
    Generates a random symmetric adjacency matrix for an undirected graph.

    :param num_vertices: Number of vertices (N >= 1)
    :param density: Edge probability p in range [0.0, 1.0]
    :param seed: Random seed for reproducibility
    :return: N x N NumPy ndarray containing 0s and 1s with 0 main diagonal
    """
    if num_vertices < 1:
        raise ValueError(f"Number of vertices must be >= 1. Got {num_vertices}")
    if not (0.0 <= density <= 1.0):
        raise ValueError(f"Density must be between 0.0 and 1.0. Got {density}")

    rng = np.random.default_rng(seed)
    
    # Generate upper triangular matrix (excluding main diagonal)
    triu = (rng.random((num_vertices, num_vertices), dtype=np.float32) < density).astype(np.int8)
    np.fill_diagonal(triu, 0)
    triu = np.triu(triu, k=1)
    
    # Symmetric adjacency matrix
    adj_matrix = triu + triu.T
    return adj_matrix


def generate_multi_component_adjacency_matrix(
    num_vertices: int,
    num_components: Optional[int] = None,
    intra_density: float = 0.6,
    seed: Optional[int] = None
) -> np.ndarray:
    """
    Generates a random adjacency matrix whose graph contains many small,
    isolated connected components. Vertices are divided into ``num_components``
    clusters; edges exist only *within* each cluster (with probability
    ``intra_density``), so there are zero cross-cluster edges.

    This distribution gives the parallel partition-and-merge algorithm its
    best-case workload: each worker handles independent sub-problems, and the
    merge phase requires almost no DSU unions across partition boundaries.

    :param num_vertices: Total number of vertices (N >= 1)
    :param num_components: Desired number of isolated components.  Defaults to
        ``max(2, N // 10)`` so that component count grows with graph size.
    :param intra_density: Edge probability *within* each cluster [0.0, 1.0]
    :param seed: Random seed for reproducibility
    :return: N x N symmetric binary adjacency matrix (dtype int8)
    """
    if num_vertices < 1:
        raise ValueError(f"Number of vertices must be >= 1. Got {num_vertices}")
    if not (0.0 <= intra_density <= 1.0):
        raise ValueError(f"intra_density must be in [0.0, 1.0]. Got {intra_density}")

    if num_components is None:
        # Target ~N/10 components; at least 2, at most N
        num_components = max(2, num_vertices // 10)
    num_components = min(num_components, num_vertices)

    rng = np.random.default_rng(seed)
    adj_matrix = np.zeros((num_vertices, num_vertices), dtype=np.int8)

    # Assign vertices to components as evenly as possible
    # (numpy array_split handles unequal sizes gracefully)
    indices = np.arange(num_vertices)
    clusters = np.array_split(indices, num_components)

    for cluster in clusters:
        if len(cluster) < 2:
            continue  # singleton — no edges possible
        size = len(cluster)
        # Build upper-triangular intra-cluster edges
        triu = (rng.random((size, size), dtype=np.float32) < intra_density).astype(np.int8)
        np.fill_diagonal(triu, 0)
        triu = np.triu(triu, k=1)
        block = triu + triu.T

        # If the cluster turned out to be entirely disconnected (all zeros),
        # force at least one spanning edge so the cluster stays as one component
        if size >= 2 and block.sum() == 0:
            # Connect cluster into a simple path
            for k in range(size - 1):
                block[k, k + 1] = 1
                block[k + 1, k] = 1

        # Write block into global matrix
        ix = np.ix_(cluster, cluster)
        adj_matrix[ix] = block

    return adj_matrix


def matrix_to_string(adj_matrix: np.ndarray) -> str:
    """Formats an adjacency matrix into a human-readable text string."""
    return "\n".join(" ".join(map(str, row)) for row in adj_matrix)


def parse_matrix_from_string(text: str) -> np.ndarray:
    """
    Parses a string input (e.g. Python list, space-separated or comma-separated rows)
    into a validated 2D numpy adjacency matrix.
    """
    text = text.strip()
    if not text:
        raise ValueError("Matrix input text is empty.")

    # Try evaluating as Python literal (e.g. [[0, 1], [1, 0]])
    try:
        import ast
        parsed = ast.literal_eval(text)
        if isinstance(parsed, list):
            return validate_adjacency_matrix(parsed)
    except Exception:
        pass

    # Clean lines and parse row by row
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    matrix = []
    for line in lines:
        # Replace commas/brackets if any
        cleaned = line.replace("[", "").replace("]", "").replace(",", " ")
        tokens = cleaned.split()
        if not tokens:
            continue
        row = [int(t) for t in tokens]
        matrix.append(row)

    return validate_adjacency_matrix(matrix)
