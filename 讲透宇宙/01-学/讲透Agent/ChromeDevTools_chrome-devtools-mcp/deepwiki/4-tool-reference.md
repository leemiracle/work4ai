<!-- source: DeepWiki mcp.deepwiki.com · repo ChromeDevTools/chrome-devtools-mcp · page 4 Tool Reference · fetched 2026-11-13 -->

# Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool-reference.md](docs/tool-reference.md)
- [src/telemetry/tool_call_metrics.json](src/telemetry/tool_call_metrics.json)
- [src/tools/memory.ts](src/tools/memory.ts)
- [src/tools/tools.ts](src/tools/tools.ts)
- [tests/tools/memory.test.ts](tests/tools/memory.test.ts)

</details>



This page serves as the parent reference section for all tools exposed by the `chrome-devtools-mcp` server. Tools are the primary mechanism through which AI clients interact with Chrome browser instances, allowing them to automate inputs, navigate pages, emulate device conditions, analyze performance, inspect networks, debug scripts, examine memory, and manage extensions or Progressive Web Apps.

For details on how tools are registered and initialized, see [Application Entry Points](#3.2). For information on how tool calls are dispatched and validated, see [Tool Execution Pipeline](#3.4).

## Tool System Architecture

The tool system uses a modular definition pattern where each tool is constructed via helper functions (`defineTool` or `definePageTool`) and registered dynamically into the MCP server instance based on runtime flags and configuration.

### Code-to-System Mapping: Tool Definition
The following diagram bridges high-level agent concepts to the corresponding TypeScript entities and handlers in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space (AI Agent / User)"
        [NL_Tool] -- "maps to" --> [DefinePageTool]
        [NL_Params] -- "validated by" --> [ZodSchema]
    end

    subgraph "Code Entity Space (TypeScript)"
        [ToolDef] ["ToolDefinition (Interface)"]
        [DefinePageTool] ["definePageTool (Function)"]
        [ZodSchema] ["schema (ZodObject)"]
        [Handler] ["handler (Async Function)"]
        [McpContext] ["McpContext (Class)"]
        [McpResponse] ["McpResponse (Class)"]
    end

    [DefinePageTool] -- "produces" --> [ToolDef]
    [ToolDef] -- "contains" --> [Handler]
    [Handler] -- "uses" --> [McpContext]
    [Handler] -- "populates" --> [McpResponse]
```
Sources: [src/tools/ToolDefinition.ts:1-60](), [src/index.ts:1-50]()

### Tool Handler Interface
Tool execution handlers are asynchronous functions receiving a structured request context, response wrapper, and system state manager:

| Parameter | Type | Description |
|-----------|------|-------------|
| `request` | `Request<Schema>` | Contains `params` validated against the tool's Zod schema and target `page` references [src/tools/ToolDefinition.ts:1-60](). |
| `response` | `McpResponse` | Aggregates response output lines, snapshots, and binary attachments [src/McpResponse.ts:1-50](). |
| `context` | `McpContext` | Manages page lifecycle, workspace security checks, and heap snapshot caches [src/McpContext.ts:1-80](). |

Sources: [src/tools/ToolDefinition.ts:1-60](), [src/McpResponse.ts:1-50](), [src/McpContext.ts:1-80]()

## Tool Categories and Filtering

The server aggregates tools using `createTools`, filtering capabilities according to CLI flags and internal category definitions [src/tools/tools.ts:32-63]().

### Code-to-System Mapping: Category Mapping
This diagram illustrates how command-line flags and internal category constants map to individual tool modules inside `src/tools/`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        [AgentFeatureRequest] ["Feature Request"]
    end

    subgraph "Code Entity Space (TypeScript)"
        [FlagMem] ["ParsedArguments.memoryDebugging"]
        [MOD_MEM] ["memory.ts"]
        [CreateTools] ["createTools(args)"]
        [ToolList] ["Array<ToolDefinition>"]
    end

    [AgentFeatureRequest] -- "requires flag" --> [FlagMem]
    [FlagMem] -- "conditionally loads" --> [MOD_MEM]
    [MOD_MEM] -- "defines" --> [CreateTools]
    [CreateTools] -- "returns" --> [ToolList]
```
Sources: [src/tools/tools.ts:32-63](), [src/tools/memory.ts:33-72]()

### Category Summary
Tools are grouped into distinct functional categories, many of which require explicit enabling flags:

| Category | Description | Enabling Flag / Condition |
|----------|-------------|----------------------------|
| **Input Automation** | Element interaction (`click`, `fill`, `drag`, etc.) | None (Default) |
| **Navigation & Pages** | Page lifecycle and tab management | None (Default) |
| **Emulation** | Network conditions, CPU throttling, geolocation | None (Default) |
| **Performance Analysis** | Tracing, insight analysis, Lighthouse | None (Default) |
| **Network Inspection** | HTTP request and response tracking | None (Default) |
| **Debugging & Scripting** | Script execution, snapshots, screenshots | None (Default) |
| **Console Messages** | Console log filtering and error inspection | None (Default) |
| **CSS Inspection** | Cascade and rule evaluation via CDP | None (Default) |
| **Memory Debugging** | Heap snapshots, retainers, and dominator analysis | `--memoryDebugging` [src/tools/memory.ts:70-72]() |
| **Extensions** | Chrome extension loading and management | `--categoryExtensions` |
| **Third-Party Tools** | Third-party developer tool execution | `--categoryExperimentalThirdParty` |
| **WebMCP** | In-page tool integration | `--categoryExperimentalWebmcp` |
| **PWA Automation** | Progressive Web App lifecycle tools | `--categoryPwa` |
| **DevTools Comments** | Comment thread resolution and inspection | None (Default) |

Sources: [docs/tool-reference.md:5-75](), [src/tools/tools.ts:32-63](), [src/tools/memory.ts:33-72]()

## Slim Mode
When operating in resource-constrained contexts, the server supports a `--slim` mode which restricts the registered toolset to a minimal set defined in `src/tools/slim/tools.ts`, reducing token overhead for connected LLMs [src/tools/tools.ts:26-49]().

Sources: [src/tools/tools.ts:26-49]()

## Child Pages

For comprehensive parameter listings, schemas, and usage instructions, see the following child pages:

- [Tool Categories Overview](#4.1) — Cross-cutting concepts (`uid`, `pageId`, `filePath`, timeout, `includeSnapshot`).
- [Input Automation Tools](#4.2) — `click`, `drag`, `fill`, `fill_form`, `handle_dialog`, `hover`, `press_key`, `type_text`, `upload_file`, `click_at`.
- [Navigation and Page Management](#4.3) — `close_page`, `list_pages`, `navigate_page`, `new_page`, `select_page`, `wait_for`.
- [Emulation Tools](#4.4) — `emulate` and `resize_page`.
- [Performance Analysis Tools](#4.5) — `performance_start_trace`, `performance_stop_trace`, `performance_analyze_insight`, `lighthouse_audit`.
- [Network Inspection Tools](#4.6) — `list_network_requests` and `get_network_request`.
- [Debugging and Scripting Tools](#4.7) — `evaluate_script`, `take_screenshot`, `take_snapshot`, `screencast_start`, `screencast_stop`.
- [Console Tools](#4.8) — `list_console_messages` and `get_console_message`.
- [CSS Inspection Tools](#4.9) — `get_css_styles` and cascade inspection.
- [Memory Debugging Tools](#4.10) — Heap snapshot tool suite (`take_heapsnapshot`, `get_heapsnapshot_summary`, `get_heapsnapshot_details`, etc.) [src/tools/memory.ts:33-211]().
- [Extensions and Third-Party Tools](#4.11) — Extension management, 3P developer tools, and WebMCP.
- [PWA Automation Tools](#4.12) — `install_pwa`, `uninstall_pwa`, `launch_pwa`, `get_os_app_state`.
- [DevTools Comments and Reveal Tools](#4.13) — Comment threads and `reveal_in_devtools`.

Sources: [docs/tool-reference.md:1-75](), [src/tools/memory.ts:33-211]()

---

