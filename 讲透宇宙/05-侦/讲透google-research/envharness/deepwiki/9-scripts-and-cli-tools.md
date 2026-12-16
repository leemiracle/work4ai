<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/envharness · page 9 Scripts and CLI Tools · fetched 2026-11-24 -->

# Scripts and CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [envharness/orchestration/runner.py](envharness/orchestration/runner.py)
- [envharness/reasoning_bank/induce.py](envharness/reasoning_bank/induce.py)

</details>



EnvHarness provides a set of top-level scripts to manage the lifecycle of environment mutation, skill induction, and system validation. These tools bridge the gap between high-level configuration and the underlying core architecture.

### Tooling Overview

The following diagram maps the CLI tools to the specific stages of the EnvHarness pipeline:

**Pipeline Flow and CLI Entrypoints**
```mermaid
graph TD
    subgraph "Stage 1: Mutation & Discovery"
        C1["YAML Config"] --> RH["run_harness.py"]
        RH --> TR["runs/ (Traces & Checkpoints)"]
    end

    subgraph "Stage 2: Skill Induction"
        TR --> IP["induce_pair.py"]
        IP --> BK["Reasoning Bank (JSONL)"]
    end

    subgraph "Stage 3: Evaluation & Subsetting"
        BK --> SS["subset.py"]
        SS --> SB["Size-matched Subsets"]
    end

    subgraph "Maintenance"
        CE["check_env.py"] --> SY["System/Conda Status"]
    end

    style RH stroke-width:2px
    style IP stroke-width:2px
    style SS stroke-width:2px
    style CE stroke-width:2px
```
Sources: [README.md:70-137](), [scripts/run_harness.py:1-50](), [envharness/reasoning_bank/induce.py:29-45]()

---

### Core Scripts

#### 1. run_harness.py (Main Runner)
The primary entry point for Stage 1 (Corpus Generation). It orchestrates the loop where a `HarnessAgent` (Designer) attempts to mutate an environment to target a `PolicyAgent`'s weaknesses.

*   **Role**: Executes the `Orchestrator` loop [envharness/orchestration/orchestrator.py:46-60]().
*   **Key Inputs**: A YAML configuration file defining the environment stack, agent models, and mutation objectives.
*   **Key Outputs**: A `runs/` directory containing `orchestrator.jsonl` (mutation history) and `checkpoints/` (serialized `Candidate` stacks).

For details on configuration and execution, see **[run_harness.py and YAML Configuration](#9.1)**.

Sources: [scripts/run_harness.py:1-50](), [envharness/orchestration/runner.py:171-180]()

#### 2. induce_pair.py (Bank Induction)
Automates Stage 2 of the pipeline by distilling successful and failed trajectories into a `Bank` of `MemoryItem` objects.

*   **Role**: Calls `induce_memory_items` [envharness/reasoning_bank/induce.py:202-215]() to generate structured insights from raw traces.
*   **Functionality**: It supports "paired-diff" induction, which contrasts successful vs. failed attempts on the same task to identify critical failure modes.
*   **Prompts**: Uses `SUCCESSFUL_SI`, `FAILED_SI`, and `PARALLEL_SI` system instructions [envharness/reasoning_bank/induce.py:40-42]().

For details on the induction pipeline, see **[induce_pair.py, subset.py, and check_env.py](#9.2)**.

Sources: [envharness/reasoning_bank/induce.py:29-45](), [envharness/reasoning_bank/induce.py:102-112]()

#### 3. subset.py (Size-matched Subsets)
A utility for Stage 3 evaluation that ensures fair comparison between different Reasoning Banks.

*   **Role**: Filters and samples `MemoryItem` entries to create subsets that match specific size constraints or diversity metrics.
*   **Mechanism**: Leverages Max-Marginal Relevance (MMR) or simple random sampling to reduce bank size while maintaining coverage.

For details on subsetting logic, see **[induce_pair.py, subset.py, and check_env.py](#9.2)**.

#### 4. check_env.py (Preflight)
A diagnostic tool used during installation and setup.

*   **Role**: Verifies that the current environment has the necessary dependencies for specific bridges (e.g., Docker for `SwebenchEnv`, Playwright for `WebArenaEnv`).
*   **Usage**: Recommended as the first step after `pip install` to ensure the "Conda-per-benchmark" strategy is correctly applied.

Sources: [README.md:152-160]()

---

### System Architecture Mapping

This diagram bridges the CLI commands to the internal class structures they instantiate.

**CLI to Code Entity Mapping**
```mermaid
graph LR
    subgraph "CLI Command"
        CMD["python scripts/run_harness.py"]
    end

    subgraph "Code Entities"
        SPEC["EpisodeSpec"]
        RUN["EpisodeRunner"]
        ENV["ActionableEnv Stack"]
        POL["PolicyAgent"]
    end

    CMD -- "Parses YAML" --> SPEC
    SPEC -- "Instantiates" --> RUN
    RUN -- "Builds" --> ENV
    RUN -- "Initializes" --> POL
    
    ENV -- "Wraps" --> BASE["Base Environment (e.g. AlfworldEnv)"]
    ENV -- "Injects" --> MUT["Rules Harness (_Rules)"]
```
Sources: [envharness/orchestration/runner.py:116-123](), [envharness/orchestration/runner.py:129-144](), [envharness/orchestration/runner.py:171-185]()

### Configuration Schema Overview

All major scripts share a common YAML configuration format. The configuration is divided into functional sections that map directly to the `envharness` subpackages:

| Section | Code Entity | Purpose |
| :--- | :--- | :--- |
| `env` | `EnvSpec` | Defines the base `ActionableEnv` class and reset parameters. |
| `policy` | `PolicySpec` | Configures the `PolicyAgent` (model, action format, history). |
| `agent` | `HarnessAgent` | Configures the Designer (e.g., `LLMHarnessAgent` or `ExploringHarnessAgent`). |
| `objective` | `MutationObjective` | Sets the target Success Rate (SR) and failure discovery goals. |
| `runner` | `SubprocessRunner` | Controls execution isolation and concurrency. |

Sources: [envharness/orchestration/runner.py:84-114](), [README.md:103-109]()

---

