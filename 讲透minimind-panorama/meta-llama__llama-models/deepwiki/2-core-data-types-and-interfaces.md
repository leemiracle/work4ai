<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-models · page 2 Core Data Types and Interfaces · fetched 2026-11-26 -->

# Core Data Types and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/datatypes.py](models/datatypes.py)

</details>



This document covers the fundamental data structures and type definitions used throughout the llama-models system. These types provide the foundational interfaces for message handling, tool integration, content processing, and generation results across all Llama model variants.

For information about model-specific implementations and architectures, see [Model Architecture](#3). For details on tool calling workflows and function integration, see [Tool Integration](#9). For generation APIs and model loading processes, see [Model Loading and Generation](#6).

## Message and Content System

The core messaging system is built around structured data types that enable consistent handling of conversations, multimedia content, and tool interactions across different Llama models.

### Role-Based Message Structure

The system defines four primary conversation roles through the `Role` enum [models/datatypes.py:21-25]():

| Role | Purpose | Usage Context |
|------|---------|---------------|
| `system` | System instructions and context | Initial prompt setup, behavior configuration |
| `user` | User input and queries | Human-generated messages, questions |
| `assistant` | Model responses | Generated text, tool call results |
| `tool` | Tool execution results | Output from external tool calls |

### Content Type Hierarchy

Content handling supports both text and multimedia through a flexible type system:

**Core Content Types Diagram**
```mermaid
graph TD
    RawContent["RawContent"] --> StringContent["str"]
    RawContent --> SingleItem["RawContentItem"]
    RawContent --> ItemList["List[RawContentItem]"]
    
    SingleItem --> RawTextItem["RawTextItem"]
    SingleItem --> RawMediaItem["RawMediaItem"]
    
    RawTextItem --> TextType["type: 'text'"]
    RawTextItem --> TextData["text: str"]
    
    RawMediaItem --> MediaType["type: 'image'"]
    RawMediaItem --> MediaData["data: bytes | BytesIO"]
    
    ItemList --> RawTextItem
    ItemList --> RawMediaItem
```

Sources: [models/datatypes.py:136-144]()

The `RawTextItem` class [models/datatypes.py:136-138]() represents plain text content, while `RawMediaItem` [models/datatypes.py:116-134]() handles binary media data with base64 serialization support for JSON compatibility.

### Message Structure

The `RawMessage` class [models/datatypes.py:146-156]() serves as the primary container for all conversation elements:

```python
class RawMessage:
    role: Literal["user", "system", "tool", "assistant"]
    content: RawContent
    context: Optional[RawContent] = None  # RAG support
    stop_reason: Optional[StopReason] = None  # Generation termination
    tool_calls: List[ToolCall] = []  # Tool invocations
```

**Message Data Flow Diagram**
```mermaid
graph LR
    Input["Raw Input"] --> RawMessage["RawMessage"]
    RawMessage --> RoleField["role: Role"]
    RawMessage --> ContentField["content: RawContent"]
    RawMessage --> ContextField["context: RawContent?"]
    RawMessage --> ToolCallsField["tool_calls: List[ToolCall]"]
    RawMessage --> StopReasonField["stop_reason: StopReason?"]
    
    ContentField --> TextContent["Text Content"]
    ContentField --> MediaContent["Media Content"]
    ContentField --> MixedContent["Mixed Content List"]
    
    ToolCallsField --> ToolCall["ToolCall"]
    ToolCall --> CallId["call_id: str"]
    ToolCall --> ToolName["tool_name: BuiltinTool | str"]
    ToolCall --> Arguments["arguments: str | Dict"]
```

Sources: [models/datatypes.py:146-156]()

## Tool System Data Types

The tool integration system provides structured interfaces for both built-in and custom tool invocations.

### Built-in Tool Definitions

The `BuiltinTool` enum [models/datatypes.py:28-32]() defines system-provided tools:

| Tool | Purpose |
|------|---------|
| `brave_search` | Web search functionality |
| `wolfram_alpha` | Mathematical computations |
| `photogen` | Image generation |
| `code_interpreter` | Code execution environment |

### Tool Call Structure

Tool invocations use the `ToolCall` class [models/datatypes.py:39-60]() with support for both structured and string-based arguments:

```python
class ToolCall:
    call_id: str  # Unique identifier for tracking
    tool_name: Union[BuiltinTool, str]  # Built-in or custom tool
    arguments: Union[str, Dict[str, RecursiveType]]  # Function parameters
    arguments_json: Optional[str] = None  # Deprecated field
```

The `arguments` field supports migration from dictionary to string format [models/datatypes.py:42-49](), enabling client-side JSON parsing.

### Tool Definition Schema

Custom tools are defined using `ToolDefinition` [models/datatypes.py:100-113]() and `ToolParamDefinition` [models/datatypes.py:93-97]():

**Tool Definition Structure Diagram**
```mermaid
graph TD
    ToolDefinition["ToolDefinition"] --> ToolName["tool_name: BuiltinTool | str"]
    ToolDefinition --> Description["description: str?"]
    ToolDefinition --> Parameters["parameters: Dict[str, ToolParamDefinition]?"]
    
    Parameters --> ToolParamDefinition["ToolParamDefinition"]
    ToolParamDefinition --> ParamType["param_type: str"]
    ToolParamDefinition --> ParamDesc["description: str?"]
    ToolParamDefinition --> Required["required: bool = True"]
    ToolParamDefinition --> Default["default: Any?"]
```

Sources: [models/datatypes.py:93-113]()

### Tool Prompt Formats

The `ToolPromptFormat` enum [models/datatypes.py:62-84]() defines three serialization approaches:

| Format | Description | Example |
|--------|-------------|---------|
| `json` | Standard JSON function schema | `{"type": "function", "function": {...}}` |
| `function_tag` | Pseudo-XML format | `<function=name>(params)</function>` |
| `python_list` | Python expression list | `["func(param1, param2)"]` |

## Generation Results and Control

The generation system provides detailed token-level results and termination information.

### Generation Result Structure

The `GenerationResult` class [models/datatypes.py:158-174]() captures individual token generation details:

```python
class GenerationResult:
    token: int  # Token ID
    text: str   # Decoded text
    logprobs: Optional[List[float]] = None  # Token probabilities
    source: Literal["input", "output"]  # Token origin
    batch_idx: int     # Position in batch
    finished: bool     # Generation completion status
    ignore_token: bool # Padding/post-EOS indicator
```

### Stop Conditions

Generation termination is tracked through the `StopReason` enum [models/datatypes.py:87-90]():

| Reason | Description |
|--------|-------------|
| `end_of_turn` | Natural conversation turn completion |
| `end_of_message` | Message boundary reached |
| `out_of_tokens` | Maximum token limit exceeded |

**Generation Flow Diagram**
```mermaid
graph LR
    TokenGeneration["Token Generation"] --> GenerationResult["GenerationResult"]
    GenerationResult --> TokenField["token: int"]
    GenerationResult --> TextField["text: str"]
    GenerationResult --> LogprobsField["logprobs: List[float]?"]
    GenerationResult --> SourceField["source: 'input'|'output'"]
    GenerationResult --> BatchField["batch_idx: int"]
    GenerationResult --> FinishedField["finished: bool"]
    GenerationResult --> IgnoreField["ignore_token: bool"]
    
    StopCondition["Stop Condition"] --> StopReason["StopReason"]
    StopReason --> EndOfTurn["end_of_turn"]
    StopReason --> EndOfMessage["end_of_message"]
    StopReason --> OutOfTokens["out_of_tokens"]
    
    StopReason --> RawMessage["RawMessage.stop_reason"]
```

Sources: [models/datatypes.py:87-90](), [models/datatypes.py:158-174]()

## Configuration and Optimization Types

### Quantization Modes

The `QuantizationMode` enum [models/datatypes.py:176-179]() defines model optimization strategies:

| Mode | Description | Use Case |
|------|-------------|----------|
| `none` | No quantization | Full precision inference |
| `fp8_mixed` | Mixed FP8 precision | Balanced performance/quality |
| `int4_mixed` | Mixed INT4 precision | Maximum compression |

### Type System Primitives

The system defines recursive type structures for tool arguments [models/datatypes.py:35-36]():

```python
Primitive = Union[str, int, float, bool, None]
RecursiveType = Union[Primitive, List[Primitive], Dict[str, Primitive]]
```

These enable flexible parameter passing while maintaining type safety across tool invocations.

## Type Validation and Serialization

### Pydantic Integration

All data types inherit from `BaseModel` [models/datatypes.py:13]() providing automatic validation, serialization, and deserialization capabilities. Key validation features include:

- **Tool name validation** [models/datatypes.py:51-59](): Automatic conversion between string and `BuiltinTool` enum values
- **Media data handling** [models/datatypes.py:122-133](): Base64 encoding/decoding for binary content
- **Discriminated unions** [models/datatypes.py:141](): Type-safe content item handling

### Field Configuration

The system uses Pydantic's field configuration for enhanced functionality:
- **Default factories** [models/datatypes.py:155](): Empty lists for `tool_calls`
- **Arbitrary types** [models/datatypes.py:120](): Support for `BytesIO` objects
- **Field serializers** [models/datatypes.py:122](): Custom binary data encoding

Sources: [models/datatypes.py:1-180]()

---

