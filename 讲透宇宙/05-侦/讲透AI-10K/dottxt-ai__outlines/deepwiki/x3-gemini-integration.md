<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · extra page Gemini Integration · fetched 2026-11-19 -->

# Gemini Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/models/gemini.py](outlines/models/gemini.py)
- [tests/models/test_gemini.py](tests/models/test_gemini.py)
- [tests/models/test_gemini_type_adapter.py](tests/models/test_gemini_type_adapter.py)

</details>



This page documents the Google Gemini integration in Outlines, which provides access to Google's Gemini models (e.g., `gemini-1.5-flash`, `gemini-1.5-pro`) through their native API. The integration is implemented as an API-based model that supports structured JSON generation, multiple choice selection, vision inputs, and streaming.

For information about other API-based model integrations, see [API-Based Models](#2.1). For local model integrations with full constraint control, see [Local Model Backends](#2.2).

## Architecture Overview

The Gemini integration follows Outlines' standard model integration pattern, consisting of a thin wrapper around the `google.genai.Client` and a type adapter that translates between Outlines' high-level abstractions and Gemini's API format.

### System-to-Code Mapping

The following diagram bridges the conceptual generation flow with the specific classes and methods implemented in the codebase.

Title: Gemini Integration Data Flow
```mermaid
graph TB
    subgraph "User Space"
        UserPrompt["User Input<br/>(str/list/Chat)"]
        OutputType["Output Type<br/>(Pydantic/Enum/Choice)"]
    end
    
    subgraph "outlines.models.gemini"
        Generator["Generator"]
        GeminiClass["Gemini"]
        GeminiTypeAdapter["GeminiTypeAdapter"]
    end
    
    subgraph "google.genai SDK"
        Client["Client"]
    end
    
    subgraph "Google API Space"
        GeminiAPI["Gemini API<br/>(Server-Side Constraints)"]
    end
    
    UserPrompt --> Generator
    OutputType --> Generator
    Generator --> GeminiClass
    GeminiClass --> GeminiTypeAdapter
    GeminiTypeAdapter -->|"format_input()"| Contents["contents dict"]
    GeminiTypeAdapter -->|"format_output_type()"| Config["generation_config dict"]
    Contents --> GeminiClass
    Config --> GeminiClass
    GeminiClass --> Client
    Client -->|"models.generate_content()"| GeminiAPI
    GeminiAPI -->|"Structured Response"| Client
    Client --> GeminiClass
    GeminiClass --> Generator
    Generator --> UserPrompt
```

**Key Data Flow:**
1. User provides prompt and output type to `Generator`.
2. `Gemini` model delegates formatting to `GeminiTypeAdapter` [outlines/models/gemini.py:31-38]().
3. `format_input()` converts prompt to `contents` argument [outlines/models/gemini.py:41-84]().
4. `format_output_type()` converts output type to `generation_config` [outlines/models/gemini.py:144-204]().
5. `google.genai.Client.models.generate_content()` called with formatted arguments [outlines/models/gemini.py:297-301]().
6. Gemini API enforces constraints server-side.
7. Response text returned through the wrapper chain.

**Sources:** [outlines/models/gemini.py:31-301]()

## Core Components

### Gemini Class

The `Gemini` class [outlines/models/gemini.py:246-353]() is the main model wrapper that inherits from `Model` base class. It maintains a reference to the Google client and model name, and provides three generation methods:

| Method | Purpose | Returns |
|--------|---------|---------|
| `generate()` | Synchronous generation | `str` [outlines/models/gemini.py:269-303]() |
| `generate_stream()` | Streaming generation | `Iterator[str]` [outlines/models/gemini.py:315-351]() |
| `generate_batch()` | Batch generation | Not supported (raises `NotImplementedError`) [outlines/models/gemini.py:305-313]() |

The class constructor [outlines/models/gemini.py:255-267]() takes:
- `client`: A `google.genai.Client` instance.
- `model_name`: Optional model identifier (e.g., `"gemini-1.5-flash-latest"`).

### GeminiTypeAdapter Class

The `GeminiTypeAdapter` [outlines/models/gemini.py:31-244]() handles all input/output transformations using the single-dispatch pattern. It implements two primary methods:

**`format_input(model_input)`** [outlines/models/gemini.py:40-127](): Dispatches on input type to create the `contents` dict:
- `str` → simple text message [outlines/models/gemini.py:61-63]().
- `list` → vision message with text and images [outlines/models/gemini.py:65-71]().
- `Chat` → multi-turn conversation [outlines/models/gemini.py:73-84]().

**`format_output_type(output_type)`** [outlines/models/gemini.py:144-243](): Converts output type to `generation_config` dict:
- JSON schema types → `response_mime_type: "application/json"` [outlines/models/gemini.py:211-215]().
- Enum/Choice types → `response_mime_type: "text/x.enum"` [outlines/models/gemini.py:205-209]().
- `None` → empty config (free-form text) [outlines/models/gemini.py:172-173]().
- Regex/CFG → raises `TypeError` (unsupported) [outlines/models/gemini.py:160-170]().

### Factory Function

The `from_gemini()` function [outlines/models/gemini.py:354-371]() provides a convenient factory for creating `Gemini` instances:

```python
def from_gemini(client: "Client", model_name: Optional[str] = None) -> Gemini
```

**Sources:** [outlines/models/gemini.py:246-371]()

## Input Formatting

The `GeminiTypeAdapter` uses `@singledispatchmethod` to handle three input types, each mapped to Gemini's `contents` format.

Title: Input Dispatch Logic
```mermaid
graph LR
    subgraph "Input Types"
        StrInput["str"]
        ListInput["list"]
        ChatInput["Chat"]
    end
    
    subgraph "GeminiTypeAdapter Methods"
        format_str["format_str_model_input()"]
        format_list["format_list_model_input()"]
        format_chat["format_chat_model_input()"]
        create_message["_create_message()"]
        create_text["_create_text_part()"]
        create_img["_create_img_part()"]
    end
    
    StrInput --> format_str
    ListInput --> format_list
    ChatInput --> format_chat
    
    format_str --> create_text
    format_list --> create_message
    format_chat --> create_message
    
    create_message --> create_text
    create_message --> create_img
```

### String Input

Simple text prompts [outlines/models/gemini.py:61-63]() are wrapped in a text part:

```python
# Input: "What is 2+2?"
# Output:
{
    "contents": [
        {"text": "What is 2+2?"}
    ]
}
```

### List Input (Vision)

Lists containing text and `Image` objects [outlines/models/gemini.py:65-71]() are formatted as user messages with multiple parts:

```python
# Input: ["Describe this image", Image(pil_image)]
# Output:
{
    "contents": [
        {
            "role": "user",
            "parts": [
                {"text": "Describe this image"},
                {
                    "inline_data": {
                        "mime_type": "image/png",
                        "data": "<base64-encoded-image>"
                    }
                }
            ]
        }
    ]
}
```

The `_create_img_part()` method [outlines/models/gemini.py:135-142]() extracts image format and base64 data from `Image` objects.

### Chat Input

`Chat` objects [outlines/models/gemini.py:73-84]() are converted to multi-turn conversations. Note that Gemini uses `"model"` instead of `"assistant"` for the role [outlines/models/gemini.py:89-91]():

```python
# Input: Chat(messages=[
#     {"role": "assistant", "content": "Hello!"},
#     {"role": "user", "content": "Hi there"}
# ])
# Output:
{
    "contents": [
        {"role": "model", "parts": [{"text": "Hello!"}]},
        {"role": "user", "parts": [{"text": "Hi there"}]}
    ]
}
```

**Sources:** [outlines/models/gemini.py:40-142](), [tests/models/test_gemini_type_adapter.py:56-123]()

## Output Type Support

Gemini supports two primary output constraint modes: JSON schema and enum selection. The `format_output_type()` method [outlines/models/gemini.py:144-243]() routes output types to the appropriate handler.

### JSON Schema Types

Gemini supports structured JSON generation through its native JSON schema support. The adapter converts various Python types to dataclass/TypedDict/Pydantic format [outlines/models/gemini.py:176-182]():

**Supported JSON Schema Sources:**
- Pydantic `BaseModel` classes [outlines/models/gemini.py:180]()
- Python `dataclass` definitions [outlines/models/gemini.py:180]()
- `TypedDict` classes [outlines/models/gemini.py:180]()
- `JsonSchema` wrapper objects [outlines/models/gemini.py:176]()
- `SchemaBuilder` objects (from genson) [outlines/models/gemini.py:20]()

The `JsonSchema.convert_to()` method [outlines/models/gemini.py:178-181]() transforms these types to formats compatible with Gemini's serialization. The resulting config [outlines/models/gemini.py:211-215]() is:

```python
{
    "response_mime_type": "application/json",
    "response_schema": ConvertedType
}
```

### List of JSON Types

Gemini supports generating lists of structured objects [outlines/models/gemini.py:217-243](). The adapter validates that list items are JSON schema types and converts them:

```python
# Input: list[UserModel]
# Output:
{
    "response_mime_type": "application/json",
    "response_schema": list[ConvertedUserModel]
}
```

Only homogeneous lists are supported - attempting to use heterogeneous types raises a `TypeError` [outlines/models/gemini.py:239-243]().

### Enum and Choice Types

Multiple choice constraints use Gemini's enum support [outlines/models/gemini.py:205-209]():

- **Enum Types** [outlines/models/gemini.py:189-190](): Python `Enum` classes are passed directly.
- **Literal Types** [outlines/models/gemini.py:191-193](): Converted to enum using `get_enum_from_literal()`.
- **Choice Types** [outlines/models/gemini.py:194-196](): Converted to enum using `get_enum_from_choice()`.

All result in `response_mime_type: "text/x.enum"` [outlines/models/gemini.py:207]().

**Sources:** [outlines/models/gemini.py:144-243](), [tests/models/test_gemini_type_adapter.py:125-276]()

## Vision Support

Gemini supports multimodal inputs through the `Image` class from `outlines.inputs`. The vision flow integrates with the list input format:

```mermaid
sequenceDiagram
    participant User
    participant Gemini
    participant GeminiTypeAdapter
    participant Image
    participant Client
    
    User->>Image: Image(pil_image)
    Image->>Image: Convert to base64
    Note over Image: image_str, image_format
    
    User->>Gemini: generate([prompt, Image])
    Gemini->>GeminiTypeAdapter: format_input([prompt, Image])
    GeminiTypeAdapter->>GeminiTypeAdapter: _create_message("user", list)
    GeminiTypeAdapter->>GeminiTypeAdapter: _create_text_part(prompt)
    GeminiTypeAdapter->>GeminiTypeAdapter: _create_img_part(Image)
    GeminiTypeAdapter-->>Gemini: contents dict
    
    Gemini->>Client: generate_content(contents=...)
    Client-->>Gemini: response
    Gemini-->>User: response.text
```

### Validation

The `_create_message()` method [outlines/models/gemini.py:86-125]() validates that all non-text elements in a list are `Image` instances [outlines/models/gemini.py:103-104]():

```python
if not all(isinstance(image, Image) for image in images):
    raise ValueError("All assets provided must be of type Image")
```

**Sources:** [outlines/models/gemini.py:86-142](), [tests/models/test_gemini.py:96-131]()

## Generation Methods

### Synchronous Generation

The `generate()` method [outlines/models/gemini.py:269-303]() is the primary interface:

1. Format input via `type_adapter.format_input(model_input)` [outlines/models/gemini.py:294]().
2. Format output type via `type_adapter.format_output_type(output_type)` [outlines/models/gemini.py:295]().
3. Call `client.models.generate_content()` [outlines/models/gemini.py:297-301]().
4. Extract and return `completion.text` [outlines/models/gemini.py:303]().

### Streaming Generation

The `generate_stream()` method [outlines/models/gemini.py:315-351]() iterates over chunks:

```python
for chunk in stream:
    if hasattr(chunk, "text") and chunk.text:
        yield chunk.text
```

**Sources:** [outlines/models/gemini.py:269-351](), [tests/models/test_gemini.py:81-256]()

## Limitations and Constraints

### Unsupported Output Types

- **Regex Constraints** [outlines/models/gemini.py:160-165](): Not supported. This includes both explicit `Regex` types and the `pattern` field in JSON schemas.
- **CFG Constraints** [outlines/models/gemini.py:166-170](): Context-free grammars are not supported.

### JSON Schema Format Restrictions

The Gemini SDK's serialization requires specific formats [tests/models/test_gemini.py:149-173]():
- JSON schema **strings** are not supported [tests/models/test_gemini.py:149-153]().
- JSON schema **dictionaries** are not supported [tests/models/test_gemini.py:160-164]().
- Only dataclass, TypedDict, and Pydantic types work reliably.

### No Batch Processing

The `generate_batch()` method is not implemented [outlines/models/gemini.py:305-313]().

**Sources:** [outlines/models/gemini.py:160-170](), [outlines/models/gemini.py:305-313](), [tests/models/test_gemini.py:149-230]()

---

