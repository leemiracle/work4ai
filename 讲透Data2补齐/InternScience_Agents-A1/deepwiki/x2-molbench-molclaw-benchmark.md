<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/Agents-A1 · extra page MolBench / MolClaw Benchmark · fetched 2026-11-22 -->

# MolBench / MolClaw Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Tools/README.md](evaluation/Tools/README.md)

</details>



This page documents the **MolBench / MolClaw** benchmark suite within the Agents-A1 evaluation framework. MolBench is designed to evaluate LLM agents on molecular screening, property prediction, and optimization tasks, utilizing both direct baseline runners and agentic workflows (e.g., Claude Code).

## Overview

The MolBench implementation in this repository provides a code-first evaluation harness for molecular science tasks. It supports multiple evaluation configurations, including the **ChemCoTBench** oracle-based evaluation and the **MolClaw** molecular screening tasks.

### Key Capabilities
- **Molecular Screening (MS):** Evaluating the model's ability to identify molecules with specific properties.
- **Direct Baseline Runner:** A lightweight inference loop for OpenAI-compatible endpoints.
- **Claude Code Agent Runner:** Integration for long-horizon agentic task execution using the Claude CLI.
- **Property Prediction:** Benchmarking accuracy in predicting chemical behaviors based on molecular structures.

[evaluation/Tools/README.md:155-157]()

---

## System Architecture

The benchmark operates through a wrapper script that orchestrates environment variables, configuration files, and the underlying Python evaluation logic.

### Data Flow Diagram

The following diagram illustrates the flow from configuration to result generation.

**MolBench Execution Flow**
```mermaid
graph TD
    subgraph "Configuration Space"
        CONFIG["baseline_molbench-ms-2.yaml"]
        ENV["Environment Variables<br/>(MODEL, OPENAI_API_KEY)"]
    end

    subgraph "Code Entity Space"
        WRAPPER["run_molbench.sh"]
        RUNNER["molbench/eval/direct_baseline.py"]
        CLAUDE_RUNNER["molbench/eval/claude_agent_runner.py"]
        ORACLE["ChemCoTBench Oracle"]
    end

    subgraph "Output Space"
        RESULTS["molbench/results/agent_prediction/"]
    end

    ENV --> WRAPPER
    CONFIG --> WRAPPER
    WRAPPER --> RUNNER
    WRAPPER --> CLAUDE_RUNNER
    RUNNER --> RESULTS
    CLAUDE_RUNNER --> RESULTS
    ORACLE -.->|Optional Artifact| RUNNER
```
**Sources:** [evaluation/Tools/README.md:181-199](), [evaluation/Tools/README.md:15-15]()

---

## Implementation Details

### 1. Direct Baseline Runner
The direct baseline runner is a lightweight script designed for rapid testing against OpenAI-compatible APIs. It processes molecular tasks defined in YAML configuration files.

- **Entrypoint:** `run_molbench.sh`
- **Primary Dependencies:** `rdkit`, `scikit-learn`, `networkx`, `pandas`.
- **Inference Logic:** It utilizes a standard request loop to prompt the model for molecular properties or screening decisions and compares them against ground truth data.

[evaluation/Tools/README.md:166-171]()

### 2. ChemCoTBench Oracle Requirements
A significant component of the MolBench suite is the **ChemCoTBench** (Chemical Chain-of-Thought Benchmark). This specific evaluation requires external oracle artifacts that are not bundled in the main repository due to size.

- **Artifact Path:** `molbench/molbench/eval/ChemCoTBench/baseline_and_eval/oracle/`
- **Format:** Pickle (`.pkl`) files.
- **Requirement:** If these files are missing, the evaluator will trigger an explicit setup error during execution.

[evaluation/Tools/README.md:27-30](), [evaluation/Tools/README.md:194-197]()

### 3. Claude Code Agent Runner
For tasks requiring agentic tool use (such as searching chemical databases or executing code snippets for molecular analysis), the benchmark integrates with the Claude CLI.

- **Mechanism:** The runner launches the `claude` binary to solve complex molecular optimization problems.
- **Environment:** Requires `ANTHROPIC_AUTH_TOKEN` and optionally `ANTHROPIC_BASE_URL` if using a proxy.

[evaluation/Tools/README.md:55-56](), [evaluation/Tools/README.md:133-139]()

---

## Configuration and Execution

### Configuration Files
Benchmarks are driven by YAML files located in `molbench/config/`. These files define the task subset (e.g., MS-1, MS-2) and the parameters for evaluation.

| Configuration File | Task Type |
| :--- | :--- |
| `baseline_molbench-ms-1.yaml` | Molecular Screening Subset 1 |
| `baseline_molbench-ms-2.yaml` | Molecular Screening Subset 2 |

[evaluation/Tools/README.md:191-191]()

### Execution Commands
The `run_molbench.sh` script serves as the primary interface.

**Standard Baseline Run:**
```bash
export MODEL=Agents-A1
export OPENAI_API_KEY=<YOUR_API_KEY>
../scripts/run_molbench.sh
```
[evaluation/Tools/README.md:181-186]()

**Custom Configuration Run:**
```bash
MOLBENCH_CONFIG=config/baseline_molbench-ms-2.yaml ../scripts/run_molbench.sh
```
[evaluation/Tools/README.md:190-191]()

---

## Component Interaction Map

This diagram bridges the Natural Language concepts of "Molecular Screening" to the specific code entities used in the benchmark.

**Natural Language to Code Mapping**
```mermaid
classDiagram
    class "Molecular Screening" {
        +Task: MS-1 / MS-2
        +Library: RDKit
    }
    class "Direct Runner" {
        +File: direct_baseline.py
        +Input: YAML Config
    }
    class "Agentic Runner" {
        +File: claude_agent_runner.py
        +Binary: claude_bin
    }
    class "Evaluator" {
        +Oracle: ChemCoTBench
        +Output: agent_prediction/
    }

    "Molecular Screening" --> "Direct Runner" : uses
    "Molecular Screening" --> "Agentic Runner" : uses
    "Direct Runner" --> "Evaluator" : feeds
    "Agentic Runner" --> "Evaluator" : feeds
```
**Sources:** [evaluation/Tools/README.md:155-164](), [evaluation/Tools/README.md:194-199]()

## Directory Structure Summary

| Path | Description |
| :--- | :--- |
| `molbench/` | Root directory for MolBench evaluation code. |
| `molbench/config/` | YAML configuration files for different benchmark tasks. |
| `molbench/results/` | Target directory for inference outputs (ignored by git). |
| `molbench/molbench/eval/` | Core evaluation logic and ChemCoTBench oracle directory. |

[evaluation/Tools/README.md:15-15](), [evaluation/Tools/README.md:198-199]()

---

