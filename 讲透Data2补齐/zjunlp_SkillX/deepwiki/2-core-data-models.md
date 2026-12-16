<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillX · page 2 Core Data Models · fetched 2026-11-22 -->

# Core Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/skill.py](core/skill.py)
- [core/trajectory.py](core/trajectory.py)
- [data/schemas.py](data/schemas.py)

</details>



This page provides an overview of the foundational data structures that power the SkillX pipeline. These models ensure a consistent data flow from raw agent trajectories to a structured, reusable Skill Knowledge Base (KB).

The SkillX architecture relies on three primary data abstractions:
1.  **Trajectory**: The raw history of an agent's interaction with an environment.
2.  **Skill**: A modularized unit of capability extracted from trajectories.
3.  **SkillLibrary**: A centralized container for managing, querying, and persisting skills.

### Data Flow Overview

The following diagram illustrates how these entities transition from the "Natural Language Space" (user tasks and descriptions) to the "Code Entity Space" (structured Python objects and executable skill content).

**Diagram: SkillX Data Entity Transitions**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task Description"]
        Doc["Skill Documentation"]
    end

    subgraph "Code Entity Space"
        Trajectory["Trajectory Class"]
        TStep["TrajectoryStep Class"]
        TCall["ToolCall Class"]
        Skill["Skill Base Class"]
        FSkill["FunctionalSkill Class"]
        ASkill["AtomicSkill Class"]
        PSkill["PlanSkill Class"]
        SLib["SkillLibrary Class"]
    end

    Task -->|Input| Trajectory
    Trajectory -->|Contains| TStep
    TStep -->|Contains| TCall
    
    Trajectory -->|Extracted into| PSkill
    TStep -->|Refined into| FSkill
    TStep -->|Refined into| ASkill

    FSkill --|> Skill
    ASkill --|> Skill

    PSkill -->|Stored in| SLib
    FSkill -->|Stored in| SLib
    ASkill -->|Stored in| SLib
    
    Doc -->|Field in| Skill
```
**Sources:** [core/trajectory.py:8-117](), [core/skill.py:56-192](), [core/skill.py:194-206]()

---

## Skill Models: Skill, FunctionalSkill, AtomicSkill, PlanSkill, SkillLibrary

The `Skill` class is the fundamental unit of knowledge in SkillX. It uses a unified **5-key schema** to represent both complex procedures and tool-centric examples.

*   **Skill Subtypes**:
    *   `FunctionalSkill`: Contains Python-like implementation code for step-based logic (e.g., pagination, filtering) [core/skill.py:119-134]().
    *   `AtomicSkill`: Contains tool usage examples and descriptions for tool-centric environments like τ²-Bench [core/skill.py:136-156]().
    *   `PlanSkill`: High-level step-by-step plans for specific tasks [core/skill.py:157-192]().
*   **SkillLibrary**: Acts as the primary interface for the Skill KB, providing methods to `add_skill`, `query_similar`, and `save` the library to disk [core/skill.py:194-216]().

For details, see [Skill Models: Skill, FunctionalSkill, AtomicSkill, PlanSkill, SkillLibrary](#2.1).

**Sources:** [core/skill.py:1-192]()

---

## Trajectory Models: Trajectory, TrajectoryStep, ToolCall, TrajectoryBatch

Trajectories are the primary input to the SkillX pipeline. They represent the full history of an agent's attempt to solve a task.

*   **Hierarchy**: A `Trajectory` consists of multiple `TrajectoryStep` objects, which in turn may contain multiple `ToolCall` instances [core/trajectory.py:9-90]().
*   **Evaluation**: Each trajectory carries a `reward` (0.0 to 1.0). The pipeline typically filters for successful trajectories (`reward > 0.999`) to extract high-quality skills [core/trajectory.py:126-128]().
*   **Grouping**: The `TrajectoryBatch` class groups multiple attempts (both successful and failed) for the same `task_id`, allowing the extraction logic to compare different approaches [core/trajectory.py:180-216]().

For details, see [Trajectory Models: Trajectory, TrajectoryStep, ToolCall, TrajectoryBatch](#2.2).

**Sources:** [core/trajectory.py:1-216]()

---

## Data I/O: Loaders, Exporters, and Schemas

To ensure data integrity across the pipeline, SkillX utilizes structured loaders and validation schemas.

*   **Validation**: The `SkillSchema`, `PlanSchema`, and `SkillLibrarySchema` in `data/schemas.py` enforce field requirements and format constraints (e.g., ensuring plans contain `# step` markers) [data/schemas.py:9-111]().
*   **Serialization**: Models include `to_dict()` and `from_dict()` methods to facilitate JSON/JSONL serialization for persistence in the `skillx_db/` directory [core/skill.py:76-98](), [core/trajectory.py:92-117]().

For details, see [Data I/O: Loaders, Exporters, and Schemas](#2.3).

**Sources:** [data/schemas.py:1-149](), [core/skill.py:76-107]()

---

## Model Relationships

The relationship between the code entities and the pipeline stages is centered around the transition from raw logs to validated knowledge.

**Diagram: Pipeline Data Flow**
```mermaid
graph LR
    subgraph "Input Layer"
        JSONL[".jsonl files"]
        T_Loader["TrajectoryLoader"]
    end

    subgraph "Processing Layer"
        T_Obj["Trajectory Object"]
        T_Batch["TrajectoryBatch"]
    end

    subgraph "Output Layer"
        S_Lib["SkillLibrary"]
        S_Schema["SkillLibrarySchema"]
        DB["skillx_db/"]
    end

    JSONL --> T_Loader
    T_Loader --> T_Obj
    T_Obj --> T_Batch
    T_Batch -->|"Extraction/Refinement"| S_Lib
    S_Lib --> S_Schema
    S_Schema -->|"Serialization"| DB
```
**Sources:** [core/trajectory.py:180-216](), [data/schemas.py:67-149](), [core/skill.py:194-216]()

---

