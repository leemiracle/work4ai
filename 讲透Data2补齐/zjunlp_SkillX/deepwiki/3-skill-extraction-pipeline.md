<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillX · page 3 Skill Extraction Pipeline · fetched 2026-11-22 -->

# Skill Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [extraction/__init__.py](extraction/__init__.py)
- [extraction/base.py](extraction/base.py)

</details>



The Skill Extraction Pipeline is the first major stage of the SkillX framework. It transforms raw agent trajectories—sequences of natural language queries, tool calls, and environment responses—into a structured, hierarchical **Skill Knowledge Base (KB)**. This pipeline distills verbose experience into reusable components that can be injected into agent prompts to improve success rates and execution efficiency.

### Pipeline Overview

The extraction process follows a structured sequence where trajectories are first cleaned, then decomposed into high-level plans, and finally converted into functional or atomic skills.

```mermaid
graph TD
    subgraph "Trajectory Space"
        T["Raw Trajectories (core/trajectory.py)"]
        TS["ToolSummary (extraction/tool_summary.py)"]
    end

    subgraph "Extraction Stage"
        PE["PlanExtractor (extraction/plan_extractor.py)"]
        FE["FunctionalSkillExtractor (extraction/skill_extractor.py)"]
        AE["AtomicSkillExtractor (extraction/skill_extractor.py)"]
    end

    subgraph "Skill Entity Space"
        PS["Plan Skills (core/skill.py)"]
        FS["Functional Skills (core/skill.py)"]
        AS["Atomic Skills (core/skill.py)"]
    end

    T --> TS
    TS -- "Summarized Feedback" --> PE
    PE -- "Plan Steps" --> FE
    T -- "Omission Detection" --> AE
    
    PE --> PS
    FE --> FS
    AE --> AS
```
**Sources:** [extraction/base.py:172-203](), [README.md:114-119]()

---

### Core Extraction Components

The pipeline is built on a set of specialized extractors that inherit from `BaseExtractor` [extraction/base.py:12-47](). These components utilize large language models (LLMs) and benchmark-specific prompts to perform the transformation.

#### 1. Tool Response Summarization
Before extraction begins, raw trajectories often contain extremely verbose tool outputs (e.g., large JSON responses or long HTML blocks). The `ToolSummary` class compresses these responses while preserving the essential information needed for skill extraction. This ensures the LLM context window is used efficiently.
*   **Key Logic:** Uses `summarize_trajectory()` to wrap tool feedback in `<feedback>` tags.
*   **For details, see [Tool Response Summarization](#3.4).**

#### 2. Plan Extraction
The `PlanExtractor` processes successful trajectories to derive high-level, step-by-step plans. Instead of focusing on specific syntax, it captures the logic and ordering of operations required to solve a task.
*   **Key Logic:** Uses the `extract()` method to produce a sequence of natural language steps.
*   **Output:** Plans are stored and can be merged via `PlanCombiner` if multiple successful trajectories exist for the same task.
*   **For details, see [Plan Extraction](#3.1).**

#### 3. Functional Skill Extraction
`FunctionalSkillExtractor` focuses on modularity. It iterates through the steps of a plan and generates Python-like subroutines that compose multiple tool calls into a single reusable "Skill". 
*   **Key Logic:** It evaluates whether to `add` a new skill, `modify` an existing one, or `keep` the current library based on the trajectory context.
*   **For details, see [Functional Skill Extraction](#3.2).**

#### 4. Atomic Skill Extraction
`AtomicSkillExtractor` uses an "omission-based" approach. It identifies specific tools used in trajectories that are not yet covered by the functional skill library or that have specific execution constraints.
*   **Key Logic:** It contrasts successful and failed trajectories to identify "missing" tool knowledge or practical usage patterns.
*   **For details, see [Atomic Skill Extraction (Omission-Based)](#3.3).**

---

### Data Flow: Trajectory to Skill Entity

The following diagram illustrates how data structures transition from the raw input formats to the structured entities stored in the `SkillLibrary`.

```mermaid
classDiagram
    class Trajectory {
        +List[TrajectoryStep] steps
        +float reward
        +str task_id
    }
    class TrajectoryStep {
        +str role
        +str content
        +ToolCall tool_call
    }
    class PlanExtractor {
        +extract(Trajectory)
    }
    class FunctionalSkill {
        +str name
        +str content
        +List[str] tools
    }
    class AtomicSkill {
        +str name
        +str document
    }

    Trajectory "1" *-- "many" TrajectoryStep : contains
    PlanExtractor ..> Trajectory : processes
    PlanExtractor ..> FunctionalSkill : generates
    Trajectory ..> AtomicSkill : triggers via omission
```
**Sources:** [extraction/base.py:12-47](), [extraction/plan_extractor.py:1-20](), [README.md:45-50]()

### Batch Processing and Concurrency
All extractors support high-throughput processing via the `extract_batch` method [extraction/base.py:91-111](). This method implements:
*   **Concurrency Control:** Uses `asyncio.Semaphore` to limit simultaneous LLM requests [extraction/base.py:140-145]().
*   **Error Isolation:** Individual item failures do not halt the entire batch [extraction/base.py:49-61]().
*   **Progress Tracking:** Integrated `tqdm` progress bars for long-running extraction jobs [extraction/base.py:127-135]().

**Sources:** [extraction/base.py:91-170]()

---

