"""
latex_skill.py — Natural language wrapper around LaTeX generation capabilities.

This skill converts Markdown content into valid LuaLaTeX source blocks.
All methods return strings ready for insertion into main.tex.
"""

import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class LaTeXValidationError(Exception):
    message: str
    line: Optional[int] = None
    context: Optional[str] = None


class LaTeXSkill:
    """
    Natural-language-friendly interface for LaTeX generation.
    Call methods in plain terms; the skill handles all LaTeX syntax.
    """

    # Characters that must be escaped in LaTeX text mode
    SPECIAL_CHARS = {
        "&":  r"\&",
        "%":  r"\%",
        "$":  r"\$",
        "#":  r"\#",
        "_":  r"\_",
        "{":  r"\{",
        "}":  r"\}",
        "~":  r"\textasciitilde{}",
        "^":  r"\textasciicircum{}",
        "\\": r"\textbackslash{}",
    }

    def md_to_latex(self, markdown: str) -> str:
        """Convert a Markdown section body to LaTeX. Does NOT wrap in \\section{}."""
        text = markdown

        # Bold: **text** → \textbf{text}
        text = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", text)

        # Italic: *text* → \textit{text}
        text = re.sub(r"\*(.+?)\*", r"\\textit{\1}", text)

        # Inline code: `code` → \lstinline|code|
        text = re.sub(r"`([^`]+)`", r"\\lstinline|\1|", text)

        # Bullet lists
        text = self._convert_bullet_list(text)

        # Numbered lists
        text = self._convert_numbered_list(text)

        # Citations [KEY] → \cite{KEY}
        text = re.sub(r"\[([A-Za-z][A-Za-z0-9_:\-]+)\]", r"\\cite{\1}", text)

        # Paragraph breaks
        text = re.sub(r"\n{2,}", "\n\n", text)

        return text.strip()

    def wrap_section(self, level: int, title: str, body: str,
                     label: Optional[str] = None) -> str:
        """
        Wrap content in a LaTeX section command.

        Args:
            level: 1=section, 2=subsection, 3=subsubsection
            title: Section title text
            body: Already-converted LaTeX body text
            label: Optional \\label{} for cross-referencing
        """
        cmds = {1: "section", 2: "subsection", 3: "subsubsection"}
        cmd = cmds.get(level, "section")
        label_str = f"\n\\label{{{label}}}" if label else ""
        return f"\n\\{cmd}{{{title}}}{label_str}\n\n{body}\n"

    def insert_figure(self, path: str, caption: str, label: str,
                      width: str = "0.8\\linewidth",
                      position: str = "H") -> str:
        """Insert a figure with caption and label."""
        return (
            f"\n\\begin{{figure}}[{position}]\n"
            f"\\centering\n"
            f"\\includegraphics[width={width}]{{{path}}}\n"
            f"\\caption{{{caption}}}\n"
            f"\\label{{{label}}}\n"
            f"\\end{{figure}}\n"
        )

    def insert_table(self, headers: list[str], rows: list[list[str]],
                     caption: str, label: str,
                     col_spec: Optional[str] = None) -> str:
        """
        Insert a booktabs-style table.

        Args:
            headers: List of column header strings
            rows: List of rows, each a list of cell strings
            caption: Table caption
            label: Table \\label{} key
            col_spec: LaTeX column specification (auto-generated if None)
        """
        n_cols = len(headers)
        if col_spec is None:
            col_spec = "l" + "X" * (n_cols - 1) if n_cols > 1 else "X"
            env = "tabularx}{\\linewidth"
        else:
            env = f"tabular"

        header_row = " & ".join(
            f"\\textbf{{{self.escape_text(h)}}}" for h in headers
        )
        data_rows = "\\\\\n\\addlinespace\n".join(
            " & ".join(self.escape_text(str(c)) for c in row)
            for row in rows
        )

        return (
            f"\n\\begin{{table}}[H]\n"
            f"\\centering\n"
            f"\\caption{{{caption}}}\n"
            f"\\label{{{label}}}\n"
            f"\\begin{{{env}}}{{{col_spec}}}\n"
            f"\\toprule\n"
            f"\\rowh\n"
            f"{header_row} \\\\\n"
            f"\\midrule\n"
            f"{data_rows} \\\\\n"
            f"\\bottomrule\n"
            f"\\end{{{env.split('}')[0]}}}\n"
            f"\\end{{table}}\n"
        )

    def insert_code_block(self, code: str, language: str = "Python",
                           caption: str = "") -> str:
        """Insert a syntax-highlighted code listing."""
        caption_str = f",caption={{{caption}}}" if caption else ""
        return (
            f"\n\\begin{{lstlisting}}[language={language}{caption_str}]\n"
            f"{code}\n"
            f"\\end{{lstlisting}}\n"
        )

    def insert_equation(self, latex_math: str, label: Optional[str] = None,
                        inline: bool = False) -> str:
        """Insert a mathematical equation."""
        if inline:
            return f"${latex_math}$"
        label_str = f"\\label{{{label}}}\n" if label else ""
        return f"\n\\[\n{label_str}{latex_math}\n\\]\n"

    def escape_text(self, text: str) -> str:
        """Escape all LaTeX special characters in a plain-text string."""
        result = ""
        for ch in text:
            result += self.SPECIAL_CHARS.get(ch, ch)
        return result

    def _convert_bullet_list(self, text: str) -> str:
        lines = text.split("\n")
        result = []
        in_list = False
        for line in lines:
            if re.match(r"^\s*[-*]\s+", line):
                item = re.sub(r"^\s*[-*]\s+", "", line)
                if not in_list:
                    result.append("\\begin{itemize}")
                    in_list = True
                result.append(f"  \\item {item}")
            else:
                if in_list:
                    result.append("\\end{itemize}")
                    in_list = False
                result.append(line)
        if in_list:
            result.append("\\end{itemize}")
        return "\n".join(result)

    def _convert_numbered_list(self, text: str) -> str:
        lines = text.split("\n")
        result = []
        in_list = False
        for line in lines:
            if re.match(r"^\s*\d+\.\s+", line):
                item = re.sub(r"^\s*\d+\.\s+", "", line)
                if not in_list:
                    result.append("\\begin{enumerate}")
                    in_list = True
                result.append(f"  \\item {item}")
            else:
                if in_list:
                    result.append("\\end{enumerate}")
                    in_list = False
                result.append(line)
        if in_list:
            result.append("\\end{enumerate}")
        return "\n".join(result)

    def validate_syntax(self, tex: str) -> list[str]:
        """
        Basic static validation of LaTeX syntax.
        Returns list of error messages (empty = valid).
        """
        errors = []
        open_envs = []
        for i, line in enumerate(tex.split("\n"), 1):
            begin = re.findall(r"\\begin\{(\w+)\}", line)
            end = re.findall(r"\\end\{(\w+)\}", line)
            for env in begin:
                open_envs.append((env, i))
            for env in end:
                if open_envs and open_envs[-1][0] == env:
                    open_envs.pop()
                else:
                    errors.append(
                        f"Line {i}: \\end{{{env}}} without matching \\begin{{{env}}}"
                    )
        for env, lineno in open_envs:
            errors.append(f"Line {lineno}: \\begin{{{env}}} never closed")
        return errors
