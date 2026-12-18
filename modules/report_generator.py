import io
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

def excel_report(df, profile, insights):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df.to_excel(writer, sheet_name="Cleaned Data", index=False)
        profile["details"].to_excel(writer, sheet_name="Data Quality", index=False)
        pd.DataFrame({"Insight": insights}).to_excel(writer, sheet_name="Insights", index=False)
        if not profile["numeric_summary"].empty:
            profile["numeric_summary"].to_excel(writer, sheet_name="Statistics")
    output.seek(0)
    return output.getvalue()

def pdf_report(df, profile, insights):
    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=letter)
    styles = getSampleStyleSheet()
    story = [Paragraph("DashStant | Analytics Summary", styles["Title"]), Spacer(1, 12)]
    story.append(Paragraph(f"Rows: {len(df):,} | Columns: {len(df.columns):,} | Data quality score: {profile['quality_score']}/100", styles["BodyText"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Key findings", styles["Heading2"]))
    for item in insights:
        story.append(Paragraph("• " + item.replace("&", "&amp;"), styles["BodyText"]))
        story.append(Spacer(1, 5))
    story.append(Spacer(1, 10))
    data = [["Column", "Type", "Missing", "Unique"]] + profile["details"][["column","dtype","missing","unique_values"]].head(25).astype(str).values.tolist()
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#243B53")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 0.4, colors.grey),
        ("FONTSIZE", (0,0), (-1,-1), 8),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
    ]))
    story.append(table)
    doc.build(story)
    output.seek(0)
    return output.getvalue()
