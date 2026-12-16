<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · extra page Anthropic Integration · fetched 2026-11-19 -->

# Anthropic Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/models/anthropic.py](outlines/models/anthropic.py)
- [tests/models/test_anthopic_type_adapter.py](tests/models/test_anthopic_type_adapter.py)
- [tests/models/test_anthropic.py](tests/models/test_anthropic.py)

</details>



This document covers the integration between Outlines and Anthropic's Claude models. The Anthropic integration provides streaming text generation and vision capabilities, but **does not support structured outputs** (JSON schema, regex, or grammar-based generation). For structured generation with Anthropic models, consider using a local model or other API-based integrations like OpenAI, Gemini, or Dottxt. For information about other API-based integrations that support structured outputs, see [OpenAI Integration](#2.1.1), [Gemini Integration](#2.1.2), and [Dottxt Integration](#2.1.5).

## Overview

The Anthropic integration is implemented as a thin wrapper around the `anthropic.Anthropic` client, converting Outlines' high-level input types (text prompts, images, chat messages) into the format expected by Anthropic's Messages API. Unlike other API-based integrations, Anthropic does not provide server-side structured output enforcement, so this integration is limited to unstructured text generation with optional streaming and vision support.

**Sources:** [outlines/models/anthropic.py:1-277]()

## Architecture

### Data Flow and System Components

```mermaid
graph TB
    subgraph "User Code"
        UserPrompt["model.generate(prompt, output_type=None)"]
        UserStream["model.stream(prompt)"]
    end
    
    subgraph "outlines/models/anthropic.py"
        Anthropic["Anthropic<br/>(Model subclass)"]
        AnthropicTypeAdapter["AnthropicTypeAdapter<br/>(ModelTypeAdapter subclass)"]
        
        subgraph "AnthropicTypeAdapter Methods"
            FormatInput["format_input()<br/>singledispatchmethod"]
            FormatStrInput["format_str_model_input()"]
            FormatListInput["format_list_model_input()"]
            FormatChatInput["format_chat_model_input()"]
            FormatOutput["format_output_type()<br/>raises NotImplementedError"]
            CreateMessage["_create_message()"]
        end
        
        subgraph "Anthropic Methods"
            Generate["generate()"]
            GenerateStream["generate_stream()"]
            GenerateBatch["generate_batch()<br/>raises NotImplementedError"]
        end
    end
    
    subgraph "Anthropic SDK"
        AnthropicClient["anthropic.Anthropic client"]
        MessagesCreate["client.messages.create()"]
    end
    
    UserPrompt --> Generate
    UserStream --> GenerateStream
    
    Anthropic --> AnthropicTypeAdapter
    
    Generate --> FormatInput
    Generate --> FormatOutput
    GenerateStream --> FormatInput
    
    FormatInput --> FormatStrInput
    FormatInput --> FormatListInput
    FormatInput --> FormatChatInput
    
    FormatStrInput --> CreateMessage
    FormatListInput --> CreateMessage
    FormatChatInput --> CreateMessage
    
    Generate --> MessagesCreate
    GenerateStream --> MessagesCreate
    
    MessagesCreate --> AnthropicClient
```

The integration consists of two main classes:

| Class | File Location | Purpose |
|-------|--------------|---------|
| `Anthropic` | [outlines/models/anthropic.py:128-255]() | Wrapper around `anthropic.Anthropic` client, implements `Model` interface |
| `AnthropicTypeAdapter` | [outlines/models/anthropic.py:15-126]() | Converts Outlines input/output types to Anthropic API format |

**Sources:** [outlines/models/anthropic.py:15-277]()

## Class Responsibilities

### Anthropic Class

The `Anthropic` class inherits from the `Model` base class and provides three generation methods:

```mermaid
graph LR
    subgraph "Anthropic Methods"
        Init["__init__(client, model_name)"]
        Generate["generate(model_input, output_type, **kwargs)<br/>Returns: str"]
        Stream["generate_stream(model_input, output_type, **kwargs)<br/>Returns: Iterator[str]"]
        Batch["generate_batch()<br/>Raises: NotImplementedError"]
    end
    
    Init --> ClientStorage["Stores anthropic.Anthropic client<br/>Stores optional model_name<br/>Creates AnthropicTypeAdapter instance"]
    
    Generate --> ValidateOutput["Validates output_type is None<br/>Raises NotImplementedError if not None"]
    Generate --> FormatMessages["Formats input via type_adapter"]
    Generate --> CallAPI["Calls client.messages.create()"]
    Generate --> ExtractText["Extracts completion.content[0].text"]
    
    Stream --> ValidateOutput2["Validates output_type is None"]
    Stream --> FormatMessages2["Formats input via type_adapter"]
    Stream --> CallStreamAPI["Calls client.messages.create(stream=True)"]
    Stream --> YieldChunks["Yields text deltas from chunks"]
```

**Sources:** [outlines/models/anthropic.py:128-255]()

### AnthropicTypeAdapter Class

The `AnthropicTypeAdapter` uses the `singledispatchmethod` pattern to handle different input types:

```mermaid
graph TB
    subgraph "Input Dispatching"
        FormatInput["@singledispatchmethod<br/>format_input(model_input)"]
        
        RegisterStr["@format_input.register(str)<br/>format_str_model_input()"]
        RegisterList["@format_input.register(list)<br/>format_list_model_input()"]
        RegisterChat["@format_input.register(Chat)<br/>format_chat_model_input()"]
        DefaultError["Default: raises TypeError<br/>'input type not available'"]
    end
    
    FormatInput --> RegisterStr
    FormatInput --> RegisterList
    FormatInput --> RegisterChat
    FormatInput --> DefaultError
    
    RegisterStr --> CreateMsg1["_create_message('user', str)"]
    RegisterList --> CreateMsg2["_create_message('user', list)"]
    RegisterChat --> CreateMsg3["_create_message(role, content)<br/>for each message"]
    
    CreateMsg1 --> MessagesDict["Returns: {'messages': [message]}"]
    CreateMsg2 --> MessagesDict
    CreateMsg3 --> MessagesDict
```

**Sources:** [outlines/models/anthropic.py:15-126]()

## Input Format Handling

### Text Input

Simple string prompts are wrapped in a user message:

**Input:** `"What is the capital of France?"`

**Output:** 
```python
{
    "messages": [
        {"role": "user", "content": "What is the capital of France?"}
    ]
}
```

**Implementation:** [outlines/models/anthropic.py:47-51]()

### List Input (Text + Images)

Lists are interpreted as `[prompt, image1, image2, ...]` for vision tasks. Images must be `Image` instances:

**Input:** `["Describe this image", Image(pil_image)]`

**Output:**
```python
{
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/png",
                        "data": "<base64_encoded_image>"
                    }
                },
                {"type": "text", "text": "Describe this image"}
            ]
        }
    ]
}
```

**Implementation:** [outlines/models/anthropic.py:53-59](), [outlines/models/anthropic.py:74-108]()

**Sources:** [outlines/models/anthropic.py:53-115]()

### Chat Input

The `Chat` input type supports multi-turn conversations with optional images in any message:

```mermaid
graph TB
    ChatInput["Chat(messages=[...])"]
    
    ChatInput --> IterateMessages["Iterate over messages"]
    
    IterateMessages --> CheckRole["Check message['role']"]
    IterateMessages --> CheckContent["Check message['content'] type"]
    
    CheckContent --> IsString["content is str"]
    CheckContent --> IsList["content is list<br/>[prompt, Image, Image, ...]"]
    
    IsString --> SimpleMessage["{'role': role, 'content': str}"]
    IsList --> ValidateImages["Validate all items after first are Image"]
    ValidateImages --> ImageMessage["{'role': role, 'content': [<br/>  {'type': 'image', 'source': {...}},<br/>  {'type': 'text', 'text': prompt}<br/>]}"]
    
    SimpleMessage --> MessagesList
    ImageMessage --> MessagesList
    
    MessagesList["Returns: {'messages': [msg1, msg2, ...]}"]
```

**Example:**
```python
from outlines.inputs import Chat, Image

chat = Chat(messages=[
    {"role": "assistant", "content": "How can I help you?"},
    {"role": "user", "content": ["What is this?", Image(image)]}
])
```

**Implementation:** [outlines/models/anthropic.py:61-72](), [outlines/models/anthropic.py:74-115]()

**Sources:** [outlines/models/anthropic.py:61-115](), [tests/models/test_anthropic.py:116-124]()

## Output Type Handling

The Anthropic integration **does not support structured outputs**. Any attempt to specify an `output_type` will raise a `NotImplementedError`:

```mermaid
graph TB
    UserCall["model.generate(prompt, output_type)"]
    
    UserCall --> CheckType["format_output_type(output_type)"]
    
    CheckType --> IsNone{"output_type is None?"}
    
    IsNone -->|Yes| ReturnEmpty["Return {}"]
    IsNone -->|No| RaiseError["raise NotImplementedError:<br/>'output type not available with Anthropic'"]
    
    ReturnEmpty --> Continue["Continue generation"]
    RaiseError --> StopExecution["Stop execution"]
```

**Implementation:** [outlines/models/anthropic.py:117-125]()

This limitation is enforced in both `generate()` and `generate_stream()` methods:

- [outlines/models/anthropic.py:178-181]() - Check in `generate()`
- [outlines/models/anthropic.py:232-235]() - Check in `generate_stream()`

**Sources:** [outlines/models/anthropic.py:117-125](), [outlines/models/anthropic.py:178-181](), [tests/models/test_anthropic.py:76-84]()

## Generation Methods

### Standard Generation

The `generate()` method performs synchronous text generation:

**Flow:**
1. Format input via `type_adapter.format_input()`
2. Validate `output_type` is `None`
3. Call `client.messages.create()` with formatted messages
4. Extract text from `completion.content[0].text`

**Key Parameters:**
- `model_input`: `str`, `list`, or `Chat`
- `output_type`: Must be `None`
- `**inference_kwargs`: Passed directly to Anthropic API (e.g., `max_tokens`, `temperature`)

**Required Parameter:** The Anthropic API requires `max_tokens` to be specified in `inference_kwargs`.

**Implementation:** [outlines/models/anthropic.py:151-193]()

**Sources:** [outlines/models/anthropic.py:151-193](), [tests/models/test_anthropic.py:86-89]()

### Streaming Generation

The `generate_stream()` method returns an iterator that yields text chunks as they arrive:

```mermaid
graph LR
    StreamCall["model.stream(prompt, max_tokens=1024)"]
    
    StreamCall --> FormatInput["Format input"]
    StreamCall --> ValidateType["Validate output_type is None"]
    
    ValidateType --> CreateStream["client.messages.create(<br/>  stream=True,<br/>  **messages,<br/>  **inference_kwargs<br/>)"]
    
    CreateStream --> IterateChunks["for chunk in stream:"]
    
    IterateChunks --> CheckChunkType{"chunk.type ==<br/>'content_block_delta'<br/>and<br/>chunk.delta.type ==<br/>'text_delta'?"}
    
    CheckChunkType -->|Yes| YieldText["yield chunk.delta.text"]
    CheckChunkType -->|No| SkipChunk["Skip chunk"]
    
    YieldText --> IterateChunks
    SkipChunk --> IterateChunks
```

**Implementation:** [outlines/models/anthropic.py:205-254]()

**Chunk filtering logic:** [outlines/models/anthropic.py:249-254]() - Only yields chunks where `chunk.type == "content_block_delta"` and `chunk.delta.type == "text_delta"`

**Sources:** [outlines/models/anthropic.py:205-254](), [tests/models/test_anthropic.py:127-131]()

### Batch Generation

Batch generation is **not supported** by the Anthropic integration:

**Implementation:** [outlines/models/anthropic.py:195-203]() - Raises `NotImplementedError`

**Sources:** [outlines/models/anthropic.py:195-203](), [tests/models/test_anthropic.py:134-139]()

## Vision Support

The Anthropic integration supports vision inputs through the `Image` class from `outlines.inputs`:

```mermaid
graph TB
    subgraph "Vision Input Processing"
        ImageInstance["Image(pil_image)"]
        
        ImageInstance --> ExtractFormat["image.image_format<br/>(e.g., 'image/png')"]
        ImageInstance --> ExtractBase64["image.image_str<br/>(base64 encoded string)"]
        
        ExtractFormat --> BuildSource
        ExtractBase64 --> BuildSource
        
        BuildSource["Build image source dict:<br/>{<br/>  'type': 'image',<br/>  'source': {<br/>    'type': 'base64',<br/>    'media_type': format,<br/>    'data': base64_str<br/>  }<br/>}"]
        
        BuildSource --> InsertContent["Insert into message content list<br/>before text prompt"]
    end
    
    subgraph "Content Structure"
        ContentList["message['content'] = [<br/>  image_dict1,<br/>  image_dict2,<br/>  ...,<br/>  {'type': 'text', 'text': prompt}<br/>]"]
    end
    
    InsertContent --> ContentList
```

**Image Validation:** [outlines/models/anthropic.py:87-88]() - Validates all assets after the first element are `Image` instances

**Image Formatting:** [outlines/models/anthropic.py:90-100]() - Converts `Image` to Anthropic API format

**Sources:** [outlines/models/anthropic.py:74-115](), [tests/models/test_anthropic.py:103-112]()

## Factory Function

The `from_anthropic()` factory function provides a convenient way to create an `Anthropic` model instance:

```python
def from_anthropic(
    client: "AnthropicClient", 
    model_name: Optional[str] = None
) -> Anthropic:
    """Create an Outlines Anthropic model instance."""
    return Anthropic(client, model_name)
```

**Usage:**
```python
from anthropic import Anthropic as AnthropicClient
import outlines

client = AnthropicClient()
model = outlines.from_anthropic(client, "claude-3-haiku-20240307")
```

**Implementation:** [outlines/models/anthropic.py:257-276]()

**Sources:** [outlines/models/anthropic.py:257-276](), [tests/models/test_anthropic.py:41-54]()

## Limitations and Comparison

### Supported Features

| Feature | Anthropic | OpenAI | Gemini | Mistral | Dottxt |
|---------|-----------|--------|--------|---------|--------|
| Text Generation | ✓ | ✓ | ✓ | ✓ | ✓ |
| Streaming | ✓ | ✓ | ✓ | ✓ | ✗ |
| Vision (Images) | ✓ | ✓ | ✓ | ✓ | ✗ |
| Chat/Multi-turn | ✓ | ✓ | ✓ | ✓ | ✗ |
| JSON Schema | ✗ | ✓ | ✓ | ✓ | ✓ |
| Regex | ✗ | ✗ | ✗ | ✗ | ✗ |
| CFG | ✗ | ✗ | ✗ | ✗ | ✗ |
| Batch Generation | ✗ | ✓ | ✗ | ✗ | ✗ |

### Key Limitations

1. **No Structured Outputs:** Cannot enforce JSON schemas, regex patterns, or grammars. For structured generation, use local models (see [Local Model Backends](#2.2)) or other API providers.

2. **No Batch Generation:** Must process requests sequentially. [outlines/models/anthropic.py:195-203]()

3. **Requires `max_tokens`:** The Anthropic API mandates the `max_tokens` parameter in all generation calls. [tests/models/test_anthropic.py:92-100]()

4. **Text-Only Output:** While inputs can include images (vision), the model can only generate text responses.

**Sources:** [outlines/models/anthropic.py:117-125](), [outlines/models/anthropic.py:195-203](), [tests/models/test_anthropic.py:76-84]()

## Usage Examples

### Basic Text Generation

```python
from anthropic import Anthropic as AnthropicClient
import outlines

client = AnthropicClient()
model = outlines.from_anthropic(client, "claude-3-haiku-20240307")

# Simple generation
response = model.generate(
    "Explain quantum computing in one sentence.",
    max_tokens=100
)
```

**Test:** [tests/models/test_anthropic.py:86-89]()

### Vision Input

```python
from PIL import Image as PILImage
from outlines.inputs import Image

# Load image
pil_image = PILImage.open("diagram.png")

# Generate with vision
response = model.generate(
    ["Describe this diagram", Image(pil_image)],
    max_tokens=200
)
```

**Test:** [tests/models/test_anthropic.py:103-112]()

### Chat Conversation

```python
from outlines.inputs import Chat, Image

conversation = Chat(messages=[
    {"role": "assistant", "content": "How can I help you today?"},
    {"role": "user", "content": ["What is in this image?", Image(pil_image)]}
])

response = model.generate(conversation, max_tokens=150)
```

**Test:** [tests/models/test_anthropic.py:116-124]()

### Streaming Generation

```python
# Stream responses
for chunk in model.stream("Write a short story", max_tokens=500):
    print(chunk, end="", flush=True)
```

**Test:** [tests/models/test_anthropic.py:127-131]()

**Sources:** [tests/models/test_anthropic.py:1-140]()

## Error Handling

### Invalid Input Type

```mermaid
graph LR
    InvalidInput["model.generate(custom_object)"]
    
    InvalidInput --> FormatInput["format_input(custom_object)"]
    
    FormatInput --> DefaultHandler["@singledispatchmethod default handler"]
    
    DefaultHandler --> RaiseTypeError["raise TypeError:<br/>'input type not available'"]
```

**Implementation:** [outlines/models/anthropic.py:26-45]()

**Test:** [tests/models/test_anthropic.py:63-74]()

### Invalid Output Type

Any non-`None` output type raises `NotImplementedError`:

**Implementation:** [outlines/models/anthropic.py:117-125]()

**Test:** [tests/models/test_anthropic.py:76-84]()

### Invalid Image Asset

If a list input contains non-`Image` objects after the first element:

**Implementation:** [outlines/models/anthropic.py:87-88]()

**Test:** [tests/models/test_anthropic.py:72-74]()

**Sources:** [outlines/models/anthropic.py:26-125](), [tests/models/test_anthropic.py:57-84]()

## Integration with Generator

The `Anthropic` model can be used with the `Generator` interface, but only for text generation:

```python
from outlines import Generator
import outlines

model = outlines.from_anthropic(client, "claude-3-haiku-20240307")

# Generator for text generation only
generator = Generator(model)  # No output_type

# Generate
result = generator("Write a haiku", max_tokens=50)
```

**Note:** Attempting to create a `Generator` with an `output_type` will fail at generation time when the model raises `NotImplementedError`.

**Sources:** [outlines/models/anthropic.py:128-193]()

---

