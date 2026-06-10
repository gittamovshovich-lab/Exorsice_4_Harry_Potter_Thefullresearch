"""
qa_references.py — QA Agent for bibliography and citation validation.

Checks that every \\cite{KEY} in the .tex has a matching @...{KEY in the .bib,
and flags orphan bib entries (present in .bib but never cited).
"""

import re
from pathlib import Path

from pydantic import BaseModel


class ValidationResult(BaseModel):
    agent: str
    passed: bool
    issues: list[str]
    fixes_applied: list[str]


class QAReferences:
    AGENT_NAME = "qa-references"

    def validate(self, tex_path: str) -> ValidationResult:
        tex_path = Path(tex_path)
        bib_path = tex_path.parent / "bibliography.bib"

        issues = []

        if not tex_path.exists():
            return ValidationResult(
                agent=self.AGENT_NAME, passed=False,
                issues=[f"tex not found: {tex_path}"], fixes_applied=[]
            )
        if not bib_path.exists():
            return ValidationResult(
                agent=self.AGENT_NAME, passed=False,
                issues=[f"bib not found: {bib_path}"], fixes_applied=[]
            )

        cite_keys = self._extract_cite_keys(tex_path.read_text(encoding="utf-8"))
        bib_keys = self._extract_bib_keys(bib_path.read_text(encoding="utf-8"))

        orphan_cites = cite_keys - bib_keys
        unused_bib = bib_keys - cite_keys

        for key in sorted(orphan_cites):
            issues.append(f"Orphan citation: \\cite{{{key}}} has no .bib entry")
        for key in sorted(unused_bib):
            issues.append(f"Unused bib entry: @...{{{key}}} is never cited (warning)")

        # Orphan cites are errors; unused bib are warnings only
        errors_only = [i for i in issues if "Orphan" in i]

        return ValidationResult(
            agent=self.AGENT_NAME,
            passed=len(errors_only) == 0,
            issues=issues,
            fixes_applied=[]
        )

    def auto_fix(self, issue: str, tex_content: str) -> str:
        """Remove \\cite{KEY} for orphan citations (conservative fix)."""
        match = re.search(r"Orphan citation: \\cite\{(\w[^}]*)\}", issue)
        if match:
            key = match.group(1)
            # Replace \cite{KEY} with empty string
            tex_content = re.sub(rf"\\cite\{{{re.escape(key)}\}}", "", tex_content)
        return tex_content

    def _extract_cite_keys(self, tex: str) -> set[str]:
        return set(re.findall(r"\\cite\{([^}]+)\}", tex))

    def _extract_bib_keys(self, bib: str) -> set[str]:
        return set(re.findall(r"@\w+\{(\w[^,\s]*),", bib))
