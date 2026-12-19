from __future__ import annotations

import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tmp" / "python-packages"))

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tmp" / "python-packages"))
sys.path.insert(0, str(ROOT))
from lockout_bingo.config import BOARD_LAYOUT, TASKS  # noqa: E402

OUTPUT = ROOT / "output" / "pdf" / "lockout_bingo_participant_handout.pdf"
PAGE_W, PAGE_H = A4
NAVY = colors.HexColor("#172235")
GOLD = colors.HexColor("#E9B949")
PALE = colors.HexColor("#F3F6FA")
MUTED = colors.HexColor("#5E6B7A")


def clean(value: str) -> str:
    replacements = {
        "’": "'",
        "‘": "'",
        "“": '"',
        "”": '"',
        "–": "-",
        "—": "-",
        "…": "...",
        "×": "x",
        "•": "-",
        "✓": "[x]",
    }
    for old, new in replacements.items():
        value = value.replace(old, new)
    return value


def para(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(html.escape(clean(text)).replace("\n", "<br/>"), style)


styles = getSampleStyleSheet()
title = ParagraphStyle("HandoutTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=25, leading=29, textColor=NAVY, alignment=TA_CENTER, spaceAfter=8)
subtitle = ParagraphStyle("Subtitle", parent=styles["Normal"], fontName="Helvetica", fontSize=10, leading=14, textColor=MUTED, alignment=TA_CENTER, spaceAfter=14)
tile = ParagraphStyle("Tile", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9.2, leading=11, textColor=NAVY, alignment=TA_CENTER)
task_heading = ParagraphStyle("TaskHeading", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=20, leading=24, textColor=NAVY, spaceAfter=6)
task_label = ParagraphStyle("TaskLabel", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9, leading=12, textColor=GOLD, spaceAfter=3)
task_body = ParagraphStyle("TaskBody", parent=styles["Normal"], fontName="Helvetica", fontSize=12, leading=17, textColor=colors.HexColor("#202832"), spaceAfter=10)
note = ParagraphStyle("Note", parent=styles["Normal"], fontName="Helvetica-Oblique", fontSize=9.5, leading=13, textColor=MUTED, spaceAfter=8)
footer = ParagraphStyle("Footer", parent=styles["Normal"], fontName="Helvetica", fontSize=8, leading=10, textColor=MUTED, alignment=TA_CENTER)


class HandoutDocTemplate(BaseDocTemplate):
    def __init__(self, filename: str):
        super().__init__(filename, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm, title="Lockout Bingo Participant Handout")
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="normal")
        self.addPageTemplates([PageTemplate(id="handout", frames=frame, onPage=self.draw_footer)])

    @staticmethod
    def draw_footer(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#D9E0E8"))
        canvas.line(doc.leftMargin, 11 * mm, PAGE_W - doc.rightMargin, 11 * mm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MUTED)
        canvas.drawCentredString(PAGE_W / 2, 7 * mm, f"Lockout Bingo - Participant Handout  |  Page {doc.page}")
        canvas.restoreState()


def build_story():
    by_number = {task.number: task for task in TASKS}
    story = [para("LOCKOUT BINGO", title), para("Participant overview and challenge instructions", subtitle)]

    board_data = []
    for row in BOARD_LAYOUT:
        board_data.append([para(by_number[number].name, tile) for number in row])
    board = Table(board_data, colWidths=[34 * mm] * 5, rowHeights=[34 * mm] * 5)
    board.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PALE),
        ("GRID", (0, 0), (-1, -1), 1.2, colors.white),
        ("BOX", (0, 0), (-1, -1), 1.4, NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("BACKGROUND", (2, 2), (2, 2), colors.HexColor("#FFF3CF")),
    ]))
    story += [board, Spacer(1, 12), para("Tap or select a square to read its instructions. Complete challenges according to the judge's directions.", note), PageBreak()]

    for index, task in enumerate(sorted(TASKS, key=lambda item: item.number)):
        story.append(para(f"Game {task.number}: {task.name}", task_heading))
        story.append(para(f"LOCATION: {task.location}", task_label))
        story.append(para(task.instructions, task_body))
        if task.timer_mode:
            if task.timer_mode == "stopwatch":
                timer_text = "A stopwatch may be used by the judge."
            elif task.timer_mode == "interval":
                timer_text = f"The judge may use a {task.timer_seconds}-second interval timer for each player."
            else:
                timer_text = f"The judge may use a {task.timer_seconds}-second countdown timer."
            story.append(para(timer_text, note))
        story.append(Spacer(1, 8))
        story.append(para("Participant notes:", task_label))
        story.append(Spacer(1, 34 * mm))
        story.append(para("________________________________________________________________________________", note))
        if index < len(TASKS) - 1:
            story.append(PageBreak())
    return story


OUTPUT.parent.mkdir(parents=True, exist_ok=True)
doc = HandoutDocTemplate(str(OUTPUT))
doc.build(build_story())
print(OUTPUT)
