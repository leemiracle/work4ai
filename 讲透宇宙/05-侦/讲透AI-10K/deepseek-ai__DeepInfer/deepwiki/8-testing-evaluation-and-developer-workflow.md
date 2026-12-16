<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/DeepInfer · page 8 Testing, Evaluation and Developer Workflow · fetched 2026-11-19 -->

# Testing, Evaluation and Developer Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides an overview of the test suites, the evaluation harness (`eval/`), and the developer workflow/build tools for DeepInfer. 

For detailed information, see the child pages:
- [Test Suites and Correctness Guarantees](#8.1) — Covers `tests/` layout, batch-invariance and sampler determinism tests, offline inference PPL baselines, and the kernel conftest/pytest-in-source pattern.
- [Evaluation Harness (eval/)](#8.2) — Covers `eval/run_eval.py`, loaders/encoders, judge and scoring protocols, AIME/GPQA/HLE benchmarks, and `run.sh` scripts [eval/README.md:1-171]().
- [Build System and Contributing](#8.3) — Covers `setup.py`, Makefiles, build scripts, vendor submodules, stub generation, linters (`clang-format`, `pyproject.toml`), `CONTRIBUTING`, and `LICENSE` [CONTRIBUTING.md:1-50]().

---

## High-Level Overview

DeepInfer relies on an extensive testing framework and offline benchmark suite to guarantee accuracy, throughput, and cross-platform numerical stability across NVIDIA and Ascend backends [CONTRIBUTING.md:38-41]().

```mermaid
graph TD
    A["Developer Workflow"] --> B["Build & Setup: setup.py, build.sh"]
    A --> C["Lint & Format: clang-format [CONTRIBUTING.md:20](), pyproject.toml [CONTRIBUTING.md:11]()"]
    
    D["Test Suites (tests/)"] --> E["Batch Invariance: tests/models/test_batch_invariant.py"]
    D --> F["Sampler Correctness: tests/models/test_sampler.py"]
    D --> G["Vision-Language: tests/models/test_ve_batch_invariant.py"]
    
    H["Evaluation Harness (eval/)"] --> I["Generation: eval/run_eval.py"]
    H --> J["Scoring: eval/score.py (LLM / Rule Judges)"]
    H --> K["Benchmarks: AIME, HLE, GPQA"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [CONTRIBUTING.md:11-20, 38-41](), [tests/models/test_batch_invariant.py:1-7](), [tests/models/test_sampler.py:1-10](), [tests/models/test_ve_batch_invariant.py:1-14]() *

---

## 1. Test Suites and Correctness Guarantees

The `tests/` directory houses regression tests, correctness suites for TileLang kernels, and deterministic execution validators [CONTRIBUTING.md:29-31](). Key components include:
- **Batch-Invariance Testing:** Ensures that outputs remain bitwise identical when executed in large batched scenarios versus single-request runs [tests/models/test_batch_invariant.py:1-8]().
- **Sampler Determinism & KS Tests:** Uses randomized Probability Integral Transform (PIT) combined with Kolmogorov-Smirnov (KS) testing to verify that sampling multinomial outputs adhere strictly to data distributions [tests/models/test_sampler.py:1-10]().
- **Vision-Language Batch Invariance:** Validates ViT, downsampling, and alignment layers under mixed-shape and single-shape batching strategies [tests/models/test_ve_batch_invariant.py:1-14]().

For detailed test organization, see [Test Suites and Correctness Guarantees](#8.1).

Sources:
- [tests/models/test_batch_invariant.py:1-116]()
- [tests/models/test_sampler.py:1-197]()
- [tests/models/test_ve_batch_invariant.py:1-136]()

---

## 2. Evaluation Harness (`eval/`)

The evaluation framework in `eval/` provides offline evaluation pipelines for benchmark tasks such as AIME 2026, Humanities and Logic Evaluation (HLE), and GPQA Diamond [eval/README.md:1-18](). 

The evaluation pipeline is decoupled into two discrete stages:
1. **Generation (`run_eval.py`):** Submits batches to the engine and writes raw model outputs to `outputs/` [eval/README.md:6-9, 25]().
2. **Scoring (`score.py`):** Reads generated raw outputs and computes **Pass@1** using either rule-based grading or LLM judge services (`eval/common/judge.py`) [eval/README.md:8-11, 26, 160-164]().

```mermaid
graph LR
    subcode["Dataset JSONL (aime, hle, gpqa)"] --> gen["Generation: eval/run_eval.py"]
    gen --> raw["Raw Outputs: outputs/raw_rank*.jsonl"]
    raw --> score["Scoring: eval/score.py"]
    score --> judge["Judge Module: eval/common/judge.py"]
    judge --> metrics["Metrics Report (Pass@1, Pass@k)"]
```
*Sources: [eval/README.md:6-9, 25-26](), [eval/score.py:27-40](), [eval/common/judge.py:78-80]() *

For detailed dataset requirements, prompt templates, and scoring configuration, see [Evaluation Harness (eval/)](#8.2).

Sources:
- [eval/README.md:1-171]()
- [eval/score.py:1-163]()
- [eval/common/judge.py:1-116]()

---

## 3. Build System, Developer Tools and Contributing

DeepInfer builds as an in-tree extension utilizing standard python build setups and script wrappers [CONTRIBUTING.md:3-25](). 

- **Formatting and Code Style:** Code quality is maintained through `pyproject.toml` configuration [CONTRIBUTING.md:11](), Ruff check tools [CONTRIBUTING.md:14-15](), and `clang-format` scripts (`scripts/format_csrc.sh`) for C++ code under `csrc/` [CONTRIBUTING.md:20]().
- **Core Test Markers:** Lightweight pytest runs use `@pytest.mark.ci` and `@pytest.mark.ci_npu` markers to segregate target hardware testing [CONTRIBUTING.md:38-41]().

For build instructions, vendor submodules management, and contribution policies, see [Build System and Contributing](#8.3).

Sources:
- [CONTRIBUTING.md:1-50]()

---

