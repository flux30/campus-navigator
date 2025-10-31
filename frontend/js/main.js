/**
 * Main Application Logic - FIXED VERSION
 * Accurate path calculations for all algorithms
 */

const API_BASE = 'http://localhost:5000/api';

const appState = {
    graph: null,
    factors: null,
    currentPath: null,
    isLoading: false,
    initialized: false,
    intermediatePoints: []
};

const WALKING_SPEED_MS = 1.4; // meters per second (5 km/h)

// ========================================
// INITIALIZATION
// ========================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 Initializing Campus Assistant...');
    
    try {
        window.campusGraph = new CampusGraph('mapCanvas');
        loadGraphData();
        setupEventListeners();
    } catch (error) {
        console.error('❌ Init error:', error);
        alert('Failed to initialize: ' + error.message);
    }
});

// ========================================
// DATA LOADING
// ========================================

async function loadGraphData() {
    try {
        console.log('📡 Fetching graph data...');
        
        const response = await fetch(`${API_BASE}/graph`, {
            method: 'GET',
            headers: { 'Content-Type': 'application/json' }
        });

        if (!response.ok) {
            throw new Error(`HTTP Error: ${response.status}`);
        }

        const data = await response.json();
        
        if (data.status !== 'success' || !data.graph) {
            throw new Error('Invalid graph data');
        }

        appState.graph = data.graph;
        appState.factors = data.factors;
        appState.initialized = true;

        window.campusGraph.setData(appState.graph, appState.factors);
        populateDropdowns();
        displayConditions();

        const overlay = document.getElementById('mapOverlay');
        if (overlay) {
            overlay.style.opacity = '0';
            overlay.style.pointerEvents = 'none';
        }

        console.log('✅ Campus Assistant Ready');

    } catch (error) {
        console.error('❌ Graph loading failed:', error);
        alert(`Failed to load campus map.\n\nEnsure backend is running at http://localhost:5000\n\nError: ${error.message}`);
        createDummyData();
    }
}

function createDummyData() {
    console.log('⚠️ Creating dummy data...');
    
    appState.graph = {
        nodes: {
            'Main Gate': [0, 0],
            'Library': [400, 50],
            'Lecture Hall': [350, 300],
            'Canteen': [650, 100],
            'Admin Block': [750, 350],
            'Sports Complex': [200, 500],
            'IT Block': [500, 450],
            'Hostel': [850, 200]
        },
        edges: [
            ['Main Gate', 'Library', 400],
            ['Main Gate', 'Lecture Hall', 450],
            ['Library', 'Lecture Hall', 280],
            ['Library', 'Canteen', 300],
            ['Lecture Hall', 'Canteen', 380],
            ['Canteen', 'Admin Block', 320],
            ['Admin Block', 'IT Block', 280],
            ['IT Block', 'Sports Complex', 340],
            ['Sports Complex', 'Library', 500]
        ]
    };

    appState.factors = {
        crowd: {
            'Main Gate': 1.2,
            'Library': 1.6,
            'Lecture Hall': 1.8,
            'Canteen': 1.4,
            'Admin Block': 1.0,
            'Sports Complex': 1.1,
            'IT Block': 1.0,
            'Hostel': 1.0
        },
        event_nodes: ['Lecture Hall'],
        event_penalty: 0.5,
        weather_multiplier: 1.0,
        time_of_day: 'peak'
    };

    appState.initialized = true;
    window.campusGraph.setData(appState.graph, appState.factors);
    populateDropdowns();
    displayConditions();

    console.log('✅ Dummy data loaded');
}

// ========================================
// UI POPULATION
// ========================================

function populateDropdowns() {
    if (!appState.graph?.nodes) return;

    const nodes = Object.keys(appState.graph.nodes);
    const startSelect = document.getElementById('start');
    const goalSelect = document.getElementById('goal');

    startSelect.innerHTML = '<option value="">Select starting point...</option>';
    goalSelect.innerHTML = '<option value="">Select destination...</option>';

    nodes.forEach(node => {
        const opt1 = document.createElement('option');
        opt1.value = node;
        opt1.textContent = node;
        startSelect.appendChild(opt1);

        const opt2 = document.createElement('option');
        opt2.value = node;
        opt2.textContent = node;
        goalSelect.appendChild(opt2);
    });

    console.log(`✅ Populated ${nodes.length} locations`);
}

function displayConditions() {
    if (!appState.factors) return;

    const container = document.getElementById('conditionsDisplay');
    if (!container) return;

    const conditions = [];

    const weather = appState.factors.weather_multiplier || 1.0;
    if (weather > 1.2) {
        conditions.push({ label: '⛈️ Heavy Weather', class: 'high' });
    } else if (weather > 1.0) {
        conditions.push({ label: '🌧️ Moderate Weather', class: 'medium' });
    } else {
        conditions.push({ label: '☀️ Clear', class: 'low' });
    }

    const events = (appState.factors.event_nodes || []).length;
    if (events > 0) {
        conditions.push({ label: `🎯 ${events} Event(s)`, class: 'high' });
    }

    const crowd = appState.factors.crowd || {};
    const highCrowd = Object.values(crowd).filter(v => v > 1.3).length;
    if (highCrowd > 0) {
        conditions.push({ label: `👥 ${highCrowd} Crowded`, class: 'high' });
    }

    container.innerHTML = conditions.map(c => 
        `<div class="condition-badge ${c.class}">${c.label}</div>`
    ).join('');
}

// ========================================
// INTERMEDIATE POINTS
// ========================================

function setupEventListeners() {
    const findBtn = document.getElementById('findPathBtn');
    const addIntermediateBtn = document.getElementById('addIntermediateBtn');

    if (findBtn) findBtn.addEventListener('click', handleFindPath);
    if (addIntermediateBtn) addIntermediateBtn.addEventListener('click', addIntermediatePoint);

    document.addEventListener('keydown', (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            handleFindPath();
        }
    });

    console.log('✅ Event listeners setup');
}

function addIntermediatePoint() {
    if (!appState.graph?.nodes) return;

    const nodes = Object.keys(appState.graph.nodes);
    const container = document.getElementById('intermediateContainer');
    const id = Date.now();

    const item = document.createElement('div');
    item.className = 'intermediate-item';
    item.id = `intermediate-${id}`;

    const select = document.createElement('select');
    select.className = 'custom-select';
    select.innerHTML = '<option value="">Add intermediate point...</option>';
    nodes.forEach(node => {
        const opt = document.createElement('option');
        opt.value = node;
        opt.textContent = node;
        select.appendChild(opt);
    });

    const removeBtn = document.createElement('button');
    removeBtn.className = 'intermediate-remove';
    removeBtn.textContent = '×';
    removeBtn.onclick = () => {
        item.remove();
        appState.intermediatePoints = appState.intermediatePoints.filter(p => p.id !== id);
    };

    select.addEventListener('change', (e) => {
        if (e.target.value) {
            appState.intermediatePoints = appState.intermediatePoints.filter(p => p.id !== id);
            appState.intermediatePoints.push({ id, node: e.target.value });
        }
    });

    item.appendChild(select);
    item.appendChild(removeBtn);
    container.appendChild(item);
}

// ========================================
// PATHFINDING HANDLER
// ========================================

async function handleFindPath() {
    const start = document.getElementById('start').value;
    const goal = document.getElementById('goal').value;
    const algorithm = document.getElementById('algorithm').value;

    if (!start || !goal) {
        alert('Please select start and destination');
        return;
    }

    if (start === goal) {
        alert('Start and destination must be different');
        return;
    }

    const btn = document.getElementById('findPathBtn');
    const originalHTML = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<span>⏳ Computing...</span>';

    try {
        console.log(`🔍 Finding: ${start} → ${goal} using ${algorithm}`);

        const response = await fetch(`${API_BASE}/find_path`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                start, 
                goal, 
                algorithm,
                intermediates: appState.intermediatePoints.map(p => p.node)
            })
        });

        const result = await response.json();

        if (result.status !== 'success') {
            throw new Error(result.message || 'Pathfinding failed');
        }

        appState.currentPath = result.path;
        displayResults(result);
        window.campusGraph.highlightPath(result.path);

        const resultsSection = document.getElementById('resultsSection');
        resultsSection.style.display = 'block';

        if (window.animateResultsEntry) {
            window.animateResultsEntry();
        }

        setTimeout(() => {
            resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 100);

        console.log('✅ Path found:', result.path);

    } catch (error) {
        console.error('❌ Error:', error);
        alert('Pathfinding failed: ' + error.message);
        window.campusGraph.clearPath();
    } finally {
        btn.disabled = false;
        btn.innerHTML = originalHTML;
    }
}

// ========================================
// ACCURATE RESULTS DISPLAY
// ========================================

function displayResults(result) {
    const { path, cost, reasoning, algorithm_used, metrics } = result;

    if (!path || path.length === 0) {
        alert('No valid path found');
        return;
    }

    // Calculate accurate base distance (sum of all edge weights)
    const baseDistance = calculatePathDistance(path);
    
    // Calculate accurate adjusted cost
    const adjustedCost = cost;
    
    // Calculate accurate ETA based on ADJUSTED cost (which includes all factors)
    const estimatedSeconds = adjustedCost / WALKING_SPEED_MS;
    const estimatedMinutes = Math.ceil(estimatedSeconds / 60);

    // Update UI
    document.getElementById('pathSegments').textContent = path.length - 1;
    document.getElementById('totalDistance').textContent = `${baseDistance.toFixed(0)}m`;
    document.getElementById('totalCost').textContent = adjustedCost.toFixed(2);
    document.getElementById('estimatedTime').textContent = 
        estimatedMinutes < 1 ? '<1 min' : `${estimatedMinutes} min`;
    document.getElementById('algorithmUsed').textContent = algorithm_used;

    // Path visualization
    const pathViz = document.getElementById('pathVisualization');
    if (pathViz) {
        pathViz.innerHTML = path.map((node, i) => {
            let html = `<div class="path-node">${node}</div>`;
            if (i < path.length - 1) {
                html += '<span class="path-arrow">→</span>';
            }
            return html;
        }).join('');
    }

    // Reasoning
    const reasoningPanel = document.getElementById('reasoningPanel');
    if (reasoningPanel && reasoning?.explanations) {
        reasoningPanel.innerHTML = '<h3>🧠 AI Reasoning</h3>' + 
            reasoning.explanations.map(exp => 
                `<div class="reasoning-item ${exp.type}"><strong>${exp.type.toUpperCase()}:</strong> ${exp.message}</div>`
            ).join('');
    }

    // Metrics
    const metricsPanel = document.getElementById('metricsPanel');
    if (metricsPanel) {
        const costIncreasePercent = ((adjustedCost / baseDistance - 1) * 100).toFixed(1);
        metricsPanel.innerHTML = `
            <h3>📊 Route Metrics</h3>
            <div class="metrics-grid">
                <div class="metric-item">
                    <div class="metric-value">${baseDistance.toFixed(0)}</div>
                    <div class="metric-label">Base Distance (m)</div>
                </div>
                <div class="metric-item">
                    <div class="metric-value">${adjustedCost.toFixed(2)}</div>
                    <div class="metric-label">Adjusted Cost</div>
                </div>
                <div class="metric-item">
                    <div class="metric-value">${estimatedMinutes}</div>
                    <div class="metric-label">Est. Time (min)</div>
                </div>
                <div class="metric-item">
                    <div class="metric-value">${costIncreasePercent}%</div>
                    <div class="metric-label">Cost Increase</div>
                </div>
                <div class="metric-item">
                    <div class="metric-value">${path.length - 1}</div>
                    <div class="metric-label">Segments</div>
                </div>
                <div class="metric-item">
                    <div class="metric-value">${(metrics?.average_crowd || 1.0).toFixed(1)}</div>
                    <div class="metric-label">Avg Crowd Factor</div>
                </div>
            </div>
        `;
    }
}

// ========================================
// ACCURATE DISTANCE CALCULATION
// ========================================

function calculatePathDistance(path) {
    if (!appState.graph?.edges || path.length < 2) return 0;

    let totalDistance = 0;

    for (let i = 0; i < path.length - 1; i++) {
        const from = path[i];
        const to = path[i + 1];

        for (const edge of appState.graph.edges) {
            if ((edge[0] === from && edge[1] === to) || 
                (edge[1] === from && edge[0] === to)) {
                totalDistance += edge[2];
                break;
            }
        }
    }

    return totalDistance;
}

// ========================================
// EXPORTS
// ========================================

window.handleFindPath = handleFindPath;
window.appState = appState;
