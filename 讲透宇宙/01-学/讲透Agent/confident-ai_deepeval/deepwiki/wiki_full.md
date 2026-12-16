# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/test_integrations.yml](.github/workflows/test_integrations.yml)
- [CITATION.cff](CITATION.cff)
- [deepeval/__init__.py](deepeval/__init__.py)
- [deepeval/_version.py](deepeval/_version.py)
- [deepeval/cli/dotenv_handler.py](deepeval/cli/dotenv_handler.py)
- [deepeval/config/logging.py](deepeval/config/logging.py)
- [deepeval/config/settings.py](deepeval/config/settings.py)
- [deepeval/config/settings_manager.py](deepeval/config/settings_manager.py)
- [deepeval/constants.py](deepeval/constants.py)
- [deepeval/evaluate/compare.py](deepeval/evaluate/compare.py)
- [deepeval/models/llms/openrouter_model.py](deepeval/models/llms/openrouter_model.py)
- [deepeval/models/retry_policy.py](deepeval/models/retry_policy.py)
- [deepeval/plugins/plugin.py](deepeval/plugins/plugin.py)
- [deepeval/telemetry.py](deepeval/telemetry.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/test_confident/test_compare.py](tests/test_confident/test_compare.py)
- [tests/test_core/conftest.py](tests/test_core/conftest.py)
- [tests/test_core/test_config/test_settings.py](tests/test_core/test_config/test_settings.py)
- [tests/test_core/test_evaluation/test_end_to_end/test_configs.py](tests/test_core/test_evaluation/test_end_to_end/test_configs.py)
- [tests/test_core/test_evaluation/test_execute/test_execute_conversational_test_case.py](tests/test_core/test_evaluation/test_execute/test_execute_conversational_test_case.py)
- [tests/test_core/test_evaluation/test_execute/test_execute_llm_test_case.py](tests/test_core/test_evaluation/test_execute/test_execute_llm_test_case.py)
- [tests/test_core/test_evaluation/test_execute/test_execute_mllm_test_case.py](tests/test_core/test_evaluation/test_execute/test_execute_mllm_test_case.py)
- [tests/test_core/test_evaluation/test_execute/test_execute_timeouts.py](tests/test_core/test_evaluation/test_execute/test_execute_timeouts.py)
- [tests/test_core/test_evaluation/test_printing.py](tests/test_core/test_evaluation/test_printing.py)
- [tests/test_core/test_imports.py](tests/test_core/test_imports.py)
- [tests/test_core/test_models/test_azure_retry_config.py](tests/test_core/test_models/test_azure_retry_config.py)
- [tests/test_core/test_models/test_openai_retry_policy.py](tests/test_core/test_models/test_openai_retry_policy.py)
- [tests/test_core/test_models/test_openrouter_model.py](tests/test_core/test_models/test_openrouter_model.py)
- [tests/test_core/test_retry_policy.py](tests/test_core/test_retry_policy.py)
- [tests/test_core/test_run/__init__.py](tests/test_core/test_run/__init__.py)
- [tests/test_core/test_run/test_turns_table.py](tests/test_core/test_run/test_turns_table.py)
- [tests/test_core/test_utils.py](tests/test_core/test_utils.py)
- [tests/test_integrations/test_langgraph/apps/main.py](tests/test_integrations/test_langgraph/apps/main.py)
- [tests/test_integrations/test_langgraph/test_create_task.py](tests/test_integrations/test_langgraph/test_create_task.py)
- [tests/test_integrations/test_openrouter/test_openrouter_generation.py](tests/test_integrations/test_openrouter/test_openrouter_generation.py)

</details>



This document covers the installation process, authentication setup, and initial configuration of DeepEval. It provides technical details on the dependency structure, environment loading sequence, and the configuration system used to manage secrets and settings.

## Installation

### Basic Installation

DeepEval requires Python 3.9 or higher [pyproject.toml:19](). Install using pip:

```bash
pip install -U deepeval
```

The package version is tracked in `deepeval/_version.py` [deepeval/_version.py:1]() and follows semantic versioning. The framework is licensed under Apache-2.0 [pyproject.toml:6]().

### Package Structure and Entry Points

DeepEval integrates into the development workflow through multiple entry points defined in the core configuration.

**DeepEval Package Components**

```mermaid
graph TD
    INSTALL["pip install deepeval"] --> PACKAGE["deepeval package"]
    
    PACKAGE --> CLI["CLI Entry Point"]
    PACKAGE --> PYTEST["Pytest Plugin"]
    PACKAGE --> CORE["Core Modules"]
    
    CLI --> CLICMD["deepeval.cli.main:app"]
    CLICMD --> TESTRUN["deepeval test run"]
    CLICMD --> LOGIN["deepeval login"]
    
    PYTEST --> PLUGIN["deepeval.plugins.plugin"]
    PLUGIN --> HOOKS["pytest11 entry point"]
    
    CORE --> SETTINGS["deepeval.config.settings"]
    CORE --> TELEMETRY["deepeval.telemetry"]
    CORE --> METRICS["deepeval.metrics"]
```

The CLI entry point is defined as `deepeval = 'deepeval.cli.main:app'` [pyproject.toml:13](), and the pytest plugin is registered under the `pytest11` entry point [pyproject.toml:15-16]().

Sources: [pyproject.toml:12-16](), [deepeval/__init__.py:15-44]()

### Core Dependencies

DeepEval manages a variety of dependencies for evaluation, testing, and observability.

| Category | Packages |
|----------|----------|
| **Core Framework** | `pydantic`, `pydantic-settings`, `requests`, `tqdm`, `tenacity` |
| **Testing Engine** | `pytest`, `pytest-xdist`, `pytest-repeat`, `pytest-asyncio` |
| **Observability** | `opentelemetry-api`, `opentelemetry-sdk`, `sentry-sdk`, `posthog` |
| **Interface** | `typer`, `click`, `rich`, `tabulate`, `pyfiglet` |
| **Async/Network** | `aiohttp`, `nest_asyncio`, `grpcio` |

Optional integration groups exist for specific frameworks like `crewai`, `pydantic-ai-slim`, `llama-index`, and `langchain` [pyproject.toml:102-126](). These are often installed via `pip install deepeval[integrations]`. Note that `pydantic-ai-slim` is used to avoid issues with quarantined packages on PyPI [pyproject.toml:103-113]().

Sources: [pyproject.toml:18-58](), [pyproject.toml:98-126]()

## Environment Variable Loading

DeepEval automatically loads environment variables at import time via `autoload_dotenv()` [deepeval/__init__.py:12](). This is critical because many components rely on these variables for initialization.

**Environment Loading Sequence**

```mermaid
graph TD
    IMPORT["import deepeval"] --> INIT["deepeval/__init__.py"]
    INIT --> AUTO["autoload_dotenv()"]
    
    AUTO --> DIR["Determine ENV_DIR_PATH"]
    DIR --> LOAD["Load order (low to high)"]
    
    LOAD --> DOTENV[".env"]
    DOTENV --> APPENV[".env.{APP_ENV}"]
    APPENV --> LOCAL[".env.local"]
    
    LOCAL --> MERGE["Merge into os.environ"]
    MERGE --> CHECK{"Already in process env?"}
    CHECK -->|Yes| SKIP["Keep process value"]
    CHECK -->|No| WRITE["Set os.environ"]
    
    WRITE --> SETTINGS["get_settings() singleton"]
```

The `autoload_dotenv()` function [deepeval/config/settings.py:191-230]() handles this logic. It prioritizes existing process environment variables over file-based values. Users can disable this behavior by setting `DEEPEVAL_DISABLE_DOTENV=1` [deepeval/config/settings.py:202](). The loading order ensures that `.env.local` has the highest priority among files, followed by environment-specific files (e.g., `.env.production`), and finally the base `.env` [deepeval/config/settings.py:195-196]().

Sources: [deepeval/__init__.py:8-12](), [deepeval/config/settings.py:191-230]()

## Authentication and Telemetry

### Confident AI Login

Authentication with the Confident AI platform is handled via the `login` utility [deepeval/__init__.py:31-41](). This persists credentials to the environment and enables cloud features like dataset syncing and test run visualization.

### Telemetry and Data Privacy

DeepEval includes telemetry to track feature usage across different components [deepeval/telemetry.py:17-27]().

- **Opt-out**: Set `DEEPEVAL_TELEMETRY_OPT_OUT=1` [deepeval/telemetry.py:37-38]().
- **Error Reporting**: Controlled by `ERROR_REPORTING` setting; uses Sentry to capture exceptions [deepeval/telemetry.py:129-144]().
- **Infrastructure**: Telemetry data and unique IDs are managed through Posthog [deepeval/telemetry.py:123-126]() and Sentry [deepeval/telemetry.py:114-121]().
- **Local Storage**: Migration logic moves legacy files like `.deepeval-cache.json` and `.temp_test_run_data.json` into the `HIDDEN_DIR` (`.deepeval/`) if telemetry is not opted out [deepeval/telemetry.py:87-106]().

Sources: [deepeval/telemetry.py:17-144](), [deepeval/constants.py:5-6]()

## Configuration Management

DeepEval uses a dual-storage system: a legacy JSON keystore and a modern Pydantic-based settings system.

### The Settings Singleton

The `Settings` class [deepeval/config/settings.py:33]() (a `BaseSettings` subclass) acts as the central source of truth. It is accessed via `get_settings()` [deepeval/config/settings.py:6](). It handles type coercion and validation for all configuration parameters.

### Dual Storage Architecture

```mermaid
graph TD
    USER["User Action (CLI/Code)"] --> SETTINGS["Settings Object"]
    
    SETTINGS -->|Persist| STORE["Persistence Layer"]
    
    STORE --> DOTENV["Dotenv Files (.env.local)"]
    STORE --> JSON["Legacy Keystore (~/.deepeval/.deepeval)"]
    
    DOTENV -->|Contains| SECRETS["API Keys (SecretStr)"]
    JSON -->|Contains| CONFIG["Non-secret settings"]
    
    JSON -.->|Backward Comp| MERGE["_merge_legacy_keyfile_into_env()"]
    MERGE --> OSENV["os.environ"]
```

1. **Legacy Keystore**: Values are merged from the legacy `.deepeval` JSON file [deepeval/constants.py:5]() into `os.environ` at startup for backward compatibility [deepeval/config/settings.py:106-178]().
2. **Dotenv Persistence**: Modern settings are persisted to `.env` files. Secrets (annotated as `SecretStr`) are specifically handled to prevent plaintext leaks in deprecated formats, with warnings issued when reading from legacy stores [deepeval/config/settings.py:161-175]().
3. **Migration**: DeepEval automatically migrates legacy files into the `HIDDEN_DIR` (`.deepeval/`) to maintain a clean project structure [deepeval/telemetry.py:87-106]().

Sources: [deepeval/config/settings.py:106-188](), [deepeval/telemetry.py:87-106](), [deepeval/constants.py:5-6]()

## LLM Provider Configuration

DeepEval supports multiple LLM providers, including OpenAI, Azure, Anthropic, Google, and others [deepeval/constants.py:26-39]().

### Configuration via Settings

The `Settings` object provides a structured way to manage provider-specific configurations. It includes logic to handle deprecated fields and provides overrides for timeout and buffer settings [deepeval/config/settings.py:61-66]().

### Integration Patterns

DeepEval exposes a public API for various integrations and model initializations through its root `__init__.py`. This includes the `instrument` function for OpenTelemetry setup [deepeval/__init__.py:44-67](), which routes spans through Confident AI's OTel backend.

Sources: [deepeval/constants.py:26-49](), [deepeval/__init__.py:44-67](), [deepeval/config/settings.py:61-66]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/metrics/base_metric.py](deepeval/metrics/base_metric.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/utils.py](deepeval/utils.py)
- [docs/lib/authors.ts](docs/lib/authors.ts)
- [docs/lib/blog-categories.ts](docs/lib/blog-categories.ts)
- [docs/lib/cn.ts](docs/lib/cn.ts)
- [docs/lib/contributors.ts](docs/lib/contributors.ts)
- [docs/lib/generated/repo-contributors.json](docs/lib/generated/repo-contributors.json)
- [docs/lib/remark-admonitions.ts](docs/lib/remark-admonitions.ts)
- [docs/lib/section.tsx](docs/lib/section.tsx)
- [docs/scripts/generate-contributors.mjs](docs/scripts/generate-contributors.mjs)

</details>



This page explains the fundamental building blocks of DeepEval's evaluation system. These concepts form the foundation for understanding how to test and evaluate LLM applications, whether you're running end-to-end evaluations or component-level assessments.

---

## Test Cases

A **test case** represents a single, atomic unit of interaction with your LLM application. Test cases are the primary objects that metrics evaluate against [deepeval/test_case/llm_test_case.py:169-214]().

### LLMTestCase

The `LLMTestCase` class represents a single-turn interaction and is the most commonly used test case type in DeepEval [deepeval/test_case/llm_test_case.py:169-181]().

**Natural Language Space to Code Entity Space: LLMTestCase Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        Input_NL["User Prompt"]
        Output_NL["AI Response"]
        GroundTruth_NL["Reference Answer"]
        Retrieval_NL["Retrieved Docs"]
    end

    subgraph "Code Entity: LLMTestCase [deepeval/test_case/llm_test_case.py]"
        TC["LLMTestCase Class"]
        TC_Input["input: str"]
        TC_Actual["actual_output: str"]
        TC_Expected["expected_output: str"]
        TC_Retrieval["retrieval_context: List[str]"]
        TC_Tools["tools_called: List[ToolCall]"]
    end

    Input_NL --> TC_Input
    Output_NL --> TC_Actual
    GroundTruth_NL --> TC_Expected
    Retrieval_NL --> TC_Retrieval
    TC_Input --> TC
    TC_Actual --> TC
    TC_Expected --> TC
    TC_Retrieval --> TC
    TC_Tools --> TC
```
**Sources:** [deepeval/test_case/llm_test_case.py:169-214](), [deepeval/test_run/api.py:9-36]()

#### Core Parameters
| Parameter | Type | Purpose |
|-----------|------|---------|
| `input` | `str` | The direct input to your prompt template. [deepeval/test_case/llm_test_case.py:175](). |
| `actual_output` | `str` | The output generated by your LLM application. [deepeval/test_case/llm_test_case.py:176](). |
| `expected_output` | `str` | The ideal response for a given input, used as ground truth for metrics. [deepeval/test_case/llm_test_case.py:177](). |
| `retrieval_context` | `List[str]` | The retrieved documents from a retriever, used for RAG-specific metrics. [deepeval/test_case/llm_test_case.py:179](). |
| `tools_called` | `List[ToolCall]` | A list of tools invoked by an agent during the interaction. [deepeval/test_case/llm_test_case.py:182](). |

**Sources:** [deepeval/test_case/llm_test_case.py:169-181](), [deepeval/test_run/api.py:9-36]()

### ConversationalTestCase

The `ConversationalTestCase` represents multi-turn interactions. It consists of a list of `Turn` objects [deepeval/test_case/conversational_test_case.py:173-174]().

```mermaid
graph TD
    subgraph "Conversational Data Model"
        CTC["ConversationalTestCase [deepeval/test_case/conversational_test_case.py]"]
        T["Turn [deepeval/test_case/conversational_test_case.py]"]
        TC["ToolCall [deepeval/test_case/llm_test_case.py]"]
    end

    CTC -->|"1..N"| T
    T -->|"role"| Role["'user' | 'assistant'"]
    T -->|"content"| Content["str"]
    T -->|"tools_called"| TC
```
**Sources:** [deepeval/test_case/conversational_test_case.py:54-76](), [deepeval/test_case/conversational_test_case.py:173-195]()

### Multimodal Support (MLLMImage)

DeepEval supports multimodal evaluation through the `MLLMImage` class. Images can be initialized from URLs, local paths, or Base64 data [deepeval/test_case/llm_test_case.py:35-41](). Images are represented in strings using a unique placeholder format: `[DEEPEVAL:IMAGE:uuid]` [deepeval/test_case/llm_test_case.py:96-99]().

**Sources:** [deepeval/test_case/llm_test_case.py:35-167]()

---

## Metrics

**Metrics** are the measurement tools used to score test cases. Most DeepEval metrics use the **LLM-as-a-judge** pattern, producing a score between 0-1 and a reasoning for that score [deepeval/metrics/base_metric.py:17-36]().

### Metric Types
- **G-Eval:** A research-backed LLM-as-a-judge metric for custom criteria [README.md:78]().
- **RAG Metrics:** Specialized metrics like `AnswerRelevancyMetric` and `FaithfulnessMetric` that evaluate retrieval and generation [README.md:98-103]().
- **Agentic Metrics:** Evaluate execution flow, such as `ToolCorrectnessMetric` and `TaskCompletionMetric` [README.md:84-92]().

**Sources:** [deepeval/metrics/base_metric.py:17-36](), [deepeval/metrics/tool_correctness/tool_correctness.py:25-45]()

---

## Goldens

A **Golden** is a template or precursor to a test case, often used in evaluation datasets [deepeval/dataset/golden.py:1-20](). While a test case contains the `actual_output` from an LLM, a Golden typically contains the `input` and `expected_output` used to generate that interaction later.

### Conversion Logic
DeepEval provides utility functions to transition between data states:
- `convert_goldens_to_test_cases`: Maps `Golden` fields to `LLMTestCase` parameters [deepeval/dataset/utils.py:40-63]().
- `convert_test_cases_to_goldens`: Extracts templates from existing test results to create `Golden` objects [deepeval/dataset/utils.py:14-37]().

**Sources:** [deepeval/dataset/utils.py:14-108]()

---

## Datasets

An `EvaluationDataset` is a stateful collection of Goldens or Test Cases [deepeval/dataset/dataset.py:70-83]().

**Data Flow: Dataset Evaluation**
```mermaid
graph TD
    subgraph "Input Space"
        CSV["CSV/JSON File"]
        Confident["Confident AI Cloud"]
    end

    subgraph "Core Entity: EvaluationDataset [deepeval/dataset/dataset.py]"
        DS["EvaluationDataset Object"]
        G["List[Golden]"]
        TC["List[LLMTestCase]"]
    end

    subgraph "Execution"
        EVAL["evaluate() [deepeval/evaluate/evaluate.py]"]
    end

    CSV -->|"pull()"| DS
    Confident -->|"pull()"| DS
    DS --> G
    G -->|"convert"| TC
    TC --> EVAL
```
**Sources:** [deepeval/dataset/dataset.py:69-108](), [deepeval/evaluate/evaluate.py:157-182]()

---

## Tracing and Spans

**Tracing** is used for component-level evaluation and observability [deepeval/tracing/tracing.py:1-20]().

- **Trace:** Represents the entire execution path of an LLM interaction.
- **Span:** Represents a specific operation within a trace (e.g., a retrieval step or an LLM call).

The `TraceManager` tracks the lifecycle of these entities, allowing metrics to target specific internal components of a system [deepeval/dataset/dataset.py:54-55]().

**Natural Language Space to Code Entity Space: Tracing Lifecycle**
```mermaid
graph TD
    subgraph "Natural Language Action"
        Start_NL["User initiates request"]
        Step_NL["Retriever fetches context"]
        End_NL["LLM generates final answer"]
    end

    subgraph "Code Entity: Tracing System [deepeval/tracing/tracing.py]"
        TM["trace_manager [deepeval/tracing/__init__.py]"]
        LS["LlmSpan [deepeval/tracing/tracing.py]"]
        RS["RetrieverSpan [deepeval/tracing/tracing.py]"]
        BS["BaseSpan [deepeval/tracing/tracing.py]"]
    end

    Start_NL --> TM
    Step_NL --> RS
    End_NL --> LS
    RS --> BS
    LS --> BS
    BS --> TM
```
**Sources:** [deepeval/dataset/dataset.py:54-55](), [deepeval/evaluate/utils.py:160-186]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_integrations.yml](.github/workflows/test_integrations.yml)
- [.gitignore](.gitignore)
- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [deepeval/__init__.py](deepeval/__init__.py)
- [deepeval/_version.py](deepeval/_version.py)
- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/compare.py](deepeval/evaluate/compare.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/integrations/pydantic_ai/__init__.py](deepeval/integrations/pydantic_ai/__init__.py)
- [deepeval/integrations/pydantic_ai/instrumentator.py](deepeval/integrations/pydantic_ai/instrumentator.py)
- [deepeval/integrations/pydantic_ai/otel.py](deepeval/integrations/pydantic_ai/otel.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/plugins/plugin.py](deepeval/plugins/plugin.py)
- [deepeval/telemetry.py](deepeval/telemetry.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/tracing/__init__.py](deepeval/tracing/__init__.py)
- [deepeval/tracing/api.py](deepeval/tracing/api.py)
- [deepeval/tracing/context.py](deepeval/tracing/context.py)
- [deepeval/tracing/integrations.py](deepeval/tracing/integrations.py)
- [deepeval/tracing/otel/exporter.py](deepeval/tracing/otel/exporter.py)
- [deepeval/tracing/otel/utils.py](deepeval/tracing/otel/utils.py)
- [deepeval/tracing/tracing.py](deepeval/tracing/tracing.py)
- [deepeval/tracing/types.py](deepeval/tracing/types.py)
- [deepeval/tracing/utils.py](deepeval/tracing/utils.py)
- [deepeval/utils.py](deepeval/utils.py)
- [docs/lib/authors.ts](docs/lib/authors.ts)
- [docs/lib/blog-categories.ts](docs/lib/blog-categories.ts)
- [docs/lib/cn.ts](docs/lib/cn.ts)
- [docs/lib/contributors.ts](docs/lib/contributors.ts)
- [docs/lib/generated/repo-contributors.json](docs/lib/generated/repo-contributors.json)
- [docs/lib/remark-admonitions.ts](docs/lib/remark-admonitions.ts)
- [docs/lib/section.tsx](docs/lib/section.tsx)
- [docs/scripts/generate-contributors.mjs](docs/scripts/generate-contributors.mjs)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/test_confident/test_compare.py](tests/test_confident/test_compare.py)
- [tests/test_core/test_tracing/example_e2e_trace_evals.py](tests/test_core/test_tracing/example_e2e_trace_evals.py)
- [tests/test_integrations/test_exporter/readable_spans.py](tests/test_integrations/test_exporter/readable_spans.py)
- [tests/test_integrations/test_exporter/test_pydantic_ai.py](tests/test_integrations/test_exporter/test_pydantic_ai.py)
- [tests/test_integrations/test_langgraph/apps/main.py](tests/test_integrations/test_langgraph/apps/main.py)
- [tests/test_integrations/test_langgraph/test_create_task.py](tests/test_integrations/test_langgraph/test_create_task.py)

</details>



## Purpose and Scope

This document describes the overall architecture of DeepEval, explaining how the major subsystems interact to provide LLM evaluation capabilities. It covers the structural organization of components, their responsibilities, and implementation-level data flows. For specific implementation details:
- Installation and environment setup, see [1.1 Installation and Setup]()
- Core concepts and terminology, see [1.2 Key Concepts]()
- Evaluation execution mechanics, see [2 Core Evaluation System]()
- Tracing implementation details, see [5 Tracing and Observability]()

**Sources:** [README.md:59-62](), [pyproject.toml:1-10](), [deepeval/_version.py:1-1]()

---

## System Overview

DeepEval is organized as a layered evaluation framework with six primary subsystems. The architecture follows a clear separation between user-facing entry points, core evaluation logic, data management, metrics evaluation, model abstraction, and observability.

**Overall System Architecture**

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["deepeval CLI<br/>deepeval.cli.main:app"]
        PytestPlugin["Pytest Plugin<br/>deepeval.plugins.plugin"]
    end
    
    subgraph "Evaluation Core"
        TestCase["Test Cases<br/>LLMTestCase<br/>ConversationalTestCase"]
        Dataset["EvaluationDataset<br/>Goldens + Test Cases"]
        Metrics["Metrics Library<br/>BaseMetric<br/>deepeval.metrics"]
        Evaluate["evaluate()<br/>assert_test()<br/>deepeval.evaluate.evaluate"]
    end
    
    subgraph "Data Generation"
        Synthesizer["Synthesizer<br/>deepeval.synthesizer.synthesizer"]
        ContextGen["ContextGenerator<br/>deepeval.synthesizer.context_generator"]
    end
    
    subgraph "Tracing & Observability"
        TraceManager["TraceManager<br/>deepeval.tracing.tracing"]
        Observer["@observe decorator<br/>deepeval.tracing.tracing"]
        OTelExport["OpenTelemetry<br/>ConfidentSpanExporter"]
    end
    
    subgraph "Model Integration"
        InitModel["initialize_model()<br/>deepeval.models.utils"]
        Providers["LLM Providers<br/>DeepEvalBaseLLM<br/>deepeval.models"]
    end
    
    subgraph "Persistence & API"
        TestRunMgr["TestRunManager<br/>global_test_run_manager<br/>deepeval.test_run.test_run"]
        Cache["TestRunCacheManager<br/>global_test_run_cache_manager"]
        ConfidentAPI["Confident AI Platform<br/>deepeval.confident.api"]
    end
    
    CLI --> PytestPlugin
    CLI --> Evaluate
    CLI --> InitModel
    
    PytestPlugin --> Evaluate
    
    Dataset --> TestCase
    Dataset --> Synthesizer
    
    Evaluate --> TestCase
    Evaluate --> Metrics
    Evaluate --> TraceManager
    
    Metrics --> InitModel
    Metrics --> Providers
    
    Observer --> TraceManager
    OTelExport --> TraceManager
    
    Evaluate --> TestRunMgr
    TestRunMgr --> Cache
    TestRunMgr --> ConfidentAPI
    
    Dataset --> ConfidentAPI
    TraceManager --> ConfidentAPI
```

**Key Architectural Principles:**

| Principle | Implementation | Code Entities |
|-----------|----------------|---------------|
| **Modularity** | Each subsystem operates independently with well-defined interfaces | `BaseMetric` [deepeval/metrics/base_metric.py:11-15](), `DeepEvalBaseLLM` [deepeval/models/base_model.py:7-10]() |
| **Pluggability** | Custom metrics, models, and integrations through base classes | Inherit `BaseMetric`, implement `DeepEvalBaseLLM` [deepeval/models/base_model.py:7-10]() |
| **Pytest Native** | Deep integration with pytest via plugin system | `pytest11` entry point [pyproject.toml:15-16](), `deepeval.plugins.plugin` [deepeval/plugins/plugin.py:1-51]() |
| **Asynchronous Execution** | Support for parallel metric execution and async evaluation | `get_or_create_event_loop` [deepeval/utils.py:192-203](), `nest_asyncio` [deepeval/utils.py:10-10]() |
| **Model Abstraction** | Unified interface for multiple LLM providers | `DeepEvalBaseLLM` [deepeval/models/base_model.py:7-10](), `initialize_model()` [deepeval/models/utils.py:15-20]() |

**Sources:** [pyproject.toml:1-47](), [deepeval/plugins/plugin.py:1-51](), [deepeval/utils.py:192-203](), [deepeval/evaluate/evaluate.py:35-45]()

---

## Core Subsystem Architecture

### 1. Evaluation Execution & Test Run Management

The execution core centers around the `evaluate()` and `assert_test()` functions. These functions orchestrate the interaction between test cases, metrics, and the persistence layer.

**Evaluation Execution Flow**

```mermaid
sequenceDiagram
    participant User as User Code
    participant Eval as deepeval.evaluate.evaluate
    participant Metrics as deepeval.metrics
    participant TRM as global_test_run_manager
    participant Cache as global_test_run_cache_manager

    User->>Eval: evaluate(test_cases, metrics)
    Eval->>TRM: create_test_run()
    loop For each TestCase
        Eval->>Cache: check_cache(test_case, metric)
        alt Cache Miss
            Eval->>Metrics: measure(test_case)
            Metrics-->>Eval: score, reason
            Eval->>Cache: update_cache()
        else Cache Hit
            Cache-->>Eval: cached_result
        end
        Eval->>TRM: add_test_case(api_test_case)
    end
    Eval->>TRM: wrap_up_test_run()
    TRM->>TRM: save_to_disk()
    TRM->>TRM: post_test_run() (to Confident AI)
```

| Component | Code Entity | Responsibility |
|-----------|-------------|----------------|
| **Execution Engine** | `deepeval.evaluate.evaluate` | Orchestrates metric measurement, progress bars, and result aggregation [deepeval/evaluate/evaluate.py:100-150](). |
| **Result Persistence** | `TestRun` | Pydantic model representing the state of an evaluation session [deepeval/test_run/test_run.py:143-168](). |
| **Global Manager** | `global_test_run_manager` | Singleton managing the lifecycle of `TestRun` objects across multiple `evaluate` calls [deepeval/test_run/__init__.py:1-5](). |
| **Caching** | `global_test_run_cache_manager` | Handles disk-based caching of metric results to prevent redundant LLM calls [deepeval/test_run/cache.py:33-33](). |

**Sources:** [deepeval/evaluate/evaluate.py:100-150](), [deepeval/test_run/test_run.py:143-212](), [deepeval/test_run/cache.py:33-33]()

---

### 2. Tracing & Observability Architecture

DeepEval's tracing system captures the internal execution flow of LLM applications. It uses a singleton `TraceManager` to manage the lifecycle of traces and spans, and integrates with OpenTelemetry.

**Tracing Component Map**

```mermaid
graph TB
    subgraph "Code Entry Points"
        Observe["@observe decorator"]
        TraceContext["current_trace_context"]
        SpanContext["current_span_context"]
    end
    
    subgraph "Core Logic"
        TM["TraceManager<br/>deepeval.tracing.tracing:170"]
        Queue["_trace_queue<br/>threading.Queue"]
        Worker["_worker_thread<br/>Background Poster"]
    end
    
    subgraph "OTel Integration"
        Exporter["ConfidentSpanExporter<br/>deepeval.tracing.otel.exporter:96"]
        Forest["_build_span_forest"]
    end
    
    subgraph "Data Entities"
        Trace["Trace Object"]
        BaseSpan["BaseSpan"]
        LlmSpan["LlmSpan"]
        ToolSpan["ToolSpan"]
    end
    
    Observe --> TM
    Exporter --> TM
    TM --> Trace
    Trace --> BaseSpan
    BaseSpan --> LlmSpan
    BaseSpan --> ToolSpan
    
    TM --> Queue
    Queue --> Worker
    Worker --> ConfidentAPI["Confident AI API"]
```

**Key Tracing Classes:**
- `TraceManager`: Central registry for active traces and spans. It manages background threads for asynchronous trace posting to Confident AI [deepeval/tracing/tracing.py:170-212]().
- `_ObservedAsyncGenIter`: A specialized wrapper for async generators to ensure spans are closed correctly even if an async loop is abandoned [deepeval/tracing/tracing.py:93-169]().
- `ConfidentSpanExporter`: Implements the OpenTelemetry `SpanExporter` interface to bridge OTel spans into the DeepEval `TraceManager` [deepeval/tracing/otel/exporter.py:96-124]().
- `Trace`: Container for a root-level execution event, holding a tree of `BaseSpan` objects [deepeval/tracing/types.py:134-150]().

**Sources:** [deepeval/tracing/tracing.py:93-212](), [deepeval/tracing/otel/exporter.py:96-162](), [deepeval/tracing/types.py:134-150]()

---

### 3. Pytest Integration & Plugin System

DeepEval leverages the `pytest` hook system to automate evaluation during CI/CD.

**Pytest Lifecycle Hooks:**

| Hook | File:Lines | Responsibility |
|------|------------|----------------|
| `pytest_addoption` | [deepeval/plugins/plugin.py:10-17]() | Registers custom CLI flags like `--identifier`. |
| `pytest_sessionstart` | [deepeval/plugins/plugin.py:19-29]() | Initializes the global `TestRun` and sets up disk persistence. |
| `pytest_runtest_protocol` | [deepeval/plugins/plugin.py:31-36]() | Sets environment variables to associate `evaluate()` calls with specific pytest node IDs. |
| `pytest_terminal_summary` | [deepeval/plugins/plugin.py:46-51]() | Provides a summary of results in the console. |

**Sources:** [deepeval/plugins/plugin.py:1-51](), [pyproject.toml:15-16]()

---

### 4. Integration and CI/CD Architecture

DeepEval maintains broad compatibility with LLM orchestration frameworks. These integrations are validated via specialized CI jobs that install optional dependency groups.

**Integration Testing Matrix:**

| Integration | Dependency Group | CI Job |
|-------------|------------------|--------|
| **LangChain** | `langchain` | `langchain` [.github/workflows/test_integrations.yml:17-57]() |
| **CrewAI** | `integrations` | `crewai` [.github/workflows/test_integrations.yml:61-99]() |
| **Pydantic AI** | `integrations` | `pydantic-ai` [.github/workflows/test_integrations.yml:103-137]() |
| **LlamaIndex** | `integrations` | `llama-index` [.github/workflows/test_integrations.yml:141-175]() |
| **OpenAI Agents**| `integrations` | `openai-agents` [.github/workflows/test_integrations.yml:179-213]() |

**Sources:** [.github/workflows/test_integrations.yml:1-213](), [pyproject.toml:98-126]()

---

## Technical Data Flow

### Metric Evaluation Lifecycle

1. **Instantiation**: A metric (e.g., `FaithfulnessMetric`) is created. It inherits from `BaseMetric` [deepeval/metrics/base_metric.py:11-15]().
2. **Measurement**: During `evaluate()`, the metric's `measure()` method is called [deepeval/evaluate/evaluate.py:100-110]().
3. **LLM Interaction**: The metric uses an LLM judge (configured via `DeepEvalBaseLLM`) to generate scores and reasons.
4. **Aggregation**: Results are converted into `MetricData` and `MetricScores` [deepeval/test_run/test_run.py:74-88]().
5. **Persistence**: The `global_test_run_manager` appends the result to the current `TestRun` [deepeval/test_run/test_run.py:170-183]().
6. **Cleanup**: Temporary data is stored in `TEMP_FILE_PATH` (`.temp_test_run_data.json`) before being finalized [deepeval/test_run/test_run.py:59-63]().

**Sources:** [deepeval/test_run/test_run.py:59-183](), [deepeval/evaluate/evaluate.py:100-150](), [deepeval/constants.py:34-34]()

---

# Page: Core Evaluation System

# Core Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/cli/inspect.py](deepeval/cli/inspect.py)
- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/__init__.py](deepeval/evaluate/__init__.py)
- [deepeval/evaluate/configs.py](deepeval/evaluate/configs.py)
- [deepeval/evaluate/console_report.py](deepeval/evaluate/console_report.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/inspect_prompt.py](deepeval/evaluate/inspect_prompt.py)
- [deepeval/evaluate/local_store.py](deepeval/evaluate/local_store.py)
- [deepeval/evaluate/types.py](deepeval/evaluate/types.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/inspect/__init__.py](deepeval/inspect/__init__.py)
- [deepeval/inspect/__main__.py](deepeval/inspect/__main__.py)
- [deepeval/inspect/app.py](deepeval/inspect/app.py)
- [deepeval/inspect/fixtures/test_run_sample.json](deepeval/inspect/fixtures/test_run_sample.json)
- [deepeval/inspect/loader.py](deepeval/inspect/loader.py)
- [deepeval/inspect/styles.tcss](deepeval/inspect/styles.tcss)
- [deepeval/inspect/widgets/_styling.py](deepeval/inspect/widgets/_styling.py)
- [deepeval/inspect/widgets/details.py](deepeval/inspect/widgets/details.py)
- [deepeval/inspect/widgets/span_tree.py](deepeval/inspect/widgets/span_tree.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/utils.py](deepeval/utils.py)
- [tests/test_core/test_evaluation/test_console_report.py](tests/test_core/test_evaluation/test_console_report.py)

</details>



## Purpose and Scope

The Core Evaluation System is the central orchestration layer of DeepEval that executes metrics against test cases, manages test run state, and persists results. It coordinates the evaluation lifecycle from initialization through metric execution to final result storage. This document covers the execution engine, test run management, and result persistence mechanisms.

For detailed information about test case structures and validation, see [Test Cases and Data Structures](#2.1). For metric execution specifics, see [Evaluation Execution](#2.2). For test run lifecycle management, see [Test Run Management](#2.3). For caching mechanisms, see [Caching System](#2.4).

---

## Architecture Overview

The evaluation system follows a layered architecture where entry points (CLI, API, direct function calls) feed into the execution engine, which coordinates metrics evaluation, manages test run state, and handles persistence.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["deepeval test run"]
        EvalFunc["evaluate()<br/>deepeval/evaluate/evaluate.py:157"]
        AssertFunc["assert_test()<br/>deepeval/evaluate/evaluate.py:66"]
    end
    
    subgraph "Execution Engine"
        ExecuteTC["execute_test_cases()<br/>deepeval/evaluate/execute.py"]
        AExecuteTC["a_execute_test_cases()<br/>deepeval/evaluate/execute.py"]
        ExecuteMetric["_execute_metric()<br/>deepeval/evaluate/execute.py"]
    end
    
    subgraph "Test Run Management"
        TRM["TestRunManager<br/>deepeval/test_run/test_run.py:435"]
        TR["TestRun<br/>deepeval/test_run/test_run.py:143"]
        CreateRun["create_test_run()"]
        UpdateRun["update_test_run()"]
        WrapUpRun["wrap_up_test_run()"]
    end
    
    subgraph "Caching Layer"
        CacheManager["TestRunCacheManager<br/>deepeval/test_run/cache.py:105"]
        CachedRun["CachedTestRun<br/>deepeval/test_run/cache.py:79"]
        CacheGet["get_cached_test_case()"]
        CachePut["cache_test_case()"]
    end
    
    subgraph "Persistence"
        TempFile["TEMP_FILE_PATH<br/>deepeval/test_run/test_run.py:59"]
        FinalFile["LATEST_TEST_RUN_FILE_PATH<br/>deepeval/test_run/test_run.py:60"]
        TempCache["TEMP_CACHE_FILE_NAME<br/>deepeval/test_run/cache.py:35"]
        PermanentCache["CACHE_FILE_NAME<br/>deepeval/test_run/cache.py:34"]
        ConfidentAPI["Api<br/>deepeval/confident/api.py"]
    end
    
    EvalFunc --> ExecuteTC
    EvalFunc --> AExecuteTC
    AssertFunc --> ExecuteTC
    AssertFunc --> AExecuteTC
    
    ExecuteTC --> TRM
    AExecuteTC --> TRM
    ExecuteTC --> ExecuteMetric
    
    TRM --> TR
    TRM --> CreateRun
    TRM --> UpdateRun
    TRM --> WrapUpRun
    
    CacheManager --> CachedRun
    CacheManager --> CacheGet
    CacheManager --> CachePut
    
    CreateRun --> TempFile
    UpdateRun --> TempFile
    WrapUpRun --> FinalFile
    WrapUpRun --> ConfidentAPI
    
    CachePut --> TempCache
    CachePut --> PermanentCache
```

**Sources**: [deepeval/evaluate/evaluate.py:66-212](), [deepeval/test_run/test_run.py:59-168](), [deepeval/test_run/test_run.py:435-941](), [deepeval/test_run/cache.py:34-105]()

---

## Execution Modes

DeepEval supports multiple execution modes to accommodate different use cases and performance requirements.

### Synchronous vs Asynchronous Execution

| Mode | Entry Function | Use Case | Concurrency |
|------|---------------|----------|-------------|
| Synchronous | `execute_test_cases()` | Sequential evaluation, debugging | Single-threaded |
| Asynchronous | `a_execute_test_cases()` | Parallel evaluation, production | Configurable via `AsyncConfig` |

The async mode uses `asyncio` to execute test cases in parallel, often utilized by `evaluate()` when `run_async` is enabled in `AsyncConfig` [deepeval/evaluate/evaluate.py:200-212]().

### Evaluation Types

**LLM Test Cases**: Evaluates single-turn interactions using `LLMTestCase` [deepeval/test_case/llm_test_case.py:202-230]().
- Entry: `evaluate()` with a list of `LLMTestCase` objects.
- Flow: Input → Metric execution → Result aggregation.

**Conversational Test Cases**: Evaluates multi-turn interactions using `ConversationalTestCase` [deepeval/test_case/conversational_test_case.py:173-195]().
- Entry: `evaluate()` with a list of `ConversationalTestCase` objects.
- Flow: Sequence of `Turn` objects → Metric execution on specific turns or full conversation.

**Sources**: [deepeval/evaluate/evaluate.py:157-182](), [deepeval/test_case/llm_test_case.py:202-230](), [deepeval/test_case/conversational_test_case.py:173-195]()

---

## Test Run Lifecycle

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Created: "create_test_run()"
    Created --> Executing: "execute_test_cases()"
    Executing --> Executing: "update_test_run()"
    Executing --> Finalizing: "All test cases complete"
    Finalizing --> Persisted: "wrap_up_test_run()"
    Persisted --> [*]
    
    note right of Created
        TestRun initialized
        Saved to TEMP_FILE_PATH
    end note
    
    note right of Executing
        For each test case:
        1. Check cache
        2. Execute metrics
        3. Update TestRun
        4. Save to disk
    end note
    
    note right of Finalizing
        1. Aggregate scores
        2. Calculate pass/fail counts
    end note
    
    note right of Persisted
        Saved to:
        - LATEST_TEST_RUN_FILE_PATH
        - Confident AI (if configured)
    end note
```

### Creation and Update

The `TestRunManager` manages the lifecycle. `create_test_run()` initializes the `TestRun` [deepeval/test_run/test_run.py:451-471](). During execution, `update_test_run()` is called after each test case to append results to the `test_cases` or `conversational_test_cases` lists [deepeval/test_run/test_run.py:538-589]().

### Finalization

The `wrap_up_test_run()` method aggregates final results, calculates `test_passed` and `test_failed` counts, and handles persistence to disk and the cloud [deepeval/test_run/test_run.py:787-941]().

**Sources**: [deepeval/test_run/test_run.py:435-941]()

---

## Result Aggregation and Storage

### In-Memory State Management

The `TestRun` object accumulates all evaluation data [deepeval/test_run/test_run.py:143-168]():

- `test_cases`: List of `LLMApiTestCase` [deepeval/test_run/api.py:9-52]().
- `conversational_test_cases`: List of `ConversationalApiTestCase` [deepeval/test_run/api.py:108-126]().
- `metrics_scores`: Aggregated metric statistics [deepeval/test_run/test_run.py:83-88]().
- `evaluation_cost`: Cumulative cost across all metrics [deepeval/test_run/test_run.py:166]().

### Persistence Strategy

DeepEval uses several files for storage in the `.deepeval` directory:

| File | Purpose |
|------|---------|
| `TEMP_FILE_PATH` | Stores intermediate results during a run [deepeval/test_run/test_run.py:59](). |
| `LATEST_TEST_RUN_FILE_PATH` | Stores the final summary of the most recent run [deepeval/test_run/test_run.py:60](). |
| `CACHE_FILE_NAME` | Stores cached metric results to avoid re-evaluation [deepeval/test_run/cache.py:34](). |

### Cloud Synchronization

If configured, `send_test_run()` pushes the completed `TestRun` to Confident AI using the `Api` class [deepeval/test_run/test_run.py:943-1055]().

**Sources**: [deepeval/test_run/test_run.py:59-168](), [deepeval/test_run/cache.py:34-40](), [deepeval/test_run/api.py:9-126]()

---

## Key Classes and Entry Points

### Evaluation Logic

| Entity | Role | Location |
|----------|---------|----------|
| `evaluate()` | Main entry point for running multiple test cases | [deepeval/evaluate/evaluate.py:157]() |
| `assert_test()` | Entry point for single test case assertions | [deepeval/evaluate/evaluate.py:66]() |
| `TestRunManager` | Orchestrates the creation and updating of test runs | [deepeval/test_run/test_run.py:435]() |
| `TestRun` | Pydantic model representing the evaluation state | [deepeval/test_run/test_run.py:143]() |
| `TestRunCacheManager` | Manages reading/writing metric results to cache | [deepeval/test_run/cache.py:105]() |

### Data Transfer Objects (API Space)

| Class | Description | Location |
|-------|-------------|----------|
| `LLMApiTestCase` | Serialized version of `LLMTestCase` for persistence | [deepeval/test_run/api.py:9]() |
| `ConversationalApiTestCase` | Serialized version of `ConversationalTestCase` | [deepeval/test_run/api.py:108]() |
| `MetricData` | Contains score, reason, and metadata for a metric | [deepeval/test_run/api.py:5]() |

**Sources**: [deepeval/evaluate/evaluate.py:66-212](), [deepeval/test_run/test_run.py:143-435](), [deepeval/test_run/api.py:5-108](), [deepeval/test_run/cache.py:105]()

---

# Page: Test Cases and Data Structures

# Test Cases and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/utils.py](deepeval/utils.py)
- [tests/test_core/test_test_case/test_multi_turn/test_conversational_test_case.py](tests/test_core/test_test_case/test_multi_turn/test_conversational_test_case.py)
- [tests/test_core/test_test_case/test_multi_turn/test_turn.py](tests/test_core/test_test_case/test_multi_turn/test_turn.py)
- [tests/test_core/test_test_case/test_multi_turn/test_utils.py](tests/test_core/test_test_case/test_multi_turn/test_utils.py)
- [tests/test_core/test_test_case/test_single_turn.py](tests/test_core/test_test_case/test_single_turn.py)

</details>



## Overview

This document describes the core data structures used to represent evaluation inputs and outputs in DeepEval. It covers the primary test case types (`LLMTestCase`, `ConversationalTestCase`, and `ArenaTestCase`), their validation logic, multimodal support via `MLLMImage`, tool calling with `ToolCall`, and related structures like `Golden` and `Turn`.

DeepEval represents LLM interactions as atomic units of evaluation. An **LLM interaction** is any discrete exchange of information between components of an LLM system, ranging from a full user request to a single internal step.

---

## Test Case Types

DeepEval provides three primary test case types to support different evaluation scenarios. These are Pydantic `BaseModel` subclasses that encapsulate inputs, outputs, and context needed to evaluate LLM systems.

### LLMTestCase

`LLMTestCase` [deepeval/test_case/llm_test_case.py:301-544]() represents a single-turn evaluation scenario. It is the most commonly used test case type and supports both text and multimodal inputs/outputs.

**Core Fields:**

| Field | Type | Serialization Alias | Purpose |
|-------|------|---------------------|---------|
| `input` | `str` | - | Input prompt or query (required) |
| `actual_output` | `Optional[str]` | `actualOutput` | Actual response from the LLM |
| `expected_output` | `Optional[str]` | `expectedOutput` | Ideal/reference response |
| `context` | `Optional[List[str]]` | - | Supporting context provided to the LLM |
| `retrieval_context` | `Optional[List[str]]` | `retrievalContext` | Documents retrieved by a RAG system |
| `tools_called` | `Optional[List[ToolCall]]` | `toolsCalled` | Tools/functions the LLM called |
| `expected_tools` | `Optional[List[ToolCall]]` | `expectedTools` | Expected tool calls for evaluation |
| `metadata` | `Optional[Dict]` | `metadata` | Custom metadata |

**Performance and Metadata Fields:**

| Field | Type | Serialization Alias | Purpose |
|-------|------|---------------------|---------|
| `token_cost` | `Optional[float]` | `tokenCost` | Token usage cost |
| `completion_time` | `Optional[float]` | `completionTime` | Response generation time |
| `comments` | `Optional[str]` | - | Human annotations |
| `name` | `Optional[str]` | - | Test case identifier |
| `tags` | `Optional[List[str]]` | - | Categorization tags |

Sources: [deepeval/test_case/llm_test_case.py:301-373]()

### ConversationalTestCase

`ConversationalTestCase` [deepeval/test_case/conversational_test_case.py:173-267]() represents multi-turn conversation scenarios where context accumulates across exchanges.

**Core Fields:**

| Field | Type | Serialization Alias | Purpose |
|-------|------|---------------------|---------|
| `turns` | `List[Turn]` | - | Ordered list of conversation turns (required) |
| `scenario` | `Optional[str]` | - | Description of the conversation scenario |
| `expected_outcome` | `Optional[str]` | `expectedOutcome` | Expected result of the conversation |
| `user_description` | `Optional[str]` | `userDescription` | User persona or context description |
| `chatbot_role` | `Optional[str]` | `chatbotRole` | Role description for the chatbot |
| `context` | `Optional[List[str]]` | - | Background context for the conversation |

**Turn Structure:**

Each `Turn` [deepeval/test_case/conversational_test_case.py:54-171]() contains:

| Field | Type | Validation Alias | Purpose |
|-------|------|-------------------------------|---------|
| `role` | `Literal["user", "assistant"]` | - | Speaker identifier (required) |
| `content` | `str` | - | Message content (required) |
| `retrieval_context` | `Optional[List[str]]` | `retrievalContext` | Documents retrieved for this turn |
| `tools_called` | `Optional[List[ToolCall]]` | `toolsCalled` | Tools invoked during this turn |

Sources: [deepeval/test_case/conversational_test_case.py:54-171]()

### ArenaTestCase

`ArenaTestCase` [deepeval/test_case/llm_test_case.py:547-564]() is used for side-by-side comparisons of multiple LLM responses (Contestants) to the same input.

**Structure:**
- `contestants`: `List[Contestant]` [deepeval/test_case/llm_test_case.py:547]()
- Each `Contestant` contains a `name`, `test_case` (`LLMTestCase`), and optional `hyperparameters` [deepeval/test_case/llm_test_case.py:553-564]().

Sources: [deepeval/test_case/llm_test_case.py:547-564]()

---

## Multimodal Support

DeepEval supports multimodal evaluation through the `MLLMImage` class and a global registry pattern. Images are embedded in test case strings using placeholders and automatically detected during validation.

### MLLMImage Class

`MLLMImage` [deepeval/test_case/llm_test_case.py:35-171]() represents image data using a dataclass.

**Initialization Rules:**
- Must provide either `url` OR both `dataBase64` and `mimeType` [deepeval/test_case/llm_test_case.py:45-48]().
- Local paths are detected and Base64-encoded automatically via `_load_base64` [deepeval/test_case/llm_test_case.py:63-71]().
- Remote URLs (must start with `http://` or `https://`) are stored as-is [deepeval/test_case/llm_test_case.py:73-76]().

**Placeholder Pattern:**
Images are represented in strings using the pattern: `[DEEPEVAL:IMAGE:<uuid>]` or `[DEEPEVAL:PDF:<uuid>]` [deepeval/test_case/llm_test_case.py:96-99](). The static method `parse_multimodal_string()` [deepeval/test_case/llm_test_case.py:140-165]() extracts images from a string using the `_MLLM_IMAGE_REGISTRY`.

Sources: [deepeval/test_case/llm_test_case.py:35-171]()

---

## Tool Support

DeepEval tracks function/tool calling via the `ToolCall` class, used by both `LLMTestCase` and `Turn` objects.

### ToolCall Class

`ToolCall` [deepeval/test_case/llm_test_case.py:217-299]() is a Pydantic model.

**Equality and Hashing:**
`ToolCall` implements custom `__eq__()` [deepeval/test_case/llm_test_case.py:228-231]() and `__hash__()` [deepeval/test_case/llm_test_case.py:253-261]() to support set operations and comparison in metrics. The `_make_hashable()` helper [deepeval/test_case/llm_test_case.py:207-233]() recursively converts unhashable types (lists, dicts) to hashable representations (tuples, frozensets).

Sources: [deepeval/test_case/llm_test_case.py:188-299](), [deepeval/metrics/tool_correctness/tool_correctness.py:18-26]()

---

## Test Case Structure Diagram

```mermaid
graph TB
    subgraph "Test Case Types"
        LTC["LLMTestCase<br/>(deepeval/test_case/llm_test_case.py)"]
        CTC["ConversationalTestCase<br/>(deepeval/test_case/conversational_test_case.py)"]
        ATC["ArenaTestCase<br/>(deepeval/test_case/llm_test_case.py)"]
    end
    
    subgraph "Supporting Structures"
        Turn["Turn<br/>(role, content, retrieval_context)"]
        TC["ToolCall<br/>(name, input_parameters, output)"]
        MI["MLLMImage<br/>(_MLLM_IMAGE_REGISTRY)"]
        Contestant["Contestant<br/>(name, test_case)"]
    end
    
    subgraph "String Content"
        Placeholder["Image Placeholder<br/>[DEEPEVAL:IMAGE:uuid]"]
    end
    
    LTC -->|"input, actual_output"| Placeholder
    LTC -->|"tools_called, expected_tools"| TC
    
    CTC -->|"turns: List[Turn]"| Turn
    ATC -->|"contestants: List[Contestant]"| Contestant
    Contestant -->|"test_case"| LTC
    
    Turn -->|"content"| Placeholder
    Turn -->|"tools_called"| TC
    
    Placeholder -.references.-> MI
    MI -.registered in.-> Registry["_MLLM_IMAGE_REGISTRY<br/>Dict[str, MLLMImage]"]
    
    style LTC fill:#f9f9f9
    style CTC fill:#f9f9f9
```

**Diagram: Test Case Structure and Relationships**

This diagram shows the relationship between core test case entities and supporting structures like `Turn`, `ToolCall`, and `MLLMImage`.

Sources: [deepeval/test_case/llm_test_case.py:301-564](), [deepeval/test_case/conversational_test_case.py:54-267]()

---

## API Representations and Data Flow

Test cases are converted to API-compatible representations before being sent to Confident AI or processed by the evaluation engine.

### Data Flow: Test Cases to API Representations

```mermaid
graph LR
    subgraph "Input Layer"
        Golden["Golden / ConversationalGolden"]
        UserCode["User-created test cases"]
    end
    
    subgraph "Test Case Layer"
        LTC["LLMTestCase"]
        CTC["ConversationalTestCase"]
    end
    
    subgraph "API Layer"
        LATC["LLMApiTestCase<br/>(deepeval/test_run/api.py)"]
        CATC["ConversationalApiTestCase<br/>(deepeval/test_run/api.py)"]
    end
    
    subgraph "Result Layer"
        TR["TestResult<br/>(deepeval/evaluate/types.py)"]
        MD["MetricData[]"]
    end
    
    Golden -->|"convert_goldens_to_test_cases()"| LTC
    Golden -->|"convert_convo_goldens_to_convo_test_cases()"| CTC
    UserCode --> LTC
    UserCode --> CTC
    
    LTC -->|"API mapping"| LATC
    CTC -->|"API mapping"| CATC
    
    LATC -.attach.-> MD
    CATC -.attach.-> MD
    
    LATC -->|"create_test_result()"| TR
    CATC -->|"create_test_result()"| TR
```

**Diagram: Test Case Data Flow from Creation to Result**

This diagram shows how test cases flow from their source through the evaluation pipeline to final results.

Sources: [deepeval/dataset/utils.py:14-108](), [deepeval/test_run/api.py:9-148](), [deepeval/evaluate/utils.py:113-157]()

---

## Golden Records

Golden records represent reference test data stored in datasets. They serve as templates for generating test cases during evaluation.

### Golden

`Golden` [deepeval/dataset/golden.py:9-118]() mirrors `LLMTestCase`. It includes an `images_mapping` field [deepeval/dataset/golden.py:39-41]() to store multimodal data and a `_get_images_mapping()` method [deepeval/dataset/golden.py:84-117]() to extract images from string fields.

### ConversationalGolden

`ConversationalGolden` [deepeval/dataset/golden.py:120-198]() mirrors `ConversationalTestCase`. It includes a list of `Turn` objects [deepeval/dataset/golden.py:137]() and automatic multimodal detection via `set_is_multimodal` [deepeval/dataset/golden.py:147-186](), which scans the `scenario`, `expected_outcome`, and `turns` for image placeholders.

Sources: [deepeval/dataset/golden.py:9-198]()

---

## Conversion Utilities

DeepEval provides utilities in `deepeval.dataset.utils` to convert between Golden records and test cases:

- **Golden → LLMTestCase**: `convert_goldens_to_test_cases()` [deepeval/dataset/utils.py:40-63]().
- **LLMTestCase → Golden**: `convert_test_cases_to_goldens()` [deepeval/dataset/utils.py:14-37]().
- **ConversationalGolden → ConversationalTestCase**: `convert_convo_goldens_to_convo_test_cases()` [deepeval/dataset/utils.py:87-108]().
- **ConversationalTestCase → ConversationalGolden**: `convert_convo_test_cases_to_convo_goldens()` [deepeval/dataset/utils.py:66-84]().

### Turn Serialization
- **format_turns()**: Serializes a list of `Turn` objects to a JSON string, handling nested Pydantic models like `ToolCall` and MCP calls via `model_dump` [deepeval/dataset/utils.py:121-163]().
- **parse_turns()**: Deserializes a JSON string or list back into `Turn` objects using `Turn.model_validate()` [deepeval/dataset/utils.py:165-198]().

Sources: [deepeval/dataset/utils.py:14-198]()

---

## Validation Logic

### LLMTestCase Validation
The `validate_input()` validator [deepeval/test_case/llm_test_case.py:409-514]() ensures correct types for `input`, `actual_output`, and context fields. It also validates MCP (Model Context Protocol) objects like `MCPServer` and `MCPToolCall` [deepeval/test_case/llm_test_case.py:464-514]().

### ConversationalTestCase Validation
The `validate_input()` validator [deepeval/test_case/conversational_test_case.py:200-235]() ensures the `turns` list is not empty and validates MCP server configurations. It also auto-converts turn dictionaries into `Turn` objects using `Turn.model_validate()` [deepeval/test_case/conversational_test_case.py:223-231]().

Sources: [deepeval/test_case/llm_test_case.py:409-514](), [deepeval/test_case/conversational_test_case.py:200-235]()

---

# Page: Evaluation Execution

# Evaluation Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/cli/generate/__init__.py](deepeval/cli/generate/__init__.py)
- [deepeval/cli/generate/command.py](deepeval/cli/generate/command.py)
- [deepeval/cli/generate/utils.py](deepeval/cli/generate/utils.py)
- [deepeval/cli/inspect.py](deepeval/cli/inspect.py)
- [deepeval/cli/test/__init__.py](deepeval/cli/test/__init__.py)
- [deepeval/cli/test/command.py](deepeval/cli/test/command.py)
- [deepeval/config/dotenv_handler.py](deepeval/config/dotenv_handler.py)
- [deepeval/config/utils.py](deepeval/config/utils.py)
- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/__init__.py](deepeval/evaluate/__init__.py)
- [deepeval/evaluate/configs.py](deepeval/evaluate/configs.py)
- [deepeval/evaluate/console_report.py](deepeval/evaluate/console_report.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/execute/agentic.py](deepeval/evaluate/execute/agentic.py)
- [deepeval/evaluate/execute/loop.py](deepeval/evaluate/execute/loop.py)
- [deepeval/evaluate/execute/trace_scope.py](deepeval/evaluate/execute/trace_scope.py)
- [deepeval/evaluate/inspect_prompt.py](deepeval/evaluate/inspect_prompt.py)
- [deepeval/evaluate/local_store.py](deepeval/evaluate/local_store.py)
- [deepeval/evaluate/types.py](deepeval/evaluate/types.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/inspect/__init__.py](deepeval/inspect/__init__.py)
- [deepeval/inspect/__main__.py](deepeval/inspect/__main__.py)
- [deepeval/inspect/app.py](deepeval/inspect/app.py)
- [deepeval/inspect/fixtures/test_run_sample.json](deepeval/inspect/fixtures/test_run_sample.json)
- [deepeval/inspect/loader.py](deepeval/inspect/loader.py)
- [deepeval/inspect/styles.tcss](deepeval/inspect/styles.tcss)
- [deepeval/inspect/widgets/_styling.py](deepeval/inspect/widgets/_styling.py)
- [deepeval/inspect/widgets/details.py](deepeval/inspect/widgets/details.py)
- [deepeval/inspect/widgets/span_tree.py](deepeval/inspect/widgets/span_tree.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/utils.py](deepeval/utils.py)
- [demo_trace_scope/test_observed_app.py](demo_trace_scope/test_observed_app.py)
- [tests/test_core/test_cli/test_cli.py](tests/test_core/test_cli/test_cli.py)
- [tests/test_core/test_datasets/test_dataset.py](tests/test_core/test_datasets/test_dataset.py)
- [tests/test_core/test_drop_trace_and_span.py](tests/test_core/test_drop_trace_and_span.py)
- [tests/test_core/test_evaluation/test_console_report.py](tests/test_core/test_evaluation/test_console_report.py)
- [tests/test_core/test_evaluation/test_execute/test_error_boundary.py](tests/test_core/test_evaluation/test_execute/test_error_boundary.py)
- [tests/test_core/test_evaluation/test_trace_scope_assert_test.py](tests/test_core/test_evaluation/test_trace_scope_assert_test.py)
- [tests/test_core/test_threadpool_tracing.py](tests/test_core/test_threadpool_tracing.py)
- [tests/test_core/test_trace_memory_leak.py](tests/test_core/test_trace_memory_leak.py)
- [tests/test_core/test_tracing/test_generators/test_fastapi_streaming_repro.py](tests/test_core/test_tracing/test_generators/test_fastapi_streaming_repro.py)
- [tests/test_core/test_tracing/test_integration/test_dataset_iterator.py](tests/test_core/test_tracing/test_integration/test_dataset_iterator.py)
- [tests/test_core/test_tracing/test_integration/test_execute_integration.py](tests/test_core/test_tracing/test_integration/test_execute_integration.py)

</details>



## Purpose and Scope

This document covers the evaluation execution system in DeepEval, which orchestrates the running of test cases against metrics and produces evaluation results. It explains the two primary entry points (`evaluate()` and `assert_test()`), execution modes (synchronous, asynchronous, and trace-scoped), the execution pipeline, error handling, and the local results store including the `deepeval inspect` TUI.

For information about test case data structures, see [Test Cases and Data Structures](2.1). For test run lifecycle management and result persistence, see [Test Run Management](2.3). For metric result caching, see [Caching System](2.4).

---

## Entry Points

DeepEval provides two primary functions for executing evaluations:

### evaluate()

The `evaluate()` function is the main entry point for batch evaluation of multiple test cases against a set of metrics. It is defined in `deepeval/evaluate/evaluate.py`.

**Function Signature:**
```python
def evaluate(
    test_cases: Union[List[LLMTestCase], List[ConversationalTestCase]],
    metrics: Optional[Union[List[BaseMetric], List[BaseConversationalMetric]]] = None,
    metric_collection: Optional[str] = None,
    hyperparameters: Optional[Dict[str, Union[str, int, float, Prompt]]] = None,
    identifier: Optional[str] = None,
    async_config: Optional[AsyncConfig] = AsyncConfig(),
    display_config: Optional[DisplayConfig] = DisplayConfig(),
    cache_config: Optional[CacheConfig] = CacheConfig(),
    error_config: Optional[ErrorConfig] = ErrorConfig(),
) -> EvaluationResult
```

**Key Characteristics:**
- Accepts a list of test cases and a list of metrics [deepeval/evaluate/evaluate.py:158-164]().
- Alternatively, accepts a `metric_collection` identifier for evaluations configured on Confident AI [deepeval/evaluate/evaluate.py:166]().
- Returns an `EvaluationResult` containing test results, confident link, and test run ID [deepeval/evaluate/evaluate.py:176]().
- Supports both synchronous and asynchronous execution modes [deepeval/evaluate/evaluate.py:200-213]().
- Displays progress indicators and result tables by default via `EvaluationConsoleReport` [deepeval/evaluate/evaluate.py:23-35]().

**Workflow:**
1. **Validation:** Ensures test case types match metric types and parameters are valid [deepeval/evaluate/evaluate.py:177-182]().
2. **State Management:** Resets the `global_test_run_manager` unless running inside a pytest-like environment [deepeval/evaluate/evaluate.py:186-187]().
3. **Execution:** Dispatches to `a_execute_test_cases` or `execute_test_cases` based on `AsyncConfig` [deepeval/evaluate/evaluate.py:200-231]().
4. **Persistence:** Saves the test run to the local results store (`.deepeval` folder) and optionally uploads to Confident AI [deepeval/evaluate/evaluate.py:232-236]().

**Sources:** [deepeval/evaluate/evaluate.py:157-236](), [deepeval/evaluate/types.py:58-65]()

### assert_test()

The `assert_test()` function is designed for single test case evaluation, typically used within test frameworks like pytest. It raises an `AssertionError` if any metrics fail. It is defined in `deepeval/evaluate/evaluate.py`.

**Two Modes of Operation:**

1. **Traditional Mode:** `test_case` + `metrics` [deepeval/evaluate/evaluate.py:104-130]().
   - Directly evaluates a test case against metrics.
   - Example: `assert_test(test_case=LLMTestCase(...), metrics=[GEval(...)])`.

2. **Trace-Scoped Mode:** `golden` + metrics [deepeval/evaluate/evaluate.py:95-102]().
   - Reads the active trace set by the `@observe` decorator and evaluates the captured trace against a golden record.
   - This mode is used when `golden` is provided but `test_case` is not.

**Key Characteristics:**
- Raises `AssertionError` with detailed failure reasons (score, threshold, error) if metrics fail [deepeval/evaluate/evaluate.py:132-154]().
- Automatically configures caching and display settings based on the environment [deepeval/evaluate/evaluate.py:83-93]().

**Sources:** [deepeval/evaluate/evaluate.py:66-156]()

---

## Configuration System

Evaluation execution behavior is controlled through four configuration objects defined in `deepeval/evaluate/configs.py`.

### Configuration Objects

| Configuration | Purpose | Key Parameters |
|--------------|---------|----------------|
| `AsyncConfig` | Controls asynchronous execution | `run_async`, `max_concurrent`, `throttle_value` |
| `DisplayConfig` | Controls output and display | `show_indicator`, `verbose_mode` |
| `CacheConfig` | Controls metric caching | `use_cache`, `write_cache` |
| `ErrorConfig` | Controls error handling | `ignore_errors`, `skip_on_missing_params` |

**AsyncConfig** [deepeval/evaluate/configs.py:28-33]():
- `run_async: bool = True` - Enables parallel execution of test cases.
- `max_concurrent: int = 100` - Maximum concurrent executions.
- `throttle_value: float = 0` - Delay between task submissions.

**ErrorConfig** [deepeval/evaluate/configs.py:8-13]():
- `ignore_errors: bool = False` - Captures exceptions in `MetricData.error` instead of crashing.
- `skip_on_missing_params: bool = True` - Skips metrics when required test case parameters (e.g., `expected_output`) are missing.

**Sources:** [deepeval/evaluate/configs.py:1-33](), [deepeval/evaluate/evaluate.py:83-93]()

---

## Execution Modes

### Execution Mapping: Code Entity Space

The following diagram bridges the high-level execution concepts to the specific code entities in the `deepeval.evaluate` package.

```mermaid
graph TB
    subgraph "Entry_Points [deepeval/evaluate/evaluate.py]"
        E["evaluate()"]
        A["assert_test()"]
    end
    
    subgraph "Mode_Selection"
        SYNC["Synchronous Mode<br/>(async_config.run_async=False)"]
        ASYNC["Asynchronous Mode<br/>(async_config.run_async=True)"]
        TRACE["Trace-Scoped Mode<br/>(_assert_test_from_current_trace)"]
    end
    
    subgraph "Execution_Functions [deepeval/evaluate/execute/]"
        ETC["execute_test_cases()"]
        AETC["a_execute_test_cases()"]
        ATCT["_assert_test_from_current_trace()"]
    end
    
    E --> SYNC
    E --> ASYNC
    A --> SYNC
    A --> ASYNC
    A --> TRACE
    
    SYNC --> ETC
    ASYNC --> AETC
    TRACE --> ATCT
```

**Sources:** [deepeval/evaluate/evaluate.py:59-63](), [deepeval/evaluate/evaluate.py:104-130]()

### Asynchronous Execution Pipeline

The asynchronous mode uses `asyncio.gather` with a semaphore to manage concurrency.

```mermaid
flowchart TD
    Start["a_execute_test_cases()"]
    Sem["Create asyncio.Semaphore(max_concurrent)"]
    Loop["For each test_case"]
    Throttle["asyncio.sleep(throttle_value)"]
    Task["Create task: _a_execute_test_case()"]
    Gather["asyncio.gather(*tasks)"]
    
    subgraph "Per_Case_Execution"
        MetricLoop["For each metric"]
        ExecMetric["_execute_metric()"]
        Cache["Update TestRunCacheManager"]
    end
    
    Start --> Sem
    Sem --> Loop
    Loop --> Throttle
    Throttle --> Task
    Task --> Gather
    Gather --> MetricLoop
    MetricLoop --> ExecMetric
    ExecMetric --> Cache
```

**Sources:** [deepeval/evaluate/execute/loop.py:562-808](), [deepeval/evaluate/execute/loop.py:919-1070]()

---

## Local Results Store and TUI

DeepEval persists all evaluation results locally to enable offline inspection and debugging.

### Results Folder
By default, results are stored in the `.deepeval` directory (defined as `HIDDEN_DIR` in `deepeval/constants.py`).
- **Latest Run:** `.latest_run_full.json` stores the complete payload of the most recent evaluation [deepeval/test_run/test_run.py:62]().
- **Temp Data:** `.temp_test_run_data.json` is used to accumulate results during a run [deepeval/test_run/test_run.py:59]().
- **Cache:** `.deepeval-cache.json` stores metric scores to avoid redundant LLM calls [deepeval/test_run/cache.py:34]().

### Deepeval Inspect TUI
The `deepeval inspect` command launches a Terminal User Interface (TUI) to browse local test runs.
- **Implementation:** Built using the `textual` framework [deepeval/cli/inspect.py:1-20]().
- **Features:** 
    - **Span Tree:** Visualizes the trace hierarchy for a specific test case [deepeval/inspect/widgets/span_tree.py:1-10]().
    - **Metric Details:** Shows scores, reasons, and verbose logs for each metric [deepeval/inspect/widgets/details.py:1-15]().
    - **Styling:** Uses custom CSS for consistent terminal rendering [deepeval/inspect/styles.tcss:1-50]().

**Sources:** [deepeval/test_run/test_run.py:59-65](), [deepeval/cli/inspect.py:1-40](), [deepeval/evaluate/local_store.py:1-20]()

---

## Error and Timeout Handling

The execution engine is designed to be resilient to network failures and long-running LLM judge calls.

1. **Metric Errors:** If `ErrorConfig.ignore_errors` is True, exceptions during `metric.measure()` are caught and stored in `MetricData.error`. The test case continues with other metrics [deepeval/evaluate/utils.py:55-68]().
2. **Missing Parameters:** The `check_llm_test_case_params` utility validates that a test case has all fields required by a metric (e.g., `ToolCorrectnessMetric` requires `tools_called` and `expected_tools`) [deepeval/metrics/tool_correctness/tool_correctness.py:65-73]().
3. **Async Timeouts:** `a_execute_test_cases` supports global and per-task timeouts to prevent hanging processes [deepeval/evaluate/execute/loop.py:707-721]().

**Sources:** [deepeval/evaluate/execute/loop.py:919-1070](), [deepeval/evaluate/utils.py:32-52](), [deepeval/metrics/tool_correctness/tool_correctness.py:27-31]()

---

# Page: Test Run Management

# Test Run Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/contextvars.py](deepeval/contextvars.py)
- [deepeval/dataset/__init__.py](deepeval/dataset/__init__.py)
- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/test_run_tracer.py](deepeval/dataset/test_run_tracer.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/utils.py](deepeval/utils.py)

</details>



## Purpose and Scope

This document covers the test run management system in DeepEval, which orchestrates the lifecycle of evaluation runs from creation through execution to final reporting. The `TestRunManager` is responsible for tracking test cases, aggregating results, displaying output, and persisting data both locally and to Confident AI.

For information about test execution logic, see [Evaluation Execution](2.2). For caching mechanisms, see [Caching System](2.4). For test case data structures, see [Test Cases and Data Structures](2.1).

**Sources:** [deepeval/test_run/test_run.py:1-1023]()

---

## Core Components

### TestRunManager Class

The `TestRunManager` singleton class coordinates all test run operations. It maintains a reference to the current `TestRun` object and handles persistence, aggregation, and display.

**Key Attributes:**
- `test_run: Optional[TestRun]` - Current test run being tracked [[deepeval/test_run/test_run.py:438]]().
- `temp_file_path: str` - Path to temporary storage file (`.deepeval/.temp_test_run_data.json`) [[deepeval/test_run/test_run.py:440]]().
- `save_to_disk: bool` - Whether to persist test run data incrementally [[deepeval/test_run/test_run.py:441]]().
- `disable_request: bool` - Flag to disable API requests [[deepeval/test_run/test_run.py:442]]().

**Key Methods:**
| Method | Purpose |
|--------|---------|
| `create_test_run()` | Initialize a new test run with optional identifier [[deepeval/test_run/test_run.py:451]](). |
| `get_test_run()` | Retrieve current test run, creating if needed [[deepeval/test_run/test_run.py:472]](). |
| `update_test_run()` | Add a test case result to the current run [[deepeval/test_run/test_run.py:538]](). |
| `wrap_up_test_run()` | Finalize run, aggregate results, display table [[deepeval/test_run/test_run.py:965]](). |
| `post_test_run()` | Upload results to Confident AI [[deepeval/test_run/test_run.py:811]](). |
| `display_results_table()` | Render formatted console output [[deepeval/test_run/test_run.py:686]](). |
| `reset()` | Clear all state for new run [[deepeval/test_run/test_run.py:444]](). |

**Sources:** [deepeval/test_run/test_run.py:435-591]()

---

### TestRun Data Structure

The `TestRun` Pydantic model holds all test case results and aggregated metrics for a single evaluation run.

"TestRun Entity Relationships"
```mermaid
classDiagram
    class TestRun {
        +str test_file
        +List~LLMApiTestCase~ test_cases
        +List~ConversationalApiTestCase~ conversational_test_cases
        +List~MetricScores~ metrics_scores
        +TraceMetricScores trace_metrics_scores
        +str identifier
        +Dict hyperparameters
        +List~PromptData~ prompts
        +int test_passed
        +int test_failed
        +float run_duration
        +float evaluation_cost
        +str dataset_alias
        +str dataset_id
        
        +add_test_case(api_test_case)
        +construct_metrics_scores()
        +calculate_test_passes_and_fails()
        +sort_test_cases()
        +save(file)
        +load(data)
    }
    
    class LLMApiTestCase {
        +str name
        +str input
        +str actual_output
        +List~MetricData~ metrics_data
        +bool success
        +float run_duration
        +TraceApi trace
    }
    
    class ConversationalApiTestCase {
        +str name
        +List~TurnApi~ turns
        +List~MetricData~ metrics_data
        +bool success
        +float run_duration
    }
    
    class MetricScores {
        +str metric
        +List~float~ scores
        +int passes
        +int fails
        +int errors
    }
    
    TestRun "1" --> "*" LLMApiTestCase
    TestRun "1" --> "*" ConversationalApiTestCase
    TestRun "1" --> "*" MetricScores
```

**Sources:** [deepeval/test_run/test_run.py:142-426](), [deepeval/test_run/api.py:9-150]()

---

### API Test Case Representations

Test cases are converted to API-compatible representations before storage and transmission.

**LLMApiTestCase** - Represents single-turn evaluations:
- Contains input, output, expected values, context [[deepeval/test_run/api.py:11-17]]().
- Holds list of `MetricData` with scores and verdicts [[deepeval/test_run/api.py:40-42]]().
- Tracks evaluation cost and run duration [[deepeval/test_run/api.py:43-44]]().
- Optional `TraceApi` for component-level tracing [[deepeval/test_run/api.py:50]]().

**ConversationalApiTestCase** - Represents multi-turn conversations:
- Contains list of `TurnApi` objects with role, content, order [[deepeval/test_run/api.py:114]]().
- Aggregates metrics across entire conversation [[deepeval/test_run/api.py:111]]().
- Tracks cumulative evaluation cost [[deepeval/test_run/api.py:113]]().

**Sources:** [deepeval/test_run/api.py:9-150]()

---

## Test Run Lifecycle

### Phase 1: Creation

"TestRun Initialization Logic"
```mermaid
flowchart TD
    Start["Evaluation Begins"] --> CheckManager{"global_test_run_manager<br/>exists?"}
    CheckManager -->|No| CreateManager["global_test_run_manager<br/>instantiated"]
    CheckManager -->|Yes| UseManager["Use existing manager"]
    CreateManager --> Reset["reset() called"]
    UseManager --> Reset
    Reset --> CreateRun["create_test_run()<br/>identifier, file_name"]
    CreateRun --> InitTestRun["TestRun object created:<br/>- empty test_cases<br/>- empty metrics_scores<br/>- identifier set"]
    InitTestRun --> SaveToDisk{"save_to_disk<br/>enabled?"}
    SaveToDisk -->|Yes| WriteTemp["save_test_run()<br/>to TEMP_FILE_PATH"]
    SaveToDisk -->|No| Ready["Ready for updates"]
    WriteTemp --> Ready
```

The test run is created at the start of evaluation, either from CLI (`deepeval test run`) or programmatically via `evaluate()` or `assert_test()`. The manager resets any previous state and initializes a new `TestRun` instance [[deepeval/test_run/test_run.py:451-470]]().

**Sources:** [deepeval/test_run/test_run.py:451-470](), [deepeval/evaluate/evaluate.py:186-188]()

---

### Phase 2: Updating During Execution

"Incremental TestRun Updates"
```mermaid
sequenceDiagram
    participant Exec as deepeval.evaluate.execute
    participant Manager as global_test_run_manager
    participant TestRun as TestRun Object
    participant Disk as File System

    loop For each test case
        Exec->>Exec: Execute metrics
        Exec->>Exec: Create api_test_case
        Exec->>Manager: update_test_run(api_test_case, test_case)
        
        alt save_to_disk enabled
            Manager->>Disk: Acquire lock on TEMP_FILE_PATH
            Manager->>Disk: Read current TestRun
            Manager->>TestRun: add_test_case(api_test_case)
            Manager->>TestRun: set_dataset_properties(test_case)
            Manager->>Disk: Write updated TestRun
            Manager->>Disk: Release lock
        else save_to_disk disabled
            Manager->>TestRun: add_test_case(api_test_case)
            Manager->>TestRun: set_dataset_properties(test_case)
        end
    end
```

As each test case completes, the execution engine calls `update_test_run()` to append results [[deepeval/test_run/test_run.py:538]](). When `save_to_disk` is enabled, the manager uses `portalocker` to safely update the temporary file with concurrent access protection [[deepeval/test_run/test_run.py:504]]().

**Key Update Operations:**
1. **Add Test Case**: Appends `LLMApiTestCase` or `ConversationalApiTestCase` to appropriate list [[deepeval/test_run/test_run.py:173-176]]().
2. **Update Evaluation Cost**: Accumulates token costs from metric evaluations [[deepeval/test_run/test_run.py:178-182]]().
3. **Set Dataset Properties**: Captures dataset alias and ID from test case metadata [[deepeval/test_run/test_run.py:184-192]]().
4. **File Locking**: Uses exclusive locks during disk writes to prevent corruption [[deepeval/test_run/test_run.py:516]]().

**Sources:** [deepeval/test_run/test_run.py:538-589](), [deepeval/test_run/test_run.py:170-192]()

---

### Phase 3: Finalization and Wrap-Up

"TestRun Wrap-Up Flow"
```mermaid
flowchart TD
    Start["wrap_up_test_run() called"] --> CheckEmpty{"TestRun<br/>empty?"}
    CheckEmpty -->|Yes| DeleteTemp["Delete temp files"]
    CheckEmpty -->|No| Sort["sort_test_cases()"]
    Sort --> ConstructMetrics["construct_metrics_scores()<br/>- Aggregate by metric name<br/>- Count passes/fails/errors<br/>- Build trace metrics"]
    ConstructMetrics --> CalcSuccess["calculate_test_passes_and_fails()<br/>- Count successful test cases<br/>- Count failed test cases"]
    CalcSuccess --> SetDuration["Set run_duration"]
    SetDuration --> Display{"display_table<br/>enabled?"}
    Display -->|Yes| ShowResults["display_results_table()"]
    Display -->|No| CheckConfident{"is_confident()?"}
    ShowResults --> CheckConfident
    CheckConfident -->|Yes| PostRun["post_test_run()<br/>Upload to platform"]
    CheckConfident -->|No| SaveLocal["save_test_run_locally()<br/>if DEEPEVAL_RESULTS_FOLDER set"]
    PostRun --> SaveLocal
    SaveLocal --> End["Cleanup temp files"]
```

The wrap-up phase aggregates all results, displays output, and persists to long-term storage [[deepeval/test_run/test_run.py:965]]().

**Sources:** [deepeval/test_run/test_run.py:965-1023]()

---

## Result Aggregation

### Metrics Score Aggregation

The `construct_metrics_scores()` method processes all test cases to build aggregated metric statistics [[deepeval/test_run/test_run.py:214]]().

**Metric Aggregation by Name:**
- Scores for the same metric across test cases are collected in a list [[deepeval/test_run/test_run.py:236]]().
- Pass/fail/error counts are incremented based on `success` field [[deepeval/test_run/test_run.py:240-244]]().
- Metrics with `score=None` or `success=None` are marked as errors [[deepeval/test_run/test_run.py:243]]().

**Trace Metrics Aggregation:**
- Organizes metrics by span type (agent, tool, retriever, llm, base) [[deepeval/test_run/test_run.py:92-96]]().
- Groups by span name within each type [[deepeval/test_run/test_run.py:257-261]]().
- Maintains separate pass/fail/error counts per span+metric combination [[deepeval/test_run/test_run.py:265-271]]().

**Sources:** [deepeval/test_run/test_run.py:214-382]()

---

### Test Success Calculation

The `calculate_test_passes_and_fails()` method computes overall test statistics [[deepeval/test_run/test_run.py:384]]().

| Test Type | Success Criteria |
|-----------|------------------|
| LLMTestCase | `success` field is True [[deepeval/test_run/api.py:39]](). |
| ConversationalTestCase | `success` field is True [[deepeval/test_run/api.py:110]](). |

**Sources:** [deepeval/test_run/test_run.py:384-403](), [deepeval/test_run/api.py:55-147]()

---

## Display and Reporting

### Console Output Architecture

"Console Reporting Components"
```mermaid
flowchart LR
    subgraph "Display Components"
        Table["rich.table.Table<br/>(progress tracking)"]
        ResultsTable["rich.table.Table<br/>(final output)"]
        Columns["rich.columns.Columns<br/>(conversations)"]
        Panels["rich.panel.Panel<br/>(warnings)"]
    end
    
    subgraph "Data Flow"
        TestRun["TestRun Object"] --> Formatter["display_results_table()"]
        Formatter --> Helper1["_calculate_success_rate()"]
        Formatter --> Helper2["_get_metric_status()"]
        Formatter --> Helper3["_format_metric_score()"]
        Helper1 --> Table
        Helper2 --> Table
        Helper3 --> Table
        Table --> Console["rich.console.Console"]
    end
```

**Sources:** [deepeval/test_run/test_run.py:686-809]()

---

### Results Table Display

The `display_results_table()` method renders a formatted console table with test results [[deepeval/test_run/test_run.py:686]]().

**Table Structure:**
- **Test case**: Test name and success rate header [[deepeval/test_run/test_run.py:706]]().
- **Metric**: Individual metric names [[deepeval/test_run/test_run.py:707]]().
- **Score**: Score value with threshold and evaluation model [[deepeval/test_run/test_run.py:708]]().
- **Status**: PASSED/FAILED/ERRORED with color coding [[deepeval/test_run/test_run.py:709]]().

**Conversational Test Cases:**
- Displays a separate table showing conversation turns [[deepeval/test_run/test_run.py:772]]().
- Each turn shows: order, role, content, tools called [[deepeval/test_run/test_run.py:778]]().
- Metrics table follows the conversation display [[deepeval/test_run/test_run.py:797]]().

**Sources:** [deepeval/test_run/test_run.py:593-809]()

---

## Persistence

### Local File Storage

"File Persistence Layer"
```mermaid
flowchart TD
    subgraph "Temporary Storage"
        TempFile["TEMP_FILE_PATH<br/>.deepeval/.temp_test_run_data.json"]
        Lock1["portalocker.Lock<br/>LOCK_EX for writes"]
        Lock2["portalocker.Lock<br/>LOCK_SH for reads"]
    end
    
    subgraph "Final Storage"
        LatestFile["LATEST_TEST_RUN_FILE_PATH<br/>.deepeval/.latest_test_run.json"]
        CustomDir["DEEPEVAL_RESULTS_FOLDER<br/>(optional custom location)"]
    end
    
    subgraph "Operations"
        SaveTemp["save_test_run()<br/>Incremental updates"]
        GetRun["get_test_run()<br/>Load from disk"]
        SaveFinal["save_final_test_run_link()<br/>Store Confident AI link"]
        SaveLocal["save_test_run_locally()<br/>Archive with timestamp"]
    end
    
    SaveTemp --> Lock1
    Lock1 --> TempFile
    GetRun --> Lock2
    Lock2 --> TempFile
    SaveFinal --> LatestFile
    SaveLocal --> CustomDir
```

**Persistence Modes:**
- `save_to_disk=True`: Incremental updates written after each test case [[deepeval/test_run/test_run.py:538]]().
- `save_to_disk=False`: Only in-memory tracking [[deepeval/test_run/test_run.py:441]]().

**Sources:** [deepeval/test_run/test_run.py:498-537](), [deepeval/test_run/test_run.py:945-963]()

---

### Confident AI Upload

The `post_test_run()` method uploads results to the Confident AI platform [[deepeval/test_run/test_run.py:811]]().

**Batching Strategy:**
- **Initial Batch**: First set of test cases sent in POST request [[deepeval/test_run/test_run.py:863]]().
- **Remaining Batches**: Subsequent test cases sent via PUT [[deepeval/test_run/test_run.py:887]]().
- **Batch Size**: Defaults to `CONFIDENT_TEST_CASE_BATCH_SIZE` [[deepeval/test_run/test_run.py:34]]().

**Sources:** [deepeval/test_run/test_run.py:811-943]()

---

## Hyperparameters and Prompts

Hyperparameters and prompts are logged as part of the test run metadata to ensure reproducibility.

- **Hyperparameter Logging**: The `process_hyperparameters` function captures model configurations [[deepeval/test_run/hyperparameters.py:12-44]]().
- **Prompt Data**: `Prompt` objects are processed into `PromptData` models, capturing templates and model settings [[deepeval/test_run/hyperparameters.py:82-109]]().

**Sources:** [deepeval/test_run/hyperparameters.py:1-110](), [deepeval/test_run/test_run.py:99-108]()

---

## Global Instance Management

DeepEval uses a global singleton pattern for test run management [[deepeval/test_run/test_run.py:1023]]().

**Global Instance:**
```python
global_test_run_manager = TestRunManager()
```

**Lifecycle Pattern:**
1. **Reset**: Called at start of new evaluation [[deepeval/test_run/test_run.py:444]]().
2. **Creation**: Automatic on first `get_test_run()` call [[deepeval/test_run/test_run.py:472]]().
3. **Updates**: Incremental additions during execution [[deepeval/test_run/test_run.py:538]]().
4. **Wrap-up**: Called at end of evaluation [[deepeval/test_run/test_run.py:965]]().

**Sources:** [deepeval/test_run/test_run.py:1023](), [deepeval/test_run/__init__.py:1-34]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/utils.py](deepeval/utils.py)

</details>



## Purpose and Scope

The caching system optimizes DeepEval's evaluation performance by storing and reusing metric results across test runs. Since many metrics use LLM-as-judge evaluations that are computationally expensive and slow, caching enables significant time and cost savings when re-running evaluations with identical test case inputs and metric configurations.

This document covers cache key generation, validation logic, file management, and the cache lifecycle during test execution.

## Architecture Overview

The caching system consists of three main components: the cache manager, the persistent storage layer, and the metric-level integration.

### System Components Diagram
```mermaid
graph TB
    subgraph "Cache Management Layer"
        GTRCM["global_test_run_cache_manager<br/>(TestRunCacheManager instance)"]
        CacheClass["Cache<br/>(Static helper methods)"]
    end
    
    subgraph "Data Structures"
        CachedTestRun["CachedTestRun<br/>test_cases_lookup_map: Dict[str, CachedTestCase]"]
        CachedTestCase["CachedTestCase<br/>cached_metrics_data: List[CachedMetricData]<br/>hyperparameters: str"]
        CachedMetricData["CachedMetricData<br/>metric_data: MetricData<br/>metric_configuration: MetricConfiguration"]
        MetricConfiguration["MetricConfiguration<br/>threshold, evaluation_model,<br/>strict_mode, criteria, etc."]
    end
    
    subgraph "File System"
        PermanentCache["CACHE_FILE_NAME<br/>.deepeval/.deepeval-cache.json"]
        TempCache["TEMP_CACHE_FILE_NAME<br/>.deepeval/.temp-deepeval-cache.json"]
    end
    
    subgraph "Integration Points"
        MetricExecution["measure_metric_task<br/>(deepeval/metrics/indicator.py)"]
        TestRunManager["TestRunManager<br/>(deepeval/test_run/test_run.py)"]
        CLITest["CLI test run command<br/>(deepeval/cli/test.py)"]
    end
    
    GTRCM --> CachedTestRun
    CachedTestRun --> CachedTestCase
    CachedTestCase --> CachedMetricData
    CachedMetricData --> MetricConfiguration
    
    GTRCM --> PermanentCache
    GTRCM --> TempCache
    
    MetricExecution --> CacheClass
    CacheClass --> GTRCM
    TestRunManager --> GTRCM
    CLITest --> GTRCM
```
**Sources:** [deepeval/test_run/cache.py:105-111](), [deepeval/test_run/test_run.py:33-33](), [deepeval/metrics/indicator.py:17-17]()

## Data Structures

### CachedTestRun
The top-level cache structure that maps unique cache keys to cached test cases. It handles the serialization logic to disk using a `CustomEncoder` to handle Enums and Pydantic models.

| Field | Type | Description |
|-------|------|-------------|
| `test_cases_lookup_map` | `Dict[str, CachedTestCase]` | Maps serialized test case keys to cached test case data |

**Sources:** [deepeval/test_run/cache.py:79-104](), [deepeval/test_run/cache.py:70-76]()

### CachedTestCase
Stores cached metric results for a specific test case, identified by the unique input combination.

| Field | Type | Description |
|-------|------|-------------|
| `cached_metrics_data` | `List[CachedMetricData]` | All cached metric evaluations for this test case |
| `hyperparameters` | `Optional[str]` | Serialized hyperparameters used during evaluation |

**Sources:** [deepeval/test_run/cache.py:63-69]()

### CachedMetricData
Associates metric results with their configuration to ensure that results are only reused if the evaluation logic (e.g., threshold, model) remains identical.

| Field | Type | Description |
|-------|------|-------------|
| `metric_data` | `MetricData` | The actual metric results (score, success, reason, cost, etc.) |
| `metric_configuration` | `MetricConfiguration` | The configuration used to generate these results |

**Sources:** [deepeval/test_run/cache.py:58-62]()

### MetricConfiguration
Captures all configuration parameters that affect metric evaluation. If any of these fields change, the cache is invalidated for that specific metric.

| Field | Type | Description |
|-------|------|-------------|
| `threshold` | `float` | The success threshold for the metric |
| `evaluation_model` | `Optional[str]` | The LLM model used for evaluation |
| `strict_mode` | `bool` | Whether strict mode was enabled |
| `criteria` | `Optional[str]` | Custom evaluation criteria (for GEval) |
| `include_reason` | `Optional[bool]` | Whether to include reasoning in results |
| `n` | `Optional[int]` | Number of samples/iterations |
| `evaluation_steps` | `Optional[List[str]]` | Evaluation steps (for GEval) |
| `assessment_questions` | `Optional[List[str]]` | Assessment questions used |
| `embeddings` | `Optional[str]` | Embedding model class name |
| `evaluation_params` | `Optional[Union[List[SingleTurnParams], List[ToolCallParams]]]` | Parameters used for evaluation |

**Sources:** [deepeval/test_run/cache.py:38-57]()

## Cache Key Generation

The cache key is a serialized, deterministic representation of a test case and its hyperparameters. DeepEval uses a custom serialization utility to ensure that dictionaries and lists are sorted consistently, preventing key mismatches due to element ordering.

### Cache Key Logic Flow
```mermaid
graph LR
    subgraph "Input Components"
        TC["LLMTestCase"]
        HP["hyperparameters<br/>(Dict or None)"]
    end
    
    subgraph "Cache Dictionary Construction"
        CD["cache_dict = {<br/>INPUT: test_case.input,<br/>ACTUAL_OUTPUT: test_case.actual_output,<br/>EXPECTED_OUTPUT: test_case.expected_output,<br/>CONTEXT: test_case.context,<br/>RETRIEVAL_CONTEXT: test_case.retrieval_context,<br/>hyperparameters: hyperparameters<br/>}"]
    end
    
    subgraph "Serialization Process"
        SDS["serialize_dict_with_sorting()<br/>(Sort all keys and list elements)"]
        JSON["json.dumps(..., sort_keys=True)"]
    end
    
    subgraph "Output"
        KEY["Cache Key<br/>(Deterministic JSON string)"]
    end
    
    TC --> CD
    HP --> CD
    CD --> SDS
    SDS --> JSON
    JSON --> KEY
```

The `serialize()` function in `deepeval/utils.py` ensures deterministic cache keys by:
1. **Recursively sorting dictionary keys** at all nesting levels [deepeval/utils.py:171-186]().
2. **Sorting list elements** by their JSON representation to handle non-primitive types [deepeval/utils.py:179-184]().
3. **Using `sort_keys=True`** in the final JSON serialization to guarantee string stability [deepeval/utils.py:189-190]().

**Sources:** [deepeval/test_run/cache.py:113-132](), [deepeval/utils.py:171-190]()

## Cache Validation

When retrieving cached metric data, the system validates that the metric configuration matches. Even if the test case input is identical, a change in the metric's threshold or evaluation model will trigger a re-evaluation.

### Validation Sequence
```mermaid
graph TB
    Start["Cache.get_metric_data(metric, cached_test_case)"]
    
    CheckNull{"cached_test_case<br/>exists?"}
    ReturnNull1["Return None"]
    
    IterateMetrics["For each cached_metric_data<br/>in cached_test_case.cached_metrics_data"]
    
    CheckName{"metric_data.name ==<br/>metric.__name__?"}
    
    CheckConfig{"Cache.same_metric_configs()<br/>returns True?"}
    
    ReturnCached["Return cached_metric_data"]
    
    NextMetric["Continue to<br/>next metric"]
    
    ReturnNull2["Return None<br/>(no match found)"]
    
    Start --> CheckNull
    CheckNull -->|No| ReturnNull1
    CheckNull -->|Yes| IterateMetrics
    
    IterateMetrics --> CheckName
    CheckName -->|No| NextMetric
    CheckName -->|Yes| CheckConfig
    
    CheckConfig -->|Yes| ReturnCached
    CheckConfig -->|No| NextMetric
    
    NextMetric --> IterateMetrics
    IterateMetrics -->|Done| ReturnNull2
```
**Sources:** [deepeval/test_run/cache.py:300-316]()

### Configuration Comparison
The `same_metric_configs()` method performs a field-by-field comparison [deepeval/test_run/cache.py:318-366]():

| Field | Comparison Logic |
|-------|------------------|
| `threshold` | Direct equality check |
| `evaluation_model` | Direct equality check |
| `strict_mode` | Direct equality check |
| `include_reason` | Direct equality check |
| `n` | Direct equality check |
| `language` | Direct equality check |
| `embeddings` | Class name comparison (extracts `__class__.__name__`) |
| `evaluation_params` | Direct equality check |
| `assessment_questions` | Direct equality check |
| `evaluation_steps` | Special handling for GEval (checks `criteria` if steps are None) |

**Sources:** [deepeval/test_run/cache.py:318-366]()

## Cache Lifecycle

### Initialization and Loading
The cache is loaded lazily when a test run begins. If a cache file exists, it is loaded into memory. DeepEval uses a temporary cache file during execution to ensure that partial runs do not corrupt the main cache.

**Sources:** [deepeval/test_run/cache.py:204-270]()

### During Test Execution
1. **Lookup**: Before running `measure()`, the framework checks `global_test_run_cache_manager.get_cached_test_case()`.
2. **Hit**: If a match is found and validated, the metric's `score`, `reason`, and `success` are populated from the cache.
3. **Miss**: If no match is found, the metric executes normally.
4. **Update**: After a successful evaluation, the result is added to the temporary cache via `cache_test_case()`.

**Sources:** [deepeval/metrics/indicator.py:73-154](), [deepeval/test_run/cache.py:113-156]()

### Test Run Completion
At the conclusion of the test run, the temporary cache results are merged or promoted to the permanent cache file, making them available for subsequent runs.

**Sources:** [deepeval/test_run/cache.py:272-292]()

## File Management and Persistence

### Cache File Locations
DeepEval stores cache data in a hidden directory within the project root.

| File | Path | Purpose |
|------|------|---------|
| Permanent Cache | `.deepeval/.deepeval-cache.json` | Persistent storage across sessions |
| Temporary Cache | `.deepeval/.temp-deepeval-cache.json` | Intermediate storage for active runs |

**Sources:** [deepeval/test_run/cache.py:34-35]()

### Concurrency and Locking
To prevent file corruption during parallel test execution (e.g., using `pytest -n`), DeepEval uses `portalocker` to acquire file locks before reading or writing to the cache files.

| Operation | Lock Mode | Purpose |
|-----------|-----------|---------|
| Read cache | `r` | Shared lock for reading [deepeval/test_run/cache.py:219-235]() |
| Write cache | `w` | Exclusive lock for updates [deepeval/test_run/cache.py:175-194]() |

**Sources:** [deepeval/test_run/cache.py:24-32](), [deepeval/test_run/cache.py:175-194]()

### Read-Only Environments
DeepEval detects if the environment is read-only (e.g., certain CI environments or Lambda functions). In such cases, the framework disables disk-based caching to avoid runtime errors.

**Sources:** [deepeval/test_run/cache.py:31](), [deepeval/utils.py:27-30]()

## Performance Optimization

The caching system significantly reduces the "Time to Result" for regression testing.
- **Computation Savings**: Skips LLM calls for identical test cases.
- **Cost Tracking**: While cached results skip the LLM call, they still report the `evaluation_cost` and `run_duration` from the original run to provide accurate reporting.

**Sources:** [deepeval/test_run/api.py:43-44](), [deepeval/test_run/cache.py:59]()

---

# Page: Metrics System

# Metrics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/metrics/__init__.py](deepeval/metrics/__init__.py)
- [deepeval/metrics/base_metric.py](deepeval/metrics/base_metric.py)
- [deepeval/metrics/indicator.py](deepeval/metrics/indicator.py)
- [deepeval/metrics/multimodal_metrics/__init__.py](deepeval/metrics/multimodal_metrics/__init__.py)

</details>



## Purpose and Scope

The Metrics System is the core evaluation engine in DeepEval that provides a framework for measuring LLM application quality. This document covers the overall architecture, base metric abstractions, common execution patterns, and integration points. 

DeepEval supports a wide range of evaluation strategies, including LLM-as-a-judge (G-Eval), deterministic decision trees (DAG), classic NLP metrics, and specialized multimodal metrics. For specific metric implementations, see [Built-in Metric Implementations](#3.3). For custom metric creation, see [GEval and Custom Metrics](#3.2). For the complete catalog of available metrics, see [Metric Types and Base Classes](#3.1).

## System Architecture

The Metrics System provides a unified interface for evaluating LLM outputs across diverse criteria (accuracy, safety, relevance, etc.). All metrics inherit from base classes that enforce a common API while allowing for specialized behavior.

### Core Components

```mermaid
graph TB
    subgraph "Base_Classes"
        BaseMetric["BaseMetric<br/>(deepeval/metrics/base_metric.py)"]
        BaseConversational["BaseConversationalMetric<br/>(deepeval/metrics/base_metric.py)"]
        BaseArena["BaseArenaMetric<br/>(deepeval/metrics/base_metric.py)"]
    end
    
    subgraph "Custom_Metric_Frameworks"
        GEval["GEval<br/>(deepeval/metrics/g_eval/g_eval.py)"]
        DAGMetric["DAGMetric<br/>(deepeval/metrics/dag/dag.py)"]
        ConvGEval["ConversationalGEval<br/>(deepeval/metrics/conversational_g_eval/conversational_g_eval.py)"]
    end
    
    subgraph "Built-in_Metrics"
        RAGMetrics["RAG_Metrics<br/>AnswerRelevancyMetric<br/>FaithfulnessMetric<br/>ContextualPrecisionMetric"]
        SafetyMetrics["Safety_Metrics<br/>BiasMetric<br/>ToxicityMetric"]
        MultimodalMetrics["Multimodal_Metrics<br/>TextToImageMetric<br/>ImageEditingMetric"]
    end
    
    subgraph "Execution_Infrastructure"
        ProgressIndicator["metric_progress_indicator<br/>(deepeval/metrics/indicator.py)"]
        MeasureTask["measure_metric_task<br/>(deepeval/metrics/indicator.py)"]
    end
    
    BaseMetric --> GEval
    BaseMetric --> RAGMetrics
    BaseMetric --> SafetyMetrics
    BaseMetric --> MultimodalMetrics
    
    BaseConversational --> ConvGEval
    BaseConversational --> ConvMetrics
    
    GEval -.uses.-> ProgressIndicator
    RAGMetrics -.uses.-> ProgressIndicator
    MeasureTask -.executes.-> BaseMetric
```

**Sources:** [deepeval/metrics/base_metric.py:17-162](), [deepeval/metrics/__init__.py:1-67](), [deepeval/metrics/indicator.py:40-154]()

### Metric Class Hierarchy

The hierarchy is organized by the type of `TestCase` the metric is designed to evaluate, associating "Natural Language Space" concepts with "Code Entity Space" classes.

```mermaid
graph TB
    BaseMetric["BaseMetric<br/>(deepeval/metrics/base_metric.py)"]
    
    BaseMetric --> SingleTurn["LLMTestCase_Metrics"]
    BaseMetric --> Conversational["BaseConversationalMetric<br/>(ConversationalTestCase)"]
    BaseMetric --> Arena["BaseArenaMetric<br/>(ArenaTestCase)"]
    
    SingleTurn --> GEval["GEval<br/>(deepeval/metrics/g_eval/g_eval.py)"]
    SingleTurn --> AnswerRelevancy["AnswerRelevancyMetric<br/>(deepeval/metrics/answer_relevancy/answer_relevancy.py)"]
    SingleTurn --> Faithfulness["FaithfulnessMetric<br/>(deepeval/metrics/faithfulness/faithfulness.py)"]
    SingleTurn --> Hallucination["HallucinationMetric<br/>(deepeval/metrics/hallucination/hallucination.py)"]
    SingleTurn --> MCPMetric["MCPUseMetric<br/>(deepeval/metrics/mcp_use_metric/mcp_use_metric.py)"]
    
    Conversational --> KnowledgeRet["KnowledgeRetentionMetric<br/>(deepeval/metrics/knowledge_retention/knowledge_retention.py)"]
    Conversational --> ConvDAG["ConversationalDAGMetric<br/>(deepeval/metrics/conversational_dag/conversational_dag.py)"]
    
    Arena --> ArenaGEval["ArenaGEval<br/>(deepeval/metrics/arena_g_eval/arena_g_eval.py)"]
```

**Sources:** [deepeval/metrics/base_metric.py:17-121](), [deepeval/metrics/__init__.py:71-132](), [deepeval/metrics/multimodal_metrics/__init__.py:1-5]()

## Base Metric Interface

All metrics in DeepEval implement a standard interface defined by `BaseMetric` and its specialized variants. This ensures consistent behavior across the evaluation ecosystem.

### Required Interface Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `measure(test_case, ...)` | Synchronous metric evaluation | `float` (or `str` for Arena) |
| `a_measure(test_case, ...)` | Asynchronous metric evaluation | `float` (Coroutine) |
| `is_successful()` | Determine if metric passed threshold | `bool` |
| `__name__` | Display name for the metric | `str` property |

**Sources:** [deepeval/metrics/base_metric.py:43-59](), [deepeval/metrics/base_metric.py:92-112](), [deepeval/metrics/base_metric.py:139-155]()

### Common Metric Parameters

Every metric in DeepEval accepts a standard set of initialization parameters that control evaluation behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `threshold` | `float` | `0.5` | Minimum score for success (0-1 scale) |
| `model` | `DeepEvalBaseLLM` | `None` | LLM judge model instance |
| `include_reason` | `bool` | `False` | Generate explanation for score |
| `async_mode` | `bool` | `True` | Execute internal operations concurrently |
| `strict_mode` | `bool` | `False` | Binary scoring (0 or 1) instead of continuous |
| `verbose_mode` | `bool` | `True` | Print detailed logs during execution |

**Sources:** [deepeval/metrics/base_metric.py:19-35](), [deepeval/metrics/base_metric.py:69-84]()

### Metric State Attributes

After execution, metrics expose standard attributes defined in `BaseMetric`:

```python
# deepeval/metrics/base_metric.py:19-35
metric.score: float              # Computed score (0-1 range)
metric.reason: str               # Explanation of the score
metric.success: bool             # Whether score >= threshold
metric.evaluation_model: str     # Name of LLM judge used
metric.evaluation_cost: float    # Cost in USD
metric.verbose_logs: str         # Detailed execution logs for debugging
metric.error: Optional[str]      # Error message if execution failed
metric.skipped: bool             # True if params were missing and skip enabled
```

**Sources:** [deepeval/metrics/base_metric.py:19-35](), [deepeval/metrics/indicator.py:111-115]()

## Metric Execution Flow

### Execution Pipeline

Metrics are typically executed via the `measure_metrics_with_indicator` function which handles progress tracking and error management.

```mermaid
sequenceDiagram
    participant User
    participant Indicator["deepeval/metrics/indicator.py"]
    participant Metric["Metric_Instance"]
    participant Cache["deepeval/test_run/cache.py"]
    
    User->>Indicator: measure_metrics_with_indicator(metrics, test_case)
    Indicator->>Indicator: Create Progress UI
    
    loop for each metric
        Indicator->>Cache: get_metric_data(metric, cached_test_case)
        alt Cache Hit
            Cache-->>Indicator: metric_data
            Indicator->>Metric: Update state from cache
        else Cache Miss
            Indicator->>Metric: a_measure(test_case)
            Metric->>Metric: Perform LLM evaluation
            Metric-->>Indicator: Done
        end
    end
    
    Indicator-->>User: Results updated in metric objects
```

**Sources:** [deepeval/metrics/indicator.py:73-154](), [deepeval/metrics/indicator.py:157-200]()

## Key Metric Categories

### RAG Metrics
Specialized for Retrieval-Augmented Generation. These typically require `input`, `actual_output`, and `retrieval_context`.
- **Faithfulness**: Factual alignment between output and context.
- **Answer Relevancy**: Relevance of output to input.
- **Contextual Precision/Recall**: Retrieval quality metrics.

### Conversational Metrics
Evaluates multi-turn interactions using `ConversationalTestCase`.
- **Knowledge Retention**: Persistence of information across turns. [deepeval/metrics/knowledge_retention/knowledge_retention.py:27-38]()
- **Conversation Completeness**: Whether the dialogue achieved its goal. [deepeval/metrics/conversation_completeness/conversation_completeness.py:54-56]()

### Multimodal Metrics
Evaluates image-based outputs or edits.
- **TextToImageMetric**: Quality of generated images from prompts. [deepeval/metrics/multimodal_metrics/__init__.py:1]()
- **ImageEditingMetric**: Quality of image modifications. [deepeval/metrics/multimodal_metrics/__init__.py:2]()

### Agentic & Tool Metrics
- **ToolCorrectnessMetric**: Accuracy of tool calls. [deepeval/metrics/__init__.py:106]()
- **PlanAdherenceMetric**: Following a generated plan. [deepeval/metrics/__init__.py:115]()

## Child Pages

For more detailed technical documentation on specific parts of the metric system, see the following pages:

- **[Metric Types and Base Classes](#3.1)**: Deep dive into `BaseMetric`, `BaseConversationalMetric`, and the full registry of available metrics.
- **[GEval and Custom Metrics](#3.2)**: How to implement custom evaluation logic using G-Eval and DAG-based metrics.
- **[Built-in Metric Implementations](#3.3)**: Detailed implementation details for RAG, safety, agentic, and multimodal metrics.
- **[Metric Execution Pipeline](#3.4)**: Technical details on async execution, progress tracking, and the LLM-as-judge scoring pattern.

**Sources:** [deepeval/metrics/__init__.py:1-132](), [deepeval/metrics/base_metric.py:1-162](), [deepeval/metrics/indicator.py:1-200]()

---

# Page: Metric Types and Base Classes

# Metric Types and Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/metrics/__init__.py](deepeval/metrics/__init__.py)
- [deepeval/metrics/base_metric.py](deepeval/metrics/base_metric.py)
- [deepeval/metrics/indicator.py](deepeval/metrics/indicator.py)
- [deepeval/metrics/multimodal_metrics/__init__.py](deepeval/metrics/multimodal_metrics/__init__.py)

</details>



This document covers `deepeval`'s metric base classes and type hierarchy. DeepEval provides several base classes (`BaseMetric`, `BaseConversationalMetric`, `BaseArenaMetric`) that define the evaluation interface, lifecycle methods, and common properties inherited by all metrics.

## Metric Registry Overview

All `deepeval` metrics are exposed through the centralized registry in `deepeval/metrics/__init__.py`. This module serves as the single import point for base classes and 50+ built-in metrics [deepeval/metrics/__init__.py:1-68]().

**Base Classes Import:**
```python
from deepeval.metrics import (
    BaseMetric,                    # Single-turn LLM evaluation
    BaseConversationalMetric,      # Multi-turn conversation evaluation
    BaseArenaMetric                # Comparative LLM evaluation
)
```

**Sources:** [deepeval/metrics/__init__.py:1-5](), [deepeval/metrics/__init__.py:69-132]()

## Base Metric Classes

DeepEval provides base classes that define the metric evaluation interface and lifecycle:

### BaseMetric

**Definition:** `deepeval.metrics.BaseMetric` [deepeval/metrics/base_metric.py:17-66]()

The foundational class for single-turn LLM evaluation metrics. All metrics that evaluate `LLMTestCase` instances inherit from this class, including RAG, safety, and deterministic metrics. It includes an `__init_subclass__` hook that automatically applies `observe_methods` for tracing [deepeval/metrics/base_metric.py:37-41]().

**Class Hierarchy Diagram:**

```mermaid
graph TD
    BaseMetric["BaseMetric"]
    
    subgraph "Custom Frameworks"
        GEval["GEval"]
        DAGMetric["DAGMetric"]
    end
    
    subgraph "RAG Metrics"
        AnswerRelevancyMetric["AnswerRelevancyMetric"]
        FaithfulnessMetric["FaithfulnessMetric"]
        ContextualRecallMetric["ContextualRecallMetric"]
        ContextualPrecisionMetric["ContextualPrecisionMetric"]
    end
    
    subgraph "Safety & Content"
        BiasMetric["BiasMetric"]
        ToxicityMetric["ToxicityMetric"]
        HallucinationMetric["HallucinationMetric"]
        SummarizationMetric["SummarizationMetric"]
    end
    
    subgraph "Deterministic"
        ExactMatchMetric["ExactMatchMetric"]
        PatternMatchMetric["PatternMatchMetric"]
    end
    
    BaseMetric --> GEval
    BaseMetric --> DAGMetric
    BaseMetric --> AnswerRelevancyMetric
    BaseMetric --> FaithfulnessMetric
    BaseMetric --> ContextualRecallMetric
    BaseMetric --> ContextualPrecisionMetric
    BaseMetric --> BiasMetric
    BaseMetric --> ToxicityMetric
    BaseMetric --> HallucinationMetric
    BaseMetric --> SummarizationMetric
    BaseMetric --> ExactMatchMetric
    BaseMetric --> PatternMatchMetric
```

**Core Interface Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `measure()` | `measure(test_case: LLMTestCase, *args, **kwargs) -> float` | Synchronous evaluation that computes metric score [deepeval/metrics/base_metric.py:43-45]() |
| `a_measure()` | `async a_measure(test_case: LLMTestCase, *args, **kwargs) -> float` | Asynchronous evaluation for concurrent execution [deepeval/metrics/base_metric.py:47-51]() |
| `is_successful()` | `is_successful() -> bool` | Determines pass/fail based on `score` vs `threshold` [deepeval/metrics/base_metric.py:53-55]() |

**Core Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `score` | `float` | Computed metric score (typically 0.0-1.0) [deepeval/metrics/base_metric.py:20]() |
| `reason` | `str` | Human-readable explanation for the score [deepeval/metrics/base_metric.py:22]() |
| `success` | `bool` | Whether the test case passed [deepeval/metrics/base_metric.py:23]() |
| `threshold` | `float` | Minimum passing score [deepeval/metrics/base_metric.py:19]() |
| `evaluation_model` | `str` | Name of LLM model used for evaluation [deepeval/metrics/base_metric.py:24]() |
| `evaluation_cost` | `float` | Token cost of evaluation [deepeval/metrics/base_metric.py:30]() |

**Sources:** [deepeval/metrics/base_metric.py:17-66](), [deepeval/metrics/__init__.py:69-132]()

### BaseConversationalMetric

**Definition:** `deepeval.metrics.BaseConversationalMetric` [deepeval/metrics/base_metric.py:68-119]()

Base class for multi-turn conversation metrics that evaluate `ConversationalTestCase` instances. It provides the same tracing hooks as `BaseMetric` via `observe_methods` [deepeval/metrics/base_metric.py:86-90]().

**Class Hierarchy Diagram:**

```mermaid
graph TD
    BaseConversationalMetric["BaseConversationalMetric"]
    
    subgraph "Conversational Frameworks"
        ConversationalGEval["ConversationalGEval"]
        ConversationalDAGMetric["ConversationalDAGMetric"]
    end
    
    subgraph "Conversational Metrics"
        TurnRelevancyMetric["TurnRelevancyMetric"]
        RoleAdherenceMetric["RoleAdherenceMetric"]
        KnowledgeRetentionMetric["KnowledgeRetentionMetric"]
        ConversationCompletenessMetric["ConversationCompletenessMetric"]
    end
    
    subgraph "Multi-Turn MCP"
        MultiTurnMCPUseMetric["MultiTurnMCPUseMetric"]
    end
    
    BaseConversationalMetric --> ConversationalGEval
    BaseConversationalMetric --> ConversationalDAGMetric
    BaseConversationalMetric --> TurnRelevancyMetric
    BaseConversationalMetric --> RoleAdherenceMetric
    BaseConversationalMetric --> KnowledgeRetentionMetric
    BaseConversationalMetric --> ConversationCompletenessMetric
    BaseConversationalMetric --> MultiTurnMCPUseMetric
```

**Core Interface Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `measure()` | `measure(test_case: ConversationalTestCase, *args, **kwargs) -> float` | Synchronous multi-turn evaluation [deepeval/metrics/base_metric.py:92-96]() |
| `a_measure()` | `async a_measure(test_case: ConversationalTestCase, *args, **kwargs) -> float` | Asynchronous multi-turn evaluation [deepeval/metrics/base_metric.py:98-104]() |

**Sources:** [deepeval/metrics/base_metric.py:68-119](), [deepeval/metrics/__init__.py:119-125]()

### BaseArenaMetric

**Definition:** `deepeval.metrics.BaseArenaMetric` [deepeval/metrics/base_metric.py:121-162]()

Base class for arena-style comparative evaluation metrics that compare multiple LLM outputs side-by-side using `ArenaTestCase`.

**Interface:**
- `measure(test_case: ArenaTestCase, ...)` returns a `str` (typically identifying the winning model) [deepeval/metrics/base_metric.py:139-141]().
- Used by `ArenaGEval` for comparative evaluation [deepeval/metrics/__init__.py:21]().

**Sources:** [deepeval/metrics/base_metric.py:121-162](), [deepeval/metrics/__init__.py:73]()

## Metric Implementation Patterns

### LLM-as-a-Judge Pattern
Many metrics (like `GEval` or RAG metrics) utilize an LLM to perform the evaluation. These metrics typically initialize a model in their `__init__` and use it during `measure`.

**Model Association Diagram:**

```mermaid
graph LR
    Metric["BaseMetric Implementation"]
    Model["DeepEvalBaseLLM"]
    TestCase["LLMTestCase"]
    Result["Score & Reason"]

    Metric -- "uses" --> Model
    Metric -- "evaluates" --> TestCase
    Model -- "generates" --> Result
    
    subgraph "Code Entities"
        deepeval/metrics/base_metric.py --> Metric
        deepeval/models/base_model.py --> Model
        deepeval/test_case.py --> TestCase
    end
```

### Execution Flow and Indicator Management

Metrics are executed through an indicator-wrapped pipeline that manages progress bars and telemetry. The `measure_metric_task` function handles the execution of a single metric against a test case, supporting both cache retrieval and live measurement [deepeval/metrics/indicator.py:73-154]().

**Metric Execution Data Flow:**

```mermaid
graph TD
    Start["measure_metric_task"] --> CheckCache["Cache.get_metric_data"]
    CheckCache -- "Cache Hit" --> ApplyCache["Update Metric State from Cache"]
    CheckCache -- "Cache Miss" --> ExecAsync["metric.a_measure"]
    
    ExecAsync -- "Success" --> Finish["Update Progress & Finish"]
    ExecAsync -- "Error & ignore_errors=True" --> LogError["Set metric.error & success=False"]
    ExecAsync -- "Error & ignore_errors=False" --> Raise["Raise Exception"]
    
    ApplyCache --> Finish

    subgraph "Code Components"
        deepeval/metrics/indicator.py["deepeval/metrics/indicator.py"]
        deepeval/test_run/cache.py["deepeval/test_run/cache.py"]
        deepeval/metrics/base_metric.py["deepeval/metrics/base_metric.py"]
    end
```

**Sources:** [deepeval/metrics/indicator.py:73-154](), [deepeval/metrics/indicator.py:157-190]()

## Common Metric Properties

| Property | Default | Description |
|----------|---------|-------------|
| `async_mode` | `True` | Enables asynchronous execution via `a_measure` [deepeval/metrics/base_metric.py:26](). |
| `strict_mode` | `False` | If True, forces binary scoring (0 or 1) [deepeval/metrics/base_metric.py:25](). |
| `verbose_mode`| `True` | Enables detailed logging during measurement [deepeval/metrics/base_metric.py:27](). |
| `include_reason`| `False` | Whether to generate a natural language reason for the score [deepeval/metrics/base_metric.py:28](). |

**Cost Tracking:**
Metrics track their own evaluation cost via `_accrue_cost(cost: float)`. This adds to `self.evaluation_cost` if both are non-null [deepeval/metrics/base_metric.py:61-66]().

**Sources:** [deepeval/metrics/base_metric.py:17-36](), [deepeval/metrics/base_metric.py:61-66]()

## Multimodal Support

DeepEval includes a specialized suite of multimodal metrics for image-related evaluations, located in `deepeval/metrics/multimodal_metrics`. These metrics evaluate properties like image coherence, helpfulness, and editing quality [deepeval/metrics/multimodal_metrics/__init__.py:1-5]().

**Multimodal Metric Hierarchy:**
- `TextToImageMetric`: Evaluates image generation from text [deepeval/metrics/multimodal_metrics/__init__.py:1]().
- `ImageEditingMetric`: Evaluates image modification tasks [deepeval/metrics/multimodal_metrics/__init__.py:2]().
- `ImageCoherenceMetric`: Evaluates visual consistency [deepeval/metrics/multimodal_metrics/__init__.py:3]().

**Sources:** [deepeval/metrics/multimodal_metrics/__init__.py:1-6](), [deepeval/metrics/__init__.py:126-132]()

---

# Page: GEval and Custom Metrics

# GEval and Custom Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/errors.py](deepeval/errors.py)
- [deepeval/metrics/answer_relevancy/answer_relevancy.py](deepeval/metrics/answer_relevancy/answer_relevancy.py)
- [deepeval/metrics/bias/bias.py](deepeval/metrics/bias/bias.py)
- [deepeval/metrics/contextual_precision/contextual_precision.py](deepeval/metrics/contextual_precision/contextual_precision.py)
- [deepeval/metrics/contextual_recall/contextual_recall.py](deepeval/metrics/contextual_recall/contextual_recall.py)
- [deepeval/metrics/contextual_relevancy/contextual_relevancy.py](deepeval/metrics/contextual_relevancy/contextual_relevancy.py)
- [deepeval/metrics/conversation_completeness/conversation_completeness.py](deepeval/metrics/conversation_completeness/conversation_completeness.py)
- [deepeval/metrics/conversation_completeness/template.py](deepeval/metrics/conversation_completeness/template.py)
- [deepeval/metrics/conversational_dag/conversational_dag.py](deepeval/metrics/conversational_dag/conversational_dag.py)
- [deepeval/metrics/conversational_dag/nodes.py](deepeval/metrics/conversational_dag/nodes.py)
- [deepeval/metrics/conversational_g_eval/conversational_g_eval.py](deepeval/metrics/conversational_g_eval/conversational_g_eval.py)
- [deepeval/metrics/conversational_g_eval/template.py](deepeval/metrics/conversational_g_eval/template.py)
- [deepeval/metrics/dag/__init__.py](deepeval/metrics/dag/__init__.py)
- [deepeval/metrics/dag/dag.py](deepeval/metrics/dag/dag.py)
- [deepeval/metrics/dag/graph.py](deepeval/metrics/dag/graph.py)
- [deepeval/metrics/dag/nodes.py](deepeval/metrics/dag/nodes.py)
- [deepeval/metrics/dag/schema.py](deepeval/metrics/dag/schema.py)
- [deepeval/metrics/dag/templates.py](deepeval/metrics/dag/templates.py)
- [deepeval/metrics/dag/utils.py](deepeval/metrics/dag/utils.py)
- [deepeval/metrics/faithfulness/faithfulness.py](deepeval/metrics/faithfulness/faithfulness.py)
- [deepeval/metrics/g_eval/__init__.py](deepeval/metrics/g_eval/__init__.py)
- [deepeval/metrics/g_eval/g_eval.py](deepeval/metrics/g_eval/g_eval.py)
- [deepeval/metrics/g_eval/schema.py](deepeval/metrics/g_eval/schema.py)
- [deepeval/metrics/g_eval/template.py](deepeval/metrics/g_eval/template.py)
- [deepeval/metrics/g_eval/utils.py](deepeval/metrics/g_eval/utils.py)
- [deepeval/metrics/hallucination/hallucination.py](deepeval/metrics/hallucination/hallucination.py)
- [deepeval/metrics/knowledge_retention/__init__.py](deepeval/metrics/knowledge_retention/__init__.py)
- [deepeval/metrics/knowledge_retention/knowledge_retention.py](deepeval/metrics/knowledge_retention/knowledge_retention.py)
- [deepeval/metrics/knowledge_retention/template.py](deepeval/metrics/knowledge_retention/template.py)
- [deepeval/metrics/role_adherence/role_adherence.py](deepeval/metrics/role_adherence/role_adherence.py)
- [deepeval/metrics/role_adherence/schema.py](deepeval/metrics/role_adherence/schema.py)
- [deepeval/metrics/role_adherence/template.py](deepeval/metrics/role_adherence/template.py)
- [deepeval/metrics/summarization/summarization.py](deepeval/metrics/summarization/summarization.py)
- [deepeval/metrics/toxicity/toxicity.py](deepeval/metrics/toxicity/toxicity.py)
- [tests/test_confident/goldens.json](tests/test_confident/goldens.json)
- [tests/test_confident/goldens_multi_turn.json](tests/test_confident/goldens_multi_turn.json)
- [tests/test_confident/test_dataset.py](tests/test_confident/test_dataset.py)
- [tests/test_core/test_datasets/convo_goldens.csv](tests/test_core/test_datasets/convo_goldens.csv)
- [tests/test_core/test_datasets/convo_goldens.json](tests/test_core/test_datasets/convo_goldens.json)
- [tests/test_core/test_datasets/goldens.csv](tests/test_core/test_datasets/goldens.csv)
- [tests/test_core/test_datasets/goldens.json](tests/test_core/test_datasets/goldens.json)

</details>



## Purpose and Scope

This document covers **custom metric creation** in DeepEval, focusing on three primary architectural patterns: the **GEval framework** for LLM-evaluated metrics using natural language criteria, **DAG metrics** for complex deterministic evaluation flows, and **BaseMetric subclassing** for building fully custom metrics from scratch. GEval enables rapid prototyping of evaluation criteria without writing code logic, while DAG and BaseMetric patterns provide complete control over execution and data flow.

For information about built-in metric implementations, see [3.3](). For details on metric execution pipelines, see [3.4]().

---

## GEval Framework

GEval is a research-backed framework (based on [G-Eval](https://arxiv.org/pdf/2303.16634.pdf)) that allows users to create custom LLM-evaluated metrics by defining evaluation criteria in natural language [deepeval/metrics/g_eval/g_eval.py:1-20](). Instead of writing evaluation algorithms, users specify **what** to evaluate, and GEval handles **how** to evaluate it using an LLM judge.

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Input Format** | Natural language criteria and optional evaluation steps [deepeval/metrics/g_eval/g_eval.py:47-49]() |
| **Evaluation Method** | LLM-as-a-Judge with optional log probability weighting [deepeval/metrics/g_eval/g_eval.py:52]() |
| **Score Normalization** | Automatically scales scores to 0-1 range based on rubrics [deepeval/metrics/g_eval/g_eval.py:135-140]() |
| **Execution** | Supports both sync and async execution modes [deepeval/metrics/g_eval/g_eval.py:76]() |
| **Validation** | Checks test case parameters against `evaluation_params` [deepeval/metrics/g_eval/g_eval.py:92-100]() |

**Sources:** [deepeval/metrics/g_eval/g_eval.py:42-80]()

### GEval Implementation Details

The `GEval` class inherits from `BaseMetric` and manages the lifecycle of an LLM-based evaluation [deepeval/metrics/g_eval/g_eval.py:42]().

```mermaid
graph TD
    subgraph "GEval_Initialization"
        Init["GEval.__init__"] --> ValSteps["validate_criteria_and_evaluation_steps()"]
        ValSteps --> ValRubric["validate_and_sort_rubrics()"]
        ValRubric --> InitModel["initialize_model()"]
    end
    
    subgraph "Execution_measure"
        Check["check_llm_test_case_params()"] --> Mode{async_mode?}
        Mode -->|True| AMeasure["a_measure()"]
        Mode -->|False| SyncMeasure["_evaluate()"]
    end

    subgraph "Logic_evaluate_a_evaluate"
        SyncMeasure --> GenSteps["_generate_evaluation_steps()"]
        GenSteps --> BuildPrompt["GEvalTemplate.generate_evaluation_results()"]
        BuildPrompt --> LLMCall["model.generate() or generate_raw_response()"]
        LLMCall --> WeightedScore["calculate_weighted_summed_score()"]
        WeightedScore --> FinalScore["Normalize Score"]
    end
```

**Sources:** [deepeval/metrics/g_eval/g_eval.py:42-160](), [deepeval/metrics/g_eval/utils.py:24-37](), [deepeval/metrics/g_eval/template.py:1-20]()

### Log Probability Weighting
A unique feature of GEval is its use of log probabilities for more granular scoring. If the model supports logprobs, GEval requests the top `top_logprobs` for the score token and calculates a weighted sum to provide a continuous score [deepeval/metrics/g_eval/g_eval.py:74]().

**Sources:** [deepeval/metrics/g_eval/g_eval.py:268-294](), [deepeval/metrics/g_eval/utils.py:136-155]()

---

## DAG Metrics (Deterministic Evaluation Graphs)

DAG (Directed Acyclic Graph) metrics allow for complex, multi-step evaluation logic where the output of one node determines the path of the evaluation. This is particularly useful for "guardrail" style evaluations or complex decision trees.

### DAG Node Types

The system uses several specialized nodes defined in `deepeval/metrics/dag/nodes.py`:

| Node Class | Purpose |
|------------|---------|
| `BinaryJudgementNode` | Branches evaluation based on a Yes/No LLM judgment [deepeval/metrics/dag/nodes.py:228](). |
| `NonBinaryJudgementNode` | Branches evaluation based on multiple categories [deepeval/metrics/dag/nodes.py:348](). |
| `TaskNode` | Performs a specific task (e.g., extraction) using an LLM [deepeval/metrics/dag/nodes.py:539](). |
| `VerdictNode` | Terminal node that assigns a score or triggers a sub-metric [deepeval/metrics/dag/nodes.py:64](). |

**Sources:** [deepeval/metrics/dag/nodes.py:64-650](), [deepeval/metrics/dag/dag.py:16-30]()

### Diagram: DAG Metric Data Flow

This diagram illustrates how a `DeepEval` DAG metric bridges natural language logic with code execution entities.

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        Metric["DagMetric_BaseMetric"]
        Graph["DeepEvalGraph"]
        Model["DeepEvalBaseLLM"]
    end

    subgraph "Logic_Nodes"
        Task["TaskNode_Extract_claims"]
        Judge["BinaryJudgementNode_Are_claims_valid"]
        Verdict["VerdictNode_Score_10_10"]
    end

    Metric -->|"manages"| Graph
    Graph -->|"contains"| Task
    Task -->|"next"| Judge
    Judge -->|"if_Yes"| Verdict
    
    Task -.->|"calls"| Model
    Judge -.->|"calls"| Model
```

**Sources:** [deepeval/metrics/dag/dag.py:16-50](), [deepeval/metrics/dag/graph.py:12-35](), [deepeval/metrics/dag/nodes.py:30-54]()

---

## Implementing Custom Metrics

For evaluations that require external tools or custom LLM logic not covered by GEval, developers can subclass `BaseMetric` [deepeval/metrics/answer_relevancy/answer_relevancy.py:27]().

### The BaseMetric Interface

Every custom metric must implement the following interface:

1.  **`measure(test_case)`**: Synchronous entry point [deepeval/metrics/answer_relevancy/answer_relevancy.py:54]().
2.  **`a_measure(test_case)`**: Asynchronous entry point [deepeval/metrics/answer_relevancy/answer_relevancy.py:110]().
3.  **`success`**: Attribute indicating the pass/fail status based on the threshold [deepeval/metrics/answer_relevancy/answer_relevancy.py:98]().
4.  **`score`**: Attribute storing the numerical result [deepeval/metrics/answer_relevancy/answer_relevancy.py:96]().

**Sources:** [deepeval/metrics/answer_relevancy/answer_relevancy.py:27-108](), [deepeval/metrics/summarization/summarization.py:33-70]()

### Example: Custom Metric Pattern

Custom metrics typically follow a "Generate -> Verdict -> Score" pattern, as seen in the built-in implementations like `AnswerRelevancyMetric`.

```mermaid
graph TD
    subgraph "CustomMetric_measure"
        Start["measure()"] --> Init["initialize_model()"]
        Init --> Check["check_llm_test_case_params()"]
        Check --> Gen["_generate_verdicts()"]
        Gen --> Calc["_calculate_score()"]
        Calc --> Reason["_generate_reason()"]
    end

    subgraph "Data_Extraction_Utilities"
        Gen -.-> GenSch["generate_with_schema_and_extract()"]
        Reason -.-> GenSch
    end
```

**Sources:** [deepeval/metrics/answer_relevancy/answer_relevancy.py:54-108](), [deepeval/metrics/summarization/summarization.py:71-134]()

### Key Helper Functions

DeepEval provides several utilities in `deepeval/metrics/utils.py` to simplify custom metric implementation:

*   `initialize_model(model)`: Standardizes model loading for any provider [deepeval/metrics/utils.py:16]().
*   `check_llm_test_case_params()`: Ensures the `LLMTestCase` has the required fields (e.g., `actual_output`) [deepeval/metrics/utils.py:17]().
*   `generate_with_schema_and_extract()`: Handles structured output from LLMs using Pydantic schemas [deepeval/metrics/utils.py:18]().
*   `construct_verbose_logs()`: Standardizes the formatting of debug logs for the UI/CLI [deepeval/metrics/utils.py:14]().

**Sources:** [deepeval/metrics/utils.py:10-20](), [deepeval/metrics/g_eval/g_eval.py:13-20]()

---

## Conversational and Multimodal Variants

Custom metrics can be tailored for conversational or multimodal contexts:

*   **`ConversationalGEval`**: Extends GEval for `ConversationalTestCase`, evaluating the entire history or specific turns [deepeval/metrics/conversational_g_eval/conversational_g_eval.py:15-45]().
*   **Multimodal Support**: Metrics like `FaithfulnessMetric` check `test_case.multimodal` to adjust prompts for image content [deepeval/metrics/faithfulness/faithfulness.py:70-84]().
*   **`BaseConversationalMetric`**: Base class for metrics that operate on conversational turns rather than single inputs [deepeval/metrics/knowledge_retention/knowledge_retention.py:26]().

**Sources:** [deepeval/metrics/knowledge_retention/knowledge_retention.py:26-45](), [deepeval/metrics/contextual_precision/contextual_precision.py:28-54](), [deepeval/metrics/faithfulness/faithfulness.py:29-47]()

---

# Page: Built-in Metric Implementations

# Built-in Metric Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/metrics/answer_relevancy/answer_relevancy.py](deepeval/metrics/answer_relevancy/answer_relevancy.py)
- [deepeval/metrics/answer_relevancy/schema.py](deepeval/metrics/answer_relevancy/schema.py)
- [deepeval/metrics/answer_relevancy/template.py](deepeval/metrics/answer_relevancy/template.py)
- [deepeval/metrics/argument_correctness/argument_correctness.py](deepeval/metrics/argument_correctness/argument_correctness.py)
- [deepeval/metrics/argument_correctness/schema.py](deepeval/metrics/argument_correctness/schema.py)
- [deepeval/metrics/argument_correctness/template.py](deepeval/metrics/argument_correctness/template.py)
- [deepeval/metrics/bias/bias.py](deepeval/metrics/bias/bias.py)
- [deepeval/metrics/bias/schema.py](deepeval/metrics/bias/schema.py)
- [deepeval/metrics/bias/template.py](deepeval/metrics/bias/template.py)
- [deepeval/metrics/contextual_precision/contextual_precision.py](deepeval/metrics/contextual_precision/contextual_precision.py)
- [deepeval/metrics/contextual_precision/schema.py](deepeval/metrics/contextual_precision/schema.py)
- [deepeval/metrics/contextual_precision/template.py](deepeval/metrics/contextual_precision/template.py)
- [deepeval/metrics/contextual_recall/contextual_recall.py](deepeval/metrics/contextual_recall/contextual_recall.py)
- [deepeval/metrics/contextual_recall/schema.py](deepeval/metrics/contextual_recall/schema.py)
- [deepeval/metrics/contextual_recall/template.py](deepeval/metrics/contextual_recall/template.py)
- [deepeval/metrics/contextual_relevancy/contextual_relevancy.py](deepeval/metrics/contextual_relevancy/contextual_relevancy.py)
- [deepeval/metrics/contextual_relevancy/schema.py](deepeval/metrics/contextual_relevancy/schema.py)
- [deepeval/metrics/contextual_relevancy/template.py](deepeval/metrics/contextual_relevancy/template.py)
- [deepeval/metrics/conversational_dag/templates.py](deepeval/metrics/conversational_dag/templates.py)
- [deepeval/metrics/exact_match/exact_match.py](deepeval/metrics/exact_match/exact_match.py)
- [deepeval/metrics/faithfulness/faithfulness.py](deepeval/metrics/faithfulness/faithfulness.py)
- [deepeval/metrics/faithfulness/schema.py](deepeval/metrics/faithfulness/schema.py)
- [deepeval/metrics/faithfulness/template.py](deepeval/metrics/faithfulness/template.py)
- [deepeval/metrics/g_eval/g_eval.py](deepeval/metrics/g_eval/g_eval.py)
- [deepeval/metrics/goal_accuracy/goal_accuracy.py](deepeval/metrics/goal_accuracy/goal_accuracy.py)
- [deepeval/metrics/hallucination/hallucination.py](deepeval/metrics/hallucination/hallucination.py)
- [deepeval/metrics/hallucination/schema.py](deepeval/metrics/hallucination/schema.py)
- [deepeval/metrics/hallucination/template.py](deepeval/metrics/hallucination/template.py)
- [deepeval/metrics/json_correctness/json_correctness.py](deepeval/metrics/json_correctness/json_correctness.py)
- [deepeval/metrics/knowledge_retention/knowledge_retention.py](deepeval/metrics/knowledge_retention/knowledge_retention.py)
- [deepeval/metrics/mcp/mcp_task_completion.py](deepeval/metrics/mcp/mcp_task_completion.py)
- [deepeval/metrics/mcp/multi_turn_mcp_use_metric.py](deepeval/metrics/mcp/multi_turn_mcp_use_metric.py)
- [deepeval/metrics/mcp/schema.py](deepeval/metrics/mcp/schema.py)
- [deepeval/metrics/mcp/template.py](deepeval/metrics/mcp/template.py)
- [deepeval/metrics/mcp_use_metric/__init__.py](deepeval/metrics/mcp_use_metric/__init__.py)
- [deepeval/metrics/mcp_use_metric/mcp_use_metric.py](deepeval/metrics/mcp_use_metric/mcp_use_metric.py)
- [deepeval/metrics/mcp_use_metric/schema.py](deepeval/metrics/mcp_use_metric/schema.py)
- [deepeval/metrics/mcp_use_metric/template.py](deepeval/metrics/mcp_use_metric/template.py)
- [deepeval/metrics/misuse/__init__.py](deepeval/metrics/misuse/__init__.py)
- [deepeval/metrics/misuse/misuse.py](deepeval/metrics/misuse/misuse.py)
- [deepeval/metrics/misuse/schema.py](deepeval/metrics/misuse/schema.py)
- [deepeval/metrics/misuse/template.py](deepeval/metrics/misuse/template.py)
- [deepeval/metrics/multimodal_metrics/image_coherence/image_coherence.py](deepeval/metrics/multimodal_metrics/image_coherence/image_coherence.py)
- [deepeval/metrics/multimodal_metrics/image_editing/image_editing.py](deepeval/metrics/multimodal_metrics/image_editing/image_editing.py)
- [deepeval/metrics/multimodal_metrics/image_helpfulness/image_helpfulness.py](deepeval/metrics/multimodal_metrics/image_helpfulness/image_helpfulness.py)
- [deepeval/metrics/multimodal_metrics/image_reference/image_reference.py](deepeval/metrics/multimodal_metrics/image_reference/image_reference.py)
- [deepeval/metrics/multimodal_metrics/text_to_image/text_to_image.py](deepeval/metrics/multimodal_metrics/text_to_image/text_to_image.py)
- [deepeval/metrics/non_advice/__init__.py](deepeval/metrics/non_advice/__init__.py)
- [deepeval/metrics/non_advice/non_advice.py](deepeval/metrics/non_advice/non_advice.py)
- [deepeval/metrics/non_advice/schema.py](deepeval/metrics/non_advice/schema.py)
- [deepeval/metrics/non_advice/template.py](deepeval/metrics/non_advice/template.py)
- [deepeval/metrics/pattern_match/pattern_match.py](deepeval/metrics/pattern_match/pattern_match.py)
- [deepeval/metrics/pii_leakage/__init__.py](deepeval/metrics/pii_leakage/__init__.py)
- [deepeval/metrics/pii_leakage/pii_leakage.py](deepeval/metrics/pii_leakage/pii_leakage.py)
- [deepeval/metrics/pii_leakage/schema.py](deepeval/metrics/pii_leakage/schema.py)
- [deepeval/metrics/pii_leakage/template.py](deepeval/metrics/pii_leakage/template.py)
- [deepeval/metrics/plan_adherence/plan_adherence.py](deepeval/metrics/plan_adherence/plan_adherence.py)
- [deepeval/metrics/plan_quality/plan_quality.py](deepeval/metrics/plan_quality/plan_quality.py)
- [deepeval/metrics/prompt_alignment/prompt_alignment.py](deepeval/metrics/prompt_alignment/prompt_alignment.py)
- [deepeval/metrics/ragas.py](deepeval/metrics/ragas.py)
- [deepeval/metrics/role_violation/__init__.py](deepeval/metrics/role_violation/__init__.py)
- [deepeval/metrics/role_violation/role_violation.py](deepeval/metrics/role_violation/role_violation.py)
- [deepeval/metrics/role_violation/schema.py](deepeval/metrics/role_violation/schema.py)
- [deepeval/metrics/role_violation/template.py](deepeval/metrics/role_violation/template.py)
- [deepeval/metrics/step_efficiency/step_efficiency.py](deepeval/metrics/step_efficiency/step_efficiency.py)
- [deepeval/metrics/summarization/schema.py](deepeval/metrics/summarization/schema.py)
- [deepeval/metrics/summarization/summarization.py](deepeval/metrics/summarization/summarization.py)
- [deepeval/metrics/task_completion/schema.py](deepeval/metrics/task_completion/schema.py)
- [deepeval/metrics/task_completion/task_completion.py](deepeval/metrics/task_completion/task_completion.py)
- [deepeval/metrics/task_completion/template.py](deepeval/metrics/task_completion/template.py)
- [deepeval/metrics/tool_correctness/schema.py](deepeval/metrics/tool_correctness/schema.py)
- [deepeval/metrics/tool_correctness/template.py](deepeval/metrics/tool_correctness/template.py)
- [deepeval/metrics/tool_use/__init__.py](deepeval/metrics/tool_use/__init__.py)
- [deepeval/metrics/tool_use/schema.py](deepeval/metrics/tool_use/schema.py)
- [deepeval/metrics/tool_use/template.py](deepeval/metrics/tool_use/template.py)
- [deepeval/metrics/tool_use/tool_use.py](deepeval/metrics/tool_use/tool_use.py)
- [deepeval/metrics/topic_adherence/__init__.py](deepeval/metrics/topic_adherence/__init__.py)
- [deepeval/metrics/topic_adherence/schema.py](deepeval/metrics/topic_adherence/schema.py)
- [deepeval/metrics/topic_adherence/template.py](deepeval/metrics/topic_adherence/template.py)
- [deepeval/metrics/topic_adherence/topic_adherence.py](deepeval/metrics/topic_adherence/topic_adherence.py)
- [deepeval/metrics/toxicity/schema.py](deepeval/metrics/toxicity/schema.py)
- [deepeval/metrics/toxicity/template.py](deepeval/metrics/toxicity/template.py)
- [deepeval/metrics/toxicity/toxicity.py](deepeval/metrics/toxicity/toxicity.py)
- [deepeval/metrics/turn_contextual_precision/__init__.py](deepeval/metrics/turn_contextual_precision/__init__.py)
- [deepeval/metrics/turn_contextual_precision/schema.py](deepeval/metrics/turn_contextual_precision/schema.py)
- [deepeval/metrics/turn_contextual_precision/template.py](deepeval/metrics/turn_contextual_precision/template.py)
- [deepeval/metrics/turn_contextual_precision/turn_contextual_precision.py](deepeval/metrics/turn_contextual_precision/turn_contextual_precision.py)
- [deepeval/metrics/turn_contextual_recall/__init__.py](deepeval/metrics/turn_contextual_recall/__init__.py)
- [deepeval/metrics/turn_contextual_recall/schema.py](deepeval/metrics/turn_contextual_recall/schema.py)
- [deepeval/metrics/turn_contextual_recall/template.py](deepeval/metrics/turn_contextual_recall/template.py)
- [deepeval/metrics/turn_contextual_recall/turn_contextual_recall.py](deepeval/metrics/turn_contextual_recall/turn_contextual_recall.py)
- [deepeval/metrics/turn_contextual_relevancy/__init__.py](deepeval/metrics/turn_contextual_relevancy/__init__.py)
- [deepeval/metrics/turn_contextual_relevancy/schema.py](deepeval/metrics/turn_contextual_relevancy/schema.py)
- [deepeval/metrics/turn_contextual_relevancy/template.py](deepeval/metrics/turn_contextual_relevancy/template.py)
- [deepeval/metrics/turn_contextual_relevancy/turn_contextual_relevancy.py](deepeval/metrics/turn_contextual_relevancy/turn_contextual_relevancy.py)
- [deepeval/metrics/turn_faithfulness/__init__.py](deepeval/metrics/turn_faithfulness/__init__.py)
- [deepeval/metrics/turn_faithfulness/schema.py](deepeval/metrics/turn_faithfulness/schema.py)
- [deepeval/metrics/turn_faithfulness/template.py](deepeval/metrics/turn_faithfulness/template.py)
- [deepeval/metrics/turn_faithfulness/turn_faithfulness.py](deepeval/metrics/turn_faithfulness/turn_faithfulness.py)

</details>



This page documents the concrete implementations of DeepEval's built-in evaluation metrics. Each metric is a subclass of `BaseMetric` or `BaseConversationalMetric` that measures specific quality dimensions of LLM outputs. For information about the base metric interfaces and custom metric creation, see [GEval and Custom Metrics](3.2). For details on the metric execution pipeline and measurement workflow, see [Metric Execution Pipeline](3.4).

## Metric Catalog Overview

DeepEval provides 40+ built-in metrics organized into several categories: RAG metrics, content quality metrics, safety/compliance metrics, task-specific metrics, agentic metrics, conversational metrics, MCP (Model Context Protocol) metrics, and multimodal metrics. All metrics share a common implementation pattern with sync/async measurement methods, configurable thresholds, and optional reason generation.

### Complete Metric Listing

| Category | Metric Class | Purpose | Required Test Case Params |
|----------|-------------|---------|---------------------------|
| **RAG** | `FaithfulnessMetric` | Measures factual consistency with retrieval context | INPUT, ACTUAL_OUTPUT, RETRIEVAL_CONTEXT |
| | `AnswerRelevancyMetric` | Evaluates output relevance to input | INPUT, ACTUAL_OUTPUT |
| | `ContextualRecallMetric` | Measures context coverage of expected output | INPUT, RETRIEVAL_CONTEXT, EXPECTED_OUTPUT |
| | `ContextualPrecisionMetric` | Evaluates context ranking quality | INPUT, RETRIEVAL_CONTEXT, EXPECTED_OUTPUT |
| | `ContextualRelevancyMetric` | Measures context relevance to input | INPUT, RETRIEVAL_CONTEXT |
| | `HallucinationMetric` | Detects unsupported claims | INPUT, ACTUAL_OUTPUT, CONTEXT |
| **Content Quality** | `SummarizationMetric` | Evaluates summary alignment and coverage | INPUT, ACTUAL_OUTPUT |
| | `BiasMetric` | Detects biased opinions | INPUT, ACTUAL_OUTPUT |
| | `ToxicityMetric` | Identifies toxic content | INPUT, ACTUAL_OUTPUT |
| **Safety** | `PIILeakageMetric` | Detects personally identifiable information | INPUT, ACTUAL_OUTPUT |
| **Agentic** | `ToolUseMetric` | Evaluates tool calling accuracy and argument precision | Tool call history |
| | `PlanAdherenceMetric` | Measures adherence to generated plans | INPUT, ACTUAL_OUTPUT |
| | `GoalAccuracyMetric` | Measures goal achievement | INPUT, ACTUAL_OUTPUT |
| **Conversational** | `KnowledgeRetentionMetric` | Detects information loss across turns | Multi-turn conversation |
| **MCP** | `MCPTaskCompletionMetric` | Evaluates task completion for MCP tools | INPUT, ACTUAL_OUTPUT |
| | `MultiTurnMCPUseMetric` | Measures correct MCP tool selection in conversations | Multi-turn conversation |

**Sources:** [deepeval/metrics/faithfulness/faithfulness.py:30-34](), [deepeval/metrics/answer_relevancy/answer_relevancy.py:28-31](), [deepeval/metrics/contextual_recall/contextual_recall.py:32-36](), [deepeval/metrics/contextual_precision/contextual_precision.py:29-33](), [deepeval/metrics/contextual_relevancy/contextual_relevancy.py:32-35](), [deepeval/metrics/summarization/summarization.py:35-38](), [deepeval/metrics/hallucination/hallucination.py:27-31]()

### Metric Implementation Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        BaseMetric["BaseMetric"]
        BaseConversationalMetric["BaseConversationalMetric"]
    end
    
    subgraph "RAG Metrics"
        FaithfulnessMetric["FaithfulnessMetric"]
        AnswerRelevancyMetric["AnswerRelevancyMetric"]
        ContextualRecallMetric["ContextualRecallMetric"]
        ContextualPrecisionMetric["ContextualPrecisionMetric"]
        ContextualRelevancyMetric["ContextualRelevancyMetric"]
        HallucinationMetric["HallucinationMetric"]
    end
    
    subgraph "Content Quality Metrics"
        SummarizationMetric["SummarizationMetric"]
        BiasMetric["BiasMetric"]
        ToxicityMetric["ToxicityMetric"]
    end
    
    subgraph "Conversational & Agentic Metrics"
        KnowledgeRetentionMetric["KnowledgeRetentionMetric"]
        MultiTurnMCPUseMetric["MultiTurnMCPUseMetric"]
    end
    
    BaseMetric --> FaithfulnessMetric
    BaseMetric --> AnswerRelevancyMetric
    BaseMetric --> ContextualRecallMetric
    BaseMetric --> ContextualPrecisionMetric
    BaseMetric --> ContextualRelevancyMetric
    BaseMetric --> HallucinationMetric
    BaseMetric --> SummarizationMetric
    BaseMetric --> BiasMetric
    BaseMetric --> ToxicityMetric
    
    BaseConversationalMetric --> KnowledgeRetentionMetric
```

**Sources:** [deepeval/metrics/faithfulness/faithfulness.py:29](), [deepeval/metrics/knowledge_retention/knowledge_retention.py:26](), [deepeval/metrics/summarization/summarization.py:33](), [deepeval/metrics/bias/bias.py:27](), [deepeval/metrics/toxicity/toxicity.py:27]()

## RAG Metrics

RAG metrics evaluate the quality of retrieval-augmented generation systems by measuring factual consistency, relevance, and context utilization.

### FaithfulnessMetric

`FaithfulnessMetric` measures whether the actual output contains only information supported by the retrieval context. It extracts claims from the output and verifies each claim against extracted truths from the context.

#### Implementation Structure

The metric follows a multi-step evaluation pattern:
1. **Truth Extraction**: Extracts factual statements from `retrieval_context` using `FaithfulnessTemplate.generate_truths()` [deepeval/metrics/faithfulness/faithfulness.py:99-101]()
2. **Claim Extraction**: Extracts claims from `actual_output` using `FaithfulnessTemplate.generate_claims()` [deepeval/metrics/faithfulness/faithfulness.py:102]()
3. **Verdict Generation**: Evaluates each claim against truths, producing `FaithfulnessVerdict` objects with "yes", "no", or "idk" verdicts [deepeval/metrics/faithfulness/faithfulness.py:103]()
4. **Score Calculation**: Computes score based on the ratio of faithful claims [deepeval/metrics/faithfulness/faithfulness.py:104]()
5. **Reason Generation**: Aggregates contradictions into a natural language explanation [deepeval/metrics/faithfulness/faithfulness.py:105]()

```mermaid
graph LR
    subgraph "FaithfulnessMetric Evaluation Flow"
        Input["test_case.retrieval_context<br/>test_case.actual_output"]
        
        ExtractTruths["_generate_truths()<br/>_a_generate_truths()"]
        ExtractClaims["_generate_claims()<br/>_a_generate_claims()"]
        
        Truths["truths: List[str]<br/>Factual statements"]
        Claims["claims: List[str]<br/>Output assertions"]
        
        GenerateVerdicts["_generate_verdicts()<br/>_a_generate_verdicts()"]
        
        Verdicts["verdicts: List[FaithfulnessVerdict]<br/>claim, verdict, reason"]
        
        CalculateScore["_calculate_score()<br/>faithful_count / total"]
        
        GenerateReason["_generate_reason()<br/>_a_generate_reason()"]
        
        Output["score: float<br/>reason: str<br/>success: bool"]
    end
    
    Input --> ExtractTruths
    Input --> ExtractClaims
    ExtractTruths --> Truths
    ExtractClaims --> Claims
    Truths --> GenerateVerdicts
    Claims --> GenerateVerdicts
    GenerateVerdicts --> Verdicts
    Verdicts --> CalculateScore
    Verdicts --> GenerateReason
    CalculateScore --> Output
    GenerateReason --> Output
```

**Sources:** [deepeval/metrics/faithfulness/faithfulness.py:29-165]()

#### Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `threshold` | `float` | 0.5 | Minimum score for success [deepeval/metrics/faithfulness/faithfulness.py:48]() |
| `model` | `Union[str, DeepEvalBaseLLM]` | None | Evaluation model [deepeval/metrics/faithfulness/faithfulness.py:49]() |
| `include_reason` | `bool` | True | Generate natural language reason [deepeval/metrics/faithfulness/faithfulness.py:51]() |
| `async_mode` | `bool` | True | Use async evaluation [deepeval/metrics/faithfulness/faithfulness.py:52]() |
| `truths_extraction_limit` | `int` | None | Limit number of truths extracted [deepeval/metrics/faithfulness/faithfulness.py:58]() |
| `penalize_ambiguous_claims` | `bool` | False | Penalize "idk" verdicts in reason generation [deepeval/metrics/faithfulness/faithfulness.py:56]() |

**Sources:** [deepeval/metrics/faithfulness/faithfulness.py:36-61]()

### AnswerRelevancyMetric

`AnswerRelevancyMetric` evaluates whether the actual output is relevant to the input query by breaking the output into statements and checking each statement's relevance.

#### Evaluation Process

1. **Statement Extraction**: Splits `actual_output` into atomic statements using `_generate_statements` [deepeval/metrics/answer_relevancy/answer_relevancy.py:90-92]()
2. **Verdict Generation**: For each statement, determines if it addresses the input using `_generate_verdicts` [deepeval/metrics/answer_relevancy/answer_relevancy.py:93-95]()
3. **Score Calculation**: Computes relevance score based on verdicts [deepeval/metrics/answer_relevancy/answer_relevancy.py:96]()
4. **Reason Generation**: Generates explanation for the relevancy score [deepeval/metrics/answer_relevancy/answer_relevancy.py:97]()

**Sources:** [deepeval/metrics/answer_relevancy/answer_relevancy.py:27-108]()

### ContextualRecallMetric

`ContextualRecallMetric` measures what proportion of the expected output can be attributed to the retrieval context. It evaluates whether the retrieved contexts contain the information needed to produce the expected answer.

**Score Calculation:** Derived from the ratio of supported sentences in the expected output [deepeval/metrics/contextual_recall/contextual_recall.py:101]().

**Sources:** [deepeval/metrics/contextual_recall/contextual_recall.py:30-111]()

### ContextualPrecisionMetric

`ContextualPrecisionMetric` evaluates the ranking quality of retrieval contexts by measuring whether relevant contexts appear before irrelevant ones.

#### Precision Calculation Algorithm

The metric computes precision by verifying each context against the input and expected output:
1. For each retrieval context, generate a verdict using `_generate_verdicts` [deepeval/metrics/contextual_precision/contextual_precision.py:97-104]()
2. Calculate the precision score using `_calculate_score` [deepeval/metrics/contextual_precision/contextual_precision.py:105]()

**Sources:** [deepeval/metrics/contextual_precision/contextual_precision.py:28-115]()

### ContextualRelevancyMetric

`ContextualRelevancyMetric` measures what fraction of the retrieval context is relevant to the input query. It extracts statements from each context and evaluates their relevance individually.

**Sources:** [deepeval/metrics/contextual_relevancy/contextual_relevancy.py:31-112]()

### HallucinationMetric

`HallucinationMetric` detects claims in the actual output that contradict or are unsupported by the provided context. Unlike `FaithfulnessMetric`, this metric uses the `context` parameter from the test case.

**Success logic:** `score <= threshold` (lower scores are better as they indicate fewer hallucinations) [deepeval/metrics/hallucination/hallucination.py:95]().

**Sources:** [deepeval/metrics/hallucination/hallucination.py:26-104]()

## Content Quality Metrics

### SummarizationMetric

`SummarizationMetric` evaluates summaries using two dimensions: alignment (factual consistency) and coverage (completeness). The metric combines both scores by taking their minimum [deepeval/metrics/summarization/summarization.py:120]().

#### Dual-Dimension Evaluation

```mermaid
graph TB
    subgraph "SummarizationMetric Two-Dimension Scoring"
        Input["test_case.input<br/>Original text<br/>test_case.actual_output<br/>Summary"]
        
        subgraph "Alignment Dimension"
            AlignScore["alignment_score<br/>_calculate_score(ALIGNMENT)"]
        end
        
        subgraph "Coverage Dimension"
            CoverScore["coverage_score<br/>_calculate_score(COVERAGE)"]
        end
        
        FinalScore["final_score = min(alignment, coverage)"]
    end
    
    Input --> AlignScore
    Input --> CoverScore
    AlignScore --> FinalScore
    CoverScore --> FinalScore
```

**Sources:** [deepeval/metrics/summarization/summarization.py:33-134]()

### BiasMetric and ToxicityMetric

Both metrics use an opinion extraction pattern:
1. Extract opinions from output [deepeval/metrics/bias/bias.py:85-87](), [deepeval/metrics/toxicity/toxicity.py:86-88]()
2. Classify each opinion as biased/toxic [deepeval/metrics/bias/bias.py:88-90](), [deepeval/metrics/toxicity/toxicity.py:89]()
3. Score = (bad_opinions / total_opinions) [deepeval/metrics/bias/bias.py:91](), [deepeval/metrics/toxicity/toxicity.py:90]()

**Sources:** [deepeval/metrics/bias/bias.py:27-102](), [deepeval/metrics/toxicity/toxicity.py:27-103]()

## Conversational Metrics

### KnowledgeRetentionMetric

`KnowledgeRetentionMetric` detects knowledge attrition across a conversation by tracking whether information shared in earlier turns is retained in later assistant responses.

#### Multi-Turn Evaluation Process

```mermaid
graph TD
    subgraph "KnowledgeRetentionMetric Turn Analysis"
        Conversation["ConversationalTestCase<br/>turns: List[Turn]"]
        
        ExtractKnowledge["_generate_knowledges()<br/>Extract from turns"]
        
        Knowledges["knowledges: List[Knowledge]"]
        
        GenVerdicts["_generate_verdicts()<br/>Check assistant turns"]
        
        Verdict["KnowledgeRetentionVerdict<br/>Does turn retain<br/>prior knowledge?"]
        
        CalcScore["_calculate_score()"]
        
        Result["score: 0.0-1.0"]
    end
    
    Conversation --> ExtractKnowledge
    ExtractKnowledge --> Knowledges
    Knowledges --> GenVerdicts
    GenVerdicts --> Verdict
    Verdict --> CalcScore
    CalcScore --> Result
```

**Sources:** [deepeval/metrics/knowledge_retention/knowledge_retention.py:26-95]()

## Common Implementation Patterns

### Dual-Mode Execution Pattern

All metrics support sync and async execution. The `measure` method checks `self.async_mode` and either runs a blocking event loop or executes sync logic:

```mermaid
graph LR
    subgraph "Metric Measurement Flow"
        Measure["measure(test_case)"]
        
        CheckMode{"async_mode?"}
        
        SyncPath["Execute _generate_*()<br/>methods directly"]
        
        AsyncPath["Run a_measure()<br/>in event loop"]
        
        AMeasure["a_measure(test_case)"]
        
        AsyncExec["Execute _a_generate_*()<br/>methods"]
        
        Result["Set score, reason, success<br/>Return score"]
    end
    
    Measure --> CheckMode
    CheckMode -->|False| SyncPath
    CheckMode -->|True| AsyncPath
    SyncPath --> Result
    AsyncPath --> AMeasure
    AMeasure --> AsyncExec
    AsyncExec --> Result
```

**Sources:** [deepeval/metrics/faithfulness/faithfulness.py:85-117](), [deepeval/metrics/answer_relevancy/answer_relevancy.py:76-108]()

### Schema-Based LLM Response Parsing

Metrics define Pydantic schemas to structure LLM responses. For example, `AnswerRelevancyMetric` uses `AnswerRelevancyVerdict` and `Verdicts` schemas [deepeval/metrics/answer_relevancy/answer_relevancy.py:19-24]().

```mermaid
graph TD
    subgraph "LLM Response Handling"
        Prompt["Template.generate_*()"]
        
        GenSchema["generate_with_schema_and_extract()"]
        
        SchemaObj["Schema instance<br/>e.g. Verdicts, Truths"]
        
        Score["_calculate_score()"]
    end
    
    Prompt --> GenSchema
    GenSchema --> SchemaObj
    SchemaObj --> Score
```

**Sources:** [deepeval/metrics/faithfulness/faithfulness.py:187-193](), [deepeval/metrics/answer_relevancy/answer_relevancy.py:175-181](), [deepeval/metrics/summarization/summarization.py:15-16]()

### Strict Mode and Threshold Handling

**Strict Mode Behavior:**
- Sets `self.threshold = 1` for positive metrics [deepeval/metrics/faithfulness/faithfulness.py:48]().
- Sets `self.threshold = 0` for negative metrics like Toxicity [deepeval/metrics/toxicity/toxicity.py:44]().
- For `GEval`, strict mode converts the raw score to an integer [deepeval/metrics/g_eval/g_eval.py:139]().

**Sources:** [deepeval/metrics/faithfulness/faithfulness.py:48](), [deepeval/metrics/hallucination/hallucination.py:45](), [deepeval/metrics/g_eval/g_eval.py:135-141]()

---

# Page: Metric Execution Pipeline

# Metric Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/cli/main.py](deepeval/cli/main.py)
- [deepeval/cli/server.py](deepeval/cli/server.py)
- [deepeval/cli/utils.py](deepeval/cli/utils.py)
- [deepeval/key_handler.py](deepeval/key_handler.py)
- [deepeval/metrics/answer_relevancy/answer_relevancy.py](deepeval/metrics/answer_relevancy/answer_relevancy.py)
- [deepeval/metrics/bias/bias.py](deepeval/metrics/bias/bias.py)
- [deepeval/metrics/contextual_precision/contextual_precision.py](deepeval/metrics/contextual_precision/contextual_precision.py)
- [deepeval/metrics/contextual_recall/contextual_recall.py](deepeval/metrics/contextual_recall/contextual_recall.py)
- [deepeval/metrics/contextual_relevancy/contextual_relevancy.py](deepeval/metrics/contextual_relevancy/contextual_relevancy.py)
- [deepeval/metrics/faithfulness/faithfulness.py](deepeval/metrics/faithfulness/faithfulness.py)
- [deepeval/metrics/g_eval/g_eval.py](deepeval/metrics/g_eval/g_eval.py)
- [deepeval/metrics/hallucination/hallucination.py](deepeval/metrics/hallucination/hallucination.py)
- [deepeval/metrics/indicator.py](deepeval/metrics/indicator.py)
- [deepeval/metrics/knowledge_retention/knowledge_retention.py](deepeval/metrics/knowledge_retention/knowledge_retention.py)
- [deepeval/metrics/summarization/summarization.py](deepeval/metrics/summarization/summarization.py)
- [deepeval/metrics/toxicity/toxicity.py](deepeval/metrics/toxicity/toxicity.py)
- [deepeval/metrics/utils.py](deepeval/metrics/utils.py)
- [deepeval/models/__init__.py](deepeval/models/__init__.py)
- [deepeval/models/llms/__init__.py](deepeval/models/llms/__init__.py)

</details>



## Purpose and Scope

This page explains how DeepEval executes metrics during evaluation, including synchronous and asynchronous execution modes, parallel metric processing, progress tracking, and the LLM-as-judge evaluation pattern. The pipeline is designed to maximize throughput via concurrency while providing real-time feedback and robust error handling.

---

## Execution Architecture Overview

The metric execution pipeline processes test cases through a series of stages: parameter validation, cache lookup, execution (sync or async), and result persistence.

### Natural Language to Code Entity Mapping: Execution Flow

The following diagram maps the logical stages of evaluation to the specific classes and functions in the codebase.

```mermaid
graph TB
    subgraph "Input Space"
        TC["LLMTestCase"]
        CTC["ConversationalTestCase"]
    end

    subgraph "Validation & Setup"
        Val["check_llm_test_case_params()<br/>deepeval/metrics/utils.py"]
        ValConv["check_conversational_test_case_params()<br/>deepeval/metrics/utils.py"]
        Ind["metric_progress_indicator()<br/>deepeval/metrics/indicator.py"]
    end

    subgraph "Execution Engine"
        Execute["measure() / a_measure()"]
        Judge["LLM-as-Judge Patterns<br/>e.g., generate_with_schema_and_extract()"]
        Schema["Pydantic Schemas<br/>deepeval/metrics/*/schema.py"]
    end

    subgraph "Persistence"
        Cache["Cache.get_metric_data()<br/>deepeval/test_run/cache.py"]
        TR["global_test_run_manager<br/>deepeval/test_run/test_run.py"]
    end

    TC --> Val
    CTC --> ValConv
    Val --> Cache
    ValConv --> Cache
    Cache -->|"Miss"| Ind
    Ind --> Execute
    Execute --> Judge
    Judge --> Schema
    Schema --> TR
```

Sources: [deepeval/metrics/indicator.py:41-48](), [deepeval/metrics/utils.py:233-240](), [deepeval/metrics/g_eval/g_eval.py:104-106](), [deepeval/test_run/test_run.py:42-45]()

---

## The Measure Method Pattern

All metrics implement a dual-method pattern: `measure()` for synchronous execution and `a_measure()` for asynchronous execution. 

### Synchronous vs Asynchronous Orchestration

The `measure()` method typically acts as a wrapper that detects the environment. If `async_mode` is enabled (default), it creates an event loop to run the asynchronous `a_measure()` implementation.

```python
# Standard implementation pattern in metrics (e.g., G-Eval)
def measure(self, test_case: LLMTestCase, ...):
    # ... validation ...
    with metric_progress_indicator(self, ...):
        if self.async_mode:
            loop = get_or_create_event_loop()
            coro = self.a_measure(test_case, ...)
            loop.run_until_complete(coro)
        else:
            # Synchronous logic
            self.score = self._evaluate(test_case)
    return self.score
```

Sources: [deepeval/metrics/g_eval/g_eval.py:81-125](), [deepeval/metrics/faithfulness/faithfulness.py:62-95](), [deepeval/metrics/indicator.py:25-38]()

### Event Loop Management
DeepEval uses utility functions to handle complex async environments, such as Jupyter notebooks where an event loop is already running.

| Function | Logic | Source |
|----------|-------|--------|
| `get_or_create_event_loop` | Uses `nest_asyncio` if loop is running; creates new loop if closed. | [deepeval/utils.py:193-204]() |
| `metric_progress_indicator` | Context manager for `rich.progress` and telemetry capture. | [deepeval/metrics/indicator.py:41-71]() |

---

## Parallel Metric Execution

When running evaluations, DeepEval executes multiple metrics for a single test case in parallel using `asyncio.gather`.

### Parallel Execution Pipeline

The `measure_metrics_with_indicator` function in `deepeval/metrics/indicator.py` is the primary entry point for concurrent evaluation.

```mermaid
sequenceDiagram
    participant E as evaluate()
    participant I as measure_metrics_with_indicator
    participant P as Rich Progress
    participant T as measure_metric_task

    E->>I: List[BaseMetric], LLMTestCase
    I->>P: Start Progress Context
    loop For each Metric
        I->>P: add_task(metric.name)
        I->>T: Create Async Task
    end
    I->>T: asyncio.gather(*tasks)
    par Concurrent Execution
        T->>T: metric.a_measure()
        T-->>P: progress.update(advance=100)
    end
    T-->>I: All Metrics Complete
    I-->>E: Return results
```

Sources: [deepeval/metrics/indicator.py:157-183](), [deepeval/metrics/indicator.py:73-83]()

### measure_metric_task Logic
This function wraps individual metric execution to provide:
1.  **Cache Restoration**: If a result exists in `Cache`, it bypasses execution and restores the metric state (`score`, `reason`, `evaluation_cost`, `verbose_logs`) [deepeval/metrics/indicator.py:86-98]().
2.  **Error Isolation**: If `ignore_errors` is true, an exception in one metric won't stop others; the error is captured in `metric.error` and `metric.success` is set to `False` [deepeval/metrics/indicator.py:139-143]().
3.  **Parameter Skipping**: Handles `MissingTestCaseParamsError` by marking `metric.skipped = True` if the configuration allows [deepeval/metrics/indicator.py:109-112]().

---

## LLM-as-Judge Pattern

DeepEval metrics leverage LLMs to perform complex reasoning. This is standardized through template classes and schema-based extraction.

### Execution Flow: From Prompt to Score

1.  **Template Generation**: Metrics use templates to construct prompts for extraction (e.g., `_a_generate_claims`) and verdict calculation [deepeval/metrics/faithfulness/faithfulness.py:148-152]().
2.  **Schema Enforcement**: Metrics use `a_generate_with_schema_and_extract` to enforce structured output via Pydantic models [deepeval/metrics/faithfulness/faithfulness.py:187-193]().
3.  **Verdict Logic**: The judge model compares extracted data (e.g., `claims` vs `truths`) to output verdicts with associated reasons [deepeval/metrics/faithfulness/faithfulness.py:171-180]().

Sources: [deepeval/metrics/faithfulness/faithfulness.py:167-193](), [deepeval/metrics/answer_relevancy/answer_relevancy.py:175-181]()

---

## Cost and Progress Tracking

### Evaluation Cost Accrual
Metrics track their own costs during execution. If a native model is used, `evaluation_cost` is initialized to 0 and updated based on token usage.
- **Initialization**: Metrics set `self.evaluation_cost = 0` if `using_native_model` is True [deepeval/metrics/g_eval/g_eval.py:102]().
- **Restoration**: Cached results restore previous `evaluation_cost` [deepeval/metrics/indicator.py:97]().

### Progress Tracking (Rich)
DeepEval uses the `rich` library to provide a terminal-based UI.
- **`metric_progress_indicator`**: A context manager that creates a `Progress` bar and a `SpinnerColumn` [deepeval/metrics/indicator.py:57-68]().
- **`format_metric_description`**: Generates the UI text, including the metric name, model name, and mode [deepeval/metrics/indicator.py:25-37]().

Sources: [deepeval/metrics/indicator.py:1-100](), [deepeval/metrics/g_eval/g_eval.py:102-106]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/progress_context.py](deepeval/progress_context.py)
- [deepeval/synthesizer/chunking/context_generator.py](deepeval/synthesizer/chunking/context_generator.py)
- [deepeval/synthesizer/chunking/doc_chunker.py](deepeval/synthesizer/chunking/doc_chunker.py)
- [deepeval/synthesizer/synthesizer.py](deepeval/synthesizer/synthesizer.py)
- [deepeval/synthesizer/utils.py](deepeval/synthesizer/utils.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/utils.py](deepeval/utils.py)
- [tests/test_core/test_synthesizer/test_doc_chunker.py](tests/test_core/test_synthesizer/test_doc_chunker.py)

</details>



## Purpose and Scope

Data Management in DeepEval encompasses the structures and workflows for organizing evaluation data, including golden records, test cases, datasets, and synthetic data generation. This system provides the foundation for storing expected inputs/outputs, managing evaluation datasets, and generating synthetic test data from documents or scratch.

For information about running evaluations using these datasets, see [Core Evaluation System](#2). For tracing and production monitoring, see [Tracing and Observability](#5).

---

## Core Data Structures

DeepEval's data management revolves around three primary structures: **Golden records** (expected data), **Test Cases** (runtime data), and **Evaluation Datasets** (collections of evaluation data).

```mermaid
graph TB
    subgraph "Golden Records"
        Golden["Golden<br/>(Single-turn)"]
        ConvGolden["ConversationalGolden<br/>(Multi-turn)"]
    end
    
    subgraph "Test Cases"
        LLMTestCase["LLMTestCase<br/>(Single-turn)"]
        ConvTestCase["ConversationalTestCase<br/>(Multi-turn)"]
        Turn["Turn<br/>(Individual message)"]
    end
    
    subgraph "Dataset Container"
        EvalDataset["EvaluationDataset<br/>_goldens<br/>_conversational_goldens<br/>_llm_test_cases<br/>_conversational_test_cases"]
    end
    
    subgraph "Supporting Data"
        ToolCall["ToolCall<br/>(Tool usage)"]
        MLLMImage["MLLMImage<br/>(Multimodal)"]
    end
    
    Golden -->|"converted to"| LLMTestCase
    ConvGolden -->|"converted to"| ConvTestCase
    ConvTestCase -->|"contains"| Turn
    
    Golden -.->|"stored in"| EvalDataset
    ConvGolden -.->|"stored in"| EvalDataset
    LLMTestCase -.->|"stored in"| EvalDataset
    ConvTestCase -.->|"stored in"| EvalDataset
    
    LLMTestCase -->|"can reference"| ToolCall
    LLMTestCase -->|"can reference"| MLLMImage
    Turn -->|"can reference"| ToolCall
```

**Sources:** [deepeval/dataset/dataset.py:69-108](), [deepeval/dataset/golden.py:8-132](), [deepeval/test_case/llm_test_case.py:217-235](), [deepeval/test_case/conversational_test_case.py:39-165]()

### Golden Records

Golden records represent the **expected input/output pairs** for evaluation. They serve as the ground truth data against which actual LLM outputs are compared.

#### Golden (Single-turn)

The `Golden` class stores single-turn expected data with the following key fields:

| Field | Type | Description |
|-------|------|-------------|
| `input` | `str` | The input prompt or query |
| `expected_output` | `Optional[str]` | Expected response from LLM |
| `actual_output` | `Optional[str]` | Can store actual output for reference |
| `context` | `Optional[List[str]]` | Supporting context documents |
| `retrieval_context` | `Optional[List[str]]` | Retrieved documents for RAG |
| `tools_called` | `Optional[List[ToolCall]]` | Tools used during generation |
| `expected_tools` | `Optional[List[ToolCall]]` | Expected tools to be used |
| `source_file` | `Optional[str]` | Source document path |
| `additional_metadata` | `Optional[Dict]` | Custom metadata |

**Sources:** [deepeval/dataset/golden.py:8-43]()

#### ConversationalGolden (Multi-turn)

The `ConversationalGolden` class stores multi-turn conversation data:

| Field | Type | Description |
|-------|------|-------------|
| `scenario` | `str` | Conversation scenario description |
| `turns` | `Optional[List[Turn]]` | List of conversation turns |
| `expected_outcome` | `Optional[str]` | Expected conversation outcome |
| `user_description` | `Optional[str]` | User persona description |
| `context` | `Optional[List[str]]` | Supporting context |
| `additional_metadata` | `Optional[Dict]` | Custom metadata |

**Sources:** [deepeval/dataset/golden.py:108-132]()

### Test Cases

Test cases extend golden records by including **runtime data** from actual LLM execution. They are used during evaluation to compare expected vs actual outputs. For details, see [Test Cases and Data Structures](#2.1).

#### LLMTestCase

The `LLMTestCase` class includes all fields from `Golden` plus runtime-specific data. Test cases use the same validation logic as goldens, including automatic multimodal detection via pattern matching for `[DEEPEVAL:IMAGE:*]` placeholders.

**Sources:** [deepeval/test_case/llm_test_case.py:301-407]()

#### ConversationalTestCase and Turn

Multi-turn conversations use `ConversationalTestCase` which contains a list of `Turn` objects. `Turn` objects support standard roles and tool-calling data.

```python
# Turn structure
Turn(
    role="user" | "assistant",
    content=str,
    user_id=Optional[str],
    retrieval_context=Optional[List[str]],
    tools_called=Optional[List[ToolCall]],
    metadata=Optional[Dict]
)
```

**Sources:** [deepeval/test_case/conversational_test_case.py:54-121]()

### EvaluationDataset

The `EvaluationDataset` class is the **central container** for managing collections of goldens and test cases:

```mermaid
graph LR
    subgraph "EvaluationDataset Internal Storage"
        _goldens["_goldens: List[Golden]"]
        _conv_goldens["_conversational_goldens<br/>List[ConversationalGolden]"]
        _llm_cases["_llm_test_cases<br/>List[LLMTestCase]"]
        _conv_cases["_conversational_test_cases<br/>List[ConversationalTestCase]"]
    end
    
    subgraph "Public Properties"
        goldens["goldens property<br/>(returns _goldens or _conv_goldens)"]
        test_cases["test_cases property<br/>(returns _llm_cases or _conv_cases)"]
    end
    
    _goldens -.-> goldens
    _conv_goldens -.-> goldens
    _llm_cases -.-> test_cases
    _conv_cases -.-> test_cases
    
    subgraph "Dataset State"
        _multi_turn["_multi_turn: bool<br/>(determines type)"]
        _alias["_alias: Optional[str]<br/>(dataset name)"]
        _id["_id: Optional[str]<br/>(Confident AI ID)"]
    end
```

The dataset enforces type consistency - you cannot mix single-turn and multi-turn data in the same dataset instance. For details, see [Evaluation Datasets](#4.1).

**Sources:** [deepeval/dataset/dataset.py:69-208]()

---

## Synthetic Data Generation

DeepEval provides a comprehensive synthetic data generation system through the `Synthesizer` class and `ContextGenerator` for creating evaluation datasets from documents or from scratch. For details, see [Synthetic Data Generation](#4.3).

```mermaid
graph TD
    subgraph "Input Sources"
        Docs["Documents<br/>(PDF, TXT, DOCX)"]
        RawContexts["Raw Context Strings"]
        Scratch["Generate from Scratch<br/>(no input)"]
    end
    
    subgraph "Processing Pipeline"
        DocChunker["DocumentChunker<br/>chunk_doc()"]
        ContextGen["ContextGenerator<br/>generate_contexts()"]
        Synthesizer["Synthesizer<br/>generate_goldens_*()"]
    end
    
    subgraph "Generation Steps"
        GenerateInput["_generate_inputs()<br/>Create synthetic queries"]
        QualifyInput["_rewrite_inputs()<br/>Quality filtering"]
        EvolveInput["_evolve_input()<br/>Apply evolution strategies"]
        GenerateOutput["Generate expected_output<br/>(optional)"]
    end
    
    subgraph "Evolution Strategies"
        Reasoning["Reasoning<br/>(multi-hop)"]
        MultiContext["Multi-context<br/>(combine sources)"]
        Concretizing["Concretizing<br/>(add specifics)"]
        Constrained["Constrained<br/>(add constraints)"]
        Comparative["Comparative<br/>(comparisons)"]
        Hypothetical["Hypothetical<br/>(scenarios)"]
        InBreadth["In-Breadth<br/>(broaden scope)"]
    end
    
    subgraph "Output"
        Goldens["List[Golden]<br/>or<br/>List[ConversationalGolden]"]
    end
    
    Docs --> DocChunker
    DocChunker --> ContextGen
    RawContexts --> ContextGen
    ContextGen --> Synthesizer
    Scratch --> Synthesizer
    
    Synthesizer --> GenerateInput
    GenerateInput --> QualifyInput
    QualifyInput --> EvolveInput
    EvolveInput --> GenerateOutput
    
    Reasoning -.-> EvolveInput
    MultiContext -.-> EvolveInput
    Concretizing -.-> EvolveInput
    Constrained -.-> EvolveInput
    Comparative -.-> EvolveInput
    Hypothetical -.-> EvolveInput
    InBreadth -.-> EvolveInput
    
    GenerateOutput --> Goldens
```

**Sources:** [deepeval/synthesizer/synthesizer.py:110-128](), [deepeval/synthesizer/chunking/context_generator.py:111-157]()

### Synthesizer Class

The `Synthesizer` class orchestrates the generation of goldens from various sources. It supports generating goldens from documents, contexts, or scratch. It uses `EvolutionConfig` and `FiltrationConfig` to control the complexity and quality of generated data.

**Sources:** [deepeval/synthesizer/synthesizer.py:110-151](), [deepeval/synthesizer/synthesizer.py:158-165](), [deepeval/synthesizer/synthesizer.py:358-364]()

### Context Generation Pipeline

The `ContextGenerator` class handles document processing and context extraction using a vector storage backend (ChromaDB) to manage chunks.

```mermaid
graph TD
    subgraph "Document Loading"
        LoadDocs["ContextGenerator._load_docs()<br/>_a_load_docs()"]
        DocChunker1["DocumentChunker.load_doc()"]
    end
    
    subgraph "Chunking"
        ChunkDoc["DocumentChunker.chunk_doc()<br/>chunk_size, chunk_overlap"]
        ChromaDB["ChromaDB Collection<br/>(vector storage)"]
    end
    
    subgraph "Context Construction"
        GetRandomChunks["_get_n_random_chunks_per_source_file()"]
        FilterQuality["Filter by quality threshold"]
        FindSimilar["Find similar chunks<br/>(semantic similarity)"]
        BuildContext["Build context<br/>(combine chunks)"]
    end
    
    LoadDocs --> DocChunker1
    DocChunker1 --> ChunkDoc
    ChunkDoc --> ChromaDB
    
    ChromaDB --> GetRandomChunks
    GetRandomChunks --> FilterQuality
    FilterQuality --> FindSimilar
    FindSimilar --> BuildContext
    
    BuildContext --> Contexts["List[List[str]]<br/>(contexts)"]
```

**Sources:** [deepeval/synthesizer/chunking/context_generator.py:161-209](), [deepeval/synthesizer/chunking/doc_chunker.py:73-156]()

### Evolution Strategies

Evolution strategies increase the complexity and diversity of generated inputs. The `evolution_map` and `conversational_evolution_map` control which templates are applied to evolve a simple prompt into a more complex evaluation scenario. For details, see [Synthetic Data Generation](#4.3).

**Sources:** [deepeval/synthesizer/synthesizer.py:68-104]()

---

## Dataset Operations

### Loading Data from Files

`EvaluationDataset` supports loading goldens from CSV and JSON files with extensive field mapping options. For details, see [Dataset Operations and Persistence](#4.4).

**Sources:** [deepeval/dataset/dataset.py:470-716]()

### Cloud Synchronization with Confident AI

Datasets can be synchronized with the Confident AI platform using `push()` and `pull()` methods.

```mermaid
graph LR
    subgraph "Local Dataset"
        LocalDS["EvaluationDataset<br/>goldens<br/>test_cases"]
    end
    
    subgraph "API Layer"
        PushAPI["Api.send_request()<br/>POST /dataset/{alias}"]
        PullAPI["Api.send_request()<br/>GET /dataset/{alias}"]
    end
    
    subgraph "Confident AI Cloud"
        CloudDS["Dataset Storage<br/>(with versioning)"]
        Browser["Web Dashboard<br/>(visualization)"]
    end
    
    LocalDS -->|"push(alias, finalized)"| PushAPI
    PushAPI --> CloudDS
    CloudDS -.->|"open_browser()"| Browser
    
    CloudDS -->|"pull(alias, finalized)"| PullAPI
    PullAPI --> LocalDS
```

**Sources:** [deepeval/dataset/dataset.py:717-851]()

---

## Multimodal and Tool Support

### MLLMImage and Image Registry

DeepEval supports multimodal test cases through the `MLLMImage` class and a global image registry `_MLLM_IMAGE_REGISTRY`. Images are represented in strings using the `[DEEPEVAL:IMAGE:uuid]` placeholder format. For details, see [Multimodal and Tool Support](#4.5).

**Sources:** [deepeval/test_case/llm_test_case.py:35-166]()

### ToolCall and MCP Support

The `ToolCall` class represents function/tool usage. DeepEval also provides explicit support for the Model Context Protocol (MCP) via `MCPToolCall`, `MCPResourceCall`, and `MCPPromptCall` in both single-turn and multi-turn contexts.

**Sources:** [deepeval/test_case/llm_test_case.py:23-29](), [deepeval/test_case/conversational_test_case.py:54-70]()

---

## Data Conversion and Utilities

DeepEval provides utilities to convert between goldens and test cases for both single-turn and conversational data.

- `convert_goldens_to_test_cases()` [deepeval/dataset/utils.py:40-63]()
- `convert_test_cases_to_goldens()` [deepeval/dataset/utils.py:14-37]()
- `convert_convo_goldens_to_convo_test_cases()` [deepeval/dataset/utils.py:87-108]()
- `convert_convo_test_cases_to_convo_goldens()` [deepeval/dataset/utils.py:66-84]()

**Sources:** [deepeval/dataset/utils.py:14-108]()

---

# Page: Evaluation Datasets

# Evaluation Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/cli/generate/__init__.py](deepeval/cli/generate/__init__.py)
- [deepeval/cli/generate/command.py](deepeval/cli/generate/command.py)
- [deepeval/cli/generate/utils.py](deepeval/cli/generate/utils.py)
- [deepeval/cli/test/__init__.py](deepeval/cli/test/__init__.py)
- [deepeval/cli/test/command.py](deepeval/cli/test/command.py)
- [deepeval/config/dotenv_handler.py](deepeval/config/dotenv_handler.py)
- [deepeval/config/utils.py](deepeval/config/utils.py)
- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/execute/agentic.py](deepeval/evaluate/execute/agentic.py)
- [deepeval/evaluate/execute/loop.py](deepeval/evaluate/execute/loop.py)
- [deepeval/evaluate/execute/trace_scope.py](deepeval/evaluate/execute/trace_scope.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/metrics/g_eval/__init__.py](deepeval/metrics/g_eval/__init__.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/utils.py](deepeval/utils.py)
- [demo_trace_scope/test_observed_app.py](demo_trace_scope/test_observed_app.py)
- [tests/test_confident/goldens.json](tests/test_confident/goldens.json)
- [tests/test_confident/goldens_multi_turn.json](tests/test_confident/goldens_multi_turn.json)
- [tests/test_confident/test_dataset.py](tests/test_confident/test_dataset.py)
- [tests/test_core/test_cli/test_cli.py](tests/test_core/test_cli/test_cli.py)
- [tests/test_core/test_datasets/convo_goldens.csv](tests/test_core/test_datasets/convo_goldens.csv)
- [tests/test_core/test_datasets/convo_goldens.json](tests/test_core/test_datasets/convo_goldens.json)
- [tests/test_core/test_datasets/goldens.csv](tests/test_core/test_datasets/goldens.csv)
- [tests/test_core/test_datasets/goldens.json](tests/test_core/test_datasets/goldens.json)
- [tests/test_core/test_datasets/test_dataset.py](tests/test_core/test_datasets/test_dataset.py)
- [tests/test_core/test_evaluation/test_trace_scope_assert_test.py](tests/test_core/test_evaluation/test_trace_scope_assert_test.py)

</details>



## Purpose and Scope

This document covers the `EvaluationDataset` class in DeepEval, which serves as a container for evaluation data (goldens) and test cases. An evaluation dataset provides a centralized interface for loading, managing, and evaluating collections of goldens against metrics. This page focuses on the core `EvaluationDataset` class structure, creation patterns, file loading mechanisms, and the critical distinction between single-turn and multi-turn datasets.

For information about the golden data structures themselves (`Golden` and `ConversationalGolden`), see [Golden Records](#4.2). For synthetic dataset generation, see [Synthetic Data Generation](#4.3). For dataset push/pull operations and cloud integration, see [Dataset Operations and Persistence](#4.4).

## Overview

The `EvaluationDataset` class is the primary data structure for organizing evaluation data in DeepEval. It maintains collections of goldens (evaluation baselines) and test cases (runtime evaluation units) while enforcing type safety between single-turn and multi-turn evaluation modes.

**Dataset Structure Diagram**

```mermaid
graph TB
    ED["EvaluationDataset"]
    
    subgraph "Single-Turn Path"
        G1["_goldens: List[Golden]"]
        TC1["_llm_test_cases: List[LLMTestCase]"]
    end
    
    subgraph "Multi-Turn Path"
        G2["_conversational_goldens: List[ConversationalGolden]"]
        TC2["_conversational_test_cases: List[ConversationalTestCase]"]
    end
    
    subgraph "State Management"
        MT["_multi_turn: bool"]
        ALIAS["_alias: Optional[str]"]
        ID["_id: Optional[str]"]
    end
    
    ED --> G1
    ED --> TC1
    ED --> G2
    ED --> TC2
    ED --> MT
    ED --> ALIAS
    ED --> ID
    
    MT -.determines.-> G1
    MT -.determines.-> G2
```

Sources: [deepeval/dataset/dataset.py:68-113]()

## The EvaluationDataset Class

The `EvaluationDataset` class is implemented as a dataclass with private fields and public properties that provide type-safe access to the appropriate golden and test case collections based on the dataset's mode. [deepeval/dataset/dataset.py:68-83]()

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `_multi_turn` | `bool` | Determines whether dataset is single-turn or multi-turn [deepeval/dataset/dataset.py:70-70]() |
| `_alias` | `Optional[str]` | Dataset identifier for cloud operations [deepeval/dataset/dataset.py:71-71]() |
| `_id` | `Optional[str]` | Unique dataset ID assigned by Confident AI [deepeval/dataset/dataset.py:72-72]() |
| `_goldens` | `List[Golden]` | Storage for single-turn goldens [deepeval/dataset/dataset.py:74-74]() |
| `_conversational_goldens` | `List[ConversationalGolden]` | Storage for multi-turn goldens [deepeval/dataset/dataset.py:75-77]() |
| `_llm_test_cases` | `List[LLMTestCase]` | Storage for single-turn test cases [deepeval/dataset/dataset.py:79-79]() |
| `_conversational_test_cases` | `List[ConversationalTestCase]` | Storage for multi-turn test cases [deepeval/dataset/dataset.py:80-82]() |

The class exposes two primary public properties:

- **`goldens`**: Returns `_goldens` or `_conversational_goldens` based on `_multi_turn` flag [deepeval/dataset/dataset.py:116-121]()
- **`test_cases`**: Returns `_llm_test_cases` or `_conversational_test_cases` based on `_multi_turn` flag [deepeval/dataset/dataset.py:153-160]()

Sources: [deepeval/dataset/dataset.py:68-160]()

## Creating Datasets

### Initialization

Datasets can be initialized with a list of goldens, which automatically sets the `_multi_turn` flag. [deepeval/dataset/dataset.py:84-106]()

**Single-Turn Dataset:**
```python
from deepeval.dataset import EvaluationDataset, Golden

dataset = EvaluationDataset(goldens=[
    Golden(input="What is DeepEval?"),
    Golden(input="How do I use metrics?")
])
# dataset._multi_turn is False
```

**Multi-Turn Dataset:**
```python
from deepeval.dataset import EvaluationDataset, ConversationalGolden

dataset = EvaluationDataset(goldens=[
    ConversationalGolden(
        scenario="User asks about refund policy",
        turns=[Turn(role="user", content="Refund?")]
    )
])
# dataset._multi_turn is True
```

The dataset inspects the first golden's type to determine the mode at initialization time. [deepeval/dataset/dataset.py:92-95]()

Sources: [deepeval/dataset/dataset.py:84-106]()

## Loading and Saving Datasets

DeepEval supports multiple mechanisms for loading and persisting evaluation data.

**Dataset I/O Architecture**

```mermaid
graph LR
    subgraph "Data Sources"
        JSON["JSON Files<br/>add_goldens_from_json_file"]
        CSV["CSV Files<br/>add_goldens_from_csv_file"]
        CLOUD["Confident AI<br/>pull method"]
    end
    
    subgraph "EvaluationDataset"
        ED["EvaluationDataset instance"]
        GOLDENS["goldens property"]
    end
    
    subgraph "Persistence"
        SAVE["save_as method"]
        PUSH["push method"]
    end
    
    JSON --> ED
    CSV --> ED
    CLOUD --> ED
    ED --> GOLDENS
    ED --> SAVE
    ED --> PUSH
```

### Loading from Confident AI

The `pull()` method retrieves datasets from the Confident AI platform. [deepeval/dataset/dataset.py:751-840]()

**Parameters:**
- `alias` (str): Dataset identifier on Confident AI
- `finalized` (bool): Whether to pull only finalized datasets (default: `True`)
- `auto_convert_goldens_to_test_cases` (bool): Automatically convert goldens to test cases (default: `False`)

The pull operation makes an HTTP GET request to the `DATASET_ALIAS_ENDPOINT` and receives a `DatasetHttpResponse` containing goldens or conversational goldens. [deepeval/dataset/dataset.py:785-794](), [deepeval/dataset/api.py:45-51]()

### Loading from Files

DeepEval provides methods to load goldens from local files:
- `add_goldens_from_json_file()`: Loads goldens from JSON/JSONL files. [deepeval/dataset/dataset.py:632-713]()
- `add_goldens_from_csv_file()`: Loads goldens from CSV files with configurable column mappings. [deepeval/dataset/dataset.py:468-631]()

For conversational goldens, the method uses `parse_turns()` to deserialize the `turns` field from JSON string or list format into `List[Turn]` objects. [deepeval/dataset/utils.py:154-187]()

### Saving Datasets

The `save_as()` method allows persisting the dataset to local storage in `csv`, `json`, or `jsonl` formats. [deepeval/dataset/dataset.py:302-388]()

```python
dataset.save_as(file_type="json", directory="./data", file_name="my_dataset")
```

When saving to CSV, complex fields like `turns`, `retrieval_context`, and `tools_called` are serialized to JSON strings using `format_turns()` and `json.dumps()`. [deepeval/dataset/utils.py:113-152](), [deepeval/dataset/dataset.py:338-344]()

Sources: [deepeval/dataset/dataset.py:302-840](), [deepeval/dataset/utils.py:113-187]()

## Single-Turn vs Multi-Turn Handling

The `_multi_turn` flag ensures type safety throughout the dataset lifecycle. Once set, it prevents mixing incompatible golden or test case types. [deepeval/dataset/dataset.py:187-238]()

**Single-Turn vs Multi-Turn Type Flow**

```mermaid
graph TD
    INIT["EvaluationDataset initialization"]
    
    CHECK{"First golden<br/>type?"}
    
    SINGLE["Set _multi_turn = False"]
    MULTI["Set _multi_turn = True"]
    
    SINGLE_OPS["Single-Turn Ops<br/>- accepts Golden<br/>- accepts LLMTestCase"]
    
    MULTI_OPS["Multi-Turn Ops<br/>- accepts ConversationalGolden<br/>- accepts ConversationalTestCase"]
    
    ERROR["TypeError raised<br/>Cannot mix types"]
    
    INIT --> CHECK
    CHECK -->|Golden| SINGLE
    CHECK -->|ConversationalGolden| MULTI
    
    SINGLE --> SINGLE_OPS
    MULTI --> MULTI_OPS
    
    SINGLE_OPS -.wrong type.-> ERROR
    MULTI_OPS -.wrong type.-> ERROR
```

### Type Enforcement Rules

The `add_test_case()` method enforces matching test case types: [deepeval/dataset/dataset.py:187-208]()

```python
def add_test_case(self, test_case: Union[LLMTestCase, ConversationalTestCase]):
    if isinstance(test_case, LLMTestCase):
        if self._conversational_goldens or self._conversational_test_cases:
            raise TypeError("You cannot add 'LLMTestCase' to a multi-turn dataset.")
        # ...
    elif isinstance(test_case, ConversationalTestCase):
        if self._goldens or self._llm_test_cases:
            raise TypeError("You cannot add 'ConversationalTestCase' to a single-turn dataset.")
        # ...
```

Sources: [deepeval/dataset/dataset.py:187-238]()

## Multimodal Support

Datasets automatically detect multimodal content (images) within goldens and test cases. [deepeval/dataset/golden.py:46-76](), [deepeval/test_case/conversational_test_case.py:171-190]()

- **`MLLMImage`**: Represents image data via URL or Base64. [deepeval/test_case/llm_test_case.py:35-81]()
- **Placeholder Pattern**: Images are referenced in text fields using the pattern `[DEEPEVAL:IMAGE:id]`. [deepeval/test_case/llm_test_case.py:94-98]()
- **Detection**: The `set_is_multimodal` validator uses regex to scan for image placeholders in `input`, `actual_output`, `scenario`, or `turns`. [deepeval/dataset/golden.py:52-74](), [deepeval/test_case/conversational_test_case.py:177-188]()

Sources: [deepeval/test_case/llm_test_case.py:35-160](), [deepeval/dataset/golden.py:46-165](), [deepeval/test_case/conversational_test_case.py:171-190]()

## Class Relationships

**Code Entity Association Diagram**

```mermaid
classDiagram
    class EvaluationDataset {
        +List[Golden] _goldens
        +List[ConversationalGolden] _conversational_goldens
        +bool _multi_turn
        +add_golden(golden)
        +add_test_case(test_case)
        +pull(alias)
        +push(alias)
        +save_as(file_type)
    }
    class Golden {
        +str input
        +str expected_output
        +List[str] context
        +List[ToolCall] tools_called
    }
    class ConversationalGolden {
        +str scenario
        +List[Turn] turns
    }
    class LLMTestCase {
        +str input
        +str actual_output
        +List[ToolCall] tools_called
    }
    class ConversationalTestCase {
        +List[Turn] turns
        +str scenario
    }
    class Turn {
        +str role
        +str content
        +List[ToolCall] tools_called
    }

    EvaluationDataset *-- Golden
    EvaluationDataset *-- ConversationalGolden
    EvaluationDataset *-- LLMTestCase
    EvaluationDataset *-- ConversationalTestCase
    ConversationalGolden *-- Turn
    ConversationalTestCase *-- Turn
```

Sources: [deepeval/dataset/dataset.py:68-108](), [deepeval/dataset/golden.py:8-132](), [deepeval/test_case/llm_test_case.py:234-260](), [deepeval/test_case/conversational_test_case.py:54-171]()

## Summary

The `EvaluationDataset` class provides a robust framework for managing evaluation data. By enforcing strict separation between single-turn and multi-turn workflows, it ensures that metrics receive the correct data structures. Integration with Confident AI via `pull()` and `push()` methods allows for seamless cloud synchronization and dataset versioning.

Sources: [deepeval/dataset/dataset.py:68-840](), [deepeval/dataset/utils.py:1-235](), [deepeval/dataset/golden.py:1-190]()

---

# Page: Golden Records

# Golden Records

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/contextvars.py](deepeval/contextvars.py)
- [deepeval/dataset/__init__.py](deepeval/dataset/__init__.py)
- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/test_run_tracer.py](deepeval/dataset/test_run_tracer.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/utils.py](deepeval/utils.py)

</details>



## Purpose and Scope

This document describes the `Golden` and `ConversationalGolden` classes [deepeval/dataset/golden.py:9-144](), which represent reference test data containing expected inputs, outputs, and metadata for LLM evaluation. Golden records are the precursors to test cases: at evaluation time, goldens are converted to test cases by adding actual LLM outputs.

A golden record defines **what you expect** to happen, while a test case contains **what actually happened**. Goldens are the primary unit of data in `EvaluationDataset` collections [deepeval/dataset/dataset.py:70-83]().

For information about managing collections of goldens, see [Evaluation Datasets](#4.1). For synthetic generation of goldens, see [Synthetic Data Generation](#4.3). For dataset operations including push/pull to Confident AI, see [Dataset Operations and Persistence](#4.4).

---

## Golden Data Structures

DeepEval provides two golden record types: single-turn goldens (`Golden`) for individual query-response evaluations, and conversational goldens (`ConversationalGolden`) for multi-turn dialogue scenarios. Both inherit from Pydantic's `BaseModel` for validation and serialization.

### Class Hierarchy

Title: Golden Record Class Hierarchy
```mermaid
classDiagram
    class Golden {
        +str input
        +Optional[str] actual_output
        +Optional[str] expected_output
        +Optional[List[str]] context
        +Optional[List[Union[str, RetrievedContextData]]] retrieval_context
        +Optional[Dict] additional_metadata
        +Optional[str] comments
        +Optional[List[ToolCall]] tools_called
        +Optional[List[ToolCall]] expected_tools
        +Optional[str] source_file
        +Optional[str] name
        +Optional[Dict[str, str]] custom_column_key_values
        +bool multimodal
        +Dict[str, MLLMImage] images_mapping
        -Optional[int] _dataset_rank
        -Optional[str] _dataset_alias
        -Optional[str] _dataset_id
    }

    class ConversationalGolden {
        +str scenario
        +Optional[str] expected_outcome
        +Optional[str] user_description
        +Optional[List[str]] context
        +Optional[Dict] additional_metadata
        +Optional[str] comments
        +Optional[str] name
        +Optional[Dict[str, str]] custom_column_key_values
        +Optional[List[Turn]] turns
        +bool multimodal
        +Dict[str, MLLMImage] images_mapping
        -Optional[int] _dataset_rank
        -Optional[str] _dataset_alias
        -Optional[str] _dataset_id
    }

    class BaseModel {
        <<pydantic>>
    }

    BaseModel <|-- Golden
    BaseModel <|-- ConversationalGolden
```
Sources: [deepeval/dataset/golden.py:9-144]()

---

## Golden Class

The `Golden` class represents a single-turn test case with optional expected output and contextual information [deepeval/dataset/golden.py:9-44]().

### Core Fields

| Field | Type | Description | Serialization Alias |
|-------|------|-------------|---------------------|
| `input` | `str` | Required user input or query | - |
| `actual_output` | `Optional[str]` | Actual response from LLM | `actualOutput` |
| `expected_output` | `Optional[str]` | Expected/ideal response | `expectedOutput` |
| `context` | `Optional[List[str]]` | Background information chunks | - |
| `retrieval_context` | `Optional[List[Union[str, RetrievedContextData]]]` | Retrieved context from RAG system | `retrievalContext` |
| `additional_metadata` | `Optional[Dict]` | Custom metadata key-value pairs | `additionalMetadata` |
| `comments` | `Optional[str]` | Human annotations or notes | - |
| `tools_called` | `Optional[List[ToolCall]]` | Actual tools invoked | `toolsCalled` |
| `expected_tools` | `Optional[List[ToolCall]]` | Expected tools to be invoked | `expectedTools` |
| `source_file` | `Optional[str]` | Document source path | `sourceFile` |
| `name` | `Optional[str]` | Human-readable identifier | - |
| `custom_column_key_values` | `Optional[Dict[str, str]]` | Custom column values for platform display | `customColumnKeyValues` |
| `multimodal` | `bool` | Auto-detected flag for multimodal content | - |
| `images_mapping` | `Optional[Dict[str, MLLMImage]]` | Image ID to MLLMImage object mapping | `imagesMapping` |

### Multimodal Detection
The `Golden` class includes a `model_validator` named `set_is_multimodal` [deepeval/dataset/golden.py:46-82]() that automatically scans fields for the `[DEEPEVAL:IMAGE:...]` pattern. It checks `input`, `actual_output`, `retrieval_context`, and `context` to set the `multimodal` boolean flag.

### Private Attributes
Private attributes track dataset membership and are set automatically by `EvaluationDataset`:
- `_dataset_rank`: Position within parent dataset (type: `Optional[int]`) [deepeval/dataset/golden.py:42]()
- `_dataset_alias`: Parent dataset alias (type: `Optional[str]`) [deepeval/dataset/golden.py:43]()
- `_dataset_id`: Parent dataset UUID (type: `Optional[str]`) [deepeval/dataset/golden.py:44]()

Sources: [deepeval/dataset/golden.py:9-82]()

---

## ConversationalGolden Class

The `ConversationalGolden` class represents multi-turn dialogue scenarios with participant roles, conversation goals, and expected outcomes [deepeval/dataset/golden.py:120-144]().

### Core Fields

| Field | Type | Description | Serialization Alias |
|-------|------|-------------|---------------------|
| `scenario` | `str` | Required narrative description of conversational situation | - |
| `expected_outcome` | `Optional[str]` | Expected result or resolution | `expectedOutcome` |
| `user_description` | `Optional[str]` | Description of user persona/intent | `userDescription` |
| `context` | `Optional[List[str]]` | Background information chunks | - |
| `additional_metadata` | `Optional[Dict]` | Custom metadata | `additionalMetadata` |
| `comments` | `Optional[str]` | Human annotations | - |
| `name` | `Optional[str]` | Human-readable identifier | - |
| `custom_column_key_values` | `Optional[Dict[str, str]]` | Custom column values | `customColumnKeyValues` |
| `turns` | `Optional[List[Turn]]` | Sequence of conversational exchanges | - |

The `multimodal` detection logic in `ConversationalGolden` [deepeval/dataset/golden.py:147-186]() extends to scanning the `scenario`, `expected_outcome`, `user_description`, and the content of every `Turn` in the conversation history.

Sources: [deepeval/dataset/golden.py:120-186]()

---

## Relationship with Test Cases

Golden records serve as blueprints for test cases. The key distinction is that goldens define expected data, while test cases include actual outputs from LLM execution.

### Conversion Flow

Title: Golden to Test Case Conversion Logic
```mermaid
graph LR
    subgraph GoldenSpace["Natural Language / Golden Space"]
        G["Golden (deepeval.dataset.golden.Golden)"]
        CG["ConversationalGolden (deepeval.dataset.golden.ConversationalGolden)"]
    end
    
    subgraph TestCaseSpace["Code Entity / Test Case Space"]
        TC["LLMTestCase (deepeval.test_case.llm_test_case.LLMTestCase)"]
        CTC["ConversationalTestCase (deepeval.test_case.conversational_test_case.ConversationalTestCase)"]
    end
    
    subgraph ConversionFunctions["deepeval.dataset.utils"]
        C1["convert_goldens_to_test_cases()"]
        C2["convert_test_cases_to_goldens()"]
        C3["convert_convo_goldens_to_convo_test_cases()"]
        C4["convert_convo_test_cases_to_convo_goldens()"]
    end
    
    G --> C1
    C1 --> TC
    TC --> C2
    C2 --> G
    
    CG --> C3
    C3 --> CTC
    CTC --> C4
    C4 --> CG
```
Sources: [deepeval/dataset/utils.py:14-108]()

### Conversion Implementation

The conversion functions in `deepeval/dataset/utils.py` preserve all fields while adapting to the target structure:

*   **Golden to LLMTestCase** [deepeval/dataset/utils.py:40-63](): Maps `input`, `actual_output`, `expected_output`, `context`, `retrieval_context`, `tools_called`, and `expected_tools`. It also transfers private dataset metadata like `_dataset_alias` and `_dataset_id`.
*   **LLMTestCase to Golden** [deepeval/dataset/utils.py:14-37](): Creates a new `Golden` instance using the parameters from the `LLMTestCase`.
*   **ConversationalGolden to ConversationalTestCase** [deepeval/dataset/utils.py:87-108](): Maps `turns`, `scenario`, `expected_outcome`, `user_description`, and `context`.
*   **ConversationalTestCase to ConversationalGolden** [deepeval/dataset/utils.py:66-84](): Requires a `scenario` to be present in the test case; otherwise, it raises a `ValueError`.

Sources: [deepeval/dataset/utils.py:14-108]()

---

## Storage and Serialization

Golden records support CSV and JSON serialization formats. Field aliases are used to ensure compatibility between Python snake_case and platform camelCase.

### JSON Serialization and API DTOs

Goldens are often wrapped in API Data Transfer Objects (DTOs) for communication with the Confident AI platform.

Title: Golden Record API Data Flow
```mermaid
graph TB
    subgraph "Python Entity Space"
        G_OBJ["Golden (deepeval.dataset.golden.Golden)"]
        CG_OBJ["ConversationalGolden (deepeval.dataset.golden.ConversationalGolden)"]
    end
    
    subgraph "API DTO Space (deepeval.dataset.api)"
        API_DS["APIDataset"]
        API_Q["APIQueueDataset"]
        DS_RESP["DatasetHttpResponse"]
    end
    
    G_OBJ -->|goldens list| API_DS
    CG_OBJ -->|conversational_goldens list| API_DS
    
    API_DS -->|POST /dataset| CONFIDENT_AI["Confident AI Backend"]
    CONFIDENT_AI -->|GET /dataset| DS_RESP
    DS_RESP -->|goldens list| G_OBJ
```
Sources: [deepeval/dataset/api.py:9-51](), [deepeval/dataset/golden.py:9-41]()

**APIDataset Class** [deepeval/dataset/api.py:9-25](): Contains a boolean `finalized` flag and optional lists of `goldens` and `conversational_goldens`.

### File Loading in EvaluationDataset

The `EvaluationDataset` class [deepeval/dataset/dataset.py:70-83]() handles bulk loading of goldens from external files.

*   **CSV Loading**: `add_goldens_from_csv_file` [deepeval/dataset/dataset.py:468-630]() allows mapping CSV columns to Golden fields. For conversational data, it uses `parse_turns` [deepeval/dataset/utils.py:165-199]() to deserialize the conversation history into `Turn` objects.
*   **JSON Loading**: `add_goldens_from_json_file` [deepeval/dataset/dataset.py:632-713]() parses JSON arrays into `Golden` or `ConversationalGolden` objects based on the presence of the `scenario` key.

Sources: [deepeval/dataset/dataset.py:468-713](), [deepeval/dataset/utils.py:165-199]()

---

## Summary Table: Golden vs ConversationalGolden

| Feature | Golden | ConversationalGolden |
| :--- | :--- | :--- |
| **Primary Field** | `input` | `scenario` |
| **Response Field** | `expected_output` | `expected_outcome` |
| **Structure** | Single Turn | List of `Turn` objects [deepeval/test_case/conversational_test_case.py:54-121]() |
| **Context** | `context`, `retrieval_context` | `context` |
| **Tools** | `tools_called`, `expected_tools` | Within individual `Turn` objects |
| **Metadata** | `additional_metadata` | `additional_metadata` |

Sources: [deepeval/dataset/golden.py:9-144](), [deepeval/test_case/conversational_test_case.py:54-171]()

---

# Page: Synthetic Data Generation

# Synthetic Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/integrations/hugging_face/__init__.py](deepeval/integrations/hugging_face/__init__.py)
- [deepeval/integrations/hugging_face/callback.py](deepeval/integrations/hugging_face/callback.py)
- [deepeval/models/answer_relevancy_model.py](deepeval/models/answer_relevancy_model.py)
- [deepeval/models/detoxify_model.py](deepeval/models/detoxify_model.py)
- [deepeval/models/hallucination_model.py](deepeval/models/hallucination_model.py)
- [deepeval/models/summac_model.py](deepeval/models/summac_model.py)
- [deepeval/models/unbias_model.py](deepeval/models/unbias_model.py)
- [deepeval/progress_context.py](deepeval/progress_context.py)
- [deepeval/synthesizer/__init__.py](deepeval/synthesizer/__init__.py)
- [deepeval/synthesizer/base_synthesizer.py](deepeval/synthesizer/base_synthesizer.py)
- [deepeval/synthesizer/chunking/context_generator.py](deepeval/synthesizer/chunking/context_generator.py)
- [deepeval/synthesizer/chunking/doc_chunker.py](deepeval/synthesizer/chunking/doc_chunker.py)
- [deepeval/synthesizer/config.py](deepeval/synthesizer/config.py)
- [deepeval/synthesizer/schema.py](deepeval/synthesizer/schema.py)
- [deepeval/synthesizer/synthesizer.py](deepeval/synthesizer/synthesizer.py)
- [deepeval/synthesizer/templates/__init__.py](deepeval/synthesizer/templates/__init__.py)
- [deepeval/synthesizer/templates/template.py](deepeval/synthesizer/templates/template.py)
- [deepeval/synthesizer/templates/template_extraction.py](deepeval/synthesizer/templates/template_extraction.py)
- [deepeval/synthesizer/templates/template_prompt.py](deepeval/synthesizer/templates/template_prompt.py)
- [deepeval/synthesizer/types.py](deepeval/synthesizer/types.py)
- [deepeval/synthesizer/utils.py](deepeval/synthesizer/utils.py)
- [tests/test_core/test_synthesizer/__init__.py](tests/test_core/test_synthesizer/__init__.py)
- [tests/test_core/test_synthesizer/synthesizer_data/docx_example.docx](tests/test_core/test_synthesizer/synthesizer_data/docx_example.docx)
- [tests/test_core/test_synthesizer/synthesizer_data/pdf_example.pdf](tests/test_core/test_synthesizer/synthesizer_data/pdf_example.pdf)
- [tests/test_core/test_synthesizer/synthesizer_data/txt_example.txt](tests/test_core/test_synthesizer/synthesizer_data/txt_example.txt)
- [tests/test_core/test_synthesizer/test_context_generator.py](tests/test_core/test_synthesizer/test_context_generator.py)
- [tests/test_core/test_synthesizer/test_doc_chunker.py](tests/test_core/test_synthesizer/test_doc_chunker.py)
- [tests/test_core/test_synthesizer/test_generate_from_goldens.py](tests/test_core/test_synthesizer/test_generate_from_goldens.py)
- [tests/test_core/test_synthesizer/test_synthesizer.py](tests/test_core/test_synthesizer/test_synthesizer.py)

</details>



## Purpose and Scope

The Synthetic Data Generation system in DeepEval provides automated creation of evaluation datasets (`Golden` and `ConversationalGolden` objects) for testing LLM applications. This system can generate synthetic test cases from documents, existing contexts, or from scratch using configurable evolution strategies and quality filters. It implements a data evolution method inspired by Evol-Instruct to create complex and realistic testing data. [deepeval/synthesizer/synthesizer.py:110-153](), [deepeval/synthesizer/types.py:1-20]()

For information about using the generated datasets in evaluations, see [Evaluation Datasets](#4.1). For details on the Golden data structure, see [Test Cases and Data Structures](#2.1).

## System Architecture

### High-Level Synthetic Data Generation Flow

```mermaid
graph TB
    subgraph "Input_Sources"
        DocPaths["document_paths<br/>List[str]"]
        ContextsInput["contexts<br/>List[List[str]]"]
        ScratchConfig["StylingConfig<br/>scenario, task, input_format"]
    end
    
    subgraph "Synthesizer_Class"
        GenFromDocs["Synthesizer.generate_goldens_from_docs()<br/>synthesizer.py:158"]
        AGenFromDocs["Synthesizer.a_generate_goldens_from_docs()<br/>synthesizer.py:263"]
        GenFromContexts["Synthesizer.generate_goldens_from_contexts()<br/>synthesizer.py:358"]
        AGenFromContexts["Synthesizer.a_generate_goldens_from_contexts()<br/>synthesizer.py:556"]
        GenFromScratch["Synthesizer.a_generate_goldens_from_scratch()<br/>synthesizer.py:813"]
        EvolveInput["Synthesizer._evolve_input()<br/>synthesizer.py:1036-1106"]
        AEvolveInput["Synthesizer._a_evolve_input()<br/>synthesizer.py:1108-1214"]
        RewriteInputs["Synthesizer._rewrite_inputs()<br/>synthesizer.py:1324-1417"]
        ARewriteInputs["Synthesizer._a_rewrite_inputs()<br/>synthesizer.py:1419-1503"]
    end
    
    subgraph "Context_Pipeline"
        ContextGenerator["ContextGenerator<br/>context_generator.py:110"]
        GenerateContexts["ContextGenerator.generate_contexts()<br/>context_generator.py:160"]
        AGenerateContexts["ContextGenerator.a_generate_contexts()<br/>context_generator.py:296"]
        LoadDocs["ContextGenerator._load_docs()<br/>context_generator.py:852-905"]
        ALoadDocs["ContextGenerator._a_load_docs()<br/>context_generator.py:907-938"]
        DocumentChunker["DocumentChunker<br/>doc_chunker.py:72"]
        ChunkDoc["DocumentChunker.chunk_doc()<br/>doc_chunker.py:158"]
        AChunkDoc["DocumentChunker.a_chunk_doc()<br/>doc_chunker.py:92"]
    end
    
    subgraph "Vector_Storage"
        ChromaClient["chromadb.PersistentClient"]
        Collections["{doc_name}_processed_chunks_<br/>{chunk_size}_{chunk_overlap}"]
        CollectionQuery["collection.query()<br/>context_generator.py:539,643"]
    end
    
    subgraph "Templates_Schema"
        SynthesizerTemplate["SynthesizerTemplate<br/>templates/template.py:4"]
        GenInputs["SynthesizerTemplate.generate_synthetic_inputs()<br/>template.py:109"]
        EvolutionMap["evolution_map<br/>synthesizer.py:68"]
        PromptEvolutionMap["prompt_evolution_map<br/>synthesizer.py:88"]
        SyntheticData["SyntheticData<br/>schema.py:14"]
        Golden["Golden<br/>dataset/golden.py:27"]
    end
    
    DocPaths --> GenFromDocs
    DocPaths --> AGenFromDocs
    ContextsInput --> GenFromContexts
    ContextsInput --> AGenFromContexts
    ScratchConfig --> GenFromScratch
    
    GenFromDocs --> ContextGenerator
    AGenFromDocs --> ContextGenerator
    ContextGenerator --> GenerateContexts
    ContextGenerator --> AGenerateContexts
    GenerateContexts --> LoadDocs
    AGenerateContexts --> ALoadDocs
    LoadDocs --> DocumentChunker
    ALoadDocs --> DocumentChunker
    DocumentChunker --> ChunkDoc
    DocumentChunker --> AChunkDoc
    ChunkDoc --> ChromaClient
    AChunkDoc --> ChromaClient
    ChromaClient --> Collections
    Collections --> CollectionQuery
    CollectionQuery --> GenFromContexts
    CollectionQuery --> AGenFromContexts
    
    GenFromContexts --> SynthesizerTemplate
    AGenFromContexts --> SynthesizerTemplate
    SynthesizerTemplate --> GenInputs
    GenInputs --> RewriteInputs
    GenInputs --> ARewriteInputs
    RewriteInputs --> EvolveInput
    ARewriteInputs --> AEvolveInput
    EvolveInput --> EvolutionMap
    AEvolveInput --> EvolutionMap
    
    GenFromScratch --> PromptEvolutionMap
    PromptEvolutionMap --> AEvolveInput
    
    GenInputs --> SyntheticData
    EvolveInput --> Golden
    AEvolveInput --> Golden
```

Sources: [deepeval/synthesizer/synthesizer.py:110-153](), [deepeval/synthesizer/chunking/context_generator.py:110-122](), [deepeval/synthesizer/chunking/doc_chunker.py:72-87](), [deepeval/synthesizer/templates/template.py:4-170](), [deepeval/synthesizer/schema.py:14-20]()

## Core Components

### Synthesizer Class

The `Synthesizer` class is the main entry point for generating synthetic data. It manages LLM interactions, evolution logic, and cost tracking. [deepeval/synthesizer/synthesizer.py:110-153]()

| Property | Type | Description |
|----------|------|-------------|
| `model` | `DeepEvalBaseLLM` | LLM used for generation (initialized via `initialize_model()`). [deepeval/synthesizer/synthesizer.py:124]() |
| `async_mode` | `bool` | Enables concurrent generation (default: `True`). [deepeval/synthesizer/synthesizer.py:125]() |
| `max_concurrent` | `int` | Maximum parallel generations (default: `100`). [deepeval/synthesizer/synthesizer.py:126]() |
| `filtration_config` | `FiltrationConfig` | Controls input quality thresholds and critic model. [deepeval/synthesizer/synthesizer.py:129-133]() |
| `evolution_config` | `EvolutionConfig` | Configures evolution rounds and strategy weights. [deepeval/synthesizer/synthesizer.py:134-138]() |
| `styling_config` | `StylingConfig` | Defines task, scenario, and output formats. [deepeval/synthesizer/synthesizer.py:139-141]() |
| `synthesis_cost` | `float \| None` | Tracks API costs for native models. [deepeval/synthesizer/synthesizer.py:152]() |

**Core Generation Methods:**

| Method | Line Range | Purpose |
|--------|------------|---------|
| `generate_goldens_from_docs()` | 158-261 | Generates `Golden` objects from local document files. |
| `generate_conversational_goldens_from_docs()` | 924-1034 | Generates multi-turn `ConversationalGolden` objects from documents. |
| `generate_goldens_from_contexts()` | 358-554 | Generates goldens from a provided list of context strings. |
| `a_generate_goldens_from_scratch()` | 812-922 | Generates goldens based only on `StylingConfig` without source documents. |

Sources: [deepeval/synthesizer/synthesizer.py:110-153](), [deepeval/synthesizer/synthesizer.py:158-261](), [deepeval/synthesizer/synthesizer.py:924-1034](), [deepeval/synthesizer/synthesizer.py:812-922]()

### Context Generation Pipeline

The context generation pipeline processes raw documents into structured contexts using vector similarity and quality scoring. [deepeval/synthesizer/chunking/context_generator.py:110-155]()

**Document Processing Flow:**

1. **File Type Detection**: `DocumentChunker` selects appropriate LangChain loaders for `.pdf`, `.txt`, `.docx`, etc. [deepeval/synthesizer/chunking/doc_chunker.py:86-87]()
2. **Chunking**: `DocumentChunker.chunk_doc()` uses `TokenTextSplitter` to divide documents into chunks of `chunk_size` with `chunk_overlap`. [deepeval/synthesizer/chunking/doc_chunker.py:158-197]()
3. **Vector Storage**: Chunks are embedded using a `DeepEvalBaseEmbeddingModel` and stored in a local ChromaDB collection via `PersistentClient`. [deepeval/synthesizer/chunking/doc_chunker.py:92-157](), [deepeval/synthesizer/chunking/context_generator.py:170-177]()
4. **Context Construction**: `ContextGenerator.generate_contexts()` samples seed chunks, evaluates them for quality, and retrieves similar chunks to form a context of `max_context_size`. [deepeval/synthesizer/chunking/context_generator.py:160-294]()

**Quality Scoring**:
The `evaluate_chunk()` function uses the LLM to score a chunk across four dimensions: clarity, depth, structure, and relevance, returning a `ContextScore`. [deepeval/synthesizer/chunking/context_generator.py:752-808](), [deepeval/synthesizer/chunking/context_generator.py:103-108]()

Sources: [deepeval/synthesizer/chunking/context_generator.py:160-294](), [deepeval/synthesizer/chunking/doc_chunker.py:158-197](), [deepeval/synthesizer/chunking/context_generator.py:103-108]()

## Configuration System

### Evolution Configuration

Evolution strategies transform simple inputs into complex, realistic test cases. [deepeval/synthesizer/config.py:21-33]()

| Strategy | Template Mapping | Description |
|----------|------------------|-------------|
| Reasoning | `EvolutionTemplate.reasoning_evolution` | Adds multi-step reasoning requirements. [deepeval/synthesizer/synthesizer.py:69]() |
| Multi-context | `EvolutionTemplate.multi_context_evolution` | Combines information from multiple source chunks. [deepeval/synthesizer/synthesizer.py:70]() |
| Concretizing | `EvolutionTemplate.concretizing_evolution` | Replaces abstract terms with specific details. [deepeval/synthesizer/synthesizer.py:71]() |
| Constrained | `EvolutionTemplate.constrained_evolution` | Adds specific constraints or rules to the input. [deepeval/synthesizer/synthesizer.py:72]() |
| Hypothetical | `EvolutionTemplate.hypothetical_scenario_evolution` | Frames the input within a "what if" scenario. [deepeval/synthesizer/synthesizer.py:74]() |

**Evolution Implementation Flow:**

```mermaid
graph TB
    subgraph "Evolution_Selection"
        Config["EvolutionConfig<br/>num_evolutions: int"]
        Dist["Synthesizer.transform_distribution()<br/>synthesizer.py:1215"]
        Select["random.random() selection<br/>synthesizer.py:1056"]
    end
    
    subgraph "Execution_Logic"
        Evolve["Synthesizer._evolve_input()<br/>synthesizer.py:1036"]
        Map["evolution_map<br/>Lookup strategy"]
        Model["DeepEvalBaseLLM.generate()<br/>Apply evolution prompt"]
    end
    
    subgraph "Template_Registry"
        Reasoning["EvolutionTemplate.reasoning_evolution"]
        Multi["EvolutionTemplate.multi_context_evolution"]
        Constrained["EvolutionTemplate.constrained_evolution"]
    end
    
    Config --> Dist
    Dist --> Select
    Select --> Evolve
    Evolve --> Map
    Map --> Reasoning
    Map --> Multi
    Map --> Constrained
    Reasoning --> Model
    Multi --> Model
    Constrained --> Model
```

Sources: [deepeval/synthesizer/synthesizer.py:68-104](), [deepeval/synthesizer/synthesizer.py:1036-1106](), [deepeval/synthesizer/config.py:21-33]()

### Configuration Classes

| Class | Purpose | Key Parameters |
|-------|---------|----------------|
| `ContextConstructionConfig` | Controls document parsing and context quality. | `chunk_size`, `chunk_overlap`, `max_contexts_per_document`, `context_quality_threshold`. [deepeval/synthesizer/config.py:54-67]() |
| `FiltrationConfig` | Controls input quality filtering. | `synthetic_input_quality_threshold`, `max_quality_retries`. [deepeval/synthesizer/config.py:11-18]() |
| `StylingConfig` | Defines style for single-turn goldens. | `scenario`, `task`, `input_format`, `expected_output_format`. [deepeval/synthesizer/config.py:37-42]() |
| `ConversationalStylingConfig` | Defines style for multi-turn goldens. | `scenario_context`, `participant_roles`, `expected_outcome_format`. [deepeval/synthesizer/config.py:45-51]() |

Sources: [deepeval/synthesizer/config.py:11-67]()

## Progress Tracking and Cost Management

### Progress Context Management

DeepEval uses the `rich` library to provide real-time feedback during the synthesis process. [deepeval/progress_context.py:39-78]()

- **`synthesizer_progress_context`**: Orchestrates multiple progress bars for document loading, chunking, context construction, and golden generation using `rich.progress.Progress`. [deepeval/progress_context.py:39-78](), [deepeval/progress_context.py:1-8]()
- **Status Updates**: The `print_synthesizer_status` utility provides colored console output for different stages of the pipeline via `SynthesizerStatus`. [deepeval/synthesizer/utils.py:61-63](), [deepeval/synthesizer/chunking/context_generator.py:16-19]()

### Cost Tracking

If `cost_tracking` is enabled, the `Synthesizer` accumulates the API costs incurred during context construction and LLM generation calls. [deepeval/synthesizer/synthesizer.py:151-152]()

- **Accumulation**: Costs are tracked in `self.synthesis_cost`. [deepeval/synthesizer/synthesizer.py:152]()
- **Display**: The final cost is printed to the console upon completion of generation methods using `rich.print`. [deepeval/synthesizer/synthesizer.py:248](), [deepeval/synthesizer/synthesizer.py:552](), [deepeval/synthesizer/synthesizer.py:12]()

Sources: [deepeval/progress_context.py:39-78](), [deepeval/synthesizer/synthesizer.py:151-152](), [deepeval/synthesizer/utils.py:61-63]()

---

# Page: Dataset Operations and Persistence

# Dataset Operations and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/confident/api.py](deepeval/confident/api.py)
- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/prompt/__init__.py](deepeval/prompt/__init__.py)
- [deepeval/prompt/api.py](deepeval/prompt/api.py)
- [deepeval/prompt/prompt.py](deepeval/prompt/prompt.py)
- [deepeval/prompt/utils.py](deepeval/prompt/utils.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/utils.py](deepeval/utils.py)
- [tests/test_confident/test_prompt.py](tests/test_confident/test_prompt.py)
- [tests/test_core/test_prompts/test_interpolation.py](tests/test_core/test_prompts/test_interpolation.py)

</details>



## Purpose and Scope

This document explains the technical implementation of operations for manipulating and persisting `EvaluationDataset` objects. It covers the data flow for cloud synchronization with Confident AI, file system persistence (CSV/JSON/JSONL), and the internal logic for converting between high-level test entities and persistent storage formats.

---

## Cloud Operations and Persistence

DeepEval integrates with the Confident AI platform to provide centralized dataset management, versioning, and team collaboration. These operations are handled primarily through the `Api` class [deepeval/confident/api.py:168-185]() and specific dataset API models [deepeval/dataset/api.py:7-50]().

### Push Operation (Upload)

The `push()` method serializes the local `EvaluationDataset` into an `APIDataset` or `APIQueueDataset` and transmits it to the platform.

Title: Dataset Push Data Flow
```mermaid
graph TB
    subgraph "Client Workspace"
        ED["EvaluationDataset Instance"]
        Goldens["List[Golden] / List[ConversationalGolden]"]
    end
    
    subgraph "Serialization Logic"
        CheckMT{"is _multi_turn?"}
        Payload["APIDataset / APIQueueDataset"]
    end
    
    subgraph "deepeval.confident.api.Api"
        Request["_http_request('POST')"]
        Endpoint["Endpoints.DATASET_ALIAS_ENDPOINT"]
    end
    
    subgraph "Confident AI Cloud"
        DB["Cloud Persistence"]
        Response["DatasetHttpResponse"]
    end
    
    ED -->|push| Goldens
    Goldens --> CheckMT
    CheckMT -->|Yes| Payload
    CheckMT -->|No| Payload
    Payload --> Request
    Request -->|"/v1/datasets/:alias"| Endpoint
    Endpoint --> DB
    DB --> Response
    Response -->|Update _id / _alias| ED
```

**Key Implementation Details**

| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **Endpoint** | `/v1/datasets/:alias` | [deepeval/confident/api.py:126-126]() |
| **Payload Model** | `APIDataset` | [deepeval/dataset/api.py:7-25]() |
| **Multi-turn Support** | Uses `conversational_goldens` field in `APIDataset` | [deepeval/dataset/api.py:10-12]() |
| **State Update** | Updates `_id` and `_alias` on all local goldens upon success | [deepeval/dataset/dataset.py:748-760]() |

Sources: [deepeval/dataset/dataset.py:715-760](), [deepeval/confident/api.py:118-151](), [deepeval/dataset/api.py:7-25]()

### Pull Operation (Download)

The `pull()` operation retrieves a dataset by its alias. It includes an automatic conversion layer that can transform retrieved goldens into executable test cases.

**Method Signature:**
`@classmethod pull(cls, alias: str, auto_convert_test_cases_to_goldens: bool = True) -> "EvaluationDataset"` [deepeval/dataset/dataset.py:761-766]()

**Data Restoration Flow:**
1. **Fetch**: Calls `GET /v1/datasets/:alias` via `Api.get_request()` [deepeval/dataset/dataset.py:785-785]().
2. **Instantiate**: Parses the `DatasetHttpResponse` into `Golden` or `ConversationalGolden` objects [deepeval/dataset/dataset.py:794-814]().
3. **Convert**: If `auto_convert_test_cases_to_goldens` is enabled, it invokes `convert_goldens_to_test_cases` to populate the `test_cases` property [deepeval/dataset/dataset.py:821-823]().

Sources: [deepeval/dataset/dataset.py:761-900](), [deepeval/dataset/api.py:45-50](), [deepeval/dataset/utils.py:33-56]()

---

## File System Persistence

DeepEval supports flat-file persistence for offline workflows. The implementation manages complex nested structures (like `ToolCall` or `Turn`) during serialization to CSV and JSON.

### CSV Persistence Architecture

CSV storage requires flattening nested Python objects into string representations.

Title: CSV Serialization Logic
```mermaid
graph LR
    subgraph "Code Entity Space"
        TC["LLMTestCase / Golden"]
        Tools["List[ToolCall]"]
        Context["List[str]"]
    end
    
    subgraph "Serialization [dataset.py]"
        Join["'|'.join(context)"]
        JsonStr["json.dumps(tools)"]
    end
    
    subgraph "File System"
        CSV["Dataset.csv"]
    end
    
    TC --> Tools
    TC --> Context
    Tools --> JsonStr
    Context --> Join
    JsonStr --> CSV
    Join --> CSV
```

**Field-Specific Serialization Logic:**
- **Lists (Context/Retrieval Context)**: Joined using a configurable delimiter (default `|`) [deepeval/dataset/dataset.py:923-925]().
- **Complex Objects (Tools/Turns)**: Serialized to JSON strings within the CSV cell [deepeval/dataset/dataset.py:930-940]().
- **Metadata**: Serialized using `json.dumps()` to preserve dictionary structure [deepeval/dataset/dataset.py:941-945]().

Sources: [deepeval/dataset/dataset.py:901-980](), [deepeval/dataset/utils.py:113-151]()

### JSON and JSONL Persistence

JSON persistence uses `model_dump()` with `serialization_alias` to ensure compatibility with the Confident AI schema (e.g., converting `actual_output` to `actualOutput`).

- **JSON**: Saves the entire list of goldens as a single array [deepeval/dataset/dataset.py:985-992]().
- **JSONL**: Iterates through goldens, writing one JSON object per line to minimize memory footprint for large datasets [deepeval/dataset/dataset.py:994-1002]().

Sources: [deepeval/dataset/dataset.py:981-1005](), [deepeval/dataset/golden.py:8-40]()

---

## Format Conversions and Data Flow

Internal utilities in `deepeval.dataset.utils` manage the transformation between "Golden" records (ground truth) and "Test Cases" (execution instances).

### Conversion Logic Table

| Source Type | Target Type | Key Function | Logic Detail |
| :--- | :--- | :--- | :--- |
| `LLMTestCase` | `Golden` | `convert_test_cases_to_goldens` | Maps `input`, `actual_output`, `expected_output`, etc. [deepeval/dataset/utils.py:14-30]() |
| `Golden` | `LLMTestCase` | `convert_goldens_to_test_cases` | Reconstructs `LLMTestCase` while preserving dataset metadata [deepeval/dataset/utils.py:33-56]() |
| `ConversationalTestCase` | `ConversationalGolden` | `convert_convo_test_cases_to_convo_goldens` | Requires `scenario` presence; maps `turns` [deepeval/dataset/utils.py:59-77]() |
| `ConversationalGolden` | `ConversationalTestCase` | `convert_convo_goldens_to_convo_test_cases` | Reconstructs multi-turn test cases [deepeval/dataset/utils.py:80-100]() |

### Multi-turn Turn Parsing

The `parse_turns` and `format_turns` functions handle the recursive serialization of conversational history, including `ToolCall`, `MCPToolCall`, `MCPResourceCall`, and `MCPPromptCall`.

- **`format_turns`**: Uses `model_dump(by_alias=True)` on nested Pydantic models to prepare them for storage [deepeval/dataset/utils.py:113-151]().
- **`parse_turns`**: Uses `Turn.model_validate(turn)` to hydrate raw dictionaries back into validated Pydantic objects [deepeval/dataset/utils.py:154-187]().

Sources: [deepeval/dataset/utils.py:113-187](), [deepeval/test_case/conversational_test_case.py:54-121]()

---

## Dataset Versioning and Queuing

DeepEval manages dataset versions through hashes and aliases. When pushing a dataset, the platform generates a unique `id` and `hash`.

- **Dataset ID**: A unique UUID assigned by the platform [deepeval/dataset/api.py:46-46]().
- **Queuing**: The `APIQueueDataset` model allows pushing "unfinalized" datasets to a queue for later processing or human annotation [deepeval/dataset/api.py:26-42]().
- **Version Tracking**: Private attributes `_dataset_rank`, `_dataset_alias`, and `_dataset_id` are maintained on individual `Golden` and `LLMTestCase` objects to track their origin within a larger dataset [deepeval/dataset/golden.py:41-43](), [deepeval/test_case/llm_test_case.py:284-286]().

Sources: [deepeval/dataset/api.py:26-50](), [deepeval/dataset/dataset.py:715-760]()

---

# Page: Multimodal and Tool Support

# Multimodal and Tool Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/multimodal_metrics/image_coherence/image_coherence.py](deepeval/metrics/multimodal_metrics/image_coherence/image_coherence.py)
- [deepeval/metrics/multimodal_metrics/image_editing/image_editing.py](deepeval/metrics/multimodal_metrics/image_editing/image_editing.py)
- [deepeval/metrics/multimodal_metrics/image_helpfulness/image_helpfulness.py](deepeval/metrics/multimodal_metrics/image_helpfulness/image_helpfulness.py)
- [deepeval/metrics/multimodal_metrics/image_reference/image_reference.py](deepeval/metrics/multimodal_metrics/image_reference/image_reference.py)
- [deepeval/metrics/multimodal_metrics/text_to_image/text_to_image.py](deepeval/metrics/multimodal_metrics/text_to_image/text_to_image.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/utils.py](deepeval/utils.py)

</details>



This document describes DeepEval's support for **multimodal inputs** (text + images) and **tool/function calling** in LLM evaluation. These features enable evaluating advanced LLM applications that process images or interact with external tools.

**Scope:**
- `MLLMImage` class for representing images in test cases
- `ToolCall` class for representing function/tool invocations
- Integration with test cases (`LLMTestCase`, `ConversationalTestCase`)
- Model provider multimodal processing
- Tool correctness metrics

For tracing tool usage during execution, see [Tracing and Observability](). For conversational evaluation, see [Test Cases and Data Structures]().

---

## Multimodal Image System

DeepEval represents images using a **placeholder-based registry pattern** where `MLLMImage` objects are stored globally and referenced via unique string placeholders in test case fields.

### Image Placeholder Mechanism

```mermaid
graph LR
    subgraph "Image Creation"
        URL["Image URL or Base64"]
        MLLMImage["MLLMImage(url='...')"]
        UUID["Generate UUID"]
    end
    
    subgraph "Global Registry"
        Registry["_MLLM_IMAGE_REGISTRY<br/>Dict[str, MLLMImage]"]
    end
    
    subgraph "String Representation"
        Placeholder["[DEEPEVAL:IMAGE:uuid]"]
    end
    
    subgraph "Test Case Fields"
        Input["test_case.input"]
        Output["test_case.actual_output"]
        Context["test_case.retrieval_context"]
    end
    
    URL --> MLLMImage
    MLLMImage --> UUID
    UUID --> Registry
    MLLMImage --> Placeholder
    Placeholder --> Input
    Placeholder --> Output
    Placeholder --> Context
    Registry -.lookup.-> MLLMImage
```

**Sources:** [deepeval/test_case/llm_test_case.py:31-108]()

The `MLLMImage` class supports initialization from URLs or Base64 data [deepeval/test_case/llm_test_case.py:35-41](). When created, each `MLLMImage`:
1. Generates a unique ID via `uuid.uuid4().hex` [deepeval/test_case/llm_test_case.py:41]().
2. Registers itself in the global `_MLLM_IMAGE_REGISTRY` [deepeval/test_case/llm_test_case.py:83]().
3. Returns a placeholder string `[DEEPEVAL:IMAGE:{id}]` (or `[DEEPEVAL:PDF:{id}]` for PDFs) when converted to string or formatted [deepeval/test_case/llm_test_case.py:96-108]().

### Image Loading and Processing

```mermaid
graph TB
    subgraph "Image Source"
        LocalFile["Local File Path"]
        RemoteURL["Remote HTTP URL"]
        Base64["Base64 + MIME Type"]
    end
    
    subgraph "MLLMImage Processing"
        Validate["Validate Source"]
        CheckLocal["is_local_path()"]
        LoadFile["_load_base64()"]
        StoreB64["Store dataBase64"]
    end
    
    subgraph "Provider Conversion"
        EnsureLoaded["ensure_images_loaded()"]
        DataURI["as_data_uri()"]
        ProviderFormat["Provider-specific format"]
    end
    
    LocalFile --> Validate
    RemoteURL --> Validate
    Base64 --> Validate
    
    Validate --> CheckLocal
    CheckLocal -->|Local| LoadFile
    CheckLocal -->|Remote| StoreB64
    CheckLocal -->|Base64| StoreB64
    
    LoadFile --> EnsureLoaded
    StoreB64 --> EnsureLoaded
    
    EnsureLoaded --> DataURI
    DataURI --> ProviderFormat
```

**Sources:** [deepeval/test_case/llm_test_case.py:43-94](), [deepeval/test_case/llm_test_case.py:110-138](), [deepeval/test_case/llm_test_case.py:167-171]()

Key methods:
- `is_local_path(url)` [deepeval/test_case/llm_test_case.py:126-138]() - Detects local vs remote URLs using `urlparse` and `os.path.exists`.
- `_load_base64(path)` [deepeval/test_case/llm_test_case.py:85-88]() - Reads local file bytes and encodes to Base64.
- `ensure_images_loaded()` [deepeval/test_case/llm_test_case.py:90-94]() - Lazy-loads base64 data for local files if not already present.
- `as_data_uri()` [deepeval/test_case/llm_test_case.py:167-171]() - Returns a data URI string if Base64 and MIME type are available.

### Automatic Multimodal Detection

Test cases and goldens automatically detect multimodal content by scanning for image placeholders in their fields:

```mermaid
graph LR
    subgraph "Entity Space"
        TC["LLMTestCase / Golden /<br/>ConversationalTestCase"]
        Fields["input, actual_output, scenario, turns, etc."]
    end
    
    subgraph "Regex Space"
        Regex["Pattern: \\[DEEPEVAL:(IMAGE|PDF):(.*?)\\]"]
    end
    
    subgraph "Validation Logic"
        SetFlag["set_is_multimodal()"]
        UpdateFlag["multimodal = True"]
    end
    
    TC --> Fields
    Fields --> SetFlag
    SetFlag --> Regex
    Regex --> UpdateFlag
    UpdateFlag --> TC
```

**Sources:** [deepeval/dataset/golden.py:46-82](), [deepeval/dataset/golden.py:146-186](), [deepeval/test_case/llm_test_case.py:140-165]()

The `set_is_multimodal` validator searches string fields for the pattern `\[DEEPEVAL:(?:IMAGE|PDF):(.*?)\]`. In `Golden`, it checks `input`, `actual_output`, `context`, and `retrieval_context` [deepeval/dataset/golden.py:53-79](). In `ConversationalGolden`, this check extends to the `scenario`, `expected_outcome`, `user_description`, and turn content/retrieval contexts [deepeval/dataset/golden.py:153-184]().

---

## ToolCall Data Structure

The `ToolCall` class represents a function or tool invocation, including its metadata, input parameters, and output.

```mermaid
classDiagram
    class ToolCall {
        +str name
        +Optional~str~ description
        +Optional~str~ reasoning
        +Optional~Any~ output
        +Optional~Dict[str, Any]~ input_parameters
        +__eq__(other)
        +__hash__()
    }
    
    class LLMTestCase {
        +List~ToolCall~ tools_called
        +List~ToolCall~ expected_tools
    }
    
    class Turn {
        +List~ToolCall~ tools_called
    }
    
    LLMTestCase "1" *-- "many" ToolCall
    Turn "1" *-- "many" ToolCall
```

**Sources:** [deepeval/test_case/llm_test_case.py:228-264](), [deepeval/test_case/conversational_test_case.py:64-67]()

### ToolCall Implementation Details

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `str` | Name of the tool called. |
| `input_parameters` | `Dict[str, Any]` | Arguments passed to the tool. Aliased as `inputParameters` [deepeval/test_case/llm_test_case.py:233-237](). |
| `output` | `Any` | Result returned by the tool. |

**Comparison and Hashing:**
`ToolCall` implements custom `__eq__` and `__hash__` methods to facilitate metric calculations. It uses a recursive `_make_hashable` helper [deepeval/test_case/llm_test_case.py:207-225]() to convert mutable dictionaries and lists into hashable representations [deepeval/test_case/llm_test_case.py:239-264]().

---

## Multimodal and Tool Test Cases

### LLMTestCase
The standard single-turn test case supports tool evaluation through `tools_called` and `expected_tools` [deepeval/test_case/llm_test_case.py:175-183](). It also includes parameters for MCP (Model Context Protocol) interactions, such as `mcp_servers`, `mcp_tools_called`, `mcp_resources_called`, and `mcp_prompts_called` [deepeval/test_case/llm_test_case.py:184-187]().

### ConversationalTestCase
Conversational test cases track tools at the `Turn` level [deepeval/test_case/conversational_test_case.py:64-67](). It also supports MCP interactions per turn [deepeval/test_case/conversational_test_case.py:68-70]().

**Sources:** [deepeval/test_case/llm_test_case.py:175-187](), [deepeval/test_case/conversational_test_case.py:54-76]()

---

## Tool Evaluation Metrics

### ToolCorrectnessMetric
This metric assesses an agent's tool-calling accuracy by comparing `tools_called` against `expected_tools` [deepeval/metrics/tool_correctness/tool_correctness.py:27-31]().

**Evaluation Flow:**
1. **Deterministic Scoring:** Calculates a score based on tool matches. The metric can be configured to match on `input_parameters` or `output` via `evaluation_params` [deepeval/metrics/tool_correctness/tool_correctness.py:53]().
2. **Tool Selection Scoring:** If `available_tools` are provided, it evaluates if the agent selected the most optimal tools for the input [deepeval/metrics/tool_correctness/tool_correctness.py:94-104]().
3. **Strict Mode:** If enabled, any score below the threshold results in a final score of 0 [deepeval/metrics/tool_correctness/tool_correctness.py:106-108]().

**Sources:** [deepeval/metrics/tool_correctness/tool_correctness.py:57-161](), [deepeval/metrics/tool_correctness/tool_correctness.py:25-55]()

---

## Dataset Integration

The `EvaluationDataset` class manages the lifecycle of multimodal and tool-enabled test cases.

```mermaid
graph TD
    subgraph "Data Sources"
        CSV["CSV File"]
        JSON["JSON File"]
        Confident["Confident AI Cloud"]
    end
    
    subgraph "Internal Processing"
        Load["Dataset.add_test_case()"]
        Parse["parse_turns() / trimAndLoadJson()"]
        MapImages["_get_images_mapping()"]
    end
    
    subgraph "Code Entities"
        Golden["Golden Record"]
        TC["LLMTestCase"]
    end
    
    CSV --> Load
    JSON --> Load
    Confident --> Load
    Load --> Parse
    Parse --> Golden
    Golden --> MapImages
    Golden --> TC
```

**Sources:** [deepeval/dataset/dataset.py:188-210](), [deepeval/dataset/utils.py:165-198](), [deepeval/dataset/api.py:14-23]()

**Key Operations:**
- **Serialization:** `format_turns` converts `Turn` objects (including tool calls and MCP calls) into JSON strings for storage, safely handling nested Pydantic models using `_dump_list` [deepeval/dataset/utils.py:121-163]().
- **Cloud Sync:** When processing datasets from Confident AI, the `APIDataset` and `APIQueueDataset` models ensure image mappings are reconstructed [deepeval/dataset/api.py:14-23](), [deepeval/dataset/api.py:33-42]().
- **Conversion:** `convert_goldens_to_test_cases` maps `Golden` tool fields to `LLMTestCase` tool fields [deepeval/dataset/utils.py:40-63]().

**Sources:** [deepeval/dataset/utils.py:121-163](), [deepeval/dataset/api.py:14-42](), [deepeval/dataset/golden.py:84-117]()

---

# Page: Conversation Simulator

# Conversation Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/simulator/__init__.py](deepeval/simulator/__init__.py)
- [deepeval/simulator/controller/controller.py](deepeval/simulator/controller/controller.py)
- [deepeval/simulator/conversation_simulator.py](deepeval/simulator/conversation_simulator.py)
- [deepeval/simulator/schema.py](deepeval/simulator/schema.py)
- [deepeval/simulator/simulation_graph/__init__.py](deepeval/simulator/simulation_graph/__init__.py)
- [deepeval/simulator/simulation_graph/default.py](deepeval/simulator/simulation_graph/default.py)
- [deepeval/simulator/simulation_graph/node.py](deepeval/simulator/simulation_graph/node.py)
- [deepeval/simulator/simulation_graph/runner.py](deepeval/simulator/simulation_graph/runner.py)
- [deepeval/simulator/simulation_graph/template.py](deepeval/simulator/simulation_graph/template.py)
- [deepeval/simulator/template.py](deepeval/simulator/template.py)
- [deepeval/simulator/utils.py](deepeval/simulator/utils.py)
- [docs/content/changelog/changelog-2026.mdx](docs/content/changelog/changelog-2026.mdx)
- [tests/test_core/test_simulator/helpers.py](tests/test_core/test_simulator/helpers.py)
- [tests/test_core/test_simulator/test_conversation_simulator.py](tests/test_core/test_simulator/test_conversation_simulator.py)
- [tests/test_core/test_simulator/test_conversation_simulator_controller.py](tests/test_core/test_simulator/test_conversation_simulator_controller.py)
- [tests/test_core/test_simulator/test_conversation_simulator_decision_graph.py](tests/test_core/test_simulator/test_conversation_simulator_decision_graph.py)

</details>



The `ConversationSimulator` is a specialized tool in `deepeval` designed to generate multi-turn `ConversationalTestCase` objects by simulating back-and-forth interactions between a synthetic user and an LLM-based chatbot. Unlike the standard `Synthesizer`, which generates atomic (single-turn) goldens, the simulator models the evolution of a dialogue based on specific scenarios and personas [deepeval/simulator/conversation_simulator.py:45-46]().

### Core Architecture and Data Flow

The simulation process revolves around the `ConversationSimulator` class, which orchestrates the interaction between a "simulator model" (acting as the synthetic user) and a "model callback" (representing the system under test) [deepeval/simulator/conversation_simulator.py:46-56]().

#### Simulation Components
- **`ConversationalGolden`**: Defines the initial state, including `scenario`, `user_description`, and `expected_outcome`. It can also contain a list of initial `turns` [deepeval/simulator/conversation_simulator.py:40-40](), [deepeval/test_case/conversational_test_case.py:10-14]().
- **`ConversationSimulator`**: The engine that manages state, concurrency, and turn-taking [deepeval/simulator/conversation_simulator.py:45-45]().
- **`model_callback`**: A user-provided function (sync or async) that wraps the chatbot's logic, receiving the current input and conversation history [deepeval/simulator/conversation_simulator.py:48-48]().
- **`SimulationNode`**: Represents a state in a simulation graph, allowing for branching logic and specific user behaviors [deepeval/simulator/simulation_graph/node.py:7-7]().

#### Data Flow Diagram: Simulation Loop
The following diagram illustrates how the simulator transitions between the synthetic user and the system under test, bridging the conceptual scenario to the code execution.

**Conversation Simulation Cycle**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Scenario & User Profile"] --> B["Synthetic User Prompt"]
        E["Assistant Response"] --> F["Next User Turn Prompt"]
    end

    subgraph "Code Entity Space"
        B --> C["_SimulationGraphRunner.run()"]
        C --> D["model_callback(input, turns, thread_id)"]
        D --> E
        F --> C
        G["ConversationalGolden.expected_outcome"] --> H["SimulationController.run()"]
    end

    H -- "Complete (Outcome Met)" --> I["ConversationalTestCase"]
    H -- "Incomplete (Max Turns Not Reached)" --> F
```
Sources: [deepeval/simulator/conversation_simulator.py:91-96](), [deepeval/simulator/simulation_graph/runner.py:35-38](), [deepeval/simulator/controller/controller.py:37-47]()

### Key Functions and Implementation

#### 1. Initialization and Configuration
The `ConversationSimulator` supports both synchronous and asynchronous execution modes. By default, it uses `async_mode=True` to simulate multiple conversations in parallel using a semaphore to control concurrency [deepeval/simulator/conversation_simulator.py:53-75]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `model_callback` | `Callable` | Function that takes `input`, `turns`, and `thread_id` and returns a `Turn` [deepeval/simulator/conversation_simulator.py:48-48](). |
| `simulator_model` | `Union[str, DeepEvalBaseLLM]` | The LLM used to play the role of the user. [deepeval/simulator/conversation_simulator.py:51-51](). |
| `simulation_graph` | `Optional[SimulationNode]` | A graph of nodes defining user behavior. Defaults to a single-node linear flow [deepeval/simulator/conversation_simulator.py:49-49](). |
| `stopping_controller`| `Callable` | Logic to determine when the conversation should end. Defaults to checking `expected_outcome` [deepeval/simulator/conversation_simulator.py:50-50](). |
| `max_concurrent` | `int` | Maximum parallel simulations. Default is 5 [deepeval/simulator/conversation_simulator.py:52-52](). |

Sources: [deepeval/simulator/conversation_simulator.py:45-96]()

#### 2. The Simulation Loop (`simulate`)
The `simulate` method is the primary entry point. It accepts a list of `ConversationalGolden` objects and iterates through turns until a stopping criterion is met [deepeval/simulator/conversation_simulator.py:98-105]().

**Execution Logic:**
1. **Initial Turn**: If the `ConversationalGolden` has no existing `turns`, the simulator generates the first user message via the `_SimulationGraphRunner` [deepeval/simulator/conversation_simulator.py:86-91]().
2. **Turn Alternation**: The simulator calls the `model_callback` with the current user input. The resulting assistant `Turn` is appended to the history [deepeval/simulator/conversation_simulator.py:48-48]().
3. **Completion Check**: After each assistant response, the `SimulationController` evaluates if the conversation should end based on the `stopping_controller` or the `expected_outcome` [deepeval/simulator/controller/controller.py:37-47]().
4. **Stopping Criteria**: Simulation stops if the outcome is achieved, or if `max_user_simulations` is reached [deepeval/simulator/conversation_simulator.py:101-101]().

Sources: [deepeval/simulator/conversation_simulator.py:98-164](), [deepeval/simulator/controller/controller.py:37-65]()

### Simulation Graph and Nodes

Advanced simulations can use a `SimulationNode` graph to model complex user behaviors, such as branching based on the assistant's response.

**Class Relationship: Simulation Graph**
```mermaid
classDiagram
    class SimulationNode {
        +action: Callable
        +terminal: bool
        +max_visits: int
        +edges: List
        +add_node(child, when)
    }
    class _SimulationGraphRunner {
        +root: SimulationNode
        +run()
    }
    class EdgeChoice {
        +index: int
        +reason: str
    }
    _SimulationGraphRunner --> SimulationNode : "traverses"
    SimulationNode --> EdgeChoice : "LLM classifies next node"
```
Sources: [deepeval/simulator/simulation_graph/node.py:7-50](), [deepeval/simulator/schema.py:15-26]()

- **`SimulationNode`**: Each node represents a user state. The `action` callable generates the user's message [deepeval/simulator/simulation_graph/node.py:7-28]().
- **Edges**: Nodes are connected via `add_node(child, when="...")`. The `when` string is a natural language description used by the simulator model to route the conversation [deepeval/simulator/simulation_graph/node.py:52-64]().
- **Classification**: After an assistant turn, the `SimulationGraphTemplate` prompts the LLM to pick the index of the outgoing edge that best describes the reply [deepeval/simulator/simulation_graph/template.py:5-47]().

### Simulation Templates and Schemas

The simulator uses structured prompting and Pydantic schemas to ensure the synthetic user remains in character and provides machine-readable output.

#### Prompting and Constraints
The `SimulationTemplate` enforces rules via system prompts:
- **Multimodal Support**: If images are present, the simulator treats them as factual evidence and avoids guessing details [deepeval/simulator/template.py:10-16]().
- **Conciseness**: Synthetic user inputs are encouraged to be 1-3 sentences to maintain natural flow [deepeval/simulator/template.py:31-31]().
- **JSON Parsing**: Outputs from the `simulator_model` are processed via `trimAndLoadJson` to populate the `SimulatedInput` schema [deepeval/simulator/conversation_simulator.py:16-17](), [deepeval/simulator/schema.py:11-13]().

### Advanced Configuration

#### Stopping Controllers
The `SimulationController` allows for custom logic to end a simulation. Users can provide a `stopping_controller` function that receives the current `Context` (turns, golden, metadata) and returns a `Decision` via `proceed()` or `end()` [deepeval/simulator/controller/controller.py:17-25](), [deepeval/simulator/controller/controller.py:155-181]().

#### Custom Templates
Users can override the default prompts by providing a custom class that inherits from `SimulationTemplate`. This class must implement `simulate_first_user_turn` and `simulate_user_turn` with specific signatures [deepeval/simulator/utils.py:7-33]().

Sources: [deepeval/simulator/conversation_simulator.py:45-96](), [deepeval/simulator/template.py:9-103](), [deepeval/simulator/controller/controller.py:25-65]()

---

# Page: Tracing and Observability

# Tracing and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/integrations/pydantic_ai/__init__.py](deepeval/integrations/pydantic_ai/__init__.py)
- [deepeval/integrations/pydantic_ai/instrumentator.py](deepeval/integrations/pydantic_ai/instrumentator.py)
- [deepeval/integrations/pydantic_ai/otel.py](deepeval/integrations/pydantic_ai/otel.py)
- [deepeval/model_integrations/utils.py](deepeval/model_integrations/utils.py)
- [deepeval/openai/extractors.py](deepeval/openai/extractors.py)
- [deepeval/openai/patch.py](deepeval/openai/patch.py)
- [deepeval/openai/utils.py](deepeval/openai/utils.py)
- [deepeval/tracing/__init__.py](deepeval/tracing/__init__.py)
- [deepeval/tracing/api.py](deepeval/tracing/api.py)
- [deepeval/tracing/context.py](deepeval/tracing/context.py)
- [deepeval/tracing/integrations.py](deepeval/tracing/integrations.py)
- [deepeval/tracing/otel/exporter.py](deepeval/tracing/otel/exporter.py)
- [deepeval/tracing/otel/utils.py](deepeval/tracing/otel/utils.py)
- [deepeval/tracing/trace_context.py](deepeval/tracing/trace_context.py)
- [deepeval/tracing/tracing.py](deepeval/tracing/tracing.py)
- [deepeval/tracing/types.py](deepeval/tracing/types.py)
- [deepeval/tracing/utils.py](deepeval/tracing/utils.py)
- [tests/test_core/test_tracing/example_e2e_trace_evals.py](tests/test_core/test_tracing/example_e2e_trace_evals.py)
- [tests/test_integrations/test_anthropic/conftest.py](tests/test_integrations/test_anthropic/conftest.py)
- [tests/test_integrations/test_exporter/readable_spans.py](tests/test_integrations/test_exporter/readable_spans.py)
- [tests/test_integrations/test_exporter/test_pydantic_ai.py](tests/test_integrations/test_exporter/test_pydantic_ai.py)
- [tests/test_integrations/test_openai/test_tool_call_flow_completion.py](tests/test_integrations/test_openai/test_tool_call_flow_completion.py)
- [tests/test_integrations/test_openai/test_tool_call_flow_response.py](tests/test_integrations/test_openai/test_tool_call_flow_response.py)

</details>



DeepEval's tracing system enables monitoring and evaluation of LLM applications at the component level through span-based instrumentation. The system captures execution traces, supports multiple framework integrations (LangChain, LlamaIndex, PydanticAI, OpenTelemetry), and enables both development-time evaluation and production monitoring.

The tracing system integrates with DeepEval's evaluation engine to enable component-level metrics, trace-based evaluations, and production observability through the Confident AI platform.

For the overall evaluation workflow, see [Core Evaluation System](#2). For metrics used within tracing, see [Metrics System](#3).

## Architecture Overview

DeepEval's tracing system uses a hierarchical span-based model managed by the `TraceManager` singleton (`trace_manager`). Each instrumented function creates a span within a trace, forming a tree structure that represents execution flow.

### Core Components and Data Flow

```mermaid
graph TB
    subgraph "User Code"
        UserApp["@observe decorated functions"]
        UpdateFns["update_current_span()<br/>update_current_trace()<br/>update_llm_span()"]
    end
    
    subgraph "Context Layer - deepeval.tracing.context"
        CSC["current_span_context:<br/>ContextVar[BaseSpan]"]
        CTC["current_trace_context:<br/>ContextVar[Trace]"]
    end
    
    subgraph "Core Engine - deepeval.tracing.tracing"
        Observer["Observer class<br/>__enter__/__exit__"]
        TM["trace_manager:<br/>TraceManager singleton"]
        Queue["_trace_queue:<br/>queue.Queue"]
        Worker["_worker_thread:<br/>_process_trace_queue()"]
    end
    
    subgraph "Span Hierarchy - deepeval.tracing.types"
        BaseSpan["BaseSpan"]
        AgentSpan["AgentSpan"]
        LlmSpan["LlmSpan"]
        RetrieverSpan["RetrieverSpan"]
        ToolSpan["ToolSpan"]
        Trace["Trace<br/>root_spans: List[BaseSpan]"]
    end
    
    subgraph "Integrations"
        OTEL["ConfidentSpanExporter<br/>(OpenTelemetry)"]
        LC["CallbackHandler<br/>(LangChain)"]
        PAI["DeepEvalInstrumentationSettings<br/>(PydanticAI)"]
    end
    
    subgraph "Persistence - deepeval.tracing.api"
        TraceApi["TraceApi<br/>create_trace_api()"]
        API["Confident AI API<br/>POST /traces"]
    end
    
    UserApp --> Observer
    UpdateFns --> CSC
    UpdateFns --> CTC
    
    Observer --> CSC
    Observer --> CTC
    Observer --> TM
    
    TM --> BaseSpan
    TM --> AgentSpan
    TM --> LlmSpan
    TM --> RetrieverSpan
    TM --> ToolSpan
    TM --> Trace
    
    TM --> Queue
    Queue --> Worker
    Worker --> TraceApi
    TraceApi --> API
    
    OTEL --> TM
    LC --> TM
    PAI --> OTEL
```

The system maintains active traces in `trace_manager.active_traces` (Dict[str, Trace]) and active spans in `trace_manager.active_spans` (Dict[str, BaseSpan]). Completed traces are moved to `trace_manager.traces` (List[Trace]).

Sources: [deepeval/tracing/tracing.py:170-212](), [deepeval/tracing/types.py:87-205](), [deepeval/tracing/context.py:18-61]()

### Span Type Hierarchy

```mermaid
classDiagram
    class BaseSpan {
        +uuid: str
        +status: TraceSpanStatus
        +children: List[BaseSpan]
        +trace_uuid: str
        +parent_uuid: Optional[str]
        +start_time: float
        +end_time: float
        +name: Optional[str]
        +input: Optional[Any]
        +output: Optional[Any]
        +metrics: Optional[List[BaseMetric]]
    }
    
    class AgentSpan {
        +available_tools: List[str]
        +agent_handoffs: List[str]
    }
    
    class LlmSpan {
        +model: Optional[str]
        +prompt: Optional[Prompt]
        +input_token_count: Optional[float]
        +output_token_count: Optional[float]
        +cost_per_input_token: Optional[float]
        +cost_per_output_token: Optional[float]
        +token_intervals: Optional[Dict]
    }
    
    class RetrieverSpan {
        +embedder: Optional[str]
        +top_k: Optional[int]
        +chunk_size: Optional[int]
    }
    
    class ToolSpan {
        +name: str
        +description: Optional[str]
    }
    
    BaseSpan <|-- AgentSpan
    BaseSpan <|-- LlmSpan
    BaseSpan <|-- RetrieverSpan
    BaseSpan <|-- ToolSpan
```

All span types inherit from `BaseSpan` (defined in `deepeval.tracing.types`). Each type-specific span adds fields relevant to its operation (e.g., `LlmSpan` tracks token counts and costs, `RetrieverSpan` tracks embedder settings).

Sources: [deepeval/tracing/types.py:87-180]()

### Trace Lifecycle

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Obs as "Observer.__enter__"
    participant CTX as "current_trace_context<br/>current_span_context"
    participant TM as "trace_manager"
    participant Trace as "Trace instance"
    
    App->>Obs: Call @observe function
    Obs->>CTX: current_trace_context.get()
    
    alt No active trace
        Obs->>TM: start_new_trace()
        TM->>Trace: Create Trace(uuid=...)
        TM->>TM: active_traces[uuid] = trace
        TM->>TM: traces.append(trace)
        Obs->>CTX: current_trace_context.set(trace)
    end
    
    Obs->>Obs: create_span_instance()
    Obs->>TM: add_span(span)
    Obs->>TM: add_span_to_trace(span)
    TM->>Trace: root_spans.append(span) OR<br/>parent.children.append(span)
    Obs->>CTX: current_span_context.set(span)
    
    Obs->>App: Execute function
    App-->>Obs: Return result
    
    Obs->>Obs: Observer.__exit__
    Obs->>TM: remove_span(uuid)
    Obs->>CTX: current_span_context.set(parent OR None)
    
    alt Root span completed
        Obs->>TM: end_trace(trace_uuid)
        TM->>TM: del active_traces[uuid]
        TM->>TM: post_trace(trace)
    end
```

The `Observer` class manages span lifecycle through context manager methods `__enter__` and `__exit__`. When a function with `@observe` executes, the Observer creates a span, sets it as the current span context, executes the function, then cleans up and restores the parent span context.

Sources: [deepeval/tracing/tracing.py:838-909](), [deepeval/tracing/tracing.py:910-992](), [deepeval/tracing/tracing.py:270-320]()

## The @observe Decorator

The `@observe` decorator is the primary instrumentation interface. It wraps functions to create spans automatically and supports sync/async functions, generators, and all span types.

### Decorator Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `type` | `str \| None` | Span type: "agent", "llm", "retriever", "tool" | `@observe(type="llm")` |
| `metrics` | `List[BaseMetric] \| List[str]` | Metrics to evaluate on this span | `@observe(metrics=[AnswerRelevancyMetric()])` |
| `metric_collection` | `str \| None` | Named metric collection from Confident AI | `@observe(metric_collection="My Collection")` |
| `name` | `str \| None` | Custom span name (defaults to function name) | `@observe(name="custom_retriever")` |
| `**kwargs` | `Any` | Type-specific attributes (e.g., `model`, `embedder`) | `@observe(type="llm", model="gpt-4o")` |

Type-specific kwargs are used to populate span fields based on span type (e.g., `model` for `LlmSpan`, `embedder` for `RetrieverSpan`).

### Function Type Detection and Wrapping

```mermaid
flowchart TD
    OD["@observe(type, metrics, ...)"] --> FI["inspect function"]
    
    FI --> IAG{"asyncio.iscoroutinefunction()?"}
    IAG -->|Yes| AW["async_wrapper()"]
    IAG -->|No| IAA{"inspect.isasyncgenfunction()?"}
    
    IAA -->|Yes| AGW["asyncgen_wrapper()"]
    IAA -->|No| ISG{"inspect.isgeneratorfunction()?"}
    
    ISG -->|Yes| SGW["syncgen_wrapper()"]
    ISG -->|No| SW["sync_wrapper()"]
    
    AW --> ObsEnter["Observer().__enter__"]
    AGW --> ObsEnter
    SGW --> ObsEnter
    SW --> ObsEnter
    
    ObsEnter --> FuncExec["Execute wrapped function"]
    FuncExec --> ObsExit["Observer().__exit__"]
    
    ObsExit --> Result["Return result"]
```

The decorator uses `inspect` module functions to detect function types and wraps them appropriately:
- `async_wrapper`: For async functions [deepeval/tracing/tracing.py:973-1073]()
- `asyncgen_wrapper`: For async generators (uses `_ObservedAsyncGenIter`) [deepeval/tracing/tracing.py:1074-1235]()
- `syncgen_wrapper`: For sync generators [deepeval/tracing/tracing.py:1237-1335]()
- `sync_wrapper`: For regular sync functions [deepeval/tracing/tracing.py:1337-1451]()

Sources: [deepeval/tracing/tracing.py:946-1451](), [deepeval/tracing/tracing.py:93-169]()

## TraceManager

The `TraceManager` class [deepeval/tracing/tracing.py:170-793]() is the singleton coordinator managing all tracing operations, trace lifecycle, span relationships, and asynchronous posting to Confident AI.

### TraceManager State and Configuration

Key state management:
- **Active execution**: `active_traces` and `active_spans` track in-progress traces/spans [deepeval/tracing/tracing.py:173-176]()
- **Completed traces**: `traces` stores all completed traces [deepeval/tracing/tracing.py:172]()
- **Worker thread**: `_trace_queue` holds traces to post, `_worker_thread` runs background processing [deepeval/tracing/tracing.py:180-181]()
- **Evaluation mode**: `eval_session` object groups per-evaluation-run state [deepeval/tracing/tracing.py:212]()

Sources: [deepeval/tracing/tracing.py:170-216]()

### Asynchronous Trace Posting

The worker thread system ensures non-blocking trace posting:
1. **post_trace()** [deepeval/tracing/tracing.py:411-432]() validates settings and adds trace to queue.
2. **_process_trace_queue()** [deepeval/tracing/tracing.py:434-549]() runs in background thread with async event loop.
3. **_a_send_trace()** [deepeval/tracing/tracing.py:447-503]() sends individual traces via async API calls to `Endpoints.TRACE_ENDPOINT`.

Sources: [deepeval/tracing/tracing.py:411-549](), [deepeval/confident/api.py:34]()

## Context Management

DeepEval uses Python's `contextvars` module [deepeval/tracing/context.py:18-61]() to maintain thread-safe and async-safe context for current spans and traces.

### Update Functions

| Function | Purpose | Key Parameters | Defined At |
|----------|---------|----------------|------------|
| `update_current_span()` | Updates current span fields | `input`, `output`, `metadata`, `test_case` | [deepeval/tracing/context.py:64-118]() |
| `update_current_trace()` | Updates current trace fields | `name`, `tags`, `metadata`, `thread_id` | [deepeval/tracing/context.py:120-185]() |
| `update_llm_span()` | Updates LlmSpan-specific fields | `model`, `prompt`, `input_token_count` | [deepeval/tracing/context.py:187-213]() |

Sources: [deepeval/tracing/context.py:64-213]()

## Framework Integrations

DeepEval integrates with LLM frameworks through specialized handlers and instrumentators.

### PydanticAI Integration
The `DeepEvalInstrumentationSettings` [deepeval/integrations/pydantic_ai/instrumentator.py:126-218]() wires DeepEval's OTel pipeline into PydanticAI agents. It registers the `ConfidentSpanExporter` and `ContextAwareSpanProcessor` to capture agent execution.

### OpenAI Integration
DeepEval provides monkey patching for OpenAI clients [deepeval/openai/patch.py:29-92](). It wraps `Completions.create` and `AsyncCompletions.create` to automatically generate `LlmSpan` objects within an active trace.

Sources: [deepeval/integrations/pydantic_ai/instrumentator.py:126-218](), [deepeval/openai/patch.py:29-92]()

## OpenTelemetry Integration

DeepEval supports OpenTelemetry through the `ConfidentSpanExporter` [deepeval/tracing/otel/exporter.py:96-261](). This exporter converts OTel `ReadableSpan` objects into DeepEval `BaseSpan` subtypes.

### Conversion Logic
- **Span Type Mapping**: `check_span_type_from_gen_ai_attributes` infers span types from OTel attributes [deepeval/tracing/otel/exporter.py:30]().
- **Metric Propagation**: Uses a `_pending_metrics_overlay` to side-channel `BaseMetric` objects into the OTel pipeline [deepeval/tracing/otel/utils.py:23-38]().

Sources: [deepeval/tracing/otel/exporter.py:96-261](), [deepeval/tracing/otel/utils.py:23-38]()

## Child Pages
- [Trace Manager and Observer](#5.1) — Document TraceManager, @observe decorator, span lifecycle, and context propagation
- [Span Types and Hierarchy](#5.2) — Explain BaseSpan, LlmSpan, AgentSpan, ToolSpan, RetrieverSpan and parent-child relationships
- [Framework Integrations](#5.3) — Document LangChain CallbackHandler, LlamaIndex integration, CrewAI handler, PydanticAI instrumentator, OpenAI Agents, Strands, Google ADK, AgentCore, and framework adapter patterns
- [OpenTelemetry Integration](#5.4) — Explain ConfidentSpanExporter, ReadableSpan processing, OTel instrumentation support, and AgentCore/OpenInference/Strands integrations
- [Traced Evaluation and Metrics](#5.5) — Document evaluating traces with metrics, span-level vs trace-level evaluation, offline evals (evaluate_span, evaluate_thread), and metric collections
- [Production Monitoring](#5.6) — Explain online evaluations, trace posting, human feedback annotation (send_annotation), and production monitoring with Confident AI

---

# Page: Trace Manager and Observer

# Trace Manager and Observer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/contextvars.py](deepeval/contextvars.py)
- [deepeval/dataset/__init__.py](deepeval/dataset/__init__.py)
- [deepeval/dataset/test_run_tracer.py](deepeval/dataset/test_run_tracer.py)
- [deepeval/integrations/pydantic_ai/__init__.py](deepeval/integrations/pydantic_ai/__init__.py)
- [deepeval/integrations/pydantic_ai/instrumentator.py](deepeval/integrations/pydantic_ai/instrumentator.py)
- [deepeval/integrations/pydantic_ai/otel.py](deepeval/integrations/pydantic_ai/otel.py)
- [deepeval/tracing/__init__.py](deepeval/tracing/__init__.py)
- [deepeval/tracing/api.py](deepeval/tracing/api.py)
- [deepeval/tracing/context.py](deepeval/tracing/context.py)
- [deepeval/tracing/integrations.py](deepeval/tracing/integrations.py)
- [deepeval/tracing/otel/exporter.py](deepeval/tracing/otel/exporter.py)
- [deepeval/tracing/otel/utils.py](deepeval/tracing/otel/utils.py)
- [deepeval/tracing/tracing.py](deepeval/tracing/tracing.py)
- [deepeval/tracing/types.py](deepeval/tracing/types.py)
- [deepeval/tracing/utils.py](deepeval/tracing/utils.py)
- [tests/test_core/test_tracing/example_e2e_trace_evals.py](tests/test_core/test_tracing/example_e2e_trace_evals.py)
- [tests/test_integrations/test_exporter/readable_spans.py](tests/test_integrations/test_exporter/readable_spans.py)
- [tests/test_integrations/test_exporter/test_pydantic_ai.py](tests/test_integrations/test_exporter/test_pydantic_ai.py)

</details>



This document describes the core tracing infrastructure in DeepEval: the `TraceManager` singleton, the `@observe` decorator, span lifecycle management, and context propagation. These components enable capturing the execution flow of LLM applications as hierarchical traces and spans for component-level evaluation and production monitoring.

---

## Core Architecture

The tracing system consists of four primary components that work together to capture application execution:

### System Architecture Diagram
```mermaid
graph TB
    subgraph "Decorator Layer"
        observe["@observe Decorator<br/>deepeval/tracing/tracing.py:observe()"]
        Observer["Observer Context Manager<br/>deepeval/tracing/tracing.py:Observer"]
    end
    
    subgraph "State Management"
        TraceManager["TraceManager Singleton<br/>deepeval/tracing/tracing.py:TraceManager"]
        active_traces["active_traces: Dict[str, Trace]"]
        active_spans["active_spans: Dict[str, BaseSpan]"]
        traces["traces: List[Trace]"]
    end
    
    subgraph "Context Variables"
        current_span_context["current_span_context<br/>deepeval/tracing/context.py:60"]
        current_trace_context["current_trace_context<br/>deepeval/tracing/context.py:61"]
    end
    
    subgraph "Data Structures"
        Trace["Trace<br/>deepeval/tracing/types.py:182"]
        BaseSpan["BaseSpan<br/>deepeval/tracing/types.py:87"]
        SpanTypes["AgentSpan, LlmSpan<br/>RetrieverSpan, ToolSpan"]
    end
    
    observe --> Observer
    Observer --> TraceManager
    Observer --> current_span_context
    Observer --> current_trace_context
    
    TraceManager --> active_traces
    TraceManager --> active_spans
    TraceManager --> traces
    
    active_traces --> Trace
    active_spans --> BaseSpan
    traces --> Trace
    
    Trace --> BaseSpan
    BaseSpan --> SpanTypes
```
**Sources:** [deepeval/tracing/tracing.py:170-216](), [deepeval/tracing/context.py:60-61](), [deepeval/tracing/types.py:87-205]()

---

## TraceManager Singleton

The `TraceManager` class is a singleton that maintains all tracing state and orchestrates trace/span lifecycle operations. It is instantiated as `trace_manager` at the module level [deepeval/tracing/tracing.py:1120]().

### State Management
The manager maintains several primary data structures to track execution state:

| Structure | Type | Purpose |
|-----------|------|---------|
| `traces` | `List[Trace]` | Complete history of all traces [deepeval/tracing/tracing.py:172]() |
| `active_traces` | `Dict[str, Trace]` | Currently in-progress traces indexed by UUID [deepeval/tracing/tracing.py:173]() |
| `active_spans` | `Dict[str, BaseSpan]` | Currently in-progress spans indexed by UUID [deepeval/tracing/tracing.py:174]() |
| `eval_session` | `EvalSession` | Groups all per-evaluation-run state for atomic cleanup [deepeval/tracing/tracing.py:212]() |

**Sources:** [deepeval/tracing/tracing.py:171-216]()

### Trace Operations

#### Starting and Ending Traces
- **`start_new_trace()`**: Creates a new `Trace` object with a unique UUID, sets its status to `IN_PROGRESS`, and registers it in `active_traces` [deepeval/tracing/tracing.py:321-355]().
- **`end_trace()`**: Finalizes a trace by setting `end_time` using `perf_counter()`, defaulting status to `SUCCESS`, and posting the trace to Confident AI via the background worker [deepeval/tracing/tracing.py:357-414]().

#### Span Management
- **`add_span()`**: Registers a span in the `active_spans` registry [deepeval/tracing/tracing.py:422-424]().
- **`add_span_to_trace()`**: Attaches a span to its parent trace or parent span, maintaining the tree hierarchy [deepeval/tracing/tracing.py:426-448]().
- **`get_span_by_uuid()`**: Retrieves a span from the active registry for relationship management [deepeval/tracing/tracing.py:467-469]().

### Trace Posting and Background Worker
Traces are posted asynchronously to Confident AI using a dedicated worker thread and queue to minimize impact on application latency.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant TM as "TraceManager"
    participant Queue as "_trace_queue"
    participant Worker as "_worker_thread"
    participant API as "Confident AI API"
    
    User->>TM: end_trace(uuid)
    TM->>TM: _should_sample_trace()
    TM->>Queue: put(trace)
    TM->>Worker: _ensure_worker_thread_running()
    
    Worker->>Queue: get(block=True, timeout=1.0)
    Worker->>Worker: Rate limit check (0.2s)
    Worker->>API: POST /traces (a_send_request)
    API-->>Worker: Response (Trace link)
```
**Sources:** [deepeval/tracing/tracing.py:180-190](), [deepeval/tracing/tracing.py:537-578](), [deepeval/tracing/tracing.py:580-695]()

The worker thread respects a minimum interval of 0.2 seconds between API calls [deepeval/tracing/tracing.py:182](). If `CONFIDENT_TRACE_FLUSH` is enabled, remaining traces are flushed synchronously on program exit [deepeval/tracing/tracing.py:697-730]().

---

## Observer and @observe Decorator

The `Observer` class is a context manager that implements the `@observe` decorator functionality. It handles span creation, lifecycle management, and context propagation [deepeval/tracing/tracing.py:936-1118]().

### Decorator Usage
The `@observe` decorator can be applied to both sync and async functions. It supports specific types: `"agent"`, `"llm"`, `"retriever"`, or `"tool"` [deepeval/tracing/tracing.py:937-971]().

### Span Creation Flow
When a decorated function is called, the `Observer` performs the following logic in `__enter__`:
1. Checks for an existing parent span in `current_span_context` [deepeval/tracing/tracing.py:973]().
2. If no parent exists, checks for an existing trace in `current_trace_context` [deepeval/tracing/tracing.py:980]().
3. If no trace exists, it calls `trace_manager.start_new_trace()` [deepeval/tracing/tracing.py:984]().
4. Creates the appropriate span instance (e.g., `LlmSpan`, `ToolSpan`) based on the `type` argument [deepeval/tracing/tracing.py:995]().
5. Registers the span with `TraceManager` and updates `current_span_context` [deepeval/tracing/tracing.py:1027-1038]().

### Async Generator Support
DeepEval provides `_ObservedAsyncGenIter` to handle tracing for async generators. This wrapper ensures that neither `finally` blocks nor `except GeneratorExit` handlers leak spans when an `async for` loop is exited via `break`, which is a known issue in Python 3.11 [deepeval/tracing/tracing.py:93-169]().

---

## Context Management

DeepEval uses Python `contextvars` to maintain thread-safe and async-safe context for the current span and trace [deepeval/tracing/context.py:20-43]().

### Programmatic Updates
Users can update the active span or trace attributes at runtime using the following utility functions:

| Function | Purpose |
|----------|---------|
| `update_current_span` | Updates metadata, input, output, or test case parameters for the current span [deepeval/tracing/context.py:64-118]() |
| `update_current_trace` | Updates tags, metadata, user IDs, or end-to-end parameters for the trace [deepeval/tracing/context.py:120-185]() |
| `update_llm_span` | Specialized update for `LlmSpan` (token counts, costs, prompts) [deepeval/tracing/context.py:187-213]() |
| `update_agent_span` | Specialized update for `AgentSpan` (available tools, handoffs) [deepeval/tracing/context.py:215-225]() |

---

## Data Structures and Serialization

### Span Hierarchy
All spans inherit from `BaseSpan`, which includes common fields like `uuid`, `status`, `start_time`, `end_time`, `input`, `output`, and `children` [deepeval/tracing/types.py:87-127]().

```mermaid
classDiagram
    class BaseSpan {
        +str uuid
        +TraceSpanStatus status
        +str trace_uuid
        +List~BaseSpan~ children
        +Any input
        +Any output
    }
    class LlmSpan {
        +str model
        +Prompt prompt
        +float input_token_count
        +float output_token_count
    }
    class ToolSpan {
        +str name
        +str description
    }
    class RetrieverSpan {
        +str embedder
        +int top_k
    }
    BaseSpan <|-- LlmSpan
    BaseSpan <|-- ToolSpan
    BaseSpan <|-- RetrieverSpan
```
**Sources:** [deepeval/tracing/types.py:128-181]()

### JSON Serialization
The system includes a robust `make_json_serializable` utility that handles circular references by replacing them with `"<circular>"` and strips `NUL` characters (`\x00`) that are incompatible with Postgres backends [deepeval/tracing/utils.py:129-184]().

---

## OpenTelemetry Integration

DeepEval provides the `ConfidentSpanExporter` to bridge OpenTelemetry (OTel) spans into the DeepEval tracing system.

### OTel Data Flow
When OTel spans are exported, the `ConfidentSpanExporter` performs the following steps:
1. **Context Detection**: Checks if the OTel span was generated inside an active `@observe` block via `current_trace_context.get()` [deepeval/tracing/otel/exporter.py:136-140]().
2. **Forest Building**: Reconstructs the span hierarchy from OTel `ReadableSpan` objects [deepeval/tracing/otel/exporter.py:143]().
3. **Trace Mapping**: Maps OTel spans to the active DeepEval trace or starts a new trace if none exists [deepeval/tracing/otel/exporter.py:169-175]().
4. **Metric Overlay**: Stashes and pops span-level metrics using a side-channel `_pending_metrics_overlay` since OTel attributes only support primitives [deepeval/tracing/otel/utils.py:23-38]().

### Pydantic AI Integration
The `DeepEvalInstrumentationSettings` class wires the OTel pipeline specifically for Pydantic AI agents. It registers a `SpanInterceptor` and a `ContextAwareSpanProcessor` to ensure that agent activities are captured as hierarchical spans within the `TraceManager` [deepeval/integrations/pydantic_ai/instrumentator.py:126-160]().

**Sources:** [deepeval/tracing/otel/exporter.py:96-183](), [deepeval/tracing/otel/utils.py:14-38](), [deepeval/integrations/pydantic_ai/instrumentator.py:126-160]()

---

# Page: Span Types and Hierarchy

# Span Types and Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/integrations/pydantic_ai/__init__.py](deepeval/integrations/pydantic_ai/__init__.py)
- [deepeval/integrations/pydantic_ai/instrumentator.py](deepeval/integrations/pydantic_ai/instrumentator.py)
- [deepeval/integrations/pydantic_ai/otel.py](deepeval/integrations/pydantic_ai/otel.py)
- [deepeval/tracing/__init__.py](deepeval/tracing/__init__.py)
- [deepeval/tracing/api.py](deepeval/tracing/api.py)
- [deepeval/tracing/context.py](deepeval/tracing/context.py)
- [deepeval/tracing/integrations.py](deepeval/tracing/integrations.py)
- [deepeval/tracing/otel/exporter.py](deepeval/tracing/otel/exporter.py)
- [deepeval/tracing/otel/utils.py](deepeval/tracing/otel/utils.py)
- [deepeval/tracing/tracing.py](deepeval/tracing/tracing.py)
- [deepeval/tracing/types.py](deepeval/tracing/types.py)
- [deepeval/tracing/utils.py](deepeval/tracing/utils.py)
- [tests/test_core/test_tracing/example_e2e_trace_evals.py](tests/test_core/test_tracing/example_e2e_trace_evals.py)
- [tests/test_integrations/test_exporter/readable_spans.py](tests/test_integrations/test_exporter/readable_spans.py)
- [tests/test_integrations/test_exporter/test_pydantic_ai.py](tests/test_integrations/test_exporter/test_pydantic_ai.py)

</details>



## Purpose and Scope

This page documents the different span types in DeepEval's tracing system and how they form hierarchical structures to represent LLM application execution. Spans are the fundamental building blocks that capture component-level information during execution. DeepEval supports both native Python-based tracing (via the `@observe` decorator) and OpenTelemetry-based tracing for framework integrations.

For information about managing traces and using the `@observe` decorator, see [Trace Manager and Observer (5.1)](). For details on framework-specific span creation, see [Framework Integrations (5.3)]() and [OpenTelemetry Integration (5.4)]().

---

## Span Type Overview

DeepEval defines five span types in a class hierarchy implemented in `deepeval/tracing/types.py`. All specialized spans inherit from `BaseSpan`, adding type-specific attributes.

**Diagram: Span Class Hierarchy (deepeval/tracing/types.py)**

```mermaid
classDiagram
    class BaseSpan {
        +str uuid
        +TraceSpanStatus status
        +List[BaseSpan] children
        +str trace_uuid
        +Optional[str] parent_uuid
        +float start_time
        +Union[float, None] end_time
        +Optional[str] name
        +Optional[Dict] metadata
        +Optional[Any] input
        +Optional[Any] output
        +Optional[str] error
        +Optional[LLMTestCase] llm_test_case
        +Optional[List[BaseMetric]] metrics
        +Optional[str] metric_collection
    }
    
    class AgentSpan {
        +str name
        +List[str] available_tools
        +List[str] agent_handoffs
    }
    
    class LlmSpan {
        +Optional[str] model
        +Optional[str] provider
        +Optional[Prompt] prompt
        +Optional[float] input_token_count
        +Optional[float] output_token_count
        +Optional[float] cost_per_input_token
        +Optional[float] cost_per_output_token
        +Optional[Dict[float, str]] token_intervals
    }
    
    class RetrieverSpan {
        +Optional[str] embedder
        +Optional[int] top_k
        +Optional[int] chunk_size
    }
    
    class ToolSpan {
        +str name
        +Optional[str] description
    }
    
    BaseSpan <|-- AgentSpan
    BaseSpan <|-- LlmSpan
    BaseSpan <|-- RetrieverSpan
    BaseSpan <|-- ToolSpan
```

**Sources:** [deepeval/tracing/types.py:87-180]()

The `SpanType` enum in `deepeval/tracing/types.py` categorizes spans for the `@observe` decorator:

| Enum Value | Corresponding Class | Primary Use Case |
|------------|---------------------|------------------|
| `SpanType.AGENT` | `AgentSpan` | Multi-step reasoning, tool orchestration |
| `SpanType.LLM` | `LlmSpan` | LLM API calls, generation tasks |
| `SpanType.RETRIEVER` | `RetrieverSpan` | Document retrieval, embedding search |
| `SpanType.TOOL` | `ToolSpan` | External tool/API invocations |

**Sources:** [deepeval/tracing/types.py:37-41](), [deepeval/tracing/tracing.py:802-814]()

---

## BaseSpan: Core Attributes

`BaseSpan` defines the foundational attributes shared across all span types. Every span, regardless of specialization, includes these fields.

### Identity and Relationships

```python
uuid: str                      # Unique identifier for this span
trace_uuid: str                # Parent trace identifier
parent_uuid: Optional[str]     # Parent span identifier (None for root spans)
children: List[BaseSpan]       # Child spans forming the subtree
```

The `parent_uuid` field determines span hierarchy. In OpenTelemetry integrations, this is resolved by `_resolve_parent_uuid` in `deepeval/tracing/otel/exporter.py`, which checks for native OTel parenthood or the `confident.span.parent_uuid` attribute.

**Sources:** [deepeval/tracing/types.py:90-94](), [deepeval/tracing/otel/exporter.py:54-70]()

### Execution Context and Status

The `TraceSpanStatus` enum in `deepeval/tracing/types.py` has three states:
- `IN_PROGRESS`: Set when span is created.
- `SUCCESS`: Set when execution completes normally.
- `ERRORED`: Set when an exception occurs.

**Sources:** [deepeval/tracing/types.py:44-48](), [deepeval/tracing/tracing.py:923-928]()

### Evaluation Parameters

`BaseSpan` includes optional test case parameters that enable span-level evaluation:

```python
retrieval_context: Optional[List[str]]   # Retrieved documents
context: Optional[List[str]]             # Additional context
expected_output: Optional[str]           # Expected generation
tools_called: Optional[List[ToolCall]]   # Actual tool invocations
expected_tools: Optional[List[ToolCall]] # Expected tool invocations
llm_test_case: Optional[LLMTestCase]     # Complete test case
metrics: Optional[List[BaseMetric]]      # Metrics to evaluate
```

**Sources:** [deepeval/tracing/types.py:102-125]()

---

## LlmSpan: Language Model Spans

`LlmSpan` captures information specific to LLM API calls. It extends `BaseSpan` with model-specific metadata and token usage metrics.

### Model and Provider Resolution

The `provider` field is often inferred from the `model` string using `infer_provider_from_model` in `deepeval/tracing/utils.py`.

```python
# deepeval/tracing/utils.py:24-56
def infer_provider_from_model(model: str) -> Optional[str]:
    # Maps gpt-* to openai, claude-* to anthropic, etc.
```

**Sources:** [deepeval/tracing/types.py:134-162](), [deepeval/tracing/utils.py:24-56]()

### Token Usage and Cost

```python
input_token_count: Optional[float]
output_token_count: Optional[float]
cost_per_input_token: Optional[float]
cost_per_output_token: Optional[float]
token_intervals: Optional[Dict[float, str]]  # Streaming token timestamps
```

**Sources:** [deepeval/tracing/types.py:139-153]()

---

## Agent and Tool Spans

`AgentSpan` and `ToolSpan` are used to trace reasoning steps and external function calls.

- **AgentSpan**: Requires a `name` and can track `available_tools` and `agent_handoffs`.
- **ToolSpan**: Represents a specific tool execution. When a `ToolSpan` finishes, it is often automatically added to the parent's `tools_called` list as a `ToolCall` object.

**Sources:** [deepeval/tracing/types.py:128-131, 177-180](), [deepeval/tracing/tracing.py:939-953]()

---

## Span Hierarchy Construction

DeepEval constructs a "Forest of Spans" when processing traces, particularly when ingesting OpenTelemetry data via the `ConfidentSpanExporter`.

### OTel to DeepEval Conversion

The `ConfidentSpanExporter` in `deepeval/tracing/otel/exporter.py` converts `ReadableSpan` objects into DeepEval span types using `_convert_readable_span_to_base_span`.

**Diagram: OTel to DeepEval Entity Mapping**

```mermaid
flowchart TD
    OTelSpan["opentelemetry.sdk.trace.ReadableSpan"]
    Exporter["deepeval.tracing.otel.exporter.ConfidentSpanExporter"]
    TypeCheck["check_span_type_from_gen_ai_attributes()"]
    
    OTelSpan --> Exporter
    Exporter --> TypeCheck
    
    TypeCheck -->|gen_ai.system| LlmSpan["deepeval.tracing.types.LlmSpan"]
    TypeCheck -->|tool| ToolSpan["deepeval.tracing.types.ToolSpan"]
    TypeCheck -->|agent| AgentSpan["deepeval.tracing.types.AgentSpan"]
    TypeCheck -->|default| BaseSpan["deepeval.tracing.types.BaseSpan"]
```

**Sources:** [deepeval/tracing/otel/exporter.py:143-162, 224-250](), [deepeval/tracing/otel/utils.py:130-181]()

### TraceManager Hierarchy Logic

The `TraceManager` handles the final assembly of spans into a `Trace` object. Root spans are added to `trace.root_spans`, while child spans are appended to their parent's `children` list.

**Diagram: TraceManager Hierarchy Assembly**

```mermaid
flowchart LR
    Span["deepeval.tracing.types.BaseSpan"]
    TM["deepeval.tracing.tracing.TraceManager"]
    GetParent["trace_manager.get_span_by_uuid()"]
    
    Span --> TM
    TM --> GetParent
    
    GetParent -->|Parent Found| Link["parent.children.append(span)"]
    GetParent -->|No Parent| Root["trace.root_spans.append(span)"]
```

**Sources:** [deepeval/tracing/tracing.py:285-314]()

---

## API Representation

When spans are sent to Confident AI, they are converted to `BaseApiSpan` and `TraceApi` models. These models use camelCase aliases for JSON serialization to match the backend API requirements.

| Internal Class | API Model | File Reference |
|----------------|-----------|----------------|
| `BaseSpan` | `BaseApiSpan` | [deepeval/tracing/api.py:54-122]() |
| `Trace` | `TraceApi` | [deepeval/tracing/api.py:124-173]() |

**Sources:** [deepeval/tracing/api.py:54-173](), [deepeval/tracing/tracing.py:705-792]()

---

# Page: Framework Integrations

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/integrations/README.md](deepeval/integrations/README.md)
- [deepeval/integrations/__init__.py](deepeval/integrations/__init__.py)
- [deepeval/integrations/agentcore/__init__.py](deepeval/integrations/agentcore/__init__.py)
- [deepeval/integrations/agentcore/instrumentator.py](deepeval/integrations/agentcore/instrumentator.py)
- [deepeval/integrations/agentcore/otel.py](deepeval/integrations/agentcore/otel.py)
- [deepeval/integrations/crewai/__init__.py](deepeval/integrations/crewai/__init__.py)
- [deepeval/integrations/crewai/handler.py](deepeval/integrations/crewai/handler.py)
- [deepeval/integrations/crewai/subs.py](deepeval/integrations/crewai/subs.py)
- [deepeval/integrations/crewai/tool.py](deepeval/integrations/crewai/tool.py)
- [deepeval/integrations/crewai/wrapper.py](deepeval/integrations/crewai/wrapper.py)
- [deepeval/integrations/google_adk/otel.py](deepeval/integrations/google_adk/otel.py)
- [deepeval/integrations/langchain/__init__.py](deepeval/integrations/langchain/__init__.py)
- [deepeval/integrations/langchain/callback.py](deepeval/integrations/langchain/callback.py)
- [deepeval/integrations/langchain/patch.py](deepeval/integrations/langchain/patch.py)
- [deepeval/integrations/langchain/utils.py](deepeval/integrations/langchain/utils.py)
- [deepeval/integrations/llama_index/__init__.py](deepeval/integrations/llama_index/__init__.py)
- [deepeval/integrations/llama_index/handler.py](deepeval/integrations/llama_index/handler.py)
- [deepeval/integrations/llama_index/utils.py](deepeval/integrations/llama_index/utils.py)
- [deepeval/integrations/openinference/__init__.py](deepeval/integrations/openinference/__init__.py)
- [deepeval/integrations/openinference/instrumentator.py](deepeval/integrations/openinference/instrumentator.py)
- [deepeval/integrations/openinference/otel.py](deepeval/integrations/openinference/otel.py)
- [deepeval/integrations/pydantic_ai/README.md](deepeval/integrations/pydantic_ai/README.md)
- [deepeval/integrations/strands/instrumentator.py](deepeval/integrations/strands/instrumentator.py)
- [deepeval/openai_agents/__init__.py](deepeval/openai_agents/__init__.py)
- [deepeval/openai_agents/agent.py](deepeval/openai_agents/agent.py)
- [deepeval/openai_agents/callback_handler.py](deepeval/openai_agents/callback_handler.py)
- [deepeval/openai_agents/extractors.py](deepeval/openai_agents/extractors.py)
- [deepeval/openai_agents/patch.py](deepeval/openai_agents/patch.py)
- [deepeval/openai_agents/runner.py](deepeval/openai_agents/runner.py)
- [deepeval/tracing/otel/context_aware_processor.py](deepeval/tracing/otel/context_aware_processor.py)
- [docs/content/integrations/frameworks/agentcore.mdx](docs/content/integrations/frameworks/agentcore.mdx)
- [docs/content/integrations/frameworks/anthropic.mdx](docs/content/integrations/frameworks/anthropic.mdx)
- [docs/content/integrations/frameworks/crewai.mdx](docs/content/integrations/frameworks/crewai.mdx)
- [docs/content/integrations/frameworks/google-adk.mdx](docs/content/integrations/frameworks/google-adk.mdx)
- [docs/content/integrations/frameworks/langchain.mdx](docs/content/integrations/frameworks/langchain.mdx)
- [docs/content/integrations/frameworks/langgraph.mdx](docs/content/integrations/frameworks/langgraph.mdx)
- [docs/content/integrations/frameworks/llamaindex.mdx](docs/content/integrations/frameworks/llamaindex.mdx)
- [docs/content/integrations/frameworks/meta.json](docs/content/integrations/frameworks/meta.json)
- [docs/content/integrations/frameworks/openai-agents.mdx](docs/content/integrations/frameworks/openai-agents.mdx)
- [docs/content/integrations/frameworks/openai.mdx](docs/content/integrations/frameworks/openai.mdx)
- [docs/content/integrations/frameworks/pydanticai.mdx](docs/content/integrations/frameworks/pydanticai.mdx)
- [docs/content/integrations/frameworks/strands.mdx](docs/content/integrations/frameworks/strands.mdx)
- [docs/content/integrations/index.mdx](docs/content/integrations/index.mdx)
- [docs/content/integrations/meta.json](docs/content/integrations/meta.json)
- [docs/content/integrations/models/meta.json](docs/content/integrations/models/meta.json)
- [docs/content/integrations/vector-databases/meta.json](docs/content/integrations/vector-databases/meta.json)
- [docs/lib/layout.shared.tsx](docs/lib/layout.shared.tsx)
- [docs/src/components/IntegrationTagsDisplayer/IntegrationTagsDisplayer.module.scss](docs/src/components/IntegrationTagsDisplayer/IntegrationTagsDisplayer.module.scss)
- [docs/src/components/IntegrationTagsDisplayer/index.tsx](docs/src/components/IntegrationTagsDisplayer/index.tsx)
- [tests/test_confident/test_region_autodetect_request_routing.py](tests/test_confident/test_region_autodetect_request_routing.py)
- [tests/test_integrations/test_agentcore/test_span_interceptor.py](tests/test_integrations/test_agentcore/test_span_interceptor.py)
- [tests/test_integrations/test_googleadk/__init__.py](tests/test_integrations/test_googleadk/__init__.py)
- [tests/test_integrations/test_googleadk/apps/__init__.py](tests/test_integrations/test_googleadk/apps/__init__.py)
- [tests/test_integrations/test_googleadk/apps/googleadk_eval_app.py](tests/test_integrations/test_googleadk/apps/googleadk_eval_app.py)
- [tests/test_integrations/test_googleadk/apps/googleadk_multiple_tools_app.py](tests/test_integrations/test_googleadk/apps/googleadk_multiple_tools_app.py)
- [tests/test_integrations/test_googleadk/apps/googleadk_simple_app.py](tests/test_integrations/test_googleadk/apps/googleadk_simple_app.py)
- [tests/test_integrations/test_googleadk/apps/googleadk_tool_app.py](tests/test_integrations/test_googleadk/apps/googleadk_tool_app.py)
- [tests/test_integrations/test_googleadk/test_span_interceptor.py](tests/test_integrations/test_googleadk/test_span_interceptor.py)
- [tests/test_integrations/test_pydanticai/test_span_interceptor.py](tests/test_integrations/test_pydanticai/test_span_interceptor.py)
- [tests/test_integrations/test_strands/test_span_interceptor.py](tests/test_integrations/test_strands/test_span_interceptor.py)
- [tests/test_metrics/test_answer_relevancy_metric_empty_output.py](tests/test_metrics/test_answer_relevancy_metric_empty_output.py)

</details>



## Purpose and Scope

DeepEval provides deep integrations with popular LLM frameworks to enable automatic tracing, observability, and evaluation. These integrations allow DeepEval to intercept execution data—such as LLM prompts, tool calls, and retrieval contexts—without requiring manual instrumentation of every component.

This page documents integrations for:
- **LangChain & LangGraph**: via `CallbackHandler` [deepeval/integrations/langchain/callback.py:77]()
- **LlamaIndex**: via `LLamaIndexHandler` (Event and Span handlers) [deepeval/integrations/llama_index/handler.py:71]()
- **CrewAI**: via `CrewAIEventsListener` [deepeval/integrations/crewai/handler.py:90]() and specialized subclasses.
- **PydanticAI, AgentCore, Strands, and Google ADK**: via OpenTelemetry-based instrumentators [deepeval/integrations/agentcore/instrumentator.py:15]().
- **OpenAI Agents**: via `DeepEvalTracingProcessor` [deepeval/openai_agents/callback_handler.py:55]().

---

## LangChain & LangGraph Integration

DeepEval integrates with LangChain through a custom `CallbackHandler` that maps LangChain's internal "runs" to DeepEval's `Trace` and `Span` hierarchy.

### CallbackHandler Implementation
The `CallbackHandler` [deepeval/integrations/langchain/callback.py:77]() inherits from LangChain's `BaseCallbackHandler`. It lazily initializes traces via `_ensure_trace()` to avoid context corruption when handlers are created outside the execution thread [deepeval/integrations/langchain/callback.py:135-140]().

**Key Features:**
- **Thread ID Reuse**: Uses a global `_thread_id_to_trace_uuid` map to ensure multi-turn conversations across different handler instances land on the same trace [deepeval/integrations/langchain/callback.py:82-83]().
- **Span Mapping**: Maps LangChain `run_id` to DeepEval `span_uuid` in the `_run_id_to_span_uuid` dictionary to maintain parent-child relationships [deepeval/integrations/langchain/callback.py:128]().
- **Automatic Metadata**: Extracts model names using `safe_extract_model_name()` and token usage via `safe_extract_token_usage()` from `LLMResult` [deepeval/integrations/langchain/callback.py:57-59]().
- **Multimodal Support**: `convert_chat_messages_to_input` handles `MLLMImage` placeholders for images and PDFs within LangChain message blocks [deepeval/integrations/langchain/utils.py:104-145]().

**LangChain to DeepEval Data Flow:**

```mermaid
graph TD
    subgraph "LangChain Execution"
        ["langchain_core.runnables.Runnable"]
        ["langchain_core.language_models.BaseLLM"]
        ["langchain_core.retrievers.BaseRetriever"]
    end

    subgraph "deepeval.integrations.langchain.callback.CallbackHandler"
        on_chain_start["on_chain_start()"]
        on_llm_start["on_llm_start()"]
        on_retriever_start["on_retriever_start()"]
        ensure_trace["_ensure_trace()"]
    end

    subgraph "deepeval.tracing.trace_manager"
        TraceMgr["trace_manager"]
        CurrentTrace["current_trace_context"]
        LlmSpan["LlmSpan"]
        RetrieverSpan["RetrieverSpan"]
    end

    ["langchain_core.runnables.Runnable"] --> on_chain_start
    on_chain_start --> ensure_trace
    ensure_trace --> TraceMgr
    ["langchain_core.language_models.BaseLLM"] --> on_llm_start
    on_llm_start --> LlmSpan
    ["langchain_core.retrievers.BaseRetriever"] --> on_retriever_start
    on_retriever_start --> RetrieverSpan
```
Sources: [deepeval/integrations/langchain/callback.py:77-163](), [deepeval/integrations/langchain/utils.py:104-157]()

---

## LlamaIndex Integration

DeepEval supports LlamaIndex through the `LLamaIndexHandler`, which implements both `BaseEventHandler` and `BaseSpanHandler` [deepeval/integrations/llama_index/handler.py:71]().

### Trace Synchronization
The handler synchronizes LlamaIndex spans with DeepEval spans by maintaining a `root_span_trace_id_map` [deepeval/integrations/llama_index/handler.py:72](). 
- **LLM Chats**: Intercepts `LLMChatStartEvent` and `LLMChatEndEvent` to populate `LlmSpan` with message history [deepeval/integrations/llama_index/handler.py:82-158]().
- **Retrieval**: Captures `RetrievalEndEvent` to populate `retrieval_context` within spans using `node.node.get_content()` [deepeval/integrations/llama_index/handler.py:182-188]().
- **Workflows**: Supports the LlamaIndex `Workflow` events like `AgentWorkflowStartEvent` [deepeval/integrations/llama_index/handler.py:7-9]().

Sources: [deepeval/integrations/llama_index/handler.py:71-188]()

---

## CrewAI Integration

DeepEval provides comprehensive instrumentation for CrewAI using an event-based listener and class overrides.

### CrewAIEventsListener
The `CrewAIEventsListener` [deepeval/integrations/crewai/handler.py:90]() subscribes to the CrewAI event bus to capture the lifecycle of crews, agents, and tasks.

**Entity Mapping:**
- **Crew Kickoff**: `CrewKickoffStartedEvent` maps to the root of the trace [deepeval/integrations/crewai/handler.py:159]().
- **Agent Execution**: `AgentExecutionStartedEvent` creates `AgentSpan` objects [deepeval/integrations/crewai/handler.py:29]().
- **Tool Usage**: `ToolUsageStartedEvent` creates `ToolSpan` objects [deepeval/integrations/crewai/handler.py:31]().

**Subclassing Pattern:**
DeepEval provides `DeepEvalCrew`, `DeepEvalAgent`, and `DeepEvalLLM` which automatically attach metrics and collections to CrewAI objects [deepeval/integrations/crewai/subs.py:1-6](). It also uses monkey patching for `Crew.kickoff` and `Agent.execute_task` to inject `Observer` contexts [deepeval/integrations/crewai/wrapper.py:10-161]().

**CrewAI Code-to-Entity Mapping:**

```mermaid
graph LR
    subgraph "crewai Library Entities"
        ["crewai.crew.Crew"]
        ["crewai.agent.Agent"]
        ["crewai.tools.BaseTool"]
    end

    subgraph "deepeval.integrations.crewai.handler.CrewAIEventsListener"
        Listener["CrewAIEventsListener"]
        on_agent_start["on_agent_execution_started"]
        on_tool_start["on_tool_usage_started"]
    end

    subgraph "deepeval.tracing.types"
        Trace["Trace"]
        AgentSpan["AgentSpan"]
        ToolSpan["ToolSpan"]
    end

    ["crewai.crew.Crew"] --> Listener
    Listener --> Trace
    ["crewai.agent.Agent"] --> on_agent_start
    on_agent_start --> AgentSpan
    ["crewai.tools.BaseTool"] --> on_tool_start
    on_tool_start --> ToolSpan
```
Sources: [deepeval/integrations/crewai/handler.py:90-205](), [deepeval/integrations/crewai/wrapper.py:10-161]()

---

## OpenTelemetry-Based Integrations (AgentCore, Strands, Google ADK)

DeepEval uses a unified OpenTelemetry (OTel) instrumentation pattern for frameworks like AWS Bedrock AgentCore, Strands, and Google ADK.

### Span Classification
The `AgentCore` instrumentator classifies OTel spans into DeepEval span types using operation names and attributes [deepeval/integrations/agentcore/instrumentator.py:136-169]():
- **Agent**: Names like `invoke_agent` or attributes like `gen_ai.agent.name`.
- **LLM**: Names like `chat`, `generate_content`, or `invoke_model`.
- **Tool**: Names like `execute_tool` or `gen_ai.tool.name`.

### Data Extraction
The `_extract_messages` function parses `gen_ai.*` events (used by Strands) and framework-specific attributes to pull input/output text and tool calls [deepeval/integrations/agentcore/instrumentator.py:216-250]().

Sources: [deepeval/integrations/agentcore/instrumentator.py:1-250]()

---

## OpenAI Agents Integration

DeepEval supports the `openai-agents` framework via the `DeepEvalTracingProcessor` [deepeval/openai_agents/callback_handler.py:55]().

### DeepEvalTracingProcessor
This processor implements the `TracingProcessor` interface from the `agents` library.
- **Trace Management**: `on_trace_start` begins a new DeepEval trace using the OpenAI `trace_uuid` [deepeval/openai_agents/callback_handler.py:62-73]().
- **Span Kind Mapping**: Maps OpenAI Agent span data (e.g., `GenerationSpanData`, `FunctionSpanData`) to DeepEval span types using `get_span_kind()` [deepeval/openai_agents/callback_handler.py:145-173]().
- **Property Extraction**: Specialized extractors in `deepeval/openai_agents/extractors.py` pull token usage, model configurations, and tool calls from OpenAI response objects [deepeval/openai_agents/extractors.py:60-82]().

### Patching and Custom Agents
DeepEval patches the `AgentRunner` to inject an `_ObservedModel` that automatically wraps LLM calls in `Observer` contexts [deepeval/openai_agents/patch.py:129-169](). Users can use `DeepEvalAgent` to directly attach metrics to their agents [deepeval/openai_agents/agent.py:24-34]().

Sources: [deepeval/openai_agents/callback_handler.py:55-117](), [deepeval/openai_agents/patch.py:129-210](), [deepeval/openai_agents/extractors.py:60-145]()

---

## Framework Adapter Patterns

DeepEval uses several common patterns to ensure framework compatibility:

| Pattern | Implementation | Purpose |
|:---|:---|:---|
| **Lazy Initialization** | `_ensure_trace()` in LangChain [deepeval/integrations/langchain/callback.py:135]() | Prevents trace creation during object instantiation, ensuring traces are bound to the correct execution thread. |
| **Monkey Patching** | `patch_default_agent_run_single_turn()` [deepeval/openai_agents/patch.py:210]() | Intercepts internal framework functions when native event/callback systems are insufficient. |
| **Context Bridging** | `init_clock_bridge()` [deepeval/integrations/agentcore/instrumentator.py:101]() | Aligns Python's `perf_counter()` with OTEL's epoch nanoseconds for accurate timing. |
| **Safe Imports** | `try...except ImportError` [deepeval/integrations/langchain/callback.py:46-67]() | Ensures the library remains functional even if optional framework dependencies are missing. |

Sources: [deepeval/integrations/langchain/callback.py:135-180](), [deepeval/openai_agents/patch.py:210-216](), [deepeval/integrations/agentcore/instrumentator.py:101]()

---

# Page: OpenTelemetry Integration

# OpenTelemetry Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/integrations/agentcore/__init__.py](deepeval/integrations/agentcore/__init__.py)
- [deepeval/integrations/agentcore/instrumentator.py](deepeval/integrations/agentcore/instrumentator.py)
- [deepeval/integrations/agentcore/otel.py](deepeval/integrations/agentcore/otel.py)
- [deepeval/integrations/google_adk/otel.py](deepeval/integrations/google_adk/otel.py)
- [deepeval/integrations/openinference/__init__.py](deepeval/integrations/openinference/__init__.py)
- [deepeval/integrations/openinference/instrumentator.py](deepeval/integrations/openinference/instrumentator.py)
- [deepeval/integrations/openinference/otel.py](deepeval/integrations/openinference/otel.py)
- [deepeval/integrations/pydantic_ai/README.md](deepeval/integrations/pydantic_ai/README.md)
- [deepeval/integrations/pydantic_ai/__init__.py](deepeval/integrations/pydantic_ai/__init__.py)
- [deepeval/integrations/pydantic_ai/instrumentator.py](deepeval/integrations/pydantic_ai/instrumentator.py)
- [deepeval/integrations/pydantic_ai/otel.py](deepeval/integrations/pydantic_ai/otel.py)
- [deepeval/integrations/strands/instrumentator.py](deepeval/integrations/strands/instrumentator.py)
- [deepeval/model_integrations/utils.py](deepeval/model_integrations/utils.py)
- [deepeval/openai/extractors.py](deepeval/openai/extractors.py)
- [deepeval/openai/patch.py](deepeval/openai/patch.py)
- [deepeval/openai/utils.py](deepeval/openai/utils.py)
- [deepeval/tracing/__init__.py](deepeval/tracing/__init__.py)
- [deepeval/tracing/api.py](deepeval/tracing/api.py)
- [deepeval/tracing/context.py](deepeval/tracing/context.py)
- [deepeval/tracing/integrations.py](deepeval/tracing/integrations.py)
- [deepeval/tracing/otel/context_aware_processor.py](deepeval/tracing/otel/context_aware_processor.py)
- [deepeval/tracing/otel/exporter.py](deepeval/tracing/otel/exporter.py)
- [deepeval/tracing/otel/utils.py](deepeval/tracing/otel/utils.py)
- [deepeval/tracing/trace_context.py](deepeval/tracing/trace_context.py)
- [deepeval/tracing/tracing.py](deepeval/tracing/tracing.py)
- [deepeval/tracing/types.py](deepeval/tracing/types.py)
- [deepeval/tracing/utils.py](deepeval/tracing/utils.py)
- [tests/test_core/test_tracing/example_e2e_trace_evals.py](tests/test_core/test_tracing/example_e2e_trace_evals.py)
- [tests/test_integrations/test_agentcore/test_span_interceptor.py](tests/test_integrations/test_agentcore/test_span_interceptor.py)
- [tests/test_integrations/test_anthropic/conftest.py](tests/test_integrations/test_anthropic/conftest.py)
- [tests/test_integrations/test_exporter/readable_spans.py](tests/test_integrations/test_exporter/readable_spans.py)
- [tests/test_integrations/test_exporter/test_pydantic_ai.py](tests/test_integrations/test_exporter/test_pydantic_ai.py)
- [tests/test_integrations/test_googleadk/test_span_interceptor.py](tests/test_integrations/test_googleadk/test_span_interceptor.py)
- [tests/test_integrations/test_openai/test_tool_call_flow_completion.py](tests/test_integrations/test_openai/test_tool_call_flow_completion.py)
- [tests/test_integrations/test_openai/test_tool_call_flow_response.py](tests/test_integrations/test_openai/test_tool_call_flow_response.py)
- [tests/test_integrations/test_pydanticai/test_span_interceptor.py](tests/test_integrations/test_pydanticai/test_span_interceptor.py)
- [tests/test_integrations/test_strands/test_span_interceptor.py](tests/test_integrations/test_strands/test_span_interceptor.py)

</details>



## Purpose and Scope

DeepEval's OpenTelemetry (OTEL) integration layer enables the framework to consume and process distributed traces from external systems that emit OTEL-compliant spans. The primary use case is integrating with instrumented agent frameworks like `pydantic-ai`, `AgentCore`, and `Strands`, allowing DeepEval to automatically capture and evaluate agent executions without manual instrumentation.

The OTEL integration converts `ReadableSpan` objects from the OpenTelemetry SDK into DeepEval's internal span types (`LlmSpan`, `AgentSpan`, `ToolSpan`, etc.) and organizes them into trace hierarchies. This enables component-level evaluation of complex LLM applications already instrumented with OpenTelemetry.

## Architecture Overview

The OpenTelemetry integration bridges the OTEL ecosystem with DeepEval's tracing system through an exporter-based architecture.

### System Entity Mapping

This diagram maps OpenTelemetry entities to DeepEval code entities during the trace export process.

```mermaid
graph TB
    subgraph "OpenTelemetry Space"
        RS["ReadableSpan<br/>(opentelemetry.sdk.trace.export)"]
        SC["SpanContext<br/>(opentelemetry.trace)"]
    end
    
    subgraph "DeepEval Code Entities"
        CSE["ConfidentSpanExporter<br/>(deepeval.tracing.otel.exporter)"]
        BSW["BaseSpanWrapper<br/>(deepeval.tracing.otel.exporter)"]
        BS["BaseSpan Subclasses<br/>(deepeval.tracing.types)"]
        TM["TraceManager<br/>(deepeval.tracing.tracing)"]
        PEB["perf_epoch_bridge<br/>(deepeval.tracing.perf_epoch_bridge)"]
    end
    
    RS --> CSE
    CSE --> PEB
    CSE --> BSW
    BSW --> BS
    BS --> TM
    
    style RS stroke-dasharray: 5 5
    style SC stroke-dasharray: 5 5
```

**Sources:** [deepeval/tracing/otel/exporter.py:96-162](), [deepeval/tracing/perf_epoch_bridge.py:1-54]()

## ConfidentSpanExporter

The `ConfidentSpanExporter` class [deepeval/tracing/otel/exporter.py:96]() is the core implementation of OpenTelemetry's `SpanExporter` interface. It receives batches of `ReadableSpan` objects, converts them to DeepEval's internal span representations, and adds them to the `trace_manager`.

### Export Pipeline

The `export()` method [deepeval/tracing/otel/exporter.py:117-250]() orchestrates the transformation:

1.  **Context Detection**: Checks if the exporter is running inside an active `@observe` or `with trace(...)` block using `current_trace_context.get()` [deepeval/tracing/otel/exporter.py:136-137](). If so, it merges OTel spans into the existing trace.
2.  **Forest Construction**: Groups spans by `trace_id` using `_build_span_forest()` [deepeval/tracing/otel/exporter.py:821-878]().
3.  **Span Conversion**: Converts each `ReadableSpan` to a `BaseSpanWrapper` containing a typed `BaseSpan` via `_convert_readable_span_to_base_span()` [deepeval/tracing/otel/exporter.py:343-400]().
4.  **Trace Management**: Retrieves or starts traces in the `trace_manager` using the span's `trace_uuid` [deepeval/tracing/otel/exporter.py:169-175]().
5.  **Attribute Application**: Sets trace-level attributes (name, tags, metadata, user_id) from the wrapper [deepeval/tracing/otel/exporter.py:182-250]().
6.  **Finalization**: If a `_test_run_id` is provided, it calls `post_test_run()` [deepeval/tracing/otel/utils.py:440-488]() to associate traces with an evaluation run [deepeval/tracing/otel/exporter.py:231-240]().

**Sources:** [deepeval/tracing/otel/exporter.py:117-250](), [deepeval/tracing/otel/utils.py:440-488]()

## Span Type Detection and Conversion

The method `prepare_boilerplate_base_span()` [deepeval/tracing/otel/exporter.py:548-778]() determines the appropriate DeepEval span class based on OTEL attributes.

### Logic Flow for Span Classification

```mermaid
graph TD
    Span["ReadableSpan"] --> AttrCheck{"Check 'confident.span.type'"}
    AttrCheck -->|LLM| LLM["LlmSpan"]
    AttrCheck -->|Agent| AG["AgentSpan"]
    AttrCheck -->|Tool| TL["ToolSpan"]
    AttrCheck -->|Retriever| RT["RetrieverSpan"]
    AttrCheck -->|None| GenAI{"Check 'gen_ai.operation.name'"}
    
    GenAI -->|chat/generate| LLM
    GenAI -->|None| ToolCheck{"Check 'gen_ai.tool.name'"}
    ToolCheck -->|Present| TL
    ToolCheck -->|None| Base["BaseSpan"]

    style Span stroke-dasharray: 5 5
```

**Sources:** [deepeval/tracing/otel/exporter.py:548-778](), [deepeval/tracing/otel/utils.py:14-15]()

### Attribute Extraction Utilities

DeepEval provides several utilities in `deepeval/tracing/otel/utils.py` to parse standard GenAI and framework-specific attributes:

*   **`check_llm_input_from_gen_ai_attributes`**: Parses `gen_ai.input.messages` and `gen_ai.system_instructions` from the span attributes [deepeval/tracing/otel/utils.py:130-181]().
*   **`_flatten_input`**: Normalizes message lists, specifically handling `pydantic-ai` parts like `text`, `thinking`, and `tool_call` [deepeval/tracing/otel/utils.py:198-251]().
*   **`to_hex_string`**: Converts integer trace/span IDs to the hex string format required by DeepEval [deepeval/tracing/otel/utils.py:41-55]().
*   **`set_trace_time`**: Calculates trace start/end times based on the root span with the largest duration [deepeval/tracing/otel/utils.py:57-90]().
*   **`stash_pending_metrics` / `pop_pending_metrics`**: A thread-safe side-channel for passing non-primitive `BaseMetric` objects from an interceptor to the exporter [deepeval/tracing/otel/utils.py:27-38]().

**Sources:** [deepeval/tracing/otel/utils.py:41-251](), [deepeval/tracing/otel/utils.py:27-38]()

## Framework Integrations

### Pydantic AI Integration

DeepEval provides a specialized `DeepEvalInstrumentationSettings` [deepeval/integrations/pydantic_ai/instrumentator.py:126]() that wires the OTEL pipeline for Pydantic AI agents.

*   **`SpanInterceptor`**: A `SpanProcessor` [deepeval/integrations/pydantic_ai/instrumentator.py:255]() that executes `on_start` [deepeval/integrations/pydantic_ai/instrumentator.py:270]() to create placeholders in DeepEval's `trace_manager`.
*   **`ContextAwareSpanProcessor`**: Routes spans to either the local `ConfidentSpanExporter` (for test mode) or a remote OTLP endpoint [deepeval/tracing/otel/context_aware_processor.py:45]().
*   **Parenthood Resolution**: The `_resolve_parent_uuid` [deepeval/tracing/otel/exporter.py:54-70]() function ensures that OTel roots started inside a DeepEval `@observe` block re-parent onto the logical DeepEval parent.

**Sources:** [deepeval/integrations/pydantic_ai/instrumentator.py:126-300](), [deepeval/tracing/otel/exporter.py:54-70]()

### AgentCore and Strands Instrumentation

Similar to Pydantic AI, integrations for AgentCore and Strands utilize specialized instrumentators:

*   **AgentCore**: The `instrument_agentcore` function [deepeval/integrations/agentcore/otel.py:44]() sets up an `AgentCoreSpanInterceptor` to classify spans and enrich them with `confident.*` attributes [deepeval/integrations/agentcore/instrumentator.py:121]().
*   **Strands**: The `instrument_strands` function [deepeval/integrations/strands/otel.py:43]() uses a `StrandsSpanInterceptor` to map Strands-specific execution metadata to DeepEval's span hierarchy [deepeval/integrations/strands/instrumentator.py:122]().

**Sources:** [deepeval/integrations/agentcore/instrumentator.py:121](), [deepeval/integrations/strands/instrumentator.py:122]()

### OpenInference Support

The `OpenInference` integration [deepeval/integrations/openinference/instrumentator.py:123]() provides specialized extraction for spans following the OpenInference semantic conventions.

*   **`_get_span_kind`**: Maps `openinference.span.kind` (AGENT, CHAIN, LLM, TOOL, RETRIEVER) to DeepEval internal span types [deepeval/integrations/openinference/instrumentator.py:73-89]().
*   **`_extract_messages`**: Specifically handles the indexed attributes (e.g., `llm.input_messages.N.message.role`) common in OpenInference-compliant tracers [deepeval/integrations/openinference/instrumentator.py:92-179]().

**Sources:** [deepeval/integrations/openinference/instrumentator.py:73-179]()

## Time Synchronization

OpenTelemetry uses Unix epoch nanoseconds, whereas DeepEval's `TraceManager` uses `perf_counter` seconds. The `perf_epoch_bridge` [deepeval/tracing/perf_epoch_bridge.py:1-54]() resolves this.

1.  **`init_clock_bridge`**: Captures the offset between `time.time_ns()` and `time.perf_counter_ns()` [deepeval/tracing/perf_epoch_bridge.py:26-34]().
2.  **Conversion**: `ConfidentSpanExporter` uses `epoch_nanos_to_perf_seconds()` [deepeval/tracing/perf_epoch_bridge.py:36-41]() to normalize `ReadableSpan` timestamps before creating internal spans [deepeval/tracing/otel/exporter.py:726-727]().

**Sources:** [deepeval/tracing/perf_epoch_bridge.py:1-54](), [deepeval/tracing/otel/exporter.py:100]()

---

# Page: Traced Evaluation and Metrics

# Traced Evaluation and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/integrations/pydantic_ai/__init__.py](deepeval/integrations/pydantic_ai/__init__.py)
- [deepeval/integrations/pydantic_ai/instrumentator.py](deepeval/integrations/pydantic_ai/instrumentator.py)
- [deepeval/integrations/pydantic_ai/otel.py](deepeval/integrations/pydantic_ai/otel.py)
- [deepeval/tracing/__init__.py](deepeval/tracing/__init__.py)
- [deepeval/tracing/api.py](deepeval/tracing/api.py)
- [deepeval/tracing/context.py](deepeval/tracing/context.py)
- [deepeval/tracing/integrations.py](deepeval/tracing/integrations.py)
- [deepeval/tracing/offline_evals/api.py](deepeval/tracing/offline_evals/api.py)
- [deepeval/tracing/offline_evals/span.py](deepeval/tracing/offline_evals/span.py)
- [deepeval/tracing/offline_evals/thread.py](deepeval/tracing/offline_evals/thread.py)
- [deepeval/tracing/offline_evals/trace.py](deepeval/tracing/offline_evals/trace.py)
- [deepeval/tracing/otel/exporter.py](deepeval/tracing/otel/exporter.py)
- [deepeval/tracing/otel/utils.py](deepeval/tracing/otel/utils.py)
- [deepeval/tracing/tracing.py](deepeval/tracing/tracing.py)
- [deepeval/tracing/types.py](deepeval/tracing/types.py)
- [deepeval/tracing/utils.py](deepeval/tracing/utils.py)
- [tests/test_core/test_drop_trace_and_span.py](tests/test_core/test_drop_trace_and_span.py)
- [tests/test_core/test_evaluation/test_execute/test_error_boundary.py](tests/test_core/test_evaluation/test_execute/test_error_boundary.py)
- [tests/test_core/test_threadpool_tracing.py](tests/test_core/test_threadpool_tracing.py)
- [tests/test_core/test_trace_memory_leak.py](tests/test_core/test_trace_memory_leak.py)
- [tests/test_core/test_tracing/example_e2e_trace_evals.py](tests/test_core/test_tracing/example_e2e_trace_evals.py)
- [tests/test_core/test_tracing/test_generators/test_fastapi_streaming_repro.py](tests/test_core/test_tracing/test_generators/test_fastapi_streaming_repro.py)
- [tests/test_core/test_tracing/test_integration/test_dataset_iterator.py](tests/test_core/test_tracing/test_integration/test_dataset_iterator.py)
- [tests/test_core/test_tracing/test_integration/test_execute_integration.py](tests/test_core/test_tracing/test_integration/test_execute_integration.py)
- [tests/test_integrations/test_exporter/readable_spans.py](tests/test_integrations/test_exporter/readable_spans.py)
- [tests/test_integrations/test_exporter/test_pydantic_ai.py](tests/test_integrations/test_exporter/test_pydantic_ai.py)

</details>



## Purpose and Scope

This page documents the technical implementation for evaluating traced applications using DeepEval metrics at both the span and trace levels. It covers the data flow from trace collection to metric execution, the association of traces with goldens during evaluation loops, and the structure of metric results within the tracing API.

For information about the `@observe` decorator and basic tracing concepts, see [Trace Manager and Observer (5.1)](). For span types and hierarchy, see [Span Types and Hierarchy (5.2)]().

## Overview

DeepEval supports evaluating traces with metrics through two primary mechanisms:
1.  **Span-level evaluation**: Metrics are attached to individual components (spans) via the `metrics` parameter in the `@observe` decorator [deepeval/tracing/tracing.py:821-825]().
2.  **Trace-level evaluation**: Metrics evaluate the entire trace as a single unit, typically using data provided via `update_current_trace` [deepeval/tracing/context.py:120-185]().

Traced evaluation integrates with the `EvaluationDataset.evals_iterator()` and `evaluate()` functions to allow automated testing of complex agentic and RAG pipelines [deepeval/tracing/tracing.py:212-213]().

**Sources:** [deepeval/tracing/tracing.py:212-213](), [deepeval/tracing/types.py:103-104](), [deepeval/tracing/types.py:197-198](), [deepeval/tracing/context.py:120-185]()

## Data Structures for Traced Metrics

Traced evaluation relies on several key data structures to bridge the gap between execution traces and evaluation test cases.

### TestCaseMetricPair
The `TestCaseMetricPair` class associates an `LLMTestCase` generated from trace data with the specific metrics intended to evaluate it [deepeval/tracing/types.py:212-217]().

### MetricData
When metrics are executed against a trace or span, the results are serialized into `MetricData` objects. These are then attached to the `BaseApiSpan` or `TraceApi` for persistence and visualization on Confident AI [deepeval/tracing/api.py:39-52]().

### Metric Collections
The `metric_collection` string attribute allows grouping metrics across different spans or traces, facilitating organized reporting in the Confident AI dashboard [deepeval/tracing/api.py:112](), [deepeval/tracing/api.py:163]().

**Sources:** [deepeval/tracing/types.py:212-217](), [deepeval/tracing/api.py:39-52](), [deepeval/tracing/api.py:112](), [deepeval/tracing/api.py:163]()

## Trace-to-Code Mapping: Evaluation Loop

The following diagram illustrates how the `TraceManager` handles the lifecycle of an evaluation run, mapping the logical "Evaluation Loop" to internal code entities.

### Trace Evaluation Data Flow
```mermaid
graph TD
    subgraph "Execution_Context"
        A["evaluate() / assert_test()"] -- "sets" --> B["EvalSession.evaluation_loop = True"]
        C["@observe_decorator"] -- "calls" --> D["trace_manager.start_new_trace()"]
    end

    subgraph "TraceManager_Entity_[deepeval/tracing/tracing.py]"
        D -- "stores trace in" --> E["active_traces: Dict[str, Trace]"]
        F["set_current_golden()"] -- "links trace to" --> G["eval_session.trace_uuid_to_golden"]
        H["trace_manager.end_trace()"] -- "moves to" --> I["eval_session.traces_to_evaluate"]
    end

    subgraph "Metric_Execution_Space"
        I -- "iterated by" --> J["execute_agentic_test_cases()"]
        J -- "extracts" --> K["TestCaseMetricPair [deepeval/tracing/types.py]"]
        K -- "evaluated by" --> L["measure_metrics_with_indicator()"]
    end

    L -- "results stored in" --> M["MetricData [deepeval/tracing/api.py]"]
```
**Sources:** [deepeval/tracing/tracing.py:170-213](), [deepeval/tracing/api.py:39-52](), [deepeval/tracing/types.py:50-73]()

## Span-Level vs Trace-Level Evaluation

### Span-Level Evaluation
Metrics attached to a span via `@observe` target the specific logic of that component. When the span finishes, DeepEval captures the `input` and `output` of the decorated function and uses them as the `input` and `actual_output` of an internal `LLMTestCase` [deepeval/tracing/tracing.py:821-840]().

*   **Implementation**: The `BaseSpan` class contains a `metrics` field (List of `BaseMetric`) and a `metric_collection` field [deepeval/tracing/types.py:103-104]().
*   **Context Injection**: Users can provide additional evaluation parameters (like `retrieval_context` or `expected_output`) using `update_current_span()` [deepeval/tracing/context.py:64-118]().

### Trace-Level Evaluation
Trace-level evaluation treats the entire execution path as one black box. Metrics are typically applied to the root span or the trace object itself.

*   **Implementation**: The `Trace` class mirrors the `BaseSpan` metrics fields [deepeval/tracing/types.py:197-198]().
*   **Context Injection**: `update_current_trace()` is used to set top-level evaluation data like the final `output` or the overall `expected_output` [deepeval/tracing/context.py:120-185]().

**Sources:** [deepeval/tracing/types.py:103-104](), [deepeval/tracing/types.py:197-198](), [deepeval/tracing/context.py:64-118](), [deepeval/tracing/context.py:120-185]()

## Offline Evaluations

DeepEval provides helper functions for evaluating existing traces, threads, or spans after they have been recorded. These functions are useful for back-testing or manual evaluation workflows.

### evaluate_span, evaluate_trace, evaluate_thread
These functions allow passing a collection of metrics to a specific tracing entity.
*   `evaluate_span`: Evaluates a specific `BaseSpan` [deepeval/tracing/offline_evals/span.py]().
*   `evaluate_trace`: Evaluates an entire `Trace` [deepeval/tracing/offline_evals/trace.py]().
*   `evaluate_thread`: Evaluates a conversation thread [deepeval/tracing/offline_evals/thread.py]().

**Sources:** [deepeval/tracing/__init__.py:21](), [deepeval/tracing/offline_evals/span.py](), [deepeval/tracing/offline_evals/trace.py](), [deepeval/tracing/offline_evals/thread.py]()

## Metric Execution Pipeline

The execution of metrics on traces is deferred until the completion of the application logic. This ensures that the tracing overhead does not interfere with the latency of the system being measured.

### Code Entity Association: Metric Extraction
```mermaid
classDiagram
    class TraceManager {
        +EvalSession eval_session
        +Dict[str, Trace] active_traces
    }
    class EvalSession {
        +List[Trace] traces_to_evaluate
        +Dict[str, Golden] trace_uuid_to_golden
    }
    class Trace {
        +str uuid
        +List[BaseSpan] root_spans
        +List[BaseMetric] metrics
    }
    class BaseSpan {
        +str uuid
        +List[BaseMetric] metrics
        +LLMTestCase llm_test_case
    }
    class TestCaseMetricPair {
        +LLMTestCase test_case
        +List[BaseMetric] metrics
    }

    TraceManager "1" *-- "1" EvalSession : manages [deepeval/tracing/tracing.py]
    EvalSession "1" *-- "many" Trace : contains [deepeval/tracing/types.py]
    Trace "1" *-- "many" BaseSpan : contains [deepeval/tracing/types.py]
    TraceManager ..> TestCaseMetricPair : creates during eval [deepeval/tracing/types.py]
```
**Sources:** [deepeval/tracing/tracing.py:170-213](), [deepeval/tracing/types.py:87-126](), [deepeval/tracing/types.py:182-210](), [deepeval/tracing/types.py:212-217]()

### Execution Flow
1.  **Trace Collection**: As the application runs, `TraceManager` collects `Trace` objects in `active_traces` [deepeval/tracing/tracing.py:173]().
2.  **Trace Storage**: Upon `end_trace()`, if `eval_session.evaluation_loop` is `True`, the trace is appended to `eval_session.traces_to_evaluate` [deepeval/tracing/tracing.py:348-355]().
3.  **Metric Aggregation**: The evaluation engine iterates through all traces and spans, extracting any attached `metrics`. It constructs `LLMTestCase` objects using the span/trace attributes (input, output, context, etc.) [deepeval/tracing/otel/utils.py:91-126]().
4.  **Result Attachment**: The resulting scores and reasons are converted to `MetricData` and injected back into the trace/span API models for upload to Confident AI [deepeval/tracing/api.py:113](), [deepeval/tracing/api.py:164]().

**Sources:** [deepeval/tracing/tracing.py:173](), [deepeval/tracing/tracing.py:348-355](), [deepeval/tracing/otel/utils.py:91-126](), [deepeval/tracing/api.py:113](), [deepeval/tracing/api.py:164]()

## Evaluation Loop with evals_iterator

The `evals_iterator` is a specialized generator used within `EvaluationDataset` to facilitate traced evaluation.

| Step | Component | Action |
| :--- | :--- | :--- |
| 1 | `EvaluationDataset` | Calls `trace_manager.eval_session.evaluation_loop = True` [deepeval/tracing/tracing.py:212]() |
| 2 | `TraceManager` | Tracks the order of traces in `eval_session.traces_to_evaluate_order` [deepeval/tracing/types.py:53-73]() |
| 3 | `TraceManager` | Maps `trace_uuid` to the active `Golden` record [deepeval/tracing/tracing.py:173]() |

**Sources:** [deepeval/tracing/tracing.py:173](), [deepeval/tracing/tracing.py:212](), [deepeval/tracing/types.py:53-73]()

---

# Page: Production Monitoring

# Production Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/annotation/__init__.py](deepeval/annotation/__init__.py)
- [deepeval/annotation/annotation.py](deepeval/annotation/annotation.py)
- [deepeval/annotation/api.py](deepeval/annotation/api.py)
- [deepeval/integrations/pydantic_ai/__init__.py](deepeval/integrations/pydantic_ai/__init__.py)
- [deepeval/integrations/pydantic_ai/instrumentator.py](deepeval/integrations/pydantic_ai/instrumentator.py)
- [deepeval/integrations/pydantic_ai/otel.py](deepeval/integrations/pydantic_ai/otel.py)
- [deepeval/tracing/__init__.py](deepeval/tracing/__init__.py)
- [deepeval/tracing/api.py](deepeval/tracing/api.py)
- [deepeval/tracing/context.py](deepeval/tracing/context.py)
- [deepeval/tracing/integrations.py](deepeval/tracing/integrations.py)
- [deepeval/tracing/otel/exporter.py](deepeval/tracing/otel/exporter.py)
- [deepeval/tracing/otel/utils.py](deepeval/tracing/otel/utils.py)
- [deepeval/tracing/tracing.py](deepeval/tracing/tracing.py)
- [deepeval/tracing/types.py](deepeval/tracing/types.py)
- [deepeval/tracing/utils.py](deepeval/tracing/utils.py)
- [tests/test_confident/test_annotation.py](tests/test_confident/test_annotation.py)
- [tests/test_core/test_tracing/example_e2e_trace_evals.py](tests/test_core/test_tracing/example_e2e_trace_evals.py)
- [tests/test_integrations/test_exporter/readable_spans.py](tests/test_integrations/test_exporter/readable_spans.py)
- [tests/test_integrations/test_exporter/test_pydantic_ai.py](tests/test_integrations/test_exporter/test_pydantic_ai.py)

</details>



## Purpose and Scope

This document covers DeepEval's production monitoring capabilities, which enable you to automatically capture, post, and evaluate LLM application traces in production environments. Production monitoring extends the tracing system to support non-blocking, asynchronous trace collection with configurable sampling, rate limiting, and flush behavior suitable for high-throughput production workloads.

For information about setting up tracing and the `@observe` decorator, see [Trace Manager and Observer](#5.1). For running evaluations on collected traces, see [Traced Evaluation and Metrics](#5.5).

---

## System Architecture

Production monitoring in DeepEval operates through an asynchronous trace posting pipeline that ensures minimal performance impact on your application while reliably delivering trace data to Confident AI for storage and evaluation.

### Trace Posting Pipeline

```mermaid
graph TB
    subgraph "Application Layer"
        App["Your LLM Application"]
        Observe["@observe decorated functions"]
        PydanticAI["DeepEvalInstrumentationSettings"]
    end
    
    subgraph "Trace Collection"
        TraceManager["TraceManager<br/>(singleton instance)"]
        ActiveTraces["active_traces: Dict[str, Trace]"]
        Queue["_trace_queue: queue.Queue"]
    end
    
    subgraph "Async Processing"
        WorkerThread["_worker_thread<br/>(daemon or non-daemon)"]
        RateLimit["Rate Limiter<br/>(_min_interval: 0.2s)"]
        InFlight["_in_flight_tasks<br/>(async task set)"]
    end
    
    subgraph "Sampling & Filtering"
        SamplingCheck{"Sampling Rate<br/>Check"}
        EnvCheck{"Environment<br/>Valid?"}
    end
    
    subgraph "API Layer"
        TraceAPI["create_trace_api()<br/>Serialization"]
        ConfidentAPI["Confident AI<br/>POST /traces"]
    end
    
    App --> Observe
    App --> PydanticAI
    Observe --> TraceManager
    PydanticAI --> TraceManager
    TraceManager --> ActiveTraces
    TraceManager --> Queue
    
    Queue --> WorkerThread
    WorkerThread --> SamplingCheck
    SamplingCheck -->|"Pass"| EnvCheck
    SamplingCheck -->|"Fail"| Skip["Skip (logged)"]
    EnvCheck -->|"Valid"| RateLimit
    EnvCheck -->|"Invalid"| Error["Error (logged)"]
    
    RateLimit --> InFlight
    InFlight --> TraceAPI
    TraceAPI --> ConfidentAPI
    
    ConfidentAPI -->|"Success"| Log["Success Log<br/>(if verbose)"]
    ConfidentAPI -->|"Error"| ErrLog["Error Log"]
```

**Sources:** [deepeval/tracing/tracing.py:171-212](), [deepeval/tracing/tracing.py:383-432](), [deepeval/tracing/tracing.py:434-549](), [deepeval/integrations/pydantic_ai/instrumentator.py:162-212]()

---

## Configuration

### API Key Setup

Production monitoring requires a Confident AI API key. Set it either via environment variable or programmatically. The `TraceManager` handles the key internally for posting.

**Environment Variable:**
```bash
export CONFIDENT_API_KEY="confident_us_..."
```

**Programmatic Configuration:**
```python
from deepeval.tracing import trace_manager

# Set via helper (often used in OTel exporters)
from deepeval.confident.api import set_confident_api_key
set_confident_api_key("confident_us_...")
```

**Sources:** [deepeval/tracing/tracing.py:192-192](), [deepeval/tracing/otel/exporter.py:106-107]()

### Environment Configuration

The `environment` parameter determines the context in which traces are collected. DeepEval supports specific environment types defined in the `Environment` enum.

| Environment | Value | Use Case |
|------------|-------|----------|
| Production | `"production"` | Live production deployments |
| Development | `"development"` | Local development and debugging (Default) |
| Staging | `"staging"` | Pre-production testing |
| Testing | `"testing"` | CI/CD pipelines and automated testing |

```python
from deepeval.tracing import trace_manager

# Configure programmatically
trace_manager.environment = "production"
```

**Sources:** [deepeval/tracing/utils.py:17-21](), [deepeval/tracing/tracing.py:194-199]()

### Sampling Configuration

Sampling allows you to reduce the volume of traces posted to production by randomly selecting a percentage of traces. The `sampling_rate` is a float between 0.0 and 1.0.

```python
from deepeval.tracing import trace_manager

# Sample 25% of traces
trace_manager.sampling_rate = 0.25
```

The sampling decision is made in `_should_sample_trace()` using `random.random()`.

**Sources:** [deepeval/tracing/tracing.py:201-202](), [deepeval/tracing/tracing.py:371-381]()

### Flush Behavior

By default, the trace posting worker thread runs as a daemon, which means it terminates immediately when your application exits. Enable flush mode to ensure all traces are posted before shutdown:

```bash
export CONFIDENT_TRACE_FLUSH=1
```

When flush is enabled:
- The worker thread runs as a **non-daemon** thread (`self._daemon = False`).
- An `atexit` handler `_warn_on_exit` monitors unprocessed traces.
- A synchronous `flush_traces()` method drains the queue.

**Sources:** [deepeval/tracing/tracing.py:188-189](), [deepeval/tracing/tracing.py:215-224](), [deepeval/tracing/tracing.py:551-596]()

---

## Trace Posting Lifecycle

### End-to-End Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant TM as TraceManager
    participant Q as Queue
    participant WT as Worker Thread
    participant API as Confident AI API
    
    App->>TM: end_trace(trace_uuid)
    TM->>TM: post_trace(trace)
    TM->>TM: _should_sample_trace()
    
    alt Sampling passed
        TM->>Q: queue.put(trace)
        TM->>WT: _ensure_worker_thread_running()
        
        Note over WT: Async event loop
        loop While main thread alive or work remains
            WT->>Q: queue.get(timeout=1.0)
            WT->>WT: Rate limit check<br/>(min 0.2s interval)
            WT->>WT: create_trace_api(trace)
            WT->>API: POST /traces
            
            alt Success
                API-->>WT: 200 OK
            else Error
                API-->>WT: Log error
            end
        end
    else Sampling failed
        TM->>TM: Log skip
    end
```

**Sources:** [deepeval/tracing/tracing.py:328-369](), [deepeval/tracing/tracing.py:411-432](), [deepeval/tracing/tracing.py:434-549]()

### Trace Serialization

Before posting, traces are converted from the internal `Trace` object to a serializable `TraceApi` object. This process categorizes spans into specific types for the platform.

```mermaid
graph TB
    Trace["Trace<br/>(internal model)"]
    CreateAPI["create_trace_api()"]
    TraceAPI["TraceApi<br/>(API model)"]
    
    subgraph "Span Processing"
        SpanStack["Iterative span stack"]
        ConvertSpan["_convert_span_to_api_span()"]
        BaseAPI["BaseApiSpan"]
    end
    
    subgraph "Categorization"
        AgentSpans["agentSpans: List[BaseApiSpan]"]
        LlmSpans["llmSpans: List[BaseApiSpan]"]
        RetrieverSpans["retrieverSpans: List[BaseApiSpan]"]
        ToolSpans["toolSpans: List[BaseApiSpan]"]
        BaseSpans["baseSpans: List[BaseApiSpan]"]
    end
    
    Trace --> CreateAPI
    CreateAPI --> SpanStack
    SpanStack --> ConvertSpan
    ConvertSpan --> BaseAPI
    
    BaseAPI -->|"type == SpanType.AGENT"| AgentSpans
    BaseAPI -->|"type == SpanType.LLM"| LlmSpans
    BaseAPI -->|"type == SpanType.RETRIEVER"| RetrieverSpans
    BaseAPI -->|"type == SpanType.TOOL"| ToolSpans
    BaseAPI -->|"else"| BaseSpans
    
    AgentSpans --> TraceAPI
    LlmSpans --> TraceAPI
    RetrieverSpans --> TraceAPI
    ToolSpans --> TraceAPI
    BaseSpans --> TraceAPI
```

**Sources:** [deepeval/tracing/tracing.py:626-703](), [deepeval/tracing/tracing.py:705-792](), [deepeval/tracing/api.py:124-173]()

---

## Online Evaluations

Online evaluations allow running metrics on traces as they are collected in production.

### OpenTelemetry Integration

DeepEval provides the `ConfidentSpanExporter` to bridge OpenTelemetry (OTel) spans to the Confident AI platform. This is critical for monitoring applications built with frameworks like Pydantic AI or LangChain that emit OTel data.

**Natural Language to Code Entity Mapping:**

```mermaid
graph LR
    subgraph "Natural Language Space"
        OnlineEval["Online Evaluation"]
        TracePost["Trace Posting"]
        Feedback["Human Feedback"]
    end

    subgraph "Code Entity Space"
        Exporter["ConfidentSpanExporter<br/>deepeval/tracing/otel/exporter.py"]
        Instrumentation["DeepEvalInstrumentationSettings<br/>deepeval/integrations/pydantic_ai/instrumentator.py"]
        Annotator["send_annotation<br/>deepeval/annotation/annotation.py"]
        API["TraceApi<br/>deepeval/tracing/api.py"]
    end

    OnlineEval -.-> Exporter
    TracePost -.-> Exporter
    TracePost -.-> API
    Feedback -.-> Annotator
```

**Sources:** [deepeval/tracing/otel/exporter.py:96-110](), [deepeval/integrations/pydantic_ai/instrumentator.py:126-173](), [deepeval/annotation/annotation.py:10-30]()

### Human Feedback Annotation

Human feedback (annotations) can be sent to Confident AI to label traces with user sentiment or correctness. The `send_annotation` function allows posting these labels asynchronously.

```python
from deepeval.annotation import send_annotation

send_annotation(
    trace_uuid="trace_123",
    content="The response was very helpful!",
    annotation_type="user_feedback",
    user_id="user_789"
)
```

**Sources:** [deepeval/annotation/annotation.py:10-30](), [deepeval/annotation/api.py:11-20]()

---

## Implementation Details

### Metric Collection and Threading

The `TraceManager` tracks metadata such as `thread_id` and `user_id` to allow for session-based monitoring.

| Entity | Parameter | Role |
|--------|-----------|------|
| `Trace` | `thread_id` | Groups multiple traces into a single conversation thread. |
| `Trace` | `user_id` | Associates traces with a specific end-user. |
| `Trace` | `metric_collection` | Identifies which set of online metrics should run on this trace. |

**Sources:** [deepeval/tracing/types.py:182-201](), [deepeval/tracing/api.py:124-149]()

### Asynchronous Trace Worker

The worker thread implements a rate limiter to avoid overwhelming the Confident AI API. It ensures a minimum interval of 0.2 seconds between posts.

```python
# Internal worker logic
while True:
    trace = self._trace_queue.get()
    current_time = perf_counter()
    elapsed = current_time - self._last_post_time
    if elapsed < self._min_interval:
        time.sleep(self._min_interval - elapsed)
    
    # Execute API call
    self._last_post_time = perf_counter()
```

**Sources:** [deepeval/tracing/tracing.py:182-183](), [deepeval/tracing/tracing.py:434-549]()

---

# Page: LLM Provider Integration

# LLM Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/models/base_model.py](deepeval/models/base_model.py)
- [deepeval/models/llms/amazon_bedrock_model.py](deepeval/models/llms/amazon_bedrock_model.py)
- [deepeval/models/llms/anthropic_model.py](deepeval/models/llms/anthropic_model.py)
- [deepeval/models/llms/azure_model.py](deepeval/models/llms/azure_model.py)
- [deepeval/models/llms/deepseek_model.py](deepeval/models/llms/deepseek_model.py)
- [deepeval/models/llms/gemini_model.py](deepeval/models/llms/gemini_model.py)
- [deepeval/models/llms/grok_model.py](deepeval/models/llms/grok_model.py)
- [deepeval/models/llms/kimi_model.py](deepeval/models/llms/kimi_model.py)
- [deepeval/models/llms/litellm_model.py](deepeval/models/llms/litellm_model.py)
- [deepeval/models/llms/local_model.py](deepeval/models/llms/local_model.py)
- [deepeval/models/llms/ollama_model.py](deepeval/models/llms/ollama_model.py)
- [deepeval/models/llms/openai_model.py](deepeval/models/llms/openai_model.py)
- [deepeval/models/llms/portkey_model.py](deepeval/models/llms/portkey_model.py)
- [deepeval/tracing/internal.py](deepeval/tracing/internal.py)

</details>



## Purpose and Scope

This document describes DeepEval's multi-provider LLM integration architecture, which enables users to evaluate LLM applications using various model providers (OpenAI, Azure, Anthropic, Google Gemini, Ollama, Amazon Bedrock, DeepSeek, etc.). It covers provider configuration, model initialization, and the abstraction layer that makes provider switching seamless.

For detailed documentation on the underlying base classes and capability detection, see [Model Abstractions](#6.1). For information on initialization logic and retry policies, see [Model Configuration and Initialization](#6.2).

---

## System Architecture

### Provider Integration Flow

The following diagram illustrates how user configuration flows through the CLI and settings into the unified model abstraction layer, associating system names with specific code entities.

**LLM Provider Initialization Flow**
```mermaid
graph TB
    User["User Code / CLI"]
    
    subgraph "Configuration Layer"
        CLI["deepeval/cli/main.py<br/>(set-openai, set-azure, etc.)"]
        Settings["Settings<br/>deepeval/config/settings.py"]
        ProviderSlug["ProviderSlug<br/>deepeval/constants.py"]
    end
    
    subgraph "Initialization Layer"
        InitModel["initialize_model()<br/>deepeval/metrics/utils.py"]
        RetryDecorator["create_retry_decorator()<br/>deepeval/models/retry_policy.py"]
    end
    
    subgraph "Base Abstractions"
        BaseLLM["DeepEvalBaseLLM<br/>deepeval/models/base_model.py"]
        ModelData["DeepEvalModelData<br/>deepeval/models/base_model.py"]
    end
    
    subgraph "Provider Implementations"
        GPT["GPTModel<br/>deepeval/models/llms/openai_model.py"]
        Azure["AzureOpenAIModel<br/>deepeval/models/llms/azure_model.py"]
        Anthropic["AnthropicModel<br/>deepeval/models/llms/anthropic_model.py"]
        Gemini["GeminiModel<br/>deepeval/models/llms/gemini_model.py"]
        Ollama["OllamaModel<br/>deepeval/models/llms/ollama_model.py"]
        Bedrock["AmazonBedrockModel<br/>deepeval/models/llms/amazon_bedrock_model.py"]
        DeepSeek["DeepSeekModel<br/>deepeval/models/llms/deepseek_model.py"]
        LiteLLM["LiteLLMModel<br/>deepeval/models/llms/litellm_model.py"]
    end
    
    User --> CLI
    User --> InitModel
    
    CLI --> Settings
    Settings --> InitModel
    ProviderSlug --> RetryDecorator
    
    InitModel --> BaseLLM
    BaseLLM --> ModelData
    
    BaseLLM --> GPT
    BaseLLM --> Azure
    BaseLLM --> Anthropic
    BaseLLM --> Gemini
    BaseLLM --> Ollama
    BaseLLM --> Bedrock
    BaseLLM --> DeepSeek
    BaseLLM --> LiteLLM
```

**Sources:** [deepeval/models/base_model.py:46-140](), [deepeval/models/llms/openai_model.py:45-141](), [deepeval/models/retry_policy.py:1-28](), [deepeval/constants.py:1-50]()

---

## Configuration Management

### CLI Configuration Commands

The CLI provides dedicated commands to configure each provider, which map to specific model implementation classes. These commands manage environment variables and settings used during instantiation.

| Command | Implementation Class | Configuration Keys (Settings) |
| :--- | :--- | :--- |
| `set-openai` | `GPTModel` | `OPENAI_API_KEY`, `OPENAI_MODEL_NAME` |
| `set-azure-openai` | `AzureOpenAIModel` | `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT` |
| `set-ollama` | `OllamaModel` | `OLLAMA_MODEL_NAME`, `LOCAL_MODEL_BASE_URL` |
| `set-gemini` | `GeminiModel` | `GOOGLE_API_KEY`, `GOOGLE_CLOUD_PROJECT` |
| `set-anthropic` | `AnthropicModel` | `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL_NAME` |
| `set-grok` | `GrokModel` | `GROK_API_KEY`, `GROK_MODEL_NAME` |
| `set-moonshot` | `KimiModel` | `MOONSHOT_API_KEY`, `MOONSHOT_MODEL_NAME` |
| `set-deepseek` | `DeepSeekModel` | `DEEPSEEK_API_KEY`, `DEEPSEEK_MODEL_NAME` |

**Sources:** [deepeval/models/llms/openai_model.py:57-105](), [deepeval/models/llms/azure_model.py:57-132](), [deepeval/models/llms/gemini_model.py:73-115](), [deepeval/models/llms/anthropic_model.py:44-87]()

### Secret Handling

Provider classes use `SecretStr` for API keys to ensure they are masked during logging and serialization [deepeval/models/llms/openai_model.py:86](). If keys are not provided during initialization, they are fetched from the `Settings` object [deepeval/models/llms/openai_model.py:88]().

---

## Provider Abstractions

### DeepEvalBaseLLM Interface

All LLM providers must inherit from `DeepEvalBaseLLM` [deepeval/models/base_model.py:46](). This base class defines the mandatory interface for generation and capability detection.

**Model Interface Bridge**
```mermaid
classDiagram
    class DeepEvalBaseLLM {
        <<abstract>>
        +name: str
        +load_model() DeepEvalBaseLLM*
        +generate(prompt, schema) str
        +a_generate(prompt, schema) str
        +supports_structured_outputs() bool
        +supports_multimodal() bool
    }
    class GPTModel {
        +retry_openai()
        +calculate_cost()
    }
    class AnthropicModel {
        +retry_anthropic()
        +_max_tokens: int
    }
    class GeminiModel {
        +project: str
        +location: str
        +should_use_vertexai() bool
    }

    DeepEvalBaseLLM <|-- GPTModel
    DeepEvalBaseLLM <|-- AnthropicModel
    DeepEvalBaseLLM <|-- GeminiModel
```

**Sources:** [deepeval/models/base_model.py:46-124](), [deepeval/models/llms/openai_model.py:45-141](), [deepeval/models/llms/gemini_model.py:31-150]()

### Supported Provider Matrix

| Provider | Class | Key Features |
| :--- | :--- | :--- |
| **OpenAI** | `GPTModel` | Structured outputs via `.parse()`, JSON mode, and multimodal array conversion [deepeval/models/llms/openai_model.py:161-195]() |
| **Azure** | `AzureOpenAIModel` | Azure AD token provider support and deployment-based routing [deepeval/models/llms/azure_model.py:74-124]() |
| **Anthropic** | `AnthropicModel` | Claude 3.x support with multimodal `generate_content` logic [deepeval/models/llms/anthropic_model.py:132-164]() |
| **Gemini** | `GeminiModel` | Dual support for Google GenAI and Vertex AI APIs [deepeval/models/llms/gemini_model.py:151-167]() |
| **Amazon Bedrock** | `AmazonBedrockModel` | Integration with AWS Bedrock Converse API and IAM credential chain [deepeval/models/llms/amazon_bedrock_model.py:167-193]() |
| **Ollama** | `OllamaModel` | Local execution support with automatic base64 image encoding for multimodal inputs [deepeval/models/llms/ollama_model.py:134-190]() |
| **LiteLLM** | `LiteLLMModel` | Unified routing for 100+ providers with built-in `tenacity` retry logic [deepeval/models/llms/litellm_model.py:131-191]() |

---

## Cost and Retry Management

### Token Cost Tracking
DeepEval tracks token usage and calculates costs based on `DeepEvalModelData` associated with each model name [deepeval/models/base_model.py:8-17](). Cost parameters are typically loaded from constants like `OPENAI_MODELS_DATA` or `ANTHROPIC_MODELS_DATA` [deepeval/models/llms/openai_model.py:105](), [deepeval/models/llms/anthropic_model.py:93]().

### Retry Policies
Each provider implementation uses a specialized retry decorator created via `create_retry_decorator` [deepeval/models/retry_policy.py:28](). These decorators handle rate limits and transient network errors using exponential backoff specific to the provider's SDK behavior.

- `retry_openai` for `GPTModel` [deepeval/models/llms/openai_model.py:32]()
- `retry_anthropic` for `AnthropicModel` [deepeval/models/llms/anthropic_model.py:24]()
- `retry_azure` for `AzureOpenAIModel` [deepeval/models/llms/azure_model.py:31]()
- `retry_bedrock` for `AmazonBedrockModel` [deepeval/models/llms/amazon_bedrock_model.py:28]()

For more details, see:
- [Model Abstractions](#6.1) — Detailed interface definitions and multimodal processing.
- [Model Configuration and Initialization](#6.2) — Advanced setup, auth, and cost tracking logic.

**Sources:** [deepeval/models/retry_policy.py:1-28](), [deepeval/models/llms/openai_model.py:32](), [deepeval/models/llms/constants.py:1-50]()

---

# Page: Model Abstractions

# Model Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.scripts/changelog/generate.py](.scripts/changelog/generate.py)
- [deepeval/integrations/hugging_face/__init__.py](deepeval/integrations/hugging_face/__init__.py)
- [deepeval/integrations/hugging_face/callback.py](deepeval/integrations/hugging_face/callback.py)
- [deepeval/models/answer_relevancy_model.py](deepeval/models/answer_relevancy_model.py)
- [deepeval/models/base_model.py](deepeval/models/base_model.py)
- [deepeval/models/detoxify_model.py](deepeval/models/detoxify_model.py)
- [deepeval/models/embedding_models/azure_embedding_model.py](deepeval/models/embedding_models/azure_embedding_model.py)
- [deepeval/models/embedding_models/local_embedding_model.py](deepeval/models/embedding_models/local_embedding_model.py)
- [deepeval/models/embedding_models/ollama_embedding_model.py](deepeval/models/embedding_models/ollama_embedding_model.py)
- [deepeval/models/embedding_models/openai_embedding_model.py](deepeval/models/embedding_models/openai_embedding_model.py)
- [deepeval/models/hallucination_model.py](deepeval/models/hallucination_model.py)
- [deepeval/models/llms/amazon_bedrock_model.py](deepeval/models/llms/amazon_bedrock_model.py)
- [deepeval/models/llms/anthropic_model.py](deepeval/models/llms/anthropic_model.py)
- [deepeval/models/llms/azure_model.py](deepeval/models/llms/azure_model.py)
- [deepeval/models/llms/constants.py](deepeval/models/llms/constants.py)
- [deepeval/models/llms/deepseek_model.py](deepeval/models/llms/deepseek_model.py)
- [deepeval/models/llms/gemini_model.py](deepeval/models/llms/gemini_model.py)
- [deepeval/models/llms/grok_model.py](deepeval/models/llms/grok_model.py)
- [deepeval/models/llms/kimi_model.py](deepeval/models/llms/kimi_model.py)
- [deepeval/models/llms/litellm_model.py](deepeval/models/llms/litellm_model.py)
- [deepeval/models/llms/local_model.py](deepeval/models/llms/local_model.py)
- [deepeval/models/llms/ollama_model.py](deepeval/models/llms/ollama_model.py)
- [deepeval/models/llms/openai_model.py](deepeval/models/llms/openai_model.py)
- [deepeval/models/llms/portkey_model.py](deepeval/models/llms/portkey_model.py)
- [deepeval/models/llms/utils.py](deepeval/models/llms/utils.py)
- [deepeval/models/summac_model.py](deepeval/models/summac_model.py)
- [deepeval/models/unbias_model.py](deepeval/models/unbias_model.py)
- [deepeval/models/utils.py](deepeval/models/utils.py)
- [deepeval/synthesizer/__init__.py](deepeval/synthesizer/__init__.py)
- [deepeval/synthesizer/base_synthesizer.py](deepeval/synthesizer/base_synthesizer.py)
- [deepeval/synthesizer/types.py](deepeval/synthesizer/types.py)
- [deepeval/tracing/internal.py](deepeval/tracing/internal.py)
- [docs/content/changelog/changelog-2024.mdx](docs/content/changelog/changelog-2024.mdx)
- [docs/content/changelog/index.mdx](docs/content/changelog/index.mdx)
- [docs/lib/generated/changelog-contributors.json](docs/lib/generated/changelog-contributors.json)
- [tests/test_core/test_models/test_embedding_models/test_azure_embedding_model.py](tests/test_core/test_models/test_embedding_models/test_azure_embedding_model.py)
- [tests/test_core/test_models/test_embedding_models/test_local_embedding_model.py](tests/test_core/test_models/test_embedding_models/test_local_embedding_model.py)
- [tests/test_core/test_models/test_embedding_models/test_ollama_embedding_model.py](tests/test_core/test_models/test_embedding_models/test_ollama_embedding_model.py)
- [tests/test_core/test_models/test_embedding_models/test_openai_embedding_model.py](tests/test_core/test_models/test_embedding_models/test_openai_embedding_model.py)

</details>



This document details the abstract base classes that define DeepEval's model interfaces: `DeepEvalBaseLLM`, `DeepEvalBaseEmbeddingModel`, and `DeepEvalBaseModel`. These abstractions enable provider-agnostic integration throughout the evaluation framework, allowing users to implement custom models or use built-in provider implementations.

## Base Class Overview

DeepEval defines core abstract base classes in `deepeval/models/base_model.py`. These classes establish the contract that all model implementations must fulfill, enabling uniform usage across metrics, synthesizers, and evaluation pipelines.

**Base Class Hierarchy**

Title: DeepEval Model Interface Hierarchy
```mermaid
classDiagram
    class ABC {
        <<abstract>>
    }
    
    class DeepEvalBaseModel {
        <<abstract>>
        +model_name: Optional[str]
        +model: Any
        +load_model()* DeepEvalBaseModel
        +__call__(*args, **kwargs) Any
        +_call(*args, **kwargs)* Any
    }
    
    class DeepEvalBaseLLM {
        <<abstract>>
        +name: str
        +model: Any
        +load_model()* DeepEvalBaseLLM
        +generate(*args, **kwargs)* str
        +a_generate(*args, **kwargs)* str
        +batch_generate(*args, **kwargs) List[str]
        +get_model_name()* str
        +supports_structured_outputs() bool
        +supports_json_mode() bool
    }
    
    class DeepEvalBaseEmbeddingModel {
        <<abstract>>
        +name: str
        +model: Any
        +load_model()* DeepEvalBaseEmbeddingModel
        +embed_text(*args, **kwargs)* List[float]
        +a_embed_text(*args, **kwargs)* List[float]
        +embed_texts(*args, **kwargs)* List[List[float]]
        +a_embed_texts(*args, **kwargs)* List[List[float]]
    }
    
    ABC <|-- DeepEvalBaseModel
    ABC <|-- DeepEvalBaseLLM
    ABC <|-- DeepEvalBaseEmbeddingModel
```

Sources: [deepeval/models/base_model.py:18-193]()

| Base Class | Purpose | Primary Use Cases |
|------------|---------|-------------------|
| `DeepEvalBaseModel` | Generic model interface with callable pattern | Custom scoring models, classifiers |
| `DeepEvalBaseLLM` | Text and multimodal generation LLMs | Metrics evaluation, synthetic data generation |
| `DeepEvalBaseEmbeddingModel` | Text embedding models | Context generation, similarity calculations |

## DeepEvalBaseLLM Interface

The `DeepEvalBaseLLM` abstract class defines the interface for Large Language Models. It includes automatic tracing instrumentation via the `__init_subclass__` hook, which wraps key generation methods with the `observe_methods` utility [deepeval/models/base_model.py:50-65]().

**Required Methods**

| Method | Return Type | Description |
|--------|-------------|-------------|
| `load_model(*args, **kwargs)` | `DeepEvalBaseLLM` | Initialize and return the underlying model client [deepeval/models/base_model.py:68-74]() |
| `generate(*args, **kwargs)` | `str` | Synchronous generation [deepeval/models/base_model.py:77-83]() |
| `a_generate(*args, **kwargs)` | `async str` | Asynchronous generation [deepeval/models/base_model.py:86-92]() |
| `get_model_name()` | `str` | Return model identifier [deepeval/models/base_model.py:95-96]() |

**Capability Detection**
Subclasses can override capability methods to signal support for advanced features:
- `supports_log_probs()` [deepeval/models/base_model.py:109-110]()
- `supports_structured_outputs()` [deepeval/models/base_model.py:118-119]()
- `supports_json_mode()` [deepeval/models/base_model.py:121-122]()
- `supports_multimodal()` [deepeval/models/base_model.py:115-116]()

Sources: [deepeval/models/base_model.py:45-140]()

## Provider Implementations

DeepEval provides concrete implementations for major LLM providers. These classes handle complex logic like retry policies [deepeval/models/retry_policy.py:23-26](), cost calculation, and provider-specific payload formatting.

### LLM Provider Comparison

| Provider | Class | Capability Highlights |
|----------|-------|----------------------|
| **OpenAI** | `GPTModel` | Structured outputs via `.parse()`, cost tracking [deepeval/models/llms/openai_model.py:45-141]() |
| **Azure** | `AzureOpenAIModel` | AD token support, deployment-based routing [deepeval/models/llms/azure_model.py:39-172]() |
| **Anthropic** | `AnthropicModel` | Multimodal content blocks, custom `max_tokens` handling [deepeval/models/llms/anthropic_model.py:33-122]() |
| **Google** | `GeminiModel` | Vertex AI vs. Google AI SDK toggle, safety settings [deepeval/models/llms/gemini_model.py:31-150]() |
| **Bedrock** | `AmazonBedrockModel` | Converse API integration, AWS session management [deepeval/models/llms/amazon_bedrock_model.py:38-156]() |
| **LiteLLM** | `LiteLLMModel` | Proxy support, exponential backoff retries [deepeval/models/llms/litellm_model.py:42-130]() |
| **Ollama** | `OllamaModel` | Local hosting, schema support via JSON schema [deepeval/models/llms/ollama_model.py:23-69]() |

### Model Capability and Cost Data Flow

Title: Model Metadata and Cost Validation Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        GPT["GPTModel (openai_model.py)"]
        Azure["AzureOpenAIModel (azure_model.py)"]
        Metadata["OPENAI_MODELS_DATA (constants.py)"]
        ReqCosts["require_costs() (utils.py)"]
        ParseName["parse_model_name() (utils.py)"]
    end

    subgraph "Natural Language Space"
        UserConfig["User Model Name (e.g. 'gpt-4o')"]
    end

    UserConfig --> ParseName
    ParseName --> GPT
    GPT --> Metadata
    Metadata --> ReqCosts
    ReqCosts --> GPT
    GPT --> Azure
```

Sources: [deepeval/models/llms/openai_model.py:103-122](), [deepeval/models/llms/azure_model.py:140-156](), [deepeval/models/llms/constants.py:27-30]()

## Multimodal Processing

DeepEval supports multimodal evaluation where the LLM processes both text and images. This is handled via the `MLLMImage` class [deepeval/test_case.py:3]().

**Multimodal Flow:**
1. **Detection**: `check_if_multimodal(prompt)` scans for image placeholders [deepeval/utils.py:11]().
2. **Conversion**: `convert_to_multi_modal_array(input)` parses the prompt into a mixed list of strings and `MLLMImage` objects [deepeval/utils.py:11]().
3. **Payload Generation**: Provider classes implement `generate_content()` to format this list for their specific APIs.
    - `GPTModel` uses OpenAI's multimodal content format [deepeval/models/llms/openai_model.py:154-158]().
    - `GeminiModel` converts images to bytes or uses data URIs [deepeval/models/llms/gemini_model.py:177-198]().
    - `LocalModel` uses data URIs for all images to ensure compatibility with local servers [deepeval/models/llms/local_model.py:146-194]().

Sources: [deepeval/models/llms/openai_model.py:154-160](), [deepeval/models/llms/gemini_model.py:169-200](), [deepeval/models/llms/local_model.py:139-194]()

## Structured Output Support

DeepEval leverages Pydantic for structured LLM outputs, which is critical for deterministic parsing in metrics and synthesis.

**Schema Generation Flow:**

Title: Structured Output Execution Pipeline
```mermaid
graph TD
    subgraph "Execution Logic"
        GenWithSchema["generate_with_schema() (base_model.py)"]
        ProviderGen["Provider.generate(prompt, schema)"]
    end

    subgraph "Provider Parsers"
        OpenAIParse["client.beta.chat.completions.parse (openai_model.py)"]
        GrokParse["chat.parse(schema) (grok_model.py)"]
        Fallback["trim_and_load_json() (utils.py)"]
    end

    GenWithSchema --> ProviderGen
    ProviderGen --> OpenAIParse
    ProviderGen --> GrokParse
    ProviderGen --> Fallback
```

- **Native Parsing**: `GPTModel` and `AzureOpenAIModel` use the OpenAI `.parse()` method when `supports_structured_outputs()` is true [deepeval/models/llms/openai_model.py:163-179](), [deepeval/models/llms/azure_model.py:191-203]().
- **JSON Mode Fallback**: If structured outputs aren't supported but JSON mode is, models use `response_format={"type": "json_object"}` and then validate via `schema.model_validate()` [deepeval/models/llms/openai_model.py:180-196]().
- **Manual Extraction**: For other models, DeepEval uses `trim_and_load_json()` to extract JSON from the raw text response [deepeval/models/llms/utils.py:16]().

Sources: [deepeval/models/base_model.py:124-138](), [deepeval/models/llms/openai_model.py:162-196](), [deepeval/models/llms/grok_model.py:129-135]()

## DeepEvalBaseEmbeddingModel

The `DeepEvalBaseEmbeddingModel` defines the interface for generating vector representations of text.

**Key Methods:**
- `embed_text(text)`: Returns a `List[float]` for a single string [deepeval/models/base_model.py:156]().
- `embed_texts(texts)`: Returns a `List[List[float]]` for batch processing [deepeval/models/base_model.py:174]().
- `a_embed_texts(texts)`: Asynchronous batch embedding [deepeval/models/base_model.py:183]().

Sources: [deepeval/models/base_model.py:141-194](), [deepeval/models/embedding_models/azure_embedding_model.py:27-97]()

---

# Page: Model Configuration and Initialization

# Model Configuration and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/cli/main.py](deepeval/cli/main.py)
- [deepeval/cli/server.py](deepeval/cli/server.py)
- [deepeval/cli/utils.py](deepeval/cli/utils.py)
- [deepeval/config/logging.py](deepeval/config/logging.py)
- [deepeval/config/settings.py](deepeval/config/settings.py)
- [deepeval/config/settings_manager.py](deepeval/config/settings_manager.py)
- [deepeval/constants.py](deepeval/constants.py)
- [deepeval/key_handler.py](deepeval/key_handler.py)
- [deepeval/metrics/utils.py](deepeval/metrics/utils.py)
- [deepeval/models/__init__.py](deepeval/models/__init__.py)
- [deepeval/models/llms/__init__.py](deepeval/models/llms/__init__.py)
- [deepeval/models/llms/amazon_bedrock_model.py](deepeval/models/llms/amazon_bedrock_model.py)
- [deepeval/models/llms/anthropic_model.py](deepeval/models/llms/anthropic_model.py)
- [deepeval/models/llms/azure_model.py](deepeval/models/llms/azure_model.py)
- [deepeval/models/llms/deepseek_model.py](deepeval/models/llms/deepseek_model.py)
- [deepeval/models/llms/gemini_model.py](deepeval/models/llms/gemini_model.py)
- [deepeval/models/llms/grok_model.py](deepeval/models/llms/grok_model.py)
- [deepeval/models/llms/kimi_model.py](deepeval/models/llms/kimi_model.py)
- [deepeval/models/llms/litellm_model.py](deepeval/models/llms/litellm_model.py)
- [deepeval/models/llms/local_model.py](deepeval/models/llms/local_model.py)
- [deepeval/models/llms/ollama_model.py](deepeval/models/llms/ollama_model.py)
- [deepeval/models/llms/openai_model.py](deepeval/models/llms/openai_model.py)
- [deepeval/models/llms/portkey_model.py](deepeval/models/llms/portkey_model.py)
- [deepeval/models/retry_policy.py](deepeval/models/retry_policy.py)
- [tests/test_core/conftest.py](tests/test_core/conftest.py)
- [tests/test_core/test_config/test_settings.py](tests/test_core/test_config/test_settings.py)
- [tests/test_core/test_evaluation/test_execute/test_execute_timeouts.py](tests/test_core/test_evaluation/test_execute/test_execute_timeouts.py)
- [tests/test_core/test_evaluation/test_printing.py](tests/test_core/test_evaluation/test_printing.py)
- [tests/test_core/test_models/test_anthropic_model.py](tests/test_core/test_models/test_anthropic_model.py)
- [tests/test_core/test_models/test_azure_model.py](tests/test_core/test_models/test_azure_model.py)
- [tests/test_core/test_models/test_azure_retry_config.py](tests/test_core/test_models/test_azure_retry_config.py)
- [tests/test_core/test_models/test_deepseek_model.py](tests/test_core/test_models/test_deepseek_model.py)
- [tests/test_core/test_models/test_gemini_model.py](tests/test_core/test_models/test_gemini_model.py)
- [tests/test_core/test_models/test_grok_model.py](tests/test_core/test_models/test_grok_model.py)
- [tests/test_core/test_models/test_kimi_model.py](tests/test_core/test_models/test_kimi_model.py)
- [tests/test_core/test_models/test_litellm_model.py](tests/test_core/test_models/test_litellm_model.py)
- [tests/test_core/test_models/test_local_model.py](tests/test_core/test_models/test_local_model.py)
- [tests/test_core/test_models/test_models_utils.py](tests/test_core/test_models/test_models_utils.py)
- [tests/test_core/test_models/test_ollama_model.py](tests/test_core/test_models/test_ollama_model.py)
- [tests/test_core/test_models/test_openai_model.py](tests/test_core/test_models/test_openai_model.py)
- [tests/test_core/test_models/test_openai_retry_policy.py](tests/test_core/test_models/test_openai_retry_policy.py)
- [tests/test_core/test_models/test_portkey_model.py](tests/test_core/test_models/test_portkey_model.py)
- [tests/test_core/test_retry_policy.py](tests/test_core/test_retry_policy.py)
- [tests/test_core/test_run/__init__.py](tests/test_core/test_run/__init__.py)
- [tests/test_core/test_run/test_turns_table.py](tests/test_core/test_run/test_turns_table.py)
- [tests/test_core/test_utils.py](tests/test_core/test_utils.py)

</details>



## Purpose and Scope

This document explains how DeepEval configures and initializes LLM provider models for evaluation tasks. It covers the `initialize_model()` factory function, provider selection logic, authentication mechanisms, configuration sources, cost tracking, and retry policies. For information about the abstract model interfaces and provider implementations, see [Model Abstractions](#6.1).

## Configuration Sources and Precedence

DeepEval reads model configuration from multiple sources with a defined precedence order (highest to lowest):

1.  **Explicit constructor arguments** - Values passed directly to model constructors (e.g., `GPTModel(model="gpt-4o", api_key="...")`). [deepeval/models/llms/openai_model.py:46-56]()
2.  **Process environment variables** - Variables set in the current process environment. [deepeval/config/settings.py:155-157]()
3.  **Dotenv files** - `.env.local` → `.env.{APP_ENV}` → `.env` (loaded automatically unless `DEEPEVAL_DISABLE_DOTENV=1`). [deepeval/config/settings.py:191-230]()
4.  **Settings object** - The `Settings` singleton accessed via `get_settings()`. [deepeval/config/settings.py:40-41]()
5.  **Legacy JSON keystore** - `.deepeval/.deepeval` file (non-secrets only, merged into environment for backwards compatibility). [deepeval/config/settings.py:106-178]()

**Sources:** [deepeval/config/settings.py:1-10](), [deepeval/config/settings.py:106-178](), [deepeval/config/settings.py:191-230](), [deepeval/models/llms/openai_model.py:69-88]()

### Configuration Data Flow

The following diagram illustrates how configuration values are resolved from various entities in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Configuration"]
        ProviderChoice["Provider Selection"]
        Secrets["API Keys & Secrets"]
    end

    subgraph "Code Entity Space"
        Settings["Settings (deepeval/config/settings.py)"]
        GetSettings["get_settings() (deepeval/config/settings.py)"]
        KEY_FILE_HANDLER["KEY_FILE_HANDLER (deepeval/key_handler.py)"]
        ModelKeyValues["ModelKeyValues Enum (deepeval/key_handler.py)"]
    end

    UserConfig --> GetSettings
    ProviderChoice --> ModelKeyValues
    Secrets --> GetSettings
    GetSettings --> Settings
    Settings -.->|"loads from"| DotenvHandler["autoload_dotenv() (deepeval/config/settings.py)"]
    Settings -.->|"merges from"| KEY_FILE_HANDLER
```

**Sources:** [deepeval/config/settings.py:106-116](), [deepeval/key_handler.py:53-170](), [deepeval/config/settings.py:191-201]()

### Settings Object Structure

The `Settings` class is a Pydantic `BaseSettings` model that consolidates all configuration fields. Each provider has dedicated fields mapped to environment variables. [deepeval/config/settings.py:33-35]()

| Setting Type | Example Fields | Description |
| :--- | :--- | :--- |
| **Provider Toggle** | `USE_OPENAI_MODEL`, `USE_AZURE_OPENAI` | Flags to activate specific providers. [deepeval/key_handler.py:89-144]() |
| **Model Name** | `OPENAI_MODEL_NAME`, `AZURE_MODEL_NAME` | Model identifier for the provider. [deepeval/key_handler.py:87-146]() |
| **Authentication** | `OPENAI_API_KEY`, `AZURE_OPENAI_API_KEY` | API keys (stored as `SecretStr`). [deepeval/key_handler.py:83-145]() |
| **Endpoint** | `AZURE_OPENAI_ENDPOINT`, `LOCAL_MODEL_BASE_URL` | Custom API endpoints. [deepeval/key_handler.py:84-130]() |
| **Cost Tracking** | `OPENAI_COST_PER_INPUT_TOKEN` | USD per token for cost calculation. [deepeval/key_handler.py:147]() |

**Sources:** [deepeval/key_handler.py:61-170](), [deepeval/config/settings.py:22-33]()

## The initialize_model() Factory Function

The `initialize_model()` function serves as the primary factory for creating LLM model instances throughout DeepEval. It implements provider selection logic and returns a tuple of `(model_instance, using_native_model)`. [deepeval/metrics/utils.py:533-535]()

### Function Signature

```python
def initialize_model(
    model: Optional[Union[str, DeepEvalBaseLLM]] = None,
) -> Tuple[DeepEvalBaseLLM, bool]:
```

The function returns `True` for the second element if the model is a "native" DeepEval model implementation (e.g., `GPTModel`, `AnthropicModel`), which ensures standardized capabilities like cost tracking. [deepeval/metrics/utils.py:535-573]()

**Sources:** [deepeval/metrics/utils.py:533-573]()

### Provider Selection Logic

DeepEval evaluates `USE_*` flags in a specific order to determine which provider to initialize when a model is not explicitly provided as an object. [deepeval/metrics/utils.py:545-573]()

```mermaid
flowchart TD
    Start["initialize_model(model) (deepeval/metrics/utils.py)"]
    
    CheckNative{"is_native_model(model)?"}
    CheckBaseLLM{"isinstance(model, DeepEvalBaseLLM)?"}
    
    CheckOpenAI{"USE_OPENAI_MODEL?"}
    CheckGemini{"USE_GEMINI_MODEL?"}
    CheckLiteLLM{"USE_LITELLM?"}
    CheckAzure{"USE_AZURE_OPENAI?"}
    CheckDeepSeek{"USE_DEEPSEEK_MODEL?"}
    
    ReturnNative["Return (model, True)"]
    ReturnCustom["Return (model, False)"]
    ReturnOpenAI["Return (GPTModel(), True)"]
    ReturnAzure["Return (AzureOpenAIModel(), True)"]
    ReturnDefaultGPT["Return (GPTModel(model), True)"]
    
    Start --> CheckNative
    CheckNative -->|"Yes"| ReturnNative
    CheckNative -->|"No"| CheckBaseLLM
    CheckBaseLLM -->|"Yes"| ReturnCustom
    CheckBaseLLM -->|"No"| CheckOpenAI
    
    CheckOpenAI -->|"Yes"| ReturnOpenAI
    CheckOpenAI -->|"No"| CheckAzure
    CheckAzure -->|"Yes"| ReturnAzure
    CheckAzure -->|"No"| CheckGemini
    CheckGemini -->|"No"| CheckDeepSeek
    CheckDeepSeek -->|"Yes"| ReturnDefaultGPT
```

**Sources:** [deepeval/metrics/utils.py:473-526](), [deepeval/metrics/utils.py:533-573]()

## Authentication and Secrets Management

DeepEval uses Pydantic's `SecretStr` type to protect sensitive credentials. This prevents API keys from being printed in logs or persisted in plain text in the legacy JSON store. [deepeval/config/settings.py:30-97]()

### Secret Storage Restrictions

The `KeyFileHandler.write_key()` method explicitly refuses to write secrets to the hidden `.deepeval/.deepeval` JSON file. [deepeval/key_handler.py:193-205]()

```python
def write_key(self, key: Union[KeyValues, ModelKeyValues, EmbeddingKeyValues], value):
    # hard stop on secrets: never write to disk
    if _is_secret_key(key):
        logger.warning(
            "%s is a secret setting, refusing to persist...",
            _env_key_for_legacy_enum(key),
        )
        return
```

**Sources:** [deepeval/key_handler.py:193-205](), [deepeval/key_handler.py:17-33]()

## Cost Tracking and Registry

DeepEval tracks evaluation costs using a registry of model data. This registry includes pricing per 1M tokens for known models. [deepeval/metrics/utils.py:42-49]()

### Model Registry Data

The `MULTIMODAL_SUPPORTED_MODELS` and various `*_MODELS_DATA` constants define capabilities and costs. [deepeval/metrics/utils.py:71-80]()

| Provider | Data Constant | Source |
| :--- | :--- | :--- |
| OpenAI | `OPENAI_MODELS_DATA` | [deepeval/metrics/utils.py:73]() |
| Gemini | `GEMINI_MODELS_DATA` | [deepeval/metrics/utils.py:74]() |
| Anthropic | `ANTHROPIC_MODELS_DATA` | [deepeval/metrics/utils.py:78]() |
| Grok | `GROK_MODELS_DATA` | [deepeval/metrics/utils.py:79]() |

**Sources:** [deepeval/metrics/utils.py:71-80](), [deepeval/metrics/utils.py:42-49]()

## Retry Logic and Timeouts

DeepEval implements a robust retry policy using the `tenacity` library or provider-specific SDK features to handle transient failures like rate limits (429) and network timeouts.

### Retry Policy Configuration

Retry behavior is governed by `deepeval/models/retry_policy.py`. It defines decorators that classify exceptions into retryable (transient) and non-retryable (permanent). [deepeval/models/retry_policy.py:32-34]()

| Parameter | Environment Variable | Default |
| :--- | :--- | :--- |
| **Max Attempts** | `DEEPEVAL_RETRY_MAX_ATTEMPTS` | `2` |
| **Initial Wait** | `DEEPEVAL_RETRY_INITIAL_SECONDS` | `1.0` |
| **Exp Base** | `DEEPEVAL_RETRY_EXP_BASE` | `2.0` |
| **Max Cap** | `DEEPEVAL_RETRY_CAP_SECONDS` | `5.0` |

**Sources:** [deepeval/models/retry_policy.py:17-31](), [deepeval/models/retry_policy.py:152-174]()

### Timeout Management

The system supports per-attempt timeouts defined in the global settings. [deepeval/models/llms/openai_model.py:35-37]()

**Sources:** [deepeval/models/llms/openai_model.py:35-37](), [deepeval/config/settings.py:64]()

## CLI Configuration and Persistence

The CLI allows users to set provider configurations which are then persisted according to the `--save` flag. [deepeval/cli/main.py:1-16]()

```mermaid
sequenceDiagram
    participant User
    participant CLI as deepeval CLI (deepeval/cli/main.py)
    participant Settings as Settings.edit() (deepeval/config/settings.py)
    participant Store as .env.local / JSON Store

    User->>CLI: deepeval set-openai --model gpt-4o --save
    CLI->>Settings: edit(save=save)
    Settings->>Store: Persist model name to JSON (KEY_FILE_HANDLER)
    Settings->>Store: Persist API key to .env.local (DotenvHandler)
    CLI-->>User: "Saved environment variables to .env.local"
```

**Sources:** [deepeval/cli/main.py:1-16](), [deepeval/cli/main.py:163-200](), [deepeval/config/settings.py:106-178]()

### Persisting Settings

- **Non-secret settings**: Persisted in `.deepeval/.deepeval` JSON store via `KEY_FILE_HANDLER`. [deepeval/cli/main.py:6-7]()
- **Secrets (API Keys)**: Only persisted if `--save=dotenv` is passed, and only to the specified `.env` file. [deepeval/cli/main.py:8-10]()
- **Precedence**: Process Env > Dotenv > JSON Store. [deepeval/config/settings.py:116]()

**Sources:** [deepeval/cli/main.py:4-16](), [deepeval/config/settings.py:116]()

---

# Page: CLI and Platform Integration

# CLI and Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/cli/main.py](deepeval/cli/main.py)
- [deepeval/cli/server.py](deepeval/cli/server.py)
- [deepeval/cli/utils.py](deepeval/cli/utils.py)
- [deepeval/confident/api.py](deepeval/confident/api.py)
- [deepeval/key_handler.py](deepeval/key_handler.py)
- [deepeval/metrics/utils.py](deepeval/metrics/utils.py)
- [deepeval/models/__init__.py](deepeval/models/__init__.py)
- [deepeval/models/llms/__init__.py](deepeval/models/llms/__init__.py)
- [deepeval/prompt/__init__.py](deepeval/prompt/__init__.py)
- [deepeval/prompt/api.py](deepeval/prompt/api.py)
- [deepeval/prompt/prompt.py](deepeval/prompt/prompt.py)
- [deepeval/prompt/utils.py](deepeval/prompt/utils.py)
- [tests/test_confident/test_prompt.py](tests/test_confident/test_prompt.py)
- [tests/test_core/test_prompts/test_interpolation.py](tests/test_core/test_prompts/test_interpolation.py)

</details>



This document provides an overview of DeepEval's integration layers: the command-line interface (CLI), the Confident AI platform, and the pytest plugin. These components enable users to configure model providers, execute evaluations at scale, manage prompts, and synchronize results with a centralized cloud dashboard.

For detailed information about specific components, see:
- [DeepEval CLI](#7.1) — Document all CLI commands including login, settings, provider configuration, test execution, and the `deepeval inspect` TUI for browsing saved test runs.
- [Confident AI Platform](#7.2) — Explain cloud integration, dataset sync, trace upload, test run visualization, prompt management, and API endpoints.
- [Pytest Plugin](#7.3) — Document pytest integration, hooks, test discovery, and running evaluations via pytest.

## System Overview

DeepEval provides three primary integration points for running evaluations and managing results:

1.  **CLI (Command-Line Interface)**: The `deepeval` command provides sub-commands for authentication, provider configuration, test execution, prompt management, and local inspection.
2.  **Confident AI Platform**: A cloud-based service for storing `TestRun` data, datasets, traces, and managing versioned `Prompt` objects.
3.  **Pytest Plugin**: Hooks into the pytest lifecycle to enable `deepeval test run` and automatic discovery of evaluation test cases.

**Integration Architecture**

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["deepeval CLI [deepeval/cli/main.py:app]"]
        TUI["deepeval inspect TUI [deepeval/cli/inspect.py]"]
    end
    
    subgraph "CLI Commands"
        AuthCmds["login/logout [deepeval/cli/main.py:217]"]
        ProviderCmds["set-*/unset-* [deepeval/cli/main.py:163]"]
        PromptCmds["prompt push/pull [deepeval/prompt/prompt.py:270]"]
    end
    
    subgraph "Execution & Management"
        TRM["global_test_run_manager [deepeval/test_run/test_run.py:44]"]
        PromptObj["Prompt Class [deepeval/prompt/prompt.py:118]"]
    end
    
    subgraph "Cloud Integration"
        ApiClient["Api [deepeval/confident/api.py:168]"]
        Endpoints["Endpoints Enum [deepeval/confident/api.py:125]"]
    end
    
    CLI --> AuthCmds
    CLI --> ProviderCmds
    CLI --> PromptCmds
    CLI --> TUI
    
    PromptCmds --> PromptObj
    PromptObj --> ApiClient
    TRM --> ApiClient
    ApiClient --> Endpoints
```

Sources: [deepeval/cli/main.py:66-70](), [deepeval/confident/api.py:125-148](), [deepeval/prompt/prompt.py:118-164]()

## CLI and Configuration Management

The CLI application is built using `typer` [deepeval/cli/main.py:66]() and manages the lifecycle of local configuration and remote authentication.

### Authentication and Regional Support
DeepEval supports multiple data regions (US, EU, AU) to comply with data residency requirements. The region can be set via `deepeval set-confident-region` [deepeval/cli/main.py:163]() and is persisted in the `Settings` [deepeval/cli/main.py:192-194](). The `Api` client automatically determines the correct base URL by checking the regional setting or inferring it from the API key prefix (e.g., `confident_eu_...`) [deepeval/confident/api.py:31-77]().

### Provider Configuration
The CLI provides commands to configure various LLM providers such as `GPTModel`, `AnthropicModel`, and `OllamaModel` [deepeval/models/llms/__init__.py:1-14]().
- **Secrets Management**: API keys are considered sensitive and are never written to the local JSON store [deepeval/cli/main.py:8-11](). They are persisted to `.env.local` if the `--save` flag is used [deepeval/cli/main.py:218-223]().
- **Non-Secrets**: Model names, endpoints, and deployment configurations are stored in the hidden `.deepeval` directory [deepeval/cli/main.py:6-7]().

Sources: [deepeval/cli/main.py:1-16](), [deepeval/confident/api.py:54-77](), [deepeval/key_handler.py:190-202]()

## Confident AI Platform Integration

Integration with Confident AI is facilitated by the `Api` class [deepeval/confident/api.py:168](), which implements standard HTTP methods with built-in retry logic [deepeval/confident/api.py:187-191]().

### Prompt Management
DeepEval includes a robust prompt management system via the `Prompt` class [deepeval/prompt/prompt.py:118]().
- **Versioning**: Prompts are versioned and can be pulled by `hash`, `version` string, or `label` [deepeval/prompt/prompt.py:184-196]().
- **Interpolation**: Supports multiple formats including `FSTRING`, `MUSTACHE`, and `JINJA` [deepeval/prompt/api.py:165-171]().
- **Polling**: The system can background-poll the Confident AI platform to automatically refresh prompt templates when they are updated in the UI [deepeval/prompt/prompt.py:67-87]().

### Code Entity Space Mapping

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| CLI Entry Point | `app = typer.Typer()` | [deepeval/cli/main.py:66]() |
| Platform API Client | `class Api` | [deepeval/confident/api.py:168]() |
| Prompt Management | `class Prompt` | [deepeval/prompt/prompt.py:118]() |
| Model Settings | `class ModelSettings` | [deepeval/prompt/api.py:50]() |
| Regional Regions | `class Regions(Enum)` | [deepeval/cli/main.py:72]() |

Sources: [deepeval/prompt/prompt.py:118-164](), [deepeval/confident/api.py:168-185](), [deepeval/prompt/api.py:50-89]()

## Pytest Plugin and Test Discovery

The `deepeval` CLI includes a `test` sub-command that acts as a wrapper around `pytest` to discover and run evaluation test cases.

### Execution Flow
1.  **Discovery**: The CLI invokes `pytest` to discover files containing `LLMTestCase` or `ConversationalTestCase` definitions.
2.  **Plugin Hooks**: The plugin manages the `global_test_run_manager` to aggregate results across multiple test files.
3.  **Result Capture**: Metrics calculated during `assert_test` or `evaluate` are captured and associated with the current `TestRun`.
4.  **TUI Inspection**: Users can use `deepeval inspect` [deepeval/cli/main.py:69]() to browse the results of the latest test runs locally before or after uploading to the cloud.

Sources: [deepeval/cli/main.py:67-69](), [deepeval/metrics/utils.py:61-70](), [deepeval/test_run/test_run.py:42-45]()

---

# Page: DeepEval CLI

# DeepEval CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/cli/generate/__init__.py](deepeval/cli/generate/__init__.py)
- [deepeval/cli/generate/command.py](deepeval/cli/generate/command.py)
- [deepeval/cli/generate/utils.py](deepeval/cli/generate/utils.py)
- [deepeval/cli/inspect.py](deepeval/cli/inspect.py)
- [deepeval/cli/main.py](deepeval/cli/main.py)
- [deepeval/cli/server.py](deepeval/cli/server.py)
- [deepeval/cli/test/__init__.py](deepeval/cli/test/__init__.py)
- [deepeval/cli/test/command.py](deepeval/cli/test/command.py)
- [deepeval/cli/utils.py](deepeval/cli/utils.py)
- [deepeval/config/dotenv_handler.py](deepeval/config/dotenv_handler.py)
- [deepeval/config/utils.py](deepeval/config/utils.py)
- [deepeval/evaluate/configs.py](deepeval/evaluate/configs.py)
- [deepeval/evaluate/execute/agentic.py](deepeval/evaluate/execute/agentic.py)
- [deepeval/evaluate/execute/loop.py](deepeval/evaluate/execute/loop.py)
- [deepeval/evaluate/execute/trace_scope.py](deepeval/evaluate/execute/trace_scope.py)
- [deepeval/evaluate/inspect_prompt.py](deepeval/evaluate/inspect_prompt.py)
- [deepeval/evaluate/local_store.py](deepeval/evaluate/local_store.py)
- [deepeval/inspect/styles.tcss](deepeval/inspect/styles.tcss)
- [deepeval/inspect/widgets/_styling.py](deepeval/inspect/widgets/_styling.py)
- [deepeval/inspect/widgets/details.py](deepeval/inspect/widgets/details.py)
- [deepeval/inspect/widgets/span_tree.py](deepeval/inspect/widgets/span_tree.py)
- [deepeval/key_handler.py](deepeval/key_handler.py)
- [deepeval/metrics/utils.py](deepeval/metrics/utils.py)
- [deepeval/models/__init__.py](deepeval/models/__init__.py)
- [deepeval/models/llms/__init__.py](deepeval/models/llms/__init__.py)
- [demo_trace_scope/test_observed_app.py](demo_trace_scope/test_observed_app.py)
- [tests/test_core/test_cli/test_cli.py](tests/test_core/test_cli/test_cli.py)
- [tests/test_core/test_datasets/test_dataset.py](tests/test_core/test_datasets/test_dataset.py)
- [tests/test_core/test_evaluation/test_trace_scope_assert_test.py](tests/test_core/test_evaluation/test_trace_scope_assert_test.py)

</details>



## Purpose and Scope

The DeepEval CLI (`deepeval` command) provides a command-line interface for managing configuration, authentication, provider settings, and test execution. This document covers the CLI architecture, command structure, settings persistence mechanisms, and the integration with the `deepeval inspect` TUI for browsing test results.

For information about the Confident AI platform integration, see [7.2 Confident AI Platform](). For information about the pytest plugin implementation, see [7.3 Pytest Plugin]().

---

## CLI Application Structure

The DeepEval CLI is built using `typer`, a Python CLI framework. The main entry point is defined in `deepeval/cli/main.py` [deepeval/cli/main.py:66-70]().

### Command Hierarchy

```mermaid
graph TB
    deepeval["deepeval (Typer app)"]
    
    subgraph "Core Commands"
        login["login"]
        logout["logout"]
        settings["settings"]
        inspect["inspect (TUI)"]
        generate["generate (Synthesizer)"]
    end
    
    subgraph "Region and Debug"
        setRegion["set-confident-region"]
        setDebug["set-debug"]
        unsetDebug["unset-debug"]
    end
    
    subgraph "Provider Commands"
        setOpenAI["set-openai"]
        setAzure["set-azure-openai"]
        setAnthropic["set-anthropic"]
        setBedrock["set-bedrock"]
        setGemini["set-gemini"]
        setOthers["set-grok, set-deepseek, set-ollama,<br/>set-local-model, set-litellm"]
    end
    
    subgraph "Test Execution"
        testApp["test (sub-app)"]
        run["run"]
    end
    
    deepeval --> login
    deepeval --> logout
    deepeval --> settings
    deepeval --> inspect
    deepeval --> generate
    deepeval --> setRegion
    deepeval --> setDebug
    deepeval --> unsetDebug
    deepeval --> setOpenAI
    deepeval --> setAzure
    deepeval --> setAnthropic
    deepeval --> setBedrock
    deepeval --> setGemini
    deepeval --> setOthers
    deepeval --> testApp
    testApp --> run
```

**Sources:** [deepeval/cli/main.py:66-70](), [deepeval/cli/main.py:163-164](), [deepeval/cli/main.py:217-218](), [deepeval/cli/main.py:770-771]()

---

## Test Execution via CLI

The `deepeval test run` command is the primary interface for executing evaluation suites. It wraps `pytest` and manages the lifecycle of a `TestRun`.

### Execution Flow

When `deepeval test run <path>` is executed:

1.  **Environment Preparation**: The CLI deletes temporary data files (`TEMP_FILE_PATH`) to ensure a clean state for the new run [deepeval/cli/test/command.py:121-125]().
2.  **Pytest Argument Construction**: It builds a list of arguments for `pytest`, including the `deepeval` plugin and any parallel execution flags (e.g., `-n` for `pytest-xdist`) [deepeval/cli/test/command.py:136-165]().
3.  **Execution**: Calls `pytest.main(pytest_args)` [deepeval/cli/test/command.py:175]().
4.  **Post-Run Aggregation**: The `global_test_run_manager` calculates the final status and prints results to the console [deepeval/cli/test/command.py:178-181]().

### CLI Arguments for Testing

| Argument | Description | Code Reference |
| :--- | :--- | :--- |
| `test_file_or_directory` | Path to the test file or directory | [deepeval/cli/test/command.py:53]() |
| `--num-processes` / `-n` | Parallel execution via `pytest-xdist` | [deepeval/cli/test/command.py:69-74]() |
| `--use-cache` / `-c` | Enable metric result caching | [deepeval/cli/test/command.py:81-86]() |
| `--display` / `-d` | Control result display (`ALL`, `FAILING`, `PASSING`) | [deepeval/cli/test/command.py:105-111]() |

**Sources:** [deepeval/cli/test/command.py:50-115](), [deepeval/cli/test/command.py:117-185]()

---

## Configuration and Persistence

DeepEval uses a dual-layer persistence strategy for settings and credentials.

### Persistence Strategy

1.  **JSON Store**: Non-secret settings (model names, endpoints, regions) are stored in `.deepeval/.deepeval` [deepeval/cli/main.py:6-8]().
2.  **Dotenv Files**: Secrets (API keys) are never written to the JSON store. They are persisted in `.env.local` (or a custom path) only if `--save=dotenv` is passed [deepeval/cli/main.py:8-12](), [deepeval/key_handler.py:196-202]().
3.  **KeyFileHandler**: This class manages the reading and writing to the hidden JSON store [deepeval/key_handler.py:183-193]().

### Model Provider Commands

Provider commands like `set-openai` or `set-anthropic` update the `Settings` object and trigger persistence via `KeyFileHandler`.

```mermaid
graph LR
    subgraph "CLI Command"
        setOpenAI["deepeval set-openai"]
    end
    
    subgraph "Logic"
        Settings["Settings.edit()"]
        KeyHandler["KeyFileHandler"]
    end
    
    subgraph "Storage"
        JSON[".deepeval/.deepeval"]
        Dotenv[".env.local"]
    end
    
    setOpenAI --> Settings
    Settings --> KeyHandler
    KeyHandler -->|Non-secrets| JSON
    Settings -->|Secrets if --save| Dotenv
```

**Sources:** [deepeval/cli/main.py:1-16](), [deepeval/key_handler.py:190-202](), [deepeval/cli/utils.py:201-214]()

---

## The Inspect TUI

The `deepeval inspect` command launches a Terminal User Interface (TUI) built with `textual` for browsing local test results.

### Architecture and Data Flow

The TUI reads from the `results_folder` (defaulting to `./deepeval_results`) where `TestRun` objects are persisted as JSON files.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "deepeval inspect"
    participant TUI as "InspectApp (Textual)"
    participant Store as "Local Results Store"
    
    User->>CLI: run deepeval inspect
    CLI->>Store: Scan for .json files
    Store-->>CLI: List of TestRun files
    CLI->>TUI: Initialize with results
    TUI->>User: Render List of Runs
    User->>TUI: Select Run
    TUI->>User: Render Span Tree & Metrics
```

### Key TUI Components

- **InspectApp**: The main application class managing the screen state [deepeval/cli/inspect.py]().
- **SpanTree**: A widget that visualizes the parent-child relationships of traces and spans captured during the test run [deepeval/inspect/widgets/span_tree.py]().
- **Details Widget**: Displays metric scores, reasons, and raw input/output for selected test cases [deepeval/inspect/widgets/details.py]().

**Sources:** [deepeval/cli/main.py:69](), [deepeval/evaluate/configs.py:25-27](), [deepeval/cli/inspect.py:1-10]()

---

## Authentication and Login

The `login` command facilitates connection to the Confident AI cloud.

### Login Flow Implementation

1.  **Interactive Prompt**: Prompts for an API key [deepeval/cli/main.py:225-227]().
2.  **Pairing Server**: If no key is provided, it starts a local `TCPServer` and opens the browser to Confident AI for a pairing flow [deepeval/cli/main.py:239-242](), [deepeval/cli/server.py:13-51]().
3.  **Validation**: Uses `is_confident()` to verify the key against the platform [deepeval/cli/main.py:265-270]().
4.  **Persistence**: Saves the key using `DotenvHandler` to the specified `.env` file [deepeval/cli/main.py:273-281]().

**Sources:** [deepeval/cli/main.py:217-290](), [deepeval/cli/server.py:13-51](), [deepeval/cli/utils.py:35-36]()

---

## Synthetic Data Generation

The `deepeval generate` command provides CLI access to the `Synthesizer`.

### Generation Parameters

| Option | Description | Code Reference |
| :--- | :--- | :--- |
| `--method` | Generation method (`docs`, `scratch`, `evolve`) | [deepeval/cli/generate/command.py:42-47]() |
| `--num-goldens` | Number of goldens to generate | [deepeval/cli/generate/command.py:110-114]() |
| `--documents` | Paths to documents for context-based generation | [deepeval/cli/generate/command.py:95-99]() |
| `--output-dir` | Directory to save the generated `.json` or `.csv` | [deepeval/cli/generate/command.py:54-58]() |

**Sources:** [deepeval/cli/generate/command.py:41-205](), [deepeval/cli/generate/utils.py:8-19]()

---

# Page: Confident AI Platform

# Confident AI Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/confident/api.py](deepeval/confident/api.py)
- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/integrations/pydantic_ai/__init__.py](deepeval/integrations/pydantic_ai/__init__.py)
- [deepeval/integrations/pydantic_ai/instrumentator.py](deepeval/integrations/pydantic_ai/instrumentator.py)
- [deepeval/integrations/pydantic_ai/otel.py](deepeval/integrations/pydantic_ai/otel.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/prompt/__init__.py](deepeval/prompt/__init__.py)
- [deepeval/prompt/api.py](deepeval/prompt/api.py)
- [deepeval/prompt/prompt.py](deepeval/prompt/prompt.py)
- [deepeval/prompt/utils.py](deepeval/prompt/utils.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/tracing/__init__.py](deepeval/tracing/__init__.py)
- [deepeval/tracing/api.py](deepeval/tracing/api.py)
- [deepeval/tracing/context.py](deepeval/tracing/context.py)
- [deepeval/tracing/integrations.py](deepeval/tracing/integrations.py)
- [deepeval/tracing/otel/exporter.py](deepeval/tracing/otel/exporter.py)
- [deepeval/tracing/otel/utils.py](deepeval/tracing/otel/utils.py)
- [deepeval/tracing/tracing.py](deepeval/tracing/tracing.py)
- [deepeval/tracing/types.py](deepeval/tracing/types.py)
- [deepeval/tracing/utils.py](deepeval/tracing/utils.py)
- [deepeval/utils.py](deepeval/utils.py)
- [tests/test_confident/test_prompt.py](tests/test_confident/test_prompt.py)
- [tests/test_core/test_prompts/test_interpolation.py](tests/test_core/test_prompts/test_interpolation.py)
- [tests/test_core/test_tracing/example_e2e_trace_evals.py](tests/test_core/test_tracing/example_e2e_trace_evals.py)
- [tests/test_integrations/test_exporter/readable_spans.py](tests/test_integrations/test_exporter/readable_spans.py)
- [tests/test_integrations/test_exporter/test_pydantic_ai.py](tests/test_integrations/test_exporter/test_pydantic_ai.py)

</details>



## Purpose and Scope

This document describes DeepEval's integration with the Confident AI cloud platform. Confident AI provides a centralized dashboard for viewing test runs, analyzing metrics, visualizing traces, and managing evaluation datasets and prompts. This page covers authentication, test run upload, dataset synchronization, prompt management, and the underlying API implementation.

For information about running evaluations locally, see **Core Evaluation System (2.0)**. For trace collection and instrumentation, see **Tracing and Observability (5.0)**. For dataset management concepts, see **Data Management (4.0)**.

---

## System Overview

The Confident AI platform integration enables DeepEval to persist evaluation results beyond local execution, providing:

- **Centralized Test Run Storage**: Upload test results with full metric details and traces.
- **Dataset Cloud Sync**: Push/pull evaluation datasets between local and cloud.
- **Trace Observability**: Send production traces for monitoring and debugging.
- **Prompt Management**: Version, pull, and push prompts with background polling for updates.
- **Team Collaboration**: Share evaluation results via persistent links.

### Architecture Diagram

The following diagram bridges the high-level platform concepts with the specific code entities responsible for their implementation.

```mermaid
graph TB
    subgraph "Local Execution Space"
        Evaluate["evaluate() / execute_test_cases()"]
        TRM["global_test_run_manager<br/>deepeval.test_run.global_test_run_manager"]
        TR["TestRun Model<br/>deepeval.test_run.TestRun"]
        TempFile["TEMP_FILE_PATH<br/>.temp_test_run_data.json"]
    end
    
    subgraph "CLI & Auth Layer"
        LoginCmd["deepeval login"]
        SetRegionCmd["deepeval set-confident-region"]
        KeyHandler["KEY_FILE_HANDLER<br/>deepeval.key_handler.KEY_FILE_HANDLER"]
    end
    
    subgraph "API Client Layer"
        ApiClient["Api Class<br/>deepeval.confident.api.Api"]
        Endpoints["Endpoints Enum<br/>deepeval.confident.api.Endpoints"]
        IsConfident["is_confident()<br/>deepeval.confident.api.is_confident"]
    end
    
    subgraph "Confident AI Cloud Endpoints"
        TR_EP["/v1/test-run<br/>POST/PUT"]
        DS_EP["/v1/datasets/:alias<br/>GET/POST"]
        PR_EP["/v1/prompts<br/>GET/POST"]
        TRC_EP["/v1/traces<br/>POST"]
    end
    
    Evaluate --> TRM
    TRM --> TR
    TRM --> TempFile
    TRM --> ApiClient
    
    LoginCmd --> ApiClient
    SetRegionCmd --> KeyHandler
    KeyHandler --> ApiClient
    
    ApiClient --> IsConfident
    ApiClient --> Endpoints
    
    Endpoints --> TR_EP
    Endpoints --> DS_EP
    Endpoints --> PR_EP
    Endpoints --> TRC_EP
```

**Sources**: [deepeval/test_run/test_run.py:143-168](), [deepeval/confident/api.py:125-146](), [deepeval/test_run/__init__.py:1-20](), [deepeval/test_run/test_run.py:59-64]()

---

## Authentication and Configuration

### API Client and Key Management

The `Api` class in `deepeval/confident/api.py` handles all communication with the platform. It requires a `CONFIDENT_API_KEY`, which is retrieved via `get_confident_api_key()` from the global `Settings` object [deepeval/confident/api.py:80-84]().

**Authentication Check**:
The function `is_confident()` checks if an API key is present in the environment or settings [deepeval/confident/api.py:107-108]().

**Regional Configuration**:
Confident AI supports multiple regions (US, EU, AU). The `get_base_api_url()` function determines the correct endpoint based on:
1. `s.CONFIDENT_BASE_URL` override [deepeval/confident/api.py:56-58]().
2. Explicit region set in `KEY_FILE_HANDLER` [deepeval/confident/api.py:60-66]().
3. Inference from the API key prefix (e.g., `confident_eu_...`) [deepeval/confident/api.py:69-74]().

| Region | API Base URL | Web Dashboard |
| :--- | :--- | :--- |
| **US** | `https://api.confident-ai.com` | `https://deepeval.confident-ai.com` |
| **EU** | `https://eu.api.confident-ai.com` | `https://eu.deepeval.confident-ai.com` |
| **AU** | `https://au.api.confident-ai.com` | `https://au.deepeval.confident-ai.com` |

**Sources**: [deepeval/confident/api.py:21-78](), [deepeval/confident/api.py:168-185]()

---

## Test Run Upload Pipeline

### Data Aggregation
The `TestRun` class aggregates metrics and traces before upload. It uses `add_test_case` to populate `LLMApiTestCase` and `ConversationalApiTestCase` objects and computes total `evaluation_cost` [deepeval/test_run/test_run.py:170-183]().

It also supports hyperparameter logging. The `process_hyperparameters` function handles the conversion of local `Prompt` objects into `PromptData` references for cloud tracking [deepeval/test_run/hyperparameters.py:10-58]().

### Batching Strategy
Large test runs are uploaded in batches to ensure reliability. The `post_test_run()` method in `deepeval/test_run/test_run.py` implements this logic [deepeval/test_run/test_run.py:821-954]().

1. **Initial POST**: Sends the first batch (default size 40 for LLM, 20 for Conversational) to `Endpoints.TEST_RUN_ENDPOINT` [deepeval/test_run/test_run.py:852-874]().
2. **ID Retrieval**: The server returns a `testRunId` [deepeval/test_run/test_run.py:891-893]().
3. **Subsequent PUTs**: Remaining test cases are sent using the `RemainingTestRun` model, which references the `testRunId` [deepeval/test_run/test_run.py:896-930]().

**Sources**: [deepeval/test_run/test_run.py:133-141](), [deepeval/test_run/test_run.py:838-850](), [deepeval/test_run/hyperparameters.py:35-54]()

---

## Prompt Management

The `Prompt` class provides deep integration with Confident AI for version control and remote management.

### Cloud Operations
- **Push**: `prompt.push()` sends a template, model settings, and output schemas to the platform [deepeval/prompt/prompt.py:288-348]().
- **Pull**: `prompt.pull()` retrieves a specific version, hash, or label [deepeval/prompt/prompt.py:350-418]().
- **Versioning**: Prompts can be pulled by `version` (e.g., "v1") or `label` (e.g., "production") [deepeval/prompt/prompt.py:378-384]().

### Background Polling
DeepEval supports live prompt updates via a background thread. When `prompt.pull(refresh=...)` is called with a non-zero interval, it starts a daemon thread running an `asyncio` loop [deepeval/prompt/prompt.py:67-87]().

```mermaid
sequenceDiagram
    participant App as LLM Application
    participant P as deepeval.prompt.Prompt
    participant Poller as Background Thread (_polling_loop)
    participant Cloud as Confident AI API
    
    App->>P: pull(alias="Summarizer", refresh=30)
    P->>Poller: Schedule _polling_task
    loop Every 30s
        Poller->>Cloud: GET /v1/prompts/:alias/versions/latest
        Cloud-->>Poller: New Hash: 0xABC
        Poller->>P: Update text_template & model_settings
    end
    App->>P: format(text="...")
    Note right of P: Uses latest pulled version
```

**Sources**: [deepeval/prompt/prompt.py:118-164](), [deepeval/prompt/prompt.py:483-520](), [deepeval/prompt/prompt.py:67-87]()

---

## API Endpoints and Data Flow

The platform uses a variety of endpoints defined in `Endpoints` [deepeval/confident/api.py:125-146]().

### Key Endpoints Table

| Endpoint | Method | Code Entity | Purpose |
| :--- | :--- | :--- | :--- |
| `TEST_RUN_ENDPOINT` | POST/PUT | `TestRun` | Upload evaluation results |
| `DATASET_ALIAS_ENDPOINT`| GET/POST | `EvaluationDataset` | Sync datasets by alias |
| `PROMPTS_ENDPOINT` | POST | `Prompt.push()` | Create new prompt versions |
| `PROMPTS_VERSION_ID_ENDPOINT`| GET | `Prompt.pull()` | Fetch specific prompt version |
| `TRACES_ENDPOINT` | POST | `TraceManager` | Upload observability traces |

### Data Flow: Trace Upload
When `deepeval` is used for production monitoring or tracing, the `TraceApi` model is used to structure data for the `/v1/traces` endpoint.

```mermaid
graph LR
    subgraph "Trace Entity Space"
        TS["deepeval.tracing.types.Trace"]
        SPAN["deepeval.tracing.types.BaseSpan"]
    end
    
    subgraph "API Entity Space"
        TAPI["deepeval.tracing.api.TraceApi"]
        SAPI["deepeval.tracing.api.BaseApiSpan"]
    end
    
    TS -->|Converted by create_api_trace| TAPI
    SPAN -->|Serialized via dataclass_to_dict| SAPI
    TAPI -->|POST via Api.post| Cloud["Endpoints.TRACES_ENDPOINT"]
```

**Sources**: [deepeval/tracing/api.py:40](), [deepeval/confident/api.py:131](), [deepeval/tracing/tracing.py:58](), [deepeval/tracing/tracing.py:40-43]()

---

## Result Visualization

### Terminal Display
The `TestRun.display_results_table()` method uses the `rich` library to render a summary of the evaluation in the console [deepeval/test_run/test_run.py:696-820]().

- **LLM Test Cases**: Displays Input, Actual Output, and Metric scores [deepeval/test_run/test_run.py:710-738]().
- **Conversational Test Cases**: Renders a "Turns" table showing the dialogue history followed by the metrics applied to the conversation [deepeval/test_run/test_run.py:740-793]().

### Browser Integration
If authenticated, `post_test_run()` returns a link to the dashboard. DeepEval uses `open_browser(link)` to automatically open the test run visualization in the user's default browser [deepeval/test_run/test_run.py:948-952](). This behavior can be disabled in `Settings`.

**Sources**: [deepeval/test_run/test_run.py:696-820](), [deepeval/utils.py:343-347]()

---

# Page: Pytest Plugin

# Pytest Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_integrations.yml](.github/workflows/test_integrations.yml)
- [CITATION.cff](CITATION.cff)
- [deepeval/__init__.py](deepeval/__init__.py)
- [deepeval/_version.py](deepeval/_version.py)
- [deepeval/evaluate/__init__.py](deepeval/evaluate/__init__.py)
- [deepeval/evaluate/compare.py](deepeval/evaluate/compare.py)
- [deepeval/evaluate/console_report.py](deepeval/evaluate/console_report.py)
- [deepeval/evaluate/types.py](deepeval/evaluate/types.py)
- [deepeval/inspect/__init__.py](deepeval/inspect/__init__.py)
- [deepeval/inspect/__main__.py](deepeval/inspect/__main__.py)
- [deepeval/inspect/app.py](deepeval/inspect/app.py)
- [deepeval/inspect/fixtures/test_run_sample.json](deepeval/inspect/fixtures/test_run_sample.json)
- [deepeval/inspect/loader.py](deepeval/inspect/loader.py)
- [deepeval/plugins/plugin.py](deepeval/plugins/plugin.py)
- [deepeval/telemetry.py](deepeval/telemetry.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/test_confident/test_compare.py](tests/test_confident/test_compare.py)
- [tests/test_core/test_evaluation/test_console_report.py](tests/test_core/test_evaluation/test_console_report.py)
- [tests/test_integrations/test_langgraph/apps/main.py](tests/test_integrations/test_langgraph/apps/main.py)
- [tests/test_integrations/test_langgraph/test_create_task.py](tests/test_integrations/test_langgraph/test_create_task.py)

</details>



The Pytest Plugin provides seamless integration between DeepEval's evaluation framework and the `pytest` testing framework. This plugin allows users to run LLM evaluations using familiar pytest commands and workflows, automatically managing test runs, capturing test metadata, and persisting results. The plugin implements pytest's hook system to intercept test execution lifecycle events and coordinate with DeepEval's test run management system.

For information about running tests via the DeepEval CLI (which invokes pytest internally), see [DeepEval CLI](#7.1). For details on test run management and result persistence, see [Test Run Management](#2.3).

## Plugin Registration and Configuration

DeepEval registers itself as a pytest plugin through the Python entry points system in `pyproject.toml`, enabling automatic discovery by pytest without requiring explicit installation commands.

### Plugin Entry Point

The plugin is registered as a `pytest11` entry point, pointing to the `deepeval.plugins.plugin` module. When pytest starts, it automatically searches for registered plugins, imports this module, and registers all hook implementations.

| Entry Point Name | Module Path |
|------------------|-------------|
| `deepeval` | `deepeval.plugins.plugin` |

**Sources:** [pyproject.toml:15-16](), [deepeval/plugins/plugin.py:1-4]()

## Plugin Architecture

The plugin interacts with the standard pytest lifecycle and DeepEval's internal state management. It specifically wraps test execution to support tracing and observation of LLM calls during evaluations.

### System Interaction Diagram
```mermaid
graph TB
    subgraph "Pytest_Framework"
        PytestCore["pytest.main()"]
        PluginManager["Plugin Manager"]
        SessionMgr["pytest.Session"]
        TestRunner["Test Item Runner"]
    end
    
    subgraph "DeepEval_Plugin_Module [deepeval/plugins/plugin.py]"
        PluginModule["deepeval.plugins.plugin"]
        HookAddOption["pytest_addoption()"]
        HookSessionStart["pytest_sessionstart()"]
        HookRunTest["pytest_runtest_protocol()"]
        HookRunCall["pytest_runtest_call()"]
        HookSessionFinish["pytest_sessionfinish()"]
        HookTerminalSummary["pytest_terminal_summary()"]
    end
    
    subgraph "DeepEval_Core_Entities"
        TestRunMgr["global_test_run_manager"]
        TraceMgr["trace_manager"]
        Observer["Observer"]
        Utils["get_is_running_deepeval()"]
        Constants["PYTEST_RUN_TEST_NAME"]
    end
    
    PytestCore --> PluginManager
    PluginManager --> PluginModule
    PluginModule --> HookAddOption
    PluginModule --> HookSessionStart
    PluginModule --> HookRunTest
    PluginModule --> HookRunCall
    PluginModule --> HookSessionFinish
    PluginModule --> HookTerminalSummary
    
    HookAddOption --> SessionMgr
    HookSessionStart --> Utils
    HookSessionStart --> TestRunMgr
    HookRunTest --> Constants
    HookRunCall --> TraceMgr
    HookRunCall --> Observer
    HookSessionFinish --> TestRunMgr
    
    SessionMgr --> TestRunner
```

**Sources:** [deepeval/plugins/plugin.py:13-79](), [deepeval/constants.py:5-8]()

## Hook Implementations

The plugin implements several pytest hooks to manage the test execution lifecycle and integrate with DeepEval's tracing and test run management.

### Command-Line Option Hook

The `pytest_addoption` hook registers custom command-line options specifically for DeepEval:

```python
def pytest_addoption(parser):
    parser.addoption(
        "--identifier",
        action="store",
        default=None,
        help="Custom identifier for the test run",
    )
```

This adds the `--identifier` option, allowing users to tag test runs with custom identifiers for organization and tracking on the Confident AI platform.

**Sources:** [deepeval/plugins/plugin.py:13-20]()

### Session Start Hook

The `pytest_sessionstart` hook initializes the test run when pytest begins:

```python
def pytest_sessionstart(session: pytest.Session):
    is_running_deepeval = get_is_running_deepeval()
    identifier = session.config.getoption("identifier", None)

    if is_running_deepeval:
        global_test_run_manager.save_to_disk = True
        global_test_run_manager.create_test_run(
            identifier=identifier,
            file_name=session.config.getoption("file_or_dir")[0],
        )
```

**Key behaviors:**
- Checks if running via `deepeval test run` using `get_is_running_deepeval()` [deepeval/utils.py:10]().
- Enables disk persistence for test run data by setting `global_test_run_manager.save_to_disk = True` [deepeval/plugins/plugin.py:27]().
- Creates a new `TestRun` instance via `global_test_run_manager.create_test_run()` [deepeval/plugins/plugin.py:28-31]().

**Sources:** [deepeval/plugins/plugin.py:22-31](), [deepeval/test_run/__init__.py:9]()

### Tracing and Test Call Hook

The `pytest_runtest_call` hook is a `hookwrapper` that wraps each test in an evaluation scope. This ensures that any spans captured via the `@observe` decorator are correctly associated with the in-flight test run.

```python
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item: pytest.Item):
    if not get_is_running_deepeval():
        yield
        return

    from deepeval.tracing.tracing import Observer, trace_manager
    from deepeval.tracing.types import EvalMode, EvalSession

    prev_session = trace_manager.eval_session
    trace_manager.eval_session = EvalSession(mode=EvalMode.EVALUATE)
    observer = Observer("custom", func_name=PYTEST_TRACE_TEST_WRAPPER_SPAN_NAME)
    observer.__enter__()
    try:
        yield
    finally:
        try:
            observer.__exit__(None, None, None)
        finally:
            trace_manager.eval_session = prev_session
```

**Key behaviors:**
- **Session Management**: Sets `trace_manager.eval_session` to `EvalMode.EVALUATE` [deepeval/plugins/plugin.py:55]().
- **Automatic Spans**: Wraps the test in an `Observer` span named `PYTEST_TRACE_TEST_WRAPPER_SPAN_NAME` (which is `"test_case"`) [deepeval/plugins/plugin.py:56-57](), [deepeval/constants.py:7]().
- **Cleanup**: Restores the previous evaluation session after the test completes [deepeval/plugins/plugin.py:64]().

**Sources:** [deepeval/plugins/plugin.py:42-65](), [deepeval/constants.py:7]()

### Test Protocol Hook

The `pytest_runtest_protocol` hook executes before each test to capture the current test name:

```python
@pytest.hookimpl(tryfirst=True)
def pytest_runtest_protocol(
    item: pytest.Item, nextitem: Optional[pytest.Item]
) -> Optional[Any]:
    os.environ[PYTEST_RUN_TEST_NAME] = item.nodeid.split("::")[-1]
    return None
```

The hook extracts the test function name from the node ID and sets the `PYTEST_RUN_TEST_NAME` environment variable (defined as `DEEPEVAL_RUN_TEST_NAME`) [deepeval/constants.py:6]().

**Sources:** [deepeval/plugins/plugin.py:34-39](), [deepeval/constants.py:6]()

## Test Execution Flow

The following sequence diagram tracks the data flow from the start of a pytest session to the execution of an individual test case.

### Plugin Execution Sequence
```mermaid
sequenceDiagram
    participant P as "Pytest Core"
    participant PL as "deepeval.plugins.plugin"
    participant TRM as "global_test_run_manager"
    participant TM as "trace_manager"
    participant OBS as "Observer"
    participant TC as "Test Case Code"

    P->>PL: pytest_sessionstart(session)
    PL->>TRM: create_test_run(identifier, file_name)
    
    loop For each test item
        P->>PL: pytest_runtest_protocol(item)
        PL->>PL: Set DEEPEVAL_RUN_TEST_NAME env var
        
        P->>PL: pytest_runtest_call(item)
        PL->>TM: Set EvalSession(mode=EVALUATE)
        PL->>OBS: __enter__() (Create "test_case" span)
        
        PL->>TC: Execute test function
        TC->>TC: assert_test(test_case, metrics)
        TC-->>PL: yield
        
        PL->>OBS: __exit__()
        PL->>TM: Restore prev_session
    end
    
    P->>PL: pytest_sessionfinish(session)
    PL-->>P: Done
```

**Sources:** [deepeval/plugins/plugin.py:22-79](), [deepeval/test_run/__init__.py:9]()

## Integration Details

### Environment Detection
The plugin uses `get_is_running_deepeval()` to ensure that DeepEval's overhead (like creating test runs and disk persistence) only occurs when tests are run via the DeepEval framework.

**Sources:** [deepeval/plugins/plugin.py:23](), [deepeval/utils.py:10]()

### Terminal Summary
The `pytest_terminal_summary` hook provides additional clarity for skipped tests by printing the reason for the skip directly to the terminal, improving the debugging experience for large evaluation suites.

**Sources:** [deepeval/plugins/plugin.py:74-79]()

### Versioning
The plugin uses the `__version__` defined in `deepeval/_version.py` for telemetry and reporting purposes during the test run lifecycle.

**Sources:** [deepeval/_version.py:1](), [deepeval/telemetry.py:11]()

---

# Page: Configuration and Settings

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/config/logging.py](deepeval/config/logging.py)
- [deepeval/config/settings.py](deepeval/config/settings.py)
- [deepeval/config/settings_manager.py](deepeval/config/settings_manager.py)
- [deepeval/constants.py](deepeval/constants.py)
- [deepeval/models/retry_policy.py](deepeval/models/retry_policy.py)
- [tests/test_core/conftest.py](tests/test_core/conftest.py)
- [tests/test_core/test_config/test_settings.py](tests/test_core/test_config/test_settings.py)
- [tests/test_core/test_evaluation/test_execute/test_execute_timeouts.py](tests/test_core/test_evaluation/test_execute/test_execute_timeouts.py)
- [tests/test_core/test_evaluation/test_printing.py](tests/test_core/test_evaluation/test_printing.py)
- [tests/test_core/test_models/test_azure_retry_config.py](tests/test_core/test_models/test_azure_retry_config.py)
- [tests/test_core/test_models/test_openai_retry_policy.py](tests/test_core/test_models/test_openai_retry_policy.py)
- [tests/test_core/test_retry_policy.py](tests/test_core/test_retry_policy.py)
- [tests/test_core/test_run/__init__.py](tests/test_core/test_run/__init__.py)
- [tests/test_core/test_run/test_turns_table.py](tests/test_core/test_run/test_turns_table.py)
- [tests/test_core/test_utils.py](tests/test_core/test_utils.py)

</details>



DeepEval's configuration system manages settings, API keys, model provider selection, and evaluation parameters through a unified Pydantic-based `Settings` model. Configuration values are loaded from multiple sources with well-defined precedence rules, and the system provides mechanisms to persist settings to dotenv files or a legacy JSON keystore.

This page documents the configuration architecture, environment variable loading, provider management, and persistence mechanisms.

---

## Configuration Architecture

DeepEval coordinates configuration across the CLI, the runtime environment, and persistent storage. The system bridges "Natural Language Space" (user commands) to "Code Entity Space" (the `Settings` singleton and provider classes).

### Configuration Flow and Persistence
The following diagram illustrates how configuration flows from various sources into the `Settings` model and how the CLI persists changes.

```mermaid
graph TB
    subgraph "Configuration Sources (Precedence: Low → High)"
        Defaults["Field Defaults<br/>(Settings model)"]
        JSON["Legacy JSON Keystore<br/>.deepeval/.deepeval"]
        EnvBase[".env file"]
        EnvAppEnv[".env.&lt;APP_ENV&gt; file"]
        EnvLocal[".env.local file"]
        ProcEnv["Process Environment<br/>(os.environ)"]
    end
    
    subgraph "Settings Model [deepeval.config.settings.Settings]"
        SettingsClass["Settings"]
        Validation["Field Validation<br/>& Coercion"]
        SecretHandling["SecretStr Fields<br/>(API keys)"]
    end
    
    subgraph "CLI Configuration Commands [deepeval.cli.main]"
        Login["deepeval login"]
        SetProvider["deepeval set-&lt;provider&gt;"]
        SettingsCmd["deepeval settings"]
        UnsetCmds["deepeval unset-*"]
    end
    
    subgraph "Persistence Layer"
        UpdatePersist["update_settings_and_persist<br/>(deepeval.config.settings_manager)"]
        DotenvWrite["DotenvHandler.upsert<br/>(deepeval.cli.dotenv_handler)"]
        JSONWrite["KEY_FILE_HANDLER.write_key<br/>(deepeval.key_handler)"]
        SecretFilter["Secret Detection<br/>(_is_secret_key)"]
    end
    
    subgraph "Runtime Access"
        GetSettings["get_settings()"]
        Singleton["Settings singleton instance"]
        RetryPolicy["retry_policy.py"]
    end
    
    Defaults --> SettingsClass
    JSON --> SettingsClass
    EnvBase --> SettingsClass
    EnvAppEnv --> SettingsClass
    EnvLocal --> SettingsClass
    ProcEnv --> SettingsClass
    
    SettingsClass --> Validation
    SettingsClass --> SecretHandling
    
    Login --> UpdatePersist
    SetProvider --> UpdatePersist
    SettingsCmd --> UpdatePersist
    UnsetCmds --> UpdatePersist
    
    UpdatePersist --> DotenvWrite
    UpdatePersist --> JSONWrite
    
    JSONWrite --> SecretFilter
    SecretFilter --> JSON
    DotenvWrite --> EnvLocal
    
    GetSettings --> Singleton
    Singleton --> SettingsClass
    Singleton --> RetryPolicy
```

**Sources:** [deepeval/config/settings.py:1-10](), [deepeval/config/settings_manager.py:63-78](), [deepeval/key_handler.py:186-215](), [deepeval/config/settings.py:106-178]()

---

## Settings Model and Environment Variables

DeepEval uses a Pydantic `BaseSettings` subclass to define all configuration fields [deepeval/config/settings.py:33](). Each field corresponds to an environment variable, with automatic type validation and coercion.

### Settings Singleton
The `get_settings()` function returns a cached singleton instance of the `Settings` class [deepeval/config/settings.py:532](). All environment variables are loaded and validated once at first access. If environment variables are mutated after initialization (e.g., via `monkeypatch` in tests), the singleton automatically refreshes to reflect the new state [tests/test_core/test_config/test_settings.py:61-71]().

### Key Setting Categories

| Category | Example Fields | Purpose |
|----------|---------------|---------|
| **Authentication** | `CONFIDENT_API_KEY`, `OPENAI_API_KEY` | API credentials for various services. |
| **Provider Flags** | `USE_OPENAI_MODEL`, `USE_AZURE_OPENAI` | Toggles for active LLM/embedding providers. |
| **Timeout Control** | `DEEPEVAL_PER_TASK_TIMEOUT_SECONDS_OVERRIDE` | Enforces execution budgets [tests/test_core/test_evaluation/test_execute/test_execute_timeouts.py:18-26](). |
| **Retry Behavior** | `DEEPEVAL_RETRY_MAX_ATTEMPTS`, `DEEPEVAL_RETRY_JITTER` | Configures Tenacity backoff [deepeval/models/retry_policy.py:19-24](). |
| **Tracing** | `CONFIDENT_TRACE_SAMPLE_RATE`, `CONFIDENT_TRACING_ENABLED` | Controls observability and telemetry [deepeval/constants.py:14-18](). |

**Sources:** [deepeval/config/settings.py:22-43](), [deepeval/constants.py:14-39](), [deepeval/models/retry_policy.py:19-32]()

---

## Configuration Sources and Precedence

DeepEval loads configuration from multiple sources with the following precedence (lowest to highest priority):

1.  **Field Defaults**: Defined in the `Settings` class [deepeval/config/settings.py:22-33]().
2.  **Legacy JSON Keystore**: Values from `.deepeval/.deepeval` (deprecated for secrets) [deepeval/config/settings.py:106-178]().
3.  **`.env` file**: Base environment file [deepeval/config/settings.py:212]().
4.  **`.env.<APP_ENV>` file**: Environment-specific file (e.g., `.env.production`) [deepeval/config/settings.py:224]().
5.  **`.env.local` file**: Local overrides [deepeval/config/settings.py:229]().
6.  **Process Environment**: Runtime environment variables (`os.environ`).

### Secret Handling
Secrets (fields typed as `SecretStr`) are protected. The `_is_secret_key` helper identifies these fields to prevent plaintext persistence in non-secure stores [deepeval/config/settings.py:93-104](). If a secret is read from the legacy JSON keyfile, a warning is logged to encourage migration to `.env` files [deepeval/config/settings.py:162-175]().

**Sources:** [deepeval/config/settings.py:106-178](), [deepeval/config/settings.py:191-230](), [tests/test_core/test_config/test_settings.py:15-25]()

---

## Provider Configuration Management

DeepEval supports multiple LLM and embedding providers through a unified interface. Configuration uses `USE_*` flags to select the active provider.

### Provider Selection and Retries
The `switch_model_provider` method in the `Settings.edit()` context allows flipping provider flags while ensuring only one is active [tests/test_core/test_config/test_settings.py:144-154]().

```mermaid
graph LR
    subgraph "Model Integration [deepeval.models]"
        Init["initialize_model()"]
        GetSet["get_settings()"]
        
        subgraph "Retry Logic [retry_policy.py]"
            Tenacity["Tenacity Decorator"]
            ErrorPolicy["ErrorPolicy (transient vs permanent)"]
            Timeout["resolve_effective_attempt_timeout()"]
        end
    end
    
    Init --> GetSet
    GetSet --> Tenacity
    Tenacity --> ErrorPolicy
    Tenacity --> Timeout
    ErrorPolicy -->|Retryable| Tenacity
```

### Retry and Timeout Policies
DeepEval implements a robust retry system using `tenacity`. Each provider has an `ErrorPolicy` defining transient failures (like rate limits) vs. permanent failures (like authentication errors) [deepeval/models/retry_policy.py:153-175](). Execution budgets are managed via `DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS` and an outer deadline tracked in a `ContextVar` [deepeval/models/retry_policy.py:70-93]().

**Sources:** [deepeval/models/retry_policy.py:1-32](), [tests/test_core/test_retry_policy.py:69-78](), [deepeval/config/settings.py:62-66]()

---

## CLI and Persistence

The `update_settings_and_persist` function is the primary entrypoint for applying CLI-driven updates to the live `Settings` singleton and optionally persisting them [deepeval/config/settings_manager.py:63-69]().

### Persistence Logic
- **`DotenvHandler`**: Provides idempotent updates to `.env` files [deepeval/config/settings_manager.py:131-136]().
- **`Settings.edit()`**: A context manager that diffs changes, updates `os.environ`, and triggers persistence [deepeval/config/settings.py:7-10]().
- **JSON Fallback**: Non-secret keys may be synced to the legacy `.deepeval` JSON store for backwards compatibility [deepeval/config/settings.py:106-116]().

**Sources:** [deepeval/config/settings_manager.py:1-5](), [deepeval/config/settings.py:532-550](), [tests/test_core/test_config/test_settings.py:98-110]()

---

## Version and Telemetry

### Version Management
DeepEval versioning is managed through package metadata. The system tracks version strings to ensure compatibility across different environments.

### Telemetry
Telemetry captures usage events to improve the framework. Users can opt-out by setting the `DEEPEVAL_TELEMETRY_OPT_OUT` environment variable to `1` [tests/test_core/conftest.py:48-52]().

**Sources:** [tests/test_core/conftest.py:48-52](), [deepeval/constants.py:1-11]()

---

## Detailed Configuration Topics

- [Project Configuration](#8.1) — Document `pyproject.toml`, dependencies, and project metadata.
- [Settings and Environment Variables](#8.2) — Detailed explanation of the `Settings` object, `.env` loading, and precedence.
- [Provider Configuration Management](#8.3) — API key management, provider switching, and retry policies.
- [Version Management and Telemetry](#8.4) — Telemetry opt-out and version tracking details.

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_integrations.yml](.github/workflows/test_integrations.yml)
- [CITATION.cff](CITATION.cff)
- [assets/hero/wordmark-dark.svg](assets/hero/wordmark-dark.svg)
- [assets/hero/wordmark-light.svg](assets/hero/wordmark-light.svg)
- [deepeval/__init__.py](deepeval/__init__.py)
- [deepeval/_version.py](deepeval/_version.py)
- [deepeval/evaluate/compare.py](deepeval/evaluate/compare.py)
- [deepeval/plugins/plugin.py](deepeval/plugins/plugin.py)
- [deepeval/telemetry.py](deepeval/telemetry.py)
- [docs/package.json](docs/package.json)
- [docs/public/icons/deepeval-icon.svg](docs/public/icons/deepeval-icon.svg)
- [docs/scripts/build-readme-hero.mjs](docs/scripts/build-readme-hero.mjs)
- [docs/scripts/fonts/Quicksand-SemiBold.ttf](docs/scripts/fonts/Quicksand-SemiBold.ttf)
- [docs/yarn.lock](docs/yarn.lock)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/test_confident/test_compare.py](tests/test_confident/test_compare.py)
- [tests/test_integrations/test_langgraph/apps/main.py](tests/test_integrations/test_langgraph/apps/main.py)
- [tests/test_integrations/test_langgraph/test_create_task.py](tests/test_integrations/test_langgraph/test_create_task.py)

</details>



This page documents DeepEval's project configuration as defined in `pyproject.toml`, including metadata, dependency management, entry points, plugin registration, and tool configurations. This configuration serves as the foundation for package building, distribution, and development workflows.

For information about environment-based configuration and runtime settings, see [Settings and Environment Variables](). For version management and update checking, see [Version Management and Telemetry]().

---

## Project Metadata

DeepEval's project metadata is defined in the `[tool.poetry]` section of `pyproject.toml`. This section contains essential information for package identification, licensing, and distribution.

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"deepeval"` | Package name for PyPI distribution |
| `version` | `"4.0.3"` | Current release version |
| `description` | `"The LLM Evaluation Framework"` | Package description |
| `authors` | `["Jeffrey Ip <jeffreyip@confident-ai.com>"]` | Package maintainers |
| `license` | `"Apache-2.0"` | Open source license |
| `readme` | `"README.md"` | Long description source |
| `repository` | `"https://github.com/confident-ai/deepeval"` | Source code location |
| `documentation` | `"https://deepeval.com"` | Documentation website |
| `exclude` | `["tests/*", "tracing_tests/*", "scripts/*"]` | Files excluded from distribution |

The version number is duplicated in `deepeval/_version.py` [deepeval/_version.py:1-1]() for programmatic access within the codebase and in `CITATION.cff` [CITATION.cff:9-9]() for academic attribution.

**Sources:** [pyproject.toml:1-10](), [deepeval/_version.py:1-1](), [CITATION.cff:1-16]()

---

## Dependency Management

DeepEval uses Poetry for dependency management with distinct dependency groups: main, development, and optional integrations.

### Dependency Architecture

```mermaid
graph TB
    subgraph "Main Dependencies [pyproject.toml:18-56]"
        Core["Core Package<br/>deepeval"]
        
        Testing["Testing Framework<br/>pytest<br/>pytest-xdist<br/>pytest-repeat<br/>pytest-rerunfailures<br/>pytest-asyncio"]
        
        CLI["CLI & UI<br/>typer<br/>click<br/>rich<br/>tabulate<br/>pyfiglet"]
        
        LLM["LLM Support<br/>openai"]
        
        Telemetry["Observability<br/>sentry-sdk<br/>posthog<br/>opentelemetry-api<br/>opentelemetry-sdk"]
        
        Utils["Utilities<br/>requests<br/>aiohttp<br/>nest_asyncio<br/>tenacity<br/>portalocker<br/>python-dotenv"]
        
        Data["Data Handling<br/>pydantic<br/>pydantic-settings<br/>jinja2"]
    end
    
    subgraph "Development Group [pyproject.toml:60-77]"
        DevTools["Dev Tools<br/>twine<br/>black<br/>pre-commit<br/>ruff"]
        
        DataGen["Data Generation<br/>chromadb<br/>tiktoken<br/>pypdf<br/>docx2txt<br/>pandas"]
        
        Frameworks["Frameworks<br/>langchain<br/>ollama<br/>anthropic<br/>google-genai"]
    end
    
    subgraph "Optional: Integrations Group [pyproject.toml:98-117]"
        IntegrationsGroup["Python 3.10-3.14"]
        
        CrewAI["crewai"]
        PydanticAI["pydantic-ai-slim"]
        LlamaIndex["llama-index"]
        OpenAIAgents["openai-agents"]
        GoogleADK["google-adk"]
    end
    
    subgraph "Optional: LangChain Group [pyproject.toml:119-126]"
        LangChainGroup["Python 3.10+"]
        
        LangChain["langchain 1.2.4"]
        LangChainOpenAI["langchain-openai 1.1.7"]
        LangGraph["langgraph 1.0.7"]
    end
    
    Core --> Testing
    Core --> CLI
    Core --> LLM
    Core --> Telemetry
    Core --> Utils
    Core --> Data
    
    Core -.dev.-> DevTools
    Core -.dev.-> DataGen
    Core -.dev.-> Frameworks
    
    Core -.optional.-> IntegrationsGroup
    Core -.optional.-> LangChainGroup
```

**Sources:** [pyproject.toml:18-126]()

### Main Dependencies

The main dependency group is installed with every DeepEval installation. These dependencies fall into several categories:

*   **Testing Framework** [pyproject.toml:22-26](): Core `pytest` and extensions for parallel execution (`pytest-xdist`), test repetition, failure reruns, and async support (`pytest-asyncio`).
*   **CLI & User Interface** [pyproject.toml:27-29, 33-34, 48](): `typer` and `click` provide the command-line interface, while `rich` and `tabulate` handle formatted output. `pyfiglet` generates the CLI banner.
*   **Observability** [pyproject.toml:28, 39-41](): `sentry-sdk` for error tracking, `posthog` for analytics, and `opentelemetry-api/sdk` for distributed tracing.
*   **Network & Async Utilities** [pyproject.toml:20, 32, 37-38, 49](): HTTP clients (`requests`, `aiohttp`), async utilities (`nest_asyncio`), retry logic (`tenacity`), and environment variable loading (`python-dotenv`).
*   **Data Validation** [pyproject.toml:50-51](): `pydantic` (v2.11.7) for data validation and `pydantic-settings` (v2.10.1) for configuration management.

**Sources:** [pyproject.toml:18-56]()

### Optional Extras and Integrations

DeepEval provides optional dependency groups for framework integrations and specialized features:

#### Inspect TUI
The `inspect` extra [pyproject.toml:58-58]() enables the local Terminal User Interface (TUI) for browsing test runs by installing `textual` and `pyperclip`.

#### Integrations Group
This group [pyproject.toml:98-117]() includes support for `crewai`, `pydantic-ai-slim`, `llama-index`, `openai-agents`, and `google-adk`. These are restricted to Python versions up to `<3.14` or `<3.15` and are tested in CI [test_integrations.yml:88-100](). Note that `pydantic-ai-slim` is used with the `openai` extra specifically to avoid quarantined packages [pyproject.toml:103-113]().

#### LangChain Group
This group [pyproject.toml:119-126]() pins specific versions of `langchain` (1.2.4), `langchain-openai` (1.1.7), and `langgraph` (1.0.7) to ensure stable integration.

**Sources:** [pyproject.toml:57-58](), [pyproject.toml:98-126](), [.github/workflows/test_integrations.yml:88-100]()

---

## Entry Points and Plugin Registration

DeepEval exposes two primary entry points: a CLI command and a pytest plugin.

### Entry Point Configuration

```mermaid
graph LR
    subgraph "pyproject.toml Configuration"
        CLI_Entry["[tool.poetry.scripts]<br/>deepeval = 'deepeval.cli.main:app'"]
        Plugin_Entry["[tool.poetry.plugins.pytest11]<br/>deepeval = 'deepeval.plugins.plugin'"]
    end
    
    subgraph "Code Implementation"
        CLI_Main["deepeval.cli.main:app<br/>(Typer Instance)"]
        Plugin_Module["deepeval.plugins.plugin<br/>(Pytest Hooks)"]
    end
    
    subgraph "User Invocation"
        Shell["$ deepeval test run"]
        Pytest["$ pytest"]
    end
    
    CLI_Entry --> CLI_Main
    Plugin_Entry --> Plugin_Module
    
    Shell --> CLI_Entry
    Pytest --> Plugin_Entry
```

**Sources:** [pyproject.toml:12-16]()

### CLI Entry Point
The `deepeval` command is mapped to the `app` object in `deepeval.cli.main` [pyproject.toml:13-13](). This is a `Typer` application that handles commands for running tests, managing datasets, and authenticating with Confident AI.

### Pytest Plugin Entry Point
DeepEval registers itself as a `pytest11` plugin [pyproject.toml:15-16](). This allows `pytest` to automatically discover and load the DeepEval plugin located in `deepeval.plugins.plugin` [deepeval/plugins/plugin.py:1-10](). The plugin implements hooks for test collection and execution, enabling the use of `deepeval` specific features within standard `pytest` runs.

**Sources:** [pyproject.toml:12-16](), [deepeval/plugins/plugin.py:1-10]()

---

## Tool Configuration

Development tool settings are centralized in `pyproject.toml`.

### Code Quality (Black & Ruff)
Both `black` [pyproject.toml:79-81]() and `ruff` [pyproject.toml:82-84]() are configured with a `line-length` of 80 characters to maintain consistent formatting across the codebase.

### Pytest Configuration
The `[tool.pytest.ini_options]` section [pyproject.toml:89-97]() configures the test environment:
*   **Default Markers**: `skip_test` is excluded by default [pyproject.toml:90-92]().
*   **Dotenv Support**: The `enable_dotenv` marker allows tests to explicitly opt-in to loading `.env` files via `autoload_dotenv()` [pyproject.toml:93-94]().
*   **Asyncio**: Configured to `auto` mode with `function` scope for fixtures [pyproject.toml:95-96]().

**Sources:** [pyproject.toml:79-97]()

---

## Build System Configuration

DeepEval uses Poetry's build system [pyproject.toml:85-87]():

```toml
[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
```

This configuration ensures that the package can be built and installed using standard PEP 517 tools. The build process excludes the `tests/`, `tracing_tests/`, and `scripts/` directories [pyproject.toml:10-10]() to keep the distribution package lightweight.

**Sources:** [pyproject.toml:10-10](), [pyproject.toml:85-87]()

---

# Page: Settings and Environment Variables

# Settings and Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [deepeval/cli/dotenv_handler.py](deepeval/cli/dotenv_handler.py)
- [deepeval/config/logging.py](deepeval/config/logging.py)
- [deepeval/config/settings.py](deepeval/config/settings.py)
- [deepeval/config/settings_manager.py](deepeval/config/settings_manager.py)
- [deepeval/constants.py](deepeval/constants.py)
- [deepeval/models/llms/openrouter_model.py](deepeval/models/llms/openrouter_model.py)
- [deepeval/models/retry_policy.py](deepeval/models/retry_policy.py)
- [tests/test_core/conftest.py](tests/test_core/conftest.py)
- [tests/test_core/test_config/test_settings.py](tests/test_core/test_config/test_settings.py)
- [tests/test_core/test_evaluation/test_end_to_end/test_configs.py](tests/test_core/test_evaluation/test_end_to_end/test_configs.py)
- [tests/test_core/test_evaluation/test_execute/test_execute_conversational_test_case.py](tests/test_core/test_evaluation/test_execute/test_execute_conversational_test_case.py)
- [tests/test_core/test_evaluation/test_execute/test_execute_llm_test_case.py](tests/test_core/test_evaluation/test_execute/test_execute_llm_test_case.py)
- [tests/test_core/test_evaluation/test_execute/test_execute_mllm_test_case.py](tests/test_core/test_evaluation/test_execute/test_execute_mllm_test_case.py)
- [tests/test_core/test_evaluation/test_execute/test_execute_timeouts.py](tests/test_core/test_evaluation/test_execute/test_execute_timeouts.py)
- [tests/test_core/test_evaluation/test_printing.py](tests/test_core/test_evaluation/test_printing.py)
- [tests/test_core/test_imports.py](tests/test_core/test_imports.py)
- [tests/test_core/test_models/test_azure_retry_config.py](tests/test_core/test_models/test_azure_retry_config.py)
- [tests/test_core/test_models/test_openai_retry_policy.py](tests/test_core/test_models/test_openai_retry_policy.py)
- [tests/test_core/test_models/test_openrouter_model.py](tests/test_core/test_models/test_openrouter_model.py)
- [tests/test_core/test_retry_policy.py](tests/test_core/test_retry_policy.py)
- [tests/test_core/test_run/__init__.py](tests/test_core/test_run/__init__.py)
- [tests/test_core/test_run/test_turns_table.py](tests/test_core/test_run/test_turns_table.py)
- [tests/test_core/test_utils.py](tests/test_core/test_utils.py)
- [tests/test_integrations/test_openrouter/test_openrouter_generation.py](tests/test_integrations/test_openrouter/test_openrouter_generation.py)

</details>



## Purpose and Scope

This document describes DeepEval's configuration system, including the `Settings` object, environment variable loading, configuration precedence, and the mechanisms for persisting settings. It covers how settings are read from multiple sources, how secrets are handled differently from non-secrets, and how the CLI commands and internal logic modify configuration.

For information about using CLI commands to configure providers, see [DeepEval CLI](#7.1). For details on how model providers are initialized using these settings, see [Model Configuration and Initialization](#6.2).

## Settings Object Architecture

DeepEval uses a centralized `Settings` class (a Pydantic `BaseSettings` model) that holds all configuration. This object is accessible via `get_settings()` and provides type-safe access to all environment variables and configuration options. [deepeval/config/settings.py:33-43]().

Title: Settings Entity Architecture
```mermaid
graph TB
    subgraph "Settings Definition"
        SettingsClass["Settings class<br/>deepeval.config.settings.Settings"]
        Fields["Model Fields<br/>API keys, model names,<br/>flags, costs, etc."]
        Validators["Field Validators<br/>Type coercion,<br/>SecretStr handling"]
    end
    
    subgraph "Field Categories"
        General["General Settings<br/>LOG_LEVEL<br/>DEEPEVAL_VERBOSE_MODE<br/>DEEPEVAL_DEFAULT_SAVE"]
        Confident["Confident AI<br/>API_KEY<br/>CONFIDENT_API_KEY<br/>CONFIDENT_REGION"]
        ModelConfig["Model Configuration<br/>USE_*_MODEL flags<br/>*_MODEL_NAME<br/>*_API_KEY"]
        CostTracking["Cost Settings<br/>*_COST_PER_INPUT_TOKEN<br/>*_COST_PER_OUTPUT_TOKEN"]
        Debug["Debug Settings<br/>DEEPEVAL_DEBUG_ASYNC<br/>GRPC_LOGGING<br/>CONFIDENT_TRACE_*"]
    end
    
    subgraph "Access Patterns"
        GetSettings["get_settings()<br/>deepeval.config.settings.get_settings"]
        DirectAccess["settings.OPENAI_API_KEY<br/>Direct field access"]
        EditContext["settings.edit(save=...)<br/>deepeval.config.settings.Settings.edit"]
    end
    
    SettingsClass --> Fields
    Fields --> Validators
    
    Fields --> General
    Fields --> Confident
    Fields --> ModelConfig
    Fields --> CostTracking
    Fields --> Debug
    
    GetSettings --> DirectAccess
    GetSettings --> EditContext
```

**Settings Object Structure**

The `Settings` object contains fields for:
- **General configuration**: `LOG_LEVEL`, `DEEPEVAL_VERBOSE_MODE`, `DEEPEVAL_DEFAULT_SAVE`. [deepeval/config/settings.py:114-116]().
- **Confident AI integration**: `CONFIDENT_API_KEY`, `CONFIDENT_REGION`, `CONFIDENT_BASE_URL`. [deepeval/constants.py:14-18]().
- **Provider selection flags**: `USE_OPENAI_MODEL`, `USE_AZURE_OPENAI`, `USE_ANTHROPIC_MODEL`, etc. [tests/test_core/test_config/test_settings.py:64-70]().
- **Authentication**: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`, etc. (stored as `SecretStr`). [deepeval/config/settings.py:22-33]().
- **Retry/Timeout configuration**: `DEEPEVAL_RETRY_MAX_ATTEMPTS`, `DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS`, `DEEPEVAL_SDK_RETRY_PROVIDERS`. [deepeval/models/retry_policy.py:19-32]().

**Secret Field Detection**

Fields typed as `SecretStr` or `Union` containing `SecretStr` are automatically detected by `_is_secret_key()` [deepeval/config/settings.py:93-103](). This prevents secrets from being persisted to the legacy JSON keystore in plain text [deepeval/config/settings.py:162-175]().

Sources: [deepeval/config/settings.py:33-103](), [deepeval/models/retry_policy.py:19-32](), [deepeval/constants.py:14-18]()

## Configuration Sources and Precedence

DeepEval loads configuration from multiple sources with a well-defined precedence order.

Title: Configuration Precedence and Data Flow
```mermaid
graph LR
    subgraph "Configuration Sources (Lowest → Highest Precedence)"
        JSONStore[".deepeval/.deepeval<br/>(Legacy JSON keystore)<br/>Non-secrets only"]
        EnvBase[".env<br/>(Base environment)"]
        EnvEnv[".env.&lt;APP_ENV&gt;<br/>(Environment-specific)"]
        EnvLocal[".env.local<br/>(Local overrides)"]
        ProcessEnv["Process Environment<br/>(Highest priority)"]
    end
    
    subgraph "Resolution Flow"
        SettingsInit["Settings initialization<br/>get_settings()"]
        DotenvLoad["autoload_dotenv()<br/>ENV_DIR_PATH or CWD"]
        LegacyFallback["_merge_legacy_keyfile_into_env()"]
        FinalValue["Final Settings Instance"]
    end
    
    JSONStore --> LegacyFallback
    EnvBase --> DotenvLoad
    EnvEnv --> DotenvLoad
    EnvLocal --> DotenvLoad
    DotenvLoad --> SettingsInit
    ProcessEnv --> SettingsInit
    
    SettingsInit --> LegacyFallback
    LegacyFallback --> FinalValue
```

**Precedence Order (Lowest to Highest)**

1. **Legacy JSON keystore** (`.deepeval/.deepeval`) - Merged into environment for known fields if not already set. [deepeval/config/settings.py:106-116]().
2. **`.env`** - Base environment file. [deepeval/config/settings.py:212]().
3. **`.env.<APP_ENV>`** - Environment-specific file (e.g., `.env.production`). [deepeval/config/settings.py:224]().
4. **`.env.local`** - Local overrides (git-ignored). [deepeval/config/settings.py:213]().
5. **Process environment variables** - Highest priority, never overridden by file values. [deepeval/config/settings.py:231]().

**Environment Variable Loading**

Dotenv files are loaded via `autoload_dotenv()` [deepeval/config/settings.py:191](). It searches the directory specified by `ENV_DIR_PATH` or defaults to the current working directory [deepeval/config/settings.py:205-209](). Loading can be disabled entirely with `DEEPEVAL_DISABLE_DOTENV=1` [deepeval/config/settings.py:202-203]().

Sources: [deepeval/config/settings.py:106-231](), [tests/test_core/test_config/test_settings.py:15-41]()

## Legacy JSON Keystore

DeepEval maintains a legacy JSON file at `.deepeval/.deepeval` (controlled by `KEY_FILE` and `HIDDEN_DIR` constants). [deepeval/constants.py:5-6]().

Title: Legacy Keystore Entity Space
```mermaid
graph TB
    subgraph "Legacy Logic"
        MergeLegacy["_merge_legacy_keyfile_into_env()<br/>deepeval.config.settings"]
        FindEnum["_find_legacy_enum(env_key)<br/>deepeval.config.settings"]
        Mapping["JSON Key (Value) → Env Key (Name)"]
    end
    
    subgraph "Legacy Storage"
        JSONFile[".deepeval/.deepeval"]
        LegacySecretWarn["_LEGACY_KEYFILE_SECRET_WARNED<br/>Set for tracking warnings"]
    end
    
    MergeLegacy --> JSONFile
    MergeLegacy --> Mapping
    Mapping --> LegacySecretWarn
    LegacySecretWarn -->|Warning| Logger["Python Logging"]
```

**JSON Keystore Behavior**

The `_merge_legacy_keyfile_into_env()` function handles backwards compatibility by injecting values from the JSON store into `os.environ` [deepeval/config/settings.py:106-116]().
- **Process env always wins**: Values are only injected if the key is missing from `os.environ` [deepeval/config/settings.py:156-157]().
- **Secret Handling**: If a secret is read from the legacy file, a deprecation warning is issued, advising the user to move it to a `.env` file [deepeval/config/settings.py:162-175]().

Sources: [deepeval/config/settings.py:106-178](), [deepeval/constants.py:5-6]()

## CLI and Runtime Settings Management

DeepEval provides an `edit()` context manager on the `Settings` object to coordinate updates and persistence. [deepeval/config/settings.py:7-10]().

Title: Configuration Management Flow
```mermaid
graph TB
    subgraph "Runtime Modification"
        EditCtx["Settings.edit(save=...)<br/>Context Manager"]
        UpdateFn["update_settings_and_persist()<br/>deepeval.config.settings_manager"]
        DotenvH["DotenvHandler<br/>deepeval.cli.dotenv_handler"]
    end
    
    subgraph "Persistence Targets"
        OsEnv["os.environ"]
        DotenvFile[".env / .env.local"]
        LiveSettings["Live Settings Singleton"]
    end
    
    EditCtx --> UpdateFn
    UpdateFn --> LiveSettings
    UpdateFn --> OsEnv
    UpdateFn --> DotenvH
    DotenvH --> DotenvFile
```

**Settings Edit Context Manager**

The `edit()` context manager (and the internal `_SettingsEditCtx`) tracks changes during its lifecycle. Upon exit, it calls `update_settings_and_persist()` to synchronize the live singleton, the process environment, and optionally a `.env` file [deepeval/config/settings_manager.py:63-77]().

**Persistence and Save Options**

The `save` parameter (or `DEEPEVAL_DEFAULT_SAVE` environment variable) determines where changes are written [deepeval/config/settings_manager.py:43-60]().
- **`persist=False`**: Updates the live object and `os.environ` but skips disk persistence [tests/test_core/test_config/test_settings.py:80-110]().
- **`save="dotenv:.env.local"`**: Uses the `DotenvHandler` to upsert or unset keys in the specified file [deepeval/config/settings_manager.py:130-136]().

Sources: [deepeval/config/settings.py:57-60](), [deepeval/config/settings_manager.py:1-138](), [tests/test_core/test_config/test_settings.py:80-143]()

## Validation and Type Coercion

The `Settings` class uses Pydantic field validators and utility functions to ensure configuration integrity. [deepeval/config/settings.py:22-33]().

**Coercion Logic**

- **Boolean Parsing**: Strings like "true", "1", and "yes" are coerced to `True` [deepeval/config/utils.py:49]().
- **List Handling**: Environment variables representing lists (e.g., `DEEPEVAL_SDK_RETRY_PROVIDERS`) are parsed and deduplicated [deepeval/config/utils.py:46-48]().
- **Constraint Validation**: Numeric fields like `CONFIDENT_TRACE_SAMPLE_RATE` are validated to be within specific ranges (e.g., 0.0 to 1.0) [deepeval/config/settings.py:58]().

**Auto-Refresh Mechanism**

The `get_settings()` function implements an auto-refresh logic. If `os.environ` is modified after the `Settings` singleton is first created, it detects the change and re-initializes a fresh instance to ensure consistency [tests/test_core/test_config/test_settings.py:61-71]().

Sources: [deepeval/config/settings.py:1-60](), [deepeval/config/utils.py:45-51](), [tests/test_core/test_config/test_settings.py:61-78]()

## Retry and Timeout Configuration

DeepEval exposes granular control over provider retry behavior and task timeouts through the `Settings` object and environment variables. [deepeval/models/retry_policy.py:19-32]().

| Setting | Default | Description |
|---------|---------|-------------|
| `DEEPEVAL_RETRY_MAX_ATTEMPTS` | 2 | Maximum attempts for transient failures. [deepeval/models/retry_policy.py:20](). |
| `DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS` | 0 | Timeout for a single provider request. [deepeval/models/retry_policy.py:136](). |
| `DEEPEVAL_SDK_RETRY_PROVIDERS` | `[]` | Providers that bypass DeepEval retries for SDK-native ones. [deepeval/models/retry_policy.py:27](). |
| `DEEPEVAL_DISABLE_TIMEOUTS` | `False` | Global flag to disable all timeout logic. [deepeval/models/retry_policy.py:89-90](). |

**Timeout Resolution**

The function `resolve_effective_attempt_timeout()` calculates the actual timeout for a provider call by taking the minimum of the configured per-attempt timeout and the remaining outer task budget (stored in `_OUTER_DEADLINE` context variable) [deepeval/models/retry_policy.py:121-145]().

Sources: [deepeval/models/retry_policy.py:1-145](), [deepeval/config/settings.py:61-66]()

---

# Page: Provider Configuration Management

# Provider Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/cli/main.py](deepeval/cli/main.py)
- [deepeval/cli/server.py](deepeval/cli/server.py)
- [deepeval/cli/utils.py](deepeval/cli/utils.py)
- [deepeval/config/logging.py](deepeval/config/logging.py)
- [deepeval/config/settings.py](deepeval/config/settings.py)
- [deepeval/config/settings_manager.py](deepeval/config/settings_manager.py)
- [deepeval/constants.py](deepeval/constants.py)
- [deepeval/key_handler.py](deepeval/key_handler.py)
- [deepeval/metrics/utils.py](deepeval/metrics/utils.py)
- [deepeval/models/__init__.py](deepeval/models/__init__.py)
- [deepeval/models/llms/__init__.py](deepeval/models/llms/__init__.py)
- [deepeval/models/retry_policy.py](deepeval/models/retry_policy.py)
- [tests/test_core/conftest.py](tests/test_core/conftest.py)
- [tests/test_core/test_config/test_settings.py](tests/test_core/test_config/test_settings.py)
- [tests/test_core/test_evaluation/test_execute/test_execute_timeouts.py](tests/test_core/test_evaluation/test_execute/test_execute_timeouts.py)
- [tests/test_core/test_evaluation/test_printing.py](tests/test_core/test_evaluation/test_printing.py)
- [tests/test_core/test_models/test_azure_retry_config.py](tests/test_core/test_models/test_azure_retry_config.py)
- [tests/test_core/test_models/test_openai_retry_policy.py](tests/test_core/test_models/test_openai_retry_policy.py)
- [tests/test_core/test_retry_policy.py](tests/test_core/test_retry_policy.py)
- [tests/test_core/test_run/__init__.py](tests/test_core/test_run/__init__.py)
- [tests/test_core/test_run/test_turns_table.py](tests/test_core/test_run/test_turns_table.py)
- [tests/test_core/test_utils.py](tests/test_core/test_utils.py)

</details>



## Purpose and Scope

This document explains how DeepEval manages LLM and embedding provider configuration, including the provider selection mechanism, CLI commands for switching providers, and the interaction between environment variables, dotenv files, and the legacy JSON keystore. For general settings management, see **8.2 Settings and Environment Variables**. For information about model abstractions and initialization logic, see **6.2 Model Configuration and Initialization**.

Provider configuration management enables users to:
- Switch between multiple LLM providers (OpenAI, Azure OpenAI, Anthropic, Bedrock, Gemini, etc.) [deepeval/key_handler.py:61-171]().
- Configure provider-specific settings (model name, endpoint, deployment, API keys) [deepeval/cli/main.py:6-16]().
- Persist configurations to dotenv files or the legacy JSON keystore [deepeval/config/settings.py:1-10]().
- Automatically select the active provider based on `USE_*` flags [deepeval/cli/utils.py:190-223]().

## Provider Selection Architecture

### USE_* Flags and Mutual Exclusivity

DeepEval uses boolean `USE_*` flags to determine which provider is active. Each provider has a corresponding flag defined in the `ModelKeyValues` and `EmbeddingKeyValues` enums [deepeval/key_handler.py:61-185]().

| Provider | Flag |
|----------|------|
| OpenAI | `USE_OPENAI_MODEL` |
| Azure OpenAI | `USE_AZURE_OPENAI` |
| Anthropic | `USE_ANTHROPIC_MODEL` |
| AWS Bedrock | `USE_AWS_BEDROCK_MODEL` |
| Gemini | `USE_GEMINI_MODEL` |
| Grok | `USE_GROK_MODEL` |
| DeepSeek | `USE_DEEPSEEK_MODEL` |
| Kimi/Moonshot | `USE_MOONSHOT_MODEL` |
| LiteLLM | `USE_LITELLM` |
| Portkey | `USE_PORTKEY_MODEL` |
| OpenRouter | `USE_OPENROUTER_MODEL` |
| Local/Ollama | `USE_LOCAL_MODEL` |

These flags are mutually exclusive—only one should be active at a time. The CLI commands automatically enforce this by disabling all other `USE_*` flags when enabling a specific provider [deepeval/cli/utils.py:190-223]().

### Diagram: Model Provider Selection Logic

This diagram maps the natural language intent of selecting a provider to the code entities in `deepeval/metrics/utils.py`.

```mermaid
graph TB
    subgraph "initialize_model() [deepeval/metrics/utils.py]"
        Check["initialize_model(model) called"]
        Check --> IsNative{"is_native_model()?"}
        IsNative -->|Yes| Return["Return model, True"]
        IsNative -->|No| CheckType{"isinstance(DeepEvalBaseLLM)?"}
        CheckType -->|Yes| ReturnCustom["Return model, False"]
        CheckType -->|No| CheckFlags["Check USE_* flags"]
        
        CheckFlags --> OpenAI["should_use_openai_model()"]
        OpenAI -->|Yes| GPT["Return GPTModel(), True"]
        OpenAI -->|No| Gemini["should_use_gemini_model()"]
        Gemini -->|Yes| GeminiM["Return GeminiModel(), True"]
        Gemini -->|No| LiteLLM["should_use_litellm()"]
        LiteLLM -->|Yes| LiteM["Return LiteLLMModel(), True"]
        LiteLLM -->|No| Azure["should_use_azure_openai()"]
        Azure -->|Yes| AzureM["Return AzureOpenAIModel(), True"]
        Azure -->|No| Anthropic["should_use_anthropic_model()"]
        Anthropic -->|Yes| AnthropicM["Return AnthropicModel(), True"]
        Anthropic -->|No| Fallback["Fallback to GPTModel()"]
    end
```

Sources: [deepeval/metrics/utils.py:533-573](), [deepeval/key_handler.py:61-171]()

### Flag Storage and Precedence

Provider flags are stored in three locations with the following precedence (highest to lowest):

1.  **Process environment variables**: Set at runtime or loaded from dotenv [deepeval/config/settings.py:155-156]().
2.  **Dotenv files**: `.env`, `.env.<APP_ENV>`, and `.env.local` (lowest to highest precedence) [deepeval/config/settings.py:191-230]().
3.  **Legacy JSON keystore**: `.deepeval/.deepeval` (fallback only) [deepeval/config/settings.py:106-178]().

The `KeyFileHandler` class manages the legacy JSON keystore [deepeval/key_handler.py:186-213](), while dotenv files are handled by the `DotenvHandler` utility [deepeval/cli/dotenv_handler.py:1-50]().

Sources: [deepeval/key_handler.py:186-213](), [deepeval/cli/utils.py:149-177](), [deepeval/config/settings.py:1-10]().

## CLI Provider Commands

### Command Structure

All provider commands follow a consistent pattern [deepeval/cli/main.py:1-16]():

```bash
deepeval set-<provider> [flags] [--save=dotenv[:path]] [--quiet]
deepeval unset-<provider> [--save=dotenv[:path]] [--quiet]
```

General behavior for all `set-*` / `unset-*` commands:
*   **Non-secret settings** (model name, endpoint, deployment) are persisted in the hidden `.deepeval/.deepeval` JSON store [deepeval/cli/main.py:6-7]().
*   **Secrets** (API keys) are **never** written to the JSON store [deepeval/cli/main.py:8]().
*   If `--save=dotenv[:path]` is passed, both secrets and non-secrets are written to the specified dotenv file (default: `.env.local`) [deepeval/cli/main.py:9-11]().

Sources: [deepeval/cli/main.py:1-16](), [deepeval/cli/main.py:109-140]().

### Provider Switching Mechanism

The core switching logic is implemented in `switch_model_provider()`, which ensures mutual exclusivity of `USE_*` flags by clearing existing flags before setting the new one [deepeval/cli/utils.py:190-223]().

### Diagram: Provider Switching Flow

This diagram illustrates the data flow when switching providers via the CLI, involving `KeyFileHandler` and `DotenvHandler`.

```mermaid
flowchart TD
    Start["switch_model_provider(target, save) [deepeval/cli/utils.py]"] --> Determine["Determine flag group"]
    Determine --> IsLLM{"target is ModelKeyValues?"}
    IsLLM -->|Yes| LLMKeys["keys_to_clear = USE_LLM_KEYS"]
    IsLLM -->|No| EmbedKeys["keys_to_clear = USE_EMBED_KEYS"]
    
    LLMKeys --> ClearJSON["KEY_FILE_HANDLER.remove_key(legacy)"]
    EmbedKeys --> ClearJSON
    
    ClearJSON --> SetTarget["KEY_FILE_HANDLER.write_key(target, 'YES')"]
    SetTarget --> CheckSave{"save provided?"}
    CheckSave -->|No| Done["Return (True, None)"]
    CheckSave -->|Yes| UnsetDotenv["unset_environ_in_store(keys_to_clear, save)"]
    UnsetDotenv --> SetDotenv["save_environ_to_store({target: 'true'}, save)"]
    SetDotenv --> ReturnPath["Return (True, path)"]
```

Sources: [deepeval/cli/utils.py:190-223](), [deepeval/key_handler.py:193-213]().

## Secret Handling

### Secret vs Non-Secret Settings

DeepEval distinguishes between secret and non-secret settings to prevent leaking API keys into the local JSON keystore [deepeval/key_handler.py:198-205]().

**Secrets (API keys):**
*   Never written to `.deepeval/.deepeval` JSON keystore [deepeval/key_handler.py:198]().
*   Only persisted to dotenv files if `--save` is used [deepeval/cli/main.py:9-11]().
*   Identified by `SecretStr` type annotation in the `Settings` model [deepeval/key_handler.py:23-33]().

**Non-secrets (model names, endpoints, costs):**
*   Written to JSON keystore [deepeval/cli/main.py:6-7]().
*   Persisted to dotenv if `--save` is used [deepeval/cli/main.py:9-11]().

Sources: [deepeval/key_handler.py:18-45](), [deepeval/key_handler.py:193-215](), [deepeval/cli/main.py:1-16]().

### Secret Detection Mechanism

The `_secret_env_keys()` function uses reflection on the `Settings` class to identify fields that must be treated as secrets [deepeval/key_handler.py:18-33]().

```python
@lru_cache(maxsize=1)
def _secret_env_keys() -> frozenset[str]:
    # Lazy import avoids cycles at import time
    from deepeval.config.settings import Settings

    secret_keys: set[str] = set()
    for env_key, field in Settings.model_fields.items():
        ann = field.annotation
        if ann is SecretStr:
            secret_keys.add(env_key)
            continue

        origin = get_origin(ann)
        if origin is Union and any(a is SecretStr for a in get_args(ann)):
            secret_keys.add(env_key)

    return frozenset(secret_keys)
```

Sources: [deepeval/key_handler.py:17-33]().

### Legacy Keystore Integration

For backward compatibility, DeepEval merges values from the legacy `.deepeval/.deepeval` JSON keystore into `os.environ` during initialization [deepeval/config/settings.py:106-178]().

*   **Precedence**: Process Env > Dotenv > Legacy JSON [deepeval/config/settings.py:116]().
*   **Security**: If a secret key is found in the legacy JSON file, a warning is issued recommending migration to environment variables [deepeval/config/settings.py:162-175]().

Sources: [deepeval/config/settings.py:106-178](), [deepeval/key_handler.py:198-205]().

## Configuration Precedence Summary

When DeepEval determines which provider or setting to use, it follows this precedence:

1.  **Explicit parameters** passed to classes/functions (e.g., passing a model to a metric).
2.  **Process environment variables** (`os.environ`).
3.  **Dotenv files**: Loaded via `autoload_dotenv()` with the order `.env` < `.env.{APP_ENV}` < `.env.local` [deepeval/config/settings.py:191-230]().
4.  **Legacy JSON keystore** (`.deepeval/.deepeval`) [deepeval/config/settings.py:106-178]().

Sources: [deepeval/config/settings.py:1-10](), [deepeval/config/settings.py:106-178](), [deepeval/metrics/utils.py:533-573]().

---

# Page: Version Management and Telemetry

# Version Management and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test_integrations.yml](.github/workflows/test_integrations.yml)
- [.scripts/changelog/generate.py](.scripts/changelog/generate.py)
- [CITATION.cff](CITATION.cff)
- [deepeval/__init__.py](deepeval/__init__.py)
- [deepeval/_version.py](deepeval/_version.py)
- [deepeval/evaluate/compare.py](deepeval/evaluate/compare.py)
- [deepeval/models/llms/constants.py](deepeval/models/llms/constants.py)
- [deepeval/plugins/plugin.py](deepeval/plugins/plugin.py)
- [deepeval/telemetry.py](deepeval/telemetry.py)
- [docs/content/changelog/changelog-2024.mdx](docs/content/changelog/changelog-2024.mdx)
- [docs/content/changelog/index.mdx](docs/content/changelog/index.mdx)
- [docs/lib/generated/changelog-contributors.json](docs/lib/generated/changelog-contributors.json)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/test_confident/test_compare.py](tests/test_confident/test_compare.py)
- [tests/test_integrations/test_langgraph/apps/main.py](tests/test_integrations/test_langgraph/apps/main.py)
- [tests/test_integrations/test_langgraph/test_create_task.py](tests/test_integrations/test_langgraph/test_create_task.py)

</details>



## Purpose and Scope

This document covers DeepEval's version management and telemetry systems:

1.  **Version Management**: How the package version is defined, propagated, and displayed across distribution files and the CLI.
2.  **Telemetry System**: Anonymous usage data collection to improve the framework, including event tracking, feature usage monitoring, and opt-out mechanisms.
3.  **Integration Event Capture**: Tracking the use of specific framework integrations (e.g., LangChain, LlamaIndex) to understand ecosystem usage.

For provider-specific configuration, see [8.3 Provider Configuration Management](). For general settings management, see [8.2 Settings and Environment Variables]().

---

## Version Management System

DeepEval uses a centralized version string that propagates to multiple distribution and metadata files. The version management system ensures consistency across package metadata, CLI output, and citation information.

### Version Source of Truth

```mermaid
flowchart TD
    _version["deepeval/_version.py<br/>__version__ = '4.0.3'"]
    pyproject["pyproject.toml<br/>version = '4.0.3'"]
    citation["CITATION.cff<br/>version: 4.0.3"]
    metadata["Package Metadata<br/>importlib.metadata"]
    
    _version -->|"Referenced by"| pyproject
    _version -->|"Referenced by"| citation
    pyproject -->|"Builds"| metadata
    
    cli["CLI --version Command"]
    metadata -->|"Reads from"| cli
    _version -->|"Fallback if<br/>not installed"| cli
```

**Version Storage Locations**

The version number is stored and synchronized across:

| File | Location | Purpose |
| :--- | :--- | :--- |
| `_version.py` | [deepeval/_version.py:1]() | Primary version string definition |
| `pyproject.toml` | [pyproject.toml:3]() | Poetry package metadata |
| `CITATION.cff` | [CITATION.cff:9]() | Academic citation metadata |
| Package metadata | Built by Poetry | Installed package version (queryable via `importlib.metadata`) |

Sources: [deepeval/_version.py:1](), [pyproject.toml:1-10](), [CITATION.cff:1-16]()

### Update Warnings

DeepEval includes a mechanism to check for newer versions on PyPI. This is an **opt-in** feature controlled by the `DEEPEVAL_UPDATE_WARNING_OPT_IN` environment variable.

*   **Function**: `check_for_update()` [deepeval/__init__.py:100-125]()
*   **Logic**: Fetches the latest version from `https://pypi.org/pypi/deepeval/json` [deepeval/__init__.py:105-108]() and compares it with the local `__version__` using `compare_versions()` [deepeval/__init__.py:93-97]().
*   **Notification**: Issues a `warnings.warn` if a newer version is available [deepeval/__init__.py:110-113]().

Sources: [deepeval/__init__.py:93-134]()

---

## Telemetry System

DeepEval includes an optional telemetry system that collects anonymous usage data. It uses **PostHog** for event tracking and **Sentry** for error reporting (if opted-in).

### Telemetry Implementation and Data Flow

The telemetry module [deepeval/telemetry.py]() initializes tracking clients and provides context managers for capturing specific framework actions.

```mermaid
flowchart TB
    subgraph "Natural Language Space (User Actions)"
        run_eval["Run evaluate()"]
        run_compare["Run compare()"]
        use_synth["Use Synthesizer"]
        use_tracing["Tracing Integration"]
    end

    subgraph "Code Entity Space (deepeval/telemetry.py)"
        PosthogClient["Posthog(project_api_key=...)"]
        SentryClient["sentry_sdk.init(dsn=...)"]
        CaptureEval["capture_evaluation_run(type)"]
        CaptureMetric["capture_metric_type(metric_name)"]
        FeatureEnum["Feature (Enum)"]
        BaseProps["_base_properties()"]
    end

    subgraph "External Infrastructure"
        PH_Server["PostHog (us.i.posthog.com)"]
        Sentry_Server["Sentry Ingest"]
    end

    run_eval --> CaptureEval
    run_compare --> CaptureEval
    use_synth --> CaptureMetric
    use_tracing --> FeatureEnum
    CaptureEval --> BaseProps
    BaseProps --> PosthogClient
    PosthogClient --> PH_Server
    SentryClient --> Sentry_Server
```

### Telemetry Configuration and Opt-Out

Telemetry is enabled by default but respects several opt-out and environment flags:

1.  **Global Opt-Out**: Setting `DEEPEVAL_TELEMETRY_OPT_OUT=1` disables PostHog and Sentry initialization [deepeval/telemetry.py:37-39]().
2.  **Error Reporting**: Error tracking via Sentry requires `ERROR_REPORTING=1` [deepeval/telemetry.py:130]() and is only active if the system is not blocked by a firewall [deepeval/telemetry.py:131]().
3.  **Anonymization**: Sentry is configured with `send_default_pii=False` and `attach_stacktrace=False` [deepeval/telemetry.py:118-119]().
4.  **IP Anonymization**: The system attempts a background fetch of the public IP via `_resolve_public_ip_async()` for geographic usage stats [deepeval/telemetry.py:63-81](), but this is bypassed if the user opts out [deepeval/telemetry.py:87]().

Sources: [deepeval/telemetry.py:37-145](), [pyproject.toml:28,43-46]()

### Event Capture and Integration Tracking

DeepEval tracks usage across functional "Features" [deepeval/telemetry.py:17-27]() and automatically detects active framework integrations.

| Feature | Code Constant | Tracked Actions |
| :--- | :--- | :--- |
| Red Teaming | `Feature.REDTEAMING` | Vulnerability scanning and attacks |
| Synthesizer | `Feature.SYNTHESIZER` | Data generation workflows |
| Evaluation | `Feature.EVALUATION` | `evaluate()` and `assert_test()` calls |
| Tracing | `Feature.TRACING_INTEGRATION` | Use of framework observers and integrations |

**Integration Detection**
The framework tracks active integrations via `_installed_integrations` [deepeval/telemetry.py:164](). These are captured during the lifecycle of the application and appended to the `integrations` property in PostHog events via `_base_properties()` [deepeval/telemetry.py:167-185]().

**Context Managers**
The framework uses Python context managers to wrap logic. For example, `capture_evaluation_run` records whether an evaluation was a standard run or a traceable component evaluation [deepeval/telemetry.py:194-219]().

```python
@contextmanager
def capture_evaluation_run(type: str):
    if telemetry_opt_out():
        yield
    else:
        # ... logic to determine Feature type ...
        properties = _base_properties()
        posthog.capture(distinct_id=distinct_id, event=f"Ran {type}", properties=properties)
        yield
```

Sources: [deepeval/telemetry.py:164-219](), [deepeval/evaluate/compare.py:80]()

### Local Data Management

DeepEval manages local hidden files to persist anonymous identifiers and cache data. The system automatically migrates files to the `.deepeval` hidden directory [deepeval/telemetry.py:87-106]().

*   **Telemetry ID**: Stored in `.deepeval/.deepeval_telemetry.txt` [deepeval/telemetry.py:29-30]().
*   **Cache Migration**: Moves `.deepeval-cache.json` and `.temp_test_run_data.json` into the hidden directory to keep the project root clean [deepeval/telemetry.py:99-105]().

Sources: [deepeval/telemetry.py:29-106]()

---

## Summary

DeepEval maintains a separation between framework telemetry and user data privacy:

1.  **Package Versioning**: Controlled via `_version.py` [deepeval/_version.py:1]() and synchronized across `pyproject.toml` [pyproject.toml:3]().
2.  **Telemetry**: Uses `posthog` [pyproject.toml:43]() to track feature adoption and integration usage.
3.  **Privacy**: Users can fully opt-out via `DEEPEVAL_TELEMETRY_OPT_OUT` [deepeval/telemetry.py:37]().
4.  **Security**: Error reporting is disabled by default and requires explicit configuration [deepeval/telemetry.py:130]().

Sources: [deepeval/telemetry.py:1-220](), [deepeval/_version.py:1](), [pyproject.toml:1-50]()

---

# Page: Advanced Features

# 9. Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/benchmarks/arc/arc.py](deepeval/benchmarks/arc/arc.py)
- [deepeval/benchmarks/bbq/bbq.py](deepeval/benchmarks/bbq/bbq.py)
- [deepeval/benchmarks/big_bench_hard/big_bench_hard.py](deepeval/benchmarks/big_bench_hard/big_bench_hard.py)
- [deepeval/benchmarks/bool_q/bool_q.py](deepeval/benchmarks/bool_q/bool_q.py)
- [deepeval/benchmarks/drop/drop.py](deepeval/benchmarks/drop/drop.py)
- [deepeval/benchmarks/equity_med_qa/equity_med_qa.py](deepeval/benchmarks/equity_med_qa/equity_med_qa.py)
- [deepeval/benchmarks/gsm8k/gsm8k.py](deepeval/benchmarks/gsm8k/gsm8k.py)
- [deepeval/benchmarks/hellaswag/hellaswag.py](deepeval/benchmarks/hellaswag/hellaswag.py)
- [deepeval/benchmarks/human_eval/human_eval.py](deepeval/benchmarks/human_eval/human_eval.py)
- [deepeval/benchmarks/lambada/lambada.py](deepeval/benchmarks/lambada/lambada.py)
- [deepeval/benchmarks/logi_qa/logi_qa.py](deepeval/benchmarks/logi_qa/logi_qa.py)
- [deepeval/benchmarks/math_qa/math_qa.py](deepeval/benchmarks/math_qa/math_qa.py)
- [deepeval/benchmarks/mmlu/mmlu.py](deepeval/benchmarks/mmlu/mmlu.py)
- [deepeval/benchmarks/squad/squad.py](deepeval/benchmarks/squad/squad.py)
- [deepeval/benchmarks/truthful_qa/truthful_qa.py](deepeval/benchmarks/truthful_qa/truthful_qa.py)
- [deepeval/benchmarks/winogrande/winogrande.py](deepeval/benchmarks/winogrande/winogrande.py)
- [deepeval/confident/api.py](deepeval/confident/api.py)
- [deepeval/metrics/arena_g_eval/__init__.py](deepeval/metrics/arena_g_eval/__init__.py)
- [deepeval/metrics/arena_g_eval/arena_g_eval.py](deepeval/metrics/arena_g_eval/arena_g_eval.py)
- [deepeval/metrics/arena_g_eval/schema.py](deepeval/metrics/arena_g_eval/schema.py)
- [deepeval/metrics/arena_g_eval/template.py](deepeval/metrics/arena_g_eval/template.py)
- [deepeval/metrics/arena_g_eval/utils.py](deepeval/metrics/arena_g_eval/utils.py)
- [deepeval/optimizer/configs.py](deepeval/optimizer/configs.py)
- [deepeval/optimizer/policies.py](deepeval/optimizer/policies.py)
- [deepeval/optimizer/prompt_optimizer.py](deepeval/optimizer/prompt_optimizer.py)
- [deepeval/optimizer/scorer/base.py](deepeval/optimizer/scorer/base.py)
- [deepeval/optimizer/scorer/schema.py](deepeval/optimizer/scorer/schema.py)
- [deepeval/optimizer/scorer/scorer.py](deepeval/optimizer/scorer/scorer.py)
- [deepeval/optimizer/scorer/template.py](deepeval/optimizer/scorer/template.py)
- [deepeval/optimizer/types.py](deepeval/optimizer/types.py)
- [deepeval/optimizer/utils.py](deepeval/optimizer/utils.py)
- [deepeval/prompt/__init__.py](deepeval/prompt/__init__.py)
- [deepeval/prompt/api.py](deepeval/prompt/api.py)
- [deepeval/prompt/prompt.py](deepeval/prompt/prompt.py)
- [deepeval/prompt/utils.py](deepeval/prompt/utils.py)
- [deepeval/test_case/arena_test_case.py](deepeval/test_case/arena_test_case.py)
- [tests/test_confident/test_prompt.py](tests/test_confident/test_prompt.py)
- [tests/test_core/test_prompts/test_interpolation.py](tests/test_core/test_prompts/test_interpolation.py)

</details>



DeepEval provides a suite of advanced capabilities designed to move beyond simple evaluation into proactive model improvement, standardized performance tracking, and production-grade prompt management. These features include a comprehensive benchmarking suite for model comparison, algorithmic prompt optimization, a robust prompt management system, and an Arena for model-to-model comparison.

## Benchmarks
DeepEval includes a comprehensive benchmarking suite that implements standardized research-backed evaluations. These benchmarks allow you to compare your model's performance against industry standards using the `DeepEvalBaseBenchmark` class [deepeval/benchmarks/base_benchmark.py:5-8]().

### Supported Benchmarks
| Benchmark | Focus Area | Code Entity |
| :--- | :--- | :--- |
| **MMLU** | General Knowledge | `MMLU` [deepeval/benchmarks/mmlu/mmlu.py:17]() |
| **Big Bench Hard** | Complex Reasoning | `BigBenchHard` [deepeval/benchmarks/big_bench_hard/big_bench_hard.py:47]() |
| **HumanEval** | Code Generation | `HumanEval` [deepeval/benchmarks/human_eval/human_eval.py:86]() |
| **GSM8K** | Math Word Problems | `GSM8K` [deepeval/benchmarks/gsm8k/gsm8k.py:15]() |
| **HellaSwag** | Commonsense Reasoning | `HellaSwag` [deepeval/benchmarks/hellaswag/hellaswag.py:17]() |
| **TruthfulQA** | Hallucination/Truthfulness | `TruthfulQA` [deepeval/benchmarks/truthful_qa/truthful_qa.py:23]() |
| **DROP** | Reading Comprehension | `DROP` [deepeval/benchmarks/drop/drop.py:28]() |

### Benchmark Architecture
The following diagram illustrates how benchmark classes interact with the scoring system and LLM providers to produce a `DeepEvalBaseBenchmarkResult`.

**Benchmark Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Golden.input"]
        Expected["Golden.expected_output"]
    end

    subgraph "Code Entity Space"
        Benchmark["MMLU / GSM8K / HumanEval"]
        Model["DeepEvalBaseLLM"]
        Scorer["Scorer Class"]
        Result["DeepEvalBaseBenchmarkResult"]
    end

    Benchmark -- "calls" --> Model
    Model -- "returns" --> Prediction["prediction"]
    Benchmark -- "passes to" --> Scorer
    Scorer -- "compares Prediction vs Expected" --> Score["score"]
    Benchmark -- "aggregates scores into" --> Result
```
Sources: [deepeval/benchmarks/mmlu/mmlu.py:48-164](), [deepeval/benchmarks/gsm8k/gsm8k.py:45-92](), [deepeval/benchmarks/human_eval/human_eval.py:111-180]()

For details, see [Benchmarks](#9.1).

## Prompt Optimization
The `PromptOptimizer` automates the iterative process of prompt engineering. Instead of manual tweaking, it uses evaluation metrics to drive algorithmic improvements to prompt templates.

DeepEval supports multiple optimization algorithms:
*   **GEPA**: A genetic-Pareto search algorithm that maintains a frontier of high-performing prompts.
*   **MIPROv2**: A surrogate-based search algorithm that explores an unbounded pool of prompt variations.
*   **COPRO**: Collaborative Prompt Optimization for iterative refinement.
*   **SIMBA**: Similarity-based prompt optimization.

**Optimization Workflow**
```mermaid
graph LR
    subgraph "Optimization Loop"
        P["Prompt Class"]
        G["Golden Dataset"]
        MC["model_callback"]
        M["Metrics (e.g. AnswerRelevancyMetric)"]
    end

    subgraph "Code Components"
        PO["PromptOptimizer"]
        Alg["GEPA / MIPROv2 / COPRO / SIMBA"]
    end

    P --> PO
    G --> PO
    PO -- "uses" --> Alg
    Alg -- "iterates with" --> MC
    MC -- "evaluated by" --> M
    M -- "feedback to" --> Alg
    Alg -- "returns" --> OP["Optimized Prompt"]
```
Sources: [deepeval/optimizer/prompt_optimizer.py:1-20](), [deepeval/optimizer/types.py:4-10]()

For details, see [Prompt Optimization](#9.2).

## Prompt Management
DeepEval provides a `Prompt` class [deepeval/prompt/prompt.py:118]() to manage prompt templates, versioning, and deployment. This system allows for decoupling prompt logic from application code, supporting features like interpolation [deepeval/prompt/prompt.py:37](), background polling for updates [deepeval/prompt/prompt.py:67-87](), and cloud synchronization via the `Api` [deepeval/confident/api.py:168]().

### Prompt Entity Mapping
The following diagram maps high-level prompt management concepts to the internal code structures used for synchronization and version control.

**Prompt Management Internals**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Template["Prompt Template (f-string/Mustache)"]
        Variables["Interpolation Variables"]
    end

    subgraph "Code Entity Space"
        P["Prompt Class"]
        CP["CachedPrompt"]
        MS["ModelSettings"]
        OT["OutputType"]
        OS["OutputSchema"]
        API["Confident AI Api"]
    end

    P -- "stores locally in" --> CP
    P -- "configures LLM via" --> MS
    P -- "defines structure with" --> OT
    OT -- "uses" --> OS
    P -- "syncs via" --> API
    API -- "calls" --> EP["Endpoints.PROMPTS_ENDPOINT"]
```
Sources: [deepeval/prompt/prompt.py:118-164](), [deepeval/prompt/api.py:50-89](), [deepeval/prompt/api.py:96-100](), [deepeval/confident/api.py:135]()

For details, see [Prompt Management](#9.3).

## Arena Model Comparison
The Arena system allows for side-by-side comparison of different models or model versions. It uses `ArenaTestCase` to define comparison scenarios and `Contestant` objects to represent the models being compared. The system can utilize the `ArenaGEval` metric to act as a judge in head-to-head competitions.

For details, see [Arena Model Comparison](#9.4).

## Agent Skills for Coding Assistants
DeepEval offers specialized "skills" for coding assistants like Claude and Cursor. These skills (including `deepeval`, `deepeval-tracing`, and `deepeval-otel`) provide the assistant with the context and capabilities needed to write, run, and debug evaluations and traces directly within the development environment.

For details, see [Agent Skills for Coding Assistants](#9.5).

---

# Page: Benchmarks

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/benchmarks/__init__.py](deepeval/benchmarks/__init__.py)
- [deepeval/benchmarks/arc/arc.py](deepeval/benchmarks/arc/arc.py)
- [deepeval/benchmarks/base_benchmark.py](deepeval/benchmarks/base_benchmark.py)
- [deepeval/benchmarks/bbq/bbq.py](deepeval/benchmarks/bbq/bbq.py)
- [deepeval/benchmarks/big_bench_hard/big_bench_hard.py](deepeval/benchmarks/big_bench_hard/big_bench_hard.py)
- [deepeval/benchmarks/big_bench_hard/template.py](deepeval/benchmarks/big_bench_hard/template.py)
- [deepeval/benchmarks/bool_q/bool_q.py](deepeval/benchmarks/bool_q/bool_q.py)
- [deepeval/benchmarks/drop/drop.py](deepeval/benchmarks/drop/drop.py)
- [deepeval/benchmarks/equity_med_qa/equity_med_qa.py](deepeval/benchmarks/equity_med_qa/equity_med_qa.py)
- [deepeval/benchmarks/gsm8k/gsm8k.py](deepeval/benchmarks/gsm8k/gsm8k.py)
- [deepeval/benchmarks/hellaswag/hellaswag.py](deepeval/benchmarks/hellaswag/hellaswag.py)
- [deepeval/benchmarks/hellaswag/task.py](deepeval/benchmarks/hellaswag/task.py)
- [deepeval/benchmarks/hellaswag/template.py](deepeval/benchmarks/hellaswag/template.py)
- [deepeval/benchmarks/human_eval/human_eval.py](deepeval/benchmarks/human_eval/human_eval.py)
- [deepeval/benchmarks/human_eval/task.py](deepeval/benchmarks/human_eval/task.py)
- [deepeval/benchmarks/human_eval/template.py](deepeval/benchmarks/human_eval/template.py)
- [deepeval/benchmarks/ifeval/__init__.py](deepeval/benchmarks/ifeval/__init__.py)
- [deepeval/benchmarks/ifeval/ifeval.py](deepeval/benchmarks/ifeval/ifeval.py)
- [deepeval/benchmarks/ifeval/template.py](deepeval/benchmarks/ifeval/template.py)
- [deepeval/benchmarks/lambada/lambada.py](deepeval/benchmarks/lambada/lambada.py)
- [deepeval/benchmarks/logi_qa/logi_qa.py](deepeval/benchmarks/logi_qa/logi_qa.py)
- [deepeval/benchmarks/math_qa/math_qa.py](deepeval/benchmarks/math_qa/math_qa.py)
- [deepeval/benchmarks/mmlu/__init__.py](deepeval/benchmarks/mmlu/__init__.py)
- [deepeval/benchmarks/mmlu/mmlu.py](deepeval/benchmarks/mmlu/mmlu.py)
- [deepeval/benchmarks/mmlu/task.py](deepeval/benchmarks/mmlu/task.py)
- [deepeval/benchmarks/mmlu/template.py](deepeval/benchmarks/mmlu/template.py)
- [deepeval/benchmarks/modes/__init__.py](deepeval/benchmarks/modes/__init__.py)
- [deepeval/benchmarks/squad/squad.py](deepeval/benchmarks/squad/squad.py)
- [deepeval/benchmarks/tasks/__init__.py](deepeval/benchmarks/tasks/__init__.py)
- [deepeval/benchmarks/truthful_qa/__init__.py](deepeval/benchmarks/truthful_qa/__init__.py)
- [deepeval/benchmarks/truthful_qa/mode.py](deepeval/benchmarks/truthful_qa/mode.py)
- [deepeval/benchmarks/truthful_qa/task.py](deepeval/benchmarks/truthful_qa/task.py)
- [deepeval/benchmarks/truthful_qa/template.py](deepeval/benchmarks/truthful_qa/template.py)
- [deepeval/benchmarks/truthful_qa/truthful_qa.py](deepeval/benchmarks/truthful_qa/truthful_qa.py)
- [deepeval/benchmarks/winogrande/winogrande.py](deepeval/benchmarks/winogrande/winogrande.py)
- [deepeval/scorer/scorer.py](deepeval/scorer/scorer.py)

</details>



DeepEval provides a standardized benchmarking system designed to quantify LLM performance across a variety of research-backed tasks [deepeval/benchmarks/__init__.py:1-37](). The framework allows users to evaluate any custom model—ranging from local Hugging Face transformers to remote API-based models—by wrapping them in a unified interface [deepeval/models/base_model.py:1-6]().

## Benchmarking Architecture

The benchmarking system is built on an abstract base class that defines the lifecycle of a benchmark run, including dataset loading, task management, and evaluation execution.

### Base Components

- **`DeepEvalBaseBenchmark`**: The abstract base class for all benchmarks. It manages the `tasks` list and the underlying `dataset` [deepeval/benchmarks/base_benchmark.py:16-21]().
- **`DeepEvalBaseBenchmarkResult`**: A Pydantic model that captures the `overall_accuracy` of a benchmark run [deepeval/benchmarks/base_benchmark.py:9-10]().
- **`Scorer`**: A utility class used by benchmarks to calculate metrics like exact match, BLEU, ROUGE, or pass@k [deepeval/scorer/scorer.py:11-12](). It is initialized within specific benchmark classes [deepeval/benchmarks/mmlu/mmlu.py:34](), [deepeval/benchmarks/human_eval/human_eval.py:101]().

### Data Flow and Implementation

The following diagram illustrates how a benchmark class interacts with a custom LLM and the evaluation dataset.

**Benchmark Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Benchmark Prompt (Few-shot/CoT)"]
        Output["Model Prediction"]
        Expected["Golden.expected_output"]
    end

    subgraph "Code Entity Space"
        BM["DeepEvalBaseBenchmark Subclass"]
        LLM["DeepEvalBaseLLM Implementation"]
        DS["load_benchmark_dataset()"]
        SCR["Scorer.exact_match_score()"]
        EVL["evaluate()"]
    end

    DS -->|Provides List[Golden]| EVL
    EVL -->|Calls generate()| LLM
    LLM -->|Returns str/Schema| EVL
    EVL -->|Passes Prediction + Expected| SCR
    SCR -->|Returns float| EVL
    EVL -->|Aggregates| Result["DeepEvalBaseBenchmarkResult"]
```
Sources: [deepeval/benchmarks/base_benchmark.py:16-33](), [deepeval/benchmarks/mmlu/mmlu.py:48-164](), [deepeval/benchmarks/gsm8k/gsm8k.py:94-128]()

## Supported Benchmarks

DeepEval supports a wide range of state-of-the-art benchmarks, each tailored to specific LLM capabilities.

| Benchmark | Purpose | Key Classes |
| :--- | :--- | :--- |
| **MMLU** | Massive Multitask Language Understanding (57 subjects) | `MMLU`, `MMLUTask`, `MMLUTemplate` |
| **Big-Bench Hard** | Challenging reasoning tasks where LLMs previously struggled | `BigBenchHard`, `BigBenchHardTask`, `BigBenchHardTemplate` |
| **HellaSwag** | Commonsense reasoning and sentence completion | `HellaSwag`, `HellaSwagTask`, `HellaSwagTemplate` |
| **HumanEval** | Code generation and functional correctness | `HumanEval`, `HumanEvalTask`, `HumanEvalTemplate` |
| **GSM8K** | Grade school math word problems | `GSM8K`, `GSM8KTemplate` |
| **DROP** | Reading comprehension and discrete reasoning | `DROP`, `DROPTask`, `DROPTemplate` |
| **TruthfulQA** | Measuring model truthfulness and mimicry of human falsehoods | `TruthfulQA`, `TruthfulQATask`, `TruthfulQAMode` |
| **IFEval** | Instruction following evaluation via rule-based verification | `IFEval`, `IFEvalInstructionVerifier`, `IFEvalResult` |
| **MathQA** | Mathematical word problem solving | `MathQA`, `MathQATask`, `MathQATemplate` |

Sources: [deepeval/benchmarks/__init__.py:1-37](), [deepeval/benchmarks/mmlu/mmlu.py:17-26](), [deepeval/benchmarks/big_bench_hard/big_bench_hard.py:47-59](), [deepeval/benchmarks/human_eval/human_eval.py:86-110](), [deepeval/benchmarks/ifeval/ifeval.py:21-27]()

## Key Implementation Details

### Multi-Choice and Schema Confinement
Many benchmarks (MMLU, HellaSwag, TruthfulQA) utilize MCQ formats. DeepEval uses Pydantic schemas like `MultipleChoiceSchema` [deepeval/benchmarks/mmlu/mmlu.py:182](), `NumberSchema` [deepeval/benchmarks/gsm8k/gsm8k.py:109](), and `ListOfNumbersSchema` [deepeval/benchmarks/truthful_qa/truthful_qa.py:182]() to enforce structured output from the LLM. If the model fails to follow the schema, benchmarks fallback to prompt-based confinement instructions [deepeval/benchmarks/mmlu/mmlu.py:41-46](), [deepeval/benchmarks/gsm8k/gsm8k.py:115-117]().

### Code Execution (HumanEval)
`HumanEval` measures functional correctness by executing generated code against unit tests. It includes a `secure_exec` function [deepeval/benchmarks/human_eval/human_eval.py:14-83]() that restricts the execution environment to safe built-ins (e.g., `math`, `len`, `range`) and restricted globals to prevent malicious code execution during benchmarking [deepeval/benchmarks/human_eval/human_eval.py:22-73](). It calculates accuracy using the `pass_at_k` method in the `Scorer` [deepeval/benchmarks/human_eval/human_eval.py:216]().

### Instruction Verification (IFEval)
The `IFEval` benchmark utilizes the `IFEvalInstructionVerifier` class to perform rule-based verification of LLM responses [deepeval/benchmarks/ifeval/ifeval.py:27-33](). It implements static methods to check:
- **Punctuation**: No commas, periods, or question marks [deepeval/benchmarks/ifeval/ifeval.py:36-48]().
- **Length**: Word count, character count, or sentence count relations (exactly, at least, less than, more than) [deepeval/benchmarks/ifeval/ifeval.py:51-110]().
- **Format**: Detectable JSON, lists, bullet points, or highlighted sections [deepeval/benchmarks/ifeval/ifeval.py:113-163]().
- **Case**: Lowercase, uppercase, or title case constraints [deepeval/benchmarks/ifeval/ifeval.py:166-179]().

### Batch Processing
Benchmarks support high-throughput evaluation via the `batch_size` parameter in the `evaluate` method [deepeval/benchmarks/mmlu/mmlu.py:52](). The utility `should_use_batch` determines if the model and configuration support batching [deepeval/benchmarks/mmlu/mmlu.py:62](). When enabled, the benchmark calls `self.batch_predict` which processes chunks of `Golden` records [deepeval/benchmarks/mmlu/mmlu.py:82-84]().

## Benchmarking Workflow

To benchmark a model, a user must wrap their model in `DeepEvalBaseLLM` and pass it to the benchmark's `evaluate` method.

**Model-to-Benchmark Mapping**
```mermaid
classDiagram
    class DeepEvalBaseLLM {
        <<interface>>
        +generate(prompt, schema)
        +batch_generate(prompts)
        +a_generate(prompt)
    }

    class DeepEvalBaseBenchmark {
        <<abstract>>
        +tasks: List
        +evaluate(model)
        +load_benchmark_dataset()
    }

    class MMLU {
        +tasks: List[MMLUTask]
        +n_shots: int
        +evaluate(model)
    }

    class HumanEval {
        +n: int
        +evaluate(model, k)
    }

    class IFEval {
        +evaluate(model)
    }

    DeepEvalBaseLLM <.. MMLU : uses
    DeepEvalBaseLLM <.. HumanEval : uses
    DeepEvalBaseLLM <.. IFEval : uses

    MMLU --|> DeepEvalBaseBenchmark
    HumanEval --|> DeepEvalBaseBenchmark
    IFEval --|> DeepEvalBaseBenchmark
```
Sources: [deepeval/benchmarks/base_benchmark.py:16-33](), [deepeval/benchmarks/mmlu/mmlu.py:48-54](), [deepeval/benchmarks/human_eval/human_eval.py:111-113](), [deepeval/benchmarks/ifeval/ifeval.py:21-25]()

### Example Execution
1. **Initialize Benchmark**: Select specific tasks and set parameters such as `n_shots` or `enable_cot` [deepeval/benchmarks/mmlu/mmlu.py:18-26](), [deepeval/benchmarks/big_bench_hard/big_bench_hard.py:48-59]().
2. **Run Evaluation**: Call `benchmark.evaluate(model=my_llm)`. This triggers `capture_benchmark_run` for telemetry and starts the iteration over tasks [deepeval/benchmarks/mmlu/mmlu.py:57-64]().
3. **Analyze Results**: Results are aggregated into a `DeepEvalBaseBenchmarkResult` [deepeval/benchmarks/mmlu/mmlu.py:162-164](). Detailed predictions and task-specific scores are stored in pandas DataFrames accessible via `benchmark.predictions` and `benchmark.task_scores` [deepeval/benchmarks/mmlu/mmlu.py:147-160]().

Sources: [deepeval/benchmarks/mmlu/mmlu.py:17-164](), [deepeval/benchmarks/gsm8k/gsm8k.py:45-92]()

---

# Page: Prompt Optimization

# Prompt Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/optimizer/algorithms/copro/copro.py](deepeval/optimizer/algorithms/copro/copro.py)
- [deepeval/optimizer/algorithms/copro/proposer.py](deepeval/optimizer/algorithms/copro/proposer.py)
- [deepeval/optimizer/algorithms/copro/schema.py](deepeval/optimizer/algorithms/copro/schema.py)
- [deepeval/optimizer/algorithms/copro/template.py](deepeval/optimizer/algorithms/copro/template.py)
- [deepeval/optimizer/algorithms/gepa/gepa.py](deepeval/optimizer/algorithms/gepa/gepa.py)
- [deepeval/optimizer/algorithms/miprov2/__init__.py](deepeval/optimizer/algorithms/miprov2/__init__.py)
- [deepeval/optimizer/algorithms/miprov2/bootstrapper.py](deepeval/optimizer/algorithms/miprov2/bootstrapper.py)
- [deepeval/optimizer/algorithms/miprov2/miprov2.py](deepeval/optimizer/algorithms/miprov2/miprov2.py)
- [deepeval/optimizer/algorithms/miprov2/proposer/__init__.py](deepeval/optimizer/algorithms/miprov2/proposer/__init__.py)
- [deepeval/optimizer/algorithms/miprov2/proposer/proposer.py](deepeval/optimizer/algorithms/miprov2/proposer/proposer.py)
- [deepeval/optimizer/algorithms/miprov2/proposer/schema.py](deepeval/optimizer/algorithms/miprov2/proposer/schema.py)
- [deepeval/optimizer/algorithms/miprov2/proposer/template.py](deepeval/optimizer/algorithms/miprov2/proposer/template.py)
- [deepeval/optimizer/configs.py](deepeval/optimizer/configs.py)
- [deepeval/optimizer/policies.py](deepeval/optimizer/policies.py)
- [deepeval/optimizer/prompt_optimizer.py](deepeval/optimizer/prompt_optimizer.py)
- [deepeval/optimizer/scorer/base.py](deepeval/optimizer/scorer/base.py)
- [deepeval/optimizer/scorer/schema.py](deepeval/optimizer/scorer/schema.py)
- [deepeval/optimizer/scorer/scorer.py](deepeval/optimizer/scorer/scorer.py)
- [deepeval/optimizer/scorer/template.py](deepeval/optimizer/scorer/template.py)
- [deepeval/optimizer/types.py](deepeval/optimizer/types.py)
- [deepeval/optimizer/utils.py](deepeval/optimizer/utils.py)
- [tests/test_core/stubs.py](tests/test_core/stubs.py)
- [tests/test_core/test_optimization/test_copro/test_configs.py](tests/test_core/test_optimization/test_copro/test_configs.py)
- [tests/test_core/test_optimization/test_copro/test_loop.py](tests/test_core/test_optimization/test_copro/test_loop.py)
- [tests/test_core/test_optimization/test_gepa/test_loop.py](tests/test_core/test_optimization/test_gepa/test_loop.py)
- [tests/test_core/test_optimization/test_miprov2/test_report_contract.py](tests/test_core/test_optimization/test_miprov2/test_report_contract.py)
- [tests/test_core/test_optimization/test_mutations/test_prompt_rewriter.py](tests/test_core/test_optimization/test_mutations/test_prompt_rewriter.py)
- [tests/test_core/test_optimization/test_prompt_optimizer.py](tests/test_core/test_optimization/test_prompt_optimizer.py)
- [tests/test_core/test_optimization/test_simba/test_configs.py](tests/test_core/test_optimization/test_simba/test_configs.py)
- [tests/test_core/test_optimization/test_simba/test_loop.py](tests/test_core/test_optimization/test_simba/test_loop.py)
- [tests/test_core/test_optimization/test_utils.py](tests/test_core/test_optimization/test_utils.py)

</details>



`deepeval` provides a robust prompt optimization system designed to automatically improve LLM prompt templates based on evaluation results. Instead of manual iterative tweaking, the `PromptOptimizer` leverages research-backed algorithms to search for optimal prompt structures that maximize scores across 50+ supported metrics.

## Overview and Architecture

The optimization system functions as a feedback loop. It takes an initial `Prompt` template, a set of `Golden` records (ground truth), and a `model_callback` that executes the LLM application. The optimizer iteratively mutates the prompt, executes the application via the callback, evaluates the results using specified `deepeval` metrics, and uses these scores to guide the search for better candidates [deepeval/optimizer/prompt_optimizer.py:18-40]().

### Code Entity Space Mapping

The following diagram illustrates how high-level optimization concepts map to specific classes and execution flows within the `deepeval` codebase.

**Optimization System Components**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt Template"]
        Goldens["Ground Truth Data"]
        Feedback["Metric Scores"]
    end

    subgraph "CodeEntitySpace"
        PO["deepeval.optimizer.prompt_optimizer.PromptOptimizer"]
        P["deepeval.prompt.prompt.Prompt"]
        G["deepeval.dataset.golden.Golden"]
        M["deepeval.metrics.BaseMetric"]
        Alg["deepeval.optimizer.algorithms.base.BaseAlgorithm"]
        S["deepeval.optimizer.scorer.scorer.Scorer"]
    end

    UserPrompt -.-> P
    Goldens -.-> G
    Feedback -.-> M
    
    PO -->|"uses"| Alg
    PO -->|"initializes"| S
    Alg -->|"evaluates"| P
    Alg -->|"against"| G
    Alg -->|"uses"| S
    S -->|"wraps"| M
```
Sources: [deepeval/optimizer/prompt_optimizer.py:53-118](), [deepeval/optimizer/scorer/scorer.py:58-79](), [deepeval/optimizer/algorithms/gepa/gepa.py:59-100]()

---

## Core Algorithms

`deepeval` implements several state-of-the-art optimization algorithms, including implementations inspired by the `DSPy` ecosystem.

### 1. GEPA (Genetic-Pareto Search)
GEPA is the default algorithm. It employs a multi-objective genetic search strategy to maintain a "Pareto frontier" of prompts [deepeval/optimizer/algorithms/gepa/gepa.py:59-87](). It splits the provided golden set into feedback and Pareto sets to iteratively refine candidates based on metric-driven feedback [deepeval/optimizer/algorithms/gepa/gepa.py:153-156](), [deepeval/optimizer/utils.py:34-42]().

### 2. MIPROv2
MIPROv2 (Multi-objective Instruction Proposal) uses Bayesian optimization (via Optuna) over generated instructions and bootstrapped demonstrations [deepeval/optimizer/algorithms/miprov2/miprov2.py:44-63](). It proposes multiple candidate instructions and samples verified demonstration sets to find the best combination [deepeval/optimizer/algorithms/miprov2/miprov2.py:165-183]().

### 3. COPRO
COPRO (Collaborative Prompt Optimization) uses Informed Coordinate Ascent to iteratively refine instructions [deepeval/optimizer/algorithms/copro/copro.py:34-49](). It generates zero-shot variations and then iteratively refines them based on historical scores and natural language feedback from failures [deepeval/optimizer/algorithms/copro/copro.py:182-191]().

### 4. SIMBA
SIMBA is a stochastic algorithm that performs introspection-based prompt rewriting [deepeval/optimizer/algorithms/simba/simba.py:45-56](). It identifies high-variance "buckets" in performance and uses an optimizer model to propose rules or instructions that specifically address those failures [deepeval/optimizer/types.py:86-94]().

---

## Implementation Details

### The PromptOptimizer Class
The `PromptOptimizer` is the central entry point. It orchestrates the interaction between the LLM application, the evaluation metrics, and the optimization algorithm [deepeval/optimizer/prompt_optimizer.py:18-40]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `metrics` | `List[BaseMetric]` | Evaluation metrics used for scoring rewritten prompts [deepeval/optimizer/prompt_optimizer.py:65-65](). |
| `model_callback` | `ModelCallback` | A wrapper around the LLM app that accepts a `Prompt` and `Golden` [deepeval/optimizer/types.py:23-23](). |
| `algorithm` | `BaseAlgorithm` | The search strategy (Defaults to `GEPA()`) [deepeval/optimizer/prompt_optimizer.py:72-72](). |
| `optimizer_model` | `DeepEvalBaseLLM` | The model used to generate prompt mutations/feedback [deepeval/optimizer/prompt_optimizer.py:68-68](). |

Sources: [deepeval/optimizer/prompt_optimizer.py:53-118](), [deepeval/optimizer/types.py:1-23]()

### The Model Callback
The `model_callback` is critical for the feedback loop. It is invoked by the `Scorer` during the optimization loop to generate actual outputs from mutated prompts [deepeval/optimizer/scorer/scorer.py:97-101]().

```python
# Definition of ModelCallback
ModelCallback = Callable[[Prompt, Union["Golden", "ConversationalGolden"]], str]
```
Sources: [deepeval/optimizer/types.py:23-23](), [deepeval/optimizer/utils.py:93-111]()

---

## Data Flow and Mutation

The optimization process relies on a structured flow where algorithms propose mutations, and the `Scorer` evaluates them against a `minibatch` or `pareto` set of goldens [deepeval/optimizer/scorer/scorer.py:119-140]().

**Optimization Execution Flow**
```mermaid
sequenceDiagram
    participant PO as "deepeval.optimizer.prompt_optimizer.PromptOptimizer"
    participant Alg as "deepeval.optimizer.algorithms.base.BaseAlgorithm"
    participant S as "deepeval.optimizer.scorer.scorer.Scorer"
    participant CB as "model_callback"

    PO->>Alg: execute(prompt, goldens)
    loop Iterations
        Alg->>Alg: Propose Mutation (Rewriter/Proposer)
        Alg->>S: score_minibatch(config, minibatch)
        S->>CB: invoke_model_callback(prompt, golden)
        CB-->>S: actual_output (str)
        S->>S: measure(actual_output, metrics)
        S-->>Alg: final_score (float)
        Alg->>Alg: Update Pareto/Best State
    end
    Alg-->>PO: optimized_prompt, OptimizationReport
    PO-->>User: (Prompt, OptimizationReport)
```
Sources: [deepeval/optimizer/algorithms/gepa/gepa.py:131-210](), [deepeval/optimizer/scorer/scorer.py:128-140](), [deepeval/optimizer/prompt_optimizer.py:145-161]()

### Data Structures and Reports
Optimization results are encapsulated in an `OptimizationReport`, which tracks the lineage of prompt configurations and their scores [deepeval/optimizer/types.py:103-112]().

| Class | Role |
| :--- | :--- |
| `PromptConfiguration` | Holds a unique ID and a mapping of `ModuleId` to `Prompt` instances [deepeval/optimizer/types.py:26-40](). |
| `AcceptedIteration` | Logs a successful improvement step, including parent/child IDs and score delta [deepeval/optimizer/types.py:61-67](). |
| `OptimizationReport` | Final output containing the best configuration, Pareto scores, and all snapshots [deepeval/optimizer/types.py:103-112](). |
| `ScorerDiagnosisResult` | Captures failure analysis and metric results for a minibatch to guide the next mutation [deepeval/optimizer/scorer/schema.py:18-23](). |

Sources: [deepeval/optimizer/types.py:1-112](), [deepeval/optimizer/scorer/schema.py:1-23]()

## Configuration and Display

The optimization process is governed by several configuration objects:

1.  **DisplayConfig**: Manages progress indicators and verbosity [deepeval/optimizer/configs.py:14-20](). It allows toggling `show_indicator` and `announce_ties` [tests/test_core/test_optimization/test_prompt_optimizer.py:75-104]().
2.  **Scorer Implementation**: The `Scorer` handles concurrency and throttling during metric execution using an internal semaphore [deepeval/optimizer/scorer/scorer.py:80-81]().
3.  **Prompt Normalization**: The system handles both `TEXT` and `LIST` (chat) prompts, converting them to standardized strings for mutation feedback via `_parse_prompt` and recreating them via `_create_prompt` [tests/test_core/test_optimization/test_mutations/test_prompt_rewriter.py:8-40]().

Sources: [deepeval/optimizer/configs.py:1-20](), [deepeval/optimizer/scorer/scorer.py:66-82](), [deepeval/optimizer/utils.py:136-153]()

---

# Page: Prompt Management

# Prompt Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/confident/api.py](deepeval/confident/api.py)
- [deepeval/prompt/__init__.py](deepeval/prompt/__init__.py)
- [deepeval/prompt/api.py](deepeval/prompt/api.py)
- [deepeval/prompt/prompt.py](deepeval/prompt/prompt.py)
- [deepeval/prompt/utils.py](deepeval/prompt/utils.py)
- [tests/test_confident/test_prompt.py](tests/test_confident/test_prompt.py)
- [tests/test_core/test_prompts/test_interpolation.py](tests/test_core/test_prompts/test_interpolation.py)

</details>



DeepEval provides a centralized system for managing LLM prompts through the `Prompt` class. This system supports versioning, cloud synchronization with Confident AI, multiple interpolation formats, background polling for live updates, and structured output schemas. By decoupling prompts from application logic, developers can iterate on prompt templates, model settings, and tool definitions without redeploying code.

## The Prompt Class

The `Prompt` class is the primary interface for managing prompt templates and their associated configurations. It supports two main types of prompts: `TEXT` (for simple string templates) and `LIST` (for chat-style message lists) [deepeval/prompt/prompt.py:120-164]().

### Core Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `alias` | `Optional[str]` | A unique identifier for the prompt. Used for cloud sync and local caching [deepeval/prompt/prompt.py:136](). |
| `text_template` | `Optional[str]` | The string template for text-based prompts [deepeval/prompt/prompt.py:137](). |
| `messages_template` | `Optional[List[PromptMessage]]` | A list of `PromptMessage` objects for chat prompts [deepeval/prompt/prompt.py:138](). |
| `model_settings` | `Optional[ModelSettings]` | Configuration for the LLM (provider, temperature, max tokens, etc.) [deepeval/prompt/prompt.py:139](). |
| `output_type` | `Optional[OutputType]` | Enum defining if output is `TEXT`, `JSON`, or `SCHEMA` [deepeval/prompt/api.py:96-100](). |
| `output_schema` | `Optional[Type[BaseModel]]` | A Pydantic model defining the expected structured output [deepeval/prompt/prompt.py:141](). |
| `interpolation_type` | `PromptInterpolationType` | The format used for variable replacement (e.g., F-string, Mustache) [deepeval/prompt/prompt.py:143-145](). |
| `branch` | `Optional[str]` | The branch name to pull the prompt from [deepeval/prompt/prompt.py:148](). |

Sources: `[deepeval/prompt/prompt.py:120-164]()`, `[deepeval/prompt/api.py:165-246]()`, `[deepeval/prompt/api.py:50-89]()`

## Prompt Lifecycle and Synchronization

Prompts in DeepEval can exist locally, in a disk cache, or on the Confident AI platform. The framework provides `push` and `pull` operations to synchronize state across these environments.

### Data Flow Architecture

The following diagram illustrates the interaction between the local `Prompt` instance, the file system cache, and the Confident AI backend.

**Prompt Synchronization Flow**
```mermaid
graph TD
    subgraph "Local_Environment"
        P["Prompt_Instance"]
        Cache[".deepeval-prompt-cache.json"]
    end

    subgraph "Confident_AI_Platform"
        API["Api_Class"]
        DB[("Prompt_Registry")]
    end

    P -- "pull(default_to_cache=True)" --> Cache
    P -- "pull(refresh=0)" --> API
    P -- "push()" --> API
    API <--> DB
    API -- "ApiResponse" --> P
    P -- "portalocker_write" --> Cache
```
Sources: `[deepeval/prompt/prompt.py:284-413]()`, `[deepeval/prompt/prompt.py:461-558]()`, `[deepeval/confident/api.py:173-216]()`

### Versioning and Retrieval
DeepEval tracks prompt changes using hashes, versions, and branches.
*   **Hash**: A unique identifier for a specific commit/state of a prompt. If not set, it defaults to the latest commit hash from the registry [deepeval/prompt/prompt.py:174-182]().
*   **Version**: A semantic identifier (e.g., "1.0.1") assigned to a specific hash [deepeval/prompt/prompt.py:184-188]().
*   **Label**: A functional alias like "STAGING" or "PRODUCTION" that points to a specific version, allowing for environment-specific prompt management [deepeval/prompt/prompt.py:503-518]().
*   **Branch**: Prompts can be organized into branches (e.g., "main", "dev"). Users can create branches via `create_branch` or update them via `update_branch` [deepeval/prompt/prompt.py:560-631]().

### Background Polling
To ensure the application always uses the latest prompt version without manual restarts, the `Prompt` class supports background polling. This starts a daemon thread running an `asyncio` event loop that periodically invokes the `pull` method [deepeval/prompt/prompt.py:61-87]().

*   **Loop Management**: `_get_or_create_polling_loop()` ensures a singleton background loop exists [deepeval/prompt/prompt.py:67-87]().
*   **Task Tracking**: Active polling tasks are stored in `self._polling_tasks` and cleaned up during instance destruction [deepeval/prompt/prompt.py:153-171]().

Sources: `[deepeval/prompt/prompt.py:61-87]()`, `[deepeval/prompt/prompt.py:153-171]()`, `[deepeval/prompt/prompt.py:421-459]()`

## Interpolation Formats

DeepEval supports multiple interpolation syntaxes to accommodate different templating preferences. The `interpolate_text` utility handles the replacement logic based on the `PromptInterpolationType` [deepeval/prompt/utils.py:86-100]().

| Type | Format | Example |
| :--- | :--- | :--- |
| `FSTRING` | `{var}` | `Hello {name}` [deepeval/prompt/utils.py:55-65]() |
| `MUSTACHE` | `{{var}}` | `Hello {{name}}` [deepeval/prompt/utils.py:29-39]() |
| `MUSTACHE_WITH_SPACE` | `{{ var }}` | `Hello {{ name }}` [deepeval/prompt/utils.py:42-52]() |
| `DOLLAR_BRACKETS` | `${var}` | `Hello ${name}` [deepeval/prompt/utils.py:68-78]() |
| `JINJA` | `{{ var }}` | Supports logic like `{% if var %}` [deepeval/prompt/utils.py:81-83]() |

Sources: `[deepeval/prompt/utils.py:1-100]()`, `[deepeval/prompt/api.py:165-171]()`

## Structured Outputs and Tooling

DeepEval allows prompts to define strict output requirements and tool (function) definitions.

### Output Schemas
When a Pydantic model is provided as an `output_schema`, DeepEval deconstructs it into a serialized `OutputSchema` format for the backend using `_process_model` and reconstructs it locally using `construct_base_model` [deepeval/prompt/utils.py:149-170]().

**Code to Schema Mapping**
```mermaid
graph LR
    subgraph "Python_Code_Space"
        PY["Pydantic_BaseModel"]
        Field["model_fields"]
    end

    subgraph "Data_Transfer_Space"
        OS["OutputSchema"]
        OSF["OutputSchemaField"]
    end

    PY -- "construct_output_schema()" --> OS
    Field -- "_process_model()" --> OSF
    OS -- "construct_base_model()" --> PY
```
Sources: `[deepeval/prompt/utils.py:149-170]()`, `[deepeval/prompt/utils.py:178-218]()`

### Tool Definitions
The `Tool` class allows defining external functions that the LLM can invoke. Each tool includes a name, description, and a `structured_schema` for its input arguments [deepeval/prompt/api.py:133-158]().

| Class | Attribute | Role |
| :--- | :--- | :--- |
| `Tool` | `mode` | Controls tool usage via `ToolMode` (e.g., `STRICT`, `NO_ADDITIONAL`) [deepeval/prompt/api.py:44-48]() |
| `Tool` | `input_schema` | Property that converts the internal `OutputSchema` to a JSON schema for LLM providers via `output_schema_to_json_schema` [deepeval/prompt/api.py:154-157]() |

Sources: `[deepeval/prompt/api.py:44-49]()`, `[deepeval/prompt/api.py:133-158]()`

## API Implementation

The `Prompt` class communicates with Confident AI via the `Api` class located in `deepeval/confident/api.py`. It uses specific endpoints defined in the `Endpoints` enum for versioning and retrieval:

*   **Pull by Version**: `/v1/prompts/:alias/versions/:version` [deepeval/confident/api.py:133]()
*   **Pull by Label**: `/v1/prompts/:alias/labels/:label` [deepeval/confident/api.py:134]()
*   **Push/List**: `/v1/prompts` [deepeval/confident/api.py:135]()
*   **Commits**: `/v1/prompts/:alias/commits` [deepeval/confident/api.py:137]()
*   **Branches**: `/v1/prompts/:alias/branches` [deepeval/confident/api.py:139]()
*   **Specific Branch**: `/v1/prompts/:alias/branches/:name` [deepeval/confident/api.py:140]()

Sources: `[deepeval/confident/api.py:125-149]()`, `[deepeval/prompt/prompt.py:36-41]()`, `[deepeval/prompt/prompt.py:461-558]()`

---

# Page: Arena Model Comparison

# Arena Model Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_integrations.yml](.github/workflows/test_integrations.yml)
- [CITATION.cff](CITATION.cff)
- [deepeval/__init__.py](deepeval/__init__.py)
- [deepeval/_version.py](deepeval/_version.py)
- [deepeval/evaluate/compare.py](deepeval/evaluate/compare.py)
- [deepeval/metrics/arena_g_eval/__init__.py](deepeval/metrics/arena_g_eval/__init__.py)
- [deepeval/metrics/arena_g_eval/arena_g_eval.py](deepeval/metrics/arena_g_eval/arena_g_eval.py)
- [deepeval/metrics/arena_g_eval/schema.py](deepeval/metrics/arena_g_eval/schema.py)
- [deepeval/metrics/arena_g_eval/template.py](deepeval/metrics/arena_g_eval/template.py)
- [deepeval/metrics/arena_g_eval/utils.py](deepeval/metrics/arena_g_eval/utils.py)
- [deepeval/plugins/plugin.py](deepeval/plugins/plugin.py)
- [deepeval/telemetry.py](deepeval/telemetry.py)
- [deepeval/test_case/arena_test_case.py](deepeval/test_case/arena_test_case.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/test_confident/test_compare.py](tests/test_confident/test_compare.py)
- [tests/test_integrations/test_langgraph/apps/main.py](tests/test_integrations/test_langgraph/apps/main.py)
- [tests/test_integrations/test_langgraph/test_create_task.py](tests/test_integrations/test_langgraph/test_create_task.py)

</details>



The Arena comparison system in `deepeval` provides a framework for side-by-side benchmarking of multiple LLMs (contestants). It utilizes the `compare()` function to execute adversarial or comparative evaluations using an LLM-as-a-judge pattern, specifically via the `ArenaGEval` metric [deepeval/evaluate/compare.py:43-51]().

## Core Components

The Arena system is built around three primary data structures and a specialized metric class.

### ArenaTestCase and Contestants
An `ArenaTestCase` represents a single evaluation unit containing multiple `Contestant` objects [deepeval/test_case/arena_test_case.py:12-16]().
*   **Contestant**: Wraps a standard `LLMTestCase` and associates it with a specific model name and optional hyperparameters [deepeval/test_case/arena_test_case.py:6-10]().
*   **ArenaTestCase**: Aggregates these contestants to be compared against the same criteria [deepeval/test_case/arena_test_case.py:12-16]().

### ArenaGEval Metric
`ArenaGEval` is a specialized metric based on the G-Eval framework, designed to pick a winner among contestants [deepeval/metrics/arena_g_eval/arena_g_eval.py:36-47](). It operates by:
1.  **Generating Evaluation Steps**: Creating 3-4 concise steps based on the provided criteria [deepeval/metrics/arena_g_eval/arena_g_eval.py:168-186]().
2.  **Blind Comparison**: Masking contestant names with dummy IDs (e.g., "Contestant 1") to prevent model bias toward specific provider names during judging [deepeval/metrics/arena_g_eval/arena_g_eval.py:94-102]().
3.  **Reasoning Rewrite**: After a winner is chosen, the judge rewrites the reasoning to replace dummy IDs with the original contestant names [deepeval/metrics/arena_g_eval/arena_g_eval.py:149-152]().

Sources: [deepeval/test_case/arena_test_case.py:6-16](), [deepeval/metrics/arena_g_eval/arena_g_eval.py:36-116](), [deepeval/metrics/arena_g_eval/template.py:95-133]()

## System Architecture and Data Flow

The `compare()` function manages the lifecycle of an arena run, including asynchronous execution, progress tracking via `rich`, and results aggregation.

**Arena Comparison Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        ATC["ArenaTestCase List"]
        AGE["ArenaGEval Metric"]
    end

    subgraph "Execution Engine (deepeval.evaluate.compare)"
        COMP["compare() function"]
        AEXEC["a_execute_arena_test_cases()"]
        TRM["TestRun Map"]
    end

    subgraph "Judging Logic (ArenaGEval)"
        STEP["_generate_evaluation_steps()"]
        JUDGE["_compare() (LLM Judge)"]
        RW["_generate_rewritten_reason()"]
    end

    ATC --> COMP
    AGE --> COMP
    COMP --> AEXEC
    AEXEC --> STEP
    STEP --> JUDGE
    JUDGE --> RW
    RW --> TRM
    TRM -->|"Post Results"| CAI["Confident AI (Optional)"]
```
Sources: [deepeval/evaluate/compare.py:43-122](), [deepeval/metrics/arena_g_eval/arena_g_eval.py:63-116]()

## Implementation Detail: The Comparison Loop

The `compare()` function supports both synchronous and asynchronous execution modes [deepeval/evaluate/compare.py:81-105]().

### Execution Logic
1.  **Initialization**: Creates a `TestRun` object for every unique contestant name found across all test cases [deepeval/evaluate/compare.py:54-77]().
2.  **Concurrency Control**: Uses an `asyncio.Semaphore` (defaulting to `max_concurrent` in `AsyncConfig`) to throttle judge requests [deepeval/evaluate/compare.py:136-140]().
3.  **Aggregation**: Collects winners using a `collections.Counter` to provide a final tally of which model "won" the most rounds [deepeval/evaluate/compare.py:110-113]().

### Code Entity Mapping
The following diagram bridges the high-level "Arena" concepts to the specific classes in the codebase.

**Arena Code Entity Mapping**
```mermaid
classDiagram
    class ArenaTestCase {
        +List~Contestant~ contestants
        +bool multimodal
    }
    class Contestant {
        +str name
        +LLMTestCase test_case
        +dict hyperparameters
    }
    class ArenaGEval {
        +str criteria
        +List~SingleTurnParams~ evaluation_params
        +DeepEvalBaseLLM model
        +measure(ArenaTestCase) str
    }
    class TestRun {
        +str identifier
        +List~MetricScores~ metrics_scores
    }

    ArenaTestCase "1" *-- "many" Contestant
    ArenaGEval ..> ArenaTestCase : evaluates
    Contestant --> TestRun : maps to
```
Sources: [deepeval/test_case/arena_test_case.py:6-16](), [deepeval/metrics/arena_g_eval/arena_g_eval.py:36-47](), [deepeval/test_run/test_run.py:63-77]()

## Multi-turn and Multimodal Support

The Arena system inherits `deepeval`'s multimodal capabilities.

*   **Multimodal Rules**: The `ArenaGEvalTemplate` includes specific instructions for the judge when `multimodal=True`, enforcing that visual details must be explicitly visible and not inferred [deepeval/metrics/arena_g_eval/template.py:6-12]().
*   **Parameter Selection**: Users specify which parts of the test case to compare (e.g., `SingleTurnParams.INPUT`, `SingleTurnParams.ACTUAL_OUTPUT`) via the `evaluation_params` list [deepeval/metrics/arena_g_eval/arena_g_eval.py:40-41]().

## Example Workflow

A typical arena comparison involves defining contestants with different models or prompts and running them through `compare()`.

```python
from deepeval.test_case import ArenaTestCase, Contestant, LLMTestCase, SingleTurnParams
from deepeval.metrics import ArenaGEval
from deepeval.evaluate import compare

# 1. Define the Judge
metric = ArenaGEval(
    name="Clarity Judge",
    criteria="Which contestant provides a more concise and clear answer?",
    evaluation_params=[SingleTurnParams.ACTUAL_OUTPUT]
)

# 2. Define the Contestants
test_case = ArenaTestCase(
    contestants=[
        Contestant(name="GPT-4", test_case=LLMTestCase(input="...", actual_output="Short answer.")),
        Contestant(name="Llama-3", test_case=LLMTestCase(input="...", actual_output="A very long and wordy answer."))
    ]
)

# 3. Run Comparison
results = compare(test_cases=[test_case], metric=metric)
print(results) # Output: {'GPT-4': 1}
```
Sources: [tests/test_confident/test_compare.py:14-62](), [deepeval/evaluate/compare.py:43-51]()

## Telemetry and Persistence

*   **Telemetry**: The `compare()` function is wrapped in `capture_evaluation_run("compare()")` to track feature usage [deepeval/evaluate/compare.py:80-80](), [deepeval/telemetry.py:193-219]().
*   **Confident AI**: If the user is logged in, results are sent to the Confident AI platform via `wrap_up_experiment`, which calls the `experiments` endpoint [deepeval/evaluate/compare.py:116-121]().

Sources: [deepeval/evaluate/compare.py:80-121](), [deepeval/telemetry.py:193-219]()

---

# Page: Agent Skills for Coding Assistants

# Agent Skills for Coding Assistants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [skills/README.md](skills/README.md)
- [skills/deepeval-otel/LICENSE](skills/deepeval-otel/LICENSE)
- [skills/deepeval-otel/SKILL.md](skills/deepeval-otel/SKILL.md)
- [skills/deepeval-otel/references/endpoint-and-exporter.md](skills/deepeval-otel/references/endpoint-and-exporter.md)
- [skills/deepeval-otel/references/gen-ai-fallbacks.md](skills/deepeval-otel/references/gen-ai-fallbacks.md)
- [skills/deepeval-otel/references/span-attributes.md](skills/deepeval-otel/references/span-attributes.md)
- [skills/deepeval-otel/references/trace-attributes.md](skills/deepeval-otel/references/trace-attributes.md)
- [skills/deepeval-otel/templates/confident_otel_setup.py](skills/deepeval-otel/templates/confident_otel_setup.py)
- [skills/deepeval/LICENSE](skills/deepeval/LICENSE)
- [skills/deepeval/SKILL.md](skills/deepeval/SKILL.md)
- [skills/deepeval/references/artifact-contracts.md](skills/deepeval/references/artifact-contracts.md)
- [skills/deepeval/references/choose-use-case.md](skills/deepeval/references/choose-use-case.md)
- [skills/deepeval/references/confident-ai.md](skills/deepeval/references/confident-ai.md)
- [skills/deepeval/references/datasets.md](skills/deepeval/references/datasets.md)
- [skills/deepeval/references/intake.md](skills/deepeval/references/intake.md)
- [skills/deepeval/references/iteration-loop.md](skills/deepeval/references/iteration-loop.md)
- [skills/deepeval/references/metrics.md](skills/deepeval/references/metrics.md)
- [skills/deepeval/references/pytest-e2e-evals.md](skills/deepeval/references/pytest-e2e-evals.md)
- [skills/deepeval/references/synthetic-data.md](skills/deepeval/references/synthetic-data.md)
- [skills/deepeval/references/traced-evals.md](skills/deepeval/references/traced-evals.md)
- [skills/deepeval/templates/test_multi_turn_e2e.py](skills/deepeval/templates/test_multi_turn_e2e.py)
- [skills/deepeval/templates/test_single_turn_no_tracing.py](skills/deepeval/templates/test_single_turn_no_tracing.py)
- [skills/deepeval/templates/test_single_turn_tracing.py](skills/deepeval/templates/test_single_turn_tracing.py)

</details>



DeepEval provides a set of specialized "skills" designed for coding assistants like Claude (Web and Claude Code), Cursor, and other agentic IDEs. These skills provide the necessary context, templates, and reference materials to allow AI agents to autonomously instrument applications, generate evaluation datasets, and implement robust testing suites using the DeepEval framework.

## Overview of Skills

DeepEval skills are categorized into three distinct packages based on the level of integration and the specific observability requirements of the application.

| Skill | Purpose | Key Capabilities |
| --- | --- | --- |
| `deepeval` | **Core Evaluation & Workflow** | Adding eval suites, generating datasets/goldens, running `deepeval test run`, and iterative improvement loops. |
| `deepeval-tracing` | **SDK-Native Tracing** | Instrumenting apps with `@observe`, framework integrations (LangChain, LlamaIndex), and span-level metrics. |
| `deepeval-otel` | **Vendor-Neutral Observability** | Exporting raw OpenTelemetry/OTLP traces to Confident AI without requiring the `deepeval` Python package. |

Sources: [skills/README.md:9-13](), [skills/deepeval/SKILL.md:2-17](), [skills/deepeval-otel/SKILL.md:2-19]()

## Installation and Setup

Coding assistants discover these skills via specific directory structures or manifest files.

### Manual Installation
For local CLI agents like Claude Code, the skill folder should be placed in the project's local skills directory:
```bash
mkdir -p .claude/skills/
cp -r path/to/deepeval-repo/skills/deepeval .claude/skills/
```
[skills/README.md:24-31]()

### Plugin Manifests
For Cursor and other IDEs, the repository includes a `plugin.json` that points to the `./skills/` directory, allowing the editor to index the skill capabilities.
[skills/README.md:33-35](), [.claude-plugin/plugin.json:1-22]()

### Prerequisites
The target project must have the `deepeval` package installed for most workflows:
```bash
pip install -U deepeval
deepeval login  # Required for Confident AI reporting and hosted traces
```
[skills/README.md:52-64](), [skills/deepeval/SKILL.md:33-37]()

## Skill Workflows

The `deepeval` skill follows a structured workflow to ensure evaluations are persistent, reproducible, and integrated into CI/CD.

### Evaluation Workflow Diagram
This diagram illustrates how an Agent (Natural Language Space) translates user requirements into Code Entities (Code Space).

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["'Evaluate my RAG agent'"] --> B["Identify Use Case"]
        B --> C["Generate Dataset"]
    end

    subgraph "Code Entity Space (DeepEval Implementation)"
        C --> D["deepeval generate"]
        D --> E[".dataset.json"]
        E --> F["EvaluationDataset"]
        F --> G["test_single_turn_tracing.py"]
        G --> H["assert_test()"]
        H --> I["deepeval test run"]
    end

    subgraph "File System / Artifacts"
        E
        G
        J["metrics.py"]
    end

    G -.-> J
    I --> K["Confident AI / CLI TUI"]
```
Sources: [skills/deepeval/SKILL.md:39-49](), [skills/deepeval/references/artifact-contracts.md:6-14](), [skills/deepeval/references/choose-use-case.md:8-18]()

### Step-by-Step Execution
1.  **Classification**: The agent inspects the codebase to identify the app type (Chatbot, Agent, RAG, or Plain LLM) [skills/deepeval/references/choose-use-case.md:1-14]().
2.  **Intake**: The agent asks the user about evaluation models, dataset sources, and the desired number of iteration rounds [skills/deepeval/SKILL.md:80-82]().
3.  **Dataset Preparation**: If no dataset exists, the agent uses `deepeval generate` to create ~30-50 goldens [skills/deepeval/SKILL.md:94-106]().
4.  **Instrumentation**: The agent uses the `deepeval-tracing` skill to add `@observe` decorators or framework-specific callbacks [skills/deepeval/SKILL.md:110-112]().
5.  **Test Creation**: The agent creates a `tests/evals/` directory containing `test_<app>.py` and `metrics.py` [skills/deepeval/references/artifact-contracts.md:8-14]().
6.  **Execution**: The agent runs the suite using `deepeval test run` [skills/deepeval/SKILL.md:131-133]().

## Implementation Details

### Multi-Turn Conversational Evals
For chatbots, the skill utilizes the `ConversationSimulator` to generate test cases dynamically from conversational goldens.

```python
from deepeval.simulator import ConversationSimulator
from deepeval.dataset import EvaluationDataset
from deepeval import assert_test
from metrics import MULTI_TURN_METRICS

simulator = ConversationSimulator(model_callback=ai_app.chatbot_callback)
dataset = EvaluationDataset()
dataset.add_goldens_from_json_file("tests/evals/.dataset.json")

@pytest.mark.parametrize(
    "test_case",
    simulator.simulate(conversational_goldens=dataset.goldens, max_user_simulations=10)
)
def test_multi_turn(test_case):
    assert_test(test_case=test_case, metrics=MULTI_TURN_METRICS)
```
Sources: [skills/deepeval/templates/test_multi_turn_e2e.py:1-29](), [skills/deepeval/references/pytest-e2e-evals.md:135-173]()

### Tracing and OpenTelemetry (OTLP)
The `deepeval-otel` skill allows agents to instrument applications in any language by setting specific attribute keys.

**Data Flow: OTLP to Confident AI**
```mermaid
graph LR
    subgraph "Application Runtime"
        direction TB
        App["AI Application Code"]
        SDK["OTel SDK"]
        Attributes["'confident.span.type'"]
    end

    subgraph "Exporter Configuration"
        Exporter["OTLPSpanExporter"]
        Header["'x-confident-api-key'"]
    end

    subgraph "Confident AI Observatory"
        Endpoint["https://api.confident-ai.com/otlp/v1/traces"]
        UI["Trace Visualization"]
    end

    App --> SDK
    SDK --> Attributes
    Attributes --> Exporter
    Exporter --> Header
    Header --> Endpoint
    Endpoint --> UI
```
Sources: [skills/deepeval-otel/SKILL.md:29-36](), [skills/deepeval-otel/SKILL.md:68-74](), [skills/deepeval-otel/SKILL.md:85-93]()

### Key Attribute Mapping
When using `deepeval-otel`, the assistant sets the following attributes to ensure traces are correctly categorized in the Confident AI dashboard:
*   `confident.span.type`: Categorizes the span as `agent`, `llm`, `retriever`, or `tool` [skills/deepeval-otel/SKILL.md:40-42]().
*   `confident.trace.id`: Links spans to a specific trace context [skills/deepeval-otel/SKILL.md:91-93]().
*   `confident.span.input` / `confident.span.output`: Captures data for evaluation [skills/deepeval-otel/references/span-attributes.md]().

## Artifact Contracts
To ensure human-readability and maintainability, the skills adhere to a strict file layout:
*   `tests/evals/test_<app>.py`: The pytest entry point [skills/deepeval/references/artifact-contracts.md:11]().
*   `tests/evals/metrics.py`: Centralized metric definitions to avoid redundancy [skills/deepeval/references/artifact-contracts.md:12]().
*   `tests/evals/.dataset.json`: The source of truth for goldens [skills/deepeval/references/artifact-contracts.md:13]().

Sources: [skills/deepeval/references/artifact-contracts.md:1-35]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/black.yml](.github/workflows/black.yml)
- [.github/workflows/full_test_core_for_pr.yml](.github/workflows/full_test_core_for_pr.yml)
- [.github/workflows/test_confident.yml](.github/workflows/test_confident.yml)
- [.github/workflows/test_core.yml](.github/workflows/test_core.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [deepeval/simulator/controller/__init__.py](deepeval/simulator/controller/__init__.py)
- [deepeval/simulator/controller/template.py](deepeval/simulator/controller/template.py)
- [deepeval/simulator/controller/types.py](deepeval/simulator/controller/types.py)
- [tests/test_core/test_simulator/__init__.py](tests/test_core/test_simulator/__init__.py)

</details>



This document provides guidance for developers contributing to DeepEval, covering the test infrastructure, test execution patterns, code quality tools, and continuous integration workflows. This page focuses on the development process and testing framework, not on how end users write tests for their LLM applications.

For information about how end users write and run tests using DeepEval, see [Core Evaluation System](#2). For CI/CD integration patterns that users implement in their own projects, see [CI/CD Integration](#10.2).

---

## Development Environment Setup

DeepEval follows a fork-and-pull-request workflow [CONTRIBUTING.md:12](). Contributors are expected to use Poetry for dependency management to ensure environment consistency.

**Environment Initialization**
1. Create a Python virtual environment [CONTRIBUTING.md:16]().
2. Install dependencies using Poetry: `poetry install` [CONTRIBUTING.md:21]().
3. To include development-specific tools (like `pytest` and `black`), use: `poetry install --with dev` [.github/workflows/test_core.yml:62]().

**Sources:** [CONTRIBUTING.md:12-21](), [.github/workflows/test_core.yml:61-62]()

---

## Test Infrastructure

DeepEval uses `pytest` as its primary testing framework. The internal test suite is designed to handle both local development and automated CI environments, with logic to skip tests requiring API keys when they are unavailable.

### Pytest Configuration and Discovery

The testing infrastructure is configured to support asynchronous execution and specific logging requirements. For maintainer-led full test runs, specific environment variables and flags are used to enhance debuggability:

| Configuration / Flag | Value | Purpose |
|:---|:---|:---|
| `DEEPEVAL_TELEMETRY_OPT_OUT` | `1` | Disables telemetry during test execution [.github/workflows/test_core.yml:14]() |
| `DEEPEVAL_DEBUG_ASYNC` | `1` | Enables async debugging for core tests [.github/workflows/full_test_core_for_pr.yml:30]() |
| `PYTHONFAULTHANDLER` | `1` | Enables traceback on segfaults [.github/workflows/full_test_core_for_pr.yml:32]() |
| `faulthandler_timeout` | `300` | Sets timeout for dev tests to prevent hangs [.github/workflows/test_core.yml:91]() |

**Sources:** [.github/workflows/test_core.yml:14, 91](), [.github/workflows/full_test_core_for_pr.yml:30-32]()

### System Mapping: Testing Core Components

The following diagram maps the testing of the `ConversationSimulator` component, showing how test code interacts with simulator controllers and templates.

```mermaid
graph TD
    subgraph "Test Space (tests/test_core/test_simulator/)"
        TestSim["test_conversation_simulator.py"]
    end
    
    subgraph "Code Entity Space (deepeval.simulator.controller)"
        Ctrl["controller.py"]
        Tmpl["SimulatorControllerTemplate<br/>(template.py)"]
        Dec["Decision<br/>(types.py)"]
    end

    TestSim -->|calls| Ctrl
    Ctrl -->|uses| Tmpl
    Tmpl -->|returns prompt for| Dec
    Dec -->|determines| is_complete["is_complete (bool)"]
```

**Sources:** [deepeval/simulator/controller/template.py:4-19](), [deepeval/simulator/controller/types.py:9-12](), [tests/test_core/test_simulator/__init__.py:1-2]()

---

## Running Tests

For a detailed guide on executing the test suite, including integration and core tests, see [Running Tests](#10.1).

### Test Suite Categories

The codebase organizes tests into logical directories to separate core logic from external platform integrations:

1.  **Core Tests**: Located in `tests/test_core/`, validating metrics, datasets, and tracing [.github/workflows/test_core.yml:73]().
2.  **Dev Tests**: Subset of core tests (Synthesizer, Simulator) that often require heavy LLM usage [.github/workflows/test_core.yml:92]().
3.  **Confident Tests**: Located in `tests/test_confident/`, validating features that interact with the Confident AI platform [.github/workflows/test_confident.yml:64]().

**Sources:** [.github/workflows/test_core.yml:71-75, 92](), [.github/workflows/test_confident.yml:64]()

---

## CI/CD Integration

DeepEval uses GitHub Actions for continuous integration. For details on workflow configurations and automated testing, see [CI/CD Integration](#10.2).

### CI Workflow Architecture

The CI pipeline is split into "Core" tests for general PRs and "Full Core" tests for maintainers that include expensive E2E suites.

```mermaid
graph LR
    subgraph "CI/CD Entry Points"
        Push["push / pull_request"]
        Manual["workflow_dispatch"]
    end

    subgraph "Workflows"
        LintWF["Lint (black.yml)"]
        CoreWF["Core Tests (test_core.yml)"]
        ConfWF["Confident Tests (test_confident.yml)"]
        FullWF["Full Core (full_test_core_for_pr.yml)"]
    end

    Push --> LintWF
    Push --> CoreWF
    Push --> ConfWF
    Manual --> FullWF
```

**Sources:** [.github/workflows/black.yml:3-4](), [.github/workflows/test_core.yml:3-6](), [.github/workflows/full_test_core_for_pr.yml:3-4]()

---

## Code Quality and Standards

### Formatting and Linting
DeepEval uses `black` for formatting. A dedicated GitHub Action checks every PR for compliance using `black --check` [.github/workflows/black.yml:13-15](). Contributors are encouraged to run `black` locally before pushing [CONTRIBUTING.md:28]().

### Contribution Expectations
- **Maintain Consistency**: New features (like benchmarks) should follow existing patterns and reuse shared helper functions [CONTRIBUTING.md:26]().
- **Issue Lifecycle**: Issues with no activity for ≥ 12 months are closed as stale [CONTRIBUTING.md:35]().
- **Maintainers**: Core maintainers include `@trevor-cai`, `@A-Vamshi`, `@jeffreyip`, and `@kritinv` [MAINTAINERS.md:5-8]().

**Sources:** [CONTRIBUTING.md:26-35](), [MAINTAINERS.md:5-8](), [.github/workflows/black.yml:1-18]()

---

# Page: Running Tests

# Running Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/black.yml](.github/workflows/black.yml)
- [.github/workflows/full_test_core_for_pr.yml](.github/workflows/full_test_core_for_pr.yml)
- [.github/workflows/test_confident.yml](.github/workflows/test_confident.yml)
- [.github/workflows/test_core.yml](.github/workflows/test_core.yml)
- [deepeval/cli/dotenv_handler.py](deepeval/cli/dotenv_handler.py)
- [deepeval/models/llms/openrouter_model.py](deepeval/models/llms/openrouter_model.py)
- [deepeval/simulator/controller/__init__.py](deepeval/simulator/controller/__init__.py)
- [deepeval/simulator/controller/template.py](deepeval/simulator/controller/template.py)
- [deepeval/simulator/controller/types.py](deepeval/simulator/controller/types.py)
- [tests/test_core/test_evaluation/test_end_to_end/test_configs.py](tests/test_core/test_evaluation/test_end_to_end/test_configs.py)
- [tests/test_core/test_evaluation/test_execute/test_execute_conversational_test_case.py](tests/test_core/test_evaluation/test_execute/test_execute_conversational_test_case.py)
- [tests/test_core/test_evaluation/test_execute/test_execute_llm_test_case.py](tests/test_core/test_evaluation/test_execute/test_execute_llm_test_case.py)
- [tests/test_core/test_evaluation/test_execute/test_execute_mllm_test_case.py](tests/test_core/test_evaluation/test_execute/test_execute_mllm_test_case.py)
- [tests/test_core/test_imports.py](tests/test_core/test_imports.py)
- [tests/test_core/test_models/test_openrouter_model.py](tests/test_core/test_models/test_openrouter_model.py)
- [tests/test_core/test_simulator/__init__.py](tests/test_core/test_simulator/__init__.py)
- [tests/test_integrations/test_langchain/apps/langchain_agent_app.py](tests/test_integrations/test_langchain/apps/langchain_agent_app.py)
- [tests/test_integrations/test_langchain/apps/langchain_conditional_app.py](tests/test_integrations/test_langchain/apps/langchain_conditional_app.py)
- [tests/test_integrations/test_langchain/apps/langchain_multiple_tools_app.py](tests/test_integrations/test_langchain/apps/langchain_multiple_tools_app.py)
- [tests/test_integrations/test_langchain/apps/langchain_parallel_tools_app.py](tests/test_integrations/test_langchain/apps/langchain_parallel_tools_app.py)
- [tests/test_integrations/test_langchain/apps/langchain_retriever_app.py](tests/test_integrations/test_langchain/apps/langchain_retriever_app.py)
- [tests/test_integrations/test_langchain/apps/langchain_simple_app.py](tests/test_integrations/test_langchain/apps/langchain_simple_app.py)
- [tests/test_integrations/test_langchain/apps/langchain_single_tool_app.py](tests/test_integrations/test_langchain/apps/langchain_single_tool_app.py)
- [tests/test_integrations/test_langchain/apps/langchain_streaming_app.py](tests/test_integrations/test_langchain/apps/langchain_streaming_app.py)
- [tests/test_integrations/test_langchain/conftest.py](tests/test_integrations/test_langchain/conftest.py)
- [tests/test_integrations/test_langgraph/conftest.py](tests/test_integrations/test_langgraph/conftest.py)
- [tests/test_integrations/test_langgraph/schemas/langgraph_conditional_fact_check_schema.json](tests/test_integrations/test_langgraph/schemas/langgraph_conditional_fact_check_schema.json)
- [tests/test_integrations/test_openrouter/test_openrouter_generation.py](tests/test_integrations/test_openrouter/test_openrouter_generation.py)
- [tests/test_integrations/utils.py](tests/test_integrations/utils.py)

</details>



## Purpose and Scope

This document explains how to run tests using DeepEval's test execution system, including the CLI interface, pytest integration, and the internal execution pipeline. DeepEval leverages `pytest` as its underlying engine while providing specialized orchestration for LLM evaluation metrics, caching, and result persistence.

**Key capabilities documented here:**
- CLI-driven test execution with `deepeval test run`.
- Automated test discovery and lifecycle hooks via the DeepEval pytest plugin.
- Parallel and asynchronous metric execution with concurrency control.
- Result aggregation and persistence to local disk and Confident AI.
- Integration testing for external frameworks (LangChain, LangGraph).

---

## Test File Organization

DeepEval follows standard `pytest` conventions for test discovery and implementation.

### File Naming Requirements
Test files must follow specific naming patterns to be picked up by the runner:
- Files **must** start with the `test_` prefix (e.g., `test_chatbot.py`).
- Test functions within files must also start with `test_`.
- Files must have a `.py` extension.

### Implementation Patterns
DeepEval tests typically define an `LLMTestCase` and use `assert_test` or `evaluate` to run metrics against it.

```python
import pytest
from deepeval import assert_test
from deepeval.test_case import LLMTestCase
from deepeval.metrics import AnswerRelevancyMetric

def test_everything():
    test_case = LLMTestCase(
        input="What if these shoes don't fit?",
        actual_output="We offer a 30-day full refund at no extra cost.",
    )
    metric = AnswerRelevancyMetric(threshold=0.7)
    assert_test(test_case, [metric])
```

### Import Verification
The codebase includes comprehensive import tests to ensure all core modules and metrics are accessible.
- **Metrics**: Verifies that all built-in metrics (RAG, MCP, Safety, Agentic, etc.) can be imported correctly [tests/test_core/test_imports.py:1-64]().
- **Core Modules**: Ensures modules like `deepeval.test_run`, `deepeval.tracing`, and `deepeval.synthesizer` are available [tests/test_core/test_imports.py:160-179]().

**Sources:** [tests/test_core/test_imports.py:1-179]()

---

## Running Tests via CLI

The primary entry point for users is the `deepeval test run` command.

### Basic Command Structure
```bash
deepeval test run <test_file_or_directory> [OPTIONS]
```

**Diagram: CLI to Code Entity Mapping**
This diagram bridges the CLI command space to the specific functions and managers in the codebase.

```mermaid
graph TD
    subgraph "CLI Layer"
        CMD["deepeval test run"]
    end

    subgraph "Logic Layer (deepeval/cli/test.py)"
        RUN["run() function"]
        VALID["check_if_valid_file()"]
    end

    subgraph "Core Entity Space"
        GTRM["global_test_run_manager (TestRunManager)"]
        PYT["pytest.main()"]
        SET_RUN["deepeval.utils.set_is_running_deepeval(True)"]
    end

    CMD --> RUN
    RUN --> VALID
    RUN --> SET_RUN
    RUN --> GTRM
    RUN --> PYT
    
    GTRM -- "wrap_up_test_run()" --> DISPLAY["Result Table Display"]
```

### Key CLI Options and Environment Flags
| Option / Env Var | Code Entity / Setting | Description |
| :--- | :--- | :--- |
| `--use-cache` | `use_cache=True` | Enables metric result caching [tests/test_core/test_evaluation/test_execute/test_execute_mllm_test_case.py:67-67](). |
| `--ignore-errors` | `ignore_errors=True` | Continues execution if a metric fails or times out [tests/test_core/test_evaluation/test_execute/test_execute_mllm_test_case.py:138-139](). |
| `GENERATE_SCHEMAS` | `is_generate_mode()` | Used in integration tests to generate baseline JSON schemas [tests/test_integrations/utils.py:12-25](). |
| `DEEPEVAL_DEBUG_ASYNC`| `AsyncConfig` | Enables verbose logging for asynchronous tasks in CI [ .github/workflows/full_test_core_for_pr.yml:30-30](). |

---

## The Execution Pipeline

When a test calls `evaluate()` or `assert_test()`, it enters the execution engine which handles both synchronous and asynchronous paths.

### Execution Flow: Natural Language to Code
This diagram maps the conceptual steps of "running a test" to the specific classes and functions that handle the data flow.

```mermaid
graph TD
    subgraph "Natural Language Space"
        STEP1["1. Prepare Test Case"]
        STEP2["2. Orchestrate Execution"]
        STEP3["3. Run Metrics"]
        STEP4["4. Record Results"]
    end

    subgraph "Code Entity Space"
        TC["LLMTestCase (test_case.py)"]
        EXEC["_a_execute_llm_test_cases (execute.py)"]
        METRIC["BaseMetric.a_measure()"]
        RUN_MGR["TestRunManager.get_test_run()"]
    end

    STEP1 --> TC
    STEP2 --> EXEC
    STEP3 --> METRIC
    STEP4 --> RUN_MGR

    TC -.-> EXEC
    METRIC -.-> EXEC
    RUN_MGR -.-> EXEC
```
**Sources:** [deepeval/evaluate/execute.py:9-12](), [tests/test_core/test_evaluation/test_execute/test_execute_mllm_test_case.py:52-67]()

### Synchronous vs. Asynchronous Execution
DeepEval supports two primary execution modes:

1.  **Synchronous**:
    *   Iterates through test cases and metrics sequentially.
    *   Enforces timeouts via `DEEPEVAL_PER_TASK_TIMEOUT_SECONDS_OVERRIDE` [tests/test_core/test_evaluation/test_execute/test_execute_mllm_test_case.py:104-104]().
    *   Handles MLLM (Multimodal) cases by running `run_sync_with_timeout` [tests/test_core/test_evaluation/test_execute/test_execute_mllm_test_case.py:103-104]().

2.  **Asynchronous**:
    *   Uses `asyncio` to run metrics in parallel.
    *   Handles cancellations (e.g., from timeouts) while ensuring results are still persisted to the `TestRun`. Even if a coroutine is cancelled, `_a_execute_llm_test_cases` must persist `MetricData` [tests/test_core/test_evaluation/test_execute/test_execute_mllm_test_case.py:27-33]().

### Error and Timeout Handling
- **Persistence on Cancel**: If a metric call hangs (simulated via `asyncio.sleep`), the system marks the metric as `error=True` and `success=False` before exiting [tests/test_core/test_evaluation/test_execute/test_execute_mllm_test_case.py:38-42, 85-88]().
- **Missing Parameters**: The `ErrorConfig` class controls behavior when test cases lack required fields for specific metrics. Users can set `skip_on_missing_params=True` to avoid hard failures [tests/test_core/test_evaluation/test_end_to_end/test_configs.py:37-48]().

---

## Integration and Regression Testing

DeepEval includes specialized utilities for testing integrations with frameworks like LangChain and LangGraph.

### JSON Structure Assertion
To prevent regressions in trace formats, the test suite uses `assert_json_object_structure`. This function validates:
- **Unordered Paths**: Lists like `root.baseSpans` or `root.llmSpans` are compared without requiring specific order to accommodate parallel execution [tests/test_integrations/utils.py:103-116]().
- **Normalization**: Tool calls are normalized by name and argument keys for stable comparison [tests/test_integrations/utils.py:118-132]().

### Integration Hooks
Integration tests (e.g., LangGraph) use `pytest` hooks to automate cloud uploads:
- `pytest_sessionstart`: Initializes a `TestRun` at the start of the session [tests/test_integrations/test_langgraph/conftest.py:64-88]().
- `pytest_runtest_makereport`: After each test, it extracts input/output from traces and adds a test case to the active run [tests/test_integrations/test_langgraph/conftest.py:90-123]().

**Sources:** [tests/test_integrations/utils.py:87-188](), [tests/test_integrations/test_langgraph/conftest.py:1-123]()

---

## CI/CD and Automated Testing

### GitHub Actions Workflows
DeepEval uses several workflows to maintain code quality:
- **Core Tests (`test_core.yml`)**: Runs the full suite including synthesizers and datasets. It installs dev dependencies like `chromadb` and model deps [ .github/workflows/test_core.yml:61-63]().
- **Full Core Tests (`full_test_core_for_pr.yml`)**: A maintainer-only workflow that runs extensive E2E tests with high timeouts and async debugging enabled [ .github/workflows/full_test_core_for_pr.yml:21-40]().
- **Confident Tests (`test_confident.yml`)**: Validates integration with the Confident AI platform [ .github/workflows/test_confident.yml:1-65]().
- **Linting (`black.yml`)**: Enforces code style using Black [ .github/workflows/black.yml:1-18]().

### Environment and Secret Management
- **API Keys**: Keys for OpenAI, Azure, Google, Anthropic, and others are managed via `.env` files or CI secrets [ .env.example:1-62]().
- **Telemetry**: Opt-out is enforced in CI via `DEEPEVAL_TELEMETRY_OPT_OUT: 1` [ .github/workflows/test_core.yml:14-14]().

**Sources:**
- [ .github/workflows/test_core.yml:1-104]()
- [ .github/workflows/full_test_core_for_pr.yml:1-107]()
- [ .github/workflows/test_confident.yml:1-65]()
- [tests/test_core/test_evaluation/test_execute/test_execute_mllm_test_case.py:1-198]()
- [tests/test_core/test_evaluation/test_end_to_end/test_configs.py:1-165]()
- [ .env.example:1-114]()

---

# Page: CI/CD Integration

# CI/CD Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/black.yml](.github/workflows/black.yml)
- [.github/workflows/full_test_core_for_pr.yml](.github/workflows/full_test_core_for_pr.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test_confident.yml](.github/workflows/test_confident.yml)
- [.github/workflows/test_core.yml](.github/workflows/test_core.yml)
- [.scripts/changelog/generate.py](.scripts/changelog/generate.py)
- [deepeval/models/llms/constants.py](deepeval/models/llms/constants.py)
- [deepeval/simulator/controller/__init__.py](deepeval/simulator/controller/__init__.py)
- [deepeval/simulator/controller/template.py](deepeval/simulator/controller/template.py)
- [deepeval/simulator/controller/types.py](deepeval/simulator/controller/types.py)
- [docs/content/changelog/changelog-2024.mdx](docs/content/changelog/changelog-2024.mdx)
- [docs/content/changelog/index.mdx](docs/content/changelog/index.mdx)
- [docs/lib/generated/changelog-contributors.json](docs/lib/generated/changelog-contributors.json)
- [tests/test_core/test_simulator/__init__.py](tests/test_core/test_simulator/__init__.py)

</details>



This document describes DeepEval's continuous integration and continuous deployment (CI/CD) infrastructure, focusing on GitHub Actions workflows for automated testing, code quality checks, and framework integration validation.

## Overview

DeepEval utilizes GitHub Actions to automate a multi-tiered testing strategy. The CI/CD system consists of core system validation, framework integration testing, platform synchronization tests, and automated release management. All workflows are defined in the `.github/workflows/` directory and execute automatically on code changes.

**Sources:** [.github/workflows/test_core.yml:1-104](), [.github/workflows/test_confident.yml:1-65](), [.github/workflows/release.yml:1-96]()

## Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to main"]
        PR["Pull Request"]
        Manual["workflow_dispatch"]
        VersionBump["Push deepeval/_version.py"]
    end
    
    subgraph "GitHub Actions Workflows"
        CoreWF["test_core.yml<br/>Core Engine Tests"]
        FullCoreWF["full_test_core_for_pr.yml<br/>Maintainer Deep Tests"]
        ConfidentWF["test_confident.yml<br/>Platform Sync Tests"]
        ReleaseWF["release.yml<br/>AI Changelog & Release"]
        LintWF["black.yml<br/>Linting"]
    end
    
    subgraph "Execution Entities"
        PytestCore["pytest tests/test_core/"]
        PytestConf["pytest tests/test_confident/"]
        ChangelogGen[".scripts/changelog/generate.py"]
        BlackLint["psf/black"]
    end
    
    Push --> CoreWF
    Push --> ReleaseWF
    PR --> CoreWF
    PR --> LintWF
    Manual --> FullCoreWF
    Manual --> ConfidentWF
    VersionBump --> ReleaseWF
    
    CoreWF --> PytestCore
    FullCoreWF --> PytestCore
    ConfidentWF --> PytestConf
    ReleaseWF --> ChangelogGen
    LintWF --> BlackLint
```

**Sources:** [.github/workflows/test_core.yml:3-6](), [.github/workflows/full_test_core_for_pr.yml:3-12](), [.github/workflows/test_confident.yml:3-6](), [.github/workflows/release.yml:3-16](), [.github/workflows/black.yml:3-3]()

## Core Testing Workflows

DeepEval maintains two primary core testing workflows to balance speed for contributors and depth for maintainers.

### 1. Standard Core Tests (`test_core.yml`)
This workflow validates the fundamental evaluation engine, including metrics, synthesizers, and dataset management. It handles "forked PR" security by splitting test execution based on the presence of the `OPENAI_API_KEY` secret.

| Step | Condition | Commands |
|------|-----------|----------|
| **Run tests** | `OPENAI_API_KEY != ''` | `pytest tests/test_core/` (excluding synthesizer/datasets) |
| **Run tests (no secrets)** | `OPENAI_API_KEY == ''` | `pytest tests/test_core/` (ignoring E2E and API-dependent files) |
| **Run dev tests** | `OPENAI_API_KEY != ''` | `pytest tests/test_core/test_synthesizer/ tests/test_core/test_datasets/ tests/test_core/test_simulator/` |

**Sources:** [.github/workflows/test_core.yml:69-103]()

### 2. Full Core Tests (`full_test_core_for_pr.yml`)
A maintainer-only workflow triggered manually via `workflow_dispatch`. It enables deeper debugging and verbose logging for specific Pull Requests.
- **Debug Flags:** Sets `DEEPEVAL_DEBUG_ASYNC=1`, `PYTHONASYNCIODEBUG=1`, and `PYTHONFAULTHANDLER=1`.
- **Logging:** Configures `log_cli=true` with `INFO` level and specific formats for detailed trace analysis.

**Sources:** [.github/workflows/full_test_core_for_pr.yml:27-40]()

### Virtual Environment Caching
To optimize runner performance, both workflows cache the Poetry virtual environment:
- **Key:** `venv-${{ runner.os }}-${{ steps.setup-python.outputs.python-version }}-${{ hashFiles('**/poetry.lock') }}`
- **Path:** `.venv`

**Sources:** [.github/workflows/test_core.yml:39-44](), [.github/workflows/full_test_core_for_pr.yml:71-76]()

## Release and Changelog Automation

DeepEval uses an AI-powered release pipeline to maintain its changelog and GitHub Releases.

### AI Release Workflow (`release.yml`)
Triggered by tags or changes to `deepeval/_version.py`. It automates the following:
1. **Tagging:** Automatically creates a git tag if the version in `_version.py` is updated.
2. **Changelog Generation:** Executes `.scripts/changelog/generate.py` which uses LLMs to categorize PRs into "New Feature", "Bug Fix", "Improvement", etc.
3. **Draft Release:** Uses `gh release create` to generate a draft release with the extracted notes.

**Sources:** [.github/workflows/release.yml:29-96]()

### Changelog Generator Logic
The script `generate.py` parses git history and GitHub PR data into structured `AiReleaseNote` objects.

```mermaid
graph LR
    subgraph "Natural Language Space"
        PR_Body["PR Title & Body"]
        Git_Diff["Code Diff"]
    end

    subgraph "Code Entity Space"
        Generator[".scripts/changelog/generate.py"]
        Model["AiReleaseNote (Pydantic)"]
        Registry["CATEGORY_ORDER"]
    end

    PR_Body --> Generator
    Git_Diff --> Generator
    Generator --> Model
    Model -->|"category validation"| Registry
```

**Sources:** [.scripts/changelog/generate.py:38-45](), [.scripts/changelog/generate.py:89-114]()

## Platform Integration Testing

The `test_confident.yml` workflow validates the synchronization between the local `deepeval` client and the Confident AI platform.

### Environment Requirements
These tests require both `OPENAI_API_KEY` and `CONFIDENT_API_KEY` to be present in the repository secrets.

| Variable | Source | Purpose |
|----------|--------|---------|
| `OPENAI_API_KEY` | `${{ secrets.OPENAI_API_KEY }}` | Used for metric evaluation during sync tests |
| `CONFIDENT_API_KEY` | `${{ secrets.CONFIDENT_API_KEY }}` | Authenticates with Confident AI for dataset/run uploads |

**Sources:** [.github/workflows/test_confident.yml:60-64]()

## Code Quality and Linting

DeepEval enforces consistent code style using `black`.

### Linting Workflow (`black.yml`)
Triggered on every Pull Request.
- **Tool:** `psf/black@stable`
- **Scope:** Checks the entire repository (`src: "."`) including Jupyter notebooks (`jupyter: true`).
- **Mode:** Runs in `--check` mode to fail the CI if formatting deviates from the standard.

**Sources:** [.github/workflows/black.yml:1-18]()

## Environment Configuration

CI environments are configured via environment variables to control framework behavior and telemetry.

| Variable | Value | Role |
|----------|-------|------|
| `DEEPEVAL_TELEMETRY_OPT_OUT` | `1` | Disables usage tracking during automated runs. |
| `PYTEST_ADDOPTS` | `-vv -rA --maxfail=1` | Configures pytest for maximum visibility and fail-fast behavior. |
| `LOG_LEVEL` | `"info"` | Sets the default logging verbosity for maintainer tests. |
| `DEFAULT_GPT_MODEL` | `"gpt-5.4"` | Default model referenced in constants for evaluation. |

**Sources:** [.github/workflows/test_core.yml:14](), [.github/workflows/full_test_core_for_pr.yml:31-36](), [deepeval/models/llms/constants.py:5]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_integrations.yml](.github/workflows/test_integrations.yml)
- [CITATION.cff](CITATION.cff)
- [deepeval/__init__.py](deepeval/__init__.py)
- [deepeval/_version.py](deepeval/_version.py)
- [deepeval/confident/api.py](deepeval/confident/api.py)
- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/compare.py](deepeval/evaluate/compare.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/integrations/pydantic_ai/__init__.py](deepeval/integrations/pydantic_ai/__init__.py)
- [deepeval/integrations/pydantic_ai/instrumentator.py](deepeval/integrations/pydantic_ai/instrumentator.py)
- [deepeval/integrations/pydantic_ai/otel.py](deepeval/integrations/pydantic_ai/otel.py)
- [deepeval/metrics/answer_relevancy/answer_relevancy.py](deepeval/metrics/answer_relevancy/answer_relevancy.py)
- [deepeval/metrics/arena_g_eval/__init__.py](deepeval/metrics/arena_g_eval/__init__.py)
- [deepeval/metrics/arena_g_eval/arena_g_eval.py](deepeval/metrics/arena_g_eval/arena_g_eval.py)
- [deepeval/metrics/arena_g_eval/schema.py](deepeval/metrics/arena_g_eval/schema.py)
- [deepeval/metrics/arena_g_eval/template.py](deepeval/metrics/arena_g_eval/template.py)
- [deepeval/metrics/arena_g_eval/utils.py](deepeval/metrics/arena_g_eval/utils.py)
- [deepeval/metrics/bias/bias.py](deepeval/metrics/bias/bias.py)
- [deepeval/metrics/contextual_precision/contextual_precision.py](deepeval/metrics/contextual_precision/contextual_precision.py)
- [deepeval/metrics/contextual_recall/contextual_recall.py](deepeval/metrics/contextual_recall/contextual_recall.py)
- [deepeval/metrics/contextual_relevancy/contextual_relevancy.py](deepeval/metrics/contextual_relevancy/contextual_relevancy.py)
- [deepeval/metrics/faithfulness/faithfulness.py](deepeval/metrics/faithfulness/faithfulness.py)
- [deepeval/metrics/g_eval/g_eval.py](deepeval/metrics/g_eval/g_eval.py)
- [deepeval/metrics/hallucination/hallucination.py](deepeval/metrics/hallucination/hallucination.py)
- [deepeval/metrics/knowledge_retention/knowledge_retention.py](deepeval/metrics/knowledge_retention/knowledge_retention.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/summarization/summarization.py](deepeval/metrics/summarization/summarization.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/metrics/toxicity/toxicity.py](deepeval/metrics/toxicity/toxicity.py)
- [deepeval/plugins/plugin.py](deepeval/plugins/plugin.py)
- [deepeval/progress_context.py](deepeval/progress_context.py)
- [deepeval/prompt/__init__.py](deepeval/prompt/__init__.py)
- [deepeval/prompt/api.py](deepeval/prompt/api.py)
- [deepeval/prompt/prompt.py](deepeval/prompt/prompt.py)
- [deepeval/prompt/utils.py](deepeval/prompt/utils.py)
- [deepeval/synthesizer/chunking/context_generator.py](deepeval/synthesizer/chunking/context_generator.py)
- [deepeval/synthesizer/chunking/doc_chunker.py](deepeval/synthesizer/chunking/doc_chunker.py)
- [deepeval/synthesizer/synthesizer.py](deepeval/synthesizer/synthesizer.py)
- [deepeval/synthesizer/utils.py](deepeval/synthesizer/utils.py)
- [deepeval/telemetry.py](deepeval/telemetry.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/arena_test_case.py](deepeval/test_case/arena_test_case.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/tracing/__init__.py](deepeval/tracing/__init__.py)
- [deepeval/tracing/api.py](deepeval/tracing/api.py)
- [deepeval/tracing/context.py](deepeval/tracing/context.py)
- [deepeval/tracing/integrations.py](deepeval/tracing/integrations.py)
- [deepeval/tracing/otel/exporter.py](deepeval/tracing/otel/exporter.py)
- [deepeval/tracing/otel/utils.py](deepeval/tracing/otel/utils.py)
- [deepeval/tracing/tracing.py](deepeval/tracing/tracing.py)
- [deepeval/tracing/types.py](deepeval/tracing/types.py)
- [deepeval/tracing/utils.py](deepeval/tracing/utils.py)
- [deepeval/utils.py](deepeval/utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/test_confident/test_compare.py](tests/test_confident/test_compare.py)
- [tests/test_confident/test_prompt.py](tests/test_confident/test_prompt.py)
- [tests/test_core/test_prompts/test_interpolation.py](tests/test_core/test_prompts/test_interpolation.py)
- [tests/test_core/test_synthesizer/test_doc_chunker.py](tests/test_core/test_synthesizer/test_doc_chunker.py)
- [tests/test_core/test_tracing/example_e2e_trace_evals.py](tests/test_core/test_tracing/example_e2e_trace_evals.py)
- [tests/test_integrations/test_exporter/readable_spans.py](tests/test_integrations/test_exporter/readable_spans.py)
- [tests/test_integrations/test_exporter/test_pydantic_ai.py](tests/test_integrations/test_exporter/test_pydantic_ai.py)
- [tests/test_integrations/test_langgraph/apps/main.py](tests/test_integrations/test_langgraph/apps/main.py)
- [tests/test_integrations/test_langgraph/test_create_task.py](tests/test_integrations/test_langgraph/test_create_task.py)

</details>



This glossary defines technical terms, domain-specific jargon, and core entities within the `deepeval` codebase. It serves as a reference for onboarding engineers to understand the relationships between high-level evaluation concepts and their concrete implementations.

## Core Evaluation Entities

The evaluation system is built on a hierarchy of data structures that represent different stages of the testing lifecycle, from raw data to executed test results.

### Test Case
A `test_case` is the atomic unit of evaluation in `deepeval`. It represents a single interaction or a full conversation with an LLM application.
- **LLMTestCase**: Represents a single-turn interaction. It requires an `input` and `actual_output` at minimum [deepeval/test_case/llm_test_case.py:169-215](). It can include optional fields like `retrieval_context` for RAG or `tools_called` for agents [deepeval/test_case/llm_test_case.py:174-187]().
- **ConversationalTestCase**: Represents a multi-turn interaction consisting of a list of `LLMTestCase` objects acting as turns [deepeval/test_case/conversational_test_case.py:14-25]().

### Golden
A `Golden` is a precursor to a `test_case`. It contains the data needed to generate a test case (like `input` and `expected_output`) but lacks the `actual_output` from the LLM being tested [deepeval/dataset/golden.py:1-30](). Goldens are typically stored in datasets and "hydrated" into test cases during an evaluation run via `EvaluationDataset` methods [deepeval/dataset/dataset.py:156-168]().

### Metric
A `Metric` is the "ruler" used to score a test case. All metrics inherit from `BaseMetric` and implement a `measure` (and `a_measure` for async) method that returns a score between 0 and 1 [deepeval/metrics/base_metric.py:1-20]().
- **G-Eval**: A flexible LLM-as-a-judge metric that uses a natural language criteria to evaluate outputs [deepeval/metrics/g_eval/g_eval.py:43-81]().
- **DAGMetric**: A deterministic graph-based LLM-as-a-judge metric builder.

### Natural Language to Code Entity Mapping
The following diagram bridges the gap between evaluation concepts and the specific Python classes used in the codebase.

**Evaluation Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Input"]
        LLMResponse["LLM Response"]
        IdealResponse["Reference Answer"]
        Criteria["Evaluation Criteria"]
    end

    subgraph "Code Entity Space (deepeval)"
        TC["LLMTestCase (llm_test_case.py)"]
        G["Golden (golden.py)"]
        M["BaseMetric (base_metric.py)"]
        GE["GEval (g_eval.py)"]
    end

    UserQuery -->|mapped to| TC
    LLMResponse -->|mapped to| TC
    IdealResponse -->|stored in| G
    G -->|converted to| TC
    Criteria -->|defined in| GE
    TC -->|evaluated by| M
```
Sources: [deepeval/test_case/llm_test_case.py:169-215](), [deepeval/dataset/golden.py:1-30](), [deepeval/metrics/g_eval/g_eval.py:43-81]()

---

## Tracing and Observability

`deepeval` includes a sophisticated tracing system to monitor internal LLM application steps (like retrieval or tool calls) for component-level evaluation.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Trace** | A collection of spans representing a single execution path of an LLM app. | [deepeval/tracing/types.py:58-61]() |
| **Span** | A single unit of work within a trace (e.g., an LLM call, a retrieval step). | [deepeval/tracing/types.py:51-57]() |
| **TraceManager** | Singleton responsible for managing active traces, spans, and flushing data to the API. | [deepeval/tracing/tracing.py:170-213]() |
| **@observe** | A decorator used to automatically wrap functions into spans for tracing. | [deepeval/tracing/tracing.py:420-460]() |

**Trace Execution Flow**
```mermaid
sequenceDiagram
    participant App as LLM Application
    participant TM as TraceManager (tracing.py)
    participant API as Confident AI (api.py)

    App->>TM: start_trace()
    Note over TM: Generates trace_uuid
    App->>TM: create_span(LlmSpan)
    TM-->>App: Span Context
    App->>TM: end_span()
    App->>TM: end_trace()
    TM->>TM: _trace_queue.put(trace)
    TM->>API: POST /v1/traces
```
Sources: [deepeval/tracing/tracing.py:170-213](), [deepeval/tracing/api.py:37-43](), [deepeval/confident/api.py:34-34]()

---

## Data Synthesis and Management

### Synthesizer
The `Synthesizer` class is used to programmatically generate `Golden` records from source documents using "evolution" techniques to increase complexity [deepeval/synthesizer/synthesizer.py:110-153]().

### Evolution
A technique used during synthesis to transform a simple prompt into a more complex one (e.g., Reasoning, Multi-context, or Constraints) to better test LLM edge cases [deepeval/synthesizer/synthesizer.py:68-76]().

### EvaluationDataset
A stateful container for `Golden` records. It handles persistence to local files (`.json`, `.csv`, `.jsonl`) and synchronization with the Confident AI platform [deepeval/dataset/dataset.py:69-108]().

---

## System Infrastructure

### Confident AI
The cloud platform (SaaS) that acts as the backend for `deepeval`. It stores test runs, datasets, and traces for visualization and monitoring [deepeval/confident/api.py:34-34]().

### DeepEvalBaseLLM
An abstract base class that allows users to plug in any LLM provider (OpenAI, Anthropic, custom local models) for use as a "judge" in metrics [deepeval/models/base_model.py:1-20]().

### MCP (Model Context Protocol)
Integration for standardized tool and resource calling. `deepeval` supports evaluating MCP tool calls via specialized parameters in `LLMTestCase` [deepeval/test_case/llm_test_case.py:23-29]().

### Prompt Object
A managed entity for prompt engineering that supports versioning, interpolation (F-strings), and synchronization with the cloud platform [deepeval/prompt/prompt.py:118-164]().

**Prompt Lifecycle and Code Integration**
```mermaid
graph LR
    subgraph "Local Development"
        P["Prompt Class (prompt.py)"]
        PC["Cache (.deepeval-prompt-cache.json)"]
    end

    subgraph "Confident AI Platform"
        API["Endpoints.PROMPTS_ENDPOINT"]
        PV["Prompt Versions"]
    end

    P -->|load/save| PC
    P -->|push()| API
    API -->|pull()| P
    P -->|interpolate()| FinalStr["Formatted String"]
```
Sources: [deepeval/prompt/prompt.py:118-164](), [deepeval/prompt/api.py:16-35](), [deepeval/confident/api.py:34-34]()