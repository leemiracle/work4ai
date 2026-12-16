<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/envharness · page 10 Experiments · fetched 2026-11-24 -->

# Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/alfworld/README.md](experiments/alfworld/README.md)
- [experiments/alfworld/corpus.yaml](experiments/alfworld/corpus.yaml)
- [experiments/officeqa/README.md](experiments/officeqa/README.md)
- [experiments/officeqa/corpus.yaml](experiments/officeqa/corpus.yaml)

</details>



The **Experiments** layer of EnvHarness provides the infrastructure and configuration required to reproduce published results across five distinct benchmarks. These experiments demonstrate the framework's ability to discover environment mutations that elicit specific skills, which are then distilled into a **Reasoning Bank** to improve agent performance.

The experiment workflow generally follows a four-stage pipeline:
1.  **Corpus Generation**: The `Orchestrator` uses a `HarnessAgent` to find successful mutations on training tasks, producing a `traces.jsonl` file containing both baseline and mutated trajectories [experiments/alfworld/corpus.yaml:15-25]().
2.  **Skill Induction**: The `induce_pair.py` script distills these trajectories into "Original" and "Ours" skill banks [experiments/alfworld/README.md:92-92]().
3.  **Bank Distillation**: The `subset.py` script creates size-matched subsets of the induced skills to ensure fair comparison [experiments/alfworld/README.md:93-93]().
4.  **Evaluation**: The `reasoning_bank_eval.py` driver evaluates the policy agent on held-out tasks using the distilled banks for RAG-style prompt augmentation [experiments/alfworld/README.md:89-90]().

### Experiment Execution Flow

The following diagram illustrates how the experiment scripts interact with the core `envharness` library components to move from raw benchmark tasks to a final evaluation report.

**Figure 1: Experiment Pipeline Architecture**
```mermaid
graph TD
    subgraph "Stage 1: Corpus Generation"
        A["reproduce.py"] --> B["run_harness.py"]
        B --> C["Orchestrator"]
        C --> D["HarnessAgent"]
        C --> E["PolicyAgent"]
        C --> F["ActionableEnv (Bridge)"]
        F --> G[("traces.jsonl")]
    end

    subgraph "Stage 2 & 3: Distillation"
        G --> H["induce_pair.py"]
        H --> I[("Full Skill Banks")]
        I --> J["subset.py"]
        J --> K[("Size-Matched Banks")]
    end

    subgraph "Stage 4: Evaluation"
        K --> L["reasoning_bank_eval.py"]
        L --> M["PolicyAgent + Bank Retrieval"]
        M --> N[("Final Results (summary.json)")]
    end
```
**Sources:** [experiments/alfworld/README.md:35-51](), [experiments/officeqa/README.md:52-78](), [experiments/alfworld/corpus.yaml:15-25]().

---

### Supported Benchmarks

EnvHarness includes specialized experiment directories for different domains. Each directory contains a `reproduce.py` script that automates the entire pipeline and a `reproduce_smoke.sh` script for rapid verification using a reduced task count [experiments/alfworld/README.md:35-44]().

| Benchmark | Domain | Key Bridge Entity | Mutation Focus |
| :--- | :--- | :--- | :--- |
| **ALFWorld** | Household Sim | `AlfworldEnv` | T-axis (failures) and S0 (Setup) [experiments/alfworld/corpus.yaml:60-81]() |
| **OfficeQA** | Document QA | `OfficeQAEnv` | O-axis (filtering) and R-axis (reward) [experiments/officeqa/corpus.yaml:28-33]() |
| **SWE-bench** | Software Eng | `SwebenchEnv` | Docker-isolated code editing and testing |
| **WebArena** | Web Navigation | `WebArenaEnv` | Browser-based multi-site workflows |
| **SpreadsheetBench** | Data Processing | `SpreadsheetBenchEnv` | Python-based spreadsheet manipulation |

#### ALFWorld Experiments
The ALFWorld experiment focuses on text-based household tasks. It utilizes both the `Rules` harness for transition perturbations and the `Setup` harness to inject `in_env_actions` (e.g., opening containers before the agent starts) to exercise recovery skills [experiments/alfworld/corpus.yaml:15-20]().

For details, see [ALFWorld Experiments](#10.1).

#### Document and Web Experiments
These experiments cover a range of high-complexity tasks:
*   **OfficeQA**: A read-only environment where mutations focus on observation filtering to prevent "shortcut" reasoning [experiments/officeqa/corpus.yaml:28-33]().
*   **SWE-bench**: Uses Docker containers to provide a full filesystem and bash interface for resolving GitHub issues.
*   **WebArena**: Leverages `browsergym` to interact with live web environments.

For details, see [SWE-bench, WebArena, SpreadsheetBench, and OfficeQA Experiments](#10.2).

---

### Configuration and Reproduction

Experiments are driven by YAML configuration files that define the `HarnessAgent` instructions, the `PolicyAgent` parameters, and the `Orchestrator` budget.

**Figure 2: Data Flow from Config to Code**
```mermaid
graph LR
    subgraph "Configuration Space"
        YAML["corpus.yaml"]
        INST["extra_instructions"]
    end

    subgraph "Code Entity Space"
        YAML -- "defines" --> AE["AlfworldEnv"]
        YAML -- "configures" --> HA["LLMHarnessAgent"]
        INST -- "constrains" --> RC["Rules.rules_code"]
        RC -- "injected into" --> EH["EnvHarness"]
    end
    
    AE -- "wrapped by" --> EH
    HA -- "generates" --> RC
```
**Sources:** [experiments/alfworld/corpus.yaml:27-47](), [experiments/officeqa/corpus.yaml:35-47]().

#### Common Knobs (Environment Variables)
The `reproduce.py` scripts support several environment variables to control the scale and cost of the experiments [experiments/alfworld/README.md:63-80]():
*   `MODEL`: The LLM used for all roles (default: `openai/gpt-4.1-mini`).
*   `N_TASKS_TOTAL`: Total number of tasks to process in the corpus stage.
*   `N_SHARDS`: Number of parallel processes for corpus generation.
*   `SKIP_CORPUS`, `SKIP_INDUCE`, `SKIP_EVAL`: Flags to resume the pipeline from a specific stage.

**Sources:** [experiments/alfworld/README.md:1-95](), [experiments/alfworld/corpus.yaml:1-141](), [experiments/officeqa/README.md:1-114](), [experiments/officeqa/corpus.yaml:1-122]().

---

