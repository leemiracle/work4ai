# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .python-version
- WORKFLOW.md
- pyproject.toml
- seed.py
- uv.lock

</details>



This page provides a technical guide for setting up the `autonovel` environment and launching the autonomous novel-writing pipeline. The system is designed to transition from a high-level "Seed Concept" to a fully typeset manuscript, audiobook, and cover art through a series of four orchestrated phases.

## 1. Environment Setup

The project requires **Python 3.12** or higher [[.python-version:1-1]()] and uses `uv` for high-performance dependency management [[pyproject.toml:1-10]()].

### Cloning and Dependencies
1. Clone the repository and navigate to the root directory.
2. Install dependencies using `uv`:
   ```bash
   uv sync
   ```
   *Note: This installs `httpx` for API communication and `python-dotenv` for configuration management [[pyproject.toml:7-9](); [uv.lock:19-31]().*

### API Configuration
Copy the template environment file and populate it with your credentials:
```bash
cp .env.example .env
```

The system utilizes a tiered model strategy to balance cost and quality [[.env.example:1-21]()]:
| Variable | Purpose | Recommended Model |
| :--- | :--- | :--- |
| `ANTHROPIC_API_KEY` | Primary LLM access | N/A |
| `AUTONOVEL_WRITER_MODEL` | Drafting and revision | `claude-3-5-sonnet` |
| `AUTONOVEL_JUDGE_MODEL` | Evaluation and scoring | `claude-3-5-sonnet` |
| `AUTONOVEL_REVIEW_MODEL` | Phase 3b deep prose analysis | `claude-3-opus` |
| `FAL_KEY` | Image generation (Nano Banana 2) | N/A |
| `ELEVENLABS_API_KEY` | Audiobook synthesis | N/A |

**Sources:** [[.env.example:1-21]()]; [[pyproject.toml:1-10]()]; [[WORKFLOW.md:12-14]()]

---

## 2. The Branch-Per-Novel Strategy

`autonovel` uses Git not just for version control, but as a core state-management and rollback mechanism [[WORKFLOW.md:19-20]()]. 

### Workflow Implementation
Before starting a new project, create a dedicated branch. This allows the pipeline to perform `git_reset_hard` operations if an iteration fails to meet the quality thresholds (e.g., `foundation_score > 7.5`) without affecting other drafts.

```bash
git checkout -b autonovel/my-unique-story-title
```

**Sources:** [[WORKFLOW.md:19-20]()]

---

## 3. Generating a Seed Concept

The pipeline begins with a `seed.txt` file. You can write this manually or use the `seed.py` utility to generate "specific, surprising, and structurally sound" fantasy premises [[seed.py:39-46]()].

### Implementation: `seed.py`
The `seed.py` script calls the `AUTONOVEL_WRITER_MODEL` with a specialized system prompt that enforces genre-best practices (inspired by Le Guin, Wolfe, and Jemisin) while explicitly banning generic tropes like "Chosen One" prophecies or medieval European settings [[seed.py:39-46](); [seed.py:89-95]()].

**Usage:**
```bash
# Generate 10 diverse concepts
uv run python seed.py

# Riff on a specific idea to find variations
uv run python seed.py --riff "A city built on the back of a dying god"
```

Once a concept is selected, it must be saved to `seed.txt` in the root directory [[seed.py:140-142]()].

### Data Flow: Concept to Seed
"Natural Language Space" (User Ideas) transitions to "Code Entity Space" (Filesystem) via the following flow:

**Seed Generation Flow**
```mermaid
graph TD
    User["User Input / --riff"] -- "seed.py" --> LLM["Writer Model (Claude)"]
    LLM -- "System Prompt (seed.py:39-46)" --> Concepts["List of Concepts"]
    Concepts -- "Manual Selection" --> SeedFile["seed.txt (Root Directory)"]
    SeedFile -- "run_pipeline.py" --> Phase1["Phase 1: Foundation"]

    subgraph "Code Entity Space"
        SeedFile
        Phase1
    end
```

**Sources:** [[seed.py:27-56]()]; [[seed.py:59-95]()]; [[seed.py:118-147]()]

---

## 4. Launching the Pipeline

The full execution is managed by `run_pipeline.py`. This script orchestrates the four phases and manages the "Inner Loop" (modify → evaluate → keep/discard) [[WORKFLOW.md:102-103]()].

### Execution Commands
To start the entire process from the `seed.txt` file:
```bash
uv run python run_pipeline.py --from-scratch
```

### Pipeline Phase Overview
The pipeline progresses through these logical stages:

| Phase | Script / Logic | Key Output |
| :--- | :--- | :--- |
| **1. Foundation** | `run_pipeline.py --phase foundation` | World Bible, Character Registry, Outline |
| **2. Drafting** | `run_pipeline.py --phase drafting` | Raw Chapter Markdown files |
| **3. Revision** | `run_pipeline.py --phase revision` | Adversarial edits, Opus Review |
| **4. Export** | `run_pipeline.py --phase export` | PDF (via Tectonic), ePub, Audio |

### System Orchestration Diagram
This diagram maps the high-level workflow phases to the underlying script entities.

**Pipeline Orchestration Map**
```mermaid
graph LR
    subgraph "Orchestrator"
        Main["run_pipeline.py"]
    end

    subgraph "Phase 1: Foundation"
        Main --> P1["Foundation Logic"]
        P1 --> State["state.json"]
    end

    subgraph "Phase 2: Drafting"
        Main --> P2["draft_chapter.py"]
        P2 --> Chapters["chapters/*.md"]
    end

    subgraph "Phase 3: Revision"
        Main --> P3["adversarial_edit.py"]
        P3 --> P3b["review.py (Opus Loop)"]
    end

    subgraph "Phase 4: Export"
        Main --> P4["typeset/build_tex.py"]
        P4 --> PDF["manuscript.pdf"]
    end
```

**Sources:** [[WORKFLOW.md:22-30](); [WORKFLOW.md:34-48]()]

---

## 5. Manual Intervention and Tools

While the pipeline is designed to run "overnight" (the Inner Loop), developers can use manual tools for granular control [[WORKFLOW.md:102-108]()].

### Key Manual Commands
*   **Evaluation:** Score a specific chapter using `evaluate.py --chapter=N` [[WORKFLOW.md:57]()].
*   **Revision:** Generate a revision brief manually with `gen_brief.py --auto` [[WORKFLOW.md:67]()].
*   **Art:** Generate cover variants using `gen_art.py curate cover --n=6` [[WORKFLOW.md:74]()].

**Sources:** [[WORKFLOW.md:52-79]()]

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- PIPELINE.md
- README.md
- main.py
- program.md
- state.json

</details>



The `autonovel` framework is an autonomous pipeline designed to generate, draft, and revise full-length novels through a series of co-evolving layers and automated feedback loops. It mimics the recursive nature of human writing by treating a novel as a structured data object that must maintain internal consistency across multiple dimensions.

## The Five-Layer Novel Model

The core of the architecture is a five-layer stack. These layers represent different levels of abstraction, from high-level stylistic guardrails to granular prose. The pipeline ensures that changes in one layer propagate correctly to others, managed by a cross-cutting "Canon" layer.

| Layer | File | Description | Implementation Detail |
| :--- | :--- | :--- | :--- |
| **Layer 5: Voice** | `voice.md` | Style, tone, and vocabulary constraints. | Divided into Part 1 (permanent guardrails) and Part 2 (discovered per-novel exemplars) [program.md:9-9](). |
| **Layer 4: World** | `world.md` | Lore, magic systems, geography, and history. | Weights lore interconnection (e.g., magic affecting politics) at 40% of foundation score [PIPELINE.md:139-141](). |
| **Layer 3: Characters** | `characters.md` | Character registry, arcs, and relationships. | Defined by Wound/Want/Need/Lie and speech patterns [PIPELINE.md:126-126](). |
| **Layer 2: Outline** | `outline.md` | Chapter beats and foreshadowing map. | Includes a "foreshadowing ledger" to track plants and payoffs [PIPELINE.md:128-128](). |
| **Layer 1: Prose** | `chapters/ch_NN.md` | The actual narrative text. | Generated sequentially with context from previous/next chapters [PIPELINE.md:155-163](). |
| **Cross-Cut: Canon** | `canon.md` | The database of "Hard Facts." | Aggregates facts established during world-building and drafting to prevent hallucinations [program.md:83-85](). |

**Sources:** [program.md:16-23](), [PIPELINE.md:158-167](), [README.md:160-167]()

## The Three-Loop Execution Model

The pipeline operates through three distinct loops of increasing complexity. Each loop follows a "modify-evaluate-keep/discard" pattern inspired by [karpathy/autoresearch](https://github.com/karpathy/autoresearch) [README.md:7-8]().

### 1. The Inner Loop (Drafting)
The `run_drafts.py` orchestrator calls `draft_chapter.py` for each chapter in the `outline.md`.
- **Action**: Write prose based on current context.
- **Evaluation**: `evaluate.py --chapter=NN`.
- **Decision**: If `score > 6.0`, the chapter is kept and committed. Otherwise, it is discarded and retried (up to 5 times) [PIPELINE.md:165-165]().

### 2. The Outer Loop (Foundation & Revision)
Managed by `run_pipeline.py`, this loop focuses on document-level quality.
- **Foundation Phase**: Iterates on `world.md`, `characters.md`, and `outline.md` until `foundation_score > 7.5` and `lore_score > 7.0` [PIPELINE.md:122-122]().
- **Revision Phase**: Uses `adversarial_edit.py` and `reader_panel.py` to identify weaknesses across the whole manuscript [PIPELINE.md:188-193]().

### 3. The Review Loop (Opus Dual-Persona)
A high-level loop where the full manuscript is sent to a "literary critic" and "professor of fiction" (Claude Opus) via `review.py` [README.md:181-192](). It identifies structural monotony or character thinness that mechanical scorers miss.

**Sources:** [PIPELINE.md:103-200](), [README.md:35-56]()

## Data Flow and Code Entity Mapping

The following diagram bridges the "Natural Language Space" (the story concepts) with the "Code Entity Space" (the scripts and state management).

### Diagram: System Orchestration and State Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Seed["seed.txt (Concept)"]
        Lore["world.md (Lore)"]
        Prose["chapters/*.md (Prose)"]
    end

    subgraph "Code Entity Space"
        Orchestrator["run_pipeline.py"]
        Evaluator["evaluate.py"]
        State["state.json"]
        Git["Git (Rollback Mechanism)"]
        
        GenWorld["gen_world.py"]
        DraftChapter["draft_chapter.py"]
    end

    Seed --> Orchestrator
    Orchestrator --> GenWorld
    GenWorld --> Lore
    Lore --> DraftChapter
    DraftChapter --> Prose
    
    Prose --> Evaluator
    Evaluator --> State
    State -- "Score < Threshold" --> Git
    Git -- "git reset --hard" --> Orchestrator
    State -- "Score > Threshold" --> Orchestrator
```
**Sources:** [PIPELINE.md:37-68](), [program.md:34-43](), [state.json:1-11]()

## Git-as-Database Strategy

The framework utilizes a **branch-per-novel** strategy [PIPELINE.md:111-111](). The `master` branch contains only the reusable framework (tools and craft documents), while each novel is generated on its own branch (e.g., `autonovel/bells`) [README.md:12-16]().

- **State Persistence**: `state.json` tracks the current phase, scores, and "propagation debts" (inconsistencies that need fixing) [state.json:1-11]().
- **Atomic Rollbacks**: The pipeline uses `git_add_commit` on success and `git_reset_hard` on failure [PIPELINE.md:134-134](). This ensures that the `canon.md` and prose files never contain failed "hallucinations" or low-quality drafts.
- **Audit Log**: `results.tsv` provides a tabular history of every keep/discard decision and its associated score [PIPELINE.md:93-93]().

**Sources:** [PIPELINE.md:14-36](), [program.md:27-30](), [state.json:1-11]()

## State Management (`state.json`)

The `state.json` file is the central nervous system of the pipeline. It ensures that the orchestrator knows exactly where it is in the multi-day generation process.

| Key | Purpose |
| :--- | :--- |
| `phase` | Current stage (`foundation`, `drafting`, `revision`, `export`) [state.json:2-2](). |
| `iteration` | Number of loops completed in the current phase [state.json:4-4](). |
| `foundation_score` | The aggregate quality score of Layer 2-5 documents [state.json:5-5](). |
| `debts` | A list of required changes triggered by downstream writing (e.g., a chapter establishes a new magic rule that contradicts `world.md`) [program.md:122-127](). |

### Diagram: Layer Propagation and Debt Handling
```mermaid
graph TD
    subgraph "Upstream Layers"
        L5["voice.md"]
        L4["world.md"]
    end

    subgraph "Downstream Layers"
        L1["chapters/*.md"]
    end

    L4 -- "Lore Change" --> L1
    L1 -- "Writing Reveals Gap" --> Debt["state.json (debts)"]
    Debt -- "Triggers Revision" --> L4
    
    subgraph "Cross-Cutting"
        Canon["canon.md"]
    end
    
    L1 -- "Establish Fact" --> Canon
    Canon -- "Context Injection" --> L1
```
**Sources:** [program.md:113-127](), [PIPELINE.md:158-171](), [state.json:10-10]()

---

# Page: Pipeline Orchestration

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

# Page: Phase 1: Foundation

# Phase 1: Foundation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- MYSTERY.md
- canon.md
- characters.md
- gen_canon.py
- gen_characters.py
- gen_outline.py
- gen_outline_part2.py
- gen_world.py
- outline.md
- voice.md
- voice_fingerprint.py
- world.md

</details>



The Foundation phase is the architectural stage of the `autonovel` pipeline. Its purpose is to transform a high-level seed concept into a robust, internally consistent set of planning documents that provide the "ground truth" for the writing agents. This phase ensures that the novel has a distinct voice, a logical world, deep characters, and a structurally sound plot before a single chapter is drafted.

## The Foundation Loop

The pipeline operates on an iterative improvement loop. Foundation documents are generated, evaluated by a "Judge" model (typically GPT-4o or Claude 3.5 Opus), and regenerated or refined until they meet specific quantitative thresholds.

### Exit Criteria
The pipeline will not proceed to **Phase 2: First Draft** until the following scores are achieved:
*   **Foundation Score > 7.5**: A composite score measuring the quality of the World Bible, Character Registry, and Outline.
*   **Lore Score > 7.0**: A measure of internal consistency and depth within the generated world-building.

## Core Components and Data Flow

The foundation is built through a sequence of specialized generation scripts, each focusing on a specific pillar of the novel's architecture.

### 1. Voice Identity (`voice.md`)
The foundation begins with the **Voice Identity**. While Part 1 of `voice.md` contains universal "Guardrails" to prevent AI slop [voice.md:13-114](), Part 2 is generated specifically for the novel [voice.md:116-158](). It defines the tone, sentence rhythm, vocabulary register, and provides "Exemplar Passages" that serve as a tuning fork for all subsequent prose [voice.md:149-153]().

### 2. World Bible (`world.md`)
The `gen_world.py` script uses the seed and the voice profile to build the `world.md` file [gen_world.py:43-50](). It enforces **Sanderson’s Laws**, requiring hard rules for magic with explicit costs and limitations [gen_world.py:62-66]().
*   **Key Sections**: Cosmology, Tonal Law (Magic), Geography, Factions, and Internal Consistency Rules [world.md:1-27]().

### 3. Character Registry (`characters.md`)
`gen_characters.py` creates the `characters.md` file using the **Wound/Want/Need/Lie** framework [gen_characters.py:73-78](). It also implements **Sanderson’s Three Sliders** (Proactivity, Likability, Competence) to ensure compelling character arcs [gen_characters.py:66-71]().
*   **Dialogue Distinctiveness**: Every character is assigned a specific speech pattern across 8 dimensions (vocabulary level, sentence length, etc.) to ensure they pass the "no-tags test" [gen_characters.py:80-84]().

### 4. Outline and Foreshadowing (`outline.md`)
The outline is generated in two parts via `gen_outline.py` and `gen_outline_part2.py` to circumvent context window limits and ensure high-density plotting [gen_outline.py:1-135](), [gen_outline_part2.py:1-83]().
*   **Foreshadowing Ledger**: A table tracking at least 15 threads, ensuring that every "Plant" has a "Payoff" at least 3 chapters later [gen_outline.py:97-102]().
*   **Beat Sheets**: Uses "Save the Cat" beats and Dan Harmon’s Story Circle to structure 22-26 chapters [gen_outline.py:52-53]().

### 5. Canon Extraction (`canon.md`)
The `gen_canon.py` script acts as a "Continuity Editor" [gen_canon.py:28-33](). It parses `world.md` and `characters.md` to extract a flat database of falsifiable "Hard Facts" [gen_canon.py:44-47](). This file is used by the evaluator during Phase 2 to ensure the drafting agent never contradicts established lore [canon.md:1-9]().

## System Architecture: Foundation Generation

The following diagram illustrates how the generation scripts interact with the filesystem and the LLM to build the foundation.

**Foundation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Seed["seed.txt"]
        Craft["CRAFT.md"]
        Mystery["MYSTERY.md"]
    end

    subgraph "Code Entity Space (Scripts)"
        GW["gen_world.py"]
        GC["gen_characters.py"]
        GO1["gen_outline.py"]
        GO2["gen_outline_part2.py"]
        GCan["gen_canon.py"]
    end

    subgraph "Foundation Documents"
        World["world.md"]
        Chars["characters.md"]
        Voice["voice.md"]
        Outline["outline.md"]
        Canon["canon.md"]
    end

    Seed --> GW
    Voice --> GW
    Craft --> GW
    GW --> World

    Seed --> GC
    World --> GC
    Voice --> GC
    GC --> Chars

    Seed --> GO1
    World --> GO1
    Chars --> GO1
    Mystery --> GO1
    GO1 --> Outline

    Outline --> GO2
    GO2 --> Outline

    World --> GCan
    Chars --> GCan
    GCan --> Canon
```
**Sources:** [gen_world.py:43-50](), [gen_characters.py:42-50](), [gen_outline.py:40-50](), [gen_canon.py:40-42]()

## Implementation Detail: Voice Fingerprinting

The `voice_fingerprint.py` script provides a quantitative check on the foundation's prose style. It analyzes text against three "Vocabulary Wells" (Musical, Trade, Body) and measures structural metrics like sentence length variance (CV) and em-dash density [voice_fingerprint.py:17-58]().

**Prose Analysis Logic**
```mermaid
graph LR
    subgraph "voice_fingerprint.py"
        Analyze["analyze_chapter()"]
        Wells["Vocabulary Wells"]
        Sent["Sentence Analysis"]
        Para["Paragraph Analysis"]
    end

    Chapter["ch_XX.md"] --> Analyze
    Analyze --> Wells
    Analyze --> Sent
    Analyze --> Para

    Wells --> Mus["well_musical_pct"]
    Wells --> Tra["well_trade_pct"]
    Wells --> Bod["well_body_pct"]

    Sent --> CV["sentence_length_cv"]
    Sent --> Frag["fragments_pct"]

    Para --> AvgP["avg_paragraph_length"]
```
**Sources:** [voice_fingerprint.py:60-141]()

## Key Functions and Data Structures

### Extraction of Canon
The `call_writer` function in `gen_canon.py` uses a low temperature (0.2) to ensure high-fidelity extraction of facts without hallucination [gen_canon.py:27-38](). It formats the output into categories such as Geography, Timeline, and Magic System Rules [gen_canon.py:59-84]().

### The Mystery File
`MYSTERY.md` is a unique component of the foundation. It contains the "Author's Eyes Only" secrets that should not be provided to the writing agent during standard chapter drafting to prevent the LLM from "leaking" the reveal too early [MYSTERY.md:1-20](). It is only used by the `gen_outline.py` scripts to ensure the plot structure supports the eventual climax [gen_outline.py:58-59]().

### Sources:
*   [MYSTERY.md:1-20]()
*   [canon.md:1-69]()
*   [characters.md:1-14]()
*   [gen_canon.py:1-96]()
*   [gen_characters.py:1-148]()
*   [gen_outline.py:1-135]()
*   [gen_outline_part2.py:1-83]()
*   [gen_world.py:1-127]()
*   [outline.md:1-29]()
*   [voice.md:1-158]()
*   [voice_fingerprint.py:1-156]()
*   [world.md:1-27]()

---

# Page: Phase 2: First Draft

# Phase 2: First Draft

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- chapters/.gitkeep
- draft_chapter.py
- run_drafts.py

</details>



Phase 2 focuses on the sequential generation of the novel's manuscript. Unlike the foundation phase, which creates global reference documents, the drafting phase operates on a per-chapter basis. It utilizes a sliding context window to maintain narrative continuity while adhering to the constraints established in Phase 1.

## Functional Overview

The primary objective of Phase 2 is to transform the `outline.md` beats into full-length prose chapters. This process is managed by `draft_chapter.py`, which assembles a massive context window for the LLM writer. The system targets approximately 3,200 words per chapter [draft_chapter.py:110-110](), strictly enforcing a third-person limited POV [draft_chapter.py:111-111]().

### Context Window Assembly
To ensure the LLM maintains "canon" and "voice" across 20+ chapters, `draft_chapter.py` constructs a prompt containing:
1.  **Global Foundation**: `voice.md`, `world.md`, `characters.md`, and `canon.md` [draft_chapter.py:71-75]().
2.  **Immediate Outline**: The specific beats for the current chapter extracted from `outline.md` [draft_chapter.py:78-78]().
3.  **Look-Ahead**: The first few lines of the *next* chapter's outline to ensure a seamless transition [draft_chapter.py:79-79]().
4.  **Previous Tail**: The final 2,000 characters of the preceding chapter to maintain immediate prose continuity (tone, character position, and last-spoken dialogue) [draft_chapter.py:82-85]().

### Data Flow: Context to Prose
The following diagram illustrates how disparate foundation files are aggregated into a single prompt for the `AUTONOVEL_WRITER_MODEL`.

**Figure 1: Context Assembly for Chapter Drafting**
```mermaid
graph TD
    subgraph "Foundation Files"
        V["voice.md"]
        W["world.md"]
        C["characters.md"]
        O["outline.md"]
    end

    subgraph "Script: draft_chapter.py"
        EX1["extract_chapter_outline()"]
        EX2["extract_next_chapter_outline()"]
        PT["Previous Chapter Tail (last 2k chars)"]
        PROMPT["Final System/User Prompt"]
    end

    V --> PROMPT
    W --> PROMPT
    C --> PROMPT
    O --> EX1
    O --> EX2
    EX1 --> PROMPT
    EX2 --> PROMPT
    PT --> PROMPT

    PROMPT --> LLM["call_writer() (Sonnet 3.5)"]
    LLM --> CH["chapters/ch_XX.md"]
```
**Sources:** [draft_chapter.py:20-45](), [draft_chapter.py:70-88](), [draft_chapter.py:89-155]().

## Implementation Details

### Chapter Extraction Logic
The system uses regular expressions to isolate chapter-specific beats from the master outline. The function `extract_chapter_outline` searches for the header `### Ch {n}:` and captures all text until the subsequent chapter header or the foreshadowing ledger [draft_chapter.py:53-57](). This ensures the model only focuses on the immediate narrative tasks.

### The Writer Prompt
The writer prompt in `draft_chapter.py` is heavily engineered to prevent "AI-isms." It includes:
*   **Negative Constraints**: Explicitly forbids "triadic sensory lists," "He did not [verb]" constructions, and "thought about" filters [draft_chapter.py:124-132]().
*   **Sensory Requirements**: Mandates specific physical sensations (e.g., "needle behind left eye") over vague descriptions [draft_chapter.py:114-115]().
*   **Structural Variation**: Demands varied paragraph lengths and prohibits ending chapters in the same manner as previous ones [draft_chapter.py:137-142]().

### Batch Execution and State Management
`run_drafts.py` orchestrates the drafting of multiple chapters in sequence. It manages the `state.json` file to track progress and performs automated git commits after each successful draft [run_drafts.py:75-83]().

**Sources:** [draft_chapter.py:53-66](), [draft_chapter.py:109-153](), [run_drafts.py:39-84]().

## Quality Control and Thresholds

Every drafted chapter undergoes an immediate evaluation loop. The pipeline uses a combination of mechanical "slop" checks and LLM-based judging.

### Scoring and Retry Logic
1.  **Mechanical Check**: `run_drafts.py` calls `slop_check` to identify Tier 1 banned words and "AI-tells" [run_drafts.py:12-14]().
2.  **LLM Judge**: Selected chapters (typically midpoints and finales) are passed to `evaluate.py` for a `spot_eval` [run_drafts.py:25-31]().
3.  **The 6.0 Threshold**: A chapter is considered successful if its `overall_score` exceeds **6.0**. If a chapter falls below this threshold, it is flagged for retry [run_drafts.py:67-68]().
4.  **Fallback**: The system allows up to 5 attempts per chapter. If the threshold is not met after 5 retries, a "forced-keep" fallback is triggered to prevent the pipeline from stalling, though the failure is logged in `results.tsv`.

### Code-to-Entity Mapping
This diagram maps the Python functions and variables to the logical drafting steps.

**Figure 2: Drafting and Evaluation Loop**
```mermaid
sequenceDiagram
    participant R as run_drafts.py
    participant D as draft_chapter.py
    participant E as evaluate.py
    participant S as state.json

    R->>D: main(chapter_num)
    D->>D: call_writer(prompt)
    D-->>R: Save ch_XX.md
    R->>R: pattern_check() (regex counts)
    R->>E: slop_score() (mechanical)
    R->>E: spot_eval() (LLM Judge)
    alt Score < 6.0
        R->>D: Retry drafting (up to 5x)
    else Score >= 6.0
        R->>S: update chapters_drafted
        R->>R: git_add_commit()
    end
```
**Sources:** [run_drafts.py:12-31](), [run_drafts.py:45-83](), [draft_chapter.py:157-165]().

## Summary Table: Phase 2 Constraints

| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **POV** | Third-person limited, locked to POV character | [draft_chapter.py:34-34]() |
| **Word Count** | Target ~3,200 words | [draft_chapter.py:110-110]() |
| **Context** | 2k char tail from previous chapter | [draft_chapter.py:85-85]() |
| **Prose Style** | No banned words, no AI-tells, vary sentence length | [draft_chapter.py:117-119]() |
| **Retry Limit** | 5 attempts (standard pipeline config) | Phase 2 Logic |
| **Success Exit** | `chapter_score > 6.0` | [run_drafts.py:67-67]() |

**Sources:** [draft_chapter.py:1-168](), [run_drafts.py:1-95]().

---

# Page: Phase 3: Revision

# Phase 3: Revision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- adversarial_edit.py
- apply_cuts.py
- build_arc_summary.py
- build_outline.py
- compare_chapters.py
- gen_brief.py
- gen_revision.py
- reader_panel.py
- review.py

</details>



The Revision phase is the final architectural loop of the `autonovel` pipeline. It transforms a raw first draft into a polished manuscript through a multi-stage process of adversarial editing, structural feedback from a simulated reader panel, and deep literary review. This phase focuses on "cutting the fat," resolving pacing issues, and ensuring thematic consistency across the entire novel arc.

## The Revision Pipeline

The revision process operates in two primary modes: **Phase 3a (Iterative Chapter Refinement)** and **Phase 3b (The Opus Review Loop)**.

### Phase 3a: Iterative Refinement
This stage uses a combination of mechanical and LLM-driven tools to identify and fix weaknesses in individual chapters.

1.  **Adversarial Editing**: `adversarial_edit.py` acts as a "ruthless editor" tasked with finding 500+ words to cut or rewrite per chapter [adversarial_edit.py:3-7]().
2.  **Applying Cuts**: `apply_cuts.py` programmatically removes identified "fat," "redundant," or "over-explain" passages using fuzzy whitespace matching to ensure manuscript integrity [apply_cuts.py:43-76]().
3.  **Brief Generation**: `gen_brief.py` aggregates feedback from the Reader Panel and adversarial logs to create a specific "Revision Brief" for a chapter [gen_brief.py:173-196]().
4.  **Chapter Rewriting**: `gen_revision.py` takes the brief and the existing draft to produce a full rewrite, maintaining continuity by looking at the "tail" of the previous chapter and the "head" of the next [gen_revision.py:51-59]().

### Phase 3b: The Opus Review Loop
Once chapters are refined, the full manuscript is sent to `review.py` for a holistic evaluation by Claude Opus [review.py:26-36](). This script employs a dual-persona approach (Literary Critic and Professor of Fiction) to identify high-level structural defects [review.py:5-8]().

### Revision Data Flow
The following diagram illustrates how a chapter moves from a first draft to a revised state.

**Chapter Revision Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CH_DRAFT["Chapter Draft (ch_XX.md)"]
        VOICE["voice.md"]
        WORLD["world.md"]
        BRIEF["Revision Brief"]
    end

    subgraph "Code Entity Space"
        AD_EDIT["adversarial_edit.py"]
        AP_CUTS["apply_cuts.py"]
        GEN_BRIEF["gen_brief.py"]
        GEN_REV["gen_revision.py"]
        LOGS["edit_logs/chXX_cuts.json"]
    end

    CH_DRAFT --> AD_EDIT
    AD_EDIT --> LOGS
    LOGS --> AP_CUTS
    AP_CUTS --> CH_DRAFT
    
    LOGS --> GEN_BRIEF
    GEN_BRIEF --> BRIEF
    
    BRIEF --> GEN_REV
    VOICE --> GEN_REV
    WORLD --> GEN_REV
    GEN_REV --> CH_DRAFT
```
Sources: [adversarial_edit.py:22-24](), [apply_cuts.py:18-20](), [gen_brief.py:18-23](), [gen_revision.py:46-59]()

---

## Adversarial Editing and Automated Cuts

The adversarial editing pass is designed to reveal the weakest parts of the prose by forcing the LLM to justify removals.

### Classification of Cuts
The `adversarial_edit.py` script classifies every suggested cut into one of six categories:
| Type | Description |
| :--- | :--- |
| `FAT` | Adds nothing; removable with no loss [adversarial_edit.py:102](). |
| `REDUNDANT` | Restates what has already been shown [adversarial_edit.py:103](). |
| `OVER-EXPLAIN` | Narrator explaining what the scene demonstrated [adversarial_edit.py:104](). |
| `GENERIC` | Cliché or non-specific fantasy diction [adversarial_edit.py:105](). |
| `TELL` | Naming an emotion instead of showing it [adversarial_edit.py:106](). |
| `STRUCTURAL` | Paragraphs that disrupt pacing [adversarial_edit.py:107](). |

### Mechanical Application
`apply_cuts.py` performs the actual file modifications. It uses a `find_and_remove` function that first attempts an exact match, and if that fails, falls back to a normalized whitespace regex pattern to handle minor LLM formatting discrepancies [apply_cuts.py:43-76](). It also includes a `collapse_blank_lines` utility to clean up the manuscript after multiple deletions [apply_cuts.py:79-81]().

Sources: [adversarial_edit.py:101-108](), [apply_cuts.py:43-81]()

---

## Reader Panel and Consensus

To evaluate the full arc without exhausting context windows, `build_arc_summary.py` creates a condensed version of the novel containing the first/last 150 words of each chapter, key dialogue, and a model-generated 3-sentence summary [build_arc_summary.py:38-50]().

### Simulated Personas
`reader_panel.py` runs four distinct personas against this arc summary:
*   **The Editor**: Focuses on subtext and sentence-level craft [reader_panel.py:25-37]().
*   **The Genre Reader**: Focuses on pacing and worldbuilding payoff [reader_panel.py:38-50]().
*   **The Writer**: Focuses on structural beats and foreshadowing [reader_panel.py:51-63]().
*   **The First Reader**: Provides visceral, emotional feedback [reader_panel.py:64-76]().

The system identifies **disagreements** between these readers (e.g., if the Editor loves a scene but the Genre Reader finds it boring), as these represent the most critical areas for human-in-the-loop or automated intervention [reader_panel.py:155-161]().

Sources: [build_arc_summary.py:3-6](), [reader_panel.py:24-77]()

---

## Stopping Conditions and Plateau Detection

The revision loop is not infinite. `review.py` implements a `should_stop` function to determine when the manuscript has reached sufficient quality.

**Review & Stopping Logic**
```mermaid
graph TD
    subgraph "Evaluation Metrics"
        STARS["Star Rating (1-5)"]
        MAJOR["Major Defects Count"]
        QUALIFIED["Qualified/Hedged Items"]
    end

    subgraph "Logic: review.py"
        PARSE["parse_review()"]
        STOP["should_stop()"]
    end

    PARSE --> STARS
    PARSE --> MAJOR
    PARSE --> QUALIFIED
    
    STARS -- ">= 4.0" --> STOP
    MAJOR -- "== 0" --> STOP
    QUALIFIED -- "> 50%" --> STOP
```
Sources: [review.py:185-200]()

### Criteria for Completion
A novel is considered "done" when it meets one of the following criteria:
1.  **Star Rating**: The Literary Critic awards the manuscript 4 or more stars [review.py:189]().
2.  **Defect Resolution**: There are zero "major" unqualified defects remaining [review.py:190]().
3.  **Diminishing Returns**: More than half of the "Professor" suggestions are "qualified" or "hedged" (e.g., "this is a small complaint" or "this works but..."), signaling that further revision may result in "The Stability Trap" where changes no longer improve the work [review.py:150-156, 191]().

Sources: [review.py:106-112, 150-156, 185-200]()

---

# Page: Phase 4: Export

# Phase 4: Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- audiobook_voices.json
- gen_art.py
- gen_art_directions.py
- gen_audiobook.py
- gen_audiobook_script.py
- gen_cover_composite.py
- gen_cover_print.py
- landing/index.html
- typeset/build_tex.py
- typeset/epub_back_cover.md
- typeset/epub_colophon.md
- typeset/epub_front_matter.md
- typeset/epub_metadata.yaml
- typeset/epub_style.css
- typeset/novel.tex

</details>



The Export phase is the final stage of the `autonovel` pipeline. It transforms the refined manuscript into consumer-ready formats, including a typeset PDF (via LaTeX), an ePub ebook, a high-fidelity audiobook with character-specific voices, and a promotional landing page. This phase also includes an automated art pipeline for generating covers, chapter ornaments, and maps.

## Art Pipeline

The art pipeline uses the **Nano Banana 2** model via the `fal.ai` API to generate a consistent visual identity for the novel. It follows a curation-first workflow where the system derives a style, generates variants, and a human (or automated process) picks the reference for batch generation.

### Visual Style Derivation
The process begins with `gen_art.py` analyzing `world.md` and `voice.md` to create a `visual_style.json` [gen_art.py:165-213](). This file defines the color palette, texture, mood, and specific concepts for covers and ornaments [gen_art.py:183-197]().

### Curation and Refinement
1.  **Curation**: `gen_art_directions.py` generates radically different concepts (e.g., abstract vs. figurative) to avoid local minima in AI generation [gen_art_directions.py:44-76]().
2.  **Picking**: Once a variant is selected, it is saved to `picks.json` [gen_art.py:149-151]().
3.  **Batching**: The system then generates all chapter ornaments based on the reference style [gen_art.py:13-14]().
4.  **Vectorization**: Ornaments are converted to SVG/PDF for high-quality printing [gen_art.py:18-22]().

### Cover Composition
The system produces two types of covers:
*   **Digital/ePub**: `gen_cover_composite.py` uses `Pillow` to overlay crisp typography (EB Garamond) on top of generated art, avoiding AI "gibberish" text [gen_cover_composite.py:58-175]().
*   **Print-Ready**: `gen_cover_print.py` creates a full wrap (front, spine, back) based on page count and printer specifications (Lulu/KDP) [gen_cover_print.py:23-80]().

**Art Pipeline Data Flow**
| Entity | Role | Source |
| :--- | :--- | :--- |
| `gen_art.py` | Orchestrates generation and API calls to fal.ai | [gen_art.py:1-23]() |
| `gen_art_directions.py` | LLM-driven creative direction for variants | [gen_art_directions.py:1-5]() |
| `visual_style.json` | Central configuration for novel aesthetics | [gen_art.py:45]() |
| `gen_cover_composite.py` | Typography engine for digital covers | [gen_cover_composite.py:2-11]() |

Sources: [gen_art.py:1-213](), [gen_art_directions.py:1-165](), [gen_cover_composite.py:1-175](), [gen_cover_print.py:1-112]()

---

## Typesetting and eBook Generation

Autonovel produces professional-grade print and digital files using `tectonic` (LaTeX) and `pandoc`.

### LaTeX Typesetting
`typeset/build_tex.py` assembles the final manuscript. Key features include:
*   **Smart Typography**: Converts Markdown to LaTeX, handling escapes and converting straight quotes to curly "smart" quotes [typeset/build_tex.py:17-48]().
*   **Drop Caps**: The `make_drop_cap` function uses the `lettrine` package to style the opening of each chapter [typeset/build_tex.py:50-91]().
*   **Ornaments**: Automatically inserts the correct chapter ornament (preferring PDF/vector versions) at the head of each chapter [typeset/build_tex.py:112-130]().

### ePub Output
The ePub is generated using a combination of metadata YAML, custom CSS, and front/back matter templates [typeset/epub_metadata.yaml](), [typeset/epub_style.css]().
*   **Colophon**: Includes automated attribution to the Hermes Agent [typeset/epub_colophon.md:7-15]().
*   **Front Matter**: Standardized title and author pages [typeset/epub_front_matter.md:1-20]().

Sources: [typeset/build_tex.py:1-139](), [typeset/epub_colophon.md:1-16](), [typeset/epub_front_matter.md:1-20]()

---

## Audiobook Production

The audiobook pipeline uses **ElevenLabs** to produce a multi-voice dramatized narration.

### Script Parsing
`gen_audiobook_script.py` uses Claude to transform chapter text into a JSON script. It identifies speakers, tags narration as `NARRATOR`, and adds emotional delivery tags (e.g., `[whisper]`, `[tense]`) [gen_audiobook_script.py:101-128]().

### Voice Mapping
Voice assignments are managed in `audiobook_voices.json`. Each character is mapped to a specific ElevenLabs `voice_id` based on their personality description [audiobook_voices.json:1-72]().

### Audio Generation
`gen_audiobook.py` handles the API orchestration:
1.  **Chunking**: Splits scripts into chunks under the 5,000 character limit while keeping dialogue exchanges together [gen_audiobook.py:70-134]().
2.  **Synthesis**: Calls the `text_to_dialogue` endpoint with the mapped voices [gen_audiobook.py:171-177]().
3.  **Retry Logic**: Implements a 3-attempt backoff for API stability [gen_audiobook.py:169-184]().

**Audiobook System Architecture**
```mermaid
graph TD
    subgraph "Scripting Space"
        CH["ch_XX.md"] --> G_SCRIPT["gen_audiobook_script.py"]
        G_SCRIPT --> S_JSON["chXX_script.json"]
    end

    subgraph "Synthesis Space"
        S_JSON --> G_AUDIO["gen_audiobook.py"]
        VOICES["audiobook_voices.json"] --> G_AUDIO
        G_AUDIO --> ELEVEN["ElevenLabs API"]
        ELEVEN --> CH_MP3["chapter_XX.mp3"]
    end
    
    style G_SCRIPT stroke-dasharray: 5 5
    style G_AUDIO stroke-dasharray: 5 5
```
Sources: [gen_audiobook_script.py:1-162](), [gen_audiobook.py:1-200](), [audiobook_voices.json:1-72]()

---

## Landing Page

The final output is a responsive HTML landing page (`landing/index.html`).

*   **Visuals**: Uses a fixed background art layer with low opacity to showcase the novel's aesthetic [landing/index.html:21-28]().
*   **Typography**: Implements a dual-font system with **Bebas Neue** for headings and **EB Garamond** for body text [landing/index.html:8-15]().
*   **Call to Action**: Provides download buttons for PDF, ePub, and Audiobook formats [landing/index.html:128-163]().

**Code-to-Visual Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        CSS[".hero-title .title-main"]
        HTML["index.html"]
        ART["cover_bg.png"]
    end

    subgraph "Landing Page Output"
        TITLE["Novel Title (Bebas Neue)"]
        LAYOUT["Main Layout (CSS Grid)"]
        BG["Background Art (Opacity 0.15)"]
    end

    CSS --> TITLE
    HTML --> LAYOUT
    ART --> BG
```
Sources: [landing/index.html:1-252]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- evaluate.py
- reader_panel.py
- results.tsv

</details>



The **Evaluation System** is the critical feedback loop of the `autonovel` pipeline, ensuring that machine-generated prose meets high literary standards. Rather than relying on a single metric, the system employs a multi-layered approach that combines deterministic "mechanical" checks, high-reasoning LLM "judges," and a panel of diverse simulated reader personas.

Quality is enforced through strict exit criteria (e.g., a chapter must score > 6.0 to proceed) and an iterative "evaluate-keep/discard" loop managed by the core orchestrator.

## Evaluation Architecture

The system transitions from low-level token analysis to high-level narrative arc critique. This process is primarily handled by two scripts: `evaluate.py` (for granular scoring) and `reader_panel.py` (for holistic review).

### The Three Tiers of Quality Control

| Tier | Method | Entity | Purpose |
| :--- | :--- | :--- | :--- |
| **Mechanical** | Regex & Heuristics | `evaluate.py` | Detects "AI slop," banned words, and structural tics. |
| **Analytical** | LLM Judge (Opus) | `evaluate.py` | Scores specific documents (World, Characters, Chapters) against rubrics. |
| **Holistic** | Persona Panel | `reader_panel.py` | Evaluates the full novel arc for momentum, emotional resonance, and "truth." |

### Evaluation Flow Diagram

The following diagram illustrates how a generated chapter moves through the evaluation entities within the `Code Entity Space`.

```mermaid
graph TD
    subgraph "Natural Language Space (Input/Output)"
        [Chapter_Prose] --> [Final_Score]
        [Final_Score] --> [Decision_Keep_Discard]
    end

    subgraph "Code Entity Space (Evaluation Logic)"
        [Chapter_Prose] --> SLOP["evaluate.py:slop_score()"]
        SLOP --> |"Deductions"| JUDGE["evaluate.py:call_judge()"]
        
        subgraph "Mechanical Checks"
            SLOP --> T1["TIER1_BANNED"]
            SLOP --> T2["TIER2_SUSPICIOUS"]
            SLOP --> CV["sentence_length_cv"]
        end

        JUDGE --> |"Uses"| MODEL["AUTONOVEL_JUDGE_MODEL"]
        JUDGE --> |"Logs to"| LOGS["eval_logs/"]
    end

    JUDGE --> [Final_Score]
```
**Sources:** [evaluate.py:123-133](), [evaluate.py:34-42](), [evaluate.py:47-60]()

## Core Components

### 1. Mechanical Scorer and LLM Judge
The primary gatekeeper for the pipeline is `evaluate.py`. It serves as a "black box" that the generation agents cannot see, preventing them from simply "gaming" the prompt. It performs two distinct roles:
*   **Mechanical Slop Detection**: Uses lists like `TIER1_BANNED` and `FICTION_AI_TELLS` to penalize prose that sounds "too much like an AI" (e.g., overuse of "delve," "tapestry," or "a sense of...") [evaluate.py:47-104]().
*   **LLM Judge**: Utilizes a high-reasoning model (typically Claude 3.5 Opus) to provide a numeric score and qualitative feedback based on the narrative frameworks in `CRAFT.md`.

For details on the specific regex patterns and scoring formulas, see [evaluate.py: Mechanical Scorer and LLM Judge](#3.1).

### 2. Reader Panel and Opus Review
While `evaluate.py` focuses on the "parts," the Reader Panel focuses on the "whole." 
*   **The Panel**: `reader_panel.py` instantiates four distinct personas—**The Editor**, **The Genre Reader**, **The Writer**, and **The First Reader**—to critique the full manuscript arc [reader_panel.py:24-77]().
*   **Consensus & Disagreement**: The system identifies "editorial decisions" by finding where these personas disagree (e.g., the Editor hates a scene that the Genre Reader loves) [reader_panel.py:155-161]().
*   **Opus Review**: A final, deep-dive review conducted by `review.py` to ensure the novel doesn't just "work" but is "alive."

For details on persona prompts and consensus extraction, see [Reader Panel and Opus Review](#3.2).

## Data Logging and Results

Every evaluation event is recorded to provide a historical view of the novel's improvement over time.
*   **`results.tsv`**: A tab-separated file tracking the `timestamp`, `phase`, `score`, and whether the output was `keep` or `discard` [results.tsv:1-2]().
*   **`eval_logs/`**: Detailed JSON exports of every LLM judge interaction, including the full prompt, the raw response, and the final parsed scores [evaluate.py:41-42]().

### Evaluation Data Relationship

```mermaid
erDiagram
    PIPELINE ||--o{ RESULTS_TSV : "logs"
    PIPELINE ||--o{ EVAL_LOGS : "writes"
    EVALUATE_PY ||--|| RESULTS_TSV : "updates"
    READER_PANEL_PY ||--o{ EVAL_LOGS : "contributes"

    RESULTS_TSV {
        string timestamp
        string phase
        float score
        string keep_discard
    }

    EVAL_LOGS {
        json raw_response
        string model_used
        list slop_hits
    }
```
**Sources:** [results.tsv:1-2](), [evaluate.py:10-14](), [evaluate.py:41-42]()

## Scoring Thresholds

The pipeline uses hard thresholds to determine if the agent should retry a generation or proceed to the next chapter.

| Phase | Target Metric | Threshold | Action on Failure |
| :--- | :--- | :--- | :--- |
| **Foundation** | `foundation_score` | > 7.5 | Re-generate World/Characters/Outline |
| **Foundation** | `lore_score` | > 7.0 | Re-generate World/Characters/Outline |
| **First Draft** | `chapter_score` | > 6.0 | Retry chapter (up to 5 times) |

**Sources:** [evaluate.py:12-14](), [evaluate.py:123-133]()

---

# Page: evaluate.py: Mechanical Scorer and LLM Judge

# evaluate.py: Mechanical Scorer and LLM Judge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ANTI-PATTERNS.md
- ANTI-SLOP.md
- evaluate.py

</details>



The `evaluate.py` script serves as the primary quality control mechanism for the `autonovel` pipeline. It combines deterministic regex-based scanning with high-reasoning LLM evaluation to score narrative foundations, individual chapters, and the completed manuscript. It is designed to be a "black box" for the agent, meaning the human developer tunes the evaluation criteria in this file to define "good" writing, which the autonomous agent then strives to satisfy.

## Mechanical Scorer Implementation

The mechanical scorer performs "slop detection" without requiring an LLM. It identifies statistical anomalies and linguistic "tells" that are overrepresented in AI-generated fiction compared to human prose.

### Lexical and Structural Tiers
The scorer categorizes problematic language into three tiers and specific fiction-related patterns:

| Category | Description | Implementation |
| :--- | :--- | :--- |
| **Tier 1: Banned** | Words that almost never appear in casual human writing (e.g., "delve", "tapestry"). | `TIER1_BANNED` list [evaluate.py:47-52]() |
| **Tier 2: Suspicious** | Fine in isolation but problematic in clusters (e.g., "robust", "intricate"). | `TIER2_SUSPICIOUS` list [evaluate.py:54-60]() |
| **Tier 3: Filler** | Reflexive LLM verbal tics (e.g., "It's worth noting that"). | `TIER3_FILLER` regex [evaluate.py:62-80]() |
| **Fiction Tells** | Prose clichés (e.g., "a sense of...", "the weight of..."). | `FICTION_AI_TELLS` regex [evaluate.py:88-104]() |
| **Structural Tics** | Rhetorical formulas (e.g., "Not just X, but Y"). | `STRUCTURAL_AI_TICS` regex [evaluate.py:107-114]() |

### Heuristic Metrics
Beyond word lists, `evaluate.py` calculates several structural metrics to determine the "humanity" of the text:

1.  **Sentence Length Variation (CV):** Calculates the coefficient of variation for sentence lengths. Low variation indicates "flat" AI writing; higher variation suggests more natural prose [evaluate.py:169-180]().
2.  **Em-Dash Density:** Measures occurrences of `—` or `--` per 1000 words to detect overuse [evaluate.py:165-167]().
3.  **Transition Opener Ratio:** Tracks the percentage of paragraphs starting with transition words like "However" or "Furthermore" [evaluate.py:181-187]().
4.  **Telling Patterns:** Uses regex to find instances where the narrator explicitly states an emotion (e.g., "he felt angry") instead of showing it through action [evaluate.py:116-120]().

**Sources:** [evaluate.py:45-121](), [evaluate.py:123-195](), [ANTI-SLOP.md:9-105](), [ANTI-PATTERNS.md:12-166]()

---

## LLM Judge: The "Harsh Critic"

While the mechanical scorer catches surface-level slop, the LLM Judge (configured to use `AUTONOVEL_JUDGE_MODEL`, typically Claude 3.5 Opus) evaluates high-level narrative structure, character consistency, and thematic depth.

### Evaluation Modes
The judge operates in three distinct modes depending on the pipeline phase:

1.  **Foundation Phase (`--phase=foundation`):** Scores the world-building, characters, and outline. It checks for "Stability Traps" and ensures the world bible is operationalizable for a writer [evaluate.py:321-344]().
2.  **Chapter Phase (`--chapter=N`):** Evaluates a specific chapter against the previous chapter's "tail" and the overall voice fingerprint. It focuses on pacing, dialogue naturalism, and "Show, Don't Tell" [evaluate.py:346-376]().
3.  **Full Novel Phase (`--full`):** Reviews the entire manuscript for character arcs, foreshadowing resolution, and thematic cohesion [evaluate.py:378-403]().

### Data Flow: From Text to Score
The following diagram illustrates how `evaluate.py` processes a chapter through both the mechanical and LLM layers.

**Diagram: Chapter Evaluation Pipeline**
```mermaid
graph TD
    "Input: Chapter Markdown" --> "slop_score()"
    subgraph "Mechanical Scorer"
        "slop_score()" --> "Tier Scanner"
        "slop_score()" --> "Heuristic Engine"
        "Tier Scanner" --> "Hits (Tier 1/2/3)"
        "Heuristic Engine" --> "Sentence CV / Em-Dash"
    end
    
    "Input: Chapter Markdown" --> "evaluate_chapter()"
    subgraph "LLM Judge (Opus)"
        "evaluate_chapter()" --> "Context Assembly"
        "Context Assembly" --> "CRAFT.md / ANTI-SLOP.md"
        "Context Assembly" --> "Chapter Text"
        "CRAFT.md / ANTI-SLOP.md" --> "System Prompt"
        "Chapter Text" --> "System Prompt"
        "System Prompt" --> "Claude API Call"
        "Claude API Call" --> "JSON Parser"
    end
    
    "Hits (Tier 1/2/3)" --> "Final Report"
    "Sentence CV / Em-Dash" --> "Final Report"
    "JSON Parser" --> "Final Report"
    "Final Report" --> "eval_logs/<timestamp>.json"
```
**Sources:** [evaluate.py:123-195](), [evaluate.py:346-376](), [evaluate.py:433-470]()

---

## Output Formats and Logs

Every evaluation produces a structured JSON log in the `eval_logs/` directory. This log is used by `run_pipeline.py` to decide whether to `git commit` the work or `git reset` and retry.

### Score Structure
The output contains both the mechanical findings and the LLM's qualitative rubric:

```json
{
  "timestamp": "2023-10-27T10:00:00",
  "target": "chapter_5",
  "mechanical": {
    "slop_penalty": 1.2,
    "tier1_hits": [["delve", 1]],
    "sentence_length_cv": 0.65,
    "em_dash_density": 4.2
  },
  "llm_judge": {
    "score": 7.8,
    "reasoning": "Strong character voice, but the 'Over-Explain' pattern is present in paragraph 4.",
    "rubric_breakdown": {
      "pacing": 8,
      "voice": 9,
      "show_dont_tell": 6
    }
  }
}
```

### System Entity Mapping
The following diagram maps the logical evaluation concepts to their specific code implementations within `evaluate.py`.

**Diagram: Code Entity Map**
```mermaid
classDiagram
    class Global_Configs {
        +TIER1_BANNED
        +FICTION_AI_TELLS
        +STRUCTURAL_AI_TICS
        +TELLING_PATTERNS
    }
    class Scorer_Functions {
        +slop_score(text)
        +calculate_cv(lengths)
    }
    class LLM_Interface {
        +call_judge_llm(prompt, context)
        +evaluate_foundation(docs)
        +evaluate_chapter(text, context)
        +evaluate_full_novel(manuscript)
    }
    class CLI_Harness {
        +main()
        +argparse
    }

    CLI_Harness --> LLM_Interface : "dispatches based on --phase/--chapter"
    LLM_Interface --> Scorer_Functions : "combines mechanical data into prompt"
    Scorer_Functions --> Global_Configs : "uses regex/word lists"
```
**Sources:** [evaluate.py:25-121](), [evaluate.py:123-195](), [evaluate.py:321-420](), [evaluate.py:475-530]()

## Usage and Integration
The evaluation script is called by `run_pipeline.py` during the iteration loops. If a chapter score falls below the threshold (e.g., `6.0`), the pipeline triggers a retry. The thresholds are defined in the orchestration logic but are informed by the scoring ranges established in `evaluate.py`.

*   **Foundation Threshold:** `> 7.5` for the world bible/outline [evaluate.py:321-344]().
*   **Chapter Threshold:** `> 6.0` for individual drafts [evaluate.py:346-376]().

**Sources:** [evaluate.py:5-14](), [evaluate.py:475-530]()

---

# Page: Reader Panel and Opus Review

# Reader Panel and Opus Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- compare_chapters.py
- reader_panel.py
- review.py

</details>



The **Reader Panel** and **Opus Review** represent the final layers of the `autonovel` evaluation stack. While previous phases rely on mechanical scoring and chapter-level LLM judging, Phase 3b shifts to holistic, multi-persona, and deep-context analysis. This phase uses a panel of four distinct reader personas to find consensus on structural issues and a high-context Claude Opus review to simulate professional literary criticism.

## Reader Panel (reader_panel.py)

The reader panel simulates a "focus group" of four specialized personas to evaluate the novel as a complete arc rather than a collection of chapters [reader_panel.py:3-5](). This process identifies "editorial decision points" where different reader types disagree or converge on a specific flaw.

### Personas and Implementation
The `READERS` dictionary defines four distinct system prompts [reader_panel.py:24-77]():

| Persona | Name | Focus Area | Style |
| :--- | :--- | :--- | :--- |
| `editor` | The Editor | Prose texture, subtext, voice consistency, and "earned" moments. | Precise, professional. |
| `genre_reader` | The Genre Reader | Pacing, worldbuilding payoff, mystery, and "page-turning" quality. | Blunt, enthusiast. |
| `writer` | The Writer | Structure, beats, foreshadowing, and the "gap" between attempt and achievement. | Craft-oriented. |
| `first_reader` | The First Reader | Emotional resonance, confusion, and raw reading experience. | Non-analytical, honest. |

### Data Flow and Consensus Extraction
Because full manuscripts often exceed context limits for four simultaneous runs, the panel evaluates an `arc_summary` which includes chapter summaries, opening/closing passages, and key dialogue [reader_panel.py:79-84]().

1.  **Persona Execution**: `call_reader()` sends the arc summary to the `AUTONOVEL_JUDGE_MODEL` (typically Claude Opus) with a high temperature (0.7) to encourage distinct personality [reader_panel.py:113-124]().
2.  **Structured Feedback**: Readers respond with JSON covering `momentum_loss`, `earned_ending`, `cut_candidate`, `missing_scene`, and `thinnest_character` [reader_panel.py:89-110]().
3.  **Disagreement Mapping**: The `find_disagreements()` function parses responses to find where multiple readers point to the same chapter for different reasons (e.g., the Editor hates the prose in Ch 12, while the Genre Reader finds it slow) [reader_panel.py:155-163]().

**Sources:** [reader_panel.py:24-110](), [reader_panel.py:113-163]()

## Deep Manuscript Review (review.py)

The `review.py` module performs a "Phase 3b" deep review by sending the entire concatenated manuscript to Claude Opus [review.py:5-7](). This utilizes the 200k+ context window to perform two specific roles: a **Literary Critic** and a **Professor of Fiction** [review.py:34-36]().

### Review Personas
*   **Literary Critic**: Provides a high-level "newspaper style" review, including a star rating (1-5) [review.py:100-111]().
*   **Professor of Fiction**: Provides numbered, actionable craft suggestions categorized by severity (major/minor) and type (compression, addition, mechanical, structural) [review.py:115-148]().

### Technical Implementation: Opus Manuscript Review
The manuscript is built by concatenating all files in the `chapters/` directory [review.py:78-92]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Manuscript.md (Full Text)"]
        B["Literary Critic Review"]
        C["Professor's Actionable Items"]
    end

    subgraph "Code Entity Space"
        D["build_manuscript()"]
        E["call_opus()"]
        F["parse_review()"]
        G["should_stop()"]
    end

    A --> D
    D --> E
    E --> B
    E --> C
    B --> F
    C --> F
    F --> G
    G -- "False" --> H["Continue Revision Loop"]
    G -- "True" --> I["Exit Phase 3b"]
```
**Sources:** [review.py:34-60](), [review.py:78-92](), [review.py:95-182]()

### Stopping Conditions
The pipeline uses the `should_stop()` function to determine if the novel has reached "diminishing returns" [review.py:185-192](). The novel is considered complete if:
1.  **Star Rating**: The Critic awards 4 or more stars [review.py:193]().
2.  **Severity**: There are no "major" unqualified items remaining [review.py:195]().
3.  **Hedging**: More than 50% of the Professor's suggestions are "qualified" or "hedged" (e.g., "this is a minor point," or "thematically coherent as is") [review.py:196]().

**Sources:** [review.py:185-197]()

## Comparative Ranking (compare_chapters.py)

To ensure the best versions of chapters survive the revision process, `compare_chapters.py` runs a "Swiss-style tournament" [compare_chapters.py:131-132]().

### Elo Rating System
Chapters are assigned an initial Elo of 1500 [compare_chapters.py:134](). The system runs 4 rounds of pairings where the `JUDGE_MODEL` picks a winner between two chapters [compare_chapters.py:138-142]().

*   **Comparison Axes**: Prose sharpness, dialogue quality, tension, reader trust, and lack of AI patterns [compare_chapters.py:86-91]().
*   **Elo Update**: Ratings are adjusted using a standard K-factor of 32 based on the judge's decision [compare_chapters.py:135-172]().

```mermaid
graph LR
    subgraph "Tournament Logic"
        CH_A["Chapter A"]
        CH_B["Chapter B"]
        J["call_judge()"]
        E["Elo Rating Update"]
    end

    CH_A --> J
    CH_B --> J
    J -- "Winner" --> E
    E -- "New Rating" --> R["Final Ranking"]
```

**Sources:** [compare_chapters.py:27-48](), [compare_chapters.py:77-107](), [compare_chapters.py:131-185]()

---

# Page: Craft Reference Documents

# Craft Reference Documents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ANTI-PATTERNS.md
- ANTI-SLOP.md
- CRAFT.md
- MYSTERY.md

</details>



The `autonovel` framework relies on a set of reusable reference documents that serve as the "agent's education" in narrative theory and quality control. Unlike the novel-specific files (like `world.md` or `characters.md`), these craft documents provide universal constraints and frameworks that inform every generation and evaluation step in the pipeline.

These documents bridge the gap between abstract literary quality and operationalizable code logic, allowing the `evaluate.py` mechanical scorer and LLM judges to identify structural failures that simple word-counts would miss.

### System-to-Code Mapping: Craft Integration
The following diagram illustrates how the natural language guidance in the Craft Reference Documents is ingested by the codebase to influence the generation and evaluation loops.

**Craft Integration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Reference Docs)"
        CRAFT["CRAFT.md: Narrative Frameworks"]
        SLOP["ANTI-SLOP.md: Lexical Constraints"]
        PATTERNS["ANTI-PATTERNS.md: Structural Constraints"]
    end

    subgraph "Code Entity Space (Execution)"
        PROMPT_ENG["Prompt Construction Logic"]
        EVAL_CORE["evaluate.py: Scorer & Judge"]
        READER_PANEL["reader_panel.py: Persona Simulation"]
    end

    CRAFT -->|"Informs Plot/Arc Prompts"| PROMPT_ENG
    SLOP -->|"Provides Tier 1/2/3 Word Lists"| EVAL_CORE
    PATTERNS -->|"Defines Detection Heuristics"| EVAL_CORE
    PATTERNS -->|"Informs Adversarial Editing"| READER_PANEL
    
    EVAL_CORE -->|"Score/Feedback"| STATE["state.json"]
```
**Sources:** [CRAFT.md:1-5](), [ANTI-SLOP.md:1-5](), [ANTI-PATTERNS.md:1-9](), [evaluate.py:1-50]()

---

## 4.1 CRAFT.md: Narrative Frameworks
`CRAFT.md` contains the concrete, operationalizable frameworks used to structure the novel and evaluate its emotional resonance. It moves beyond vague advice to provide specific percentage marks and checkable rules for the agent.

### Key Frameworks Included:
*   **Plot Structures:** Detailed breakdowns of the *Save the Cat Beat Sheet* (with percentage marks for beats like the "Catalyst" at 11% or "All Is Lost" at 68%) and *Dan Harmon’s Story Circle* [CRAFT.md:10-56]().
*   **The Three Sliders:** A method for character design based on Proactivity, Likability, and Competence [CRAFT.md:93-109]().
*   **Wound/Want/Need/Lie:** A causal chain for character arcs where the "Ghost" (backstory) leads to a "Lie" (false belief) that the character must overcome [CRAFT.md:110-133]().
*   **MICE Quotient:** A method for balancing Milieu, Inquiry, Character, and Event threads, ensuring they close in reverse order of opening [CRAFT.md:78-88]().
*   **Sanderson’s Laws:** Guidelines for magic systems and the "Promises, Progress, Payoff" framework for managing reader expectations [CRAFT.md:57-77]().

For a deep dive into how these frameworks are applied during generation, see [CRAFT.md: Narrative Frameworks](#4.1).

**Sources:** [CRAFT.md:10-133]()

---

## 4.2 ANTI-SLOP.md and ANTI-PATTERNS.md: Quality Constraints
These two documents define the "negative space" of the novel—the specific behaviors the AI must avoid to produce human-like prose.

### ANTI-SLOP.md: Lexical Quality
This document focuses on word-level "slop"—statistically overrepresented terms in LLM output. It categorizes words into three tiers:
*   **Tier 1 (Kill on Sight):** Words like "delve," "tapestry," and "multifaceted" [ANTI-SLOP.md:13-40]().
*   **Tier 2 (Suspicious):** Words like "robust," "seamless," and "intricate" that are fine in isolation but indicate AI origin when clustered [ANTI-SLOP.md:42-72]().
*   **Tier 3 (Filler):** Rhetorical tics like "It's worth noting that..." or "Not just X, but Y" [ANTI-SLOP.md:73-105]().

### ANTI-PATTERNS.md: Structural Quality
This document targets higher-level failures that survive standard word-filters. It defines twelve specific anti-patterns, including:
*   **The Over-Explain:** When the narrator restates what a scene already showed (e.g., "His hands shook. He was afraid.") [ANTI-PATTERNS.md:12-25]().
*   **Triadic Listing:** The AI's tendency to group descriptions in threes [ANTI-PATTERNS.md:28-42]().
*   **Paragraph Length Uniformity:** Detecting "flat" rhythm where every paragraph is 4-6 sentences [ANTI-PATTERNS.md:93-103]().

For details on detection heuristics and the adversarial editing methodology, see [ANTI-SLOP.md and ANTI-PATTERNS.md: Quality Constraints](#4.2).

**Sources:** [ANTI-SLOP.md:1-105](), [ANTI-PATTERNS.md:1-167]()

---

## 4.3 MYSTERY.md: The "Author's Eyes Only" File
`MYSTERY.md` is a unique reference document designed to be **excluded** from the writing agent's context during the drafting phase. Its purpose is to define the "Central Mystery"—the recontextualization that occurs at the climax. By keeping this out of the drafting prompt, the system ensures the mystery emerges naturally from the world-building rather than being explicitly stated or "spoiled" by the AI narrator too early [MYSTERY.md:1-20]().

**Sources:** [MYSTERY.md:1-20]()

---

# Page: CRAFT.md: Narrative Frameworks

# CRAFT.md: Narrative Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CRAFT.md

</details>



The `CRAFT.md` file serves as the "agent's education," providing a set of concrete, operationalizable narrative frameworks that the `autonovel` pipeline uses to generate, evaluate, and refine fiction [CRAFT.md:1-5](). These frameworks translate abstract literary concepts into checkable constraints, percentage-based beat markers, and structural rules that the LLM judges (in `evaluate.py`) and the drafting agents (in `draft_chapter.py`) use to maintain narrative integrity.

## 1. Plot Structure Frameworks

The system utilizes three primary models for plotting, mapping narrative events to specific percentage marks within the manuscript.

### Save the Cat Beat Sheet
This framework provides a granular roadmap for the novel's progression, defining 15 key beats and their corresponding percentage markers [CRAFT.md:10-28]().

| Beat | % Mark | Operational Requirement |
| :--- | :--- | :--- |
| **Opening Image** | 0-1% | Must mirror the Final Image [CRAFT.md:39-41]() |
| **Theme Stated** | ~5% | Hinted at by a non-protagonist character [CRAFT.md:15]() |
| **Catalyst** | ~11% | Must be an external event happening *to* the character [CRAFT.md:41]() |
| **Break Into Two** | ~23% | Character must make an active choice to enter the new world [CRAFT.md:41]() |
| **Midpoint** | ~50% | Trajectory reversal; stakes are raised [CRAFT.md:41]() |
| **All Is Lost** | ~68% | A "whiff of death" (literal or metaphorical) [CRAFT.md:41]() |
| **Finale** | 77-97% | Five sub-beats: Plan, Execute, Surprise, Dig Deep, New Plan [CRAFT.md:30-35]() |

### Dan Harmon's Story Circle
Used as a fractal tool, the Story Circle applies to the whole novel, individual acts, and even single chapters [CRAFT.md:43-54](). It divides the story into "Order/Comfort" (top half) and "Chaos/Unknown" (bottom half) [CRAFT.md:55-56]().

### Sanderson’s Promises, Progress, and Payoff
This framework focuses on the "contract" between the writer and the reader:
*   **Promises (0-20%):** Establishing tone, character, plot, and setting [CRAFT.md:59-63]().
*   **Progress (Middle 60%):** Driven by "Try-Fail" cycles. 60%+ of scenes must result in "Yes, but..." (success with complication) or "No, and..." (failure with worsening conditions) [CRAFT.md:65-71]().
*   **Payoff (Final 20%):** Every promise must be addressed to avoid Chekhov’s Gun violations or *deus ex machina* [CRAFT.md:73-76]().

**Sources:** [CRAFT.md:8-77]()

---

## 2. Character Craft and The Internal Arc

Characters are defined by internal mechanics that drive the external plot.

### The Three Sliders
Characters are evaluated on three independent dials (0-10): **Proactivity**, **Likability**, and **Competence** [CRAFT.md:95-99]().
*   **Rule:** A compelling character must be high on at least two sliders, or show growth in them. All three low is "boring"; all three high is a "Mary Sue" [CRAFT.md:101-103]().

### Wound / Want / Need / Lie
This framework creates a causal chain for character development:
1.  **Ghost:** Backstory trauma [CRAFT.md:114]().
2.  **Wound:** Emotional damage [CRAFT.md:115]().
3.  **Lie:** False belief adopted to cope [CRAFT.md:116]().
4.  **Want:** External goal driven by the Lie (the "wrong solution") [CRAFT.md:117]().
5.  **Need:** Internal truth required for healing (opposes the Lie) [CRAFT.md:118]().

### The MICE Quotient
The pipeline categorizes story threads into four types to ensure proper structural nesting (HTML-style closure): **Milieu**, **Inquiry**, **Character**, and **Event** [CRAFT.md:78-85]().
*   **Rule:** Threads must close in reverse order of opening (e.g., Open M-I-C, Close C-I-M) [CRAFT.md:86-87]().

**Sources:** [CRAFT.md:78-132]()

---

## 3. Worldbuilding: Sanderson's Three Laws of Magic

For speculative fiction elements, `CRAFT.md` operationalizes Brandon Sanderson's laws to ensure narrative consistency:
1.  **First Law:** An author’s ability to solve problems with magic is proportional to how well the reader understands said magic [CRAFT.md:183-184]().
2.  **Second Law:** Limitations > Powers. What the magic *cannot* do is more interesting than what it can [CRAFT.md:186-187]().
3.  **Third Law:** Expand what you have before adding something new [CRAFT.md:189-190]().

**Sources:** [CRAFT.md:181-192]()

---

## 4. Implementation: From Framework to Code

The frameworks in `CRAFT.md` are not just guidelines; they are actively injected into the generation prompts and used by the scoring logic.

### Narrative Logic Data Flow

The following diagram illustrates how `CRAFT.md` concepts are utilized by the `evaluate.py` scorer and the `draft_chapter.py` agent.

```mermaid
graph TD
    subgraph "Natural Language Space (CRAFT.md)"
        [STC_Beats] --> |"Percentage Marks"| [Beat_Validation]
        [MICE_Quotient] --> |"Thread Nesting"| [Structure_Check]
        [Three_Sliders] --> |"Character Dials"| [Persona_Consistency]
    end

    subgraph "Code Entity Space"
        [Beat_Validation] --> |"Injected into"| PromptGenerator["Prompt Engineering (Phase 1/2)"]
        [Structure_Check] --> |"Used by"| Scorer["evaluate.py: LLM Judge"]
        [Persona_Consistency] --> |"Enforced by"| Drafter["draft_chapter.py"]
        
        Scorer --> |"Generates"| results_tsv["results.tsv"]
        Drafter --> |"References"| characters_md["characters.md"]
    end
```
**Sources:** [CRAFT.md:1-5](), [evaluate.py:1-20](), [draft_chapter.py:1-30]()

### The Stability Trap
A critical concept in `CRAFT.md` is the **Stability Trap**. This occurs when the LLM attempts to resolve conflict too early or maintain a status quo where characters are too polite or competent, leading to a "flat" narrative. The pipeline uses the "Yes, but / No, and" logic from Sanderson's Progress framework to force the agent out of this trap [CRAFT.md:65-71]().

### Evaluation Rubrics
`CRAFT.md` defines the specific rubrics used by the `LLM Judge` in `evaluate.py`. These include:
*   **Show, Don't Tell (Operational Definition):** Evaluating if the prose uses sensory details and actions rather than abstract labels or internal monologue summaries [CRAFT.md:195-205]().
*   **Dialogue Distinctiveness:** Measuring characters across eight dimensions including vocabulary level, sentence length, and formality [CRAFT.md:155-163]().

### System Architecture: Framework Integration

```mermaid
sequenceDiagram
    participant P as run_pipeline.py
    participant D as draft_chapter.py
    participant E as evaluate.py
    participant C as CRAFT.md

    P->>D: Trigger Draft
    D->>C: Pull "Progress" rules (Yes/But)
    D->>D: Generate Chapter
    P->>E: Trigger Evaluation
    E->>C: Pull "STC Beat" % Marks
    E->>C: Pull "MICE Quotient" nesting rules
    E->>E: Score Chapter
    E-->>P: Return foundation_score / chapter_score
```
**Sources:** [run_pipeline.py:1-50](), [draft_chapter.py:45-60](), [evaluate.py:100-150](), [CRAFT.md:1-40]()

---

# Page: ANTI-SLOP.md and ANTI-PATTERNS.md: Quality Constraints

# ANTI-SLOP.md and ANTI-PATTERNS.md: Quality Constraints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ANTI-PATTERNS.md
- ANTI-SLOP.md

</details>



This page documents the technical specifications and heuristics used by **autonovel** to detect and eliminate "AI Slop"—the statistically predictable, low-information-density prose typically generated by Large Language Models (LLMs). These constraints are codified in two reference documents, `ANTI-SLOP.md` and `ANTI-PATTERNS.md`, which serve as both prompting instructions for the generator and evaluation criteria for the mechanical scorer.

## 1. ANTI-SLOP.md: Lexical and Surface Heuristics

`ANTI-SLOP.md` focuses on word-level vocabulary and phrase-level tics. It categorizes problematic language into three tiers based on their statistical overrepresentation in LLM outputs compared to human writing [ANTI-SLOP.md:9-11]().

### Vocabulary Tiering System

| Tier | Classification | Action | Examples |
| :--- | :--- | :--- | :--- |
| **Tier 1** | Kill on sight | Rewrite immediately; almost never used by humans in fiction. | *delve, tapestry, multifaceted, realm, myriad, utilize* [ANTI-SLOP.md:13-40]() |
| **Tier 2** | Suspicious | Fine in isolation; clusters of 3+ per paragraph trigger a rewrite. | *robust, intricate, resonate, profound, pivotal, foster* [ANTI-SLOP.md:42-71]() |
| **Tier 3** | Filler Phrases | Verbal tics that add zero information; delete entirely. | *"It's worth noting that"*, *"Furthermore"*, *"Not just X, but Y"* [ANTI-SLOP.md:73-104]() |

### Structural Slop Detection
Beyond vocabulary, `ANTI-SLOP.md` defines four structural markers of unedited AI output:
1.  **The Topic Sentence Machine**: A rigid "Topic -> Elaboration -> Example -> Wrap-up" paragraph rhythm [ANTI-SLOP.md:112-114]().
2.  **Symmetry Addiction**: Artificially balanced sections (e.g., exactly three pros and three cons) [ANTI-SLOP.md:131-133]().
3.  **The Hedge Parade**: Excessive use of "may," "might," and "could potentially" [ANTI-SLOP.md:135-138]().
4.  **Transition Word Addiction**: Chaining paragraphs with "Furthermore," "Moreover," and "Consequently" [ANTI-SLOP.md:142-150]().

**Sources:** [ANTI-SLOP.md:9-150]()

---

## 2. ANTI-PATTERNS.md: Structural Failure Modes

`ANTI-PATTERNS.md` defines twelve specific structural failures that survive standard prompt engineering. These are structural rather than lexical and cannot be caught by simple word lists [ANTI-PATTERNS.md:3-6]().

### The Twelve Anti-Patterns

| ID | Pattern Name | Technical Definition |
| :--- | :--- | :--- |
| 1 | **The Over-Explain** | Narrator restates/analyzes what a scene already showed via action [ANTI-PATTERNS.md:12-21](). |
| 2 | **Triadic Listing** | Defaulting to groups of three adjectives, fragments, or items [ANTI-PATTERNS.md:28-37](). |
| 3 | **Negative-Assertion Repetition** | Excessive use of "He did not [action]" (Max 1 per chapter) [ANTI-PATTERNS.md:44-52](). |
| 4 | **Cataloging-by-Thinking** | Compressing reflection into a list of topics instead of messy interiority [ANTI-PATTERNS.md:57-63](). |
| 5 | **The Simile Crutch** | Overuse of "the way X did Y" (Max 2 per chapter) [ANTI-PATTERNS.md:70-77](). |
| 6 | **Section Break Rhythm** | Using "---" to avoid writing transitions (Max 2 per chapter) [ANTI-PATTERNS.md:83-88](). |
| 7 | **Length Uniformity** | Paragraphs clustering at 4-6 sentences without variation [ANTI-PATTERNS.md:93-98](). |
| 8 | **Predictable Arcs** | Emotional beats arriving exactly as outlined with no "sideways" moments [ANTI-PATTERNS.md:105-110](). |
| 9 | **Repetitive Endings** | Reusing the same structural move to close different chapters [ANTI-PATTERNS.md:118-123](). |
| 10 | **Balanced Antithesis** | Dialogue using "Not X, but Y" or "I'm not saying A, I'm saying B" [ANTI-PATTERNS.md:128-133](). |
| 11 | **Dialogue as Prose** | Characters speaking in complete, polished, epigrammatic sentences [ANTI-PATTERNS.md:143-150](). |
| 12 | **Scene-Summary Imbalance** | Defaulting to summary where a scene would reveal more character [ANTI-PATTERNS.md:157-164](). |

### Quality Constraint Data Flow
The following diagram illustrates how these markdown-based constraints are ingested by the system and applied during the `evaluate.py` scoring phase.

**Constraint Enforcement Pipeline**
```mermaid
graph TD
    subgraph "Constraint Definition"
        AS["ANTI-SLOP.md"]
        AP["ANTI-PATTERNS.md"]
    end

    subgraph "evaluate.py (Mechanical Scorer)"
        T1["Tier 1 Scanner (Regex)"]
        T2["Tier 2 Cluster Detector"]
        PL["Paragraph Length Variance Check"]
        ED["Em-Dash/Ellipses Overuse Check"]
    end

    subgraph "LLM Judge (Phase 2/3)"
        AD["Adversarial Editing Prompt"]
        CR["Comparative Ranking (Elo)"]
        SG["Sentence-level Grading"]
    end

    AS --> T1
    AS --> T2
    AP --> PL
    AP --> AD
    AP --> CR
    AP --> SG
    
    T1 & T2 & PL & ED --> SCORE["Mechanical Score (0.0 - 10.0)"]
```
**Sources:** [ANTI-PATTERNS.md:1-166](), [ANTI-SLOP.md:1-160]()

---

## 3. Evaluation Methodologies

Standard 1-10 scoring often collapses into a narrow 2-point band, making it useless for fine-grained revision [ANTI-PATTERNS.md:183-184](). The system implements three advanced methodologies to bypass this:

### 3.1 Adversarial Editing
The system instructs a judge model to perform a "cut-only" edit, removing 500 words from a chapter. The judge must then classify what was cut. If "The Over-Explain" dominates the cuts, the chapter fails the quality gate [ANTI-PATTERNS.md:173-174]().

### 3.2 Comparative Ranking (Swiss-style Elo)
Instead of absolute scoring, the system runs head-to-head matchups between different versions of a chapter. A Swiss-style tournament (typically 4 rounds) produces a true rank order based on the quality constraints [ANTI-PATTERNS.md:176-178]().

### 3.3 Sentence-level Grading
The evaluator flags every sentence as **STRONG**, **FINE**, **WEAK**, or **CUT**. The final quality determination is based on the *distribution* of these grades rather than a mathematical average [ANTI-PATTERNS.md:180-181]().

**Implementation Mapping**
```mermaid
graph LR
    subgraph "Natural Language Constraints"
        Slop["'Delve', 'Tapestry', 'Realm'"]
        Pattern["'The Over-Explain'"]
    end

    subgraph "Code Entities (evaluate.py)"
        Scanner["Banned Word Regex List"]
        LengthCheck["check_sentence_length_uniformity()"]
        DashCheck["check_em_dash_overuse()"]
    end

    subgraph "State & Control (run_pipeline.py)"
        Score["state.json: chapter_score"]
        Threshold["THRESHOLD = 6.0"]
    end

    Slop --> Scanner
    Pattern --> LengthCheck
    Scanner & LengthCheck & DashCheck --> Score
    Score --> Threshold
```

**Sources:** [ANTI-PATTERNS.md:170-185](), [ANTI-SLOP.md:1-104]()

---

# Page: Configuration and Infrastructure

# Configuration and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .gitignore
- .python-version
- pyproject.toml

</details>



The `autonovel` framework is designed to operate as a robust, stateful pipeline that transforms a seed concept into a fully typeset novel and audiobook. Its infrastructure relies on a tiered LLM strategy, a git-based versioning system for state recovery, and a strict environment configuration to manage various API integrations.

### System Infrastructure Overview

The system architecture bridges high-level creative goals with low-level execution through three primary layers:
1.  **Environment Layer**: Manages API keys and model selection for different pipeline roles (Writer, Judge, Reviewer).
2.  **State Layer**: Tracks progress via `state.json` and logs performance metrics to `results.tsv`.
3.  **Persistence Layer**: Uses Git as a mechanism for atomic rollbacks and branch-per-novel isolation.

The following diagram illustrates how these infrastructure components interact during a typical pipeline execution:

**Infrastructure Component Interaction**
```mermaid
graph TD
    subgraph "Runtime Environment"
        ENV[".env"] --> |"load_dotenv()"| CFG["Environment Config"]
        PYP["pyproject.toml"] --> |"uv sync"| VENV[".venv (Python 3.12)"]
    end

    subgraph "State & Persistence"
        ST["state.json"] <--> |"load_state / save_state"| RP["run_pipeline.py"]
        RP --> |"git_add_commit"| GIT["Git Repository"]
        RP --> |"git_reset_hard"| GIT
        RP --> |"Append Metrics"| TSV["results.tsv"]
    end

    subgraph "External Services"
        CFG --> |"ANTHROPIC_API_KEY"| CL["Anthropic API"]
        CFG --> |"FAL_KEY"| FAL["Fal.ai (Nano Banana)"]
        CFG --> |"ELEVENLABS_API_KEY"| EL["ElevenLabs API"]
    end

    RP -.-> |"Orchestrates"| ENV
```
**Sources:** [.env.example:1-21](), [pyproject.toml:1-10](), [.python-version:1-1]().

---

### Environment and API Configuration

The project uses a `.env` file to manage sensitive credentials and model routing. A key architectural decision in `autonovel` is the **Tiered Model Strategy**, which assigns different LLM models to specific tasks based on the required reasoning depth and cost-efficiency.

*   **Writer Model**: Typically Claude 3.5 Sonnet, used for high-volume drafting and initial revisions.
*   **Judge Model**: Used for objective evaluation of chapters and foundation documents.
*   **Review Model**: Typically Claude 3 Opus, reserved for Phase 3b to perform deep prose-level analysis and literary criticism.

For a detailed breakdown of environment variables and model tiers, see **[Environment and API Configuration](#5.1)**.

**Sources:** [.env.example:4-11]().

---

### State Management and Git Integration

The pipeline is designed to be "interrupt-resume" capable. Infrastructure for this is handled by two primary mechanisms:

1.  **State Tracking**: The `state.json` file serves as the source of truth for the current progress. It tracks the current `phase`, `iteration`, and various quality scores (e.g., `foundation_score`, `novel_score`).
2.  **Git-as-Database**: The system treats the Git history as a database of "known-good" states. When an iteration fails to meet the quality threshold (e.g., a chapter score is too low), the pipeline invokes `git_reset_hard` to revert the workspace to the last successful state before retrying.

For details on the state schema and the branch-per-novel workflow, see **[State Management and Git Integration](#5.2)**.

**Sources:** [.gitignore:1-11]().

---

### Dependency and Runtime Management

The project specifies **Python 3.12** as the required runtime. Dependency management is handled via `pyproject.toml`, focusing on minimal core dependencies to ensure stability across long-running pipeline executions.

| Component | Specification | Purpose |
| :--- | :--- | :--- |
| **Runtime** | Python 3.12 | Core execution environment [[.python-version:1-1]()] |
| **HTTP Client** | `httpx` | Asynchronous communication with LLM and Media APIs [[pyproject.toml:7-7]()] |
| **Config** | `python-dotenv` | Environment variable management [[pyproject.toml:8-8]()] |
| **Ignored Files** | `eval_logs/`, `edit_logs/`, `*.pdf` | Artifacts excluded from state tracking to keep repo size manageable [[.gitignore:1-10]()] |

**Sources:** [pyproject.toml:1-10](), [.python-version:1-1](), [.gitignore:1-11]().

---

# Page: Environment and API Configuration

# Environment and API Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .python-version
- pyproject.toml
- uv.lock

</details>



This page documents the configuration infrastructure of `autonovel`. The system relies on a set of environment variables to orchestrate a tiered model strategy, where different LLMs are assigned specific roles based on their reasoning capabilities and cost profiles. It also configures external service integrations for multimodal output, including image generation and text-to-speech.

## Core API Configuration

The system uses `python-dotenv` to load configurations from a `.env` file into the process environment `[.env.example:1-21]()`. The primary provider is Anthropic, though the `AUTONOVEL_API_BASE_URL` allows for provider-agnostic routing or proxying `[.env.example:14-14]()`.

### Tiered Model Strategy

`autonovel` implements a three-tier model architecture to balance prose creativity, evaluative rigor, and deep structural analysis.

| Variable | Default Model | Role |
| :--- | :--- | :--- |
| `AUTONOVEL_WRITER_MODEL` | `claude-sonnet-4-6` | Primary drafting of chapters, foundation documents, and initial revisions `[.env.example:5-5]()`. |
| `AUTONOVEL_JUDGE_MODEL` | `claude-sonnet-4-6` | Used by the evaluation system to score content. It is recommended to differ from the writer to avoid self-bias `[.env.example:8-8]()`. |
| `AUTONOVEL_REVIEW_MODEL` | `claude-opus-4-6` | Reserved for Phase 3b. Performs high-level literary critique and cross-chapter consistency checks `[.env.example:11-11]()`. |

### Implementation Details

The configuration is consumed by the application using `httpx` for network requests `[pyproject.toml:7-7]()`. The environment variables are typically accessed via `os.getenv` after `load_dotenv()` is called.

**Model Selection Data Flow**

```mermaid
graph TD
    subgraph ".env Configuration"
        WRITER["AUTONOVEL_WRITER_MODEL"]
        JUDGE["AUTONOVEL_JUDGE_MODEL"]
        REVIEW["AUTONOVEL_REVIEW_MODEL"]
        BASE_URL["AUTONOVEL_API_BASE_URL"]
    end

    subgraph "Application Logic"
        DRAFT["Phase 2: Chapter Drafting"]
        EVAL["Phase 3a: Mechanical & LLM Eval"]
        OPUS_REV["Phase 3b: Opus Review Loop"]
    end

    WRITER --> DRAFT
    JUDGE --> EVAL
    REVIEW --> OPUS_REV
    BASE_URL --> DRAFT
    BASE_URL --> EVAL
    BASE_URL --> OPUS_REV
```
**Sources:** `[.env.example:1-14]()`, `[pyproject.toml:6-9]()`

## Multimodal and Export Services

Beyond text generation, `autonovel` integrates with specialized APIs for the Phase 4 Export pipeline.

### Image Generation (fal.ai)
The `FAL_KEY` variable `[.env.example:17-17]()` enables the art pipeline. The system specifically targets the **Nano Banana 2** model via fal.ai to generate book covers and internal illustrations.

### Audiobook Generation (ElevenLabs)
The `ELEVENLABS_API_KEY` `[.env.example:20-20]()` is required for the audiobook production stage. This allows the system to convert the final revised manuscript into high-quality speech.

**Service Integration Architecture**

```mermaid
graph LR
    subgraph "Environment Variables"
        FAL["FAL_KEY"]
        ELEVEN["ELEVENLABS_API_KEY"]
    end

    subgraph "Phase 4: Export Pipeline"
        ART["Art Pipeline (Nano Banana 2)"]
        AUDIO["Audiobook Generation"]
    end

    FAL --> ART
    ELEVEN --> AUDIO

    ART --> OUT1["cover.png"]
    AUDIO --> OUT2["audiobook.mp3"]
```
**Sources:** `[.env.example:16-21]()`

## Dependency and Runtime Environment

The project specifies a strict runtime environment to ensure consistency across different generation runs.

### Python Version
The project requires **Python 3.12** or higher `[.python-version:1-1]()` `[pyproject.toml:5-5]()`.

### Dependency Management
Dependencies are managed via `uv`. Key packages include:
*   `httpx`: For asynchronous API communication `[uv.lock:65-66]()`.
*   `python-dotenv`: For environment variable management `[uv.lock:89-90]()`.
*   `anyio`: Supporting asynchronous I/O operations `[uv.lock:6-7]()`.

**Environment Setup Flow**

```mermaid
sequenceDiagram
    participant User
    participant UV["uv Package Manager"]
    participant ENV[".env File"]
    participant OS["Process Environment"]

    User->>UV: uv sync
    UV->>UV: Resolve dependencies (httpx, python-dotenv)
    User->>ENV: Define ANTHROPIC_API_KEY, etc.
    User->>OS: python run_pipeline.py
    Note over OS: python-dotenv loads .env into OS.environ
```
**Sources:** `[pyproject.toml:1-10]()`, `[uv.lock:1-31]()`, `[.python-version:1-1]()`

---

# Page: State Management and Git Integration

# State Management and Git Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- results.tsv
- run_pipeline.py
- state.json

</details>



The `autonovel` pipeline is designed as a stateful, self-correcting system that uses a combination of structured JSON state tracking and Git-based version control to manage the long-running process of novel generation. This architecture allows the system to survive interruptions, backtrack from low-quality generations, and maintain a permanent audit log of the novel's evolution.

## The state.json Schema

The central authority for the pipeline's progress is `state.json`. This file is loaded at the start of every execution via `load_state()` [run_pipeline.py:54-59]() and updated after every significant action via `save_state()` [run_pipeline.py:77-80]().

### State Fields
The schema tracks both high-level phase progression and specific quality metrics:

| Field | Type | Description |
| :--- | :--- | :--- |
| `phase` | String | Current pipeline stage: `foundation`, `drafting`, `revision`, or `export` [run_pipeline.py:47](). |
| `iteration` | Integer | Number of attempts within the current phase (e.g., foundation retries) [run_pipeline.py:66](). |
| `foundation_score` | Float | The `overall_score` from the last Foundation evaluation [run_pipeline.py:67](). |
| `lore_score` | Float | Specific score for world-building consistency [run_pipeline.py:68](). |
| `chapters_drafted` | Integer | Counter for successfully completed and accepted chapters [run_pipeline.py:69](). |
| `chapters_total` | Integer | Total chapters planned in the `outline.md` [run_pipeline.py:70](). |
| `novel_score` | Float | The aggregate score of the full manuscript [run_pipeline.py:71](). |
| `debts` | List | Narrative "debts" or inconsistencies flagged during drafting to be resolved later [run_pipeline.py:73](). |

**Sources:** [run_pipeline.py:54-81](), [state.json:1-12]()

## Git Integration and Rollback Mechanism

The pipeline treats the filesystem as a database and Git as its transaction log. By using `git_add_commit` [run_pipeline.py:153-165]() and `git_reset_hard` [run_pipeline.py:167-171](), the orchestrator can "undo" generations that fail to meet quality thresholds.

### The Branch-per-Novel Workflow
Each novel is intended to live on its own Git branch. This allows multiple novels to be generated in parallel within the same repository structure without state collisions.

### Evaluation-Driven Transactions
1. **Generation:** A tool (e.g., `draft_chapter.py`) generates new content.
2. **Evaluation:** `evaluate.py` runs against the new content.
3. **Decision:**
   - **Pass:** If the score exceeds the threshold (e.g., `CHAPTER_THRESHOLD = 6.0`), `git_add_commit` is called to freeze the state [run_pipeline.py:40](), [run_pipeline.py:153]().
   - **Fail:** If the score is too low, `git_reset_hard("HEAD")` is called to wipe the files back to the last known good state before retrying [run_pipeline.py:167]().

### Data Flow: State and Git Synchronization
This diagram illustrates how `run_pipeline.py` coordinates the filesystem, the `state.json` file, and the Git binary.

Title: Pipeline State and Git Transaction Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        ORC["run_pipeline.py"]
        LOAD["load_state()"]
        SAVE["save_state()"]
        COMMIT["git_add_commit()"]
        RESET["git_reset_hard()"]
    end

    subgraph "Persistent Storage"
        SJ[("state.json")]
        FS["Filesystem (MD files)"]
        GIT[("Git History")]
    end

    ORC --> LOAD
    LOAD -.-> SJ
    ORC --> SAVE
    SAVE -.-> SJ
    
    ORC -- "Quality Check Passed" --> COMMIT
    COMMIT -- "git add -A && git commit" --> GIT
    COMMIT -- "Updates" --> FS

    ORC -- "Quality Check Failed" --> RESET
    RESET -- "git reset --hard" --> FS
    RESET -- "Reverts to" --> GIT
```
**Sources:** [run_pipeline.py:54-81](), [run_pipeline.py:153-172]()

## Performance Logging (results.tsv)

While `state.json` tracks the *current* state, `results.tsv` acts as a write-only performance log for analytical purposes. Every major event (passing or failing) is appended to this file via `log_result()` [run_pipeline.py:87-96]().

### Log Schema
The log uses a tab-separated format for easy import into spreadsheets:
- **commit**: The short hash of the commit associated with this result [run_pipeline.py:158]().
- **phase**: The active pipeline phase.
- **score**: The numerical score returned by the evaluator.
- **word_count**: Total words generated in this step.
- **status**: Usually "KEEP" or "DISCARD".
- **description**: A human-readable summary of the step (e.g., "Chapter 5, Attempt 2").

**Sources:** [run_pipeline.py:87-97](), [results.tsv:1-2]()

## Execution Logic and Data Flow

The orchestrator manages the transition between phases by checking the `phase` key in `state.json`.

Title: Orchestrator Phase Management
```mermaid
graph LR
    subgraph "Natural Language Space"
        Start("Start / Resume")
        Fnd("Foundation Phase")
        Dft("Drafting Phase")
        Rev("Revision Phase")
        Exp("Export Phase")
    end

    subgraph "Code Entity Space"
        STATE["state.json"]
        RUN["run_pipeline.py"]
        UV["uv_run()"]
    end

    Start --> RUN
    RUN -- "Read phase" --> STATE
    STATE -- "foundation" --> Fnd
    STATE -- "drafting" --> Dft
    
    Fnd -- "uv run python generate_foundation.py" --> UV
    Dft -- "uv run python draft_chapter.py" --> UV
    
    UV -- "Update scores" --> STATE
```
**Sources:** [run_pipeline.py:54-74](), [run_pipeline.py:144-146](), [run_pipeline.py:47]()

### Key Functions
- **`run_tool(cmd)`**: Executes shell commands using `subprocess.run`. It captures `stdout` and `stderr`, providing a preview of errors if a tool fails [run_pipeline.py:116-142]().
- **`uv_run(script)`**: A wrapper specifically for executing Python scripts within the project's virtual environment using `uv` [run_pipeline.py:144-146]().
- **`parse_score(stdout)`**: Extracts numerical scores from the YAML-like output of the evaluation scripts using regex/string splitting [run_pipeline.py:183-197]().

**Sources:** [run_pipeline.py:116-146](), [run_pipeline.py:183-197]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- ANTI-PATTERNS.md
- ANTI-SLOP.md
- CRAFT.md
- PIPELINE.md
- README.md
- adversarial_edit.py
- evaluate.py
- reader_panel.py
- run_pipeline.py
- state.json

</details>



This page defines the technical terms, domain-specific concepts, and codebase-specific jargon used throughout the **autonovel** framework. It serves as a reference for engineers onboarding to the codebase to understand how natural language narrative concepts are mapped to executable code and evaluation logic.

## 1. Pipeline & State Management

The core lifecycle of a novel's production is managed through a stateful orchestration layer.

| Term | Definition | Code Reference |
|:---|:---|:---|
| **Phase** | One of four major stages of the novel lifecycle: `foundation`, `drafting`, `revision`, or `export`. | [run_pipeline.py:47-47]() |
| **State** | A JSON object tracking the current phase, iteration, scores, and "debts" (inconsistencies to fix). | [state.json:1-11]() |
| **Orchestrator** | The `run_pipeline.py` script that manages the transition between phases and handles retries. | [run_pipeline.py:1-16]() |
| **Debt** | A list of inconsistencies or lore gaps identified during drafting that must be resolved in `revision`. | [run_pipeline.py:73-73]() |
| **Results Log** | A TSV file recording every iteration, including commit hashes, scores, and status. | [run_pipeline.py:87-96]() |

**Sources:** [run_pipeline.py:47-96](), [state.json:1-11]()

---

## 2. Narrative Foundation Entities

The "Foundation" phase produces the structural "DNA" of the novel.

### Key Documents
*   **World Bible (`world.md`):** Defines geography, magic systems, and factions. [PIPELINE.md:125-125]()
*   **Character Registry (`characters.md`):** Detailed profiles using the Wound/Want/Need/Lie framework. [PIPELINE.md:126-126]()
*   **Foreshadowing Ledger:** Part 2 of the `outline.md`, tracking setups and payoffs. [PIPELINE.md:128-128]()
*   **Canon (`背canon.md`):** A database of "hard facts" (names, dates, distances) to ensure consistency. [PIPELINE.md:132-132]()
*   **Voice Fingerprint (`voice.md`):** A document containing trial passages and stylistic guardrails. [PIPELINE.md:129-130]()

### Foundation Data Flow
The diagram below illustrates how a single seed concept expands into the foundational document set.

**Foundation Generation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Seed["seed.txt"]
    end

    subgraph "Code Entity Space"
        GenWorld["gen_world.py"]
        GenChars["gen_characters.py"]
        GenOutline["gen_outline.py"]
        GenCanon["gen_canon.py"]
        
        WorldMD["world.md"]
        CharsMD["characters.md"]
        OutlineMD["outline.md"]
        CanonMD["canon.md"]
    end

    Seed --> GenWorld
    GenWorld --> WorldMD
    WorldMD --> GenChars
    GenChars --> CharsMD
    WorldMD & CharsMD --> GenOutline
    GenOutline --> OutlineMD
    WorldMD & CharsMD --> GenCanon
    GenCanon --> CanonMD
```
**Sources:** [PIPELINE.md:38-45](), [PIPELINE.md:117-132]()

---

## 3. Evaluation & Quality Terms

The framework uses a dual-layered "immune system" to maintain prose quality.

### Mechanical Scorer
A non-LLM based evaluation that uses regex and statistical analysis to detect "Slop."
*   **Tier 1 Banned:** "Kill on sight" words (e.g., *delve*, *tapestry*). [evaluate.py:47-52]()
*   **Tier 2 Suspicious:** Words that are fine in isolation but indicate AI origin in clusters (e.g., *robust*, *pivotal*). [evaluate.py:54-60]()
*   **Sentence CV:** Coefficient of Variation for sentence lengths; low variation indicates robotic "uniformity." [evaluate.py:169-177]()
*   **Em-dash Density:** A metric tracking the overuse of em-dashes, a common LLM tic. [evaluate.py:165-168]()

### LLM Judge
A high-parameter model (Claude Opus) used to score content against narrative rubrics.
*   **Foundation Score:** A weighted score (threshold 7.5) measuring lore interconnection. [run_pipeline.py:39-39]()
*   **Chapter Score:** A quality score (threshold 6.0) required to "keep" a drafted chapter. [run_pipeline.py:40-40]()
*   **Lore Score:** Measures how well magic, geography, and politics are integrated. [run_pipeline.py:68-68]()

**Sources:** [evaluate.py:45-120](), [run_pipeline.py:39-42]()

---

## 4. Revision & Review Concepts

### Adversarial Editing
A process where the `adversarial_edit.py` script asks a judge to cut 500 words from a chapter. The text the judge chooses to cut is classified into types like **FAT**, **REDUNDANT**, or **OVER-EXPLAIN**.
[adversarial_edit.py:101-108]()

### Reader Panel
A multi-persona evaluation involving four distinct AI agents:
1.  **The Editor:** Focuses on prose texture and subtext. [reader_panel.py:25-37]()
2.  **The Genre Reader:** Focuses on pacing and worldbuilding payoff. [reader_panel.py:38-50]()
3.  **The Writer:** Focuses on structural beats and foreshadowing. [reader_panel.py:51-63]()
4.  **The First Reader:** Focuses on emotional experience and confusion. [reader_panel.py:64-77]()

### Revision Workflow
The transition from raw draft to polished prose via feedback loops.

**Revision Feedback Loop**
```mermaid
graph LR
    subgraph "Evaluation Logic"
        AdvEdit["adversarial_edit.py"]
        Panel["reader_panel.py"]
    end

    subgraph "Revision Logic"
        GenBrief["gen_brief.py"]
        GenRev["gen_revision.py"]
    end

    subgraph "Filesystem"
        Chapters["chapters/ch_*.md"]
        Briefs["briefs/*.md"]
    end

    Chapters --> AdvEdit
    Chapters --> Panel
    AdvEdit & Panel --> GenBrief
    GenBrief --> Briefs
    Briefs --> GenRev
    GenRev --> Chapters
```
**Sources:** [adversarial_edit.py:90-130](), [reader_panel.py:24-77](), [README.md:85-95]()

---

## 5. Domain Concepts (CRAFT.md)

These are narrative frameworks operationalized within the prompts.

*   **Save the Cat:** A percentage-based beat sheet used for pacing (e.g., "Midpoint" at 50%). [CRAFT.md:10-28]()
*   **The Three Sliders:** A 0-10 scale for characters: **Proactivity**, **Likability**, and **Competence**. [CRAFT.md:93-103]()
*   **Wound/Want/Need/Lie:** A causal chain for character development where a backstory "Ghost" leads to a "Lie" the character believes. [CRAFT.md:110-118]()
*   **MICE Quotient:** A method for categorizing story threads into **Milieu**, **Inquiry**, **Character**, or **Event**. [CRAFT.md:78-84]()
*   **Stability Trap:** A failure mode where the revision loop stops improving the score because the model has reached its local maximum. [run_pipeline.py:45-45]()

**Sources:** [CRAFT.md:8-118](), [run_pipeline.py:45-45]()