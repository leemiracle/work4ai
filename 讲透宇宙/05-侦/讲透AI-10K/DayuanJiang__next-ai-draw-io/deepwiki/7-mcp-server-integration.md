<!-- source: DeepWiki mcp.deepwiki.com · repo DayuanJiang/next-ai-draw-io · page 7 MCP Server Integration · fetched 2026-11-19 -->

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mcp-server/README.md](packages/mcp-server/README.md)
- [packages/mcp-server/package.json](packages/mcp-server/package.json)
- [packages/mcp-server/src/history.ts](packages/mcp-server/src/history.ts)
- [packages/mcp-server/src/http-server.ts](packages/mcp-server/src/http-server.ts)
- [packages/mcp-server/src/index.ts](packages/mcp-server/src/index.ts)
- [packages/mcp-server/src/load-diagram.ts](packages/mcp-server/src/load-diagram.ts)
- [packages/mcp-server/tests/load-diagram.test.ts](packages/mcp-server/tests/load-diagram.test.ts)
- [packages/mcp-server/tests/server-wiring.test.ts](packages/mcp-server/tests/server-wiring.test.ts)
- [packages/mcp-server/tsconfig.json](packages/mcp-server/tsconfig.json)

</details>



The MCP (Model Context Protocol) Server Integration enables external AI agents like Claude Desktop, Cursor, and VS Code extensions to programmatically generate and edit draw.io diagrams. This component provides a separate interface to the diagram generation system, allowing AI assistants to create diagrams through standardized tool calls while displaying real-time previews in the user's browser.

For information about the main web application's chat interface and AI integration, see [Backend: Chat API & AI Integration](#4). For diagram rendering and manipulation within the web app, see [Diagram Management System](#6).

---

## System Architecture

The MCP server operates as a standalone Node.js process, separate from the main Next.js application. It implements a dual-transport architecture: `stdio` for MCP protocol communication with AI agents, and `HTTP` for browser-based diagram preview. The server includes a DOM polyfill using `linkedom` to perform XML operations in a Node.js environment.

For details, see [MCP Server Architecture](#7.1).

### Component Overview

**MCP Server Component Architecture with Code Entities**

```mermaid
graph TB
    subgraph "AI_Clients[AI Clients]"
        Claude["Claude Desktop<br/>(stdio MCP client)"]
        Cursor["Cursor IDE<br/>(stdio MCP client)"]
        VSCode["VS Code<br/>(MCP extension)"]
        ClaudeCLI["Claude Code CLI"]
    end
    
    subgraph "MCP_Process[MCP Server Process - packages/mcp-server/src/index.ts]"
        McpServer["McpServer<br/>@modelcontextprotocol/sdk/server/mcp.js"]
        Transport["StdioServerTransport<br/>@modelcontextprotocol/sdk/server/stdio.js"]
        Tools["Tool Registry:<br/>server.registerTool()"]
        StartSession["start_session<br/>startHttpServer + open"]
        CreateDiagram["create_new_diagram<br/>validateAndFixXml + setState"]
        EditDiagram["edit_diagram<br/>applyDiagramOperations"]
        GetDiagram["get_diagram<br/>requestSync + waitForSync"]
        ExportDiagram["export_diagram<br/>fs.writeFile"]
        CurrentSession["currentSession: {<br/>  id: string<br/>  xml: string<br/>  version: number<br/>  lastSeenXml: string<br/>}"]
        DOMPolyfill["DOMParser (linkedom)<br/>XMLSerializerPolyfill"]
    end
    
    subgraph "HTTP_Server[Embedded HTTP Server - packages/mcp-server/src/http-server.ts]"
        HTTPServer["http.createServer<br/>handleRequest()"]
        StateStore["stateStore:<br/>Map<string, SessionState>"]
        HistoryMgr["historyStore:<br/>addHistory() getHistory()"]
        StateAPI["setState() getState()<br/>requestSync() waitForSync()"]
        Routes["Routes:<br/>/ → getHtmlPage()<br/>/api/state → GET/POST<br/>/api/history → GET<br/>/api/restore → POST"]
    end
    
    subgraph "Browser_Client[Browser Client - HTML + JavaScript]"
        HTML["getHtmlPage(sessionId)<br/>draw.io iframe embed"]
        Polling["setInterval(poll, 2000)<br/>fetch('/api/state')"]
        PostMsg["iframe.postMessage()<br/>{action: load/export}"]
        SaveHandler["window.addEventListener('message')<br/>autosave/export events"]
    end
    
    subgraph "Shared_Utils[Shared Utilities]"
        XMLValidation["validateAndFixXml()<br/>packages/mcp-server/src/xml-validation.ts"]
        DiagramOps["applyDiagramOperations()<br/>packages/mcp-server/src/diagram-operations.ts"]
        Pages["pages.ts helper surface<br/>normalizeToMxfile() projectPage()"]
    end
    
    Claude -->|stdio| Transport
    Cursor -->|stdio| Transport
    VSCode -->|stdio| Transport
    ClaudeCLI -->|stdio| Transport
    
    Transport --> McpServer
    McpServer --> Tools
    Tools --> StartSession
    Tools --> CreateDiagram
    Tools --> EditDiagram
    Tools --> GetDiagram
    Tools --> ExportDiagram
    
    StartSession --> CurrentSession
    CreateDiagram --> CurrentSession
    EditDiagram --> CurrentSession
    GetDiagram --> CurrentSession
    
    CreateDiagram --> XMLValidation
    EditDiagram --> XMLValidation
    EditDiagram --> DiagramOps
    
    CurrentSession --> StateAPI
    StateAPI --> StateStore
    StateAPI --> HistoryMgr
    
    StateStore --> HTTPServer
    HistoryMgr --> HTTPServer
    HTTPServer --> Routes
    
    Routes --> HTML
    HTML --> Polling
    HTML --> PostMsg
    HTML --> SaveHandler
    Polling --> Routes
    SaveHandler --> Routes
```

**Sources:** [packages/mcp-server/src/index.ts:1-89](), [packages/mcp-server/src/http-server.ts:100-126](), [packages/mcp-server/src/pages.ts:1-69](), [packages/mcp-server/README.md:124-140]()

### Key Design Principles

| Aspect | Design Choice | Rationale |
|--------|--------------|-----------|
| **Transport** | Dual (stdio + HTTP) | `stdio` for MCP protocol, `HTTP` for browser UI |
| **Multi-page Support** | `<mxfile>` Canonical Shape | In-memory state is always an `<mxfile>` containing one or more `<diagram>` pages [packages/mcp-server/src/index.ts:10-19]() |
| **Browser Sync** | Polling (2s interval) | Simple, reliable, no WebSocket dependencies [packages/mcp-server/src/http-server.ts:243-307]() |
| **Port Selection** | Auto-increment (6002-6020) | Handles port conflicts automatically [packages/mcp-server/src/http-server.ts:104-105]() |
| **Polyfills** | `linkedom` | Provides `DOMParser` for XML manipulation in Node [packages/mcp-server/src/index.ts:21-37]() |

**Sources:** [packages/mcp-server/src/index.ts:21-37](), [packages/mcp-server/src/http-server.ts:104-105](), [packages/mcp-server/src/http-server.ts:183-205]()

---

## MCP Tool Implementations

The server exposes specialized tools through the MCP protocol. Every multi-page-aware tool reuses a consistent `pageSelectorSchema` (including `page_id`, `page_name`, and `page_index`) so the LLM learns a consistent interface [packages/mcp-server/src/index.ts:94-117](). The server also includes a `diagram-workflow` prompt to guide AI agents on how to use these tools effectively [packages/mcp-server/src/index.ts:161-187](). For details, see [MCP Tool Implementations](#7.2).

### Tool Catalog

| Tool | Input Schema | Purpose |
|------|--------------|---------|
| `start_session` | None | Initialize session and open browser preview [packages/mcp-server/src/index.ts:212-234]() |
| `create_new_diagram` | `xml: string` | Create/replace entire diagram. REPLACES all pages [packages/mcp-server/src/index.ts:236-267]() |
| `load_diagram` | `file_path: string` | Load a `.drawio` file from disk into the session (handles compressed files) [packages/mcp-server/src/index.ts:269-307]() |
| `edit_diagram` | `operations`, `page_*` | Modify specific cells on a target page [packages/mcp-server/src/index.ts:309-429]() |
| `get_diagram` | `page_*` | Fetch current state from browser (triggers sync) [packages/mcp-server/src/index.ts:431-470]() |
| `export_diagram` | `path`, `format`, `page_*` | Save diagram to a `.drawio`, `.png`, or `.svg` file [packages/mcp-server/src/index.ts:472-547]() |
| `list_pages` | None | Discover existing pages (id, name, index) [packages/mcp-server/src/index.ts:549-574]() |
| `add_page` | `name`, `xml`, `id` | Append a new tab without touching existing ones [packages/mcp-server/src/index.ts:576-616]() |
| `rename_page` | `new_name`, `page_*` | Rename a page [packages/mcp-server/src/index.ts:618-650]() |
| `delete_page` | `page_*` | Delete a page (refuses to delete the last one) [packages/mcp-server/src/index.ts:652-687]() |

**Sources:** [packages/mcp-server/src/index.ts:94-187](), [packages/mcp-server/src/pages.ts:1-69](), [packages/mcp-server/tests/server-wiring.test.ts:31-41]()

---

## Browser-Server Communication

The browser client uses polling-based communication to maintain synchronization with the HTTP server. The server can request an export or sync, which the browser handles via `postMessage` to the draw.io iframe. The `stateStore` in `http-server.ts` manages the current XML, version, and pending sync/export requests for each session [packages/mcp-server/src/http-server.ts:100-101](). History snapshots are managed by `history.ts` [packages/mcp-server/src/history.ts:9-10](). For details, see [Browser-Server Communication](#7.3).

### Polling Architecture with Code Entity Flow

**Browser-Server State Synchronization via Polling**

```mermaid
sequenceDiagram
    participant Browser as Browser Client<br/>(JavaScript in HTML)
    participant PollFn as poll() function<br/>setInterval(2000ms)
    participant HTTP as handleRequest()<br/>packages/mcp-server/src/http-server.ts
    participant Store as stateStore.get()<br/>Map<sessionId, SessionState>
    participant HistoryStore as historyStore<br/>packages/mcp-server/src/history.ts
    participant Iframe as draw.io iframe<br/>embed.diagrams.net

    Note over PollFn: Polls every 2 seconds
    
    loop Every 2s
        PollFn->>HTTP: fetch('/api/state?sessionId=...')
        HTTP->>Store: getState(sessionId)
        Store-->>HTTP: SessionState {xml, version, syncRequested, exportFormat, exportXml}
        HTTP-->>PollFn: JSON response
        
        alt state.version > currentVersion
            PollFn->>PollFn: currentVersion = state.version
            PollFn->>Iframe: iframe.contentWindow.postMessage(<br/>{action: 'load', xml, autosave: 1})
            Note over PollFn: Triggers SVG capture
            PollFn->>Iframe: postMessage({action: 'export', format: 'svg'})
            Iframe-->>Browser: message event: {event: 'export', data: svgData}
            Browser->>HTTP: fetch('/api/history-svg', POST)<br/>{sessionId, svg}
            HTTP->>HistoryStore: updateLastHistorySvg(sessionId, svg)
        end
        
        alt state.syncRequested !== undefined
            PollFn->>PollFn: pendingSyncExport = true
            PollFn->>Iframe: postMessage({action: 'export', format: 'xml'})
            Iframe-->>Browser: message event: {event: 'export', data: xmlData}
            Browser->>HTTP: fetch('/api/state', POST)<br/>{sessionId, xml, svg}
            HTTP->>Store: setState(sessionId, xml, svg)<br/>clears syncRequested
        end

        alt state.exportFormat !== undefined
            PollFn->>Iframe: postMessage({action: 'load', xml: state.exportXml || state.xml})
            PollFn->>Iframe: postMessage({action: 'export', format: state.exportFormat})
            Iframe-->>Browser: message event: {event: 'export', data: exportData}
            Browser->>HTTP: fetch('/api/export-result', POST)<br/>{sessionId, exportData}
            HTTP->>Store: setState(sessionId, xml, svg, exportData)<br/>clears exportFormat
        end
    end
    
    Note over Browser,Iframe: User makes manual edits
    
    Iframe->>Browser: message event: {event: 'autosave', xml}
    Browser->>Browser: pendingSvgExport = xml
    Browser->>Iframe: postMessage({action: 'export', format: 'svg'})
    Iframe-->>Browser: message event: {event: 'export', data: svgData}
    Browser->>HTTP: fetch('/api/state', POST)<br/>{sessionId, xml, svg}
    HTTP->>Store: setState(sessionId, xml, svg)
```

**Sources:** [packages/mcp-server/src/http-server.ts:139-161](), [packages/mcp-server/src/http-server.ts:53-126](), [packages/mcp-server/src/history.ts:53-62]()

---

## External Client Setup

The MCP server is designed to integrate seamlessly with various AI clients. It is distributed as the `@next-ai-drawio/mcp-server` package and can be run directly via `npx` [packages/mcp-server/package.json:7-8](). The server automatically tries ports from 6002 to 6020 to avoid conflicts [packages/mcp-server/src/http-server.ts:188-196](). For details, see [External Client Setup](#7.4).

### Supported Clients

- **Claude Desktop**: Integration via `claude_desktop_config.json` [packages/mcp-server/README.md:22-35]().
- **Cursor**: Integration via Cursor's MCP configuration [packages/mcp-server/README.md:52-65]().
- **VS Code**: Integration via extensions like Cline or VS Code's own MCP settings [packages/mcp-server/README.md:37-83]().
- **Claude Code CLI**: Direct addition via `claude mcp add` [packages/mcp-server/README.md:85-89]().

**Quick Start Configuration:**
```json
{
  "mcpServers": {
    "drawio": {
      "command": "npx",
      "args": ["@next-ai-drawio/mcp-server@latest"]
    }
  }
}
```

**Sources:** [packages/mcp-server/README.md:9-96](), [packages/mcp-server/package.json:1-9](), [packages/mcp-server/src/http-server.ts:188-196]()

---

