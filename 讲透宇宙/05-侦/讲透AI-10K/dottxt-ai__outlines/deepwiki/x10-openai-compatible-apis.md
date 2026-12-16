<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · extra page OpenAI-Compatible APIs · fetched 2026-11-19 -->

# OpenAI-Compatible APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/anthropic.md](docs/features/models/anthropic.md)
- [docs/features/models/dottxt.md](docs/features/models/dottxt.md)
- [docs/features/models/gemini.md](docs/features/models/gemini.md)
- [docs/features/models/ollama.md](docs/features/models/ollama.md)
- [docs/features/models/openai.md](docs/features/models/openai.md)
- [docs/features/models/openai_compatible.md](docs/features/models/openai_compatible.md)
- [outlines/models/__init__.py](outlines/models/__init__.py)
- [outlines/models/openai.py](outlines/models/openai.py)
- [tests/models/test_openai.py](tests/models/test_openai.py)

</details>



Outlines provides a generic integration pattern for any inference provider that implements an OpenAI-compatible REST API. This allows users to leverage a wide variety of backends—including hosted services like Groq and Together AI, or local servers like LocalAI—while using the standardized Outlines interface.

## Overview

OpenAI-compatible APIs implement the same endpoints and data structures as the official OpenAI API. In Outlines, these are handled by the `OpenAI` and `AsyncOpenAI` classes [outlines/models/openai.py:209-215](). By providing a custom `base_url` to the underlying `openai` client, Outlines can route its structured generation requests to any compatible provider [docs/features/models/openai_compatible.md:13-29]().

### Supported Providers
The following providers are commonly used with this pattern:
*   **Hosted Services**: Groq, Together AI, Anyscale, Fireworks AI, Perplexity.
*   **Local Servers**: LocalAI, vLLM (server mode), SGLang (server mode).

## Architecture and Data Flow

The integration relies on the `OpenAITypeAdapter` to translate Outlines' high-level requests into the specific JSON payloads expected by OpenAI-compatible endpoints.

### Request Transformation
When a user calls a model, the `OpenAITypeAdapter` performs the following mapping:
1.  **Input Formatting**: Converts strings, lists (for vision), or `Chat` objects into the standard `messages` array [outlines/models/openai.py:43-91]().
2.  **Output Formatting**: Maps Python types or Pydantic models to the `response_format` parameter.
    *   **JSON Mode**: Triggered when passing `dict` [outlines/models/openai.py:200-206]().
    *   **Structured Outputs**: Triggered by Pydantic models or JSON schemas, using the `json_schema` response format [outlines/models/openai.py:181-198]().

### Data Flow Diagram
This diagram shows how a request moves from the high-level Outlines API through the adapter to the external compatible endpoint.

**Outlines to OpenAI-Compatible API Flow**
```mermaid
graph TD
    User["User Code"] -- "model(prompt, output_type=BaseModel)" --> Gen["Generator"]
    Gen -- "format_input()" --> Adapter["OpenAITypeAdapter"]
    Gen -- "format_output_type()" --> Adapter
    Adapter -- "messages" --> Client["openai.OpenAI Client"]
    Adapter -- "response_format" --> Client
    Client -- "HTTP POST (base_url)" --> Endpoint["Compatible API Endpoint (Groq/Together/etc)"]
    Endpoint -- "JSON Response" --> Client
    Client -- "Choice Content" --> Gen
    Gen -- "Parsed Object/String" --> User
```
Sources: [outlines/models/openai.py:33-40](), [outlines/models/openai.py:209-215](), [docs/features/models/openai_compatible.md:13-29]()

## Implementation Detail

The core of the integration is the `from_openai` factory function, which detects whether the provided client is synchronous or asynchronous and returns the appropriate Outlines model wrapper [outlines/models/openai.py:317-347]().

### Code Entity Mapping
The following diagram maps the Natural Language concepts of "Client" and "Model" to the specific classes and functions in the codebase.

**Code Entity Space Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Sync["Synchronous Client"]
        Async["Asynchronous Client"]
        Adapter["Type Translation"]
    end

    subgraph "Code Entity Space"
        direction TB
        Sync --> f_op["from_openai()"]
        Async --> f_op
        f_op --> C_Sync["class OpenAI"]
        f_op --> C_Async["class AsyncOpenAI"]
        C_Sync --> C_Adapt["class OpenAITypeAdapter"]
        C_Async --> C_Adapt
    end
```
Sources: [outlines/models/openai.py:33](), [outlines/models/openai.py:209](), [outlines/models/openai.py:265](), [outlines/models/openai.py:317]()

### Key Classes and Methods

| Class/Function | Role | File |
| :--- | :--- | :--- |
| `OpenAITypeAdapter` | Translates Outlines types to OpenAI API parameters (`messages`, `response_format`). | [outlines/models/openai.py:33]() |
| `OpenAI` | Synchronous model wrapper that calls `client.chat.completions.create`. | [outlines/models/openai.py:209]() |
| `AsyncOpenAI` | Asynchronous model wrapper for non-blocking API calls. | [outlines/models/openai.py:265]() |
| `from_openai` | Factory function to instantiate the correct model class from a client. | [outlines/models/openai.py:317]() |

## Usage Pattern

To use an OpenAI-compatible API, you must initialize the standard `openai` client with a custom `base_url`.

```python
import openai
import outlines

# 1. Initialize the OpenAI client with the provider's endpoint
client = openai.OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key="gsk_..."
)

# 2. Wrap the client using Outlines
model = outlines.from_openai(client, "llama-3.1-70b-versatile")

# 3. Use structured generation as usual
from pydantic import BaseModel

class UserInfo(BaseModel):
    name: str
    age: int

result = model("Extract user info: John is 30", output_type=UserInfo)
```
Sources: [docs/features/models/openai_compatible.md:52-64](), [outlines/models/openai.py:317-347]()

## Constraints and Limitations

Because these are "Black Box" models (the logits are not accessible), Outlines relies on the provider's native support for JSON schemas [outlines/models/__init__.py:33-45]().

1.  **Unsupported Constraints**: Regex-based and CFG-based (Context-Free Grammar) structured outputs are not supported because the OpenAI API does not expose the necessary logit-level control [outlines/models/openai.py:154-164]().
2.  **Schema Strictness**: Outlines automatically sets `additionalProperties: False` and `strict: True` in the JSON schema to satisfy OpenAI-compatible requirements for structured outputs [outlines/models/openai.py:181-198]().
3.  **Provider Parameters**: Some providers require specific "extra" parameters for guided decoding. These can be passed as keyword arguments in the model call, which are then forwarded to the underlying client [docs/features/models/openai_compatible.md:31-38]().

Sources: [outlines/models/openai.py:154-164](), [outlines/models/openai.py:181-198](), [docs/features/models/openai_compatible.md:31-38]()

---

