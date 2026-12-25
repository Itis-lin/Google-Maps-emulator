from typing import Any
from flask import Flask, request, jsonify
from src.graph import Graph


def create_app(graph: Graph, routing_engine: Any = None):
    app = Flask(__name__)

    @app.route('/stats', methods=['GET'])
    def get_stats():
        return jsonify(graph.get_stats())

    @app.route('/route', methods=['GET'])
    def compute_route():
        try:
            start = int(request.args.get('start', ''))
            goal = int(request.args.get('goal', ''))
        except ValueError:
            return jsonify({"error": "Invalid start or goal node ID"}), 400

        mode = request.args.get('mode', 'distance')
        avoid_highways = request.args.get('avoid_highways', 'false').lower() == 'true'

        if start not in graph.nodes or goal not in graph.nodes:
            return jsonify({"error": "Start or goal node does not exist in graph"}), 404

        if routing_engine is None:
            return jsonify({
                "message": "Graph nodes verified. Routing engine not connected yet.",
                "start": start,
                "goal": goal
            }), 200

        path, cost, visited_count = routing_engine(
            graph, start, goal, weight_mode=mode, avoid_highways=avoid_highways
        )

        return jsonify({
            "status": "success",
            "path": path,
            "cost": round(cost, 2),
            "visited_nodes": visited_count,
            "unit": "meters" if mode == "distance" else "seconds"
        })

    return app
