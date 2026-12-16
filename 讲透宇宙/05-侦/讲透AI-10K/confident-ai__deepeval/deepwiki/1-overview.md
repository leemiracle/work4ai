<!-- source: DeepWiki mcp.deepwiki.com · repo confident-ai/deepeval · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_integrations.yml](.github/workflows/test_integrations.yml)
- [.gitignore](.gitignore)
- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [deepeval/__init__.py](deepeval/__init__.py)
- [deepeval/_version.py](deepeval/_version.py)
- [deepeval/evaluate/compare.py](deepeval/evaluate/compare.py)
- [deepeval/plugins/plugin.py](deepeval/plugins/plugin.py)
- [deepeval/telemetry.py](deepeval/telemetry.py)
- [docs/lib/authors.ts](docs/lib/authors.ts)
- [docs/lib/blog-categories.ts](docs/lib/blog-categories.ts)
- [docs/lib/cn.ts](docs/lib/cn.ts)
- [docs/lib/contributors.ts](docs/lib/contributors.ts)
- [docs/lib/generated/repo-contributors.json](docs/lib/generated/repo-contributors.json)
- [docs/lib/remark-admonitions.ts](docs/lib/remark-admonitions.ts)
- [docs/lib/section.tsx](docs/lib/section.tsx)
- [docs/scripts/generate-contributors.mjs](docs/scripts/generate-contributors.mjs)
- [examples/getting_started/test_example.py](examples/getting_started/test_example.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/test_confident/test_compare.py](tests/test_confident/test_compare.py)
- [tests/test_integrations/test_langgraph/apps/main.py](tests/test_integrations/test_langgraph/apps/main.py)
- [tests/test_integrations/test_langgraph/test_create_task.py](tests/test_integrations/test_langgraph/test_create_task.py)

</details>



## Purpose and Scope

DeepEval is an open-source Python framework for evaluating Large Language Model (LLM) applications. It provides tools to test LLM outputs systematically using metrics, test cases, and datasets, functioning as a "unit testing" framework for LLMs similar to how `pytest` works for traditional software [pyproject.toml:4-9](). DeepEval incorporates research-backed metrics like G-Eval, task completion, and RAG-specific evaluations that can run using any LLM-as-a-judge or local NLP models [README.md:59-61]().

For detailed setup instructions, see [Installation and Setup](#1.1). For conceptual explanations of test cases, metrics, and other primitives, see [Key Concepts](#1.2).

Sources: [README.md:59-62](), [pyproject.toml:4-9]()

## What Problems DeepEval Solves

DeepEval addresses the challenge of systematically evaluating non-deterministic LLM outputs. Unlike traditional software where outputs are predictable, LLMs generate variable responses that require specialized evaluation approaches. DeepEval provides:

1.  **Structured Testing**: Represent LLM interactions as test cases (`LLMTestCase`, `ConversationalTestCase`) [examples/getting_started/test_example.py:5-5]().
2.  **Research-Backed Metrics**: 50+ built-in metrics using LLM-as-judge, statistical methods, and NLP models [README.md:74-75]().
3.  **Component-Level Visibility**: Trace and evaluate individual components within complex LLM systems using the `@observe` decorator and OpenTelemetry-based instrumentation [deepeval/__init__.py:44-65]().
4.  **Dataset Management**: Generate, store, and version evaluation datasets using `Golden` records [deepeval/evaluate/compare.py:17-18]().
5.  **CI/CD Integration**: Run evaluations in continuous integration pipelines via a native `pytest` plugin [pyproject.toml:15-16]().
6.  **Production Monitoring**: Evaluate LLM applications in production environments and sync with the Confident AI platform [README.md:63-66]().

Sources: [README.md:59-113](), [deepeval/__init__.py:44-65](), [pyproject.toml:15-16]()

## High-Level Architecture

DeepEval follows a layered architecture with distinct responsibilities:

### System Overview: Natural Language to Code Mapping
The following diagram maps high-level system capabilities to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["deepeval.cli.main:app<br/>'deepeval' command"]
        PytestPlugin["deepeval.plugins.plugin<br/>pytest_runtest_call()"]
        EvaluateFunc["deepeval.evaluate.evaluate()<br/>deepeval.evaluate.assert_test()"]
    end
    
    subgraph "Core Evaluation Layer"
        TestCase["deepeval.test_case<br/>LLMTestCase<br/>ConversationalTestCase"]
        Dataset["deepeval.dataset<br/>EvaluationDataset"]
        Metrics["deepeval.metrics<br/>BaseMetric<br/>GEval"]
        TestRunMgr["deepeval.test_run<br/>global_test_run_manager"]
    end
    
    subgraph "Tracing & Observability"
        TraceManager["deepeval.tracing.tracing<br/>trace_manager"]
        ObserveDecorator["@observe<br/>Instrumentation"]
        Otel["deepeval.integrations.openinference<br/>instrument_openinference()"]
    end
    
    subgraph "Data Generation"
        Synthesizer["deepeval.synthesizer<br/>Synthesizer"]
        ConvoSim["deepeval.simulator<br/>ConversationSimulator"]
    end
    
    subgraph "Model Integration"
        ModelInit["deepeval.models<br/>DeepEvalBaseLLM"]
        Providers["GPTModel, AnthropicModel<br/>AzureOpenAIModel, etc."]
    end
    
    subgraph "Storage & Platform"
        Settings["deepeval.config.settings<br/>get_settings()"]
        ConfidentAPI["deepeval.confident.api<br/>Api Client"]
    end
    
    CLI --> EvaluateFunc
    PytestPlugin --> EvaluateFunc
    
    EvaluateFunc --> TestCase
    EvaluateFunc --> Metrics
    EvaluateFunc --> Dataset
    
    Dataset --> TestCase
    Metrics --> ModelInit
    ModelInit --> Providers
    
    ObserveDecorator --> TraceManager
    Otel --> TraceManager
    TraceManager --> TestCase
    
    Synthesizer --> Dataset
    ConvoSim --> TestCase
    
    EvaluateFunc --> TestRunMgr
    TestRunMgr --> ConfidentAPI
```

Sources: [deepeval/plugins/plugin.py:9-56](), [deepeval/__init__.py:15-67](), [pyproject.toml:12-16](), [deepeval/evaluate/compare.py:36-40]()

## Core Components and Data Flow

The following diagram illustrates how data flows from raw inputs to final evaluation results.

```mermaid
graph LR
    subgraph "Input Data"
        Golden["deepeval.test_case.api.Golden<br/>Expected I/O"]
        Context["Context<br/>Retrieval Context"]
    end
    
    subgraph "Test Case Creation"
        LLMTestCase["LLMTestCase<br/>input<br/>actual_output<br/>expected_output"]
        ArenaTestCase["ArenaTestCase<br/>contestants<br/>metric"]
    end
    
    subgraph "Evaluation Pipeline"
        BaseMetric["deepeval.metrics.BaseMetric<br/>measure()"]
        AnswerRel["AnswerRelevancyMetric"]
        GEval["GEval"]
        ArenaGEval["ArenaGEval"]
    end
    
    subgraph "Results & Persistence"
        TestRun["deepeval.test_run.test_run.TestRun<br/>results aggregation"]
        Telemetry["deepeval.telemetry<br/>Posthog/Sentry"]
        ConfidentAI["Confident AI<br/>Cloud Platform"]
    end
    
    Golden --> LLMTestCase
    Context --> LLMTestCase
    
    LLMTestCase --> BaseMetric
    ArenaTestCase --> ArenaGEval
    
    BaseMetric --> AnswerRel
    BaseMetric --> GEval
    
    AnswerRel --> TestRun
    GEval --> TestRun
    ArenaGEval --> TestRun
    
    TestRun --> ConfidentAI
    TestRun --> Telemetry
```

Sources: [deepeval/evaluate/compare.py:43-77](), [deepeval/test_run/test_run.py:26-32]() (inferred), [deepeval/telemetry.py:193-218](), [examples/getting_started/test_example.py:18-34]()

## Entry Points and User Interaction

DeepEval provides three primary entry points for different use cases:

### CLI Commands
The `deepeval` command (mapped to `deepeval.cli.main:app` in `pyproject.toml` [pyproject.toml:13-13]()) provides various operations such as running tests, managing settings, and authenticating.

### Pytest Integration
The plugin `deepeval.plugins.plugin` enables test-driven evaluation by hooking into the pytest lifecycle. It manages a `global_test_run_manager` to track results across a test session and wraps test calls in an `Observer` to capture traces [deepeval/plugins/plugin.py:9-64]().

### Python API
The `evaluate()`, `assert_test()`, and `compare()` functions enable programmatic evaluation within Python scripts or notebooks [deepeval/__init__.py:23-42](), [deepeval/evaluate/compare.py:43-51]().

## Evaluation Modes

DeepEval supports two distinct evaluation approaches:

### End-to-End Evaluation
Treats the LLM application as a unit, evaluating the final `actual_output` against the `input` and optional `expected_output` using metrics like `AnswerRelevancyMetric` or `GEval` [examples/getting_started/test_example.py:18-34]().

### Model Comparison (Arena)
Uses the `compare()` function and `ArenaTestCase` to run side-by-side evaluations of different models or prompts (contestants) to determine a winner based on specific criteria [deepeval/evaluate/compare.py:43-51]().

## Key Data Structures

### Test Cases
*   **`LLMTestCase`**: Represents a single atomic interaction. Includes parameters like `input`, `actual_output`, and `expected_output` [examples/getting_started/test_example.py:18-23]().
*   **`ArenaTestCase`**: Used for model comparison, containing multiple `Contestant` objects [deepeval/evaluate/compare.py:43-46]().

### Metrics
All metrics compute a score and often a reason.
*   **Built-in Metrics**: Specialized implementations like `AnswerRelevancyMetric` [examples/getting_started/test_example.py:24-24]().
*   **`GEval`**: A flexible LLM-as-a-judge metric that evaluates based on custom criteria [examples/getting_started/test_example.py:25-33]().

### Datasets
*   **`EvaluationDataset`**: A collection of test cases used for batch evaluation [examples/getting_started/test_example.py:10-10]().

## Next Steps

*   [Installation and Setup](#1.1) — Guide users through installing DeepEval and initial setup.
*   [Key Concepts](#1.2) — Explain fundamental concepts like test cases, metrics, and goldens.
*   [System Architecture](#1.3) — Provide a high-level architectural overview of major components.

Sources: [deepeval/__init__.py:1-90](), [pyproject.toml:1-58](), [deepeval/telemetry.py:17-27]()

---

