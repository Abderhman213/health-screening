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
        "chart": "Your risk compared with the community average", "you": "You", "avg": "Community average",
        "bmiTitle": "Your body mass index", "bands": ["Underweight", "Normal", "Overweight", "Obese"],
        "details": "Details by condition", "raises": "raises risk", "lowers": "lowers risk",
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
        "chart": "خطرك مقارنةً بمتوسط المجتمع", "you": "أنت", "avg": "متوسط المجتمع",
        "bmiTitle": "مؤشر كتلة الجسم بتاعك", "bands": ["نحافة", "طبيعي", "زيادة وزن", "سمنة"],
        "details": "التفاصيل لكل حالة", "raises": "بيرفع الخطر", "lowers": "بيقلل الخطر",
    },
}


ORDER = ["diabetes", "hypertension", "cardiovascular", "obesity"]
GREY, LIGHT, TEAL = (203, 213, 225), (241, 245, 249), (15, 118, 110)
LOW_BG, MID_BG, HIGH_BG, AI_BG = (220, 252, 231), (254, 243, 199), (254, 226, 226), (219, 234, 254)


def screening_pdf(s: Screening, lang: str = "en", community: dict[str, float] | None = None) -> bytes:
    """Individual report with charts. community = average risk per condition (aggregates only)."""
    lang = lang if lang in TEXT else "en"
    tx, rtl = TEXT[lang], lang == "ar"
    align = Align.R if rtl else Align.L
    community = community or {}

    pdf = FPDF()
    pdf.add_font("ar", "", FONTS / "NotoSansArabic_400Regular.ttf")
    pdf.add_font("ar", "B", FONTS / "NotoSansArabic_700Bold.ttf")
    pdf.add_font("en", "", FONTS / "Inter_400Regular.ttf")
    pdf.add_font("en", "B", FONTS / "Inter_700Bold.ttf")
    main = "ar" if rtl else "en"
    pdf.set_fallback_fonts(["en"] if rtl else ["ar"])
    pdf.set_text_shaping(use_shaping_engine=True, direction="rtl" if rtl else "ltr")
    pdf.add_page()
    L, W = pdf.l_margin, pdf.w - pdf.l_margin - pdf.r_margin

    def font(size, bold=False, color=INK):
        pdf.set_font(main, "B" if bold else "", size)
        pdf.set_text_color(*color)

    def line(text, size=11, bold=False, color=INK, h=7):
        font(size, bold, color)
        pdf.multi_cell(0, h, text, align=align, new_x="LMARGIN", new_y="NEXT")

    def label_at(x, y, w, text, size=9, bold=False, color=INK, a=None):
        font(size, bold, color)
        pdf.set_xy(x, y)
        pdf.cell(w, 5, text, align=a or align)

    preds = sorted(s.predictions, key=lambda p: ORDER.index(p.condition))

    # header
    line(tx["title"], 18, True, TEAL, 10)
    line(f"{tx['screening']} #{s.id}   ·   {tx['bmi']}: {s.bmi}", 10, color=MUTED)
    pdf.ln(3)

    # chart 1: risk vs community average
    line(tx["chart"], 12, True)
    pdf.ln(1)
    name_w, bar_x = 45, L + 47
    bar_w = W - 47 - 14
    for p in preds:
        y = pdf.get_y()
        label_at(L, y + 1, name_w, tx["cond"][p.condition], 9.5, True)
        pdf.set_fill_color(*LIGHT)
        pdf.rect(bar_x, y, bar_w, 5, "F")
        pdf.set_fill_color(*LEVEL_COLORS[p.risk_level])
        pdf.rect(bar_x, y, max(bar_w * p.risk_score, 0.8), 5, "F")
        label_at(bar_x + bar_w + 1, y, 13, f"{round(p.risk_score * 100)}%", 9, True, a=Align.L)
        if p.condition in community:
            pdf.set_fill_color(*GREY)
            pdf.rect(bar_x, y + 6, max(bar_w * community[p.condition], 0.8), 2.5, "F")
            label_at(bar_x + bar_w + 1, y + 5, 13, f"{round(community[p.condition] * 100)}%", 7.5, color=MUTED, a=Align.L)
        pdf.set_y(y + 12)
    # legend
    y = pdf.get_y()
    pdf.set_fill_color(*TEAL)
    pdf.rect(bar_x, y + 1, 4, 3, "F")
    label_at(bar_x + 5, y, 40, tx["you"], 8.5, a=Align.L)
    pdf.set_fill_color(*GREY)
    pdf.rect(bar_x + 45, y + 1, 4, 3, "F")
    label_at(bar_x + 50, y, 50, tx["avg"], 8.5, a=Align.L)
    pdf.set_y(y + 9)

    # chart 2: BMI on the WHO scale (15-40)
    line(tx["bmiTitle"], 12, True)
    y = pdf.get_y() + 1
    lo, hi = 15.0, 40.0
    bands = [(18.5, (219, 234, 254)), (25, LOW_BG), (30, MID_BG), (hi, HIGH_BG)]
    x0, start_v = L, lo
    for (to, color), name in zip(bands, tx["bands"]):
        w = W * (to - start_v) / (hi - lo)
        pdf.set_fill_color(*color)
        pdf.rect(x0, y, w, 9, "F")
        label_at(x0, y + 2, w, name, 8, color=MUTED, a=Align.C)
        x0, start_v = x0 + w, to
    mx = L + W * (min(max(s.bmi, lo), hi) - lo) / (hi - lo)
    pdf.set_fill_color(*INK)
    pdf.rect(mx - 0.6, y - 1.5, 1.2, 12, "F")
    for v in (15, 18.5, 25, 30, 40):
        label_at(L + W * (v - lo) / (hi - lo) - 6, y + 10, 12, str(v), 7.5, color=MUTED, a=Align.C)
    label_at(mx - 10, y + 15, 20, str(s.bmi), 11, True, a=Align.C)
    pdf.set_y(y + 24)

    # details: factor bars per condition
    line(tx["details"], 12, True)
    pdf.ln(1)
    for p in preds:
        if pdf.get_y() > pdf.h - 60:
            pdf.add_page()
        name = tx["cond"].get(p.condition, p.condition)
        line(f"{name}: {tx['level'][p.risk_level]}  ({round(p.risk_score * 100)}%)", 12, True, LEVEL_COLORS[p.risk_level], 7)
        biggest = max((abs(f["impact"]) for f in p.top_factors), default=1) or 1
        for f in p.top_factors:
            y = pdf.get_y()
            fname = tx["factor"].get(f["label"], f["label"])
            up = f["impact"] > 0
            label_at(L, y, 60, fname, 9)
            label_at(L + W - 30, y, 30, tx["raises"] if up else tx["lowers"], 8.5, color=LEVEL_COLORS["high" if up else "low"],
                     a=Align.R if not rtl else Align.L)
            bx = L + 62
            bw = W - 62 - 32
            pdf.set_fill_color(*LIGHT)
            pdf.rect(bx, y + 1.2, bw, 3, "F")
            pdf.set_fill_color(*LEVEL_COLORS["high" if up else "low"])
            pdf.rect(bx, y + 1.2, max(bw * abs(f["impact"]) / biggest, 2), 3, "F")
            pdf.set_y(y + 6)
        line(tx["advice"][p.risk_level], 9.5, color=MUTED, h=6)
        pdf.ln(2)

    pdf.ln(1)
    pdf.set_draw_color(226, 232, 240)
    pdf.line(L, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    pdf.ln(3)
    line(tx["disclaimer"], 10, True, (180, 83, 9), 6)
    return bytes(pdf.output())
