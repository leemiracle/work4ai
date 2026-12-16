<!-- source: DeepWiki mcp.deepwiki.com · repo kangarooking/cangjie-skill · page 4 Templates Reference · fetched 2026-11-19 -->

# Templates Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/BOOK_OVERVIEW.md.template](templates/BOOK_OVERVIEW.md.template)
- [templates/INDEX.md.template](templates/INDEX.md.template)
- [templates/SKILL.md.template](templates/SKILL.md.template)
- [templates/test-prompts.json.template](templates/test-prompts.json.template)

</details>



The `cangjie-skill` pipeline is governed by four primary output templates. These templates serve as **contracts** between the various stages of the RIA-TV++ pipeline, ensuring that data extracted from raw text is structured consistently for both human auditing and machine consumption (specifically for `darwin-skill` evolution).

### Template Ecosystem Overview

The pipeline transitions from whole-book understanding to atomic skill units, ending with a searchable index and test suite. Each template enforces specific constraints on the AI agents to prevent "hallucination" and ensure "traceability."

| Template | File Path | Role | Pipeline Stage |
| :--- | :--- | :--- | :--- |
| **Book Overview** | `templates/BOOK_OVERVIEW.md.template` | Global context & Adlerian analysis | Stage 0 |
| **Skill Definition** | `templates/SKILL.md.template` | Atomic methodology (RIA++) | Stage 2 |
| **Skill Index** | `templates/INDEX.md.template` | Knowledge graph & learning order | Stage 3 |
| **Test Suite** | `templates/test-prompts.json.template` | Verification & Darwin compatibility | Stage 4 |

**System Flow: Natural Language to Code Entity**

The following diagram illustrates how raw book content is transformed into structured entities defined by these templates.

**Diagram: Template Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        B["Raw Book Text"]
    end

    subgraph "Structural Entities (Templates)"
        BO["BOOK_OVERVIEW.md"]
        SK["SKILL.md"]
        IDX["INDEX.md"]
        TP["test-prompts.json"]
    end

    B -->|Stage 0: Adlerian Analysis| BO
    BO -->|Context for Extractors| SK
    SK -->|Relational Linking| IDX
    SK -->|Validation Requirements| TP

    subgraph "Code Entity Space"
        DS["darwin-skill Evolution"]
        NS["nuwa-skill Personas"]
    end

    TP -->|darwin_compatible: true| DS
    IDX -->|Skill Library| NS
```
Sources: [templates/BOOK_OVERVIEW.md.template:1-3](), [templates/SKILL.md.template:111-116](), [templates/test-prompts.json.template:5-6]()

---

### 4.1 BOOK_OVERVIEW.md Template
The `BOOK_OVERVIEW.md` is the foundation of the distillation process. It implements an **Adlerian "How to Read a Book"** framework to establish the global context that all subsequent extractors use.

*   **Structural & Interpretive**: Captures the "skeleton" of the book (major arguments) and a dictionary of author-specific terminology [templates/BOOK_OVERVIEW.md.template:15-53]().
*   **Critical & Applicability**: Identifies the author's limitations and blind spots, which are later mapped directly to the **Boundary (B)** section of individual skills [templates/BOOK_OVERVIEW.md.template:56-70]().
*   **Quality Gate**: Includes a checklist (e.g., "Main theme in one sentence", "Dictionary ≥5 terms") that must be verified before Stage 1 begins [templates/BOOK_OVERVIEW.md.template:93-102]().

For details, see [BOOK_OVERVIEW.md Template](#4.1).

---

### 4.2 SKILL.md Template
The `SKILL.md` file is the primary unit of output. It follows the **RIA++** (Reading, Interpretation, Application, Execution, Boundary) format to ensure the skill is actionable for an AI agent.

*   **Frontmatter**: Contains metadata including the `skill-slug`, `source_book`, and `tags` [templates/SKILL.md.template:1-12]().
*   **The RIA++ Body**:
    *   **R (Reading)**: Direct quote from the source [templates/SKILL.md.template:16-21]().
    *   **I (Interpretation)**: A rewrite of the methodology in the distiller's own words [templates/SKILL.md.template:24-29]().
    *   **A2 (Trigger)**: Explicit signals and user phrases that should activate this skill [templates/SKILL.md.template:45-58]().
    *   **E (Execution)**: Step-by-step instructions with "Completion Criteria" [templates/SKILL.md.template:66-80]().
*   **B (Boundary)**: Critical constraints and failure modes to prevent misuse [templates/SKILL.md.template:82-101]().

For details, see [SKILL.md Template](#4.2).

---

### 4.3 INDEX.md & test-prompts.json Templates
These two templates handle the organization and validation of the distilled skill set.

**INDEX.md Template**
This serves as the "Table of Contents" and "Relationship Map" for the book's skills.
*   **Theme Grouping**: Organizes skills by functional area [templates/INDEX.md.template:15-25]().
*   **Citation Graph**: Uses a Mermaid diagram to visualize `depends-on`, `contrasts-with`, and `composes-with` relationships [templates/INDEX.md.template:28-41]().
*   **Audit Trail**: Provides links to the `candidates/` and `rejected/` folders for transparency [templates/INDEX.md.template:65-70]().

**test-prompts.json Template**
This file acts as the bridge to the `darwin-skill` ecosystem for automated testing and evolution.
*   **Test Cases**: Includes `should_trigger` (positive), `should_not_trigger` (decoy), and `edge_case` scenarios [templates/test-prompts.json.template:6-49]().
*   **Quality Constraints**: Enforces a `minimum_pass_rate` (default 0.8) and a "zero-tolerance" rule for decoy prompts [templates/test-prompts.json.template:50-52]().

For details, see [INDEX.md Template & test-prompts.json Template](#4.3).

---

### Template Interaction Map

The following diagram demonstrates how data flows between the entities defined by the templates during the pipeline execution.

**Diagram: Entity Relationship & Data Flow**
```mermaid
erDiagram
    "BOOK_OVERVIEW.md" ||--o{ "SKILL.md" : "provides_context_for"
    "BOOK_OVERVIEW.md" ||--o{ "SKILL.md" : "populates_Boundary_B"
    "SKILL.md" ||--|| "test-prompts.json" : "defines_logic_for"
    "INDEX.md" ||--o{ "SKILL.md" : "indexes_and_links"
    "INDEX.md" ||--|| "BOOK_OVERVIEW.md" : "references"
    "SKILL.md" ||--o{ "SKILL.md" : "relates_to_via_graph"
```
Sources: [templates/BOOK_OVERVIEW.md.template:70-71](), [templates/SKILL.md.template:11-12](), [templates/INDEX.md.template:11-12](), [templates/test-prompts.json.template:2-4]()

---

