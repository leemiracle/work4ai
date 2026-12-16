<!-- source: DeepWiki mcp.deepwiki.com · repo oraios/serena · page 3 System Architecture · fetched 2026-11-22 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/agno_agent.py](scripts/agno_agent.py)
- [src/serena/agent.py](src/serena/agent.py)
- [src/serena/agno.py](src/serena/agno.py)
- [src/serena/cli.py](src/serena/cli.py)
- [src/serena/config/serena_config.py](src/serena/config/serena_config.py)
- [src/serena/ls_manager.py](src/serena/ls_manager.py)
- [src/serena/mcp.py](src/serena/mcp.py)
- [src/serena/project.py](src/serena/project.py)
- [src/serena/resources/project.template.yml](src/serena/resources/project.template.yml)
- [src/serena/resources/serena_config.template.yml](src/serena/resources/serena_config.template.yml)
- [test/serena/config/test_serena_config.py](test/serena/config/test_serena_config.py)
- [test/serena/test_ls_file_sync.py](test/serena/test_ls_file_sync.py)
- [test/serena/test_mcp.py](test/serena/test_mcp.py)

</details>



## Purpose and Scope
This page describes Serena's overall system architecture, mapping its major runtime components—such as `SerenaAgent`, the Model Context Protocol (MCP) server, the tool and REPL interfaces, the project system, language backends, and the dashboard—and detailing how they interact. 

As a parent page, this document provides a high-level overview. For deep technical dives into specific subsystems, refer to the child pages:
- [SerenaAgent Core](#3.1) — Construction, lifecycle, project management, and agent interfaces.
- [MCP Server Integration](#3.2) — `SerenaMCPFactory` and `SerenaFastMCPTool` exposure, schema sanitization, and transports.
- [Task Execution System](#3.3) — Linear task execution via `TaskExecutor`.
- [Dashboard and Monitoring](#3.4) — `SerenaDashboardAPI` Flask app, logs, and frontend.
- [Prompt Factory and System Prompt](#3.5) — `SerenaPromptFactory` and prompt assembly.

Sources: [src/serena/agent.py:227-383](), [src/serena/mcp.py:144-173]()

---

## Major Component Overview

Serena is organized into distinct modular layers that separate protocol handling, agent orchestration, code analysis, and monitoring:

| Component | Primary Class | Source File | Role |
|---|---|---|---|
| Agent Orchestrator | `SerenaAgent` | [src/serena/agent.py:227-383]() | Central runtime maintaining session state, configuration, and tools. |
| MCP Server | `SerenaMCPFactory` | [src/serena/mcp.py:144-173]() | Exposes agent capabilities as MCP-compatible tools over stdio or HTTP. |
| Tool Registry | `ToolRegistry` | [src/serena/agent.py:59-60]() | Discovers and instantiates all available `Tool` subclasses. |
| REPL Interface | `SerenaRepl` | [src/serena/agent.py:60-60]() | Alternative execution interface running Python code via `serena_repl`. |
| Project System | `Project` | [src/serena/project.py:32-150]() | Manages codebase roots, ignore specs, and persistent memories. |
| Language Backends | `LanguageServerManager` | [src/serena/ls_manager.py:76-158]() | Coordinates LSP servers via `SolidLanguageServer` or JetBrains plugins. |
| Dashboard API | `SerenaDashboardAPI` | [src/serena/agent.py:45-45]() | Flask web application monitoring execution, logs, and analytics. |

Sources: [src/serena/agent.py:45-80](), [src/serena/mcp.py:144-173](), [src/serena/project.py:32-150]()

---

## High-Level Architecture

The following diagram illustrates the structural relationships between Serena's major components, mapping natural language concepts to their underlying Python code entities.

**Diagram: Top-Level System Architecture and Component Mapping**

```mermaid
graph TB
    Client["MCP Client / LLM"] -->|JSON-RPC Requests| MCPFactory["SerenaMCPFactory\n[src/serena/mcp.py:144-173]"]
    
    subgraph "Agent Orchestration Layer"
        MCPFactory -->|Spawns / Interacts| Agent["SerenaAgent\n[src/serena/agent.py:227-383]"]
        Agent -->|Discovers| Registry["ToolRegistry\n[src/serena/agent.py:59-60]"]
        Agent -->|Serializes Tasks| TaskExec["TaskExecutor\n[src/serena/agent.py:62-62]"]
        Agent -->|Assembles Prompts| PromptFact["SerenaPromptFactory\n[src/serena/prompt_factory.py:39-39]"]
        Agent -->|Executes Code| Repl["SerenaRepl\n[src/serena/agent.py:60-60]"]
    end

    subgraph "Project & Language Layer"
        Agent -->|Activates| Proj["Project\n[src/serena/project.py:32-150]"]
        Proj -->|Maintains| MemMgr["MemoryManager\n[src/serena/project.py:86-90]"]
        Proj -->|Controls| LSMgr["LanguageServerManager\n[src/serena/ls_manager.py:76-158]"]
        LSMgr -->|Spawns| SolidLS["SolidLanguageServer\n[src/solidlsp/solid_language_server.py]"]
    end

    subgraph "Monitoring Layer"
        Agent -->|Launches| Dashboard["SerenaDashboardAPI\n[src/serena/dashboard/dashboard_api.py]"]
        Dashboard -->|Streams Logs| LogHandler["MemoryLogHandler\n[src/serena/util/logging.py:63-63]"]
    end
```

Sources: [src/serena/agent.py:45-80](), [src/serena/mcp.py:144-173](), [src/serena/project.py:32-150](), [src/serena/ls_manager.py:76-158]()

---

## Runtime Execution Flow

When an LLM client invokes a tool or submits code through the MCP protocol, requests flow through the transport layer down into the agent task queue and execution backends.

**Diagram: Request Execution Sequence from Client to Tool and Language Backend**

```mermaid
sequenceDiagram
    participant Client as "MCPClient"
    participant FastMCP as "SerenaFastMCPTool\n[src/serena/mcp.py:85-160]"
    participant Agent as "SerenaAgent\n[src/serena/agent.py:227-383]"
    participant TaskExec as "TaskExecutor\n[src/serena/agent.py:62-62]"
    participant Tool as "Tool.apply_ex()\n[src/serena/tools/tools_base.py]"
    participant LSManager as "LanguageServerManager\n[src/serena/ls_manager.py:76-158]"

    Client->>FastMCP: "JSON-RPC tool call"
    FastMCP->>Agent: "execute_task()"
    Agent->>TaskExec: "issue_task() / execute_task()"
    TaskExec->>Tool: "apply_ex(log_call=True, **kwargs)"
    Tool->>LSManager: "LSP request (find_symbol, etc.)"
    LSManager-->>Tool: "LSP response"
    Tool-->>TaskExec: "Result string"
    TaskExec-->>Agent: "Result string"
    Agent-->>FastMCP: "Result string"
    FastMCP-->>Client: "JSON-RPC response"
```

Sources: [src/serena/mcp.py:85-160](), [src/serena/agent.py:227-383](), [src/serena/ls_manager.py:76-158]()

---

## Subsystem Details and Child Pages

For a comprehensive breakdown of each architectural pillar, explore the respective child pages:

1. **[SerenaAgent Core](#3.1)**: Details on agent construction, lifecycle management, tool filtering (`AvailableTools` and `ToolSet`), and session modes.
2. **[MCP Server Integration](#3.2)**: Details on `SerenaMCPFactory`, docstring parsing, OpenAI schema compatibility sanitization, and HTTP/stdio transports.
3. **[Task Execution System](#3.3)**: Details on `TaskExecutor` thread safety, queuing, timeouts, cancellation, and metrics.
4. **[Dashboard and Monitoring](#3.4)**: Details on `SerenaDashboardAPI`, frontend analytics, `MemoryLogHandler`, and tray integration.
5. **[Prompt Factory and System Prompt](#3.5)**: Details on Jinja2-based prompt templating via `interprompt`, `SerenaPromptFactory`, and context fragments.

Sources: [src/serena/agent.py:1-100](), [src/serena/mcp.py:1-100]()

---

