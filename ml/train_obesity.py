"""Obesity lifestyle model on UCI 'Estimation of Obesity Levels' (id 544).

Height and weight are left out on purpose: BMI already gives the current class (rule-based, WHO);
this model scores lifestyle risk from eating habits and activity only.
Note for the report: 77% of this dataset's rows were generated with SMOTE by its authors.
"""
import json
from datetime import UTC, datetime
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

from train import SEED, evaluate, threshold_for_precision, threshold_for_recall

HERE = Path(__file__).parent
CAT = ["Gender", "family_history_with_overweight", "FAVC", "CAEC", "SMOKE", "SCC", "CALC", "MTRANS"]
NUM = ["Age", "FCVC", "NCP", "CH2O", "FAF", "TUE"]

df = pd.read_csv(HERE / "data/uci_obesity.csv")
y = df["NObeyesdad"].str.startswith("Obesity").astype(int)
X = df[CAT + NUM]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
Xtr, Xva, ytr, yva = train_test_split(Xtr, ytr, test_size=0.125, stratify=ytr, random_state=SEED)

prep = lambda: make_column_transformer((OneHotEncoder(handle_unknown="ignore"), CAT), (StandardScaler(), NUM))
models = {"logistic_regression": make_pipeline(prep(), LogisticRegression(max_iter=2000)),
          "xgboost": make_pipeline(prep(), XGBClassifier(n_estimators=300, learning_rate=0.05, max_depth=4,
                                                         n_jobs=2, random_state=SEED))}
from sklearn.metrics import roc_auc_score
scores = {}
for n, m in models.items():
    m.fit(Xtr, ytr)
    scores[n] = roc_auc_score(yva, m.predict_proba(Xva)[:, 1])
best = max(scores, key=scores.get)
m = models[best]
pva = m.predict_proba(Xva)[:, 1]
thr = threshold_for_recall(yva, pva)
thr_high = threshold_for_precision(yva, pva, 0.5, floor=thr)
metrics = evaluate(yte, m.predict_proba(Xte)[:, 1], thr)
joblib.dump({"condition": "obesity", "version": "2.0.0", "algorithm": best,
             "pipeline": m, "features": CAT + NUM, "threshold": thr, "threshold_high": thr_high, "metrics": metrics,
             "test_set": "uci_obesity_holdout", "background": Xtr.sample(100, random_state=SEED)},
            HERE / "models/obesity.joblib")
rep = json.loads((HERE / "reports/metrics.json").read_text())
rep["obesity"] = {"chosen": best, "test_set": "uci_obesity_holdout_20pct", "threshold": round(thr, 4),
                  "threshold_high": round(thr_high, 4), "test": metrics,
                  "validation_roc_auc": {k: round(v, 4) for k, v in scores.items()}}
(HERE / "reports/metrics.json").write_text(json.dumps(rep, indent=2))
print(best, {k: metrics[k] for k in ("roc_auc", "recall", "precision", "f1")})
