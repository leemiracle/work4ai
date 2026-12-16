<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/WebWorld · page 6 Evaluation Benchmark (WebWorld-Bench) · fetched 2026-11-18 -->

# Evaluation Benchmark (WebWorld-Bench)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/task_config.yaml](config/task_config.yaml)
- [data.tar.gz](data.tar.gz)

</details>



The **WebWorld-Bench** is an intrinsic evaluation framework designed to measure the performance of web world models across diverse formats and scenarios. It evaluates the model's ability to predict the next state of a web environment given a current state and a specific action. The benchmark moves beyond simple lexical matching, employing LLM-based reasoning to judge functional correctness and perceptual plausibility.

The benchmark covers nine distinct task categories and utilizes two primary scoring dimensions to provide a comprehensive assessment of a model's "world modeling" capabilities.

## Benchmark Task Categories

WebWorld-Bench evaluates models across nine active categories, ranging from basic accessibility (A11y) tree predictions to complex multi-turn trajectories and various code-based web representations.

### Task Types and Formats
The tasks are defined in `config/task_config.yaml` [config/task_config.yaml:3-17]() and include:

| Category | Description | Data Format |
| :--- | :--- | :--- |
| **base** | Standard single-step state transitions using A11y trees. | `.jsonl` |
| **fine_grained** | Focuses on subtle UI changes (e.g., hover effects, toggle states). | `.jsonl` |
| **multi_tab** | Scenarios involving multiple open browser tabs/windows. | `.jsonl` |
| **long** | Multi-turn trajectory sequences for long-horizon consistency. | `.json` |
| **xml / html / markdown** | Next-state prediction using code-centric web representations. | `.jsonl` |
| **playwright** | State transitions represented via Playwright scripts/logs. | `.jsonl` |
| **Web2NAL** | Natural language descriptions of web states and actions. | `.jsonl` |

### Data Management
Evaluation data is stored in a compressed archive `data.tar.gz` [README.md:84](), which expands into the structure defined in the task configuration. The `Pipeline` class in `core/pipeline.py` orchestrates the execution of these tasks by dispatching them to the `TaskFactory` [core/pipeline.py:100-110]().

For details on data formats and configuration, see **[Benchmark Task Categories](#6.1)**.

## Scoring Methodology

The evaluation framework utilizes two primary metrics to assess model performance. Unlike traditional NLP metrics (like BLEU or ROUGE), these metrics use a high-performance LLM (defined as `evaluation_model` [config/task_config.yaml:19-21]()) to judge the semantic and causal quality of the output.

### 1. Factuality Score (`action_effect_accuracy_score`)
This metric measures the **causal correctness** of the state transition. The evaluator checks if the predicted state accurately reflects the consequences of the provided action (e.g., if clicking a "Submit" button results in a "Success" message or a new page). 
* **Web2NAL Variant:** Uses specialized prompts to evaluate natural language descriptions of web dynamics.

### 2. Web Turing Score (`plausibility_score`)
This is an **adversarial discrimination** metric. The evaluator is presented with the model's prediction and the ground truth in a randomized A/B format. The evaluator must determine which state is more plausible given the context. This measures the perceptual realism of the simulation.

### Metric Aggregation
Results are processed by the `analyze_hierarchical_metrics` function in `core/pipeline.py` [core/pipeline.py:166-175](), which rolls up individual sample scores into category-level and global averages.

For details on the evaluation prompts and calculation logic, see **[Scoring Methodology](#6.2)**.

## Result Storage and Analysis

Evaluation results are stored hierarchically to allow for easy auditing and comparison across model versions.

### Directory Structure
Results are saved under the `results/` directory, organized by model name:
```text
results/
└── <model_name>/
    ├── <task_name>.infer.log   # Raw model inferences
    ├── <task_name>.eval.log    # LLM-judged scores and reasoning
    └── summary.json            # Aggregated metrics for the model run
```

### The Evaluation Loop
The system follows a "Log-and-Merge" pattern to ensure data safety during long-running evaluations:
1. **Inference:** The `Pipeline` generates responses and saves them to `.infer.log` [core/pipeline.py:118-124]().
2. **Evaluation:** The `TaskRunner` calls the evaluation API and appends results to `.eval.log` [core/pipeline.py:140-150]().
3. **Analysis:** The system reads these logs to produce the final hierarchical report.

### System Flow: From Configuration to Results
The following diagram illustrates how the benchmark components interact.

**WebWorld-Bench Execution Flow**
```mermaid
graph TD
    subgraph "Configuration Space"
        TC["task_config.yaml"]
        MC["model_config.yaml"]
    end

    subgraph "Core Entity Space (Code)"
        P["Pipeline (core/pipeline.py)"]
        TF["TaskFactory (core/task.py)"]
        TR["TaskRunner (core/runner.py)"]
        UA["unified_call (core/serve/unified_api.py)"]
    end

    subgraph "Output Space"
        RL["results/<model_name>/*.eval.log"]
        AS["Aggregated Metrics (summary.json)"]
    end

    TC --> P
    MC --> UA
    P --> TF
    TF --> TR
    TR --> UA
    UA --> RL
    RL --> AS
```
Sources: [core/pipeline.py:34-50](), [core/task.py:20-45](), [core/runner.py:25-40](), [config/task_config.yaml:3-25]()

### Mapping Natural Language Tasks to Code Entities
This diagram bridges the conceptual task categories to the internal class structures used during evaluation.

**Task Abstraction Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space (Task Categories)"
        B["Base/A11y"]
        L["Long Trajectory"]
        W2N["Web2NAL"]
        C["Code (HTML/XML)"]
    end

    subgraph "Code Entity Space"
        WMT["WebWorldModelTask (core/task.py)"]
        BT["BaseTask (core/task.py)"]
        EV["evaluate_response (core/evaluation.py)"]
    end

    B --> WMT
    L --> WMT
    W2N --> WMT
    C --> WMT
    WMT -- inherits --> BT
    WMT -- calls --> EV
```
Sources: [core/task.py:80-150](), [core/evaluation.py:10-30]()

---
For more information, see the child pages:
- [Benchmark Task Categories](#6.1)
- [Scoring Methodology](#6.2)

---

