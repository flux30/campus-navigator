# Intelligent Campus Assistant — Path Optimization System

**AI-powered campus navigation using A*, BFS, and DFS algorithms with real-time dynamic reasoning**

[![GitHub](https://img.shields.io/badge/GitHub-Repository-blue?style=flat-square&logo=github)](https://github.com/yourusername/ai_project1)
[![Python](https://img.shields.io/badge/Python-3.9+-blue?style=flat-square&logo=python)](https://www.python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0+-green?style=flat-square&logo=flask)](https://flask.palletsprojects.com)
[![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-yellow?style=flat-square&logo=javascript)](https://developer.mozilla.org/en-US/docs/Web/JavaScript)
[![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](LICENSE)

<img width="1476" height="759" alt="image" src="https://github.com/user-attachments/assets/2a7c81a9-a1d6-4c32-a43d-b6a4b3f8d9e7" />

## Overview

Campus Navigator implements a graph-based pathfinding solution utilizing A*, BFS, and DFS algorithms with dynamic cost adjustment mechanisms. The system evaluates multiple environmental parameters to determine optimal routing while providing explainable recommendations for each path selection.

**Core Capabilities:**
- Dynamic cost calculation incorporating crowd density, weather multipliers, and event-based penalties
- Real-time pathfinding with intermediate waypoint support
- Multi-algorithm comparison (A*, BFS, DFS)
- Interactive canvas-based visualization
- Comprehensive route metrics and safety scoring

## Technology Stack

**Backend:** Python 3.9+, Flask, NetworkX, CORS

**Frontend:** Vanilla JavaScript, HTML5 Canvas, GSAP

**Algorithms:** A* with Euclidean heuristic, Breadth-First Search, Depth-First Search

## Quick Start

**Clone and setup**

git clone https://github.com/flux30/campus-navigator.git

cd campus-navigator

python -m venv venv

venv\Scripts\activate

**Install dependencies**

pip install -r requirements.txt

**Run backend**

python backend/app.py

## Algorithm Implementation

The A* implementation utilizes Euclidean distance as an admissible heuristic while maintaining a priority queue for optimal node selection. Cost evaluation incorporates dynamic factors:

Adjusted Cost = Base Distance × Crowd Factor × Weather Multiplier × (1 + Event Penalty)

All algorithms account for environmental constraints while maintaining computational efficiency across graph traversals.

## API Endpoints

- `GET /api/graph` - Retrieve campus topology and current factors
- `POST /api/find_path` - Execute pathfinding with dynamic cost evaluation
- `GET /api/locations` - List available campus locations
- `GET /api/health` - Service health verification

## Features

- **Real-time Environmental Integration**: Live crowd metrics, weather adaptation, event awareness
- **Explainable Routing**: Detailed reasoning for each path recommendation
- **Interactive Visualization**: Canvas-based graph rendering with animated path highlighting
- **Comparative Analysis**: Side-by-side algorithm performance metrics
- **Flexible Routing**: Support for intermediate waypoints and alternative path exploration

## Requirements

- Python 3.9+
- Modern web browser with Canvas support
- NetworkX, Flask, NumPy, Pandas

## License

MIT License

---
