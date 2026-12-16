# Page: Qwen-Agent Overview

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

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/agents/assistant.py](qwen_agent/agents/assistant.py)
- [qwen_agent/agents/fncall_agent.py](qwen_agent/agents/fncall_agent.py)
- [qwen_agent/agents/react_chat.py](qwen_agent/agents/react_chat.py)

</details>



The Agent System is the core of the Qwen-Agent framework, providing the fundamental abstractions and implementations for LLM-powered agents that can reason, use tools, and interact with users. This page documents the overall agent architecture, execution patterns, and how agents integrate with LLMs and tools.

For detailed information about specific components:
- LLM integration and model selection: see [LLM Integration](#3)
- Tool system and registry: see [Tool System](#4)
- Message schemas and data models: see [Message & Data System](#5)

## Agent Architecture Overview

The agent system is built on a class hierarchy with clear separation of concerns. All agents inherit from the abstract `Agent` base class, which defines the core interface and common functionality.

```mermaid
classDiagram
    class Agent {
        <<abstract>>
        +function_map: Dict
        +llm: BaseChatModel
        +system_message: str
        +name: str
        +description: str
        +run(messages) Iterator~Message~
        +run_nonstream(messages) List~Message~
        -_run(messages)* Iterator~Message~
        -_call_llm(messages, functions) Iterator~Message~
        -_call_tool(tool_name, tool_args) str
        -_init_tool(tool) void
        -_detect_tool(message) Tuple
    }
    
    class BasicAgent {
        -_run(messages) Iterator~Message~
    }
    
    class FnCallAgent {
        +mem: Memory
        -_run(messages) Iterator~Message~
        -_call_tool(tool_name, tool_args) str
    }
    
    class Assistant {
        -_run(messages, knowledge) Iterator~Message~
        -_prepend_knowledge_prompt(messages) List~Message~
    }
    
    class ReActChat {
        +extra_generate_cfg: dict
        -_run(messages) Iterator~Message~
        -_prepend_react_prompt(messages) List~Message~
        -_detect_tool(text) Tuple
    }
    
    class MultiAgentHub {
        +agents: List~Agent~
        -_run(messages) Iterator~Message~
        -_select_agent(messages) Agent
    }
    
    Agent <|-- BasicAgent
    Agent <|-- FnCallAgent
    FnCallAgent <|-- Assistant
    FnCallAgent <|-- ReActChat
    Agent <|-- MultiAgentHub
    
    Agent --> BaseChatModel : uses
    Agent --> TOOL_REGISTRY : accesses
    FnCallAgent --> Memory : owns
    MultiAgentHub --> Agent : orchestrates
```

**Sources:** [qwen_agent/agent.py:31-270](), [qwen_agent/agents/fncall_agent.py:27-121](), [qwen_agent/agents/assistant.py:81-150](), [qwen_agent/agents/react_chat.py:50-152]()

### Agent Class Hierarchy

| Agent Class | Purpose | Key Features | Use Case |
|-------------|---------|--------------|----------|
| `Agent` | Abstract base class | Core interface, LLM/tool integration | Base for all agents |
| `BasicAgent` | Minimal agent | Direct LLM pass-through | Simple chat without tools |
| `FnCallAgent` | Function-calling agent | Iterative tool execution loop, Memory integration | Tool-augmented workflows |
| `Assistant` | RAG-enabled agent | Knowledge retrieval, file processing | Document Q&A, knowledge-grounded responses |
| `ReActChat` | ReAct pattern agent | Text-based tool detection, structured prompting | Explicit reasoning chains |
| `MultiAgentHub` | Multi-agent orchestrator | Agent selection, group chat | Complex multi-step workflows |

**Sources:** [qwen_agent/agent.py:31-270](), [qwen_agent/agents/fncall_agent.py:27-121](), [qwen_agent/agents/assistant.py:81-150](), [qwen_agent/agents/react_chat.py:50-152]()

## Core Execution Pattern

All agents follow a two-level execution pattern: the public `run()` method handles type conversions and system message injection, while the abstract `_run()` method implements agent-specific logic.

```mermaid
sequenceDiagram
    participant User
    participant Agent_run as "Agent.run()"
    participant Agent_run_internal as "Agent._run()"
    participant LLM as "BaseChatModel"
    participant Tool as "BaseTool"
    
    User->>Agent_run: "run(messages, **kwargs)"
    activate Agent_run
    
    Note over Agent_run: "Convert dict → Message objects"
    Note over Agent_run: "Detect language (en/zh)"
    
    Agent_run->>Agent_run: "Insert system_message at index 0"
    
    Agent_run->>Agent_run_internal: "_run(messages, lang, **kwargs)"
    activate Agent_run_internal
    
    loop "Agent-specific workflow"
        Agent_run_internal->>LLM: "_call_llm(messages, functions)"
        activate LLM
        LLM-->>Agent_run_internal: "Stream Message chunks"
        deactivate LLM
        
        Agent_run_internal->>User: "yield partial response"
        
        opt "If tool call detected"
            Agent_run_internal->>Agent_run_internal: "_detect_tool(message)"
            Agent_run_internal->>Tool: "_call_tool(name, args)"
            activate Tool
            Tool-->>Agent_run_internal: "tool_result"
            deactivate Tool
            
            Note over Agent_run_internal: "Append FUNCTION message"
            Agent_run_internal->>User: "yield updated response"
        end
    end
    
    Agent_run_internal-->>Agent_run: "Final response"
    deactivate Agent_run_internal
    
    Note over Agent_run: "Convert Message → dict if needed"
    Agent_run-->>User: "Iterator of responses"
    deactivate Agent_run
```

**Sources:** [qwen_agent/agent.py:78-132](), [qwen_agent/agent.py:134-148]()

### The `run()` Method

The `run()` method ([qwen_agent/agent.py:78-132]()) provides a standardized entry point with several key responsibilities:

1. **Type Conversion**: Accepts both `dict` and `Message` objects, converting everything to `Message` internally
2. **Language Detection**: Automatically detects if messages contain Chinese using `has_chinese_messages()`
3. **System Message Injection**: Prepends or merges `system_message` into the first message if role is `SYSTEM`
4. **Response Streaming**: Yields partial responses as they become available
5. **Agent Name Assignment**: Sets the agent's name on outgoing messages if not already set

```python
# Example usage pattern
agent = FnCallAgent(llm={'model': 'qwen-turbo'}, function_list=['code_interpreter'])

# Can accept dict or Message objects
messages = [{'role': 'user', 'content': 'Calculate 123 * 456'}]

# Streaming responses
for response in agent.run(messages):
    print(response[-1]['content'])  # Print each chunk

# Or non-streaming
final_response = agent.run_nonstream(messages)
```

**Sources:** [qwen_agent/agent.py:71-76](), [qwen_agent/agent.py:78-132]()

### The `_run()` Method

The abstract `_run()` method ([qwen_agent/agent.py:134-148]()) must be implemented by each agent subclass to define its specific workflow. It receives normalized `Message` objects and must yield responses incrementally.

**Method Signature:**
```python
def _run(self, messages: List[Message], lang: str = 'en', **kwargs) -> Iterator[List[Message]]
```

Each agent type implements different workflows:

| Agent | `_run()` Implementation | Key Behavior |
|-------|------------------------|--------------|
| `BasicAgent` | Direct LLM call | No tools, single LLM interaction |
| `FnCallAgent` | Iterative loop with tool calls | Bounded by `MAX_LLM_CALL_PER_RUN` |
| `Assistant` | Knowledge retrieval + tool loop | Prepends RAG results before LLM |
| `ReActChat` | Text-based ReAct loop | Custom tool detection from text |

**Sources:** [qwen_agent/agent.py:134-148](), [qwen_agent/agent.py:265-269](), [qwen_agent/agents/fncall_agent.py:73-108](), [qwen_agent/agents/assistant.py:100-114](), [qwen_agent/agents/react_chat.py:73-108]()

## Agent-LLM-Tool Integration

Agents act as orchestrators between LLMs and tools, managing the flow of information and execution control.

```mermaid
graph TB
    subgraph "Agent Layer"
        Agent["Agent Instance"]
        function_map["function_map: Dict[str, BaseTool]"]
        llm_ref["llm: BaseChatModel"]
        system_message["system_message: str"]
    end
    
    subgraph "LLM Integration"
        call_llm["_call_llm(messages, functions)"]
        BaseChatModel["BaseChatModel.chat()"]
        preprocess["_preprocess_messages()"]
        postprocess["_postprocess_messages()"]
    end
    
    subgraph "Tool Integration"
        detect_tool["_detect_tool(message)"]
        call_tool["_call_tool(tool_name, args)"]
        init_tool["_init_tool(tool)"]
        TOOL_REGISTRY["TOOL_REGISTRY (global)"]
        BaseTool["BaseTool.call()"]
    end
    
    subgraph "Execution Flow"
        run["run()"]
        _run["_run() (abstract)"]
        response_stream["yield List[Message]"]
    end
    
    run --> _run
    _run --> call_llm
    _run --> detect_tool
    _run --> call_tool
    
    call_llm --> BaseChatModel
    BaseChatModel --> preprocess
    BaseChatModel --> postprocess
    
    detect_tool --> call_tool
    call_tool --> function_map
    function_map --> BaseTool
    
    init_tool --> TOOL_REGISTRY
    init_tool --> function_map
    
    Agent --> function_map
    Agent --> llm_ref
    Agent --> system_message
    
    llm_ref --> call_llm
    system_message --> run
    
    _run --> response_stream
```

**Sources:** [qwen_agent/agent.py:150-176](), [qwen_agent/agent.py:178-211](), [qwen_agent/agent.py:212-238](), [qwen_agent/agent.py:239-259]()

### LLM Interaction via `_call_llm()`

The `_call_llm()` method ([qwen_agent/agent.py:150-176]()) provides a standardized interface for agents to interact with LLMs:

**Key Features:**
- **Function Injection**: Automatically passes tool definitions to the LLM
- **Streaming Support**: Always streams responses for consistency across agent types
- **Configuration Merging**: Combines agent-level and call-level `extra_generate_cfg` settings
- **Preprocessing/Postprocessing**: Handled by the `BaseChatModel` implementation

```python
# Internal usage pattern
output_stream = self._call_llm(
    messages=messages,
    functions=[func.function for func in self.function_map.values()],
    extra_generate_cfg={'lang': lang, 'seed': seed}
)

for output in output_stream:
    yield output  # Stream responses to caller
```

**Sources:** [qwen_agent/agent.py:150-176]()

### Tool Management and Execution

Agents maintain a `function_map` dictionary ([qwen_agent/agent.py:62]()) that maps tool names to `BaseTool` instances. Tools are initialized during agent construction and can be specified in multiple formats.

#### Tool Initialization via `_init_tool()`

The `_init_tool()` method ([qwen_agent/agent.py:212-238]()) supports three tool specification formats:

1. **String Name**: `'code_interpreter'` → looked up in `TOOL_REGISTRY`
2. **Dict Configuration**: `{'name': 'code_interpreter', 'timeout': 10}` → custom parameters
3. **BaseTool Instance**: `CodeInterpreter(timeout=10)` → direct instantiation
4. **MCP Configuration**: `{'mcpServers': {...}}` → external tool servers

```python
# Example initialization patterns
agent = FnCallAgent(
    function_list=[
        'code_interpreter',  # String name
        {'name': 'doc_parser', 'max_pages': 100},  # Dict config
        CustomTool(),  # Direct instance
        {'mcpServers': {'weather': {...}}}  # MCP server
    ]
)
```

**Sources:** [qwen_agent/agent.py:212-238](), [qwen_agent/agent.py:62-65]()

#### Tool Execution via `_call_tool()`

The `_call_tool()` method ([qwen_agent/agent.py:178-211]()) handles tool invocation with error handling:

**Error Handling:**
- `ToolServiceError` and `DocParserError` are re-raised for retry logic
- Other exceptions are caught, logged, and returned as error messages
- Stack traces are included in error messages for debugging

**Return Types:**
- `str`: Simple text result
- `List[ContentItem]`: Multimodal results (text, images, files)
- `dict`: Automatically JSON-serialized with proper formatting

**Sources:** [qwen_agent/agent.py:178-211]()

### Tool Detection via `_detect_tool()`

The base `_detect_tool()` method ([qwen_agent/agent.py:239-259]()) parses structured function calls from LLM responses:

**Return Tuple:**
```python
(has_tool_call: bool, func_name: str, func_args: str, text: str)
```

- Extracts `function_call` from `Message.function_call` attribute
- Returns function name and arguments as strings
- Separates tool invocation from text content

**Note:** `ReActChat` overrides this method to parse text-based ReAct format instead of structured function calls ([qwen_agent/agents/react_chat.py:134-151]()).

**Sources:** [qwen_agent/agent.py:239-259](), [qwen_agent/agents/react_chat.py:134-151]()

## Agent Types Overview

The framework provides four specialized agent implementations, each optimized for different use cases.

### BasicAgent

The simplest agent that directly passes messages to the LLM without tool support.

**Implementation:** [qwen_agent/agent.py:263-269]()

**Use Case:** Pure conversational AI without tool augmentation

**Example:**
```python
basic_agent = BasicAgent(llm={'model': 'qwen-turbo'})
response = basic_agent.run_nonstream([{'role': 'user', 'content': 'Hello!'}])
```

**Sources:** [qwen_agent/agent.py:263-269]()

### FnCallAgent

A function-calling agent with an iterative tool execution loop. The core agent for tool-augmented workflows.

**Key Features:**
- Iterative loop bounded by `MAX_LLM_CALL_PER_RUN` (default: 8)
- Automatic file extraction and passing to tools
- Memory integration via `Memory` agent for file management
- Supports parallel tool calls in single response

**Execution Loop:**
1. Call LLM with function definitions
2. Detect tool calls in response
3. Execute tools and append `FUNCTION` messages
4. Repeat until no tool calls or iteration limit

**Detailed documentation:** See [Function-Calling Agents](#2.2)

**Sources:** [qwen_agent/agents/fncall_agent.py:27-121](), [qwen_agent/settings.py]() (for `MAX_LLM_CALL_PER_RUN`)

### Assistant

RAG-enabled agent that extends `FnCallAgent` with knowledge retrieval capabilities. Uses the `Memory` agent to retrieve relevant information from files before each LLM call.

**Key Features:**
- Knowledge retrieval from uploaded files
- Automatic knowledge formatting and injection into system prompt
- Configurable RAG parameters via `rag_cfg`
- Supports external knowledge strings

**Knowledge Injection:**
- Retrieved knowledge formatted as source + content snippets
- Prepended to system message using language-specific templates
- Formatted as markdown with collapsible sections

**Detailed documentation:** See [Assistant & RAG System](#2.3)

**Sources:** [qwen_agent/agents/assistant.py:81-150]()

### ReActChat

Agent using the ReAct (Reasoning + Acting) prompting pattern with text-based tool detection.

**Key Features:**
- Text-based tool invocation format (Action/Action Input/Observation)
- Custom `_detect_tool()` implementation parsing text structure
- Stop sequences to prevent LLM from generating observations
- Explicit reasoning chains visible in output

**ReAct Format:**
```
Thought: [reasoning about what to do]
Action: [tool name]
Action Input: [tool arguments]
Observation: [tool result]
```

**Detailed documentation:** See [ReActChat Agent](#2.4)

**Sources:** [qwen_agent/agents/react_chat.py:50-152]()

### MultiAgentHub

Orchestrates multiple agents in group chat scenarios with agent selection mechanisms.

**Detailed documentation:** See [Multi-Agent Coordination](#2.5)

## Initialization and Configuration

Agents are initialized with several common parameters that control their behavior.

### Common Initialization Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `function_list` | `List[Union[str, Dict, BaseTool]]` | Tools available to the agent | `None` |
| `llm` | `Union[Dict, BaseChatModel]` | LLM configuration or instance | Required |
| `system_message` | `str` | System prompt prepended to messages | `DEFAULT_SYSTEM_MESSAGE` |
| `name` | `str` | Agent name (used in multi-agent) | `None` |
| `description` | `str` | Agent description (for agent selection) | `None` |
| `files` | `List[str]` | Initial files for RAG (FnCallAgent+) | `None` |

**Sources:** [qwen_agent/agent.py:38-54](), [qwen_agent/agents/fncall_agent.py:30-71]()

### LLM Configuration

The `llm` parameter accepts either a dict configuration or a `BaseChatModel` instance:

**Dict Configuration:**
```python
llm = {
    'model': 'qwen-turbo',  # Model name
    'api_key': 'your-api-key',  # Optional if env var set
    'model_server': 'https://api.example.com',  # Optional
    'model_type': 'qwen_dashscope',  # Optional, auto-detected
    'generate_cfg': {  # Optional generation parameters
        'max_tokens': 2000,
        'temperature': 0.7
    }
}

agent = FnCallAgent(llm=llm, function_list=['code_interpreter'])
```

**Direct Instance:**
```python
from qwen_agent.llm import get_chat_model

llm_instance = get_chat_model({'model': 'qwen-turbo'})
agent = FnCallAgent(llm=llm_instance, function_list=['code_interpreter'])
```

For detailed LLM configuration options, see [LLM Integration](#3) and [Configuration Guide](#7.3).

**Sources:** [qwen_agent/agent.py:38-59](), [qwen_agent/llm/__init__.py]()

### Memory Integration in FnCallAgent

`FnCallAgent` and its subclasses automatically create a `Memory` agent ([qwen_agent/agents/fncall_agent.py:56-71]()) for file management:

**Special Case Handling:**
- For QwQ, QvQ, and Qwen3 models: Uses `qwen-turbo` for memory operations
- Reason: These models may have different characteristics for document processing
- For DashScope QwQ/QvQ/Qwen3: Explicit configuration with `max_input_tokens: 30000`
- For other models: Reuses the agent's LLM instance

**Memory Responsibilities:**
- File parsing and indexing
- Knowledge retrieval for RAG
- File URL management
- Caching of processed documents

**Sources:** [qwen_agent/agents/fncall_agent.py:56-71]()

## Message Processing Pipeline

The agent system processes messages through multiple stages, from raw input to final response.

```mermaid
flowchart TD
    Input["User Input:<br/>List[Union[Dict, Message]]"]
    
    TypeConv["run() Type Conversion"]
    LangDetect["Language Detection"]
    SysMsg["System Message Injection"]
    
    RunImpl["_run() Implementation"]
    
    LLMCall["_call_llm()"]
    LLMPrep["LLM: _preprocess_messages()"]
    LLMExec["LLM: generate response"]
    LLMPost["LLM: _postprocess_messages()"]
    
    ToolDetect["_detect_tool()"]
    ToolExec{"Tool call<br/>detected?"}
    CallTool["_call_tool()"]
    AppendFn["Append FUNCTION message"]
    
    YieldResp["yield partial response"]
    CheckLoop{"num_llm_calls_available<br/>> 0?"}
    
    FinalResp["Final Response:<br/>List[Message]"]
    ReturnConv["Convert to dict if needed"]
    Output["Iterator[List[Message/Dict]]"]
    
    Input --> TypeConv
    TypeConv --> LangDetect
    LangDetect --> SysMsg
    SysMsg --> RunImpl
    
    RunImpl --> LLMCall
    LLMCall --> LLMPrep
    LLMPrep --> LLMExec
    LLMExec --> LLMPost
    LLMPost --> YieldResp
    
    YieldResp --> ToolDetect
    ToolDetect --> ToolExec
    
    ToolExec -->|Yes| CallTool
    CallTool --> AppendFn
    AppendFn --> YieldResp
    AppendFn --> CheckLoop
    
    ToolExec -->|No| FinalResp
    CheckLoop -->|Yes| LLMCall
    CheckLoop -->|No| FinalResp
    
    FinalResp --> ReturnConv
    ReturnConv --> Output
```

**Sources:** [qwen_agent/agent.py:78-132](), [qwen_agent/agent.py:134-148](), [qwen_agent/agents/fncall_agent.py:73-108]()

### Message Normalization

The `run()` method normalizes all incoming messages to `Message` objects:

**Handled Cases:**
1. Empty message list → sets return type to `'message'`
2. All dicts → returns dicts (preserves input format)
3. Mix of dicts and `Message` → converts all to `Message`, returns `Message`
4. All `Message` → returns `Message`

**Type Preservation Logic:**
```python
_return_message_type = 'dict'  # Default to dict output

if not messages:
    _return_message_type = 'message'
    
for msg in messages:
    if isinstance(msg, dict):
        new_messages.append(Message(**msg))
    else:
        new_messages.append(msg)
        _return_message_type = 'message'  # Fallback to Message if any Message input
```

**Sources:** [qwen_agent/agent.py:91-102]()

### System Message Handling

System messages are handled specially to ensure agent instructions are always present:

**Case 1: No System Message**
```python
# Insert system_message at index 0
if not new_messages or new_messages[0][ROLE] != SYSTEM:
    new_messages.insert(0, Message(role=SYSTEM, content=self.system_message))
```

**Case 2: Existing System Message**
```python
# Merge with existing system message
if new_messages[0][ROLE] == SYSTEM:
    if isinstance(new_messages[0][CONTENT], str):
        new_messages[0][CONTENT] = self.system_message + '\n\n' + new_messages[0][CONTENT]
    else:  # List of ContentItems
        new_messages[0][CONTENT] = [
            ContentItem(text=self.system_message + '\n\n')
        ] + new_messages[0][CONTENT]
```

**Sources:** [qwen_agent/agent.py:110-122]()

### Iteration Control

`FnCallAgent` and its subclasses use `MAX_LLM_CALL_PER_RUN` to prevent infinite loops:

**Default Value:** 8 iterations ([qwen_agent/settings.py]())

**Mechanism:**
```python
num_llm_calls_available = MAX_LLM_CALL_PER_RUN

while True and num_llm_calls_available > 0:
    num_llm_calls_available -= 1
    
    # Call LLM and tools
    # ...
    
    if not used_any_tool:
        break  # Exit if no tool calls
```

**Purpose:**
- Prevents infinite tool-calling loops
- Ensures bounded execution time
- Allows multiple reasoning-action cycles

**Sources:** [qwen_agent/agents/fncall_agent.py:75-108](), [qwen_agent/settings.py]()

## File Handling in Agents

Agents that support file-based operations extract files from messages and pass them to tools.

### File Extraction

`FnCallAgent._call_tool()` checks if a tool requires file access and extracts files from messages:

```python
if self.function_map[tool_name].file_access:
    # Extract files from all messages in the conversation
    files = extract_files_from_messages(kwargs['messages'], include_images=True)
    
    # Add system files from Memory agent
    files += self.mem.system_files
    
    # Pass files to tool
    return super()._call_tool(tool_name, tool_args, files=files, **kwargs)
```

**File Sources:**
1. **Message Content**: Files attached to user messages
2. **System Files**: Files managed by the `Memory` agent (`self.mem.system_files`)
3. **Images**: Optionally included with `include_images=True`

**Tools with File Access:**
- `CodeInterpreter`: Accesses uploaded files for code execution
- `DocParser`: Parses document files
- `Retrieval`: Performs RAG on document corpus
- Custom tools inheriting from `BaseToolWithFileAccess`

**Sources:** [qwen_agent/agents/fncall_agent.py:110-120](), [qwen_agent/utils/utils.py]() (for `extract_files_from_messages`)

---

This document provides an overview of the agent system architecture. For detailed information about specific agent types and their workflows, refer to the sub-pages:
- [Agent Base Classes](#2.1) - Deep dive into `Agent` and `BasicAgent`
- [Function-Calling Agents](#2.2) - `FnCallAgent` iteration loop and tool execution
- [Assistant & RAG System](#2.3) - Knowledge retrieval and RAG workflows
- [ReActChat Agent](#2.4) - ReAct prompting and text-based tool detection
- [Multi-Agent Coordination](#2.5) - `MultiAgentHub` and agent orchestration

---

# Page: Agent Base Classes

# Agent Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/agents/assistant.py](qwen_agent/agents/assistant.py)
- [qwen_agent/agents/fncall_agent.py](qwen_agent/agents/fncall_agent.py)
- [qwen_agent/agents/react_chat.py](qwen_agent/agents/react_chat.py)

</details>



This document covers the foundational agent classes in the Qwen-Agent framework. It explains the `Agent` abstract base class and the `BasicAgent` implementation, including their initialization, core interfaces for LLM interaction (`_call_llm`), tool execution (`_call_tool`), and the execution pipeline (`run` and `_run` methods).

For information about function-calling agents that extend these base classes with tool execution loops, see [Function-Calling Agents](#2.2). For details on how agents integrate with LLMs and function calling prompts, see [LLM Abstraction Layer](#3.1) and [Function Calling System](#3.4).

## Overview

The agent system is built on two core classes defined in [qwen_agent/agent.py:31-269]():

| Class | Type | Purpose |
|-------|------|---------|
| `Agent` | Abstract Base Class | Defines the interface all agents must implement, including LLM and tool integration points |
| `BasicAgent` | Concrete Implementation | Simplest agent that only calls LLM without tools or custom workflows |

**Sources:** [qwen_agent/agent.py:31-269]()

## Agent Class Hierarchy

```mermaid
classDiagram
    class Agent {
        <<abstract>>
        +llm: BaseChatModel
        +function_map: dict
        +system_message: str
        +name: str
        +description: str
        +extra_generate_cfg: dict
        +__init__(function_list, llm, system_message, name, description)
        +run(messages) Iterator~List~Message~~
        +run_nonstream(messages) List~Message~
        -_run(messages, lang)* Iterator~List~Message~~
        -_call_llm(messages, functions, stream) Iterator~List~Message~~
        -_call_tool(tool_name, tool_args) Union~str, List~ContentItem~~
        -_init_tool(tool)
        -_detect_tool(message) Tuple
    }
    
    class BasicAgent {
        -_run(messages, lang) Iterator~List~Message~~
    }
    
    class FnCallAgent {
        -_run(messages, lang) Iterator~List~Message~~
    }
    
    class Assistant {
        +mem: Memory
        -_run(messages, lang, knowledge) Iterator~List~Message~~
        -_prepend_knowledge_prompt(messages, lang, knowledge) List~Message~
    }
    
    class ReActChat {
        -_run(messages, lang) Iterator~List~Message~~
    }
    
    Agent <|-- BasicAgent : implements _run
    Agent <|-- FnCallAgent : implements _run
    FnCallAgent <|-- Assistant : extends with RAG
    FnCallAgent <|-- ReActChat : extends with ReAct
    
    Agent --o BaseChatModel : uses
    Agent --o BaseTool : manages via function_map
```

**Figure 1: Agent Class Hierarchy** - Shows inheritance relationships and key attributes/methods. The abstract `_run` method (marked with *) must be implemented by all subclasses.

**Sources:** [qwen_agent/agent.py:31-260](), [qwen_agent/agent.py:263-269](), [qwen_agent/agents/assistant.py:81-149]()

## Agent Abstract Base Class

### Initialization Parameters

The `Agent.__init__` method [qwen_agent/agent.py:38-69]() accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `function_list` | `Optional[List[Union[str, Dict, BaseTool]]]` | Tools available to the agent. Can be tool names (e.g., `'code_interpreter'`), configuration dicts (e.g., `{'name': 'code_interpreter', 'timeout': 10}`), or tool instances |
| `llm` | `Optional[Union[dict, BaseChatModel]]` | LLM configuration dict (with `model`, `api_key`, `model_server` keys) or instantiated `BaseChatModel` object |
| `system_message` | `Optional[str]` | System prompt injected into conversations. Defaults to `DEFAULT_SYSTEM_MESSAGE` |
| `name` | `Optional[str]` | Agent name, used for multi-agent scenarios and response attribution |
| `description` | `Optional[str]` | Agent description, used when this agent is called as a tool by another agent |

**Sources:** [qwen_agent/agent.py:38-55]()

### Key Attributes

After initialization, the `Agent` class maintains these core attributes [qwen_agent/agent.py:56-69]():

| Attribute | Type | Description |
|-----------|------|-------------|
| `self.llm` | `BaseChatModel` | LLM instance created via `get_chat_model()` if dict was provided |
| `self.function_map` | `Dict[str, BaseTool]` | Maps tool names to instantiated tool objects |
| `self.system_message` | `str` | System prompt for the agent |
| `self.name` | `str` | Agent identifier |
| `self.description` | `str` | Agent description |
| `self.extra_generate_cfg` | `dict` | Additional generation parameters for LLM calls |

**Sources:** [qwen_agent/agent.py:56-69]()

### Initialization Flow

```mermaid
flowchart TD
    Init["Agent.__init__()"] --> CheckLLM{"llm is dict?"}
    CheckLLM -->|Yes| GetChatModel["llm = get_chat_model(llm)"]
    CheckLLM -->|No| UseLLM["llm = provided object"]
    GetChatModel --> SetAttrs["Set self.llm, self.extra_generate_cfg"]
    UseLLM --> SetAttrs
    
    SetAttrs --> InitFunctionMap["self.function_map = {}"]
    InitFunctionMap --> CheckTools{"function_list provided?"}
    
    CheckTools -->|Yes| LoopTools["For each tool in function_list"]
    CheckTools -->|No| SetSystem
    
    LoopTools --> InitTool["self._init_tool(tool)"]
    InitTool --> AddToMap["Add to self.function_map"]
    AddToMap --> LoopTools
    
    LoopTools --> SetSystem["Set system_message, name, description"]
    SetSystem --> Done["Initialization Complete"]
    
    InitTool --> CheckType{"tool type?"}
    CheckType -->|"BaseTool instance"| DirectAdd["function_map[tool.name] = tool"]
    CheckType -->|"Dict with mcpServers"| MCPInit["MCPManager().initConfig(tool)"]
    CheckType -->|"str or dict"| RegistryLookup["TOOL_REGISTRY[tool_name](tool_cfg)"]
    
    MCPInit --> DirectAdd
    RegistryLookup --> DirectAdd
```

**Figure 2: Agent Initialization Flow** - Shows how LLM and tools are configured during `__init__`. The `_init_tool` method handles three tool input formats: direct instances, MCP configurations, and registry lookups.

**Sources:** [qwen_agent/agent.py:38-69](), [qwen_agent/agent.py:212-237]()

## Core Execution Interface

### The run Method

The public `run` method [qwen_agent/agent.py:78-131]() provides a standardized interface for message processing:

```mermaid
sequenceDiagram
    participant User
    participant run as "Agent.run()"
    participant normalize as "Message Normalization"
    participant lang as "Language Detection"
    participant system as "System Message Injection"
    participant _run as "Agent._run()"
    participant stream as "Response Streaming"
    
    User->>run: messages (List[Union[Dict, Message]])
    run->>run: Deep copy messages
    run->>normalize: Convert dicts to Message objects
    normalize-->>run: new_messages (List[Message])
    
    run->>lang: has_chinese_messages(new_messages)
    lang-->>run: Set kwargs['lang'] = 'en' or 'zh'
    
    run->>system: Check if system message needed
    alt "No system message in messages"
        system->>system: Insert Message(role=SYSTEM, content=system_message)
    else "System message exists"
        system->>system: Prepend self.system_message to existing
    end
    system-->>run: Updated new_messages
    
    run->>_run: _run(new_messages, **kwargs)
    
    loop "For each response chunk"
        _run-->>stream: Yield List[Message]
        stream->>stream: Set response.name if missing
        stream->>stream: Convert to dict if input was dict
        stream-->>User: Yield formatted response
    end
```

**Figure 3: run() Method Execution Pipeline** - The `run` method normalizes input, detects language, injects system messages, delegates to `_run`, and formats output while preserving streaming behavior.

**Key responsibilities of `run` [qwen_agent/agent.py:78-131]():**

1. **Type Normalization** [lines 91-102](): Converts dict inputs to `Message` objects while tracking whether output should be dicts or Messages
2. **Language Detection** [lines 104-108](): Uses `has_chinese_messages()` to set `lang` parameter
3. **System Message Injection** [lines 110-122](): Prepends or merges `self.system_message` into the conversation
4. **Response Attribution** [lines 125-127](): Sets `response.name` to `self.name` if not already set
5. **Type Conversion** [lines 128-131](): Converts output back to dicts if all inputs were dicts

**Sources:** [qwen_agent/agent.py:78-131]()

### The _run Method (Abstract)

The `_run` method [qwen_agent/agent.py:133-148]() is the core abstraction that each agent subclass must implement:

```python
@abstractmethod
def _run(self, messages: List[Message], lang: str = 'en', **kwargs) -> Iterator[List[Message]]:
    """Return one response generator based on the received messages.
    
    The workflow for an agent to generate a reply.
    Each agent subclass needs to implement this method.
    """
    raise NotImplementedError
```

This method defines the agent's unique execution logic:
- **Input:** Normalized `List[Message]` with system message already injected
- **Output:** Iterator yielding `List[Message]` (supports streaming)
- **Parameters:** `lang` for language-specific prompting, plus agent-specific kwargs

**Sources:** [qwen_agent/agent.py:133-148]()

### The run_nonstream Convenience Method

The `run_nonstream` method [qwen_agent/agent.py:71-76]() provides a synchronous interface:

```python
def run_nonstream(self, messages: List[Union[Dict, Message]], **kwargs) -> Union[List[Message], List[Dict]]:
    """Same as self.run, but with stream=False,
    meaning it returns the complete response directly
    instead of streaming the response incrementally."""
    *_, last_responses = self.run(messages, **kwargs)
    return last_responses
```

This exhausts the `run()` iterator and returns only the final response.

**Sources:** [qwen_agent/agent.py:71-76]()

## LLM Integration Interface

### The _call_llm Method

The `_call_llm` method [qwen_agent/agent.py:150-176]() provides the interface for agents to interact with LLMs:

```python
def _call_llm(
    self,
    messages: List[Message],
    functions: Optional[List[Dict]] = None,
    stream: bool = True,
    extra_generate_cfg: Optional[dict] = None,
) -> Iterator[List[Message]]:
    """The interface of calling LLM for the agent.
    
    We prepend the system_message of this agent to the messages, and call LLM.
    """
    return self.llm.chat(messages=messages,
                         functions=functions,
                         stream=stream,
                         extra_generate_cfg=merge_generate_cfgs(
                             base_generate_cfg=self.extra_generate_cfg,
                             new_generate_cfg=extra_generate_cfg,
                         ))
```

**Method characteristics:**

| Aspect | Details |
|--------|---------|
| **Purpose** | Delegates to `self.llm.chat()` with configuration merging |
| **Streaming** | Defaults to `stream=True` for consistency across agents |
| **Configuration** | Merges `self.extra_generate_cfg` with method-level `extra_generate_cfg` |
| **Functions** | Optional tool/function definitions for function-calling models |

**Configuration merging via `merge_generate_cfgs()` [qwen_agent/agent.py:173-175]():**
- Base config: `self.extra_generate_cfg` (set during initialization)
- New config: `extra_generate_cfg` parameter
- Result: New config overrides base config values

**Sources:** [qwen_agent/agent.py:150-176]()

## Tool Integration Interface

### Tool Initialization: _init_tool Method

The `_init_tool` method [qwen_agent/agent.py:212-237]() handles three tool input formats:

```mermaid
flowchart TD
    Start["_init_tool(tool)"] --> CheckType{"Check tool type"}
    
    CheckType -->|"isinstance(tool, BaseTool)"| DirectInstance
    CheckType -->|"isinstance(tool, dict) and 'mcpServers' in tool"| MCPConfig
    CheckType -->|"str or dict without mcpServers"| RegistryLookup
    
    DirectInstance["Extract tool.name"] --> CheckDuplicate1{"tool_name in function_map?"}
    CheckDuplicate1 -->|Yes| Warn1["logger.warning('Repeatedly adding tool')"]
    CheckDuplicate1 -->|No| AddDirect
    Warn1 --> AddDirect["function_map[tool_name] = tool"]
    
    MCPConfig["MCPManager().initConfig(tool)"] --> MCPTools["Get list of MCP tools"]
    MCPTools --> LoopMCP["For each MCP tool"]
    LoopMCP --> CheckDuplicate2{"tool_name in function_map?"}
    CheckDuplicate2 -->|Yes| Warn2["logger.warning('Repeatedly adding tool')"]
    CheckDuplicate2 -->|No| AddMCP
    Warn2 --> AddMCP["function_map[tool_name] = tool"]
    AddMCP --> LoopMCP
    
    RegistryLookup --> ParseInput{"Parse input"}
    ParseInput -->|"dict"| ExtractDict["tool_name = tool['name']<br/>tool_cfg = tool"]
    ParseInput -->|"str"| ExtractStr["tool_name = tool<br/>tool_cfg = None"]
    ExtractDict --> CheckRegistry
    ExtractStr --> CheckRegistry{"tool_name in TOOL_REGISTRY?"}
    
    CheckRegistry -->|No| RaiseError["raise ValueError('Tool not registered')"]
    CheckRegistry -->|Yes| CheckDuplicate3{"tool_name in function_map?"}
    CheckDuplicate3 -->|Yes| Warn3["logger.warning('Repeatedly adding tool')"]
    CheckDuplicate3 -->|No| Instantiate
    Warn3 --> Instantiate["function_map[tool_name] = TOOL_REGISTRY[tool_name](tool_cfg)"]
    
    AddDirect --> Done["Tool initialized"]
    LoopMCP --> Done
    Instantiate --> Done
    RaiseError --> End["Error"]
```

**Figure 4: Tool Initialization Logic** - The `_init_tool` method supports three input formats: direct `BaseTool` instances, MCP server configurations, and registry lookups by name or config dict.

**Input format examples:**

```python
# Format 1: String (registry lookup)
agent = Agent(function_list=['code_interpreter'])

# Format 2: Dict with config (registry lookup with params)
agent = Agent(function_list=[{'name': 'code_interpreter', 'timeout': 10}])

# Format 3: BaseTool instance
from qwen_agent.tools import CodeInterpreter
agent = Agent(function_list=[CodeInterpreter(cfg={'timeout': 10})])

# Format 4: MCP server configuration
agent = Agent(function_list=[{
    'mcpServers': {
        'filesystem': {
            'command': 'npx',
            'args': ['-y', '@modelcontextprotocol/server-filesystem', '/path']
        }
    }
}])
```

**Sources:** [qwen_agent/agent.py:212-237](), [qwen_agent/tools/base.py:44-59]()

### Tool Execution: _call_tool Method

The `_call_tool` method [qwen_agent/agent.py:178-210]() executes tools with error handling:

```python
def _call_tool(self, tool_name: str, tool_args: Union[str, dict] = '{}', **kwargs) -> Union[str, List[ContentItem]]:
    """The interface of calling tools for the agent.
    
    Args:
        tool_name: The name of one tool.
        tool_args: Model generated or user given tool parameters.
        
    Returns:
        The output of tools.
    """
    if tool_name not in self.function_map:
        return f'Tool {tool_name} does not exists.'
    tool = self.function_map[tool_name]
    try:
        tool_result = tool.call(tool_args, **kwargs)
    except (ToolServiceError, DocParserError) as ex:
        raise ex
    except Exception as ex:
        # Format detailed error message with traceback
        exception_type = type(ex).__name__
        exception_message = str(ex)
        traceback_info = ''.join(traceback.format_tb(ex.__traceback__))
        error_message = f'An error occurred when calling tool `{tool_name}`:\n' \
                        f'{exception_type}: {exception_message}\n' \
                        f'Traceback:\n{traceback_info}'
        logger.warning(error_message)
        return error_message
        
    # Format output based on type
    if isinstance(tool_result, str):
        return tool_result
    elif isinstance(tool_result, list) and all(isinstance(item, ContentItem) for item in tool_result):
        return tool_result  # multimodal tool results
    else:
        return json.dumps(tool_result, ensure_ascii=False, indent=4)
```

**Error handling strategy [qwen_agent/agent.py:191-203]():**

| Exception Type | Handling |
|----------------|----------|
| `ToolServiceError` | Re-raised (critical service errors) |
| `DocParserError` | Re-raised (document parsing failures) |
| Other exceptions | Caught, logged, and returned as formatted error message to LLM |

**Output formatting [qwen_agent/agent.py:205-210]():**
- Strings returned as-is
- Lists of `ContentItem` returned as-is (multimodal support)
- Other objects JSON-serialized with proper formatting

**Sources:** [qwen_agent/agent.py:178-210]()

### Tool Detection: _detect_tool Method

The `_detect_tool` method [qwen_agent/agent.py:239-259]() extracts function call information from LLM responses:

```python
def _detect_tool(self, message: Message) -> Tuple[bool, str, str, str]:
    """A built-in tool call detection for func_call format message.
    
    Args:
        message: one message generated by LLM.
        
    Returns:
        Need to call tool or not, tool name, tool args, text replies.
    """
    func_name = None
    func_args = None
    
    if message.function_call:
        func_call = message.function_call
        func_name = func_call.name
        func_args = func_call.arguments
    text = message.content
    if not text:
        text = ''
        
    return (func_name is not None), func_name, func_args, text
```

**Return tuple structure:**

| Position | Type | Description |
|----------|------|-------------|
| 0 | `bool` | `True` if function call detected, `False` otherwise |
| 1 | `str` | Function/tool name (or `None`) |
| 2 | `str` | Function arguments as string (or `None`) |
| 3 | `str` | Text content from the message (empty string if no text) |

This method checks if the `message.function_call` attribute is populated, which follows the OpenAI function calling schema (see [Function Calling System](#3.4) for details on how this is populated).

**Sources:** [qwen_agent/agent.py:239-259]()

## BasicAgent Implementation

`BasicAgent` [qwen_agent/agent.py:263-269]() is the simplest concrete agent implementation:

```python
class BasicAgent(Agent):

    def _run(self, messages: List[Message], lang: str = 'en', **kwargs) -> Iterator[List[Message]]:
        extra_generate_cfg = {'lang': lang}
        if kwargs.get('seed') is not None:
            extra_generate_cfg['seed'] = kwargs['seed']
        return self._call_llm(messages, extra_generate_cfg=extra_generate_cfg)
```

**Characteristics:**

| Aspect | Details |
|--------|---------|
| **Workflow** | Directly passes messages to LLM via `_call_llm` |
| **Tools** | Does not use tools (even if `function_list` is provided) |
| **Configuration** | Passes `lang` parameter and optional `seed` to LLM |
| **Use Case** | Pure LLM interaction without tool augmentation |

The `BasicAgent` demonstrates the minimal `_run` implementation: configure LLM parameters and call `_call_llm()`. More sophisticated agents (see [Function-Calling Agents](#2.2)) implement iterative tool execution loops.

**Sources:** [qwen_agent/agent.py:263-269]()

## Complete Agent Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant Agent as "Agent Instance"
    participant run as "run() method"
    participant _run as "_run() method<br/>(subclass implementation)"
    participant _call_llm as "_call_llm() method"
    participant LLM as "self.llm (BaseChatModel)"
    participant _detect_tool as "_detect_tool() method"
    participant _call_tool as "_call_tool() method"
    participant Tool as "Tool Instance"
    
    User->>Agent: agent = Agent(function_list, llm, system_message)
    Agent->>Agent: _init_tool() for each tool → populate function_map
    Agent->>Agent: get_chat_model(llm) → initialize self.llm
    
    User->>run: run(messages=[{role: user, content: ...}])
    run->>run: Normalize dicts to Message objects
    run->>run: Detect language → set lang='en' or 'zh'
    run->>run: Inject/merge system_message
    
    run->>_run: _run(normalized_messages, lang, **kwargs)
    Note over _run: Subclass-specific workflow starts
    
    _run->>_call_llm: _call_llm(messages, functions, extra_generate_cfg)
    _call_llm->>LLM: self.llm.chat(messages, functions, stream=True)
    LLM-->>_call_llm: Yield Message chunks (streaming)
    _call_llm-->>_run: Yield Message chunks
    
    _run->>_detect_tool: _detect_tool(message)
    _detect_tool-->>_run: (has_tool_call, tool_name, tool_args, text)
    
    alt "Tool call detected"
        _run->>_call_tool: _call_tool(tool_name, tool_args)
        _call_tool->>_call_tool: Validate tool_name in function_map
        _call_tool->>Tool: self.function_map[tool_name].call(tool_args)
        Tool-->>_call_tool: Tool result (str or List[ContentItem])
        _call_tool->>_call_tool: Format result (JSON if needed)
        _call_tool-->>_run: Return formatted result
        _run->>_run: Append FUNCTION message to conversation
        Note over _run: Loop back to call LLM again with tool result
    else "No tool call"
        _run-->>run: Yield final message(s)
    end
    
    run->>run: Set response.name = self.name if missing
    run->>run: Convert to dict if input was all dicts
    run-->>User: Yield formatted responses (streaming)
```

**Figure 5: Complete Agent Interaction Flow** - Shows the full lifecycle from initialization through message processing, LLM interaction, tool execution, and response streaming. The diagram uses actual method names (`_run`, `_call_llm`, `_detect_tool`, `_call_tool`) to map to code entities.

**Sources:** [qwen_agent/agent.py:31-269]()

## Method Summary Table

| Method | Visibility | Return Type | Purpose |
|--------|------------|-------------|---------|
| `__init__` | Public | `None` | Initialize agent with LLM, tools, and configuration |
| `run` | Public | `Iterator[List[Message]]` | Public interface with type normalization and system message injection |
| `run_nonstream` | Public | `List[Message]` | Convenience method for synchronous (non-streaming) execution |
| `_run` | Protected (Abstract) | `Iterator[List[Message]]` | Core execution logic implemented by each agent subclass |
| `_call_llm` | Protected | `Iterator[List[Message]]` | Interface for LLM interaction with configuration merging |
| `_call_tool` | Protected | `Union[str, List[ContentItem]]` | Interface for tool execution with error handling |
| `_init_tool` | Protected | `None` | Add tool to `function_map` from various input formats |
| `_detect_tool` | Protected | `Tuple[bool, str, str, str]` | Extract function call information from LLM response |

**Sources:** [qwen_agent/agent.py:31-269]()

## Key Design Patterns

### Abstract Method Pattern
The `Agent` class uses Python's `ABC` and `@abstractmethod` [qwen_agent/agent.py:18,133]() to enforce that subclasses implement `_run`, ensuring consistent interface while allowing diverse execution strategies.

### Template Method Pattern
The `run` method [qwen_agent/agent.py:78-131]() implements the template method pattern: it handles common preprocessing (type conversion, language detection, system message injection) and postprocessing (name attribution, type conversion), while delegating the core logic to the abstract `_run` method.

### Registry Pattern
Tool initialization [qwen_agent/agent.py:212-237]() leverages the global `TOOL_REGISTRY` [qwen_agent/tools/base.py:24]() to dynamically instantiate tools by name, supporting loose coupling between agents and tool implementations.

### Streaming Iterator Pattern
All agent methods return iterators yielding `List[Message]`, enabling streaming responses even when the underlying workflow involves multiple LLM calls and tool executions. This provides real-time feedback to users.

**Sources:** [qwen_agent/agent.py:31-269](), [qwen_agent/tools/base.py:24]()

---

# Page: Function-Calling Agents

# Function-Calling Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/agents/assistant.py](qwen_agent/agents/assistant.py)
- [qwen_agent/agents/fncall_agent.py](qwen_agent/agents/fncall_agent.py)
- [qwen_agent/agents/react_chat.py](qwen_agent/agents/react_chat.py)

</details>



This document covers the function-calling agent implementations in Qwen-Agent, specifically `FnCallAgent` and `ReActChat`. These agents extend the base `Agent` class to provide tool execution capabilities with different prompting strategies. For information about the base agent classes, see page 2.1. For RAG-enhanced agents that build on these classes, see page 2.3.

## Overview

Function-calling agents enable LLMs to interact with external tools by detecting function calls in LLM responses and executing them. Qwen-Agent provides two main implementations:

| Agent Class | File | Prompting Strategy | Use Case |
|-------------|------|-------------------|----------|
| `FnCallAgent` | [qwen_agent/agents/fncall_agent.py]() | Native function calling | General-purpose tool use with native LLM function call support |
| `ReActChat` | [qwen_agent/agents/react_chat.py]() | ReAct text format | Structured reasoning with explicit thought/action separation |

**Function-Calling Agent Hierarchy:**

```mermaid
graph TD
    Agent["Agent<br/>(abstract base)"]
    FnCallAgent["FnCallAgent<br/>qwen_agent/agents/fncall_agent.py"]
    ReActChat["ReActChat<br/>qwen_agent/agents/react_chat.py"]
    
    Agent --> FnCallAgent
    FnCallAgent --> ReActChat
    
    Agent -.-> "_run() abstract method"
    Agent -.-> "_call_llm() base implementation"
    Agent -.-> "_call_tool() base implementation"
    
    FnCallAgent -.-> "Memory integration"
    FnCallAgent -.-> "Function call loop"
    FnCallAgent -.-> "File access handling"
    
    ReActChat -.-> "ReAct prompt formatting"
    ReActChat -.-> "Text-based tool detection"
    ReActChat -.-> "Thought/Action parsing"
```

Sources: [qwen_agent/agents/fncall_agent.py:27-121](), [qwen_agent/agents/react_chat.py:50-152]()

## FnCallAgent Implementation

The `FnCallAgent` class provides a general-purpose function-calling agent that uses the LLM's native function calling capabilities. It integrates with the `Memory` agent for file management and implements an iterative tool execution loop.

### Initialization and Memory Integration

```mermaid
graph LR
    Init["FnCallAgent.__init__"]
    Params["function_list<br/>llm<br/>system_message<br/>files"]
    MemorySetup["Memory Agent Setup"]
    MemLLM["Memory LLM Selection"]
    
    Params --> Init
    Init --> MemorySetup
    MemorySetup --> MemLLM
    
    MemLLM -->|"QwQ/QVQ/Qwen3"| QwenTurbo["qwen-turbo"]
    MemLLM -->|"Other models"| SameLLM["Same as agent LLM"]
    
    QwenTurbo --> MemInstance["Memory instance"]
    SameLLM --> MemInstance
    
    MemInstance --> Init
```

The initialization process includes special handling for memory LLM selection [qwen_agent/agents/fncall_agent.py:56-71]():

**Key parameters:**
- `function_list`: List of tool names, configurations, or `BaseTool` objects
- `llm`: LLM configuration dictionary or `BaseChatModel` instance
- `system_message`: System prompt for the LLM
- `files`: Initial file URLs for the agent's knowledge base

**Memory LLM logic:**
- For QwQ/QVQ/Qwen3 models with DashScope, uses `qwen-turbo` for memory operations [qwen_agent/agents/fncall_agent.py:58-66]()
- For other models, reuses the agent's LLM [qwen_agent/agents/fncall_agent.py:70]()
- Creates `Memory` instance with selected LLM [qwen_agent/agents/fncall_agent.py:71]()

Sources: [qwen_agent/agents/fncall_agent.py:30-71]()

### Tool Execution Loop

The `_run` method implements the core function-calling loop, iteratively calling the LLM and executing tools until a final response is generated.

**FnCallAgent Execution Flow:**

```mermaid
sequenceDiagram
    participant User
    participant FnCallAgent
    participant LLM
    participant Tool
    
    User->>FnCallAgent: "_run(messages)"
    
    Note over FnCallAgent: "Initialize response = []<br/>num_llm_calls_available = MAX_LLM_CALL_PER_RUN"
    
    loop "While num_llm_calls_available > 0"
        FnCallAgent->>LLM: "_call_llm(messages, functions)"
        
        loop "Streaming response"
            LLM-->>FnCallAgent: "output chunk"
            FnCallAgent-->>User: "yield response + output"
        end
        
        Note over FnCallAgent: "Append output to messages"
        
        loop "For each output message"
            FnCallAgent->>FnCallAgent: "_detect_tool(out)"
            
            alt "Tool call detected"
                FnCallAgent->>Tool: "_call_tool(tool_name, tool_args)"
                Tool-->>FnCallAgent: "tool_result"
                
                Note over FnCallAgent: "Create FUNCTION message<br/>with function_id"
                FnCallAgent->>FnCallAgent: "Append to messages"
                FnCallAgent-->>User: "yield response"
            end
        end
        
        alt "No tools used"
            Note over FnCallAgent: "Break loop"
        end
    end
    
    FnCallAgent-->>User: "Final response"
```

**Loop implementation details:**

1. **Initialization** [qwen_agent/agents/fncall_agent.py:74-76]():
   - Deep copy messages to avoid mutation
   - Set `num_llm_calls_available = MAX_LLM_CALL_PER_RUN`
   - Initialize empty response list

2. **LLM call** [qwen_agent/agents/fncall_agent.py:83-92]():
   - Pass all functions from `function_map`
   - Include language and seed in `extra_generate_cfg`
   - Stream output and yield incrementally

3. **Tool detection and execution** [qwen_agent/agents/fncall_agent.py:93-105]():
   - Iterate through output messages
   - Call `_detect_tool()` to check for function calls
   - Execute tool with `_call_tool()`
   - Create `FUNCTION` message with result and `function_id`
   - Append to messages and yield

4. **Loop termination** [qwen_agent/agents/fncall_agent.py:106-108]():
   - Break if no tools were used
   - Continue loop if tools were executed
   - Respect `MAX_LLM_CALL_PER_RUN` limit

Sources: [qwen_agent/agents/fncall_agent.py:73-108]()

### File Access Handling

The `_call_tool` method extends the base implementation with file access management, automatically passing relevant files to tools that need them.

**File handling logic:**

```mermaid
graph TD
    CallTool["_call_tool(tool_name, tool_args, **kwargs)"]
    ToolExists{"tool_name in<br/>function_map?"}
    FileAccess{"tool.file_access<br/>== True?"}
    ExtractFiles["extract_files_from_messages(messages)"]
    AddSystemFiles["Add mem.system_files"]
    CallWithFiles["super()._call_tool(..., files=files)"]
    CallWithoutFiles["super()._call_tool(...)"]
    Error["Return error message"]
    
    CallTool --> ToolExists
    ToolExists -->|No| Error
    ToolExists -->|Yes| FileAccess
    FileAccess -->|Yes| ExtractFiles
    FileAccess -->|No| CallWithoutFiles
    ExtractFiles --> AddSystemFiles
    AddSystemFiles --> CallWithFiles
```

**Implementation:**
- Check if tool exists in `function_map` [qwen_agent/agents/fncall_agent.py:111-112]()
- If `tool.file_access` is True [qwen_agent/agents/fncall_agent.py:115]():
  - Extract files from message history using `extract_files_from_messages()` [qwen_agent/agents/fncall_agent.py:117]()
  - Include images by passing `include_images=True`
  - Add `mem.system_files` for persistent files
  - Pass combined file list to base `_call_tool()` [qwen_agent/agents/fncall_agent.py:118]()
- Otherwise, call tool without files [qwen_agent/agents/fncall_agent.py:120]()

Sources: [qwen_agent/agents/fncall_agent.py:110-121]()

## ReActChat Implementation

The `ReActChat` class extends `FnCallAgent` to use the ReAct (Reasoning and Acting) prompting format. This format explicitly separates reasoning steps from actions, making the agent's decision-making process more transparent.

## Memory-Enhanced Agents

### MemoAssistant

The `MemoAssistant` extends the `Assistant` with persistent memory capabilities using the storage tool. It automatically manages conversation context and important information across sessions.

```mermaid
graph LR
    User["User Input"]
    MemoAssistant["MemoAssistant"]
    StorageTool["storage tool"]
    Memory["Persistent Memory"]
    LLM["LLM Response"]
    
    User --> MemoAssistant
    MemoAssistant --> StorageTool
    StorageTool --> Memory
    Memory --> MemoAssistant
    MemoAssistant --> LLM
    LLM --> User
    
    MemoAssistant -.-> "prepend_storage_info_to_sys"
    MemoAssistant -.-> "truncate_dialogue_history"
```

The `MemoAssistant` implements two key mechanisms:

1. **Storage Integration**: Automatically includes the `storage` tool in its function list [qwen_agent/agents/memo_assistant.py:51]()
2. **Memory Injection**: Prepends storage information to system messages using `_prepend_storage_info_to_sys()` [qwen_agent/agents/memo_assistant.py:65-91]()
3. **Context Management**: Truncates dialogue history to maintain performance with `_truncate_dialogue_history()` [qwen_agent/agents/memo_assistant.py:93-110]()

**Memory prompt template:**
```
在对话过程中，你可以随时使用storage工具来存储你认为需要记住的信息...
```

Sources: [qwen_agent/agents/memo_assistant.py:25-38](), [qwen_agent/agents/memo_assistant.py:41-110]()

## Multi-Agent Coordination

### Router Agent

The `Router` class combines `Assistant` and `MultiAgentHub` functionality to intelligently select and dispatch requests to appropriate specialized agents.

```mermaid
graph TD
    UserRequest["User Request"]
    Router["Router Agent"]
    Decision{"Can handle directly?"}
    DirectResponse["Direct Response"]
    AgentSelection["Agent Selection"]
    
    Agent1["Assistant Agent"]
    Agent2["DocQA Agent"]
    Agent3["ReActChat Agent"]
    
    UserRequest --> Router
    Router --> Decision
    Decision -->|Yes| DirectResponse
    Decision -->|No| AgentSelection
    
    AgentSelection --> Agent1
    AgentSelection --> Agent2
    AgentSelection --> Agent3
    
    Agent1 --> UserRequest
    Agent2 --> UserRequest
    Agent3 --> UserRequest
```

**Router prompt pattern:**
```
你有下列帮手：
{agent_descs}

当你可以直接回答用户时，请忽略帮手，直接回复；但当你的能力无法达成用户的请求时，请选择其中一个来帮你回答，选择的模版如下：
Call: ... # 选中的帮手的名字
Reply: ... # 选中的帮手的回复
```

**Key implementation details:**
- Uses `ROUTER_PROMPT` template with agent descriptions [qwen_agent/agents/router.py:26-33]()
- Parses `Call:` directives to select agents [qwen_agent/agents/router.py:72-79]()
- Supplements messages with name tokens using `supplement_name_special_token()` [qwen_agent/agents/router.py:92-107]()

Sources: [qwen_agent/agents/router.py:36-91](), [qwen_agent/agents/router.py:26-33]()

## Document-Focused Agents

### BasicDocQA Agent

The `BasicDocQA` class specializes in document question answering, extending `Assistant` with document-specific prompt templates and retrieval patterns.

**Key features:**
- Document-specific prompt templates for different languages
- Integration with Memory agent for knowledge retrieval
- Structured reference material formatting

**Prompt templates:**
- Chinese: `请充分理解以下参考资料内容，组织出满足用户提问的条理清晰的回复。`
- English: `Please fully understand the content of the following reference materials and organize a clear response that meets the user's questions.`

**Processing flow:**
1. Uses Memory agent to retrieve relevant knowledge: `self.mem.run(messages=messages, **kwargs)` [qwen_agent/agents/doc_qa/basic_doc_qa.py:62]()
2. Formats retrieved content with language-specific templates [qwen_agent/agents/doc_qa/basic_doc_qa.py:66-70]()
3. Injects formatted prompt into system message [qwen_agent/agents/doc_qa/basic_doc_qa.py:67-70]()

Sources: [qwen_agent/agents/doc_qa/basic_doc_qa.py:23-37](), [qwen_agent/agents/doc_qa/basic_doc_qa.py:40-73]()

## Agent Registry and Instantiation

All specialized agents are registered and exported through the main agents module, providing a centralized access point:

| Agent Class | Purpose | Key Features |
|-------------|---------|--------------|
| `Assistant` | General-purpose agent | RAG, tools, file processing |
| `MemoAssistant` | Memory-enhanced assistant | Persistent storage, context management |
| `ReActChat` | Reasoning agent | Structured thinking, action planning |
| `Router` | Agent dispatcher | Multi-agent selection, coordination |
| `BasicDocQA` | Document Q&A | Knowledge retrieval, document formatting |
| `ArticleAgent` | Content generation | Article writing, content creation |
| `WriteFromScratch` | Content creation | From-scratch writing workflows |
| `GroupChat` | Multi-participant chat | Group conversation management |
| `GroupChatCreator` | Dynamic groups | Group setup and configuration |
| `GroupChatAutoRouter` | Auto-routing groups | Automatic participant selection |

The complete agent registry includes additional specialized agents for various domains:

```python
__all__ = [
    'Agent', 'BasicAgent', 'MultiAgentHub',
    'DocQAAgent', 'DialogueSimulator', 'HumanSimulator',
    'ParallelDocQA', 'Assistant', 'ArticleAgent',
    'ReActChat', 'Router', 'UserAgent', 'GroupChat',
    'WriteFromScratch', 'GroupChatCreator', 'GroupChatAutoRouter',
    'FnCallAgent', 'VirtualMemoryAgent', 'DialogueRetrievalAgent',
    'TIRMathAgent'
]
```

Sources: [qwen_agent/agents/__init__.py:38-59](), [qwen_agent/agents/__init__.py:18-36]()

---

# Page: Assistant & RAG System

# Assistant & RAG System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/agents/assistant.py](qwen_agent/agents/assistant.py)
- [qwen_agent/agents/fncall_agent.py](qwen_agent/agents/fncall_agent.py)
- [qwen_agent/agents/react_chat.py](qwen_agent/agents/react_chat.py)
- [qwen_agent/memory/memory.py](qwen_agent/memory/memory.py)
- [qwen_agent/tools/storage.py](qwen_agent/tools/storage.py)
- [qwen_server/assistant_server.py](qwen_server/assistant_server.py)
- [qwen_server/database_server.py](qwen_server/database_server.py)
- [qwen_server/workstation_server.py](qwen_server/workstation_server.py)

</details>



This document describes the `Assistant` agent and the Retrieval-Augmented Generation (RAG) system that enables knowledge-based question answering. The Assistant agent extends the function-calling capabilities with RAG, allowing it to answer questions based on uploaded documents.

**Scope**: This page focuses on the RAG-enabled Assistant agent and the Memory component that powers it. For the base function-calling mechanism, see [Function-Calling Agents](#2.2). For other specialized agents, see [Specialized Agents](#2.5).

## Overview

The Assistant agent combines function calling with RAG capabilities to provide knowledge-grounded responses. When users upload documents, the system:
1. Parses and chunks the documents
2. Retrieves relevant passages based on the user query
3. Injects the retrieved knowledge into the system prompt
4. Generates responses based on both the query and the retrieved context

```mermaid
graph TB
    User["User Query + Files"]
    Assistant["Assistant Agent<br/>(qwen_agent/agents/assistant.py)"]
    Memory["Memory Component<br/>(qwen_agent/memory/memory.py)"]
    DocParser["doc_parser tool"]
    Retrieval["retrieval tool"]
    LLM["LLM (with injected knowledge)"]
    Response["Response"]
    
    User -->|"messages with files"| Assistant
    Assistant -->|"process files"| Memory
    Memory -->|"parse documents"| DocParser
    Memory -->|"retrieve snippets"| Retrieval
    Memory -->|"retrieved knowledge"| Assistant
    Assistant -->|"prepend knowledge to system message"| LLM
    LLM --> Response
    
    DocParser -->|"chunks & indexes"| Retrieval
```

**Sources**: [qwen_agent/agents/assistant.py:1-170](), [qwen_agent/memory/memory.py:1-155]()

## Assistant Agent Class

The `Assistant` class is defined in [qwen_agent/agents/assistant.py:81-150]() and extends `FnCallAgent` to add RAG capabilities.

### Class Structure

```mermaid
classDiagram
    class FnCallAgent {
        +function_list
        +llm
        +mem: Memory
        +_run(messages, lang)
    }
    
    class Assistant {
        +_run(messages, lang, knowledge)
        +_prepend_knowledge_prompt(messages, lang, knowledge)
    }
    
    class Memory {
        +rag_cfg: dict
        +max_ref_token: int
        +parser_page_size: int
        +rag_searchers: list
        +function_map: dict
        +_run(messages, lang)
        +get_rag_files(messages)
    }
    
    FnCallAgent <|-- Assistant
    FnCallAgent --> Memory : contains
```

**Sources**: [qwen_agent/agents/assistant.py:81-99](), [qwen_agent/agents/fncall_agent.py:27-121]()

### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `function_list` | Optional[List] | Additional tools beyond RAG (inherited from FnCallAgent) |
| `llm` | Optional[Union[Dict, BaseChatModel]] | LLM configuration or instance |
| `system_message` | Optional[str] | Base system message before knowledge injection |
| `files` | Optional[List[str]] | Initial files to load into the knowledge base |
| `rag_cfg` | Optional[Dict] | RAG configuration passed to Memory component |

The `rag_cfg` dictionary supports the following keys:
- `max_ref_token`: Maximum tokens for retrieved content (default: 4000)
- `parser_page_size`: Chunk size for document parsing (default: 500)
- `rag_searchers`: List of search strategies (default: `['keyword_search', 'front_page_search']`)
- `rag_keygen_strategy`: Strategy for query expansion (default: `'SplitQueryThenGenKeyword'`)

**Sources**: [qwen_agent/agents/assistant.py:84-98](), [qwen_agent/memory/memory.py:38-80]()

## Memory Component

The `Memory` class ([qwen_agent/memory/memory.py:32-155]()) is a special agent responsible for file management and RAG processing. It is automatically instantiated by `FnCallAgent` and used by `Assistant`.

### Memory Architecture

```mermaid
graph TB
    subgraph "Memory Component"
        MemoryAgent["Memory (extends Agent)"]
        DocParserTool["doc_parser tool<br/>PDF/DOCX/PPTX/TXT/CSV/XLSX"]
        RetrievalTool["retrieval tool<br/>Vector/Keyword/Hybrid Search"]
        KeygenAgent["Keygen Strategy<br/>(optional)"]
    end
    
    Messages["User Messages with Files"]
    RetrievedKnowledge["Retrieved Knowledge Snippets"]
    
    Messages --> MemoryAgent
    MemoryAgent -->|"extract & parse files"| DocParserTool
    MemoryAgent -->|"expand query"| KeygenAgent
    MemoryAgent -->|"search query + files"| RetrievalTool
    RetrievalTool --> RetrievedKnowledge
    
    DocParserTool -.->|"chunks & metadata"| RetrievalTool
```

**Sources**: [qwen_agent/memory/memory.py:32-155]()

### Memory Workflow

The Memory component implements `_run()` method ([qwen_agent/memory/memory.py:81-144]()) with the following logic:

1. **File Extraction**: Extract files from messages using `get_rag_files()` ([qwen_agent/memory/memory.py:146-154]())
2. **Query Extraction**: Extract text from the last user message ([qwen_agent/memory/memory.py:102-104]())
3. **Keyword Generation** (optional): Use a keygen strategy to expand the query ([qwen_agent/memory/memory.py:106-132]())
4. **Retrieval**: Call the `retrieval` tool with query and files ([qwen_agent/memory/memory.py:134-140]())
5. **Return**: Yield retrieved knowledge as an ASSISTANT message ([qwen_agent/memory/memory.py:144]())

**Sources**: [qwen_agent/memory/memory.py:81-144]()

### Supported File Types

The Memory component processes files through the `doc_parser` tool, which supports these file types (defined in `PARSER_SUPPORTED_FILE_TYPES`):
- PDF (`.pdf`)
- Microsoft Office (`.docx`, `.pptx`, `.xlsx`, `.xls`)
- Text files (`.txt`, `.csv`, `.tsv`)
- HTML (`.html`)

**Sources**: [qwen_agent/memory/memory.py:28-29](), [qwen_agent/tools/simple_doc_parser.py]()

## Knowledge Retrieval and Injection

The RAG process involves two main steps implemented in the Assistant class:

### Step 1: Knowledge Retrieval

When `Assistant._run()` is called ([qwen_agent/agents/assistant.py:100-114]()), it invokes `_prepend_knowledge_prompt()` which:

1. Calls `self.mem.run(messages)` to retrieve knowledge ([qwen_agent/agents/assistant.py:124]())
2. Receives retrieved knowledge as a string or list of documents ([qwen_agent/agents/assistant.py:125]())
3. Formats knowledge into source-content pairs ([qwen_agent/agents/assistant.py:128-132]())

**Sources**: [qwen_agent/agents/assistant.py:116-149]()

### Step 2: Knowledge Injection

The retrieved knowledge is injected into the conversation by prepending it to the system message:

```mermaid
sequenceDiagram
    participant A as Assistant
    participant M as Memory
    participant F as format_knowledge_to_source_and_content
    participant L as LLM
    
    A->>M: mem.run(messages)
    M->>M: Extract files from messages
    M->>M: Parse & chunk documents
    M->>M: Retrieve relevant snippets
    M-->>A: Retrieved knowledge (str or list)
    
    A->>F: Format knowledge
    F-->>A: List of {source, content}
    
    A->>A: Build knowledge snippets
    Note over A: KNOWLEDGE_SNIPPET template<br/>per source
    
    A->>A: Build full knowledge prompt
    Note over A: KNOWLEDGE_TEMPLATE with<br/>all snippets
    
    A->>A: Prepend to system message
    Note over A: Inject into messages[0]<br/>if SYSTEM role exists,<br/>else create new SYSTEM message
    
    A->>L: Call LLM with modified messages
    L-->>A: Response
```

**Sources**: [qwen_agent/agents/assistant.py:116-149]()

### Knowledge Templates

The knowledge is formatted using language-specific templates ([qwen_agent/agents/assistant.py:27-49]()):

**English Template** (`KNOWLEDGE_TEMPLATE_EN`):
```
# Knowledge Base

## The content from {source}:

```
{content}
```
```

**Chinese Template** (`KNOWLEDGE_TEMPLATE_ZH`):
```
# 知识库

## 来自 {source} 的内容：

```
{content}
```
```

The `format_knowledge_to_source_and_content()` function ([qwen_agent/agents/assistant.py:52-78]()) converts the retrieval tool's output into this format, handling both string and structured JSON responses.

**Sources**: [qwen_agent/agents/assistant.py:27-78]()

## RAG Configuration

### Default Configuration

The Memory component uses these defaults ([qwen_agent/settings.py]()):
- `DEFAULT_MAX_REF_TOKEN = 4000`: Maximum tokens for retrieved content
- `DEFAULT_PARSER_PAGE_SIZE = 500`: Chunk size for document parsing
- `DEFAULT_RAG_SEARCHERS = ['keyword_search', 'front_page_search']`: Search strategies
- `DEFAULT_RAG_KEYGEN_STRATEGY = 'SplitQueryThenGenKeyword'`: Query expansion strategy

**Sources**: [qwen_agent/memory/memory.py:57-60](), [qwen_agent/settings.py]()

### Search Strategies

The `rag_searchers` parameter specifies which search strategies to use:
- `'keyword_search'`: BM25-based keyword matching
- `'vector_search'`: Semantic similarity using embeddings
- `'front_page_search'`: Prioritize first pages of documents
- `'hybrid_search'`: Combination of keyword and vector search

**Sources**: [qwen_agent/tools/retrieval.py]()

### Keygen Strategies

The `rag_keygen_strategy` controls query expansion:
- `'none'`: No query expansion (used when no LLM available)
- `'SplitQueryThenGenKeyword'`: Split complex queries and generate keywords
- Other strategies available in [qwen_agent/agents/keygen_strategies/]()

The keygen process ([qwen_agent/memory/memory.py:107-132]()):
1. Instantiates the keygen strategy class
2. Runs it with the user query and file list
3. Parses the JSON output to extract enhanced query
4. Falls back to original query on error

**Sources**: [qwen_agent/memory/memory.py:106-132]()

## Usage in Server Applications

### Workstation Server

The Workstation Server ([qwen_server/workstation_server.py]()) demonstrates Assistant usage for document Q&A:

```mermaid
flowchart TD
    UserQuery["User Query in Chat Tab"]
    FileUpload["User Uploads File"]
    MetaFile[("meta_data.jsonl<br/>File Registry")]
    Memory["Memory.run()<br/>Parse & Cache"]
    Assistant["Assistant.run()<br/>with checked files"]
    Response["Streaming Response"]
    
    FileUpload -->|"add_file()"| Memory
    Memory -->|"save metadata"| MetaFile
    
    UserQuery -->|"bot()"| CheckedFiles["Read checked files<br/>from meta_file"]
    CheckedFiles -->|"content + files"| Assistant
    Assistant -->|"RAG + LLM"| Response
```

**Key code locations**:
- File upload handler: [qwen_server/workstation_server.py:117-139]()
- Document Q&A handler: [qwen_server/workstation_server.py:284-309]()
- Assistant instantiation: [qwen_server/workstation_server.py:289]()

**Sources**: [qwen_server/workstation_server.py:117-139](), [qwen_server/workstation_server.py:284-309]()

### Assistant Server (BrowserQwen)

The Assistant Server ([qwen_server/assistant_server.py]()) provides in-browser Q&A for the current web page:

```mermaid
graph LR
    Browser["Browser Extension"]
    PopupURL[("popup_url.jsonl<br/>Current Page URL")]
    AssistantServer["Assistant Server<br/>Gradio UI"]
    AssistantAgent["Assistant Instance"]
    Response["Chat Response"]
    
    Browser -->|"sends page URL"| PopupURL
    AssistantServer -->|"set_url()"| PopupURL
    AssistantServer -->|"query + page_url"| AssistantAgent
    AssistantAgent --> Response
```

**Key implementation**:
- Assistant instantiation: [qwen_server/assistant_server.py:49]()
- Chat handler: [qwen_server/assistant_server.py:87-107]()
- The handler creates a message with text query and file URL: [qwen_server/assistant_server.py:92]()
- Uses `max_ref_token` from server config: [qwen_server/assistant_server.py:95]()

**Sources**: [qwen_server/assistant_server.py:49](), [qwen_server/assistant_server.py:87-107]()

### Database Server Caching

The Database Server ([qwen_server/database_server.py]()) uses Memory for background file processing:

```mermaid
flowchart TD
    BrowserExt["Browser Extension<br/>POST /endpoint"]
    CachePage["cache_page()<br/>multiprocessing.Process"]
    MemoryRun["Memory.run()<br/>[{'role': 'user', 'content': [{'file': url}]}]"]
    MetaFile[("meta_data.jsonl")]
    
    BrowserExt -->|"task: 'cache'"| CachePage
    CachePage -->|"parse & index"| MemoryRun
    MemoryRun -->|"save metadata"| MetaFile
```

**Key details**:
- Memory instantiation: [qwen_server/database_server.py:44]()
- Cache handler: [qwen_server/database_server.py:91-113]()
- Memory is called with file-only message: [qwen_server/database_server.py:108]()
- Runs in separate process for non-blocking: [qwen_server/database_server.py:123-124]()

**Sources**: [qwen_server/database_server.py:44](), [qwen_server/database_server.py:91-113](), [qwen_server/database_server.py:123-124]()

## Integration with Function Calling

The Assistant inherits all function-calling capabilities from `FnCallAgent` ([qwen_agent/agents/fncall_agent.py:27-121]()). This means it can:

1. **Combine RAG with tools**: Use retrieved knowledge while also calling tools like `code_interpreter`
2. **File-aware tools**: Automatically pass files to tools that need them ([qwen_agent/agents/fncall_agent.py:110-120]())
3. **Iterative execution**: Continue calling tools until a final answer is reached

**Example flow**:
1. User asks a question with uploaded documents
2. Assistant retrieves relevant knowledge from documents
3. Assistant injects knowledge into system prompt
4. LLM may decide to call tools (e.g., `code_interpreter` for calculations)
5. Tool results are added to conversation
6. Final response combines retrieved knowledge and tool outputs

**Sources**: [qwen_agent/agents/fncall_agent.py:73-108](), [qwen_agent/agents/fncall_agent.py:110-120]()

## Summary Table

| Component | File Path | Key Responsibility |
|-----------|-----------|-------------------|
| `Assistant` | [qwen_agent/agents/assistant.py:81-150]() | RAG-enabled agent, knowledge injection |
| `Memory` | [qwen_agent/memory/memory.py:32-155]() | File management, retrieval orchestration |
| `doc_parser` tool | [qwen_agent/tools/doc_parser.py]() | Document parsing and chunking |
| `retrieval` tool | [qwen_agent/tools/retrieval.py]() | Vector/keyword search |
| Keygen strategies | [qwen_agent/agents/keygen_strategies/]() | Query expansion for better retrieval |
| `format_knowledge_to_source_and_content()` | [qwen_agent/agents/assistant.py:52-78]() | Format retrieval results |

**Sources**: Multiple files as listed in table

---

# Page: ReActChat Agent

# ReActChat Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/agents/assistant.py](qwen_agent/agents/assistant.py)
- [qwen_agent/agents/fncall_agent.py](qwen_agent/agents/fncall_agent.py)
- [qwen_agent/agents/react_chat.py](qwen_agent/agents/react_chat.py)

</details>



This document describes the `ReActChat` agent implementation, which uses the ReAct (Reasoning and Acting) prompting pattern for tool calling. The ReActChat agent differs from standard function-calling agents by using a text-based format for tool invocation rather than structured function calls.

For information about function calling with structured JSON tool calls, see [Function-Calling Agents](#2.2). For information about RAG-augmented agents, see [Assistant & RAG System](#2.3).

---

## Purpose and Design Philosophy

The `ReActChat` agent implements the ReAct prompting pattern, which structures LLM reasoning as an alternating sequence of thoughts, actions, and observations. Instead of relying on native function calling APIs (like OpenAI's function calling), this agent uses pure text prompting to instruct the LLM to generate tool calls in a specific format.

**Key characteristics:**

| Characteristic | Description |
|---------------|-------------|
| Base Class | Inherits from `FnCallAgent` |
| Tool Detection | Text-based parsing of "Action:" and "Action Input:" markers |
| Prompt Format | Structured ReAct template with explicit instructions |
| Stop Sequences | Configured to stop at "Observation:" to enable streaming |
| Use Cases | Models without native function calling, reproducible reasoning traces |

**Sources:** [qwen_agent/agents/react_chat.py:1-152]()

---

## Architecture and Inheritance

### Class Hierarchy

```mermaid
graph TB
    Agent["Agent<br/>(Abstract Base)"]
    FnCallAgent["FnCallAgent<br/>Structured Function Calling"]
    ReActChat["ReActChat<br/>Text-based ReAct Pattern"]
    
    Agent --> FnCallAgent
    FnCallAgent --> ReActChat
    
    FnCallAgent -.->|"Uses"| detect_tool_func["_detect_tool()<br/>Parses function_call field"]
    ReActChat -.->|"Overrides"| detect_tool_react["_detect_tool()<br/>Parses text for Action/Input"]
    
    FnCallAgent -.->|"Uses"| run_func["_run()<br/>Standard tool loop"]
    ReActChat -.->|"Overrides"| run_react["_run()<br/>ReAct text loop"]
```

The `ReActChat` agent extends `FnCallAgent` but overrides two critical methods to implement text-based tool calling:

1. **`_detect_tool()`**: Instead of checking the `function_call` field in message objects, it parses the LLM's text output for "Action:" and "Action Input:" markers
2. **`_run()`**: Instead of appending tool results as separate messages, it concatenates observations directly into the ongoing text conversation

**Sources:** [qwen_agent/agents/react_chat.py:50-72](), [qwen_agent/agents/fncall_agent.py:27-121]()

---

## ReAct Prompt Format

### Prompt Template Structure

The ReActChat agent prepends a structured prompt to user queries that instructs the LLM on the expected format:

```
Answer the following questions as best you can. You have access to the following tools:

{tool_descs}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can be repeated zero or more times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {query}
Thought:
```

### Tool Description Format

Each tool is described using a standardized template:

```
{name_for_model}: Call this tool to interact with the {name_for_human} API. 
What is the {name_for_human} API useful for? {description_for_model} 
Parameters: {parameters} {args_format}
```

**Sources:** [qwen_agent/agents/react_chat.py:25-47](), [qwen_agent/agents/react_chat.py:109-132]()

---

## Text-Based Tool Detection

### Detection Logic

The `_detect_tool()` method in ReActChat parses text output to extract tool calls:

```mermaid
flowchart TD
    Start["LLM Output Text"]
    FindAction["Find last occurrence of<br/>'\\nAction:'"]
    FindInput["Find last occurrence of<br/>'\\nAction Input:'"]
    FindObs["Find last occurrence of<br/>'\\nObservation:'"]
    
    CheckOrder{"i < j?<br/>(Action before Input)"}
    CheckObs{"k < j?<br/>(No Observation after Input)"}
    
    AddObs["Add '\\nObservation:' to text"]
    ExtractTool["Extract tool_name from [i:j]<br/>Extract tool_args from [j:k]"]
    ExtractThought["Extract thought from [:i]"]
    
    Return["Return (has_action, tool_name, tool_args, thought)"]
    NoTool["Return (False, None, None, text)"]
    
    Start --> FindAction
    FindAction --> FindInput
    FindInput --> FindObs
    FindObs --> CheckOrder
    
    CheckOrder -->|Yes| CheckObs
    CheckOrder -->|No| NoTool
    
    CheckObs -->|Yes| AddObs
    CheckObs -->|No| ExtractTool
    AddObs --> ExtractTool
    
    ExtractTool --> ExtractThought
    ExtractThought --> Return
```

### Implementation Details

The detection algorithm uses three special tokens:

| Token | Purpose | Position |
|-------|---------|----------|
| `\nAction:` | Marks the start of tool name | Found at index `i` |
| `\nAction Input:` | Marks the start of tool arguments | Found at index `j` |
| `\nObservation:` | Marks the end of tool arguments | Found at index `k` |

The method handles a common edge case where the LLM's output may be truncated due to the stop sequence, potentially omitting "Observation:". In such cases, the method automatically appends it to ensure proper parsing.

**Sources:** [qwen_agent/agents/react_chat.py:134-151]()

---

## Execution Loop and Message Flow

### Iterative Tool-Calling Loop

```mermaid
sequenceDiagram
    participant User
    participant ReActChat
    participant LLM
    participant Tool
    
    User->>ReActChat: run(messages)
    ReActChat->>ReActChat: _prepend_react_prompt()<br/>Format tools into ReAct template
    
    Note over ReActChat: response = "Thought: "<br/>num_llm_calls = MAX_LLM_CALL_PER_RUN
    
    loop while num_llm_calls > 0
        ReActChat->>LLM: _call_llm(text_messages)<br/>stop=['Observation:']
        LLM-->>ReActChat: Stream chunks
        ReActChat->>User: yield Message(content=response + chunks)
        
        Note over ReActChat: Accumulate: response += output
        
        ReActChat->>ReActChat: _detect_tool(output)<br/>Parse Action/Action Input
        
        alt Tool call detected
            ReActChat->>Tool: _call_tool(action, action_input)
            Tool-->>ReActChat: observation result
            
            Note over ReActChat: observation = "\\nObservation: {result}\\nThought: "<br/>response += observation
            ReActChat->>User: yield Message(content=response)
            
            Note over ReActChat: Append to text_messages[-1].content:<br/>"Thought...\\nAction...\\nAction Input...\\nObservation..."<br/>num_llm_calls -= 1
        else No tool call (Final Answer)
            Note over ReActChat: Break loop
        end
    end
    
    ReActChat-->>User: Final response
```

### Key Differences from FnCallAgent

| Aspect | FnCallAgent | ReActChat |
|--------|-------------|-----------|
| Tool Call Format | Structured `function_call` object | Text: "Action: tool_name\nAction Input: args" |
| Tool Result Injection | Separate `FUNCTION` message | Appended to text: "\nObservation: result\nThought: " |
| Message History | Discrete messages | Single growing text message |
| Stop Sequences | None (standard completion) | ['Observation:', 'Observation:\n'] |
| Prompt Style | Functions passed as parameter | Tools described in system prompt |

**Sources:** [qwen_agent/agents/react_chat.py:73-108](), [qwen_agent/agents/fncall_agent.py:73-108]()

---

## Configuration and Initialization

### Constructor Parameters

```python
ReActChat(
    function_list: Optional[List[Union[str, Dict, BaseTool]]] = None,
    llm: Optional[Union[Dict, BaseChatModel]] = None,
    system_message: Optional[str] = DEFAULT_SYSTEM_MESSAGE,
    name: Optional[str] = None,
    description: Optional[str] = None,
    files: Optional[List[str]] = None,
    **kwargs
)
```

### Stop Sequence Configuration

During initialization, ReActChat configures custom stop sequences:

```python
self.extra_generate_cfg = merge_generate_cfgs(
    base_generate_cfg=self.extra_generate_cfg,
    new_generate_cfg={'stop': ['Observation:', 'Observation:\n']},
)
```

This ensures the LLM stops generation at "Observation:" boundaries, allowing the agent to inject actual tool results.

**Sources:** [qwen_agent/agents/react_chat.py:53-71]()

---

## Text Message Formatting

### Prompt Assembly Process

```mermaid
flowchart LR
    Messages["Input Messages<br/>(multimodal)"]
    Format["format_as_text_message()<br/>Convert to plain text"]
    TextMessages["Text Messages"]
    
    Tools["self.function_map"]
    BuildDescs["Build tool descriptions<br/>TOOL_DESC template"]
    ToolDescs["tool_descs string"]
    ToolNames["tool_names comma-separated"]
    
    Template["PROMPT_REACT.format()<br/>Inject tools and query"]
    FinalPrompt["Final prompt in<br/>text_messages[-1].content"]
    
    Messages --> Format
    Format --> TextMessages
    
    Tools --> BuildDescs
    BuildDescs --> ToolDescs
    BuildDescs --> ToolNames
    
    TextMessages --> Template
    ToolDescs --> Template
    ToolNames --> Template
    Template --> FinalPrompt
```

The `_prepend_react_prompt()` method performs several transformations:

1. **Converts messages to text**: Uses `format_as_text_message()` to flatten multimodal messages into plain text representations
2. **Builds tool descriptions**: Iterates through `self.function_map` and formats each tool using the `TOOL_DESC` template
3. **Injects into ReAct template**: Replaces placeholders in `PROMPT_REACT` with tool descriptions, tool names, and user query
4. **Updates last message**: Replaces the content of the last message with the formatted prompt

**Sources:** [qwen_agent/agents/react_chat.py:109-132]()

---

## Text Accumulation Strategy

### Response Construction

Unlike `FnCallAgent`, which maintains a list of discrete messages, `ReActChat` constructs a single continuous text response:

```
Thought: I need to search for information about X
Action: search
Action Input: {"query": "X"}
Observation: [Search results...]
Thought: Now I need to calculate Y
Action: code_interpreter
Action Input: {"code": "..."}
Observation: [Code execution results...]
Thought: I now know the final answer
Final Answer: The result is Z
```

This continuous format:
- Makes the reasoning chain explicit and traceable
- Enables the LLM to refer back to previous thoughts and observations
- Provides a natural stopping point when no tool call is detected

### Text Message Updates

Each iteration appends to `text_messages[-1].content`:

```python
text_messages[-1].content += thought + \
    f'\nAction: {action}\nAction Input: {action_input}' + \
    observation
```

Special handling for markdown code blocks:
```python
if action_input.startswith('```'):
    # Add a newline for proper markdown rendering of code
    action_input = '\n' + action_input
```

**Sources:** [qwen_agent/agents/react_chat.py:95-107]()

---

## Comparison with Function-Calling Approaches

### When to Use ReActChat

| Use Case | Recommended Agent |
|----------|-------------------|
| Models without native function calling support | ReActChat |
| Reproducible reasoning traces for debugging | ReActChat |
| Explicit thought process required | ReActChat |
| Maximum performance with function-calling models | FnCallAgent |
| RAG-augmented function calling | Assistant |
| Complex multi-step reasoning with tools | ReActChat or FnCallAgent |

### Performance Considerations

**Advantages of ReActChat:**
- Works with any text-completion model
- Explicit reasoning chain improves interpretability
- No dependency on specific API features

**Disadvantages of ReActChat:**
- Higher token usage (verbose prompt format)
- More prompt engineering required for reliability
- Text parsing can be fragile with poorly formatted outputs
- Single growing message may exceed context limits on long interactions

**Sources:** [qwen_agent/agents/react_chat.py:1-152](), [qwen_agent/agents/fncall_agent.py:27-121]()

---

## Integration with Memory and File Access

### Inherited Capabilities

As a subclass of `FnCallAgent`, ReActChat inherits:

- **Memory agent**: Automatic initialization of `self.mem` for file management ([qwen_agent/agents/fncall_agent.py:56-71]())
- **File access tools**: Tools with `file_access=True` automatically receive file lists from messages
- **Tool registry**: Supports all tools registered via `@register_tool` decorator

### Tool Call Execution

The `_call_tool()` method is inherited from `FnCallAgent` and handles:
- File extraction from messages for tools requiring file access
- Tool execution via the registry
- Error handling and result formatting

The key difference is how results are returned to the LLM - as appended text rather than separate messages.

**Sources:** [qwen_agent/agents/fncall_agent.py:110-120](), [qwen_agent/agent.py:178-210]()

---

## Example Usage Patterns

### Basic Initialization

```python
from qwen_agent.agents import ReActChat

agent = ReActChat(
    function_list=['code_interpreter', 'image_gen'],
    llm={'model': 'qwen-turbo', 'model_server': 'dashscope'},
    system_message='You are a helpful assistant that can use tools.',
)
```

### Running with Streaming

```python
messages = [{'role': 'user', 'content': 'Calculate the sum of 1 to 100'}]

for response in agent.run(messages):
    # response is a list with one Message containing the accumulated text
    print(response[-1].content)
```

The output will show the iterative reasoning:
```
Thought: I need to write code to calculate this sum
Action: code_interpreter
Action Input: {"code": "sum(range(1, 101))"}
Observation: 5050
Thought: I now know the final answer
Final Answer: The sum of 1 to 100 is 5050
```

**Sources:** [qwen_agent/agents/react_chat.py:53-71](), [qwen_agent/agent.py:71-131]()

---

## Summary

The `ReActChat` agent provides a text-based alternative to structured function calling, implementing the ReAct prompting pattern. It extends `FnCallAgent` with custom tool detection and response accumulation logic, making it suitable for models without native function calling APIs or scenarios requiring explicit reasoning traces.

**Key Implementation Files:**
- Agent definition: [qwen_agent/agents/react_chat.py:1-152]()
- Base class: [qwen_agent/agents/fncall_agent.py:1-121]()
- Abstract interface: [qwen_agent/agent.py:31-270]()

---

# Page: Specialized Agents

# Specialized Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/agents/memo_assistant.py](qwen_agent/agents/memo_assistant.py)
- [qwen_agent/llm/openvino.py](qwen_agent/llm/openvino.py)
- [qwen_agent/llm/transformers_llm.py](qwen_agent/llm/transformers_llm.py)
- [qwen_agent/memory/memory.py](qwen_agent/memory/memory.py)
- [qwen_agent/tools/storage.py](qwen_agent/tools/storage.py)
- [qwen_server/assistant_server.py](qwen_server/assistant_server.py)
- [qwen_server/database_server.py](qwen_server/database_server.py)
- [qwen_server/workstation_server.py](qwen_server/workstation_server.py)

</details>



Qwen-Agent provides specialized agent implementations that extend the base `Agent` and `Assistant` classes with domain-specific capabilities. These include `MemoAssistant` for persistent memory storage, `ArticleAgent` for long-form content generation, and `Memory` for file management and RAG processing.

This document covers the specialized agent implementations, their unique features, configuration options, and usage patterns. For base agent classes, see [Agent Base Classes](#2.1). For function-calling and RAG capabilities, see [Function-Calling Agents](#2.2) and [Assistant & RAG System](#2.3).

Sources: [qwen_agent/agents/memo_assistant.py:1-111](), [qwen_server/workstation_server.py:1-619](), [qwen_agent/memory/memory.py:1-155]()

## Specialized Agent Overview

The framework provides three primary specialized agents, each extending the base agent architecture with unique capabilities:

### Specialized Agent Types

```mermaid
graph TB
    subgraph "Base Classes"
        Agent["Agent<br/>Abstract base"]
        Assistant["Assistant<br/>RAG-enabled agent"]
    end
    
    subgraph "Specialized Agents"
        MemoAssistant["MemoAssistant<br/>Persistent storage"]
        ArticleAgent["ArticleAgent<br/>Content generation"]
        Memory["Memory<br/>File management"]
    end
    
    subgraph "Core Capabilities"
        StorageTool["Storage Tool<br/>KV persistence"]
        RAGRetrieval["Retrieval Tool<br/>Vector search"]
        DocParser["DocParser<br/>File processing"]
        WritingPlanning["Writing Planning<br/>Outline generation"]
    end
    
    Agent --> Assistant
    Agent --> Memory
    Assistant --> MemoAssistant
    Assistant --> ArticleAgent
    
    MemoAssistant --> StorageTool
    MemoAssistant --> RAGRetrieval
    
    ArticleAgent --> RAGRetrieval
    ArticleAgent --> DocParser
    ArticleAgent --> WritingPlanning
    
    Memory --> DocParser
    Memory --> RAGRetrieval
```

**Diagram: Specialized Agent Architecture**

| Agent Class | Base Class | Primary Purpose | Key Tools |
|------------|-----------|----------------|-----------|
| `MemoAssistant` | `Assistant` | Long-term memory with persistent KV storage | `storage`, plus inherited tools |
| `ArticleAgent` | `Assistant` | Long-form content generation with planning | Inherited RAG tools, custom planning logic |
| `Memory` | `Agent` | File processing and RAG knowledge extraction | `retrieval`, `doc_parser` |

Sources: [qwen_agent/agents/memo_assistant.py:41-56](), [qwen_server/workstation_server.py:24](), [qwen_agent/memory/memory.py:32-77]()

## MemoAssistant: Persistent Memory Agent

The `MemoAssistant` class extends `Assistant` to provide persistent key-value storage capabilities, enabling agents to remember information across conversation sessions.

### Architecture and Storage Mechanism

```mermaid
graph TB
    subgraph "MemoAssistant Components"
        MemoAssistant["MemoAssistant<br/>memo_assistant.py"]
        MemoryPrompt["MEMORY_PROMPT<br/>Storage instructions"]
        StorageInfo["Storage Info Injection<br/>_prepend_storage_info_to_sys"]
        HistoryTrunc["History Truncation<br/>_truncate_dialogue_history"]
    end
    
    subgraph "Storage Layer"
        StorageTool["Storage Tool<br/>storage.py"]
        FileSystem["File-based KV Store<br/>work_space_root/tools/storage"]
        Operations["put, get, delete, scan"]
    end
    
    subgraph "Message Flow"
        UserMsg["User Message"]
        SysMsg["System Message<br/>+ storage_info"]
        LLM["LLM Call"]
        FnCall["Function Call<br/>storage operations"]
        Response["Agent Response"]
    end
    
    MemoAssistant --> MemoryPrompt
    MemoAssistant --> StorageInfo
    MemoAssistant --> HistoryTrunc
    MemoAssistant --> StorageTool
    
    StorageTool --> FileSystem
    StorageTool --> Operations
    
    UserMsg --> StorageInfo
    StorageInfo --> SysMsg
    SysMsg --> LLM
    LLM --> FnCall
    FnCall --> StorageTool
    StorageTool --> Response
```

**Diagram: MemoAssistant Data Flow**

Sources: [qwen_agent/agents/memo_assistant.py:25-91](), [qwen_agent/tools/storage.py:27-121]()

### Initialization and Configuration

The `MemoAssistant` automatically includes the `storage` tool in its function list:

```python
class MemoAssistant(Assistant):
    def __init__(self,
                 function_list: Optional[List[Union[str, Dict, BaseTool]]] = None,
                 llm: Optional[Union[Dict, BaseChatModel]] = None,
                 system_message: Optional[str] = DEFAULT_SYSTEM_MESSAGE,
                 name: Optional[str] = None,
                 description: Optional[str] = None,
                 files: Optional[List[str]] = None):
        function_list = function_list or []
        super().__init__(function_list=['storage'] + function_list,
                         llm=llm,
                         system_message=system_message,
                         name=name,
                         description=description,
                         files=files)
```

The `storage` tool is automatically prepended to any user-provided function list, ensuring memory capabilities are always available.

Sources: [qwen_agent/agents/memo_assistant.py:43-56]()

### Memory Prompt Injection

The agent injects storage instructions and current stored data into the system message:

```python
MEMORY_PROMPT = """
在对话过程中，你可以随时使用storage工具来存储你认为需要记住的信息，同时也随时可以读取曾经可能存储了的历史信息。
这将有助于你在和用户的长对话中，记住某些重要的信息，比如用户的喜好、特殊信息、或重大事件等。
关于数据存取，有以下两点建议：
1. 存一条数据的key尽量简洁易懂，可以用所记录内容的关键词；
2. 如果忘记存过什么数据，可以使用scan查看记录过哪些数据；

此处展示当前你存入的所有信息，因此你可以省去专门读取数据的操作：
<info>
{storage_info}
</info>

你的记忆很短暂，请频繁的调用工具存储或读取重要对话内容。
"""
```

Translation: The prompt instructs the LLM to use the storage tool for remembering important information like user preferences and significant events. It suggests using concise keys and provides the current storage state inline to reduce redundant reads.

Sources: [qwen_agent/agents/memo_assistant.py:25-38]()

### Storage Information Extraction

The `_prepend_storage_info_to_sys` method extracts storage state from conversation history:

```python
def _prepend_storage_info_to_sys(self, messages: List[Message]) -> List[Message]:
    messages = copy.deepcopy(messages)
    all_kv = {}
    # Extract from function_call history
    for msg in messages:
        if msg.function_call and msg.function_call.name == 'storage':
            try:
                param = json5.loads(msg.function_call.arguments)
            except Exception:
                continue
            if param['operate'] in ['put', 'update']:
                all_kv[param['key']] = param['value']
            elif param['operate'] == 'delete' and param['key'] in all_kv:
                all_kv.pop(param['key'])
    
    # Format as string and inject into system message
    all_kv_str = '\n'.join([f'{k}: {v}' for k, v in all_kv.items()])
    sys_memory_prompt = MEMORY_PROMPT.format(storage_info=all_kv_str)
    # ... inject into system message
```

This approach extracts the current storage state from conversation history without requiring additional storage reads, improving efficiency.

Sources: [qwen_agent/agents/memo_assistant.py:65-91]()

### Dialogue History Truncation

To maintain a manageable context window, `MemoAssistant` truncates conversation history while preserving the system message:

```python
def _truncate_dialogue_history(self, messages: List[Message]) -> List[Message]:
    # Retain only the most recent rounds
    new_messages = []
    available_turn = 400  # Maximum turns to keep
    k = len(messages) - 1
    while k > -1:
        msg = messages[k]
        if available_turn == 0:
            break
        if msg.role == USER:
            available_turn -= 1
        new_messages = [msg] + new_messages
        k -= 1
    
    # Always preserve system message
    if k > -1 and messages and messages[0].role == SYSTEM:
        new_messages = [messages[0]] + new_messages
    
    return new_messages
```

This ensures the agent maintains recent context while storing important long-term information in the persistent storage.

Sources: [qwen_agent/agents/memo_assistant.py:93-110]()

### Storage Tool Operations

The `Storage` tool provides four operations for persistent data management:

| Operation | Description | Parameters | Return Value |
|-----------|-------------|------------|--------------|
| `put` | Store a key-value pair | `key`, `value` | Success confirmation |
| `get` | Retrieve value by key | `key` | Stored value or error |
| `delete` | Remove a key-value pair | `key` | Success/failure message |
| `scan` | List all keys in a directory | `key` (directory path) | Key-value listing |

The tool uses a file-based storage backend where each key-value pair is stored as a separate file:

```python
@register_tool('storage')
class Storage(BaseTool):
    description = '存储和读取数据的工具'
    
    def __init__(self, cfg: Optional[Dict] = None):
        super().__init__(cfg)
        self.root = self.cfg.get('storage_root_path', 
                                  os.path.join(DEFAULT_WORKSPACE, 'tools', self.name))
        os.makedirs(self.root, exist_ok=True)
    
    def put(self, key: str, value: str, path: Optional[str] = None) -> str:
        path = path or self.root
        path = os.path.join(path, key)
        # Create directory structure
        path_dir = path[:path.rfind('/') + 1]
        if path_dir:
            os.makedirs(path_dir, exist_ok=True)
        save_text_to_file(path, value)
        return f'Successfully saved {key}.'
```

Keys are treated as file paths, allowing hierarchical organization using directory-like structures (e.g., `/user/preferences/language`).

Sources: [qwen_agent/tools/storage.py:27-86]()

### Usage Example

```python
from qwen_agent.agents import MemoAssistant

# Initialize with storage capability
llm_cfg = {'model': 'qwen-max', 'api_key': 'your-api-key'}
agent = MemoAssistant(llm=llm_cfg)

# First conversation
messages = [
    {'role': 'user', 'content': 'My favorite color is blue and I prefer coffee over tea.'}
]
for response in agent.run(messages):
    # Agent automatically stores this preference
    pass

# Later conversation
messages.append({'role': 'assistant', 'content': response[-1]['content']})
messages.append({'role': 'user', 'content': 'What drink do I prefer?'})
for response in agent.run(messages):
    # Agent retrieves stored preference: "You prefer coffee over tea"
    print(response[-1]['content'])
```

The agent automatically decides when to store and retrieve information based on conversation context.

Sources: [qwen_agent/agents/memo_assistant.py:41-64]()

## ArticleAgent: Content Generation

The `ArticleAgent` is a specialized assistant for long-form content generation, including articles, reports, and documents. It supports both incremental writing and full article generation with planning.

### Content Generation Flow

```mermaid
sequenceDiagram
    participant User
    participant WorkstationServer["workstation_server.py<br/>generate()"]
    participant ArticleAgent["ArticleAgent"]
    participant Memory["Memory Agent<br/>RAG processing"]
    participant LLM["LLM"]
    participant Output["Generated Content"]
    
    User->>WorkstationServer: Text input + optional files
    
    alt Special command: /title + content
        Note over WorkstationServer: full_article=True
        WorkstationServer->>ArticleAgent: run(messages, full_article=True)
    else Normal continuation
        Note over WorkstationServer: full_article=False
        WorkstationServer->>ArticleAgent: run(messages, full_article=False)
    end
    
    opt Files provided
        ArticleAgent->>Memory: Process reference files
        Memory-->>ArticleAgent: RAG knowledge snippets
        ArticleAgent->>ArticleAgent: Inject knowledge into context
    end
    
    alt full_article=True
        ArticleAgent->>LLM: Generate outline/plan
        LLM-->>ArticleAgent: Article structure
        ArticleAgent->>LLM: Generate sections iteratively
        loop For each section
            LLM-->>ArticleAgent: Section content
            ArticleAgent-->>Output: Stream section
        end
    else full_article=False
        ArticleAgent->>LLM: Continue writing from context
        LLM-->>ArticleAgent: Continuation text
        ArticleAgent-->>Output: Stream text
    end
    
    Output-->>User: Generated article/continuation
```

**Diagram: ArticleAgent Generation Workflow**

Sources: [qwen_server/workstation_server.py:323-384]()

### Integration in BrowserQwen Workstation

The `ArticleAgent` is used in the BrowserQwen workstation server for the Editor tab, supporting three writing modes:

| Mode | Trigger | Description | full_article |
|------|---------|-------------|--------------|
| Continue Writing | No special flag | Continues text from current context | `False` |
| Full Article | `/title + content` | Generates complete article with planning | `True` |
| Code Execution | `/code + content` | Routes to `ReActChat` with code_interpreter | N/A |

Implementation in the workstation server:

```python
def generate(context):
    sp_query = get_last_one_line_context(context)
    
    if CODE_FLAG in sp_query:  # /code
        sp_query = sp_query.split(CODE_FLAG)[-1]
        func_assistant = ReActChat(function_list=['code_interpreter'], llm=llm_config)
        # ... handle code execution
    
    elif PLUGIN_FLAG in sp_query:  # /plug
        sp_query = sp_query.split(PLUGIN_FLAG)[-1]
        func_assistant = ReActChat(function_list=['code_interpreter', 'image_gen'], 
                                   llm=llm_config)
        # ... handle plugin execution
    
    else:  # Continue writing or full article
        sp_query_no_title = context
        full_article = False
        
        if TITLE_FLAG in sp_query:  # /title
            sp_query_no_title = sp_query.split(TITLE_FLAG)[-1]
            full_article = True
        
        writing_assistant = ArticleAgent(llm=llm_config)
        
        # Include checked browsing history files
        content = [{'text': sp_query_no_title}]
        for record in read_meta_data_by_condition(meta_file, 
                                                   time_limit=app_global_para['time'], 
                                                   checked=True):
            content.append({'file': record['url']})
        
        response = writing_assistant.run(
            messages=[{'role': 'user', 'content': content}],
            max_ref_token=server_config.server.max_ref_token,
            full_article=full_article
        )
        
        for rsp in response:
            if rsp:
                yield '\n'.join([x['content'] for x in rsp])
```

Sources: [qwen_server/workstation_server.py:323-384]()

### Reference Material Integration

The `ArticleAgent` integrates with the BrowserQwen database server to access cached browsing history as reference material:

```mermaid
graph LR
    subgraph "User Interface"
        BrowserList["Browsing History List<br/>Checkboxes"]
        EditorInput["Editor Text Input"]
    end
    
    subgraph "Workstation Server"
        Generate["generate() function"]
        MetaData["read_meta_data_by_condition()"]
    end
    
    subgraph "Agent Processing"
        ArticleAgent["ArticleAgent"]
        Memory["Memory Component<br/>RAG processing"]
    end
    
    subgraph "Storage"
        MetaFile["meta_data.jsonl<br/>Browsing metadata"]
        HistoryCache["history/<br/>Cached page content"]
    end
    
    BrowserList -->|checked items| MetaData
    EditorInput --> Generate
    
    MetaData --> MetaFile
    Generate --> ArticleAgent
    
    ArticleAgent --> Memory
    Memory --> HistoryCache
    
    Memory -.->|RAG knowledge| ArticleAgent
```

**Diagram: ArticleAgent Reference Integration**

The workflow:
1. User checks browsing history items they want to reference
2. Workstation server reads checked items from `meta_data.jsonl`
3. Checked files are passed to `ArticleAgent` in the message content
4. `Memory` component processes files for RAG retrieval
5. Relevant knowledge is injected into the article generation context

Sources: [qwen_server/workstation_server.py:367-377](), [qwen_server/database_server.py:91-113]()

### Output Formatting

The workstation server applies special formatting to article agent output for display:

```python
def format_generate(edit, context):
    res = edit
    yield res
    
    if '> Writing Text:' in context:
        # Extract and append writing text
        text = context.split('> Writing Text:')[-1].strip()
        res += '\n' + text
        yield res
    
    elif 'Answer:' in context:
        # Format answer using beautification utilities
        response = output_beautify.format_answer(context)
        res += '\n' + response
        yield res
    
    else:
        res += context
        yield res
```

This formatting enables incremental display of article generation in the Gradio UI.

Sources: [qwen_server/workstation_server.py:387-402]()

## Memory: File Management Agent

The `Memory` class is a specialized agent focused on file processing and RAG (Retrieval-Augmented Generation) knowledge extraction. It serves as both a standalone agent and a component used by other agents like `Assistant` and `ArticleAgent`.

### Memory Agent Architecture

```mermaid
graph TB
    subgraph "Memory Agent Core"
        MemoryAgent["Memory<br/>memory.py"]
        RunMethod["_run()<br/>Process files + retrieval"]
        RAGConfig["RAG Configuration<br/>max_ref_token, searchers"]
    end
    
    subgraph "Tool Integration"
        Retrieval["Retrieval Tool<br/>Vector/keyword search"]
        DocParser["DocParser Tool<br/>PDF, DOCX, PPTX, etc."]
        KeygenStrategy["Keygen Strategy<br/>Query enhancement"]
    end
    
    subgraph "Processing Pipeline"
        FileExtraction["extract_files_from_messages()"]
        FileFiltering["Filter by PARSER_SUPPORTED_FILE_TYPES"]
        QueryExtraction["Extract user query from messages"]
        KeywordGen["Generate search keywords (optional)"]
        Retrieve["Call retrieval tool"]
    end
    
    subgraph "Output"
        KnowledgeSnippets["Knowledge Snippets<br/>Relevant document chunks"]
    end
    
    MemoryAgent --> RunMethod
    MemoryAgent --> RAGConfig
    
    RunMethod --> FileExtraction
    FileExtraction --> FileFiltering
    FileFiltering --> QueryExtraction
    
    QueryExtraction --> KeywordGen
    KeywordGen --> Retrieve
    Retrieve --> Retrieval
    
    Retrieval --> DocParser
    Retrieval --> KnowledgeSnippets
    
    RAGConfig -.->|configures| Retrieval
    RAGConfig -.->|configures| KeygenStrategy
```

**Diagram: Memory Agent Processing Pipeline**

Sources: [qwen_agent/memory/memory.py:32-155]()

### Initialization and Configuration

The `Memory` agent is initialized with RAG configuration parameters:

```python
class Memory(Agent):
    """Memory is special agent for file management.
    
    By default, this memory can use retrieval tool for RAG.
    """
    
    def __init__(self,
                 function_list: Optional[List[Union[str, Dict, BaseTool]]] = None,
                 llm: Optional[Union[Dict, BaseChatModel]] = None,
                 system_message: Optional[str] = DEFAULT_SYSTEM_MESSAGE,
                 files: Optional[List[str]] = None,
                 rag_cfg: Optional[Dict] = None):
        """
        Args:
            rag_cfg: The config for RAG. Example:
              {
                'max_ref_token': 4000,
                'parser_page_size': 500,
                'rag_keygen_strategy': 'SplitQueryThenGenKeyword',
                'rag_searchers': ['keyword_search', 'front_page_search']
              }
        """
        self.cfg = rag_cfg or {}
        self.max_ref_token = self.cfg.get('max_ref_token', DEFAULT_MAX_REF_TOKEN)
        self.parser_page_size = self.cfg.get('parser_page_size', DEFAULT_PARSER_PAGE_SIZE)
        self.rag_searchers = self.cfg.get('rag_searchers', DEFAULT_RAG_SEARCHERS)
        self.rag_keygen_strategy = self.cfg.get('rag_keygen_strategy', DEFAULT_RAG_KEYGEN_STRATEGY)
        
        # Initialize with retrieval and doc_parser tools
        super().__init__(function_list=[{
            'name': 'retrieval',
            'max_ref_token': self.max_ref_token,
            'parser_page_size': self.parser_page_size,
            'rag_searchers': self.rag_searchers,
        }, {
            'name': 'doc_parser',
            'max_ref_token': self.max_ref_token,
            'parser_page_size': self.parser_page_size,
        }] + function_list, llm=llm, system_message=system_message)
```

| Configuration | Default | Description |
|--------------|---------|-------------|
| `max_ref_token` | `DEFAULT_MAX_REF_TOKEN` (4000) | Maximum tokens for retrieved references |
| `parser_page_size` | `DEFAULT_PARSER_PAGE_SIZE` (500) | Size of document chunks for parsing |
| `rag_searchers` | `DEFAULT_RAG_SEARCHERS` | Search strategies (keyword, vector, hybrid) |
| `rag_keygen_strategy` | `DEFAULT_RAG_KEYGEN_STRATEGY` | Query enhancement strategy |

Sources: [qwen_agent/memory/memory.py:38-77]()

### File Processing and Retrieval

The `_run` method processes files and performs retrieval:

```python
def _run(self, messages: List[Message], lang: str = 'en', **kwargs) -> Iterator[List[Message]]:
    """Process input files and retrieve relevant content.
    
    Supported file types: .pdf, .docx, .pptx, .txt, .csv, .tsv, .xlsx, .xls, html
    """
    # Extract and filter files
    rag_files = self.get_rag_files(messages)
    
    if not rag_files:
        yield [Message(role=ASSISTANT, content='', name='memory')]
    else:
        # Extract user query
        query = ''
        if messages and messages[-1].role == USER:
            query = extract_text_from_message(messages[-1], add_upload_info=False)
        
        # Optional keyword generation for enhanced search
        if query and self.rag_keygen_strategy.lower() != 'none':
            module = import_module('qwen_agent.agents.keygen_strategies')
            cls = getattr(module, self.rag_keygen_strategy)
            keygen = cls(llm=self.llm)
            response = keygen.run([Message(USER, query)], files=rag_files)
            # ... extract and parse keywords
        
        # Call retrieval tool
        content = self.function_map['retrieval'].call(
            {'query': query, 'files': rag_files},
            **kwargs,
        )
        
        yield [Message(role=ASSISTANT, content=content, name='memory')]
```

The agent returns a `Message` with `name='memory'` containing retrieved knowledge snippets.

Sources: [qwen_agent/memory/memory.py:81-144]()

### Usage in Database Server

The BrowserQwen database server uses `Memory` for caching and processing browser pages:

```python
# In database_server.py
from qwen_agent.memory import Memory

mem = Memory()

def cache_page(**kwargs):
    url = kwargs.get('url', '')
    page_content = kwargs.get('content', '')
    
    # Save page content locally
    save_text_to_file(url, page_content)
    
    # Process file through Memory agent
    try:
        *_, last = mem.run([{'role': 'user', 'content': [{'file': url}]}])
        title = get_basename_from_url(url)
        save_browsing_meta_data(url, title, meta_file)
    except Exception:
        rm_browsing_meta_data(url, meta_file)
```

This caches and indexes browsing history for later RAG retrieval by other agents.

Sources: [qwen_server/database_server.py:44](), [qwen_server/database_server.py:91-113]()

### File Type Support

The `Memory` agent filters files by supported types:

```python
def get_rag_files(self, messages: List[Message]):
    session_files = extract_files_from_messages(messages, include_images=False)
    files = self.system_files + session_files
    rag_files = []
    
    for file in files:
        f_type = get_file_type(file)
        if f_type in PARSER_SUPPORTED_FILE_TYPES and file not in rag_files:
            rag_files.append(file)
    
    return rag_files
```

Supported file types from `simple_doc_parser.py`:
- Documents: `.pdf`, `.docx`, `.pptx`
- Spreadsheets: `.xlsx`, `.xls`, `.csv`, `.tsv`
- Text: `.txt`, `.html`

Sources: [qwen_agent/memory/memory.py:146-154](), [qwen_agent/tools/simple_doc_parser.py]()

## Agent Routing in Workstation Server

The BrowserQwen workstation server implements intelligent routing between different specialized agents based on user input and context:

### Routing Logic

```mermaid
graph TD
    UserInput["User Input<br/>workstation_server.py"]
    
    ChatMode{"Chat Tab<br/>or Editor Tab?"}
    UserInput --> ChatMode
    
    ChatMode -->|Chat Tab| PluginCheck{"Plugin Selection"}
    ChatMode -->|Editor Tab| SpecialCmd{"Special Command?"}
    
    PluginCheck -->|Code Interpreter| ReActCI["ReActChat<br/>code_interpreter"]
    PluginCheck -->|Document QA| AssistantDQ["Assistant<br/>RAG-enabled"]
    
    SpecialCmd -->|"/code"| ReActCode["ReActChat<br/>code_interpreter"]
    SpecialCmd -->|"/plug"| ReActPlug["ReActChat<br/>code_interpreter + image_gen"]
    SpecialCmd -->|"/title"| ArticleFull["ArticleAgent<br/>full_article=True"]
    SpecialCmd -->|None| ArticleCont["ArticleAgent<br/>full_article=False"]
    
    ReActCI --> CodeExec["Code Execution<br/>Docker sandbox"]
    ReActCode --> CodeExec
    ReActPlug --> PluginExec["Plugin Execution"]
    
    AssistantDQ --> RAGRetrieval["RAG Retrieval<br/>Browsing history"]
    ArticleFull --> Planning["Outline Generation<br/>+ Section writing"]
    ArticleCont --> Continuation["Context-based<br/>continuation"]
```

**Diagram: Agent Routing Strategy in Workstation Server**

Sources: [qwen_server/workstation_server.py:245-309](), [qwen_server/workstation_server.py:323-384]()

### Chat Tab Routing

The Chat tab routes based on plugin selection:

```python
def bot(history, chosen_plug):
    if chosen_plug == CI_OPTION:  # Code Interpreter
        # Prepare message with optional file
        if app_global_para['uploaded_ci_file'] and app_global_para['is_first_upload']:
            message = [{
                'role': 'user',
                'content': [
                    {'text': history[-1][0].text},
                    {'file': app_global_para['uploaded_ci_file']}
                ],
                'name': 'ci'
            }]
        else:
            message = [{'role': 'user', 'content': history[-1][0].text, 'name': 'ci'}]
        
        # Use ReActChat with code_interpreter
        func_assistant = ReActChat(function_list=['code_interpreter'], llm=llm_config)
        response = func_assistant.run(messages=messages)
    
    else:  # Document QA
        content = [{'text': history[-1][0].text}]
        
        # Add checked browsing history files
        for record in read_meta_data_by_condition(meta_file, 
                                                   time_limit=app_global_para['time'], 
                                                   checked=True):
            content.append({'file': record['url']})
        
        # Use Assistant with RAG
        qa_assistant = Assistant(llm=llm_config)
        message = [{'role': 'user', 'content': content}]
        response = qa_assistant.run(messages=messages, 
                                    max_ref_token=server_config.server.max_ref_token)
```

Sources: [qwen_server/workstation_server.py:245-309]()

### Editor Tab Routing

The Editor tab uses special command flags for routing:

| Flag | Value | Target Agent | Description |
|------|-------|--------------|-------------|
| `CODE_FLAG` | `/code` | `ReActChat(['code_interpreter'])` | Execute Python code in sandbox |
| `PLUGIN_FLAG` | `/plug` | `ReActChat(['code_interpreter', 'image_gen'])` | Use multiple plugins |
| `TITLE_FLAG` | `/title` | `ArticleAgent(full_article=True)` | Generate complete article with outline |
| None | - | `ArticleAgent(full_article=False)` | Continue writing from context |

```python
CODE_FLAG = '/code'
PLUGIN_FLAG = '/plug'
TITLE_FLAG = '/title'

def generate(context):
    sp_query = get_last_one_line_context(context)
    
    if CODE_FLAG in sp_query:
        sp_query = sp_query.split(CODE_FLAG)[-1]
        func_assistant = ReActChat(function_list=['code_interpreter'], llm=llm_config)
        response = func_assistant.run(messages=[{'role': 'user', 'content': sp_query}])
    
    elif PLUGIN_FLAG in sp_query:
        sp_query = sp_query.split(PLUGIN_FLAG)[-1]
        func_assistant = ReActChat(
            function_list=['code_interpreter', 'image_gen'], 
            llm=llm_config
        )
        response = func_assistant.run(messages=[{'role': 'user', 'content': sp_query}])
    
    else:  # Article generation
        full_article = TITLE_FLAG in sp_query
        writing_assistant = ArticleAgent(llm=llm_config)
        response = writing_assistant.run(messages=messages, full_article=full_article)
```

Sources: [qwen_server/workstation_server.py:61-63](), [qwen_server/workstation_server.py:323-384]()

### Message Filtering for Agent Context

The workstation server implements message filtering to provide agents with clean, context-appropriate message history:

```python
def keep_only_files_for_name(messages, name):
    """Remove files from messages not intended for specified agent."""
    new_messages = []
    for message in messages:
        if message['role'] == 'user' and ('name' not in message or message['name'] != name):
            # Remove files from non-matching user messages
            if isinstance(message['content'], list):
                new_content = []
                for item in message['content']:
                    for k, v in item.items():
                        if k != 'file':  # Keep non-file items
                            new_content.append(item)
                new_messages.append({'role': message['role'], 'content': new_content})
            else:
                new_messages.append(message)
        else:
            new_messages.append(message)
    return new_messages
```

This ensures that:
- Code Interpreter agent (`name='ci'`) only receives files uploaded for code execution
- Document QA agent receives files from browsing history
- Previous file uploads don't contaminate unrelated agent contexts

Sources: [qwen_server/workstation_server.py:226-242]()

## Usage Patterns and Best Practices

### MemoAssistant Usage Patterns

**Long Conversation Sessions:**
```python
llm_cfg = {'model': 'qwen-max', 'api_key': 'your-key'}
agent = MemoAssistant(llm=llm_cfg)

# Initial conversation - agent stores preferences
messages = [
    {'role': 'user', 'content': 'I prefer concise answers and examples in Python.'}
]
for response in agent.run(messages):
    pass

# Much later in conversation - agent recalls preferences
messages.append({'role': 'user', 'content': 'Explain recursion to me.'})
for response in agent.run(messages):
    # Agent retrieves stored preferences and adjusts response style
    print(response[-1]['content'])
```

**Explicit Storage Management:**
The agent can be instructed to store or retrieve specific information:
```python
messages = [
    {'role': 'user', 'content': 'Remember that I work at Alibaba as a software engineer.'}
]
# Agent will use storage tool to persist this information

messages.append({'role': 'user', 'content': 'Where do I work?'})
# Agent retrieves from storage without needing to re-read entire conversation
```

### ArticleAgent Usage Patterns

**Incremental Writing:**
```python
llm_cfg = {'model': 'qwen-max'}
writer = ArticleAgent(llm=llm_cfg)

# Start article
messages = [{'role': 'user', 'content': 'The benefits of cloud computing'}]
for response in writer.run(messages, full_article=False):
    current_text = response[-1]['content']

# Continue from where it left off
messages.append({'role': 'assistant', 'content': current_text})
messages.append({'role': 'user', 'content': 'Continue writing'})
for response in writer.run(messages, full_article=False):
    extended_text = response[-1]['content']
```

**Full Article with References:**
```python
# Generate complete article with planning and references
messages = [{
    'role': 'user',
    'content': [
        {'text': 'Write a comprehensive guide to microservices architecture'},
        {'file': './docs/microservices_overview.pdf'},
        {'file': './docs/best_practices.pdf'}
    ]
}]

for response in writer.run(messages, full_article=True, max_ref_token=8000):
    # Agent generates outline, then writes each section
    print(response[-1]['content'])
```

### Memory Agent Usage Patterns

**Batch File Processing:**
```python
from qwen_agent.memory import Memory

mem = Memory(rag_cfg={
    'max_ref_token': 6000,
    'parser_page_size': 800,
    'rag_searchers': ['hybrid_search']
})

# Process multiple documents
messages = [{
    'role': 'user',
    'content': [
        {'file': './reports/q1_2024.pdf'},
        {'file': './reports/q2_2024.pdf'},
        {'file': './reports/q3_2024.pdf'},
        {'text': 'What were the key revenue trends across quarters?'}
    ]
}]

for response in mem.run(messages):
    knowledge = response[-1]['content']
    # Use extracted knowledge in downstream agents
```

**Pre-processing for Assistant:**
```python
# Memory is used internally by Assistant, but can be used separately
mem = Memory()

# Pre-process files
*_, last = mem.run([{'role': 'user', 'content': [{'file': './technical_spec.pdf'}]}])

# Files are now cached and indexed for fast retrieval
```

Sources: [qwen_agent/agents/memo_assistant.py:41-64](), [qwen_agent/memory/memory.py:81-144]()

### Combining Specialized Agents

Specialized agents can be combined in workflows:

```python
from qwen_agent.agents import Assistant, MemoAssistant, ArticleAgent
from qwen_agent.memory import Memory

# 1. Use Memory to pre-process reference materials
mem = Memory(rag_cfg={'max_ref_token': 6000})
files = ['./research/paper1.pdf', './research/paper2.pdf']
*_, knowledge = mem.run([{'role': 'user', 'content': [{'file': f} for f in files]}])

# 2. Use MemoAssistant for interactive research
research_agent = MemoAssistant(llm={'model': 'qwen-max'})
messages = [{'role': 'user', 'content': 'Summarize key findings from the papers'}]
for response in research_agent.run(messages):
    # Agent can store important findings
    pass

# 3. Use ArticleAgent to generate report
writer = ArticleAgent(llm={'model': 'qwen-max'}, files=files)
messages = [{'role': 'user', 'content': 'Write a comprehensive research report'}]
for response in writer.run(messages, full_article=True):
    report = response[-1]['content']
```

### Configuration Trade-offs

| Agent | Memory Usage | Latency | Best For |
|-------|-------------|---------|----------|
| `MemoAssistant` | Medium (storage reads) | Low | Long conversations, personal assistants |
| `ArticleAgent` | High (RAG processing) | Medium-High | Content generation, report writing |
| `Memory` | High (document indexing) | High (first call), Low (cached) | Batch document processing, knowledge extraction |

**Optimization Tips:**
- Use `Memory` agent separately for batch pre-processing before main conversation
- Configure `max_ref_token` based on expected reference material volume
- Set `parser_page_size` smaller for precise retrieval, larger for broader context
- Choose `rag_searchers` based on query type (keyword for factual, hybrid for conceptual)

Sources: [qwen_agent/memory/memory.py:44-60]()

## Summary

The multi-agent coordination system in Qwen-Agent provides:

1. **MultiAgentHub**: Base orchestration class for managing multiple agents
2. **GroupChat**: Implementation for multi-agent conversations with mention support and round control
3. **GroupChatCreator**: Dynamic agent configuration generation
4. **Human-in-the-loop**: Seamless integration of human participants using `is_human` flag and `PENDING_USER_INPUT`
5. **Agent selection**: Mention-based and automatic selection strategies
6. **Gradio integration**: Web UI for interactive multi-agent conversations
7. **Configuration flexibility**: JSON-based agent definition with tools, knowledge, and instructions

The system enables complex multi-agent workflows where specialized agents collaborate, share context, and coordinate their actions to solve problems that require diverse capabilities.

Sources: [qwen_agent/__init__.py:1-23](), [examples/group_chat_demo.py:1-324](), [qwen_agent/settings.py:1-40]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/llm/base.py](qwen_agent/llm/base.py)
- [qwen_agent/llm/function_calling.py](qwen_agent/llm/function_calling.py)

</details>



## Purpose and Scope

This document covers the LLM integration layer in Qwen-Agent, which provides a unified abstraction for interacting with various language model backends. The integration layer sits between the Agent Layer and external LLM services, handling message preprocessing, API communication, response postprocessing, caching, and error recovery.

For detailed information on specific backend implementations, see:
- [DashScope Integration](#3.2) - Alibaba Cloud's DashScope API
- [OpenAI-Compatible Integration](#3.3) - vLLM, Ollama, and other OpenAI API servers
- [Local Model Integration](#3.4) - OpenVINO and Transformers backends
- [Function Calling System](#3.5) - Tool integration capabilities

For information on how agents use LLMs, see [Agent Base Classes](#2.1).

## Architecture Overview

The LLM integration layer uses a **registry pattern** to support multiple backends with runtime selection. All backends implement a common interface defined by `BaseChatModel`, with optional extensions like `BaseFnCallModel` for function calling support.

**LLM Integration Architecture**

```mermaid
graph TB
    subgraph "Agent Layer"
        Agent["Agent.run()"]
    end
    
    subgraph "LLM Abstraction"
        Registry["LLM_REGISTRY"]
        BaseChatModel["BaseChatModel<br/>Abstract Interface"]
        BaseFnCallModel["BaseFnCallModel<br/>+Function Calling"]
    end
    
    subgraph "Backend Implementations"
        QwenDS["QwenChatAtDS"]
        QwenVLDS["QwenVLChatAtDS"]
        QwenAudioDS["QwenAudioChatAtDS"]
        TextOAI["TextChatAtOAI"]
        QwenVLOAI["QwenVLChatAtOAI"]
        OpenVINO["OpenVINO"]
        Transformers["Transformers"]
    end
    
    subgraph "External Services"
        DashScopeAPI["DashScope API"]
        OpenAIAPI["OpenAI API<br/>vLLM/Ollama"]
        LocalFiles["Local Models"]
    end
    
    Agent -->|"llm.chat(messages, functions)"| BaseChatModel
    BaseChatModel <|-- BaseFnCallModel
    
    Registry -->|"instantiate"| BaseFnCallModel
    
    BaseFnCallModel <|-- QwenDS
    BaseFnCallModel <|-- QwenVLDS
    BaseFnCallModel <|-- QwenAudioDS
    BaseFnCallModel <|-- TextOAI
    BaseFnCallModel <|-- QwenVLOAI
    BaseFnCallModel <|-- OpenVINO
    BaseFnCallModel <|-- Transformers
    
    QwenDS --> DashScopeAPI
    QwenVLDS --> DashScopeAPI
    QwenAudioDS --> DashScopeAPI
    TextOAI --> OpenAIAPI
    QwenVLOAI --> OpenAIAPI
    OpenVINO --> LocalFiles
    Transformers --> LocalFiles
```

Sources: [qwen_agent/llm/base.py:32-42](), [qwen_agent/llm/function_calling.py:23-40]()

## LLM Registry and Model Selection

The `LLM_REGISTRY` dictionary maps model type strings to their implementation classes. Models register themselves using the `@register_llm` decorator:

```python
LLM_REGISTRY = {}

def register_llm(model_type):
    def decorator(cls):
        LLM_REGISTRY[model_type] = cls
        return cls
    return decorator
```

When an agent initializes, it uses the `model_type` field from the `llm` configuration to look up and instantiate the appropriate backend:

| Configuration Field | Description | Example Values |
|---------------------|-------------|----------------|
| `model_type` | Backend implementation to use | `'qwen_dashscope'`, `'oai'`, `'openvino'`, `'hf'` |
| `model` | Specific model name | `'qwen-max'`, `'gpt-4'`, `'qwen2.5-72b-instruct'` |
| `generate_cfg` | LLM generation parameters | `{'temperature': 0.7, 'top_p': 0.8}` |
| `cache_dir` | Directory for response caching | `'/path/to/cache'` |

Sources: [qwen_agent/llm/base.py:32-42](), [qwen_agent/llm/base.py:78-109]()

## BaseChatModel Interface

`BaseChatModel` is the abstract base class that defines the common interface for all LLM backends. Key properties and methods:

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `support_multimodal_input` | `bool` | Whether model accepts images/files in input |
| `support_multimodal_output` | `bool` | Whether model can generate multimodal content |
| `support_audio_input` | `bool` | Whether model accepts audio input |
| `model` | `str` | Model name/identifier |
| `generate_cfg` | `dict` | Generation configuration |
| `cache` | `diskcache.Cache` or `None` | Disk cache instance |

**Primary Methods:**

```python
class BaseChatModel(ABC):
    def chat(
        self,
        messages: List[Union[Message, Dict]],
        functions: Optional[List[Dict]] = None,
        stream: bool = True,
        delta_stream: bool = False,
        extra_generate_cfg: Optional[Dict] = None,
    ) -> Union[List[Message], Iterator[List[Message]]]:
        """Main interface for LLM interaction"""
        
    def quick_chat(self, prompt: str) -> str:
        """Simplified interface for single-turn text chat"""
    
    @abstractmethod
    def _chat_stream(self, messages, delta_stream, generate_cfg) -> Iterator[List[Message]]:
        """Backend-specific streaming implementation"""
    
    @abstractmethod
    def _chat_no_stream(self, messages, generate_cfg) -> List[Message]:
        """Backend-specific non-streaming implementation"""
```

Sources: [qwen_agent/llm/base.py:61-117](), [qwen_agent/llm/base.py:118-139](), [qwen_agent/llm/base.py:292-339]()

## Message Processing Pipeline

The `chat()` method orchestrates a multi-stage pipeline for processing messages:

**Message Processing Flow**

```mermaid
flowchart TD
    Input["Input Messages<br/>List[Message | Dict]"]
    
    Normalize["Normalize to List[Message]"]
    CacheLookup["Cache Lookup<br/>diskcache"]
    
    AddSystem["Add DEFAULT_SYSTEM_MESSAGE<br/>if needed"]
    Truncate["Token Truncation<br/>_truncate_input_messages_roughly()"]
    
    Preprocess["_preprocess_messages()<br/>- format_as_multimodal_message()<br/>- Add upload info"]
    
    TextOnly["Convert to text-only<br/>if !support_multimodal_input"]
    
    APICall["_chat() or<br/>_chat_with_functions()"]
    
    Postprocess["_postprocess_messages()<br/>- Remove upload info<br/>- _postprocess_stop_words()"]
    
    Format["Format output<br/>_format_as_text_messages()"]
    
    CacheStore["Cache Store"]
    
    Output["Output Messages<br/>List[Message] or Iterator"]
    
    Input --> Normalize
    Normalize --> CacheLookup
    CacheLookup -->|"cache hit"| Output
    CacheLookup -->|"cache miss"| AddSystem
    AddSystem --> Truncate
    Truncate --> Preprocess
    Preprocess --> TextOnly
    TextOnly --> APICall
    APICall --> Postprocess
    Postprocess --> Format
    Format --> CacheStore
    CacheStore --> Output
```

Sources: [qwen_agent/llm/base.py:118-290](), [qwen_agent/llm/base.py:341-406]()

### Preprocessing

The `_preprocess_messages()` method transforms input messages into the format expected by the LLM backend:

1. **Message Normalization**: Converts file paths and URLs to proper `ContentItem` objects using `format_as_multimodal_message()`
2. **Upload Info Injection**: Adds text descriptions of uploaded files (e.g., "Image uploaded: file.png") when the model doesn't support native multimodal input
3. **Text-Only Conversion**: For non-multimodal backends, converts all content to plain text using `format_as_text_message()`

Sources: [qwen_agent/llm/base.py:341-362](), [qwen_agent/llm/base.py:212-218]()

### Postprocessing

The `_postprocess_messages()` method cleans up LLM responses:

1. **Remove Upload Info**: Strips the added file upload descriptions
2. **Stop Word Processing**: Truncates output at stop words using `_postprocess_stop_words()`
3. **Partial Stop Word Removal**: Removes incomplete stop words (e.g., "Observation" when the full stop word is "Observation:")

Sources: [qwen_agent/llm/base.py:364-391](), [qwen_agent/llm/base.py:547-599]()

## Caching System

When `cache_dir` is provided in the LLM configuration, `BaseChatModel` uses `diskcache` for persistent caching of LLM responses:

**Cache Key Construction:**
```python
cache_key = dict(
    messages=messages,
    functions=functions,
    extra_generate_cfg=extra_generate_cfg
)
cache_key: str = json_dumps_compact(cache_key, sort_keys=True)
```

**Cache Behavior:**
- Cache lookup occurs before any message preprocessing
- Cache hit returns immediately without API call
- Cache miss stores the final response after all postprocessing
- Cache is disabled if `diskcache` is not installed

This caching is particularly useful for:
- Repeated development/testing runs
- Avoiding redundant API calls for identical inputs
- Reducing costs for cloud LLM services

Sources: [qwen_agent/llm/base.py:98-109](), [qwen_agent/llm/base.py:156-167](), [qwen_agent/llm/base.py:267-268](), [qwen_agent/llm/base.py:287-288]()

## Retry Mechanisms

`BaseChatModel` implements automatic retry with exponential backoff for handling transient API failures:

**Retry Configuration:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_retries` | `0` | Maximum retry attempts (0 = no retry) |
| `exponential_base` | `2.0` | Backoff multiplier |
| `max_delay` | `300.0` | Maximum delay in seconds |

**Retry Logic:**

```mermaid
flowchart TD
    CallAPI["Call LLM API"]
    Success["Return Response"]
    Error["Catch ModelServiceError"]
    
    Check400["Error code == '400'<br/>(Bad Request)?"]
    CheckHarmful["Harmful content<br/>detected?"]
    CheckContextLength["'maximum context length'<br/>in error?"]
    CheckMaxRetries["num_retries >=<br/>max_retries?"]
    
    Backoff["Exponential Backoff<br/>delay = min(delay * 2, 300) * jitter<br/>time.sleep(delay)"]
    
    Raise["Raise Error"]
    
    CallAPI --> Error
    CallAPI --> Success
    Error --> Check400
    Check400 -->|"Yes"| Raise
    Check400 -->|"No"| CheckHarmful
    CheckHarmful -->|"Yes"| Raise
    CheckHarmful -->|"No"| CheckContextLength
    CheckContextLength -->|"Yes"| Raise
    CheckContextLength -->|"No"| CheckMaxRetries
    CheckMaxRetries -->|"Yes"| Raise
    CheckMaxRetries -->|"No"| Backoff
    Backoff --> CallAPI
```

The retry mechanism wraps both streaming and non-streaming calls using `retry_model_service()` and `retry_model_service_iterator()`:

Sources: [qwen_agent/llm/base.py:83](), [qwen_agent/llm/base.py:253-259](), [qwen_agent/llm/base.py:807-875]()

## Token Truncation

When input messages exceed `max_input_tokens`, the `_truncate_input_messages_roughly()` function intelligently removes or truncates content to fit within the limit:

**Truncation Strategy (Multi-Stage):**

1. **Preserve System Message**: System message (if present) is always kept
2. **Group by Turns**: Messages are grouped into user-assistant turns
3. **Stage 1 - Minimize Function Results**: Truncate or omit function call results (role=FUNCTION)
4. **Stage 2 - Remove Middle Steps**: Remove complete intermediate turns
5. **Stage 3 - Truncate Last Turn Functions**: Shorten function results in the most recent turn
6. **Stage 4 - Truncate Content**: Truncate user/assistant message content with `keep_both_sides=True`

**Turn Structure:**
```
Turn 1: [USER] -> [ASSISTANT] -> [FUNCTION] -> [ASSISTANT]
Turn 2: [USER] -> [ASSISTANT] -> [FUNCTION]
...
```

The truncation prioritizes:
- Keeping the system message intact
- Preserving the most recent turn (most important context)
- Keeping function call messages over function results
- Using middle truncation (`keep_both_sides=True`) to preserve both start and end of long content

| Configuration | Default | Description |
|---------------|---------|-------------|
| `max_input_tokens` | `DEFAULT_MAX_INPUT_TOKENS` | Maximum tokens for input messages |

Sources: [qwen_agent/llm/base.py:189-195](), [qwen_agent/llm/base.py:602-804]()

## Function Calling Extension

`BaseFnCallModel` extends `BaseChatModel` to support tool/function calling through prompt engineering:

**Function Calling Architecture**

```mermaid
graph TB
    BaseFnCallModel["BaseFnCallModel"]
    FnCallPrompt["fncall_prompt<br/>Interface"]
    
    QwenPrompt["QwenFnCallPrompt<br/>fncall_prompt_type='qwen'"]
    NousPrompt["NousFnCallPrompt<br/>fncall_prompt_type='nous'"]
    
    Preprocess["preprocess_fncall_messages()<br/>- Inject function definitions<br/>- Format function call XML"]
    Postprocess["postprocess_fncall_messages()<br/>- Parse function calls from response<br/>- Extract thought_in_content"]
    
    BaseFnCallModel --> FnCallPrompt
    FnCallPrompt <|.. QwenPrompt
    FnCallPrompt <|.. NousPrompt
    
    QwenPrompt --> Preprocess
    QwenPrompt --> Postprocess
    NousPrompt --> Preprocess
    NousPrompt --> Postprocess
```

**Key Methods:**

The `BaseFnCallModel` overrides preprocessing and postprocessing to inject function calling logic:

```python
class BaseFnCallModel(BaseChatModel, ABC):
    def _preprocess_messages(self, messages, lang, generate_cfg, functions, use_raw_api):
        # Inject function definitions and format function call history
        messages = self.fncall_prompt.preprocess_fncall_messages(
            messages=messages,
            functions=functions,
            lang=lang,
            parallel_function_calls=generate_cfg.get('parallel_function_calls', False),
            function_choice=generate_cfg.get('function_choice', 'auto'),
        )
        return messages
    
    def _postprocess_messages(self, messages, fncall_mode, generate_cfg):
        # Parse function calls from LLM response
        messages = self.fncall_prompt.postprocess_fncall_messages(
            messages=messages,
            parallel_function_calls=generate_cfg.get('parallel_function_calls', False),
            function_choice=generate_cfg.get('function_choice', 'auto'),
            thought_in_content=generate_cfg.get('thought_in_content', False),
        )
        return messages
```

**Function Choice Modes:**

| Mode | Behavior |
|------|----------|
| `'auto'` | LLM decides whether to call a function |
| `'none'` | Function calling disabled, messages converted to text |
| `<function_name>` | Force LLM to call specific function |

When `function_choice='none'`, function call messages are converted to plain text user messages using `_remove_fncall_messages()`:

- `role=ASSISTANT` with `function_call` → Text: "The tool '{name}' was called with these arguments: {args}"
- `role=FUNCTION` → Text: "The tool has returned the following result: {result}"

Sources: [qwen_agent/llm/function_calling.py:23-165]()

## Raw API Mode

For backends that natively support function calling (like DashScope), the `use_raw_api` flag bypasses the prompt engineering layer and uses the backend's native tool calling API:

**Configuration:**
```python
llm_cfg = {
    'model': 'qwen-max',
    'model_type': 'qwen_dashscope',
    'generate_cfg': {
        'use_raw_api': True  # or set QWEN_AGENT_USE_RAW_API=true
    }
}
```

When `use_raw_api=True`:
- Functions are converted to OpenAI tool format
- Preprocessing/postprocessing is skipped
- Only full streaming mode is supported
- Messages are converted using `_conv_qwen_agent_messages_to_oai()`

This provides better performance and more accurate function calling for models that support it natively.

Sources: [qwen_agent/llm/base.py:89-96](), [qwen_agent/llm/base.py:220-223](), [qwen_agent/llm/base.py:407-420]()

## Configuration Reference

**LLM Configuration Structure:**

```python
llm_cfg = {
    'model': str,           # Model name (e.g., 'qwen-max', 'gpt-4')
    'model_type': str,      # Backend type (e.g., 'qwen_dashscope', 'oai')
    'cache_dir': str,       # Optional: path for response caching
    'generate_cfg': {
        # Generation parameters
        'temperature': float,          # Default varies by model
        'top_p': float,
        'seed': int,                   # Auto-generated if not provided
        'max_input_tokens': int,       # Default: DEFAULT_MAX_INPUT_TOKENS
        'max_retries': int,            # Default: 0
        'stop': List[str],             # Stop words
        
        # Function calling (BaseFnCallModel only)
        'fncall_prompt_type': str,     # 'qwen' or 'nous'
        'parallel_function_calls': bool,
        'function_choice': str,        # 'auto', 'none', or function name
        'thought_in_content': bool,
        
        # Backend-specific
        'use_raw_api': bool,           # Use native API instead of prompt engineering
        'lang': str,                   # 'en' or 'zh' (auto-detected if not set)
        # ... model-specific parameters
    }
}
```

Sources: [qwen_agent/llm/base.py:78-109](), [qwen_agent/llm/base.py:176-184](), [qwen_agent/llm/function_calling.py:27-39]()

---

# Page: LLM Abstraction Layer

# LLM Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/llm/__init__.py](qwen_agent/llm/__init__.py)
- [qwen_agent/llm/base.py](qwen_agent/llm/base.py)
- [qwen_agent/llm/function_calling.py](qwen_agent/llm/function_calling.py)
- [qwen_agent/utils/utils.py](qwen_agent/utils/utils.py)

</details>



## Purpose and Scope

This document describes the LLM abstraction layer in Qwen-Agent, which provides a unified interface for interacting with language models across different backends. The abstraction layer handles message formatting, token management, caching, error handling, and retry logic to ensure consistent behavior regardless of the underlying LLM service.

For information about specific LLM backend implementations, see [DashScope Integration](#3.2), [OpenAI-Compatible Integration](#3.3), and [Local Model Integration](#3.4). For function calling capabilities built on top of this layer, see [Function Calling System](#3.5). For agent-level integration details, see [Agent Base Classes](#2.1).

Sources: [qwen_agent/llm/base.py:1-882](), [qwen_agent/llm/__init__.py:1-118]()

## Architecture Overview

The LLM abstraction layer uses a two-level inheritance hierarchy to separate core chat functionality from function calling capabilities. The `BaseChatModel` class provides the foundational interface, while `BaseFnCallModel` extends it with tool integration support.

### Class Hierarchy

```mermaid
classDiagram
    class BaseChatModel {
        +str model
        +dict generate_cfg
        +Cache cache
        +int max_retries
        +bool use_raw_api
        +chat(messages, functions, stream, delta_stream) List~Message~
        +quick_chat(prompt) str
        #_chat_stream(messages, delta_stream, generate_cfg) Iterator
        #_chat_no_stream(messages, generate_cfg) List~Message~
        #_preprocess_messages(messages, lang, generate_cfg, functions) List~Message~
        #_postprocess_messages(messages, fncall_mode, generate_cfg) List~Message~
    }
    
    class BaseFnCallModel {
        +FnCallPrompt fncall_prompt
        #_remove_fncall_messages(messages, lang) List~Message~
        #_chat_with_functions(messages, functions, stream, delta_stream, generate_cfg, lang) Iterator
    }
    
    class QwenChatAtDS {
        +_chat_stream()
        +_chat_no_stream()
    }
    
    class TextChatAtOAI {
        +str model_server
        +_chat_stream()
        +_chat_no_stream()
    }
    
    class OpenVINO {
        +str ov_model_dir
        +_chat_stream()
        +_chat_no_stream()
    }
    
    class Transformers {
        +str model_path
        +_chat_stream()
        +_chat_no_stream()
    }
    
    BaseChatModel <|-- BaseFnCallModel
    BaseFnCallModel <|-- QwenChatAtDS
    BaseFnCallModel <|-- TextChatAtOAI
    BaseFnCallModel <|-- OpenVINO
    BaseFnCallModel <|-- Transformers
```

Sources: [qwen_agent/llm/base.py:61-406](), [qwen_agent/llm/function_calling.py:23-146]()

### LLM Registry System

The framework uses a global registry pattern to enable runtime selection of LLM backends. The `LLM_REGISTRY` dictionary maps model type strings to implementation classes, populated via the `@register_llm` decorator.

```mermaid
graph LR
    subgraph "Initialization"
        get_chat_model["get_chat_model(cfg)"]
        deduce["Deduce model_type<br/>from cfg"]
    end
    
    subgraph "LLM_REGISTRY"
        registry["LLM_REGISTRY dict"]
        qwen_ds["'qwen_dashscope'<br/>→ QwenChatAtDS"]
        qwenvl_ds["'qwenvl_dashscope'<br/>→ QwenVLChatAtDS"]
        oai["'oai'<br/>→ TextChatAtOAI"]
        azure["'azure'<br/>→ TextChatAtAzure"]
        openvino["'openvino'<br/>→ OpenVINO"]
        transformers["'transformers'<br/>→ Transformers"]
    end
    
    subgraph "Instantiation"
        cls["Selected Class"]
        instance["BaseChatModel instance"]
    end
    
    get_chat_model --> deduce
    deduce --> registry
    registry --> qwen_ds
    registry --> qwenvl_ds
    registry --> oai
    registry --> azure
    registry --> openvino
    registry --> transformers
    qwen_ds --> cls
    qwenvl_ds --> cls
    oai --> cls
    azure --> cls
    openvino --> cls
    transformers --> cls
    cls --> instance
```

The `get_chat_model()` function performs type deduction based on configuration parameters:

| Configuration Pattern | Deduced `model_type` | Implementation |
|----------------------|---------------------|----------------|
| `azure_endpoint` present | `azure` | `TextChatAtAzure` |
| `model_server` starts with `http` | `oai` | `TextChatAtOAI` |
| `model` contains `-vl` | `qwenvl_dashscope` | `QwenVLChatAtDS` |
| `model` contains `-audio` | `qwenaudio_dashscope` | `QwenAudioChatAtDS` |
| `model` contains `qwen` | `qwen_dashscope` | `QwenChatAtDS` |

Sources: [qwen_agent/llm/__init__.py:31-101](), [qwen_agent/llm/base.py:32-41]()

## Chat Interface

The `chat()` method is the primary interface for LLM interaction. It accepts messages, optional function definitions, and generation parameters, returning either complete responses or streaming iterators.

### Method Signature

```python
def chat(
    messages: List[Union[Message, Dict]],
    functions: Optional[List[Dict]] = None,
    stream: bool = True,
    delta_stream: bool = False,
    extra_generate_cfg: Optional[Dict] = None,
) -> Union[List[Message], Iterator[List[Message]]]
```

### Processing Pipeline

```mermaid
flowchart TD
    input["Input: messages, functions,<br/>stream, extra_generate_cfg"]
    unify["Unify to List[Message]<br/>[base.py:142-151]"]
    cache_lookup["Cache Lookup<br/>json_dumps_compact(key)<br/>[base.py:157-167]"]
    cache_hit{"Cache Hit?"}
    merge_cfg["merge_generate_cfgs()<br/>[base.py:176]"]
    add_system["Add DEFAULT_SYSTEM_MESSAGE<br/>if needed [base.py:186-187]"]
    truncate["_truncate_input_messages_roughly()<br/>[base.py:192-195]"]
    preprocess["_preprocess_messages()<br/>format_as_multimodal_message<br/>[base.py:212-218]"]
    raw_api{"use_raw_api?"}
    raw_chat["raw_chat()<br/>[base.py:223]"]
    fncall_mode{"functions<br/>provided?"}
    chat_fn["_chat_with_functions()<br/>[base.py:232-239]"]
    chat_simple["_chat() or<br/>_continue_assistant_response()<br/>[base.py:246-251]"]
    retry["retry_model_service<br/>or retry_model_service_iterator<br/>[base.py:257-259]"]
    postprocess["_postprocess_messages()<br/>or _postprocess_messages_iterator()<br/>[base.py:264-290]"]
    cache_set["Cache Set<br/>[base.py:268, 288]"]
    output["Output: List[Message]<br/>or Iterator[List[Message]]"]
    
    input --> unify
    unify --> cache_lookup
    cache_lookup --> cache_hit
    cache_hit -->|Yes| output
    cache_hit -->|No| merge_cfg
    merge_cfg --> add_system
    add_system --> truncate
    truncate --> preprocess
    preprocess --> raw_api
    raw_api -->|Yes| raw_chat
    raw_api -->|No| fncall_mode
    fncall_mode -->|Yes| chat_fn
    fncall_mode -->|No| chat_simple
    raw_chat --> output
    chat_fn --> retry
    chat_simple --> retry
    retry --> postprocess
    postprocess --> cache_set
    cache_set --> output
```

Sources: [qwen_agent/llm/base.py:118-290]()

### Input/Output Type Conversion

The `chat()` method accepts both `Message` objects and dictionaries. The return type matches the input type:

- Input contains `dict` → Returns `List[dict]` or `Iterator[List[dict]]`
- Input contains `Message` → Returns `List[Message]` or `Iterator[List[Message]]`

This conversion is handled by `_convert_messages_to_target_type()` and `_convert_messages_iterator_to_target_type()`.

Sources: [qwen_agent/llm/base.py:142-151](), [qwen_agent/llm/base.py:392-405]()

## Message Preprocessing

Message preprocessing transforms raw input into LLM-compatible format through several stages:

### Preprocessing Pipeline

```mermaid
graph TB
    subgraph "Stage 1: Multimodal Formatting"
        format["format_as_multimodal_message()<br/>[utils.py:329-424]"]
        extract_files["Extract 'file' ContentItems"]
        add_upload["Add upload info text<br/>e.g. '(Uploaded [file](name.pdf))'"]
    end
    
    subgraph "Stage 2: Language Detection"
        detect_lang["has_chinese_messages()<br/>[utils.py:102-107]"]
        lang_result["lang: 'zh' or 'en'"]
    end
    
    subgraph "Stage 3: System Message"
        check_system{"messages[0].role<br/>== SYSTEM?"}
        add_default["Prepend DEFAULT_SYSTEM_MESSAGE<br/>[base.py:186-187]"]
    end
    
    subgraph "Stage 4: Function Calling"
        has_fn{"functions provided?"}
        fn_preprocess["fncall_prompt.preprocess_fncall_messages()<br/>[function_calling.py:59-65]"]
        remove_fn["_remove_fncall_messages()<br/>[function_calling.py:84-118]"]
    end
    
    subgraph "Stage 5: Modality Support"
        multimodal{"support_multimodal_input?"}
        to_text["format_as_text_message()<br/>[base.py:218]"]
    end
    
    format --> extract_files
    extract_files --> add_upload
    add_upload --> detect_lang
    detect_lang --> lang_result
    lang_result --> check_system
    check_system -->|No| add_default
    check_system -->|Yes| has_fn
    add_default --> has_fn
    has_fn -->|Yes| fn_preprocess
    has_fn -->|No with function_choice='none'| remove_fn
    fn_preprocess --> multimodal
    remove_fn --> multimodal
    has_fn -->|No| multimodal
    multimodal -->|No| to_text
    multimodal -->|Yes| output["Preprocessed messages"]
    to_text --> output
```

### Upload Info Generation

When `add_upload_info=True`, the system generates human-readable text indicating uploaded files. The format varies by language and content type:

| Content Type | English | Chinese |
|-------------|---------|---------|
| Image | `![image](filename.jpg)` | `![图片](filename.jpg)` |
| Video | `![video](filename.mp4)` | `![视频](filename.mp4)` |
| Audio | `![audio](filename.wav)` | `![音频](filename.wav)` |
| File | `[file](filename.pdf)` | `[文件](filename.pdf)` |

The complete upload info is wrapped as: `(Uploaded ![image](a.jpg) [file](b.pdf))` (English) or `（上传了 ![图片](a.jpg) [文件](b.pdf)）` (Chinese).

Sources: [qwen_agent/utils/utils.py:329-424](), [qwen_agent/llm/base.py:341-362]()

## Token Truncation

The `_truncate_input_messages_roughly()` function implements a sophisticated strategy to fit messages within the `max_input_tokens` limit while preserving conversation coherence.

### Truncation Strategy

```mermaid
graph TD
    start["Count tokens per message<br/>[base.py:767-777]"]
    check{"Total ≤<br/>max_input_tokens?"}
    done["Return messages"]
    
    organize["Group messages by user turn<br/>[base.py:768-777]"]
    iterate["For each turn (earliest first)"]
    
    subgraph "Turn Truncation [base.py:645-762]"
        step1["Step 1: Minimize FUNCTION results<br/>Truncate or set to 'omit'<br/>[base.py:684-703]"]
        step2["Step 2: Remove middle steps<br/>Keep first and last step<br/>[base.py:706-723]"]
        step3["Step 3: Truncate FUNCTION in last step<br/>[base.py:726-746]"]
        step4["Step 4: Truncate USER/ASSISTANT<br/>keep_both_sides=True<br/>[base.py:749-762]"]
    end
    
    start --> check
    check -->|Yes| done
    check -->|No| organize
    organize --> iterate
    iterate --> step1
    step1 --> step2
    step2 --> step3
    step3 --> step4
    step4 --> iterate
```

### Truncation Priorities

The algorithm prioritizes message preservation in this order:

1. **System message** - Always preserved (counted against budget)
2. **Last user turn** - Preserved with `keep_both_sides=True` truncation if needed
3. **Function calls** - Preserved over function results
4. **Recent conversation** - Last steps in each turn preserved over middle steps
5. **Function results** - Truncated or replaced with `"omit"` to save tokens

The `_truncate_message()` helper function uses `tokenizer.truncate()` with optional `keep_both_sides` to preserve both beginning and end of long messages.

Sources: [qwen_agent/llm/base.py:602-804]()

## Caching System

The caching system uses `diskcache` to store LLM responses and avoid redundant API calls. Cache keys are deterministic hashes of the input parameters.

### Cache Key Construction

```python
cache_key = dict(
    messages=messages,
    functions=functions,
    extra_generate_cfg=extra_generate_cfg
)
cache_key: str = json_dumps_compact(cache_key, sort_keys=True)
```

The cache lookup occurs early in the `chat()` pipeline (before preprocessing), and cache storage happens after postprocessing. This ensures that cached responses are fully processed and ready to return.

| Operation | Location | Description |
|-----------|----------|-------------|
| Initialization | [base.py:98-109]() | Create `diskcache.Cache` if `cache_dir` provided |
| Lookup | [base.py:157-167]() | Before preprocessing; returns immediately if hit |
| Storage (non-stream) | [base.py:268]() | After postprocessing complete response |
| Storage (stream) | [base.py:287-288]() | After streaming completes; stores final state |

Sources: [qwen_agent/llm/base.py:98-109](), [qwen_agent/llm/base.py:157-167](), [qwen_agent/llm/base.py:267-289]()

## Retry Mechanism

The framework implements exponential backoff retry logic to handle transient errors from LLM services.

### Retry Logic Flow

```mermaid
graph TD
    start["Function call"]
    execute["Execute function"]
    error{"ModelServiceError?"}
    check_retries{"num_retries <br/> max_retries?"}
    check_code{"Error code<br/>or message"}
    
    bad_request["code == '400'"]
    harmful["'inappropriate content'<br/>or 'DataInspectionFailed'"]
    context_length["'maximum context length'"]
    
    backoff["Exponential backoff<br/>delay = min(delay × 2, 300s) × jitter<br/>[base.py:872-874]"]
    sleep["time.sleep(delay)"]
    
    success["Return result"]
    raise_error["Raise exception"]
    
    start --> execute
    execute --> error
    error -->|No| success
    error -->|Yes| check_retries
    check_retries -->|No| raise_error
    check_retries -->|Yes| check_code
    
    check_code --> bad_request
    check_code --> harmful
    check_code --> context_length
    bad_request --> raise_error
    harmful --> raise_error
    context_length --> raise_error
    
    check_code -->|Retryable| backoff
    backoff --> sleep
    sleep --> execute
```

### Non-Retryable Errors

Certain error conditions cause immediate failure without retry:

| Error Type | Detection Pattern | Reason |
|-----------|------------------|---------|
| Bad Request | `code == '400'` | Configuration or input error |
| Content Policy | `code == 'DataInspectionFailed'` or `'inappropriate content'` in message | Safety filter triggered |
| Context Overflow | `'maximum context length'` in message | Input exceeds model limits |
| Max Retries | `num_retries >= max_retries` | Retry budget exhausted |

The retry mechanism uses jitter (`1.0 + random.random()`) to prevent thundering herd problems when multiple clients retry simultaneously.

Sources: [qwen_agent/llm/base.py:807-875]()

## Message Postprocessing

Postprocessing transforms raw LLM outputs into standardized `Message` objects with proper formatting.

### Postprocessing Pipeline

```mermaid
flowchart LR
    raw["Raw LLM output"]
    multimodal["format_as_multimodal_message()<br/>add_upload_info=False<br/>[base.py:371-375]"]
    stopword{"skip_stopword_postproc?"}
    process_stop["_postprocess_stop_words()<br/>[base.py:378]"]
    fncall{"fncall_mode?"}
    parse_fncall["fncall_prompt.postprocess_fncall_messages()<br/>[function_calling.py:76-81]"]
    text_only{"support_multimodal_output?"}
    to_text["_format_as_text_messages()<br/>[base.py:266, 285]"]
    final["Final Message list"]
    
    raw --> multimodal
    multimodal --> stopword
    stopword -->|No| process_stop
    stopword -->|Yes| fncall
    process_stop --> fncall
    fncall -->|Yes| parse_fncall
    fncall -->|No| text_only
    parse_fncall --> text_only
    text_only -->|No| to_text
    text_only -->|Yes| final
    to_text --> final
```

### Stop Word Handling

The `_postprocess_stop_words()` function ensures outputs don't include or end mid-way through stop sequences:

1. **Truncate at stop word** - Remove text from first occurrence of any stop word onward
2. **Remove partial stop words** - If text ends with partial stop word (e.g., `"Observa"` when stop word is `"Observation:"`), remove the partial match
3. **Tokenization-aware** - Uses `tokenizer.tokenize()` to detect partial matches correctly

Example: If `stop=["Observation:"]` and output is `"The answer is 42\nObserva"`, the postprocessor:
- Tokenizes `"Observation:"` → `["Observ", "ation", ":"]`
- Checks for partial match `"Observ"` at text end
- Removes `"Observ"` → Final output: `"The answer is 42\n"`

Sources: [qwen_agent/llm/base.py:364-390](), [qwen_agent/llm/base.py:547-589]()

## Configuration Options

### Core Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | Required | Model identifier (e.g., `"qwen-max"`, `"gpt-4"`) |
| `model_server` | `str` | Auto-detected | API endpoint or `"dashscope"` |
| `model_type` | `str` | Auto-deduced | Registry key for LLM implementation |
| `cache_dir` | `str` | `None` | Directory for response caching |

### Generation Configuration

The `generate_cfg` dictionary supports model-specific parameters plus framework-specific options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_input_tokens` | `int` | `6500` | Maximum tokens for input truncation |
| `max_retries` | `int` | `0` | Number of retry attempts on failure |
| `seed` | `int` | Random | Random seed for reproducibility |
| `stop` | `List[str]` | `[]` | Additional stop sequences |
| `lang` | `'en'` \| `'zh'` | Auto-detected | Language for upload info generation |
| `incremental_output` | `bool` | Auto-set | Enable streaming (DashScope only) |

### Advanced Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_raw_api` | `bool` | `False` (True for qwen3-max) | Bypass preprocessing/postprocessing |
| `function_choice` | `str` | `'auto'` | Control function calling: `'auto'`, `'none'`, or function name |
| `parallel_function_calls` | `bool` | `False` | Allow multiple function calls in one response |
| `thought_in_content` | `bool` | `False` | Include reasoning in content field |
| `skip_stopword_postproc` | `bool` | `False` | Disable stop word postprocessing |

Sources: [qwen_agent/llm/base.py:78-97](), [qwen_agent/llm/base.py:176-228]()

## Multimodal Support Properties

Models declare their multimodal capabilities via properties that affect preprocessing behavior:

```python
@property
def support_multimodal_input(self) -> bool:
    # Does the model accept images/videos natively?
    return False  # Override in subclass

@property
def support_multimodal_output(self) -> bool:
    # Does the model generate non-text content?
    return False  # Override in subclass

@property
def support_audio_input(self) -> bool:
    # Does the model accept audio natively?
    return False  # Override in subclass
```

When `support_multimodal_input=False`, messages are converted to text-only via `format_as_text_message()`. When `support_multimodal_output=False`, outputs are converted to text via `_format_as_text_messages()`.

Sources: [qwen_agent/llm/base.py:64-77](), [qwen_agent/llm/base.py:217-218](), [qwen_agent/llm/base.py:265-266]()

## Special Features

### Quick Chat Interface

The `quick_chat()` method provides a simplified interface for single-turn conversations:

```python
response: str = llm.quick_chat("What is 2+2?")
```

This is equivalent to:
```python
*_, responses = llm.chat(messages=[Message(role=USER, content="What is 2+2?")])
response: str = responses[0].content
```

Sources: [qwen_agent/llm/base.py:111-116]()

### OpenAI-Compatible Interface

The `quick_chat_oai()` method provides temporary OpenAI API compatibility by converting between Qwen-Agent message format and OpenAI's format:

- Converts `role='function'` ↔ `role='tool'`
- Converts `function_call` ↔ `tool_calls` array
- Handles `reasoning_content` field
- Returns OpenAI-style response with fake token usage

Sources: [qwen_agent/llm/base.py:452-533]()

### Response Continuation

When `messages[-1].role == ASSISTANT`, the system enters continuation mode, allowing the model to continue an incomplete assistant response. This is implemented by `_continue_assistant_response()` which combines the last user message with the partial assistant response.

Sources: [qwen_agent/llm/base.py:242-244](), [qwen_agent/llm/base.py:316-322](), [qwen_agent/llm/function_calling.py:138-164]()

---

# Page: DashScope Integration

# DashScope Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/llm/qwen_dashscope.py](qwen_agent/llm/qwen_dashscope.py)
- [qwen_agent/llm/qwenvl_dashscope.py](qwen_agent/llm/qwenvl_dashscope.py)

</details>



## Purpose and Scope

This document explains the integration between Qwen-Agent and Alibaba Cloud's DashScope API service. DashScope provides access to Qwen family models hosted on Alibaba Cloud infrastructure. The integration includes two main implementations: `QwenChatAtDS` for text-based models and `QwenVLChatAtDS` for multimodal (vision-language) models.

For information about the abstract LLM interface that these classes implement, see [LLM Abstraction Layer](#3.1). For function calling protocol details shared across all LLM providers, see [Function Calling System](#3.4).

## Component Overview

The DashScope integration consists of two primary classes registered in the LLM registry:

| Class | Registry Key | Default Model | Capabilities |
|-------|-------------|---------------|--------------|
| `QwenChatAtDS` | `qwen_dashscope` | `qwen-max` | Text chat, function calling, reasoning content |
| `QwenVLChatAtDS` | `qwenvl_dashscope` | `qwen-vl-max` | Multimodal input (images, audio, video), text output |

Both classes extend `BaseFnCallModel` and utilize the official `dashscope` Python SDK for API communication.

```mermaid
graph TB
    BaseFnCallModel["BaseFnCallModel<br/>(base class)"]
    QwenChatAtDS["QwenChatAtDS<br/>@register_llm('qwen_dashscope')"]
    QwenVLChatAtDS["QwenVLChatAtDS<br/>@register_llm('qwenvl_dashscope')"]
    
    DashScopeSDK["dashscope SDK<br/>dashscope.Generation.call<br/>dashscope.MultiModalConversation.call"]
    
    InitFunc["initialize_dashscope()<br/>API key & URL setup"]
    
    BaseFnCallModel --> QwenChatAtDS
    BaseFnCallModel --> QwenVLChatAtDS
    
    QwenChatAtDS --> InitFunc
    QwenVLChatAtDS --> InitFunc
    
    QwenChatAtDS --> DashScopeSDK
    QwenVLChatAtDS --> DashScopeSDK
    
    subgraph "Configuration Sources"
        ConfigDict["llm_cfg dict"]
        EnvVars["Environment Variables<br/>DASHSCOPE_API_KEY<br/>DASHSCOPE_HTTP_URL<br/>DASHSCOPE_WEBSOCKET_URL"]
        GlobalSDK["dashscope.api_key<br/>(global SDK variable)"]
    end
    
    ConfigDict --> InitFunc
    EnvVars --> InitFunc
    GlobalSDK --> InitFunc
```

**Sources:** [qwen_agent/llm/qwen_dashscope.py:1-194](), [qwen_agent/llm/qwenvl_dashscope.py:1-197]()

## QwenChatAtDS - Text Models

### Class Definition and Registration

The `QwenChatAtDS` class provides integration with DashScope's text-based Qwen models. It is registered with the key `'qwen_dashscope'` and defaults to the `qwen-max` model.

```mermaid
graph LR
    subgraph "Initialization Flow"
        Constructor["__init__(cfg)"]
        SetModel["self.model = 'qwen-max'"]
        InitDS["initialize_dashscope(cfg)"]
        SuperInit["super().__init__(cfg)"]
    end
    
    subgraph "Core Methods"
        ChatStream["_chat_stream()<br/>Streaming responses"]
        ChatNoStream["_chat_no_stream()<br/>Non-streaming responses"]
        Continue["_continue_assistant_response()<br/>Continuation handling"]
    end
    
    subgraph "Stream Output Modes"
        DeltaStream["_delta_stream_output()<br/>Incremental deltas"]
        FullStream["_full_stream_output()<br/>Accumulated content"]
    end
    
    Constructor --> SuperInit
    Constructor --> SetModel
    Constructor --> InitDS
    
    ChatStream --> DeltaStream
    ChatStream --> FullStream
    
    ChatNoStream --> DSGenerationCall["dashscope.Generation.call<br/>stream=False"]
    ChatStream --> DSGenerationCall2["dashscope.Generation.call<br/>stream=True"]
```

**Sources:** [qwen_agent/llm/qwen_dashscope.py:29-86]()

### Message Format Conversion

Before sending messages to DashScope, the `QwenChatAtDS` class converts from Qwen-Agent's internal `Message` format to OpenAI-compatible format using `_conv_qwen_agent_messages_to_oai()` method inherited from `BaseFnCallModel`.

The conversion process handles:
- Converting `Message` objects to dictionaries via `model_dump()`
- Setting `partial=True` flag for assistant messages that need continuation
- Logging the formatted input for debugging

**Sources:** [qwen_agent/llm/qwen_dashscope.py:43-48](), [qwen_agent/llm/qwen_dashscope.py:65-69]()

### Streaming Response Modes

`QwenChatAtDS` supports two distinct streaming output modes controlled by the `delta_stream` parameter:

#### Delta Stream Mode

Returns incremental deltas for each chunk, suitable for real-time streaming displays:

```mermaid
sequenceDiagram
    participant Agent
    participant QwenChatAtDS
    participant DashScope
    participant Output
    
    Agent->>QwenChatAtDS: _chat_stream(delta_stream=True)
    QwenChatAtDS->>DashScope: Generation.call(stream=True)
    
    loop For each chunk
        DashScope-->>QwenChatAtDS: chunk
        QwenChatAtDS->>QwenChatAtDS: Check status_code
        alt HTTPStatus.OK
            QwenChatAtDS->>Output: yield [Message(content=chunk.content)]
        else Error
            QwenChatAtDS->>Output: raise ModelServiceError
        end
    end
```

**Sources:** [qwen_agent/llm/qwen_dashscope.py:96-107]()

#### Full Stream Mode

Accumulates content across chunks and yields the complete message history so far. This mode handles:
- Accumulating text content
- Accumulating reasoning content (for models with chain-of-thought)
- Building complete tool calls from fragmented chunks

```mermaid
graph TB
    subgraph "Chunk Processing Loop"
        ReceiveChunk["Receive chunk from DashScope"]
        CheckStatus["Check chunk.status_code"]
        
        subgraph "Content Accumulation"
            AccumReasoning["full_reasoning_content += chunk.reasoning_content"]
            AccumText["full_content += chunk.content"]
            ProcessToolCalls["Process tool_calls"]
        end
        
        subgraph "Tool Call Handling"
            CheckToolCall["Check if tool_call in chunk"]
            CheckID["Check tc['id']"]
            AppendExisting["Append to existing tool call"]
            CreateNew["Create new tool call Message"]
        end
        
        BuildResponse["Build response list:<br/>- reasoning Message (if any)<br/>- content Message (if any)<br/>- tool call Messages"]
        YieldRes["yield response list"]
    end
    
    ReceiveChunk --> CheckStatus
    CheckStatus -->|OK| AccumReasoning
    CheckStatus -->|Error| RaiseError["raise ModelServiceError"]
    
    AccumReasoning --> AccumText
    AccumText --> ProcessToolCalls
    
    ProcessToolCalls --> CheckToolCall
    CheckToolCall -->|tool_calls present| CheckID
    CheckToolCall -->|no tool_calls| BuildResponse
    
    CheckID -->|matches last ID| AppendExisting
    CheckID -->|new ID| CreateNew
    
    AppendExisting --> BuildResponse
    CreateNew --> BuildResponse
    
    BuildResponse --> YieldRes
```

**Sources:** [qwen_agent/llm/qwen_dashscope.py:109-159]()

### Non-Streaming Responses

For non-streaming calls, the API returns a complete response in a single call:

```mermaid
graph LR
    ChatNoStream["_chat_no_stream()"]
    ConvertMsgs["Convert messages to dict"]
    CallAPI["dashscope.Generation.call<br/>stream=False"]
    CheckStatus["Check response.status_code"]
    
    Success["Return [Message(<br/>content=...,<br/>reasoning_content=...,<br/>extra={'model_service_info': response}<br/>)]"]
    
    Error["raise ModelServiceError"]
    
    ChatNoStream --> ConvertMsgs
    ConvertMsgs --> CallAPI
    CallAPI --> CheckStatus
    CheckStatus -->|HTTPStatus.OK| Success
    CheckStatus -->|Error| Error
```

**Sources:** [qwen_agent/llm/qwen_dashscope.py:60-86]()

### Response Continuation

The `_continue_assistant_response()` method handles cases where the assistant's response was cut off and needs to be continued. It delegates to the standard `_chat()` method with `delta_stream=False`.

**Sources:** [qwen_agent/llm/qwen_dashscope.py:88-94]()

## QwenVLChatAtDS - Multimodal Models

### Multimodal Support

The `QwenVLChatAtDS` class extends DashScope integration to support vision-language models that can process images, audio, and video inputs alongside text. It overrides the `support_multimodal_input` property to return `True`.

```mermaid
graph TB
    QwenVLChatAtDS["QwenVLChatAtDS"]
    
    subgraph "Capabilities"
        MultimodalProp["support_multimodal_input = True"]
        AudioProp["support_audio_input<br/>(inherited property)"]
    end
    
    subgraph "Input Processing"
        FormatFiles["_format_local_files()<br/>Convert local paths to file:// URLs"]
        RemoveUnsupported["rm_unsupported_modality()<br/>Remove audio if not supported"]
    end
    
    subgraph "Supported Modalities"
        Images["Images<br/>ContentItem.image"]
        Audio["Audio<br/>ContentItem.audio"]
        Video["Video<br/>ContentItem.video"]
        Text["Text<br/>ContentItem.text"]
    end
    
    QwenVLChatAtDS --> MultimodalProp
    QwenVLChatAtDS --> AudioProp
    
    QwenVLChatAtDS --> FormatFiles
    FormatFiles --> RemoveUnsupported
    
    Images --> FormatFiles
    Audio --> FormatFiles
    Video --> FormatFiles
    Text -.->|no processing needed| FormatFiles
```

**Sources:** [qwen_agent/llm/qwenvl_dashscope.py:32-41]()

### Local File Path Formatting

DashScope's multimodal API requires local file paths to use the `file://` URI scheme. The `_format_local_files()` function converts local paths to the required format:

| Platform | Original Path | Formatted Path |
|----------|--------------|----------------|
| Linux/Mac | `/home/images/test.png` | `file:///home/images/test.png` |
| Windows | `D:\images\abc.png` | `file://D:/images/abc.png` |
| URL | `http://example.com/img.png` | (unchanged) |
| Base64 | `data:image/jpg;base64,...` | (unchanged) |

The conversion logic handled by `_conv_fname()`:

```mermaid
graph TB
    Input["Input file path"]
    
    CheckPrefix["Check if starts with:<br/>http://, https://, file://, data:"]
    
    ExpandUser["Expand ~ to home directory<br/>os.path.expanduser()"]
    
    AbsPath["Get absolute path<br/>os.path.abspath()"]
    
    CheckExists["Check if file exists<br/>os.path.isfile()"]
    
    CheckWindows["Check if Windows path<br/>matches [A-Z]:\\"]
    
    ReplaceSlash["Replace \\ with /"]
    
    AddPrefix["Prepend 'file://'"]
    
    Return["Return formatted path"]
    
    Input --> CheckPrefix
    CheckPrefix -->|matches| Return
    CheckPrefix -->|no match| ExpandUser
    ExpandUser --> AbsPath
    AbsPath --> CheckExists
    CheckExists -->|exists| CheckWindows
    CheckExists -->|not exists| Return
    CheckWindows -->|Windows path| ReplaceSlash
    CheckWindows -->|Unix path| AddPrefix
    ReplaceSlash --> AddPrefix
    AddPrefix --> Return
```

**Sources:** [qwen_agent/llm/qwenvl_dashscope.py:138-179]()

### Modality Filtering

Some models may not support all modality types. The `rm_unsupported_modality()` function removes unsupported content items based on the model's capabilities:

**Sources:** [qwen_agent/llm/qwenvl_dashscope.py:182-196]()

### Streaming and Non-Streaming Calls

The multimodal implementation uses `dashscope.MultiModalConversation.call()` instead of `dashscope.Generation.call()`:

```mermaid
graph LR
    subgraph "Chat Stream"
        ChatStream["_chat_stream()"]
        FormatFiles1["_format_local_files()"]
        FilterModality1["rm_unsupported_modality()"]
        CallMM1["dashscope.MultiModalConversation.call<br/>stream=True"]
        AccumContent["Accumulate content items"]
    end
    
    subgraph "Chat No Stream"
        ChatNoStream["_chat_no_stream()"]
        FormatFiles2["_format_local_files()"]
        FilterModality2["rm_unsupported_modality()"]
        CallMM2["dashscope.MultiModalConversation.call<br/>stream=False"]
        ExtractText["Extract text from response"]
    end
    
    ChatStream --> FormatFiles1
    FormatFiles1 --> FilterModality1
    FilterModality1 --> CallMM1
    CallMM1 --> AccumContent
    
    ChatNoStream --> FormatFiles2
    FormatFiles2 --> FilterModality2
    FilterModality2 --> CallMM2
    CallMM2 --> ExtractText
```

**Note:** Delta streaming mode (`delta_stream=True`) raises `NotImplementedError` for multimodal models.

**Sources:** [qwen_agent/llm/qwenvl_dashscope.py:43-127]()

### Content Item Accumulation

For streaming multimodal responses, content is accumulated as `ContentItem` objects:

```mermaid
sequenceDiagram
    participant API as DashScope API
    participant Stream as _chat_stream
    participant Accum as Content Accumulator
    participant Output as Message Output
    
    API->>Stream: chunk with content items
    Stream->>Stream: Check chunk.status_code
    
    alt Has reasoning_content
        Stream->>Accum: Append to full_reasoning_content
    end
    
    alt Has content
        loop For each item in chunk.content
            alt item is text
                Stream->>Accum: Check if last item is text
                alt Last item is text
                    Stream->>Accum: Append to last ContentItem.text
                else New text item
                    Stream->>Accum: Create new ContentItem(text=v)
                end
            else item is box
                Stream->>Accum: Create new ContentItem(text=v)
            end
        end
    end
    
    Stream->>Output: yield [Message(content=full_content)]
```

**Sources:** [qwen_agent/llm/qwenvl_dashscope.py:65-86]()

## Configuration and Initialization

### Configuration Parameters

The `initialize_dashscope()` function configures the DashScope SDK with credentials and endpoint URLs:

| Parameter | Config Key | Environment Variable | Default |
|-----------|-----------|---------------------|---------|
| API Key | `api_key` | `DASHSCOPE_API_KEY` | (required) |
| HTTP URL | `base_http_api_url` | `DASHSCOPE_HTTP_URL` | DashScope default |
| WebSocket URL | `base_websocket_api_url` | `DASHSCOPE_WEBSOCKET_URL` | DashScope default |

### Initialization Flow

```mermaid
graph TB
    Input["initialize_dashscope(cfg)"]
    
    ExtractCfg["Extract from cfg dict:<br/>- api_key<br/>- base_http_api_url<br/>- base_websocket_api_url"]
    
    CheckEnv["Check environment variables<br/>if not in cfg"]
    
    StripKey["Strip whitespace from api_key"]
    
    CheckEmpty["Check if api_key empty or 'EMPTY'"]
    
    CheckGlobal["Check dashscope.api_key"]
    
    WarnMissing["Log warning:<br/>'No valid api_key found'"]
    
    InfoUsing["Log info:<br/>'Using existing dashscope.api_key'"]
    
    CheckChanged["Check if api_key changed"]
    
    SetKey["Set dashscope.api_key = api_key"]
    
    SetURLs["Set dashscope.base_http_api_url<br/>Set dashscope.base_websocket_api_url"]
    
    Input --> ExtractCfg
    ExtractCfg --> CheckEnv
    CheckEnv --> StripKey
    StripKey --> CheckEmpty
    
    CheckEmpty -->|empty or 'EMPTY'| CheckGlobal
    CheckGlobal -->|also empty| WarnMissing
    CheckGlobal -->|has value| InfoUsing
    
    CheckEmpty -->|valid key| CheckChanged
    CheckChanged -->|different| SetKey
    CheckChanged -->|same| SetURLs
    
    SetKey --> SetURLs
    WarnMissing --> SetURLs
    InfoUsing --> SetURLs
```

**Sources:** [qwen_agent/llm/qwen_dashscope.py:162-193]()

### Usage Example

```python
# Configuration via llm_cfg
llm_cfg = {
    'model': 'qwen-max',
    'model_type': 'qwen_dashscope',
    'api_key': 'your-api-key',
    'generate_cfg': {
        'top_p': 0.8,
        'temperature': 0.7
    }
}

# Or via environment variable
# export DASHSCOPE_API_KEY=your-api-key
```

## Error Handling

Both DashScope integration classes use consistent error handling patterns:

```mermaid
graph TB
    APICall["DashScope API Call"]
    CheckStatus["Check response.status_code"]
    
    Success["Return Message with<br/>extra={'model_service_info': response}"]
    
    Error["Raise ModelServiceError(<br/>code=response.code,<br/>message=response.message,<br/>extra={'model_service_info': response}<br/>)"]
    
    APICall --> CheckStatus
    CheckStatus -->|HTTPStatus.OK| Success
    CheckStatus -->|Other| Error
```

The `model_service_info` field in the `extra` dict preserves the complete DashScope response object for debugging and logging purposes.

**Sources:** [qwen_agent/llm/qwen_dashscope.py:76-86](), [qwen_agent/llm/qwen_dashscope.py:106-107](), [qwen_agent/llm/qwenvl_dashscope.py:87-88]()

## Integration with Agent Framework

Both DashScope classes are automatically available to agents through the LLM registry:

```mermaid
graph LR
    Agent["Agent Initialization"]
    LLMConfig["llm_cfg = {<br/>'model_type': 'qwen_dashscope'<br/>}"]
    Registry["LLM_REGISTRY.get('qwen_dashscope')"]
    QwenClass["QwenChatAtDS"]
    Instance["LLM instance"]
    
    Agent --> LLMConfig
    LLMConfig --> Registry
    Registry --> QwenClass
    QwenClass --> Instance
    
    Agent2["Agent with Multimodal"]
    Config2["llm_cfg = {<br/>'model_type': 'qwenvl_dashscope'<br/>}"]
    Registry2["LLM_REGISTRY.get('qwenvl_dashscope')"]
    QwenVL["QwenVLChatAtDS"]
    Instance2["Multimodal LLM instance"]
    
    Agent2 --> Config2
    Config2 --> Registry2
    Registry2 --> QwenVL
    QwenVL --> Instance2
```

**Sources:** [qwen_agent/llm/qwen_dashscope.py:29](), [qwen_agent/llm/qwenvl_dashscope.py:31]()

---

# Page: OpenAI-Compatible Integration

# OpenAI-Compatible Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [qwen-agent-docs/website/package-lock.json](qwen-agent-docs/website/package-lock.json)
- [qwen_agent/llm/oai.py](qwen_agent/llm/oai.py)
- [qwen_agent/llm/schema.py](qwen_agent/llm/schema.py)
- [tests/llm/test_continue.py](tests/llm/test_continue.py)

</details>



## Overview

The `TextChatAtOAI` class ([qwen_agent/llm/oai.py:36-37]()) provides OpenAI API-compatible LLM integration. Registered as `'oai'` in the LLM registry, it enables communication with:

- **OpenAI official API** (GPT-4, GPT-3.5, o1-preview, o1-mini)
- **vLLM deployments** (self-hosted models with OpenAI-compatible endpoints)
- **Ollama** (local model serving)
- **DashScope compatible mode** (Alibaba Cloud's OpenAI-compatible endpoint)
- **Other compatible servers** (LiteLLM, FastChat, LocalAI)

The implementation handles:
- OpenAI SDK version compatibility (v0.x and v1.x)
- Message schema conversion between Qwen-Agent `Message` objects and OpenAI dicts
- Parameter mapping for non-standard backends (vLLM `top_k`, `repetition_penalty`)
- Native function calling with streaming tool call accumulation
- Reasoning content support for o1-style models

Related pages: [LLM Abstraction Layer](#3.1), [DashScope Integration](#3.2), [Local Model Integration](#3.4), [Function Calling System](#3.5).

**Sources:** [qwen_agent/llm/oai.py:36-37]()

---

## Class Architecture

The `TextChatAtOAI` class provides the bridge between Qwen-Agent's agent framework and OpenAI-compatible APIs. It inherits from `BaseFnCallModel`, which provides the function calling interface on top of `BaseChatModel`.

### Class Hierarchy

```mermaid
graph TB
    BaseChatModel["BaseChatModel<br/>qwen_agent/llm/base.py<br/>_preprocess_messages()<br/>_postprocess_messages()<br/>chat()"]
    BaseFnCallModel["BaseFnCallModel<br/>qwen_agent/llm/function_calling.py<br/>preprocess_fncall_messages()<br/>postprocess_fncall_messages()"]
    TextChatAtOAI["TextChatAtOAI<br/>qwen_agent/llm/oai.py<br/>_chat_stream()<br/>_chat_no_stream()<br/>convert_messages_to_dicts()"]
    
    BaseChatModel --> BaseFnCallModel
    BaseFnCallModel --> TextChatAtOAI
    
    TextChatAtOAI --> OpenAISDKv0["openai v0.x<br/>openai.ChatCompletion.create<br/>openai.Completion.create"]
    TextChatAtOAI --> OpenAISDKv1["openai v1.x<br/>OpenAI(api_key, base_url)<br/>client.chat.completions.create()"]
    
    OpenAISDKv0 --> APIEndpoint["OpenAI-Compatible Endpoint"]
    OpenAISDKv1 --> APIEndpoint
```

**Sources:** [qwen_agent/llm/oai.py:36-37](), [qwen_agent/llm/oai.py:98-178](), [qwen_agent/llm/oai.py:180-190]()

---

## OpenAI SDK Version Compatibility

The `TextChatAtOAI` class supports both major versions of the OpenAI Python SDK through runtime version detection and API adaptation.

### Version Detection and Initialization

```mermaid
flowchart TD
    Init["TextChatAtOAI.__init__(cfg)<br/>oai.py:39"]
    CheckVersion{"openai.__version__<br/>startswith('0.')?<br/>oai.py:25"}
    
    Init --> CheckVersion
    
    CheckVersion -->|Yes| V0Config["openai.api_base = api_base<br/>openai.api_key = api_key<br/>oai.py:54-57"]
    CheckVersion -->|No| V1Kwargs["api_kwargs = {}<br/>api_kwargs['base_url'] = api_base<br/>api_kwargs['api_key'] = api_key<br/>oai.py:61-65"]
    
    V0Config --> V0Methods["self._chat_complete_create =<br/>openai.ChatCompletion.create<br/>oai.py:58-59"]
    
    V1Kwargs --> V1Wrapper["def _chat_complete_create():<br/>oai.py:67"]
    V1Wrapper --> V1ParamMap["kwargs['extra_body'][k] =<br/>kwargs.pop(k)<br/>for k in ['top_k', 'repetition_penalty']<br/>oai.py:69-74"]
    V1ParamMap --> V1Timeout["kwargs['timeout'] =<br/>kwargs.pop('request_timeout')<br/>oai.py:75-76"]
    V1Timeout --> V1Client["client = openai.OpenAI(**api_kwargs)<br/>client.chat.completions.create()<br/>oai.py:78-79"]
    
    V0Methods --> Ready["Ready for chat() calls"]
    V1Client --> Ready
```

**Version 0.x Approach** ([qwen_agent/llm/oai.py:53-59]()):
- Sets global module-level variables `openai.api_base` and `openai.api_key`
- Directly assigns `openai.ChatCompletion.create` and `openai.Completion.create` methods
- Uses synchronous API with `request_timeout` parameter

**Version 1.x Approach** ([qwen_agent/llm/oai.py:60-96]()):
- Creates client instances per request with `openai.OpenAI(**api_kwargs)`
- Wraps API calls to handle parameter name changes (`request_timeout` → `timeout`)
- Moves non-standard parameters to `extra_body` dict (required for vLLM compatibility)

**Sources:** [qwen_agent/llm/oai.py:25-28](), [qwen_agent/llm/oai.py:53-96]()

---

## Configuration and Initialization

### Configuration Dictionary Structure

The `TextChatAtOAI` class accepts configuration through the `cfg` dictionary passed to its constructor.

| Parameter | Aliases | Default | Description |
|-----------|---------|---------|-------------|
| `model` | - | `'gpt-4o-mini'` | Model identifier (e.g., `'gpt-4o'`, `'qwen2.5-7b-instruct'`) |
| `api_base` / `base_url` / `model_server` | All three are equivalent | OpenAI default | API endpoint URL |
| `api_key` | - | `os.getenv('OPENAI_API_KEY')` or `'EMPTY'` | Authentication key |
| `generate_cfg` parameters | - | Varies | Temperature, top_p, max_tokens, etc. |

### Configuration Priority

```mermaid
flowchart LR
    Input["cfg parameter"]
    
    Input --> CheckModel{"'model' specified?"}
    CheckModel -->|No| DefaultModel["Use 'gpt-4o-mini'"]
    CheckModel -->|Yes| UseModel["Use specified model"]
    
    Input --> CheckBase{"API base URL?"}
    CheckBase --> TryBase["Try 'api_base'"]
    TryBase --> TryBaseURL["Try 'base_url'"]
    TryBaseURL --> TryServer["Try 'model_server'"]
    TryServer --> FinalBase["Use first non-empty value"]
    
    Input --> CheckKey{"API key?"}
    CheckKey --> TryKey["Try cfg['api_key']"]
    TryKey --> TryEnv["Try OPENAI_API_KEY env var"]
    TryEnv --> FinalKey["Use 'EMPTY' if none found"]
```

**Sources:** [qwen_agent/llm/oai.py:39-51]()

### Initialization Example from Tests

The test file demonstrates two typical configurations:

**DashScope OpenAI-compatible mode:**
```python
llm_cfg = {
    'model': 'qwen2.5-7b-instruct',
    'model_server': 'https://dashscope.aliyuncs.com/compatible-mode/v1',
    'api_key': os.getenv('DASHSCOPE_API_KEY', 'none')
}
llm = get_chat_model(llm_cfg)
```

**Sources:** [tests/llm/test_continue.py:29-31]()

---

## Message Conversion Pipeline

The `TextChatAtOAI` class converts messages between Qwen-Agent's internal format and OpenAI's API schema.

### Message Conversion Architecture

```mermaid
flowchart TD
    QwenMessage["Message(role, content, function_call)<br/>qwen_agent/llm/schema.py:132"]
    
    QwenMessage --> ConvertMethod["convert_messages_to_dicts(messages)<br/>oai.py:180"]
    ConvertMethod --> FormatText["format_as_text_message(msg)<br/>utils/utils.py<br/>oai.py:184"]
    FormatText --> ModelDump["msg.model_dump()<br/>oai.py:185"]
    ModelDump --> ConvToOAI["_conv_qwen_agent_messages_to_oai(messages)<br/>Inherited from BaseFnCallModel<br/>oai.py:186"]
    
    ConvToOAI --> OAIDict["OpenAI dict format<br/>{'role': str, 'content': str, 'tool_calls': [...]}<br/>oai.py:189"]
    
    OAIDict --> SendAPI["self._chat_complete_create(messages=...)<br/>oai.py:107"]
    
    SendAPI --> ResponseChunk["chunk.choices[0].delta<br/>oai.py:110"]
    ResponseChunk --> CreateMsg["Message(role=ASSISTANT, content=...)<br/>oai.py:114, 119"]
    
    CreateMsg --> QwenResponse["yield List[Message]<br/>oai.py:119"]
```

### Message Conversion Implementation

The `convert_messages_to_dicts` method ([qwen_agent/llm/oai.py:180-190]()) performs the conversion:

1. **Text formatting:** Converts multimodal content to text-only format using `format_as_text_message`
2. **Serialization:** Uses Pydantic's `model_dump()` to create dictionaries
3. **Schema transformation:** Applies `_conv_qwen_agent_messages_to_oai` to convert to OpenAI format
4. **Logging:** Outputs formatted messages at DEBUG level

**Note:** The implementation currently strips `reasoning_content` for backward compatibility with older vLLM versions that don't support this field.

**Sources:** [qwen_agent/llm/oai.py:180-190]()

---

## Streaming Modes

The `TextChatAtOAI` class implements two streaming modes and a non-streaming mode, all compatible with the OpenAI streaming API.

### Streaming Architecture

```mermaid
stateDiagram-v2
    [*] --> CheckStream: "_chat_stream() called<br/>oai.py:98"
    
    CheckStream --> DeltaStream: "delta_stream=True<br/>oai.py:108"
    CheckStream --> FullStream: "delta_stream=False<br/>oai.py:120"
    
    DeltaStream --> IterChunk: "for chunk in response<br/>oai.py:109"
    IterChunk --> CheckReasoning: "chunk.choices[0].delta.reasoning_content?<br/>oai.py:111-112"
    CheckReasoning --> YieldReasoning: "yield Message(reasoning_content=...)<br/>oai.py:114-117"
    CheckReasoning --> CheckContent
    YieldReasoning --> CheckContent: "chunk.choices[0].delta.content?<br/>oai.py:118"
    CheckContent --> YieldContent: "yield Message(content=...)<br/>oai.py:119"
    YieldContent --> IterChunk
    CheckContent --> IterChunk
    IterChunk --> [*]
    
    FullStream --> Accumulate: "for chunk in response<br/>oai.py:124"
    Accumulate --> UpdateReasoning: "full_reasoning_content +=<br/>oai.py:128"
    Accumulate --> UpdateContent: "full_response +=<br/>oai.py:130"
    Accumulate --> UpdateTools: "full_tool_calls.append()<br/>oai.py:140-145"
    UpdateReasoning --> YieldAll
    UpdateContent --> YieldAll
    UpdateTools --> YieldAll: "yield [reasoning_msg, content_msg, ...tool_calls]<br/>oai.py:147-157"
    YieldAll --> Accumulate
    Accumulate --> [*]
```

### Delta Streaming Mode

In delta streaming mode ([qwen_agent/llm/oai.py:108-119]()), each chunk yields only new content:

- **Reasoning tokens:** Yielded separately with `reasoning_content` field
- **Content tokens:** Yielded as they arrive with `content` field
- **Minimal latency:** Each token forwarded immediately to caller

### Full Streaming Mode

In full streaming mode ([qwen_agent/llm/oai.py:121-157]()), chunks accumulate:

- **Response accumulation:** `full_response` concatenates all content deltas
- **Reasoning accumulation:** `full_reasoning_content` concatenates reasoning deltas
- **Tool call accumulation:** `full_tool_calls` list built incrementally
- **Each yield contains complete state:** Caller receives full response so far

**Tool Call Accumulation Logic:**
- If chunk has same ID as last tool call, append to existing tool call
- If chunk has new ID, create new entry in `full_tool_calls` list
- Yields list of Messages including reasoning, content, and all tool calls

### Non-Streaming Mode

Non-streaming mode ([qwen_agent/llm/oai.py:161-178]()) waits for complete response:

- Single API call with `stream=False`
- Returns complete `Message` with all content
- Supports `reasoning_content` for o1-style models

**Sources:** [qwen_agent/llm/oai.py:98-178]()

---

## Tool Calling Support

The `TextChatAtOAI` class handles OpenAI's native function calling format, converting to/from Qwen-Agent's `FunctionCall` schema.

### Tool Call Streaming Flow

```mermaid
sequenceDiagram
    participant Agent as "FnCallAgent"
    participant OAI as "TextChatAtOAI"
    participant SDK as "openai SDK"
    participant API as "API Server"
    
    Agent->>OAI: "_chat_stream(messages, generate_cfg)<br/>oai.py:98"
    OAI->>OAI: "convert_messages_to_dicts(messages)<br/>oai.py:104, 180"
    
    OAI->>SDK: "client.chat.completions.create(<br/>model=self.model, messages=..., stream=True)<br/>oai.py:107"
    SDK->>API: "POST /v1/chat/completions"
    
    loop "for chunk in response (oai.py:124)"
        API-->>SDK: "chunk with delta.tool_calls"
        SDK-->>OAI: "chunk.choices[0].delta.tool_calls<br/>oai.py:131"
        
        alt "tc.id matches last tool call (oai.py:133-134)"
            OAI->>OAI: "full_tool_calls[-1].function_call['name'] += tc.function.name<br/>oai.py:136-138"
        else "New tc.id"
            OAI->>OAI: "full_tool_calls.append(<br/>Message(function_call=FunctionCall(...)))<br/>oai.py:140-145"
        end
        
        OAI-->>Agent: "yield [content_msg, ...full_tool_calls]<br/>oai.py:151-156"
    end
    
    Agent->>Agent: "_detect_tool(response)"
    Agent->>Agent: "_call_tool(tool_name, tool_args)"
```

### Tool Call Accumulation

During streaming ([qwen_agent/llm/oai.py:131-145]()), tool calls arrive in fragments:

1. **First chunk:** Contains `id` and potentially partial `function.name`
2. **Subsequent chunks:** May have same `id` with more `function.name` or `function.arguments` fragments
3. **Accumulation:** Code checks if `tc.id` matches last tool call's `extra['function_id']`
4. **Output format:** Each tool call becomes separate `Message` with `function_call` attribute

**Data Structure:**
```python
Message(
    role=ASSISTANT,
    content='',
    function_call=FunctionCall(name='tool_name', arguments='{"arg": "value"}'),
    extra={'function_id': tc.id}
)
```

**Sources:** [qwen_agent/llm/oai.py:131-145]()

---

## Reasoning Content Support

The implementation supports OpenAI's `reasoning_content` field for models like o1 that produce chain-of-thought reasoning.

### Reasoning Content Handling

| Mode | Behavior |
|------|----------|
| **Delta streaming** | Yields separate `Message` with only `reasoning_content` field ([oai.py:111-116]()) |
| **Full streaming** | Accumulates into `full_reasoning_content`, yields as separate message ([oai.py:148-149]()) |
| **Non-streaming** | Returns `Message` with both `content` and `reasoning_content` fields ([oai.py:170-174]()) |

**Note on compatibility:** The `convert_messages_to_dicts` method currently strips reasoning content from input messages for compatibility with older vLLM deployments that don't recognize this field ([qwen_agent/llm/oai.py:181-183]()).

**Sources:** [qwen_agent/llm/oai.py:111-116](), [qwen_agent/llm/oai.py:126-128](), [qwen_agent/llm/oai.py:169-174]()

---

## Parameter Handling for Different Backends

Different OpenAI-compatible backends support different parameters. The implementation handles these differences through conditional parameter mapping.

### Parameter Compatibility Matrix

| Parameter | OpenAI API | vLLM | Ollama | Handling |
|-----------|-----------|------|--------|----------|
| `temperature` | ✓ | ✓ | ✓ | Direct passthrough |
| `top_p` | ✓ | ✓ | ✓ | Direct passthrough |
| `max_tokens` | ✓ | ✓ | ✓ | Direct passthrough |
| `top_k` | ✗ | ✓ | ✓ | Moved to `extra_body` in v1.x |
| `repetition_penalty` | ✗ | ✓ | ✓ | Moved to `extra_body` in v1.x |
| `request_timeout` | v0.x only | v0.x only | v0.x only | Renamed to `timeout` in v1.x |

### Extra Body Parameter Mapping

For OpenAI SDK v1.x ([qwen_agent/llm/oai.py:68-74]()):

```python
# Parameters not in OpenAI spec moved to extra_body
extra_params = ['top_k', 'repetition_penalty']
if any((k in kwargs) for k in extra_params):
    kwargs['extra_body'] = copy.deepcopy(kwargs.get('extra_body', {}))
    for k in extra_params:
        if k in kwargs:
            kwargs['extra_body'][k] = kwargs.pop(k)
```

This ensures vLLM-specific parameters are sent in the correct format while maintaining compatibility with the OpenAI API.

**Sources:** [qwen_agent/llm/oai.py:68-76](), [qwen_agent/llm/oai.py:82-90]()

---

## Error Handling

The implementation wraps OpenAI SDK errors in Qwen-Agent's `ModelServiceError` for consistent error handling across LLM backends.

### Error Propagation

```mermaid
flowchart LR
    APICall["OpenAI API Call"]
    APICall --> Error{Exception?}
    
    Error -->|OpenAIError| Wrap["Wrap in ModelServiceError"]
    Error -->|No error| Success["Return response"]
    
    Wrap --> Propagate["Raise ModelServiceError"]
    Propagate --> AgentHandler["Agent handles error<br/>with retry logic"]
```

**Error wrapping implementation:**
- Streaming mode: [qwen_agent/llm/oai.py:158-159]()
- Non-streaming mode: [qwen_agent/llm/oai.py:177-178]()

This allows the base class retry mechanism and agent-level error handling to work uniformly across all LLM implementations.

**Sources:** [qwen_agent/llm/oai.py:158-159](), [qwen_agent/llm/oai.py:177-178]()

---

## Deployment Scenarios

The `TextChatAtOAI` class supports multiple deployment scenarios through its flexible configuration.

### Common Deployment Configurations

**1. OpenAI Official API:**
```python
llm_cfg = {
    'model': 'gpt-4o',
    'api_key': 'sk-...'
    # api_base defaults to OpenAI's endpoint
}
```

**2. vLLM Server:**
```python
llm_cfg = {
    'model': 'Qwen/Qwen2.5-7B-Instruct',
    'model_server': 'http://localhost:8000/v1',
    'api_key': 'EMPTY',  # vLLM doesn't require authentication by default
    'generate_cfg': {
        'temperature': 0.7,
        'top_k': 50,  # Automatically moved to extra_body
        'repetition_penalty': 1.1
    }
}
```

**3. Ollama Local Server:**
```python
llm_cfg = {
    'model': 'qwen2.5:7b',
    'base_url': 'http://localhost:11434/v1',
    'api_key': 'ollama',  # Ollama requires non-empty string
}
```

**4. DashScope OpenAI-Compatible Mode:**
```python
llm_cfg = {
    'model': 'qwen2.5-7b-instruct',
    'model_server': 'https://dashscope.aliyuncs.com/compatible-mode/v1',
    'api_key': os.getenv('DASHSCOPE_API_KEY')
}
```

### Backend Detection by LLM Factory

The `get_chat_model` factory ([see LLM Abstraction Layer](#3.1)) automatically selects `TextChatAtOAI` when:

- `model_type='oai'` is explicitly specified
- `model_server` starts with `'http://'` or `'https://'` (heuristic detection)
- `base_url` or `api_base` is provided

**Sources:** [tests/llm/test_continue.py:25-32](), [qwen_agent/llm/oai.py:36]()

---

## Integration with Agent Framework

The `TextChatAtOAI` class integrates seamlessly with the agent framework through the standardized `BaseChatModel` interface.

### Agent Integration Flow

```mermaid
flowchart TD
    AgentRun["FnCallAgent.run(messages)<br/>qwen_agent/agents/fncall_agent.py"]
    AgentRun --> Factory["get_chat_model(llm_cfg)<br/>Returns TextChatAtOAI instance"]
    
    Factory --> CallLLM["Agent._call_llm(messages, functions)"]
    CallLLM --> Chat["llm.chat(messages, functions)<br/>Inherited from BaseChatModel"]
    
    Chat --> Preprocess["BaseChatModel._preprocess_messages()<br/>Truncate by max_input_tokens"]
    Preprocess --> FnPreprocess["BaseFnCallModel.preprocess_fncall_messages()<br/>Add function definitions"]
    FnPreprocess --> ConvertMsgs["TextChatAtOAI.convert_messages_to_dicts()<br/>oai.py:180"]
    ConvertMsgs --> Stream["TextChatAtOAI._chat_stream()<br/>oai.py:98"]
    
    Stream --> APICall["self._chat_complete_create(model, messages, stream=True)<br/>oai.py:107"]
    APICall --> ParseChunks["Parse chunk.choices[0].delta<br/>oai.py:110-157"]
    ParseChunks --> FnPostprocess["BaseFnCallModel.postprocess_fncall_messages()<br/>Extract tool calls"]
    
    FnPostprocess --> YieldResponse["yield List[Message]"]
    YieldResponse --> DetectTool["Agent._detect_tool(response)"]
    DetectTool --> ExecTool["Agent._call_tool() if tool detected"]
    ExecTool --> Loop["Loop until no tool calls"]
```

The agent doesn't need to know it's using an OpenAI-compatible backend—all LLM interactions go through the same `chat()` interface defined by `BaseChatModel`.

**Sources:** [qwen_agent/llm/oai.py:36-37](), [qwen_agent/llm/oai.py:98-190]()

---

## Summary

The `TextChatAtOAI` class provides a robust, version-compatible integration layer for OpenAI-compatible APIs. Key design features:

| Feature | Implementation |
|---------|----------------|
| **SDK Compatibility** | Runtime detection of OpenAI SDK v0.x vs v1.x with automatic API adaptation |
| **Message Conversion** | Bidirectional transformation between Qwen-Agent and OpenAI message schemas |
| **Streaming Support** | Three modes: delta streaming, full streaming, non-streaming |
| **Tool Calling** | Native OpenAI function calling with incremental accumulation during streaming |
| **Parameter Mapping** | Automatic handling of vLLM/Ollama-specific parameters via `extra_body` |
| **Reasoning Content** | Support for o1-style reasoning with separate content streams |
| **Error Handling** | Unified error wrapping for consistent retry logic |
| **Deployment Flexibility** | Works with OpenAI, vLLM, Ollama, DashScope, and other compatible endpoints |

This implementation enables seamless switching between cloud APIs and local deployments without changing agent code, making it a critical component for production deployments of Qwen-Agent applications.

**Sources:** [qwen_agent/llm/oai.py:1-191]()

---

# Page: Local Model Integration

# Local Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/agents/memo_assistant.py](qwen_agent/agents/memo_assistant.py)
- [qwen_agent/llm/openvino.py](qwen_agent/llm/openvino.py)
- [qwen_agent/llm/transformers_llm.py](qwen_agent/llm/transformers_llm.py)

</details>



This document describes the local model deployment capabilities of Qwen-Agent, specifically the `Transformers` and `OpenVINO` implementations. These backends enable running models directly on local hardware without external API dependencies. For cloud-based model services, see [DashScope Integration](#3.2). For OpenAI-compatible local servers (vLLM, Ollama), see [OpenAI-Compatible Integration](#3.3). For the base interfaces these implementations inherit from, see [LLM Abstraction Layer](#3.1).

## Overview

Qwen-Agent supports two local model backends:

| Backend | Purpose | Dependencies | Use Case |
|---------|---------|--------------|----------|
| `Transformers` | HuggingFace model loading | `transformers` | General-purpose local deployment, multimodal models |
| `OpenVINO` | Optimized inference | `optimum[openvino]` | CPU-optimized inference, quantized models |

Both implementations inherit from `BaseFnCallModel` and follow the standard LLM abstraction layer interfaces defined in [qwen_agent/llm/base.py]().

Sources: [qwen_agent/llm/__init__.py:102-115](), [qwen_agent/llm/transformers_llm.py:27-39](), [qwen_agent/llm/openvino.py:27-54]()

## Architecture Overview

```mermaid
graph TB
    subgraph FactoryLayer["llm/__init__.py"]
        get_chat_model["get_chat_model(cfg)"]
        LLM_REGISTRY["LLM_REGISTRY dict"]
    end
    
    subgraph BaseLayer["llm/function_calling.py"]
        BaseFnCallModel["BaseFnCallModel"]
        _chat_stream["_chat_stream()"]
        _chat_no_stream["_chat_no_stream()"]
    end
    
    subgraph TransformersImpl["llm/transformers_llm.py"]
        Transformers["class Transformers"]
        hf_model["self.hf_model: AutoModelForCausalLM"]
        hf_config["self.hf_config: AutoConfig"]
        tokenizer["self.tokenizer"]
        processor["self.processor: AutoProcessor"]
        _get_inputs["_get_inputs(messages)"]
        _get_streamer["_get_streamer()"]
    end
    
    subgraph OpenVINOImpl["llm/openvino.py"]
        OpenVINO["class OpenVINO"]
        ov_model["self.ov_model: OVModelForCausalLM"]
        ov_tokenizer["self.tokenizer: AutoTokenizer"]
        _get_stopping_criteria["_get_stopping_criteria()"]
        StopSequenceCriteria["StopSequenceCriteria"]
    end
    
    subgraph ExternalLibs["External Dependencies"]
        HFTransformers["transformers library<br/>AutoModelForCausalLM<br/>AutoProcessor<br/>TextIteratorStreamer"]
        OptimumIntel["optimum.intel.openvino<br/>OVModelForCausalLM"]
        qwen_vl_utils["qwen_vl_utils<br/>process_vision_info()"]
        librosa["librosa.load()"]
    end
    
    get_chat_model --> LLM_REGISTRY
    LLM_REGISTRY -->|"@register_llm('transformers')"| Transformers
    LLM_REGISTRY -->|"@register_llm('openvino')"| OpenVINO
    
    BaseFnCallModel -->|inherits| Transformers
    BaseFnCallModel -->|inherits| OpenVINO
    
    Transformers --> hf_model
    Transformers --> hf_config
    Transformers --> tokenizer
    Transformers --> processor
    Transformers --> _get_inputs
    Transformers --> _get_streamer
    
    OpenVINO --> ov_model
    OpenVINO --> ov_tokenizer
    OpenVINO --> _get_stopping_criteria
    _get_stopping_criteria --> StopSequenceCriteria
    
    _chat_stream -.overridden.-> Transformers
    _chat_no_stream -.overridden.-> Transformers
    _chat_stream -.overridden.-> OpenVINO
    _chat_no_stream -.overridden.-> OpenVINO
    
    Transformers --> HFTransformers
    OpenVINO --> OptimumIntel
    OpenVINO --> HFTransformers
    _get_inputs --> qwen_vl_utils
    _get_inputs --> librosa
```

**Diagram: Local Model Integration Architecture**

Both `Transformers` and `OpenVINO` classes inherit from `BaseFnCallModel` and override the `_chat_stream` and `_chat_no_stream` methods. They use `TextIteratorStreamer` from the `transformers` library for streaming generation in separate threads.

Sources: [qwen_agent/llm/transformers_llm.py:27-40](), [qwen_agent/llm/openvino.py:27-56](), [qwen_agent/llm/base.py:20]()

## Transformers Implementation

The `Transformers` class provides a flexible backend for loading models from HuggingFace Model Hub with automatic multimodal capability detection.

### Model Loading and Configuration

```mermaid
flowchart TD
    Init["Transformers.__init__(cfg)"]
    
    ConfigCheck{{"'model' in cfg?"}}
    Init --> ConfigCheck
    ConfigCheck -->|No| Error["raise ValueError"]
    ConfigCheck -->|Yes| LoadConfig["self.hf_config = AutoConfig.from_pretrained(cfg['model'])"]
    
    LoadConfig --> ExtractArch["arch = self.hf_config.architectures[0]"]
    
    ExtractArch --> LoadProcessor["processor = AutoProcessor.from_pretrained(cfg['model'])"]
    
    LoadProcessor --> TypeCheck{{"isinstance(processor,<br/>(PreTrainedTokenizer,<br/>PreTrainedTokenizerFast))?"}}
    
    TypeCheck -->|Yes| TextOnly["self.tokenizer = processor<br/>self._support_multimodal_input = False"]
    TypeCheck -->|No| Multimodal["self.processor = processor<br/>self.tokenizer = self.processor.tokenizer<br/>self._support_multimodal_input = True"]
    
    TextOnly --> LoadModel["model_cls = getattr(transformers, arch)<br/>self.hf_model = model_cls.from_pretrained()"]
    Multimodal --> LoadModel
    
    LoadModel --> MoveDevice["self.hf_model.to(cfg.get('device', 'cpu'))"]
```

**Diagram: Transformers Initialization Flow**

The initialization process automatically detects whether a model supports multimodal inputs by examining the processor type. If `AutoProcessor` returns a tokenizer, the model is treated as text-only.

Sources: [qwen_agent/llm/transformers_llm.py:40-71]()

### Configuration

```python
# Text-only model
llm_cfg = {
    'model': 'Qwen/Qwen2-7B-Instruct',
    'model_type': 'transformers',
    'device': 'cuda'  # or 'cpu'
}

# Multimodal model
llm_cfg = {
    'model': 'Qwen/Qwen2-VL-7B-Instruct',
    'model_type': 'transformers',
    'device': 'cuda',
    'generate_cfg': {
        'max_new_tokens': 2048,
        'top_p': 0.8
    }
}
```

The `model` parameter can be either:
- A HuggingFace model identifier (e.g., `Qwen/Qwen2-7B-Instruct`)
- A local directory path containing model files

Sources: [qwen_agent/llm/transformers_llm.py:32-39]()

### Input Preparation Pipeline

The `_get_inputs` method handles conversion from Qwen-Agent's `Message` format to model-specific inputs:

```mermaid
flowchart TB
    Start["_get_inputs(messages: List[Message])"]
    
    Start --> Dump["messages_plain = [message.model_dump() for message in messages]"]
    
    Dump --> ModeCheck{{"self.support_multimodal_input?"}}
    
    ModeCheck -->|False| TextPath["input_ids = self.tokenizer.apply_chat_template(<br/>messages_plain, add_generation_prompt=True,<br/>return_tensors='pt')<br/>attention_mask = torch.ones_like(input_ids)"]
    
    ModeCheck -->|True| NormalizeTypes["for content_item in message['content']:<br/>content_item['type'] = 'text' | IMAGE | AUDIO | VIDEO"]
    
    NormalizeTypes --> DetectModality["has_vision = any(IMAGE, VIDEO in content)<br/>audio_paths = [item[AUDIO] for item in content]"]
    
    DetectModality --> ApplyTemplate["prompt = self.processor.apply_chat_template(<br/>messages_plain, add_generation_prompt=True,<br/>tokenize=False)<br/>processor_kwargs = {'text': prompt}"]
    
    ApplyTemplate --> VisionCheck{{"has_vision?"}}
    VisionCheck -->|Yes| ProcessVision["from qwen_vl_utils import process_vision_info<br/>images, videos = process_vision_info(messages_plain)<br/>processor_kwargs['images'] = images<br/>processor_kwargs['videos'] = videos"]
    VisionCheck -->|No| AudioCheck
    
    ProcessVision --> AudioCheck{{"audio_paths?"}}
    AudioCheck -->|Yes| ProcessAudio["import librosa<br/>audios = [librosa.load(path,<br/>sr=self.processor.feature_extractor.sampling_rate)[0]]<br/>processor_kwargs['audios'] = audios"]
    AudioCheck -->|No| ProcessorCall
    
    ProcessAudio --> ProcessorCall["inputs = self.processor(**processor_kwargs,<br/>return_tensors='pt')"]
    
    TextPath --> MoveDevice["for k, v in inputs.items():<br/>if torch.is_tensor(v):<br/>inputs[k] = v.to(self.hf_model.device)"]
    ProcessorCall --> MoveDevice
    
    MoveDevice --> Return["return inputs"]
```

**Diagram: Transformers._get_inputs() Method Flow**

For multimodal models, the pipeline:
1. Normalizes content type fields to standard names
2. Detects presence of vision (image/video) and audio content
3. Processes vision content using `qwen_vl_utils.process_vision_info`
4. Loads audio files using `librosa` with correct sampling rate
5. Combines all modalities into processor call

Sources: [qwen_agent/llm/transformers_llm.py:86-133]()

### Multimodal Input Handling

#### Vision Input (Images and Videos)

For models that support vision, the `qwen_vl_utils` package is used to extract and preprocess visual content:

```python
# In _get_inputs for multimodal models
if has_vision:
    from qwen_vl_utils import process_vision_info
    
    images, videos = process_vision_info(messages_plain)
    processor_kwargs['images'] = images
    processor_kwargs['videos'] = videos
```

Vision content is identified by checking for `IMAGE` or `VIDEO` keys in content items.

Sources: [qwen_agent/llm/transformers_llm.py:98-115]()

#### Audio Input

Audio files are loaded with `librosa` at the processor's expected sampling rate:

```python
# Audio processing in _get_inputs
if audio_paths:
    import librosa
    
    audios = []
    for path in audio_paths:
        if path.startswith("file://"):
            audios.append(librosa.load(
                path[len("file://"):], 
                sr=self.processor.feature_extractor.sampling_rate
            )[0])
        else:
            audios.append(librosa.load(
                path, 
                sr=self.processor.feature_extractor.sampling_rate
            )[0])
    processor_kwargs['audios'] = audios
```

The method handles both `file://` URLs and regular file paths.

Sources: [qwen_agent/llm/transformers_llm.py:117-126]()

#### Content Type Normalization

The input processor normalizes content item types from Qwen-Agent's schema to standard names:

```python
for message in messages_plain:
    for content_item in message['content']:
        content_item['type'] = [
            type_ for type_ in ('text', IMAGE, AUDIO, VIDEO) 
            if type_ in content_item
        ][0]
```

This ensures compatibility with HuggingFace processor expectations.

Sources: [qwen_agent/llm/transformers_llm.py:94-96]()

### Generation Modes

The `Transformers` class implements both streaming and non-streaming generation:

#### Streaming Generation

The `_chat_stream` method implements streaming text generation using threading:

```mermaid
flowchart TB
    Start["_chat_stream(messages, delta_stream, generate_cfg)"]
    
    Start --> GetInputs["inputs = self._get_inputs(messages)"]
    
    GetInputs --> CreateStreamer["streamer = self._get_streamer()<br/>Returns: TextIteratorStreamer(self.tokenizer,<br/>timeout=60.0, skip_prompt=True, skip_special_tokens=True)"]
    
    CreateStreamer --> UpdateCfg["generate_cfg.update(inputs)<br/>generate_cfg.update({<br/>'streamer': streamer,<br/>'max_new_tokens': generate_cfg.get('max_new_tokens', 2048)<br/>})"]
    
    UpdateCfg --> HandleSeed{{"'seed' in generate_cfg?"}}
    
    HandleSeed -->|Yes| SetSeed["from transformers import set_seed<br/>set_seed(generate_cfg['seed'])<br/>del generate_cfg['seed']"]
    HandleSeed -->|No| CreateThread
    
    SetSeed --> CreateThread["def generate_and_signal_complete():<br/>self.hf_model.generate(**generate_cfg)<br/><br/>t1 = Thread(target=generate_and_signal_complete)<br/>t1.start()"]
    
    CreateThread --> StreamLoop["partial_text = ''<br/>for new_text in streamer:"]
    
    StreamLoop --> Accumulate["partial_text += new_text"]
    
    Accumulate --> DeltaCheck{{"delta_stream?"}}
    
    DeltaCheck -->|True| YieldDelta["yield [Message(ASSISTANT, new_text)]"]
    DeltaCheck -->|False| YieldFull["yield [Message(ASSISTANT, partial_text)]"]
    
    YieldDelta --> StreamLoop
    YieldFull --> StreamLoop
```

**Diagram: Transformers._chat_stream() Implementation**

Key implementation details from [qwen_agent/llm/transformers_llm.py:135-167]():
- Uses `self._get_streamer()` to create a `TextIteratorStreamer` instance
- Runs `self.hf_model.generate()` in a separate thread to avoid blocking
- Supports both delta streaming (yields individual tokens) and full streaming (yields accumulated text)
- Handles seed setting via `transformers.set_seed()` for reproducibility

Sources: [qwen_agent/llm/transformers_llm.py:135-167](), [qwen_agent/llm/transformers_llm.py:81-84]()

#### Non-Streaming Generation

```python
def _chat_no_stream(
    self,
    messages: List[Message],
    generate_cfg: dict,
) -> List[Message]:
    inputs = self._get_inputs(messages)
    generate_cfg.update(inputs)
    generate_cfg.update(dict(
        max_new_tokens=generate_cfg.get('max_new_tokens', 2048)
    ))
    
    if 'seed' in generate_cfg:
        from transformers import set_seed
        set_seed(generate_cfg['seed'])
        del generate_cfg['seed']
    
    response = self.hf_model.generate(**generate_cfg)
    response = response[:, inputs['input_ids'].size(-1):]
    answer = self.tokenizer.batch_decode(response, skip_special_tokens=True)[0]
    return [Message(ASSISTANT, answer)]
```

The non-streaming path generates the complete response and strips the prompt portion from the output before decoding.

Sources: [qwen_agent/llm/transformers_llm.py:169-190]()

## OpenVINO Implementation

The `OpenVINO` class provides CPU-optimized inference using Intel's OpenVINO toolkit. It is designed for quantized models with efficient execution on CPU hardware.

### Model Export and Quantization

Before using OpenVINO, models must be exported and optionally quantized:

```bash
# Export and quantize a model using optimum-cli
optimum-cli export openvino \
    --model Qwen/Qwen2-7B-Instruct \
    --task text-generation-with-past \
    --weight-format int4 \
    --group-size 128 \
    --ratio 0.8 \
    Qwen2-7B-Instruct-ov
```

This creates an optimized model directory with `.xml` and `.bin` files for OpenVINO inference.

Sources: [qwen_agent/llm/openvino.py:34-35]()

### Configuration

```python
llm_cfg = {
    'ov_model_dir': 'Qwen2-7B-Instruct-ov',  # Path to exported OpenVINO model
    'model_type': 'openvino',
    'device': 'cpu',  # OpenVINO device (cpu, gpu, etc.)
    'ov_config': {}   # Optional OpenVINO-specific config
}
```

The `ov_model_dir` parameter is required and should point to the directory containing the exported OpenVINO model files.

Sources: [qwen_agent/llm/openvino.py:38-43](), [qwen_agent/llm/openvino.py:56-80]()

### Initialization

```python
def __init__(self, cfg: Optional[Dict] = None):
    super().__init__(cfg)
    if 'ov_model_dir' not in cfg:
        raise ValueError('Please provide openvino model directory through `ov_model_dir` in cfg.')
    
    from optimum.intel.openvino import OVModelForCausalLM
    from transformers import AutoConfig, AutoTokenizer
    
    self.ov_model = OVModelForCausalLM.from_pretrained(
        cfg['ov_model_dir'],
        device=cfg.get('device', 'cpu'),
        ov_config=cfg.get('ov_config', {}),
        config=AutoConfig.from_pretrained(cfg['ov_model_dir']),
    )
    self.tokenizer = AutoTokenizer.from_pretrained(cfg['ov_model_dir'])
```

The OpenVINO implementation loads the model using `OVModelForCausalLM` from `optimum-intel`, which provides an interface compatible with HuggingFace transformers.

Sources: [qwen_agent/llm/openvino.py:56-80]()

### Stop Sequence Handling

OpenVINO implements custom stopping criteria via the `_get_stopping_criteria` method defined at [qwen_agent/llm/openvino.py:82-106]():

```mermaid
flowchart TB
    GetCriteria["_get_stopping_criteria(generate_cfg)"]
    
    GetCriteria --> Import["from transformers.generation.stopping_criteria<br/>import StoppingCriteria, StoppingCriteriaList"]
    
    Import --> DefineClass["class StopSequenceCriteria(StoppingCriteria):<br/>__init__(stop_sequences, tokenizer)<br/>__call__(input_ids, scores, **kwargs)"]
    
    DefineClass --> NormalizeSeq{{"isinstance(stop_sequences, str)?"}}
    
    NormalizeSeq -->|Yes| MakeList["stop_sequences = [stop_sequences]"]
    NormalizeSeq -->|No| Store
    
    MakeList --> Store["self.stop_sequences = stop_sequences<br/>self.tokenizer = tokenizer"]
    
    Store --> CreateInstance["criteria = StopSequenceCriteria(<br/>generate_cfg['stop'], self.tokenizer)"]
    
    CreateInstance --> ReturnList["return StoppingCriteriaList([criteria])"]
    
    subgraph CallMethod["StopSequenceCriteria.__call__()"]
        Decode["decoded_output = self.tokenizer.decode(input_ids.tolist()[0])"]
        Check["return any(decoded_output.endswith(stop_sequence)<br/>for stop_sequence in self.stop_sequences)"]
        Decode --> Check
    end
```

**Diagram: OpenVINO Stop Sequence Implementation**

The `StopSequenceCriteria` class checks if the decoded output ends with any of the configured stop sequences. This is necessary because OpenVINO's generation does not natively support stop sequences the same way as API-based models.

Sources: [qwen_agent/llm/openvino.py:82-106]()

### Generation Implementation

#### Streaming Generation

The OpenVINO streaming implementation at [qwen_agent/llm/openvino.py:108-140]() follows a similar pattern to Transformers but with key differences:

```mermaid
flowchart TB
    Start["_chat_stream(messages, delta_stream, generate_cfg)"]
    
    Start --> Prepare["messages_plain = [message.model_dump() for message in messages]<br/>input_token = self.tokenizer.apply_chat_template(<br/>messages_plain, add_generation_prompt=True,<br/>return_tensors='pt').to(self.ov_model.device)"]
    
    Prepare --> CreateStreamer["streamer = TextIteratorStreamer(self.tokenizer,<br/>timeout=60.0, skip_prompt=True, skip_special_tokens=True)"]
    
    CreateStreamer --> UpdateCfg["generate_cfg.update({<br/>'input_ids': input_token,<br/>'streamer': streamer,<br/>'max_new_tokens': generate_cfg.get('max_new_tokens', 2048),<br/>'stopping_criteria': self._get_stopping_criteria(generate_cfg)<br/>})"]
    
    UpdateCfg --> RemoveKeys["del generate_cfg['stop']<br/>del generate_cfg['seed']"]
    
    RemoveKeys --> Thread["def generate_and_signal_complete():<br/>self.ov_model.generate(**generate_cfg)<br/><br/>t1 = Thread(target=generate_and_signal_complete)<br/>t1.start()"]
    
    Thread --> Loop["partial_text = ''<br/>for new_text in streamer:"]
    
    Loop --> Accumulate["partial_text += new_text"]
    
    Accumulate --> DeltaCheck{{"delta_stream?"}}
    
    DeltaCheck -->|True| YieldDelta["yield [Message(ASSISTANT, new_text)]"]
    DeltaCheck -->|False| YieldFull["yield [Message(ASSISTANT, partial_text)]"]
    
    YieldDelta --> Loop
    YieldFull --> Loop
```

**Diagram: OpenVINO._chat_stream() Implementation**

Key differences from Transformers:
- Does not use `_get_inputs()` method - directly calls `self.tokenizer.apply_chat_template()`
- Must explicitly remove `stop` and `seed` from `generate_cfg` as they are not supported
- Uses custom `_get_stopping_criteria()` to handle stop sequences
- Only supports text-only models (no multimodal capability)

Sources: [qwen_agent/llm/openvino.py:108-140]()

#### Non-Streaming Generation

```python
def _chat_no_stream(
    self,
    messages: List[Message],
    generate_cfg: dict,
) -> List[Message]:
    messages_plain = [message.model_dump() for message in messages]
    input_token = self.tokenizer.apply_chat_template(
        messages_plain, 
        add_generation_prompt=True, 
        return_tensors='pt'
    ).to(self.ov_model.device)
    
    generate_cfg.update(dict(
        input_ids=input_token,
        max_new_tokens=generate_cfg.get('max_new_tokens', 2048),
        stopping_criteria=self._get_stopping_criteria(generate_cfg=generate_cfg),
    ))
    del generate_cfg['stop']
    del generate_cfg['seed']
    
    response = self.ov_model.generate(**generate_cfg)
    response = response[:, len(input_token[0]):]
    answer = self.tokenizer.batch_decode(response, skip_special_tokens=True)[0]
    return [Message(ASSISTANT, answer)]
```

The non-streaming path follows the same pattern as Transformers, generating the complete response and stripping the prompt.

Sources: [qwen_agent/llm/openvino.py:142-162]()

## Model Registration and Selection

Both local model implementations use the `@register_llm` decorator to register with the global `LLM_REGISTRY`:

```python
# In transformers_llm.py
@register_llm('transformers')
class Transformers(BaseFnCallModel):
    ...

# In openvino.py
@register_llm('openvino')
class OpenVINO(BaseFnCallModel):
    ...
```

### Factory Selection Logic

The `get_chat_model` factory does not automatically detect local models. Users must explicitly specify `model_type`:

```python
# Explicit model_type required for local models
cfg = {
    'model': 'Qwen/Qwen2-7B-Instruct',
    'model_type': 'transformers',  # Must specify
    'device': 'cuda'
}

# Or for OpenVINO
cfg = {
    'ov_model_dir': 'Qwen2-7B-Instruct-ov',
    'model_type': 'openvino',  # Must specify
    'device': 'cpu'
}
```

When `model_type` is specified, the factory directly looks up the implementation in `LLM_REGISTRY`:

```python
if 'model_type' in cfg:
    model_type = cfg['model_type']
    if model_type in LLM_REGISTRY:
        return LLM_REGISTRY[model_type](cfg)
    else:
        raise ValueError(f'Please set model_type from {str(LLM_REGISTRY.keys())}')
```

Sources: [qwen_agent/llm/__init__.py:58-67](), [qwen_agent/llm/transformers_llm.py:27](), [qwen_agent/llm/openvino.py:27]()

## Comparison: Transformers vs OpenVINO

| Feature | Transformers | OpenVINO |
|---------|-------------|----------|
| **Model Format** | HuggingFace native | Exported .xml/.bin |
| **Primary Use Case** | General purpose, GPU | CPU-optimized inference |
| **Multimodal Support** | Yes (automatic detection) | No |
| **Quantization** | Via transformers | Via optimum-cli export |
| **Device Support** | cpu, cuda, mps, etc. | cpu, gpu (via OpenVINO) |
| **Seed Control** | Supported | Not supported |
| **Stop Sequences** | Via generate config | Custom StoppingCriteria |
| **Setup Complexity** | Load directly from hub | Requires model export step |

## Usage Examples

### Text-Only Transformers Model

```python
from qwen_agent.agents import Assistant

llm_cfg = {
    'model': 'Qwen/Qwen2-7B-Instruct',
    'model_type': 'transformers',
    'device': 'cuda',
    'generate_cfg': {
        'max_new_tokens': 2048,
        'top_p': 0.9,
        'temperature': 0.7
    }
}

bot = Assistant(
    llm=llm_cfg,
    system_message='You are a helpful assistant.',
    function_list=['code_interpreter']
)

messages = [{'role': 'user', 'content': 'Write a Python function to calculate fibonacci numbers'}]
for response in bot.run(messages):
    print(response)
```

Sources: [qwen_agent/llm/transformers_llm.py:32-39]()

### Multimodal Transformers Model

```python
llm_cfg = {
    'model': 'Qwen/Qwen2-VL-7B-Instruct',
    'model_type': 'transformers',
    'device': 'cuda'
}

bot = Assistant(llm=llm_cfg)

messages = [{
    'role': 'user',
    'content': [
        {'text': 'What is in this image?'},
        {'image': 'file:///path/to/image.jpg'}
    ]
}]

for response in bot.run(messages):
    print(response)
```

The Transformers implementation automatically detects multimodal capability and handles image processing.

Sources: [qwen_agent/llm/transformers_llm.py:54-68](), [qwen_agent/llm/transformers_llm.py:86-133]()

### OpenVINO Model

```python
# First, export the model (one-time setup):
# optimum-cli export openvino --model Qwen/Qwen2-7B-Instruct \
#     --task text-generation-with-past --weight-format int4 \
#     Qwen2-7B-Instruct-ov

llm_cfg = {
    'ov_model_dir': 'Qwen2-7B-Instruct-ov',
    'model_type': 'openvino',
    'device': 'cpu'
}

bot = Assistant(
    llm=llm_cfg,
    function_list=['code_interpreter']
)

messages = [{'role': 'user', 'content': 'Calculate the sum of squares from 1 to 100'}]
for response in bot.run(messages):
    print(response)
```

Sources: [qwen_agent/llm/openvino.py:34-54]()

## Integration with Agent Framework

Both local model implementations are fully compatible with the agent framework:

```mermaid
flowchart TB
    Agent["FnCallAgent.run()"]
    
    Agent -->|"self._call_llm(messages, functions)"| Preprocess["BaseChatModel._preprocess_messages()"]
    
    Preprocess --> FnCall["BaseFnCallModel.preprocess_fncall_messages()<br/>Uses: self.function_call_prompt.preprocess()"]
    
    FnCall --> ChatDecision{{"stream?"}}
    
    ChatDecision -->|Yes| StreamChat["Transformers._chat_stream()<br/>or OpenVINO._chat_stream()"]
    ChatDecision -->|No| NoStreamChat["Transformers._chat_no_stream()<br/>or OpenVINO._chat_no_stream()"]
    
    StreamChat --> InputPrep["Transformers: self._get_inputs(messages)<br/>OpenVINO: self.tokenizer.apply_chat_template()"]
    NoStreamChat --> InputPrep
    
    InputPrep --> Generate["self.hf_model.generate(**generate_cfg)<br/>or self.ov_model.generate(**generate_cfg)"]
    
    Generate --> Streamer["TextIteratorStreamer(self.tokenizer)<br/>in Thread"]
    
    Streamer --> YieldMsgs["yield [Message(ASSISTANT, text)]"]
    
    YieldMsgs --> Postprocess["BaseFnCallModel._postprocess_messages()"]
    
    Postprocess --> ParseFnCall["BaseFnCallModel.postprocess_fncall_messages()<br/>Uses: self.function_call_prompt.postprocess()"]
    
    ParseFnCall --> Agent
```

**Diagram: Local Model Call Flow in Agent Framework**

The local models integrate seamlessly with function calling through the `BaseFnCallModel` base class, which handles tool injection and response parsing.

Sources: [qwen_agent/llm/transformers_llm.py:28](), [qwen_agent/llm/openvino.py:28](), [qwen_agent/llm/function_calling.py]()

## Dependencies and Installation

### Transformers

```bash
pip install transformers torch

# For GPU support
pip install transformers torch --index-url https://download.pytorch.org/whl/cu118

# For multimodal models
pip install transformers torch qwen-vl-utils

# For audio models
pip install transformers torch librosa
```

Sources: [qwen_agent/llm/transformers_llm.py:46-52]()

### OpenVINO

```bash
pip install optimum[openvino] transformers

# Export a model
optimum-cli export openvino \
    --model MODEL_ID \
    --task text-generation-with-past \
    --weight-format int4 \
    OUTPUT_DIR
```

Sources: [qwen_agent/llm/openvino.py:61-72]()

---

# Page: Function Calling System

# Function Calling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/gui/utils.py](qwen_agent/gui/utils.py)
- [qwen_agent/llm/base.py](qwen_agent/llm/base.py)
- [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py](qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py)
- [qwen_agent/llm/function_calling.py](qwen_agent/llm/function_calling.py)

</details>



The Function Calling System provides the core mechanism for enabling LLMs to invoke external tools and functions within the Qwen-Agent framework. This system handles prompt formatting, message preprocessing/postprocessing, XML-based tool integration, and GUI display of function calls.

For information about the specific tools that can be called, see [Tool System](#4). For details about LLM model integration, see [LLM Abstraction Layer](#3.1).

## Architecture Overview

The Function Calling System separates prompt formatting strategies from model implementations, with specialized handling for GUI display:

```mermaid
graph TB
    subgraph "Prompt Strategy Layer"
        BaseFnCallPrompt["BaseFnCallPrompt"]
        NousFnCallPrompt["NousFnCallPrompt"]
        
        BaseFnCallPrompt --> NousFnCallPrompt
    end
    
    subgraph "Message Processing"
        preprocess_fncall_messages["preprocess_fncall_messages()"]
        postprocess_fncall_messages["postprocess_fncall_messages()"]
        
        NousFnCallPrompt --> preprocess_fncall_messages
        NousFnCallPrompt --> postprocess_fncall_messages
    end
    
    subgraph "XML Templates"
        FN_CALL_TEMPLATE["FN_CALL_TEMPLATE"]
        FN_CALL_TEMPLATE_WITH_CI["FN_CALL_TEMPLATE_WITH_CI"]
        tool_call_tags["<tool_call> tags"]
        code_tags["<code> tags"]
        
        FN_CALL_TEMPLATE --> tool_call_tags
        FN_CALL_TEMPLATE_WITH_CI --> code_tags
    end
    
    subgraph "GUI Display System"
        convert_fncall_to_text["convert_fncall_to_text()"]
        TOOL_CALL["TOOL_CALL template"]
        TOOL_OUTPUT["TOOL_OUTPUT template"] 
        THINK["THINK template"]
        
        convert_fncall_to_text --> TOOL_CALL
        convert_fncall_to_text --> TOOL_OUTPUT
        convert_fncall_to_text --> THINK
    end
    
    subgraph "Core Data Structures"
        FunctionCall["FunctionCall"]
        Message["Message"]
        ContentItem["ContentItem"]
    end
    
    postprocess_fncall_messages --> FunctionCall
    preprocess_fncall_messages --> Message
    convert_fncall_to_text --> ContentItem
```

**Sources:** [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py:27](), [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py:254-289](), [qwen_agent/gui/utils.py:66-143]()

## Function Calling Flow

The function calling process follows a structured pipeline that transforms natural language requests into executable function calls:

```mermaid
sequenceDiagram
    participant User
    participant BaseFnCallModel
    participant PromptStrategy as "Prompt Strategy"
    participant LLM as "LLM Service"
    participant Tool
    
    User->>BaseFnCallModel: "chat(messages, functions)"
    BaseFnCallModel->>BaseFnCallModel: "_preprocess_messages()"
    BaseFnCallModel->>PromptStrategy: "preprocess_fncall_messages()"
    PromptStrategy->>PromptStrategy: "Add function calling instructions"
    PromptStrategy->>BaseFnCallModel: "Formatted messages"
    BaseFnCallModel->>LLM: "_chat_with_functions()"
    LLM->>BaseFnCallModel: "Raw LLM response"
    BaseFnCallModel->>PromptStrategy: "postprocess_fncall_messages()"
    PromptStrategy->>PromptStrategy: "Parse function calls from text"
    PromptStrategy->>BaseFnCallModel: "Structured function calls"
    BaseFnCallModel->>User: "Messages with function_call objects"
    User->>Tool: "Execute function"
    Tool->>User: "Function result"
    User->>BaseFnCallModel: "Continue conversation with results"
```

**Sources:** [qwen_agent/llm/function_calling.py:117-133](), [qwen_agent/llm/base.py:108-138]()

## Prompt Strategy Implementation

### BaseFnCallPrompt Interface

The `BaseFnCallPrompt` class defines the abstract interface that all prompt strategies must implement:

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `preprocess_fncall_messages()` | Add function calling instructions to messages | Messages + functions | Formatted messages |
| `postprocess_fncall_messages()` | Parse function calls from LLM response | Raw LLM messages | Structured function calls |
| `format_plaintext_train_samples()` | Convert for training data | Messages + functions | Training samples |

**Sources:** [qwen_agent/llm/fncall_prompts/base_fncall_prompt.py:23-46]()

### QwenFnCallPrompt Strategy

The Qwen prompt strategy uses special tokens and structured formatting:

```mermaid
graph LR
    subgraph "QwenFnCallPrompt Tokens"
        FN_NAME["✿FUNCTION✿"]
        FN_ARGS["✿ARGS✿"]
        FN_RESULT["✿RESULT✿"]
        FN_EXIT["✿RETURN✿"]
    end
    
    subgraph "Message Flow"
        UserMsg["User Message"] --> SystemPrompt["System Prompt + Tool Descriptions"]
        SystemPrompt --> LLMResponse["LLM Response with Special Tokens"]
        LLMResponse --> Parser["Token Parser"]
        Parser --> FunctionCall["FunctionCall Object"]
    end
    
    FN_NAME -.-> Parser
    FN_ARGS -.-> Parser
    FN_RESULT -.-> Parser
    FN_EXIT -.-> Parser
```

Key characteristics:
- Uses Unicode special tokens (`✿FUNCTION✿`, `✿ARGS✿`, etc.) for reliable parsing
- Supports both sequential and parallel function calls
- Handles multimodal content and code snippets
- Includes stop words for proper tokenization

**Sources:** [qwen_agent/llm/fncall_prompts/qwen_fncall_prompt.py:233-237](), [qwen_agent/llm/fncall_prompts/qwen_fncall_prompt.py:327-332]()

### NousFnCallPrompt Strategy

The `NousFnCallPrompt` class implements XML-based function calling with special support for code execution:

#### XML Function Call Format

```mermaid
flowchart TD
    subgraph "Standard Function Call"
        tool_call_open["&lt;tool_call&gt;"]
        json_spec["JSON: {name, arguments}"]
        tool_call_close["&lt;/tool_call&gt;"]
        
        tool_call_open --> json_spec
        json_spec --> tool_call_close
    end
    
    subgraph "Code Interpreter Mode"
        tool_call_code["&lt;tool_call&gt;"]
        json_with_placeholder["JSON: {name, arguments: {code: ''}}"]
        code_open["&lt;code&gt;"]
        python_code["Python code content"]
        code_close["&lt;/code&gt;"]
        tool_call_end["&lt;/tool_call&gt;"]
        
        tool_call_code --> json_with_placeholder
        json_with_placeholder --> code_open
        code_open --> python_code
        python_code --> code_close
        code_close --> tool_call_end
    end
    
    subgraph "Function Response"
        tool_response_open["&lt;tool_response&gt;"]
        response_content["Function execution result"]
        tool_response_close["&lt;/tool_response&gt;"]
        
        tool_response_open --> response_content
        response_content --> tool_response_close
    end
```

#### Implementation Details

The `NousFnCallPrompt` class handles two distinct modes:

| Mode | Environment Variable | Template | Code Handling |
|------|---------------------|----------|---------------|
| Standard | `SPECIAL_CODE_MODE=false` | `FN_CALL_TEMPLATE` | Code in JSON arguments |
| Code Interpreter | `SPECIAL_CODE_MODE=true` | `FN_CALL_TEMPLATE_WITH_CI` | Separate `<code>` blocks |

Key methods:

- `preprocess_fncall_messages()` [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py:29-101]() - Converts function calls to XML text format
- `postprocess_fncall_messages()` [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py:103-251]() - Parses XML text back to `FunctionCall` objects
- `extract_fn()` [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py:300-319]() - Handles incomplete function call parsing

**Sources:** [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py:27](), [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py:254-289](), [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py:268-269]()

## Message Processing Pipeline

### Preprocessing Phase

The `preprocess_fncall_messages()` method transforms messages and function definitions into XML-formatted prompts:

```mermaid
flowchart TD
    input_messages["Input Messages"]
    input_functions["Function Definitions"]
    
    subgraph "NousFnCallPrompt.preprocess_fncall_messages()"
        convert_function_calls["Convert existing function_call to XML text"]
        convert_function_responses["Convert FUNCTION role to &lt;tool_response&gt;"]
        create_tool_descs["Format function definitions as JSON"]
        add_system_prompt["Add FN_CALL_TEMPLATE to system message"]
        handle_code_mode["Apply SPECIAL_CODE_MODE if needed"]
    end
    
    formatted_messages["XML-formatted Messages"]
    
    input_messages --> convert_function_calls
    input_functions --> create_tool_descs
    convert_function_calls --> convert_function_responses
    convert_function_responses --> create_tool_descs
    create_tool_descs --> add_system_prompt
    add_system_prompt --> handle_code_mode
    handle_code_mode --> formatted_messages
```

Key transformations:
- `ASSISTANT` messages with `function_call` → XML `<tool_call>` text [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py:49-78]()
- `FUNCTION` role messages → `<tool_response>` XML blocks [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py:79-86]()
- Function definitions → JSON tool descriptions in system prompt [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py:90-100]()

### Postprocessing Phase

The `postprocess_fncall_messages()` method parses XML function calls back into structured objects:

```mermaid
flowchart TD
    llm_response["LLM Text Response with XML"]
    
    subgraph "NousFnCallPrompt.postprocess_fncall_messages()"
        find_tool_call_tags["Find &lt;tool_call&gt; tags"]
        extract_json["Extract JSON from tool_call"]
        handle_code_blocks["Handle &lt;code&gt; blocks in SPECIAL_CODE_MODE"]
        parse_json["Parse JSON with json5.loads()"]
        create_function_call["Create FunctionCall objects"]
        handle_incomplete["Use extract_fn() for incomplete calls"]
        split_messages["Split thought and function call into separate messages"]
    end
    
    structured_messages["Messages with FunctionCall objects"]
    
    llm_response --> find_tool_call_tags
    find_tool_call_tags --> extract_json
    extract_json --> handle_code_blocks
    handle_code_blocks --> parse_json
    parse_json --> create_function_call
    create_function_call --> handle_incomplete
    handle_incomplete --> split_messages
    split_messages --> structured_messages
```

**Sources:** [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py:29-101](), [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py:103-251]()

## GUI Display System

The GUI system converts function calls into user-friendly HTML format for web interfaces.

### Display Templates

The `convert_fncall_to_text()` function uses HTML `<details>` elements for interactive display:

```mermaid
graph TD
    subgraph "GUI Templates"
        THINK_template["THINK template"]
        TOOL_CALL_template["TOOL_CALL template"] 
        TOOL_OUTPUT_template["TOOL_OUTPUT template"]
    end
    
    subgraph "Message Processing"
        reasoning_content["reasoning_content"]
        function_call["function_call object"]
        function_response["FUNCTION role message"]
    end
    
    subgraph "HTML Output"
        collapsible_thinking["&lt;details&gt;Thinking...&lt;/details&gt;"]
        collapsible_tool_call["&lt;details&gt;Start calling tool...&lt;/details&gt;"]
        collapsible_tool_output["&lt;details&gt;Finished tool calling&lt;/details&gt;"]
    end
    
    reasoning_content --> THINK_template
    function_call --> TOOL_CALL_template
    function_response --> TOOL_OUTPUT_template
    
    THINK_template --> collapsible_thinking
    TOOL_CALL_template --> collapsible_tool_call
    TOOL_OUTPUT_template --> collapsible_tool_output
```

### Template Definitions

| Template | Purpose | HTML Structure |
|----------|---------|----------------|
| `THINK` | Display reasoning content | `<details><summary>Thinking ...</summary>{thought}</details>` |
| `TOOL_CALL` | Display function invocation | `<details><summary>Start calling tool "{tool_name}" ...</summary>{tool_input}</details>` |
| `TOOL_OUTPUT` | Display function results | `<details><summary>Finished tool calling.</summary>{tool_output}</details>` |

### Multimodal Content Handling

The `convert_fncall_to_text()` function processes various content types:

- **Text content**: Direct inclusion with markdown formatting [qwen_agent/gui/utils.py:79-80]()
- **Image content**: Converted to `<img>` tags with base64 data URLs [qwen_agent/gui/utils.py:82-88]()
- **Audio content**: Displayed as `[Audio: {filename}]` placeholders [qwen_agent/gui/utils.py:89-90]()

**Sources:** [qwen_agent/gui/utils.py:20-39](), [qwen_agent/gui/utils.py:66-143](), [qwen_agent/gui/utils.py:74-94]()

## Configuration Options

The function calling system supports various configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `fncall_prompt_type` | str | `'nous'` | Prompt strategy (`'qwen'` or `'nous'`) |
| `parallel_function_calls` | bool | `False` | Enable multiple simultaneous function calls |
| `function_choice` | str | `'auto'` | Function selection (`'auto'`, `'none'`, or specific function name) |
| `thought_in_content` | bool | `False` | Include reasoning content in responses |

### Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `SPECIAL_CODE_MODE` | `'false'` | Enable separate `<code>` blocks for code interpreter |

**Sources:** [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py:268-269]()

### Usage Example

```python
# Configure function calling
llm = get_chat_model({
    'model': 'qwen-plus-latest',
    'model_server': 'dashscope',
    'generate_cfg': {
        'fncall_prompt_type': 'qwen',
        'parallel_function_calls': True
    }
})

# Define functions
functions = [{
    'name': 'get_weather',
    'description': 'Get current weather',
    'parameters': {
        'type': 'object',
        'properties': {
            'location': {'type': 'string'}
        }
    }
}]

# Make function call
responses = llm.chat(
    messages=[{'role': 'user', 'content': 'Weather in Tokyo?'}],
    functions=functions,
    stream=True
)
```

**Sources:** [examples/function_calling.py:36-60](), [examples/function_calling.py:83-98]()

## Error Handling and Validation

The system includes robust error handling for common function calling scenarios:

```mermaid
graph TD
    subgraph "Validation Checks"
        JSONValid["JSON Argument Validation"]
        FunctionExists["Function Name Validation"]
        ParameterCheck["Required Parameter Check"]
        ResponseFormat["Response Format Validation"]
    end
    
    subgraph "Error Recovery"
        IncompleteCall["Handle Incomplete Calls"]
        ParseError["JSON Parse Error Handling"]
        FallbackText["Fallback to Text Response"]
    end
    
    JSONValid --> ParseError
    FunctionExists --> FallbackText
    ParameterCheck --> IncompleteCall
    ResponseFormat --> FallbackText
```

**Sources:** [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py:212-228](), [qwen_agent/llm/function_calling.py:164-192]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/tools/base.py](qwen_agent/tools/base.py)
- [qwen_agent/tools/code_interpreter.py](qwen_agent/tools/code_interpreter.py)
- [run_server.py](run_server.py)

</details>



## Purpose and Scope

The Tool System provides an extensible architecture for integrating executable capabilities into Qwen-Agent's LLM-based workflows. Tools enable agents to perform actions beyond text generation, including code execution, file parsing, API calls, and integration with external services.

This document provides an overview of the tool architecture, registration mechanism, and built-in tool categories. For detailed documentation on specific components:
- Tool framework interfaces and registration patterns: see [Tool Framework & Registry](#4.1)
- Docker-based code execution: see [Code Interpreter](#4.2)
- Document parsing and RAG pipelines: see [Document Processing & RAG Tools](#4.3)
- External tool server integration: see [MCP Integration](#4.4)
- Storage and utility tools: see [Storage & Built-in Tools](#4.5)

For information on how agents invoke tools during execution, see [Function-Calling Agents](#2.2).

Sources: [qwen_agent/tools/base.py:1-217](), [qwen_agent/tools/code_interpreter.py:1-494]()

---

## Tool Architecture Overview

The tool system implements a registry-based architecture with three core components: the global registry, base tool interfaces, and concrete tool implementations.

### Architecture Diagram

```mermaid
graph TB
    subgraph "Registration Layer"
        Decorator["@register_tool decorator<br/>(base.py:44-59)"]
        Registry["TOOL_REGISTRY dict<br/>(base.py:24)"]
    end
    
    subgraph "Interface Layer"
        BaseTool["BaseTool (ABC)<br/>(base.py:109-191)"]
        BaseFileAccess["BaseToolWithFileAccess<br/>(base.py:193-217)"]
    end
    
    subgraph "Concrete Tools"
        CodeInterpreter["CodeInterpreter<br/>(code_interpreter.py:80-411)"]
        DocParser["DocParser / SimpleDocParser"]
        Retrieval["Retrieval"]
        Storage["Storage"]
        AmapWeather["AmapWeather"]
        MCPTools["Dynamically created MCP tools"]
    end
    
    subgraph "Execution Environment"
        Docker["Docker Container<br/>(Jupyter kernel)"]
        LocalFS["Local File System"]
        RemoteAPI["Remote APIs"]
        MCPServer["MCP Servers<br/>(stdio/SSE/HTTP)"]
    end
    
    Decorator -->|"Registers to"| Registry
    Registry -->|"Instantiates"| BaseTool
    
    BaseTool --> BaseFileAccess
    BaseTool --> AmapWeather
    BaseTool --> MCPTools
    BaseFileAccess --> CodeInterpreter
    BaseFileAccess --> DocParser
    BaseFileAccess --> Retrieval
    BaseFileAccess --> Storage
    
    CodeInterpreter -.->|"Executes in"| Docker
    DocParser -.->|"Reads from"| LocalFS
    Storage -.->|"Persists to"| LocalFS
    AmapWeather -.->|"Calls"| RemoteAPI
    MCPTools -.->|"Connects to"| MCPServer
```

**Tool Architecture**: Tools are discovered through `TOOL_REGISTRY`, implement either `BaseTool` or `BaseToolWithFileAccess`, and execute in various environments depending on their requirements.

Sources: [qwen_agent/tools/base.py:24](), [qwen_agent/tools/base.py:44-59](), [qwen_agent/tools/base.py:109-217](), [qwen_agent/tools/code_interpreter.py:80-411]()

---

## Tool Registration System

### Global Registry

The `TOOL_REGISTRY` dictionary ([qwen_agent/tools/base.py:24]()) serves as the central registry for all available tools. Agents query this registry during function-calling workflows to resolve tool names to tool classes.

```python
TOOL_REGISTRY = {}
```

### Registration Decorator

The `@register_tool` decorator ([qwen_agent/tools/base.py:44-59]()) provides a declarative interface for adding tools to the registry:

```python
@register_tool('code_interpreter')
class CodeInterpreter(BaseToolWithFileAccess):
    description = 'Python code sandbox, which can be used to execute Python code.'
    parameters = {...}
```

**Decorator Behavior**:
- Validates that the tool name is unique (unless `allow_overwrite=True`)
- Sets the `name` class attribute
- Adds the tool class to `TOOL_REGISTRY`
- Validates consistency between decorator argument and class attribute

Sources: [qwen_agent/tools/base.py:44-59](), [qwen_agent/tools/code_interpreter.py:80-93]()

---

## Tool Interface Hierarchy

### BaseTool Interface

The `BaseTool` abstract base class ([qwen_agent/tools/base.py:109-191]()) defines the core interface all tools must implement:

| Property/Method | Type | Description |
|----------------|------|-------------|
| `name` | `str` | Unique tool identifier (set by decorator) |
| `description` | `str` | Human-readable tool description |
| `parameters` | `Union[List[dict], dict]` | JSON Schema or list of parameter definitions |
| `call(params, **kwargs)` | Abstract method | Tool execution logic |
| `function` | Property | Returns OpenAI-compatible function schema |
| `name_for_human` | Property | Display name (defaults to `name`) |
| `args_format` | Property | Auto-generated format instructions |
| `file_access` | Property | Returns `False` (overridden in subclass) |

**Parameter Schema Validation**: When `parameters` is a dict, `BaseTool.__init__` validates it conforms to OpenAI-compatible JSON Schema using `is_tool_schema()` ([qwen_agent/tools/base.py:62-106]()).

### BaseToolWithFileAccess

The `BaseToolWithFileAccess` subclass ([qwen_agent/tools/base.py:193-217]()) extends `BaseTool` for tools that interact with files:

**Key Features**:
- Initializes `work_dir` from config or defaults to `DEFAULT_WORKSPACE/tools/{name}`
- Overrides `file_access` property to return `True`
- Implements `call()` to automatically download remote files to `work_dir` before tool execution
- Uses `save_url_to_local_work_dir()` for URL-to-local-path conversion

Sources: [qwen_agent/tools/base.py:109-217]()

---

## Tool Execution Flow

The following diagram illustrates how agents discover and execute tools during runtime:

```mermaid
sequenceDiagram
    participant Agent as "FnCallAgent"
    participant Registry as "TOOL_REGISTRY"
    participant ToolClass as "Tool Class"
    participant ToolInstance as "Tool Instance"
    participant Environment as "Execution Environment"
    
    Agent->>Registry: "Lookup tool by name"
    Registry-->>Agent: "Return tool class"
    
    Agent->>ToolClass: "Instantiate with cfg"
    ToolClass->>ToolClass: "Validate parameters schema"
    ToolClass->>ToolClass: "Initialize work_dir (if file access)"
    ToolClass-->>Agent: "Return tool instance"
    
    Agent->>ToolInstance: "call(params, files=...)"
    
    alt "BaseToolWithFileAccess"
        ToolInstance->>ToolInstance: "Download remote files to work_dir"
    end
    
    ToolInstance->>ToolInstance: "_verify_json_format_args(params)"
    ToolInstance->>Environment: "Execute tool logic"
    Environment-->>ToolInstance: "Result"
    
    ToolInstance-->>Agent: "Return result (str/dict/list)"
```

**Execution Pipeline**:
1. Agent detects function call in LLM response
2. Registry lookup resolves tool name to tool class
3. Tool instantiation validates configuration and initializes state
4. File access tools automatically download remote files
5. Parameter validation ensures JSON schema compliance
6. Tool logic executes in appropriate environment
7. Result returned to agent for message injection

Sources: [qwen_agent/tools/base.py:109-217]()

---

## Built-in Tool Categories

### Code Execution Tools

**CodeInterpreter** ([qwen_agent/tools/code_interpreter.py:80-411]()) executes Python code in isolated Docker containers with Jupyter kernel support. Key characteristics:

- **Isolation**: Each tool instance runs in a separate Docker container
- **Persistence**: Maintains kernel state across multiple executions
- **Multimodal Output**: Returns text results and base64-encoded images
- **Timeout Protection**: Configurable execution time limits

For detailed architecture, see [Code Interpreter](#4.2).

### Document Processing Tools

Tools for parsing, chunking, and retrieving document content:

| Tool | Purpose | Base Class |
|------|---------|------------|
| `SimpleDocParser` | Basic document parsing (PDF, DOCX, etc.) | `BaseToolWithFileAccess` |
| `DocParser` | Advanced parsing with caching | `BaseToolWithFileAccess` |
| `Retrieval` | Hybrid search over document chunks | `BaseToolWithFileAccess` |

These tools support RAG workflows by extracting and indexing document content. See [Document Processing & RAG Tools](#4.3).

### Storage and Persistence

**Storage** tool provides key-value persistence using `diskcache` for maintaining state across agent executions. See [Storage & Built-in Tools](#4.5).

### External API Tools

Tools for calling third-party services:

- **AmapWeather**: Weather data from Amap API
- **Custom API wrappers**: User-defined tools for external services

### MCP Tools

The **MCPManager** singleton dynamically discovers and registers tools from Model Context Protocol servers. These tools are created at runtime and added to `TOOL_REGISTRY`. See [MCP Integration](#4.4).

Sources: [qwen_agent/tools/code_interpreter.py:80-411]()

---

## Tool Configuration

### Configuration Structure

Tools receive configuration through the `cfg` parameter in `__init__`:

```python
tool = CodeInterpreter(cfg={
    'work_dir': '/custom/work/dir',
    'name_for_human': 'Python Executor',
    'args_format': 'Custom format instructions'
})
```

### Standard Configuration Keys

| Key | Type | Used By | Description |
|-----|------|---------|-------------|
| `work_dir` | `str` | `BaseToolWithFileAccess` | Working directory for file operations |
| `name_for_human` | `str` | All tools | Display name in UI |
| `args_format` | `str` | All tools | Custom parameter format instructions |

### Environment Variables

Some tools use environment variables for system-wide configuration:

| Variable | Used By | Default | Description |
|----------|---------|---------|-------------|
| `M6_CODE_INTERPRETER_WORK_DIR` | `CodeInterpreter` | `DEFAULT_WORKSPACE/tools/code_interpreter` | Kernel working directory |
| `M6_CODE_INTERPRETER_STATIC_URL` | `CodeInterpreter` | Local file path | URL prefix for serving images |

Sources: [qwen_agent/tools/base.py:114-120](), [qwen_agent/tools/base.py:195-199](), [qwen_agent/tools/code_interpreter.py:94-112](), [run_server.py:108-122]()

---

## Tool Error Handling

The `ToolServiceError` exception ([qwen_agent/tools/base.py:27-41]()) provides structured error reporting:

```python
class ToolServiceError(Exception):
    def __init__(self, exception=None, code=None, message=None, extra=None):
        # Wraps underlying exceptions with error codes and metadata
```

**Error Context**:
- `exception`: Original exception object
- `code`: Error code string
- `message`: Human-readable error message
- `extra`: Additional error metadata

Agents catch `ToolServiceError` to format error messages for LLM observation.

Sources: [qwen_agent/tools/base.py:27-41]()

---

## Creating Custom Tools

### Basic Tool Pattern

```python
from qwen_agent.tools.base import BaseTool, register_tool

@register_tool('my_custom_tool')
class MyCustomTool(BaseTool):
    description = 'Description of what the tool does'
    parameters = {
        'type': 'object',
        'properties': {
            'arg1': {'type': 'string', 'description': 'First argument'}
        },
        'required': ['arg1']
    }
    
    def call(self, params, **kwargs):
        params_dict = self._verify_json_format_args(params)
        # Tool logic here
        return result_string
```

### File Access Tool Pattern

```python
from qwen_agent.tools.base import BaseToolWithFileAccess, register_tool

@register_tool('my_file_tool')
class MyFileTool(BaseToolWithFileAccess):
    description = 'Tool that processes files'
    parameters = {...}
    
    def call(self, params, files=None, **kwargs):
        super().call(params=params, files=files)  # Downloads files
        # Files now available in self.work_dir
        return result_string
```

For advanced patterns, see [Advanced Patterns](#7.4).

Sources: [qwen_agent/tools/base.py:44-217]()

---

## Tool Function Schema Format

Tools expose their metadata through the `function` property ([qwen_agent/tools/base.py:165-172]()), which returns an OpenAI-compatible function schema:

```python
{
    'name': 'code_interpreter',
    'description': 'Python code sandbox, which can be used to execute Python code.',
    'parameters': {
        'type': 'object',
        'properties': {
            'code': {
                'description': 'The python code.',
                'type': 'string'
            }
        },
        'required': ['code']
    }
}
```

This schema is injected into LLM system prompts to enable function-calling behavior. See [Function Calling System](#3.5) for prompt template details.

Sources: [qwen_agent/tools/base.py:165-172](), [qwen_agent/tools/code_interpreter.py:83-92]()

---

# Page: Tool Framework & Registry

# Tool Framework & Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/assistant_qwen3vl.py](examples/assistant_qwen3vl.py)
- [examples/cookbook_think_with_images.ipynb](examples/cookbook_think_with_images.ipynb)
- [examples/resource/hopinn.jpg](examples/resource/hopinn.jpg)
- [qwen_agent/tools/__init__.py](qwen_agent/tools/__init__.py)
- [qwen_agent/tools/base.py](qwen_agent/tools/base.py)
- [qwen_agent/tools/code_interpreter.py](qwen_agent/tools/code_interpreter.py)
- [run_server.py](run_server.py)

</details>



This page documents the tool framework and registration system in Qwen-Agent. It covers the base abstractions (`BaseTool`, `BaseToolWithFileAccess`), the global registry (`TOOL_REGISTRY`), the registration decorator (`@register_tool`), and the schema validation system. For information about specific built-in tools like CodeInterpreter or RAG components, see [4.2](#4.2), [4.3](#4.3), [4.4](#4.4), and [4.5](#4.5). For how agents use tools, see [2.2](#2.2).

---

## Overview

The tool system provides a pluggable architecture for extending agent capabilities. Tools are registered into a global registry (`TOOL_REGISTRY`) via the `@register_tool` decorator and discovered at runtime. All tools inherit from `BaseTool` or its file-aware extension `BaseToolWithFileAccess`.

**Sources:** [qwen_agent/tools/base.py:1-217]()

---

## Tool Registration System

### Global Registry

The `TOOL_REGISTRY` is a module-level dictionary that stores all registered tool classes:

```python
TOOL_REGISTRY = {}
```

This registry is populated automatically when tool modules are imported. Agents look up tools by name at runtime using this dictionary.

**Sources:** [qwen_agent/tools/base.py:24](), [qwen_agent/tools/__init__.py:16-53]()

### Registration Decorator

The `@register_tool(name, allow_overwrite=False)` decorator registers tool classes:

```mermaid
flowchart LR
    A["Tool Class Definition"] --> B["@register_tool('tool_name')"]
    B --> C["Decorator Validates"]
    C --> D{"Name in TOOL_REGISTRY?"}
    D -->|"Yes + allow_overwrite=True"| E["Log Warning"]
    D -->|"Yes + allow_overwrite=False"| F["Raise ValueError"]
    D -->|"No"| G["Add to TOOL_REGISTRY"]
    E --> G
    F --> H["Registration Failed"]
    G --> I["cls.name = 'tool_name'"]
    I --> J["Return Class"]
```

**Registration Flow Diagram**

The decorator performs the following operations:

1. **Name Validation**: Ensures the `name` parameter matches `cls.name` if both are set
2. **Uniqueness Check**: Raises `ValueError` if the tool name already exists (unless `allow_overwrite=True`)
3. **Registry Population**: Adds the class to `TOOL_REGISTRY` with the tool name as key
4. **Class Mutation**: Sets `cls.name = name` on the tool class

**Example Usage:**

```python
@register_tool('code_interpreter')
class CodeInterpreter(BaseToolWithFileAccess):
    description = 'Python code sandbox...'
    # ...
```

**Sources:** [qwen_agent/tools/base.py:44-59](), [qwen_agent/tools/code_interpreter.py:80-81]()

---

## Base Tool Classes

### Class Hierarchy

```mermaid
classDiagram
    class BaseTool {
        <<abstract>>
        +str name
        +str description
        +Union[List, dict] parameters
        +__init__(cfg)
        +call(params, **kwargs)* str
        +_verify_json_format_args(params) dict
        +function() dict
        +name_for_human() str
        +args_format() str
        +file_access() bool
    }
    
    class BaseToolWithFileAccess {
        +str work_dir
        +__init__(cfg)
        +call(params, files, **kwargs) str
        +file_access() bool
    }
    
    class CodeInterpreter {
        +str instance_id
        +str docker_image_name
        +call(params, files, timeout)
        +_start_kernel(kernel_id)
        +_execute_code(kc, code)
    }
    
    class DocParser {
        +call(params, files)
    }
    
    class Retrieval {
        +call(params, files)
    }
    
    class MCPManager {
        +call(params)
    }
    
    BaseTool <|-- BaseToolWithFileAccess
    BaseTool <|-- MCPManager
    BaseToolWithFileAccess <|-- CodeInterpreter
    BaseToolWithFileAccess <|-- DocParser
    BaseToolWithFileAccess <|-- Retrieval
```

**Tool Class Hierarchy**

**Sources:** [qwen_agent/tools/base.py:109-217](), [qwen_agent/tools/code_interpreter.py:80-494]()

### BaseTool Abstract Class

`BaseTool` defines the core interface that all tools must implement:

| Attribute/Method | Type | Description |
|-----------------|------|-------------|
| `name` | `str` | Unique identifier for the tool (set by `@register_tool`) |
| `description` | `str` | Human-readable description shown to the LLM |
| `parameters` | `Union[List[dict], dict]` | Parameter schema (legacy list or OpenAI JSON schema) |
| `call(params, **kwargs)` | Abstract method | Tool execution logic, must return `str`, `list`, `dict`, or `List[ContentItem]` |
| `function` | Property | Returns OpenAI-compatible function definition dict |
| `name_for_human` | Property | Display name (defaults to `name`) |
| `args_format` | Property | Instructions for argument formatting |
| `file_access` | Property | Whether tool supports file operations (default `False`) |

**Constructor:**

```python
def __init__(self, cfg: Optional[dict] = None):
    self.cfg = cfg or {}
    # Validates that name is set and parameters follow schema if dict
```

The constructor validates that:
- `name` is set (either by `@register_tool` or as a class attribute)
- If `parameters` is a dict, it conforms to OpenAI JSON schema format via `is_tool_schema()`

**Sources:** [qwen_agent/tools/base.py:109-191]()

### Parameter Validation

Tools support two parameter schema formats:

1. **Legacy List Format** (deprecated):
```python
parameters = [
    {'name': 'param1', 'type': 'string', 'required': True},
    # ...
]
```

2. **OpenAI JSON Schema Format** (preferred):
```python
parameters = {
    'type': 'object',
    'properties': {
        'param1': {'type': 'string', 'description': '...'},
    },
    'required': ['param1']
}
```

The `is_tool_schema(obj)` function validates the OpenAI schema format:

```mermaid
flowchart TD
    A["is_tool_schema(obj)"] --> B{"Has keys: name, description, parameters?"}
    B -->|No| C["Return False"]
    B -->|Yes| D{"parameters has: type, properties, required?"}
    D -->|No| C
    D -->|Yes| E{"parameters['type'] == 'object'?"}
    E -->|No| C
    E -->|Yes| F{"required ⊆ properties.keys()?"}
    F -->|No| C
    F -->|Yes| G["Validate schema with jsonschema"]
    G -->|SchemaError| C
    G -->|Valid| H["Return True"]
```

**Schema Validation Flow**

The `_verify_json_format_args(params, strict_json=False)` method validates runtime arguments against the schema using the `jsonschema` library.

**Sources:** [qwen_agent/tools/base.py:62-107](), [qwen_agent/tools/base.py:140-162]()

### BaseToolWithFileAccess Extension

`BaseToolWithFileAccess` extends `BaseTool` for tools that need file operations:

**Key Features:**

1. **Working Directory Management**: 
   - Default: `{DEFAULT_WORKSPACE}/tools/{tool_name}`
   - Configurable via `cfg['work_dir']`

2. **Automatic File Downloading**:
   - The `call()` method accepts a `files` parameter (list of URLs or paths)
   - Automatically downloads remote files to `work_dir` using `save_url_to_local_work_dir()`

3. **File Access Flag**:
   - Overrides `file_access` property to return `True`

**Constructor:**

```python
def __init__(self, cfg: Optional[Dict] = None):
    super().__init__(cfg)
    default_work_dir = os.path.join(DEFAULT_WORKSPACE, 'tools', self.name)
    self.work_dir: str = self.cfg.get('work_dir', default_work_dir)
```

**Call Signature:**

```python
def call(self, params: Union[str, dict], files: List[str] = None, **kwargs) -> str:
    # Copy remote files to working directory
    if files:
        os.makedirs(self.work_dir, exist_ok=True)
        for file in files:
            save_url_to_local_work_dir(file, self.work_dir)
    # Subclass implements tool-specific logic
```

**Sources:** [qwen_agent/tools/base.py:193-217]()

---

## Tool Lifecycle

```mermaid
sequenceDiagram
    participant M as "Module Import"
    participant D as "@register_tool Decorator"
    participant R as "TOOL_REGISTRY"
    participant A as "Agent Initialization"
    participant T as "Tool Instance"
    participant E as "Agent Execution"
    
    M->>D: Import tool module
    D->>D: Validate name & schema
    D->>R: TOOL_REGISTRY[name] = ToolClass
    D->>M: Return decorated class
    
    A->>A: function_list = ['tool_name']
    A->>R: Lookup 'tool_name'
    R-->>A: Return ToolClass
    A->>T: ToolClass(cfg)
    T->>T: Validate schema & name
    T-->>A: Tool instance
    
    E->>E: LLM suggests tool call
    E->>T: tool.call(params, files)
    T->>T: Validate params
    T->>T: Execute tool logic
    T-->>E: Return result string
```

**Tool Registration and Invocation Lifecycle**

**Lifecycle Stages:**

1. **Import Time**: 
   - Tool modules are imported (e.g., `from qwen_agent.tools import CodeInterpreter`)
   - `@register_tool` decorator executes, populating `TOOL_REGISTRY`

2. **Agent Initialization**:
   - Agent receives `function_list` parameter (e.g., `['code_interpreter', 'web_search']`)
   - Looks up each tool name in `TOOL_REGISTRY`
   - Instantiates tool classes with configuration

3. **Runtime Execution**:
   - LLM generates function call with tool name and parameters
   - Agent calls `tool.call(params, files)`
   - Tool validates parameters and executes
   - Returns result as string (or list/dict for multimodal content)

**Sources:** [qwen_agent/tools/__init__.py:15-31](), [qwen_agent/agents/fncall_agent.py:114-179]() (from context knowledge)

---

## Code Entity Mapping

```mermaid
graph TB
    subgraph "Python Module Space"
        TR["TOOL_REGISTRY<br/>(dict)"]
        BT["BaseTool<br/>(ABC)"]
        BTWFA["BaseToolWithFileAccess<br/>(ABC)"]
        RT["@register_tool<br/>(decorator)"]
    end
    
    subgraph "Built-in Tools"
        CI["CodeInterpreter"]
        DP["DocParser"]
        RT_TOOL["Retrieval"]
        MCP["MCPManager"]
        IMG["ImageGen"]
        WS["WebSearch"]
    end
    
    subgraph "Configuration"
        CFG["cfg: dict<br/>{work_dir, ...}"]
        WD["work_dir: str"]
    end
    
    subgraph "Agent Usage"
        FL["function_list: List[str]"]
        AGENT["FnCallAgent"]
    end
    
    RT -->|"Populates"| TR
    RT -->|"Decorates"| CI
    RT -->|"Decorates"| DP
    RT -->|"Decorates"| RT_TOOL
    RT -->|"Decorates"| MCP
    
    BT <|--"Extends" BTWFA
    BT <|--"Implements" MCP
    BTWFA <|--"Implements" CI
    BTWFA <|--"Implements" DP
    BTWFA <|--"Implements" RT_TOOL
    
    CFG -->|"Configures"| BTWFA
    BTWFA -->|"Sets"| WD
    
    FL -->|"Queries"| TR
    TR -->|"Returns class"| AGENT
    AGENT -->|"Instantiates"| CI
```

**Code Entity Relationships in Tool System**

| Code Entity | File Path | Purpose |
|-------------|-----------|---------|
| `TOOL_REGISTRY` | [qwen_agent/tools/base.py:24]() | Global dict mapping tool names to classes |
| `@register_tool` | [qwen_agent/tools/base.py:44-59]() | Decorator that populates `TOOL_REGISTRY` |
| `BaseTool` | [qwen_agent/tools/base.py:109-191]() | Abstract base class for all tools |
| `BaseToolWithFileAccess` | [qwen_agent/tools/base.py:193-217]() | Extension for file-aware tools |
| `is_tool_schema` | [qwen_agent/tools/base.py:62-106]() | Validates OpenAI-compatible schemas |
| `CodeInterpreter` | [qwen_agent/tools/code_interpreter.py:80-81]() | Example tool (Docker-based Python execution) |
| `DEFAULT_WORKSPACE` | [qwen_agent/settings.py]() (inferred) | Default root for tool working directories |

**Sources:** [qwen_agent/tools/base.py:1-217](), [qwen_agent/tools/code_interpreter.py:1-494](), [qwen_agent/tools/__init__.py:1-53]()

---

## Error Handling

The tool system defines a custom exception for service errors:

```python
class ToolServiceError(Exception):
    def __init__(self,
                 exception: Optional[Exception] = None,
                 code: Optional[str] = None,
                 message: Optional[str] = None,
                 extra: Optional[dict] = None):
        # Wraps exceptions with additional context
```

Tools can raise `ToolServiceError` with error codes and extra metadata to provide structured error information to agents.

**Sources:** [qwen_agent/tools/base.py:27-41]()

---

## Built-in Tools Summary

The framework includes these built-in tools (registered in `TOOL_REGISTRY`):

| Tool Name | Class | File Access | Description |
|-----------|-------|-------------|-------------|
| `code_interpreter` | `CodeInterpreter` | Yes | Docker-based Python sandbox |
| `doc_parser` | `DocParser` | Yes | PDF/DOCX/PPTX document parsing |
| `retrieval` | `Retrieval` | Yes | RAG-based document retrieval |
| `mcp_manager` | `MCPManager` | No | Model Context Protocol client |
| `image_gen` | `ImageGen` | No | Image generation via wanx API |
| `web_search` | `WebSearch` | No | Web search integration |
| `amap_weather` | `AmapWeather` | No | Weather data API |
| `storage` | `Storage` | No | Key-value persistence |

**Sources:** [qwen_agent/tools/__init__.py:15-53]()

---

## Configuration and Customization

### Tool Configuration

Tools receive configuration via the `cfg` dictionary parameter:

```python
tool_cfg = {
    'work_dir': '/custom/path',
    'name_for_human': 'Custom Display Name',
    'args_format': 'Custom argument instructions',
    # Tool-specific configs...
}
tool = CodeInterpreter(cfg=tool_cfg)
```

### Custom Tool Development

To create a custom tool:

1. **Define the Class**:
```python
from qwen_agent.tools import BaseTool, register_tool

@register_tool('my_tool')
class MyTool(BaseTool):
    description = 'What the tool does'
    parameters = {
        'type': 'object',
        'properties': {
            'param1': {'type': 'string', 'description': '...'}
        },
        'required': ['param1']
    }
    
    def call(self, params, **kwargs):
        params_dict = self._verify_json_format_args(params)
        # Implement tool logic
        return "result string"
```

2. **Import the Module**:
```python
from my_tools import MyTool  # Triggers registration
```

3. **Use in Agent**:
```python
agent = FnCallAgent(
    llm=llm_cfg,
    function_list=['my_tool']
)
```

**Sources:** [qwen_agent/tools/base.py:109-217](), [examples/assistant_qwen3vl.py:28-38]()

---

## Integration with Agents

Agents use tools through the `function_list` parameter:

```mermaid
flowchart LR
    A["Agent.__init__(function_list=['tool1', 'tool2'])"] --> B["For each tool name"]
    B --> C["TOOL_REGISTRY[name]"]
    C --> D["ToolClass(cfg)"]
    D --> E["Store in self.function_map"]
    
    F["LLM Output: Function Call"] --> G["Parse tool name & params"]
    G --> H["self.function_map[name]"]
    H --> I["tool.call(params, files)"]
    I --> J["Append result to messages"]
```

**Agent-Tool Integration Flow**

When an agent is initialized with `function_list=['code_interpreter', 'web_search']`:

1. Each tool name is looked up in `TOOL_REGISTRY`
2. Tool classes are instantiated with agent's configuration
3. Tool instances are stored in `self.function_map` (or similar)
4. During execution, when LLM generates a function call, the agent invokes the corresponding tool
5. Tool results are formatted as `FUNCTION` role messages and fed back to the LLM

**Sources:** [examples/assistant_qwen3vl.py:22-40](), [run_server.py:1-159]() (inferred agent usage)

---

# Page: Code Interpreter

# Code Interpreter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/tools/base.py](qwen_agent/tools/base.py)
- [qwen_agent/tools/code_interpreter.py](qwen_agent/tools/code_interpreter.py)
- [run_server.py](run_server.py)

</details>



## Purpose and Scope

The Code Interpreter is a tool that provides isolated Python code execution capabilities within the Qwen-Agent framework. It runs Python code inside Docker containers with Jupyter kernels, ensuring safe execution while supporting multimodal outputs including text, images, and error traces.

This document covers the Docker-based execution architecture, Jupyter kernel management, connection lifecycle, and result handling. For the general tool registration system, see [Tool Framework & Registry](#4.1). For file handling utilities used by Code Interpreter, see [File Operations & Content Handling](#5.3).

**Sources:** [qwen_agent/tools/code_interpreter.py:1-494]()

## Architecture Overview

The Code Interpreter implements a three-layer architecture: a host-side tool interface, a Docker container execution environment, and a Jupyter kernel messaging system.

```mermaid
graph TB
    subgraph "Host Layer"
        CI[CodeInterpreter<br/>BaseToolWithFileAccess]
        KC[BlockingKernelClient<br/>jupyter_client]
        HostConn[host_connection_file<br/>kernel_connection_file_*_host.json]
    end
    
    subgraph "Docker Container"
        Container[Docker Container<br/>code-interpreter:latest]
        Kernel[IPython Kernel<br/>ipykernel]
        ContainerConn[container_connection_file<br/>kernel_connection_file_*_container.json]
        WorkDir["/workspace<br/>Mounted Volume"]
    end
    
    subgraph "Global State"
        KernelReg["_KERNEL_CLIENTS<br/>dict[kernel_id, client]"]
        DockerReg["_DOCKER_CONTAINERS<br/>dict[kernel_id, container_id]"]
    end
    
    subgraph "Storage"
        HostWorkDir["work_dir<br/>Local filesystem"]
        Images["*.png files<br/>Generated images"]
        FontFile["AlibabaPuHuiTi font<br/>For Chinese charts"]
    end
    
    CI -->|"call(code)"| KC
    CI -->|"Reads"| HostConn
    CI -->|"Manages"| KernelReg
    CI -->|"Manages"| DockerReg
    
    KC -->|"ZMQ over TCP<br/>Ports: shell, iopub, stdin, hb, control"| Kernel
    
    Kernel -->|"Reads"| ContainerConn
    Kernel -->|"Executes in"| WorkDir
    
    Container -->|"Contains"| Kernel
    Container -->|"Mounts"| WorkDir
    
    WorkDir -.->|"Shared Volume"| HostWorkDir
    
    Kernel -->|"Generates"| Images
    Images -->|"Saved to"| HostWorkDir
    
    FontFile -.->|"Copied to"| HostWorkDir
    HostWorkDir -.->|"Accessible from"| WorkDir
    
    KernelReg -->|"Stores"| KC
    DockerReg -->|"Tracks"| Container
```

**Sources:** [qwen_agent/tools/code_interpreter.py:51-78](), [qwen_agent/tools/code_interpreter.py:80-112](), [qwen_agent/tools/code_interpreter.py:215-340]()

## Class Structure and Registration

The `CodeInterpreter` class is registered with the tool registry and inherits file access capabilities:

| Component | Type | Purpose |
|-----------|------|---------|
| `@register_tool('code_interpreter')` | Decorator | Registers tool in `TOOL_REGISTRY` |
| `CodeInterpreter` | Class | Main tool implementation |
| `BaseToolWithFileAccess` | Base Class | Provides file handling and `work_dir` management |
| `description` | Class Attribute | Tool description for LLM function calling |
| `parameters` | Class Attribute | JSON schema for code parameter |

The tool schema defines a single parameter:

```json
{
  "type": "object",
  "properties": {
    "code": {
      "description": "The python code.",
      "type": "string"
    }
  },
  "required": ["code"]
}
```

**Sources:** [qwen_agent/tools/code_interpreter.py:80-93](), [qwen_agent/tools/base.py:193-203]()

## Docker Container Architecture

### Image Building

The Code Interpreter uses a custom Docker image built from [qwen_agent/tools/resource/code_interpreter_image.dockerfile:1-end](). The image is built on-demand during first use:

```mermaid
flowchart TD
    Init["CodeInterpreter.__init__()"] --> CheckDocker["_check_docker_availability()"]
    CheckDocker --> CheckDeps["_check_host_deps()"]
    
    FirstCall["First call() invocation"] --> NeedKernel{"kernel_id in<br/>_KERNEL_CLIENTS?"}
    
    NeedKernel -->|No| BuildImage["_build_docker_image()"]
    NeedKernel -->|Yes| UseExisting["Use existing kernel"]
    
    BuildImage --> CheckImage{"docker images -q<br/>code-interpreter:latest"}
    CheckImage -->|Exists| Skip["Skip build"]
    CheckImage -->|Missing| Build["docker build<br/>-t code-interpreter:latest<br/>-f DOCKER_IMAGE_FILE"]
    
    Build --> StartContainer["_start_kernel()"]
    Skip --> StartContainer
    
    StartContainer --> LaunchKernel["Launch Jupyter kernel<br/>in container"]
```

**Sources:** [qwen_agent/tools/code_interpreter.py:94-103](), [qwen_agent/tools/code_interpreter.py:172-201](), [qwen_agent/tools/code_interpreter.py:413-443]()

### Container Lifecycle

Each `CodeInterpreter` instance is identified by a unique `instance_id` (UUID). The kernel identifier combines instance ID and process ID:

```python
kernel_id = f'{self.instance_id}_{os.getpid()}'
```

Global registries track active resources:

| Registry | Type | Contents | Cleanup Trigger |
|----------|------|----------|-----------------|
| `_KERNEL_CLIENTS` | `dict` | `{kernel_id: BlockingKernelClient}` | `__del__`, `atexit`, signal handlers |
| `_DOCKER_CONTAINERS` | `dict` | `{kernel_id: container_id}` | Same as above |

**Sources:** [qwen_agent/tools/code_interpreter.py:51-78](), [qwen_agent/tools/code_interpreter.py:126-138](), [qwen_agent/tools/code_interpreter.py:157-170]()

## Connection File Architecture

The Code Interpreter uses separate connection files for host and container to handle network binding differences:

```mermaid
graph LR
    subgraph "Host Configuration"
        HostFile["host_connection_file<br/>{<br/>  'ip': '127.0.0.1',<br/>  'shell_port': port1,<br/>  'iopub_port': port2,<br/>  'stdin_port': port3,<br/>  'hb_port': port4,<br/>  'control_port': port5,<br/>  'key': uuid,<br/>  'transport': 'tcp'<br/>}"]
    end
    
    subgraph "Container Configuration"
        ContainerFile["container_connection_file<br/>{<br/>  'ip': '0.0.0.0',<br/>  'shell_port': port1,<br/>  ...<br/>  (same ports)<br/>}"]
    end
    
    subgraph "Port Allocation"
        FreePorts["_get_free_ports(5)<br/>Dynamically allocated"]
    end
    
    FreePorts -->|"Assigns"| HostFile
    FreePorts -->|"Assigns"| ContainerFile
    
    HostFile -.->|"Client connects via<br/>127.0.0.1:ports"| KC[BlockingKernelClient]
    ContainerFile -.->|"Kernel binds to<br/>0.0.0.0:ports"| Kernel[IPython Kernel]
    
    KC <-->|"ZMQ Messages<br/>via Docker port mapping"| Kernel
```

The `_get_free_ports()` method allocates five TCP ports using socket binding to ensure availability before container launch.

**Sources:** [qwen_agent/tools/code_interpreter.py:203-213](), [qwen_agent/tools/code_interpreter.py:235-254]()

## Kernel Startup Sequence

```mermaid
sequenceDiagram
    participant CI as CodeInterpreter
    participant Docker as Docker Daemon
    participant Container as Container
    participant Kernel as IPython Kernel
    participant KC as BlockingKernelClient
    
    CI->>CI: Generate kernel_id
    CI->>CI: _get_free_ports(5)
    CI->>CI: Create host_connection_file
    CI->>CI: Create container_connection_file
    CI->>CI: Write launch_kernel script
    CI->>CI: Copy AlibabaPuHuiTi font to work_dir
    
    CI->>Docker: docker run -d<br/>-v work_dir:container_work_dir<br/>-p ports...<br/>code-interpreter:latest<br/>python launch_kernel.py<br/>--IPKernelApp.connection_file=...
    
    Docker->>Container: Start container
    Container->>Kernel: Launch IPython kernel
    Kernel->>Kernel: Bind to 0.0.0.0:ports<br/>using container_connection_file
    
    CI->>CI: Poll docker ps for 30s
    
    CI->>KC: BlockingKernelClient(connection_file=host_connection_file)
    KC->>KC: load_connection_file()
    KC->>KC: start_channels()
    
    loop Retry up to 3 times
        KC->>Kernel: wait_for_ready(timeout=10)
        Kernel-->>KC: Ready signal
    end
    
    CI->>KC: Execute initialization code<br/>from INIT_CODE_FILE
    KC->>Kernel: Execute code
    Kernel-->>KC: Result
    KC-->>CI: Execution complete
    
    CI->>CI: Store in _KERNEL_CLIENTS[kernel_id]
    CI->>CI: Store container_id in _DOCKER_CONTAINERS[kernel_id]
```

**Sources:** [qwen_agent/tools/code_interpreter.py:215-340]()

### Initialization Code

After kernel startup, initialization code from [qwen_agent/tools/resource/code_interpreter_init_kernel.py:1-end]() is executed. This includes:

- Font configuration for Chinese character support in matplotlib
- `_M6CountdownTimer` class for timeout management
- `%xmode Minimal` magic command for concise tracebacks

**Sources:** [qwen_agent/tools/code_interpreter.py:131-136]()

## Code Execution Pipeline

```mermaid
flowchart TD
    Call["call(params, files, timeout)"] --> CopyFiles["Copy remote files to work_dir<br/>(inherited from BaseToolWithFileAccess)"]
    
    CopyFiles --> ParseCode["Extract code from params<br/>json5.loads() or extract_code()"]
    
    ParseCode --> EmptyCheck{"code.strip()?"}
    EmptyCheck -->|Empty| Return["return ''"]
    
    EmptyCheck -->|Not empty| GetKernel{"kernel_id in<br/>_KERNEL_CLIENTS?"}
    
    GetKernel -->|Yes| UseKernel["Use existing kernel"]
    GetKernel -->|No| StartKernel["_start_kernel()<br/>Initialize Docker + Jupyter"]
    
    StartKernel --> UseKernel
    
    UseKernel --> Timeout{"timeout specified?"}
    Timeout -->|Yes| PrependTimer["Prepend:<br/>_M6CountdownTimer.start(timeout)"]
    Timeout -->|No| FixCode["Fix code:<br/>Add font config after sns.set_theme()"]
    
    PrependTimer --> FixCode
    
    FixCode --> Append["Append: '\\n\\n'<br/>(prevent notebook execution issues)"]
    
    Append --> Execute["_execute_code(kc, fixed_code)"]
    
    Execute --> Loop["Loop: kc.get_iopub_msg()"]
    
    Loop --> MsgType{msg_type?}
    
    MsgType -->|status: idle| Done["Break loop"]
    MsgType -->|execute_result| Text["Extract text/plain<br/>Check for image/png"]
    MsgType -->|display_data| Display["Check for image/png<br/>or text/plain"]
    MsgType -->|stream| Stream["Extract stdout/stderr text"]
    MsgType -->|error| Error["Format traceback<br/>Check for M6_CODE_INTERPRETER_TIMEOUT"]
    MsgType -->|queue.Empty| TimeoutMsg["Return timeout message"]
    
    Text --> ServeImage{"image/png?"}
    ServeImage -->|Yes| SaveImage["_serve_image(image_b64)<br/>Save PNG to work_dir<br/>Return markdown ![fig-NNN](url)"]
    ServeImage -->|No| AppendText["Append to result<br/>msg_type:\\n\\n```\\ntext\\n```"]
    
    Display --> ServeImage
    Stream --> AppendText
    Error --> AppendText
    TimeoutMsg --> AppendText
    SaveImage --> AppendText
    
    AppendText --> Loop
    
    Done --> CancelTimer{"timeout used?"}
    CancelTimer -->|Yes| Cancel["_execute_code(kc, '_M6CountdownTimer.cancel()')"]
    CancelTimer -->|No| FinalResult["Return result or 'Finished execution.'"]
    
    Cancel --> FinalResult
```

**Sources:** [qwen_agent/tools/code_interpreter.py:114-155](), [qwen_agent/tools/code_interpreter.py:342-394]()

## Message Processing

The `_execute_code()` method processes Jupyter kernel messages from the `iopub` channel:

| Message Type | Content | Processing |
|-------------|---------|------------|
| `status` | `execution_state: 'idle'` | Signals completion, breaks loop |
| `execute_result` | `data: {text/plain, image/png}` | Extracts text and images |
| `display_data` | `data: {text/plain, image/png}` | Extracts display outputs (plots) |
| `stream` | `name: stdout/stderr, text: ...` | Captures print statements and warnings |
| `error` | `traceback: [...]` | Formats error with ANSI escape removal |
| `queue.Empty` | (timeout exception) | Returns timeout message |

**Sources:** [qwen_agent/tools/code_interpreter.py:342-394]()

### ANSI Escape Sequence Handling

Error tracebacks contain ANSI color codes that are stripped using regex:

```python
def _escape_ansi(line: str) -> str:
    ansi_escape = re.compile(r'(?:\x1B[@-_]|[\x80-\x9F])[0-?]*[ -/]*[@-~]')
    return ansi_escape.sub('', line)
```

**Sources:** [qwen_agent/tools/code_interpreter.py:457-459]()

## Image Serving

Images generated by matplotlib or other visualization libraries are handled through a multi-step process:

```mermaid
flowchart LR
    Kernel["Kernel generates<br/>image/png in<br/>execute_result or<br/>display_data"] --> Base64["Image encoded as<br/>base64 string"]
    
    Base64 --> Serve["_serve_image(image_base64)"]
    
    Serve --> Decode["base64.b64decode()"]
    Decode --> PIL["PIL.Image.open(BytesIO)"]
    PIL --> Save["Save to work_dir/<br/>{uuid}.png"]
    
    Save --> URL{"M6_CODE_INTERPRETER_STATIC_URL<br/>set?"}
    
    URL -->|Yes| Remote["Return:<br/>{static_url}/{image_file}"]
    URL -->|No| Local["Return:<br/>local_image_file path"]
    
    Remote --> Markdown["Format as:<br/>![fig-NNN](url)"]
    Local --> Markdown
```

The `M6_CODE_INTERPRETER_STATIC_URL` environment variable is set by the server launcher to enable HTTP serving of generated images through the FastAPI database server.

**Sources:** [qwen_agent/tools/code_interpreter.py:396-410](), [run_server.py:108-122]()

## Timeout Mechanism

Code execution timeouts are implemented using a custom timer class injected during kernel initialization:

1. **Timer Setup**: [qwen_agent/tools/resource/code_interpreter_init_kernel.py:1-end]() defines `_M6CountdownTimer` class
2. **Timer Injection**: If `timeout` parameter is provided, code is prepended with `_M6CountdownTimer.start(timeout)`
3. **Timeout Detection**: Timer raises `M6_CODE_INTERPRETER_TIMEOUT` exception on expiry
4. **Error Handling**: Exception is caught in message processing and returns user-friendly timeout message
5. **Cleanup**: Timer is explicitly cancelled after execution completes

**Sources:** [qwen_agent/tools/code_interpreter.py:140-154]()

## Lifecycle Management and Cleanup

### Shutdown Mechanisms

Multiple shutdown paths ensure proper resource cleanup:

```mermaid
graph TD
    subgraph "Shutdown Triggers"
        Del["__del__()<br/>Garbage collection"]
        Exit["atexit.register()"]
        SIGTERM["SIGTERM handler"]
        SIGINT["SIGINT handler"]
    end
    
    subgraph "Cleanup Actions"
        ShutdownKernels["Iterate _KERNEL_CLIENTS:<br/>kc.shutdown()"]
        ClearKernels["del _KERNEL_CLIENTS[k]"]
        
        StopContainers["Iterate _DOCKER_CONTAINERS:<br/>docker stop container_id"]
        RemoveContainers["docker rm container_id"]
        ClearContainers["del _DOCKER_CONTAINERS[k]"]
    end
    
    Del --> ShutdownKernels
    Exit --> ShutdownKernels
    SIGTERM --> ShutdownKernels
    SIGINT --> ShutdownKernels
    
    ShutdownKernels --> ClearKernels
    ClearKernels --> StopContainers
    StopContainers --> RemoveContainers
    RemoveContainers --> ClearContainers
```

**Sources:** [qwen_agent/tools/code_interpreter.py:55-77](), [qwen_agent/tools/code_interpreter.py:157-170]()

### Signal Handler Registration

Signal handlers are registered only when running in the main thread to avoid `RuntimeError` in frameworks like Streamlit:

```python
if threading.current_thread() is threading.main_thread():
    atexit.register(_kill_kernels_and_containers)
    append_signal_handler(signal.SIGTERM, _kill_kernels_and_containers)
    append_signal_handler(signal.SIGINT, _kill_kernels_and_containers)
```

**Sources:** [qwen_agent/tools/code_interpreter.py:74-77]()

## Configuration and Environment Variables

### Environment Variables

| Variable | Purpose | Default | Set By |
|----------|---------|---------|--------|
| `M6_CODE_INTERPRETER_WORK_DIR` | Override default work directory | `{DEFAULT_WORKSPACE}/tools/code_interpreter` | User or server launcher |
| `M6_CODE_INTERPRETER_STATIC_URL` | Base URL for serving generated images | `''` (local paths) | Server launcher |

**Sources:** [qwen_agent/tools/code_interpreter.py:96-97](), [qwen_agent/tools/code_interpreter.py:407-410](), [run_server.py:108-122]()

### Configuration Dictionary

The `cfg` parameter passed to `__init__()` supports:

| Key | Type | Purpose |
|-----|------|---------|
| `work_dir` | `str` | Override work directory location |
| `args_format` | `str` | Custom instruction for code formatting (auto-detected based on Chinese characters) |

**Sources:** [qwen_agent/tools/code_interpreter.py:94-97](), [qwen_agent/tools/code_interpreter.py:105-112]()

### Resource Files

| File | Path Constant | Purpose |
|------|---------------|---------|
| Kernel init script | `INIT_CODE_FILE` | Python code executed on kernel startup |
| Font file | `ALIB_FONT_FILE` | AlibabaPuHuiTi-3-45-Light.ttf for Chinese text in charts |
| Dockerfile | `DOCKER_IMAGE_FILE` | Docker image definition |

**Sources:** [qwen_agent/tools/code_interpreter.py:47-49]()

## Dependency Validation

Two validation functions ensure required components are available:

### Docker Availability Check

```python
def _check_docker_availability():
    # Verifies:
    # 1. Docker CLI is installed (docker --version)
    # 2. Docker daemon is running (docker info)
```

**Sources:** [qwen_agent/tools/code_interpreter.py:413-443]()

### Host Dependencies Check

```python
def _check_host_deps():
    # Verifies imports:
    # - jupyter_client.BlockingKernelClient
    # - PIL.Image
    # Raises ImportError with pip install instructions if missing
```

**Sources:** [qwen_agent/tools/code_interpreter.py:446-454]()

## Event Loop Policy

To support Jupyter client usage in non-main threads, the Code Interpreter uses `AnyThreadEventLoopPolicy`:

```python
asyncio.set_event_loop_policy(AnyThreadEventLoopPolicy())
```

This policy automatically creates asyncio event loops when `asyncio.get_event_loop()` is called from worker threads, avoiding `RuntimeError: There is no current event loop in thread`.

**Sources:** [qwen_agent/tools/code_interpreter.py:316](), [qwen_agent/tools/code_interpreter.py:462-493]()

## Integration with Agent System

The Code Interpreter integrates with the agent framework through the tool calling mechanism:

```mermaid
flowchart LR
    Agent["FnCallAgent"] -->|"Detects function call"| Registry["TOOL_REGISTRY['code_interpreter']"]
    
    Registry -->|"Instantiate"| CI["CodeInterpreter(cfg)"]
    
    CI -->|"call(params={'code': '...'}, files=[...])"| Execute["Execute in Docker"]
    
    Execute -->|"Returns markdown string<br/>with text and image links"| Agent
    
    Agent -->|"Wraps in FUNCTION message"| LLM["Send back to LLM"]
```

Files from agent messages are automatically copied to `work_dir` by the `BaseToolWithFileAccess.call()` method before code execution, making them accessible to the Python code.

**Sources:** [qwen_agent/tools/base.py:205-216](), [qwen_agent/tools/code_interpreter.py:114-115]()

---

# Page: Document Processing & RAG Tools

# Document Processing & RAG Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/tools/amap_weather.py](qwen_agent/tools/amap_weather.py)
- [qwen_agent/tools/doc_parser.py](qwen_agent/tools/doc_parser.py)
- [qwen_agent/tools/retrieval.py](qwen_agent/tools/retrieval.py)
- [qwen_agent/tools/simple_doc_parser.py](qwen_agent/tools/simple_doc_parser.py)

</details>



## Purpose and Scope

This document covers the document processing and Retrieval-Augmented Generation (RAG) tools in Qwen-Agent, which enable parsing files, chunking content, and performing semantic search. These tools form the foundation of the RAG pipeline used by the Assistant agent and Memory agent.

The three core tools documented here are:
- **SimpleDocParser**: Extracts content from various file formats (PDF, DOCX, HTML, etc.)
- **DocParser**: Chunks extracted documents into token-sized pieces with metadata
- **Retrieval**: Performs hybrid search across chunked documents

For information about how these tools are used in agent workflows, see [Assistant & RAG System](#2.3). For the general tool registration framework, see [Tool Framework & Registry](#4.1). For the caching infrastructure used by these tools, see the Storage tool section below.

**Sources**: [qwen_agent/tools/simple_doc_parser.py:1-488](), [qwen_agent/tools/doc_parser.py:1-310](), [qwen_agent/tools/retrieval.py:1-108](), [qwen_agent/memory/memory.py:1-155]()

---

## RAG Pipeline Architecture

The RAG pipeline follows a multi-stage architecture from raw files to retrieved content. The diagram below shows the complete flow:

```mermaid
flowchart TB
    Input["User Files<br/>(PDF, DOCX, HTML, etc.)"]
    
    subgraph "Stage 1: File Parsing"
        SimpleDocParser["SimpleDocParser<br/>@register_tool('simple_doc_parser')"]
        
        subgraph "Format-Specific Parsers"
            ParsePDF["parse_pdf()"]
            ParseWord["parse_word()"]
            ParseHTML["parse_html_bs()"]
            ParseExcel["parse_excel()"]
            ParseOthers["parse_ppt()<br/>parse_txt()<br/>parse_csv()<br/>parse_tsv()"]
        end
        
        StructuredDoc["Structured Document<br/>[{'page_num': 1, 'content': [...]}]"]
    end
    
    subgraph "Stage 2: Document Chunking"
        DocParser["DocParser<br/>@register_tool('doc_parser')"]
        ChunkAlgo["split_doc_to_chunk()"]
        ChunkedDoc["Record Object<br/>{url, title, raw: [Chunk]}"]
    end
    
    subgraph "Stage 3: Search & Retrieval"
        Retrieval["Retrieval<br/>@register_tool('retrieval')"]
        
        subgraph "Search Strategies"
            KeywordSearch["keyword_search"]
            FrontPageSearch["front_page_search"]
            HybridSearch["HybridSearch<br/>(combines multiple)"]
        end
        
        Results["Retrieved Chunks<br/>(ranked by relevance)"]
    end
    
    subgraph "Caching Layer"
        Storage["Storage Tool<br/>diskcache backend"]
        CacheOri["cached_name_ori<br/>(parsed doc)"]
        CacheChunk["cached_name_chunking<br/>(chunked doc)"]
    end
    
    Input --> SimpleDocParser
    SimpleDocParser --> ParsePDF
    SimpleDocParser --> ParseWord
    SimpleDocParser --> ParseHTML
    SimpleDocParser --> ParseExcel
    SimpleDocParser --> ParseOthers
    
    ParsePDF --> StructuredDoc
    ParseWord --> StructuredDoc
    ParseHTML --> StructuredDoc
    ParseExcel --> StructuredDoc
    ParseOthers --> StructuredDoc
    
    StructuredDoc --> DocParser
    DocParser --> ChunkAlgo
    ChunkAlgo --> ChunkedDoc
    
    ChunkedDoc --> Retrieval
    Retrieval --> KeywordSearch
    Retrieval --> FrontPageSearch
    Retrieval --> HybridSearch
    
    KeywordSearch --> Results
    FrontPageSearch --> Results
    HybridSearch --> Results
    
    SimpleDocParser -.->|cache reads/writes| CacheOri
    DocParser -.->|cache reads/writes| CacheChunk
    CacheOri --> Storage
    CacheChunk --> Storage
    
    style SimpleDocParser fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DocParser fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Retrieval fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Storage fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Pipeline Stages**:

1. **File Parsing**: `SimpleDocParser` extracts text, tables, and structure from various file formats, producing a structured document representation
2. **Document Chunking**: `DocParser` splits the structured document into token-sized chunks with overlap and metadata
3. **Search & Retrieval**: `Retrieval` performs keyword or hybrid search across chunks to find relevant content for a query

**Caching**: Both parsing and chunking results are cached using the `Storage` tool to avoid redundant computation. Cache keys are derived from file URLs and chunking parameters using SHA-256 hashing.

**Sources**: [qwen_agent/tools/simple_doc_parser.py:381-487](), [qwen_agent/tools/doc_parser.py:56-150](), [qwen_agent/tools/retrieval.py:41-108](), [qwen_agent/tools/storage.py:27-121]()

---

## SimpleDocParser: File Format Parsing

The `SimpleDocParser` tool extracts content from diverse file formats and returns either plain text or structured document representations.

### Supported File Types

| File Type | Extensions | Parser Function | Features |
|-----------|-----------|-----------------|----------|
| PDF | `.pdf` | `parse_pdf()` | Tables, text with font info, page numbers |
| Word | `.docx` | `parse_word()` | Paragraphs, tables |
| PowerPoint | `.pptx` | `parse_ppt()` | Slides, shapes, tables, page numbers |
| HTML | `.html` | `parse_html_bs()` | Text extraction via BeautifulSoup, title |
| Excel | `.xlsx`, `.xls` | `parse_excel()` | Sheets as markdown tables |
| CSV | `.csv` | `parse_csv()` | Converted to markdown table |
| TSV | `.tsv` | `parse_tsv()` | Converted to markdown table |
| Plain Text | `.txt` | `parse_txt()` | Raw text split by paragraphs |

**Sources**: [qwen_agent/tools/simple_doc_parser.py:368-369]()

### Tool Interface

```python
@register_tool('simple_doc_parser')
class SimpleDocParser(BaseTool):
    description = "提取出一个文档的内容，支持类型包括：pdf / docx / pptx / txt / html / csv / tsv / xlsx / xls"
    parameters = {
        'type': 'object',
        'properties': {
            'url': {
                'description': '待提取的文件的路径，可以是一个本地路径或可下载的http(s)链接',
                'type': 'string',
            }
        },
        'required': ['url'],
    }
```

**Configuration Options**:
- `path`: Storage directory for cached parsed documents (default: `DEFAULT_WORKSPACE/tools/simple_doc_parser`)
- `extract_image`: Enable image extraction (currently not supported, raises `ValueError`)
- `structured_doc`: Return structured format (`True`) or plain text (`False`, default)

**Sources**: [qwen_agent/tools/simple_doc_parser.py:381-400]()

### Structured Document Format

When `structured_doc=True`, the parser returns a list of pages:

```json
[
  {
    "page_num": 1,
    "content": [
      {"text": "This is a paragraph", "token": 5},
      {"table": "| Col1 | Col2 |\n|------|------|\n| A | B |", "token": 8},
      {"text": "Another paragraph", "font-size": 12, "token": 3}
    ],
    "title": "Optional document title (HTML only)"
  },
  {
    "page_num": 2,
    "content": [...]
  }
]
```

**Key Fields**:
- `page_num`: Page identifier (always `1` for formats without fixed pages like DOCX, TXT)
- `content`: Array of content items, each with either `text` or `table` key
- `token`: Token count computed via `count_tokens()` for each content item
- `font-size`: Font size in points (PDF only), used for merging paragraphs

**Sources**: [qwen_agent/tools/simple_doc_parser.py:371-379](), [qwen_agent/tools/simple_doc_parser.py:475-479]()

### PDF Parsing Deep Dive

PDF parsing uses `pdfminer` and `pdfplumber` libraries for robust extraction:

```mermaid
flowchart LR
    PDFFile["PDF File"]
    
    subgraph "pdfminer Pipeline"
        ExtractPages["extract_pages()"]
        Elements["Layout Elements"]
        
        subgraph "Element Types"
            LTRect["LTRect<br/>(table markers)"]
            LTText["LTTextContainer<br/>(text blocks)"]
            LTImg["LTImage<br/>(images, if enabled)"]
        end
    end
    
    subgraph "pdfplumber Pipeline"
        ExtractTables["extract_tables()"]
        TableContent["Table Data"]
    end
    
    subgraph "Post-Processing"
        FontAnalysis["get_font()<br/>(font detection)"]
        Merge["postprocess_page_content()<br/>(merge paragraphs)"]
        Clean["clean_paragraph()<br/>(rm_cid, rm_hexadecimal)"]
    end
    
    StructuredPage["Structured Page"]
    
    PDFFile --> ExtractPages
    ExtractPages --> Elements
    Elements --> LTRect
    Elements --> LTText
    Elements --> LTImg
    
    PDFFile --> ExtractTables
    ExtractTables --> TableContent
    
    LTRect -.->|triggers table lookup| TableContent
    LTText --> FontAnalysis
    FontAnalysis --> Merge
    TableContent --> Merge
    Merge --> Clean
    Clean --> StructuredPage
```

**PDF-Specific Features**:

1. **Table Detection**: `LTRect` elements trigger table extraction via `pdfplumber`. Tables are converted to markdown format using `table_converter()` [qwen_agent/tools/simple_doc_parser.py:355-365]()

2. **Font Analysis**: The `get_font()` function identifies the most common font in each text block, which helps merge paragraphs with similar styling [qwen_agent/tools/simple_doc_parser.py:330-346]()

3. **Paragraph Merging**: Text blocks with similar font sizes (within 2 points) and single-line height are merged into paragraphs [qwen_agent/tools/simple_doc_parser.py:310-327]()

4. **Deduplication**: The `postprocess_page_content()` function removes text that overlaps with detected tables to avoid duplicate content [qwen_agent/tools/simple_doc_parser.py:292-308]()

**Sources**: [qwen_agent/tools/simple_doc_parser.py:240-289](), [qwen_agent/tools/simple_doc_parser.py:292-327](), [qwen_agent/tools/simple_doc_parser.py:349-365]()

### Caching Mechanism

The parser implements aggressive caching to avoid re-parsing expensive operations:

```python
cached_name_ori = f'{hash_sha256(path)}_ori'
try:
    parsed_file = self.db.get(cached_name_ori)
    parsed_file = json.loads(parsed_file)
    logger.info(f'Read parsed {path} from cache.')
except KeyNotExistsError:
    # Parse the file...
    self.db.put(cached_name_ori, json.dumps(parsed_file, ensure_ascii=False, indent=2))
```

The cache key is the SHA-256 hash of the file URL plus `_ori` suffix. The `Storage` tool (see below) provides the `db.get()` and `db.put()` interface.

**Sources**: [qwen_agent/tools/simple_doc_parser.py:425-482]()

---

## DocParser: Document Chunking

The `DocParser` tool splits structured documents into token-sized chunks with metadata and overlap for context preservation.

### Chunk and Record Data Models

```mermaid
classDiagram
    class Chunk {
        +str content
        +dict metadata
        +int token
        +to_dict() dict
    }
    
    class Record {
        +str url
        +List~Chunk~ raw
        +str title
        +to_dict() dict
    }
    
    class Metadata {
        +str source
        +str title
        +int chunk_id
    }
    
    Record *-- Chunk : contains
    Chunk *-- Metadata : has
    
    note for Chunk "Base unit of chunked document.\nContent is plain text from\nmultiple paragraphs/tables."
    
    note for Record "Complete document representation.\nContains all chunks with\nURL and title metadata."
    
    note for Metadata "Tracking information:\n- source: original file URL\n- title: document title\n- chunk_id: sequential ID"
```

**Sources**: [qwen_agent/tools/doc_parser.py:32-54]()

### Tool Interface and Configuration

```python
@register_tool('doc_parser')
class DocParser(BaseTool):
    description = '对一个文件进行内容提取和分块、返回分块后的文件内容'
    parameters = {
        'type': 'object',
        'properties': {
            'url': {
                'description': '待解析的文件的路径，可以是一个本地路径或可下载的http(s)链接',
                'type': 'string',
            }
        },
        'required': ['url'],
    }
```

**Configuration Parameters**:
- `max_ref_token`: Maximum tokens for retrieval (default: `DEFAULT_MAX_REF_TOKEN` = 4000). Documents smaller than this are returned as a single chunk
- `parser_page_size`: Target size for each chunk in tokens (default: `DEFAULT_PARSER_PAGE_SIZE` = 500)
- `path`: Storage directory for cached chunks (default: `DEFAULT_WORKSPACE/tools/doc_parser`)

**Sources**: [qwen_agent/tools/doc_parser.py:56-78](), [qwen_agent/settings.py]()

### Chunking Algorithm

The `split_doc_to_chunk()` method implements a sophisticated chunking algorithm with the following principles:

#### Chunking Algorithm Flow

```mermaid
flowchart TD
    Start["Start: Structured Doc<br/>[{page_num, content: [paras]}]"]
    
    InitChunk["Initialize:<br/>chunk = []<br/>available_token = parser_page_size"]
    
    GetPage["Get Next Page"]
    PageMarker["Add '[page: N]' marker"]
    
    GetPara["Get Next Paragraph"]
    
    CheckToken{"Token <= available_token?"}
    
    AddPara["Add paragraph to chunk<br/>available_token -= token"]
    
    HasPara{"Has paragraph<br/>in chunk?"}
    
    SaveChunk["Save chunk as Chunk object<br/>with metadata"]
    
    GetOverlap["_get_last_part():<br/>Extract 150 chars from last page"]
    
    NewChunk["Create new chunk with overlap"]
    
    SplitPara["Split paragraph by sentences<br/>re.split(r'\. |。', txt)"]
    
    TokenizeSent["Tokenize long sentences:<br/>tokenizer.tokenize()"]
    
    ProcessSent["Add sentences to chunk<br/>until available_token exhausted"]
    
    MorePara{"More paragraphs<br/>in page?"}
    
    MorePages{"More pages?"}
    
    FinalSave["Save final chunk if has_para"]
    
    End["Return: List[Chunk]"]
    
    Start --> InitChunk
    InitChunk --> GetPage
    GetPage --> PageMarker
    PageMarker --> GetPara
    GetPara --> CheckToken
    
    CheckToken -->|Yes| AddPara
    CheckToken -->|No| HasPara
    
    AddPara --> MorePara
    
    HasPara -->|Yes| SaveChunk
    HasPara -->|No| SplitPara
    
    SaveChunk --> GetOverlap
    GetOverlap --> NewChunk
    NewChunk --> GetPara
    
    SplitPara --> TokenizeSent
    TokenizeSent --> ProcessSent
    ProcessSent --> SaveChunk
    
    MorePara -->|Yes| GetPara
    MorePara -->|No| MorePages
    
    MorePages -->|Yes| GetPage
    MorePages -->|No| FinalSave
    
    FinalSave --> End
    
    style SaveChunk fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GetOverlap fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SplitPara fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Algorithm Features**:

1. **Page Markers**: Each chunk starts with `[page: N]` to preserve page context [qwen_agent/tools/doc_parser.py:163-169]()

2. **Token Budgeting**: Tracks `available_token` counter, adding paragraphs until budget is exhausted [qwen_agent/tools/doc_parser.py:173-178]()

3. **Overlap Strategy**: When creating a new chunk, the `_get_last_part()` method extracts up to 150 characters from the previous chunk's last page to preserve context [qwen_agent/tools/doc_parser.py:275-309]()

4. **Sentence Splitting**: Oversized paragraphs are split by sentences using regex `r'\. |。'`, and sentences exceeding `available_token` are further tokenized [qwen_agent/tools/doc_parser.py:206-220]()

5. **Tokenization**: Uses `tokenizer.tokenize()` and `tokenizer.convert_tokens_to_string()` for precise token-level splitting [qwen_agent/tools/doc_parser.py:216-220]()

**Sources**: [qwen_agent/tools/doc_parser.py:152-273]()

### Overlap Mechanism

The overlap mechanism ensures context continuity between chunks:

```python
def _get_last_part(self, chunk: list) -> str:
    overlap = ''
    need_page = chunk[-1][1]  # Only need this page to prepend
    available_len = 150
    for i in range(len(chunk) - 1, -1, -1):
        # Extract up to 150 characters from the last page
        # Prioritize complete sentences
```

**Overlap Strategy**:
- Maximum overlap: 150 characters
- Only extracts from the last page in the previous chunk
- Prioritizes complete sentences over partial text
- Sentence splitting uses the same regex as paragraph splitting (`r'\. |。'`)

**Sources**: [qwen_agent/tools/doc_parser.py:275-309]()

### Caching Strategy

`DocParser` implements a two-level caching strategy:

```python
cached_name_chunking = f'{hash_sha256(url)}_{str(parser_page_size)}'
try:
    record = self.db.get(cached_name_chunking)
    return json.loads(record)
except KeyNotExistsError:
    # Chunk the document...
    
    if total_token <= max_ref_token:
        cached_name_chunking = f'{hash_sha256(url)}_without_chunking'
```

**Cache Keys**:
1. `{hash}_without_chunking`: For documents smaller than `max_ref_token` (returned as single chunk)
2. `{hash}_{parser_page_size}`: For chunked documents (cache key includes chunk size to support different chunk sizes)

**Sources**: [qwen_agent/tools/doc_parser.py:106-149]()

---

## Retrieval: Hybrid Search

The `Retrieval` tool orchestrates document parsing and search to implement the complete RAG pipeline.

### Tool Interface

```python
@register_tool('retrieval')
class Retrieval(BaseTool):
    description = "从给定文件列表中检索出和问题相关的内容，支持文件类型包括：pdf / docx / pptx / txt / html / csv / tsv / xlsx / xls"
    parameters = {
        'type': 'object',
        'properties': {
            'query': {
                'description': '在这里列出关键词，用逗号分隔，目的是方便在文档中匹配到相关的内容，由于文档可能多语言，关键词最好中英文都有。',
                'type': 'string',
            },
            'files': {
                'description': '待解析的文件路径列表，支持本地文件路径或可下载的http(s)链接。',
                'type': 'array',
                'items': {'type': 'string'}
            },
        },
        'required': ['query', 'files'],
    }
```

**Sources**: [qwen_agent/tools/retrieval.py:41-64]()

### RAG Dependencies

The `Retrieval` tool requires additional dependencies that are checked at runtime:

```python
def _check_deps_for_rag():
    try:
        import charset_normalizer  # Text encoding detection
        import jieba              # Chinese word segmentation
        import pdfminer           # PDF parsing
        import pdfplumber         # Enhanced PDF parsing
        import rank_bm25          # BM25 ranking algorithm
        import snowballstemmer    # Word stemming
        from bs4 import BeautifulSoup
        from docx import Document
        from pptx import Presentation
    except ImportError as e:
        raise ImportError('...install...pip install "qwen-agent[rag]"')
```

These dependencies are installed via `pip install "qwen-agent[rag]"`.

**Sources**: [qwen_agent/tools/retrieval.py:25-38]()

### Search Strategies

The `Retrieval` tool supports multiple search strategies configured via `rag_searchers`:

| Strategy | Class | Description |
|----------|-------|-------------|
| `keyword_search` | Registered tool | BM25-based keyword matching with stemming and Chinese segmentation |
| `front_page_search` | Registered tool | Prioritizes first pages of documents (useful for summaries) |
| Hybrid | `HybridSearch` | Combines multiple search strategies with weighted scoring |

**Configuration**:

```python
def __init__(self, cfg: Optional[Dict] = None):
    self.rag_searchers = self.cfg.get('rag_searchers', DEFAULT_RAG_SEARCHERS)
    if len(self.rag_searchers) == 1:
        self.search = TOOL_REGISTRY[self.rag_searchers[0]](...)
    else:
        self.search = HybridSearch({'rag_searchers': self.rag_searchers})
```

The default setting is `DEFAULT_RAG_SEARCHERS = ['keyword_search', 'front_page_search']`, which uses hybrid search.

**Sources**: [qwen_agent/tools/retrieval.py:66-78](), [qwen_agent/settings.py]()

### Retrieval Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Retrieval
    participant DocParser
    participant SearchTool
    
    User->>Retrieval: call({'query': '...', 'files': [...]})
    
    activate Retrieval
    
    Note over Retrieval: _check_deps_for_rag()
    
    loop For each file
        Retrieval->>DocParser: call({'url': file})
        activate DocParser
        
        alt Cached chunks exist
            DocParser-->>Retrieval: Return cached Record
        else Not cached
            DocParser->>DocParser: SimpleDocParser.call()
            DocParser->>DocParser: split_doc_to_chunk()
            DocParser-->>Retrieval: Return new Record
        end
        
        deactivate DocParser
    end
    
    Note over Retrieval: records = [Record1, Record2, ...]
    
    Retrieval->>SearchTool: call({'query': query}, docs=records)
    activate SearchTool
    
    alt Single search strategy
        SearchTool->>SearchTool: Execute strategy<br/>(e.g., BM25 ranking)
    else Hybrid search
        SearchTool->>SearchTool: Execute all strategies
        SearchTool->>SearchTool: Combine scores
    end
    
    SearchTool-->>Retrieval: Ranked chunks
    deactivate SearchTool
    
    Retrieval-->>User: List of retrieved chunks
    deactivate Retrieval
```

**Pipeline Steps**:

1. **Dependency Check**: Verifies RAG dependencies are installed
2. **Document Parsing**: Calls `DocParser` for each file to get `Record` objects
3. **Search Execution**: Passes all records and query to configured search tool(s)
4. **Ranking**: Search tools rank chunks by relevance and return top results

**Sources**: [qwen_agent/tools/retrieval.py:79-108]()

---

## Storage Tool: Caching Infrastructure

The `Storage` tool provides a key-value persistence layer used by parsers for caching.

### Storage Operations

```mermaid
graph TB
    subgraph "Storage Tool Interface"
        Put["put(key, value)<br/>Save data"]
        Get["get(key)<br/>Retrieve data"]
        Delete["delete(key)<br/>Remove data"]
        Scan["scan(key)<br/>List all KV pairs in folder"]
    end
    
    subgraph "File System"
        Root["storage_root_path<br/>(DEFAULT_WORKSPACE/tools/storage)"]
        
        subgraph "Cached Files"
            File1["key1 (file)"]
            File2["subfolder/key2 (file)"]
            File3["subfolder/key3 (file)"]
        end
    end
    
    Put -->|saves to| File1
    Get -->|reads from| File2
    Delete -->|removes| File3
    Scan -->|traverses| Root
    
    File1 --> Root
    File2 --> Root
    File3 --> Root
    
    style Put fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Get fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Tool Interface**:

```python
@register_tool('storage')
class Storage(BaseTool):
    parameters = {
        'type': 'object',
        'properties': {
            'operate': {
                'description': '数据操作类型，可选项为["put", "get", "delete", "scan"]之一',
                'type': 'string',
            },
            'key': {
                'description': '数据的路径，类似于文件路径，默认根目录为`/`',
                'type': 'string',
                'default': '/'
            },
            'value': {
                'description': '数据的内容，仅存数据时需要',
                'type': 'string',
            },
        },
        'required': ['operate'],
    }
```

**Key Design**: Keys are hierarchical paths (e.g., `/folder/subfolder/key`). Each key maps to a file in the storage directory.

**Sources**: [qwen_agent/tools/storage.py:27-121]()

### Usage by Parsers

Both `SimpleDocParser` and `DocParser` use `Storage` for caching:

```python
# SimpleDocParser initialization
self.db = Storage({'storage_root_path': self.data_root})

# Caching parsed document
cached_name_ori = f'{hash_sha256(path)}_ori'
self.db.put(cached_name_ori, json.dumps(parsed_file, ensure_ascii=False, indent=2))

# Loading from cache
parsed_file = self.db.get(cached_name_ori)
parsed_file = json.loads(parsed_file)
```

**Cache Organization**:
- SimpleDocParser: `DEFAULT_WORKSPACE/tools/simple_doc_parser/{hash}_ori`
- DocParser: `DEFAULT_WORKSPACE/tools/doc_parser/{hash}_{page_size}` or `{hash}_without_chunking`

**Sources**: [qwen_agent/tools/simple_doc_parser.py:401-402](), [qwen_agent/tools/doc_parser.py:76-77]()

---

## Integration with Memory Agent

The `Memory` agent orchestrates document processing tools for RAG workflows. The diagram below shows the integration:

```mermaid
graph TB
    subgraph "Memory Agent"
        MemoryClass["Memory (Agent subclass)"]
        RunMethod["_run(messages)"]
        GetRAGFiles["get_rag_files(messages)"]
        KeyGen["Keyword Generation<br/>(optional)"]
    end
    
    subgraph "RAG Configuration"
        RAGCfg["rag_cfg dict"]
        MaxRefToken["max_ref_token: 4000"]
        PageSize["parser_page_size: 500"]
        Searchers["rag_searchers:<br/>['keyword_search',<br/>'front_page_search']"]
        KeygenStrat["rag_keygen_strategy:<br/>'SplitQueryThenGenKeyword'"]
    end
    
    subgraph "Tool Initialization"
        RetrievalTool["Retrieval Tool"]
        DocParserTool["DocParser Tool"]
    end
    
    subgraph "Keygen Strategies"
        SplitQuery["SplitQueryThenGenKeyword"]
        SimpleKeygen["SimpleKeyGen"]
        NoneStrategy["none"]
    end
    
    subgraph "Workflow"
        ExtractFiles["Extract files from<br/>messages"]
        FilterTypes["Filter supported<br/>file types"]
        CallRetrieval["Call retrieval tool:<br/>query + files"]
        PrependContent["Prepend retrieved<br/>content to prompt"]
    end
    
    MemoryClass --> RAGCfg
    RAGCfg --> MaxRefToken
    RAGCfg --> PageSize
    RAGCfg --> Searchers
    RAGCfg --> KeygenStrat
    
    MaxRefToken --> RetrievalTool
    PageSize --> RetrievalTool
    Searchers --> RetrievalTool
    
    MaxRefToken --> DocParserTool
    PageSize --> DocParserTool
    
    RetrievalTool --> DocParserTool
    
    MemoryClass --> RunMethod
    RunMethod --> GetRAGFiles
    GetRAGFiles --> ExtractFiles
    ExtractFiles --> FilterTypes
    
    RunMethod --> KeyGen
    KeygenStrat --> SplitQuery
    KeygenStrat --> SimpleKeygen
    KeygenStrat --> NoneStrategy
    
    KeyGen --> CallRetrieval
    FilterTypes --> CallRetrieval
    CallRetrieval --> RetrievalTool
    RetrievalTool --> PrependContent
    
    style MemoryClass fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RetrievalTool fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Memory Agent Configuration**:

```python
class Memory(Agent):
    def __init__(self,
                 function_list: Optional[List[Union[str, Dict, BaseTool]]] = None,
                 llm: Optional[Union[Dict, BaseChatModel]] = None,
                 system_message: Optional[str] = DEFAULT_SYSTEM_MESSAGE,
                 files: Optional[List[str]] = None,
                 rag_cfg: Optional[Dict] = None):
        
        self.cfg = rag_cfg or {}
        self.max_ref_token = self.cfg.get('max_ref_token', DEFAULT_MAX_REF_TOKEN)
        self.parser_page_size = self.cfg.get('parser_page_size', DEFAULT_PARSER_PAGE_SIZE)
        self.rag_searchers = self.cfg.get('rag_searchers', DEFAULT_RAG_SEARCHERS)
        self.rag_keygen_strategy = self.cfg.get('rag_keygen_strategy', DEFAULT_RAG_KEYGEN_STRATEGY)
        
        super().__init__(function_list=[
            {'name': 'retrieval', 'max_ref_token': self.max_ref_token, ...},
            {'name': 'doc_parser', 'max_ref_token': self.max_ref_token, ...}
        ] + function_list, llm=llm, system_message=system_message)
```

**Sources**: [qwen_agent/memory/memory.py:38-80]()

### Keyword Generation

When `rag_keygen_strategy` is set (not `'none'`), the Memory agent uses an LLM to generate optimized search keywords:

```python
if query and self.rag_keygen_strategy.lower() != 'none':
    module = import_module('qwen_agent.agents.keygen_strategies')
    cls = getattr(module, self.rag_keygen_strategy)
    keygen = cls(llm=self.llm)
    response = keygen.run([Message(USER, query)], files=rag_files)
    # Parse keyword_dict from response
    query = json.dumps(keyword_dict, ensure_ascii=False)
```

**Supported Strategies**:
- `SplitQueryThenGenKeyword`: Splits complex queries and generates keywords for each part
- `SimpleKeyGen`: Basic keyword extraction
- `none`: Uses the original query

The generated keywords are serialized as JSON and passed to the `Retrieval` tool.

**Sources**: [qwen_agent/memory/memory.py:107-132]()

### File Filtering

The `get_rag_files()` method filters files from messages to only include supported types:

```python
def get_rag_files(self, messages: List[Message]):
    session_files = extract_files_from_messages(messages, include_images=False)
    files = self.system_files + session_files
    rag_files = []
    for file in files:
        f_type = get_file_type(file)
        if f_type in PARSER_SUPPORTED_FILE_TYPES and file not in rag_files:
            rag_files.append(file)
    return rag_files
```

This ensures only parseable files are sent to the `Retrieval` tool.

**Sources**: [qwen_agent/memory/memory.py:146-154]()

---

## Usage in Server Applications

The server applications demonstrate practical usage of document processing tools:

### Workstation Server

The workstation server uses the Memory agent for document QA:

```python
# qwen_server/workstation_server.py
def bot(history, chosen_plug):
    if chosen_plug == DOC_OPTION:  # Document QA mode
        qa_assistant = Assistant(llm=llm_config)
        
        # Collect checked files from browsing history
        content = [{'text': history[-1][0].text}]
        for record in read_meta_data_by_condition(meta_file, time_limit=app_global_para['time'], checked=True):
            content.append({'file': record['url']})
        
        message = [{'role': 'user', 'content': content}]
        response = qa_assistant.run(messages=messages, max_ref_token=server_config.server.max_ref_token)
```

The `Assistant` agent internally uses the `Memory` agent, which calls `Retrieval` to search across the selected files.

**Sources**: [qwen_server/workstation_server.py:283-309]()

### Database Server: File Caching

The database server uses the Memory agent to cache pages from the browser extension:

```python
# qwen_server/database_server.py
def cache_page(**kwargs):
    url = kwargs.get('url', '')
    page_content = kwargs.get('content', '')
    
    if page_content and not get_file_type(url) in ['pdf', 'docx', 'pptx', 'txt']:
        # Save HTML content to local file
        url = os.path.join(server_config.path.download_root, hash_sha256(url), get_basename_from_url(url))
        save_text_to_file(url, page_content)
    
    # Parse and cache using Memory agent
    *_, last = mem.run([{'role': 'user', 'content': [{'file': url}]}])
```

This triggers the full RAG pipeline (parsing → chunking → indexing) for the cached page.

**Sources**: [qwen_server/database_server.py:91-113]()

### Assistant Server: Page-Specific Chat

The assistant server provides a chat interface for the current browser page:

```python
# qwen_server/assistant_server.py
def bot(history):
    page_url = set_url()  # Get current page URL from popup_url.jsonl
    messages = [{'role': 'user', 'content': [{'text': history[-1][0]}, {'file': page_url}]}]
    
    response = assistant.run(messages=messages, max_ref_token=server_config.server.max_ref_token)
```

The `Assistant` agent retrieves relevant content from the specified page file using the RAG pipeline.

**Sources**: [qwen_server/assistant_server.py:87-106]()

---

## Configuration Summary

This table summarizes all configuration parameters for document processing tools:

| Parameter | Location | Default | Description |
|-----------|----------|---------|-------------|
| `max_ref_token` | Memory, DocParser, Retrieval | 4000 | Maximum tokens for retrieved content; docs smaller than this become a single chunk |
| `parser_page_size` | Memory, DocParser | 500 | Target chunk size in tokens |
| `rag_searchers` | Memory, Retrieval | `['keyword_search', 'front_page_search']` | List of search strategies to use |
| `rag_keygen_strategy` | Memory | `'SplitQueryThenGenKeyword'` | Keyword generation strategy; set to `'none'` to disable |
| `extract_image` | SimpleDocParser | `False` | Enable image extraction (not currently supported) |
| `structured_doc` | SimpleDocParser | `False` | Return structured format instead of plain text |
| `storage_root_path` | Storage | `DEFAULT_WORKSPACE/tools/{tool_name}` | Directory for cached data |

**Sources**: [qwen_agent/settings.py](), [qwen_agent/memory/memory.py:38-80](), [qwen_agent/tools/simple_doc_parser.py:395-399](), [qwen_agent/tools/doc_parser.py:70-76](), [qwen_agent/tools/retrieval.py:66-78]()

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/tools/mcp_manager.py](qwen_agent/tools/mcp_manager.py)
- [qwen_agent/tools/resource/code_interpreter_image.dockerfile](qwen_agent/tools/resource/code_interpreter_image.dockerfile)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the Model Context Protocol (MCP) integration in Qwen-Agent, which enables dynamic discovery and execution of tools from external MCP servers. The integration allows agents to access tools provided by MCP-compatible servers through stdio, Server-Sent Events (SSE), or streamable HTTP connections.

For information about the general tool framework and tool registration, see [Tool Framework & Registry](#4.1). For details on other built-in tools, see [Storage & Built-in Tools](#4.5).

**Sources:** [qwen_agent/tools/mcp_manager.py:1-477]()

---

## Overview

The MCP integration provides a bridge between Qwen-Agent's tool system and external MCP servers. It automatically discovers tools and resources from connected servers and registers them as `BaseTool` instances that agents can use. The system supports:

- **Multiple connection types**: stdio (subprocess), SSE (Server-Sent Events), and streamable-http
- **Dynamic tool discovery**: Tools are discovered at runtime from MCP servers
- **Resource support**: MCP resources are exposed as special tools (`list_resources`, `read_resource`)
- **Automatic reconnection**: Sessions are automatically reconnected if they die
- **Process lifecycle management**: Subprocesses are properly cleaned up on exit

**Sources:** [qwen_agent/tools/mcp_manager.py:31-477]()

---

## Architecture

### Singleton Manager Pattern

The MCP integration is built around two primary classes: `MCPManager` (singleton) and `MCPClient` (per-server instance).

```mermaid
graph TB
    subgraph "Qwen-Agent Process"
        MainThread["Main Thread"]
        
        subgraph "MCPManager (Singleton)"
            Instance["MCPManager._instance"]
            EventLoop["asyncio.event_loop<br/>(separate thread)"]
            ClientsDict["self.clients: dict"]
            ProcessList["self.processes: list<br/>(subprocess tracking)"]
        end
        
        subgraph "MCPClient Instances"
            Client1["MCPClient<br/>(server_name_uuid1)"]
            Client2["MCPClient<br/>(server_name_uuid2)"]
            ClientN["MCPClient<br/>(server_name_uuidN)"]
        end
        
        subgraph "Dynamically Created Tools"
            Tool1["ToolClass<br/>(server1-tool_name)"]
            Tool2["ToolClass<br/>(server2-tool_name)"]
            ToolN["ToolClass<br/>(serverN-resource)"]
        end
    end
    
    subgraph "External MCP Servers"
        Server1["MCP Server 1<br/>(stdio/SSE/http)"]
        Server2["MCP Server 2<br/>(stdio/SSE/http)"]
        ServerN["MCP Server N<br/>(stdio/SSE/http)"]
    end
    
    MainThread -->|"initConfig(config)"| Instance
    Instance -->|"manages"| ClientsDict
    Instance -->|"runs in"| EventLoop
    Instance -->|"tracks"| ProcessList
    
    ClientsDict -->|"stores"| Client1
    ClientsDict -->|"stores"| Client2
    ClientsDict -->|"stores"| ClientN
    
    Client1 -->|"creates"| Tool1
    Client2 -->|"creates"| Tool2
    ClientN -->|"creates"| ToolN
    
    Client1 -.->|"connects via<br/>session"| Server1
    Client2 -.->|"connects via<br/>session"| Server2
    ClientN -.->|"connects via<br/>session"| ServerN
    
    Tool1 -->|"call() routes to"| Client1
    Tool2 -->|"call() routes to"| Client2
    ToolN -->|"call() routes to"| ClientN
```

**Diagram: MCPManager Architecture**

The `MCPManager` implements a singleton pattern [qwen_agent/tools/mcp_manager.py:31-37]() to ensure only one manager instance exists across the application. Key architectural features:

| Component | Location | Purpose |
|-----------|----------|---------|
| `MCPManager._instance` | [qwen_agent/tools/mcp_manager.py:32]() | Singleton instance storage |
| `self.loop` | [qwen_agent/tools/mcp_manager.py:49]() | Dedicated asyncio event loop for MCP operations |
| `self.loop_thread` | [qwen_agent/tools/mcp_manager.py:50]() | Daemon thread running the event loop |
| `self.clients` | [qwen_agent/tools/mcp_manager.py:48]() | Dictionary mapping client IDs to `MCPClient` instances |
| `self.processes` | [qwen_agent/tools/mcp_manager.py:54]() | List of subprocess handles for cleanup |

**Sources:** [qwen_agent/tools/mcp_manager.py:31-92]()

---

### Threading Model

The MCP integration runs in a separate daemon thread with its own event loop to handle asynchronous MCP operations without blocking the main thread.

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant Manager as "MCPManager"
    participant LoopThread as "Loop Thread<br/>(daemon)"
    participant EventLoop as "asyncio.event_loop"
    
    Main->>Manager: "__init__()"
    Manager->>EventLoop: "asyncio.new_event_loop()"
    Manager->>LoopThread: "threading.Thread(target=start_loop)"
    LoopThread->>EventLoop: "asyncio.set_event_loop(loop)"
    LoopThread->>EventLoop: "loop.run_forever()"
    
    Note over LoopThread,EventLoop: "Event loop runs continuously<br/>in background thread"
    
    Main->>Manager: "initConfig(config)"
    Manager->>EventLoop: "asyncio.run_coroutine_threadsafe(<br/>init_config_async())"
    EventLoop-->>Manager: "future"
    Manager->>Manager: "future.result()"
    Manager-->>Main: "list of tools"
    
    Main->>Tool: "call(params)"
    Tool->>Manager: "Get client via client_id"
    Tool->>EventLoop: "asyncio.run_coroutine_threadsafe(<br/>client.execute_function())"
    EventLoop-->>Tool: "future"
    Tool->>Tool: "future.result()"
    Tool-->>Main: "result string"
```

**Diagram: Threading Model and Coroutine Execution**

The thread-safe execution pattern:
1. **Initialization**: [qwen_agent/tools/mcp_manager.py:39-51]() creates a new event loop and starts it in a daemon thread
2. **Cross-thread execution**: `asyncio.run_coroutine_threadsafe()` submits coroutines from the main thread to the loop thread [qwen_agent/tools/mcp_manager.py:144](), [qwen_agent/tools/mcp_manager.py:278]()
3. **Synchronous result retrieval**: `future.result()` blocks the calling thread until the coroutine completes [qwen_agent/tools/mcp_manager.py:146](), [qwen_agent/tools/mcp_manager.py:280]()

**Sources:** [qwen_agent/tools/mcp_manager.py:39-92](), [qwen_agent/tools/mcp_manager.py:139-150](), [qwen_agent/tools/mcp_manager.py:273-284]()

---

### Connection Types

MCP servers can be connected via three different transport mechanisms, automatically selected based on the configuration.

```mermaid
flowchart TD
    Start["MCPClient.connection_server()"]
    CheckURL{"'url' in<br/>mcp_server?"}
    CheckType{"mcp_server.get('type')<br/>== 'streamable-http'?"}
    
    StreamableHTTP["streamablehttp_client<br/>(url, headers, sse_read_timeout)"]
    SSE["sse_client<br/>(url, headers, sse_read_timeout)"]
    StdIO["stdio_client<br/>(StdioServerParameters)"]
    
    CreateSession["ClientSession(read_stream, write_stream)"]
    Initialize["session.initialize()"]
    ListTools["session.list_tools()"]
    ListResources["session.list_resources()"]
    
    Start --> CheckURL
    CheckURL -->|Yes| CheckType
    CheckURL -->|No| StdIO
    
    CheckType -->|Yes| StreamableHTTP
    CheckType -->|No| SSE
    
    StreamableHTTP --> CreateSession
    SSE --> CreateSession
    StdIO --> CreateSession
    
    CreateSession --> Initialize
    Initialize --> ListTools
    ListTools --> ListResources
    ListResources --> End["Return tools + resources"]
    
    style StreamableHTTP fill:#f9f9f9
    style SSE fill:#f9f9f9
    style StdIO fill:#f9f9f9
```

**Diagram: Connection Type Selection Flow**

| Connection Type | Trigger | Configuration Example | Use Case |
|-----------------|---------|----------------------|----------|
| **stdio** | `command` field present | `{"command": "npx", "args": ["-y", "@modelcontextprotocol/server-memory"]}` | Local subprocess-based servers |
| **SSE** | `url` field present, `type` not specified or `type == "sse"` | `{"url": "http://server/sse", "headers": {...}}` | Server-Sent Events servers |
| **streamable-http** | `url` field present, `type == "streamable-http"` | `{"type": "streamable-http", "url": "http://server/mcp"}` | HTTP streaming servers |

**Connection Implementation Details:**

- **stdio**: [qwen_agent/tools/mcp_manager.py:366-374]() - Uses `StdioServerParameters` to spawn subprocess with command and args
- **SSE**: [qwen_agent/tools/mcp_manager.py:359-364]() - Connects to SSE endpoint with configurable read timeout (default 300s)
- **streamable-http**: [qwen_agent/tools/mcp_manager.py:340-357]() - Uses streamable HTTP client with session ID management

All connection types support optional environment variables via the `env` field [qwen_agent/tools/mcp_manager.py:135-136]().

**Sources:** [qwen_agent/tools/mcp_manager.py:325-388]()

---

## Configuration

MCP servers are configured via a dictionary with the structure validated by `is_valid_mcp_servers()`.

### Configuration Schema

```python
{
  "mcpServers": {
    "server_name": {
      # stdio configuration
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-memory"],
      
      # OR SSE/HTTP configuration
      "url": "http://localhost:8000/mcp",
      "type": "sse" | "streamable-http",  # optional, defaults to "sse"
      "headers": {"key": "value"},         # optional
      "sse_read_timeout": 300,             # optional, seconds
      
      # Optional for all types
      "env": {"ENV_VAR": "value"}
    }
  }
}
```

### Validation Rules

The configuration is validated by `is_valid_mcp_servers()` [qwen_agent/tools/mcp_manager.py:94-137]():

| Rule | Description |
|------|-------------|
| Top-level structure | Must have `"mcpServers"` key with dict value |
| Server entries | Each server must be a dict |
| `command` mode | If `command` present, must be string; `args` must be list |
| `url` mode | If `url` present, must be string; optional `headers` must be dict |
| `env` field | If present, must be dict |

**Example Configuration:**

```python
config = {
    "mcpServers": {
        "memory": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-memory"]
        },
        "filesystem": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/files"]
        },
        "remote-api": {
            "url": "http://api.example.com/mcp",
            "type": "sse",
            "sse_read_timeout": 600,
            "headers": {"Authorization": "Bearer token"}
        }
    }
}

# Initialize MCP tools
manager = MCPManager()
tools = manager.initConfig(config)  # Returns list of BaseTool instances
```

**Sources:** [qwen_agent/tools/mcp_manager.py:94-150](), [qwen_agent/tools/mcp_manager.py:325-388]()

---

## Tool Discovery and Registration

MCP tools are dynamically discovered from connected servers and registered as `BaseTool` subclasses.

```mermaid
sequenceDiagram
    participant Manager as "MCPManager"
    participant Client as "MCPClient"
    participant Session as "session (MCP)"
    participant Registry as "Dynamic ToolClass"
    
    Manager->>Client: "connection_server(name, config)"
    Client->>Session: "initialize()"
    Client->>Session: "list_tools()"
    Session-->>Client: "tools: [{name, description, inputSchema}]"
    
    Client->>Session: "list_resources()"
    Session-->>Client: "resources: [{uri, name, description}]"
    
    Client-->>Manager: "Return client with tools + resources"
    
    loop "For each tool"
        Manager->>Manager: "Extract inputSchema"
        Manager->>Manager: "Clean parameters<br/>(type, properties, required)"
        Manager->>Registry: "create_tool_class(<br/>register_name=server-tool_name,<br/>client_id=server_uuid,<br/>tool_name, tool_desc, parameters)"
        Registry-->>Manager: "ToolClass instance"
    end
    
    alt "If resources exist"
        Manager->>Registry: "create list_resources tool"
        Registry-->>Manager: "list_resources ToolClass"
        Manager->>Registry: "create read_resource tool"
        Registry-->>Manager: "read_resource ToolClass"
    end
    
    Manager-->>Manager: "Return list of all tools"
```

**Diagram: Tool Discovery and Dynamic Registration Flow**

### Tool Schema Processing

MCP tools provide an `inputSchema` that is converted to OpenAI-compatible format [qwen_agent/tools/mcp_manager.py:181-203]():

1. **Extract schema**: Get `inputSchema` from MCP tool definition [qwen_agent/tools/mcp_manager.py:181]()
2. **Initialize required**: Add empty `required` array if missing [qwen_agent/tools/mcp_manager.py:183-184]()
3. **Validate required fields**: Ensure `type`, `properties`, `required` exist [qwen_agent/tools/mcp_manager.py:187-190]()
4. **Clean schema**: Keep only standard fields [qwen_agent/tools/mcp_manager.py:193-197]()

### Dynamic Tool Class Creation

Each MCP tool is wrapped in a dynamically created `BaseTool` subclass [qwen_agent/tools/mcp_manager.py:265-287]():

```python
class ToolClass(BaseTool):
    name = register_name           # Format: "server_name-tool_name"
    description = tool_desc
    parameters = tool_parameters   # Cleaned OpenAI schema
    client_id = register_client_id # References MCPClient in manager.clients
    
    def call(self, params: Union[str, dict], **kwargs) -> str:
        tool_args = json.loads(params)
        manager = MCPManager()
        client = manager.clients[self.client_id]
        future = asyncio.run_coroutine_threadsafe(
            client.execute_function(tool_name, tool_args), 
            manager.loop
        )
        return future.result()
```

The `call()` method [qwen_agent/tools/mcp_manager.py:273-284]():
- Deserializes parameters from JSON string
- Retrieves the corresponding `MCPClient` via `client_id`
- Executes the tool asynchronously on the manager's event loop
- Returns the result synchronously

**Tool Naming Convention**: Tools are registered with the format `server_name-tool_name` [qwen_agent/tools/mcp_manager.py:198]() to avoid name collisions when multiple servers provide tools with the same name.

**Sources:** [qwen_agent/tools/mcp_manager.py:152-263](), [qwen_agent/tools/mcp_manager.py:265-287]()

---

## Resource Support

MCP servers can expose resources (e.g., files, API responses) which are made available through special tools.

### Resource Tools

If a server provides resources, two additional tools are automatically created [qwen_agent/tools/mcp_manager.py:206-261]():

| Tool Name | Parameters | Description |
|-----------|------------|-------------|
| `{server_name}-list_resources` | None | Lists all available resources from the server |
| `{server_name}-read_resource` | `uri: string` | Reads content from a specific resource URI |

### Resource Templates

The system attempts to retrieve resource templates [qwen_agent/tools/mcp_manager.py:230-238]() to help agents understand valid URI formats:

```python
# Example resource template injection
tool_desc = (
    'Request to access a resource provided by a connected MCP server. '
    'Resources represent data sources that can be used as context, '
    'such as files, API responses, or system information.\n'
    'Resource Templates:\n'
    '{template1}\n'
    '{template2}'
)
```

### Resource Execution

The `execute_function()` method handles resource operations [qwen_agent/tools/mcp_manager.py:422-451]():

**list_resources** [qwen_agent/tools/mcp_manager.py:422-432]():
```python
list_resources = await self.session.list_resources()
if list_resources.resources:
    resources_str = '\n\n'.join(str(resource) for resource in list_resources.resources)
else:
    resources_str = 'No resources found'
return resources_str
```

**read_resource** [qwen_agent/tools/mcp_manager.py:433-451]():
```python
uri = tool_args.get('uri')
read_resource = await self.session.read_resource(uri)
texts = []
for resource in read_resource.contents:
    if isinstance(resource, TextResourceContents):
        texts.append(resource.text)
return '\n\n'.join(texts)
```

**Sources:** [qwen_agent/tools/mcp_manager.py:206-261](), [qwen_agent/tools/mcp_manager.py:422-451]()

---

## Connection Management and Reconnection

The MCP integration includes automatic reconnection logic to handle session failures.

```mermaid
flowchart TD
    Start["execute_function(tool_name, args)"]
    SendPing["session.send_ping()"]
    PingSuccess{"Ping<br/>successful?"}
    
    Execute["session.call_tool(tool_name, args)"]
    Return["Return result"]
    
    CheckClientID{"client_id<br/>is not None?"}
    Reconnect["new_client = MCPClient()<br/>await new_client.connection_server()"]
    UpdateManager["manager.clients[client_id] = new_client"]
    Retry["Retry execute_function() on new client"]
    
    ErrorNoClientID["Return: 'Session reconnect exception:<br/>client_id is None'"]
    ErrorReconnectFailed["Return: 'Session reconnect exception:<br/>{exception}'"]
    
    Start --> SendPing
    SendPing --> PingSuccess
    
    PingSuccess -->|Yes| Execute
    PingSuccess -->|No| CheckClientID
    
    Execute --> Return
    
    CheckClientID -->|Yes| Reconnect
    CheckClientID -->|No| ErrorNoClientID
    
    Reconnect --> UpdateManager
    UpdateManager --> Retry
    Retry --> Return
    
    Reconnect -.->|Exception| ErrorReconnectFailed
```

**Diagram: Automatic Reconnection Flow**

### Session Health Check

Before each tool execution, the system pings the session [qwen_agent/tools/mcp_manager.py:405-406]():

```python
try:
    await self.session.send_ping()
except Exception as e:
    # Trigger reconnection
```

### Reconnection Process

If the ping fails, the reconnection sequence [qwen_agent/tools/mcp_manager.py:408-421]():

1. **Create new client**: Instantiate a new `MCPClient` with the same `client_id` [qwen_agent/tools/mcp_manager.py:396-397]()
2. **Reconnect to server**: Use stored connection parameters [qwen_agent/tools/mcp_manager.py:398]()
3. **Update manager**: Replace old client in `manager.clients` dict [qwen_agent/tools/mcp_manager.py:414]()
4. **Retry operation**: Execute the original tool call on the new client [qwen_agent/tools/mcp_manager.py:415]()

### Timeout Configuration

For SSE connections, the `sse_read_timeout` parameter [qwen_agent/tools/mcp_manager.py:338-339]() controls how long the session waits for events before timing out (default: 300 seconds). If sessions frequently time out, increase this value in the configuration:

```python
{
    "mcpServers": {
        "long-running-server": {
            "url": "http://example.com/mcp",
            "sse_read_timeout": 600  # 10 minutes
        }
    }
}
```

**Sources:** [qwen_agent/tools/mcp_manager.py:390-421](), [qwen_agent/tools/mcp_manager.py:336-364]()

---

## Process Lifecycle and Cleanup

The MCP integration ensures proper cleanup of subprocesses and async resources on exit.

### Subprocess Tracking

The `MCPManager` tracks all stdio-based MCP server processes through monkey-patching [qwen_agent/tools/mcp_manager.py:57-71]():

```python
def monkey_patch_mcp_create_platform_compatible_process(self):
    # Intercept MCP's process creation
    async def _monkey_patched_create_platform_compatible_process(*args, **kwargs):
        process = await target(*args, **kwargs)
        self.processes.append(process)  # Track for cleanup
        return process
    
    mcp.client.stdio._create_platform_compatible_process = \
        _monkey_patched_create_platform_compatible_process
```

### Graceful Shutdown

The `shutdown()` method [qwen_agent/tools/mcp_manager.py:289-310]() performs a graceful shutdown:

```mermaid
flowchart TD
    Start["MCPManager.shutdown()"]
    
    LoopClients["for client_id in clients.keys()"]
    CleanupClient["asyncio.run_coroutine_threadsafe(<br/>client.cleanup())"]
    DeleteClient["del self.clients[client_id]"]
    
    Wait["time.sleep(1)<br/>(wait for graceful cleanup)"]
    
    CheckTasks{"Tasks still running<br/>in event loop?"}
    TerminateProcesses["for process in self.processes:<br/>process.terminate()"]
    
    StopLoop["loop.call_soon_threadsafe(loop.stop)"]
    JoinThread["loop_thread.join()"]
    End["Shutdown complete"]
    
    Start --> LoopClients
    LoopClients --> CleanupClient
    CleanupClient --> DeleteClient
    DeleteClient --> LoopClients
    
    LoopClients --> Wait
    Wait --> CheckTasks
    
    CheckTasks -->|Yes| TerminateProcesses
    CheckTasks -->|No| StopLoop
    
    TerminateProcesses --> StopLoop
    StopLoop --> JoinThread
    JoinThread --> End
```

**Diagram: Shutdown and Cleanup Sequence**

### Cleanup Steps

1. **Client cleanup**: [qwen_agent/tools/mcp_manager.py:290-295]() - Gracefully close all `MCPClient` sessions
2. **Wait period**: [qwen_agent/tools/mcp_manager.py:296]() - Allow 1 second for async cleanup
3. **Fallback termination**: [qwen_agent/tools/mcp_manager.py:299-307]() - If tasks still running, forcibly terminate processes
4. **Stop event loop**: [qwen_agent/tools/mcp_manager.py:309]() - Stop the background event loop
5. **Join thread**: [qwen_agent/tools/mcp_manager.py:310]() - Wait for loop thread to exit

### Automatic Registration

The cleanup function is registered with `atexit` [qwen_agent/tools/mcp_manager.py:475-476]() to ensure it runs even on abnormal exit:

```python
if threading.current_thread() is threading.main_thread():
    atexit.register(_cleanup_mcp)
```

**Sources:** [qwen_agent/tools/mcp_manager.py:57-71](), [qwen_agent/tools/mcp_manager.py:289-310](), [qwen_agent/tools/mcp_manager.py:467-476]()

---

## Installation

MCP support is an optional dependency that must be explicitly installed [setup.py:88-89]():

```bash
# Install with MCP support
pip install qwen-agent[mcp]

# Or install the MCP library separately
pip install -U mcp
```

The integration checks for the `mcp` package at initialization [qwen_agent/tools/mcp_manager.py:42-45]() and raises an informative error if not found:

```python
try:
    import mcp  # noqa
except ImportError as e:
    raise ImportError(
        'Could not import mcp. Please install mcp with `pip install -U mcp`.'
    ) from e
```

**Sources:** [setup.py:88-89](), [qwen_agent/tools/mcp_manager.py:42-45]()

---

## Usage Example

### Basic MCP Integration

```python
from qwen_agent.tools.mcp_manager import MCPManager
from qwen_agent import Agent

# Define MCP server configuration
mcp_config = {
    "mcpServers": {
        "memory": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-memory"]
        },
        "filesystem": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-filesystem", "/workspace"]
        },
        "remote-api": {
            "url": "https://api.example.com/mcp",
            "type": "sse",
            "sse_read_timeout": 600,
            "headers": {"Authorization": "Bearer YOUR_TOKEN"}
        }
    }
}

# Initialize MCP tools
manager = MCPManager()
mcp_tools = manager.initConfig(mcp_config)

# Create agent with MCP tools
agent = Agent(
    llm={'model': 'qwen-plus'},
    function_list=mcp_tools
)

# Use the agent
messages = [{'role': 'user', 'content': 'List the available memory items'}]
for response in agent.run(messages):
    print(response)
```

### Environment Variables

MCP servers can access environment variables from `.env` files [qwen_agent/tools/mcp_manager.py:47]():

```python
# .env file
MCP_API_KEY=your_api_key_here
DATABASE_URL=postgresql://localhost/db

# Configuration
mcp_config = {
    "mcpServers": {
        "database": {
            "command": "python",
            "args": ["mcp_server.py"],
            "env": {
                "DATABASE_URL": "${DATABASE_URL}",
                "API_KEY": "${MCP_API_KEY}"
            }
        }
    }
}
```

**Sources:** [qwen_agent/tools/mcp_manager.py:39-150](), [qwen_agent/tools/mcp_manager.py:265-287]()

---

# Page: Storage & Built-in Tools

# Storage & Other Built-in Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/memory/memory.py](qwen_agent/memory/memory.py)
- [qwen_agent/tools/amap_weather.py](qwen_agent/tools/amap_weather.py)
- [qwen_agent/tools/doc_parser.py](qwen_agent/tools/doc_parser.py)
- [qwen_agent/tools/retrieval.py](qwen_agent/tools/retrieval.py)
- [qwen_agent/tools/simple_doc_parser.py](qwen_agent/tools/simple_doc_parser.py)
- [qwen_agent/tools/storage.py](qwen_agent/tools/storage.py)
- [qwen_server/assistant_server.py](qwen_server/assistant_server.py)
- [qwen_server/database_server.py](qwen_server/database_server.py)
- [qwen_server/workstation_server.py](qwen_server/workstation_server.py)

</details>



## Purpose and Scope

This document covers the **Storage tool** and other general-purpose built-in tools in Qwen-Agent that are not document-processing or code-execution specific. The Storage tool provides persistent key-value storage capabilities, while other tools like weather APIs demonstrate how to integrate external services.

For document processing tools (SimpleDocParser, DocParser, Retrieval), see [Document Processing Tools](#4.3). For code execution capabilities, see [Code Interpreter](#4.2). For the general tool framework, see [Tool Framework & Registry](#4.1).

---

## Storage Tool

The Storage tool provides a file-based key-value persistence layer used throughout the framework for caching and data management. It is implemented as a registered tool but is also used internally by other components like document parsers.

### Architecture and Design

The Storage tool implements a hierarchical file-based key-value store where each key corresponds to a file path in the storage root directory. Keys are treated as file paths, allowing for organized data storage with directory-like structure.

```mermaid
graph TB
    subgraph "Storage Tool Interface"
        StorageTool["@register_tool('storage')<br/>Storage(BaseTool)"]
        Parameters["parameters:<br/>- operate: put/get/delete/scan<br/>- key: file-path-like string<br/>- value: content (for put)"]
    end
    
    subgraph "Core Operations"
        Put["put(key, value)<br/>Save data to file"]
        Get["get(key)<br/>Read data from file"]
        Delete["delete(key)<br/>Remove file"]
        Scan["scan(key)<br/>List directory contents"]
    end
    
    subgraph "File System"
        RootDir["storage_root_path<br/>Default: workspace/tools/storage"]
        KeyFiles["Key as file path:<br/>/data/cache → {root}/data/cache<br/>/config/settings → {root}/config/settings"]
        DirStructure["Hierarchical directories<br/>created as needed"]
    end
    
    subgraph "Internal Usage"
        SimpleDocParser["SimpleDocParser<br/>Uses Storage for caching"]
        DocParser["DocParser<br/>Uses Storage for chunks"]
        OtherTools["Other tools with<br/>caching needs"]
    end
    
    StorageTool --> Parameters
    StorageTool --> Put
    StorageTool --> Get
    StorageTool --> Delete
    StorageTool --> Scan
    
    Put --> RootDir
    Get --> RootDir
    Delete --> RootDir
    Scan --> RootDir
    
    RootDir --> KeyFiles
    KeyFiles --> DirStructure
    
    SimpleDocParser --> StorageTool
    DocParser --> StorageTool
    OtherTools --> StorageTool
```

**Storage Tool Architecture**

Sources: [qwen_agent/tools/storage.py:1-121]()

### Key-Value Operations

The Storage tool supports four primary operations, each corresponding to standard database operations:

| Operation | Description | Required Parameters | Return Value |
|-----------|-------------|---------------------|--------------|
| `put` | Store a value at a key | `key`, `value` | Success message |
| `get` | Retrieve value by key | `key` | Stored value string |
| `delete` | Remove a key-value pair | `key` | Success/failure message |
| `scan` | List all keys in a directory | `key` (directory path) | Key-value pairs as string |

#### Put Operation

The `put` operation saves data to a file:

```mermaid
sequenceDiagram
    participant Agent
    participant Storage
    participant FileSystem
    
    Agent->>Storage: call({"operate": "put", "key": "/cache/doc1", "value": "..."})
    Storage->>Storage: _verify_json_format_args(params)
    Storage->>Storage: Strip leading "/" from key
    Storage->>FileSystem: Create parent directories<br/>if needed
    Storage->>FileSystem: save_text_to_file(path, value)
    FileSystem-->>Storage: File written
    Storage-->>Agent: "Successfully saved /cache/doc1"
```

**Put Operation Flow**

Sources: [qwen_agent/tools/storage.py:75-86]()

#### Get Operation

The `get` operation retrieves data from a file, throwing `KeyNotExistsError` if the key doesn't exist:

```python
# From storage.py:88-92
def get(self, key: str, path: Optional[str] = None) -> str:
    path = path or self.root
    if not os.path.exists(os.path.join(path, key)):
        raise KeyNotExistsError(f'Get Failed: {key} does not exist')
    return read_text_from_file(os.path.join(path, key))
```

Sources: [qwen_agent/tools/storage.py:88-92]()

#### Scan Operation

The `scan` operation recursively walks a directory and returns all key-value pairs:

```mermaid
graph LR
    subgraph "Scan Input"
        KeyDir["key: '/data'"]
    end
    
    subgraph "File System Walk"
        RootPath["{storage_root}/data"]
        Walk["os.walk(path)"]
        Files["Collect all files<br/>in subdirectories"]
    end
    
    subgraph "Output Format"
        KVPairs["Key-value pairs:<br/>/file1: content1<br/>/subdir/file2: content2"]
    end
    
    KeyDir --> RootPath
    RootPath --> Walk
    Walk --> Files
    Files --> KVPairs
```

**Scan Operation Process**

Sources: [qwen_agent/tools/storage.py:103-120]()

### Configuration and Initialization

The Storage tool accepts configuration to customize its storage location:

```python
# Example initialization patterns

# Default location: {DEFAULT_WORKSPACE}/tools/storage
storage = Storage()

# Custom location
storage = Storage({'storage_root_path': '/custom/path'})

# Internal usage by SimpleDocParser
self.db = Storage({'storage_root_path': self.data_root})
```

**Key Configuration Options:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `storage_root_path` | `str` | `{DEFAULT_WORKSPACE}/tools/storage` | Root directory for storage |

Sources: [qwen_agent/tools/storage.py:53-56]()

### Integration with Document Parsers

The Storage tool is heavily used by document processing tools for caching parsed and chunked documents:

```mermaid
graph TB
    subgraph "SimpleDocParser"
        SimpleDoc["SimpleDocParser.call(url)"]
        ParseDoc["Parse document<br/>(PDF, DOCX, etc.)"]
        CacheName1["cached_name_ori =<br/>hash_sha256(url) + '_ori'"]
        StoreOri["db.put(cached_name_ori,<br/>json.dumps(parsed_file))"]
    end
    
    subgraph "DocParser"
        DocParse["DocParser.call(url)"]
        ChunkDoc["Split document<br/>into chunks"]
        CacheName2["cached_name_chunking =<br/>hash_sha256(url) + '_' + page_size"]
        StoreChunked["db.put(cached_name_chunking,<br/>json.dumps(record))"]
    end
    
    subgraph "Storage Instance"
        DB["Storage<br/>(shared or per-tool instance)"]
        Files["File system cache:<br/>- {hash}_ori<br/>- {hash}_{page_size}<br/>- {hash}_without_chunking"]
    end
    
    SimpleDoc --> ParseDoc
    ParseDoc --> CacheName1
    CacheName1 --> StoreOri
    StoreOri --> DB
    
    DocParse --> ChunkDoc
    ChunkDoc --> CacheName2
    CacheName2 --> StoreChunked
    StoreChunked --> DB
    
    DB --> Files
```

**Document Parser Caching Pattern**

The caching strategy uses SHA-256 hashes of URLs combined with parsing parameters to create unique cache keys:

- **SimpleDocParser**: `{hash_sha256(url)}_ori` stores the structured parsed document
- **DocParser**: `{hash_sha256(url)}_{parser_page_size}` stores the chunked version
- **DocParser (no chunking)**: `{hash_sha256(url)}_without_chunking` when document is small enough

Sources: [qwen_agent/tools/simple_doc_parser.py:395-402](), [qwen_agent/tools/simple_doc_parser.py:425-482](), [qwen_agent/tools/doc_parser.py:70-77](), [qwen_agent/tools/doc_parser.py:106-150]()

### Error Handling

The Storage tool defines a custom exception for missing keys:

```python
# From storage.py:23-24
class KeyNotExistsError(ValueError):
    pass
```

This exception is caught by document parsers to determine whether to parse a document or load from cache:

```python
# Pattern from simple_doc_parser.py:426-431
try:
    parsed_file = self.db.get(cached_name_ori)
    parsed_file = json.loads(parsed_file)
    logger.info(f'Read parsed {path} from cache.')
except KeyNotExistsError:
    logger.info(f'Start parsing {path}...')
    # ... perform parsing
```

Sources: [qwen_agent/tools/storage.py:23-24](), [qwen_agent/tools/simple_doc_parser.py:426-431]()

---

## Weather Tool (amap_weather)

The `amap_weather` tool demonstrates how to integrate external REST APIs as Qwen-Agent tools. It provides weather information for Chinese cities using the Amap (高德地图) API.

### Tool Structure

```mermaid
graph TB
    subgraph "AmapWeather Tool"
        ToolReg["@register_tool('amap_weather')<br/>AmapWeather(BaseTool)"]
        Params["parameters:<br/>- location: city/district name"]
        Token["AMAP_TOKEN<br/>from env or config"]
    end
    
    subgraph "City Code Lookup"
        CityDF["pandas DataFrame<br/>AMap_adcode_citycode.xlsx"]
        GetAdcode["get_city_adcode(city_name)<br/>Returns administrative code"]
    end
    
    subgraph "API Integration"
        URL["https://restapi.amap.com/v3/<br/>weather/weatherInfo"]
        Request["requests.get(url,<br/>city=adcode, key=token)"]
        Response["JSON response:<br/>- status<br/>- lives[0].weather<br/>- lives[0].temperature"]
    end
    
    subgraph "Output"
        Result["{location}的天气是{weather}<br/>温度是{temperature}度"]
    end
    
    ToolReg --> Params
    ToolReg --> Token
    ToolReg --> CityDF
    
    Params --> GetAdcode
    CityDF --> GetAdcode
    
    GetAdcode --> URL
    Token --> Request
    URL --> Request
    Request --> Response
    Response --> Result
```

**Weather Tool Architecture**

Sources: [qwen_agent/tools/amap_weather.py:1-71]()

### Configuration and Usage

The weather tool requires an API token from Amap:

```python
# Configuration options
{
    'token': 'your_amap_token',  # or set AMAP_TOKEN env var
}

# Tool parameters
{
    'location': '海淀区'  # City or district name in Chinese
}

# Example output
"海淀区的天气是晴温度是25度。"
```

**Key Implementation Details:**

1. **City Code Mapping**: Loads an Excel file with Chinese city names mapped to administrative codes
2. **Error Handling**: Validates city names against the dataset and checks API response status
3. **Token Management**: Supports both configuration and environment variable for API key

Sources: [qwen_agent/tools/amap_weather.py:37-70]()

### External API Integration Pattern

The weather tool demonstrates a common pattern for integrating external APIs:

| Step | Implementation | Code Reference |
|------|----------------|----------------|
| 1. Configuration | Load API credentials from config or environment | [amap_weather.py:47-49]() |
| 2. Data Validation | Convert user input to API-specific format | [amap_weather.py:51-57]() |
| 3. API Call | Make HTTP request with proper parameters | [amap_weather.py:63]() |
| 4. Error Checking | Validate response and handle errors | [amap_weather.py:65-66]() |
| 5. Format Output | Convert API response to natural language | [amap_weather.py:68-70]() |

Sources: [qwen_agent/tools/amap_weather.py:37-70]()

---

## Image Generation Tool

The image generation tool (`image_gen`) is referenced in the workstation server for content creation workflows but is not fully detailed in the provided source files.

### Usage in Workstation Server

The tool is used in plugin mode for multi-modal content generation:

```python
# From workstation_server.py:343-354
elif PLUGIN_FLAG in sp_query:  # router to plugin
    sp_query = sp_query.split(PLUGIN_FLAG)[-1]
    func_assistant = ReActChat(
        function_list=['code_interpreter', 'image_gen'], 
        llm=llm_config
    )
    response = func_assistant.run(
        messages=[{'role': 'user', 'content': sp_query}]
    )
```

The tool is invoked when users prefix their queries with `/plug`, allowing the ReActChat agent to choose between code interpretation and image generation based on the user's request.

Sources: [qwen_server/workstation_server.py:343-354]()

---

## Built-in Tools Registry

All built-in tools are registered via the `@register_tool` decorator and stored in the global `TOOL_REGISTRY`:

```mermaid
graph LR
    subgraph "Built-in Tools"
        Storage["storage<br/>Key-value persistence"]
        Weather["amap_weather<br/>Weather API"]
        ImageGen["image_gen<br/>Image generation"]
        CodeInterp["code_interpreter<br/>Python execution"]
        DocParser["doc_parser<br/>Document chunking"]
        SimpleParser["simple_doc_parser<br/>Document parsing"]
        Retrieval["retrieval<br/>RAG search"]
    end
    
    subgraph "Registration"
        Decorator["@register_tool(name)"]
        Registry["TOOL_REGISTRY<br/>Global dict"]
    end
    
    subgraph "Tool Categories"
        DataTools["Data & Storage:<br/>- storage"]
        ExternalAPI["External APIs:<br/>- amap_weather"]
        ContentGen["Content Generation:<br/>- image_gen<br/>- code_interpreter"]
        DocTools["Document Processing:<br/>- doc_parser<br/>- simple_doc_parser<br/>- retrieval"]
    end
    
    Storage --> Decorator
    Weather --> Decorator
    ImageGen --> Decorator
    CodeInterp --> Decorator
    DocParser --> Decorator
    SimpleParser --> Decorator
    Retrieval --> Decorator
    
    Decorator --> Registry
    
    Storage -.-> DataTools
    Weather -.-> ExternalAPI
    ImageGen -.-> ContentGen
    CodeInterp -.-> ContentGen
    DocParser -.-> DocTools
    SimpleParser -.-> DocTools
    Retrieval -.-> DocTools
```

**Built-in Tools Organization**

Sources: [qwen_agent/tools/storage.py:27-28](), [qwen_agent/tools/amap_weather.py:23-24](), [qwen_agent/tools/base.py]() (referenced in 4.1)

### Tool Discovery

Tools are discovered and instantiated by agents through the registry:

```mermaid
sequenceDiagram
    participant Agent
    participant ToolRegistry
    participant ToolClass
    participant ToolInstance
    
    Agent->>Agent: function_list = ['storage', 'amap_weather']
    
    loop For each tool name
        Agent->>ToolRegistry: TOOL_REGISTRY[tool_name]
        ToolRegistry-->>Agent: Tool class reference
        Agent->>ToolClass: ToolClass(cfg)
        ToolClass-->>Agent: tool_instance
        Agent->>Agent: function_map[tool_name] = tool_instance
    end
    
    Note over Agent: Agent now has instantiated tools<br/>ready for execution
```

**Tool Instantiation Process**

When an agent is initialized with a `function_list`, it looks up each tool name in `TOOL_REGISTRY`, instantiates the tool class with configuration, and stores the instance in its `function_map` for runtime execution.

Sources: Referenced in overall architecture diagrams, implemented in agent base classes (see [Agent Base Classes](#2.1))

---

## Tool Configuration Patterns

Built-in tools follow consistent configuration patterns:

### Storage Configuration

```python
{
    'storage_root_path': '/path/to/storage',  # Default: workspace/tools/storage
}
```

### Weather Tool Configuration

```python
{
    'token': 'amap_api_token',  # Can also use AMAP_TOKEN env var
}
```

### Document Parser Configuration

```python
{
    'path': '/path/to/cache',           # Cache directory
    'extract_image': False,              # Whether to extract images
    'structured_doc': False,             # Return structure or plain text
    'max_ref_token': 4000,              # Max tokens for reference
    'parser_page_size': 500,            # Chunk size
}
```

Sources: [qwen_agent/tools/storage.py:53-56](), [qwen_agent/tools/amap_weather.py:37-49](), [qwen_agent/tools/simple_doc_parser.py:395-400](), [qwen_agent/tools/doc_parser.py:70-76]()

---

## Summary

The Storage tool and other built-in tools provide essential infrastructure for the Qwen-Agent framework:

- **Storage**: File-based key-value persistence used extensively for caching parsed documents and maintaining state
- **Weather API**: Demonstrates external API integration pattern with proper error handling and data validation
- **Image Generation**: Multi-modal content creation capability (referenced but not detailed)

All tools follow the `BaseTool` interface with standardized registration, parameter schemas, and execution patterns. The Storage tool in particular serves a dual role: both as a user-accessible tool through function calling and as internal infrastructure for other framework components.

Sources: [qwen_agent/tools/storage.py:1-121](), [qwen_agent/tools/amap_weather.py:1-71](), [qwen_server/workstation_server.py:343-354]()

---

# Page: Message & Data System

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

# Page: Message Schema & Data Models

# Message Schema & Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [qwen-agent-docs/website/package-lock.json](qwen-agent-docs/website/package-lock.json)
- [qwen_agent/llm/oai.py](qwen_agent/llm/oai.py)
- [qwen_agent/llm/schema.py](qwen_agent/llm/schema.py)
- [tests/llm/test_continue.py](tests/llm/test_continue.py)

</details>



## Purpose and Scope

This page documents the core data models used throughout Qwen-Agent for representing conversational interactions. The message schema defines how user inputs, agent responses, tool calls, and multimodal content are structured and validated using Pydantic models.

For utilities that format and process these messages, see [Message Processing Utilities](#5.2). For file handling and content encoding, see [File Operations & Content Handling](#5.3).

---

## Overview

The message schema is defined in [qwen_agent/llm/schema.py]() and provides the foundation for all communication between agents, LLMs, and tools. The system uses three primary Pydantic models:

| Model | Purpose | Key Fields |
|-------|---------|------------|
| `Message` | Represents a single conversational turn | `role`, `content`, `reasoning_content`, `name`, `function_call` |
| `ContentItem` | Encapsulates a single piece of multimodal content | `text`, `image`, `file`, `audio`, `video` |
| `FunctionCall` | Represents a tool/function invocation | `name`, `arguments` |

All models inherit from `BaseModelCompatibleDict`, which provides both Pydantic validation and dict-like access patterns for backward compatibility.

**Sources:** [qwen_agent/llm/schema.py:1-165]()

---

## Class Hierarchy

```mermaid
classDiagram
    class BaseModelCompatibleDict {
        +__getitem__(item)
        +__setitem__(key, value)
        +model_dump(**kwargs)
        +model_dump_json(**kwargs)
        +get(key, default)
    }
    
    class Message {
        +str role
        +Union[str, List[ContentItem]] content
        +Optional[Union[str, List[ContentItem]]] reasoning_content
        +Optional[str] name
        +Optional[FunctionCall] function_call
        +Optional[dict] extra
        +role_checker()
    }
    
    class ContentItem {
        +Optional[str] text
        +Optional[str] image
        +Optional[str] file
        +Optional[Union[str, dict]] audio
        +Optional[Union[str, list]] video
        +check_exclusivity()
        +get_type_and_value()
        +property type
        +property value
    }
    
    class FunctionCall {
        +str name
        +str arguments
    }
    
    BaseModel <|-- BaseModelCompatibleDict
    BaseModelCompatibleDict <|-- Message
    BaseModelCompatibleDict <|-- ContentItem
    BaseModelCompatibleDict <|-- FunctionCall
    
    Message *-- ContentItem : contains 0..*
    Message *-- FunctionCall : contains 0..1
```

**Sources:** [qwen_agent/llm/schema.py:37-165]()

---

## BaseModelCompatibleDict

The `BaseModelCompatibleDict` class extends Pydantic's `BaseModel` to provide dict-like interface compatibility. This allows message objects to be accessed both as Pydantic models (`message.role`) and as dictionaries (`message['role']`).

### Key Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `__getitem__(item)` | Dict-style access | Maps to `getattr(self, item)` |
| `__setitem__(key, value)` | Dict-style assignment | Maps to `setattr(self, key, value)` |
| `get(key, default=None)` | Safe attribute access | Returns default if attribute missing or falsy |
| `model_dump(**kwargs)` | Serialize to dict | Excludes `None` values by default |
| `model_dump_json(**kwargs)` | Serialize to JSON | Excludes `None` values by default |

The class overrides `model_dump()` and `model_dump_json()` to set `exclude_none=True` by default, ensuring clean serialization without null fields.

**Sources:** [qwen_agent/llm/schema.py:37-67]()

---

## Message Class

The `Message` class represents a single conversational turn in the agent interaction pipeline. Messages flow through the system from user input, through agent processing, to LLM calls, and back as responses.

### Field Definitions

```mermaid
graph LR
    Message["Message"]
    
    Message --> role["role: str<br/>(SYSTEM/USER/ASSISTANT/FUNCTION)"]
    Message --> content["content: str | List[ContentItem]<br/>(multimodal support)"]
    Message --> reasoning_content["reasoning_content: Optional<br/>(for chain-of-thought)"]
    Message --> name["name: Optional[str]<br/>(agent/tool identifier)"]
    Message --> function_call["function_call: Optional[FunctionCall]<br/>(tool invocation)"]
    Message --> extra["extra: Optional[dict]<br/>(extensibility)"]
```

### Role Validation

Messages must have a `role` field that is one of four predefined constants:

| Constant | Value | Usage |
|----------|-------|-------|
| `SYSTEM` | `'system'` | System prompts, instructions, retrieved context |
| `USER` | `'user'` | User messages and queries |
| `ASSISTANT` | `'assistant'` | Agent/LLM responses |
| `FUNCTION` | `'function'` | Tool execution results |

The `role_checker` validator (line 160-164) enforces this constraint at instantiation time.

### Content Field

The `content` field supports two formats:

1. **String**: Simple text-only messages
   ```python
   Message(role=USER, content="Hello, world!")
   ```

2. **List[ContentItem]**: Multimodal messages with mixed content types
   ```python
   Message(role=USER, content=[
       ContentItem(text="Describe this image:"),
       ContentItem(image="file:///path/to/image.jpg")
   ])
   ```

If `content` is `None` during initialization, it is automatically converted to an empty string (line 148-149).

### Reasoning Content

The optional `reasoning_content` field stores chain-of-thought reasoning or internal monologue, separate from the main response content. This supports models that emit both reasoning traces and final answers.

### Name Field

The `name` field identifies the specific agent or tool associated with the message. This is critical for:
- **Multi-agent scenarios**: Distinguishing which agent produced a response
- **Function calls**: Identifying which tool generated a result (must match the tool name for `FUNCTION` role messages)

### Function Call Field

When an agent decides to invoke a tool, the `function_call` field contains a `FunctionCall` object specifying:
- `name`: Tool identifier (must match a registered tool)
- `arguments`: JSON-encoded string of tool parameters

### Extra Field

The `extra` dict provides an extension point for metadata not covered by standard fields (e.g., timestamps, confidence scores, citation data).

**Sources:** [qwen_agent/llm/schema.py:132-164]()

---

## ContentItem Class

The `ContentItem` class encapsulates a single piece of multimodal content. Each item contains exactly one content type, enforced by Pydantic validation.

### Content Type Fields

```mermaid
graph TB
    ContentItem["ContentItem"]
    
    ContentItem --> text["text: Optional[str]<br/>Plain text content"]
    ContentItem --> image["image: Optional[str]<br/>Image URL or file path"]
    ContentItem --> file["file: Optional[str]<br/>Document file path"]
    ContentItem --> audio["audio: Optional[str | dict]<br/>Audio file or metadata"]
    ContentItem --> video["video: Optional[str | list]<br/>Video file or frame list"]
    
    style ContentItem fill:#f9f9f9
```

### Exclusivity Constraint

The `check_exclusivity()` validator ensures exactly one field is populated:

```python
# Valid
ContentItem(text="Hello")
ContentItem(image="file:///path/to/img.jpg")

# Invalid - raises ValueError
ContentItem(text="Hello", image="file:///path/to/img.jpg")
ContentItem()  # No fields provided
```

This validation runs in `mode='after'` (line 95), executing after all field assignments.

### Type and Value Properties

ContentItem provides convenience properties for accessing the active content:

| Property | Return Type | Description |
|----------|-------------|-------------|
| `type` | `Literal['text', 'image', 'file', 'audio', 'video']` | Content type identifier |
| `value` | `str` | Content value (file path, URL, or text) |
| `get_type_and_value()` | `Tuple[str, str]` | Both type and value |

These properties extract the single non-None field using `model_dump()` (lines 116-129).

### Content Type Constants

The schema defines constants for content type identification:

```python
FILE = 'file'
IMAGE = 'image'
AUDIO = 'audio'
VIDEO = 'video'
```

These constants are used throughout the codebase for content type checking and routing.

**Sources:** [qwen_agent/llm/schema.py:80-130]()

---

## FunctionCall Class

The `FunctionCall` class represents a tool invocation request from an agent or LLM.

### Structure

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Tool identifier (must match TOOL_REGISTRY key) |
| `arguments` | `str` | JSON-encoded string of tool parameters |

### Example Usage

```python
FunctionCall(
    name="code_interpreter",
    arguments='{"code": "print(2 + 2)"}'
)
```

The `arguments` field is always a JSON string, even if the tool expects structured data. This is decoded by the agent during tool execution (see [Function-Calling Agents](#2.2) for the execution pipeline).

**Sources:** [qwen_agent/llm/schema.py:69-78]()

---

## Message Construction Patterns

The following diagram shows how messages are constructed from user input in the WebUI:

```mermaid
sequenceDiagram
    participant User
    participant WebUI["WebUI.add_text()"]
    participant Message["Message object"]
    participant ContentItems["ContentItem list"]
    
    User->>WebUI: "Submit input with files"
    
    WebUI->>Message: "Create base message"
    Note over WebUI,Message: role=USER, content=[{text: input.text}]
    
    WebUI->>WebUI: "Check user name"
    alt Has user name
        WebUI->>Message: "Set name field"
    end
    
    WebUI->>WebUI: "Iterate over input files"
    
    loop For each file
        WebUI->>WebUI: "Check MIME type"
        
        alt MIME starts with 'image/'
            WebUI->>ContentItems: "ContentItem(image='file://'+path)"
        else MIME starts with 'audio/'
            WebUI->>ContentItems: "ContentItem(audio='file://'+path)"
        else MIME starts with 'video/'
            WebUI->>ContentItems: "ContentItem(video='file://'+path)"
        else Other MIME types
            WebUI->>ContentItems: "ContentItem(file=path)"
        end
        
        ContentItems->>Message: "Append to content list"
    end
    
    Message->>WebUI: "Complete Message object"
```

This pattern is implemented in [qwen_agent/gui/web_ui.py:218-250](), demonstrating how multimodal user inputs are converted into structured `Message` objects with mixed `ContentItem` types.

**Sources:** [qwen_agent/gui/web_ui.py:218-250]()

---

## Constants Reference

The schema module defines several constant sets for type identification:

### Role Constants

```python
ROLE = 'role'          # Dict key for role field
SYSTEM = 'system'      # System message role
USER = 'user'          # User message role
ASSISTANT = 'assistant'  # Assistant response role
FUNCTION = 'function'  # Tool result role
```

Defined in [qwen_agent/llm/schema.py:21-29]().

### Content Field Constants

```python
CONTENT = 'content'                # Dict key for main content
REASONING_CONTENT = 'reasoning_content'  # Dict key for reasoning
NAME = 'name'                      # Dict key for name field
```

Defined in [qwen_agent/llm/schema.py:21-24]().

### Content Type Constants

```python
FILE = 'file'    # Document/generic file
IMAGE = 'image'  # Image file
AUDIO = 'audio'  # Audio file
VIDEO = 'video'  # Video file
```

Defined in [qwen_agent/llm/schema.py:31-34]().

These constants are imported extensively throughout the codebase to ensure type safety and consistency. For example, [qwen_agent/gui/web_ui.py:24]() imports `AUDIO, CONTENT, FILE, IMAGE, NAME, ROLE, USER, VIDEO, Message` for message construction.

**Sources:** [qwen_agent/llm/schema.py:19-34](), [qwen_agent/gui/web_ui.py:24]()

---

## Validation and Error Handling

### Message Role Validation

The `Message` class uses a Pydantic field validator to enforce valid roles:

```python
@field_validator('role')
def role_checker(cls, value: str) -> str:
    if value not in [USER, ASSISTANT, SYSTEM, FUNCTION]:
        raise ValueError(f'{value} must be one of {",".join([USER, ASSISTANT, SYSTEM, FUNCTION])}')
    return value
```

This validator runs automatically during `Message` instantiation and raises a descriptive error for invalid roles.

**Source:** [qwen_agent/llm/schema.py:160-164]()

### ContentItem Exclusivity Validation

The `ContentItem` class uses a model validator to ensure exactly one content field is populated:

```python
@model_validator(mode='after')
def check_exclusivity(self):
    provided_fields = 0
    if self.text is not None:
        provided_fields += 1
    if self.image:
        provided_fields += 1
    if self.file:
        provided_fields += 1
    if self.audio:
        provided_fields += 1
    if self.video:
        provided_fields += 1

    if provided_fields != 1:
        raise ValueError("Exactly one of 'text', 'image', 'file', 'audio', or 'video' must be provided.")
    return self
```

This runs after all field assignments and prevents ambiguous multimodal content items.

**Source:** [qwen_agent/llm/schema.py:95-112]()

---

## Multimodal Content Type System

The following diagram illustrates the content type routing logic:

```mermaid
graph TD
    Input["User Input"]
    
    Input --> Parse["Parse Input"]
    Parse --> CheckText{"Text only?"}
    
    CheckText -->|Yes| StringContent["content: str"]
    CheckText -->|No| ListContent["content: List[ContentItem]"]
    
    ListContent --> TextItem["ContentItem(text=...)"]
    ListContent --> ImageItem["ContentItem(image=...)"]
    ListContent --> FileItem["ContentItem(file=...)"]
    ListContent --> AudioItem["ContentItem(audio=...)"]
    ListContent --> VideoItem["ContentItem(video=...)"]
    
    ImageItem --> ImageHandler["Image Processing<br/>(base64 encoding)"]
    AudioItem --> AudioHandler["Audio Processing<br/>(format conversion)"]
    VideoItem --> VideoHandler["Video Processing<br/>(frame extraction)"]
    FileItem --> FileHandler["File Processing<br/>(text extraction)"]
    
    StringContent --> MessageObj["Message Object"]
    TextItem --> MessageObj
    ImageHandler --> MessageObj
    AudioHandler --> MessageObj
    VideoHandler --> MessageObj
    FileHandler --> MessageObj
```

Content items flow through different processing pipelines based on their type:

- **Text**: No processing required, used directly
- **Image**: May be base64-encoded for API transmission
- **File**: Text extraction for RAG retrieval (see [Document Processing & RAG Tools](#4.3))
- **Audio**: Format conversion for audio models (see [DashScope Integration](#3.2))
- **Video**: Frame extraction for vision models

**Sources:** [qwen_agent/llm/schema.py:80-130](), [qwen_agent/gui/web_ui.py:236-244]()

---

## Serialization Behavior

All models inherit serialization behavior from `BaseModelCompatibleDict`:

### model_dump() Behavior

```python
# Default excludes None values
message.model_dump()
# Returns: {'role': 'user', 'content': 'Hello'}
# (omits name=None, function_call=None, etc.)

# Explicit include None
message.model_dump(exclude_none=False)
# Returns: {'role': 'user', 'content': 'Hello', 'name': None, ...}
```

This default behavior reduces payload size and improves readability when serializing messages for LLM APIs or logging.

### Dict-like Access

```python
# Both access patterns work
message.role          # Pydantic model access
message['role']       # Dict-like access

# Safe access with default
message.get('name', 'unknown')  # Returns 'unknown' if name is None or missing
```

The `get()` method returns the default not only when the attribute is missing, but also when it is falsy (None, empty string, etc.), as shown in [qwen_agent/llm/schema.py:55-63]().

**Sources:** [qwen_agent/llm/schema.py:45-66]()

---

## Usage in Agent Pipeline

The following table summarizes how message components are used at different stages:

| Stage | Role | Content Format | Function Call | Name |
|-------|------|----------------|---------------|------|
| User Input | `USER` | Mixed ContentItems | None | Optional user name |
| System Context | `SYSTEM` | String (instructions + RAG) | None | None |
| Agent Response | `ASSISTANT` | String or mixed | Optional (if calling tool) | Agent name |
| Tool Result | `FUNCTION` | String (JSON or text) | None | Tool name (required) |
| Agent Continuation | `ASSISTANT` | String | None | Agent name |

**Example Flow:**

1. User submits query with image → `Message(role=USER, content=[ContentItem(text="..."), ContentItem(image="...")])`
2. Agent receives, plans tool call → `Message(role=ASSISTANT, content="", function_call=FunctionCall(name="image_gen", arguments="..."))`
3. Tool executes → `Message(role=FUNCTION, name="image_gen", content="<result JSON>")`
4. Agent generates final response → `Message(role=ASSISTANT, content="Here's your image: ...")`

See [Function-Calling Agents](#2.2) for the complete execution loop.

**Sources:** [qwen_agent/gui/web_ui.py:218-323]()

---

## Summary

The message schema provides:

- **Type Safety**: Pydantic validation for all fields
- **Multimodal Support**: ContentItem system for mixed media
- **Extensibility**: Extra field for custom metadata
- **Compatibility**: Dict-like access for legacy code
- **Clarity**: Explicit role and content type constants

All agents, LLMs, and tools in the Qwen-Agent framework communicate using these standardized message structures, enabling seamless interoperability across the system.

**Sources:** [qwen_agent/llm/schema.py:1-165]()

---

# Page: Message Processing Utilities

# Message Processing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [qwen_agent/__init__.py](qwen_agent/__init__.py)
- [qwen_agent/gui/utils.py](qwen_agent/gui/utils.py)
- [qwen_agent/llm/__init__.py](qwen_agent/llm/__init__.py)
- [qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py](qwen_agent/llm/fncall_prompts/nous_fncall_prompt.py)
- [qwen_agent/utils/output_beautify.py](qwen_agent/utils/output_beautify.py)
- [qwen_agent/utils/utils.py](qwen_agent/utils/utils.py)

</details>



This document explains the utility functions that handle message formatting, content extraction, and message transformations in the Qwen-Agent framework. These functions process `Message` objects to prepare them for LLM consumption, extract information from message sequences, and transform messages between different formats.

For core message data structures and schemas, see page 5.1. For file I/O and media encoding functions, see page 5.3.

## Overview

Message processing utilities transform and extract information from `Message` objects in the conversation flow. These functions handle format conversions, content extraction, language detection, and message sequence manipulation. The primary implementation is in [qwen_agent/utils/utils.py]().

```mermaid
graph TB
    subgraph "Message Format Conversion"
        format_as_multimodal_message["format_as_multimodal_message()<br/>line 327"]
        format_as_text_message["format_as_text_message()<br/>line 425"]
    end
    
    subgraph "Content Extraction"
        extract_text_from_message["extract_text_from_message()<br/>line 443"]
        extract_files_from_messages["extract_files_from_messages()<br/>line 457"]
        extract_images_from_messages["extract_images_from_messages()<br/>line 469"]
    end
    
    subgraph "Message Sequence Operations"
        get_last_usr_msg_idx["get_last_usr_msg_idx()<br/>line 594"]
        rm_default_system["rm_default_system()<br/>line 603"]
    end
    
    subgraph "Language Detection"
        has_chinese_chars["has_chinese_chars()<br/>line 95"]
        has_chinese_messages["has_chinese_messages()<br/>line 100"]
    end
    
    subgraph "Configuration"
        merge_generate_cfgs["merge_generate_cfgs()<br/>line 479"]
    end
    
    format_as_text_message --> format_as_multimodal_message
    extract_text_from_message --> format_as_text_message
    format_as_multimodal_message --> has_chinese_chars
    has_chinese_messages --> has_chinese_chars
```

**Message Processing Utilities Architecture**

Sources: [qwen_agent/utils/utils.py:95-618]()

## Message Format Conversion

The framework provides functions to transform messages between different content representations, primarily converting between string and multimodal formats.

### format_as_multimodal_message

The `format_as_multimodal_message()` function normalizes message content into a list of `ContentItem` objects, handling upload information display based on configuration flags.

**Function Signature:**
```python
format_as_multimodal_message(
    msg: Message,
    add_upload_info: bool,
    add_multimodel_upload_info: bool,
    add_audio_upload_info: bool,
    lang: Literal['auto', 'en', 'zh'] = 'auto'
) -> Message
```

**Processing Logic:**

| Input Content Type | Processing | Output |
|-------------------|------------|--------|
| String (`msg.content` is `str`) | Wraps in `ContentItem(text=...)` | `Message` with single-item list |
| List (`msg.content` is `list`) | Separates content items from file references | `Message` with filtered list |

**Upload Information Handling:**

The function can inject upload notifications into messages for display purposes:
- Extracts file/image/video/audio items from content
- Formats notification strings by language: `"(Uploaded [file](name.pdf))"` or `"（上传了 [文件](name.pdf)）"`
- Prepends upload info to USER/SYSTEM messages, or uses it standalone for ASSISTANT/FUNCTION messages
- Avoids duplicate upload notifications

```mermaid
flowchart TD
    input_msg["msg: Message"]
    check_content{"msg.content<br/>type?"}
    
    subgraph "String Path"
        wrap_text["content = [ContentItem(text=msg.content)]"]
    end
    
    subgraph "List Path"
        iterate["for item in msg.content:"]
        check_type{"item type"}
        keep_native["text/image/audio/video<br/>→ keep in content"]
        extract_file["file<br/>→ move to files list"]
        extract_media["image/video/audio<br/>→ add to files if flagged"]
        
        iterate --> check_type
        check_type --> keep_native
        check_type --> extract_file
        check_type --> extract_media
    end
    
    check_upload{"add_upload_info<br/>and files?"}
    format_notification["Format upload string<br/>by language (en/zh)"]
    detect_lang["has_chinese_chars(msg)"]
    prepend_or_standalone["Prepend to USER/SYSTEM<br/>Standalone for ASSISTANT/FUNCTION"]
    
    output_msg["Message with<br/>content: List[ContentItem]"]
    
    input_msg --> check_content
    check_content -->|str| wrap_text
    check_content -->|list| iterate
    
    extract_media --> check_upload
    wrap_text --> output_msg
    keep_native --> check_upload
    
    check_upload -->|Yes| detect_lang
    check_upload -->|No| output_msg
    detect_lang --> format_notification
    format_notification --> prepend_or_standalone
    prepend_or_standalone --> output_msg
```

**Message Format Conversion Flow in format_as_multimodal_message**

Sources: [qwen_agent/utils/utils.py:327-422]()

### format_as_text_message and extract_text_from_message

These functions extract pure text content from messages:

- `format_as_text_message()` - Calls `format_as_multimodal_message()` then concatenates all text items into a single string [qwen_agent/utils/utils.py:425-440]()
- `extract_text_from_message()` - Convenience wrapper that returns the extracted text string [qwen_agent/utils/utils.py:443-454]()

Both functions support the same upload info and language parameters as `format_as_multimodal_message()`.

Sources: [qwen_agent/utils/utils.py:425-454]()

## Content Extraction from Messages

Several utility functions extract specific types of content from message sequences.

### File and Image Extraction

These functions scan through message lists to collect file and image references:

| Function | Purpose | Returns |
|----------|---------|---------|
| `extract_files_from_messages()` | Extracts file paths from `ContentItem.file` | `List[str]` of unique file paths |
| `extract_images_from_messages()` | Extracts image URLs from `ContentItem.image` | `List[str]` of unique image paths |

The `extract_files_from_messages()` function has an `include_images` parameter to optionally include image items in the file list.

**Implementation Pattern:**
```python
files = []
for msg in messages:
    if isinstance(msg.content, list):
        for item in msg.content:
            if item.file and item.file not in files:
                files.append(item.file)
            if include_images and item.image and item.image not in files:
                files.append(item.image)
return files
```

Sources: [qwen_agent/utils/utils.py:457-476]()

## File Operations and I/O

The file operations system handles various file types, network downloads, and cross-platform path management.

### File Download and Management

| Function | Purpose | Supported Sources |
|----------|---------|-------------------|
| `save_url_to_local_work_dir()` | Download files from URLs or copy local files | HTTP/HTTPS URLs, local file paths |
| `get_file_type()` | Determine file type from extension or content | PDF, DOCX, PPTX, CSV, XLSX, HTML, TXT |
| `read_text_from_file()` | Read text with encoding detection | UTF-8, fallback with charset detection |

```mermaid
graph TD
    input_url["Input URL/Path"]
    is_http{"is_http_url()?"}
    
    subgraph "HTTP Download"
        set_headers["Set User-Agent headers"]
        make_request["requests.get()"]
        check_status{"Status 200?"}
        save_content["Write response.content"]
    end
    
    subgraph "Local Copy"
        sanitize_path["sanitize_chrome_file_path()"]
        copy_file["shutil.copy()"]
    end
    
    output_path["Local file path"]
    
    input_url --> is_http
    is_http -->|"True"| set_headers
    is_http -->|"False"| sanitize_path
    
    set_headers --> make_request
    make_request --> check_status
    check_status -->|"Yes"| save_content
    check_status -->|"No"| error["Raise ValueError"]
    
    sanitize_path --> copy_file
    
    save_content --> output_path
    copy_file --> output_path
```

**File Download and Copy Process**
Sources: [qwen_agent/utils/utils.py:182-206]()

### Path Sanitization

The framework handles cross-platform file path issues through specialized sanitization functions:

- `sanitize_chrome_file_path()` - Handles file:// URLs from browsers [qwen_agent/utils/utils.py:142-153]()
- `sanitize_windows_file_path()` - Manages Windows/WSL path conversion [qwen_agent/utils/utils.py:156-179]()
- `get_basename_from_url()` - Extracts filenames from URLs and paths [qwen_agent/utils/utils.py:108-125]()

Sources: [qwen_agent/utils/utils.py:108-179]()

## Multimodal Content Processing

The framework provides comprehensive support for encoding and processing different media types for AI model consumption.

### Media Encoding Functions

| Media Type | Function | Output Format | Additional Processing |
|------------|----------|---------------|----------------------|
| Images | `encode_image_as_base64()` | `data:image/jpeg;base64,{data}` | Resize, RGB conversion |
| Audio | `encode_audio_as_base64()` | `data:;base64,{data}` | Raw binary encoding |
| Video | `encode_video_as_base64()` | `data:;base64,{data}` | Raw binary encoding |

```mermaid
graph LR
    subgraph "Image Processing Pipeline"
        img_input["Image File Path"]
        pil_open["PIL.Image.open()"]
        check_size{"Size > max?"}
        resize["resize_image()"]
        convert_rgb["Convert to RGB"]
        jpeg_buffer["Save as JPEG to BytesIO"]
        base64_encode["base64.b64encode()"]
        data_url["data:image/jpeg;base64,{data}"]
        
        img_input --> pil_open
        pil_open --> check_size
        check_size -->|"Yes"| resize
        check_size -->|"No"| convert_rgb
        resize --> convert_rgb
        convert_rgb --> jpeg_buffer
        jpeg_buffer --> base64_encode
        base64_encode --> data_url
    end
    
    subgraph "Audio/Video Processing"
        media_input["Audio/Video File"]
        read_binary["Read binary content"]
        encode_base64["base64.b64encode()"]
        data_prefix["Add data:;base64, prefix"]
        
        media_input --> read_binary
        read_binary --> encode_base64
        encode_base64 --> data_prefix
    end
```

**Media Content Processing Pipelines**
Sources: [qwen_agent/utils/utils.py:545-567]()

### Image Processing

The `resize_image()` function provides intelligent image resizing while maintaining aspect ratio:

- Determines shorter side for proportional scaling [qwen_agent/utils/utils.py:577-591]()
- Uses bilinear resampling for quality preservation
- Supports `load_image_from_base64()` for reverse conversion [qwen_agent/utils/utils.py:570-574]()

Sources: [qwen_agent/utils/utils.py:545-591]()

## Text Processing and Extraction

The framework includes utilities for processing and extracting structured information from text content.

### Code and URL Extraction

| Function | Purpose | Pattern/Method |
|----------|---------|----------------|
| `extract_code()` | Extract code from markdown blocks or JSON | Triple backticks, JSON5 parsing |
| `extract_urls()` | Find HTTP/HTTPS URLs in text | Regex: `https?://\S+` |
| `extract_markdown_urls()` | Extract URLs from markdown links | Regex: `!?\[[^\]]*\]\(([^\)]+)\)` |

```mermaid
graph TD
    input_text["Input Text"]
    
    subgraph "Code Extraction"
        check_backticks{"Contains ```?"}
        extract_block["Extract content between ```"]
        try_json5["Try json5.loads(text)['code']"]
        return_original["Return original text"]
        
        input_text --> check_backticks
        check_backticks -->|"Yes"| extract_block
        check_backticks -->|"No"| try_json5
        try_json5 -->|"Success"| extract_block
        try_json5 -->|"Fail"| return_original
    end
    
    subgraph "URL Extraction"
        url_regex["Apply regex patterns"]
        http_urls["Extract https?://\\S+"]
        md_urls["Extract markdown links"]
        
        input_text --> url_regex
        url_regex --> http_urls
        url_regex --> md_urls
    end
```

**Text Extraction Processing**
Sources: [qwen_agent/utils/utils.py:272-295]()

### JSON Processing

The framework provides robust JSON handling with fallback parsing:

- `json_loads()` - Handles both JSON and JSON5 formats with error recovery [qwen_agent/utils/utils.py:298-308]()
- `json_dumps_pretty()` and `json_dumps_compact()` - Formatted output with Pydantic support [qwen_agent/utils/utils.py:319-324]()
- `PydanticJSONEncoder` - Custom encoder for Pydantic models [qwen_agent/utils/utils.py:311-316]()

Sources: [qwen_agent/utils/utils.py:298-324]()

## Network and System Utilities

The framework includes various system-level utilities for network operations and system management.

### Network Operations

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `get_local_ip()` | Determine local IP address | UDP socket connection test |
| `get_content_type_by_head_request()` | Get HTTP content type | HEAD request with timeout |
| `is_http_url()` | Check if string is HTTP URL | String prefix matching |

### System Utilities

- `append_signal_handler()` - Chain signal handlers while preserving existing ones [qwen_agent/utils/utils.py:39-62]()
- `hash_sha256()` - Generate SHA256 hash for text [qwen_agent/utils/utils.py:78-81]()
- `print_traceback()` - Enhanced error logging with traceback [qwen_agent/utils/utils.py:84-89]()

```mermaid
graph LR
    subgraph "Signal Handling Chain"
        signal_received["Signal Received"]
        new_handler["Execute New Handler"]
        old_handler["Execute Old Handler"]
        default_behavior["Default Behavior"]
        
        signal_received --> new_handler
        new_handler --> old_handler
        old_handler --> default_behavior
    end
    
    subgraph "Network IP Detection"
        create_socket["Create UDP Socket"]
        test_connect["Connect to 10.255.255.255"]
        get_local_addr["getsockname()[0]"]
        fallback["Return 127.0.0.1"]
        
        create_socket --> test_connect
        test_connect -->|"Success"| get_local_addr
        test_connect -->|"Exception"| fallback
    end
```

**System Utilities Operation**
Sources: [qwen_agent/utils/utils.py:39-89](), [qwen_agent/utils/utils.py:65-75]()

## Configuration Management

The framework provides utilities for merging and managing configuration objects:

- `merge_generate_cfgs()` - Intelligently merge generation configurations with special handling for stop tokens [qwen_agent/utils/utils.py:479-489]()
- Support for legacy prompt building via `build_text_completion_prompt()` (deprecated) [qwen_agent/utils/utils.py:492-542]()

Sources: [qwen_agent/utils/utils.py:479-542]()

---

# Page: File Operations & Content Handling

# File Operations & Content Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/llm/__init__.py](qwen_agent/llm/__init__.py)
- [qwen_agent/utils/utils.py](qwen_agent/utils/utils.py)

</details>



This document covers the file operations and content handling utilities in Qwen-Agent, including path normalization across platforms, URL handling, file type detection, media encoding/decoding, and file I/O operations. These utilities enable the framework to work seamlessly with local files, remote URLs, and multimodal content (images, audio, video) across different operating systems and browser environments.

For message-level content handling and multimodal message formatting, see [Message Processing Utilities](#5.2). For document parsing and RAG-specific file processing, see [Document Processing & RAG Tools](#4.3).

## Overview

The file operations system provides three main categories of functionality:

1. **Path Handling**: Cross-platform path normalization for Windows, Linux, WSL, and browser file:// URLs
2. **URL & File Type Detection**: Identifying whether strings are URLs or local paths, and determining file types
3. **Media Encoding/Decoding**: Base64 encoding/decoding for images, audio, and video content with resizing capabilities

```mermaid
graph TB
    subgraph "Input Sources"
        LocalPath["Local File Path<br/>/home/user/doc.pdf"]
        WinPath["Windows Path<br/>C:\\Users\\doc.pdf"]
        ChromePath["Chrome URL<br/>file:///C:/Users/doc.pdf"]
        HttpURL["HTTP URL<br/>https://example.com/image.jpg"]
    end
    
    subgraph "Path Normalization"
        GetBasename["get_basename_from_url()"]
        SanitizeChrome["sanitize_chrome_file_path()"]
        SanitizeWin["sanitize_windows_file_path()"]
    end
    
    subgraph "File Type Detection"
        IsHttpUrl["is_http_url()"]
        IsImage["is_image()"]
        GetFileType["get_file_type()"]
        GetContentType["get_content_type_by_head_request()"]
        ContainsHtml["contains_html_tags()"]
    end
    
    subgraph "File Operations"
        SaveUrl["save_url_to_local_work_dir()"]
        ReadText["read_text_from_file()"]
        SaveText["save_text_to_file()"]
    end
    
    subgraph "Media Encoding"
        EncodeImage["encode_image_as_base64()"]
        EncodeAudio["encode_audio_as_base64()"]
        EncodeVideo["encode_video_as_base64()"]
        DecodeImage["load_image_from_base64()"]
        ResizeImage["resize_image()"]
        SaveAudio["save_audio_to_file()"]
    end
    
    LocalPath --> GetBasename
    WinPath --> SanitizeWin
    ChromePath --> SanitizeChrome
    HttpURL --> GetBasename
    
    LocalPath --> IsHttpUrl
    HttpURL --> IsHttpUrl
    
    LocalPath --> GetFileType
    HttpURL --> GetFileType
    
    GetFileType --> GetContentType
    GetFileType --> ContainsHtml
    
    HttpURL --> SaveUrl
    LocalPath --> SaveUrl
    
    SaveUrl --> ReadText
    ReadText --> SaveText
    
    LocalPath --> EncodeImage
    EncodeImage --> ResizeImage
    EncodeImage --> DecodeImage
    
    LocalPath --> EncodeAudio
    LocalPath --> EncodeVideo
    
    style GetBasename fill:#f9f9f9
    style GetFileType fill:#f9f9f9
    style SaveUrl fill:#f9f9f9
```

**Diagram: File Operations Architecture**

Sources: [qwen_agent/utils/utils.py:110-627]()

## Path Normalization and URL Handling

### Basename Extraction

The `get_basename_from_url()` function extracts filenames from both local paths and URLs, handling various edge cases:

```mermaid
flowchart TD
    Input["Input: path_or_url"]
    CheckWin{"Windows path?<br/>(C:\\...)"}
    NormalizeWin["Normalize backslashes<br/>C:/a/b/c"]
    ParseUrl["urllib.parse.urlparse()"]
    GetBase["os.path.basename()"]
    Unquote["urllib.parse.unquote()"]
    CheckEmpty{"basename empty?"}
    FallbackSplit["Split by / and get last segment"]
    Output["Output: basename"]
    
    Input --> CheckWin
    CheckWin -->|Yes| NormalizeWin
    CheckWin -->|No| ParseUrl
    NormalizeWin --> ParseUrl
    ParseUrl --> GetBase
    GetBase --> Unquote
    Unquote --> CheckEmpty
    CheckEmpty -->|No| Output
    CheckEmpty -->|Yes| FallbackSplit
    FallbackSplit --> Output
```

**Diagram: Basename Extraction Flow**

| Input Example | Output |
|---------------|--------|
| `C:\users\doc.pdf` | `doc.pdf` |
| `/mnt/a/b/c.txt` | `c.txt` |
| `https://github.com/file?k=v` | `file` |
| `https://github.com/` | `github.com` |
| `file:///C:/Users/file.pdf` | `file.pdf` |

**Implementation Details:**
- [qwen_agent/utils/utils.py:110-127]() - Handles Windows backslashes by converting to forward slashes
- Uses `urllib.parse.urlparse()` to extract path component
- URL-decodes the result to handle percent-encoded characters
- Falls back to splitting by `/` if basename is empty (for URLs ending with `/`)

Sources: [qwen_agent/utils/utils.py:110-127]()

### Platform-Specific Path Sanitization

The framework provides two layers of path sanitization for cross-platform compatibility:

```mermaid
graph LR
    Input["File Path Input"]
    
    subgraph "sanitize_chrome_file_path()"
        CheckExists1["os.path.exists()"]
        ParseFileUrl["Parse file:// URL"]
        UnquoteUrl["Unquote URL encoding"]
        SanitizeWin1["Call sanitize_windows_file_path()"]
    end
    
    subgraph "sanitize_windows_file_path()"
        CheckExists2["Check if path exists"]
        DropLeadingSlash["Drop leading / in /C:/"]
        ConvertWSL["Convert to WSL path<br/>/mnt/c/..."]
        ReplaceSlash["Replace / with \\"]
    end
    
    Input --> CheckExists1
    CheckExists1 -->|exists| Return1["Return original path"]
    CheckExists1 -->|not exists| ParseFileUrl
    ParseFileUrl --> UnquoteUrl
    UnquoteUrl --> SanitizeWin1
    
    SanitizeWin1 --> CheckExists2
    CheckExists2 -->|exists| Return2["Return path"]
    CheckExists2 -->|not exists| DropLeadingSlash
    DropLeadingSlash --> CheckExists2
    DropLeadingSlash --> ConvertWSL
    ConvertWSL --> CheckExists2
    ConvertWSL --> ReplaceSlash
    ReplaceSlash --> CheckExists2
    ReplaceSlash --> Return3["Return path<br/>(may not exist)"]
```

**Diagram: Path Sanitization Decision Tree**

**Key Features:**
- **Chrome file:// URL handling**: [qwen_agent/utils/utils.py:144-155]()
  - Parses `file:///C:/path` URLs
  - URL-decodes percent-encoded characters
  - Delegates to Windows path handler

- **Windows path normalization**: [qwen_agent/utils/utils.py:158-181]()
  - Drops leading `/` from paths like `/C:/Users`
  - Converts Windows paths to WSL format (`C:/path` → `/mnt/c/path`)
  - Replaces forward slashes with backslashes for native Windows
  - Tests existence at each transformation step

| Platform | Input | Sanitized Output |
|----------|-------|------------------|
| Native Windows | `/C:/Users/file.txt` | `C:\Users\file.txt` |
| WSL | `C:/Users/file.txt` | `/mnt/c/Users/file.txt` |
| Linux/macOS | `/home/user/file.txt` | `/home/user/file.txt` |
| Chrome Extension | `file:///C:/Users/file.txt` | Platform-dependent |

Sources: [qwen_agent/utils/utils.py:144-181]()

### URL Detection and Download

The `is_http_url()` function provides simple URL detection:

```python
# [qwen_agent/utils/utils.py:130-133]()
def is_http_url(path_or_url: str) -> bool:
    if path_or_url.startswith('https://') or path_or_url.startswith('http://'):
        return True
    return False
```

The `save_url_to_local_work_dir()` function downloads both HTTP URLs and local files to a working directory:

```mermaid
sequenceDiagram
    participant Caller
    participant SaveUrl as "save_url_to_local_work_dir()"
    participant PathUtils as "Path Utilities"
    participant HTTP as "requests.get()"
    participant FS as "File System"
    
    Caller->>SaveUrl: url, save_dir, save_filename
    SaveUrl->>SaveUrl: Generate filename from URL if needed
    SaveUrl->>FS: Check if target already exists
    FS-->>SaveUrl: exists
    SaveUrl->>FS: Remove existing file
    
    alt HTTP URL
        SaveUrl->>HTTP: GET with User-Agent header
        HTTP-->>SaveUrl: response (status 200)
        SaveUrl->>FS: Write response.content
    else Local File
        SaveUrl->>PathUtils: sanitize_chrome_file_path()
        PathUtils-->>SaveUrl: normalized path
        SaveUrl->>FS: shutil.copy()
    end
    
    SaveUrl-->>Caller: new_path
```

**Diagram: File Download Process**

**Implementation Details:**
- [qwen_agent/utils/utils.py:184-208]() - Download implementation
- Generates filename from URL if not provided using `get_basename_from_url()`
- Removes existing file before downloading to avoid conflicts
- Uses custom User-Agent header for HTTP requests
- Handles local files via `shutil.copy()` with path sanitization
- Logs download time for performance monitoring

Sources: [qwen_agent/utils/utils.py:130-133](), [qwen_agent/utils/utils.py:184-208]()

## File Type Detection

The framework provides a sophisticated file type detection system that handles both local files and remote URLs:

```mermaid
graph TB
    Input["get_file_type(path)"]
    ExtractExt["Extract extension from basename"]
    CheckSpecial{"Extension in<br/>[pdf, docx, pptx,<br/>csv, tsv, xlsx, xls]?"}
    ReturnExt1["Return extension"]
    
    CheckHttp{"is_http_url()?"}
    
    subgraph "HTTP URL Path"
        HeadReq["HEAD request to URL"]
        CheckContentType{"Content-Type header"}
        ReturnPdf["Return 'pdf'"]
        ReturnDocx["Return 'docx'"]
        ReturnHtml1["Return 'html'<br/>(default)"]
    end
    
    subgraph "Local File Path"
        ReadFile["read_text_from_file()"]
        CheckHtmlTags{"contains_html_tags()?"}
        ReturnHtml2["Return 'html'"]
        ReturnTxt["Return 'txt'"]
    end
    
    Input --> ExtractExt
    ExtractExt --> CheckSpecial
    CheckSpecial -->|Yes| ReturnExt1
    CheckSpecial -->|No| CheckHttp
    
    CheckHttp -->|Yes| HeadReq
    HeadReq --> CheckContentType
    CheckContentType -->|application/pdf| ReturnPdf
    CheckContentType -->|application/msword| ReturnDocx
    CheckContentType -->|other| ReturnHtml1
    
    CheckHttp -->|No| ReadFile
    ReadFile --> CheckHtmlTags
    CheckHtmlTags -->|Yes| ReturnHtml2
    CheckHtmlTags -->|No| ReturnTxt
```

**Diagram: File Type Detection Logic**

### Supported File Types

The `get_file_type()` function returns one of these literal types:

| Return Value | Description | Detection Method |
|--------------|-------------|------------------|
| `'pdf'` | PDF document | Extension or Content-Type header |
| `'docx'` | Word document | Extension or Content-Type header |
| `'pptx'` | PowerPoint presentation | Extension only |
| `'csv'` | Comma-separated values | Extension only |
| `'tsv'` | Tab-separated values | Extension only |
| `'xlsx'` | Excel spreadsheet | Extension only |
| `'xls'` | Legacy Excel format | Extension only |
| `'html'` | HTML document | Content-Type or tag detection |
| `'txt'` | Plain text | Default for local files |
| `'unk'` | Unknown type | Fallback |

**Extension-Based Detection**: [qwen_agent/utils/utils.py:243-246]()
- Extracts extension from basename using `get_basename_from_url()`
- Checks against list of specially supported file types
- Returns immediately if match found

**HTTP Content-Type Detection**: [qwen_agent/utils/utils.py:248-259]()
- Performs HEAD request to get Content-Type header
- Maps `application/pdf` → `'pdf'`
- Maps `application/msword` → `'docx'`
- Defaults to `'html'` for other HTTP URLs

**HTML Tag Detection**: [qwen_agent/utils/utils.py:228-230](), [qwen_agent/utils/utils.py:261-271]()
- For local files, reads content and checks for HTML tags
- Uses regex pattern: `r'<(p|span|div|li|html|script)[^>]*?'`
- Returns `'html'` if tags found, otherwise `'txt'`

Sources: [qwen_agent/utils/utils.py:228-271]()

### Additional Detection Utilities

**Image Detection**: [qwen_agent/utils/utils.py:136-141]()
```python
def is_image(path_or_url: str) -> bool:
    filename = get_basename_from_url(path_or_url).lower()
    for ext in ['jpg', 'jpeg', 'png', 'webp']:
        if filename.endswith(ext):
            return True
    return False
```

**URL Extraction**: [qwen_agent/utils/utils.py:274-283]()
- `extract_urls()`: Finds all HTTP/HTTPS URLs in text using regex `r'https?://\S+'`
- `extract_markdown_urls()`: Extracts URLs from markdown link syntax `[text](url)` using pattern `r'!?\[[^\]]*\]\(([^\)]+)\)'`

Sources: [qwen_agent/utils/utils.py:136-141](), [qwen_agent/utils/utils.py:274-283]()

## Media Encoding and Decoding

The framework provides base64 encoding/decoding for multimodal content, enabling LLMs to process images, audio, and video:

### Image Operations

```mermaid
graph LR
    subgraph "Image Encoding Pipeline"
        ImageFile["Image File"]
        LoadPIL["PIL.Image.open()"]
        CheckResize{"max_short_side_length > 0<br/>and size > max?"}
        ResizeOp["resize_image()<br/>Maintain aspect ratio"]
        ConvertRGB["Convert to RGB"]
        SaveJPEG["Save to BytesIO as JPEG"]
        Base64Enc["base64.b64encode()"]
        DataURL["data:image/jpeg;base64,..."]
    end
    
    subgraph "Image Decoding Pipeline"
        Base64Str["Base64 String"]
        Base64Dec["base64.b64decode()"]
        BytesIOLoad["BytesIO(bytes)"]
        PILOpen["PIL.Image.open()"]
        ImageObj["PIL Image Object"]
    end
    
    ImageFile --> LoadPIL
    LoadPIL --> CheckResize
    CheckResize -->|Yes| ResizeOp
    CheckResize -->|No| ConvertRGB
    ResizeOp --> ConvertRGB
    ConvertRGB --> SaveJPEG
    SaveJPEG --> Base64Enc
    Base64Enc --> DataURL
    
    Base64Str --> Base64Dec
    Base64Dec --> BytesIOLoad
    BytesIOLoad --> PILOpen
    PILOpen --> ImageObj
```

**Diagram: Image Encoding and Decoding Pipeline**

**Image Encoding**: [qwen_agent/utils/utils.py:553-565]()
- Loads image using PIL (Pillow)
- Optional resizing based on `max_short_side_length` parameter
- Always converts to RGB mode (removes alpha channel)
- Saves as JPEG format to BytesIO buffer
- Returns data URL: `data:image/jpeg;base64,{encoded_data}`

**Image Resizing**: [qwen_agent/utils/utils.py:585-599]()
- Maintains aspect ratio by resizing shortest side to target length
- Uses `Image.Resampling.BILINEAR` for smooth results
- Calculates new dimensions proportionally

**Image Decoding**: [qwen_agent/utils/utils.py:578-582]()
- Accepts both bytes and string base64 input
- Decodes base64 to bytes
- Loads into PIL Image object via BytesIO

| Function | Input | Output | Use Case |
|----------|-------|--------|----------|
| `encode_image_as_base64()` | File path, optional max size | Data URL string | Sending images to vision LLMs |
| `resize_image()` | PIL Image, target size | Resized PIL Image | Reducing image size before encoding |
| `load_image_from_base64()` | Base64 string/bytes | PIL Image | Decoding LLM-generated images |

Sources: [qwen_agent/utils/utils.py:553-599]()

### Audio and Video Operations

**Audio Encoding**: [qwen_agent/utils/utils.py:568-570]()
```python
def encode_audio_as_base64(path: str) -> str:
    with open(path, 'rb') as audio_file:
        return 'data:;base64,' + base64.b64encode(audio_file.read()).decode('utf-8')
```

**Video Encoding**: [qwen_agent/utils/utils.py:573-575]()
```python
def encode_video_as_base64(path: str) -> str:
    with open(path, 'rb') as video_file:
        return 'data:;base64,' + base64.b64encode(video_file.read()).decode('utf-8')
```

**Audio Decoding**: [qwen_agent/utils/utils.py:445-448]()
```python
def save_audio_to_file(base_64: str, file_name: str):
    wav_bytes = base64.b64decode(base_64)
    audio_np = np.frombuffer(wav_bytes, dtype=np.int16)
    sf.write(file_name, audio_np, samplerate=24000)
```

```mermaid
graph LR
    subgraph "Audio/Video Encoding"
        AVFile["Audio/Video File"]
        ReadBinary["Read as binary"]
        Base64EncAV["base64.b64encode()"]
        DataURLAV["data:;base64,..."]
    end
    
    subgraph "Audio Decoding"
        Base64Audio["Base64 String"]
        DecodeAudio["base64.b64decode()"]
        NumpyArray["np.frombuffer()<br/>dtype=np.int16"]
        WriteWav["soundfile.write()<br/>samplerate=24000"]
        WavFile["WAV File"]
    end
    
    AVFile --> ReadBinary
    ReadBinary --> Base64EncAV
    Base64EncAV --> DataURLAV
    
    Base64Audio --> DecodeAudio
    DecodeAudio --> NumpyArray
    NumpyArray --> WriteWav
    WriteWav --> WavFile
```

**Diagram: Audio and Video Encoding/Decoding**

**Key Differences from Images:**
- Audio/video files are encoded without any processing (no resizing)
- Audio decoding assumes 16-bit PCM format at 24kHz sample rate
- Video currently has no decoding function (encode-only)
- Data URL prefix is simpler: `data:;base64,` (no MIME type specified)

Sources: [qwen_agent/utils/utils.py:445-448](), [qwen_agent/utils/utils.py:568-575]()

## File I/O Operations

### Text File Operations

The framework provides text file reading with automatic encoding detection:

```mermaid
graph TD
    ReadCall["read_text_from_file(path)"]
    TryUTF8["Try UTF-8 encoding"]
    UTF8Success{"Success?"}
    ReturnUTF8["Return content"]
    
    UseCharset["charset_normalizer.from_path()"]
    DetectBest["results.best()"]
    ReturnBest["Return str(best)"]
    
    ReadCall --> TryUTF8
    TryUTF8 --> UTF8Success
    UTF8Success -->|Yes| ReturnUTF8
    UTF8Success -->|No - UnicodeDecodeError| UseCharset
    UseCharset --> DetectBest
    DetectBest --> ReturnBest
```

**Diagram: Text File Reading with Encoding Detection**

**Reading**: [qwen_agent/utils/utils.py:216-225]()
- First attempts UTF-8 decoding
- On `UnicodeDecodeError`, falls back to `charset_normalizer`
- Automatically detects correct encoding from file content
- Returns decoded text as string

**Writing**: [qwen_agent/utils/utils.py:211-213]()
- Always writes as UTF-8
- Simple wrapper around file open with explicit encoding

```python
# Example usage pattern:
content = read_text_from_file('/path/to/file.txt')  # Auto-detects encoding
save_text_to_file('/path/to/output.txt', processed_content)  # UTF-8
```

Sources: [qwen_agent/utils/utils.py:211-225]()

## Integration with Message System

The file utilities integrate tightly with the Message schema (see [Message Schema & Data Models](#5.1)):

```mermaid
graph TB
    subgraph "User Input"
        UserMsg["Message with files"]
        FileList["List of file paths/URLs"]
    end
    
    subgraph "File Processing"
        DetectType["get_file_type()"]
        IsUrl["is_http_url()"]
        Download["save_url_to_local_work_dir()"]
        DetectImage["is_image()"]
    end
    
    subgraph "Content Encoding"
        EncodeImg["encode_image_as_base64()"]
        EncodeAud["encode_audio_as_base64()"]
        EncodeVid["encode_video_as_base64()"]
    end
    
    subgraph "Message Content"
        ContentItem["ContentItem<br/>(image/audio/video/file)"]
        MultimodalMsg["Multimodal Message"]
    end
    
    UserMsg --> FileList
    FileList --> IsUrl
    IsUrl -->|Yes| Download
    IsUrl -->|No| DetectType
    Download --> DetectType
    
    DetectType --> DetectImage
    DetectImage -->|image| EncodeImg
    DetectType -->|audio| EncodeAud
    DetectType -->|video| EncodeVid
    
    EncodeImg --> ContentItem
    EncodeAud --> ContentItem
    EncodeVid --> ContentItem
    DetectType -->|other| ContentItem
    
    ContentItem --> MultimodalMsg
```

**Diagram: File Utilities Integration with Message Processing**

**Key Integration Points:**

1. **File Upload Handling**: [qwen_agent/utils/utils.py:329-424]()
   - `format_as_multimodal_message()` processes file attachments
   - Separates different content types (text, image, audio, video, file)
   - Adds upload info text like `(Uploaded ![image](filename.jpg))`

2. **File Extraction**: [qwen_agent/utils/utils.py:465-484]()
   - `extract_files_from_messages()` collects all file references
   - `extract_images_from_messages()` specifically extracts image paths
   - Used by tools that need file access

3. **Basename in Upload Info**: [qwen_agent/utils/utils.py:373]()
   - Uses `get_basename_from_url()` to show user-friendly filenames
   - Example: `https://example.com/path/to/image.jpg` → `![image](image.jpg)`

**Usage Pattern:**
```python
# Tools receive file paths and need to process them
file_path = message.content[0].file
file_type = get_file_type(file_path)

if is_http_url(file_path):
    local_path = save_url_to_local_work_dir(file_path, work_dir)
else:
    local_path = sanitize_chrome_file_path(file_path)

# Then encode for LLM if needed
if is_image(local_path):
    encoded = encode_image_as_base64(local_path, max_short_side_length=1080)
```

Sources: [qwen_agent/utils/utils.py:329-484]()

## Cross-Platform Considerations

The file utilities handle several platform-specific challenges:

| Platform | Challenge | Solution | Implementation |
|----------|-----------|----------|----------------|
| Windows | Backslashes in paths | Convert `\` to `/` for URL parsing | [qwen_agent/utils/utils.py:111-113]() |
| Windows | Leading `/` in `/C:/` | Drop leading slash when needed | [qwen_agent/utils/utils.py:165-168]() |
| WSL | Windows paths on Linux | Convert `C:/path` to `/mnt/c/path` | [qwen_agent/utils/utils.py:171-174]() |
| Native Windows | Forward slashes | Convert `/` to `\` | [qwen_agent/utils/utils.py:177-179]() |
| Chrome Extension | `file:///` URLs | Parse and unquote URL encoding | [qwen_agent/utils/utils.py:149-153]() |
| HTTP URLs | URL encoding | Use `urllib.parse.unquote()` | [qwen_agent/utils/utils.py:120]() |

**Testing Strategy:**
- All path sanitization functions check `os.path.exists()` at each transformation step
- Return original path if it exists as-is
- Try multiple transformations until a valid path is found
- Return best effort path even if none exist (for error messages)

Sources: [qwen_agent/utils/utils.py:110-181]()

## Summary

The file operations and content handling system provides a robust foundation for working with files across different platforms and sources:

| Component | Key Functions | Purpose |
|-----------|---------------|---------|
| Path Utilities | `get_basename_from_url()`, `sanitize_chrome_file_path()`, `sanitize_windows_file_path()` | Cross-platform path normalization |
| URL Handling | `is_http_url()`, `save_url_to_local_work_dir()` | URL detection and downloading |
| Type Detection | `get_file_type()`, `is_image()`, `contains_html_tags()` | Identify file types from various sources |
| Media Encoding | `encode_image_as_base64()`, `encode_audio_as_base64()`, `encode_video_as_base64()` | Convert media to LLM-compatible format |
| Media Decoding | `load_image_from_base64()`, `save_audio_to_file()`, `resize_image()` | Process LLM outputs and resize images |
| File I/O | `read_text_from_file()`, `save_text_to_file()` | Text reading with encoding detection |

These utilities are used throughout the framework by:
- **Tools** (BaseToolWithFileAccess) to download and process file attachments
- **Message processors** to format multimodal content for LLMs
- **Document parsers** (DocParser) to handle various file types
- **Server components** to manage browser extension file uploads

Sources: [qwen_agent/utils/utils.py:1-627]()

---

# Page: Tokenization

# Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/utils/qwen.tiktoken](qwen_agent/utils/qwen.tiktoken)
- [qwen_agent/utils/tokenization_qwen.py](qwen_agent/utils/tokenization_qwen.py)

</details>



This document describes the tokenization system in Qwen-Agent, which converts text into tokens and manages special tokens for structured interactions. The primary implementation is the `QWenTokenizer` class that uses the `tiktoken` library for byte-pair encoding.

For message structure and content handling, see [Message Schema & Data Models](#5.1). For truncation strategies used in LLM integration, see [LLM Abstraction Layer](#3.1).

---

## Purpose and Architecture

The tokenization system serves three primary functions:
1. **Text-to-token conversion**: Converting strings to token sequences and vice versa
2. **Special token management**: Handling structured dialogue markers like `<|im_start|>` and `<|im_end|>`
3. **Token counting and truncation**: Managing context length by counting and truncating text to fit within model limits

The system is built on `tiktoken`, a fast BPE tokenizer implementation, and provides a singleton instance accessible throughout the codebase.

### Tokenization Architecture

```mermaid
graph TB
    subgraph "Core Components"
        QWenTokenizer["QWenTokenizer<br/>qwen_agent/utils/tokenization_qwen.py"]
        tiktoken["tiktoken.Encoding<br/>Underlying BPE Engine"]
        vocab["qwen.tiktoken<br/>Vocabulary File"]
    end
    
    subgraph "Token Vocabulary"
        mergeable["mergeable_ranks<br/>Dict[bytes, int]<br/>Base vocabulary"]
        special["special_tokens<br/>Dict[str, int]<br/>Special markers"]
        decoder["decoder<br/>Dict[int, bytes|str]<br/>Reverse mapping"]
    end
    
    subgraph "Special Tokens"
        endoftext["ENDOFTEXT<br/>&lt;|endoftext|&gt;<br/>ID: 151643"]
        imstart["IMSTART<br/>&lt;|im_start|&gt;<br/>ID: 151644"]
        imend["IMEND<br/>&lt;|im_end|&gt;<br/>ID: 151645"]
        extras["EXTRAS<br/>&lt;|extra_0|&gt; to &lt;|extra_204|&gt;<br/>IDs: 151646-151847"]
    end
    
    subgraph "Public API"
        tokenize["tokenize(text)<br/>→ List[bytes|str]"]
        encode["encode(text)<br/>→ List[int]"]
        decode["_decode(token_ids)<br/>→ str"]
        count["count_tokens(text)<br/>→ int"]
        truncate["truncate(text, max_token)<br/>→ str"]
    end
    
    vocab -->|_load_tiktoken_bpe| mergeable
    mergeable --> QWenTokenizer
    special --> QWenTokenizer
    QWenTokenizer --> decoder
    QWenTokenizer --> tiktoken
    
    endoftext --> special
    imstart --> special
    imend --> special
    extras --> special
    
    QWenTokenizer --> tokenize
    QWenTokenizer --> encode
    QWenTokenizer --> decode
    QWenTokenizer --> count
    QWenTokenizer --> truncate
```

**Sources:** [qwen_agent/utils/tokenization_qwen.py:1-247]()

---

## QWenTokenizer Class

The `QWenTokenizer` class provides the main tokenization interface. It loads vocabulary from a `qwen.tiktoken` file and wraps a `tiktoken.Encoding` instance for efficient BPE tokenization.

### Initialization and Vocabulary Loading

```mermaid
sequenceDiagram
    participant Init as "__init__"
    participant Loader as "_load_tiktoken_bpe"
    participant File as "qwen.tiktoken"
    participant TikToken as "tiktoken.Encoding"
    
    Init->>Loader: vocab_file path
    Loader->>File: read binary content
    File-->>Loader: base64-encoded ranks
    Loader-->>Init: mergeable_ranks Dict[bytes, int]
    
    Init->>Init: Create special_tokens from SPECIAL_TOKENS
    
    opt extra_vocab_file provided
        Init->>Loader: extra_vocab_file
        Loader-->>Init: extra_mergeable_ranks
        Init->>Init: Merge extra tokens (skip duplicates)
    end
    
    Init->>TikToken: Create Encoding(name, pat_str, mergeable_ranks, special_tokens)
    TikToken-->>Init: tokenizer instance
    
    Init->>Init: Build decoder = inverse of (mergeable_ranks + special_tokens)
    Init->>Init: Set eod_id, im_start_id, im_end_id
```

**Sources:** [qwen_agent/utils/tokenization_qwen.py:62-111]()

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `mergeable_ranks` | `Dict[bytes, int]` | Base vocabulary mapping byte sequences to token IDs |
| `special_tokens` | `Dict[str, int]` | Special token strings mapped to reserved IDs (151643+) |
| `decoder` | `Dict[int, bytes\|str]` | Reverse mapping from token IDs to tokens |
| `tokenizer` | `tiktoken.Encoding` | Underlying tiktoken BPE engine |
| `eod_id` | `int` | End-of-document token ID (same as `eot_token`) |
| `im_start_id` | `int` | Instruction marker start token ID (151644) |
| `im_end_id` | `int` | Instruction marker end token ID (151645) |
| `errors` | `str` | UTF-8 decoding error handling strategy (default: `'replace'`) |

**Sources:** [qwen_agent/utils/tokenization_qwen.py:76-110]()

---

## Special Tokens

Qwen-Agent uses special tokens to structure conversation flows and mark semantic boundaries. These tokens are reserved and encoded/decoded separately from regular text.

### Special Token Definitions

```mermaid
graph LR
    subgraph "Core Special Tokens"
        ENDOFTEXT["ENDOFTEXT<br/>'&lt;|endoftext|&gt;'<br/>Token ID: 151643"]
        IMSTART["IMSTART<br/>'&lt;|im_start|&gt;'<br/>Token ID: 151644"]
        IMEND["IMEND<br/>'&lt;|im_end|&gt;'<br/>Token ID: 151645"]
    end
    
    subgraph "Extended Special Tokens"
        EXTRAS["EXTRAS (205 tokens)<br/>'&lt;|extra_0|&gt;' to '&lt;|extra_204|&gt;'<br/>Token IDs: 151646-151847"]
    end
    
    subgraph "Usage Context"
        EOD["End of Document<br/>Marks completion"]
        IM_MARKERS["Instruction Markers<br/>Wraps role messages:<br/>&lt;|im_start|&gt;role\\ncontent&lt;|im_end|&gt;"]
        FUTURE["Reserved for<br/>Future Extensions"]
    end
    
    ENDOFTEXT -.usage.-> EOD
    IMSTART -.usage.-> IM_MARKERS
    IMEND -.usage.-> IM_MARKERS
    EXTRAS -.usage.-> FUTURE
```

**Constant Definitions:**
- `SPECIAL_START_ID = 151643`: Starting ID for all special tokens
- `SPECIAL_TOKENS`: Tuple of 208 `(id, token_string)` pairs
- `SPECIAL_TOKENS_SET`: Set of all special token strings for fast lookup
- `PAT_STR`: Regex pattern for token splitting (handles contractions, Unicode categories, whitespace)

**Sources:** [qwen_agent/utils/tokenization_qwen.py:28-46]()

---

## Encoding and Decoding

The tokenizer provides multiple methods for converting between text and tokens at different abstraction levels.

### Encoding Flow

```mermaid
flowchart TD
    Input["Input Text<br/>(str)"]
    
    subgraph "tokenize() method"
        Normalize["Unicode Normalization<br/>unicodedata.normalize('NFC', text)"]
        TikEncode["tiktoken.encode()<br/>allowed_special, disallowed_special"]
        ToTokens["Map IDs to token surfaces<br/>decoder[token_id]"]
    end
    
    subgraph "encode() method"
        CallTokenize["Call tokenize()"]
        ConvertIDs["convert_tokens_to_ids()"]
    end
    
    TokenList["List[bytes|str]<br/>Token surfaces"]
    IDList["List[int]<br/>Token IDs"]
    
    Input --> Normalize
    Normalize --> TikEncode
    TikEncode --> ToTokens
    ToTokens --> TokenList
    
    Input --> CallTokenize
    CallTokenize --> ConvertIDs
    ConvertIDs --> IDList
```

**Methods:**

| Method | Input | Output | Description |
|--------|-------|--------|-------------|
| `tokenize(text, allowed_special, disallowed_special)` | `str` | `List[bytes\|str]` | Converts text to token surface forms |
| `encode(text)` | `str` | `List[int]` | Converts text to token IDs (calls `tokenize` → `convert_tokens_to_ids`) |
| `count_tokens(text)` | `str` | `int` | Returns number of tokens (length of `tokenize` result) |

**Parameters:**
- `allowed_special`: Surface forms of special tokens to encode in regular text (default: `'all'`)
- `disallowed_special`: Special tokens that should trigger errors if found (default: `()`)

**Sources:** [qwen_agent/utils/tokenization_qwen.py:149-219]()

### Decoding Flow

```mermaid
flowchart TD
    Input["Token IDs<br/>int | List[int]"]
    
    CheckInt["isinstance(token_ids, int)?"]
    WrapList["Wrap in list: [token_ids]"]
    
    SkipSpecial["skip_special_tokens?"]
    FilterIDs["Filter out IDs >= eod_id<br/>[i for i in token_ids if i < eod_id]"]
    
    TikDecode["tiktoken.decode(token_ids, errors)"]
    
    Output["Decoded Text<br/>(str)"]
    
    Input --> CheckInt
    CheckInt -->|Yes| WrapList
    CheckInt -->|No| SkipSpecial
    WrapList --> SkipSpecial
    
    SkipSpecial -->|Yes| FilterIDs
    SkipSpecial -->|No| TikDecode
    FilterIDs --> TikDecode
    TikDecode --> Output
```

**Method:**
- `_decode(token_ids, skip_special_tokens=False, errors=None)`: Converts token IDs back to text
  - Handles single int or list of ints
  - Optionally filters out special tokens (ID >= `eod_id`)
  - Uses specified error handling strategy for malformed UTF-8

**Helper Method:**
- `convert_tokens_to_string(tokens)`: Converts token surface forms (bytes/str mix) to string
  - Accumulates byte sequences, decodes to UTF-8 when encountering string tokens
  - Handles mixed bytes/str token lists gracefully

**Sources:** [qwen_agent/utils/tokenization_qwen.py:179-213]()

---

## Truncation Strategies

The `truncate` method intelligently reduces text to fit within token limits, supporting both simple truncation and bidirectional truncation with ellipsis.

### Truncation Logic

```mermaid
flowchart TD
    Input["truncate(text, max_token,<br/>start_token=0,<br/>keep_both_sides=False)"]
    
    Tokenize["Tokenize text:<br/>token_list = tokenize(text)[start_token:]"]
    
    CheckLen["len(token_list) <= max_token?"]
    ReturnFull["Return full text:<br/>convert_tokens_to_string(token_list)"]
    
    CheckMode["keep_both_sides?"]
    
    subgraph "Simple Truncation"
        TruncLeft["token_list = token_list[:max_token]"]
    end
    
    subgraph "Bidirectional Truncation"
        EllipsisTokens["Tokenize ellipsis: '...'<br/>ellipsis_len tokens"]
        CalcAvail["available = max_token - ellipsis_len"]
        CheckAvail["available <= 0?"]
        Degenerate["Return token_list[:max_token]<br/>(no space for ellipsis)"]
        Split["left_len = available // 2<br/>right_len = available - left_len"]
        Combine["token_list[:left_len] +<br/>ellipsis_tokens +<br/>token_list[-right_len:]"]
    end
    
    Convert["convert_tokens_to_string(token_list)"]
    Output["Truncated Text"]
    
    Input --> Tokenize
    Tokenize --> CheckLen
    CheckLen -->|Yes| ReturnFull
    CheckLen -->|No| CheckMode
    
    CheckMode -->|No| TruncLeft
    TruncLeft --> Convert
    
    CheckMode -->|Yes| EllipsisTokens
    EllipsisTokens --> CalcAvail
    CalcAvail --> CheckAvail
    CheckAvail -->|Yes| Degenerate
    CheckAvail -->|No| Split
    Split --> Combine
    Combine --> Convert
    Degenerate --> Convert
    
    Convert --> Output
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | `str` | - | Input text to truncate |
| `max_token` | `int` | - | Maximum number of tokens to keep |
| `start_token` | `int` | `0` | Number of initial tokens to skip before truncation |
| `keep_both_sides` | `bool` | `False` | If `True`, keeps beginning and end with ellipsis in middle |

**Truncation Modes:**

1. **Simple Truncation** (`keep_both_sides=False`):
   - Keeps first `max_token` tokens
   - Discards remainder
   - Use case: Truncating context from the end

2. **Bidirectional Truncation** (`keep_both_sides=True`):
   - Splits budget between beginning and end
   - Inserts `"..."` (tokenized) in the middle
   - Formula: `left_len = (max_token - len("...")) // 2`, `right_len = remainder`
   - Use case: Preserving both context start and recent information

**Sources:** [qwen_agent/utils/tokenization_qwen.py:221-239]()

---

## Global Tokenizer Instance

The module provides a singleton `tokenizer` instance for convenient access throughout the codebase.

### Singleton Pattern

```mermaid
graph TB
    Module["qwen_agent/utils/tokenization_qwen.py"]
    
    VocabFile["Path(__file__).resolve().parent /<br/>'qwen.tiktoken'"]
    
    Singleton["tokenizer = QWenTokenizer(vocab_file)<br/>Module-level singleton"]
    
    Helper["count_tokens(text: str) -> int<br/>Helper function"]
    
    Consumers["Consumers:<br/>- LLM classes<br/>- Message processing<br/>- Tools"]
    
    Module --> VocabFile
    VocabFile --> Singleton
    Singleton --> Helper
    Singleton --> Consumers
    Helper --> Consumers
```

**Module-Level API:**

```python
# Global tokenizer instance
tokenizer = QWenTokenizer(Path(__file__).resolve().parent / 'qwen.tiktoken')

# Helper function
def count_tokens(text: str) -> int:
    return tokenizer.count_tokens(text)
```

**Usage Pattern:**
```python
from qwen_agent.utils.tokenization_qwen import tokenizer, count_tokens

# Count tokens in text
num_tokens = count_tokens("Hello, world!")

# Access tokenizer methods
tokens = tokenizer.tokenize("Hello, world!")
token_ids = tokenizer.encode("Hello, world!")
truncated = tokenizer.truncate(long_text, max_token=100)
```

**Sources:** [qwen_agent/utils/tokenization_qwen.py:242-246]()

---

## Serialization Support

The `QWenTokenizer` class implements custom pickle serialization to handle the non-Python-native `tiktoken.Encoding` object.

### Pickle Implementation

```mermaid
flowchart LR
    subgraph "Serialization (__getstate__)"
        Original["QWenTokenizer<br/>instance"]
        CopyState["state = __dict__.copy()"]
        RemoveTokenizer["del state['tokenizer']"]
        PickledState["Pickled state<br/>(without tokenizer)"]
    end
    
    subgraph "Deserialization (__setstate__)"
        LoadState["Load pickled state"]
        UpdateDict["__dict__.update(state)"]
        RebuildTokenizer["Rebuild tiktoken.Encoding<br/>from mergeable_ranks<br/>and special_tokens"]
        RestoredInstance["QWenTokenizer<br/>instance"]
    end
    
    Original --> CopyState
    CopyState --> RemoveTokenizer
    RemoveTokenizer --> PickledState
    
    PickledState --> LoadState
    LoadState --> UpdateDict
    UpdateDict --> RebuildTokenizer
    RebuildTokenizer --> RestoredInstance
```

**Rationale:**
- The `tiktoken.Encoding` object is implemented in Rust and cannot be directly pickled
- During serialization, the `tokenizer` attribute is excluded from state
- During deserialization, the `tiktoken.Encoding` object is reconstructed from vocabulary dictionaries
- This allows `QWenTokenizer` instances to be pickled for multiprocessing or caching

**Sources:** [qwen_agent/utils/tokenization_qwen.py:112-127]()

---

## Integration Points

The tokenization system integrates with other Qwen-Agent components:

| Component | Usage | Location |
|-----------|-------|----------|
| **LLM Classes** | Token counting for context management and truncation | [LLM Abstraction Layer](#3.1) |
| **Message Processing** | Special token insertion for chat templates | [Message Processing Utilities](#5.2) |
| **Tools** | Token-aware content truncation for tool responses | [Tool Framework](#4.1) |
| **RAG System** | Chunk size calculation and text splitting | [Document Processing & RAG Tools](#4.3) |

**Token Counting in LLM Classes:**
- Used in `BaseChatModel._preprocess_messages` to determine truncation needs
- Helps enforce `max_input_tokens` limits
- Special tokens (`im_start_id`, `im_end_id`) count toward total

**Chat Template Application:**
- Special tokens wrap each message: `<|im_start|>{role}\n{content}<|im_end|>\n`
- Tokenizer's special token IDs are used to construct formatted conversations
- See message formatting in chat model implementations

**Sources:** [qwen_agent/utils/tokenization_qwen.py:1-247]()

---

# Page: Server & Web UI

# Server & Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/memory/memory.py](qwen_agent/memory/memory.py)
- [qwen_agent/tools/storage.py](qwen_agent/tools/storage.py)
- [qwen_server/assistant_server.py](qwen_server/assistant_server.py)
- [qwen_server/database_server.py](qwen_server/database_server.py)
- [qwen_server/workstation_server.py](qwen_server/workstation_server.py)

</details>



## Purpose and Scope

This document describes the BrowserQwen server infrastructure, which provides web-based interfaces for interacting with Qwen agents. The system consists of three cooperating servers that enable document-based question answering, content generation, and code interpretation through browser-based UIs.

For information about the agent implementations used by these servers, see [Agent System](#2). For details about the Memory component and RAG processing, see [Assistant & RAG System](#2.3).

## Architecture Overview

The BrowserQwen application employs a three-server architecture where each server serves a distinct purpose:

```mermaid
graph TB
    subgraph "Browser Environment"
        BrowserExt["Browser Extension<br/>(Chrome/Firefox)"]
        UserBrowser["User Browser"]
    end
    
    subgraph "Workstation Server<br/>qwen_server/workstation_server.py"
        WSGradio["Gradio App<br/>port: workstation_port"]
        WSEditor["Editor Tab<br/>ArticleAgent"]
        WSChat["Chat Tab<br/>Assistant/ReActChat"]
        WSPure["Pure Chat Tab<br/>get_chat_model"]
    end
    
    subgraph "Assistant Server<br/>qwen_server/assistant_server.py"
        ASGradio["Gradio App<br/>port: app_in_browser_port"]
        ASAssistant["Assistant Agent<br/>In-page QA"]
    end
    
    subgraph "Database Server<br/>qwen_server/database_server.py"
        DBFastAPI["FastAPI App<br/>port: fast_api_port"]
        DBEndpoint["/endpoint<br/>POST handler"]
        DBMemory["Memory Agent<br/>File Processing"]
    end
    
    subgraph "Shared Storage<br/>work_space_root/"
        MetaFile["meta_data.jsonl<br/>Browsing metadata"]
        HistoryDir["history/<br/>Chat histories"]
        PopupCache["popup_url.jsonl<br/>Current URL cache"]
    end
    
    BrowserExt -->|"POST /endpoint<br/>task: cache"| DBEndpoint
    UserBrowser -->|"Access UI"| WSGradio
    UserBrowser -->|"Access UI"| ASGradio
    
    WSGradio --> WSEditor
    WSGradio --> WSChat
    WSGradio --> WSPure
    
    WSChat -->|"Read checked files"| MetaFile
    WSEditor -->|"Read checked files"| MetaFile
    
    ASAssistant -->|"Read current page"| PopupCache
    ASAssistant -->|"Read/Write history"| HistoryDir
    
    DBEndpoint --> DBMemory
    DBMemory -->|"Process files<br/>Cache results"| MetaFile
    DBMemory -->|"Clear history"| HistoryDir
    
    WSGradio -.->|"CORS allowed"| DBFastAPI
```

**Sources:** [qwen_server/workstation_server.py:1-618](), [qwen_server/assistant_server.py:1-152](), [qwen_server/database_server.py:1-140]()

### Server Components

| Server | Technology | Port Configuration | Primary Purpose |
|--------|-----------|-------------------|-----------------|
| Workstation | Gradio | `server_config.server.workstation_port` | Main editing and chat interface with browsing history integration |
| Assistant | Gradio | `server_config.server.app_in_browser_port` | In-browser popup for page-specific Q&A |
| Database | FastAPI | `server_config.server.fast_api_port` | Background caching service for browser extension |

**Sources:** [qwen_server/workstation_server.py:37-39](), [qwen_server/assistant_server.py:35-38](), [qwen_server/database_server.py:39-41]()

## Configuration and Initialization

All three servers read from a shared configuration file `server_config.json` located in the `qwen_server/` directory. This configuration is parsed into a `GlobalConfig` object that defines:

- Server hostnames and ports (`server.server_host`, `server.workstation_port`, etc.)
- LLM configuration (`server.llm`, `server.api_key`, `server.model_server`)
- Path configurations (`path.work_space_root`, `path.download_root`, `path.code_interpreter_ws`)
- Operational parameters (`server.max_days`, `server.max_ref_token`)

**Sources:** [qwen_server/workstation_server.py:36-48](), [qwen_server/database_server.py:38-41](), [qwen_server/assistant_server.py:35-47]()

## Server Interaction Flow

The following diagram shows how data flows between servers and storage during typical operations:

```mermaid
sequenceDiagram
    participant BrowserExt as "Browser Extension"
    participant DB as "Database Server<br/>FastAPI"
    participant MemAgent as "Memory Agent<br/>mem.run()"
    participant Storage as "File System<br/>meta_data.jsonl<br/>history/"
    participant WS as "Workstation Server<br/>Gradio"
    participant AS as "Assistant Server<br/>Gradio"
    
    Note over BrowserExt,Storage: Page Caching Flow
    BrowserExt->>DB: POST /endpoint<br/>{task: 'cache', url, content}
    DB->>Storage: save_browsing_meta_data(url, '[CACHING]')
    DB->>Storage: save_history(None, url)<br/>Clear old history
    DB->>MemAgent: mem.run([{role: 'user', content: [{file: url}]}])
    MemAgent->>MemAgent: Parse document<br/>Index chunks<br/>Generate embeddings
    MemAgent-->>DB: Processing complete
    DB->>Storage: save_browsing_meta_data(url, title)
    
    Note over WS,Storage: Workstation Query Flow
    WS->>Storage: read_meta_data_by_condition(checked=True)
    Storage-->>WS: List of checked URLs
    WS->>WS: Assistant.run(messages + checked files)
    WS->>Storage: Update app_global_para['messages']
    
    Note over AS,Storage: In-Browser Assistant Flow
    AS->>Storage: Read popup_url.jsonl
    Storage-->>AS: Current page URL
    AS->>AS: Assistant.run([{file: page_url}])
    AS->>Storage: save_history(history, page_url)
```

**Sources:** [qwen_server/database_server.py:91-113](), [qwen_server/workstation_server.py:284-309](), [qwen_server/assistant_server.py:87-107]()

## Workstation Server Components

The Workstation Server ([qwen_server/workstation_server.py]()) provides the main user interface with three distinct tabs:

### Tab Structure

```mermaid
graph LR
    subgraph "Gradio Demo (workstation_server.py)"
        BrowserList["Browsing History Panel<br/>update_browser_list()"]
        
        subgraph "Editor Tab (default-tab)"
            EditArea["edit_area<br/>Textbox (30 lines)"]
            ContinueBtn["Continue Button<br/>generate()"]
            CmdArea["cmd_area<br/>Inner Thought Display"]
            MarkdownOut["Markdown/HTML/Raw Output"]
        end
        
        subgraph "Chat Tab (chat-tab)"
            ChatBot["mgr.Chatbot<br/>height=680"]
            FileUpload["file_btn<br/>UploadButton"]
            PluginDropdown["plug_bt<br/>[CI_OPTION, DOC_OPTION]"]
            ChatInput["chat_txt<br/>Textbox"]
        end
        
        subgraph "Pure Chat Tab (pure-chat-tab)"
            PureChatBot["pure_chatbot<br/>mgr.Chatbot"]
            PureChatInput["chat_txt<br/>Textbox"]
        end
    end
    
    BrowserList -.->|"Read checked files"| EditArea
    BrowserList -.->|"Read checked files"| ChatBot
    
    EditArea --> ContinueBtn
    ContinueBtn -->|"Route by flags"| CmdArea
    CmdArea -->|"format_generate()"| MarkdownOut
    
    ChatInput --> ChatBot
    FileUpload -->|"add_file()"| ChatBot
    PluginDropdown -->|"CI_OPTION vs DOC_OPTION"| ChatBot
```

**Sources:** [qwen_server/workstation_server.py:405-617]()

### Agent Routing in Editor Tab

The Editor tab uses special command flags to route requests to different agents:

| Flag | Pattern | Agent Used | Purpose |
|------|---------|-----------|---------|
| `/code` | `/code + query` | `ReActChat(function_list=['code_interpreter'])` | Execute Python code in sandbox |
| `/plug` | `/plug + query` | `ReActChat(function_list=['code_interpreter', 'image_gen'])` | Use multiple plugins |
| `/title` | `/title + content` | `ArticleAgent(full_article=True)` | Generate complete article with planning |
| (none) | Regular text | `ArticleAgent(full_article=False)` | Continue writing based on context |

**Sources:** [qwen_server/workstation_server.py:323-384](), [qwen_server/workstation_server.py:61-63]()

### Chat Tab Operation Modes

The Chat tab supports two operation modes controlled by the `plug_bt` dropdown ([qwen_server/workstation_server.py:543-548]()):

**Document QA Mode** (`DOC_OPTION`):
- Uses `Assistant` agent with RAG capabilities
- Automatically includes all checked files from browsing history
- Implementation: [qwen_server/workstation_server.py:284-309]()

**Code Interpreter Mode** (`CI_OPTION`):
- Uses `ReActChat` agent with `code_interpreter` tool
- Supports file upload for data analysis
- Only sends uploaded file on first upload (`is_first_upload` flag)
- Implementation: [qwen_server/workstation_server.py:245-282]()

**Sources:** [qwen_server/workstation_server.py:189-196](), [qwen_server/workstation_server.py:245-309]()

## Database Server Architecture

The Database Server provides a REST API for the browser extension and manages file caching through the Memory component:

```mermaid
graph TB
    subgraph "FastAPI Application (database_server.py)"
        Endpoint["/endpoint POST handler<br/>web_listening()"]
        
        subgraph "Task Handlers"
            ChangeCheckbox["change_checkbox_state()<br/>Toggle file selection"]
            CachePage["cache_page()<br/>Process & cache file"]
            UpdatePopURL["update_pop_url()<br/>Set current page"]
        end
        
        CORSMiddleware["CORS Middleware<br/>allow_origins: workstation_port"]
        StaticFiles["StaticFiles Mount<br/>/static → code_interpreter_ws"]
    end
    
    subgraph "Storage Layer"
        MetaJSON["meta_data.jsonl<br/>Per-URL metadata<br/>{url, title, checked}"]
        HistoryJSON["history/<url_hash>.json<br/>Chat history per page"]
        PopupJSON["popup_url.jsonl<br/>Current browser URL"]
    end
    
    subgraph "Processing"
        MemoryAgent["Memory Agent<br/>mem = Memory()"]
        Multiprocessing["multiprocessing.Process<br/>Async caching"]
    end
    
    Endpoint -->|"task: 'change_checkbox'"| ChangeCheckbox
    Endpoint -->|"task: 'cache'"| CachePage
    Endpoint -->|"task: 'pop_url'"| UpdatePopURL
    
    ChangeCheckbox --> MetaJSON
    UpdatePopURL --> PopupJSON
    
    CachePage --> Multiprocessing
    Multiprocessing --> MemoryAgent
    MemoryAgent -->|"Parse & index"| MetaJSON
    MemoryAgent -->|"Clear old history"| HistoryJSON
    
    CORSMiddleware -.->|"Allow requests from"| Endpoint
```

**Sources:** [qwen_server/database_server.py:46-140]()

### Endpoint Task Types

The `/endpoint` POST handler ([qwen_server/database_server.py:115-133]()) processes three task types:

1. **`change_checkbox`**: Toggles the `checked` state for a URL in `meta_data.jsonl`
   - Handler: `change_checkbox_state(key)` [qwen_server/database_server.py:82-88]()
   - Used when user checks/unchecks files in browsing history

2. **`cache`**: Processes and caches a webpage or document
   - Handler: `cache_page(**kwargs)` spawned in separate process [qwen_server/database_server.py:91-113]()
   - Saves page content if provided, runs Memory agent to parse and index
   - Updates metadata from `[CACHING]` to actual title after processing

3. **`pop_url`**: Updates the current browser page URL
   - Handler: `update_pop_url(url)` [qwen_server/database_server.py:71-79]()
   - Writes to `popup_url.jsonl` for Assistant Server to read

**Sources:** [qwen_server/database_server.py:71-133]()

### CORS Configuration

The Database Server configures CORS to allow requests from the Workstation Server:

```python
origins = [
    'http://127.0.0.1:' + str(server_config.server.workstation_port),
    'http://localhost:' + str(server_config.server.workstation_port),
    'http://0.0.0.0:' + str(server_config.server.workstation_port),
    'http://' + get_local_ip() + ':' + str(server_config.server.workstation_port),
]
```

This enables cross-origin communication for operations like updating the browsing history display.

**Sources:** [qwen_server/database_server.py:48-62]()

## Assistant Server (In-Browser)

The Assistant Server ([qwen_server/assistant_server.py]()) provides a lightweight chat interface designed to be embedded in browser popups:

```mermaid
graph TB
    subgraph "Gradio Interface (assistant_server.py)"
        ChatbotUI["gr.Chatbot<br/>height=480<br/>Avatar: Qwen"]
        TextInput["txt: Textbox<br/>'Chat with Qwen...'"]
        Buttons["Buttons: Clear, Stop, Retry"]
    end
    
    subgraph "Core Functions"
        AddText["add_text(history, text)<br/>Append user message"]
        BotFunc["bot(history)<br/>Main response logic"]
        SetURL["set_url()<br/>Read popup_url.jsonl"]
        InitChatbot["init_chatbot()<br/>Load saved history"]
        ClearSession["clear_session()<br/>Clear history"]
    end
    
    subgraph "Storage Access"
        PopupCache["popup_url.jsonl<br/>Current page URL"]
        MetaData["meta_data.jsonl<br/>Check if page cached"]
        HistoryFiles["history/<url_hash>.json<br/>Per-page chat history"]
    end
    
    subgraph "Agent"
        AssistantAgent["Assistant(llm=llm_config)<br/>Global instance"]
    end
    
    TextInput -->|"submit"| AddText
    AddText --> BotFunc
    BotFunc --> SetURL
    SetURL --> PopupCache
    BotFunc --> AssistantAgent
    AssistantAgent -->|"messages=[{text, file: page_url}]"| BotFunc
    BotFunc --> HistoryFiles
    
    ChatbotUI -->|"demo.load"| InitChatbot
    InitChatbot --> PopupCache
    InitChatbot --> MetaData
    InitChatbot --> HistoryFiles
    
    Buttons --> ClearSession
    ClearSession --> HistoryFiles
```

**Sources:** [qwen_server/assistant_server.py:1-152]()

### Session Initialization Flow

When the Assistant popup opens, it executes the following initialization sequence:

1. **Load Current URL**: `set_url()` reads the last entry from `popup_url.jsonl` ([qwen_server/assistant_server.py:75-84]())
2. **Check Cache Status**: `read_meta_data_by_condition()` verifies the page is processed ([qwen_server/assistant_server.py:112]())
3. **Load Chat History**: `read_history()` retrieves previous conversation for this URL ([qwen_server/assistant_server.py:119]())

Status messages displayed:
- Not cached: "Please add this page to Qwen's Reading List first!"
- Caching in progress: "Please reopen later, Qwen is analyzing this page..."
- Ready: Load and display chat history

**Sources:** [qwen_server/assistant_server.py:109-120]()

### Response Generation

The `bot()` function handles message generation ([qwen_server/assistant_server.py:87-107]()):

```python
def bot(history):
    page_url = set_url()  # Get current page URL
    messages = [{'role': 'user', 'content': [{'text': history[-1][0]}, {'file': page_url}]}]
    response = assistant.run(messages=messages, max_ref_token=server_config.server.max_ref_token)
    # Stream response updates to history
    for rsp in response:
        if rsp:
            history[-1][1] = rsp[-1]['content']
            yield history
    save_history(history, page_url, history_dir)  # Persist conversation
```

Each query automatically includes the current page as a file attachment, enabling the Assistant to answer questions about the page content using RAG.

**Sources:** [qwen_server/assistant_server.py:87-107]()

## Storage and Metadata Management

The three servers share several JSON/JSONL files for coordination:

### File Structure

| File | Format | Purpose | Primary Writers | Primary Readers |
|------|--------|---------|----------------|-----------------|
| `meta_data.jsonl` | JSONL | URL metadata with `{url, title, checked, time}` | Database Server | All servers |
| `history/<url_hash>.json` | JSON | Chat history per URL | Assistant/Database Servers | Assistant Server |
| `popup_url.jsonl` | JSONL | Current browser tab URL | Database Server | Assistant Server |

**Sources:** [qwen_server/workstation_server.py:70](), [qwen_server/database_server.py:66-68](), [qwen_server/assistant_server.py:55-57]()

### Metadata Schema

The `meta_data.jsonl` file stores one JSON object per line with the following structure:

```json
{
  "url": "file:///path/to/document.pdf",
  "title": "document.pdf",
  "checked": true,
  "time": "2024-01-15"
}
```

The `checked` field determines whether the file is included in Workstation queries. Users toggle this through the browsing history checkbox UI, which triggers the `change_checkbox` endpoint.

**Sources:** [qwen_server/database_server.py:82-88](), [qwen_server/workstation_server.py:154-170]()

## Global State Management

### Workstation Server State

The Workstation Server maintains application state in `app_global_para` dictionary ([qwen_server/workstation_server.py:49-57]()):

```python
app_global_para = {
    'time': [str(datetime.date.today()), str(datetime.date.today())],  # Date range filter
    'messages': [],  # Chat tab conversation history
    'last_turn_msg_id': [],  # Indices for retry/undo
    'is_first_upload': True,  # Code interpreter file upload state
    'uploaded_ci_file': '',  # Path to uploaded file for CI
    'pure_messages': [],  # Pure chat tab conversation
    'pure_last_turn_msg_id': [],  # Pure chat retry indices
}
```

This global state enables:
- Date-based filtering of browsing history
- Conversation history tracking across tabs
- Retry/undo functionality via message index tracking
- File upload state management for code interpreter

**Sources:** [qwen_server/workstation_server.py:49-57](), [qwen_server/workstation_server.py:95-114]()

## Memory Agent Integration

Both Database and Workstation servers instantiate the Memory agent for file processing:

**Database Server** ([qwen_server/database_server.py:44]()):
```python
mem = Memory()  # Used for caching browser pages
```

**Workstation Server** ([qwen_server/workstation_server.py:131]()):
```python
mem = Memory()  # Used for ad-hoc file uploads in Chat tab
```

The Memory agent processes files by:
1. Parsing documents using `doc_parser` tool
2. Chunking content based on `parser_page_size`
3. Indexing chunks for retrieval
4. Returning processed content for RAG queries

See [Assistant & RAG System](#2.3) for detailed Memory component behavior.

**Sources:** [qwen_server/database_server.py:44](), [qwen_server/workstation_server.py:131](), [qwen_agent/memory/memory.py:32-155]()

---

# Page: Server Architecture

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/memory/memory.py](qwen_agent/memory/memory.py)
- [qwen_agent/tools/base.py](qwen_agent/tools/base.py)
- [qwen_agent/tools/code_interpreter.py](qwen_agent/tools/code_interpreter.py)
- [qwen_agent/tools/storage.py](qwen_agent/tools/storage.py)
- [qwen_server/assistant_server.py](qwen_server/assistant_server.py)
- [qwen_server/database_server.py](qwen_server/database_server.py)
- [qwen_server/workstation_server.py](qwen_server/workstation_server.py)
- [run_server.py](run_server.py)

</details>



This document describes the BrowserQwen server architecture, a three-server system that provides a web-based interface for document-assisted writing and chat capabilities. The architecture consists of a Workstation server (main editing UI), an Assistant server (in-browser helper), and a Database server (caching and history management).

For information about the Gradio UI components themselves, see [Gradio Web Interface](#6.2). For the database caching and Memory agent integration, see [Database & Caching Services](#6.3).

## System Overview

BrowserQwen employs a **multi-process, multi-server architecture** where three separate Python processes run concurrently, each serving a distinct purpose:

```mermaid
graph TB
    subgraph RunServer["run_server.py (Orchestrator)"]
        MainProcess["Main Process"]
    end
    
    subgraph Servers["Server Processes"]
        WS["workstation_server.py<br/>Gradio on :7864"]
        AS["assistant_server.py<br/>Gradio on :7863"]
        DB["database_server.py<br/>FastAPI on :7865"]
    end
    
    subgraph External["External Clients"]
        Browser["Web Browser"]
        Extension["Chrome/Firefox Extension"]
    end
    
    subgraph SharedFS["Shared File System"]
        WorkSpace["work_space_root/"]
        MetaData["meta_data.jsonl"]
        History["history/"]
        CodeWS["ci_workspace/"]
    end
    
    MainProcess -->|"subprocess.Popen"| WS
    MainProcess -->|"subprocess.Popen"| AS
    MainProcess -->|"subprocess.Popen"| DB
    
    Browser -->|"HTTP :7864"| WS
    Browser -->|"HTTP :7863"| AS
    Extension -->|"POST /endpoint"| DB
    
    WS -->|"CORS HTTP :7865"| DB
    AS -->|"Read files"| SharedFS
    WS -->|"Read/Write files"| SharedFS
    DB -->|"Write files"| SharedFS
    
    DB -->|"Memory.run()"| MemAgent["Memory Agent<br/>for RAG processing"]
```

**Sources:** [run_server.py:1-159](), [qwen_server/workstation_server.py:1-619](), [qwen_server/assistant_server.py:1-152](), [qwen_server/database_server.py:1-140]()

### Server Roles

| Server | Port (Default) | Technology | Primary Purpose |
|--------|----------------|------------|-----------------|
| Workstation | 7864 | Gradio | Creative writing workspace with Editor, Chat, and Pure Chat tabs |
| Assistant | 7863 | Gradio | In-browser popup assistant for quick Q&A on current webpage |
| Database | 7865 | FastAPI | Backend API for caching pages, managing metadata, serving static files |

## Server Orchestration

The `run_server.py` script is the entry point that orchestrates all three servers:

```mermaid
sequenceDiagram
    participant User
    participant RunServer as run_server.py
    participant Config as server_config.json
    participant Servers as Subprocesses
    
    User->>RunServer: python run_server.py --llm qwen-plus
    RunServer->>Config: Read & update configuration
    RunServer->>RunServer: Create work directories
    RunServer->>RunServer: Set environment variables<br/>M6_CODE_INTERPRETER_WORK_DIR<br/>M6_CODE_INTERPRETER_STATIC_URL
    
    par Start all servers
        RunServer->>Servers: subprocess.Popen(database_server.py)
        RunServer->>Servers: subprocess.Popen(workstation_server.py)
        RunServer->>Servers: subprocess.Popen(assistant_server.py)
    end
    
    RunServer->>RunServer: Register signal handlers<br/>(SIGINT, SIGTERM)
    RunServer->>RunServer: Wait for all processes
    
    Note over RunServer,Servers: On shutdown signal
    RunServer->>Servers: Terminate all processes
```

**Sources:** [run_server.py:97-155]()

### Configuration Management

The orchestrator accepts command-line arguments and updates the shared `server_config.json`:

**Command-Line Arguments:**
- `--model_server` / `-m`: Model service URL or "dashscope" (default: `dashscope`)
- `--api_key` / `-k`: API key for the model service
- `--llm` / `-l`: Model name (default: `qwen-plus`)
- `--server_host` / `-s`: Server host address (default: `127.0.0.1`)
- `--max_ref_token` / `-t`: Token limit for RAG references (default: `4000`)
- `--workstation_port` / `-w`: Workstation server port (default: `7864`)

The configuration is written to `qwen_server/server_config.json` and read by all three servers at startup.

**Sources:** [run_server.py:26-94]()

### Environment Variables

Two critical environment variables are set by the orchestrator for the Code Interpreter tool:

```python
# Working directory for code execution
os.environ['M6_CODE_INTERPRETER_WORK_DIR'] = code_interpreter_work_dir

# Static file server URL for serving generated images
os.environ['M6_CODE_INTERPRETER_STATIC_URL'] = f'http://{static_url}:{fast_api_port}/static'
```

**Sources:** [run_server.py:108-122]()

## Workstation Server

The Workstation server (`workstation_server.py`) is the primary user interface, built with Gradio. It provides three distinct tabs for different interaction modes.

```mermaid
graph TB
    subgraph WorkstationUI["Workstation Gradio Interface :7864"]
        EditorTab["Editor Tab<br/>(Continue writing)"]
        ChatTab["Chat Tab<br/>(Document QA + Code)"]
        PureChatTab["Pure Chat Tab<br/>(No history)"]
    end
    
    subgraph AgentRouting["Agent Routing Logic"]
        EditorRouter{{"Route based on<br/>special commands"}}
        ChatRouter{{"Route based on<br/>plugin selection"}}
    end
    
    subgraph Agents["Agent Instances"]
        ArticleAgent["ArticleAgent<br/>(Writing assistant)"]
        AssistantAgent["Assistant<br/>(RAG Q&A)"]
        ReActAgent["ReActChat<br/>(Code interpreter)"]
        LLMDirect["BaseChatModel<br/>(Direct chat)"]
    end
    
    subgraph Storage["File System"]
        MetaFile["meta_data.jsonl"]
        WorkDir["work_space_root/"]
    end
    
    EditorTab --> EditorRouter
    EditorRouter -->|"/title + content"| ArticleAgent
    EditorRouter -->|"/code + content"| ReActAgent
    EditorRouter -->|"/plug + content"| ReActAgent
    EditorRouter -->|"default"| ArticleAgent
    
    ChatTab --> ChatRouter
    ChatRouter -->|"DOC_OPTION"| AssistantAgent
    ChatRouter -->|"CI_OPTION"| ReActAgent
    
    PureChatTab --> LLMDirect
    
    AssistantAgent --> MetaFile
    ArticleAgent --> MetaFile
    ArticleAgent --> WorkDir
    ReActAgent --> WorkDir
```

**Sources:** [qwen_server/workstation_server.py:405-617]()

### Editor Tab Agent Routing

The Editor tab detects special command flags in the input to route to different agents:

| Command Pattern | Agent | Behavior |
|----------------|-------|----------|
| `/title + content` | `ArticleAgent` | Full article generation with planning (`full_article=True`) |
| `/code + content` | `ReActChat` | Code interpreter with forced tool usage |
| `/plug + content` | `ReActChat` | Code interpreter + image generation plugins |
| Default (no flag) | `ArticleAgent` | Continue writing mode (`full_article=False`) |

**Implementation:**

```python
def generate(context):
    sp_query = get_last_one_line_context(context)
    if CODE_FLAG in sp_query:  # /code
        func_assistant = ReActChat(function_list=['code_interpreter'], llm=llm_config)
        # ... force code_interpreter usage
    elif PLUGIN_FLAG in sp_query:  # /plug
        func_assistant = ReActChat(function_list=['code_interpreter', 'image_gen'], llm=llm_config)
        # ...
    else:  # Default: continue writing or /title
        writing_assistant = ArticleAgent(llm=llm_config)
        # ...
```

**Sources:** [qwen_server/workstation_server.py:323-384]()

### Chat Tab Plugin Selection

The Chat tab provides a dropdown for selecting between two modes:

- **`DOC_OPTION` ("Document QA")**: Uses `Assistant` agent with RAG, retrieves checked files from `meta_data.jsonl`
- **`CI_OPTION` ("Code Interpreter")**: Uses `ReActChat` with `code_interpreter` function, supports file upload

**Sources:** [qwen_server/workstation_server.py:245-309](), [qwen_server/workstation_server.py:514-569]()

### Browsing History Integration

The workstation reads browsing history from `meta_data.jsonl` to provide context for writing and Q&A:

```python
def update_browser_list():
    br_list = read_meta_data_by_condition(meta_file, time_limit=app_global_para['time'])
    # Generates HTML checkboxes for each browsing record
    # User can check/uncheck which pages to include
```

Selected pages are injected into the agent's context:

```python
for record in read_meta_data_by_condition(meta_file, time_limit=app_global_para['time'], checked=True):
    content.append({'file': record['url']})
```

**Sources:** [qwen_server/workstation_server.py:153-170](), [qwen_server/workstation_server.py:284-293]()

### Global State Management

The workstation maintains conversation state in `app_global_para`:

```python
app_global_para = {
    'time': [str(datetime.date.today()), str(datetime.date.today())],
    'messages': [],  # Chat tab history
    'last_turn_msg_id': [],  # For undo functionality
    'is_first_upload': True,
    'uploaded_ci_file': '',
    'pure_messages': [],  # Pure Chat tab history
    'pure_last_turn_msg_id': [],
}
```

**Sources:** [qwen_server/workstation_server.py:49-57]()

## Assistant Server

The Assistant server (`assistant_server.py`) provides a lightweight, single-page chat interface designed for browser extension integration.

```mermaid
graph LR
    subgraph BrowserExt["Browser Extension"]
        Popup["Popup Window"]
    end
    
    subgraph AssistantServer["assistant_server.py :7863"]
        GradioUI["Gradio Chatbot UI"]
        URLReader["set_url() function"]
    end
    
    subgraph FileSystem["Shared Storage"]
        PopupURL["popup_url.jsonl<br/>(Last accessed URL)"]
        History["history/<br/>(Per-page chat history)"]
        MetaData["meta_data.jsonl<br/>(RAG cache status)"]
    end
    
    subgraph Agent["Agent"]
        AssistantAgent["Assistant<br/>(RAG-enabled Q&A)"]
    end
    
    Popup -->|"Opens iframe"| GradioUI
    GradioUI -->|"demo.load()"| URLReader
    URLReader -->|"Read latest"| PopupURL
    
    GradioUI -->|"User query"| AssistantAgent
    AssistantAgent -->|"RAG query with<br/>current page file"| AssistantAgent
    
    AssistantAgent -->|"Read cache"| MetaData
    GradioUI -->|"Save/load"| History
```

**Sources:** [qwen_server/assistant_server.py:1-152]()

### Pop-Up URL Mechanism

The Assistant server uses a simple file-based mechanism to determine which webpage the user is currently viewing:

1. Browser extension writes current URL to `popup_url.jsonl` via Database server
2. Assistant server reads the latest entry on page load:

```python
def set_url():
    lines = []
    for line in jsonlines.open(cache_file_popup_url):
        lines.append(line)
    logger.info('The current access page is: ' + lines[-1]['url'])
    return lines[-1]['url']
```

3. Every query includes this URL as a file attachment:

```python
messages = [{'role': 'user', 'content': [{'text': history[-1][0]}, {'file': page_url}]}]
response = assistant.run(messages=messages, max_ref_token=server_config.server.max_ref_token)
```

**Sources:** [qwen_server/assistant_server.py:75-106]()

### Per-Page History Persistence

Chat history is saved per URL, allowing users to continue conversations when returning to the same page:

```python
def init_chatbot():
    page_url = set_url()
    response = read_meta_data_by_condition(meta_file, url=page_url)
    if response == '[CACHING]':
        gr.Info('Please reopen later, Qwen is analyzing this page...')
    else:
        return read_history(page_url, history_dir)  # Load previous chat
```

**Sources:** [qwen_server/assistant_server.py:109-125]()

## Database Server

The Database server (`database_server.py`) is a FastAPI application providing backend services for caching, metadata management, and static file serving.

```mermaid
graph TB
    subgraph FastAPIServer["database_server.py :7865"]
        Endpoints["POST /endpoint<br/>(Main API)"]
        StaticMount["/static<br/>(StaticFiles)"]
        CORS["CORS Middleware"]
    end
    
    subgraph EndpointHandlers["Request Handlers"]
        ChangeCheckbox["change_checkbox_state()<br/>(Toggle file selection)"]
        CachePage["cache_page()<br/>(Process & store page)"]
        UpdatePopURL["update_pop_url()<br/>(Set current URL)"]
    end
    
    subgraph Processing["Background Processing"]
        MemAgent["Memory Agent<br/>mem.run()"]
        MultiProc["multiprocessing.Process"]
    end
    
    subgraph Storage["File System"]
        MetaFile["meta_data.jsonl<br/>(File metadata + status)"]
        HistoryDir["history/<br/>(Chat histories)"]
        DownloadRoot["download_root/<br/>(Cached pages)"]
        CodeWS["ci_workspace/<br/>(Code execution + images)"]
    end
    
    Endpoints -->|"task: cache"| CachePage
    Endpoints -->|"task: change_checkbox"| ChangeCheckbox
    Endpoints -->|"task: pop_url"| UpdatePopURL
    
    CachePage -->|"spawn background"| MultiProc
    MultiProc --> MemAgent
    MemAgent -->|"Parse + index"| MetaFile
    
    ChangeCheckbox --> MetaFile
    UpdatePopURL --> MetaFile
    CachePage --> DownloadRoot
    CachePage --> HistoryDir
    
    StaticMount --> CodeWS
    CORS -->|"Allow origins"| Endpoints
```

**Sources:** [qwen_server/database_server.py:1-140]()

### API Endpoints

The `/endpoint` route handles three request types via the `task` field:

**Endpoint: `POST /endpoint`**

```python
@app.post('/endpoint')
async def web_listening(request: Request):
    data = await request.json()
    msg_type = data['task']
    
    if msg_type == 'change_checkbox':
        rsp = change_checkbox_state(data['ckid'])
    elif msg_type == 'cache':
        cache_obj = multiprocessing.Process(target=cache_page, kwargs=data)
        cache_obj.start()
        rsp = 'caching'
    elif msg_type == 'pop_url':
        rsp = update_pop_url(data['url'])
```

**Sources:** [qwen_server/database_server.py:115-133]()

| Task | Purpose | Parameters | Response |
|------|---------|------------|----------|
| `change_checkbox` | Toggle file selection in browsing history | `ckid`: Checkbox ID | `{"result": "changed"}` |
| `cache` | Cache webpage content for RAG | `url`, `content` | `"caching"` (async) |
| `pop_url` | Update current URL for Assistant server | `url` | `"Update URL"` |

### Memory Agent Integration

When a page is cached, the Database server uses the `Memory` agent to process it:

```python
def cache_page(**kwargs):
    url = kwargs.get('url', '')
    page_content = kwargs.get('content', '')
    
    # Save raw content to file system
    save_text_to_file(url, page_content)
    save_browsing_meta_data(url, '[CACHING]', meta_file)
    
    # Process with Memory agent for RAG
    mem = Memory()
    *_, last = mem.run([{'role': 'user', 'content': [{'file': url}]}])
    
    # Update metadata with completion status
    title = get_basename_from_url(url)
    save_browsing_meta_data(url, title, meta_file)
```

The `Memory` agent (see [Assistant & RAG System](#2.3)) parses the document, chunks it, and indexes it for retrieval.

**Sources:** [qwen_server/database_server.py:91-113]()

### CORS Configuration

The Database server enables CORS to allow requests from the Workstation server running on a different port:

```python
origins = [
    'http://127.0.0.1:' + str(server_config.server.workstation_port),
    'http://localhost:' + str(server_config.server.workstation_port),
    'http://0.0.0.0:' + str(server_config.server.workstation_port),
    'http://' + get_local_ip() + ':' + str(server_config.server.workstation_port),
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)
```

**Sources:** [qwen_server/database_server.py:49-62]()

### Static File Serving

The Database server mounts the Code Interpreter workspace as static files:

```python
app.mount('/static', StaticFiles(directory=server_config.path.code_interpreter_ws), name='static')
```

This allows the Code Interpreter tool to serve generated images via URLs like:
`http://{host}:{fast_api_port}/static/{image_file}`

**Sources:** [qwen_server/database_server.py:64]()

## Inter-Server Communication

The three servers communicate through shared file system storage and HTTP requests:

```mermaid
graph TB
    subgraph Communication["Communication Patterns"]
        FileShared["Shared File System<br/>(Primary)"]
        HTTPReq["HTTP Requests<br/>(Secondary)"]
    end
    
    subgraph SharedFiles["Shared Files"]
        Config["server_config.json<br/>(Read by all)"]
        Meta["meta_data.jsonl<br/>(Written by DB, read by WS/AS)"]
        PopupURL["popup_url.jsonl<br/>(Written by DB, read by AS)"]
        Histories["history/<br/>(Written by AS, read by AS)"]
        Workspace["work_space_root/<br/>(Agent outputs)"]
    end
    
    subgraph HTTPComm["HTTP Communication"]
        WS_to_DB["Workstation → Database<br/>(CORS-enabled)"]
        Ext_to_DB["Browser Ext → Database<br/>(POST /endpoint)"]
    end
    
    FileShared --> Config
    FileShared --> Meta
    FileShared --> PopupURL
    FileShared --> Histories
    FileShared --> Workspace
    
    HTTPReq --> WS_to_DB
    HTTPReq --> Ext_to_DB
```

**Sources:** [qwen_server/database_server.py:46-62](), [qwen_server/workstation_server.py:153-170]()

### Shared Configuration

All three servers read from the same `server_config.json` file:

```python
# Each server does this at startup:
with open(Path(__file__).resolve().parent / 'server_config.json', 'r') as f:
    server_config = json.load(f)
    server_config = GlobalConfig(**server_config)
```

**Configuration Schema (`GlobalConfig`):**

```
GlobalConfig
├── server
│   ├── llm: str (model name)
│   ├── api_key: str
│   ├── model_server: str (base URL or "dashscope")
│   ├── server_host: str (e.g., "127.0.0.1")
│   ├── max_ref_token: int (default: 4000)
│   ├── max_days: int (browsing history retention)
│   ├── workstation_port: int (default: 7864)
│   ├── app_in_browser_port: int (default: 7863)
│   └── fast_api_port: int (default: 7865)
└── path
    ├── work_space_root: str (base directory)
    ├── download_root: str (cached pages)
    └── code_interpreter_ws: str (CI workspace)
```

**Sources:** [qwen_server/workstation_server.py:36-40](), [qwen_server/assistant_server.py:35-38](), [qwen_server/database_server.py:38-41]()

### Metadata File Format

The `meta_data.jsonl` file stores browsing history metadata:

```json
{
  "url": "https://example.com/page",
  "title": "Page Title",
  "checked": true,
  "timestamp": "2024-01-01T12:00:00"
}
```

- **Written by**: Database server (via `save_browsing_meta_data()`)
- **Read by**: Workstation server (for file selection), Assistant server (for cache status)

**Sources:** [qwen_server/database_server.py:99-112](), [qwen_server/workstation_server.py:154-169]()

## Deployment Configuration

### Port Allocation

The default port allocation ensures no conflicts:

| Service | Port | Configurable Via | Environment |
|---------|------|------------------|-------------|
| Workstation Gradio | 7864 | `--workstation_port` | User-facing |
| Assistant Gradio | 7863 | `server_config.json` | User-facing |
| Database FastAPI | 7865 | `server_config.json` | Internal/Extension |

### Directory Structure

The server creates the following directory structure:

```
{work_space_root}/
├── meta_data.jsonl          # Browsing history metadata
├── popup_url.jsonl          # Current page URL for Assistant
├── history/                 # Per-page chat histories
│   ├── {hash_of_url}/       # One directory per URL
│   │   └── history.json     # Conversation history
│   └── ...
└── {download_root}/         # Cached webpage content
    ├── {hash_of_url}/
    │   └── index.html       # Cached HTML
    └── ...

{code_interpreter_ws}/       # Code Interpreter workspace
├── {image}.png              # Generated images (served via /static)
├── kernel_connection_file_*.json
└── launch_kernel_*.py
```

**Sources:** [run_server.py:105-109](), [qwen_server/database_server.py:66-68]()

### Process Lifecycle

The orchestrator manages subprocess lifecycle with signal handlers:

```python
def signal_handler(sig_num, _frame):
    for v in servers.values():
        v.terminate()  # Graceful termination
    for k in list(servers.keys()):
        del servers[k]
    if sig_num == signal.SIGINT:
        raise KeyboardInterrupt()

append_signal_handler(signal.SIGINT, signal_handler)
append_signal_handler(signal.SIGTERM, signal_handler)

for p in list(servers.values()):
    p.wait()  # Block until all servers exit
```

**Sources:** [run_server.py:142-154]()

### Access URLs

After starting, the servers are accessible at:

- **Workstation**: `http://{server_host}:{workstation_port}` (default: `http://127.0.0.1:7864`)
- **Assistant**: `http://{server_host}:{app_in_browser_port}` (default: `http://127.0.0.1:7863`)
- **Database API**: `http://{server_host}:{fast_api_port}/endpoint` (default: `http://127.0.0.1:7865/endpoint`)
- **Static Files**: `http://{server_host}:{fast_api_port}/static/` (for Code Interpreter images)

**Sources:** [qwen_server/workstation_server.py:618](), [qwen_server/assistant_server.py:151](), [qwen_server/database_server.py:136-139]()

---

# Page: Gradio Web Interface

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/memory/memory.py](qwen_agent/memory/memory.py)
- [qwen_agent/tools/storage.py](qwen_agent/tools/storage.py)
- [qwen_server/assistant_server.py](qwen_server/assistant_server.py)
- [qwen_server/css/main.css](qwen_server/css/main.css)
- [qwen_server/database_server.py](qwen_server/database_server.py)
- [qwen_server/workstation_server.py](qwen_server/workstation_server.py)

</details>



This page documents the Gradio-based web interfaces provided by the BrowserQwen server system. There are two separate Gradio applications: the **Workstation Server** (main editing and chat interface) and the **Assistant Server** (browser extension integration). For information about the overall server architecture and inter-server communication, see [Server Architecture](#6.1). For details on the backend caching and metadata services, see [Database & Caching Services](#6.3).

## Workstation Server Overview

The Workstation Server is implemented in [qwen_server/workstation_server.py]() and provides the primary user interface for interacting with Qwen Agent. It launches on the configured `workstation_port` and offers three distinct functional tabs.

### Server Initialization

The server initializes by loading configuration from `server_config.json` and setting up global state:

```python
# Configuration loading
with open(Path(__file__).resolve().parent / 'server_config.json', 'r') as f:
    server_config = json.load(f)
    server_config = GlobalConfig(**server_config)

# Global application state
app_global_para = {
    'time': [str(datetime.date.today()), str(datetime.date.today())],
    'messages': [],
    'last_turn_msg_id': [],
    'is_first_upload': True,
    'uploaded_ci_file': '',
    'pure_messages': [],
    'pure_last_turn_msg_id': [],
}
```

The server maintains separate conversation histories for each tab (`messages` for Chat tab, `pure_messages` for Pure Chat tab) and tracks message IDs for deletion operations.

**Sources:** [qwen_server/workstation_server.py:36-57]()

### Tab 1: Editor

The Editor tab provides a content generation workspace with special command routing capabilities.

#### UI Components

| Component | Type | Purpose |
|-----------|------|---------|
| `edit_area` | Textbox (30 lines) | Main input area for content and commands |
| `cmd_area` | Textbox (10 lines) | Displays Qwen's internal reasoning |
| `md_out_area` | Markdown | Renders formatted output |
| `html_out_area` | HTML | Alternative HTML rendering |
| `text_out_area` | Textbox | Raw text output |
| `browser_list` | HTML | Displays selectable browsing history |
| `date1`, `date2` | Dropdown | Date range filter for browsing history |

#### Special Command Routing

The Editor uses special command flags in the input to route requests to different agents:

```mermaid
graph TB
    UserInput["User Input in edit_area"]
    GetLastLine["get_last_one_line_context()"]
    CheckFlag{Check Flag}
    
    CodeRoute["/code flag<br/>→ ReActChat<br/>code_interpreter"]
    PlugRoute["/plug flag<br/>→ ReActChat<br/>code_interpreter + image_gen"]
    TitleRoute["/title flag<br/>→ ArticleAgent<br/>full_article=True"]
    DefaultRoute["No flag<br/>→ ArticleAgent<br/>continue writing"]
    
    UserInput --> GetLastLine
    GetLastLine --> CheckFlag
    CheckFlag -->|"CODE_FLAG '/code'"| CodeRoute
    CheckFlag -->|"PLUGIN_FLAG '/plug'"| PlugRoute
    CheckFlag -->|"TITLE_FLAG '/title'"| TitleRoute
    CheckFlag -->|"No special flag"| DefaultRoute
    
    CodeRoute --> Generate["generate() function"]
    PlugRoute --> Generate
    TitleRoute --> Generate
    DefaultRoute --> Generate
```

The routing logic is implemented in the `generate()` function:

- **`/code` flag:** Routes to `ReActChat` with `code_interpreter` tool, appending a prompt to use the tool
- **`/plug` flag:** Routes to `ReActChat` with `code_interpreter` and `image_gen` tools
- **`/title` flag:** Routes to `ArticleAgent` with `full_article=True` for complete manuscript generation
- **No flag:** Routes to `ArticleAgent` for continuation writing

**Sources:** [qwen_server/workstation_server.py:323-384](), [qwen_server/workstation_server.py:61-63]()

#### Browsing History Integration

The Editor integrates with the browsing history system to provide context for content generation:

```mermaid
sequenceDiagram
    participant User
    participant DateDropdown as "Date Dropdowns"
    participant BrowserList as "browser_list HTML"
    participant MetaFile as "meta_data.jsonl"
    participant ArticleAgent
    
    User->>DateDropdown: Select date range
    DateDropdown->>app_global_para: Update time filter
    activate app_global_para
    app_global_para->>MetaFile: read_meta_data_by_condition()
    MetaFile-->>app_global_para: Filtered records
    app_global_para->>BrowserList: Render checkboxes
    deactivate app_global_para
    
    User->>BrowserList: Check/uncheck files
    Note over BrowserList: JavaScript updates state
    
    User->>ArticleAgent: Click Continue
    ArticleAgent->>MetaFile: Get checked files
    MetaFile-->>ArticleAgent: File URLs
    ArticleAgent->>ArticleAgent: Add files to content
```

When generating content, checked files are automatically included in the message:

```python
content = [{'text': sp_query_no_title}]
# checked files
for record in read_meta_data_by_condition(meta_file, time_limit=app_global_para['time'], checked=True):
    content.append({'file': record['url']})
```

**Sources:** [qwen_server/workstation_server.py:153-170](), [qwen_server/workstation_server.py:367-370](), [qwen_server/workstation_server.py:440-494]()

#### Output Formatting

The `format_generate()` function post-processes agent responses to extract and format the final output:

- If response contains `"> Writing Text:"`, extracts the writing portion
- If response contains `"Answer:"`, uses `output_beautify.format_answer()` for formatting
- Otherwise, appends raw response

**Sources:** [qwen_server/workstation_server.py:387-402]()

### Tab 2: Chat

The Chat tab provides an interactive Q&A interface with plugin support for document analysis and code execution.

#### UI Components and Flow

```mermaid
graph LR
    subgraph "Input Components"
        ChatInput["chat_txt Textbox"]
        FileBtn["file_btn UploadButton"]
        PlugDropdown["plug_bt Dropdown<br/>DOC_OPTION | CI_OPTION"]
        FilePath["hidden_file_path<br/>Display uploaded file"]
    end
    
    subgraph "Chatbot Display"
        Chatbot["mgr.Chatbot<br/>Height: 680px<br/>Avatar: Qwen"]
    end
    
    subgraph "Control Buttons"
        ClearBtn["chat_clr_bt Clear"]
        StopBtn["chat_stop_bt Stop"]
        AgainBtn["chat_re_bt Again"]
    end
    
    ChatInput --> Chatbot
    FileBtn --> FilePath
    PlugDropdown -.configures.-> FileBtn
    
    ClearBtn -.clears.-> Chatbot
    StopBtn -.cancels.-> Chatbot
    AgainBtn -.retries.-> Chatbot
```

#### Plugin Selection and Agent Routing

The `plug_bt` dropdown determines which agent handles the request:

| Plugin Option | Agent Used | Tools | File Handling |
|---------------|------------|-------|---------------|
| `DOC_OPTION` (Document QA) | `Assistant` | RAG retrieval | Files added to browsing history and used for RAG |
| `CI_OPTION` (Code Interpreter) | `ReActChat` | `code_interpreter` | File sent directly in first message, subsequent messages text-only |

The routing is implemented in the `bot()` function:

```python
if chosen_plug == CI_OPTION:  # use code interpreter
    if app_global_para['uploaded_ci_file'] and app_global_para['is_first_upload']:
        app_global_para['is_first_upload'] = False
        message = [{
            'role': 'user',
            'content': [{'text': history[-1][0].text}, {'file': app_global_para['uploaded_ci_file']}],
            'name': 'ci'
        }]
    else:
        message = [{'role': 'user', 'content': history[-1][0].text, 'name': 'ci'}]
    func_assistant = ReActChat(function_list=['code_interpreter'], llm=llm_config)
    response = func_assistant.run(messages=messages)
else:
    # Document QA mode
    content = [{'text': history[-1][0].text}]
    for record in read_meta_data_by_condition(meta_file, time_limit=app_global_para['time'], checked=True):
        content.append({'file': record['url']})
    qa_assistant = Assistant(llm=llm_config)
    response = qa_assistant.run(messages=messages, max_ref_token=server_config.server.max_ref_token)
```

**Sources:** [qwen_server/workstation_server.py:245-309](), [qwen_server/workstation_server.py:514-568]()

#### File Upload Workflow

```mermaid
sequenceDiagram
    participant User
    participant FileBtn as "file_btn"
    participant AddFile as "add_file()"
    participant Memory
    participant MetaFile as "meta_data.jsonl"
    participant BrowserList as "browser_list"
    
    User->>FileBtn: Upload file
    FileBtn->>AddFile: Trigger with file path
    
    alt Code Interpreter Mode
        AddFile->>app_global_para: Store in uploaded_ci_file
        AddFile->>app_global_para: Set is_first_upload = True
        AddFile-->>User: Display path
    else Document QA Mode
        AddFile->>AddFile: Check file type
        alt Supported type (pdf, docx, etc.)
            AddFile->>Memory: mem.run() to process file
            Memory-->>AddFile: Processing complete
            AddFile->>MetaFile: save_browsing_meta_data()
            AddFile->>BrowserList: update_browser_list()
            AddFile-->>User: Display path
        else Unsupported type
            AddFile-->>User: Show error message
        end
    end
```

The `add_file()` function handles file uploads differently based on the selected plugin:
- **Code Interpreter:** Stores file path in global state for immediate use
- **Document QA:** Processes file through Memory component and adds to browsing history

**Sources:** [qwen_server/workstation_server.py:117-139](), [qwen_server/workstation_server.py:561-562]()

#### Message History Management

The Chat tab maintains conversation history in `app_global_para['messages']` with message ID tracking:

- **`add_text()`**: Appends user message, clears last turn IDs, disables input
- **`bot()`**: Streams agent response, appends to history when complete
- **`chat_clear_last()`**: Deletes messages by IDs in `last_turn_msg_id` (for "Again" functionality)
- **`chat_clear()`**: Clears all messages and UI state
- **`keep_only_files_for_name()`**: Filters file content from messages not matching specified name tag

**Sources:** [qwen_server/workstation_server.py:73-76](), [qwen_server/workstation_server.py:105-114](), [qwen_server/workstation_server.py:226-242]()

### Tab 3: Pure Chat

The Pure Chat tab provides a minimal chat interface without any browsing history or file context.

#### Characteristics

- **No file support**: No upload button or file handling
- **No browsing history**: Does not integrate with the metadata system
- **Separate history**: Uses `pure_messages` in global state
- **Direct LLM interaction**: Calls `get_chat_model(llm_config).chat()` directly without agent wrappers

#### Implementation

The `pure_bot()` function handles interactions:

```python
def pure_bot(history):
    if not history:
        yield history
    else:
        history[-1][1] = ''
        message = [{'role': 'user', 'content': history[-1][0].text, 'name': 'pure_chat_user'}]
        try:
            llm = get_chat_model(llm_config)
            response = llm.chat(messages=app_global_para['pure_messages'] + message)
            rsp = []
            for rsp in response:
                if rsp:
                    history[-1][1] = rsp[-1]['content']
                    yield history
            
            # Record conversation history
            app_global_para['pure_last_turn_msg_id'].append(len(app_global_para['pure_messages']))
            app_global_para['pure_messages'].extend(message)
            app_global_para['pure_last_turn_msg_id'].append(len(app_global_para['pure_messages']))
            app_global_para['pure_messages'].extend(rsp)
```

This tab is useful for quick LLM interactions without the overhead of file processing or RAG retrieval.

**Sources:** [qwen_server/workstation_server.py:570-606](), [qwen_server/workstation_server.py:198-224]()

### Browsing History System

The workstation integrates a browsing history selection UI that spans across the page:

#### Date Range Selection

```mermaid
graph LR
    RefreshBtn["demo.load event"] --> RefreshDate["refresh_date()"]
    RefreshDate --> GenerateOptions["Generate date options<br/>from today to max_days back"]
    GenerateOptions --> UpdateDropdowns["Update date1, date2 dropdowns"]
    
    User["User changes date"] --> UpdatePara["update_app_global_para()"]
    UpdatePara --> app_global_para["app_global_para['time']"]
    app_global_para --> UpdateList["update_browser_list()"]
    UpdateList --> ClearChat["chat_clear()"]
```

The date range filter uses `server_config.server.max_days` to determine how many days of history to offer.

**Sources:** [qwen_server/workstation_server.py:147-150](), [qwen_server/workstation_server.py:608-616]()

#### Browsing List Display

The `update_browser_list()` function generates an HTML list with checkboxes:

```python
def update_browser_list():
    br_list = read_meta_data_by_condition(meta_file, time_limit=app_global_para['time'])
    if not br_list:
        return 'No browsing records'
    
    br_list = [[line['url'], line['title'], line['checked']] for line in br_list]
    
    res = '<ol>{bl}</ol>'
    bl = ''
    for i, x in enumerate(br_list):
        ck = '<input type="checkbox" class="custom-checkbox" id="ck-' + x[0] + '" '
        if x[2]:
            ck += 'checked>'
        else:
            ck += '>'
        bl += '<li>{checkbox}{title}<a href="{url}"> [url]</a></li>'.format(checkbox=ck, url=x[0], title=x[1])
    res = res.format(bl=bl)
    return res
```

Each checkbox has:
- **ID:** `ck-{url}` for JavaScript interaction
- **Class:** `custom-checkbox` for CSS styling
- **State:** Persisted in `meta_data.jsonl`
- **Label:** Document title with clickable URL

**Sources:** [qwen_server/workstation_server.py:153-170](), [qwen_server/css/main.css:49-63]()

### CSS and JavaScript Integration

The Gradio interface loads custom CSS and JavaScript:

```python
with open(Path(__file__).resolve().parent / 'css/main.css', 'r') as f:
    css = f.read()
with open(Path(__file__).resolve().parent / 'js/main.js', 'r') as f:
    js = f.read()

with gr.Blocks(css=css, js=js, theme='soft') as demo:
    # UI definition
```

Key CSS customizations:
- **`.custom-checkbox`**: Circular checkbox styling for browsing list [qwen_server/css/main.css:49-63]()
- **`.textbox_default textarea`**: Full-height textareas with custom sizing [qwen_server/css/main.css:73-83]()
- **`.token-counter`**: Positioning for token counters (commented out in current version) [qwen_server/css/main.css:116-134]()
- **Dark mode support**: Color overrides for dark theme [qwen_server/css/main.css:65-95]()

**Sources:** [qwen_server/workstation_server.py:65-68](), [qwen_server/workstation_server.py:405](), [qwen_server/css/main.css]()

## Assistant Server

The Assistant Server is a separate Gradio application specifically designed for browser extension integration, providing in-page Q&A functionality.

### Architecture

```mermaid
graph TB
    BrowserExt["Browser Extension"]
    PopupURL["popup_url.jsonl<br/>Current page URL"]
    AssistantUI["Gradio UI<br/>assistant_server.py"]
    HistoryFile["history/{hash}.json<br/>Page-specific chat"]
    MetaFile["meta_data.jsonl<br/>Cached pages"]
    MemAgent["Memory Agent<br/>RAG processing"]
    AssistantAgent["Assistant Agent<br/>QA with context"]
    
    BrowserExt -->|"Write current URL"| PopupURL
    AssistantUI -->|"Read on load"| PopupURL
    AssistantUI -->|"set_url()"| PopupURL
    AssistantUI -->|"Save/Load"| HistoryFile
    AssistantUI -->|"Check if cached"| MetaFile
    AssistantUI -->|"Query + page_url"| AssistantAgent
    AssistantAgent -->|"Process page"| MemAgent
    MemAgent -->|"RAG retrieval"| AssistantAgent
```

### Server Configuration

The Assistant Server launches on `app_in_browser_port` configured in `server_config.json`:

```python
server_config_path = Path(__file__).resolve().parent / 'server_config.json'
with open(server_config_path, 'r') as f:
    server_config = json.load(f)
    server_config = GlobalConfig(**server_config)

llm_config = None
if hasattr(server_config.server, 'llm'):
    llm_config = {
        'model': server_config.server.llm,
        'api_key': server_config.server.api_key,
        'model_server': server_config.server.model_server
    }

assistant = Assistant(llm=llm_config)
```

A single `Assistant` agent instance is shared across all requests.

**Sources:** [qwen_server/assistant_server.py:35-49]()

### Page URL Management

The assistant determines which page to analyze through the `popup_url.jsonl` file:

```python
def set_url():
    lines = []
    if not os.path.exists(cache_file_popup_url):
        gr.Error('Oops, it seems that the page cannot be opened due to network issues.')
    
    for line in jsonlines.open(cache_file_popup_url):
        lines.append(line)
    logger.info('The current access page is: ' + lines[-1]['url'])
    return lines[-1]['url']
```

This file is updated by:
1. **Browser extension** when user opens the assistant popup
2. **Database server** `/endpoint` with `msg_type='pop_url'`

**Sources:** [qwen_server/assistant_server.py:75-84](), [qwen_server/assistant_server.py:55]()

### Chatbot Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant Chatbot as "gr.Chatbot"
    participant SetURL as "set_url()"
    participant Bot as "bot()"
    participant MetaFile as "meta_data.jsonl"
    participant Assistant
    participant SaveHistory as "save_history()"
    
    User->>Chatbot: Open assistant
    Chatbot->>SetURL: init_chatbot()
    SetURL-->>Chatbot: page_url
    
    alt Page not cached
        Chatbot-->>User: "Add to Reading List first"
    else Page caching
        Chatbot-->>User: "Reopen later, analyzing..."
    else Page ready
        Chatbot->>SaveHistory: read_history(page_url)
        SaveHistory-->>Chatbot: Previous chat history
    end
    
    User->>Chatbot: Submit question
    Chatbot->>SetURL: Get current page URL
    SetURL-->>Chatbot: page_url
    Chatbot->>Bot: bot(history)
    Bot->>Assistant: run(messages + page file)
    Assistant-->>Bot: Stream response
    Bot-->>Chatbot: Update history
    Bot->>SaveHistory: save_history(history, page_url)
```

The `bot()` function constructs messages with both the user query and the current page as context:

```python
def bot(history):
    page_url = set_url()
    if not history:
        yield history
    else:
        messages = [{'role': 'user', 'content': [{'text': history[-1][0]}, {'file': page_url}]}]
        history[-1][1] = ''
        try:
            response = assistant.run(messages=messages, max_ref_token=server_config.server.max_ref_token)
            for rsp in response:
                if rsp:
                    history[-1][1] = rsp[-1]['content']
                    yield history
        except ModelServiceError as ex:
            history[-1][1] = str(ex)
            yield history
        
        save_history(history, page_url, history_dir)
```

**Sources:** [qwen_server/assistant_server.py:87-107](), [qwen_server/assistant_server.py:109-119]()

### Chat History Persistence

Each page has its own chat history stored in `history/{url_hash}.json`:

- **`read_history(page_url, history_dir)`**: Loads previous conversation for the page
- **`save_history(history, page_url, history_dir)`**: Persists current conversation
- **`clear_session()`**: Deletes history for current page

The history is isolated per-page, allowing users to have different conversations about different web pages without context confusion.

**Sources:** [qwen_server/assistant_server.py:122-125](), [qwen_server/assistant_server.py:57]()

### UI Components

The Assistant Server uses a minimal UI optimized for embedding in browser extensions:

```python
with gr.Blocks(css=css, theme='soft') as demo:
    chatbot = gr.Chatbot([], elem_id='chatbot', height=480, avatar_images=(None, get_avatar_image('qwen')))
    with gr.Row():
        with gr.Column(scale=7):
            txt = gr.Textbox(show_label=False, placeholder='Chat with Qwen...', container=False)
        with gr.Column(scale=1, min_width=0):
            clr_bt = gr.Button('🧹', elem_classes='bt_small_font')
        with gr.Column(scale=1, min_width=0):
            stop_bt = gr.Button('🚫', elem_classes='bt_small_font')
        with gr.Column(scale=1, min_width=0):
            re_bt = gr.Button('🔁', elem_classes='bt_small_font')
```

**Components:**
- **Chatbot**: 480px height, Qwen avatar
- **Text input**: Placeholder "Chat with Qwen..."
- **Clear button (🧹)**: Calls `clear_session()`
- **Stop button (🚫)**: Cancels ongoing generation
- **Retry button (🔁)**: Calls `rm_text()` then re-runs `bot()`

**Sources:** [qwen_server/assistant_server.py:128-148](), [qwen_server/assistant_server.py:51-54]()

## Common Gradio Patterns

Both servers share common implementation patterns for Gradio interactions:

### Streaming Response Pattern

Both servers use Gradio's streaming capabilities to provide real-time feedback:

```python
# Workstation example
def bot(history, chosen_plug):
    history[-1][1] = ''
    # ... prepare message ...
    response = agent.run(messages=messages)
    rsp = []
    for rsp in response:
        if rsp:
            history[-1][1] = rsp[-1]['content']
            yield history  # Stream update
    
    # After streaming complete, update global state
    app_global_para['messages'].extend(rsp)
```

The pattern:
1. Clear response placeholder: `history[-1][1] = ''`
2. Iterate agent response stream
3. Update history on each chunk: `yield history`
4. Save final state after completion

**Sources:** [qwen_server/workstation_server.py:245-309](), [qwen_server/assistant_server.py:87-107]()

### Event Chain Pattern

Gradio uses `.then()` to chain operations:

```python
txt_msg = chat_txt.submit(add_text, [chatbot, chat_txt], [chatbot, chat_txt], queue=False)\
    .then(bot, [chatbot, plug_bt], chatbot)
txt_msg.then(lambda: gr.update(interactive=True), None, [chat_txt], queue=False)
```

This pattern:
1. Submit triggers `add_text()` (disable input)
2. Then runs `bot()` for agent response
3. Then re-enables input with `gr.update(interactive=True)`

**Sources:** [qwen_server/workstation_server.py:552-554](), [qwen_server/assistant_server.py:140-141]()

### Cancellation Pattern

The Stop button cancels ongoing generation:

```python
stop_bt.click(None, None, None, cancels=[txt_msg, re_txt_msg], queue=False)
```

The `cancels` parameter references previous event chain objects to terminate.

**Sources:** [qwen_server/workstation_server.py:566](), [qwen_server/assistant_server.py:147]()

## UI Interaction Diagrams

### Workstation Chat Tab Flow

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> FileUpload: User uploads file
    FileUpload --> CheckPlugin: check plugin type
    
    CheckPlugin --> ProcessDoc: DOC_OPTION
    CheckPlugin --> StoreFile: CI_OPTION
    
    ProcessDoc --> MemoryRun: Memory.run()
    MemoryRun --> UpdateMeta: save_browsing_meta_data()
    UpdateMeta --> Idle
    
    StoreFile --> SetGlobal: uploaded_ci_file = path
    SetGlobal --> Idle
    
    Idle --> SubmitText: User submits message
    SubmitText --> DisableInput: add_text()
    DisableInput --> RouteAgent: bot()
    
    RouteAgent --> RunReAct: CI_OPTION
    RouteAgent --> RunAssistant: DOC_OPTION
    
    RunReAct --> CheckFirstUpload: First upload?
    CheckFirstUpload --> SendFile: Yes
    CheckFirstUpload --> SendTextOnly: No
    SendFile --> StreamReAct: ReActChat.run()
    SendTextOnly --> StreamReAct
    
    RunAssistant --> GetCheckedFiles: read_meta_data
    GetCheckedFiles --> StreamAssistant: Assistant.run()
    
    StreamReAct --> YieldChunks: Stream response
    StreamAssistant --> YieldChunks
    YieldChunks --> SaveHistory: Append to messages
    SaveHistory --> EnableInput: Re-enable input
    EnableInput --> Idle
    
    Idle --> ClickAgain: User clicks Again
    ClickAgain --> RemoveLastMsg: chat_clear_last()
    RemoveLastMsg --> RouteAgent
    
    Idle --> ClickClear: User clicks Clear
    ClickClear --> ClearAll: chat_clear()
    ClearAll --> Idle
```

**Sources:** [qwen_server/workstation_server.py:514-568]()

### Assistant Server Initialization

```mermaid
sequenceDiagram
    participant Browser as "Browser Extension"
    participant DBServer as "Database Server"
    participant PopupURL as "popup_url.jsonl"
    participant UI as "Assistant UI"
    participant InitChat as "init_chatbot()"
    participant MetaFile as "meta_data.jsonl"
    participant History as "history/ directory"
    
    Browser->>DBServer: POST /endpoint<br/>msg_type='pop_url'
    DBServer->>PopupURL: Write current URL
    
    Note over UI: User opens assistant popup
    UI->>UI: demo.load event
    UI->>InitChat: Call init_chatbot()
    InitChat->>PopupURL: set_url()
    PopupURL-->>InitChat: page_url
    
    InitChat->>MetaFile: read_meta_data_by_condition(url=page_url)
    
    alt Page not in meta_data
        MetaFile-->>InitChat: Empty response
        InitChat-->>UI: gr.Info("Add to Reading List first")
    else Page status is [CACHING]
        MetaFile-->>InitChat: '[CACHING]'
        InitChat-->>UI: gr.Info("Reopen later, analyzing...")
    else Page cached
        MetaFile-->>InitChat: Page metadata
        InitChat->>History: read_history(page_url)
        History-->>InitChat: Previous messages
        InitChat-->>UI: Load history into chatbot
    end
```

**Sources:** [qwen_server/assistant_server.py:109-119](), [qwen_server/assistant_server.py:149]()

## Configuration and Launch

### LLM Configuration

Both servers support flexible LLM configuration through `server_config.json`:

```python
llm_config = None
if hasattr(server_config.server, 'llm'):
    llm_config = {
        'model': server_config.server.llm,
        'api_key': server_config.server.api_key,
        'model_server': server_config.server.model_server
    }
```

This configuration is passed to all agent constructors (`Assistant`, `ReActChat`, `ArticleAgent`).

**Sources:** [qwen_server/workstation_server.py:42-47](), [qwen_server/assistant_server.py:42-47]()

### Server Launch

Each server launches on its configured port:

```python
# Workstation Server
demo.queue().launch(
    server_name=server_config.server.server_host, 
    server_port=server_config.server.workstation_port
)

# Assistant Server
demo.queue().launch(
    server_name=server_config.server.server_host, 
    server_port=server_config.server.app_in_browser_port
)
```

The `.queue()` call enables Gradio's queuing system for concurrent requests and streaming support.

**Sources:** [qwen_server/workstation_server.py:618](), [qwen_server/assistant_server.py:151]()

## Integration with Backend Services

### Database Server Communication

The Workstation Server reads from files managed by the Database Server but does not make direct HTTP requests. Instead, it:

1. **Reads** `meta_data.jsonl` for browsing history
2. **Reads** `popup_url.jsonl` for current page (Assistant only)
3. **Writes** to `history/` directory for conversation persistence
4. **Triggers** Memory agent which processes files

The Database Server handles:
- Browser extension requests (`/endpoint`)
- CORS middleware for cross-origin access
- Asynchronous file caching via multiprocessing

**Sources:** [qwen_server/workstation_server.py:153-170](), [qwen_server/database_server.py:46-62]()

### Memory Agent Integration

Both servers use the `Memory` agent for file processing:

```python
# Workstation - explicit Memory usage in add_file()
mem = Memory()
*_, last = mem.run([{'role': 'user', 'content': [{'file': file.name}]}])

# Assistant - implicit via Assistant agent
assistant = Assistant(llm=llm_config)
response = assistant.run(messages=[{'role': 'user', 'content': [{'file': page_url}]}])
```

The `Assistant` agent internally uses `Memory` for RAG processing (see [Assistant & RAG System](#2.3)).

**Sources:** [qwen_server/workstation_server.py:131-134](), [qwen_server/assistant_server.py:49](), [qwen_server/assistant_server.py:92-95]()

---

# Page: Database & Caching Services

# Database & Caching Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/memory/memory.py](qwen_agent/memory/memory.py)
- [qwen_agent/tools/storage.py](qwen_agent/tools/storage.py)
- [qwen_server/assistant_server.py](qwen_server/assistant_server.py)
- [qwen_server/database_server.py](qwen_server/database_server.py)
- [qwen_server/workstation_server.py](qwen_server/workstation_server.py)

</details>



This document covers the database and caching infrastructure in Qwen-Agent's server architecture. This includes the FastAPI-based database server, file-based storage systems, content caching mechanisms, and metadata management that enable persistent data storage across the three-server deployment.

**Scope**: This page focuses on data persistence and caching services. For information about the overall server architecture and how these services integrate with the web UI, see [Server Architecture](#6.1). For information about the Gradio-based user interfaces, see [Gradio Web Interface](#6.2).

## Architecture Overview

The database and caching system in Qwen-Agent uses a hybrid approach combining a FastAPI server with file-based storage. This design supports content caching from browser extensions, conversation history persistence, and document metadata management across all three server components.

**Database & Caching Services Architecture**

```mermaid
graph TB
    subgraph "Client Layer"
        BrowserExt["Browser Extension"]
        WorkstationUI["workstation_server.py<br/>Gradio UI"]
        AssistantUI["assistant_server.py<br/>In-browser Chat"]
    end
    
    subgraph "Database Server FastAPI"
        FastAPIApp["app: FastAPI()<br/>database_server.py:46"]
        WebListening["web_listening(request)<br/>:116"]
        
        CachePage["cache_page(**kwargs)<br/>:91<br/>multiprocessing.Process"]
        ChangeCheckbox["change_checkbox_state(key)<br/>:82"]
        UpdatePopURL["update_pop_url(url)<br/>:71"]
        
        MemInstance["mem: Memory()<br/>:44"]
    end
    
    subgraph "Shared File Storage"
        MetaFile["meta_data.jsonl<br/>work_space_root/"]
        PopupFile["popup_url.jsonl<br/>work_space_root/"]
        HistoryDir["history/<br/>work_space_root/"]
        DownloadRoot["download_root/<br/>SHA256(url)/basename"]
        CIWorkspace["code_interpreter_ws/<br/>StaticFiles"]
    end
    
    BrowserExt -->|"POST /endpoint<br/>data['task']='cache'"| WebListening
    BrowserExt -->|"POST /endpoint<br/>data['task']='pop_url'"| WebListening
    WorkstationUI -->|"POST /endpoint<br/>data['task']='change_checkbox'"| WebListening
    
    WebListening --> CachePage
    WebListening --> ChangeCheckbox
    WebListening --> UpdatePopURL
    
    CachePage --> MemInstance
    CachePage --> DownloadRoot
    CachePage --> MetaFile
    
    ChangeCheckbox --> MetaFile
    UpdatePopURL --> PopupFile
    
    WorkstationUI -.->|"read_meta_data_by_condition"| MetaFile
    WorkstationUI -.->|"save_browsing_meta_data"| MetaFile
    AssistantUI -.->|"jsonlines.open"| PopupFile
    AssistantUI -.->|"read_history/save_history"| HistoryDir
    
    FastAPIApp -->|"app.mount('/static')"| CIWorkspace
    
    subgraph "CORS Configuration"
        Origins["allow_origins:<br/>workstation_port"]
    end
    
    Origins -.->|"CORSMiddleware<br/>:56-62"| FastAPIApp
```

**Sources**: [qwen_server/database_server.py:1-140](), [qwen_server/workstation_server.py:34](), [qwen_server/assistant_server.py:32-58]()

## FastAPI Database Server

### Server Initialization

The database server is implemented as a FastAPI application that provides a RESTful API for content caching and metadata management. It runs on a dedicated port and uses CORS middleware to allow requests from the workstation server.

**Key Components**:

| Component | File Location | Purpose |
|-----------|--------------|---------|
| `app` | [qwen_server/database_server.py:46]() | Main FastAPI application instance |
| `mem` | [qwen_server/database_server.py:44]() | `Memory()` module for document processing |
| CORS Middleware | [qwen_server/database_server.py:56-62]() | Cross-origin request handling |
| Static Files | [qwen_server/database_server.py:64]() | Serves code interpreter workspace via `/static` |

**FastAPI Server Initialization Flow**

```mermaid
graph TB
    subgraph "Configuration Loading"
        ConfigFile["server_config.json<br/>:39"]
        LoadConfig["json.load(f)<br/>:40"]
        GlobalConfigModel["GlobalConfig(**server_config)<br/>:41"]
    end
    
    subgraph "Server Initialization"
        MemoryInit["mem = Memory()<br/>:44"]
        FastAPIInit["app = FastAPI()<br/>:46"]
        OriginsSetup["origins = [<br/>workstation_port URLs<br/>]:49-54"]
        CORSSetup["app.add_middleware(<br/>CORSMiddleware)<br/>:56-62"]
        StaticMount["app.mount('/static',<br/>StaticFiles)<br/>:64"]
    end
    
    subgraph "File Path Configuration"
        CachePopup["cache_file_popup_url<br/>popup_url.jsonl<br/>:66"]
        MetaData["meta_file<br/>meta_data.jsonl<br/>:67"]
        HistoryPath["history_dir<br/>history/<br/>:68"]
    end
    
    subgraph "Endpoint Registration"
        WebListeningDef["@app.post('/endpoint')<br/>web_listening(request)<br/>:115-133"]
    end
    
    ConfigFile --> LoadConfig
    LoadConfig --> GlobalConfigModel
    
    GlobalConfigModel --> MemoryInit
    GlobalConfigModel --> FastAPIInit
    GlobalConfigModel --> OriginsSetup
    GlobalConfigModel --> CachePopup
    GlobalConfigModel --> MetaData
    GlobalConfigModel --> HistoryPath
    
    FastAPIInit --> CORSSetup
    FastAPIInit --> StaticMount
    FastAPIInit --> WebListeningDef
    
    MemoryInit -.->|"Used by"| WebListeningDef
```

**Sources**: [qwen_server/database_server.py:38-68](), [qwen_server/database_server.py:115-133]()

### Endpoint Routing and Task Handling

The database server exposes a single POST endpoint `/endpoint` that handles different tasks based on the `task` field in the request payload.

**Endpoint Request Routing**

```mermaid
graph TB
    Request["POST /endpoint<br/>await request.json()"]
    
    WebListening["web_listening(request)<br/>:116"]
    
    GetData["data = await request.json()<br/>:117"]
    GetMsgType["msg_type = data['task']<br/>:118"]
    
    TaskSwitch{"msg_type<br/>:120-131"}
    
    ChangeCheckbox["change_checkbox_state(data['ckid'])<br/>:121"]
    CacheMultiproc["cache_obj = multiprocessing.Process(<br/>target=cache_page, kwargs=data)<br/>:123"]
    CacheStart["cache_obj.start()<br/>:124"]
    UpdateURL["update_pop_url(data['url'])<br/>:129"]
    
    JSONResp["JSONResponse(content=rsp)<br/>:133"]
    
    Request --> WebListening
    WebListening --> GetData
    GetData --> GetMsgType
    GetMsgType --> TaskSwitch
    
    TaskSwitch -->|"'change_checkbox'"| ChangeCheckbox
    TaskSwitch -->|"'cache'"| CacheMultiproc
    TaskSwitch -->|"'pop_url'"| UpdateURL
    
    CacheMultiproc --> CacheStart
    
    ChangeCheckbox --> JSONResp
    CacheStart --> JSONResp
    UpdateURL --> JSONResp
    
    subgraph "Async Cache Process"
        CachePageFunc["cache_page(**kwargs)<br/>:91-113"]
        MemRun["mem.run([file])<br/>:108"]
        SaveMeta["save_browsing_meta_data<br/>:110"]
    end
    
    CacheStart -.->|"Separate process"| CachePageFunc
    CachePageFunc --> MemRun
    MemRun --> SaveMeta
```

**Task Types**:

| Task | Handler Function | Line Reference | Purpose | Request Fields |
|------|-----------------|----------------|---------|----------------|
| `change_checkbox` | `change_checkbox_state(key)` | [database_server.py:82-88]() | Toggle URL selection state in `meta_data.jsonl` | `ckid`: checkbox ID (e.g., `"ck-{url}"`) |
| `cache` | `cache_page(**kwargs)` | [database_server.py:91-113]() | Cache web page content, spawn async process | `url`: page URL, `content`: HTML (optional) |
| `pop_url` | `update_pop_url(url)` | [database_server.py:71-79]() | Update current browser URL in `popup_url.jsonl` | `url`: current page URL |

**Sources**: [qwen_server/database_server.py:115-133](), [qwen_server/database_server.py:82-113]()

## Shared File Storage

The system uses a file-based storage architecture where all three servers (workstation, database, assistant) access common files in a shared workspace directory.

### Storage Structure

```mermaid
graph TB
    WorkspaceRoot["work_space_root/"]
    
    MetaFile["meta_data.jsonl<br/>JSON dictionary"]
    PopupFile["popup_url.jsonl<br/>Single-line JSONL"]
    HistoryDir["history/<br/>Directory"]
    DownloadRoot["download_root/<br/>Directory"]
    
    WorkspaceRoot --> MetaFile
    WorkspaceRoot --> PopupFile
    WorkspaceRoot --> HistoryDir
    WorkspaceRoot --> DownloadRoot
    
    subgraph "meta_data.jsonl Structure"
        MetaEntry["url (key) → {<br/>  title: string,<br/>  checked: boolean,<br/>  time: timestamp<br/>}"]
    end
    
    subgraph "popup_url.jsonl Structure"
        PopupEntry["{<br/>  url: string<br/>}"]
    end
    
    subgraph "history/ Structure"
        HistoryFile["SHA256(url).json<br/>Chat history array"]
    end
    
    subgraph "download_root/ Structure"
        CachedContent["SHA256(url)/<br/>  basename(url)"]
    end
    
    MetaFile -.-> MetaEntry
    PopupFile -.-> PopupEntry
    HistoryDir -.-> HistoryFile
    DownloadRoot -.-> CachedContent
```

**File Locations**:
- **Workspace Root**: Configured in `server_config.json` as `path.work_space_root`
- **Meta File**: `{work_space_root}/meta_data.jsonl` [qwen_server/database_server.py:67]()
- **Popup File**: `{work_space_root}/popup_url.jsonl` [qwen_server/database_server.py:66]()
- **History Directory**: `{work_space_root}/history` [qwen_server/database_server.py:68]()
- **Download Root**: Configured as `path.download_root` [qwen_server/database_server.py:73]()

**Sources**: [qwen_server/database_server.py:66-68](), [qwen_server/workstation_server.py:70](), [qwen_server/assistant_server.py:55-57]()

### File Access Patterns

Different servers access these files for different purposes:

| File | Workstation Server | Database Server | Assistant Server |
|------|-------------------|-----------------|------------------|
| `meta_data.jsonl` | Read (filter by date/checked)<br/>Display browser history list | Write (cache status)<br/>Read/Write (checkbox state) | Read (check cache status) |
| `popup_url.jsonl` | - | Write (current URL from browser) | Read (get current page URL) |
| `history/` | Read/Write (chat history with documents) | Write (clear on new cache) | Read/Write (page-specific chat) |
| `download_root/` | - | Write (cached page content) | - |

**Sources**: [qwen_server/workstation_server.py:154-170](), [qwen_server/database_server.py:71-113](), [qwen_server/assistant_server.py:75-126]()

## Content Caching System

The content caching system processes web pages from browser extensions and prepares them for use by agents through document parsing and RAG indexing.

**Cache Workflow Sequence**

```mermaid
sequenceDiagram
    participant BrowserExt as Browser Extension
    participant WebListening as web_listening()<br/>:116
    participant CacheProc as cache_page()<br/>:91<br/>(Process)
    participant FileSystem as File System
    participant MemModule as mem: Memory()<br/>:44
    
    BrowserExt->>WebListening: POST /endpoint<br/>{task: 'cache', url, content}
    
    WebListening->>WebListening: data = await request.json()<br/>:117
    WebListening->>WebListening: msg_type = data['task']<br/>:118
    
    WebListening->>CacheProc: multiprocessing.Process(<br/>target=cache_page,<br/>kwargs=data)<br/>:123
    WebListening->>CacheProc: cache_obj.start()<br/>:124
    WebListening-->>BrowserExt: JSONResponse('caching')<br/>:126
    
    Note over CacheProc: Async execution in<br/>separate process
    
    alt page_content exists & not [pdf, docx, pptx, txt]
        CacheProc->>FileSystem: os.makedirs(<br/>download_root/hash_sha256(url))<br/>:97
        CacheProc->>FileSystem: save_text_to_file(url, page_content)<br/>:102
        CacheProc->>FileSystem: save_browsing_meta_data(url, '[CACHING]')<br/>:99
    else PDF/DOCX or no content
        CacheProc->>FileSystem: save_browsing_meta_data(url, '[CACHING]')<br/>:104
    end
    
    CacheProc->>FileSystem: save_history(None, url, history_dir)<br/>:101, 106
    
    CacheProc->>MemModule: mem.run([{role: 'user',<br/>content: [{file: url}]}])<br/>:108
    
    Note over MemModule: Document parsing via<br/>doc_parser tool,<br/>RAG indexing via<br/>retrieval tool
    
    alt Success
        MemModule-->>CacheProc: *_, last = mem.run()
        CacheProc->>CacheProc: title = get_basename_from_url(url)<br/>:109
        CacheProc->>FileSystem: save_browsing_meta_data(url, title)<br/>:110
    else Exception
        MemModule-->>CacheProc: raise Exception
        CacheProc->>FileSystem: rm_browsing_meta_data(url, meta_file)<br/>:112
    end
```

**Key Functions**:

- **`cache_page(**kwargs)`** [qwen_server/database_server.py:91-113](): Main caching function executed in a separate process
- **`update_pop_url(url)`** [qwen_server/database_server.py:71-79](): Records the current browser tab URL

**Caching Logic**:

1. **Content Handling** [qwen_server/database_server.py:95-102]():
   - If `content` is provided and URL is not a document file (PDF/DOCX/PPTX/TXT):
     - Create directory: `os.makedirs(os.path.join(server_config.path.download_root, hash_sha256(url)), exist_ok=True)` [database_server.py:97]()
     - Save content: `save_text_to_file(url, page_content)` [database_server.py:102]()
     - Map URL to local path: `{download_root}/{hash_sha256(url)}/{basename(url)}`
   - For PDF/DOCX/PPTX/TXT files, use URL directly [database_server.py:72]()

2. **Status Updates** [qwen_server/database_server.py:99-111]():
   - Set status to `'[CACHING]'` immediately: `save_browsing_meta_data(url, '[CACHING]', meta_file)` [database_server.py:99]()
   - Process document through Memory module: `*_, last = mem.run([{'role': 'user', 'content': [{'file': url}]}])` [database_server.py:108]()
   - Update to actual title on success: `save_browsing_meta_data(url, title, meta_file)` [database_server.py:110]()
   - Remove entry on failure: `rm_browsing_meta_data(url, meta_file)` [database_server.py:112]()

3. **History Management** [qwen_server/database_server.py:101-106]():
   - Clear existing chat history for the URL when recaching: `save_history(None, url, history_dir)` [database_server.py:101, 106]()

**Sources**: [qwen_server/database_server.py:91-113]()

### Memory Module Integration

The database server maintains a singleton Memory instance for document processing:

```python
# From database_server.py:43-44
from qwen_agent.memory import Memory
mem = Memory()
```

**Memory Module Document Processing Flow**

```mermaid
graph TB
    CachePage["cache_page(**kwargs)<br/>database_server.py:91"]
    
    MemRun["mem.run([{<br/>  'role': 'user',<br/>  'content': [{'file': url}]<br/>}])<br/>:108"]
    
    MemoryRun["Memory._run(messages)<br/>memory.py:81"]
    
    GetRAGFiles["get_rag_files(messages)<br/>memory.py:146"]
    ExtractFiles["extract_files_from_messages<br/>memory.py:147"]
    FileTypeCheck["get_file_type(file)<br/>memory.py:151"]
    
    DocParserTool["function_map['doc_parser']<br/>memory.py:72-75"]
    RetrievalTool["function_map['retrieval']<br/>memory.py:67-71, 134"]
    
    SimpleDocParser["SimpleDocParser.call()<br/>Extracts text"]
    DocParser["DocParser.call()<br/>Parses & chunks"]
    VectorIndex["Creates/updates<br/>vector index"]
    
    ReturnContent["yield [Message(<br/>  role=ASSISTANT,<br/>  content=content,<br/>  name='memory'<br/>)]<br/>:144"]
    
    CachePage --> MemRun
    MemRun --> MemoryRun
    MemoryRun --> GetRAGFiles
    GetRAGFiles --> ExtractFiles
    ExtractFiles --> FileTypeCheck
    
    FileTypeCheck -->|"PARSER_SUPPORTED_FILE_TYPES"| DocParserTool
    DocParserTool --> SimpleDocParser
    SimpleDocParser --> DocParser
    DocParser --> VectorIndex
    
    MemoryRun --> RetrievalTool
    RetrievalTool --> VectorIndex
    VectorIndex --> ReturnContent
    
    ReturnContent -.->|"*_, last"| CachePage
```

**Memory Module Configuration** [qwen_agent/memory/memory.py:38-77]():

The Memory instance uses default RAG configuration:
- `max_ref_token`: `DEFAULT_MAX_REF_TOKEN` (4000 tokens)
- `parser_page_size`: `DEFAULT_PARSER_PAGE_SIZE` (500 characters per chunk)
- `rag_searchers`: `DEFAULT_RAG_SEARCHERS` (`['keyword_search', 'front_page_search']`)
- `rag_keygen_strategy`: `'none'` (no LLM for keyword generation since `llm=None`)

**Tool Chain** [qwen_agent/memory/memory.py:66-76]():

Memory initializes with two tools in `function_list`:
1. **`retrieval`** tool [memory.py:67-71](): RAG vector/keyword search with configured parameters
2. **`doc_parser`** tool [memory.py:72-75](): Document parsing and chunking

**Processing Steps**:

1. **File Extraction** [qwen_agent/memory/memory.py:146-154]():
   - `get_rag_files(messages)` extracts files from message content
   - `extract_files_from_messages(messages, include_images=False)` gets session files
   - `get_file_type(file)` validates against `PARSER_SUPPORTED_FILE_TYPES`

2. **Document Parsing** (implicit via retrieval tool):
   - Text extraction via SimpleDocParser
   - Chunking via DocParser with `parser_page_size`
   - Caching at each processing level

3. **RAG Indexing** [qwen_agent/memory/memory.py:134-140]():
   - `function_map['retrieval'].call({'query': '', 'files': rag_files})` creates/updates index
   - Empty query triggers indexing without retrieval
   - Returns formatted content or empty string

4. **Result** [qwen_agent/memory/memory.py:144]():
   - Returns `Message(role=ASSISTANT, content=content, name='memory')`
   - Content contains retrieval results or empty string
   - Database server unpacks with `*_, last = mem.run(...)` [database_server.py:108]()

For details on document processing tools, see [Document Processing & RAG Tools](#4.3). For the Memory class interface, see [Assistant & RAG System](#2.3).

**Sources**: [qwen_server/database_server.py:43-44, 108-112](), [qwen_agent/memory/memory.py:38-154]()

## Metadata Management

The metadata system tracks browsing history, cache status, and user selections using a JSON-based format.

### Metadata Schema

```mermaid
graph LR
    MetaFile["meta_data.jsonl"]
    
    subgraph "Structure"
        JSONDict["{<br/>  url1: metadata1,<br/>  url2: metadata2,<br/>  ...<br/>}"]
        
        MetadataEntry["{<br/>  'url': string,<br/>  'title': string,<br/>  'checked': boolean,<br/>  'time': timestamp<br/>}"]
    end
    
    MetaFile --> JSONDict
    JSONDict --> MetadataEntry
    
    subgraph "Special Values"
        CachingStatus["title: '[CACHING]'<br/>Document being processed"]
    end
    
    MetadataEntry -.-> CachingStatus
```

### Metadata Operations

**Utility Functions Location**: Metadata operations are implemented in `qwen_server/utils.py` (imported in [database_server.py:36](), [workstation_server.py:34](), [assistant_server.py:33]()).

**Writing Metadata** (`save_browsing_meta_data`):
```python
# Referenced in database_server.py:99, 110; workstation_server.py:134
save_browsing_meta_data(url, title, meta_file)
```

**Metadata Write Operations**:
- Creates or updates entry for a URL
- Sets `title` field (or `'[CACHING]'` status during processing)
- Records `time` timestamp
- Initializes `checked` to `False` for new entries
- Preserves existing `checked` state for updates

**Reading Metadata** (`read_meta_data_by_condition`):
```python
# From workstation_server.py:154, 287
br_list = read_meta_data_by_condition(meta_file, time_limit=app_global_para['time'])

# Filter by multiple criteria:
records = read_meta_data_by_condition(
    meta_file, 
    time_limit=app_global_para['time'], 
    checked=True
)

# Get specific URL metadata (assistant_server.py:112):
response = read_meta_data_by_condition(meta_file, url=page_url)
```

**Filtering Parameters**:

| Parameter | Type | Purpose | Usage Example |
|-----------|------|---------|---------------|
| `time_limit` | `[str, str]` | Filter by date range `[start_date, end_date]` (inclusive) | `['2024-01-01', '2024-01-31']` |
| `checked` | `bool` | Filter by checkbox selection state | `checked=True` returns only selected URLs |
| `url` | `str` | Get metadata for specific URL | Returns single entry or `None` |

**Return Values**:
- With `url` parameter: Returns single metadata dict, `'[CACHING]'` string, or `None`
- Without `url`: Returns list of metadata dicts matching filter criteria
- Empty list if no matches found

**Checkbox State Management**:

The `change_checkbox_state(key)` function [database_server.py:82-88]() toggles URL selection:

```python
def change_checkbox_state(key):
    with open(meta_file, 'r', encoding='utf-8') as file:
        meta_info = json.load(file)
    meta_info[key[3:]]['checked'] = (not meta_info[key[3:]]['checked'])  # key format: "ck-{url}"
    with open(meta_file, 'w', encoding='utf-8') as file:
        json.dump(meta_info, file, indent=4)
```

The checkbox state controls which documents are included in the RAG context. In [workstation_server.py:287-288](), only documents with `checked=True` are passed to the Assistant agent:

```python
for record in read_meta_data_by_condition(meta_file, time_limit=app_global_para['time'], checked=True):
    content.append({'file': record['url']})
```

**Sources**: [qwen_server/database_server.py:82-88](), [qwen_server/workstation_server.py:154-170](), [qwen_server/workstation_server.py:285-290]()

## History Storage

Chat conversation histories are stored per-URL to maintain context between sessions.

### History File Format

```mermaid
graph TB
    HistoryDir["history/"]
    
    URLHash["SHA256(url).json"]
    
    HistoryArray["[<br/>  [user_msg, bot_response],<br/>  [user_msg, bot_response],<br/>  ...<br/>]"]
    
    HistoryDir --> URLHash
    URLHash --> HistoryArray
    
    subgraph "Workstation History"
        WorkstationFile["General chat with documents"]
    end
    
    subgraph "Assistant History"
        AssistantFile["Page-specific chat"]
    end
    
    URLHash -.-> WorkstationFile
    URLHash -.-> AssistantFile
```

### History Operations

**Utility Functions Location**: History operations are implemented in `qwen_server/utils.py` (imported in [database_server.py:36](), [assistant_server.py:33]()).

**Saving History** (`save_history`):
```python
# Referenced in database_server.py:101, 106; assistant_server.py:106, 124
save_history(history, url, history_dir)
```

**Save Operation Details**:
- Computes filename: `hash_sha256(url) + '.json'`
- Saves to: `{history_dir}/{hash_sha256(url)}.json`
- Format: JSON array of `[user_message, bot_response]` pairs
- Pass `None` as history to clear/delete the file

**Reading History** (`read_history`):
```python
# Referenced in assistant_server.py:119
return read_history(page_url, history_dir)
```

**Read Operation Details**:
- Loads from: `{history_dir}/{hash_sha256(url)}.json`
- Returns: List of `[user_message, bot_response]` pairs
- Returns empty array `[]` if file doesn't exist
- Compatible with Gradio Chatbot component format

### History Usage Patterns

**Assistant Server** [assistant_server.py:87-126]():
- `init_chatbot()`: Loads page-specific history via `read_history(page_url, history_dir)` [assistant_server.py:119]()
- `bot(history)`: Saves after each response via `save_history(history, page_url, history_dir)` [assistant_server.py:106]()
- `clear_session()`: Clears via `save_history(None, page_url, history_dir)` [assistant_server.py:124]()

**Workstation Server** [workstation_server.py:49-114]():
- Maintains in-memory history in `app_global_para['messages']` [workstation_server.py:51]()
- Uses separate `app_global_para['pure_messages']` for Pure Chat tab [workstation_server.py:55]()
- Does not persist to disk automatically
- Cleared via `chat_clear()` [workstation_server.py:95-97]() when date range changes [workstation_server.py:609-611]()

**Sources**: [qwen_server/assistant_server.py:87-126](), [qwen_server/workstation_server.py:49-114](), [qwen_server/database_server.py:101-106]()

## Storage Tool

The Storage tool provides a file-based key-value storage capability for agents to persist data across sessions. It is distinct from the database server's caching system and is designed for agent-accessible persistent storage.

### Storage Tool Architecture

```mermaid
graph TB
    subgraph "Tool Registration"
        RegisterDecorator["@register_tool('storage')<br/>storage.py:27"]
        StorageClass["class Storage(BaseTool)<br/>storage.py:28"]
        ToolRegistry["TOOL_REGISTRY['storage']"]
    end
    
    subgraph "Tool Interface"
        CallMethod["call(params, **kwargs)<br/>storage.py:58"]
        VerifyJSON["_verify_json_format_args<br/>storage.py:59"]
        OperateRouter["operate = params['operate']<br/>storage.py:60"]
    end
    
    subgraph "Operations"
        PutOp["put(key, value, path)<br/>storage.py:75<br/>save_text_to_file()"]
        GetOp["get(key, path)<br/>storage.py:88<br/>read_text_from_file()"]
        DeleteOp["delete(key, path)<br/>storage.py:94<br/>os.remove()"]
        ScanOp["scan(key, path)<br/>storage.py:103<br/>os.walk()"]
    end
    
    subgraph "File System"
        RootDir["self.root<br/>storage.py:55<br/>DEFAULT_WORKSPACE/tools/storage"]
        KeyPath["os.path.join(path, key)<br/>storage.py:79"]
        FileContent["Text file content<br/>one file per key"]
    end
    
    RegisterDecorator --> StorageClass
    StorageClass --> ToolRegistry
    StorageClass --> CallMethod
    
    CallMethod --> VerifyJSON
    VerifyJSON --> OperateRouter
    
    OperateRouter -->|"'put'"| PutOp
    OperateRouter -->|"'get'"| GetOp
    OperateRouter -->|"'delete'"| DeleteOp
    OperateRouter -->|"'scan'"| ScanOp
    
    PutOp --> KeyPath
    GetOp --> KeyPath
    DeleteOp --> KeyPath
    ScanOp --> KeyPath
    
    KeyPath --> FileContent
    RootDir --> KeyPath
```

### Storage Tool Configuration

**Initialization** [qwen_agent/tools/storage.py:53-56]():
```python
def __init__(self, cfg: Optional[Dict] = None):
    super().__init__(cfg)
    self.root = self.cfg.get('storage_root_path', 
                            os.path.join(DEFAULT_WORKSPACE, 'tools', self.name))
    os.makedirs(self.root, exist_ok=True)
```

**Configuration Options**:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `storage_root_path` | `str` | `{DEFAULT_WORKSPACE}/tools/storage` | Root directory for all key-value storage |

**Default Path Construction**:
- `DEFAULT_WORKSPACE` typically resolves to `workspace/`
- Tool name (`self.name`) is `'storage'`
- Default full path: `workspace/tools/storage/`

**Directory Creation**: The `__init__` method ensures the root directory exists via `os.makedirs(self.root, exist_ok=True)` [storage.py:56]().

### Storage Operations

**Operation Details**:

| Operation | Parameters | Method | Behavior | Return Value |
|-----------|-----------|--------|----------|--------------|
| `put` | `key`, `value` | [storage.py:75-86]() | Creates/overwrites file at `{root}/{key}`<br/>Creates parent directories via `os.makedirs` | `f'Successfully saved {key}.'` |
| `get` | `key` | [storage.py:88-92]() | Reads file content via `read_text_from_file` | File content as string |
| `delete` | `key` | [storage.py:94-101]() | Removes file via `os.remove` | Success/failure message |
| `scan` | `key` (directory path) | [storage.py:103-120]() | Walks directory tree, reads all files | Formatted key-value list |

**Key Path Handling** [qwen_agent/tools/storage.py:58-73]():
```python
def call(self, params: Union[str, dict], **kwargs) -> str:
    params = self._verify_json_format_args(params)
    operate = params['operate']
    key = params.get('key', '/')
    if key.startswith('/'):
        key = key[1:]  # Strip leading '/'
```
- Keys are treated as file paths relative to `self.root`
- Leading `/` is stripped [storage.py:62-63]()
- Keys can contain `/` to create directory structure
- `put()` creates parent directories via `os.makedirs(path_dir, exist_ok=True)` [storage.py:83]()

**Example Usage**:
```python
# Store data
storage.call({'operate': 'put', 'key': '/user/settings', 'value': '{"theme": "dark"}'})
# → Saves to: {storage_root}/user/settings

# Retrieve data
storage.call({'operate': 'get', 'key': '/user/settings'})
# → Returns: '{"theme": "dark"}'

# Delete data
storage.call({'operate': 'delete', 'key': '/user/settings'})
# → Returns: 'Successfully deleted /user/settings'

# List directory
storage.call({'operate': 'scan', 'key': '/user'})
# → Returns: '/settings: {"theme": "dark"}\n...'
```

**Error Handling** [qwen_agent/tools/storage.py:23-24, 88-92]():
- `get()` raises `KeyNotExistsError` if key doesn't exist
- `delete()` returns failure message if key doesn't exist
- `scan()` returns failure message if path doesn't exist or isn't a directory

**Sources**: [qwen_agent/tools/storage.py:23-24, 58-120]()

## Integration Patterns

**Cross-Server Communication Pattern**

```mermaid
graph TB
    subgraph "Workstation Server"
        WSUpdateList["update_browser_list()<br/>:153"]
        WSReadMeta["read_meta_data_by_condition<br/>:154, 287"]
        WSAddFile["add_file(file, chosen_plug)<br/>:117"]
        WSMemRun["mem.run([file])<br/>:132"]
        WSSaveMeta["save_browsing_meta_data<br/>:134"]
    end
    
    subgraph "Database Server"
        DBWebListening["web_listening(request)<br/>:116"]
        DBCachePage["cache_page(**kwargs)<br/>:91"]
        DBChangeCheckbox["change_checkbox_state(key)<br/>:82"]
        DBUpdatePopURL["update_pop_url(url)<br/>:71"]
    end
    
    subgraph "Assistant Server"
        ASSetURL["set_url()<br/>:75"]
        ASInitChatbot["init_chatbot()<br/>:109"]
        ASBot["bot(history)<br/>:87"]
        ASClearSession["clear_session()<br/>:122"]
    end
    
    subgraph "Shared Storage"
        MetaFile["meta_data.jsonl<br/>work_space_root/"]
        PopupFile["popup_url.jsonl<br/>work_space_root/"]
        HistoryDir["history/<br/>work_space_root/"]
        DownloadDir["download_root/<br/>path.download_root"]
    end
    
    WSReadMeta -->|"open(meta_file)"| MetaFile
    WSMemRun -->|"Processes to"| DownloadDir
    WSSaveMeta -->|"Writes to"| MetaFile
    
    DBCachePage -->|"Writes to"| MetaFile
    DBCachePage -->|"Saves content"| DownloadDir
    DBChangeCheckbox -->|"json.load/dump"| MetaFile
    DBUpdatePopURL -->|"jsonlines.open"| PopupFile
    
    ASSetURL -->|"jsonlines.open"| PopupFile
    ASInitChatbot -->|"read_history"| HistoryDir
    ASBot -->|"save_history"| HistoryDir
    ASClearSession -->|"save_history(None)"| HistoryDir
    
    BrowserExt["Browser Extension"] -->|"POST /endpoint"| DBWebListening
    WSUpdateList -.->|"POST /endpoint"| DBChangeCheckbox
```

### File Upload and Caching Flow

**Workstation Server Upload** [workstation_server.py:117-139]():
1. User uploads file via `file_btn.upload()` Gradio component [workstation_server.py:526]()
2. Triggers `add_file(file, chosen_plug)` handler [workstation_server.py:117]()
3. If Document QA mode (not `CI_OPTION`):
   - Validates file type against `PARSER_SUPPORTED_FILE_TYPES` [workstation_server.py:125]()
   - Creates Memory instance: `mem = Memory()` [workstation_server.py:131]()
   - Processes document: `mem.run([{'role': 'user', 'content': [{'file': file.name}]}])` [workstation_server.py:132]()
   - Saves metadata: `save_browsing_meta_data(file.name, title, meta_file)` [workstation_server.py:134]()
4. Updates browser list via `file_msg.then(update_browser_list, None, browser_list)` [workstation_server.py:562]()

**Database Server Caching** [database_server.py:91-113]():
1. Browser extension sends POST to `/endpoint` with `{task: 'cache', url, content}`
2. `web_listening()` creates async process: `multiprocessing.Process(target=cache_page, kwargs=data)` [database_server.py:123]()
3. Returns immediately with `'caching'` status [database_server.py:126]()
4. In separate process `cache_page()`:
   - If `page_content` provided and not PDF/DOCX: saves to `download_root/{hash_sha256(url)}/{basename}` [database_server.py:97-102]()
   - Marks as `[CACHING]`: `save_browsing_meta_data(url, '[CACHING]', meta_file)` [database_server.py:99]()
   - Clears history: `save_history(None, url, history_dir)` [database_server.py:101]()
   - Processes: `mem.run([{'role': 'user', 'content': [{'file': url}]}])` [database_server.py:108]()
   - On success: updates with title [database_server.py:110]()
   - On error: removes metadata [database_server.py:112]()

### Data Consistency

**No Locking Mechanism**: The system uses file-based storage without explicit locking. Consistency relies on:
- Separate files for different purposes (metadata vs. history vs. content)
- Atomic operations at the filesystem level
- Multiprocessing isolation for cache operations

**Potential Race Conditions**:
- Concurrent checkbox state changes
- Simultaneous history updates from different tabs
- Multiple cache requests for the same URL

**Mitigation Strategies**:
- Cache operations run in separate processes
- History is tab-specific (keyed by URL)
- UI interactions are serialized through Gradio's queue

**Sources**: [qwen_server/database_server.py:122-124](), [qwen_server/workstation_server.py:561-562]()

## Configuration

### Server Configuration

The database server configuration is defined in `server_config.json`:

```json
{
  "server": {
    "server_host": "0.0.0.0",
    "fast_api_port": 7866,
    "workstation_port": 7864,
    "app_in_browser_port": 7865,
    "max_days": 90
  },
  "path": {
    "work_space_root": "workspace/browser",
    "download_root": "workspace/browser/download",
    "code_interpreter_ws": "workspace/ci_workspace"
  }
}
```

**Key Configuration Parameters**:

| Parameter | Purpose | Default/Example |
|-----------|---------|-----------------|
| `fast_api_port` | Database server port | 7866 |
| `work_space_root` | Base directory for shared files | `workspace/browser` |
| `download_root` | Cached web page content | `workspace/browser/download` |
| `code_interpreter_ws` | Static files served by database server | `workspace/ci_workspace` |
| `max_days` | History retention period | 90 |

**Sources**: [qwen_server/database_server.py:38-41](), [qwen_server/schema.py]() (referenced but not provided)

### Storage Tool Configuration

The Storage tool can be configured with a custom root path:

```python
storage = Storage(cfg={'storage_root_path': '/custom/storage/path'})
```

Without configuration, it defaults to `{DEFAULT_WORKSPACE}/tools/storage`.

**Sources**: [qwen_agent/tools/storage.py:53-56]()

---

# Page: Getting Started & Usage

# Getting Started & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [qwen_agent/__init__.py](qwen_agent/__init__.py)
- [qwen_agent/utils/output_beautify.py](qwen_agent/utils/output_beautify.py)

</details>



This page provides comprehensive instructions for installing Qwen-Agent, configuring model services, and creating your first agent applications. It covers the essential steps to get started with the framework, from installation to running basic examples.

For detailed information about specific subsystems, see:
- Agent architecture and implementations: [Agent System](#2)
- LLM backend configuration: [LLM Integration](#3)
- Tool development and usage: [Tool System](#4)
- Server deployment: [Server & Web UI](#6)

---

## Installation Options

Qwen-Agent can be installed from PyPI or from source, with optional dependency groups for specific features.

### PyPI Installation (Recommended)

Install the stable version with all optional features:

```bash
pip install -U "qwen-agent[gui,rag,code_interpreter,mcp]"
```

Or install minimal requirements only:

```bash
pip install -U qwen-agent
```

### Source Installation (Development)

For the latest development version:

```bash
git clone https://github.com/QwenLM/Qwen-Agent.git
cd Qwen-Agent
pip install -e "./"[gui,rag,code_interpreter,mcp]"
```

### Dependency Groups

The optional dependency groups provide specific capabilities:

| Group | Purpose | Key Components |
|-------|---------|----------------|
| `[gui]` | Gradio-based web interface | `gradio>=5.0.0`, requires Python 3.10+ |
| `[rag]` | RAG and document processing | PDF/DOCX parsers, vector search |
| `[code_interpreter]` | Sandboxed code execution | Docker integration for Python kernel |
| `[mcp]` | Model Context Protocol support | MCP client for external tool servers |

**Installation Decision Flow**

```mermaid
flowchart TD
    Start["User needs Qwen-Agent"]
    InstallChoice{"Installation<br/>method?"}
    DepChoice{"Which features<br/>needed?"}
    
    Start --> InstallChoice
    
    InstallChoice -->|"Stable version"| PyPI["pip install -U qwen-agent"]
    InstallChoice -->|"Latest dev"| Source["git clone + pip install -e"]
    
    PyPI --> DepChoice
    Source --> DepChoice
    
    DepChoice -->|"All features"| AllDeps["pip install 'qwen-agent[gui,rag,code_interpreter,mcp]'"]
    DepChoice -->|"Minimal"| MinDeps["pip install qwen-agent"]
    DepChoice -->|"Custom"| CustomDeps["pip install 'qwen-agent[gui,rag]'"]
    
    AllDeps --> Verify["Import qwen_agent<br/>Check version"]
    MinDeps --> Verify
    CustomDeps --> Verify
    
    Verify --> CheckDocker{"Using<br/>code_interpreter?"}
    CheckDocker -->|"Yes"| InstallDocker["Install Docker Desktop<br/>Start Docker daemon"]
    CheckDocker -->|"No"| Ready["Ready to use"]
    InstallDocker --> Ready
```

Sources: [README.md:50-69](), [README_CN.md:47-66]()

---

## Model Service Setup

Qwen-Agent requires an LLM backend. You have three deployment options:

### Option 1: DashScope (Cloud Service)

Use Alibaba Cloud's hosted model service with no local deployment required.

**Configuration Steps:**

1. Set your API key as an environment variable:
```bash
export DASHSCOPE_API_KEY='your_api_key_here'
```

2. Configure in Python:
```python
llm_cfg = {
    'model': 'qwen-max-latest',  # or 'qwen-plus', 'qwen-turbo'
    'model_type': 'qwen_dashscope',
    # 'api_key': 'your_key',  # Optional if DASHSCOPE_API_KEY is set
}
```

### Option 2: OpenAI-Compatible API (Self-Hosted)

Deploy your own model service using vLLM or Ollama.

**vLLM Deployment (High-Throughput GPU):**

```bash
# Start vLLM server
vllm serve Qwen/Qwen2.5-7B-Instruct --port 8000

# For Qwen3/QwQ: Do NOT add --enable-auto-tool-choice or --tool-call-parser
# For Qwen3-Coder: Add both flags for native tool parsing
```

**Ollama Deployment (Local CPU+GPU):**

```bash
# Start Ollama with Qwen model
ollama run qwen2.5:7b
```

**Configuration:**

```python
llm_cfg = {
    'model': 'Qwen2.5-7B-Instruct',
    'model_server': 'http://localhost:8000/v1',  # base_url
    'api_key': 'EMPTY',  # Required but can be any string
}
```

### Option 3: Local Inference

Use OpenVINO or Transformers for local model execution.

```python
llm_cfg = {
    'model': 'Qwen2.5-7B-Instruct',
    'model_type': 'openvino',  # or 'transformers'
    'ov_model_dir': '/path/to/model',  # For OpenVINO
}
```

**Model Service Architecture**

```mermaid
graph TB
    UserCode["User Application Code"]
    
    subgraph "LLM Backend Selection"
        BaseChatModel["BaseChatModel<br/>(qwen_agent.llm)"]
        
        DashScope["QwenChatAtDS<br/>model_type='qwen_dashscope'"]
        OpenAICompat["TextChatAtOAI<br/>model_type='openai'"]
        OpenVINO["model_type='openvino'"]
        Transformers["model_type='transformers'"]
    end
    
    subgraph "External Services"
        DashScopeAPI["DashScope API<br/>DASHSCOPE_API_KEY"]
        vLLM["vLLM Server<br/>:8000/v1"]
        Ollama["Ollama Server<br/>:11434"]
        LocalModel["Local Model Files<br/>.ov or HF cache"]
    end
    
    UserCode -->|"llm_cfg dict"| BaseChatModel
    
    BaseChatModel --> DashScope
    BaseChatModel --> OpenAICompat
    BaseChatModel --> OpenVINO
    BaseChatModel --> Transformers
    
    DashScope -->|"API requests"| DashScopeAPI
    OpenAICompat -->|"model_server param"| vLLM
    OpenAICompat -->|"model_server param"| Ollama
    OpenVINO -->|"ov_model_dir param"| LocalModel
    Transformers -->|"model_dir param"| LocalModel
```

Sources: [README.md:71-84](), [README_CN.md:69-79](), [README.md:242-276]()

---

## Basic Agent Creation

### Minimal Example: Simple Chat

Create a basic conversational agent:

```python
from qwen_agent.agents import Assistant

# Configure LLM
llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
}

# Create agent
bot = Assistant(llm=llm_cfg)

# Run conversation
messages = [{'role': 'user', 'content': 'Hello!'}]
for response in bot.run(messages=messages):
    print(response)
```

### Example with Custom Tool

Add a custom tool by inheriting from `BaseTool`:

```python
from qwen_agent.tools.base import BaseTool, register_tool
import json5

@register_tool('my_image_gen')
class MyImageGen(BaseTool):
    description = 'AI painting service, input text, return image URL.'
    parameters = [{
        'name': 'prompt',
        'type': 'string',
        'description': 'Detailed image description in English',
        'required': True
    }]
    
    def call(self, params: str, **kwargs) -> str:
        prompt = json5.loads(params)['prompt']
        # Your implementation here
        return json5.dumps({'image_url': 'http://...'})
```

### Example with Files and Built-in Tools

Create an agent that can read PDF files and execute code:

```python
from qwen_agent.agents import Assistant

llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
}

bot = Assistant(
    llm=llm_cfg,
    system_message='You are a helpful assistant.',
    function_list=['my_image_gen', 'code_interpreter'],
    files=['./document.pdf']
)

messages = [{'role': 'user', 'content': 'Summarize the PDF'}]
for response in bot.run(messages=messages):
    print(response)
```

**Agent Creation and Execution Flow**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Assistant as "Assistant<br/>(qwen_agent.agents)"
    participant Registry as "TOOL_REGISTRY<br/>(qwen_agent.tools.base)"
    participant Memory as "Memory Component"
    participant LLM as "BaseChatModel"
    participant Tool as "Tool Instance"
    
    User->>Assistant: "Assistant(llm=llm_cfg, function_list=['tool1'], files=['doc.pdf'])"
    Assistant->>Registry: "Get tools by name"
    Registry-->>Assistant: "Tool instances"
    Assistant->>Memory: "process files=['doc.pdf']"
    Memory-->>Assistant: "RAG knowledge base ready"
    
    User->>Assistant: "bot.run(messages)"
    loop "Iterative execution"
        Assistant->>LLM: "_call_llm(messages, functions)"
        LLM-->>Assistant: "Response with tool_calls"
        Assistant->>Assistant: "_detect_tool(response)"
        Assistant->>Tool: "call(params)"
        Tool-->>Assistant: "Result"
        Assistant->>Assistant: "Append FUNCTION message"
    end
    Assistant-->>User: "yield response messages"
```

Sources: [README.md:85-171](), [README_CN.md:81-166]()

---

## Configuration Parameters

### LLM Configuration (`llm_cfg`)

The `llm_cfg` dictionary controls model selection and behavior:

```python
llm_cfg = {
    # Model identification
    'model': 'qwen-max-latest',           # Model name
    'model_type': 'qwen_dashscope',       # Backend type
    'api_key': 'YOUR_API_KEY',            # Authentication
    
    # For OpenAI-compatible services
    'model_server': 'http://localhost:8000/v1',  # API base URL
    
    # Generation parameters
    'generate_cfg': {
        'top_p': 0.8,                     # Sampling parameter
        'temperature': 0.7,               # Randomness control
        'max_input_tokens': 58000,        # Context window limit
        
        # Tool calling behavior
        'fncall_prompt_type': 'nous',     # Template: 'nous' or 'qwen'
        'thought_in_content': False,      # Reasoning in content vs separate
        'use_raw_api': False,             # Use native API tool parsing
        
        # Model-specific features
        'enable_thinking': True,          # For reasoning models
    }
}
```

### Agent Configuration Parameters

```python
from qwen_agent.agents import Assistant

agent = Assistant(
    llm=llm_cfg,                          # LLM configuration dict
    
    system_message='You are...',          # System prompt
    
    function_list=[                       # Tools to enable
        'code_interpreter',               # Built-in: code execution
        'my_custom_tool',                 # Custom registered tool
    ],
    
    files=['doc.pdf', 'data.xlsx'],       # Files for RAG
    
    name='MyAssistant',                   # Agent identifier
    description='Does X',                 # For multi-agent scenarios
)
```

### Message Format

Messages follow the standard chat format:

```python
messages = [
    {
        'role': 'system',                 # or 'user', 'assistant', 'function'
        'content': 'You are a helpful assistant.'
    },
    {
        'role': 'user',
        'content': 'What is 2+2?'
    },
    {
        'role': 'assistant',
        'content': '4',
        'reasoning_content': 'I need to add...',  # Optional reasoning
        'function_call': {                # Optional tool call
            'name': 'calculator',
            'arguments': '{"expr": "2+2"}'
        }
    },
    {
        'role': 'function',
        'name': 'calculator',
        'content': '4'
    }
]
```

**Configuration Structure**

```mermaid
graph TD
    UserConfig["User Configuration"]
    
    subgraph "llm_cfg Dictionary"
        ModelID["model: str<br/>e.g. 'qwen-max-latest'"]
        ModelType["model_type: str<br/>'qwen_dashscope'|'openai'|'openvino'"]
        Auth["api_key: str<br/>DASHSCOPE_API_KEY"]
        Server["model_server: str<br/>Optional for OpenAI API"]
        
        subgraph "generate_cfg"
            Sampling["top_p, temperature"]
            Limits["max_input_tokens"]
            ToolConfig["fncall_prompt_type<br/>thought_in_content<br/>use_raw_api"]
            ModelFeatures["enable_thinking, etc."]
        end
    end
    
    subgraph "Agent Parameters"
        LLMCfg["llm: dict"]
        SysMsg["system_message: str"]
        FnList["function_list: List[str]"]
        Files["files: List[str]"]
    end
    
    UserConfig --> ModelID
    UserConfig --> ModelType
    UserConfig --> Auth
    UserConfig --> Server
    UserConfig --> Sampling
    UserConfig --> Limits
    UserConfig --> ToolConfig
    
    UserConfig --> LLMCfg
    UserConfig --> SysMsg
    UserConfig --> FnList
    UserConfig --> Files
    
    LLMCfg -.references.-> llm_cfg
```

Sources: [README.md:242-276](), [README_CN.md:234-269]()

---

## Running Agents

### Console Interaction

Run an agent in a simple loop:

```python
from qwen_agent.agents import Assistant
from qwen_agent.utils.output_beautify import typewriter_print

bot = Assistant(llm={'model': 'qwen-max-latest', 'model_type': 'qwen_dashscope'})

messages = []
while True:
    query = input('User: ')
    messages.append({'role': 'user', 'content': query})
    
    response = []
    response_text = ''
    for response in bot.run(messages=messages):
        # Streaming output with typewriter effect
        response_text = typewriter_print(response, response_text)
    
    # Update conversation history
    messages.extend(response)
```

### Web UI (Gradio)

Launch a web interface for your agent:

```python
from qwen_agent.gui import WebUI

bot = Assistant(llm=llm_cfg, function_list=['code_interpreter'])

# Start Gradio interface
WebUI(bot).run()
# Opens browser at http://127.0.0.1:7860
```

The `WebUI` class provides:
- File upload interface for RAG
- Chat history management
- Streaming response display
- Multi-tab interface (Editor, Chat, Pure Chat)

### Programmatic Usage

For integration into applications:

```python
# Single-turn interaction
response_messages = list(bot.run(messages=[
    {'role': 'user', 'content': 'Hello'}
]))

# Multi-turn with history management
conversation = []
for user_input in ['Hi', 'What is AI?', 'Tell me more']:
    conversation.append({'role': 'user', 'content': user_input})
    
    responses = list(bot.run(messages=conversation))
    conversation.extend(responses)
    
    # Extract final answer
    final_message = responses[-1]
    print(final_message['content'])
```

**Agent Execution Modes**

```mermaid
flowchart LR
    Agent["Agent Instance<br/>(Assistant/FnCallAgent/ReActChat)"]
    
    RunMethod["agent.run(messages)<br/>Generator[List[Message]]"]
    
    Console["Console Mode<br/>typewriter_print()"]
    WebUI["Web UI Mode<br/>WebUI(agent).run()"]
    Programmatic["API Integration<br/>list(agent.run())"]
    
    Agent --> RunMethod
    
    RunMethod -->|"for msg in bot.run()"| Console
    RunMethod -->|"WebUI class"| WebUI
    RunMethod -->|"list() or iterate"| Programmatic
    
    Console --> Output1["Streaming text output<br/>STDOUT"]
    WebUI --> Output2["Gradio interface<br/>:7860"]
    Programmatic --> Output3["Message list<br/>for processing"]
```

Sources: [README.md:156-171](), [README.md:176-182](), [qwen_agent/utils/output_beautify.py:28-49]()

---

## Code Interpreter Setup

The `code_interpreter` tool executes Python code in a sandboxed Docker container.

### Prerequisites

1. **Install Docker Desktop:**
   - Download from [https://docs.docker.com/desktop/](https://docs.docker.com/desktop/)
   - Start the Docker daemon

2. **Verify Docker is running:**
   ```bash
   docker ps
   ```

### Usage

Enable the tool in your agent:

```python
bot = Assistant(
    llm=llm_cfg,
    function_list=['code_interpreter'],  # Enable code execution
)

# The agent can now write and execute Python code
messages = [{'role': 'user', 'content': 'Calculate fibonacci(20)'}]
for response in bot.run(messages=messages):
    print(response)
```

### How It Works

1. Agent generates Python code based on user request
2. Code is sent to `CodeInterpreter` tool
3. Tool spawns Docker container with IPython kernel
4. Code executes in isolated environment
5. Results (text, images, errors) returned to agent
6. Agent incorporates results into response

### Security Notes

⚠️ The Docker container:
- Only mounts the specified `work_dir` directory
- Implements basic sandbox isolation
- Should be used with caution in production environments

Sources: [README.md:185-190](), [README_CN.md:181-183]()

---

## MCP (Model Context Protocol) Integration

MCP enables integration with external tool servers.

### Prerequisites

Install MCP dependencies:
```bash
pip install "qwen-agent[mcp]"

# Install runtime requirements
# Node.js (https://nodejs.org/)
# uv 0.4.18+ (for Python-based MCP servers)
brew install uv git sqlite3  # macOS
# or
winget install --id=astral-sh.uv -e  # Windows
```

### Configuration

Define MCP servers in a JSON configuration:

```python
mcp_config = {
    "mcpServers": {
        "memory": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-memory"]
        },
        "filesystem": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-filesystem", "/allowed/path"]
        },
        "sqlite": {
            "command": "uvx",
            "args": ["mcp-server-sqlite", "--db-path", "test.db"]
        }
    }
}
```

### Usage Example

```python
from qwen_agent.agents import Assistant

llm_cfg = {'model': 'qwen-max-latest', 'model_type': 'qwen_dashscope'}

bot = Assistant(
    llm=llm_cfg,
    function_list=['mcp_manager'],  # Enable MCP
    mcp_servers_config=mcp_config,
)

# MCP tools are automatically discovered and available
messages = [{'role': 'user', 'content': 'List files in /allowed/path'}]
for response in bot.run(messages=messages):
    print(response)
```

**MCP Architecture**

```mermaid
graph TB
    Agent["Agent<br/>function_list=['mcp_manager']"]
    
    MCPManager["MCPManager Tool<br/>(Singleton)"]
    
    subgraph "MCP Clients"
        Client1["MCPClient<br/>stdio transport"]
        Client2["MCPClient<br/>SSE transport"]
        Client3["MCPClient<br/>streamable-http"]
    end
    
    subgraph "External MCP Servers"
        Server1["@modelcontextprotocol/<br/>server-memory<br/>(npx)"]
        Server2["@modelcontextprotocol/<br/>server-filesystem<br/>(npx)"]
        Server3["mcp-server-sqlite<br/>(uvx)"]
    end
    
    Agent -->|"mcp_servers_config"| MCPManager
    
    MCPManager --> Client1
    MCPManager --> Client2
    MCPManager --> Client3
    
    Client1 -->|"stdio"| Server1
    Client2 -->|"HTTP SSE"| Server2
    Client3 -->|"HTTP streaming"| Server3
```

Sources: [README.md:192-234](), [README_CN.md:185-226]()

---

## Complete Example Walkthrough

Here's a complete example demonstrating agent creation, tool usage, and interaction:

```python
import pprint
import urllib.parse
import json5
from qwen_agent.agents import Assistant
from qwen_agent.tools.base import BaseTool, register_tool
from qwen_agent.utils.output_beautify import typewriter_print


# Step 1: Define custom tool
@register_tool('my_image_gen')
class MyImageGen(BaseTool):
    description = 'AI painting service, input text, return image URL.'
    parameters = [{
        'name': 'prompt',
        'type': 'string',
        'description': 'Detailed description of desired image content',
        'required': True
    }]

    def call(self, params: str, **kwargs) -> str:
        prompt = json5.loads(params)['prompt']
        prompt = urllib.parse.quote(prompt)
        return json5.dumps(
            {'image_url': f'https://image.pollinations.ai/prompt/{prompt}'},
            ensure_ascii=False)


# Step 2: Configure LLM
llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
    'generate_cfg': {
        'top_p': 0.8
    }
}

# Step 3: Create agent with tools and files
system_instruction = '''After receiving user request, you should:
- first draw an image and obtain the image url,
- then run code `request.get(image_url)` to download the image,
- and finally select an image operation from the given document to process it.
Please show the image using `plt.show()`.'''

tools = ['my_image_gen', 'code_interpreter']
files = ['./examples/resource/doc.pdf']

bot = Assistant(llm=llm_cfg,
                system_message=system_instruction,
                function_list=tools,
                files=files)

# Step 4: Run conversation
messages = []
while True:
    query = input('\nuser query: ')
    messages.append({'role': 'user', 'content': query})
    
    response = []
    response_plain_text = ''
    print('bot response:')
    for response in bot.run(messages=messages):
        # Streaming output with formatting
        response_plain_text = typewriter_print(response, response_plain_text)
    
    messages.extend(response)
```

**Example Execution Flow**

```mermaid
sequenceDiagram
    participant U as "User Input<br/>'draw a dog and rotate 90°'"
    participant A as "Assistant Agent"
    participant R as "TOOL_REGISTRY"
    participant M as "Memory<br/>(RAG)"
    participant L as "LLM"
    participant T1 as "my_image_gen"
    participant T2 as "code_interpreter"
    
    U->>A: "query + messages history"
    A->>R: "Get tools: ['my_image_gen', 'code_interpreter']"
    R-->>A: "Tool instances"
    A->>M: "Process files=['doc.pdf']"
    M-->>A: "PDF content chunks"
    
    A->>L: "Chat with system_message + knowledge + tools"
    L-->>A: "function_call: my_image_gen('a dog')"
    A->>T1: "call(prompt='a dog')"
    T1-->>A: "{'image_url': 'https://...'}"
    
    A->>L: "Continue with image URL"
    L-->>A: "function_call: code_interpreter('requests.get...')"
    A->>T2: "call(code='import requests...')"
    T2-->>A: "{'output': 'Image saved'}"
    
    A->>L: "Continue with saved image"
    L-->>A: "function_call: code_interpreter('rotate 90°...')"
    A->>T2: "call(code='from PIL import Image...')"
    T2-->>A: "{'image': 'rotated.png'}"
    
    A->>L: "Finalize response"
    L-->>A: "content: 'I've rotated the dog image 90 degrees.'"
    A-->>U: "Streaming response messages"
```

Sources: [README.md:93-171](), [README_CN.md:88-166]()

---

## Quick Reference

### Common Agent Classes

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `Assistant` | General-purpose agent | RAG support, tool calling, file processing |
| `FnCallAgent` | Function-calling base | Tool orchestration, iterative execution |
| `ReActChat` | ReAct prompting | Thought-Action-Observation loop |
| `MemoAssistant` | Persistent storage | Key-value memory across sessions |

### Built-in Tools

| Tool Name | Purpose | Requirements |
|-----------|---------|--------------|
| `code_interpreter` | Execute Python code | Docker installed and running |
| `doc_parser` | Parse PDF/DOCX/PPTX | `[rag]` dependencies |
| `retrieval` | RAG vector search | `[rag]` dependencies |
| `image_gen` | Generate images | DashScope API key |
| `mcp_manager` | External tool servers | `[mcp]` dependencies |

### Environment Variables

| Variable | Purpose | Required For |
|----------|---------|--------------|
| `DASHSCOPE_API_KEY` | DashScope authentication | DashScope model service |
| `OPENAI_API_KEY` | OpenAI API authentication | OpenAI-compatible services (if required) |

### File Paths

| Path | Purpose |
|------|---------|
| `qwen_agent/agents/` | Agent implementations |
| `qwen_agent/llm/` | LLM backend integrations |
| `qwen_agent/tools/` | Built-in and base tool classes |
| `qwen_agent/gui/` | Gradio web UI components |
| `examples/` | Usage examples and demos |

Sources: [README.md:48-293](), [README_CN.md:45-286]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [qwen_agent/__init__.py](qwen_agent/__init__.py)
- [qwen_agent/tools/mcp_manager.py](qwen_agent/tools/mcp_manager.py)
- [qwen_agent/tools/resource/code_interpreter_image.dockerfile](qwen_agent/tools/resource/code_interpreter_image.dockerfile)
- [qwen_agent/utils/output_beautify.py](qwen_agent/utils/output_beautify.py)
- [setup.py](setup.py)

</details>



This document covers the installation of Qwen-Agent and its dependencies, model service configuration, and environment setup. For information about developing custom agents and tools, see [Basic Usage Examples](#7.2). For advanced configuration options and deployment patterns, see [Configuration Guide](#7.3) and [Advanced Patterns](#7.4).

## Overview

Qwen-Agent can be installed via PyPI or from source. The framework has a minimal core with optional feature groups that can be installed as needed:

| Feature Group | Purpose | Key Dependencies |
|--------------|---------|------------------|
| **Core** | Function calling, basic agents | `dashscope`, `openai`, `json5`, `tiktoken` |
| **rag** | Document parsing, retrieval | `pdfminer.six`, `rank_bm25`, `jieba`, `beautifulsoup4` |
| **code_interpreter** | Docker-based code execution | `jupyter`, `fastapi`, `uvicorn` |
| **gui** | Gradio web interfaces | `gradio==5.23.1`, `modelscope_studio` |
| **mcp** | Model Context Protocol servers | `mcp` |

**Sources:** [README.md:49-68](), [setup.py:58-119]()

---

## Installation Flow

```mermaid
flowchart TD
    Start["User Environment"]
    
    subgraph PyPI["PyPI Installation"]
        MinimalPyPI["pip install qwen-agent"]
        FullPyPI["pip install 'qwen-agent[gui,rag,code_interpreter,mcp]'"]
    end
    
    subgraph Source["Source Installation"]
        Clone["git clone QwenLM/Qwen-Agent"]
        MinimalSrc["pip install -e ./"]
        FullSrc["pip install -e ./'[gui,rag,code_interpreter,mcp]'"]
    end
    
    subgraph Verification["Package Verification"]
        ImportCheck["import qwen_agent"]
        VersionCheck["qwen_agent.__version__"]
    end
    
    Start -->|Stable Release| PyPI
    Start -->|Latest Dev| Source
    
    PyPI --> MinimalPyPI
    PyPI --> FullPyPI
    
    Clone --> MinimalSrc
    Clone --> FullSrc
    
    MinimalPyPI --> Verification
    FullPyPI --> Verification
    MinimalSrc --> Verification
    FullSrc --> Verification
    
    Verification --> Ready["Ready for Configuration"]
```

**Diagram: Installation workflow from user environment to package verification**

**Sources:** [README.md:49-68](), [README_CN.md:46-65]()

---

## Installation Methods

### PyPI Installation (Stable)

For the minimal installation with core dependencies only:

```bash
pip install -U qwen-agent
```

For the full installation with all optional features:

```bash
pip install -U "qwen-agent[gui,rag,code_interpreter,mcp]"
```

The bracket notation allows selective installation of feature groups. For example, to install only RAG and code interpreter capabilities:

```bash
pip install -U "qwen-agent[rag,code_interpreter]"
```

**Sources:** [README.md:51-60](), [setup.py:41-119]()

### Source Installation (Development)

For contributors or users who need the latest unreleased features:

```bash
git clone https://github.com/QwenLM/Qwen-Agent.git
cd Qwen-Agent
pip install -e ./"[gui,rag,code_interpreter,mcp]"
```

The `-e` flag installs in editable mode, allowing local modifications to be reflected immediately without reinstallation.

**Sources:** [README.md:62-68]()

### Dependency Structure

The following diagram maps feature groups to their primary dependencies:

```mermaid
graph TB
    subgraph Core["qwen-agent (core)"]
        Base["BaseTool, Agent, BaseChatModel"]
        FnCall["Function Calling"]
        Schema["Message Schema"]
    end
    
    subgraph RAG["[rag] dependencies"]
        DocParsers["pdfminer.six<br/>python-docx<br/>python-pptx<br/>beautifulsoup4"]
        Retrieval["rank_bm25<br/>jieba<br/>snowballstemmer"]
        DataProc["pandas<br/>tabulate"]
    end
    
    subgraph CodeInterp["[code_interpreter] dependencies"]
        Jupyter["jupyter>=1.0.0<br/>jupyter_client"]
        Server["fastapi>=0.103.1<br/>uvicorn>=0.23.2<br/>anyio>=3.7.1"]
    end
    
    subgraph GUI["[gui] dependencies"]
        Gradio["gradio==5.23.1<br/>gradio-client==1.8.0"]
        Studio["modelscope_studio==1.1.7"]
        Pydantic["pydantic==2.9.2"]
    end
    
    subgraph MCP["[mcp] dependencies"]
        MCPLib["mcp"]
    end
    
    Base --> DocParsers
    Base --> Retrieval
    Base --> Jupyter
    Base --> Gradio
    Base --> MCPLib
```

**Diagram: Dependency tree showing how optional feature groups extend the core package**

**Sources:** [setup.py:59-119]()

---

## Model Service Configuration

Qwen-Agent requires an LLM backend. Two primary options are supported:

### Option 1: DashScope (Cloud API)

DashScope provides hosted Qwen models via Alibaba Cloud. Configuration requires only an API key:

1. Obtain an API key from [DashScope](https://help.aliyun.com/zh/dashscope/developer-reference/quick-start)
2. Set the environment variable:

```bash
export DASHSCOPE_API_KEY="your_api_key_here"
```

3. Use in agent configuration:

```python
llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
    # 'api_key': 'YOUR_KEY',  # Optional, reads from env if not set
}
```

The `model_type` parameter routes to the `QwenChatAtDS` implementation. Available models include `qwen-max-latest`, `qwen-plus-latest`, `qwen-turbo-latest`, and vision/audio variants. See [DashScope Integration](#3.2) for details.

**Sources:** [README.md:70-78](), [README_CN.md:68-73]()

### Option 2: OpenAI-Compatible APIs (Self-Hosted)

Deploy Qwen models locally or on private infrastructure using OpenAI-compatible servers:

#### vLLM Deployment

For high-throughput GPU inference:

```bash
# Install vLLM
pip install vllm

# Start server (example)
vllm serve Qwen/Qwen2.5-7B-Instruct \
    --port 8000 \
    --dtype auto

# For QwQ and Qwen3 models:
# Do NOT add --enable-auto-tool-choice or --tool-call-parser
# Qwen-Agent will parse tool calls directly

# For Qwen3-Coder models:
# Recommended to add both flags:
vllm serve Qwen/Qwen3-Coder-32B-Instruct \
    --port 8000 \
    --enable-auto-tool-choice \
    --tool-call-parser hermes
```

Agent configuration:

```python
llm_cfg = {
    'model': 'Qwen2.5-7B-Instruct',
    'model_server': 'http://localhost:8000/v1',  # base_url
    'api_key': 'EMPTY',
}
```

**Sources:** [README.md:79-83](), [README_CN.md:74-78]()

#### Ollama Deployment

For CPU-based local deployment:

```bash
# Install Ollama from https://ollama.ai
# Pull a model
ollama pull qwen2.5:7b

# Server runs automatically on localhost:11434
```

Agent configuration:

```python
llm_cfg = {
    'model': 'qwen2.5:7b',
    'model_server': 'http://localhost:11434/v1',
    'api_key': 'EMPTY',
}
```

**Sources:** [README.md:80]()

### Model Service Selection Logic

```mermaid
flowchart TD
    Config["llm_cfg dictionary"]
    
    HasModelType{"'model_type'<br/>specified?"}
    
    DirectRoute["Direct lookup in<br/>LLM_REGISTRY"]
    
    Heuristics["Heuristic detection"]
    
    CheckAzure{"'azure_endpoint'<br/>present?"}
    CheckHTTP{"'model_server'<br/>starts with 'http'?"}
    CheckDash{"Default to<br/>DashScope"}
    
    AzureImpl["TextChatAtAzure"]
    OAIImpl["TextChatAtOAI<br/>(OpenAI-compatible)"]
    DashImpl["QwenChatAtDS<br/>(DashScope)"]
    
    Instance["LLM Instance"]
    
    Config --> HasModelType
    HasModelType -->|Yes| DirectRoute
    HasModelType -->|No| Heuristics
    
    DirectRoute --> Instance
    
    Heuristics --> CheckAzure
    CheckAzure -->|Yes| AzureImpl
    CheckAzure -->|No| CheckHTTP
    CheckHTTP -->|Yes| OAIImpl
    CheckHTTP -->|No| CheckDash
    CheckDash --> DashImpl
    
    AzureImpl --> Instance
    OAIImpl --> Instance
    DashImpl --> Instance
```

**Diagram: Model service selection flow in `get_chat_model` factory function**

The factory function at [qwen_agent/llm/__init__.py]() implements this logic. When `model_type` is not specified, it examines the `llm_cfg` keys to determine the appropriate backend.

**Sources:** [README.md:122-140](), [README_CN.md:117-134]()

---

## Docker Setup for Code Interpreter

The `code_interpreter` tool executes untrusted Python code in isolated Docker containers. Docker must be installed and running before using this feature.

### Prerequisites

1. **Docker Installation**: Follow the [official Docker documentation](https://docs.docker.com/desktop/) for your platform
2. **Docker Service Running**: Verify with `docker ps`
3. **Network Access**: First-time use downloads the `python:3.12.12-slim` base image

### Container Image Structure

```mermaid
graph TB
    BaseImage["python:3.12.12-slim<br/>(Official Python Image)"]
    
    subgraph CustomLayers["Custom Layers"]
        FontConfig["fontconfig package<br/>(for matplotlib fonts)"]
        PyPackages["Python packages:<br/>matplotlib, numpy,<br/>pandas, jupyter_client,<br/>ipykernel, Pillow"]
        FontFile["AlibabaPuHuiTi font<br/>(Chinese support)"]
        FontCache["Font cache rebuild"]
    end
    
    Workspace["/workspace<br/>(mounted volume)"]
    
    BaseImage --> FontConfig
    FontConfig --> PyPackages
    PyPackages --> FontFile
    FontFile --> FontCache
    FontCache --> Workspace
```

**Diagram: Docker image build layers as defined in code_interpreter_image.dockerfile**

The Dockerfile is located at [qwen_agent/tools/resource/code_interpreter_image.dockerfile:1-25](). Key components:

- **Base**: Python 3.12.12 slim image for minimal footprint
- **System Packages**: `fontconfig` for font rendering in matplotlib
- **Python Dependencies**: Scientific computing stack (numpy, pandas, matplotlib, seaborn, sympy)
- **Font Configuration**: Alibaba PuHuiTi font for Chinese character support in plots

**Sources:** [qwen_agent/tools/resource/code_interpreter_image.dockerfile:1-25]()

### Build Process

The image is built automatically on first use by the `CodeInterpreter` tool. Manual build:

```bash
cd qwen_agent/tools/resource
docker build -f code_interpreter_image.dockerfile -t qwen_agent:latest .
```

Build time depends on network conditions (downloading ~500MB of packages). The image is cached locally for subsequent uses.

### Security Considerations

The Docker container provides **basic isolation** but is not a production-grade sandbox:

- Only the specified working directory is mounted (read-write access)
- No network isolation by default
- Container runs with default user permissions

⚠️ **Warning**: As noted in [README.md:290-291](), this setup is suitable for development and testing but requires additional hardening for production use.

**Sources:** [README.md:184-189](), [README_CN.md:180-183](), [README.md:290-291]()

---

## Environment Variable Summary

| Variable | Purpose | Required | Default |
|----------|---------|----------|---------|
| `DASHSCOPE_API_KEY` | DashScope API authentication | For DashScope users | None |
| `OPENAI_API_KEY` | OpenAI-compatible API auth | If using OpenAI APIs | None |
| (Docker daemon) | Code interpreter execution | For `code_interpreter` tool | N/A |

Additional environment variables may be required for MCP server configurations. See [MCP Integration](#4.4) for details.

**Sources:** [README.md:76-78](), [README_CN.md:72-73]()

---

## Verification Steps

After installation and configuration, verify the setup:

### 1. Check Package Installation

```python
import qwen_agent
print(qwen_agent.__version__)  # Should print version number
```

The version is defined in [qwen_agent/__init__.py:15]() (currently `0.0.33`).

### 2. Verify LLM Connection

```python
from qwen_agent.llm import get_chat_model

llm = get_chat_model({
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
})

messages = [{'role': 'user', 'content': 'Hello'}]
response = llm.chat(messages=messages)
print(response)
```

### 3. Test Code Interpreter (if installed)

```python
from qwen_agent.tools.code_interpreter import CodeInterpreter

# This will build the Docker image if not already built
tool = CodeInterpreter()
result = tool.call('{"code": "print(1 + 1)"}')
print(result)
```

### 4. Verify Optional Dependencies

For RAG features:

```python
from qwen_agent.tools import DocParser, Retrieval
```

For GUI features (requires Python 3.10+):

```python
from qwen_agent.gui import WebUI
```

For MCP features:

```python
from qwen_agent.tools.mcp_manager import MCPManager
```

**Sources:** [qwen_agent/__init__.py:15-22]()

---

## Troubleshooting

### Common Issues

**Import Error for Optional Dependencies**

```
ImportError: Could not import X. Please install with pip install qwen-agent[feature]
```

**Solution**: Install the missing feature group:
```bash
pip install -U "qwen-agent[rag]"  # Example for RAG features
```

**Docker Not Running (Code Interpreter)**

```
Error: Cannot connect to Docker daemon
```

**Solution**: Start Docker Desktop or the Docker service:
```bash
# Linux
sudo systemctl start docker

# macOS/Windows: Start Docker Desktop application
```

**DashScope API Key Not Found**

```
Error: DASHSCOPE_API_KEY environment variable not set
```

**Solution**: Export the environment variable or pass it explicitly:
```bash
export DASHSCOPE_API_KEY="your_key"
```

**Gradio Version Conflict (GUI)**

```
ERROR: pip's dependency resolver does not currently take into account all the packages that are installed
```

**Solution**: Use exact versions specified in [setup.py:111-118]():
```bash
pip install gradio==5.23.1 pydantic==2.9.2
```

**MCP Import Error**

```
ImportError: Could not import mcp. Please install mcp with pip install -U mcp
```

**Solution**: MCP is an optional dependency:
```bash
pip install -U "qwen-agent[mcp]"
```

This error is caught and re-raised with instructions in [qwen_agent/tools/mcp_manager.py:42-45]().

**Sources:** [setup.py:111-118](), [qwen_agent/tools/mcp_manager.py:42-45]()

---

## Next Steps

After successful installation and verification:

1. **Basic Usage**: See [Basic Usage Examples](#7.2) for creating your first agent
2. **Configuration**: Learn about advanced `llm_cfg` options in [Configuration Guide](#7.3)
3. **Tool Development**: Explore custom tool creation in [Tool Framework & Registry](#4.1)
4. **MCP Setup**: For external tool servers, see [MCP Integration](#4.4)
5. **Web UI**: Deploy Gradio interfaces as shown in [Gradio Web Interface](#6.2)

**Sources:** [README.md:84-181](), [README_CN.md:80-177]()

---

# Page: Basic Usage Examples

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [examples/assistant_qwen3vl.py](examples/assistant_qwen3vl.py)
- [examples/cookbook_think_with_images.ipynb](examples/cookbook_think_with_images.ipynb)
- [examples/resource/hopinn.jpg](examples/resource/hopinn.jpg)
- [qwen_agent/__init__.py](qwen_agent/__init__.py)
- [qwen_agent/tools/__init__.py](qwen_agent/tools/__init__.py)
- [qwen_agent/utils/output_beautify.py](qwen_agent/utils/output_beautify.py)

</details>



This page provides practical code examples demonstrating the fundamental usage patterns of Qwen-Agent. It covers creating agents, registering custom tools, running chat interactions, and understanding the basic execution flow. This is intended as a hands-on guide for getting started with agent development.

For installation and environment setup, see [Installation & Setup](#7.1). For detailed configuration options and LLM parameters, see [Configuration Guide](#7.3). For advanced patterns like multi-agent orchestration and custom agent subclasses, see [Advanced Patterns](#7.4).

---

## Creating a Simple Agent

The simplest way to create an agent is to use `FnCallAgent` without any tools, which wraps an LLM and returns generated responses. For most use cases, you'll want to use `Assistant` which extends `FnCallAgent` with RAG capabilities.

### Example: FnCallAgent Without Tools

```python
from qwen_agent.agents import FnCallAgent

# Configure the LLM
llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
    # API key will be read from DASHSCOPE_API_KEY environment variable
}

# Create an agent without any tools
agent = FnCallAgent(
    llm=llm_cfg,
    system_message='You are a helpful assistant.',
    function_list=[]  # No tools
)

# Run the agent
messages = [{'role': 'user', 'content': 'What is the capital of France?'}]
for response in agent.run(messages=messages):
    print(response[-1]['content'])
```

When `function_list` is empty, `FnCallAgent.run()` calls `_call_llm()` to send messages directly to the LLM, streams the response back, and does not attempt tool calling. The execution loop in `_run()` will typically complete in one iteration since no function calls are detected.

**Sources:** [qwen_agent/agents/fncall_agent.py:27-121](), [README.md:86-170]()

---

## Creating Agents with Tool-Calling Capabilities

For agents that need to use tools, use `FnCallAgent` or its specialized subclass `Assistant`. These agents implement an iterative loop that detects tool calls from LLM responses, executes the tools, and feeds results back to the LLM.

### Example: Using Built-in Tools

```python
from qwen_agent.agents import Assistant

llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
}

# Create an agent with code_interpreter tool
agent = Assistant(
    llm=llm_cfg,
    system_message='You are a helpful assistant that can execute Python code.',
    function_list=['code_interpreter']  # Built-in tool from TOOL_REGISTRY
)

messages = [{'role': 'user', 'content': 'Calculate the sum of numbers from 1 to 100'}]
for response in agent.run(messages=messages):
    print(response[-1]['content'])
```

The `code_interpreter` tool executes Python code in an isolated Docker container via the `CodeInterpreter` class. Before using it, ensure Docker is installed and running on your system. The agent will automatically call `CodeInterpreter.call()` when the LLM generates a function call.

**Tool-Calling Execution Flow in FnCallAgent._run():**

```mermaid
flowchart TD
    Start["FnCallAgent.run(messages)"] --> Prep["Preprocess: _preprocess_messages()"]
    Prep --> Init["Initialize loop counter:\nMAX_LLM_CALL_PER_RUN"]
    Init --> CallLLM["_call_llm(messages, functions)"]
    CallLLM --> Stream["Stream response chunks\n(yield to caller)"]
    Stream --> Detect["_detect_tool(response)"]
    
    Detect --> HasTool{"Tool call in response?"}
    HasTool -->|"Yes"| Lookup["Look up in self.function_map"]
    Lookup --> CallTool["tool.call(params, files)"]
    CallTool --> WrapResult["Create Message(role=FUNCTION)"]
    WrapResult --> AppendMsg["Append to messages"]
    AppendMsg --> Decrement["Decrement counter"]
    Decrement --> CheckLimit{"Counter > 0?"}
    CheckLimit -->|"Yes"| CallLLM
    CheckLimit -->|"No"| End["Return messages"]
    
    HasTool -->|"No"| End
```

**Sources:** [qwen_agent/agents/fncall_agent.py:73-121](), [qwen_agent/agent.py:91-131]()

---

## Creating and Registering Custom Tools

Custom tools extend agent capabilities by providing new functions. Tools are Python classes that inherit from `BaseTool` and use the `@register_tool` decorator for automatic registration.

### Custom Tool Structure

**Tool Registration and Initialization:**

```mermaid
classDiagram
    class BaseTool {
        +str name
        +dict function
        +call(params, **kwargs) str
    }
    
    class MyImageGen {
        +str description
        +list parameters
        +call(params, **kwargs) str
    }
    
    class TOOL_REGISTRY {
        <<global dict>>
    }
    
    class register_tool {
        <<decorator>>
        +__call__(cls)
    }
    
    BaseTool <|-- MyImageGen
    register_tool --> TOOL_REGISTRY : "adds tool class to"
    MyImageGen --> register_tool : "@register_tool('my_image_gen')"
    
    class FnCallAgent {
        +dict function_map
        +list function_list
        +_init_tool(tool) BaseTool
    }
    
    FnCallAgent --> TOOL_REGISTRY : "_init_tool() looks up by name"
    TOOL_REGISTRY --> FnCallAgent : "returns tool instance"
    FnCallAgent --> MyImageGen : "stores in function_map"
```

### Example: Image Generation Tool

```python
import json5
import urllib.parse
from qwen_agent.tools.base import BaseTool, register_tool

@register_tool('my_image_gen')
class MyImageGen(BaseTool):
    # Description tells the agent what this tool does
    description = 'AI painting (image generation) service, input text description, and return the image URL drawn based on text information.'
    
    # Parameters define the tool's input schema
    parameters = [{
        'name': 'prompt',
        'type': 'string',
        'description': 'Detailed description of the desired image content, in English',
        'required': True
    }]

    def call(self, params: str, **kwargs) -> str:
        # params is a JSON string generated by the LLM
        prompt = json5.loads(params)['prompt']
        prompt = urllib.parse.quote(prompt)
        return json5.dumps(
            {'image_url': f'https://image.pollinations.ai/prompt/{prompt}'},
            ensure_ascii=False)
```

### Using the Custom Tool

```python
from qwen_agent.agents import Assistant

llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
}

# Reference the tool by its registered name
agent = Assistant(
    llm=llm_cfg,
    system_message='You can generate images based on user descriptions.',
    function_list=['my_image_gen']
)

messages = [{'role': 'user', 'content': 'Draw a picture of a sunset over mountains'}]
for response in agent.run(messages=messages):
    print(response[-1].content)
```

**Tool Registration Patterns:**

| Registration Method | Example | Use Case |
|---------------------|---------|----------|
| By name (string) | `function_list=['code_interpreter']` | Built-in tools from `TOOL_REGISTRY` |
| By name with config (dict) | `function_list=[{'name': 'code_interpreter', 'timeout': 30}]` | Built-in tools with custom parameters |
| By class instance | `function_list=[MyImageGen()]` | Custom tool instances with initialization |
| By decorator | `@register_tool('my_tool')` | Makes custom tools available by name |

**Sources:** [README.md:101-121](), [qwen_agent/tools/base.py:1-100](), [qwen_agent/agents/fncall_agent.py:30-71]()

---

## Agent Chat Loop Pattern

Agents support both streaming and non-streaming execution modes. The standard pattern uses streaming to provide real-time responses.

### Streaming Chat Loop

```python
from qwen_agent.agents import Assistant
from qwen_agent.utils.output_beautify import typewriter_print

llm_cfg = {'model': 'qwen-max-latest', 'model_type': 'qwen_dashscope'}

agent = Assistant(
    llm=llm_cfg,
    system_message='You are a helpful assistant.',
    function_list=['code_interpreter']
)

# Maintain conversation history
messages = []

while True:
    # Get user input
    query = input('user query: ')
    messages.append({'role': 'user', 'content': query})
    
    # Stream agent responses
    response = []
    response_plain_text = ''
    print('bot response:')
    for response in agent.run(messages=messages):
        # Display streaming output with formatted tool calls
        response_plain_text = typewriter_print(response, response_plain_text)
    
    # Append bot responses to history
    messages.extend(response)
```

**Message Flow During Chat with Tool Call:**

```mermaid
sequenceDiagram
    participant User
    participant ChatLoop
    participant FnCallAgent
    participant LLM as "BaseChatModel.chat()"
    participant Tool as "CodeInterpreter.call()"
    
    User->>ChatLoop: "Input query"
    ChatLoop->>ChatLoop: "messages.append({'role':'user','content':query})"
    ChatLoop->>FnCallAgent: "run(messages)"
    
    FnCallAgent->>FnCallAgent: "_preprocess_messages()"
    
    loop "MAX_LLM_CALL_PER_RUN iterations"
        FnCallAgent->>LLM: "_call_llm(messages, functions)"
        LLM-->>FnCallAgent: "Stream response chunks"
        FnCallAgent-->>ChatLoop: "yield response (partial)"
        ChatLoop->>User: "typewriter_print(response)"
        
        FnCallAgent->>FnCallAgent: "_detect_tool(response)"
        
        opt "function_call detected"
            FnCallAgent->>Tool: "call(params, files, **kwargs)"
            Tool-->>FnCallAgent: "result (JSON string)"
            FnCallAgent->>FnCallAgent: "Create Message(role=FUNCTION,\nname=tool_name, content=result)"
            FnCallAgent->>FnCallAgent: "messages.append(FUNCTION msg)"
        end
    end
    
    FnCallAgent-->>ChatLoop: "return messages"
    ChatLoop->>ChatLoop: "messages.extend(response)"
```

### Non-Streaming Alternative

For simpler use cases where real-time display is not needed:

```python
messages = [{'role': 'user', 'content': 'What is 2+2?'}]
response = agent.run_nonstream(messages=messages)
print(response[-1].content)  # '2+2 equals 4.'
```

The `run_nonstream()` method calls `run()` internally but only returns the final response instead of yielding intermediate chunks.

**Sources:** [README.md:156-170](), [qwen_agent/agents/fncall_agent.py:73-121](), [qwen_agent/utils/output_beautify.py:28-49]()

---

## Example: Multimodal Agent with Vision Tools

Qwen-Agent supports multimodal agents using vision-language models like `qwen3-vl-plus`. This example demonstrates using built-in vision tools:

```python
from qwen_agent.agents import FnCallAgent

llm_cfg = {
    'model': 'qwen3-vl-plus',
    'model_type': 'qwenvl_dashscope',
    # Alternatively, use local vLLM server:
    # 'model_type': 'qwenvl_oai',
    # 'model': 'qwen3-vl-235b-a22b-instruct',
    # 'model_server': 'http://localhost:8000/v1',
}

# Vision tools for image analysis
tools = [
    'image_zoom_in_tool',  # Zoom into image regions (bbox_2d coords)
    'image_search',        # Search for similar images
    'web_search',          # Web search
]

agent = FnCallAgent(
    llm=llm_cfg,
    function_list=tools,
)

# Multimodal message with image and text
messages = [{
    'role': 'user',
    'content': [
        {'image': 'https://example.com/dog.jpg'},
        {'text': 'What breed is this dog?'}
    ]
}]

for response in agent.run(messages=messages):
    print(response[-1]['content'])
```

The `image_zoom_in_tool` allows the agent to request zoomed-in views of specific regions using normalized bounding box coordinates `[x_min, y_min, x_max, y_max]` in range `[0, 1000]`.

**Sources:** [examples/assistant_qwen3vl.py:1-71](), [examples/cookbook_think_with_images.ipynb:1-165](), [qwen_agent/tools/image_zoom_in_qwen3vl.py]()

---

## Complete Example: Multi-Tool Agent with RAG

This example combines custom tools, built-in tools, and file reading capabilities:

```python
import pprint
import urllib.parse
import json5
from qwen_agent.agents import Assistant
from qwen_agent.tools.base import BaseTool, register_tool
from qwen_agent.utils.output_beautify import typewriter_print


# Step 1: Define a custom tool
@register_tool('my_image_gen')
class MyImageGen(BaseTool):
    description = 'AI painting (image generation) service, input text description, and return the image URL drawn based on text information.'
    parameters = [{
        'name': 'prompt',
        'type': 'string',
        'description': 'Detailed description of the desired image content, in English',
        'required': True
    }]

    def call(self, params: str, **kwargs) -> str:
        prompt = json5.loads(params)['prompt']
        prompt = urllib.parse.quote(prompt)
        return json5.dumps(
            {'image_url': f'https://image.pollinations.ai/prompt/{prompt}'},
            ensure_ascii=False)


# Step 2: Configure LLM
llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
    'generate_cfg': {
        'top_p': 0.8
    }
}

# Step 3: Create agent with multiple tools and file reading
system_instruction = '''After receiving the user's request, you should:
- first draw an image and obtain the image url,
- then run code `request.get(image_url)` to download the image,
- and finally select an image operation from the given document to process the image.
Please show the image using `plt.show()`.'''

tools = ['my_image_gen', 'code_interpreter']
files = ['./examples/resource/doc.pdf']  # Agent can read this PDF

bot = Assistant(
    llm=llm_cfg,
    system_message=system_instruction,
    function_list=tools,
    files=files
)

# Step 4: Run chat loop
messages = []
while True:
    query = input('\nuser query: ')
    messages.append({'role': 'user', 'content': query})
    response = []
    response_plain_text = ''
    print('bot response:')
    for response in bot.run(messages=messages):
        response_plain_text = typewriter_print(response, response_plain_text)
    messages.extend(response)
```

**Tool Integration Flow (function_list → function_map → execution):**

```mermaid
graph TB
    CustomDef["Define custom tool:\n@register_tool('my_image_gen')\nclass MyImageGen(BaseTool)"]
    
    Registry["TOOL_REGISTRY\n(global dict in tools/base.py)"]
    
    BuiltIn["Built-in tools registered:\nCodeInterpreter, DocParser,\nRetrieval, ImageGen, etc."]
    
    AgentInit["Agent initialization:\nAssistant(function_list=['my_image_gen',\n'code_interpreter'], ...)"]
    
    InitTool["FnCallAgent.__init__() calls:\nself._init_tool(tool)\nfor each tool in function_list"]
    
    Lookup["_init_tool(tool):\n1. If string: TOOL_REGISTRY.get(tool)\n2. If dict: TOOL_REGISTRY.get(tool['name'])\n3. If instance: use directly"]
    
    FunctionMap["Store in self.function_map:\n{'my_image_gen': MyImageGen(),\n'code_interpreter': CodeInterpreter()}"]
    
    Runtime["During run():\n_detect_tool() finds 'my_image_gen'\nin LLM response"]
    
    Execute["self.function_map['my_image_gen'].call(params)"]
    
    CustomDef --> Registry
    BuiltIn --> Registry
    Registry --> Lookup
    AgentInit --> InitTool
    InitTool --> Lookup
    Lookup --> FunctionMap
    FunctionMap --> Runtime
    Runtime --> Execute
```

**Sources:** [README.md:92-170](), [qwen_agent/agents/fncall_agent.py:30-71](), [qwen_agent/tools/__init__.py:1-54]()

---

## Using Different LLM Backends

Qwen-Agent supports multiple LLM backends through the `llm_cfg` parameter:

### DashScope (Alibaba Cloud)

```python
llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
    # API key from DASHSCOPE_API_KEY environment variable
}
```

### OpenAI-Compatible APIs (vLLM, Ollama)

```python
llm_cfg = {
    'model': 'Qwen2.5-7B-Instruct',
    'model_server': 'http://localhost:8000/v1',  # base_url, also api_base
    'api_key': 'EMPTY',
    # model_type will be auto-detected as 'oai' based on model_server presence
}
```

### Local Models (OpenVINO or HuggingFace Transformers)

```python
# Using OpenVINO for Intel hardware acceleration
llm_cfg = {
    'model': 'Qwen/Qwen2.5-7B-Instruct',
    'model_type': 'qwen_openvino',
    'ov_model_dir': './ov_models/Qwen2.5-7B-Instruct',
}

# Using HuggingFace Transformers
llm_cfg = {
    'model': 'Qwen/Qwen2.5-7B-Instruct',
    'model_type': 'qwen_transformers',
    'device': 'cuda',
}
```

The factory function in `qwen_agent.llm` automatically selects the appropriate `BaseChatModel` subclass based on `model_type`. If `model_type` is not specified, it uses heuristic detection: presence of `model_server` suggests OpenAI-compatible API, `ov_model_dir` suggests OpenVINO, otherwise defaults to DashScope.

**Sources:** [README.md:124-140](), [README.md:241-274]()

---

## Message Format and Types

Agents accept messages as either dictionaries or `Message` objects. The `Agent._preprocess_messages()` method in [qwen_agent/agent.py:91-131]() automatically converts input formats.

```python
# Using dictionaries (recommended for simplicity)
messages = [
    {'role': 'user', 'content': 'Hello'},
    {'role': 'assistant', 'content': 'Hi there!'}
]

# Using Message objects (for type safety)
from qwen_agent.llm.schema import Message, CONTENT
messages = [
    Message(role='user', content='Hello'),
    Message(role='assistant', content='Hi there!')
]
```

**Message Roles (from qwen_agent.llm.schema):**
- `USER = 'user'`: User input messages
- `ASSISTANT = 'assistant'`: Agent/LLM-generated responses
- `SYSTEM = 'system'`: System-level instructions
- `FUNCTION = 'function'`: Tool execution results (includes `name` field for tool name)

**Multimodal Content:**
Content can be a string or a list of content items for multimodal messages:
```python
# Text-only
{'role': 'user', 'content': 'Describe this image'}

# Multimodal (text + image)
{'role': 'user', 'content': [
    {'text': 'Describe this image'},
    {'image': 'https://example.com/image.jpg'}
]}
```

The `Message` class in [qwen_agent/llm/schema.py]() handles serialization. When agents yield responses via `run()`, the output format matches the input: dictionaries in → dictionaries out, `Message` objects in → `Message` objects out.

**Sources:** [qwen_agent/agent.py:91-131](), [qwen_agent/llm/schema.py:1-100](), [examples/cookbook_think_with_images.ipynb:118-124]()

---

## Quick Reference: Agent Types

| Agent Class | Purpose | Key Features |
|-------------|---------|--------------|
| `BasicAgent` | Simple LLM wrapper | No tools, direct LLM interaction |
| `FnCallAgent` | Function-calling agent | Iterative tool-calling loop, supports custom tools |
| `Assistant` | RAG-enabled agent | Tool calling + file reading + knowledge retrieval |
| `ReActChat` | ReAct-pattern agent | Text-based reasoning with tools |

For multi-agent coordination, see [Multi-Agent Coordination](#2.5). For custom agent development, see [Advanced Patterns](#7.4).

**Sources:** [qwen_agent/agent.py:31-270](), [qwen_agent/agents/fncall_agent.py:27-121](), [qwen_agent/agents/assistant.py:81-150](), [qwen_agent/agents/react_chat.py:50-152]()

---

# Page: Configuration Guide

# Configuration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [qwen_agent/__init__.py](qwen_agent/__init__.py)
- [qwen_agent/llm/base.py](qwen_agent/llm/base.py)
- [qwen_agent/llm/function_calling.py](qwen_agent/llm/function_calling.py)
- [qwen_agent/utils/output_beautify.py](qwen_agent/utils/output_beautify.py)

</details>



This document provides a comprehensive reference for configuring Qwen-Agent components, including LLM model services, generation parameters, tool settings, and RAG capabilities. It covers the configuration dictionaries and parameters that control agent behavior at runtime.

For basic usage examples demonstrating these configurations in practice, see [Basic Usage Examples](#7.2). For advanced customization patterns, see [Advanced Patterns](#7.4).

---

## LLM Configuration Structure

The `llm_cfg` dictionary is the primary configuration object passed when instantiating agents or LLM classes. It defines the model service connection, generation parameters, and behavior flags.

### Basic Configuration Schema

```mermaid
graph TB
    subgraph "llm_cfg Dictionary"
        Model["model<br/>(str)<br/>Model identifier"]
        ModelType["model_type<br/>(str)<br/>Service provider"]
        APIKey["api_key<br/>(Optional[str])<br/>Authentication key"]
        ModelServer["model_server<br/>(Optional[str])<br/>API base URL"]
        GenerateCfg["generate_cfg<br/>(Optional[Dict])<br/>Generation parameters"]
        CacheDir["cache_dir<br/>(Optional[str])<br/>Response cache location"]
    end
    
    subgraph "Service-Specific Paths"
        DashScope["DashScope Service<br/>model_type='qwen_dashscope'"]
        OpenAICompat["OpenAI-Compatible<br/>model_type='oai'"]
    end
    
    subgraph "Environment Variables"
        EnvDashScope["DASHSCOPE_API_KEY"]
        EnvRawAPI["QWEN_AGENT_USE_RAW_API"]
    end
    
    Model --> DashScope
    Model --> OpenAICompat
    ModelType --> DashScope
    ModelType --> OpenAICompat
    APIKey -.->|falls back to| EnvDashScope
    ModelServer --> OpenAICompat
    
    DashScope -.->|auto-configures| GenerateCfg
    EnvRawAPI -.->|overrides| GenerateCfg
```

**Sources**: [README.md:123-139](), [qwen_agent/llm/base.py:78-109]()

### DashScope Configuration

DashScope is Alibaba Cloud's model service platform. Configuration requires only the model name and API key:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `model` | str | Model identifier (e.g., `qwen-max-latest`, `qwen3-32b`) | Required |
| `model_type` | str | Must be `'qwen_dashscope'` | Required |
| `api_key` | str | DashScope API key | Falls back to `DASHSCOPE_API_KEY` env var |

**Example**:
```python
llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
    'api_key': 'YOUR_DASHSCOPE_API_KEY',  # Optional if env var is set
}
```

**Automatic Behavior**:
- Sets `incremental_output=True` automatically for streaming [qwen_agent/llm/base.py:86-87]()
- For `qwen3-max`, automatically enables `use_raw_api=True` [qwen_agent/llm/base.py:92-96]()

**Sources**: [README.md:123-128](), [qwen_agent/llm/base.py:86-96]()

### OpenAI-Compatible Configuration

For self-hosted or OpenAI-compatible services (vLLM, Ollama, etc.):

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `model` | str | Model identifier (e.g., `Qwen2.5-7B-Instruct`) | Required |
| `model_type` | str | Default is `'oai'` (can be omitted) | `'oai'` |
| `model_server` | str | Base URL / API endpoint (e.g., `http://localhost:8000/v1`) | Required |
| `api_key` | str | API key (can be `'EMPTY'` for local services) | `'EMPTY'` |

**Example**:
```python
llm_cfg = {
    'model': 'Qwen2.5-7B-Instruct',
    'model_server': 'http://localhost:8000/v1',
    'api_key': 'EMPTY',
}
```

**Sources**: [README.md:130-133](), [README.md:249-252]()

---

## Generation Configuration (generate_cfg)

The `generate_cfg` nested dictionary controls LLM generation behavior, function calling modes, and token management.

### Configuration Flow

```mermaid
graph LR
    subgraph "Input"
        UserCfg["llm_cfg with<br/>generate_cfg"]
        ExtraCfg["extra_generate_cfg<br/>(runtime override)"]
    end
    
    subgraph "Processing"
        Merge["merge_generate_cfgs()"]
        Extract["Extract special<br/>parameters"]
        APIParams["Remaining parameters<br/>sent to model API"]
    end
    
    subgraph "Special Parameters"
        MaxRetries["max_retries"]
        UseRawAPI["use_raw_api"]
        MaxInputTokens["max_input_tokens"]
        FnCallType["fncall_prompt_type"]
        ThoughtInContent["thought_in_content"]
        ParallelFn["parallel_function_calls"]
        FnChoice["function_choice"]
    end
    
    subgraph "API Parameters"
        TopP["top_p"]
        Temperature["temperature"]
        Seed["seed"]
        Stop["stop"]
        EnableThinking["enable_thinking"]
    end
    
    UserCfg --> Merge
    ExtraCfg --> Merge
    Merge --> Extract
    Extract --> APIParams
    
    Extract --> MaxRetries
    Extract --> UseRawAPI
    Extract --> MaxInputTokens
    Extract --> FnCallType
    Extract --> ThoughtInContent
    Extract --> ParallelFn
    Extract --> FnChoice
    
    APIParams --> TopP
    APIParams --> Temperature
    APIParams --> Seed
    APIParams --> Stop
    APIParams --> EnableThinking
```

**Sources**: [qwen_agent/llm/base.py:82-84](), [qwen_agent/llm/base.py:176-184](), [qwen_agent/llm/function_calling.py:27-39]()

### Standard Generation Parameters

Parameters passed directly to the model API:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `top_p` | float | Nucleus sampling threshold (0.0-1.0) | Model default |
| `temperature` | float | Sampling temperature | Model default |
| `seed` | int | Random seed for reproducibility | Random (0 to 2³⁰) |
| `stop` | List[str] | Stop sequences | `[]` |
| `max_tokens` | int | Maximum tokens to generate | Model default |

**Example**:
```python
llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
    'generate_cfg': {
        'top_p': 0.8,
        'temperature': 0.7,
        'seed': 42,
        'stop': ['Observation:', '\n\n'],
    }
}
```

**Sources**: [README.md:136-138](), [qwen_agent/llm/base.py:176-184]()

### Token Management Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `max_input_tokens` | int | Maximum input context length; triggers truncation if exceeded | `DEFAULT_MAX_INPUT_TOKENS` (58000) |
| `seed` | int | Random seed for generation | Auto-generated random value |

The `max_input_tokens` parameter controls input truncation behavior. When the message history exceeds this limit, [qwen_agent/llm/base.py:190-195]() invokes `_truncate_input_messages_roughly()` to intelligently truncate messages while preserving system messages, the last user turn, and function call context.

**Truncation Strategy** [qwen_agent/llm/base.py:602-804]():
1. **System message preservation**: Always kept in full
2. **Turn-based removal**: Removes complete conversation turns (user + assistant + function results)
3. **Function result minimization**: Truncates or omits function results first
4. **Last turn protection**: Preserves the most recent user query and its context

**Sources**: [qwen_agent/llm/base.py:190-195](), [qwen_agent/llm/base.py:602-804](), [README.md:257-258]()

### Function Calling Configuration

```mermaid
graph TB
    subgraph "Function Calling Parameters"
        FnCallType["fncall_prompt_type<br/>(str)<br/>Template format"]
        ParallelFn["parallel_function_calls<br/>(bool)<br/>Allow parallel calls"]
        FnChoice["function_choice<br/>(str)<br/>Call selection mode"]
        ThoughtInContent["thought_in_content<br/>(bool)<br/>Reasoning format"]
    end
    
    subgraph "fncall_prompt_type Options"
        Nous["'nous'<br/>(default, recommended)<br/>NousFnCallPrompt"]
        Qwen["'qwen'<br/>(legacy)<br/>QwenFnCallPrompt"]
    end
    
    subgraph "function_choice Options"
        Auto["'auto'<br/>Model decides"]
        None_["'none'<br/>Disable tool calling"]
        Specific["'tool_name'<br/>Force specific tool"]
    end
    
    subgraph "thought_in_content Modes"
        ModeTrue["True:<br/>Reasoning in content<br/>&lt;think&gt;...&lt;/think&gt;answer"]
        ModeFalse["False (default):<br/>Separate fields<br/>reasoning_content + content"]
    end
    
    FnCallType --> Nous
    FnCallType --> Qwen
    
    FnChoice --> Auto
    FnChoice --> None_
    FnChoice --> Specific
    
    ThoughtInContent --> ModeTrue
    ThoughtInContent --> ModeFalse
```

**Sources**: [qwen_agent/llm/function_calling.py:27-39](), [README.md:255-262]()

#### Function Calling Template (`fncall_prompt_type`)

Controls how function definitions are formatted in prompts:

| Value | Description | Use Case |
|-------|-------------|----------|
| `'nous'` | NousFnCallPrompt format (default) | Recommended for Qwen3, QwQ-32B, Qwen2.5 series |
| `'qwen'` | Legacy QwenFnCallPrompt format | Backward compatibility with older templates |

The template type determines message preprocessing [qwen_agent/llm/function_calling.py:27-39]() and adds template-specific stop words [qwen_agent/llm/function_calling.py:31-32]().

**Sources**: [qwen_agent/llm/function_calling.py:27-39](), [README.md:261-262]()

#### Parallel Function Calls (`parallel_function_calls`)

| Value | Behavior |
|-------|----------|
| `False` (default) | Single function call per LLM response |
| `True` | Multiple function calls in one response |

When enabled, the agent can invoke multiple tools simultaneously. The preprocessing and postprocessing logic [qwen_agent/llm/function_calling.py:59-81]() handles parallel function call formatting and parsing.

**Sources**: [qwen_agent/llm/function_calling.py:63](), [README_CN.md:230]()

#### Function Choice (`function_choice`)

Controls tool selection behavior:

| Value | Description | Effect |
|-------|-------------|--------|
| `'auto'` (default) | Model decides whether to call functions | Standard function calling mode |
| `'none'` | Disable function calling | Removes function call formatting; converts history to plain text [qwen_agent/llm/function_calling.py:84-118]() |
| `'tool_name'` | Force a specific tool | Must match a tool in `function_list` |

Validation occurs at [qwen_agent/llm/base.py:202-209]().

**Sources**: [qwen_agent/llm/base.py:202-209](), [qwen_agent/llm/function_calling.py:52-53]()

#### Reasoning Content Format (`thought_in_content`)

Controls how model reasoning is represented:

| Value | Format | Use Case |
|-------|--------|----------|
| `False` (default) | Separate `reasoning_content` and `content` fields | Models with native reasoning support |
| `True` | Reasoning embedded in content as `` | Legacy format or models without reasoning field |

This affects postprocessing logic at [qwen_agent/llm/function_calling.py:80]().

**Sources**: [README.md:257-259](), [qwen_agent/llm/function_calling.py:80]()

---

## Advanced Configuration Parameters

### Raw API Mode (`use_raw_api`)

Bypasses Qwen-Agent's function calling preprocessing and uses the model service's native tool call interface:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `use_raw_api` | bool | Use native API tool calling | `False` (enabled automatically for `qwen3-max`) |

**Behavior**:
- When `True`: Tools are passed as-is in OpenAI format; model API parses tool calls [qwen_agent/llm/base.py:220-223]()
- When `False`: Qwen-Agent handles tool call formatting via `fncall_prompt`

**Environment Variable Override**: Set `QWEN_AGENT_USE_RAW_API=true` [qwen_agent/llm/base.py:89-91]()

**Usage Recommendation**: Enable for Qwen3-Coder with vLLM using `--enable-auto-tool-choice` and `--tool-call-parser hermes` flags [README.md:81]().

**Sources**: [qwen_agent/llm/base.py:89-96](), [qwen_agent/llm/base.py:220-223](), [README.md:263-264](), [README.md:81]()

### Retry Configuration (`max_retries`)

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `max_retries` | int | Maximum retry attempts on service errors | `0` |

Retry logic [qwen_agent/llm/base.py:807-865]() uses exponential backoff for transient errors (rate limits, server errors) but immediately raises on client errors (400 status) or harmful content flags.

**Sources**: [qwen_agent/llm/base.py:83](), [qwen_agent/llm/base.py:807-865]()

### Response Caching (`cache_dir`)

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `cache_dir` | str | Directory for caching LLM responses | `None` (disabled) |

When set, enables disk-based caching using `diskcache` library [qwen_agent/llm/base.py:98-109](). Cache key includes messages, functions, and generate_cfg [qwen_agent/llm/base.py:158-159]().

**Sources**: [qwen_agent/llm/base.py:82](), [qwen_agent/llm/base.py:98-109](), [qwen_agent/llm/base.py:157-167]()

---

## Tool Configuration

Tools are configured via the `function_list` parameter when instantiating agents. Tool-specific settings may be passed through additional agent parameters.

### Tool Selection

```mermaid
graph TB
    subgraph "Agent Initialization"
        FunctionList["function_list<br/>(List[str or dict])<br/>Tool identifiers"]
        ToolRegistry["TOOL_REGISTRY<br/>Global tool classes"]
        FunctionMap["agent.function_map<br/>(Dict[str, BaseTool])<br/>Instantiated tools"]
    end
    
    subgraph "Tool Name Resolution"
        BuiltInName["Built-in tool name<br/>'code_interpreter'<br/>'retrieval'"]
        CustomName["Custom tool name<br/>'my_image_gen'"]
        ToolDict["Tool dict with<br/>name, description,<br/>parameters"]
    end
    
    subgraph "Configuration Sources"
        AgentParams["Agent init params<br/>rag_cfg, ci_cfg"]
        ToolParams["Tool-specific params<br/>from function_list dict"]
        DefaultParams["Tool class defaults"]
    end
    
    FunctionList --> BuiltInName
    FunctionList --> CustomName
    FunctionList --> ToolDict
    
    BuiltInName --> ToolRegistry
    CustomName --> ToolRegistry
    
    ToolRegistry --> FunctionMap
    
    AgentParams --> FunctionMap
    ToolParams --> FunctionMap
    DefaultParams --> FunctionMap
```

**Sources**: [README.md:147](), [README.md:100-111]()

### Built-in Tool Names

| Tool Name | Description | Configuration |
|-----------|-------------|---------------|
| `'code_interpreter'` | Executes Python code in Docker | Requires Docker; see [Code Interpreter Configuration](#code-interpreter-configuration) |
| `'image_gen'` | Image generation service | API key required |
| `'retrieval'` | RAG document search | Configured via `files` parameter; see [RAG Configuration](#rag-configuration) |
| `'doc_parser'` | Document parsing (PDF, DOCX, etc.) | Automatic |
| `'amap_weather'` | Weather API | API key required |

Custom tools registered with `@register_tool` decorator use their registration name [README.md:100-111]().

**Sources**: [README.md:147]()

### Code Interpreter Configuration

The `code_interpreter` tool requires Docker and supports workspace customization:

**Agent-level Configuration**:
```python
from qwen_agent.agents import ReActChat

bot = ReActChat(
    llm=llm_cfg,
    function_list=['code_interpreter'],
    code_interpreter_cfg={
        'work_dir': '/path/to/workspace',  # Custom workspace directory
    }
)
```

**Environment Requirements**:
- Docker must be installed and running [README.md:187]()
- First use triggers container image build [README.md:187]()

**Default Behavior**:
- Creates isolated Docker container per agent instance
- Workspace mounted to container for file access
- Jupyter kernel manages code execution
- Container lifecycle managed automatically

For implementation details, see [Code Interpreter](#4.2) documentation.

**Sources**: [README.md:147](), [README.md:183-187]()

---

## RAG Configuration

RAG (Retrieval-Augmented Generation) capabilities are configured through agent initialization parameters. The `Assistant` agent provides built-in RAG support.

### RAG Parameter Structure

```mermaid
graph TB
    subgraph "Agent Parameters"
        Files["files<br/>(List[str])<br/>Document paths or URLs"]
        SystemFiles["system_files<br/>(List[str])<br/>System-level documents"]
        RAGCfg["rag_cfg<br/>(Optional[Dict])<br/>RAG searcher config"]
    end
    
    subgraph "Document Processing Pipeline"
        DocParser["DocParser<br/>Parse PDF/DOCX/HTML"]
        Chunking["Document Chunking<br/>split_doc_to_chunk()"]
        Embedding["Embedding<br/>(if configured)"]
        Storage["Vector/Keyword Storage"]
    end
    
    subgraph "Memory Agent"
        MemoryRun["Memory.run()<br/>Extract query + docs"]
        Retrieval["Retrieval Tool<br/>Search documents"]
        KnowledgePrompt["Prepend knowledge<br/>to messages"]
    end
    
    subgraph "RAG Searcher Types"
        HybridSearch["HybridSearch<br/>BM25 + Vector"]
        KeywordSearch["KeywordSearch<br/>BM25 only"]
        VectorSearch["VectorSearch<br/>Embeddings only"]
    end
    
    Files --> DocParser
    SystemFiles --> DocParser
    
    DocParser --> Chunking
    Chunking --> Embedding
    Embedding --> Storage
    
    Storage --> Retrieval
    RAGCfg --> HybridSearch
    RAGCfg --> KeywordSearch
    RAGCfg --> VectorSearch
    
    Files --> MemoryRun
    MemoryRun --> Retrieval
    Retrieval --> KnowledgePrompt
```

**Sources**: [README.md:148]()

### Files Parameter

The `files` parameter provides documents to the agent for RAG:

```python
from qwen_agent.agents import Assistant

bot = Assistant(
    llm=llm_cfg,
    function_list=['code_interpreter'],
    files=[
        './path/to/local.pdf',
        'https://example.com/remote.pdf',
        './data/report.docx',
    ]
)
```

**Supported Formats**:
- Local file paths
- HTTP/HTTPS URLs
- PDF, DOCX, PPTX, HTML, TXT, Markdown

**Processing**:
1. Documents are parsed by `DocParser` tool
2. Content is chunked for retrieval
3. Chunks are stored in RAG index
4. Retrieval occurs automatically during queries

**Sources**: [README.md:148]()

### System Files Parameter

`system_files` provides additional context documents that are always retrieved:

```python
bot = Assistant(
    llm=llm_cfg,
    files=['./user_doc.pdf'],
    system_files=['./system_manual.pdf'],  # Always included in context
)
```

**Difference from `files`**:
- `files`: Retrieved based on query relevance
- `system_files`: Always included in context (not query-dependent)

### RAG Searcher Configuration

The `rag_cfg` parameter customizes the retrieval mechanism:

```python
bot = Assistant(
    llm=llm_cfg,
    files=['./documents/*.pdf'],
    rag_cfg={
        'similarity_top_k': 5,         # Top K documents to retrieve
        'chunk_size': 800,             # Characters per chunk
        'chunk_overlap': 100,          # Overlap between chunks
        'searcher_type': 'hybrid',     # 'hybrid', 'keyword', or 'vector'
        'emb_model': 'text-embedding-v1',  # Embedding model for vector search
    }
)
```

**Available Parameters**:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `similarity_top_k` | int | Number of chunks to retrieve | `5` |
| `chunk_size` | int | Maximum characters per chunk | `800` |
| `chunk_overlap` | int | Overlap between consecutive chunks | `100` |
| `searcher_type` | str | Search algorithm: `'hybrid'`, `'keyword'`, `'vector'` | `'hybrid'` |
| `emb_model` | str | Embedding model for vector search | Model-dependent |

**Searcher Types**:
- `'hybrid'`: Combines BM25 keyword search with vector similarity
- `'keyword'`: BM25-only search (faster, no embedding required)
- `'vector'`: Embedding-based similarity search (requires `emb_model`)

For advanced RAG patterns and examples, see [RAG System](#2.3) and [Advanced RAG Examples](README.md:276-278).

**Sources**: [README.md:276-278]()

---

## Complete Configuration Example

```python
from qwen_agent.agents import Assistant

# Complete configuration combining all aspects
llm_cfg = {
    # Model service configuration
    'model': 'qwen3-32b',
    'model_type': 'qwen_dashscope',
    'api_key': 'YOUR_DASHSCOPE_API_KEY',
    
    # Alternative: OpenAI-compatible service
    # 'model': 'Qwen2.5-7B-Instruct',
    # 'model_server': 'http://localhost:8000/v1',
    # 'api_key': 'EMPTY',
    
    # Response caching
    'cache_dir': './llm_cache',
    
    # Generation configuration
    'generate_cfg': {
        # Standard parameters
        'top_p': 0.8,
        'temperature': 0.7,
        'seed': 42,
        'stop': ['Observation:', '\n\nUser:'],
        'max_tokens': 2000,
        
        # Token management
        'max_input_tokens': 58000,
        
        # Function calling
        'fncall_prompt_type': 'nous',
        'parallel_function_calls': True,
        'function_choice': 'auto',
        'thought_in_content': False,
        
        # Advanced flags
        'use_raw_api': False,
        'max_retries': 3,
    }
}

# Agent configuration with tools and RAG
bot = Assistant(
    llm=llm_cfg,
    
    # System prompt
    system_message='You are a helpful assistant with access to tools and documents.',
    
    # Tool configuration
    function_list=[
        'code_interpreter',
        'my_custom_tool',
    ],
    
    # Code interpreter settings
    code_interpreter_cfg={
        'work_dir': './code_workspace',
    },
    
    # RAG configuration
    files=['./docs/*.pdf', 'https://example.com/doc.pdf'],
    system_files=['./system_context.txt'],
    rag_cfg={
        'similarity_top_k': 5,
        'chunk_size': 800,
        'chunk_overlap': 100,
        'searcher_type': 'hybrid',
        'emb_model': 'text-embedding-v1',
    }
)

# Runtime configuration override
messages = [{'role': 'user', 'content': 'Analyze the data'}]

for response in bot.run(
    messages=messages,
    extra_generate_cfg={
        'temperature': 0.5,  # Override for this specific call
    }
):
    print(response)
```

**Sources**: [README.md:123-139](), [README.md:240-274](), [README_CN.md:232-266]()

---

## Configuration Resolution Order

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        EnvVars["1. Environment Variables<br/>DASHSCOPE_API_KEY<br/>QWEN_AGENT_USE_RAW_API"]
        LLMCfg["2. llm_cfg<br/>Agent initialization"]
        GenerateCfg["3. generate_cfg<br/>Nested in llm_cfg"]
        ExtraGenCfg["4. extra_generate_cfg<br/>Runtime override in bot.run()"]
        ModelDefaults["5. Model Defaults<br/>API service defaults"]
    end
    
    subgraph "Resolution Logic"
        APIKey["api_key resolution"]
        UseRawAPI["use_raw_api resolution"]
        GenParams["Generation parameters"]
    end
    
    subgraph "Final Configuration"
        FinalAPI["Final API connection"]
        FinalGen["Final generation config"]
    end
    
    EnvVars --> APIKey
    LLMCfg --> APIKey
    APIKey --> FinalAPI
    
    EnvVars --> UseRawAPI
    LLMCfg --> UseRawAPI
    GenerateCfg --> UseRawAPI
    UseRawAPI --> FinalGen
    
    GenerateCfg --> GenParams
    ExtraGenCfg --> GenParams
    ModelDefaults --> GenParams
    GenParams --> FinalGen
    
    FinalAPI --> Agent["Agent Instance"]
    FinalGen --> Agent
```

**Priority Order** (highest to lowest):
1. Runtime `extra_generate_cfg` parameter in `agent.run()`
2. `generate_cfg` in `llm_cfg`
3. Environment variables (`DASHSCOPE_API_KEY`, `QWEN_AGENT_USE_RAW_API`)
4. Agent-specific defaults (e.g., automatic `use_raw_api` for `qwen3-max`)
5. Model service defaults

**Merge Behavior**: Parameters are merged using `merge_generate_cfgs()` [qwen_agent/llm/base.py:176](), where runtime parameters override initialization parameters, but do not completely replace the dictionary.

**Sources**: [qwen_agent/llm/base.py:176-184](), [qwen_agent/llm/base.py:89-96]()

---

# Page: Advanced Patterns

# Advanced Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [examples/assistant_qwen3vl.py](examples/assistant_qwen3vl.py)
- [examples/cookbook_think_with_images.ipynb](examples/cookbook_think_with_images.ipynb)
- [examples/resource/hopinn.jpg](examples/resource/hopinn.jpg)
- [qwen_agent/__init__.py](qwen_agent/__init__.py)
- [qwen_agent/agents/assistant.py](qwen_agent/agents/assistant.py)
- [qwen_agent/agents/fncall_agent.py](qwen_agent/agents/fncall_agent.py)
- [qwen_agent/agents/react_chat.py](qwen_agent/agents/react_chat.py)
- [qwen_agent/tools/__init__.py](qwen_agent/tools/__init__.py)
- [qwen_agent/utils/output_beautify.py](qwen_agent/utils/output_beautify.py)

</details>



This page covers advanced usage patterns for Qwen-Agent, including custom tool development, agent subclassing, multi-agent coordination, and integration strategies. These patterns enable developers to extend the framework beyond the built-in components and integrate agents into production applications.

For basic agent usage, see [Basic Usage Examples](#7.2). For configuration details, see [Configuration Guide](#7.3).

---

## Custom Tool Development

### Creating Basic Tools

Custom tools are created by inheriting from `BaseTool` and implementing the `call` method. Tools must be registered using the `@register_tool` decorator to make them available to agents.

```mermaid
graph TB
    subgraph "Tool Creation Flow"
        ToolClass["Custom Tool Class<br/>inherits BaseTool"]
        RegisterDec["@register_tool decorator<br/>with unique name"]
        Attributes["Required Attributes<br/>name, description, parameters"]
        CallMethod["call method implementation<br/>params: Union[str, dict]"]
        Registry["TOOL_REGISTRY<br/>global dict"]
    end
    
    subgraph "Tool Schema Definition"
        NameAttr["name: str<br/>Tool identifier"]
        DescAttr["description: str<br/>Functionality description"]
        ParamsAttr["parameters: List[dict] | dict<br/>JSON schema or param list"]
    end
    
    subgraph "Usage in Agent"
        AgentInit["Agent.__init__<br/>function_list param"]
        FunctionMap["agent.function_map<br/>instantiated tools"]
        CallTool["agent._call_tool<br/>during execution"]
    end
    
    ToolClass --> RegisterDec
    RegisterDec --> Attributes
    Attributes --> NameAttr
    Attributes --> DescAttr
    Attributes --> ParamsAttr
    Attributes --> CallMethod
    RegisterDec --> Registry
    
    Registry --> AgentInit
    AgentInit --> FunctionMap
    FunctionMap --> CallTool
```

**Sources:** [qwen_agent/tools/base.py:44-59](), [qwen_agent/tools/base.py:109-172](), [qwen_agent/agent.py:212-237]()

### Tool Parameter Schema

Tools can define parameters using either a list format or OpenAI-compatible JSON schema format:

| Format | Structure | Validation |
|--------|-----------|------------|
| **List Format** | `[{'name': str, 'type': str, 'description': str, 'required': bool}]` | Basic type checking via `_verify_json_format_args` |
| **JSON Schema** | `{'type': 'object', 'properties': {...}, 'required': [...]}` | Full jsonschema validation via `is_tool_schema` |

The JSON schema format is validated against OpenAI's tool calling specification at [qwen_agent/tools/base.py:62-106]().

**Example: Simple Parameter List**

```python
from qwen_agent.tools.base import BaseTool, register_tool

@register_tool('my_calculator')
class Calculator(BaseTool):
    description = 'Performs basic arithmetic operations'
    parameters = [
        {
            'name': 'operation',
            'type': 'string',
            'description': 'Operation to perform: add, subtract, multiply, divide',
            'required': True
        },
        {
            'name': 'a',
            'type': 'number',
            'description': 'First operand',
            'required': True
        },
        {
            'name': 'b',
            'type': 'number',
            'description': 'Second operand',
            'required': True
        }
    ]
    
    def call(self, params: str, **kwargs) -> str:
        params_dict = self._verify_json_format_args(params)
        op = params_dict['operation']
        a, b = params_dict['a'], params_dict['b']
        
        if op == 'add':
            result = a + b
        elif op == 'subtract':
            result = a - b
        elif op == 'multiply':
            result = a * b
        elif op == 'divide':
            result = a / b if b != 0 else 'Error: Division by zero'
        else:
            result = f'Unknown operation: {op}'
        
        return str(result)
```

**Sources:** [README.md:100-120](), [qwen_agent/tools/base.py:140-162]()

### Tools with File Access

Tools that need to access uploaded files should inherit from `BaseToolWithFileAccess`. This provides automatic file downloading and workspace management through the `work_dir` attribute.

**File-Access Tool Architecture**

```mermaid
graph TB
    subgraph "BaseToolWithFileAccess"
        BaseToolFA["BaseToolWithFileAccess"]
        WorkDir["work_dir: str"]
        FileAccessProp["file_access property"]
        CallWithFiles["call(params, files, ...)"]
    end
    
    subgraph "Agent File Handling"
        FnCallAgent["FnCallAgent._call_tool"]
        CheckFileAccess["if tool.file_access"]
        ExtractFiles["extract_files_from_messages"]
        SaveLocal["save_url_to_local_work_dir"]
        PassFiles["call(tool_args, files=...)"]
    end
    
    BaseToolFA --> WorkDir
    BaseToolFA --> FileAccessProp
    BaseToolFA --> CallWithFiles
    
    FnCallAgent --> CheckFileAccess
    CheckFileAccess -->|"True"| ExtractFiles
    ExtractFiles --> SaveLocal
    SaveLocal --> PassFiles
    PassFiles --> CallWithFiles
```

**Sources:** [qwen_agent/tools/base.py:193-216](), [qwen_agent/agents/fncall_agent.py:110-120]()

**Example: Document Processing Tool**

```python
from qwen_agent.tools.base import BaseToolWithFileAccess, register_tool
import os

@register_tool('document_analyzer')
class DocumentAnalyzer(BaseToolWithFileAccess):
    description = 'Analyzes document statistics including word count and format'
    parameters = {
        'type': 'object',
        'properties': {
            'filename': {
                'type': 'string',
                'description': 'Name of the file to analyze'
            },
            'analysis_type': {
                'type': 'string',
                'enum': ['word_count', 'format_info', 'summary'],
                'description': 'Type of analysis to perform'
            }
        },
        'required': ['filename']
    }
    
    def call(self, params: str, files: list = None, **kwargs) -> str:
        params_dict = self._verify_json_format_args(params)
        filename = params_dict['filename']
        
        # Files are automatically downloaded to self.work_dir
        filepath = os.path.join(self.work_dir, os.path.basename(filename))
        
        if not os.path.exists(filepath):
            return f'File not found: {filename}'
        
        # Perform analysis
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        analysis_type = params_dict.get('analysis_type', 'word_count')
        if analysis_type == 'word_count':
            return f'Word count: {len(content.split())}'
        elif analysis_type == 'format_info':
            return f'File size: {len(content)} characters, extension: {os.path.splitext(filename)[1]}'
        else:
            return 'Analysis complete'
```

**Sources:** [qwen_agent/tools/base.py:193-216](), [qwen_agent/tools/doc_parser.py](), [qwen_agent/tools/code_interpreter.py]()

### Multimodal Tool Results

Tools can return multimodal content (text + images) by returning a list of `ContentItem` objects instead of a string:

```python
from qwen_agent.llm.schema import ContentItem
from qwen_agent.tools.base import BaseTool, register_tool

@register_tool('chart_generator')
class ChartGenerator(BaseTool):
    description = 'Generates charts and returns both the image and description'
    parameters = [...]
    
    def call(self, params: str, **kwargs) -> list:
        # Generate chart and save to file
        chart_path = '/path/to/chart.png'
        
        # Return multimodal result
        return [
            ContentItem(text='Generated sales chart for Q4 2024'),
            ContentItem(image=chart_path)
        ]
```

The agent system handles multimodal tool results appropriately at [qwen_agent/agent.py:205-210]().

**Sources:** [qwen_agent/llm/schema.py](), [qwen_agent/agent.py:178-210](), [qwen_agent/tools/code_interpreter.py]()

---

## RAG Configuration Patterns

### Basic RAG with Assistant

The `Assistant` agent provides built-in RAG capabilities through the `Memory` component. Files are automatically processed, chunked, and indexed for retrieval.

```python
from qwen_agent.agents import Assistant

# Basic RAG configuration
agent = Assistant(
    llm={'model': 'qwen-max'},
    files=['docs/manual.pdf', 'https://example.com/article.html'],
    system_message='You are a helpful assistant with access to documentation.'
)

# Files are automatically processed by Memory component
messages = [{'role': 'user', 'content': 'What does the manual say about installation?'}]
for response in agent.run(messages):
    print(response)
```

**Sources:** [qwen_agent/agents/assistant.py:81-114](), [qwen_agent/memory/memory.py:32-155]()

### Advanced RAG Configuration

The `rag_cfg` parameter allows fine-tuning retrieval behavior:

```python
agent = Assistant(
    llm={'model': 'qwen-max'},
    files=['large_document.pdf'],
    rag_cfg={
        'max_ref_token': 4000,        # Maximum tokens for retrieved context
        'parser_page_size': 800,       # Chunk size for document parsing
        'rag_keyphrase_num': 10,       # Number of keyphrases to extract
        'similarity_threshold': 0.7    # Minimum similarity score for retrieval
    }
)
```

**RAG Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_ref_token` | 4000 | Maximum tokens in retrieved context injected into prompt |
| `parser_page_size` | 800 | Size of document chunks in tokens |
| `rag_keyphrase_num` | 10 | Number of keyphrases extracted per chunk |
| `similarity_threshold` | 0.5 | Minimum similarity score for chunk retrieval |

**Sources:** [qwen_agent/agents/assistant.py:81-98](), [qwen_agent/memory/memory.py:32-155]()

### Custom Knowledge Injection

For advanced control over knowledge injection, override `_prepend_knowledge_prompt`:

```python
from qwen_agent.agents import Assistant
from qwen_agent.llm.schema import Message, SYSTEM, ROLE, CONTENT
from typing import List

class CustomKnowledgeAgent(Assistant):
    """Assistant with custom knowledge formatting"""
    
    def _prepend_knowledge_prompt(self, messages: List[Message], lang: str = 'en', 
                                   knowledge: str = '', **kwargs) -> List[Message]:
        # Call parent to get retrieved knowledge
        if not knowledge:
            *_, last = self.mem.run(messages=messages, lang=lang, **kwargs)
            knowledge = last[-1][CONTENT]
        
        # Custom formatting
        if knowledge:
            custom_prompt = f"# Relevant Information\n\n{knowledge}\n\n# Instructions\nUse the above information to answer the user's question."
            
            messages = copy.deepcopy(messages)
            if messages and messages[0][ROLE] == SYSTEM:
                messages[0][CONTENT] += '\n\n' + custom_prompt
            else:
                messages.insert(0, Message(role=SYSTEM, content=custom_prompt))
        
        return messages
```

**Sources:** [qwen_agent/agents/assistant.py:116-149]()

### External Knowledge Sources

Provide pre-retrieved knowledge directly without file processing:

```python
# Bypass Memory component by providing knowledge directly
external_knowledge = """
Relevant facts from external database:
- Product X was released in 2024
- Price: $99.99
"""

messages = [{'role': 'user', 'content': 'When was Product X released?'}]
for response in agent.run(messages, knowledge=external_knowledge):
    print(response)
```

**Sources:** [qwen_agent/agents/assistant.py:100-114]()

---

## Multimodal Workflows

### Vision-Language Tools

Qwen-Agent supports multimodal tools that process images and return visual results. The `image_zoom_in_tool` and `image_search` are built-in VL tools.

**Multimodal Tool Usage**

```mermaid
graph LR
    subgraph "User Input"
        UserMsg["User Message"]
        ImageContent["ContentItem(image=...)"]
        TextContent["ContentItem(text=...)"]
    end
    
    subgraph "Agent Processing"
        VLAgent["FnCallAgent with VL model"]
        VLModel["QwenVLChatAtDS / QwenVLChatAtOAI"]
        ToolCall["Function call detection"]
    end
    
    subgraph "Tool Execution"
        ImageTool["image_zoom_in_tool / image_search"]
        ToolResult["List[ContentItem]"]
        ImageResult["ContentItem(image=path)"]
        TextResult["ContentItem(text=desc)"]
    end
    
    UserMsg --> ImageContent
    UserMsg --> TextContent
    ImageContent --> VLAgent
    TextContent --> VLAgent
    VLAgent --> VLModel
    VLModel --> ToolCall
    ToolCall --> ImageTool
    ImageTool --> ToolResult
    ToolResult --> ImageResult
    ToolResult --> TextResult
```

**Sources:** [examples/assistant_qwen3vl.py](), [examples/cookbook_think_with_images.ipynb]()

### Using Built-in VL Tools

```python
from qwen_agent.agents import FnCallAgent

# Configure VL agent with image tools
llm_cfg = {
    'model_type': 'qwenvl_dashscope',
    'model': 'qwen3-vl-plus',
    'api_key': 'YOUR_API_KEY'
}

agent = FnCallAgent(
    llm=llm_cfg,
    function_list=[
        'image_zoom_in_tool',  # Zoom into image regions
        'image_search',        # Search for similar images
        'web_search'           # Text-based web search
    ]
)

# Chat with images
messages = [{
    'role': 'user',
    'content': [
        {'image': 'https://example.com/photo.jpg'},
        {'text': 'What breed is this dog?'}
    ]
}]

for response in agent.run(messages):
    print(response)
```

**Sources:** [examples/assistant_qwen3vl.py:21-40](), [qwen_agent/tools/image_zoom_in_qwen3vl.py]()

### Custom Multimodal Tools

Tools can return multimodal content using `ContentItem`:

```python
from qwen_agent.tools.base import BaseTool, register_tool
from qwen_agent.llm.schema import ContentItem
import matplotlib.pyplot as plt

@register_tool('data_visualizer')
class DataVisualizer(BaseTool):
    description = 'Creates visualizations from data and returns chart images'
    parameters = [{
        'name': 'data',
        'type': 'array',
        'description': 'Data points to visualize',
        'required': True
    }]
    
    def call(self, params: str, **kwargs) -> list:
        params_dict = self._verify_json_format_args(params)
        data = params_dict['data']
        
        # Create visualization
        plt.figure(figsize=(10, 6))
        plt.plot(data)
        chart_path = f'{self.work_dir}/chart.png'
        plt.savefig(chart_path)
        plt.close()
        
        # Return multimodal result
        return [
            ContentItem(text=f'Created visualization with {len(data)} data points'),
            ContentItem(image=chart_path)
        ]
```

**Sources:** [qwen_agent/llm/schema.py:71-86](), [qwen_agent/tools/code_interpreter.py]()

### Displaying Multimodal Responses

Use `multimodal_typewriter_print` for Jupyter notebooks to display images inline:

```python
from qwen_agent.utils.output_beautify import multimodal_typewriter_print

messages = [{'role': 'user', 'content': [{'image': 'photo.jpg'}, {'text': 'Analyze this'}]}]

response_text = ''
for response in agent.run(messages):
    response_text = multimodal_typewriter_print(response, response_text)
```

**Sources:** [qwen_agent/utils/output_beautify.py:51-165](), [examples/cookbook_think_with_images.ipynb]()

---

## MCP (Model Context Protocol) Integration

### MCP Overview

The Model Context Protocol (MCP) allows integration with external tool servers. The `MCPManager` singleton handles connections to MCP servers via stdio, SSE, or HTTP.

**MCP Architecture**

```mermaid
graph TB
    subgraph "Qwen-Agent"
        Agent["FnCallAgent"]
        MCPManager["MCPManager (singleton)"]
        ToolRegistry["TOOL_REGISTRY"]
    end
    
    subgraph "MCP Clients"
        StdioClient["MCPClient (stdio)"]
        SSEClient["MCPClient (sse)"]
        HTTPClient["MCPClient (streamable-http)"]
    end
    
    subgraph "External MCP Servers"
        MemoryServer["memory server<br/>npx @modelcontextprotocol/server-memory"]
        FSServer["filesystem server<br/>npx @modelcontextprotocol/server-filesystem"]
        SQLiteServer["sqlite server<br/>uvx mcp-server-sqlite"]
    end
    
    Agent --> ToolRegistry
    ToolRegistry --> MCPManager
    MCPManager --> StdioClient
    MCPManager --> SSEClient
    MCPManager --> HTTPClient
    
    StdioClient --> MemoryServer
    StdioClient --> FSServer
    HTTPClient --> SQLiteServer
```

**Sources:** [qwen_agent/tools/mcp_manager.py](), [README.md:192-219]()

### Configuring MCP Servers

MCP servers are configured via JSON format:

```python
from qwen_agent.agents import FnCallAgent

mcp_config = {
    "mcpServers": {
        "memory": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-memory"]
        },
        "filesystem": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-filesystem", "/allowed/path"]
        },
        "sqlite": {
            "command": "uvx",
            "args": ["mcp-server-sqlite", "--db-path", "database.db"]
        }
    }
}

# Use MCP tools
agent = FnCallAgent(
    llm={'model': 'qwen-max'},
    function_list=[
        {'name': 'mcp_manager', 'mcp_config': mcp_config}
    ]
)
```

**MCP Connection Types:**

| Type | Protocol | Use Case |
|------|----------|----------|
| `stdio` | Standard I/O pipes | Local process servers (Node.js, Python) |
| `sse` | Server-Sent Events over HTTP | Remote servers with streaming |
| `streamable-http` | HTTP with streaming | Alternative HTTP streaming |

**Sources:** [README.md:192-219](), [qwen_agent/tools/mcp_manager.py]()

### MCP Usage Example

```python
# Complete example with MCP tools
import os
from qwen_agent.agents import FnCallAgent

mcp_servers = {
    "mcpServers": {
        "sqlite": {
            "command": "uvx",
            "args": [
                "mcp-server-sqlite",
                "--db-path",
                "test.db"
            ]
        }
    }
}

agent = FnCallAgent(
    llm={
        'model': 'qwen-max',
        'model_type': 'qwen_dashscope',
        'api_key': os.getenv('DASHSCOPE_API_KEY')
    },
    function_list=[
        'code_interpreter',
        {'name': 'mcp_manager', 'mcp_config': mcp_servers}
    ]
)

messages = [{'role': 'user', 'content': 'Query the database for all users'}]
for response in agent.run(messages):
    print(response)
```

**Sources:** [examples/assistant_mcp_sqlite_bot.py](), [README.md:192-219]()

---

## Custom Agent Development

### Extending the Agent Base Class

Custom agents are created by inheriting from `Agent` and implementing the `_run` method, which defines the agent's execution workflow.

```mermaid
graph LR
    subgraph "Agent Class Hierarchy"
        AgentBase["Agent (ABC)<br/>abstract _run method"]
        BasicAgent["BasicAgent<br/>simple LLM call"]
        FnCallAgent["FnCallAgent<br/>tool execution loop"]
        Assistant["Assistant<br/>RAG + tools"]
        ReActChat["ReActChat<br/>ReAct prompting"]
        CustomAgent["CustomAgent<br/>your implementation"]
    end
    
    subgraph "Required Methods"
        RunMethod["_run(messages, lang, **kwargs)<br/>→ Iterator[List[Message]]"]
        OptionalMethods["Optional:<br/>_call_llm<br/>_call_tool<br/>_detect_tool"]
    end
    
    subgraph "Initialization"
        InitParams["function_list<br/>llm<br/>system_message<br/>name, description"]
        SuperInit["super().__init__()"]
        CustomSetup["Custom initialization<br/>state, memory, etc."]
    end
    
    AgentBase --> BasicAgent
    AgentBase --> FnCallAgent
    AgentBase --> CustomAgent
    FnCallAgent --> Assistant
    FnCallAgent --> ReActChat
    
    AgentBase -.requires.- RunMethod
    AgentBase -.provides.- OptionalMethods
    
    CustomAgent --> InitParams
    InitParams --> SuperInit
    SuperInit --> CustomSetup
```

**Sources:** [qwen_agent/agent.py:31-148](), [qwen_agent/agent.py:263-269]()

### Minimal Agent Implementation

```python
from typing import Iterator, List
from qwen_agent import Agent
from qwen_agent.llm.schema import Message, ASSISTANT

class MinimalAgent(Agent):
    """Simplest possible agent - just calls LLM once"""
    
    def _run(self, messages: List[Message], lang: str = 'en', **kwargs) -> Iterator[List[Message]]:
        # Call LLM with optional configuration
        extra_generate_cfg = {'lang': lang}
        return self._call_llm(messages, extra_generate_cfg=extra_generate_cfg)
```

This is equivalent to the built-in `BasicAgent` at [qwen_agent/agent.py:263-269]().

**Sources:** [qwen_agent/agent.py:263-269]()

### Custom Execution Loop Agent

```python
from qwen_agent import Agent
from qwen_agent.llm.schema import Message, ASSISTANT, FUNCTION
from qwen_agent.settings import MAX_LLM_CALL_PER_RUN
import copy

class CustomLoopAgent(Agent):
    """Agent with custom tool execution logic"""
    
    def __init__(self, max_iterations=3, **kwargs):
        super().__init__(**kwargs)
        self.max_iterations = max_iterations
    
    def _run(self, messages: List[Message], lang: str = 'en', **kwargs) -> Iterator[List[Message]]:
        messages = copy.deepcopy(messages)
        response = []
        iterations = 0
        
        while iterations < self.max_iterations:
            iterations += 1
            
            # Call LLM
            output_stream = self._call_llm(
                messages=messages,
                functions=[func.function for func in self.function_map.values()],
                extra_generate_cfg={'lang': lang}
            )
            
            # Stream LLM output
            output = []
            for output in output_stream:
                if output:
                    yield response + output
            
            if not output:
                break
            
            response.extend(output)
            messages.extend(output)
            
            # Custom tool detection logic
            has_tool_call = False
            for msg in output:
                use_tool, tool_name, tool_args, _ = self._detect_tool(msg)
                
                if use_tool:
                    has_tool_call = True
                    
                    # Custom pre-processing
                    tool_args = self._preprocess_tool_args(tool_name, tool_args)
                    
                    # Execute tool
                    tool_result = self._call_tool(tool_name, tool_args, messages=messages, **kwargs)
                    
                    # Custom post-processing
                    tool_result = self._postprocess_tool_result(tool_name, tool_result)
                    
                    # Add to conversation
                    fn_msg = Message(
                        role=FUNCTION,
                        name=tool_name,
                        content=tool_result
                    )
                    messages.append(fn_msg)
                    response.append(fn_msg)
                    yield response
            
            if not has_tool_call:
                break
        
        yield response
    
    def _preprocess_tool_args(self, tool_name: str, tool_args: str) -> str:
        """Custom preprocessing of tool arguments"""
        # Add custom logic here
        return tool_args
    
    def _postprocess_tool_result(self, tool_name: str, result: str) -> str:
        """Custom postprocessing of tool results"""
        # Add custom logic here
        return result
```

**Sources:** [qwen_agent/agents/fncall_agent.py:73-108](), [qwen_agent/agent.py:150-176]()

### Custom Prompting Strategy

The `ReActChat` agent demonstrates how to implement custom prompting strategies by overriding message preprocessing:

```mermaid
sequenceDiagram
    participant User
    participant Agent as "ReActChat Agent"
    participant Prompt as "_prepend_react_prompt"
    participant LLM
    participant ToolDetect as "_detect_tool"
    participant Tool
    
    User->>Agent: run(messages)
    Agent->>Prompt: Inject ReAct format
    Prompt-->>Agent: Modified messages
    
    loop Until Final Answer
        Agent->>LLM: Call with ReAct prompt
        LLM-->>Agent: Thought + Action + Action Input
        Agent->>ToolDetect: Parse output
        ToolDetect-->>Agent: tool_name, tool_args
        Agent->>Tool: Execute tool
        Tool-->>Agent: Observation
        Agent->>Agent: Append "Observation:" to messages
    end
    
    Agent->>User: Final Answer
```

**Key Implementation Points:**

1. **Prompt Injection:** Override `_prepend_react_prompt` to inject custom format at [qwen_agent/agents/react_chat.py:109-132]()
2. **Custom Detection:** Override `_detect_tool` to parse non-standard output at [qwen_agent/agents/react_chat.py:134-151]()
3. **Stop Sequences:** Use `extra_generate_cfg` to set custom stop tokens at [qwen_agent/agents/react_chat.py:68-71]()

**Sources:** [qwen_agent/agents/react_chat.py:50-151]()

### Extending Existing Agents

Rather than starting from `Agent`, you can extend existing agents like `FnCallAgent` or `Assistant` to inherit their capabilities:

```python
from qwen_agent.agents import Assistant
from qwen_agent.llm.schema import Message
from typing import Iterator, List

class CustomAssistant(Assistant):
    """Extended Assistant with custom pre/post-processing"""
    
    def _run(self, messages: List[Message], lang: str = 'en', **kwargs) -> Iterator[List[Message]]:
        # Pre-process messages
        messages = self._add_context_messages(messages)
        
        # Call parent's _run
        for response in super()._run(messages, lang=lang, **kwargs):
            # Post-process response
            processed_response = self._filter_response(response)
            yield processed_response
    
    def _add_context_messages(self, messages: List[Message]) -> List[Message]:
        """Add contextual information to messages"""
        # Custom logic
        return messages
    
    def _filter_response(self, response: List[Message]) -> List[Message]:
        """Filter or modify response messages"""
        # Custom logic
        return response
```

**Sources:** [qwen_agent/agents/assistant.py:81-114]()

### Memory and State Management

#### Built-in Memory Component

The `Memory` component provides file processing, chunking, and retrieval. It's automatically instantiated in `FnCallAgent` and its subclasses:

```python
from qwen_agent.memory import Memory

# Standalone Memory usage
mem = Memory(
    llm={'model': 'qwen-turbo'},
    files=['document.pdf'],
    rag_cfg={
        'max_ref_token': 4000,
        'parser_page_size': 800
    }
)

# Process messages to extract relevant knowledge
messages = [{'role': 'user', 'content': 'What is the main topic?'}]
*_, last_response = mem.run(messages=messages)
knowledge = last_response[-1]['content']
print(knowledge)
```

**Memory Component Integration in Agents:**

- Initialized at [qwen_agent/agents/fncall_agent.py:56-71]()
- Used in `Assistant._prepend_knowledge_prompt` at [qwen_agent/agents/assistant.py:116-149]()
- Stores processed files in `mem.system_files`

**Sources:** [qwen_agent/memory/memory.py:32-155](), [qwen_agent/agents/fncall_agent.py:56-71]()

#### Custom State Management

Agents can maintain persistent state across conversations:

```python
from qwen_agent import Agent
from qwen_agent.llm.schema import Message, SYSTEM
from typing import List, Iterator
import copy

class StatefulAgent(Agent):
    """Agent that maintains conversation context and user preferences"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.conversation_history = []
        self.user_context = {
            'preferences': {},
            'mentioned_entities': set(),
            'session_count': 0
        }
    
    def _run(self, messages: List[Message], lang: str = 'en', **kwargs) -> Iterator[List[Message]]:
        # Update state
        self._update_context(messages)
        self.user_context['session_count'] += 1
        
        # Inject state into system message
        enriched_messages = self._inject_context(messages)
        
        # Execute
        for response in self._call_llm(enriched_messages, extra_generate_cfg={'lang': lang}):
            self._update_history(response)
            yield response
    
    def _update_context(self, messages: List[Message]):
        """Extract and update user context from messages"""
        for msg in messages:
            if msg.get('role') == 'user':
                content = msg.get('content', '')
                if isinstance(content, str):
                    # Extract entities, preferences, etc.
                    if 'prefer' in content.lower():
                        self.user_context['preferences']['last_preference'] = content
    
    def _inject_context(self, messages: List[Message]) -> List[Message]:
        """Add context to system message"""
        messages = copy.deepcopy(messages)
        
        context_info = f"""
Session #{self.user_context['session_count']}
User Preferences: {self.user_context['preferences']}
Previously Mentioned: {list(self.user_context['mentioned_entities'])[:5]}
"""
        
        if messages and messages[0].get('role') == SYSTEM:
            messages[0]['content'] += '\n\n' + context_info
        else:
            messages.insert(0, Message(role=SYSTEM, content=context_info))
        
        return messages
    
    def _update_history(self, messages: List[Message]):
        self.conversation_history.extend(messages)
        # Keep only last 20 messages
        self.conversation_history = self.conversation_history[-20:]
```

**Sources:** [qwen_agent/memory/memory.py:32-155](), [qwen_agent/agents/fncall_agent.py]()

#### Persistent Storage Tool

The `Storage` tool provides simple key-value persistence for agents:

```python
from qwen_agent.agents import FnCallAgent

# Agent with storage capability
agent = FnCallAgent(
    llm={'model': 'qwen-max'},
    function_list=['storage'],
    system_message='You can remember information using the storage tool.'
)

# Usage
messages = [
    {'role': 'user', 'content': 'Remember that my favorite color is blue'},
    {'role': 'user', 'content': 'What is my favorite color?'}
]

for response in agent.run(messages):
    print(response)
```

The `Storage` tool saves data as JSON files in `work_space_root/` and is registered at [qwen_agent/tools/storage.py]().

**Sources:** [qwen_agent/tools/storage.py]()

---

## Multi-Agent Workflows

### MultiAgentHub Overview

The `MultiAgentHub` enables coordination between multiple specialized agents, with automatic agent selection based on query routing.

```mermaid
graph TB
    subgraph "MultiAgentHub Architecture"
        Hub["MultiAgentHub"]
        Router["Router Agent<br/>Selects appropriate agent"]
        AgentRegistry["agents: List[Agent]<br/>Registered agents"]
    end
    
    subgraph "Registered Agents"
        Agent1["Agent 1<br/>name: 'code_expert'<br/>description: 'Coding tasks'"]
        Agent2["Agent 2<br/>name: 'doc_expert'<br/>description: 'Documentation'"]
        Agent3["Agent 3<br/>name: 'general'<br/>description: 'General queries'"]
    end
    
    subgraph "Execution Flow"
        UserQuery["User Query"]
        Selection["Agent Selection<br/>Based on description"]
        Delegation["Delegate to<br/>Selected Agent"]
        Response["Aggregated Response"]
    end
    
    Hub --> Router
    Hub --> AgentRegistry
    AgentRegistry --> Agent1
    AgentRegistry --> Agent2
    AgentRegistry --> Agent3
    
    UserQuery --> Router
    Router --> Selection
    Selection --> Delegation
    Agent1 -.-> Delegation
    Agent2 -.-> Delegation
    Agent3 -.-> Delegation
    Delegation --> Response
```

**Sources:** [qwen_agent/multi_agent_hub.py](), [qwen_agent/__init__.py:17-22]()

### Creating Multi-Agent Systems

```python
from qwen_agent import Agent, MultiAgentHub
from qwen_agent.agents import Assistant, ReActChat

# Define specialized agents
coding_agent = ReActChat(
    function_list=['code_interpreter'],
    llm={'model': 'qwen-max'},
    system_message='You are an expert at writing and debugging code.',
    name='code_expert',
    description='Specializes in coding, debugging, and code analysis tasks'
)

document_agent = Assistant(
    llm={'model': 'qwen-max'},
    system_message='You are an expert at reading and analyzing documents.',
    name='doc_expert',
    description='Specializes in document analysis and question answering',
    files=['docs/*.pdf']
)

general_agent = Agent(
    llm={'model': 'qwen-turbo'},
    name='general_assistant',
    description='Handles general conversation and queries'
)

# Create multi-agent hub
hub = MultiAgentHub(
    agents=[coding_agent, document_agent, general_agent],
    llm={'model': 'qwen-turbo'}  # LLM for routing
)

# Use the hub
messages = [{'role': 'user', 'content': 'Analyze this code for bugs'}]
for response in hub.run(messages):
    print(response)
```

**Sources:** [qwen_agent/multi_agent_hub.py](), [qwen_agent/__init__.py:17-22]()

### Agent Coordination Patterns

#### Pattern 1: Sequential Processing

```python
class SequentialAgentChain(Agent):
    """Processes input through multiple agents sequentially"""
    
    def __init__(self, agents: List[Agent], **kwargs):
        super().__init__(**kwargs)
        self.agents = agents
    
    def _run(self, messages: List[Message], lang: str = 'en', **kwargs) -> Iterator[List[Message]]:
        current_messages = messages
        all_responses = []
        
        for agent in self.agents:
            # Run agent
            *_, last_response = agent.run(current_messages, **kwargs)
            all_responses.extend(last_response)
            
            # Pass output to next agent
            current_messages = messages + last_response
            
            yield all_responses
```

#### Pattern 2: Parallel Execution with Aggregation

```python
class ParallelAgentEnsemble(Agent):
    """Runs multiple agents in parallel and aggregates results"""
    
    def __init__(self, agents: List[Agent], **kwargs):
        super().__init__(**kwargs)
        self.agents = agents
    
    def _run(self, messages: List[Message], lang: str = 'en', **kwargs) -> Iterator[List[Message]]:
        from concurrent.futures import ThreadPoolExecutor
        
        # Execute agents in parallel
        with ThreadPoolExecutor() as executor:
            futures = [
                executor.submit(agent.run_nonstream, messages, **kwargs)
                for agent in self.agents
            ]
            results = [f.result() for f in futures]
        
        # Aggregate results
        aggregated = self._aggregate_responses(results)
        yield aggregated
    
    def _aggregate_responses(self, results: List[List[Message]]) -> List[Message]:
        """Combine multiple agent responses"""
        # Custom aggregation logic
        combined_text = "\n\n".join([
            msg.content for result in results 
            for msg in result if msg.content
        ])
        return [Message(role=ASSISTANT, content=combined_text)]
```

**Sources:** [qwen_agent/multi_agent_hub.py]()

---

## Integration Patterns

### Embedding Agents in Applications

```mermaid
graph TB
    subgraph "Application Layer"
        WebAPI["Web API<br/>FastAPI/Flask"]
        WebSocket["WebSocket Server<br/>Real-time chat"]
        CLIApp["CLI Application<br/>Command line"]
        GradioUI["Gradio UI<br/>WebUI.run()"]
    end
    
    subgraph "Agent Integration Layer"
        AgentManager["Agent Manager<br/>Lifecycle management"]
        SessionStore["Session Store<br/>conversation_history"]
        StreamHandler["Stream Handler<br/>handle yielded responses"]
    end
    
    subgraph "Qwen-Agent Core"
        AgentInstance["Agent Instance<br/>agent.run(messages)"]
        IteratorStream["Iterator[List[Message]]<br/>streaming responses"]
    end
    
    WebAPI --> AgentManager
    WebSocket --> AgentManager
    CLIApp --> AgentManager
    GradioUI --> AgentManager
    
    AgentManager --> SessionStore
    AgentManager --> StreamHandler
    AgentManager --> AgentInstance
    
    AgentInstance --> IteratorStream
    IteratorStream --> StreamHandler
```

**Sources:** [qwen_agent/gui/web_ui.py](), [examples/]()

### FastAPI Integration

```python
from fastapi import FastAPI, WebSocket
from fastapi.responses import StreamingResponse
from qwen_agent.agents import Assistant
import json

app = FastAPI()

# Initialize agent (singleton or per-session)
agent = Assistant(
    llm={'model': 'qwen-max'},
    function_list=['code_interpreter']
)

# Session storage
sessions = {}

@app.post("/chat")
async def chat(session_id: str, message: str):
    """Non-streaming chat endpoint"""
    if session_id not in sessions:
        sessions[session_id] = []
    
    # Add user message
    sessions[session_id].append({'role': 'user', 'content': message})
    
    # Get response
    response = agent.run_nonstream(sessions[session_id])
    
    # Update session
    sessions[session_id].extend(response)
    
    # Return last assistant message
    return {'response': response[-1]['content']}

@app.get("/chat/stream")
async def chat_stream(session_id: str, message: str):
    """Streaming chat endpoint"""
    if session_id not in sessions:
        sessions[session_id] = []
    
    sessions[session_id].append({'role': 'user', 'content': message})
    
    async def generate():
        for response in agent.run(sessions[session_id]):
            # Stream each chunk as SSE
            data = json.dumps({'messages': response})
            yield f"data: {data}\n\n"
        
        # Update session with final response
        sessions[session_id].extend(response)
    
    return StreamingResponse(generate(), media_type="text/event-stream")

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time chat"""
    await websocket.accept()
    
    if session_id not in sessions:
        sessions[session_id] = []
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_text()
            message = json.loads(data)
            
            sessions[session_id].append({'role': 'user', 'content': message['content']})
            
            # Stream response
            for response in agent.run(sessions[session_id]):
                await websocket.send_json({'messages': response})
            
            # Update session
            sessions[session_id].extend(response)
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        await websocket.close()
```

**Sources:** [qwen_agent/gui/](), [examples/]()

### Custom UI Integration

```python
from qwen_agent.gui import WebUI
from qwen_agent.agents import Assistant

# Method 1: Use built-in Gradio UI
agent = Assistant(llm={'model': 'qwen-max'}, function_list=['code_interpreter'])
ui = WebUI(agent)
ui.run(server_name='0.0.0.0', server_port=7860)

# Method 2: Custom Gradio interface
import gradio as gr

def chat_interface(message, history):
    """Custom Gradio chat interface"""
    messages = []
    
    # Convert history to message format
    for h in history:
        messages.append({'role': 'user', 'content': h[0]})
        messages.append({'role': 'assistant', 'content': h[1]})
    
    # Add current message
    messages.append({'role': 'user', 'content': message})
    
    # Get response
    response_text = ''
    for response in agent.run(messages):
        if response and response[-1]['content']:
            response_text = response[-1]['content']
    
    return response_text

demo = gr.ChatInterface(
    chat_interface,
    title="Custom Agent Chat",
    description="Chat with Qwen-Agent"
)
demo.launch()
```

**Sources:** [qwen_agent/gui/web_ui.py](), [README.md:174-179]()

### Error Handling Patterns

```python
from qwen_agent.tools.base import ToolServiceError
from qwen_agent.tools.simple_doc_parser import DocParserError
from qwen_agent import Agent
from qwen_agent.llm.schema import Message, ASSISTANT
import traceback

class RobustAgent(Agent):
    """Agent with comprehensive error handling"""
    
    def _run(self, messages: List[Message], lang: str = 'en', **kwargs) -> Iterator[List[Message]]:
        try:
            for response in super()._run(messages, lang=lang, **kwargs):
                yield response
        except ToolServiceError as e:
            # Handle tool service errors gracefully
            error_msg = f"Tool service error: {e.message}"
            yield [Message(role=ASSISTANT, content=error_msg)]
        except DocParserError as e:
            # Handle document parsing errors
            error_msg = f"Document parsing error: {str(e)}"
            yield [Message(role=ASSISTANT, content=error_msg)]
        except Exception as e:
            # Catch-all for unexpected errors
            error_msg = f"An unexpected error occurred: {str(e)}"
            traceback.print_exc()
            yield [Message(role=ASSISTANT, content=error_msg)]
    
    def _call_tool(self, tool_name: str, tool_args: str, **kwargs) -> str:
        """Override tool calling with retry logic"""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                return super()._call_tool(tool_name, tool_args, **kwargs)
            except ToolServiceError as e:
                if attempt == max_retries - 1:
                    raise
                # Retry with backoff
                import time
                time.sleep(2 ** attempt)
            except Exception as e:
                # Don't retry on other exceptions
                raise

# Usage with error handling
agent = RobustAgent(llm={'model': 'qwen-max'}, function_list=['code_interpreter'])

try:
    messages = [{'role': 'user', 'content': 'Run some code'}]
    for response in agent.run(messages):
        print(response)
except Exception as e:
    print(f"Agent execution failed: {e}")
```

**Sources:** [qwen_agent/agent.py:178-210](), [qwen_agent/tools/base.py:27-41]()

### Response Processing Utilities

The framework provides utilities for processing and displaying agent responses:

| Utility | Purpose | Location |
|---------|---------|----------|
| `typewriter_print` | Console streaming output with role markers | [qwen_agent/utils/output_beautify.py:28-49]() |
| `multimodal_typewriter_print` | Jupyter notebook output with image display | [qwen_agent/utils/output_beautify.py:51-165]() |
| `format_as_text_message` | Convert multimodal messages to text | [qwen_agent/utils/utils.py]() |

**Example: Custom Response Processing**

```python
from qwen_agent.utils.output_beautify import typewriter_print, multimodal_typewriter_print
from qwen_agent import Agent

agent = Agent(llm={'model': 'qwen-max'})
messages = [{'role': 'user', 'content': 'Hello'}]

# Console streaming
response_text = ''
for response in agent.run(messages):
    response_text = typewriter_print(response, response_text)

# Jupyter notebook streaming with images
response_text = ''
for response in agent.run(messages):
    response_text = multimodal_typewriter_print(response, response_text)
```

**Sources:** [qwen_agent/utils/output_beautify.py:28-165](), [README.md:162-167]()

### Session Management

```python
import pickle
import os
from typing import Dict, List
from qwen_agent.llm.schema import Message

class SessionManager:
    """Manages conversation sessions with persistence"""
    
    def __init__(self, storage_dir: str = './sessions'):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
        self.sessions: Dict[str, List[Message]] = {}
    
    def get_session(self, session_id: str) -> List[Message]:
        """Get or create session"""
        if session_id not in self.sessions:
            # Try to load from disk
            session_path = os.path.join(self.storage_dir, f"{session_id}.pkl")
            if os.path.exists(session_path):
                with open(session_path, 'rb') as f:
                    self.sessions[session_id] = pickle.load(f)
            else:
                self.sessions[session_id] = []
        return self.sessions[session_id]
    
    def update_session(self, session_id: str, messages: List[Message]):
        """Update and persist session"""
        self.sessions[session_id] = messages
        session_path = os.path.join(self.storage_dir, f"{session_id}.pkl")
        with open(session_path, 'wb') as f:
            pickle.dump(messages, f)
    
    def clear_session(self, session_id: str):
        """Clear session from memory and disk"""
        if session_id in self.sessions:
            del self.sessions[session_id]
        session_path = os.path.join(self.storage_dir, f"{session_id}.pkl")
        if os.path.exists(session_path):
            os.remove(session_path)

# Usage
session_mgr = SessionManager()
agent = Agent(llm={'model': 'qwen-max'})

def handle_request(session_id: str, user_message: str):
    # Get session history
    messages = session_mgr.get_session(session_id)
    
    # Add user message
    messages.append({'role': 'user', 'content': user_message})
    
    # Get response
    response = agent.run_nonstream(messages)
    
    # Update session
    messages.extend(response)
    session_mgr.update_session(session_id, messages)
    
    return response[-1]['content']
```

**Sources:** [qwen_agent/gui/](), [examples/]()

### Configuration Management

```python
from typing import Dict, Any
import yaml

class AgentConfigManager:
    """Centralized configuration management for agents"""
    
    @staticmethod
    def load_config(config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    
    @staticmethod
    def create_agent_from_config(config_path: str) -> Agent:
        """Create agent from configuration file"""
        config = AgentConfigManager.load_config(config_path)
        
        # Build LLM config
        llm_cfg = {
            'model': config['llm']['model'],
            'model_type': config['llm'].get('model_type', 'qwen_dashscope'),
            'api_key': config['llm'].get('api_key'),
            'model_server': config['llm'].get('model_server'),
            'generate_cfg': config['llm'].get('generate_cfg', {})
        }
        
        # Select agent class
        agent_class_name = config.get('agent_class', 'Assistant')
        if agent_class_name == 'Assistant':
            from qwen_agent.agents import Assistant
            agent_class = Assistant
        elif agent_class_name == 'ReActChat':
            from qwen_agent.agents import ReActChat
            agent_class = ReActChat
        else:
            agent_class = Agent
        
        # Create agent
        return agent_class(
            function_list=config.get('tools', []),
            llm=llm_cfg,
            system_message=config.get('system_message'),
            files=config.get('files', []),
            name=config.get('name'),
            description=config.get('description')
        )

# Example config file (agent_config.yaml):
"""
agent_class: Assistant
llm:
  model: qwen-max-latest
  model_type: qwen_dashscope
  generate_cfg:
    top_p: 0.8
    max_input_tokens: 30000
system_message: "You are a helpful AI assistant."
tools:
  - code_interpreter
  - name: retrieval
    max_ref_token: 4000
files:
  - docs/manual.pdf
name: my_assistant
description: General purpose assistant with code execution
"""

# Usage
agent = AgentConfigManager.create_agent_from_config('agent_config.yaml')
```

**Sources:** [README.md:123-139](), [README.md:240-273]()

---

## Summary

This page covered advanced patterns for extending and integrating Qwen-Agent:

| Pattern Category | Key Classes/Methods | Primary Use Cases |
|-----------------|---------------------|-------------------|
| **Custom Tools** | `BaseTool`, `BaseToolWithFileAccess`, `@register_tool` | Domain-specific operations, external API integration |
| **Custom Agents** | `Agent._run`, `FnCallAgent`, custom prompting | Specialized workflows, custom execution logic |
| **Multi-Agent** | `MultiAgentHub`, sequential/parallel patterns | Complex task decomposition, specialized routing |
| **Integration** | `agent.run`, session management, error handling | Production deployment, UI integration |

For foundational concepts, see [Agent System](#2), [Tool System](#4), and [Basic Usage Examples](#7.2).

**Sources:** [qwen_agent/agent.py](), [qwen_agent/agents/](), [qwen_agent/tools/](), [qwen_agent/multi_agent_hub.py]()