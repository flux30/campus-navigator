/**
 * Campus Graph Visualization - PROFESSIONAL VERSION
 * Intelligent Campus Assistant - AI Project
 */

class CampusGraph {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        this.graph = null;
        this.factors = null;
        this.selectedPath = [];
        this.hoveredNode = null;
        this.nodeRadius = 14;
        this.nodeRadiusHovered = 18;
        
        this.setupCanvas();
        this.setupEventListeners();
        window.addEventListener('resize', () => this.handleResize());
    }

    setupCanvas() {
        this.resize();
    }

    setupEventListeners() {
        this.canvas.addEventListener('mousemove', (e) => this.handleMouseMove(e));
        this.canvas.addEventListener('mouseleave', () => this.handleMouseLeave());
        this.canvas.addEventListener('click', (e) => this.handleClick(e));
    }

    handleResize() {
        this.resize();
    }

    resize() {
        const rect = this.canvas.parentElement.getBoundingClientRect();
        this.canvas.width = rect.width;
        this.canvas.height = rect.height;
        
        if (this.graph) {
            this.calculateScaling();
            this.render();
        }
    }

    setData(graph, factors) {
        this.graph = graph;
        this.factors = factors;
        this.calculateScaling();
        this.render();
    }

    calculateScaling() {
        const nodes = this.graph.nodes;
        const positions = Object.values(nodes);
        
        const minX = Math.min(...positions.map(p => p[0]));
        const maxX = Math.max(...positions.map(p => p[0]));
        const minY = Math.min(...positions.map(p => p[1]));
        const maxY = Math.max(...positions.map(p => p[1]));
        
        const padding = 80;
        const scaleX = (this.canvas.width - 2 * padding) / (maxX - minX || 1);
        const scaleY = (this.canvas.height - 2 * padding) / (maxY - minY || 1);
        
        this.scale = Math.min(scaleX, scaleY);
        this.offsetX = padding - minX * this.scale;
        this.offsetY = padding - minY * this.scale;
    }

    toCanvasCoords(x, y) {
        return [
            x * this.scale + this.offsetX,
            y * this.scale + this.offsetY
        ];
    }

    render() {
        // Clear with dark background
        this.ctx.fillStyle = '#1A1A1F';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);

        // Draw grid
        this.drawGrid();

        // Draw edges first
        this.drawEdges();

        // Draw nodes on top
        this.drawNodes();

        // Tooltip if hovering
        if (this.hoveredNode) {
            this.drawNodeTooltip(this.hoveredNode);
        }
    }

    drawGrid() {
        const gridSize = 50;
        this.ctx.strokeStyle = 'rgba(255, 255, 255, 0.05)';
        this.ctx.lineWidth = 0.5;

        for (let x = 0; x < this.canvas.width; x += gridSize) {
            this.ctx.beginPath();
            this.ctx.moveTo(x, 0);
            this.ctx.lineTo(x, this.canvas.height);
            this.ctx.stroke();
        }

        for (let y = 0; y < this.canvas.height; y += gridSize) {
            this.ctx.beginPath();
            this.ctx.moveTo(0, y);
            this.ctx.lineTo(this.canvas.width, y);
            this.ctx.stroke();
        }
    }

    drawEdges() {
        this.graph.edges.forEach(edge => {
            const [from, to, weight] = edge;
            const [x1, y1] = this.toCanvasCoords(...this.graph.nodes[from]);
            const [x2, y2] = this.toCanvasCoords(...this.graph.nodes[to]);

            const isInPath = this.isEdgeInPath(from, to);

            this.ctx.beginPath();
            this.ctx.moveTo(x1, y1);
            this.ctx.lineTo(x2, y2);

            if (isInPath) {
                this.ctx.strokeStyle = '#1DB954';
                this.ctx.lineWidth = 3;
                this.ctx.lineCap = 'round';
            } else {
                this.ctx.strokeStyle = 'rgba(200, 200, 200, 0.2)';
                this.ctx.lineWidth = 1.5;
            }

            this.ctx.stroke();

            // Weight label
            if (!isInPath) {
                const midX = (x1 + x2) / 2;
                const midY = (y1 + y2) / 2;
                this.ctx.fillStyle = 'rgba(200, 200, 200, 0.5)';
                this.ctx.font = '11px system-ui, -apple-system, sans-serif';
                this.ctx.textAlign = 'center';
                this.ctx.fillText(weight, midX, midY - 8);
            }
        });
    }

    drawNodes() {
        Object.entries(this.graph.nodes).forEach(([name, pos]) => {
            const [x, y] = this.toCanvasCoords(...pos);
            const isInPath = this.selectedPath.includes(name);
            const isHovered = this.hoveredNode === name;
            const crowdLevel = this.factors?.crowd[name] || 1.0;
            const hasEvent = this.factors?.event_nodes?.includes(name);

            // Determine color
            let fillColor = '#252530';
            if (hasEvent) {
                fillColor = '#EF4444';
            } else if (crowdLevel > 1.5) {
                fillColor = '#F59E0B';
            } else if (crowdLevel > 1.2) {
                fillColor = '#FBBF24';
            } else if (isInPath) {
                fillColor = '#1DB954';
            }

            const radius = isHovered ? this.nodeRadiusHovered : this.nodeRadius;

            // Draw node
            this.ctx.beginPath();
            this.ctx.arc(x, y, radius, 0, 2 * Math.PI);
            this.ctx.fillStyle = fillColor;
            this.ctx.fill();

            // Border
            this.ctx.strokeStyle = isInPath || isHovered ? '#1DB954' : 'rgba(255, 255, 255, 0.2)';
            this.ctx.lineWidth = isInPath ? 2 : 1.5;
            this.ctx.stroke();

            // Glow
            if (isInPath || isHovered) {
                this.ctx.shadowBlur = 15;
                this.ctx.shadowColor = '#1DB954';
                this.ctx.beginPath();
                this.ctx.arc(x, y, radius + 2, 0, 2 * Math.PI);
                this.ctx.strokeStyle = '#1DB954';
                this.ctx.lineWidth = 1;
                this.ctx.stroke();
                this.ctx.shadowBlur = 0;
            }

            // Label - PROFESSIONAL TEXT RENDERING
            this.ctx.fillStyle = '#FFFFFF';
            this.ctx.font = '600 12px system-ui, -apple-system, sans-serif';
            this.ctx.textAlign = 'center';
            this.ctx.textBaseline = 'top';
            
            // Draw with high contrast
            this.ctx.fillText(name, x, y + 24);
        });
    }

    drawNodeTooltip(nodeName) {
        const pos = this.graph.nodes[nodeName];
        const [x, y] = this.toCanvasCoords(...pos);
        const crowd = this.factors?.crowd[nodeName] || 1.0;
        const hasEvent = this.factors?.event_nodes?.includes(nodeName);

        const tooltipWidth = 180;
        const tooltipHeight = hasEvent ? 90 : 70;
        const tooltipX = Math.max(10, Math.min(x - tooltipWidth / 2, this.canvas.width - tooltipWidth - 10));
        const tooltipY = Math.max(10, y - this.nodeRadiusHovered - tooltipHeight - 15);

        // Background
        this.ctx.fillStyle = 'rgba(26, 26, 31, 0.95)';
        this.ctx.fillRect(tooltipX, tooltipY, tooltipWidth, tooltipHeight);

        // Border
        this.ctx.strokeStyle = '#1DB954';
        this.ctx.lineWidth = 1;
        this.ctx.strokeRect(tooltipX, tooltipY, tooltipWidth, tooltipHeight);

        // Text
        this.ctx.fillStyle = '#FFFFFF';
        this.ctx.font = 'bold 12px system-ui, -apple-system, sans-serif';
        this.ctx.textAlign = 'left';
        this.ctx.textBaseline = 'top';
        this.ctx.fillText(nodeName, tooltipX + 12, tooltipY + 8);

        this.ctx.font = '11px system-ui, -apple-system, sans-serif';
        this.ctx.fillStyle = '#B3B3B3';
        this.ctx.fillText(`Crowd: ${(crowd * 100).toFixed(0)}%`, tooltipX + 12, tooltipY + 28);

        if (hasEvent) {
            this.ctx.fillStyle = '#EF4444';
            this.ctx.fillText('🎯 Event Active', tooltipX + 12, tooltipY + 48);
        }
    }

    isEdgeInPath(from, to) {
        for (let i = 0; i < this.selectedPath.length - 1; i++) {
            if ((this.selectedPath[i] === from && this.selectedPath[i + 1] === to) ||
                (this.selectedPath[i] === to && this.selectedPath[i + 1] === from)) {
                return true;
            }
        }
        return false;
    }

    highlightPath(path) {
        this.selectedPath = path;
        this.render();
    }

    clearPath() {
        this.selectedPath = [];
        this.render();
    }

    handleMouseMove(e) {
        const rect = this.canvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        let hoveredNode = null;
        Object.entries(this.graph.nodes).forEach(([name, pos]) => {
            const [nodeX, nodeY] = this.toCanvasCoords(...pos);
            const distance = Math.sqrt((x - nodeX) ** 2 + (y - nodeY) ** 2);

            if (distance < this.nodeRadiusHovered + 5) {
                hoveredNode = name;
            }
        });

        if (hoveredNode !== this.hoveredNode) {
            this.hoveredNode = hoveredNode;
            this.canvas.style.cursor = hoveredNode ? 'pointer' : 'default';
            this.render();
        }
    }

    handleMouseLeave() {
        this.hoveredNode = null;
        this.canvas.style.cursor = 'default';
        this.render();
    }

    handleClick(e) {
        if (this.hoveredNode) {
            const event = new CustomEvent('nodeClicked', {
                detail: { node: this.hoveredNode }
            });
            this.canvas.dispatchEvent(event);
        }
    }
}

window.CampusGraph = CampusGraph;
