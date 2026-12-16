# Page: Meta-Harness Overview

# Meta-Harness Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [assets/repo.png](assets/repo.png)

</details>



Meta-Harness is a framework designed for the automated search and optimization of task-specific **model harnesses**. A harness is defined as the code surrounding a fixed base model that manages state, retrieval, and data presentation while the model performs a task [README.md:1-6]().

The framework automates the discovery of optimal harness configurations—such as memory systems or agent scaffolds—by treating the harness itself as an optimizable entity within an evolution loop.

### Core Optimization Loop

The central concept of Meta-Harness is an iterative evolution cycle. In this loop, a **Proposer Agent** (typically Claude Code) suggests modifications to the harness code, which are then validated and benchmarked to guide subsequent improvements.

#### High-Level Optimization Flow
The diagram below illustrates how the natural language goals of a developer are translated into executable code entities through the Meta-Harness loop.

**Evolution Loop: Concept to Code**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Goal (domain_spec.md)"]
        B["Proposer Feedback (evolution_summary.jsonl)"]
    end

    subgraph "Code Entity Space"
        C["Proposer Agent (claude_wrapper.py)"]
        D["Candidate Harness (e.g., MemorySystem)"]
        E["Evaluation Engine (inner_loop.py / harbor)"]
        F["Frontier Manager (meta_harness.py)"]
    end

    A --> C
    C -- "Proposes" --> D
    D -- "Executed by" --> E
    E -- "Metrics" --> F
    F -- "Update Frontier" --> B
    B -- "Context for next Iteration" --> C
```
Sources: [README.md:36-41](), [reference_examples/text_classification/meta_harness.py:1-50](), [reference_examples/terminal_bench_2/meta_harness.py:1-50]()

### Repository Organization

The repository is structured into a core onboarding flow and two distinct reference experiments that demonstrate the framework's versatility across different domains.

| Directory | Purpose |
| :--- | :--- |
| `reference_examples/text_classification/` | Optimization of **Memory Systems** for sequential text classification tasks [README.md:12](). |
| `reference_examples/terminal_bench_2/` | Evolution of **Agent Scaffolds** for complex terminal-based tasks [README.md:13](). |
| `assets/` | Documentation assets and diagrams [README.md:3](). |
| `ONBOARDING.md` | The entry point for applying the framework to a new domain [README.md:38](). |

#### Domain-Specific Implementations
Each experiment bridges the abstract Meta-Harness concept to specific code implementations.

**Experiment Entity Mapping**
```mermaid
graph LR
    subgraph "Text Classification Domain"
        TC_M["meta_harness.py"] --- TC_C["MemorySystem (ABC)"]
        TC_C --- TC_I["inner_loop.py"]
    end

    subgraph "Terminal-Bench 2 Domain"
        TB_M["meta_harness.py"] --- TB_A["AgentHarness"]
        TB_A --- TB_H["Harbor Execution"]
    end

    subgraph "Shared Infrastructure"
        W["claude_wrapper.py"]
    end

    TC_M -.-> W
    TB_M -.-> W
```
Sources: [README.md:11-14](), [reference_examples/text_classification/README.md:1-20](), [reference_examples/terminal_bench_2/README.md:1-20]()

### Getting Started

To begin using Meta-Harness, you must configure your environment and API keys. The framework uses `uv` for dependency management.

*   **Quick Start**: You can run a single iteration of the text classification experiment using `uv run python meta_harness.py --iterations 1` [README.md:20-24]().
*   **Onboarding**: For new domains, the `ONBOARDING.md` file provides a protocol to generate a `domain_spec.md`, which defines the constraints and goals for the Proposer Agent [README.md:38-39]().

For detailed setup instructions, see **[Getting Started & Configuration](#1.1)**.

### Applying to New Domains

Meta-Harness is designed to be extensible. By providing a `domain_spec.md` and a wrapper for a proposer agent (like `claude_wrapper.py`), users can apply the evolution loop to any task where a "harness" can be programmatically defined and evaluated [README.md:36-42]().

For a guide on implementing a new domain, see **[Applying Meta-Harness to a New Domain](#1.2)**.

### Reference
If you use this framework in your research, please cite the following paper:
> Lee, Y., et al. (2026). Meta-Harness: End-to-End Optimization of Model Harnesses. [CITATION.cff:1-39]()

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [reference_examples/terminal_bench_2/pyproject.toml](reference_examples/terminal_bench_2/pyproject.toml)
- [reference_examples/text_classification/pyproject.toml](reference_examples/text_classification/pyproject.toml)

</details>



This page provides a technical guide for setting up the Meta-Harness environment, configuring the necessary API keys, and executing initial smoke tests for both the **Text Classification** and **Terminal-Bench 2** reference experiments.

## Environment Setup

Meta-Harness uses `uv` for dependency management and environment isolation. Each reference experiment maintains its own `pyproject.toml` to ensure specific dependency versions (e.g., `litellm`, `tenacity`, and domain-specific libraries like `harbor`) are correctly resolved.

### Prerequisites
- **Python**: Versions >= 3.11 are required for Text Classification, while Terminal-Bench 2 specifically targets >= 3.12 [reference_examples/text_classification/pyproject.toml:4-4](), [reference_examples/terminal_bench_2/pyproject.toml:4-4]().
- **uv**: It is recommended to use `uv` for fast, reproducible installs.

### Installation Steps

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/stanford-iris-lab/meta-harness.git
    cd meta-harness
    ```

2.  **Initialize Environments**:
    Navigate to the desired experiment directory and sync dependencies.
    
    **For Text Classification:**
    ```bash
    cd reference_examples/text_classification
    uv sync
    ```
    
    **For Terminal-Bench 2:**
    ```bash
    cd reference_examples/terminal_bench_2
    uv sync
    ```

### Dependency Architecture
The following diagram illustrates how the environment is partitioned across the repository.

**Environment Dependency Mapping**
```mermaid
graph TD
    subgraph "Root_Directory"
        ENV_EX[".env.example"]
        GIT_IGN[".gitignore"]
    end

    subgraph "Text_Classification_Env"
        TC_PY["reference_examples/text_classification/pyproject.toml"]
        TC_DEPS["datasets, litellm, openai-harmony, tenacity, tqdm"]
    end

    subgraph "Terminal_Bench_2_Env"
        TB_PY["reference_examples/terminal_bench_2/pyproject.toml"]
        TB_DEPS["harbor, terminal-bench, litellm, tenacity, python-dotenv"]
    end

    TC_PY --> TC_DEPS
    TB_PY --> TB_DEPS
    TC_PY -.-> ENV_EX
    TB_PY -.-> ENV_EX
```
**Sources:** [reference_examples/text_classification/pyproject.toml:1-11](), [reference_examples/terminal_bench_2/pyproject.toml:1-11]()

---

## Configuration & API Keys

Meta-Harness relies on external LLM providers and sandbox environments. Configuration is managed via a `.env` file at the root or within the experiment directories.

### Configuring .env
Copy the provided template and fill in the required keys:
```bash
cp .env.example .env
```

The following keys are supported in `.env.example`:
- `ANTHROPIC_API_KEY`: Required for Claude-based Proposer Agents.
- `OPENAI_API_KEY`: Used for GPT models in benchmarks.
- `RUNLOOP_API_KEY`: Required for Terminal-Bench 2 to provision remote sandboxes.
- `LOCAL_LLM_HOST` / `LOCAL_LLM_PORT`: For connecting to local inference servers (default: localhost:30000).

**Sources:** [.env.example:1-9]()

---

## Running Quick-Start Commands

Once the environment is synced and keys are configured, use these commands to verify the installation.

### 1. Text Classification Smoke Test
This experiment optimizes memory systems for sequential classification. To verify the inner loop and LLM connectivity:

```bash
cd reference_examples/text_classification
# Run a single evaluation with a baseline memory system
uv run python inner_loop.py --model gpt-4o-mini --dataset tweet_eval --memory_system NoMemory --n_examples 10
```

### 2. Terminal-Bench 2 Smoke Test
This experiment evolves agent scaffolds for terminal tasks. It requires `harbor` and `terminal-bench` (sourced from git) [reference_examples/terminal_bench_2/pyproject.toml:17-17]().

```bash
cd reference_examples/terminal_bench_2
# Run the meta-harness evolution loop with a small budget
uv run python meta_harness.py --experiment-name smoke_test --max-iterations 1
```

### Data Flow for Initialization
The diagram below shows how the configuration files interact with the execution entities during a "Smoke Test" run.

**Configuration Data Flow**
```mermaid
sequenceDiagram
    participant User
    participant CLI as "uv run python"
    participant ENV as ".env File"
    participant PYP as "pyproject.toml"
    participant LLM as "Provider API (Anthropic/OpenAI)"

    User->>CLI: Execute smoke-test command
    CLI->>PYP: Resolve dependencies (uv)
    CLI->>ENV: Load API Keys (python-dotenv)
    CLI->>LLM: Authenticate & Request
    LLM-->>CLI: Return Model Response
    CLI-->>User: Display Results/Logs
```
**Sources:** [reference_examples/terminal_bench_2/pyproject.toml:9-9](), [.env.example:1-6]()

---

## Ignored Files and Artifacts
The framework generates significant logging and experience data. The `.gitignore` is configured to exclude these from version control to prevent bloat and credential leakage:
- `**/data/`: All dataset and local result files.
- `experience/`: Iteration logs from the evolution loop.
- `.env`: Local secrets.
- `__pycache__`, `.venv`, `.ruff_cache`: Tooling artifacts.

**Sources:** [.gitignore:138-140](), [.gitignore:192-192](), [.gitignore:210-213]()

---

# Page: Applying Meta-Harness to a New Domain

# Applying Meta-Harness to a New Domain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ONBOARDING.md](ONBOARDING.md)

</details>



This page provides a technical walkthrough for extending the Meta-Harness framework to a new problem domain. It details the onboarding protocol, the structure of the domain specification, and the technical criteria used to determine if a domain is suitable for harness optimization.

## Assessing Domain Fit

Meta-Harness is designed for domains where the primary performance bottleneck is not the base model's raw reasoning capability, but rather how information is managed, retrieved, and presented to that model.

### Favorable Domain Properties
A domain is a strong candidate for Meta-Harness if it satisfies several of the following criteria:
*   **Multi-step/Long-horizon:** Tasks where harness choices (like memory management or tool-use scaffolding) significantly impact the outcome [ONBOARDING.md:28-30]().
*   **Repeated Episodes:** The domain involves recurring tasks or workflows rather than one-off bespoke problems [ONBOARDING.md:31-31]().
*   **Fixed Base Model:** The optimization focus is on retrieval, context construction, or planning around a frozen model [ONBOARDING.md:32-32]().
*   **Measurable Loop:** A stable success metric exists, and there is evidence that changing the harness can drive gains [ONBOARDING.md:33-33]().
*   **Searchable Dataset:** The search set is large enough to expose failure modes but small enough for iterative evaluation [ONBOARDING.md:34-34]().

### Poor Fit Scenarios
Meta-Harness is typically a poor fit when:
*   Gains depend primarily on changing the base model itself [ONBOARDING.md:39-39]().
*   The task lacks a stable or automated evaluation loop [ONBOARDING.md:39-39]().

## The Onboarding Protocol

The transition from a natural language problem description to a technical implementation is governed by the `ONBOARDING.md` conversation protocol. This protocol ensures that all technical requirements are defined before any code is written.

### Conversation Flow
The protocol follows a strict iterative loop:
1.  **Initial Description:** The user provides a one-paragraph summary of the domain [ONBOARDING.md:89-89]().
2.  **Running Summary:** The system maintains a stateful summary covering tasks, harness interface, evaluation, and budget [ONBOARDING.md:20-20]().
3.  **Focused Querying:** The system identifies missing fields and asks 1-2 focused questions at a time [ONBOARDING.md:19-19]().
4.  **Specification Generation:** Once all fields are filled or marked `unknown`, the `domain_spec.md` is generated [ONBOARDING.md:95-95]().

### Technical Onboarding Logic
The following diagram illustrates the flow from the initial user request to the finalized domain specification.

**Onboarding State Machine**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input (Domain Description)"] --> B["Identify Missing Fields"]
        B --> C{"All Fields Filled?"}
        C -- "No" --> D["Focused Questioning (1-2 questions)"]
        D --> A
    end

    subgraph "Code Entity Space"
        C -- "Yes" --> E["Generate domain_spec.md"]
        E --> F["Define Harness Interface (Python Class)"]
        F --> G["Initialize evolution_summary.jsonl"]
    end

    style E stroke-width:2px
    style F stroke-width:2px
```
Sources: [ONBOARDING.md:15-25](), [ONBOARDING.md:87-95]()

## Required Specification Fields

The `domain_spec.md` acts as the technical contract for the optimization loop. Every field must be addressed to ensure the `proposer` agent has sufficient context to generate valid code.

| Field | Technical Requirement |
| :--- | :--- |
| **Problem Framing** | Define the unit of evaluation (e.g., one episode), fixed components, and the optimization budget (tokens/dollars) [ONBOARDING.md:43-50](). |
| **Harness Definition** | Define the Python API/Base Class that every candidate must satisfy and how to test compliance [ONBOARDING.md:51-57](). |
| **Evaluation** | Specify search vs. held-out sets, primary metrics, noise levels, and contamination mitigation [ONBOARDING.md:58-67](). |
| **Baselines** | Identify hand-written baselines and reusable helper functions to be provided to the proposer [ONBOARDING.md:68-73](). |
| **Experience** | Document offline traces or papers to be encoded into the proposer's context [ONBOARDING.md:74-78](). |
| **Logging** | Define the directory structure for candidates and high-signal debugging artifacts [ONBOARDING.md:79-86](). |

Sources: [ONBOARDING.md:41-86]()

## Implementation Data Flow

Once the `domain_spec.md` is finalized, the system transitions into the execution phase. The specification informs the `ProposerAgent` on how to construct new candidates that adhere to the defined harness interface.

**Data Flow from Spec to Execution**
```mermaid
graph LR
    subgraph "Specification Phase"
        DS["domain_spec.md"]
        SK["SKILL.md (under .claude/skills/)"]
    end

    subgraph "Execution Phase"
        PA["Proposer Agent (claude_wrapper.py)"]
        IL["Inner Loop (inner_loop.py)"]
        BM["Benchmark (benchmark.py)"]
    end

    DS --> PA
    SK --> PA
    PA -- "Generates Candidate" --> IL
    IL -- "Performance Metrics" --> BM
    BM -- "Frontier Update" --> PA
```
Sources: [ONBOARDING.md:97-121](), [claude_wrapper.py:1-20](), [inner_loop.py:1-30]()

### Defining the Harness Interface
A critical step in onboarding is defining the "Harness Shape." In the Text Classification domain, this is the `MemorySystem` abstract base class. For a new domain, you must define a similar interface:

1.  **Interface Compliance:** Create a base Python class that candidates must inherit from.
2.  **Input/Output Types:** Use strict typing for the `predict` or `execute` methods to ensure the `Inner Loop` can run candidates without modification.
3.  **State Management:** Define how the harness should handle state between steps (e.g., `get_state` and `set_state` methods).

Sources: [ONBOARDING.md:51-57](), [text_classification/memory.py:15-40]() (example interface)

---

# Page: Core Framework Architecture

# Core Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ONBOARDING.md](ONBOARDING.md)
- [README.md](README.md)

</details>



The Meta-Harness framework is designed to automate the search for task-specific model harnesses—the code surrounding a fixed base model that manages state, retrieval, and context construction. This page provides a high-level overview of the architectural patterns shared across the reference experiments, focusing on the iterative evolution loop and the proposer agent interface.

## System Overview

The framework operates as an outer-loop optimization system. It uses a "Proposer Agent" (typically Claude) to generate candidate harness implementations, which are then executed against a domain-specific benchmark to provide feedback for the next iteration.

### Component Relationship
The diagram below illustrates how the core components interact to form the evolution cycle.

**Evolution Loop Signal Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Proposer Agent (Claude)"]
        B["Proposer Prior / Skills"]
    end

    subgraph "Code Entity Space"
        C["claude_wrapper.py"]
        D["meta_harness.py (Evolution Loop)"]
        E["Candidate Harness (.py)"]
        F["Benchmark Engine"]
    end

    B -->|Injected Prompt| A
    A <-->|Subprocess / JSON| C
    C -->|New Candidate| D
    D -->|Write to Disk| E
    E -->|Imported by| F
    F -->|Metrics / Logs| D
    D -->|Feedback Loop| C
```
Sources: [reference_examples/text_classification/claude_wrapper.py:1-10](), [reference_examples/terminal_bench_2/meta_harness.py:1-20]()

---

## 2.1 The Evolution Loop
The **Evolution Loop** is the central orchestration logic found in `meta_harness.py` within each experiment directory. It manages the state of the search, including the "Pareto frontier" of the best-performing candidates discovered so far.

The loop follows a strict cycle:
1.  **Propose**: The `claude_wrapper` is invoked to generate a new `MemorySystem` or agent scaffold based on previous results.
2.  **Validate**: The new code is checked for basic syntax and interface compliance.
3.  **Benchmark**: The candidate is run against a validation dataset to produce metrics (e.g., accuracy, context usage).
4.  **Update**: If the candidate improves the frontier, it is saved; its performance and logs are added to the proposer's context for the next iteration.

For details, see [The Evolution Loop](#2.1).

Sources: [reference_examples/text_classification/meta_harness.py:246-320](), [reference_examples/terminal_bench_2/meta_harness.py:317-410]()

---

## 2.2 Claude Wrapper & Proposer Agent Interface
The framework interacts with the proposer agent through `claude_wrapper.py`. This module abstracts the complexities of communicating with the **Claude Code CLI**.

Key responsibilities include:
*   **Subprocess Management**: Invoking the CLI and capturing its JSON-stream output.
*   **Session Tracking**: Using the `SessionResult` and `ToolCall` classes to track token usage and model actions.
*   **Logging**: Saving every interaction to disk to ensure the evolution process can be resumed or audited.

**Proposer Interface Mapping**
```mermaid
graph LR
    subgraph "claude_wrapper.py"
        SR["SessionResult"]
        TC["ToolCall"]
        BC["build_command()"]
        RS["run_session()"]
    end

    subgraph "External Process"
        CLI["Claude Code CLI"]
    end

    BC -->|CLI Flags| CLI
    CLI -->|JSON Stream| RS
    RS --> SR
    SR -->|Contains| TC
```

For details, see [Claude Wrapper & Proposer Agent Interface](#2.2).

Sources: [reference_examples/text_classification/claude_wrapper.py:23-65](), [reference_examples/text_classification/claude_wrapper.py:116-160]()

---

## 2.3 Skills & Proposer Priors
To guide the proposer agent toward effective harness designs, Meta-Harness uses a **Skill/Proposer-Prior** system. This system leverages the Claude Code "skills" convention.

*   **Skills**: Markdown files located in `.claude/skills/` that provide the agent with specific tool-use instructions or domain knowledge.
*   **Proposer Priors**: High-level guidance (often derived from `domain_spec.md`) that informs the agent about the search space, constraints, and successful patterns observed in baseline implementations.

These components ensure that the agent does not start from scratch in every experiment but instead builds upon a foundation of domain-specific expertise.

For details, see [Skills & Proposer Priors](#2.3).

Sources: [ONBOARDING.md:11-15](), [reference_examples/text_classification/claude_wrapper.py:110-115]()

---

# Page: The Evolution Loop

# The Evolution Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference_examples/terminal_bench_2/meta_harness.py](reference_examples/terminal_bench_2/meta_harness.py)
- [reference_examples/text_classification/meta_harness.py](reference_examples/text_classification/meta_harness.py)

</details>



The Evolution Loop is the core iterative engine of Meta-Harness. It automates the lifecycle of agent improvement by coordinating a high-level proposer (Claude) with a low-level validation and benchmarking suite. This cycle allows the system to autonomously explore a design space, validate code integrity, and measure performance against a Pareto frontier.

## Loop Lifecycle Overview

The loop follows a four-stage process repeated for a configured number of iterations. Both reference experiments (Text Classification and Terminal-Bench 2) implement this logic in their respective `meta_harness.py` files.

1.  **Propose**: A Proposer Agent (using the `claude_wrapper`) examines the current state of the repository, past results, and the performance frontier to generate new code candidates.
2.  **Validate**: Candidates are subjected to "smoke tests" or import checks to ensure they are syntactically correct and conform to the required interfaces before expensive benchmarking begins.
3.  **Benchmark**: Validated candidates are evaluated on a validation dataset. In Terminal-Bench 2, this involves running tasks in Harbor sandboxes; in Text Classification, it involves running the `benchmark.py` suite.
4.  **Update Frontier**: Results are parsed, and the "Frontier" (the set of non-dominated solutions) is updated. This state is fed back into the next iteration's Proposer Agent.

### Signal Flow and System State

The loop relies on three primary state files to maintain continuity and allow for interruption recovery:

| File | Purpose |
| :--- | :--- |
| `pending_eval.json` | Created by the Proposer; contains metadata (name, hypothesis, axis) for candidates to be evaluated. |
| `frontier_val.json` | Stores the current Pareto frontier of systems based on validation performance and efficiency. |
| `evolution_summary.jsonl` | An append-only log of every candidate attempted, its hypothesis, and its resulting scores. |

### Diagram: The Iterative Cycle

This diagram bridges the high-level loop concepts to the specific implementation entities in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space (Proposer)"
        A["claude_wrapper.run()"] -- "Invokes" --> B["Proposer Agent (Claude Code)"]
        B -- "Reads" --> C[".claude/skills/meta-harness"]
        B -- "Analyzes" --> D["evolution_summary.jsonl"]
    end

    subgraph "Code Entity Space (Execution)"
        B -- "Writes" --> E["pending_eval.json"]
        B -- "Generates" --> F["agents/new_candidate.py"]
        E -- "Trigger" --> G["validate_candidates()"]
        G -- "Check" --> F
        G -- "If Valid" --> H["run_benchmark() / harbor_run()"]
        H -- "Produces" --> I["Job Logs / Results"]
        I -- "Parsed by" --> J["update_frontier()"]
        J -- "Updates" --> D
        J -- "Updates" --> K["frontier_val.json"]
    end

    K -. "Context for Next Iter" .-> B
```

**Sources:** `reference_examples/terminal_bench_2/meta_harness.py:78-85`(), `reference_examples/text_classification/meta_harness.py:31-34`(), `reference_examples/text_classification/meta_harness.py:151-176`().

---

## State Management and Files

The loop is designed to be resilient. It uses a "Fresh Start" vs. "Resume" mechanism to manage progress.

### Interruption Handling
Both experiments implement a global `_interrupted` flag and a signal handler (`_handle_signal`) for `SIGINT` (Ctrl+C). When a signal is received, the loop finishes the *current* benchmarking step and saves the state before exiting gracefully, rather than terminating abruptly and corrupting logs.
*   **Signal Handler**: `_handle_signal(signum, frame)` sets `_interrupted = True` [reference_examples/terminal_bench_2/meta_harness.py:116-119]().
*   **Loop Check**: The main loop checks `if _interrupted: break` after each major phase [reference_examples/terminal_bench_2/meta_harness.py:530-532]().

### The Fresh-Start Mechanism
When the `--fresh` flag is passed to `meta_harness.py`:
1.  **Logs Purge**: Existing `evolution_summary.jsonl`, `frontier_val.json`, and `pending_eval.json` are deleted [reference_examples/terminal_bench_2/meta_harness.py:469-474]().
2.  **Agent Cleanup**: Generated agents (excluding baselines) are removed from the `agents/` directory [reference_examples/text_classification/meta_harness.py:27-28]().
3.  **Baseline Re-run**: The loop typically starts by re-evaluating the baseline to establish the initial frontier [reference_examples/terminal_bench_2/meta_harness.py:480-500]().

**Sources:** `reference_examples/terminal_bench_2/meta_harness.py:113-120`(), `reference_examples/text_classification/meta_harness.py:136-148`().

---

## Detailed Phase Implementation

### 1. Propose (Claude Wrapper)
The proposer is invoked via `propose_claude()`. It provides the Proposer Agent with a `task_prompt` containing paths to the state files and the current iteration number. The agent uses the `meta-harness` skill to understand how to write valid `pending_eval.json` entries.

**Sources:** `reference_examples/text_classification/meta_harness.py:123-133`(), `reference_examples/text_classification/meta_harness.py:151-176`().

### 2. Validate (Smoke Testing)
Before full benchmarking, the system runs `validate_candidates()`.
*   **Text Classification**: Performs a simple `python -c "from agents.name import *"` to check for syntax or import errors [reference_examples/text_classification/meta_harness.py:179-202]().
*   **Terminal-Bench 2**: Runs a "Smoke Test Task" (`extract-elf`) which is a fast, reliable task used to ensure the agent can actually execute tools in a sandbox [reference_examples/terminal_bench_2/meta_harness.py:96-96]().

### 3. Benchmark (Evaluation)
This is the most time-consuming phase.
*   **Terminal-Bench 2**: Calls `harbor_run()`, which executes `scripts/run_eval.sh`. It manages concurrency and handles timeouts (default 4 hours) [reference_examples/terminal_bench_2/meta_harness.py:139-184]().
*   **Text Classification**: Calls `run_benchmark()`, which invokes `benchmark.py` to sweep the candidate across the validation datasets [reference_examples/text_classification/meta_harness.py:116-121]().

### 4. Update Frontier
The `update_evolution_summary()` function parses the results from the benchmark phase. It calculates the average validation score and compares it against the existing `frontier_val.json`. If a new candidate has a higher score or better efficiency (e.g., lower context usage), it is added to the Pareto frontier.

**Sources:** `reference_examples/text_classification/meta_harness.py:205-242`(), `reference_examples/terminal_bench_2/meta_harness.py:233-248`().

---

## Data Flow Diagram: Result Parsing

This diagram tracks how raw execution data becomes structured feedback for the next loop iteration.

```mermaid
graph LR
    subgraph "Execution Output"
        A["Trial Directories (trial__task_name)"]
        B["result.json (per trial)"]
    end

    subgraph "meta_harness.py Logic"
        C["parse_job_results()"]
        D["compute_pass_rates()"]
        E["update_frontier()"]
    end

    subgraph "State Files"
        F["evolution_summary.jsonl"]
        G["frontier_val.json"]
    end

    A --> C
    B --> C
    C -- "task_rewards dict" --> D
    D -- "avg_val / pass_rate" --> E
    E --> F
    E --> G
```

**Sources:** `reference_examples/terminal_bench_2/meta_harness.py:187-230`(), `reference_examples/terminal_bench_2/meta_harness.py:233-248`().

---

# Page: Claude Wrapper & Proposer Agent Interface

# Claude Wrapper & Proposer Agent Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference_examples/terminal_bench_2/claude_wrapper.py](reference_examples/terminal_bench_2/claude_wrapper.py)
- [reference_examples/text_classification/claude_wrapper.py](reference_examples/text_classification/claude_wrapper.py)

</details>



The `claude_wrapper.py` module serves as the primary interface between the Meta-Harness evolution loop and the **Claude Code CLI**. It provides a programmatic abstraction to invoke the agent, manage its environment, parse its structured JSON output, and log the entire session for later analysis. This wrapper ensures that the Proposer Agent (the LLM responsible for generating new code candidates) operates in a controlled, observable, and reproducible manner.

## Subprocess Execution & CLI Integration

The wrapper interacts with Claude Code by spawning a subprocess that executes the `claude` command [reference_examples/terminal_bench_2/claude_wrapper.py:128-140](). It uses the `--output-format stream-json` flag to receive structured events rather than raw terminal text [reference_examples/terminal_bench_2/claude_wrapper.py:133-134]().

### Command Construction
The `build_command` function assembles the CLI arguments to strictly control the agent's capabilities [reference_examples/terminal_bench_2/claude_wrapper.py:116-169](). Key flags include:
*   `--dangerously-skip-permissions`: Prevents interactive prompts for file/command permissions [reference_examples/terminal_bench_2/claude_wrapper.py:130]().
*   `--disable-slash-commands`: Disables local user skills to ensure the agent only uses provided tools [reference_examples/terminal_bench_2/claude_wrapper.py:154-155]().
*   `--plugin-dir`: Points to an empty directory to prevent interference from local Claude plugins [reference_examples/terminal_bench_2/claude_wrapper.py:160-161]().
*   `--append-system-prompt`: Injects domain-specific instructions or "Proposer Priors" into the agent's context [reference_examples/terminal_bench_2/claude_wrapper.py:163-164]().

### Tool Set Definitions
The wrapper defines standard tool bundles to limit the agent's surface area based on the task requirements [reference_examples/terminal_bench_2/claude_wrapper.py:22-26]():

| Tool Set | Tools Included | Purpose |
| :--- | :--- | :--- |
| `TOOLS_READ` | `Read`, `Glob`, `Grep` | Information gathering only. |
| `TOOLS_WRITE` | `Read`, `Glob`, `Grep`, `Edit`, `Write` | Local file modification. |
| `TOOLS_BASH` | `Read`, `Glob`, `Grep`, `Edit`, `Write`, `Bash` | Full system interaction. |
| `TOOLS_ALL` | `TOOLS_BASH` + `Agent`, `WebSearch`, `WebFetch` | Maximum capability. |

**Sources:**
*   [reference_examples/terminal_bench_2/claude_wrapper.py:22-26]()
*   [reference_examples/terminal_bench_2/claude_wrapper.py:116-169]()

---

## Data Flow: From CLI to SessionResult

The wrapper parses the `stdout` of the Claude process, which emits newline-delimited JSON objects. These events are processed by `parse_stream_events` to reconstruct the agent's session [reference_examples/terminal_bench_2/claude_wrapper.py:182-230]().

### Session State Management

The following diagram illustrates how raw subprocess events are transformed into the `SessionResult` object used by the evolution loop.

**Subprocess Event Processing**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Prompt"] --> B["Claude Code CLI"]
    end

    subgraph "Code Entity Space"
        B -- "stdout (JSON Stream)" --> C["parse_stream_events()"]
        C --> D["ToolCall Object"]
        C --> E["Token Usage Tracker"]
        C --> F["Text Buffer"]
        
        D --> G["SessionResult"]
        E --> G
        F --> G
        
        G -- "log_session()" --> H["disk: .json / .txt logs"]
    end
```

### Key Data Structures
*   **`ToolCall`**: Stores the tool name, unique ID, input arguments, and the resulting output or error state [reference_examples/terminal_bench_2/claude_wrapper.py:49-56]().
*   **`SessionResult`**: A comprehensive container for the session, including `token_usage` (input, output, and cache hits), `files_read`, `files_written`, `cost_usd`, and the final `exit_code` [reference_examples/terminal_bench_2/claude_wrapper.py:58-77]().

**Sources:**
*   [reference_examples/terminal_bench_2/claude_wrapper.py:49-77]()
*   [reference_examples/terminal_bench_2/claude_wrapper.py:182-230]()

---

## Token Tracking and Cost Calculation

The wrapper extracts usage metrics from the `assistant` type events in the JSON stream [reference_examples/terminal_bench_2/claude_wrapper.py:201-205](). It specifically tracks Anthropic-specific caching metrics to provide accurate cost reporting:
*   `cache_creation_input_tokens` [reference_examples/terminal_bench_2/claude_wrapper.py:207-213]()
*   `cache_read_input_tokens` [reference_examples/terminal_bench_2/claude_wrapper.py:208-213]()

Costs are calculated based on the model specified (e.g., Sonnet 3.5 or 3.7) to ensure the evolution loop can monitor the budget of the optimization process [reference_examples/terminal_bench_2/claude_wrapper.py:190]().

**Sources:**
*   [reference_examples/terminal_bench_2/claude_wrapper.py:201-213]()

---

## Logging and Persistence

Every interaction with the Proposer Agent is logged to disk. This is critical for debugging the evolution loop and auditing the agent's "thought process."

### Session Logging Directory Structure
Logs are stored in a directory defined by `CLAUDE_WRAPPER_LOG_DIR` (defaulting to `experience/`) [reference_examples/terminal_bench_2/claude_wrapper.py:19](). For each session, the wrapper creates a unique folder using a slugified version of the prompt [reference_examples/terminal_bench_2/claude_wrapper.py:29-32]().

### Log Files
The `log_session` function (invoked after session completion) writes several files:
1.  `session.json`: The full `SessionResult` serialized, including all `raw_events`.
2.  `transcript.txt`: A human-readable version of the interaction, including tool calls and text responses.
3.  `system_prompt.txt`: The exact system prompt used, including injected skills and priors.

**Interface Mapping: Proposer to Filesystem**
```mermaid
graph LR
    subgraph "Proposer Agent Interface"
        A["claude_wrapper.py"] -- "calls" --> B["subprocess.run"]
        B -- "captures" --> C["stdout/stderr"]
    end

    subgraph "Persistence Layer"
        C -- "log_session()" --> D["experience/<timestamp>-<slug>/"]
        D --> E["session.json"]
        D --> F["transcript.txt"]
    end

    subgraph "Code Entity Space"
        G["SessionResult.show()"] -- "CLI Output" --> H["Console"]
    end
```

**Sources:**
*   [reference_examples/terminal_bench_2/claude_wrapper.py:19-32]()
*   [reference_examples/terminal_bench_2/claude_wrapper.py:79-114]()

---

## Skill and Prior Loading

The wrapper supports the injection of "Skills" and "Proposer Priors." Skills are defined in `SKILL.md` files (typically located in `.claude/skills/`) and represent reusable code snippets or tool-use patterns that the agent has "learned" in previous iterations [reference_examples/terminal_bench_2/claude_wrapper.py:75]().

When the evolution loop identifies a successful code candidate, it may be converted into a skill. The `claude_wrapper` then includes these skills in the `system_prompt` of subsequent runs via the `build_command` API [reference_examples/terminal_bench_2/claude_wrapper.py:163-164](), allowing the agent to build upon its own previous successes.

**Sources:**
*   [reference_examples/terminal_bench_2/claude_wrapper.py:75]()
*   [reference_examples/terminal_bench_2/claude_wrapper.py:163-164]()

---

# Page: Skills & Proposer Priors

# Skills & Proposer Priors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference_examples/terminal_bench_2/.claude/skills/meta-harness-terminal-bench-2/SKILL.md](reference_examples/terminal_bench_2/.claude/skills/meta-harness-terminal-bench-2/SKILL.md)
- [reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md](reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md)

</details>



The Meta-Harness framework leverages a structured "Skill" system to guide the Proposer Agent through the evolution loop. By defining domain-specific constraints, workflows, and "priors" (architectural guidelines), the system ensures that the LLM generates high-quality, generalizable code variants rather than trivial parameter tweaks or overfitted solutions.

## The Skill Convention

A "Skill" in Meta-Harness is a directory-based convention located under `.claude/skills/`. This system allows the Proposer Agent to load specific instructions and constraints that are injected directly into its system prompt.

### SKILL.md Structure
Each skill must contain a `SKILL.md` file with a YAML frontmatter block and a Markdown body. The frontmatter defines the skill's metadata, while the body contains the technical instructions for the agent.

| Field | Description |
| :--- | :--- |
| `name` | The unique identifier for the skill (e.g., `meta-harness-terminal-bench-2`). |
| `description` | A brief summary of what the skill enables the agent to do. |

Sources: [reference_examples/terminal_bench_2/.claude/skills/meta-harness-terminal-bench-2/SKILL.md:1-4](), [reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md:1-4]()

### Loading and Injection
The `claude_wrapper.py` utility is responsible for discovering and loading these skills. When the `meta_harness.py` loop invokes the Proposer, it specifies which skill to use. The content of the `SKILL.md` is appended to the system prompt, effectively "teaching" the agent the domain-specific evolution rules.

## Proposer Priors

Proposer Priors are the set of constraints and design principles encoded within the `SKILL.md` that prevent the evolution process from collapsing into local optima. These are divided into two primary categories: **Anti-overfitting rules** and **Anti-parameter-tuning rules**.

### Anti-Overfitting Rules
To ensure that evolved agents or memory systems generalize to unseen data, the priors enforce strict isolation from specific task/dataset knowledge:
*   **No Task Names:** Agents are forbidden from mentioning specific dataset or task names (e.g., "DNA assembly") in code or comments [[reference_examples/terminal_bench_2/.claude/skills/meta-harness-terminal-bench-2/SKILL.md:19-22](), [reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md:38-40]()].
*   **General Guidance:** Improvements must be framed as general principles (e.g., "prioritize recent errors") rather than task-specific hints [[reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md:41-41]()].

### Anti-Parameter-Tuning Rules
The framework discourages "lazy" evolution where the agent simply changes constants (e.g., pool sizes, learning rates). 
*   **Mechanism-First Design:** The Proposer is instructed to change fundamental mechanisms, such as a new retrieval algorithm or a novel prompt architecture [[reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md:23-29]()].
*   **Self-Critique:** In the Text Classification domain, the agent must perform a mandatory self-critique to verify that the `predict()` or `learn_from_batch()` logic is structurally different from the base system [[reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md:77-77]()].

### Data Flow: From Skill to Candidate Implementation
The following diagram illustrates how the Skill definitions bridge the gap between high-level natural language instructions and the generation of concrete code entities.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (SKILL.md)"
        direction TB
        S1["'Design exactly 3 candidates'"]
        S2["'Anti-overfitting: No dataset names'"]
        S3["'Use MemorySystem interface'"]
    end

    subgraph "Code Entity Space"
        direction TB
        E1["pending_eval.json"]
        E2["agents/candidate_v1.py"]
        E3["MemorySystem(ABC)"]
    end

    S1 -->|"Guides creation of"| E1
    S2 -->|"Constrains content of"| E2
    S3 -->|"Enforces inheritance of"| E3

    style S1 stroke-dasharray: 5 5
    style S2 stroke-dasharray: 5 5
    style S3 stroke-dasharray: 5 5
```
Sources: [reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md:14-14](), [reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md:38-40](), [reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md:107-113]()

## Domain-Specific Evolution Workflows

Each reference experiment defines a specific workflow within its skill to handle the unique requirements of its search space.

### Text Classification Workflow
The Text Classification skill emphasizes **Prototyping** and **Batch Generation**.
1.  **Analyze:** Read `evolution_summary.jsonl` and `frontier_val.json` to formulate three falsifiable hypotheses [[reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md:52-58]()].
2.  **Prototype:** Write isolated test scripts in `/tmp/` to exercise retrieval/learning logic before full implementation [[reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md:60-69]()].
3.  **Implement:** Copy a base system and apply targeted modifications to create 3 new `agents/<name>.py` files [[reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md:73-76]()].
4.  **Register:** Write `pending_eval.json` to trigger the benchmark suite [[reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md:82-100]()].

### Terminal-Bench 2 Workflow
The TB2 skill focuses on **Deep Trajectory Analysis** and **Agent Scaffolding**.
1.  **Analyze:** Use subagents to deep-read failed and successful trajectories from `logs/` to identify failure modes [[reference_examples/terminal_bench_2/.claude/skills/meta-harness-terminal-bench-2/SKILL.md:70-88]()].
2.  **Implement:** Create a new `AgentHarness` subclassing `Terminus2` in `agents/<name>.py`. The agent can override methods like `_execute_commands` or `_call_llm_with_tools` [[reference_examples/terminal_bench_2/.claude/skills/meta-harness-terminal-bench-2/SKILL.md:38-48](), [reference_examples/terminal_bench_2/.claude/skills/meta-harness-terminal-bench-2/SKILL.md:90-99]()].
3.  **Smoke Test:** Validate the import via a subprocess call to ensure the candidate is runnable [[reference_examples/terminal_bench_2/.claude/skills/meta-harness-terminal-bench-2/SKILL.md:98-98]()].

**TB2 Proposer Logic Flow**
```mermaid
graph TD
    subgraph "Proposer Subagent (general-purpose)"
        A["Read frontier_val.json"] --> B["Analyze logs/ trajectories"]
        B --> C["Formulate HYPOTHESIS"]
    end

    subgraph "Implementation Phase"
        C --> D["Copy agents/baseline_kira.py"]
        D --> E["Override _execute_commands"]
        E --> F["uv run python -c 'import'"]
    end

    subgraph "Outer Loop Interface"
        F --> G["Write pending_eval.json"]
    end
```
Sources: [reference_examples/terminal_bench_2/.claude/skills/meta-harness-terminal-bench-2/SKILL.md:70-121]()

## Key Implementation Details

### The `pending_eval.json` Contract
The `pending_eval.json` file is the primary handoff mechanism between the Proposer (Natural Language Agent) and the Evaluator (Python Code). It must follow a strict schema defined in the skill:

| Field | Purpose |
| :--- | :--- |
| `iteration` | The current loop index. |
| `candidates` | A list of objects containing `name`, `import_path`/`file`, and the `hypothesis` being tested. |
| `axis` | (Text Class) Whether the change is `exploration` or `exploitation`. |
| `expected_efficiency` | (TB2) Predicted impact on token/turn usage. |

Sources: [reference_examples/terminal_bench_2/.claude/skills/meta-harness-terminal-bench-2/SKILL.md:103-118](), [reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md:86-100]()

### Interface Enforcement
The skills define the exact Python interfaces the candidates must implement. For Text Classification, this is the `MemorySystem` abstract base class [[reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md:107-113]()]. For TB2, it is the `AgentHarness` class subclassing `harbor.agents.terminus_2.terminus_2.Terminus2` [[reference_examples/terminal_bench_2/.claude/skills/meta-harness-terminal-bench-2/SKILL.md:53-53]()].

Sources:
* `reference_examples/terminal_bench_2/.claude/skills/meta-harness-terminal-bench-2/SKILL.md`
* `reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md`

---

# Page: Reference Experiment: Text Classification

# Reference Experiment: Text Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference_examples/text_classification/README.md](reference_examples/text_classification/README.md)
- [reference_examples/text_classification/config.yaml](reference_examples/text_classification/config.yaml)

</details>



The Text Classification reference experiment serves as a minimal implementation of the Meta-Harness framework. It focuses on optimizing **Memory Systems** for sequential text classification tasks. In this domain, an agent processes a stream of data and must decide how to store, retrieve, and update its internal state (memory) to improve classification accuracy over time while managing context window constraints.

The experiment is structured around an outer evolution loop that generates new Python-based memory architectures and an inner evaluation loop that benchmarks these architectures against established datasets like USPTO, Symptom2Disease, and LawBench [reference_examples/text_classification/config.yaml:34-37]().

### Architecture Overview

The system follows a hierarchical execution model where the outer loop (managed by `meta_harness.py`) invokes a benchmarking suite, which in turn executes individual evaluation runs.

#### Code Entity Relationship
The following diagram illustrates how the abstract concept of a "Memory System" is realized through specific code entities and how they interact with the evaluation engine.

**Memory System Integration**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Memory Strategy (e.g., 'Store only errors')"]
    end

    subgraph "Code Entity Space"
        B["agents/candidate_N.py"]
        C["MemorySystem (Abstract Base Class)"]
        D["inner_loop.py (Evaluation Engine)"]
        E["benchmark.py (Orchestrator)"]
    end

    A -- "Implemented as" --> B
    B -- "Inherits from" --> C
    D -- "Instantiates" --> B
    E -- "CLI Subprocess" --> D
    
    style C stroke-dasharray: 5 5
```
Sources: [reference_examples/text_classification/README.md:3-3]() | [reference_examples/text_classification/README.md:49-50]()

### Core Components

The experiment is divided into four primary functional areas:

#### 1. Memory System Interface & Baselines
Every candidate generated by the framework must implement the `MemorySystem` interface. This ensures that the evaluation engine can interact with any proposed strategy—ranging from simple few-shot buffers to complex RAG-based systems—using a standardized set of methods: `predict`, `learn_from_batch`, `get_state`, and `set_state`.
*   **Baselines:** The system includes standard baselines such as `NoMemory` and `FewShotAll` to provide a performance floor.
*   For details, see [Memory System Interface & Baselines](#3.1).

#### 2. Inner Loop: Training & Evaluation Engine
The `inner_loop.py` script is the execution core for a single memory system on a single dataset. It handles the sequential nature of the task, simulating either "online" learning (learning after every prediction) or "offline" learning (batch training) [reference_examples/text_classification/config.yaml:14-14](). It manages LLM interactions and logs performance metrics.
*   For details, see [Inner Loop: Training & Evaluation Engine](#3.2).

#### 3. Benchmark Orchestration & Results
The `benchmark.py` script manages the complexity of sweeping multiple memory systems across multiple datasets and models. It handles concurrency, computes the **Pareto frontier** (balancing accuracy against token usage/context length), and generates the final `summary.json` used by the outer loop to select the next generation of candidates.
*   For details, see [Benchmark Orchestration & Results](#3.3).

#### 4. LLM Abstraction Layer
All interactions with Large Language Models are routed through `llm.py`. This layer provides provider-agnostic access (via LiteLLM), handles disk-based caching to reduce costs during iterative development, and manages retry logic for robust benchmarking.
*   For details, see [LLM Abstraction Layer](#3.4).

### System Flow: From Proposal to Result

The diagram below traces the path of a generated code entity through the benchmarking pipeline.

**Execution Pipeline**
```mermaid
sequenceDiagram
    participant P as Proposer (Claude)
    participant B as benchmark.py
    participant I as inner_loop.py
    participant L as llm.py

    P->>B: Writes new agent to agents/
    B->>I: Spawns process with --memory candidate_N
    I->>L: Request prediction (predict())
    L-->>I: Return classification
    I->>L: Update memory (learn_from_batch())
    I-->>B: Return JSON result (Accuracy, Context)
    B->>B: Update Pareto Frontier
```
Sources: [reference_examples/text_classification/README.md:23-26]() | [reference_examples/text_classification/README.md:50-50]()

### Configuration
The experiment behavior is governed by `config.yaml`, which defines:
*   **Dataset Splits:** Training, validation, and test sizes for each task [reference_examples/text_classification/config.yaml:2-10]().
*   **Execution Settings:** Batch sizes, LLM temperature, and concurrency limits [reference_examples/text_classification/config.yaml:13-31]().
*   **System Registry:** The list of active baselines and datasets to be included in the benchmark sweep [reference_examples/text_classification/config.yaml:34-44]().

Sources: [reference_examples/text_classification/config.yaml:1-45]()

---

# Page: Memory System Interface & Baselines

# Memory System Interface & Baselines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference_examples/text_classification/agents/__init__.py](reference_examples/text_classification/agents/__init__.py)
- [reference_examples/text_classification/agents/fewshot_all.py](reference_examples/text_classification/agents/fewshot_all.py)
- [reference_examples/text_classification/agents/fewshot_memory.py](reference_examples/text_classification/agents/fewshot_memory.py)
- [reference_examples/text_classification/agents/no_memory.py](reference_examples/text_classification/agents/no_memory.py)
- [reference_examples/text_classification/memory_system.py](reference_examples/text_classification/memory_system.py)

</details>



This page documents the core architectural interface for memory systems in the text classification reference experiment. It defines how agents maintain state, process feedback, and generate predictions across sequential tasks.

## The MemorySystem Interface

The `MemorySystem` is an abstract base class (ABC) that defines the lifecycle of an agent capable of learning from experience. Any candidate memory system generated by the proposer must implement this interface to be compatible with the inner loop evaluation engine.

### Key Methods

| Method | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `predict(input)` | Generates a prediction for a given input before seeing the ground truth. | Returns a tuple of `(answer, metadata)`. [reference_examples/text_classification/memory_system.py:90-92]() |
| `learn_from_batch(batch_results)` | Updates the internal state based on a batch of completed predictions and their ground truths. | Receives a list of dicts containing `input`, `prediction`, `ground_truth`, and `was_correct`. [reference_examples/text_classification/memory_system.py:95-109]() |
| `get_state()` | Serializes the current memory state into a string. | Used for checkpointing and tracking state growth. [reference_examples/text_classification/memory_system.py:120-122]() |
| `set_state(state)` | Restores the memory state from a serialized string. | Essential for resuming evaluations or testing specific snapshots. [reference_examples/text_classification/memory_system.py:125-127]() |
| `get_context_length()` | Reports the character length of the context actually injected into the prompt. | Defaults to `len(get_state())` but should be overridden if the system samples from its memory. [reference_examples/text_classification/memory_system.py:111-118]() |

### Thread Safety and LLM Calls
The base class provides a `call_llm` helper that manages thread-local storage for prompt tracking. This allows the framework to capture the exact prompt text and hash even when multiple instances are running in parallel via `ThreadPoolExecutor`.

**Memory System Interface Hierarchy**
```mermaid
graph TD
    subgraph "Interface Space"
        ABC["MemorySystem (ABC)"]
    end

    subgraph "Core Methods"
        P["predict(input: str)"]
        L["learn_from_batch(batch: list)"]
        GS["get_state() -> str"]
        SS["set_state(state: str)"]
    end

    subgraph "Helper Utils"
        EJF["extract_json_field()"]
        CL["call_llm()"]
    end

    ABC --> P
    ABC --> L
    ABC --> GS
    ABC --> SS
    ABC --> CL
    CL -.-> EJF
```
Sources: [reference_examples/text_classification/memory_system.py:13-128]()

---

## JSON Extraction Helper

Since LLMs often wrap JSON responses in conversational filler or markdown code blocks, the `extract_json_field` utility provides robust parsing logic to ensure the `final_answer` can be retrieved reliably.

1.  **Direct Parse**: Attempts `json.loads` on the entire text. [reference_examples/text_classification/memory_system.py:16-21]()
2.  **Markdown Blocks**: Searches for ` ```json ` or ` ``` ` blocks using regex. [reference_examples/text_classification/memory_system.py:24-30]()
3.  **Balanced Braces**: Iterates through the string to find the first balanced `{ ... }` structure, handling nested objects and escaped quotes. [reference_examples/text_classification/memory_system.py:33-54]()
4.  **Regex Fallback**: Uses a simple regex to find the field key and value as a last resort. [reference_examples/text_classification/memory_system.py:57-58]()

Sources: [reference_examples/text_classification/memory_system.py:13-59]()

---

## Built-in Baselines

The repository provides three reference implementations that serve as performance floors and examples for candidate generation.

### 1. NoMemory
A control baseline that performs zero-shot prompting. It ignores all feedback provided in `learn_from_batch` and maintains an empty state.

*   **Prompting**: Direct instruction to answer the question in JSON. [reference_examples/text_classification/agents/no_memory.py:8-17]()
*   **State**: Always returns `"{}"`. [reference_examples/text_classification/agents/no_memory.py:25]()

### 2. FewShotMemory
A dynamic baseline that accumulates `(question, ground_truth)` pairs. At test time, it samples examples to include as demonstrations in the prompt.

*   **Mechanism**: Stores a list of dictionaries containing `input` and `target`. [reference_examples/text_classification/agents/fewshot_memory.py:45]()
*   **Prompting**: Uses a `PROMPT_TEMPLATE` that injects an `examples_section`. [reference_examples/text_classification/agents/fewshot_memory.py:19-30]()
*   **Constraints**: Respects a `MAX_CHARS` limit (default 30,000) to avoid context overflow. [reference_examples/text_classification/agents/fewshot_memory.py:32]()
*   **Diversity**: Uses the hash of the current input as a seed to sample and shuffle examples, ensuring different demonstrations for different queries. [reference_examples/text_classification/agents/fewshot_memory.py:86-87]()

### 3. FewShotAll
A variant of `FewShotMemory` configured with a very high `max_examples` limit (9,999). It effectively attempts to fit as many training examples as possible into the context window, limited only by the character cap. [reference_examples/text_classification/agents/fewshot_all.py:7-11]()

**Baseline Class Relationships**
```mermaid
classDiagram
    class MemorySystem {
        <<abstract>>
        +predict(input)
        +learn_from_batch(batch)
        +get_state()
        +set_state(state)
    }
    class NoMemory {
        +predict(input)
        +learn_from_batch(batch)
    }
    class FewShotMemory {
        -list examples
        +predict(input)
        +learn_from_batch(batch)
        +_format_examples_section()
    }
    class FewShotAll {
        +max_examples = 9999
    }

    MemorySystem <|-- NoMemory
    MemorySystem <|-- FewShotMemory
    FewShotMemory <|-- FewShotAll
```
Sources: [reference_examples/text_classification/agents/no_memory.py:20-41](), [reference_examples/text_classification/agents/fewshot_memory.py:35-121](), [reference_examples/text_classification/agents/fewshot_all.py:7-11](), [reference_examples/text_classification/agents/__init__.py:3-7]()

---

## Implementation Requirements for Candidates

When the proposer agent creates a new memory system (e.g., `RAGMemory`, `SummaryMemory`), it must adhere to the following data flow:

1.  **Constructor**: Must accept an `llm: LLMCallable` and pass it to `super().__init__(llm)`. [reference_examples/text_classification/memory_system.py:68-70]()
2.  **State Management**: `get_state` and `set_state` must be idempotent. If a system is saved and then loaded, its behavior in `predict` must remain identical. [reference_examples/text_classification/memory_system.py:120-127]()
3.  **Prediction Metadata**: The dictionary returned by `predict` should include the `full_response` from the LLM to allow for debugging and logging in the `JSONLLogger`. [reference_examples/text_classification/agents/fewshot_memory.py:96-99]()
4.  **Batch Processing**: `learn_from_batch` is the only place where internal state should be updated. It should be optimized to handle multiple results at once, identifying common failure modes or extracting general rules. [reference_examples/text_classification/memory_system.py:95-109]()

Sources: [reference_examples/text_classification/memory_system.py:61-128](), [reference_examples/text_classification/agents/fewshot_memory.py:83-108]()

---

# Page: Inner Loop: Training & Evaluation Engine

# Inner Loop: Training & Evaluation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference_examples/text_classification/__init__.py](reference_examples/text_classification/__init__.py)
- [reference_examples/text_classification/inner_loop.py](reference_examples/text_classification/inner_loop.py)

</details>



The Inner Loop is the core execution engine for the text classification reference experiment. It manages the interaction between a `MemorySystem` and a dataset, handling both online learning (where the system learns from its own predictions) and offline training (where the system learns from ground truth labels). It is implemented primarily in `inner_loop.py`.

### Overview and Data Flow

The engine orchestrates the lifecycle of a memory system as it processes a sequence of examples. It handles batching, parallel prediction using a `ThreadPoolExecutor`, and state persistence via a `JSONLLogger`.

#### Memory System Interaction Diagram
This diagram illustrates how the `inner_loop.py` logic interacts with the `MemorySystem` interface defined in `memory_system.py`.

```mermaid
graph TD
    subgraph "Inner Loop (inner_loop.py)"
        [RunLoop] --> [Predict_Phase]
        [Predict_Phase] --> [Learn_Phase]
        [Learn_Phase] --> [Log_Phase]
    end

    subgraph "Memory System (memory_system.py)"
        [Predict_Phase] -- "predict(input, **kwargs)" --> [MS_Predict["MemorySystem.predict"]]
        [Learn_Phase] -- "learn_from_batch(results)" --> [MS_Learn["MemorySystem.learn_from_batch"]]
        [Log_Phase] -- "get_state()" --> [MS_State["MemorySystem.get_state"]]
    end

    [MS_Predict] -- "return str" --> [Predict_Phase]
    [MS_State] -- "return str" --> [Log_Phase]
```
Sources: [reference_examples/text_classification/inner_loop.py:108-120](), [reference_examples/text_classification/memory_system.py:11-37]()

---

### Training Modes

The engine supports two primary modes of operation: **Online** and **Offline**.

#### 1. Online Training (`_run_online_loop`)
In online mode, the system follows a "predict-then-learn" cycle. For each batch of examples, the system first attempts to predict the label. Only after the prediction is made (and the ground truth is revealed) does it call `learn_from_batch`. This simulates a real-world deployment where a model improves continuously from its experiences.

*   **Flow**: `predict` $\rightarrow$ `check_answer` $\rightarrow$ `learn_from_batch`.
*   **Metrics**: Accuracy is measured on the predictions made *before* the system learns from that specific example.

#### 2. Offline Training (`_run_offline_loop`)
In offline mode, the training and evaluation phases are decoupled.
1.  **Training Phase**: The system is provided with ground truth labels immediately and calls `learn_from_batch` across multiple epochs.
2.  **Validation Phase**: If `val_examples` are provided, the engine evaluates the memory system after each epoch and tracks the `best_state` for early stopping [reference_examples/text_classification/inner_loop.py:178-199]().
3.  **Evaluation Phase**: A final pass is made over the data (or a separate test set) using `evaluate_memory` to get the final performance metric without further updates.

Sources: [reference_examples/text_classification/inner_loop.py:108-130](), [reference_examples/text_classification/inner_loop.py:228-245]()

---

### Key Components & Functions

#### Batch Parallelism with ThreadPoolExecutor
To optimize performance, especially when using LLM-backed memory systems, the engine uses `ThreadPoolExecutor` to parallelize predictions within a batch. This is handled in `evaluate_memory` [reference_examples/text_classification/inner_loop.py:311-334]().

#### Result Normalization
*   **`_get_eval_kwargs`**: Extracts auxiliary fields (like `raw_input`) from the dataset examples to pass to the memory system [reference_examples/text_classification/inner_loop.py:43-48]().
*   **`_unpack_eval_result`**: Normalizes the output from the `check_answer` function, which can return either a simple boolean or a dictionary containing detailed metrics like True Positives (TP) or False Positives (FP) [reference_examples/text_classification/inner_loop.py:51-60]().
*   **`make_result`**: Aggregates a list of prediction dictionaries into a summary containing accuracy, `avg_f1`, and `micro_f1` [reference_examples/text_classification/inner_loop.py:87-105]().

#### JSONLLogger
The `JSONLLogger` provides a thread-safe, append-only logging mechanism for tracking the training progress and system state.
*   **`log(type, **data)`**: Writes a JSON entry with a timestamp [reference_examples/text_classification/inner_loop.py:29-36]().
*   **`checkpoint(step, memory_state)`**: If the current step matches `checkpoint_steps`, it saves the serialized state of the `MemorySystem` [reference_examples/text_classification/inner_loop.py:38-40]().

Sources: [reference_examples/text_classification/inner_loop.py:15-40](), [reference_examples/text_classification/inner_loop.py:63-84]()

---

### Execution Flow: `evaluate_memory`

The `evaluate_memory` function is the standard entry point for measuring the performance of a memory system without modifying its state permanently (unless the system itself performs internal updates during `predict`).

```mermaid
sequenceDiagram
    participant C as Caller
    participant IL as inner_loop.evaluate_memory
    participant TP as ThreadPoolExecutor
    participant MS as MemorySystem

    C->>IL: evaluate_memory(memory, examples)
    IL->>TP: submit(memory.predict, input)
    Note over TP: Parallel Execution
    TP->>MS: predict(input)
    MS-->>TP: return prediction
    TP-->>IL: Future result
    IL->>IL: _unpack_eval_result(prediction)
    IL->>IL: make_result(all_preds)
    IL-->>C: return result_dict
```
Sources: [reference_examples/text_classification/inner_loop.py:311-345](), [reference_examples/text_classification/inner_loop.py:51-60]()

---

### CLI Arguments for `inner_loop.py`

When run as a standalone script, `inner_loop.py` allows testing a single memory system against a dataset. Key arguments include:

| Argument | Description |
| :--- | :--- |
| `--dataset` | Path to the JSONL dataset file. |
| `--memory-system` | The class name of the memory system to use (e.g., `FewShotMemory`). |
| `--offline` | Flag to enable offline training mode. |
| `--epochs` | Number of training passes (offline mode only). |
| `--batch-size` | Number of examples to process in parallel. |
| `--log-path` | File path for the `JSONLLogger` output. |
| `--early-stopping` | Enable restoring the best checkpoint based on validation performance. |

Sources: [reference_examples/text_classification/inner_loop.py:354-386]()

---

# Page: Benchmark Orchestration & Results

# Benchmark Orchestration & Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference_examples/text_classification/benchmark.py](reference_examples/text_classification/benchmark.py)
- [reference_examples/text_classification/config.yaml](reference_examples/text_classification/config.yaml)

</details>



The `benchmark.py` script serves as the primary orchestration engine for the text classification reference experiment. It automates the execution of a multi-dimensional sweep across datasets, memory systems, and models. It manages high-concurrency execution using `asyncio`, handles retries, parses results from a hierarchical directory structure, and computes the Pareto frontier of performance (accuracy vs. context length).

### Execution Orchestration

The benchmark engine reads its configuration from `config.yaml` and constructs a grid of jobs. Each job represents a single execution of `inner_loop.py` for a specific combination of parameters.

#### Job Generation & Concurrency
The orchestrator builds a list of command-line runs based on the `datasets`, `models`, and `memory_systems` defined in the configuration [reference_examples/text_classification/benchmark.py:27-38](). It supports:
- **Dataset Overrides**: Custom split sizes for specific datasets (e.g., USPTO, LawBench) [reference_examples/text_classification/config.yaml:6-10]().
- **Multi-seed Sweeps**: Running the same configuration across multiple random seeds [reference_examples/text_classification/benchmark.py:35-36]().
- **Async Semaphore**: Limiting concurrent subprocesses to avoid overwhelming local resources or API rate limits, controlled by the `concurrency` setting [reference_examples/text_classification/benchmark.py:118-122]().

#### Retry Logic and Logging
Individual runs are wrapped in a retry mechanism to handle transient failures.
- **`_run_with_retries`**: Executes the command via `asyncio.create_subprocess_exec`, redirecting both `stdout` and `stderr` to a dedicated log file [reference_examples/text_classification/benchmark.py:81-100]().
- **Timeouts**: Kills processes that exceed the defined timeout (default 7200 seconds) [reference_examples/text_classification/benchmark.py:101-106]().
- **Failure Reporting**: If a job fails after all retries, the orchestrator prints the last few lines of the log file to the console for immediate debugging [reference_examples/text_classification/benchmark.py:70-79]().

**Sources:**
- [reference_examples/text_classification/benchmark.py:27-138]()
- [reference_examples/text_classification/config.yaml:1-45]()

---

### Data Flow & Directory Structure

The benchmark uses a strict hierarchical directory structure to store logs and results, ensuring that results from different configurations do not overwrite each other.

#### Hierarchical Pathing
The function `run_dir` generates the storage path based on the following logic:
`logs/{dataset}/{memory}/{model}/` (for the default seed)
`logs/{dataset}/{memory}/{model}_seed{N}/` (for non-default seeds)
[reference_examples/text_classification/benchmark.py:144-154]()

#### Result Aggregation
After execution, the script recursively scans the `logs/` directory to collect `val.json` or `test.json` files.
- **`parse_run_path`**: Extracts the metadata (dataset, memory, model, seed) back from the directory string [reference_examples/text_classification/benchmark.py:157-174]().
- **`load_results`**: Aggregates all JSON data into a dictionary keyed by `(model, dataset, memory)` for downstream analysis [reference_examples/text_classification/benchmark.py:176-193]().

**Sources:**
- [reference_examples/text_classification/benchmark.py:144-193]()

---

### Performance Analysis & Pareto Frontier

A core feature of the benchmark is evaluating the trade-off between model accuracy and the efficiency of the memory system (measured in context length/characters).

#### Frontier Computation
The script identifies the "Frontier" memory systems—those that provide the best accuracy for a given "budget" of context usage.
- **Metrics**: It tracks `accuracy` and `avg_context_chars` [reference_examples/text_classification/benchmark.py:189-190]().
- **Frontier Logic**: A memory system is on the frontier if no other system has both higher accuracy and lower context usage.
- **Output Files**:
    - `summary.json`: A flat list of all results.
    - `frontier_val.json`: The subset of memory systems that form the Pareto frontier on the validation set. This file is critical for the `meta_harness.py` evolution loop to select parents for the next generation.

#### Reporting
The orchestrator prints a formatted table to the console summarizing the results across all datasets, often comparing them against internal reference baselines (like "No Context" or "Few-shot") [reference_examples/text_classification/benchmark.py:198-222]().

**Sources:**
- [reference_examples/text_classification/benchmark.py:176-222]()

---

### Code Entity Map

The following diagrams illustrate the relationship between the orchestration logic and the execution components.

**Benchmark Control Flow**
```mermaid
graph TD
    subgraph "Orchestration (benchmark.py)"
        START["main()"] --> LOAD_CFG["load_config()"]
        LOAD_CFG --> GEN_JOBS["Generate Jobs (Product of Models x DS x Memory)"]
        GEN_JOBS --> RUN_ALL["run_all_jobs()"]
        RUN_ALL --> SEM["asyncio.Semaphore (Concurrency)"]
        SEM --> RETRY["_run_with_retries()"]
    end

    subgraph "Execution (inner_loop.py)"
        RETRY --> SUBPROC["subprocess: python inner_loop.py"]
        SUBPROC --> VAL_JSON["Write val.json / test.json"]
    end

    subgraph "Analysis"
        VAL_JSON --> LOAD_RES["load_results()"]
        LOAD_RES --> FRONTIER["Compute Pareto Frontier"]
        FRONTIER --> SAVE["Write frontier_val.json & summary.json"]
    end
```
**Sources:**
- [reference_examples/text_classification/benchmark.py:15-136]()
- [reference_examples/text_classification/benchmark.py:176-193]()

**Data Hierarchy Mapping**
```mermaid
graph LR
    subgraph "Filesystem Structure"
        LOGS["/logs"]
        DS["/{dataset}"]
        MEM["/{memory_system}"]
        MOD["/{model_name}"]
        RES["val.json"]
    end

    subgraph "Code Entity (benchmark.py)"
        RUN_DIR["run_dir()"]
        PARSE_PATH["parse_run_path()"]
    end

    LOGS --> DS
    DS --> MEM
    MEM --> MOD
    MOD --> RES

    RUN_DIR -- "Generates" --> MOD
    RES -- "Input to" --> PARSE_PATH
    PARSE_PATH -- "Extracts" --> METADATA["dict(dataset, memory, model, seed)"]
```
**Sources:**
- [reference_examples/text_classification/benchmark.py:144-174]()

---

# Page: LLM Abstraction Layer

# LLM Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference_examples/text_classification/llm.py](reference_examples/text_classification/llm.py)

</details>



The LLM Abstraction Layer, primarily implemented in `reference_examples/text_classification/llm.py`, provides a unified interface for interacting with various Large Language Models (LLMs) across different providers. It wraps the `litellm` library to provide features essential for reproducible research and high-throughput evaluation, such as disk-based response caching, robust retry logic, and detailed cost/token tracking.

Sources: [reference_examples/text_classification/llm.py:1-4]()

## Core Architecture

The abstraction is centered around the `ProviderLLM` class and the `LLM` protocol. This design allows the framework to swap between real provider APIs (OpenAI, Anthropic, etc.), local models (via Ollama or vLLM), and stub implementations for testing.

### ProviderLLM Class
`ProviderLLM` is the primary implementation used in production. It handles the complexities of network communication, provider-specific formatting, and resource management.

| Feature | Implementation Detail |
| :--- | :--- |
| **Concurrency** | Uses a `ThreadPoolExecutor` to manage `max_concurrent` requests. [reference_examples/text_classification/llm.py:153-153]() |
| **Normalization** | Prepends provider prefixes (e.g., `openai/`) to model names if an `api_base` is provided but no prefix exists. [reference_examples/text_classification/llm.py:160-163]() |
| **Usage Tracking** | Thread-safe accumulation of input tokens, output tokens, and USD cost. [reference_examples/text_classification/llm.py:148-151]() |
| **Caching** | SHA-256 hash-based disk caching to prevent redundant API calls. [reference_examples/text_classification/llm.py:165-179]() |

### LLM Invocation Data Flow

The following diagram illustrates the path a prompt takes from a caller (like a `MemorySystem`) through the abstraction layer to the external API.

**LLM Request Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["User Prompt (str)"]
        SYS_PROMPT["System Prompt (str)"]
    end

    subgraph "Code Entity Space: llm.py"
        CALLER["Caller (e.g., MemorySystem)"]
        PROV_LLM["ProviderLLM.call()"]
        CACHE_CHECK{"_load_cache()"}
        LITELLM["litellm_completion()"]
        RETRY["@retry (Tenacity)"]
        PARSE["parse_harmony_response()"]
    end

    CALLER -->|"(prompt, system_prompt)"| PROV_LLM
    PROV_LLM --> CACHE_CHECK
    CACHE_CHECK -- "Miss" --> RETRY
    CACHE_CHECK -- "Hit" --> PARSE
    RETRY --> LITELLM
    LITELLM -->| "Raw Response" | PARSE
    PARSE -->| "Cleaned String" | CALLER
```
Sources: [reference_examples/text_classification/llm.py:134-222](), [reference_examples/text_classification/llm.py:236-258]()

## Key Features

### Disk-Based Caching
To ensure experiments are cost-effective and reproducible, `ProviderLLM` implements a file-system cache.
- **Cache Location**: Defaults to `~/.cache/text-classification/litellm` but can be overridden via the `TEXT_CLASSIFICATION_LLM_CACHE_DIR` environment variable. [reference_examples/text_classification/llm.py:28-35]()
- **Key Generation**: The cache key is a SHA-256 hash of a JSON payload containing the model, `api_base`, prompts, and all generation `kwargs`. [reference_examples/text_classification/llm.py:165-179]()
- **Atomic Writes**: Uses temporary files and `replace()` to ensure cache integrity during concurrent writes. [reference_examples/text_classification/llm.py:189-196]()

### Retry Logic and Error Handling
The `_call_completion` method is decorated with `tenacity` retry logic to handle transient provider failures and rate limits.
- **Retry Strategy**: Exponential backoff (`multiplier=2, min=2, max=32`) combined with random jitter. [reference_examples/text_classification/llm.py:198-203]()
- **Retryable Errors**: Determined by `_is_retryable()`, which checks for HTTP 429 status codes or specific substrings like "rate limit", "timeout", or "too many requests". [reference_examples/text_classification/llm.py:90-109]()

### GPT-OSS Harmony Parsing
The framework supports the "GPT-OSS Harmony" format via `parse_harmony_response`. This utility uses `openai_harmony` to extract content from specific channels (e.g., the "final" channel) in models that output multi-channel structured responses. If parsing fails or no specific channel is found, it falls back to the raw content.
Sources: [reference_examples/text_classification/llm.py:66-87]()

## Token Counting and Cost Tracking

`ProviderLLM` tracks resource consumption using `litellm` utilities.
- **Token Counting**: If the API response does not include usage statistics, the layer falls back to `litellm.token_counter` to estimate counts. [reference_examples/text_classification/llm.py:224-231]()
- **Cost Calculation**: Uses `litellm.completion_cost` to convert token counts into USD values based on the specific model used. [reference_examples/text_classification/llm.py:253-255]()

**Usage Management**
```mermaid
graph LR
    subgraph "ProviderLLM State"
        TOTAL_IN["total_input_tokens"]
        TOTAL_OUT["total_output_tokens"]
        TOTAL_USD["total_cost"]
        LOCK["_usage_lock (threading.Lock)"]
    end

    LITE_RESP["litellm Response"] -->| "Extract Usage" | UPDATER["_call_completion"]
    UPDATER --> LOCK
    LOCK --> TOTAL_IN
    LOCK --> TOTAL_OUT
    LOCK --> TOTAL_USD
```
Sources: [reference_examples/text_classification/llm.py:148-151](), [reference_examples/text_classification/llm.py:246-258]()

## Factory Functions

The module provides helper functions to instantiate different LLM configurations:

1.  **`make_local_llm(model, api_base, ...)`**: Creates a `ProviderLLM` configured for local endpoints (like vLLM or Ollama). It defaults the API key to "local" if not provided. [reference_examples/text_classification/llm.py:291-305]()
2.  **`make_stub_llm()`**: Returns a `StubLLM` which simply echoes the prompt back. This is useful for testing the pipeline without incurring costs or requiring network access. [reference_examples/text_classification/llm.py:308-319]()

Sources: [reference_examples/text_classification/llm.py:291-319]()

---

# Page: Reference Experiment: Terminal-Bench 2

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

# Page: Setup & Environment Configuration

# Setup & Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference_examples/terminal_bench_2/.gitignore](reference_examples/terminal_bench_2/.gitignore)
- [reference_examples/terminal_bench_2/SETUP.md](reference_examples/terminal_bench_2/SETUP.md)
- [reference_examples/terminal_bench_2/pyproject.toml](reference_examples/terminal_bench_2/pyproject.toml)

</details>



This page provides the technical procedures for setting up the **Terminal-Bench 2 (TB2)** reference experiment. The TB2 experiment utilizes the Harbor framework to evaluate agents across 89 terminal-based tasks within remote sandboxed environments provided by Runloop.

## 1. Prerequisites & Dependencies

The TB2 experiment requires Python 3.12 and the `uv` package manager for dependency resolution and environment isolation.

### Installation
To initialize the environment, navigate to the experiment directory and synchronize dependencies. This process installs the pinned versions of `harbor`, `litellm`, and the specific `terminal-bench` commit required for reproducibility [reference_examples/terminal_bench_2/pyproject.toml:1-18]().

```bash
cd reference_examples/terminal_bench_2
uv sync
```

### Key Dependencies
| Package | Version | Role |
| :--- | :--- | :--- |
| `harbor` | `0.3.0` | Execution engine for agent-environment interaction. |
| `terminal-bench` | `0.2.18` | Task definitions and evaluation logic (Git source). |
| `litellm` | `1.82.6` | Unified interface for LLM API calls. |
| `tenacity` | `9.1.4` | Retry logic for robust API communication. |

**Sources:** [reference_examples/terminal_bench_2/pyproject.toml:5-11](), [reference_examples/terminal_bench_2/SETUP.md:14-21]()

---

## 2. Environment Configuration

The experiment relies on environment variables for API authentication and runtime configuration. While a `.env.example` exists at the repository root, the TB2 shell scripts specifically source a `.env` file located within the `reference_examples/terminal_bench_2/` directory [reference_examples/terminal_bench_2/SETUP.md:25-28]().

### Required API Keys
1.  **`ANTHROPIC_API_KEY`**: Required for the default `anthropic/claude-3-5-sonnet-20241022` models used by the agents.
2.  **`RUNLOOP_API_KEY`**: Required to provision remote sandboxes for task execution [reference_examples/terminal_bench_2/SETUP.md:11-12]().

### Runtime Variables
*   **`HARBOR_MODEL`**: (Optional) Overrides the default model used by the Harbor execution engine [reference_examples/terminal_bench_2/SETUP.md:32]().
*   **Concurrency Limits**: The default concurrency is set to `50`. Users must ensure their Runloop/Daytona account has sufficient sandbox quota and their Anthropic API tier supports the resulting request throughput [reference_examples/terminal_bench_2/SETUP.md:12-34]().

**Sources:** [reference_examples/terminal_bench_2/SETUP.md:11-34]()

---

## 3. System Connectivity & Data Flow

The TB2 experiment bridges the local Python environment with remote execution sandboxes. The following diagram illustrates how the `uv` environment interacts with external services and the local filesystem.

### Environment & Service Architecture
```mermaid
graph TD
    subgraph "Local Environment (reference_examples/terminal_bench_2/)"
        UV["uv Environment (Python 3.12)"]
        ENV[".env File"]
        SCRIPTS["scripts/run_eval.sh"]
        PY_PROJECT["pyproject.toml"]
    end

    subgraph "Execution Layer (Harbor Framework)"
        HARBOR["harbor CLI (v0.3.0)"]
        TB_DATA["terminal-bench@2.0"]
    end

    subgraph "External Cloud Services"
        RUNLOOP["Runloop API (Remote Sandboxes)"]
        ANTHROPIC["Anthropic API (Claude Models)"]
    end

    UV -->|Sources| ENV
    UV -->|Installs| PY_PROJECT
    SCRIPTS -->|Invokes| HARBOR
    HARBOR -->|Requests Sandbox| RUNLOOP
    HARBOR -->|Queries Model| ANTHROPIC
    HARBOR -->|Loads Tasks| TB_DATA
```
**Sources:** [reference_examples/terminal_bench_2/SETUP.md:3-13](), [reference_examples/terminal_bench_2/pyproject.toml:5-17]()

---

## 4. Verification: The Smoke Test

Before running the full evolution loop, it is critical to verify that the API keys, sandbox connectivity, and agent scaffolding are functioning correctly. The `extract-elf` task is used as a lightweight "smoke check" [reference_examples/terminal_bench_2/SETUP.md:43-47]().

### Running the Smoke Test
```bash
uv run bash scripts/run_eval.sh agents.baseline_kira:AgentHarness full 1 1 -i extract-elf
```

### Verification Flow
The smoke test exercises the following code entities:
1.  **`scripts/run_eval.sh`**: The entry point that configures the Harbor command [reference_examples/terminal_bench_2/SETUP.md:46]().
2.  **`agents.baseline_kira:AgentHarness`**: The baseline agent class that will attempt the task [reference_examples/terminal_bench_2/SETUP.md:46]().
3.  **Harbor Engine**: Specifically the `-e runloop` environment flag, which triggers remote sandbox creation [reference_examples/terminal_bench_2/SETUP.md:6-7]().

### Data Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        ST["Smoke Test Task"]
        BASE["Baseline Agent"]
        REMOTE["Remote Sandbox"]
    end

    subgraph "Code Entity Space"
        ST_CODE["-i extract-elf"]
        BASE_CODE["agents.baseline_kira:AgentHarness"]
        REMOTE_CODE["-e runloop"]
        SCRIPT["scripts/run_eval.sh"]
    end

    ST -.-> ST_CODE
    BASE -.-> BASE_CODE
    REMOTE -.-> REMOTE_CODE
    SCRIPT --> ST_CODE
    SCRIPT --> BASE_CODE
    SCRIPT --> REMOTE_CODE
```
**Sources:** [reference_examples/terminal_bench_2/SETUP.md:43-47](), [reference_examples/terminal_bench_2/SETUP.md:6-7]()

---

## 5. Quotas and Concurrency Limits

The Meta-Harness evolution loop for TB2 is designed for high-throughput evaluation, but it is sensitive to infrastructure limits:

1.  **Sandbox Quota**: Each task execution requires a distinct Runloop sandbox. Running at the default concurrency of `50` requires at least 50 available slots in your Runloop account [reference_examples/terminal_bench_2/SETUP.md:12-34]().
2.  **API Rate Limits**: High concurrency often triggers `429 Rate Limit` errors or timeouts from the Anthropic API. If many tasks fail simultaneously, it is likely an infrastructure bottleneck rather than an agent reasoning failure [reference_examples/terminal_bench_2/SETUP.md:34]().
3.  **Timeouts**: The `scripts/run_eval.sh` wrapper uses the `timeout` (or `gtimeout` on macOS) utility to prevent orphaned processes. If these utilities are missing, Harbor will still run but will lack an external wall-clock safety net [reference_examples/terminal_bench_2/SETUP.md:63-64]().

### Recommended Bring-Up Order
To avoid wasting API credits on unstable configurations, follow this progression:
1.  **Smoke-test**: Single task (`extract-elf`) [reference_examples/terminal_bench_2/SETUP.md:53]().
2.  **Subset Test**: Use the `hard` subset (30 tasks) instead of the full 89 [reference_examples/terminal_bench_2/SETUP.md:54-60]().
3.  **Single Iteration**: Run `meta_harness.py --iterations 1` to verify the frontier update logic [reference_examples/terminal_bench_2/SETUP.md:55]().

**Sources:** [reference_examples/terminal_bench_2/SETUP.md:34-64]()

---

# Page: Meta-Harness Evolution Loop (TB2)

# Meta-Harness Evolution Loop (TB2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference_examples/terminal_bench_2/meta_harness.py](reference_examples/terminal_bench_2/meta_harness.py)
- [reference_examples/terminal_bench_2/scripts/run_eval.sh](reference_examples/terminal_bench_2/scripts/run_eval.sh)

</details>



The Meta-Harness evolution loop for Terminal-Bench 2 (TB2) is an autonomous optimization pipeline designed to evolve agent scaffolds. It iteratively improves the performance of the **KIRA** (Kinetic Iterative Refinement Agent) track by proposing code modifications, verifying them via smoke tests, and benchmarking them against the full TB2 dataset.

## Evolution Lifecycle Overview

The evolution process is managed by `terminal_bench_2/meta_harness.py`. It operates by maintaining a "frontier" of the best-performing agent implementations. The loop follows a strictly defined state machine to ensure that only verified, high-performing code is promoted to the frontier.

### The Propose-to-Update Pipeline

1.  **Phase 0 (Baselines):** The loop ensures that baseline agents (e.g., `kira-baseline`) have been evaluated to establish a performance floor [reference_examples/terminal_bench_2/meta_harness.py:86-91]().
2.  **Propose:** The `claude_wrapper` is invoked to suggest modifications to the current frontier agent's source code.
3.  **Smoke Test:** The proposed code is run against a single, fast task (`extract-elf`) to ensure it doesn't crash or regress on basic functionality [reference_examples/terminal_bench_2/meta_harness.py:96-96]().
4.  **Validate:** The agent is evaluated on the full TB2 dataset (89 tasks) using the Harbor framework [reference_examples/terminal_bench_2/meta_harness.py:93-94]().
5.  **Harbor Run:** The `scripts/run_eval.sh` script orchestrates the execution in a remote sandbox (Runloop) [reference_examples/terminal_bench_2/scripts/run_eval.sh:64-72]().
6.  **Parse & Update:** Results are parsed from the job directory. If the new agent's pass rate exceeds the current frontier, it is saved as the new champion [reference_examples/terminal_bench_2/meta_harness.py:233-248]().

### Data Flow and Code Entity Mapping

The following diagram illustrates how the logical evolution steps map to specific Python functions and shell scripts within the repository.

**Evolution Step to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Initialize Baselines"]
        B["Propose Improvement"]
        C["Verify Basic Logic"]
        D["Full Benchmark"]
        E["Update Leaderboard"]
    end

    subgraph "Code Entity Space"
        A1["meta_harness.py: main()"]
        B1["claude_wrapper.py: ClaudeWrapper.propose()"]
        C1["meta_harness.py: run_cmd(smoke_test)"]
        D1["scripts/run_eval.sh"]
        D2["meta_harness.py: harbor_run()"]
        E1["meta_harness.py: update_frontier()"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    D --- D2
    E --- E1

    A1 --> B1
    B1 --> C1
    C1 --> D2
    D2 --> D1
    D1 --> E1
```
**Sources:** [reference_examples/terminal_bench_2/meta_harness.py:139-185](), [reference_examples/terminal_bench_2/scripts/run_eval.sh:1-85]()

---

## State Management & Persistence

The evolution loop is designed to be resilient to interruptions. It persists its state in several JSON/JSONL files located in the `logs/` directory.

| File | Purpose |
| :--- | :--- |
| `frontier_val.json` | Stores the current best agent's import path, pass rate, and metadata [reference_examples/terminal_bench_2/meta_harness.py:82-82](). |
| `pending_eval.json` | Tracks agents that have been proposed but not yet fully evaluated [reference_examples/terminal_bench_2/meta_harness.py:81-81](). |
| `evolution_summary.jsonl` | An append-only log of every iteration, including scores, timestamps, and proposal IDs [reference_examples/terminal_bench_2/meta_harness.py:83-83](). |

### Signal Handling

The harness implements a graceful shutdown mechanism using `signal.SIGINT`. When an interruption is detected, the `_interrupted` global flag is set to `True`. The loop finishes the current validation step before exiting, preventing state corruption [reference_examples/terminal_bench_2/meta_harness.py:113-121]().

---

## Harbor Integration and Evaluation

The `harbor_run` function serves as the bridge between the evolution loop and the Harbor execution engine. It invokes `scripts/run_eval.sh`, which configures the environment and executes the `harbor run` command.

### Harbor Execution Flow

```mermaid
sequenceDiagram
    participant MH as meta_harness.py
    participant RE as run_eval.sh
    participant HB as Harbor CLI
    participant RL as Runloop Sandbox

    MH->>RE: harbor_run(import_path, job_name)
    Note over RE: Sets HARBOR_MODEL & API Keys
    RE->>HB: uv run harbor run --e runloop
    HB->>RL: Provision Sandbox & Execute Agent
    RL-->>HB: Return result.json per trial
    HB-->>RE: Exit Code
    RE-->>MH: Return to subprocess.run()
    MH->>MH: parse_job_results(job_dir)
```
**Sources:** [reference_examples/terminal_bench_2/meta_harness.py:139-168](), [reference_examples/terminal_bench_2/scripts/run_eval.sh:64-72]()

### Result Parsing Logic

The function `parse_job_results` inspects the Harbor job directory. It iterates through trial directories (formatted as `task_name__trial_id`) and extracts the `reward` from `result.json` [reference_examples/terminal_bench_2/meta_harness.py:187-221]().
*   **Success Metric:** Pass rate is calculated as `total_passes / total_trials` [reference_examples/terminal_bench_2/meta_harness.py:233-248]().
*   **Failure Handling:** If a `result.json` is missing or corrupt, the reward for that trial is recorded as `0.0` [reference_examples/terminal_bench_2/meta_harness.py:207-214]().

---

## CLI Configuration

The evolution loop is configured via command-line arguments.

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--iterations` | `1` | Number of evolution cycles to run. |
| `--trials` | `2` | Number of trials per task during validation [reference_examples/terminal_bench_2/meta_harness.py:100-100](). |
| `--concurrency` | `50` | Number of parallel Harbor workers [reference_examples/terminal_bench_2/meta_harness.py:101-101](). |
| `--fresh` | `False` | Wipe existing logs and restart evolution from Phase 0. |
| `--model` | `claude-3-5-sonnet` | The model used by the Proposer Agent to generate code. |

**Sources:** [reference_examples/terminal_bench_2/meta_harness.py:6-8](), [reference_examples/terminal_bench_2/meta_harness.py:98-101]()

---

# Page: Evaluation Script & Harbor Integration

# Evaluation Script & Harbor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference_examples/terminal_bench_2/scripts/run_eval.sh](reference_examples/terminal_bench_2/scripts/run_eval.sh)

</details>



The Terminal-Bench 2 (TB2) experiment relies on the Harbor execution engine to manage sandboxed environments and agent evaluations. The `scripts/run_eval.sh` script serves as the primary bridge between the Meta-Harness evolution loop and the Harbor CLI, providing a standardized interface for benchmarking generated agent scaffolds.

## Overview of run_eval.sh

The `run_eval.sh` script is a wrapper around the `harbor run` command. It handles environment configuration, task set selection (subsetting), concurrency management, and provides a wall-clock safety timeout for long-running evaluations [reference_examples/terminal_bench_2/scripts/run_eval.sh:1-85]().

### Argument Parsing and Defaults
The script accepts several positional arguments to control the evaluation scope:
| Argument | Description | Default |
| :--- | :--- | :--- |
| `agent_import_path` | The Python import path to the agent class (e.g., `terminal_bench_2.baseline_kira.TerminusKira`) | **Required** |
| `task_set` | Selection of tasks to run: `hard` (30 tasks) or `full` (all tasks) | `full` |
| `runs` | Number of attempts per task (`--n-attempts`) | `2` |
| `n_concurrent` | Maximum number of parallel sandboxes | `50` |
| `extra_harbor_flags` | Any additional flags to pass directly to `harbor` | N/A |

**Sources:** [reference_examples/terminal_bench_2/scripts/run_eval.sh:6-11]()

## Task Set Selection Logic

To optimize development cycles, the script supports a "hard" subset of Terminal-Bench 2. This subset consists of 30 challenging tasks specifically selected for debugging and iterative improvement [reference_examples/terminal_bench_2/scripts/run_eval.sh:26-37]().

- **Hard Set:** If `TASK_SET` is set to `hard`, the script iterates through the `HARD_TASKS` array and appends `-i <task_name>` flags to the Harbor command [reference_examples/terminal_bench_2/scripts/run_eval.sh:41-42]().
- **Full Set:** If set to `full`, no inclusion flags are added, prompting Harbor to execute the entire `terminal-bench@2.0` dataset [reference_examples/terminal_bench_2/scripts/run_eval.sh:43-44]().

**Sources:** [reference_examples/terminal_bench_2/scripts/run_eval.sh:26-47]()

## Harbor Integration & Execution Engine

The script constructs a complex command for the Harbor CLI. Key integration points include:

### Environment and Model Configuration
The script sources the local `.env` file to ensure API keys (e.g., `RUNLOOP_API_KEY`) are available [reference_examples/terminal_bench_2/scripts/run_eval.sh:17-22](). It uses the `HARBOR_MODEL` environment variable to determine which LLM the agent should use, defaulting to `anthropic/claude-opus-4-6` [reference_examples/terminal_bench_2/scripts/run_eval.sh:24]().

### Harbor CLI Mapping
The shell arguments are mapped to Harbor flags as follows:
- **Execution Environment:** Forced to `-e runloop` to use Runloop's hosted sandboxes [reference_examples/terminal_bench_2/scripts/run_eval.sh:69]().
- **Agent Path:** Passed via `--agent-import-path` [reference_examples/terminal_bench_2/scripts/run_eval.sh:66]().
- **Dataset:** Fixed to `-d "terminal-bench@2.0"` [reference_examples/terminal_bench_2/scripts/run_eval.sh:67]().
- **Parallelism:** Controlled by `-n` [reference_examples/terminal_bench_2/scripts/run_eval.sh:70]().
- **Attempts:** Controlled by `--n-attempts` [reference_examples/terminal_bench_2/scripts/run_eval.sh:71]().

### Data Flow Diagram: Meta-Harness to Harbor
This diagram illustrates how the shell script bridges the Python-based Meta-Harness logic with the external Harbor execution engine.

```mermaid
graph TD
    subgraph "Meta-Harness Space"
        A["meta_harness.py"] -- "subprocess.run()" --> B["run_eval.sh"]
    end

    subgraph "Shell Environment"
        B -- "Load" --> C[".env File"]
        B -- "Selects" --> D["HARD_TASKS Array"]
    end

    subgraph "Harbor Engine"
        B -- "uv run harbor run" --> E["Harbor CLI"]
        E -- "--agent-import-path" --> F["Agent Class"]
        E -- "-e runloop" --> G["Runloop Sandbox"]
    end

    F -- "Uses" --> H["HARBOR_MODEL"]
    G -- "Executes" --> I["Terminal-Bench Tasks"]
```
**Sources:** [reference_examples/terminal_bench_2/scripts/run_eval.sh:1-85]()

## Timeout Handling

To prevent hanging processes from consuming excessive resources or quota, `run_eval.sh` implements a wall-clock timeout wrapper. It checks for the existence of `timeout` (GNU) or `gtimeout` (macOS/Homebrew) [reference_examples/terminal_bench_2/scripts/run_eval.sh:57-62]().

If a timeout command is found, the Harbor execution is wrapped with:
- A **2-hour** total duration.
- A `TERM` signal sent initially.
- A `KILL` signal sent after a 60-second grace period if the process fails to exit [reference_examples/terminal_bench_2/scripts/run_eval.sh:59-61]().

**Sources:** [reference_examples/terminal_bench_2/scripts/run_eval.sh:56-84]()

## Execution Logic and Code Mapping

The script serves as the glue between the "Natural Language Space" of task descriptions and the "Code Entity Space" where agents perform actions.

```mermaid
graph LR
    subgraph "Code Entity Space"
        S["run_eval.sh"] -- "invokes" --> H["harbor CLI"]
        H -- "imports" --> AG["AgentHarness / TerminusKira"]
        AG -- "interacts with" --> RL["Runloop Infrastructure"]
    end

    subgraph "Task Definitions"
        T1["bn-fit-modify"]
        T2["dna-assembly"]
        T3["..."]
    end

    S -- "filters via" --> TASK_FLAGS["TASK_FLAGS Array"]
    TASK_FLAGS -- "specifies" --> T1
    TASK_FLAGS -- "specifies" --> T2
```

| Script Variable | Code/CLI Equivalent | Purpose |
| :--- | :--- | :--- |
| `AGENT_IMPORT_PATH` | `--agent-import-path` | Points Harbor to the generated scaffold code. |
| `MODEL` | `-m` / `HARBOR_MODEL` | Defines the LLM used by the agent during the run. |
| `TIMEOUT_CMD` | `timeout` / `gtimeout` | Prevents zombie runs in the Runloop environment. |
| `TASK_FLAGS` | `-i` | Limits evaluation to the 30-task subset for faster iteration. |

**Sources:** [reference_examples/terminal_bench_2/scripts/run_eval.sh:6-11](), [reference_examples/terminal_bench_2/scripts/run_eval.sh:24-37](), [reference_examples/terminal_bench_2/scripts/run_eval.sh:57-72]()

---

# Page: Agent Implementations

# Agent Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference_examples/terminal_bench_2/agents/__init__.py](reference_examples/terminal_bench_2/agents/__init__.py)
- [reference_examples/terminal_bench_2/agents/baseline_kira.py](reference_examples/terminal_bench_2/agents/baseline_kira.py)
- [reference_examples/terminal_bench_2/agents/baseline_terminus2.py](reference_examples/terminal_bench_2/agents/baseline_terminus2.py)
- [reference_examples/terminal_bench_2/anthropic_caching.py](reference_examples/terminal_bench_2/anthropic_caching.py)
- [reference_examples/terminal_bench_2/prompt-templates/terminus-kira.txt](reference_examples/terminal_bench_2/prompt-templates/terminus-kira.txt)

</details>



This page details the agent architectures used in the Terminal-Bench 2 (TB2) reference experiment. It covers the transition from traditional XML/JSON parsing to native tool-calling, the implementation of the `TerminusKira` agent, and the optimization techniques used for long-running terminal sessions.

## Overview of Agent Baselines

The TB2 experiment utilizes two primary agent implementations to interact with the Harbor environment:

1.  **`baseline_terminus2.py`**: A vanilla implementation of the `Terminus2` agent from the Harbor framework. It uses a structured text approach (ICL) where the model outputs JSON or XML blocks that the scaffold parses into commands [reference_examples/terminal_bench_2/agents/baseline_terminus2.py:1-6]().
2.  **`baseline_kira.py` (`TerminusKira`)**: A specialized variant designed for the Meta-Harness evolution loop. It replaces text-based parsing with native LLM tool-calling and introduces optimizations for terminal polling and prompt caching [reference_examples/terminal_bench_2/agents/baseline_kira.py:1-6]().

## TerminusKira Implementation

`TerminusKira` inherits from the base `Terminus2` class but overrides the core interaction logic to use the `tools` parameter in LLM API calls [reference_examples/terminal_bench_2/agents/baseline_kira.py:18-19]().

### Native Tool Definitions
The agent defines three primary tools to interact with the environment:

| Tool Name | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `execute_commands` | Sends keystrokes to the terminal. | `analysis`, `plan`, `commands` (array of `keystrokes` and `duration`) |
| `task_complete` | Signals the end of the task. | N/A |
| `image_read` | Analyzes image files visually. | `file_path`, `image_read_instruction` |

Sources: [reference_examples/terminal_bench_2/agents/baseline_kira.py:141-213]()

### Marker-Based Polling
To handle long-running commands efficiently, `TerminusKira` utilizes a marker-based completion detection system. When executing commands, it appends a unique marker (`__CMDEND__` followed by a timestamp) to the command sequence [reference_examples/terminal_bench_2/agents/baseline_kira.py:58-58]().

The agent then polls the terminal output in a loop, looking for this marker to appear. This allows the agent to resume execution as soon as a command finishes, rather than waiting for a fixed, conservative timeout [reference_examples/terminal_bench_2/agents/baseline_kira.py:534-566]().

### Data Flow and Tool Execution
The following diagram illustrates how `TerminusKira` processes a task and interacts with the terminal environment.

**TerminusKira Tool Execution Flow**
```mermaid
graph TD
    subgraph "AgentHarness (baseline_kira.py)"
        [TerminusKira.run] --> [build_messages]
        [build_messages] --> [add_anthropic_caching]
        [add_anthropic_caching] --> [litellm.completion]
        [litellm.completion] --> [parse_tool_calls]
    end

    subgraph "Tool Dispatching"
        [parse_tool_calls] -- "execute_commands" --> [run_commands_with_marker]
        [parse_tool_calls] -- "image_read" --> [process_image]
        [parse_tool_calls] -- "task_complete" --> [Finalize]
    end

    subgraph "Environment Interaction"
        [run_commands_with_marker] --> [TmuxSession.send_keys]
        [TmuxSession.send_keys] --> [wait_for_marker]
        [wait_for_marker] --> [ObservationResult]
    end
```
Sources: [reference_examples/terminal_bench_2/agents/baseline_kira.py:504-580](), [reference_examples/terminal_bench_2/agents/baseline_kira.py:615-650]()

## Performance Optimizations

### Anthropic Prompt Caching
To reduce latency and costs during long trajectories, the agent uses `anthropic_caching.py`. This utility injects `cache_control: {"type": "ephemeral"}` into the most recent three messages of the conversation history [reference_examples/terminal_bench_2/anthropic_caching.py:7-27](). This is particularly effective for TB2, where the system prompt and terminal history are large and frequently reused.

Sources: [reference_examples/terminal_bench_2/anthropic_caching.py:28-62]()

### Context Management and Summarization
As the terminal history grows, the agent may hit context window limits. `TerminusKira` implements a fallback mechanism:
1.  **Initial Attempt**: Sends the full history.
2.  **Context Overflow**: If a `ContextLengthExceededError` is caught, the agent attempts to summarize the existing history to free up space [reference_examples/terminal_bench_2/agents/baseline_kira.py:480-495]().
3.  **Truncation**: If summarization fails or is insufficient, the agent truncates the oldest messages.

Sources: [reference_examples/terminal_bench_2/agents/baseline_kira.py:465-502]()

## Prompting Strategy

The agent's behavior is guided by the `terminus-kira.txt` template. This template enforces several strict constraints:
*   **No Human Intervention**: The agent must assume it is operating in a fully automated environment [reference_examples/terminal_bench_2/prompt-templates/terminus-kira.txt:3-3]().
*   **Minimal State Changes**: Before calling `task_complete`, the agent is instructed to verify that only the necessary files were modified and no "garbage" files remain [reference_examples/terminal_bench_2/prompt-templates/terminus-kira.txt:5-5]().
*   **Dynamic Context**: The template dynamically injects the `{instruction}` and the `{terminal_state}` (the current view of the tmux buffer) [reference_examples/terminal_bench_2/prompt-templates/terminus-kira.txt:8-12]().

## Code Entity Mapping

The following diagram maps the logical agent components to their specific code implementations.

**Entity Mapping: Natural Language to Code**
```mermaid
classDiagram
    class AgentHarness {
        baseline_kira.py
        baseline_terminus2.py
    }
    class ToolDefinitions {
        execute_commands
        task_complete
        image_read
    }
    class ObservationHandling {
        TmuxSession
        wait_for_marker()
        _MARKER_PREFIX
    }
    class LLMInterface {
        litellm.completion()
        add_anthropic_caching()
        summarize_history()
    }

    AgentHarness --> ToolDefinitions : "Uses TOOLS list"
    AgentHarness --> ObservationHandling : "Reads terminal via"
    AgentHarness --> LLMInterface : "Calls LLM via"
```
Sources: [reference_examples/terminal_bench_2/agents/baseline_kira.py:58-141](), [reference_examples/terminal_bench_2/agents/baseline_kira.py:504-515](), [reference_examples/terminal_bench_2/anthropic_caching.py:7-19]()

---

# Page: Glossary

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