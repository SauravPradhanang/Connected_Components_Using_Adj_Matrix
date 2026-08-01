"""
Graph generator utility for generating synthetic adjacency matrices of varying size and density.
"""

from typing import Optional, Union, List
import numpy as np
from utils import validate_adjacency_matrix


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
    triu = rng.random((num_vertices, num_vertices)) < density
    np.fill_diagonal(triu, False)
    triu = np.triu(triu, k=1).astype(int)
    
    # Symmetric adjacency matrix
    adj_matrix = triu + triu.T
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
