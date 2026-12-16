<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Agent · page 1 Qwen-Agent Overview · fetched 2026-11-13 -->

# Qwen-Agent Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [qwen_agent/__init__.py](qwen_agent/__init__.py)
- [qwen_agent/utils/output_beautify.py](qwen_agent/utils/output_beautify.py)

</details>



## Purpose and Scope

Qwen-Agent is a framework for developing Large Language Model (LLM) applications that leverages the capabilities of Qwen models, including instruction following, tool usage, planning, and memory. This document provides an architectural overview of the framework, its core components, and how they interact to enable agent-based applications.

For installation and setup instructions, see [Installation & Setup](#7.1). For basic usage patterns, see [Basic Usage Examples](#7.2). For details on specific subsystems, refer to the [Agent System](#2), [LLM Integration](#3), [Tool System](#4), and [Server & Web UI](#6) pages.

**Sources:** [README.md:32-35](), [qwen_agent/__init__.py:15-22]()

---

## Framework Architecture

Qwen-Agent follows a **three-tier architecture** that separates concerns between user interfaces, agent logic, and LLM backends:

```mermaid
graph TB
    subgraph UI["User Interface Layer"]
        WebUI["WebUI (Gradio)"]
        CLI["Python API / CLI"]
        BrowserExt["Browser Extension"]
    end
    
    subgraph AgentLayer["Agent Layer"]
        Agent["Agent (base class)"]
        FnCallAgent["FnCallAgent"]
        Assistant["Assistant"]
        ReActChat["ReActChat"]
        MemoAssistant["MemoAssistant"]
        MultiAgentHub["MultiAgentHub"]
    end
    
    subgraph LLMLayer["LLM Integration Layer"]
        BaseChatModel["BaseChatModel"]
        QwenDS["QwenChatAtDS"]
        TextOAI["TextChatAtOAI"]
        OpenVINO["OpenVINO Backend"]
        HFTransformers["Transformers Backend"]
    end
    
    subgraph ToolLayer["Tool System"]
        BaseTool["BaseTool (base class)"]
        CodeInterpreter["code_interpreter"]
        MCPManager["mcp_manager"]
        DocParser["doc_parser"]
        Retrieval["retrieval"]
    end
    
    UI --> Agent
    Agent --> FnCallAgent
    FnCallAgent --> Assistant
    FnCallAgent --> ReActChat
    Assistant --> MemoAssistant
    
    Agent --> BaseChatModel
    BaseChatModel --> QwenDS
    BaseChatModel --> TextOAI
    BaseChatModel --> OpenVINO
    BaseChatModel --> HFTransformers
    
    FnCallAgent -.uses.-> BaseTool
    BaseTool --> CodeInterpreter
    BaseTool --> MCPManager
    BaseTool --> DocParser
    BaseTool --> Retrieval
    
    MultiAgentHub --> Agent
```

**Architecture Layers:**

| Layer | Purpose | Key Classes |
|-------|---------|-------------|
| **UI Layer** | User interaction interfaces | `WebUI`, Python API, Browser Extension |
| **Agent Layer** | Agent orchestration and control flow | `Agent`, `FnCallAgent`, `Assistant`, `ReActChat` |
| **LLM Layer** | Abstraction over different LLM backends | `BaseChatModel`, `QwenChatAtDS`, `TextChatAtOAI` |
| **Tool Layer** | Extensible tool execution | `BaseTool`, `code_interpreter`, `mcp_manager` |

**Sources:** [README.md:85-89](), Diagram 1 from high-level overview

---

## Core Components

### Agents

Agents are high-level orchestrators that combine LLMs with tools to accomplish tasks. All agents inherit from the `Agent` base class:

```mermaid
graph TB
    Agent["Agent<br/>(abstract base class)<br/>qwen_agent.agent"]
    
    FnCallAgent["FnCallAgent<br/>Iterative tool calling loop<br/>qwen_agent.agents.fncall_agent"]
    
    Assistant["Assistant<br/>RAG + tool usage<br/>qwen_agent.agents.assistant"]
    
    ReActChat["ReActChat<br/>ReAct prompting strategy<br/>qwen_agent.agents.react_chat"]
    
    MemoAssistant["MemoAssistant<br/>Persistent storage<br/>qwen_agent.agents.memo_assistant"]
    
    MultiAgentHub["MultiAgentHub<br/>Multi-agent coordination<br/>qwen_agent.multi_agent_hub"]
    
    Agent --> FnCallAgent
    FnCallAgent --> Assistant
    FnCallAgent --> ReActChat
    Assistant --> MemoAssistant
    Agent -.parallel.-> MultiAgentHub
```

**Agent Hierarchy:**

- **`Agent`**: Abstract base class defining the `run()` interface for processing messages
- **`FnCallAgent`**: Foundation for function-calling agents; implements the iterative loop of LLM calls, tool detection, and tool execution
- **`Assistant`**: Extends `FnCallAgent` with RAG capabilities via the `Memory` component for file processing and knowledge injection
- **`ReActChat`**: Implements the ReAct (Reasoning + Acting) prompting strategy with explicit Thought-Action-Observation cycles
- **`MemoAssistant`**: Extends `Assistant` with persistent key-value storage via the `Storage` tool
- **`MultiAgentHub`**: Coordinates multiple agents working in parallel or sequentially

For detailed information, see [Agent System](#2).

**Sources:** [qwen_agent/__init__.py:16-22](), [README.md:88](), Diagram 1

---

### LLM Integration

The framework provides a unified interface to multiple LLM backends through the `BaseChatModel` abstraction:

```mermaid
graph TB
    BaseChatModel["BaseChatModel<br/>Abstract interface<br/>qwen_agent.llm.base"]
    
    BaseFnCallModel["BaseFnCallModel<br/>Function calling support<br/>qwen_agent.llm.base_fncall"]
    
    DashScope["QwenChatAtDS<br/>DashScope API<br/>qwen_agent.llm.qwen_dashscope"]
    
    OpenAI["TextChatAtOAI<br/>OpenAI-compatible API<br/>qwen_agent.llm.text_oai"]
    
    Local["OpenVINO / Transformers<br/>Local deployment<br/>qwen_agent.llm"]
    
    LLMRegistry["LLM_REGISTRY<br/>Runtime selection"]
    
    BaseChatModel --> BaseFnCallModel
    BaseFnCallModel --> DashScope
    BaseFnCallModel --> OpenAI
    BaseFnCallModel --> Local
    
    LLMRegistry -.registers.-> DashScope
    LLMRegistry -.registers.-> OpenAI
    LLMRegistry -.registers.-> Local
```

**LLM Backend Types:**

| Backend | Class | Use Case |
|---------|-------|----------|
| **DashScope** | `QwenChatAtDS`, `QwenVLChatAtDS`, `QwenAudioChatAtDS` | Alibaba Cloud hosted Qwen models |
| **OpenAI-Compatible** | `TextChatAtOAI`, `QwenVLChatAtOAI` | Self-hosted vLLM, Ollama, or other OpenAI API-compatible services |
| **Local** | `OpenVINO`, `Transformers` | Local inference with HuggingFace or Intel-optimized models |

**Key Features:**
- **Unified Interface**: All backends implement the same `chat()` method
- **Function Calling**: `BaseFnCallModel` adds function calling via prompt engineering (see [Function Calling System](#3.5))
- **Runtime Selection**: Use `model_type` parameter to select backend via `LLM_REGISTRY`
- **Streaming Support**: All backends support streaming responses

For configuration details, see [Configuration Guide](#7.3). For implementation details, see [LLM Integration](#3).

**Sources:** [README.md:73-83](), [README.md:125-141](), Diagram 2

---

### Tools

Tools extend agent capabilities by providing interfaces to external systems and services. All tools inherit from `BaseTool`:

```mermaid
graph TB
    BaseTool["BaseTool<br/>Abstract interface<br/>qwen_agent.tools.base"]
    
    BaseToolWithFileAccess["BaseToolWithFileAccess<br/>File-aware tools<br/>qwen_agent.tools.base"]
    
    ToolRegistry["TOOL_REGISTRY<br/>Global registry<br/>@register_tool decorator"]
    
    CodeInterpreter["code_interpreter<br/>Docker sandbox execution<br/>qwen_agent.tools.code_interpreter"]
    
    MCPManager["mcp_manager<br/>External tool servers<br/>qwen_agent.tools.mcp_manager"]
    
    DocParser["doc_parser<br/>PDF/DOCX/PPTX parsing<br/>qwen_agent.tools.doc_parser"]
    
    Retrieval["retrieval<br/>RAG vector search<br/>qwen_agent.tools.retrieval"]
    
    Storage["storage<br/>Key-value persistence<br/>qwen_agent.tools.storage"]
    
    BaseTool --> BaseToolWithFileAccess
    
    BaseTool -.registered via.-> ToolRegistry
    BaseToolWithFileAccess -.registered via.-> ToolRegistry
    
    BaseTool --> CodeInterpreter
    BaseTool --> MCPManager
    BaseTool --> Storage
    
    BaseToolWithFileAccess --> DocParser
    BaseToolWithFileAccess --> Retrieval
```

**Built-in Tools:**

| Tool | Purpose | Key Feature |
|------|---------|-------------|
| `code_interpreter` | Execute Python code in isolated Docker sandbox | Jupyter kernel with image output |
| `mcp_manager` | Connect to MCP tool servers | Supports stdio, SSE, streamable-http protocols |
| `doc_parser` | Extract text and structure from documents | Handles PDF, DOCX, PPTX, HTML, etc. |
| `retrieval` | RAG-based document search | Vector, keyword, and hybrid search strategies |
| `storage` | Persistent key-value storage | File-based persistence in work directory |

**Tool Registration:**
Tools are registered globally using the `@register_tool` decorator, making them available to agents via the `function_list` parameter.

For tool development patterns, see [Advanced Patterns](#7.4). For tool implementation details, see [Tool System](#4).

**Sources:** [README.md:98-121](), [README.md:186-189](), [README.md:194-219](), Diagram 5

---

## Key Features

### Function Calling

Qwen-Agent provides native function calling capabilities that allow LLMs to invoke tools:

**Implementation:**
- **Prompt-based**: Function definitions are injected into prompts using templates (e.g., `NousFnCallPrompt`)
- **Native API Support**: For backends like vLLM with built-in tool parsing, set `use_raw_api=True`
- **Parallel Calls**: The default template supports parallel function calls
- **Multi-turn**: Agents can make multiple tool calls across conversation turns

**Example Configuration:**
```python
llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
    'generate_cfg': {
        'fncall_prompt_type': 'nous',  # Default template
        'use_raw_api': False,  # Set to True for vLLM native parsing
    }
}
```

For implementation details, see [Function Calling System](#3.5).

**Sources:** [README.md:235-239](), [README.md:242-276]()

---

### RAG (Retrieval-Augmented Generation)

The `Assistant` agent and `Memory` component provide RAG capabilities for question-answering over documents:

**Workflow:**
1. **File Processing**: Documents are parsed by `DocParser` and chunked
2. **Indexing**: Chunks are indexed using vector embeddings
3. **Retrieval**: Relevant chunks are retrieved via `Retrieval` tool
4. **Knowledge Injection**: Retrieved content is prepended to the system message

**Supported File Types:**
- PDF, DOCX, PPTX
- HTML, Markdown
- Plain text

**Search Strategies:**
- Vector search (dense retrieval)
- Keyword search (sparse retrieval)
- Hybrid search (combination)

For RAG configuration and usage, see [Assistant & RAG System](#2.3) and [Document Processing & RAG Tools](#4.3).

**Sources:** [README.md:143-154](), [README.md:278-284](), Diagram 3

---

### Code Interpretation

The `code_interpreter` tool enables agents to write and execute Python code in a secure Docker sandbox:

**Architecture:**
- **Docker Container**: Isolated execution environment
- **Jupyter Kernel**: IPython kernel for code execution
- **Image Output**: Matplotlib plots and other images are captured and returned
- **File Access**: Work directory is mounted for reading/writing files

**Setup Requirements:**
- Docker must be installed and running
- First run builds the container image (network-dependent)

**Security:**
- Container only mounts specified working directory
- Basic sandbox isolation (use with caution in production)

For usage, see [Code Interpreter](#4.2).

**Sources:** [README.md:185-189](), [README.md:290-292](), Diagram 5

---

### MCP (Model Context Protocol) Integration

Qwen-Agent supports MCP for connecting to external tool servers:

**Supported Protocols:**
- **stdio**: Local process communication
- **SSE**: HTTP Server-Sent Events
- **streamable-http**: HTTP with streaming

**Configuration Example:**
```json
{
    "mcpServers": {
        "memory": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-memory"]
        },
        "filesystem": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/allowed/files"]
        }
    }
}
```

**Manager Architecture:**
- `MCPManager`: Singleton tool that manages MCP client instances
- `MCPClient`: Individual clients for each MCP server
- Tool discovery: Automatically discovers tools from connected servers

For details, see [MCP Integration](#4.4).

**Sources:** [README.md:192-234](), Diagram 5

---

## System Workflow

The following diagram illustrates how user queries flow through the system:

```mermaid
sequenceDiagram
    participant User
    participant Agent as "Agent (e.g., Assistant)"
    participant Memory as "Memory Component"
    participant LLM as "BaseChatModel"
    participant Tool as "BaseTool"
    
    User->>Agent: run(messages, files)
    
    opt RAG Processing
        Agent->>Memory: process files
        Memory->>Memory: parse, chunk, index
        Memory-->>Agent: knowledge snippets
        Agent->>Agent: inject into system message
    end
    
    loop Until response complete
        Agent->>LLM: chat(messages, functions)
        LLM-->>Agent: stream response
        Agent-->>User: yield partial response
        
        opt Tool Call Detected
            Agent->>Agent: _detect_tool(response)
            Agent->>Tool: call(params)
            Tool-->>Agent: result
            Agent->>Agent: append FUNCTION message
            Agent-->>User: yield tool result
        end
    end
    
    Agent-->>User: final response
```

**Data Flow:**
1. **Input**: User provides query and optional files
2. **Preprocessing** (if Assistant): Files are processed by `Memory` for RAG
3. **Knowledge Injection**: Relevant document chunks are added to system message
4. **LLM Call**: Agent calls LLM with messages and function definitions
5. **Tool Detection**: Agent parses LLM response for function calls
6. **Tool Execution**: Detected tools are executed, results appended as `FUNCTION` messages
7. **Iteration**: Loop continues until LLM produces final answer or max iterations reached
8. **Streaming**: Partial results are yielded throughout the process

For detailed flow, see [Data Flow](#5) and [Agent Base Classes](#2.1).

**Sources:** Diagram 3, Diagram 6, [README.md:156-170]()

---

## Message Schema

Agents communicate using a standardized message format based on the OpenAI message schema:

**Message Structure:**
```python
{
    'role': 'user' | 'assistant' | 'function' | 'system',
    'content': str | List[ContentItem],  # Text or multimodal content
    'reasoning_content': str,  # Optional: LLM's reasoning (for models like QwQ)
    'function_call': {
        'name': str,
        'arguments': str  # JSON string
    },
    'name': str  # For function messages: the tool name
}
```

**Content Types:**
- **Text**: Simple string
- **Multimodal**: List of `ContentItem` dicts with `text`, `image`, `file`, or `video` keys

**Tool Interaction:**
- **Tool Call**: `assistant` message with `function_call` field
- **Tool Result**: `function` message with `name` and `content` fields

For schema details, see [Message Schema & Data Models](#5.1).

**Sources:** [qwen_agent/utils/output_beautify.py:28-49](), Diagram 3

---

## Example Applications

Qwen-Agent includes several example applications demonstrating different capabilities:

| Application | Description | Key Components |
|-------------|-------------|----------------|
| **BrowserQwen** | Browser assistant with web page understanding | `Assistant`, Database Server, Browser Extension |
| **Code Interpreter** | Execute code and manipulate files | `code_interpreter` tool, Docker sandbox |
| **Custom Assistant** | RAG-enabled chatbot with custom tools | `Assistant`, `Memory`, custom `BaseTool` implementations |

For BrowserQwen documentation, see [Server & Web UI](#6). For example code, see [Basic Usage Examples](#7.2).

**Sources:** [README.md:34-35](), [README.md:286-288]()

---

## Quick Start

**Installation:**
```bash
pip install -U "qwen-agent[gui,rag,code_interpreter,mcp]"
```

**Basic Usage:**
```python
from qwen_agent.agents import Assistant

# Configure LLM
llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
}

# Create agent with tools and files
bot = Assistant(
    llm=llm_cfg,
    system_message='You are a helpful assistant.',
    function_list=['code_interpreter'],
    files=['./document.pdf']
)

# Run the agent
messages = [{'role': 'user', 'content': 'Analyze this document'}]
for response in bot.run(messages=messages):
    print(response)
```

For complete installation instructions, see [Installation & Setup](#7.1). For more examples, see [Basic Usage Examples](#7.2).

**Sources:** [README.md:48-69](), [README.md:93-170]()

---

## Related Systems

- **Agent implementations**: See [Agent System](#2) for details on `FnCallAgent`, `Assistant`, `ReActChat`, etc.
- **LLM backends**: See [LLM Integration](#3) for configuring DashScope, OpenAI-compatible, or local models
- **Tool development**: See [Tool System](#4) for built-in tools and custom tool creation
- **Message handling**: See [Message & Data System](#5) for message schemas and processing utilities
- **Web interfaces**: See [Server & Web UI](#6) for BrowserQwen and Gradio demos
- **Configuration**: See [Configuration Guide](#7.3) for `llm_cfg` and `generate_cfg` parameters

**Sources:** Table of contents

---

