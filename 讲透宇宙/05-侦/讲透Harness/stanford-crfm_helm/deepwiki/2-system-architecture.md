<!-- source: DeepWiki mcp.deepwiki.com · repo stanford-crfm/helm · page 2 System Architecture · fetched 2026-11-13 -->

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

