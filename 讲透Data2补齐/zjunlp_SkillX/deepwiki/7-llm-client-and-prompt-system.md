<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillX · page 7 LLM Client and Prompt System · fetched 2026-11-22 -->

# LLM Client and Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/__init__.py](llm/__init__.py)
- [prompts/__init__.py](prompts/__init__.py)
- [prompts/registry.py](prompts/registry.py)

</details>



The **LLM Client and Prompt System** forms the backbone of the SkillX pipeline, providing a unified interface for Large Language Model (LLM) interactions and a centralized repository for the complex prompts required for skill extraction, refinement, and expansion. By abstracting the communication logic and prompt management, SkillX ensures consistency across different benchmarks and robust handling of API failures.

### System Architecture

The interaction between the core pipeline and the LLM involves two primary components: the `LLM` client, which manages the network and execution logic, and the `PromptRegistry`, which manages the linguistic templates.

#### Natural Language to Code Entity Space Mapping

The following diagram illustrates how the system bridges high-level pipeline requests to specific code entities and LLM calls.

**LLM Interaction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Pipeline Stages)"
        A["ExtractionStage"]
        B["RefinementStage"]
        C["ExpansionStage"]
    end

    subgraph "Code Entity Space (System Core)"
        D["PromptRegistry"]
        E["LLM Client"]
        F["ChatOpenAI Wrapper"]
    end

    A -- "get('plan_extraction')" --> D
    B -- "get('skill_merge')" --> D
    C -- "get('exploration')" --> D

    D -- "Template String" --> E
    E -- "ainvoke() / invoke()" --> F
    F -- "API Request" --> G["External LLM API"]
```
*Sources: [prompts/registry.py:10-44](), [llm/client.py:15-50]()*

---

### LLM Client

The `LLM` class is the primary interface for all model interactions within SkillX. Rather than calling model APIs directly, components use this wrapper to benefit from built-in resilience and validation features.

Key responsibilities include:
*   **Async Execution**: Native support for `ainvoke()` to facilitate high-throughput batch processing via `AsyncBatchProcessor`.
*   **Resilience**: Implementation of retry logic and exponential backoff for rate limits.
*   **Context Management**: Automatic halving of token limits when encountering context window errors.
*   **Output Validation**: Use of regex-based extractors to ensure the LLM response adheres to the expected tags (e.g., `<plan>`, `<skill>`, or `<feedback>`).

For details on implementation and configuration, see **[LLM Client](#7.1)**.

*Sources: [llm/client.py:15-120](), [llm/__init__.py:1-6]()*

---

### Prompt Registry and Modules

The `PromptRegistry` acts as a centralized clearinghouse for all system prompts. It organizes prompts by `prompt_type` and `benchmark`, allowing the system to tailor its extraction and filtering logic to the specific nuances of datasets like **AppWorld**, **BFCL**, or **τ²-Bench**.

#### Registry Mechanism
The registry uses a fallback mechanism: if a benchmark-specific prompt is not found, it defaults to a general template. This allows for rapid scaling to new benchmarks without rewriting every prompt.

| Prompt Type | Description | Module Reference |
| :--- | :--- | :--- |
| `plan_extraction` | Derives plans from trajectories | `plan_prompts.py` |
| `skill_extraction` | Converts plan steps to Python skills | `skill_prompts.py` |
| `general_filter` | Validates skill quality and syntax | `filter_prompts.py` |
| `skill_merge` | Consolidates similar skills | `merge_prompts.py` |
| `expansion` | Guides exploration of new APIs | `expansion_prompts.py` |

For details on prompt organization and the fallback mechanism, see **[Prompt Registry and Prompt Modules](#7.2)**.

**Prompt Resolution Logic**
```mermaid
graph TD
    Request["Request: get(type, benchmark)"]
    CheckBench{"Benchmark Specific?"}
    CheckDefault{"Default Available?"}
    ReturnBench["Return Benchmark Prompt"]
    ReturnDefault["Return Default Prompt"]
    ReturnEmpty["Return Empty String"]

    Request --> CheckBench
    CheckBench -- "Yes" --> ReturnBench
    CheckBench -- "No" --> CheckDefault
    CheckDefault -- "Yes" --> ReturnDefault
    CheckDefault -- "No" --> ReturnEmpty
```
*Sources: [prompts/registry.py:10-84](), [prompts/__init__.py:1-20]()*

---

### Child Pages
*   **[LLM Client](#7.1)**: Deep dive into the `LLM` class, async invocation, retry logic, and regex validation.
*   **[Prompt Registry and Prompt Modules](#7.2)**: Detailed breakdown of the `PromptRegistry` and the specific templates used across the SkillX pipeline.

---

