<!-- source: DeepWiki mcp.deepwiki.com · repo 567-labs/instructor · page 6 Streaming Responses · fetched 2026-11-19 -->

# Streaming Responses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instructor/dsl/iterable.py](instructor/dsl/iterable.py)
- [instructor/dsl/partial.py](instructor/dsl/partial.py)
- [tests/dsl/test_partial.py](tests/dsl/test_partial.py)

</details>



## Purpose and Scope

This document describes the streaming response capabilities in instructor, which enable real-time processing of LLM outputs as they are generated rather than waiting for complete responses. Streaming is essential for building responsive applications that display results incrementally to users.

Instructor provides two distinct streaming patterns:
- **Partial streaming** - yields incomplete model instances with progressively populated fields
- **Iterable streaming** - yields complete instances of multiple objects extracted from a single response

For information about parallel tool calling (multiple function calls in one request), see [Parallel Tool Calling](#6.3). For provider-specific integration details, see [Provider-Specific Integration](#5).

Sources: [instructor/dsl/partial.py](), [instructor/dsl/iterable.py]()

## Streaming Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        CreatePartial["client.chat.completions.create_partial()<br/>stream=True"]
        CreateIterable["client.chat.completions.create_iterable()<br/>stream=True"]
    end
    
    subgraph "Response Model Types"
        PartialType["Partial[UserModel]<br/>All fields optional"]
        IterableType["Iterable[TaskModel]<br/>Dynamic list wrapper"]
    end
    
    subgraph "Streaming Response Processing"
        StreamResponse["Streaming Response<br/>from LLM Provider"]
        ExtractJSON["extract_json() / extract_json_async()<br/>Mode-specific chunk extraction"]
        
        subgraph "Partial Processing"
            JiterParser["jiter incremental parser<br/>partial_mode='trailing-strings'"]
            MakeOptional["get_partial_model()<br/>All fields → Optional"]
            YieldPartial["Yield partial snapshots<br/>as JSON grows"]
        end
        
        subgraph "Iterable Processing"
            BufferChunks["Buffer JSON chunks<br/>Detect '[' array start"]
            GetObject["get_object()<br/>Extract complete JSON objects"]
            YieldComplete["Yield validated<br/>complete models"]
        end
    end
    
    CreatePartial --> PartialType
    CreateIterable --> IterableType
    
    PartialType --> StreamResponse
    IterableType --> StreamResponse
    
    StreamResponse --> ExtractJSON
    
    ExtractJSON --> JiterParser
    JiterParser --> MakeOptional
    MakeOptional --> YieldPartial
    
    ExtractJSON --> BufferChunks
    BufferChunks --> GetObject
    GetObject --> YieldComplete
```

**Streaming Processing Flow**

The streaming system operates in two stages:

1. **Provider-specific JSON extraction** - The `extract_json()` method [instructor/dsl/partial.py:281-373]() handles differences in streaming response formats across providers (OpenAI tools, Anthropic JSON, Gemini tools, etc.)

2. **Pattern-specific model construction** - Either `Partial` builds incremental models using jiter's partial JSON parsing [instructor/dsl/partial.py:236-261](), or `Iterable` buffers chunks and extracts complete objects [instructor/dsl/iterable.py:83-103]()

Sources: [instructor/dsl/partial.py:159-186](), [instructor/dsl/iterable.py:24-61]()

## Partial Streaming Pattern

### Overview

The `Partial[T]` generic type enables streaming incomplete model instances that progressively populate fields as JSON tokens arrive. This provides real-time feedback to users before the complete response is available.

The key insight is that `Partial[UserModel]` dynamically creates a modified version of `UserModel` where all fields are `Optional` with `None` defaults, allowing validation to succeed even when fields are missing.

Sources: [instructor/dsl/partial.py:466-559]()

### Field Transformation Process

```mermaid
graph LR
    OriginalModel["Original Model<br/>class User:<br/>name: str<br/>age: int<br/>email: str"]
    
    WrappedModel["Wrapped Model<br/>Partial[User]<br/>Schema name: 'PartialUser'<br/>Fields unchanged"]
    
    PartialModel["Partial Model Instance<br/>get_partial_model()<br/>name: Optional[str] = None<br/>age: Optional[int] = None<br/>email: Optional[str] = None"]
    
    OriginalModel -->|"Partial[User]"| WrappedModel
    WrappedModel -->|"Runtime validation"| PartialModel
```

**Two-Stage Transformation**

1. **Schema wrapping** - `Partial[User]` creates a wrapped class with a `PartialUser` schema name but unchanged field definitions [instructor/dsl/partial.py:500-559](). This ensures the JSON schema sent to the LLM reflects the partial naming.

2. **Validation-time transformation** - `get_partial_model()` creates the actual validation model where fields are made optional [instructor/dsl/partial.py:134-156](). This cached model is used to validate each incremental JSON snapshot.

The field transformation logic in `_make_field_optional()` [instructor/dsl/partial.py:96-131]() handles:
- Simple fields → `Optional[field_type]` with `default=None`
- Nested Pydantic models → `Optional[Partial[NestedModel]]` recursively
- Generic types (List, Dict, Union) → Process generic arguments recursively

Sources: [instructor/dsl/partial.py:96-131](), [instructor/dsl/partial.py:134-156]()

### Incremental JSON Parsing

```mermaid
sequenceDiagram
    participant Provider as LLM Provider
    participant Extract as extract_json()
    participant Buffer as Chunk Buffer
    participant Jiter as jiter.from_json()
    participant Validate as Pydantic Validate
    participant User as Application
    
    Provider->>Extract: Chunk: '{"na'
    Extract->>Buffer: Accumulate chunk
    Buffer->>Jiter: Parse '{"na' with partial_mode
    Jiter->>Validate: Incomplete object {}
    Validate->>User: Yield User(name=None, age=None)
    
    Provider->>Extract: Chunk: 'me": "Al'
    Extract->>Buffer: Accumulate '{"name": "Al'
    Buffer->>Jiter: Parse partial JSON
    Jiter->>Validate: Partial object {name: "Al"}
    Validate->>User: Yield User(name="Al", age=None)
    
    Provider->>Extract: Chunk: 'ice", "age": 30}'
    Extract->>Buffer: Accumulate complete JSON
    Buffer->>Jiter: Parse complete JSON
    Jiter->>Validate: Complete object
    Validate->>User: Yield User(name="Alice", age=30)
```

**Jiter Partial Mode**

The system uses the `jiter` library's incremental JSON parser [instructor/dsl/partial.py:58-62]() with `partial_mode="trailing-strings"` (or `"on"` for `PartialLiteralMixin`). This mode tolerates incomplete JSON strings and arrays, allowing validation of partial responses.

The `model_from_chunks()` method [instructor/dsl/partial.py:236-261]() implements a two-chunk buffering strategy to reduce redundant validations while ensuring smooth progress updates.

Sources: [instructor/dsl/partial.py:236-279](), [instructor/dsl/partial.py:58-62]()

### Mode-Specific Extraction

Different LLM providers stream responses in different formats. The `extract_json()` method handles these variations:

| Mode | Provider | Extraction Logic | File Reference |
|------|----------|------------------|----------------|
| `Mode.ANTHROPIC_JSON` | Anthropic Claude | `chunk.delta.text` | [instructor/dsl/partial.py:297-298]() |
| `Mode.ANTHROPIC_TOOLS` | Anthropic Claude | `chunk.delta.partial_json` | [instructor/dsl/partial.py:299-300]() |
| `Mode.TOOLS` / `Mode.TOOLS_STRICT` | OpenAI | `chunk.choices[0].delta.tool_calls[0].function.arguments` | [instructor/dsl/partial.py:360-367]() |
| `Mode.JSON` / `Mode.JSON_SCHEMA` | OpenAI | `chunk.choices[0].delta.content` | [instructor/dsl/partial.py:349-358]() |
| `Mode.GEMINI_TOOLS` | Google Gemini | `chunk.candidates[0].content.parts[0].function_call.args` | [instructor/dsl/partial.py:327-331]() |
| `Mode.VERTEXAI_TOOLS` | Google Vertex AI | `chunk.candidates[0].content.parts[0].function_call.args` | [instructor/dsl/partial.py:303-306]() |
| `Mode.MISTRAL_TOOLS` | Mistral | `chunk.data.choices[0].delta.tool_calls[0].function.arguments` | [instructor/dsl/partial.py:292-295]() |
| `Mode.WRITER_TOOLS` | Writer | Special handling with complete object detection | [instructor/dsl/partial.py:189-234]() |

The async variant `extract_json_async()` provides identical logic for AsyncGenerator types [instructor/dsl/partial.py:375-463]().

Sources: [instructor/dsl/partial.py:281-373](), [instructor/dsl/partial.py:375-463]()

### PartialLiteralMixin

Classes inheriting from `PartialLiteralMixin` [instructor/dsl/partial.py:49-50]() use stricter partial parsing mode (`partial_mode="on"`) which validates literal types more carefully during streaming. This is useful for models with string literal fields where you want to ensure partial strings match expected literal values.

Example usage from tests [tests/dsl/test_partial.py:143-165]():

```python
class Summary(BaseModel, PartialLiteralMixin):
    summary: str = Field(description="A detailed summary")
```

Sources: [instructor/dsl/partial.py:49-50](), [instructor/dsl/partial.py:194-196](), [tests/dsl/test_partial.py:143]()

## Iterable Pattern

### Overview

The `Iterable[T]` pattern extracts multiple complete instances of a model from a single streaming response. Unlike `Partial` which yields incomplete snapshots of a single object, `Iterable` yields complete validated objects one at a time as they become available in the JSON array.

The `IterableModel()` factory function [instructor/dsl/iterable.py:313-403]() dynamically creates a wrapper class that inherits from both `OpenAISchema` and `IterableBase`, with a `tasks: List[T]` field.

Sources: [instructor/dsl/iterable.py:313-403]()

### Buffering and Object Extraction

```mermaid
graph TB
    StreamChunks["Streaming JSON Chunks<br/>'[{\"name\":', '\"Alice\"}', ',{\"name', '\":\"Bob\"}]'"]
    
    DetectStart["Detect '[' array start<br/>started = True"]
    
    BufferLoop["Accumulate chunks<br/>potential_object += chunk"]
    
    GetObject["get_object(potential_object)<br/>Find matching braces<br/>Extract complete JSON object"]
    
    Validate["model_validate_json()<br/>task_type.model_validate_json()"]
    
    YieldModel["Yield validated model instance"]
    
    CheckMore{"More complete<br/>objects in buffer?"}
    
    StreamChunks --> DetectStart
    DetectStart --> BufferLoop
    BufferLoop --> GetObject
    GetObject --> CheckMore
    CheckMore -->|Yes| Validate
    CheckMore -->|No| BufferLoop
    Validate --> YieldModel
    YieldModel --> GetObject
```

**Object Extraction Algorithm**

The `get_object()` method [instructor/dsl/iterable.py:300-310]() implements a brace-matching algorithm:

1. Find the first `{` in the buffer to mark object start
2. Track brace depth (increment on `{`, decrement on `}`)
3. When depth returns to 0, extract the complete object substring
4. Return the object and remaining buffer

The `tasks_from_chunks()` generator [instructor/dsl/iterable.py:83-103]() continuously attempts extraction in a while loop, yielding complete objects as they become available and buffering incomplete data.

Sources: [instructor/dsl/iterable.py:300-310](), [instructor/dsl/iterable.py:83-103]()

### Union Type Handling

For `Iterable[Union[TaskA, TaskB]]`, the `extract_cls_task_type()` method [instructor/dsl/iterable.py:126-145]() attempts validation against each union member sequentially until one succeeds:

```python
if get_origin(cls.task_type) is Union:
    union_members = get_args(cls.task_type)
    for member in union_members:
        try:
            obj = member.model_validate_json(task_json, **kwargs)
            return obj
        except Exception:
            pass
```

This enables discriminated union extraction where different task types are interleaved in the response array.

Sources: [instructor/dsl/iterable.py:126-145]()

### Provider-Specific Handling

Mistral and VertexAI providers return the complete JSON array in a single chunk rather than streaming individual objects. The `tasks_from_mistral_chunks()` method [instructor/dsl/iterable.py:64-81]() handles this by:

1. Parsing the complete JSON response
2. Extracting the `tasks` array
3. Validating each object and yielding immediately

Sources: [instructor/dsl/iterable.py:64-81](), [instructor/dsl/iterable.py:33-44]()

## Asynchronous Streaming Support

Both `Partial` and `Iterable` provide async variants using `AsyncGenerator` types:

| Sync Method | Async Method | Return Type |
|-------------|--------------|-------------|
| `from_streaming_response()` | `from_streaming_response_async()` | `AsyncGenerator[T_Model, None]` |
| `model_from_chunks()` | `model_from_chunks_async()` | `AsyncGenerator[T_Model, None]` |
| `extract_json()` | `extract_json_async()` | `AsyncGenerator[str, None]` |

The async implementations [instructor/dsl/partial.py:172-186]() [instructor/dsl/iterable.py:48-61]() use `async for` loops to process `AsyncGenerator` inputs and `yield` validated models asynchronously.

Example async usage pattern from tests [tests/dsl/test_partial.py:170-193]():

```python
client = AsyncOpenAI()
client = instructor.from_openai(client, mode=instructor.Mode.TOOLS)
extraction_stream = client.chat.completions.create_partial(
    model="gpt-4o",
    response_model=Summary,
    messages=[...],
    stream=True,
)

async for extraction in extraction_stream:
    # Process partial extraction
    print(extraction.summary)
```

Sources: [instructor/dsl/partial.py:172-186](), [instructor/dsl/iterable.py:48-61](), [tests/dsl/test_partial.py:170-193]()

## Technical Implementation Details

### Control Character Handling

The `remove_control_chars()` function [instructor/dsl/partial.py:53-54]() strips control characters (0x00-0x1F, 0x7F-0x9F) from JSON chunks before parsing. This prevents validation errors from non-printable characters in streaming responses.

### Chunk Buffering Strategy

The synchronous `model_from_chunks()` uses a two-chunk buffer [instructor/dsl/partial.py:245-251]():

```python
chunk_buffer = []
for chunk in json_chunks:
    chunk_buffer += chunk
    if len(chunk_buffer) < 2:
        continue
    potential_object += remove_control_chars("".join(chunk_buffer))
    chunk_buffer = []
```

This reduces the number of parse attempts while ensuring the final chunk is always processed [instructor/dsl/partial.py:256-261]().

### Mode-Specific Post-Processing

Some modes require additional JSON extraction after the initial chunk extraction:

- `Mode.MD_JSON` - Extracts JSON from markdown code blocks using `extract_json_from_stream()` [instructor/dsl/partial.py:164-165]()
- `Mode.GEMINI_TOOLS` - Similar markdown extraction [instructor/dsl/partial.py:164-165]()

### Writer Tools Special Handling

The Writer provider requires special chunk accumulation logic [instructor/dsl/partial.py:189-234]() that detects complete JSON objects by checking for leading `{` and trailing `}`, rather than incremental streaming.

Sources: [instructor/dsl/partial.py:53-54](), [instructor/dsl/partial.py:245-261](), [instructor/dsl/partial.py:164-165](), [instructor/dsl/partial.py:189-234]()

## Performance Considerations

### Caching the Partial Model

The `get_partial_model()` method uses `@cache` decorator [instructor/dsl/partial.py:135]() to ensure the optional field transformation only happens once per model class, significantly improving performance for repeated streaming operations.

### Validation Overhead

Each yielded snapshot requires full Pydantic validation. For large models with many fields, this can become expensive. Consider:

- Using `PartialLiteralMixin` for stricter literal validation only when necessary
- Implementing custom validators that short-circuit on `None` values for optional fields
- Buffering more chunks before yielding to reduce validation frequency

Sources: [instructor/dsl/partial.py:135](), [instructor/dsl/partial.py:245-251]()

---

