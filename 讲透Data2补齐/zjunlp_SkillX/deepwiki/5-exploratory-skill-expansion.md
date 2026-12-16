<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillX · page 5 Exploratory Skill Expansion · fetched 2026-11-22 -->

# Exploratory Skill Expansion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [expansion/__init__.py](expansion/__init__.py)
- [expansion/base.py](expansion/base.py)

</details>



The **Exploratory Skill Expansion** stage is the proactive pillar of the SkillX framework. While extraction and refinement focus on distilling existing experience, expansion focuses on growing the Skill Knowledge Base (KB) by discovering new capabilities. It identifies "blind spots" in the agent's current repertoire—specifically under-explored tools or frequent failure modes—and guides the agent to explore these areas to synthesize new, high-quality skills.

### Overview of the Expansion Pipeline

The expansion process follows a structured loop: analyzing historical performance, guiding environment exploration, and synthesizing new tasks from the resulting trajectories. This ensures the Skill KB evolves beyond the initial training distribution.

```mermaid
graph TD
    subgraph "Experience Analysis"
        A["Successful Trajectories"] --> B["ExperienceGuidedExplorer"]
        C["Failed Trajectories"] --> B
    end

    subgraph "Proactive Exploration"
        B -->|"Identify Gaps"| D["apis_to_explore"]
        B -->|"Identify Pitfalls"| E["apis_to_avoid"]
        D & E --> F["Environment Exploration"]
        F --> G["Exploration Trajectories"]
    end

    subgraph "Task Synthesis"
        G --> H["TaskSynthesizer"]
        H --> I["New Task Queries"]
        I --> J["Synthesized Trajectories"]
    end

    J -->|"Feed into Extraction"| K["Skill Library Growth"]

    style B stroke-width:2px
    style H stroke-width:2px
```
**Sources:** [README.md:64-70](), [expansion/base.py:10-90]()

---

### Experience-Guided Exploration

The core logic for identifying where the agent needs to improve resides in the `ExperienceGuidedExplorer`. This component implements the `BaseExpansionStrategy` to categorize API usage based on historical success and failure.

*   **API Categorization**: It examines trajectories to partition tools into `successful_apis`, `failed_apis`, and `unexplored_apis` [expansion/base.py:18-42]().
*   **Guidance Generation**: Based on this analysis, it constructs a structured exploration system prompt. This prompt instructs the agent to prioritize `apis_to_explore` while being cautious or avoiding `apis_to_avoid` [expansion/explorer.py:4-12]().
*   **Targeted Rollouts**: The explorer uses an `env_worker` to execute new trajectories in the environment, specifically targeting the identified gaps [expansion/base.py:44-67]().

For a detailed breakdown of the exploration logic and prompt construction, see **[Experience-Guided Exploration](#5.1)**.

**Sources:** [expansion/base.py:10-67](), [expansion/explorer.py:4-12]()

---

### Task Generation and Synthesis

Once exploration trajectories are collected, they must be converted into reusable training data. This is handled by the `TaskGenerator` and `TaskSynthesizer`.

*   **Trajectory-to-Task Conversion**: The `TaskSynthesizer` analyzes the raw actions taken during exploration and generates a natural language `query` that would realistically trigger those actions [expansion/base.py:69-90]().
*   **Structured Output**: Synthesized tasks are produced in a strict format containing the natural language query, a confidence score, and the expected action sequence [expansion/base.py:82-88]().
*   **Deduplication and Feedback**: The system ensures new tasks are not redundant compared to existing ones. These tasks are then converted back into trajectory formats using `tasks_to_trajectories()` to be processed by the standard extraction pipeline [expansion/task_generator.py:5-12]().

For details on the synthesis algorithms and output schemas, see **[Task Generation and Synthesis](#5.2)**.

**Sources:** [expansion/base.py:69-90](), [expansion/task_generator.py:5-12]()

---

### Technical Components Mapping

The following diagram bridges the high-level expansion concepts to the specific classes and methods implemented in the `expansion/` module.

```mermaid
classDiagram
    class BaseExpansionStrategy {
        <<abstract>>
        +analyze_experience(successful_trajs, failed_trajs)
        +explore(skill_library, env_worker, experience)
        +summarize(trajectories)
    }

    class ExperienceGuidedExplorer {
        +analyze_experience()
        +explore()
    }

    class TaskSynthesizer {
        +summarize(trajectories)
    }

    class TaskGenerator {
        +generate_tasks()
        +tasks_to_trajectories()
    }

    BaseExpansionStrategy <|-- ExperienceGuidedExplorer
    ExperienceGuidedExplorer --> TaskSynthesizer : "provides trajectories"
    TaskSynthesizer --> TaskGenerator : "outputs tasks"
```
**Sources:** [expansion/base.py:10-90](), [expansion/__init__.py:1-12]()

| Component | File Path | Role |
| :--- | :--- | :--- |
| `BaseExpansionStrategy` | [expansion/base.py:10-90]() | Abstract interface for expansion logic. |
| `ExperienceGuidedExplorer` | [expansion/explorer.py:4-12]() | Identifies API gaps and runs exploration. |
| `TaskSynthesizer` | [expansion/task_generator.py:5-12]() | Summarizes trajectories into NL tasks. |
| `TaskGenerator` | [expansion/task_generator.py:5-12]() | Manages the generation and conversion of task objects. |

---
**Next Steps:**
- To understand how exploration prompts are built, visit **[Experience-Guided Exploration](#5.1)**.
- To learn about the task synthesis formats, visit **[Task Generation and Synthesis](#5.2)**.

---

