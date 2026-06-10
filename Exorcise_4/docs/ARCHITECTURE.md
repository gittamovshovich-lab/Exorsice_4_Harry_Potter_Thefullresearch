# Agent Architecture Diagram
## Harry Potter AI Academic PDF Generator

```
╔══════════════════════════════════════════════════════════════════════════╗
║                     AI AGENT SYSTEM — LAYER MAP                         ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                          ║
║  ┌─────────────────────────────────────────────────────────────────┐    ║
║  │                    SOFTWARE LAYER                               │    ║
║  │  Python 3.12 · LuaLaTeX · FAISS · Anthropic SDK · Pydantic     │    ║
║  └─────────────────────────────────────────────────────────────────┘    ║
║                               ▲                                          ║
║  ┌─────────────────────────────────────────────────────────────────┐    ║
║  │                      SKILL LAYER                                │    ║
║  │                                                                 │    ║
║  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │    ║
║  │  │ ResearchSkill│  │  WriteSkill  │  │  LaTeXSkill  │         │    ║
║  │  │              │  │              │  │              │         │    ║
║  │  │ .search()    │  │.write_sect() │  │.md_to_latex()│         │    ║
║  │  │ .summarize() │  │.write_table()│  │.insert_fig() │         │    ║
║  │  │ .analogies() │  │.write_abstr()│  │.insert_tbl() │         │    ║
║  │  └──────────────┘  └──────────────┘  └──────────────┘         │    ║
║  │                                                                 │    ║
║  │  ┌──────────────┐  ┌──────────────┐                           │    ║
║  │  │ CompileSkill │  │   QASkill    │                           │    ║
║  │  │              │  │              │                           │    ║
║  │  │ .compile()   │  │.validate()   │                           │    ║
║  │  │ .get_errors()│  │.auto_fix()   │                           │    ║
║  │  └──────────────┘  └──────────────┘                           │    ║
║  └─────────────────────────────────────────────────────────────────┘    ║
║                               ▲                                          ║
║  ┌─────────────────────────────────────────────────────────────────┐    ║
║  │                      AGENT LAYER                                │    ║
║  │                                                                 │    ║
║  │     ┌────────────────────────────────────────────────────┐     │    ║
║  │     │            ORCHESTRATOR AGENT                      │     │    ║
║  │     │                                                    │     │    ║
║  │     │  State: INIT→RESEARCH→WRITE→LATEX→QA→COMPILE→DONE │     │    ║
║  │     │  - Task graph (DAG)         - Retry policy (×3)   │     │    ║
║  │     │  - Artifact versioning      - QA loop controller  │     │    ║
║  │     │  - Pipeline logging         - Manifest writer      │     │    ║
║  │     └──────────────────┬─────────────────────────────────┘     │    ║
║  │                        │  dispatches typed AgentMessages        │    ║
║  │           ┌────────────┼────────────────────────┐              │    ║
║  │           │            │            │            │              │    ║
║  │           ▼            ▼            ▼            ▼              │    ║
║  │  ┌──────────────┐ ┌──────────┐ ┌────────┐ ┌──────────────┐   │    ║
║  │  │  RESEARCH    │ │  WRITER  │ │ LATEX  │ │  QA SYSTEM   │   │    ║
║  │  │    AGENT     │ │  AGENT   │ │ AGENT  │ │  (4 agents)  │   │    ║
║  │  │              │ │          │ │        │ │              │   │    ║
║  │  │ + RAG/FAISS  │ │ +Section │ │ +md→tex│ │ ┌──────────┐ │   │    ║
║  │  │ + Wikipedia  │ │  drafts  │ │ +fig   │ │ │qa-typeset│ │   │    ║
║  │  │ + ArXiv      │ │ +tables  │ │ +table │ │ ├──────────┤ │   │    ║
║  │  │ + Semantic   │ │ +abstract│ │ +cite  │ │ │ qa-bidi  │ │   │    ║
║  │  │   Scholar    │ │ +expander│ │ +assem.│ │ ├──────────┤ │   │    ║
║  │  │              │ │          │ │        │ │ │qa-struct │ │   │    ║
║  │  │ Out: JSON    │ │ Out: .md │ │Out:.tex│ │ ├──────────┤ │   │    ║
║  │  │ ResearchObj  │ │ sections │ │  files │ │ │ qa-refs  │ │   │    ║
║  │  └──────┬───────┘ └────┬─────┘ └───┬────┘ └──────────────┘   │    ║
║  │         │              │            │                           │    ║
║  │         └──────────────▼────────────┘                           │    ║
║  │                        │                                         │    ║
║  │                        ▼                                         │    ║
║  │              ┌──────────────────┐                               │    ║
║  │              │  LuaLaTeX Engine │                               │    ║
║  │              │  (3-pass compile)│                               │    ║
║  │              └────────┬─────────┘                               │    ║
║  │                        │                                         │    ║
║  │                        ▼                                         │    ║
║  │                 output/final.pdf                                 │    ║
║  └─────────────────────────────────────────────────────────────────┘    ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

## Message Flow Between Agents

```
ORCHESTRATOR
    │
    ├──▶ ResearchAgent.run(section_topics)
    │         │
    │         ├── For each topic:
    │         │     ResearchSkill.search(topic, k=7)
    │         │     → FAISS retrieval → reranker → top-7 chunks
    │         │     ResearchSkill.find_analogies(hp_concept, ai_domain)
    │         │     → LLM call with analogy_detection_template
    │         │     → ResearchResult JSON
    │         │
    │         └── Returns: list[ResearchResult]
    │
    ├──▶ WriterAgent.run(research_results)
    │         │
    │         ├── For each ResearchResult:
    │         │     WriteSkill.write_section(title, research_json, mode)
    │         │     → LLM call with section_write_template
    │         │     → word count check → expand if < 800 words
    │         │     → SectionContent(markdown, citations, word_count)
    │         │
    │         ├── WriteSkill.write_abstract(all_sections_summary)
    │         ├── WriteSkill.write_table(headers, rows) × 3
    │         └── Returns: list[SectionContent]
    │
    ├──▶ LaTeXAgent.run(section_contents)
    │         │
    │         ├── For each SectionContent:
    │         │     LaTeXSkill.md_to_latex(markdown)
    │         │     LaTeXSkill.wrap_section(level, title, body)
    │         │     LaTeXSkill.insert_figure(path, caption, label)
    │         │     LaTeXSkill.insert_table(headers, rows, caption)
    │         │
    │         ├── Assemble main.tex
    │         ├── LaTeXSkill.validate_syntax(main_tex) → pre-check
    │         └── Returns: Path("latex/main.tex")
    │
    ├──▶ QA LOOP (max 3 iterations)
    │         │
    │         ├── QATypeset.validate(tex_path)     → check compilation
    │         ├── QABidi.validate(tex_path)         → check Hebrew RTL
    │         ├── QAStructure.validate(tex_path)    → check sections
    │         ├── QAReferences.validate(tex_path)   → check citations
    │         │
    │         ├── If any FAIL: agent.auto_fix(issue, tex_content)
    │         └── Repeat until all PASS or max iterations reached
    │
    └──▶ CompileSkill.compile("latex/main.tex")
              │
              ├── lualatex pass 1
              ├── biber (bibliography)
              ├── lualatex pass 2
              ├── lualatex pass 3
              └── Returns: CompileResult(pdf_path="output/final.pdf")
```

---

## Data Flow Diagram

```
┌──────────────┐     JSON      ┌─────────────┐    Markdown   ┌────────────┐
│   Research   │──────────────▶│   Writer    │──────────────▶│   LaTeX    │
│   Agent      │               │   Agent     │               │   Agent    │
│              │               │             │               │            │
│ ResearchChunk│               │SectionContent│              │  main.tex  │
│ AnalogyResult│               │ + citations │               │  (valid)   │
└──────────────┘               └─────────────┘               └────┬───────┘
       ▲                                                           │
       │                                                           ▼
  FAISS Index                                              ┌──────────────┐
  (500+ chunks)                                            │   QA Loop    │
       ▲                                                   │  4 agents    │
       │                                                   └──────┬───────┘
  Wikipedia API                                                    │
  ArXiv API                                                        ▼
  Semantic Scholar                                        ┌──────────────┐
                                                          │  LuaLaTeX    │
                                                          │  3-pass      │
                                                          └──────┬───────┘
                                                                 │
                                                                 ▼
                                                        output/final.pdf
                                                        output/manifest.json
                                                        output/pipeline.log
```
