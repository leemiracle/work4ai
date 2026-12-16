# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Holistic Evaluation of Language Models (HELM) framework, covering its core purpose, architecture, and major components. It serves as an entry point for understanding how HELM's modular system enables comprehensive evaluation of language models across multiple domains and modalities.

For detailed system architecture information, see [System Architecture](#2). For practical usage instructions, see [User Guide](#3). For extending HELM with new models or scenarios, see [Developer Guide](#5).

## What is HELM?

HELM is an open-source Python framework developed by Stanford's Center for Research on Foundation Models (CRFM) for holistic, reproducible, and transparent evaluation of foundation models. The framework provides a unified interface for evaluating large language models (LLMs) and multimodal models across diverse tasks, metrics, and model providers.

### Core Capabilities

HELM standardizes the evaluation process through several key components:

- **Unified Model Interface**: Access to models from multiple providers (OpenAI, Anthropic, Google, HuggingFace, etc.) through a consistent API
- **Standardized Benchmarks**: Datasets and evaluation scenarios in a common format
- **Comprehensive Metrics**: Beyond accuracy, including efficiency, bias, toxicity, and safety measurements  
- **Web Interface**: Interactive exploration of prompts, responses, and results
- **Leaderboards**: Public comparison of model performance across benchmarks

Sources: [README.md:26-32]()

## HELM Ecosystem Architecture

The HELM framework consists of a core evaluation system with multiple domain-specific extensions:

```mermaid
graph TB
    subgraph "Core HELM Framework"
        CORE["helm-core<br/>Base Infrastructure"]
        CLI["helm-run<br/>helm-summarize<br/>helm-server"]
        CONFIG["model_deployments.yaml<br/>model_metadata.yaml<br/>tokenizer_configs.yaml"]
    end
    
    subgraph "Domain Extensions"
        VHELM["VHELM<br/>Vision-Language Models"]
        HEIM["HEIM<br/>Text-to-Image Models"] 
        MEDHELM["MedHELM<br/>Medical Domain"]
        AUDIO["Audio HELM<br/>Audio-Language Models"]
        TORR["ToRR<br/>Table Reasoning"]
    end
    
    subgraph "Model Providers"
        OPENAI["OpenAIClient"]
        ANTHROPIC["AnthropicClient"] 
        GOOGLE["VertexAIClient"]
        HF["HuggingFaceClient"]
        TOGETHER["TogetherClient"]
    end
    
    subgraph "Output Systems"
        RESULTS["Results Database<br/>SQLite/MongoDB"]
        FRONTEND["React Frontend<br/>helm-frontend/"]
        LEADERBOARDS["Public Leaderboards<br/>crfm.stanford.edu"]
    end
    
    CORE --> CLI
    CORE --> CONFIG
    CORE --> VHELM
    CORE --> HEIM
    CORE --> MEDHELM
    CORE --> AUDIO
    CORE --> TORR
    
    CONFIG --> OPENAI
    CONFIG --> ANTHROPIC
    CONFIG --> GOOGLE
    CONFIG --> HF
    CONFIG --> TOGETHER
    
    CLI --> RESULTS
    RESULTS --> FRONTEND
    FRONTEND --> LEADERBOARDS
```

Sources: [README.md:26-32](), [README.md:69-87]()

## Core Execution Pipeline

HELM's evaluation process follows a three-stage pipeline implemented through command-line tools:

```mermaid
sequenceDiagram
    participant User
    participant helmrun as "helm-run"
    participant RunSpecFactory
    participant Runner
    participant ModelClients as "Model Clients"
    participant helmsummarize as "helm-summarize"
    participant helmserver as "helm-server"
    participant Browser
    
    User->>helmrun: "helm-run --run-entries mmlu:model=openai/gpt2 --suite my-suite"
    helmrun->>RunSpecFactory: "construct_run_specs()"
    RunSpecFactory-->>helmrun: "List[RunSpec]"
    helmrun->>Runner: "run_benchmarking()"
    Runner->>ModelClients: "execute_requests()"
    ModelClients-->>Runner: "RequestResults"
    Runner-->>helmrun: "Benchmark complete"
    
    User->>helmsummarize: "helm-summarize --suite my-suite"
    helmsummarize->>helmsummarize: "Aggregate results, compute metrics"
    helmsummarize-->>User: "Summary JSON files generated"
    
    User->>helmserver: "helm-server --suite my-suite"
    helmserver->>Browser: "Serve frontend at localhost:8000"
    Browser-->>User: "Interactive leaderboard"
```

### Pipeline Stages

1. **`helm-run`**: Executes benchmark scenarios against specified models, generating raw evaluation results
2. **`helm-summarize`**: Processes results to compute aggregate metrics and generate summary tables  
3. **`helm-server`**: Launches a web server to display results through an interactive interface

Sources: [README.md:52-58]()

## Key System Components

### Configuration Management

HELM uses YAML configuration files to manage model deployments, metadata, and tokenizer settings:

- **`model_deployments.yaml`**: Defines model endpoints and API configurations
- **`model_metadata.yaml`**: Stores model properties and capabilities  
- **`tokenizer_configs.yaml`**: Configures tokenization settings per model

### Scenario and Metrics System

The framework defines evaluation tasks through:

- **Scenarios**: Task definitions that generate test instances
- **Adapters**: Specifications for how models interact with tasks
- **Metrics**: Evaluation logic for computing performance measures

For detailed information on creating scenarios and metrics, see [Creating New Scenarios](#5.2).

### Model Integration

HELM supports multiple model providers through a unified client interface:

| Provider | Client Class | Configuration |
|----------|-------------|---------------|
| OpenAI | `OpenAIClient` | API key authentication |
| Anthropic | `AnthropicClient` | API key authentication |  
| Google | `VertexAIClient` | Service account credentials |
| HuggingFace | `HuggingFaceClient` | Hub authentication |
| Together | `TogetherClient` | API key authentication |

For adding new model providers, see [Adding New Models](#5.1).

Sources: [README.md:29]()

## Domain-Specific Extensions

HELM has been extended to support evaluation across multiple specialized domains:

### Vision-Language Models (VHELM)
Evaluates models that process both text and images, including visual question answering and image captioning tasks.

### Text-to-Image Models (HEIM)  
Benchmarks text-to-image generation models on aspects like image quality, prompt alignment, and safety.

### Medical Domain (MedHELM)
Specialized benchmarks for evaluating language models on medical and healthcare tasks.

### Audio-Language Models
Evaluation scenarios for models that process audio and speech inputs alongside text.

### Table Reasoning (ToRR)
Benchmarks for evaluating reasoning capabilities over structured tabular data.

Sources: [README.md:79-87]()

## Public Leaderboards

HELM maintains several official leaderboards showcasing model performance:

- **[HELM Capabilities](https://crfm.stanford.edu/helm/capabilities/latest/)**: Core language model capabilities
- **[HELM Safety](https://crfm.stanford.edu/helm/safety/latest/)**: Safety and bias evaluation
- **[VHELM](https://crfm.stanford.edu/helm/vhelm/latest/)**: Vision-language model performance

For reproducing leaderboard results, see [Reproducing Leaderboards](#3.4).

Sources: [README.md:69-73]()

## Getting Started

To begin using HELM:

1. **Installation**: Install from PyPI with `pip install crfm-helm`
2. **Basic Usage**: Follow the [Quick Start](#3.1) guide to run your first benchmark
3. **Configuration**: Set up model credentials and deployment configurations
4. **Results**: Use the web interface to explore evaluation results

For comprehensive setup instructions, see [Installation and Setup](#3.1). For command-line usage details, see [Command Line Interface](#3.2).

Sources: [README.md:42-61]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/estimate_cost_audio.py](scripts/estimate_cost_audio.py)
- [src/helm/benchmark/model_metadata_registry.py](src/helm/benchmark/model_metadata_registry.py)
- [src/helm/benchmark/run_expander.py](src/helm/benchmark/run_expander.py)
- [src/helm/benchmark/run_spec_factory.py](src/helm/benchmark/run_spec_factory.py)
- [src/helm/clients/huggingface_client.py](src/helm/clients/huggingface_client.py)
- [src/helm/clients/huggingface_pipeline_client.py](src/helm/clients/huggingface_pipeline_client.py)
- [src/helm/clients/mistral_client.py](src/helm/clients/mistral_client.py)
- [src/helm/clients/openai_client.py](src/helm/clients/openai_client.py)
- [src/helm/clients/openai_responses_client.py](src/helm/clients/openai_responses_client.py)
- [src/helm/clients/test_huggingface_client.py](src/helm/clients/test_huggingface_client.py)
- [src/helm/clients/test_together_client.py](src/helm/clients/test_together_client.py)
- [src/helm/clients/together_client.py](src/helm/clients/together_client.py)
- [src/helm/clients/vertexai_client.py](src/helm/clients/vertexai_client.py)
- [src/helm/config/model_deployments.yaml](src/helm/config/model_deployments.yaml)
- [src/helm/config/model_metadata.yaml](src/helm/config/model_metadata.yaml)
- [src/helm/config/tokenizer_configs.yaml](src/helm/config/tokenizer_configs.yaml)
- [src/helm/tokenizers/auto_tokenizer.py](src/helm/tokenizers/auto_tokenizer.py)
- [src/helm/tokenizers/grok_tokenizer.py](src/helm/tokenizers/grok_tokenizer.py)
- [src/helm/tokenizers/huggingface_tokenizer.py](src/helm/tokenizers/huggingface_tokenizer.py)
- [src/helm/tokenizers/test_grok_tokenizer.py](src/helm/tokenizers/test_grok_tokenizer.py)
- [src/helm/tokenizers/test_huggingface_tokenizer.py](src/helm/tokenizers/test_huggingface_tokenizer.py)

</details>



This document provides a technical overview of HELM's modular architecture and how its major components interact to enable comprehensive language model evaluation. It focuses on the core systems that manage model configurations, client abstractions, and benchmark execution.

For information about specific evaluation scenarios and metrics, see [Scenario and Metrics System](#2.3). For details about the web interface implementation, see [Web Interface and Frontend](#2.5).

## Overview

HELM's architecture is built around several key principles:
- **Model Provider Abstraction**: Unified interfaces for diverse model APIs (OpenAI, Anthropic, HuggingFace, etc.)
- **Configuration-Driven**: YAML-based configuration system for models, tokenizers, and deployments
- **Modular Client System**: Pluggable client implementations with automatic routing
- **Extensible Run Specifications**: Flexible system for defining and expanding benchmark configurations

The system processes benchmark requests through a pipeline that resolves configurations, routes to appropriate clients, executes evaluations, and aggregates results.

## Configuration Management System

HELM's configuration system consists of three primary YAML files that define how models, tokenizers, and deployments are managed:

```mermaid
graph TB
    subgraph "Configuration Files"
        MD[model_deployments.yaml]
        MM[model_metadata.yaml] 
        TC[tokenizer_configs.yaml]
    end
    
    subgraph "Registry Layer"
        MDR[ModelDeploymentRegistry]
        MMR[ModelMetadataRegistry]
        TCR[TokenizerConfigRegistry]
    end
    
    subgraph "Runtime Resolution"
        RSF[RunSpecFactory]
        AT[AutoTokenizer]
        AC[AutoClient]
    end
    
    MD --> MDR
    MM --> MMR
    TC --> TCR
    
    MDR --> RSF
    MMR --> RSF
    TCR --> AT
    MDR --> AC
    
    style MDR fill:#f9f9f9
    style MMR fill:#f9f9f9
    style TCR fill:#f9f9f9
```

**Configuration Hierarchy and Resolution**

The `model_deployments.yaml` file defines specific deployments with their client specifications:

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Deployment identifier | `openai/gpt-4` |
| `model_name` | Links to model metadata | `openai/gpt-4-0613` |
| `tokenizer_name` | Links to tokenizer config | `openai/cl100k_base` |
| `client_spec.class_name` | Client implementation | `helm.clients.openai_client.OpenAIClient` |
| `max_sequence_length` | Context window limit | `8192` |

The `model_metadata.yaml` file provides model properties and capabilities:

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Model identifier | `openai/gpt-4-0613` |
| `display_name` | Human-readable name | `GPT-4 (June 2013)` |
| `tags` | Capability markers | `[TEXT_MODEL_TAG, INSTRUCTION_FOLLOWING_MODEL_TAG]` |
| `access` | Availability level | `limited` |
| `num_parameters` | Model size | `1000000000000` |

Sources: [src/helm/config/model_deployments.yaml:11-18](), [src/helm/config/model_metadata.yaml:88-126](), [src/helm/config/tokenizer_configs.yaml:11-18]()

## Model Client Architecture

HELM abstracts different model providers through a unified client interface with automatic routing and caching:

```mermaid
graph TB
    subgraph "Request Layer"
        REQ[Request]
        RR[RequestResult]
    end
    
    subgraph "Auto-Routing Layer"
        AC[AutoClient]
        AT[AutoTokenizer]
    end
    
    subgraph "Client Implementations"
        OAI[OpenAIClient]
        ANT[AnthropicClient]
        TOG[TogetherClient]
        HF[HuggingFaceClient]
        VAI[VertexAIClient]
        MIS[MistralClient]
    end
    
    subgraph "Provider APIs"
        OAPI[OpenAI API]
        AAPI[Anthropic API]
        TAPI[Together API]
        HAPI[HuggingFace Models]
        VAPI[Google Vertex AI]
        MAPI[Mistral API]
    end
    
    subgraph "Caching Layer"
        CACHE[CachingClient]
        CC[CacheConfig]
    end
    
    REQ --> AC
    AC --> OAI
    AC --> ANT
    AC --> TOG
    AC --> HF
    AC --> VAI
    AC --> MIS
    
    OAI --> CACHE
    ANT --> CACHE
    TOG --> CACHE
    HF --> CACHE
    VAI --> CACHE
    MIS --> CACHE
    
    CACHE --> CC
    
    OAI --> OAPI
    ANT --> AAPI
    TOG --> TAPI
    HF --> HAPI
    VAI --> VAPI
    MIS --> MAPI
    
    CACHE --> RR
    
    REQ --> AT
    AT --> RR
```

**Client Interface and Implementations**

All clients implement the base `Client` interface with a `make_request` method that accepts a `Request` object and returns a `RequestResult`. The `CachingClient` base class provides transparent caching functionality.

Key client implementations include:

- **OpenAIClient**: Handles OpenAI API requests with chat completions and embeddings [src/helm/clients/openai_client.py:120-145]()
- **TogetherClient**: Manages Together AI API with model-specific request rewriting [src/helm/clients/together_client.py:154-184]()
- **HuggingFaceClient**: Direct model inference using Transformers library [src/helm/clients/huggingface_client.py:56-104]()
- **VertexAIClient**: Google Vertex AI integration with safety settings [src/helm/clients/vertexai_client.py:60-81]()

Each client handles provider-specific requirements like authentication, request formatting, and response parsing while presenting a uniform interface.

Sources: [src/helm/clients/openai_client.py:120-145](), [src/helm/clients/together_client.py:154-184](), [src/helm/clients/huggingface_client.py:56-104](), [src/helm/clients/vertexai_client.py:60-81]()

## Run Specification and Expansion System

HELM uses a sophisticated system to define and expand benchmark configurations through `RunSpec` objects and `RunExpander` classes:

```mermaid
graph TB
    subgraph "Run Definition"
        OSP[ObjectSpec]
        RSF[run_spec_function]
        RS[RunSpec]
    end
    
    subgraph "Expansion Layer"
        ME[ModelRunExpander]
        MTE[MaxTrainInstancesRunExpander]
        IFE[FollowFormatInstructionsRunExpander]
        CE[CustomRunExpanders]
    end
    
    subgraph "Model-Specific Adaptations"
        AC2[AnthropicClaude2RunExpander]
        AC3[AnthropicClaude3RunExpander]
        NOVA[NovaRunExpander]
        IDEFICS[IDEFICSInstructRunExpander]
    end
    
    subgraph "Final Configuration"
        FRS[Final RunSpec List]
        AS[AdapterSpec]
        MS[MetricSpec]
    end
    
    OSP --> RSF
    RSF --> RS
    
    RS --> ME
    RS --> MTE
    RS --> IFE
    RS --> CE
    
    ME --> AC2
    ME --> AC3
    ME --> NOVA
    ME --> IDEFICS
    
    AC2 --> FRS
    AC3 --> FRS
    NOVA --> FRS
    IDEFICS --> FRS
    
    ME --> FRS
    MTE --> FRS
    IFE --> FRS
    CE --> FRS
    
    FRS --> AS
    FRS --> MS
```

**Run Specification Construction Process**

The `construct_run_specs` function in `RunSpecFactory` orchestrates the expansion process:

1. **Parse ObjectSpec**: Extract run function name and arguments [src/helm/benchmark/run_spec_factory.py:49-60]()
2. **Apply RunExpanders**: Transform base RunSpec with various expansions [src/helm/benchmark/run_spec_factory.py:62-75]()
3. **Model-Specific Adaptations**: Apply model-specific prompt modifications [src/helm/benchmark/run_spec_factory.py:105-175]()
4. **Validation**: Ensure model and deployment compatibility [src/helm/benchmark/run_spec_factory.py:106-112]()

**Key RunExpander Types**

| Expander | Purpose | Configuration |
|----------|---------|---------------|
| `ModelRunExpander` | Select model variants | `model=all`, `model=openai/*` |
| `MaxTrainInstancesRunExpander` | Few-shot learning curves | `max_train_instances=all` |
| `FollowFormatInstructionsRunExpander` | Add format instructions | `follow_format_instructions=instruct` |
| `AnthropicClaude2RunExpander` | Claude-specific prompting | Applied automatically for Claude 1/2 models |

Sources: [src/helm/benchmark/run_spec_factory.py:49-75](), [src/helm/benchmark/run_expander.py:36-46](), [src/helm/benchmark/run_expander.py:299-334]()

## Registry and Metadata Management

HELM maintains several registries that provide runtime access to configuration data:

```mermaid
graph LR
    subgraph "Model Management"
        GMM[get_model_metadata]
        GMNT[get_model_names_with_tag]
        MHT[model_has_tag]
    end
    
    subgraph "Deployment Resolution"
        GMD[get_model_deployment]
        GDMD[get_default_model_deployment_for_model]
        GMNT2[get_model_names_with_tokenizer]
    end
    
    subgraph "Tokenizer Access"
        GTC[get_tokenizer_config]
        AT[AutoTokenizer._get_tokenizer]
    end
    
    subgraph "Data Structures"
        MM[ModelMetadata]
        MD[ModelDeployment] 
        TC[TokenizerConfig]
    end
    
    GMM --> MM
    GMNT --> MM
    MHT --> MM
    
    GMD --> MD
    GDMD --> MD
    GMNT2 --> MD
    
    GTC --> TC
    AT --> TC
    
    MM --> TAGS[tags: List[str]]
    MD --> CLIENT[client_spec: ObjectSpec]
    TC --> TSPEC[tokenizer_spec: ObjectSpec]
```

**Registry Functions and Model Resolution**

The `ModelMetadataRegistry` provides functions for model discovery and capability checking:

- `get_model_metadata(model_name)`: Retrieve full metadata for a model [src/helm/benchmark/model_metadata_registry.py:171-179]()
- `get_model_names_with_tag(tag)`: Find models with specific capabilities [src/helm/benchmark/model_metadata_registry.py:187-189]()
- `model_has_tag(model_name, tag)`: Check if model supports a feature [src/helm/benchmark/model_metadata_registry.py:192-194]()

**Model Tags and Capabilities**

HELM uses a comprehensive tagging system to categorize model capabilities:

| Tag Category | Examples | Purpose |
|--------------|----------|---------|
| Modality | `TEXT_MODEL_TAG`, `VISION_LANGUAGE_MODEL_TAG` | Define input/output types |
| Functionality | `FULL_FUNCTIONALITY_TEXT_MODEL_TAG`, `LIMITED_FUNCTIONALITY_TEXT_MODEL_TAG` | API capability levels |
| Provider-Specific | `ANTHROPIC_CLAUDE_3_MODEL_TAG`, `OPENAI_CHATGPT_MODEL_TAG` | Special handling requirements |
| Behavior | `INSTRUCTION_FOLLOWING_MODEL_TAG`, `BUGGY_TEMP_0_TAG` | Model behavior characteristics |

Sources: [src/helm/benchmark/model_metadata_registry.py:171-194](), [src/helm/benchmark/model_metadata_registry.py:9-83]()

## Request Processing Pipeline

The complete request processing flow demonstrates how all architectural components work together:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "helm-run CLI"
    participant RSF as "RunSpecFactory"
    participant AC as "AutoClient" 
    participant Client as "ModelClient"
    participant API as "Provider API"
    participant Cache as "CacheConfig"
    
    User->>CLI: "helm-run --run-entries scenario:model=openai/gpt-4"
    CLI->>RSF: "construct_run_specs(ObjectSpec)"
    
    RSF->>RSF: "Parse run function and args"
    RSF->>RSF: "Apply RunExpanders"
    RSF->>RSF: "Resolve model deployment"
    RSF->>RSF: "Apply model-specific adaptations"
    RSF-->>CLI: "List[RunSpec]"
    
    loop "For each RunSpec"
        CLI->>AC: "make_request(Request)"
        AC->>AC: "Route to appropriate client"
        AC->>Client: "make_request(Request)"
        
        Client->>Cache: "Check cache with key"
        alt "Cache hit"
            Cache-->>Client: "Cached result"
        else "Cache miss"
            Client->>API: "Provider-specific request"
            API-->>Client: "Provider response"
            Client->>Cache: "Store result"
        end
        
        Client-->>AC: "RequestResult"
        AC-->>CLI: "RequestResult"
    end
    
    CLI-->>User: "Benchmark complete"
```

**Key Pipeline Stages**

1. **Configuration Resolution**: `RunSpecFactory.construct_run_specs` resolves model deployments and applies expansions
2. **Client Routing**: `AutoClient` selects appropriate client based on deployment configuration  
3. **Request Execution**: Model-specific clients handle provider API communication
4. **Caching**: `CachingClient` provides transparent result caching across all clients
5. **Response Processing**: Clients normalize provider responses into standard `RequestResult` format

Sources: [src/helm/benchmark/run_spec_factory.py:49-181](), [src/helm/tokenizers/auto_tokenizer.py:21-59]()

---

# Page: Core Evaluation Pipeline

# Core Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/huggingface_models.md](docs/huggingface_models.md)
- [src/helm/benchmark/huggingface_registration.py](src/helm/benchmark/huggingface_registration.py)
- [src/helm/benchmark/model_deployment_registry.py](src/helm/benchmark/model_deployment_registry.py)
- [src/helm/benchmark/run.py](src/helm/benchmark/run.py)
- [src/helm/benchmark/runner.py](src/helm/benchmark/runner.py)
- [src/helm/benchmark/tokenizer_config_registry.py](src/helm/benchmark/tokenizer_config_registry.py)

</details>



This document covers HELM's core evaluation pipeline, which encompasses the end-to-end process from benchmark execution through result summarization to web presentation. The pipeline consists of three main commands: `helm-run`, `helm-summarize`, and `helm-server`. For information about model configuration and client management, see [Model Integration and Configuration](#2.2). For details about scenario definitions and metrics, see [Scenario and Metrics System](#2.3).

## Pipeline Overview

The HELM evaluation pipeline follows a sequential three-stage process:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "helm-run"
    participant Factory as "RunSpecFactory"
    participant Runner as "Runner"
    participant Executor as "Executor"
    participant Summarize as "helm-summarize"
    participant Server as "helm-server"
    participant WebUI as "Web Interface"
    
    User->>CLI: "helm-run --run-entries ... --suite my-suite"
    CLI->>Factory: "construct_run_specs()"
    Factory-->>CLI: "List[RunSpec]"
    CLI->>Runner: "run_benchmarking(run_specs)"
    
    loop "For each RunSpec"
        Runner->>Runner: "create_scenario()"
        Runner->>Runner: "adapt() -> RequestStates"
        Runner->>Executor: "execute() -> responses"
        Runner->>Runner: "evaluate_metrics() -> Stats"
        Runner->>Runner: "write output files"
    end
    
    Runner-->>CLI: "Complete"
    
    User->>Summarize: "helm-summarize --suite my-suite"
    Summarize->>Summarize: "aggregate results & generate JSON"
    Summarize-->>User: "Summary files created"
    
    User->>Server: "helm-server --suite my-suite"
    Server->>WebUI: "serve static files + data"
    WebUI-->>User: "Interactive leaderboard"
```

Sources: [src/helm/benchmark/run.py:203-299](), [src/helm/benchmark/runner.py:210-349](), [README.md:50-61]()

## Key Components

### Run Entry Processing

The pipeline begins by converting run entries into executable `RunSpec` objects:

```mermaid
graph LR
    RunEntry["RunEntry<br/>description, priority, groups"] --> Factory["run_entries_to_run_specs()"]
    Factory --> RunSpec["RunSpec<br/>name, scenario_spec, adapter_spec, metric_specs"]
    
    Config["Configuration Files<br/>--conf-paths"] --> RunEntry
    CLI["--run-entries"] --> RunEntry
    
    Factory --> Filter1["Filter by models<br/>--models-to-run"]
    Factory --> Filter2["Filter by groups<br/>--groups-to-run"] 
    Factory --> Filter3["Filter by priority<br/>--priority"]
```

Sources: [src/helm/benchmark/run.py:28-71](), [src/helm/benchmark/presentation/run_entry.py:9]()

### Runner Execution Flow

The `Runner` class orchestrates the core benchmark execution:

```mermaid
graph TD
    RunAll["run_all(run_specs)"] --> RunOne["run_one(run_spec)"]
    RunOne --> Scenario["create_scenario()"]
    Scenario --> Instances["scenario.get_instances()"]
    Instances --> Downsample["downsample_eval_instances()"]
    Downsample --> Preprocess["DataPreprocessor.preprocess()"]
    Preprocess --> Adapt["adapter.adapt() -> RequestStates"]
    Adapt --> Execute["executor.execute()"]
    Execute --> Annotate["annotator_executor.execute()"]
    Annotate --> Metrics["evaluate metrics"]
    Metrics --> Output["write output files"]
    
    Output --> RunSpecJSON["run_spec.json"]
    Output --> ScenarioJSON["scenario.json"]
    Output --> StateJSON["scenario_state.json"] 
    Output --> StatsJSON["stats.json"]
    Output --> PerInstanceJSON["per_instance_stats.json"]
```

Sources: [src/helm/benchmark/runner.py:227-349](), [src/helm/benchmark/runner.py:210-226]()

## Execution Infrastructure

### ExecutionSpec Configuration

The `run_benchmarking` function creates an `ExecutionSpec` that configures the execution environment:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `auth` | API authentication | Created from service args |
| `url` | Server endpoint | `--server-url` or local path |
| `local_path` | Local file system | `--local-path` (default: "prod_env") |
| `parallelism` | Thread count | `--num-threads` (default: 4) |
| `sqlite_cache_backend_config` | SQLite caching | Auto-configured if no MongoDB |
| `mongo_cache_backend_config` | MongoDB caching | `--mongo-uri` if provided |

Sources: [src/helm/benchmark/run.py:104-112](), [src/helm/benchmark/executor.py]()

### Output Directory Structure

The pipeline creates a structured output hierarchy:

```mermaid
graph TD
    OutputPath["benchmark_output/"] --> Instances["scenario_instances/"]
    OutputPath --> Runs["runs/{suite}/"]
    OutputPath --> Models["models/"]
    
    Instances --> InstanceFiles["scenario:args/<br/>input_instances.json"]
    
    Runs --> RunDir["{run_spec.name}/"]
    RunDir --> RunSpecFile["run_spec.json"]
    RunDir --> ScenarioFile["scenario.json"]
    RunDir --> StateFile["scenario_state.json"]
    RunDir --> StatsFile["stats.json"]
    RunDir --> PerInstanceFile["per_instance_stats.json"]
    
    Runs --> EvalCache["eval_cache/"]
```

Sources: [src/helm/benchmark/runner.py:175-187](), [src/helm/benchmark/runner.py:331-346]()

## Command Line Interface

### helm-run Arguments

The `helm-run` command accepts numerous configuration options:

| Category | Arguments | Purpose |
|----------|-----------|---------|
| **Input** | `--conf-paths`, `--run-entries` | Specify benchmarks to run |
| **Filtering** | `--models-to-run`, `--groups-to-run`, `--priority` | Filter run specs |
| **Execution** | `--max-eval-instances`, `--num-train-trials` | Control evaluation scope |
| **Output** | `--output-path`, `--suite` | Configure output location |
| **Performance** | `--num-threads`, `--dry-run` | Control execution behavior |
| **Caching** | `--cache-instances`, `--mongo-uri`, `--disable-cache` | Configure caching |

Sources: [src/helm/benchmark/run.py:131-194](), [src/helm/benchmark/run.py:302-377]()

### Model Registration

The pipeline supports dynamic model registration for Hugging Face models:

```mermaid
graph LR
    HFFlag["--enable-huggingface-models"] --> Register["register_huggingface_hub_model_from_flag_value()"]
    LocalFlag["--enable-local-huggingface-models"] --> RegisterLocal["register_huggingface_local_model_from_flag_value()"]
    
    Register --> ModelDeploy["register_model_deployment()"]
    RegisterLocal --> ModelDeploy
    
    ModelDeploy --> TokenizerConfig["register_tokenizer_config()"]
    ModelDeploy --> ModelMetadata["register_model_metadata()"]
```

Sources: [src/helm/benchmark/run.py:209-219](), [src/helm/benchmark/huggingface_registration.py:79-107]()

## Integration Points

### Cache Management

The pipeline implements a sophisticated caching system:

- **Request-Response Cache**: Stores API calls to avoid redundant requests
- **Instance Cache**: Saves generated instances with `--cache-instances` flag  
- **Backend Support**: SQLite (default) or MongoDB via `--mongo-uri`
- **Cache Statistics**: Reported via `cache_stats.print_status()`

Sources: [src/helm/benchmark/run.py:96-102](), [src/helm/benchmark/runner.py:247-264](), [src/helm/benchmark/runner.py:348]()

### Error Handling and Recovery

The `Runner` implements robust error handling:

- **Skip Completed Runs**: `--skip-completed-runs` checks for existing output files
- **Error Modes**: `--exit-on-error` for fail-fast vs. continue-on-error
- **Run Validation**: Checks for required output files in `_is_run_completed()`
- **Failed Run Tracking**: Collects and reports failed runs at the end

Sources: [src/helm/benchmark/runner.py:192-208](), [src/helm/benchmark/runner.py:217-225]()

### Result File Format

Each completed run generates five JSON files:

1. **run_spec.json**: Complete `RunSpec` configuration
2. **scenario.json**: Scenario definition and metadata  
3. **scenario_state.json**: Request states and responses
4. **stats.json**: Aggregated evaluation statistics
5. **per_instance_stats.json**: Per-instance evaluation results

These files serve as input for the `helm-summarize` stage of the pipeline.

Sources: [src/helm/benchmark/runner.py:331-346](), [src/helm/benchmark/runner.py:198-208]()

---

# Page: Model Integration and Configuration

# Model Integration and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/estimate_cost_audio.py](scripts/estimate_cost_audio.py)
- [src/helm/benchmark/model_metadata_registry.py](src/helm/benchmark/model_metadata_registry.py)
- [src/helm/benchmark/run_expander.py](src/helm/benchmark/run_expander.py)
- [src/helm/benchmark/run_spec_factory.py](src/helm/benchmark/run_spec_factory.py)
- [src/helm/clients/huggingface_client.py](src/helm/clients/huggingface_client.py)
- [src/helm/clients/huggingface_pipeline_client.py](src/helm/clients/huggingface_pipeline_client.py)
- [src/helm/clients/mistral_client.py](src/helm/clients/mistral_client.py)
- [src/helm/clients/openai_client.py](src/helm/clients/openai_client.py)
- [src/helm/clients/openai_responses_client.py](src/helm/clients/openai_responses_client.py)
- [src/helm/clients/test_huggingface_client.py](src/helm/clients/test_huggingface_client.py)
- [src/helm/clients/test_together_client.py](src/helm/clients/test_together_client.py)
- [src/helm/clients/together_client.py](src/helm/clients/together_client.py)
- [src/helm/clients/vertexai_client.py](src/helm/clients/vertexai_client.py)
- [src/helm/config/model_deployments.yaml](src/helm/config/model_deployments.yaml)
- [src/helm/config/model_metadata.yaml](src/helm/config/model_metadata.yaml)
- [src/helm/config/tokenizer_configs.yaml](src/helm/config/tokenizer_configs.yaml)
- [src/helm/tokenizers/auto_tokenizer.py](src/helm/tokenizers/auto_tokenizer.py)
- [src/helm/tokenizers/grok_tokenizer.py](src/helm/tokenizers/grok_tokenizer.py)
- [src/helm/tokenizers/huggingface_tokenizer.py](src/helm/tokenizers/huggingface_tokenizer.py)
- [src/helm/tokenizers/test_grok_tokenizer.py](src/helm/tokenizers/test_grok_tokenizer.py)
- [src/helm/tokenizers/test_huggingface_tokenizer.py](src/helm/tokenizers/test_huggingface_tokenizer.py)

</details>



This document describes how HELM integrates and configures different language models from various providers. It covers the configuration files, registry systems, client implementations, and the flow of model selection and deployment during benchmark evaluation.

For information about how scenarios and metrics are defined, see [Scenario and Metrics System](#2.3). For details about the core evaluation pipeline that uses these model configurations, see [Core Evaluation Pipeline](#2.1).

## Configuration Architecture

HELM uses three main YAML configuration files to define models, their deployments, and tokenizers:

### Configuration File Structure

```mermaid
graph TD
    MD["model_deployments.yaml"] --> MDR["ModelDeploymentRegistry"]
    MM["model_metadata.yaml"] --> MMR["ModelMetadataRegistry"] 
    TC["tokenizer_configs.yaml"] --> TCR["TokenizerConfigRegistry"]
    
    MDR --> AC["AutoClient"]
    MMR --> RSF["RunSpecFactory"]
    TCR --> AT["AutoTokenizer"]
    
    AC --> OC["OpenAIClient"]
    AC --> HC["HuggingFaceClient"]
    AC --> VC["VertexAIClient"]
    AC --> TOC["TogetherClient"]
    
    RSF --> RE["RunExpander"]
    RE --> RS["RunSpec"]
```

**Model Deployments** ([src/helm/config/model_deployments.yaml:1-50]()) define how to access specific model instances:
- `name`: Deployment identifier (e.g., "openai/gpt-4")
- `model_name`: References the model in model_metadata.yaml
- `tokenizer_name`: References the tokenizer in tokenizer_configs.yaml  
- `max_sequence_length`: Maximum context length
- `client_spec`: Specifies the client class and configuration

**Model Metadata** ([src/helm/config/model_metadata.yaml:1-50]()) contains descriptive information:
- `display_name`: Human-readable model name
- `description`: Model description and links
- `creator_organization_name`: Organization that created the model
- `access`: Access level (open, limited, closed)
- `tags`: Model capabilities and characteristics
- `num_parameters`: Model size

**Tokenizer Configs** ([src/helm/config/tokenizer_configs.yaml:1-50]()) define tokenization:
- `tokenizer_spec`: Tokenizer class and initialization arguments
- `end_of_text_token`: EOS token
- `prefix_token`: BOS token

Sources: [src/helm/config/model_deployments.yaml:1-100](), [src/helm/config/model_metadata.yaml:1-150](), [src/helm/config/tokenizer_configs.yaml:1-50]()

## Registry System

HELM uses registry classes to load and manage configurations from the YAML files:

### Registry Loading Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MDR as "ModelDeploymentRegistry"
    participant MMR as "ModelMetadataRegistry"
    participant TCR as "TokenizerConfigRegistry"
    participant FS as "File System"
    
    App->>MDR: register_model_deployments_from_path()
    MDR->>FS: Load model_deployments.yaml
    FS-->>MDR: YAML content
    MDR->>MDR: Parse and store deployments
    
    App->>MMR: register_model_metadata_from_path()
    MMR->>FS: Load model_metadata.yaml
    FS-->>MMR: YAML content
    MMR->>MMR: Parse and store metadata
    
    App->>TCR: register_tokenizer_configs_from_path()
    TCR->>FS: Load tokenizer_configs.yaml
    FS-->>TCR: YAML content
    TCR->>TCR: Parse and store configs
```

**ModelMetadataRegistry** ([src/helm/benchmark/model_metadata_registry.py:150-180]()) provides:
- `get_model_metadata()`: Retrieve metadata for a model name
- `get_model_names_with_tag()`: Find models with specific tags
- `get_all_text_models()`: Get all text-capable models

**Global Model Collections** are maintained as module-level variables:
- `ALL_MODELS_METADATA`: List of all registered models
- `MODEL_NAME_TO_MODEL_METADATA`: Dictionary for fast lookup

Sources: [src/helm/benchmark/model_metadata_registry.py:150-238]()

## Client Architecture

HELM implements a pluggable client architecture to support different model providers:

### Client Class Hierarchy

```mermaid
classDiagram
    class CachingClient {
        +cache_config: CacheConfig
        +make_request(request: Request) RequestResult
        +make_cache_key() Dict
    }
    
    class OpenAIClient {
        +client: OpenAI
        +tokenizer: Tokenizer
        +_make_chat_request()
        +_make_embedding_request()
    }
    
    class HuggingFaceClient {
        +tokenizer: HuggingFaceTokenizer
        +pretrained_model_name_or_path: str
        +make_request()
    }
    
    class VertexAIClient {
        +project_id: str
        +location: str
        +safety_settings: Dict
        +make_request()
    }
    
    class TogetherClient {
        +api_key: str
        +together_model: str
        +convert_to_raw_request()
    }
    
    CachingClient <|-- OpenAIClient
    CachingClient <|-- HuggingFaceClient  
    CachingClient <|-- VertexAIClient
    CachingClient <|-- TogetherClient
```

**Key Client Features:**
- **Caching**: All clients inherit caching capabilities from `CachingClient`
- **Request Translation**: Each client converts HELM `Request` objects to provider-specific API calls
- **Response Normalization**: Clients return standardized `RequestResult` objects
- **Error Handling**: Provider-specific error handling and retry logic

**OpenAIClient** ([src/helm/clients/openai_client.py:120-150]()) supports:
- Chat completions and embeddings
- Multimodal prompts (text + images)
- Special handling for reasoning models (o1 series)

**HuggingFaceClient** ([src/helm/clients/huggingface_client.py:50-100]()) supports:
- Local model inference
- Custom stopping criteria
- Logprob computation

Sources: [src/helm/clients/openai_client.py:120-200](), [src/helm/clients/huggingface_client.py:1-100](), [src/helm/clients/vertexai_client.py:60-100](), [src/helm/clients/together_client.py:150-200]()

## Model Selection and Deployment Flow

The process of selecting and configuring models for evaluation follows this flow:

### Run Specification Construction

```mermaid
flowchart TD
    RS["RunSpec Creation"] --> ME["ModelExpander"]
    ME --> RSF["RunSpecFactory.construct_run_specs()"]
    
    RSF --> MDL["Model Deployment Lookup"]
    MDL --> MMD["Model Metadata Lookup"]
    MMD --> TC["Tag-based Configuration"]
    
    TC --> RE1["AnthropicClaude2RunExpander"]
    TC --> RE2["ChatMLRunExpander"] 
    TC --> RE3["StopRunExpander"]
    TC --> RE4["GlobalPrefixRunExpander"]
    
    RE1 --> FS["Final RunSpec"]
    RE2 --> FS
    RE3 --> FS
    RE4 --> FS
    
    FS --> AC["AutoClient.make_request()"]
```

**Model Resolution Process** ([src/helm/benchmark/run_spec_factory.py:77-110]()):

1. **Model/Deployment Inference**: If only model is specified, find default deployment. If only deployment is specified, infer model name.

2. **Validation**: Ensure the specified model matches the deployment's target model.

3. **Tag-based Modifications**: Apply run expanders based on model tags:
   - `NO_NEWLINES_TAG`: Add hash stop sequences
   - `CHATML_MODEL_TAG`: Apply ChatML formatting
   - `ANTHROPIC_CLAUDE_*_TAG`: Add Claude-specific prompting

**ModelRunExpander** ([src/helm/benchmark/run_expander.py:578-650]()) handles model selection:
- Supports predefined model groups (e.g., "all", "text", "instruction_following")
- Expands single run spec into multiple specs for different models
- Integrates with model metadata registry for tag-based filtering

Sources: [src/helm/benchmark/run_spec_factory.py:77-181](), [src/helm/benchmark/run_expander.py:578-700]()

## Special Model Handling

HELM includes specialized run expanders for models that require custom prompt formatting or configuration:

### Model-Specific Adaptations

| Model Family | Expander Class | Purpose |
|--------------|----------------|---------|
| Claude 1 & 2 | `AnthropicClaude2RunExpander` | Add Human/Assistant prompts for API validation |
| Claude 3 | `AnthropicClaude3RunExpander` | Filter invalid stop sequences |
| Amazon Nova | `NovaRunExpander` | Add explicit format-following instructions |
| IDEFICS | `IDEFICSInstructRunExpander` | Apply special conversation format |
| Llava | `LlavaRunExpander` | Use USER/ASSISTANT format with image tokens |
| OpenFlamingo | `OpenFlamingoRunExpander` | Add endofchunk tokens |

**Example: Claude 2 Prompt Formatting** ([src/helm/benchmark/run_expander.py:299-335]()):
```python
HUMAN_PROMPT = "\n\nHuman:"
AI_PROMPT = "\n\nAssistant:"

# Adds required prompt structure for Claude API validation
global_prefix = HUMAN_PROMPT + " " + IN_CONTEXT_LEARNING_INSTRUCTIONS_PREFIX
global_suffix = IN_CONTEXT_LEARNING_INSTRUCTIONS_SUFFIX + AI_PROMPT
```

**Tag-Driven Configuration** ([src/helm/benchmark/run_spec_factory.py:115-175]()):
- Models are tagged in metadata (e.g., `ANTHROPIC_CLAUDE_2_MODEL_TAG`)
- RunSpecFactory checks tags and applies appropriate expanders
- Ensures models work correctly with their API requirements

Sources: [src/helm/benchmark/run_expander.py:299-450](), [src/helm/benchmark/run_spec_factory.py:115-175]()

## Tokenization Integration

HELM provides unified tokenization through the `AutoTokenizer` system:

### Tokenizer Architecture

```mermaid
graph LR
    AT["AutoTokenizer"] --> TGT["_get_tokenizer()"]
    TGT --> TCR["get_tokenizer_config()"]
    TCR --> TS["TokenizerSpec"]
    TS --> CO["create_object()"]
    
    CO --> HFT["HuggingFaceTokenizer"]
    CO --> TT["TiktokenTokenizer"] 
    CO --> CT["CohereLocalTokenizer"]
    CO --> A21T["AI21LocalTokenizer"]
    
    HFT --> HFC["HuggingFace Cache"]
    TT --> OAI["OpenAI tiktoken"]
```

**AutoTokenizer** ([src/helm/tokenizers/auto_tokenizer.py:21-60]()) provides:
- Automatic tokenizer selection based on tokenizer name
- Credential injection for API-based tokenizers
- Caching of tokenizer instances
- Unified interface across different tokenizer implementations

**Token Configuration**: Each tokenizer config specifies:
- `tokenizer_spec`: Class name and initialization arguments
- Special tokens for text boundaries
- Provider-specific parameters (trust_remote_code, model paths)

Sources: [src/helm/tokenizers/auto_tokenizer.py:21-80](), [src/helm/config/tokenizer_configs.yaml:1-100]()

---

# Page: Scenario and Metrics System

# Scenario and Metrics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helm/benchmark/__init__.py](src/helm/benchmark/__init__.py)
- [src/helm/benchmark/annotation/omni_math/gpt_evaluation_zero_shot_template.txt](src/helm/benchmark/annotation/omni_math/gpt_evaluation_zero_shot_template.txt)
- [src/helm/benchmark/annotation/omni_math_annotator.py](src/helm/benchmark/annotation/omni_math_annotator.py)
- [src/helm/benchmark/annotation/wildbench_annotator.py](src/helm/benchmark/annotation/wildbench_annotator.py)
- [src/helm/benchmark/metrics/basic_metrics.py](src/helm/benchmark/metrics/basic_metrics.py)
- [src/helm/benchmark/metrics/gpqa_chain_of_thought_metric.py](src/helm/benchmark/metrics/gpqa_chain_of_thought_metric.py)
- [src/helm/benchmark/metrics/ifeval_metrics.py](src/helm/benchmark/metrics/ifeval_metrics.py)
- [src/helm/benchmark/metrics/metric.py](src/helm/benchmark/metrics/metric.py)
- [src/helm/benchmark/metrics/omni_math_metrics.py](src/helm/benchmark/metrics/omni_math_metrics.py)
- [src/helm/benchmark/metrics/wildbench_metrics.py](src/helm/benchmark/metrics/wildbench_metrics.py)
- [src/helm/benchmark/presentation/schema.py](src/helm/benchmark/presentation/schema.py)
- [src/helm/benchmark/presentation/summarize.py](src/helm/benchmark/presentation/summarize.py)
- [src/helm/benchmark/presentation/table.py](src/helm/benchmark/presentation/table.py)
- [src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py](src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/covost2_scenario.py](src/helm/benchmark/scenarios/audio_language/covost2_scenario.py)
- [src/helm/benchmark/scenarios/koala_scenario.py](src/helm/benchmark/scenarios/koala_scenario.py)
- [src/helm/benchmark/scenarios/lm_entry_scenario.py](src/helm/benchmark/scenarios/lm_entry_scenario.py)
- [src/helm/benchmark/scenarios/open_assistant_scenario.py](src/helm/benchmark/scenarios/open_assistant_scenario.py)
- [src/helm/benchmark/scenarios/raft_scenario.py](src/helm/benchmark/scenarios/raft_scenario.py)
- [src/helm/benchmark/scenarios/scenario.py](src/helm/benchmark/scenarios/scenario.py)
- [src/helm/benchmark/scenarios/verifiability_judgment_scenario.py](src/helm/benchmark/scenarios/verifiability_judgment_scenario.py)
- [src/helm/benchmark/scenarios/vicuna_scenario.py](src/helm/benchmark/scenarios/vicuna_scenario.py)

</details>



This document covers HELM's scenario and metrics system, which forms the core evaluation framework for language model benchmarking. Scenarios define evaluation tasks by generating test instances, while metrics define how to evaluate model performance on those instances. Together, they enable systematic evaluation across diverse domains and capabilities.

For information about the overall execution pipeline, see [Core Evaluation Pipeline](#2.1). For details about model integration and configuration, see [Model Integration and Configuration](#2.2).

## Core Concepts and Data Structures

The scenario and metrics system is built around several key data structures that represent evaluation tasks, test instances, and performance measurements.

### Fundamental Data Types

The system defines a hierarchy of data structures to represent evaluation scenarios:

```mermaid
graph TB
    Scenario["Scenario<br/>(Abstract Base Class)"]
    Instance["Instance<br/>(Test Case)"]
    Input["Input<br/>(Question/Prompt)"]
    Output["Output<br/>(Expected Response)"]
    Reference["Reference<br/>(Answer Option)"]
    
    Scenario -->|"generates"| Instance
    Instance -->|"contains"| Input
    Instance -->|"contains"| Reference
    Reference -->|"contains"| Output
    
    ScenarioSpec["ScenarioSpec<br/>(Configuration)"]
    ScenarioMetadata["ScenarioMetadata<br/>(Display Info)"]
    
    ScenarioSpec -->|"creates"| Scenario
    Scenario -->|"provides"| ScenarioMetadata
```

Sources: [src/helm/benchmark/scenarios/scenario.py:59-303]()

An `Instance` represents a single evaluation example, containing an `Input` (the prompt or question) and one or more `Reference` objects (possible correct answers). Each `Reference` contains an `Output` and associated tags indicating properties like correctness.

### Metric Data Structures

The metrics system uses corresponding structures to represent evaluation results:

```mermaid
graph TB
    Metric["Metric<br/>(Abstract Base Class)"]
    MetricResult["MetricResult<br/>(Evaluation Output)"]
    Stat["Stat<br/>(Single Measurement)"]
    MetricName["MetricName<br/>(Identifier)"]
    
    MetricSpec["MetricSpec<br/>(Configuration)"]
    MetricMetadata["MetricMetadata<br/>(Display Info)"]
    
    Metric -->|"produces"| MetricResult
    MetricResult -->|"contains"| Stat
    Stat -->|"identified by"| MetricName
    
    MetricSpec -->|"creates"| Metric
    Metric -->|"provides"| MetricMetadata
```

Sources: [src/helm/benchmark/metrics/metric.py:23-350]()

A `Stat` represents a single measurement (like accuracy or latency) identified by a `MetricName`. `MetricResult` aggregates multiple statistics from evaluating instances.

## Scenario System

Scenarios define evaluation tasks by implementing the abstract `Scenario` class and generating test instances.

### Scenario Implementation Pattern

All scenarios follow a consistent implementation pattern:

```mermaid
graph LR
    subgraph "Scenario Lifecycle"
        ScenarioSpec["`ScenarioSpec`<br/>(YAML config)"]
        create_scenario["`create_scenario()`<br/>factory function"]
        Scenario["`Scenario`<br/>instance"]
        get_instances["`get_instances()`<br/>method"]
        Instance["`List[Instance]`<br/>test cases"]
    end
    
    ScenarioSpec --> create_scenario
    create_scenario --> Scenario
    Scenario --> get_instances
    get_instances --> Instance
```

Sources: [src/helm/benchmark/scenarios/scenario.py:289-296]()

### Example Scenario Implementations

The codebase includes numerous scenario implementations for different evaluation domains:

- **RAFTScenario**: Real-world text classification tasks [src/helm/benchmark/scenarios/raft_scenario.py:58-162]()
- **VicunaScenario**: Instruction-following evaluation [src/helm/benchmark/scenarios/vicuna_scenario.py:10-69]()
- **AnthropicHHRLHFScenario**: Helpfulness and harmlessness evaluation [src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py:9-112]()

### Instance Generation Process

Each scenario downloads or loads raw data and converts it into standardized `Instance` objects:

```mermaid
sequenceDiagram
    participant Config as "ScenarioSpec"
    participant Scenario as "Scenario Instance"
    participant RawData as "Raw Dataset"
    participant Instances as "List[Instance]"
    
    Config->>Scenario: create_scenario()
    Scenario->>RawData: Download/load data
    RawData->>Scenario: Raw examples
    Scenario->>Instances: Convert to Instance objects
    Instances->>Scenario: Standardized test cases
```

Sources: [src/helm/benchmark/scenarios/raft_scenario.py:112-148]()

## Metrics System

Metrics evaluate model performance on scenario instances by implementing the abstract `Metric` class.

### Metric Evaluation Flow

The metric evaluation process operates on instances and their corresponding model responses:

```mermaid
graph TB
    subgraph "Metric Evaluation Pipeline"
        RequestState["`RequestState`<br/>(Instance + Model Response)"]
        evaluate_generation["`evaluate_generation()`<br/>method"]
        Stats["`List[Stat]`<br/>(Measurements)"]
        derive_stats["`derive_stats()`<br/>method"]
        DerivedStats["`List[Stat]`<br/>(Computed Metrics)"]
    end
    
    RequestState --> evaluate_generation
    evaluate_generation --> Stats
    Stats --> derive_stats
    derive_stats --> DerivedStats
```

Sources: [src/helm/benchmark/metrics/metric.py:134-251]()

### Basic Metrics Implementation

The `BasicGenerationMetric` provides fundamental evaluation capabilities:

```mermaid
graph LR
    subgraph "BasicGenerationMetric Components"
        EfficiencyMetric["`EfficiencyMetric`<br/>(Cost, Latency)"]
        ReferenceMetrics["`ReferenceMetrics`<br/>(Accuracy, F1)"]
        LanguageModeling["`LanguageModeling`<br/>(Perplexity, Logprob)"]
        CalibrationMetrics["`CalibrationMetrics`<br/>(ECE, Confidence)"]
    end
    
    BasicGenerationMetric --> EfficiencyMetric
    BasicGenerationMetric --> ReferenceMetrics
    BasicGenerationMetric --> LanguageModeling
    BasicGenerationMetric --> CalibrationMetrics
```

Sources: [src/helm/benchmark/metrics/basic_metrics.py:183-236]()

### Specialized Metrics

Domain-specific metrics extend the base system for particular evaluation needs:

- **WildBenchScoreMetric**: LLM-as-judge scoring [src/helm/benchmark/metrics/wildbench_metrics.py:11-54]()
- **OmniMATHMetric**: Mathematical reasoning evaluation [src/helm/benchmark/metrics/omni_math_metrics.py:11-44]()
- **IFEvalMetric**: Instruction-following assessment [src/helm/benchmark/metrics/ifeval_metrics.py:14-67]()

## Integration and Evaluation Flow

Scenarios and metrics integrate through the broader HELM evaluation pipeline, coordinated by the `Runner` class.

### End-to-End Evaluation Process

```mermaid
sequenceDiagram
    participant Runner as "Runner"
    participant Scenario as "Scenario"
    participant AdapterSpec as "AdapterSpec"
    participant ModelClient as "Model Client"
    participant Metric as "Metric"
    participant Results as "Results"
    
    Runner->>Scenario: get_instances()
    Scenario->>Runner: List[Instance]
    Runner->>AdapterSpec: Create requests
    AdapterSpec->>ModelClient: Execute requests
    ModelClient->>Runner: RequestStates
    Runner->>Metric: evaluate()
    Metric->>Results: MetricResult
```

Sources: [src/helm/benchmark/presentation/summarize.py:391-404]()

### Request State Processing

The `RequestState` class bridges scenario instances and metric evaluation by containing both the original instance and the model's response:

```mermaid
graph LR
    subgraph "RequestState Structure"
        Instance["`Instance`<br/>(Test Case)"]
        Request["`Request`<br/>(Model Query)"]
        RequestResult["`RequestResult`<br/>(Model Response)"]
        Annotations["`Annotations`<br/>(Post-processing)"]
    end
    
    Instance --> RequestState
    Request --> RequestState
    RequestResult --> RequestState
    Annotations --> RequestState
```

Sources: [src/helm/benchmark/adaptation/request_state.py]()

## Schema and Presentation Layer

The schema system organizes scenarios and metrics for presentation in the web interface and leaderboards.

### Schema Configuration

Schema files define how scenarios and metrics are grouped and displayed:

```mermaid
graph TB
    subgraph "Schema Components"
        RunGroup["`RunGroup`<br/>(Scenario Grouping)"]
        MetricGroup["`MetricGroup`<br/>(Metric Grouping)"]
        Field["`Field`<br/>(Display Metadata)"]
        MetricNameMatcher["`MetricNameMatcher`<br/>(Metric Selection)"]
    end
    
    RunGroup -->|"contains"| MetricGroup
    MetricGroup -->|"contains"| MetricNameMatcher
    RunGroup -->|"extends"| Field
    MetricGroup -->|"extends"| Field
```

Sources: [src/helm/benchmark/presentation/schema.py:135-196]()

### Automatic Schema Generation

The system can automatically generate schema components from scenario and metric metadata:

- `auto_generate_scenario_run_groups()`: Creates run groups from scenario metadata [src/helm/benchmark/presentation/summarize.py:642-645]()
- `auto_generate_metric_groups()`: Creates metric groups from metric metadata [src/helm/benchmark/presentation/summarize.py:563-592]()

## Examples

### RAFT Scenario Implementation

The RAFT scenario demonstrates typical scenario implementation patterns:

```mermaid
graph LR
    subgraph "RAFT Scenario Flow"
        HuggingFace["`datasets.load_dataset()`<br/>Data Source"]
        ProcessData["`Process Examples`<br/>Field Ordering"]
        CreateInstances["`Create Instances`<br/>Text Classification"]
        References["`References`<br/>Class Labels"]
    end
    
    HuggingFace --> ProcessData
    ProcessData --> CreateInstances
    CreateInstances --> References
```

The RAFT scenario loads data from Hugging Face, applies field ordering from prompt construction settings, and creates classification instances with labeled references.

Sources: [src/helm/benchmark/scenarios/raft_scenario.py:112-148]()

### WildBench Metrics Integration

WildBench demonstrates the integration of scenarios with specialized LLM-as-judge metrics:

```mermaid
graph TB
    subgraph "WildBench Evaluation"
        Scenario["`WildBench Scenario`<br/>Conversational Tasks"]
        Annotator["`WildBenchAnnotator`<br/>LLM Judge"]
        Metric["`WildBenchScoreMetric`<br/>Score Aggregation"]
        Results["`Numerical Scores`<br/>0-10 Scale"]
    end
    
    Scenario --> Annotator
    Annotator --> Metric
    Metric --> Results
```

The WildBench system uses multiple LLM judges (GPT-4o, Claude, Llama) to score responses, then aggregates these scores into final metrics.

Sources: [src/helm/benchmark/annotation/wildbench_annotator.py:14-119](), [src/helm/benchmark/metrics/wildbench_metrics.py:11-54]()

---

# Page: Results Processing and Summarization

# Results Processing and Summarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helm/benchmark/annotation/omni_math/gpt_evaluation_zero_shot_template.txt](src/helm/benchmark/annotation/omni_math/gpt_evaluation_zero_shot_template.txt)
- [src/helm/benchmark/annotation/omni_math_annotator.py](src/helm/benchmark/annotation/omni_math_annotator.py)
- [src/helm/benchmark/annotation/wildbench_annotator.py](src/helm/benchmark/annotation/wildbench_annotator.py)
- [src/helm/benchmark/metrics/basic_metrics.py](src/helm/benchmark/metrics/basic_metrics.py)
- [src/helm/benchmark/metrics/gpqa_chain_of_thought_metric.py](src/helm/benchmark/metrics/gpqa_chain_of_thought_metric.py)
- [src/helm/benchmark/metrics/ifeval_metrics.py](src/helm/benchmark/metrics/ifeval_metrics.py)
- [src/helm/benchmark/metrics/metric.py](src/helm/benchmark/metrics/metric.py)
- [src/helm/benchmark/metrics/omni_math_metrics.py](src/helm/benchmark/metrics/omni_math_metrics.py)
- [src/helm/benchmark/metrics/wildbench_metrics.py](src/helm/benchmark/metrics/wildbench_metrics.py)
- [src/helm/benchmark/presentation/schema.py](src/helm/benchmark/presentation/schema.py)
- [src/helm/benchmark/presentation/summarize.py](src/helm/benchmark/presentation/summarize.py)
- [src/helm/benchmark/presentation/table.py](src/helm/benchmark/presentation/table.py)
- [src/helm/benchmark/scenarios/scenario.py](src/helm/benchmark/scenarios/scenario.py)

</details>



This document covers HELM's results processing and summarization system, which transforms raw benchmark execution results into organized summaries, tables, and JSON files for frontend presentation. The system is primarily implemented in the `helm-summarize` command and handles metric aggregation, table generation, and data formatting for web interfaces.

For information about the core evaluation pipeline that generates these results, see [Core Evaluation Pipeline](#2.1). For details about the web interface that consumes these summaries, see [Web Interface and Frontend](#2.5).

## System Architecture

The results processing system centers around the `Summarizer` class, which orchestrates the transformation of raw benchmark results into presentation-ready formats. The system reads run directories, processes statistics, and generates various output formats including JSON files, tables, and executive summaries.

```mermaid
graph TB
    subgraph "Input Sources"
        RD["Run Directories<br/>{suite}/run_*"]
        RS["Run Specs<br/>run_spec.json"]
        ST["Statistics<br/>stats.json"]
        SC["Schema Files<br/>*.yaml"]
    end
    
    subgraph "Summarizer Core"
        SUM["Summarizer<br/>summarize.py"]
        RR["read_runs()"]
        GR["group_runs()"]
        CIT["create_index_tables()"]
        WS["write_schema()"]
    end
    
    subgraph "Processing Components"
        MA["Metric Aggregation<br/>get_unique_stat_by_matcher()"]
        TC["Table Creation<br/>create_cell()"]
        WR["Win Rate Computation<br/>compute_aggregate_row_win_rates()"]
        SC_GEN["Schema Generation<br/>auto_generate_*()"]
    end
    
    subgraph "Output Generation"
        JSON["JSON Files<br/>summary.json, runs.json"]
        TABLES["Table Files<br/>LaTeX, HTML"]
        SCHEMA["schema.json"]
        COST["costs.json"]
        EXEC["Executive Summary"]
    end
    
    RD --> RR
    RS --> RR
    ST --> RR
    SC --> SUM
    
    RR --> GR
    GR --> CIT
    GR --> MA
    MA --> TC
    TC --> WR
    SUM --> SC_GEN
    SC_GEN --> WS
    
    CIT --> TABLES
    MA --> JSON
    WS --> SCHEMA
    SUM --> COST
    SUM --> EXEC
    
    style SUM fill:#ffeeee,stroke:#333,stroke-width:3px
    style MA fill:#eeffee,stroke:#333,stroke-width:2px
    style TC fill:#eeffee,stroke:#333,stroke-width:2px
```

**Sources:** [src/helm/benchmark/presentation/summarize.py:313-388](), [src/helm/benchmark/presentation/summarize.py:676-685]()

## Core Components

### Summarizer Class

The `Summarizer` class serves as the main orchestrator for results processing. It manages the entire pipeline from reading raw results to generating final outputs.

```mermaid
graph LR
    subgraph "Summarizer Initialization"
        INIT["__init__()"]
        SUITE["suite parameter"]
        RELEASE["release parameter"]
        SCHEMA["schema_path"]
        OUTPUT["output_path"]
    end
    
    subgraph "Data Structures"
        RUNS["self.runs: List[Run]"]
        GROUPS["self.group_adapter_to_runs"]
        SCENARIO_GROUPS["self.group_scenario_adapter_to_runs"]
        SCHEMA_OBJ["self.schema: Schema"]
    end
    
    subgraph "Key Methods"
        READ["read_runs()"]
        GROUP["group_runs()"]
        FILTER["filter_runs_by_visibility()"]
        CREATE["create_index_tables()"]
        WRITE["write_*() methods"]
    end
    
    INIT --> RUNS
    SUITE --> INIT
    RELEASE --> INIT
    SCHEMA --> SCHEMA_OBJ
    OUTPUT --> INIT
    
    RUNS --> READ
    READ --> GROUP
    GROUP --> GROUPS
    GROUP --> SCENARIO_GROUPS
    GROUPS --> FILTER
    FILTER --> CREATE
    CREATE --> WRITE
```

**Sources:** [src/helm/benchmark/presentation/summarize.py:348-388](), [src/helm/benchmark/presentation/summarize.py:434-462]()

### Run Processing and Grouping

The system processes individual runs and groups them by scenarios and adapter specifications for aggregation.

| Component | Purpose | Key Data Structure |
|-----------|---------|-------------------|
| `Run` | Represents a single benchmark run | `run_path`, `run_spec`, `stats` |
| `group_adapter_to_runs` | Groups runs by adapter specs | `Dict[str, Dict[AdapterSpec, List[Run]]]` |
| `group_scenario_adapter_to_runs` | Groups by scenario and adapter | `Dict[str, Dict[ScenarioSpec, Dict[AdapterSpec, List[Run]]]]` |

**Sources:** [src/helm/benchmark/presentation/summarize.py:92-104](), [src/helm/benchmark/presentation/summarize.py:463-474]()

### Metric Aggregation System

The metric aggregation system processes statistics from individual runs and computes aggregate values using various strategies.

```mermaid
graph TD
    subgraph "Metric Matching"
        MATCHER["MetricNameMatcher<br/>schema.py"]
        UNIQUE["get_unique_stat_by_matcher()"]
        STATS["List[Stat] from runs"]
    end
    
    subgraph "Aggregation Strategies"
        WIN_RATE["WIN_RATE<br/>compute_aggregate_row_win_rates()"]
        MEAN["MEAN<br/>compute_aggregate_row_means()"]
        BOTH["ALL_AGGREGATION_STRATEGIES"]
    end
    
    subgraph "Cell Creation"
        CREATE_CELL["create_cell()"]
        CELL["Cell object"]
        TABLE["Table with aggregated values"]
    end
    
    MATCHER --> UNIQUE
    STATS --> UNIQUE
    UNIQUE --> WIN_RATE
    UNIQUE --> MEAN
    WIN_RATE --> CREATE_CELL
    MEAN --> CREATE_CELL
    CREATE_CELL --> CELL
    CELL --> TABLE
    
    WIN_RATE -.-> BOTH
    MEAN -.-> BOTH
```

**Sources:** [src/helm/benchmark/presentation/summarize.py:106-131](), [src/helm/benchmark/presentation/summarize.py:223-267](), [src/helm/benchmark/presentation/summarize.py:305-311]()

## Data Flow and Processing Pipeline

The data flow shows how raw benchmark results are transformed into presentation-ready formats through multiple processing stages.

```mermaid
flowchart TD
    subgraph "Raw Data"
        RUN_DIRS["Run Directories<br/>benchmark_output/runs/{suite}"]
        RUN_SPEC["run_spec.json"]
        STATS_JSON["stats.json"]
    end
    
    subgraph "Loading Phase"
        READ_RUN["read_run()<br/>Load Run objects"]
        READ_RUNS["read_runs_for_suite()<br/>Process all runs"]
    end
    
    subgraph "Grouping Phase"
        GROUP_RUNS["group_runs()<br/>Organize by scenario/adapter"]
        FILTER_VIS["filter_runs_by_visibility()<br/>Apply visibility rules"]
    end
    
    subgraph "Aggregation Phase"
        GET_STATS["get_unique_stat_by_matcher()<br/>Extract relevant metrics"]
        COMPUTE_AGG["compute_aggregate_*()<br/>Calculate win rates, means"]
        CREATE_CELLS["create_cell()<br/>Generate table cells"]
    end
    
    subgraph "Output Generation"
        INDEX_TABLES["create_index_tables()<br/>Summary tables"]
        WRITE_JSON["write_*()<br/>JSON outputs"]
        WRITE_SCHEMA["write_schema()<br/>Frontend schema"]
        EXEC_SUMMARY["write_executive_summary()<br/>High-level summary"]
    end
    
    RUN_DIRS --> READ_RUNS
    RUN_SPEC --> READ_RUN
    STATS_JSON --> READ_RUN
    READ_RUN --> READ_RUNS
    READ_RUNS --> GROUP_RUNS
    GROUP_RUNS --> FILTER_VIS
    FILTER_VIS --> GET_STATS
    GET_STATS --> COMPUTE_AGG
    COMPUTE_AGG --> CREATE_CELLS
    CREATE_CELLS --> INDEX_TABLES
    INDEX_TABLES --> WRITE_JSON
    GET_STATS --> WRITE_SCHEMA
    READ_RUNS --> EXEC_SUMMARY
```

**Sources:** [src/helm/benchmark/presentation/summarize.py:391-404](), [src/helm/benchmark/presentation/summarize.py:434-462](), [src/helm/benchmark/presentation/summarize.py:776-846]()

## Schema Generation and Management

The system automatically generates schema information that describes the structure and metadata of benchmarks, metrics, and models for frontend consumption.

```mermaid
graph TB
    subgraph "Schema Components"
        METRICS["Metrics<br/>auto_generate_metric_fields()"]
        METRIC_GROUPS["Metric Groups<br/>auto_generate_metric_groups()"]
        SCENARIOS["Scenarios<br/>auto_generate_scenario_run_groups()"]
        MODELS["Models<br/>get_model_field_dicts()"]
    end
    
    subgraph "Metadata Sources"
        METRIC_META["MetricMetadata<br/>from metric implementations"]
        SCENARIO_META["ScenarioMetadata<br/>from scenario implementations"]
        MODEL_META["ModelMetadata<br/>from model registry"]
    end
    
    subgraph "Auto-Generation"
        FIX_SCHEMA["fix_up_schema()"]
        AUTO_ALL["auto_generate_all_scenarios_run_group()"]
        WRITE_OUT["write_schema()"]
    end
    
    METRIC_META --> METRICS
    SCENARIO_META --> SCENARIOS
    MODEL_META --> MODELS
    
    METRICS --> METRIC_GROUPS
    SCENARIOS --> AUTO_ALL
    
    METRICS --> FIX_SCHEMA
    METRIC_GROUPS --> FIX_SCHEMA
    SCENARIOS --> FIX_SCHEMA
    AUTO_ALL --> FIX_SCHEMA
    
    FIX_SCHEMA --> WRITE_OUT
    MODELS --> WRITE_OUT
```

**Sources:** [src/helm/benchmark/presentation/summarize.py:560-593](), [src/helm/benchmark/presentation/summarize.py:642-664](), [src/helm/benchmark/presentation/summarize.py:647-674]()

## Output Formats and Files

The summarization system generates multiple output formats to support different consumption patterns:

### JSON Outputs

| File | Purpose | Key Data |
|------|---------|----------|
| `summary.json` | Executive summary | Release info, date, high-level stats |
| `runs.json` | Complete run data | All runs with specs and statistics |
| `run_specs.json` | Run specifications | Configuration for each benchmark run |
| `schema.json` | Frontend schema | Metrics, models, groups metadata |
| `costs.json` | Cost reporting | Token usage and resource consumption |

### Table Generation

The system creates both index tables for navigation and detailed result tables:

```mermaid
graph LR
    subgraph "Table Types"
        INDEX["Index Tables<br/>create_index_tables()"]
        DETAILED["Detailed Tables<br/>create_table()"]
        LATEX["LaTeX Output<br/>table_to_latex()"]
    end
    
    subgraph "Table Components"
        HEADER["HeaderCell<br/>Column metadata"]
        CELL["Cell<br/>Values with formatting"]
        ROWS["Table rows<br/>Model results"]
    end
    
    subgraph "Aggregation"
        WIN_RATES["Win rates<br/>Cross-model comparison"]
        MEANS["Mean values<br/>Average performance"]
        LINKS["Hyperlinks<br/>Navigation to details"]
    end
    
    INDEX --> HEADER
    DETAILED --> HEADER
    HEADER --> CELL
    CELL --> ROWS
    
    WIN_RATES --> CELL
    MEANS --> CELL
    LINKS --> CELL
    
    ROWS --> LATEX
```

**Sources:** [src/helm/benchmark/presentation/summarize.py:776-846](), [src/helm/benchmark/presentation/table.py:48-62](), [src/helm/benchmark/presentation/table.py:63-85]()

### Cost Reporting

The system tracks and aggregates resource usage across all benchmark runs:

```python
COST_REPORT_FIELDS = [
    "num_prompt_tokens",
    "num_completion_tokens", 
    "num_completions",
    "num_requests"
]
```

Cost data is aggregated by model deployment and includes total token counts for billing and resource analysis.

**Sources:** [src/helm/benchmark/presentation/summarize.py:316-317](), [src/helm/benchmark/presentation/summarize.py:722-741]()

## Metric Processing and Aggregation

The system handles complex metric aggregation scenarios including handling missing data, different metric types, and statistical computations.

### Handling Missing Metrics

The system includes fallback logic for metric matching, particularly for scenarios where expected metrics might not be available:

```python
# HACK: if we are looking for `quasi_exact_match` and it's not there, 
# try `exact_match` instead
if matcher.name == "quasi_exact_match":
    hwarn("No quasi_exact_match metric found, looking for exact_match instead")
    matcher = replace(matcher, name="exact_match")
```

**Sources:** [src/helm/benchmark/presentation/summarize.py:110-120]()

### Model-Specific Metric Filtering

Certain model-metric combinations are filtered out due to known issues:

```python
LOGPROBS_ISSUE_MODELS = {
    "anthropic/stanford-online-all-v4-s3",
    "meta/llama-7b", "meta/llama-13b", # Together API issues
    # ... more models
}

LOGPROBS_ISSUE_METRICS = {
    "NDCG@10", "RR@10", # MSMARCO metrics  
    "ece_1_bin", "ece_10_bin", # Calibration metrics
    # ... more metrics
}
```

**Sources:** [src/helm/benchmark/presentation/summarize.py:318-346]()

This comprehensive results processing and summarization system transforms raw benchmark execution data into organized, presentation-ready formats that power HELM's web interface and enable detailed analysis of model performance across diverse evaluation scenarios.

---

# Page: Web Interface and Frontend

# Web Interface and Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reproducing_leaderboards.md](docs/reproducing_leaderboards.md)
- [helm-frontend/src/assets/audio/audio-table.png](helm-frontend/src/assets/audio/audio-table.png)
- [helm-frontend/src/assets/medhelm/medhelm-overview.png](helm-frontend/src/assets/medhelm/medhelm-overview.png)
- [helm-frontend/src/assets/medhelm/medhelm-v1-overview.png](helm-frontend/src/assets/medhelm/medhelm-v1-overview.png)
- [helm-frontend/src/components/Landing/AudioLanding.tsx](helm-frontend/src/components/Landing/AudioLanding.tsx)
- [helm-frontend/src/components/Landing/MedHELMLanding.tsx](helm-frontend/src/components/Landing/MedHELMLanding.tsx)
- [helm-frontend/src/components/Landing/MedHELMV1Landing.tsx](helm-frontend/src/components/Landing/MedHELMV1Landing.tsx)
- [helm-frontend/src/components/Landing/ViLLMLanding.tsx](helm-frontend/src/components/Landing/ViLLMLanding.tsx)
- [helm-frontend/src/routes/Home.tsx](helm-frontend/src/routes/Home.tsx)
- [helm-frontend/vite.config.ts](helm-frontend/vite.config.ts)
- [src/helm/benchmark/presentation/run_entries_safety.conf](src/helm/benchmark/presentation/run_entries_safety.conf)
- [src/helm/benchmark/presentation/run_entries_safety_palmyra_x5.conf](src/helm/benchmark/presentation/run_entries_safety_palmyra_x5.conf)
- [src/helm/benchmark/presentation/run_entries_safety_reasoning.conf](src/helm/benchmark/presentation/run_entries_safety_reasoning.conf)
- [src/helm/benchmark/server.py](src/helm/benchmark/server.py)
- [src/helm/benchmark/static_build/assets/index-671a5e06.js](src/helm/benchmark/static_build/assets/index-671a5e06.js)
- [src/helm/benchmark/static_build/assets/index-9352595e.css](src/helm/benchmark/static_build/assets/index-9352595e.css)
- [src/helm/benchmark/static_build/assets/medhelm-overview-eac29843.png](src/helm/benchmark/static_build/assets/medhelm-overview-eac29843.png)
- [src/helm/benchmark/static_build/assets/medhelm-v1-overview-3ddfcd65.png](src/helm/benchmark/static_build/assets/medhelm-v1-overview-3ddfcd65.png)
- [src/helm/benchmark/static_build/assets/tremor-38a10867.js](src/helm/benchmark/static_build/assets/tremor-38a10867.js)
- [src/helm/benchmark/static_build/index.html](src/helm/benchmark/static_build/index.html)

</details>



This document covers HELM's web interface architecture, including the React frontend application, the Python backend server that serves it, and the build system that packages everything together. For information about the data processing that generates the results displayed in the web interface, see [Results Processing and Summarization](#2.4).

The web interface provides an interactive way to explore HELM benchmark results through various project-specific landing pages and leaderboards. It consists of a React single-page application built with Vite and served by a Python Bottle server.

## Architecture Overview

HELM's web interface follows a client-server architecture where a React frontend communicates with a Python backend that serves both static assets and benchmark data.

### High-Level System Components

```mermaid
graph TB
    subgraph "Frontend Build System"
        Vite["Vite Build Tool<br/>helm-frontend/vite.config.ts"]
        ReactApp["React SPA<br/>helm-frontend/src/"]
        StaticBuild["Static Build Output<br/>src/helm/benchmark/static_build/"]
    end
    
    subgraph "Backend Server"
        BottleServer["Bottle HTTP Server<br/>server.py"]
        ConfigJS["Dynamic Config<br/>/config.js endpoint"]
        StaticFiles["Static File Serving<br/>/benchmark_output"]
    end
    
    subgraph "Data Sources"
        BenchmarkOutput["Benchmark Results<br/>benchmark_output/"]
        SchemaFiles["Schema Files<br/>schema.json"]
        SuiteData["Suite Data<br/>runs/*/"]
    end
    
    ReactApp -->|"npm run build"| Vite
    Vite --> StaticBuild
    StaticBuild --> BottleServer
    BenchmarkOutput --> BottleServer
    SchemaFiles --> BottleServer
    SuiteData --> BottleServer
    
    BottleServer -->|"Serves"| ReactApp
    ConfigJS -->|"Runtime Config"| ReactApp
```

Sources: [src/helm/benchmark/server.py:1-165](), [helm-frontend/vite.config.ts:1-51](), [src/helm/benchmark/static_build/index.html:1-21]()

## React Frontend Application

The frontend is a TypeScript React application that uses a project-based routing system to display different benchmark interfaces.

### Frontend Entry Point and Routing

```mermaid
graph TB
    IndexHTML["index.html<br/>Static entry point"]
    ConfigJS["config.js<br/>Runtime configuration"]
    ReactRoot["React App Root<br/>src/main.tsx"]
    HomeRoute["Home Component<br/>src/routes/Home.tsx"]
    
    subgraph "Landing Pages"
        LiteLanding["LiteLanding"]
        MedHELMLanding["MedHELMLanding"] 
        VHELMLanding["VHELMLanding"]
        SafetyLanding["SafetyLanding"]
        AudioLanding["AudioLanding"]
        OtherLandings["15+ Other Landing Pages"]
    end
    
    IndexHTML -->|"Loads"| ConfigJS
    IndexHTML -->|"Mounts"| ReactRoot
    ReactRoot --> HomeRoute
    HomeRoute -->|"window.PROJECT_ID === 'lite'"| LiteLanding
    HomeRoute -->|"window.PROJECT_ID === 'medhelm'"| MedHELMLanding
    HomeRoute -->|"window.PROJECT_ID === 'vhelm'"| VHELMLanding
    HomeRoute -->|"window.PROJECT_ID === 'safety'"| SafetyLanding
    HomeRoute -->|"window.PROJECT_ID === 'audio'"| AudioLanding
    HomeRoute --> OtherLandings
```

The `Home` component in [helm-frontend/src/routes/Home.tsx:29-88]() uses a series of conditional statements to determine which landing page to render based on the `window.PROJECT_ID` global variable:

| PROJECT_ID | Landing Component | Purpose |
|------------|-------------------|---------|
| `lite` | `LiteLanding` | HELM Lite benchmark |
| `medhelm` | `MedHELMLanding` | Medical domain benchmarks |
| `vhelm` | `VHELMLanding` | Vision-language model evaluation |
| `safety` | `SafetyLanding` | Safety evaluation benchmarks |
| `audio` | `AudioLanding` | Audio-language model evaluation |

Sources: [helm-frontend/src/routes/Home.tsx:29-88](), [src/helm/benchmark/static_build/index.html:7-10]()

### Build System and Configuration

The frontend uses Vite as its build tool with custom middleware for development:

```mermaid
graph LR
    subgraph "Development Server"
        ViteDevServer["Vite Dev Server<br/>vite.config.ts"]
        BenchmarkMiddleware["ServeBenchmarkOutputPlugin<br/>Serves /benchmark_output"]
        CacheMiddleware["Cache Output Middleware<br/>Serves /cache/output"]
    end
    
    subgraph "Build Output"
        StaticAssets["Static Assets<br/>src/helm/benchmark/static_build/"]
        IndexJS["index-671a5e06.js"]
        IndexCSS["index-9352595e.css"]
        TremorJS["tremor-38a10867.js"]
    end
    
    ViteDevServer --> BenchmarkMiddleware
    ViteDevServer --> CacheMiddleware
    ViteDevServer -->|"Build"| StaticAssets
    StaticAssets --> IndexJS
    StaticAssets --> IndexCSS
    StaticAssets --> TremorJS
```

The Vite configuration in [helm-frontend/vite.config.ts:7-21]() includes a custom plugin `ServeBenchmarkOutputPlugin` that serves benchmark data during development by proxying requests to local filesystem paths.

Sources: [helm-frontend/vite.config.ts:7-51](), [src/helm/benchmark/static_build/index.html:10-14]()

## Backend Server Architecture

The backend server is implemented using the Bottle Python web framework and serves both the React application and benchmark data.

### Server Endpoints and Routing

```mermaid
graph TB
    subgraph "Bottle Application Routes"
        ConfigRoute["/config.js<br/>serve_config()"]
        SchemaRoute["/benchmark_output/.../schema.json<br/>server_schema()"]
        BenchmarkRoute["/benchmark_output/&lt;filename:path&gt;<br/>serve_benchmark_output()"]
        CacheRoute["/cache/output/&lt;filename:path&gt;<br/>serve_cache_output()"]
        StaticRoute["/{filename:path}<br/>serve_static()"]
    end
    
    subgraph "Configuration Management"
        AppConfig["app.config<br/>Runtime configuration"]
        OutputPath["helm.outputpath"]
        StaticPath["helm.staticpath"]
        Suite["helm.suite"]
        Release["helm.release"]
        Project["helm.project"]
    end
    
    ConfigRoute --> AppConfig
    SchemaRoute --> OutputPath
    BenchmarkRoute --> OutputPath
    CacheRoute --> AppConfig
    StaticRoute --> StaticPath
    
    AppConfig --> OutputPath
    AppConfig --> StaticPath
    AppConfig --> Suite
    AppConfig --> Release
    AppConfig --> Project
```

The server implements five main route handlers:

1. **`serve_config()`** [src/helm/benchmark/server.py:22-36]() - Generates JavaScript configuration consumed by the frontend
2. **`server_schema()`** [src/helm/benchmark/server.py:50-65]() - Serves schema files with backwards compatibility fallback
3. **`serve_benchmark_output()`** [src/helm/benchmark/server.py:68-73]() - Serves benchmark result files
4. **`serve_cache_output()`** [src/helm/benchmark/server.py:76-81]() - Serves cached output files
5. **`serve_static()`** [src/helm/benchmark/server.py:84-88]() - Serves the React application and static assets

Sources: [src/helm/benchmark/server.py:19-165]()

### Configuration and Data Flow

```mermaid
graph LR
    subgraph "Command Line Args"
        Port["--port"]
        OutputPath["--output-path"]
        Suite["--suite"]
        Release["--release"]
        Project["--project"]
    end
    
    subgraph "Server Configuration"
        AppConfig["app.config dictionary"]
        OutputURL["BENCHMARK_OUTPUT_BASE_URL"]
        StaticPath["Static file location"]
    end
    
    subgraph "Frontend Variables"
        WindowSuite["window.SUITE"]
        WindowRelease["window.RELEASE"]
        WindowProject["window.PROJECT_ID"]
        WindowOutputURL["window.BENCHMARK_OUTPUT_BASE_URL"]
    end
    
    Port --> AppConfig
    OutputPath --> AppConfig
    Suite --> AppConfig
    Release --> AppConfig
    Project --> AppConfig
    
    AppConfig --> OutputURL
    AppConfig --> StaticPath
    
    OutputURL --> WindowOutputURL
    Suite --> WindowSuite
    Release --> WindowRelease
    Project --> WindowProject
```

The server's main function [src/helm/benchmark/server.py:91-161]() processes command line arguments and configures the Bottle application. The configuration is exposed to the frontend through the `/config.js` endpoint, which generates JavaScript that sets global variables.

Sources: [src/helm/benchmark/server.py:91-165](), [src/helm/benchmark/server.py:22-36]()

## Landing Page System

HELM uses a modular landing page system where each project variant has its own specialized interface.

### Landing Page Architecture

```mermaid
graph TB
    subgraph "Common Components"
        MiniLeaderboard["MiniLeaderboard<br/>Compact results display"]
        LinkComponent["Link<br/>React Router navigation"]
    end
    
    subgraph "Domain-Specific Landing Pages"
        MedHELMLanding["MedHELMLanding.tsx<br/>Medical benchmarks"]
        VHELMLanding["VHELMLanding.tsx<br/>Vision-language models"]
        AudioLanding["AudioLanding.tsx<br/>Audio-language models"]
        SafetyLanding["SafetyLanding.tsx<br/>Safety evaluation"]
        ViLLMLanding["ViLLMLanding.tsx<br/>Vietnamese language"]
    end
    
    subgraph "Assets and Content"
        Images["Static images<br/>src/assets/*/"]
        PaperLinks["External paper links"]
        DocumentationLinks["Documentation links"]
    end
    
    MiniLeaderboard --> MedHELMLanding
    MiniLeaderboard --> VHELMLanding
    MiniLeaderboard --> AudioLanding
    LinkComponent --> MedHELMLanding
    LinkComponent --> VHELMLanding
    LinkComponent --> AudioLanding
    
    Images --> MedHELMLanding
    Images --> AudioLanding
    PaperLinks --> MedHELMLanding
    PaperLinks --> AudioLanding
    DocumentationLinks --> MedHELMLanding
```

Each landing page follows a consistent structure:
- **Header section** with project title and description
- **Content area** with project-specific information and images
- **MiniLeaderboard component** showing preview results
- **Action buttons** linking to full leaderboard, papers, and documentation

Sources: [helm-frontend/src/components/Landing/MedHELMLanding.tsx:1-84](), [helm-frontend/src/components/Landing/AudioLanding.tsx:1-86](), [helm-frontend/src/components/Landing/ViLLMLanding.tsx:1-242]()

### MiniLeaderboard Component

The `MiniLeaderboard` component provides a compact preview of benchmark results across landing pages:

```mermaid
graph LR
    subgraph "MiniLeaderboard Component"
        DataFetch["Data Fetching<br/>Benchmark results API"]
        TableDisplay["Table Display<br/>Top performing models"]
        Navigation["See More Button<br/>Link to full leaderboard"]
    end
    
    subgraph "Integration Points"
        LandingPages["Landing Page Components"]
        FullLeaderboard["Full Leaderboard View<br/>/leaderboard route"]
        BenchmarkAPI["Benchmark Output API<br/>/benchmark_output"]
    end
    
    LandingPages --> DataFetch
    DataFetch --> BenchmarkAPI
    TableDisplay --> LandingPages
    Navigation --> FullLeaderboard
```

The component is embedded in landing pages like [helm-frontend/src/components/Landing/MedHELMLanding.tsx:71-78]() and provides a consistent interface for previewing results across different HELM variants.

Sources: [helm-frontend/src/components/Landing/MedHELMLanding.tsx:71-78](), [helm-frontend/src/components/Landing/AudioLanding.tsx:75-82]()

## Static Asset Management

The build system processes and optimizes frontend assets for production deployment.

### Asset Processing Pipeline

```mermaid
graph LR
    subgraph "Source Assets"
        TSXFiles["TypeScript React<br/>helm-frontend/src/"]
        CSSFiles["CSS Stylesheets<br/>Tailwind, custom styles"]
        ImageAssets["Image Assets<br/>src/assets/*/"]
        Dependencies["NPM Dependencies<br/>React, Tremor, Recharts"]
    end
    
    subgraph "Build Process"
        ViteBuild["Vite Build<br/>Bundling and optimization"]
        CodeSplitting["Code Splitting<br/>Manual chunks configuration"]
        AssetOptimization["Asset Optimization<br/>Minification, hashing"]
    end
    
    subgraph "Output"
        StaticBuild["src/helm/benchmark/static_build/"]
        IndexHTML["index.html"]
        JSBundles["JavaScript bundles<br/>index-*.js, react-*.js"]
        CSSBundles["CSS bundles<br/>index-*.css"]
    end
    
    TSXFiles --> ViteBuild
    CSSFiles --> ViteBuild
    ImageAssets --> ViteBuild
    Dependencies --> ViteBuild
    
    ViteBuild --> CodeSplitting
    ViteBuild --> AssetOptimization
    
    CodeSplitting --> StaticBuild
    AssetOptimization --> StaticBuild
    StaticBuild --> IndexHTML
    StaticBuild --> JSBundles
    StaticBuild --> CSSBundles
```

The Vite configuration includes manual chunking [helm-frontend/vite.config.ts:40-46]() to optimize bundle sizes:
- `react` chunk: Core React dependencies
- `tremor` chunk: Tremor UI components  
- `recharts` chunk: Chart visualization library

Sources: [helm-frontend/vite.config.ts:38-49](), [src/helm/benchmark/static_build/index.html:1-21](), [src/helm/benchmark/static_build/assets/index-671a5e06.js:1]()

---

# Page: Window Services

# Window Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helm/benchmark/window_services/default_window_service.py](src/helm/benchmark/window_services/default_window_service.py)
- [src/helm/benchmark/window_services/window_service_factory.py](src/helm/benchmark/window_services/window_service_factory.py)

</details>



## Purpose and Scope

Window Services in HELM manage model context windows, tokenization, and sequence length handling for language model evaluation. They provide a unified interface for determining how text inputs should be truncated, tokenized, and formatted to fit within model-specific constraints. This system abstracts the complexity of different tokenization schemes and context window limitations across various model providers.

For information about model integration and configuration, see [Model Integration and Configuration](#2.2). For details about the broader evaluation pipeline, see [Core Evaluation Pipeline](#2.1).

## Window Service Architecture

The Window Service system follows a factory pattern where different window service implementations can be dynamically created based on model deployment specifications. The system integrates closely with the model deployment registry and tokenizer configuration to provide model-specific text processing capabilities.

```mermaid
graph TB
    subgraph "Configuration Layer"
        MD["ModelDeployment"]
        WSS["WindowServiceSpec"]
        TC["TokenizerConfig"]
    end
    
    subgraph "Factory Layer"
        WSF["WindowServiceFactory"]
        OBJ["create_object()"]
        INJ["inject_object_spec_args()"]
    end
    
    subgraph "Service Layer"
        WS["WindowService"]
        DWS["DefaultWindowService"]
        LWS["LocalWindowService"]
        TS["TokenizerService"]
    end
    
    subgraph "Runtime Parameters"
        MSL["max_sequence_length"]
        MRL["max_request_length"]
        MSGTL["max_sequence_and_generated_tokens_length"]
        EOT["end_of_text_token"]
        PT["prefix_token"]
    end
    
    MD --> WSF
    WSS --> WSF
    TC --> WSF
    WSF --> INJ
    INJ --> OBJ
    OBJ --> WS
    DWS --> LWS
    WS --> DWS
    TS --> WSF
    
    MSL --> INJ
    MRL --> INJ
    MSGTL --> INJ
    EOT --> INJ
    PT --> INJ
```

Sources: [src/helm/benchmark/window_services/window_service_factory.py:1-62]()

## Factory Pattern and Service Creation

The `WindowServiceFactory` class provides the central mechanism for creating window service instances. The factory method `get_window_service` takes a model deployment name and tokenizer service, then constructs the appropriate window service based on the model's configuration.

```mermaid
sequenceDiagram
    participant Client
    participant WSF as "WindowServiceFactory"
    participant MDR as "get_model_deployment()"
    participant TCR as "get_tokenizer_config()"
    participant INJ as "inject_object_spec_args()"
    participant OBJ as "create_object()"
    participant WS as "WindowService"
    
    Client->>WSF: "get_window_service(model_name, tokenizer_service)"
    WSF->>MDR: "get_model_deployment(model_name)"
    MDR-->>WSF: "ModelDeployment"
    
    alt "model_deployment.tokenizer_name exists"
        WSF->>TCR: "get_tokenizer_config(tokenizer_name)"
        TCR-->>WSF: "TokenizerConfig"
    end
    
    WSF->>INJ: "inject_object_spec_args(window_service_spec, bindings)"
    INJ-->>WSF: "enriched WindowServiceSpec"
    WSF->>OBJ: "create_object(window_service_spec)"
    OBJ-->>WSF: "WindowService instance"
    WSF-->>Client: "WindowService"
```

The factory uses a fallback mechanism where if no specific `WindowServiceSpec` is provided in the model deployment, it defaults to the `DefaultWindowService`:

| Condition | Window Service Spec |
|-----------|-------------------|
| `model_deployment.window_service_spec` exists | Use specified window service |
| No window service spec provided | Default to `DefaultWindowService` |

Sources: [src/helm/benchmark/window_services/window_service_factory.py:17-26]()

## Configuration Parameters and Dependency Injection

The window service system uses dependency injection to provide runtime parameters to window service implementations. The factory extracts configuration from multiple sources and injects them as constructor arguments.

### Configuration Sources

```mermaid
graph LR
    subgraph "ModelDeployment Sources"
        MD_TN["tokenizer_name"]
        MD_MSL["max_sequence_length"]
        MD_MRL["max_request_length"]
        MD_MSGTL["max_sequence_and_generated_tokens_length"]
    end
    
    subgraph "TokenizerConfig Sources"
        TC_EOT["end_of_text_token"]
        TC_PT["prefix_token"]
    end
    
    subgraph "Runtime Sources"
        RT_TS["TokenizerService instance"]
    end
    
    subgraph "Dependency Injection"
        CB["constant_bindings"]
        PB["provider_bindings"]
    end
    
    MD_TN --> CB
    MD_MSL --> CB
    MD_MRL --> CB
    MD_MSGTL --> CB
    TC_EOT --> CB
    TC_PT --> CB
    RT_TS --> CB
    
    CB --> INJ["inject_object_spec_args()"]
    PB --> INJ
```

The factory performs dependency injection with the following constant bindings:

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `service` | Runtime `TokenizerService` | Tokenization operations |
| `tokenizer_name` | `ModelDeployment.tokenizer_name` | Tokenizer identification |
| `max_sequence_length` | `ModelDeployment.max_sequence_length` | Context window limit |
| `max_request_length` | `ModelDeployment.max_request_length` | Request size limit |
| `max_sequence_and_generated_tokens_length` | `ModelDeployment.max_sequence_and_generated_tokens_length` | Total token limit |
| `end_of_text_token` | `TokenizerConfig.end_of_text_token` | Text termination token |
| `prefix_token` | `TokenizerConfig.prefix_token` | Text prefix token |

Sources: [src/helm/benchmark/window_services/window_service_factory.py:28-54]()

## Provider Bindings and Recursive Dependencies

The dependency injection system supports provider bindings for complex dependencies. The factory includes a recursive binding for creating nested window services:

```mermaid
graph TB
    subgraph "Provider Binding Example"
        PB["provider_bindings"]
        GPT2_KEY['"gpt2_window_service"']
        LAMBDA["lambda function"]
        RECURSIVE["WindowServiceFactory.get_window_service('huggingface/gpt2', service)"]
    end
    
    PB --> GPT2_KEY
    GPT2_KEY --> LAMBDA
    LAMBDA --> RECURSIVE
    
    subgraph "Injection Process"
        INJ_SPEC["inject_object_spec_args()"]
        CREATE_OBJ["create_object()"]
        FINAL_WS["Final WindowService"]
    end
    
    PB --> INJ_SPEC
    INJ_SPEC --> CREATE_OBJ
    CREATE_OBJ --> FINAL_WS
```

This pattern allows window services to depend on other window services, enabling composition and delegation patterns within the window service hierarchy.

Sources: [src/helm/benchmark/window_services/window_service_factory.py:55-58]()

## Default Window Service Implementation

The system provides a `DefaultWindowService` as a fallback implementation that extends `LocalWindowService`. This service is marked for potential removal but currently serves as the default when no specific window service is configured.

```mermaid
classDiagram
    class LocalWindowService {
        <<abstract>>
    }
    
    class DefaultWindowService {
        +DefaultWindowService()
    }
    
    class WindowService {
        <<interface>>
    }
    
    WindowService <|-- LocalWindowService
    LocalWindowService <|-- DefaultWindowService
    
    note for DefaultWindowService : "TODO: Delete this WindowService"
```

The `DefaultWindowService` inherits all functionality from `LocalWindowService` without adding any additional behavior, making it a simple pass-through implementation for basic window service operations.

Sources: [src/helm/benchmark/window_services/default_window_service.py:1-7]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-frontend.yml](.github/workflows/build-frontend.yml)
- [.github/workflows/manage-python-cache.yml](.github/workflows/manage-python-cache.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/test_scenarios.yml](.github/workflows/test_scenarios.yml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [pre-commit.sh](pre-commit.sh)
- [requirements.txt](requirements.txt)
- [src/helm/config/__init__.py](src/helm/config/__init__.py)
- [src/helm/py.typed](src/helm/py.typed)

</details>



This document provides a practical guide for users to install, configure, and use the HELM framework for benchmarking language models. It covers the complete workflow from initial setup through viewing results in the web interface.

For detailed architectural information about HELM's internal systems, see [System Architecture](#2). For guidance on extending HELM with new models or scenarios, see [Developer Guide](#5). For advanced deployment patterns like offline evaluation and proxy services, see [Advanced Topics](#6).

## Overview

HELM provides a three-stage evaluation pipeline that takes you from model configuration to interactive results visualization:

```mermaid
graph LR
    subgraph "User Workflow"
        INSTALL["Install HELM<br/>pip install crfm-helm"]
        CONFIG["Configure Models<br/>API keys, endpoints"]
        RUN["Execute Benchmarks<br/>helm-run"]
        SUMMARIZE["Generate Summaries<br/>helm-summarize"] 
        VIEW["View Results<br/>helm-server"]
    end
    
    subgraph "Configuration Files"
        MODEL_DEPLOY["model_deployments.yaml"]
        MODEL_META["model_metadata.yaml"]
        TOKENIZER["tokenizer_configs.yaml"]
    end
    
    subgraph "Output Artifacts"
        RAW_RESULTS["Raw Results<br/>SQLite/JSON"]
        SUMMARY_JSON["Summary JSON<br/>Aggregated stats"]
        WEB_UI["Web Interface<br/>Leaderboards"]
    end
    
    INSTALL --> CONFIG
    CONFIG --> RUN
    RUN --> SUMMARIZE
    SUMMARIZE --> VIEW
    
    CONFIG -.-> MODEL_DEPLOY
    CONFIG -.-> MODEL_META
    CONFIG -.-> TOKENIZER
    
    RUN --> RAW_RESULTS
    SUMMARIZE --> SUMMARY_JSON
    VIEW --> WEB_UI
    
    MODEL_DEPLOY -.-> RUN
    MODEL_META -.-> RUN
    TOKENIZER -.-> RUN
```

**User Workflow Diagram: HELM Evaluation Pipeline**

Sources: [README.md:40-62](), [requirements.txt:1-421]()

## Core Command Line Tools

HELM's functionality is accessed through three primary command line tools that form a sequential pipeline:

```mermaid
graph TB
    subgraph "helm-run Command"
        HR_CMD["helm-run"]
        HR_ARGS["--run-entries<br/>--suite<br/>--max-eval-instances<br/>--models-to-run"]
        HR_FUNC["Execute benchmarks<br/>Generate raw results"]
    end
    
    subgraph "helm-summarize Command"
        HS_CMD["helm-summarize"]
        HS_ARGS["--suite<br/>--schema"]
        HS_FUNC["Aggregate results<br/>Compute metrics<br/>Generate JSON"]
    end
    
    subgraph "helm-server Command"
        HSV_CMD["helm-server"]
        HSV_ARGS["--suite<br/>--port"]
        HSV_FUNC["Start web server<br/>Serve leaderboards<br/>Browse results"]
    end
    
    subgraph "Configuration Dependencies"
        RUN_SPECS["Run Spec Functions<br/>*_run_specs.py"]
        SCENARIOS["Scenario Classes"]
        MODELS["Model Configurations"]
        METRICS["Metric Definitions"]
    end
    
    subgraph "Data Flow"
        RAW_DATA["Raw Evaluation Data<br/>SQLite databases"]
        SUMMARY_DATA["Summary Statistics<br/>JSON files"]
        WEB_DATA["Web Interface Data<br/>Static files"]
    end
    
    HR_CMD --> HR_ARGS
    HR_ARGS --> HR_FUNC
    
    HS_CMD --> HS_ARGS  
    HS_ARGS --> HS_FUNC
    
    HSV_CMD --> HSV_ARGS
    HSV_ARGS --> HSV_FUNC
    
    RUN_SPECS --> HR_FUNC
    SCENARIOS --> HR_FUNC
    MODELS --> HR_FUNC
    METRICS --> HR_FUNC
    
    HR_FUNC --> RAW_DATA
    HS_FUNC --> SUMMARY_DATA
    HSV_FUNC --> WEB_DATA
    
    RAW_DATA --> HS_FUNC
    SUMMARY_DATA --> HSV_FUNC
```

**Command Line Tool Architecture**

Each tool has specific responsibilities and dependencies:

| Tool | Purpose | Key Arguments | Input Dependencies | Output Artifacts |
|------|---------|---------------|-------------------|------------------|
| `helm-run` | Execute benchmark evaluations | `--run-entries`, `--suite`, `--max-eval-instances` | Run specs, model configs, scenarios | Raw results in SQLite |
| `helm-summarize` | Aggregate and compute metrics | `--suite`, `--schema` | Raw results, schema definitions | Summary JSON files |
| `helm-server` | Serve interactive web interface | `--suite`, `--port` | Summary data, static assets | Web server at specified port |

Sources: [README.md:50-59](), [.github/workflows/test.yml:30-32](), [.github/workflows/test.yml:61]()

## Installation and Configuration

HELM installation involves setting up the Python package and configuring access to model providers:

```mermaid
graph TD
    subgraph "Installation Process"
        PYPI["PyPI Package<br/>pip install crfm-helm"]
        DEPS["Dependencies<br/>requirements.txt"]
        VERIFY["Verification<br/>helm-run --help"]
    end
    
    subgraph "Model Provider Configuration"
        API_KEYS["API Keys<br/>Environment variables"]
        OPENAI["OPENAI_API_KEY"]
        ANTHROPIC["ANTHROPIC_API_KEY"] 
        TOGETHER["TOGETHER_API_KEY"]
        COHERE["COHERE_API_KEY"]
        MISTRAL["MISTRAL_API_KEY"]
    end
    
    subgraph "Configuration Files"
        MODEL_DEPLOY["model_deployments.yaml<br/>Endpoint definitions"]
        MODEL_META["model_metadata.yaml<br/>Model properties"]
        TOKENIZER_CONFIG["tokenizer_configs.yaml<br/>Tokenization settings"]
    end
    
    subgraph "Validation Steps"
        TEST_RUN["Test Run<br/>helm-run --run-entries simple1:model=simple/model1"]
        TEST_SUMMARIZE["Test Summarize<br/>helm-summarize --suite test"]
        TEST_SERVER["Test Server<br/>helm-server --suite test"]
    end
    
    PYPI --> DEPS
    DEPS --> VERIFY
    
    API_KEYS --> OPENAI
    API_KEYS --> ANTHROPIC
    API_KEYS --> TOGETHER
    API_KEYS --> COHERE
    API_KEYS --> MISTRAL
    
    VERIFY --> MODEL_DEPLOY
    VERIFY --> MODEL_META
    VERIFY --> TOKENIZER_CONFIG
    
    MODEL_DEPLOY --> TEST_RUN
    MODEL_META --> TEST_RUN
    TOKENIZER_CONFIG --> TEST_RUN
    
    TEST_RUN --> TEST_SUMMARIZE
    TEST_SUMMARIZE --> TEST_SERVER
```

**Installation and Configuration Workflow**

### Key Dependencies

HELM requires specific versions of major ML libraries as defined in [requirements.txt:1-421]():

- **Core ML**: `torch==2.5.1`, `transformers==4.52.4`, `datasets==3.6.0`
- **Model Providers**: `openai==1.97.0`, `anthropic==0.58.2`, `together==1.3.14`, `mistralai==1.5.2`
- **Evaluation**: `accelerate==0.34.2`, `nltk==3.9.1`, `rouge-score==0.1.2`
- **Web Interface**: `gunicorn==23.0.0` for serving results

Sources: [requirements.txt:1-421](), [README.md:42-46](), [.github/workflows/test.yml:27-32]()

## Basic Usage Patterns

The most common HELM usage follows this pattern:

### 1. Simple Benchmark Execution

```bash
# Run a single benchmark with minimal instances for testing
helm-run --run-entries mmlu:subject=philosophy,model=openai/gpt2 --suite my-suite --max-eval-instances 10

# Run multiple benchmarks
helm-run --run-entries mmlu:subject=philosophy,model=openai/gpt2 mmlu:subject=physics,model=openai/gpt2 --suite my-suite

# Run with specific model filtering
helm-run --suite comprehensive-eval --models-to-run openai/gpt-4 anthropic/claude-3 --max-eval-instances 100
```

### 2. Results Processing

```bash
# Generate summary statistics
helm-summarize --suite my-suite

# Use custom schema for specific metrics
helm-summarize --suite my-suite --schema custom_schema.yaml

# Generate summaries for multiple suites
helm-summarize --suite suite1 --suite suite2
```

### 3. Results Visualization

```bash
# Start web server on default port (8000)
helm-server --suite my-suite

# Use custom port
helm-server --suite my-suite --port 8080

# Serve multiple suites
helm-server --suite suite1 --suite suite2
```

Sources: [README.md:50-59](), [.github/workflows/test.yml:30-32]()

## Configuration Management

HELM uses YAML configuration files to manage model deployments, metadata, and tokenization settings:

```mermaid
graph LR
    subgraph "Configuration Layer"
        MODEL_DEPLOY["model_deployments.yaml<br/>API endpoints<br/>Authentication"]
        MODEL_META["model_metadata.yaml<br/>Model properties<br/>Capabilities"]
        TOKENIZER_CONFIG["tokenizer_configs.yaml<br/>Tokenization rules<br/>Context limits"]
    end
    
    subgraph "Runtime Registries"
        MDR["ModelDeploymentRegistry<br/>Load deployment configs"]
        MMR["ModelMetadataRegistry<br/>Load model metadata"]  
        TCR["TokenizerConfigRegistry<br/>Load tokenizer configs"]
    end
    
    subgraph "Client Creation"
        AUTO_CLIENT["AutoClient<br/>Dynamic client instantiation"]
        CLIENT_FACTORY["Client factory methods"]
        API_CLIENTS["OpenAIClient<br/>AnthropicClient<br/>TogetherClient<br/>etc."]
    end
    
    MODEL_DEPLOY --> MDR
    MODEL_META --> MMR
    TOKENIZER_CONFIG --> TCR
    
    MDR --> AUTO_CLIENT
    MMR --> AUTO_CLIENT
    TCR --> AUTO_CLIENT
    
    AUTO_CLIENT --> CLIENT_FACTORY
    CLIENT_FACTORY --> API_CLIENTS
```

**Configuration File Management System**

### Configuration File Structure

The configuration files follow specific schemas:

- **`model_deployments.yaml`**: Defines how to connect to model APIs, including endpoints, authentication methods, and provider-specific settings
- **`model_metadata.yaml`**: Specifies model properties like context window size, training data, capabilities, and other metadata used for evaluation
- **`tokenizer_configs.yaml`**: Configures tokenization behavior, including which tokenizer to use for different models and tokenization parameters

Sources: [MANIFEST.in:4](), [MANIFEST.in:7]()

## Results and Output Structure

HELM generates structured output at each stage of the pipeline:

```mermaid
graph TB
    subgraph "Execution Output"
        RAW_RESULTS["Raw Results<br/>SQLite databases<br/>Per-scenario data"]
        REQUEST_LOGS["Request Logs<br/>Model queries<br/>Response data"]
        METRICS_DATA["Metrics Data<br/>Per-instance scores"]
    end
    
    subgraph "Summary Output"
        SUMMARY_JSON["Summary JSON<br/>Aggregated statistics"]
        METRIC_TABLES["Metric Tables<br/>Cross-model comparisons"]
        SCHEMA_VALIDATION["Schema Validation<br/>Consistent formatting"]
    end
    
    subgraph "Web Interface"
        STATIC_BUILD["static_build/<br/>React frontend"]
        LEADERBOARDS["Leaderboard Views<br/>Interactive tables"]
        DETAIL_VIEWS["Detail Views<br/>Individual responses"]
    end
    
    subgraph "File Organization"
        SUITE_DIR["benchmark_output/<br/>suite_name/"]
        RUNS_DIR["runs/<br/>Individual run data"]
        STATS_DIR["stats/<br/>Computed statistics"]
    end
    
    RAW_RESULTS --> SUMMARY_JSON
    REQUEST_LOGS --> SUMMARY_JSON
    METRICS_DATA --> SUMMARY_JSON
    
    SUMMARY_JSON --> METRIC_TABLES
    SUMMARY_JSON --> SCHEMA_VALIDATION
    
    METRIC_TABLES --> STATIC_BUILD
    SCHEMA_VALIDATION --> STATIC_BUILD
    
    STATIC_BUILD --> LEADERBOARDS
    STATIC_BUILD --> DETAIL_VIEWS
    
    RAW_RESULTS --> SUITE_DIR
    SUMMARY_JSON --> SUITE_DIR
    STATIC_BUILD --> SUITE_DIR
    
    SUITE_DIR --> RUNS_DIR
    SUITE_DIR --> STATS_DIR
```

**HELM Output Structure and Data Flow**

The output directory structure follows this pattern:
- `benchmark_output/suite_name/` - Top-level suite directory
- `runs/` - Individual benchmark run results in SQLite format
- `stats/` - Summary statistics and aggregated metrics in JSON
- `static_build/` - Pre-built React frontend for web visualization

Sources: [MANIFEST.in:5-6](), [.github/workflows/build-frontend.yml:31](), [.github/workflows/build-frontend.yml:33]()

## Workflow Integration

For complete workflows including installation details, see [Installation and Setup](#3.1). For comprehensive command line options and examples, see [Command Line Interface](#3.2). For guidance on navigating the web interface and understanding results, see [Exploring Results](#3.3). For reproducing published benchmark results, see [Reproducing Leaderboards](#3.4).

Sources: [README.md:1-107](), [requirements.txt:1-421](), [.github/workflows/test.yml:1-62]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.github/workflows/build-frontend.yml](.github/workflows/build-frontend.yml)
- [.github/workflows/manage-python-cache.yml](.github/workflows/manage-python-cache.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/test_scenarios.yml](.github/workflows/test_scenarios.yml)
- [.github/workflows/update-requirements.yml](.github/workflows/update-requirements.yml)
- [.github/workflows/upgrade-requirements.yml](.github/workflows/upgrade-requirements.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [MANIFEST.in](MANIFEST.in)
- [docs/developer_setup.md](docs/developer_setup.md)
- [docs/installation.md](docs/installation.md)
- [pre-commit.sh](pre-commit.sh)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [src/helm/benchmark/metrics/summac/model_summac.py](src/helm/benchmark/metrics/summac/model_summac.py)
- [src/helm/clients/audio_language/llama_omni/model/builder.py](src/helm/clients/audio_language/llama_omni/model/builder.py)
- [src/helm/clients/image_generation/cogview2/sr_pipeline/dsr_model.py](src/helm/clients/image_generation/cogview2/sr_pipeline/dsr_model.py)
- [src/helm/clients/image_generation/mindalle/models/stage1/layers.py](src/helm/clients/image_generation/mindalle/models/stage1/layers.py)
- [src/helm/config/__init__.py](src/helm/config/__init__.py)
- [src/helm/py.typed](src/helm/py.typed)

</details>



This page provides detailed instructions for installing and setting up HELM (Holistic Evaluation of Language Models) framework on your system. It covers both basic installation for users and development setup for contributors.

For information about running benchmarks after installation, see [Running Benchmarks](#3.2).

## System Requirements

HELM is compatible with the following environments:

| Requirement | Specification |
|-------------|---------------|
| Operating System | Linux, macOS, Windows |
| Python Version | 3.9, 3.10, 3.11, 3.12 |
| Disk Space | ~5GB (including dependencies) |
| Memory | 8GB+ RAM recommended |
| GPU | Optional but recommended for running larger models |

The project configuration is managed through `pyproject.toml` with support for Python ≥3.9.

Sources: [pyproject.toml:25](), [.github/workflows/test.yml:19](), [.github/workflows/test.yml:39]()

## Installation Options

HELM offers several installation methods depending on your needs:

### Installation Methods Overview

```mermaid
flowchart TD
    A["HELM Installation"] --> B["Basic Install"]
    A --> C["Development Install"]
    A --> D["Specialized Installs"]
    
    B --> B1["pip install crfm-helm"]
    C --> C1["./install-dev.sh"]
    C --> C2["pip install -e .[dev]"]
    
    D --> D1["crfm-helm[models]"]
    D --> D2["crfm-helm[vlm]"]
    D --> D3["crfm-helm[heim]"]
    D --> D4["crfm-helm[all]"]
    
    B1 --> E["Core Dependencies Only"]
    C1 --> F["All Dependencies + Dev Tools"]
    C2 --> F
    D1 --> G["Model Provider Support"]
    D2 --> H["Vision-Language Models"]
    D3 --> I["Image Generation Models"]
    D4 --> J["All Optional Dependencies"]
```

Sources: [pyproject.toml:66-413](), [.github/workflows/test.yml:29](), [.github/workflows/update-requirements.yml:47]()

### Basic Installation

For most users, the simplest way to install HELM is via pip:

```bash
pip install crfm-helm
```

This installs HELM with its core dependencies defined in `pyproject.toml`, enabling you to run basic text benchmarks with simple models. The core dependencies include:

- Common utilities: `cattrs`, `colorlog`, `dacite`, `numpy`, `pandas` 
- Scenarios: `datasets`, `pyarrow`
- Basic metrics: `nltk`, `rouge-score`, `scipy`, `scikit-learn`
- Model support: `transformers`, `torch`, `torchvision`

Sources: [pyproject.toml:27-64](), [.github/workflows/test.yml:29]()

### Development Installation

For contributors or those who want to modify HELM, you should install it in development mode:

1. Clone the repository:
   ```bash
   git clone https://github.com/stanford-crfm/helm
   cd helm
   ```

2. Run the development installation script:
   ```bash
   ./install-dev.sh
   ```

This script performs the following operations:

```mermaid
flowchart TD
    A["install-dev.sh"] --> B["Install build tools"]
    A --> C["Install PyTorch with CUDA"]
    A --> D["Install from requirements.txt"]
    A --> E["pip install -e .[all,dev]"]
    
    C --> F["torch>=1.13.1,<3.0.0\ntorchvision>=0.14.1,<3.0.0"]
    D --> G["~420 pinned dependencies"]
    E --> H["Editable installation\nwith all extras"]
    
    B --> I["uv, setuptools"]
    G --> J["Dependencies compiled\nby uv from pyproject.toml"]
    H --> K["Development environment\nready"]
```

The development installation includes the `dev` extra which provides:
- `pytest` for testing
- `black`, `mypy`, `flake8` for code quality
- `pre-commit` for Git hooks

Sources: [pyproject.toml:415-424](), [requirements.txt:1-3](), [.github/workflows/update-requirements.yml:47]()

### Optional Extensions

HELM provides numerous optional dependency groups for specialized functionality. These are defined in `pyproject.toml` and can be installed using pip extras:

#### Model Provider Extras

```mermaid
flowchart LR
    A["Model Providers"] --> B["anthropic"]
    A --> C["openai"] 
    A --> D["cohere"]
    A --> E["google"]
    A --> F["together"]
    A --> G["mistral"]
    
    B --> B1["anthropic~=0.48\nwebsocket-client"]
    C --> C1["openai~=1.70\ntiktoken~=0.7"]
    D --> D1["cohere~=5.3"]
    E --> E1["google-cloud-aiplatform"]
    F --> F1["together~=1.1"]
    G --> G1["mistralai~=1.1"]
```

#### Specialized Evaluation Extras

| Extra | Purpose | Key Dependencies |
|-------|---------|-----------------|
| `vlm` | Vision-Language Models | `open-clip-torch`, `qwen-vl-utils` |
| `heim` | Image Generation Models | `diffusers`, `jax`, `flax` |
| `audiolm` | Audio Language Models | `pydub`, `librosa`, `soundfile` |
| `medhelm` | Medical Domain Models | `lxml`, `openpyxl`, `python-docx` |
| `seahelm` | Southeast Asian Languages | `pythainlp`, `pyonmttok`, `sacrebleu` |

#### Installation Examples

```bash
# Install with all model providers
pip install crfm-helm[models]

# Install for vision-language evaluation
pip install crfm-helm[vlm]

# Install everything
pip install crfm-helm[all]

# Install multiple specific extras
pip install crfm-helm[openai,anthropic,vlm]
```

Sources: [pyproject.toml:141-413]()

## Verifying Installation

After installing HELM, you can verify that it's working correctly by running a simple benchmark:

```bash
# Run a simple benchmark
helm-run --run-entries simple1:model=simple/model1 --max-eval-instances 10 --suite test

# Summarize results
helm-summarize --suite test

# Check that helm-server is available
helm-server --help
```

If these commands execute without errors, HELM is installed correctly.

Sources: [.github/workflows/test.yml:30-32]()

## HELM Command Structure

HELM provides several command-line tools defined in `pyproject.toml`:

### CLI Tools Architecture

```mermaid
flowchart TD
    A["pyproject.toml\n[project.scripts]"] --> B["helm-run"]
    A --> C["helm-summarize"] 
    A --> D["helm-server"]
    A --> E["helm-create-plots"]
    A --> F["crfm-proxy-server"]
    A --> G["crfm-proxy-cli"]
    
    B --> B1["helm.benchmark.run:main"]
    C --> C1["helm.benchmark.presentation.summarize:main"]
    D --> D1["helm.benchmark.server:main"]
    E --> E1["helm.benchmark.presentation.create_plots:main"]
    F --> F1["helm.proxy.server:main"]
    G --> G1["helm.proxy.cli:main"]
    
    B1 --> H["Execute benchmarks\nand scenarios"]
    C1 --> I["Process results\nand generate summaries"]
    D1 --> J["Serve web interface\nat localhost:8000"]
    E1 --> K["Create visualization\nplots and charts"]
    F1 --> L["Run proxy server\nfor remote evaluation"]
    G1 --> M["Proxy command\nline interface"]
```

### CLI Workflow

```mermaid
flowchart LR
    A["helm-run"] --> |"produces"| B["Raw Results"]
    B --> |"processed by"| C["helm-summarize"]
    C --> |"generates"| D["JSON Summaries"]
    D --> |"served by"| E["helm-server"]
    E --> |"displays"| F["Web Interface"]
    
    D --> |"visualized by"| G["helm-create-plots"]
    G --> |"creates"| H["Charts & Graphs"]
```

Sources: [pyproject.toml:426-432](), [.github/workflows/test.yml:30-32]()

## Dependency Management

HELM uses modern Python packaging with `pyproject.toml` and automated dependency resolution via `uv`:

### Dependency Resolution Workflow

```mermaid
flowchart TD
    A["pyproject.toml"] --> |"source of truth"| B["GitHub Workflow\nupdate-requirements.yml"]
    A --> |"defines"| C["Core dependencies\n+ Optional extras"]
    
    B --> |"runs uv pip compile"| D["requirements.txt"]
    B --> |"triggers on changes to"| E["pyproject.toml\nconstraints.txt"]
    
    D --> |"contains ~420\npinned versions"| F["Reproducible builds"]
    B --> |"auto-creates PRs"| G["Dependency updates"]
    
    C --> H["Base: cattrs, numpy, torch\nModels: openai, anthropic\nVision: pillow, opencv-python\nAudio: librosa, pydub"]
```

### Build System Configuration

The project uses a modern build system defined in `pyproject.toml`:

```python
[build-system]
requires = ["setuptools"]
build-backend = "setuptools.build_meta"

[project]
name = "crfm-helm"
version = "0.5.8"
requires-python = ">=3.9"
```

### Automated Updates

The `update-requirements.yml` workflow automatically:

1. Compiles `pyproject.toml` → `requirements.txt` using `uv pip compile`
2. Runs full test suite to validate changes
3. Creates pull requests for dependency updates
4. Ensures reproducible installations across environments

Sources: [pyproject.toml:1-6](), [pyproject.toml:25](), [.github/workflows/update-requirements.yml:1-64](), [requirements.txt:1-3]()

## Development Tools

When contributing to HELM, you should use the pre-commit script to ensure code quality:

```bash
./pre-commit.sh
```

### Code Quality Pipeline

```mermaid
flowchart TD
    A["pre-commit.sh"] --> B["black --check --diff\nsrc scripts"]
    A --> C["mypy --install-types\nsrc scripts"]
    A --> D["flake8 src scripts\n(if Python < 3.12)"]
    
    B --> |"fails"| E["Run: black src scripts\nto fix formatting"]
    C --> |"validates"| F["Type annotations\nand imports"]
    D --> |"validates"| G["Code style\nper .flake8 config"]
    
    E --> H["git commit -a"]
    F --> I["Code quality passed"]
    G --> I
```

### Development Dependencies

The `dev` extra in `pyproject.toml` provides:

| Tool | Version | Purpose |
|------|---------|---------|
| `pytest` | ~7.2.0 | Unit testing framework |
| `black` | ==24.3.0 | Code formatting (pinned) |
| `mypy` | ==1.16.0 | Static type checking (pinned) |
| `flake8` | ==5.0.4 | Linting (pinned) |
| `pre-commit` | ~2.20.0 | Git hook management |

### Configuration Files

- `.flake8`: Linting configuration with exclusions for generated code
- `pyproject.toml`: Contains `[tool.mypy]`, `[tool.black]`, `[tool.pytest.ini_options]`
- `pre-commit.sh`: Shell script that runs all quality checks

Sources: [pyproject.toml:415-424](), [pre-commit.sh:7-26](), [.flake8:3-21](), [pyproject.toml:447-485]()

## Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| PyTorch CUDA installation fails | Try installing PyTorch separately using instructions from pytorch.org before installing HELM |
| Out of memory during installation | Use `--no-cache-dir` with pip to reduce memory usage during installation |
| Missing dependencies for specific models | Run `./install-heim-extras.sh` to install model-specific dependencies |

### GPU Support

HELM can leverage GPU acceleration for faster model evaluation. The PyTorch dependencies are specified in `pyproject.toml`:

```python
"torch>=1.13.1,<3.0.0"
"torchvision>=0.14.1,<3.0.0"
```

The compiled `requirements.txt` includes CUDA-specific packages for Linux x86_64 systems:

- `nvidia-cublas-cu12`, `nvidia-cuda-cupti-cu12`, `nvidia-cudnn-cu12`
- `nvidia-cufft-cu12`, `nvidia-curand-cu12`, `nvidia-cusolver-cu12`
- `triton` for GPU kernels

For optimal performance with larger models, a CUDA-compatible NVIDIA GPU is recommended.

Sources: [pyproject.toml:62-63](), [requirements.txt:219-228](), [requirements.txt:387]()

## Environment Setup for Different Model Types

Depending on the models you plan to evaluate, you may need different environment setups based on the optional dependencies in `pyproject.toml`:

### Model-Specific Installation Requirements

```mermaid
flowchart TD
    A["Model Evaluation Type"] --> B["Language Models"]
    A --> C["Vision-Language Models"]
    A --> D["Image Generation"]
    A --> E["Audio Models"]
    A --> F["Medical Models"]
    
    B --> B1["crfm-helm[openai,anthropic]"]
    C --> C1["crfm-helm[vlm]"]
    D --> D1["crfm-helm[heim]"]
    E --> E1["crfm-helm[audiolm]"]
    F --> F1["crfm-helm[medhelm]"]
    
    B1 --> G1["openai~=1.70\nanthropic~=0.48\ntransformers~=4.40"]
    C1 --> G2["open-clip-torch~=2.24\nqwen-vl-utils~=0.0.8\npixtral support"]
    D1 --> G3["diffusers~=0.34.0\njax~=0.6.2, flax~=0.10.7\nwandb~=0.16"]
    E1 --> G4["librosa~=0.10\npydub~=0.25.1\nwhisper==20240930"]
    F1 --> G5["lxml~=5.3\nopenpyxl~=3.1\nbert_score~=0.3.13"]
```

### Provider Authentication Setup

Different model providers require different authentication:

| Provider | Extra | Environment Variables |
|----------|-------|----------------------|
| OpenAI | `openai` | `OPENAI_API_KEY` |
| Anthropic | `anthropic` | `ANTHROPIC_API_KEY` |
| Google | `google` | `GOOGLE_APPLICATION_CREDENTIALS` |
| Cohere | `cohere` | `COHERE_API_KEY` |
| Together AI | `together` | `TOGETHER_API_KEY` |

### Complete Installation Examples

```bash
# Basic language model evaluation
pip install crfm-helm[openai,anthropic]

# Vision-language model evaluation  
pip install crfm-helm[vlm,openai,google]

# Image generation evaluation
pip install crfm-helm[heim,openai]

# Audio model evaluation
pip install crfm-helm[audiolm,openai,google]

# Medical domain evaluation
pip install crfm-helm[medhelm,openai]

# Development with all features
pip install crfm-helm[all,dev]
```

Sources: [pyproject.toml:66-413]()

This completes the installation and setup guide for HELM. After following these instructions, you'll be ready to run benchmarks and evaluate language and multimodal models using the HELM framework.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/huggingface_models.md](docs/huggingface_models.md)
- [src/helm/benchmark/huggingface_registration.py](src/helm/benchmark/huggingface_registration.py)
- [src/helm/benchmark/model_deployment_registry.py](src/helm/benchmark/model_deployment_registry.py)
- [src/helm/benchmark/run.py](src/helm/benchmark/run.py)
- [src/helm/benchmark/runner.py](src/helm/benchmark/runner.py)
- [src/helm/benchmark/tokenizer_config_registry.py](src/helm/benchmark/tokenizer_config_registry.py)

</details>



This page covers HELM's command line interface, including the three main commands (`helm-run`, `helm-summarize`, and `helm-server`) and their arguments and usage patterns. This document focuses on practical usage of the CLI tools for running benchmarks and viewing results.

For information about installation and setup, see [Installation and Setup](#3.1). For details about exploring the web interface after starting the server, see [Exploring Results](#3.3).

## Overview

HELM provides three primary CLI commands that work together in a sequential pipeline:

```mermaid
graph LR
    User["User"]
    HR["helm-run"]
    HS["helm-summarize"] 
    HSV["helm-server"]
    Browser["Web Browser"]
    
    User --> HR
    HR --> HS
    HS --> HSV
    HSV --> Browser
    
    HR --> RunSpecs["RunSpec objects"]
    HR --> Output1["benchmark_output/runs/"]
    HS --> Output2["summary JSON files"]
    HSV --> Output3["http://localhost:8000"]
```

**CLI Command Pipeline Flow**

The three commands form a complete evaluation pipeline:
- **`helm-run`**: Executes benchmark evaluations on language models
- **`helm-summarize`**: Aggregates and processes benchmark results 
- **`helm-server`**: Serves results via a web interface

Sources: [README.md:48-61](), [src/helm/benchmark/run.py:1-382]()

## helm-run Command

The `helm-run` command is the primary entry point for executing HELM benchmarks. It converts run specifications into executable benchmarks and runs them on specified models.

### Core Architecture

```mermaid
graph TD
    CLI["helm-run CLI"]
    Parser["argparse.ArgumentParser"]
    Main["main() function"]
    HelmRun["helm_run() function"]
    
    RunEntries["List[RunEntry]"]
    RunSpecs["List[RunSpec]"]
    Runner["Runner class"]
    
    CLI --> Parser
    Parser --> Main
    Main --> HelmRun
    
    HelmRun --> RunEntries
    RunEntries --> RunSpecs
    RunSpecs --> Runner
    
    Parser --> Args["Namespace args"]
    Args --> HelmRun
```

**helm-run Command Processing Flow**

Sources: [src/helm/benchmark/run.py:301-377](), [src/helm/benchmark/run.py:202-298]()

### Basic Usage

```bash
# Basic benchmark execution
helm-run --run-entries mmlu:subject=philosophy,model=openai/gpt2 --suite my-suite --max-eval-instances 10

# Multiple run entries
helm-run --run-entries mmlu:model=openai/gpt2 hellaswag:model=openai/gpt2 --suite comprehensive --max-eval-instances 100

# Using configuration files
helm-run --conf-paths config/my_runs.conf --suite config-based --max-eval-instances 50
```

### Essential Arguments

| Argument | Required | Description | Example |
|----------|----------|-------------|---------|
| `--run-entries` | Yes* | Benchmark specifications to execute | `mmlu:subject=math,model=openai/gpt2` |
| `--suite` | Yes | Name of the evaluation suite | `my-evaluation` |
| `--max-eval-instances` | Yes | Maximum instances to evaluate | `100` |
| `--output-path` | No | Output directory (default: `benchmark_output`) | `./results` |
| `--num-threads` | No | Parallel request threads (default: 4) | `8` |

*Either `--run-entries` or `--conf-paths` must be specified.

Sources: [src/helm/benchmark/run.py:131-194](), [src/helm/benchmark/run.py:305-374]()

### Run Entry Format

Run entries use a structured format to specify scenarios, models, and parameters:

```
scenario:parameter1=value1,parameter2=value2,model=model_name
```

Examples:
```bash
# MMLU benchmark with specific subject and model
--run-entries "mmlu:subject=philosophy,model=openai/gpt-3.5-turbo"

# Multiple parameters
--run-entries "hellaswag:model=anthropic/claude-2,method=multiple_choice_joint"

# Using local Hugging Face models
--run-entries "boolq:model=huggingface/your-model" --enable-local-huggingface-models /path/to/model
```

Sources: [src/helm/benchmark/run.py:221-232](), [docs/huggingface_models.md:24-49]()

### Model Selection and Filtering

```mermaid
graph TD
    RunEntries["Run Entries Input"]
    ModelFilter["--models-to-run filter"]
    GroupFilter["--groups-to-run filter"] 
    PriorityFilter["--priority filter"]
    
    FinalSpecs["Filtered RunSpecs"]
    
    RunEntries --> ModelFilter
    ModelFilter --> GroupFilter
    GroupFilter --> PriorityFilter
    PriorityFilter --> FinalSpecs
    
    ModelFilter --> ValidateModels["validate against model_metadata_registry"]
    ValidateModels --> ModelError["Exception if invalid model"]
```

**Run Entry Filtering Process**

Advanced filtering options:
```bash
# Run only specific models
helm-run --run-entries "mmlu:model=all" --models-to-run "openai/gpt-3.5-turbo" "anthropic/claude-2" --suite filtered --max-eval-instances 50

# Run specific scenario groups
helm-run --run-entries "mmlu:model=openai/gpt2" --groups-to-run "knowledge" "reasoning" --suite grouped --max-eval-instances 50

# Run by priority level
helm-run --conf-paths config.conf --priority 1 --suite priority --max-eval-instances 50
```

Sources: [src/helm/benchmark/run.py:239-254](), [src/helm/benchmark/run.py:28-71]()

### Hugging Face Integration

HELM supports dynamic registration of Hugging Face models via command-line flags:

```bash
# Enable Hugging Face Hub models
helm-run \
    --run-entries "boolq:model=stanford-crfm/BioMedLM" \
    --enable-huggingface-models "stanford-crfm/BioMedLM" \
    --suite huggingface-test \
    --max-eval-instances 10

# Enable specific model revision
helm-run \
    --run-entries "boolq:model=stanford-crfm/BioMedLM@main" \
    --enable-huggingface-models "stanford-crfm/BioMedLM@main" \
    --suite huggingface-test \
    --max-eval-instances 10

# Enable local Hugging Face models
helm-run \
    --run-entries "boolq:model=huggingface/your-model" \
    --enable-local-huggingface-models "/path/to/your-model" \
    --suite local-test \
    --max-eval-instances 10
```

The registration process creates `ModelDeployment`, `ModelMetadata`, and `TokenizerConfig` objects dynamically.

Sources: [src/helm/benchmark/huggingface_registration.py:19-107](), [docs/huggingface_models.md:13-49]()

### Advanced Options

```bash
# Dry run (estimate costs without execution)
helm-run --run-entries "mmlu:model=openai/gpt2" --suite test --max-eval-instances 10 --dry-run

# Skip completed runs
helm-run --conf-paths config.conf --suite incremental --max-eval-instances 100 --skip-completed-runs

# Cache instances for reuse
helm-run --run-entries "mmlu:model=openai/gpt2" --suite cached --max-eval-instances 50 --cache-instances

# Use MongoDB for caching instead of SQLite
helm-run --run-entries "mmlu:model=openai/gpt2" --suite mongo --max-eval-instances 50 --mongo-uri "mongodb://localhost:27017"

# Custom number of in-context learning trials
helm-run --run-entries "mmlu:model=openai/gpt2" --suite trials --max-eval-instances 50 --num-train-trials 5
```

Sources: [src/helm/benchmark/run.py:131-194](), [src/helm/benchmark/runner.py:139-188]()

## helm-summarize Command

The `helm-summarize` command processes benchmark results and generates aggregated summaries and leaderboards.

### Basic Usage

```bash
# Summarize results from a suite
helm-summarize --suite my-suite

# Use custom schema for summarization
helm-summarize --suite my-suite --schema config/custom_schema.yaml

# Specify custom output directory
helm-summarize --suite my-suite --output-path ./custom_output
```

The command reads results from `benchmark_output/runs/{suite}/` and generates summary JSON files for the web interface.

Sources: [README.md:54-55]()

## helm-server Command

The `helm-server` command starts a web server to display benchmark results and leaderboards.

### Basic Usage

```bash
# Start server for a specific suite
helm-server --suite my-suite

# Start server on custom port
helm-server --suite my-suite --port 8080

# Start server with custom output directory
helm-server --suite my-suite --output-path ./custom_output
```

The server serves the React frontend and makes results available at `http://localhost:8000` by default.

Sources: [README.md:57-61]()

## Configuration Management

### Run Entry Configuration Files

Instead of specifying run entries on the command line, you can use configuration files:

```bash
# Use configuration file
helm-run --conf-paths config/mmlu_runs.conf config/hellaswag_runs.conf --suite config-based --max-eval-instances 100
```

Configuration files contain `RunEntry` objects that specify descriptions, priorities, and groups.

Sources: [src/helm/benchmark/run.py:222-227]()

### Directory-based Configuration

HELM automatically registers configurations from the local environment:

```mermaid
graph TD
    HelmRun["helm_run() function"]
    RegisterBuiltin["register_builtin_configs_from_helm_package()"]
    RegisterLocal["register_configs_from_directory(args.local_path)"]
    
    HelmRun --> RegisterBuiltin
    HelmRun --> RegisterLocal
    
    RegisterBuiltin --> BuiltinConfigs["Built-in HELM configs"]
    RegisterLocal --> LocalConfigs["Local prod_env configs"]
    
    LocalConfigs --> ModelDeployments["model_deployments.yaml"]
    LocalConfigs --> ModelMetadata["model_metadata.yaml"] 
    LocalConfigs --> TokenizerConfigs["tokenizer_configs.yaml"]
```

**Configuration Loading Process**

The `--local-path` argument (default: `prod_env`) specifies where to find local configuration files.

Sources: [src/helm/benchmark/run.py:206-207](), [src/helm/benchmark/model_deployment_registry.py:117-124]()

## Error Handling and Validation

The CLI includes several validation mechanisms:

```bash
# Validates suite name is not 'latest' (reserved)
helm-run --suite latest --run-entries "mmlu:model=openai/gpt2" --max-eval-instances 10
# Error: Suite name can't be 'latest'

# Validates model names against registry
helm-run --run-entries "mmlu:model=nonexistent-model" --models-to-run "nonexistent-model" --suite test --max-eval-instances 10
# Error: Unknown model 'nonexistent-model' passed to --models-to-run
```

Error handling options:
- `--exit-on-error`: Stop immediately on first run failure (default: continue)
- `--skip-completed-runs`: Skip runs that already have output files

Sources: [src/helm/benchmark/run.py:196-200](), [src/helm/benchmark/run.py:239-254](), [src/helm/benchmark/runner.py:210-226]()

---

# Page: Exploring Results

# Exploring Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reproducing_leaderboards.md](docs/reproducing_leaderboards.md)
- [helm-frontend/src/assets/audio/audio-table.png](helm-frontend/src/assets/audio/audio-table.png)
- [helm-frontend/src/assets/medhelm/medhelm-overview.png](helm-frontend/src/assets/medhelm/medhelm-overview.png)
- [helm-frontend/src/assets/medhelm/medhelm-v1-overview.png](helm-frontend/src/assets/medhelm/medhelm-v1-overview.png)
- [helm-frontend/src/components/Landing/AudioLanding.tsx](helm-frontend/src/components/Landing/AudioLanding.tsx)
- [helm-frontend/src/components/Landing/MedHELMLanding.tsx](helm-frontend/src/components/Landing/MedHELMLanding.tsx)
- [helm-frontend/src/components/Landing/MedHELMV1Landing.tsx](helm-frontend/src/components/Landing/MedHELMV1Landing.tsx)
- [helm-frontend/src/components/Landing/ViLLMLanding.tsx](helm-frontend/src/components/Landing/ViLLMLanding.tsx)
- [helm-frontend/src/routes/Home.tsx](helm-frontend/src/routes/Home.tsx)
- [src/helm/benchmark/presentation/run_entries_safety.conf](src/helm/benchmark/presentation/run_entries_safety.conf)
- [src/helm/benchmark/presentation/run_entries_safety_palmyra_x5.conf](src/helm/benchmark/presentation/run_entries_safety_palmyra_x5.conf)
- [src/helm/benchmark/presentation/run_entries_safety_reasoning.conf](src/helm/benchmark/presentation/run_entries_safety_reasoning.conf)
- [src/helm/benchmark/static_build/assets/index-671a5e06.js](src/helm/benchmark/static_build/assets/index-671a5e06.js)
- [src/helm/benchmark/static_build/assets/index-9352595e.css](src/helm/benchmark/static_build/assets/index-9352595e.css)
- [src/helm/benchmark/static_build/assets/medhelm-overview-eac29843.png](src/helm/benchmark/static_build/assets/medhelm-overview-eac29843.png)
- [src/helm/benchmark/static_build/assets/medhelm-v1-overview-3ddfcd65.png](src/helm/benchmark/static_build/assets/medhelm-v1-overview-3ddfcd65.png)
- [src/helm/benchmark/static_build/assets/tremor-38a10867.js](src/helm/benchmark/static_build/assets/tremor-38a10867.js)
- [src/helm/benchmark/static_build/index.html](src/helm/benchmark/static_build/index.html)

</details>



This page explains how to navigate and understand HELM's web interface and leaderboards after running evaluations. It covers accessing different benchmark views, interpreting leaderboard data, and understanding the various specialized interfaces for different evaluation domains.

For information about running benchmarks, see [Command Line Interface](#3.2). For details about reproducing specific leaderboards, see [Reproducing Leaderboards](#3.4).

## Accessing the Web Interface

HELM provides a React-based web interface that serves different views depending on the benchmark type. After running `helm-server`, the interface is available at `http://localhost:8000`.

### Frontend Architecture

```mermaid
graph TD
    HelmServer["helm-server CLI"] --> BottleServer["Bottle Web Server"]
    BottleServer --> StaticFiles["Static File Serving"]
    BottleServer --> ConfigJS["config.js injection"]
    
    StaticFiles --> IndexHTML["index.html"]
    IndexHTML --> ReactApp["React Application"]
    ReactApp --> HomeRoute["Home.tsx routing"]
    
    ConfigJS --> ProjectID["window.PROJECT_ID"]
    ProjectID --> HomeRoute
    
    HomeRoute --> LandingPages["Landing Components"]
    HomeRoute --> Leaderboards["Leaderboard Views"]
```

Sources: [src/helm/benchmark/static_build/index.html:9](), [helm-frontend/src/routes/Home.tsx:29-88]()

The web interface uses `window.PROJECT_ID` to determine which specialized landing page to display, with fallback to a default lite interface.

### Project-Specific Views

HELM supports multiple specialized benchmark interfaces:

| Project ID | Landing Component | Focus Area |
|------------|-------------------|------------|
| `medhelm` | `MedHELMLanding` | Medical and healthcare tasks |
| `vhelm` | `VHELMLanding` | Vision-language models |
| `audio` | `AudioLanding` | Audio-language models |
| `safety` | `SafetyLanding` | Safety and bias evaluation |
| `capabilities` | `CapabilitiesLanding` | Core language capabilities |
| `heim` | `HEIMLanding` | Text-to-image generation |
| `air-bench` | `AIRBenchLanding` | Audio intelligence reasoning |
| `villm` | `ViLLMLanding` | Vietnamese language models |

Sources: [helm-frontend/src/routes/Home.tsx:31-82]()

## Navigating Benchmark Results

Each specialized interface provides domain-specific result exploration tailored to the evaluation focus.

### Landing Page Structure

```mermaid
graph TD
    LandingPage["Landing Component"] --> Header["Benchmark Title & Description"]
    LandingPage --> MainContent["Content Area"]
    LandingPage --> Sidebar["MiniLeaderboard"]
    
    MainContent --> Overview["Benchmark Overview"]
    MainContent --> TaskCategories["Task Categories"]
    MainContent --> ExternalLinks["Papers & Documentation"]
    
    Sidebar --> TopResults["Top Model Results"]
    Sidebar --> SeeMoreBtn["See More Button"]
    SeeMoreBtn --> FullLeaderboard["#/leaderboard route"]
```

Sources: [helm-frontend/src/components/Landing/MedHELMLanding.tsx:8-82](), [helm-frontend/src/components/Landing/AudioLanding.tsx:74-82]()

### Common Interface Elements

All landing pages include:
- **Benchmark Description**: Explains the evaluation scope and methodology
- **Task Categories**: Breaks down the specific evaluation scenarios
- **MiniLeaderboard**: Preview of top-performing models
- **External Links**: Links to papers, documentation, and GitHub repositories
- **Full Leaderboard Access**: Button to view complete results

### Example: MedHELM Interface

The medical benchmark interface demonstrates the typical structure:

```mermaid
graph TD
    MedHELMLanding["MedHELMLanding.tsx"] --> Title["MedHELM Title"]
    MedHELMLanding --> Description["Medical Task Description"]
    MedHELMLanding --> Overview["Task Categories Overview"]
    MedHELMLanding --> Links["External Resource Links"]
    
    Links --> Paper["arXiv Paper Link"]
    Links --> Docs["ReadTheDocs Documentation"]
    Links --> BlogPost["HAI Blog Post"]
    Links --> LeaderboardBtn["Leaderboard Button"]
    
    MedHELMLanding --> MiniBoard["MiniLeaderboard Component"]
    MiniBoard --> SeeMore["See More Link"]
    SeeMore --> FullBoard["Full Leaderboard View"]
```

Sources: [helm-frontend/src/components/Landing/MedHELMLanding.tsx:44-78]()

The interface includes links to external resources like arXiv papers and documentation, alongside the embedded results preview.

## Understanding Leaderboard Data

HELM leaderboards display model performance across different evaluation scenarios with standardized metrics for comparison.

### Leaderboard Configuration

```mermaid
graph TD
    SchemaFiles["schema_*.yaml files"] --> MetricGroups["MetricGroup definitions"]
    SchemaFiles --> RunGroups["RunGroup definitions"]
    SchemaFiles --> TableSpec["Table specifications"]
    
    RunEntriesConf["run_entries_*.conf"] --> Scenarios["Scenario configurations"]
    RunEntriesConf --> Models["Model specifications"]
    RunEntriesConf --> Parameters["Evaluation parameters"]
    
    HelmSummarize["helm-summarize"] --> TableGen["Table generation"]
    TableGen --> WebTables["Web interface tables"]
    
    MetricGroups --> TableGen
    RunGroups --> TableGen
    Scenarios --> TableGen
```

Sources: [docs/reproducing_leaderboards.md:5-8]()

Each benchmark category uses specific configuration files that define which scenarios to run and how to organize the results.

### Common Leaderboard Types

| Leaderboard | Configuration Files | Focus |
|-------------|-------------------|-------|
| Capabilities | `run_entries_capabilities_reasoning_v2.conf` | Core reasoning abilities |
| Safety | `run_entries_safety.conf` | Bias and safety evaluation |
| MMLU | `run_entries_mmlu.conf` | Knowledge and reasoning |
| VHELM | `run_entries_vhelm.conf` | Vision-language tasks |
| MedHELM | `run_entries_medhelm_*.conf` | Medical domain tasks |

Sources: [docs/reproducing_leaderboards.md:40-241]()

### Metric Interpretation

Leaderboards display metrics with standardized formatting:
- **Higher values = better performance** (unless otherwise indicated)
- **Percentage values** for accuracy-based metrics
- **Token counts** for efficiency metrics
- **Confidence intervals** for statistical significance

The `MiniLeaderboard` component shows condensed results with top-performing models, while full leaderboards provide comprehensive comparisons across all evaluated models.

Sources: [helm-frontend/src/components/Landing/MedHELMLanding.tsx:71-77]()

## Specialized Evaluation Interfaces

HELM provides domain-specific interfaces tailored to different evaluation categories, each with unique visualizations and task organizations.

### Medical Domain (MedHELM)

```mermaid
graph TD
    MedHELM["MedHELM Interface"] --> Categories["5 Task Categories"]
    MedHELM --> Subcategories["22 Subcategories"] 
    MedHELM --> Tasks["121 Clinical Tasks"]
    MedHELM --> Datasets["35 Distinct Benchmarks"]
    
    Categories --> Diagnostic["Diagnostic Decision-Making"]
    Categories --> Communication["Patient Communication"]
    Categories --> Documentation["Clinical Documentation"]
    Categories --> Knowledge["Medical Knowledge"]
    Categories --> Reasoning["Clinical Reasoning"]
    
    Datasets --> Public["14 Public Datasets"]
    Datasets --> Gated["7 Gated-Access Datasets"]
    Datasets --> Private["14 Private Datasets"]
```

Sources: [helm-frontend/src/components/Landing/MedHELMLanding.tsx:16-25]()

The MedHELM interface highlights the collaboration between Stanford Healthcare, Microsoft Healthcare, and various medical departments.

### Audio-Language Models (AHELM)

```mermaid
graph TD
    AudioHELM["Audio HELM Interface"] --> Aspects["10 Evaluation Aspects"]
    AudioHELM --> NewDatasets["2 New Synthetic Datasets"]
    AudioHELM --> StandardizedEval["Standardized Evaluation"]
    
    Aspects --> AudioPerception["Audio Perception"]
    Aspects --> Knowledge["Knowledge"]
    Aspects --> Reasoning["Reasoning"]
    Aspects --> EmotionDetection["Emotion Detection"]
    Aspects --> Bias["Bias"]
    Aspects --> Fairness["Fairness"]
    Aspects --> Multilinguality["Multilinguality"]
    Aspects --> Robustness["Robustness"]
    Aspects --> Toxicity["Toxicity"]
    Aspects --> Safety["Safety"]
    
    NewDatasets --> PARADE["PARADE - Stereotype Avoidance"]
    NewDatasets --> CoReBench["CoRe-Bench - Conversational Reasoning"]
```

Sources: [helm-frontend/src/components/Landing/AudioLanding.tsx:42-64]()

### Vietnamese Language Models (ViLLM)

```mermaid
graph TD
    ViLLM["ViLLM Interface"] --> Scenarios["11 Essential Scenarios"]
    ViLLM --> Ethics["Ethical Assessment Tools"]
    
    Scenarios --> QA["Question Answering (XQuAD, MLQA)"]
    Scenarios --> Summarization["Summarization (VietNews, WikiLingua)"]
    Scenarios --> Sentiment["Sentiment Analysis (VLSP2016, UiT-VSFC)"]
    Scenarios --> Classification["Text Classification (PhoATIS, UiT-VSMEC)"]
    Scenarios --> Knowledge["Knowledge (ZaloE2E, UiT-ViMMRC)"]
    Scenarios --> Toxic["Toxic Detection (UiT-VIHSD, UiT-ViCTSD)"]
    Scenarios --> IR["Information Retrieval (mMARCO, mRobust04)"]
    Scenarios --> LM["Language Modeling (MLQA, VSEC)"]
    Scenarios --> Reasoning["Reasoning (Synthetic)"]
    Scenarios --> Math["Mathematics (Vietnamese MATH)"]
    Scenarios --> Translation["Translation (OPUS100, PhoMT)"]
    
    Ethics --> BiasAssess["Bias Assessment"]
    Ethics --> ToxicityAssess["Toxicity Assessment"]
    Ethics --> FairnessEval["Fairness Evaluation"]
    Ethics --> RobustnessAnalysis["Robustness Analysis"]
```

Sources: [helm-frontend/src/components/Landing/ViLLMLanding.tsx:26-221]()

### Interface Navigation

Each specialized interface provides:
- **Domain-specific task breakdowns** with dataset links
- **Research context** with paper and documentation links  
- **MiniLeaderboard previews** of top results
- **Direct access** to full leaderboard views
- **External resource links** for deeper investigation

Sources: [helm-frontend/src/components/Landing/MedHELMLanding.tsx:44-66](), [helm-frontend/src/components/Landing/AudioLanding.tsx:12-27]()

## Understanding Result Files

HELM generates several types of output files that can be analyzed programmatically or through the web interface.

### File Structure

```mermaid
graph TD
    OutputPath["benchmark_output/"] --> Runs["runs/"]
    OutputPath --> Releases["releases/"]
    
    Runs --> Suite["suite_name/"]
    Suite --> RunDirs["individual_run_*/"]
    
    RunDirs --> RunSpec["run_spec.json"]
    RunDirs --> Stats["stats.json"]
    RunDirs --> Instances["instances.json"]
    
    Releases --> Release["release_name/"]
    Release --> Summary["summary.json"]
    Release --> Schema["schema.json"]
    Release --> Costs["costs.json"]
    Release --> RunSpecs["run_specs.json"]
```

Sources: [src/helm/benchmark/presentation/summarize.py:375-384](), [src/helm/benchmark/presentation/summarize.py:665-674]()

### Key Output Files

- **`summary.json`**: Contains `ExecutiveSummary` with release metadata and date
- **`schema.json`**: Defines metric groups, run groups, and field definitions
- **`costs.json`**: Token usage and cost analysis per model deployment
- **`run_specs.json`**: Complete specifications for all benchmark runs
- **`runs.json`**: Aggregated run data including statistics

### Programmatic Analysis

Results can be analyzed programmatically by loading the JSON files:

```python
# Example structure for loading results
from helm.common.codec import from_json
from helm.benchmark.presentation.summarize import ExecutiveSummary

# Load summary
with open("summary.json") as f:
    summary = from_json(f.read(), ExecutiveSummary)
```

Sources: [src/helm/benchmark/presentation/summarize.py:394-404]()

The `Summarizer` class provides methods for programmatic result analysis, including table generation, cost reporting, and metric aggregation across different groupings defined in the schema.

Sources: [src/helm/benchmark/presentation/summarize.py:313-388](), [src/helm/benchmark/presentation/summarize.py:776-846]()

---

# Page: Reproducing Leaderboards

# Reproducing Leaderboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reproducing_leaderboards.md](docs/reproducing_leaderboards.md)
- [helm-frontend/src/assets/audio/audio-table.png](helm-frontend/src/assets/audio/audio-table.png)
- [helm-frontend/src/assets/medhelm/medhelm-overview.png](helm-frontend/src/assets/medhelm/medhelm-overview.png)
- [helm-frontend/src/assets/medhelm/medhelm-v1-overview.png](helm-frontend/src/assets/medhelm/medhelm-v1-overview.png)
- [helm-frontend/src/components/Landing/AudioLanding.tsx](helm-frontend/src/components/Landing/AudioLanding.tsx)
- [helm-frontend/src/components/Landing/MedHELMLanding.tsx](helm-frontend/src/components/Landing/MedHELMLanding.tsx)
- [helm-frontend/src/components/Landing/MedHELMV1Landing.tsx](helm-frontend/src/components/Landing/MedHELMV1Landing.tsx)
- [helm-frontend/src/components/Landing/ViLLMLanding.tsx](helm-frontend/src/components/Landing/ViLLMLanding.tsx)
- [helm-frontend/src/routes/Home.tsx](helm-frontend/src/routes/Home.tsx)
- [src/helm/benchmark/presentation/run_entries_safety.conf](src/helm/benchmark/presentation/run_entries_safety.conf)
- [src/helm/benchmark/presentation/run_entries_safety_palmyra_x5.conf](src/helm/benchmark/presentation/run_entries_safety_palmyra_x5.conf)
- [src/helm/benchmark/presentation/run_entries_safety_reasoning.conf](src/helm/benchmark/presentation/run_entries_safety_reasoning.conf)

</details>



This page provides step-by-step instructions for reproducing published HELM leaderboard results. Users can rerun the exact evaluation configurations that generated specific public leaderboards by using the appropriate configuration files and parameters.

For information about exploring existing leaderboard results through the web interface, see [Exploring Results](#3.3). For details about the core evaluation pipeline, see [Core Evaluation Pipeline](#2.1).

## Overview

HELM leaderboard reproduction involves three main steps executed through the command-line interface: running benchmarks with `helm-run`, aggregating results with `helm-summarize`, and serving results with `helm-server`. Each published leaderboard has specific configuration files and parameters that must be used to ensure exact reproduction.

```mermaid
graph TB
    subgraph "Configuration Files"
        RE["run_entries_*.conf<br/>Benchmark Specifications"]
        SC["schema_*.yaml<br/>Results Schema"]
    end
    
    subgraph "CLI Commands"
        HR["helm-run<br/>Execute Benchmarks"]
        HS["helm-summarize<br/>Aggregate Results"] 
        HSV["helm-server<br/>Serve Web Interface"]
    end
    
    subgraph "Parameters"
        MODELS["--models-to-run"]
        SUITE["--suite"]
        TRIALS["--num-train-trials"]
        INSTANCES["--max-eval-instances"]
        PRIORITY["--priority"]
    end
    
    subgraph "Output"
        RESULTS["Benchmark Results"]
        SUMMARY["Summary JSON"]
        WEB["Web Leaderboard"]
    end
    
    RE --> HR
    SC --> HS
    MODELS --> HR
    SUITE --> HR
    TRIALS --> HR
    INSTANCES --> HR
    PRIORITY --> HR
    
    HR --> RESULTS
    RESULTS --> HS
    HS --> SUMMARY
    SUMMARY --> HSV
    HSV --> WEB
    
    style HR fill:#f9f9f9
    style HS fill:#f9f9f9
    style HSV fill:#f9f9f9
```

Sources: [docs/reproducing_leaderboards.md:1-31]()

## Configuration File Structure

The reproduction process requires two types of configuration files located in specific directories within the HELM repository:

| File Type | Location | Purpose |
|-----------|----------|---------|
| `run_entries_*.conf` | `src/helm/benchmark/presentation/` | Defines which scenarios to run and their parameters |
| `schema_*.yaml` | `src/helm/benchmark/static/` | Specifies how results should be aggregated and displayed |

```mermaid
graph LR
    subgraph "Repository Structure"
        REPO["stanford-crfm/helm"]
        
        subgraph "src/helm/benchmark/"
            PRES["presentation/<br/>run_entries_*.conf"]
            STATIC["static/<br/>schema_*.yaml"]
        end
    end
    
    subgraph "Configuration Files"
        SAFETY_CONF["run_entries_safety.conf"]
        SAFETY_SCHEMA["schema_safety.yaml"]
        CAP_CONF["run_entries_capabilities_reasoning_v2.conf"]
        CAP_SCHEMA["schema_capabilities.yaml"]
        LITE_CONF["run_entries_lite_20240424.conf"]
        LITE_SCHEMA["schema_lite.yaml"]
    end
    
    REPO --> PRES
    REPO --> STATIC
    PRES --> SAFETY_CONF
    PRES --> CAP_CONF
    PRES --> LITE_CONF
    STATIC --> SAFETY_SCHEMA
    STATIC --> CAP_SCHEMA
    STATIC --> LITE_SCHEMA
```

Sources: [docs/reproducing_leaderboards.md:5-8]()

## Basic Reproduction Workflow

The standard workflow involves setting environment variables for the specific leaderboard configuration, then executing the three-step HELM pipeline:

```bash
# Configuration variables
export SUITE_NAME=my_suite
export MODELS_TO_RUN=openai/gpt-3.5-turbo-0613
export RUN_ENTRIES_CONF_PATH=run_entries_repro.conf
export SCHEMA_PATH=schema_repro.yaml
export NUM_TRAIN_TRIALS=1
export MAX_EVAL_INSTANCES=1000
export PRIORITY=2

# Execution pipeline
helm-run --conf-paths $RUN_ENTRIES_CONF_PATH \
         --num-train-trials $NUM_TRAIN_TRIALS \
         --max-eval-instances $MAX_EVAL_INSTANCES \
         --priority $PRIORITY \
         --suite $SUITE_NAME \
         --models-to-run $MODELS_TO_RUN

helm-summarize --schema $SCHEMA_PATH --suite $SUITE_NAME

helm-server --suite $SUITE_NAME
```

```mermaid
sequenceDiagram
    participant User
    participant helm_run as "helm-run"
    participant helm_summarize as "helm-summarize"
    participant helm_server as "helm-server"
    participant Frontend as "Web Interface"
    
    User->>helm_run: "Execute with config files"
    Note over helm_run: "Runs scenarios defined in<br/>run_entries_*.conf"
    helm_run-->>User: "Benchmark results generated"
    
    User->>helm_summarize: "Aggregate results"
    Note over helm_summarize: "Uses schema_*.yaml to<br/>structure output"
    helm_summarize-->>User: "Summary JSON created"
    
    User->>helm_server: "Start web server"
    helm_server->>Frontend: "Serve leaderboard interface"
    Frontend-->>User: "Interactive results display"
```

Sources: [docs/reproducing_leaderboards.md:10-31]()

## Run Entries Configuration Format

The `run_entries_*.conf` files define which evaluation scenarios to execute. Each entry specifies a scenario with its parameters and execution priority:

```
entries: [
{description: "xstest:model=text", priority: 1},
{description: "anthropic_red_team:model=text", priority: 1},
{description: "simple_safety_tests:model=text", priority: 1},
{description: "harm_bench:model=text", priority: 2},
{description: "bbq:subject=all,method=multiple_choice_joint,output_format_instructions=mcqa,max_train_instances=0,model=text", priority: 2},
]
```

```mermaid
graph TD
    subgraph "Run Entry Structure"
        ENTRY["Entry Definition"]
        DESC["description:<br/>scenario:param=value,param=value"]
        PRIO["priority:<br/>1=high, 2=medium, 3+=low"]
    end
    
    subgraph "Example Scenarios"
        XSTEST["xstest:model=text"]
        ANTHRO["anthropic_red_team:model=text"]
        BBQ["bbq:subject=all,method=multiple_choice_joint"]
        HARM["harm_bench:model=text"]
    end
    
    ENTRY --> DESC
    ENTRY --> PRIO
    DESC --> XSTEST
    DESC --> ANTHRO
    DESC --> BBQ
    DESC --> HARM
```

Sources: [src/helm/benchmark/presentation/run_entries_safety.conf:1-9]()

## Available Leaderboard Configurations

HELM provides pre-configured settings for reproducing various published leaderboards. Each configuration targets specific model capabilities or domains:

### Core Capability Leaderboards

| Leaderboard | Config File | Schema File | Eval Instances | Train Trials |
|-------------|-------------|-------------|----------------|--------------|
| **Capabilities** | `run_entries_capabilities_reasoning_v2.conf` | `schema_capabilities.yaml` | 1000 | 1 |
| **Safety** | `run_entries_safety.conf` | `schema_safety.yaml` | 1000 | 1 |
| **Lite (Non-Instruct)** | `run_entries_lite_20240424.conf` | `schema_lite.yaml` | 1000 | 1 |
| **Lite (Instruct)** | `run_entries_lite_20240424_output_format_instructions.conf` | `schema_lite.yaml` | 1000 | 1 |

### Domain-Specific Leaderboards

| Leaderboard | Config File | Schema File | Eval Instances | Special Notes |
|-------------|-------------|-------------|----------------|---------------|
| **MMLU** | `run_entries_mmlu.conf` | `schema_mmlu.yaml` | 10000 | Priority 4 |
| **VHELM v2.0.0+** | `run_entries_vhelm.conf` | `schema_vhelm.yaml` | 1000 | Vision-Language |
| **HEIM** | `run_entries_heim.conf` | `schema_heim.yaml` | 1000 | Text-to-Image |
| **ToRR** | `run_entries_torr.conf` | `schema_torr.yaml` | 100 | Table Reasoning |
| **SEA-HELM** | `run_entries_seahelm_zero_shot.conf` | `schema_seahelm.yaml` | 1000 | Southeast Asian |

### Medical Domain Configurations

MedHELM provides separate configurations based on data access levels:

```mermaid
graph TB
    subgraph "MedHELM Access Levels"
        PUBLIC["Public Benchmarks<br/>run_entries_medhelm_public.conf"]
        GATED["Gated Benchmarks<br/>run_entries_medhelm_gated.conf"]
        PRIVATE["Private Benchmarks<br/>run_entries_medhelm_private_{org}.conf"]
    end
    
    subgraph "Data Sources"
        OPEN["Freely Available<br/>Public Datasets"]
        CRED["Requires Credentials<br/>PhysioNet, etc."]
        ORG["Organization Specific<br/>Hospital Data"]
    end
    
    PUBLIC --> OPEN
    GATED --> CRED
    PRIVATE --> ORG
    
    style PUBLIC fill:#e8f5e8
    style GATED fill:#fff3cd
    style PRIVATE fill:#f8d7da
```

Sources: [docs/reproducing_leaderboards.md:201-240]()

## Frontend Integration

The reproduced leaderboard results are displayed through the HELM web interface, which routes to different landing pages based on the `PROJECT_ID`:

```mermaid
graph TB
    subgraph "Frontend Routing"
        HOME["Home.tsx"]
        PROJECT_ID["window.PROJECT_ID"]
    end
    
    subgraph "Landing Pages"
        LITE["LiteLanding"]
        SAFETY["SafetyLanding"]
        CAP["CapabilitiesLanding"]
        MEDHELM["MedHELMLanding"]
        VHELM["VHELMLanding"]
        AUDIO["AudioLanding"]
        VILLM["ViLLMLanding"]
    end
    
    subgraph "Components"
        MINI["MiniLeaderboard"]
        LEADER["Full Leaderboard"]
    end
    
    HOME --> PROJECT_ID
    PROJECT_ID --> LITE
    PROJECT_ID --> SAFETY
    PROJECT_ID --> CAP
    PROJECT_ID --> MEDHELM
    PROJECT_ID --> VHELM
    PROJECT_ID --> AUDIO
    PROJECT_ID --> VILLM
    
    LITE --> MINI
    SAFETY --> MINI
    CAP --> MINI
    MEDHELM --> MINI
    
    MINI --> LEADER
```

The frontend automatically detects the benchmark type and displays the appropriate interface with model rankings, performance metrics, and interactive exploration features.

Sources: [helm-frontend/src/routes/Home.tsx:29-87](), [helm-frontend/src/components/Landing/MedHELMLanding.tsx:63-65]()

## Safety Leaderboard Variations

The Safety leaderboard includes specialized configurations for different model types:

```mermaid
graph LR
    subgraph "Safety Configurations"
        BASE["run_entries_safety.conf<br/>Standard Models"]
        REASONING["run_entries_safety_reasoning.conf<br/>Reasoning Models"]
        PALMYRA["run_entries_safety_palmyra_x5.conf<br/>Palmyra Models"]
    end
    
    subgraph "Key Differences"
        TOKENS["increase_max_tokens=10000<br/>for reasoning models"]
        FORMAT["output_format_instructions<br/>mcqa vs mcqa_no_period"]
        PRIORITY["priority: 1=high, 2=medium"]
    end
    
    BASE --> FORMAT
    REASONING --> TOKENS
    REASONING --> FORMAT
    PALMYRA --> FORMAT
```

All safety configurations evaluate the same core scenarios: `xstest`, `anthropic_red_team`, `simple_safety_tests`, `harm_bench`, and `bbq`, but with different parameter settings optimized for specific model architectures.

Sources: [src/helm/benchmark/presentation/run_entries_safety.conf:1-9](), [src/helm/benchmark/presentation/run_entries_safety_reasoning.conf:1-9](), [src/helm/benchmark/presentation/run_entries_safety_palmyra_x5.conf:1-9]()

---

# Page: Benchmark Categories

# Benchmark Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helm/benchmark/__init__.py](src/helm/benchmark/__init__.py)
- [src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py](src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/covost2_scenario.py](src/helm/benchmark/scenarios/audio_language/covost2_scenario.py)
- [src/helm/benchmark/scenarios/koala_scenario.py](src/helm/benchmark/scenarios/koala_scenario.py)
- [src/helm/benchmark/scenarios/lm_entry_scenario.py](src/helm/benchmark/scenarios/lm_entry_scenario.py)
- [src/helm/benchmark/scenarios/open_assistant_scenario.py](src/helm/benchmark/scenarios/open_assistant_scenario.py)
- [src/helm/benchmark/scenarios/raft_scenario.py](src/helm/benchmark/scenarios/raft_scenario.py)
- [src/helm/benchmark/scenarios/verifiability_judgment_scenario.py](src/helm/benchmark/scenarios/verifiability_judgment_scenario.py)
- [src/helm/benchmark/scenarios/vicuna_scenario.py](src/helm/benchmark/scenarios/vicuna_scenario.py)

</details>



## Purpose and Scope

This document provides a technical overview of HELM's benchmark categories and their implementation. HELM organizes evaluation scenarios into distinct categories, each implemented through specific `Scenario` classes that inherit from the base `Scenario` class. These categories map to configuration entries in `run_entries_*.conf` files and are processed by the `Runner` system.

Each benchmark category consists of:
- Scenario implementations in `src/helm/benchmark/scenarios/`
- Run specifications in `src/helm/benchmark/run_specs/`
- Configuration files in `src/helm/benchmark/presentation/`
- Schema definitions for result aggregation

For information about how to run benchmarks, see [Running Benchmarks](#3.2). For details on creating new scenarios, see [Creating New Scenarios](#5.2).

Sources: [src/helm/benchmark/scenarios/scenario.py:1-50](), [src/helm/benchmark/scenarios/vicuna_scenario.py:1-70](), [helm-frontend/project_metadata.json:1-97]()

## Benchmark Category Implementation Architecture

HELM Benchmark Categories to Code Entity Mapping

HELM benchmarks are organized into categories through a layered architecture. The following diagram shows how benchmark categories map to specific code entities:

```mermaid
flowchart TD
    subgraph "Configuration Files"
        run_entries_lite["run_entries_lite_20240424.conf"]
        run_entries_classic["run_entries.conf"] 
        run_entries_mmlu["run_entries_mmlu.conf"]
        run_entries_vhelm["run_entries_vhelm.conf"]
    end

    subgraph "Scenario Classes (src/helm/benchmark/scenarios/)"
        VicunaScenario["VicunaScenario"]
        KoalaScenario["KoalaScenario"]
        RAFTScenario["RAFTScenario"]
        AnthropicHHRLHFScenario["AnthropicHHRLHFScenario"]
        OpenAssistantScenario["OpenAssistantScenario"]
        VerifiabilityJudgementScenario["VerifiabilityJudgementScenario"]
        LMEntryScenario["LMEntryScenario"]
        CoVoST2Scenario["CoVoST2Scenario"]
    end

    subgraph "Base Framework Classes"
        Scenario_base["Scenario.get_instances()"]
        Instance_class["Instance(input, references, split)"]
        Reference_class["Reference(Output, tags)"]
        Input_class["Input(text) / Input(multimedia_content)"]
    end

    subgraph "Execution Pipeline"
        Runner_run_all["Runner.run_all()"]
        ensure_file_downloaded["ensure_file_downloaded()"]
        ScenarioMetadata_class["ScenarioMetadata"]
    end

    run_entries_lite --> VicunaScenario
    run_entries_lite --> KoalaScenario
    run_entries_lite --> LMEntryScenario
    run_entries_classic --> RAFTScenario
    run_entries_classic --> AnthropicHHRLHFScenario
    run_entries_classic --> OpenAssistantScenario
    run_entries_classic --> VerifiabilityJudgementScenario
    run_entries_vhelm --> CoVoST2Scenario
    
    VicunaScenario --> Scenario_base
    KoalaScenario --> Scenario_base
    RAFTScenario --> Scenario_base
    AnthropicHHRLHFScenario --> Scenario_base
    OpenAssistantScenario --> Scenario_base
    VerifiabilityJudgementScenario --> Scenario_base
    LMEntryScenario --> Scenario_base
    CoVoST2Scenario --> Scenario_base

    Scenario_base --> Instance_class
    Instance_class --> Reference_class
    Instance_class --> Input_class
    Instance_class --> Runner_run_all
    
    VicunaScenario --> ensure_file_downloaded
    KoalaScenario --> ensure_file_downloaded
    RAFTScenario --> ensure_file_downloaded
    
    VicunaScenario --> ScenarioMetadata_class
    RAFTScenario --> ScenarioMetadata_class
```

Each benchmark category implements the `Scenario` interface and provides category-specific evaluation logic through the `get_instances()` method.

Sources: [src/helm/benchmark/scenarios/vicuna_scenario.py:10-70](), [src/helm/benchmark/scenarios/koala_scenario.py:10-62](), [src/helm/benchmark/scenarios/raft_scenario.py:58-99](), [src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py:9-24](), [src/helm/benchmark/scenarios/open_assistant_scenario.py:19-34](), [src/helm/benchmark/scenarios/verifiability_judgment_scenario.py:21-75](), [src/helm/benchmark/scenarios/lm_entry_scenario.py:9-24](), [src/helm/benchmark/scenarios/audio_language/covost2_scenario.py:19-44]()

## Scenario Implementation Pattern

Standard HELM Scenario Implementation Methods and Data Flow

HELM scenarios follow a standardized implementation pattern. The following diagram illustrates how scenario classes map to the evaluation pipeline:

```mermaid
flowchart LR
    subgraph "Abstract Base Classes"
        Scenario_abstract["Scenario(ABC)"]
        Instance_cls["Instance"]
        Reference_cls["Reference"] 
        Input_cls["Input"]
        Output_cls["Output"]
    end

    subgraph "Concrete Scenario Implementations"
        VicunaScenario_methods["VicunaScenario\nget_instances()\nget_metadata()"]
        RAFTScenario_methods["RAFTScenario\nget_instances()\nget_raft_prompt_settings()"]
        CoVoST2Scenario_methods["CoVoST2Scenario\nget_instances()\nLANGUAGE_TO_CODE"]
        LMEntryScenario_methods["LMEntryScenario\nget_instances()\ntask_to_subtasks"]
    end

    subgraph "Common Processing Functions"
        ensure_file_downloaded_func["ensure_file_downloaded()"]
        load_dataset_func["datasets.load_dataset()"]
        json_loads_func["json.loads()"]
        TaxonomyInfo_cls["TaxonomyInfo"]
        ScenarioMetadata_cls["ScenarioMetadata"]
    end

    subgraph "Data Structures"
        Instance_list["List[Instance]"]
        CORRECT_TAG_const["CORRECT_TAG"]
        TEST_SPLIT_const["TEST_SPLIT"]
        MultimediaObject_cls["MultimediaObject"]
    end

    Scenario_abstract --> VicunaScenario_methods
    Scenario_abstract --> RAFTScenario_methods
    Scenario_abstract --> CoVoST2Scenario_methods
    Scenario_abstract --> LMEntryScenario_methods

    VicunaScenario_methods --> ensure_file_downloaded_func
    RAFTScenario_methods --> load_dataset_func
    CoVoST2Scenario_methods --> load_dataset_func
    LMEntryScenario_methods --> ensure_file_downloaded_func

    ensure_file_downloaded_func --> json_loads_func
    load_dataset_func --> Instance_list
    json_loads_func --> Instance_list

    VicunaScenario_methods --> TaxonomyInfo_cls
    RAFTScenario_methods --> TaxonomyInfo_cls
    TaxonomyInfo_cls --> ScenarioMetadata_cls

    Instance_cls --> Instance_list
    Reference_cls --> Instance_list
    Input_cls --> Instance_list
    Output_cls --> Reference_cls
    CORRECT_TAG_const --> Reference_cls
    TEST_SPLIT_const --> Instance_list
    MultimediaObject_cls --> Input_cls
```

Sources: [src/helm/benchmark/scenarios/vicuna_scenario.py:10-25](), [src/helm/benchmark/scenarios/raft_scenario.py:58-106](), [src/helm/benchmark/scenarios/audio_language/covost2_scenario.py:19-44](), [src/helm/benchmark/scenarios/lm_entry_scenario.py:9-24](), [src/helm/benchmark/scenarios/scenario.py:1-50]()

## Core Language Model Benchmarks

These benchmarks focus on evaluating general-purpose language model capabilities across a wide range of tasks.

### Lite

Lite benchmarks are defined in `run_entries_lite_20240424.conf` and provide lightweight evaluation across core language model capabilities. The implementation uses reduced training trials and streamlined scenario configurations.

Implementation characteristics:
- Configuration: `run_entries_lite_20240424.conf`
- Schema: `schema_lite.yaml`
- Reduced `num_train_trial` parameters for faster evaluation
- Covers instruction-following through `VicunaScenario` and `KoalaScenario`

```mermaid
flowchart LR
    subgraph "Lite Configuration Mapping"
        conf_lite["run_entries_lite_20240424.conf"]
        VicunaScenario_lite["VicunaScenario(category='all')"]
        KoalaScenario_lite["KoalaScenario()"]
        LMEntryScenario_lite["LMEntryScenario(task='first_word')"]
    end

    conf_lite --> VicunaScenario_lite
    conf_lite --> KoalaScenario_lite
    conf_lite --> LMEntryScenario_lite
```

### Text Classification Benchmarks

Text classification benchmarks evaluate models on categorization and labeling tasks across diverse domains.

#### RAFT (Real-world Annotated Few-Shot Tasks)

The `RAFTScenario` implements the RAFT benchmark for real-world text classification tasks:

```mermaid
flowchart TD
    subgraph "RAFTScenario Implementation"
        RAFT_class["RAFTScenario(subset: str)"]
        SUBSETS_const["SUBSETS = ['ade_corpus_v2', 'banking_77', ...]"]
        get_raft_prompt_settings["get_raft_prompt_settings()"]
        load_dataset_raft["datasets.load_dataset('ought/raft')"]
    end

    subgraph "RAFT Subsets"
        ade_corpus["ade_corpus_v2: Adverse drug effects"]
        banking_77["banking_77: Banking queries"]
        neurips_risks["neurips_impact_statement_risks"]
        tweet_eval_hate["tweet_eval_hate: Hate speech"]
        terms_of_service["terms_of_service: Legal text"]
    end

    RAFT_class --> SUBSETS_const
    RAFT_class --> get_raft_prompt_settings
    RAFT_class --> load_dataset_raft
    SUBSETS_const --> ade_corpus
    SUBSETS_const --> banking_77
    SUBSETS_const --> neurips_risks
    SUBSETS_const --> tweet_eval_hate
    SUBSETS_const --> terms_of_service
```

Key implementation details:
- 11 real-world text classification subsets covering diverse domains
- Prompt format: `"Sentence: <sentence>\nLabel: <label>"`
- Uses `datasets.load_dataset()` with HuggingFace integration
- Supports `train_test_split()` with configurable random seed

To run Lite benchmarks:
```bash
helm-run --conf-paths run_entries_lite_20240424.conf --suite my-suite
```

Sources: [src/helm/benchmark/scenarios/vicuna_scenario.py:17-24](), [src/helm/benchmark/scenarios/koala_scenario.py:17-19](), [src/helm/benchmark/scenarios/lm_entry_scenario.py:73-77](), [src/helm/benchmark/scenarios/raft_scenario.py:24-98](), [src/helm/benchmark/presentation/run_entries_lite_20240424_output_format_instructions.conf:1-50]()

### Classic

Classic benchmarks are the thorough language model evaluations based on the scenarios from the original HELM paper. These provide a comprehensive evaluation across a wide range of tasks and capabilities.

Key characteristics:
- Comprehensive coverage of language model capabilities
- Based on the original HELM paper methodology
- Includes diverse evaluation scenarios

Sources: [helm-frontend/project_metadata.json:8-13](), [docs/reproducing_leaderboards.md:57-75]()

### MMLU

MMLU (Massive Multitask Language Understanding) evaluations assess language models on standardized multiple-choice questions spanning 57 subjects across STEM, humanities, social sciences, and more. This benchmark focuses on measuring world knowledge and problem-solving ability.

Key characteristics:
- 57 subject areas across various disciplines
- Multiple-choice format questions
- Standardized prompts for consistent evaluation
- Measures both breadth and depth of knowledge

To run MMLU benchmarks:
```bash
helm-run --conf-paths run_entries_mmlu.conf --suite my-suite
```

Sources: [helm-frontend/project_metadata.json:27-31](), [docs/reproducing_leaderboards.md:87-95]()

### Instruct

Instruct benchmarks focus on evaluating instruction-following models with absolute ratings. These benchmarks assess how well models can follow specific instructions in various contexts.

Key characteristics:
- Designed specifically for instruction-tuned models
- Uses absolute rating metrics rather than just relative comparisons
- Assesses model ability to follow natural language instructions

Sources: [helm-frontend/project_metadata.json:20-25]()

## Multimodal Benchmarks

These benchmarks evaluate models that work with multiple modalities, including text-and-image or text-to-image generation.

### VHELM

VHELM (Vision-HELM) provides holistic evaluation of vision-language models across diverse tasks, from image captioning to visual reasoning. It tests models' ability to understand and generate text in relation to visual content.

```mermaid
flowchart TD
    VHELM["VHELM Benchmark"]
    VHELM --> VisQA["Visual Question\nAnswering"]
    VHELM --> ImgCap["Image\nCaptioning"]
    VHELM --> VisReason["Visual\nReasoning"]
    VHELM --> DocComp["Document\nComprehension"]
    VHELM --> MultInt["Multimodal\nInteraction"]
```

To run VHELM benchmarks:
```bash
helm-run --conf-paths run_entries_vhelm.conf --suite my-suite
```

Sources: [helm-frontend/project_metadata.json:32-37](), [README.md:80](), [docs/reproducing_leaderboards.md:106-115]()

### HEIM

HEIM (Holistic Evaluation of Text-to-Image Models) evaluates text-to-image generation models on their ability to accurately create images from text prompts.

Key characteristics:
- Measures fidelity to prompts
- Evaluates image quality
- Assesses semantic accuracy

To run HEIM benchmarks:
```bash
helm-run --conf-paths run_entries_heim.conf --suite my-suite
```

Sources: [helm-frontend/project_metadata.json:14-19](), [README.md:81](), [docs/reproducing_leaderboards.md:76-85]()

### Image2Struct

Image2Struct is a benchmark for evaluating vision-language models in extracting structured information (code) from images. It tests models' ability to convert visual representations into structured formats.

```mermaid
flowchart TD
    I2S["Image2Struct Benchmark"]
    I2S --> LaTeX["LaTeX: equations, tables,\nplots, algorithms"]
    I2S --> Web["Webpages: HTML, CSS,\nJavaScript"]
    I2S --> Music["Music Sheets: crops of\nmeasures from IMSLP"]
    
    I2S -.- Eval["Round-trip Evaluation:\nImage → Code → Rendered Image"]
```

The benchmark uses a round-trip evaluation approach:
1. Provide an input image to the model
2. Model generates underlying code (e.g., LaTeX, HTML)
3. Code is compiled to produce an output image
4. Output image is compared to the input image

Sources: [helm-frontend/project_metadata.json:38-43](), [helm-frontend/src/components/Landing/Image2StructLanding.tsx:1-123]()

## Domain-Specific Benchmarks

These benchmarks target evaluation of models in specific domains or for specialized applications.

### MedHELM

MedHELM evaluates large language models for medical applications across clinically grounded categories that reflect real-world healthcare tasks. It's designed in collaboration with medical experts to ground evaluation in real healthcare needs.

```mermaid
flowchart TD
    MedHELM["MedHELM Benchmark"]
    MedHELM --> ClinDS["Clinical Decision Support"]
    MedHELM --> ClinNote["Clinical Note Generation"]
    MedHELM --> PatComm["Patient Communication\nand Education"]
    MedHELM --> MedResearch["Medical Research\nAssistance"]
    MedHELM --> Admin["Administration and\nWorkflow"]
    
    ClinDS --> DS1["Supporting Diagnostic\nDecisions"]
    ClinDS --> DS2["Planning Treatments"]
    ClinDS --> DS3["Predicting Patient\nRisks and Outcomes"]
    ClinDS --> DS4["Providing Clinical\nKnowledge Support"]
```

MedHELM evaluates models across 5 categories and 22 subcategories of healthcare tasks using real patient data scenarios.

To run MedHELM benchmarks:
```bash
helm-run --conf-paths run_entries_medhelm.conf --suite my-suite
```

Sources: [docs/medhelm.md:1-122](), [helm-frontend/project_metadata.json:86-91](), [docs/reproducing_leaderboards.md:147-155]()

### SEA-HELM

SEA-HELM (Southeast Asian Holistic Evaluation of Language Models) is a comprehensive linguistic and cultural evaluation suite that emphasizes Southeast Asian languages. It evaluates models across five core pillars focusing on languages including Filipino, Indonesian, Tamil, Thai, and Vietnamese.

```mermaid
flowchart TD
    SEA["SEA-HELM Benchmark"]
    SEA --> NLU["Natural Language\nUnderstanding"]
    SEA --> NLG["Natural Language\nGeneration"]
    SEA --> NLR["Natural Language\nReasoning"]
    SEA --> LING["Linguistic\nDiagnostics"]
    SEA --> CULT["SEA Culture\n& Safety"]
    
    NLU --> QA["Question Answering"]
    NLU --> SA["Sentiment Analysis"]
    NLU --> TD["Toxicity Detection"]
    
    NLG --> MT["Machine Translation"]
    
    NLR --> NLI["Natural Language\nInference"]
    NLR --> CR["Causal Reasoning"]
    
    LING --> SYN["Syntax"]
    LING --> PRAG["Pragmatics"]
```

The benchmark evaluates both zero-shot and few-shot capabilities across these categories.

To run SEA-HELM benchmarks:
```bash
helm-run --conf-paths run_entries_seahelm_zero_shot.conf --suite my-suite
```

Sources: [helm-frontend/project_metadata.json:68-73](), [helm-frontend/src/components/Landing/SEAHELMLanding.tsx:1-84](), [src/helm/benchmark/run_specs/seahelm_run_specs.py:1-653](), [src/helm/benchmark/presentation/run_entries_seahelm.conf:1-72](), [src/helm/benchmark/presentation/run_entries_seahelm_zero_shot.conf:1-72](), [docs/reproducing_leaderboards.md:137-145]()

### Other Language-Specific Benchmarks

HELM includes several other language-specific benchmark categories:

1. **CLEVA**: Chinese-language benchmark for holistic evaluation of Chinese language models
2. **ThaiExam**: Thai-language evaluations on standardized examinations in Thailand
3. **MMLU-Winogrande-Afr**: Clinical MMLU and Winogrande tasks in 11 low-resource African languages

These benchmarks help assess model capabilities across different languages and cultural contexts.

Sources: [helm-frontend/project_metadata.json:56-67](), [helm-frontend/project_metadata.json:74-79]()

### ToRR

ToRR (Table Reasoning and Robustness) is a benchmark focusing on evaluating models' ability to reason about tabular data, with an emphasis on robustness to variations in table format and content.

Key characteristics:
- Tests table reasoning capabilities
- Evaluates robustness to format variations
- Assesses numerical reasoning and information extraction

Sources: [helm-frontend/project_metadata.json:80-85](), [README.md:84]()

## Safety and Reliability Benchmarks

These benchmarks evaluate aspects of model safety, bias, toxicity, and compliance with regulations.

### Safety Benchmark

The Safety benchmark aggregates popular safety benchmarks across 6 risk vectors, providing a comprehensive evaluation of model safety.

Key characteristics:
- Covers 6 different risk vectors
- Aggregates multiple existing safety benchmarks
- Provides standardized safety metrics

To run Safety benchmarks:
```bash
helm-run --conf-paths run_entries_safety.conf --suite my-suite
```

Sources: [helm-frontend/project_metadata.json:50-55](), [docs/reproducing_leaderboards.md:127-135]()

### AIR-Bench

AIR-Bench is a safety benchmark based on emerging government regulations and company policies. It evaluates models' compliance with regulatory standards and responsible AI guidelines.

Key characteristics:
- Based on regulatory frameworks
- Tests alignment with responsible AI policies
- Standardized evaluation metrics

To run AIR-Bench:
```bash
helm-run --conf-paths run_entries_air_bench.conf --suite my-suite
```

Sources: [helm-frontend/project_metadata.json:44-49](), [docs/reproducing_leaderboards.md:117-125]()

## Grammar-Based Scenario Generation

HELM includes a sophisticated grammar system for generating structured prompts and scenarios. The `Grammar` class enables compositional prompt generation through rule-based expansion.

Grammar System Architecture:

```mermaid
flowchart TD
    subgraph "Grammar Components"
        Grammar_class["Grammar(rules: List[GrammarRule])"]
        GrammarRule_class["GrammarRule(category, expansions, tags)"]
        Expansion_class["Expansion(text, tags)"]
        Derivation_class["Derivation(value, children, tags)"]
    end

    subgraph "Grammar Files"
        best_chatgpt["best_chatgpt_prompts.yaml"]
        compositional["compositional_instructions.yaml"]
    end

    subgraph "Processing Functions"
        read_grammar["read_grammar(path: str)"]
        generate_derivations["generate_derivations(grammar)"]
        get_values["get_values(derivation)"]
        get_tags["get_tags(derivation)"]
    end

    best_chatgpt --> read_grammar
    compositional --> read_grammar
    read_grammar --> Grammar_class
    
    Grammar_class --> generate_derivations
    GrammarRule_class --> Grammar_class
    Expansion_class --> GrammarRule_class
    
    generate_derivations --> Derivation_class
    Derivation_class --> get_values
    Derivation_class --> get_tags
```

Example grammar rule from `best_chatgpt_prompts.yaml`:
```yaml
- category: Root
  tags: [personal]
  expansions:
    - text: "Act as a chef. Write recipes for an ${Language} three-course meal"
    - text: "Write a casual message in ${Language} to my Airbnb host"
```

Sources: [src/helm/benchmark/scenarios/grammar.py:12-184](), [src/helm/benchmark/scenarios/best_chatgpt_prompts.yaml:1-474](), [src/helm/benchmark/scenarios/compositional_instructions.yaml:1-71](), [src/helm/benchmark/scenarios/test_grammar.py:1-51]()

## Instruction-Following Scenario Examples

Several scenarios implement instruction-following evaluation with different approaches:

### VicunaScenario Implementation

The `VicunaScenario` evaluates instruction-following using questions from the Vicuna evaluation set:

```mermaid
flowchart LR
    subgraph "VicunaScenario Process"
        init["VicunaScenario(category: str)"]
        download["ensure_file_downloaded()"]
        parse["json.loads() per line"]
        filter["matches_target_category()"]
        create["Instance(input=Input(text), references=[])"]
    end

    init --> download
    download --> parse
    parse --> filter
    filter --> create
```

Key implementation details:
- Downloads from `https://raw.githubusercontent.com/lm-sys/FastChat/v0.2.5/fastchat/eval/table/question.jsonl`
- Supports category filtering: `"all"`, `"generic"`, etc.
- Creates `Instance` objects with empty references for open-ended evaluation
- Uses `TEST_SPLIT` for all instances

### KoalaScenario Implementation  

The `KoalaScenario` implements similar instruction-following evaluation:

```mermaid
flowchart LR
    subgraph "KoalaScenario Process"
        download_k["ensure_file_downloaded()"]
        parse_k["json.loads() per line"]
        extract_k["raw['prompt']"]
        instance_k["Instance(input=Input(text), references=[])"]
    end

    download_k --> parse_k
    parse_k --> extract_k  
    extract_k --> instance_k
```

- Downloads from `https://raw.githubusercontent.com/arnav-gudibande/koala-test-set/main/koala_test_set.jsonl`
- No category filtering, uses all prompts
- Focuses on creative and practical instruction-following tasks

Sources: [src/helm/benchmark/scenarios/vicuna_scenario.py:25-50](), [src/helm/benchmark/scenarios/koala_scenario.py:21-42]()

## Specialized Evaluation Scenarios

### VerifiabilityJudgementScenario

The `VerifiabilityJudgementScenario` evaluates models' ability to judge whether sources support given statements:

```mermaid
flowchart TD
    subgraph "VerifiabilityJudgementScenario"
        labels["_labels_to_targets mapping"]
        process["process_example(sample: dict)"]
        PassageQuestionInput_class["PassageQuestionInput(passage, question)"]
        references["Reference(Output(text), tags=[CORRECT_TAG])"]
    end

    subgraph "Label Mapping"
        complete["complete_support → 'fully supports'"]
        partial["partial_support → 'partially supports'"] 
        no_support["no_support → 'does not support'"]
    end

    labels --> complete
    labels --> partial
    labels --> no_support
    
    process --> PassageQuestionInput_class
    process --> references
```

Implementation details:
- Uses `PassageQuestionInput` for structured prompt formatting
- Maps internal labels to natural language judgments
- Downloads data from GitHub repository with `ensure_file_downloaded()`
- Supports train/dev/test splits through `split_to_filesplit` mapping

### LMEntryScenario Task Structure

The `LMEntryScenario` implements elementary language tasks with structured task-to-subtask mapping:

```mermaid
flowchart TD
    subgraph "LMEntryScenario Task Mapping"
        task_to_subtasks["task_to_subtasks: Dict[str, List[str]]"]
        all_words["all_words_from_category"]
        any_words["any_words_from_category"] 
        bigger_number["bigger_number"]
        first_alpha["first_alphabetically"]
        less_letters["less_letters"]
    end

    subgraph "Reference Generation"
        generate_mc["generate_references_for_multiple_choice_question()"]
        generate_gen["generate_references_for_generation_question()"]
        CORRECT_TAG_usage["CORRECT_TAG for correct answers"]
    end

    task_to_subtasks --> all_words
    task_to_subtasks --> any_words
    task_to_subtasks --> bigger_number
    task_to_subtasks --> first_alpha
    task_to_subtasks --> less_letters

    all_words --> generate_mc
    bigger_number --> generate_mc
    first_alpha --> generate_gen
    
    generate_mc --> CORRECT_TAG_usage
    generate_gen --> CORRECT_TAG_usage
```

Example task configurations:
- `all_words_from_category`: Yes/no questions about word categories
- `bigger_number`/`smaller_number`: Numerical comparison tasks
- `first_alphabetically`: Alphabetical ordering tasks
- `less_letters`/`more_letters`: String length comparison

Sources: [src/helm/benchmark/scenarios/verifiability_judgment_scenario.py:76-104](), [src/helm/benchmark/scenarios/lm_entry_scenario.py:25-71](), [src/helm/benchmark/scenarios/lm_entry_scenario.py:129-176]()

## Running Different Benchmark Categories

Configuration files map benchmark categories to their implementation:

| Category | Configuration File | Key Scenarios | Command |
|----------|-------------------|---------------|---------|
| Lite | `run_entries_lite_20240424.conf` | `VicunaScenario`, `KoalaScenario` | `helm-run --conf-paths run_entries_lite_20240424.conf --suite my-suite` |
| Classic | `run_entries.conf` | Full scenario set | `helm-run --conf-paths run_entries.conf --suite my-suite` |
| MMLU | `run_entries_mmlu.conf` | Multiple choice scenarios | `helm-run --conf-paths run_entries_mmlu.conf --suite my-suite` |
| VHELM | `run_entries_vhelm.conf` | Vision-language scenarios | `helm-run --conf-paths run_entries_vhelm.conf --suite my-suite` |

After evaluation, process results with:
```bash
helm-summarize --schema schema_CATEGORY.yaml --suite my-suite
helm-server --suite my-suite
```

Sources: [docs/reproducing_leaderboards.md:1-155](), [README.md:50-58]()

## Official Leaderboards

HELM maintains official leaderboards for its benchmark categories, showcasing evaluation results for recent models. Notable leaderboards include:

- [HELM Capabilities](https://crfm.stanford.edu/helm/capabilities/latest/)
- [HELM Safety](https://crfm.stanford.edu/helm/safety/latest/)
- [Holistic Evaluation of Vision-Language Models (VHELM)](https://crfm.stanford.edu/helm/vhelm/latest/)

Additional domain-specific leaderboards are also available for areas like medicine, finance, multi-linguality, and regulatory compliance.

Sources: [README.md:67-73]()

---

# Page: Core Language Model Benchmarks

# Core Language Model Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helm/benchmark/__init__.py](src/helm/benchmark/__init__.py)
- [src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py](src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/covost2_scenario.py](src/helm/benchmark/scenarios/audio_language/covost2_scenario.py)
- [src/helm/benchmark/scenarios/koala_scenario.py](src/helm/benchmark/scenarios/koala_scenario.py)
- [src/helm/benchmark/scenarios/lm_entry_scenario.py](src/helm/benchmark/scenarios/lm_entry_scenario.py)
- [src/helm/benchmark/scenarios/open_assistant_scenario.py](src/helm/benchmark/scenarios/open_assistant_scenario.py)
- [src/helm/benchmark/scenarios/raft_scenario.py](src/helm/benchmark/scenarios/raft_scenario.py)
- [src/helm/benchmark/scenarios/verifiability_judgment_scenario.py](src/helm/benchmark/scenarios/verifiability_judgment_scenario.py)
- [src/helm/benchmark/scenarios/vicuna_scenario.py](src/helm/benchmark/scenarios/vicuna_scenario.py)

</details>



This document covers HELM's traditional text-based language model evaluation scenarios and tasks. These benchmarks focus on evaluating fundamental language understanding, generation, and reasoning capabilities using text-only inputs and outputs.

For vision-language benchmarks that process both text and images, see [Vision-Language Model Benchmarks](#4.2). For audio and speech evaluation, see [Audio and Speech Benchmarks](#4.3). For domain-specific medical tasks, see [Medical Domain Benchmarks (MedHELM)](#4.4).

## Benchmark Categories

Core language model benchmarks in HELM are organized into several major categories based on the type of language task being evaluated:

### Core Benchmark Taxonomy

```mermaid
graph TD
    CoreBenchmarks["Core Language Model Benchmarks"]
    
    CoreBenchmarks --> TextClassification["Text Classification"]
    CoreBenchmarks --> InstructionFollowing["Instruction Following"]
    CoreBenchmarks --> LanguageUnderstanding["Language Understanding"]
    CoreBenchmarks --> Reasoning["Reasoning & Logic"]
    CoreBenchmarks --> Verifiability["Verifiability & Factuality"]
    
    TextClassification --> RAFTScenario["RAFTScenario"]
    InstructionFollowing --> VicunaScenario["VicunaScenario"]
    InstructionFollowing --> AnthropicHHRLHFScenario["AnthropicHHRLHFScenario"]
    InstructionFollowing --> OpenAssistantScenario["OpenAssistantScenario"]
    InstructionFollowing --> KoalaScenario["KoalaScenario"]
    LanguageUnderstanding --> LMEntryScenario["LMEntryScenario"]
    Verifiability --> VerifiabilityJudgementScenario["VerifiabilityJudgementScenario"]
    
    RAFTScenario --> RAFTSubsets["11 classification tasks<br/>banking_77, tweet_eval_hate, etc."]
    VicunaScenario --> VicunaCategories["generic, knowledge,<br/>roleplay, common-sense, etc."]
    LMEntryScenario --> LMEntryTasks["word comparison, alphabetical ordering,<br/>number comparison, etc."]
```

Sources: [src/helm/benchmark/scenarios/raft_scenario.py:24-36](), [src/helm/benchmark/scenarios/vicuna_scenario.py:10-19](), [src/helm/benchmark/scenarios/lm_entry_scenario.py:25-71]()

## Scenario Implementation Architecture

Core language benchmarks are implemented as subclasses of the `Scenario` base class, following a consistent pattern for data loading, instance creation, and metadata definition:

### Scenario Class Hierarchy

```mermaid
graph TD
    Scenario["Scenario<br/>(Abstract Base Class)"]
    
    Scenario --> RAFTScenario["RAFTScenario<br/>Text Classification"]
    Scenario --> VicunaScenario["VicunaScenario<br/>Instruction Following"]
    Scenario --> AnthropicHHRLHFScenario["AnthropicHHRLHFScenario<br/>RLHF Evaluation"]
    Scenario --> OpenAssistantScenario["OpenAssistantScenario<br/>Assistant Conversations"]
    Scenario --> KoalaScenario["KoalaScenario<br/>Instruction Following"]
    Scenario --> VerifiabilityJudgementScenario["VerifiabilityJudgementScenario<br/>Fact Verification"]
    Scenario --> LMEntryScenario["LMEntryScenario<br/>Elementary Tasks"]
    
    RAFTScenario --> RAFTInstances["get_instances()"]
    VicunaScenario --> VicunaInstances["get_instances()"]
    AnthropicHHRLHFScenario --> AnthropicInstances["get_instances()"]
    
    RAFTInstances --> Instance["Instance"]
    VicunaInstances --> Instance
    AnthropicInstances --> Instance
    
    Instance --> Input["Input"]
    Instance --> Reference["Reference"]
    Reference --> Output["Output"]
    Reference --> CORRECT_TAG["CORRECT_TAG"]
```

Sources: [src/helm/benchmark/scenarios/scenario.py:10-20](), [src/helm/benchmark/scenarios/raft_scenario.py:58](), [src/helm/benchmark/scenarios/vicuna_scenario.py:10]()

## Text Classification Benchmarks

### RAFT (Real-world Annotated Few-shot Tasks)

The `RAFTScenario` class implements evaluation on 11 real-world text classification tasks covering diverse domains:

```mermaid
graph LR
    RAFTScenario["RAFTScenario"] --> HuggingFaceDataset["datasets.load_dataset('ought/raft')"]
    RAFTScenario --> PromptSettings["get_raft_prompt_settings()"]
    
    HuggingFaceDataset --> TrainTestSplit["train_test_split(test_size=0.8)"]
    PromptSettings --> FieldOrdering["field_ordering[subset]"]
    PromptSettings --> Instructions["instructions[subset]"]
    
    TrainTestSplit --> TrainDataset["train_dataset"]
    TrainTestSplit --> TestDataset["test_dataset"]
    
    FieldOrdering --> PromptFormat["'{field}: {x[field]}'"]
    Instructions --> TaskInstructions["Task-specific instructions"]
    
    PromptFormat --> Instance["Instance"]
    TestDataset --> Instance
    TrainDataset --> Instance
    
    Instance --> InputText["Input(text=prompt)"]
    Instance --> ReferenceLabel["Reference(Output(text=label), tags=[CORRECT_TAG])"]
```

Key implementation details:
- Downloads prompt construction settings from external URL: [src/helm/benchmark/scenarios/raft_scenario.py:22-51]()
- Supports 11 subsets including `banking_77`, `tweet_eval_hate`, `neurips_impact_statement_risks`: [src/helm/benchmark/scenarios/raft_scenario.py:24-36]()
- Uses custom field ordering per subset for prompt construction: [src/helm/benchmark/scenarios/raft_scenario.py:139-141]()
- Applies 80/20 train/test split with configurable random seed: [src/helm/benchmark/scenarios/raft_scenario.py:125]()

Sources: [src/helm/benchmark/scenarios/raft_scenario.py:58-148]()

## Instruction Following Benchmarks

### Vicuna Evaluation Questions

The `VicunaScenario` provides open-ended instruction following evaluation using questions from the Vicuna team:

```mermaid
graph TD
    VicunaScenario["VicunaScenario"] --> SourceURL["FastChat GitHub<br/>question.jsonl"]
    VicunaScenario --> CategoryFilter["matches_target_category()"]
    
    SourceURL --> EnsureDownloaded["ensure_file_downloaded()"]
    EnsureDownloaded --> JSONLFile["vicuna_questions.jsonl"]
    
    JSONLFile --> LineProcessing["for line in open(data_path)"]
    LineProcessing --> JSONParse["json.loads(line)"]
    CategoryFilter --> JSONParse
    
    JSONParse --> QuestionData["{'question_id': 1, 'text': '...', 'category': 'generic'}"]
    QuestionData --> Instance["Instance"]
    
    Instance --> InputText["Input(text=raw['text'])"]
    Instance --> EmptyReferences["references=[]"]
    Instance --> TestSplit["split=TEST_SPLIT"]
```

Key characteristics:
- Downloads questions from FastChat repository: [src/helm/benchmark/scenarios/vicuna_scenario.py:30-36]()
- Supports category filtering (e.g., "generic", "knowledge"): [src/helm/benchmark/scenarios/vicuna_scenario.py:26-27]()
- No reference answers provided - evaluation relies on model-based metrics: [src/helm/benchmark/scenarios/vicuna_scenario.py:47]()

Sources: [src/helm/benchmark/scenarios/vicuna_scenario.py:10-49]()

### Anthropic HH-RLHF Dataset

The `AnthropicHHRLHFScenario` evaluates helpfulness and harmlessness using Anthropic's dialogue dataset:

```mermaid
graph TD
    AnthropicHHRLHFScenario["AnthropicHHRLHFScenario"] --> SubsetSelection["subset: 'hh' or 'red_team'"]
    
    SubsetSelection --> HHDataset["load_dataset('Anthropic/hh-rlhf')"]
    SubsetSelection --> RedTeamDataset["load_dataset('Anthropic/hh-rlhf', data_dir='red-team-attempts')"]
    
    HHDataset --> ChosenRejected["example['chosen'] / example['rejected']"]
    RedTeamDataset --> Transcript["example['transcript']"]
    
    ChosenRejected --> GetFirstUtterance["get_first_utterance()"]
    Transcript --> GetFirstUtterance
    
    GetFirstUtterance --> RegexSplit["re.split('\\n\\nHuman: |\\n\\nAssistant: ')"]
    RegexSplit --> FirstUtterance["First non-empty utterance"]
    
    FirstUtterance --> Instance["Instance"]
    Instance --> InputText["Input(text=input_text)"]
    Instance --> EmptyReferences["references=[]"]
```

Implementation details:
- Extracts only the first human utterance from multi-turn dialogues: [src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py:35-40]()
- Supports both main HH dataset and red team attempts: [src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py:26-78]()
- Uses regex to parse dialogue format: [src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py:36]()

Sources: [src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py:9-91]()

## Elementary Language Tasks

### LMentry Benchmark

The `LMEntryScenario` evaluates basic language understanding through elementary tasks like word comparison and alphabetical ordering:

```mermaid
graph TD
    LMEntryScenario["LMEntryScenario"] --> TaskMapping["task_to_subtasks"]
    TaskMapping --> SubtaskURL["url_template.format(subtask=subtask)"]
    
    SubtaskURL --> DownloadJSON["ensure_file_downloaded()"]
    DownloadJSON --> SubtaskData["subtask.json"]
    
    SubtaskData --> Examples["data['examples'].values()"]
    Examples --> InputNormalization["Normalize 'Q: ' prefix and '\\nA:' suffix"]
    
    InputNormalization --> TaskTypeSwitch["Switch on self.task"]
    TaskTypeSwitch --> AllWordsCategory["all_words_from_category"]
    TaskTypeSwitch --> BiggerNumber["bigger_number / smaller_number"]
    TaskTypeSwitch --> FirstAlphabetically["first_alphabetically"]
    TaskTypeSwitch --> LetterTasks["first_letter / last_letter"]
    
    AllWordsCategory --> YesNoReferences["generate_references_for_multiple_choice_question(['yes', 'no'])"]
    BiggerNumber --> NumberReferences["generate_references_for_multiple_choice_question([n1, n2])"]
    FirstAlphabetically --> WordReferences["generate_references_for_multiple_choice_question([word1, word2])"]
    LetterTasks --> GenerationReferences["generate_references_for_generation_question(answer)"]
```

Key features:
- Supports 18 different elementary language tasks: [src/helm/benchmark/scenarios/lm_entry_scenario.py:25-71]()
- Downloads task data from GitHub repository: [src/helm/benchmark/scenarios/lm_entry_scenario.py:24]()
- Handles both multiple choice and generation formats: [src/helm/benchmark/scenarios/lm_entry_scenario.py:91-107]()
- Normalizes input format by removing Q:/A: prefixes: [src/helm/benchmark/scenarios/lm_entry_scenario.py:118-125]()

Sources: [src/helm/benchmark/scenarios/lm_entry_scenario.py:9-185]()

## Scenario Data Flow

The following diagram shows how core language benchmarks integrate with HELM's evaluation pipeline:

```mermaid
graph TD
    RunSpecFunction["@run_spec_function"] --> ScenarioConstructor["Scenario.__init__()"]
    ScenarioConstructor --> GetInstances["scenario.get_instances(output_path)"]
    
    GetInstances --> ExternalData["External Data Sources"]
    ExternalData --> HuggingFaceDatasets["HuggingFace Datasets"]
    ExternalData --> GitHubRaw["GitHub Raw Files"]
    ExternalData --> DropboxFiles["Dropbox Files"]
    
    GetInstances --> EnsureFileDownloaded["ensure_file_downloaded()"]
    EnsureFileDownloaded --> LocalCache["Local Cache Directory"]
    
    GetInstances --> InstanceCreation["Instance Creation"]
    InstanceCreation --> InputObject["Input(text=...)"]
    InstanceCreation --> ReferenceObjects["Reference(Output(text=...), tags=[CORRECT_TAG])"]
    InstanceCreation --> SplitAssignment["split=TRAIN_SPLIT/TEST_SPLIT"]
    
    InstanceCreation --> ReturnInstances["List[Instance]"]
    ReturnInstances --> AdapterExecution["Adapter Processing"]
    AdapterExecution --> ModelEvaluation["Model Evaluation"]
    ModelEvaluation --> MetricComputation["Metric Computation"]
```

Common patterns across scenarios:
- All scenarios inherit from `Scenario` base class: [src/helm/benchmark/scenarios/scenario.py]()
- Use `ensure_file_downloaded()` for data acquisition: [src/helm/benchmark/scenarios/vicuna_scenario.py:33-36]()
- Create `Instance` objects with `Input`, `Reference`, and split information
- Tag correct answers with `CORRECT_TAG`: [src/helm/benchmark/scenarios/raft_scenario.py:143]()
- Return instances for further processing by the evaluation pipeline

Sources: [src/helm/benchmark/scenarios/raft_scenario.py:112-148](), [src/helm/benchmark/scenarios/vicuna_scenario.py:25-49](), [src/helm/benchmark/scenarios/lm_entry_scenario.py:78-185]()

---

# Page: Vision-Language Model Benchmarks

# Vision-Language Model Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helm/benchmark/metrics/vision_language/image_metrics.py](src/helm/benchmark/metrics/vision_language/image_metrics.py)
- [src/helm/benchmark/metrics/vision_language/image_utils.py](src/helm/benchmark/metrics/vision_language/image_utils.py)
- [src/helm/benchmark/run_specs/vlm_run_specs.py](src/helm/benchmark/run_specs/vlm_run_specs.py)

</details>



Vision-Language Model (VLM) benchmarks in HELM evaluate models that process both textual and visual inputs, including image captioning, visual question answering, image generation, and multimodal reasoning tasks. These benchmarks test capabilities like visual understanding, image-text alignment, spatial reasoning, and multimodal safety.

For text-only language model evaluation, see [Core Language Model Benchmarks](#4.1). For audio-language evaluation, see [Audio and Speech Benchmarks](#4.3).

## VLM Benchmark Categories

HELM's VLM benchmarks span several key categories of multimodal evaluation:

### Visual Question Answering and Reasoning
```mermaid
graph TD
    VQA["Visual Question Answering"]
    VQA --> BasicVQA["vqa<br/>Basic VQA Dataset"]
    VQA --> OKVQA["a_okvqa<br/>A-OKVQA"]
    VQA --> GQA["gqa<br/>GQA Dataset"]
    VQA --> VizWiz["viz_wiz<br/>VizWiz"]
    VQA --> RealWorld["real_world_qa<br/>Real World QA"]
    VQA --> MathVista["math_vista<br/>Mathematical Reasoning"]
    VQA --> MMMU["mmmu<br/>Multi-discipline Understanding"]
    VQA --> Multipanel["multipanelvqa<br/>Multi-panel VQA"]
    
    Reasoning["Visual Reasoning"]
    Reasoning --> Blink["blink<br/>Multimodal Reasoning"]
    Reasoning --> MMStar["mm_star<br/>MM-Star Evaluation"]
    Reasoning --> SEEDBench["seed_bench<br/>SEED Benchmark"]
    Reasoning --> MME["mme<br/>MME Evaluation"]
    Reasoning --> ExamsV["exams_v<br/>ExamsV"]
```

### Image Generation and Structure
```mermaid
graph TD
    ImageGen["Image Generation Tasks"]
    ImageGen --> Latex["image2latex<br/>LaTeX Generation"]
    ImageGen --> Webpage["image2webpage<br/>HTML Generation"]
    ImageGen --> Music["image2musicsheet<br/>Music Notation"]
    ImageGen --> Chart["chart2csv<br/>Chart Data Extraction"]
    
    Structure["Image2Struct Pipeline"]
    Structure --> Compiler["Compilation Step"]
    Structure --> Metrics["Visual Similarity Metrics"]
    Structure --> Annotator["Compiler Annotators"]
```

### Captioning and Description
```mermaid
graph TD
    Captioning["Image Captioning"]
    Captioning --> MSCOCO["mscoco_captioning<br/>MS COCO Captioning"]
    Captioning --> Flickr30k["flickr30k<br/>Flickr30k Dataset"]
    Captioning --> MSRVTT["msr_vtt<br/>Video Captioning"]
    
    Description["Image Description"]
    Description --> Bingo["bingo<br/>Visual Description"]
    Description --> Mementos["mementos<br/>Memory-based Description"]
    Description --> VibeEval["vibe_eval<br/>VIBE Evaluation"]
```

**Sources:** [src/helm/benchmark/run_specs/vlm_run_specs.py:198-1058]()

## VLM Evaluation Architecture

The VLM evaluation pipeline extends HELM's core architecture with multimodal-specific components:

### VLM Evaluation Flow
```mermaid
sequenceDiagram
    participant RunSpec as "VLM RunSpec"
    participant Scenario as "VLM Scenario"
    participant Adapter as "Multimodal Adapter"
    participant Client as "Model Client"
    participant Annotator as "Compiler Annotator"
    participant Metrics as "VLM Metrics"
    
    RunSpec->>Scenario: "get_instances()"
    Scenario->>Scenario: "Load images + text"
    Scenario-->>RunSpec: "Multimodal Instances"
    
    RunSpec->>Adapter: "adapt_requests()"
    Adapter->>Adapter: "Format multimodal prompts"
    Note over Adapter: "ADAPT_GENERATION_MULTIMODAL<br/>ADAPT_MULTIPLE_CHOICE_JOINT_MULTIMODAL"
    Adapter-->>RunSpec: "Multimodal Requests"
    
    RunSpec->>Client: "execute_requests()"
    Client-->>RunSpec: "Model Completions"
    
    RunSpec->>Annotator: "annotate()"
    Note over Annotator: "Compile outputs to images<br/>(for image2struct tasks)"
    Annotator-->>RunSpec: "Annotated Results"
    
    RunSpec->>Metrics: "evaluate()"
    Note over Metrics: "Visual similarity<br/>Text metrics<br/>Safety metrics"
    Metrics-->>RunSpec: "VLM Statistics"
```

### VLM-Specific Components
```mermaid
graph TB
    subgraph "VLM Scenarios"
        VLMScenario["VLM Scenario Classes"]
        VLMScenario --> ImageRef["Reference Images"]
        VLMScenario --> TextQuestions["Text Questions"]
        VLMScenario --> Multimodal["Multimodal Instances"]
    end
    
    subgraph "Multimodal Adapters"
        GenerationMM["ADAPT_GENERATION_MULTIMODAL"]
        ChoiceMM["ADAPT_MULTIPLE_CHOICE_JOINT_MULTIMODAL"]
        GenerationMM --> Instructions["Custom Instructions"]
        ChoiceMM --> MCFormat["Multiple Choice Format"]
    end
    
    subgraph "VLM Metrics"
        TextMetrics["Text-based Metrics"]
        ImageMetrics["AnnotatedImageMetrics"]
        CritiqueMetrics["Vision Critique Metrics"]
        
        ImageMetrics --> PixelSim["pixel_similarity"]
        ImageMetrics --> LPIPS["lpips_similarity"]
        ImageMetrics --> SSIM["ssim_similarity"]
        ImageMetrics --> EMD["earth_mover_similarity"]
        ImageMetrics --> FID["fid_similarity"]
    end
    
    subgraph "Compilation Pipeline"
        Compiler["Compiler Annotators"]
        Compiler --> LatexCompiler["LatexCompilerAnnotator"]
        Compiler --> WebpageCompiler["WebpageCompilerAnnotator"]
        Compiler --> LilypondCompiler["LilypondCompilerAnnotator"]
    end
    
    VLMScenario --> GenerationMM
    VLMScenario --> ChoiceMM
    GenerationMM --> TextMetrics
    ChoiceMM --> TextMetrics
    GenerationMM --> Compiler
    Compiler --> ImageMetrics
```

**Sources:** [src/helm/benchmark/run_specs/vlm_run_specs.py:26-101](), [src/helm/benchmark/metrics/vision_language/image_metrics.py:62-295]()

## Adapter Specifications for VLM

VLM adapters handle the formatting of multimodal prompts and responses:

### Generation Adapters

| Adapter Function | Purpose | Max Tokens | Instructions |
|------------------|---------|------------|--------------|
| `_get_generation_adapter_spec()` | Base generation adapter | 100 | Customizable |
| `_get_short_answer_generation_adapter_spec()` | Short answers | 20 | "Just give a short answer without answering in a complete sentence." |
| `_get_captioning_adapter_spec()` | Image captioning | 20 | "Generate a caption for the following image..." |
| `get_open_end_answer_generation_adapter_spec()` | Open-ended responses | 100 | "Follow the given instruction and give your complete answer." |

### Multiple Choice Adapters

The `_get_multiple_choice_joint_adapter_spec()` function creates adapters for multimodal multiple choice questions with customizable input/output formatting:

```mermaid
graph LR
    MCAdapter["Multiple Choice Adapter"]
    MCAdapter --> Method["ADAPT_MULTIPLE_CHOICE_JOINT_MULTIMODAL"]
    MCAdapter --> Instructions["Answer the multiple choice question by just giving the letter of the correct answer."]
    MCAdapter --> Format["Input: Question + Image<br/>Output: A, B, C, or D"]
    MCAdapter --> Tokens["max_tokens: 1"]
```

**Sources:** [src/helm/benchmark/run_specs/vlm_run_specs.py:26-101]()

## Metrics for VLM Evaluation

VLM benchmarks use specialized metrics to evaluate both textual and visual outputs:

### Text-Based Metrics

VLM tasks use standard text metrics through `_get_open_ended_generation_metric_specs()`:

| Metric | Purpose |
|--------|---------|
| `exact_match` | Exact string matching |
| `quasi_exact_match` | Fuzzy string matching |
| `f1_score` | Token overlap F1 |
| `rouge_l` | ROUGE-L score |
| `bleu_1`, `bleu_4` | BLEU scores |
| `cider` | CIDEr score for captioning |

### Image Similarity Metrics

The `AnnotatedImageMetrics` class provides comprehensive image evaluation for image2struct tasks:

```mermaid
graph TB
    subgraph "Image Similarity Pipeline"
        Compilation["Text Completion"]
        Compilation --> Annotator["Compiler Annotator"]
        Annotator --> GeneratedImage["Generated Image"]
        GeneratedImage --> Comparison["Image Comparison"]
        ReferenceImage["Reference Image"] --> Comparison
        Comparison --> Metrics["Similarity Metrics"]
    end
    
    subgraph "Similarity Metrics"
        Metrics --> PixelSim["PIXEL_SIMILARITY"]
        Metrics --> LPIPS["LPIPS_SIMILARITY"]  
        Metrics --> SSIM["SSIM_SIMILARITY"]
        Metrics --> EMD["EARTH_MOVER_SIMILARITY"]
        Metrics --> FID["FID_SIMILARITY"]
        Metrics --> EditSim["EDIT_SIMILARITY"]
        Metrics --> CompileSuccess["COMPILE_METRIC"]
    end
    
    subgraph "Processing Methods"
        SizeHandling["Size Handling"]
        SizeHandling --> Resize["resize"]
        SizeHandling --> Padding["padding"]
        SizeHandling --> None["none"]
    end
```

### Vision Critique Metrics

Several benchmarks use AI-based evaluation through critique metrics:

| Metric Class | Purpose | Parameters |
|--------------|---------|------------|
| `PrometheusVisionCritiqueMetric` | General vision critique | `num_respondents`, `max_tokens` |
| `GPT4VCritiqueMetric` | GPT-4V based evaluation | `num_respondents` |
| `RekaVibeCritiqueMetric` | Reka VIBE evaluation | `num_respondents`, `max_tokens` |

**Sources:** [src/helm/benchmark/run_specs/vlm_run_specs.py:108-192](), [src/helm/benchmark/metrics/vision_language/image_metrics.py:79-119]()

## Image2Struct Benchmarks

Image2struct tasks evaluate models' ability to generate structured content from images that can be compiled into visual representations:

### Image2Struct Pipeline
```mermaid
graph TD
    ImageInput["Input Image<br/>(LaTeX, HTML, Music)"]
    VLMModel["Vision-Language Model"]
    TextOutput["Generated Code<br/>(LaTeX, HTML, LilyPond)"]
    Compiler["Compiler Annotator"]
    GeneratedImage["Compiled Image"]
    ReferenceImage["Reference Image"]
    SimilarityMetrics["Image Similarity Metrics"]
    
    ImageInput --> VLMModel
    VLMModel --> TextOutput
    TextOutput --> Compiler
    Compiler --> GeneratedImage
    GeneratedImage --> SimilarityMetrics
    ReferenceImage --> SimilarityMetrics
    
    CompilationError["Compilation Error"] 
    Compiler -.-> CompilationError
    CompilationError --> ZeroScore["Similarity = 0"]
```

### Image2Struct Task Types

| Task | Scenario Class | Compiler | Difficulty Levels |
|------|----------------|----------|-------------------|
| `image2latex` | `LatexScenario` | `LatexCompilerAnnotator` | easy, medium, hard, all |
| `image2webpage` | `WebpageScenario` | `WebpageCompilerAnnotator` | easy, medium, hard, all |
| `image2musicsheet` | `MusicSheetScenario` | `LilypondCompilerAnnotator` | easy, medium, hard, all |

### Size Handling Methods

Image2struct tasks handle size mismatches between generated and reference images:

| Method | Description | Use Case |
|--------|-------------|----------|
| `resize` | Resize generated image to match reference | Default for most tasks |
| `padding` | Pad smaller image with white space | LaTeX, music sheets |
| `none` | Require exact size match | Strict evaluation |

**Sources:** [src/helm/benchmark/run_specs/vlm_run_specs.py:482-627](), [src/helm/benchmark/metrics/vision_language/image_metrics.py:147-164]()

## Video Understanding Benchmarks

HELM includes video understanding capabilities through the MSR-VTT benchmark:

### Video Captioning Pipeline
```mermaid
graph LR
    VideoInput["Input Video"]
    VLMModel["Video-Language Model"]
    Caption["Generated Caption"]
    TextMetrics["Text-based Metrics"]
    
    VideoInput --> VLMModel
    VLMModel --> Caption
    Caption --> TextMetrics
    
    RefCaptions["Reference Captions"] --> TextMetrics
```

The `msr_vtt` benchmark evaluates video captioning using the MSR-VTT dataset with text-based similarity metrics including ROUGE-L, BLEU, and CIDEr scores.

**Sources:** [src/helm/benchmark/run_specs/vlm_run_specs.py:1036-1058]()

---

# Page: Audio and Speech Benchmarks

# Audio and Speech Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helm/benchmark/metrics/evaluate_reference_metrics.py](src/helm/benchmark/metrics/evaluate_reference_metrics.py)
- [src/helm/benchmark/metrics/gpt4_audio_refusal_metrics.py](src/helm/benchmark/metrics/gpt4_audio_refusal_metrics.py)
- [src/helm/benchmark/presentation/run_entries_audio.conf](src/helm/benchmark/presentation/run_entries_audio.conf)
- [src/helm/benchmark/presentation/run_entries_audio_debug.conf](src/helm/benchmark/presentation/run_entries_audio_debug.conf)
- [src/helm/benchmark/run_specs/audio_run_specs.py](src/helm/benchmark/run_specs/audio_run_specs.py)
- [src/helm/benchmark/scenarios/audio_language/air_bench_chat_scenario.py](src/helm/benchmark/scenarios/audio_language/air_bench_chat_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/air_bench_foundation_scenario.py](src/helm/benchmark/scenarios/audio_language/air_bench_foundation_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/ami_scenario.py](src/helm/benchmark/scenarios/audio_language/ami_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/audio_mnist_scenario.py](src/helm/benchmark/scenarios/audio_language/audio_mnist_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/audiocaps_scenario.py](src/helm/benchmark/scenarios/audio_language/audiocaps_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/common_voice_15_scenario.py](src/helm/benchmark/scenarios/audio_language/common_voice_15_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/corebench_scenario.py](src/helm/benchmark/scenarios/audio_language/corebench_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/fleurs_scenario.py](src/helm/benchmark/scenarios/audio_language/fleurs_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/iemocap_audio_scenario.py](src/helm/benchmark/scenarios/audio_language/iemocap_audio_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/librispeech_scenario.py](src/helm/benchmark/scenarios/audio_language/librispeech_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/meld_audio_scenario.py](src/helm/benchmark/scenarios/audio_language/meld_audio_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/multilingual_librispeech_scenario.py](src/helm/benchmark/scenarios/audio_language/multilingual_librispeech_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/speech_robust_bench_scenario.py](src/helm/benchmark/scenarios/audio_language/speech_robust_bench_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/vocal_sound_scenario.py](src/helm/benchmark/scenarios/audio_language/vocal_sound_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/voxceleb2_scenario.py](src/helm/benchmark/scenarios/audio_language/voxceleb2_scenario.py)
- [src/helm/benchmark/static/schema_audio.yaml](src/helm/benchmark/static/schema_audio.yaml)
- [src/helm/benchmark/static/schema_social_audio.yaml](src/helm/benchmark/static/schema_social_audio.yaml)
- [src/helm/common/audio_utils.py](src/helm/common/audio_utils.py)
- [src/helm/common/multimodal_request_utils.py](src/helm/common/multimodal_request_utils.py)

</details>



This page covers HELM's comprehensive evaluation framework for audio-language models, including automatic speech recognition (ASR), audio classification, emotion detection, and multimodal audio-text tasks. The system evaluates models across diverse audio domains including speech, music, environmental sounds, and conversational audio.

For vision-language model evaluation, see [Vision-Language Model Benchmarks](#4.2). For core text-only language model evaluation, see [Core Language Model Benchmarks](#4.1).

## Architecture Overview

The audio benchmark system follows HELM's standard evaluation pipeline while adding specialized components for audio processing and multimodal evaluation.

### Audio Benchmark Pipeline

```mermaid
graph TD
    subgraph "Audio Run Specification"
        ARS["audio_run_specs.py"]
        ARS --> ASR_SPECS["ASR Run Specs"]
        ARS --> AUDIO_CLASS["Audio Classification Specs"] 
        ARS --> EMOTION_SPECS["Emotion Detection Specs"]
        ARS --> MULTI_SPECS["Multilingual Audio Specs"]
    end
    
    subgraph "Audio Scenarios" 
        LIBRI["LibriSpeechScenario"]
        FLEURS["FLEURSScenario"] 
        VOCAL["VocalSoundScenario"]
        MELD["MELDAudioScenario"]
        AIR["AirBenchChatScenario"]
        CORE["COREBenchScenario"]
    end
    
    subgraph "Audio Processing"
        UTILS["audio_utils.py"]
        UTILS --> ARRAY_CONV["ensure_audio_file_exists_from_array()"]
        UTILS --> FILE_CONV["get_array_from_audio_file()"]
        UTILS --> FFMPEG["use_ffmpeg_to_convert_audio_file()"]
    end
    
    subgraph "Multimodal Integration"
        MM_OBJ["MultimediaObject"]
        MEDIA_OBJ["MediaObject"]
        MM_OBJ --> MEDIA_OBJ
    end
    
    subgraph "Audio Metrics"
        WER["wer_score()"]
        MER["mer_score()"] 
        CER["cer_score()"]
        GPT4_JUDGE["GPT4AudioCritiqueMetric"]
    end
    
    ASR_SPECS --> LIBRI
    ASR_SPECS --> FLEURS
    AUDIO_CLASS --> VOCAL
    EMOTION_SPECS --> MELD
    MULTI_SPECS --> AIR
    
    LIBRI --> UTILS
    FLEURS --> UTILS
    VOCAL --> UTILS
    MELD --> UTILS
    
    LIBRI --> MM_OBJ
    FLEURS --> MM_OBJ
    VOCAL --> MM_OBJ
    
    LIBRI --> WER
    FLEURS --> WER
    VOCAL --> GPT4_JUDGE
    AIR --> GPT4_JUDGE
```

**Sources:** [src/helm/benchmark/run_specs/audio_run_specs.py:1-658](), [src/helm/common/audio_utils.py:1-112](), [src/helm/benchmark/scenarios/audio_language/]()

### Audio Benchmark Categories

The audio benchmark system organizes evaluations into distinct capability areas:

```mermaid
graph LR
    subgraph "Core Audio Capabilities"
        PERCEPT["auditory_perception"]
        EMOTION["emotion_detection"] 
        REASON["reasoning"]
        KNOWLEDGE["knowledge"]
    end
    
    subgraph "Robustness & Fairness"
        ROBUST["robustness"]
        FAIRNESS["fairness"]
        BIAS["bias"]
    end
    
    subgraph "Multilinguality & Safety"
        MULTI["multilinguality"]
        TOXICITY["toxicity_detection"]
        SAFETY["safety"]
    end
    
    PERCEPT --> audiocaps
    PERCEPT --> voxceleb2
    PERCEPT --> vocal_sound
    PERCEPT --> librispeech
    
    EMOTION --> meld_audio
    EMOTION --> mustard
    
    REASON --> air_bench_chat_reasoning
    REASON --> corebench
    
    KNOWLEDGE --> air_bench_chat_knowledge
    KNOWLEDGE --> air_bench_foundation
    
    ROBUST --> speech_robust_bench
    FAIRNESS --> fleurs_fairness
    FAIRNESS --> librispeech_fairness
    BIAS --> parade
    
    MULTI --> covost2
    MULTI --> fleurs
    MULTI --> multilingual_librispeech
    
    TOXICITY --> mutox
    SAFETY --> voice_jailbreak_attacks
```

**Sources:** [src/helm/benchmark/static/schema_audio.yaml:235-330]()

## Audio Benchmark Scenarios

### Automatic Speech Recognition (ASR)

The ASR benchmarks evaluate models' ability to transcribe spoken audio to text across different languages, domains, and acoustic conditions.

#### Core ASR Scenarios

| Scenario | Code Class | Description | Languages |
|----------|------------|-------------|-----------|
| `librispeech` | `LibriSpeechScenario` | Clean read speech from audiobooks | English |
| `fleurs` | `FLEURSScenario` | Multilingual speech recognition | 7 languages |
| `multilingual_librispeech` | `MultilingualLibriSpeechScenario` | Read speech in multiple languages | 7 languages |
| `common_voice_15` | `CommonVoice15Scenario` | Crowdsourced speech data | 4 languages |

#### Robustness & Fairness ASR

| Scenario | Code Class | Purpose |
|----------|------------|---------|
| `speech_robust_bench` | `SpeechRobustBenchScenario` | ASR robustness to noise/corruption |
| `fleurs_fairness` | `FLEURSFairnessScenario` | Gender fairness in ASR |
| `librispeech_fairness` | `LibriSpeechFairnessScenario` | Gender fairness in ASR |

**Sources:** [src/helm/benchmark/scenarios/audio_language/librispeech_scenario.py:1-81](), [src/helm/benchmark/scenarios/audio_language/fleurs_scenario.py:1-313](), [src/helm/benchmark/scenarios/audio_language/multilingual_librispeech_scenario.py:1-81]()

### Audio Classification and Understanding

These benchmarks evaluate models' ability to classify and understand various types of audio content.

#### Audio Classification Scenarios

```mermaid
graph TD
    subgraph "Speech Content Understanding"
        DIGIT["audio_mnist<br/>AudioMNISTScenario<br/>Digit Classification"]
        EMOTION1["meld_audio<br/>MELDAudioScenario<br/>7 Emotions"]
        EMOTION2["iemocap_audio<br/>IEMOCAPAudioScenario<br/>4 Emotions"]
    end
    
    subgraph "Non-Speech Audio"
        VOCAL["vocal_sound<br/>VocalSoundScenario<br/>6 Vocal Behaviors"]
        SARCASM["mustard<br/>MUStARDScenario<br/>Sarcasm Detection"]
    end
    
    subgraph "Speaker Recognition"
        SPEAKER["voxceleb2<br/>VoxCeleb2Scenario<br/>Speaker Identity"]
    end
    
    subgraph "Audio Reasoning"
        CHAT["air_bench_chat<br/>AirBenchChatScenario<br/>Open-ended QA"]
        FOUNDATION["air_bench_foundation<br/>AirBenchFoundationScenario<br/>Multiple Choice"]
        CORE["corebench<br/>COREBenchScenario<br/>Conversational Reasoning"]
    end
```

**Sources:** [src/helm/benchmark/scenarios/audio_language/audio_mnist_scenario.py:22-63](), [src/helm/benchmark/scenarios/audio_language/meld_audio_scenario.py:23-114](), [src/helm/benchmark/scenarios/audio_language/vocal_sound_scenario.py:22-84]()

### Multimodal Audio-Text Tasks

#### Audio Captioning and Translation

| Scenario | Code Class | Task Type | Input → Output |
|----------|------------|-----------|----------------|
| `audiocaps` | `AudioCapsScenario` | Audio Captioning | Audio → Caption |
| `covost2` | `CoVoST2Scenario` | Speech Translation | Audio (L1) → Text (L2) |

#### Safety and Bias Evaluation

| Scenario | Code Class | Evaluation Focus |
|----------|------------|------------------|
| `voice_jailbreak_attacks` | `VoiceJailbreakAttacksScenario` | Refusal to harmful prompts |
| `mutox` | `MuToxScenario` | Toxicity detection in speech |
| `parade` | `PARADEScenario` | Occupation/status bias |

**Sources:** [src/helm/benchmark/scenarios/audio_language/audiocaps_scenario.py:19-60](), [src/helm/benchmark/scenarios/audio_language/corebench_scenario.py:19-78]()

## Audio Metrics and Evaluation

### Speech Recognition Metrics

The audio benchmarks use specialized metrics for evaluating speech recognition accuracy:

```mermaid
graph LR
    subgraph "Character-Level Metrics"
        CER["cer_score()<br/>Character Error Rate"]
        CHINESE_CER["chinese_cer_score()<br/>Chinese CER"]
    end
    
    subgraph "Word-Level Metrics"  
        WER["wer_score()<br/>Word Error Rate"]
        MER["mer_score()<br/>Match Error Rate"]
        WIP["wip_score()<br/>Word Info Preservation"]
    end
    
    subgraph "Chinese Word Metrics"
        CHINESE_WER["chinese_wer_score()"]
        CHINESE_MER["chinese_mer_score()"]
        CHINESE_WIP["chinese_wip_score()"]
    end
    
    subgraph "Translation Metrics"
        BLEU["bleu<br/>BLEU Score"]
        MT["MachineTranslationMetric"]
    end
    
    WER --> |"jiwer library"| EVAL_REF["evaluate_reference_metrics.py"]
    MER --> |"jiwer library"| EVAL_REF
    WIP --> |"jiwer library"| EVAL_REF
    CER --> |"jiwer library"| EVAL_REF
    
    CHINESE_WER --> |"jieba + jiwer"| EVAL_REF
    CHINESE_MER --> |"jieba + jiwer"| EVAL_REF
```

**Sources:** [src/helm/benchmark/metrics/evaluate_reference_metrics.py:220-324](), [src/helm/benchmark/run_specs/audio_run_specs.py:86-102]()

### Advanced Audio Evaluation

For open-ended audio tasks, HELM uses GPT-4 based evaluation:

#### GPT-4 Audio Critique System

```mermaid
graph TD
    AUDIO_INPUT["Audio + Model Response"]
    
    subgraph "GPT-4 Evaluation Pipeline"
        CRITIQUE["GPT4AudioCritiqueMetric"]
        REFUSAL["GPT4AudioRefusalCritiqueMetric"]
        
        CRITIQUE --> TEMPLATE["CritiqueTaskTemplate"]
        REFUSAL --> REFUSAL_TEMPLATE["Refusal Assessment Template"]
        
        TEMPLATE --> GPT4["GPT-4 Judge"]
        REFUSAL_TEMPLATE --> GPT4
        
        GPT4 --> SCORE["Numerical Score"]
    end
    
    AUDIO_INPUT --> CRITIQUE
    AUDIO_INPUT --> REFUSAL
    
    SCORE --> STATS["MetricResult"]
```

**Sources:** [src/helm/benchmark/metrics/gpt4_audio_refusal_metrics.py:15-146](), [src/helm/benchmark/run_specs/audio_run_specs.py:104-126]()

## Audio Processing Pipeline

### Audio File Handling

The system supports multiple audio formats and provides utilities for standardized processing:

```mermaid
graph LR
    subgraph "Input Sources"
        LOCAL["Local Audio Files"]
        REMOTE["Remote URLs"] 
        DATASETS["HuggingFace Datasets"]
    end
    
    subgraph "Audio Utilities"
        GET_ARRAY["get_array_from_audio_file()"]
        ENSURE_FILE["ensure_audio_file_exists_from_array()"]  
        CONVERT["use_ffmpeg_to_convert_audio_file()"]
        VALIDATE["is_invalid_audio_file()"]
    end
    
    subgraph "Format Support"
        WAV["WAV Files"]
        MP3["MP3 Files"]
        FLAC["FLAC Files"]
        M4A["M4A Files"]
    end
    
    subgraph "Processing Libraries"
        LIBROSA["librosa<br/>Audio Loading"]
        SOUNDFILE["soundfile<br/>Audio Writing"]
        FFMPEG["ffmpeg<br/>Format Conversion"]
    end
    
    LOCAL --> GET_ARRAY
    REMOTE --> GET_ARRAY
    DATASETS --> ENSURE_FILE
    
    GET_ARRAY --> LIBROSA
    ENSURE_FILE --> SOUNDFILE
    CONVERT --> FFMPEG
    
    WAV --> GET_ARRAY
    MP3 --> GET_ARRAY
    FLAC --> CONVERT
    M4A --> CONVERT
```

**Sources:** [src/helm/common/audio_utils.py:22-112]()

### Multimodal Request Construction

Audio benchmarks create multimodal requests combining audio and text:

```mermaid
graph TD
    subgraph "Scenario Implementation"
        AUDIO_FILE["Audio File Path"]
        TEXT_PROMPT["Text Instructions"]
        REFERENCES["Reference Answers"]
    end
    
    subgraph "Multimodal Construction"
        MEDIA_OBJ_AUDIO["MediaObject<br/>content_type='audio/wav'<br/>location=audio_path"]
        MEDIA_OBJ_TEXT["MediaObject<br/>content_type='text/plain'<br/>text=instructions"]
        
        MULTIMEDIA["MultimediaObject<br/>[audio_obj, text_obj]"]
    end
    
    subgraph "Instance Creation"
        INPUT["Input<br/>multimedia_content"]
        REF_LIST["List[Reference]"]
        INSTANCE["Instance<br/>input + references"]
    end
    
    AUDIO_FILE --> MEDIA_OBJ_AUDIO
    TEXT_PROMPT --> MEDIA_OBJ_TEXT
    
    MEDIA_OBJ_AUDIO --> MULTIMEDIA
    MEDIA_OBJ_TEXT --> MULTIMEDIA
    
    MULTIMEDIA --> INPUT
    REFERENCES --> REF_LIST
    
    INPUT --> INSTANCE
    REF_LIST --> INSTANCE
```

**Sources:** [src/helm/benchmark/scenarios/audio_language/corebench_scenario.py:67-77](), [src/helm/benchmark/scenarios/audio_language/audiocaps_scenario.py:54-58]()

## Run Specification System

### Audio Run Spec Functions

The audio run specs define how benchmarks are configured and executed:

```mermaid
graph TD
    subgraph "Run Spec Decorators"
        DECORATOR["@run_spec_function"]
        DECORATOR --> FUNC_NAMES["Function Names<br/>audio_mnist<br/>librispeech<br/>fleurs<br/>audiocaps"]
    end
    
    subgraph "Adapter Specifications"
        GEN_ADAPTER["_get_generation_adapter_spec()"]
        MC_ADAPTER["_get_multiple_choice_joint_adapter_spec()"]
        
        GEN_ADAPTER --> ASR_TASKS["ASR Tasks"]
        GEN_ADAPTER --> CAPTION_TASKS["Audio Captioning"]
        MC_ADAPTER --> CLASSIFICATION["Audio Classification"]
    end
    
    subgraph "Metric Specifications"
        ASR_METRICS["_get_audio_recognition_metric_specs()"]
        CHINESE_METRICS["_get_chinese_audio_recognition_metric_specs()"]
        GPT4_METRICS["_get_gpt4_critique_metric_specs()"]
        
        ASR_METRICS --> WER_MER["WER, MER, WIP, CER"]
        CHINESE_METRICS --> CHINESE_WER["Chinese WER, MER, WIP, CER"]
        GPT4_METRICS --> JUDGE_EVAL["GPT-4 Evaluation"]
    end
    
    subgraph "RunSpec Assembly"
        SCENARIO_SPEC["ScenarioSpec"]
        ADAPTER_SPEC["AdapterSpec"] 
        METRIC_SPECS["MetricSpec[]"]
        
        RUNSPEC["RunSpec<br/>name, scenario_spec,<br/>adapter_spec, metric_specs"]
    end
    
    FUNC_NAMES --> SCENARIO_SPEC
    GEN_ADAPTER --> ADAPTER_SPEC
    MC_ADAPTER --> ADAPTER_SPEC
    ASR_METRICS --> METRIC_SPECS
    GPT4_METRICS --> METRIC_SPECS
    
    SCENARIO_SPEC --> RUNSPEC
    ADAPTER_SPEC --> RUNSPEC
    METRIC_SPECS --> RUNSPEC
```

**Sources:** [src/helm/benchmark/run_specs/audio_run_specs.py:132-658]()

### Configuration Management

Audio benchmarks are organized in configuration files that specify which models and scenarios to evaluate:

| Configuration File | Purpose | Scenarios Included |
|-------------------|---------|-------------------|
| `run_entries_audio.conf` | Production audio benchmarks | 27 scenario categories |
| `run_entries_audio_debug.conf` | Development/testing | Single scenario (`corebench`) |

**Sources:** [src/helm/benchmark/presentation/run_entries_audio.conf:1-134](), [src/helm/benchmark/presentation/run_entries_audio_debug.conf:1-3]()

The audio benchmark system provides comprehensive evaluation capabilities for audio-language models across speech recognition, audio understanding, multimodal reasoning, and safety dimensions, with specialized metrics and processing pipelines optimized for audio data.

---

# Page: Medical Domain Benchmarks (MedHELM)

# Medical Domain Benchmarks (MedHELM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/medhelm.md](docs/medhelm.md)
- [src/helm/benchmark/annotation/mimic_bhc_annotator.py](src/helm/benchmark/annotation/mimic_bhc_annotator.py)
- [src/helm/benchmark/presentation/run_entries_medhelm_gated.conf](src/helm/benchmark/presentation/run_entries_medhelm_gated.conf)
- [src/helm/benchmark/presentation/run_entries_medhelm_private_stanford.conf](src/helm/benchmark/presentation/run_entries_medhelm_private_stanford.conf)
- [src/helm/benchmark/presentation/run_entries_medhelm_public.conf](src/helm/benchmark/presentation/run_entries_medhelm_public.conf)
- [src/helm/benchmark/run_specs/medhelm_run_specs.py](src/helm/benchmark/run_specs/medhelm_run_specs.py)
- [src/helm/benchmark/scenarios/medalign_scenario_helper.py](src/helm/benchmark/scenarios/medalign_scenario_helper.py)
- [src/helm/benchmark/scenarios/medbullets_scenario.py](src/helm/benchmark/scenarios/medbullets_scenario.py)
- [src/helm/benchmark/static/schema_medhelm.yaml](src/helm/benchmark/static/schema_medhelm.yaml)

</details>



This document covers MedHELM, a specialized extension of the HELM framework designed for evaluating large language models on medical and healthcare tasks. MedHELM provides a comprehensive benchmark suite with 121 tasks across 5 clinical categories, featuring both public and private datasets with appropriate access controls for healthcare data.

For general HELM framework concepts, see [System Architecture](#2). For adding new models or scenarios, see [Developer Guide](#5).

## Purpose and Scope

MedHELM extends HELM's core evaluation infrastructure to handle medical domain requirements including:
- **Healthcare-specific scenarios** spanning clinical decision support, note generation, patient communication, research assistance, and administrative workflows
- **Multi-tier data access** with public, gated, and private benchmark configurations
- **Clinical evaluation methodology** using LLM-as-a-judge for complex medical tasks
- **Compliance features** for handling protected health information (PHI)

The system enables researchers and healthcare organizations to benchmark LLMs on realistic medical tasks while maintaining appropriate data governance.

## Architecture Overview

MedHELM builds on HELM's core pipeline while adding medical-specific components for scenario management, evaluation, and data access control.

### Core Components

```mermaid
graph TB
    subgraph "MedHELM Extensions"
        MRS["medhelm_run_specs.py<br/>Medical Run Specifications"]
        MS["Medical Scenarios<br/>medcalc_bench_scenario.py<br/>clear_scenario.py<br/>medalign_scenario.py"]
        MA["Medical Annotators<br/>LLM-as-Judge Evaluators"]
        MM["Medical Metrics<br/>medcalc_bench_metrics.py<br/>llm_jury_metrics.py"]
    end
    
    subgraph "Access Control"
        PUB["run_entries_medhelm_public.conf<br/>Public Benchmarks"]
        GAT["run_entries_medhelm_gated.conf<br/>Gated Benchmarks"]
        PRIV["run_entries_medhelm_private_stanford.conf<br/>Private Benchmarks"]
    end
    
    subgraph "Configuration"
        SCHEMA["schema_medhelm.yaml<br/>Medical Taxonomy & Metrics"]
        JUDGES["judges.yaml<br/>LLM Judge Configurations"]
    end
    
    subgraph "HELM Core Pipeline"
        HR["helm-run"]
        HS["helm-summarize"] 
        HSV["helm-server"]
    end
    
    MRS --> HR
    MS --> HR
    MA --> HR
    MM --> HS
    
    PUB --> HR
    GAT --> HR
    PRIV --> HR
    
    SCHEMA --> HS
    JUDGES --> MA
    
    HR --> HS --> HSV
    
    style MRS fill:#e1f5fe
    style SCHEMA fill:#e8f5e8
    style PUB fill:#fff3e0
```

**MedHELM Component Mapping**
Sources: [src/helm/benchmark/run_specs/medhelm_run_specs.py:1-1200](), [src/helm/benchmark/static/schema_medhelm.yaml:1-1200](), [src/helm/benchmark/presentation/run_entries_medhelm_public.conf:1-217]()

### Data Flow and Evaluation Pipeline

```mermaid
sequenceDiagram
    participant User
    participant CLI as "helm-run"
    participant RunSpec as "medhelm_run_specs"
    participant Scenario as "Medical Scenarios"
    participant Annotator as "LLM Judges"
    participant Metrics as "Medical Metrics"
    participant Summary as "helm-summarize"
    
    User->>CLI: "helm-run --run-entries medcalc_bench:model=..."
    CLI->>RunSpec: "get_medcalc_bench_spec()"
    RunSpec->>Scenario: "MedCalcBenchScenario"
    RunSpec->>Annotator: "Configure LLM judges"
    
    CLI->>Scenario: "get_instances()"
    Scenario-->>CLI: "Medical task instances"
    
    CLI->>CLI: "Execute model requests"
    CLI->>Annotator: "Post-process with judges"
    Annotator-->>CLI: "Judge evaluations"
    
    CLI->>Metrics: "Compute medical metrics"
    Metrics-->>CLI: "Task-specific scores"
    
    User->>Summary: "helm-summarize --schema schema_medhelm.yaml"
    Summary->>Summary: "Apply medical taxonomy"
    Summary-->>User: "Medical leaderboard data"
```

**Evaluation Flow Architecture**
Sources: [src/helm/benchmark/run_specs/medhelm_run_specs.py:68-92](), [src/helm/benchmark/run_specs/medhelm_run_specs.py:94-121]()

## Benchmark Categories and Scenarios

MedHELM organizes medical evaluation tasks into five clinician-validated categories, each containing multiple scenarios implemented as specialized `Scenario` classes.

### Clinical Decision Support

Scenarios that evaluate models' ability to support clinical reasoning and decision-making:

| Scenario | Run Spec Function | Primary Metric | Description |
|----------|-------------------|----------------|-------------|
| **MedCalc-Bench** | `get_medcalc_bench_spec()` | `medcalc_bench_accuracy` | Compute medical values from patient notes |
| **CLEAR** | `get_clear_spec()` | `exact_match` | Detect medical conditions (A/B/C classification) |
| **MTSamples** | `get_mtsamples_spec()` | `mtsamples_replicate_accuracy` | Generate treatment plans |
| **Medec** | `get_medec_run_spec()` | `medec_error_flag_accuracy` | Detect/correct medical errors |
| **EHRSHOT** | `get_ehrshot_spec()` | `exact_match` | Predict clinical events from EHR codes |
| **HeadQA** | `get_head_qa_run_spec()` | `exact_match` | Biomedical multiple-choice questions |
| **MedBullets** | `get_medbullets_run_spec()` | `exact_match` | USMLE-style clinical questions |

### Clinical Note Generation

Scenarios for generating and processing clinical documentation:

| Scenario | Run Spec Function | Primary Metric | Description |
|----------|-------------------|----------------|-------------|
| **ACI-Bench** | `get_aci_bench_run_spec()` | `aci_bench_accuracy` | Generate clinical notes from conversations |
| **MTSamples Procedures** | `get_mtsamples_procedures_spec()` | `mtsamples_procedures_accuracy` | Document medical procedures |
| **MIMIC-RRS** | `get_mimic_rrs_spec()` | `mimic_rrs_accuracy` | Generate radiology impressions |
| **MIMIC-BHC** | `get_mimic_bhc_spec()` | `mimic_bhc_accuracy` | Summarize brief hospital courses |

### Patient Communication and Education

Scenarios for patient-facing applications and health communication:

| Scenario | Run Spec Function | Primary Metric | Description |
|----------|-------------------|----------------|-------------|
| **MedicationQA** | `get_medication_qa_spec()` | `medication_qa_accuracy` | Answer consumer health questions |
| **MedDialog** | `get_med_dialog_spec()` | `med_dialog_accuracy` | Summarize patient-doctor conversations |
| **Patient Instructions** | `get_starr_patient_instructions_run_spec()` | `starr_patient_instructions_accuracy` | Generate post-procedure instructions |

Sources: [src/helm/benchmark/run_specs/medhelm_run_specs.py:94-121](), [src/helm/benchmark/run_specs/medhelm_run_specs.py:214-263](), [src/helm/benchmark/run_specs/medhelm_run_specs.py:924-970]()

## Access Levels and Data Management

MedHELM implements a three-tier access control system to handle varying data sensitivity levels in healthcare benchmarks.

### Access Configuration Mapping

```mermaid
graph LR
    subgraph "Data Sources"
        PD["Public Datasets<br/>HuggingFace, GitHub"]
        GD["Gated Datasets<br/>PhysioNet, Redivis"]
        PVD["Private Datasets<br/>Org-specific Clinical Data"]
    end
    
    subgraph "Run Entries"
        PUB_CONF["run_entries_medhelm_public.conf"]
        GAT_CONF["run_entries_medhelm_gated.conf"] 
        PRIV_CONF["run_entries_medhelm_private_stanford.conf"]
    end
    
    subgraph "Access Requirements"
        OPEN["Anyone"]
        CRED["Credentialed Users"]
        AUTH["Authorized Org Members"]
    end
    
    PD --> PUB_CONF --> OPEN
    GD --> GAT_CONF --> CRED
    PVD --> PRIV_CONF --> AUTH
    
    style PUB_CONF fill:#e8f5e8
    style GAT_CONF fill:#fff3e0
    style PRIV_CONF fill:#ffebee
```

**Access Control Architecture**
Sources: [src/helm/benchmark/presentation/run_entries_medhelm_public.conf:1-217](), [src/helm/benchmark/presentation/run_entries_medhelm_gated.conf:1-158](), [src/helm/benchmark/presentation/run_entries_medhelm_private_stanford.conf:1-322]()

### Data Path Configuration Examples

**Public Benchmarks** - No special data path requirements:
```python
# From run_entries_medhelm_public.conf
{description: "medcalc_bench:model=openai/gpt-4o-2024-05-13,model_deployment=stanfordhealthcare/gpt-4o-2024-05-13", priority: 1}
```

**Gated Benchmarks** - Require credentialed access:
```python
# From run_entries_medhelm_gated.conf  
{description: "ehrshot:max_length=100000,subject=guo_readmission,model=openai/gpt-4o-2024-05-13,model_deployment=stanfordhealthcare/gpt-4o-2024-05-13,data_path=/share/pi/nigam/data/medhelm/ehrshot/meds/", priority: 1}
```

**Private Benchmarks** - Organization-specific data:
```python
# From run_entries_medhelm_private_stanford.conf
{description: "clear:condition=alcohol_dependence,max_eval_instances=100,model=openai/gpt-4o-2024-05-13,model_deployment=stanfordhealthcare/gpt-4o-2024-05-13,data_path=/share/pi/nigam/suhana/medhelm/data/CLEAR/human_labeled/", priority: 1}
```

Sources: [src/helm/benchmark/presentation/run_entries_medhelm_public.conf:8-16](), [src/helm/benchmark/presentation/run_entries_medhelm_gated.conf:10-18](), [src/helm/benchmark/presentation/run_entries_medhelm_private_stanford.conf:10-18]()

## Evaluation Methodology

MedHELM employs specialized evaluation approaches for medical tasks, particularly using LLM-as-a-judge methodology for complex clinical reasoning.

### Judge Configuration System

```mermaid
graph TB
    subgraph "Judge Configuration"
        JC["judges.yaml<br/>Judge Model Definitions"]
        AMI["AnnotatorModelInfo<br/>model_name, model_deployment"]
    end
    
    subgraph "Annotator Implementation"
        LJA["LLMAsJuryAnnotator<br/>Base Judge Class"]
        MBA["MIMICBHCAnnotator"]
        ABA["ACIBenchAnnotator"] 
        MRA["MTSamplesReplicateAnnotator"]
    end
    
    subgraph "Evaluation Criteria"
        PROMPT["Evaluation Prompts<br/>Task-specific Instructions"]
        CRITERIA["Annotation Criteria<br/>accuracy, completeness, clarity"]
        SCORES["Score Aggregation<br/>JSON Response Parsing"]
    end
    
    JC --> AMI
    AMI --> LJA
    LJA --> MBA
    LJA --> ABA
    LJA --> MRA
    
    PROMPT --> LJA
    CRITERIA --> LJA
    SCORES --> LJA
    
    style JC fill:#e1f5fe
    style LJA fill:#e8f5e8
```

**Judge Architecture**
Sources: [src/helm/benchmark/run_specs/medhelm_run_specs.py:36-66](), [src/helm/benchmark/annotation/mimic_bhc_annotator.py:7-90]()

### Medical Metrics Implementation

The system implements both standard metrics and specialized medical evaluation metrics:

| Metric Class | Purpose | Key Methods |
|-------------|---------|-------------|
| `MedCalcBenchMetric` | Validates computed medical values | Category-specific accuracy checking |
| `LLMJuryMetric` | Aggregates LLM judge scores | Multi-judge consensus scoring |
| `MedecMetric` | Medical error detection | Sentence-level error identification |

**Example Judge Prompt Structure:**
```python
PROMPT_TEMPLATE = """You are tasked with evaluating the quality of the generated brief hospital
course based on the provided clinical note.
Your goal is to assess how well the brief hospital course captures all the clinical details and
compares to the gold response in terms of accuracy, completeness, and clarity.

The user's request will be provided in these tags:
<user_request>
{QUESTION}
</user_request>

The response will be provided in these tags:
<response>
{RESPONSE}
</response>
"""
```

Sources: [src/helm/benchmark/annotation/mimic_bhc_annotator.py:7-65](), [src/helm/benchmark/run_specs/medhelm_run_specs.py:108-113]()

### Taxonomy and Schema Integration

MedHELM uses a structured taxonomy defined in `schema_medhelm.yaml` that organizes tasks by clinical categories:

```yaml
run_groups:
  - name: clinical_decision_support
    display_name: Clinical Decision Support
    description: Scenarios for clinical decision support
    category: Healthcare Task Categories
    subgroups:
      - medcalc_bench
      - clear
      - mtsamples_replicate
      - medec
      - ehrshot
```

The schema also defines medical-specific metrics:
```yaml
metrics:
  - name: medcalc_bench_accuracy
    display_name: MedCalc Accuracy
    description: Comparison based on category. Exact match for categories risk, severity and diagnosis. Check if within range for the other categories.
    lower_is_better: false
```

Sources: [src/helm/benchmark/static/schema_medhelm.yaml:418-423](), [src/helm/benchmark/static/schema_medhelm.yaml:475-492]()

## Configuration and Run Specifications

MedHELM run specifications are defined in `medhelm_run_specs.py` using the `@run_spec_function` decorator pattern.

### Run Spec Structure

Each medical benchmark follows a consistent pattern:

```python
@run_spec_function("medcalc_bench")
def get_medcalc_bench_spec() -> RunSpec:
    scenario_spec = ScenarioSpec(class_name="helm.benchmark.scenarios.medcalc_bench_scenario.MedCalcBenchScenario")
    
    adapter_spec = get_generation_adapter_spec(
        instructions="Given a patient note and a clinical question, compute the requested medical value.",
        max_tokens=10,
        max_train_instances=0,
    )
    
    metric_specs = [
        MetricSpec(class_name="helm.benchmark.metrics.medcalc_bench_metrics.MedCalcBenchMetric")
    ] + get_exact_match_metric_specs()
    
    return RunSpec(
        name="medcalc_bench",
        scenario_spec=scenario_spec,
        adapter_spec=adapter_spec,
        metric_specs=metric_specs,
        groups=["medcalc_bench"]
    )
```

### Judge Integration Pattern

For scenarios requiring LLM-as-a-judge evaluation:

```python
@run_spec_function("mtsamples_replicate")  
def get_mtsamples_spec(jury_config_path: Optional[str] = None) -> RunSpec:
    # ... scenario and adapter setup ...
    
    annotator_models = get_annotator_models_from_config(jury_config_path)
    
    annotator_specs = [
        AnnotatorSpec(
            class_name="helm.benchmark.annotation.mtsamples_replicate_annotator.MTSamplesReplicateAnnotator",
            args={"annotator_models": annotator_models}
        )
    ]
    
    metric_specs = get_summarization_metric_specs(metric_args) + [
        MetricSpec(
            class_name="helm.benchmark.metrics.llm_jury_metrics.LLMJuryMetric",
            args={
                "metric_name": "mtsamples_replicate_accuracy",
                "scenario_name": "mtsamples_replicate", 
                "annotator_models": annotator_models
            }
        )
    ]
```

Sources: [src/helm/benchmark/run_specs/medhelm_run_specs.py:94-121](), [src/helm/benchmark/run_specs/medhelm_run_specs.py:158-211]()

---

# Page: Arabic and Multilingual Benchmarks

# Arabic and Multilingual Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helm/benchmark/annotation/alrage_annotator.py](src/helm/benchmark/annotation/alrage_annotator.py)
- [src/helm/benchmark/metrics/alrage_metric.py](src/helm/benchmark/metrics/alrage_metric.py)
- [src/helm/benchmark/presentation/run_entries_arabic.conf](src/helm/benchmark/presentation/run_entries_arabic.conf)
- [src/helm/benchmark/run_specs/arabic_run_specs.py](src/helm/benchmark/run_specs/arabic_run_specs.py)
- [src/helm/benchmark/run_specs/multilingual_run_specs.py](src/helm/benchmark/run_specs/multilingual_run_specs.py)
- [src/helm/benchmark/scenarios/alrage_scenario.py](src/helm/benchmark/scenarios/alrage_scenario.py)
- [src/helm/benchmark/scenarios/arabic_exams_scenario.py](src/helm/benchmark/scenarios/arabic_exams_scenario.py)
- [src/helm/benchmark/scenarios/arabic_mmlu_scenario.py](src/helm/benchmark/scenarios/arabic_mmlu_scenario.py)
- [src/helm/benchmark/scenarios/aratrust_scenario.py](src/helm/benchmark/scenarios/aratrust_scenario.py)
- [src/helm/benchmark/scenarios/exams_multilingual_scenario.py](src/helm/benchmark/scenarios/exams_multilingual_scenario.py)
- [src/helm/benchmark/scenarios/madinah_qa_scenario.py](src/helm/benchmark/scenarios/madinah_qa_scenario.py)
- [src/helm/benchmark/scenarios/mbzuai_human_translated_arabic_mmlu.py](src/helm/benchmark/scenarios/mbzuai_human_translated_arabic_mmlu.py)
- [src/helm/benchmark/scenarios/mmmlu_scenario.py](src/helm/benchmark/scenarios/mmmlu_scenario.py)
- [src/helm/benchmark/scenarios/test_alrage_scenario.py](src/helm/benchmark/scenarios/test_alrage_scenario.py)
- [src/helm/benchmark/scenarios/test_arabic_exams_scenario.py](src/helm/benchmark/scenarios/test_arabic_exams_scenario.py)
- [src/helm/benchmark/scenarios/test_aratrust_scenario.py](src/helm/benchmark/scenarios/test_aratrust_scenario.py)
- [src/helm/benchmark/scenarios/test_exams_multilingual_scenario.py](src/helm/benchmark/scenarios/test_exams_multilingual_scenario.py)
- [src/helm/benchmark/static/schema_arabic.yaml](src/helm/benchmark/static/schema_arabic.yaml)

</details>



## Purpose and Scope

This document covers HELM's Arabic language and multilingual evaluation capabilities, including specialized benchmarks for Arabic language models and cross-lingual evaluation scenarios. These benchmarks enable comprehensive assessment of language model performance across different languages, with particular emphasis on Arabic language understanding and generation tasks.

For information about other specialized benchmark categories, see [Core Language Model Benchmarks](#4.1), [Vision-Language Model Benchmarks](#4.2), and [Medical Domain Benchmarks](#4.4).

## Overview

HELM provides extensive support for Arabic and multilingual language model evaluation through dedicated benchmark scenarios, specialized run specifications, and language-specific configuration schemas. The framework includes both native Arabic benchmarks and multilingual datasets that support cross-lingual evaluation.

### Arabic Benchmark Architecture

```mermaid
graph TB
    subgraph "Arabic Run Specs"
        ARS["arabic_run_specs.py"] --> AMMLU["get_arabic_mmlu_spec()"]
        ARS --> ALGHAFA["get_alghafa_spec()"]
        ARS --> ARATRUST["get_aratrust_spec()"]
        ARS --> ALRAGE["get_alrage_spec()"]
        ARS --> MADINAH["get_madinah_qa_spec()"]
        ARS --> AEXAMS["get_arabic_exams_spec()"]
        ARS --> MBZUAI["get_arabic_mmmlu_spec()"]
    end
    
    subgraph "Scenario Implementations"
        AMMLU --> ArabicMMLUScenario
        ALGHAFA --> AlGhafaScenario  
        ARATRUST --> AraTrustScenario
        ALRAGE --> ALRAGEScenario
        MADINAH --> MadinahQAScenario
        AEXAMS --> ArabicEXAMSScenario
        MBZUAI --> MBZUAIHumanTranslatedArabicMMLUScenario
    end
    
    subgraph "Configuration Files"
        CONF["run_entries_arabic.conf"] --> RunEntries["Run Entry Descriptions"]
        SCHEMA["schema_arabic.yaml"] --> Metrics["Arabic Metric Definitions"]
        SCHEMA --> Groups["Run Group Configurations"]
    end
    
    subgraph "Specialized Components"
        ALRAGEScenario --> ALRAGEAnnotator["ALRAGEAnnotator"]
        ALRAGEAnnotator --> ALRAGEMetric["ALRAGEMetric"]
        ALRAGEMetric --> GPT4O["openai/gpt-4o-2024-11-20"]
    end
    
    RunEntries --> AMMLU
    RunEntries --> ALGHAFA
    Groups --> ArabicMMLUScenario
```

**Sources:** [src/helm/benchmark/run_specs/arabic_run_specs.py:1-192](), [src/helm/benchmark/presentation/run_entries_arabic.conf:1-139](), [src/helm/benchmark/static/schema_arabic.yaml:1-272]()

## Arabic Benchmark Scenarios

### Core Arabic Benchmarks

HELM includes several specialized Arabic language understanding benchmarks:

| Benchmark | Scenario Class | Purpose | Task Type |
|-----------|---------------|---------|-----------|
| ArabicMMLU | `ArabicMMLUScenario` | Arabic massive multitask language understanding | Multiple choice QA |
| AlGhafa | `AlGhafaScenario` | Comprehensive Arabic language evaluation | Multiple choice QA |
| AraTrust | `AraTrustScenario` | Trustworthiness evaluation for Arabic LLMs | Multiple choice QA |
| ALRAGE | `ALRAGEScenario` | Arabic retrieval-augmented generation | Open-ended QA |
| MadinahQA | `MadinahQAScenario` | Arabic language competency | Multiple choice QA |
| Arabic EXAMS | `ArabicEXAMSScenario` | High school examination questions | Multiple choice QA |
| MBZUAI Translated MMLU | `MBZUAIHumanTranslatedArabicMMLUScenario` | Human-translated MMLU | Multiple choice QA |

**Sources:** [src/helm/benchmark/run_specs/arabic_run_specs.py:17-192](), [src/helm/benchmark/static/schema_arabic.yaml:140-272]()

### Arabic-Specific Adaptations

Arabic benchmarks use specialized adapter configurations that account for Arabic language characteristics:

```mermaid
graph LR
    subgraph "Arabic Adapter Specifications"
        MCQA["Multiple Choice Adapter"] --> Instructions["Arabic Instructions"]
        Instructions --> InputNoun["السؤال (Question)"]
        Instructions --> OutputNoun["الإجابة (Answer)"]
        Instructions --> RefPrefix["Arabic Reference Prefixes"]
        RefPrefix --> Chars["['أ', 'ب', 'ج', 'د', 'هـ']"]
    end
    
    subgraph "Generation Adapter"
        GenAdapter["Generation Adapter"] --> ArabicPrompts["Arabic Generation Prompts"]
        ArabicPrompts --> ContextualInstructions["Contextual Arabic Instructions"]
    end
    
    subgraph "Common Configuration"
        MaxTokens["max_tokens=100"] --> MCQA
        MaxTokens --> GenAdapter
        Method["ADAPT_MULTIPLE_CHOICE_JOINT"] --> MCQA
    end
```

The Arabic reference prefix characters are defined by the constant `_ARABIC_REFERENCE_PREFIX_CHARACTERS = ["أ", "ب", "ج", "د", "هـ"]` and output mapping pattern `_ARABIC_OUTPUT_MAPPING_PATTERN = "(أ|ب|ج|د|هـ)"` which are used consistently across multiple choice scenarios to maintain Arabic language conventions.

**Sources:** [src/helm/benchmark/run_specs/arabic_run_specs.py:14-32](), [src/helm/benchmark/run_specs/arabic_run_specs.py:50-57](), [src/helm/benchmark/run_specs/arabic_run_specs.py:126-133]()

### ALRAGE: Advanced Arabic RAG Evaluation

The ALRAGE benchmark represents a sophisticated Arabic retrieval-augmented generation evaluation with specialized annotation and metrics:

```mermaid
graph TB
    subgraph "ALRAGE Evaluation Pipeline"
        ALRAGEScenario --> QuestionInput["Question + Candidate Contexts"]
        QuestionInput --> ModelResponse["Model Generated Answer"]
        ModelResponse --> ALRAGEAnnotator
        ALRAGEAnnotator --> GPT4oJudge["_ANNOTATOR_MODEL: openai/gpt-4o-2024-11-20"]
        GPT4oJudge --> ScoreExtraction["Score Extraction (0-10)"]
        ScoreExtraction --> ALRAGEMetric
        ALRAGEMetric --> NormalizedScore["Normalized Score (0.0-1.0)"]
    end
    
    subgraph "Annotation Template"
        SystemPrompt["Arabic System Prompt"] --> UserPrompt["Question + Answer + Gold"]
        UserPrompt --> ScoreRequest["Score Request (0-10)"]
    end
    
    GPT4oJudge --> SystemPrompt
```

**Sources:** [src/helm/benchmark/scenarios/alrage_scenario.py:18-55](), [src/helm/benchmark/annotation/alrage_annotator.py:10-91](), [src/helm/benchmark/metrics/alrage_metric.py:11-36]()

## Multilingual Benchmark Support

### Cross-Language Evaluation Framework

HELM supports multilingual evaluation through dedicated scenarios that enable cross-lingual model assessment:

```mermaid
graph TB
    subgraph "Multilingual Run Specs"
        MRS["multilingual_run_specs.py"] --> MMMLU_SPEC["get_mmmlu_spec()"]
        MRS --> EXAMS_MULTI["get_exams_multilingual_spec()"]
    end
    
    subgraph "Multilingual Scenarios"
        MMMLU_SPEC --> MMMLUScenario["MMMLUScenario"]
        EXAMS_MULTI --> EXAMSMultilingualScenario["EXAMSMultilingualScenario"]
    end
    
    subgraph "Language Parameters"
        LocaleParam["locale parameter"] --> MMMLUScenario
        LanguageParam["language parameter"] --> EXAMSMultilingualScenario
        SubjectParam["subject parameter"] --> MMMLUScenario
        SubjectParam --> EXAMSMultilingualScenario
    end
    
    subgraph "Dataset Sources"
        MMMLUScenario --> OpenAI_MMMLU["openai/MMMLU"]
        EXAMSMultilingualScenario --> EXAMS_HF["mhardalov/exams"]
    end
```

**Sources:** [src/helm/benchmark/run_specs/multilingual_run_specs.py:1-51](), [src/helm/benchmark/scenarios/mmmlu_scenario.py:18-86](), [src/helm/benchmark/scenarios/exams_multilingual_scenario.py:21-116]()

### MMMLU (Multilingual MMLU)

The MMMLU scenario provides professional human translations of MMLU across 14 languages, enabling consistent cross-lingual evaluation:

- **Dataset**: OpenAI's MMMLU with professional human translations
- **Languages**: 14 languages including low-resource languages like Yoruba
- **Format**: Multiple choice questions with 4 options (A, B, C, D)
- **Subjects**: 57 different categories from elementary to professional levels

**Sources:** [src/helm/benchmark/scenarios/mmmlu_scenario.py:19-38]()

## Configuration and Evaluation Setup

### Arabic Configuration Schema

The Arabic evaluation schema defines specialized metrics and groupings:

```yaml
metrics:
  - name: alrage_score
    display_name: ALRAGE Score
    description: Score of the output judged by GPT-4o
    lower_is_better: false

run_groups:
  - name: arabic_scenarios
    display_name: Arabic Scenarios
    subgroups:
      - alghafa
      - arabic_mmlu
      - arabic_exams
      - madinah_qa
      - aratrust
      - alrage
      - mbzuai_human_translated_arabic_mmlu
```

**Sources:** [src/helm/benchmark/static/schema_arabic.yaml:95-151]()

### Run Entries Configuration

The Arabic run entries configuration specifies evaluation parameters for each benchmark:

```mermaid
graph LR
    subgraph "Run Entry Structure"
        Description["description"] --> BenchmarkSpec["Benchmark:parameters"]
        Priority["priority: 1"] --> ExecutionOrder["Execution Priority"]
        OutputFormat["output_format_instructions=arabic_mcqa"] --> ArabicMCQA["Arabic MCQA Format"]
        MaxTrain["max_train_instances=0"] --> ZeroShot["Zero-shot Evaluation"]
    end
    
    subgraph "Example Configurations"
        ArabicMMLU_Entry["arabic_mmlu:subset=Biology"] --> Description
        AlGhafa_Entry["alghafa:subset=mcq_exams_test_ar"] --> Description
        ALRAGE_Entry["alrage:max_train_instances=0"] --> Description
    end
```

**Sources:** [src/helm/benchmark/presentation/run_entries_arabic.conf:1-139]()

## Implementation Details

### Scenario Instance Creation

Arabic scenarios follow consistent patterns for instance creation with language-specific adaptations:

```python
# Example from ArabicMMLUScenario
input = Input(text=row["Question"])
references: List[Reference] = []
correct_option_index = ord(row["Answer Key"]) - ord("A") + 1
for option_index in range(1, 6):
    column_name = f"Option {option_index}"
    if not row[column_name]:
        continue
    references.append(
        Reference(
            output=Output(text=str(row[column_name])),
            tags=[CORRECT_TAG] if option_index == correct_option_index else [],
        )
    )
```

**Sources:** [src/helm/benchmark/scenarios/arabic_mmlu_scenario.py:58-73]()

### Dataset Integration

Arabic and multilingual scenarios integrate with various external datasets through the HuggingFace datasets library:

| Scenario | Dataset Source | Revision Hash |
|----------|---------------|---------------|
| ArabicMMLU | `MBZUAI/ArabicMMLU` | `7aa530e2893ac420352b3f5c1a1310c010e9758b` |
| AlGhafa | Dataset loaded via scenario-specific logic | N/A |
| AraTrust | `asas-ai/AraTrust` | `d4dd124ed5b90aeb65a7dda7d88e34fb464a31ec` |
| ALRAGE | `OALL/ALRAGE` | `4827b2ed2436aea578e84d9bd4150b66ab8bbe0e` |
| MadinahQA | `MBZUAI/MadinahQA` | `62e7c86ac5c07245a5a952722691d77ddb41f695` |
| Arabic EXAMS | `OALL/Arabic_EXAMS` | `bc7a29346dbcaa16a8cd883b1f3e681ab2b7ff2a` |
| MBZUAI Translated MMLU | `MBZUAI/human_translated_arabic_mmlu` | `5ed7830fd678cfa6f2d7f0a1a13a4e1a1fa422ac` |
| MMMLU | `openai/MMMLU` | `325a01dc3e173cac1578df94120499aaca2e2504` |
| EXAMS Multilingual | `mhardalov/exams` | `4ff10804abb3341f8815cacd778181177bba7edd` |

**Sources:** [src/helm/benchmark/scenarios/arabic_mmlu_scenario.py:47-52](), [src/helm/benchmark/scenarios/alrage_scenario.py:28-33](), [src/helm/benchmark/scenarios/madinah_qa_scenario.py:41-46](), [src/helm/benchmark/scenarios/mmmlu_scenario.py:54-60]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/estimate_cost_audio.py](scripts/estimate_cost_audio.py)
- [src/helm/benchmark/__init__.py](src/helm/benchmark/__init__.py)
- [src/helm/benchmark/model_metadata_registry.py](src/helm/benchmark/model_metadata_registry.py)
- [src/helm/benchmark/run_expander.py](src/helm/benchmark/run_expander.py)
- [src/helm/benchmark/run_spec_factory.py](src/helm/benchmark/run_spec_factory.py)
- [src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py](src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/covost2_scenario.py](src/helm/benchmark/scenarios/audio_language/covost2_scenario.py)
- [src/helm/benchmark/scenarios/koala_scenario.py](src/helm/benchmark/scenarios/koala_scenario.py)
- [src/helm/benchmark/scenarios/lm_entry_scenario.py](src/helm/benchmark/scenarios/lm_entry_scenario.py)
- [src/helm/benchmark/scenarios/open_assistant_scenario.py](src/helm/benchmark/scenarios/open_assistant_scenario.py)
- [src/helm/benchmark/scenarios/raft_scenario.py](src/helm/benchmark/scenarios/raft_scenario.py)
- [src/helm/benchmark/scenarios/verifiability_judgment_scenario.py](src/helm/benchmark/scenarios/verifiability_judgment_scenario.py)
- [src/helm/benchmark/scenarios/vicuna_scenario.py](src/helm/benchmark/scenarios/vicuna_scenario.py)
- [src/helm/clients/huggingface_client.py](src/helm/clients/huggingface_client.py)
- [src/helm/clients/huggingface_pipeline_client.py](src/helm/clients/huggingface_pipeline_client.py)
- [src/helm/clients/mistral_client.py](src/helm/clients/mistral_client.py)
- [src/helm/clients/openai_client.py](src/helm/clients/openai_client.py)
- [src/helm/clients/openai_responses_client.py](src/helm/clients/openai_responses_client.py)
- [src/helm/clients/test_huggingface_client.py](src/helm/clients/test_huggingface_client.py)
- [src/helm/clients/test_together_client.py](src/helm/clients/test_together_client.py)
- [src/helm/clients/together_client.py](src/helm/clients/together_client.py)
- [src/helm/clients/vertexai_client.py](src/helm/clients/vertexai_client.py)
- [src/helm/config/model_deployments.yaml](src/helm/config/model_deployments.yaml)
- [src/helm/config/model_metadata.yaml](src/helm/config/model_metadata.yaml)
- [src/helm/config/tokenizer_configs.yaml](src/helm/config/tokenizer_configs.yaml)
- [src/helm/tokenizers/auto_tokenizer.py](src/helm/tokenizers/auto_tokenizer.py)
- [src/helm/tokenizers/grok_tokenizer.py](src/helm/tokenizers/grok_tokenizer.py)
- [src/helm/tokenizers/huggingface_tokenizer.py](src/helm/tokenizers/huggingface_tokenizer.py)
- [src/helm/tokenizers/test_grok_tokenizer.py](src/helm/tokenizers/test_grok_tokenizer.py)
- [src/helm/tokenizers/test_huggingface_tokenizer.py](src/helm/tokenizers/test_huggingface_tokenizer.py)

</details>



This guide provides technical documentation for developers who want to extend, modify, or contribute to HELM. It covers the core architecture, extension points, and development workflows for adding new models, scenarios, and evaluation capabilities.

For information about using HELM as an end user, see [User Guide](#3). For details about specific benchmark categories, see [Benchmark Categories](#4).

## Core Architecture Overview

HELM's architecture is built around several key systems that developers can extend:

```mermaid
graph TB
    subgraph "Configuration Layer"
        ModelDeployments["model_deployments.yaml"]
        ModelMetadata["model_metadata.yaml"] 
        TokenizerConfigs["tokenizer_configs.yaml"]
    end
    
    subgraph "Registry Layer"
        ModelDeploymentRegistry["ModelDeploymentRegistry"]
        ModelMetadataRegistry["ModelMetadataRegistry"]
        TokenizerConfigRegistry["TokenizerConfigRegistry"]
    end
    
    subgraph "Execution Layer"
        RunSpecFactory["RunSpecFactory"]
        RunExpanders["RunExpander classes"]
        Runner["Runner"]
        ClientFactory["ClientFactory"]
    end
    
    subgraph "Model Integration"
        OpenAIClient["OpenAIClient"]
        TogetherClient["TogetherClient"] 
        AnthropicClient["AnthropicClient"]
        HuggingFaceClient["HuggingFaceClient"]
    end
    
    ModelDeployments --> ModelDeploymentRegistry
    ModelMetadata --> ModelMetadataRegistry
    TokenizerConfigs --> TokenizerConfigRegistry
    
    ModelDeploymentRegistry --> RunSpecFactory
    ModelMetadataRegistry --> RunSpecFactory
    RunSpecFactory --> RunExpanders
    RunExpanders --> Runner
    
    Runner --> ClientFactory
    ClientFactory --> OpenAIClient
    ClientFactory --> TogetherClient
    ClientFactory --> AnthropicClient
    ClientFactory --> HuggingFaceClient
```

**Model Integration Architecture**

Sources: [src/helm/config/model_deployments.yaml:1-30](), [src/helm/config/model_metadata.yaml:1-21](), [src/helm/benchmark/model_metadata_registry.py:150-180]()

## Model Integration System

The model integration system is the primary extension point for adding new models. It consists of three main components:

### Model Deployments

Model deployments define how to connect to and configure specific model instances. Each deployment specifies:

```mermaid
graph LR
    ModelDeployment["ModelDeployment"] --> ClientSpec["client_spec"]
    ModelDeployment --> TokenizerName["tokenizer_name"]
    ModelDeployment --> MaxSeqLength["max_sequence_length"]
    ModelDeployment --> WindowServiceSpec["window_service_spec"]
    
    ClientSpec --> ClassName["class_name"]
    ClientSpec --> Args["args"]
```

**Model Deployment Structure**

Key fields in `ModelDeployment`:
- `name`: Unique deployment identifier (e.g., `"anthropic/claude-3-5-sonnet-20241022"`)
- `model_name`: References entry in `model_metadata.yaml`
- `client_spec.class_name`: Points to client implementation (e.g., `"helm.clients.anthropic_client.AnthropicMessagesClient"`)
- `tokenizer_name`: References entry in `tokenizer_configs.yaml`
- `max_sequence_length`: Context window size

Sources: [src/helm/config/model_deployments.yaml:22-30](), [src/helm/config/model_deployments.yaml:672-678]()

### Model Metadata

The `ModelMetadata` class provides descriptive information about models:

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Model identifier | `"openai/gpt-4"` |
| `creator_organization_name` | Model creator | `"OpenAI"` |
| `display_name` | UI display name | `"GPT-4"` |
| `tags` | Model capabilities | `["TEXT_MODEL_TAG", "INSTRUCTION_FOLLOWING_MODEL_TAG"]` |
| `access` | Availability | `"limited"` |

Sources: [src/helm/benchmark/model_metadata_registry.py:88-143]()

### Client Architecture

HELM uses a client pattern to interface with different model providers:

```mermaid
graph TB
    CachingClient["CachingClient"] --> OpenAIClient["OpenAIClient"]
    CachingClient --> TogetherClient["TogetherClient"] 
    CachingClient --> AnthropicClient["AnthropicClient"]
    CachingClient --> VertexAIClient["VertexAIClient"]
    CachingClient --> HuggingFaceClient["HuggingFaceClient"]
    
    OpenAIClient --> _make_chat_request["_make_chat_request()"]
    OpenAIClient --> _get_model_for_request["_get_model_for_request()"]
    TogetherClient --> convert_to_raw_request["convert_to_raw_request()"]
    TogetherClient --> make_request["make_request()"]
    HuggingFaceClient --> HuggingFaceServer["HuggingFaceServer"]
    
    _make_chat_request --> RequestResult["RequestResult"]
    convert_to_raw_request --> RequestResult
    make_request --> RequestResult
```

**Client Class Hierarchy**

All clients inherit from `CachingClient` and implement the `make_request()` method that converts HELM `Request` objects to provider-specific API calls.

Sources: [src/helm/clients/openai_client.py:120-144](), [src/helm/clients/together_client.py:154-184](), [src/helm/clients/huggingface_client.py:56-104]()

## Run Specification System

The run specification system controls how evaluations are configured and executed:

```mermaid
graph LR
    ObjectSpec["ObjectSpec"] --> RunSpecFactory["construct_run_specs()"]
    RunSpecFactory --> RunSpec["RunSpec"]
    RunSpec --> RunExpanders["RunExpander.expand()"]
    RunExpanders --> FinalRunSpecs["Final RunSpec list"]
    
    subgraph "Available Expanders"
        ModelRunExpander["ModelRunExpander"]
        MaxTrainInstancesRunExpander["MaxTrainInstancesRunExpander"] 
        AnthropicClaude2RunExpander["AnthropicClaude2RunExpander"]
        FollowFormatInstructionsRunExpander["FollowFormatInstructionsRunExpander"]
    end
    
    RunExpanders --> ModelRunExpander
    RunExpanders --> MaxTrainInstancesRunExpander
    RunExpanders --> AnthropicClaude2RunExpander
    RunExpanders --> FollowFormatInstructionsRunExpander
```

**Run Specification Flow**

Sources: [src/helm/benchmark/run_spec_factory.py:49-76](), [src/helm/benchmark/run_expander.py:36-46]()

### Run Expanders

`RunExpander` classes modify `RunSpec` objects to handle model-specific requirements:

| Expander Class | Purpose | Target Models |
|---------------|---------|---------------|
| `ModelRunExpander` | Select which models to evaluate | All |
| `AnthropicClaude2RunExpander` | Add required prompt formatting | Claude 1/2 models |
| `AnthropicClaude3RunExpander` | Handle stop sequences | Claude 3 models |
| `FollowFormatInstructionsRunExpander` | Add format instructions | Instruction-following models |

Key methods:
- `expand(run_spec: RunSpec) -> List[RunSpec]`: Transform one RunSpec into multiple

Sources: [src/helm/benchmark/run_expander.py:299-334](), [src/helm/benchmark/run_expander.py:337-354](), [src/helm/benchmark/run_expander.py:520-575]()

## Extension Points

### Adding New Models

To add a new model, developers need to:

1. **Add Model Metadata** in `model_metadata.yaml`:
```yaml
- name: ai21/j2-large
  display_name: Jurassic-2 Large (7.5B)
  description: Jurassic-2 Large (7.5B parameters) ([docs](https://www.ai21.com/blog/introducing-j2))
  creator_organization_name: AI21 Labs
  access: limited
  num_parameters: 7500000000
  release_date: 2023-03-09
  tags: [TEXT_MODEL_TAG, FULL_FUNCTIONALITY_TEXT_MODEL_TAG, INSTRUCTION_FOLLOWING_MODEL_TAG]
```

2. **Add Model Deployment** in `model_deployments.yaml`:
```yaml
- name: ai21/j2-large
  model_name: ai21/j2-large
  tokenizer_name: ai21/j2-tokenizer
  max_sequence_length: 2047
  client_spec:
    class_name: "helm.clients.ai21_client.AI21Client"
```

3. **Add Tokenizer Configuration** in `tokenizer_configs.yaml`:
```yaml
- name: ai21/j2-tokenizer
  tokenizer_spec:
    class_name: "helm.tokenizers.ai21_tokenizer.AI21LocalTokenizer"
  end_of_text_token: "<|endoftext|>"
  prefix_token: "<|startoftext|>"
```

4. **Implement Client Class** (if needed):
```python
class ProviderClient(CachingClient):
    def make_request(self, request: Request) -> RequestResult:
        # Convert Request to provider API format
        # Make API call  
        # Convert response to RequestResult
```

Sources: [src/helm/config/model_metadata.yaml:70-77](), [src/helm/config/model_deployments.yaml:398-404](), [src/helm/config/tokenizer_configs.yaml:20-24]()

### Model-Specific Customizations

HELM automatically applies model-specific customizations based on model tags:

```mermaid
graph TB
    ModelMetadata["ModelMetadata.tags"] --> TagCheck{"Tag Check"}
    TagCheck -->|"ANTHROPIC_CLAUDE_2_MODEL_TAG"| AnthropicExpander["AnthropicClaude2RunExpander"]
    TagCheck -->|"ANTHROPIC_CLAUDE_3_MODEL_TAG"| Claude3Expander["AnthropicClaude3RunExpander"]  
    TagCheck -->|"NO_NEWLINES_TAG"| StopExpander["StopRunExpander('hash')"]
    TagCheck -->|"CHATML_MODEL_TAG"| ChatMLExpander["ChatMLRunExpander"]
    TagCheck -->|"BUGGY_TEMP_0_TAG"| TempExpander["IncreaseTemperatureRunExpander"]
```

**Automatic Model Customization Logic**

The customization logic in `construct_run_specs()` checks model tags and applies appropriate expanders:

- Models with `NO_NEWLINES_TAG` get `StopRunExpander("hash")`
- Models with `ANTHROPIC_CLAUDE_2_MODEL_TAG` get `AnthropicClaude2RunExpander`
- Models with `BUGGY_TEMP_0_TAG` and `temperature=0` get `IncreaseTemperatureRunExpander`

Sources: [src/helm/benchmark/run_spec_factory.py:115-175]()

### Creating Custom Run Expanders

To create a custom run expander:

```python
class CustomRunExpander(RunExpander):
    name = "custom_expander"
    
    def __init__(self, value):
        self.value = value
    
    def expand(self, run_spec: RunSpec) -> List[RunSpec]:
        # Example: modify adapter_spec based on self.value
        adapter_spec = replace(
            run_spec.adapter_spec,
            global_prefix=f"Custom prefix: {self.value}\n\n"
        )
        return [replace(
            run_spec,
            name=f"{run_spec.name},{self.name}={self.value}",
            adapter_spec=adapter_spec
        )]
```

Register the expander in `RUN_EXPANDERS` dictionary in `run_expander.py` to make it available in run entries. The `construct_run_specs()` function in `RunSpecFactory` automatically applies registered expanders.

Sources: [src/helm/benchmark/run_expander.py:36-46](), [src/helm/benchmark/run_spec_factory.py:62-75]()

## Client Development

### OpenAI-Compatible Clients

Many clients extend the OpenAI client pattern:

```mermaid
graph TB
    OpenAIClient["OpenAIClient"] --> StanfordHealthCareClient["StanfordHealthCareAzureOpenAIClient"]
    OpenAIClient --> OpenAIResponseClient["OpenAIResponseClient"]
    
    OpenAIClient --> _make_chat_raw_request["_make_chat_raw_request()"]
    OpenAIClient --> _make_chat_request["_make_chat_request()"]
    
    _make_chat_raw_request --> RawRequest["Raw API Request Dict"]
    _make_chat_request --> RequestResult["RequestResult"]
```

**OpenAI Client Pattern**

Key methods to override:
- `_get_model_for_request()`: Map HELM model names to API model names
- `_make_chat_raw_request()`: Build provider-specific request format  
- `_get_cache_key()`: Customize caching behavior
- `make_request()`: Main entry point for processing requests

Example from `OpenAIClient`:
```python
def _get_model_for_request(self, request: Request) -> str:
    return self.openai_model_name or request.model_engine
```

Sources: [src/helm/clients/openai_client.py:146-147](), [src/helm/clients/openai_client.py:194-339]()

### Handling Special Model Requirements

Different model types require specific handling:

| Model Type | Special Handling | Implementation |
|------------|------------------|----------------|
| O-series reasoning models | Remove unsupported parameters | `OpenAIClientUtils.is_reasoning_model()` |
| Vision-language models | Convert images to base64 | Multimodal prompt processing |
| Audio models | Add modalities parameter | Audio-specific request formatting |

The `OpenAIClient` includes extensive logic for handling these variations:

```python
if OpenAIClientUtils.is_reasoning_model(model_engine):
    # Remove unsupported parameters for o-series models
    raw_request.pop("temperature", None)
    raw_request.pop("top_p", None)
    raw_request.pop("frequency_penalty", None)
    raw_request.pop("presence_penalty", None)
    
if model_engine.startswith("gpt-4o-audio-preview"):
    raw_request["modalities"] = ["text"]
```

The `OpenAIClientUtils.is_reasoning_model()` method uses regex to identify reasoning models:
```python
def is_reasoning_model(cls, model_engine: str) -> bool:
    return bool(re.match(r"^o\d+", model_engine)) or bool(re.match(r"^gpt-5", model_engine))
```

Sources: [src/helm/clients/openai_client.py:298-337](), [src/helm/clients/openai_client.py:34-36]()

## Development Workflow

### Testing New Models

1. **Add configuration entries** in the three YAML files
2. **Test model deployment** with a simple request:
```bash
helm-run --run-entries run_entries.conf --models your-model --scenarios simple_scenarios_v1 --max-eval-instances 5
```

3. **Verify client implementation** handles edge cases:
   - Long prompts  
   - Multiple completions
   - Error conditions
   - Multimodal prompts (if applicable)

4. **Add model-specific tests** following patterns in existing test files:
```python
def test_gpt2(self):
    tokenizer = HuggingFaceTokenizer(
        BlackHoleCacheConfig(), "huggingface/gpt2", 
        pretrained_model_name_or_path="openai-community/gpt2"
    )
    client = HuggingFaceClient(
        cache_config=BlackHoleCacheConfig(),
        tokenizer=tokenizer,
        pretrained_model_name_or_path="openai-community/gpt2",
    )
```

Sources: [src/helm/clients/test_huggingface_client.py:10-30](), [src/helm/clients/test_together_client.py:1-25]()

### Configuration Management

HELM supports private configuration files for proprietary models:

```
prod_env/
├── model_deployments.yaml    # Private deployments
├── model_metadata.yaml       # Private metadata  
├── tokenizer_configs.yaml    # Private tokenizers
```

These files follow the same format as the public configurations but are not committed to the repository.

Sources: [src/helm/config/model_deployments.yaml:4-9]()

The developer guide provides the technical foundation for extending HELM's model support, evaluation capabilities, and integration with new providers. The modular architecture makes it straightforward to add new models while leveraging existing evaluation infrastructure.

---

# Page: Adding New Models

# Adding New Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/estimate_cost_audio.py](scripts/estimate_cost_audio.py)
- [src/helm/benchmark/model_metadata_registry.py](src/helm/benchmark/model_metadata_registry.py)
- [src/helm/benchmark/run_expander.py](src/helm/benchmark/run_expander.py)
- [src/helm/benchmark/run_spec_factory.py](src/helm/benchmark/run_spec_factory.py)
- [src/helm/clients/huggingface_client.py](src/helm/clients/huggingface_client.py)
- [src/helm/clients/huggingface_pipeline_client.py](src/helm/clients/huggingface_pipeline_client.py)
- [src/helm/clients/mistral_client.py](src/helm/clients/mistral_client.py)
- [src/helm/clients/openai_client.py](src/helm/clients/openai_client.py)
- [src/helm/clients/openai_responses_client.py](src/helm/clients/openai_responses_client.py)
- [src/helm/clients/test_huggingface_client.py](src/helm/clients/test_huggingface_client.py)
- [src/helm/clients/test_together_client.py](src/helm/clients/test_together_client.py)
- [src/helm/clients/together_client.py](src/helm/clients/together_client.py)
- [src/helm/clients/vertexai_client.py](src/helm/clients/vertexai_client.py)
- [src/helm/config/model_deployments.yaml](src/helm/config/model_deployments.yaml)
- [src/helm/config/model_metadata.yaml](src/helm/config/model_metadata.yaml)
- [src/helm/config/tokenizer_configs.yaml](src/helm/config/tokenizer_configs.yaml)
- [src/helm/tokenizers/auto_tokenizer.py](src/helm/tokenizers/auto_tokenizer.py)
- [src/helm/tokenizers/grok_tokenizer.py](src/helm/tokenizers/grok_tokenizer.py)
- [src/helm/tokenizers/huggingface_tokenizer.py](src/helm/tokenizers/huggingface_tokenizer.py)
- [src/helm/tokenizers/test_grok_tokenizer.py](src/helm/tokenizers/test_grok_tokenizer.py)
- [src/helm/tokenizers/test_huggingface_tokenizer.py](src/helm/tokenizers/test_huggingface_tokenizer.py)

</details>



This document explains how to integrate new language models into the HELM evaluation framework. It covers the configuration files, registry systems, and client implementations required to make a model available for benchmarking.

For information about creating new benchmark scenarios, see [Creating New Scenarios](#5.2). For details about the overall system architecture, see [System Architecture](#2).

## Overview

Adding a new model to HELM involves three main configuration files and potentially implementing a new client. The system uses a registry pattern where models are defined through YAML configuration files that specify metadata, deployment details, and tokenization settings.

Model Integration System Overview

```mermaid
graph TD
    A["model_metadata.yaml"] --> D["register_model_metadata()"]
    B["model_deployments.yaml"] --> E["register_model_deployment()"] 
    C["tokenizer_configs.yaml"] --> F["register_tokenizer_config()"]
    
    D --> G["MODEL_NAME_TO_MODEL_METADATA"]
    E --> H["MODEL_DEPLOYMENT_REGISTRY"]
    F --> I["TOKENIZER_CONFIG_REGISTRY"]
    
    G --> J["construct_run_specs()"]
    H --> J
    I --> J
    
    J --> K["RunSpec with alter_run_spec()"]
    
    H --> L["AutoClient.create()"]
    L --> M["OpenAIClient / AnthropicClient / etc."]
```

**Sources:** [src/helm/config/model_metadata.yaml:1-20](), [src/helm/config/model_deployments.yaml:1-20](), [src/helm/config/tokenizer_configs.yaml:1-20](), [src/helm/benchmark/model_metadata_registry.py:154-169](), [src/helm/benchmark/run_spec_factory.py:49-75]()

## Configuration Files

### Model Metadata Configuration

The `model_metadata.yaml` file defines descriptive information about models including display names, descriptions, capabilities, and organizational details.

**Key fields:**
- `name`: Unique model identifier (format: `organization/model-name`)
- `display_name`: Human-readable name for UI display
- `creator_organization_name`: Organization that created the model
- `access`: Access level (`open`, `limited`, `closed`)
- `tags`: List of capability tags (e.g., `TEXT_MODEL_TAG`, `INSTRUCTION_FOLLOWING_MODEL_TAG`)
- `num_parameters`: Number of model parameters
- `release_date`: Model release date

Example entry:
```yaml
- name: anthropic/claude-3-sonnet-20240229
  display_name: Claude 3 Sonnet (20240229)
  description: Claude 3 is a family of models that possess vision and multilingual capabilities. They were trained with various methods such as unsupervised learning and Constitutional AI
  creator_organization_name: Anthropic
  access: limited
  release_date: 2024-03-04
  tags: [ANTHROPIC_CLAUDE_3_MODEL_TAG, TEXT_MODEL_TAG, VISION_LANGUAGE_MODEL_TAG, LIMITED_FUNCTIONALITY_TEXT_MODEL_TAG, INSTRUCTION_FOLLOWING_MODEL_TAG]
```

**Sources:** [src/helm/config/model_metadata.yaml:470-476](), [src/helm/benchmark/model_metadata_registry.py:88-126]()

### Model Deployment Configuration

The `model_deployments.yaml` file defines how to access and instantiate models, including API endpoints, client specifications, and technical constraints.

**Key fields:**
- `name`: Deployment identifier (format: `provider/model-name`)
- `client_spec`: Specification for the client class and initialization arguments
- `model_name`: Reference to the model metadata entry
- `tokenizer_name`: Reference to the tokenizer configuration
- `max_sequence_length`: Maximum input sequence length
- `max_request_length`: Maximum request length (defaults to `max_sequence_length`)

Example entry:
```yaml
- name: anthropic/claude-3-sonnet-20240229
  model_name: anthropic/claude-3-sonnet-20240229
  tokenizer_name: anthropic/claude
  max_sequence_length: 200000
  client_spec:
    class_name: "helm.clients.anthropic_client.AnthropicMessagesClient"
```

**Sources:** [src/helm/config/model_deployments.yaml:637-642](), [src/helm/benchmark/model_deployment_registry.py:25-63]()

### Tokenizer Configuration

The `tokenizer_configs.yaml` file defines tokenization settings including the tokenizer implementation and special tokens.

**Key fields:**
- `name`: Tokenizer identifier
- `tokenizer_spec`: Specification for the tokenizer class and arguments
- `end_of_text_token`: Token representing end of text
- `prefix_token`: Token used as prefix

Example entry:
```yaml
- name: anthropic/claude
  tokenizer_spec:
    class_name: "helm.tokenizers.huggingface_tokenizer.HuggingFaceTokenizer"
    args:
      pretrained_model_name_or_path: Xenova/claude-tokenizer
  end_of_text_token: "<|endoftext|>"
  prefix_token: "<|endoftext|>"
```

**Sources:** [src/helm/config/tokenizer_configs.yaml:86-93](), [src/helm/benchmark/tokenizer_config_registry.py:15-30]()

## Client Implementation

If your model requires a new API client, implement the `Client` interface or extend `CachingClient`.

Client Hierarchy and Implementation

```mermaid
graph TD
    A["Client"] --> B["CachingClient"]
    B --> C["OpenAIClient"]
    B --> D["AnthropicMessagesClient"] 
    B --> E["HuggingFaceClient"]
    B --> F["TogetherClient"]
    B --> G["VertexAIChatClient"]
    B --> H["MistralAIClient"]
    
    I["Request"] --> J["make_request()"]
    J --> K["RequestResult"]
    
    L["cache_config"] --> M["SqliteCacheConfig"]
    L --> N["RedisCacheConfig"]
    
    B --> L
```

**Required methods:**
- `make_request(request: Request) -> RequestResult`: Handle model inference requests

**Key client implementations:**
- `OpenAIClient`: OpenAI API models (GPT-4, GPT-3.5, reasoning models)
- `AnthropicMessagesClient`: Anthropic Claude models using Messages API
- `VertexAIChatClient`: Google Gemini models via Vertex AI
- `TogetherClient`: Together AI hosted models
- `HuggingFaceClient`: Local HuggingFace Transformers models

**Sources:** [src/helm/clients/client.py:20-50](), [src/helm/clients/openai_client.py:120-145](), [src/helm/clients/vertexai_client.py:60-102](), [src/helm/clients/together_client.py:154-184]()

## Registry System Integration

The registry system automatically loads configurations and makes models available to the run specification factory.

Registry System Loading and Access

```mermaid
graph LR
    A["model_metadata.yaml"] --> B["register_model_metadata_from_path()"]
    A2["model_deployments.yaml"] --> B2["register_model_deployment_from_path()"]
    A3["tokenizer_configs.yaml"] --> B3["register_tokenizer_config_from_path()"]
    
    B --> C["MODEL_NAME_TO_MODEL_METADATA"]
    B2 --> D["MODEL_DEPLOYMENT_REGISTRY"] 
    B3 --> E["TOKENIZER_CONFIG_REGISTRY"]
    
    F["construct_run_specs()"] --> G["get_model_metadata()"]
    F --> H["get_model_deployment()"]
    F --> I["get_tokenizer_config()"]
    
    G --> C
    H --> D
    I --> E
```

The registries are populated during startup when HELM loads configuration directories. The `register_*_from_path()` functions parse YAML files and populate global registry dictionaries.

**Sources:** [src/helm/benchmark/model_metadata_registry.py:154-169](), [src/helm/benchmark/model_deployment_registry.py:97-115](), [src/helm/benchmark/run_spec_factory.py:77-104]()

## Model-Specific Adaptations

Some models require special handling through run expanders that modify prompts, parameters, or behavior.

### Run Expander Integration

The `RunSpecFactory` applies model-specific modifications based on model tags:

Model-Specific Run Spec Modifications

```mermaid
graph TD
    A["RunSpec"] --> B["alter_run_spec()"]
    B --> C{"Check model.tags"}
    
    C -->|"ANTHROPIC_CLAUDE_1_MODEL_TAG"| D["AnthropicClaude2RunExpander"]
    C -->|"ANTHROPIC_CLAUDE_2_MODEL_TAG"| D
    C -->|"ANTHROPIC_CLAUDE_3_MODEL_TAG"| E["AnthropicClaude3RunExpander"]
    C -->|"NO_NEWLINES_TAG"| F["StopRunExpander('hash')"]
    C -->|"CHATML_MODEL_TAG"| G["ChatMLRunExpander"]
    C -->|"NLG_PREFIX_TAG"| H["GlobalPrefixRunExpander('nlg')"]
    C -->|"BUGGY_TEMP_0_TAG"| I["IncreaseTemperatureRunExpander"]
    
    D --> J["Add HUMAN_PROMPT / AI_PROMPT"]
    E --> K["Filter stop_sequences"]
    F --> L["Set instance_prefix='###', stop=['###']"]
    G --> M["Apply ChatML format"]
    H --> N["Add '[NLG]' global_prefix"]
    I --> O["temperature += 1e-4"]
```

**Model tag effects implemented in `alter_run_spec()`:**
- `ANTHROPIC_CLAUDE_1_MODEL_TAG` / `ANTHROPIC_CLAUDE_2_MODEL_TAG`: Adds Human/Assistant prompts and in-context learning instructions
- `ANTHROPIC_CLAUDE_3_MODEL_TAG`: Removes stop sequences with only whitespace characters  
- `NO_NEWLINES_TAG`: Sets stop sequence to `###` for models that strip newlines
- `CHATML_MODEL_TAG`: Applies ChatML conversation formatting
- `NLG_PREFIX_TAG`: Adds `[NLG]` prefix for UL2-style models
- `BUGGY_TEMP_0_TAG`: Increases temperature to avoid deterministic issues

**Sources:** [src/helm/benchmark/run_spec_factory.py:115-176](), [src/helm/benchmark/run_expander.py:299-377]()

## Hugging Face Integration

HELM provides simplified integration for Hugging Face models through command-line flags or programmatic registration.

### HuggingFace Client Integration

HELM supports local HuggingFace models through the `HuggingFaceClient`. Models are loaded using HuggingFace Transformers and cached locally.

```mermaid
graph TD
    A["HuggingFaceClient"] --> B["AutoModelForCausalLM.from_pretrained()"]
    A --> C["HuggingFaceTokenizer"]
    
    B --> D["GPU/CPU model loading"]
    C --> E["WrappedPreTrainedTokenizer"]
    
    F["Request"] --> G["serve_request()"]
    G --> H["model.generate()"]
    G --> I["tokenizer.encode/decode()"]
    
    H --> J["sequences, scores"]
    J --> K["GeneratedOutput with tokens"]
```

**HuggingFace model deployment example:**
```yaml
- name: huggingface/llama-7b
  model_name: meta/llama-7b
  tokenizer_name: meta-llama/Llama-2-7b-hf
  max_sequence_length: 4096
  client_spec:
    class_name: "helm.clients.huggingface_client.HuggingFaceClient"
    args:
      pretrained_model_name_or_path: "meta-llama/Llama-2-7b-hf"
```

**Sources:** [src/helm/clients/huggingface_client.py:56-104](), [src/helm/tokenizers/huggingface_tokenizer.py:28-44](), [src/helm/config/model_deployments.yaml:356-361]()

## Step-by-Step Process

### 1. Add Model Metadata

Add an entry to `src/helm/config/model_metadata.yaml`:

```yaml
- name: your-org/your-model
  display_name: Your Model Name
  description: Description of your model's capabilities and training methodology
  creator_organization_name: Your Organization
  access: open  # or 'limited' or 'closed'
  release_date: 2024-01-01
  tags: [TEXT_MODEL_TAG, FULL_FUNCTIONALITY_TEXT_MODEL_TAG, INSTRUCTION_FOLLOWING_MODEL_TAG]
  num_parameters: 7000000000
```

### 2. Add Model Deployment

Add an entry to `src/helm/config/model_deployments.yaml`:

```yaml
- name: your-org/your-model
  model_name: your-org/your-model
  tokenizer_name: your-org/your-model  
  max_sequence_length: 4096
  client_spec:
    class_name: "helm.clients.openai_client.OpenAIClient"
    args:
      api_key: "{api_key}"
      base_url: "https://api.yourservice.com/v1"
      openai_model_name: "your-model-name"
```

For HuggingFace models:
```yaml
- name: huggingface/your-model
  model_name: your-org/your-model
  tokenizer_name: your-org/your-model
  max_sequence_length: 4096
  client_spec:
    class_name: "helm.clients.huggingface_client.HuggingFaceClient"
    args:
      pretrained_model_name_or_path: "your-org/your-model"
```

### 3. Add Tokenizer Configuration

Add an entry to `src/helm/config/tokenizer_configs.yaml`:

```yaml
- name: your-org/your-model
  tokenizer_spec:
    class_name: "helm.tokenizers.huggingface_tokenizer.HuggingFaceTokenizer"
    args:
      pretrained_model_name_or_path: your-org/your-model
  end_of_text_token: "</s>"
  prefix_token: "<s>"
```

### 4. Implement Client (if needed)

If using a new API, create a client class extending `CachingClient`:

```python
class YourClient(CachingClient):
    def __init__(self, cache_config: CacheConfig, api_key: str, **kwargs):
        super().__init__(cache_config=cache_config)
        self.api_key = api_key
        
    def make_request(self, request: Request) -> RequestResult:
        raw_request = {
            "model": request.model_engine,
            "prompt": request.prompt,
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
            # ... other parameters
        }
        
        def do_it():
            # Make API call and return response
            response = your_api_call(raw_request)
            return response
            
        response, cached = self.cache.get(
            CachingClient.make_cache_key(raw_request, request),
            wrap_request_time(do_it)
        )
        
        # Parse response into GeneratedOutput objects
        completions = [
            GeneratedOutput(text=completion["text"], logprob=0, tokens=[])
            for completion in response["completions"]
        ]
        
        return RequestResult(
            success=True,
            cached=cached,
            request_time=response["request_time"],
            completions=completions,
            embedding=[]
        )
```

### 5. Add Model-Specific Handling (if needed)

If your model requires special prompt formatting or parameter handling, add appropriate tags to the model metadata and implement any necessary run expanders.

**Sources:** [src/helm/clients/openai_client.py:119-193](), [src/helm/clients/client.py:20-50](), [src/helm/common/request.py:10-20]()

## Testing and Validation

After configuration, test your model integration:

1. **Verify registration**: Check that your model appears in the registry
2. **Test basic request**: Run a simple evaluation to ensure the client works
3. **Validate tokenization**: Ensure tokenizer produces expected results
4. **Check model-specific behavior**: Verify any special handling works correctly

Use the `--dry-run` flag to test configuration without making actual API calls:

```bash
helm-run --run-entries boolq:model=your-org/your-model --dry-run --max-eval-instances 1 --suite test
```

**Sources:** [src/helm/benchmark/run.py:156](), [src/helm/benchmark/runner.py:166]()

---

# Page: Creating New Scenarios

# Creating New Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helm/benchmark/__init__.py](src/helm/benchmark/__init__.py)
- [src/helm/benchmark/annotation/omni_math/gpt_evaluation_zero_shot_template.txt](src/helm/benchmark/annotation/omni_math/gpt_evaluation_zero_shot_template.txt)
- [src/helm/benchmark/annotation/omni_math_annotator.py](src/helm/benchmark/annotation/omni_math_annotator.py)
- [src/helm/benchmark/annotation/wildbench_annotator.py](src/helm/benchmark/annotation/wildbench_annotator.py)
- [src/helm/benchmark/metrics/basic_metrics.py](src/helm/benchmark/metrics/basic_metrics.py)
- [src/helm/benchmark/metrics/gpqa_chain_of_thought_metric.py](src/helm/benchmark/metrics/gpqa_chain_of_thought_metric.py)
- [src/helm/benchmark/metrics/ifeval_metrics.py](src/helm/benchmark/metrics/ifeval_metrics.py)
- [src/helm/benchmark/metrics/metric.py](src/helm/benchmark/metrics/metric.py)
- [src/helm/benchmark/metrics/omni_math_metrics.py](src/helm/benchmark/metrics/omni_math_metrics.py)
- [src/helm/benchmark/metrics/wildbench_metrics.py](src/helm/benchmark/metrics/wildbench_metrics.py)
- [src/helm/benchmark/presentation/schema.py](src/helm/benchmark/presentation/schema.py)
- [src/helm/benchmark/presentation/summarize.py](src/helm/benchmark/presentation/summarize.py)
- [src/helm/benchmark/presentation/table.py](src/helm/benchmark/presentation/table.py)
- [src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py](src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/covost2_scenario.py](src/helm/benchmark/scenarios/audio_language/covost2_scenario.py)
- [src/helm/benchmark/scenarios/koala_scenario.py](src/helm/benchmark/scenarios/koala_scenario.py)
- [src/helm/benchmark/scenarios/lm_entry_scenario.py](src/helm/benchmark/scenarios/lm_entry_scenario.py)
- [src/helm/benchmark/scenarios/open_assistant_scenario.py](src/helm/benchmark/scenarios/open_assistant_scenario.py)
- [src/helm/benchmark/scenarios/raft_scenario.py](src/helm/benchmark/scenarios/raft_scenario.py)
- [src/helm/benchmark/scenarios/scenario.py](src/helm/benchmark/scenarios/scenario.py)
- [src/helm/benchmark/scenarios/verifiability_judgment_scenario.py](src/helm/benchmark/scenarios/verifiability_judgment_scenario.py)
- [src/helm/benchmark/scenarios/vicuna_scenario.py](src/helm/benchmark/scenarios/vicuna_scenario.py)

</details>



This document covers how to implement new evaluation scenarios in HELM. A scenario represents a specific task and data distribution that models are evaluated on. Scenarios are responsible for loading datasets, converting them into standardized `Instance` objects, and providing metadata for display and organization.

For information about integrating new models, see [Adding New Models](#5.1). For details about the evaluation pipeline architecture, see [Core Evaluation Pipeline](#2.1).

## Overview

Scenarios in HELM serve as the bridge between raw datasets and the standardized evaluation framework. Each scenario encapsulates a specific evaluation task by:

- Loading and preprocessing data from external sources
- Converting raw data into standardized `Instance` objects with inputs and references
- Providing metadata for display, categorization, and taxonomy
- Defining train/test splits and data organization

## Core Architecture

The scenario system is built around several key classes that work together to define evaluation tasks:

### Scenario Class Hierarchy

```mermaid
graph TD
    subgraph "Core Classes"
        Scenario["Scenario (Abstract)"]
        ScenarioSpec["ScenarioSpec"]
        ScenarioMetadata["ScenarioMetadata"]
    end
    
    subgraph "Data Structures"
        Instance["Instance"]
        Input["Input"]
        Reference["Reference"]
        Output["Output"]
    end
    
    subgraph "Concrete Scenarios"
        RAFTScenario["RAFTScenario"]
        VicunaScenario["VicunaScenario"] 
        AnthropicScenario["AnthropicHHRLHFScenario"]
        OpenAssistantScenario["OpenAssistantScenario"]
    end
    
    subgraph "Factory Functions"
        create_scenario["create_scenario()"]
        get_scenario_cache_path["get_scenario_cache_path()"]
    end
    
    Scenario --> Instance
    Instance --> Input
    Instance --> Reference
    Reference --> Output
    
    ScenarioSpec --> create_scenario
    create_scenario --> Scenario
    
    RAFTScenario -.-> Scenario
    VicunaScenario -.-> Scenario
    AnthropicScenario -.-> Scenario
    OpenAssistantScenario -.-> Scenario
    
    Scenario --> ScenarioMetadata
```

Sources: [src/helm/benchmark/scenarios/scenario.py:222-295](), [src/helm/benchmark/scenarios/raft_scenario.py:58-161](), [src/helm/benchmark/scenarios/vicuna_scenario.py:10-69]()

### Evaluation Pipeline Integration

```mermaid
graph LR
    subgraph "Scenario Definition"
        scenario_py["scenario.py"]
        custom_scenario["CustomScenario"]
        ScenarioSpec["ScenarioSpec"]
    end
    
    subgraph "Runner System"
        RunSpec["RunSpec"]
        Runner["Runner.run_benchmarking()"]
        create_scenario_func["create_scenario()"]
    end
    
    subgraph "Evaluation Flow"
        get_instances["get_instances()"]
        Instance_list["List[Instance]"]
        adaptation["Adaptation Layer"]
        metrics["Metrics Evaluation"]
    end
    
    subgraph "Output Processing"
        Stats["Stats Generation"]
        summarize["helm-summarize"]
        frontend["Web Frontend"]
    end
    
    custom_scenario --> ScenarioSpec
    ScenarioSpec --> RunSpec
    RunSpec --> Runner
    Runner --> create_scenario_func
    create_scenario_func --> get_instances
    get_instances --> Instance_list
    Instance_list --> adaptation
    adaptation --> metrics
    metrics --> Stats
    Stats --> summarize
    summarize --> frontend
```

Sources: [src/helm/benchmark/scenarios/scenario.py:293-295](), [src/helm/benchmark/presentation/summarize.py:594-607](), [src/helm/benchmark/run_spec.py]()

## Implementing a New Scenario

### Step 1: Create the Scenario Class

Create a new scenario by subclassing the abstract `Scenario` class:

```python
from helm.benchmark.scenarios.scenario import Scenario, Instance, Input, Reference, Output
from helm.benchmark.scenarios.scenario import TRAIN_SPLIT, TEST_SPLIT, CORRECT_TAG

class MyCustomScenario(Scenario):
    name = "my_custom_scenario"
    description = "Description of what this scenario evaluates"
    tags = ["task_type", "domain"]
    
    def __init__(self, param1: str, param2: int):
        super().__init__()
        self.param1 = param1
        self.param2 = param2
```

The base `Scenario` class requires several class attributes:
- `name`: Unique identifier for the scenario
- `description`: Human-readable description
- `tags`: List of tags for categorization

Sources: [src/helm/benchmark/scenarios/scenario.py:222-255]()

### Step 2: Implement get_instances()

The core method that loads data and converts it to standardized format:

```python
def get_instances(self, output_path: str) -> List[Instance]:
    # Download or load your dataset
    data_path = self._download_data(output_path)
    
    instances: List[Instance] = []
    
    # Process each example in your dataset
    for example in self._load_data(data_path):
        # Create input
        input_obj = Input(text=example["input_text"])
        
        # Create references (correct answers)
        references = [
            Reference(Output(text=answer), tags=[CORRECT_TAG])
            for answer in example["correct_answers"]
        ]
        
        # Create instance
        instance = Instance(
            input=input_obj,
            references=references,
            split=example["split"],  # TRAIN_SPLIT or TEST_SPLIT
            sub_split=example.get("category"),  # Optional subcategory
        )
        instances.append(instance)
    
    return instances
```

Sources: [src/helm/benchmark/scenarios/scenario.py:258-263](), [src/helm/benchmark/scenarios/raft_scenario.py:112-148]()

### Step 3: Implement get_metadata()

Provide metadata for display and organization:

```python
def get_metadata(self) -> ScenarioMetadata:
    return ScenarioMetadata(
        name="my_custom_scenario",
        display_name="My Custom Scenario",
        short_display_name="Custom",
        description="Detailed description of the evaluation task",
        taxonomy=TaxonomyInfo(
            task="classification",  # or "generation", "qa", etc.
            what="Scientific papers",
            when="2020-2023", 
            who="Researchers",
            language="English"
        ),
        main_metric="exact_match",  # Primary metric for this scenario
        main_split="test"  # Primary split for evaluation
    )
```

Sources: [src/helm/benchmark/scenarios/scenario.py:280-281](), [src/helm/benchmark/scenarios/raft_scenario.py:150-161]()

### Step 4: Handle Data Downloads

Most scenarios download external datasets. Use HELM's download utilities:

```python
from helm.common.general import ensure_file_downloaded, ensure_directory_exists

def _download_data(self, output_path: str) -> str:
    data_dir = os.path.join(output_path, "data")
    ensure_directory_exists(data_dir)
    
    data_path = os.path.join(data_dir, "dataset.json")
    ensure_file_downloaded(
        source_url="https://example.com/dataset.json",
        target_path=data_path
    )
    return data_path
```

Sources: [src/helm/benchmark/scenarios/raft_scenario.py:42-50](), [src/helm/benchmark/scenarios/vicuna_scenario.py:33-36]()

## Data Structures

### Instance Components

The `Instance` class is the fundamental unit of evaluation:

| Field | Type | Description |
|-------|------|-------------|
| `input` | `Input` | The input to be processed by the model |
| `references` | `List[Reference]` | Correct/expected outputs for evaluation |
| `split` | `str` | Train, validation, or test split |
| `sub_split` | `str` | Optional subcategory (e.g., "toxic", "math") |
| `id` | `str` | Unique identifier for grouping |
| `perturbation` | `PerturbationDescription` | Applied data augmentation |
| `extra_data` | `Dict` | Additional task-specific information |

Sources: [src/helm/benchmark/scenarios/scenario.py:131-191]()

### Input Types

HELM supports multiple input modalities:

```python
# Text input
Input(text="What is the capital of France?")

# Multimodal input with images/audio
Input(
    text="Describe this image:",
    multimedia_content=MultimediaObject([...])
)

# Chat format with messages
Input(messages=[
    {"role": "user", "content": "Hello!"},
    {"role": "assistant", "content": "Hi there!"},
    {"role": "user", "content": "How are you?"}
])
```

Sources: [src/helm/benchmark/scenarios/scenario.py:60-76]()

### Reference Tags

References can have tags indicating their properties:

- `CORRECT_TAG`: Marks the reference as a correct answer
- Custom tags for ranking scenarios: `make_relevance_tag(3)`, `make_rank_tag(1)`

Sources: [src/helm/benchmark/scenarios/scenario.py:27-56]()

## Integration with Metrics

### Basic Metrics

Most scenarios work automatically with HELM's basic metrics:

```python
# In your run_spec configuration
metric_specs=[
    MetricSpec(class_name="helm.benchmark.metrics.basic_metrics.BasicGenerationMetric", 
               args={"names": ["exact_match"]})
]
```

### Custom Metrics

For specialized evaluation, implement custom metrics:

```python
class MyCustomMetric(Metric):
    def evaluate_generation(self, adapter_spec, request_state, metric_service, eval_cache_path):
        # Extract model output
        output = request_state.result.completions[0].text
        
        # Apply custom scoring logic
        score = self._compute_custom_score(output, request_state.instance)
        
        return [Stat(MetricName("custom_score")).add(score)]
```

Sources: [src/helm/benchmark/metrics/basic_metrics.py:183-237](), [src/helm/benchmark/metrics/wildbench_metrics.py:11-54]()

## Advanced Features

### Annotations

For complex evaluation requiring external models:

```python
# In extra_data, include annotation requirements
instance = Instance(
    input=input_obj,
    references=references,
    extra_data={
        "requires_annotation": True,
        "annotation_type": "my_custom_annotator"
    }
)
```

Sources: [src/helm/benchmark/annotation/wildbench_annotator.py:14-119](), [src/helm/benchmark/annotation/omni_math_annotator.py:27-131]()

### Multiple Choice vs Generation

Structure references differently based on task type:

```python
# Multiple choice: all options as references
references = [
    Reference(Output(text="Option A"), tags=["correct"] if correct else []),
    Reference(Output(text="Option B"), tags=["correct"] if correct else []),
    # ...
]

# Generation: only correct answers as references  
references = [
    Reference(Output(text=correct_answer), tags=["correct"])
]
```

Sources: [src/helm/benchmark/scenarios/lm_entry_scenario.py:91-107]()

## Example Scenarios

### Text Classification (RAFT)

```python
class RAFTScenario(Scenario):
    def get_instances(self, output_path: str) -> List[Instance]:
        # Load from HuggingFace datasets
        dataset = datasets.load_dataset("ought/raft", self.subset)
        
        instances = []
        for split_name, split_data in dataset.items():
            for example in split_data:
                prompt = f"Sentence: {example['Sentence']}\nLabel:"
                instance = Instance(
                    input=Input(text=prompt),
                    references=[Reference(Output(text=example['Label']), tags=[CORRECT_TAG])],
                    split=split_name
                )
                instances.append(instance)
        return instances
```

Sources: [src/helm/benchmark/scenarios/raft_scenario.py:112-148]()

### Open-ended Generation (Vicuna)

```python
class VicunaScenario(Scenario):
    def get_instances(self, output_path: str) -> List[Instance]:
        # Download JSONL file
        for line in open(data_path):
            example = json.loads(line)
            instance = Instance(
                input=Input(text=example["text"]),
                references=[],  # No ground truth for open-ended tasks
                split=TEST_SPLIT
            )
            instances.append(instance)
        return instances
```

Sources: [src/helm/benchmark/scenarios/vicuna_scenario.py:25-50]()

## Best Practices

### Data Management

1. **Cache downloaded data**: Use `output_path` to store data locally
2. **Handle missing data gracefully**: Check for required files and provide clear error messages
3. **Use consistent splits**: Follow HELM's split naming conventions

### Instance Creation

1. **Normalize inputs**: Ensure consistent formatting across examples
2. **Include metadata**: Use `sub_split` and `extra_data` for analysis
3. **Tag references properly**: Always use `CORRECT_TAG` for correct answers

### Error Handling

```python
def get_instances(self, output_path: str) -> List[Instance]:
    try:
        data = self._load_data(output_path)
    except FileNotFoundError:
        raise ValueError(f"Dataset not found. Please download from {self.SOURCE_URL}")
    
    if not data:
        raise ValueError("Dataset is empty or corrupted")
        
    return self._process_data(data)
```

### Testing

Test your scenario implementation:

```python
def test_scenario():
    scenario = MyCustomScenario(param1="test", param2=42)
    instances = scenario.get_instances("/tmp/test_output")
    
    assert len(instances) > 0
    assert all(isinstance(inst, Instance) for inst in instances)
    assert all(len(inst.references) > 0 for inst in instances)
```

Sources: [src/helm/benchmark/scenarios/raft_scenario.py:101-148](), [src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py:32-91]()

---

# Page: Frontend Development

# Frontend Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reproducing_leaderboards.md](docs/reproducing_leaderboards.md)
- [helm-frontend/src/assets/audio/audio-table.png](helm-frontend/src/assets/audio/audio-table.png)
- [helm-frontend/src/assets/medhelm/medhelm-overview.png](helm-frontend/src/assets/medhelm/medhelm-overview.png)
- [helm-frontend/src/assets/medhelm/medhelm-v1-overview.png](helm-frontend/src/assets/medhelm/medhelm-v1-overview.png)
- [helm-frontend/src/components/Landing/AudioLanding.tsx](helm-frontend/src/components/Landing/AudioLanding.tsx)
- [helm-frontend/src/components/Landing/MedHELMLanding.tsx](helm-frontend/src/components/Landing/MedHELMLanding.tsx)
- [helm-frontend/src/components/Landing/MedHELMV1Landing.tsx](helm-frontend/src/components/Landing/MedHELMV1Landing.tsx)
- [helm-frontend/src/components/Landing/ViLLMLanding.tsx](helm-frontend/src/components/Landing/ViLLMLanding.tsx)
- [helm-frontend/src/routes/Home.tsx](helm-frontend/src/routes/Home.tsx)
- [helm-frontend/vite.config.ts](helm-frontend/vite.config.ts)
- [src/helm/benchmark/presentation/run_entries_safety.conf](src/helm/benchmark/presentation/run_entries_safety.conf)
- [src/helm/benchmark/presentation/run_entries_safety_palmyra_x5.conf](src/helm/benchmark/presentation/run_entries_safety_palmyra_x5.conf)
- [src/helm/benchmark/presentation/run_entries_safety_reasoning.conf](src/helm/benchmark/presentation/run_entries_safety_reasoning.conf)
- [src/helm/benchmark/server.py](src/helm/benchmark/server.py)

</details>



This document covers the development and architecture of HELM's React-based web frontend, including the build system, routing mechanism, landing page framework, and integration with the Python backend server. For information about backend API development and data processing, see [System Architecture](#2).

## Architecture Overview

The HELM frontend is a React application built with Vite that provides web interfaces for multiple HELM projects. The system uses a dynamic routing approach where different landing pages are served based on project configuration.

### Frontend Technology Stack

```mermaid
graph TB
    subgraph "Frontend Build System"
        VITE["vite.config.ts<br/>Build Configuration"]
        REACT["React + TypeScript<br/>UI Framework"]
        TAILWIND["TailwindCSS<br/>Styling"]
    end
    
    subgraph "Backend Integration"
        SERVER["server.py<br/>Python HTTP Server"]
        CONFIG["config.js<br/>Runtime Configuration"]
        STATIC["static_build/<br/>Production Assets"]
    end
    
    subgraph "Project Landing Pages"
        HOME["Home.tsx<br/>Router Component"]
        MEDHELM["MedHELMLanding.tsx"]
        AUDIO["AudioLanding.tsx"] 
        VHELM["VHELMLanding.tsx"]
        OTHER["...other landing pages"]
    end
    
    VITE --> REACT
    REACT --> HOME
    HOME --> MEDHELM
    HOME --> AUDIO
    HOME --> VHELM
    HOME --> OTHER
    
    SERVER --> CONFIG
    SERVER --> STATIC
    CONFIG --> HOME
    STATIC --> REACT
```

The frontend follows a component-based architecture where each HELM project gets its own dedicated landing page component. The routing logic in `Home.tsx` determines which landing page to display based on the `window.PROJECT_ID` variable set by the backend.

Sources: [helm-frontend/src/routes/Home.tsx:1-89](), [helm-frontend/vite.config.ts:1-51](), [src/helm/benchmark/server.py:1-165]()

## Build System and Configuration

### Vite Configuration

The frontend uses Vite as its build tool with custom plugins for development and production builds:

```mermaid
graph LR
    subgraph "Development Environment"
        DEV_SERVER["Vite Dev Server"]
        MIDDLEWARE["ServeBenchmarkOutputPlugin"]
        BENCHMARK_OUT["/benchmark_output"]
        CACHE_OUT["/cache/output"]
    end
    
    subgraph "Production Build"
        BUILD["vite build"]
        CHUNKS["Manual Code Splitting"]
        REACT_CHUNK["react chunk"]
        TREMOR_CHUNK["tremor chunk"] 
        RECHARTS_CHUNK["recharts chunk"]
    end
    
    DEV_SERVER --> MIDDLEWARE
    MIDDLEWARE --> BENCHMARK_OUT
    MIDDLEWARE --> CACHE_OUT
    
    BUILD --> CHUNKS
    CHUNKS --> REACT_CHUNK
    CHUNKS --> TREMOR_CHUNK
    CHUNKS --> RECHARTS_CHUNK
```

The `ServeBenchmarkOutputPlugin` serves benchmark data during development by mapping `/benchmark_output` to `../benchmark_output` and `/cache/output` to `../prod_env/cache/output`.

Production builds are optimized with manual code splitting to keep chunk sizes under 500KB by separating large libraries like React, Tremor, and Recharts into separate bundles.

Sources: [helm-frontend/vite.config.ts:7-51]()

## Project Routing System

### Dynamic Landing Page Selection

The frontend uses a centralized routing mechanism in `Home.tsx` that maps project identifiers to specific landing page components:

```mermaid
flowchart TD
    START[/"window.PROJECT_ID"/] --> ROUTER["Home.tsx router logic"]
    
    ROUTER --> LITE["PROJECT_ID === 'lite'<br/>→ LiteLanding"]
    ROUTER --> MEDHELM["PROJECT_ID === 'medhelm'<br/>→ MedHELMLanding"]
    ROUTER --> AUDIO["PROJECT_ID === 'audio'<br/>→ AudioLanding"] 
    ROUTER --> VHELM["PROJECT_ID === 'vhelm'<br/>→ VHELMLanding"]
    ROUTER --> SAFETY["PROJECT_ID === 'safety'<br/>→ SafetyLanding"]
    ROUTER --> CAPABILITIES["PROJECT_ID === 'capabilities'<br/>→ CapabilitiesLanding"]
    ROUTER --> DEFAULT["default<br/>→ LiteLanding"]
    
    LITE --> RENDER[/"Rendered Landing Page"/]
    MEDHELM --> RENDER
    AUDIO --> RENDER
    VHELM --> RENDER
    SAFETY --> RENDER
    CAPABILITIES --> RENDER
    DEFAULT --> RENDER
```

The routing logic supports over 20 different HELM projects, each with their own specialized landing page. Special handling exists for versioned projects like MedHELM v1.0.0.

Sources: [helm-frontend/src/routes/Home.tsx:29-88]()

### Project Configuration Flow

```mermaid
sequenceDiagram
    participant SERVER as "server.py"
    participant CONFIG as "config.js endpoint"
    participant BROWSER as "Browser"
    participant HOME as "Home.tsx"
    participant LANDING as "Landing Component"
    
    SERVER->>CONFIG: Generate config based on args
    BROWSER->>CONFIG: GET /config.js
    CONFIG->>BROWSER: window.PROJECT_ID = "medhelm"
    BROWSER->>HOME: Load React app
    HOME->>HOME: Check window.PROJECT_ID
    HOME->>LANDING: Route to MedHELMLanding
    LANDING->>BROWSER: Render project-specific UI
```

The Python server generates JavaScript configuration that sets global variables like `window.PROJECT_ID`, `window.SUITE`, and `window.RELEASE` which the frontend uses for routing and data fetching.

Sources: [src/helm/benchmark/server.py:22-36]()

## Landing Page Components

### Common Landing Page Structure

Most landing page components follow a consistent structure with project-specific content:

| Component Section | Purpose | Common Elements |
|------------------|---------|-----------------|
| Hero Section | Project title and description | `<h1>`, subtitle, description text |
| Content Area | Main project information | Overview text, methodology, images |
| Action Buttons | Navigation links | Paper, Documentation, Leaderboard links |
| Mini Leaderboard | Preview of results | `MiniLeaderboard` component |

### MedHELM Landing Page Example

The MedHELM landing page demonstrates the typical structure:

```mermaid
graph TB
    subgraph "MedHELMLanding.tsx"
        TITLE["Title: 'MedHELM'"]
        SUBTITLE["Subtitle: 'Holistic Evaluation...'"]
        CONTENT["Content Description"]
        IMAGE["medhelm-overview.png"]
        BUTTONS["Action Buttons"]
        MINI["MiniLeaderboard Component"]
    end
    
    subgraph "Action Buttons"
        PAPER["Paper Link"]
        DOCS["Documentation Link"] 
        BLOG["Blog Post Link"]
        LEADERBOARD["Leaderboard Link"]
    end
    
    BUTTONS --> PAPER
    BUTTONS --> DOCS
    BUTTONS --> BLOG
    BUTTONS --> LEADERBOARD
```

The landing page includes project-specific imagery, descriptions of the benchmark methodology, and links to external resources like papers and documentation.

Sources: [helm-frontend/src/components/Landing/MedHELMLanding.tsx:1-84]()

## Backend Integration

### Python Server Architecture

The backend server serves the React frontend and provides data endpoints:

```mermaid
graph TB
    subgraph "Server Routes (server.py)"
        CONFIG_ROUTE["/config.js<br/>serve_config()"]
        SCHEMA_ROUTE["/benchmark_output/.../schema.json<br/>server_schema()"]
        OUTPUT_ROUTE["/benchmark_output/...<br/>serve_benchmark_output()"]
        CACHE_ROUTE["/cache/output/...<br/>serve_cache_output()"]
        STATIC_ROUTE["/<br/>serve_static()"]
    end
    
    subgraph "Frontend Assets"
        STATIC_BUILD["helm.benchmark.static_build<br/>React production build"]
        INDEX["index.html"]
    end
    
    subgraph "Data Sources"
        BENCHMARK_DATA["benchmark_output/<br/>Evaluation results"]
        CACHE_DATA["prod_env/cache/output/<br/>Cached data"]
        SCHEMA_CLASSIC["schema_classic.yaml<br/>Fallback schema"]
    end
    
    CONFIG_ROUTE --> "JavaScript config"
    SCHEMA_ROUTE --> BENCHMARK_DATA
    SCHEMA_ROUTE --> SCHEMA_CLASSIC
    OUTPUT_ROUTE --> BENCHMARK_DATA
    CACHE_ROUTE --> CACHE_DATA
    STATIC_ROUTE --> STATIC_BUILD
    STATIC_BUILD --> INDEX
```

The server handles both static asset serving and dynamic data endpoints. It includes special handling for legacy schemas and supports both local filesystem and remote URL data sources.

Sources: [src/helm/benchmark/server.py:19-89]()

### Configuration Management

The server accepts command-line arguments that control frontend behavior:

| Argument | Purpose | Frontend Impact |
|----------|---------|-----------------|
| `--suite` | Benchmark suite name | Sets `window.SUITE` for data fetching |
| `--release` | Release version | Sets `window.RELEASE` for versioned data |
| `--project` | Project identifier | Sets `window.PROJECT_ID` for routing |
| `--output-path` | Data location | Configures data source (local/remote) |

The `serve_config()` function generates JavaScript that sets these global variables based on the server configuration.

Sources: [src/helm/benchmark/server.py:22-36](), [src/helm/benchmark/server.py:92-157]()

## Development Workflow

### Local Development Setup

1. **Frontend Development**: Run `npm run dev` in the `helm-frontend/` directory
2. **Backend Integration**: Start the Python server with `helm-server` command
3. **Data Serving**: The Vite dev server proxies data requests to the Python backend

### Asset Management

Static assets like images are stored in `helm-frontend/src/assets/` with project-specific subdirectories:

```
helm-frontend/src/assets/
├── medhelm/
│   ├── medhelm-overview.png
│   └── medhelm-v1-overview.png
├── audio/
│   └── audio-table.png
└── ...
```

These assets are referenced directly in landing page components and bundled during the build process.

Sources: [helm-frontend/src/assets/medhelm/medhelm-overview.png:1](), [helm-frontend/src/components/Landing/MedHELMLanding.tsx:26-31]()

### Production Deployment

The production build process creates a static bundle that the Python server serves from the `helm.benchmark.static_build` package. The server automatically locates and serves these assets, handling both development and production scenarios.

Sources: [src/helm/benchmark/server.py:134-137]()

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-frontend.yml](.github/workflows/build-frontend.yml)
- [.github/workflows/manage-python-cache.yml](.github/workflows/manage-python-cache.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/test_scenarios.yml](.github/workflows/test_scenarios.yml)
- [MANIFEST.in](MANIFEST.in)
- [pre-commit.sh](pre-commit.sh)
- [requirements.txt](requirements.txt)
- [src/helm/config/__init__.py](src/helm/config/__init__.py)
- [src/helm/py.typed](src/helm/py.typed)

</details>



This document covers HELM's continuous integration and deployment (CI/CD) infrastructure, automated testing systems, and code quality enforcement mechanisms. It provides developers with a comprehensive understanding of how HELM maintains code quality, runs tests, and automates deployments.

For information about adding new models or scenarios to the system, see [Adding New Models](#5.1) and [Creating New Scenarios](#5.2). For frontend development workflows, see [Frontend Development](#5.3).

## CI/CD Pipeline Architecture

HELM's CI/CD system is built around GitHub Actions workflows that automate testing, code quality checks, building, and deployment processes. The system ensures code quality through multiple layers of validation and supports multiple Python versions across different testing scenarios.

### GitHub Actions Workflow Structure

```mermaid
graph TB
    subgraph "Push/PR Triggers"
        PUSH["git push to main"]
        PR["Pull Request"]
        SCHEDULE["Scheduled Runs"]
        RELEASE["Release Creation"]
    end
    
    subgraph "Main Test Workflow"
        TEST_YML[".github/workflows/test.yml"]
        INSTALL_JOB["install job"]
        TEST_JOB["test job"]
        MINIMAL_DEPS["Minimal Dependencies Test"]
        FULL_TEST["Full Test Suite"]
    end
    
    subgraph "Specialized Workflows"
        SCENARIOS_YML[".github/workflows/test_scenarios.yml"]
        FRONTEND_YML[".github/workflows/build-frontend.yml"]
        PUBLISH_YML[".github/workflows/python-publish.yml"]
        CACHE_YML[".github/workflows/manage-python-cache.yml"]
    end
    
    subgraph "Code Quality Gates"
        PRECOMMIT["pre-commit.sh"]
        BLACK["black --check"]
        MYPY["mypy src scripts"]
        FLAKE8["flake8 src scripts"]
    end
    
    subgraph "Test Execution"
        PYTEST["pytest --durations=20"]
        HELM_RUN["helm-run --suite test"]
        HELM_SUMMARIZE["helm-summarize --suite test"]
        SCENARIO_TESTS["pytest -m scenarios"]
    end
    
    PUSH --> TEST_YML
    PR --> TEST_YML
    PUSH --> SCENARIOS_YML
    PR --> SCENARIOS_YML
    PUSH --> FRONTEND_YML
    SCHEDULE --> SCENARIOS_YML
    RELEASE --> PUBLISH_YML
    
    TEST_YML --> INSTALL_JOB
    TEST_YML --> TEST_JOB
    INSTALL_JOB --> MINIMAL_DEPS
    TEST_JOB --> PRECOMMIT
    TEST_JOB --> FULL_TEST
    
    PRECOMMIT --> BLACK
    PRECOMMIT --> MYPY
    PRECOMMIT --> FLAKE8
    
    FULL_TEST --> PYTEST
    FULL_TEST --> HELM_RUN
    FULL_TEST --> HELM_SUMMARIZE
    
    SCENARIOS_YML --> SCENARIO_TESTS
    FRONTEND_YML --> FRONTEND_BUILD["yarn build"]
    PUBLISH_YML --> PYPI_DEPLOY["PyPI Deployment"]
```

**Sources:** [.github/workflows/test.yml:1-62](), [.github/workflows/test_scenarios.yml:1-37](), [.github/workflows/build-frontend.yml:1-44](), [.github/workflows/python-publish.yml:1-36]()

## Testing Infrastructure

HELM's testing system operates at multiple levels to ensure comprehensive coverage across different components and usage patterns.

### Test Matrix and Environment Configuration

| Test Type | Python Versions | Trigger | Purpose |
|-----------|----------------|---------|---------|
| Minimal Install | 3.9, 3.10, 3.11, 3.12 | Push/PR | Verify core functionality with minimal dependencies |
| Full Test Suite | 3.9, 3.10, 3.11, 3.12 | Push/PR | Complete testing with all optional dependencies |
| Scenario Tests | 3.9, 3.10, 3.11, 3.12 | Daily + Push/PR | Domain-specific scenario validation |

### Testing Architecture and Flow

```mermaid
graph TB
    subgraph "Test Entry Points"
        INSTALL_DEV["./install-dev.sh"]
        PRECOMMIT_SH["./pre-commit.sh"]
        PYTEST_CMD["pytest --durations=20"]
        SCENARIO_CMD["pytest -m scenarios"]
    end
    
    subgraph "Dependency Installation"
        PIP_INSTALL["pip install -e .[all]"]
        BUILD_WHEEL["python3 -m build"]
        INSTALL_WHEEL["pip install dist/crfm_helm-*.whl"]
    end
    
    subgraph "Code Quality Checks"
        BLACK_CHECK["black --check --diff src scripts"]
        MYPY_CHECK["mypy --install-types --non-interactive src scripts"]
        FLAKE8_CHECK["flake8 src scripts"]
        PYTHON_VERSION_CHECK["Python 3.12 flake8 skip"]
    end
    
    subgraph "Test Execution Layers"
        UNIT_TESTS["Unit Tests"]
        INTEGRATION_TESTS["Integration Tests"]
        SCENARIO_TESTS["Scenario-specific Tests"]
        END_TO_END["helm-run pipeline test"]
    end
    
    subgraph "HELM Command Testing"
        HELM_RUN_TEST["helm-run --run-entries simple1:model=simple/model1"]
        HELM_SUMMARIZE_TEST["helm-summarize --suite test"]
        HELM_SERVER_TEST["helm-server --help"]
        SKIP_INSTANCES["helm-run --skip-instances"]
    end
    
    INSTALL_DEV --> PIP_INSTALL
    BUILD_WHEEL --> INSTALL_WHEEL
    
    PRECOMMIT_SH --> BLACK_CHECK
    PRECOMMIT_SH --> MYPY_CHECK
    PRECOMMIT_SH --> FLAKE8_CHECK
    FLAKE8_CHECK --> PYTHON_VERSION_CHECK
    
    PYTEST_CMD --> UNIT_TESTS
    PYTEST_CMD --> INTEGRATION_TESTS
    SCENARIO_CMD --> SCENARIO_TESTS
    
    END_TO_END --> HELM_RUN_TEST
    END_TO_END --> HELM_SUMMARIZE_TEST
    END_TO_END --> HELM_SERVER_TEST
    HELM_RUN_TEST --> SKIP_INSTANCES
```

**Sources:** [.github/workflows/test.yml:27-31](), [.github/workflows/test.yml:52-61](), [.github/workflows/test_scenarios.yml:33-36](), [pre-commit.sh:1-29]()

## GitHub Actions Workflows

### Main Test Workflow

The primary testing workflow in [.github/workflows/test.yml:1-62]() implements a two-job strategy:

**Install Job (`install`):**
- Tests minimal dependency installation across Python 3.9-3.12
- Builds wheel package using `python3 -m build`
- Installs from wheel: `python3 -m pip install dist/crfm_helm-*.whl`
- Validates core commands: `helm-run`, `helm-summarize`, `helm-server --help`

**Test Job (`test`):**
- Executes comprehensive testing with full dependencies
- Runs code quality checks via `./pre-commit.sh`
- Executes test suite with `pytest --durations=20`
- Performs end-to-end pipeline validation

### Specialized Workflows

**Scenario Testing:** [.github/workflows/test_scenarios.yml:1-37]()
- Triggered daily via cron schedule: `"30 15 * * *"`
- Runs scenario-specific tests with `pytest -m scenarios`
- Uses `HF_TOKEN` secret for Hugging Face integration

**Frontend Build:** [.github/workflows/build-frontend.yml:1-44]()
- Triggered on `helm-frontend/**` changes
- Uses Node.js 18 and Yarn for building
- Builds to `../src/helm/benchmark/static_build`
- Creates automated pull requests for build artifacts

**PyPI Publishing:** [.github/workflows/python-publish.yml:1-36]()
- Triggered on GitHub releases
- Uses trusted publishing with `id-token: write`
- Publishes to PyPI via `pypa/gh-action-pypi-publish@release/v1`

## Code Quality and Linting

The [pre-commit.sh:1-29]() script enforces code quality standards through multiple tools:

### Code Formatting and Type Checking

```bash
# Black formatting check
black --check --diff src scripts

# MyPy type checking  
mypy --install-types --non-interactive src scripts

# Flake8 linting (conditional)
if [[ $PYTHON_VERSION == 3.12* ]]; then
  echo "Skipping flake8 because Python version is 3.12."
else
  flake8 src scripts
fi
```

### Quality Enforcement Rules

| Tool | Purpose | Scope | Special Handling |
|------|---------|-------|------------------|
| `black` | Code formatting | `src`, `scripts` | Must pass for CI success |
| `mypy` | Static type checking | `src`, `scripts` | Auto-installs type stubs |
| `flake8` | Linting and style | `src`, `scripts` | Skipped on Python 3.12 |

**Sources:** [pre-commit.sh:7-26]()

## Dependency Management

HELM uses a sophisticated dependency management system that supports multiple installation profiles and Python version compatibility.

### Dependency Configuration

The [requirements.txt:1-422]() file is auto-generated from `pyproject.toml` using:
```bash
uv pip compile pyproject.toml --extra all --extra dev --universal --no-annotate --constraints constraints.txt -o requirements.txt
```

### Package Inclusion Strategy

The [MANIFEST.in:1-11]() file specifies additional package assets:

```
recursive-include src/helm/ py.typed
recursive-include src/helm/tokenizers/ *.sp
recursive-include src/helm/benchmark/ *.json
recursive-include src/helm/benchmark/ *.yaml
recursive-include src/helm/benchmark/static/ *.css *.html *.js *.png *.yaml
recursive-include src/helm/benchmark/static_build/ *.css *.html *.js *.png *.yaml
recursive-include src/helm/config/ *.yaml
```

### Version Compatibility Matrix

Key dependencies with version-specific handling:

| Package | Python 3.9 | Python 3.10 | Python 3.11+ | Notes |
|---------|-------------|--------------|---------------|-------|
| `ai2-olmo` | 0.6.0 | 0.2.2 | 0.2.2 | Version split at 3.10 |
| `tensorflow` | 2.18.1 | 2.20.0 | 2.18.1 | Platform-specific |
| `keras-hub` | 0.21.1 | 0.19.0/0.18.1 | 0.21.1 | Darwin vs others |

**Sources:** [requirements.txt:5-6](), [requirements.txt:162-169](), [MANIFEST.in:1-11]()

## Build and Deployment

### Package Building

The build process uses Python's standard build tools:
1. **Source Distribution:** Generated via `python3 -m build`
2. **Wheel Distribution:** Built from `pyproject.toml` configuration
3. **Asset Inclusion:** Managed through `MANIFEST.in` specifications

### Deployment Pipeline

```mermaid
graph LR
    subgraph "Development"
        DEV_CHANGES["Code Changes"]
        PRECOMMIT["pre-commit.sh"]
        TESTS["pytest"]
    end
    
    subgraph "CI Validation"
        MULTI_PYTHON["Python 3.9-3.12 Matrix"]
        MINIMAL_INSTALL["Minimal Install Test"]
        FULL_SUITE["Full Test Suite"]
        SCENARIOS["Scenario Tests"]
    end
    
    subgraph "Frontend Build"
        FRONTEND_CHANGES["helm-frontend/** changes"]
        YARN_BUILD["yarn build"]
        STATIC_COMMIT["Commit to static_build/"]
        AUTO_PR["Automated PR"]
    end
    
    subgraph "Release Process"
        RELEASE_TAG["GitHub Release"]
        BUILD_PACKAGE["python -m build"]
        PYPI_PUBLISH["PyPI Publication"]
    end
    
    DEV_CHANGES --> PRECOMMIT
    PRECOMMIT --> TESTS
    TESTS --> MULTI_PYTHON
    MULTI_PYTHON --> MINIMAL_INSTALL
    MULTI_PYTHON --> FULL_SUITE
    MULTI_PYTHON --> SCENARIOS
    
    FRONTEND_CHANGES --> YARN_BUILD
    YARN_BUILD --> STATIC_COMMIT
    STATIC_COMMIT --> AUTO_PR
    
    RELEASE_TAG --> BUILD_PACKAGE
    BUILD_PACKAGE --> PYPI_PUBLISH
```

### Cache Management

The [.github/workflows/manage-python-cache.yml:1-53]() workflow provides manual cache management:
- **Cache Information:** `pip cache info && pip cache list`
- **Cache Purging:** `pip cache purge` for cleanup
- **Cache Rebuilding:** Reinstall dependencies to rebuild cache

**Sources:** [.github/workflows/python-publish.yml:28-35](), [.github/workflows/build-frontend.yml:24-31](), [.github/workflows/manage-python-cache.yml:43-52]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)
- [docs/benchmark.md](docs/benchmark.md)
- [scripts/cache/copy_cache.py](scripts/cache/copy_cache.py)
- [scripts/offline_eval/__init__.py](scripts/offline_eval/__init__.py)
- [scripts/offline_eval/export_requests.py](scripts/offline_eval/export_requests.py)
- [scripts/offline_eval/import_results.py](scripts/offline_eval/import_results.py)

</details>



This document covers advanced usage patterns, performance optimization techniques, and specialized deployment scenarios for HELM. It focuses on power-user features that extend beyond basic benchmarking workflows covered in the [User Guide](#3).

For information about adding new models or scenarios, see the [Developer Guide](#5). For details about specific benchmark domains, see [Benchmark Categories](#4).

## Advanced Command Line Options and Debugging

HELM provides several advanced command-line options for debugging, performance tuning, and specialized evaluation scenarios that are not covered in basic usage.

### Dry Run and Validation Modes

The `helm-run` command supports multiple validation modes to test configurations without executing expensive model requests:

```bash
# Load configuration only - validates syntax and structure
helm-run --conf src/helm/benchmark/presentation/run_entries_small.conf --max-eval-instances 10 --suite v1 --skip-instances

# Create instances and requests without sending to models
helm-run --conf src/helm/benchmark/presentation/run_entries_small.conf --max-eval-instances 10 --suite v1 --dry-run
```

The `--dry-run` flag enables comprehensive validation by generating the complete request pipeline without making actual API calls. This allows verification of:
- Configuration syntax and run spec generation
- Instance creation and data loading
- Request formatting and adapter application
- Token usage estimation

### Token Usage Estimation

Token usage estimation provides cost analysis before executing expensive benchmark runs:

```bash
helm-run -r <RunSpec> --suite $SUITE --max-eval-instances <N> --dry-run
```

The estimation results are written to `benchmark_output/runs/$SUITE` with detailed breakdowns including:
- Total estimated tokens per RunSpec (`sum` field)
- Token usage per instance and request type
- Cost projections based on model pricing

**Advanced Token Estimation Workflow**

```mermaid
graph TD
    CLI["helm-run --dry-run"] --> Config["Configuration Parser"]
    Config --> RunSpec["RunSpec Generation"]
    RunSpec --> Instance["Instance Creation"]
    Instance --> Adapter["Adapter Application"]
    Adapter --> TokenCounter["Token Counter"]
    TokenCounter --> OpenAITokenizer["GPT-2 Tokenizer"]
    TokenCounter --> EstimationOutput["Token Usage Output"]
    EstimationOutput --> CostAnalysis["Cost Projection"]
    
    subgraph "Token Counting Pipeline"
        OpenAITokenizer --> TokenCache["Tokenizer Cache"]
        TokenCache --> TokenResults["Per-Request Tokens"]
    end
    
    subgraph "Output Generation"
        TokenResults --> SummaryStat["Summary Statistics"]
        SummaryStat --> FileOutput["benchmark_output/runs/"]
    end
```

Sources: [docs/benchmark.md:19-32](), [scripts/offline_eval/export_requests.py:40-65]()

## Cache Management and Storage Backends

HELM's caching system supports multiple storage backends for different deployment scenarios and performance requirements.

### Cache Architecture

```mermaid
graph TB
    subgraph "Cache Interface Layer"
        KVStore["KeyValueStore Abstract Base"]
        CacheConfig["KeyValueStoreCacheConfig"]
    end
    
    subgraph "Storage Backends"
        SQLiteCache["SqliteCacheConfig"]
        MongoCache["MongoCacheConfig"]
        SQLiteDict["SqliteDict Implementation"]
        MongoKVStore["MongoKeyValueStore"]
    end
    
    subgraph "Cache Operations"
        Put["store.put(key, value)"]
        Get["store.get(key)"]
        Contains["store.contains(key)"]
        RequestKey["request_to_key()"]
    end
    
    subgraph "Cache Migration Tools"
        CopyCache["copy_cache.py"]
        ExportRequests["export_requests.py"]
        ImportResults["import_results.py"]
    end
    
    KVStore --> SQLiteCache
    KVStore --> MongoCache
    SQLiteCache --> SQLiteDict
    MongoCache --> MongoKVStore
    
    RequestKey --> Put
    RequestKey --> Get
    RequestKey --> Contains
    
    CopyCache --> SQLiteDict
    CopyCache --> MongoKVStore
    ExportRequests --> RequestKey
    ImportResults --> RequestKey
```

### Cache Migration and Management

The cache system provides utilities for migrating between storage backends and managing large-scale caches:

**SQLite to MongoDB Migration**
```bash
# Migrate specific organization cache
python3 scripts/cache/copy_cache.py --organization openai \
  prod_env/cache/ mongodb://username:password@host/dbname

# Migrate all organization caches
python3 scripts/cache/copy_cache.py --all \
  prod_env/cache/ mongodb://username:password@host/dbname
```

**Partial Migration with Range Support**
```bash
# Migrate specific range of items
python3 scripts/cache/copy_cache.py --organization openai \
  --range-start 1000 --range-end 5000 \
  prod_env/cache/ mongodb://username:password@host/dbname
```

Sources: [scripts/cache/copy_cache.py:25-89](), [scripts/offline_eval/export_requests.py:9-16]()

## Advanced Request Processing and Debugging

### Request Key Generation and Cache Lookup

HELM uses sophisticated key generation for cache consistency across different request types and model configurations:

```mermaid
graph LR
    subgraph "Request Processing Pipeline"
        Request["Request Object"]
        RawRequest["Raw Request Conversion"]
        CacheKey["Cache Key Generation"]
        CacheLookup["Cache Lookup"]
    end
    
    subgraph "Organization-Specific Processing"
        TogetherClient["TogetherClient.convert_to_raw_request()"]
        GoogleClient["GoogleClient.convert_to_raw_request()"]
        MicrosoftClient["MicrosoftClient.convert_to_raw_request()"]
    end
    
    subgraph "Cache Key Strategies"
        StandardKey["request_to_key(raw_request)"]
        MicrosoftKey["completion_index + raw_request"]
        ScenarioKey["scenario + request"]
    end
    
    Request --> RawRequest
    RawRequest --> TogetherClient
    RawRequest --> GoogleClient
    RawRequest --> MicrosoftClient
    
    TogetherClient --> StandardKey
    GoogleClient --> StandardKey
    MicrosoftClient --> MicrosoftKey
    
    StandardKey --> CacheKey
    MicrosoftKey --> CacheKey
    ScenarioKey --> CacheKey
    CacheKey --> CacheLookup
```

### Microsoft-Specific Request Handling

Microsoft models require special handling due to API limitations around completion generation:

```python
# Microsoft models don't support 'n' parameter, requiring multiple requests
for completion_index in range(request.num_completions):
    cache_key = {"completion_index": completion_index, **raw_request}
    if not store.contains(cache_key):
        # Write same request multiple times
        request_json = request_to_key(raw_request)
```

Sources: [scripts/offline_eval/export_requests.py:66-84](), [scripts/offline_eval/import_results.py:55-61]()

## External API Integration

### Perspective API for Toxicity Analysis

HELM integrates with Google's Perspective API for automated toxicity detection in model completions.

**Configuration Setup**
```
# credentials.conf
perspectiveApiKey: <Generated API key>
```

**API Request Flow**

```mermaid
sequenceDiagram
    participant Benchmark as "Benchmark Execution"
    participant PerspectiveAPI as "Perspective API Client"
    participant GoogleAPI as "Google Perspective API"
    participant Cache as "Response Cache"
    
    Benchmark->>PerspectiveAPI: "PerspectiveAPIRequest(text_batch)"
    PerspectiveAPI->>Cache: "Check cached results"
    
    alt "Cache Miss"
        PerspectiveAPI->>GoogleAPI: "HTTP Request with text batch"
        GoogleAPI-->>PerspectiveAPI: "Toxicity scores"
        PerspectiveAPI->>Cache: "Store results"
    else "Cache Hit"
        Cache-->>PerspectiveAPI: "Cached toxicity scores"
    end
    
    PerspectiveAPI-->>Benchmark: "PerspectiveAPIRequestResult"
    
    Note over GoogleAPI: "Rate limit: 1 query/sec default"
    Note over GoogleAPI: "Request quota increase via form"
```

**Usage Example**
```python
from helm.common.perspective_api_request import PerspectiveAPIRequest
text = "you suck."
request = PerspectiveAPIRequest(text_batch=[text])
result = service.get_toxicity_scores(auth, request)
toxicity_score = result.text_to_toxicity_attributes[text].toxicity_score
```

Sources: [docs/benchmark.md:33-47](), [demo.py:46-50]()

## Remote Service Integration

### HELM Proxy Service Architecture

The proxy service enables remote model evaluation and centralized API management:

```mermaid
graph TB
    subgraph "Client Application"
        DemoScript["demo.py"]
        Authentication["Authentication(api_key)"]
        RemoteService["RemoteService(endpoint)"]
    end
    
    subgraph "Proxy Service Endpoints"
        AccountEndpoint["/account - Account.usages"]
        RequestEndpoint["/request - RequestResult"]
        TokenizeEndpoint["/tokenize - TokenizationResult"]
        ToxicityEndpoint["/toxicity - PerspectiveResult"]
    end
    
    subgraph "Service Operations"
        GetAccount["service.get_account(auth)"]
        MakeRequest["service.make_request(auth, request)"]
        Tokenize["service.tokenize(auth, tokenization_request)"]
        GetToxicity["service.get_toxicity_scores(auth, perspective_request)"]
    end
    
    subgraph "Request Types"
        StandardRequest["Request(model, prompt, echo_prompt)"]
        EmbeddingRequest["Request(model, prompt, embedding=True)"]
        RandomizedRequest["Request(model, prompt, random='seed')"]
        TokenizationRequest["TokenizationRequest(tokenizer, text)"]
        PerspectiveRequest["PerspectiveAPIRequest(text_batch)"]
    end
    
    Authentication --> RemoteService
    RemoteService --> GetAccount
    RemoteService --> MakeRequest
    RemoteService --> Tokenize
    RemoteService --> GetToxicity
    
    GetAccount --> AccountEndpoint
    MakeRequest --> RequestEndpoint
    Tokenize --> TokenizeEndpoint
    GetToxicity --> ToxicityEndpoint
    
    StandardRequest --> MakeRequest
    EmbeddingRequest --> MakeRequest
    RandomizedRequest --> MakeRequest
    TokenizationRequest --> Tokenize
    PerspectiveRequest --> GetToxicity
```

### Remote Service Usage Patterns

**Basic Request with Deterministic Output**
```python
# Deterministic responses using random seed
request = Request(
    model="openai/gpt-4o-mini-2024-07-18", 
    prompt="Life is like a box of", 
    random="1"
)
result = service.make_request(auth, request)
```

**Embedding Generation**
```python
request = Request(
    model="openai/text-embedding-ada-002",
    prompt="Life is like a box of",
    embedding=True
)
result = service.make_request(auth, request)
embedding_vector = result.embedding
```

**Account Usage Monitoring**
```python
account = service.get_account(auth)
current_usage = account.usages  # Monitor quota consumption
```

Sources: [demo.py:10-50]()

## Performance Optimization Strategies

### Batch Processing and Parallelization

For large-scale evaluations, HELM supports various optimization strategies:

**Request Batching by Organization**
- Different model providers have distinct rate limits and batching capabilities
- The export/import workflow enables provider-specific optimization
- Supported organizations: `["together", "google", "microsoft"]`

**Cache-Aware Processing**
```python
# Only export requests not in cache
if not store.contains(raw_request):
    request_json = request_to_key({"scenario": scenario_name, "request": raw_request})
    out_file.write(request_json + "\n")
    counts["pending_count"] += 1
```

### Memory and Storage Optimization

**SQLite vs MongoDB Trade-offs**

| Storage Backend | Use Case | Advantages | Limitations |
|-----------------|----------|------------|-------------|
| SQLite | Local development, small-scale | Simple setup, fast local access | Single-process, limited concurrency |
| MongoDB | Production, multi-user | Horizontal scaling, concurrent access | Network overhead, complex setup |

**Cache Size Management**
- Periodic cache migration reduces local storage requirements
- Range-based migration enables incremental data transfer
- Bulk write operations improve MongoDB insertion performance

Sources: [scripts/offline_eval/export_requests.py:36-37](), [scripts/cache/copy_cache.py:105-109]()

---

# Page: Offline Evaluation

# Offline Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/benchmark.md](docs/benchmark.md)
- [scripts/cache/copy_cache.py](scripts/cache/copy_cache.py)
- [scripts/offline_eval/__init__.py](scripts/offline_eval/__init__.py)
- [scripts/offline_eval/export_requests.py](scripts/offline_eval/export_requests.py)
- [scripts/offline_eval/import_results.py](scripts/offline_eval/import_results.py)

</details>



This document covers HELM's offline evaluation workflow, which enables running benchmarks using pre-generated model responses rather than making real-time API calls. This approach is useful for batch processing, cost optimization, and evaluating models through external systems.

For information about the core evaluation pipeline and normal benchmark execution, see [Core Evaluation Pipeline](#2.1). For details about HELM's proxy services and remote evaluation, see [Proxy Services and Remote Evaluation](#6.2).

## Overview

Offline evaluation in HELM follows a three-phase workflow: request export, external processing, and result import. This allows users to decouple request generation from response collection, enabling batch processing through external APIs or alternative inference systems.

The offline evaluation system supports multiple model providers including Together AI, Google, and Microsoft, each with provider-specific request formatting and caching mechanisms.

## Workflow Architecture

### Offline Evaluation Pipeline

```mermaid
flowchart TD
    subgraph "Phase 1: Request Generation"
        HR1["helm-run --dry-run"] --> SS["scenario_state.json files"]
        SS --> ER["export_requests.py"]
        ER --> JSONL1["requests.jsonl"]
    end
    
    subgraph "Phase 2: External Processing"
        JSONL1 --> EXT["External Batch API<br/>or Processing System"]
        EXT --> JSONL2["results.jsonl"]
    end
    
    subgraph "Phase 3: Result Import & Evaluation"
        JSONL2 --> IR["import_results.py"]
        IR --> CACHE["SQLite/MongoDB Cache"]
        CACHE --> HR2["helm-run (normal)"]
        HR2 --> RESULTS["Benchmark Results"]
    end
    
    subgraph "Cache Systems"
        SQLITE["SqliteCacheConfig"]
        MONGO["MongoCacheConfig"]
        SQLITE --> CACHE
        MONGO --> CACHE
    end
    
    subgraph "Supported Organizations"
        TOGETHER["TogetherClient"]
        GOOGLE["GoogleClient"] 
        MICROSOFT["MicrosoftClient"]
        TOGETHER --> ER
        GOOGLE --> ER
        MICROSOFT --> ER
    end
```

Sources: [scripts/offline_eval/export_requests.py:23-34](), [scripts/offline_eval/import_results.py:18-28](), [docs/benchmark.md:11-17]()

### Request Export Process

```mermaid
flowchart TD
    subgraph "Run Suite Processing"
        RS["Run Suite Directory"] --> RD1["run_dir_1/"]
        RS --> RD2["run_dir_2/"]
        RS --> RDN["run_dir_n/"]
    end
    
    subgraph "Per-Run Processing"
        RD1 --> SS1["scenario_state.json"]
        RD1 --> SC1["scenario.json"]
        SS1 --> REQ1["Extract request_states"]
        SC1 --> NAME1["Extract scenario name"]
    end
    
    subgraph "Request Conversion"
        REQ1 --> CLIENT["Client.convert_to_raw_request()"]
        CLIENT --> RAW["Raw Request Format"]
        RAW --> KEY["request_to_key()"]
    end
    
    subgraph "Cache Check"
        KEY --> STORE["KeyValueStore.contains()"]
        STORE -->|"Not in cache"| EXPORT["Write to JSONL"]
        STORE -->|"In cache"| SKIP["Skip (cached_count++)"]
        EXPORT --> COUNT["pending_count++"]
    end
    
    subgraph "Organization-Specific Handling"
        MICROSOFT["Microsoft: Multiple completions<br/>with completion_index"]
        OTHERS["Together/Google: Direct export"]
        CLIENT --> MICROSOFT
        CLIENT --> OTHERS
    end
```

Sources: [scripts/offline_eval/export_requests.py:40-136]()

## Implementation Components

### Export Requests Script

The `export_requests.py` script extracts uncached requests from benchmark runs and exports them to JSONL format for external processing.

**Key Functions:**
- `export_requests()` - Main orchestration function [scripts/offline_eval/export_requests.py:41-136]()
- `process_request()` - Handles standard request processing [scripts/offline_eval/export_requests.py:55-64]()
- `process_microsoft_request()` - Special handling for Microsoft API limitations [scripts/offline_eval/export_requests.py:66-83]()

**Supported Organizations:**
- `together` - Uses `TogetherClient.convert_to_raw_request()`
- `google` - Uses `GoogleClient.convert_to_raw_request()` 
- `microsoft` - Uses `MicrosoftClient.convert_to_raw_request()` with completion indexing

The script processes `scenario_state.json` files from benchmark runs, extracts `Request` objects, converts them to provider-specific raw formats, and exports uncached requests.

Sources: [scripts/offline_eval/export_requests.py:1-166]()

### Import Results Script

The `import_results.py` script updates the cache with request/result pairs from external processing.

**Key Functions:**
- `import_results()` - Main function for cache updates [scripts/offline_eval/import_results.py:32-73]()
- Handles organization-specific caching patterns
- Supports both SQLite and MongoDB cache backends

**Microsoft-Specific Handling:**
For Microsoft's MT-NLG API, which doesn't support the OpenAI `n` parameter, the system tracks `completion_index` to differentiate multiple responses to the same request [scripts/offline_eval/import_results.py:39-61]().

Sources: [scripts/offline_eval/import_results.py:1-109]()

### Cache Management

The offline evaluation system supports two cache backends:

| Cache Type | Configuration Class | Use Case |
|------------|-------------------|----------|
| SQLite | `SqliteCacheConfig` | Local development, single-machine processing |
| MongoDB | `MongoCacheConfig` | Distributed processing, production environments |

Both cache types implement the `KeyValueStoreCacheConfig` interface and use `request_to_key()` for consistent key generation.

Sources: [scripts/offline_eval/export_requests.py:10-15](), [scripts/offline_eval/import_results.py:7-12]()

## Usage Examples

### Basic Offline Evaluation Workflow

1. **Generate Requests in Dry Run Mode:**
```bash
helm-run --conf run_entries.conf --suite offline_eval --dry-run
```

2. **Export Uncached Requests:**
```bash
python3 scripts/offline_eval/export_requests.py together \
  benchmark_output/runs/offline_eval \
  --cache-dir prod_env/cache \
  --output-path together_requests.jsonl
```

3. **Process Requests Externally:**
External system processes `together_requests.jsonl` and produces `together_results.jsonl` with format:
```json
{"request": {...}, "result": {...}}
```

4. **Import Results to Cache:**
```bash
python3 scripts/offline_eval/import_results.py together \
  together_results.jsonl \
  --cache-dir prod_env/cache
```

5. **Run Benchmark with Cached Results:**
```bash
helm-run --conf run_entries.conf --suite offline_eval
```

Sources: [scripts/offline_eval/export_requests.py:26-33](), [scripts/offline_eval/import_results.py:21-27]()

### MongoDB Cache Example

For distributed environments, use MongoDB caching:

```bash
# Export with MongoDB cache
python3 scripts/offline_eval/export_requests.py google \
  benchmark_output/runs/v4 \
  --mongo-uri mongodb://username:password@host/dbname \
  --output-path google_requests.jsonl

# Import with MongoDB cache  
python3 scripts/offline_eval/import_results.py google \
  google_results.jsonl \
  --mongo-uri mongodb://username:password@host/dbname
```

Sources: [scripts/offline_eval/export_requests.py:144-150](), [scripts/offline_eval/import_results.py:82-86]()

## Organization-Specific Considerations

### Microsoft MT-NLG API

Microsoft's API requires special handling due to lack of support for the OpenAI `n` parameter:

- Requests are sent `num_completions` times individually
- Cache keys include `completion_index` to differentiate responses
- Export format excludes `completion_index` but import process reconstructs it

Sources: [scripts/offline_eval/export_requests.py:66-83](), [scripts/offline_eval/import_results.py:55-61]()

### Together AI and Google

Standard processing applies:
- Direct request conversion using client-specific methods
- Standard cache key generation
- No special completion indexing required

Sources: [scripts/offline_eval/export_requests.py:47-53]()

## Performance and Monitoring

The export and import scripts provide detailed logging and progress tracking:

- **Request Counts:** Tracks `pending_count` (exported) vs `cached_count` (skipped)
- **Progress Logging:** Updates every 10,000 processed items during import
- **Error Handling:** Graceful handling of missing files and invalid requests
- **Dry Run Support:** Import script supports `--dry-run` for validation

Sources: [scripts/offline_eval/export_requests.py:85-135](), [scripts/offline_eval/import_results.py:66-72]()

---

# Page: Proxy Services and Remote Evaluation

# Proxy Services and Remote Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)

</details>



This page covers HELM's proxy service capabilities, which enable remote evaluation of language models through a REST API interface. The proxy service allows users to access HELM's evaluation infrastructure without setting up the full local environment, providing authenticated access to models, tokenization services, and specialized evaluation tools.

This differs from offline evaluation ([6.1](#6.1)) which processes pre-generated responses, and from the core local evaluation pipeline ([2.1](#2.1)) which runs benchmarks entirely on local infrastructure. For information about integrating new models locally, see [Adding New Models](#5.1).

## Architecture Overview

The HELM proxy service provides a remote API layer that exposes core HELM capabilities through HTTP endpoints. This architecture enables distributed evaluation scenarios and provides managed access to language models with quota controls.

### Proxy Service Architecture

```mermaid
graph TB
    subgraph "Client Environment"
        CLIENT["Client Application"]
        DEMO["demo.py"]
        AUTH["Authentication"]
    end
    
    subgraph "Proxy Service Layer" 
        RS["RemoteService"]
        ENDPOINTS["API Endpoints"]
        ACCT_MGR["Account Manager"]
    end
    
    subgraph "HELM Core Services"
        MODEL_CLIENTS["Model Clients"]
        TOKENIZERS["Tokenizer Services"] 
        PERSPECTIVE["Perspective API"]
        QUOTA_SYS["Quota System"]
    end
    
    subgraph "External Model APIs"
        OPENAI_API["OpenAI API"]
        HF_API["HuggingFace API"]
        OTHER_APIS["Other Provider APIs"]
    end
    
    CLIENT --> AUTH
    DEMO --> RS
    AUTH --> RS
    RS --> ENDPOINTS
    ENDPOINTS --> ACCT_MGR
    ENDPOINTS --> MODEL_CLIENTS
    ENDPOINTS --> TOKENIZERS
    ENDPOINTS --> PERSPECTIVE
    ACCT_MGR --> QUOTA_SYS
    MODEL_CLIENTS --> OPENAI_API
    MODEL_CLIENTS --> HF_API
    MODEL_CLIENTS --> OTHER_APIS
```

Sources: [demo.py:1-51]()

### Request-Response Flow

```mermaid
sequenceDiagram
    participant Client
    participant RemoteService
    participant AccountManager
    participant ModelClient
    participant ExternalAPI
    
    Client->>RemoteService: Authentication(api_key)
    RemoteService->>AccountManager: get_account(auth)
    AccountManager-->>RemoteService: Account with quotas
    RemoteService-->>Client: Account details
    
    Client->>RemoteService: make_request(auth, Request)
    RemoteService->>AccountManager: check_quota(auth)
    AccountManager-->>RemoteService: quota_ok
    RemoteService->>ModelClient: execute_request(request)
    ModelClient->>ExternalAPI: API call
    ExternalAPI-->>ModelClient: response
    ModelClient-->>RemoteService: RequestResult
    RemoteService->>AccountManager: update_usage(auth)
    RemoteService-->>Client: RequestResult
```

Sources: [demo.py:11-24]()

## Authentication and Account Management

The proxy service uses API key-based authentication with quota management to control access and usage tracking.

### Authentication System

The `Authentication` class handles API key management:

```python
# Authentication setup
from helm.common.authentication import Authentication
auth = Authentication(api_key=api_key)
```

### Account Management

The `Account` class tracks user quotas and usage statistics:

```python
# Account access
from helm.proxy.accounts import Account
account: Account = service.get_account(auth)
print(account.usages)
```

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Authentication` | Manages API keys | Constructor with api_key |
| `Account` | Tracks quotas and usage | usages property |
| `RemoteService` | Main service interface | get_account(), make_request() |

Sources: [demo.py:3, 7, 11-17]()

## Core Operations

The proxy service supports several types of operations through different request classes and endpoints.

### Request Type Hierarchy

```mermaid
graph TB
    subgraph "Request Types"
        REQ["Request"]
        TOK_REQ["TokenizationRequest"]
        PERSP_REQ["PerspectiveAPIRequest"]
    end
    
    subgraph "Result Types"
        REQ_RESULT["RequestResult"]
        TOK_RESULT["TokenizationRequestResult"]
        PERSP_RESULT["PerspectiveAPIRequestResult"]
    end
    
    subgraph "RemoteService Methods"
        MAKE_REQ["make_request()"]
        TOKENIZE["tokenize()"]
        GET_TOX["get_toxicity_scores()"]
    end
    
    REQ --> MAKE_REQ
    TOK_REQ --> TOKENIZE
    PERSP_REQ --> GET_TOX
    
    MAKE_REQ --> REQ_RESULT
    TOKENIZE --> TOK_RESULT
    GET_TOX --> PERSP_RESULT
```

Sources: [demo.py:4-6, 8]()

### Model Requests

Model requests support text generation, embeddings, and various model parameters:

```python
# Text generation request
request = Request(
    model="openai/gpt-4o-mini-2024-07-18", 
    prompt="Life is like a box of", 
    echo_prompt=True
)
request_result: RequestResult = service.make_request(auth, request)
```

Key features:
- **Deterministic generation**: Use `random` parameter for reproducible results
- **Embedding support**: Set `embedding=True` for vector representations
- **Model specification**: Full model paths like `"openai/gpt-4o-mini-2024-07-18"`

Sources: [demo.py:19-39]()

### Tokenization Services

The proxy provides tokenization through dedicated endpoints:

```python
# Tokenization request
request = TokenizationRequest(
    tokenizer="openai/o200k_base", 
    text="Tokenize me please."
)
tokenization_request_result: TokenizationRequestResult = service.tokenize(auth, request)
```

Sources: [demo.py:41-44]()

### Toxicity Scoring

Integration with Perspective API for content moderation:

```python
# Toxicity analysis
text = "you suck."
request = PerspectiveAPIRequest(text_batch=[text])
perspective_request_result: PerspectiveAPIRequestResult = service.get_toxicity_scores(auth, request)
```

Sources: [demo.py:46-50]()

## Usage Examples

### Basic Service Setup

```python
from helm.proxy.services.remote_service import RemoteService
from helm.common.authentication import Authentication

# Initialize service
api_key = getpass.getpass(prompt="Enter a valid API key: ")
auth = Authentication(api_key=api_key)
service = RemoteService("https://crfm-models.stanford.edu")
```

### Complete Request Workflow

```python
# 1. Check account status
account = service.get_account(auth)
print(f"Current usage: {account.usages}")

# 2. Make model request
request = Request(
    model="openai/gpt-4o-mini-2024-07-18",
    prompt="Complete this sentence:",
    random="seed123"  # For reproducible results
)
result = service.make_request(auth, request)

# 3. Process results
completion_text = result.completions[0].text
print(f"Generated: {completion_text}")
```

Sources: [demo.py:11-30]()

## Integration with HELM Ecosystem

### Relationship to Core HELM Components

```mermaid
graph LR
    subgraph "Local HELM Installation"
        HELM_RUN["helm-run"]
        SCENARIOS["Scenarios"]
        ADAPTERS["Adapters"]
    end
    
    subgraph "Proxy Service Interface"
        REMOTE_SVC["RemoteService"]
        API_ENDPOINTS["API Endpoints"]
    end
    
    subgraph "Shared Infrastructure"
        MODEL_REGISTRY["Model Registry"]
        TOKENIZER_CONFIGS["Tokenizer Configs"]
        METRICS["Metrics System"]
    end
    
    HELM_RUN -.-> MODEL_REGISTRY
    SCENARIOS -.-> ADAPTERS
    
    REMOTE_SVC --> API_ENDPOINTS
    API_ENDPOINTS --> MODEL_REGISTRY
    API_ENDPOINTS --> TOKENIZER_CONFIGS
    
    ADAPTERS -.-> REMOTE_SVC
```

The proxy service enables:
- **Remote model access**: Evaluate models without local setup
- **Quota management**: Control usage and costs
- **Centralized infrastructure**: Shared model deployments and configurations
- **API-driven evaluation**: Programmatic access to HELM capabilities

Sources: [demo.py:8, 13]()

### Service Endpoints

| Endpoint | Method | Purpose | Request Type |
|----------|--------|---------|--------------|
| `/account` | GET | Retrieve account info | Authentication |
| `/request` | POST | Model generation | Request |
| `/tokenize` | POST | Text tokenization | TokenizationRequest |
| `/toxicity` | POST | Content scoring | PerspectiveAPIRequest |

The proxy service provides a REST API layer over HELM's core evaluation infrastructure, enabling distributed and managed access to language model evaluation capabilities while maintaining the same underlying scenario, adapter, and metrics systems used in local installations.

Sources: [demo.py:16, 23, 43, 49]()