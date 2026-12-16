<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama · page 8 Desktop Application · fetched 2026-11-26 -->

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/README.md](app/README.md)
- [app/cmd/app/app.go](app/cmd/app/app.go)
- [app/cmd/app/app_test.go](app/cmd/app/app_test.go)
- [app/cmd/app/app_windows.go](app/cmd/app/app_windows.go)
- [app/dialog/dlgs_windows.go](app/dialog/dlgs_windows.go)
- [app/ui/app/index.html](app/ui/app/index.html)
- [app/ui/app/public/launch-icons/deepseek-harness.svg](app/ui/app/public/launch-icons/deepseek-harness.svg)
- [app/ui/app/src/components/Logo.tsx](app/ui/app/src/components/Logo.tsx)
- [app/ui/app/src/lib/launchCommands.ts](app/ui/app/src/lib/launchCommands.ts)
- [app/updater/updater_darwin.go](app/updater/updater_darwin.go)
- [app/updater/updater_windows.go](app/updater/updater_windows.go)
- [app/webview/webview.h](app/webview/webview.h)
- [app/wintray/eventloop.go](app/wintray/eventloop.go)
- [discover/native_probe.go](discover/native_probe.go)

</details>



The Ollama Desktop Application provides a native graphical interface for macOS and Windows users to interact with local and cloud-based Large Language Models (LLMs). It integrates a React-based chat interface with the core Ollama Go backend, providing features like message persistence, model management, automated updates, and agent app integrations.

This is a PARENT page. Below is a high-level overview of the desktop application subsystems. For comprehensive technical details, refer to the linked child pages.

---

## 1. Application Architecture

The desktop application is built as a hybrid system utilizing a Go-based backend (`app/cmd/app/app.go`) to supervise the server lifecycle, manage SQLite storage (`store.Store`), and coordinate platform integration through system trays (`wintray`) and native window bindings [app/cmd/app/app.go:35-39](), [app/cmd/app/app_windows.go:168](). 

Startup flows handle single-instance enforcement, command-line flags (such as `--fast-startup`, `-dev`, and `background`), log rotation [app/cmd/app/app.go:109](), and dynamic port binding for the internal UI server [app/cmd/app/app.go:189-206]().

**Component Bridge: Natural Language Space to Code Entity Space**
```mermaid
graph TD
    subgraph "Go Backend app/cmd/app/app.go"
        Main["main()"]
        Store["store.Store app/store"]
        UIServer["ui.Server app/ui"]
        Wv["Webview app/cmd/app"]
        Registry["tools.Registry app/tools"]
    end

    subgraph "React Frontend ui/app"
        API["api.ts"]
        Hooks["useUser.ts / useCloudStatus.ts"]
        Views["Settings.tsx / LaunchCommands.tsx"]
    end

    Main -->|Init| Store
    Main -->|Init| UIServer
    Main -->|Init| Registry
    Main -->|Launch| Wv
    Wv -->|Render| Views
    Views --> Hooks
    Hooks --> API
    API -->|HTTP/JSON| UIServer
    UIServer -->|SQL| Store
```
Sources: [app/cmd/app/app.go:35-39](), [app/cmd/app/app.go:189-206](), [app/cmd/app/app.go:207-211]()

For details on the Go backend, webview integration, system tray supervision, installer packaging, and platform-specific components, see [Desktop App Architecture](#8.1).

---

## 2. Chat UI and Store

The primary user-facing interface is a React application providing multi-turn chat interactions, streaming responses, markdown rendering, and a settings manager. Unlike the CLI, the desktop app persists conversations and settings locally using a SQLite database [app/cmd/app/app.go:207-211]().

The frontend communicates with the Go backend via generated TypeScript API clients and `TanStack Query` to synchronize state for models, chats, and user preferences.

**Data Flow: UI to Database**
```mermaid
sequenceDiagram
    participant UI as "Settings.tsx"
    participant API as "api.ts"
    participant Go as "ui.Server"
    participant Store as "store.Store"

    UI->>API: "updateSettings(newSettings)"
    API->>Go: "POST /api/v1/settings"
    Go->>Store: "SetSettings(settings)"
    Store-->>Go: "error"
    Go-->>API: "HTTP 200 OK"
    API-->>UI: "Invalidate Query"
```
Sources: [app/cmd/app/app.go:207-211]()

For details on the React routes, onboarding flow, message persistence, and streaming markdown renderer, see [Chat UI and Store](#8.2).

---

## 3. Desktop Web Tools and Browser

To support agentic workflows, the desktop app incorporates built-in web tools managed via the `tools.Registry` package [app/cmd/app/app.go:29](). These tools include web search, web fetch, and browser automation capabilities.

The application enforces strict URL validation policies and cloud configuration settings to govern how models access external resources and interact with local environments.

For details on web search, fetch execution, browser automation, and URL policy enforcement, see [Desktop Web Tools and Browser](#8.3).

---

## 4. Desktop Proxy and Agent App Bindings

The desktop application includes integration layers designed to bridge external desktop clients (such as Claude Desktop and Codex Desktop) with local Ollama runtimes [app/ui/app/src/lib/launchCommands.ts:7-38](). 

The internal proxy layer normalizes incoming traffic, handles model mapping, applies autoreview rules, and manages error translations before forwarding requests to the inference backend.

**Agent Binding and Proxy Flow: Natural Language Space to Code Entity Space**
```mermaid
graph TD
    subgraph "External Clients"
        Claude["ClaudeDesktop app/ui/app/src/lib/launchCommands.ts"]
        Codex["CodexDesktop app/ui/app/src/lib/launchCommands.ts"]
    end

    subgraph "Desktop Proxy Layer"
        Proxy["internal/proxy"]
        Normalizer["RequestNormalizer"]
        Mapper["ModelMapper"]
    end

    subgraph "Ollama Runtime"
        Server["ollama serve"]
    end

    Claude -->|HTTP API| Proxy
    Codex -->|HTTP API| Proxy
    Proxy --> Normalizer
    Normalizer --> Mapper
    Mapper -->|Normalized Request| Server
```
Sources: [app/ui/app/src/lib/launchCommands.ts:7-38]()

For details on traffic normalization, model mapping, error translation, and settings UI controls, see [Desktop Proxy and Agent App Bindings](#8.4).

---

## 5. Automated Updates

The application includes an automated update subsystem (`app/updater`) responsible for checking, downloading, and applying application updates [app/cmd/app/app.go:31](). On both macOS and Windows, update notifications are surfaced through the system tray menu (`wintray`), allowing users to trigger graceful shutdowns and execute binary replacements (`updater.DoUpgrade`) [app/cmd/app/app_windows.go:136-145](), [app/cmd/app/app_windows.go:157-163]().

Sources: [app/cmd/app/app.go:31](), [app/cmd/app/app_windows.go:136-145](), [app/cmd/app/app_windows.go:157-163]()

---

