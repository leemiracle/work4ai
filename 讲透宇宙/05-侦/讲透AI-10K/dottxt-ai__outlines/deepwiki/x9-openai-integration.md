<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · extra page OpenAI Integration · fetched 2026-11-19 -->

# OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/models/__init__.py](outlines/models/__init__.py)
- [outlines/models/openai.py](outlines/models/openai.py)
- [tests/models/test_dottxt_type_adapter.py](tests/models/test_dottxt_type_adapter.py)
- [tests/models/test_openai.py](tests/models/test_openai.py)
- [tests/models/test_openai_type_adapter.py](tests/models/test_openai_type_adapter.py)

</details>



## Purpose and Scope

This document describes the OpenAI API integration in the `outlines` library. The integration provides a thin wrapper around the `openai` Python client to support structured generation using OpenAI's native JSON schema feature. The wrapper follows outlines' adapter pattern to provide a consistent interface while delegating constraint enforcement to OpenAI's API.

For information about other API-based models, see [API-Based Models](#2.1). For local model integrations with direct logits control, see [Local Model Backends](#2.2). For server-side structured generation with OpenAI compatibility, see [Inference Server Integrations](#2.3).

**Sources:** [outlines/models/openai.py:1-549]()

---

## Architecture Overview

The OpenAI integration consists of three main components that follow the type adapter pattern used throughout outlines:

```mermaid
graph TB
    subgraph "User Interface"
        User["User Code"]
    end
    
    subgraph "Wrapper Classes"
        OpenAI["OpenAI (outlines.models.openai.OpenAI)"]
        AsyncOpenAI["AsyncOpenAI (outlines.models.openai.AsyncOpenAI)"]
        Factory["from_openai() (outlines.models.openai.from_openai)"]
    end
    
    subgraph "Type Adapter"
        TypeAdapter["OpenAITypeAdapter (outlines.models.openai.OpenAITypeAdapter)"]
        FormatInput["format_input()"]
        FormatOutput["format_output_type()"]
    end
    
    subgraph "OpenAI Clients"
        OpenAIClient["openai.OpenAI"]
        AsyncOpenAIClient["openai.AsyncOpenAI"]
        AzureClient["openai.AzureOpenAI"]
        AsyncAzureClient["openai.AsyncAzureOpenAI"]
    end
    
    subgraph "API Methods"
        ChatCompletions["chat.completions.create()"]
    end
    
    User --> Factory
    Factory --> OpenAI
    Factory --> AsyncOpenAI
    
    OpenAI --> TypeAdapter
    AsyncOpenAI --> TypeAdapter
    
    TypeAdapter --> FormatInput
    TypeAdapter --> FormatOutput
    
    OpenAI --> OpenAIClient
    OpenAI --> AzureClient
    AsyncOpenAI --> AsyncOpenAIClient
    AsyncOpenAI --> AsyncAzureClient
    
    OpenAIClient --> ChatCompletions
    AsyncOpenAIClient --> ChatCompletions
    AzureClient --> ChatCompletions
    AsyncAzureClient --> ChatCompletions
```

**Diagram: OpenAI Integration Component Architecture**

The architecture separates concerns into:
- **Wrapper classes** (`OpenAI`, `AsyncOpenAI`) manage client instances and orchestrate generation [outlines/models/openai.py:209-509]().
- **Type adapter** (`OpenAITypeAdapter`) transforms outlines types into OpenAI API parameters [outlines/models/openai.py:33-207]().
- **Factory function** (`from_openai()`) provides convenient client initialization [outlines/models/openai.py:512-548]().

**Sources:** [outlines/models/openai.py:33-549](), [outlines/models/__init__.py:20]()

---

## OpenAITypeAdapter

The `OpenAITypeAdapter` class implements the `ModelTypeAdapter` protocol to convert outlines' input and output types into OpenAI-specific API parameters.

```mermaid
graph LR
    subgraph "Input Types (outlines.inputs)"
        StrInput["str"]
        ListInput["list (multimodal)"]
        ChatInput["Chat"]
    end
    
    subgraph "OpenAITypeAdapter Methods"
        FormatInput["format_input()"]
        FormatStrInput["format_str_model_input()"]
        FormatListInput["format_list_model_input()"]
        FormatChatInput["format_chat_model_input()"]
        CreateMessage["_create_message()"]
        CreateImgContent["_create_img_content()"]
    end
    
    subgraph "Output Types (outlines.types)"
        NoneOutput["None"]
        DictOutput["dict"]
        JsonSchemaOutput["JsonSchema"]
        RegexOutput["Regex (unsupported)"]
        CFGOutput["CFG (unsupported)"]
    end
    
    subgraph "OpenAITypeAdapter Output Methods"
        FormatOutputType["format_output_type()"]
        FormatJsonOutput["format_json_output_type()"]
        FormatJsonMode["format_json_mode_type()"]
    end
    
    subgraph "API Parameters"
        Messages["messages: list[dict]"]
        ResponseFormat["response_format: dict"]
    end
    
    StrInput --> FormatInput
    ListInput --> FormatInput
    ChatInput --> FormatInput
    
    FormatInput --> FormatStrInput
    FormatInput --> FormatListInput
    FormatInput --> FormatChatInput
    
    FormatStrInput --> CreateMessage
    FormatListInput --> CreateMessage
    FormatChatInput --> CreateMessage
    CreateMessage --> CreateImgContent
    
    CreateMessage --> Messages
    
    NoneOutput --> FormatOutputType
    DictOutput --> FormatOutputType
    JsonSchemaOutput --> FormatOutputType
    RegexOutput --> FormatOutputType
    CFGOutput --> FormatOutputType
    
    FormatOutputType --> FormatJsonOutput
    FormatOutputType --> FormatJsonMode
    
    FormatJsonOutput --> ResponseFormat
    FormatJsonMode --> ResponseFormat
```

**Diagram: OpenAITypeAdapter Data Flow**

### Input Formatting

The adapter uses single-dispatch methods to handle different input types [outlines/models/openai.py:42-91]():

| Input Type | Method | Output Format |
|------------|--------|---------------|
| `str` | `format_str_model_input()` | `[{"role": "user", "content": str}]` |
| `list` | `format_list_model_input()` | `[{"role": "user", "content": [text, images...]}]` |
| `Chat` | `format_chat_model_input()` | List of message dicts with roles and content |

**Sources:** [outlines/models/openai.py:42-127]()

### Output Type Formatting

The adapter converts outlines constraint types into OpenAI's `response_format` parameter [outlines/models/openai.py:138-207]():

| Output Type | OpenAI Format | Notes |
|-------------|---------------|-------|
| `None` | Empty dict `{}` | No constraints |
| `dict` | `{"response_format": {"type": "json_object"}}` | JSON mode |
| `JsonSchema` | `{"response_format": {"type": "json_schema", "json_schema": {...}}}` | Structured outputs |
| `Regex` | Raises `TypeError` | Not supported by OpenAI |
| `CFG` | Raises `TypeError` | Not supported by OpenAI |

**Sources:** [outlines/models/openai.py:138-207]()

---

## Synchronous Client: OpenAI

The `OpenAI` class wraps `openai.OpenAI` and `openai.AzureOpenAI` clients to provide synchronous generation [outlines/models/openai.py:209-359]().

### Key Methods

#### `generate()`

Performs synchronous text generation with optional structured output [outlines/models/openai.py:238-296]():

```python
def generate(
    self,
    model_input: Union[Chat, list, str],
    output_type: Optional[Union[type[BaseModel], str]] = None,
    **inference_kwargs: Any,
) -> Union[str, list[str]]
```

The method:
1. Formats input using `type_adapter.format_input()` [outlines/models/openai.py:257]()
2. Formats output type using `type_adapter.format_output_type()` [outlines/models/openai.py:258]()
3. Calls `client.chat.completions.create()` [outlines/models/openai.py:265]()
4. Handles errors and refusals [outlines/models/openai.py:277-291]()
5. Returns single string or list of strings (when `n > 1`) [outlines/models/openai.py:293-296]()

**Sources:** [outlines/models/openai.py:238-296]()

#### `generate_stream()`

Streams text generation token by token [outlines/models/openai.py:308-359]():

```python
def generate_stream(
    self,
    model_input: Union[Chat, list, str],
    output_type: Optional[Union[type[BaseModel], str]] = None,
    **inference_kwargs,
) -> Iterator[str]
```

Returns an iterator that yields text chunks as they're generated by the API.

**Sources:** [outlines/models/openai.py:308-359]()

#### `generate_batch()`

Not implemented - raises `NotImplementedError` because the OpenAI library doesn't support batch inference in this context [outlines/models/openai.py:298-306]().

---

## Asynchronous Client: AsyncOpenAI

The `AsyncOpenAI` class provides asynchronous generation using `openai.AsyncOpenAI` and `openai.AsyncAzureOpenAI` clients [outlines/models/openai.py:362-509]().

The `AsyncOpenAI` class mirrors the synchronous `OpenAI` interface but with async/await semantics. All methods are identical except they're declared as `async` and use `await` for API calls [outlines/models/openai.py:413-509]().

**Sources:** [outlines/models/openai.py:362-509]()

---

## Factory Function: from_openai()

The `from_openai()` function provides a convenient way to create model instances from OpenAI clients [outlines/models/openai.py:512-548]():

```python
def from_openai(
    client: Union[
        "OpenAIClient",
        "AsyncOpenAIClient",
        "AzureOpenAIClient",
        "AsyncAzureOpenAIClient",
    ],
    model_name: Optional[str] = None,
) -> Union[OpenAI, AsyncOpenAI]
```

The function automatically detects the client type and returns the appropriate wrapper [outlines/models/openai.py:539-548]():

| Client Type | Return Type |
|-------------|-------------|
| `openai.OpenAI` | `OpenAI` |
| `openai.AsyncOpenAI` | `AsyncOpenAI` |
| `openai.AzureOpenAI` | `OpenAI` |
| `openai.AsyncAzureOpenAI` | `AsyncOpenAI` |

**Sources:** [outlines/models/openai.py:512-548]()

---

## Vision and Multimodal Support

The OpenAI integration supports vision inputs by converting outlines' `Image` objects into OpenAI's multimodal message format [outlines/models/openai.py:102-136]().

Images are encoded as base64 data URLs in the format [outlines/models/openai.py:134]():
```
data:{image_format};base64,{image_str}
```

**Sources:** [outlines/models/openai.py:93-136]()

---

## JSON Schema Support

The OpenAI integration supports structured outputs through JSON schemas with specific requirements:

### Schema Conversion

OpenAI requires `additionalProperties: false` on all objects in the schema. The adapter automatically adds this using `set_additional_properties_false_json_schema()` [outlines/models/openai.py:187]():

```mermaid
graph LR
    subgraph "Input Schema"
        UserSchema["User-provided JsonSchema"]
    end
    
    subgraph "Processing"
        Convert["JsonSchema.convert_to()"]
        AddlProps["set_additional_properties_false_json_schema()"]
    end
    
    subgraph "OpenAI Format"
        ResponseFormat["response_format"]
        JsonSchemaType["type: 'json_schema'"]
        JsonSchemaObj["json_schema: {...}"]
        Name["name: 'default'"]
        Strict["strict: True"]
        Schema["schema: {...}"]
    end
    
    UserSchema --> Convert
    Convert --> AddlProps
    AddlProps --> ResponseFormat
    
    ResponseFormat --> JsonSchemaType
    ResponseFormat --> JsonSchemaObj
    JsonSchemaObj --> Name
    JsonSchemaObj --> Strict
    JsonSchemaObj --> Schema
```

**Diagram: JSON Schema Formatting Pipeline**

### JSON Mode vs Structured Outputs

| Mode | Trigger | OpenAI Format | Validation |
|------|---------|---------------|------------|
| JSON Mode | `is_native_dict(output_type)` | `{"response_format": {"type": "json_object"}}` | None - free-form JSON [outlines/models/openai.py:206]() |
| Structured Outputs | `JsonSchema.is_json_schema(output_type)` | `{"response_format": {"type": "json_schema", ...}}` | Strict schema validation [outlines/models/openai.py:190-198]() |

**Sources:** [outlines/models/openai.py:138-210](), [outlines/models/utils.py:18]()

---

## Error Handling

The OpenAI integration implements comprehensive error handling for API limitations and failures:

### Common Error Scenarios

| Error Condition | Exception Type | Error Message |
|----------------|----------------|---------------|
| Regex output type | `TypeError` | "Neither regex-based structured outputs...available with OpenAI" [outlines/models/openai.py:155]() |
| CFG output type | `TypeError` | "CFG-based structured outputs are not available with OpenAI" [outlines/models/openai.py:161]() |
| Invalid schema | `TypeError` | "OpenAI does not support your schema: {details}" [outlines/models/openai.py:280]() |
| Model refusal | `ValueError` | "OpenAI refused to answer the request: {refusal}" [outlines/models/openai.py:288]() |
| Wrong input type | `TypeError` | "The input type ... is not available with OpenAI" [outlines/models/openai.py:57]() |
| Unsupported output type | `TypeError` | "The type ... is not available with OpenAI" [outlines/models/openai.py:177]() |

**Sources:** [outlines/models/openai.py:157-182](), [outlines/models/openai.py:277-291](), [outlines/models/openai.py:348-355]()

---

## Azure OpenAI Support

Both `OpenAI` and `AsyncOpenAI` wrappers support Azure OpenAI clients transparently. The wrappers accept Azure clients in their constructors and the `from_openai()` factory function automatically detects the client type [outlines/models/openai.py:512-548]().

**Sources:** [outlines/models/openai.py:220-224](), [outlines/models/openai.py:370-374](), [outlines/models/openai.py:512-548]()

---

## Usage Examples

### Basic Text Generation

```python
from openai import OpenAI as OpenAIClient
from outlines import from_openai

client = OpenAIClient(api_key="...")
model = from_openai(client, "gpt-4o-mini")

# Simple generation
result = model.generate("What is the capital of France?")
```

**Sources:** [tests/models/test_openai.py:68-82](), [tests/models/test_openai.py:111-113]()

### Structured Output with Pydantic

```python
from pydantic import BaseModel

class Response(BaseModel):
    city: str
    country: str

result = model.generate(
    "What is the capital of France?",
    output_type=Response
)
# Returns JSON string: '{"city": "Paris", "country": "France"}'
```

**Sources:** [tests/models/test_openai.py:153-159]()

### Vision/Multimodal Input

```python
from PIL import Image as PILImage
from outlines.inputs import Image

pil_img = PILImage.open("logo.png")
result = model.generate([
    "What does this logo represent?",
    Image(pil_img)
])
```

**Sources:** [tests/models/test_openai.py:135-137]()

---

## Limitations and Constraints

The OpenAI integration has several important limitations:

| Feature | Support | Notes |
|---------|---------|-------|
| JSON Schema | ✅ Full support | Requires `additionalProperties: false` |
| JSON Mode | ✅ Full support | Free-form JSON without schema |
| Regex | ❌ Not supported | Raises `TypeError` [outlines/models/openai.py:155]() |
| CFG/Grammar | ❌ Not supported | Raises `TypeError` [outlines/models/openai.py:161]() |
| Vision/Images | ✅ Full support | Via multimodal messages |
| Streaming | ✅ Full support | Token-by-token generation |
| Batch inference | ❌ Not supported | OpenAI library limitation [outlines/models/openai.py:301]() |

**Sources:** [outlines/models/openai.py:154-180](), [outlines/models/openai.py:298-306]()

---

