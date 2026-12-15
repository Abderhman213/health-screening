from fastapi import APIRouter, HTTPException
from sqlalchemy import case, extract, func, select

from ..db import DB
from ..models import FollowUp, Prediction, Screening, User
from ..schemas import FollowUpIn
from ..security import Staff, audit

router = APIRouter(tags=["staff"])


@router.get("/staff/high-risk")
def high_risk(user: Staff, db: DB):
    rows = db.execute(
        select(FollowUp, Prediction, Screening, User)
        .join(Prediction, FollowUp.prediction_id == Prediction.id)
        .join(Screening, Prediction.screening_id == Screening.id)
        .join(User, Screening.user_id == User.id)
        .where(FollowUp.status != "closed").order_by(Prediction.risk_score.desc())
    ).all()
    audit(db, user, "view_high_risk_list", f"rows:{len(rows)}")
    db.commit()
    return [{"follow_up_id": f.id, "status": f.status, "note": f.note, "condition": p.condition,
             "risk_score": p.risk_score, "screening_id": s.id, "screened_at": s.created_at,
             "name": u.name, "email": u.email} for f, p, s, u in rows]


@router.patch("/follow-ups/{follow_up_id}")
def update_follow_up(follow_up_id: int, body: FollowUpIn, user: Staff, db: DB):
    f = db.get(FollowUp, follow_up_id)
    if not f:
        raise HTTPException(404, "Follow-up not found")
    f.status, f.note, f.staff_id = body.status, body.note, user.id
    audit(db, user, "update_follow_up", f"follow_up:{f.id}")
    db.commit()
    return {"id": f.id, "status": f.status, "note": f.note}


@router.get("/reports/population")
def population(_: Staff, db: DB):
    """Aggregates only. No names, emails or single records leave this endpoint."""
    age_group = case((User.age < 30, "18-29"), (User.age < 45, "30-44"), (User.age < 60, "45-59"),
                     (User.age >= 60, "60+"), else_="unknown")
    base = select(Prediction.condition, Prediction.risk_level).join(Screening).join(User)
    def grouped(*cols):
        q = base.with_only_columns(Prediction.condition, Prediction.risk_level, *cols, func.count())
        return db.execute(q.group_by(Prediction.condition, Prediction.risk_level, *cols)).all()
    month = (extract("year", Screening.created_at) * 100 + extract("month", Screening.created_at))
    return {
        "total_screenings": db.scalar(select(func.count(Screening.id))),
        "total_people": db.scalar(select(func.count(func.distinct(Screening.user_id)))),
        "by_condition": [{"condition": c, "level": lv, "count": n} for c, lv, n in grouped()],
        "by_age_group": [{"condition": c, "level": lv, "age_group": g, "count": n} for c, lv, g, n in grouped(age_group)],
        "by_sex": [{"condition": c, "level": lv, "sex": s or "unknown", "count": n} for c, lv, s, n in grouped(User.sex)],
        "by_month": [{"month": f"{int(m) // 100}-{int(m) % 100:02d}", "count": n} for m, n in
                     db.execute(select(month, func.count(Screening.id)).group_by(month).order_by(month)).all()],
    }
