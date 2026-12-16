<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/envharness · page 8 Reasoning Bank and Skill Induction · fetched 2026-11-24 -->

# Reasoning Bank and Skill Induction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/reasoning_bank/__init__.py](envharness/reasoning_bank/__init__.py)
- [envharness/reasoning_bank/bank.py](envharness/reasoning_bank/bank.py)
- [envharness/reasoning_bank/embed.py](envharness/reasoning_bank/embed.py)
- [envharness/reasoning_bank/induce.py](envharness/reasoning_bank/induce.py)

</details>



The **Reasoning Bank** is a test-time training mechanism designed to improve agent performance by distilling successful strategies from past experiences into a structured "memory" that can be retrieved at inference time. This pipeline transforms raw execution traces into high-level skills, stores them in a vector-searchable database, and injects relevant insights into the policy agent's prompt based on the current task context.

For technical details on storage and retrieval, see [Bank Storage and Retrieval](#8.1).
For technical details on the induction process, see [Skill Induction from Traces](#8.2).

### System Overview

The Reasoning Bank operates in two primary phases:
1.  **Induction (Training/Offline):** Trajectories (sequences of actions and observations) are processed by an LLM using specialized system instructions to extract "Memory Items."
2.  **Retrieval (Inference/Online):** When an agent starts a new task, the system embeds the task description, retrieves the most relevant `MemoryItem` objects from the `Bank` using cosine similarity or Maximal Marginal Relevance (MMR), and prepends them to the prompt.

### Data Flow and Code Entities

The following diagram illustrates how raw environment traces are transformed into code entities within the `envharness.reasoning_bank` package.

**Trace to Memory Item Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Traces & Prompts)"
        T["Trace (JSONL)"] -- "format_trajectory()" --> FT["Formatted Text Trajectory"]
        SI["SUCCESSFUL_SI / FAILED_SI"] -- "LLM Completion" --> MD["Markdown Skills"]
    end

    subgraph "Code Entity Space (envharness.reasoning_bank)"
        FT --> IND["induce_memory_items()"]
        MD -- "parse_memory_items()" --> MI_DICT["Skill Dicts"]
        MI_DICT -- "embed_texts()" --> MI["MemoryItem Class"]
        MI -- "Bank.add()" --> B["Bank Class"]
        B -- "Bank.save()" --> JSONL["bank.jsonl"]
    end

    T -.-> [envharness/core/types.py:107-120]
    IND -.-> [envharness/reasoning_bank/induce.py:228-261]
    MI -.-> [envharness/reasoning_bank/bank.py:44-62]
    B -.-> [envharness/reasoning_bank/bank.py:64-157]
```
**Sources:** [envharness/reasoning_bank/__init__.py:29-47](), [envharness/reasoning_bank/bank.py:29-34](), [envharness/reasoning_bank/induce.py:29-34]()

---

### Bank Storage and Retrieval

The `Bank` serves as a persistent, append-only store for reasoning items. Each `MemoryItem` contains a title, a description (the "when to use" trigger), the actual strategy content, and a vector embedding generated via `embed_texts`.

Key features of the bank include:
*   **Vector Search:** Implements cosine similarity to find items relevant to the current task's state or goal [envharness/reasoning_bank/bank.py:103-128]().
*   **MMR Diversity:** To avoid filling the prompt with near-duplicate strategies from the same source task, the bank supports **Maximal Marginal Relevance (MMR)** retrieval, which balances relevance with diversity [envharness/reasoning_bank/bank.py:136-151]().
*   **JSONL Persistence:** Banks are stored as line-delimited JSON for easy inspection and manual editing [envharness/reasoning_bank/bank.py:73-101]().

For details, see [Bank Storage and Retrieval](#8.1).

**Sources:** [envharness/reasoning_bank/bank.py:44-62](), [envharness/reasoning_bank/bank.py:103-151](), [envharness/reasoning_bank/embed.py:61-84]()

---

### Skill Induction from Traces

Skill Induction (SI) is the process of converting an agent's `Trace` (a sequence of `Step` objects) into generalized reasoning items. The system uses specific prompts to guide the LLM in identifying why an agent succeeded or failed.

The induction pipeline supports several modes:
*   **Single Trajectory:** Distilling skills from one successful or failed attempt [envharness/reasoning_bank/induce.py:228-261]().
*   **Paired Difference:** Contrasting a successful attempt against a failed attempt on the same task to identify the "critical path" to success [envharness/reasoning_bank/induce.py:311-344]().
*   **Parallel Induction:** Distilling skills across multiple trajectories of the same task to find common patterns [envharness/reasoning_bank/induce.py:263-309]().

**Retrieval Integration in Policy Agents**
```mermaid
graph LR
    subgraph "Policy Execution"
        PA["PolicyAgent"] -- "1. query_text" --> B["Bank.retrieve()"]
        B -- "2. list[MemoryItem]" --> PA
        PA -- "3. Augment Prompt" --> LLM["LLM Completion"]
    end

    subgraph "Infrastructure"
        E["embed_texts()"] -- "litellm" --> V["Vector"]
    end

    B -- "calls" --> E
    PA -.-> [envharness/agents/policy.py:1-50]
    B -.-> [envharness/reasoning_bank/bank.py:103-110]
```

For details, see [Skill Induction from Traces](#8.2).

**Sources:** [envharness/reasoning_bank/induce.py:228-261](), [envharness/reasoning_bank/induce.py:311-344](), [envharness/reasoning_bank/induce.py:162-174]()

---

