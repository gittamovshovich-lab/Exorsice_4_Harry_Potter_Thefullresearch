import pdfplumber, os, re

pdf_path = "output/final.pdf"
full_text = ""
with pdfplumber.open(pdf_path) as pdf:
    page_count = len(pdf.pages)
    for page in pdf.pages:
        t = page.extract_text() or ""
        full_text += t + "\n"

checks = [
    ("Abstract",              "Abstract"),
    ("Keywords",              "Keywords"),
    ("Table of Contents",     "Table of Contents"),
    ("Section 1 Intro",       "Introduction"),
    ("Section 2 Theory",      "Theoretical Framework"),
    ("Section 3 Hogwarts",    "Hogwarts"),
    ("Table 1 (layers)",      "Three-Layer"),
    ("Table 2 (nodes)",       "Node Types"),
    ("Section 4 API",         "Programmable API"),
    ("Code listing",          "wingardium_leviosa"),
    ("Section 5 SortHat",     "Sorting Hat"),
    ("Equation/math formal",  "argmax"),
    ("Section 6 Map",         "Marauder"),
    ("Section 7 Voldemort",   "Adversarial Threat"),
    ("Table 3 attacks",       "Adversarial ML Attack"),
    ("Section 8 Horcrux",     "Horcrux"),
    ("Section 9 Ethics",      "Algorithmic Governance"),
    ("Section 10 Conclusion", "Conclusion"),
    ("References",            "References"),
    ("Appendix A",            "Spell API Reference"),
    ("Appendix B code",       "orchestrator.dispatch"),
    ("Appendix A table",      "Wingardium Leviosa"),
    ("CAP theorem",           "CAP theorem"),
    ("Floo Network",          "Floo Network"),
    ("HITL override",         "HITL"),
    ("Alignment problem",     "alignment problem"),
    ("Bias / fairness",       "algorithmic fairness"),
    ("Numbered contrib §1",   "formal analysis of Hogwarts"),
    ("Bullet list §2",        "Distributed Systems"),
    ("IEEE refs Rowling",     "Bloomsbury"),
]

print("Content verification (text-extracted from PDF):")
print("-" * 56)
passed = failed = 0
for label, term in checks:
    found = term.lower() in full_text.lower()
    if found: passed += 1
    else: failed += 1
    print(f"  {'PASS' if found else 'MISSING':<8} {label}")

print("-" * 56)
print(f"  {passed}/{passed+failed} elements present")
print(f"  Pages: {page_count}")
print(f"  Size:  {os.path.getsize(pdf_path)/1024:.1f} KB")
print(f"  Total chars extracted: {len(full_text):,}")
