<!-- source: DeepWiki mcp.deepwiki.com · repo 567-labs/instructor · page 4 Client Initialization · fetched 2026-11-19 -->

# Client Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/document_segmentation.md](docs/examples/document_segmentation.md)
- [docs/integrations/cohere.md](docs/integrations/cohere.md)
- [docs/learning/getting_started/client_setup.md](docs/learning/getting_started/client_setup.md)
- [examples/cohere/cohere.py](examples/cohere/cohere.py)
- [instructor/auto_client.py](instructor/auto_client.py)
- [instructor/models.py](instructor/models.py)
- [tests/llm/test_new_client.py](tests/llm/test_new_client.py)
- [tests/test_auto_client.py](tests/test_auto_client.py)

</details>



This document explains how to initialize Instructor clients for working with LLM providers. Instructor provides a unified `from_provider()` function that handles provider detection, SDK initialization, API configuration, and patching in a single call.

For details on what happens during patching, see [Patching Mechanism](page 3.1). For provider-specific integration details, see [Provider-Specific Integration](page 5).

## Overview

Instructor clients are initialized through the `from_provider()` factory function defined in `instructor.auto_client`. This function:

1. Parses the provider/model string
2. Initializes the appropriate provider SDK
3. Configures API keys from environment variables or kwargs
4. Patches the client with structured output capabilities
5. Returns an `Instructor` or `AsyncInstructor` instance

The initialization process abstracts away provider-specific setup, allowing the same code pattern to work across 18+ different providers.

Sources: [instructor/auto_client.py:77-119]()

## The from_provider() Function

The `from_provider()` function is the primary entry point for creating Instructor clients.

### Function Signature

```python
def from_provider(
    model: Union[str, KnownModelName],
    async_client: bool = False,
    cache: BaseCache | None = None,
    mode: Union[instructor.Mode, None] = None,
    **kwargs: Any,
) -> Union[Instructor, AsyncInstructor]
```

Sources: [instructor/auto_client.py:77-83]()

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `str` or `KnownModelName` | Provider and model name in format `"provider/model-name"` |
| `async_client` | `bool` | If `True`, returns `AsyncInstructor`; otherwise returns `Instructor` |
| `cache` | `BaseCache` or `None` | Optional cache adapter (e.g., `AutoCache`, `RedisCache`) |
| `mode` | `instructor.Mode` or `None` | Override default mode for the provider |
| `**kwargs` | `Any` | Provider-specific configuration options |

Sources: [instructor/auto_client.py:84-97]()

### Model String Format

The `model` parameter follows the format `"provider/model-name"`:

- `provider`: One of the supported provider names (openai, anthropic, google, etc.)
- `model-name`: The specific model identifier for that provider

Examples:
- `"openai/gpt-4o-mini"`
- `"anthropic/claude-3-5-sonnet-latest"`
- `"google/gemini-2.0-flash"`
- `"cohere/command-a-03-2025"`

If the string does not contain a `/` separator, `from_provider()` raises a `ConfigurationError`.

Sources: [instructor/auto_client.py:124-132](), [tests/test_auto_client.py:92-98]()

### Client Initialization Flow

```mermaid
graph TB
    A["from_provider(model_string, **kwargs)"] --> B["Split provider/model"]
    B --> C["Extract api_key from kwargs"]
    C --> D["Match provider string"]
    
    D --> E["openai"]
    D --> F["anthropic"]
    D --> G["google"]
    D --> H["cohere"]
    D --> I["groq"]
    D --> J["Other Providers"]
    
    E --> K["Import openai.OpenAI"]
    F --> L["Import anthropic.Anthropic"]
    G --> M["Import google.genai.Client"]
    H --> N["Import cohere.ClientV2"]
    I --> O["Import groq.Groq"]
    J --> P["Import Provider SDK"]
    
    K --> Q["Create SDK client with api_key"]
    L --> Q
    M --> Q
    N --> Q
    O --> Q
    P --> Q
    
    Q --> R["Call from_<provider>()"]
    R --> S["Patch client with instructor"]
    S --> T["Return Instructor or AsyncInstructor"]
    
    U["async_client=True"] --> V["Use Async SDK classes"]
    V --> Q
```

Sources: [instructor/auto_client.py:124-194](), [instructor/auto_client.py:158-178]()

## Client Types

The `from_provider()` function returns one of two client types based on the `async_client` parameter.

### Instructor (Synchronous)

Returned when `async_client=False` (default). Provides synchronous methods:

```python
client = instructor.from_provider("openai/gpt-4o-mini")
# Type: Instructor

response = client.chat.completions.create(
    response_model=UserModel,
    messages=[{"role": "user", "content": "..."}],
)
```

Sources: [tests/test_auto_client.py:50-67]()

### AsyncInstructor (Asynchronous)

Returned when `async_client=True`. Provides asynchronous methods:

```python
async_client = instructor.from_provider(
    "openai/gpt-4o-mini",
    async_client=True
)
# Type: AsyncInstructor

response = await async_client.chat.completions.create(
    response_model=UserModel,
    messages=[{"role": "user", "content": "..."}],
)
```

Sources: [tests/test_auto_client.py:70-89]()

### Type Safety

The function uses `@overload` decorators to provide type hints that correctly infer the return type based on the `async_client` parameter.

Sources: [instructor/auto_client.py:41-75]()

## Basic Usage Examples

### Simple Synchronous Client

The most straightforward initialization pattern:

```python
import instructor
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int

# Initialize client
client = instructor.from_provider("openai/gpt-4o-mini")

# Use client
user = client.chat.completions.create(
    response_model=User,
    messages=[{"role": "user", "content": "Jason is 25 years old"}],
)
```

Sources: [tests/test_auto_client.py:50-67](), [docs/examples/document_segmentation.md:75-80]()

### Asynchronous Client

For async/await patterns:

```python
import instructor
import asyncio

async def extract_user():
    client = instructor.from_provider(
        "anthropic/claude-3-5-haiku-latest",
        async_client=True
    )
    
    user = await client.chat.completions.create(
        response_model=User,
        messages=[{"role": "user", "content": "Jason is 25 years old"}],
    )
    return user

user = asyncio.run(extract_user())
```

Sources: [tests/test_auto_client.py:70-89]()

### With Caching

Enable response caching using the `cache` parameter:

```python
from instructor.cache import AutoCache

cache = AutoCache(maxsize=1000)

client = instructor.from_provider(
    "openai/gpt-4o-mini",
    cache=cache
)
```

Sources: [instructor/auto_client.py:105-119]()

### With Mode Override

Override the default mode for a provider:

```python
import instructor

# Force JSON mode instead of default TOOLS mode
client = instructor.from_provider(
    "openai/gpt-4o-mini",
    mode=instructor.Mode.JSON
)
```

Sources: [instructor/auto_client.py:81]()

### With Provider-Specific Parameters

Pass additional parameters specific to the provider:

```python
# Anthropic requires max_tokens
client = instructor.from_provider(
    "anthropic/claude-3-5-haiku-latest",
    max_tokens=4096
)

# Azure OpenAI requires endpoint and api_version
client = instructor.from_provider(
    "azure_openai/gpt-4o-mini",
    azure_endpoint="https://your-resource.openai.azure.com",
    api_version="2024-02-01"
)
```

Sources: [instructor/auto_client.py:363-369](), [instructor/auto_client.py:196-248]()

## Initialization Process Details

### Provider Detection and SDK Initialization

The `from_provider()` function uses a series of `if/elif` statements to match the provider string and initialize the appropriate SDK:

```mermaid
graph TD
    A["Parse model string"] --> B{"provider == 'openai'?"}
    B -->|Yes| C["import openai"]
    B -->|No| D{"provider == 'anthropic'?"}
    
    C --> E["OpenAI() or AsyncOpenAI()"]
    E --> F["from_openai(client, model, mode, **kwargs)"]
    
    D -->|Yes| G["import anthropic"]
    D -->|No| H{"provider == 'google'?"}
    
    G --> I["Anthropic() or AsyncAnthropic()"]
    I --> J["from_anthropic(client, model, mode, **kwargs)"]
    
    H -->|Yes| K["import google.genai"]
    H -->|No| L["Other providers..."]
    
    K --> M["genai.Client(vertexai, api_key)"]
    M --> N["from_genai(client, model, mode, **kwargs)"]
    
    F --> O["Return Instructor or AsyncInstructor"]
    J --> O
    N --> O
```

Sources: [instructor/auto_client.py:158-457]()

Each provider branch:
1. Imports the required SDK package
2. Creates a client instance (sync or async based on `async_client`)
3. Calls the provider-specific `from_<provider>()` function
4. Returns the patched client

Sources: [instructor/auto_client.py:158-178](), [instructor/auto_client.py:353-391](), [instructor/auto_client.py:393-457]()

### API Key Configuration

API keys are extracted in this priority order:

1. Explicit `api_key` parameter in kwargs
2. Provider-specific environment variables
3. SDK default behavior (e.g., OpenAI SDK checks `OPENAI_API_KEY`)

```mermaid
graph LR
    A["from_provider(..., api_key='...')"] --> B["Use explicit api_key"]
    C["No api_key in kwargs"] --> D["Check provider env vars"]
    D --> E["OPENAI_API_KEY"]
    D --> F["ANTHROPIC_API_KEY"]
    D --> G["GOOGLE_API_KEY"]
    D --> H["COHERE_API_KEY"]
    D --> I["Other env vars"]
    
    E --> J["Pass to SDK client"]
    F --> J
    G --> J
    H --> J
    I --> J
    
    K["No env var set"] --> L["SDK uses default behavior"]
```

Sources: [instructor/auto_client.py:147-157](), [instructor/auto_client.py:542-547]()

The `api_key` parameter is popped from kwargs before being passed to the SDK constructor:

```python
api_key = None
if "api_key" in kwargs:
    api_key = kwargs.pop("api_key")
```

This prevents the key from being passed both explicitly and in kwargs.

Sources: [instructor/auto_client.py:147-157]()

### Mode Selection

Each provider has a default mode that is used unless explicitly overridden:

| Provider | Default Mode | Override Example |
|----------|--------------|------------------|
| OpenAI | `instructor.Mode.TOOLS` | `mode=instructor.Mode.JSON` |
| Anthropic | `instructor.Mode.ANTHROPIC_TOOLS` | `mode=instructor.Mode.ANTHROPIC_JSON` |
| Google | `instructor.Mode.GENAI_TOOLS` | `mode=instructor.Mode.GENAI_STRUCTURED_OUTPUTS` |
| Cohere | `instructor.Mode.COHERE_TOOLS` | N/A |
| Ollama | Model-dependent (TOOLS or JSON) | `mode=instructor.Mode.JSON` |

The mode parameter is passed to the provider-specific `from_<provider>()` function, which handles mode-specific setup.

Sources: [instructor/auto_client.py:171](), [instructor/auto_client.py:367](), [instructor/auto_client.py:427]()

### Error Handling During Initialization

The initialization process handles several types of errors:

**Import Errors**: If the required SDK package is not installed:

```python
try:
    import openai
    # ... initialization
except ImportError:
    raise ConfigurationError(
        "The openai package is required to use the OpenAI provider. "
        "Install it with `pip install openai`."
    )
```

Sources: [instructor/auto_client.py:179-185]()

**Configuration Errors**: Missing required configuration:

```python
if not api_key:
    raise ConfigurationError(
        "ANTHROPIC_API_KEY is not set. "
        "Set it with `export ANTHROPIC_API_KEY=<your-api-key>`"
    )
```

Sources: [instructor/auto_client.py:209-224]()

**Invalid Provider Format**: Malformed model string:

```python
try:
    provider, model_name = model.split("/", 1)
except ValueError:
    raise ConfigurationError(
        'Model string must be in format "provider/model-name" '
        '(e.g. "openai/gpt-4" or "anthropic/claude-3-sonnet")'
    )
```

Sources: [instructor/auto_client.py:124-132]()

## Common Configuration Patterns

### Environment-Based Configuration

Most applications configure API keys via environment variables:

```bash
# Set environment variables
export OPENAI_API_KEY="sk-..."
export ANTHROPIC_API_KEY="sk-ant-..."
export GOOGLE_API_KEY="..."
export COHERE_API_KEY="..."
```

Then initialize without explicit api_key:

```python
# SDK automatically reads from environment
client = instructor.from_provider("openai/gpt-4o-mini")
```

Sources: [instructor/auto_client.py:203](), [instructor/auto_client.py:403]()

### Explicit API Key Configuration

For dynamic key management or testing:

```python
client = instructor.from_provider(
    "openai/gpt-4o-mini",
    api_key="sk-..."
)
```

Sources: [tests/test_auto_client.py:140-161]()

### Azure OpenAI Configuration

Azure requires additional configuration:

```bash
export AZURE_OPENAI_API_KEY="..."
export AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com"
```

Or via kwargs:

```python
client = instructor.from_provider(
    "azure_openai/gpt-4o-mini",
    api_key="...",
    azure_endpoint="https://your-resource.openai.azure.com",
    api_version="2024-02-01"
)
```

Sources: [instructor/auto_client.py:196-248]()

### Databricks Configuration

Databricks requires host and token:

```bash
export DATABRICKS_HOST="https://your-workspace.cloud.databricks.com"
export DATABRICKS_TOKEN="dapi..."
```

```python
client = instructor.from_provider("databricks/dbrx-instruct")
```

Sources: [instructor/auto_client.py:266-352](), [tests/test_auto_client.py:273-304]()

### Google Cloud / VertexAI Configuration

For VertexAI, pass project and location:

```python
client = instructor.from_provider(
    "google/gemini-2.0-flash",
    vertexai=True,
    project="your-project-id",
    location="us-central1"
)
```

Sources: [instructor/auto_client.py:393-457]()

### AWS Bedrock Configuration

Bedrock uses AWS credentials:

```python
client = instructor.from_provider(
    "bedrock/anthropic.claude-3-sonnet",
    region="us-east-1",
    aws_access_key_id="...",
    aws_secret_access_key="..."
)
```

Sources: [instructor/auto_client.py:647-721]()

## Provider-Specific Implementations

Each provider has unique characteristics that Instructor handles through provider-specific adaptations while maintaining a consistent interface.

### OpenAI Implementation

OpenAI provides the most comprehensive feature set, serving as the reference implementation:

- Full function calling support via `TOOLS` mode
- Parallel function calls via `PARALLEL_TOOLS` mode
- JSON mode for direct structured outputs
- Streaming support for all modes

Sources: [docs/integrations/index.md:16-17]()

### Anthropic Implementation

Anthropic requires specific handling for Claude models:

- `ANTHROPIC_TOOLS` mode for function calling
- `ANTHROPIC_JSON` mode for JSON outputs
- Multimodal support through `Image` and `PDF` classes
- Caching support for repeated content

The [Image class](docs/integrations/anthropic.md:139-183) and [PDF class](docs/integrations/anthropic.md:194-231) provide multimodal capabilities:

```python
# Image processing
Image.from_url(url)
Image.from_path("path/to/image.jpg") 
Image.from_base64("base64_string")

# PDF processing with caching
PdfWithCacheControl.from_url(url)
```

Sources: [docs/integrations/anthropic.md:145-183](), [docs/integrations/anthropic.md:235-277]()

### Google/Gemini Implementation

Google models support multiple integration paths:

- `GENAI_TOOLS` mode for function calling
- `GENAI_STRUCTURED_OUTPUTS` mode for JSON schema
- `generation_config` parameter for model configuration
- Both `messages.create()` and `chat.completions.create()` methods

Sources: [docs/integrations/google.md:282-287](), [docs/integrations/google.md:102-136]()

### Ollama Implementation

Ollama provides local model execution with intelligent mode selection:

- Automatic `TOOLS` mode for function-calling models (`llama3.1`, `qwen2.5`)
- Fallback to `JSON` mode for other models
- Timeout handling for local processing
- Async support for concurrent requests

Sources: [docs/integrations/ollama.md:132-158]()

## Error Handling and Resilience

Instructor provides comprehensive error handling and retry logic across all providers through integration with the Tenacity library.

### Provider-Specific Error Types

```mermaid
graph TD
    A["ProviderError"] --> B["RateLimitError"]
    A --> C["APIError"]
    A --> D["ValidationError"]
    A --> E["NetworkError"]
    A --> F["TimeoutError"]
    
    G["RetryStrategy"] --> H["@retry"]
    H --> I["stop_after_attempt"]
    H --> J["wait_exponential"]
    H --> K["retry_if_exception_type"]
    
    B --> L["ExponentialBackoff"]
    C --> M["ImmediateRetry"]
    D --> N["ValidationRetry"]
    E --> O["NetworkRetry"]
    F --> P["TimeoutRetry"]
    
    L --> Q["SuccessfulResponse"]
    M --> Q
    N --> Q
    O --> Q
    P --> Q
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#fbf,stroke:#333,stroke-width:2px
    style Q fill:#bfb,stroke:#333,stroke-width:2px
```

Sources: [docs/concepts/retrying.md:92-112](), [docs/concepts/retrying.md:354-380]()

### Retry Configuration Examples

Different providers require different retry strategies:

```python
# Rate limit handling for OpenAI
@retry(
    retry=retry_if_exception_type(RateLimitError),
    wait=wait_exponential(multiplier=2, min=1, max=120),
    stop=stop_after_attempt(5)
)

# Validation error handling
@retry(
    retry=retry_if_exception_type(ValidationError),
    wait=wait_exponential(multiplier=1, min=1, max=10),
    stop=stop_after_attempt(3)
)
```

Sources: [docs/concepts/retrying.md:414-427](), [docs/concepts/retrying.md:432-444]()

### Built-in Retry Integration

Instructor clients include built-in retry capabilities:

- `max_retries` parameter for automatic retries
- `timeout` parameter for request timeouts
- Provider-specific error handling
- Exponential backoff strategies

Sources: [docs/integrations/ollama.md:40-75](), [docs/concepts/retrying.md:305-325]()

## Performance Considerations

Provider integration affects performance through several factors that Instructor optimizes automatically.

### Concurrency Patterns

Instructor supports multiple concurrency patterns for batch processing:

```python
# Async gather for ordered results
async def process_batch():
    tasks = [client.chat.completions.create(...) for item in items]
    results = await asyncio.gather(*tasks)

# Rate-limited processing
semaphore = asyncio.Semaphore(3)
async def rate_limited_process():
    async with semaphore:
        return await client.chat.completions.create(...)
```

Sources: [examples/asyncio-benchmarks/run.py:84-125](), [examples/asyncio-benchmarks/run.py:127-155]()

### Provider-Specific Optimizations

Each provider has unique performance characteristics:

- **OpenAI**: Parallel tool calls reduce latency
- **Anthropic**: Prompt caching reduces costs for repeated content
- **Google**: Batch processing optimizes quota usage
- **Ollama**: Local processing eliminates network latency

Sources: [docs/integrations/anthropic.md:407-482](), [docs/integrations/google.md:89-136]()

### Caching Strategies

Instructor supports multiple caching layers:

- Response caching for identical requests
- Prompt caching for repeated contexts
- Model result caching for expensive operations
- Provider-specific caching mechanisms

Sources: [docs/integrations/anthropic.md:407-482]()

---

