<!-- source: DeepWiki mcp.deepwiki.com · repo 567-labs/instructor · page 5 Provider-Specific Integration · fetched 2026-11-19 -->

# Provider-Specific Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pyright.yml](.github/workflows/pyright.yml)
- [.github/workflows/scheduled-release.yml](.github/workflows/scheduled-release.yml)
- [docs/examples/document_segmentation.md](docs/examples/document_segmentation.md)
- [docs/integrations/cohere.md](docs/integrations/cohere.md)
- [docs/learning/getting_started/client_setup.md](docs/learning/getting_started/client_setup.md)
- [examples/cohere/cohere.py](examples/cohere/cohere.py)
- [instructor/auto_client.py](instructor/auto_client.py)
- [instructor/batch/models.py](instructor/batch/models.py)
- [instructor/models.py](instructor/models.py)
- [instructor/providers/anthropic/utils.py](instructor/providers/anthropic/utils.py)
- [instructor/providers/bedrock/client.py](instructor/providers/bedrock/client.py)
- [instructor/providers/gemini/utils.py](instructor/providers/gemini/utils.py)
- [instructor/utils/core.py](instructor/utils/core.py)
- [tests/llm/test_genai/test_utils.py](tests/llm/test_genai/test_utils.py)
- [tests/llm/test_new_client.py](tests/llm/test_new_client.py)
- [tests/test_auto_client.py](tests/test_auto_client.py)
- [tests/test_process_response.py](tests/test_process_response.py)
- [tests/test_response_model_conversion.py](tests/test_response_model_conversion.py)
- [tests/test_schema.py](tests/test_schema.py)

</details>



This document provides detailed integration guides for each LLM provider supported by Instructor. Each provider has unique characteristics, configuration requirements, and capabilities that are covered in depth in their respective sections.

## Overview

Instructor supports 15+ LLM providers through the `from_provider()` factory function, which automatically configures provider-specific clients. While the interface is unified, each provider requires specific setup and has unique capabilities.

### Provider Categories

Instructor organizes providers into three categories based on their API compatibility:

**Diagram: Provider Categories and SDK Dependencies**

```mermaid
graph TB
    subgraph CloudNative["Cloud Native Providers"]
        OpenAI["openai<br/>OpenAI SDK"]
        Anthropic["anthropic<br/>Anthropic SDK"]
        Cohere["cohere<br/>Cohere SDK"]
        Google["google<br/>GenAI SDK"]
    end
    
    subgraph OpenAICompatible["OpenAI-Compatible"]
        Groq["groq<br/>Groq SDK"]
        Cerebras["cerebras<br/>Cerebras SDK"]
        Fireworks["fireworks<br/>Fireworks SDK"]
        DeepSeek["deepseek<br/>OpenAI SDK + base_url"]
        Perplexity["perplexity<br/>OpenAI SDK + base_url"]
        Ollama["ollama<br/>OpenAI SDK + base_url"]
        Databricks["databricks<br/>OpenAI SDK + base_url"]
    end
    
    subgraph SpecialCases["Special Cases"]
        Bedrock["bedrock<br/>boto3"]
        VertexAI["vertexai<br/>GenAI SDK + vertexai=True"]
        LiteLLM["litellm<br/>LiteLLM Proxy"]
        XAI["xai<br/>xAI SDK"]
    end
    
    FromProvider["from_provider()"] --> CloudNative
    FromProvider --> OpenAICompatible
    FromProvider --> SpecialCases
```

Sources: [instructor/auto_client.py:17-38](), [instructor/auto_client.py:158-1029]()

### Supported Providers

| Provider | SDK Required | Default Mode | Async Support |
|----------|-------------|--------------|---------------|
| `openai` | `openai` | `TOOLS` | ✓ |
| `anthropic` | `anthropic` | `ANTHROPIC_TOOLS` | ✓ |
| `google` | `google-genai` | `GENAI_TOOLS` | ✓ |
| `cohere` | `cohere>=5.1.8` | `COHERE_TOOLS` | ✓ |
| `mistral` | `mistralai` | `TOOLS` | ✓ |
| `groq` | `groq` | `TOOLS` | ✓ |
| `perplexity` | `openai` | `JSON` | ✓ |
| `cerebras` | `cerebras` | `TOOLS` | ✓ |
| `fireworks` | `fireworks-ai` | `TOOLS` | ✓ |
| `deepseek` | `openai` | `TOOLS` | ✓ |
| `ollama` | `openai` | `TOOLS/JSON` | ✓ |
| `bedrock` | `boto3` | `BEDROCK_TOOLS` | ✓ |
| `databricks` | `openai` | `TOOLS` | ✓ |
| `writer` | `writerai` | `TOOLS` | ✓ |
| `xai` | `xai-sdk` | `XAI_JSON` | ✓ |
| `litellm` | `litellm` | Various | ✓ |

Sources: [instructor/auto_client.py:17-38](), [tests/test_auto_client.py:20-34]()

## Configuration Patterns

Provider-specific clients are created using one of two patterns:

### Using from_provider()

The simplest way to configure any provider:

```python
import instructor

# Basic usage
client = instructor.from_provider("openai/gpt-4o-mini")

# With async
async_client = instructor.from_provider(
    "anthropic/claude-3-5-haiku-latest",
    async_client=True
)

# With configuration
client = instructor.from_provider(
    "google/gemini-2.0-flash",
    mode=instructor.Mode.GENAI_STRUCTURED_OUTPUTS,
    api_key="your-key"
)
```

Sources: [instructor/auto_client.py:77-119](), [tests/test_auto_client.py:49-89]()

### Using Provider-Specific Functions

For more control, use provider-specific functions:

```python
import instructor
import anthropic

# Create provider client
anthropic_client = anthropic.Anthropic(api_key="your-key")

# Patch with instructor
client = instructor.from_anthropic(
    anthropic_client,
    mode=instructor.Mode.ANTHROPIC_TOOLS,
    max_tokens=4096
)
```

Sources: [instructor/auto_client.py:353-391](), [tests/llm/test_new_client.py:163-195]()

### API Key Configuration

API keys can be provided via environment variables or kwargs:

**Diagram: API Key Resolution Flow**

```mermaid
graph TD
    A["from_provider()"] --> B{api_key in kwargs?}
    B -->|Yes| C["Use kwargs api_key"]
    B -->|No| D["Check Environment"]
    
    D --> E{Provider?}
    E -->|openai| F["OPENAI_API_KEY"]
    E -->|anthropic| G["ANTHROPIC_API_KEY"]
    E -->|google| H["GOOGLE_API_KEY"]
    E -->|cohere| I["CO_API_KEY"]
    E -->|mistral| J["MISTRAL_API_KEY"]
    E -->|groq| K["GROQ_API_KEY"]
    
    C --> L["Create Client"]
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
```

Sources: [instructor/auto_client.py:147-157](), [instructor/auto_client.py:203-223](), [instructor/auto_client.py:272-282]()

## OpenAI and Compatible Providers

OpenAI and OpenAI-compatible providers share the same SDK interface but connect to different endpoints. This category includes OpenAI, Azure OpenAI, Groq, DeepSeek, Perplexity, Cerebras, Fireworks, Databricks, and Ollama.

### OpenAI Configuration

**Diagram: OpenAI Client Initialization**

```mermaid
graph TD
    A["from_provider('openai/gpt-4o-mini')"] --> B["Parse provider string"]
    B --> C["Extract api_key"]
    C --> D{api_key provided?}
    D -->|Yes| E["Use provided key"]
    D -->|No| F["Check OPENAI_API_KEY env"]
    E --> G["openai.OpenAI()"]
    F --> G
    G --> H["from_openai()"]
    H --> I["Patch with mode=TOOLS"]
    I --> J["Return Instructor client"]
```

Sources: [instructor/auto_client.py:158-194]()

OpenAI supports three primary modes:

| Mode | Use Case | Features |
|------|----------|----------|
| `TOOLS` | Default, most reliable | Function calling, parallel tools |
| `JSON` | Simple JSON responses | Direct JSON generation |
| `PARALLEL_TOOLS` | Multiple tool calls | Execute multiple functions in one request |

Example configuration:

```python
import instructor
from openai import OpenAI

# Using from_provider
client = instructor.from_provider("openai/gpt-4o-mini")

# Using from_openai with custom configuration
openai_client = OpenAI(
    api_key="your-key",
    organization="your-org",
    timeout=30.0,
    max_retries=2
)
client = instructor.from_openai(
    openai_client,
    mode=instructor.Mode.TOOLS
)
```

Sources: [instructor/auto_client.py:158-194](), [tests/test_auto_client.py:140-161]()

### Azure OpenAI

Azure OpenAI requires additional configuration:

```python
import instructor
import os

# Configuration via environment
os.environ["AZURE_OPENAI_API_KEY"] = "your-key"
os.environ["AZURE_OPENAI_ENDPOINT"] = "https://your-endpoint.openai.azure.com/"

# Using from_provider
client = instructor.from_provider(
    "azure_openai/gpt-4o-mini",
    api_version="2024-02-01"
)
```

Sources: [instructor/auto_client.py:196-264]()

### OpenAI-Compatible Providers

Providers like Groq, DeepSeek, and Perplexity use the OpenAI SDK with different base URLs:

**Diagram: OpenAI-Compatible Provider Flow**

```mermaid
graph TD
    A["from_provider('groq/llama-3.1-8b')"] --> B["Create openai.OpenAI()"]
    B --> C["Set base_url"]
    
    D["from_provider('deepseek/deepseek-chat')"] --> E["Create openai.OpenAI()"]
    E --> F["base_url='https://api.deepseek.com'"]
    
    G["from_provider('perplexity/sonar-pro')"] --> H["Create openai.OpenAI()"]
    H --> I["base_url='https://api.perplexity.ai'"]
    
    J["from_provider('ollama/llama3.1')"] --> K["Create openai.OpenAI()"]
    K --> L["base_url='http://localhost:11434/v1'"]
    
    C --> M["from_openai()"]
    F --> M
    I --> M
    L --> M
    
    M --> N["mode=TOOLS or JSON"]
    N --> O["Return Instructor client"]
```

Sources: [instructor/auto_client.py:581-612](), [instructor/auto_client.py:977-1029](), [instructor/auto_client.py:536-579]()

#### Groq

Groq provides fast inference with OpenAI compatibility:

```python
import instructor
from groq import Groq

# Using from_provider
client = instructor.from_provider("groq/llama-3.1-8b-instant")

# Using from_groq
groq_client = Groq(api_key="your-key")
client = instructor.from_groq(groq_client, model="llama-3.1-8b-instant")
```

Sources: [instructor/auto_client.py:581-612]()

#### DeepSeek

DeepSeek uses OpenAI SDK with custom base URL:

```python
import instructor

client = instructor.from_provider(
    "deepseek/deepseek-chat",
    api_key="your-deepseek-key"
)
```

Sources: [instructor/auto_client.py:977-1029]()

#### Ollama (Local Models)

Ollama provides local model execution with automatic mode selection:

```python
import instructor

# Automatically selects TOOLS mode for function-calling models
client = instructor.from_provider("ollama/llama3.1")

# Custom base_url for remote Ollama
client = instructor.from_provider(
    "ollama/qwen2.5",
    base_url="http://remote-server:11434/v1"
)
```

Ollama intelligently selects modes based on model capabilities:

```python
# Tool-capable models use TOOLS mode
tool_capable_models = {
    "llama3.1", "llama3.2", "llama4",
    "mistral-nemo", "firefunction-v2",
    "command-r", "command-r-plus",
    "qwen2.5", "qwen2.5-coder", "qwen3"
}

# Other models use JSON mode
```

Sources: [instructor/auto_client.py:907-975]()

### Databricks

Databricks uses OpenAI SDK with workspace endpoint:

```python
import instructor
import os

# Environment configuration
os.environ["DATABRICKS_HOST"] = "https://your-workspace.cloud.databricks.com"
os.environ["DATABRICKS_TOKEN"] = "your-token"

client = instructor.from_provider("databricks/dbrx-instruct")
```

The client automatically appends `/serving-endpoints` to the base URL if not present.

Sources: [instructor/auto_client.py:266-352](), [tests/test_auto_client.py:273-338]()

## Anthropic (Claude)

Anthropic's Claude models require specific handling due to their unique API design. Instructor provides specialized modes and utilities for Anthropic integration.

### Configuration

**Diagram: Anthropic Client Initialization**

```mermaid
graph TD
    A["from_provider('anthropic/claude-3-5-haiku')"] --> B["Extract api_key"]
    B --> C{api_key provided?}
    C -->|Yes| D["Use provided key"]
    C -->|No| E["Check ANTHROPIC_API_KEY env"]
    D --> F["anthropic.Anthropic()"]
    E --> F
    F --> G["from_anthropic()"]
    G --> H["Set max_tokens"]
    H --> I["mode=ANTHROPIC_TOOLS"]
    I --> J["Return Instructor client"]
```

Sources: [instructor/auto_client.py:353-391]()

Basic usage:

```python
import instructor
from anthropic import Anthropic

# Using from_provider
client = instructor.from_provider(
    "anthropic/claude-3-5-haiku-latest",
    max_tokens=4096
)

# Using from_anthropic
anthropic_client = Anthropic(api_key="your-key")
client = instructor.from_anthropic(
    anthropic_client,
    mode=instructor.Mode.ANTHROPIC_TOOLS,
    max_tokens=4096
)
```

Sources: [instructor/auto_client.py:353-391](), [tests/llm/test_new_client.py:163-195]()

### Anthropic Modes

Anthropic supports multiple modes for different use cases:

| Mode | Description | Use Case |
|------|-------------|----------|
| `ANTHROPIC_TOOLS` | Function calling | Structured extraction with tool use |
| `ANTHROPIC_JSON` | JSON responses | Direct JSON generation |
| `ANTHROPIC_REASONING_TOOLS` | Tools with reasoning | Extended thinking before tool use |
| `ANTHROPIC_PARALLEL_TOOLS` | Multiple tool calls | Parallel function execution |

Sources: [instructor/providers/anthropic/utils.py:442-460]()

### Anthropic-Specific Features

#### System Message Handling

Anthropic requires system messages in a separate parameter:

```python
# System messages are extracted and moved to 'system' parameter
messages = [
    {"role": "system", "content": "You are a helpful assistant"},
    {"role": "user", "content": "Extract user data"}
]

# Instructor automatically handles this conversion
```

The `extract_system_messages()` function processes system messages:

```python
# Multiple system messages are combined
system_messages = [
    {"type": "text", "text": "System instruction 1"},
    {"type": "text", "text": "System instruction 2"}
]
```

Sources: [instructor/providers/anthropic/utils.py:80-134](), [instructor/providers/anthropic/utils.py:23-77]()

#### Prompt Caching

Anthropic supports prompt caching to reduce costs for repeated content:

```python
# System messages with cache control
system_message = {
    "type": "text",
    "text": "Long context that should be cached...",
    "cache_control": {"type": "ephemeral"}
}
```

Sources: [instructor/providers/anthropic/utils.py:17-21]()

### Reask Handling

When validation fails, Anthropic uses tool results to provide feedback:

```python
# For ANTHROPIC_TOOLS mode
reask_msgs = [
    {"role": "assistant", "content": assistant_content},
    {
        "role": "user",
        "content": [{
            "type": "tool_result",
            "tool_use_id": tool_use_id,
            "content": f"Validation Error found:\n{exception}",
            "is_error": True
        }]
    }
]
```

Sources: [instructor/providers/anthropic/utils.py:137-183]()

## Google (Gemini, GenAI, VertexAI)

Google provides multiple integration paths through the GenAI SDK, supporting both Gemini (cloud) and VertexAI (enterprise). Instructor uses the unified `google-genai` package.

### Configuration

**Diagram: Google Client Initialization**

```mermaid
graph TD
    A["from_provider('google/gemini-2.0-flash')"] --> B["Check vertexai flag"]
    B --> C{vertexai=True?}
    C -->|No| D["Use GOOGLE_API_KEY"]
    C -->|Yes| E["Use project + location"]
    
    D --> F["genai.Client(api_key)"]
    E --> G["genai.Client(vertexai=True)"]
    
    F --> H["from_genai()"]
    G --> H
    
    H --> I["mode=GENAI_TOOLS"]
    I --> J["Return Instructor client"]
    
    K["Legacy 'vertexai' provider"] --> L["Deprecation Warning"]
    L --> M["Redirect to 'google' + vertexai=True"]
```

Sources: [instructor/auto_client.py:393-457](), [instructor/auto_client.py:789-852]()

Basic usage:

```python
import instructor

# Gemini (cloud)
client = instructor.from_provider(
    "google/gemini-2.0-flash",
    api_key="your-google-api-key"
)

# VertexAI (enterprise)
client = instructor.from_provider(
    "google/gemini-2.0-flash",
    vertexai=True,
    project="your-gcp-project",
    location="us-central1"
)
```

Sources: [instructor/auto_client.py:393-457]()

### Google Modes

Google supports multiple modes based on the integration method:

| Mode | Description | Structured Output |
|------|-------------|------------------|
| `GENAI_TOOLS` | Function calling | Uses GenAI tools API |
| `GENAI_STRUCTURED_OUTPUTS` | Structured outputs | Uses response schema |
| `GEMINI_JSON` | Legacy JSON mode | Direct JSON generation |
| `GEMINI_TOOLS` | Legacy tools mode | Legacy function calling |

Sources: [instructor/providers/gemini/utils.py:775-807](), [instructor/providers/gemini/utils.py:810-890]()

### Message Format Conversion

Google uses a different message format than OpenAI. Instructor automatically converts:

```python
# OpenAI format
openai_messages = [
    {"role": "system", "content": "You are helpful"},
    {"role": "user", "content": "Extract data"},
    {"role": "assistant", "content": "Here's the data"}
]

# Converted to Gemini format
gemini_messages = [
    {"role": "user", "parts": ["*You are helpful*\n\nExtract data"]},
    {"role": "model", "parts": ["Here's the data"]}
]
```

The `transform_to_gemini_prompt()` function handles this conversion:

Sources: [instructor/providers/gemini/utils.py:64-128]()

### Parameter Mapping

OpenAI-style parameters are mapped to Google's format:

```python
# OpenAI parameters
openai_params = {
    "max_tokens": 100,
    "temperature": 0.7,
    "n": 2,
    "top_p": 0.9,
    "stop": ["END"]
}

# Mapped to Google parameters
gemini_params = {
    "max_output_tokens": 100,
    "temperature": 0.7,
    "candidate_count": 2,
    "top_p": 0.9,
    "stop_sequences": ["END"]
}
```

Sources: [instructor/providers/gemini/utils.py:254-314](), [tests/llm/test_genai/test_utils.py:4-48]()

### Schema Validation

Google has specific schema requirements. Instructor validates and converts schemas:

```python
# Union types must be Optional or Decimal
# map_to_gemini_function_schema() converts:
# - Optional[T] → nullable field
# - Union[str, float] → anyOf for Decimal types
# - Enum fields → adds format: "enum"
```

Sources: [instructor/providers/gemini/utils.py:168-251]()

### Multimodal Content

Google supports multimodal content through the GenAI SDK:

```python
from instructor.processing.multimodal import Image, Audio, PDF

# Messages with images
messages = [
    {
        "role": "user",
        "content": [
            "Describe this image:",
            Image.from_url("https://example.com/image.jpg")
        ]
    }
]
```

The `convert_to_genai_messages()` function handles multimodal content:

Sources: [instructor/providers/gemini/utils.py:428-494]()

## Cohere

Cohere supports both V1 (legacy) and V2 (recommended) API clients. Instructor automatically detects the client version.

### Configuration

```python
import instructor
import cohere

# Using from_provider (automatically uses V2)
client = instructor.from_provider(
    "cohere/command-a-03-2025",
    max_tokens=1000
)

# Using V2 client directly
cohere_client = cohere.ClientV2(api_key="your-key")
client = instructor.from_cohere(cohere_client, model="command-a-03-2025")

# Using V1 client (legacy)
cohere_v1_client = cohere.Client(api_key="your-key")
client = instructor.from_cohere(cohere_v1_client, model="command-r-plus")
```

Sources: [instructor/auto_client.py:503-534](), [examples/cohere/cohere.py:1-59]()

### Cohere V2 API

The V2 API uses OpenAI-compatible message format:

```python
from pydantic import BaseModel, Field

class Person(BaseModel):
    name: str = Field(description="name of the person")
    country_of_origin: str = Field(description="country of origin")

class Group(BaseModel):
    group_name: str = Field(description="name of the group")
    members: list[Person] = Field(description="list of members")

# OpenAI-compatible messages
response = client.messages.create(
    response_model=Group,
    messages=[{"role": "user", "content": "Extract band members..."}],
    temperature=0
)
```

Sources: [examples/cohere/cohere.py:14-36](), [tests/llm/test_new_client.py:264-316]()

### Nested Models

Cohere supports complex nested structures:

```python
class Group(BaseModel):
    group_name: str
    members: list[Person]  # Nested list of Person objects
    
# Cohere handles nested validation automatically
```

Sources: [tests/llm/test_new_client.py:283-316]()

## AWS Bedrock and Other Providers

### AWS Bedrock

AWS Bedrock provides access to multiple model providers through a unified API.

**Diagram: Bedrock Client Configuration**

```mermaid
graph TD
    A["from_provider('bedrock/model-id')"] --> B["Extract AWS config"]
    B --> C{AWS credentials?}
    C -->|env vars| D["AWS_ACCESS_KEY_ID<br/>AWS_SECRET_ACCESS_KEY"]
    C -->|kwargs| E["aws_access_key_id<br/>aws_secret_access_key"]
    
    D --> F["boto3.client('bedrock-runtime')"]
    E --> F
    
    F --> G{Model type?}
    G -->|anthropic/claude| H["mode=BEDROCK_TOOLS"]
    G -->|other| I["mode=BEDROCK_JSON"]
    
    H --> J["from_bedrock()"]
    I --> J
    J --> K["Return Instructor client"]
```

Sources: [instructor/auto_client.py:647-721]()

Configuration:

```python
import instructor
import os

# Using environment variables
os.environ["AWS_ACCESS_KEY_ID"] = "your-key"
os.environ["AWS_SECRET_ACCESS_KEY"] = "your-secret"
os.environ["AWS_DEFAULT_REGION"] = "us-east-1"

client = instructor.from_provider("bedrock/anthropic.claude-3-haiku")

# With explicit credentials
client = instructor.from_provider(
    "bedrock/anthropic.claude-3-5-sonnet",
    aws_access_key_id="your-key",
    aws_secret_access_key="your-secret",
    region="us-west-2"
)
```

Sources: [instructor/auto_client.py:647-721]()

Bedrock supports two modes:

- `BEDROCK_TOOLS` - For Claude models with tool support
- `BEDROCK_JSON` - For other models using JSON

Sources: [instructor/providers/bedrock/client.py:51-63]()

### Mistral

Mistral provides cloud-hosted models with function calling:

```python
import instructor
from mistralai import Mistral

# Using from_provider
client = instructor.from_provider(
    "mistral/mistral-large-latest",
    api_key="your-mistral-key"
)

# Using from_mistral
mistral_client = Mistral(api_key="your-key")
client = instructor.from_mistral(mistral_client, model="mistral-large-latest")
```

Sources: [instructor/auto_client.py:459-501]()

### Writer

Writer provides enterprise AI models:

```python
import instructor
from writerai import Writer

# Using from_provider
client = instructor.from_provider("writer/palmyra-x5")

# Using from_writer
writer_client = Writer(api_key="your-key")
client = instructor.from_writer(writer_client, model="palmyra-x5")
```

Sources: [instructor/auto_client.py:614-645]()

### Cerebras

Cerebras provides fast inference:

```python
import instructor
from cerebras.cloud.sdk import Cerebras

client = instructor.from_provider("cerebras/llama-4-scout-17b-16e-instruct")

# Or with async
async_client = instructor.from_provider(
    "cerebras/llama-4-scout-17b-16e-instruct",
    async_client=True
)
```

Sources: [instructor/auto_client.py:723-754]()

### Fireworks

Fireworks provides fast inference for open models:

```python
import instructor

client = instructor.from_provider(
    "fireworks/accounts/fireworks/models/llama4-maverick-instruct-basic"
)
```

Sources: [instructor/auto_client.py:756-787]()

### xAI

xAI requires the xai-sdk package:

```python
import instructor
from xai_sdk import Client

# Using from_provider
client = instructor.from_provider("xai/grok-2")

# Using from_xai
xai_client = Client(api_key="your-key")
client = instructor.from_xai(
    xai_client,
    mode=instructor.Mode.XAI_JSON,
    model="grok-2"
)
```

Sources: [instructor/auto_client.py:1031-1060]()

### LiteLLM

LiteLLM provides a proxy for 100+ models:

```python
import instructor

# LiteLLM can proxy any model
client = instructor.from_provider("litellm/gpt-4")
```

Sources: [instructor/auto_client.py:1062-1096]()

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

