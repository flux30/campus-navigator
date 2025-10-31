"""
BFS and DFS Pathfinding Algorithms
Intelligent Campus Assistant - AI Project
"""

from collections import deque
from typing import Dict, List, Tuple, Set


def bfs(graph: Dict, start: str, goal: str) -> List[str]:
    """
    Breadth-First Search (BFS) pathfinding algorithm
    
    BFS explores nodes level by level, guaranteeing the shortest path
    in terms of number of edges (hops), but does not consider edge weights.
    
    Args:
        graph: Dictionary containing 'nodes' and 'edges'
        start: Starting location name
        goal: Destination location name
    
    Returns:
        List of node names representing the path from start to goal
        Returns empty list if no path exists
    """
    
    nodes = graph['nodes']
    edges = graph['edges']
    
    # Validate inputs
    if start not in nodes or goal not in nodes:
        return []
    
    if start == goal:
        return [start]
    
    # Initialize queue with starting position and path
    queue = deque([(start, [start])])
    visited = {start}
    
    while queue:
        current, path = queue.popleft()
        
        # Get all neighbors
        neighbors = get_neighbors(current, edges)
        
        for neighbor, _ in neighbors:
            if neighbor in visited:
                continue
            
            # Create new path including this neighbor
            new_path = path + [neighbor]
            
            # Check if goal reached
            if neighbor == goal:
                return new_path
            
            # Mark as visited and add to queue
            visited.add(neighbor)
            queue.append((neighbor, new_path))
    
    # No path found
    return []


def dfs(graph: Dict, start: str, goal: str) -> List[str]:
    """
    Depth-First Search (DFS) pathfinding algorithm
    
    DFS explores as far as possible along each branch before backtracking.
    Does not guarantee the shortest path, but can be faster for finding
    any path in dense graphs.
    
    Args:
        graph: Dictionary containing 'nodes' and 'edges'
        start: Starting location name
        goal: Destination location name
    
    Returns:
        List of node names representing a path from start to goal
        Returns empty list if no path exists
    """
    
    nodes = graph['nodes']
    edges = graph['edges']
    
    # Validate inputs
    if start not in nodes or goal not in nodes:
        return []
    
    if start == goal:
        return [start]
    
    # Initialize stack with starting position and path
    stack = [(start, [start])]
    visited = set()
    
    while stack:
        current, path = stack.pop()
        
        # Skip if already visited
        if current in visited:
            continue
        
        visited.add(current)
        
        # Check if goal reached
        if current == goal:
            return path
        
        # Get all neighbors and add to stack (in reverse for consistent ordering)
        neighbors = get_neighbors(current, edges)
        
        for neighbor, _ in reversed(neighbors):
            if neighbor not in visited:
                new_path = path + [neighbor]
                stack.append((neighbor, new_path))
    
    # No path found
    return []


def dfs_recursive(graph: Dict, start: str, goal: str) -> List[str]:
    """
    Recursive implementation of Depth-First Search
    
    Alternative DFS implementation using recursion instead of explicit stack.
    Useful for understanding the algorithm conceptually.
    
    Args:
        graph: Dictionary containing 'nodes' and 'edges'
        start: Starting location name
        goal: Destination location name
    
    Returns:
        List of node names representing a path from start to goal
        Returns empty list if no path exists
    """
    
    nodes = graph['nodes']
    edges = graph['edges']
    
    # Validate inputs
    if start not in nodes or goal not in nodes:
        return []
    
    visited = set()
    
    def dfs_helper(current: str, path: List[str]) -> List[str]:
        """
        Recursive helper function for DFS
        
        Args:
            current: Current node being explored
            path: Path taken to reach current node
        
        Returns:
            Complete path if goal found, empty list otherwise
        """
        if current == goal:
            return path
        
        visited.add(current)
        
        neighbors = get_neighbors(current, edges)
        
        for neighbor, _ in neighbors:
            if neighbor not in visited:
                result = dfs_helper(neighbor, path + [neighbor])
                if result:  # Path found
                    return result
        
        return []  # No path found in this branch
    
    return dfs_helper(start, [start])


def get_neighbors(node: str, edges: List) -> List[Tuple[str, float]]:
    """
    Get neighboring nodes with their edge weights
    
    Args:
        node: Current node position
        edges: List of [from, to, weight] edges (bidirectional)
    
    Returns:
        List of (neighbor_name, distance) tuples
    """
    neighbors = []
    for edge in edges:
        if edge[0] == node:
            neighbors.append((edge[1], edge[2]))
        elif edge[1] == node:
            neighbors.append((edge[0], edge[2]))
    return neighbors


def calculate_path_cost(path: List[str], edges: List) -> float:
    """
    Calculate total cost of a path considering edge weights
    
    Args:
        path: List of node names in order
        edges: List of all edges with weights
    
    Returns:
        Total cost (sum of edge weights) along the path
    """
    if len(path) < 2:
        return 0.0
    
    total_cost = 0.0
    
    for i in range(len(path) - 1):
        from_node = path[i]
        to_node = path[i + 1]
        
        # Find edge weight
        for edge in edges:
            if (edge[0] == from_node and edge[1] == to_node) or \
               (edge[1] == from_node and edge[0] == to_node):
                total_cost += edge[2]
                break
    
    return total_cost


def compare_algorithms(graph: Dict, start: str, goal: str) -> Dict:
    """
    Compare BFS and DFS performance for a given path query
    
    Args:
        graph: Dictionary containing 'nodes' and 'edges'
        start: Starting location name
        goal: Destination location name
    
    Returns:
        Dictionary with comparison metrics for both algorithms
    """
    
    edges = graph['edges']
    
    # Run BFS
    bfs_path = bfs(graph, start, goal)
    bfs_cost = calculate_path_cost(bfs_path, edges) if bfs_path else float('inf')
    
    # Run DFS
    dfs_path = dfs(graph, start, goal)
    dfs_cost = calculate_path_cost(dfs_path, edges) if dfs_path else float('inf')
    
    return {
        'bfs': {
            'path': bfs_path,
            'hops': len(bfs_path) - 1 if bfs_path else 0,
            'cost': bfs_cost,
            'found': len(bfs_path) > 0
        },
        'dfs': {
            'path': dfs_path,
            'hops': len(dfs_path) - 1 if dfs_path else 0,
            'cost': dfs_cost,
            'found': len(dfs_path) > 0
        },
        'comparison': {
            'bfs_shorter_hops': len(bfs_path) < len(dfs_path) if bfs_path and dfs_path else None,
            'bfs_lower_cost': bfs_cost < dfs_cost if bfs_path and dfs_path else None
        }
    }
