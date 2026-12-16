<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Agent · page 5 Message & Data System · fetched 2026-11-19 -->

# Message & Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [qwen-agent-docs/website/package-lock.json](qwen-agent-docs/website/package-lock.json)
- [qwen_agent/llm/__init__.py](qwen_agent/llm/__init__.py)
- [qwen_agent/llm/oai.py](qwen_agent/llm/oai.py)
- [qwen_agent/llm/schema.py](qwen_agent/llm/schema.py)
- [qwen_agent/utils/utils.py](qwen_agent/utils/utils.py)
- [tests/llm/test_continue.py](tests/llm/test_continue.py)

</details>



The Message & Data System provides the foundational data structures and processing utilities that enable communication between agents, LLMs, and tools throughout the Qwen-Agent framework. This system defines the message schema, handles multimodal content serialization, provides format conversion utilities, and manages tokenization for various LLM backends.

This page provides an overview of the message and data system architecture. For detailed documentation of the `Message`, `ContentItem`, and `FunctionCall` classes, see page 5.1. For message formatting and conversion functions, see page 5.2. For file handling and multimedia encoding utilities, see page 5.3. For tokenization features, see page 5.4.

## System Architecture

**Message System Component Architecture**

```mermaid
graph TB
    subgraph "Schema Layer [qwen_agent/llm/schema.py]"
        Message["Message<br/>(role, content, function_call)"]
        ContentItem["ContentItem<br/>(text|image|file|audio|video)"]
        FunctionCall["FunctionCall<br/>(name, arguments)"]
        BaseModelCompatibleDict["BaseModelCompatibleDict<br/>(Pydantic base)"]
        
        Message ---|inherits| BaseModelCompatibleDict
        ContentItem ---|inherits| BaseModelCompatibleDict
        FunctionCall ---|inherits| BaseModelCompatibleDict
        Message ---|contains| ContentItem
        Message ---|may contain| FunctionCall
    end
    
    subgraph "Processing Layer [qwen_agent/utils/utils.py]"
        FormatMultimodal["format_as_multimodal_message()"]
        FormatText["format_as_text_message()"]
        ConvertDicts["convert_messages_to_dicts()"]
        ExtractFiles["extract_files_from_messages()"]
        ExtractText["extract_text_from_message()"]
    end
    
    subgraph "Encoding Layer [qwen_agent/utils/utils.py]"
        EncodeImage["encode_image_as_base64()"]
        EncodeAudio["encode_audio_as_base64()"]
        EncodeVideo["encode_video_as_base64()"]
        FileType["get_file_type()"]
        URLHandler["save_url_to_local_work_dir()"]
    end
    
    subgraph "Tokenization [qwen_agent/utils/tokenization_qwen.py]"
        QWenTokenizer["QWenTokenizer"]
        CountTokens["count_tokens()"]
        TruncateText["truncate_message()"]
    end
    
    subgraph "Consumers"
        Agent["Agent.run()"]
        LLMService["BaseChatModel._preprocess_messages()"]
        WebUI["WebUI.add_text()"]
        Tools["BaseTool.call()"]
    end
    
    Message --> FormatMultimodal
    FormatMultimodal --> FormatText
    FormatText --> ConvertDicts
    ConvertDicts --> LLMService
    
    ContentItem --> EncodeImage
    ContentItem --> EncodeAudio
    ContentItem --> EncodeVideo
    
    Message --> ExtractFiles
    Message --> ExtractText
    Message --> QWenTokenizer
    
    Agent --> Message
    WebUI --> Message
    LLMService --> Message
    Tools --> ExtractFiles
```

Sources: [qwen_agent/llm/schema.py:1-165](), [qwen_agent/utils/utils.py:1-100]()

## Core Components

The system is organized into four primary layers:

### Schema Layer

Defines the core data structures in [qwen_agent/llm/schema.py]():

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `Message` | Represents a single message in a conversation | `role`, `content`, `function_call`, `reasoning_content` |
| `ContentItem` | Represents a single piece of multimodal content | `text`, `image`, `file`, `audio`, `video` (mutually exclusive) |
| `FunctionCall` | Represents a tool invocation | `name`, `arguments` |
| `BaseModelCompatibleDict` | Pydantic base with dict-like interface | `__getitem__`, `model_dump`, `get` |

Role constants: `USER`, `ASSISTANT`, `SYSTEM`, `FUNCTION` [qwen_agent/llm/schema.py:21-29]()

Content type constants: `FILE`, `IMAGE`, `AUDIO`, `VIDEO` [qwen_agent/llm/schema.py:31-34]()

### Processing Layer

Message formatting and conversion utilities in [qwen_agent/utils/utils.py]():

| Function | Purpose |
|----------|---------|
| `format_as_multimodal_message()` | Converts messages with file paths to multimodal format with upload info |
| `format_as_text_message()` | Collapses multimodal content to text-only representation |
| `convert_messages_to_dicts()` | Converts `Message` objects to dictionaries for API calls |
| `extract_files_from_messages()` | Collects all file references from message history |
| `extract_text_from_message()` | Extracts text content from messages with mixed content types |

### Encoding Layer

Multimedia content encoding utilities in [qwen_agent/utils/utils.py]():

| Function | Purpose |
|----------|---------|
| `encode_image_as_base64()` | Resizes and encodes images to JPEG base64 |
| `encode_audio_as_base64()` | Encodes audio files to base64 data URIs |
| `encode_video_as_base64()` | Encodes video files to base64 (frame-by-frame or full) |
| `get_file_type()` | Detects content type from file extension or HTTP headers |
| `save_url_to_local_work_dir()` | Downloads remote URLs to local storage |

### Tokenization Layer

Token counting and text truncation in [qwen_agent/utils/tokenization_qwen.py]():

- `QWenTokenizer` class wraps Qwen model tokenizers
- Token counting for prompt length estimation
- Text truncation to fit context windows
- Special token handling for chat templates

Sources: [qwen_agent/llm/schema.py:37-165](), [qwen_agent/utils/utils.py:134-592]()

## Message Flow Patterns

**End-to-End Message Processing**

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "WebUI.add_text()"
    participant Agent as "Agent.run()"
    participant Utils as "Message Utils"
    participant LLM as "BaseChatModel"
    participant Tool as "BaseTool"
    
    User->>WebUI: Input text + files
    WebUI->>WebUI: Create ContentItem objects
    Note over WebUI: For each file:<br/>{IMAGE: 'file://path'}<br/>{AUDIO: 'file://path'}<br/>{FILE: 'path'}
    WebUI->>WebUI: Construct Message(role=USER, content=[...])
    WebUI->>Agent: messages list
    
    Agent->>Utils: format_as_multimodal_message(messages)
    Utils-->>Agent: Messages with upload info
    
    Agent->>LLM: _preprocess_messages(messages)
    Note over LLM: Convert to LLM-specific format:<br/>- OpenAI schema for OAI<br/>- Text format for DashScope
    
    LLM->>LLM: _chat_stream() or _chat_no_stream()
    LLM-->>Agent: Response Message(role=ASSISTANT)
    
    alt Has function_call
        Agent->>Tool: Execute tool with arguments
        Tool-->>Agent: Result
        Agent->>Agent: Create Message(role=FUNCTION, name=tool_name, content=result)
        Agent->>LLM: Send updated messages (loop)
    end
    
    Agent->>Utils: extract_text_from_message(response)
    Utils-->>Agent: Text content
    Agent-->>WebUI: Response messages
    WebUI-->>User: Display response
```

Sources: [qwen_agent/gui/web_ui.py:218-250](), [qwen_agent/agents/fncall_agent.py:1-300]()

**Multimodal Content Processing Pipeline**

```mermaid
flowchart TD
    Input["User Input"] --> Detect["get_file_type()"]
    Detect --> IsURL{is_http_url()?}
    
    IsURL -->|Yes| Download["save_url_to_local_work_dir()"]
    IsURL -->|No| CheckType["Check content type"]
    Download --> CheckType
    
    CheckType --> IsImage{is_image()?}
    CheckType --> IsAudio{Audio file?}
    CheckType --> IsVideo{Video file?}
    CheckType --> IsFile{Other file?}
    
    IsImage -->|Yes| EncodeImg["encode_image_as_base64()<br/>(resize, JPEG, base64)"]
    IsAudio -->|Yes| EncodeAud["encode_audio_as_base64()<br/>(base64 data URI)"]
    IsVideo -->|Yes| EncodeVid["encode_video_as_base64()<br/>(frames or full)"]
    IsFile -->|Yes| KeepPath["Keep file path"]
    
    EncodeImg --> CreateItem["ContentItem(image=...)"]
    EncodeAud --> CreateItem2["ContentItem(audio=...)"]
    EncodeVid --> CreateItem3["ContentItem(video=...)"]
    KeepPath --> CreateItem4["ContentItem(file=...)"]
    
    CreateItem --> Message["Message.content: List[ContentItem]"]
    CreateItem2 --> Message
    CreateItem3 --> Message
    CreateItem4 --> Message
    
    Message --> Validation["ContentItem.check_exclusivity()<br/>(exactly one field set)"]
    Validation --> Output["Valid Message object"]
```

Sources: [qwen_agent/utils/utils.py:134-270](), [qwen_agent/utils/utils.py:545-592](), [qwen_agent/llm/schema.py:95-111]()

## Message Schema Validation

The `Message` and `ContentItem` classes use Pydantic for validation:

**Message Validation**

```python
# Role must be one of: USER, ASSISTANT, SYSTEM, FUNCTION
@field_validator('role')
def role_checker(cls, value: str) -> str:
    if value not in [USER, ASSISTANT, SYSTEM, FUNCTION]:
        raise ValueError(...)
    return value
```
[qwen_agent/llm/schema.py:160-164]()

**ContentItem Validation**

```python
# Exactly one field must be set (text, image, file, audio, or video)
@model_validator(mode='after')
def check_exclusivity(self):
    provided_fields = sum([
        self.text is not None,
        bool(self.image),
        bool(self.file),
        bool(self.audio),
        bool(self.video)
    ])
    if provided_fields != 1:
        raise ValueError("Exactly one of 'text', 'image', 'file', 'audio', or 'video' must be provided.")
    return self
```
[qwen_agent/llm/schema.py:95-111]()

The `BaseModelCompatibleDict` base class provides both Pydantic model behavior and dict-like access patterns:

| Method | Purpose |
|--------|---------|
| `__getitem__(item)` | Access fields as dictionary keys: `msg['role']` |
| `__setitem__(key, value)` | Set fields as dictionary items: `msg['content'] = 'text'` |
| `model_dump(exclude_none=True)` | Convert to dictionary, excluding `None` values |
| `get(key, default=None)` | Safe field access with default value |

Sources: [qwen_agent/llm/schema.py:37-67]()

## Integration with Agent System

The Message & Data System serves as the communication backbone connecting all framework components:

- **Agent Layer**: All agent implementations use `Message` objects for input/output
- **LLM Integration**: Messages are converted to appropriate formats for different model services  
- **Tool System**: Function calls are represented as `FunctionCall` objects within messages
- **User Interfaces**: Web UIs process user input into standardized message formats

This unified message format enables seamless interoperability between agents, tools, and LLM services while maintaining support for complex multimodal interactions.

Sources: [qwen_agent/llm/schema.py:15-35](), [qwen_agent/utils/utils.py:35-36]()

---

