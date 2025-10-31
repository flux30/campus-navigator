"""
Dynamic Reasoning Logic for Path Optimization
Intelligent Campus Assistant - AI Project

This module generates human-readable explanations for AI pathfinding decisions
based on real-time campus conditions.
"""

from typing import Dict, List, Tuple


def generate_reasoning(path: List[str], factors: Dict, reasoning_data: Dict) -> Dict:
    """
    Generate comprehensive human-readable reasoning for path selection
    
    Analyzes the chosen path and explains why certain routes were taken
    or avoided based on dynamic campus conditions.
    
    Args:
        path: List of node names in the optimal path
        factors: Dictionary of dynamic factors (crowd, weather, events)
        reasoning_data: Data collected during pathfinding (from A* algorithm)
    
    Returns:
        Dictionary containing:
        - explanations: List of reasoning items with type and message
        - cost_breakdown: Detailed cost analysis per segment
        - total_factors: Summary of all active factors
        - recommendations: Additional suggestions for the user
    """
    
    explanations = []
    recommendations = []
    
    # 1. WEATHER IMPACT ANALYSIS
    weather_mult = factors.get('weather_multiplier', 1.0)
    weather_condition = factors.get('conditions', {}).get('weather', 'clear')
    
    if weather_mult > 1.0:
        severity = classify_severity(weather_mult, 1.0, 1.2, 1.4)
        
        if weather_mult > 1.4:
            message = f"⛈️ Severe weather detected ({weather_condition}): All routes significantly delayed (+{int((weather_mult-1)*100)}% travel time)"
            recommendations.append("Consider postponing non-urgent travel")
        elif weather_mult > 1.2:
            message = f"🌧️ Moderate weather conditions ({weather_condition}): Routes adjusted for safety (+{int((weather_mult-1)*100)}% travel time)"
            recommendations.append("Carry an umbrella and allow extra time")
        else:
            message = f"☁️ Light weather impact ({weather_condition}): Minor delays expected (+{int((weather_mult-1)*100)}% travel time)"
        
        explanations.append({
            'type': 'weather',
            'severity': severity,
            'message': message,
            'impact': weather_mult
        })
    else:
        explanations.append({
            'type': 'weather',
            'severity': 'info',
            'message': f"☀️ Clear weather conditions: No weather-related delays",
            'impact': 1.0
        })
    
    # 2. EVENT CONGESTION ANALYSIS
    event_nodes = factors.get('event_nodes', [])
    event_penalty = factors.get('event_penalty', 0.0)
    
    if event_nodes:
        avoided_events = [node for node in event_nodes if node not in path]
        passed_events = [node for node in event_nodes if node in path]
        
        if avoided_events and not passed_events:
            explanations.append({
                'type': 'event',
                'severity': 'high',
                'message': f"🎯 Route optimized to avoid active events at: {', '.join(avoided_events)} (avoiding +{int(event_penalty*100)}% congestion)",
                'avoided_locations': avoided_events
            })
            recommendations.append(f"Alternative routes saved you from event congestion")
        
        elif passed_events:
            explanations.append({
                'type': 'event',
                'severity': 'medium',
                'message': f"⚠️ Path passes through event areas: {', '.join(passed_events)}. Expect crowds (+{int(event_penalty*100)}% delay)",
                'affected_locations': passed_events
            })
            recommendations.append(f"Be prepared for crowds near {', '.join(passed_events)}")
        
        else:
            explanations.append({
                'type': 'event',
                'severity': 'info',
                'message': f"ℹ️ {len(event_nodes)} active event(s) on campus, but not affecting your route",
                'event_count': len(event_nodes)
            })
    
    # 3. CROWD DENSITY ANALYSIS
    crowd_data = factors.get('crowd', {})
    high_crowd_threshold = 1.3
    moderate_crowd_threshold = 1.2
    
    # Analyze crowd along the path
    path_crowd_levels = {node: crowd_data.get(node, 1.0) for node in path}
    high_crowd_in_path = [node for node, level in path_crowd_levels.items() if level >= high_crowd_threshold]
    moderate_crowd_in_path = [node for node, level in path_crowd_levels.items() if moderate_crowd_threshold <= level < high_crowd_threshold]
    
    # Check avoided crowded areas
    avoided_high_crowd = []
    for node_info in reasoning_data.get('avoided_nodes', []):
        if node_info['crowd_factor'] >= high_crowd_threshold and node_info['node'] not in path:
            avoided_high_crowd.append(node_info['node'])
    
    if high_crowd_in_path:
        severity = 'high' if len(high_crowd_in_path) > 2 else 'medium'
        crowd_list = ', '.join(high_crowd_in_path)
        explanations.append({
            'type': 'crowd',
            'severity': severity,
            'message': f"👥 High crowd density detected at: {crowd_list}. This route minimizes exposure to congestion.",
            'crowded_locations': high_crowd_in_path
        })
        recommendations.append("Allow extra time for navigation through crowded areas")
    
    elif moderate_crowd_in_path:
        crowd_list = ', '.join(moderate_crowd_in_path)
        explanations.append({
            'type': 'crowd',
            'severity': 'medium',
            'message': f"👤 Moderate crowd levels at: {crowd_list}. Route selected for balance between distance and congestion.",
            'crowded_locations': moderate_crowd_in_path
        })
    
    elif avoided_high_crowd:
        crowd_list = ', '.join(avoided_high_crowd)
        explanations.append({
            'type': 'crowd',
            'severity': 'low',
            'message': f"✅ Route successfully avoids heavily congested areas: {crowd_list}",
            'avoided_locations': avoided_high_crowd
        })
    
    else:
        explanations.append({
            'type': 'crowd',
            'severity': 'info',
            'message': f"✅ Path uses low-congestion routes with minimal crowd density",
            'status': 'optimal'
        })
    
    # 4. PATH OPTIMALITY ANALYSIS
    if path and len(path) > 0:
        segments = len(path) - 1
        nodes_explored = reasoning_data.get('nodes_explored', 0)
        
        # Determine optimality message
        if segments <= 2:
            optimality_msg = f"🎯 Direct route found with only {segments} segment(s)"
        elif segments <= 4:
            optimality_msg = f"⚡ Efficient route using {segments} segments, balancing distance with current conditions"
        else:
            optimality_msg = f"🔀 Alternative route with {segments} segments chosen to avoid congestion and events"
        
        explanations.append({
            'type': 'optimal',
            'severity': 'info',
            'message': optimality_msg,
            'segments': segments,
            'nodes_explored': nodes_explored
        })
    
    # 5. TIME OF DAY CONSIDERATIONS
    time_of_day = factors.get('time_of_day', 'normal')
    
    if time_of_day == 'peak':
        explanations.append({
            'type': 'time',
            'severity': 'medium',
            'message': f"🕐 Peak hours detected: Route optimized for heavy campus traffic conditions",
            'time_period': time_of_day
        })
        recommendations.append("Travel during off-peak hours if possible for faster routes")
    elif time_of_day == 'off-peak':
        explanations.append({
            'type': 'time',
            'severity': 'info',
            'message': f"🕐 Off-peak hours: Minimal traffic, near-optimal travel times",
            'time_period': time_of_day
        })
    
    # 6. COST BREAKDOWN ENHANCEMENT
    enhanced_cost_breakdown = {}
    for segment, data in reasoning_data.get('cost_breakdown', {}).items():
        factors_applied = data.get('factors', {})
        enhanced_cost_breakdown[segment] = {
            'total_cost': data.get('cost', 0),
            'crowd_multiplier': factors_applied.get('crowd', 1.0),
            'weather_multiplier': factors_applied.get('weather', 1.0),
            'event_active': factors_applied.get('event', False),
            'event_penalty': factors_applied.get('event_penalty', 0.0)
        }
    
    # 7. SUMMARY STATISTICS
    total_factors_summary = {
        'weather': {
            'multiplier': weather_mult,
            'condition': weather_condition,
            'impact_level': classify_severity(weather_mult, 1.0, 1.2, 1.4)
        },
        'events': {
            'active_count': len(event_nodes),
            'avoided_count': len([n for n in event_nodes if n not in path]),
            'penalty_multiplier': event_penalty
        },
        'crowd': {
            'high_density_areas': len([v for v in crowd_data.values() if v >= high_crowd_threshold]),
            'moderate_density_areas': len([v for v in crowd_data.values() if moderate_crowd_threshold <= v < high_crowd_threshold]),
            'path_average_crowd': sum(path_crowd_levels.values()) / len(path_crowd_levels) if path_crowd_levels else 1.0
        },
        'path': {
            'total_segments': len(path) - 1 if path else 0,
            'nodes_explored': nodes_explored,
            'efficiency': 'high' if (len(path) - 1) <= 3 else 'moderate' if (len(path) - 1) <= 5 else 'acceptable'
        }
    }
    
    return {
        'explanations': explanations,
        'cost_breakdown': enhanced_cost_breakdown,
        'total_factors': total_factors_summary,
        'recommendations': recommendations,
        'confidence': calculate_confidence_score(path, factors, reasoning_data)
    }


def classify_severity(value: float, low_threshold: float, medium_threshold: float, high_threshold: float) -> str:
    """
    Classify impact severity based on value and thresholds
    
    Args:
        value: Current value to classify
        low_threshold: Threshold for low severity
        medium_threshold: Threshold for medium severity
        high_threshold: Threshold for high severity
    
    Returns:
        Severity classification string
    """
    if value >= high_threshold:
        return 'high'
    elif value >= medium_threshold:
        return 'medium'
    elif value >= low_threshold:
        return 'low'
    else:
        return 'info'


def calculate_confidence_score(path: List[str], factors: Dict, reasoning_data: Dict) -> float:
    """
    Calculate confidence score for the recommended path
    
    Higher confidence means the path is clearly optimal.
    Lower confidence means multiple similar alternatives exist.
    
    Args:
        path: Selected path
        factors: Dynamic factors
        reasoning_data: Reasoning data from pathfinding
    
    Returns:
        Confidence score between 0.0 and 1.0
    """
    if not path:
        return 0.0
    
    confidence = 1.0
    
    # Reduce confidence for heavy weather impact
    weather_mult = factors.get('weather_multiplier', 1.0)
    if weather_mult > 1.3:
        confidence -= 0.1
    
    # Reduce confidence if path passes through event areas
    event_nodes = factors.get('event_nodes', [])
    events_in_path = len([n for n in event_nodes if n in path])
    confidence -= (events_in_path * 0.15)
    
    # Reduce confidence for high crowd areas in path
    crowd_data = factors.get('crowd', {})
    high_crowd_in_path = len([n for n in path if crowd_data.get(n, 1.0) >= 1.4])
    confidence -= (high_crowd_in_path * 0.1)
    
    # Boost confidence for efficient paths
    if len(path) <= 3:
        confidence += 0.1
    
    # Ensure confidence stays in valid range
    return max(0.5, min(1.0, confidence))
