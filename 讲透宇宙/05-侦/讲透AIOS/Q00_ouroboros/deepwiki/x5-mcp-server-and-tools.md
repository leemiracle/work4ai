<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · extra page MCP Server and Tools · fetched 2026-11-16 -->

# MCP Server and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ouroboros/cli/commands/mcp.py](src/ouroboros/cli/commands/mcp.py)
- [src/ouroboros/mcp/server/adapter.py](src/ouroboros/mcp/server/adapter.py)
- [src/ouroboros/mcp/server/protocol.py](src/ouroboros/mcp/server/protocol.py)
- [src/ouroboros/mcp/server/security.py](src/ouroboros/mcp/server/security.py)
- [src/ouroboros/mcp/tools/__init__.py](src/ouroboros/mcp/tools/__init__.py)
- [src/ouroboros/mcp/tools/authoring_handlers.py](src/ouroboros/mcp/tools/authoring_handlers.py)
- [src/ouroboros/mcp/tools/definitions.py](src/ouroboros/mcp/tools/definitions.py)
- [src/ouroboros/mcp/tools/pm_handler.py](src/ouroboros/mcp/tools/pm_handler.py)
- [src/ouroboros/orchestrator/agent_runtime_context.py](src/ouroboros/orchestrator/agent_runtime_context.py)
- [src/ouroboros/orchestrator/control_bus.py](src/ouroboros/orchestrator/control_bus.py)
- [tests/integration/mcp/test_server_adapter.py](tests/integration/mcp/test_server_adapter.py)
- [tests/unit/cli/test_mcp_nested_guard.py](tests/unit/cli/test_mcp_nested_guard.py)
- [tests/unit/mcp/server/test_adapter.py](tests/unit/mcp/server/test_adapter.py)
- [tests/unit/mcp/server/test_security.py](tests/unit/mcp/server/test_security.py)
- [tests/unit/mcp/tools/test_definitions.py](tests/unit/mcp/tools/test_definitions.py)
- [tests/unit/mcp/tools/test_handler_subagent_wiring.py](tests/unit/mcp/tools/test_handler_subagent_wiring.py)
- [tests/unit/mcp/tools/test_round5_fixes.py](tests/unit/mcp/tools/test_round5_fixes.py)
- [tests/unit/orchestrator/test_agent_runtime_context.py](tests/unit/orchestrator/test_agent_runtime_context.py)
- [tests/unit/orchestrator/test_control_bus.py](tests/unit/orchestrator/test_control_bus.py)

</details>



## Purpose and Scope

This document describes the MCP (Model Context Protocol) server architecture and the suite of tools exposed by Ouroboros. The MCP server provides a standardized interface for external clients (like Claude Desktop) to access Ouroboros functionality through JSON-RPC protocol handlers. This page covers the `MCPServerAdapter` implementation, the security layer, tool registration patterns, and the integration with specialized handlers for authoring, execution, and evolution.

For information about how the MCP server integrates with the CLI commands, see [Command Overview](). For details on the execution engine that powers the `execute_seed` tool, see [Orchestrator Runner](). For event persistence used by status and query tools, see [Event Store and Persistence]().

---

## MCP Server Architecture

The MCP server is implemented as an adapter over the `FastMCP` library, providing JSON-RPC endpoints for tools, resources, and prompts. The server supports three transport modes: `stdio` (for Claude Desktop integration), `sse` (Server-Sent Events), and `streamable-http` [src/ouroboros/mcp/server/adapter.py:45]().

### Core Components

**MCPServerAdapter** [src/ouroboros/mcp/server/adapter.py:214-411]()
The main server implementation that:
- Registers tool, resource, and prompt handlers using `register_tool`, `register_resource`, and `register_prompt` [src/ouroboros/mcp/server/adapter.py:269-322]().
- Manages the FastMCP server lifecycle and transport validation [src/ouroboros/mcp/server/adapter.py:109-118]().
- Handles tool signature generation for correct JSON schema inference, ensuring flat argument dictionaries for clients [src/ouroboros/mcp/server/adapter.py:165-176]().
- Converts internal `Result` types to `MCPToolResult` protocol responses while preserving metadata [src/ouroboros/mcp/server/adapter.py:69-81]().

**SecurityLayer** [src/ouroboros/mcp/server/security.py:437-530]()
Enforces authentication, authorization, and rate limiting before requests reach the tool handlers.

**ControlBus** [src/ouroboros/orchestrator/control_bus.py:83-100]()
An in-process concurrent publish/subscribe surface for control events (e.g., `control.directive.emitted`). It allows handlers to react to system directives without blocking the primary execution flow [src/ouroboros/orchestrator/control_bus.py:3-8]().

### Architecture Diagram: Code Entity Space

This diagram shows how high-level MCP concepts map to specific classes and functions in the codebase.

```mermaid
graph TB
    subgraph "MCP Protocol Entry"
        [Adapter] --> ["MCPServerAdapter (adapter.py)"]
        [CreateServer] --> ["create_ouroboros_server() (adapter.py)"]
    end
    
    subgraph "Reactive Surface"
        [Bus] --> ["ControlBus (control_bus.py)"]
        [Pub] --> ["ControlBus.publish() (control_bus.py)"]
    end
    
    subgraph "Tool Logic"
        [Definitions] --> ["get_ouroboros_tools() (definitions.py)"]
        [Authoring] --> ["InterviewHandler (authoring_handlers.py)"]
        [PMAuthoring] --> ["PMInterviewHandler (pm_handler.py)"]
        [ExecHandler] --> ["ExecuteSeedHandler (execution_handlers.py)"]
    end

    [CreateServer] --> [Adapter]
    [Adapter] --> [Definitions]
    [Definitions] --> [Authoring]
    [Definitions] --> [PMAuthoring]
    [Definitions] --> [ExecHandler]
    [ExecHandler] --> [Bus]
```
**Sources:** [src/ouroboros/mcp/server/adapter.py:214-411](), [src/ouroboros/mcp/tools/definitions.py:26-62](), [src/ouroboros/orchestrator/control_bus.py:83-164]()

---

## Tool Registration and Handler Pattern

Ouroboros uses a decentralized handler pattern where each tool's logic is encapsulated in a dedicated class.

### Signature Inference and Sanitization
FastMCP generates JSON schemas from Python function signatures. To ensure clients can send flat argument dictionaries, `MCPServerAdapter` dynamically builds signatures using `inspect.Signature` [src/ouroboros/mcp/server/adapter.py:165-176](). It also sanitizes parameter names to ensure they are valid Python identifiers (e.g., converting `file-path` to `file_path`) while maintaining a mapping to the original MCP parameter names via `_build_tool_signature_with_aliases` [src/ouroboros/mcp/server/adapter.py:196-203]().

### Tool Handler Implementation
Each handler must implement a `definition` property and a `handle` method [src/ouroboros/mcp/server/protocol.py]().

| Component | Role | Code Reference |
|-----------|------|----------------|
| `definition` | Returns `MCPToolDefinition` (metadata) | [src/ouroboros/mcp/tools/authoring_handlers.py:255-275]() |
| `handle` | Executes tool logic and returns `Result` | [src/ouroboros/mcp/tools/authoring_handlers.py:277-310]() |

**Sources:** [src/ouroboros/mcp/server/adapter.py:165-207](), [src/ouroboros/mcp/tools/authoring_handlers.py:255-310](), [tests/unit/mcp/tools/test_definitions.py:77-80]()

---

## Authoring and PM Tools

The authoring phase is handled by specialized interview engines that crystallize natural language into seeds.

### Interview and Seed Generation
- **`InterviewHandler`**: Manages interactive requirement-clarification interviews using `InterviewEngine` [src/ouroboros/mcp/tools/authoring_handlers.py:5-6](). It tracks `InterviewState` and detects completion signals like "done" or "generate seed" [src/ouroboros/mcp/tools/authoring_handlers.py:151-175]().
- **`GenerateSeedHandler`**: Converts completed interviews into immutable Seeds. It requires specific client-side gates to be acknowledged, such as `seed_ready_acceptance_guard` [src/ouroboros/mcp/tools/authoring_handlers.py:83-89]().
- **`PMInterviewHandler`**: A specialized handler for product-manager-focused interviews. It tracks `decide_later_items` and computes diffs for deferred requirements [src/ouroboros/mcp/tools/pm_handler.py:8-12]().

**Sources:** [src/ouroboros/mcp/tools/authoring_handlers.py:1-175](), [src/ouroboros/mcp/tools/pm_handler.py:1-17]()

---

## Tool Catalog and Execution Flow

The system provides a wide range of tools for the evolutionary loop, managed via convenience factories in `definitions.py` [src/ouroboros/mcp/tools/definitions.py:86-226]().

### Key Handlers
- **`ouroboros_execute_seed`**: Synchronous execution of a task specification. It accepts either `seed_content` or `seed_path` [tests/unit/mcp/tools/test_definitions.py:82-98]().
- **`ouroboros_qa`**: Evaluates code or document artifacts against a `quality_bar` [tests/unit/mcp/tools/test_handler_subagent_wiring.py:50-61]().
- **`ouroboros_lateral_think`**: Invokes lateral thinking personas to break stagnation patterns [src/ouroboros/mcp/tools/definitions.py:34]().
- **`ouroboros_query_events`**: Queries the `EventStore` for historical session data [src/ouroboros/mcp/tools/definitions.py:182-186]().

### Natural Language to Code Mapping
This diagram bridges the natural language "triggers" to the underlying code entities.

```mermaid
graph TD
    subgraph "Natural Language Triggers"
        [T1] --> ["'start interview'"]
        [T2] --> ["'run this seed'"]
        [T3] --> ["'pm interview'"]
    end

    subgraph "MCP Tool Layer"
        [M1] --> ["ouroboros_interview"]
        [M2] --> ["ouroboros_execute_seed"]
        [M3] --> ["ouroboros_pm_interview"]
    end

    subgraph "Code Entity Space"
        [C1] --> ["InterviewHandler.handle() (authoring_handlers.py)"]
        [C2] --> ["ExecuteSeedHandler.handle() (execution_handlers.py)"]
        [C3] --> ["PMInterviewHandler.handle() (pm_handler.py)"]
    end

    [T1] --> [M1]
    [M1] --> [C1]
    [T2] --> [M2]
    [M2] --> [C2]
    [T3] --> [M3]
    [M3] --> [C3]
```
**Sources:** [src/ouroboros/mcp/tools/authoring_handlers.py:277-310](), [src/ouroboros/mcp/tools/pm_handler.py:197-205](), [tests/unit/mcp/tools/test_definitions.py:77-117]()

---

## Subagent Dispatch and Plugin Mode

To support restrictive environments (like the Claude Desktop plugin), many handlers implement a "Subagent Dispatch" pattern [tests/unit/mcp/tools/test_handler_subagent_wiring.py:3-9]().

### Plugin Delegation
When running in `plugin` mode, handlers like `QAHandler` or `GenerateSeedHandler` do not call LLMs directly. Instead, they return an `_subagent` payload in the `MCPToolResult` metadata [tests/unit/mcp/tools/test_handler_subagent_wiring.py:59-61](). This payload instructs the host client (e.g., Claude) to execute the tool using its own internal agent, passing along the necessary context [src/ouroboros/mcp/tools/authoring_handlers.py:44-50]().

### Job Management
For long-running tasks like evolution, `StartExecuteSeedHandler` and `StartEvolveStepHandler` manage job IDs. In plugin mode, these handlers return a `delegated_to_plugin` status and a `None` job ID, as the host client is responsible for tracking the execution [tests/unit/mcp/tools/test_round5_fixes.py:79-87]().

**Sources:** [src/ouroboros/mcp/tools/authoring_handlers.py:44-50](), [tests/unit/mcp/tools/test_handler_subagent_wiring.py:1-91](), [tests/unit/mcp/tools/test_round5_fixes.py:57-97]()

---

