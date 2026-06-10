"""
qa_typeset.py — QA Agent for LaTeX typesetting and compilation validation.

Runs lualatex in draft mode, parses the log for errors,
and applies auto-fixes using the LLM error_fix_template.
"""

import re
import subprocess
from pathlib import Path
from typing import Optional

from pydantic import BaseModel


class LaTeXError(BaseModel):
    line: Optional[int]
    message: str
    context: Optional[str] = None
    error_type: str = "unknown"


class ValidationResult(BaseModel):
    agent: str
    passed: bool
    issues: list[str]
    fixes_applied: list[str]


class QATypeset:
    AGENT_NAME = "qa-typeset"

    # Error type classification patterns
    ERROR_PATTERNS = {
        "missing_dollar":    r"Missing \$ inserted",
        "undefined_command": r"Undefined control sequence",
        "missing_begin":     r"Missing \\begin\{document\}",
        "unmatched_brace":   r"Extra \}, or forgotten \$",
        "overfull_hbox":     r"Overfull \\hbox",
        "missing_package":   r"File .+ not found",
        "babel_conflict":    r"Package babel Error",
    }

    # Auto-fixable patterns (regex → replacement)
    AUTO_FIXES = [
        # Bare ampersands outside tabular
        (r"(?<!\\)&(?!\s*\w+\s*=)", r"\\&"),
        # Bare percent signs in text
        (r"(?<!\\)%(?!\s)", r"\\%"),
        # Bare hash in text (outside \# contexts)
        (r"(?<!\\)#(?!\d)", r"\\#"),
        # Double backslash at end of line in non-tabular (rare false positive)
        # (conservative — only add, never remove)
    ]

    def validate(self, tex_path: str) -> ValidationResult:
        """Run lualatex --draftmode and parse errors from the log."""
        tex_path = Path(tex_path)
        if not tex_path.exists():
            return ValidationResult(
                agent=self.AGENT_NAME,
                passed=False,
                issues=[f"File not found: {tex_path}"],
                fixes_applied=[]
            )

        log_path = tex_path.with_suffix(".log")
        result = subprocess.run(
            ["lualatex", "--draftmode", "--interaction=nonstopmode",
             f"--output-directory={tex_path.parent}", str(tex_path)],
            capture_output=True, text=True, timeout=120
        )

        errors = self._parse_log(log_path if log_path.exists() else None,
                                 result.stdout + result.stderr)

        if not errors:
            return ValidationResult(
                agent=self.AGENT_NAME,
                passed=True,
                issues=[],
                fixes_applied=[]
            )

        return ValidationResult(
            agent=self.AGENT_NAME,
            passed=False,
            issues=[f"Line {e.line}: {e.message}" for e in errors],
            fixes_applied=[]
        )

    def auto_fix(self, issue: str, tex_content: str) -> str:
        """Apply rule-based auto-fixes for known error patterns."""
        fixed = tex_content
        for pattern, replacement in self.AUTO_FIXES:
            fixed = re.sub(pattern, replacement, fixed)
        return fixed

    def _parse_log(self, log_path: Optional[Path],
                   fallback_output: str) -> list[LaTeXError]:
        errors = []
        content = ""

        if log_path and log_path.exists():
            content = log_path.read_text(encoding="utf-8", errors="replace")
        else:
            content = fallback_output

        # Find error lines: LaTeX errors start with "! "
        for i, line in enumerate(content.split("\n")):
            if line.startswith("! "):
                error_msg = line[2:].strip()
                line_num = self._extract_line_number(content, i)
                error_type = self._classify_error(error_msg)
                errors.append(LaTeXError(
                    line=line_num,
                    message=error_msg,
                    error_type=error_type
                ))

        return errors

    def _extract_line_number(self, log_content: str, error_idx: int) -> Optional[int]:
        lines = log_content.split("\n")
        for j in range(error_idx, min(error_idx + 5, len(lines))):
            match = re.search(r"l\.(\d+)", lines[j])
            if match:
                return int(match.group(1))
        return None

    def _classify_error(self, message: str) -> str:
        for error_type, pattern in self.ERROR_PATTERNS.items():
            if re.search(pattern, message):
                return error_type
        return "unknown"
