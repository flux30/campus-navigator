"""
Backend Package Initialization
Intelligent Campus Assistant - AI Project

This module initializes the backend package and exposes key components.
"""

__version__ = '1.0.0'
__author__ = 'Campus Assistant Dev Team'
__description__ = 'AI-powered campus navigation system with dynamic pathfinding'

# Import core algorithms
from .a_star import a_star, Node, euclidean_distance
from .bfs_dfs import bfs, dfs, dfs_recursive, compare_algorithms
from .reasoning import generate_reasoning, classify_severity, calculate_confidence_score

# Import utilities
from .utils.cost_functions import (
    calculate_dynamic_cost,
    calculate_euclidean_distance,
    calculate_path_metrics,
    estimate_travel_time,
    calculate_path_safety_score,
    compare_paths
)

# Package metadata
__all__ = [
    # Algorithms
    'a_star',
    'bfs',
    'dfs',
    'dfs_recursive',
    'Node',
    'euclidean_distance',
    'compare_algorithms',
    
    # Reasoning
    'generate_reasoning',
    'classify_severity',
    'calculate_confidence_score',
    
    # Utilities
    'calculate_dynamic_cost',
    'calculate_euclidean_distance',
    'calculate_path_metrics',
    'estimate_travel_time',
    'calculate_path_safety_score',
    'compare_paths'
]

def get_version():
    """Return package version"""
    return __version__

def get_info():
    """Return package information"""
    return {
        'name': 'Campus Assistant',
        'version': __version__,
        'author': __author__,
        'description': __description__
    }
