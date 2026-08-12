from flask import Blueprint, render_template
from services.graph_service import GraphService
from database.connection import db_manager

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/")
def index():
    summary = GraphService.get_dashboard_summary()
    is_mock = db_manager.is_mock_mode()
    return render_template(
        "index.html",
        counts=summary["counts"],
        top_skills=summary["top_skills"],
        top_connectors=summary["top_connectors"],
        is_mock_mode=is_mock
    )
