from flask import Blueprint, render_template, request, jsonify
from services.graph_service import GraphService

network_bp = Blueprint("network", __name__)

@network_bp.route("/network")
def visualizer():
    filter_type = request.args.get("type", "all")
    return render_template("network.html", filter_type=filter_type)

@network_bp.route("/api/graph/data")
def graph_data():
    filter_type = request.args.get("type", "all")
    limit = request.args.get("limit", 100, type=int)
    payload = GraphService.get_network_visualization(filter_type=filter_type, limit=limit)
    return jsonify(payload)
