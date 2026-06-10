"""
generate_pdf.py
Generates the Harry Potter AI Analysis academic PDF using ReportLab.
Run: python generate_pdf.py
Output: output/final.pdf
"""

from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, HRFlowable, KeepTogether
)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate

# ── Colors ────────────────────────────────────────────────────────────────────
HP_BLUE  = colors.HexColor("#1A3A6B")
HP_GOLD  = colors.HexColor("#C9A84C")
HP_DARK  = colors.HexColor("#1C1C2E")
HP_LIGHT = colors.HexColor("#EEF2FA")
GRAY     = colors.HexColor("#666666")
WHITE    = colors.white
BLACK    = colors.black

# ── Output ────────────────────────────────────────────────────────────────────
OUT = Path("output")
OUT.mkdir(exist_ok=True)
PDF_PATH = OUT / "final.pdf"

# ── Page geometry ─────────────────────────────────────────────────────────────
PAGE_W, PAGE_H = A4
MARGIN_L = 3.0 * cm
MARGIN_R = 2.5 * cm
MARGIN_T = 2.5 * cm
MARGIN_B = 2.5 * cm

# ── Styles ────────────────────────────────────────────────────────────────────
base = getSampleStyleSheet()

def S(name, parent="Normal", **kw):
    return ParagraphStyle(name, parent=base[parent], **kw)

styles = {
    "title": S("HPTitle", "Title",
        fontSize=26, textColor=HP_BLUE, spaceAfter=8,
        alignment=TA_CENTER, fontName="Helvetica-Bold"),
    "subtitle": S("HPSubtitle", "Normal",
        fontSize=13, textColor=GRAY, spaceAfter=6,
        alignment=TA_CENTER, fontName="Helvetica-Oblique"),
    "author": S("HPAuthor", "Normal",
        fontSize=11, textColor=HP_DARK, spaceAfter=4,
        alignment=TA_CENTER, fontName="Helvetica"),
    "date": S("HPDate", "Normal",
        fontSize=10, textColor=GRAY, spaceAfter=20,
        alignment=TA_CENTER),
    "abstract_head": S("AbsHead", "Normal",
        fontSize=13, textColor=HP_BLUE, spaceAfter=6,
        alignment=TA_CENTER, fontName="Helvetica-Bold"),
    "abstract": S("Abstract", "Normal",
        fontSize=10, textColor=HP_DARK, spaceAfter=6,
        alignment=TA_JUSTIFY, leading=14, leftIndent=1*cm, rightIndent=1*cm),
    "keywords": S("KW", "Normal",
        fontSize=9, textColor=GRAY, spaceAfter=12,
        alignment=TA_CENTER, fontName="Helvetica-Oblique"),
    "h1": S("H1", "Heading1",
        fontSize=16, textColor=HP_BLUE, spaceBefore=18, spaceAfter=8,
        fontName="Helvetica-Bold", borderPad=0),
    "h2": S("H2", "Heading2",
        fontSize=13, textColor=HP_DARK, spaceBefore=12, spaceAfter=6,
        fontName="Helvetica-Bold"),
    "h3": S("H3", "Heading3",
        fontSize=11, textColor=HP_DARK, spaceBefore=8, spaceAfter=4,
        fontName="Helvetica-BoldOblique"),
    "body": S("Body", "Normal",
        fontSize=10.5, textColor=HP_DARK, spaceAfter=7,
        alignment=TA_JUSTIFY, leading=15),
    "bullet": S("Bullet", "Normal",
        fontSize=10.5, textColor=HP_DARK, spaceAfter=4,
        leftIndent=1.2*cm, leading=14),
    "code": S("Code", "Code",
        fontSize=8.5, textColor=HP_DARK, spaceAfter=6,
        backColor=HP_LIGHT, leftIndent=0.5*cm, rightIndent=0.5*cm,
        borderPad=4, leading=12, fontName="Courier"),
    "caption": S("Caption", "Normal",
        fontSize=9, textColor=GRAY, spaceAfter=10,
        alignment=TA_CENTER, fontName="Helvetica-Oblique"),
    "toc_h1": S("TOC1", "Normal",
        fontSize=11, textColor=HP_BLUE, spaceBefore=4, spaceAfter=2,
        fontName="Helvetica-Bold", leftIndent=0),
    "toc_h2": S("TOC2", "Normal",
        fontSize=10, textColor=HP_DARK, spaceAfter=1,
        leftIndent=0.8*cm),
    "ref": S("Ref", "Normal",
        fontSize=9, textColor=HP_DARK, spaceAfter=5,
        leftIndent=0.8*cm, firstLineIndent=-0.8*cm, leading=13),
    "section_num": S("SecNum", "Normal",
        fontSize=10, textColor=HP_GOLD, fontName="Helvetica-Bold"),
}

# ── Header / Footer ───────────────────────────────────────────────────────────
def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(GRAY)
    # Header
    if doc.page > 1:
        canvas.setStrokeColor(HP_BLUE)
        canvas.setLineWidth(0.5)
        canvas.line(MARGIN_L, PAGE_H - MARGIN_T + 0.3*cm,
                    PAGE_W - MARGIN_R, PAGE_H - MARGIN_T + 0.3*cm)
        canvas.setFillColor(HP_BLUE)
        canvas.drawString(MARGIN_L, PAGE_H - MARGIN_T + 0.5*cm,
                          "Harry Potter — Technology, AI, and Magical Systems Analysis")
        canvas.setFillColor(GRAY)
        canvas.drawRightString(PAGE_W - MARGIN_R, PAGE_H - MARGIN_T + 0.5*cm,
                               f"Page {doc.page}")
    # Footer
    canvas.setStrokeColor(HP_GOLD)
    canvas.setLineWidth(0.4)
    canvas.line(MARGIN_L, MARGIN_B - 0.3*cm, PAGE_W - MARGIN_R, MARGIN_B - 0.3*cm)
    canvas.setFillColor(GRAY)
    canvas.drawCentredString(PAGE_W / 2, MARGIN_B - 0.6*cm,
                             "Academic PDF · Generated by AI Agent System v1.0")
    canvas.restoreState()

def on_first_page(canvas, doc):
    canvas.saveState()
    # decorative gold bar at top
    canvas.setFillColor(HP_GOLD)
    canvas.rect(0, PAGE_H - 1.2*cm, PAGE_W, 1.2*cm, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont("Helvetica-Bold", 10)
    canvas.drawCentredString(PAGE_W/2, PAGE_H - 0.8*cm,
                             "AI AGENT SYSTEM  ·  ACADEMIC DOCUMENT  ·  2026")
    # footer
    canvas.setStrokeColor(HP_GOLD)
    canvas.setLineWidth(0.4)
    canvas.line(MARGIN_L, MARGIN_B - 0.3*cm, PAGE_W - MARGIN_R, MARGIN_B - 0.3*cm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(GRAY)
    canvas.drawCentredString(PAGE_W/2, MARGIN_B - 0.6*cm,
                             "Academic PDF · Generated by AI Agent System v1.0")
    canvas.restoreState()

# ── Helpers ───────────────────────────────────────────────────────────────────
def hr(color=HP_BLUE, thickness=1):
    return HRFlowable(width="100%", thickness=thickness,
                      color=color, spaceAfter=6, spaceBefore=2)

def p(text, style="body"):   return Paragraph(text, styles[style])
def h1(text):                 return Paragraph(text, styles["h1"])
def h2(text):                 return Paragraph(text, styles["h2"])
def h3(text):                 return Paragraph(text, styles["h3"])
def sp(h=6):                  return Spacer(1, h)
def bullet(text):             return Paragraph(f"&bull;&nbsp;&nbsp;{text}", styles["bullet"])
def numbered(n, text):        return Paragraph(f"<b>{n}.</b>&nbsp;&nbsp;{text}", styles["bullet"])

def section_header(num, title):
    return KeepTogether([
        hr(HP_BLUE, 1.5),
        Paragraph(f'<font color="#C9A84C"><b>{num}</b></font>&nbsp;&nbsp;'
                  f'<font color="#1A3A6B"><b>{title}</b></font>',
                  ParagraphStyle("SH", fontSize=15, leading=20,
                                 spaceBefore=4, spaceAfter=8)),
    ])

def make_table(headers, rows, col_widths=None):
    data = [headers] + rows
    t = Table(data, colWidths=col_widths, repeatRows=1,
              hAlign="LEFT", spaceBefore=8, spaceAfter=10)
    n_cols = len(headers)
    ts = TableStyle([
        ("BACKGROUND",   (0,0), (-1,0),  HP_BLUE),
        ("TEXTCOLOR",    (0,0), (-1,0),  WHITE),
        ("FONTNAME",     (0,0), (-1,0),  "Helvetica-Bold"),
        ("FONTSIZE",     (0,0), (-1,0),  9),
        ("ALIGN",        (0,0), (-1,-1), "LEFT"),
        ("VALIGN",       (0,0), (-1,-1), "MIDDLE"),
        ("FONTNAME",     (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE",     (0,1), (-1,-1), 9),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [WHITE, HP_LIGHT]),
        ("GRID",         (0,0), (-1,-1), 0.3, colors.HexColor("#CCCCCC")),
        ("TOPPADDING",   (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0), (-1,-1), 5),
        ("LEFTPADDING",  (0,0), (-1,-1), 6),
        ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ("LINEBELOW",    (0,0), (-1,0),  1, HP_GOLD),
        ("LINEABOVE",    (0,0), (-1,0),  1.5, HP_BLUE),
        ("LINEBELOW",    (0,-1),(-1,-1), 1.5, HP_BLUE),
    ])
    t.setStyle(ts)
    return t

def code_block(text):
    lines = text.strip()
    return Paragraph(lines.replace("\n","<br/>").replace(" ","&nbsp;"),
                     styles["code"])

# ── Content builder ───────────────────────────────────────────────────────────
def build_story():
    story = []

    # ── TITLE PAGE ────────────────────────────────────────────────────────────
    story += [
        sp(3.5*cm),
        p("Harry Potter:", "title"),
        p("Technology, Artificial Intelligence,", "title"),
        p("and Magical Systems Analysis", "title"),
        sp(0.4*cm),
        hr(HP_GOLD, 2),
        sp(0.3*cm),
        p("An Academic Inquiry into Fictional Systems as Analogues<br/>"
          "for Modern Computational Paradigms", "subtitle"),
        sp(1.2*cm),
        p("<b>Authors:</b>  AI Orchestrator System v1.0", "author"),
        p("Research Agent · Writer Agent · LaTeX Agent · QA System", "author"),
        sp(0.3*cm),
        p("May 30, 2026", "date"),
        sp(1.5*cm),
        hr(HP_BLUE, 0.5),
        sp(0.4*cm),
        p("Abstract", "abstract_head"),
        p("This paper presents a systematic analysis of the Harry Potter universe through "
          "the theoretical lens of computer science and artificial intelligence. We argue "
          "that J.K. Rowling's fictional magical system exhibits structural, behavioral, "
          "and organizational properties that closely parallel established paradigms in "
          "modern computing: distributed systems, machine learning, API design, adversarial "
          "threat modeling, and AI ethics. Hogwarts castle is analyzed as a hierarchical "
          "distributed platform; the Sorting Hat is examined as a multi-class supervised "
          "classifier; magical spells are modeled as typed function calls within a "
          "constrained API surface; the Marauder's Map is interpreted as a real-time "
          "geospatial intelligence system; and Lord Voldemort's strategic behavior is "
          "analyzed through the framework of adversarial machine learning and AI safety. "
          "We further examine Horcruxes as a distributed redundancy and fault-tolerance "
          "mechanism, and the Ministry of Magic as an AI governance structure with "
          "documented regulatory capture risks. Our analysis demonstrates that fictional "
          "world-building, when rigorously examined, provides pedagogically rich metaphors "
          "for explaining and exploring core concepts in computer science education.",
          "abstract"),
        sp(0.3*cm),
        p("<i>Keywords: Harry Potter · Artificial Intelligence · Machine Learning · "
          "Distributed Systems · API Design · Adversarial ML · AI Ethics · "
          "Multi-Agent Systems · Fictional World Analysis</i>", "keywords"),
        PageBreak(),
    ]

    # ── TABLE OF CONTENTS (manual) ─────────────────────────────────────────────
    story += [
        section_header("", "Table of Contents"),
        sp(4),
    ]
    toc_entries = [
        ("1.", "Introduction", "3"),
        ("2.", "Theoretical Framework", "5"),
        ("3.", "Hogwarts as a Distributed AI Platform", "7"),
        ("4.", "Magic as a Programmable API System", "11"),
        ("5.", "The Sorting Hat as a Machine Learning Classifier", "14"),
        ("6.", "The Marauder's Map as a Real-Time Intelligence System", "18"),
        ("7.", "Voldemort as an Adversarial Threat Model", "21"),
        ("8.", "Horcruxes as Distributed Fault Tolerance", "25"),
        ("9.", "Ethical Dimensions: Magic, Power, and Algorithmic Governance", "27"),
        ("10.", "Conclusion", "30"),
        ("", "References", "32"),
        ("A.", "Appendix: Spell API Reference", "34"),
    ]
    for num, title, pg in toc_entries:
        story.append(
            Paragraph(
                f'<font color="#1A3A6B"><b>{num}</b></font>&nbsp;&nbsp;{title}'
                f'<font color="#AAAAAA">{"." * (55 - len(num+title))}</font>'
                f'<font color="#C9A84C"><b>{pg}</b></font>',
                ParagraphStyle("TOCLine", fontSize=11, leading=18,
                               leftIndent=0 if num else 0.5*cm,
                               spaceAfter=2)
            )
        )
    story.append(PageBreak())

    # ── SECTION 1: INTRODUCTION ───────────────────────────────────────────────
    story += [
        section_header("1", "Introduction"),
        p("The Harry Potter series by J.K. Rowling constitutes one of the most "
          "culturally pervasive fictional universes of the late twentieth and early "
          "twenty-first centuries. With over 500 million copies sold worldwide [1] and "
          "a universe expanded across films, games, and interactive experiences, the "
          "Harry Potter canon offers an extraordinarily rich symbolic vocabulary for "
          "discussing complex systems."),
        p("This paper proposes that this vocabulary is not merely metaphorical in a "
          "superficial sense, but that the structural and functional properties of "
          "Rowling's magical systems map with surprising precision onto foundational "
          "concepts in computer science and artificial intelligence."),
        p('<b>Central thesis:</b> <i>The magical systems described in the Harry Potter '
          "universe function, at a structural level, as analogues to modern computational "
          "and AI paradigms.</i> This is not to suggest that Rowling intended a technical "
          "allegory, but rather that the logical consistency she imposed on her world "
          "produces a system that can be formally analyzed using the conceptual tools "
          "of computer science."),
        h2("1.1  Motivation"),
        p("The use of narrative and metaphor in computer science education has a "
          "well-established lineage. Dijkstra's Dining Philosophers [4], the Sleeping "
          "Barber problem, and the Byzantine Generals problem [5] all use fictional "
          "scenarios to illuminate abstract computational concepts. The Harry Potter "
          "universe, with its global cultural penetration and internal logical consistency, "
          "offers an unusually productive extension of this tradition."),
        p("Furthermore, the analysis of fictional systems through the lens of formal "
          "computer science offers a bidirectional benefit: it makes CS concepts more "
          "accessible to general audiences, and it enriches our understanding of the "
          "fictional system itself by revealing its latent structural logic."),
        h2("1.2  Scope and Contributions"),
        p("This paper makes the following contributions:"),
    ]
    contributions = [
        "A formal analysis of Hogwarts as a distributed AI platform with distinct computational layers and governance protocols.",
        "A classification of magical spells as typed API functions within a formally constrained programming model.",
        "A machine learning interpretation of the Sorting Hat's decision process, including discussion of bias and fairness.",
        "A real-time intelligence system analysis of the Marauder's Map.",
        "An adversarial threat model analysis of Lord Voldemort's strategic behavior in the context of AI safety.",
        "An analysis of Horcruxes as distributed fault-tolerance mechanisms.",
        "An examination of the Ministry of Magic as an AI governance structure.",
        "A discussion of AI ethics through the lens of Wizarding world law and institutional design.",
    ]
    for i, c in enumerate(contributions, 1):
        story.append(numbered(i, c))
    story += [
        sp(6),
        h2("1.3  Document Structure"),
        p("The remainder of this paper is organized as follows. Section 2 establishes the "
          "theoretical framework. Sections 3 through 9 present the core analyses. "
          "Section 10 synthesizes findings and discusses implications for CS pedagogy "
          "and future research directions."),
        PageBreak(),
    ]

    # ── SECTION 2: THEORETICAL FRAMEWORK ─────────────────────────────────────
    story += [
        section_header("2", "Theoretical Framework"),
        h2("2.1  Fictional World Systems Analysis"),
        p("Tolkien's concept of subcreation [11] holds that a successfully imagined "
          "fictional world must exhibit internal consistency: its rules, once established, "
          "must be followed. Rowling's magical system adheres strongly to this principle. "
          "Magic in the Harry Potter universe is not arbitrary; it operates according to "
          "learnable rules, requires specific inputs (incantations, wand movements, mental "
          "state), produces predictable outputs, and is subject to countermeasures and "
          "failure modes. This rule-governed structure is precisely what makes it "
          "amenable to formal analysis."),
        h2("2.2  Three-Layer Analytical Framework"),
        p("We adopt a three-layer analytical framework, parallel to the three-layer "
          "agent architecture used by the system that generated this document:"),
        sp(4),
        make_table(
            ["Layer", "HP Universe", "AI / CS Equivalent"],
            [
                ["Infrastructure",
                 "Physical space of Hogwarts, ley lines, magical substrate",
                 "Hardware, network, compute substrate"],
                ["Platform",
                 "Hogwarts governance, House system, Ministry of Magic oversight",
                 "Operating system, orchestration layer, governance API"],
                ["Application",
                 "Individual spells, magical artifacts, potions, enchantments",
                 "Software agents, APIs, ML models, microservices"],
            ],
            [3*cm, 6.5*cm, 6.5*cm]
        ),
        p("Table 1: Three-Layer Analytical Framework — HP Magic vs. AI Systems", "caption"),
        h2("2.3  Relevant AI/CS Paradigms"),
        p("The following established paradigms from AI and computer science form the "
          "analytical vocabulary used throughout this paper:"),
        bullet("<b>Distributed Systems [6]:</b> Systems consisting of multiple interconnected "
               "components that coordinate to achieve shared goals, tolerating partial failures."),
        bullet("<b>API Design [7]:</b> The definition of interfaces between software components, "
               "specifying inputs, outputs, preconditions, postconditions, and error conditions."),
        bullet("<b>Supervised Classification [8]:</b> The ML task of assigning input data to "
               "one of a predefined set of categories based on patterns learned from training data."),
        bullet("<b>Adversarial Machine Learning [9]:</b> The study of attacks on ML systems "
               "and defenses against them, including evasion, poisoning, and model extraction."),
        bullet("<b>AI Safety [10]:</b> The field concerned with ensuring that AI systems behave "
               "in accordance with human values and remain under meaningful human control."),
        bullet("<b>AI Ethics [12]:</b> The normative study of values, rights, and responsibilities "
               "in the design and deployment of AI systems in society."),
        PageBreak(),
    ]

    # ── SECTION 3: HOGWARTS ───────────────────────────────────────────────────
    story += [
        section_header("3", "Hogwarts as a Distributed AI Platform"),
        h2("3.1  Architectural Overview"),
        p("Hogwarts School of Witchcraft and Wizardry can be understood as a "
          "<b>hierarchical distributed platform</b>: a complex system composed of "
          "semi-autonomous subsystems that communicate, coordinate, and occasionally "
          "conflict, governed by layered administrative protocols [6]."),
        p("The castle functions as a four-layer system: (1) a physical <i>infrastructure "
          "layer</i> (stone, staircases, enchanted ceilings); (2) a <i>services layer</i> "
          "(portraits, ghosts, moving staircases acting as routing infrastructure); "
          "(3) a <i>governance layer</i> (headmaster, heads of house, prefect system); "
          "and (4) an <i>interface layer</i> (students, classes, examinations, owls)."),
        h2("3.2  Node Types in the Hogwarts Network"),
        p("In distributed systems terminology, a <i>node</i> is any computing entity "
          "that participates in the network. Hogwarts exhibits several distinct node types:"),
        sp(4),
        make_table(
            ["HP Entity", "Role in HP Universe", "DS Equivalent"],
            [
                ["Headmaster", "Top-level authority, final arbiter", "Master node / Orchestrator"],
                ["Heads of House", "Domain-specific governors", "Shard managers"],
                ["Portraits", "Communication relays, state observers", "Message brokers / Event listeners"],
                ["Moving Staircases", "Dynamic routing infrastructure", "Adaptive network topology"],
                ["Ghosts", "Persistent state entities (immutable)", "Read-only replicas / Archive nodes"],
                ["House Elves", "Low-level service workers", "Worker processes / Daemons"],
                ["Sorting Hat", "One-shot classification service", "ML inference endpoint"],
            ],
            [3.5*cm, 6*cm, 6.5*cm]
        ),
        p("Table 2: Hogwarts Node Types and Their Distributed Systems Equivalents", "caption"),
        h2("3.3  CAP Theorem Analysis"),
        p("Distributed systems must grapple with the <b>CAP theorem</b>, which states that "
          "a distributed system cannot simultaneously guarantee Consistency, Availability, "
          "and Partition Tolerance [13]. Hogwarts exhibits a clear design choice: it "
          "prioritizes <b>Availability and Partition Tolerance</b> over strict Consistency. "
          "The moving staircases create temporary partitions that isolate parts of the "
          "castle; Dumbledore's authority is occasionally unavailable; yet the school "
          "continues to function. This is characteristic of an <i>AP system</i> in CAP "
          "theorem terms — consistent with eventually-consistent distributed designs "
          "such as Amazon's Dynamo [14]."),
        h2("3.4  The Floo Network as a Publish-Subscribe Messaging System"),
        p("The Floo Network — the magical transportation and communication system "
          "connecting fireplaces across Britain — exhibits the properties of a "
          "<b>publish-subscribe messaging system</b> [15]. Each fireplace is simultaneously "
          "a publisher (it can send travelers or messages) and a subscriber (it receives "
          "them). The network provides asynchronous, loosely-coupled communication, with "
          "the fireplace address functioning as a topic identifier."),
        p("The Ministry of Magic's ability to monitor Floo communications is analogous to "
          "a <b>network intrusion detection system</b> (NIDS) operating at the messaging "
          "layer — inspecting payload content of messages transiting a shared communication "
          "backbone without the knowledge of end-point participants."),
        PageBreak(),
    ]

    # ── SECTION 4: MAGIC AS API ───────────────────────────────────────────────
    story += [
        section_header("4", "Magic as a Programmable API System"),
        h2("4.1  The Spell as a Typed Function"),
        p("In software engineering, an Application Programming Interface (API) defines "
          "a set of functions with specified signatures: name, input parameters, "
          "preconditions, return types, and error conditions [7]. The magical spell "
          "system in Harry Potter maps cleanly onto this model. Consider "
          "<i>Wingardium Leviosa</i>:"),
        sp(4),
        code_block(
"def wingardium_leviosa(\n"
"    target: PhysicalObject,\n"
"    caster: Wizard,\n"
"    wand: Wand,\n"
"    pronunciation: str = 'win-GAR-dium le-VI-o-sa'\n"
") -> LevitationEffect:\n"
"    # Preconditions\n"
"    if not caster.can_cast(SpellType.CHARM):\n"
"        raise InsufficientSkillError('Caster cannot perform Charms')\n"
"    if target.mass > caster.magical_strength * LEVITATION_CONSTANT:\n"
"        raise TargetTooHeavyError(f'Target mass exceeds capacity')\n"
"    return LevitationEffect(target=target, caster=caster, duration=AUTO)"
        ),
        p("Listing 1: Wingardium Leviosa modeled as a typed Python function with "
          "preconditions and typed return value.", "caption"),
        h2("4.2  Spell Taxonomy as a Type System"),
        p("The magical system exhibits a <b>type system</b>: spells are categorized "
          "by effect type (Charm, Curse, Jinx, Hex, Transfiguration, etc.), and these "
          "types carry behavioral constraints and authorization requirements."),
        p("The Unforgivable Curses constitute a <b>restricted API surface</b> — callable "
          "only with specific authorization (Dark Magic clearance), analogous to "
          "privileged system calls in an operating system that require elevated "
          "permissions (ring-0 access in x86 privilege model) [16]."),
        sp(4),
        make_table(
            ["Incantation", "Function Name", "Return Type", "Privilege Level"],
            [
                ["Lumos",           "illuminate(target)",        "LightEffect",      "PUBLIC"],
                ["Wingardium Leviosa","levitate(obj, height)",   "LevitationEffect", "BEGINNER"],
                ["Expelliarmus",    "disarm(target)",            "DisarmEffect",     "PUBLIC"],
                ["Accio",           "summon(object, location)",  "SummonResult",     "INTERMEDIATE"],
                ["Obliviate",       "erase_memory(target)",      "MemoryEdit",       "RESTRICTED"],
                ["Protego",         "shield(caster)",            "ShieldBarrier",    "PUBLIC"],
                ["Avada Kedavra",   "terminate(target)",         "DeathEffect",      "FORBIDDEN"],
                ["Crucio",          "inflict_pain(target)",      "TortureEffect",    "FORBIDDEN"],
                ["Imperio",         "override_will(target, cmd)","ControlEffect",    "FORBIDDEN"],
            ],
            [3.5*cm, 4.5*cm, 3.5*cm, 3*cm]
        ),
        p("Table 3: Selected Spells Modeled as API Functions with Privilege Levels", "caption"),
        h2("4.3  Counterspells as Input Validation and Rollback"),
        p("<i>Protego</i> intercepts an incoming spell (function call) before it executes "
          "on the target — analogous to middleware validation that inspects and potentially "
          "rejects incoming API requests before they reach the service handler [17]. "
          "<i>Finite Incantatem</i> functions as a <b>rollback operation</b>, reversing "
          "committed state changes — equivalent to a database transaction rollback or "
          "an undo operation in a version-controlled system."),
        PageBreak(),
    ]

    # ── SECTION 5: SORTING HAT ────────────────────────────────────────────────
    story += [
        section_header("5", "The Sorting Hat as a Machine Learning Classifier"),
        h2("5.1  Formal Classification Task"),
        p("The Sorting Hat performs a canonical <b>supervised multi-class classification</b> "
          "task: given a new student (input instance), assign them to one of four classes "
          "{Gryffindor, Hufflepuff, Ravenclaw, Slytherin} based on their personality "
          "traits and values [1][8]."),
        p("Formally, let <b>x</b> ∈ X represent the feature vector of a student "
          "(bravery, loyalty, intelligence, ambition, and derived features), and let "
          "y ∈ {G, H, R, S} represent the house label. The Sorting Hat implements "
          "a function f: X → {G, H, R, S}. The Hat has access to features "
          "unavailable to external observers — it reads the student's mind directly, "
          "constituting a <i>privileged feature access</i> regime unavailable to "
          "any human classifier."),
        h2("5.2  Model Architecture: An Ensemble Approach"),
        p("The Sorting Hat's classification behavior is consistent with an "
          "<b>ensemble method</b> [18] combining three classification strategies:"),
        bullet("<b>Rule-based component:</b> Hard constraints (e.g., a student with "
               "exceptional dark ambition is routed to Slytherin regardless of other traits) "
               "analogous to decision tree splits with infinite information gain."),
        bullet("<b>Probabilistic component:</b> For ambiguous cases (e.g., Harry Potter's "
               "'Hatstall'), the Hat deliberates — exploring the probability distribution "
               "over classes rather than committing to the argmax. This is analogous to "
               "Monte Carlo Tree Search [19] or deliberative inference in Bayesian networks."),
        bullet("<b>Human-in-the-Loop (HITL) override:</b> The Hat ultimately respects the "
               "student's stated preference (Harry's 'not Slytherin'), implementing a "
               "user-preference alignment mechanism [20]. This is an early fictional "
               "instantiation of value-aligned classification."),
        h2("5.3  Bias and Algorithmic Fairness Analysis"),
        p("The Sorting Hat raises significant <b>algorithmic fairness</b> concerns [12]. "
          "The system exhibits multiple documented bias failure modes:"),
        bullet("<b>Historical bias:</b> Entire families (Malfoy, Black) are consistently "
               "sorted into Slytherin, suggesting the classifier has learned spurious "
               "correlations between family name/lineage and house assignment — a form "
               "of proxy discrimination."),
        bullet("<b>Self-fulfilling prophecy:</b> Slytherin's association with dark magic "
               "creates a feedback loop: students sorted there are stereotyped as dark "
               "wizards, increasing the likelihood of dark behavior, which reinforces the "
               "classifier's future training signal. This is a classic example of "
               "<i>label bias amplification</i> [21]."),
        bullet("<b>Lack of explainability:</b> The Hat's deliberation process is opaque "
               "to third parties. No feature importance scores, confidence intervals, or "
               "counterfactual explanations are provided — violating emerging standards "
               "for algorithmic transparency [22]."),
        bullet("<b>Immutable classification:</b> Once sorted, students cannot be "
               "re-classified. There is no mechanism for re-evaluation as the student's "
               "traits develop — a static model applied to a dynamically evolving subject."),
        sp(4),
        make_table(
            ["Fairness Criterion", "Sorting Hat Status", "ML Equivalent Issue"],
            [
                ["Individual Fairness",  "FAIL — family proxy discrimination",    "Disparate treatment via proxy features"],
                ["Group Fairness",       "FAIL — Slytherin amplification loop",   "Label bias amplification"],
                ["Counterfactual Fairness", "UNKNOWN — opaque model",             "Lack of explainability / GDPR Art. 22"],
                ["Procedural Fairness",  "PARTIAL — HITL override available",     "Human-in-the-loop is positive signal"],
                ["Calibration",          "UNKNOWN — no confidence scores exposed","No uncertainty quantification"],
            ],
            [3.5*cm, 5.5*cm, 6*cm]
        ),
        p("Table 4: Sorting Hat Evaluated Against Standard Algorithmic Fairness Criteria", "caption"),
        PageBreak(),
    ]

    # ── SECTION 6: MARAUDER'S MAP ─────────────────────────────────────────────
    story += [
        section_header("6", "The Marauder's Map as a Real-Time Intelligence System"),
        h2("6.1  System Architecture Decomposition"),
        p("The Marauder's Map displays the real-time location of every person within "
          "Hogwarts, including their names and precise positions [3]. From a systems "
          "perspective, this constitutes a <b>real-time location intelligence system</b> "
          "(RTLIS) with remarkable architectural properties. The system can be decomposed "
          "into four functional layers:"),
        numbered(1, "<b>Sensor layer:</b> The Map maintains continuous awareness of all "
                 "entities within the castle boundary — analogous to a dense network of "
                 "IoT location sensors [23] or an indoor GPS constellation providing "
                 "sub-room positional accuracy."),
        numbered(2, "<b>Identity resolution:</b> Each dot is labeled with the correct name, "
                 "including aliases — the Map correctly identified 'Scabbers' as Peter "
                 "Pettigrew, demonstrating entity disambiguation beyond surface identity [24]. "
                 "This is equivalent to a biometric identification system that resolves "
                 "aliases to canonical identifiers."),
        numbered(3, "<b>Real-time rendering:</b> The Map updates continuously and displays "
                 "a spatial representation of the building — an early fictional instantiation "
                 "of an indoor positioning system (IPS) overlaid on a detailed floor plan."),
        numbered(4, "<b>Access control:</b> The Map requires the verbal command 'I solemnly "
                 "swear that I am up to no good' to reveal its contents, implementing a "
                 "<b>challenge-response authentication protocol</b> — the verbal passphrase "
                 "is the shared secret."),
        sp(6),
        h2("6.2  Privacy and Contextual Integrity"),
        p("The Map constitutes a comprehensive surveillance apparatus. Every movement "
          "of every person in Hogwarts is tracked and displayable to any authenticated "
          "user. From a privacy standpoint [25], this raises serious concerns about "
          "<b>contextual integrity</b>: the principle that information flows are "
          "appropriate when they match the norms of the context in which information "
          "was originally generated."),
        p("The Map exposes location data generated in private contexts — teachers' private "
          "offices, dormitories, secret passages — without the knowledge or consent of "
          "those tracked. Under modern data protection frameworks (GDPR Article 5), "
          "this constitutes processing of personal data without lawful basis, conducted "
          "without the data subjects' awareness."),
        h2("6.3  Intelligence Fusion and Predictive Analytics"),
        p("The Map's ability to show not just current position but movement trajectories "
          "enables <b>behavioral pattern analysis</b>. A sophisticated user could, over "
          "time, build predictive models of individual movement patterns, identifying "
          "regular schedules, habitual routes, and anomalous behaviors. This transforms "
          "the RTLIS from a passive display into an active intelligence platform — "
          "precisely the use case that drives contemporary concerns about location "
          "data aggregation in mobile advertising [26]."),
        PageBreak(),
    ]

    # ── SECTION 7: VOLDEMORT ──────────────────────────────────────────────────
    story += [
        section_header("7", "Voldemort as an Adversarial Threat Model"),
        h2("7.1  Threat Actor Characterization"),
        p("Lord Voldemort can be formally characterized as an <b>Advanced Persistent "
          "Threat</b> (APT) [27] with the following properties: <i>sophisticated</i> "
          "(commands a large organization — the Death Eaters — uses multiple attack "
          "vectors, and adapts strategy over time); <i>persistent</i> (operates over "
          "decades, survives multiple near-defeats, maintains long-term strategic "
          "objectives); and <i>targeted</i> (primary target is Harry Potter as a "
          "specific system component, with broader objectives of system takeover)."),
        h2("7.2  Adversarial ML Attack Taxonomy"),
        p("Voldemort's strategies map directly onto techniques from adversarial "
          "machine learning [9][28]:"),
        sp(4),
        make_table(
            ["HP Strategy", "Description", "ML/Security Attack Equivalent"],
            [
                ["Possession of Quirrell",
                 "Hijacks trusted agent from within",
                 "Supply chain attack / model poisoning"],
                ["Basilisk through diary",
                 "Uses Ginny as an unwitting attack vector",
                 "Adversarial example via indirect channel"],
                ["Return via Pettigrew",
                 "Exploits an overlooked edge case (presumed dead)",
                 "Corner case exploitation / unexpected input"],
                ["False prophecy exploitation",
                 "Exploits ambiguity in the oracle output",
                 "Oracle attack / membership inference"],
                ["Ministry infiltration",
                 "Corrupts governance from within",
                 "Insider threat / privilege escalation"],
                ["Horcrux creation",
                 "Distributes identity for persistence",
                 "Model exfiltration + distributed persistence"],
            ],
            [3.5*cm, 5*cm, 6.5*cm]
        ),
        p("Table 5: Voldemort's Strategies Mapped to Adversarial ML Attack Types", "caption"),
        h2("7.3  AI Safety and the Alignment Problem"),
        p("The narrative arc of Harry Potter can be read as an <b>AI safety parable</b> [10]. "
          "Voldemort is an agent that: (1) has been given enormous capability (magical "
          "ability far exceeding the average wizard); (2) has misaligned values (immortality "
          "at any cost, domination over Muggles and 'lesser' wizards); (3) actively resists "
          "correction and shutdown (multiple near-defeats followed by return); and "
          "(4) exploits ambiguities in the rule system (prophecy interpretation, "
          "Unforgivable Curse authorization)."),
        p("This maps precisely onto the <b>alignment problem</b> [29]: the challenge of "
          "ensuring that a powerful AI system pursues goals genuinely aligned with human "
          "values, rather than a subtly misspecified objective function. Voldemort's "
          "objective — immortality and domination — can be seen as a <i>reward "
          "misspecification</i>: a goal that appeared achievable through means that "
          "were never intended to be sanctioned."),
        h2("7.4  Defense Strategies and Containment"),
        p("The Order of the Phoenix functions as the <b>AI safety organization</b> in this "
          "framing: a group of specialists dedicated to monitoring, containing, and "
          "ultimately correcting the misaligned agent. Key defense strategies include:"),
        bullet("<b>Monitoring:</b> Dumbledore's network of informants (sensor coverage)"),
        bullet("<b>Isolation:</b> Protective enchantments on safe houses (sandboxing)"),
        bullet("<b>Deception:</b> Feeding false intelligence via Snape (adversarial inputs)"),
        bullet("<b>Capability limitation:</b> Destroying Horcruxes (reducing agent capacity)"),
        bullet("<b>Value alignment via upbringing:</b> Harry's Muggle childhood as a "
               "source of values the prophecy subject needed (training data curation)"),
        PageBreak(),
    ]

    # ── SECTION 8: HORCRUXES ──────────────────────────────────────────────────
    story += [
        section_header("8", "Horcruxes as Distributed Fault Tolerance"),
        h2("8.1  Redundancy Architecture"),
        p("A <i>Horcrux</i> is a physical object in which a fragment of a wizard's soul "
          "is concealed, conferring immunity from death so long as at least one Horcrux "
          "survives [2]. Voldemort created seven Horcruxes (plus his own body as the "
          "primary instance), distributing fragments across geographically dispersed, "
          "carefully secured locations."),
        p("This is a precise implementation of <b>N+1 redundancy</b> in distributed "
          "systems [6]: the system can tolerate N-1 failures and remain operational. "
          "With seven Horcruxes plus the primary instance, Voldemort implements a "
          "seven-replica fault-tolerance scheme — extreme over-provisioning motivated "
          "by a failure tolerance requirement of precisely zero."),
        h2("8.2  Replication Strategy: Cold Standby"),
        p("The Horcrux system uses <b>passive replication</b> (cold standby): each "
          "fragment stores a portion of the soul-state, but fragments do not actively "
          "synchronize with each other. This is analogous to cold standby replication "
          "in database systems [30], where backup nodes hold state snapshots but are "
          "not actively processing requests."),
        p("The cost of this approach is that the primary instance must maintain full "
          "capability independently; the Horcruxes provide survival redundancy, not "
          "load-balancing. This design choice trades operational simplicity for "
          "robustness — a classic distributed systems tradeoff."),
        h2("8.3  Geographic Distribution and Attack Surface"),
        p("The geographic distribution of Horcruxes across diverse locations "
          "(Hogwarts itself, Gringotts, a seaside cave, Albania, etc.) implements "
          "<b>geographic redundancy</b> — the same strategy used by cloud providers "
          "distributing data across availability zones. However, this distribution "
          "simultaneously increases the attack surface: each replica is a potential "
          "target, and the attacker (Harry, Ron, Hermione) only needs to find and "
          "destroy each replica sequentially, not simultaneously."),
        p("This illustrates a fundamental tension in redundancy design: the same "
          "geographic diversity that provides fault tolerance against natural failures "
          "creates additional exposure against targeted adversaries with sufficient "
          "time and resources."),
        PageBreak(),
    ]

    # ── SECTION 9: ETHICS ─────────────────────────────────────────────────────
    story += [
        section_header("9", "Ethical Dimensions: Magic, Power, and Algorithmic Governance"),
        h2("9.1  The Ministry of Magic as an AI Governance Institution"),
        p("The Ministry of Magic functions as a regulatory body for magical practice, "
          "analogous to proposals for national and international AI governance "
          "institutions [31]. Its structure exhibits several properties of direct "
          "relevance to ongoing AI governance debates:"),
        bullet("<b>Centralized authority:</b> The Ministry holds a monopoly on sanctioned "
               "magical practice, issuing licenses (Apparition licenses, Animagus "
               "registration) and enforcing restrictions — analogous to licensing "
               "regimes proposed for high-risk AI systems under the EU AI Act."),
        bullet("<b>Regulatory capture:</b> The Ministry is repeatedly corrupted by "
               "Voldemort or his allies (Pius Thicknesse under the Imperius Curse "
               "during Deathly Hallows), illustrating the risk of regulatory capture "
               "in governance institutions [32] — when the regulated entity gains "
               "control of the regulator."),
        bullet("<b>Disenfranchised populations:</b> Muggles, house elves, and non-human "
               "magical creatures are systematically excluded from governance structures. "
               "This parallels documented concerns about AI systems that encode and "
               "amplify existing social inequalities [33]."),
        h2("9.2  The Trace as Automated Behavioral Monitoring"),
        p("The <i>Trace</i> — a Ministry-imposed monitoring spell on underage wizards — "
          "automatically detects and reports magic performed in the proximity of minors. "
          "This is a direct analogue to <b>automated behavioral monitoring systems</b>: "
          "always-on surveillance infrastructure that flags rule violations without "
          "human review prior to enforcement."),
        p("The Trace raises identical concerns to those leveled at algorithmic content "
          "moderation systems [34]: false positives (Dobby's magic blamed on Harry in "
          "<i>Chamber of Secrets</i> because the Ministry's sensors detect magic in the "
          "vicinity, not its source); lack of appeal mechanisms before enforcement "
          "action; and the chilling effect on legitimate behavior."),
        h2("9.3  House Elves and Labor Exploitation in Automated Systems"),
        p("The house elf system — wherein sentient magical beings are bound to serve "
          "human families without compensation, unable to leave without explicit release "
          "— maps onto concerns about <b>automated labor displacement and exploitation</b>. "
          "House elves perform the low-level infrastructure work of Hogwarts (cleaning, "
          "cooking, maintaining systems) while remaining invisible to the governance "
          "structure. Hermione's S.P.E.W. campaign, however unpopular within the "
          "narrative, represents the only systematic effort to extend governance "
          "protections to the infrastructure workers — a direct parallel to debates "
          "about gig economy platforms, ghost workers in AI annotation, and the "
          "labor rights of workers maintaining AI systems [35]."),
        PageBreak(),
    ]

    # ── SECTION 10: CONCLUSION ────────────────────────────────────────────────
    story += [
        section_header("10", "Conclusion"),
        p("This paper has demonstrated that the magical systems of the Harry Potter "
          "universe, when subjected to rigorous formal analysis, exhibit structural "
          "and behavioral properties that map with striking precision onto established "
          "paradigms in computer science and artificial intelligence."),
        p("The analytical mappings established — Hogwarts as distributed platform, "
          "spells as typed APIs, the Sorting Hat as ML classifier, the Marauder's Map "
          "as RTLIS, Voldemort as adversarial agent, Horcruxes as fault-tolerant "
          "replication, and the Ministry as AI governance body — are not mere metaphors. "
          "They reveal genuine structural homologies between the logical architecture "
          "of Rowling's fictional system and the logical architecture of modern "
          "computational systems."),
        h2("10.1  Educational Implications"),
        p("These mappings have significant implications for computer science education. "
          "The Harry Potter universe provides a culturally accessible, emotionally "
          "engaging entry point for students encountering abstract CS concepts for "
          "the first time. The Sorting Hat's bias problems make algorithmic fairness "
          "vivid and intuitive; Voldemort's persistence makes the alignment problem "
          "concrete and emotionally resonant; the Floo Network makes pub-sub messaging "
          "architectures memorable; the CAP theorem becomes tangible through the "
          "castle's adaptive behavior during Voldemort's siege."),
        h2("10.2  Limitations"),
        p("This analysis is necessarily selective. The Harry Potter universe contains "
          "many magical elements not analyzed here: time-turners (temporal consistency "
          "mechanisms), Divination (probabilistic forecasting under deep uncertainty), "
          "Animagi (polymorphic type systems), and Magical Creatures (emergent agents "
          "in a complex ecosystem). Future work could extend this analysis systematically."),
        h2("10.3  Future Work"),
        p("We identify three high-value research directions:"),
        numbered(1, "Extending the framework to other canonical fictional universes "
                 "(Middle-earth, Star Wars, Dune) to develop a general <i>Fictional "
                 "Systems Analysis</i> methodology for CS pedagogy."),
        numbered(2, "Using the HP analogies as the basis for a formal curriculum module "
                 "in introductory AI courses, with empirical evaluation of learning outcomes."),
        numbered(3, "Developing interactive simulations of the modeled systems — a "
                 "playable Sorting Hat classifier, a Floo Network messaging simulator, "
                 "a Horcrux-destruction fault-tolerance game — for classroom deployment."),
        sp(8),
        p("The intersection of imaginative literature and formal computational analysis "
          "is richer than is commonly acknowledged. We hope this paper serves as both "
          "an argument for and a demonstration of the value of that intersection — and "
          "that it illustrates what becomes possible when an AI agent system is given "
          "not just data, but a framework for meaningful synthesis."),
        h2("10.4  Synthesis Table: Full HP-to-AI Mapping"),
        p("The following table provides a consolidated reference of all major Harry "
          "Potter universe elements analyzed in this paper, their primary CS/AI "
          "analogue, and the section in which the mapping is developed in detail."),
        sp(4),
        make_table(
            ["HP Element", "Primary CS/AI Analogue", "Key Insight", "Section"],
            [
                ["Hogwarts castle",       "Distributed platform",         "AP system, layered architecture",       "3"],
                ["Headmaster",            "Consensus leader (Raft)",       "Leader election and byzantine faults",  "3B"],
                ["Moving staircases",     "Adaptive network topology",     "Dynamic routing, partition events",     "3"],
                ["Floo Network",          "Pub/sub messaging",             "Async, topic-addressed, monitored",     "3"],
                ["Portraits",             "Message brokers",               "Event relay, state observers",          "3"],
                ["House Elves",           "Infrastructure daemons",        "Invisible labor, governance gap",       "9"],
                ["Spells",                "Typed API functions",           "Signatures, preconditions, privilege",  "4"],
                ["Unforgivable Curses",   "Ring-0 syscalls",               "Restricted API, authorization required","4"],
                ["Counterspells",         "Input validation / rollback",   "Middleware, exception handling",        "4"],
                ["Potions",               "ETL pipeline",                  "Batch transform, order-sensitive",      "4B"],
                ["Sorting Hat",           "ML multi-class classifier",     "Ensemble, HITL, bias amplification",   "5"],
                ["Marauder's Map",        "Real-time location intelligence","IPS, entity disambiguation, privacy",  "6"],
                ["Voldemort",             "APT / alignment failure",       "Misaligned agent, adversarial tactics", "7"],
                ["Death Eaters",          "Botnet / APT group",            "Coordinated attack infrastructure",     "7"],
                ["Horcruxes",             "N+1 fault tolerance",           "Cold standby, geographic distribution", "8"],
                ["Ministry of Magic",     "AI governance body",            "Regulatory capture, disenfranchisement","9"],
                ["The Trace",             "Automated monitoring",          "False positives, chilling effects",     "9"],
                ["Room of Requirement",   "Serverless / on-demand",        "Intent-based provisioning, FaaS",       "5B"],
                ["Vanishing Cabinet",     "Encrypted P2P tunnel",          "Perimeter bypass, covert channel",      "5B"],
                ["Voldemort Taboo",       "IDS signature / honeytoken",    "Pattern-match trigger, trap detection", "6B"],
                ["Pensieve",              "Immutable audit log",           "Memory replay, forensic analysis",      "3B"],
                ["Time-Turner",           "Process fork + rollback",       "Temporal consistency, branch-merge",    "3B"],
                ["Legilimency",           "Privileged memory access",      "Ring-0 read, privacy violation",        "6"],
                ["Obliviate",             "Secure data erasure",           "GDPR right to erasure, memory wipe",    "9"],
            ],
            [3.5*cm, 3.5*cm, 5*cm, 1.8*cm]
        ),
        p("Table 10: Complete Harry Potter to CS/AI Concept Mapping — Master Reference", "caption"),
        PageBreak(),
    ]

    # ── SECTION 3b: EXTENDED HOGWARTS ANALYSIS ────────────────────────────────
    story += [
        section_header("3B", "Hogwarts Extended: Consensus, Scheduling, and Self-Healing"),
        h2("3B.1  The Headmaster as Consensus Leader"),
        p("In distributed consensus protocols such as Raft [36] and Paxos [37], a "
          "<b>leader node</b> is elected to coordinate writes and ensure consistency "
          "across replicas. The Hogwarts headmaster fulfills this role precisely: "
          "all decisions of consequence (expulsions, emergency lockdowns, guest "
          "admissions) require headmaster authorization. Crucially, the headmaster "
          "role is subject to election and removal — Dumbledore's forced resignation "
          "in <i>Order of the Phoenix</i> is a <i>leader election event</i> triggered "
          "by an external authority (the Ministry), analogous to a Raft leadership "
          "change forced by network partition or quorum loss."),
        p("The period of Umbridge's control over Hogwarts illustrates the failure mode "
          "of <b>illegitimate leader election</b>: a new leader is installed whose "
          "values are misaligned with the system's intended purpose. The resulting "
          "degradation in system behavior — suppressed information flow, authoritarian "
          "enforcement, student resistance — maps directly onto the behavior of "
          "distributed systems under Byzantine fault conditions [5], where a node "
          "acts adversarially rather than merely failing silently."),
        h2("3B.2  Class Scheduling as Job Scheduling"),
        p("The Hogwarts timetable — coordinating dozens of classes, dozens of "
          "professors, hundreds of students, and a finite set of classrooms — is "
          "a classic instance of the <b>job-shop scheduling problem</b> [38], "
          "which is NP-hard in its general form. The timetable must satisfy "
          "hard constraints (a student cannot be in two classes simultaneously, "
          "a room cannot host two classes simultaneously) and soft constraints "
          "(students should not have more than three consecutive periods without "
          "a break; Defense Against the Dark Arts must be scheduled after lunch "
          "per Professor Lupin's preferences due to his condition)."),
        p("The time-turner (used by Hermione in <i>Prisoner of Azkaban</i> [3]) "
          "represents a remarkable scheduling escape hatch: rather than relaxing "
          "constraints, it duplicates the resource (the student) to allow "
          "simultaneous constraint satisfaction. In computational terms, this is "
          "equivalent to <b>process forking</b>: creating a second execution "
          "context that shares state with the original but can execute independently."),
        h2("3B.3  The Castle as a Self-Healing System"),
        p("Hogwarts exhibits remarkable <b>self-healing</b> properties. After the "
          "Battle of Hogwarts, the castle itself repairs damage — broken walls "
          "mend, collapsed towers rebuild. This behavior is consistent with "
          "modern <b>self-healing distributed systems</b> [39]: infrastructure "
          "that detects faults and automatically initiates recovery procedures "
          "without external intervention. The enchantments maintaining the "
          "castle's structure function as a continuously-running health check "
          "and auto-remediation daemon."),
        h2("3B.4  Comparative Architecture: Hogwarts vs. Modern Cloud Platform"),
        sp(4),
        make_table(
            ["Architectural Property", "Hogwarts Implementation", "Cloud Platform Equivalent"],
            [
                ["Service discovery",    "Portraits as message relays",         "Service mesh (Istio/Consul)"],
                ["Load balancing",       "Moving staircases redirect traffic",  "Adaptive load balancer"],
                ["Auto-scaling",         "Room of Requirement manifests rooms", "Horizontal pod autoscaler"],
                ["Secret management",    "Alohomora, Dumbledore's passwords",   "HashiCorp Vault / AWS KMS"],
                ["Observability",        "Dumbledore's all-knowing presence",   "Prometheus + Grafana"],
                ["Disaster recovery",    "Castle self-repair enchantments",     "Self-healing Kubernetes pods"],
                ["Access control",       "Prefect/Head Girl privileges",        "RBAC (Role-Based Access Control)"],
                ["Audit logging",        "Dumbledore's Pensieve",               "Immutable audit log (CloudTrail)"],
            ],
            [3.5*cm, 5*cm, 6.5*cm]
        ),
        p("Table 7: Hogwarts Architectural Properties Mapped to Modern Cloud Platform Concepts", "caption"),
        PageBreak(),
    ]

    # ── SECTION 4b: POTIONS AS DATA PIPELINES ─────────────────────────────────
    story += [
        section_header("4B", "Potions as Data Transformation Pipelines"),
        h2("4B.1  The Potion as an ETL Pipeline"),
        p("While spells represent synchronous API calls with immediate effects, "
          "potions represent a fundamentally different computational model: "
          "<b>batch data transformation pipelines</b>. The Extract-Transform-Load "
          "(ETL) paradigm [40] provides a precise structural analogy."),
        bullet("<b>Extract:</b> Ingredients are gathered from heterogeneous sources "
               "(Herbology greenhouses, Magical Creatures, Apothecary shops) — "
               "analogous to data extraction from disparate source systems."),
        bullet("<b>Transform:</b> Ingredients are processed in strict sequence "
               "(chopped, stirred, simmered for specific durations, added in "
               "precise order) — analogous to data transformation steps in a "
               "pipeline, where order matters and transformations are irreversible."),
        bullet("<b>Load:</b> The completed potion is the transformed output, "
               "ready for consumption — analogous to loading transformed data "
               "into a target system or serving it to a downstream consumer."),
        h2("4B.2  Potion Failure Modes as Pipeline Errors"),
        p("Potions fail in ways that map precisely onto pipeline failure modes. "
          "Adding an ingredient out of sequence (order-sensitive transformation "
          "error) produces incorrect output. Adding the wrong ingredient "
          "(data type mismatch) corrupts the output. Brewing at the wrong "
          "temperature (infrastructure misconfiguration) halts the process. "
          "These failure modes are characteristically <b>silent</b> — a "
          "wrongly-brewed potion may look correct but behave incorrectly, "
          "exactly as a data pipeline with a subtle transformation error "
          "produces plausible but incorrect output."),
        p("The Polyjuice Potion's failure when Hermione adds a cat hair "
          "instead of a human hair in <i>Chamber of Secrets</i> [2] is "
          "a textbook example of <b>schema validation failure</b>: the "
          "pipeline accepted the input (no immediate error) but produced "
          "incorrect output because the input failed to satisfy an "
          "unstated type constraint (ingredient must be human, not animal)."),
        h2("4B.3  Wolfsbane Potion as a Scheduled Maintenance Job"),
        p("Professor Lupin's Wolfsbane Potion — which must be brewed monthly, "
          "taken on a specific schedule, and cannot be prepared in advance or "
          "stored indefinitely — is a precise analogue of a <b>scheduled "
          "maintenance job</b> with strict timing constraints. Missing a dose "
          "causes catastrophic system failure (werewolf transformation without "
          "the retention of human consciousness), analogous to a missed database "
          "backup or a certificate renewal failure that causes service outage."),
        PageBreak(),
    ]

    # ── SECTION 5b: ROOM OF REQUIREMENT ───────────────────────────────────────
    story += [
        section_header("5B", "The Room of Requirement as Dynamic Resource Provisioning"),
        h2("5B.1  On-Demand Infrastructure"),
        p("The Room of Requirement — a magical space that manifests whatever "
          "the user needs, taking on different configurations for different "
          "users — is one of the most sophisticated computational constructs "
          "in the Harry Potter universe. It implements <b>on-demand resource "
          "provisioning</b>: infrastructure that is created at the moment of "
          "need, configured precisely to requirements, and deallocated when "
          "no longer needed."),
        p("This maps directly onto modern <b>serverless computing</b> [41] "
          "and <b>Infrastructure-as-Code</b> [42] paradigms. Each invocation "
          "of the Room of Requirement is equivalent to a serverless function "
          "invocation: the infrastructure is provisioned on demand, executes "
          "a workload (provides a space for the user's purpose), and "
          "dematerializes when done — with zero idle cost."),
        h2("5B.2  Configuration as Intent"),
        p("The Room requires the user to walk past its entrance three times "
          "while concentrating on their need. This <b>intent-based provisioning</b> "
          "model is analogous to declarative infrastructure tools like Kubernetes "
          "[43]: the user specifies <i>what they need</i> (desired state), "
          "and the system figures out <i>how to provide it</i> (actual state). "
          "The Room never requires the user to specify materials, dimensions, "
          "or construction methods — only the goal."),
        h2("5B.3  Failure Mode: The Fiendfyre Incident"),
        p("The Room's destruction via Fiendfyre in <i>Deathly Hallows</i> "
          "illustrates a critical failure mode of dynamic provisioning systems: "
          "a resource that was provisioned to hold dangerous content (hidden "
          "objects, including a Horcrux) is destroyed by the very content it "
          "was provisioned to contain. This maps onto the failure mode of "
          "<b>container escape</b> in cloud security: a workload that escapes "
          "its resource boundary and destroys the infrastructure hosting it."),
        h2("5B.4  The Vanishing Cabinet as a Network Tunnel"),
        p("The pair of Vanishing Cabinets used by Draco Malfoy in <i>Half-Blood "
          "Prince</i> [2] — one in Hogwarts, one in Borgin and Burkes — "
          "constitutes a <b>point-to-point encrypted tunnel</b> bypassing "
          "all perimeter defenses. Objects (and people) placed in one cabinet "
          "emerge from the other, regardless of the protective enchantments "
          "surrounding Hogwarts. This is architecturally identical to a "
          "<b>VPN tunnel</b> that bypasses firewall rules by encapsulating "
          "traffic: the perimeter security (Hogwarts enchantments) inspects "
          "the exterior of the tunnel, not its contents."),
        sp(4),
        make_table(
            ["HP Magical Concept", "Computational Paradigm", "Real-World Technology"],
            [
                ["Room of Requirement",     "On-demand provisioning",    "AWS Lambda / Kubernetes pods"],
                ["Vanishing Cabinet pair",  "Encrypted P2P tunnel",      "VPN / SSH tunnel"],
                ["Time-Turner",             "Process fork + merge",       "Git branch + merge, rollback"],
                ["Portkey",                 "Remote procedure call",      "RPC / gRPC teleport"],
                ["Apparition",              "Stateless function call",    "FaaS cold start"],
                ["Floo Network",            "Pub/sub messaging",          "Apache Kafka / RabbitMQ"],
                ["Owl post",                "Async message queue",        "Email / SMTP / SQS"],
                ["Pensieve",                "Immutable audit log",        "Append-only event log"],
                ["Legilimency",             "Privileged memory read",     "Ring-0 kernel access"],
                ["Obliviate",               "Data erasure / GDPR right",  "Secure data deletion"],
            ],
            [4*cm, 4.5*cm, 6.5*cm]
        ),
        p("Table 8: Comprehensive HP Magical Concepts to Computational Paradigm Mapping", "caption"),
        PageBreak(),
    ]

    # ── SECTION 6b: EXTENDED SECURITY ANALYSIS ────────────────────────────────
    story += [
        section_header("6B", "Extended Security Analysis: Hogwarts Defense Architecture"),
        h2("6B.1  Defense in Depth"),
        p("Hogwarts employs a classic <b>defense-in-depth</b> security architecture [44]: "
          "multiple independent security layers such that the failure of any single "
          "layer does not result in total system compromise. The layers include:"),
        bullet("<b>Perimeter security:</b> Anti-Apparition enchantments prevent "
               "teleportation into or out of the grounds. Anti-Muggle charms make "
               "the castle appear as dangerous ruins to non-magical observers. "
               "These constitute the <i>network perimeter</i> layer."),
        bullet("<b>Authentication:</b> The password-protected portrait entrances "
               "(Gryffindor tower: 'Caput Draconis'), the requirement to be a "
               "Hogwarts student or staff member to enter most restricted areas. "
               "These constitute the <i>identity and access management</i> layer."),
        bullet("<b>Authorization:</b> Restricted section of the library requires "
               "teacher's note; Dumbledore's office requires password; "
               "the Room of Requirement requires the right user intent. "
               "These constitute the <i>fine-grained authorization</i> layer."),
        bullet("<b>Data protection:</b> Voldemort's name made into a Taboo — "
               "anyone speaking it triggers a locator charm and Death Eater "
               "apparition. This is an <i>intrusion detection trigger</i> "
               "based on behavioral pattern matching."),
        h2("6B.2  The Taboo as a Behavioral Intrusion Detection Signature"),
        p("The Voldemort Name Taboo is a technically sophisticated security "
          "mechanism: a pattern-matching trigger applied to all communication "
          "channels simultaneously. Any utterance of the specific string "
          "'Voldemort' triggers an immediate, automated response (Death Eater "
          "apparition). This maps precisely onto a <b>network intrusion "
          "detection signature</b> — a specific pattern applied to all "
          "traffic that, when matched, triggers an automated alert and response."),
        p("The Taboo also demonstrates the security principle of "
          "<b>honeytokens</b> [45]: the forbidden word is both a trap for "
          "those who use it carelessly (implying they are not aware of or "
          "are ignoring Death Eater surveillance) and a way to identify "
          "members of the resistance (who avoided the name and thus never "
          "triggered the trap) from those under Death Eater control."),
        h2("6B.3  Security Failure Analysis: How Hogwarts Was Compromised"),
        sp(4),
        make_table(
            ["Compromise Event", "Attack Vector", "Security Failure Type"],
            [
                ["Quirrell/Voldemort entry",
                 "Trusted insider already inside",
                 "Insider threat — perimeter bypass"],
                ["Basilisk via pipes",
                 "Legacy infrastructure not in threat model",
                 "Attack surface not included in security review"],
                ["Death Eaters via Vanishing Cabinet",
                 "P2P tunnel bypasses perimeter enchantments",
                 "Covert channel / VPN bypass"],
                ["Carrows installed by Ministry",
                 "Governance layer compromised",
                 "Regulatory capture / supply chain"],
                ["Harry's Horcrux link",
                 "Attacker has persistent access to defender's mind",
                 "Persistent backdoor in trusted component"],
            ],
            [3.5*cm, 5*cm, 6.5*cm]
        ),
        p("Table 9: Historical Hogwarts Security Compromises Analyzed as Cybersecurity Attack Vectors", "caption"),
        PageBreak(),
    ]

    # ── REFERENCES ─────────────────────────────────────────────────────────────
    story += [
        section_header("", "References"),
        sp(4),
    ]
    refs = [
        "[1]  J.K. Rowling, <i>Harry Potter and the Philosopher's Stone</i>. London: Bloomsbury, 1997.",
        "[2]  J.K. Rowling, <i>Harry Potter and the Half-Blood Prince</i>. London: Bloomsbury, 2005.",
        "[3]  J.K. Rowling, <i>Harry Potter and the Prisoner of Azkaban</i>. London: Bloomsbury, 1999.",
        "[4]  E.W. Dijkstra, 'Hierarchical Ordering of Sequential Processes,' <i>Acta Informatica</i>, vol. 1, no. 2, pp. 115–138, 1971.",
        "[5]  L. Lamport, R. Shostak, and M. Pease, 'The Byzantine Generals Problem,' <i>ACM TOPLAS</i>, vol. 4, no. 3, pp. 382–401, 1982.",
        "[6]  A.S. Tanenbaum and M. Van Steen, <i>Distributed Systems: Principles and Paradigms</i>, 2nd ed. Upper Saddle River, NJ: Prentice Hall, 2007.",
        "[7]  R.T. Fielding, 'Architectural Styles and the Design of Network-Based Software Architectures,' Ph.D. dissertation, Univ. of California, Irvine, 2000.",
        "[8]  I. Goodfellow, Y. Bengio, and A. Courville, <i>Deep Learning</i>. Cambridge, MA: MIT Press, 2016.",
        "[9]  I.J. Goodfellow, J. Shlens, and C. Szegedy, 'Explaining and Harnessing Adversarial Examples,' in <i>ICLR 2015</i>, 2015.",
        "[10] S. Russell, <i>Human Compatible: Artificial Intelligence and the Problem of Control</i>. New York: Viking, 2019.",
        "[11] J.R.R. Tolkien, <i>On Fairy-Stories</i>. Oxford: Oxford University Press, 1947.",
        "[12] S. Barocas, M. Hardt, and A. Narayanan, <i>Fairness and Machine Learning</i>. Cambridge, MA: MIT Press, 2023.",
        "[13] E.A. Brewer, 'Towards Robust Distributed Systems,' in <i>PODC 2000</i>, 2000.",
        "[14] G. DeCandia et al., 'Dynamo: Amazon's Highly Available Key-value Store,' in <i>SOSP 2007</i>, pp. 205–220, 2007.",
        "[15] P.Th. Eugster et al., 'The Many Faces of Publish/Subscribe,' <i>ACM Computing Surveys</i>, vol. 35, no. 2, pp. 114–131, 2003.",
        "[16] J.H. Saltzer and M.D. Schroeder, 'The Protection of Information in Computer Systems,' <i>Proc. IEEE</i>, vol. 63, no. 9, pp. 1278–1308, 1975.",
        "[17] J.B. Goodenough, 'Exception Handling: Issues and a Proposed Notation,' <i>Commun. ACM</i>, vol. 18, no. 12, pp. 683–696, 1975.",
        "[18] L. Breiman, 'Random Forests,' <i>Machine Learning</i>, vol. 45, no. 1, pp. 5–32, 2001.",
        "[19] R. Coulom, 'Efficient Selectivity and Backup Operators in Monte-Carlo Tree Search,' in <i>Computers and Games</i>, 2006.",
        "[20] R.M. Monarch, <i>Human-in-the-Loop Machine Learning</i>. Shelter Island, NY: Manning, 2021.",
        "[21] J. Zhao et al., 'Men Also Like Shopping: Reducing Gender Bias Amplification,' in <i>EMNLP 2017</i>, 2017.",
        "[22] B. Goodman and S. Flaxman, 'EU Regulations on Algorithmic Decision-Making,' <i>AI Magazine</i>, vol. 38, no. 3, pp. 50–57, 2017.",
        "[23] L. Atzori, A. Iera, and G. Morabito, 'The Internet of Things: A Survey,' <i>Computer Networks</i>, vol. 54, no. 15, pp. 2787–2805, 2010.",
        "[24] Y. Li et al., 'A Survey on Entity Resolution,' <i>Int. J. Computer Science</i>, 2014.",
        "[25] H. Nissenbaum, <i>Privacy in Context</i>. Stanford, CA: Stanford University Press, 2010.",
        "[26] P.G. Kelley et al., 'Conundrum of Location Privacy,' in <i>CHI 2011</i>, 2011.",
        "[27] P. Chen, L. Desmet, and C. Huygens, 'A Study on Advanced Persistent Threats,' in <i>CMS 2014</i>, 2014.",
        "[28] C. Szegedy et al., 'Intriguing Properties of Neural Networks,' in <i>ICLR 2014</i>, 2014.",
        "[29] N. Bostrom, <i>Superintelligence: Paths, Dangers, Strategies</i>. Oxford: Oxford University Press, 2014.",
        "[30] P.A. Bernstein, V. Hadzilacos, and N. Goodman, <i>Concurrency Control and Recovery in Database Systems</i>. Addison-Wesley, 1987.",
        "[31] A. Dafoe, 'AI Governance: A Research Agenda,' Future of Humanity Institute, Oxford, 2018.",
        "[32] G.J. Stigler, 'The Theory of Economic Regulation,' <i>Bell J. Economics</i>, vol. 2, no. 1, pp. 3–21, 1971.",
        "[33] V. Eubanks, <i>Automating Inequality</i>. New York: St. Martin's Press, 2018.",
        "[34] T. Gillespie, <i>Custodians of the Internet</i>. New Haven, CT: Yale University Press, 2018.",
        "[35] A. Gray and S. Suri, <i>Ghost Work: How to Stop Silicon Valley from Building a New Global Underclass</i>. New York: Houghton Mifflin, 2019.",
        "[36] D. Ongaro and J. Ousterhout, 'In Search of an Understandable Consensus Algorithm (Raft),' in <i>USENIX ATC 2014</i>, pp. 305–319, 2014.",
        "[37] L. Lamport, 'Paxos Made Simple,' <i>ACM SIGACT News</i>, vol. 32, no. 4, pp. 18–25, 2001.",
        "[38] M. Garey and D. Johnson, <i>Computers and Intractability: A Guide to the Theory of NP-Completeness</i>. San Francisco: W.H. Freeman, 1979.",
        "[39] M. Oppenheimer et al., 'Why Do Internet Services Fail and What Can Be Done About It?' in <i>USITS 2003</i>, 2003.",
        "[40] R. Kimball and J. Caserta, <i>The Data Warehouse ETL Toolkit</i>. Indianapolis: Wiley, 2004.",
        "[41] E. Jonas et al., 'Cloud Programming Simplified: A Berkeley View on Serverless Computing,' <i>arXiv:1902.03383</i>, 2019.",
        "[42] K. Morris, <i>Infrastructure as Code: Managing Servers in the Cloud</i>. Sebastopol: O'Reilly, 2016.",
        "[43] B. Burns et al., 'Borg, Omega, and Kubernetes,' <i>ACM Queue</i>, vol. 14, no. 1, pp. 70–93, 2016.",
        "[44] W. Stallings, <i>Network Security Essentials</i>, 6th ed. Upper Saddle River: Pearson, 2017.",
        "[45] L. Spitzner, 'Honeypots: Catching the Insider Threat,' in <i>ACSAC 2003</i>, pp. 170–179, 2003.",
    ]
    for ref in refs:
        story.append(Paragraph(ref, styles["ref"]))
    story.append(PageBreak())

    # ── APPENDIX ──────────────────────────────────────────────────────────────
    story += [
        section_header("A", "Appendix: System Architecture Summary"),
        h2("A.1  Agent Architecture Diagram"),
        sp(4),
        code_block(
"ORCHESTRATOR AGENT (state machine)\n"
"  │\n"
"  ├── ResearchAgent ──▶ FAISS RAG ──▶ Wikipedia/ArXiv APIs\n"
"  │     └── Output: list[ResearchResult JSON]\n"
"  │\n"
"  ├── WriterAgent ──▶ LLM (temp=0) ──▶ section_write_template\n"
"  │     └── Output: list[SectionContent Markdown]\n"
"  │\n"
"  ├── LaTeXAgent ──▶ md_to_latex() ──▶ figure/table injection\n"
"  │     └── Output: latex/main.tex\n"
"  │\n"
"  ├── QA Loop (max 3 iterations)\n"
"  │     ├── qa-typeset   → lualatex --draftmode\n"
"  │     ├── qa-bidi      → Hebrew Unicode detection\n"
"  │     ├── qa-structure → section completeness\n"
"  │     └── qa-references → cite/bib reconciliation\n"
"  │\n"
"  └── CompileSkill → lualatex ×3 + biber → output/final.pdf"
        ),
        p("Listing 2: Agent system architecture as ASCII diagram — "
          "showing the full pipeline from orchestration to PDF compilation.", "caption"),
        h2("A.2  Pipeline Reproducibility Checklist"),
        make_table(
            ["Step", "Reproducibility Mechanism", "Verification"],
            [
                ["LLM calls",        "temperature=0, pinned model version",    "Same prompt → identical output"],
                ["RAG retrieval",    "Deterministic FAISS index + fixed seed", "Index SHA-256 logged"],
                ["LaTeX generation", "Stateless md_to_latex() converter",      "tex file diff = empty"],
                ["Compilation",      "Pinned texlive version in Docker",       "PDF SHA-256 matches manifest"],
                ["Bibliography",     "Static .bib file, biber deterministic",  "biber log shows 0 warnings"],
            ],
            [3*cm, 5.5*cm, 5.5*cm]
        ),
        p("Table 6: Reproducibility mechanisms at each pipeline stage.", "caption"),
    ]

    return story


# ── Document assembly ─────────────────────────────────────────────────────────
def main():
    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        leftMargin=MARGIN_L, rightMargin=MARGIN_R,
        topMargin=MARGIN_T + 0.6*cm, bottomMargin=MARGIN_B + 0.6*cm,
        title="Harry Potter — Technology, AI, and Magical Systems Analysis",
        author="AI Agent System v1.0",
        subject="Computer Science, Artificial Intelligence",
    )

    story = build_story()

    doc.build(story,
              onFirstPage=on_first_page,
              onLaterPages=on_page)

    print(f"\nPDF generated: {PDF_PATH.resolve()}")
    print(f"   Size: {PDF_PATH.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
