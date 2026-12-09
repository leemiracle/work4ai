<!-- source: DeepWiki mcp.deepwiki.com · repo argilla-io/distilabel · page 6 LLM Integration · fetched 2026-11-28 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/scripts/gen_ref_pages.py](docs/scripts/gen_ref_pages.py)
- [docs/sections/community/index.md](docs/sections/community/index.md)
- [docs/sections/how_to_guides/basic/llm/index.md](docs/sections/how_to_guides/basic/llm/index.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [src/distilabel/models/base_clients/inference_endpoints.py](src/distilabel/models/base_clients/inference_endpoints.py)
- [src/distilabel/models/llms/base.py](src/distilabel/models/llms/base.py)
- [src/distilabel/models/llms/huggingface/inference_endpoints.py](src/distilabel/models/llms/huggingface/inference_endpoints.py)
- [src/distilabel/models/llms/openai.py](src/distilabel/models/llms/openai.py)
- [src/distilabel/models/llms/utils.py](src/distilabel/models/llms/utils.py)
- [src/distilabel/models/llms/vllm.py](src/distilabel/models/llms/vllm.py)
- [src/distilabel/typing/models.py](src/distilabel/typing/models.py)
- [src/distilabel/utils/__init__.py](src/distilabel/utils/__init__.py)
- [tests/unit/models/llms/test_openai.py](tests/unit/models/llms/test_openai.py)
- [tests/unit/models/llms/test_vllm.py](tests/unit/models/llms/test_vllm.py)

</details>



The LLM integration layer in distilabel provides a unified interface for interacting with 13+ Large Language Model providers and local inference engines. This abstraction enables seamless switching between providers, supports advanced features like structured output generation and offline batch processing, and handles both synchronous and asynchronous execution patterns.

**Key Features:**
- Unified API across all LLM providers
- Support for both cloud APIs (OpenAI, Anthropic, Cohere, etc.) and local inference (vLLM, llama.cpp, Transformers)
- Structured output generation via `outlines` or `instructor`
- Offline batch generation for cost optimization
- Asynchronous execution for API providers
- Comprehensive token usage tracking

For details on using LLMs within Tasks, see [Tasks](#5). For Task-specific LLM usage patterns, see [Task Architecture](#5.1).

## Architecture Overview

The LLM integration system is built around two base classes—`LLM` (synchronous) and `AsyncLLM` (asynchronous)—with provider-specific implementations that inherit from these bases.

### LLM Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        LLM["LLM<br/>(Synchronous Base)"]
        AsyncLLM["AsyncLLM<br/>(Asynchronous Base)"]
    end
    
    subgraph "Cloud/API Providers"
        OpenAILLM["OpenAILLM"]
        AnthropicLLM["AnthropicLLM"]
        CohereLLM["CohereLLM"]
        MistralLLM["MistralLLM"]
        GroqLLM["GroqLLM"]
        VertexAILLM["VertexAILLM"]
    end
    
    subgraph "Hugging Face Integrations"
        InferenceEndpointsLLM["InferenceEndpointsLLM"]
        TransformersLLM["TransformersLLM"]
    end
    
    subgraph "Local Inference Engines"
        vLLM["vLLM"]
        LlamaCppLLM["LlamaCppLLM"]
        OllamaLLM["OllamaLLM"]
        MLXLLM["MLXLLM"]
    end
    
    LLM --> vLLM
    LLM --> TransformersLLM
    LLM --> LlamaCppLLM
    LLM --> MLXLLM
    
    AsyncLLM --> OpenAILLM
    AsyncLLM --> AnthropicLLM
    AsyncLLM --> CohereLLM
    AsyncLLM --> MistralLLM
    AsyncLLM --> GroqLLM
    AsyncLLM --> VertexAILLM
    AsyncLLM --> InferenceEndpointsLLM
    AsyncLLM --> OllamaLLM
```

**Sources**: [src/distilabel/models/llms/base.py:59-425](), [src/distilabel/models/llms/openai.py:49-778](), [src/distilabel/models/llms/vllm.py:70-736](), [pyproject.toml:76-106]()

### Generation Flow

```mermaid
graph TB
    Task["Task<br/>(TextGeneration, ChatGeneration, etc.)"] --> ProcessBatch["process(batch)"]
    ProcessBatch --> FormatInputs["format_input() for each row"]
    FormatInputs --> LLMGenerateOutputs["llm.generate_outputs(inputs)"]
    
    LLMGenerateOutputs --> CheckOffline{"use_offline_batch_generation?"}
    
    CheckOffline -->|"Yes"| OfflineBatch["offline_batch_generate()"]
    CheckOffline -->|"No"| CheckType{"LLM Type?"}
    
    CheckType -->|"AsyncLLM"| AsyncGenerate["AsyncLLM.generate()"]
    CheckType -->|"LLM"| SyncGenerate["LLM.generate()"]
    
    AsyncGenerate --> AGenerate["_agenerate()"]
    AGenerate --> ProviderAGenerate["agenerate() per input"]
    
    SyncGenerate --> ProviderGenerate["generate() with all inputs"]
    
    ProviderAGenerate --> GenerateOutput["GenerateOutput[]"]
    ProviderGenerate --> GenerateOutput
    OfflineBatch --> GenerateOutput
    
    GenerateOutput --> FormatOutput["format_output()"]
    FormatOutput --> AddMetadata["Add to distilabel_metadata"]
```

**Sources**: [src/distilabel/models/llms/base.py:163-189](), [src/distilabel/models/llms/base.py:307-425](), [src/distilabel/models/llms/openai.py:415-487]()

## Core Concepts

### Base Classes: LLM and AsyncLLM

All LLM implementations inherit from one of two base classes:

- **`LLM`**: Synchronous base class for local inference engines (vLLM, llama.cpp, Transformers)
- **`AsyncLLM`**: Asynchronous base class for API-based providers (OpenAI, Anthropic, Cohere, etc.)

**Core Interface:**

| Component | Purpose |
|-----------|---------|
| `load()` / `unload()` | Lifecycle management (initialize/cleanup resources) |
| `generate()` / `agenerate()` | Core generation method (batch/single input) |
| `model_name` | Property returning model identifier |
| `generate_outputs()` | Main entry point with offline batch support |
| `generation_kwargs` | Runtime parameters for generation (temperature, max_tokens, etc.) |

The `AsyncLLM` subclass enables concurrent processing of multiple inputs through Python's `asyncio`, making it ideal for API providers where network latency dominates.

For detailed implementation guidelines and method signatures, see [LLM Abstraction](#6.1).

**Sources**: [src/distilabel/models/llms/base.py:59-306](), [src/distilabel/models/llms/base.py:307-425]()

### Provider Categories

LLM implementations are organized into three deployment categories:

**Cloud/API Providers:**
- **OpenAI**: GPT-4, GPT-3.5, supports batch API and structured output
- **Anthropic**: Claude models with streaming support
- **Cohere**: Command models for generation and classification
- **Google Vertex AI**: Gemini and PaLM models
- **Mistral AI**: Mistral and Mixtral models
- **Groq**: Ultra-fast inference for Llama and Mixtral

**Hugging Face Ecosystem:**
- **InferenceEndpointsLLM**: Serverless or dedicated endpoints via `huggingface_hub`
- **TransformersLLM**: Local execution using `transformers` library

**Local Inference Engines:**
- **vLLM**: High-throughput serving with PagedAttention
- **llama.cpp**: CPU/GPU inference with quantization support
- **Ollama**: Local model management and serving
- **MLX**: Apple Silicon optimized inference

For complete provider documentation, see [LLM Providers](#6.2).

**Sources**: [pyproject.toml:76-106](), [README.md:84-100]()

### Advanced Features

**Structured Output Generation:**

Distilabel supports constraining LLM outputs to specific formats (JSON schemas, regex patterns) through two backends:

- **`outlines`**: For local models (vLLM, llama.cpp, Transformers) - uses logits processors for guaranteed valid output
- **`instructor`**: For API models (OpenAI, Anthropic) - validates responses against Pydantic schemas with retry logic

See [Structured Output Generation](#6.3) for implementation details.

**Offline Batch Generation:**

Cost-optimized generation for supported API providers (primarily OpenAI). Batch jobs are submitted asynchronously and polled for completion:

1. Submit inputs via `offline_batch_generate()` → raises `DistilabelOfflineBatchGenerationNotFinishedException`
2. Pipeline saves state with `jobs_ids`
3. Resume pipeline → polls for job completion → retrieves results

See [Offline Batch Generation](#6.4) for configuration and usage patterns.

**Token Usage Tracking:**

All LLM implementations return generation statistics including `input_tokens` and `output_tokens` when available. This data is automatically added to `distilabel_metadata` by Tasks for dataset-level analysis.

**Sources**: [src/distilabel/models/llms/base.py:97-108](), [src/distilabel/models/llms/openai.py:415-487](), [src/distilabel/models/llms/utils.py:41-71]()

## Provider Comparison

| Feature | Local (vLLM, llama.cpp) | API (OpenAI, Anthropic) | HF Endpoints |
|---------|-------------------------|-------------------------|--------------|
| **Execution** | Synchronous batching | Async concurrent | Async concurrent |
| **Structured Output** | `outlines` (logits) | `instructor` (validation) | Grammar or `instructor` |
| **Offline Batch** | ❌ | ✅ (OpenAI) | ❌ |
| **Token Tracking** | Via tokenizer | Via API response | Via API response |
| **GPU Management** | ✅ (CUDA placement) | ❌ (cloud) | ✅ (placement groups) |
| **Cost** | Hardware + power | Per-token pricing | Per-token or subscription |
| **Latency** | Low (local) | Network dependent | Network dependent |

**Sources**: [src/distilabel/models/llms/base.py:59-425](), [src/distilabel/models/llms/vllm.py:70-253](), [src/distilabel/models/llms/openai.py:49-778]()

## Integration Examples

### Basic LLM Usage

```python
from distilabel.models.llms import OpenAILLM

# Initialize LLM
llm = OpenAILLM(model="gpt-4-turbo", api_key="your-key")
llm.load()

# Generate responses
outputs = llm.generate_outputs(
    inputs=[[{"role": "user", "content": "Hello world!"}]],
    num_generations=1
)
```

### Structured Output Generation

```python
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int

# Configure structured output
llm = OpenAILLM(
    model="gpt-4-turbo",
    structured_output={"schema": User}
)
```

### Runtime Parameter Configuration

```python
# Configure generation parameters
llm = OpenAILLM(
    model="gpt-4-turbo",
    generation_kwargs={
        "temperature": 0.7,
        "max_new_tokens": 512
    }
)
```

**Sources**: [src/distilabel/models/llms/openai.py:82-148](), [src/distilabel/models/llms/vllm.py:117-154](), [docs/sections/how_to_guides/advanced/structured_generation.md:145-187]()

---

