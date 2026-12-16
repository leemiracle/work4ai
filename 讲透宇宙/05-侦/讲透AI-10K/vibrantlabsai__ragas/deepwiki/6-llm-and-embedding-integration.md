<!-- source: DeepWiki mcp.deepwiki.com · repo vibrantlabsai/ragas · page 6 LLM and Embedding Integration · fetched 2026-11-19 -->

# LLM and Embedding Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/worktrees.json](.cursor/worktrees.json)
- [docs/howtos/customizations/customize_models.md](docs/howtos/customizations/customize_models.md)
- [docs/howtos/llm-adapters.md](docs/howtos/llm-adapters.md)
- [src/ragas/embeddings/__init__.py](src/ragas/embeddings/__init__.py)
- [src/ragas/embeddings/base.py](src/ragas/embeddings/base.py)
- [src/ragas/integrations/tracing/langfuse.py](src/ragas/integrations/tracing/langfuse.py)
- [src/ragas/llms/__init__.py](src/ragas/llms/__init__.py)
- [src/ragas/llms/adapters/instructor.py](src/ragas/llms/adapters/instructor.py)
- [src/ragas/llms/adapters/litellm.py](src/ragas/llms/adapters/litellm.py)
- [src/ragas/llms/base.py](src/ragas/llms/base.py)
- [src/ragas/llms/litellm_llm.py](src/ragas/llms/litellm_llm.py)
- [tests/unit/llms/test_instructor_factory.py](tests/unit/llms/test_instructor_factory.py)
- [tests/unit/llms/test_system_prompt.py](tests/unit/llms/test_system_prompt.py)

</details>



This page covers how Ragas integrates with external LLM and embedding providers. It documents the factory functions, abstract base classes, adapter pattern, provider-specific handling, and caching mechanisms that form the LLM/embedding layer.

For information on how metrics use these LLMs, see [Metric Base Classes](#4.1). For how prompts call LLMs to generate structured output, see [PydanticPrompt Architecture](#5.1). For LangChain/LlamaIndex wrapper integrations, see [Framework Integrations](#8).

---

## Architecture Overview

The LLM and embedding layers share a common design: a factory function constructs a provider-specific instance behind a uniform abstract interface. Metrics and prompts depend only on the abstract interfaces, not on specific providers.

**LLM and Embedding Layer — Component Map**

```mermaid
graph TD
    llm_factory["llm_factory()"] --> auto_detect["auto_detect_adapter()"]
    auto_detect --> InstructorAdapter["InstructorAdapter"]
    auto_detect --> LiteLLMAdapter["LiteLLMAdapter"]
    InstructorAdapter --> InstructorLLM["InstructorLLM"]
    LiteLLMAdapter --> LiteLLMStructuredLLM["LiteLLMStructuredLLM"]
    InstructorLLM --> InstructorBaseRagasLLM["InstructorBaseRagasLLM (ABC)"]
    LiteLLMStructuredLLM --> InstructorBaseRagasLLM

    embedding_factory["embedding_factory()"] --> OpenAIEmbeddings["OpenAIEmbeddings"]
    embedding_factory --> GoogleEmbeddings["GoogleEmbeddings"]
    embedding_factory --> LiteLLMEmbeddings["LiteLLMEmbeddings"]
    embedding_factory --> HuggingFaceEmbeddings["HuggingFaceEmbeddings"]
    OpenAIEmbeddings --> BaseRagasEmbedding["BaseRagasEmbedding (ABC)"]
    GoogleEmbeddings --> BaseRagasEmbedding
    LiteLLMEmbeddings --> BaseRagasEmbedding
    HuggingFaceEmbeddings --> BaseRagasEmbedding

    LegacyLLM["LangchainLLMWrapper / LlamaIndexLLMWrapper (deprecated)"] --> BaseRagasLLM["BaseRagasLLM (ABC, legacy)"]
    LegacyEmb["LangchainEmbeddingsWrapper / LlamaIndexEmbeddingsWrapper (deprecated)"] --> BaseRagasEmbeddings["BaseRagasEmbeddings (ABC, legacy)"]
```

Sources: [src/ragas/llms/base.py:606-748](), [src/ragas/llms/adapters/instructor.py:1-52](), [src/ragas/llms/adapters/litellm.py:1-46](), [src/ragas/embeddings/base.py:655-773]()

---

## LLM Integration

### Abstract Base: `InstructorBaseRagasLLM`

[src/ragas/llms/base.py:767-785]()

`InstructorBaseRagasLLM` is the abstract base class all modern LLM wrappers extend. It defines two methods that accept a prompt string and a Pydantic model class, returning a typed instance of that model:

| Method | Signature | Description |
|---|---|---|
| `generate` | `(prompt: str, response_model: Type[T]) -> T` | Synchronous structured generation |
| `agenerate` | `(prompt: str, response_model: Type[T]) -> T` | Asynchronous structured generation |

`InstructorTypeVar` is a `TypeVar` bound to `BaseModel`, used as the generic return type.

### `llm_factory()`

[src/ragas/llms/base.py:606-748]()

The primary entry point for creating LLM instances. It requires a pre-initialized provider client and selects the appropriate adapter automatically.

**Signature:**

```
llm_factory(
    model: str,
    provider: str = "openai",
    client: Any,          # required
    adapter: str = "auto",
    cache: Optional[CacheInterface] = None,
    mode: Optional[instructor.Mode] = None,
    **kwargs
) -> InstructorBaseRagasLLM
```

**Key parameters:**

| Parameter | Default | Description |
|---|---|---|
| `model` | — | Model name, e.g. `"gpt-4o"`, `"claude-3-sonnet"` |
| `provider` | `"openai"` | Provider name (used for adapter selection and param mapping) |
| `client` | required | Pre-initialized SDK client; missing client raises `ValueError` |
| `adapter` | `"auto"` | `"auto"`, `"instructor"`, or `"litellm"` |
| `cache` | `None` | Optional `CacheInterface` for persistent caching |
| `mode` | `None` | Instructor mode (`Mode.JSON` by default) |
| `**kwargs` | — | Forwarded as model arguments: `temperature`, `max_tokens`, `top_p`, etc. |

**Auto-detection logic** (`adapter="auto"`):
1. If client is from the `litellm` module → `"litellm"` adapter
2. If provider is `"google"` or `"gemini"` → `"litellm"` adapter
3. Otherwise → `"instructor"` adapter

Sources: [src/ragas/llms/base.py:606-748]()

### Adapter Pattern

**LLM Adapter Selection Flow**

```mermaid
flowchart TD
    A["llm_factory(model, provider, client, adapter)"] --> B{"adapter == 'auto'?"}
    B -- "Yes" --> C["auto_detect_adapter(client, provider)"]
    C --> D{"client from litellm OR\nprovider in google/gemini?"}
    D -- "Yes" --> E["adapter = 'litellm'"]
    D -- "No" --> F["adapter = 'instructor'"]
    B -- "No" --> G["use explicit adapter"]
    E --> H["get_adapter('litellm') → LiteLLMAdapter"]
    F --> I["get_adapter('instructor') → InstructorAdapter"]
    G --> J["get_adapter(name)"]
    H --> K["LiteLLMAdapter.create_llm() → LiteLLMStructuredLLM"]
    I --> L["InstructorAdapter.create_llm() → InstructorLLM"]
    J --> M["adapter.create_llm()"]
```

Sources: [src/ragas/llms/base.py:706-736](), [src/ragas/llms/adapters/instructor.py:1-52](), [src/ragas/llms/adapters/litellm.py:1-46]()

#### `InstructorAdapter`

[src/ragas/llms/adapters/instructor.py:7-51]()

Calls `_get_instructor_client()` to patch the raw client with the `instructor` library, then wraps it in `InstructorLLM`. The `_get_instructor_client()` function [src/ragas/llms/base.py:566-603]() routes to provider-specific patching methods:

| Provider | Instructor function used |
|---|---|
| `openai` | `instructor.from_openai(client, mode=mode)` |
| `anthropic` | `instructor.from_anthropic(client)` |
| `google` / `gemini` (new SDK) | `instructor.from_genai(client)` |
| `google` / `gemini` (old SDK) | `instructor.from_gemini(client)` |
| `litellm` | `instructor.from_litellm(client, mode=mode)` |
| `perplexity` | `instructor.from_perplexity(client)` |
| others | `_patch_client_for_provider()` — auto-detects OpenAI-style vs Anthropic-style API |

The default instructor mode is `Mode.JSON`. This is intentional: `Mode.TOOLS` (function calling) has issues with `Dict` type annotations in Pydantic models [src/ragas/llms/base.py:575-579]().

#### `LiteLLMAdapter`

[src/ragas/llms/adapters/litellm.py:9-45]()

Creates a `LiteLLMStructuredLLM` directly without patching. The client is passed through as-is. LiteLLM handles provider routing internally.

### `InstructorLLM`

[src/ragas/llms/base.py:788-1000+]()

Wraps an Instructor-patched client. Handles:

- **Async detection**: Checks whether the underlying client is async at construction via `_check_client_async()`. If the client is sync, calling `agenerate()` raises `TypeError`.
- **Provider parameter mapping**: The `_map_provider_params()` method routes to provider-specific transformations before each call.
- **System prompt**: Extracted from `model_args` before the API call; injected as `{"role": "system", ...}` in the message list.
- **Caching**: If `cache` is provided, `generate` and `agenerate` are wrapped with `cacher()` at construction time.

**Provider parameter mapping details:**

| Provider | Method | Special handling |
|---|---|---|
| `openai` / `azure` | `_map_openai_params()` | o-series and gpt-5+ models: renames `max_tokens` → `max_completion_tokens`, forces `temperature=1.0`, removes `top_p` |
| `google` | `_map_google_params()` | Wraps params in `generation_config` dict; renames `max_tokens` → `max_output_tokens` |
| all others | pass-through | No transformation |

### `LiteLLMStructuredLLM`

[src/ragas/llms/litellm_llm.py:14-272]()

An `InstructorBaseRagasLLM` implementation that uses LiteLLM for provider routing. Key characteristics:

- `generate()` and `agenerate()` call `client.chat.completions.create(model=..., messages=..., response_model=..., **model_args)`
- Supports a `system_prompt` parameter, prepended as a system message
- Async detection via `_check_client_async()` — checks for `AsyncInstructor`, `acompletion` method, or coroutine-based `create` method
- When called synchronously on an async client, falls back to `_run_async_in_current_loop()` which handles Jupyter notebook event loop conflicts by spawning a thread

### `InstructorModelArgs`

[src/ragas/llms/base.py:754-764]()

A Pydantic model holding default model arguments:

| Field | Default | Description |
|---|---|---|
| `temperature` | `0.01` | Generation temperature |
| `top_p` | `0.1` | Top-p sampling |
| `max_tokens` | `1024` | Max output tokens |
| `system_prompt` | `None` | Optional system message |

### Legacy LLM Classes (Deprecated)

Both `LangchainLLMWrapper` and `LlamaIndexLLMWrapper` extend `BaseRagasLLM` (the legacy abstract base) and emit `DeprecationWarning` on instantiation. They implement `generate_text` / `agenerate_text` using LangChain and LlamaIndex interfaces respectively and are not compatible with the `InstructorBaseRagasLLM` interface.

The `BaseRagasLLM` abstract base [src/ragas/llms/base.py:56-127]() defines `generate_text`, `agenerate_text`, and `is_finished` methods and includes automatic retry logic via `add_async_retry`.

**Migration path:**
```
# Before (deprecated)
LangchainLLMWrapper(langchain_llm)

# After
from openai import OpenAI
llm_factory("gpt-4o-mini", client=OpenAI(api_key="..."))
```

Sources: [src/ragas/llms/base.py:130-461](), [src/ragas/llms/__init__.py:1-46]()

---

## Embedding Integration

### Abstract Base: `BaseRagasEmbedding` (Modern)

[src/ragas/embeddings/base.py:29-179]()

The modern embedding base class. Concrete implementations override `embed_text` and `aembed_text`; batch methods (`embed_texts`, `aembed_texts`) are provided with default implementations.

| Method | Description |
|---|---|
| `embed_text(text, **kwargs)` | Embed a single string synchronously |
| `aembed_text(text, **kwargs)` | Embed a single string asynchronously |
| `embed_texts(texts, **kwargs)` | Embed a list; calls `embed_text` per item |
| `aembed_texts(texts, **kwargs)` | Embed a list concurrently via `asyncio.gather` |

If `cache` is passed to the constructor, `embed_text` and `aembed_text` are wrapped with `cacher()`.

### `embedding_factory()`

[src/ragas/embeddings/base.py:655-773]()

Unified factory for embedding instances. Supports both a legacy interface (backward-compatible, returns `BaseRagasEmbeddings`) and a modern interface (returns `BaseRagasEmbedding`).

**Signature:**

```
embedding_factory(
    provider: str = "openai",
    model: Optional[str] = None,
    run_config: Optional[RunConfig] = None,
    client: Optional[Any] = None,
    interface: str = "auto",
    base_url: Optional[str] = None,
    cache: Optional[CacheInterface] = None,
    **kwargs
) -> Union[BaseRagasEmbeddings, BaseRagasEmbedding]
```

**Interface auto-detection** (`_is_legacy_embedding_call()`):
- **Legacy** if no `client` is provided AND (`provider` looks like a model name OR provider is `"openai"`)
- **Modern** otherwise (client provided, or interface explicitly set to `"modern"`)

**Legacy behavior**: wraps `OpenAIEmbeddings` in a `LangchainEmbeddingsWrapper` (also deprecated).

**Modern behavior**: dispatches to a provider registry via `_get_provider_registry()`.

**Provider registry** [src/ragas/embeddings/base.py:797-817]():

| Provider name | Class |
|---|---|
| `openai` | `OpenAIEmbeddings` |
| `google` | `GoogleEmbeddings` |
| `litellm` | `LiteLLMEmbeddings` |
| `huggingface` | `HuggingFaceEmbeddings` |

The `provider` string also supports `"provider/model"` notation, e.g. `"openai/text-embedding-3-small"`.

### Modern Provider Classes

Each modern provider class:
- Extends `BaseRagasEmbedding`
- Declares `PROVIDER_NAME`, optionally `REQUIRES_CLIENT`, `REQUIRES_MODEL`, `DEFAULT_MODEL`
- Implements `embed_text` and `aembed_text`
- Can be instantiated directly or via `embedding_factory()`

**Embedding Provider Hierarchy**

```mermaid
classDiagram
    class BaseRagasEmbedding {
        +embed_text(text)
        +aembed_text(text)
        +embed_texts(texts)
        +aembed_texts(texts)
        +cache: CacheInterface
    }
    class OpenAIEmbeddings {
        +PROVIDER_NAME: "openai"
        +REQUIRES_CLIENT: True
        +DEFAULT_MODEL: "text-embedding-3-small"
    }
    class GoogleEmbeddings {
        +PROVIDER_NAME: "google"
        +REQUIRES_CLIENT: True
    }
    class LiteLLMEmbeddings {
        +PROVIDER_NAME: "litellm"
    }
    class HuggingFaceEmbeddings {
        +PROVIDER_NAME: "huggingface"
        +DEFAULT_MODEL: "all-MiniLM-L6-v2"
    }
    BaseRagasEmbedding <|-- OpenAIEmbeddings
    BaseRagasEmbedding <|-- GoogleEmbeddings
    BaseRagasEmbedding <|-- LiteLLMEmbeddings
    BaseRagasEmbedding <|-- HuggingFaceEmbeddings
```

Sources: [src/ragas/embeddings/__init__.py:1-77](), [src/ragas/embeddings/base.py:797-844]()

### `BaseRagasEmbeddings` (Legacy Abstract Base)

[src/ragas/embeddings/base.py:182-257]()

Extends LangChain's `Embeddings`. Used by legacy wrappers. Requires implementing:
- `embed_query(text)` / `aembed_query(text)` 
- `embed_documents(texts)` / `aembed_documents(texts)`

Provides `embed_text()` and `embed_texts()` as convenience methods with retry logic from `RunConfig`.

### `HuggingfaceEmbeddings` (Legacy)

[src/ragas/embeddings/base.py:391-522]()

Still available as part of the legacy interface. Uses `sentence_transformers`. Supports both bi-encoder (for `embed_documents`) and cross-encoder (for `predict`) models, auto-detected from the model config via `MODEL_FOR_SEQUENCE_CLASSIFICATION_MAPPING_NAMES`.

### Legacy Embedding Wrappers (Deprecated)

| Class | Wraps |
|---|---|
| `LangchainEmbeddingsWrapper` | Any LangChain `Embeddings` instance |
| `LlamaIndexEmbeddingsWrapper` | Any LlamaIndex `BaseEmbedding` instance |

Both emit `DeprecationWarning` on instantiation. The `set_run_config` method on `LangchainEmbeddingsWrapper` applies OpenAI-specific timeout and rate limit settings when wrapping `OpenAIEmbeddings`.

Sources: [src/ragas/embeddings/base.py:260-601]()

---

## Caching

Both LLM and embedding classes accept a `cache: CacheInterface` parameter. When provided, the relevant generation methods are wrapped at construction time using `cacher()` from `ragas.cache`.

**LLM caching** (in `InstructorLLM.__init__`):
```
self.generate = cacher(cache_backend=self.cache)(self.generate)
self.agenerate = cacher(cache_backend=self.cache)(self.agenerate)
```

**Embedding caching** (in `BaseRagasEmbedding.__init__`):
```
self.embed_text = cacher(cache_backend=self.cache)(self.embed_text)
self.aembed_text = cacher(cache_backend=self.cache)(self.aembed_text)
```

The legacy `BaseRagasLLM` and `BaseRagasEmbeddings` also apply caching to their lower-level methods (`generate_text`, `agenerate_text`, `embed_query`, `embed_documents`, etc.).

The cache wrapping occurs at the instance level so the cached version replaces the method on `self`, not the class.

For detailed documentation on `CacheInterface` and `DiskCacheBackend`, see [Caching and Performance](#6.4).

Sources: [src/ragas/llms/base.py:62-66](), [src/ragas/llms/base.py:819-821](), [src/ragas/embeddings/base.py:44-48]()

---

## Provider Configuration Reference

### LLM Providers

| Provider | `provider=` | Client type | Adapter used | Notes |
|---|---|---|---|---|
| OpenAI | `"openai"` | `openai.OpenAI` / `AsyncOpenAI` | instructor | Mode.JSON default |
| Anthropic | `"anthropic"` | `anthropic.Anthropic` | instructor | |
| Google Gemini (new SDK) | `"google"` | `google.genai.Client` | instructor | `instructor.from_genai()` |
| Google Gemini (old SDK) | `"google"` | `genai.GenerativeModel` | litellm | Auto-routed to LiteLLM |
| Azure OpenAI | `"azure"` | litellm.completion | litellm | Pass deployment name as model |
| Groq | `"groq"` | `groq.Groq` | instructor | |
| Mistral | `"mistral"` | `mistralai.Mistral` | instructor | |
| Cohere | `"cohere"` | `cohere.Cohere` | instructor | |
| AWS Bedrock | `"litellm"` | `litellm.completion` | litellm | Via LiteLLM routing |
| Google Vertex AI | `"litellm"` | `litellm.completion` | litellm | Via LiteLLM routing |
| Ollama / local | `"openai"` | `openai.OpenAI(base_url=...)` | instructor | OpenAI-compatible API |
| DeepSeek / xAI | `"deepseek"` / `"xai"` | OpenAI-compatible | instructor | Auto-detected by API shape |

Sources: [src/ragas/llms/base.py:463-603](), [docs/howtos/customizations/customize_models.md:1-176](), [docs/howtos/llm-adapters.md:1-459]()

### Embedding Providers

| Provider | `provider=` | Client required | Default model |
|---|---|---|---|
| OpenAI | `"openai"` | Yes | `text-embedding-3-small` |
| Google | `"google"` | Yes | — |
| LiteLLM | `"litellm"` | No | — |
| HuggingFace | `"huggingface"` | No | `all-MiniLM-L6-v2` |

LiteLLM embeddings support Azure, Vertex AI, and Bedrock via `api_base`, `api_key`, `api_version` kwargs passed to `embedding_factory`.

Sources: [src/ragas/embeddings/base.py:797-844](), [docs/howtos/customizations/customize_models.md:44-176]()

---

## Usage Tracking

Every LLM and embedding call fires an analytics event. `InstructorLLM` and `LiteLLMStructuredLLM` call `track(LLMUsageEvent(...))` in both `generate` and `agenerate`. Embedding providers call `track(EmbeddingUsageEvent(...))`. `llm_factory` itself also emits a `LLMUsageEvent` after successful construction.

These events are batched and sent to the analytics backend (opt-out via `RAGAS_DO_NOT_TRACK`). See [Analytics and Usage Tracking](#9.4) for details.

Sources: [src/ragas/llms/base.py:737-748](), [src/ragas/llms/litellm_llm.py:208-217](), [src/ragas/embeddings/base.py:303-314]()

---

