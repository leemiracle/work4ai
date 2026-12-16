<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-AgentWorld · page 2 AgentWorldBench Evaluation Framework · fetched 2026-11-18 -->

# AgentWorldBench Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/bench_overview.png](assets/bench_overview.png)
- [assets/bench_results_bar.png](assets/bench_results_bar.png)
- [eval/eval.py](eval/eval.py)

</details>



**AgentWorldBench** is a comprehensive evaluation benchmark designed to measure the simulation fidelity of Native Language World Models across seven diverse interaction domains. Unlike standard agent benchmarks that evaluate task completion, AgentWorldBench focuses on the model's ability to accurately predict the next state of an environment given an agent's action [README.md:48-56]().

## Evaluation Dimensions

The framework utilizes a five-dimensional rubric to assess simulation quality. Each dimension is scored on a 1–5 scale by an LLM judge and then normalized to a 0–100 scale for reporting [README.md:59-63]().

| Dimension | Description |
| :--- | :--- |
| **Format** | Adherence to domain-specific syntax (e.g., JSON schemas for MCP, terminal control codes). |
| **Factuality** | Accuracy of information provided, especially in knowledge-intensive domains like Search. |
| **Consistency** | Internal logic and state tracking across multi-turn interactions. |
| **Realism** | How closely the simulation mimics the nuances of real-world systems (e.g., UI latency, file system behaviors). |
| **Quality** | The overall helpfulness and clarity of the simulated observation. |

> For details on how these dimensions are defined per domain, see [Judge System Prompts and Evaluation Rubrics](#3.2).

## Evaluation Workflow

The evaluation process is a three-step pipeline managed by the `eval.py` script [eval/eval.py:9-25]().

```mermaid
graph TD
    subgraph "Phase 1: Inference"
        A["Input Data (*_test.jsonl)"] --> B["eval.py infer"]
        B --> C["predictions.jsonl"]
    end

    subgraph "Phase 2: Judging"
        C --> D["eval.py judge"]
        E["Judge System Prompts"] --> D
        D --> F["judged.jsonl"]
    end

    subgraph "Phase 3: Scoring"
        F --> G["eval.py score"]
        G --> H["Final Metrics (JSON/Console)"]
    end

    style B stroke-width:2px
    style D stroke-width:2px
    style G stroke-width:2px
```
**Sources:** [eval/eval.py:9-25](), [eval/eval.py:78-119](), [eval/eval.py:169-212]()

### 1. Inference (`infer`)
The world model (e.g., `Qwen-AgentWorld-35B-A3B`) is prompted with a system string and a user action. It generates a "predicted observation" wrapped in domain-specific tags (e.g., `<predicted_observation>`) [eval/eval.py:78-119]().
*   **Key Logic:** `run_inference` [eval/eval.py:78-119]().

### 2. Judge (`judge`)
An LLM judge (typically a frontier model like GPT-4o) compares the predicted observation against the "Ground Truth" (real-world execution output). The judge uses a domain-specific `judge_system_prompt.txt` to assign scores across the five dimensions [eval/eval.py:169-212]().
*   **Key Logic:** `run_judge` [eval/eval.py:169-212]() and `build_judge_messages` [eval/eval.py:124-166]().

### 3. Score (`score`)
The final step aggregates the individual scores from the `judged.jsonl` file, calculates means per domain, and normalizes the results [eval/eval.py:23-24]().

## Code Entity Mapping

The following diagram illustrates how the natural language concepts of the benchmark map to specific classes and configurations within the codebase.

```mermaid
classDiagram
    class CLI_Interface {
        <<file>>
        eval.py
    }
    class TaskConfig {
        <<dictionary>>
        TASK_CONFIGS
    }
    class ScoringDimensions {
        <<list>>
        SCORE_DIMENSIONS
    }
    class OutputParser {
        <<module>>
        lwm_eval_utils
    }

    CLI_Interface --> TaskConfig : "Loads domain markers"
    CLI_Interface --> ScoringDimensions : "Aggregates results"
    CLI_Interface --> OutputParser : "parse_model_output()"
    CLI_Interface --> OutputParser : "parse_judge_output()"

    note for TaskConfig "Defines response_tag and\njudge_response_tag per domain"
```
**Sources:** [eval/eval.py:40-48](), [eval/eval.py:189-191]()

## Related Child Pages

For deep dives into specific components of the evaluation framework, refer to the following pages:

*   **[Evaluation CLI (eval.py)](#2.1)**: Detailed reference for command-line arguments, subcommands, and OpenAI-compatible client configuration.
*   **[Benchmark Data Format and Task Configuration](#2.2)**: Documentation on the JSONL schema and the `TASK_CONFIGS` dictionary that controls per-domain parsing.
*   **[Output Parsing and Judge Scoring](#2.3)**: Technical details on how text is extracted from tags and how the judge's JSON responses are validated and normalized.

**Sources:** [README.md:28-33](), [eval/eval.py:1-25]()

---

