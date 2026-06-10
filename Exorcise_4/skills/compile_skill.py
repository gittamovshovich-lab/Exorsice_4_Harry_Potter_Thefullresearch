"""
compile_skill.py — Natural language wrapper around LuaLaTeX compilation.

Runs the full three-pass compilation sequence:
  lualatex (pass 1) → biber → lualatex (pass 2) → lualatex (pass 3)
"""

import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class CompileResult:
    success: bool
    pdf_path: str | None
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    log_path: str | None = None


class CompileSkill:
    LUALATEX_ARGS = [
        "--interaction=nonstopmode",
        "--halt-on-error",
    ]

    def compile(self, tex_path: str) -> CompileResult:
        """
        Run the full LuaLaTeX compilation sequence.
        Returns CompileResult with pdf_path on success.
        """
        tex_path = Path(tex_path).resolve()
        output_dir = tex_path.parent
        stem = tex_path.stem

        if not shutil.which("lualatex"):
            return CompileResult(
                success=False,
                pdf_path=None,
                errors=["lualatex not found in PATH"]
            )

        # Pass 1
        r1 = self._run_lualatex(tex_path, output_dir)
        if r1.returncode != 0:
            return CompileResult(
                success=False, pdf_path=None,
                errors=self._extract_errors(output_dir / f"{stem}.log")
            )

        # Biber (bibliography)
        if shutil.which("biber"):
            r_biber = subprocess.run(
                ["biber", str(output_dir / stem)],
                capture_output=True, text=True, timeout=60
            )
            if r_biber.returncode != 0:
                return CompileResult(
                    success=False, pdf_path=None,
                    errors=[f"biber failed: {r_biber.stderr[:500]}"]
                )

        # Pass 2
        r2 = self._run_lualatex(tex_path, output_dir)
        if r2.returncode != 0:
            return CompileResult(
                success=False, pdf_path=None,
                errors=self._extract_errors(output_dir / f"{stem}.log")
            )

        # Pass 3 (resolves TOC page numbers)
        r3 = self._run_lualatex(tex_path, output_dir)

        pdf_path = output_dir / f"{stem}.pdf"
        final_pdf = output_dir / "final.pdf"

        if pdf_path.exists():
            shutil.copy(pdf_path, final_pdf)

        return CompileResult(
            success=r3.returncode == 0 and pdf_path.exists(),
            pdf_path=str(final_pdf) if final_pdf.exists() else None,
            errors=self._extract_errors(output_dir / f"{stem}.log") if r3.returncode != 0 else [],
            warnings=self._extract_warnings(output_dir / f"{stem}.log"),
            log_path=str(output_dir / f"{stem}.log")
        )

    def get_errors(self, log_path: str) -> list[str]:
        return self._extract_errors(Path(log_path))

    def _run_lualatex(self, tex_path: Path, output_dir: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["lualatex", *self.LUALATEX_ARGS,
             f"--output-directory={output_dir}", str(tex_path)],
            capture_output=True, text=True, timeout=300,
            cwd=tex_path.parent
        )

    def _extract_errors(self, log_path: Path) -> list[str]:
        if not log_path.exists():
            return []
        errors = []
        for line in log_path.read_text(encoding="utf-8", errors="replace").split("\n"):
            if line.startswith("! "):
                errors.append(line[2:].strip())
        return errors

    def _extract_warnings(self, log_path: Path) -> list[str]:
        if not log_path.exists():
            return []
        warnings = []
        for line in log_path.read_text(encoding="utf-8", errors="replace").split("\n"):
            if "Warning" in line and "LaTeX" in line:
                warnings.append(line.strip())
        return warnings[:20]  # cap at 20 warnings
