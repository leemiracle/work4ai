<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillX · page 6 Inference: Skill Retrieval and Injection · fetched 2026-11-22 -->

# Inference: Skill Retrieval and Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference/__init__.py](inference/__init__.py)
- [inference/base.py](inference/base.py)

</details>



The Inference stage is the final phase of the SkillX pipeline, where the constructed **Skill Knowledge Base (Skill KB)** is utilized to enhance agent performance on new tasks. By transforming raw experience into a structured, hierarchical format, SkillX allows agents to bypass the "cold start" problem and avoid rediscovering common tool-use patterns or decomposition strategies.

The inference process primarily involves two components:
1.  **Skill Retrieval**: Dynamically fetching relevant plans and skills from the `SkillLibrary` based on the current task description.
2.  **Skill Injection**: Integrating the retrieved knowledge into the agent's prompt to guide its reasoning and execution.

### High-Level Inference Architecture

The following diagram illustrates how the inference components bridge the gap between Natural Language task descriptions and the execution of tool-based skills.

**SkillX Inference Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Task Description (User Query)"]
    end

    subgraph "Inference Engine (inference/)"
        Retriever["SkillRetriever (retriever.py)"]
        Rewriter["PlanRewriter (plan_rewriter.py)"]
    end

    subgraph "Code & Entity Space (skillx_db/)"
        PLib["Plan Library (plan.json)"]
        SLib["Skill Library (func_atomic_skills.json)"]
    end

    Task --> Retriever
    Retriever -- "Embedding Similarity" --> PLib
    Retriever -- "Embedding Similarity" --> SLib
    
    PLib -- "Retrieved Plans" --> Rewriter
    Rewriter -- "Adapted Plan" --> Agent["BenchmarkAgent (inference/benchmarks/)"]
    SLib -- "Retrieved Skills" --> Agent
    
    Agent -- "Tool Calls" --> Env["Benchmark Environment"]
```
**Sources:** [inference/base.py:7-98](), [inference/retriever.py:12-45](), [inference/plan_rewriter.py:10-25]()

---

### Skill Retrieval
The `SkillRetriever` class is responsible for searching the `SkillLibrary` to find the most relevant historical experiences for a given task. It uses an embedding-based approach (typically via `FAISS` or `HNSW` indices) to perform similarity searches across two distinct libraries: the **Plan Library** and the **Skill Library**.

*   **Plan Retrieval**: Finds high-level task decomposition strategies that match the user's intent.
*   **Skill Retrieval**: Fetches specific functional or atomic skills (Python-like subroutines or tool usage constraints) that are likely to be needed during execution.

For a deep dive into the retrieval mechanisms, similarity thresholds, and indexing, see **[Skill Retrieval](#6.1)**.

**Sources:** [inference/retriever.py:12-110](), [inference/base.py:7-47]()

---

### Plan Rewriting and Injection
Once plans and skills are retrieved, they must be "injected" into the agent's context. SkillX supports several execution modes, such as `plan_only`, `skill_only`, and the comprehensive `plan_with_skill` mode.

The `PlanRewriter` plays a crucial role here by taking a retrieved plan—which might be specific to a previous task's entities (e.g., a specific username or file path)—and adapting it to the current task context to ensure the agent isn't misled by outdated parameters.

**Benchmark-Specific Agents**
SkillX provides specialized agent implementations for different environments to handle their unique observation and action spaces:
*   `AppWorldAgent`: Optimized for multi-app interactive tasks.
*   `BFCLAgent`: Focused on precise tool calling.
*   `TauBenchAgent`: Designed for user-interactive retail/airline scenarios.

For details on how these agents integrate the skill library and the rewriting logic, see **[Plan Rewriting and Benchmark Agents](#6.2)**.

**Sources:** [inference/plan_rewriter.py:10-85](), [inference/base.py:49-98](), [README.md:134-155]()

---

### Summary of Inference Modes

The behavior of the `BaseAgent` is governed by the `mode` parameter, which determines how much of the Skill KB is exposed to the LLM.

| Mode | Description | Key Components Used |
| :--- | :--- | :--- |
| `vanilla` | Standard agent execution without external skill knowledge. | None |
| `plan_only` | Injects only the retrieved (and rewritten) high-level plans. | `PlanRewriter`, `SkillRetriever.retrieve_plan` |
| `skill_only` | Injects functional and atomic skills into the system prompt. | `SkillRetriever.retrieve_skills` |
| `plan_with_skill` | Full injection of both decomposition plans and implementation skills. | All Inference modules |

**Sources:** [inference/base.py:57-71](), [README.md:168-174]()

---

