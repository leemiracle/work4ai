<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/autonovel · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- PIPELINE.md
- README.md
- run_pipeline.py

</details>



The `autonovel` project is an autonomous pipeline designed to transform a high-level seed concept into a fully realized novel. Inspired by iterative research frameworks, it utilizes a modify-evaluate-keep/discard loop to manage the generation, drafting, and revision of fiction [README.md:7-9](). The system produces not only the raw manuscript but also professional-grade assets including a typeset PDF, ePub, multi-voice audiobook, and AI-generated cover art [README.md:3-5]().

## System Capabilities

At its core, `autonovel` manages five co-evolving layers of narrative data that ensure consistency and depth throughout the writing process [README.md:158-167]():

| Layer | File | Purpose |
| :--- | :--- | :--- |
| **Layer 5** | `voice.md` | The stylistic "how" of the writing. |
| **Layer 4** | `world.md` | The "what" of the setting and lore. |
| **Layer 3** | `characters.md` | The "who" of the actors and their motivations. |
| **Layer 2** | `outline.md` | The "what happens" (plot beats and foreshadowing). |
| **Layer 1** | `chapters/` | The actual prose (the draft). |
| **Cross-cut** | `canon.md` | The database of established "hard facts." |

Sources: [README.md:158-167](), [PIPELINE.md:121-122]()

## High-Level Workflow

The pipeline operates via `run_pipeline.py`, which orchestrates four distinct phases. It uses `git` as a version control mechanism to "rollback" the state if an LLM generation fails to meet quality thresholds [run_pipeline.py:153-171]().

### Pipeline Execution Flow
The following diagram illustrates how the system moves from a natural language concept into structured code entities and files.

**Concept to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Seed["seed.txt (Concept)"]
        Prose["Prose Chapters"]
    end

    subgraph "Code Entity Space (run_pipeline.py)"
        State["state.json (Pipeline State)"]
        Results["results.tsv (Metrics)"]
        
        subgraph "Phase 1: Foundation"
            World["gen_world.py -> world.md"]
            Chars["gen_characters.py -> characters.md"]
            Outl["gen_outline.py -> outline.md"]
        end

        subgraph "Phase 2: Drafting"
            Draft["draft_chapter.py -> ch_NN.md"]
            Eval["evaluate.py (Scorer/Judge)"]
        end
    end

    Seed --> World
    World --> Chars
    Chars --> Outl
    Outl --> Draft
    Draft --> Eval
    Eval -- "Score < Threshold" --> Reset["git_reset_hard()"]
    Eval -- "Score > Threshold" --> Commit["git_add_commit()"]
    Commit --> Prose
    State -. "tracks" .-> Results
```
Sources: [run_pipeline.py:39-47](), [run_pipeline.py:54-81](), [PIPELINE.md:103-184]()

## Project Structure

The repository is divided into a reusable **Framework** (on the `master` branch) and **Generated Content** (stored on novel-specific branches) [PIPELINE.md:14-16]().

*   **Framework:** Contains the logic (`run_pipeline.py`), evaluation tools (`evaluate.py`), and craft guidance (`CRAFT.md`, `ANTI-SLOP.md`) [PIPELINE.md:19-27]().
*   **Novel Branch:** Contains the `state.json` tracker, the `chapters/` directory, and the foundation documents (`world.md`, `canon.md`) specific to that story [PIPELINE.md:79-99]().

### Data Flow and State Management
The system relies on `state.json` to manage the transition between phases and track "debts" (inconsistencies that need fixing) [run_pipeline.py:62-74]().

**State and File Interaction**
```mermaid
graph LR
    subgraph "Orchestrator"
        RP["run_pipeline.py"]
    end

    subgraph "Data Store"
        SJ["state.json"]
        RT["results.tsv"]
        CN["canon.md"]
    end

    subgraph "Tools"
        EV["evaluate.py"]
        DC["draft_chapter.py"]
    end

    RP --> SJ
    RP --> RT
    DC --> CN
    EV --> RP
    SJ -- "provides context" --> DC
```
Sources: [run_pipeline.py:31-38](), [run_pipeline.py:54-60](), [PIPELINE.md:166-171]()

## Navigation

To explore the technical details of the `autonovel` system, follow the links below:

### [Getting Started](#1.1)
Detailed instructions on setting up the environment using `uv`, configuring API keys in `.env`, and launching your first novel generation from a seed concept. Covers the branch-per-novel git strategy.

### [Architecture Overview](#1.2)
A deep dive into the five-layer model of a novel, the three-loop execution model (Inner Drafting, Outer Revision, and Review), and how the `evaluate-keep/discard` loop ensures prose quality.

---
Sources: [README.md:1-31](), [PIPELINE.md:1-100](), [run_pipeline.py:1-100]()

---

