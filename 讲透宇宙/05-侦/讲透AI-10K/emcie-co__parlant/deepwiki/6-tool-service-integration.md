<!-- source: DeepWiki mcp.deepwiki.com · repo emcie-co/parlant · page 6 Tool & Service Integration · fetched 2026-11-19 -->

# Tool & Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/core/engines/alpha/tool_event_generator.py](src/parlant/core/engines/alpha/tool_event_generator.py)
- [src/parlant/core/services/tools/mcp_service.py](src/parlant/core/services/tools/mcp_service.py)
- [src/parlant/core/services/tools/openapi.py](src/parlant/core/services/tools/openapi.py)
- [src/parlant/core/services/tools/plugins.py](src/parlant/core/services/tools/plugins.py)
- [src/parlant/core/services/tools/service_registry.py](src/parlant/core/services/tools/service_registry.py)
- [src/parlant/core/tools.py](src/parlant/core/tools.py)
- [tests/core/stable/engines/alpha/test_mcp.py](tests/core/stable/engines/alpha/test_mcp.py)
- [tests/core/stable/engines/alpha/test_tool_caller.py](tests/core/stable/engines/alpha/test_tool_caller.py)
- [tests/core/stable/services/tools/test_mcp_client.py](tests/core/stable/services/tools/test_mcp_client.py)
- [tests/core/stable/services/tools/test_plugin_client.py](tests/core/stable/services/tools/test_plugin_client.py)
- [tests/core/stable/test_capability_vector_store.py](tests/core/stable/test_capability_vector_store.py)

</details>



## Purpose and Scope

This document provides an overview of Parlant's tool integration system, which enables agents to interact with external capabilities and workflows. Tools extend agent functionality by allowing them to query databases, call APIs, execute workflows, and perform actions beyond text generation.

This overview covers:
- The role of tools in the Parlant architecture
- Core tool abstractions and data structures
- High-level architecture of service integration
- How tools connect to the guideline system

For detailed information on specific topics:
- **Tool calling mechanics and execution flow**: See page [Tool Calling System](#6.1)
- **Specific service provider implementations**: See page [Service Types & Providers](#6.2)
- **Creating and implementing custom tools**: See page [Implementing Tool Services](#6.3)

## Role of Tools in Parlant

Tools serve as Parlant's integration layer with external systems. Unlike traditional LLM tool calling where tools are always available in the prompt, Parlant associates tools with specific guidelines. A tool becomes available only when its associated guideline matches the current conversational context.

This conditional availability prevents false-positive tool invocations and keeps the context focused. For example, a `book_flight` tool is only considered when a guideline about flight booking matches, rather than being permanently present in every prompt.

**Sources:**
- [src/parlant/core/engines/alpha/tool_event_generator.py:125-127]()
- [src/parlant/core/engines/alpha/tool_calling/tool_caller.py:166-177]()

## System Architecture

### High-Level Architecture

The tool integration system consists of layers that separate concerns between definition, registration, discovery, and execution. Parlant supports multiple service types, including OpenAPI, SDK-based Plugins, and the Model Context Protocol (MCP).

```mermaid
graph TB
    subgraph "Definition Layer (Code Entity Space)"
        SDK["@tool Decorator<br/>plugins.py"]
        OpenAPI["OpenAPI Spec<br/>openapi.py"]
        MCP["MCP Protocol<br/>mcp_service.py"]
        Local["LocalToolService<br/>tools.py"]
    end
    
    subgraph "Service Layer"
        PluginServer["PluginServer<br/>FastAPI HTTP server"]
        PluginClient["PluginClient<br/>HTTP client"]
        OpenAPIClient["OpenAPIClient<br/>aiopenapi3 wrapper"]
        MCPToolClient["MCPToolClient<br/>mcp_service.py"]
        LocalToolService["LocalToolService<br/>in-process"]
    end
    
    subgraph "Registry Layer"
        ServiceRegistry["ServiceDocumentRegistry<br/>service_registry.py"]
        ToolService["ToolService<br/>abstract interface"]
    end
    
    subgraph "Execution Layer"
        ToolCaller["ToolCaller<br/>tool_caller.py"]
        ToolEventGenerator["ToolEventGenerator<br/>tool_event_generator.py"]
    end
    
    SDK --> PluginServer
    PluginServer --> PluginClient
    OpenAPI --> OpenAPIClient
    MCP --> MCPToolClient
    Local --> LocalToolService
    
    PluginClient -.implements.-> ToolService
    OpenAPIClient -.implements.-> ToolService
    MCPToolClient -.implements.-> ToolService
    LocalToolService -.implements.-> ToolService
    
    ToolService --> ServiceRegistry
    ServiceRegistry --> ToolCaller
    ToolCaller --> ToolEventGenerator
```

**Key architectural principles:**

1. **Decoupled definition from execution**: Tools can be defined via Python decorators, OpenAPI specs, or MCP protocol, but all execute through the same `ToolService` interface [src/parlant/core/tools.py:347-373]().
2. **Service registry pattern**: The `ServiceDocumentRegistry` provides unified discovery and persistence across heterogeneous service types [src/parlant/core/services/tools/service_registry.py:125-154]().
3. **Guideline-based activation**: Tools are associated with guidelines, ensuring they are only called when contextually relevant [src/parlant/core/engines/alpha/tool_event_generator.py:145-148]().

**Sources:**
- [src/parlant/core/tools.py:347-373]()
- [src/parlant/core/services/tools/plugins.py:510-530]()
- [src/parlant/core/services/tools/service_registry.py:125-154]()
- [src/parlant/core/services/tools/mcp_service.py:141-163]()

### Integration with Engine Processing

Tools integrate into the AlphaEngine's processing loop. The `ToolEventGenerator` manages the transition from matched guidelines to executed tool events.

```mermaid
graph LR
    Match["Guideline Match<br/>GuidelineMatch"]
    Resolve["Relationship Resolution<br/>RelationalResolver"]
    Infer["Tool Inference<br/>ToolCaller.infer_tool_calls"]
    Execute["Tool Execution<br/>ToolCaller.execute_tool_calls"]
    
    Match --> Resolve
    Resolve --> Infer
    Infer --> Execute
    Execute -.ToolResult.-> Resolve
```

When guidelines match:
1. `ToolEventGenerator` creates a `ToolPreexecutionState` [src/parlant/core/engines/alpha/tool_event_generator.py:92-116]().
2. `ToolCaller` infers which tools to call based on `tool_enabled_guideline_matches` [src/parlant/core/engines/alpha/tool_event_generator.py:137-148]().
3. Tools execute via `ToolCaller.execute_tool_calls`, returning `ToolResult` objects [src/parlant/core/engines/alpha/tool_event_generator.py:172-175]().
4. Tool results can inject `TransientGuideline` objects, potentially triggering behavior re-evaluation [src/parlant/core/tools.py:183-184]().

**Sources:**
- [src/parlant/core/engines/alpha/tool_event_generator.py:92-175]()
- [src/parlant/core/tools.py:183-184]()

## Core Abstractions

### Tool Schema

The `Tool` dataclass defines a tool's interface independently of its implementation:

```mermaid
graph TB
    Tool["Tool (Code Entity)<br/>src/parlant/core/tools.py:252"]
    
    Tool --> Name["name: str"]
    Tool --> Desc["description: str"]
    Tool --> Params["parameters: dict<br/>ToolParameterDescriptor"]
    Tool --> Req["required: list[str]"]
    Tool --> Conseq["consequential: bool"]
    Tool --> Overlap["overlap: ToolOverlap"]
```

The `parameters` dictionary maps parameter names to tuples containing a `ToolParameterDescriptor` (type info, enums, descriptions) and `ToolParameterOptions` (execution-specific settings).

**Sources:** [src/parlant/core/tools.py:252-282]()

### Tool Context

Every tool execution receives a `ToolContext` providing access to the current conversational context and allowing direct emissions to the session.

| Field / Method | Purpose |
|----------------|---------|
| `agent_id`, `session_id`, `customer_id` | Identifiers for the current context [src/parlant/core/tools.py:102-104]() |
| `emit_message(message)` | Directly send a message to the user [src/parlant/core/tools.py:110-114]() |
| `emit_status(status, data)` | Update the session status (e.g., "processing") [src/parlant/core/tools.py:117-124]() |
| `plugin_data` | Service-specific configuration data [src/parlant/core/tools.py:105]() |

**Sources:** [src/parlant/core/tools.py:83-131]()

### Tool Result

Tools return `ToolResult` objects containing data and control directives.

| Field | Purpose |
|-------|---------|
| `data` | Main output seen by the agent [src/parlant/core/tools.py:166-168]() |
| `metadata` | Frontend-only information, invisible to the agent [src/parlant/core/tools.py:169-172]() |
| `control` | Session mode (`auto`/`manual`) and result lifespan [src/parlant/core/tools.py:174-175]() |
| `guidelines` | `TransientGuideline` objects for dynamic behavior modification [src/parlant/core/tools.py:183-184]() |

**Sources:** [src/parlant/core/tools.py:162-201]()

## Service Types Overview

Parlant supports several tool integration methods via the `ToolService` interface.

### Service Type Comparison

| Service Type | Implementation Class | Protocol | Description |
|--------------|----------------------|----------|-------------|
| **SDK (Plugin)** | `PluginClient` | HTTP/REST | Python functions decorated with `@tool` [src/parlant/core/services/tools/plugins.py:814]() |
| **MCP** | `MCPToolClient` | MCP | Connects to Model Context Protocol servers [src/parlant/core/services/tools/mcp_service.py:141]() |
| **OpenAPI** | `OpenAPIClient` | REST | Generates tools from OpenAPI/Swagger specs [src/parlant/core/services/tools/openapi.py:53]() |
| **Local** | `LocalToolService` | In-process | Directly imports Python modules [src/parlant/core/tools.py:387]() |

For detailed information on each service type, see **page [Service Types & Providers](#6.2)**.

**Sources:**
- [src/parlant/core/services/tools/plugins.py:814]()
- [src/parlant/core/services/tools/mcp_service.py:141]()
- [src/parlant/core/services/tools/openapi.py:53]()
- [src/parlant/core/tools.py:387]()

## Tool Execution Flow

The `ToolCaller` manages the lifecycle of a tool call, from argument inference to execution.

1. **Batching**: Tools are grouped into `ToolCallBatch` objects based on their `ToolOverlap` strategy [tests/core/stable/engines/alpha/test_tool_caller.py:32-34]().
2. **Inference**: The engine uses an LLM to fill tool arguments based on the `interaction_history` and `ToolParameterDescriptor` [src/parlant/core/engines/alpha/tool_event_generator.py:151-153]().
3. **Validation**: Arguments are validated and normalized [src/parlant/core/services/tools/plugins.py:65-66]().
4. **Execution**: The `ToolService` invokes the underlying function or API [src/parlant/core/engines/alpha/tool_event_generator.py:172-175]().

For comprehensive details on the tool calling process, see **page [Tool Calling System](#6.1)**.

**Sources:**
- [src/parlant/core/engines/alpha/tool_event_generator.py:151-175]()
- [src/parlant/core/services/tools/plugins.py:65-66]()

## Implementing Custom Tools

The recommended way to implement tools is using the `@tool` decorator.

```python
from parlant.core.services.tools.plugins import tool
from parlant.core.tools import ToolContext, ToolResult

@tool
async def get_weather(context: ToolContext, city: str) -> ToolResult:
    """Provides the current weather for a city."""
    # Logic to fetch weather
    return ToolResult(data={"temp": 22, "unit": "Celsius"})
```

### Key Features
- **Type Safety**: Parlant infers schema from Python type hints [src/parlant/core/services/tools/plugins.py:154-180]().
- **Documentation**: Docstrings are used as tool descriptions for the LLM [src/parlant/core/services/tools/plugins.py:461-471]().
- **Transient Guidelines**: Tools can return logic that the agent must follow immediately after execution [src/parlant/core/tools.py:143-160]().

For a full guide on implementing tools, see **page [Implementing Tool Services](#6.3)**.

**Sources:**
- [src/parlant/core/services/tools/plugins.py:154-180]()
- [src/parlant/core/services/tools/plugins.py:461-471]()
- [src/parlant/core/tools.py:143-160]()

---

