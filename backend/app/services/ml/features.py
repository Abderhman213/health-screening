"""Questionnaire answers -> the exact feature rows the trained models expect (see ml/feature_map.py)."""
import math

from ...schemas import Answers

LABELS = {
    "age": "Age", "sex_male": "Sex", "bmi": "Body mass index", "smoker_current": "Current smoking",
    "smoker_former": "Past smoking", "physically_active": "Physical activity", "heavy_alcohol": "Heavy alcohol use",
    "general_health": "Self-rated health", "kidney_disease": "Kidney disease", "diabetes": "Diabetes",
    "high_cholesterol": "High cholesterol", "poor_mental_days": "Mental health", "depression": "Depression",
    "Gender": "Sex", "Age": "Age", "family_history_with_overweight": "Family history of overweight",
    "FAVC": "High-calorie food", "FCVC": "Vegetables", "NCP": "Main meals a day", "CAEC": "Snacking",
    "SMOKE": "Smoking", "CH2O": "Water a day", "SCC": "Calorie monitoring", "FAF": "Physical activity",
    "TUE": "Screen time", "CALC": "Alcohol", "MTRANS": "Transport",
}


def bmi_of(a: Answers) -> float:
    return round(a.weight_kg / (a.height_cm / 100) ** 2, 1)


def brfss_row(a: Answers) -> dict:
    return {
        "age": min(a.age, 80), "sex_male": float(a.sex == "male"), "bmi": bmi_of(a),
        "smoker_current": float(a.smoking == "current"), "smoker_former": float(a.smoking == "former"),
        "physically_active": float(a.physically_active), "heavy_alcohol": float(a.heavy_alcohol),
        "general_health": float(a.general_health), "kidney_disease": float(a.kidney_disease),
        "diabetes": math.nan if a.diabetes_known is None else float(a.diabetes_known),
        "poor_mental_days": math.nan if a.poor_mental_days is None else float(a.poor_mental_days),
        "depression": math.nan if a.depression_known is None else float(a.depression_known),
        "high_cholesterol": math.nan if a.high_cholesterol is None else float(a.high_cholesterol),
    }


def yn(b: bool) -> str:
    return "yes" if b else "no"


def uci_row(a: Answers) -> dict:
    return {
        "Gender": "Male" if a.sex == "male" else "Female", "Age": float(a.age),
        "family_history_with_overweight": yn(a.family_history_overweight), "FAVC": yn(a.high_calorie_food_often),
        "FCVC": float(a.vegetables_freq), "NCP": float(a.main_meals), "CAEC": a.snacking,
        "SMOKE": yn(a.smoking == "current"), "CH2O": float(a.water_litres), "SCC": yn(a.monitors_calories),
        "FAF": float(a.activity_days), "TUE": float(a.screen_hours), "CALC": a.alcohol_freq, "MTRANS": a.transport,
    }
