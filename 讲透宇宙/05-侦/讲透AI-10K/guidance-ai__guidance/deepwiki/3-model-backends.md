<!-- source: DeepWiki mcp.deepwiki.com · repo guidance-ai/guidance · page 3 Model Backends · fetched 2026-11-19 -->

# Model Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guidance/_schema.py](guidance/_schema.py)
- [guidance/models/__init__.py](guidance/models/__init__.py)
- [guidance/models/_base/_interpreter.py](guidance/models/_base/_interpreter.py)
- [guidance/models/_base/_model.py](guidance/models/_base/_model.py)
- [guidance/models/_engine/_engine.py](guidance/models/_engine/_engine.py)
- [guidance/models/_engine/_interpreter.py](guidance/models/_engine/_interpreter.py)
- [guidance/models/_llama_cpp.py](guidance/models/_llama_cpp.py)
- [guidance/models/_mock.py](guidance/models/_mock.py)
- [guidance/models/_transformers.py](guidance/models/_transformers.py)

</details>



## Purpose and Scope

This document explains the model backend system in the Guidance framework, which provides a unified interface to various language models. Model backends handle the integration with both local (Transformers, LlamaCpp) and remote (OpenAI) language models, allowing the core Guidance grammar system to work consistently across different model types. For information about how these backends are utilized in the execution flow, see [Execution Flow](#2.2).

## Overview

The model backend system is designed with a layered architecture that abstracts away the implementation details of specific language models, providing a consistent interface for the Guidance framework. This enables users to easily switch between different model implementations while maintaining the same code structure.

```mermaid
graph TB
    subgraph "User Interface Layer"
        Model["Model (_base/_model.py)"]
    end
    
    subgraph "Interpreter Layer"
        EngineInterpreter["EngineInterpreter"]
        Llama3VisionInterpreter["Llama3VisionInterpreter"]
        Phi3VisionInterpreter["Phi3VisionInterpreter"]
        OpenAIInterpreter["OpenAIInterpreter"]
    end
    
    subgraph "Local Model Backends"
        LlamaCpp["LlamaCpp (_llama_cpp.py)"]
        Transformers["Transformers (_transformers.py)"]
        Mock["Mock (_mock.py)"]
        
        LlamaCppEngine["LlamaCppEngine"]
        TransformersEngine["TransformersEngine"]
        MockEngine["MockEngine"]
        
        LlamaCppTokenizer["LlamaCppTokenizer"]
        TransformersTokenizer["TransformersTokenizer"]
        MockTokenizer["MockTokenizer"]
    end
    
    subgraph "Remote Model Backends"
        OpenAI["OpenAI (_openai.py)"]
    end
    
    subgraph "External Dependencies"
        llama_cpp_lib["llama-cpp-python"]
        transformers_lib["transformers"]
        openai_api["OpenAI API"]
    end

    Model --> EngineInterpreter
    Model --> Llama3VisionInterpreter
    Model --> Phi3VisionInterpreter
    Model --> OpenAIInterpreter
    
    LlamaCpp --> LlamaCppEngine
    Transformers --> TransformersEngine
    Mock --> MockEngine
    OpenAI --> OpenAIInterpreter
    
    LlamaCppEngine --> LlamaCppTokenizer
    TransformersEngine --> TransformersTokenizer
    MockEngine --> MockTokenizer
    
    LlamaCppEngine --> llama_cpp_lib
    TransformersEngine --> transformers_lib
    OpenAIInterpreter --> openai_api
```

Sources:
- [guidance/models/_base/_model.py:63-309]()
- [guidance/models/_engine/_engine.py:70-481]()
- [guidance/models/__init__.py:1-33]()
- [guidance/models/_llama_cpp.py:224-251]()
- [guidance/models/_transformers.py:646-691]()
- [guidance/models/_mock.py:162-187]()

## Core Architecture

The model backend system consists of four main layers:

1. **Model Class**: The high-level interface that users interact with
2. **Interpreter Layer**: Handles AST node processing and state management  
3. **Engine Class**: Handles the actual inference computation for local models
4. **Tokenizer**: Manages conversion between text and token IDs

### Model Class

The `Model` class in [guidance/models/_base/_model.py]() serves as the base class for all model implementations. It provides a unified interface for interacting with language models.

```mermaid
classDiagram
    class Model {
        +echo: bool
        +_interpreter: Interpreter
        +token_count: int
        +_id: int
        +_parent: Optional[Model]
        +__add__(other): Model
        +copy(): Model
        +set(key, value): Model
        +get(key, default): Any
        +stream(): ModelStream
        +_apply_node(node): Model
    }
    
    class Interpreter {
        +state: State
        +default_sampling_params: SamplingParams
        +run(node): Iterator[OutputAttr]
    }
    
    class State {
        +captures: dict
        +prompt: str
        +active_role: Optional[str]
    }
    
    Model --> Interpreter: uses
    Interpreter --> State: maintains
```

The `Model` class provides methods for:
- Adding content via `__add__()` which processes AST nodes through the interpreter
- Managing captured variables through `get()`, `set()`, and `remove()` methods  
- Creating immutable copies with `copy()`
- Streaming results with `stream()` which returns a `ModelStream`
- Tracing execution for visualization and debugging

Sources:
- [guidance/models/_base/_model.py:63-309]()
- [guidance/models/_base/_interpreter.py:33-36]()
- [guidance/models/_base/_state.py]()

### Interpreter Layer

The interpreter layer processes AST nodes and manages model state. The base `Interpreter` class is extended by specific implementations like `EngineInterpreter` for local models.

```mermaid
classDiagram
    class Interpreter {
        +state: State
        +default_sampling_params: SamplingParams
        +run(node): Iterator[OutputAttr]
        +text(node): Iterator[OutputAttr]
        +grammar(node): Iterator[OutputAttr]
        +role_start(node): Iterator[OutputAttr]
        +role_end(node): Iterator[OutputAttr]
    }
    
    class EngineInterpreter {
        +engine: Engine
        +chat_template: ChatTemplate
        +__deepcopy__(memo): EngineInterpreter
        +get_role_start(role): str
        +get_role_end(role): str
    }
    
    class Llama3VisionInterpreter {
        +image_blob(node): Iterator[OutputAttr]
    }
    
    class Phi3VisionInterpreter {
        +image_blob(node): Iterator[OutputAttr]
    }
    
    Interpreter <|-- EngineInterpreter
    EngineInterpreter <|-- Llama3VisionInterpreter
    EngineInterpreter <|-- Phi3VisionInterpreter
```

### Engine Class

The `Engine` class is responsible for the actual inference computation for local models. It implements the core generation loop with grammar constraints.

```mermaid
classDiagram
    class Engine {
        +tokenizer: Tokenizer
        +metrics: GuidanceEngineMetrics
        +enable_backtrack: bool
        +enable_ff_tokens: bool
        +enable_monitoring: bool
        +__call__(state, grammar, ensure_bos_token, echo): Iterator[EngineResponse]
        +get_logits(token_ids, include_all_uncached_tokens): np.ndarray
        +get_next_token_with_top_k(logits, token_ids, mask, temperature): EngineOutput
    }
    
    class LlamaCppEngine {
        +model_obj: llama_cpp.Llama
        +_context: _LlamaBatchContext
        +_cached_token_ids: list[int]
        +_cached_logits: np.ndarray
        +get_logits(token_ids): np.ndarray
    }
    
    class TransformersEngine {
        +model_obj: PreTrainedModel
        +device: torch.device
        +_past_key_values: transformers.Cache
        +_cached_token_ids: list[int]
        +_cached_logits: np.ndarray
        +get_logits(token_ids): np.ndarray
    }
    
    class MockEngine {
        +byte_patterns: list[bytes]
        +force: bool
        +called_temperatures: list[float]
        +get_logits(token_ids): np.ndarray
    }
    
    Engine <|-- LlamaCppEngine
    Engine <|-- TransformersEngine  
    Engine <|-- MockEngine
    Engine --> Tokenizer: uses
```

The `Engine` class handles:
- Grammar-constrained token generation using the TokenParser
- Computing logits from the underlying model
- Sampling tokens with temperature and top-k/top-p filtering
- Tracking generation metrics and performance

Sources:
- [guidance/models/_engine/_engine.py:70-481]()
- [guidance/models/_engine/_interpreter.py:16-137]()
- [guidance/models/_llama_cpp.py:87-222]()
- [guidance/models/_transformers.py:363-644]()
- [guidance/models/_mock.py:72-160]()

## Supported Model Backends

Guidance currently supports the following model backends:

### Local Models

#### Transformers

The `Transformers` model backend integrates with Hugging Face's Transformers library, allowing the use of a wide range of locally hosted models. It supports both slow and fast tokenizers and handles various model architectures.

```python
import guidance
model = guidance.models.Transformers("microsoft/DialoGPT-medium")
```

Key features:
- Supports any `AutoModelForCausalLM` compatible model
- Automatic tokenizer detection with fallback to fast tokenizers
- Vision model support with `Llama3VisionInterpreter` and `Phi3VisionInterpreter`
- KV-cache management for efficient inference
- Byte-level token handling for precise grammar constraints

Sources:
- [guidance/models/__init__.py:6]()
- [guidance/models/_transformers.py:646-691]()
- [guidance/models/_transformers.py:363-450]()

#### LlamaCpp

The `LlamaCpp` model backend provides bindings to the `llama-cpp-python` library, which offers efficient CPU and GPU inference for GGUF-format models.

```python
import guidance
model = guidance.models.LlamaCpp("path/to/model.gguf", n_ctx=4096, n_gpu_layers=32)
```

Key features:
- Direct integration with `llama_cpp.Llama` objects
- Efficient batch processing with `_LlamaBatchContext`
- KV-cache management for context reuse
- Model path resolution from environment variables or config files
- GPU acceleration support via `n_gpu_layers` parameter

Sources:
- [guidance/models/__init__.py:7]()
- [guidance/models/_llama_cpp.py:224-251]()
- [guidance/models/_llama_cpp.py:87-222]()

#### Mock

The `Mock` model backend is used for testing purposes. It simulates model behavior with configurable byte patterns and can force specific generation patterns.

```python
import guidance
model = guidance.models.Mock(byte_patterns=["hello world", "test pattern"], force=True)
```

Key features:
- Configurable byte patterns that influence token generation
- `ByteTrie` implementation for efficient pattern matching  
- Greedy tokenization with all single bytes and lowercase letter pairs
- Temperature tracking for testing sampling behavior
- Deterministic generation for reproducible tests

Sources:
- [guidance/models/__init__.py:8]()
- [guidance/models/_mock.py:162-187]()
- [guidance/models/_mock.py:189-247]()

### Remote Models

#### OpenAI

The `OpenAI` model backend connects to OpenAI's API, allowing the use of models like GPT-3.5 and GPT-4. Unlike local models, it uses "optimistic running" where the grammar is speculatively executed.

```python
import guidance
model = guidance.models.OpenAI("gpt-4", api_key="your-api-key")
```

Key features:
- Chat and completion API support
- Streaming response handling
- Function calling and tool integration
- Optimistic grammar execution for faster response times
- Built-in retry logic and error handling

Sources:
- [guidance/models/__init__.py:20]()
- [guidance/models/_openai.py]()

## Implementation Details

### Model Instantiation

Model instantiation follows a consistent pattern across different backends, where the concrete model class creates the appropriate engine, tokenizer, and interpreter.

#### Local Model Instantiation Flow

```mermaid
sequenceDiagram
    participant User
    participant LlamaCpp
    participant LlamaCppEngine
    participant LlamaCppTokenizer
    participant EngineInterpreter
    participant llama_cpp_lib["llama-cpp-python"]

    User->>LlamaCpp: "LlamaCpp(model_path, **kwargs)"
    LlamaCpp->>LlamaCppEngine: "LlamaCppEngine(model, **kwargs)"
    LlamaCppEngine->>llama_cpp_lib: "llama_cpp.Llama(model_path, logits_all=True)"
    llama_cpp_lib-->>LlamaCppEngine: "model_obj"
    LlamaCppEngine->>LlamaCppTokenizer: "LlamaCppTokenizer(model_obj, chat_template)"
    LlamaCppTokenizer->>llama_cpp_lib: "llama_model_get_vocab(model_obj.model)"
    llama_cpp_lib-->>LlamaCppTokenizer: "vocab"
    LlamaCppTokenizer-->>LlamaCppEngine: "tokenizer"
    LlamaCppEngine-->>LlamaCpp: "engine"
    LlamaCpp->>EngineInterpreter: "EngineInterpreter(engine, default_sampling_params)"
    EngineInterpreter-->>LlamaCpp: "interpreter"
    LlamaCpp-->>User: "model"
```

#### Transformers Model Instantiation Flow

```mermaid
sequenceDiagram
    participant User
    participant Transformers
    participant TransformersEngine
    participant TransformersTokenizer
    participant transformers_lib["transformers"]

    User->>Transformers: "Transformers(model_name, **kwargs)"
    Transformers->>TransformersEngine: "TransformersEngine(model, tokenizer, **kwargs)"
    TransformersEngine->>transformers_lib: "AutoModelForCausalLM.from_pretrained(model)"
    transformers_lib-->>TransformersEngine: "model_obj"
    TransformersEngine->>transformers_lib: "AutoTokenizer.from_pretrained(model)"
    transformers_lib-->>TransformersEngine: "hf_tokenizer"
    TransformersEngine->>TransformersTokenizer: "TransformersTokenizer(hf_tokenizer, chat_template)"
    TransformersTokenizer-->>TransformersEngine: "tokenizer"
    TransformersEngine-->>Transformers: "engine"
    Transformers-->>User: "model"
```

Sources:
- [guidance/models/_llama_cpp.py:224-251]()
- [guidance/models/_transformers.py:646-691]()
- [guidance/models/_llama_cpp.py:90-149]()
- [guidance/models/_transformers.py:364-450]()

### Tokenization Implementation

Each model backend implements tokenization differently based on the underlying library's capabilities. All tokenizers integrate with `llguidance` for efficient grammar parsing.

#### LlamaCpp Tokenization

The `LlamaCppTokenizer` directly uses the vocab from the loaded model:

```mermaid
flowchart TD
    A["LlamaCppTokenizer.__init__()"] --> B["llama_model_get_vocab(model_obj.model)"]
    B --> C["llguidance.llamacpp.lltokenizer_from_vocab(vocab)"]
    C --> D["Extract chat_template from model metadata"]
    D --> E["super().__init__(ll_tokenizer, chat_template, bos_token_id)"]
```

#### Transformers Tokenization

The `TransformersTokenizer` handles both fast and slow tokenizers with fallback strategies:

```mermaid
flowchart TD
    A["TransformersTokenizer.__init__()"] --> B{"Is PreTrainedTokenizerFast?"}
    B -->|Yes| C["llguidance.hf.from_tokenizer(hf_tokenizer)"]
    B -->|No| D["_byte_tokens(hf_tokenizer)"]
    D --> E["TokenizerWrappable(...).as_ll_tokenizer()"]
    C --> F["Extract chat_template"]
    E --> F
    F --> G["super().__init__(ll_tokenizer, chat_template, bos_token_id)"]
```

The byte token extraction process handles various tokenizer types:

| Tokenizer Type | Method | Description |
|----------------|--------|-------------|
| With `byte_decoder` | `_byte_tokens_from_byte_decoder()` | Uses existing byte mapping |
| With `sp_model` | `_byte_tokens_from_sp_model()` | SentencePiece models |
| Generic | `_byte_tokens_by_encoding_token_strings()` | String-based approach |
| Fallback | `_fallback_byte_decoder()` | Uses GPT-2 byte mapping |

Sources:
- [guidance/models/_llama_cpp.py:63-85]()
- [guidance/models/_transformers.py:56-184]()
- [guidance/models/_transformers.py:186-284]()

### Token Generation

The core functionality of local model backends is grammar-constrained token generation. The `Engine.__call__()` method implements the main generation loop with the `TokenParser`.

#### Generation Loop Flow

```mermaid
flowchart TD
    A["Engine.__call__(state, grammar)"] --> B["tokenizer.encode(state.prompt)"]
    B --> C["TokenParser(grammar, tokenizer, enable_backtrack, enable_ff_tokens)"]
    C --> D["parser.process_prompt(tokens, ensure_bos_token)"]
    D --> E["get_logits(tokens, include_all_uncached_tokens=True)"]
    E --> F["mask_fut.result()"]
    F --> G{"parser.has_pending_stop()"}
    G -->|Yes| H["yield EngineResponse"]
    G -->|No| I["get_next_token_with_top_k(logits, mask, temperature)"]
    I --> J["parser.advance(token_id)"]
    J --> K["Handle backtrack/ff_tokens"]
    K --> L["Update tokens list"]
    L --> E
    H --> M["parser.cleanup()"]

    style A fill:#e1f5fe
    style E fill:#f3e5f5
    style I fill:#e8f5e8
```

#### LlamaCpp Logits Computation

The `LlamaCppEngine.get_logits()` method handles efficient batch processing:

```mermaid
flowchart TD
    A["get_logits(token_ids)"] --> B["Check cached tokens"]
    B --> C["llama_kv_cache_seq_rm(ctx, -1, num_cached, -1)"]
    C --> D["Batch process new tokens"]
    D --> E["llama_decode(ctx, batch)"]
    E --> F["llama_get_logits(ctx)"]
    F --> G["Update metrics and cache"]
    G --> H["Return logits"]

    style D fill:#fff3e0
    style E fill:#e8f5e8
```

#### Transformers Logits Computation

The `TransformersEngine.get_logits()` method manages KV-cache and attention:

```mermaid
flowchart TD
    A["get_logits(token_ids)"] --> B["Check cached tokens and KV-cache"]
    B --> C["Crop obsolete cache entries"]
    C --> D["model_obj(input_ids, past_key_values, position_ids, attention_mask)"]
    D --> E["Extract logits[:, :vocab_size]"]
    E --> F["Update cache and metrics"]
    F --> G["Return logits"]

    style D fill:#fff3e0
    style E fill:#e8f5e8
```

Sources:
- [guidance/models/_engine/_engine.py:130-347]()
- [guidance/models/_llama_cpp.py:151-222]()
- [guidance/models/_transformers.py:464-644]()

## Advanced Features

### Streaming

Model backends support streaming generation, which allows for incremental results to be yielded as they are generated. This is especially useful for long generations where you want to show progress to the user.

```python
import guidance
model = guidance.models.OpenAI("gpt-3.5-turbo")
for partial_result in model.stream() + "Tell me about the solar system":
    print(partial_result)  # Shows incremental results
```

Sources:
- [guidance/models/_base/_model.py:153-378]()

### State Management

Model backends maintain a state that includes the generated text and any captured variables. This state can be manipulated using methods like `set()`, `get()`, and `remove()`.

```python
import guidance
model = guidance.models.OpenAI("gpt-3.5-turbo")
model = model + "The capital of France is {{capital}}"
model = model.set("capital", "Paris")
print(model["capital"])  # Outputs: Paris
```

Sources:
- [guidance/models/_base/_model.py:236-278]()

## Using Model Backends

### Model Selection

When choosing a model backend, consider the following factors:

1. **Deployment Environment**: Local models like Transformers and LlamaCpp can run without internet access, while remote models like OpenAI require an API connection.
2. **Resource Requirements**: Local models require CPU/GPU resources, while remote models offload computation to the cloud.
3. **Capabilities**: Different models have different capabilities in terms of context length, supported features, and quality of generations.
4. **Cost**: Remote models typically incur API costs, while local models have upfront hardware costs but no per-token charges.

### Configuration Options

Model backends support common configuration options and backend-specific parameters:

#### Common Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `echo` | bool | True | Whether to display generated text in notebooks |
| `compute_log_probs` | bool | False | Whether to compute and store log probabilities |
| `chat_template` | str/ChatTemplate | None | Chat template for role-based conversations |
| `enable_backtrack` | bool | True | Allow parser to backtrack on invalid sequences |
| `enable_ff_tokens` | bool | True | Enable fast-forward token optimization |
| `enable_monitoring` | bool | True | Enable performance monitoring |
| `default_sampling_params` | SamplingParams | None | Default sampling parameters (top_k, top_p) |

#### LlamaCpp-Specific Options

| Parameter | Type | Description |
|-----------|------|-------------|
| `n_ctx` | int | Maximum context length |
| `n_batch` | int | Batch size for processing |
| `n_gpu_layers` | int | Number of layers to offload to GPU |
| `verbose` | bool | Enable verbose logging |
| `logits_all` | bool | Compute logits for all tokens (required for guidance) |

#### Transformers-Specific Options

| Parameter | Type | Description |
|-----------|------|-------------|
| `device_map` | str/dict | Device mapping for model layers |
| `trust_remote_code` | bool | Allow execution of remote code |
| `torch_dtype` | torch.dtype | Model precision (float16, bfloat16, etc.) |
| `cache_dir` | str | Directory for caching downloaded models |
| `use_fast` | bool | Use fast tokenizer if available |

#### OpenAI-Specific Options

| Parameter | Type | Description |
|-----------|------|-------------|
| `api_key` | str | OpenAI API key |
| `organization` | str | OpenAI organization ID |
| `base_url` | str | Custom API base URL |
| `timeout` | float | Request timeout in seconds |

Sources:
- [guidance/models/_llama_cpp.py:225-250]()
- [guidance/models/_transformers.py:647-690]()
- [guidance/models/_base/_model.py:64-69]()
- [guidance/models/_engine/_engine.py:79-87]()

## Summary

Model backends in Guidance provide a unified interface to a variety of language models, both local and remote. The layered architecture of model, engine, and tokenizer abstracts away the implementation details of specific models, allowing the core Guidance framework to work consistently across different model types.

The currently supported model backends include Transformers and LlamaCpp for local models, and OpenAI for remote models, with additional backends in development. Each backend has its own strengths and trade-offs in terms of deployment, resource requirements, capabilities, and cost.

---

