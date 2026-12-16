<!-- source: DeepWiki mcp.deepwiki.com · repo leenbj/novel-creator-skill · page 4 Quality Gate System · fetched 2026-11-12 -->

# Quality Gate System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- novel-creator.md
- references/gate-artifacts-spec.md
- scripts/chapter_gate_check.py
- scripts/gate_repair_plan.py

</details>



The Quality Gate System is a five-step validation pipeline designed to transform abstract protocol constraints into executable "hard checks." It ensures that every chapter produced by the AI meets structural, stylistic, and narrative consistency requirements before being marked as publish-ready. This system prevents "thought pollution" and prevents AI hallucinations from propagating into the long-term memory of the novel.

### System Architecture Overview

The gate operates by verifying the existence and content of specific "artifacts" generated during the editing phase. These artifacts are stored in a chapter-specific directory under `04_editing/gate_artifacts/<chapter_id>/` [references/gate-artifacts-spec.md:3-4]().

**Gate Execution Workflow:**
1.  **Artifact Generation**: Commands like `/更新记忆`, `/检查一致性`, and `/校稿` generate Markdown reports [references/gate-artifacts-spec.md:18-21]().
2.  **Hard Validation**: `chapter_gate_check.py` validates file existence, timestamps, and specific quality metrics (e.g., paragraph uniqueness) [scripts/chapter_gate_check.py:31-39]().
3.  **Result Persistence**: A `gate_result.json` is produced, summarizing failures or confirming a "Pass" status [scripts/chapter_gate_check.py:221-222]().
4.  **Repair (Optional)**: If the gate fails, `gate_repair_plan.py` maps specific failures to a recovery roadmap [scripts/gate_repair_plan.py:23-78]().

### Code-to-Entity Mapping: Validation Logic

The following diagram illustrates how the natural language requirements for "Quality" are mapped to specific Python functions and file system entities.

**Quality Gate Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Requirements"
        R1["Storage Policy"]
        R2["Artifact Completeness"]
        R3["Narrative Pacing"]
        R4["Text Quality"]
    end

    subgraph "Code Entity Space (scripts/chapter_gate_check.py)"
        F1["check_chapter_storage()"]
        F2["required_artifacts()"]
        F3["check_pacing_review()"]
        F4["check_quality_report()"]
    end

    subgraph "File System (04_editing/)"
        A1["03_manuscript/*.md"]
        A2["memory_update.md"]
        A3["pacing_review.md"]
        A4["quality_report.md"]
    end

    R1 --> F1
    R2 --> F2
    R3 --> F3
    R4 --> F4

    F1 -.->|Validates| A1
    F2 -.->|Checks| A2
    F3 -.->|Parses| A3
    F4 -.->|Analyzes| A4
```
**Sources:** [scripts/chapter_gate_check.py:31-145](), [references/gate-artifacts-spec.md:6-12]()

---

## 4.1 Chapter Gate Check
The core validator, `chapter_gate_check.py`, enforces the "Hard Gate." It does not just check for file existence; it performs temporal validation to ensure artifacts were generated *after* the latest chapter edit [scripts/chapter_gate_check.py:73-74](). It also extracts quantitative metrics from `quality_report.md`, such as:
*   **Paragraph Unique Ratio**: Must be ≥ 0.85 to prevent AI repetitive phrasing [scripts/chapter_gate_check.py:102-103]().
*   **Max Duplicate Paragraph Repeat**: Must be ≤ 2 [scripts/chapter_gate_check.py:113-114]().

For details, see [Chapter Gate Check](#4.1).

**Sources:** [scripts/chapter_gate_check.py:1-128]()

---

## 4.2 Gate Repair & Auto-Fix
When a chapter fails the gate, the system provides a structured recovery path via `gate_repair_plan.py`. This script maps failure strings (e.g., "memory_update missing") to specific CLI commands required to fix the state [scripts/gate_repair_plan.py:38-42](). The `novel_flow_executor.py` also includes an `auto_fix_after_gate_failure` function to handle common structural errors like "Misplaced Chapters" found in the `02_knowledge_base` directory [scripts/chapter_gate_check.py:55-64]().

For details, see [Gate Repair & Auto-Fix](#4.2).

**Sources:** [scripts/gate_repair_plan.py:23-78](), [scripts/chapter_gate_check.py:55-64]()

---

## 4.3 Anti-Resolution Guard & Pacing Tracker
To prevent the AI from rushing the plot or resolving conflicts prematurely, the gate integrates with `anti_resolution_guard.py` and `pacing_tracker.py`. These components enforce "A/B/C Quotas":
*   **A**: Main conflict progression.
*   **B**: Key relationship shifts.
*   **C**: Core secret reveals.

Triggering more than one of these in a single chapter (outside of a climax) results in a pacing violation [scripts/chapter_gate_check.py:159-160](). The gate check script generates a `pacing_review.md` artifact that summarizes these tier-based constraints [scripts/chapter_gate_check.py:175-201]().

For details, see [Anti-Resolution Guard & Pacing Tracker](#4.3).

**Sources:** [scripts/chapter_gate_check.py:129-201]()

---

### Code-to-Entity Mapping: Repair Workflow

The repair system bridges the gap between a "Failed Gate" state and the "Publish-Ready" state by generating a `repair_plan.md`.

**Repair Pipeline Architecture**
```mermaid
graph LR
    subgraph "Failure Detection"
        JSON["gate_result.json"]
    end

    subgraph "Repair Logic (scripts/gate_repair_plan.py)"
        MAP["map_failure_to_steps()"]
        GEN["Generate repair_plan.md"]
    end

    subgraph "User/Executor Action"
        CMD1["/修复本章"]
        CMD2["Manual Correction"]
    end

    JSON --> MAP
    MAP --> GEN
    GEN --> CMD1
    CMD1 --> CMD2
    CMD2 -->|Re-run| JSON
```
**Sources:** [scripts/gate_repair_plan.py:23-146](), [references/gate-artifacts-spec.md:14-16]()

---

