<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rrsi · extra page SWE-bench OOD Evaluation · fetched 2026-11-24 -->

# SWE-bench OOD Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/coding/scripts/swe_eval.sh](domains/coding/scripts/swe_eval.sh)

</details>



This page details the process for evaluating the out-of-distribution (OOD) performance of the coding domain's evolved agents on the SWE-bench Verified dataset. Specifically, it covers the `domains/coding/scripts/swe_eval.sh`, `run_eval.sh`, and `swe_summary.py` scripts, which compare the resolve rates of the base (initial) and incumbent (best evolved) worktree arms.

## Purpose and Scope

The primary goal of this evaluation is to measure how well the evolved agent (incumbent) generalizes to a challenging, unseen dataset (SWE-bench Verified) compared to the initial agent (base). This helps assess the effectiveness of the RRSI search loop in improving agent performance beyond the training distribution. The evaluation involves:
1.  Setting up isolated Git worktrees for both the base and incumbent agents.
2.  Running each agent against the SWE-bench Verified dataset.
3.  Summarizing the resolve rates for both agents.

Sources:
- [domains/coding/scripts/swe_eval.sh:14-16]()

## Evaluation Workflow

The SWE-bench OOD evaluation is orchestrated by the `swe_eval.sh` script [domains/coding/scripts/swe_eval.sh:1-33](). This script automates the process of checking out the base and incumbent commits, running the evaluation for each, and then generating a summary.

### Workflow Diagram

```mermaid
graph TD
    A[Start swe_eval.sh] --> B{Determine Base and Incumbent Commits};
    B --> C1[Create Worktree for Base];
    B --> C2[Create Worktree for Incumbent];
    C1 --> D1[Run Evaluation for Base];
    C2 --> D2[Run Evaluation for Incumbent];
    D1 --> E[Collect Base Results];
    D2 --> F[Collect Incumbent Results];
    E & F --> G[Generate Summary with swe_summary.py];
    G --> H[End];

    subgraph "Worktree Setup"
        C1 -- "git worktree add" --> C1_wt["$RUNS/worktrees/swe_base"];
        C2 -- "git worktree add" --> C2_wt["$RUNS/worktrees/swe_best"];
    end

    subgraph "Evaluation Execution"
        D1 -- "cd $wt/domains/coding && scripts/run_eval.sh" --> D1_eval["swe_base evaluation"];
        D2 -- "cd $wt/domains/coding && scripts/run_eval.sh" --> D2_eval["swe_best evaluation"];
    end

    subgraph "Result Aggregation"
        G -- "python3 swe_summary.py" --> G_summary["Resolve Rate Summary"];
    end
```
**Diagram 1: SWE-bench OOD Evaluation Workflow**

Sources:
- [domains/coding/scripts/swe_eval.sh:26-33]()

### 1. Determining Base and Incumbent Commits

The `swe_eval.sh` script first identifies the Git commits corresponding to the base and incumbent agents.
*   **Base Commit**: This is the commit of the initial harness, typically the first commit in the `frontier.json`'s trajectory. It's extracted using `python3 -c "import json;print(json.load(open('$RUNS/frontier.json'))['trajectory'][0]['commit'])"` [domains/coding/scripts/swe_eval.sh:22]().
*   **Incumbent Commit**: This is the commit of the best-performing agent found so far by the RRSI search loop, as recorded in the `incumbent` field of `frontier.json`. It's extracted using `python3 -c "import json;print(json.load(open('$RUNS/frontier.json'))['incumbent']['commit'])"` [domains/coding/scripts/swe_eval.sh:23]().

The `frontier.json` file is a core artifact of the RRSI system, tracking the evolution of agents and their performance.

Sources:
- [domains/coding/scripts/swe_eval.sh:22-23]()

### 2. Worktree Setup

For each arm (base and incumbent), a separate Git worktree is created. This ensures that each evaluation runs in an isolated environment, preventing interference between different agent versions.
*   The worktrees are named `swe_base` and `swe_best` and are created under `$RUNS/worktrees/` [domains/coding/scripts/swe_eval.sh:26-29]().
*   `git worktree add --detach "$wt" "$commit"` is used to create a detached worktree at the specified commit [domains/coding/scripts/swe_eval.sh:29](). The `--detach` flag ensures the worktree is not tied to a specific branch.
*   Any existing worktree with the same name is removed first to ensure a clean setup [domains/coding/scripts/swe_eval.sh:28]().

Sources:
- [domains/coding/scripts/swe_eval.sh:26-29]()

### 3. Evaluation Execution (`run_eval.sh`)

Once the worktrees are set up, the `run_eval.sh` script within each worktree's `domains/coding` directory is invoked [domains/coding/scripts/swe_eval.sh:31](). This script is responsible for running the actual evaluation against the SWE-bench Verified dataset.

The `run_eval.sh` script takes several arguments:
*   `"swe_$name"`: A unique identifier for the evaluation run (e.g., `swe_base`, `swe_best`).
*   `"$DATASET"`: The path to the SWE-bench dataset, typically `swe-bench/swe-bench-verified` [domains/coding/scripts/swe_eval.sh:21]().
*   `1`: Number of attempts per instance (fixed to 1 for this OOD evaluation) [domains/coding/scripts/swe_eval.sh:15]().
*   `"$N"`: Number of concurrent jobs, defaulting to 8 [domains/coding/scripts/swe_eval.sh:20]().
*   `--jobs-dir "$RUNS/jobs"`: Specifies the directory where evaluation results (job artifacts) will be stored.

The `run_eval.sh` script itself handles the execution of the agent against each task in the specified dataset, collecting results in the designated jobs directory.

Sources:
- [domains/coding/scripts/swe_eval.sh:15]()
- [domains/coding/scripts/swe_eval.sh:20-21]()
- [domains/coding/scripts/swe_eval.sh:31]()

### 4. Resolve Rate Summary (`swe_summary.py`)

After both the base and incumbent evaluations are complete, the `swe_summary.py` script is executed [domains/coding/scripts/swe_eval.sh:33](). This Python script takes the paths to the job directories for `swe_base` and `swe_best` as input.

Its purpose is to:
*   Read the evaluation results from both job directories.
*   Calculate the resolve rate for each arm.
*   Present a summary of the performance, allowing for a direct comparison between the base and incumbent agents on the SWE-bench OOD dataset. The summary considers the full 500-instance denominator of the SWE-bench Verified dataset [domains/coding/scripts/swe_eval.sh:15-16]().

Sources:
- [domains/coding/scripts/swe_eval.sh:15-16]()
- [domains/coding/scripts/swe_eval.sh:33]()

## Environment Variables

Several environment variables can influence the behavior of the `swe_eval.sh` script:
*   `RRSI_RUNS_DIR`: Specifies the root directory for RRSI runs. Defaults to `$REPO/runs/coding` [domains/coding/scripts/swe_eval.sh:20]().
*   `N`: Number of concurrent jobs for `run_eval.sh`. Defaults to 8 [domains/coding/scripts/swe_eval.sh:20]().
*   `SWE_DATASET`: Path to the SWE-bench dataset. Defaults to `swe-bench/swe-bench-verified` [domains/coding/scripts/swe_eval.sh:21]().
*   `RRSI_CODING_VENV`: Path to the Python virtual environment for the coding domain. Defaults to `$DOM/.venv` [domains/coding/scripts/swe_eval.sh:24]().
*   `MODEL`: The policy model to use for the evaluation. Defaults to the `policy_model` specified in `rrsi.json` for the coding domain, or `vertex_ai/claude-opus-4-8` if not found [domains/coding/scripts/swe_eval.sh:25]().

Sources:
- [domains/coding/scripts/swe_eval.sh:20-25]()

---

