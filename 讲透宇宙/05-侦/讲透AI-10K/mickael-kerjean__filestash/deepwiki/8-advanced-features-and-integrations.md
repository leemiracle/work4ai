<!-- source: DeepWiki mcp.deepwiki.com · repo mickael-kerjean/filestash · page 8 Advanced Features and Integrations · fetched 2026-11-19 -->

# Advanced Features and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/main.go](cmd/main.go)
- [server/pkg/sdk/auth.go](server/pkg/sdk/auth.go)
- [server/pkg/sdk/files.go](server/pkg/sdk/files.go)
- [server/pkg/sdk/index.go](server/pkg/sdk/index.go)
- [server/pkg/sdk/token.go](server/pkg/sdk/token.go)
- [server/pkg/sdk/utils.go](server/pkg/sdk/utils.go)
- [server/plugin/plg_handler_mcp/README.md](server/plugin/plg_handler_mcp/README.md)
- [server/plugin/plg_handler_mcp/config/config.go](server/plugin/plg_handler_mcp/config/config.go)
- [server/plugin/plg_handler_mcp/handler.go](server/plugin/plg_handler_mcp/handler.go)
- [server/plugin/plg_handler_mcp/handler_auth.go](server/plugin/plg_handler_mcp/handler_auth.go)
- [server/plugin/plg_handler_mcp/handler_state.go](server/plugin/plg_handler_mcp/handler_state.go)
- [server/plugin/plg_handler_mcp/impl/completion.go](server/plugin/plg_handler_mcp/impl/completion.go)
- [server/plugin/plg_handler_mcp/impl/prompts.go](server/plugin/plg_handler_mcp/impl/prompts.go)
- [server/plugin/plg_handler_mcp/impl/prompts_fs.go](server/plugin/plg_handler_mcp/impl/prompts_fs.go)
- [server/plugin/plg_handler_mcp/index.go](server/plugin/plg_handler_mcp/index.go)
- [server/plugin/plg_handler_mcp/utils/cors.go](server/plugin/plg_handler_mcp/utils/cors.go)

</details>





Filestash provides advanced capabilities that extend its utility beyond a standard file manager. These include an AI-ready gateway using the Model Context Protocol (MCP), a Go-based SDK for programmatic storage manipulation, embeddable web components for third-party integrations, and a modular sidebar widget system.

### AI and Developer Integration Map

The following diagram illustrates how advanced features bridge the gap between high-level user requirements and the underlying code entities.

**AI and SDK Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AI Agent (ChatGPT/Claude)"]
        B["Custom Go Application"]
    end

    subgraph "Code Entity Space"
        direction TB
        C["plg_handler_mcp"]
        D["sdk.Filestash (Go Client)"]
        E["IBackend Interface"]
        F["sseHandler"]
        G["JSON-RPC Dispatcher"]
    end

    A -- "Model Context Protocol" --> C
    C -- "sseHandler" --> F
    F -- "messageHandler" --> G
    G -- "ExecResourceRead / tool.Run" --> E

    B -- "NewClient()" --> D
    D -- "request()" --> E
```
Sources: [server/plugin/plg_handler_mcp/handler.go:21-36](), [server/plugin/plg_handler_mcp/index.go:23-43]()

---

## MCP AI Gateway

The Model Context Protocol (MCP) plugin (`plg_handler_mcp`) acts as a standardized interface for AI agents to interact with any storage backend configured in Filestash [server/plugin/plg_handler_mcp/README.md:1-1](). It exposes storage as a set of tools, resources, and prompts that agents like ChatGPT or Claude can consume.

- **Authentication**: Implements a full OAuth2-compatible flow including authorization endpoints [server/plugin/plg_handler_mcp/handler_auth.go:27-55](), token exchange [server/plugin/plg_handler_mcp/handler_auth.go:88-107](), and dynamic client registration [server/plugin/plg_handler_mcp/handler_auth.go:109-136]().
- **Protocol**: Implements the JSON-RPC 2.0 protocol over Server-Sent Events (SSE) [server/plugin/plg_handler_mcp/handler.go:38-68](). It maintains stateful sessions via `userSession` structs [server/plugin/plg_handler_mcp/handler_state.go:10-15]().
- **Capabilities**:
    - **Tools**: Operations like `ls`, `cat`, and `save` are registered and exposed to the agent [server/plugin/plg_handler_mcp/handler.go:156-160]().
    - **Resources**: Direct access to file contents and metadata through `resources/read` [server/plugin/plg_handler_mcp/handler.go:107-134]().
    - **Prompts**: Pre-defined templates (e.g., `ls`, `cat`, `pwd`, `cd`, `save`) to guide AI interactions with the filesystem [server/plugin/plg_handler_mcp/impl/prompts_fs.go:10-148]().

For details, see [MCP AI Gateway](#8.1).

Sources: [server/plugin/plg_handler_mcp/handler.go:85-180](), [server/plugin/plg_handler_mcp/index.go:23-43](), [server/plugin/plg_handler_mcp/handler_auth.go:19-25](), [server/plugin/plg_handler_mcp/handler_state.go:10-15]()

---

## Embeddable Components and SDK

Filestash offers multiple ways to integrate its functionality into external applications, ranging from frontend UI components to backend Go libraries.

### Web Components
Filestash provides custom HTML elements that allow developers to embed specific file viewers into any webpage using iFrames and Shadow DOM. These components use a `loader_wasm.js` to initialize the runtime environment and a `bundler_init.js` to resolve dependencies.

- `filestash-table`: Embeds a spreadsheet/table viewer.
- `filestash-image`: Embeds an image viewer.
- `filestash-map`: Embeds a map viewer.

### Go SDK
The `sdk` package provides a programmatic way to interact with Filestash instances. The `sdk.Filestash` struct [server/pkg/sdk/index.go:11-19]() represents a client connection. A new client can be initialized using `sdk.NewClient()` [server/pkg/sdk/index.go:21-33](). Authentication is handled by `sdk.Authenticate()` [server/pkg/sdk/auth.go:13-46]() or by generating a token with `sdk.NewToken()` [server/pkg/sdk/token.go:13-49](). The SDK supports file operations such as `Ls` [server/pkg/sdk/files.go:15-39](), `Stat` [server/pkg/sdk/files.go:41-66](), `Cat` [server/pkg/sdk/files.go:69-72](), `Rm` [server/pkg/sdk/files.go:74-80](), `Mkdir` [server/pkg/sdk/files.go:82-88](), `Mv` [server/pkg/sdk/files.go:90-96](), and `Save` [server/pkg/sdk/files.go:98-104](). Requests are processed through a pipeline that includes tracing via `tracer.Inject` [server/pkg/sdk/utils.go:28]() and error mapping [server/pkg/sdk/utils.go:36-43](). The `cmd/main.go` file serves as the CLI entrypoint for the Filestash application [cmd/main.go:22-24]().

For details, see [Embeddable Components and SDK](#8.2).

Sources: [server/pkg/sdk/index.go:11-19](), [server/pkg/sdk/index.go:21-33](), [server/pkg/sdk/auth.go:13-46](), [server/pkg/sdk/token.go:13-49](), [server/pkg/sdk/files.go:15-39](), [server/pkg/sdk/files.go:41-66](), [server/pkg/sdk/files.go:69-72](), [server/pkg/sdk/files.go:74-80](), [server/pkg/sdk/files.go:82-88](), [server/pkg/sdk/files.go:90-96](), [server/pkg/sdk/files.go:98-104](), [server/pkg/sdk/utils.go:28](), [server/pkg/sdk/utils.go:36-43](), [cmd/main.go:22-24]()

---

## Sidebar Widgets

The sidebar widget system allows for contextual information and interactive tools to be displayed alongside the file browser. These widgets are implemented as plugins that hook into the frontend UI.

**Widget Interaction Flow**
```mermaid
graph LR
    subgraph "Frontend UI"
        UI["Sidebar Container"]
        W1["plg_widget_chat"]
        W2["plg_widget_description"]
        W3["plg_widget_terminal"]
    end

    subgraph "Backend Hooks"
        H1["Hooks.Register.HttpEndpoint"]
        H2["IBackend.Middleware"]
    end

    UI --> W1
    UI --> W2
    UI --> W3
    W1 -- "API Requests" --> H1
    W3 -- "WebSocket" --> H2
```
Sources: [server/plugin/plg_handler_mcp/index.go:23-26]()

- **Productivity**: Widgets for "Favourites" and "Recent Files" provide quick navigation.
- **Collaboration**: The "Chat" and "Description" widgets allow for file-centric metadata and communication.
- **Security**: The PGP encryption widget handles client-side cryptographic operations.
- **Advanced**: The terminal console widget provides a command-line interface directly in the browser for supported backends (like SFTP/SSH).
- **Specialized Editors**: Features like `orgmode.js` extend the editor's capability with Emacs-style organization tools, including folding and checkbox toggling.

For details, see [Sidebar Widgets](#8.3).

Sources: [server/plugin/plg_handler_mcp/index.go:23-43]()

---

## Server Starters, Network and Security

Filestash uses server starter plugins to abstract the underlying network listener logic. This allows the application to support diverse networking environments including standard HTTP/S, HTTP/2, and even Tor hidden services. The `Hooks.Get.Starter()` function [cmd/main.go:32]() retrieves the active starter plugin, which then handles the server's lifecycle with signal handling [cmd/main.go:47]().

For details, see [Server Starters, Network and Security](#8.4).

Sources: [cmd/main.go:32](), [cmd/main.go:47]()

---

