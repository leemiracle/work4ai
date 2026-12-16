# Page: Overview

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

# Page: Repository Layout and Conventions

# Repository Layout and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/harness-book-best-practice/SKILL.md](.codex/skills/harness-book-best-practice/SKILL.md)
- [.codex/skills/harness-book-best-practice/references/comparative-book-proposal.md](.codex/skills/harness-book-best-practice/references/comparative-book-proposal.md)
- [.codex/skills/harness-book-best-practice/references/harness-engineering-book-proposal.md](.codex/skills/harness-book-best-practice/references/harness-engineering-book-proposal.md)
- [AGENTS.md](AGENTS.md)
- [book1-claude-code/book.json](book1-claude-code/book.json)
- [book2-comparing/book.json](book2-comparing/book.json)
- [tools/book-kit/build_print_html.py](tools/book-kit/build_print_html.py)
- [tools/book-kit/export_book_pdf.py](tools/book-kit/export_book_pdf.py)

</details>



## Purpose and Scope

This page documents the repository layout, directory conventions, build/export rules, authoring standards in `AGENTS.md`, and the `harness-book-best-practice` skill for `https://github.com/wquguru/harness-books`. The repository contains two publishing projects (`book1-claude-code/` and `book2-comparing/`) alongside a shared Python tooling package (`tools/book-kit/`) responsible for Honkit staging, Pandoc/XeLaTeX PDF generation, and print HTML compilation [.codex/skills/harness-book-best-practice/SKILL.md:1-28] [, AGENTS.md:1-14].

---

## 1. Top-Level Directory Structure

The repository organizes source manuscripts, generated outputs, shared assets, and build tooling into distinct root-level directories. Mixing source inputs with build caches or final deliverables is prohibited by design [.codex/skills/harness-book-best-practice/SKILL.md:42-51] [, AGENTS.md:7-16].

```mermaid
graph TD
    Root["harness-books Root"] --> Book1["book1-claude-code/"]
    Root --> Book2["book2-comparing/"]
    Root --> Locales["locales/"]
    Root --> Tools["tools/book-kit/"]
    Root --> Assets["assets/"]
    Root --> Diagrams["diagrams/"]
    Root --> Build["_build/"]
    Root --> Exported["exported/"]

    subgraph "Source Space"
        Book1
        Book2
        Locales
        Assets
        Diagrams
    end

    subgraph "Tooling Space"
        Tools
    end

    subgraph "Generated Artifacts"
        Build
        Exported
    end

    classDef default fill:#FEFEFE,stroke:#1D1D1D,stroke-width:1px,font-family:Georgia;
```
*Figure 1: High-level repository directory partitioning separating source manuscripts, build toolkits, and generated artifacts.*

Sources: [.codex/skills/harness-book-best-practice/SKILL.md:14-28] [, AGENTS.md:3-16]

### Directory Definitions and Roles

*   `book1-claude-code/`: Root directory for Book 1 (*Harness Engineering: A Design Guide to Claude Code*), containing root-level Markdown files (`README.md`, `SUMMARY.md`, `chapter-*.md`), `book.json`, `assets/`, `diagrams/`, and `styles/` [.codex/skills/harness-book-best-practice/SKILL.md:18] [, AGENTS.md:5-13].
*   `book2-comparing/`: Root directory for Book 2 (*Claude Code vs Codex Harness Philosophies*), mirroring the structural layout of Book 1 [.codex/skills/harness-book-best-practice/SKILL.md:19] [, AGENTS.md:5-13].
*   `locales/`: Contains localized language directories (e.g., `locales/en`) for multi-language manuscript support.
*   `tools/book-kit/`: Shared Python toolchain housing metadata loaders (`book_meta.py`), PDF export handlers (`export_pdf.py`, `export_book_pdf.py`), Pandoc builders (`build_pandoc_book.py`), and print HTML generators (`build_print_html.py`) [tools/book-kit/export_book_pdf.py:10-18] [, tools/book-kit/build_print_html.py:12-19].
*   `assets/`: Source-only assets such as cover artwork (`cover-wxb.svg`) and static inputs [.codex/skills/harness-book-best-practice/SKILL.md:44] [, AGENTS.md:9].
*   `diagrams/`: Diagram source files (`.puml`) acting as the source of truth, paired with committed generated bitmap artifacts (`.png`) [.codex/skills/harness-book-best-practice/SKILL.md:45] [, AGENTS.md:10].
*   `_build/`: Disposable staging and build caching directories (including `_book/`, `_debug/`, and `_texdebug/`) which can be deleted safely [.codex/skills/harness-book-best-practice/SKILL.md:47-48] [, AGENTS.md:15].
*   `exported/`: Final deliverables only, containing production outputs such as `*.pdf` and `*-print.html` [.codex/skills/harness-book-best-practice/SKILL.md:46] [, AGENTS.md:12].

Sources: [.codex/skills/harness-book-best-practice/SKILL.md:42-51] [, AGENTS.md:3-16]

---

## 2. Build Toolchain and Code Entity Flow

The build system coordinates between Honkit, Python helper modules in `tools/book-kit/`, Pandoc, and XeLaTeX. The following diagram bridges the natural language book chapters to the execution pipeline implemented in Python scripts.

```mermaid
graph TD
    Json["book.json"] -->|load_meta| Meta["tools/book-kit/book_meta.py"]
    MD["Markdown Chapters"] -->|honkit build| HonkitOut["_book/ Directory"]
    HonkitOut -->|build_print_html.py| PrintHTML["exported/*-print.html"]
    HonkitOut -->|export_book_pdf.py| Pandoc["tools/book-kit/build_pandoc_book.py"]
    Pandoc -->|XeLaTeX Engine| FinalPDF["exported/*.pdf"]

    classDef default fill:#FEFEFE,stroke:#1D1D1D,stroke-width:1px,font-family:Georgia;
```
*Figure 2: Data flow linking `book.json` metadata and Markdown chapters through Honkit and `tools/book-kit/` scripts to `exported/` artifacts.*

Sources: [tools/book-kit/export_book_pdf.py:10-18] [, tools/book-kit/build_print_html.py:12-19] [, AGENTS.md:19-38]

### Key Python Toolchain Modules

*   `tools/book-kit/book_meta.py`: Parses book configuration schemas, escapes LaTeX strings, handles release display properties, and resolves book root paths [tools/book-kit/export_book_pdf.py:10-16].
*   `tools/book-kit/build_print_html.py`: Ingests Honkit-compiled HTML output from `_book/`, extracts markdown sections via `SECTION_RE`, parses page metadata via `PAGE_RE`, rewrites local asset URLs using `rebase_local_url()`, and generates consolidated print HTML [tools/book-kit/build_print_html.py:22-154].
*   `tools/book-kit/export_book_pdf.py` and `tools/book-kit/export_pdf.py`: Coordinates PDF export pipelines, configures language-dependent typography via `default_fonts()`, cleans build artifacts, and executes Pandoc conversions [tools/book-kit/export_book_pdf.py:24-86].

Sources: [tools/book-kit/export_book_pdf.py:1-53] [, tools/book-kit/build_print_html.py:22-154]

---

## 3. Naming Conventions and Manuscript Rules

To maintain build stability and predictable text rendering, the repository enforces strict naming and layout conventions:

*   **Chapter Files**: Use descriptive, sequence-ordered filenames such as `chapter-06-errors-and-recovery.md` [AGENTS.md:55].
*   **Navigation Alignment**: `SUMMARY.md` must accurately reflect the reading order of the corresponding markdown files [AGENTS.md:55].
*   **Diagram Pairing**: Every diagram source must remain paired as `diagrams/name.puml` and `diagrams/name.png` [AGENTS.md:55].
*   **Release Metadata Configuration**: Release metadata (such as `release_date`) is declared as structured configuration inside each book's `book.json`, avoiding manual insertion into manuscript text or cover files [.codex/skills/harness-book-best-practice/SKILL.md:31-40] [, AGENTS.md:43-52]. The `revision` field is derived dynamically from git unless overridden [AGENTS.md:47].

```json
{
  "title": "Harness Engineering：Claude Code 设计指南",
  "language": "zh-Hans",
  "release_date": "2026-04-01",
  "outputs": {
    "print_html": "exported/book1-claude-code-print.html",
    "pdf": "exported/book1-claude-code.pdf"
  }
}
```
*Snippet: Configuration sample from `book1-claude-code/book.json` demonstrating metadata isolation.*

Sources: [.codex/skills/harness-book-best-practice/SKILL.md:31-40] [, AGENTS.md:43-55] [, book1-claude-code/book.json:1-27]

---

## 4. AGENTS.md Authoring Rules

`AGENTS.md` establishes repository-wide operational rules for human contributors and coding agents [AGENTS.md:1-77]:

*   **Module Organization**: Explicitly mandates the separation of source manuscripts, `assets/`, `diagrams/`, `styles/`, `exported/`, and `tools/book-kit/` [AGENTS.md:3-16].
*   **Development Commands**: Standardizes Honkit build steps (`npx honkit build . _book`), print HTML compilation (`python3 tools/book-kit/build_print_html.py`), and production PDF exports (`python3 tools/book-kit/export_pdf.py`) [AGENTS.md:17-40].
*   **Testing Protocol**: Because the repository contains no automated test suite, verification relies entirely on build execution, output validation under `exported/`, and visual inspection of formatting, typography, and diagram boundaries [AGENTS.md:61-70].

Sources: [AGENTS.md:1-77]

---

## 5. The `harness-book-best-practice` Skill and PUML Rules

The `.codex/skills/harness-book-best-practice/SKILL.md` skill governs editing, restructuring, building, and exporting books [.codex/skills/harness-book-best-practice/SKILL.md:1-8].

### PlantUML (PUML) Standards

*   **Source of Truth**: `.puml` files in `diagrams/` are the authoritative sources. Bitmap `.png` artifacts must never be hand-edited; they are regenerated via `python3 tools/book-kit/export_pdf.py <book> --clean-generated` which invokes `plantuml -tpng` [.codex/skills/harness-book-best-practice/SKILL.md:52-54].
*   **Behavior-First Selection**: Diagrams must prioritize runtime behavior (using state machines, activity flows, and sequence diagrams) rather than static box-and-arrow component layouts [.codex/skills/harness-book-best-practice/SKILL.md:56-65].
*   **Comparison Layouts**: In Book 2, side-by-side comparative layouts are forbidden; comparison diagrams must stack vertically (`top to bottom direction`) using composite states separated by hidden edges (`CC -[hidden]-> CX`) [.codex/skills/harness-book-best-practice/SKILL.md:67-75].
*   **Title and Note Convention**: Diagram titles must follow the format `Topic - Behavior Statement` (avoiding chapter-number phrasing), and notes must highlight invariants or design levers rather than restating adjacent boxes [.codex/skills/harness-book-best-practice/SKILL.md:76-79].

Sources: [.codex/skills/harness-book-best-practice/SKILL.md:1-126] [, AGENTS.md:53-58]

---

# Page: Reading Paths for Both Books

# Reading Paths for Both Books

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book1-claude-code/SUMMARY.md](book1-claude-code/SUMMARY.md)
- [book1-claude-code/_build/honkit/default/src/SUMMARY.md](book1-claude-code/_build/honkit/default/src/SUMMARY.md)
- [book1-claude-code/_build/honkit/en/src/SUMMARY.md](book1-claude-code/_build/honkit/en/src/SUMMARY.md)
- [book1-claude-code/locales/en/SUMMARY.md](book1-claude-code/locales/en/SUMMARY.md)
- [book2-comparing/README.md](book2-comparing/README.md)
- [book2-comparing/SUMMARY.md](book2-comparing/SUMMARY.md)
- [book2-comparing/chapter-00-reading-map.md](book2-comparing/chapter-00-reading-map.md)
- [book2-comparing/chapter-08-how-to-choose-or-build.md](book2-comparing/chapter-08-how-to-choose-or-build.md)
- [book2-comparing/index.md](book2-comparing/index.md)
- [book2-comparing/locales/en/chapter-00-reading-map.md](book2-comparing/locales/en/chapter-00-reading-map.md)
- [book2-comparing/locales/en/chapter-08-how-to-choose-or-build.md](book2-comparing/locales/en/chapter-08-how-to-choose-or-build.md)

</details>



## Purpose and Scope

This page details the structural relationship between the two books published in `https://github.com/wquguru/harness-books`: **Book 1 (Harness Engineering: A Design Guide to Claude Code)** and **Book 2 (Claude Code vs Codex Harness Philosophies)**. It establishes the reading maps, team-shape decision frameworks, and the entry points (`README.md`, `index.md`, `SUMMARY.md`) across default and English locales (`locales/en/`). 

Sources: `book2-comparing/chapter-00-reading-map.md:1-15`, `book2-comparing/locales/en/chapter-00-reading-map.md:1-15`

---

## 1. Dual-Book Relationship: Single-System vs. Comparative Dissection

The two books are not redundant documents; they represent two sequential steps in a unified research program on AI coding harness engineering. Book 1 performs a single-system dissection using Claude Code as its specimen, whereas Book 2 performs comparative dissection by placing Claude Code alongside Codex to analyze where control and order are placed [book2-comparing/chapter-00-reading-map.md:3-15], [book2-comparing/locales/en/chapter-00-reading-map.md:3-15].

```mermaid
graph TD
    subgraph "Natural Language Space"
        B1[""Book 1: Single-System Dissection""]
        B2[""Book 2: Comparative Dissection""]
    end
    subgraph "Code Entity Space"
        CC[""Claude Code Runtime & Query Loop""]
        CX[""Codex Fragments, Threads & Policies""]
    end
    B1 --> CC
    B2 --> CX
    CC -->|"Runtime Incident Governance"| CX
    CX -->|"Explicit Structural Design"| CC
```
*Figure 1: Bridging Book Concepts to Implementation Spaces*

Sources: `book2-comparing/chapter-00-reading-map.md:5-15`, `book2-comparing/locales/en/chapter-00-reading-map.md:5-15`

---

## 2. Reading Maps and Team Selection Paths

When architects approach these texts to build or refactor harness systems, Book 2 provides three distinct team profiles to guide their starting direction and staged builder checklists [book2-comparing/chapter-08-how-to-choose-or-build.md:8-78], [book2-comparing/locales/en/chapter-08-how-to-choose-or-build.md:8-78].

```mermaid
graph TD
    subgraph "Team Profile Space"
        TP1[""Type 1: Prototype Exists / Long Sessions Fail""]
        TP2[""Type 2: Scattered Rules / Fuzzy Permissions""]
        TP3[""Type 3: Starting from Scratch""]
    end
    subgraph "Code Architecture Space"
        LCP[""Query Loop & Compact: {messages, toolUseContext, compactTracking}""]
        EPL[""Instruction Fragments & Exec Policy: {marker, source, precedence}""]
        PRI[""Primary Contradiction Declaration & Minimal Permission Model""]
    end
    TP1 --> LCP
    TP2 --> EPL
    TP3 --> PRI
```
*Figure 2: Team Shape Diagnostics Mapped to Architectural Code Subsystems*

### Staged Builder Checklists Summary

| Team Shape | Primary Reference | Core Execution Target | Gate Condition |
| :--- | :--- | :--- | :--- |
| **Type 1: Prototype Exists** | Book 1 / Claude Code | Name loop states, wire abort paths, freeze context governance thresholds [book2-comparing/chapter-08-how-to-choose-or-build.md:55-61] | 24-hour continuous session without token breaker or tool leaks [book2-comparing/chapter-08-how-to-choose-or-build.md:61] |
| **Type 2: Rules Scattered** | Book 2 / Codex | Instruction fragmentation (`marker`, `source`, `precedence`), `additional_properties=false` schemas [book2-comparing/chapter-08-how-to-choose-or-build.md:63-68] | Rule changes land via PR diff alone without runtime code edits [book2-comparing/chapter-08-how-to-choose-or-build.md:69] |
| **Type 3: From Scratch** | Combined Synthesis | Declare primary contradiction, define minimum permission model (`deny`/`ask`) [book2-comparing/chapter-08-how-to-choose-or-build.md:71-76] | New member advances checklist without verbal tutoring [book2-comparing/chapter-08-how-to-choose-or-build.md:77] |

Sources: `book2-comparing/chapter-08-how-to-choose-or-build.md:5-78`, `book2-comparing/locales/en/chapter-08-how-to-choose-or-build.md:5-78`

---

## 3. Entry Points, Navigation Files, and Locale Layouts

Each book maintains dedicated entry points (`README.md`, `index.md`, and `SUMMARY.md`) across default (`zh-Hans`) and English (`locales/en/`) directories to support Honkit builds and static site assembly [book1-claude-code/SUMMARY.md:1-17], [book2-comparing/SUMMARY.md:1-16].

### Entry Point Files Reference Table

| Book Directory | File Path | Locale / Role | Target Content / Sequence |
| :--- | :--- | :--- | :--- |
| **Book 1** | `book1-claude-code/SUMMARY.md` | Default (`zh-Hans`) / Honkit TOC | Chapters 1–9, Appendices A–C [book1-claude-code/SUMMARY.md:3-17] |
| **Book 1** | `book1-claude-code/_build/honkit/en/src/SUMMARY.md` | English / Staged Build TOC | Translated chapter list for English export [book1-claude-code/_build/honkit/en/src/SUMMARY.md:3-17] |
| **Book 2** | `book2-comparing/README.md` | Default (`zh-Hans`) / Landing & Root | Premise overview, 12-item reading sequence [book2-comparing/README.md:1-34] |
| **Book 2** | `book2-comparing/index.md` | Default (`zh-Hans`) / Honkit Index | Guide on reading axes 1 through 6 before synthesis [book2-comparing/index.md:1-24] |
| **Book 2** | `book2-comparing/SUMMARY.md` | Default (`zh-Hans`) / Honkit TOC | Reading map, preface, 8 chapters, appendices [book2-comparing/SUMMARY.md:3-16] |

Sources: `book1-claude-code/SUMMARY.md:1-17`, `book1-claude-code/_build/honkit/en/src/SUMMARY.md:1-17`, `book2-comparing/README.md:1-34`, `book2-comparing/index.md:1-24`, `book2-comparing/SUMMARY.md:1-16`

---

# Page: Book 1 — Harness Engineering: A Design Guide to Claude Code

# Book 1 — Harness Engineering: A Design Guide to Claude Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book1-claude-code/SUMMARY.md](book1-claude-code/SUMMARY.md)
- [book1-claude-code/_build/honkit/default/src/SUMMARY.md](book1-claude-code/_build/honkit/default/src/SUMMARY.md)
- [book1-claude-code/_build/honkit/en/src/SUMMARY.md](book1-claude-code/_build/honkit/en/src/SUMMARY.md)
- [book1-claude-code/chapter-09-ten-principles.md](book1-claude-code/chapter-09-ten-principles.md)
- [book1-claude-code/locales/en/SUMMARY.md](book1-claude-code/locales/en/SUMMARY.md)
- [book1-claude-code/preface.md](book1-claude-code/preface.md)
- [book2-comparing/chapter-07-convergence-and-divergence.md](book2-comparing/chapter-07-convergence-and-divergence.md)
- [book2-comparing/preface.md](book2-comparing/preface.md)

</details>



## Purpose and Scope

Book 1 establishes the core thesis that models operating in real-world engineering environments cannot be treated as autonomous, fully reliable colleagues [book1-claude-code/preface.md:1-11](). Because terminals, filesystems, and Git histories leave irreversible execution traces, a system must provide structural constraints—a *harness*—around the model [book1-claude-code/preface.md:3-9](). 

This page serves as a high-level overview of Book 1's chapter arc, breaking down how Claude Code transitions from raw LLM outputs to a disciplined, multi-layered engineering system. For granular implementation details, consult the respective child pages linked below.

---

## 2.1 Control Plane and the Query Loop

Chapters 1 through 3 examine the foundational architecture of the agent: why harness engineering is necessary, how system prompts operate as strict behavioral protocols rather than casual personas, and how the `queryLoop` execution heartbeat governs turn flow and state carryover [book1-claude-code/SUMMARY.md:5-7](). Rather than assuming a single-shot completion model, Claude Code relies on continuous state evaluation across iterations [book1-claude-code/preface.md:17-20]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserPrompt"] --> B["SystemPromptControlPlane"]
    end
    subgraph "CodeEntitySpace"
        B --> C["queryLoop"]
        C --> D["turnFlowEngine"]
        D --> E["stateCarryoverStore"]
    end
    C -->| "IterationHeartbeat" | D
    Sources: [book1-claude-code/SUMMARY.md:5-7](), [book1-claude-code/preface.md:17-20]()
```

For details, see [Control Plane and the Query Loop](#2.1).

Sources: [book1-claude-code/SUMMARY.md:5-7](), [book1-claude-code/preface.md:17-20]()

---

## 2.2 Tools, Permissions and Interrupts

Chapter 4 addresses the mechanics of tool orchestration and safety boundaries [book1-claude-code/SUMMARY.md:8-8](). Because executing shell commands and modifying files directly impacts the local environment, tool calls must pass through granular permission decision layers (`allow`, `deny`, `ask`), streaming execution monitors, and robust interrupt handlers [book2-comparing/preface.md:25-27]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ModelToolRequest"] --> B["PermissionPolicyGate"]
    end
    subgraph "CodeEntitySpace"
        B --> C["runToolsDispatcher"]
        C --> D["streamingExecutionEngine"]
        C --> E["interruptHandler"]
    end
    Sources: [book1-claude-code/SUMMARY.md:8-8](), [book2-comparing/preface.md:25-27]()
```

For details, see [Tools, Permissions and Interrupts](#2.2).

Sources: [book1-claude-code/SUMMARY.md:8-8](), [book2-comparing/preface.md:25-27]()

---

## 2.3 Context, Memory, Compaction and Recovery

Chapters 5 and 6 focus on context governance and error resiliency [book1-claude-code/SUMMARY.md:9-10](). Context is treated as a finite budgeting regime combining session memory, `CLAUDE.md` static instructions, and the `compact`/`autocompact` pipeline [book1-claude-code/SUMMARY.md:9-10](). When errors occur—such as token overflow or context limits—the recovery pipeline ensures the session can resume working rather than failing outright [book1-claude-code/chapter-09-ten-principles.md:29-35]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TokenBudgetExhaustion"] --> B["ContextGovernanceRule"]
    end
    subgraph "CodeEntitySpace"
        B --> C["compactConversationPipeline"]
        C --> D["autocompactTrigger"]
        C --> E["errorRecoveryBranch"]
    end
    Sources: [book1-claude-code/SUMMARY.md:9-10](), [book1-claude-code/chapter-09-ten-principles.md:29-35]()
```

For details, see [Context, Memory, Compaction and Recovery](#2.3).

Sources: [book1-claude-code/SUMMARY.md:9-10](), [book1-claude-code/chapter-09-ten-principles.md:29-35]()

---

## 2.4 Multi-Agent Delegation and Verification

Chapter 7 investigates multi-agent collaboration patterns, emphasizing that scaling agent power requires role separation rather than mere task duplication [book1-claude-code/SUMMARY.md:11-11](). By enforcing a strict boundary where implementers and verifiers are separated, the harness prevents models from self-endorsing their own code changes [book1-claude-code/preface.md:22-24]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TaskDecompositionGoal"] --> B["CoordinatorDirective"]
    end
    subgraph "CodeEntitySpace"
        B --> C["spawnSubagentLifecycle"]
        C --> D["workerImplementerNode"]
        C --> E["independentVerifierNode"]
    end
    Sources: [book1-claude-code/SUMMARY.md:11-11](), [book1-claude-code/preface.md:22-24]()
```

For details, see [Multi-Agent Delegation and Verification](#2.4).

Sources: [book1-claude-code/SUMMARY.md:11-11](), [book1-claude-code/preface.md:22-24]()

---

## 2.5 Team Landing Practices and Ten Principles

Chapters 8 and 9 translate individual agent interactions into sustainable team engineering workflows [book1-claude-code/SUMMARY.md:12-13](). Key mechanisms include layered `CLAUDE.md` documentation, executable verify commands, `SkillTool` integrations, risk-tiered approval policies, and lifecycle hooks [book1-claude-code/chapter-09-ten-principles.md:45-56](). The book concludes with the ten foundational principles of harness engineering [book1-claude-code/chapter-09-ten-principles.md:9-56]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TeamWorkflowPolicy"] --> B["LayeredClaudeMdSpec"]
    end
    subgraph "CodeEntitySpace"
        B --> C["SkillToolRegistry"]
        C --> D["hookLifecycleDispatcher"]
        C --> E["verifyCommandRunner"]
    end
    Sources: [book1-claude-code/SUMMARY.md:12-13](), [book1-claude-code/chapter-09-ten-principles.md:45-56]()
```

For details, see [Team Landing Practices and Ten Principles](#2.5).

Sources: [book1-claude-code/SUMMARY.md:12-13](), [book1-claude-code/chapter-09-ten-principles.md:45-56]()

---

## 2.6 Book 1 Appendices: Checklists, Diagram Notes, Source Map

Appendices A through C provide concrete references: Appendix A contains actionable checklists for enforcing constraints [book1-claude-code/SUMMARY.md:14-14](), Appendix B details the underlying runtime diagram notes [book1-claude-code/SUMMARY.md:15-15](), and Appendix C provides the source map linking chapters to the underlying source modules [book1-claude-code/SUMMARY.md:16-16]().

For details, see [Book 1 Appendices: Checklists, Diagram Notes, Source Map](#2.6).

Sources: [book1-claude-code/SUMMARY.md:14-16]()

---

# Page: Control Plane and the Query Loop

# Control Plane and the Query Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book1-claude-code/chapter-01-why-harness-engineering.md](book1-claude-code/chapter-01-why-harness-engineering.md)
- [book1-claude-code/chapter-02-prompt-is-control-plane.md](book1-claude-code/chapter-02-prompt-is-control-plane.md)
- [book1-claude-code/chapter-03-query-loop-heartbeat.md](book1-claude-code/chapter-03-query-loop-heartbeat.md)
- [book1-claude-code/chapter-04-tools-permissions-interrupts.md](book1-claude-code/chapter-04-tools-permissions-interrupts.md)
- [book1-claude-code/chapter-07-multi-agent-and-verification.md](book1-claude-code/chapter-07-multi-agent-and-verification.md)
- [book1-claude-code/diagrams/diag-ch03-01-query-loop-core.puml](book1-claude-code/diagrams/diag-ch03-01-query-loop-core.puml)
- [book1-claude-code/diagrams/diag-ch03-02-queryengine-turn-flow.puml](book1-claude-code/diagrams/diag-ch03-02-queryengine-turn-flow.puml)

</details>



## Purpose and Scope

This page covers Chapters 1 through 3 of *Book 1 — Harness Engineering: A Design Guide to Claude Code*. It establishes the core thesis of harness engineering: that deploying large language models into software engineering workflows requires wrapping a probabilistic core in a deterministic control plane and an active, stateful execution loop (`queryLoop()`). We examine how system prompts transition from static personas into layered operational constitutions, and how the query loop manages state carryover, input governance, and failure recovery across turns.

Sources: `book1-claude-code/chapter-01-why-harness-engineering.md:1-114` [book1-claude-code/chapter-01-why-harness-engineering.md:1-113](), `book1-claude-code/chapter-02-prompt-is-control-plane.md:1-140` [book1-claude-code/chapter-02-prompt-is-control-plane.md:1-139](), `book1-claude-code/chapter-03-query-loop-heartbeat.md:1-177` [book1-claude-code/chapter-03-query-loop-heartbeat.md:1-176]()

---

## 1. Why Harness Engineering

When a probabilistic model gains the ability to execute shell commands, edit files, and access networks, its failure modes shift from conversational inaccuracies to systemic file corruption and unintended infrastructure modifications. Harness engineering defines the architectural discipline of containing this probabilistic core within a governed control plane.

Claude Code rejects the "naked model API" pattern. Instead, it embeds the model within a structured runtime that enforces boundaries through four core mechanisms:
1. **Layered System Prompts** (`src/constants/prompts.ts:175`) [book1-claude-code/chapter-01-why-harness-engineering.md:15-15]()
2. **Stateful Multi-Turn Loops** (`src/query.ts:241`) [book1-claude-code/chapter-01-why-harness-engineering.md:39-39]()
3. **Managed Tool Orchestration** (`src/services/tools/toolOrchestration.ts:19`) [book1-claude-code/chapter-01-why-harness-engineering.md:62-62]()
4. **Structured Error Recovery** (`src/query.ts:453`) [book1-claude-code/chapter-01-why-harness-engineering.md:82-82]()

Without these structures, a model attempting complex coding tasks quickly degrades into unmanaged drift. Harness engineering treats failures, token limits, and context bloat not as unexpected exceptions, but as structural invariants that must be managed by the runtime.

Sources: `book1-claude-code/chapter-01-why-harness-engineering.md:1-114` [book1-claude-code/chapter-01-why-harness-engineering.md:1-113]()

---

## 2. Prompt as Control Plane

System prompts are frequently misunderstood as static "personas" or "character sheets." In Claude Code, the prompt functions as an executable control plane—a set of layered operational rules that govern tool usage boundaries, permission requirements, and output constraints.

### 2.1 Layered Assembly and Priority Chains

Rather than maintaining a monolithic prompt string, Claude Code assembles its system prompt dynamically from multiple distinct sections via `getSystemPrompt()` (`src/constants/prompts.ts:444`) [book1-claude-code/chapter-02-prompt-is-control-plane.md:11-11]() and `buildEffectiveSystemPrompt()` (`src/utils/systemPrompt.ts:28`) [book1-claude-code/chapter-02-prompt-is-control-plane.md:35-35](). The priority chain is strictly enforced:

1. Override system prompt
2. Coordinator system prompt
3. Agent system prompt
4. Custom system prompt
5. Default system prompt

Append sections (`appendSystemPrompt`) are always attached at the tail, ensuring that user-supplied overrides modify behavior without destroying foundational safety guarantees.

### 2.2 Caching and Computational Cost

Because system prompts act as runtime instructions across every turn, they directly impact caching efficiency, token cost, and execution latency. Claude Code segregates cache-safe static sections from volatile dynamic sections in `src/constants/systemPromptSections.ts:16` [book1-claude-code/chapter-02-prompt-is-control-plane.md:86-86](), preventing frequent context changes from invalidating the prompt cache.

Sources: `book1-claude-code/chapter-02-prompt-is-control-plane.md:1-140` [book1-claude-code/chapter-02-prompt-is-control-plane.md:1-139]()

---

## 3. The Query Loop Heartbeat and Turn Flow

The true engine of an agentic system is not the model inference call itself, but the continuous execution loop that surrounds it. In Claude Code, `query()` (`src/query.ts:219`) serves as a wrapper, while `queryLoop()` (`src/query.ts:241`) manages the persistent state across multiple execution iterations [book1-claude-code/chapter-03-query-loop-heartbeat.md:7-7]().

### 3.1 Loop State Management

At the start of every iteration, `queryLoop()` maintains a mutable `State` object (`src/query.ts:268`) [book1-claude-code/chapter-03-query-loop-heartbeat.md:29-29]() comprising:
- `messages`
- `toolUseContext`
- `autoCompactTracking`
- `maxOutputTokensRecoveryCount`
- `hasAttemptedReactiveCompact`
- `pendingToolUseSummary`
- `stopHookActive`
- `turnCount`
- `transition`

### 3.2 Input Governance Pipeline

Before any request reaches the model API, the runtime executes a rigorous input governance sequence in `queryLoop()` (`src/query.ts:297-453`) [book1-claude-code/chapter-03-query-loop-heartbeat.md:63-69]():
1. Memory prefetch (`src/query.ts:297`) [book1-claude-code/chapter-03-query-loop-heartbeat.md:63-63]()
2. Skill discovery (`src/query.ts:323`) [book1-claude-code/chapter-03-query-loop-heartbeat.md:64-64]()
3. Compact boundary snipping (`src/query.ts:365`) [book1-claude-code/chapter-03-query-loop-heartbeat.md:64-64]()
4. Tool result budgeting (`src/query.ts:369`) [book1-claude-code/chapter-03-query-loop-heartbeat.md:65-65]()
5. History snipping (`src/query.ts:396`) [book1-claude-code/chapter-03-query-loop-heartbeat.md:66-66]()
6. Microcompact & context collapse (`src/query.ts:412`, `src/query.ts:428`) [book1-claude-code/chapter-03-query-loop-heartbeat.md:67-68]()
7. Autocompact execution (`src/query.ts:453`) [book1-claude-code/chapter-03-query-loop-heartbeat.md:69-69]()

This ensures that context management is handled deterministically by the runtime rather than delegated to model probability distributions.

Title: Query Loop Core Iteration Flow
```mermaid
graph TD
    LoopState["LoopState\nmessages\ntoolUseContext\ncompactCounters"] --> Pre
    subgraph Iteration["Iteration"]
        Pre["Pre-call governance\nbudget / hooks /\nsnip / microcompact"] --> Stream["Model stream\ntext / tool_use / usage"]
        Stream -->|tool_use emitted| Tools["Tool work\nplan + execute +\nmerge tool_result"]
        Stream -->|text only| Apply["Apply effects"]
        Tools --> Apply
        Apply --> Next["Decide next"]
    end
    Iter --> Recover{"Recoverable\nissue?"}
    Recover -->|apply compact / retry| Iter
    Recover -->|stable| Active{"Turn active?"}
    Active -->|yes| Iter
    Active -->|no| Final["Finalize turn"]
```
Sources: `book1-claude-code/chapter-03-query-loop-heartbeat.md:1-177` [book1-claude-code/chapter-03-query-loop-heartbeat.md:1-176](), `book1-claude-code/diagrams/diag-ch03-01-query-loop-core.puml:1-66` [book1-claude-code/diagrams/diag-ch03-01-query-loop-core.puml:1-66]()

---

## 4. Session Lifecycle with QueryEngine

While `queryLoop()` manages the inner mechanics of a single execution stream, `QueryEngine` (`src/QueryEngine.ts:176`) owns the broader conversation lifecycle and session state across multiple user interactions [book1-claude-code/chapter-03-query-loop-heartbeat.md:154-156]().

Each invocation of `submitMessage()` (`src/QueryEngine.ts:180`) initializes or resumes a conversation session, preparing contextual inputs (`messages`, `systemPrompt`, `userContext`, `toolUseContext`) and passing them to `query()` (`src/QueryEngine.ts:675`) [book1-claude-code/chapter-03-query-loop-heartbeat.md:162-164]().

Title: QueryEngine Turn Flow
```mermaid
graph TD
    Accept["Accept\nsubmitMessage(...)"] --> Normalize["Normalize\ntext + attachments"]
    Normalize --> Assemble["Assemble turn context\nsystem / user / tool"]
    Assemble --> Inner["Inner query loop\ninvoke query(...)"]
    Inner --> Consume["Consume stream\nevents -> SDK"]
    Consume --> Persist["Persist\ntranscript + replay markers"]
    Persist --> Update["Update session\nmutableMessages etc."]
```
Sources: `book1-claude-code/chapter-03-query-loop-heartbeat.md:1-177` [book1-claude-code/chapter-03-query-loop-heartbeat.md:1-176](), `book1-claude-code/diagrams/diag-ch03-02-queryengine-turn-flow.puml:1-61` [book1-claude-code/diagrams/diag-ch03-02-queryengine-turn-flow.puml:1-61]()

---

# Page: Tools, Permissions and Interrupts

# Tools, Permissions and Interrupts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book1-claude-code/chapter-01-why-harness-engineering.md](book1-claude-code/chapter-01-why-harness-engineering.md)
- [book1-claude-code/chapter-04-tools-permissions-interrupts.md](book1-claude-code/chapter-04-tools-permissions-interrupts.md)
- [book1-claude-code/chapter-07-multi-agent-and-verification.md](book1-claude-code/chapter-07-multi-agent-and-verification.md)
- [book1-claude-code/diagrams/diag-b03-02-streaming-tool-executor.puml](book1-claude-code/diagrams/diag-b03-02-streaming-tool-executor.puml)
- [book1-claude-code/diagrams/diag-ch04-01-permission-decision-layers.puml](book1-claude-code/diagrams/diag-ch04-01-permission-decision-layers.puml)

</details>



## Purpose and Scope
This page details Chapter 4 of Book 1, focusing on how Claude Code manages the transition from text generation to external action [book1-claude-code/chapter-04-tools-permissions-interrupts.md:3-8](). It covers tool orchestration and concurrency partitioning (`src/services/tools/toolOrchestration.ts`), tool execution wrappers (`src/services/tools/toolExecution.ts`), permission decision layers (`src/hooks/useCanUseTool.tsx`), stream-based tool execution with interrupt handling (`src/services/tools/StreamingToolExecutor.ts`), and high-risk capability governance via `BashTool` (`src/tools/BashTool/bashPermissions.ts`) [book1-claude-code/chapter-04-tools-permissions-interrupts.md:11-125]().

---

## 1. Tool Orchestration and Concurrency Safety

Once a model is granted access to tools, execution can no longer be treated as a simple side-effect-free text generation stream. Claude Code implements a deterministic batching strategy via `runTools()` in `src/services/tools/toolOrchestration.ts:19` to separate parallelizable calls from sequential ones [book1-claude-code/chapter-04-tools-permissions-interrupts.md:9-15]().

The function `partitionToolCalls()` in `src/services/tools/toolOrchestration.ts:91` inspects the `inputSchema` of each tool invocation and invokes `isConcurrencySafe()` to evaluate execution safety [book1-claude-code/chapter-04-tools-permissions-interrupts.md:11-13](). To preserve causal order without sacrificing throughput, `contextModifier` outcomes are cached between lines `:31` and `:63` of `toolOrchestration.ts`, ensuring that even when tools run concurrently, their effects are replayed into the context window in the precise order of the original assistant `block` sequence [book1-claude-code/chapter-04-tools-permissions-interrupts.md:13-17]().

Sources: [book1-claude-code/chapter-04-tools-permissions-interrupts.md:9-20](), [book1-claude-code/chapter-01-why-harness-engineering.md:58-66]()

---

## 2. Permission Decision Layers (`allow`, `deny`, `ask`)

Claude Code separates "ability" from "authorization" by passing all tool requests through a strict permission decision chain [book1-claude-code/chapter-04-tools-permissions-interrupts.md:36-50](). 

The core authorization logic resides in `useCanUseTool()` (`src/hooks/useCanUseTool.tsx:27`), which executes `hasPermissionsToUseTool(...)` to evaluate the request [book1-claude-code/chapter-04-tools-permissions-interrupts.md:36-41](). The return value is strictly typed via `src/utils/permissions/PermissionResult.ts:23` into three distinct states [book1-claude-code/chapter-04-tools-permissions-interrupts.md:40-41, 69-71]:
- `allow`: Proceed to execution.
- `deny`: Short-circuit and reject the call with a reason.
- `ask`: Escalate to the coordinator, swarm worker, classifier, or interactive prompt.

### Diagram: Permission Decision Layers to Code Entities

```mermaid
graph TD
    A["ToolRequest (model output)"] --> B["hasPermissionsToUseTool() (src/hooks/useCanUseTool.tsx:37)"]
    B --> C{{"Decision Result (PermissionResult.ts)"}}
    C -->|deny| D["Reject Execution (src/hooks/useCanUseTool.tsx:64)"]
    C -->|allow| E["Execute via runToolUse() (src/services/tools/toolExecution.ts:30)"]
    C -->|ask| F["Interactive Prompt / Classifier / Coordinator"]
    F -->|User Approves| E
    F -->|User Denies| D

    subclassDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: [book1-claude-code/chapter-04-tools-permissions-interrupts.md:36-50](), [book1-claude-code/diagrams/diag-ch04-01-permission-decision-layers.puml:1-73]()*

Sources: [book1-claude-code/chapter-04-tools-permissions-interrupts.md:36-75]()

---

## 3. Streaming Tool Execution and Interrupt Semantics

When tools execute in streaming or parallel batches, interrupt handling requires more than a simple boolean flag. `StreamingToolExecutor` (`src/services/tools/StreamingToolExecutor.ts:34`) manages queued, executing, completed, and yielded states across complex interruptions [book1-claude-code/chapter-04-tools-permissions-interrupts.md:77-82]().

### Diagram: StreamingToolExecutor State Machine

```mermaid
stateDiagram-v2
    [*] --> Queued
    Queued --> Gated : "canExecuteTool() + permission check"
    Gated --> Executing : "approved (runToolUse)"
    Gated --> SynthError : "denied / blocked"
    Executing --> Progress : "partial output stream"
    Progress --> Executing : "resume execution"
    Executing --> Completed : "natural finish"
    Executing --> SynthError : "user interrupted / abort signal"
    Completed --> Yielded : "release in assistant block order"
    SynthError --> Yielded : "injected as synthetic tool_result"
    Yielded --> [*]
```
*Sources: [book1-claude-code/chapter-04-tools-permissions-interrupts.md:81-98](), [book1-claude-code/diagrams/diag-b03-02-streaming-tool-executor.puml:28-64]()*

### Failure & Interrupt Matrix

| Event Trigger | Preceding State | Action Taken | Resolution / Outcome |
|---|---|---|---|
| Sibling Tool Error | Sibling executing | Isolate failure | Other tools continue; `contextModifier` replayed by block order [book1-claude-code/chapter-04-tools-permissions-interrupts.md:105]() |
| User Interrupt (`interruptBehavior=cancel`) | In-flight execution | Cancel via `AbortController` | Discard current execution, emit `user interrupted` synthetic result [book1-claude-code/chapter-04-tools-permissions-interrupts.md:106]() |
| User Interrupt (`interruptBehavior=block`) | In-flight execution | Block new input | Continue tool to natural completion before handling prompt [book1-claude-code/chapter-04-tools-permissions-interrupts.md:107]() |
| Streaming Fallback | Queued or Executing | Discard batch | Yield fallback synthetic results in order [book1-claude-code/chapter-04-tools-permissions-interrupts.md:108]() |
| Pending `tool_use` on Abort | Any active run | Abort signal received | Populate synthetic `tool_result` to maintain ledger integrity [book1-claude-code/chapter-04-tools-permissions-interrupts.md:109]() |

Sources: [book1-claude-code/chapter-04-tools-permissions-interrupts.md:77-111]()

---

## 4. High-Risk Capabilities: The Bash Tool Case Study

Because Honkit/Bash interfaces possess universal system access, Claude Code applies specialized guardrails rather than treating shell commands as ordinary tool functions [book1-claude-code/chapter-04-tools-permissions-interrupts.md:116-126]().

- **Prompt Restrictions**: `src/tools/BashTool/prompt.ts:42` establishes strict operational rules around git configs, PR hooks, forced pushes, and interactive flags [book1-claude-code/chapter-04-tools-permissions-interrupts.md:119-122].
- **Permission & Classifier Rules**: `src/tools/BashTool/bashPermissions.ts:1` implements shell-specific command parsing, prefix matching, environment sanitization, and subcommand count upper-bounds to prevent composite command exploits [book1-claude-code/chapter-04-tools-permissions-interrupts.md:122-126].

Sources: [book1-claude-code/chapter-04-tools-permissions-interrupts.md:116-127]()

---

# Page: Context, Memory, Compaction and Recovery

# Context, Memory, Compaction and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book1-claude-code/chapter-05-context-memory-compact.md](book1-claude-code/chapter-05-context-memory-compact.md)
- [book1-claude-code/chapter-06-errors-and-recovery.md](book1-claude-code/chapter-06-errors-and-recovery.md)
- [book1-claude-code/diagrams/diag-b04-02-compact-rebuild-pipeline.puml](book1-claude-code/diagrams/diag-b04-02-compact-rebuild-pipeline.puml)
- [book1-claude-code/locales/en/appendix-a-checklists.md](book1-claude-code/locales/en/appendix-a-checklists.md)
- [book1-claude-code/locales/en/chapter-05-context-memory-compact.md](book1-claude-code/locales/en/chapter-05-context-memory-compact.md)
- [book1-claude-code/locales/en/chapter-06-errors-and-recovery.md](book1-claude-code/locales/en/chapter-06-errors-and-recovery.md)

</details>



## Purpose and Scope
This page covers Chapters 5 and 6 of Book 1 (*Harness Engineering: A Design Guide to Claude Code*), focusing on runtime context governance, budgeting regimes, memory stratification (`CLAUDE.md`, `MEMORY.md`, and session memory), the autocompact/compact pipeline, and defensive error recovery decision paths. 

---

## 1. Context Sources and the Long-Term Memory Hierarchy

Claude Code treats context not as an infinite warehouse, but as an expensive, inflation-prone runtime budget. Long-term instructions and persistent memories are explicitly decoupled from temporary chat dialogues.

### Instruction Layers in `claudemd.ts`
Instruction sources are loaded based on precedence and directory proximity (`[book1-claude-code/chapter-05-context-memory-compact.md:11-18]()`):
- **Managed Memory**: System-level constraints (e.g., `/etc/claude-code/CLAUDE.md`).
- **User Memory**: Global user defaults (e.g., `~/.claude/CLAUDE.md`).
- **Project Memory**: Root directory files, `.claude/CLAUDE.md`, and modular rules under `.claude/rules/*.md`.
- **Local Memory**: Workspace-private overrides like `CLAUDE.local.md`.

Rules closer to the working directory take precedence, while more private configurations load later to sit closer to the model's attention front. The `@include` directive is strictly bounded to allowed text extensions to prevent accidental binary or large document pollution (`[book1-claude-code/chapter-05-context-memory-compact.md:22-22]()`).

### Index vs. Body: `memdir.ts`
Persistent memory managed by `src/memdir/memdir.ts` separates lightweight addressing from heavy content (`[book1-claude-code/chapter-05-context-memory-compact.md:28-33]()`):
- `MEMORY.md` functions exclusively as an **index**, containing one-line pointers to dedicated topic files.
- Hard limits (`MAX_ENTRYPOINT_LINES = 200`, `MAX_ENTRYPOINT_BYTES = 25_000`) are enforced to prevent index bloat. If exceeded, `truncateEntrypointContent()` triggers a warning, restricting the model to a partial view (`[book1-claude-code/chapter-05-context-memory-compact.md:37-37]()`).

```mermaid
graph TD
    sub5["NaturalLanguageSpace:ProjectRules"] -->|LoadedByProximity| code5["CodeEntitySpace:src/utils/claudemd.ts"]
    sub6["NaturalLanguageSpace:MemoryIndex"] -->|EnforcesLimits| code6["CodeEntitySpace:src/memdir/memdir.ts"]
    
    code5 -->|"Split Layers (Managed, User, Project, Local)"| router["Instruction Pipeline"]
    code6 -->|"Checks MAX_ENTRYPOINT_LINES=200"| indexEngine["MEMORY.md Indexer"]
```
*Title: Context Sources & Memory Layering Bridge*  
*Sources: [book1-claude-code/chapter-05-context-memory-compact.md:11-39](), [book1-claude-code/locales/en/chapter-05-context-memory-compact.md:11-41]()*

---

## 2. Session Memory and Short-Term Continuity

Intra-session continuity relies on operational extraction rather than raw chat replay. `src/services/SessionMemory/prompts.ts` enforces a structured template with strict update invariants (`[book1-claude-code/chapter-05-context-memory-compact.md:47-58]()`):

- **Key Sections**: `Current State`, `Task specification`, `Files and Functions`, `Workflow`, `Errors & Corrections`, `Codebase and System Documentation`, `Learnings`, `Key results`, `Worklog`.
- **Operational Constraints**: The model must use the Edit tool exclusively on notes files, avoid meta-commentary about note-taking, and maintain strict section densities (`[book1-claude-code/chapter-05-context-memory-compact.md:60-65]()`).
- **Token Caps**: `MAX_SECTION_LENGTH = 2000` and `MAX_TOTAL_SESSION_MEMORY_TOKENS = 12_000`. Exceeding the budget triggers aggressive condensation, prioritizing `Current State` and `Errors & Corrections` (`[book1-claude-code/chapter-05-context-memory-compact.md:69-69]()`).

Sources: `[book1-claude-code/chapter-05-context-memory-compact.md:43-71]()`, `[book1-claude-code/locales/en/chapter-05-context-memory-compact.md:43-72]()`

---

## 3. The Compaction and Autocompact Pipeline

Context governance relies on active window budgeting and safe reconstruction (`[book1-claude-code/chapter-05-context-memory-compact.md:74-81]()`).

### Budget Thresholds Table

| Constant Name | Value | Purpose | Code Source |
|---|---|---|---|
| `MAX_ENTRYPOINT_LINES` | 200 | Line cap for `MEMORY.md` index | `src/memdir/memdir.ts` |
| `MAX_ENTRYPOINT_BYTES` | 25,000 | Byte cap for `MEMORY.md` | `src/memdir/memdir.ts` |
| `MAX_SECTION_LENGTH` | 2,000 | Per-section cap in session memory | `src/services/SessionMemory/prompts.ts` |
| `MAX_TOTAL_SESSION_MEMORY_TOKENS` | 12,000 | Total token budget for session memory | `src/services/SessionMemory/prompts.ts` |
| `MAX_OUTPUT_TOKENS_FOR_SUMMARY` | 20,000 | Output reserve for compact generation | `src/services/compact/autoCompact.ts` |
| `AUTOCOMPACT_BUFFER_TOKENS` | 13,000 | Early warning buffer before context exhaustion | `src/services/compact/autoCompact.ts` |
| `MAX_CONSECUTIVE_AUTOCOMPACT_FAILURES` | 3 | Circuit-breaker failure limit | `src/services/compact/autoCompact.ts` |

Sources: `[book1-claude-code/chapter-05-context-memory-compact.md:83-94]()`, `[book1-claude-code/locales/en/chapter-05-context-memory-compact.md:83-94]()`

### Autocompact & Compact Pipeline
When token count breaches thresholds, `src/services/compact/autoCompact.ts` and `src/services/compact/compact.ts` execute a controlled reconstruction (`[book1-claude-code/chapter-05-context-memory-compact.md:99-121]()`):

1. **Pre-Cleansing**: Strips images/documents into placeholders and removes reinjected attachments (`[book1-claude-code/chapter-05-context-memory-compact.md:102-104]()`).
2. **PTL Safeguards**: If the summary request triggers `prompt_too_long`, `truncateHeadForPTLRetry()` strips the oldest API rounds to allow summary generation (`[book1-claude-code/chapter-05-context-memory-compact.md:105-105](), [book1-claude-code/chapter-06-errors-and-recovery.md:96-96]()`).
3. **Semantic Floor Reconstruction**: Post-summary, the runtime repopulates critical working state:
   - Resets `readFileState` and injects recent file attachments (`[book1-claude-code/chapter-05-context-memory-compact.md:107-109]()`).
   - Restores plan mode, active plans, invoked skills (with per-skill token caps), and MCP instruction deltas (`[book1-claude-code/chapter-05-context-memory-compact.md:110-113]()`).
   - Executes session start/post-compact hooks and records a compact boundary message (`[book1-claude-code/chapter-05-context-memory-compact.md:114-116]()`).

```mermaid
graph TD
    sub1["NaturalLanguageSpace:AutocompactTrigger"] -->|EvaluatesThreshold| code1["CodeEntitySpace:src/services/compact/autoCompact.ts"]
    code1 -->|Triggers| code2["CodeEntitySpace:src/services/compact/compact.ts"]
    
    code2 -->|"stripImagesFromMessages()"| cleaner["Message Sanitizer"]
    cleaner -->|"Check PTL"| ptlCheck{{"Summary request PTL?"}}
    ptlCheck -->|Yes| truncate["truncateHeadForPTLRetry()"]
    ptlCheck -->|No| produce["Produce Summary"]
    truncate --> produce
    
    produce --> rebuild["Rebuild Semantic Floor"]
    rebuild -->|Restore| files["File Attachments"]
    rebuild -->|Restore| plans["Plan State & Skills"]
    rebuild -->|Restore| hooks["Post-Compact Hooks"]
```
*Title: Autocompact and Reconstruction Pipeline Bridge*  
*Sources: [book1-claude-code/chapter-05-context-memory-compact.md:74-118](), [book1-claude-code/chapter-06-errors-and-recovery.md:92-98]()*

---

## 4. Error Taxonomy and Recovery Decision Paths

Production agent loops in `src/query.ts` treat errors as core path events rather than anomalies (`[book1-claude-code/chapter-06-errors-and-recovery.md:6-12]()`).

### Withheld Recoverable Errors
During streaming execution, errors such as `prompt_too_long`, `media_size`, and `max_output_tokens` are temporarily withheld from immediate display to allow runtime recovery (`[book1-claude-code/chapter-06-errors-and-recovery.md:13-18]()`):

- **Prompt Too Long (PTL)**: 
  1. If context collapse is staged, calls `recoverFromOverflow()` (`[book1-claude-code/chapter-06-errors-and-recovery.md:21-21]()`).
  2. Otherwise, executes `reactiveCompact.tryReactiveCompact()` (guarded by `hasAttemptedReactiveCompact` to prevent infinite loops) (`[book1-claude-code/chapter-06-errors-and-recovery.md:21-21](), [book1-claude-code/locales/en/chapter-06-errors-and-recovery.md:31-31]()`).
  3. If unrecoverable, surfaces the error directly and skips stop-hooks to prevent **death spirals** (`[book1-claude-code/chapter-06-errors-and-recovery.md:33-39]()`).

- **Max Output Tokens (MOT)**:
  1. Low-cost recovery: raises `maxOutputTokensOverride` to a higher cap and reruns the request (`[book1-claude-code/chapter-06-errors-and-recovery.md:44-45]()`).
  2. Fallback recovery: appends a concise meta user message demanding direct continuation from the half-sentence without apologies or recaps (`[book1-claude-code/chapter-06-errors-and-recovery.md:46-50]()`).

- **Circuit Breaker Integration**: `AutoCompactTrackingState` tracks `consecutiveFailures`. If failures reach `MAX_CONSECUTIVE_AUTOCOMPACT_FAILURES = 3`, autocompact is bypassed to prevent API cost burn (`[book1-claude-code/chapter-06-errors-and-recovery.md:57-61]()`).

```mermaid
graph TD
    sub3["NaturalLanguageSpace:StreamingExecution"] -->|EncountersError| code3["CodeEntitySpace:src/query.ts"]
    code3 -->|Classifies| errorType{{"Error Category"}}
    
    errorType -->|prompt_too_long| ptlPath["recoverFromOverflow() / tryReactiveCompact()"]
    errorType -->|max_output_tokens| motPath["Raise maxOutputTokensOverride / Continuation Message"]
    errorType -->|auto_compact_failure| breaker["Circuit Breaker (consecutiveFailures >= 3)"]
    
    ptlPath -->|Exhausted| surface["Surface Error & Skip Stop Hooks"]
    motPath -->|Resume| run["Continue Task Execution"]
    breaker -->|Bypass| abort["Halt Automatic Recovery"]
```
*Title: Error Recovery Decision Tree Bridge*  
*Sources: [book1-claude-code/chapter-06-errors-and-recovery.md:13-64](), [book1-claude-code/locales/en/chapter-06-errors-and-recovery.md:13-62]()*

Sources: `[book1-claude-code/chapter-06-errors-and-recovery.md:1-137]()`, `[book1-claude-code/locales/en/chapter-06-errors-and-recovery.md:1-135]()`

---

# Page: Multi-Agent Delegation and Verification

# Multi-Agent Delegation and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book1-claude-code/diagrams/diag-b05-01-coordinator-worker-flow.puml](book1-claude-code/diagrams/diag-b05-01-coordinator-worker-flow.puml)
- [book1-claude-code/diagrams/diag-ch07-01-multi-agent-lifecycle.puml](book1-claude-code/diagrams/diag-ch07-01-multi-agent-lifecycle.puml)
- [book1-claude-code/locales/en/chapter-01-why-harness-engineering.md](book1-claude-code/locales/en/chapter-01-why-harness-engineering.md)
- [book1-claude-code/locales/en/chapter-02-prompt-is-control-plane.md](book1-claude-code/locales/en/chapter-02-prompt-is-control-plane.md)
- [book1-claude-code/locales/en/chapter-03-query-loop-heartbeat.md](book1-claude-code/locales/en/chapter-03-query-loop-heartbeat.md)
- [book1-claude-code/locales/en/chapter-04-tools-permissions-interrupts.md](book1-claude-code/locales/en/chapter-04-tools-permissions-interrupts.md)
- [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md](book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md)

</details>



## Purpose and Scope
This page covers Chapter 7 of Book 1 ("Multi-Agent Work and Verification: Managing Instability Through Division of Labor"), detailing how multi-agent architectures are managed in code. It explores cache-safe agent forking (`src/utils/forkedAgent.ts`), default state isolation (`src/utils/createSubagentContext.ts`), coordinator synthesis duties (`src/coordinator/coordinatorMode.ts`), the architectural separation between implementation and verification roles, and subagent lifecycle hooks (`src/utils/hooks/hooksConfigManager.ts`).

Sources: `book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:1-108`

---

## 1. Cache-Critical Parameter Sharing in Forked Agents

Unconstrained multi-agent parallelism duplicates single-agent disorder and degrades performance if prompt caches are invalidated. In `src/utils/forkedAgent.ts`, forked-agent utilities prioritize cache safety over simple process spawning [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:9-18].

To maintain prompt-cache reuse, `CacheSafeParams` mandates that specific context variables match the parent process:
- `systemPrompt` [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:23]()
- `userContext` [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:24]()
- `systemContext` [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:25]()
- `toolUseContext` [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:26]()
- `forkContextMessages` [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:27]()

Modifying parameters like `maxOutputTokens` recklessly alters thinking configurations, which invalidates cache keys and increases both latency and token cost [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:28-30].

```mermaid
graph TD
  ParentProcess["Parent Process\n(src/query.ts)"] -->|Extracts CacheSafeParams| ForkUtility["forkAgent()\n(src/utils/forkedAgent.ts)"]
  ForkUtility -->|Clones readFileState| SubagentContext["Subagent Context\n(src/utils/createSubagentContext.ts)"]
  ForkUtility -->|Fires SubagentStart| HooksManager["Hooks Engine\n(src/utils/hooks/hooksConfigManager.ts)"]
  SubagentContext -->|Executes Isolated Loop| ChildWorker["Worker Query Loop"]
  ChildWorker -->|Fires SubagentStop| HooksManager
```
*Diagram 1: Natural Language Space to Code Entity Space — Fork and Cache Architecture*

Sources: `book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:9-30`

---

## 2. State Isolation via `createSubagentContext`

The primary value of child agents is localizing chaos so that research misreads, temporary file modifications, and exploratory reasoning do not corrupt the main thread [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:64-68]. 

In `src/utils/createSubagentContext.ts`, default isolation rules include:
- Cloning `readFileState` to prevent unauthorized file pointer sharing [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:41]
- Instantiating a `ChildAbortController` linked to the parent process abort signal [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:42]
- Wrapping `getAppState` to suppress permission prompts locally [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:43]
- Setting `setAppState` to a no-op by default to enforce read-only boundaries [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:44]
- Recreating tracking collections like `nestedMemoryAttachmentTriggers` and `loadedNestedMemoryPaths` [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:45-46]

Sharing state requires explicit opt-in flags such as `shareAbortController` or `shareSetAppState` [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:47-48, 66].

Sources: `book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:64-68`

---

## 3. Coordinator Mode and Synthesis Duties

Coordinator mode, implemented in `src/coordinator/coordinatorMode.ts`, acts as the central controller for multi-agent workflows [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:72-81]. Its explicit responsibilities are:
- Assisting users in achieving macro goals [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:75]
- Directing specialized workers for research, implementation, and verification [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:75]
- Synthesizing findings into structured follow-up prompts rather than forwarding raw outputs [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:76-79]

```mermaid
sequenceDiagram
  participant User as "User"
  participant Coord as "coordinatorMode.ts"
  participant Runtime as "forkedAgent.ts"
  participant Worker as "Worker Agent"

  User->>Coord: "Submit macro goal"
  Coord->>Coord: "Decompose into research/impl/verify tasks"
  loop Worker Execution Loop
    Coord->>Runtime: "spawnAgent(agent_type, task)"
    Runtime->>Worker: "Initialize isolated subagent context"
    Worker-->>Runtime: "Return findings/changes"
    Runtime-->>Coord: "Worker output result"
    Coord->>Coord: "Synthesize findings & compress state"
  end
  Coord-->>User: "Deliver verified synthesis & next steps"
```
*Diagram 2: Natural Language Space to Code Entity Space — Coordinator/Worker Lifecycle Flow*

Sources: `book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:72-81`, `book1-claude-code/diagrams/diag-b05-01-coordinator-worker-flow.puml:1-78`

---

## 4. Verifier-Not-Implementer Separation

To prevent implementation completion from impersonating a solved problem, `coordinatorMode.ts` enforces a strict separation between implementation workers and independent verification workers [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:85-101]. 

Verification tasks require:
- Running tests with the target feature explicitly enabled [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:94]
- Investigating runtime errors instead of dismissing them as unrelated anomalies [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:95]
- Maintaining skepticism and testing independently rather than rubber-stamping code existence [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:96-97]

Separating these roles ensures that "I modified code" is never treated as equivalent to "the change is verified correct" [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:101].

Sources: `book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:85-101`

---

## 5. Subagent Lifecycle and Hooks Management

Spawning a subagent requires proper lifecycle management and cleanup hooks. The hooks configuration manager (`src/utils/hooks/hooksConfigManager.ts`) defines lifecycle events for subagent orchestration [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:105-108]:
- `SubagentStart`: Captures `agent_id` and `agent_type` upon process instantiation [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:107].
- `SubagentStop`: Records the `agent_transcript_path` and processes exit codes (supporting recovery paths such as exit code 2, which allows stderr to be fed back so the subagent can continue) [book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:107-108].

Sources: `book1-claude-code/locales/en/chapter-07-multi-agent-and-verification.md:105-108`

---

# Page: Team Landing Practices and Ten Principles

# Team Landing Practices and Ten Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book1-claude-code/_build/honkit/default/src/chapter-09-ten-principles.md](book1-claude-code/_build/honkit/default/src/chapter-09-ten-principles.md)
- [book1-claude-code/chapter-08-team-landing-practices.md](book1-claude-code/chapter-08-team-landing-practices.md)
- [book1-claude-code/diagrams/diag-06-team-governance-map.puml](book1-claude-code/diagrams/diag-06-team-governance-map.puml)
- [book1-claude-code/locales/en/chapter-08-team-landing-practices.md](book1-claude-code/locales/en/chapter-08-team-landing-practices.md)

</details>



## Purpose and Scope
This page covers Chapters 8 and 9 of Book 1 (`book1-claude-code/chapter-08-team-landing-practices.md` and `book1-claude-code/_build/honkit/default/src/chapter-09-ten-principles.md`). It addresses the transition of coding agents from individual expert tools to stable, repeatable team workflows. The scope includes layered `CLAUDE.md` rules, verification standards, `SkillTool` execution modules, risk-tiered approval logic (`useCanUseTool`), hook lifecycle events (`hooksConfigManager.ts`), observability tiers, and the ten core principles of harness engineering.

---

## 1. Team Landing and Minimum Control Boundaries

Individual efficiency with coding agents often relies on continuous expert supervision, contextual background knowledge, and real-time judgment. When transitioning to a team, these informal practices must be codified into systematic boundaries. Teams must establish minimum control constraints before deploying advanced automation to prevent blast-radius expansion [book1-claude-code/chapter-08-team-landing-practices.md:3-30]().

The staged rollout checklist establishes concrete adoption gates:

```
- [ ] Week 1: layered CLAUDE.md live — team / personal / project all verifiable
- [ ] Week 1: shared verification defined (lint / type / test commands in CLAUDE.md)
- [ ] Week 1: forbidden zones encoded as repo-level hard constraints (dirs, dangerous commands)
- [ ] Week 2: approvals tiered by consequence (allow / deny / ask), Bash has its own rule
- [ ] Week 2: first ≤3 skills shipped, each with precondition / postcondition / verifiable artifact
- [ ] Week 2: explicit policy for "done with known issues"
- [ ] Week 3: stop / post-tool-use hooks landed, capturing transcript + task output
- [ ] Week 3: monthly stale-memory maintenance in effect
- [ ] Week 3: baseline replay (Git diff / PR / CI) gap-free before pursuing advanced audit
Gate: a newcomer can use it without an expert standing by — the workflow is mature.
```

Sources: `book1-claude-code/chapter-08-team-landing-practices.md:3-52`

---

## 2. Layered `CLAUDE.md` and Verification Standards

Team-level `CLAUDE.md` files must remain stable, layered, and low-dispute. They should contain repository-level hard constraints, shared verification expectations, collaboration disciplines, and output formats. They should not act as encyclopedias for rapidly changing temporary processes [book1-claude-code/chapter-08-team-landing-practices.md:58-67]().

Verification must be elevated into an independent stage. Without a unified definition of done, models learn to satisfy the lowest standard [book1-claude-code/chapter-08-team-landing-practices.md:70-84](). The durable rollout sequence prioritizes standardization:
1. Standardize verification definitions first.
2. Package recurring workflows into skills or commands.
3. Introduce complex automation and orchestration.

Sources: `book1-claude-code/chapter-08-team-landing-practices.md:58-91`

---

## 3. Risk-Tiered Approvals and SkillTool Execution

`SkillTool` functions as a workflow module rather than a simple prompt template. When intent matches a skill, it must be called; loaded skills avoid duplication, and execution can occur within forked subagents with defined boundaries [book1-claude-code/chapter-08-team-landing-practices.md:93-100]().

Approvals must be categorized by consequence and environment rather than raw tool name [book1-claude-code/chapter-08-team-landing-practices.md:109-115](). The approval decision model handles three states (`allow`, `deny`, `ask`):

```typescript
// Approval rule schema reference (mapping to useCanUseTool logic)
rule {
    name:           <short_name>
    match:          { tool, args_pattern, cwd_scope }
    risk_tier:      read | write | irreversible      // Consequence-based
    decision:       allow | deny | ask
    ask_to:         coordinator | reviewer | operator
    ttl:            session | turn | persistent
    audit:          transcript + PR comment + CI log
}
```

Sources: `book1-claude-code/chapter-08-team-landing-practices.md:93-135`

---

## 4. Hook Lifecycle Events and Observability Tiers

Lifecycle hooks managed via `hooksConfigManager.ts` expose events such as `SessionStart`, `SessionEnd`, `SubagentStart`, `SubagentStop`, `PreCompact`, `PostCompact`, `FileChanged`, and `DirectoryChange` [book1-claude-code/chapter-08-team-landing-practices.md:137-139](). While powerful, hooks represent advanced automation interfaces that should be introduced only after foundational governance is stable [book1-claude-code/chapter-08-team-landing-practices.md:149-153]().

Observability is divided into two distinct tiers:
- **Baseline Layer**: Git diffs/commits, PR comments, CI and test logs, issue tracking, and human acceptance checks [book1-claude-code/chapter-08-team-landing-practices.md:158-159]().
- **High-End Layer**: Transcript paths, tool invocation records, hook events, pre/post-compact summaries, and subagent state tracking [book1-claude-code/chapter-08-team-landing-practices.md:158-159]().

Sources: `book1-claude-code/chapter-08-team-landing-practices.md:137-161`

---

## 5. Diagram: Team Governance Loop (Natural Language to Code Entity Space)

```mermaid
graph TD
    Codify["Codify: team CLAUDE.md, SkillTool, hooksConfigManager.ts"] --> Inject["Inject: prompt assembly & useCanUseTool config"]
    Inject --> Enforce["Enforce: allow / deny / ask & subagent boundaries"]
    Enforce --> Observe["Observe: transcript & task output"]
    Observe --> Refine["Refine: audit replay & rule edits"]
    Refine --> Codify

    Dev["Developer"] -->|session start| Inject
    Enforce -->|interactive approval| Dev
    Observe -->|live output| Dev

    classDef default fill:#F2E9D9,stroke:#1D1D1D,stroke-width:1px,color:#161616;
```

*Diagram 1: Team Governance Loop mapping high-level governance stages directly to underlying codebase components (`hooksConfigManager.ts`, `useCanUseTool`, `SkillTool`, `claudemd.ts`).*

Sources: `book1-claude-code/chapter-08-team-landing-practices.md:137-140`, `book1-claude-code/diagrams/diag-06-team-governance-map.puml:28-43`

---

## 6. The Ten Principles of Harness Engineering

Chapter 9 synthesizes the entire architectural study into ten foundational principles of harness engineering, moving from individual model behavior to system-level guarantees [book1-claude-code/_build/honkit/default/src/chapter-09-ten-principles.md:1-7]:

1. **Treat the model as an unstable component, not a colleague**: Models lack the inherent reliability, sustained judgment, and accountability required of human peers [book1-claude-code/_build/honkit/default/src/chapter-09-ten-principles.md:9-11].
2. **Prompts are part of the control plane**: System prompts define behavioral protocols alongside runtimes, tool schemas, memory, and hooks [book1-claude-code/_build/honkit/default/src/chapter-09-ten-principles.md:13-15].
3. **The query loop is the heartbeat of the agent system**: Continuous execution loops govern input consumption, tool dispatch, recovery branches, and stop conditions [book1-claude-code/_build/honkit/default/src/chapter-09-ten-principles.md:17-19].
4. **Tools are managed execution interfaces**: Dangerous capabilities (shell, filesystem, network) require strict scheduling, authorization, interruption handling, and audit trails [book1-claude-code/_build/honkit/default/src/chapter-09-ten-principles.md:21-24].
5. **Context is working memory**: Effective context management prioritizes governance over raw capacity through layered rules, persistent memory, and compaction [book1-claude-code/_build/honkit/default/src/chapter-09-ten-principles.md:26-28].
6. **Error paths are the main path**: Truncation, token limits, interrupts, hook failures, and compaction retries must be engineered as routine operational weather [book1-claude-code/_build/honkit/default/src/chapter-09-ten-principles.md:30-32].
7. **Recovery aims to resume work**: System design should prioritize graceful recovery, allowing continuation rather than stranding users in failure states [book1-claude-code/_build/honkit/default/src/chapter-09-ten-principles.md:34-36].
8. **Multi-agent isolation partitions uncertainty**: Allocating research, implementation, verification, and synthesis to separate containers enforces clean responsibility boundaries under a coordinator [book1-claude-code/_build/honkit/default/src/chapter-09-ten-principles.md:38-40].
9. **Verification must be independent**: Implementers and models cannot grade their own work; verification requires independent execution stages and roles [book1-claude-code/_build/honkit/default/src/chapter-09-ten-principles.md:41-44].
10. **Team institutionalization overrides personal tricks**: Sustainable agent adoption requires tiered `CLAUDE.md`, explicit approvals, executable skills, lifecycle hooks, and unified verification definitions [book1-claude-code/_build/honkit/default/src/chapter-09-ten-principles.md:45-56].

Sources: `book1-claude-code/_build/honkit/default/src/chapter-09-ten-principles.md:9-56`

---

# Page: Book 1 Appendices: Checklists, Diagram Notes, Source Map

# Book 1 Appendices: Checklists, Diagram Notes, Source Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book1-claude-code/appendix-a-checklists.md](book1-claude-code/appendix-a-checklists.md)
- [book1-claude-code/diagrams/diag-01-claude-code-control-plane.png](book1-claude-code/diagrams/diag-01-claude-code-control-plane.png)
- [book1-claude-code/diagrams/diag-01-claude-code-control-plane.puml](book1-claude-code/diagrams/diag-01-claude-code-control-plane.puml)
- [book1-claude-code/locales/en/appendix-b-diagram-notes.md](book1-claude-code/locales/en/appendix-b-diagram-notes.md)
- [book1-claude-code/locales/en/appendix-c-source-map.md](book1-claude-code/locales/en/appendix-c-source-map.md)

</details>



## Purpose and Scope
This section covers the appendices of Book 1 (*Harness Engineering: A Design Guide to Claude Code*), encompassing Appendix A (actionable engineering checklists and runtime pseudocode seeds), Appendix B (architectural diagram notes and data-flow layout maps), and Appendix C (the source map connecting chapters to upstream codebase files). These appendices transform abstract design principles into concrete verification instruments, state-machine specs, and code paths.

Sources: `book1-claude-code/appendix-a-checklists.md:1-10()`, `book1-claude-code/locales/en/appendix-b-diagram-notes.md:1-5()`, `book1-claude-code/locales/en/appendix-c-source-map.md:1-8()`

---

## Appendix A: Checklists and Implementation Seeds

Appendix A condenses Book 1's architectural rules into direct validation criteria across seven domains, concluding with core pseudocode stubs for runtime primitives.

### A.1 Domain Checklists Summary
- **Agent Runtime**: Requires an explicit query loop (`src/query.ts` [book1-claude-code/locales/en/appendix-c-source-map.md:46-46]()), cross-turn state tracking, streaming event handling, synthetic tool result draining on interrupts, and distinct termination semantics.
- **Prompt Design**: Enforces separation of identity, behavior rules, tool constraints, and output discipline across tiered files (`src/utils/systemPrompt.ts` [book1-claude-code/locales/en/appendix-c-source-map.md:14-14](), `src/utils/claudemd.ts` [book1-claude-code/locales/en/appendix-c-source-map.md:31-31]()).
- **Tool & Permission**: Mandates unified scheduling (`src/services/tools/toolOrchestration.ts` [book1-claude-code/locales/en/appendix-c-source-map.md:16-16]()), concurrency safety checks, and non-collapsing `allow / deny / ask` authorization semantics (`src/utils/permissions/PermissionResult.ts` [book1-claude-code/locales/en/appendix-c-source-map.md:64-64]()).
- **Context Governance**: Requires tiered loaders (`src/memdir/memdir.ts` [book1-claude-code/locales/en/appendix-c-source-map.md:32-32]()), entry indexes (`MEMORY.md`), token budgets, and autocompact fallback pipelines (`src/services/compact/autoCompact.ts` [book1-claude-code/locales/en/appendix-c-source-map.md:83-83]()).
- **Error Recovery**: Establishes stratified recovery paths, protection against reactive loops, and strict circuit breakers on consecutive compaction failures.
- **Multi-Agent Design**: Enforces cache-safe parameters (`src/utils/forkedAgent.ts` [book1-claude-code/locales/en/appendix-c-source-map.md:116-116]()), isolated mutable state, coordinator synthesis (`src/coordinator/coordinatorMode.ts` [book1-claude-code/locales/en/appendix-c-source-map.md:117-117]()), independent verification, and parent-child abort propagation.
- **Team Landing**: Mandates layered `CLAUDE.md` structures, skill catalog definitions (`src/tools/SkillTool/SkillTool.ts` [book1-claude-code/locales/en/appendix-c-source-map.md:138-138]()), approval scoping, and hook-based lifecycle events (`src/utils/hooks/hooksConfigManager.ts` [book1-claude-code/locales/en/appendix-c-source-map.md:119-119]()).

Sources: `book1-claude-code/appendix-a-checklists.md:7-124()`

### A.2 Implementation Seeds (Pseudocode Stubs)
The appendix provides four baseline pseudocode stubs representing the core execution loops:

1. **`queryLoop`**: Manages state carryover, input governance, streaming event loops, and synthetic tool draining on interrupts [book1-claude-code/appendix-a-checklists.md:130-142]().
2. **`permission decision`**: Evaluates tool access requests into non-collapsing `allow`, `deny`, or `ask` branches without auto-escalation [book1-claude-code/appendix-a-checklists.md:146-154]().
3. **`forkAgent`**: Builds cache-safe parameters, isolates mutable state contexts, and wires lifecycle hooks with parent-to-child abort propagation [book1-claude-code/appendix-a-checklists.md:158-164]().
4. **`recoverFromError`**: Handles prompt-overflow (`PTL`) via collapse/reactive compaction and token limit overrides with iteration limits [book1-claude-code/appendix-a-checklists.md:168-178]().

Sources: `book1-claude-code/appendix-a-checklists.md:125-179()`

---

## Appendix B: Diagram Notes and Runtime Architecture

Appendix B documents the architectural design principles behind Book 1's visual asset set (`diagrams/`). Rather than simplistic user-model-tool linear chains, the system is modeled across five distinct vertical layers.

### Bridge: Natural Language Space to Code Entity Space (Control Plane)
The following diagram connects conceptual control-plane layers to their implementing source files and runtime structures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTurn["User Turn & Interrupts"]
        ModelPhase["Model Inference Phase"]
        ControlPlane["Control & Recovery Planes"]
    end

    subgraph "Code Entity Space"
        UserTurn --> MainTS["src/main.tsx"]
        ModelPhase --> QueryTS["src/query.ts"]
        ModelPhase --> QueryEngine["src/QueryEngine.ts"]
        ControlPlane --> SystemPrompt["src/utils/systemPrompt.ts"]
        ControlPlane --> AutoCompact["src/services/compact/autoCompact.ts"]
        ControlPlane --> ToolOrch["src/services/tools/toolOrchestration.ts"]
    end

    style UserTurn fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style ModelPhase fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style ControlPlane fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style MainTS fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style QueryTS fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style QueryEngine fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style SystemPrompt fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style AutoCompact fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style ToolOrch fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
```

Title: Control Plane Architecture to Code Mapping
Sources: `book1-claude-code/locales/en/appendix-b-diagram-notes.md:1-50()`, `book1-claude-code/diagrams/diag-01-claude-code-control-plane.puml:1-69()`

---

## Appendix C: Source Map (Grounding Book 1 Chapters)

Appendix C maps each chapter of Book 1 to its primary supporting files in the upstream codebase, providing analytical grounding without shipping source copies.

### Chapter-to-Source Mapping Table

| Chapter | Core Files | Primary Argument Basis |
| :--- | :--- | :--- |
| **Ch 1: Why Harness Engineering Matters** | `src/constants/prompts.ts`, `src/utils/systemPrompt.ts`, `src/query.ts`, `src/services/tools/toolOrchestration.ts`, `src/tools/BashTool/prompt.ts` | Prompt as control plane; query loop as agent skeleton; tool risk profiles. |
| **Ch 2: Prompt Is the Control Plane** | `src/constants/prompts.ts`, `src/utils/systemPrompt.ts`, `src/utils/claudemd.ts`, `src/memdir/memdir.ts`, `src/constants/systemPromptSections.ts`, `src/main.tsx` | Layered prompt assembly; `CLAUDE.md` and memory injections. |
| **Ch 3: Query Loop** | `src/query.ts`, `src/QueryEngine.ts` | State-machine loop behavior; input governance; streaming recovery. |
| **Ch 4: Tools, Permissions, Interrupts** | `src/services/tools/toolOrchestration.ts`, `src/services/tools/toolExecution.ts`, `src/services/tools/StreamingToolExecutor.ts`, `src/hooks/useCanUseTool.tsx`, `src/utils/permissions/PermissionResult.ts`, `src/tools/BashTool/bashPermissions.ts` | Concurrency safety; wrapped tool stacks; `allow/deny/ask` semantics. |
| **Ch 5: Context Governance** | `src/utils/claudemd.ts`, `src/memdir/memdir.ts`, `src/services/SessionMemory/prompts.ts`, `src/services/compact/autoCompact.ts`, `src/services/compact/compact.ts`, `src/query.ts` | Layered discovery; `MEMORY.md` indexing; autocompact thresholds. |
| **Ch 6: Errors and Recovery** | `src/query.ts`, `src/services/compact/autoCompact.ts`, `src/services/compact/compact.ts`, `src/services/api/withRetry.ts` | Recoverable error interception; PTL reactive compact; token limits. |
| **Ch 7: Multi-Agent & Verification** | `src/utils/forkedAgent.ts`, `src/coordinator/coordinatorMode.ts`, `src/tasks/LocalAgentTask/LocalAgentTask.tsx`, `src/utils/hooks/hooksConfigManager.ts`, `src/skills/bundled/verify.ts`, `src/memdir/memoryTypes.ts` | Cache-safe forks; coordinator synthesis; independent verification. |
| **Ch 8: Team Adoption** | `src/utils/claudemd.ts`, `src/tools/SkillTool/prompt.ts`, `src/tools/SkillTool/SkillTool.ts`, `src/utils/forkedAgent.ts`, `src/utils/hooks/hooksConfigManager.ts`, `src/main.tsx` | Layered `CLAUDE.md`; institutional skills; hooks lifecycle. |
| **Ch 9: Ten Principles** | Cross-chapter integration | Cross-cutting architectural synthesis. |

Sources: `book1-claude-code/locales/en/appendix-c-source-map.md:1-163()`

### Bridge: Source Map Architecture to Code Entity Space
The following diagram maps the structural flow of memory, compaction, and execution components across source modules.

```mermaid
graph TD
    subgraph "Core Execution & Query Engine"
        QueryFile["src/query.ts"] --> QueryEngine["src/QueryEngine.ts"]
    end

    subgraph "Context & Memory Management"
        Claudemd["src/utils/claudemd.ts"] --> Memdir["src/memdir/memdir.ts"]
        Memdir --> AutoCompact["src/services/compact/autoCompact.ts"]
        AutoCompact --> CompactFile["src/services/compact/compact.ts"]
    end

    subgraph "Tool Orchestration & Permissions"
        ToolOrch["src/services/tools/toolOrchestration.ts"] --> StreamingExec["src/services/tools/StreamingToolExecutor.ts"]
        StreamingExec --> PermResult["src/utils/permissions/PermissionResult.ts"]
    end

    subgraph "Multi-Agent & Tasks"
        ForkedAgent["src/utils/forkedAgent.ts"] --> CoordMode["src/coordinator/coordinatorMode.ts"]
        CoordMode --> LocalTask["src/tasks/LocalAgentTask/LocalAgentTask.tsx"]
    end

    QueryEngine -.-> AutoCompact
    QueryEngine -.-> ToolOrch
    QueryEngine -.-> ForkedAgent

    style QueryFile fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style QueryEngine fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style Claudemd fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style Memdir fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style AutoCompact fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style CompactFile fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style ToolOrch fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style StreamingExec fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style PermResult fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style ForkedAgent fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style CoordMode fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
    style LocalTask fill:#F7F1E6,stroke:#1D1D1D,stroke-width:1px
```

Title: Source Module Dependency and Execution Flow
Sources: `book1-claude-code/locales/en/appendix-c-source-map.md:1-163()`

---

# Page: Book 2 — Claude Code vs Codex Harness Philosophies

# Book 2 — Claude Code vs Codex Harness Philosophies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book1-claude-code/README.md](book1-claude-code/README.md)
- [book1-claude-code/index.md](book1-claude-code/index.md)
- [book2-comparing/chapter-00-reading-map.md](book2-comparing/chapter-00-reading-map.md)
- [book2-comparing/chapter-01-why-this-comparison.md](book2-comparing/chapter-01-why-this-comparison.md)
- [book2-comparing/chapter-08-how-to-choose-or-build.md](book2-comparing/chapter-08-how-to-choose-or-build.md)
- [book2-comparing/locales/en/preface.md](book2-comparing/locales/en/preface.md)

</details>



## Purpose and Scope

Book 2 provides a comparative analysis of two prominent AI coding harnesses: **Claude Code** and **Codex**. While Book 1 treats Claude Code as a single-system specimen to extract general Harness Engineering principles [book2-comparing/chapter-00-reading-map.md:5-15] (), Book 2 performs comparative anatomy [book2-comparing/chapter-00-reading-map.md:7-8] (). Both systems confront the fundamental unreliability of language models [book2-comparing/locales/en/preface.md:7-15] (), but they anchor engineering order in different structural layers: Claude Code relies on runtime discipline and loop continuity [book2-comparing/chapter-00-reading-map.md:32-34], whereas Codex emphasizes explicit, typed control planes and structured instruction fragments [book2-comparing/chapter-00-reading-map.md:26-30].

This parent page outlines the five core comparison axes and structural chapters of Book 2. For detailed technical examinations, refer to the child pages linked below.

- [Two Control Planes](#3.1)
- [Continuity: Loop vs Thread and Rollout](#3.2)
- [Tools, Sandbox and Exec Policy](#3.3)
- [Skills, Hooks and Local Governance](#3.4)
- [Delegation, Verification and State](#3.5)
- [Convergence, Divergence and How to Choose or Build](#3.6)
- [Book 2 Appendices: Source Map and Checklists](#3.7)

Sources: [book2-comparing/chapter-00-reading-map.md:1-92](), [book2-comparing/locales/en/preface.md:1-39]()

---

### Diagram: Harness Philosophy Mapping to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DynamicPromptAssembly"]
        B["RuntimeHeartbeat"]
        C["ExplicitControlPlane"]
        D["TypedSubstrate"]
    end

    subgraph "CodeEntitySpace"
        E["prompts.ts / systemPrompt.ts"]
        F["query.ts / toolOrchestration.ts"]
        G["fragment.rs / user_instructions.rs"]
        H["thread_manager / state_db_bridge"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: [book2-comparing/chapter-00-reading-map.md:26-36](), [book2-comparing/chapter-01-why-this-comparison.md:36-39]()

---

## 3.1 Two Control Planes

Claude Code operates primarily as a dynamic prompt assembly line, pushing order into runtime prompt construction, context window management, and session state (`prompts.ts`, `systemPrompt.ts`, `claudemd.ts`) [book2-comparing/chapter-00-reading-map.md:26-29]. In contrast, Codex treats control as an explicit, structured layer using instruction fragments, markers, and strict precedence rules (`fragment.rs`, `user_instructions.rs`) [book2-comparing/chapter-00-reading-map.md:30-31]. 

For details, see [Two Control Planes](#3.1).

Sources: [book2-comparing/chapter-00-reading-map.md:26-31](), [book2-comparing/chapter-01-why-this-comparison.md:36-39]()

---

## 3.2 Continuity: Loop vs Thread and Rollout

Maintaining agent continuity across turns represents a core divergence between the two harnesses. Claude Code anchors continuity inside the main query loop (`query.ts`), emphasizing heartbeat discipline and error carryover [book2-comparing/chapter-00-reading-map.md:32-35]. Codex decomposes continuity into explicit state structures (`thread.id`, session indexing, rollouts, and state bridges) to ensure persistence and recoverability [book2-comparing/chapter-00-reading-map.md:32-37].

For details, see [Continuity: Loop vs Thread and Rollout](#3.2).

Sources: [book2-comparing/chapter-00-reading-map.md:32-37]()

---

## 3.3 Tools, Sandbox and Exec Policy

Tool safety and execution boundaries separate runtime interception from static policy enforcement. Claude Code focuses on runtime tool orchestration, approval prompts (`ask`/`allow`/`deny`), and interrupt handling [book2-comparing/chapter-00-reading-map.md:38-41]. Codex relies on rigid tool schemas (`additional_properties=false`) and a dedicated execution policy parser (`execpolicy`) to evaluate rules and decisions deterministically [book2-comparing/chapter-00-reading-map.md:42-43].

For details, see [Tools, Sandbox and Exec Policy](#3.3).

Sources: [book2-comparing/chapter-00-reading-map.md:38-43](), [book2-comparing/chapter-01-why-this-comparison.md:38-42]()

---

## 3.4 Skills, Hooks and Local Governance

Local governance dictates how repositories enforce rules. Claude Code utilizes field memory and `CLAUDE.md` to capture local working conventions [book2-comparing/chapter-00-reading-map.md:44-46]. Codex implements system-skill installations (`install_system_skills`, asset fingerprints) alongside a structured hooks engine capable of intercepting lifecycle events across pre- and post-run paths [book2-comparing/chapter-00-reading-map.md:47-49].

For details, see [Skills, Hooks and Local Governance](#3.4).

Sources: [book2-comparing/chapter-00-reading-map.md:44-49]()

---

## 3.5 Delegation, Verification and State

Multi-agent coordination requires strict lifecycle boundaries. Claude Code implements runtime sub-agent delegation (`spawn_agent`, `send_input`, `wait_agent`, `close_agent`) emphasizing independent verification stages [book2-comparing/chapter-00-reading-map.md:50-53]. Codex manages delegation via typed worker threads and persistent state bridges, avoiding cascading closes and orphan subprocesses.

For details, see [Delegation, Verification and State](#3.5).

Sources: [book2-comparing/chapter-00-reading-map.md:50-54]()

---

## 3.6 Convergence, Divergence and How to Choose or Build

Chapters 7 and 8 synthesize the comparative findings, evaluating the three context-governance paths (working memory vs structured units vs container bloating) and presenting team-shape diagnostics and staged builder checklists [book2-comparing/chapter-00-reading-map.md:83-86, book2-comparing/chapter-08-how-to-choose-or-build.md:52-78]. 

For details, see [Convergence, Divergence and How to Choose or Build](#3.6).

Sources: [book2-comparing/chapter-00-reading-map.md:83-86](), [book2-comparing/chapter-08-how-to-choose-or-build.md:1-108]()

---

### Diagram: Context Governance Three Paths Comparison

```mermaid
graph TD
    subgraph "ContextGovernancePaths"
        X["ClaudeCodeWorkingMemory"]
        Y["CodexStructuredUnits"]
        Z["OpenClawContainerBloat"]
    end

    subgraph "CodeEntitySpace2"
        W1["compact.ts / memory.ts"]
        W2["fragment.rs / thread_manager"]
        W3["bootstrap_files / raw_prompt_dump"]
    end

    X --> W1
    Y --> W2
    Z --> W3
```
Sources: [book2-comparing/chapter-08-how-to-choose-or-build.md:84-88]()

---

## 3.7 Book 2 Appendices: Source Map and Checklists

The final appendix section maps upstream source files to book chapters and provides invariant checklists, token thresholds, and event-ordering rules for custom harness builders [book2-comparing/chapter-00-reading-map.md:90-93].

For details, see [Book 2 Appendices: Source Map and Checklists](#3.7).

Sources: [book2-comparing/chapter-00-reading-map.md:78-92]()

---

# Page: Two Control Planes

# Two Control Planes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book2-comparing/chapter-02-two-control-planes.md](book2-comparing/chapter-02-two-control-planes.md)
- [book2-comparing/chapter-04-tools-sandbox-and-exec-policy.md](book2-comparing/chapter-04-tools-sandbox-and-exec-policy.md)
- [book2-comparing/chapter-06-delegation-verification-and-state.md](book2-comparing/chapter-06-delegation-verification-and-state.md)
- [book2-comparing/diagrams/diag-02-continuity-comparison.puml](book2-comparing/diagrams/diag-02-continuity-comparison.puml)
- [book2-comparing/locales/en/chapter-02-two-control-planes.md](book2-comparing/locales/en/chapter-02-two-control-planes.md)
- [book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md](book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md)
- [book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md](book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md)

</details>



## Purpose and Scope

This page details Chapter 2 ("Two Control Planes") of Book 2, comparing how different AI coding systems govern model behavior through instructions. Specifically, it contrasts Claude Code's runtime dynamic prompt assembly pipeline (`constants/prompts.ts`, `utils/systemPrompt.ts`, `claudemd.ts`) with Codex's structured instruction fragments (`instructions/src/fragment.rs`, `user_instructions.rs`). It covers data flows, structural invariants, marker mechanics, and the architectural trade-offs between experience-driven runtime control and institutional schema-backed governance.

Sources: [book2-comparing/chapter-02-two-control-planes.md:1-69](), [book2-comparing/locales/en/chapter-02-two-control-planes.md:1-65]()

---

## 1. Dynamic Prompt Assembly in Claude Code

Claude Code treats prompts as a runtime-assembled production line rather than a static document [book2-comparing/locales/en/chapter-02-two-control-planes.md:7-11](). The system prompt is recomputed every loop iteration, factoring in default baselines, append requirements, agent roles, local environment notes, session memory, and output constraints [book2-comparing/chapter-02-two-control-planes.md:10-12]().

### Assembly Pipeline

1. **Baseline Foundation**: `constants/prompts.ts` provides the foundational system prompt base.
2. **Overlay Requirements**: `utils/systemPrompt.ts` handles dynamic injection and appending of rule requirements.
3. **Role & Local Context**: `claudemd.ts` injects hierarchically discovered `CLAUDE.md` files (team, personal, project layers) alongside active session memory sections [book2-comparing/chapter-02-two-control-planes.md:24-32]().

Because instructions are concatenated dynamically, ordering and runtime governance (such as microcompact, autocompact, and memory prefetch) are critical to prevent semantic dilution or instruction override [book2-comparing/chapter-02-two-control-planes.md:10-12]().

Sources: [book2-comparing/chapter-02-two-control-planes.md:7-34](), [book2-comparing/locales/en/chapter-02-two-control-planes.md:7-31]()

---

## 2. Structured Instruction Fragments in Codex

Codex avoids free-form narrative injection by enforcing a structured filing-room approach [book2-comparing/locales/en/chapter-02-two-control-planes.md:13-15](). Using `ContextualUserFragmentDefinition`, instructions are categorized, bound by explicit markers, and serialized into distinct message objects [book2-comparing/chapter-02-two-control-planes.md:15-18]().

### Core Rust Structures

* **`instructions/src/fragment.rs`**: Defines structural marker constants such as `AGENTS_MD_START_MARKER`, `AGENTS_MD_END_MARKER`, `SKILL_OPEN_TAG`, and `SKILL_CLOSE_TAG` [book2-comparing/chapter-02-two-control-planes.md:15-18](). It provides `ContextualUserFragmentDefinition::wrap()` and `into_message()` to transform raw instruction text into `ResponseItem::Message` [book2-comparing/chapter-02-two-control-planes.md:15-18]().
* **`instructions/src/user_instructions.rs`**: Implements `UserInstructions` (serializing directory contexts into `# AGENTS.md instructions for ...`) and `SkillInstructions` (embedding explicit `<name>` and `<path>` attributes) [book2-comparing/chapter-02-two-control-planes.md:15-18]().

Sources: [book2-comparing/chapter-02-two-control-planes.md:15-43](), [book2-comparing/locales/en/chapter-02-two-control-planes.md:13-41]()

---

## 3. Natural Language Space to Code Entity Space

The following diagram maps high-level instruction and control-plane concepts (Natural Language Space) directly to their concrete implementation classes and source files in the codebase (Code Entity Space).

```mermaid
graph TD
  subgraph NaturalLanguageSpace["Natural Language Space"]
    CC_Base["Baseline System Prompt"]
    CC_Layers["Local Rules & Memory"]
    CX_Frag["Structured Fragments"]
    CX_Skill["Skill Instructions"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    PromptsTS["constants/prompts.ts"]
    SysPromptTS["utils/systemPrompt.ts"]
    ClaudeMdTS["claudemd.ts"]
    FragmentRS["instructions/src/fragment.rs"]
    UserInstructionsRS["instructions/src/user_instructions.rs"]
  end

  CC_Base --> PromptsTS
  CC_Layers --> SysPromptTS
  CC_Layers --> ClaudeMdTS
  CX_Frag --> FragmentRS
  CX_Skill --> UserInstructionsRS

  style NaturalLanguageSpace fill:#F9F9F9,stroke:#333,stroke-width:1px
  style CodeEntitySpace fill:#F9F9F9,stroke:#333,stroke-width:1px
```

Sources: [book2-comparing/chapter-02-two-control-planes.md:7-43](), [book2-comparing/locales/en/chapter-02-two-control-planes.md:7-41]()

---

## 4. Invariants, Precedence, and Rule Hierarchies

Both control planes enforce strict structural guarantees, though through different enforcement mechanisms.

### Invariant Rules
```
assert every fragment has matching (START_MARKER, END_MARKER)   # markers paired
assert fragment.source ∈ {AGENTS_MD, SKILL, USER}              # type is identifiable
assert precedence(project) > precedence(team) > precedence(default)  # monotonic priority
assert claudemd_layers overlay order = team → personal → project  # later overrides earlier
assert child_agents_md enabled ⇒ append scope/precedence notes  # scope is explicit
```

### `CLAUDE.md` vs. `AGENTS.md`
* **`CLAUDE.md`**: Functions as an engineering bulletin board attached to the task directory [book2-comparing/locales/en/chapter-02-two-control-planes.md:53-56](). It registers local conventions, taboos, and field notes directly within the runtime conversation loop [book2-comparing/locales/en/chapter-02-two-control-planes.md:53-56]().
* **`AGENTS.md`**: Treated as a hierarchical institutional rule. Even when no explicit `AGENTS.md` file is present, enabling `child_agents_md` appends formal scope and precedence disclosures [book2-comparing/locales/en/chapter-02-two-control-planes.md:53-56]().

Sources: [book2-comparing/chapter-02-two-control-planes.md:45-57](), [book2-comparing/locales/en/chapter-02-two-control-planes.md:43-56]()

---

## 5. Control Plane Transformation Flow

This diagram illustrates how raw configuration and file inputs flow through the respective control plane architectures into model-ready execution structures.

```mermaid
graph TD
  subgraph InputLayer["Input Sources"]
    I1["CLAUDE.md / Memory"]
    I2["AGENTS.md / Skills"]
  end

  subgraph ClaudeCodePipeline["Claude Code Assembly Pipeline"]
    CC_Concat["concat(default_prompt, append_prompt, claudemd_layers)"]
    CC_Loop["Runtime Loop Recomputation"]
    CC_Concat --> CC_Loop
  end

  subgraph CodexPipeline["Codex Fragment Pipeline"]
    CX_Wrap["ContextualUserFragmentDefinition::wrap()"]
    CX_Msg["ResponseItem::Message Serialization"]
    CX_Wrap --> CX_Msg
  end

  I1 --> CC_Concat
  I2 --> CX_Wrap

  style InputLayer fill:#F9F9F9,stroke:#333,stroke-width:1px
  style ClaudeCodePipeline fill:#F9F9F9,stroke:#333,stroke-width:1px
  style CodexPipeline fill:#F9F9F9,stroke:#333,stroke-width:1px
```

Sources: [book2-comparing/chapter-02-two-control-planes.md:23-43](), [book2-comparing/locales/en/chapter-02-two-control-planes.md:21-41]()

---

## 6. Architectural Trade-offs

| Dimension | Claude Code (Dynamic Assembly) | Codex (Structured Fragments) |
|---|---|---|
| **Primary Metaphor** | Production assembly line / field director [book2-comparing/locales/en/chapter-02-two-control-planes.md:9-12]() | Filing system / institutional secretariat [book2-comparing/locales/en/chapter-02-two-control-planes.md:13-15]() |
| **Key Code Paths** | `constants/prompts.ts`, `utils/systemPrompt.ts`, `claudemd.ts` [book2-comparing/locales/en/chapter-02-two-control-planes.md:7-11]() | `instructions/src/fragment.rs`, `user_instructions.rs` [book2-comparing/locales/en/chapter-02-two-control-planes.md:13-18]() |
| **Strengths** | High agility in volatile sessions; adapts fluidly to immediate context [book2-comparing/locales/en/chapter-02-two-control-planes.md:9-12]() | High debuggability, clear rule provenance, and strict scope enforcement [book2-comparing/locales/en/chapter-02-two-control-planes.md:13-18]() |
| **Risks** | Semantic dilution and unexpected layer overrides if ordering is mismanaged [book2-comparing/locales/en/chapter-02-two-control-planes.md:9-12]() | Structural overhead requiring rigorous marker and serialization maintenance [book2-comparing/locales/en/chapter-02-two-control-planes.md:57-60]() |

Sources: [book2-comparing/chapter-02-two-control-planes.md:61-69](), [book2-comparing/locales/en/chapter-02-two-control-planes.md:57-65]()

---

# Page: Continuity: Loop vs Thread and Rollout

# Continuity: Loop vs Thread and Rollout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book2-comparing/chapter-03-loop-thread-and-rollout.md](book2-comparing/chapter-03-loop-thread-and-rollout.md)
- [book2-comparing/diagrams/diag-01-control-plane-comparison.png](book2-comparing/diagrams/diag-01-control-plane-comparison.png)
- [book2-comparing/diagrams/diag-01-control-plane-comparison.puml](book2-comparing/diagrams/diag-01-control-plane-comparison.puml)
- [book2-comparing/diagrams/diag-02-continuity-comparison.png](book2-comparing/diagrams/diag-02-continuity-comparison.png)
- [book2-comparing/locales/en/chapter-03-loop-thread-and-rollout.md](book2-comparing/locales/en/chapter-03-loop-thread-and-rollout.md)

</details>



## Purpose and Scope

This page covers Chapter 3 of Book 2, analyzing how different agent architectures handle session continuity. Specifically, it contrasts Claude Code's runtime-compressed main-loop model (`queryLoop`) with Codex's distributed state substrate (`CodexThread`, `ThreadManager`, `RolloutRecorder`, and `state_db_bridge`). We examine state sovereignty, architectural invariants, failure recovery matrices, and auditability implications.

Sources: `[book2-comparing/locales/en/chapter-03-loop-thread-and-rollout.md:1-61]()`

---

## Continuity as the Core Architectural Challenge

Treating an agent system as a standard multi-turn chat interface obscures the underlying architectural difficulty: **continuity**. Continuity dictates how a turn picks up from the previous one, how asynchronous tool results merge, how user interruptions clean up state, how overgrown contexts compress, and how failures trigger recovery or error reporting. These mechanisms determine whether a system functions as an autonomous agent or merely a question-answering wrapper around tool calls. Claude Code and Codex represent divergent solutions to this problem.

Sources: `[book2-comparing/locales/en/chapter-03-loop-thread-and-rollout.md:5-8]()`

---

## Claude Code: Loop-Centric Continuity

Claude Code manages continuity primarily within its execution runtime via `query()` and `queryLoop()`. Important operational state is compressed directly into loop variables:
* Current message sequences
* Tool-use execution contexts
* Compaction tracking metadata
* Output-token recovery counters
* Pending conversation summaries
* Turn counts and state transitions

Rather than depending on an external database state model, Claude Code treats continuity as a self-correcting conversation engine. Tool return ordering, output truncation, prompt-too-long events, history snipping, microcompacts, and user interjections are handled as legitimate loop states.

Title: Claude Code vs Codex Architecture Mapping
```mermaid
graph TD
    NL_Loop["Main Loop Runtime"] --> CC_Code["queryLoop() in src/query.ts"]
    NL_Thread["Thread & Rollout Substrate"] --> CX_Code["CodexThread & ThreadManager in core/src/lib.rs & Thread in sdk/typescript/src/thread.ts"]
    NL_State["State & History Bridges"] --> CX_State["state_db_bridge & message_history"]

    style NL_Loop fill:none,stroke:#000,stroke-width:1px
    style CC_Code fill:none,stroke:#000,stroke-width:1px
    style NL_Thread fill:none,stroke:#000,stroke-width:1px
    style CX_Code fill:none,stroke:#000,stroke-width:1px
    style NL_State fill:none,stroke:#000,stroke-width:1px
    style CX_State fill:none,stroke:#000,stroke-width:1px
```

Sources: `[book2-comparing/locales/en/chapter-03-loop-thread-and-rollout.md:9-12]`, `[book2-comparing/locales/en/chapter-03-loop-thread-and-rollout.md:13-20]()`

---

## Codex: Distributed Continuity and State Substrates

Codex distributes continuity across a ledger-like set of modules defined in `core/src/lib.rs`, including `codex_thread`, `thread_manager`, `rollout`, `state_db_bridge`, `state`, and `message_history`.

In the TypeScript SDK (`sdk/typescript/src/thread.ts`), `Thread` is a first-class object exposed to external developers. It maintains a stable `id`, executes via `runStreamed()` or `run()`, and emits `thread.started` to confirm initialization. Turn-level execution parameters—such as approval policy, working directory, sandbox mode, network access, and additional directories—are explicitly passed into `_exec.run()` rather than inferred dynamically from runtime loop state. Rollout recorders ensure that every turn is persisted, making the system behave more like an execution recorder than an ephemeral conversation manager.

Sources: `[book2-comparing/locales/en/chapter-03-loop-thread-and-rollout.md:13-20]()`

---

## State Sovereignty: Loop vs Structured Substrate

The core difference between the two architectures lies in **state sovereignty**:
* **Claude Code** grants sovereignty to the query loop. The session continuation is managed as a runtime-core problem handled directly within the loop.
* **Codex** grants sovereignty to thread, rollout, and state structures. Continuity is an explicit fact carried by state infrastructure rather than a byproduct of control flow.

### Architectural Invariants

```typescript
// Claude Code (src: src/query.ts)
assert loop owns {messages, toolUseContext, compactTracking, turnCount}
assert each loop iteration recomputes "what matters now"
assert pending tool_use closed or synthetic-filled before iteration ends

// Codex (src: core/src/lib.rs, sdk/typescript/src/thread.ts)
assert thread.id stable across runs; rollout records every turn
assert turn-level {approvalPolicy, sandboxMode, workingDirectory} explicit in exec.run() args
assert thread.started event emitted before any tool call
assert state_db_bridge persists before the main loop exits
```

Title: Interruption and Failure Handling Mapping
```mermaid
graph TD
    NL_Abort["User Interruption / Abort Event"] --> CC_Abort["Synthesize tool_result in loop src/query.ts"]
    NL_Abort --> CX_Abort["Thread-level abort & write rollout interrupted event core/src/lib.rs"]
    NL_Trunc["Output Truncation Event"] --> CC_Trunc["Raise cap or append meta user msg src/query.ts"]
    NL_Trunc --> CX_Trunc["Thread records truncation, caller restarts turn sdk/typescript/src/thread.ts"]

    style NL_Abort fill:none,stroke:#000,stroke-width:1px
    style CC_Abort fill:none,stroke:#000,stroke-width:1px
    style CX_Abort fill:none,stroke:#000,stroke-width:1px
    style NL_Trunc fill:none,stroke:#000,stroke-width:1px
    style CC_Trunc fill:none,stroke:#000,stroke-width:1px
    style CX_Trunc fill:none,stroke:#000,stroke-width:1px
```

### Failure Recovery Matrix

| Event Order | Pre-State | Trigger | Claude Code Next Step | Codex Next Step |
|---|---|---|---|---|
| User interrupt + tool in flight | `tool_use` unclosed | User abort | Synthesize `tool_result` in loop, close ledger | Thread-level abort, write rollout `interrupted` event |
| Model output truncated | `max_output_tokens` | Cap hit | Raise cap or append meta user msg to continue | Thread records truncation, caller restarts turn |
| Prompt too long | Session bloated | `prompt_too_long` | Collapse / reactive compact / surface inside loop | `thread_manager` trims history, next turn |
| Process restart | Crash mid-session | Crash / kill | Rely on external PR/Git to rebuild; loop state fragile | Rollout + `state_db_bridge` replay by `thread.id` |
| Recovery exhausted | Consecutive compact failures | Breaker threshold | Skip stop hook, faithful error | Return state-bridge error, keep thread record |

Sources: `[book2-comparing/locales/en/chapter-03-loop-thread-and-rollout.md:21-49]()`

---

## Recovery, Auditability, and Team Interfaces

State placement directly impacts operational recovery and auditability:
* **Claude Code** acts like an emergency crew on-site. Problems are discovered and handled immediately inside the loop (reactive compaction, output-token recovery, tool-interruption cleanup) without lifting them into a higher-order state model.
* **Codex** acts like a dispatch center with archives. Threads have unique identifiers, rollouts have immutable logs, and state bridges combined with message history provide an external structure to answer precisely what occurred in previous turns.

Team interfaces follow this division: loop-centric architectures focus developers on runtime questions (error recovery, interrupt handling, compaction triggers), while structured substrate architectures focus teams on interface and governance questions (thread lifecycles, rollout event retention, state storage backends, and turn-level approval policies).

Sources: `[book2-comparing/locales/en/chapter-03-loop-thread-and-rollout.md:50-70]()`

---

# Page: Tools, Sandbox and Exec Policy

# Tools, Sandbox and Exec Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book2-comparing/chapter-02-two-control-planes.md](book2-comparing/chapter-02-two-control-planes.md)
- [book2-comparing/chapter-04-tools-sandbox-and-exec-policy.md](book2-comparing/chapter-04-tools-sandbox-and-exec-policy.md)
- [book2-comparing/chapter-06-delegation-verification-and-state.md](book2-comparing/chapter-06-delegation-verification-and-state.md)
- [book2-comparing/diagrams/diag-03-tool-governance-comparison.png](book2-comparing/diagrams/diag-03-tool-governance-comparison.png)
- [book2-comparing/diagrams/diag-03-tool-governance-comparison.puml](book2-comparing/diagrams/diag-03-tool-governance-comparison.puml)
- [book2-comparing/diagrams/diag-04-local-governance-comparison.png](book2-comparing/diagrams/diag-04-local-governance-comparison.png)
- [book2-comparing/diagrams/diag-04-local-governance-comparison.puml](book2-comparing/diagrams/diag-04-local-governance-comparison.puml)
- [book2-comparing/locales/en/chapter-02-two-control-planes.md](book2-comparing/locales/en/chapter-02-two-control-planes.md)
- [book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md](book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md)
- [book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md](book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md)

</details>



## Purpose and Scope

This leaf page covers Chapter 4 of Book 2, detailing how AI coding harnesses govern tool execution, sandbox restrictions, parameter constraints, and permission policies. It compares Claude Code's runtime orchestration approach with Codex's schema-first, policy-driven model governance framework.

---

## 1. The Critical Nature of Execution Boundaries

A model generating incorrect text wastes time and context tokens; running an unconstrained command can compromise the host repository, process environment, and local workflow `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:5-7]`. The core differentiator between AI coding architectures is who exercises final interpretive authority before a tool executes `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:7]`. 

Sources: `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:5-8]()`

---

## 2. Claude Code: Runtime Orchestration and Situational Approvals

Claude Code treats tool invocation as an ongoing process with consequential side effects rather than a single-point atomic action `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:7-11]`. The harness acts as a site supervisor monitoring execution order, concurrency safety, interruptions, and synthetic results `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:7-11]`.

* **`StreamingToolExecutor.ts`**: Manages queued, gated, executing, completed, and yielded states during stream-based tool execution `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:7]`.
* **`useCanUseTool.tsx`**: Evaluates whether a tool call is permitted (`allow`, `deny`, or `ask`) based on context, tool type, user action, and session state `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:7, 19]`.
* **Concurrency and Partitioning**: Concurrency depends on schema evaluation and `isConcurrencySafe()` checks, ensuring safe batches run in parallel while unsafe operations are serialized `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:7-11]`.
* **Bash Constraints**: Applies specialized prompt structures and subcommand limits to high-risk shell interfaces `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:7, 59]`.

```
// Skeleton: Claude Code runtime approval evaluation
decision = hasPermissionsToUseTool(tool, input, ctx)  // allow | deny | ask
match decision:
    allow: schedule_with_concurrency_check(tool)       // isConcurrencySafe()
    deny:  reject(reason)                              // sticky
    ask:   route_to(coordinator | swarm | interactive)
interrupt_semantics = tool.interruptBehavior ∈ {cancel, block}
```
*(Source: `src/hooks/useCanUseTool.tsx`, `StreamingToolExecutor.ts`)* `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:24-30]()`

Sources: `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:7-12]()`

---

## 3. Codex: Typed Schemas, Parameterized Approvals, and ExecPolicy

Codex enforces interface constraints by formalizing risk parameters into explicit type definitions and policy engines `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:13-16]`.

* **`local_tool.rs`**: Explicitly defines schemas for `exec_command`, `shell`, `shell_command`, and `request_permissions`. Tool definitions require specific fields (such as `workdir`) rather than accepting unconstrained raw command strings `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:13-15]`.
* **Strict Schema Validation**: Uses `additional_properties = false` to prevent models from injecting stray or unvalidated parameters `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:15]`.
* **`execpolicy` Crate**: Exports `Policy`, `Rule`, `Evaluation`, `Decision`, and `PolicyParser`, alongside helper functions such as `blocking_append_allow_prefix_rule` and `blocking_append_network_rule` to parse, evaluate, and dynamically amend execution rules `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:15]`.

```
// Skeleton: Codex exec-policy evaluation
policy = PolicyParser.parse(source)
for rule in policy.rules:
    eval = rule.evaluate(exec_command { cmd, workdir, shell, tty,
                                         yield_time_ms, max_output_tokens, login })
    if eval.matches: return Decision::{Allow | Deny | RequestPermissions}
return Decision::default
```
*(Source: `execpolicy/src/lib.rs`, `local_tool.rs`)* `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:32-38]()`

Sources: `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:13-16]()`

---

## 4. Architectural Tool Governance Comparison

The following diagram bridges natural language tool concepts to their underlying code implementations in Claude Code and Codex.

Title: Tool Governance Architecture and Code Entities

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Runtime Supervision"] --> B["Situational Approvals"]
        C["Declarative Policies"] --> D["Typed Tool Schemas"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CC_Engine["StreamingToolExecutor.ts"]
        CC_Gate["useCanUseTool.tsx"]
        CX_Lib["tools/src/lib.rs"]
        CX_Local["local_tool.rs (exec_command)"]
        CX_Policy["execpolicy/src/lib.rs (PolicyParser)"]

        B --> CC_Engine
        B --> CC_Gate
        D --> CX_Lib
        D --> CX_Local
        C --> CX_Policy
    end

    style A fill:#F2E9D9,stroke:#1D1D1D,stroke-width:1px
    style C fill:#F2E9D9,stroke:#1D1D1D,stroke-width:1px
    style CC_Engine fill:#F5EBDD,stroke:#8C2721,stroke-width:1px
    style CX_Policy fill:#F5EBDD,stroke:#8C2721,stroke-width:1px
```

Sources: `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:7-16]`, `[book2-comparing/diagrams/diag-03-tool-governance-comparison.puml:30-62]()`

---

## 5. Decision Trees, Thresholds, and Parameter Bounds

Tool invocations pass through distinct evaluation gates before execution.

```
tool_call
  ├─ schema validation fails    → deny (additional_properties=false blocks stray args)
  ├─ matches deny rule (prefix) → deny
  ├─ matches ask rule (net/esc) → request_permissions (explicit tool)
  ├─ no match + sandbox relaxed → allow (bounded by workdir / sandbox mode)
  └─ no match + sandbox strict  → ask
```
*(Source: `local_tool.rs`, `execpolicy/src/lib.rs`, `useCanUseTool.tsx`)* `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:43-50]()`

### Parameter Thresholds and Limits

| Name | Purpose | Source Reference |
|---|---|---|
| `yield_time_ms` | Maximum milliseconds a single `exec` operation may block | `local_tool.rs (exec_command)` `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:56]()` |
| `max_output_tokens` | Token cap on tool output admitted into context | `local_tool.rs` `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:57]()` |
| `additional_properties=false` | Prevents models from injecting unvalidated stray arguments | `local_tool.rs (schema)` `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:58]()` |
| Bash Subcommand Cap | Maximum compound subcommands allowed per invocation | `bashPermissions.ts` `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:59]()` |

Sources: `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:41-60]()`

---

## 6. Sandbox, MCP, and Boundary Migration

Sandboxes, approvals, and permissions define the security posture and operational boundary of an AI coding agent `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:61-64]`. 

* **Codex**: Exposes turn-level conditions (sandbox mode, network access, approval policies, state store locations, and MCP tool approvals) within `thread.ts` thread semantics `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:63]`.
* **Claude Code**: Enforces boundaries at runtime through process supervision, stream executors, permission hooks, and Bash restrictions `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:63]`.
* **MCP Integration**: Claude Code weaves external skills and hooks into situational runtime chains, whereas Codex unifies Model Context Protocol (MCP) resources and dynamic tool discovery into schema-defined, rule-governed tool objects via `tools/src/lib.rs` `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:65-68]`.

Sources: `[book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md:61-68]()`

---

# Page: Skills, Hooks and Local Governance

# Skills, Hooks and Local Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book2-comparing/_build/honkit/default/src/chapter-01-why-this-comparison.md](book2-comparing/_build/honkit/default/src/chapter-01-why-this-comparison.md)
- [book2-comparing/_build/honkit/default/src/chapter-05-skills-hooks-and-local-governance.md](book2-comparing/_build/honkit/default/src/chapter-05-skills-hooks-and-local-governance.md)
- [book2-comparing/_build/honkit/en/src/chapter-05-skills-hooks-and-local-governance.md](book2-comparing/_build/honkit/en/src/chapter-05-skills-hooks-and-local-governance.md)
- [book2-comparing/chapter-05-skills-hooks-and-local-governance.md](book2-comparing/chapter-05-skills-hooks-and-local-governance.md)
- [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md](book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md)

</details>



## Purpose and Scope
This page details Chapter 5 of Book 2, examining how general-purpose coding agents localize their behavior to match repository, directory, and team rules [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:5-7](). It contrasts Claude Code's runtime-injected "field memory" approach (`CLAUDE.md`, session memory, local scripts) with Codex's structured system-skill installation (`skills/src/lib.rs`), scoped hierarchy (`AGENTS.md`), and typed hook lifecycle engines (`hooks/src/engine/mod.rs`) [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:11-16]().

---

## 5.1 Environmental Adaptation: Why Agents Must Localize
Any deployable agent colliding with real repositories encounters strict organizational rules, directory structures, and localized constraints [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:5-7](). Systems failing to absorb these local institutions remain trapped in demo environments [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:7](). Claude Code and Codex address this challenge through divergent architectures: runtime field accumulation versus structured institutional mounting [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:7]().

Sources: [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:5-7]()

---

## 5.2 Claude Code: Local Institutions as Field Memory
Claude Code localizes capacity using `CLAUDE.md`, skills, hooks, and session memory [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:10-11](). Together, these mechanisms function as accumulated field experience:
- `CLAUDE.md`: Establishes shared team common sense for a repository or directory [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:22]().
- **Skills**: Package repeatable workflows for immediate session injection [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:23]().
- **Hooks**: Bind team governance points directly into execution paths [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:24]().
- **Session Memory**: Prevents turns from resetting execution context to zero [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:25]().

This design operates with high proximity to the task scene, functioning like an engineer carrying a notebook to record local customs [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:26-27](). While highly practical across multi-project environments, unmanaged knowledge tends to expand as ad-hoc field patches [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:28-29]().

Sources: [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:10-29]()

---

## 5.3 Codex: Structured Injection and Event Systems
Codex implements local governance through institutionalized structures and explicit lifecycle components [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:13-15]().

### System Skills and Fingerprinting
System skills are managed via `skills/src/lib.rs`, which installs built-in skills into `CODEX_HOME/skills/.system` [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:15](). Skills are tracked using hashes or fingerprints (`install_system_skills()`), ensuring they function as versioned assets rather than transient prompt text [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:15](). Reinstallation occurs exclusively when fingerprint markers mismatch [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:15]().

### Positional Scope with `AGENTS.md`
Unlike simple text inclusion, `AGENTS.md` in Codex incorporates scope and hierarchical relationships, treating local rules as positional assets rather than flat documentation [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:15]().

### Hook Engine Architecture
Codex manages hooks through `hooks/src/engine/mod.rs`, partitioning events into explicit stages: `session_start`, `pre_tool_use`, `post_tool_use`, `user_prompt_submit`, and `stop` [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:15](). Each handler contains structural metadata:
- `event_name`
- `matcher`
- `timeout`
- `status message`
- `source path`
- `display_order` [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:44]().

The engine decouples `preview_*` paths from `run_*` execution paths, allowing pre-execution validation of matching handlers [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:15](). On Windows platforms, `codex_hooks` are explicitly disabled with an informational warning due to incomplete OS-level support [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:15]().

Sources: [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:13-15]()

---

## 5.4 Lifecycle Engine Execution and Control Flow

The following diagram illustrates the Codex hook engine lifecycle, highlighting the segregation between preview and execution phases (`hooks/src/engine/mod.rs`) [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:15]().

```mermaid
graph TD
    Start([SessionEventStart]) --> CheckPlatform{PlatformWindows}
    CheckPlatform -- Yes --> DisableHooks[DisableCodexHooksAndWarn]
    CheckPlatform -- No --> IterateEvents[IterateEventsSessionStartPromptPrePostStop]
    
    IterateEvents --> Preview[PreviewHandlersEventContext]
    Preview --> EmitPreview[EmitPreviewEventHandlers]
    
    EmitPreview --> SortHandlers[SortHandlersByDisplayOrder]
    SortHandlers --> MatchEval{MatchMatcherAndTimeout}
    
    MatchEval -- Yes --> RunHandler[RunHandlerActuallyFire]
    MatchEval -- No --> LogSkip[LogSkipReason]
    
    RunHandler --> NextEvent{MoreEvents}
    LogSkip --> NextEvent
    NextEvent -- Yes --> IterateEvents
    NextEvent -- No --> End([ExecutionComplete])

    subCode1[hooks/src/engine/mod.rs]
    subCode2[skills/src/lib.rs]
```
*Figure: Codex Hook Lifecycle and Preview-Run Pipeline [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:21-35]().*

Sources: [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:21-35]()

---

## 5.5 Entity Mapping: Field Memory vs. Institutional Mounting

To bridge natural language descriptions to code entities, the table below maps governance concepts to their implementation source paths and structures.

| Concept Space | Natural Language Description | Code Entity / Module Path | Key Structures / Assertions |
| :--- | :--- | :--- | :--- |
| **Field Memory** | Runtime prompt injection & local files | `CLAUDE.md`, session memory | Dynamic prompt appends, local context injection [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:11] |
| **System Skills** | Fingerprinted asset installation | `skills/src/lib.rs` | `CODEX_HOME/skills/.system`, `install_system_skills()` [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:15] |
| **Lifecycle Events** | Explicit hook event engine | `hooks/src/engine/mod.rs` | `session_start`, `pre_tool_use`, `post_tool_use`, `stop` [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:15] |
| **Execution Safety** | Preview vs run segregation | `hooks/src/engine/mod.rs` | `preview_handlers()`, `run_handler()`, Windows fallback [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:15] |

Sources: [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:11-15]()

---

## 5.6 Invariants and Organizational Tradeoffs

### Hook and Skill Invariants
1. `session_start` fires exactly once per thread prior to any tool utilization [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:40]().
2. `pre_tool_use` executes immediately before tool invocation; `post_tool_use` executes immediately after [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:41]().
3. The `preview_*` evaluation path never executes handler actions; only `run_*` invokes side effects [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:43]().
4. Stable `display_order` ensures deterministic event replay across execution runs [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:45]().
5. Skill fingerprint mismatches trigger automatic reinstallation; matching fingerprints bypass installation [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:46]().

### Organizational Impact
- **Claude Code Approach**: Maximizes task elasticity and rapid adaptation to unfamiliar directories via runtime injection, requiring editorial oversight to prevent patch proliferation [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:51]().
- **Codex Approach**: Maximizes reproducibility, version control, and auditability through structured system skills and explicit event hooks, at the cost of higher upfront configuration overhead [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:51]().

Sources: [book2-comparing/locales/en/chapter-05-skills-hooks-and-local-governance.md:37-51]()

---

# Page: Delegation, Verification and State

# Delegation, Verification and State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book2-comparing/appendix-a-source-map.md](book2-comparing/appendix-a-source-map.md)
- [book2-comparing/chapter-02-two-control-planes.md](book2-comparing/chapter-02-two-control-planes.md)
- [book2-comparing/chapter-04-tools-sandbox-and-exec-policy.md](book2-comparing/chapter-04-tools-sandbox-and-exec-policy.md)
- [book2-comparing/chapter-06-delegation-verification-and-state.md](book2-comparing/chapter-06-delegation-verification-and-state.md)
- [book2-comparing/diagrams/diag-06-codex-thread-state-detail.png](book2-comparing/diagrams/diag-06-codex-thread-state-detail.png)
- [book2-comparing/diagrams/diag-06-codex-thread-state-detail.puml](book2-comparing/diagrams/diag-06-codex-thread-state-detail.puml)
- [book2-comparing/locales/en/appendix-a-source-map.md](book2-comparing/locales/en/appendix-a-source-map.md)
- [book2-comparing/locales/en/chapter-02-two-control-planes.md](book2-comparing/locales/en/chapter-02-two-control-planes.md)
- [book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md](book2-comparing/locales/en/chapter-04-tools-sandbox-and-exec-policy.md)
- [book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md](book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md)

</details>



## Purpose and Scope

This page covers Chapter 6 of the comparative analysis between Claude Code and Codex architectural patterns (`book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md:1-58]`). It examines how multi-agent delegation, task cleanup, timeout protocols, state handoff, and independent verification are implemented across both systems. The focus is on moving away from self-graded agent evaluations toward rigorous responsibility division, tool-mediated control flow, and persistent state auditing.

Sources: `[book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md:1-58]`, `[book2-comparing/appendix-a-source-map.md:109-113]()`

---

## Multi-Agent Delegation Architecture

In multi-agent architectures, the primary engineering challenge is responsibility partitioning rather than raw efficiency (`[book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md:3-6]()`). If a single execution loop generates tasks, executes them, verifies the outcome, and writes its own completion status, the system risks self-justification ("good job" loops). 

Claude Code separates exploration, execution, synthesis, and verification inside its runtime orchestration (`[book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md:7-10]()`), utilizing modules such as `src/utils/forkedAgent.ts` and `src/coordinator/coordinatorMode.ts` (`[book2-comparing/appendix-a-source-map.md:38-39]()`). Codex treats delegation as a first-class tool interface via `tools/src/agent_tool.rs` and `tools/src/lib.rs`, exposing explicit lifecycle tools (`[book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md:5-6]()`, `[book2-comparing/appendix-a-source-map.md:50,64]()`).

### Diagram: Agent Delegation and Tool Interfaces

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Coordinator Agent"] --> B["Explore & Delegate Task"]
        B --> C["Independent Verifier"]
    end

    subgraph "Code Entity Space"
        D["src/coordinator/coordinatorMode.ts"] --> E["src/utils/forkedAgent.ts"]
        F["tools/src/lib.rs"] --> G["tools/src/agent_tool.rs"]
        G --> H["spawn_agent / send_input / wait_agent / close_agent"]
    end

    A -.-> D
    B -.-> F
    C -.-> E
```

Sources: `[book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md:3-14]`, `[book2-comparing/appendix-a-source-map.md:38-39,50,64]`

---

## Protocol Operations and Lifecycle Management

Codex structures delegation into explicit tool schemas defined in `tools/src/agent_tool.rs` (`[book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md:11-14]()`). The lifecycle primitives consist of `spawn_agent`, `send_input`, `wait_agent`, and `close_agent` (`[book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md:26-32]()`).

### Protocol Primitives Skeleton

```rust
// Codified protocol skeleton (src: tools/src/agent_tool.rs)
let handle = spawn_agent(role, prompt, timeout, inherit_approval);
for msg in updates {
    send_input(handle, msg, interrupt); // interrupt: true = preempt, false = queue
}
let result = wait_agent(handle, timeout_range); // timeout ∈ [min, default, max]
close_agent(handle, cascade_true);             // closes open descendants
```

### Orphan and Timeout Failure Matrix

| Event Order | Pre-State | Trigger | Next Action | Threshold |
|---|---|---|---|---|
| Parent abort | Child in flight | `parent.abort` | Cascade abort to handle; write rollout event | — |
| `wait_agent` timeout | Child unreturned | `timeout ≥ max` | Close handle, return timeout result | `wait_agent.max` |
| `send_input(interrupt=true)` | Child queued | Preemption | Drop queue, inject new input | — |
| `close_agent` | Open descendants | Explicit close | Cascade-close all descendants | `cascade=true` |
| Child crash | — | Abnormal exit | Return error, keep thread record | — |
| Handle leak | Task ends without close | Finalize | Force close + evict | No dangling handles |

Sources: `[book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md:11-44]`

---

## Verification Discipline and State Handoff

Verification protocols degrade into ceremonial reviews when state handoff is weak (`[book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md:15-18]()`). If historical actions, modified files, and tool outputs reside only in an executing agent's volatile memory, verification lacks concrete artifacts. Claude Code maintains runtime visibility across tool results and recovery branches, whereas Codex uses explicit infrastructure such as `core/src/thread_manager.rs`, `core/src/rollout.rs`, and `core/src/state_db_bridge.rs` (`[book2-comparing/appendix-a-source-map.md:73-75]()`).

### Diagram: State Persistence and Verification Handoff

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Task Execution"] --> B["State Hand-off"]
        B --> C["Audit & Verification"]
    end

    subgraph "Code Entity Space"
        D["core/src/lib.rs"] --> E["core/src/thread_manager.rs"]
        E --> F["core/src/rollout.rs"]
        F --> G["core/src/state_db_bridge.rs"]
        G --> H["core/src/message_history.rs"]
    end

    A -.-> D
    B -.-> E
    C -.-> G
```

Sources: `[book2-comparing/locales/en/chapter-06-delegation-verification-and-state.md:15-22]`, `[book2-comparing/appendix-a-source-map.md:72-76]`

---

# Page: Convergence, Divergence and How to Choose or Build

# Convergence, Divergence and How to Choose or Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book2-comparing/_build/honkit/default/src/chapter-00-reading-map.md](book2-comparing/_build/honkit/default/src/chapter-00-reading-map.md)
- [book2-comparing/_build/honkit/default/src/chapter-07-convergence-and-divergence.md](book2-comparing/_build/honkit/default/src/chapter-07-convergence-and-divergence.md)
- [book2-comparing/_build/honkit/default/src/chapter-08-how-to-choose-or-build.md](book2-comparing/_build/honkit/default/src/chapter-08-how-to-choose-or-build.md)
- [book2-comparing/chapter-00-reading-map.md](book2-comparing/chapter-00-reading-map.md)
- [book2-comparing/chapter-08-how-to-choose-or-build.md](book2-comparing/chapter-08-how-to-choose-or-build.md)
- [book2-comparing/diagrams/diag-05-context-governance-three-paths.png](book2-comparing/diagrams/diag-05-context-governance-three-paths.png)
- [book2-comparing/diagrams/diag-05-context-governance-three-paths.puml](book2-comparing/diagrams/diag-05-context-governance-three-paths.puml)
- [book2-comparing/locales/en/chapter-00-reading-map.md](book2-comparing/locales/en/chapter-00-reading-map.md)
- [book2-comparing/locales/en/chapter-07-convergence-and-divergence.md](book2-comparing/locales/en/chapter-07-convergence-and-divergence.md)
- [book2-comparing/locales/en/chapter-08-how-to-choose-or-build.md](book2-comparing/locales/en/chapter-08-how-to-choose-or-build.md)

</details>



## Purpose and Scope
This page covers Chapters 7 and 8 of Book 2 (`book2-comparing/`), synthesizing the architectural convergence and divergence between Claude Code and Codex. It examines the fundamental trade-offs in harness engineering, details the three distinct context-governance paths (budgeted working memory, structured context units, and prompt stacking), provides team-shape diagnostics, and outlines staged builder checklists for teams starting from scratch, repairing unstable long sessions, or organizing scattered rule repositories.

Sources: `[book2-comparing/chapter-00-reading-map.md:1-15](), [book2-comparing/chapter-08-how-to-choose-or-build.md:1-10]()`

---

## 1. Convergence and Divergence Synthesis

When evaluating AI coding agents, both Claude Code and Codex arrive at the same fundamental destination (Convergence) while employing contrasting architectural skeletons (Divergence). 

### Where They Converge
Neither system treats the underlying model as a trusted executor. Both agree on core harness boundaries:
- `prompt` does not control everything; explicit runtime or structured layers are required.
- Tools must be constrained by execution policies, schemas, and approval gates.
- Long sessions require explicit state and context governance rather than infinite scrolling windows.
- Local rules (`CLAUDE.md`, system skills, instruction fragments) must be ingested by the system.
- Multi-agent orchestration requires rigid role partitioning and independent verification.

### Where They Diverge
- **Claude Code (Runtime Republic)**: Centers its order around the `queryLoop`, managing continuity, error recovery, compaction, and runtime interruptions dynamically within live sessions.
- **Codex (Constitutional Control Plane)**: Centers its order around explicit types, instruction fragments (`fragment.rs`), tool schemas (`additional_properties=false`), approval policies (`execpolicy`), and thread/rollout substrates (`thread.id`).

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A[""ModelUnreliability""] --> B[""HarnessControlPlane""]
  end

  subgraph "CodeEntitySpace"
    B --> C[""ClaudeCodeRuntime""]
    B --> D[""CodexControlPlane""]
    C --> E[""queryLoop()""]
    C --> F[""compact()""]
    D --> G[""fragment.rs""]
    D --> H[""execpolicy""]
  end

  classDef default fill:none,stroke:#1D1D1D,stroke-width:1px;
```
*Figure 1: Architectural mapping of convergence and divergence from natural language concepts to concrete code entities.*

Sources: `[book2-comparing/chapter-00-reading-map.md:16-55](), [book2-comparing/locales/en/chapter-07-convergence-and-divergence.md:3-56]()`

---

## 2. The Three Context-Governance Paths

A critical axis of comparison is how different systems manage context, token budgets, and working memory. Three distinct patterns emerge in the ecosystem:

1. **Budgeted Working Memory (Claude Code)**: Treats context as working memory governed by state triggers (`Healthy`, `Warning`, `Autocompact`, and reactive `Compact rebuild`).
2. **Structured Context Units (Codex)**: Treats context as modular entities where fragment registries (`AGENTS`, skills), typed policies, and thread substrates are explicitly mounted every turn.
3. **Prompt Stacking (OpenClaw / Naive Systems)**: Packs bootstrap files, workspace text, identities, and skill catalogs into the prompt container, relying on truncation and reactive recovery when overflow occurs.

```mermaid
graph TD
  subgraph "ClaudeCodePath"
    CC_H[""Healthy""] --> CC_W[""Warning""]
    CC_W --> CC_A[""Autocompact""]
    CC_A --> CC_C[""CompactRebuild""]
  end

  subgraph "CodexPath"
    CX_Frag[""FragmentRegistry""] --> CX_Sub[""ThreadRolloutState""]
    CX_Obj[""TypedPolicies""] --> CX_Sub
  end

  subgraph "OpenClawPath"
    OC_Boot[""BootstrapFiles""] --> OC_Skill[""InjectSkillCatalog""]
    OC_Skill --> OC_Big[""LargeCharBudget""]
    OC_Big --> OC_Rec[""TruncateAndRecover""]
  end

  classDef default fill:none,stroke:#1D1D1D,stroke-width:1px;
```
*Figure 2: Three Context-Governance Paths - Budget, Fragments, and Stacking.*

Sources: `[book2-comparing/chapter-08-how-to-choose-or-build.md:80-87](), [book2-comparing/diagrams/diag-05-context-governance-three-paths.puml:1-68]()`

---

## 3. Team-Shape Diagnostics and Architectural Fit

Engineering teams must diagnose their primary operational contradiction before building or refactoring a harness:

| Team Shape | Dominant Symptom | Recommended Learning Priority | Key Architectural Target |
| :--- | :--- | :--- | :--- |
| **Type 1: Prototype Exists** | Long sessions lose control, token blowups, orphan subagents | **Claude Code** | `queryLoop` heartbeat, state sets, memory/collapse/autocompact thresholds |
| **Type 2: Rules Multiply** | Scattered local rules, unclear permission boundaries, hidden approval logic | **Codex** | Instruction fragmentation (`fragment.rs`), tool schemas, `execpolicy`, `thread.id` |
| **Type 3: Starting from Scratch**| High risk of over-engineering or building a failed compromise | **Balanced** | Declare primary contradiction first, establish minimum permission model |

Sources: `[book2-comparing/chapter-08-how-to-choose-or-build.md:9-51](), [book2-comparing/locales/en/chapter-08-how-to-choose-or-build.md:9-51]()`

---

## 4. Staged Builder Checklists

To avoid the trap of feature checklists without architectural discipline, teams should follow staged builder checklists tailored to their team shape.

```markdown
# Type one: prototype exists, long sessions lose control (learn Claude Code first)
- [ ] Week 1: name the loop state set {messages, toolUseContext, compactTracking, turnCount}
- [ ] Week 1: every tool_use closed or synthetic-filled; abort path wired
- [ ] Week 2: context governance trio — memory / collapse / autocompact thresholds frozen in table
- [ ] Week 2: verification independent of implementation (verifier ≠ implementer)
- [ ] Week 3: subagent lifecycle SubagentStart/Stop observable
Gate: 24h continuous session without token breaker, orphan subagents, or tool_result leaks

# Type two: rules multiply, sources scattered, boundaries unclear (learn Codex first)
- [ ] Week 1: all instructions become fragments — marker, source, precedence all three declared
- [ ] Week 1: tools schema-typed with additional_properties=false
- [ ] Week 2: approval policy lifted into rules — deny/ask/allow independently evaluable
- [ ] Week 2: thread.id / rollout established; turn-level {approvalPolicy, sandboxMode} explicit
- [ ] Week 3: hooks split into pre/post/session_start/stop; skill assets installed by fingerprint
Gate: any rule change lands via PR diff alone, no runtime code edits required

# Type three: starting from scratch (pick one primary contradiction first)
- [ ] Week 1: declare primary contradiction — "model runs wild" or "team loses order"
- [ ] Week 1: define minimum permission model (deny/ask list for high-risk actions)
- [ ] Week 2: stand up skeleton on the primary side (loop OR fragment+thread, pick one)
- [ ] Week 3: bring the other side up to minimum-viable only (recovery path OR basic hooks)
- [ ] Week 4: land 1–2 skills/tools; prove the loop closes end to end
Gate: a new member can advance the checklist without verbal tutoring from the original author
```

Sources: `[book2-comparing/chapter-08-how-to-choose-or-build.md:52-78](), [book2-comparing/locales/en/chapter-08-how-to-choose-or-build.md:52-78]()`

---

## 5. Summary

The ultimate takeaway of harness engineering synthesis is encapsulated by the guiding principle:
> Learn Claude Code to master how a system survives and maintains stability in the live runtime environment; learn Codex to master how a system maintains lasting institutional order within an engineering organization.

Choosing a path requires identifying the system's primary contradiction rather than pursuing an idealized, feature-complete compromise.

Sources: `[book2-comparing/chapter-08-how-to-choose-or-build.md:98-108](), [book2-comparing/locales/en/chapter-08-how-to-choose-or-build.md:108]()`

---

# Page: Book 2 Appendices: Source Map and Checklists

# Book 2 Appendices: Source Map and Checklists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book2-comparing/appendix-a-source-map.md](book2-comparing/appendix-a-source-map.md)
- [book2-comparing/appendix-b-checklists.md](book2-comparing/appendix-b-checklists.md)
- [book2-comparing/diagrams/diag-06-codex-thread-state-detail.png](book2-comparing/diagrams/diag-06-codex-thread-state-detail.png)
- [book2-comparing/diagrams/diag-06-codex-thread-state-detail.puml](book2-comparing/diagrams/diag-06-codex-thread-state-detail.puml)
- [book2-comparing/locales/en/appendix-a-source-map.md](book2-comparing/locales/en/appendix-a-source-map.md)
- [book2-comparing/locales/en/appendix-b-checklists.md](book2-comparing/locales/en/appendix-b-checklists.md)

</details>



This page covers Appendix A and Appendix B of Book 2 (*Claude Code vs Codex Harness Philosophies*). It provides the complete source map linking comparative chapters to upstream codebase modules, alongside architectural invariant checklists, threshold constants, and deterministic event orderings.

---

## A.1 Source Map: Claude Code and Codex References

The comparative analysis across Book 2 relies on distinct modular touchpoints in both upstream architectures. The source map does not reproduce source text; rather, it identifies the minimum engineering reference points for each thematic module.

### Claude Code References
- **Control Plane & Prompts:** `src/constants/prompts.ts`, `src/utils/systemPrompt.ts`, `src/utils/claudemd.ts`, `src/memdir/memdir.ts` [book2-comparing/locales/en/appendix-a-source-map.md:15-18]()
- **Runtime Loop & Recovery:** `src/query.ts`, `src/QueryEngine.ts`, `src/services/compact/autoCompact.ts`, `src/services/compact/compact.ts` [book2-comparing/locales/en/appendix-a-source-map.md:22-25]()
- **Tools & Permissions:** `src/services/tools/toolOrchestration.ts`, `src/services/tools/toolExecution.ts`, `src/services/tools/StreamingToolExecutor.ts`, `src/hooks/useCanUseTool.tsx`, `src/tools/BashTool/prompt.ts`, `src/tools/BashTool/bashPermissions.ts` [book2-comparing/locales/en/appendix-a-source-map.md:29-34]()
- **Multi-Agent, Skills & Hooks:** `src/utils/forkedAgent.ts`, `src/coordinator/coordinatorMode.ts`, `src/tasks/LocalAgentTask/LocalAgentTask.tsx`, `src/tools/SkillTool/SkillTool.ts`, `src/tools/SkillTool/prompt.ts`, `src/utils/hooks/hooksConfigManager.ts` [book2-comparing/locales/en/appendix-a-source-map.md:38-43]()

### Codex References
- **Core Skeleton:** `core/src/lib.rs`, `tools/src/lib.rs`, `skills/src/lib.rs`, `hooks/src/lib.rs` [book2-comparing/locales/en/appendix-a-source-map.md:49-52]()
- **Instruction Fragments:** `instructions/src/lib.rs`, `instructions/src/fragment.rs`, `instructions/src/user_instructions.rs`, `docs/agents_md.md` [book2-comparing/locales/en/appendix-a-source-map.md:56-59]()
- **Tools & Execution Policy:** `tools/src/local_tool.rs`, `tools/src/agent_tool.rs`, `execpolicy/src/lib.rs`, `docs/execpolicy.md`, `docs/sandbox.md` [book2-comparing/locales/en/appendix-a-source-map.md:63-67]()
- **Threads & State:** `sdk/typescript/src/thread.ts`, `core/src/thread_manager.rs`, `core/src/rollout.rs`, `core/src/state_db_bridge.rs`, `core/src/message_history.rs` [book2-comparing/locales/en/appendix-a-source-map.md:71-76]()
- **Hook Engine:** `hooks/src/engine/mod.rs` [book2-comparing/locales/en/appendix-a-source-map.md:80-80]()

Sources: `book2-comparing/locales/en/appendix-a-source-map.md:1-117`

---

## A.2 Natural Language to Code Entity Mapping

To bridge conceptual design decisions with concrete implementation, the following diagram maps architectural concepts to their primary code symbols in both codebases.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        CP["Control Plane Assembly"]
        CONT["Continuity Sovereignty"]
        EXEC["Execution & Approval Policy"]
    end

    subgraph CodeSpace["Code Entity Space"]
        subgraph CC["Claude Code"]
            P["src/utils/systemPrompt.ts"]
            QE["src/QueryEngine.ts"]
            TO["src/services/tools/toolOrchestration.ts"]
        end

        subgraph CX["Codex"]
            FR["instructions/src/fragment.rs"]
            TM["core/src/thread_manager.rs"]
            EP["execpolicy/src/lib.rs"]
        end
    end

    CP --> P
    CP --> FR
    CONT --> QE
    CONT --> TM
    EXEC --> TO
    EXEC --> EP
```
Sources: `book2-comparing/locales/en/appendix-a-source-map.md:1-117`

---

## B.1 Invariant Checklists

Teams evaluating or building harnesses can use these assertion-based checklists to verify system integrity across five core dimensions [book2-comparing/locales/en/appendix-b-checklists.md:3-51]().

### Control-Plane Invariants
```python
assert every instruction has {source, type, precedence}        # fragments are identifiable
assert prompt separates control plane from output style        # tone ≠ order
assert local-rule scope (CLAUDE.md / AGENTS.md) explicitly labeled
assert team-rule changes land via diff                         # not oral agreement
```
Sources: `book2-comparing/locales/en/appendix-b-checklists.md:5-12`

### Continuity Invariants
```python
assert continuity sovereignty ∈ {main loop, thread+rollout+state}  # pick one explicitly
assert interrupt ⇒ tool_result closed (synthetic fallback counts)
assert long session has compact / truncation / recovery trio
assert thread.id / session indexing / persisted state = first-class concepts
```
Sources: `book2-comparing/locales/en/appendix-b-checklists.md:15-22`

### Tool and Approval Invariants
```python
assert tool = schema-typed interface, additional_properties=false
assert approval policy independently evaluable (not buried in code if/else)
assert high-risk tools (Bash etc) get dedicated governance       # not flat treatment
assert {workdir, network, sandbox, approval} explicitly expressible
```
Sources: `book2-comparing/locales/en/appendix-b-checklists.md:25-32`

### Local Governance Invariants
```python
assert local rules layerable by {directory, team, task type}
assert skill = reusable institutional slice, not long prompt    # has version / source
assert hooks attach to explicit lifecycle events (pre/post/session_start/stop)
assert {skill, rule, hook} carry {version, source, trigger boundary}
```
Sources: `book2-comparing/locales/en/appendix-b-checklists.md:35-42`

### Multi-Agent and Verification Invariants
```python
assert multi-agent's first purpose is responsibility split; parallelism is a bonus
assert independent verifier exists (verifier ≠ implementer)
assert delegation = explicit tool or explicit state event, not runtime magic
assert child-agent {failure, timeout, cancel} ⇒ named cleanup owner
```
Sources: `book2-comparing/locales/en/appendix-b-checklists.md:44-51`

---

## B.3 Codex Thread Turn Lifecycle and Record Fanout

The thread and state architecture of Codex manages turn lifecycles and record fanout across persistent stores.

```mermaid
@startuml
title "Codex Thread Turn Lifecycle And Record Fanout"

skinparam backgroundColor transparent
skinparam shadowing false
skinparam defaultFontName monospace

[*] --> Input

state "Input" as Input
state "Prepare" as Prepare
state "Thread" as Thread {
  state "approvalPolicy" as TP1
  state "sandboxMode" as TP2
  state "workingDirectory" as TP3
}

state "RunTurn" as Run
state "Events" as Events {
  state "thread.started" as Started
  state "item.completed" as Item
  state "turn.completed" as Turn
}

state "PersistentContinuity" as Persist {
  state "ThreadManager" as Manager
  state "RolloutRecorder" as Rollout
  state "state_db_bridge" as StateDb
  state "message_history" as History
}

Input --> Prepare
Prepare --> Thread : "build / reuse"
Thread --> Run : "turn begins"
Run --> Started
Run --> Item
Run --> Turn

Started --> Manager
Item --> Rollout
Item --> History
Turn --> StateDb
Manager --> Rollout

Run --> Thread : "next turn (same id)"
Turn --> [*]

@enduml
```
Sources: `book2-comparing/diagrams/diag-06-codex-thread-state-detail.puml:1-87`

---

## B.4 Thresholds and Event Orderings

### Architectural Thresholds

| Name | Value | Purpose | Source Reference |
|---|---|---|---|
| `MAX_ENTRYPOINT_LINES` | 200 | Entry file line cap | Book 1 ch5 / `memdir/memdir.ts` [book2-comparing/locales/en/appendix-b-checklists.md:91-91]() |
| `MAX_SECTION_LENGTH` | 2_000 | Session-memory per-section cap | `SessionMemory/prompts.ts` [book2-comparing/locales/en/appendix-b-checklists.md:92-92]() |
| `MAX_TOTAL_SESSION_MEMORY_TOKENS` | 12_000 | Session-memory total budget | `SessionMemory/prompts.ts` [book2-comparing/locales/en/appendix-b-checklists.md:93-93]() |
| `AUTOCOMPACT_BUFFER_TOKENS` | 13_000 | Autocompact warning buffer | `compact/autoCompact.ts` [book2-comparing/locales/en/appendix-b-checklists.md:94-94]() |
| `MAX_CONSECUTIVE_AUTOCOMPACT_FAILURES` | 3 | Breaker threshold | `compact/autoCompact.ts` [book2-comparing/locales/en/appendix-b-checklists.md:95-95]() |
| `yield_time_ms` | per-tool | Max ms a single exec may block | `local_tool.rs` [book2-comparing/locales/en/appendix-b-checklists.md:96-96]() |
| `wait_agent.timeout` | min/default/max | Child-agent wait window | `agent_tool.rs` [book2-comparing/locales/en/appendix-b-checklists.md:97-97]() |
| Bash subcommand cap | implicit | Max compound subcommands per call | `bashPermissions.ts` [book2-comparing/locales/en/appendix-b-checklists.md:98-98]() |

Sources: `book2-comparing/locales/en/appendix-b-checklists.md:87-99`

### Deterministic Event Orderings

1. **Session & Turn Flow:**
   `session_start` $\rightarrow$ `user_prompt_submit` $\rightarrow$ `pre_tool_use` $\rightarrow$ `tool exec` $\rightarrow$ `post_tool_use` $\rightarrow$ `stop` [book2-comparing/locales/en/appendix-b-checklists.md:102-102]()

2. **Agent Delegation Lifecycle:**
   `spawn_agent` $\rightarrow$ `send_input*` $\rightarrow$ `wait_agent` $\rightarrow$ `close_agent` (cascades to descendants) [book2-comparing/locales/en/appendix-b-checklists.md:103-103]()

3. **Compaction & Error Breaker Flow:**
   `PTL` $\rightarrow$ `collapse` $\rightarrow$ `reactive compact` $\rightarrow$ `if still PTL, surface error (no further loop)` [book2-comparing/locales/en/appendix-b-checklists.md:104-104]()

Sources: `book2-comparing/locales/en/appendix-b-checklists.md:100-105`

---

# Page: Build and Publishing Toolchain

# Build and Publishing Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/harness-book-best-practice/SKILL.md](.codex/skills/harness-book-best-practice/SKILL.md)
- [book1-claude-code/assets/cover-wxb-en.svg](book1-claude-code/assets/cover-wxb-en.svg)
- [book1-claude-code/assets/cover-wxb.svg](book1-claude-code/assets/cover-wxb.svg)
- [book1-claude-code/locales/en/book.json](book1-claude-code/locales/en/book.json)
- [book2-comparing/assets/cover-wxb-en.svg](book2-comparing/assets/cover-wxb-en.svg)
- [book2-comparing/locales/en/book.json](book2-comparing/locales/en/book.json)
- [tools/book-kit/book_meta.py](tools/book-kit/book_meta.py)
- [tools/book-kit/build_pages_site.py](tools/book-kit/build_pages_site.py)
- [tools/book-kit/export_book_pdf.py](tools/book-kit/export_book_pdf.py)

</details>



The build and publishing toolchain (`tools/book-kit/`) governs the entire lifecycle of `harness-books` [tools/book-kit/build_pages_site.py:1-2]. It handles configuration ingestion via `book.json` [tools/book-kit/book_meta.py:47-52], HTML staging and compilation via Honkit, LaTeX/Pandoc PDF exports [tools/book-kit/export_book_pdf.py:10-18], asset/diagram generation [.codex/skills/harness-book-best-practice/SKILL.md:42-55], and static site assembly for GitHub Pages [tools/book-kit/build_pages_site.py:1-2]. 

As a parent overview, this page summarizes the core subsystems. For detailed technical implementations, refer to the child pages linked below.

---

## 4.1. Book Metadata and Honkit Builds

The toolchain ingests book configuration using `book.json` schema files located at the root of each book directory and within localization subdirectories [tools/book-kit/book_meta.py:47-52]. The module `tools/book-kit/book_meta.py` provides foundational loading functions such as `load_meta()` and source path resolution via `resolve_source_dir()` [tools/book-kit/book_meta.py:31-52]. 

Honkit builds stage source files into isolated build directories (e.g., `_build/honkit/{default,en}/src`), resolve dynamic links, and process `SUMMARY.md` chapter flows.

For details, see [Book Metadata and Honkit Builds](#4.1).

Sources: `tools/book-kit/book_meta.py:31-52`, `book1-claude-code/locales/en/book.json:1-32` [.codex/skills/harness-book-best-practice/SKILL.md:21-30]()

---

## 4.2. PDF and Print Export Pipeline

Print and PDF deliverables (`*.pdf`, `*-print.html`) are compiled via `tools/book-kit/export_pdf.py` and `tools/book-kit/export_book_pdf.py` [tools/book-kit/export_book_pdf.py:10-18]. These scripts coordinate Pandoc and XeLaTeXing with dedicated font fallback logic, cover SVG-to-PDF conversion, PlantUML diagram regeneration, and Table of Contents pagination guards like `\tocchapterneedspace` to prevent orphan headings [tools/book-kit/export_book_pdf.py:165-182].

For details, see [PDF and Print Export Pipeline](#4.2).

Sources: `tools/book-kit/export_book_pdf.py:10-53`, `tools/book-kit/export_book_pdf.py:146-182`

---

## 4.3. Static Site Assembly for GitHub Pages

The script `tools/book-kit/build_pages_site.py` compiles a unified static site under `dist/` for GitHub Pages deployment [tools/book-kit/build_pages_site.py:1-20]. It manages bilingual locales (`zh-Hans` and `en`) [tools/book-kit/build_pages_site.py:25-28], injects book-switcher scripts, call-to-action (CTA) banners, chapter pagers, Open Graph metadata, JSON-LD structured data, auto-generated OG SVGs, `CNAME`, `robots.txt`, and XML sitemaps.

For details, see [Static Site Assembly for GitHub Pages](#4.3).

Sources: `tools/book-kit/build_pages_site.py:1-66`

---

## 4.4. Diagrams, Assets and Styles

All system and architectural diagrams maintain `.puml` source files under `diagrams/` as the single source of truth [.codex/skills/harness-book-best-practice/SKILL.md:42-55]. These compile to embedded `.png` artifacts via PlantUML. Book covers are authored as standalone vector graphics (`assets/cover-wxb.svg`, `cover-wxb-en.svg`) [book1-claude-code/assets/cover-wxb-en.svg:1-10], while Honkit stylesheets and CSS overrides ensure web and print consistency.

For details, see [Diagrams, Assets and Styles](#4.4).

Sources: `.codex/skills/harness-book-best-practice/SKILL.md:42-55`, `book1-claude-code/assets/cover-wxb-en.svg:1-10`

---

## 4.5. CI/CD and Localization Workflow

Continuous integration is driven via GitHub Actions workflows (`ci.yml`, `github-pages.yml`). The repository treats `zh-Hans` as the primary source of truth, synchronizing content against `locales/en` translations through strict directory alignment rules and validation checks.

For details, see [CI/CD and Localization Workflow](#4.5).

Sources: `.codex/skills/harness-book-best-practice/SKILL.md:1-8`

---

### Diagram: Toolchain Pipeline Execution Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Content & Configuration"]
        JSON[("book.json")]
        MD["Markdown Chapters"]
        PUML[".puml Sources"]
    end

    subgraph CodeEntitySpace["Python Build Toolkit: tools/book-kit/"]
        LoadMeta["book_meta.py: load_meta()"]
        BuildHonkit["build_honkit.py: stage & build"]
        ExportPDF["export_book_pdf.py: Pandoc+XeLaTeX"]
        BuildPages["build_pages_site.py: assembly"]
    end

    subgraph OutputArtifacts["Build Deliverables"]
        HTML["_build/honkit/"]
        PDF["exported/*.pdf"]
        DIST["dist/ (GitHub Pages)"]
    end

    JSON --> LoadMeta
    MD --> BuildHonkit
    PUML --> ExportPDF
    
    LoadMeta --> BuildHonkit
    BuildHonkit --> BuildPages
    ExportPDF --> PDF
    BuildHonkit --> HTML
    HTML --> BuildPages
    BuildPages --> DIST

    classDef default fill:#F2E9D9,stroke:#1D1D1D,stroke-width:1px,color:#161616;
```
Sources: `tools/book-kit/book_meta.py:47-52`, `tools/book-kit/export_book_pdf.py:10-18`, `tools/book-kit/build_pages_site.py:1-20`

---

### Diagram: Multi-Locale and Book Artifact Assembly

```mermaid
graph TD
    subgraph SourceBooks["Source Books"]
        B1["book1-claude-code/"]
        B2["book2-comparing/"]
    end

    subgraph Locales["Locale Targets"]
        ZH["zh-Hans (Default)"]
        EN["en (locales/en/)"]
    end

    subgraph Pipeline["Build Handlers"]
        Meta[("book_meta.py")]
        HTML_BUILD["Honkit HTML Engine"]
        PDF_BUILD["export_book_pdf.py"]
    end

    subgraph TargetArtifacts["Final Outputs"]
        SITE["dist/ (GitHub Pages)"]
        BOOK_PDF["exported/*.pdf"]
    end

    B1 --> Meta
    B2 --> Meta
    Meta --> ZH
    Meta --> EN
    
    ZH --> HTML_BUILD
    EN --> HTML_BUILD
    ZH --> PDF_BUILD
    EN --> PDF_BUILD

    HTML_BUILD --> SITE
    PDF_BUILD --> BOOK_PDF

    classDef default fill:#F2E9D9,stroke:#1D1D1D,stroke-width:1px,color:#161616;
```
Sources: `tools/book-kit/book_meta.py:31-52`, `tools/book-kit/export_book_pdf.py:10-35`, `tools/book-kit/build_pages_site.py:25-28`

---

# Page: Book Metadata and Honkit Builds

# Book Metadata and Honkit Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book1-claude-code/SUMMARY.md](book1-claude-code/SUMMARY.md)
- [book1-claude-code/_build/honkit/default/src/SUMMARY.md](book1-claude-code/_build/honkit/default/src/SUMMARY.md)
- [book1-claude-code/_build/honkit/en/src/SUMMARY.md](book1-claude-code/_build/honkit/en/src/SUMMARY.md)
- [book1-claude-code/_build/honkit/en/src/book.json](book1-claude-code/_build/honkit/en/src/book.json)
- [book1-claude-code/locales/en/README.md](book1-claude-code/locales/en/README.md)
- [book1-claude-code/locales/en/SUMMARY.md](book1-claude-code/locales/en/SUMMARY.md)
- [book1-claude-code/locales/en/book.json](book1-claude-code/locales/en/book.json)
- [book1-claude-code/locales/en/index.md](book1-claude-code/locales/en/index.md)
- [book2-comparing/locales/en/README.md](book2-comparing/locales/en/README.md)
- [book2-comparing/locales/en/book.json](book2-comparing/locales/en/book.json)
- [book2-comparing/locales/en/index.md](book2-comparing/locales/en/index.md)
- [tools/book-kit/book_meta.py](tools/book-kit/book_meta.py)
- [tools/book-kit/build_honkit.py](tools/book-kit/build_honkit.py)

</details>



## Purpose and Scope
This page details the metadata configuration, resolution logic, and Honkit build staging pipeline used within the `harness-books` build toolkit (`tools/book-kit/`). Specifically, it covers the schema definition in `book.json`, metadata loading functions in `tools/book-kit/book_meta.py`, source staging and asset symlinking in `tools/book-kit/build_honkit.py`, and how `SUMMARY.md` is parsed to determine chapter compilation order.

---

## 1. Book Metadata Schema (`book.json`)
Each book and locale variant defines its build behavior, title, outputs, and styling configuration through a `book.json` file. For instance, English editions reside under localized directories like `book1-claude-code/locales/en/book.json` [book1-claude-code/locales/en/book.json:1-32] and `book2-comparing/locales/en/book.json` [book2-comparing/locales/en/book.json:1-32].

The metadata schema controls:
- **Core Attributes**: `title`, `description`, `author`, `language`, and `root` directory [book1-claude-code/locales/en/book.json:1-6].
- **Styling and Plugins**: Configures website and PDF style sheets under `styles` (`styles/website.css`, `styles/pdf.css`) and Honkit plugins [book1-claude-code/locales/en/book.json:7-12].
- **Publishing Fields**: `readme_path` (defaulting to `index.md`), `release_date`, `draft_label`, `front_page_heading`, `cover_image`, and `cover_alt` [book1-claude-code/locales/en/book.json:13-18].
- **Output Paths**: Maps export targets such as `print_html`, `pdf`, `print_pdf`, and `book_pdf` under the `outputs` dictionary [book1-claude-code/locales/en/book.json:19-24].
- **PDF Options**: Document class configurations under the `pdf` block [book1-claude-code/locales/en/book.json:29-31].

Sources: [book1-claude-code/locales/en/book.json:1-32]

---

## 2. Metadata Loading and Path Resolution (`book_meta.py`)
The module `tools/book-kit/book_meta.py` provides foundational path resolution, metadata parsing, and document processing utilities.

### Core Functions
- `resolve_book_dir(raw_path)`: Resolves the target book root directory from command-line arguments or defaults to the current working directory [tools/book-kit/book_meta.py:25-28].
- `resolve_source_dir(book_dir, locale)`: Resolves to `book_dir/locales/{locale}` if a locale is specified and exists; otherwise, falls back to `book_dir` [tools/book-kit/book_meta.py:31-39].
- `resolve_build_dir(book_dir, locale)`: Determines the build output path (`_book` or `_book/{locale}`) [tools/book-kit/book_meta.py:41-45].
- `load_meta(book_dir, locale)`: Locates `book.json` in the resolved source directory, reads it, and returns the parsed dictionary via `json.loads` [tools/book-kit/book_meta.py:47-52]. If missing, it raises a `SystemExit` [tools/book-kit/book_meta.py:49-50].

```mermaid
graph TD
  A["CLI / Main Entry"] --> B["resolve_book_dir(raw_path)"]
  B --> C["resolve_source_dir(book_dir, locale)"]
  C --> D["load_meta(book_dir, locale)"]
  D --> E["book.json Parsed Dict"]
  C --> F["chapter_paths(source_dir)"]
  F --> G["SUMMARY.md Parsing"]

  sub5["Source Space"]
  C --- sub5
  sub6["Code Space"]
  D --- sub6
```
*Figure 1: Metadata resolution and loading data flow from Natural Language source paths to Python code entities.*

Sources: [tools/book-kit/book_meta.py:25-52], [tools/book-kit/book_meta.py:86-97]

---

## 3. Honkit Build Staging Pipeline (`build_honkit.py`)
Building a Honkit site with locale awareness is managed by `tools/book-kit/build_honkit.py`. It stages source files into an isolated temporary build directory before invoking Honkit.

### Staging and Symlinking
The `stage_source(book_dir, source_dir, locale)` function executes the following steps:
1. Cleans or creates the staging directory `_build/honkit/{locale or "default"}/src` [tools/book-kit/build_honkit.py:25-30].
2. Loads book metadata via `load_meta(book_dir, locale)` [tools/book-kit/build_honkit.py:32].
3. Collects required source files: all chapters extracted from `SUMMARY.md`, `SUMMARY.md` itself, the configured `readme_path`, `README.md` (if present), and `book.json` [tools/book-kit/build_honkit.py:33-38].
4. Copies selected markdown files into the staged source tree [tools/book-kit/build_honkit.py:40-46].
5. Creates symbolic links for shared assets (`assets`, `styles`, `diagrams`) pointing back to the book root directories [tools/book-kit/build_honkit.py:48-59].

```mermaid
graph TD
  A["build_honkit.py main()"] --> B["stage_source(book_dir, source_dir, locale)"]
  B --> C["load_meta() & chapter_paths()"]
  C --> D["Create _build/honkit/{locale}/src"]
  D --> E["Copy Markdown & SUMMARY.md"]
  E --> F["Symlink assets/, styles/, diagrams/"]
  F --> G["subprocess.run(npx honkit build)"]

  sub7["Staging Space"]
  D --- sub7
  sub8["Build Execution Space"]
  G --- sub8
```
*Figure 2: Honkit build staging and execution pipeline.*

Sources: [tools/book-kit/build_honkit.py:25-60], [tools/book-kit/build_honkit.py:114-118]

---

## 4. `SUMMARY.md` Parsing and Chapter Extraction
The build pipeline relies on `chapter_paths(source_dir)` defined in `book_meta.py` to discover chapters in order [tools/book-kit/book_meta.py:86-97]. 

### Parsing Mechanism
1. Verifies the existence of `SUMMARY.md` in the source directory [tools/book-kit/book_meta.py:87-89].
2. Iterates over each line of `SUMMARY.md` [tools/book-kit/book_meta.py:92].
3. Applies a regular expression (`LINK_RE = re.compile(r"\(([^)#]+\.md)\)")`) to capture markdown file targets [tools/book-kit/book_meta.py:10, 93-95].
4. Returns an ordered list of relative Markdown paths (e.g., `chapter-01-why-harness-engineering.md`) which dictate both staging inclusion and Honkit table of contents generation [tools/book-kit/book_meta.py:91-96].

Sources: [tools/book-kit/book_meta.py:10-17], [tools/book-kit/book_meta.py:86-97]

---

# Page: PDF and Print Export Pipeline

# PDF and Export Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/harness-book-best-practice/SKILL.md](.codex/skills/harness-book-best-practice/SKILL.md)
- [.codex/skills/harness-book-best-practice/references/harness-engineering-book-proposal.md](.codex/skills/harness-book-best-practice/references/harness-engineering-book-proposal.md)
- [tools/book-kit/build_print_html.py](tools/book-kit/build_print_html.py)
- [tools/book-kit/export_book_pdf.py](tools/book-kit/export_book_pdf.py)

</details>



## Purpose and Scope

This page documents the technical implementation of the PDF and print export pipeline located in `tools/book-kit/`. The pipeline converts markdown-based book chapters and PlantUML diagrams into publication-quality PDF outputs using Pandoc and XeLaTeX, as well as a standalone print-optimized HTML artifact (`*-print.html`). 

The core modules responsible for this transformation are `export_book_pdf.py` [tools/book-kit/export_book_pdf.py:1-344] (with its wrapper `export_pdf.py`), `build_pandoc_book.py` [tools/book-kit/export_book_pdf.py:17](), and `build_print_html.py` [tools/book-kit/build_print_html.py:1-322].

---

## 1. PDF Export Architecture and Entry Points

The PDF export workflow is invoked via command-line arguments handled in `parse_args()` [tools/book-kit/export_book_pdf.py:34-53]. It supports targeting specific book directories, selecting locales (e.g., `en` or `zh-Hans`), cleaning build caches, regenerating PlantUML diagrams, and setting a `--draft` flag for release metadata injection [tools/book-kit/export_book_pdf.py:34-53].

Before invoking Pandoc and XeLaTeX, the script purges stale build artifacts using `clean_book_outputs()` [tools/book-kit/export_book_pdf.py:65-71] and optionally regenerates vector-rendered PNG diagrams from `.puml` sources via `regenerate_diagrams()` [tools/book-kit/export_book_pdf.py:73-87].

### Diagram: PDF Export Execution Flow

```mermaid
graph TD
    CLI["CLIArgumentInput (export_book_pdf.py)"] -->|Calls| ParseArgs["parse_args(argv)"]
    ParseArgs -->|Checks --clean| Clean["clean_book_outputs(book_dir, meta)"]
    ParseArgs -->|Checks --clean-generated| Regen["regenerate_diagrams(book_dir)"]
    Regen -->|Invokes PlantUML| PlantUML["plantuml -tpng diagrams/*.puml"]
    Clean -->|Executes| Build["build_book() (build_pandoc_book.py)"]
    Regen -->|Executes| Build
    Build -->|Generates LaTeX/PDF| XeLaTeX["Pandoc + XeLaTeX Engine"]
```
*Sources: `tools/book-kit/export_book_pdf.py:20-87`, `.codex/skills/harness-book-best-practice/SKILL.md:21-28`*

---

## 2. LaTeX Header Generation and TOC Pagination Guards

To ensure professional book typography, `export_book_pdf.py` injects custom LaTeX code headers via `render_header()` [tools/book-kit/export_book_pdf.py:146-182] and constructs specialized title pages via `render_title_page()` [tools/book-kit/export_book_pdf.py:89-143].

### Font Selection Stack
Fonts are chosen dynamically based on the target language and host platform (`sys.platform`), separating Chinese CJK font profiles from Western serif options:
* **Chinese (`zh`)**: Uses `Songti SC` (macOS) or `Noto Serif CJK SC` (Linux) with `Menlo` or `Noto Sans Mono` [tools/book-kit/export_book_pdf.py:24-31].
* **Western**: Uses `Palatino` (macOS) or `TeX Gyre Pagella` (Linux) [tools/book-kit/export_book_pdf.py:29-31].

### Table of Contents (TOC) Pagination Guards
Pandoc's default LaTeX template can suffer from poor page breaks and TOC entry collisions. `render_header()` patches these issues directly in the generated LaTeX preamble:
* **Pnumwidth & Tocrmarg Adjustments**: Widens the reserved page-number box (`\@pnumwidth` and `\@tocrmarg`) to prevent long section titles from colliding with dot leaders and page numbers [tools/book-kit/export_book_pdf.py:157-161].
* **Vertical Space Guards**: Defines custom macros `\tocchapterneedspace` and `\tocsectionneedspace` to measure remaining vertical page goal space (`\pagegoal` versus `\pagetotal`) and force a page break (`\newpage`) if less than $6\times$ baseline skip remains [tools/book-kit/export_book_pdf.py:163-181].
* **Paragraph Spacing**: Disables the external `parskip` package, which conflicts with `ctexbook`-based TOC layouts, and sets explicit paragraph indents and skips [tools/book-kit/export_book_pdf.py:151-155].

### Sources
* `tools/book-kit/export_book_pdf.py:24-182`

---

## 3. Print HTML Generation Pipeline (`build_print_html.py`)

In addition to PDF exports, the pipeline builds a single-file print-optimized HTML document (`*-print.html`) via `build_print_html.py` [tools/book-kit/build_print_html.py:1-322]. This process aggregates all Honkit-rendered HTML chapters into a continuous document.

### Processing Steps in `build_html()`
1. **Chapter Discovery & Parsing**: Iterates through chapter paths defined in `chapter_paths(source_dir)` [tools/book-kit/build_print_html.py:138]. For each chapter, `load_page()` parses the Honkit output HTML, extracting the page title from `gitbook.page.hasChanged` metadata and isolating the main content block via `SECTION_RE` [tools/book-kit/build_print_html.py:42-57].
2. **Anchor Mapping**: Generates deterministic article anchors using `anchor_for_md_path()` [tools/book-kit/build_print_html.py:64-69] to map relative `.html` links to internal `#article-n-stem` bookmarks.
3. **URL Rebasing & Rewriting**: `rewrite_section_html()` and `rebase_local_url()` adjust relative image sources and hyperlinks so they resolve correctly relative to the exported print HTML file's parent directory [tools/book-kit/build_print_html.py:75-120].
4. **Metadata & Font Stack Injection**: Injects release metadata items (`release_display_items`) and applies the print font stack via `default_print_font_stack()` [tools/book-kit/build_print_html.py:123-137].

### Diagram: Print HTML Compilation Flow

```mermaid
graph TD
    Entry["build_html(book_dir, meta, source_dir, book_output_dir)"] -->|Fetches Chapters| ChapPaths["chapter_paths(source_dir)"]
    ChapPaths -->|Iterates| LoadPage["load_page(book_output_dir, md_path)"]
    LoadPage -->|Extracts HTML section| SecMatch["SECTION_RE & PAGE_RE match"]
    SecMatch -->|Rewrites URLs| Rewrite["rewrite_section_html()"]
    Rewrite -->|Rebases paths| Rebase["rebase_local_url()"]
    Rewrite -->|Maps anchors| Anchors["anchor_for_md_path()"]
    Rewrite -->|Appends article blocks| Assemble["Assembles HTML String with print_font_stack"]
    Assemble -->|Outputs| PrintHTML["exported/*-print.html"]
```
*Sources: `tools/book-kit/build_print_html.py:42-187`, `tools/book-kit/book_meta.py`*

---

## Summary of Shared Build Rules

To maintain consistency across book exports, pipeline scripts follow strict governance rules defined in `.codex/skills/harness-book-best-practice/SKILL.md`:
* **Separation of Source and Output**: Source assets (covers, SVGs) reside in `assets/`, PlantUML sources and cached PNGs reside in `diagrams/`, and final deliverables (`.pdf`, `*-print.html`) are isolated in `exported/` [/.codex/skills/harness-book-best-practice/SKILL.md:42-51].
* **Metadata Reproducibility**: Release dates and revisions are loaded via `book_meta.py` and rendered through shared templates rather than hardcoded into manuscript source files [/.codex/skills/harness-book-best-practice/SKILL.md:31-41].

---

# Page: Static Site Assembly for GitHub Pages

# Static Site Assembly for GitHub Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/github-pages.yml](.github/workflows/github-pages.yml)
- [README.md](README.md)
- [assets/agentway-logo.svg](assets/agentway-logo.svg)
- [book1-claude-code/assets/cover-wxb-en.svg](book1-claude-code/assets/cover-wxb-en.svg)
- [book1-claude-code/assets/cover-wxb.svg](book1-claude-code/assets/cover-wxb.svg)
- [book2-comparing/assets/cover-wxb-en.svg](book2-comparing/assets/cover-wxb-en.svg)
- [tools/book-kit/build_pages_site.py](tools/book-kit/build_pages_site.py)

</details>



## Purpose and Scope

This page documents the implementation of `tools/book-kit/build_pages_site.py`, the core static site assembly script for the `harness-books` repository [tools/book-kit/build_pages_site.py:1-3](). The script transforms raw Honkit-generated HTML output from individual book builds into a unified, bilingual GitHub Pages distribution located in `dist/`. Its responsibilities include multi-locale organization (`zh-Hans` and `en`), injecting interactive UI components (book switcher, call-to-action boxes, and navigation pagers), generating Open Graph and JSON-LD metadata, dynamically rendering Open Graph preview SVGs, and producing infrastructure files like `CNAME`, `robots.txt`, and `sitemap.xml`.

Sources: `tools/book-kit/build_pages_site.py:1-3`

---

## 1. Locale Handling and Directory Structuring

The site assembly engine manages two primary locales: Simplified Chinese (`zh-Hans`), which serves as the default root experience, and English (`en`), which resides under the `en/` path prefix [tools/book-kit/build_pages_site.py:25-28](). 

The script inspects built outputs from both `book1-claude-code` and `book2-comparing`, mapping them into a unified directory tree under `dist/`. Locale configurations—including localized labels, ARIA attributes, footer notes, and SEO text snippets—are defined in `locale_config(locale: str)` [tools/book-kit/build_pages_site.py:32-100](). Detection of the active locale from file paths is performed by `detect_locale_from_path(path: str)` [tools/book-kit/build_pages_site.py:123-128](), while target path resolution is handled by `localized_book_target()` [tools/book-kit/build_pages_site.py:130-136]().

```mermaid
graph TD
    sub5[""Natural Language Space: Locale & Directory Resolution""]
    A[""Raw Honkit Build Output""] --> B[""detect_locale_from_path()""]
    B --> C{""Locale Match""}
    C -->|""English""| D[""Prefix with /en/ [tools/book-kit/build_pages_site.py:125-126]()""]
    C -->|""Chinese""| E[""Root Deployment [tools/book-kit/build_pages_site.py:127-127]()""]
    D --> F[""localized_book_target() [tools/book-kit/build_pages_site.py:130-136]()""]
    E --> F
    F --> G[""Unified dist/ Tree Structure""]
```
Sources: `tools/book-kit/build_pages_site.py:25-136`

---

## 2. UI Enhancements: Switcher, CTA, and Pager Injection

To provide a seamless reading experience across books and languages, `build_pages_site.py` modifies HTML pages post-Honkit build. It injects script blocks and DOM elements for:
* **Locale Switcher & Book Switcher**: Allows readers to toggle between Chinese and English editions, and jump between Book 1 and Book 2 [tools/book-kit/build_pages_site.py:139-141]() via `LOCALE_SWITCH_SCRIPT`.
* **Call-to-Action (CTA) Boxes**: Injects contextual promotional and architectural notices pointing readers to the AgentWay practice platform [tools/book-kit/build_pages_site.py:43-47]() depending on whether they are reading Book 1 or Book 2.
* **Navigation Pagers**: Inserts previous/next chapter buttons with localized labels (`prev_label`, `next_label`) [tools/book-kit/build_pages_site.py:41-42]() for linear reading paths.

```mermaid
graph TD
    sub6[""Code Entity Space: HTML Chrome Injection Pipeline""]
    H1[""HTML Source File""] --> H2[""process_html_file()""]
    H2 --> H3[""inject_locale_switcher() [tools/book-kit/build_pages_site.py]""]
    H3 --> H4[""inject_cta_box() [tools/book-kit/build_pages_site.py]""]
    H4 --> H5[""inject_pager_labels() [tools/book-kit/build_pages_site.py]""]
    H5 --> H6[""Fully Assembled HTML Page""]
```
Sources: `tools/book-kit/build_pages_site.py:32-141`

---

## 3. Metadata Generation: Open Graph, JSON-LD, and OG SVG

For social sharing and search engine optimization, the assembler generates rich metadata for every HTML page:
* **Open Graph Tags**: Injected `og:title`, `og:description`, `og:url`, `og:image`, and `og:type` attributes.
* **JSON-LD Structured Data**: Inserts schema.org JSON-LD blocks describing book metadata, author information, and publishing organization.
* **OG SVG Generation**: Dynamically generates Open Graph preview cards as SVG images (`og` directory) [tools/book-kit/build_pages_site.py:21]() using cover parameters and localized subtitles.

Sources: `tools/book-kit/build_pages_site.py:15-24`

---

## 4. Site Infrastructure Assets: CNAME, robots.txt, and Sitemap

To complete the GitHub Pages deployment package, the build script generates three critical infrastructure files directly inside the root of the `dist/` directory:
* **`CNAME`**: Contains the custom domain (`harness-books.agentway.dev`) to configure custom domain resolution on GitHub Pages [tools/book-kit/build_pages_site.py:23]().
* **`robots.txt`**: Directs web crawlers and search engine indexers across all localized paths.
* **`sitemap.xml`**: Indexes all generated HTML pages across both `zh-Hans` and `en` locales, establishing canonical links and update frequencies.

Sources: `tools/book-kit/build_pages_site.py:18-24`

---

## 5. Build Pipeline Integration

The static site assembly script is orchestrated via GitHub Actions workflow definitions in `.github/workflows/github-pages.yml` [__github/workflows/github-pages.yml:81-86]() and executed locally during release engineering. The workflow checks out the repository, installs Python and Node.js dependencies, builds Honkit static sites for both books in both locales, compiles print HTML versions, exports PDFs, and finally invokes `python3 tools/book-kit/build_pages_site.py` to assemble the final `dist/` artifact [__github/workflows/github-pages.yml:81-86]().

```mermaid
graph TD
    sub7[""Pipeline Integration Space""]
    W1[""github-pages.yml Trigger [__github/workflows/github-pages.yml:3-8]()""] --> W2[""build_honkit.py [__github/workflows/github-pages.yml:53-62]()""]
    W2 --> W3[""build_print_html.py [__github/workflows/github-pages.yml:63-69]()""]
    W3 --> W4[""export_pdf.py [__github/workflows/github-pages.yml:70-80]()""]
    W4 --> W5[""build_pages_site.py [__github/workflows/github-pages.yml:81-85]()""]
    W5 --> W6[""upload-pages-artifact [__github/workflows/github-pages.yml:98-102]()""]
```
Sources: `tools/book-kit/build_pages_site.py:1-3`, `.github/workflows/github-pages.yml:1-106`

---

# Page: Diagrams, Assets and Styles

# Diagrams, Assets and Styles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book1-claude-code/diagrams/diag-01-claude-code-control-plane.png](book1-claude-code/diagrams/diag-01-claude-code-control-plane.png)
- [book1-claude-code/diagrams/diag-01-claude-code-control-plane.puml](book1-claude-code/diagrams/diag-01-claude-code-control-plane.puml)
- [book2-comparing/diagrams/diag-03-tool-governance-comparison.png](book2-comparing/diagrams/diag-03-tool-governance-comparison.png)
- [book2-comparing/diagrams/diag-03-tool-governance-comparison.puml](book2-comparing/diagrams/diag-03-tool-governance-comparison.puml)
- [book2-comparing/diagrams/diag-04-local-governance-comparison.png](book2-comparing/diagrams/diag-04-local-governance-comparison.png)
- [book2-comparing/diagrams/diag-04-local-governance-comparison.puml](book2-comparing/diagrams/diag-04-local-governance-comparison.puml)

</details>



## Purpose and Scope
This section details the architecture and asset management workflows for visual diagrams, graphical assets, and styling overrides within the `harness-books` repository. The build toolchain treats PlantUML (`.puml`) source files as the canonical source of truth for architectural figures, automatically regenerating PNG and PDF outputs during export pipelines. Additionally, this page covers vector cover assets, static resource organization, and Honkit CSS style overrides that control the visual presentation of both books across web and print outputs.

Sources: `[book1-claude-code/diagrams/diag-01-claude-code-control-plane.puml:1-70]`, `[book2-comparing/diagrams/diag-03-tool-governance-comparison.puml:1-82]`, `[book2-comparing/diagrams/diag-04-local-governance-comparison.puml:1-77]()`

---

## PlantUML Sources as the Source of Truth
The repository maintains all architectural, control-plane, and state-machine diagrams as plain-text PlantUML scripts located in designated `diagrams/` subdirectories within each book (`book1-claude-code/diagrams/` and `book2-comparing/diagrams/`). 

Maintaining `.puml` files as the source of truth provides several engineering advantages:
- **Version Control Transparency:** Diffs on architecture, control loops, and state machines are readable line-by-line in git history.
- **Deterministic Rendering:** The PDF export pipeline (`export_pdf.py`) and documentation builders invoke PlantUML to regenerate rasterized and vector artifacts on-demand, preventing drift between diagrams and code realities.
- **Unified Styling:** Skinparams are standardized across `.puml` files to enforce consistent typographic hierarchies (using Georgia fonts, standardized font sizes, and monochromatic or restrained color themes).

For example, the tool governance and control-plane diagrams are defined canonically in their respective `.puml` files:
- Control plane structures: `[book1-claude-code/diagrams/diag-01-claude-code-control-plane.puml:1-69]()`
- Tool governance comparisons: `[book2-comparing/diagrams/diag-03-tool-governance-comparison.puml:1-81]()`
- Local governance lifecycles: `[book2-comparing/diagrams/diag-04-local-governance-comparison.puml:1-77]()`

Sources: `[book1-claude-code/diagrams/diag-01-claude-code-control-plane.puml:1-70]`, `[book2-comparing/diagrams/diag-03-tool-governance-comparison.puml:1-82]`, `[book2-comparing/diagrams/diag-04-local-governance-comparison.puml:1-77]()`

---

## Diagram-to-Code Entity Space Bridge: Architecture Compilation
This diagram bridges natural language architecture descriptions to the concrete build scripts and asset paths responsible for transforming `.puml` sources into rendered formats.

```mermaid
graph TD
    PumlSource[""diag-*.puml sources""] --> ExportScript[""export_pdf.py / export_book_pdf.py""]
    ExportScript --> PlantUMLCompiler[""PlantUML CLI / Renderer""]
    PlantUMLCompiler --> GeneratedPng[""Generated .png Assets""]
    GeneratedPng --> PandocBuild[""build_pandoc_book.py / Pandoc+XeLaTeX""]
    PandocBuild --> FinalPdf[""Exported PDF Artifacts""]

    subgraph "Natural Language & Architecture Space"
      PumlSource
    end

    subgraph "Code Entity Space"
      ExportScript
      PlantUMLCompiler
      GeneratedPng
      PandocBuild
      FinalPdf
    end
```
Sources: `[book1-claude-code/diagrams/diag-01-claude-code-control-plane.puml:1-70]`, `[book2-comparing/diagrams/diag-03-tool-governance-comparison.puml:1-81]()`

---

## Generated PNGs, Assets and Cover SVGs
Alongside raw PlantUML definitions, the build pipelines manage static assets such as chapter illustrations, icons, and book covers:
- **Generated PNGs:** Compiled from `.puml` files during documentation builds. These are stored alongside their source files so that static site generators (Honkit) can reference them via standard Markdown image syntax (`![Description](diagrams/diag-name.png)`).
- **Cover SVGs:** High-resolution vector graphics used for PDF covers and web landing headers. Scalable vector graphics ensure sharp typography and clean geometry whether rendered on high-DPI displays or compiled into print-resolution PDFs via XeLaTeX and Pandoc.
- **Asset Organization:** Static assets are staged into `_build/honkit/` directories by build scripts to ensure relative paths resolve correctly during site generation.

Sources: `[book2-comparing/diagrams/diag-04-local-governance-comparison.puml:1-77]()`

---

## Honkit Style Overrides and CSS Injection
Honkit documentation themes are customized using project-specific style overrides. These CSS rules ensure that long-form technical prose, code blocks, tables, and callout notes match the typography and layout standards of professional technical publishing.

Key styling aspects handled via overrides include:
- **Typography:** Enforcing readable serif/sans-serif font stacks aligned with book configuration schemas (`book.json`).
- **Code Block Wrapping:** Constraining long command lines and source snippets within code boxes to prevent horizontal overflow in both web views and PDF exports.
- **Callout Styling:** Customizing borders, padding, and background tones for warnings, tips, and architectural notes.

Sources: `[book1-claude-code/diagrams/diag-01-claude-code-control-plane.puml:1-69]()`

---

## Style-to-Code Entity Space Bridge: Theme Pipeline
This diagram illustrates how style definitions and configuration files flow into the Honkit staging and build processes.

```mermaid
graph TD
    BookJson[""book.json / locales metadata""] --> BuildHonkit[""build_honkit.py""]
    StyleOverrides[""Honkit CSS Style Overrides""] --> StagingDir[""/_build/honkit/{default,en}/src/""]
    BuildHonkit --> StagingDir
    StagingDir --> HonkitCompiler[""Honkit Site Builder""]
    HonkitCompiler --> HtmlOutput[""Static HTML / Assets Output""]

    subgraph "Configuration & Style Space"
      BookJson
      StyleOverrides
    end

    subgraph "Code Entity Space"
      BuildHonkit
      StagingDir
      HonkitCompiler
      HtmlOutput
    end
```
Sources: `[book2-comparing/diagrams/diag-03-tool-governance-comparison.puml:1-82]`, `[book2-comparing/diagrams/diag-04-local-governance-comparison.puml:1-77]()`

---

# Page: CI/CD and Localization Workflow

# CI/CD and Localization Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/github-pages.yml](.github/workflows/github-pages.yml)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/agentway-logo.svg](assets/agentway-logo.svg)
- [book1-claude-code/_build/honkit/default/src/README.md](book1-claude-code/_build/honkit/default/src/README.md)
- [book1-claude-code/_build/honkit/default/src/appendix-a-checklists.md](book1-claude-code/_build/honkit/default/src/appendix-a-checklists.md)
- [book1-claude-code/_build/honkit/default/src/appendix-b-diagram-notes.md](book1-claude-code/_build/honkit/default/src/appendix-b-diagram-notes.md)
- [book1-claude-code/_build/honkit/default/src/appendix-c-source-map.md](book1-claude-code/_build/honkit/default/src/appendix-c-source-map.md)
- [book1-claude-code/_build/honkit/default/src/book.json](book1-claude-code/_build/honkit/default/src/book.json)
- [book2-comparing/_build/honkit/en/src/SUMMARY.md](book2-comparing/_build/honkit/en/src/SUMMARY.md)
- [book2-comparing/_build/honkit/en/src/chapter-00-reading-map.md](book2-comparing/_build/honkit/en/src/chapter-00-reading-map.md)
- [book2-comparing/_build/honkit/en/src/chapter-07-convergence-and-divergence.md](book2-comparing/_build/honkit/en/src/chapter-07-convergence-and-divergence.md)
- [book2-comparing/_build/honkit/en/src/chapter-08-how-to-choose-or-build.md](book2-comparing/_build/honkit/en/src/chapter-08-how-to-choose-or-build.md)
- [book2-comparing/locales/en/SUMMARY.md](book2-comparing/locales/en/SUMMARY.md)

</details>



## Purpose and Scope

This page documents the continuous integration, continuous deployment, and localization synchronization architecture of the `harness-books` repository. The workflow automates the translation pipeline, asset staging, static site generation via Honkit, print HTML layout, XeLaTeX PDF exports, and multi-locale verification for both books (`book1-claude-code` and `book2-comparing`). All automation is orchestrated via GitHub Actions (`ci.yml` and `github-pages.yml`) interacting with the Python build toolchain in `tools/book-kit/`.

Sources: [.github/workflows/ci.yml:1-87](), [.github/workflows/github-pages.yml:1-105]()

---

## GitHub Actions CI Pipeline (`ci.yml`)

The Continuous Integration pipeline (`.github/workflows/ci.yml`) executes on every pull request and push to the `main` branch. It runs on `ubuntu-latest` and validates that all bilingual components, static sites, print layouts, and PDF exports compile successfully without broken outputs or link regressions.

### Pipeline Execution Steps

1. **Environment Provisioning**: Checks out the repository (`actions/checkout@v4`) [.github/workflows/ci.yml:16-17](), configures Node.js 20 (`actions/setup-node@v4`) [.github/workflows/ci.yml:19-22](), and Python 3.11 (`actions/setup-python@v5`) [.github/workflows/ci.yml:24-27]().
2. **System Dependency Installation**: Installs document compilation and export dependencies via `apt-get`, including `pandoc`, `librsvg2-bin`, `fonts-noto-cjk`, `fonts-noto-core`, `texlive-latex-extra`, `texlive-xetex`, and `texlive-lang-chinese` [.github/workflows/ci.yml:29-40]().
3. **Honkit Site Compilation**: Invokes `tools/book-kit/build_honkit.py` for both books across default (`zh-Hans`) and English (`--locale en`) targets [.github/workflows/ci.yml:41-47]().
4. **Print HTML & PDF Export**: Generates print-ready HTML layouts and executes `tools/book-kit/export_pdf.py` with custom CJK font environment variables (`PDF_MAINFONT: Noto Serif CJK SC`) [.github/workflows/ci.yml:48-65]().
5. **Site Assembly & Verification**: Runs `tools/book-kit/build_pages_site.py` to assemble the unified Pages artifact, followed by strict assertions (`test -f`) validating all HTML and PDF outputs [.github/workflows/ci.yml:66-87]().

```mermaid
graph TD
  Trigger["Pull Request / Push to main"] --> Checkout["actions/checkout@v4"]
  Checkout --> Setup["Setup Node.js 20 & Python 3.11"]
  Setup --> Apt["Install apt dependencies (Pandoc, XeLaTeX, Noto Fonts)"]
  Apt --> Honkit["python3 tools/book-kit/build_honkit.py (Default & --locale en)"]
  Honkit --> PrintHTML["python3 tools/book-kit/build_print_html.py"]
  PrintHTML --> ExportPDF["python3 tools/book-kit/export_pdf.py"]
  ExportPDF --> Assembly["python3 tools/book-kit/build_pages_site.py"]
  Assembly --> Verify["test -f Assertions on HTML & PDF Payloads"]

  subgraph "Code Entity Space"
    Honkit
    PrintHTML
    ExportPDF
    Assembly
  end

  Sources: [.github/workflows/ci.yml:1-87]()
```

Sources: [.github/workflows/ci.yml:1-87]()

---

## GitHub Pages Deployment Pipeline (`github-pages.yml`)

The deployment workflow (`.github/workflows/github-pages.yml`) triggers exclusively on pushes to the `main` branch or manual `workflow_dispatch` dispatches. It manages publishing permissions and coordinates with GitHub Pages infrastructure.

### Deployment Permissions and Concurrency

* **Permissions**: Configures restricted read permissions for contents, with write permissions granted specifically to `pages` and `id-token` [.github/workflows/github-pages.yml:9-13]().
* **Concurrency**: Grouped under `github-pages` with `cancel-in-progress: true` to prevent stale builds from colliding during rapid sequential merges [.github/workflows/github-pages.yml:14-17]().

### Artifact Upload and Release Flow

1. Executes identical build, print HTML, and PDF export phases as the CI pipeline [.github/workflows/github-pages.yml:38-80]().
2. Assembles the unified static payload into `dist/` with custom domain mapping (`harness-books.agentway.dev`) [.github/workflows/github-pages.yml:81-86]().
3. Uploads the `dist/` directory via `actions/upload-pages-artifact@v3` [.github/workflows/ci.yml:87](), then deploys via `actions/deploy-pages@v4` [.github/workflows/ci.yml:87]().

```mermaid
graph TD
  PushMain["Push to main / Dispatch"] --> Perms["Configure GitHub Pages Permissions"]
  Perms --> BuildPages["Build Honkit + Print HTML + Export PDF"]
  BuildPages --> SiteAssembly["python3 tools/book-kit/build_pages_site.py"]
  SiteAssembly --> Artifact["actions/upload-pages-artifact@v3 (dist/)"]
  Artifact --> Deploy["actions/deploy-pages@v4"]

  subgraph "Code Entity Space"
    SiteAssembly
    Artifact
    Deploy
  end

  Sources: [.github/workflows/github-pages.yml:1-105]()
```

Sources: [.github/workflows/github-pages.yml:1-105]()

---

## Localization Architecture and Synchronization Workflow

The repository maintains a bilingual publishing structure where `zh-Hans` serves as the upstream source of truth, and English translations reside under dedicated locale directories (`locales/en`).

### Directory Staging and Translation Layout

| Book Directory | Source (`zh-Hans`) Path | Translated (`en`) Path | Build Staging Destination |
| :--- | :--- | :--- | :--- |
| `book1-claude-code/` | `book1-claude-code/*.md` | `book1-claude-code/locales/en/*.md` | `_build/honkit/default/src` / `_build/honkit/en/src` |
| `book2-comparing/` | `book2-comparing/*.md` | `book2-comparing/locales/en/*.md` | `_build/honkit/default/src` / `_build/honkit/en/src` |

### Locale Synchronization Rules

1. **Source Integrity**: Chapter filenames and `SUMMARY.md` structure must remain isomorphic between `zh-Hans` and `locales/en`.
2. **Build Isolation**: `build_honkit.py` dynamically selects the source tree based on the `--locale en` flag, merging metadata from `book.json` with locale-specific overrides.
3. **Asset Sharing**: Diagrams (`diagrams/`), covers (`assets/`), and styling overrides are shared across locales to prevent drift in visual figures.

```mermaid
graph TD
  SourceZh["zh-Hans Markdown Sources (Root)"] --> StagingDefault["tools/book-kit/build_honkit.py -> Staging (_build/honkit/default)"]
  SourceEn["English Markdown Sources (locales/en/)"] --> StagingEn["tools/book-kit/build_honkit.py --locale en -> Staging (_build/honkit/en)"]
  StagingDefault --> HonkitDefault["Honkit Default Compiler"]
  StagingEn --> HonkitEn["Honkit English Compiler"]
  HonkitDefault --> FinalDist["tools/book-kit/build_pages_site.py -> dist/"]
  HonkitEn --> FinalDist

  subgraph "Code Entity Space"
    StagingDefault
    StagingEn
    HonkitDefault
    HonkitEn
    FinalDist
  end

  Sources: [.github/workflows/ci.yml:41-47](), [.github/workflows/github-pages.yml:53-62]()
```

Sources: [.github/workflows/ci.yml:41-47](), [.github/workflows/github-pages.yml:53-62]()

---

# Page: Glossary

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