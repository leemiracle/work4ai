<!-- source: DeepWiki mcp.deepwiki.com · repo mlflow/mlflow · page 13 GenAI Platform Features · fetched 2026-11-13 -->

# GenAI Platform Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api_reference/api_inventory.txt](docs/api_reference/api_inventory.txt)
- [docs/api_reference/source/python_api/mlflow.genai.rst](docs/api_reference/source/python_api/mlflow.genai.rst)
- [mlflow/entities/__init__.py](mlflow/entities/__init__.py)
- [mlflow/genai/__init__.py](mlflow/genai/__init__.py)
- [mlflow/genai/databricks/__init__.py](mlflow/genai/databricks/__init__.py)
- [mlflow/genai/databricks/review_queues/__init__.py](mlflow/genai/databricks/review_queues/__init__.py)
- [mlflow/genai/databricks/review_queues/_client.py](mlflow/genai/databricks/review_queues/_client.py)
- [mlflow/genai/databricks/review_queues/api.py](mlflow/genai/databricks/review_queues/api.py)
- [mlflow/genai/databricks/review_queues/entities.py](mlflow/genai/databricks/review_queues/entities.py)
- [mlflow/genai/discovery/__init__.py](mlflow/genai/discovery/__init__.py)
- [mlflow/genai/evaluation/base.py](mlflow/genai/evaluation/base.py)
- [mlflow/genai/evaluation/constant.py](mlflow/genai/evaluation/constant.py)
- [mlflow/genai/evaluation/entities.py](mlflow/genai/evaluation/entities.py)
- [mlflow/genai/evaluation/harness.py](mlflow/genai/evaluation/harness.py)
- [mlflow/genai/evaluation/utils.py](mlflow/genai/evaluation/utils.py)
- [mlflow/genai/judges/__init__.py](mlflow/genai/judges/__init__.py)
- [mlflow/genai/judges/builtin.py](mlflow/genai/judges/builtin.py)
- [mlflow/genai/judges/instructions_judge/__init__.py](mlflow/genai/judges/instructions_judge/__init__.py)
- [mlflow/genai/judges/make_judge.py](mlflow/genai/judges/make_judge.py)
- [mlflow/genai/judges/prompts/tool_call_correctness.py](mlflow/genai/judges/prompts/tool_call_correctness.py)
- [mlflow/genai/judges/prompts/tool_call_efficiency.py](mlflow/genai/judges/prompts/tool_call_efficiency.py)
- [mlflow/genai/judges/utils/formatting_utils.py](mlflow/genai/judges/utils/formatting_utils.py)
- [mlflow/genai/review_queues/__init__.py](mlflow/genai/review_queues/__init__.py)
- [mlflow/genai/scorers/__init__.py](mlflow/genai/scorers/__init__.py)
- [mlflow/genai/scorers/base.py](mlflow/genai/scorers/base.py)
- [mlflow/genai/scorers/builtin_scorers.py](mlflow/genai/scorers/builtin_scorers.py)
- [mlflow/genai/scorers/validation.py](mlflow/genai/scorers/validation.py)
- [mlflow/genai/utils/trace_utils.py](mlflow/genai/utils/trace_utils.py)
- [tests/genai/databricks/__init__.py](tests/genai/databricks/__init__.py)
- [tests/genai/databricks/review_queues/__init__.py](tests/genai/databricks/review_queues/__init__.py)
- [tests/genai/databricks/review_queues/test_api.py](tests/genai/databricks/review_queues/test_api.py)
- [tests/genai/evaluate/test_entities.py](tests/genai/evaluate/test_entities.py)
- [tests/genai/evaluate/test_evaluation.py](tests/genai/evaluate/test_evaluation.py)
- [tests/genai/evaluate/test_pytest_integration.py](tests/genai/evaluate/test_pytest_integration.py)
- [tests/genai/evaluate/test_utils.py](tests/genai/evaluate/test_utils.py)
- [tests/genai/judges/test_builtin.py](tests/genai/judges/test_builtin.py)
- [tests/genai/judges/test_custom_prompt_judge.py](tests/genai/judges/test_custom_prompt_judge.py)
- [tests/genai/judges/test_make_judge.py](tests/genai/judges/test_make_judge.py)
- [tests/genai/judges/utils/test_formatting_utils.py](tests/genai/judges/utils/test_formatting_utils.py)
- [tests/genai/review_queues/test_review_queues_sdk.py](tests/genai/review_queues/test_review_queues_sdk.py)
- [tests/genai/scorers/test_builtin_scorers.py](tests/genai/scorers/test_builtin_scorers.py)
- [tests/genai/scorers/test_validation.py](tests/genai/scorers/test_validation.py)
- [tests/genai/utils/test_trace_utils.py](tests/genai/utils/test_trace_utils.py)

</details>



The MLflow GenAI Platform extends core lifecycle management to address the specific challenges of Generative AI applications and Agentic workflows. Beyond basic metric tracking, this suite provides advanced capabilities for discovering quality defects in production traces, optimizing prompts via genetic algorithms, simulating multi-turn conversations for robust evaluation, collecting human feedback through dedicated review interfaces, tracking usage telemetry, and executing scheduled or online scoring pipelines [mlflow/genai/__init__.py:1-157]().

### Platform Architecture Overview

The GenAI platform is built on top of the MLflow Tracing and Tracking systems, exposed primarily through the `mlflow.genai` namespace [mlflow/genai/__init__.py:1-157](). It leverages evaluation harnesses, asynchronous execution, and specialized storage components to handle high-volume LLM-based scoring, dataset management, and trace assessments [mlflow/genai/evaluation/entities.py:38-44]().

#### GenAI System to Code Entity Mapping
The following diagram illustrates how GenAI-specific entities interact with the core MLflow Tracking and Tracing infrastructure, bridging natural language concepts to code entities.

**GenAI System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User Request"] --> Evaluate["Evaluate"]
        ModelResponse["Model Response"] --> Evaluate
        JudgeFeedback["Judge Feedback"] --> AssessmentStore["Assessment Store"]
    end

    subgraph "Code Entity Space (mlflow.genai)"
        Evaluate -- "mlflow.genai.evaluate()" --> Scorer["mlflow.genai.scorers.Scorer"]
        Discover["mlflow.genai.discover_issues"] -- "Issue Entity" --> AssessmentStore
        Scorer --> AssessmentStore
        Simulator["mlflow.genai.simulators.ConversationSimulator"] --> Evaluate
        DatasetAPI["mlflow.genai.datasets API"] --> EvaluationDataset["mlflow.genai.datasets.EvaluationDataset"]
    end

    subgraph "Storage & Infrastructure"
        Evaluate -- "MlflowClient.log_feedback" --> TraceStore["Trace Store"]
        Evaluate -- "mlflow.start_run" --> RunStore["Run Store"]
        TraceStore -- "mlflow.entities.Trace" --> Discover
        RunStore -- "mlflow.entities.Run" --> TraceStore
        AssessmentStore -- "mlflow.entities.Assessment" --> TraceStore
        EvaluationDataset -- "MlflowClient.create_dataset" --> DatasetStore["Dataset Store (SqlAlchemyStore)"]
    end
```
Sources: [mlflow/genai/__init__.py:1-157](), [mlflow/genai/evaluation/entities.py:38-44](), [mlflow/genai/discovery/__init__.py:1-3](), [mlflow/genai/datasets/__init__.py:172-191](), [mlflow/client.MlflowClient:34]()

---

### Core Platform Capabilities

The platform is divided into six specialized domains, each covered in detail in its respective child page.

#### 1. Issue Discovery
Automates the identification of quality defects (e.g., hallucinations, latency bottlenecks, safety violations) within logged GenAI traces. It uses a multi-phase pipeline (`DiscoverIssues` / `Issue`) to group similar failures and provide actionable insights [mlflow/genai/discovery/__init__.py:1-3]().
*   **Key Interface:** `mlflow.genai.discover_issues`, `Issue`, `DiscoverIssuesResult` [mlflow/genai/discovery/__init__.py:1-3]().
*   **For details, see [Issue Discovery](#13.1)**
Sources: [mlflow/genai/discovery/__init__.py:1-3]()

#### 2. Prompt Optimization
Provides a framework for automatically improving prompt quality. It includes algorithms to iteratively refine prompts by evaluating them against a set of scorers and patching them based on failure analysis [mlflow/genai/__init__.py:55-55]().
*   **Key Entity:** `mlflow.genai.optimize_prompts`, `optimize_prompt`, `BasePromptOptimizer` [mlflow/genai/__init__.py:55-55]().
*   **For details, see [Prompt Optimization](#13.2)**
Sources: [mlflow/genai/__init__.py:55-55]()

#### 3. Conversation Simulation and Datasets
Enables the generation of synthetic multi-turn conversations to test agentic workflows via `ConversationSimulator` [mlflow/genai/simulators/__init__.py:1-3]() [mlflow/genai/evaluation/base.py:29](), alongside dataset abstractions (`EvaluationDataset`, `create_dataset`, `search_datasets`) for versioned evaluation data [mlflow/genai/__init__.py:7-15](), [mlflow/genai/datasets/evaluation_dataset.py:57-66](). The `EvaluationDataset` class acts as a wrapper for both MLflow's internal `_EntityEvaluationDataset` and Databricks managed datasets, providing a unified interface [mlflow/genai/datasets/evaluation_dataset.py:67-77](). The `mlflow.genai.datasets` module provides fluent APIs for managing these datasets, including `create_dataset`, `get_dataset`, `search_datasets`, and `delete_dataset` [mlflow/genai/datasets/__init__.py:172-191](), [mlflow/genai/datasets/__init__.py:209-228](), [mlflow/genai/datasets/__init__.py:240-259](), [mlflow/genai/datasets/__init__.py:300-319]().
*   **Key Entity:** `ConversationSimulator` [mlflow/genai/simulators/__init__.py:1-3](), `EvaluationDataset` [mlflow/genai/datasets/evaluation_dataset.py:57-66](), `EvaluationDatasetVersion` [mlflow/genai/datasets/evaluation_dataset.py:57-66]().
*   **For details, see [Conversation Simulation and Datasets](#13.3)**
Sources: [mlflow/genai/__init__.py:7-15](), [mlflow/genai/simulators/__init__.py:1-3](), [mlflow/genai/datasets/evaluation_dataset.py:57-66](), [mlflow/genai/datasets/evaluation_dataset.py:67-77](), [mlflow/genai/datasets/__init__.py:172-191](), [mlflow/genai/datasets/__init__.py:209-228](), [mlflow/genai/datasets/__init__.py:240-259](), [mlflow/genai/datasets/__init__.py:300-319](), [mlflow/genai/evaluation/base.py:29]()

#### 4. Labeling and Review App
Facilitates human-in-the-loop evaluation. It provides tools for creating labeling sessions (`LabelingSession`, `create_labeling_session`) and integrates with review interfaces (`ReviewApp`) to collect structured human feedback [mlflow/genai/review_queues/__init__.py:1-3](), [mlflow/genai/databricks/review_queues/api.py:1-10]().
*   **Key Entity:** `LabelingSession` [mlflow/genai/databricks/review_queues/entities.py:1-10](), `ReviewApp` [mlflow/genai/review_queues/__init__.py:1-3](), `LabelSchema` [mlflow/genai/databricks/review_queues/entities.py:1-10]().
*   **For details, see [Labeling and Review App](#13.4)**
Sources: [mlflow/genai/review_queues/__init__.py:1-3](), [mlflow/genai/databricks/review_queues/api.py:1-10](), [mlflow/genai/databricks/review_queues/entities.py:1-10]()

#### 5. Telemetry and Usage Tracking
A system-wide monitoring layer that tracks GenAI-specific events, dataset conversions, and evaluation calls using specialized event classes and tracking utilities [mlflow/genai/evaluation/entities.py:15-16]().
*   **Key Entity:** `TelemetryClient`, `DatasetToDataFrameEvent`, `MergeRecordsEvent` [mlflow/genai/evaluation/entities.py:15-16]().
*   **For details, see [Telemetry and Usage Tracking](#13.5)**
Sources: [mlflow/genai/evaluation/entities.py:15-16]()

#### 6. Online Scoring and Scheduled Scorers
Manages registered scorers and scheduled execution pipelines (samplers, trace loaders, session processors) via configuration entities like `ScorerScheduleConfig` [mlflow/genai/__init__.py:70-72]().
*   **Key Entity:** `ScorerScheduleConfig` [mlflow/genai/__init__.py:70-72](), `Scorer` [mlflow/genai/scorers/base.py:91-95](), `make_scorer_ensemble` [mlflow/genai/scorers/base.py:139-140]().
*   **For details, see [Online Scoring and Scheduled Scorers](#13.6)**
Sources: [mlflow/genai/__init__.py:70-72](), [mlflow/genai/scorers/base.py:91-95](), [mlflow/genai/scorers/base.py:139-140]()

---

### Evaluation and Monitoring Infrastructure

The foundation of these features is the GenAI Evaluation and Scorer system. This includes support for evaluation datasets and automated judgment models [mlflow/genai/datasets/evaluation_dataset.py:57-66]().

| Component | Code Reference | Responsibility |
| :--- | :--- | :--- |
| **Evaluation Harness** | `mlflow.genai.evaluation` [mlflow/genai/__init__.py:16-16]() | Main entry point for running evaluation against datasets and scorers. |
| **Evaluation Dataset** | `mlflow.genai.datasets` [mlflow/genai/__init__.py:7-15]() | API for creating and managing evaluation datasets and versions. |
| **Judge Factory** | `mlflow.genai.judges` [mlflow/genai/__init__.py:18-18]() | Utility for creating automated LLM-based judges (`make_judge`). |
| **Scorer Registry** | `mlflow.genai.scorers` [mlflow/genai/__init__.py:73-80]() | Pre-defined and custom scorers (`Scorer`, `scorer`, `make_scorer_ensemble`). |

#### Scorer Execution Logic
The `Scorer` class serves as the primary interface for generating model assessments and integrating with trace logging [mlflow/genai/scorers/base.py:91-95]().

**Scorer Component Interaction**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NaturalPrompt["Natural Language Prompt"] --> JudgeModel["Judge Model"]
        JudgeModel --> AssessmentOutput["Assessment Output"]
    end

    subgraph "Code Entity Space (mlflow.genai)"
        ScorerBase["mlflow.genai.scorers.Scorer"] -- "Evaluation Execution" --> EvaluateHarness["mlflow.genai.evaluation.evaluate"]
        BuiltInScorer["mlflow.genai.scorers.builtin_scorers.BuiltInScorer"] -- "Ensemble" --> ScorerBase
        InstructionsJudge["mlflow.genai.judges.instructions_judge.InstructionsJudge"] -- "make_judge" --> ScorerBase
    end

    subgraph "Storage & Infrastructure"
        EvaluateHarness -- "mlflow.client.MlflowClient" --> TraceStore["Trace Store"]
        AssessmentOutput -- "mlflow.entities.Assessment" --> TraceStore
    end
```
Sources: [mlflow/genai/__init__.py:16-16](), [mlflow/genai/scorers/base.py:91-95](), [mlflow/genai/scorers/builtin_scorers.py:47-53](), [mlflow/genai/judges.make_judge:29](), [mlflow/genai/judges.instructions_judge:70-77](), [mlflow/entities.assessment:19-24]()

---

