<!-- source: DeepWiki mcp.deepwiki.com · repo stanford-iris-lab/meta-harness · page 5 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [ONBOARDING.md](ONBOARDING.md)
- [README.md](README.md)
- [reference_examples/terminal_bench_2/README.md](reference_examples/terminal_bench_2/README.md)
- [reference_examples/terminal_bench_2/claude_wrapper.py](reference_examples/terminal_bench_2/claude_wrapper.py)
- [reference_examples/terminal_bench_2/meta_harness.py](reference_examples/terminal_bench_2/meta_harness.py)
- [reference_examples/text_classification/README.md](reference_examples/text_classification/README.md)
- [reference_examples/text_classification/memory_system.py](reference_examples/text_classification/memory_system.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used in the Meta-Harness framework. It serves as a technical reference for understanding the relationship between the optimization theory described in the paper and the specific implementation details in the repository.

## Core Framework Concepts

The following terms represent the primary abstractions used across all experiments to facilitate the automated search of model harnesses.

### Proposer Agent
The "Meta" component of Meta-Harness. It is an LLM-based agent (typically Claude Code) responsible for generating new candidate harness code based on past performance data. It operates by reading the current codebase, observing the `evolution_summary.jsonl`, and writing new Python files to the `agents/` directory.
*   **Implementation:** Handled via `claude_wrapper.py` which invokes the `claude` CLI in `stream-json` mode [reference_examples/terminal_bench_2/claude_wrapper.py:128-140]().
*   **Guidance:** The agent is guided by a **Proposer Prior** defined in `SKILL.md` [reference_examples/terminal_bench_2/README.md:51-51]().

### Evolution Loop
The top-level iterative process that drives optimization. It follows a cycle of: **Propose** (generate new code) $\rightarrow$ **Validate** (smoke test) $\rightarrow$ **Benchmark** (full evaluation) $\rightarrow$ **Update Frontier** (rank results).
*   **State Management:** Tracked via `frontier_val.json` (the current best candidates) and `pending_eval.json` (candidates currently being benchmarked) [reference_examples/terminal_bench_2/meta_harness.py:81-83]().

### Pareto Frontier
The set of candidate harnesses that are optimal in the multi-objective space of **Accuracy** vs. **Efficiency** (e.g., context length or token cost). Meta-Harness prioritizes candidates that provide the best performance for a given resource budget.
*   **Logic:** Calculated in `benchmark.py` for text classification to visualize the trade-off between accuracy and character count [reference_examples/text_classification/README.md:33-35]().

### Proposer Prior (SKILL.md)
A structured markdown file that provides the Proposer Agent with domain-specific knowledge, successful patterns from previous iterations, and constraints on the harness architecture.
*   **Location:** `.claude/skills/meta-harness/SKILL.md` [reference_examples/text_classification/README.md:39-39]().

---

### Conceptual Mapping: Natural Language to Code
The following diagram maps high-level Meta-Harness concepts to their specific code entities and file locations.

**System Concept to Code Entity Map**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Candidate Harness"]
        B["Optimization History"]
        C["Search Guidance"]
        D["Execution Sandbox"]
    end

    subgraph "Code Entity Space"
        A --> E["agents/*.py"]
        B --> F["evolution_summary.jsonl"]
        C --> G["SKILL.md"]
        D --> H["Harbor / Runloop"]
    end

    E -.-> I["MemorySystem (ABC)"]
    E -.-> J["AgentHarness (Class)"]
    F -.-> K["meta_harness.py"]
    G -.-> L["claude_wrapper.py"]
    H -.-> M["run_eval.sh"]

    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
    style H stroke-width:2px
```

**Sources:** [reference_examples/terminal_bench_2/meta_harness.py:78-85](), [reference_examples/text_classification/README.md:38-39](), [reference_examples/terminal_bench_2/README.md:51-53]().

---

## Text Classification Domain

Specific terms related to the sequential text classification reference experiment.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **MemorySystem** | Abstract base class for all classification harnesses. Defines `predict` and `learn_from_batch`. | [reference_examples/text_classification/memory_system.py:61-61]() |
| **Inner Loop** | The evaluation engine that runs a single `MemorySystem` against a dataset in a sequential stream. | [reference_examples/text_classification/README.md:23-26]() |
| **Context Length** | The number of characters injected into the prompt, used as the primary efficiency metric. | [reference_examples/text_classification/memory_system.py:111-118]() |
| **JSON Extraction** | The process of robustly parsing LLM responses to find specific fields (e.g., "prediction"). | [reference_examples/text_classification/memory_system.py:13-13]() |

**Sources:** [reference_examples/text_classification/memory_system.py:1-128](), [reference_examples/text_classification/README.md:1-51]().

---

## Terminal-Bench 2 (TB2) Domain

Specific terms related to the autonomous agent scaffold evolution experiment.

### Harbor
The execution framework used to run agents against the Terminal-Bench 2 dataset. It handles environment setup and task verification.
*   **Integration:** Triggered via the `harbor_run` function in the evolution loop [reference_examples/terminal_bench_2/meta_harness.py:139-139]().

### Runloop
The cloud-based sandbox infrastructure where Terminal-Bench tasks are physically executed to ensure safety and reproducibility.
*   **Configuration:** Requires `RUNLOOP_API_KEY` and is invoked via `run_eval.sh` [reference_examples/terminal_bench_2/README.md:42-43]().

### AgentHarness (TB2)
The interface for agent scaffolds in the TB2 experiment. Unlike the classification memory system, these are full agents capable of tool-use and multi-step planning.
*   **Baseline:** `baseline_kira.py` defines the `TerminusKira` agent [reference_examples/terminal_bench_2/README.md:52-53]().

---

### Data Flow: Evolution Signal Processing
This diagram illustrates how raw execution results from the sandbox are transformed into the "Evolution Signal" that informs the next generation of harnesses.

**TB2 Result Processing Flow**

```mermaid
sequenceDiagram
    participant S as Harbor Sandbox
    participant P as parse_job_results
    participant C as compute_pass_rates
    participant M as meta_harness.py
    participant G as Proposer Agent

    S->>P: trial_dir/result.json
    Note over P: Reads rewards from<br/>'verifier_result'
    P->>C: task_rewards {task: [r1, r2]}
    C->>M: avg (total_passes / total_trials)
    M->>M: update_frontier()
    M->>G: evolution_summary.jsonl
    Note over G: Proposes agents/*.py
```

**Sources:** [reference_examples/terminal_bench_2/meta_harness.py:187-230](), [reference_examples/terminal_bench_2/meta_harness.py:233-248](), [reference_examples/terminal_bench_2/meta_harness.py:83-84]().

---

## Abbreviations & Metrics

*   **ABC:** Abstract Base Class. Used for `MemorySystem` [reference_examples/text_classification/memory_system.py:61]().
*   **Pass Rate:** In TB2, defined as `total_passes / total_trials` across the 89-task dataset [reference_examples/terminal_bench_2/meta_harness.py:233-248]().
*   **Smoke Test:** A fast evaluation on a single simple task (`extract-elf`) to verify a candidate doesn't crash before a full run [reference_examples/terminal_bench_2/meta_harness.py:96-96]().
*   **Val vs. Test:** Meta-Harness performs search on the **Validation** set (e.g., the `hard` subset or full TB2 with low trials) and reserves the **Test** set for final reporting to prevent over-fitting [ONBOARDING.md:61-62]().

**Sources:** [reference_examples/terminal_bench_2/meta_harness.py:1-248](), [ONBOARDING.md:1-121]().