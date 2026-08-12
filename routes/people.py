from flask import Blueprint, render_template, request
from services.graph_service import GraphService

people_bp = Blueprint("people", __name__)

@people_bp.route("/people")
def directory():
    query = request.args.get("q", "").strip()
    designation = request.args.get("designation", "").strip()
    city = request.args.get("city", "").strip()
    page = request.args.get("page", 1, type=int)

    result = GraphService.get_people_directory(
        query=query, designation=designation, city=city, page=page, per_page=12
    )

    return render_template(
        "people.html",
        people=result["people"],
        total=result["total"],
        page=result["page"],
        total_pages=result["total_pages"],
        query=query,
        designation=designation,
        city=city
    )

@people_bp.route("/people/<person_id>")
def detail(person_id):
    profile = GraphService.get_person_profile(person_id)
    if not profile or not profile.get("person"):
        return render_template("404.html", message=f"Professional with ID '{person_id}' not found."), 404

    return render_template(
        "person_detail.html",
        person=profile["person"],
        company=profile.get("company"),
        skills=profile.get("skills", []),
        certifications=profile.get("certifications", []),
        connections=profile.get("connections", [])
    )
