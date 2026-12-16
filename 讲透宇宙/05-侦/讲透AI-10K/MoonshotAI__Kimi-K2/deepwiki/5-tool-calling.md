<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/Kimi-K2 · page 5 Tool Calling · fetched 2026-11-19 -->

# Tool Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/tool_call_guidance.md](docs/tool_call_guidance.md)

</details>



This document provides an overview of Kimi K2's agentic tool calling capabilities, covering the system architecture, tool definition format, and integration methods. Tool calling enables Kimi-K2-Instruct to autonomously decide when and how to invoke external functions during conversations.

For step-by-step implementation instructions, see [Implementation Guide](#5.1). For advanced patterns including streaming and manual parsing, see [Advanced Patterns](#5.2).

## System Overview

Kimi K2's tool calling system allows the model to interact with external functions and APIs during conversation. The system supports multiple integration approaches:

- **OpenAI-compatible API**: Standard tool calling through `chat.completions.create`
- **Native format parsing**: Direct parsing of Kimi K2's tool call delimiters
- **Streaming mode**: Real-time tool call aggregation from response chunks

The tool calling capability is specifically designed for agentic workflows where the model needs to gather information or perform actions to complete user requests.

Sources: [README.md:698-772](), [docs/tool_call_guidance.md:1-8]()

## Tool Calling Process Flow

The tool calling process follows a request-response cycle where the model determines when tools are needed and the client executes them:

```mermaid
graph TB
    User[User] --> Request["User Request"]
    Request --> K2["Kimi-K2-Instruct"]
    K2 --> Decision{{"Tool Needed?"}}
    
    Decision -->|No| Response["Direct Response"]
    Decision -->|Yes| ToolCall["Tool Call Response<br/>finish_reason='tool_calls'"]
    
    ToolCall --> Client["Client Application"]
    Client --> ToolMap["tool_map lookup"]
    ToolMap --> Execute["Execute Function"]
    Execute --> Result["Tool Result"]
    
    Result --> Messages["Append to messages[]"]
    Messages --> K2
    
    Response --> End[End]
    
    K2 --> FinishCheck{{"finish_reason =="<br/>"tool_calls"}}
    FinishCheck -->|Yes| ToolCall
    FinishCheck -->|No| Response
```

**Tool Calling Process Components:**

1. **Tool Definition**: Functions described in OpenAI tool schema format
2. **Model Decision**: K2 autonomously decides when to invoke tools
3. **Tool Execution**: Client executes tools and returns results
4. **Result Integration**: Tool results are added to conversation history
5. **Continuation**: Process repeats until model has sufficient information

Sources: [docs/tool_call_guidance.md:3-7](), [README.md:739-749]()

## Tool Definition Format

Tools are defined using the OpenAI function calling schema format. Each tool requires a structured description that enables K2 to understand its purpose and parameters:

| Component | Description | Example |
|-----------|-------------|---------|
| `type` | Always "function" | `"function"` |
| `function.name` | Function identifier | `"get_weather"` |
| `function.description` | When to use the tool | `"Get weather information. Call this when user asks about weather"` |
| `function.parameters` | JSON schema for arguments | `{"type": "object", "required": ["city"], "properties": {...}}` |

**Tool Map Structure:**
```python
# Tool registry for execution
tool_map = {
    "get_weather": get_weather,
    "search_web": search_web,
    "calculate": calculate
}
```

Sources: [docs/tool_call_guidance.md:13-40](), [README.md:710-732]()

## API Integration Architecture

The tool calling system integrates with different API layers and inference engines:

```mermaid
graph TB
    subgraph "Client Layer"
        OpenAIClient["OpenAI Client"]
        HTTPClient["HTTP Client"]
        StreamClient["Streaming Client"]
    end
    
    subgraph "API Layer"
        ChatCompletions["/chat/completions"]
        Completions["/completions"]
        StreamEndpoint["Streaming Endpoints"]
    end
    
    subgraph "Inference Engine"
        vLLM["vLLM Engine"]
        SGLang["SGLang Engine"]
        TensorRT["TensorRT-LLM"]
        KTrans["KTransformers"]
    end
    
    subgraph "Kimi K2 Model"
        K2Instruct["Kimi-K2-Instruct"]
        ToolParser["Tool Call Parser"]
        NativeFormat["Native Tool Format<br/>|tool_calls_section_begin|"]
    end
    
    subgraph "Tool Execution"
        ToolRegistry["tool_map Registry"]
        ExternalAPI["External APIs"]
        LocalFunctions["Local Functions"]
    end
    
    OpenAIClient --> ChatCompletions
    HTTPClient --> Completions
    StreamClient --> StreamEndpoint
    
    ChatCompletions --> vLLM
    ChatCompletions --> SGLang
    Completions --> TensorRT
    StreamEndpoint --> KTrans
    
    vLLM --> K2Instruct
    SGLang --> K2Instruct
    TensorRT --> K2Instruct
    KTrans --> K2Instruct
    
    K2Instruct --> ToolParser
    ToolParser --> NativeFormat
    
    NativeFormat --> ToolRegistry
    ToolRegistry --> ExternalAPI
    ToolRegistry --> LocalFunctions
```

**Integration Points:**
- `client.chat.completions.create()` with `tools` parameter
- `tool_choice="auto"` for autonomous tool selection
- `finish_reason="tool_calls"` indicates tool execution needed
- `messages.append()` for tool results with `role="tool"`

Sources: [README.md:674-690](), [docs/tool_call_guidance.md:49-88]()

## Native Tool Parsing Format

Kimi K2 uses a specific delimiter format for tool calls that can be parsed manually when inference engines don't provide built-in tool parsing:

**Tool Call Delimiters:**
```
<|tool_calls_section_begin|>
<|tool_call_begin|>
functions.{function_name}:{index}
<|tool_call_argument_begin|>
{json_arguments}
<|tool_call_end|>
<|tool_calls_section_end|>
```

**Parsing Components:**
- `extract_tool_call_info()` function for manual parsing
- `functions.get_weather:0` format for tool IDs
- Regex patterns for extracting tool call sections
- JSON parsing for function arguments

Sources: [docs/tool_call_guidance.md:154-241]()

## Implementation Modes

The tool calling system supports three primary implementation modes:

| Mode | Use Case | Key Features |
|------|----------|--------------|
| **Synchronous** | Standard tool calling | `finish_reason` checking, message appending |
| **Streaming** | Real-time responses | Chunk aggregation, `tool_calls[]` building |
| **Manual Parsing** | Custom integrations | Direct `/completions` endpoint, regex parsing |

**Mode Selection Criteria:**
- **Synchronous**: When using OpenAI-compatible clients with tool parsing support
- **Streaming**: For real-time applications requiring immediate feedback
- **Manual**: When inference engine lacks native tool parsing capabilities

Sources: [docs/tool_call_guidance.md:89-153](), [docs/tool_call_guidance.md:154-241]()

## Temperature and Configuration

**Recommended Settings:**
- `temperature=0.6` for Kimi-K2-Instruct tool calling
- `tool_choice="auto"` for autonomous tool selection
- `max_tokens` based on expected tool output length

**API Compatibility:**
- OpenAI-compatible API available at `platform.moonshot.ai`
- Anthropic-compatible API with temperature mapping: `real_temperature = request_temperature * 0.6`

Sources: [README.md:652-655](), [README.md:692-694]()

---

