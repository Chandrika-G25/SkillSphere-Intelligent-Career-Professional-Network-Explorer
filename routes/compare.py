from flask import Blueprint, render_template

compare_bp = Blueprint("compare", __name__)

@compare_bp.route("/compare")
def sql_vs_cypher():
    return render_template("sql_vs_cypher.html")
