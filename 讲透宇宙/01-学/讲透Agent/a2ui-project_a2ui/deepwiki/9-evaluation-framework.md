<!-- source: DeepWiki mcp.deepwiki.com · repo a2ui-project/a2ui · page 9 Evaluation Framework · fetched 2026-11-13 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/DESIGN.md](eval/DESIGN.md)
- [eval/README.md](eval/README.md)
- [eval/a2ui_eval/__init__.py](eval/a2ui_eval/__init__.py)
- [eval/a2ui_eval/dataset.py](eval/a2ui_eval/dataset.py)
- [eval/a2ui_eval/scorers.py](eval/a2ui_eval/scorers.py)
- [eval/a2ui_eval/strategies/__init__.py](eval/a2ui_eval/strategies/__init__.py)
- [eval/a2ui_eval/strategies/subagent_tool.py](eval/a2ui_eval/strategies/subagent_tool.py)
- [eval/bin/report_evals.py](eval/bin/report_evals.py)
- [eval/bin/run_ci_evals.py](eval/bin/run_ci_evals.py)
- [eval/bin/transcrypt](eval/bin/transcrypt)
- [eval/datasets/.gitattributes](eval/datasets/.gitattributes)
- [eval/datasets/dataset_schema.json](eval/datasets/dataset_schema.json)
- [eval/main.py](eval/main.py)
- [eval/tasks.py](eval/tasks.py)
- [eval/tests/test_dataset.py](eval/tests/test_dataset.py)
- [eval/tests/test_run_ci_evals.py](eval/tests/test_run_ci_evals.py)
- [eval/tests/test_scorers.py](eval/tests/test_scorers.py)
- [eval/tests/test_strategies.py](eval/tests/test_strategies.py)

</details>



The A2UI Evaluation Framework provides a rigorous, automated system for verifying that Large Language Models (LLMs) can reliably generate valid, contextually appropriate, and secure user interfaces using the A2UI protocol. The framework is divided into two primary layers: a comprehensive system-level evaluation suite based on **Inspect AI** and version-specific **Specification-Level Evals** for rapid protocol validation.

## Framework Architecture

The framework is designed to be model-agnostic and secure, utilizing a multi-stage scoring pipeline that bridges natural language intents with structured code entities.

### System Overview
The evaluation lifecycle consists of four phases: **Resolution** (decrypting datasets via Transcrypt), **Execution** (parallelized model inference), **Scoring** (multi-stage validation), and **Analysis** (log visualization) [eval/README.md:6-10](), [eval/README.md:22-31]().

### Evaluation Flow Diagram
This diagram illustrates how a natural language prompt is transformed into a validated A2UI payload through the framework's components.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["prompts_v0_9_1.yaml"]
    end

    subgraph "Evaluation Engine (eval/)"
        B["inspect_ai.Task"]
        C["TransportFormat"]
        D["get_solver"]
    end

    subgraph "Code Entity Space"
        E["a2ui.schema.validator"]
        F["parse_response"]
        G["measured_model_graded_qa"]
    end

    A -- "load_a2ui_dataset" --> B
    B --> C
    C -- "prompt_generator.generate" --> D
    D -- "ChatMessageAssistant" --> F
    F -- "a2ui_json" --> E
    E -- "validator.validate" --> G
    G -- "GRADE: C/P/I" --> H["Score"]
```
Sources: [eval/tasks.py:64-117](), [eval/a2ui_eval/scorers.py:37-104](), [eval/a2ui_eval/dataset.py:41-111](), [eval/a2ui_eval/strategies/subagent_tool.py:58-71]()

---

## Inspect AI Eval Framework

The primary evaluation suite is located in `eval/` and built upon the **Inspect AI** orchestration engine. It uses a three-pillar architecture:

1.  **Tasks**: Defines high-level objectives for specific protocol versions, such as `a2ui_v0_9_1_eval` [eval/main.py:36]() or `a2ui_v1_0_eval` [eval/main.py:37](). These tasks are built by `build_task` [eval/tasks.py:125-133]().
2.  **Solvers**: Orchestrates the model's attempt to generate a UI. Different strategies exist, including `direct` (standard JSON), `subagent_tool` (using the `a2ui_specialist` tool), `express` (DSL-based), `elemental` (HTML-like), and `atom` [eval/a2ui_eval/strategies/__init__.py:74-81](). The `get_solver` function [eval/a2ui_eval/strategies/__init__.py:84-105]() retrieves the appropriate solver chain.
3.  **Scorers**: A hybrid pipeline including:
    *   **Algorithmic (`a2ui_scorer`)**: Uses the Python SDK's `TransportFormat` and internal `validator` for strict schema compliance, checking for valid JSON, root components, and unique IDs [eval/a2ui_eval/scorers.py:27-28](), [eval/a2ui_eval/scorers.py:200-201]().
    *   **Judging (`measured_model_graded_qa`)**: An LLM-as-judge scorer that uses a high-capability model (e.g., Gemini 3.6 Flash) to grade semantic accuracy based on `GRADER_INSTRUCTIONS` [eval/tasks.py:86-104](), [eval/a2ui_eval/scorers.py:29]().

### Dataset Security (Transcrypt)
To prevent model contamination, evaluation datasets are encrypted at rest using **Transcrypt** [eval/README.md:33-42](). Developers must initialize the local environment with `bin/transcrypt -p <PASSWORD>` to enable transparent git-based encryption/decryption [eval/README.md:37-38](). The dataset schema is defined in `datasets/dataset_schema.json` [eval/README.md:21]().

For details, see [Inspect AI Eval Framework](#9.1).

---

## Multi-Language Bridges

The evaluation framework supports running the same evaluation tasks against different Agent SDK implementations (Python, TypeScript, Dart). This is achieved through a system of language bridges.

**Agent SDK Evaluation Flow**
```mermaid
graph TD
    subgraph "Evaluation Framework (eval/)"
        A["main.py"] --> B{{"get_sdk_bridge(sdk)"}}
        B --> C["python_bridge.py"]
        B --> D["ts_bridge.py"]
        B --> E["dart_bridge.py"]
    end

    subgraph "Agent SDKs"
        C --> F["python/a2ui_agent"]
        D --> G["typescript/agents/a2ui_agent"]
        E --> H["dart/a2ui_agent"]
    end

    subgraph "SDK Bridge Runners"
        D --> I["ts_runner.mjs"]
        E --> J["dart_runner.dart"]
    end

    F -- "generate_prompt()" --> K["Prompt"]
    F -- "parse_and_validate()" --> L["Validated A2UI Payload"]
    G -- "generate_prompt()" --> K
    G -- "parse_and_validate()" --> L
    H -- "generate_prompt()" --> K
    H -- "parse_and_validate()" --> L

    K --> M["LLM (e.g., Gemini)"]
    M --> N["LLM Output (A2UI JSON)"]
    N --> L
    L --> O["Scorer (a2ui_scorer)"]
```
Sources: [eval/main.py:28-35](), [eval/a2ui_eval/__init__.py:15](), [eval/a2ui_eval/runner.py:33](), [eval/a2ui_eval/runner.py:34](), [eval/a2ui_eval/runner.py:35]()

Each SDK bridge implements the `AgentSdkBridge` interface, providing `generate_prompt` to build the format prompt and `parse_and_validate` to process the LLM's completion. The TypeScript and Dart bridges execute small runner scripts (`ts_runner.mjs`, `dart_runner.dart`) in child processes to interact with their respective SDKs [eval/DESIGN.md:37-38](). This setup ensures that the model, dataset, and LLM judge remain consistent across SDKs, allowing for direct comparison of SDK performance [eval/DESIGN.md:38-39]().

For details, see [Language Bridges & Format Optimizer](#9.2).

---

## Iterative Format Optimizer

The framework supports various inference formats and strategies, including `direct_json`, `express`, `elemental`, and `atom` [eval/a2ui_eval/strategies/__init__.py:74-81](). The `iterative_format_optimizer` is an experimental skill designed to iteratively refine the prompt format to improve model performance. This skill leverages the evaluation framework to test different prompt variations and track their success over time.

For details, see [Language Bridges & Format Optimizer](#9.2).

---

## CI Integration and Reporting

The framework is integrated into the project's CI via `eval/bin/run_ci_evals.py`. This script executes evaluations via `main.py`, checks results against a `--threshold`, and generates markdown summaries [eval/bin/run_ci_evals.py:95-158](), [eval/bin/run_ci_evals.py:209-212]().

### Evaluation Reporting
The framework generates detailed summaries via `report_evals.py` including:
*   **Algorithmic Pass/Fail**: Based on `a2ui_scorer` [eval/bin/report_evals.py:30-33]().
*   **Judging Grade**: A semantic score: **C** (Correct), **P** (Partial), or **I** (Incorrect) [eval/tasks.py:89-104](), [eval/bin/report_evals.py:36-39]().
*   **Inference Latency**: Tracks `evaluation_duration_seconds` and calculates average/median times [eval/bin/report_evals.py:155-165]().

| Metric | Purpose | Code Entity |
| :--- | :--- | :--- |
| **Accuracy** | Percentage of samples passing the threshold | `extract_accuracy` [eval/bin/report_evals.py:52-85]() |
| **Pass Percentage** | Success rate across a task | `check_threshold` [eval/bin/run_ci_evals.py:37-47]() |
| **Inference Time** | Performance benchmarking | `evaluation_duration_seconds` [eval/bin/report_evals.py:155-165]() |

Sources: [eval/bin/run_ci_evals.py:95-158](), [eval/bin/report_evals.py:53-172](), [eval/tests/test_run_ci_evals.py:176-195]()

---

