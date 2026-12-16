<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/agentscope · page 4 Tool System · fetched 2026-11-19 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/tool/__init__.py](src/agentscope/tool/__init__.py)
- [src/agentscope/tool/_builtin/__init__.py](src/agentscope/tool/_builtin/__init__.py)
- [src/agentscope/tool/_builtin/_ask_user.py](src/agentscope/tool/_builtin/_ask_user.py)
- [src/agentscope/tool/_builtin/_meta.py](src/agentscope/tool/_builtin/_meta.py)
- [src/agentscope/tool/_builtin/_skill.py](src/agentscope/tool/_builtin/_skill.py)
- [tests/ask_user_tool_test.py](tests/ask_user_tool_test.py)

</details>



## Purpose and Scope
This page provides an overview of the AgentScope tool system, which offers a unified framework for extending agent capabilities through Python functions, the Model Context Protocol (MCP), and multi-step skills. It manages tool lifecycles, automatically generates JSON schemas for Large Language Models (LLMs), and orchestrates secure execution across local and sandboxed environments.

As a parent overview page, this document outlines the high-level architecture of the tool system. For in-depth technical details, refer to the child pages linked at the bottom.

Sources: [src/agentscope/tool/__init__.py:1-70]()

---

## Architecture Overview

The system is centered around the `Toolkit` class (`[src/agentscope/tool/__init__.py:6]`), which acts as a container and manager for all executable extensions. Tools are organized into `ToolGroup` instances (`[src/agentscope/tool/__init__.py:33]`), enabling agents to dynamically activate or deactivate sets of capabilities during conversation threads.

### Bridging Natural Language and Code
The following diagram illustrates how natural language tool calls from an LLM are resolved into executable code entities within the AgentScope SDK.

**Tool Execution Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["LLMOutput"] -- "JSONToolCall" --> B["ToolCallBlock"]
    end

    subgraph "CodeEntitySpace"
    B -- "name_and_input" --> C["Toolkit.call_tool"]
    C -- "Lookup" --> D["RegisteredTool"]
    D -- "Execute" --> E["ToolBase.call"]
    
        subgraph "ToolAdapters"
        E --> F["FunctionTool"]
        E --> G["MCPTool"]
        end
        
    F -- "Invoke" --> H["PythonFunction"]
    G -- "Request" --> I["MCPClientSession"]
    end

    H -- "Result" --> J["ToolChunk_or_ToolResponse"]
    I -- "Result" --> J
    J -- "StructuredContent" --> K["LLMObservation"]
```
Sources: [src/agentscope/tool/__init__.py:4-8](), [src/agentscope/tool/__init__.py:33]()

---

## Core Components

### Toolkit & Tool Groups
The `Toolkit` (`[src/agentscope/tool/__init__.py:6]`) is the primary interface for managing tools. It supports registering `ToolBase` implementations (`[src/agentscope/tool/__init__.py:7]`), automatically producing JSON schemas, and supporting dynamic control using the `ResetTools` meta-tool (`[src/agentscope/tool/_builtin/_meta.py:21-41]`).

For details on schema aggregation, argument repair, and group management, see [Toolkit & Tool Groups](#4.1).

Sources: [src/agentscope/tool/__init__.py:6-7](), [src/agentscope/tool/_builtin/_meta.py:21-41]()

### Tool Base & Responses
All tools inherit from `ToolBase` (`[src/agentscope/tool/__init__.py:7]`). Execution results are encapsulated in structured formats such as `ToolChunk` (`[src/agentscope/tool/__init__.py:5]`) for streaming execution and `ToolResponse` (`[src/agentscope/tool/__init__.py:5]`) for final aggregated results.

Sources: [src/agentscope/tool/__init__.py:5](), [src/agentscope/tool/__init__.py:7]()

---

## Extensions and Integration

### Built-in Tools
AgentScope provides a suite of filesystem and shell tools backed by `BackendBase` abstractions (`[src/agentscope/tool/__init__.py:22]`), including `Bash` (`[src/agentscope/tool/__init__.py:15]`) and `PowerShell` (`[src/agentscope/tool/__init__.py:16]`) support, filesystem utilities like `Read`, `Write`, `Edit`, `Grep`, and `Glob` (`[src/agentscope/tool/__init__.py:17-21]`), and meta-tools like `ResetTools` (`[src/agentscope/tool/_builtin/_meta.py:21-41]`) and `SkillViewer` (`[src/agentscope/tool/_builtin/_skill.py:18-62]`). The `AskUser` tool (`[src/agentscope/tool/_builtin/_ask_user.py:166-193]`) is a built-in external tool for human-in-the-loop interactions.

For details on backends, file cache states, and platform differences, see [Built-in Tools](#4.2).

Sources: [src/agentscope/tool/__init__.py:9-26](), [src/agentscope/tool/_builtin/_meta.py:21-41](), [src/agentscope/tool/_builtin/_skill.py:18-62](), [src/agentscope/tool/_builtin/_ask_user.py:166-193]()

### MCP Integration
The Model Context Protocol (MCP) allows agents to connect to external tool servers. AgentScope's `MCPTool` adapter maps MCP tool definitions to the internal `ToolBase` interface (`[src/agentscope/tool/__init__.py:8]`), supporting both stateful and stateless connections.

For protocol details, workspace MCP management, and the MCP Hub, see [MCP (Model Context Protocol) Integration](#4.3).

Sources: [src/agentscope/tool/__init__.py:8]()

### Skills
Skills are high-level capabilities defined by instructions and resource requirements. Agents use the `SkillViewer` tool (`[src/agentscope/tool/_builtin/_skill.py:18-62]`) to read skill instructions, while loading is managed via `ToolGroup` bindings (`[src/agentscope/tool/__init__.py:33]`).

For skill formats, loading logic, and the Skill Hub, see [Skills](#4.4).

Sources: [src/agentscope/tool/__init__.py:33](), [src/agentscope/tool/_builtin/_skill.py:18-62]()

---

## Entity Relationship

The following diagram maps code entities and their containment hierarchy within the SDK tool architecture, bridging system architecture to class structures.

**System Entity Mapping**
```mermaid
classDiagram
    class Toolkit {
        +list tool_groups
        +call_tool()
        +get_tool_schemas()
    }
    class ToolGroup {
        +str name
        +list tools
        +list skills_or_loaders
    }
    class ToolBase {
        <<abstract>>
        +call()
        +check_permissions()
    }
    class RegisteredTool {
        +ToolBase tool
    }

    Toolkit "1" *-- "n" ToolGroup
    Toolkit "1" *-- "n" RegisteredTool
    ToolGroup "1" *-- "n" ToolBase
    RegisteredTool "1" o-- "1" ToolBase
```
Sources: [src/agentscope/tool/__init__.py:4-8](), [src/agentscope/tool/__init__.py:33]()

---

## Child Pages
- [Toolkit & Tool Groups](#4.1) — Toolkit internals: group activation, get_tool_schemas, call_tool pipeline, FunctionTool/MCPTool adapters, ToolChunk/ToolResponse aggregation, schema generation, argument repair, and the ResetTools meta-tool.
- [Built-in Tools](#4.2) — All built-in filesystem and shell tools: Bash, PowerShell, Read, Write, Edit, Grep, Glob. Covers backend abstraction, file cache state, permission integration, and platform differences.
- [MCP (Model Context Protocol) Integration](#4.3) — How AgentScope integrates with MCP servers: MCPClient, stateful vs. stateless connections, MCPTool adapter, MCP gateway, workspace MCP management, and the MCP Hub.
- [Skills](#4.4) — What skills are, how they differ from tools, the SKILL.md format with frontmatter, SkillLoaderBase, LocalSkillLoader, SkillViewer tool, skill instructions in the system prompt, and the Skill Hub (ClawHub).

---

