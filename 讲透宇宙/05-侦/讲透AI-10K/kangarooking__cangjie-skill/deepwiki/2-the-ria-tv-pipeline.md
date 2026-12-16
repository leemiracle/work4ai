<!-- source: DeepWiki mcp.deepwiki.com · repo kangarooking/cangjie-skill · page 2 The RIA-TV++ Pipeline · fetched 2026-11-19 -->

# The RIA-TV++ Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [methodology/00-overview.md](methodology/00-overview.md)

</details>



The **RIA-TV++ Pipeline** is a rigorous, six-stage methodology designed to transform static book content into a structured library of executable AI skills. Unlike traditional book summarization, which targets human reading, this pipeline focuses on **agent execution**—ensuring that every extracted methodology is atomic, verifiable, and triggered by specific real-world scenarios.

The pipeline name reflects its intellectual lineage:
*   **RIA**: Reading, Interpretation, and Appropriation (from Zhao Zhou).
*   **TV**: Triple Verification (quality gates).
*   **++**: Extensions for execution (E) and boundaries (B).

## Design Philosophy & Invariants

The pipeline is governed by five core invariants that must be maintained throughout the distillation process [methodology/00-overview.md:71-78]():

1.  **Atomicity**: Each skill addresses exactly one methodological unit.
2.  **Traceability**: Every skill must link back to specific source quotes and chapters.
3.  **Verifiability**: Skills must pass Triple Verification (V1-V3) and pressure testing.
4.  **Evolvability**: Output must include `test-prompts.json` compatible with the `darwin-skill` evolution engine.
5.  **Human-in-the-loop**: The user must confirm the "Skeleton" (Stage 0) before mass extraction begins.

## Pipeline Architecture

The following diagram illustrates the flow from raw text to an evolved skill library, mapping system stages to their respective code entities and output artifacts.

### The book2skill Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Source["Raw Book Text (PDF/EPUB/TXT)"]
    end

    subgraph "Stage 0: Analysis"
        S0["Adler Analysis (01-stage0-adler.md)"]
        BO["BOOK_OVERVIEW.md"]
    end

    subgraph "Stage 1: Parallel Extraction"
        direction LR
        E1["Framework Extractor"]
        E2["Principle Extractor"]
        E3["Case Extractor"]
        E4["Counter-Example Extractor"]
        E5["Glossary Extractor"]
    end

    subgraph "Stage 1.5: Quality Gate"
        TV["Triple Verification (03-stage1.5-triple-verify.md)"]
        REJ["/rejected/ audit trail"]
    end

    subgraph "Stage 2-4: Construction & Testing"
        RIA["RIA++ Constructor (04-stage2-ria-plus.md)"]
        ZET["Zettelkasten Linking (05-stage3-zettelkasten.md)"]
        PT["Pressure Testing (06-stage4-pressure-test.md)"]
    end

    subgraph "Code Entity Space (Output)"
        SK["SKILL.md (per skill)"]
        IDX["INDEX.md (Skill Map)"]
        TP["test-prompts.json"]
    end

    Source --> S0
    S0 --> BO
    BO --> E1 & E2 & E3 & E4 & E5
    E1 & E2 & E3 & E4 & E5 -->|candidates/| TV
    TV -->|Pass| RIA
    TV -->|Fail| REJ
    RIA --> ZET
    ZET --> PT
    PT --> SK & IDX & TP
    PT -->|Fail| RIA
```
Sources: [README.md:33-42](), [SKILL.md:20-27](), [methodology/00-overview.md:37-69]()

---

## Stage 0: Adler Whole-Book Analysis
Before extracting individual skills, the system performs a high-level analysis using Mortimer Adler’s "How to Read a Book" framework. This stage ensures the agent understands the book's structure, key terminology, and the author's potential biases.
*   **Output**: `BOOK_OVERVIEW.md`
*   **Details**: For details, see [Stage 0: Adler Whole-Book Analysis](#2.1).

Sources: [SKILL.md:61-66](), [methodology/00-overview.md:39-41]()

## Stage 1: Parallel Extraction
The system spawns five specialized sub-agents simultaneously to scan the text for different types of methodology units (Frameworks, Principles, Cases, Counter-Examples, and Terms). This prevents a single "generalist" pass from missing nuanced failure modes or specific heuristics.
*   **Output**: Files in the `candidates/` directory.
*   **Details**: For details, see [Stage 1: Parallel Extraction with Five Sub-Agents](#2.2).

Sources: [SKILL.md:68-80](), [README.md:38]()

## Stage 1.5: Triple Verification Filter
Every candidate unit must survive three tests: **V1 Cross-domain** (multiple mentions), **V2 Predictive Power** (solves new problems), and **V3 Uniqueness** (not common sense). Typically, only 25-50% of candidates pass.
*   **Output**: Verified units and a `rejected/` folder for auditing.
*   **Details**: For details, see [Stage 1.5: Triple Verification Filter](#2.3).

Sources: [SKILL.md:82-90](), [README.md:39]()

## Stage 2: RIA++ Skill Construction
Verified units are expanded into the **RIA++** format. This adds **E (Execution)** steps and **B (Boundary)** constraints to the standard Reading-Interpretation-Appropriation model, making the skill ready for an AI agent to use in a tool-calling context.
*   **Output**: Individual `SKILL.md` files.
*   **Details**: For details, see [Stage 2: RIA++ Skill Construction](#2.4).

Sources: [SKILL.md:92-103](), [README.md:40]()

## Stage 3: Zettelkasten Linking
Skills are not isolated; they depend on, contrast with, or compose with each other. This stage maps these relationships and generates a visual citation graph to help the agent (and user) understand the "Methodology Map" of the book.
*   **Output**: `INDEX.md` with Mermaid diagrams.
*   **Details**: For details, see [Stage 3: Zettelkasten Linking & INDEX.md](#2.5).

Sources: [SKILL.md:105-110](), [README.md:41]()

## Stage 4: Pressure Testing & Handoff
Each skill undergoes automated testing with "decoy" prompts to ensure it only triggers when appropriate. If a skill fails, it is sent back to Stage 2 for rework. Successful skills are packaged for `darwin-skill`.
*   **Output**: `test-prompts.json`
*   **Details**: For details, see [Stage 4: Pressure Testing & darwin-skill Handoff](#2.6).

Sources: [SKILL.md:112-118](), [README.md:42]()

---

