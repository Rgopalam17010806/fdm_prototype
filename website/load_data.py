from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
ATTENDEES_FILE = BASE_DIR / "init_data" / "careers_fair_attendees.xlsx"


def _normalize_columns(df):
    df = df.copy()
    df.columns = [str(col).strip().lower() for col in df.columns]
    return df


def load_data(db):
    from .models import Attendees, DashboardItem

    if not ATTENDEES_FILE.exists():
        return

    excel_book = pd.ExcelFile(ATTENDEES_FILE)
    sheet_map = {str(s).strip().lower(): s for s in excel_book.sheet_names}

    attendees_sheet = sheet_map.get("attendees") or sheet_map.get("untitled")
    if attendees_sheet is None and excel_book.sheet_names:
        attendees_sheet = excel_book.sheet_names[0]

    if attendees_sheet is not None:
        df = _normalize_columns(
            pd.read_excel(excel_book, sheet_name=attendees_sheet)
        ).fillna("")
        for _, row in df.iterrows():
            reg_id = str(row.get("reg_id", "")).strip()
            if not reg_id:
                continue

            existing = Attendees.query.filter_by(reg_id=reg_id).first()
            if not existing:
                attendee = Attendees(
                    reg_id=reg_id,
                    name=str(row.get("name", "")).strip(),
                    course=str(row.get("course", "")).strip(),
                    interests=str(row.get("interests", "")).strip(),
                    segment=str(row.get("segment", "")).strip(),
                    consent=str(row.get("consent", "")).strip(),
                    status=str(row.get("status", "")).strip(),
                )
                db.session.add(attendee)

    ratings_sheet = sheet_map.get("ratings")
    if ratings_sheet is not None:
        ratings_df = _normalize_columns(
            pd.read_excel(excel_book, sheet_name=ratings_sheet)
        ).fillna("")
        for _, row in ratings_df.iterrows():
            label = str(row.get("label", "")).strip()
            raw_rating = row.get("rating", "")
            raw_out_of = row.get("out_of", 5)

            if not label or str(raw_rating).strip() == "":
                continue

            try:
                rating_num = float(raw_rating)
                out_of_num = (
                    float(raw_out_of) if str(raw_out_of).strip() != "" else 5.0
                )
                out_of_num = out_of_num if out_of_num > 0 else 5.0
                percent = max(0, min(100, int(round((rating_num / out_of_num) * 100))))
                display_value = f"{rating_num:g}"
            except (ValueError, TypeError):
                percent = 0
                display_value = str(raw_rating).strip()

            existing_rating = DashboardItem.query.filter_by(
                section="feedback", label=label
            ).first()
            if not existing_rating:
                item = DashboardItem(
                    section="feedback",
                    label=label,
                    value=display_value,
                    percent=percent,
                )
                db.session.add(item)

    db.session.commit()