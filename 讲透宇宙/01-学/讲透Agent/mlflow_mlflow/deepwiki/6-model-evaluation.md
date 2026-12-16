<!-- source: DeepWiki mcp.deepwiki.com · repo mlflow/mlflow · page 6 Model Evaluation · fetched 2026-11-13 -->

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api_reference/api_inventory.txt](docs/api_reference/api_inventory.txt)
- [mlflow/entities/__init__.py](mlflow/entities/__init__.py)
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
- [mlflow/genai/scorers/__init__.py](mlflow/genai/scorers/__init__.py)
- [mlflow/genai/scorers/base.py](mlflow/genai/scorers/base.py)
- [mlflow/genai/scorers/builtin_scorers.py](mlflow/genai/scorers/builtin_scorers.py)
- [mlflow/genai/scorers/validation.py](mlflow/genai/scorers/validation.py)
- [mlflow/genai/utils/trace_utils.py](mlflow/genai/utils/trace_utils.py)
- [mlflow/metrics/__init__.py](mlflow/metrics/__init__.py)
- [mlflow/metrics/base.py](mlflow/metrics/base.py)
- [mlflow/metrics/genai/__init__.py](mlflow/metrics/genai/__init__.py)
- [mlflow/metrics/genai/base.py](mlflow/metrics/genai/base.py)
- [mlflow/metrics/genai/genai_metric.py](mlflow/metrics/genai/genai_metric.py)
- [mlflow/metrics/genai/metric_definitions.py](mlflow/metrics/genai/metric_definitions.py)
- [mlflow/metrics/genai/prompt_template.py](mlflow/metrics/genai/prompt_template.py)
- [mlflow/metrics/genai/prompts/v1.py](mlflow/metrics/genai/prompts/v1.py)
- [mlflow/metrics/genai/utils.py](mlflow/metrics/genai/utils.py)
- [mlflow/metrics/metric_definitions.py](mlflow/metrics/metric_definitions.py)
- [mlflow/models/evaluation/base.py](mlflow/models/evaluation/base.py)
- [mlflow/models/evaluation/calibration_curve.py](mlflow/models/evaluation/calibration_curve.py)
- [mlflow/models/evaluation/default_evaluator.py](mlflow/models/evaluation/default_evaluator.py)
- [mlflow/models/evaluation/evaluator_registry.py](mlflow/models/evaluation/evaluator_registry.py)
- [mlflow/models/evaluation/evaluators/classifier.py](mlflow/models/evaluation/evaluators/classifier.py)
- [mlflow/models/evaluation/evaluators/default.py](mlflow/models/evaluation/evaluators/default.py)
- [mlflow/models/evaluation/evaluators/regressor.py](mlflow/models/evaluation/evaluators/regressor.py)
- [mlflow/models/evaluation/utils/metric.py](mlflow/models/evaluation/utils/metric.py)
- [tests/evaluate/test_default_evaluator.py](tests/evaluate/test_default_evaluator.py)
- [tests/evaluate/test_evaluation.py](tests/evaluate/test_evaluation.py)
- [tests/genai/evaluate/test_entities.py](tests/genai/evaluate/test_entities.py)
- [tests/genai/evaluate/test_evaluation.py](tests/genai/evaluate/test_evaluation.py)
- [tests/genai/evaluate/test_pytest_integration.py](tests/genai/evaluate/test_pytest_integration.py)
- [tests/genai/evaluate/test_utils.py](tests/genai/evaluate/test_utils.py)
- [tests/genai/judges/test_builtin.py](tests/genai/judges/test_builtin.py)
- [tests/genai/judges/test_custom_prompt_judge.py](tests/genai/judges/test_custom_prompt_judge.py)
- [tests/genai/judges/test_make_judge.py](tests/genai/judges/test_make_judge.py)
- [tests/genai/judges/utils/test_formatting_utils.py](tests/genai/judges/utils/test_formatting_utils.py)
- [tests/genai/scorers/test_builtin_scorers.py](tests/genai/scorers/test_builtin_scorers.py)
- [tests/genai/scorers/test_validation.py](tests/genai/scorers/test_validation.py)
- [tests/genai/utils/test_trace_utils.py](tests/genai/utils/test_trace_utils.py)
- [tests/metrics/genai/prompts/test_v1.py](tests/metrics/genai/prompts/test_v1.py)
- [tests/metrics/genai/test_base.py](tests/metrics/genai/test_base.py)
- [tests/metrics/genai/test_genai_metrics.py](tests/metrics/genai/test_genai_metrics.py)
- [tests/metrics/genai/test_prompt_template.py](tests/metrics/genai/test_prompt_template.py)
- [tests/metrics/test_metric_definitions.py](tests/metrics/test_metric_definitions.py)

</details>



The model evaluation framework in MLflow provides a structured and extensible approach for assessing model performance. It supports classical machine learning use cases like regression and classification as well as advanced Generative AI (GenAI) scenarios featuring large language models and scorer-based evaluation. The framework handles ingestion of diverse dataset formats, computation of both built-in and custom metrics with flexible aggregation, execution of prompt-driven LLM scorers, and generation of rich diagnostic artifacts. All evaluation outputs, including metrics, tags, and artifacts, are recorded within an MLflow run or trace repository for reproducibility and tracking.

For comprehensive technical details, see the child pages:
- [Evaluation Framework](#6.1)
- [Metric System](#6.2)
- [GenAI Evaluation and LLM Judges](#6.3)
- [Artifact Generation](#6.4)

---

## Evaluation Framework

The core classical entry point is the `evaluate()` function defined in `[mlflow/models/evaluation/base.py:1-21]()`. For generative AI applications, MLflow provides `mlflow.genai.evaluate()` defined in `[mlflow/genai/evaluation/base.py:56-61]()`. These functions orchestrate the entire evaluation process:

- Resolves model and dataset inputs into standardized dataset abstractions (`EvaluationDataset` in `[mlflow/models/evaluation/base.py:18-21]()` or `[mlflow/genai/evaluation/base.py:15]()`).
- Selects appropriate model evaluators or scorers.
- Executes evaluators to compute metrics, logs tags, assessments, and artifacts.
- Returns a unified `EvaluationResult` object encapsulating all evaluation outputs (`[mlflow/models/evaluation/base.py:28]()`, `[mlflow/genai/evaluation/entities.py]()`).

MLflow provides built-in model evaluators and built-in scorers including:
- `ClassifierEvaluator` (`[mlflow/models/evaluation/evaluators/classifier.py]()`) tailored for classification tasks.
- `RegressorEvaluator` (`[mlflow/models/evaluation/evaluators/regressor.py]()`) specialized for regression models.
- Built-in GenAI scorers like `Correctness`, `Safety`, and `RelevanceToQuery` (`[mlflow/genai/scorers/builtin_scorers.py]()`).

### Evaluation Framework Architecture
```mermaid
flowchart TD
    subgraph "Code Entity Space"
        EvalAPI["evaluate() \nmlflow/models/evaluation/base.py"]
        GenAIEvalAPI["mlflow.genai.evaluate() \nmlflow/genai/evaluation/base.py"]
        Registry["ModelEvaluatorRegistry \nmlflow/models/evaluation/evaluator_registry.py"]
        ClassifierEval["ClassifierEvaluator \nmlflow/models/evaluation/evaluators/classifier.py"]
        RegressorEval["RegressorEvaluator \nmlflow/models/evaluation/evaluators/regressor.py"]
        BuiltInScorers["BuiltInScorer \nmlflow/genai/scorers/builtin_scorers.py"]
        Res["EvaluationResult \nmlflow/models/evaluation/base.py"]
        EvalDataset["EvaluationDataset \nmlflow/data/evaluation_dataset.py"]
    end

    EvalAPI --> EvalDataset
    EvalAPI --> Registry
    GenAIEvalAPI --> BuiltInScorers
    Registry --> ClassifierEval
    Registry --> RegressorEval
    ClassifierEval --> Res
    RegressorEval --> Res
    BuiltInScorers --> Res
```

This modular design allows users to extend or customize evaluation strategies by adding new evaluators or `@scorer` functions for different model types.

For detailed implementation and lifecycle, see [Evaluation Framework](#6.1).

Sources:  
`[mlflow/models/evaluation/base.py:18-21]()`,  
`[mlflow/models/evaluation/base.py:28]()`,  
`[mlflow/models/evaluation/base.py:1-21]()`,  
`[mlflow/genai/evaluation/base.py:56-61]()`,  
`[mlflow/genai/evaluation/base.py:15]()`,  
`[mlflow/models/evaluation/evaluator_registry.py]()`,  
`[mlflow/models/evaluation/evaluators/classifier.py]()`,  
`[mlflow/models/evaluation/evaluators/regressor.py]()`,  
`[mlflow/genai/scorers/builtin_scorers.py]()`

---

## Metric System

At the heart of classical metrics handling is the `EvaluationMetric` class (`[mlflow/models/evaluation/base.py:76-143]()`), representing individual evaluation metrics with:

- An evaluation function (`eval_fn`) accepting predictions and optional targets to compute scores.
- Metadata including metric name, whether greater metric values are better, versioning, descriptive details, and additional user-specified metadata.
- Support for per-row metric scoring, justifications, and aggregate statistics encapsulated in the `MetricValue` object (`[mlflow/metrics/base.py:1-25]()`).

MLflow includes a wide array of built-in metrics covering classical ML tasks (accuracy, precision/recall, F1, mean squared error, R²) and advanced metrics for text and GenAI evaluation (e.g., toxicity, readability scores). Users can define custom metrics with arbitrary logic and aggregation.

The metrics API abstracts metric computation and aggregation, while enabling flexible extensions for new metric types.

For comprehensive metric usage and implementation, see [Metric System](#6.2).

Sources:  
`[mlflow/models/evaluation/base.py:76-143]()`,  
`[mlflow/metrics/base.py:1-25]()`

---

## GenAI Evaluation and LLM Judges

MLflow extends its evaluation framework for Generative AI by facilitating evaluation of large language models (LLMs) through custom and built-in scorers, LLM judges, and prompt evaluation loops.

Key features include:
- The `mlflow.genai.evaluate()` API (`[mlflow/genai/evaluation/base.py:56-61]()`) for streamlined GenAI model evaluation using dataframes, traces, or prediction functions.
- The `Scorer` framework (`[mlflow/genai/scorers/base.py]()`) supporting class-based, decorator-based (`@scorer`), instruction-based, and ensemble scorers.
- Built-in GenAI scorers (`[mlflow/genai/scorers/builtin_scorers.py]()`) like `RetrievalGroundedness` and `RelevanceToQuery` that interact with judge adapters and prompt definitions.

### GenAI Evaluation Dataflow
```mermaid
flowchart LR
    subgraph "Code Entity Space"
        GenAIAPI["mlflow.genai.evaluate() \nmlflow/genai/evaluation/base.py"]
        BuiltinScorer["BuiltInScorer \nmlflow/genai/scorers/builtin_scorers.py"]
        JudgeAdapter["Invoke Judge / Gateway \nmlflow/genai/judges/adapters/gateway_adapter.py"]
        TraceUtils["Trace Utils \nmlflow/genai/utils/trace_utils.py"]
        JudgeModel["Judge Model Endpoint"]
    end

    GenAIAPI --> BuiltinScorer
    BuiltinScorer --> TraceUtils
    BuiltinScorer --> JudgeAdapter
    JudgeAdapter --> JudgeModel
```

This architecture supports advanced GenAI metrics, trace-based assessments, guardrails, and automated feedback loops.

For detailed usage and the underlying mechanics, see [GenAI Evaluation and LLM Judges](#6.3).

Sources:  
`[mlflow/genai/evaluation/base.py:56-61]()`,  
`[mlflow/genai/scorers/base.py]()`,  
`[mlflow/genai/scorers/builtin_scorers.py]()`,  
`[mlflow/genai/utils/trace_utils.py]()`

---

## Artifact Generation

Beyond numeric metrics, the evaluation system generates diagnostic artifacts that help understand model behavior visually and textually. These artifacts are logged alongside metrics in the MLflow run or artifact repository.

Types of artifacts include:
- CSV files summarizing evaluation results (`CsvEvaluationArtifact`) (`[mlflow/models/evaluation/artifacts.py:22]()`)
- Visualization images such as confusion matrices, ROC and precision-recall curves, SHAP plots, and other model explanation graphics (`[mlflow/models/evaluation/default_evaluator.py:23-26]()`)
- Structured JSON (`JsonEvaluationArtifact`) (`[mlflow/models/evaluation/artifacts.py:24]()`) or Numpy array files (`NumpyEvaluationArtifact`) (`[mlflow/models/evaluation/artifacts.py:25]()`) capturing distributions or intermediate scoring information
- Pickled Python objects (`PickleEvaluationArtifact`) (`[mlflow/models/evaluation/artifacts.py]()`) and text artifacts (`TextEvaluationArtifact`) (`[mlflow/models/evaluation/artifacts.py]()`) documenting evaluation details

MLflow automates detection of artifact types and file extensions to correctly log evaluation outputs into the run's artifact repository (`[mlflow/models/evaluation/artifacts.py:26-27]()`).

For details on artifact generation utilities, artifact types, and logging workflows, see [Artifact Generation](#6.4).

Sources:  
`[mlflow/models/evaluation/artifacts.py:22]()`,  
`[mlflow/models/evaluation/artifacts.py:24]()`,  
`[mlflow/models/evaluation/artifacts.py:25]()`,  
`[mlflow/models/evaluation/artifacts.py]()`,  
`[mlflow/models/evaluation/artifacts.py:26-27]()`,  
`[mlflow/models/evaluation/default_evaluator.py:23-26]()`

---

This page offers a high-level overview of the MLflow model evaluation capabilities. For deep dives into individual components, workflows, and code, consult the respective child pages linked above.

---

