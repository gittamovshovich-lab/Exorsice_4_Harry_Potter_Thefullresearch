"""
orchestrator.py — Top-level Orchestrator Agent

State machine: INIT → RESEARCH → WRITE → LATEX → QA → COMPILE → DONE

Usage:
    python agents/orchestrator.py --topic "Harry Potter AI Analysis" --pages 30
"""

import argparse
import json
import time
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional

from loguru import logger
from pydantic import BaseModel

from agents.research_agent import ResearchAgent
from agents.writer_agent import WriterAgent
from agents.latex_agent import LaTeXAgent
from agents.qa.qa_typeset import QATypeset
from agents.qa.qa_bidi import QABidi
from agents.qa.qa_structure import QAStructure
from agents.qa.qa_references import QAReferences
from skills.compile_skill import CompileSkill
from config import settings


class PipelineState(str, Enum):
    INIT     = "INIT"
    RESEARCH = "RESEARCH"
    WRITE    = "WRITE"
    LATEX    = "LATEX"
    QA       = "QA"
    COMPILE  = "COMPILE"
    DONE     = "DONE"
    FAILED   = "FAILED"


class PipelineRun(BaseModel):
    run_id: str
    state: PipelineState
    started_at: datetime
    completed_at: Optional[datetime] = None
    artifacts: dict[str, str] = {}
    errors: list[str] = []
    qa_iterations: int = 0


SECTION_TOPICS = [
    {"id": "S01", "topic": "Introduction to Harry Potter as analytical framework",
     "ai_domain": "AI systems metaphor analysis"},
    {"id": "S02", "topic": "Theoretical framework for fictional world systems analysis",
     "ai_domain": "complex adaptive systems, AI theory"},
    {"id": "S03", "topic": "Hogwarts architecture and distributed governance",
     "ai_domain": "distributed systems, microservices, orchestration"},
    {"id": "S04", "topic": "Spells and incantations as programmable interfaces",
     "ai_domain": "API design, function signatures, type systems"},
    {"id": "S05", "topic": "Sorting Hat personality-based assignment",
     "ai_domain": "supervised classification, decision trees, bias"},
    {"id": "S06", "topic": "Marauder's Map real-time location tracking",
     "ai_domain": "location intelligence, GIS, IoT sensor networks"},
    {"id": "S07", "topic": "Voldemort's dark magic strategy and persistence",
     "ai_domain": "adversarial ML, AI safety, threat modeling"},
    {"id": "S08", "topic": "Horcruxes and soul fragmentation mechanics",
     "ai_domain": "distributed redundancy, fault tolerance, replication"},
    {"id": "S09", "topic": "Wizarding law, Ministry of Magic, and magical ethics",
     "ai_domain": "AI ethics, fairness, algorithmic governance"},
    {"id": "S10", "topic": "Synthesis and future implications",
     "ai_domain": "AGI, human-AI collaboration, CS pedagogy"},
]


class OrchestratorAgent:
    MAX_RETRIES = 3
    MAX_QA_ITERATIONS = 3

    def __init__(self):
        self.run: Optional[PipelineRun] = None
        self.research_agent = ResearchAgent()
        self.writer_agent = WriterAgent()
        self.latex_agent = LaTeXAgent()
        self.qa_agents = [QATypeset(), QABidi(), QAStructure(), QAReferences()]
        self.compile_skill = CompileSkill()
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)

    def run_pipeline(self, topic: str, target_pages: int = 30) -> PipelineRun:
        run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.run = PipelineRun(
            run_id=run_id,
            state=PipelineState.INIT,
            started_at=datetime.now()
        )
        logger.info(f"Starting pipeline run {run_id}")
        self._write_log({"event": "pipeline_start", "run_id": run_id, "topic": topic})

        try:
            self._transition(PipelineState.RESEARCH)
            research_results = self._run_with_retry(
                self.research_agent.run, SECTION_TOPICS
            )
            self.run.artifacts["research"] = str(
                self.output_dir / "research_cache.json"
            )

            self._transition(PipelineState.WRITE)
            section_contents = self._run_with_retry(
                self.writer_agent.run, research_results
            )
            self.run.artifacts["sections_dir"] = str(self.output_dir / "sections")

            self._transition(PipelineState.LATEX)
            main_tex_path = self._run_with_retry(
                self.latex_agent.run, section_contents
            )
            self.run.artifacts["main_tex"] = str(main_tex_path)

            self._transition(PipelineState.QA)
            self._run_qa_loop(main_tex_path)

            self._transition(PipelineState.COMPILE)
            pdf_path = self._run_with_retry(
                self.compile_skill.compile, str(main_tex_path)
            )
            self.run.artifacts["pdf"] = str(pdf_path)

            self._transition(PipelineState.DONE)
            self.run.completed_at = datetime.now()
            self._write_manifest()
            logger.success(f"Pipeline complete. PDF: {pdf_path}")

        except Exception as exc:
            self.run.state = PipelineState.FAILED
            self.run.errors.append(str(exc))
            logger.error(f"Pipeline failed: {exc}")

        return self.run

    def _run_with_retry(self, fn, *args):
        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                return fn(*args)
            except Exception as exc:
                logger.warning(f"Attempt {attempt}/{self.MAX_RETRIES} failed: {exc}")
                if attempt == self.MAX_RETRIES:
                    raise
                time.sleep(2 ** attempt)

    def _run_qa_loop(self, tex_path: Path):
        for iteration in range(1, self.MAX_QA_ITERATIONS + 1):
            self.run.qa_iterations = iteration
            logger.info(f"QA iteration {iteration}/{self.MAX_QA_ITERATIONS}")
            all_passed = True
            for qa_agent in self.qa_agents:
                result = qa_agent.validate(str(tex_path))
                if not result.passed:
                    all_passed = False
                    logger.warning(f"{qa_agent.__class__.__name__} failed: {result.issues}")
                    tex_content = tex_path.read_text(encoding="utf-8")
                    for issue in result.issues:
                        tex_content = qa_agent.auto_fix(issue, tex_content)
                    tex_path.write_text(tex_content, encoding="utf-8")
            if all_passed:
                logger.success("All QA checks passed.")
                return
        logger.error("QA loop exhausted — human review required.")
        self.run.errors.append("QA loop exceeded max iterations")

    def _transition(self, new_state: PipelineState):
        logger.info(f"State: {self.run.state} → {new_state}")
        self.run.state = new_state
        self._write_log({"event": "state_transition", "state": new_state})

    def _write_log(self, entry: dict):
        log_path = self.output_dir / "pipeline.log"
        with open(log_path, "a") as f:
            f.write(json.dumps({"ts": datetime.now().isoformat(), **entry}) + "\n")

    def _write_manifest(self):
        import hashlib
        pdf_path = Path(self.run.artifacts.get("pdf", ""))
        sha256 = ""
        if pdf_path.exists():
            sha256 = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
        manifest = {
            "run_id": self.run.run_id,
            "completed_at": self.run.completed_at.isoformat(),
            "artifacts": self.run.artifacts,
            "pdf_sha256": sha256,
            "qa_iterations": self.run.qa_iterations,
        }
        manifest_path = self.output_dir / "manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=2))
        logger.info(f"Manifest written: {manifest_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HP AI Academic PDF Generator")
    parser.add_argument("--topic", default="Harry Potter AI Analysis")
    parser.add_argument("--pages", type=int, default=30)
    args = parser.parse_args()

    agent = OrchestratorAgent()
    result = agent.run_pipeline(topic=args.topic, target_pages=args.pages)
    print(f"\nFinal state: {result.state}")
    print(f"PDF: {result.artifacts.get('pdf', 'N/A')}")
    if result.errors:
        print(f"Errors: {result.errors}")
