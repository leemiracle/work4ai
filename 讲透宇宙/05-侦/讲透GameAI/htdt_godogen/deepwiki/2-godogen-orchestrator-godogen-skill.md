<!-- source: DeepWiki mcp.deepwiki.com · repo htdt/godogen · page 2 Godogen Orchestrator (godogen skill) · fetched 2026-11-12 -->

# Godogen Orchestrator (godogen skill)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- PROJECT.md
- skills/godogen/SKILL.md

</details>



The **Godogen Orchestrator** (implemented as the `godogen` skill) is the high-level control plane of the pipeline. It is responsible for transforming a natural language prompt into a structured development plan and managing the execution of that plan until a playable Godot project is delivered.

Rather than attempting to generate a game in a single step, the orchestrator decomposes the process into focused, sequential stages. Each stage is governed by specific instructions loaded from sub-files within the skill directory, ensuring the context window remains focused on the current objective.

### The Pipeline Architecture

The orchestrator follows a document-driven workflow where each stage consumes and produces specific Markdown files. These files (`PLAN.md`, `STRUCTURE.md`, `ASSETS.md`) serve as the "source of truth" and the communication interface between the orchestrator and the task executors.

```mermaid
graph TD
    User["User Prompt"] --> VT["Visual Target Generation"]
    VT -->|reference.png| DEC["Game Decomposer"]
    DEC -->|PLAN.md| SCA["Scaffold Generator"]
    SCA -->|STRUCTURE.md| AP["Asset Planner"]
    AP -->|ASSETS.md| LOOP["Orchestration Loop"]
    
    subgraph "Orchestration Loop (Task Dispatch)"
        LOOP -->|Ready Task| GT["godot-task Skill (Forked)"]
        GT -->|Success/Failure| LOOP
        LOOP -->|Commit| GIT["Git History"]
    end
    
    GIT -->|Final Project| Done["Playable Game"]

    style VT stroke-width:2px
    style DEC stroke-width:2px
    style SCA stroke-width:2px
    style AP stroke-width:2px
    style LOOP stroke-width:2px
```
**Sources:** [PROJECT.md:25-56](), [skills/godogen/SKILL.md:23-56]()

---

### Pipeline Stages

#### 2.1 Visual Target Generation
The first step in any project is creating a visual anchor. The system uses Gemini to generate `reference.png`, a high-fidelity mockup of what the final game should look like. This image is not just a reference; it dictates the art direction, camera perspective, and UI style for every subsequent stage.
*   **Key Output:** `reference.png`, `ASSETS.md` (Art Direction section).
*   **For details, see [Visual Target Generation](#2.1).**

#### 2.2 Game Decomposer & PLAN.md
The decomposer analyzes the user's request and the visual target to create a development roadmap. It generates `PLAN.md`, a Directed Acyclic Graph (DAG) of tasks. The philosophy here is pragmatic: routine features are bundled to minimize integration overhead, while complex systems (like custom physics) are isolated.
*   **Key Output:** `PLAN.md`.
*   **For details, see [Game Decomposer & PLAN.md](#2.2).**

#### 2.3 Scaffold Generator & STRUCTURE.md
This stage designs the technical architecture of the Godot project. It creates the `project.godot` file, input mappings, and a complete directory hierarchy. It also produces `STRUCTURE.md`, which maps every scene and script to its intended responsibility, providing a blueprint for the task executors.
*   **Key Output:** `STRUCTURE.md`, `project.godot`, script/scene stubs.
*   **For details, see [Scaffold Generator & STRUCTURE.md](#2.3).**

#### 2.4 Asset Planner & ASSETS.md
Once the architecture is set, the orchestrator identifies every 2D and 3D asset required. It works within a specified cent-based budget, prioritizing "hero" assets over background elements. It populates `ASSETS.md` with specific dimensions and prompts, ensuring visual consistency across the project.
*   **Key Output:** `ASSETS.md` (Asset Tables), updated `PLAN.md`.
*   **For details, see [Asset Planner & ASSETS.md](#2.4).**

#### 2.5 Orchestration Loop & Task Dispatch
The final and longest stage is the execution loop. The orchestrator identifies "ready" tasks from `PLAN.md` (those whose dependencies are met) and dispatches them to the `godot-task` skill. Each task is executed in a forked context to prevent state pollution. The orchestrator handles VQA (Visual QA) failures, performs mid-pipeline recovery if the architecture needs to change, and commits progress to Git after every successful task.
*   **Key Actions:** Task selection, `Skill(skill="godot-task")` invocation, Git commits.
*   **For details, see [Orchestration Loop & Task Dispatch](#2.5).**

---

### Orchestrator State Management

The orchestrator relies on the filesystem and specific Markdown files to maintain state, allowing it to resume interrupted builds or recover from errors.

| File | Role in Orchestration | Code Identifier |
| :--- | :--- | :--- |
| `PLAN.md` | The Task DAG and execution status | [skills/godogen/SKILL.md:58-58]() |
| `STRUCTURE.md` | The architectural map of the project | [skills/godogen/SKILL.md:34-34]() |
| `MEMORY.md` | Persistent log of workarounds and discoveries | [skills/godogen/SKILL.md:94-94]() |
| `ASSETS.md` | Asset manifest and art direction | [skills/godogen/SKILL.md:32-32]() |

### Bridge: Natural Language to Code Entity Space

The following diagram illustrates how the `godogen` skill translates high-level user intent into the concrete files and skill calls used during execution.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserReq["'Make a 3D racing game'"]
    end

    subgraph "Orchestrator Logic (godogen skill)"
        direction TB
        Init["check_resume_status"]
        Stage1["load: visual-target.md"]
        Stage2["load: decomposer.md"]
        Stage3["load: scaffold.md"]
        Stage4["load: asset-planner.md"]
    end

    subgraph "Code Entity Space (Files & Skills)"
        RefImg["reference.png"]
        PlanMD["PLAN.md"]
        StructMD["STRUCTURE.md"]
        AssetMD["ASSETS.md"]
        TaskSkill["Skill: godot-task"]
    end

    UserReq --> Init
    Init --> Stage1
    Stage1 --> RefImg
    Stage2 --> PlanMD
    Stage3 --> StructMD
    Stage4 --> AssetMD
    PlanMD --> TaskSkill
    StructMD --> TaskSkill
    AssetMD --> TaskSkill

```
**Sources:** [skills/godogen/SKILL.md:13-56](), [PROJECT.md:25-50]()

---

