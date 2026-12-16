<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · extra page MCP Tools · fetched 2026-11-19 -->

# MCP Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/Agent.zig](src/agent/Agent.zig)
- [src/agent/SlashCommand.zig](src/agent/SlashCommand.zig)
- [src/agent/Spinner.zig](src/agent/Spinner.zig)
- [src/agent/Terminal.zig](src/agent/Terminal.zig)
- [src/agent/settings.zig](src/agent/settings.zig)
- [src/browser/tools.zig](src/browser/tools.zig)
- [src/mcp/Server.zig](src/mcp/Server.zig)
- [src/mcp/protocol.zig](src/mcp/protocol.zig)
- [src/mcp/resources.zig](src/mcp/resources.zig)
- [src/mcp/router.zig](src/mcp/router.zig)
- [src/mcp/tools.zig](src/mcp/tools.zig)
- [src/script/Recorder.zig](src/script/Recorder.zig)
- [src/script/Runtime.zig](src/script/Runtime.zig)
- [src/script/Schema.zig](src/script/Schema.zig)
- [src/script/command.zig](src/script/command.zig)

</details>



## Purpose and Scope

This document covers the Model Context Protocol (MCP) tool implementations within Lightpanda's browser. These tools expose browser functionalities—navigation, extraction, interaction, evaluation, and session management—via the MCP server, enabling AI models and external clients to automate browsing, read page content, interact with page elements, and manage browsing sessions. 

MCP tools act as a bridge between the MCP protocol calls and the underlying browser tool API (`lp.tools`), translating JSON-RPC parameters into browser actions and returning structured results.

For protocol fundamentals and server integration, see [MCP Architecture (5.2.1)]. For page content resource handling, see [MCP Resources (5.2.3)].

---

## Tool Registry and Dispatch Architecture

The MCP toolset is built as a static compile-time array `browser_tool_list` converting each `browser_tools.Tool` enum variant and its metadata (`tool_defs`) into MCP `protocol.Tool` definitions, annotated with usage hints like idempotency and read-only nature.

Additional MCP-only tools related to session control and saving scripted sessions are also declared and concatenated with the browser tool list.

The MCP server dispatches tool calls by matching the incoming tool name to a `ToolAction` enum, then invoking specific handler functions that implement the desired logic.

### Tool Definition to Code Mapping

```mermaid
graph TB
    subgraph "Natural Language Tool Space"
        T_goto["goto / navigate"]
        T_markdown["markdown (page content)"]
        T_semantic["semantic_tree"]
        T_click["click (interaction)"]
        T_evaluate["evaluate / eval (JS execution)"]
        T_session["session management (session_new, session_list, session_close)"]
        T_save["save (generate agent scripts)"]
    end

    subgraph "Code Entity Space (src/mcp/tools.zig)"
        tool_list["browser_tool_list: [_]protocol.Tool"]
        extra_tools["extra_tools: [_]protocol.Tool (MCP only)"]
        all_tools["all_tools = browser_tool_list ++ extra_tools"]
        handleList["handleList(server, arena, req)"]
        handleCall["handleCall(server, arena, req)"]

        subgraph "Dispatch Logic"
            ToolActionEnum["ToolAction (enum)"]
            dispatch["switch ToolAction -> handler functions"]
        end

        subgraph "Tool Handlers"
            hGoto["handleGoto()"]
            hMarkdown["handleMarkdown()"]
            hSemantic["handleSemanticTree()"]
            hClick["handleClick()"]
            hEval["handleEvaluate()"]
            hSave["handleSave()"]
            hSessionNew["handleSessionNew()"]
            hSessionList["handleSessionList()"]
            hSessionClose["handleSessionClose()"]
        end
    end

    T_goto --> tool_list
    T_markdown --> tool_list
    T_semantic --> tool_list
    T_click --> tool_list
    T_evaluate --> tool_list
    T_session --> extra_tools
    T_save --> extra_tools

    tool_list --> all_tools
    extra_tools --> all_tools

    all_tools --> handleList
    all_tools --> handleCall

    handleCall --> ToolActionEnum
    ToolActionEnum --> dispatch

    dispatch --> hGoto
    dispatch --> hMarkdown
    dispatch --> hSemantic
    dispatch --> hClick
    dispatch --> hEval
    dispatch --> hSave
    dispatch --> hSessionNew
    dispatch --> hSessionList
    dispatch --> hSessionClose
```

Sources: [src/mcp/tools.zig:1-147](); [src/mcp/tools.zig:95-128]()

---

## Tool Catalog

The MCP tools can be categorized by their functional roles:

### Navigation

#### `goto`

- **Purpose**: Navigate to a given URL, load the page in a fresh browser page (tab).
- **Inputs**:
  - `url`: string (required)
  - `timeout`: optional navigation timeout in milliseconds
  - `waitUntil`: navigation finish strategy (`load`, `domcontentloaded`, `networkidle`, or `done`)
- **Behavior**:
  - Creates a new page context isolated from previous pages
  - Navigates and waits for event according to `waitUntil`
  - Returns page state including `url`, `httpStatus`, and `title`

The helper function `performGoto` centralizes this logic and is reused by other tools accepting an optional URL to base their action on.

Sources: [src/mcp/tools.zig:258-273](); [src/mcp/tools.zig:442-485]()

---

### Content Extraction

#### `markdown`

- Extracts the page or node subtree as GitHub-flavored Markdown format.
- Uses `lp.markdown.dump()` to serialize DOM node content preserving readability.
- Accepts optional `selector`, `backendNodeId`, or `url` to scope extraction.

#### `links`

- Enumerates all anchor `<a href="...">` tags resolving links on the page.
- Uses a selector query `"a[href]"` and resolves each link to an absolute URL.

#### `structuredData`

- Extracts JSON-LD, Open Graph, meta tags, and other linked structured data.
- Uses `lp.structured_data.collectStructuredData` for metadata harvesting.

Sources: [src/mcp/tools.zig:60-107](); [src/cdp/domains/lp.zig:160-181]()

---

### AI Reasoning Aid

#### `semantic_tree`

- Provides a semantic tree for the LLM: a simplified JSON representation emphasizing roles, names, interactivity, and accessibility properties.
- Traverses the DOM pruning non-visible or non-content nodes.
- Uses accessibility (AXNode) and interactive classification logic to enrich node data.
- Supports scoped extraction via parameters like `backendNodeId` or `maxDepth`.

#### `nodeDetails`

- Returns detailed attributes for a given `backendNodeId`, including DOM properties, role, accessible name, interaction flags (clickable, focusable), and form states (checked, value).
- Used for focused inspection of single nodes matching finder queries.

Sources: [src/mcp/tools.zig:80-107](); [src/SemanticTree.zig:44-63]()

---

### Interaction

Tools to simulate user actions on page elements identified typically by `backendNodeId` or CSS selector.

| Tool         | Implementation Function         | Effect Description                                      |
|--------------|--------------------------------|---------------------------------------------------------|
| `click`      | `lp.actions.click(node, page)` | Dispatches a trusted mouse click event on the node      |
| `fill`       | `lp.actions.fill(node, page)`  | Focuses element, sets form value, triggers input/change events |
| `scroll`     | `lp.actions.scroll(node, page)`| Scrolls element or window by specified offsets           |
| `press`      | simulates keyboard key press on element                     |
| `waitForSelector`, `waitForState`, `waitForScript` | Waits for DOM conditions or script state before continuing |

Sources: [src/mcp/tools.zig:124-154](); [src/browser/actions.zig:30-57](); [src/cdp/domains/lp.zig:200-218]()

---

### JavaScript Execution

#### `evaluate`

- Runs arbitrary JavaScript code within the page's V8 context.
- Uses scoped local handles and `js.TryCatch` to safely capture runtime exceptions.
- Transforms results or errors into textual JSON responses for the MCP client.
- Serves as an escape hatch for complex or custom page manipulations beyond predefined tools.

Sources: [src/mcp/tools.zig:213-244]()

---

### Session Management (MCP-only)

Special MCP tools not available to the Lightpanda agent scripting system but exposed to MCP clients managing browser contexts.

- `session_new`: Create a new isolated browser session with its own page, cookies, and memory.
- `session_list`: Lists active browser sessions by ID and current URL.
- `session_close`: Closes specified browser sessions (except the default which always exists).
- `save`: Persists the current session as a reusable JavaScript agent script.

Sources: [src/mcp/tools.zig:95-125]()

---

## Data Flow: Tool Calling and Browser Interaction

This diagram illustrates the flow from an incoming MCP tool call into the browser action.

```mermaid
sequenceDiagram
    participant MCP as MCP Server (src/mcp/tools.zig)
    participant Router as MCP Router (src/mcp/router.zig)
    participant Session as lp.ToolSession
    participant Browser as Browser Tools (lp.tools)
    participant JSRuntime as V8 JS Runtime

    MCP->>Router: Receive 'tools/call' JSON-RPC request
    Router->>MCP: Dispatch to handleCall
    MCP->>BrowserTool: Map tool name to ToolAction and invoke handler
    BrowserTool->>Session: Enter isolate and prepare page context
    alt Navigation
        BrowserTool->>Session: Create new Page and navigate (performGoto)
    else Extraction / Interaction / Eval
        BrowserTool->>Session: Query nodes or execute JS in context
    end
    BrowserTool->>JSRuntime: Run JavaScript, DOM queries, event dispatches
    JSRuntime-->>BrowserTool: Return results or errors
    BrowserTool-->>MCP: Format MCP response (page state, markdown, boolean)
    MCP-->>Client: Send JSON-RPC result message
```

Sources: [src/mcp/tools.zig:138-150](); [src/mcp/router.zig:82-107](); [src/browser/actions.zig:30-57]()

---

## Semantic Tree Generation Logic

The semantic tree tool constructs a navigable JSON tree representing page content relevant to LLM understanding.

Key points:

- Skips non-visible, script, and style nodes.
- Uses `interactive.classifyInteractivity` to mark nodes as clickable, focusable, or input controls.
- Computes accessible roles and names based on ARIA and AXNode logic.
- Includes form field values and checked states when applicable.
- Uses parameters like `maxDepth` to limit traversal for efficiency.

```mermaid
graph TD
    subgraph "SemanticTree.walk(Node node)"
        A1["if node is hidden or metadata (script/style)"] -->|skip| A2["Return null"]
        A3["Determine interactivity (clickable / selectable)"]
        A4["Get ARIA role and accessible name"]
        A5["Extract form states (value, checked) if applicable"]
        A6["Recursively walk children if under maxDepth"]
        A7["Construct NodeData with collected info"]
        A2 --> A3
        A3 --> A4
        A4 --> A5
        A5 --> A6
        A6 --> A7
    end
```

Sources: [src/SemanticTree.zig:113-187](); [src/browser/interactive.zig:142-196]()

---

## Navigation Helper: performGoto

`performGoto` is a central helper used by tools that optionally accept a `url` to navigate before performing their main operation. It ensures the creation of a new isolated page in the session, navigates to the URL, and waits for a specified event or timeout.

Steps:

- Remove old or existing pages from the session.
- Create a fresh page context.
- Start navigation with `page.navigate(url, waitStrategy)`.
- Await navigation completion or timeout.
- Return the loaded `page` and navigation outcome.

```mermaid
sequenceDiagram
    participant ToolHandler
    participant performGoto
    participant ToolSession
    participant Page

    ToolHandler->>performGoto: call with url and params
    performGoto->>ToolSession: remove any existing page
    performGoto->>ToolSession: create new page (fresh context)
    ToolSession-->>Page: return new page ptr
    performGoto->>Page: navigate(url, waitUntil)
    Page-->>performGoto: navigation promises started
    performGoto->>ToolSession: wait for load or timeout
    ToolSession-->>performGoto: signal navigation done or timed out
    performGoto-->>ToolHandler: return page and load status
```

Sources: [src/mcp/tools.zig:258-273](); [src/mcp/tools.zig:442-485]()

---

# Summary

The MCP tool layer is a robust and modular integration defining a suite of browser-centric tools exposed over the MCP protocol for AI-driven and programmatic web automation. Its design efficiently transforms JSON-RPC requests into browser API calls, manages page and session lifecycles, and returns rich structured results suitable for reasoning by large language models.

The key classes and functions in this subsystem reside in:

- `src/mcp/tools.zig`: Tool registry, MCP wire-tool definitions, dispatch and handler implementations.
- `src/mcp/Server.zig`: MCP session server driving tool calls.
- `src/mcp/router.zig`: JSON-RPC router delivering incoming tool requests to handlers.
- `src/browser/tools.zig`: Underlying browser tools API invoked by MCP handlers.
- `src/SemanticTree.zig`: Semantic tree construction used by `semantic_tree` tool.
- `src/browser/actions.zig`: Interaction primitives (`click`, `fill`, `scroll`) used by MCP interaction tools.
- `src/script/Runtime.zig`: JS execution environment supporting `evaluate` tool.

This layer enables Lightpanda to serve as a powerful interface for LLMs and clients to traverse, interact with, and extract structured information from web pages programmatically.

---

## Sources

- [src/mcp/tools.zig:1-147]()
- [src/mcp/tools.zig:95-125]()
- [src/mcp/tools.zig:124-154]()
- [src/mcp/tools.zig:195-244]()
- [src/mcp/tools.zig:258-285]()
- [src/mcp/tools.zig:430-485]()
- [src/mcp/router.zig:1-160]()
- [src/mcp/Server.zig:1-186]()
- [src/browser/tools.zig:1-127]()
- [src/browser/actions.zig:30-60]()
- [src/cdp/domains/lp.zig:160-220]()
- [src/SemanticTree.zig:113-187]()
- [src/script/Runtime.zig:20-204]()

---

