<!-- source: DeepWiki mcp.deepwiki.com · repo SetsunaYukiOvO/x64dbg-mcp · extra page MCP Registries: Tools, Resources, and Prompts · fetched 2026-11-16 -->

# MCP Registries: Tools, Resources, and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/business/MemoryManager.cpp](src/business/MemoryManager.cpp)
- [src/core/MCPPromptRegistry.cpp](src/core/MCPPromptRegistry.cpp)
- [src/core/MCPPromptRegistry.h](src/core/MCPPromptRegistry.h)
- [src/core/MCPResourceRegistry.cpp](src/core/MCPResourceRegistry.cpp)
- [src/core/MCPResourceRegistry.h](src/core/MCPResourceRegistry.h)
- [src/core/MCPToolRegistry.cpp](src/core/MCPToolRegistry.cpp)
- [src/core/MCPToolRegistry.h](src/core/MCPToolRegistry.h)
- [src/handlers/MemoryHandler.cpp](src/handlers/MemoryHandler.cpp)
- [src/handlers/ScriptHandler.cpp](src/handlers/ScriptHandler.cpp)
- [src/handlers/ScriptHandler.h](src/handlers/ScriptHandler.h)
- [src/ui/ConfigEditor.rc](src/ui/ConfigEditor.rc)

</details>



The x64dbg-mcp plugin implements the Model Context Protocol (MCP) by exposing three primary building blocks to LLM clients: **Tools**, **Resources**, and **Prompts**. These registries act as the bridge between the standardized MCP interface and the internal debugger logic, allowing AI models to discover capabilities, read debugger state, and follow complex troubleshooting workflows.

## MCPToolRegistry

The `MCPToolRegistry` manages the active capabilities (tools) that an LLM can invoke. Each tool is defined by a schema that describes its purpose and expected parameters, which the LLM uses to generate valid calls.

### Tool Definition and Validation
Tools are defined using the `MCPToolDefinition` struct [src/core/MCPToolRegistry.h:30-49](). This struct maps a user-friendly MCP tool name (e.g., `debug_step_into`) to an internal JSON-RPC method (e.g., `debug.step_into`).

Key functions in the tool lifecycle include:
*   **`ToMCPFormat`**: Converts the internal definition into a JSON schema compliant with the MCP specification [src/core/MCPToolRegistry.cpp:28-50]().
*   **`ValidateArguments`**: Performs strict type and requirement checking on arguments provided by the LLM before they are dispatched to handlers [src/core/MCPToolRegistry.cpp:52-103](). It supports types like `string`, `number`, `integer`, `boolean`, `object`, and `array` [src/core/MCPToolRegistry.cpp:67-84]().
*   **`RegisterDefaultTools`**: Populates the registry with the 60+ available debugger operations, categorized into Debug Control, Registers, Memory, Breakpoints, and Unpacking [src/core/MCPToolRegistry.cpp:151-249]().

### Tool Data Flow
The following diagram illustrates how a tool request from an LLM is validated and transformed into a debugger action.

**LLM Tool Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Prompt: 'Step into the next instruction'"]
    end

    subgraph "MCP Registry Layer"
        B["MCPToolRegistry::FindTool('debug_step_into')"]
        C["MCPToolDefinition::ValidateArguments(params)"]
        D["MCPToolDefinition::TransformToJSONRPC(mcpArgs)"]
    end

    subgraph "Code Entity Space"
        E["MethodDispatcher::Dispatch('debug.step_into')"]
        F["DebugHandler::step_into()"]
        G["DebugController::StepInto()"]
        H["DbgCmdExec('stepinto')"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```
**Sources:** [src/core/MCPToolRegistry.cpp:131-137](), [src/core/MCPToolRegistry.cpp:52-103](), [src/core/MCPToolRegistry.cpp:105-108](), [src/handlers/MemoryHandler.cpp:13-23]()

---

## MCPResourceRegistry

The `MCPResourceRegistry` provides passive, read-only data sources. Unlike tools, which perform actions, resources provide context about the current state of the debugged process.

### Direct Resources vs. Templates
The registry supports two types of resources:
1.  **Direct Resources**: Static URIs that point to specific debugger states, such as `debugger://state/current` or `debugger://registers/all` [src/core/MCPResourceRegistry.cpp:65-119]().
2.  **Resource Templates**: Dynamic URIs using parameters, such as `memory://{address}/{size}` or `module://{module_name}/info` [src/core/MCPResourceRegistry.cpp:122-185]().

### Implementation of ReadResource
When a client requests a resource via `ReadResource(uri)`, the registry often internally dispatches a JSON-RPC call to the corresponding handler to fetch the data [src/core/MCPResourceRegistry.cpp:232-247](). For example, reading `debugger://registers/all` triggers a call to `register.list` [src/core/MCPResourceRegistry.cpp:240-247]().

**Resource Resolution Logic**
| URI Type | Example | Internal Mechanism |
| :--- | :--- | :--- |
| **Static** | `debugger://modules/list` | Calls `MethodDispatcher::Dispatch("symbol.modules")` |
| **Template** | `memory://0x401000/64` | Parses URI, calls `MemoryHandler::Read` with address/size |
| **Direct** | `debugger://stack/trace` | Calls `MethodDispatcher::Dispatch("stack.get")` |

**Sources:** [src/core/MCPResourceRegistry.h:25-48](), [src/core/MCPResourceRegistry.cpp:232-250]()

---

## MCPPromptRegistry

The `MCPPromptRegistry` manages pre-built instruction templates that guide LLMs through complex debugging workflows. These templates help the model understand how to combine multiple tools and resources to solve a specific problem.

### Default Prompt Templates
The registry includes several expert-level workflows in `RegisterDefaultPrompts` [src/core/MCPPromptRegistry.cpp:161-170]():
*   **`analyze-crash`**: Instructs the model to examine `debugger://state/current`, registers, and stack traces to identify root causes [src/core/MCPPromptRegistry.cpp:38-48]().
*   **`unpack-binary`**: Guides the model through OEP detection, memory dumping, and PE rebuilding using `dump_detect_oep` and `dump_auto_unpack` [src/core/MCPPromptRegistry.cpp:70-80]().
*   **`find-vulnerability`**: Directs the model to search for buffer overflows or use-after-free patterns using disassembly and memory analysis [src/core/MCPPromptRegistry.cpp:49-58]().

### Workflow Generation
When a client calls `GetPrompt`, the registry retrieves the `MCPPromptDefinition` and fills its template with provided arguments (e.g., a specific `crash_address`) [src/core/MCPPromptRegistry.cpp:34-158]().

**Workflow Generation Diagram**
```mermaid
graph LR
    subgraph "Natural Language Space"
        P["User: 'Analyze crash at 0x401234'"]
    end

    subgraph "MCP Registry Layer"
        R["MCPPromptRegistry::GetPrompt('analyze-crash')"]
        T["MCPPromptDefinition::GeneratePrompt(args)"]
    end

    subgraph "Code Entity Space"
        M["MCPPromptMessage { role: 'user', content: '...' }"]
        S["Resource: debugger://state/current"]
        L["Tool: disassembly_at"]
    end

    P --> R
    R --> T
    T --> M
    M -.-> S
    M -.-> L
```
**Sources:** [src/core/MCPPromptRegistry.h:36-48](), [src/core/MCPPromptRegistry.cpp:34-48](), [src/core/MCPPromptRegistry.cpp:102-110]()

---

## Summary of Registry Capabilities

| Registry | Primary Class | Data Entity | Key Function |
| :--- | :--- | :--- | :--- |
| **Tools** | `MCPToolRegistry` | `MCPToolDefinition` | `ValidateArguments` |
| **Resources** | `MCPResourceRegistry` | `MCPResourceDefinition` | `ReadResource` |
| **Prompts** | `MCPPromptRegistry` | `MCPPromptDefinition` | `GeneratePrompt` |

**Sources:** [src/core/MCPToolRegistry.h:54-90](), [src/core/MCPResourceRegistry.h:67-118](), [src/core/MCPPromptRegistry.h:72-108]()

---

