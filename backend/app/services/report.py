from fpdf import FPDF

from ..models import Screening

NAMES = {"diabetes": "Diabetes", "hypertension": "High blood pressure",
         "cardiovascular": "Heart and blood vessels", "obesity": "Obesity"}
ADVICE = {"low": "Keep your healthy habits and repeat the screening yearly.",
          "medium": "Some risk factors can be changed. Talk to the university clinic at your next visit.",
          "high": "Please book a visit with a doctor soon."}


def screening_pdf(s: Screening) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Health screening report", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=11)
    pdf.cell(0, 8, f"Screening #{s.id}   BMI: {s.bmi}", new_x="LMARGIN", new_y="NEXT")
    for p in s.predictions:
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, f"{NAMES.get(p.condition, p.condition)}: {p.risk_level.upper()} ({p.risk_score:.0%})",
                 new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", size=10)
        factors = ", ".join(f["label"] for f in p.top_factors)
        pdf.multi_cell(0, 6, f"Main factors: {factors}\n{ADVICE[p.risk_level]}")
    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 10)
    pdf.multi_cell(0, 6, "This is a screening result, not a diagnosis. If any risk is high, please see a doctor.")
    return bytes(pdf.output())
