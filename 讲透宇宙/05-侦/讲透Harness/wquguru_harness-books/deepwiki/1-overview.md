<!-- source: DeepWiki mcp.deepwiki.com · repo wquguru/harness-books · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/harness-book-best-practice/references/comparative-book-proposal.md](.codex/skills/harness-book-best-practice/references/comparative-book-proposal.md)
- [.github/workflows/github-pages.yml](.github/workflows/github-pages.yml)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [assets/agentway-logo.svg](assets/agentway-logo.svg)
- [book1-claude-code/book.json](book1-claude-code/book.json)
- [book1-claude-code/chapter-09-ten-principles.md](book1-claude-code/chapter-09-ten-principles.md)
- [book1-claude-code/preface.md](book1-claude-code/preface.md)
- [book2-comparing/book.json](book2-comparing/book.json)
- [book2-comparing/chapter-07-convergence-and-divergence.md](book2-comparing/chapter-07-convergence-and-divergence.md)
- [book2-comparing/preface.md](book2-comparing/preface.md)

</details>



The `harness-books` repository (`https://github.com/wquguru/harness-books`) is a comprehensive, bilingual (Chinese and English) publishing project focused on **harness engineering** for AI coding agents. It houses two complete books examining how code-writing models are integrated into terminal, repository, and team environments, accompanied by a shared Python build and export toolchain (`tools/book-kit/`) [AGENTS.md:1-13]().

This wiki page serves as the parent overview of the repository structure, core design claims, and publishing workflow. For detailed technical discussions, consult the designated child pages:
- [Repository Layout and Conventions](#1.1)
- [Reading Paths for Both Books](#1.2)

---

## 1. Purpose and Core Claims

When code-writing models are placed inside real engineering workflows, the central engineering challenge shifts from answer quality to **behavioral consequences**. Terminals, file systems, Git history, and network calls are not abstract spaces; any unconstrained action leaves real-world traces. A harness acts as a continuous control structure that bounds model behavior, acknowledging that models are inherently unstable execution components [README.md:8-36]().

### Core Claims of the Repository
- **Harness Engineering is Structural Constraint:** Constraint structures organize execution and determine whether an agent remains safe and predictable [README.md:37-39]().
- **Behavioral Consequences over Answer Quality:** Once a model can run shell commands, modify files, and access repositories, preventing accidents matters more than polishing syntax [README.md:40]().
- **Organs of the Control System:** Prompts, tools, permissions, state management, recovery paths, verification phases, and local team rules are not optional accessories; they are interdependent organs in a unified control architecture [README.md:41]().
- **Where Order is Placed:** Comparing agent systems requires identifying where control authority and order reside, rather than evaluating superficial feature checklists [README.md:42]().
- **Institutionalizing Experience:** Teams must convert individual prompt debugging and personal habits into reusable engineering institutions and guardrails [README.md:43]().

```mermaid
graph TD
    subgraph "Harness Control Structure"
        A["Model (Unstable Engine)"] --> B["Control Plane & Query Loop"]
        B --> C["Tool Orchestration & Permissions"]
        C --> D["Context Governance & Compact"]
        D --> E["Multi-Agent Delegation & Verification"]
        E --> F["Team Institutions & CLAUDE.md"]
    end
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
```
*Figure 1 - Harness Structural Control Flow*

**Sources:**
- `README.md:8-44`
- `book1-claude-code/preface.md:3-32`

---

## 2. Two Books on Harness Engineering

The repository publishes two distinct yet complementary volumes, each available in Chinese (`zh-Hans`) and English (`en`):

1. **Book 1 — Harness Engineering: A Design Guide to Claude Code (`book1-claude-code/`)**: An in-depth single-system study using Claude Code as an observation target. It examines runtime discipline, query loops (`queryLoop`), tool orchestration, permission layers, context budgeting (`compact`), error recovery, multi-agent separation, and team landing practices [README.md:47-58]().
2. **Book 2 — The Harness Design Philosophies of Claude Code and Codex (`book2-comparing/`)**: A comparative architectural study placing Claude Code and Codex side by side. It analyzes how Claude Code relies on runtime discipline (`src/query.ts`) while Codex favors an explicit, modular control plane (`core/src/lib.rs`, `instructions/src/fragment.rs`, `execpolicy/src/lib.rs`) [preface.md:11-14]().

```mermaid
top to bottom direction
subgraph "Repository Books Architecture"
    B1["Book 1: Claude Code Runtime Analysis\nbook1-claude-code/"]
    B2["Book 2: Claude Code vs Codex Philosophies\nbook2-comparing/"]
    BK["Build & Export Toolchain\ntools/book-kit/"]
    
    BK --> B1
    BK --> B2
end
```
*Figure 2 - Repository Book Architecture and Toolchaining*

**Sources:**
- `README.md:45-70`
- `book2-comparing/preface.md:7-16`

---

## 3. Repository Layout and Build Toolchain

The repository layout strictly separates manuscript sources, localized translations, assets, and build artifacts. For detailed layout rules, naming conventions, and authoring guidelines, see [Repository Layout and Conventions](#1.1).

The shared Python toolchain located in `tools/book-kit/` orchestrates metadata loading (`book_meta.py`), Honkit HTML site generation (`build_honkit.py`), print HTML formatting (`build_print_html.py`), and Pandoc/XeLaTeX PDF exports (`export_pdf.py`) [.github/workflows/github-pages.yml:53-80, AGENTS.md:1-13]().

```mermaid
graph LR
    M["book.json & Markdown Sources"] --> H["build_honkit.py"]
    H --> S["_build/honkit/"]
    S --> P["build_print_html.py"]
    P --> E["export_pdf.py (Pandoc + XeLaTeX)"]
    E --> D["exported/*.pdf"]
    
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
```
*Figure 3 - Publishing Toolchain Pipeline*

**Sources:**
- `AGENTS.md:1-41`
- `.github/workflows/github-pages.yml:38-86`

---

## 4. Summary of Child Pages

This parent page provides the structural umbrella for the repository. For comprehensive technical breakdowns, proceed to the child pages:
- **[Repository Layout and Conventions](#1.1)**: Detailed directory breakdown (`book1-claude-code/`, `book2-comparing/`, `tools/book-kit/`), file naming rules, `book.json` metadata standards, and authoring guidelines.
- **[Reading Paths for Both Books](#1.2)**: Recommended reading sequences, locale routing (`locales/en/`), and entry points (`README.md`, `SUMMARY.md`, `index.md`) for both volumes.

**Sources:**
- `AGENTS.md:1-16`
- `README.md:71-76`

---

