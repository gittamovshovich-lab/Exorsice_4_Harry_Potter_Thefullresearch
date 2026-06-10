# TODO.md — Engineering Task List
## Harry Potter AI Academic PDF Generator

**Status Legend:** `[ ]` = pending | `[~]` = in progress | `[x]` = done

---

## BACKEND INFRASTRUCTURE

### Environment & Setup
- [ ] **BE-01** Create `requirements.txt` with pinned versions:
  ```
  anthropic>=0.28.0
  faiss-cpu>=1.7.4
  sentence-transformers>=2.7.0
  pydantic>=2.0.0
  requests>=2.31.0
  PyYAML>=6.0
  tiktoken>=0.7.0
  python-dotenv>=1.0.0
  loguru>=0.7.0
  ```
- [ ] **BE-02** Create `Dockerfile`:
  - Base: `python:3.12-slim`
  - Install `texlive-full` via apt
  - Install Python deps
  - Set WORKDIR, ENTRYPOINT
- [ ] **BE-03** Create `.env.example` with all required env vars:
  ```
  ANTHROPIC_API_KEY=
  OPENAI_API_KEY=          # optional, for embeddings
  LOG_LEVEL=INFO
  LLM_MODEL=claude-sonnet-4-6
  LLM_TEMPERATURE=0
  RAG_TOP_K=7
  MAX_QA_ITERATIONS=3
  ```
- [ ] **BE-04** Create `config.py` — centralized config loader using Pydantic Settings
- [ ] **BE-05** Create `output/manifest.json` schema and writer function

### Data Models (Pydantic)
- [ ] **BE-06** Define `ResearchChunk(BaseModel)`:
  - `id: str`, `source: str`, `text: str`, `embedding: list[float]`, `metadata: dict`
- [ ] **BE-07** Define `AnalogyResult(BaseModel)`:
  - `hp_concept: str`, `ai_concept: str`, `description: str`, `citations: list[str]`
- [ ] **BE-08** Define `SectionContent(BaseModel)`:
  - `section_id: str`, `title: str`, `markdown: str`, `word_count: int`, `citations: list[str]`
- [ ] **BE-09** Define `CompileResult(BaseModel)`:
  - `success: bool`, `errors: list[LaTeXError]`, `warnings: list[str]`, `pdf_path: str | None`
- [ ] **BE-10** Define `AgentMessage(BaseModel)`:
  - `from_agent: str`, `to_agent: str`, `task_type: str`, `payload: dict`, `timestamp: datetime`
- [ ] **BE-11** Define `ValidationResult(BaseModel)`:
  - `agent: str`, `passed: bool`, `issues: list[str]`, `fixes_applied: list[str]`

---

## AGENT LOGIC

### Orchestrator Agent
- [ ] **AG-01** Create `agents/orchestrator.py`:
  - [ ] Task graph definition (DAG using NetworkX or simple dict)
  - [ ] State machine: `INIT → RESEARCH → WRITE → LATEX → QA → COMPILE → DONE`
  - [ ] Sub-task dispatcher (async, with timeout)
  - [ ] Retry policy: max 3 retries per task, exponential backoff
  - [ ] Artifact version manager: save intermediate outputs with timestamps
  - [ ] QA loop controller (max 3 iterations)
  - [ ] Pipeline logger (structured JSON to `output/pipeline.log`)
  - [ ] Final status reporter

### Research Agent
- [ ] **AG-02** Create `agents/research_agent.py`:
  - [ ] `run(section_topics: list[SectionTopic]) → list[ResearchResult]`
  - [ ] Wikipedia API integration (via `wikipedia` Python package)
  - [ ] ArXiv API integration (via `arxiv` Python package)
  - [ ] Semantic Scholar API integration (REST)
  - [ ] RAG query per section using `ResearchSkill`
  - [ ] Analogy detection for each HP↔AI pair
  - [ ] Output validation against `ResearchResult` schema
  - [ ] Cache results to `output/research_cache.json`

### Writer Agent
- [ ] **AG-03** Create `agents/writer_agent.py`:
  - [ ] `run(research_results: list[ResearchResult]) → list[SectionContent]`
  - [ ] Section writer loop with word count enforcement
  - [ ] `expand_section()` if word count < 800
  - [ ] Abstract generator (after all sections complete)
  - [ ] Table content generator (3 tables minimum)
  - [ ] Figure caption generator
  - [ ] Citation key mapper: text reference → `.bib` key
  - [ ] Output validation: academic tone check (simple heuristic)

### LaTeX Generator Agent
- [ ] **AG-04** Create `agents/latex_agent.py`:
  - [ ] `run(sections: list[SectionContent]) → str` (returns main.tex content)
  - [ ] Markdown → LaTeX converter
  - [ ] Section assembler (correct ordering S01–S10)
  - [ ] Figure injector: `\includegraphics` + `\caption` + `\label`
  - [ ] Table converter: Markdown table → LaTeX `tabular`
  - [ ] Citation converter: `[KEY]` → `\cite{KEY}`
  - [ ] Math block handler: `$$...$$` → `\[...\]`
  - [ ] Final `main.tex` writer
  - [ ] Syntax pre-validator before file write

### QA Agents
- [ ] **AG-05** Create `agents/qa/qa_typeset.py`:
  - [ ] Run `lualatex --draftmode` (fast syntax check, no PDF)
  - [ ] Parse `.log` for `! ` error lines
  - [ ] Auto-fix: escape `&`, `%`, `#`, `_`, `^`, `~`, `{`, `}` in text contexts
  - [ ] Auto-fix: remove or escape undefined control sequences
  - [ ] Return `ValidationResult`

- [ ] **AG-06** Create `agents/qa/qa_bidi.py`:
  - [ ] Detect Hebrew characters (Unicode range U+0590–U+05FF)
  - [ ] Verify all Hebrew blocks wrapped in `\R{...}` (polyglossia RTL)
  - [ ] Verify `\setmainlanguage{english}` + `\setotherlanguage{hebrew}` present
  - [ ] Auto-fix: wrap detected naked Hebrew text in `\R{...}`
  - [ ] Return `ValidationResult`

- [ ] **AG-07** Create `agents/qa/qa_structure.py`:
  - [ ] Check for all required sections by `\section{}` title
  - [ ] Check `\tableofcontents` present
  - [ ] Check `\printbibliography` present
  - [ ] Check `\begin{abstract}` present
  - [ ] Verify section ordering matches defined order
  - [ ] Auto-fix: inject missing structural elements
  - [ ] Return `ValidationResult`

- [ ] **AG-08** Create `agents/qa/qa_references.py`:
  - [ ] Extract all `\cite{KEY}` occurrences from `.tex`
  - [ ] Parse `bibliography.bib` for all `@...{KEY,` entries
  - [ ] Report all orphan citations (cite key not in bib)
  - [ ] Report all unused bib entries (bib key not cited)
  - [ ] Auto-fix: remove orphan cites, comment unused bib entries
  - [ ] Return `ValidationResult`

---

## SKILLS IMPLEMENTATION

- [ ] **SK-01** Create `skills/research_skill.py` — wraps FAISS + reranker
- [ ] **SK-02** Create `skills/write_skill.py` — wraps LLM + section templates
- [ ] **SK-03** Create `skills/latex_skill.py` — wraps conversion logic
- [ ] **SK-04** Create `skills/compile_skill.py` — wraps `subprocess` lualatex calls
- [ ] **SK-05** Create `skills/qa_skill.py` — wraps all QA agents as unified interface
- [ ] **SK-06** Unit test each skill independently with mock inputs

---

## PROMPT ENGINEERING

- [ ] **PE-01** Write `prompts/research_prompts.yaml`:
  - [ ] `system_prompt` for Research Agent
  - [ ] `section_query_template` (with `{topic}`, `{ai_domain}`, `{context_chunks}`)
  - [ ] `analogy_detection_template`

- [ ] **PE-02** Write `prompts/writer_prompts.yaml`:
  - [ ] `system_prompt` for Writer Agent (academic, IEEE style)
  - [ ] `section_write_template` (with `{section_title}`, `{research_json}`, `{target_words}`)
  - [ ] `expand_section_template`
  - [ ] `abstract_template`
  - [ ] `table_generate_template`

- [ ] **PE-03** Write `prompts/latex_prompts.yaml`:
  - [ ] `system_prompt` for LaTeX Agent
  - [ ] `md_to_latex_template`
  - [ ] `figure_caption_template`
  - [ ] `table_latex_template`

- [ ] **PE-04** Write `prompts/qa_prompts.yaml`:
  - [ ] `error_fix_template` (with `{error_msg}`, `{tex_context}`)
  - [ ] `bidi_fix_template`
  - [ ] `structure_fix_template`

- [ ] **PE-05** Prompt testing: run each template with sample data, verify output format

---

## LATEX GENERATION

- [ ] **LT-01** Create `latex/template.cls`:
  - [ ] `\NeedsTeXFormat{LaTeX2e}` header
  - [ ] `\LoadClass[12pt,a4paper]{article}` base
  - [ ] Font setup: `fontspec` with Linux Libertine (or similar Unicode font)
  - [ ] Geometry: 2.5cm margins via `geometry` package
  - [ ] Header/footer: `fancyhdr` with title + page number
  - [ ] Section styling: `titlesec` with custom `\section`, `\subsection` formats
  - [ ] Colors: custom blue for headings
  - [ ] `biblatex` with `backend=biber`, `style=ieee`
  - [ ] `polyglossia` with English (main) + Hebrew (other)
  - [ ] `hyperref` for clickable TOC links
  - [ ] `graphicx`, `float`, `caption` for figures
  - [ ] `booktabs`, `longtable` for tables
  - [ ] `listings` for code blocks
  - [ ] `amsmath`, `amssymb` for math

- [ ] **LT-02** Create `latex/main.tex` skeleton
- [ ] **LT-03** Create `latex/bibliography.bib` with 20+ entries
- [ ] **LT-04** Obtain/create 4 figure files in `latex/figures/`:
  - [ ] `hogwarts_arch.png` — architecture diagram
  - [ ] `sorting_hat_model.png` — decision tree diagram
  - [ ] `spell_api_diagram.png` — API flow diagram
  - [ ] `marauders_map.png` — location system diagram

---

## QA VALIDATION

- [ ] **QA-01** Test QA agents against intentionally broken `.tex` files
- [ ] **QA-02** Test `qa-bidi` with mixed Hebrew/English sample
- [ ] **QA-03** Test `qa-references` with orphan and unused citations
- [ ] **QA-04** Test QA loop: verify it terminates after 3 iterations
- [ ] **QA-05** End-to-end test: run full pipeline, verify `final.pdf` produced
- [ ] **QA-06** Count pages in `final.pdf` — assert ≥ 30 pages
- [ ] **QA-07** Verify all required sections present in PDF
- [ ] **QA-08** Verify bibliography has ≥ 20 entries
- [ ] **QA-09** Verify pipeline runtime ≤ 30 minutes (with cached RAG index)
- [ ] **QA-10** Run reproducibility test: run twice with same seed, diff PDFs (expect identical)

---

## DOCUMENTATION

- [ ] **DOC-01** Complete `README.md` with setup instructions
- [ ] **DOC-02** Add inline docstrings to all agent classes
- [ ] **DOC-03** Create `CONTRIBUTING.md` with agent extension guide
- [ ] **DOC-04** Generate `output/pipeline_report.html` after each run (Jinja2 template)
