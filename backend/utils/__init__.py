"""
Utilities Package Initialization
Intelligent Campus Assistant - AI Project

Exposes utility functions for cost calculations and path analysis.
"""

from .cost_functions import (
    calculate_dynamic_cost,
    calculate_manhattan_distance,
    calculate_euclidean_distance,
    calculate_chebyshev_distance,
    normalize_crowd_factor,
    get_time_multiplier,
    get_weather_multiplier,
    calculate_path_metrics,
    estimate_travel_time,
    calculate_path_safety_score,
    compare_paths
)

__all__ = [
    'calculate_dynamic_cost',
    'calculate_manhattan_distance',
    'calculate_euclidean_distance',
    'calculate_chebyshev_distance',
    'normalize_crowd_factor',
    'get_time_multiplier',
    'get_weather_multiplier',
    'calculate_path_metrics',
    'estimate_travel_time',
    'calculate_path_safety_score',
    'compare_paths'
]

__version__ = '1.0.0'
__description__ = 'Utility functions for dynamic pathfinding calculations'
