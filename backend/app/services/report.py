"""Individual screening report as PDF, in Arabic (RTL) or English."""
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import Align

from ..models import Screening

FONTS = Path(__file__).resolve().parents[1] / "fonts"
TEAL, INK, MUTED = (15, 118, 110), (15, 23, 42), (71, 85, 105)
LEVEL_COLORS = {"low": (21, 128, 61), "medium": (180, 83, 9), "high": (185, 28, 28)}

TEXT = {
    "en": {
        "title": "Health screening report", "screening": "Screening", "bmi": "Body mass index",
        "factors": "Main factors", "risk": "Risk",
        "cond": {"diabetes": "Diabetes", "hypertension": "High blood pressure",
                 "cardiovascular": "Heart and blood vessels", "obesity": "Obesity"},
        "level": {"low": "Low", "medium": "Medium", "high": "High"},
        "advice": {"low": "Keep your healthy habits and repeat the screening every year.",
                   "medium": "Some risk factors can be changed. Talk to the university clinic at your next visit.",
                   "high": "Please book a visit with a doctor soon."},
        "disclaimer": "This is a screening result, not a diagnosis. If any result is high, please see a doctor.",
        "factor": {},
    },
    "ar": {
        "title": "تقرير الفحص الصحي", "screening": "فحص رقم", "bmi": "مؤشر كتلة الجسم",
        "factors": "أهم العوامل", "risk": "نسبة الخطر",
        "cond": {"diabetes": "السكر", "hypertension": "الضغط", "cardiovascular": "القلب والأوعية", "obesity": "السمنة"},
        "level": {"low": "منخفض", "medium": "متوسط", "high": "عالي"},
        "advice": {"low": "كمّل على عاداتك الصحية، واعمل الفحص تاني كل سنة.",
                   "medium": "في عوامل خطر ممكن تتغير. كلّم عيادة الجامعة في أقرب زيارة.",
                   "high": "احجز مع دكتور قريب."},
        "disclaimer": "دي نتيجة فحص أولي ومش تشخيص. لو أي نتيجة عالية، روح لدكتور.",
        "factor": {"Age": "السن", "Sex": "النوع", "Body mass index": "مؤشر كتلة الجسم", "Current smoking": "التدخين",
                   "Past smoking": "التدخين قبل كده", "Physical activity": "النشاط البدني",
                   "Heavy alcohol use": "الكحول", "Self-rated health": "تقييمك لصحتك", "Kidney disease": "الكلى",
                   "Diabetes": "السكر", "High cholesterol": "الكوليسترول", "Already diagnosed": "متشخّص بالفعل",
                   "Family history of overweight": "وزن العيلة", "High-calorie food": "الأكل عالي السعرات",
                   "Vegetables": "الخضار", "Main meals a day": "عدد الوجبات", "Snacking": "الأكل بين الوجبات",
                   "Smoking": "التدخين", "Water a day": "المية", "Calorie monitoring": "متابعة السعرات",
                   "Screen time": "الشاشات", "Alcohol": "الكحول", "Transport": "التنقل",
                   "Mental health": "الصحة النفسية", "Depression": "الاكتئاب"},
    },
}


def screening_pdf(s: Screening, lang: str = "en") -> bytes:
    lang = lang if lang in TEXT else "en"
    tx, rtl = TEXT[lang], lang == "ar"
    align = Align.R if rtl else Align.L

    pdf = FPDF()
    pdf.add_font("ar", "", FONTS / "NotoSansArabic_400Regular.ttf")
    pdf.add_font("ar", "B", FONTS / "NotoSansArabic_700Bold.ttf")
    pdf.add_font("en", "", FONTS / "Inter_400Regular.ttf")
    pdf.add_font("en", "B", FONTS / "Inter_700Bold.ttf")
    main = "ar" if rtl else "en"
    pdf.set_fallback_fonts(["en"] if rtl else ["ar"])
    pdf.set_text_shaping(use_shaping_engine=True, direction="rtl" if rtl else "ltr")
    pdf.add_page()

    def line(text, size=11, bold=False, color=INK, h=7):
        pdf.set_font(main, "B" if bold else "", size)
        pdf.set_text_color(*color)
        pdf.multi_cell(0, h, text, align=align, new_x="LMARGIN", new_y="NEXT")

    line(tx["title"], 18, True, TEAL, 10)
    line(f"{tx['screening']} #{s.id}   ·   {tx['bmi']}: {s.bmi}", 10, color=MUTED)
    pdf.ln(4)
    for p in sorted(s.predictions, key=lambda p: ["diabetes", "hypertension", "cardiovascular", "obesity"].index(p.condition)):
        name = tx["cond"].get(p.condition, p.condition)
        line(f"{name}: {tx['level'][p.risk_level]}  ({round(p.risk_score * 100)}%)", 13, True, LEVEL_COLORS[p.risk_level], 8)
        factors = "، ".join(tx["factor"].get(f["label"], f["label"]) for f in p.top_factors) if rtl \
            else ", ".join(f["label"] for f in p.top_factors)
        line(f"{tx['factors']}: {factors}", 10, color=MUTED, h=6)
        line(tx["advice"][p.risk_level], 10, h=6)
        pdf.ln(3)
    pdf.ln(2)
    pdf.set_draw_color(226, 232, 240)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    pdf.ln(3)
    line(tx["disclaimer"], 10, True, (180, 83, 9), 6)
    return bytes(pdf.output())
