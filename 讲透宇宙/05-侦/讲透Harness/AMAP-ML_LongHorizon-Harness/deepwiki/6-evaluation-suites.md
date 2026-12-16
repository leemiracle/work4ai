<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/LongHorizon-Harness · page 6 Evaluation Suites · fetched 2026-11-13 -->

# Evaluation Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [eval/OSWorldv2-harness/.gitignore](eval/OSWorldv2-harness/.gitignore)

</details>



The `eval/` directory contains specialized benchmark evaluation harnesses designed to measure the performance of long-horizon agents. These suites leverage the core `lh-harness` orchestration to execute complex tasks across desktop and terminal environments.

The project provides two primary evaluation suites: **WeaveBench-harness** and **OSWorldv2-harness**. Both suites utilize a shared compatibility package, `cua-harness`, which provides a unified interface for agent interaction and environment management during benchmark runs.

### Directory Structure

```mermaid
graph TD
    "eval/" --> "WeaveBench-harness/"
    "eval/" --> "OSWorldv2-harness/"
    "eval/" --> "cua-harness/"
    
    subgraph "Benchmark Suites"
        "WeaveBench-harness/"
        "OSWorldv2-harness/"
    end
    
    subgraph "Shared Utilities"
        "cua-harness/"
    end
    
    "WeaveBench-harness/" -.-> "uses" .-> "cua-harness/"
    "OSWorldv2-harness/" -.-> "uses" .-> "cua-harness/"
```
**Sources:** [README.md:152-160](), [README.zh-CN.md:152-160]()

---

### WeaveBench Harness

The **WeaveBench-harness** is used to evaluate agents on the WeaveBench benchmark, which consists of 114 long-horizon hybrid tasks [README.md:154-155](). These tasks span 8 distinct domains, including Web Frontend, Data Analysis, and Operations [README.md:105-115]().

Key features include:
*   **Hybrid Workflows:** Tasks require seamless switching between GUI (browser/desktop) and CLI (terminal) operations.
*   **Agent-as-Judge Scoring:** Utilizes automated evaluation logic to determine task success.
*   **Reproduction Scripts:** Includes specialized scripts for both smoke tests and full benchmark runs.
*   **Environment Requirements:** Requires a robust setup including KVM, Docker, QEMU, and Node.js for full environment emulation.

For details, see [WeaveBench Harness](#6.1).

**Sources:** [README.md:105-115](), [README.md:154-155]()

---

### OSWorld-V2 Harness

The **OSWorldv2-harness** integrates the pinned `osworld-v2-2026.06.24` release, featuring 108 tasks focused on desktop operating system interactions [README.md:156-157](). It uses a hybrid runner (`osworld_v2_hybrid`) to coordinate between the benchmark's requirements and the `lh-harness` orchestration loop.

Key features include:
*   **Flexible Infrastructure:** Supports multiple VM providers including Docker (with KVM), VMware, and AWS.
*   **Task Class System:** Organizes benchmarks into structured classes for consistent execution and measurement.
*   **Analysis Skills:** Provides specialized `.claude` and `.codex` skills for automated task analysis and trajectory auditing.
*   **Service Integration:** Includes support for GitLab-backed tasks and mocked web environments to simulate real-world service dependencies.

For details, see [OSWorld-V2 Harness](#6.2).

**Sources:** [README.md:156-157](), [eval/OSWorldv2-harness/.gitignore:40-46]()

---

### Performance Overview

The following table summarizes the performance gains achieved by applying the LongHorizon-Harness orchestration to standard agent backends (e.g., Claude Code with Qwen 3.7-Plus) across these suites.

| Benchmark | Metric | Baseline (Agent Only) | **With LH-Harness** | Improvement |
| :--- | :--- | :---: | :---: | :---: |
| **WeaveBench** | Pass Rate | 51.8% | **80.7%** | **+28.9%** |
| **OSWorld 2.0** | Binary Success | 2.8% | **8.3%** | **3.0x** |
| **Terminal-Bench 2.1** | Success Rate | 69.7% | **77.2%** | **+7.5%** |

**Sources:** [README.md:152-160](), [README.zh-CN.md:125-143]()

---

