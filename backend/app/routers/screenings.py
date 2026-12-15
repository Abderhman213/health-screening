from typing import Literal

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import Response
from sqlalchemy import func, select

from ..db import DB
from ..models import FollowUp, ModelVersion, Prediction, Screening, User
from ..schemas import Answers, ScreeningOut
from ..security import AnyUser, audit
from ..services.ml import run_screening
from ..services.ml.features import bmi_of
from ..services.report import screening_pdf

router = APIRouter(tags=["screenings"])

QUESTIONNAIRE = [
    {"step": 1, "key": "about", "fields": ["age", "sex", "height_cm", "weight_kg"]},
    {"step": 2, "key": "health", "fields": ["general_health", "diabetes_known", "high_cholesterol", "kidney_disease"]},
    {"step": 3, "key": "habits", "fields": ["smoking", "physically_active", "activity_days", "heavy_alcohol",
                                            "alcohol_freq", "screen_hours", "transport"]},
    {"step": 4, "key": "food", "fields": ["family_history_overweight", "high_calorie_food_often", "vegetables_freq",
                                          "main_meals", "snacking", "water_litres", "monitors_calories"]},
]


@router.get("/questionnaire")
def questionnaire(_: AnyUser):
    return {"steps": QUESTIONNAIRE, "schema": Answers.model_json_schema()}


@router.post("/screenings", response_model=ScreeningOut, status_code=201)
def create_screening(body: Answers, user: AnyUser, db: DB):
    if not user.consented_at:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Consent is required before the first screening")
    active = {m.condition: m.id for m in db.scalars(select(ModelVersion).where(ModelVersion.is_active))}
    s = Screening(user_id=user.id, answers=body.model_dump(), bmi=bmi_of(body))
    for r in run_screening(body):
        p = Prediction(condition=r["condition"], risk_score=r["risk_score"], risk_level=r["risk_level"],
                       top_factors=r["top_factors"], model_id=active.get(r["condition"]))
        if p.risk_level == "high":
            p.follow_up = FollowUp()
        s.predictions.append(p)
    db.add(s)
    db.commit()
    return s


@router.get("/screenings", response_model=list[ScreeningOut])
def my_screenings(user: AnyUser, db: DB):
    """Own history only."""
    return db.scalars(select(Screening).where(Screening.user_id == user.id).order_by(Screening.id.desc())).all()


def _allowed(screening_id: int, user: User, db, staff_ok: bool) -> Screening:
    s = db.get(Screening, screening_id)
    is_owner = s is not None and s.user_id == user.id
    if s is None or not (is_owner or (staff_ok and user.role in ("staff", "admin"))):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Screening not found")
    if not is_owner:
        audit(db, user, "view_screening", f"screening:{s.id}")
        db.commit()
    return s


@router.get("/screenings/{screening_id}", response_model=ScreeningOut)
def get_screening(screening_id: int, user: AnyUser, db: DB):
    """Own data only (staff use the PDF report and the high-risk list)."""
    return _allowed(screening_id, user, db, staff_ok=False)


@router.get("/screenings/{screening_id}/report.pdf")
def report(screening_id: int, user: AnyUser, db: DB, lang: Literal["ar", "en"] = "en"):
    """Individual report in Arabic or English (?lang=ar)."""
    s = _allowed(screening_id, user, db, staff_ok=True)
    community = {c: float(a) for c, a in db.execute(
        select(Prediction.condition, func.avg(Prediction.risk_score)).group_by(Prediction.condition)).all()}
    return Response(screening_pdf(s, lang, community), media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="screening-{s.id}.pdf"'})


@router.get("/benchmarks")
def benchmarks(_: AnyUser, db: DB):
    """Community averages per condition, to compare one person's result with. Aggregates only."""
    rows = db.execute(select(Prediction.condition, func.avg(Prediction.risk_score), func.count(Prediction.id))
                      .group_by(Prediction.condition)).all()
    high = dict(db.execute(select(Prediction.condition, func.count(Prediction.id))
                           .where(Prediction.risk_level == "high").group_by(Prediction.condition)).all())
    return [{"condition": c, "avg_risk": round(float(a), 4), "high_share": round(high.get(c, 0) / n, 4), "n": n}
            for c, a, n in rows]
