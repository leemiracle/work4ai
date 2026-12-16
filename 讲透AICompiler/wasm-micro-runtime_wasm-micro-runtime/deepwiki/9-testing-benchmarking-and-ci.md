<!-- source: DeepWiki mcp.deepwiki.com · repo wasm-micro-runtime/wasm-micro-runtime · page 9 Testing, Benchmarking and CI · fetched 2026-11-17 -->

# Testing, Benchmarking and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/wamr-test-suites/spec-test-script/all.py](tests/wamr-test-suites/spec-test-script/all.py)
- [tests/wamr-test-suites/spec-test-script/runtest.py](tests/wamr-test-suites/spec-test-script/runtest.py)
- [tests/wamr-test-suites/test_wamr.sh](tests/wamr-test-suites/test_wamr.sh)

</details>



The validation infrastructure of WAMR encompasses automated correctness validation across official WebAssembly specification test suites, platform-specific unit testing, fuzzing harnesses, performance benchmarking suites, and comprehensive GitHub Actions continuous integration (CI) pipelines. This page provides a high-level overview of these testing methodologies and links to detailed child pages for specific components.

---

## Spec Test Suites and `test_wamr.sh`

The core correctness verification of WAMR relies on executing the official WebAssembly specification test suites, standalone tests, WASI compliance tests, and regression cases across multiple execution modes (classic interpreter, fast interpreter, AOT, JIT, and multi-tier JIT) and hardware targets [tests/wamr-test-suites/test_wamr.sh:1-55](). Orchestration is driven by shell scripts and Python runners such as `tests/wamr-test-suites/test_wamr.sh` and `tests/wamr-test-suites/spec-test-script/all.py` [tests/wamr-test-suites/spec-test-script/all.py:1-70]().

```mermaid
graph TD
    A["test_wamr.sh"] --> B["all.py"]
    B --> C["runtest.py"]
    C --> D["iwasm"]
    C --> E["wamrc"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Orchestration pipeline from test driver script to runtime execution.*

For details, see [Spec Test Suites and test_wamr.sh](#9.1).

**Sources:** `tests/wamr-test-suites/test_wamr.sh`, `tests/wamr-test-suites/spec-test-script/all.py`, `tests/wamr-test-suites/spec-test-script/runtest.py`

---

## Unit Tests and Fuzzing

Component-level verification uses Google Test (`gtest`) frameworks located under the `tests/unit` directory. These tests target isolated subsystems such as the loader, memory allocators, core execution primitives, and atomic operations. Additionally, fuzzing harnesses integrated with sanitizers (such as AddressSanitizer, UndefinedBehaviorSanitizer, and ThreadSanitizer) continuously stress-test parser boundaries, loading logic, and interpreter states.

For details, see [Unit Tests and Fuzzing](#9.2).

**Sources:** `tests/wamr-test-suites/test_wamr.sh`

---

## Benchmarks and Performance Tuning

To track performance regressions and optimize execution overhead, WAMR maintains benchmarking suites under `tests/benchmarks`. These suites evaluate compute-heavy workloads, memory footprint, startup latency, and throughput across interpreter and AOT modes. Profile-Guided Optimization (PGO) scripts and documentation guide developers in tuning performance and memory limits for resource-constrained embedded systems.

For details, see [Benchmarks and Performance Tuning](#9.3).

**Sources:** `tests/wamr-test-suites/test_wamr.sh`

---

## GitHub Actions CI Pipelines

Automated gatekeeping and validation are enforced through GitHub Actions workflows located in `.github/workflows`. These pipelines handle pull request gate checks, cross-platform compilation matrices (Linux, macOS, Windows, RTOS targets), security analysis via CodeQL, supply chain verification, release packaging, and automated style/coding guideline checks.

```mermaid
graph TD
    GH["GitHub Actions Trigger"] --> CI1["Gate Workflow"]
    GH --> CI2["Platform Compilation Workflows"]
    GH --> CI3["CodeQL & Security Scans"]
    GH --> CI4["Release Workflows"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Overview of GitHub Actions CI pipelines.*

For details, see [GitHub Actions CI Pipelines](#9.4).

**Sources:** `tests/wamr-test-suites/test_wamr.sh`

---

