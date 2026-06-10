# PLAN.md — Execution Plan
## Harry Potter AI Academic PDF Generator

**Version:** 1.0  
**Date:** 2026-05-30

---

## 1. High-Level Phases

```
Phase 0: Setup & Scaffolding        [~10 min]
Phase 1: Research & RAG Indexing    [~15 min]
Phase 2: Content Generation         [~20 min]
Phase 3: LaTeX Generation           [~10 min]
Phase 4: QA Loop                    [~10 min]
Phase 5: Compile & Deliver          [~5 min]
─────────────────────────────────────────────
Total estimated runtime:             ~70 min (first run, with indexing)
Subsequent runs (cached index):      ~30 min
```

---

## 2. Phase 0 — Setup & Scaffolding

**Goal**: Verify environment, initialize state, prepare empty artifact skeleton.

### Milestones
- M0.1: All Python dependencies installed and importable
- M0.2: LuaLaTeX accessible via PATH (`lualatex --version`)
- M0.3: API keys validated (test call to LLM endpoint)
- M0.4: FAISS index either loaded from disk or marked for rebuild
- M0.5: `output/` and `latex/figures/` directories created
- M0.6: Empty `main.tex` scaffold written with template import

### Tasks
```
[P0-1] pip install -r requirements.txt
[P0-2] Check lualatex, biber executables
[P0-3] Validate ANTHROPIC_API_KEY via minimal API call
[P0-4] Load or rebuild FAISS index (check index.faiss timestamp)
[P0-5] Write initial main.tex scaffold
[P0-6] Copy template.cls to latex/
[P0-7] Initialize pipeline.log with run metadata
```

---

## 3. Phase 1 — Research & RAG Indexing

**Goal**: Build a rich, structured knowledge base for each document section.

### RAG Flow

```
                        ┌─────────────────────────┐
                        │   CORPUS INGESTION       │
                        │                          │
  HP Book Summaries ───▶│  Chunk (512 tok, ov=64) │
  Wikipedia Articles ──▶│  Embed (MiniLM-L6-v2)   │
  ArXiv Abstracts ─────▶│  Store (FAISS flat L2)   │
                        └────────────┬────────────┘
                                     │
                        ┌────────────▼────────────┐
                        │   PER-SECTION QUERY      │
                        │                          │
  Section topic ───────▶│  Encode query            │
                        │  Retrieve top-7 chunks   │
                        │  Rerank (cross-encoder)  │
                        │  Return ResearchChunk[]  │
                        └────────────┬────────────┘
                                     │
                        ┌────────────▼────────────┐
                        │   ANALOGY DETECTION      │
                        │                          │
                        │  find_analogies(hp, ai)  │
                        │  Output: AnalogyResult   │
                        └─────────────────────────┘
```

### Milestones
- M1.1: FAISS index built with ≥ 500 chunks
- M1.2: All 10 section topics queried and results cached
- M1.3: Analogy mapping table written to `output/analogies.json`
- M1.4: Research JSON for all sections validated (schema check)

### Section Research Topics
```yaml
sections:
  - id: S01
    topic: "Introduction to Harry Potter as analytical framework"
    ai_domain: "AI systems metaphor analysis"
  - id: S02
    topic: "Theoretical framework: fictional world systems analysis"
    ai_domain: "AI systems theory, complex adaptive systems"
  - id: S03
    topic: "Hogwarts castle architecture and governance"
    ai_domain: "Distributed systems, microservices, orchestration"
  - id: S04
    topic: "Spells and incantations mechanics"
    ai_domain: "API design, function signatures, type systems"
  - id: S05
    topic: "Sorting Hat decision process"
    ai_domain: "Machine learning classification, decision trees"
  - id: S06
    topic: "Marauder's Map real-time tracking"
    ai_domain: "Location intelligence, GIS, real-time data systems"
  - id: S07
    topic: "Voldemort strategy and dark magic"
    ai_domain: "AI safety, adversarial ML, threat modeling"
  - id: S08
    topic: "Horcruxes and soul fragmentation"
    ai_domain: "Distributed redundancy, fault tolerance, replication"
  - id: S09
    topic: "Wizard ethics and magical law"
    ai_domain: "AI ethics, bias, fairness, governance"
  - id: S10
    topic: "Synthesis and future implications"
    ai_domain: "Future of AI, AGI, human-AI collaboration"
```

---

## 4. Phase 2 — Content Generation

**Goal**: Writer Agent produces all sections in Markdown with inline citations.

### Data Pipeline

```
ResearchAgent output (JSON)
          │
          ▼
    WriteSkill.write_section()
    ├── mode: analytical
    ├── target_words: 800–1200
    ├── citations: from research chunks
    └── language: English (academic)
          │
          ▼
    Markdown section file
    output/sections/S{id}.md
```

### Milestones
- M2.1: All 10 sections drafted (Markdown files in `output/sections/`)
- M2.2: Abstract generated from full content summary
- M2.3: All tables generated (minimum 3)
- M2.4: Figure caption texts generated for 4 figures
- M2.5: Total word count ≥ 12,000 words
- M2.6: All citation keys mapped to `.bib` entries

### Writing Iteration Strategy

For each section:
1. Write draft (temperature=0)
2. Evaluate: word count ≥ 800? Academic tone check? Citation density ≥ 1 per 300 words?
3. If not: expand with `write_skill.expand_section()`
4. Finalize and cache to `output/sections/`

---

## 5. Phase 3 — LaTeX Generation

**Goal**: LaTeX Agent converts all Markdown sections to valid LuaLaTeX source.

### Conversion Pipeline

```
output/sections/*.md
         │
         ▼
  LaTeXSkill.md_to_latex()
  ├── pandoc-style conversion
  ├── citation: \cite{} injection
  ├── figure: \includegraphics{} with \caption
  ├── table: tabular environment
  └── math: $...$ and \[ \] blocks
         │
         ▼
  Assembled in latex/main.tex
  ├── \documentclass{template}
  ├── \begin{document}
  ├── \maketitle + \tableofcontents
  ├── Section blocks (in order S01–S10)
  ├── \printbibliography
  └── \end{document}
```

### Milestones
- M3.1: All 10 sections converted to LaTeX blocks
- M3.2: `main.tex` assembled and syntactically valid
- M3.3: All `\cite{}` keys present in `bibliography.bib`
- M3.4: All `\includegraphics{}` paths resolve to existing files
- M3.5: `template.cls` loaded without errors

---

## 6. Phase 4 — QA Loop

**Goal**: Validate and auto-fix the `.tex` source before final compilation.

### QA State Machine

```
         ┌──────────────────────────┐
         │     START QA LOOP        │
         │     iteration = 0        │
         └─────────────┬────────────┘
                       │
         ┌─────────────▼────────────┐
         │  Run all 4 QA Agents     │
         │  in parallel             │
         └─────────────┬────────────┘
                       │
              All PASS?
             /         \
           YES          NO
            │            │
            │    iteration < 3?
            │      /        \
            │    YES         NO
            │     │           │
            │  auto-fix    FLAG for
            │  + re-run    human review
            │     │
            └─────┴─────▶ COMPILE
```

### Milestones
- M4.1: `qa-typeset` PASS
- M4.2: `qa-bidi` PASS
- M4.3: `qa-structure` PASS
- M4.4: `qa-references` PASS

---

## 7. Phase 5 — Compile & Deliver

**Goal**: Produce `output/final.pdf`.

### Steps
```
lualatex --output-directory=output latex/main.tex    # Pass 1
biber output/main                                     # Bibliography
lualatex --output-directory=output latex/main.tex    # Pass 2 (TOC + refs)
lualatex --output-directory=output latex/main.tex    # Pass 3 (final)
cp output/main.pdf output/final.pdf
sha256sum output/final.pdf >> output/manifest.json
```

### Milestones
- M5.1: LuaLaTeX pass 1 succeeds (0 errors)
- M5.2: Biber completes bibliography processing
- M5.3: LuaLaTeX pass 2 succeeds (0 errors)
- M5.4: `output/final.pdf` exists, size > 500KB
- M5.5: `output/manifest.json` updated with SHA-256

---

## 8. Dependency Graph

```
P0 ──▶ P1 ──▶ P2 ──▶ P3 ──▶ P4 ──▶ P5
              │              │
              └─ M2.6 ──────▶ M3.3 (bib sync)
```

---

## 9. Risk Register

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| LLM API rate limit | Medium | High | Exponential backoff + section caching |
| LuaLaTeX compile error | Medium | High | QA loop with auto-fix (3 iterations) |
| RAG retrieval quality low | Low | Medium | Fallback to LLM internal knowledge |
| Figure files missing | Low | Medium | Placeholder figures with `\fbox{}` |
| Word count target not met | Low | Low | `expand_section()` iterative call |
| FAISS index stale | Low | Low | Timestamp check, auto-rebuild |
