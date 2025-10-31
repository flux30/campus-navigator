"""
Flask Backend API
Intelligent Campus Assistant - AI Project

Main application server handling pathfinding requests and dynamic factor updates.
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import os
from pathlib import Path

from a_star import a_star
from bfs_dfs import bfs, dfs
from reasoning import generate_reasoning
from utils.cost_functions import calculate_path_metrics, estimate_travel_time, calculate_path_safety_score


# Initialize Flask app
app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# Configure paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / 'data'
LOG_FILE = BASE_DIR / 'pathfinding_log.json'


# ========================================
# DATA LOADING AND CACHING
# ========================================

def load_graph():
    """Load campus graph from JSON file"""
    try:
        with open(DATA_DIR / 'campus_graph.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {'nodes': {}, 'edges': []}


def load_factors():
    """Load dynamic factors from JSON file"""
    try:
        with open(DATA_DIR / 'dynamic_factors.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            'crowd': {},
            'event_nodes': [],
            'event_penalty': 0.0,
            'weather_multiplier': 1.0
        }


def save_factors(factors):
    """Save updated factors to JSON file"""
    try:
        with open(DATA_DIR / 'dynamic_factors.json', 'w') as f:
            json.dump(factors, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving factors: {e}")
        return False


def log_request(method, start, goal, algorithm, path_found, cost):
    """Log pathfinding requests for analytics"""
    try:
        log_entry = {
            'method': method,
            'start': start,
            'goal': goal,
            'algorithm': algorithm,
            'path_found': path_found,
            'cost': cost,
            'timestamp': str(__import__('datetime').datetime.now())
        }
        
        # Load existing logs
        logs = []
        if LOG_FILE.exists():
            with open(LOG_FILE, 'r') as f:
                logs = json.load(f)
        
        logs.append(log_entry)
        
        # Keep only last 1000 entries
        logs = logs[-1000:]
        
        with open(LOG_FILE, 'w') as f:
            json.dump(logs, f, indent=2)
    except Exception as e:
        print(f"Logging error: {e}")


# ========================================
# ROUTE: SERVE FRONTEND
# ========================================

@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')


@app.route('/<path:filename>')
def static_files(filename):
    """Serve static files (CSS, JS, images)"""
    return send_from_directory(app.static_folder, filename)


# ========================================
# API ROUTES: DATA ENDPOINTS
# ========================================

@app.route('/api/graph', methods=['GET'])
def get_graph():
    """
    GET /api/graph
    
    Return campus graph structure and current dynamic factors
    
    Response:
    {
        "graph": {
            "nodes": {...},
            "edges": [...]
        },
        "factors": {
            "crowd": {...},
            "event_nodes": [...],
            ...
        }
    }
    """
    try:
        graph = load_graph()
        factors = load_factors()
        
        return jsonify({
            'status': 'success',
            'graph': graph,
            'factors': factors
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/locations', methods=['GET'])
def get_locations():
    """
    GET /api/locations
    
    Return list of all campus locations
    
    Response:
    {
        "locations": ["Main Gate", "Library", ...]
    }
    """
    try:
        graph = load_graph()
        locations = list(graph.get('nodes', {}).keys())
        
        return jsonify({
            'status': 'success',
            'locations': locations,
            'count': len(locations)
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/factors', methods=['GET'])
def get_factors():
    """
    GET /api/factors
    
    Return current dynamic factors
    
    Response:
    {
        "crowd": {...},
        "event_nodes": [...],
        ...
    }
    """
    try:
        factors = load_factors()
        
        return jsonify({
            'status': 'success',
            'factors': factors
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


# ========================================
# API ROUTES: PATHFINDING
# ========================================

@app.route('/api/find_path', methods=['POST'])
def find_path():
    """
    POST /api/find_path
    
    Find optimal path with optional intermediate points
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'status': 'error', 'message': 'Request body is empty'}), 400
        
        start = data.get('start', '').strip()
        goal = data.get('goal', '').strip()
        algorithm = data.get('algorithm', 'astar').lower()
        intermediates = data.get('intermediates', [])
        
        # Validate
        if not start or not goal:
            return jsonify({'status': 'error', 'message': 'Start and goal are required'}), 400
        
        if start == goal:
            return jsonify({'status': 'error', 'message': 'Start and goal cannot be the same'}), 400
        
        if algorithm not in ['astar', 'bfs', 'dfs']:
            return jsonify({'status': 'error', 'message': 'Invalid algorithm'}), 400
        
        graph = load_graph()
        factors = load_factors()
        
        # Validate locations
        if start not in graph.get('nodes', {}):
            return jsonify({'status': 'error', 'message': f'Start location "{start}" not found'}), 404
        
        if goal not in graph.get('nodes', {}):
            return jsonify({'status': 'error', 'message': f'Goal location "{goal}" not found'}), 404
        
        # Validate intermediates
        for intermediate in intermediates:
            if intermediate not in graph.get('nodes', {}):
                return jsonify({'status': 'error', 'message': f'Location "{intermediate}" not found'}), 404
        
        # Build waypoints list
        waypoints = [start]
        waypoints.extend(intermediates)
        waypoints.append(goal)
        
        # Calculate total path through all waypoints
        full_path = []
        total_cost = 0.0
        all_reasoning_data = {'avoided_nodes': [], 'cost_breakdown': {}}
        
        for i in range(len(waypoints) - 1):
            current_start = waypoints[i]
            current_goal = waypoints[i + 1]
            
            if algorithm == 'astar':
                segment_path, segment_cost, reasoning_data = a_star(graph, current_start, current_goal, factors)
            elif algorithm == 'bfs':
                segment_path = bfs(graph, current_start, current_goal)
                segment_cost = calculate_path_cost(segment_path, graph['edges'], factors) if segment_path else float('inf')
                reasoning_data = {}
            elif algorithm == 'dfs':
                segment_path = dfs(graph, current_start, current_goal)
                segment_cost = calculate_path_cost(segment_path, graph['edges'], factors) if segment_path else float('inf')
                reasoning_data = {}
            
            if not segment_path or segment_cost == float('inf'):
                return jsonify({
                    'status': 'error',
                    'message': f'No path found between {current_start} and {current_goal}'
                }), 404
            
            # Avoid duplicating waypoints
            if i == 0:
                full_path.extend(segment_path)
            else:
                full_path.extend(segment_path[1:])
            
            total_cost += segment_cost
            
            if reasoning_data:
                all_reasoning_data['avoided_nodes'].extend(reasoning_data.get('avoided_nodes', []))
                all_reasoning_data['cost_breakdown'].update(reasoning_data.get('cost_breakdown', {}))
        
        # Generate reasoning
        reasoning = generate_reasoning(full_path, factors, all_reasoning_data)
        
        # Calculate metrics
        metrics = calculate_path_metrics(full_path, graph['edges'], factors)
        
        # Estimate travel time (use adjusted cost)
        travel_time_minutes = (total_cost / 1.4) / 60
        
        # Calculate safety
        safety = calculate_path_safety_score(full_path, factors)
        
        # Log
        log_request(algorithm.upper(), start, goal, algorithm, True, total_cost)
        
        return jsonify({
            'status': 'success',
            'path': full_path,
            'cost': round(total_cost, 2),
            'reasoning': reasoning,
            'algorithm_used': algorithm.upper(),
            'metrics': {
                **metrics,
                'estimated_time_minutes': round(travel_time_minutes, 1),
                'safety': safety
            }
        }), 200
    
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


def calculate_path_cost(path, edges, factors):
    """Calculate total cost for BFS/DFS paths"""
    if not path or len(path) < 2:
        return 0.0
    
    total = 0.0
    for i in range(len(path) - 1):
        from_node = path[i]
        to_node = path[i + 1]
        
        # Find base distance
        for edge in edges:
            if (edge[0] == from_node and edge[1] == to_node) or \
               (edge[1] == from_node and edge[0] == to_node):
                base = edge[2]
                
                # Apply factors
                crowd = factors.get('crowd', {}).get(to_node, 1.0)
                weather = factors.get('weather_multiplier', 1.0)
                event = factors.get('event_penalty', 0.0) if to_node in factors.get('event_nodes', []) else 0.0
                
                adjusted = base * crowd * weather * (1.0 + event)
                total += adjusted
                break
    
    return total


@app.route('/api/compare_paths', methods=['POST'])
def compare_paths():
    """
    POST /api/compare_paths
    
    Compare multiple algorithms for the same route
    
    Request:
    {
        "start": "Main Gate",
        "goal": "Library"
    }
    
    Response:
    {
        "astar": {...},
        "bfs": {...},
        "dfs": {...}
    }
    """
    try:
        data = request.get_json()
        start = data.get('start', '').strip()
        goal = data.get('goal', '').strip()
        
        if not start or not goal:
            return jsonify({
                'status': 'error',
                'message': 'Start and goal are required'
            }), 400
        
        graph = load_graph()
        factors = load_factors()
        
        # Validate locations
        if start not in graph.get('nodes', {}) or goal not in graph.get('nodes', {}):
            return jsonify({
                'status': 'error',
                'message': 'Invalid start or goal location'
            }), 404
        
        results = {}
        
        # Run all algorithms
        algorithms = {
            'astar': lambda: a_star(graph, start, goal, factors),
            'bfs': lambda: (bfs(graph, start, goal), len(bfs(graph, start, goal)) - 1 if bfs(graph, start, goal) else float('inf'), {}),
            'dfs': lambda: (dfs(graph, start, goal), len(dfs(graph, start, goal)) - 1 if dfs(graph, start, goal) else float('inf'), {})
        }
        
        for algo_name, algo_func in algorithms.items():
            try:
                path, cost, reasoning_data = algo_func()
                
                if path:
                    metrics = calculate_path_metrics(path, graph['edges'], factors)
                    results[algo_name] = {
                        'path': path,
                        'cost': round(cost, 2),
                        'segments': len(path) - 1,
                        'metrics': metrics
                    }
                else:
                    results[algo_name] = {
                        'path': [],
                        'cost': float('inf'),
                        'error': 'No path found'
                    }
            
            except Exception as e:
                results[algo_name] = {
                    'error': str(e)
                }
        
        return jsonify({
            'status': 'success',
            'comparison': results
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


# ========================================
# API ROUTES: DYNAMIC FACTOR UPDATES
# ========================================

@app.route('/api/update_factors', methods=['POST'])
def update_factors():
    """
    POST /api/update_factors
    
    Update dynamic campus conditions
    
    Request:
    {
        "crowd": {"Library": 1.8, ...},
        "event_nodes": ["Lecture Hall"],
        "event_penalty": 0.5,
        "weather_multiplier": 1.3,
        "conditions": {"weather": "rainy", ...}
    }
    
    Response:
    {
        "status": "success",
        "factors": {...}
    }
    """
    try:
        data = request.get_json()
        factors = load_factors()
        
        # Update crowd data
        if 'crowd' in data:
            factors['crowd'].update(data['crowd'])
        
        # Update event nodes
        if 'event_nodes' in data:
            factors['event_nodes'] = data['event_nodes']
        
        # Update event penalty
        if 'event_penalty' in data:
            factors['event_penalty'] = float(data['event_penalty'])
        
        # Update weather multiplier
        if 'weather_multiplier' in data:
            factors['weather_multiplier'] = float(data['weather_multiplier'])
        
        # Update conditions
        if 'conditions' in data:
            factors['conditions'] = data['conditions']
        
        # Update time of day
        if 'time_of_day' in data:
            factors['time_of_day'] = data['time_of_day']
        
        # Save to file
        if save_factors(factors):
            return jsonify({
                'status': 'success',
                'message': 'Factors updated successfully',
                'factors': factors
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to save factors'
            }), 500
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/update_crowd', methods=['POST'])
def update_crowd():
    """
    POST /api/update_crowd
    
    Update crowd density at specific locations
    
    Request:
    {
        "Library": 1.8,
        "Canteen": 1.4
    }
    """
    try:
        data = request.get_json()
        factors = load_factors()
        
        # Update crowd values
        for location, density in data.items():
            if 0.8 <= density <= 2.0:  # Validate range
                factors['crowd'][location] = float(density)
        
        if save_factors(factors):
            return jsonify({
                'status': 'success',
                'message': 'Crowd data updated',
                'crowd': factors['crowd']
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to update crowd data'
            }), 500
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/set_events', methods=['POST'])
def set_events():
    """
    POST /api/set_events
    
    Set active event locations
    
    Request:
    {
        "events": ["Lecture Hall", "Auditorium"],
        "penalty": 0.5
    }
    """
    try:
        data = request.get_json()
        factors = load_factors()
        
        if 'events' in data:
            factors['event_nodes'] = data['events']
        
        if 'penalty' in data:
            factors['event_penalty'] = float(data['penalty'])
        
        if save_factors(factors):
            return jsonify({
                'status': 'success',
                'message': 'Events updated',
                'event_nodes': factors['event_nodes'],
                'event_penalty': factors['event_penalty']
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to update events'
            }), 500
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/set_weather', methods=['POST'])
def set_weather():
    """
    POST /api/set_weather
    
    Update weather conditions
    
    Request:
    {
        "multiplier": 1.3,
        "weather_type": "rainy"
    }
    """
    try:
        data = request.get_json()
        factors = load_factors()
        
        if 'multiplier' in data:
            factors['weather_multiplier'] = float(data['multiplier'])
        
        if 'weather_type' in data:
            if 'conditions' not in factors:
                factors['conditions'] = {}
            factors['conditions']['weather'] = data['weather_type']
        
        if save_factors(factors):
            return jsonify({
                'status': 'success',
                'message': 'Weather updated',
                'weather_multiplier': factors['weather_multiplier']
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to update weather'
            }), 500
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


# ========================================
# API ROUTES: ANALYTICS AND LOGS
# ========================================

@app.route('/api/logs', methods=['GET'])
def get_logs():
    """
    GET /api/logs
    
    Retrieve pathfinding request logs
    """
    try:
        if LOG_FILE.exists():
            with open(LOG_FILE, 'r') as f:
                logs = json.load(f)
        else:
            logs = []
        
        return jsonify({
            'status': 'success',
            'logs': logs,
            'count': len(logs)
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """
    GET /api/health
    
    Simple health check endpoint
    """
    return jsonify({
        'status': 'healthy',
        'service': 'Campus Assistant API',
        'version': '1.0.0'
    }), 200


# ========================================
# ERROR HANDLERS
# ========================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'status': 'error',
        'message': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'status': 'error',
        'message': 'Internal server error'
    }), 500


# ========================================
# APPLICATION ENTRY POINT
# ========================================

if __name__ == '__main__':
    DATA_DIR.mkdir(exist_ok=True)
    app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)

@app.route('/<path:path>')
def serve_static(path):
    if path.startswith('api/'):
        # Let Flask handle API routes
        return jsonify({'error': 'Not found'}), 404
    # Serve static files from frontend
    return send_from_directory('../frontend', path)