<!-- source: DeepWiki mcp.deepwiki.com · repo HexHive/retrowrite · page 7 CI/CD and Integration Benchmarking · fetched 2026-11-16 -->

# CI/CD and Integration Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/action.yml](.github/workflows/action.yml)
- [integration/git_hooks/action.yml](integration/git_hooks/action.yml)
- [integration/rewrite_all.sh](integration/rewrite_all.sh)
- [integration/run_test.py](integration/run_test.py)
- [integration/runner.sh](integration/runner.sh)

</details>



This section provides an overview of the continuous integration (CI) infrastructure and the performance benchmarking pipeline used to validate RetroWrite. The system is designed to automatically verify correctness and performance impact on a regular basis, specifically targeting AArch64 performance using the SPEC CPU 2017 suite.

## Continuous Integration Overview

RetroWrite utilizes GitHub Actions to manage its CI lifecycle. Unlike standard cloud-based runners, the project employs a `self-hosted` runner `[.github/workflows/action.yml:12-12]()` to accommodate the heavy resource requirements and long execution times associated with binary rewriting and benchmarking.

The CI workflow is configured with an exceptionally high timeout of 100 hours `[.github/workflows/action.yml:13-13]()` to ensure that full SPEC benchmark suites can complete. The primary entry point for the automation is `integration/runner.sh`, which is triggered on every push `[.github/workflows/action.yml:23-23]()`.

### Commit Gating
To prevent every minor commit from triggering a multi-day benchmarking run, the pipeline uses a gating mechanism based on commit messages. The runner checks for the keyword **"Experiment"** in the latest commit message; if absent, the benchmarking script exits early `[integration/runner.sh:27-27]()`.

For details on the CI configuration and git hooks, see [GitHub Actions CI Workflow](#7.1).

## SPEC CPU 2017 Benchmarking Pipeline

The benchmarking pipeline is a multi-stage process that automates the transformation of original binaries into instrumented versions, executes them within the SPEC environment, and visualizes the results.

### Pipeline Flow
The orchestration logic resides in `integration/runner.sh`, which performs the following high-level steps:
1.  **Environment Setup**: Installs system dependencies (e.g., `capstone`, `pyelftools`, `matplotlib`) and locates the SPEC installation via the `BENCHDIR` environment variable `[integration/runner.sh:24-35]()`.
2.  **Batch Rewriting**: Invokes `rewrite_all.sh` to apply specific instrumentation passes (e.g., ASan, counters) to a set of pre-compiled binaries `[integration/runner.sh:51-52]()`.
3.  **SPEC Integration**: Uses `run_test.py` to map rewritten binaries to their corresponding SPEC benchmark folders and generate the `runcpu` execution command `[integration/runner.sh:56-57]()`.
4.  **Execution**: Runs the benchmarks and collects performance data `[integration/runner.sh:60-68]()`.
5.  **Visualization**: Processes the raw SPEC results using `analyze_spec_results.py` to generate PDF plots comparing the rewritten binaries against baselines `[integration/runner.sh:71-74]()`.

### Notification System
The pipeline includes an optional Telegram notification feature. If bot keys are present in `~/.telegram_botkey`, the runner sends a message and the resulting performance plot directly to the developer upon completion `[integration/runner.sh:82-90]()`.

For detailed coverage of the benchmarking scripts and data formats, see [SPEC CPU 2017 Benchmarking Pipeline](#7.2).

## System Architecture: CI & Benchmarking

The following diagram illustrates the relationship between the GitHub Actions workflow, the integration scripts, and the external SPEC CPU 2017 environment.

### CI/CD Orchestration Flow
"
```mermaid
graph TD
    subgraph "GitHub Actions Space"
        A[".github/workflows/action.yml"] -- "triggers" --> B["integration/runner.sh"]
    end

    subgraph "Local Execution Space (Self-Hosted)"
        B -- "calls" --> C["integration/rewrite_all.sh"]
        B -- "calls" --> D["integration/run_test.py"]
        B -- "calls" --> E["integration/analyze_spec_results.py"]
        
        C -- "executes" --> F["retrowrite CLI"]
        D -- "populates" --> G["SPEC BENCHDIR"]
    end

    subgraph "External Entities"
        G -- "executes" --> H["runcpu (SPEC 2017)"]
        H -- "outputs" --> I["result/*.txt"]
        I -- "consumed by" --> E
        B -- "notifies" --> J["Telegram API"]
    end
```
"
**Sources:** `[.github/workflows/action.yml:23-23]()`, `[integration/runner.sh:52-74]()`, `[integration/run_test.py:11-12]()`.

### Binary Transformation Pipeline
The following diagram bridges the high-level runner logic to the specific code entities responsible for binary preparation and mapping.

"
```mermaid
graph LR
    subgraph "rewrite_all.sh [Logic]"
        RA1["Loop ~/bins"]
        RA2["Apply --asan"]
        RA3["Apply -m counter"]
    end

    subgraph "run_test.py [Code Entities]"
        RT1["tests {dict}"]
        RT2["hashlib.md5"]
        RT3["PATH_TESTS"]
    end

    RA1 --> RA2
    RA1 --> RA3
    RA2 -- "Rewritten Binaries" --> RT1
    RA3 -- "Rewritten Binaries" --> RT1
    
    RT1 -- "maps to" --> RT3
    RT2 -- "verifies" --> RT3
```
"
**Sources:** `[integration/rewrite_all.sh:11-52]()`, `[integration/run_test.py:14-48]()`, `[integration/run_test.py:98-103]()`.

## Data and Artifacts
The pipeline produces several artifacts during execution:
| Artifact | Source / Location | Description |
| :--- | :--- | :--- |
| **Rewritten Binaries** | `bins_rw/` | Binaries processed by `retrowrite` during the CI run `[integration/rewrite_all.sh:9-9]()`. |
| **Execution Logs** | `$WORKDIR/log` | Standard output and error from the benchmarking process `[integration/runner.sh:39-39]()`. |
| **Performance Plots** | `plots/out.pdf` | Generated comparison graphs (e.g., Baseline vs. bASAN) `[integration/runner.sh:74-74]()`. |
| **SPEC Results** | `plots/bASAN.txt` | Aggregated raw text results from SPEC `runcpu` `[integration/runner.sh:68-68]()`. |

**Sources:** `[integration/runner.sh:1-101]()`, `[integration/rewrite_all.sh:1-53]()`.

---

