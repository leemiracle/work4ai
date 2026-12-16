<!-- source: DeepWiki mcp.deepwiki.com · repo stanford-iris-lab/meta-harness · page 4 Reference Experiment: Terminal-Bench 2 · fetched 2026-11-13 -->

# Reference Experiment: Terminal-Bench 2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference_examples/terminal_bench_2/README.md](reference_examples/terminal_bench_2/README.md)
- [reference_examples/terminal_bench_2/SETUP.md](reference_examples/terminal_bench_2/SETUP.md)

</details>



The Terminal-Bench 2 (TB2) reference experiment demonstrates the Meta-Harness evolution loop applied to a complex software engineering and system administration domain. It optimizes agent scaffolds across 89 terminal-based tasks using the **Harbor** framework and **Runloop** sandboxes.

## Overview

In this experiment, the Meta-Harness framework evolves the logic and prompting of a terminal agent to improve its success rate on the TB2 dataset. The system uses a "Proposer" (Claude 3.5 Sonnet) to modify the agent's implementation, which is then benchmarked against a set of tasks involving file manipulation, system configuration, and software installation.

### Key Components

| Component | Description |
| :--- | :--- |
| **Dataset** | `terminal-bench@2.0`, consisting of 89 tasks [reference_examples/terminal_bench_2/SETUP.md:38-41](). |
| **Sandbox** | Remote execution environment provided by `runloop` [reference_examples/terminal_bench_2/SETUP.md:3-7](). |
| **Harbor** | The execution engine used to orchestrate agent-environment interactions [reference_examples/terminal_bench_2/SETUP.md:73-77](). |
| **Meta-Harness** | The evolution loop defined in `meta_harness.py` that manages the search for better agent scaffolds [reference_examples/terminal_bench_2/meta_harness.py:1-20](). |

### System Data Flow

The following diagram illustrates how the Meta-Harness evolution loop bridges high-level natural language instructions into executable code entities within the TB2 experiment.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Proposer Prior (SKILL.md)"] --> B["Claude Code CLI"]
        B -- "Natural Language Edits" --> C["Agent Implementation (Python)"]
    end

    subgraph "Code Entity Space"
        C -- "baseline_kira.py" --> D["TerminusKira Class"]
        D -- "execute_commands" --> E["Harbor Engine"]
        E -- "runloop environment" --> F["Terminal Sandbox"]
        F -- "Task Success/Failure" --> G["parse_results()"]
        G -- "Update Frontier" --> H["evolution_summary.jsonl"]
    end

    H -- "Feedback for next iteration" --> B
```
**Sources:** [reference_examples/terminal_bench_2/README.md:49-54](), [reference_examples/terminal_bench_2/meta_harness.py:1-20]()

---

## Sub-Topics and Child Pages

### [4.1 Setup & Environment Configuration](#)
This section covers the prerequisites for running the TB2 experiment. It details the installation process using `uv`, the configuration of `ANTHROPIC_API_KEY` and `RUNLOOP_API_KEY`, and the "smoke check" procedure using the `extract-elf` task to verify connectivity.
*   **Key Files:** `pyproject.toml`, `SETUP.md`.
*   **Details:** See [Setup & Environment Configuration](#4.1).

### [4.2 Meta-Harness Evolution Loop (TB2)](#)
The core logic resides in `meta_harness.py`. This page explains the lifecycle of a "KIRA track" evolution, including Phase 0 (baselining), the propose-validate-benchmark pipeline, and how the system handles state persistence and graceful interruptions.
*   **Key Files:** `meta_harness.py`, `evolution_summary.jsonl`.
*   **Details:** See [Meta-Harness Evolution Loop (TB2)](#4.2).

### [4.3 Evaluation Script & Harbor Integration](#)
Documents the `scripts/run_eval.sh` wrapper, which acts as the bridge between the evolution loop and the Harbor execution engine. It covers task set selection (full vs. hard), concurrency management, and the use of wall-clock timeouts.
*   **Key Files:** `scripts/run_eval.sh`.
*   **Details:** See [Evaluation Script & Harbor Integration](#4.3).

### [4.4 Agent Implementations](#)
Detailed breakdown of the baseline agents provided in the experiment. It explores `AgentHarness` (TerminusKira), native tool-calling (e.g., `execute_commands`, `image_read`), marker-based polling for performance, and Anthropic prompt caching.
*   **Key Files:** `agents/baseline_kira.py`, `prompt-templates/terminus-kira.txt`.
*   **Details:** See [Agent Implementations](#4.4).

---

## Execution Logic and Sandbox Interaction

The TB2 experiment relies on a specific interaction pattern where the agent operates within a remote sandbox. The `Harbor` engine facilitates this by importing the agent class and mapping its tool calls to sandbox actions.

```mermaid
sequenceDiagram
    participant MH as meta_harness.py
    participant RE as run_eval.sh
    participant H as Harbor CLI
    participant A as AgentHarness (TerminusKira)
    participant S as Runloop Sandbox

    MH->>RE: Invoke eval script
    RE->>H: harbor run --agent-import-path agents.baseline_kira:AgentHarness
    H->>A: Initialize instance
    A->>S: execute_commands(cmd="ls -R")
    S-->>A: stdout/stderr output
    A->>A: parse_results / tool_calling
    A->>S: task_complete()
    S-->>H: Task Result (Success/Failure)
    H-->>RE: Exit Code / JSON Results
    RE-->>MH: Result Summary
```
**Sources:** [reference_examples/terminal_bench_2/SETUP.md:3-7](), [reference_examples/terminal_bench_2/README.md:23-30](), [reference_examples/terminal_bench_2/agents/baseline_kira.py:1-50]()

## Performance and Cost Considerations

Running the full TB2 evolution is resource-intensive. The default configuration uses **Claude 3 Opus** (version 4.6) and targets 89 tasks with 2 trials each.
*   **Cost:** Approximately $500 per iteration [reference_examples/terminal_bench_2/README.md:55-57]().
*   **Runtime:** 4-6 hours at a concurrency of 50 [reference_examples/terminal_bench_2/README.md:55-57]().
*   **Sensitivity:** Highly dependent on Anthropic API tier limits and Runloop sandbox quota [reference_examples/terminal_bench_2/README.md:42-47]().

**Sources:** [reference_examples/terminal_bench_2/README.md:55-60](), [reference_examples/terminal_bench_2/SETUP.md:32-35]()

---

