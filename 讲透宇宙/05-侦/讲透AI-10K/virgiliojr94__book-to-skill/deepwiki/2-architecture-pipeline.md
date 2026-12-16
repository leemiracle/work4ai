<!-- source: DeepWiki mcp.deepwiki.com · repo virgiliojr94/book-to-skill · page 2 Architecture & Pipeline · fetched 2026-11-19 -->

# Architecture & Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/how-it-works.md](docs/how-it-works.md)

</details>



The `book-to-skill` pipeline is a multi-stage transformation process that converts unstructured or semi-structured documents into a highly organized directory of Markdown files compatible with agentic skill systems like GitHub Copilot CLI, Amp, and Claude Code. 

The pipeline moves from **Natural Language Space** (the source document) to **Extraction Space** (normalized text and metadata), and finally to **Code Entity Space** (a structured skill directory with specific file roles and token budgets).

### End-to-End Pipeline Overview

The following diagram illustrates the data flow and the primary code entities responsible for each stage.

**Document-to-Skill Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Input["Source Document (PDF, EPUB, etc.)"]
    end

    subgraph "Extraction_Space_(book_to_skill_package)"
        E1["utils.resolve_input_files"]
        E2["parsers (pdf, epub, docx, etc.)"]
        Artifacts["BOOK_SKILL_WORKDIR"]
        FT["full_text.txt"]
        MD["metadata.json"]
    end

    subgraph "Synthesis_Space_(Claude-Driven)"
        S1["Step 3: Structural Analysis"]
        S2["Step 7: Chapter Synthesis"]
        S3["Step 8/9: File Assembly"]
    end

    subgraph "Code_Entity_Space_(Generated_Skill)"
        SK["SKILL.md (Master)"]
        CH["chapters/*.md"]
        GL["glossary.md"]
        PT["patterns.md"]
        CS["cheatsheet.md"]
    end

    Input --> E1
    E1 --> E2
    E2 --> Artifacts
    Artifacts --> FT
    Artifacts --> MD
    FT & MD --> S1
    S1 --> S2
    S2 --> S3
    S3 --> SK & CH & GL & PT & CS
```
**Sources:** [docs/architecture.md:12-37](), [docs/how-it-works.md:10-44](), [README.md:68-79]()

---

## 2.1 Extraction Layer (`book_to_skill` package)

The extraction layer is responsible for normalizing diverse file formats into a clean, plain-text stream and a metadata manifest. It uses a "best-available" strategy, attempting high-fidelity extraction (e.g., layout-aware `Docling` in technical mode) before falling back to simpler text parsers like `pdftotext`.

The extraction logic is encapsulated in the `book_to_skill` package:
- **CLI Interface:** The `scripts/extract.py` shim invokes `book_to_skill/cli.py` to handle multi-source resolution and `BOOK_TYPE` selection [docs/architecture.md:69-70]().
- **Dependency Management:** `book_to_skill/dependencies.py` performs preflight checks and provides installation commands for optional extras [docs/architecture.md:73]().
- **Sanitization:** `book_to_skill/sanitize.py` strips zero-width and Unicode tag block characters to prevent prompt injection [docs/architecture.md:86-90]().
- **Artifact Creation:** Writes `full_text.txt` and `metadata.json` to a temporary work directory [docs/how-it-works.md:24-25]().

For details on format-specific chains and the `ExtractionError` resilience, see [Extraction Layer (book_to_skill package)](#2.1).

**Sources:** [docs/architecture.md:8-24](), [docs/architecture.md:67-74](), [docs/how-it-works.md:14-25]()

---

## 2.2 Synthesis Layer (Claude-Driven Generation)

Once the text is extracted, the agent performs a multi-step synthesis following the logic defined in the master `SKILL.md`. Unlike RAG, which retrieves raw chunks, this layer **compiles** the knowledge into structured frameworks and mental models.

The synthesis follows a strict sequence:
1.  **Structural Analysis (Step 3):** Identifying the title, author, and chapters [docs/architecture.md:32]().
2.  **Cost Estimation (Step 2.5):** Calculating the token requirements and confirming with the user [docs/architecture.md:29]().
3.  **Component Generation (Step 7/8):** Producing per-chapter summaries (adaptive depth based on `BOOK_TYPE`) and supporting files like `glossary.md` and `patterns.md` [docs/architecture.md:34-35]().
4.  **Master Assembly (Step 9):** Creating the `SKILL.md` entry point with core frameworks and indexes [docs/architecture.md:36]().

For details on the "Practitioner Voice" and adaptive depth, see [Synthesis Layer (Claude-Driven Generation)](#2.2).

**Sources:** [docs/architecture.md:27-37](), [docs/how-it-works.md:28-36](), [README.md:106-108]()

---

## 2.3 RLM Paradigm & Large-Book Handling

To process books that exceed the context window (typically those over 50,000 tokens), the system employs a **Recursive Language Model (RLM)** strategy. 

Instead of loading the entire `full_text.txt` into memory, the agent uses programmatic probes:
- **Grep/Sed Probes:** To find chapter boundaries and specific keywords within the working artifacts without full re-reads [docs/architecture.md:30-31]().
- **Targeted Reads:** Using the host agent's tools with offsets to ingest specific segments for synthesis, keeping costs proportional to output rather than source size [README.md:98-100]().

For details, see [RLM Paradigm & Large-Book Handling](#2.3).

**Sources:** [docs/architecture.md:30-31](), [README.md:98-102]()

---

## System Component Mapping

This diagram maps the high-level pipeline stages to the specific code tools and file system locations used during execution across different agent hosts.

**Pipeline Component Map**
```mermaid
graph LR
    subgraph "Execution_Environment"
        CLI["/book-to-skill [path]"]
        EXT["scripts/extract.py"]
        PKG["book_to_skill/"]
        TMP["BOOK_SKILL_WORKDIR"]
    end

    subgraph "Agent_Tools"
        T1["shell (grep/sed)"]
        T2["Read (offset/limit)"]
        T3["Write"]
    end

    subgraph "Output_Target_(SKILLS_HOME)"
        D1["~/.copilot/skills/"]
        D2["~/.claude/skills/"]
        D3["~/.agents/skills/"]
    end

    CLI --> EXT
    EXT --> PKG
    PKG --> TMP
    TMP -- "full_text.txt" --> T1
    T1 & T2 -- "Synthesis" --> T3
    T3 -- "Skill Files" --> D1 & D2 & D3
```
**Sources:** [docs/architecture.md:40-50](), [docs/architecture.md:67-78](), [docs/how-it-works.md:39-42]()

---

