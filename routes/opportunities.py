from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import Opportunity
from extensions import db

opp_bp = Blueprint("opp", __name__)

ALLOWED = [
    "Technology",
    "Business",
    "Design",
    "Marketing",
    "Data Science",
    "Other"
]


# -------- GET ALL ----------
@opp_bp.route("/opportunities", methods=["GET"])
@login_required
def get_all():
    data = Opportunity.query.filter_by(admin_id=current_user.id).all()

    result = []

    for row in data:
        result.append({
            "id": row.id,
            "name": row.name,
            "duration": row.duration,
            "start_date": row.start_date,
            "description": row.description,
            "skills": row.skills,
            "category": row.category,
            "future_opportunities": row.future_opportunities,
            "max_applicants": row.max_applicants
        })

    return jsonify(result), 200


# -------- ADD ----------
@opp_bp.route("/opportunities", methods=["POST"])
@login_required
def add():
    data = request.get_json()

    if data["category"] not in ALLOWED:
        return jsonify({"error": "Invalid category"}), 400

    obj = Opportunity(
        name=data["name"],
        duration=data["duration"],
        start_date=data["start_date"],
        description=data["description"],
        skills=data["skills"],
        category=data["category"],
        future_opportunities=data["future_opportunities"],
        max_applicants=data.get("max_applicants"),
        admin_id=current_user.id
    )

    db.session.add(obj)
    db.session.commit()

    return jsonify({"message": "Added successfully"}), 201


# -------- GET ONE ----------
@opp_bp.route("/opportunities/<int:id>", methods=["GET"])
@login_required
def get_one(id):
    row = Opportunity.query.filter_by(
        id=id,
        admin_id=current_user.id
    ).first()

    if not row:
        return jsonify({"error": "Not found"}), 404

    return jsonify({
        "id": row.id,
        "name": row.name,
        "duration": row.duration,
        "start_date": row.start_date,
        "description": row.description,
        "skills": row.skills,
        "category": row.category,
        "future_opportunities": row.future_opportunities,
        "max_applicants": row.max_applicants
    })


# -------- UPDATE ----------
@opp_bp.route("/opportunities/<int:id>", methods=["PUT"])
@login_required
def update(id):
    row = Opportunity.query.filter_by(
        id=id,
        admin_id=current_user.id
    ).first()

    if not row:
        return jsonify({"error": "Not found"}), 404

    data = request.get_json()

    row.name = data["name"]
    row.duration = data["duration"]
    row.start_date = data["start_date"]
    row.description = data["description"]
    row.skills = data["skills"]
    row.category = data["category"]
    row.future_opportunities = data["future_opportunities"]
    row.max_applicants = data.get("max_applicants")

    db.session.commit()

    return jsonify({"message": "Updated"}), 200


# -------- DELETE ----------
@opp_bp.route("/opportunities/<int:id>", methods=["DELETE"])
@login_required
def delete(id):
    row = Opportunity.query.filter_by(
        id=id,
        admin_id=current_user.id
    ).first()

    if not row:
        return jsonify({"error": "Not found"}), 404

    db.session.delete(row)
    db.session.commit()

    return jsonify({"message": "Deleted"}), 200