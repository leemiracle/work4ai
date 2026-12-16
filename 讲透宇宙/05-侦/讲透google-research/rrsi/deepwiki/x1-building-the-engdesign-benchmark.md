<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rrsi · extra page Building the EngDesign Benchmark · fetched 2026-11-24 -->

# Building the EngDesign Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/eng/scripts/engdesign/build_engdesign_bench.py](domains/eng/scripts/engdesign/build_engdesign_bench.py)
- [domains/eng/scripts/engdesign/requirements.txt](domains/eng/scripts/engdesign/requirements.txt)
- [domains/eng/scripts/engdesign/setup_host_deps.sh](domains/eng/scripts/engdesign/setup_host_deps.sh)

</details>



This page details the process of building the EngDesign benchmark, which is crucial for the Engineering Domain within RRSI. It covers the packaging of EngDesign-Open tasks, the handling of withheld files, the structure of the seed payload, the wiring for `frontier_eval`, and the necessary host dependencies and Python requirements.

The `build_engdesign_bench.py` script [domains/eng/scripts/engdesign/build_engdesign_bench.py:15-36]() is responsible for preparing the EngDesign tasks for use by the RRSI system. It takes an official EngDesign-Open checkout and transforms it into a structured benchmark directory.

## EngDesign Benchmark Packaging

The `build_engdesign_bench.py` script processes each task directory from the upstream EngDesign-Open repository. For every task, it creates a corresponding directory structure under `<out>/benchmarks/<EngDesignOpen_Domain>/<task_id>/` [domains/eng/scripts/engdesign/build_engdesign_bench.py:18-20](). This output directory contains:
*   The full upstream task files, allowing the verifier to load `evaluate.py` and `output_structure.py` [domains/eng/scripts/engdesign/build_engdesign_bench.py:20-21]().
*   A seed candidate `submission/payload.py` [domains/eng/scripts/engdesign/build_engdesign_bench.py:21]().
*   A `frontier_eval/` folder containing the grading wiring, including `run_eval.sh` and `evaluate_submission.py` [domains/eng/scripts/engdesign/build_engdesign_bench.py:22-24]().
*   A `copy_files.txt` file that specifies which files are visible to the agent [domains/eng/scripts/engdesign/build_engdesign_bench.py:25]().

The script skips tasks that require MATLAB or Webots, reducing the original 67 tasks to 61, as listed in `data/split_engd.json` [domains/eng/scripts/engdesign/build_engdesign_bench.py:31-32]().

### Task Directory Structure

The `_copy_task_tree` function [domains/eng/scripts/engdesign/build_engdesign_bench.py:136-146]() recursively copies files from the source task directory to the destination, excluding specified directories like `__pycache__` and `.git` [domains/eng/scripts/engdesign/build_engdesign_bench.py:138-139]().

#### Diagram: EngDesign Benchmark Directory Structure
```mermaid
graph TD
    subgraph "EngDesign-Open/<task_id> (Source)"
        src_task_dir["<task_id>/"]
        src_evaluate_py["evaluate.py"]
        src_output_structure_py["output_structure.py"]
        src_llm_prompt_txt["LLM_prompt.txt"]
        src_images_dir["images/"]
        src_solution_txt["solution.txt"]
        src_rubric_txt["rubric.txt"]
        src_pycache["__pycache__/"]
        src_git[".git/"]

        src_task_dir --> src_evaluate_py
        src_task_dir --> src_output_structure_py
        src_task_dir --> src_llm_prompt_txt
        src_task_dir --> src_images_dir
        src_task_dir --> src_solution_txt
        src_task_dir --> src_rubric_txt
        src_task_dir --> src_pycache
        src_task_dir --> src_git
    end

    subgraph "<out>/benchmarks/<EngDesignOpen_Domain>/<task_id> (Benchmark)"
        bench_task_dir["<task_id>/"]
        bench_evaluate_py["evaluate.py"]
        bench_output_structure_py["output_structure.py"]
        bench_llm_prompt_txt["LLM_prompt.txt"]
        bench_images_dir["images/"]
        bench_solution_txt["solution.txt"]
        bench_rubric_txt["rubric.txt"]
        bench_submission_dir["submission/"]
        bench_payload_py["payload.py"]
        bench_frontier_eval_dir["frontier_eval/"]
        bench_run_eval_sh["run_eval.sh"]
        bench_evaluate_submission_py["evaluate_submission.py"]
        bench_copy_files_txt["copy_files.txt"]

        bench_task_dir --> bench_evaluate_py
        bench_task_dir --> bench_output_structure_py
        bench_task_dir --> bench_llm_prompt_txt
        bench_task_dir --> bench_images_dir
        bench_task_dir --> bench_solution_txt
        bench_task_dir --> bench_rubric_txt
        bench_task_dir --> bench_submission_dir
        bench_submission_dir --> bench_payload_py
        bench_task_dir --> bench_frontier_eval_dir
        bench_frontier_eval_dir --> bench_run_eval_sh
        bench_frontier_eval_dir --> bench_evaluate_submission_py
        bench_frontier_eval_dir --> bench_copy_files_txt
    end

    src_evaluate_py -- "Copied" --> bench_evaluate_py
    src_output_structure_py -- "Copied" --> bench_output_structure_py
    src_llm_prompt_txt -- "Copied" --> bench_llm_prompt_txt
    src_images_dir -- "Copied if exists" --> bench_images_dir
    src_solution_txt -- "Copied" --> bench_solution_txt
    src_rubric_txt -- "Copied" --> bench_rubric_txt
    bench_payload_py -- "Generated" --> bench_submission_dir
    bench_run_eval_sh -- "Copied from assets" --> bench_frontier_eval_dir
    bench_evaluate_submission_py -- "Copied from assets" --> bench_frontier_eval_dir
    bench_copy_files_txt -- "Generated" --> bench_frontier_eval_dir

    src_pycache -- "Skipped" --> bench_task_dir
    src_git -- "Skipped" --> bench_task_dir
```
Sources: [domains/eng/scripts/engdesign/build_engdesign_bench.py:18-25](), [domains/eng/scripts/engdesign/build_engdesign_bench.py:49-50](), [domains/eng/scripts/engdesign/build_engdesign_bench.py:136-146]()

## Withheld Globs

A critical aspect of the benchmark preparation is controlling what information is exposed to the LLM agent. The `_WITHHOLD_GLOBS` tuple [domains/eng/scripts/engdesign/build_engdesign_bench.py:57-62]() defines patterns for files that are present in the task directory but are *not* copied into the agent's container via `copy_files.txt`. These files typically contain solutions, rubrics, or grading logic that would leak the answer.

Examples of withheld files include:
*   `evaluate.py`, `run_eval.py` (grader scripts)
*   `solution.*`, `reference.txt`, `references.txt` (solutions)
*   `rubric.txt`, `rubrics.txt`, `rubics.txt` (rubrics)
*   `logs`, `logs/*`, `*.pyc` (internal files)

Notably, `output_structure.py` is *not* withheld because it defines the response schema (field names/types) that the agent's answer must conform to, and does not leak solution details [domains/eng/scripts/engdesign/build_engdesign_bench.py:54-56](). The `_is_withheld` function [domains/eng/scripts/engdesign/build_engdesign_bench.py:131-133]() uses `fnmatch` to check if a file path matches any of the `_WITHHOLD_GLOBS`.

The `_agent_visible` function [domains/eng/scripts/engdesign/build_engdesign_bench.py:148-156]() determines the list of files that *are* shipped into the agent's container. These typically include `LLM_prompt.txt`, `output_structure.py`, `submission/payload.py`, and any `images/` [domains/eng/scripts/engdesign/build_engdesign_bench.py:151-154]().

Sources: [domains/eng/scripts/engdesign/build_engdesign_bench.py:51-62](), [domains/eng/scripts/engdesign/build_engdesign_bench.py:131-133](), [domains/eng/scripts/engdesign/build_engdesign_bench.py:148-156]()

## Seed Payload

For each task, a seed candidate `submission/payload.py` is generated. This file contains a placeholder Python dictionary named `PAYLOAD` [domains/eng/scripts/engdesign/build_engdesign_bench.py:87-92](). The `PAYLOAD` dictionary is intended to hold the LLM agent's submission, conforming to the `Response_structure` defined in `output_structure.py` [domains/eng/scripts/engdesign/build_engdesign_bench.py:78-80]().

The `_SEED_PAYLOAD` template [domains/eng/scripts/engdesign/build_engdesign_bench.py:75-93]() specifies that `PAYLOAD` must be a pure literal (numbers, strings, lists, dicts, bools, None) because the grader parses it using `ast.literal_eval` [domains/eng/scripts/engdesign/build_engdesign_bench.py:80-82](). This prevents the agent from injecting arbitrary code. The `EVOLVE-BLOCK-START` and `EVOLVE-BLOCK-END` markers [domains/eng/scripts/engdesign/build_engdesign_bench.py:85](), [domains/eng/scripts/engdesign/build_engdesign_bench.py:92]() are used by the RRSI system to identify the editable portion of the payload.

Sources: [domains/eng/scripts/engdesign/build_engdesign_bench.py:75-93]()

## Frontier Eval Wiring

The `frontier_eval/` directory within each benchmarked task contains the necessary scripts to evaluate submissions. This includes `run_eval.sh` and `evaluate_submission.py` [domains/eng/scripts/engdesign/build_engdesign_bench.py:22-24]().

The `run_eval.sh` script orchestrates the evaluation process. It calls `evaluate_submission.py`, which is responsible for:
1.  Parsing the `payload.py` as a literal.
2.  Instantiating the task's `Response_structure`.
3.  Running the task's own `evaluate_llm_response` function [domains/eng/scripts/engdesign/build_engdesign_bench.py:23-25]().

This setup ensures that the evaluation logic is consistent with the original EngDesign-Open framework while being integrated into the RRSI evaluation pipeline.

#### Diagram: Frontier Eval Wiring
```mermaid
graph TD
    A[Agent's Worktree] --> B{submission/payload.py};
    B --> C[frontier_eval/run_eval.sh];
    C --> D[frontier_eval/evaluate_submission.py];
    D -- "Parses payload.py" --> E[ast.literal_eval];
    E --> F{Response_structure (from output_structure.py)};
    F --> G[evaluate_llm_response (task's own logic)];
    G --> H[Evaluation Result];
```
Sources: [domains/eng/scripts/engdesign/build_engdesign_bench.py:22-25]()

## Host Dependencies and Requirements

To successfully grade EngDesign tasks, specific host-side system dependencies and Python packages are required.

### Host System Dependencies

The `setup_host_deps.sh` script [domains/eng/scripts/engdesign/setup_host_deps.sh:1-54]() installs necessary binaries on the grading host. These binaries are required because `bench/verify.py` runs the task's verifier on the host, not inside the agent's sandbox [domains/eng/scripts/engdesign/setup_host_deps.sh:16-18]().

The script checks for and installs:
*   `iverilog` and `vvp` (Icarus Verilog): for digital-design tasks (e.g., NS_PA_SS_*) [domains/eng/scripts/engdesign/setup_host_deps.sh:22]().
*   `ffmpeg`: for path-planning tasks that render video (e.g., AM_02, AM_03) [domains/eng/scripts/engdesign/setup_host_deps.sh:23]().

Tasks requiring MATLAB or Webots are skipped by the benchmark builder, so their dependencies are not handled here [domains/eng/scripts/engdesign/setup_host_deps.sh:24](). The script is idempotent and uses `apt-get` for installation [domains/eng/scripts/engdesign/setup_host_deps.sh:42-43]().

Sources: [domains/eng/scripts/engdesign/setup_host_deps.sh:1-54]()

### Python Requirements

The `requirements.txt` file [domains/eng/scripts/engdesign/requirements.txt:1-16]() lists the Python packages necessary for the EngDesign verifiers, which are installed into the `domains/eng/.venvs/engdesign` virtual environment [domains/eng/scripts/engdesign/requirements.txt:1-2]().

Key packages include:
*   `anthropic`, `google-generativeai`, `openai`, `instructor`: for LLM interaction.
*   `control`, `matlab`, `matplotlib`, `numpy`, `opencv-python-headless`, `pydantic`, `scikit-image`, `scikit-learn`, `cvxopt`, `oct2py`: various scientific computing, image processing, and control system libraries.

Some verifiers may also shell out to `iverilog`, `vvp`, `ffmpeg`, or `octave` [domains/eng/scripts/engdesign/requirements.txt:2](), which are handled by the host dependencies script.

Sources: [domains/eng/scripts/engdesign/requirements.txt:1-16]()

---

