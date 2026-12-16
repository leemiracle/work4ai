<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rrsi · extra page Verification Pipeline · fetched 2026-11-24 -->

# 3.2.2. Verification Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/eng/scripts/engdesign/evaluate_submission.py](domains/eng/scripts/engdesign/evaluate_submission.py)
- [domains/eng/scripts/engdesign/run_eval.sh](domains/eng/scripts/engdesign/run_eval.sh)

</details>



This page details the verification pipeline for the Engineering Domain (EngDesign), focusing on how agent submissions are evaluated. The core components include `evaluate_submission.py` for AST-safe payload extraction and scoring, `run_eval.sh` for orchestrating the evaluation, and the `bench/` utilities (`verify.py`, `score.py`, `run_tasks.py`, `diagnostics.py`, `calibrate.py`) which interact with this pipeline.

## `evaluate_submission.py`: AST-safe Payload Extraction and Scoring

The `evaluate_submission.py` script is a single-task EngDesign verifier adapter. It is dropped into each generated task's `frontier_eval/` directory by `build_engdesign_bench.py` and invoked by `run_eval.sh`. Its primary function is to extract the agent's submission (referred to as `PAYLOAD`, `SUBMISSION`, or `submission`) and score it against the task's evaluation criteria.

A key security feature of `evaluate_submission.py` is its AST-safe payload extraction. Agents submit their solutions as a small Python file defining a dictionary `PAYLOAD` (e.g., `PAYLOAD = {"reasoning": "...", "config": {...}}`). To prevent information leakage or malicious code execution, the script uses Python's `ast` module to parse the candidate file and `ast.literal_eval` to safely extract the `PAYLOAD` dictionary [domains/eng/scripts/engdesign/evaluate_submission.py:90-112](). This ensures that no arbitrary code, imports, calls, or file I/O can be executed from the agent's submission, protecting the grader and solution files from being accessed.

The script then normalizes the extracted payload [domains/eng/scripts/engdesign/evaluate_submission.py:114-130]() and passes it to the task's `evaluate.py` module [domains/eng/scripts/engdesign/evaluate_submission.py:190-191](). The `evaluate.py` module, which is part of the upstream EngDesign contract, returns `(passed, details, score, score_max_or_conf)` [domains/eng/scripts/engdesign/evaluate_submission.py:22]().

Scoring is normalized and cross-task comparable:
*   `combined_score = score / score_max` (clamped to `[0,1]`)
*   `valid = 1.0` if evaluation completes without a hard error, else `0.0` [domains/eng/scripts/engdesign/evaluate_submission.py:29-30]()

The `score_max` is determined by the fourth return value from `evaluate_llm_response` if it's a numeric value greater than 1 and greater than or equal to the score. Otherwise, it attempts to parse a maximum score from `rubrics.txt` (or similar files) within the benchmark directory [domains/eng/scripts/engdesign/evaluate_submission.py:146-165](). If all else fails, `score_max` defaults to `100.0` [domains/eng/scripts/engdesign/evaluate_submission.py:165]().

The script writes the final `combined_score` and `valid` status to `metrics.json` [domains/eng/scripts/engdesign/evaluate_submission.py:172, 209]().

```mermaid
graph TD
    A[Agent Candidate File] --> B{_load_payload};
    B -- ast.literal_eval --> C{PAYLOAD Dictionary};
    C --> D{_normalize_payload};
    D --> E[Task's evaluate.py];
    E -- evaluate_llm_response(resp) --> F{passed, details, score, score_max_or_conf};
    F --> G{_resolve_max};
    G -- score_max --> H{Calculate combined_score};
    H --> I[metrics.json];

    subgraph evaluate_submission.py
        B
        C
        D
        F
        G
        H
        I
    end
```
**Diagram 1: `evaluate_submission.py` Data Flow**
Sources: [domains/eng/scripts/engdesign/evaluate_submission.py:14-32](), [domains/eng/scripts/engdesign/evaluate_submission.py:90-112](), [domains/eng/scripts/engdesign/evaluate_submission.py:114-130](), [domains/eng/scripts/engdesign/evaluate_submission.py:146-165](), [domains/eng/scripts/engdesign/evaluate_submission.py:172, 209]()

## `run_eval.sh`: Evaluation Orchestration

The `run_eval.sh` script is the entry point for evaluating a single EngDesign task [domains/eng/scripts/engdesign/run_eval.sh:15](). It is invoked by `bench/verify.py` and takes the Python command, benchmark directory, and candidate path as arguments [domains/eng/scripts/engdesign/run_eval.sh:16]().

The script sets up the environment, including resolving paths and setting a task timeout (`ENGDESIGN_TASK_TIMEOUT_S`, defaulting to 180 seconds) [domains/eng/scripts/engdesign/run_eval.sh:21-32](). It then executes `evaluate_submission.py` with the appropriate arguments, redirecting stdout and stderr to `eval.stdout.txt` and `eval.stderr.txt` within the benchmark directory [domains/eng/scripts/engdesign/run_eval.sh:35-41]().

Crucially, `run_eval.sh` always exits with a status of `0`, regardless of whether the evaluation succeeded or failed. The validity of the submission is reported within the `metrics.json` file [domains/eng/scripts/engdesign/run_eval.sh:17-18](). If `metrics.json` is not created for any reason, the script ensures a default `{"combined_score": 0.0, "valid": 0.0}` is written to it [domains/eng/scripts/engdesign/run_eval.sh:43-45]().

```mermaid
graph TD
    A[bench/verify.py] --> B{run_eval.sh};
    B -- PYTHON_CMD, BENCHMARK_DIR, CANDIDATE_PATH --> C[Set Environment Variables];
    C --> D[Execute evaluate_submission.py];
    D -- --candidate, --benchmark-dir, --metrics-out, --artifacts-out, --task-timeout-s --> E[evaluate_submission.py];
    E -- Writes metrics.json --> F[metrics.json];
    E -- Writes eval.stdout.txt, eval.stderr.txt --> G[Log Files];
    F -- If metrics.json missing --> H[Default metrics.json];
    H --> I[run_eval.sh exits 0];
```
**Diagram 2: `run_eval.sh` Execution Flow**
Sources: [domains/eng/scripts/engdesign/run_eval.sh:15-18](), [domains/eng/scripts/engdesign/run_eval.sh:21-32](), [domains/eng/scripts/engdesign/run_eval.sh:35-41](), [domains/eng/scripts/engdesign/run_eval.sh:43-45]()

## `bench/` Utilities

The `bench/` directory contains several Python scripts that are integral to the overall evaluation and analysis of agent performance. These scripts interact with the outputs generated by `evaluate_submission.py` and `run_eval.sh`.

*   **`bench/verify.py`**: This script is responsible for orchestrating the execution of `run_eval.sh` for each task. It reads the `metrics.json` output to determine the `combined_score` and `valid` status of each submission.
*   **`bench/score.py`**: Aggregates scores across multiple tasks or runs. It processes the `metrics.json` files generated by the verification pipeline to compute overall performance metrics.
*   **`bench/run_tasks.py`**: Manages the execution of tasks, potentially in parallel, and collects their results. It likely calls `bench/verify.py` for individual task evaluations.
*   **`bench/diagnostics.py`**: Provides tools for analyzing evaluation results, identifying common failure modes, and debugging agent behavior. It would consume the `metrics.json` and log files (`eval.stdout.txt`, `eval.stderr.txt`).
*   **`bench/calibrate.py`**: Used for calibrating evaluation parameters or agent performance, potentially by analyzing score distributions and validity rates.

```mermaid
graph TD
    A[Agent Submission] --> B[run_eval.sh];
    B --> C[metrics.json];
    B --> D[eval.stdout.txt];
    B --> E[eval.stderr.txt];

    C --> F[bench/verify.py];
    C --> G[bench/score.py];
    C --> H[bench/diagnostics.py];
    C --> I[bench/calibrate.py];

    F --> J[bench/run_tasks.py];
    J --> B;

    D --> H;
    E --> H;

    subgraph Verification Pipeline
        B
        C
        D
        E
    end

    subgraph bench/ Utilities
        F
        G
        H
        I
        J
    end
```
**Diagram 3: Interaction between Verification Pipeline and `bench/` Utilities**
Sources: [domains/eng/scripts/engdesign/evaluate_submission.py:14-32](), [domains/eng/scripts/engdesign/run_eval.sh:15-18]()

---

