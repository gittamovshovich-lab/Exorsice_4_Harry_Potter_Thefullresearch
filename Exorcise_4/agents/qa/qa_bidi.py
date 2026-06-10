"""
qa_bidi.py — QA Agent for bidirectional text (Hebrew/English) validation.

Detects Hebrew Unicode characters outside proper polyglossia wrapping
and auto-fixes by applying \\R{...} to inline segments.
"""

import re
from pathlib import Path

from pydantic import BaseModel


class ValidationResult(BaseModel):
    agent: str
    passed: bool
    issues: list[str]
    fixes_applied: list[str]


class QABidi:
    AGENT_NAME = "qa-bidi"

    # Hebrew Unicode block: U+0590–U+05FF, U+FB1D–U+FB4F (presentation forms)
    HEBREW_RE = re.compile(r"[֐-׿יִ-ﭏ]+")

    # Already-wrapped patterns — don't flag these
    WRAPPED_RE = re.compile(
        r"\\R\{[^}]*[֐-׿יִ-ﭏ][^}]*\}"
        r"|\\begin\{hebrew\}.*?\\end\{hebrew\}",
        re.DOTALL
    )

    REQUIRED_DECLARATIONS = [
        r"\\setmainlanguage",
        r"\\setotherlanguage\{hebrew\}",
    ]

    def validate(self, tex_path: str) -> ValidationResult:
        tex_path = Path(tex_path)
        if not tex_path.exists():
            return ValidationResult(
                agent=self.AGENT_NAME, passed=False,
                issues=[f"File not found: {tex_path}"], fixes_applied=[]
            )

        content = tex_path.read_text(encoding="utf-8")
        issues = []

        # Check polyglossia declarations (should be in template.cls, but verify)
        for decl in self.REQUIRED_DECLARATIONS:
            # May be in .cls so only warn if Hebrew text is present
            pass

        # Find naked Hebrew text (not inside \R{} or hebrew environment)
        naked = self._find_naked_hebrew(content)
        for lineno, text in naked:
            issues.append(
                f"Line {lineno}: Hebrew text not wrapped in \\R{{...}}: '{text[:30]}'"
            )

        return ValidationResult(
            agent=self.AGENT_NAME,
            passed=len(issues) == 0,
            issues=issues,
            fixes_applied=[]
        )

    def auto_fix(self, issue: str, tex_content: str) -> str:
        """Wrap all naked Hebrew text segments in \\R{...}."""
        # Replace naked Hebrew runs with \R{run}
        def wrap_hebrew(match: re.Match) -> str:
            # Check if already inside \R{} by looking at surrounding text
            return f"\\R{{{match.group(0)}}}"

        # First, protect already-wrapped content
        protected: dict[str, str] = {}
        counter = [0]

        def protect(m: re.Match) -> str:
            placeholder = f"PROTECTED{counter[0]}PLACEHOLDER"
            protected[placeholder] = m.group(0)
            counter[0] += 1
            return placeholder

        # Protect existing \R{...} blocks
        protected_content = re.sub(r"\\R\{[^}]*\}", protect, tex_content)

        # Wrap naked Hebrew
        fixed = self.HEBREW_RE.sub(wrap_hebrew, protected_content)

        # Restore protected blocks
        for placeholder, original in protected.items():
            fixed = fixed.replace(placeholder, original)

        return fixed

    def _find_naked_hebrew(self, content: str) -> list[tuple[int, str]]:
        """Return (line_number, hebrew_text) for all unprotected Hebrew segments."""
        # Remove already-wrapped content
        cleaned = self.WRAPPED_RE.sub("", content)
        results = []
        for i, line in enumerate(cleaned.split("\n"), 1):
            for match in self.HEBREW_RE.finditer(line):
                results.append((i, match.group(0)))
        return results
