"""
Cost Calculation Utilities
Intelligent Campus Assistant - AI Project

Helper functions for dynamic cost computation and factor management.
"""

from typing import Dict, List, Tuple
from math import sqrt


def calculate_dynamic_cost(base_cost: float, factors: Dict, node: str) -> float:
    """
    Calculate dynamically adjusted cost for reaching a node
    
    Args:
        base_cost: Original distance/cost value
        factors: Dictionary containing crowd, weather, event data
        node: Target node name
    
    Returns:
        Adjusted cost considering all dynamic factors
    """
    # Get individual factors
    crowd_multiplier = factors.get('crowd', {}).get(node, 1.0)
    weather_multiplier = factors.get('weather_multiplier', 1.0)
    
    # Check for event penalty
    event_penalty = 0.0
    if node in factors.get('event_nodes', []):
        event_penalty = factors.get('event_penalty', 0.0)
    
    # Calculate final cost
    final_cost = base_cost * crowd_multiplier * weather_multiplier * (1.0 + event_penalty)
    
    return final_cost


def calculate_manhattan_distance(pos1: Tuple[float, float], pos2: Tuple[float, float]) -> float:
    """
    Calculate Manhattan (L1) distance between two points
    
    Alternative heuristic for grid-like campus layouts.
    
    Args:
        pos1: (x, y) coordinates of first point
        pos2: (x, y) coordinates of second point
    
    Returns:
        Manhattan distance
    """
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])


def calculate_euclidean_distance(pos1: Tuple[float, float], pos2: Tuple[float, float]) -> float:
    """
    Calculate Euclidean (L2) distance between two points
    
    Standard straight-line distance heuristic.
    
    Args:
        pos1: (x, y) coordinates of first point
        pos2: (x, y) coordinates of second point
    
    Returns:
        Euclidean distance
    """
    return sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)


def calculate_chebyshev_distance(pos1: Tuple[float, float], pos2: Tuple[float, float]) -> float:
    """
    Calculate Chebyshev (L-infinity) distance between two points
    
    Diagonal distance - useful when diagonal movement is allowed.
    
    Args:
        pos1: (x, y) coordinates of first point
        pos2: (x, y) coordinates of second point
    
    Returns:
        Chebyshev distance
    """
    return max(abs(pos1[0] - pos2[0]), abs(pos1[1] - pos2[1]))


def normalize_crowd_factor(raw_value: float, min_crowd: float = 1.0, max_crowd: float = 2.0) -> float:
    """
    Normalize crowd factor to a standard range
    
    Args:
        raw_value: Raw crowd measurement
        min_crowd: Minimum multiplier (1.0 = no impact)
        max_crowd: Maximum multiplier (2.0 = doubles travel time)
    
    Returns:
        Normalized crowd factor between min_crowd and max_crowd
    """
    return max(min_crowd, min(max_crowd, raw_value))


def get_time_multiplier(hour: int) -> float:
    """
    Get time-based traffic multiplier
    
    Campus traffic varies by time of day.
    
    Args:
        hour: Hour of day (0-23)
    
    Returns:
        Multiplier based on time (1.0 = normal, >1.0 = busy)
    """
    # Peak hours: 8-10 AM and 2-4 PM
    if 8 <= hour <= 10 or 14 <= hour <= 16:
        return 1.5  # 50% increase during class change times
    
    # Lunch hours: 12-1 PM
    elif 12 <= hour <= 13:
        return 1.3  # 30% increase during lunch
    
    # Early morning: 6-8 AM
    elif 6 <= hour <= 8:
        return 1.2  # 20% increase early morning
    
    # Late evening: 6-10 PM
    elif 18 <= hour <= 22:
        return 1.1  # 10% increase in evening
    
    # Off-peak hours
    else:
        return 1.0


def get_weather_multiplier(weather_type: str, intensity: str = 'moderate') -> float:
    """
    Get weather-based travel time multiplier
    
    Args:
        weather_type: Type of weather ('clear', 'rain', 'storm', 'fog', 'snow')
        intensity: Intensity level ('light', 'moderate', 'heavy')
    
    Returns:
        Weather multiplier (1.0 = no impact, >1.0 = delays)
    """
    weather_base = {
        'clear': 1.0,
        'rain': 1.2,
        'storm': 1.5,
        'fog': 1.3,
        'snow': 1.4
    }
    
    intensity_modifier = {
        'light': 0.9,
        'moderate': 1.0,
        'heavy': 1.2
    }
    
    base = weather_base.get(weather_type.lower(), 1.0)
    modifier = intensity_modifier.get(intensity.lower(), 1.0)
    
    return base * modifier


def calculate_path_metrics(path: List[str], edges: List, factors: Dict) -> Dict:
    """
    Calculate comprehensive metrics for a given path
    
    Args:
        path: List of node names in order
        edges: List of all edges [from, to, weight]
        factors: Dynamic factors dictionary
    
    Returns:
        Dictionary containing various path metrics
    """
    if len(path) < 2:
        return {
            'total_distance': 0.0,
            'total_cost': 0.0,
            'segments': 0,
            'average_crowd': 1.0,
            'has_events': False
        }
    
    total_distance = 0.0
    total_cost = 0.0
    crowd_sum = 0.0
    has_events = False
    
    for i in range(len(path) - 1):
        from_node = path[i]
        to_node = path[i + 1]
        
        # Find base distance
        base_distance = 0.0
        for edge in edges:
            if (edge[0] == from_node and edge[1] == to_node) or \
               (edge[1] == from_node and edge[0] == to_node):
                base_distance = edge[2]
                break
        
        # Calculate adjusted cost
        adjusted_cost = calculate_dynamic_cost(base_distance, factors, to_node)
        
        total_distance += base_distance
        total_cost += adjusted_cost
        crowd_sum += factors.get('crowd', {}).get(to_node, 1.0)
        
        if to_node in factors.get('event_nodes', []):
            has_events = True
    
    num_nodes = len(path)
    
    return {
        'total_distance': round(total_distance, 2),
        'total_cost': round(total_cost, 2),
        'segments': len(path) - 1,
        'average_crowd': round(crowd_sum / num_nodes, 2),
        'has_events': has_events,
        'cost_increase_percent': round(((total_cost / total_distance) - 1) * 100, 1) if total_distance > 0 else 0.0
    }


def estimate_travel_time(distance: float, walking_speed: float = 1.4, factors: Dict = None, node: str = None) -> float:
    """
    Estimate travel time in minutes
    
    Args:
        distance: Distance in meters
        walking_speed: Average walking speed in m/s (default: 1.4 m/s or ~5 km/h)
        factors: Optional dynamic factors
        node: Optional node name for factor application
    
    Returns:
        Estimated travel time in minutes
    """
    # Base time calculation
    base_time_seconds = distance / walking_speed
    
    # Apply factors if provided
    if factors and node:
        crowd = factors.get('crowd', {}).get(node, 1.0)
        weather = factors.get('weather_multiplier', 1.0)
        event_penalty = factors.get('event_penalty', 0.0) if node in factors.get('event_nodes', []) else 0.0
        
        adjusted_time_seconds = base_time_seconds * crowd * weather * (1.0 + event_penalty)
    else:
        adjusted_time_seconds = base_time_seconds
    
    # Convert to minutes
    return adjusted_time_seconds / 60.0


def calculate_path_safety_score(path: List[str], factors: Dict) -> Dict:
    """
    Calculate safety score for a path based on various factors
    
    Args:
        path: List of node names
        factors: Dynamic factors including crowd, events, weather
    
    Returns:
        Dictionary with safety metrics and score
    """
    if not path:
        return {'score': 0.0, 'rating': 'unknown', 'concerns': []}
    
    safety_score = 100.0
    concerns = []
    
    # Check crowd levels
    high_crowd_areas = []
    for node in path:
        crowd = factors.get('crowd', {}).get(node, 1.0)
        if crowd >= 1.6:
            safety_score -= 10
            high_crowd_areas.append(node)
    
    if high_crowd_areas:
        concerns.append(f"High crowd density at: {', '.join(high_crowd_areas)}")
    
    # Check for events
    event_nodes = [node for node in path if node in factors.get('event_nodes', [])]
    if event_nodes:
        safety_score -= (len(event_nodes) * 15)
        concerns.append(f"Passes through event areas: {', '.join(event_nodes)}")
    
    # Check weather conditions
    weather_mult = factors.get('weather_multiplier', 1.0)
    if weather_mult > 1.4:
        safety_score -= 20
        concerns.append("Severe weather conditions")
    elif weather_mult > 1.2:
        safety_score -= 10
        concerns.append("Moderate weather impact")
    
    # Ensure score doesn't go negative
    safety_score = max(0.0, safety_score)
    
    # Determine rating
    if safety_score >= 80:
        rating = 'excellent'
    elif safety_score >= 60:
        rating = 'good'
    elif safety_score >= 40:
        rating = 'fair'
    else:
        rating = 'caution'
    
    return {
        'score': round(safety_score, 1),
        'rating': rating,
        'concerns': concerns,
        'high_crowd_areas': high_crowd_areas,
        'event_areas': event_nodes
    }


def compare_paths(path1: List[str], path2: List[str], edges: List, factors: Dict) -> Dict:
    """
    Compare two paths and determine which is better
    
    Args:
        path1: First path
        path2: Second path
        edges: List of edges
        factors: Dynamic factors
    
    Returns:
        Comparison dictionary with metrics and recommendation
    """
    metrics1 = calculate_path_metrics(path1, edges, factors)
    metrics2 = calculate_path_metrics(path2, edges, factors)
    
    safety1 = calculate_path_safety_score(path1, factors)
    safety2 = calculate_path_safety_score(path2, factors)
    
    # Determine better path
    if metrics1['total_cost'] < metrics2['total_cost']:
        better = 'path1'
        cost_diff = metrics2['total_cost'] - metrics1['total_cost']
    elif metrics2['total_cost'] < metrics1['total_cost']:
        better = 'path2'
        cost_diff = metrics1['total_cost'] - metrics2['total_cost']
    else:
        better = 'equal'
        cost_diff = 0.0
    
    return {
        'path1_metrics': metrics1,
        'path2_metrics': metrics2,
        'path1_safety': safety1,
        'path2_safety': safety2,
        'better_path': better,
        'cost_difference': round(cost_diff, 2),
        'recommendation': f"Path {better} is recommended" if better != 'equal' else "Both paths are equally optimal"
    }
