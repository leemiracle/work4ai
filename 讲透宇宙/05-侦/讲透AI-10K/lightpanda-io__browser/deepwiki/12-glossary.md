<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/Agent.zig](src/agent/Agent.zig)
- [src/agent/SlashCommand.zig](src/agent/SlashCommand.zig)
- [src/agent/Spinner.zig](src/agent/Spinner.zig)
- [src/agent/Terminal.zig](src/agent/Terminal.zig)
- [src/agent/settings.zig](src/agent/settings.zig)
- [src/browser/Browser.zig](src/browser/Browser.zig)
- [src/browser/Page.zig](src/browser/Page.zig)
- [src/browser/Runner.zig](src/browser/Runner.zig)
- [src/browser/Session.zig](src/browser/Session.zig)
- [src/browser/forms.zig](src/browser/forms.zig)
- [src/browser/js/Caller.zig](src/browser/js/Caller.zig)
- [src/browser/js/Context.zig](src/browser/js/Context.zig)
- [src/browser/js/Env.zig](src/browser/js/Env.zig)
- [src/browser/js/Function.zig](src/browser/js/Function.zig)
- [src/browser/js/Local.zig](src/browser/js/Local.zig)
- [src/browser/js/Snapshot.zig](src/browser/js/Snapshot.zig)
- [src/browser/js/Value.zig](src/browser/js/Value.zig)
- [src/browser/js/bridge.zig](src/browser/js/bridge.zig)
- [src/browser/js/js.zig](src/browser/js/js.zig)
- [src/browser/structured_data.zig](src/browser/structured_data.zig)
- [src/browser/tools.zig](src/browser/tools.zig)
- [src/browser/webapi/Window.zig](src/browser/webapi/Window.zig)
- [src/mcp/tools.zig](src/mcp/tools.zig)
- [src/network/ClockCache.zig](src/network/ClockCache.zig)
- [src/network/CorsGate.zig](src/network/CorsGate.zig)
- [src/network/CorsStore.zig](src/network/CorsStore.zig)
- [src/network/HttpClient.zig](src/network/HttpClient.zig)
- [src/network/Robots.zig](src/network/Robots.zig)
- [src/network/RobotsGate.zig](src/network/RobotsGate.zig)
- [src/script/Recorder.zig](src/script/Recorder.zig)
- [src/script/Runtime.zig](src/script/Runtime.zig)
- [src/script/Schema.zig](src/script/Schema.zig)
- [src/script/command.zig](src/script/command.zig)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts pertinent to the Lightpanda browser project. It provides detailed technical explanations and mappings from natural language concepts to concrete code entities. This glossary is essential for onboarding engineers to quickly understand and navigate the architecture and codebase.

---

## Core Browser Entities

### Page
A `Page` represents a single navigable browser document environment including its DOM, scripting context, and resources. It hosts the root `Frame` and all descendant frames (e.g., iframes). The `Page` owns key components like the DOM factory, JS identity map, arenas for memory management, event managers, and state-versioning counters essential for invalidation of cached info.

- **Implementation**: [src/browser/Page.zig:49-141]()
- **Key Fields**:
  - `session: *Session` — The parent browsing session.
  - `dom_version`, `style_version` — Monotonically increasing counters for DOM and style changes.
  - `factory: Factory` — DOM object factory scoped to the Page.
  - `_arena: *lp.Arena`, `arena: Allocator` — Memory arenas for DOM and related objects.
  - Multiple lookup tables for attributes, styles, datasets, computed styles keyed by nodes.
  - `log_context: log.PageContext` — Context ID for logging related to this page.
  
The `Page` acts as a central container coordinating state and resources correlated to a single webpage instance.

---

### Session
A `Session` embodies a browsing context group with shared state such as cookie jars, local/session storage, IndexedDB, CacheStorage, navigation history, and possibly multiple `Page`s.

- **Implementation**: [src/browser/Session.zig:45-156]()
- **Responsibilities**:
  - Owns browsing state including:
    - `cookie_jar: storage.Cookie.Jar` for managing cookies.
    - `idb: IdbManager` and `cache_store: CacheStore` for database and HTTP cache per origin.
    - `navigations: std.AutoHashMapUnmanaged(u32, *Navigation)` history tracked per top-level frame ID.
  - Manages multiple live `Page` instances.
  - Maintains global "shared workers" and service workers keyed by URLs.
  - Provides cancellation hooks for aborting long waits.
  - Implements download behaviors controlling how file downloads are handled.
  - Enforces navigation throttling, console capture, and tool observer hooks.

A `Session` is a higher-level container that aggregates browser state and multiple pages.

---

### App
The `App` struct represents the global application context, holding top-level resources such as the V8 environment, network client, telemetry system, logging, allocators, etc. 

- **Initialization**: typically set up in `main.zig`.
- Acts as the anchor point for creating and managing `Browser`, `Session`, and other subcomponents.


---

### Browser-Session-Page Relationship Diagram

```mermaid
graph TD
    App["App (main.zig)"] --> Browser["Browser (Browser.zig)"]
    Browser --> Session["Session (Session.zig)"]
    Session --> Page["Page (Page.zig)"]
    Page --> Frame["Frame (Frame.zig)"]
    Page --> Window["Window (webapi/Window.zig)"]
    Window --> Document["Document (webapi/Document.zig)"]
    Frame --> DOMObjects["DOM (Element.zig, Node.zig)"]

    %% JS/V8 integration links
    Session --> V8["V8 Isolate (js/Env.zig)"]
    Page --> JSContext["JS Context (js/Context.zig)"]
```

This diagram illustrates ownership: `App` owns the `Browser`, which manages multiple `Sessions`. Each `Session` holds `Pages` (usually one main top-level page). Pages include multiple `Frame`s and a global `Window` object hosting the DOM.

Sources: [src/browser/Page.zig:49-141](), [src/browser/Session.zig:45-156](), [src/browser/webapi/Window.zig:60-170](), [src/browser/js/Context.zig:40-132]()

---

## JavaScript Integration and Bridging Terms

### V8 Isolate and Env
The `Env` struct wraps a V8 `Isolate` instance, representing an isolated JavaScript runtime sandbox.

- **Implementation**: [src/browser/js/Env.zig:64-140]()
- **Key Responsibilities**:
  - Setup global function templates, handles garbage collection control.
  - Manage inspector connection (for debugging).
  - Hold many `Context` instances across Pages or Workers.
  - Provide synchronization primitives against concurrent operations.
  
### Context
A `Context` maps to a V8 JS execution environment corresponding roughly with a `Page` or a Worker. It owns the global object, microtask queue, module cache, and scheduling facilities.

- **Implementation**: [src/browser/js/Context.zig:40-130]()
- **Important Fields**:
  - `id: usize` unique context identifier.
  - `env: *Env` backreference to the V8 isolate/environment.
  - `page: *Page` page owning this context.
  - `isolate: js.Isolate` shortcut.
  - `handle: v8.Global` persistent V8 context handle.
  - `microtask_queue: *v8.MicrotaskQueue` microtask management.
  - `script_manager: *ScriptManagerBase` manages loaded scripts/modules.
  - `scheduler: Scheduler` for JS macrotasks.
  - `execution: Execution` interface compatible with workers.

### Caller
Represents active V8 -> Zig calls, facilitating marshalling of parameters and return values.

- **Implementation**: [src/browser/js/Caller.zig]()
- Used internally by the bridge to handle JS calls.

### Bridge
A collection of meta-programming utilities (`Builder`) to define Web IDL-style Zig bindings exported as JS classes, functions, accessors, and properties.

- **Implementation**: [src/browser/js/bridge.zig:30-119]()
- Employs templates to generate V8 wrappers and connect Zig implementations to JS calls.

---

**JS-Zig Bridge Interaction Diagram**

```mermaid
sequenceDiagram
    participant JS as "JavaScript"
    participant V8 as "v8::FunctionCallbackInfo"
    participant Bridge as "bridge.zig (Builder)"
    participant Caller as "Caller.zig"
    participant Zig as "Browser Zig Code (Window.zig, etc.)"

    JS->>V8: invoke function
    V8->>Bridge: callback wrapper
    Bridge->>Caller: init call state
    Caller->>Zig: dispatch to Zig impl
    Zig-->>Caller: return result
    Caller-->>V8: set JS return value
    V8-->>JS: function returns
```

This data flow outlines how JS calls are routed via V8 internals into the Zig implementation using the Bridge and Caller helpers.

Sources: [src/browser/js/bridge.zig:30-119](), [src/browser/js/Caller.zig](), [src/browser/webapi/Window.zig:119-121]()

---

## Agent and Browser Tools Terminology

### Agent
The LLM-driven automation and scripting agent coordinating browser actions via textual instructions and tool usage.

- **Implementation**: [src/agent/Agent.zig]()
- Drives browser interactions by serializing operations into tool calls.
- Owns credential provisioning, conversation state, LLM client lifecycle.
- Loads system prompts and synthesizes commands for interactions.

### Browser Tools
A predefined catalog of operations ("tools") the Agent uses to interact with pages.

- Examples include `goto` (navigate to URL), `click`, `fill`, `extract`, `markdown`, `tree` (semantic overview), etc.
- Tools accept JSON-schema-defined inputs and produce structured outputs.
- Tools must respect selector rules — prefer CSS selectors over backend node IDs for replayability.
- The agent enforces tool usage per the guidance in `driver_guidance` [src/browser/tools.zig:37-130]().

---

**Agent and Browser Tool Usage Diagram**

```mermaid
graph LR
    Agent["Agent (agent/Agent.zig)"] -->|calls| Tools["Browser Tools (browser/tools.zig)"]
    Tools -->|operate on| Page["Page (browser/Page.zig)"]
    Page --> Frame["Frame (browser/Frame.zig)"]
    Frame --> DOM["DOM (webapi/Element.zig, Node.zig)"]

    Agent --> LLM["LLM Provider (zenai.provider.Client)"]
    Agent --> Terminal["Terminal UI (agent/Terminal.zig)"]
```

This diagram shows the Agent using Browser Tools to affect Pages and their Frames while interacting with the LLM provider and terminal UI for input/output.

Sources: [src/agent/Agent.zig:1-157](), [src/browser/tools.zig:1-130](), [src/browser/Page.zig:49-141](), [src/agent/Terminal.zig:1-150]()

---

### MCP (Model Context Protocol)
A JSON-RPC-based protocol server enabling LLMs to interact with Lightpanda, using browser tools as commands.

- **Implementation**: [src/mcp/tools.zig]()
- Converts browser tool definitions into MCP wire-protocol operations.
- Handles tool list enumeration, calls, and responses.
- Includes additional MCP-only tools like `save` (export scripts), `session_new`, `session_list`, `session_close`.

---

## Important Abbreviations and Concepts

| Term                  | Description                                                                                             | Code Pointer                                                                 |
|-----------------------|-----------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------|
| **Arena**             | A memory allocator that allows grouping allocations with efficient collective deallocation.           | [src/browser/Page.zig:95-96](), [src/browser/Session.zig:53]()               |
| **BackendNodeId**      | Internal numeric ID representing a DOM node in the browser backend for specific operations.          | Used in tools like `nodeDetails`, see usage in [src/browser/tools.zig]()     |
| **CDP**               | Chrome DevTools Protocol - automation/debugging protocol implemented by Lightpanda.                   | Various domains, e.g. [src/cdp/domains/page.zig]()                           |
| **Context**           | V8 JavaScript execution sandbox with isolated global objects, tied to a Page or Worker.              | [src/browser/js/Context.zig:40-130]()                                        |
| **Env**               | Represents a V8 Isolate running JavaScript, manages contexts and global state.                        | [src/browser/js/Env.zig:64-140]()                                            |
| **Identity Map**       | Ensures consistent JS object references per DOM node across frames and contexts.                     | [src/browser/js/Context.zig:98-102]()                                        |
| **Isolate**           | V8's isolated execution environment instance, wrapped by `Env`.                                      | [src/browser/js/Env.zig:73]()                                                |
| **JSBridge (Builder)**| Meta-programming utilities for defining JS bindings from Zig code in a structured, declarative way.  | [src/browser/js/bridge.zig:30-119]()                                         |
| **LLM**               | Large Language Model used by the Agent; accessed via `zenai.provider.Client`.                         | [src/agent/Agent.zig:40-60]()                                                |
| **Microtask Queue**   | Queue of microtasks (like Promises) per V8 Context, isolated per Context to avoid interference.       | [src/browser/js/Context.zig:56]()                                            |
| **Page**              | A navigable browser entity owning the DOM and JS execution; container for root Frame and workers.     | [src/browser/Page.zig:49-141]()                                              |
| **Session**           | Browsing context group managing cookies, storage, history, and all Pages in that context.             | [src/browser/Session.zig:45-156]()                                           |
| **Tool**              | A programmable command interface for browser interaction exposed to agents and MCP clients.          | [src/browser/tools.zig:1-130](), [src/mcp/tools.zig:10-150]()                 |
| **Window**            | DOM `window` global object representing a browsing context; entry point for scripts and events.       | [src/browser/webapi/Window.zig:60-170]()                                     |
| **WorkerGlobalScope** | JS global environment for workers; isolates execution from Window context while allowing some access.| [src/browser/webapi/WorkerGlobalScope.zig]() [related imports in Page.zig]   |

Sources: [src/browser/Env.zig:50-140](), [src/browser/js/Context.zig:40-130](), [src/browser/Page.zig:49-141](), [src/browser/Session.zig:45-156](), [src/browser/tools.zig:1-130](), [src/mcp/tools.zig:1-150](), [src/agent/Agent.zig:1-157]()

---

# Summary

This glossary covers the foundational terms crucial to understanding Lightpanda’s architecture:

- The distinction between **App**, **Browser**, **Session**, **Page**, **Frame**, and **DOM**.
- The layered JavaScript integration: **Env** (Isolate), **Context**, **Caller**, and the **Bridge** builder for exposure.
- The AI **Agent** and its **Browser Tools** which operate by sending commands to the Page’s DOM.
- Protocol Servers like **MCP** which translate tools into JSON-RPC operations.
- Core terminology such as **Arena**, **BackendNodeId**, **Identity Map**, and **Tool** precision necessary for reliable replay and automation.

Together these definitions guide developers through the terminology as it maps directly to code entities vital for contributing and debugging the Lightpanda browser system.

---

# Appendix: Cross-Space Associations

These diagrams link natural language system terms with main code entities to bridge conceptual understanding to implementation.

### Natural Language to Code Entity: Browser Tools -> Code Structures

```mermaid
graph TD
    "Natural Language: Browser Tool" --> "BrowserTool Enum (browser/tools.zig)"
    "BrowserTool Enum" --> "Tool Definitions (tool_defs)"
    "Tool Definitions" --> "MCP Tool Conversion (mcp/tools.zig)"
    "Tool Definitions" --> "Agent Tool Usage (agent/Agent.zig)"
    "Agent Tool Usage" --> "Page Actions (browser/Page.zig)"
```

### Natural Language to Code Entity: JavaScript Environment

```mermaid
graph TD
    "JavaScript Runtime" --> "V8 Isolate (js/Env.zig)"
    "Env (Isolate)" --> "Contexts (js/Context.zig)"
    "Context" --> "Execution (js/Execution.zig)"
    "Context" --> "ScriptManager (browser/ScriptManagerBase.zig)"
    "Bridge Builders" --> "Exposed WebAPI types (browser/js/bridge.zig)"
```

---

This completes the glossary page documentation.

Sources:  
[src/agent/Agent.zig:1-157](), [src/browser/Page.zig:49-141](), [src/browser/Session.zig:45-156](), [src/browser/js/Env.zig:64-140](), [src/browser/js/Context.zig:40-130](), [src/browser/js/bridge.zig:30-119](), [src/browser/tools.zig:1-130](), [src/mcp/tools.zig:1-150](), [src/agent/Terminal.zig:1-150](), [src/browser/webapi/Window.zig:60-170]()