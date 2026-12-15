# Phase 1 — Model evaluation report (v2, larger data)

Screening models, not diagnosis. Thresholds are set on a validation split so that recall is at least 80% (missing an at-risk person costs more than a false alarm), then frozen before testing.

## Test results

| Condition | Chosen model | Test set | ROC-AUC | Recall | Precision | F1 | Brier | Test n (positives) | ROC-AUC with 2023 only |
|---|---|---|---|---|---|---|---|---|---|
| diabetes | xgboost | brfss2022 | 0.7981 | 0.7916 | 0.3079 | 0.4434 | 0.1125 | 444,045 (71,487) | 0.7966 |
| cardiovascular | xgboost | brfss2022 | 0.8228 | 0.7838 | 0.269 | 0.4006 | 0.0871 | 439,952 (52,256) | 0.8212 |
| hypertension | xgboost | train_years_holdout | 0.806 | 0.8037 | 0.6148 | 0.6966 | 0.1755 | 244,000 (99,262) | 0.807 |
| obesity | xgboost | uci_obesity_holdout_20pct | 0.9553 | 0.759 | 0.9487 | 0.8433 | 0.0794 | 423 (195) | 0.9553 |

## Validation ROC-AUC by candidate

| Condition | logistic_regression | random_forest | xgboost |
|---|---|---|---|
| diabetes | 0.7868 | 0.7928 | 0.7956 |
| cardiovascular | 0.8188 | 0.8193 | 0.8218 |
| hypertension | 0.8005 | 0.8033 | 0.8062 |
| obesity | 0.8535 | — | 0.9646 |

## Data and splits

- Training pool: CDC BRFSS 2021, 2023, 2024 and 2025 (1,685,844 respondents, up from 433,323 with 2023 alone), fixed seed 42, stratified by year: 70% train, 10% validation, 20% hold-out.
- Diabetes and cardiovascular: tested on BRFSS 2022 (445,132 different respondents), never used for training or tuning.
- Hypertension: tested on the pooled hold-out, because BRFSS 2022 and 2024 have no blood-pressure or cholesterol question (it is asked in odd years only).
- Heavy alcohol use is named _RFDRHV7 (2021), _RFDRHV8 (2022, 2023) and _RFDRHV9 (2024, 2025); the three are mapped to one feature.
- Obesity: BMI class by WHO rules, plus a lifestyle model on UCI Obesity Levels (id 544, 2,111 rows, 77% synthetic by the dataset authors), tested on a 20% hold-out. No larger public source with the same lifestyle questions was found.

## What the extra data changed

Four times more training rows moved ROC-AUC by under 0.002 per condition. The limit is the number of features the questionnaire can collect, not the amount of data. Adding a feature (for example measured blood pressure, waist size or family history) would help more than adding years.

## Features (only columns that exist in the real files)

Age, sex, BMI, current smoker, former smoker, physical activity, heavy alcohol use, self-rated general health, kidney disease; plus known diabetes (cardiovascular, hypertension models) and high cholesterol (hypertension model).

## Limits

- Precision is low for diabetes (~0.31) and cardiovascular (~0.27) at 80% recall: many people flagged will not have the condition. This is expected for screening and is why results say "see a doctor" rather than a diagnosis.
- The obesity lifestyle model reached recall 0.76 on its test split (below the 0.80 target) because its validation split is small.
- BRFSS answers are self-reported.
