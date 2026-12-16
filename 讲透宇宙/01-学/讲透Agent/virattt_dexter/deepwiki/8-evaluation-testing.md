<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/dexter · page 8 Evaluation & Testing · fetched 2026-11-13 -->

# Evaluation & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [scripts/release.sh](scripts/release.sh)
- [src/controllers/agent-runner.test.ts](src/controllers/agent-runner.test.ts)
- [src/evals/run.ts](src/evals/run.ts)
- [src/utils/config.ts](src/utils/config.ts)

</details>



This document describes Dexter's evaluation framework for testing agent performance against a curated dataset of financial research tasks. The evaluation system uses an LLM-as-judge approach to score answer correctness and provides real-time progress tracking through a terminal UI. Results are logged to LangSmith for experiment tracking and long-term analysis.

For information about running the agent itself, see [Running Dexter](#2.3). For details on the agent's execution flow during evaluation, see [Agent Execution Flow](#3.2).

## Overview

The evaluation framework validates that Dexter can correctly answer financial research questions by:

1.  Loading questions and expected answers from a CSV dataset [src/evals/run.ts:220-222]().
2.  Running the `Agent` on each question independently [src/evals/run.ts:143-154]().
3.  Using an LLM (`gpt-5.5`) as a judge to score answer correctness [src/evals/run.ts:157-169]().
4.  Displaying real-time progress in a terminal UI using `pi-tui` [src/evals/run.ts:10-19]().
5.  Logging all runs to LangSmith for tracking and analysis [src/evals/run.ts:11-12]().

The system supports running on the full dataset or random samples for faster iteration during development [src/evals/run.ts:4-7]().

**Key Components:**
*   **Dataset**: CSV file containing questions and expected answers [src/evals/run.ts:220-222]().
*   **Target Function**: Wraps the `Agent` for evaluation, setting a standard model (`gpt-5.5`) and iteration limit [src/evals/run.ts:143-154]().
*   **Correctness Evaluator**: LLM-as-judge that scores answers using structured output via `zod` and `withStructuredOutput` [src/evals/run.ts:160-211]().
*   **Evaluation Runner**: `AsyncGenerator` that orchestrates execution and emits `EvalProgressEvent` [src/evals/run.ts:217-332]().
*   **Terminal UI**: Real-time progress visualization with `EvalApp` [src/evals/run.ts:19]().

Sources: [src/evals/run.ts:1-211](), [AGENTS.md:21-34]()

## Evaluation Architecture

The evaluation system follows an event-driven architecture where the runner emits progress events consumed by the UI components.

### System Flow Diagram

```mermaid
graph TB
    subgraph "Natural Language Space"
        Question["User Question (CSV)"]
        Expected["Expected Answer (CSV)"]
    end

    subgraph "Code Entity Space"
        CLI["src/evals/run.ts"]
        Runner["createEvaluationRunner()"]
        Target["target()"]
        AgentClass["Agent (src/agent/agent.ts)"]
        Evaluator["correctnessEvaluator()"]
        JudgeLLM["ChatOpenAI (gpt-5.5)"]
        UI["EvalApp (src/evals/components/index.js)"]
    end

    CLI --> Runner
    Runner --> Target
    Target --> AgentClass
    Runner --> Evaluator
    Evaluator --> JudgeLLM
    Runner --> UI
    
    Question -.-> Runner
    Expected -.-> Evaluator
```

Sources: [src/evals/run.ts:143-211](), [src/evals/run.ts:18-19]()

### Event Flow Diagram

```mermaid
sequenceDiagram
    participant CLI as "src/evals/run.ts"
    participant Runner as "createEvaluationRunner"
    participant UI as "EvalApp"
    participant Agent as "Agent.ts"
    participant Judge as "correctnessEvaluator"

    CLI->>Runner: Start evaluation
    Runner->>UI: yield { type: "init" }
    
    loop For each Example
        Runner->>Agent: agent.run(question)
        Agent-->>Runner: yield event.answer
        Runner->>Judge: invoke(prompt)
        Judge-->>Runner: return { score, comment }
        Runner->>UI: yield { type: "question_end" }
    end
    
    Runner->>UI: yield { type: "complete" }
```

Sources: [src/evals/run.ts:143-211](), [src/evals/run.ts:217-332]()

## Child Pages

For detailed documentation on specific parts of the evaluation suite, see the following child pages:

### [Evaluation Framework](#8.1)
Details the architecture of the evaluation system, the `createEvaluationRunner` generator, and how it orchestrates the lifecycle of an evaluation session from dataset loading to completion.
*   **Key File**: [src/evals/run.ts:217-332]()

### [LLM-as-Judge](#8.2)
Explains the implementation of the `correctnessEvaluator`. It describes the comparison prompt used to evaluate the `Actual Answer` against the `Expected Answer` and the `EvaluatorOutputSchema` used for structured scoring via `gpt-5.5`.
*   **Key File**: [src/evals/run.ts:157-211]()

### [Dataset Format](#8.3)
Covers the structure of the CSV dataset and the custom `parseCSV` and `parseRow` logic [src/evals/run.ts:34-124]() that handles multi-line quoted fields required for financial data.
*   **Key File**: [src/evals/run.ts:34-124]()

### [Running Evaluations](#8.4)
Provides a guide on using the CLI to trigger evaluations. Includes details on the `--sample` flag for random subset testing [src/evals/run.ts:4-7]() and how to interpret the terminal output.
*   **Key File**: [src/evals/run.ts:1-7]()

### [LangSmith Integration](#8.5)
Describes how Dexter uses the `langsmith` client to log evaluation results, create datasets, and track experiments for longitudinal performance analysis.
*   **Key File**: [src/evals/run.ts:11-12]()

Sources: [src/evals/run.ts:1-211](), [AGENTS.md:80-86]()

---

