<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/autonovel · page 2 Pipeline Orchestration · fetched 2026-11-12 -->

# Pipeline Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- results.tsv
- run_pipeline.py
- state.json

</details>



The `run_pipeline.py` script serves as the central orchestrator for the `autonovel` system. It manages the transition between the four major development phases, maintains the global state of the novel project, and implements a "generate-evaluate-rollback" loop to ensure quality standards are met at every stage.

### The Orchestration Loop

The orchestrator operates as a state machine, using `state.json` to track progress and `git` as a version-controlled rollback mechanism. If a generation step (such as a chapter draft or a world-building iteration) fails to meet defined quality thresholds, the orchestrator automatically resets the local environment to the last known good state and retries.

#### System Flow and Code Entity Mapping
The following diagram illustrates how the high-level pipeline phases map to specific script executions and state transitions managed by `run_pipeline.py`.

**Orchestrator State Machine**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Seed["seed.txt (Concept)"]
        Manuscript["manuscript.md (Final)"]
    end

    subgraph "Code Entity Space: run_pipeline.py"
        State[("state.json")]
        Git["Git Repository (Rollback/Commit)"]
        
        Phase1["Phase 1: Foundation\n(generate_foundation.py)"]
        Phase2["Phase 2: Drafting\n(draft_chapter.py)"]
        Phase3["Phase 3: Revision\n(reader_panel.py / review.py)"]
        Phase4["Phase 4: Export\n(export.py)"]

        State --> Phase1
        Phase1 -- "Score < Threshold" --> Git
        Git -- "git_reset_hard()" --> Phase1
        Phase1 -- "Score > 7.5" --> Phase2
        
        Phase2 -- "Retry < 5" --> Phase2
        Phase2 -- "Success" --> Phase3
        
        Phase3 -- "Cycle < MAX" --> Phase3
        Phase3 -- "Plateau" --> Phase4
        Phase4 --> Manuscript
    end

    Seed --> Phase1
```
Sources: [run_pipeline.py:47-74](), [run_pipeline.py:153-172](), [run_pipeline.py:315-340]()

---

### State Management and Persistence

The pipeline's progress is tracked in `state.json`. This file ensures that the process can be interrupted and resumed without losing progress or re-running expensive LLM calls.

| Field | Purpose |
| :--- | :--- |
| `phase` | The current active phase (foundation, drafting, revision, export). |
| `iteration` | Tracks how many times the current step has been attempted. |
| `foundation_score` | The aggregate quality score of the world-building documents. |
| `chapters_drafted` | Integer count of completed chapters. |
| `novel_score` | The overall score assigned by the LLM Judge. |
| `debts` | A list of narrative inconsistencies to be resolved in future chapters. |

Sources: [run_pipeline.py:62-74](), [state.json:1-12]()

---

### Rollback and Quality Control

The orchestrator uses a strict "Evaluate-Keep/Discard" logic. Before a change is finalized, it is evaluated by `evaluate.py`. If the output does not meet the thresholds defined in the constants, the orchestrator uses `git_reset_hard()` to wipe the workspace and try again.

*   **Foundation Threshold:** 7.5 [run_pipeline.py:39]()
*   **Chapter Threshold:** 6.0 [run_pipeline.py:40]()
*   **Max Drafting Retries:** 5 [run_pipeline.py:42]()

**Data Flow: Evaluation to Git State**
```mermaid
graph LR
    subgraph "Code Entity Space"
        Runner["run_pipeline.py"]
        Tool["Subprocess (uv_run)"]
        Eval["evaluate.py"]
        Git["git_add_commit()"]
        Reset["git_reset_hard()"]
    end

    Runner --> Tool
    Tool --> Eval
    Eval -- "Score >= Threshold" --> Git
    Eval -- "Score < Threshold" --> Reset
    Reset --> Runner
```
Sources: [run_pipeline.py:144-146](), [run_pipeline.py:153-172](), [run_pipeline.py:365-385]()

---

### Pipeline Phases

The orchestrator coordinates four distinct phases. Each phase must be completed before the next begins, though the script allows for running specific phases via CLI arguments.

#### [Phase 1: Foundation](#2.1)
This phase builds the "World Bible." It iterates on the world-building, characters, and outline until the `foundation_score` exceeds 7.5. It generates the core context used for all subsequent writing.
For details, see [Phase 1: Foundation](#2.1).

#### [Phase 2: First Draft](#2.2)
The orchestrator calls `draft_chapter.py` sequentially. For each chapter, it builds a context window including the world bible and the "tail" of the previous chapter. If a chapter fails its quality check, it is re-drafted up to 5 times.
For details, see [Phase 2: First Draft](#2.2).

#### [Phase 3: Revision](#2.3)
Once a full draft exists, the system enters a multi-cycle revision loop. This involves an adversarial "Reader Panel" that identifies weaknesses, followed by targeted rewrites. The loop continues until quality plateaus or the `MAX_REVISION_CYCLES` is reached.
For details, see [Phase 3: Revision](#2.3).

#### [Phase 4: Export](#2.4)
The final phase assembles the chapters into a single `manuscript.md`, generates cover art using fal.ai, and produces various formats including ePub, PDF (via LaTeX), and an audiobook via ElevenLabs.
For details, see [Phase 4: Export](#2.4).

Sources: [run_pipeline.py:9-16](), [run_pipeline.py:43-47](), [run_pipeline.py:315-460]()

---

