<!-- source: DeepWiki mcp.deepwiki.com · repo htdt/godogen · page 6 State & Memory Files · fetched 2026-11-12 -->

# State & Memory Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/SKILL.md
- skills/godogen/asset-planner.md
- skills/godogen/decomposer.md
- skills/godogen/scaffold.md

</details>



Godogen operates as a document-driven pipeline where the current state of the game project, its requirements, and its history are persisted in a set of Markdown files. These files serve as the "source of truth" that carries state across pipeline stages and facilitates communication between the **Orchestrator** (`godogen` skill) and the **Task Executor** (`godot-task` skill).

## Document-Driven Architecture

The pipeline is designed to be resumable and observable. By reading `PLAN.md`, `STRUCTURE.md`, and `MEMORY.md`, the orchestrator can determine if a project is in progress and skip directly to the next pending task [skills/godogen/SKILL.md:28-30]().

### Core State Files

| File | Role | Primary Creator | Primary Consumer |
| :--- | :--- | :--- | :--- |
| `PLAN.md` | Task DAG and project status | Decomposer | Orchestrator / Task Executor |
| `STRUCTURE.md` | Architecture and node mapping | Scaffold Generator | Task Executor |
| `ASSETS.md` | Art direction and asset metadata | Asset Planner | Task Executor |
| `MEMORY.md` | Technical workarounds and logs | Task Executor | Orchestrator |
| `reference.png` | Visual anchor for art direction | Visual Target Gen | All stages |

### Information Flow Diagram
The following diagram illustrates how natural language requirements are transformed into structured state files that guide the `godot-task` execution.

**System State Flow**
```mermaid
graph TD
    User["User Prompt"] --> VT["visual-target.md"]
    VT --> Ref["reference.png"]
    VT --> AssetsMD["ASSETS.md (Art Direction)"]
    
    Ref & User --> Decomp["decomposer.md"]
    Decomp --> Plan["PLAN.md (Task DAG)"]
    
    Plan & Ref --> Scaf["scaffold.md"]
    Scaf --> Struct["STRUCTURE.md (Node Map)"]
    Scaf --> Proj["project.godot"]
    
    Plan & Struct --> AP["asset-planner.md"]
    AP --> AssetsMD
    AP --> PlanUpdate["PLAN.md (Asset Assignments)"]
    
    PlanUpdate & Struct & AssetsMD --> TaskExec["godot-task skill"]
    TaskExec --> Mem["MEMORY.md (Workarounds)"]
    TaskExec --> Screenshots["screenshots/ (VQA)"]
```
Sources: [skills/godogen/SKILL.md:25-56](), [skills/godogen/asset-planner.md:19-28](), [skills/godogen/decomposer.md:7-11](), [skills/godogen/scaffold.md:3-21]()

---

## PLAN.md — Task DAG
`PLAN.md` is the central coordination document. It contains the original game description and a list of tasks organized as a Directed Acyclic Graph (DAG) using dependency fields [skills/godogen/decomposer.md:3-11]().

The orchestrator iterates through this file, identifying tasks where all dependencies are marked as `done`, then dispatches them to the executor [skills/godogen/SKILL.md:47-53]().

**For details on task fields and the status lifecycle, see [PLAN.md — Task DAG](#6.1).**

---

## STRUCTURE.md — Architecture Map
`STRUCTURE.md` defines the technical blueprint of the Godot project. It maps scenes to their file paths, defines the node hierarchy, and specifies which scripts attach to which nodes [skills/godogen/scaffold.md:93-129]().

It also includes a **Signal Map** to ensure the task executor connects events (like `area_entered`) to the correct handler methods across different nodes [skills/godogen/scaffold.md:130-134]().

**For details on scene/script mapping and signal definitions, see [STRUCTURE.md, ASSETS.md & MEMORY.md](#6.2).**

---

## ASSETS.md — Asset Metadata
`ASSETS.md` stores the art direction string and tables for all generated 2D and 3D assets. Crucially, it includes **Size** metadata (e.g., "4m long" for a car or "128x128 px" for a sprite) [skills/godogen/asset-planner.md:65-102](). This prevents the task executor from scaling assets incorrectly during scene construction.

**For details on asset tables and size specifications, see [STRUCTURE.md, ASSETS.md & MEMORY.md](#6.2).**

---

## MEMORY.md — Institutional Memory
`MEMORY.md` acts as a persistent log for the project. When the `godot-task` executor encounters engine bugs, specific Godot quirks, or successful workarounds, it records them here [skills/godogen/SKILL.md:94](). This allows the orchestrator and subsequent task executions to avoid repeating the same mistakes or failing on known engine limitations.

**For details on how discoveries are logged, see [STRUCTURE.md, ASSETS.md & MEMORY.md](#6.2).**

---

## Entity Mapping: Document to Code
This diagram shows how the Markdown state files relate to the actual generated code entities and engine configurations.

**State-to-Entity Mapping**
```mermaid
classDiagram
    class PLAN_md {
        +GameDescription
        +Task_Goal
        +Task_Verify
        +Status_Enum
    }
    class STRUCTURE_md {
        +Scene_File_Path
        +Root_Node_Type
        +Script_Attachment
        +Signal_Connections
    }
    class ASSETS_md {
        +Art_Direction_Prompt
        +Asset_Size_Meters
        +Asset_Path_PNG_GLB
    }
    class Godot_Project {
        +project_godot
        +scenes_tscn
        +scripts_gd
    }

    PLAN_md --> Godot_Project : defines task goals
    STRUCTURE_md --> Godot_Project : defines node hierarchy
    ASSETS_md --> Godot_Project : defines scale and visuals
    STRUCTURE_md --|> Godot_Project : project_godot [input] section
```
Sources: [skills/godogen/scaffold.md:29-81](), [skills/godogen/scaffold.md:93-140](), [skills/godogen/asset-planner.md:74-102]()

---

