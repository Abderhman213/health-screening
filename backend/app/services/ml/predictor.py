"""ML module. Loads the trained bundles once at startup and scores a screening.

Kept behind two functions (load_models, run_screening) so it can move to its own service later
without changing the API. Top factors are SHAP values from XGBoost's built-in TreeSHAP (pred_contribs).
"""
import logging
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import xgboost as xgb

from ...schemas import Answers
from .features import LABELS, bmi_of, brfss_row, uci_row

log = logging.getLogger(__name__)
MODELS: dict[str, dict] = {}
BRFSS_CONDITIONS = ("diabetes", "hypertension", "cardiovascular")


def load_models(models_dir: Path) -> None:
    MODELS.clear()
    for path in sorted(Path(models_dir).glob("*.joblib")):
        bundle = joblib.load(path)
        bundle["file_path"] = str(path)
        MODELS[bundle["condition"]] = bundle
        log.info("loaded %s v%s (%s)", bundle["condition"], bundle["version"], bundle["algorithm"])


def _level(score: float, b: dict) -> str:
    return "high" if score >= b["threshold_high"] else "medium" if score >= b["threshold"] else "low"


def _explain(b: dict, X: pd.DataFrame) -> list[tuple[str, float]]:
    """SHAP contribution per ORIGINAL feature (one-hot columns are summed back)."""
    pipe = b["pipeline"]
    model = pipe.steps[-1][1]
    if len(pipe.steps) > 1:
        transform = pipe[:-1]
        Xt = transform.transform(X)
        Xt = Xt.toarray() if hasattr(Xt, "toarray") else Xt
        names = list(transform.get_feature_names_out())
    else:
        Xt, names = X.to_numpy(dtype=float), list(X.columns)
    booster = model.get_booster()
    dm = xgb.DMatrix(np.asarray(Xt, dtype=float), feature_names=booster.feature_names)
    contribs = booster.predict(dm, pred_contribs=True)[0][:-1]
    totals: dict[str, float] = {}
    for name, c in zip(names, contribs):
        base = name.split("__", 1)[-1]
        orig = next((f for f in b["features"] if base == f or base.startswith(f + "_")), base)
        totals[orig] = totals.get(orig, 0.0) + float(c)
    return sorted(totals.items(), key=lambda kv: -abs(kv[1]))[:3]


def _score(b: dict, row: dict) -> tuple[float, list[dict]]:
    X = pd.DataFrame([row])[b["features"]]
    score = float(b["pipeline"].predict_proba(X)[0, 1])
    factors = []
    for f, impact in _explain(b, X):
        v = row[f]
        factors.append({"feature": f, "label": LABELS.get(f, f),
                        "value": None if isinstance(v, float) and np.isnan(v) else v, "impact": round(impact, 4)})
    return score, factors


def run_screening(a: Answers) -> list[dict]:
    """Returns one result per condition: condition, risk_score, risk_level, top_factors, version."""
    out, row = [], brfss_row(a)
    for cond in BRFSS_CONDITIONS:
        b = MODELS[cond]
        if cond == "diabetes" and a.diabetes_known is True:
            out.append({"condition": cond, "risk_score": 1.0, "risk_level": "high", "version": b["version"],
                        "top_factors": [{"feature": "diabetes", "label": "Already diagnosed", "value": 1.0, "impact": 1.0}]})
            continue
        score, factors = _score(b, row)
        out.append({"condition": cond, "risk_score": round(score, 4), "risk_level": _level(score, b),
                    "top_factors": factors, "version": b["version"]})

    # Obesity: WHO BMI class decides "high"; the lifestyle model scores everyone else.
    b, bmi = MODELS["obesity"], bmi_of(a)
    score, factors = _score(b, uci_row(a))
    bmi_factor = {"feature": "bmi", "label": "Body mass index", "value": bmi,
                  "impact": 1.0 if bmi >= 30 else 0.5 if bmi >= 25 else -0.5}  # WHO classes: obese / overweight / normal
    level = "high" if bmi >= 30 else "medium" if bmi >= 25 else _level(score, b)
    out.append({"condition": "obesity", "risk_score": round(max(score, 1.0 if bmi >= 30 else 0.0), 4),
                "risk_level": level, "top_factors": [bmi_factor, *factors[:2]], "version": b["version"]})
    return out
