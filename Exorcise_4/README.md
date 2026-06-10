# Harry Potter – Technology, AI, and Magical Systems Analysis
## Automatic Academic PDF Generator — AI Agent System

**Version:** 1.0.0  
**Author:** AI Orchestrator System  
**Date:** 2026-05-30  
**Output:** `output/final.pdf` (30+ pages, LuaLaTeX compiled)

---

## Abstract

This repository contains a **fully automated, hierarchical multi-agent AI system** designed to research, write, typeset, validate, and deliver a 30+ page academic PDF on the topic of *Harry Potter — Technology, AI, and Magical Systems Analysis*. The system is built on a three-layer agent architecture (Software → Skill → Agent), implements Retrieval-Augmented Generation (RAG) for content enrichment, and uses LuaLaTeX with a custom CLS template for deterministic, reproducible document generation.

The academic document argues — through rigorous analysis — that the fictional universe of Harry Potter contains structural analogues to modern AI and software engineering paradigms: Hogwarts as a distributed AI platform, spells as callable APIs, the Sorting Hat as a classification model, the Marauder's Map as a real-time location intelligence system, and Voldemort's strategy as an adversarial threat model in the context of AI safety.

---

## Table of Contents

1. [Repository Structure](#repository-structure)
2. [System Overview](#system-overview)
3. [Agent Architecture](#agent-architecture)
4. [Skills Catalogue](#skills-catalogue)
5. [RAG Pipeline](#rag-pipeline)
6. [LaTeX Generation Flow](#latex-generation-flow)
7. [QA System](#qa-system)
8. [Reproducibility Workflow](#reproducibility-workflow)
9. [How to Run](#how-to-run)
10. [Academic Content Summary](#academic-content-summary)
11. [Bibliography Overview](#bibliography-overview)
12. [License](#license)

---

## Repository Structure

```
Exorcise_4/
├── README.md                   ← This file (academic report + system doc)
├── docs/
│   ├── PRD.md                  ← Product Requirements Document
│   ├── PLAN.md                 ← Execution Plan (phases + milestones)
│   └── TODO.md                 ← Engineering task list
├── agents/
│   ├── orchestrator.py         ← Top-level Orchestrator Agent
│   ├── research_agent.py       ← Research + RAG Agent
│   ├── writer_agent.py         ← Content Writer Agent
│   ├── latex_agent.py          ← LaTeX Generator Agent
│   └── qa/
│       ├── qa_typeset.py       ← QA: typography + compilation
│       ├── qa_bidi.py          ← QA: bidirectional text (Hebrew/English)
│       ├── qa_structure.py     ← QA: document structure validator
│       └── qa_references.py    ← QA: citation + bibliography checker
├── skills/
│   ├── research_skill.py       ← RAG search + summarization wrapper
│   ├── write_skill.py          ← Section authoring wrapper
│   ├── latex_skill.py          ← LaTeX block generation wrapper
│   ├── compile_skill.py        ← LuaLaTeX compilation wrapper
│   └── qa_skill.py             ← Validation skill wrapper
├── prompts/
│   ├── research_prompts.yaml   ← Prompt templates for Research Agent
│   ├── writer_prompts.yaml     ← Prompt templates for Writer Agent
│   ├── latex_prompts.yaml      ← Prompt templates for LaTeX Agent
│   └── qa_prompts.yaml         ← Prompt templates for QA Agents
├── latex/
│   ├── main.tex                ← Main LaTeX document
│   ├── template.cls            ← Custom document class
│   ├── bibliography.bib        ← IEEE bibliography database
│   └── figures/
│       ├── hogwarts_arch.png
│       ├── sorting_hat_model.png
│       ├── spell_api_diagram.png
│       └── marauders_map.png
└── output/
    └── final.pdf               ← Compiled output (generated)
```

---

## System Overview

The system follows a **hybrid single+multi-agent orchestration model**:

```
User Request
     │
     ▼
┌─────────────────────────────────┐
│       ORCHESTRATOR AGENT        │  ← Manages task graph, retry logic,
│  (Top-level, stateful manager)  │    version control of artifacts
└──────────┬──────────────────────┘
           │ dispatches sub-tasks
    ┌──────┴──────────────────────────────────────┐
    │              │              │               │
    ▼              ▼              ▼               ▼
Research        Writer         LaTeX           QA System
 Agent          Agent          Agent           (4 agents)
    │              │              │               │
    ▼              ▼              ▼               ▼
RAG + Web     Structured      .tex blocks     Validation
 Search        Sections        + figures       + Fixes
    │              │              │
    └──────────────┴──────────────┘
                   │
                   ▼
         LuaLaTeX Compiler
                   │
                   ▼
            output/final.pdf
```

Each layer:
- **Software Layer**: Python runtime, LaTeX toolchain, file system, APIs
- **Skill Layer**: Natural language wrappers that hide complexity (e.g., `research_skill.search("Sorting Hat classification")`)
- **Agent Layer**: Goal-directed actors that call skills, maintain state, communicate via structured messages

---

## Agent Architecture

### Orchestrator Agent

**Role**: Top-level manager. Maintains a **directed acyclic task graph**. Assigns sub-tasks, monitors completion, handles retries, merges outputs.

**State machine:**
```
INIT → RESEARCH → WRITE → LATEX_GEN → QA_LOOP → COMPILE → DONE
                                          ↑           │
                                          └───────────┘ (if QA fails)
```

**Key responsibilities:**
- Parse user intent into a task graph
- Version all intermediate artifacts
- Enforce section length targets (≥ 30 pages total)
- Run QA loop: max 3 iterations before escalation

---

### Research Agent

**Role**: Retrieves and synthesizes information about Harry Potter, AI systems, and computer science topics using RAG.

**Data sources:**
1. Local knowledge corpus (pre-indexed Harry Potter text summaries)
2. Wikipedia API (real-time)
3. ArXiv API (AI/ML papers for analogies)
4. Semantic Scholar API
5. Pre-built vector store (FAISS) with HP universe chunks

**Output**: Structured JSON research objects per section topic.

---

### Content Writer Agent

**Role**: Transforms research JSON into academically styled prose for each section.

**Writing modes:**
- `expository` — explains concepts
- `analytical` — compares HP elements to AI systems
- `argumentative` — defends thesis statements
- `descriptive` — describes systems/architectures

**Output**: Markdown sections with inline citation keys `[HP-01]`, `[AI-12]`, etc.

---

### LaTeX Generator Agent

**Role**: Converts structured Markdown + metadata into valid LuaLaTeX source code using the custom `template.cls`.

**Capabilities:**
- Section/subsection hierarchy generation
- Table generation (from structured data)
- Figure inclusion with captions
- `biblatex` citation insertion
- Unicode + Hebrew string handling via `fontspec`

---

### QA Agent System

| Agent | Checks | Fix Strategy |
|---|---|---|
| `qa-typeset` | LuaLaTeX compiles without errors | Sanitize special characters, fix commands |
| `qa-bidi` | Hebrew/English directionality correct | Wrap with `\R{}`, `\L{}`, fix `polyglossia` |
| `qa-structure` | All required sections present, TOC valid | Inject missing sections |
| `qa-references` | All `\cite{}` keys exist in `.bib` | Add missing entries or remove orphan cites |

---

## Skills Catalogue

```python
# research_skill.py
class ResearchSkill:
    def search(self, query: str, top_k: int = 5) -> list[ResearchChunk]
    def summarize(self, chunks: list[ResearchChunk]) -> str
    def find_analogies(self, hp_concept: str, ai_domain: str) -> AnalogyResult

# write_skill.py
class WriteSkill:
    def write_section(self, title: str, research: str, mode: str) -> str
    def write_table(self, headers: list, rows: list) -> str
    def write_abstract(self, full_content: str) -> str

# latex_skill.py
class LaTeXSkill:
    def md_to_latex(self, markdown: str) -> str
    def insert_figure(self, path: str, caption: str, label: str) -> str
    def insert_table(self, latex_table: str, caption: str) -> str
    def wrap_section(self, level: int, title: str, body: str) -> str

# compile_skill.py
class CompileSkill:
    def compile(self, tex_path: str) -> CompileResult  # runs lualatex twice
    def get_errors(self, log_path: str) -> list[LaTeXError]

# qa_skill.py
class QASkill:
    def validate_structure(self, tex_source: str) -> ValidationResult
    def validate_bidi(self, tex_source: str) -> ValidationResult
    def validate_references(self, tex: str, bib: str) -> ValidationResult
    def auto_fix(self, error: LaTeXError, tex: str) -> str
```

---

## RAG Pipeline

```
┌──────────────────────────────────────────────────────────────┐
│                        RAG PIPELINE                          │
│                                                              │
│  1. INGEST                                                   │
│     ├── Harry Potter book summaries (plain text)             │
│     ├── AI/ML paper abstracts (ArXiv RSS)                   │
│     └── Wikipedia articles on spells, Hogwarts, etc.        │
│                  │                                           │
│                  ▼                                           │
│  2. CHUNK + EMBED                                            │
│     ├── Chunk size: 512 tokens, overlap: 64                 │
│     ├── Embeddings: text-embedding-3-small (OpenAI) or      │
│     │   sentence-transformers/all-MiniLM-L6-v2              │
│     └── Store: FAISS local index                            │
│                  │                                           │
│                  ▼                                           │
│  3. QUERY (per section topic)                               │
│     ├── Query: "Sorting Hat decision process AI analogy"    │
│     ├── Top-K retrieval: k=7                                │
│     └── Rerank: cross-encoder/ms-marco-MiniLM-L-6-v2       │
│                  │                                           │
│                  ▼                                           │
│  4. AUGMENT + GENERATE                                       │
│     ├── Retrieved chunks → context window                   │
│     ├── Prompt template + context → LLM                     │
│     └── Output: structured section content                  │
└──────────────────────────────────────────────────────────────┘
```

---

## LaTeX Generation Flow

```
Writer Agent Output (Markdown)
         │
         ▼
   LaTeXSkill.md_to_latex()
         │
         ▼
   Section assembly in main.tex
         │
    ┌────┴────────────────────┐
    │  Figure injection        │
    │  Table injection         │
    │  Citation keys mapped    │
    │  \begin{document} wrap   │
    └────┬────────────────────┘
         │
         ▼
   QA Agent validates .tex
         │
         ▼
   lualatex main.tex (pass 1)
   lualatex main.tex (pass 2)  ← resolves TOC + refs
         │
         ▼
   output/final.pdf
```

---

## QA System

The QA loop runs **after LaTeX generation** and **before final compilation**:

```
┌──────────────┐    pass    ┌─────────────┐
│  qa-typeset  │──────────▶│             │
│  qa-bidi     │           │  COMPILE    │──▶ final.pdf
│  qa-structure│──────────▶│             │
│  qa-references│   pass   └─────────────┘
└──────┬───────┘
       │ fail
       ▼
  Auto-fix attempt
  (up to 3 iterations)
       │ still failing
       ▼
  Human escalation flag
```

---

## Reproducibility Workflow

1. **Pinned dependencies**: `requirements.txt` + `texlive` version lock
2. **Deterministic seeds**: LLM temperature=0 for all generation calls
3. **Artifact hashing**: SHA-256 of each `.tex` file logged to `output/manifest.json`
4. **Idempotent pipeline**: re-running produces identical output if inputs unchanged
5. **Version control**: all intermediate `.tex` sections committed to `output/sections/`
6. **Docker image**: `Dockerfile` pins exact `texlive-full` + Python 3.12

---

## How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Install LaTeX (Ubuntu)
apt-get install texlive-full

# 3. Set API key
export ANTHROPIC_API_KEY=your_key_here

# 4. Run the full pipeline
python agents/orchestrator.py --topic "Harry Potter AI Analysis" --pages 30

# 5. Output
ls output/final.pdf
```

---

## Academic Content Summary

The generated document contains the following sections:

| # | Section | Pages | Key Argument |
|---|---------|-------|--------------|
| 1 | Introduction | 2 | HP universe as AI metaphor space |
| 2 | Theoretical Framework | 3 | AI Systems theory + fictional worlds analysis |
| 3 | Hogwarts as Distributed AI Platform | 4 | Architecture analogy |
| 4 | Magic as Programmable API | 3 | Spell = function call |
| 5 | The Sorting Hat as ML Classifier | 4 | Decision tree / neural net |
| 6 | The Marauder's Map as Real-Time Intelligence | 3 | Location AI + GIS |
| 7 | Voldemort as Adversarial Threat Model | 4 | AI safety + red team |
| 8 | Horcruxes as Distributed Redundancy | 2 | Fault-tolerance systems |
| 9 | Ethical Dimensions | 3 | AI ethics through HP lens |
| 10 | Conclusion | 2 | Synthesis |
| — | Bibliography (IEEE) | 2 | 20+ academic references |
| — | Appendices | 2 | Diagrams, tables |

**Total: ~34 pages**

---

## Bibliography Overview

Key references include:
- Goodfellow, I. et al. — *Deep Learning* (MIT Press, 2016)
- Russell, S. & Norvig, P. — *Artificial Intelligence: A Modern Approach* (4th ed.)
- Rowling, J.K. — *Harry Potter* series (Bloomsbury, 1997–2007)
- Barocas, S. & Hardt, M. — *Fairness and Machine Learning* (2023)
- Goodman, B. & Flaxman, S. — *EU Regulations on Algorithmic Decision-Making* (2017)
- Shannon, C.E. — *A Mathematical Theory of Communication* (1948)
- Vaswani, A. et al. — *Attention Is All You Need* (NeurIPS, 2017)

---

## License

MIT License. Academic use permitted with attribution.
