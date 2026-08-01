"""
Sequential Depth-First Search (DFS) for Connected Components.
"""

from typing import List, Generator, Dict, Any
import numpy as np


def dfs_connected_components(adj_matrix: np.ndarray) -> List[List[int]]:
    """
    Finds connected components in an undirected graph represented by an adjacency matrix
    using Depth-First Search (DFS).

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
            stack = [start_node]
            visited[start_node] = True

            while stack:
                curr = stack.pop()
                component.append(curr)

                for nbr in adj_list[curr]:
                    nbr = int(nbr)
                    if not visited[nbr]:
                        visited[nbr] = True
                        stack.append(nbr)

            components.append(component)

    return components


def dfs_connected_components_visualizer_steps(
    adj_matrix: np.ndarray
) -> Generator[Dict[str, Any], None, None]:
    """
    Step-by-step generator for DFS visualization.

    Yields state dictionaries containing:
      - 'current_node': node currently being inspected
      - 'stack': active DFS stack
      - 'visited': set of visited nodes
      - 'current_component': list of nodes in current component
      - 'all_components': list of finished components
      - 'description': human-readable text status
      - 'phase': current algorithm phase ('start', 'exploring', 'backtrack', 'done')
    """
    num_vertices = adj_matrix.shape[0]
    visited = set()
    all_components = []

    yield {
        "current_node": None,
        "stack": [],
        "visited": set(visited),
        "current_component": [],
        "all_components": list(all_components),
        "description": "Starting Sequential DFS Connected Components traversal.",
        "phase": "start",
    }

    for start_node in range(num_vertices):
        if start_node not in visited:
            current_component = []
            stack = [start_node]
            visited.add(start_node)

            yield {
                "current_node": start_node,
                "stack": list(stack),
                "visited": set(visited),
                "current_component": list(current_component),
                "all_components": [list(c) for c in all_components],
                "description": f"New unvisited node detected: Node {start_node}. Starting new Component {len(all_components)+1}.",
                "phase": "exploring",
            }

            while stack:
                curr = stack.pop()
                current_component.append(curr)

                yield {
                    "current_node": curr,
                    "stack": list(stack),
                    "visited": set(visited),
                    "current_component": list(current_component),
                    "all_components": [list(c) for c in all_components],
                    "description": f"Popped Node {curr} from stack and added to Component {len(all_components)+1}.",
                    "phase": "exploring",
                }

                neighbors = np.nonzero(adj_matrix[curr])[0]
                for nbr in neighbors:
                    nbr = int(nbr)
                    if nbr not in visited:
                        visited.add(nbr)
                        stack.append(nbr)
                        yield {
                            "current_node": nbr,
                            "stack": list(stack),
                            "visited": set(visited),
                            "current_component": list(current_component),
                            "all_components": [list(c) for c in all_components],
                            "description": f"Found neighbor Node {nbr} from Node {curr}. Pushed Node {nbr} onto stack.",
                            "phase": "exploring",
                        }

            all_components.append(current_component)
            yield {
                "current_node": None,
                "stack": [],
                "visited": set(visited),
                "current_component": [],
                "all_components": [list(c) for c in all_components],
                "description": f"Completed Component {len(all_components)}: {current_component}",
                "phase": "exploring",
            }

    yield {
        "current_node": None,
        "stack": [],
        "visited": set(visited),
        "current_component": [],
        "all_components": [list(c) for c in all_components],
        "description": f"Sequential DFS complete! Total components: {len(all_components)}",
        "phase": "done",
    }
