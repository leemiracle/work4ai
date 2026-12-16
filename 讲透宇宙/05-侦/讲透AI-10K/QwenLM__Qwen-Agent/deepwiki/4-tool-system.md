<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Agent · page 4 Tool System · fetched 2026-11-19 -->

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

