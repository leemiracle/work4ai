<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rrsi · extra page Workspace Task Splits and OOD · fetched 2026-11-24 -->

# Workspace Task Splits and OOD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/workspace/README.md](domains/workspace/README.md)
- [domains/workspace/split_workspace.py](domains/workspace/split_workspace.py)

</details>



This page details the generation of task splits for the Workspace domain, specifically focusing on the `split_workspace.py` script, the resulting `data/split_workspace.json` file, and the out-of-distribution (OOD) evaluation assets located in the `ood/` directory. The Workspace domain utilizes tasks from the Harvey LAB benchmark.

## Workspace Task Split Generation

The Workspace domain requires a specific split of Harvey LAB tasks into "evolve" (training) and "held-out" (in-distribution evaluation) sets. This split is not directly distributed with the repository but is generated deterministically on demand by the `split_workspace.py` script [domains/workspace/split_workspace.py:1-163]().

### `split_workspace.py` Overview

The `split_workspace.py` script [domains/workspace/split_workspace.py:1-163]() is responsible for:
1.  **Locating the Harvey LAB checkout**: It determines the root directory of the Harvey LAB repository, defaulting to `harvey-labs` or using the `HARVEY_LAB_ROOT` environment variable [domains/workspace/split_workspace.py:68-70]().
2.  **Checking Git Commit**: It verifies the current Git commit of the Harvey LAB checkout against a pinned commit specified in `rrsi.json` [domains/workspace/split_workspace.py:149-152](). A warning is issued if the commits do not match, as upstream changes could affect task eligibility or stratification [domains/workspace/split_workspace.py:150-152]().
3.  **Identifying Eligible Tasks**: It scans the `tasks/` directory within the Harvey LAB checkout to find eligible tasks. Eligibility criteria include:
    *   Presence of `task.json` and a `documents` directory [domains/workspace/split_workspace.py:96-97]().
    *   Having criteria defined in `task.json` [domains/workspace/split_workspace.py:103-104]().
    *   At most 100 criteria (to avoid excessive judge costs) [domains/workspace/split_workspace.py:104]().
    *   A document bundle size of at most 20MB [domains/workspace/split_workspace.py:109-110]().
4.  **Stratified Splitting**: Eligible tasks are stratified by "practice area" (the first component of their relative path within `tasks/`) [domains/workspace/split_workspace.py:118](). Within each area, tasks are sorted by the number of criteria (as a proxy for complexity) [domains/workspace/split_workspace.py:119]().
5.  **Stride Picking**: The `stride_pick` function [domains/workspace/split_workspace.py:80-88]() is used to select tasks for the held-out and evolve sets. This ensures that both sets span the complexity range within each practice area. Held-out tasks are picked first [domains/workspace/split_workspace.py:122-124]().
6.  **Exact Size Trimming**: The generated evolve and held-out sets are trimmed to exact sizes (`N_EVOLVE = 120`, `N_HELDOUT = 40`) [domains/workspace/split_workspace.py:59, 130-131]().
7.  **Output Generation**: The script generates a JSON file (`data/split_workspace.json`) containing the `evolve`, `heldout`, and `smoke` task lists, along with metadata including the Harvey LAB commit hash [domains/workspace/split_workspace.py:134-140]().

### `build_split` Function

The core logic for generating the split resides in the `build_split` function [domains/workspace/split_workspace.py:91-141](). This function takes the Harvey LAB root directory as input and returns a dictionary representing the split and a per-area report.

#### Task Eligibility and Criteria

Tasks are considered eligible if they meet specific criteria [domains/workspace/split_workspace.py:96-110]():
*   Must contain a `task.json` file and a `documents` directory.
*   The `criteria` field in `task.json` must not be empty and must contain at most `MAX_CRIT` (100) items.
*   The total size of files in the `documents` directory must not exceed `MAX_DOC_BYTES` (20MB).

#### Stratification and Selection

Tasks are grouped by their practice area. Within each area, they are sorted by the number of criteria. The `stride_pick` function [domains/workspace/split_workspace.py:80-88]() then selects tasks proportionally for the held-out and evolve sets, ensuring a representative distribution across complexity levels.

### `data/split_workspace.json` Structure

The generated `data/split_workspace.json` file has the following structure:

```json
{
  "mode": "workspace_train_v1",
  "tasks": {
    "evolve": [
      "practice_area_1/task_a",
      "practice_area_1/task_b",
      // ... 120 evolve tasks
    ],
    "heldout": [
      "practice_area_2/task_x",
      "practice_area_2/task_y",
      // ... 40 held-out tasks
    ]
  },
  "smoke": [
    "practice_area_1/task_a",
    "practice_area_1/task_b"
  ],
  "meta": {
    "n": {
      "evolve": 120,
      "heldout": 40
    },
    "harvey_lab_commit": "1da4750..."
  }
}
```
The `smoke` field contains a small subset of evolve tasks used for quick pipeline checks [domains/workspace/split_workspace.py:138]().

#### Workspace Task Split Generation Flow
```mermaid
graph TD
    A[Start] --> B{HARVEY_LAB_ROOT set?};
    B -- Yes --> C[Get HARVEY_LAB_ROOT];
    B -- No --> D[Get harvey_lab_root from rrsi.json];
    C --> E[Check Harvey LAB Git Commit];
    D --> E;
    E -- Mismatch --> F[Warn about commit difference];
    E -- Match/No Pin --> G[Scan Harvey LAB tasks/ directory];
    G --> H{For each task: Check Eligibility};
    H -- Not Eligible --> G;
    H -- Eligible --> I[Collect eligible tasks by practice area];
    I --> J[Sort tasks within each area by criteria count];
    J --> K[Proportionally select held-out tasks using stride_pick];
    K --> L[Proportionally select evolve tasks from remaining using stride_pick];
    L --> M[Trim evolve set to N_EVOLVE (120)];
    M --> N[Trim held-out set to N_HELDOUT (40)];
    N --> O[Combine into split_workspace.json structure];
    O --> P[Write split_workspace.json to data/];
    P --> Q[Print metadata and report];
    Q --> R[End];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style R fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
* [domains/workspace/split_workspace.py:1-163]()
* [domains/workspace/README.md:3]()

## Out-of-Distribution (OOD) Evaluation

The Workspace domain also supports evaluation on several out-of-distribution benchmarks to assess the generalization capabilities of evolved agents. These OOD evaluations are performed using wrappers in the `ood/` directory [domains/workspace/README.md:6]().

The OOD benchmarks include:
*   **JobBench**
*   **GDPval**
*   **APEX-Agents**

These benchmarks typically run the same underlying Archipelago engine as the Workspace domain. The OOD wrappers export the evolved harness (at a specific Git reference) into a checkout of the respective benchmark's runner, then execute that benchmark's own driver and judge [domains/workspace/README.md:31-33]().

### OOD Evaluation Workflow

The general workflow for OOD evaluation is as follows:
1.  **Set up Benchmark Repository**: The user must clone and set up the specific OOD benchmark repository (e.g., `JOBBENCH_REPO`) [domains/workspace/README.md:34]().
2.  **Specify Agent Directory**: The path to the `react_toolbelt_agent` directory within the benchmark's engine is provided (e.g., `JOBBENCH_AGENT_DIR`) [domains/workspace/README.md:35]().
3.  **Define Run Command**: The benchmark's driver command is specified (e.g., `JOBBENCH_RUN_CMD`) [domains/workspace/README.md:36]().
4.  **Execute Wrapper Script**: A wrapper script (e.g., `domains/workspace/ood/run_jobbench.sh`) is executed, taking the Git reference of the evolved agent and a label (e.g., `champ` or `base`) as arguments [domains/workspace/README.md:38-39]().
5.  **Harness Export and Execution**: The wrapper script handles exporting the RRSI harness into the OOD benchmark's environment and running its evaluation pipeline.
6.  **Report Pass@1**: The evaluation typically reports the pass@1 metric over the benchmark's full task set [domains/workspace/README.md:42]().

#### OOD Evaluation Process
```mermaid
graph TD
    A[User Initiates OOD Eval] --> B{Select OOD Benchmark: JobBench, GDPval, APEX-Agents};
    B --> C[Set Environment Variables: OOD_REPO, OOD_AGENT_DIR, OOD_RUN_CMD];
    C --> D[Execute OOD Wrapper Script: run_jobbench.sh, run_gdpval.sh, run_apex.sh];
    D --> E[Wrapper Script: Get Evolved Harness Git Ref];
    E --> F[Wrapper Script: Export Harness to OOD Benchmark Checkout];
    F --> G[Wrapper Script: Execute OOD Benchmark's Driver and Judge];
    G --> H[OOD Benchmark: Runs Evaluation on its Task Set];
    H --> I[OOD Benchmark: Generates Results];
    I --> J[Wrapper Script: Processes Results, Reports Pass@1];
    J --> K[End OOD Evaluation];
```
Sources:
* [domains/workspace/README.md:30-42]()

---

