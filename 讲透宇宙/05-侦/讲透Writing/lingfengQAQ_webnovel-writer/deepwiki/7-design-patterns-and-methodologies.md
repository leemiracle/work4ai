<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · page 7 Design Patterns and Methodologies · fetched 2026-11-12 -->

# Design Patterns and Methodologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- README.md
- webnovel-writer/.claude-plugin/plugin.json
- webnovel-writer/references/reading-power-taxonomy.md
- webnovel-writer/references/review-schema.md
- webnovel-writer/references/shared/core-constraints.md
- webnovel-writer/scripts/chapter_outline_loader.py
- webnovel-writer/scripts/data_modules/review_schema.py
- webnovel-writer/scripts/data_modules/tests/test_review_schema.py
- webnovel-writer/skills/webnovel-write/references/style-adapter.md

</details>



**Purpose**: This page documents the narrative design frameworks and software engineering patterns that guide the `webnovel-writer` system. It bridges narrative theory (cool-point engineering, pacing control, information management) with technical implementation patterns (confidence-based decision trees, state machine workflows, and the "Three Laws" of anti-hallucination).

**Scope**: This page serves as a high-level overview. For deep technical details, refer to the child pages:
*   [Cool Points Design (爽点设计)](#7.1)
*   [Strand Weave Pacing System](#7.2)
*   [Information Asymmetry Design](#7.3)
*   [Genre Templates](#7.4)

---

## Narrative Design Patterns

The system systematizes creative writing through measurable metrics and structural constraints defined in the `reading-power-taxonomy.md` and `core-constraints.md` references.

### Cool-Point Engineering (爽点工程化)

Cool-points are the primary driver of reader satisfaction. The system identifies 6 core execution modes (e.g., "Flex & Counter", "Underdog Reveal") and 2 expansion modes ("Misunderstanding Elevation", "Identity Reveal"). It suggests a **30/40/30 formula** (Setup/Delivery/Aftermath) for structural balance.

The `High-point Checker` validates these moments against density thresholds. For details, see [Cool Points Design (爽点设计)](#7.1).

**Cool-Point Architecture Diagram**
```mermaid
graph TB
    subgraph "Natural Language Space"
        M1["Flex & Counter (装逼打脸)"]
        M2["Underdog Reveal (扮猪吃虎)"]
        M3["Misunderstanding Elevation (迪化误解)"]
        M4["Identity Reveal (身份掉马)"]
    end
    
    subgraph "Code Entity Space"
        TAX["Taxonomy Reference<br/>references/reading-power-taxonomy.md"]
        HPC["HighPointChecker Agent<br/>(Reviewer Sub-module)"]
        RM["ReviewResult<br/>scripts/data_modules/review_schema.py"]
    end
    
    M1 & M2 & M3 & M4 --> TAX
    TAX -- "Validation Rules" --> HPC
    HPC -- "Generates" --> RM
```
**Sources**: [webnovel-writer/references/reading-power-taxonomy.md:159-226](), [webnovel-writer/references/reading-power-taxonomy.md:228-243]()

### Strand Weave Pacing System

Rhythm is controlled via the **Quest/Fire/Constellation** (Main Plot/Emotional/Worldbuilding) tri-strand model. The system enforces "Redlines" to prevent narrative stagnation (e.g., Quest主线 cannot exceed 5 consecutive chapters without a shift). These constraints are defined in `core-constraints.md`. For details, see [Strand Weave Pacing System](#7.2).

**Sources**: [webnovel-writer/references/shared/core-constraints.md:70-77]()

### Information Asymmetry and Micro-Fulfillment

The system manages the gap between reader knowledge and character knowledge. It uses a **Foreshadowing Debt** system to track "planted" vs "revealed" information, ensuring **Micro-fulfillments** (微兑现) — such as information, relationship, or resource gains — occur frequently enough to maintain engagement. For details, see [Information Asymmetry Design](#7.3).

**Sources**: [webnovel-writer/references/reading-power-taxonomy.md:245-264](), [webnovel-writer/references/shared/core-constraints.md:39-39]()

---

## Engineering Methodologies

### Anti-Hallucination "Three Laws"

The system enforces three core engineering principles to maintain consistency over hundreds of chapters, as defined in `core-constraints.md`.

| Law | Technical Implementation | Code Reference |
| :--- | :--- | :--- |
| **Outline is Law** | Context Agent assembles the "Task Book" from `大纲/` files. | [webnovel-writer/references/shared/core-constraints.md:21-21]() |
| **Setting is Physics** | All abilities/items must exist in `index.db` before use. | [webnovel-writer/references/shared/core-constraints.md:22-22]() |
| **Inventions Must Be Identified** | Data Agent extracts new entities after writing to update the graph. | [webnovel-writer/references/shared/core-constraints.md:23-23]() |

### Confidence-Based Data Chain

To prevent AI hallucinations from corrupting the knowledge graph, the `Data Agent` employs a tiered confidence system for entity extraction and disambiguation.

**Data Flow: Text to Knowledge Graph**
```mermaid
graph LR
    subgraph "Natural Language Space"
        CH["Chapter Text (.md)"]
        ENT["New Character/Item"]
    end

    subgraph "Code Entity Space"
        DA["Data Agent Workflow"]
        COL["chapter_outline_loader.py"]
        RS["review_schema.py"]
        IDX["IndexManager (SQLite)"]
        DB[("index.db")]
    end

    CH -- "Input" --> DA
    COL -- "Context" --> DA
    DA -- "Confidence > 0.8" --> IDX
    DA -- "Issues" --> RS
    IDX --> DB
```
**Sources**: [webnovel-writer/scripts/chapter_outline_loader.py:149-166](), [webnovel-writer/scripts/data_modules/review_schema.py:15-35]()

### Lock-Reread-Merge-Write (LRMW)

The system manages concurrency through a strict LRMW pattern in the `StateManager`. This ensures data integrity when multiple sub-agents (Reviewers, Data Agent, Context Agent) interact with the shared state. It utilizes `atomic_write_json` from `security_utils` to prevent file corruption.

**Sources**: [webnovel-writer/scripts/data_modules/review_schema.py:195-197](), [README.md:164-164]()

---

## Genre-Specific Methodologies

The system includes 37+ pre-defined genre templates. Each template overrides base parameters to match specific "reading tastes."

*   **Genre Profile Builder**: Dynamically adjusts weights for hook types and pacing redlines based on the selected genre (e.g., `玄幻修仙` vs `言情`).
*   **Style Adapters**: Uses the `style-adapter.md` to transform raw AI output into genre-compliant prose (e.g., emphasizing "Action-Reaction-Counter" for e-sports genres).

For details, see [Genre Templates](#7.4).

**Sources**: [webnovel-writer/skills/webnovel-write/references/style-adapter.md:41-46](), [README.md:179-190]()

---

