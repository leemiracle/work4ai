<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Mini-Agent · page 5 Tool System · fetched 2026-12-14 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/logger.py](mini_agent/logger.py)
- [mini_agent/tools/__init__.py](mini_agent/tools/__init__.py)
- [mini_agent/tools/base.py](mini_agent/tools/base.py)
- [tests/test_bash_tool.py](tests/test_bash_tool.py)

</details>



## Purpose and Scope

The Tool System is Mini Agent's extensible mechanism for enabling the agent to interact with the external world. Tools provide the agent with capabilities beyond language generation, such as reading/writing files, executing shell commands, and maintaining session notes.

This page provides a high-level overview of the tool architecture, the base interface all tools implement, and how tools are loaded and executed. For detailed documentation on specific tool categories, see:
- [Tool Overview](#5.1) — Deep dive into the `Tool` base class, `ToolResult` structure, and creating custom tools.
- [Basic Tools](#5.2) — Built-in file operations (`ReadTool`, `WriteTool`, `EditTool`), `BashTool` with background process management, and `SessionNoteTool`.
- [MCP Tools](#5.3) — Model Context Protocol integration, transport types, and server lifecycle.
- [Claude Skills](#5.4) — Claude Skills system, `SKILL.md` specification, and progressive disclosure patterns.

Sources: [mini_agent/tools/base.py:1-56](), [mini_agent/tools/__init__.py:1-17]()

---

## Architecture Overview

Mini Agent's tool system is organized into distinct tiers, all converging on a unified interface to be consumed by the `Agent`.

```mermaid
graph TB
    subgraph "Core Interface [mini_agent/tools/base.py]"
        ToolBase["Tool (Base Class)"]
        ToolResult["ToolResult (Pydantic Model)"]
    end
    
    subgraph "Tier 1: Basic Tools [mini_agent/tools/]"
        FileTools["File Operations<br/>ReadTool, WriteTool, EditTool"]
        BashTools["Shell Execution<br/>BashTool, BashOutputTool, BashKillTool"]
        NoteTools["Memory Tools<br/>SessionNoteTool, RecallNoteTool"]
    end
    
    subgraph "Tier 2: MCP Tools"
        MCPLoader["MCPLoader"]
        MCPServers["External MCP Servers<br/>(stdio/SSE/HTTP)"]
    end
    
    subgraph "Tier 3: Claude Skills"
        SkillLoader["SkillLoader"]
        SkillsSubmodule["Skills Library<br/>(Git Submodule)"]
    end
    
    ToolBase -.-> FileTools
    ToolBase -.-> BashTools
    ToolBase -.-> NoteTools
    
    MCPLoader -- "Wraps as" --> ToolBase
    SkillLoader -- "Loads as" --> ToolBase
    
    Agent["Agent Loop<br/>mini_agent/agent.py"] -- "Invokes" --> ToolBase
    ToolBase -- "Returns" --> ToolResult
```

**Tier 1: Basic Tools** are built-in Python implementations for fundamental system interactions like file I/O and shell execution. 

**Tier 2: MCP Tools** are dynamic tools loaded from external servers using the Model Context Protocol.

**Tier 3: Claude Skills** are specialized capabilities (e.g., document processing, design) loaded from a dedicated skills library.

Sources: [mini_agent/tools/base.py:16-17](), [mini_agent/tools/__init__.py:3-17](), [mini_agent/tools/bash_tool.py:7-8]()

---

## Tool Base Interface

All tools implement a common interface defined in `mini_agent/tools/base.py`. This ensures that the `Agent` can interact with any tool (whether built-in, MCP-based, or a Skill) using the same protocol.

### The Tool Class
The `Tool` class [mini_agent/tools/base.py:16-55]() requires implementation of:
- `name`: Unique identifier for the LLM.
- `description`: Instructions for the LLM on when/how to use the tool.
- `parameters`: A JSON Schema (dict) defining expected inputs.
- `execute()`: An async method containing the actual logic.

### The ToolResult Class
Every execution returns a `ToolResult` [mini_agent/tools/base.py:8-13](), which standardizes the response format:

| Field | Type | Description |
|-------|------|-------------|
| `success` | `bool` | Indicates if the operation completed without error. |
| `content` | `str` | The primary output (STDOUT, file content, etc.). |
| `error` | `str | None` | Error details if `success` is `False`. |

Sources: [mini_agent/tools/base.py:8-55]()

---

## Natural Language to Code Mapping

The following diagram bridges the gap between the Natural Language descriptions provided to the LLM and the underlying Code Entities that perform the work.

```mermaid
graph LR
    subgraph "Natural Language Space (LLM Prompt)"
        NL_Read["'Read the contents of a file'"]
        NL_Bash["'Run a shell command'"]
        NL_Edit["'Edit a specific line in a file'"]
    end

    subgraph "Code Entity Space (mini_agent/tools/)"
        ReadTool["ReadTool<br/>file_tools.py"]
        BashTool["BashTool<br/>bash_tool.py"]
        EditTool["EditTool<br/>file_tools.py"]
        BaseExec["Tool.execute()<br/>base.py"]
    end

    NL_Read --> ReadTool
    NL_Bash --> BashTool
    NL_Edit --> EditTool
    
    ReadTool --> BaseExec
    BashTool --> BaseExec
    EditTool --> BaseExec
```

Sources: [mini_agent/tools/base.py:34-36](), [mini_agent/tools/file_tools.py:1-10](), [mini_agent/tools/bash_tool.py:1-15]()

---

## Tool Execution and Logging

When the agent executes a tool, the process is recorded by the `AgentLogger`. This ensures traceability for debugging and auditing.

### Execution Lifecycle
1. **Selection**: The LLM generates a `ToolCall` [mini_agent/schema.py:8]().
2. **Dispatch**: The `Agent` calls `execute()` on the corresponding `Tool` instance.
3. **Logging**: The `AgentLogger` records the request, response, and tool results [mini_agent/logger.py:11-17]().

### Logging Structure
The `AgentLogger` creates a log file in `~/.mini-agent/log/` [mini_agent/logger.py:25-26]() and captures:
- **LLM Requests**: Including the list of available tool names [mini_agent/logger.py:43-83]().
- **LLM Responses**: Including thinking blocks and tool calls [mini_agent/logger.py:85-120]().
- **Tool Results**: Capturing arguments, success status, and output/error content [mini_agent/logger.py:122-157]().

```mermaid
sequenceDiagram
    participant A as Agent
    participant L as AgentLogger
    participant T as Tool Instance

    A->>L: log_request(messages, tools)
    A->>T: execute(**arguments)
    T-->>A: ToolResult
    A->>L: log_tool_result(tool_name, arguments, success, content, error)
```

Sources: [mini_agent/logger.py:11-157](), [mini_agent/tools/base.py:34-36]()

---

## Category Summaries

### Basic Tools
Found in `mini_agent/tools/`, these cover file system operations and shell interactions. Notably, the `BashTool` supports background processes, which are managed by a `BackgroundShellManager` and can be inspected or terminated via `BashOutputTool` and `BashKillTool`.
For details, see [Basic Tools](#5.2).

### MCP Tools
Mini Agent acts as an MCP Host, connecting to servers defined in `mcp.json`. It supports `stdio`, `SSE`, and `HTTP` transports.
For details, see [MCP Tools](#5.3).

### Claude Skills
A collection of high-level capabilities stored as a submodule. These tools use a "Progressive Disclosure" pattern to manage large instruction sets.
For details, see [Claude Skills](#5.4).

Sources: [mini_agent/tools/__init__.py:1-17](), [tests/test_bash_tool.py:7-101]()

---

