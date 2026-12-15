"""Shared feature set, mapped from REAL BRFSS columns (inspected in LLCP2023.XPT and LLCP2022.XPT).

Codes follow the BRFSS codebooks: 7/77 = don't know, 9/99 = refused -> NaN.
Only columns present in BOTH years are used for diabetes and cardiovascular (tested on BRFSS 2022).
Training years: 2021, 2023, 2024, 2025. Test year: 2022 (never trained on).
Blood-pressure and cholesterol questions exist in odd years only (2021, 2023, 2025) -> hypertension is tested on a 20% hold-out of those years.
"""
import numpy as np
import pandas as pd

ALCOHOL_ALIASES = ["_RFDRHV7", "_RFDRHV8", "_RFDRHV9"]  # same question, renamed across years
RAW_COLUMNS = ["_AGE80", "SEXVAR", "_BMI5", "_SMOKER3", "_TOTINDA", *ALCOHOL_ALIASES, "GENHLTH", "CHCKDNY2",
               "DIABETE4", "CVDINFR4", "CVDCRHD4", "CVDSTRK3", "BPHIGH6", "_RFCHOL3",
               "MENTHLTH", "ADDEPEV3"]

BASE_FEATURES = ["age", "sex_male", "bmi", "smoker_current", "smoker_former", "physically_active",
                 "heavy_alcohol", "general_health", "kidney_disease",
                 "poor_mental_days", "depression"]  # mental health: days of poor mental health in the past 30, ever told depression

CONDITIONS = {
    "diabetes": {"features": BASE_FEATURES, "test": "brfss2022"},
    "cardiovascular": {"features": BASE_FEATURES + ["diabetes"], "test": "brfss2022"},
    "hypertension": {"features": BASE_FEATURES + ["diabetes", "high_cholesterol"], "test": "train_years_holdout"},
}


def _yes_no(s: pd.Series, yes=1, no=2) -> pd.Series:
    return pd.Series(np.where(s == yes, 1.0, np.where(s == no, 0.0, np.nan)), index=s.index)


def map_brfss(raw: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(index=raw.index)
    out["age"] = raw["_AGE80"]
    out["sex_male"] = _yes_no(raw["SEXVAR"], 1, 2)
    out["bmi"] = raw["_BMI5"] / 100
    smk = raw["_SMOKER3"]  # 1,2 current · 3 former · 4 never · 9 missing
    out["smoker_current"] = np.where(smk.isin([1, 2]), 1.0, np.where(smk.isin([3, 4]), 0.0, np.nan))
    out["smoker_former"] = np.where(smk == 3, 1.0, np.where(smk.isin([1, 2, 4]), 0.0, np.nan))
    out["physically_active"] = _yes_no(raw["_TOTINDA"], 1, 2)
    alc = next(raw[c] for c in ALCOHOL_ALIASES if c in raw)
    out["heavy_alcohol"] = _yes_no(alc, 2, 1)  # 2 = yes heavy drinker
    out["general_health"] = raw["GENHLTH"].where(raw["GENHLTH"].between(1, 5))
    out["kidney_disease"] = _yes_no(raw["CHCKDNY2"])
    m = raw["MENTHLTH"]  # 1-30 days · 88 none · 77/99 missing
    out["poor_mental_days"] = np.where(m == 88, 0.0, np.where(m.between(1, 30), m, np.nan))
    out["depression"] = _yes_no(raw["ADDEPEV3"])

    d = raw["DIABETE4"]  # 1 yes · 2 pregnancy only · 3 no · 4 prediabetes
    out["diabetes"] = np.where(d.isin([1, 4]), 1.0, np.where(d.isin([2, 3]), 0.0, np.nan))

    cv = raw[["CVDINFR4", "CVDCRHD4", "CVDSTRK3"]]
    out["cardiovascular"] = np.where((cv == 1).any(axis=1), 1.0, np.where((cv == 2).all(axis=1), 0.0, np.nan))

    if "BPHIGH6" in raw:  # 1 yes · 2 pregnancy only · 3 no · 4 borderline
        b = raw["BPHIGH6"]
        out["hypertension"] = np.where(b == 1, 1.0, np.where(b.isin([2, 3, 4]), 0.0, np.nan))
    if "_RFCHOL3" in raw:  # 1 no · 2 yes
        out["high_cholesterol"] = _yes_no(raw["_RFCHOL3"], 2, 1)
    return out
