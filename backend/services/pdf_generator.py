"""
Professional PDF generation service for HR documents.
Uses ReportLab with tables, headers, footers, and company branding.
"""
import os
from datetime import datetime
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import Table, TableStyle

LOGO_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "logo.png")
COMPANY_NAME = "AI HR Solutions Inc."
COMPANY_ADDRESS = "123 Tech Park, Bangalore, India - 560001"
COMPANY_PHONE = "+91 80 1234 5678"
COMPANY_EMAIL = "hr@aihrsolutions.com"

# Brand colors
BRAND_NAVY = colors.HexColor("#1a3a5c")
BRAND_TEAL = colors.HexColor("#1a8a8a")
BRAND_LIGHT_GRAY = colors.HexColor("#f5f7fa")
BRAND_BORDER = colors.HexColor("#d0d5dd")


def _draw_header(p, width, height):
    """Draw professional header with logo and company info."""
    # Top accent bar
    p.setFillColor(BRAND_NAVY)
    p.rect(0, height - 8, width, 8, fill=1, stroke=0)
    p.setFillColor(BRAND_TEAL)
    p.rect(0, height - 12, width, 4, fill=1, stroke=0)

    # Company logo
    if os.path.exists(LOGO_PATH):
        p.drawImage(LOGO_PATH, 50, height - 90, width=60, height=60, preserveAspectRatio=True, mask='auto')

    # Company details
    p.setFillColor(BRAND_NAVY)
    p.setFont("Helvetica-Bold", 18)
    p.drawString(120, height - 50, COMPANY_NAME)
    p.setFont("Helvetica", 9)
    p.setFillColor(colors.HexColor("#555555"))
    p.drawString(120, height - 65, COMPANY_ADDRESS)
    p.drawString(120, height - 78, f"Phone: {COMPANY_PHONE}  |  Email: {COMPANY_EMAIL}")

    # Separator line
    p.setStrokeColor(BRAND_TEAL)
    p.setLineWidth(1.5)
    p.line(50, height - 100, width - 50, height - 100)


def _draw_footer(p, width):
    """Draw professional footer with legal text."""
    p.setStrokeColor(BRAND_BORDER)
    p.setLineWidth(0.5)
    p.line(50, 60, width - 50, 60)

    p.setFont("Helvetica-Oblique", 7)
    p.setFillColor(colors.HexColor("#888888"))
    p.drawString(50, 45, "This is a computer-generated document and does not require a physical signature.")
    p.drawString(50, 35, f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')} by AI HR Solutions Inc.")
    p.drawCentredString(width / 2, 22, f"© {datetime.now().year} {COMPANY_NAME}. All Rights Reserved.")


def generate_salary_slip_pdf(employee_name: str, month: str, amount: float, user_id: int) -> str:
    """
    Generate a professional, production-quality salary slip PDF.
    Returns the file path of the generated document.
    """
    file_name = f"salary_slip_{month}_{user_id}.pdf"
    file_path = os.path.join("reports", file_name)
    width, height = letter

    p = canvas.Canvas(file_path, pagesize=letter)
    p.setTitle(f"Salary Slip - {month}")

    # Header
    _draw_header(p, width, height)

    # Document title
    p.setFillColor(BRAND_NAVY)
    p.setFont("Helvetica-Bold", 16)
    p.drawCentredString(width / 2, height - 130, "SALARY SLIP")
    p.setFont("Helvetica", 10)
    p.setFillColor(colors.HexColor("#555555"))
    p.drawCentredString(width / 2, height - 148, f"For the month of {month}")

    # Employee info card
    card_y = height - 200
    p.setFillColor(BRAND_LIGHT_GRAY)
    p.roundRect(50, card_y, width - 100, 40, 5, fill=1, stroke=0)
    p.setFillColor(BRAND_NAVY)
    p.setFont("Helvetica-Bold", 10)
    p.drawString(65, card_y + 22, "Employee Name:")
    p.setFont("Helvetica", 10)
    p.drawString(170, card_y + 22, employee_name)
    p.setFont("Helvetica-Bold", 10)
    p.drawString(350, card_y + 22, "Employee ID:")
    p.setFont("Helvetica", 10)
    p.drawString(440, card_y + 22, f"EMP-{user_id:04d}")

    # Salary breakdown table
    basic = round(amount * 0.50, 2)
    hra = round(amount * 0.20, 2)
    da = round(amount * 0.10, 2)
    special = round(amount * 0.10, 2)
    pf = round(amount * 0.06, 2)
    tax = round(amount * 0.04, 2)
    gross = basic + hra + da + special
    deductions = pf + tax
    net = gross - deductions

    table_data = [
        ["Earnings", "Amount (INR)", "Deductions", "Amount (INR)"],
        ["Basic Salary", f"₹{basic:,.2f}", "Provident Fund", f"₹{pf:,.2f}"],
        ["House Rent Allowance", f"₹{hra:,.2f}", "Income Tax", f"₹{tax:,.2f}"],
        ["Dearness Allowance", f"₹{da:,.2f}", "", ""],
        ["Special Allowance", f"₹{special:,.2f}", "", ""],
        ["", "", "", ""],
        ["Gross Earnings", f"₹{gross:,.2f}", "Total Deductions", f"₹{deductions:,.2f}"],
    ]

    table = Table(table_data, colWidths=[150, 100, 130, 100])
    table.setStyle(TableStyle([
        # Header row
        ('BACKGROUND', (0, 0), (-1, 0), BRAND_NAVY),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('ALIGN', (3, 0), (3, -1), 'RIGHT'),
        # Body
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('BACKGROUND', (0, 1), (-1, -2), colors.white),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, BRAND_LIGHT_GRAY]),
        # Totals row
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor("#e8f0fe")),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        # Grid
        ('GRID', (0, 0), (-1, -1), 0.5, BRAND_BORDER),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))

    table_y = card_y - 30
    table.wrapOn(p, width, height)
    table.drawOn(p, 60, table_y - 180)

    # Net pay highlight
    net_y = table_y - 210
    p.setFillColor(BRAND_TEAL)
    p.roundRect(60, net_y, width - 120, 30, 5, fill=1, stroke=0)
    p.setFillColor(colors.white)
    p.setFont("Helvetica-Bold", 12)
    p.drawString(80, net_y + 9, f"NET PAY:  ₹{net:,.2f}")

    # Footer
    _draw_footer(p, width)

    p.showPage()
    p.save()
    return file_name


def generate_attendance_report_pdf(employee_name: str, user_id: int, records: list) -> str:
    """
    Generate a professional, production-quality attendance report PDF.
    Returns the file name of the generated document.
    """
    file_name = f"attendance_report_{user_id}.pdf"
    file_path = os.path.join("reports", file_name)
    width, height = letter

    total_present = sum(1 for r in records if r.status.lower() == "present")
    total_absent = sum(1 for r in records if r.status.lower() == "absent")
    total_days = len(records)

    p = canvas.Canvas(file_path, pagesize=letter)
    p.setTitle(f"Attendance Report - EMP-{user_id:04d}")

    # Header
    _draw_header(p, width, height)

    # Document title
    p.setFillColor(BRAND_NAVY)
    p.setFont("Helvetica-Bold", 16)
    p.drawCentredString(width / 2, height - 130, "MONTHLY ATTENDANCE REPORT")

    # Employee info card
    card_y = height - 180
    p.setFillColor(BRAND_LIGHT_GRAY)
    p.roundRect(50, card_y, width - 100, 40, 5, fill=1, stroke=0)
    p.setFillColor(BRAND_NAVY)
    p.setFont("Helvetica-Bold", 10)
    p.drawString(65, card_y + 22, "Employee Name:")
    p.setFont("Helvetica", 10)
    p.drawString(170, card_y + 22, employee_name)
    p.setFont("Helvetica-Bold", 10)
    p.drawString(350, card_y + 22, "Employee ID:")
    p.setFont("Helvetica", 10)
    p.drawString(440, card_y + 22, f"EMP-{user_id:04d}")

    # Summary cards
    summary_y = card_y - 55
    card_w = (width - 130) / 3

    for i, (label, value, col) in enumerate([
        ("Total Days", str(total_days), BRAND_NAVY),
        ("Present", str(total_present), BRAND_TEAL),
        ("Absent", str(total_absent), colors.HexColor("#dc3545")),
    ]):
        x = 55 + i * (card_w + 15)
        p.setFillColor(col)
        p.roundRect(x, summary_y, card_w, 40, 5, fill=1, stroke=0)
        p.setFillColor(colors.white)
        p.setFont("Helvetica-Bold", 14)
        p.drawCentredString(x + card_w / 2, summary_y + 20, value)
        p.setFont("Helvetica", 8)
        p.drawCentredString(x + card_w / 2, summary_y + 6, label)

    # Daily log table
    table_header = [["#", "Date", "Day", "Status"]]
    table_rows = []
    for idx, record in enumerate(records, 1):
        day_name = record.date.strftime("%A")
        date_str = record.date.strftime("%B %d, %Y")
        table_rows.append([str(idx), date_str, day_name, record.status])

    table_data = table_header + table_rows
    table = Table(table_data, colWidths=[40, 180, 120, 100])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), BRAND_NAVY),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BRAND_LIGHT_GRAY]),
        ('GRID', (0, 0), (-1, -1), 0.5, BRAND_BORDER),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ALIGN', (3, 0), (3, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))

    table_y = summary_y - 30
    table.wrapOn(p, width, height)
    tw, th = table.wrap(0, 0)
    table.drawOn(p, 75, table_y - th)

    # Footer
    _draw_footer(p, width)

    p.showPage()
    p.save()
    return file_name
