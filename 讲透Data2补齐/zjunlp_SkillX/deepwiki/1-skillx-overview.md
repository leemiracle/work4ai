<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillX · page 1 SkillX Overview · fetched 2026-11-22 -->

# SkillX Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [__init__.py](__init__.py)
- [assets/overview.png](assets/overview.png)

</details>



**SkillX** is a fully automated framework designed to construct a reusable, plug-and-play skill knowledge base (KB) for LLM agents from their past experiences [README.md:27-28](). Instead of storing raw trajectories or loosely structured reflections, SkillX distills agent history into a structured three-level skill hierarchy that can be transferred across different base agents [README.md:29-35]().

The framework is designed to address the limitations of isolated learning and weak transferability in current agent architectures by providing a lightweight, itemized, and robust representation of experience [README.md:94-107]().

### The Three-Pillar Architecture

The SkillX pipeline is organized into three core stages that transform raw agent data into a refined knowledge base.

#### 1. Multi-Level Skill Extraction
SkillX transforms raw trajectories into a structured three-tier skill space:
*   **Planning Skills**: High-level task decomposition and step ordering [README.md:47]().
*   **Functional Skills**: Reusable multi-step tool-composition subroutines [README.md:48]().
*   **Atomic Skills**: Practical tool usage constraints and execution-oriented patterns [README.md:49]().

#### 2. Iterative Skill Refinement
To ensure the knowledge base remains high-quality and concise, SkillX performs:
*   **Skill Merging**: Consolidating redundant behaviors into single, comprehensive skills [README.md:60]().
*   **Quality Filtering**: Removing brittle, hallucinated, or non-portable skills [README.md:61]().
*   **Iterative Updates**: Modifying or keeping skills based on feedback across multiple epochs [README.md:62]().

#### 3. Exploratory Skill Expansion
SkillX proactively grows the library by identifying under-used or failure-prone tools, guiding environment exploration, and synthesizing new tasks to expand coverage beyond the initial training distribution [README.md:65-69]().

### Supported Benchmarks
SkillX is evaluated on and supports several challenging, long-horizon benchmarks:
*   **AppWorld**: User-interactive tasks involving complex app environments [README.md:35, 144]().
*   **BFCL-v3**: Berkeley Function Calling Leaderboard for tool usage [README.md:35, 145]().
*   **τ²-Bench**: A benchmark for tool-use agents in realistic scenarios [README.md:35, 146]().

### Codebase Conceptual Map

The following diagram bridges the high-level "Natural Language Space" (the tasks and plans) to the "Code Entity Space" (the classes and files that implement them).

**Figure 1: Knowledge Flow Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task Description"]
        Plan["Step-by-step Decomposition"]
    end

    subgraph "Code Entity Space"
        Trajectory["core/trajectory.py: Trajectory"]
        PlanSkill["core/skill.py: PlanSkill"]
        FuncSkill["core/skill.py: FunctionalSkill"]
        AtomicSkill["core/skill.py: AtomicSkill"]
        Library["core/skill.py: SkillLibrary"]
    end

    Task --> Trajectory
    Trajectory -- "PlanExtractor" --> PlanSkill
    PlanSkill --> Plan
    Trajectory -- "FunctionalSkillExtractor" --> FuncSkill
    Trajectory -- "AtomicSkillExtractor" --> AtomicSkill
    
    PlanSkill --> Library
    FuncSkill --> Library
    AtomicSkill --> Library
```
Sources: [__init__.py:10-21](), [README.md:45-50](), [README.md:114-119]()

### Repository Organization

The repository is structured to separate the core data models from the logic of extraction, refinement, and inference.

| Directory | Purpose |
| :--- | :--- |
| `core/` | Defines the foundational objects: `Skill`, `Trajectory`, and `SkillLibrary` [__init__.py:10-11](). |
| `extraction/` | Logic for distilling skills and plans from raw agent traces. |
| `filtering/` | Quality control modules to remove low-utility or invalid skills. |
| `clustering/` | Embedding-based grouping and LLM-driven merging of similar skills. |
| `expansion/` | Proactive exploration and task synthesis logic. |
| `inference/` | Retrieval and injection of skills into agent prompts at runtime. |
| `llm/` | The LLM client abstraction layer for model interactions. |
| `prompts/` | Registry of benchmark-specific prompt templates. |
| `skillx_db/` | The persistent storage for the generated skill knowledge bases. |

**Figure 2: Module Interaction Diagram**
```mermaid
graph LR
    subgraph "Input Processing"
        [TrajectoryLoader] --> [core/trajectory.py]
    end

    subgraph "The Pipeline"
        [core/trajectory.py] --> [extraction/skill_extractor.py]
        [extraction/skill_extractor.py] --> [filtering/pipeline.py]
        [filtering/pipeline.py] --> [clustering/merger.py]
    end

    subgraph "Output & Usage"
        [clustering/merger.py] --> [core/skill.py: SkillLibrary]
        [core/skill.py: SkillLibrary] --> [inference/retriever.py]
        [inference/retriever.py] --> [inference/benchmarks/]
    end
```
Sources: [README.md:52-57](), [README.md:112-130]()

### Next Steps

For more detailed information on specific parts of the SkillX framework, please refer to the following child pages:

*   **[Getting Started & Configuration](#1.1)**: Learn how to install the package and configure the `Settings` dataclass for different benchmarks and models.
*   **[Repository Structure & Module Map](#1.2)**: A deep dive into every directory and the public API surface defined in `__init__.py`.

---

