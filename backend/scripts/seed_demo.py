"""Fill the database with made-up demo people so the community dashboard has data for the presentation.

All demo accounts use emails like demo-17@example.com and can be told apart from real users.
Run inside Docker:  docker compose exec backend python scripts/seed_demo.py 150
"""
import random
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import func, select  # noqa: E402

from app.config import settings  # noqa: E402
from app.db import Base, SessionLocal, engine  # noqa: E402
from app.models import FollowUp, Prediction, Screening, User  # noqa: E402
from app.schemas import Answers  # noqa: E402
from app.security import hash_password  # noqa: E402
from app.services.ml import load_models, run_screening  # noqa: E402
from app.services.ml.features import bmi_of  # noqa: E402

FIRST = ["Ahmed", "Mona", "Omar", "Sara", "Youssef", "Nour", "Mahmoud", "Salma", "Karim", "Hana", "Ali", "Mariam"]


def random_answers(rng: random.Random) -> Answers:
    age = rng.choice([rng.randint(18, 24)] * 4 + [rng.randint(25, 70)] * 3)  # mostly students, some staff and community
    sex = rng.choice(["male", "female"])
    height = rng.gauss(174 if sex == "male" else 161, 7)
    weight = rng.gauss(24 + age * 0.06, 4.5) * (height / 100) ** 2
    risky = rng.random() < 0.35
    return Answers(
        age=age, sex=sex, height_cm=round(min(max(height, 140), 205)), weight_kg=round(min(max(weight, 40), 160)),
        smoking=rng.choices(["never", "former", "current"], [6, 1, 3 if risky else 1])[0],
        physically_active=rng.random() > (0.5 if risky else 0.2), heavy_alcohol=rng.random() < 0.03,
        general_health=rng.choices([1, 2, 3, 4, 5], [3, 4, 4, 2 if risky else 1, 1 if risky else 0.2])[0],
        kidney_disease=rng.random() < 0.02, diabetes_known=rng.random() < (0.02 if age < 30 else 0.12),
        high_cholesterol=rng.choice([True, False, False, None]) if age > 30 else rng.choice([False, None]),
        poor_mental_days=rng.choice([0, 0, 0, 2, 5, 10, 15, 30]) if rng.random() > 0.1 else None,
        depression_known=rng.choices([True, False, None], [1, 8, 1])[0],
        family_history_overweight=rng.random() < 0.5, high_calorie_food_often=rng.random() < (0.8 if risky else 0.5),
        vegetables_freq=rng.choice([1, 2, 2, 3]), main_meals=rng.choice([2, 3, 3, 4]),
        snacking=rng.choice(["Sometimes", "Sometimes", "Frequently", "no", "Always"]),
        water_litres=rng.choice([1, 2, 2, 3]), monitors_calories=rng.random() < 0.1,
        activity_days=rng.choice([0, 1, 1, 2, 3] if not risky else [0, 0, 1]), screen_hours=rng.choice([0, 1, 1, 2]),
        alcohol_freq=rng.choice(["no", "no", "no", "Sometimes"]),
        transport=rng.choice(["Public_Transportation", "Public_Transportation", "Walking", "Automobile", "Motorbike"]),
    )


def main(n: int) -> None:
    Base.metadata.create_all(engine)
    load_models(settings.models_dir)
    rng = random.Random(17)
    now = datetime.now(UTC)
    with SessionLocal() as db:
        start = db.scalar(select(func.count(User.id)).where(User.email.like("demo-%@example.com"))) or 0
        pw = hash_password("DemoPass123")
        for i in range(start, start + n):
            a = random_answers(rng)
            u = User(name=f"{rng.choice(FIRST)} (demo {i})", email=f"demo-{i}@example.com", password_hash=pw,
                     age=a.age, sex=a.sex, consented_at=now)
            when = now - timedelta(days=rng.randint(0, 180), hours=rng.randint(0, 23))
            s = Screening(user=u, answers=a.model_dump(), bmi=bmi_of(a), created_at=when)
            for r in run_screening(a):
                p = Prediction(condition=r["condition"], risk_score=r["risk_score"], risk_level=r["risk_level"],
                               top_factors=r["top_factors"])
                if p.risk_level == "high":
                    p.follow_up = FollowUp(status=rng.choice(["open", "open", "contacted", "closed"]))
                s.predictions.append(p)
            db.add(s)
        db.commit()
    print(f"added {n} demo people (demo-{start}..demo-{start + n - 1}@example.com, password DemoPass123)")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 150)
