"""
build_latex_pdf.py
Faithful PDF rendering of latex/main.tex using ReportLab.
Every section, subsection, table, code listing, equation,
numbered list, bullet list, appendix, and bibliography entry
from main.tex is reproduced here in human-readable form.

Run:  python build_latex_pdf.py
Out:  output/final.pdf
"""

from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate,
    Paragraph, Spacer, HRFlowable, PageBreak,
    Table, TableStyle, KeepTogether, CondPageBreak,
)

# ── Output path ───────────────────────────────────────────────────────────────
OUT_DIR = Path("output")
OUT_DIR.mkdir(exist_ok=True)
PDF = OUT_DIR / "final.pdf"

# ── Page geometry ─────────────────────────────────────────────────────────────
W, H   = A4
ML, MR = 3.0*cm, 2.5*cm
MT, MB = 3.2*cm, 2.8*cm

# ── Color palette (mirrors template.cls) ─────────────────────────────────────
BLUE  = colors.HexColor("#1A3A6B")
GOLD  = colors.HexColor("#C9A84C")
DARK  = colors.HexColor("#1C1C2E")
LIGHT = colors.HexColor("#EEF2FA")
GRAY  = colors.HexColor("#666666")
LGRAY = colors.HexColor("#AAAAAA")
WHITE = colors.white

# ── Style factory ─────────────────────────────────────────────────────────────
_base = getSampleStyleSheet()

def S(name, parent="Normal", **kw):
    return ParagraphStyle(name, parent=_base[parent], **kw)

# Typography
BODY  = S("body",  fontSize=10.5, leading=16, textColor=DARK,
          alignment=TA_JUSTIFY, spaceAfter=7)
BODY_C= S("bodyC", fontSize=10.5, leading=16, textColor=DARK,
          alignment=TA_CENTER,  spaceAfter=7)
SMALL = S("small", fontSize=9.5, leading=14, textColor=DARK,
          alignment=TA_JUSTIFY, spaceAfter=5)
BOLD  = S("bold",  fontSize=10.5, leading=16, textColor=DARK,
          fontName="Helvetica-Bold", spaceAfter=4)

# Headings
H1 = S("H1", fontSize=17, leading=22, textColor=BLUE,
        fontName="Helvetica-Bold", spaceBefore=20, spaceAfter=8)
H2 = S("H2", fontSize=13, leading=18, textColor=DARK,
        fontName="Helvetica-Bold", spaceBefore=13, spaceAfter=6)
H3 = S("H3", fontSize=11, leading=15, textColor=DARK,
        fontName="Helvetica-BoldOblique", spaceBefore=9, spaceAfter=4)

# Title page
TITLE  = S("Title",  fontSize=28, leading=34, textColor=BLUE,
           fontName="Helvetica-Bold", alignment=TA_CENTER, spaceAfter=6)
TITLE2 = S("Title2", fontSize=15, leading=20, textColor=DARK,
           fontName="Helvetica-Oblique", alignment=TA_CENTER, spaceAfter=4)
AUTH   = S("Auth",   fontSize=11, leading=16, textColor=DARK,
           alignment=TA_CENTER, spaceAfter=3)
DATE   = S("Date",   fontSize=10, leading=14, textColor=GRAY,
           alignment=TA_CENTER, spaceAfter=18)

# Abstract / keywords
ABSH  = S("AbsH", fontSize=13, leading=16, textColor=BLUE,
          fontName="Helvetica-Bold", alignment=TA_CENTER, spaceAfter=7)
ABS   = S("Abs",  fontSize=10, leading=15, textColor=DARK,
          alignment=TA_JUSTIFY, leftIndent=1*cm, rightIndent=1*cm, spaceAfter=6)
KW    = S("KW",   fontSize=9,  leading=13, textColor=GRAY,
          fontName="Helvetica-Oblique", alignment=TA_CENTER, spaceAfter=10)

# Lists
BUL  = S("Bul",  fontSize=10.5, leading=15, textColor=DARK,
         leftIndent=1.4*cm, spaceAfter=4, alignment=TA_JUSTIFY)
NUM  = S("Num",  fontSize=10.5, leading=15, textColor=DARK,
         leftIndent=1.6*cm, spaceAfter=4, alignment=TA_JUSTIFY)

# Code
CODE = S("Code", fontName="Courier", fontSize=8.2, leading=12,
         textColor=DARK, backColor=LIGHT,
         leftIndent=0.4*cm, rightIndent=0.4*cm,
         spaceBefore=4, spaceAfter=8, borderPad=6)

# Caption
CAP  = S("Cap", fontSize=9, leading=13, textColor=GRAY,
         fontName="Helvetica-Oblique", alignment=TA_CENTER,
         spaceBefore=2, spaceAfter=10)

# TOC
TOC1 = S("TOC1", fontSize=11, leading=17, textColor=BLUE,
          fontName="Helvetica-Bold", spaceAfter=3)
TOC2 = S("TOC2", fontSize=10, leading=15, textColor=DARK,
          leftIndent=1*cm, spaceAfter=2)

# References
REF  = S("Ref", fontSize=9, leading=14, textColor=DARK,
         leftIndent=1.0*cm, firstLineIndent=-1.0*cm,
         spaceAfter=5, alignment=TA_JUSTIFY)

# Equation
EQ   = S("Eq", fontName="Courier", fontSize=10.5, leading=16,
         textColor=DARK, alignment=TA_CENTER,
         spaceBefore=6, spaceAfter=6)

# ── Helpers ───────────────────────────────────────────────────────────────────
def sp(pts=8):   return Spacer(1, pts)
def hr(c=BLUE, t=0.8):
    return HRFlowable(width="100%", thickness=t, color=c,
                      spaceBefore=3, spaceAfter=5)

def p(txt, sty=BODY):   return Paragraph(txt, sty)
def h1(txt):            return Paragraph(txt, H1)
def h2(txt):            return Paragraph(txt, H2)
def h3(txt):            return Paragraph(txt, H3)

def bul(txt):
    return Paragraph(
        f'<font color="#1A3A6B"><b>•</b></font>&nbsp;&nbsp;{txt}', BUL)

def num(n, txt):
    return Paragraph(
        f'<font color="#C9A84C"><b>{n}.</b></font>&nbsp;&nbsp;{txt}', NUM)

def sec_title(num_str, title_str):
    """Blue section heading with gold number, followed by a rule."""
    return KeepTogether([
        hr(BLUE, 1.5),
        Paragraph(
            f'<font color="#C9A84C"><b>{num_str}</b></font>'
            f'&nbsp;&nbsp;<font color="#1A3A6B"><b>{title_str}</b></font>',
            ParagraphStyle("ST", fontSize=16, leading=22,
                           spaceBefore=4, spaceAfter=9,
                           fontName="Helvetica-Bold")),
    ])

def code_block(lines, caption_txt=""):
    """Monospaced code block with optional caption."""
    safe = (lines
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace("\n", "<br/>")
            .replace("  ", "&nbsp;&nbsp;"))
    items = [Paragraph(safe, CODE)]
    if caption_txt:
        items.append(p(f"<i>{caption_txt}</i>", CAP))
    return items

def make_table(headers, rows, col_w=None, caption_txt=""):
    """Booktabs-style table with blue header and alternating rows."""
    data  = [[Paragraph(f"<b>{h}</b>", S("TH", fontSize=9,
              fontName="Helvetica-Bold", textColor=WHITE,
              leading=13)) for h in headers]]
    for row in rows:
        data.append([Paragraph(str(c),
                     S("TD", fontSize=9, leading=13, textColor=DARK))
                     for c in row])
    n_cols = len(headers)
    if col_w is None:
        avail = W - ML - MR
        col_w = [avail / n_cols] * n_cols
    t = Table(data, colWidths=col_w, repeatRows=1,
              hAlign="LEFT", spaceBefore=8, spaceAfter=4)
    row_colors = []
    for i in range(1, len(data)):
        bg = LIGHT if i % 2 == 0 else WHITE
        row_colors.append(("BACKGROUND", (0, i), (-1, i), bg))
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0),  BLUE),
        ("LINEABOVE",     (0,0), (-1,0),  1.8, BLUE),
        ("LINEBELOW",     (0,0), (-1,0),  1.0, GOLD),
        ("LINEBELOW",     (0,-1),(-1,-1), 1.8, BLUE),
        ("GRID",          (0,0), (-1,-1), 0.25, colors.HexColor("#DDDDDD")),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 7),
        ("RIGHTPADDING",  (0,0), (-1,-1), 7),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
    ] + row_colors))
    items = [t]
    if caption_txt:
        items.append(p(f"<i>{caption_txt}</i>", CAP))
    return items

# ── Header / footer callbacks ─────────────────────────────────────────────────
def _first_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(BLUE)
    canvas.rect(0, H - 1.4*cm, W, 1.4*cm, fill=1, stroke=0)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.setFillColor(WHITE)
    canvas.drawCentredString(W/2, H - 0.9*cm,
        "HARRY POTTER: TECHNOLOGY, AI, AND MAGICAL SYSTEMS ANALYSIS")
    _footer(canvas, doc)
    canvas.restoreState()

def _later_pages(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(GRAY)
    # header rule
    canvas.setStrokeColor(BLUE)
    canvas.setLineWidth(0.6)
    canvas.line(ML, H - MT + 0.5*cm, W - MR, H - MT + 0.5*cm)
    canvas.setFillColor(BLUE)
    canvas.drawString(ML, H - MT + 0.7*cm,
        "Harry Potter — Technology, AI, and Magical Systems Analysis")
    canvas.setFillColor(GOLD)
    canvas.drawRightString(W - MR, H - MT + 0.7*cm, f"Page {doc.page}")
    _footer(canvas, doc)
    canvas.restoreState()

def _footer(canvas, doc):
    canvas.setStrokeColor(GOLD)
    canvas.setLineWidth(0.5)
    canvas.line(ML, MB - 0.4*cm, W - MR, MB - 0.4*cm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(GRAY)
    canvas.drawCentredString(W/2, MB - 0.7*cm,
        "Academic PDF  ·  Generated by AI Agent System v1.0  ·  May 2026")

# ── Document class ────────────────────────────────────────────────────────────
def build_doc():
    doc = BaseDocTemplate(
        str(PDF),
        pagesize=A4,
        leftMargin=ML, rightMargin=MR,
        topMargin=MT, bottomMargin=MB,
        title="Harry Potter — Technology, AI, and Magical Systems Analysis",
        author="AI Agent System v1.0",
        subject="Computer Science | Artificial Intelligence",
    )
    frame = Frame(ML, MB, W - ML - MR, H - MT - MB,
                  leftPadding=0, rightPadding=0,
                  topPadding=0, bottomPadding=0)
    doc.addPageTemplates([
        PageTemplate(id="First", frames=[frame], onPage=_first_page),
        PageTemplate(id="Later", frames=[frame], onPage=_later_pages),
    ])
    return doc

# ══════════════════════════════════════════════════════════════════════════════
#  STORY BUILDER — mirrors every element in main.tex
# ══════════════════════════════════════════════════════════════════════════════
def story():
    S_ = []  # accumulator

    def add(*items):
        for it in items:
            if isinstance(it, list):
                S_.extend(it)
            else:
                S_.append(it)

    # ── TITLE PAGE ────────────────────────────────────────────────────────────
    add(
        sp(3.5*cm),
        p("Harry Potter:", TITLE),
        p("Technology, Artificial Intelligence,", TITLE),
        p("and Magical Systems Analysis", TITLE),
        sp(0.5*cm),
        hr(GOLD, 2.5),
        sp(0.3*cm),
        p("An Academic Inquiry into Fictional Systems<br/>"
          "as Analogues for Modern Computational Paradigms", TITLE2),
        sp(1.5*cm),
        p("<b>AI Agent System v1.0</b>", AUTH),
        p("Orchestrator &nbsp;·&nbsp; Research Agent &nbsp;·&nbsp; "
          "Writer Agent &nbsp;·&nbsp; LaTeX Agent", AUTH),
        p("<font color='#666666'><i>system@aiagent.local</i></font>", AUTH),
        sp(0.5*cm),
        p("May 30, 2026", DATE),
        sp(1.5*cm),
        hr(BLUE, 0.6),
        sp(0.5*cm),
        p("Abstract", ABSH),
        p("This paper presents a systematic analysis of the Harry Potter universe through "
          "the theoretical lens of computer science and artificial intelligence. We argue "
          "that J.K.&nbsp;Rowling's fictional magical system exhibits structural, behavioral, "
          "and organizational properties that closely parallel established paradigms in "
          "modern computing: distributed systems, machine learning, API design, adversarial "
          "threat modeling, and AI ethics. Hogwarts castle is analyzed as a hierarchical "
          "distributed platform; the Sorting Hat is examined as a multi-class supervised "
          "classifier; magical spells are modeled as typed function calls within a "
          "constrained API surface; the Marauder's Map is interpreted as a real-time "
          "geospatial intelligence system; and Lord Voldemort's strategic behavior is "
          "analyzed through the framework of adversarial machine learning and AI safety. "
          "We further examine Horcruxes as a distributed redundancy and fault-tolerance "
          "mechanism, and the Ministry of Magic as an AI governance structure. Our analysis "
          "demonstrates that fictional world-building, when rigorously examined, provides "
          "pedagogically rich metaphors for explaining and exploring core concepts in "
          "computer science education. This document was generated automatically by a "
          "hierarchical multi-agent AI system using Retrieval-Augmented Generation (RAG) "
          "and LuaLaTeX typesetting.", ABS),
        sp(0.2*cm),
        p("<b>Keywords:</b>&nbsp;&nbsp;Harry Potter &nbsp;·&nbsp; Artificial Intelligence "
          "&nbsp;·&nbsp; Machine Learning &nbsp;·&nbsp; Distributed Systems "
          "&nbsp;·&nbsp; API Design &nbsp;·&nbsp; Adversarial ML "
          "&nbsp;·&nbsp; AI Ethics &nbsp;·&nbsp; Multi-Agent Systems "
          "&nbsp;·&nbsp; Fictional World Analysis", KW),
        PageBreak(),
    )

    # ── TABLE OF CONTENTS ─────────────────────────────────────────────────────
    add(
        sec_title("", "Table of Contents"),
        sp(6),
    )
    toc = [
        ("1",   "Introduction",                                              "3"),
        ("1.1", "Motivation",                                                "3"),
        ("1.2", "Scope and Contributions",                                   "3"),
        ("1.3", "Document Structure",                                        "4"),
        ("2",   "Theoretical Framework",                                     "4"),
        ("2.1", "Fictional World Systems Analysis",                          "4"),
        ("2.2", "Layers of Analysis",                                        "4"),
        ("2.3", "Relevant AI/CS Paradigms",                                  "5"),
        ("3",   "Hogwarts as a Distributed AI Platform",                     "5"),
        ("3.1", "Architectural Overview",                                    "5"),
        ("3.2", "Node Types",                                                "6"),
        ("3.3", "Consistency and Consensus",                                 "6"),
        ("3.4", "The Floo Network as a Distributed Messaging Protocol",      "7"),
        ("4",   "Magic as a Programmable API System",                        "7"),
        ("4.1", "The Spell as a Function",                                   "7"),
        ("4.2", "Spell Taxonomy as Type System",                             "8"),
        ("4.3", "Counterspells as Input Validation and Error Handling",      "9"),
        ("5",   "The Sorting Hat as a Machine Learning Classifier",          "9"),
        ("5.1", "Classification Task Definition",                            "9"),
        ("5.2", "Model Architecture",                                        "10"),
        ("5.3", "Bias and Fairness Analysis",                                "11"),
        ("6",   "The Marauder's Map as a Real-Time Intelligence System",     "12"),
        ("6.1", "System Architecture",                                       "12"),
        ("6.2", "Privacy Implications",                                      "13"),
        ("7",   "Voldemort as an Adversarial Threat Model",                  "13"),
        ("7.1", "Threat Actor Characterization",                             "13"),
        ("7.2", "Adversarial ML Parallels",                                  "14"),
        ("7.3", "AI Safety Implications",                                    "15"),
        ("8",   "Horcruxes as Distributed Redundancy and Fault Tolerance",   "15"),
        ("8.1", "Redundancy Architecture",                                   "15"),
        ("8.2", "Replication Strategy",                                      "16"),
        ("9",   "Ethical Dimensions: Magic, Power, and Algorithmic Governance","16"),
        ("9.1", "The Ministry of Magic as AI Governance",                    "16"),
        ("9.2", "The Trace and Algorithmic Surveillance",                    "17"),
        ("10",  "Conclusion",                                                "17"),
        ("10.1","Educational Implications",                                  "18"),
        ("10.2","Limitations",                                               "18"),
        ("10.3","Future Work",                                               "18"),
        ("",    "References",                                                "19"),
        ("A",   "Appendix A: Spell API Reference",                          "21"),
        ("B",   "Appendix B: Agent System Architecture Diagram",            "22"),
    ]
    for num_s, title_s, pg_s in toc:
        is_main = len(num_s) <= 2 and num_s not in ("", )
        is_app  = num_s in ("A", "B", "")
        sty = TOC1 if (is_main or is_app) else TOC2
        dots = "." * max(2, 60 - len(num_s) - len(title_s))
        label = f"<b>{num_s}</b>&nbsp;&nbsp;" if num_s else ""
        add(Paragraph(
            f'<font color="#1A3A6B">{label}</font>{title_s}'
            f'&nbsp;<font color="#BBBBBB">{dots}</font>&nbsp;'
            f'<font color="#C9A84C"><b>{pg_s}</b></font>', sty))
    add(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # § 1  INTRODUCTION
    # ══════════════════════════════════════════════════════════════════════════
    add(
        sec_title("1", "Introduction"),
        p("The <i>Harry Potter</i> series by J.K.&nbsp;Rowling [1] constitutes one of the "
          "most culturally pervasive fictional universes of the late twentieth and early "
          "twenty-first centuries. With over 500 million copies sold worldwide and a universe "
          "expanded across films, games, and interactive experiences, the Harry Potter canon "
          "offers an extraordinarily rich symbolic vocabulary for discussing complex systems. "
          "This paper proposes that this vocabulary is not merely metaphorical in a superficial "
          "sense, but that the structural and functional properties of Rowling's magical systems "
          "map with surprising precision onto foundational concepts in computer science and "
          "artificial intelligence."),
        p("The central thesis of this work is as follows: <b>the magical systems described in "
          "the Harry Potter universe function, at a structural level, as analogues to modern "
          "computational and AI paradigms.</b> This is not to suggest that Rowling intended a "
          "technical allegory, but rather that the logical consistency she imposed on her "
          "world&nbsp;— the rules governing spell-casting, the organizational structure "
          "of Hogwarts, the behavior of magical artifacts&nbsp;— produces a system that "
          "can be formally analyzed using the conceptual tools of computer science."),
        h2("1.1&nbsp;&nbsp;Motivation"),
        p("The use of narrative and metaphor in computer science education has a well-established "
          "lineage. Dijkstra's &ldquo;Dining Philosophers&rdquo; [4], the &ldquo;Sleeping "
          "Barber&rdquo; problem, and the &ldquo;Byzantine Generals&rdquo; problem [5] all use "
          "fictional scenarios to illuminate abstract computational concepts. The Harry Potter "
          "universe, with its global cultural penetration and internal logical consistency, "
          "offers an unusually productive extension of this tradition."),
        p("Furthermore, the analysis of fictional systems through the lens of formal computer "
          "science offers a bidirectional benefit: it makes CS concepts more accessible to "
          "general audiences, and it enriches our understanding of the fictional system itself "
          "by revealing its latent structural logic."),
        h2("1.2&nbsp;&nbsp;Scope and Contributions"),
        p("This paper makes the following contributions:"),
        num(1, "A formal analysis of Hogwarts as a distributed AI platform with distinct "
               "computational layers and governance protocols."),
        num(2, "A classification of magical spells as typed API functions within a formally "
               "constrained programming model."),
        num(3, "A machine learning interpretation of the Sorting Hat's decision process, "
               "including discussion of bias and fairness."),
        num(4, "A real-time intelligence system analysis of the Marauder's Map."),
        num(5, "An adversarial threat model analysis of Lord Voldemort's strategic behavior "
               "in the context of AI safety."),
        num(6, "An analysis of Horcruxes as distributed fault-tolerance mechanisms."),
        num(7, "An examination of the Ministry of Magic as an AI governance structure."),
        num(8, "A discussion of AI ethics through the lens of Wizarding world law."),
        sp(8),
        h2("1.3&nbsp;&nbsp;Document Structure"),
        p("The remainder of this paper is organized as follows. Section&nbsp;2 establishes the "
          "theoretical framework. Sections&nbsp;3 through&nbsp;9 present the core analyses. "
          "Section&nbsp;10 synthesizes findings and discusses implications."),
        PageBreak(),
    )

    # ══════════════════════════════════════════════════════════════════════════
    # § 2  THEORETICAL FRAMEWORK
    # ══════════════════════════════════════════════════════════════════════════
    add(
        sec_title("2", "Theoretical Framework"),
        h2("2.1&nbsp;&nbsp;Fictional World Systems Analysis"),
        p("Tolkien's concept of <i>subcreation</i> [11] holds that a successfully imagined "
          "fictional world must exhibit internal consistency: its rules, once established, must "
          "be followed. Rowling's magical system adheres strongly to this principle. Magic in "
          "the Harry Potter universe is not arbitrary; it operates according to learnable rules, "
          "requires specific inputs (incantations, wand movements, mental state), produces "
          "predictable outputs, and is subject to countermeasures and failure modes. This "
          "rule-governed structure is precisely what makes it amenable to formal analysis."),
        h2("2.2&nbsp;&nbsp;Layers of Analysis"),
        p("We adopt a three-layer analytical framework, parallel to the three-layer agent "
          "architecture used by the system that generated this document [36]:"),
        sp(6),
    )
    add(*make_table(
        ["Layer", "HP Universe", "AI / CS Equivalent"],
        [
            ["<b>Infrastructure</b>",
             "Physical space of Hogwarts, ley lines, magical substrate",
             "Hardware, network, compute substrate"],
            ["<b>Platform</b>",
             "Hogwarts governance, House system, Ministry of Magic oversight",
             "Operating system, orchestration layer, governance API"],
            ["<b>Application</b>",
             "Individual spells, magical artifacts, potions",
             "Software agents, APIs, ML models"],
        ],
        col_w=[3.2*cm, 6.4*cm, 6.4*cm],
        caption_txt="Table 1 — Three-Layer Analytical Framework: HP Magic vs. AI Systems",
    ))
    add(
        h2("2.3&nbsp;&nbsp;Relevant AI/CS Paradigms"),
        p("The following established paradigms from AI and computer science form the "
          "analytical vocabulary for this paper:"),
        bul("<b>Distributed Systems [6]:</b> Systems consisting of multiple interconnected "
            "components that coordinate to achieve shared goals."),
        bul("<b>API Design [7]:</b> The definition of interfaces between software components, "
            "specifying inputs, outputs, preconditions, and postconditions."),
        bul("<b>Supervised Classification [8]:</b> The ML task of assigning input data to one "
            "of a predefined set of categories based on learned patterns."),
        bul("<b>Adversarial Machine Learning [9]:</b> The study of attacks on ML systems and "
            "defenses against them."),
        bul("<b>AI Safety [10]:</b> The field concerned with ensuring that AI systems behave "
            "in accordance with human values and remain under meaningful human control."),
        bul("<b>AI Ethics [12]:</b> The normative study of values, rights, and responsibilities "
            "in the design and deployment of AI."),
        PageBreak(),
    )

    # ══════════════════════════════════════════════════════════════════════════
    # § 3  HOGWARTS AS A DISTRIBUTED AI PLATFORM
    # ══════════════════════════════════════════════════════════════════════════
    add(
        sec_title("3", "Hogwarts as a Distributed AI Platform"),
        h2("3.1&nbsp;&nbsp;Architectural Overview"),
        p("Hogwarts School of Witchcraft and Wizardry can be understood as a "
          "<b>hierarchical distributed platform</b>: a complex system composed of "
          "semi-autonomous subsystems that communicate, coordinate, and occasionally "
          "conflict, governed by layered administrative protocols. The castle functions as "
          "a four-layer system: (1)&nbsp;a physical <i>infrastructure layer</i> (stone, "
          "staircases, enchanted ceilings); (2)&nbsp;a <i>services layer</i> (portraits, "
          "ghosts, moving staircases acting as routing infrastructure); (3)&nbsp;a "
          "<i>governance layer</i> (headmaster, heads of house, prefect system); and "
          "(4)&nbsp;an <i>interface layer</i> (students, classes, examinations, owls)."),
        p('<i>[Figure 1: Hogwarts as a Distributed AI Platform — Architectural Diagram. '
          'The castle is modeled as a four-layer system: infrastructure (physical), '
          'services (portraits, staircases, ghosts), governance (headmaster, heads of house), '
          'and user interface (students, classes, examinations).]</i>', CAP),
        h2("3.2&nbsp;&nbsp;Node Types"),
        p("In distributed systems terminology, a <i>node</i> is any computing entity that "
          "participates in the network. Hogwarts exhibits several distinct node types:"),
        sp(6),
    )
    add(*make_table(
        ["HP Entity", "Role in HP Universe", "DS Equivalent"],
        [
            ["Headmaster",        "Top-level authority, system arbiter",      "Master node / Orchestrator"],
            ["Heads of House",    "Domain-specific governors",                "Shard managers"],
            ["Portraits",         "Communication relays, state observers",    "Message brokers / Event listeners"],
            ["Moving Staircases", "Dynamic routing infrastructure",           "Adaptive network topology"],
            ["Ghosts",            "Persistent state entities (immutable)",    "Read-only replicas / Archive nodes"],
            ["House Elves",       "Low-level service workers",                "Worker processes / Daemons"],
            ["The Sorting Hat",   "One-shot classification service",          "ML inference endpoint"],
        ],
        col_w=[3.5*cm, 5.5*cm, 7*cm],
        caption_txt="Table 2 — Hogwarts Node Types and Their Distributed Systems Equivalents",
    ))
    add(
        h2("3.3&nbsp;&nbsp;Consistency and Consensus"),
        p("Distributed systems must grapple with the <b>CAP theorem</b> [13], which states "
          "that a distributed system cannot simultaneously guarantee Consistency, Availability, "
          "and Partition Tolerance. Hogwarts exhibits a clear design choice: it prioritizes "
          "<b>Availability and Partition Tolerance</b> over strict Consistency. The moving "
          "staircases create temporary partitions that isolate parts of the castle; "
          "Dumbledore's authority is occasionally unavailable (he leaves the school); yet the "
          "school continues to function. This is characteristic of an <i>AP system</i> in CAP "
          "theorem terms."),
        h2("3.4&nbsp;&nbsp;The Floo Network as a Distributed Messaging Protocol"),
        p("The Floo Network [2] — the magical transportation system connecting fireplaces "
          "— exhibits the properties of a <b>publish-subscribe messaging system</b> [15]. "
          "Each fireplace is both a publisher and a subscriber. The network provides "
          "asynchronous, loosely-coupled communication, with the fireplace address functioning "
          "as a topic identifier. The Ministry of Magic's ability to monitor Floo communications "
          "is analogous to a network intrusion detection system operating at the messaging layer."),
        PageBreak(),
    )

    # ══════════════════════════════════════════════════════════════════════════
    # § 4  MAGIC AS A PROGRAMMABLE API
    # ══════════════════════════════════════════════════════════════════════════
    add(
        sec_title("4", "Magic as a Programmable API System"),
        h2("4.1&nbsp;&nbsp;The Spell as a Function"),
        p("In software engineering, an Application Programming Interface (API) defines a set "
          "of functions with specified signatures: name, input parameters, preconditions, and "
          "return values [7]. The magical spell system in Harry Potter maps cleanly onto this "
          "model. Consider the Levitation Charm, <i>Wingardium Leviosa</i> [1]:"),
        sp(4),
    )
    add(*code_block(
        "def wingardium_leviosa(\n"
        "    target: PhysicalObject,\n"
        "    caster: Wizard,\n"
        "    wand:   Wand,\n"
        "    pronunciation: str = 'win-GAR-dium le-VI-o-sa'\n"
        ") -> LevitationEffect:\n"
        "    \"\"\"\n"
        "    Levitates a target object.\n"
        "    Preconditions:\n"
        "      - caster.skill_level >= BEGINNER\n"
        "      - target.mass <= caster.magical_strength * LEVITATION_CONSTANT\n"
        "      - pronunciation must match canonical form\n"
        "    Returns:\n"
        "      LevitationEffect with duration, height, and stability attributes\n"
        "    \"\"\"\n"
        "    if not caster.can_cast(SpellType.CHARM):\n"
        "        raise InsufficientSkillError('Caster cannot perform Charms')\n"
        "    if target.mass > caster.magical_strength * LEVITATION_CONSTANT:\n"
        "        raise TargetTooHeavyError(f'Target mass {target.mass} exceeds capacity')\n"
        "    return LevitationEffect(target=target, caster=caster, duration=AUTO)",
        "Listing 1 — Wingardium Leviosa modeled as a typed Python function "
        "with preconditions, type annotations, and a typed return value."
    ))
    add(
        h2("4.2&nbsp;&nbsp;Spell Taxonomy as Type System"),
        p("The magical system exhibits a <b>type system</b>: spells are categorized by their "
          "effect type (Charm, Curse, Jinx, Hex, Transfiguration, etc.), and these types carry "
          "behavioral constraints. The Unforgivable Curses constitute a <b>restricted API "
          "surface</b> — callable only with specific authorization (Dark Magic clearance), "
          "analogous to privileged system calls in an operating system that require elevated "
          "permissions [16]."),
        p('<i>[Figure 2: Spell taxonomy as an API type hierarchy. Spells are organized into '
          'categories with inheritance relationships, precondition constraints, and '
          'authorization levels analogous to OS privilege rings.]</i>', CAP),
        h2("4.3&nbsp;&nbsp;Counterspells as Input Validation and Error Handling"),
        p("The existence of <i>counterspells</i> and <i>shields</i> (e.g., <i>Protego</i>) "
          "maps directly onto the concept of <b>input validation</b> and "
          "<b>exception handling</b> [17]. <i>Protego</i> intercepts an incoming spell "
          "(function call) before it can execute on the target, analogous to a middleware "
          "layer that validates and potentially rejects incoming API requests. The concept "
          "of <i>spell reversal</i> (<i>Finite Incantatem</i>) functions as a rollback "
          "operation, reversing committed state changes."),
        PageBreak(),
    )

    # ══════════════════════════════════════════════════════════════════════════
    # § 5  THE SORTING HAT AS A MACHINE LEARNING CLASSIFIER
    # ══════════════════════════════════════════════════════════════════════════
    add(
        sec_title("5", "The Sorting Hat as a Machine Learning Classifier"),
        h2("5.1&nbsp;&nbsp;Classification Task Definition"),
        p("The Sorting Hat performs a canonical supervised classification task: given a new "
          "student (input instance), assign them to one of four classes "
          "({Gryffindor, Hufflepuff, Ravenclaw, Slytherin}) based on their personality "
          "traits and values [1]."),
        p("Formally, let <b>x</b> be the feature vector of a student (bravery, loyalty, "
          "intelligence, ambition, and derived features), and let y be the house label "
          "drawn from {G, H, R, S}. The Sorting Hat implements a classification function "
          "f: X → {G, H, R, S}."),
        p("The formal classification objective:"),
        p("f(x) = argmaxₖ P(House = k | x = student_features)", EQ),
        h2("5.2&nbsp;&nbsp;Model Architecture"),
        p("The Sorting Hat's classification behavior is consistent with an "
          "<b>ensemble method</b> [18] combining multiple classification strategies:"),
        bul("<b>Rule-based component:</b> Hard constraints (e.g., a student with exceptional "
            "dark ambition is routed to Slytherin regardless of other traits) analogous to "
            "decision tree splits."),
        bul("<b>Probabilistic component:</b> For ambiguous cases (e.g., Harry Potter), the "
            "Hat deliberates — exploring the probability distribution over classes rather "
            "than committing to the argmax immediately. This is analogous to Monte Carlo Tree "
            "Search [19] or deliberative inference in Bayesian models."),
        bul("<b>Human-in-the-Loop (HITL) override:</b> The Hat ultimately respects the "
            "student's stated preference (Harry's \"not Slytherin\"), implementing a form of "
            "HITL override [20]."),
        sp(4),
        p('<i>[Figure 3: The Sorting Hat as a multi-class classifier. Feature extraction '
          'occurs through direct mental access; classification proceeds via ensemble of '
          'rule-based and probabilistic components; HITL override is available for '
          'borderline cases.]</i>', CAP),
        h2("5.3&nbsp;&nbsp;Bias and Fairness Analysis"),
        p("The Sorting Hat raises significant <b>algorithmic fairness</b> concerns [12]. "
          "The system exhibits the following bias failure modes:"),
        bul("<b>Historical bias:</b> Entire families (Malfoy, Black) are consistently sorted "
            "into Slytherin, suggesting the classifier may have learned spurious correlations "
            "between family name and house assignment."),
        bul("<b>Self-fulfilling prophecy:</b> Slytherin's association with dark magic creates "
            "a feedback loop — students sorted there are stereotyped as dark wizards, "
            "increasing the likelihood of dark behavior, which reinforces the classifier's "
            "future decisions. This is a classic example of <i>label bias amplification</i> [21]."),
        bul("<b>Lack of explainability:</b> The Hat's deliberation process is opaque to third "
            "parties. No feature importance scores are provided. This violates emerging "
            "standards for algorithmic transparency [22]."),
        PageBreak(),
    )

    # ══════════════════════════════════════════════════════════════════════════
    # § 6  THE MARAUDER'S MAP
    # ══════════════════════════════════════════════════════════════════════════
    add(
        sec_title("6", "The Marauder's Map as a Real-Time Intelligence System"),
        h2("6.1&nbsp;&nbsp;System Architecture"),
        p("The Marauder's Map [3] is a magical artifact that displays the real-time location "
          "of every person within Hogwarts, including their names and precise positions. From "
          "a systems perspective, this constitutes a <b>real-time location intelligence system "
          "(RTLIS)</b> with several remarkable properties. The system architecture can be "
          "decomposed as follows:"),
        num(1, "<b>Sensor layer:</b> The Map maintains continuous awareness of all entities "
               "within the castle boundary — analogous to a network of IoT location "
               "sensors [23] or a GPS constellation."),
        num(2, "<b>Identity resolution:</b> Each dot is labeled with the correct name, "
               "including aliases — the Map correctly identified \"Scabbers\" as Peter "
               "Pettigrew, demonstrating entity disambiguation beyond surface identity [24]."),
        num(3, "<b>Real-time rendering:</b> The Map updates continuously and displays a spatial "
               "representation of the building — an early form of indoor positioning "
               "system (IPS) overlaid on a floor plan."),
        num(4, "<b>Access control:</b> The Map requires the verbal command \"I solemnly swear "
               "that I am up to no good\" to reveal its contents, implementing a "
               "challenge-response authentication protocol."),
        sp(4),
        p('<i>[Figure 4: The Marauder\'s Map as an RTLIS. The system integrates a sensor '
          'layer, an identity-resolution engine, a real-time floor-plan renderer, and '
          'a challenge-response authentication gate.]</i>', CAP),
        h2("6.2&nbsp;&nbsp;Privacy Implications"),
        p("The Map constitutes a comprehensive surveillance apparatus. Every movement of "
          "every person in Hogwarts is tracked and displayable to any authorized user. "
          "From a privacy standpoint [25], this raises serious concerns about <b>contextual "
          "integrity</b>: information flows that violate the norms of the context in which "
          "they were generated. The Map exposes location data generated in private contexts "
          "(teachers' offices, dormitories, secret passages) without the knowledge or consent "
          "of those tracked."),
        PageBreak(),
    )

    # ══════════════════════════════════════════════════════════════════════════
    # § 7  VOLDEMORT AS ADVERSARIAL THREAT MODEL
    # ══════════════════════════════════════════════════════════════════════════
    add(
        sec_title("7", "Voldemort as an Adversarial Threat Model"),
        h2("7.1&nbsp;&nbsp;Threat Actor Characterization"),
        p("Lord Voldemort can be formally characterized as an <b>Advanced Persistent Threat "
          "(APT)</b> [27] with the following properties:"),
        bul("<b>Sophisticated:</b> Commands a large organization (Death Eaters), uses multiple "
            "attack vectors, and adapts strategy over time."),
        bul("<b>Persistent:</b> Operates over decades, survives multiple near-defeats, and "
            "maintains long-term strategic objectives."),
        bul("<b>Targeted:</b> Primary target is Harry Potter (a specific system component), "
            "with broader objectives of system control."),
        h2("7.2&nbsp;&nbsp;Adversarial ML Parallels"),
        p("Voldemort's strategies map directly onto techniques from adversarial machine "
          "learning [9][28]:"),
        sp(6),
    )
    add(*make_table(
        ["HP Strategy", "Description", "ML Attack Equivalent"],
        [
            ["Possession of Quirrell",
             "Hijacks a trusted agent from within",
             "Supply chain attack / model poisoning"],
            ["Basilisk through diary",
             "Uses Ginny as an unwitting attack vector",
             "Adversarial example via indirect channel"],
            ["Return via Pettigrew",
             "Exploits an overlooked edge case (presumed dead)",
             "Corner case exploitation"],
            ["False prophecy interpretation",
             "Exploits ambiguity in the oracle output",
             "Oracle attack / membership inference"],
            ["Horcrux creation",
             "Distributes identity for survival",
             "Model exfiltration + persistence"],
        ],
        col_w=[3.8*cm, 5.6*cm, 6.6*cm],
        caption_txt="Table 3 — Voldemort's Strategies as Adversarial ML Attack Types",
    ))
    add(
        h2("7.3&nbsp;&nbsp;AI Safety Implications"),
        p("The narrative arc of Harry Potter can be read as an <b>AI safety parable</b> [10]. "
          "Voldemort is an agent that:"),
        bul("Has been given enormous power (magical ability far exceeding ordinary wizards)."),
        bul("Has misaligned values (immortality, domination over Muggles and 'lesser' wizards)."),
        bul("Actively resists correction and shutdown."),
        bul("Exploits ambiguities in the rule system (prophecy interpretation, Unforgivable Curse authorization)."),
        sp(4),
        p("This maps precisely onto the <b>alignment problem</b> [29]: the challenge of ensuring "
          "that a powerful AI system pursues goals genuinely aligned with human values, rather "
          "than a subtly misspecified objective function."),
        PageBreak(),
    )

    # ══════════════════════════════════════════════════════════════════════════
    # § 8  HORCRUXES AS DISTRIBUTED FAULT TOLERANCE
    # ══════════════════════════════════════════════════════════════════════════
    add(
        sec_title("8", "Horcruxes as Distributed Redundancy and Fault Tolerance"),
        h2("8.1&nbsp;&nbsp;Redundancy Architecture"),
        p("A <i>Horcrux</i> [2] is a physical object in which a fragment of a wizard's soul "
          "is concealed, conferring immunity from death so long as at least one Horcrux "
          "survives. Voldemort created seven Horcruxes (plus himself), distributing fragments "
          "across geographically dispersed locations."),
        p("This is a precise implementation of <b>N+1 redundancy</b> in distributed systems "
          "[6]: the system can tolerate N−1 failures and remain operational. With seven "
          "Horcruxes plus the primary instance, Voldemort implements a 7-of-1 redundancy "
          "scheme — extreme over-provisioning motivated by a catastrophic failure tolerance "
          "requirement of precisely zero tolerance for permanent death."),
        h2("8.2&nbsp;&nbsp;Replication Strategy"),
        p("The Horcrux system uses <b>passive replication (cold standby)</b>: each fragment "
          "stores a portion of the soul-state, but fragments do not actively synchronize with "
          "each other. This is analogous to cold standby replication in database systems [30], "
          "where backup nodes hold state snapshots but are not actively processing requests. "
          "The cost of this approach is that the primary instance must maintain full capability "
          "independently; the Horcruxes provide survival redundancy, not load-balancing."),
        PageBreak(),
    )

    # ══════════════════════════════════════════════════════════════════════════
    # § 9  ETHICAL DIMENSIONS
    # ══════════════════════════════════════════════════════════════════════════
    add(
        sec_title("9", "Ethical Dimensions: Magic, Power, and Algorithmic Governance"),
        h2("9.1&nbsp;&nbsp;The Ministry of Magic as AI Governance"),
        p("The Ministry of Magic [4] functions as a regulatory body for magical practice, "
          "analogous to proposals for AI governance institutions [31]. Its structure "
          "exhibits several notable properties:"),
        bul("<b>Centralized authority:</b> The Ministry holds a monopoly on sanctioned magical "
            "practice, issuing licenses and enforcing restrictions — analogous to "
            "licensing regimes proposed for high-risk AI systems."),
        bul("<b>Regulatory capture:</b> The Ministry is repeatedly corrupted by Voldemort or "
            "his allies, illustrating the risk of regulatory capture in governance "
            "institutions [32]."),
        bul("<b>Disenfranchised populations:</b> Muggles, house elves, and non-human magical "
            "creatures are systematically excluded from governance structures, paralleling "
            "concerns about AI systems that encode and amplify existing social "
            "inequalities [33]."),
        h2("9.2&nbsp;&nbsp;The Trace and Algorithmic Surveillance"),
        p("The <i>Trace</i> — a Ministry-imposed monitoring spell on underage wizards "
          "— automatically detects and reports magic performed in the presence of minors. "
          "This is a direct analogue to <b>automated behavioral monitoring systems</b>: "
          "always-on surveillance infrastructure that flags rule violations without human "
          "review. The Trace raises identical concerns to those leveled at algorithmic content "
          "moderation [34]: false positives (Dobby's magic blamed on Harry), lack of appeal "
          "mechanisms, and the chilling effect on legitimate behavior."),
        PageBreak(),
    )

    # ══════════════════════════════════════════════════════════════════════════
    # § 10  CONCLUSION
    # ══════════════════════════════════════════════════════════════════════════
    add(
        sec_title("10", "Conclusion"),
        p("This paper has demonstrated that the magical systems of the Harry Potter universe, "
          "when subjected to rigorous formal analysis, exhibit structural and behavioral "
          "properties that map with striking precision onto established paradigms in computer "
          "science and artificial intelligence."),
        p("The analytical mappings established in this paper — Hogwarts as distributed "
          "platform, spells as typed APIs, the Sorting Hat as ML classifier, the Marauder's Map "
          "as RTLIS, Voldemort as adversarial agent, Horcruxes as fault-tolerant replication, "
          "and the Ministry as AI governance body — are not mere metaphors. They reveal "
          "genuine structural homologies between the logical architecture of Rowling's fictional "
          "system and the logical architecture of modern computational systems."),
        h2("10.1&nbsp;&nbsp;Educational Implications"),
        p("These mappings have significant implications for computer science education. The "
          "Harry Potter universe provides a culturally accessible, emotionally engaging entry "
          "point for students encountering abstract CS concepts for the first time. The Sorting "
          "Hat's bias problems make the concept of algorithmic fairness vivid and intuitive; "
          "Voldemort's persistence makes the alignment problem concrete; the Floo Network makes "
          "pub-sub messaging memorable."),
        h2("10.2&nbsp;&nbsp;Limitations"),
        p("This analysis is necessarily selective. The Harry Potter universe contains many "
          "magical elements — time-turners, divination, magical creatures — that "
          "were not analyzed here. Future work could extend this analysis to cover temporal "
          "consistency (time-turners as rollback mechanisms), prediction under uncertainty "
          "(Divination as probabilistic forecasting), and emergent behavior in magical "
          "ecosystems."),
        h2("10.3&nbsp;&nbsp;Future Work"),
        p("We identify three promising directions:"),
        num(1, "Extending the analysis to other canonical fictional universes (Middle-earth, "
               "Star Wars, Dune) to develop a general framework for <i>fictional systems "
               "analysis</i> as a CS pedagogy tool."),
        num(2, "Using the HP analogies as the basis for a formal curriculum module in "
               "introductory AI courses."),
        num(3, "Developing interactive simulations of the modeled systems (Sorting Hat "
               "classifier, Floo Network messaging) for classroom use."),
        sp(10),
        p("The intersection of imaginative literature and formal computational analysis is "
          "richer than is commonly acknowledged. We hope this paper serves as both an argument "
          "for and a demonstration of the value of that intersection."),
        PageBreak(),
    )

    # ══════════════════════════════════════════════════════════════════════════
    # REFERENCES
    # ══════════════════════════════════════════════════════════════════════════
    add(sec_title("", "References"), sp(4))
    refs = [
        "[1]&nbsp;&nbsp;J.K. Rowling, <i>Harry Potter and the Philosopher's Stone</i>. London: Bloomsbury, 1997.",
        "[2]&nbsp;&nbsp;J.K. Rowling, <i>Harry Potter and the Chamber of Secrets</i>. London: Bloomsbury, 1998.",
        "[3]&nbsp;&nbsp;J.K. Rowling, <i>Harry Potter and the Prisoner of Azkaban</i>. London: Bloomsbury, 1999.",
        "[4]&nbsp;&nbsp;J.K. Rowling, <i>Harry Potter and the Goblet of Fire</i>. London: Bloomsbury, 2000.",
        "[5]&nbsp;&nbsp;J.K. Rowling, <i>Harry Potter and the Half-Blood Prince</i>. London: Bloomsbury, 2005.",
        "[6]&nbsp;&nbsp;I. Goodfellow, Y. Bengio, and A. Courville, <i>Deep Learning</i>. Cambridge, MA: MIT Press, 2016.",
        "[7]&nbsp;&nbsp;S. Russell, <i>Human Compatible: Artificial Intelligence and the Problem of Control</i>. New York: Viking, 2019.",
        "[8]&nbsp;&nbsp;A.S. Tanenbaum and M. Van Steen, <i>Distributed Systems: Principles and Paradigms</i>, 2nd ed. Upper Saddle River, NJ: Prentice Hall, 2007.",
        "[9]&nbsp;&nbsp;N. Bostrom, <i>Superintelligence: Paths, Dangers, Strategies</i>. Oxford: Oxford University Press, 2014.",
        "[10] S. Barocas, M. Hardt, and A. Narayanan, <i>Fairness and Machine Learning</i>. Cambridge, MA: MIT Press, 2023.",
        "[11] V. Eubanks, <i>Automating Inequality</i>. New York: St. Martin's Press, 2018.",
        "[12] R.T. Fielding, 'Architectural Styles and the Design of Network-Based Software Architectures,' Ph.D. dissertation, Univ. of California, Irvine, 2000.",
        "[13] I.J. Goodfellow, J. Shlens, and C. Szegedy, 'Explaining and Harnessing Adversarial Examples,' in <i>ICLR 2015</i>, 2015.",
        "[14] C. Szegedy et al., 'Intriguing Properties of Neural Networks,' in <i>ICLR 2014</i>, 2014.",
        "[15] A. Vaswani et al., 'Attention Is All You Need,' in <i>NeurIPS 2017</i>, 2017.",
        "[16] E.A. Brewer, 'Towards Robust Distributed Systems,' in <i>PODC 2000</i>, 2000.",
        "[17] L. Lamport, R. Shostak, and M. Pease, 'The Byzantine Generals Problem,' <i>ACM TOPLAS</i>, vol. 4, no. 3, pp. 382&ndash;401, 1982.",
        "[18] E.W. Dijkstra, 'Hierarchical Ordering of Sequential Processes,' <i>Acta Informatica</i>, vol. 1, no. 2, pp. 115&ndash;138, 1971.",
        "[19] P.Th. Eugster, P.A. Felber, R. Guerraoui, and A. Kermarrec, 'The Many Faces of Publish/Subscribe,' <i>ACM Computing Surveys</i>, vol. 35, no. 2, pp. 114&ndash;131, 2003.",
        "[20] J.H. Saltzer and M.D. Schroeder, 'The Protection of Information in Computer Systems,' <i>Proceedings of the IEEE</i>, vol. 63, no. 9, pp. 1278&ndash;1308, 1975.",
        "[21] B. Goodman and S. Flaxman, 'EU Regulations on Algorithmic Decision-Making and a \"Right to Explanation\",' <i>AI Magazine</i>, vol. 38, no. 3, pp. 50&ndash;57, 2017.",
        "[22] J. Zhao et al., 'Men Also Like Shopping: Reducing Gender Bias Amplification using Corpus-Level Constraints,' in <i>EMNLP 2017</i>, 2017.",
        "[23] L. Atzori, A. Iera, and G. Morabito, 'The Internet of Things: A Survey,' <i>Computer Networks</i>, vol. 54, no. 15, pp. 2787&ndash;2805, 2010.",
        "[24] Y. Li et al., 'A Survey on Entity Resolution,' <i>Int. J. Computer Science and Mobile Computing</i>, 2014.",
        "[25] H. Nissenbaum, <i>Privacy in Context</i>. Stanford, CA: Stanford University Press, 2010.",
        "[26] L. Breiman, 'Random Forests,' <i>Machine Learning</i>, vol. 45, no. 1, pp. 5&ndash;32, 2001.",
        "[27] R. Coulom, 'Efficient Selectivity and Backup Operators in Monte-Carlo Tree Search,' in <i>Computers and Games 2006</i>.",
        "[28] R.M. Monarch, <i>Human-in-the-Loop Machine Learning</i>. Shelter Island, NY: Manning, 2021.",
        "[29] J.B. Goodenough, 'Exception Handling: Issues and a Proposed Notation,' <i>Commun. ACM</i>, vol. 18, no. 12, pp. 683&ndash;696, 1975.",
        "[30] P.A. Bernstein, V. Hadzilacos, and N. Goodman, <i>Concurrency Control and Recovery in Database Systems</i>. Addison-Wesley, 1987.",
        "[31] J.R.R. Tolkien, <i>On Fairy-Stories</i>. Oxford: Oxford University Press, 1947.",
        "[32] Anthropic, 'Building Effective Agents,' Technical Report, 2024.",
        "[33] T. Gillespie, <i>Custodians of the Internet</i>. New Haven: Yale University Press, 2018.",
        "[34] P. Chen, L. Desmet, and C. Huygens, 'A Study on Advanced Persistent Threats,' in <i>CMS 2014</i>.",
        "[35] A. Dafoe, 'AI Governance: A Research Agenda,' Future of Humanity Institute, Oxford, 2018.",
        "[36] G.J. Stigler, 'The Theory of Economic Regulation,' <i>Bell J. Economics</i>, vol. 2, no. 1, pp. 3&ndash;21, 1971.",
    ]
    for r in refs:
        add(Paragraph(r, REF))
    add(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # APPENDIX A — SPELL API REFERENCE  (mirrors \appendix \section in main.tex)
    # ══════════════════════════════════════════════════════════════════════════
    add(
        sec_title("Appendix A", "Spell API Reference"),
        p("The following table lists the spells analyzed in this paper, modeled as "
          "typed API functions. Each entry shows the incantation, its equivalent "
          "function signature, return type, and privilege level (PUBLIC, BEGINNER, "
          "INTERMEDIATE, RESTRICTED, or FORBIDDEN)."),
        sp(8),
    )
    add(*make_table(
        ["Incantation", "Function Name", "Return Type", "Privilege Level"],
        [
            ["Lumos",               "illuminate(target)",          "LightEffect",      "PUBLIC"],
            ["Wingardium Leviosa",  "levitate(obj, height)",        "LevitationEffect", "BEGINNER"],
            ["Expelliarmus",        "disarm(target)",              "DisarmEffect",     "PUBLIC"],
            ["Accio",               "summon(object, location)",    "SummonResult",     "INTERMEDIATE"],
            ["Obliviate",           "erase_memory(target, scope)", "MemoryEdit",       "RESTRICTED"],
            ["Avada Kedavra",       "terminate(target)",           "DeathEffect",      "FORBIDDEN"],
            ["Crucio",              "inflict_pain(target, dur)",   "TortureEffect",    "FORBIDDEN"],
            ["Imperio",             "override_will(target, cmd)",  "ControlEffect",    "FORBIDDEN"],
            ["Protego",             "shield(caster)",              "ShieldBarrier",    "PUBLIC"],
            ["Finite Incantatem",   "rollback(effect)",            "RollbackResult",   "PUBLIC"],
        ],
        col_w=[3.8*cm, 4.8*cm, 3.8*cm, 3.6*cm],
        caption_txt="Table A.1 — Selected Spells Modeled as API Functions (from main.tex Appendix A)",
    ))
    add(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # APPENDIX B — AGENT SYSTEM ARCHITECTURE  (mirrors Appendix B in main.tex)
    # ══════════════════════════════════════════════════════════════════════════
    add(
        sec_title("Appendix B", "Agent System Architecture Diagram"),
        p("The following code listing reproduces the agent system message flow "
          "from the generating system (as shown in <i>main.tex</i>, Appendix B). "
          "It illustrates how the Orchestrator dispatches tasks, how the Research Agent "
          "retrieves and analyzes content, how the Writer Agent produces sections, "
          "how the LaTeX Agent converts Markdown, and how the QA system validates output."),
        sp(6),
    )
    add(*code_block(
        "# Orchestrator dispatches tasks\n"
        "orchestrator.dispatch(\n"
        "    ResearchTask(\n"
        "        section_id  = 'S05',\n"
        "        topic       = 'Sorting Hat decision process',\n"
        "        ai_domain   = 'machine learning classification'\n"
        "    )\n"
        ")\n\n"
        "# Research Agent executes\n"
        "chunks = research_skill.search(\n"
        "    'Sorting Hat personality assessment', k=7\n"
        ")\n"
        "analogy = research_skill.find_analogies(\n"
        "    'Sorting Hat', 'ML classifier'\n"
        ")\n"
        "result = ResearchResult(\n"
        "    section_id=  'S05',\n"
        "    chunks    =  chunks,\n"
        "    analogy   =  analogy\n"
        ")\n\n"
        "# Writer Agent receives result\n"
        "section = write_skill.write_section(\n"
        "    title        = 'The Sorting Hat as a Machine Learning Classifier',\n"
        "    research     = result.to_json(),\n"
        "    mode         = 'analytical',\n"
        "    target_words = 900\n"
        ")\n\n"
        "# LaTeX Agent converts Markdown to LaTeX\n"
        "latex_block = latex_skill.md_to_latex(section.markdown)\n"
        "latex_skill.insert_figure(\n"
        "    path    = 'figures/sorting_hat_model.png',\n"
        "    caption = section.figure_caption,\n"
        "    label   = 'fig:sorting_hat'\n"
        ")\n\n"
        "# QA Agent validates structure\n"
        "qa_result = qa_skill.validate_structure(main_tex_content)\n"
        "if not qa_result.passed:\n"
        "    fixed_tex = qa_skill.auto_fix(\n"
        "        qa_result.issues[0], main_tex_content\n"
        "    )",
        "Listing B.1 — Agent system message flow (from main.tex Appendix B). "
        "Shows full pipeline: Orchestrator → Research Agent → Writer Agent "
        "→ LaTeX Agent → QA Agent."
    ))
    add(sp(12))

    return S_


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from reportlab.platypus import NextPageTemplate
    doc = build_doc()
    elements = story()
    # After title page, switch to the header/footer template for all later pages
    elements.insert(elements.index(next(
        e for e in elements if isinstance(e, PageBreak)
    )) + 1, NextPageTemplate("Later"))
    doc.build(elements)

    size_kb = PDF.stat().st_size / 1024
    import re
    data = PDF.read_bytes()
    page_count = len(re.findall(rb"/Type\s*/Page\b", data))
    print(f"PDF ready: {PDF.resolve()}")
    print(f"Pages: {page_count}   Size: {size_kb:.1f} KB")
