"""
Utility functions and data structures for Connected Components project.
Includes Disjoint Set Union (DSU), matrix validation, and result verification.
"""

from typing import List, Tuple, Union, Any
import numpy as np


class DisjointSet:
    """
    Disjoint Set Union (DSU / Union-Find) data structure with
    path compression and union by rank.
    """

    def __init__(self, size: int) -> None:
        self.parent: List[int] = list(range(size))
        self.rank: List[int] = [0] * size
        self.num_sets: int = size

    def find(self, i: int) -> int:
        """Find root of representative element with path compression."""
        if self.parent[i] == i:
            return i
        self.parent[i] = self.find(self.parent[i])
        return self.parent[i]

    def union(self, i: int, j: int) -> bool:
        """
        Unite sets containing elements i and j using union by rank.
        Returns True if a merge occurred, False if they were already in the same set.
        """
        root_i = self.find(i)
        root_j = self.find(j)

        if root_i != root_j:
            if self.rank[root_i] < self.rank[root_j]:
                root_i, root_j = root_j, root_i
            self.parent[root_j] = root_i
            if self.rank[root_i] == self.rank[root_j]:
                self.rank[root_i] += 1
            self.num_sets -= 1
            return True
        return False

    def get_components(self) -> List[List[int]]:
        """Extract components grouped by root representative."""
        comp_map = {}
        for node in range(len(self.parent)):
            root = self.find(node)
            if root not in comp_map:
                comp_map[root] = []
            comp_map[root].append(node)
        return [sorted(members) for members in comp_map.values()]


def validate_adjacency_matrix(adj_matrix: Union[np.ndarray, List[List[int]]]) -> np.ndarray:
    """
    Validates and returns a numpy 2D square symmetric matrix with binary entries.
    Raises ValueError if matrix format or constraints are violated.
    """
    arr = np.array(adj_matrix, dtype=int)
    if arr.ndim != 2:
        raise ValueError(f"Adjacency matrix must be 2-dimensional. Got shape: {arr.shape}")
    
    rows, cols = arr.shape
    if rows != cols:
        raise ValueError(f"Adjacency matrix must be square (N x N). Got shape: {rows}x{cols}")
    
    if rows == 0:
        raise ValueError("Adjacency matrix cannot be empty.")
        
    if not np.array_equal(arr, arr.T):
        raise ValueError("Adjacency matrix must be symmetric for undirected graph.")
        
    if np.any(np.diag(arr) != 0):
        raise ValueError("Adjacency matrix main diagonal must contain zeros (no self-loops).")
        
    if not np.all((arr == 0) | (arr == 1)):
        raise ValueError("Adjacency matrix elements must be binary (0 or 1).")

    return arr


def canonicalize_components(components: List[List[int]]) -> List[List[int]]:
    """
    Sorts elements within each component and sorts components lexicographically
    so component outputs can be compared deterministically.
    """
    sorted_comps = [sorted(comp) for comp in components if comp]
    sorted_comps.sort(key=lambda c: (c[0], len(c)))
    return sorted_comps


def verify_components_equal(comp1: List[List[int]], comp2: List[List[int]]) -> bool:
    """
    Checks whether two connected component outputs represent identical graph partition sets.
    """
    return canonicalize_components(comp1) == canonicalize_components(comp2)
