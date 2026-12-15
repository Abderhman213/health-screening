"""Phase 1: train one model per condition, pick by ROC-AUC with recall held at >= 80%, save bundles.

Splits (fixed seed, made BEFORE any training):
  BRFSS 2021+2023+2024+2025 (pooled, stratified by year) -> 70% train / 10% validation (threshold + model choice) / 20% hold-out
  diabetes, cardiovascular -> tested on BRFSS 2022 (different people, never used for training or tuning)
  hypertension -> tested on the pooled hold-out (2022 has no blood-pressure question)
"""
import json
import time
from datetime import UTC, datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, f1_score, precision_recall_curve, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

from feature_map import CONDITIONS

SEED, TARGET_RECALL = 42, 0.80
TRAIN_YEARS = (2021, 2023, 2024, 2025)
HERE = Path(__file__).parent
VERSION = "2.0.0"


def candidates():
    return {
        "logistic_regression": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                                             LogisticRegression(max_iter=1000)),
        "random_forest": make_pipeline(SimpleImputer(strategy="median"),
                                       RandomForestClassifier(n_estimators=150, max_depth=12, min_samples_leaf=50,
                                                              n_jobs=2, random_state=SEED)),
        "xgboost": make_pipeline(XGBClassifier(n_estimators=400, learning_rate=0.05, max_depth=6, subsample=0.8,
                                               colsample_bytree=0.8, tree_method="hist", n_jobs=2, random_state=SEED)),
    }


def threshold_for_recall(y, p, target=TARGET_RECALL):
    prec, rec, thr = precision_recall_curve(y, p)
    ok = np.where(rec[:-1] >= target)[0]
    return float(thr[ok[-1]]) if len(ok) else float(thr[0])


def threshold_for_precision(y, p, target=0.5, floor=0.0):
    prec, rec, thr = precision_recall_curve(y, p)
    ok = np.where(prec[:-1] >= target)[0]
    return max(float(thr[ok[0]]) if len(ok) else 0.5, floor)


def evaluate(y, p, thr):
    pred = (p >= thr).astype(int)
    frac_pos, mean_pred = calibration_curve(y, p, n_bins=10, strategy="quantile")
    return {"roc_auc": round(roc_auc_score(y, p), 4), "recall": round(recall_score(y, pred), 4),
            "precision": round(precision_score(y, pred), 4), "f1": round(f1_score(y, pred), 4),
            "brier": round(brier_score_loss(y, p), 4), "n": int(len(y)), "positives": int(y.sum()),
            "calibration": {"predicted": mean_pred.round(3).tolist(), "observed": frac_pos.round(3).tolist()}}


def main():
    d23 = pd.concat([pd.read_parquet(HERE / f"data/brfss{y}.parquet") for y in TRAIN_YEARS], ignore_index=True)
    d22 = pd.read_parquet(HERE / "data/brfss2022.parquet")
    idx = np.arange(len(d23))
    train_idx, rest = train_test_split(idx, test_size=0.30, random_state=SEED, stratify=d23["year"])
    val_idx, hold_idx = train_test_split(rest, test_size=2 / 3, random_state=SEED)
    report = {}
    for cond, cfg in CONDITIONS.items():
        feats = cfg["features"]
        def xy(df):
            df = df[df[cond].notna()]
            return df[feats], df[cond].astype(int)
        Xtr, ytr = xy(d23.iloc[train_idx]); Xva, yva = xy(d23.iloc[val_idx])
        Xte, yte = xy(d22 if cfg["test"] == "brfss2022" else d23.iloc[hold_idx])
        results = {}
        for name, model in candidates().items():
            t = time.time()
            fit_X, fit_y = (Xtr.sample(150_000, random_state=SEED), None) if name == "random_forest" else (Xtr, ytr)
            fit_y = ytr.loc[fit_X.index] if fit_y is None else fit_y
            model.fit(fit_X, fit_y)
            pva = model.predict_proba(Xva)[:, 1]
            thr = threshold_for_recall(yva, pva)
            results[name] = {"model": model, "val_auc": roc_auc_score(yva, pva), "threshold": thr, "pva": pva}
            print(f"{cond:15s} {name:20s} val ROC-AUC {results[name]['val_auc']:.4f}  ({time.time() - t:.0f}s)")
        best = max(results, key=lambda n: results[n]["val_auc"])
        r = results[best]
        thr_high = threshold_for_precision(yva, r["pva"], 0.5, floor=r["threshold"])
        pte = r["model"].predict_proba(Xte)[:, 1]
        test_metrics = evaluate(yte, pte, r["threshold"])
        report[cond] = {"chosen": best, "test_set": cfg["test"], "threshold": round(r["threshold"], 4),
                        "threshold_high": round(thr_high, 4), "test": test_metrics,
                        "validation_roc_auc": {n: round(v["val_auc"], 4) for n, v in results.items()}}
        joblib.dump({"condition": cond, "version": VERSION, "algorithm": best, "pipeline": r["model"],
                     "features": feats, "threshold": r["threshold"], "threshold_high": thr_high,
                     "metrics": test_metrics, "test_set": cfg["test"],
                     "background": Xtr.sample(200, random_state=SEED)}, HERE / f"models/{cond}.joblib")
        print(f"==> {cond}: {best} test {json.dumps({k: test_metrics[k] for k in ('roc_auc','recall','precision','f1')})}")
    (HERE / "reports/metrics.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
