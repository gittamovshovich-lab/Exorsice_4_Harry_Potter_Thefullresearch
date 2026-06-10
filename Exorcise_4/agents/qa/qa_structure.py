"""
qa_structure.py — QA Agent for document structural validation.

Verifies that all required sections are present in the correct order,
that structural commands (TOC, bibliography, abstract) exist,
and that the section count meets the minimum requirement.
"""

import re
from pathlib import Path

from pydantic import BaseModel


class ValidationResult(BaseModel):
    agent: str
    passed: bool
    issues: list[str]
    fixes_applied: list[str]


REQUIRED_SECTIONS = [
    "Introduction",
    "Theoretical Framework",
    "Hogwarts",
    "Magic",
    "Sorting Hat",
    "Marauder",
    "Voldemort",
    "Horcrux",
    "Ethical",
    "Conclusion",
]

REQUIRED_COMMANDS = [
    (r"\\tableofcontents", "\\tableofcontents"),
    (r"\\printbibliography", "\\printbibliography"),
    (r"\\begin\{abstract\}", "\\begin{abstract}"),
    (r"\\maketitle", "\\maketitle"),
    (r"\\begin\{document\}", "\\begin{document}"),
    (r"\\end\{document\}", "\\end{document}"),
]


class QAStructure:
    AGENT_NAME = "qa-structure"

    def validate(self, tex_path: str) -> ValidationResult:
        tex_path = Path(tex_path)
        if not tex_path.exists():
            return ValidationResult(
                agent=self.AGENT_NAME, passed=False,
                issues=[f"File not found: {tex_path}"], fixes_applied=[]
            )

        content = tex_path.read_text(encoding="utf-8")
        issues = []

        # Check required commands
        for pattern, display in REQUIRED_COMMANDS:
            if not re.search(pattern, content):
                issues.append(f"Missing required command: {display}")

        # Check required sections (keyword match on \section titles)
        section_titles = re.findall(r"\\section\{([^}]+)\}", content)
        combined = " ".join(section_titles).lower()

        for required_keyword in REQUIRED_SECTIONS:
            if required_keyword.lower() not in combined:
                issues.append(
                    f"Missing required section containing keyword: '{required_keyword}'"
                )

        # Check section count
        if len(section_titles) < 8:
            issues.append(
                f"Insufficient sections: found {len(section_titles)}, expected ≥ 8"
            )

        # Check section ordering (Introduction must be first, Conclusion last)
        if section_titles:
            if "introduction" not in section_titles[0].lower():
                issues.append(
                    f"First section should be Introduction, got: '{section_titles[0]}'"
                )
            if "conclusion" not in section_titles[-1].lower():
                issues.append(
                    f"Last section should be Conclusion, got: '{section_titles[-1]}'"
                )

        return ValidationResult(
            agent=self.AGENT_NAME,
            passed=len(issues) == 0,
            issues=issues,
            fixes_applied=[]
        )

    def auto_fix(self, issue: str, tex_content: str) -> str:
        """Inject missing structural elements at appropriate locations."""
        if "\\tableofcontents" in issue:
            # Insert after \maketitle
            tex_content = tex_content.replace(
                "\\maketitle",
                "\\maketitle\n\\clearpage\n\\tableofcontents\n\\clearpage"
            )
        elif "\\printbibliography" in issue:
            # Insert before \end{document}
            tex_content = tex_content.replace(
                "\\end{document}",
                "\\clearpage\n\\printbibliography[heading=bibintoc]\n\n\\end{document}"
            )
        elif "\\begin{abstract}" in issue:
            # Insert after \maketitle
            placeholder = (
                "\\begin{abstract}\n"
                "Abstract text to be generated.\n"
                "\\end{abstract}\n"
            )
            tex_content = tex_content.replace(
                "\\maketitle",
                "\\maketitle\n" + placeholder
            )
        return tex_content
