import json
from pathlib import Path
from flask import Blueprint, jsonify, render_template, request
from flask_login import login_required, current_user
from .models import Attendees, DashboardItem
from .viewmodels import DashboardViewModel

views = Blueprint('views', __name__)
BASE_DIR = Path(__file__).resolve().parent.parent
COMMENTS_FILE = BASE_DIR / "init_data" / "comments.json"


def _load_json_comments():
    if not COMMENTS_FILE.exists():
        return []
    with COMMENTS_FILE.open(encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        return []
    normalized = []
    for item in data:
        if isinstance(item, dict):
            normalized.append({
                "author": str(item.get("author", "")).strip(),
                "meta": str(item.get("meta", "")).strip(),
                "text": str(item.get("text", "")).strip(),
            })
    return [c for c in normalized if c["text"]]


def build_dashboard_view_model():
    rows = DashboardItem.query.all()
    kpis = [{"label": r.label, "value": r.value} for r in rows if r.section == "kpi"]
    feedback = [
        {"label": r.label, "value": r.value, "percent": r.percent}
        for r in rows if r.section == "feedback"
    ]
    interests = [
        {"label": r.label, "value": r.value, "percent": r.percent}
        for r in rows if r.section == "interest"
    ]
    comments = _load_json_comments()
    if not comments:
        comments = [
            {"author": "", "meta": "", "text": r.label}
            for r in rows if r.section == "comment"
        ]

    return DashboardViewModel(
        kpis=kpis,
        feedback=feedback,
        interests=interests,
        comments=comments,
    )


@views.route('/')
def index():
    return render_template('home.html', user=current_user)


@views.route('/dashboard')
@login_required
def dashboard():
    dashboard_vm = build_dashboard_view_model()

    all_attendees = Attendees.query.order_by(Attendees.reg_id.asc()).all()
    selected_segment = (request.args.get("segment") or "All").strip()
    search_query = (request.args.get("q") or "").strip().lower()

    segments = ["All"] + sorted({
        a.segment for a in all_attendees if a.segment
    })

    filtered = []
    for row in all_attendees:
        matches_segment = (
            selected_segment == "All" or row.segment == selected_segment
        )
        haystack = " ".join([
            row.reg_id or "",
            row.name or "",
            row.course or "",
            row.interests or "",
            row.segment or "",
            row.status or "",
        ]).lower()
        matches_query = not search_query or search_query in haystack

        if matches_segment and matches_query:
            filtered.append(row)

    consented_count = sum(
        1 for a in all_attendees if (a.consent or "").lower() == "yes"
    )

    return render_template(
        'dashboard.html',
        user=current_user,
        dashboard=dashboard_vm,
        attendees=filtered,
        total_count=len(all_attendees),
        consented_count=consented_count,
        segments=segments,
        selected_segment=selected_segment,
        search_query=request.args.get("q", ""),
    )


@views.route('/api/assistant', methods=['POST'])
@login_required
def assistant_chat():
    payload = request.get_json(silent=True) or {}
    question = (payload.get("message") or "").strip()
    if not question:
        return jsonify({
            "reply": "Ask me about AI, Data Science, or Software Engineering roles, application resources, or next steps after the fair."
        })

    q = question.lower()

    if "ai" in q or "artificial intelligence" in q or "machine learning" in q or "llm" in q:
        reply = (
            "For AI and machine learning pathways, students typically benefit from strong Python skills, "
            "practical data/model projects, and clear examples of how you evaluated your work. "
            "You'll only receive AI-relevant roles and resources if AI is selected in your interests—or I can pass this question to a team member."
        )
    elif "data science" in q or "data" in q or "sql" in q or "analytics" in q:
        reply = (
            "Data Science and analytics tracks focus on data cleaning, SQL/querying, statistical thinking, "
            "and turning datasets into clear insights. I can pass specific role questions to the careers team."
        )
    elif "software" in q or "developer" in q or "coding" in q or "engineering" in q or "programme" in q or "program" in q:
        reply = (
            "Software engineering and technical pathways look for clean code habits, teamwork, and real build projects "
            "(web apps, APIs, or tools). For specific programme eligibility or dates, I can pass you to a member of the team."
        )
    elif "resource" in q or "prep" in q or "interview" in q or "cv" in q or "resume" in q:
        reply = (
            "A good post-fair checklist is: review the notes from your stand chat, tailor follow-up projects to your chosen interest area, "
            "and check the resources shared with your interest group. For tailored 1-to-1 advice, I can pass you to the team."
        )
    else:
        reply = (
            "I can help with general questions about AI, Data Science, and Software Engineering pathways or prep resources. "
            "For anything specific to your registration or conversation with a rep, I can pass you to a member of the team."
        )

    return jsonify({"reply": reply})