<!-- source: DeepWiki mcp.deepwiki.com · repo xlang-ai/CUA-Gym · page 4 Quality Filtering Pipeline · fetched 2026-12-07 -->

# Quality Filtering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [filter/benchmark_tasks.json](filter/benchmark_tasks.json)

</details>



The Quality Filtering Pipeline is a two-stage verification process applied to task triples (instruction, environment, reward) after they have successfully passed the adversarial co-generation loop. While the [Orchestrator Agent](#2.2) ensures functional correctness (i.e., the reward function correctly identifies the golden state), the filtering pipeline evaluates the **pedagogical quality**, **robustness**, and **instruction-alignment** of the generated tasks.

This process ensures that the final [CUA-Gym Dataset Format](#6.1) is free from fragile rewards, ambiguous instructions, or environment dependencies that would hinder Reinforcement Learning (RL) training.

### Two-Stage Filtering Overview

The pipeline consists of a programmatic LLM-based heuristic filter followed by a behavioral validation stage:

1.  **LLM Majority-Vote Filter**: An ensemble of independent LLM critics evaluates the task code and instructions against a strict taxonomy of failure modes.
2.  **Teacher Rollout (Optional)**: Successful tasks may be subjected to teacher model rollouts to verify that the instruction is solvable by a competent agent within the provided environment.

### Pipeline Flow: From Generation to Final Dataset

The following diagram illustrates how the filtering pipeline bridges the gap between raw generated code and the final verified dataset.

**Figure 1: Task Quality Verification Flow**
```mermaid
graph TD
    subgraph "Code Entity Space (output/final/)"
        A["config.json"] --> B["initial_setup.py"]
        A --> C["reward.py"]
        A --> D["task.json"]
    end

    subgraph "Quality Filtering Pipeline"
        E["majority_vote_filter.py"] -- "Reads Triple" --> A
        E -- "Invokes N times" --> F["critic_prompt.py"]
        F -- "Severity P0-P3" --> G["Verdict Aggregator"]
    end

    G -- "reject" --> H["Discard Task"]
    G -- "modify_query" --> I["Rewrite Instruction"]
    G -- "keep" --> J["Final Dataset"]

    I -- "Updates" --> D
    J -- "Saves to" --> K["tasks.parquet"]

    Sources: [README.md:43-44](), [filter/majority_vote_filter.py:1-50]()
```

---

### 4.1 Majority-Vote LLM Filter
The first stage of filtering is implemented in `filter/majority_vote_filter.py`. This script performs an asynchronous, multi-vote evaluation of each task. It is designed to mitigate the "hallucination" or inconsistency of a single LLM critic by requiring a consensus.

**Key Features:**
*   **Independent Voting**: Casts $N$ (typically 3) independent votes per task using high-reasoning models (e.g., `gpt-4o`).
*   **Verdict Types**:
    *   `keep`: The task is high quality and ready for use.
    *   `modify_query`: The environment and reward are solid, but the instruction (query) is underspecified or poorly phrased. The filter uses the LLM to rewrite the query into a `revised_query`.
    *   `reject`: The task has fatal flaws (e.g., P0 severity) and should be discarded.
*   **Train Poor Fit**: Identifies tasks that are technically "correct" but unsuitable for RL training (e.g., tasks requiring human-level subjective judgment).

For implementation details, concurrency controls, and result serialization, see **[Majority-Vote LLM Filter](#4.1)**.

Sources: [filter/majority_vote_filter.py:1-50](), [README.md:95-104]()

---

### 4.2 Critic Prompt and Taxonomy
The intelligence of the filtering pipeline resides in `filter/critic_prompt.py` and the associated `filter/taxonomy.yaml`. This system defines the "rubric" used by the LLM critics to grade task triples.

**Evaluation Dimensions:**
*   **Severity Mapping (P0-P3)**: A structured scale where `P0` represents fatal rejections (e.g., hidden dependencies, privileged system paths) and `P3` represents minor polish issues.
*   **Taxonomy Alignment**: Ensures tasks are correctly categorized by platform (Desktop/Web), domain (Productivity, Admin, etc.), and difficulty.
*   **Fragility Detection**: Specifically looks for rewards that rely on unstable heuristics, such as SSIM-like image comparisons or volatile app-state markers.

**Figure 2: Critic Logic and Code Association**
```mermaid
graph LR
    subgraph "Natural Language Rubric"
        T["taxonomy.yaml"] -- "Defines" --> D["Domains/Difficulty"]
        P["critic_prompt.py"] -- "Contains" --> S["SYSTEM_PROMPT"]
    end

    subgraph "Code Evaluation Logic"
        S -- "Checks" --> R["reward.py"]
        S -- "Checks" --> I["initial_setup.py"]
        R -- "P0: Fragile Reward" --> RJ["Reject"]
        I -- "P0: Hidden Dep" --> RJ
    end

    Sources: [filter/critic_prompt.py:1-100](), [filter/benchmark_tasks.json:1-26]()
```

For details on the specific rejection criteria and the prompt engineering used to identify "bitter lessons" in task generation, see **[Critic Prompt and Taxonomy](#4.2)**.

Sources: [filter/benchmark_tasks.json:1-26](), [filter/critic_prompt.py:1-50]()

---

