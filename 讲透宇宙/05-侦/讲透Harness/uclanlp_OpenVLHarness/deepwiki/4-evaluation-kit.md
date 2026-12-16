<!-- source: DeepWiki mcp.deepwiki.com · repo uclanlp/OpenVLHarness · page 4 Evaluation Kit · fetched 2026-11-13 -->

# Evaluation Kit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/cli.py](evaluation_kit/cli.py)
- [evaluation_kit/dataset/__init__.py](evaluation_kit/dataset/__init__.py)
- [evaluation_kit/dataset/hf_release.py](evaluation_kit/dataset/hf_release.py)
- [evaluation_kit/dataset/image_base.py](evaluation_kit/dataset/image_base.py)
- [evaluation_kit/runner.py](evaluation_kit/runner.py)
- [run_benchmark.py](run_benchmark.py)
- [tests/evaluation/test_cli_end_to_end.py](tests/evaluation/test_cli_end_to_end.py)
- [tests/evaluation/test_eval_only.py](tests/evaluation/test_eval_only.py)
- [tests/evaluation/test_search_subsets.py](tests/evaluation/test_search_subsets.py)

</details>



The OpenVLHarness Evaluation Kit provides a benchmark execution and scoring harness designed for evaluating Multimodal Large Language Models (MLLMs) equipped with tool-use capabilities and multimodal memory. The evaluation kit coordinates command-line execution, dataset loading from Hugging Face releases, iterative agent inference via `runner.py`, rigorous LLM-based and programmatic judging, and structured reporting.

For detailed technical implementations, see the child pages:
- [CLI, Runner, and Run Artifacts](#4.1)
- [Datasets](#4.2)
- [Judges and Scoring](#4.3)
- [Shared Helpers (smp/, utils/, eval_injection)](#4.4)

```mermaid
graph TD
    CLI["openvlharness-eval CLI (cli.py)"] --> Runner["Inference Runner (runner.py)"]
    Runner --> Dataset["Dataset Loaders (dataset/)"]
    Runner --> Judge["Judges & Scorers (utils/)"]
    Dataset --> HF["Hugging Face Releases (hf_release.py)"]
    
    subgraph "Code Entity Space"
    CLI
    Runner
    Dataset
    Judge
    HF
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `evaluation_kit/cli.py:1-42`, `evaluation_kit/runner.py:1-30`, `evaluation_kit/dataset/__init__.py:1-55`

---

## 4.1 CLI, Runner, and Run Artifacts

The command-line interface entry point `openvlharness-eval` (or `run_benchmark.py` at the repository root) parses configuration options, sets up logging, validates manifest compatibility, and orchestrates either full inference runs or evaluation-only passes over saved predictions. The runner manages task queues, atomic result commitments using `file_db`, and output generation including prediction tables, trace json files, and HTML reports.

For a comprehensive breakdown of entrypoint modes, manifest versioning, redaction rules, and database atomicity, see [CLI, Runner, and Run Artifacts](#4.1).

Sources: `run_benchmark.py:1-6`, `evaluation_kit/cli.py:1-42`, `evaluation_kit/runner.py:90-124`

---

## 4.2 Datasets

The evaluation suite integrates numerous benchmark families adapted from VLMEvalKit and custom OpenVLHarness releases. Datasets inherit from `ImageBaseDataset` and automatically download TSVs and image zip archives from Hugging Face via `hf_release.py`. The framework supports short-answer tasks, multiple-choice questions (MCQ), yes/no questions (YORN), complex counting benchmarks, spatial reasoning, and advanced web search or browsing challenges.

For full details on dataset loaders, HF dataset MD5 registries, encrypted splits, and preparation scripts, see [Datasets](#4.2).

Sources: `evaluation_kit/dataset/image_base.py:1-76`, `evaluation_kit/dataset/hf_release.py:1-67`, `evaluation_kit/dataset/__init__.py:1-55`

---

## 4.3 Judges and Scoring

Scoring predictions relies on a hybrid architecture of programmatic matching utilities (exact match, regex extraction) and LLM-based evaluation protocols (such as HLE, Judge_RS, and Judge_VDR). The judge subsystem handles API client requests, response caching, pre-flight credential checks, and fallback logic when API keys are restricted or redacted.

For deeper coverage of judge protocols, API client management, and scoring modes, see [Judges and Scoring](#4.3).

Sources: `evaluation_kit/cli.py:150-178`, `tests/evaluation/test_eval_only.py:79-113`

---

## 4.4 Shared Helpers (smp/, utils/, eval_injection)

The evaluation layer leverages a suite of shared helper modules adapted from VLMEvalKit (`smp/`), general reporting utilities (`utils/reporting_utils.py`), execution state trackers, and agent evaluation injectors (`eval_injection.py`). These components handle file I/O, base64/image transformations, JSON serialization (`NumpyEncoder`), progress tracking, and trajectory-to-message reconstruction.

For specific implementation details regarding shared utilities, loggers, and tool injection mechanisms, see [Shared Helpers (smp/, utils/, eval_injection)](#4.4).

Sources: `evaluation_kit/runner.py:1-22`, `evaluation_kit/utils/eval_injection.py:1-33`

---

## Evaluation Kit Execution Flow

The following diagram bridges the natural language conceptual view of the evaluation pipeline to the concrete code entities invoked during benchmark execution.

```mermaid
graph TD
    EvalCLI["main() in evaluation_kit/cli.py"] --> LoadConfig["load_agent_config() / load_judge_config()"]
    LoadConfig --> BuildDataset["build_dataset() in evaluation_kit/dataset/__init__.py"]
    BuildDataset --> EnsureHF["ensure_hf_images() in evaluation_kit/dataset/hf_release.py"]
    LoadConfig --> RunInference["_make_committed_gen() in evaluation_kit/runner.py"]
    RunInference --> FileDB["claim_and_heartbeat() in evaluation_kit/utils/file_db.py"]
    RunInference --> Trajectory["build_trajectory_records() in evaluation_kit/utils/reporting_utils.py"]
    
    subgraph "Code Entity Space"
    EvalCLI
    LoadConfig
    BuildDataset
    EnsureHF
    RunInference
    FileDB
    Trajectory
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `evaluation_kit/cli.py:1-42`, `evaluation_kit/dataset/__init__.py:80-104`, `evaluation_kit/dataset/hf_release.py:117-132`, `evaluation_kit/runner.py:90-148`

---

