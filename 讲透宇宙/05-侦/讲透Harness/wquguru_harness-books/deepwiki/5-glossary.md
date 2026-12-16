<!-- source: DeepWiki mcp.deepwiki.com · repo wquguru/harness-books · page 5 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/harness-book-best-practice/SKILL.md](.codex/skills/harness-book-best-practice/SKILL.md)
- [book1-claude-code/chapter-09-ten-principles.md](book1-claude-code/chapter-09-ten-principles.md)
- [book1-claude-code/preface.md](book1-claude-code/preface.md)
- [book2-comparing/appendix-b-checklists.md](book2-comparing/appendix-b-checklists.md)
- [book2-comparing/chapter-05-skills-hooks-and-local-governance.md](book2-comparing/chapter-05-skills-hooks-and-local-governance.md)
- [book2-comparing/chapter-07-convergence-and-divergence.md](book2-comparing/chapter-07-convergence-and-divergence.md)
- [book2-comparing/locales/en/appendix-b-checklists.md](book2-comparing/locales/en/appendix-b-checklists.md)
- [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md](book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md)
- [book2-comparing/preface.md](book2-comparing/preface.md)
- [tools/book-kit/export_book_pdf.py](tools/book-kit/export_book_pdf.py)

</details>



This page provides formal technical definitions, conceptual underpinnings, and repository-specific code/documentation pointers for key harness-engineering jargon, runtime components, and publishing toolchain elements used across `harness-books`.

Sources: [.codex/skills/harness-book-best-practice/SKILL.md:1-126](), [book1-claude-code/preface.md:1-62](), [book2-comparing/preface.md:1-39]()

---

## Core Harness Engineering Jargon

### Harness
A set of continuous control structures and enforcement mechanisms designed to constrain an AI model's behavior within a software engineering environment (`[book1-claude-code/preface.md:1-62]()`, `[book2-comparing/preface.md:1-39]()`). A harness assumes the underlying model is fundamentally unstable and provides deterministic boundaries for tool execution, context management, error recovery, and permission evaluation.

Sources: [book1-claude-code/preface.md:1-62](), [book2-comparing/preface.md:1-39]()

### Control Plane
The architectural layer that separates behavioral instructions, policies, and system guardrails from raw text generation and output styling (`[book2-comparing/appendix-b-checklists.md:5-14]()`). In both Claude Code and Codex, the control plane ensures that prompt instructions, tool schemas, and approval rules operate as binding constraints rather than mere stylistic suggestions.

Sources: [book2-comparing/appendix-b-checklists.md:5-14]()

### Query Loop
The continuous execution heartbeat of the runtime agent (`[book1-claude-code/chapter-09-ten-principles.md:1-66]()`). The query loop orchestrates user input ingestion, streaming model token consumption, tool scheduling, interrupt handling, and state carryover between turns.

Sources: [book1-claude-code/chapter-09-ten-principles.md:1-66]()

### Compact / Autocompact
The context compression pipeline triggered when session token consumption approaches budget ceilings (`[book2-comparing/appendix-b-checklists.md:87-105]`). Autocompact evaluates buffer thresholds (e.g., `AUTOCOMPACT_BUFFER_TOKENS`) and collapses conversation history while preserving semantic continuity, operating under circuit-breaker constraints like `MAX_CONSECUTIVE_AUTOCOMPACT_FAILURES`.

Sources: [book2-comparing/appendix-b-checklists.md:87-104]()

### Instruction Fragment
A structured, identifiable unit of system instruction characterized by its explicit source, type, and precedence (`[book2-comparing/appendix-b-checklists.md:5-14]()`). Unlike monolithic prompts, instruction fragments allow granular assembly and auditing of system directives.

Sources: [book2-comparing/appendix-b-checklists.md:5-14]()

### ExecPolicy
A formal rule parser and decision engine governing tool invocation boundaries, sandbox restrictions, and network access (`[book2-comparing/appendix-b-checklists.md:25-34]`). ExecPolicy evaluates whether requested tool calls (such as shell commands or file modifications) comply with security invariants before execution.

Sources: [book2-comparing/appendix-b-checklists.md:25-34]()

### Rollout and Thread.id
First-class persistence concepts used to track session continuity, state rollouts, and historical indexing across execution boundaries (`[book2-comparing/appendix-b-checklists.md:15-24]()`).

Sources: [book2-comparing/appendix-b-checklists.md:15-24]()

---

## Governance and Local Rules

### Hooks Lifecycle Events
A deterministic event engine that triggers registered handlers at specific execution milestones (`[book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:1-63]()`). The lifecycle standard defines events including `session_start`, `user_prompt_submit`, `pre_tool_use`, `post_tool_use`, and `stop`. The engine separates preview phases (`preview_handlers`) from execution phases (`run_handler`).

```mermaid
stateDiagram-V2
    direction TB
    state "<b>CodexHookEngine</b>" as CX {
        [*] --> "session_start"
        "session_start" --> "user_prompt_submit"
        "user_prompt_submit" --> "pre_tool_use"
        "pre_tool_use" --> "preview_handlers"
        "preview_handlers" --> "run_handler"
        "run_handler" --> "post_tool_use"
        "post_tool_use" --> "stop"
        "stop" --> [*]
    }
```
*Figure 5.1: Natural Language Space to Code Entity Space mapping for `hooks/src/engine/mod.rs` event sequencing and handler execution.*

Sources: [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:1-63]()

### SkillTool / Skills
Reusable institutional units packaged with versioning, source tracking, and fingerprint verification (`[book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:1-63]()`). Skills avoid raw, unversioned prompt injection by managing installed assets under directories like `CODEX_HOME/skills/.system`.

Sources: [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:1-63]()

### Field Memory
The decentralized accumulation of local project rules, directory norms, and team conventions stored within repository files such as `CLAUDE.md` and `AGENTS.md` (`[book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:1-63]()`). Field memory injects operational common sense directly into the current execution session.

Sources: [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:1-63]()

---

## Publishing Toolchain and Repository Layout

### Book-kit and Honkit
The underlying Python and Node-based toolchain located in `tools/book-kit/` responsible for loading book metadata (`book_meta.py`), staging Honkit builds (`build_honkit.py`), rendering PDFs via Pandoc and XeLaTeX (`export_book_pdf.py`), and assembling static sites for GitHub Pages (`build_pages_site.py`).

Sources: [.codex/skills/harness-book-best-practice/SKILL.md:1-29](), [tools/book-kit/export_book_pdf.py:1-53]()

### Locales
The directory structure (`locales/en`, `locales/zh-Hans`) maintaining localized manuscript sources, translation sync workflows, and language-specific configuration files (`book.json`).

Sources: [.codex/skills/harness-book-best-practice/SKILL.md:1-50]()

### Repository Directory Conventions
Standard directory boundaries enforced across the repository to separate source artifacts from generated build outputs:

| Directory Path | Purpose / Convention | Code / Tool Pointer |
|---|---|---|
| `assets/` | Hand-maintained source assets (cover SVGs, static inputs) | [.codex/skills/harness-book-best-practice/SKILL.md:44-51]() |
| `diagrams/` | PlantUML (`.puml`) sources of truth and embedded `.png` artifacts | [.codex/skills/harness-book-best-practice/SKILL.md:45-55]() |
| `exported/` | Final deliverables only (`*.pdf`, `*-print.html`) | [.codex/skills/harness-book-best-practice/SKILL.md:46-51]() |
| `_build/` | Staging area for Honkit builds and temporary compilation artifacts | [.codex/skills/harness-book-best-practice/SKILL.md:47-49]() |
| `tools/book-kit/` | Shared build, export, and PDF generation scripts | [.codex/skills/harness-book-best-practice/SKILL.md:21-30]() |

Sources: [.codex/skills/harness-book-best-practice/SKILL.md:42-51]()

```mermaid
stateDiagram-V2
    direction TB
    state "<b>BuildPipeline</b>" as BP {
        [*] --> "load_meta"
        "load_meta" --> "build_honkit"
        "build_honkit" --> "export_book_pdf"
        "export_book_pdf" --> "exported_deliverables"
        "exported_deliverables" --> [*]
    }
```
*Figure 5.2: Natural Language Space to Code Entity Space mapping for `tools/book-kit/` build, metadata loading, and PDF export workflow.*

Sources: [.codex/skills/harness-book-best-practice/SKILL.md:21-30](), [tools/book-kit/export_book_pdf.py:1-53]()