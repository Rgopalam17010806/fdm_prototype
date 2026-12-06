from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from .models import Attendees, DashboardItem
from .viewmodels import DashboardViewModel

views = Blueprint('views', __name__)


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
    comments = [r.label for r in rows if r.section == "comment"]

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