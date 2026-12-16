<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · page 6 Benchmarks and Evaluation · fetched 2026-11-24 -->

# Benchmarks and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [timesfm3-usage/benchmarks/README.md](timesfm3-usage/benchmarks/README.md)

</details>



The `timesfm3-usage/` directory provides the official benchmarking suite, runner scripts, evaluation notebooks, and reproducible test cases for validating TimesFM 3.0 performance across prominent zero-shot time series forecasting benchmarks [timesfm3-usage/benchmarks/README.md:1-7](). 

This page serves as a high-level overview of the evaluation infrastructure, result storage, demo notebooks, and test suites. For deeper technical specifications, see the child pages:
- [Benchmark Runners and Results](#6.1)
- [Test Suite](#6.2)

---

## Evaluation Suite Overview

TimesFM 3.0 evaluates zero-shot generalization across diverse forecasting tasks using structured runner scripts and interactive notebooks [timesfm3-usage/benchmarks/README.md:1-7](). The evaluation suite is organized around three primary benchmark suites:
1. **FEV-Bench**: AutoGluon FEV-Bench (100 tasks) located in `timesfm3-usage/benchmarks/fev_bench/` [timesfm3-usage/benchmarks/README.md:1-5]().
2. **TIME Benchmark**: ICML TIME Benchmark (98 tasks) located in `timesfm3-usage/benchmarks/time_bench/` [timesfm3-usage/benchmarks/README.md:1-6]().
3. **GIFT-Eval**: Salesforce GIFT-Eval located in `timesfm3-usage/benchmarks/gift_eval/` [timesfm3-usage/benchmarks/README.md:1-7]().

```mermaid
graph TD
    ParentPage["BenchmarksAndEvaluation"] --> Child1["BenchmarkRunnersAndResults (6.1)"]
    ParentPage --> Child2["TestSuite (6.2)"]
    ParentPage --> Notebooks["promotion_and_synthetic_parity_demo.ipynb"]
    Notebooks --> Eval["TimesFM3Evaluator"]
    Child1 --> FEV["run_fev_bench.py"]
    Child1 --> TIME["run_time_bench.py"]
    Child1 --> GIFT["evaluate_all_gift.py"]
    Child1 --> CSV["fev_bench_results.csv / all_results.csv"]

    style ParentPage fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `timesfm3-usage/benchmarks/README.md:1-8`, `timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:1-44`*

---

## Benchmark Runners and Results Summary

Benchmark runners systematically execute evaluation tasks, serialize error metrics into CSV files (such as `fev_bench_results.csv` and `all_results.csv`), and configure `TimesFM3Evaluator` with task-locked defaults, univariate unrolling, and covariate subsampling.

For complete details on execution scripts, command-line arguments, result schemas, and evaluator settings, see [Benchmark Runners and Results](#6.1).

```mermaid
graph LR
    User["UserOrCIScript"] --> |"Executes"| Runner["run_fev_bench.py / run_time_bench.py / evaluate_all_gift.py"]
    Runner --> |"Configures"| Evaluator["TimesFM3Evaluator"]
    Evaluator --> |"Infers"| Model["TimesFM3Forecaster"]
    Model --> |"Writes"| Storage["ResultCSVs: fev_bench_results.csv / all_results.csv"]

    style Runner fill:#fff,stroke:#333,stroke-width:1px
    style Evaluator fill:#fff,stroke:#333,stroke-width:1px
```
*Sources: `timesfm3-usage/benchmarks/README.md:1-8`*

---

## Test Suite Summary

The repository maintains an extensive test suite verifying mathematical correctness, tensor shapes, gradient propagation, and numerical invariants across both TimesFM 2.5 and TimesFM 3.0 packages. This includes root-level `tests/` utilities and in-package `src/timesfm3` component tests.

For details on individual test files, unit test execution instructions, and test assertions, see [Test Suite](#6.2).

*Sources: `timesfm3-usage/benchmarks/README.md:1-8`*

---

## Interactive Demo Notebooks

Interactive notebooks under `timesfm3-usage/notebooks/` provide end-to-end demonstrations of zero-shot inference, dynamic past-future covariate handling, and long-horizon synthetic evaluation [timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:1-15]().

For instance, `promotion_and_synthetic_parity_demo.ipynb` demonstrates:
- Instantiating `TimesFM3Forecaster.from_pretrained("google/timesfm-3.0-pytorch")` [timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:35-67]().
- Running zero-shot forecasting with context length 2048 and horizon 512 using binary promotion past-future covariates [timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:73-132]().
- Evaluating long-horizon rolling patch autoregressive decoding across sine waves and linear trends [timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:179-190]().

*Sources: `timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:1-190`*

---

