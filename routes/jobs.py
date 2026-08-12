from flask import Blueprint, render_template, request
from services.graph_service import GraphService

jobs_bp = Blueprint("jobs", __name__)

@jobs_bp.route("/jobs")
def list_jobs():
    jobs = GraphService.get_all_jobs()
    return render_template("jobs.html", jobs=jobs)
