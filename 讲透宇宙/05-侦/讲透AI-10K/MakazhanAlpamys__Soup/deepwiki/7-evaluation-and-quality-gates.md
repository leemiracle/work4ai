<!-- source: DeepWiki mcp.deepwiki.com · repo MakazhanAlpamys/Soup · page 7 Evaluation and Quality Gates · fetched 2026-11-19 -->

# Evaluation and Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adapters-and-governance.md](docs/adapters-and-governance.md)
- [docs/commands.md](docs/commands.md)
- [docs/data.md](docs/data.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/peft-and-efficiency.md](docs/peft-and-efficiency.md)
- [docs/serving-and-export.md](docs/serving-and-export.md)
- [src/soup_cli/commands/ship.py](src/soup_cli/commands/ship.py)
- [src/soup_cli/data/_fixtures/gate/tool_call.jsonl](src/soup_cli/data/_fixtures/gate/tool_call.jsonl)
- [src/soup_cli/eval/gate.py](src/soup_cli/eval/gate.py)
- [src/soup_cli/eval/gate_suites.py](src/soup_cli/eval/gate_suites.py)
- [tests/test_eval_gate.py](tests/test_eval_gate.py)
- [tests/test_issue316_suites.py](tests/test_issue316_suites.py)
- [tests/test_part_a_wave1.py](tests/test_part_a_wave1.py)

</details>



The Soup evaluation subsystem provides a multi-layered verification framework to ensure model quality throughout the fine-tuning lifecycle. It transitions from **Pre-flight Decisions** (`soup advise`) to **In-process Gating** (`evals/gate.yaml`), and finally to **Post-training Diagnostics** (`soup diagnose`) and **Release Authorization** (`soup ship`).

The system is designed to be "local-first," requiring no external SaaS dependencies for core benchmarks, though it supports LLM-as-judge via local providers (Ollama) or hosted APIs.

## Subsystem Architecture

The evaluation logic bridges the gap between training performance (loss) and real-world capability (metrics).

### Evaluation Flow Diagram
This diagram illustrates how code entities handle the transition from training outputs to quality verdicts.

```mermaid
graph TD
    subgraph "Natural Language Space (Inputs/Outputs)"
        Data["JSONL Tasks / Prompts"]
        JudgePrompt["Judge Rubrics"]
    end

    subgraph "Code Entity Space (Soup Evaluation)"
        CLI_Eval["soup eval / soup ship"]
        
        subgraph "Logic Engines"
            GateRunner["soup_cli.eval.gate:run_gate"]
            ShipEngine["soup_cli.utils.ship_verdict:decide_ship"]
            JudgeEval["soup_cli.eval.judge:JudgeEvaluator"]
            Diag["soup_cli.utils.diagnose:FailureDetector"]
        end

        subgraph "Quality Gates"
            TaskWin["Leg 1: Task Accuracy"]
            ForgetGuard["Leg 2: Forgetting Guard"]
        end
    end

    Data --> CLI_Eval
    CLI_Eval --> GateRunner
    GateRunner --> JudgeEval
    JudgeEval --> JudgePrompt
    
    CLI_Eval --> ShipEngine
    ShipEngine --> TaskWin
    ShipEngine --> ForgetGuard
    
    CLI_Eval --> Diag
```
Sources: [src/soup_cli/eval/gate.py:97-103](), [src/soup_cli/commands/ship.py:12-30](), [src/soup_cli/utils/ship_verdict.py:56-69]()

---

## Core Components

### 1. Ship Verdict and Regression Gates
The `soup ship` command serves as the final release authority. It implements a "two-leg" verification process:
*   **Leg 1 (Task Win):** Validates that the model has improved on its specific fine-tuning target (e.g., higher accuracy or judge score).
*   **Leg 2 (General Guard):** Ensures no catastrophic forgetting has occurred using a bundled suite of seven offline benchmarks (e.g., `mini_mmlu`, `mini_safety`, `mini_arithmetic`).

The command returns exit code `0` for **SHIP** and `2` for **DON'T SHIP**, enabling direct integration into CI/CD pipelines.

For details, see [Ship Verdict and Regression Gates](#7.1).
Sources: [src/soup_cli/commands/ship.py:1-30](), [src/soup_cli/eval/gate_suites.py:74-76]()

### 2. Diagnostic Probes and Failure Modes
`soup diagnose` generates a comprehensive "Report Card" by running six specialized probes against the model:
*   **Forgetting:** Measures regression on general knowledge.
*   **Refusal:** Detects over-refusal or safety-alignment drift.
*   **Format:** Validates structured output (JSON, Markdown) adherence.
*   **Mode Collapse:** Checks for repetitive or degenerate generations.
*   **Memorization:** Uses canary secrets to detect training data leakage.
*   **Contamination:** Checks if evaluation targets were present in training data.

For details, see [Diagnostic Probes and Failure Modes](#7.2).
Sources: [docs/commands.md:62-62](), [docs/evaluation.md:27-63](), [docs/data.md:112-152]()

### 3. LLM-as-Judge and Online Evaluation
The `JudgeEvaluator` class enables automated scoring of open-ended responses. It supports:
*   **Pointwise Scoring:** Rating a single response against a rubric.
*   **Pairwise Scoring:** Arena-style A/B testing between two models.
*   **Swap-Debiasing:** Running comparisons in both (A,B) and (B,A) order to eliminate positional bias.
*   **Pre-flight Advice:** The `soup advise` engine uses heuristics to recommend whether a user should use RAG, Prompt Engineering, or SFT before any GPU time is spent.

For details, see [LLM-as-Judge and Online Evaluation](#7.3).
Sources: [src/soup_cli/eval/gate.py:169-207](), [docs/evaluation.md:66-105](), [tests/test_part_a_wave1.py:28-70]()

---

## Evaluation Data Flow

The following diagram maps the CLI commands to the underlying Python classes and the data artifacts they produce.

```mermaid
graph LR
    subgraph "CLI Entrypoints"
        S_SHIP["soup ship"]
        S_DIAG["soup diagnose"]
        S_EVAL["soup eval"]
    end

    subgraph "Processing Classes"
        direction TB
        SV["ShipVerdict"]
        FR["FailureReport"]
        GE["GateTaskResult"]
    end

    subgraph "Artifacts"
        V_JSON["verdict.json"]
        SVG["diagnostic_badge.svg"]
        REG["RegistryStore"]
    end

    S_SHIP --> SV
    S_DIAG --> FR
    S_EVAL --> GE

    SV --> V_JSON
    FR --> SVG
    GE --> REG
```
Sources: [src/soup_cli/commands/ship.py:5-10](), [src/soup_cli/eval/gate.py:23-38](), [docs/evaluation.md:47-61]()

## Key Files
| File Path | Role |
|-----------|------|
| `src/soup_cli/commands/ship.py` | Implementation of the `soup ship` CLI and exit code logic. |
| `src/soup_cli/eval/gate.py` | Core logic for running gated evaluation tasks during training. |
| `src/soup_cli/eval/gate_suites.py` | Registry of bundled, offline benchmarks for regression testing. |
| `src/soup_cli/utils/ship_verdict.py` | The decision engine that fuses task wins and forgetting guards. |
| `src/soup_cli/eval/judge.py` | Integration with LLM providers for judge-based scoring. |

---

