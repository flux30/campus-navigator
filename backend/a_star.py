"""
A* Pathfinding Algorithm with Dynamic Cost Adjustment
Intelligent Campus Assistant - AI Project
"""

import heapq
from typing import Dict, List, Tuple, Optional
from math import sqrt


class Node:
    """
    Node structure for A* pathfinding algorithm
    
    Attributes:
        position: String identifier of the node location
        g: Cost from start node to current node
        h: Heuristic estimate from current node to goal
        f: Total cost (g + h)
        parent: Reference to parent node for path reconstruction
    """
    
    def __init__(self, position: str, g: float = float('inf'), 
                 h: float = 0.0, parent: Optional['Node'] = None):
        self.position = position
        self.g = g
        self.h = h
        self.f = g + h
        self.parent = parent
    
    def __lt__(self, other):
        """Compare nodes based on f-score for priority queue"""
        return self.f < other.f
    
    def __repr__(self):
        return f"Node({self.position}, f={self.f:.2f})"


def euclidean_distance(pos1: Tuple[float, float], pos2: Tuple[float, float]) -> float:
    """
    Calculate Euclidean distance between two points (admissible heuristic)
    
    Args:
        pos1: (x, y) coordinates of first point
        pos2: (x, y) coordinates of second point
    
    Returns:
        Straight-line distance between the two points
    """
    return sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)


def a_star(graph: Dict, start: str, goal: str, factors: Dict) -> Tuple[List[str], float, Dict]:
    """
    A* pathfinding algorithm with dynamic cost adjustment
    
    The algorithm finds the optimal path considering:
    - Base distance between nodes
    - Crowd density at each location
    - Active events causing congestion
    - Weather conditions affecting travel time
    
    Args:
        graph: Dictionary containing 'nodes' (positions) and 'edges' (connections)
        start: Starting location name
        goal: Destination location name
        factors: Dynamic factors including crowd, events, weather
    
    Returns:
        Tuple containing:
        - path: List of node names from start to goal
        - total_cost: Final path cost considering all factors
        - reasoning_data: Dictionary with decision-making information
    """
    
    nodes = graph['nodes']
    edges = graph['edges']
    
    # Validate start and goal
    if start not in nodes or goal not in nodes:
        return [], float('inf'), {'error': 'Invalid start or goal location'}
    
    if start == goal:
        return [start], 0.0, {'message': 'Already at destination'}
    
    # Initialize data structures
    open_list = []  # Priority queue of nodes to explore
    closed_set = set()  # Set of already explored nodes
    all_nodes = {}  # Dictionary to track all node objects
    
    # Create start node
    start_h = euclidean_distance(nodes[start], nodes[goal])
    start_node = Node(start, g=0.0, h=start_h)
    heapq.heappush(open_list, start_node)
    all_nodes[start] = start_node
    
    # Reasoning tracking
    reasoning_data = {
        'avoided_nodes': [],
        'cost_breakdown': {},
        'factors_applied': {},
        'nodes_explored': 0,
        'path_changes': []
    }
    
    # A* main loop
    while open_list:
        # Get node with lowest f-score
        current = heapq.heappop(open_list)
        reasoning_data['nodes_explored'] += 1
        
        # Goal reached - reconstruct path
        if current.position == goal:
            path = []
            total_cost = current.g
            node = current
            
            # Reconstruct path from goal to start
            while node:
                path.append(node.position)
                node = node.parent
            path.reverse()
            
            # Calculate detailed cost breakdown for each edge
            for i in range(len(path) - 1):
                edge_cost = get_edge_cost(
                    path[i], 
                    path[i+1], 
                    edges, 
                    factors, 
                    reasoning_data
                )
                reasoning_data['cost_breakdown'][f"{path[i]} → {path[i+1]}"] = {
                    'cost': round(edge_cost, 2),
                    'factors': get_edge_factors(path[i], path[i+1], factors)
                }
            
            return path, total_cost, reasoning_data
        
        # Skip if already explored
        if current.position in closed_set:
            continue
        
        closed_set.add(current.position)
        
        # Explore neighbors
        neighbors = get_neighbors(current.position, edges)
        
        for neighbor_pos, base_distance in neighbors:
            if neighbor_pos in closed_set:
                continue
            
            # Apply dynamic factors to calculate adjusted cost
            crowd_factor = factors['crowd'].get(neighbor_pos, 1.0)
            weather_mult = factors.get('weather_multiplier', 1.0)
            
            # Event penalty
            event_penalty = 0.0
            if neighbor_pos in factors.get('event_nodes', []):
                event_penalty = factors.get('event_penalty', 0.0)
            
            # Calculate adjusted edge cost
            adjusted_cost = base_distance * crowd_factor * weather_mult * (1.0 + event_penalty)
            
            # Track high-impact factors for reasoning
            if crowd_factor > 1.2 or event_penalty > 0:
                reasoning_data['avoided_nodes'].append({
                    'node': neighbor_pos,
                    'crowd_factor': crowd_factor,
                    'has_event': event_penalty > 0,
                    'total_multiplier': crowd_factor * (1.0 + event_penalty)
                })
            
            # Calculate new costs
            new_g = current.g + adjusted_cost
            new_h = euclidean_distance(nodes[neighbor_pos], nodes[goal])
            
            # Update or create neighbor node
            if neighbor_pos not in all_nodes or new_g < all_nodes[neighbor_pos].g:
                neighbor_node = Node(neighbor_pos, new_g, new_h, current)
                all_nodes[neighbor_pos] = neighbor_node
                heapq.heappush(open_list, neighbor_node)
                
                # Track path improvements
                if neighbor_pos in all_nodes:
                    reasoning_data['path_changes'].append({
                        'node': neighbor_pos,
                        'old_cost': all_nodes[neighbor_pos].g,
                        'new_cost': new_g
                    })
    
    # No path found
    return [], float('inf'), {'error': 'No path exists between start and goal'}


def get_neighbors(node: str, edges: List) -> List[Tuple[str, float]]:
    """
    Get neighboring nodes with their edge weights
    
    Args:
        node: Current node position
        edges: List of [from, to, weight] edges
    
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


def get_edge_cost(from_node: str, to_node: str, edges: List, 
                  factors: Dict, reasoning: Dict) -> float:
    """
    Calculate the total cost of traversing an edge with all factors applied
    
    Args:
        from_node: Starting node
        to_node: Ending node
        edges: List of all edges
        factors: Dynamic factors dictionary
        reasoning: Reasoning data for tracking
    
    Returns:
        Total adjusted cost for the edge
    """
    # Find base cost
    base_cost = 0.0
    for edge in edges:
        if (edge[0] == from_node and edge[1] == to_node) or \
           (edge[1] == from_node and edge[0] == to_node):
            base_cost = edge[2]
            break
    
    # Apply factors
    crowd = factors['crowd'].get(to_node, 1.0)
    weather = factors.get('weather_multiplier', 1.0)
    event = factors.get('event_penalty', 0.0) if to_node in factors.get('event_nodes', []) else 0.0
    
    # Store factors applied
    reasoning['factors_applied'][f"{from_node}→{to_node}"] = {
        'base': base_cost,
        'crowd': crowd,
        'weather': weather,
        'event': event
    }
    
    return base_cost * crowd * weather * (1.0 + event)


def get_edge_factors(from_node: str, to_node: str, factors: Dict) -> Dict:
    """
    Get all factors affecting a specific edge
    
    Returns:
        Dictionary of factor names and values
    """
    return {
        'crowd': factors['crowd'].get(to_node, 1.0),
        'weather': factors.get('weather_multiplier', 1.0),
        'event': to_node in factors.get('event_nodes', []),
        'event_penalty': factors.get('event_penalty', 0.0) if to_node in factors.get('event_nodes', []) else 0.0
    }
