"""Build the 16:9 presentation PDF for the WS101 library project.

Run:  python presentation/build_presentation.py
Uses reportlab only (pip install reportlab).
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent
OUT = HERE / "WS101_Library_System_Presentation.pdf"

PAGE_W = 13.333 * inch
PAGE_H = 7.5 * inch

NAVY = colors.HexColor("#141C36")
NAVY2 = colors.HexColor("#1E2949")
ACCENT = colors.HexColor("#5B6CFF")
ACCENT2 = colors.HexColor("#8A96FF")
INK = colors.HexColor("#17203A")
MUTED = colors.HexColor("#7A859F")
LINE = colors.HexColor("#E6EAF2")
BG = colors.HexColor("#F4F6FB")
WHITE = colors.white
GREEN = colors.HexColor("#1A9D6B")
RED = colors.HexColor("#D94D5B")
ORANGE = colors.HexColor("#D98A1E")

FONT = "Helvetica"
BOLD = "Helvetica-Bold"


def I(v):
    return v * inch


def rect(c, x, y, w, h, fill, stroke=None, radius=0, lw=1):
    c.setFillColor(fill)
    c.setStrokeColor(stroke or fill)
    c.setLineWidth(lw)
    if radius:
        c.roundRect(I(x), I(y), I(w), I(h), I(radius), stroke=1 if stroke else 0, fill=1)
    else:
        c.rect(I(x), I(y), I(w), I(h), stroke=1 if stroke else 0, fill=1)


def text(c, value, x, y, size=12, color=INK, font=FONT, align="left"):
    c.setFillColor(color)
    c.setFont(font, size)
    if align == "center":
        c.drawCentredString(I(x), I(y), str(value))
    elif align == "right":
        c.drawRightString(I(x), I(y), str(value))
    else:
        c.drawString(I(x), I(y), str(value))


def wrapped(c, value, x, y, w, size=11, leading=None, color=INK, font=FONT, align="left"):
    leading = leading or size * 1.42
    c.setFont(font, size)
    words = str(value).split()
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if c.stringWidth(trial, font, size) <= I(w) or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    for i, line in enumerate(lines):
        yy = y - i * (leading / inch)
        if align == "center":
            text(c, line, x, yy, size, color, font, "center")
        else:
            text(c, line, x, yy, size, color, font)
    return len(lines) * (leading / inch)


def arrow(c, x1, y1, x2, y2, color=ACCENT, lw=2, head=0.12):
    c.setStrokeColor(color)
    c.setFillColor(color)
    c.setLineWidth(lw)
    c.line(I(x1), I(y1), I(x2), I(y2))
    import math

    angle = math.atan2(I(y2 - y1), I(x2 - x1))
    for off in (2.6, -2.6):
        c.line(
            I(x2) - I(head) * math.cos(angle + off / 4),
            I(y2) - I(head) * math.sin(angle + off / 4),
            I(x2),
            I(y2),
        )


def pill(c, label, x, y, w, fill=ACCENT, fg=WHITE, size=10.5, h=0.34):
    rect(c, x, y, w, h, fill, radius=h / 2)
    text(c, label, x + w / 2, y + h * 0.32, size, fg, BOLD, "center")


def footer(c, num):
    c.setStrokeColor(LINE)
    c.setLineWidth(0.8)
    c.line(I(0.55), I(0.52), I(PAGE_W / inch - 0.55), I(0.52))
    text(c, "WS101 · Library Management System · Next.js + n8n + Supabase", 0.55, 0.30, 9, MUTED)
    text(c, f"{num:02d} / 12", PAGE_W / inch - 0.55, 0.30, 9, MUTED, BOLD, "right")


def content_slide(c, kicker, title, num):
    rect(c, 0, 0, PAGE_W / inch, PAGE_H / inch, BG)
    rect(c, 0, 6.42, PAGE_W / inch, 1.08, NAVY)
    rect(c, 0.55, 6.62, 0.07, 0.62, ACCENT)
    text(c, kicker.upper(), 0.78, 7.02, 9.5, ACCENT2, BOLD)
    text(c, title, 0.78, 6.66, 21, WHITE, BOLD)
    footer(c, num)


def card(c, x, y, w, h, title, body, accent=ACCENT, title_size=13, body_size=10.5):
    rect(c, x, y, w, h, WHITE, LINE, radius=0.12, lw=0.8)
    rect(c, x, y + h - 0.06, w, 0.06, accent)
    text(c, title, x + 0.22, y + h - 0.42, title_size, INK, BOLD)
    wrapped(c, body, x + 0.22, y + h - 0.76, w - 0.44, body_size, color=MUTED)


def code_box(c, x, y, w, h, code, label=None):
    rect(c, x, y, w, h, NAVY, radius=0.12)
    if label:
        text(c, label, x + 0.22, y + h - 0.34, 10, ACCENT2, BOLD)
        top = y + h - 0.62
    else:
        top = y + h - 0.3
    c.setFont("Courier", 8.6)
    c.setFillColor(colors.HexColor("#DCE4FF"))
    for i, line in enumerate(code.split("\n")):
        c.drawString(I(x + 0.22), I(top - i * 0.205), line)


# ----------------------------------------------------------------------------
# Slide 1 - Title
# ----------------------------------------------------------------------------
def slide_title(c):
    rect(c, 0, 0, PAGE_W / inch, PAGE_H / inch, NAVY)
    rect(c, 0, 0, 5.1, PAGE_H / inch, NAVY2)
    for i in range(9):
        c.setFillColor(colors.Color(0.36, 0.42, 1, alpha=0.05 + i * 0.012))
        c.circle(I(1.0 + i * 0.42), I(1.0 + (i % 3) * 1.9), I(0.9 + i * 0.07), stroke=0, fill=1)

    text(c, "WS101 · WEB SYSTEMS AND TECHNOLOGIES 1", 0.85, 6.55, 12, ACCENT2, BOLD)
    rect(c, 0.85, 6.25, 1.5, 0.05, ACCENT)
    text(c, "Library", 0.85, 5.15, 46, WHITE, BOLD)
    text(c, "Management System", 0.85, 4.5, 41, WHITE, BOLD)
    text(c, "Full CRUD web application · live demonstration", 0.85, 3.85, 17, colors.HexColor("#B8C3EA"))

    pill(c, "NEXT.JS", 0.85, 3.05, 1.45, ACCENT, WHITE)
    pill(c, "N8N WEBHOOKS", 2.45, 3.05, 2.05, colors.HexColor("#6D45C9"), WHITE)
    pill(c, "SUPABASE", 4.65, 3.05, 1.6, GREEN, WHITE)

    wrapped(c, "Next.js (App Router)  →  n8n workflow  →  Supabase PostgreSQL", 0.85, 2.45, 6.6, 13, color=colors.HexColor("#9CA9D4"))
    text(c, "Presented by: ____________________     Date: ____________________", 0.85, 1.35, 11.5, colors.HexColor("#8F9CC6"))
    text(c, "10-minute demo + 5-minute Q&A", 0.85, 0.95, 11, ACCENT2, BOLD)

    # Right-hand decorative flow
    boxes = [("Frontend", "Next.js"), ("Automation", "n8n"), ("Database", "Supabase")]
    for i, (label, value) in enumerate(boxes):
        y = 5.15 - i * 1.55
        rect(c, 9.05, y, 3.0, 1.05, colors.HexColor("#253156"), ACCENT2, radius=0.14, lw=1)
        text(c, label.upper(), 9.28, y + 0.72, 9.5, ACCENT2, BOLD)
        text(c, value, 9.28, y + 0.34, 17, WHITE, BOLD)
        if i < 2:
            arrow(c, 10.55, y - 0.02, 10.55, y - 0.46, ACCENT2, 2, 0.11)


# ----------------------------------------------------------------------------
# Slide 2 - What we built
# ----------------------------------------------------------------------------
def slide_overview(c):
    content_slide(c, "Project overview", "What we built", 2)
    card(c, 0.6, 4.15, 5.85, 1.85, "1 · Next.js frontend",
         "App Router UI with four table views, dynamic create/edit forms, relation dropdowns, search, loading states and error handling. Zero database client installed.")
    card(c, 6.85, 4.15, 5.85, 1.85, "2 · n8n automation",
         "One unified workflow: webhook → prepare request → action router → Supabase REST → format response → respond. All 4 tables, all CRUD operations.", ACCENT2)
    card(c, 0.6, 1.95, 5.85, 1.85, "3 · Supabase database",
         "Four normalized tables: authors, books, members, loans. Primary keys, foreign keys, constraints, indexes and seed data.", GREEN)
    card(c, 6.85, 1.95, 5.85, 1.85, "4 · Live demonstration",
         "Create, read, update and delete in the browser while showing the n8n execution log and the Supabase table contents changing.", ORANGE)
    rect(c, 0.6, 0.75, 12.1, 0.85, NAVY, radius=0.12)
    text(c, "RULE: all data flows through n8n webhooks. No @supabase/supabase-js anywhere in Next.js.",
         0.9, 1.05, 12.5, WHITE, BOLD)


# ----------------------------------------------------------------------------
# Slide 3 - Architecture
# ----------------------------------------------------------------------------
def slide_architecture(c):
    content_slide(c, "System design", "Architecture & data flow", 3)

    boxes = [
        (0.7, "NEXT.JS", "Browser UI", "fetch() to webhook\nJSON in / JSON out", ACCENT),
        (4.55, "N8N", "Unified workflow", "Routing + validation\nSupabase REST call", colors.HexColor("#6D45C9")),
        (8.4, "SUPABASE", "PostgreSQL", "4 tables\nCRUD execution", GREEN),
    ]
    for x, tag, name, body, color in boxes:
        rect(c, x, 3.15, 3.3, 2.05, WHITE, LINE, radius=0.14, lw=0.8)
        rect(c, x, 4.82, 3.3, 0.38, color, radius=0.08)
        text(c, tag, x + 0.2, 4.9, 10, WHITE, BOLD)
        text(c, name, x + 0.2, 4.28, 17, INK, BOLD)
        for j, line in enumerate(body.split("\n")):
            text(c, line, x + 0.2, 3.82 - j * 0.27, 10.5, MUTED)

    arrow(c, 4.02, 4.15, 4.5, 4.15, ACCENT, 2.2, 0.14)
    arrow(c, 7.87, 4.15, 8.35, 4.15, colors.HexColor("#6D45C9"), 2.2, 0.14)
    arrow(c, 4.5, 3.55, 4.02, 3.55, GREEN, 2.2, 0.14)
    arrow(c, 8.35, 3.55, 7.87, 3.55, GREEN, 2.2, 0.14)

    text(c, "HTTP POST /webhook/library", 4.26, 2.93, 9.5, ACCENT, BOLD, "center")
    text(c, "JSON response", 8.12, 2.93, 9.5, GREEN, BOLD, "center")

    card(c, 0.7, 1.35, 5.85, 1.35, "Why this design?",
         "One backend workflow is easy to maintain, secure (keys stay in n8n) and lets the frontend stay a pure UI layer.", body_size=10.5)
    card(c, 6.85, 1.35, 5.85, 1.35, "What crosses the boundary?",
         "Only JSON: { table, action, id, data }. Supabase credentials never reach the browser.", ACCENT2, body_size=10.5)


# ----------------------------------------------------------------------------
# Slide 4 - Data model
# ----------------------------------------------------------------------------
def slide_schema(c):
    content_slide(c, "Supabase", "Database schema · 4 tables", 4)

    tables = [
        (0.65, 4.35, 3.55, 1.75, "AUTHORS", ["id  uuid  PK", "name  text  NOT NULL", "nationality  text", "birth_year  int"]),
        (4.65, 4.35, 3.55, 1.75, "BOOKS", ["id  uuid  PK", "title  text  NOT NULL", "author_id  uuid  FK → authors", "isbn  text  UNIQUE"]),
        (0.65, 1.75, 3.55, 1.75, "MEMBERS", ["id  uuid  PK", "full_name  text  NOT NULL", "email  text  UNIQUE", "joined_on  date"]),
        (4.65, 1.35, 3.55, 2.4, "LOANS", ["id  uuid  PK", "book_id  uuid  FK → books", "member_id  uuid  FK → members", "due_on  date  NOT NULL", "status  text  CHECK"]),
    ]
    for x, y, w, h, name, lines in tables:
        rect(c, x, y, w, h, WHITE, LINE, radius=0.12, lw=0.8)
        rect(c, x, y + h - 0.4, w, 0.4, NAVY)
        text(c, name, x + 0.18, y + h - 0.28, 10.5, WHITE, BOLD)
        for j, line in enumerate(lines):
            text(c, line, x + 0.2, y + h - 0.72 - j * 0.25, 9.5, INK if j == 0 else MUTED)

    arrow(c, 4.24, 5.1, 4.6, 5.1, ACCENT, 1.8, 0.11)
    arrow(c, 6.42, 4.3, 6.42, 3.8, ACCENT, 1.8, 0.11)
    arrow(c, 4.24, 2.55, 4.6, 2.35, ACCENT, 1.8, 0.11)

    rect(c, 8.75, 4.35, 3.95, 1.75, NAVY, radius=0.12)
    text(c, "RELATIONSHIPS", 9.0, 5.72, 10.5, ACCENT2, BOLD)
    for j, line in enumerate(["authors  1 to many  books", "books  1 to many  loans", "members  1 to many  loans"]):
        text(c, line, 9.0, 5.32 - j * 0.3, 11, WHITE)

    rect(c, 8.75, 1.75, 3.95, 2.0, WHITE, LINE, radius=0.12, lw=0.8)
    text(c, "GOOD SCHEMA PRACTICE", 9.0, 3.39, 10.5, GREEN, BOLD)
    for j, line in enumerate([
        "• UUID primary keys",
        "• ON DELETE CASCADE",
        "• CHECK + UNIQUE constraints",
        "• Indexes on foreign keys",
        "• Seed data for the demo",
    ]):
        text(c, line, 9.0, 3.02 - j * 0.26, 10.5, INK)


# ----------------------------------------------------------------------------
# Slide 5 - n8n workflow
# ----------------------------------------------------------------------------
def slide_workflow(c):
    content_slide(c, "n8n", "One workflow · five operations · four tables", 5)

    def node(x, y, w, h, title, sub, color=ACCENT):
        rect(c, x, y, w, h, WHITE, LINE, radius=0.1, lw=0.8)
        rect(c, x, y + h - 0.1, w, 0.1, color)
        text(c, title, x + 0.14, y + h - 0.36, 10, INK, BOLD)
        if sub:
            text(c, sub, x + 0.14, y + 0.14, 8.5, MUTED)

    node(0.55, 3.55, 1.35, 0.85, "Webhook", "POST /library")
    node(2.15, 3.55, 1.55, 0.85, "Prepare", "build REST call")
    node(3.98, 3.45, 1.45, 1.05, "Switch", "action router", colors.HexColor("#6D45C9"))
    arrow(c, 1.92, 3.97, 2.12, 3.97, ACCENT, 1.8, 0.1)
    arrow(c, 3.72, 3.97, 3.95, 3.97, ACCENT, 1.8, 0.1)

    ops = [("create", "POST"), ("list", "GET"), ("get", "GET"), ("update", "PATCH"), ("delete", "DELETE")]
    centers = []
    for i, (op, method) in enumerate(ops):
        y = 5.5 - i * 0.48
        node(5.9, y, 2.05, 0.38, f"{op}  ·  {method}", "", colors.HexColor("#6D45C9"))
        centers.append(y + 0.19)

    # Left bus: switch fans out to the five operation nodes.
    c.setStrokeColor(colors.HexColor("#6D45C9"))
    c.setLineWidth(1.3)
    c.line(I(5.6), I(centers[0]), I(5.6), I(centers[-1]))
    arrow(c, 5.45, 3.97, 5.6, 3.97, colors.HexColor("#6D45C9"), 1.5, 0.09)
    for cy in centers:
        arrow(c, 5.6, cy, 5.87, cy, colors.HexColor("#6D45C9"), 1.1, 0.07)

    # Right bus: all five branches converge into Format Response.
    c.setStrokeColor(ACCENT)
    c.setLineWidth(1.3)
    c.line(I(8.15), I(centers[0]), I(8.15), I(centers[-1]))
    for cy in centers:
        arrow(c, 7.97, cy, 8.15, cy, ACCENT, 1.1, 0.07)
    arrow(c, 8.15, 3.97, 8.42, 3.97, ACCENT, 1.5, 0.09)

    node(8.45, 3.55, 1.5, 0.85, "Format", "JSON envelope")
    node(10.3, 3.55, 1.65, 0.85, "Respond", "to webhook", GREEN)
    arrow(c, 9.97, 3.97, 10.27, 3.97, GREEN, 1.8, 0.1)

    card(c, 0.55, 1.85, 3.9, 1.2, "Routing logic",
         "Switch reads action from the JSON body and activates exactly one branch.", body_size=10)
    card(c, 4.6, 1.85, 3.9, 1.2, "Dynamic table name",
         "URL built as /rest/v1/{table}. Same nodes serve all four tables.", ACCENT2, body_size=10)
    card(c, 8.65, 1.85, 4.1, 1.2, "Predictable output",
         "Every branch returns { ok, count, data, error } to the frontend.", GREEN, body_size=10)

    rect(c, 0.55, 0.75, 12.2, 0.78, NAVY, radius=0.1)
    text(c, "Demo tip: open the n8n execution log and show the active branch lighting up for each click.",
         0.8, 1.02, 11.5, WHITE)


# ----------------------------------------------------------------------------
# Slide 6 - Contract
# ----------------------------------------------------------------------------
def slide_contract(c):
    content_slide(c, "Integration", "Request / response contract", 6)
    code_box(c, 0.6, 3.55, 5.9, 2.55, """POST /webhook/library
Content-Type: application/json

{
  "table":  "books",
  "action": "create",
  "data": {
    "title": "New Book",
    "author_id": "0000...0001",
    "copies_available": 3
  }
}""", "REQUEST FROM NEXT.JS")

    code_box(c, 6.85, 3.55, 5.9, 2.55, """HTTP 200
{
  "ok": true, "count": 1,
  "data": [
    { "id": "9f3c...", "title": "New Book",
      "author_id": "0000...0001" }
  ],
  "error": null
}""", "RESPONSE FROM N8N")

    text(c, "SUPPORTED ACTIONS", 0.65, 3.05, 10, ACCENT, BOLD)
    rows = [
        ("create", "POST", "Insert a row with data"),
        ("list", "GET", "Select rows, optional filters"),
        ("get", "GET", "Select one row by id"),
        ("update", "PATCH", "Update a row by id"),
        ("delete", "DELETE", "Remove a row by id"),
    ]
    for i, (action, method, desc) in enumerate(rows):
        y = 2.72 - i * 0.33
        rect(c, 0.65, y, 12.0, 0.29, WHITE if i % 2 == 0 else colors.HexColor("#EDF0F8"))
        text(c, action, 0.85, y + 0.07, 10.5, INK, BOLD)
        text(c, method, 2.4, y + 0.07, 10.5, ACCENT, BOLD)
        text(c, desc, 4.0, y + 0.07, 10.5, MUTED)

    rect(c, 0.65, 0.72, 12.0, 0.62, colors.HexColor("#FFF4E5"), colors.HexColor("#F3D9A8"), radius=0.1, lw=0.8)
    text(c, "Error envelope: ok=false, data=[], error=\"message\" — the UI shows a banner instead of crashing.",
         0.9, 0.94, 11, colors.HexColor("#8A5B12"), BOLD)


# ----------------------------------------------------------------------------
# Slide 7 - Frontend
# ----------------------------------------------------------------------------
def slide_frontend(c):
    content_slide(c, "Next.js frontend", "Full CRUD user interface", 7)
    cards = [
        ("Read / list", "Sidebar switches between the four tables. Rows load via listRows() through n8n.", ACCENT),
        ("Create", "Dynamic modal form per table; relation fields load real rows from related tables.", GREEN),
        ("Update", "Edit opens the same form pre-filled; submit sends PATCH with the row id.", ACCENT2),
        ("Delete", "Confirmation dialog, then DELETE via webhook; table refreshes automatically.", RED),
    ]
    for i, (title, body, color) in enumerate(cards):
        x = 0.6 + (i % 2) * 6.25
        y = 4.2 - (i // 2) * 1.6
        card(c, x, y, 5.85, 1.35, title, body, color)

    rect(c, 0.6, 1.35, 12.1, 1.05, NAVY, radius=0.12)
    text(c, "UX DETAILS", 0.85, 2.05, 9.5, ACCENT2, BOLD)
    text(c, "Loading spinner  ·  inline error banner with Retry  ·  empty state  ·  client-side search  ·  success/error toast  ·  responsive layout",
         0.85, 1.68, 11, WHITE)

    rect(c, 0.6, 0.75, 12.1, 0.42, colors.HexColor("#E8ECFF"), radius=0.1)
    text(c, "lib/api.ts is the only place that calls fetch() — it points to NEXT_PUBLIC_N8N_WEBHOOK_URL.",
         0.85, 0.88, 10.5, colors.HexColor("#3F4FB8"), BOLD)


# ----------------------------------------------------------------------------
# Slide 8 - Demo walkthrough
# ----------------------------------------------------------------------------
def slide_walkthrough(c):
    content_slide(c, "Live demo", "CRUD walkthrough · click by click", 8)
    steps = [
        ("1", "Authors", "Open Authors → New author → fill name / nationality → Create. Show the new row appear."),
        ("2", "Books", "Open Books → New book → choose an author from the dropdown → Create. Show relation label."),
        ("3", "Members", "Open Members → Edit a row → change the phone → Save. Refresh and confirm it persisted."),
        ("4", "Loans", "Open Loans → New loan → pick a book and a member → set dates → Create."),
        ("5", "Delete", "Delete the loan you created → confirm → show the row disappear in Supabase too."),
    ]
    for i, (num, title, body) in enumerate(steps):
        y = 5.55 - i * 0.88
        rect(c, 0.6, y, 12.1, 0.82, WHITE, LINE, radius=0.1, lw=0.7)
        rect(c, 0.6, y, 0.62, 0.82, ACCENT if i % 2 == 0 else colors.HexColor("#6D45C9"))
        text(c, num, 0.91, y + 0.28, 16, WHITE, BOLD, "center")
        text(c, title, 1.45, y + 0.48, 12.5, INK, BOLD)
        wrapped(c, body, 1.45, y + 0.22, 10.9, 10, color=MUTED)

    rect(c, 0.6, 0.75, 12.1, 0.55, NAVY, radius=0.1)
    text(c, "While clicking, keep the n8n execution log visible so each HTTP branch can be pointed out.",
         0.85, 0.93, 11, WHITE)


# ----------------------------------------------------------------------------
# Slide 9 - Demo timing
# ----------------------------------------------------------------------------
def slide_timing(c):
    content_slide(c, "Presentation", "10-minute demo + 5-minute Q&A", 9)
    columns = [0.6, 1.85, 8.5, 12.7]
    rect(c, 0.6, 5.98, 12.1, 0.4, NAVY)
    text(c, "TIME", 0.8, 6.11, 10, WHITE, BOLD)
    text(c, "SEGMENT", 2.05, 6.11, 10, WHITE, BOLD)
    text(c, "WHAT TO SHOW", 8.7, 6.11, 10, WHITE, BOLD)

    rows = [
        ("0:00–1:00", "Intro + architecture", "One slide / whiteboard: Next.js → n8n → Supabase, no direct client."),
        ("1:00–4:00", "CRUD on all tables", "Create/Read/Update/Delete across authors, books, members, loans."),
        ("4:00–6:00", "n8n workflow", "Webhook, Switch routing, HTTP branches, execution log for one click."),
        ("6:00–8:00", "Supabase", "Table Editor: show rows changing live; point out PK / FK constraints."),
        ("8:00–10:00", "Recap + robustness", "Error state, response envelope, rubric mapping."),
        ("10:00–15:00", "Q&A", "Explain design trade-offs (next slide)."),
    ]
    for i, (time_, segment, detail) in enumerate(rows):
        y = 5.4 - i * 0.62
        rect(c, 0.6, y, 12.1, 0.56, WHITE if i % 2 == 0 else colors.HexColor("#EAEEF7"))
        text(c, time_, 0.8, y + 0.18, 10.5, ACCENT, BOLD)
        text(c, segment, 2.05, y + 0.18, 11, INK, BOLD)
        text(c, detail, 8.7, y + 0.18, 9.8, MUTED)

    rect(c, 0.6, 0.75, 12.1, 0.85, NAVY, radius=0.12)
    text(c, "Backup plan if the network fails: keep screenshots of the n8n execution and Supabase table ready.",
         0.85, 1.05, 11.5, WHITE)


# ----------------------------------------------------------------------------
# Slide 10 - Q&A
# ----------------------------------------------------------------------------
def slide_qa(c):
    content_slide(c, "Q&A preparation", "Likely questions & answers", 10)
    qa = [
        ("Why route everything through n8n?",
         "Single point of control: validation, routing and credentials stay in one workflow; frontend stays a pure UI."),
        ("Why HTTP Request instead of the Supabase node?",
         "Same Supabase REST API, but the workflow JSON stays portable (no credential IDs) and dynamic table names are easy."),
        ("Isn't the anon key safe in the frontend?",
         "We don't put any Supabase key in the frontend. The service key lives only in n8n environment variables."),
        ("What happens if n8n is down?",
         "fetch() fails, api.ts returns ok=false, and the UI shows an error banner with Retry."),
        ("What happens when a referenced author is deleted?",
         "ON DELETE CASCADE removes the related books and their loans, so no orphan rows remain."),
        ("How would you add a fifth table?",
         "Add the SQL table, add a config object in tableConfig.ts, and the same generic workflow handles it."),
    ]
    for i, (q, a) in enumerate(qa):
        x = 0.6 + (i % 2) * 6.25
        y = 4.85 - (i // 2) * 1.55
        rect(c, x, y, 5.85, 1.45, WHITE, LINE, radius=0.1, lw=0.7)
        rect(c, x, y + 1.32, 0.08, 0.13, ACCENT)
        text(c, "Q", x + 0.22, y + 1.05, 11, ACCENT, BOLD)
        wrapped(c, q, x + 0.48, y + 1.05, 5.1, 11, color=INK, font=BOLD)
        text(c, "A", x + 0.22, y + 0.68, 11, GREEN, BOLD)
        wrapped(c, a, x + 0.48, y + 0.68, 5.1, 9.8, color=MUTED)


# ----------------------------------------------------------------------------
# Slide 11 - Rubric + setup
# ----------------------------------------------------------------------------
def slide_rubric(c):
    content_slide(c, "Assessment", "Grading criteria & setup checklist", 11)
    rows = [
        ("Supabase schema (4+ tables)", "15", "4 tables, PK/FK, constraints, clean seed data"),
        ("n8n unified CRUD workflow", "25", "One workflow, webhooks, all CRUD, JSON responses"),
        ("Next.js frontend (no client)", "25", "Full CRUD UI, fetch only to n8n, error states"),
        ("Live demo & explanation", "15", "Smooth demo of all three layers + Q&A"),
    ]
    rect(c, 0.6, 5.95, 12.1, 0.4, NAVY)
    text(c, "CRITERION", 0.8, 6.07, 9.5, WHITE, BOLD)
    text(c, "PTS", 6.55, 6.07, 9.5, WHITE, BOLD)
    text(c, "HOW WE MEET IT", 7.3, 6.07, 9.5, WHITE, BOLD)
    for i, (crit, pts, how) in enumerate(rows):
        y = 5.55 - i * 0.55
        rect(c, 0.6, y, 12.1, 0.5, WHITE if i % 2 == 0 else colors.HexColor("#EAEEF7"))
        text(c, crit, 0.8, y + 0.15, 10.5, INK, BOLD)
        text(c, pts, 6.55, y + 0.15, 10.5, ACCENT, BOLD)
        text(c, how, 7.3, y + 0.15, 10, MUTED)
    text(c, "TOTAL", 0.8, 3.35, 11, INK, BOLD)
    text(c, "80", 6.55, 3.35, 11, GREEN, BOLD)

    rect(c, 0.6, 1.05, 12.1, 2.05, WHITE, LINE, radius=0.12, lw=0.8)
    text(c, "SETUP CHECKLIST (BEFORE THE DEMO)", 0.85, 2.78, 10, ACCENT, BOLD)
    left = [
        "1. Run supabase/schema.sql in the SQL Editor",
        "2. Import n8n/library-crud-workflow.json",
        "3. Set SUPABASE_URL + SERVICE_ROLE_KEY in n8n",
    ]
    right = [
        "4. Activate the workflow; copy the webhook URL",
        "5. cp .env.example .env and set the URL",
        "6. npm install && npm run dev",
    ]
    for i, line in enumerate(left):
        text(c, line, 0.85, 2.42 - i * 0.35, 10.5, INK)
    for i, line in enumerate(right):
        text(c, line, 6.8, 2.42 - i * 0.35, 10.5, INK)


# ----------------------------------------------------------------------------
# Slide 12 - Closing
# ----------------------------------------------------------------------------
def slide_closing(c):
    rect(c, 0, 0, PAGE_W / inch, PAGE_H / inch, NAVY)
    rect(c, 0.85, 4.9, 1.5, 0.05, ACCENT)
    text(c, "THANK YOU", 0.85, 4.45, 46, WHITE, BOLD)
    text(c, "Questions?", 0.85, 3.75, 24, ACCENT2, BOLD)
    wrapped(c, "Next.js UI  →  n8n webhook  →  Supabase PostgreSQL  →  JSON back to the browser.",
            0.85, 3.0, 8.6, 14, color=colors.HexColor("#B8C3EA"))

    rect(c, 0.85, 1.55, 11.6, 0.9, NAVY2, ACCENT2, radius=0.12, lw=1)
    text(c, "Deliverables: live Next.js app · one n8n workflow · four Supabase tables · this presentation",
         1.1, 1.87, 12, WHITE, BOLD)
    text(c, "WS101 · Web Systems and Technologies 1", 0.85, 0.75, 10.5, colors.HexColor("#8F9CC6"))


def main():
    c = canvas.Canvas(str(OUT), pagesize=(PAGE_W, PAGE_H))
    c.setTitle("WS101 - Library Management System")
    c.setAuthor("WS101 Project")

    slides = [
        slide_title, slide_overview, slide_architecture, slide_schema,
        slide_workflow, slide_contract, slide_frontend, slide_walkthrough,
        slide_timing, slide_qa, slide_rubric, slide_closing,
    ]
    for fn in slides:
        fn(c)
        c.showPage()
    c.save()
    print(f"Wrote {OUT} ({len(slides)} slides)")


if __name__ == "__main__":
    main()
