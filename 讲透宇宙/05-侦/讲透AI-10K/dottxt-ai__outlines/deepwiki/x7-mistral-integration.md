<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · extra page Mistral Integration · fetched 2026-11-19 -->

# Mistral Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/mistral.md](docs/features/models/mistral.md)
- [outlines/models/mistral.py](outlines/models/mistral.py)
- [tests/models/test_mistral.py](tests/models/test_mistral.py)
- [tests/models/test_mistral_type_adapter.py](tests/models/test_mistral_type_adapter.py)

</details>



This page documents the Mistral API integration within Outlines. The integration provides access to Mistral's language models through their official Python SDK, supporting both synchronous and asynchronous generation, vision inputs, and JSON schema-based structured generation. For other API-based model integrations, see [OpenAI Integration](#2.1.1), [Gemini Integration](#2.1.2), and [Anthropic Integration](#2.1.3). For local model inference with full constraint support, see [Local Model Backends](#2.2).

## Architecture Overview

The Mistral integration follows the standard black-box model pattern used by all API-based integrations in Outlines. It wraps the `mistralai.Mistral` client and uses the `MistralTypeAdapter` to convert Outlines input/output types into Mistral API parameters.

### Component Structure

```mermaid
graph TB
    subgraph "User Code"
        User["User"]
    end
    
    subgraph "Outlines Wrapper Layer"
        FromMistral["from_mistral()"]
        SyncModel["Mistral"]
        AsyncModel["AsyncMistral"]
        TypeAdapter["MistralTypeAdapter"]
    end
    
    subgraph "SDK Layer"
        MistralClient["mistralai.Mistral"]
        ChatAPI["client.chat"]
    end
    
    subgraph "API Methods"
        Complete["complete()"]
        CompleteAsync["complete_async()"]
        Stream["stream()"]
        StreamAsync["stream_async()"]
    end
    
    User --> FromMistral
    FromMistral --> SyncModel
    FromMistral --> AsyncModel
    
    SyncModel --> TypeAdapter
    AsyncModel --> TypeAdapter
    
    SyncModel --> MistralClient
    AsyncModel --> MistralClient
    
    MistralClient --> ChatAPI
    ChatAPI --> Complete
    ChatAPI --> CompleteAsync
    ChatAPI --> Stream
    ChatAPI --> StreamAsync
```

**Sources:** [outlines/models/mistral.py:1-588]()

### Type Adapter Pattern

```mermaid
graph LR
    subgraph "Input Types"
        StrInput["str"]
        ListInput["list[str, Image, ...]"]
        ChatInput["Chat"]
    end
    
    subgraph "MistralTypeAdapter"
        FormatInput["format_input()"]
        FormatOutput["format_output_type()"]
    end
    
    subgraph "Output Types"
        NoType["None"]
        DictType["dict"]
        PydanticType["Pydantic Model"]
        DataclassType["dataclass"]
        TypedDictType["TypedDict"]
        JsonSchemaType["JsonSchema"]
        RegexType["Regex (unsupported)"]
        CFGType["CFG (unsupported)"]
    end
    
    subgraph "Mistral API Format"
        Messages["messages: list[UserMessage|AssistantMessage|SystemMessage]"]
        ResponseFormat["response_format: dict"]
    end
    
    StrInput --> FormatInput
    ListInput --> FormatInput
    ChatInput --> FormatInput
    FormatInput --> Messages
    
    NoType --> FormatOutput
    DictType --> FormatOutput
    PydanticType --> FormatOutput
    DataclassType --> FormatOutput
    TypedDictType --> FormatOutput
    JsonSchemaType --> FormatOutput
    RegexType --> FormatOutput
    CFGType --> FormatOutput
    FormatOutput --> ResponseFormat
```

**Sources:** [outlines/models/mistral.py:35-271](), [tests/models/test_mistral_type_adapter.py:1-217]()

## Core Classes

### Mistral (Synchronous)

The `Mistral` class is the primary synchronous wrapper around the `mistralai.Mistral` client. It implements the `Model` base class and provides text generation capabilities.

| Method | Description | Returns |
|--------|-------------|---------|
| `generate()` | Generate a single response | `str` or `list[str]` |
| `generate_stream()` | Generate a streaming response | `Iterator[str]` |
| `generate_batch()` | Batch generation (unsupported) | Raises `NotImplementedError` |

**Key attributes:**
- `client`: The underlying `mistralai.Mistral` instance [outlines/models/mistral.py:282]()
- `model_name`: Optional model name to use for all calls [outlines/models/mistral.py:283]()
- `type_adapter`: `MistralTypeAdapter` instance for input/output conversion [outlines/models/mistral.py:284]()

**Sources:** [outlines/models/mistral.py:273-409]()

### AsyncMistral (Asynchronous)

The `AsyncMistral` class provides the same functionality as `Mistral` but with async/await support. It implements the `AsyncModel` base class.

| Method | Description | Returns |
|--------|-------------|---------|
| `generate()` | Generate a single response asynchronously | `str` or `list[str]` |
| `generate_stream()` | Generate a streaming response asynchronously | `AsyncIterator[str]` |
| `generate_batch()` | Batch generation (unsupported) | Raises `NotImplementedError` |

**Sources:** [outlines/models/mistral.py:411-550]()

### MistralTypeAdapter

The `MistralTypeAdapter` class handles all type conversions between Outlines types and Mistral API formats. It uses single-dispatch methods to handle different input types.

**Input Formatting Methods:**
- `format_input(str)` → `list[UserMessage]` [outlines/models/mistral.py:63-80]()
- `format_input(list)` → `list[UserMessage]` with multimodal content [outlines/models/mistral.py:82-100]()
- `format_input(Chat)` → `list[UserMessage|AssistantMessage|SystemMessage]` [outlines/models/mistral.py:102-135]()

**Output Formatting Method:**
- `format_output_type()` → `dict` containing `response_format` [outlines/models/mistral.py:189-240]()

**Sources:** [outlines/models/mistral.py:35-271]()

## Input Handling

### Text Input

Simple string prompts are converted to a single `UserMessage`:

```python
# User code
model("What is the capital of France?")

# Internal conversion
[UserMessage(content="What is the capital of France?")]
```

**Sources:** [outlines/models/mistral.py:63-80](), [tests/models/test_mistral_type_adapter.py:59-64]()

### Multimodal Input (Vision)

Lists containing text and `Image` objects are converted to multimodal message content:

```mermaid
graph LR
    ListInput["['Text prompt', Image(pil_image)]"]
    Content["UserMessage.content"]
    TextPart["{'type': 'text', 'text': '...'}"]
    ImagePart["{'type': 'image_url', 'image_url': {'url': 'data:...'}}"]
    
    ListInput --> Content
    Content --> TextPart
    Content --> ImagePart
```

**Implementation details:**
- First element must be a string [outlines/models/mistral.py:160-163]()
- Subsequent elements must be `Image` objects [outlines/models/mistral.py:169-180]()
- Images are converted to data URLs with base64 encoding [outlines/models/mistral.py:171-174]()

**Sources:** [outlines/models/mistral.py:137-187](), [tests/models/test_mistral_type_adapter.py:67-76]()

### Chat Input

The `Chat` input type is converted to a sequence of Mistral message objects:

| Outlines Role | Mistral Message Class |
|---------------|----------------------|
| `"system"` | `SystemMessage` |
| `"user"` | `UserMessage` |
| `"assistant"` | `AssistantMessage` |

Message content can be either plain text or multimodal (for user messages).

**Sources:** [outlines/models/mistral.py:102-135](), [tests/models/test_mistral_type_adapter.py:79-95]()

## Output Type Support

### Supported Output Types

The Mistral integration supports JSON schema-based structured generation through the following input types:

```mermaid
graph TB
    subgraph "Python Types"
        Pydantic["Pydantic BaseModel"]
        Dataclass["dataclass"]
        TypedDict["TypedDict"]
        GensonBuilder["SchemaBuilder"]
    end
    
    subgraph "Outlines Types"
        JsonSchemaStr["JsonSchema(str)"]
        DictType["dict"]
    end
    
    subgraph "Conversion Process"
        ExtractSchema["Extract JSON Schema"]
        SetAdditional["set_additional_properties_false_json_schema()"]
    end
    
    subgraph "Mistral API Format"
        ResponseFormat["response_format = {'type': 'json_schema', 'json_schema': {...}}"]
        JsonMode["response_format = {'type': 'json_object'}"]
    end
    
    Pydantic --> ExtractSchema
    Dataclass --> ExtractSchema
    TypedDict --> ExtractSchema
    GensonBuilder --> ExtractSchema
    JsonSchemaStr --> ExtractSchema
    
    ExtractSchema --> SetAdditional
    SetAdditional --> ResponseFormat
    
    DictType --> JsonMode
```

**Key transformations:**

1. **Pydantic Models**: `model.model_json_schema()` [outlines/models/mistral.py:207-209]()
2. **Dataclasses**: `TypeAdapter(output_type).json_schema()` [outlines/models/mistral.py:210-212]()
3. **TypedDict**: `TypeAdapter(output_type).json_schema()` [outlines/models/mistral.py:213-215]()
4. **SchemaBuilder**: `json.loads(output_type.to_json())` [outlines/models/mistral.py:216-218]()
5. **JsonSchema**: `json.loads(output_type.schema)` [outlines/models/mistral.py:219-221]()

All schemas are processed to set `additionalProperties: false` using `set_additional_properties_false_json_schema` [outlines/models/mistral.py:261]().

**Sources:** [outlines/models/mistral.py:189-270](), [tests/models/test_mistral_type_adapter.py:131-200]()

### JSON Mode

When the output type is `dict`, Mistral's JSON mode is used, which guarantees valid JSON output without enforcing a specific schema:

```python
# Returns: {"type": "json_object"}
adapter.format_output_type(dict)
```

**Sources:** [outlines/models/mistral.py:223-224](), [tests/models/test_mistral_type_adapter.py:136-138]()

### Unsupported Output Types

The following constraint types are not supported by the Mistral API:

| Type | Error Message |
|------|---------------|
| `Regex` | "Regex-based structured outputs are not available with Mistral." |
| `CFG` | "CFG-based structured outputs are not available with Mistral." |
| Other types | "The type {name} is not available with Mistral." |

**Sources:** [outlines/models/mistral.py:227-240](), [tests/models/test_mistral_type_adapter.py:202-216]()

## Generation Methods

### Synchronous Generation

The `generate()` method handles single-shot generation:

```mermaid
sequenceDiagram
    participant User
    participant Mistral
    participant TypeAdapter
    participant MistralClient
    participant API as "Mistral API"
    
    User->>Mistral: generate(model_input, output_type, **kwargs)
    Mistral->>TypeAdapter: format_input(model_input)
    TypeAdapter-->>Mistral: messages
    Mistral->>TypeAdapter: format_output_type(output_type)
    TypeAdapter-->>Mistral: response_format
    Mistral->>MistralClient: chat.complete(messages, response_format, **kwargs)
    MistralClient->>API: HTTP POST
    API-->>MistralClient: ChatCompletionResponse
    MistralClient-->>Mistral: result
    Mistral->>Mistral: Extract content from choices
    Mistral-->>User: str or list[str]
```

**Parameters:**
- `model_input`: `str`, `list`, or `Chat` object [outlines/models/mistral.py:297]()
- `output_type`: Optional type specification (Pydantic, JsonSchema, etc.) [outlines/models/mistral.py:298]()
- `**inference_kwargs`: Passed to `client.chat.complete()` (e.g., `max_tokens`, `temperature`, `n`) [outlines/models/mistral.py:299]()

**Return behavior:**
- Single response: Returns `str` (the content of the first choice) [outlines/models/mistral.py:341-343]()
- Multiple responses (when `n > 1`): Returns `list[str]` [outlines/models/mistral.py:345-346]()

**Error handling:**
- Schema errors: Raises `TypeError` with suggestion to use local models [outlines/models/mistral.py:333-337]()
- API errors: Raises `RuntimeError` [outlines/models/mistral.py:339]()

**Sources:** [outlines/models/mistral.py:297-346](), [tests/models/test_mistral.py:113-135]()

### Asynchronous Generation

The `generate()` method on `AsyncMistral` provides the same functionality with async/await:

```python
result = await async_model("prompt", OutputType)
```

Uses `client.chat.complete_async()` with `stream=False` parameter [outlines/models/mistral.py:465]().

**Sources:** [outlines/models/mistral.py:435-485](), [tests/models/test_mistral.py:247-272]()

### Streaming

Both synchronous and asynchronous models support streaming responses:

**Synchronous streaming:**
```python
for chunk in model.stream("prompt"):
    print(chunk, end="")
```

**Asynchronous streaming:**
```python
async for chunk in async_model.stream("prompt"):
    print(chunk, end="")
```

**Implementation details:**
- Synchronous: Uses `client.chat.stream()` [outlines/models/mistral.py:388]()
- Asynchronous: Uses `client.chat.stream_async()` [outlines/models/mistral.py:527]()
- Extracts content from `chunk.data.choices[0].delta.content` [outlines/models/mistral.py:402-408]()

**Sources:** [outlines/models/mistral.py:358-409](), [outlines/models/mistral.py:497-549](), [tests/models/test_mistral.py:196-201](), [tests/models/test_mistral.py:339-347]()

## Factory Function

The `from_mistral()` function creates `Mistral` or `AsyncMistral` instances:

```mermaid
graph LR
    Client["mistralai.Mistral client"]
    Factory["from_mistral(client, model_name, async_client)"]
    SyncModel["Mistral instance"]
    AsyncModel["AsyncMistral instance"]
    
    Client --> Factory
    Factory -->|async_client=False| SyncModel
    Factory -->|async_client=True| AsyncModel
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `client` | `mistralai.Mistral` | Yes | The Mistral SDK client instance |
| `model_name` | `str` | No | Default model name for all generations |
| `async_client` | `bool` | No | If `True`, returns `AsyncMistral`; otherwise `Mistral` |

**Validation:**
- Ensures `client` is an instance of `mistralai.Mistral` [outlines/models/mistral.py:578-582]()

**Sources:** [outlines/models/mistral.py:552-588](), [tests/models/test_mistral.py:79-93](), [tests/models/test_mistral.py:210-224]()

## Error Handling

### Schema Compatibility Errors

When Mistral rejects a JSON schema, the integration raises a helpful `TypeError`:

```python
try:
    result = model("prompt", ComplexType)
except TypeError as e:
    # Message: "Mistral does not support your schema: {error}. 
    #          Try a local model or dottxt instead."
```

**Detection logic:** Checks if "schema" or "json_schema" appears in error message (case-insensitive) [outlines/models/mistral.py:333-337](), [outlines/models/mistral.py:394-398](), [outlines/models/mistral.py:472-476](), [outlines/models/mistral.py:533-537]()

**Sources:** [outlines/models/mistral.py:326-339](), [tests/models/test_mistral.py:165-171]()

### API Errors

Generic API errors are wrapped in `RuntimeError`:

```python
raise RuntimeError(f"Mistral API error: {e}") from e
```

**Sources:** [outlines/models/mistral.py:339](), [outlines/models/mistral.py:400](), [outlines/models/mistral.py:478](), [outlines/models/mistral.py:539]()

### Input Validation Errors

The type adapter raises validation errors for invalid inputs:

| Error Condition | Exception Type | Message |
|----------------|----------------|---------|
| Invalid input type | `TypeError` | "The input type {type} is not available with Mistral." |
| Empty list input | `ValueError` | "Content list cannot be empty." |
| List not starting with string | `ValueError` | "The first item in the list should be a string." |
| Invalid list item type | `ValueError` | "Expected Image objects after the first string." |
| Invalid content type | `TypeError` | "Invalid content type: {type}." |
| Invalid chat role | `ValueError` | "Unsupported role: {role}" |

**Sources:** [outlines/models/mistral.py:58-61](), [outlines/models/mistral.py:158-187](), [tests/models/test_mistral_type_adapter.py:98-128]()

## Model Name Handling

The integration supports two patterns for specifying model names:

### Pattern 1: Model Name at Initialization

```python
model = outlines.from_mistral(client, "mistral-large-latest")
result = model("prompt")  # Uses mistral-large-latest
```

**Sources:** [outlines/models/mistral.py:282-294]()

### Pattern 2: Model Name at Call Time

```python
model = outlines.from_mistral(client)  # No model name
result = model("prompt", model="mistral-small-latest")  # Specify per call
```

**Logic:** If `model_name` is set on the instance and not in `inference_kwargs`, it's added automatically [outlines/models/mistral.py:323-324](), [outlines/models/mistral.py:384-385](), [outlines/models/mistral.py:461-462](), [outlines/models/mistral.py:523-524]()

**Sources:** [tests/models/test_mistral.py:120-125](), [tests/models/test_mistral.py:255-261]()

## Limitations

### Batch Generation

The Mistral SDK does not support batch inference. Calling `generate_batch()` raises:

```python
NotImplementedError("The `mistralai` library does not support batch inference.")
```

**Sources:** [outlines/models/mistral.py:348-356](), [outlines/models/mistral.py:487-495](), [tests/models/test_mistral.py:203-207]()

### Constraint Types

Only JSON schema-based constraints are supported. Attempts to use `Regex` or `CFG` types raise `TypeError` [outlines/models/mistral.py:227-235]().

**Sources:** [outlines/models/mistral.py:227-235](), [tests/models/test_mistral_type_adapter.py:202-214]()

### Schema Restrictions

Mistral has limitations on JSON schema complexity. For example, schemas with certain `pattern` fields in Pydantic models may be rejected [tests/models/test_mistral.py:165-171](). The integration automatically sets `additionalProperties: false` which is required by Mistral's strict mode [outlines/models/mistral.py:261]().

**Sources:** [outlines/models/mistral.py:261](), [tests/models/test_mistral.py:165-171]()

## Testing

### Test Structure

The test suite is split into two files:

1. **Type Adapter Tests** [tests/models/test_mistral_type_adapter.py:1-217]()
   - Tests input formatting for all supported types
   - Tests output type formatting
   - Tests error conditions
   - No API calls required

2. **Integration Tests** [tests/models/test_mistral.py:1-355]()
   - Tests actual API calls (marked with `@pytest.mark.api_call`)
   - Tests sync and async models
   - Tests vision and chat features
   - Tests structured generation

**Sources:** [tests/models/test_mistral_type_adapter.py:1-217](), [tests/models/test_mistral.py:1-355]()

---

