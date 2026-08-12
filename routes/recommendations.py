from flask import Blueprint, render_template, request, flash
from services.graph_service import GraphService
from services.recommendation_service import RecommendationService

recommendations_bp = Blueprint("recommendations", __name__)

@recommendations_bp.route("/recommendations/jobs")
def job_recommendations():
    person_id = request.args.get("person_id", "").strip()
    all_people = [item["person"] for item in GraphService.get_people_directory(per_page=200)["people"]]
    
    selected_person = None
    recommended_jobs = []

    if person_id:
        profile = GraphService.get_person_profile(person_id)
        if profile:
            selected_person = profile["person"]
            recommended_jobs = RecommendationService.get_job_recommendations(person_id)

    return render_template(
        "recommendations.html",
        people=all_people,
        selected_person=selected_person,
        selected_person_id=person_id,
        jobs=recommended_jobs
    )

@recommendations_bp.route("/analytics/skill-gap")
def skill_gap_analyzer():
    person_id = request.args.get("person_id", "").strip()
    job_id = request.args.get("job_id", "").strip()

    all_people = [item["person"] for item in GraphService.get_people_directory(per_page=200)["people"]]
    all_jobs = GraphService.get_all_jobs()

    analysis = None
    if person_id and job_id:
        analysis = RecommendationService.analyze_skill_gap(person_id, job_id)

    return render_template(
        "skill_gap.html",
        people=all_people,
        jobs=all_jobs,
        person_id=person_id,
        job_id=job_id,
        analysis=analysis
    )

@recommendations_bp.route("/recommendations/friends")
def friend_recommendations():
    person_id = request.args.get("person_id", "").strip()
    all_people = [item["person"] for item in GraphService.get_people_directory(per_page=200)["people"]]

    selected_person = None
    friends = []

    if person_id:
        profile = GraphService.get_person_profile(person_id)
        if profile:
            selected_person = profile["person"]
            friends = RecommendationService.get_friend_recommendations(person_id)

    return render_template(
        "friend_recommendations.html",
        people=all_people,
        selected_person=selected_person,
        selected_person_id=person_id,
        friends=friends
    )

@recommendations_bp.route("/analytics/career-path")
def career_path_explorer():
    start_skill = request.args.get("start_skill", "").strip()
    target_skill = request.args.get("target_skill", "").strip()

    skills = GraphService.get_all_skills()
    path = None

    if start_skill and target_skill:
        path = RecommendationService.explore_career_path(start_skill, target_skill)

    return render_template(
        "career_path.html",
        skills=skills,
        start_skill=start_skill,
        target_skill=target_skill,
        path=path
    )
