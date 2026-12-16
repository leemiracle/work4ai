<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-llm · page 5 Models · fetched 2026-11-19 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/models/hf/__init__.py](spacy_llm/models/hf/__init__.py)
- [spacy_llm/models/hf/mistral.py](spacy_llm/models/hf/mistral.py)
- [spacy_llm/models/rest/anthropic/model.py](spacy_llm/models/rest/anthropic/model.py)
- [spacy_llm/models/rest/azure/model.py](spacy_llm/models/rest/azure/model.py)
- [spacy_llm/models/rest/base.py](spacy_llm/models/rest/base.py)
- [spacy_llm/models/rest/cohere/model.py](spacy_llm/models/rest/cohere/model.py)
- [spacy_llm/models/rest/noop/model.py](spacy_llm/models/rest/noop/model.py)
- [spacy_llm/models/rest/openai/model.py](spacy_llm/models/rest/openai/model.py)
- [spacy_llm/models/rest/palm/__init__.py](spacy_llm/models/rest/palm/__init__.py)
- [spacy_llm/models/rest/palm/model.py](spacy_llm/models/rest/palm/model.py)
- [spacy_llm/tests/models/test_anthropic.py](spacy_llm/tests/models/test_anthropic.py)
- [spacy_llm/tests/models/test_hf.py](spacy_llm/tests/models/test_hf.py)
- [spacy_llm/tests/models/test_mistral.py](spacy_llm/tests/models/test_mistral.py)

</details>



This document covers the model system in spacy-llm, which provides integrations with various Large Language Model providers. The model system abstracts different LLM APIs and local models behind a common interface, enabling seamless switching between providers while maintaining consistent behavior for tasks.

For detailed information about specific model types, see [REST API Models](#5.1), [HuggingFace Models](#5.2), and [LangChain Integration](#5.3). For information about how models work with tasks, see [Model System](#3.3).

## Model System Architecture

The model system is built on a hierarchical class structure that provides common functionality while allowing provider-specific implementations.

### Model Class Hierarchy

```mermaid
graph TD
    subgraph "Abstract Base Classes"
        A[REST] --> A1["__call__()"]
        A --> A2["credentials"]
        A --> A3["_verify_auth()"]
        A --> A4["context_length"]
        A --> A5["retry()"]
        
        B[HuggingFace] --> B1["init_model()"]
        B --> B2["__call__()"]
        B --> B3["hf_account"]
        B --> B4["context_length"]
    end
    
    subgraph "REST API Providers"
        C[OpenAI] --> A
        D[Anthropic] --> A
        E[Cohere] --> A
        F[PaLM] --> A
        G[AzureOpenAI] --> A
        H[NoOpModel] --> A
    end
    
    subgraph "HuggingFace Providers"
        I[Mistral] --> B
        J[Llama2] --> B
        K[Falcon] --> B
        L[Dolly] --> B
        M[OpenLlama] --> B
        N[StableLM] --> B
    end
    
    subgraph "Protocol Implementation"
        O["PromptExecutorType"]
        P["ModelWithContextLength"]
        
        A -.-> O
        B -.-> O
        A -.-> P
        B -.-> P
    end
```

Sources: [spacy_llm/models/rest/base.py:19-161](), [spacy_llm/models/hf/mistral.py:10-90](), [spacy_llm/models/hf/__init__.py:1-17]()

### Model Provider Ecosystem

```mermaid
graph TB
    subgraph "REST API Models"
        A["OpenAI"] --> A1["gpt-4, gpt-3.5-turbo, text-davinci-003"]
        B["Anthropic"] --> B1["claude-2, claude-instant-1, claude-1"]
        C["Cohere"] --> C1["command, command-light"]
        D["PaLM"] --> D1["text-bison-001, chat-bison-001"]
        E["AzureOpenAI"] --> E1["Azure-hosted OpenAI models"]
        F["NoOpModel"] --> F1["Testing and development"]
    end
    
    subgraph "HuggingFace Models"
        G["Mistral"] --> G1["Mistral-7B-v0.1, Mistral-7B-Instruct-v0.1"]
        H["Llama2"] --> H1["Llama-2-7b-hf, Llama-2-13b-hf, Llama-2-70b-hf"]
        I["Falcon"] --> I1["falcon-7b, falcon-40b, falcon-7b-instruct"]
        J["Dolly"] --> J1["dolly-v2-3b, dolly-v2-7b, dolly-v2-12b"]
        K["OpenLlama"] --> K1["open_llama_3b, open_llama_7b, open_llama_13b"]
        L["StableLM"] --> L1["stablelm-tuned-alpha-3b, stablelm-tuned-alpha-7b"]
    end
    
    subgraph "Authentication & Config"
        M["Environment Variables"] --> M1["OPENAI_API_KEY, ANTHROPIC_API_KEY, CO_API_KEY"]
        N["Configuration"] --> N1["config_init, config_run, context_length"]
        O["Registry System"] --> O1["@llm_models decorators"]
    end
    
    A --> M
    B --> M
    C --> M
    D --> M
    E --> M
    
    G --> N
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    
    A --> O
    B --> O
    C --> O
    D --> O
    E --> O
    G --> O
    H --> O
    I --> O
    J --> O
    K --> O
    L --> O
```

Sources: [spacy_llm/models/rest/openai/model.py:148-173](), [spacy_llm/models/rest/anthropic/model.py:120-140](), [spacy_llm/models/rest/cohere/model.py:124-130](), [spacy_llm/models/hf/__init__.py:9-17](), [spacy_llm/models/hf/mistral.py:92-107]()

## Model Provider Types

### REST API Models

REST API models connect to cloud-based LLM services through HTTP APIs. All REST models inherit from the `REST` base class which provides:

- **Retry Logic**: Exponential backoff for rate limiting and temporary failures
- **Authentication**: API key management through environment variables
- **Error Handling**: Consistent error handling across providers
- **Context Length**: Automatic context length detection per model

| Provider | Environment Variable | Supported Models | Context Lengths |
|----------|---------------------|------------------|-----------------|
| OpenAI | `OPENAI_API_KEY` | GPT-4, GPT-3.5, text-davinci | 4K-32K tokens |
| Anthropic | `ANTHROPIC_API_KEY` | Claude-2, Claude-instant | 100K tokens |
| Cohere | `CO_API_KEY` | Command, Command-light | 4K tokens |
| PaLM | `PALM_API_KEY` | text-bison, chat-bison | 8K tokens |
| Azure OpenAI | `AZURE_OPENAI_KEY` | Azure-hosted OpenAI | 4K-32K tokens |

Sources: [spacy_llm/models/rest/base.py:22-68](), [spacy_llm/models/rest/openai/model.py:20-39](), [spacy_llm/models/rest/anthropic/model.py:26-38]()

### Local HuggingFace Models

HuggingFace models run locally using the Transformers library. They provide:

- **Device Management**: Automatic GPU/CPU placement with device mapping
- **Memory Optimization**: Support for quantization and efficient loading
- **Generation Control**: Fine-grained control over text generation parameters
- **Model Variants**: Support for base and instruction-tuned variants

The `HuggingFace` base class handles common functionality like tokenization, device management, and generation configuration.

Sources: [spacy_llm/models/hf/mistral.py:10-51](), [spacy_llm/tests/models/test_hf.py:24-51]()

### NoOp Models

The `NoOpModel` is used for testing and development. It provides a consistent interface without making actual API calls, returning empty responses with simulated latency.

Sources: [spacy_llm/models/rest/noop/model.py:10-41]()

## Common Model Interface

All models implement the `PromptExecutorType` protocol, providing a consistent interface regardless of the underlying provider:

### Core Methods

```mermaid
graph LR
    A["Model Instance"] --> B["__call__(prompts)"]
    B --> C["Iterable[Iterable[str]]"]
    
    A --> D["context_length"]
    D --> E["Optional[int]"]
    
    A --> F["credentials"]
    F --> G["Dict[str, str]"]
    
    A --> H["_verify_auth()"]
    H --> I["None"]
    
    subgraph "Input Format"
        J["prompts: Iterable[Iterable[str]]"]
        J --> K["Documents"]
        K --> L["Prompts per document"]
    end
    
    subgraph "Output Format"
        M["responses: Iterable[Iterable[str]]"]
        M --> N["Documents"]
        N --> O["Responses per prompt"]
    end
    
    B --> J
    C --> M
```

Sources: [spacy_llm/models/rest/base.py:71-75](), [spacy_llm/models/rest/anthropic/model.py:53-117]()

## Context Length Management

Models provide context length information to enable document sharding when inputs exceed model limits:

### Context Length Resolution

```mermaid
graph TD
    A["context_length Property"] --> B{"_context_length set?"}
    B -->|Yes| C["Return _context_length"]
    B -->|No| D["_get_context_lengths()"]
    D --> E["Static model mappings"]
    E --> F["Return length for model name"]
    F --> G{"Found?"}
    G -->|Yes| H["Return context length"]
    G -->|No| I["Return None"]
    
    subgraph "Static Mappings"
        J["OpenAI: gpt-4 -> 8192"]
        K["Anthropic: claude-2 -> 100000"]
        L["Cohere: command -> 4096"]
        M["HuggingFace: mistral -> 8000"]
    end
    
    E --> J
    E --> K
    E --> L
    E --> M
```

Sources: [spacy_llm/models/rest/base.py:84-93](), [spacy_llm/models/rest/openai/model.py:148-173](), [spacy_llm/models/rest/anthropic/model.py:120-140]()

## Authentication and Configuration

### Authentication Flow

```mermaid
sequenceDiagram
    participant User
    participant Model as "Model Class"
    participant Env as "Environment"
    participant API as "External API"
    
    User->>Model: Initialize model
    Model->>Env: Check environment variables
    Env-->>Model: API keys
    Model->>Model: Set credentials
    Model->>API: _verify_auth()
    API-->>Model: Validation response
    alt Authentication successful
        Model-->>User: Model ready
    else Authentication failed
        Model-->>User: Warning/Error
    end
```

### Configuration Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `strict` | `bool` | Raise errors vs. return error responses | `True` |
| `max_tries` | `int` | Maximum API retry attempts | `5` |
| `interval` | `float` | Base retry interval in seconds | `1.0` |
| `max_request_time` | `float` | Request timeout in seconds | `30` |
| `context_length` | `Optional[int]` | Override context length | `None` |

Sources: [spacy_llm/models/rest/base.py:22-68](), [spacy_llm/models/rest/openai/model.py:41-69](), [spacy_llm/models/rest/anthropic/model.py:40-51]()

## Model Execution Flow

```mermaid
sequenceDiagram
    participant Task
    participant Model
    participant Cache as "Cache System"
    participant API as "External API"
    
    Task->>Model: __call__(prompts)
    
    loop For each document
        Model->>Model: Convert prompts to API format
        
        alt REST API Model
            loop For each prompt (if no batching)
                Model->>API: HTTP POST request
                API-->>Model: JSON response
            end
        else HuggingFace Model
            Model->>Model: Tokenize inputs
            Model->>Model: Generate with model
            Model->>Model: Decode outputs
        end
        
        Model->>Model: Parse and format responses
    end
    
    Model-->>Task: Formatted responses
```

Sources: [spacy_llm/models/rest/anthropic/model.py:53-117](), [spacy_llm/models/hf/mistral.py:57-89]()

## Error Handling and Resilience

### REST Model Error Handling

REST models implement comprehensive error handling:

- **Rate Limiting**: Automatic retry with exponential backoff for 429 errors
- **Network Issues**: Retry on connection timeouts and service unavailable errors  
- **API Errors**: Specific error messages for authentication and model availability issues
- **Strict Mode**: Configurable behavior for malformed responses

### Provider-Specific Error Handling

| Provider | Special Handling |
|----------|------------------|
| Cohere | Detects "blocked" content violations |
| PaLM | Handles safety filter responses |
| Anthropic | Model availability validation |
| OpenAI | Model existence verification |

Sources: [spacy_llm/models/rest/base.py:106-160](), [spacy_llm/models/rest/cohere/model.py:68-84](), [spacy_llm/models/rest/palm/model.py:78-87]()

---

