<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rrsi · extra page Frontier-Engineering OOD Surface · fetched 2026-11-24 -->

# Frontier-Engineering OOD Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/eng/README.md](domains/eng/README.md)
- [domains/eng/scripts/build_frontier_manifest.py](domains/eng/scripts/build_frontier_manifest.py)

</details>



This page details the Out-of-Distribution (OOD) evaluation surface for the Engineering Domain, specifically focusing on the Frontier-Engineering benchmark. This OOD surface is used to assess the generalization capabilities of an evolved agent beyond the tasks it was trained on. The process involves building a manifest of Frontier-Engineering tasks, running agents against these tasks, and verifying their performance.

Sources:
* [domains/eng/README.md:6-6]()

## Building the Frontier-Engineering Task Manifest

The `build_frontier_manifest.py` script is responsible for creating a JSON manifest that describes each task within the Frontier-Engineering benchmark. This manifest is crucial for `run_tasks_frontier.py` and `verify_frontier.py` to correctly execute and evaluate tasks.

The script takes the root directory of the Frontier-Engineering repository and an output path for the manifest as arguments [domains/eng/scripts/build_frontier_manifest.py:121-124](). It then discovers all tasks by looking for `frontier_eval/` directories that contain an `eval_command.txt` file [domains/eng/scripts/build_frontier_manifest.py:113-115]().

For each discovered task, the script extracts critical information:
*   `task_id`: A unique identifier for the task, derived from its relative path [domains/eng/scripts/build_frontier_manifest.py:142]().
*   `domain`: The top-level domain of the task within Frontier-Engineering [domains/eng/scripts/build_frontier_manifest.py:143]().
*   `frontier`: A nested object containing details specific to the Frontier-Engineering setup:
    *   `task_rel`: The relative path of the task [domains/eng/scripts/build_frontier_manifest.py:145]().
    *   `candidate_destination`: The file where the agent's generated code should be placed [domains/eng/scripts/build_frontier_manifest.py:146]().
    *   `eval_command`: The command used to evaluate the task [domains/eng/scripts/build_frontier_manifest.py:147]().
    *   `eval_cwd`: The working directory for the evaluation command [domains/eng/scripts/build_frontier_manifest.py:148]().
    *   `env_name`: The name of the Python virtual environment required for the task's verifier [domains/eng/scripts/build_frontier_manifest.py:149]().
    *   `env_name_source`: Indicates how `env_name` was resolved (e.g., from `env_name.txt`, `v1.yaml`, or default) [domains/eng/scripts/build_frontier_manifest.py:150]().
    *   `copy_files`: A list of files that need to be copied into the agent's workspace for the task [domains/eng/scripts/build_frontier_manifest.py:151]().

The manifest is then written as a JSON file to the specified output path [domains/eng/scripts/build_frontier_manifest.py:156-157]().

### EnvResolver Class

The `EnvResolver` class [domains/eng/scripts/build_frontier_manifest.py:56-56]() is a key component of `build_frontier_manifest.py`. Its purpose is to determine the correct Python virtual environment (`env_name`) for each Frontier-Engineering task's verifier. This resolution process follows a specific hierarchy to ensure consistency with how the official Frontier-Engineering benchmark resolves environments:

1.  **Task-specific `env_name.txt`**: If a `frontier_eval/env_name.txt` file exists within the task's directory, its content takes precedence [domains/eng/scripts/build_frontier_manifest.py:97-99]().
2.  **Exact `v1.yaml` label**: The `frontier_eval/conf/batch/v1.yaml` file is parsed to find an exact match for the task's label (e.g., "Domain/Task") and its associated `env_name` or `python_path` [domains/eng/scripts/build_frontier_manifest.py:67-78]().
3.  **Majority domain `v1.yaml` env**: If no exact match is found, the `EnvResolver` determines the most common `env_name` across all tasks within the same domain as defined in `v1.yaml` [domains/eng/scripts/build_frontier_manifest.py:79-81]().
4.  **`conf/task/*.yaml`**: The `frontier_eval/conf/task/` directory is scanned for YAML files. These files can define `env_name` for tasks or task groups [domains/eng/scripts/build_frontier_manifest.py:82-93]().
5.  **Global default**: If none of the above methods yield an `env_name`, a global default, `frontier-eval-driver`, is used [domains/eng/scripts/build_frontier_manifest.py:42]().

This hierarchical resolution ensures that the correct environment is identified for each task, which is critical for successful verification.

#### EnvResolver Data Flow

```mermaid
graph TD
    A["build_frontier_manifest.py"] --> B{EnvResolver.init(froot)};
    B --> C["froot / frontier_eval / conf / batch / v1.yaml"];
    C --> D{Parse v1.yaml};
    D --> E["self.exact (label -> env)"];
    D --> F["self.domain_major (domain -> majority_env)"];
    B --> G["froot / frontier_eval / conf / task / *.yaml"];
    G --> H{Parse task YAMLs};
    H --> I["self.conf (name -> env)"];

    J{EnvResolver.resolve(rel_path)};
    J --> K["froot / benchmarks / rel_path / frontier_eval / env_name.txt"];
    K -- "If exists" --> L["Return env from env_name.txt"];
    K -- "Else" --> M{Check self.exact};
    M -- "If match" --> N["Return env from self.exact"];
    M -- "Else" --> O{Check self.domain_major};
    O -- "If match" --> P["Return env from self.domain_major"];
    O -- "Else" --> Q{Check self.conf};
    Q -- "If match" --> R["Return env from self.conf"];
    Q -- "Else" --> S["Return _DEFAULT_ENV"];

    A --> J;
    J --> T["Manifest Entry (env_name, env_name_source)"];
```
Sources:
* [domains/eng/scripts/build_frontier_manifest.py:56-110]()

## Running and Verifying Frontier-Engineering Tasks

Once the manifest is built, the `run_tasks_frontier.py` script (not provided in the prompt, but implied by the manifest's purpose) would execute the agent against the Frontier-Engineering tasks. This script would use the information in the manifest to:
1.  Identify the task's working directory and files to copy.
2.  Set up the correct Python virtual environment (`env_name`).
3.  Execute the agent, allowing it to generate a solution.
4.  Place the agent's solution in the `candidate_destination`.
5.  Run the `eval_command` to obtain a verdict.

The `verify_frontier.py` script (also not provided, but implied) would then process the results of these runs, likely aggregating scores and providing diagnostics.

## Final Evaluation with `final_eval.sh`

The `final_eval.sh` script [domains/eng/README.md:42-43]() orchestrates the OOD evaluation against the Frontier-Engineering benchmark. It is typically run after the RRSI search loop has completed, comparing the performance of the initial harness (H_0) and the best-performing incumbent agent.

The script takes an argument, `frontier`, to specify the Frontier-Engineering OOD surface [domains/eng/README.md:42](). It uses the manifest generated by `build_frontier_manifest.py` to drive the evaluation. This involves:
1.  Cloning the `Frontier-Engineering` repository [domains/eng/README.md:38]().
2.  Setting up its environment, including task-specific virtual environments [domains/eng/README.md:39]().
3.  Building the manifest using `build_frontier_manifest.py` [domains/eng/README.md:40]().
4.  Executing the evaluation, comparing H_0 and the incumbent within each task [domains/eng/README.md:42]().

This final evaluation provides a crucial measure of how well the evolved agent generalizes to unseen, harder tasks, which is the core purpose of OOD evaluation in RRSI.

### Frontier-Engineering OOD Evaluation Flow

```mermaid
graph TD
    A["RRSI Search Loop (Completed)"] --> B["Incumbent Agent (Best Evolved Harness)"];
    C["Initial Harness (H_0)"] --> D["domains/eng/scripts/final_eval.sh frontier"];

    subgraph "Frontier-Engineering Setup"
        D --> E["git clone Frontier-Engineering"];
        E --> F["Frontier-Engineering/init.sh"];
        F --> G["Frontier-Engineering/scripts/env/setup_v1_task_envs.sh"];
        G --> H["domains/eng/scripts/build_frontier_manifest.py"];
        H --> I["data/frontier_manifest.json"];
    end

    subgraph "OOD Evaluation"
        I --> J["run_tasks_frontier.py (for H_0)"];
        I --> K["run_tasks_frontier.py (for Incumbent)"];
        J --> L["H_0 Results (payloads, verdicts)"];
        K --> M["Incumbent Results (payloads, verdicts)"];
        L --> N["verify_frontier.py"];
        M --> N;
        N --> O["Comparison Report (H_0 vs Incumbent)"];
    end

    D --> O;
```
Sources:
* [domains/eng/README.md:38-43]()
* [domains/eng/scripts/build_frontier_manifest.py:1-165]()

---

