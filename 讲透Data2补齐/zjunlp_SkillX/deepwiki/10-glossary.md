<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillX · page 10 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)
- [clustering/merger.py](clustering/merger.py)
- [core/skill.py](core/skill.py)
- [core/trajectory.py](core/trajectory.py)
- [expansion/explorer.py](expansion/explorer.py)
- [extraction/skill_extractor.py](extraction/skill_extractor.py)
- [filtering/pipeline.py](filtering/pipeline.py)
- [prompts/registry.py](prompts/registry.py)
- [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json](skillx_db/appworld/vanilla-iter1/func_atomic_skills.json)

</details>



This glossary defines the technical terms, architectural components, and domain-specific concepts used throughout the SkillX codebase. It serves as a reference for understanding the "Three-Pillar" architecture (Extraction, Refinement, Expansion) and the underlying data models.

## Core Data Concepts

### Skill
The fundamental unit of knowledge in SkillX. All skills, regardless of subtype, follow a **Unified 5-key Schema**: `name`, `document`, `content`, `tools`, and `metadata` [core/skill.py:3-9]().
*   **Implementation**: Defined in the `Skill` base class [core/skill.py:57-74]().
*   **Subtypes**:
    *   `FunctionalSkill`: Contains Python-like implementation code for multi-step subroutines [core/skill.py:119-135]().
    *   `AtomicSkill`: Encodes practical tool usage constraints and patterns, typically used in $\tau^2$-Bench [core/skill.py:136-156]().
    *   `PlanSkill`: Represents high-level task decomposition [core/skill.py:158-190]().

### Trajectory
A record of an agent's interaction with an environment to solve a specific task.
*   **Implementation**: `Trajectory` [core/trajectory.py:77-90]().
*   **Components**: Composed of `TrajectoryStep` objects, which pair an assistant action with environment feedback [core/trajectory.py:35-45]().
*   **Reward**: A numerical score (typically 0.0 to 1.0) indicating task success. A trajectory is considered "successful" if the reward exceeds a threshold (default 0.999) [core/trajectory.py:126-128]().

### Skill Library
A persistent container that organizes skills into planning, functional, and atomic categories. It supports versioning and benchmark-specific metadata [core/skill.py:194-207]().

---

## System Architecture: Natural Language to Code Entity Space

The following diagrams map the conceptual framework of SkillX to the specific classes and files responsible for execution.

### Extraction & Refinement Pipeline
This diagram shows how raw Natural Language trajectories are processed into structured code entities.

**Trajectory to Skill Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space (Trajectories)"
        A["User Task String"] --> B["Trajectory (Interaction History)"]
        B --> C["Environment Feedback"]
    end

    subgraph "Code Entity Space (SkillX Core)"
        B -- "PlanExtractor" --> D["PlanSkill (core/skill.py)"]
        D -- "FunctionalSkillExtractor" --> E["FunctionalSkill (core/skill.py)"]
        B -- "AtomicSkillExtractor" --> F["AtomicSkill (core/skill.py)"]
        
        E & F -- "DBSCANClustering" --> G["Skill Clusters"]
        G -- "SkillMerger (clustering/merger.py)" --> H["Merged Skill Objects"]
        H -- "TwoStageFilterPipeline" --> I["SkillLibrary (core/skill.py)"]
    end

    style D stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
**Sources:** [core/skill.py:1-207](), [extraction/skill_extractor.py:21-140](), [clustering/merger.py:13-18](), [filtering/pipeline.py:12-27]()

### Exploratory Expansion
This diagram maps the conceptual "Exploration" phase to the code entities that generate new training data.

**Exploration to Task Synthesis**
```mermaid
graph LR
    subgraph "Discovery Logic"
        EX["ExperienceGuidedExplorer (expansion/explorer.py)"]
        AN["analyze_experience()"]
    end

    subgraph "Code Entity Space"
        EX -- "extracts" --> UT["unexplored_apis (Set[str])"]
        EX -- "extracts" --> FA["failed_apis (Set[str])"]
        
        UT & FA -- "PromptRegistry.get('expansion')" --> LLM["LLM (llm/client.py)"]
        LLM -- "generates" --> TS["TaskSynthesizer (expansion/task_generator.py)"]
        TS -- "outputs" --> NT["New TrajectoryBatch (core/trajectory.py)"]
    end
```
**Sources:** [expansion/explorer.py:16-169](), [core/trajectory.py:181-208](), [prompts/registry.py:10-44]()

---

## Technical Terms & Components

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Omission Detection** | A mechanism in `AtomicSkillExtractor` that identifies tools used in a trajectory that are missing from the current Skill KB. | [extraction/skill_extractor.py:184-191]() |
| **Two-Stage Filtering** | A quality control pipeline. Stage 1 (`GeneralFilter`) checks domain specificity; Stage 2 (`ToolSchemaFilter`) validates tool parameters against JSON schemas. | [filtering/pipeline.py:12-27]() |
| **DBSCAN Clustering** | Density-based clustering used to group similar skills by their embedding distance before merging. | [clustering/dbscan.py]() |
| **Skill Merging** | The process of using an LLM to consolidate a cluster of redundant skills into a single, more comprehensive skill. | [clustering/merger.py:13-18]() |
| **Plan Rewriting** | Adapting a retrieved high-level plan to the specific constraints and entities of a new task at inference time. | [inference/plan_rewriter.py]() |
| **Tool Summarization** | Compressing verbose API responses (e.g., long JSON lists) into concise summaries to fit within LLM context windows during extraction. | [extraction/tool_summary.py]() |
| **Async Batch Processor** | A utility for concurrent execution of LLM calls with semaphore-based rate limiting. | [utils/async_utils.py]() |

---

## Domain Concepts

### Benchmark Support
SkillX is designed to be benchmark-agnostic but provides specialized logic for:
*   **AppWorld**: Focused on complex, multi-step functional skills involving cross-app data flow (e.g., Spotify to FileSystem) [README.md:144]().
*   **BFCL (Berkeley Function Calling Leaderboard)**: Focused on precise tool parameter usage [README.md:145]().
*   **$\tau^2$-Bench**: Focused on tool-centric atomic skills and long-horizon consistency [README.md:146]().

### Iterative Refinement (Epochs)
The Skill KB is built over multiple iterations (epochs). In each epoch, the system:
1.  **Extracts** skills from new or exploratory trajectories.
2.  **Updates** the library using `option: "add"`, `"modify"`, or `"keep"` based on whether a similar skill already exists [extraction/skill_extractor.py:117-121]().
3.  **Refines** the library via clustering, merging, and filtering.

**Sources:** [README.md:45-79](), [core/skill.py:18-27](), [extraction/skill_extractor.py:1-6](), [filtering/pipeline.py:1-27](), [prompts/registry.py:1-44]()