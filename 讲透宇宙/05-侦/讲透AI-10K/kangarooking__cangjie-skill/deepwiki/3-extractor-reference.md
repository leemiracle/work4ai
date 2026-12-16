<!-- source: DeepWiki mcp.deepwiki.com · repo kangarooking/cangjie-skill · page 3 Extractor Reference · fetched 2026-11-19 -->

# Extractor Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [methodology/02-stage1-parallel-extract.md](methodology/02-stage1-parallel-extract.md)

</details>



The **Extractor Reference** provides a high-level overview of the five parallel sub-agents responsible for Stage 1 of the RIA-TV++ pipeline. These extractors scan the source text simultaneously from distinct perspectives to maximize the coverage of a book's methodology while maintaining strict boundaries to prevent redundant processing.

## Parallel Extraction Architecture

In Stage 1, the system spawns five independent sub-agents. This fan-out architecture ensures that cognitive biases are minimized—for example, a "Counter-Example" that might be overlooked by a "Framework" search will be captured by its dedicated agent.

### Shared Input Interface
Each extractor is initialized with the same context to ensure consistency:
1.  **`BOOK_OVERVIEW.md`**: The output from Stage 0 (Adlerian Analysis), providing the global structural and interpretive context [SKILL.md:61-65](), [methodology/02-stage1-parallel-extract.md:15-16]().
2.  **Source Text**: The raw book content or file path [methodology/02-stage1-parallel-extract.md:17]().
3.  **Extractor Prompt**: The specific system instructions located in the `extractors/` directory [methodology/02-stage1-parallel-extract.md:18]().

### Extraction Workflow
The system utilizes parallel execution to invoke all five agents in a single logical step [methodology/02-stage1-parallel-extract.md:20-22]().

```mermaid
graph TD
    subgraph "Input Space"
        BO["BOOK_OVERVIEW.md"]
        TEXT["Source Book Text"]
    end

    subgraph "Stage 1: Parallel Extraction"
        FE["framework-extractor.md"]
        PE["principle-extractor.md"]
        CE["case-extractor.md"]
        CXE["counter-example-extractor.md"]
        GE["glossary-extractor.md"]
    end

    BO --> FE & PE & CE & CXE & GE
    TEXT --> FE & PE & CE & CXE & GE

    FE --> F_CAND["candidates/frameworks.md"]
    PE --> P_CAND["candidates/principles.md"]
    CE --> C_CAND["candidates/cases.md"]
    CXE --> CX_CAND["candidates/counter-examples.md"]
    GE --> G_CAND["candidates/glossary.md"]

    style FE stroke-dasharray: 5 5
    style PE stroke-dasharray: 5 5
    style CE stroke-dasharray: 5 5
    style CXE stroke-dasharray: 5 5
    style GE stroke-dasharray: 5 5
```
**Sources:** [SKILL.md:70-80](), [methodology/02-stage1-parallel-extract.md:1-29]()

---

## Shared YAML Output Schema

To ensure the **Triple Verification Filter** (Stage 1.5) can process all candidates uniformly, every extractor must output its findings using a standardized YAML schema. This serves as the "contract" between the extraction and verification layers.

| Field | Description | Constraint |
| :--- | :--- | :--- |
| `id` | Unique identifier for the candidate | Type prefix + index (e.g., `f01`, `p05`) |
| `title` | Concise name of the unit | Short and descriptive |
| `type` | The category of the unit | `framework`, `principle`, `case`, `counter-example`, or `term` |
| `source_chapter` | Location in the book | Chapter title or section name |
| `source_quote` | Direct excerpt from the text | Must be ≤ 150 words/paragraph |
| `summary` | Original interpretation | 5-10 lines of rewritten logic |
| `tags` | Metadata for indexing | Used for Zettelkasten linking in Stage 3 |

**Sources:** [methodology/02-stage1-parallel-extract.md:30-44](), [SKILL.md:124]()

---

## Extractor Modules

### 3.1 Framework Extractor
Targets high-level mental models, decision-making frameworks, and reasoning methods. It focuses on the "how to think" aspect of the book.
*   **Yield**: Typically 10–30 candidates.
*   **Detail**: See [Framework Extractor](#3.1).

### 3.2 Principle Extractor
Targets rules, checklists, assertions, and heuristics. It focuses on the "how to act" aspect—the explicit rules the author proposes.
*   **Yield**: Varies by book density.
*   **Detail**: See [Principle Extractor](#3.2).

### 3.3 Case Extractor
Targets real-world applications of the methodology described in the book. It looks for "turning-point events" where the author or a subject applied a specific skill.
*   **Yield**: High volume (10–100+ cases); no filtering is applied at this stage.
*   **Detail**: See [Case Extractor](#3.3).

### 3.4 Counter-Example Extractor
Targets failure modes, cognitive biases, and warning signs. These units are critical for populating the **Boundary (B)** section of the final skill.
*   **Key Field**: Includes a `mechanism` field explaining *why* the failure occurs.
*   **Detail**: See [Counter-Example Extractor](#3.4).

### 3.5 Glossary Extractor
Targets author-specific terminology and non-standard definitions. These terms populate the **Interpretive** section of the book overview and the **I-segments** of individual skills.
*   **Focus**: Terms that are unique to the author's system or redefined for their context.
*   **Detail**: See [Glossary Extractor](#3.5).

---

## Responsibility Matrix

This diagram illustrates how the extractors map "Natural Language" book content into "Code Entity" candidate files.

```mermaid
graph LR
    subgraph "Natural Language Space (Source Book)"
        THOUGHT["Reasoning & Models"]
        RULES["Rules & Checklists"]
        STORY["Narratives & Examples"]
        FAIL["Mistakes & Warnings"]
        VOCAB["Jargon & Definitions"]
    end

    subgraph "Code Entity Space (candidates/)"
        FE_FILE["frameworks.md"]
        PE_FILE["principles.md"]
        CE_FILE["cases.md"]
        CX_FILE["counter-examples.md"]
        GE_FILE["glossary.md"]
    end

    THOUGHT -- "framework-extractor" --> FE_FILE
    RULES -- "principle-extractor" --> PE_FILE
    STORY -- "case-extractor" --> CE_FILE
    FAIL -- "counter-example-extractor" --> CX_FILE
    VOCAB -- "glossary-extractor" --> GE_FILE
```
**Sources:** [methodology/02-stage1-parallel-extract.md:22-29](), [SKILL.md:72-78]()

---

