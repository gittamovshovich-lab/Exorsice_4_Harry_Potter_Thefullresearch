import re
data = open('output/final.pdf','rb').read().decode('latin-1', errors='replace')
checks = [
    ('Abstract',             'Abstract'),
    ('Keywords',             'Keywords'),
    ('Table of Contents',    'Table of Contents'),
    ('Section 1 Intro',      'Introduction'),
    ('Section 2 Theory',     'Theoretical Framework'),
    ('Section 3 Hogwarts',   'Hogwarts'),
    ('Table 1 (layers)',     'Three-Layer Analytical Framework'),
    ('Table 2 (nodes)',      'Node Types'),
    ('Section 4 API',        'Programmable API'),
    ('Code listing spell',   'wingardium_leviosa'),
    ('Section 5 SortHat',    'Sorting Hat'),
    ('Equation formal',      'argmax'),
    ('Section 6 Map',        "Marauder"),
    ('Section 7 Voldemort',  'Adversarial Threat'),
    ('Table 3 attacks',      'Adversarial ML Attack'),
    ('Section 8 Horcrux',    'Horcrux'),
    ('Section 9 Ethics',     'Algorithmic Governance'),
    ('Section 10 Conclusion','Conclusion'),
    ('References section',   'References'),
    ('Appendix A',           'Spell API Reference'),
    ('Appendix A table',     'Wingardium Leviosa'),
    ('Appendix B listing',   'orchestrator.dispatch'),
    ('Figure captions',      'Figure 1'),
    ('Numbered list §1',     'contributions'),
    ('Bullet list §2',       'Distributed Systems'),
    ('IEEE refs',            'Bloomsbury'),
    ('CAP theorem',          'CAP'),
    ('Floo Network',         'Floo'),
    ('HITL override',        'HITL'),
    ('Alignment problem',    'alignment problem'),
]
print("Content verification from main.tex:")
print("-" * 52)
passed = failed = 0
for label, term in checks:
    found = term in data
    if found: passed += 1
    else: failed += 1
    status = "PASS" if found else "MISSING"
    print(f"  {status:<8} {label}")
print("-" * 52)
print(f"  {passed}/{passed+failed} elements verified present")

pages = len(re.findall(rb"/Type\s*/Page\b", open('output/final.pdf','rb').read()))
print(f"  Pages: {pages}")
import os
print(f"  Size:  {os.path.getsize('output/final.pdf')/1024:.1f} KB")
