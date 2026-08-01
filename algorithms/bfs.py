"""
Sequential Breadth-First Search (BFS) for Connected Components.
"""

from typing import List, Generator, Dict, Any
from collections import deque
import numpy as np


def bfs_connected_components(adj_matrix: np.ndarray) -> List[List[int]]:
    """
    Finds connected components in an undirected graph represented by an adjacency matrix
    using Breadth-First Search (BFS).

    :param adj_matrix: N x N symmetric binary adjacency matrix
    :return: List of connected components, where each component is a list of vertex indices
    """
    num_vertices = adj_matrix.shape[0]
    visited = [False] * num_vertices
    components = []

    # Pre-extract adjacency list for high performance traversal
    adj_list = [np.nonzero(adj_matrix[i])[0] for i in range(num_vertices)]

    for start_node in range(num_vertices):
        if not visited[start_node]:
            component = []
            queue = deque([start_node])
            visited[start_node] = True

            while queue:
                curr = queue.popleft()
                component.append(curr)

                for nbr in adj_list[curr]:
                    nbr = int(nbr)
                    if not visited[nbr]:
                        visited[nbr] = True
                        queue.append(nbr)

            components.append(component)

    return components


def bfs_connected_components_visualizer_steps(
    adj_matrix: np.ndarray
) -> Generator[Dict[str, Any], None, None]:
    """
    Step-by-step generator for BFS visualization.

    Yields state dictionaries containing:
      - 'current_node': node currently being inspected
      - 'queue': active BFS queue
      - 'visited': set of visited nodes
      - 'current_component': list of nodes in current component
      - 'all_components': list of finished components
      - 'description': human-readable text status
      - 'phase': current algorithm phase ('start', 'exploring', 'done')
    """
    num_vertices = adj_matrix.shape[0]
    visited = set()
    all_components = []

    yield {
        "current_node": None,
        "queue": [],
        "visited": set(visited),
        "current_component": [],
        "all_components": list(all_components),
        "description": "Starting Sequential BFS Connected Components traversal.",
        "phase": "start",
    }

    for start_node in range(num_vertices):
        if start_node not in visited:
            current_component = []
            queue = deque([start_node])
            visited.add(start_node)

            yield {
                "current_node": start_node,
                "queue": list(queue),
                "visited": set(visited),
                "current_component": list(current_component),
                "all_components": [list(c) for c in all_components],
                "description": f"New unvisited node detected: Node {start_node}. Enqueued to Component {len(all_components)+1}.",
                "phase": "exploring",
            }

            while queue:
                curr = queue.popleft()
                current_component.append(curr)

                yield {
                    "current_node": curr,
                    "queue": list(queue),
                    "visited": set(visited),
                    "current_component": list(current_component),
                    "all_components": [list(c) for c in all_components],
                    "description": f"Dequeued Node {curr} and added to Component {len(all_components)+1}.",
                    "phase": "exploring",
                }

                neighbors = np.nonzero(adj_matrix[curr])[0]
                for nbr in neighbors:
                    nbr = int(nbr)
                    if nbr not in visited:
                        visited.add(nbr)
                        queue.append(nbr)
                        yield {
                            "current_node": nbr,
                            "queue": list(queue),
                            "visited": set(visited),
                            "current_component": list(current_component),
                            "all_components": [list(c) for c in all_components],
                            "description": f"Discovered neighbor Node {nbr} from Node {curr}. Enqueued Node {nbr}.",
                            "phase": "exploring",
                        }

            all_components.append(current_component)
            yield {
                "current_node": None,
                "queue": [],
                "visited": set(visited),
                "current_component": [],
                "all_components": [list(c) for c in all_components],
                "description": f"Completed Component {len(all_components)}: {current_component}",
                "phase": "exploring",
            }

    yield {
        "current_node": None,
        "queue": [],
        "visited": set(visited),
        "current_component": [],
        "all_components": [list(c) for c in all_components],
        "description": f"Sequential BFS complete! Total components: {len(all_components)}",
        "phase": "done",
    }
