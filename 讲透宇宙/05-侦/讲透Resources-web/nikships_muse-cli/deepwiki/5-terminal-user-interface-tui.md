<!-- source: DeepWiki mcp.deepwiki.com · repo nikships/muse-cli · page 5 Terminal User Interface (TUI) · fetched 2026-11-16 -->

# Terminal User Interface (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/tui.png](assets/tui.png)
- [docs/TUI.md](docs/TUI.md)
- [src/muse_cli/bridge.py](src/muse_cli/bridge.py)
- [src/muse_cli/tui.py](src/muse_cli/tui.py)

</details>



The `muse-cli tui` command (along with bare invocation of `muse-cli` on interactive terminals) opens a full-screen terminal user interface built on [OpenTUI](https://github.com/anomalyco/opentui) and TypeScript, running on the Bun runtime [docs/TUI.md:1-4]. While `muse-cli chat` provides a line-by-line interface suited for screen readers, the TUI offers a rich, interactive window into the personal VM [docs/TUI.md:3-6]. 

The architecture separates concerns cleanly: the Python layer manages environment bootstrap, caching, and network gateways, while the Bun/TypeScript frontend completely owns the terminal rendering and user input loop [docs/TUI.md:8-22].

```mermaid
graph TD
    User["User Terminal"] -->|spawns| PythonLauncher["tui.py\n(find_bun / prepare / run_app)"]
    PythonLauncher -->|copies and installs| CacheDir["~/.cache/muse-cli/tui/<hash>"]
    CacheDir -->|executes| BunApp["bun src/main.tsx\n(OpenTUI + React Frontend)"]
    BunApp -->|spawns via pipes| PythonBridge["muse_cli.bridge\n(bridge.py / Gateway worker)"]
    PythonBridge -->|WebSocket / Noise-XX| Gateway["Muse Gateway Server"]

    subgraph Python Space
        PythonLauncher
        CacheDir
        PythonBridge
    end

    subgraph TypeScript Space
        BunApp
    end
```
**Sources:** `docs/TUI.md:8-18`, `src/muse_cli/tui.py:1-203`, `src/muse_cli/bridge.py:1-22`

---

## 5.1 Python Launcher and JSON-Lines Bridge

The Python launcher module (`src/muse_cli/tui.py`) detects a suitable Bun installation, computes a content hash of the TypeScript application files, caches a frozen-dependency copy under `~/.cache/muse-cli/tui/<hash>`, and launches the app subprocess [docs/TUI.md:28-37, src/muse_cli/tui.py:18-155]. It also manages demo mode execution utilizing mock backends [docs/TUI.md:43-47].

Concurrently, the JSON-lines bridge (`src/muse_cli/bridge.py`) acts as the exclusive process holding a `Gateway` connection [docs/TUI.md:21-22]. It communicates with the TypeScript frontend over standard input/output pipes using newline-delimited JSON messages, serializing asynchronous backend events and polling chat history [docs/TUI.md:49-141, src/muse_cli/bridge.py:1-163].

For details, see [Python Launcher and JSON-Lines Bridge](#5.1).

**Sources:** `docs/TUI.md:28-147`, `src/muse_cli/tui.py:1-203`, `src/muse_cli/bridge.py:1-163`

---

## 5.2 TypeScript App Architecture

The frontend codebase residing in the bundled TUI directory is driven by React and OpenTUI, initializing through `main.tsx` and `app.tsx` [docs/TUI.md:14]. It utilizes centralized stores, context providers, and typed bridge bindings (`bridge.ts`, `protocol.ts`) to manage session states, user actions, theme variables, and text formatting without directly performing network I/O [docs/TUI.md:20-22].

For details, see [TypeScript App Architecture](#5.2).

**Sources:** `docs/TUI.md:1-27`

---

## 5.3 TUI Components

The user-facing layout is divided into distinct modular components. The `Header` displays connectivity and system status, the `Sidebar` lists active chats and threads, the `Transcript` renders streaming messages and presentation widgets, and the `Composer` handles input submission and file attachments [docs/TUI.md:88-121]. Overlays, splash screens, and shared common components manage modals, loading states, and error handling.

For details, see [TUI Components](#5.3).

**Sources:** `docs/TUI.md:88-121`

---

## 5.4 TUI Build and Tests

The TypeScript project dependencies, compilation rules, and type definitions are specified in `package.json`, `bun.lock`, and `tsconfig.json`. Testing suites executed via Bun verify frontend logic, component behaviours, and mock bridge interactions [docs/TUI.md:43-46].

For details, see [TUI Build and Tests](#5.4).

**Sources:** `docs/TUI.md:43-46`

---

## Data Flow and Protocol Integration

```mermaid
graph LR
    UserAction["User Input / Composer"] -->|RPC Method Request| AppProtocol["protocol.ts / bridge.ts"]
    AppProtocol -->|JSON-Lines over Pipe| BridgeMain["muse_cli.bridge\n(bridge.py)"]
    BridgeMain -->|Gateway Client Call| GatewayAPI["muse_cli.gateway"]
    GatewayAPI -->|Events & Deltas| BridgeMain
    BridgeMain -->|JSON-Lines Event| AppProtocol
    AppProtocol -->|State Update| ReactStore["React Store / Context"]
    ReactStore -->|Re-render| UIComponents["TUI Components\n(Transcript / Sidebar)"]

    subgraph Bridge Process
        BridgeMain
        GatewayAPI
    end

    subgraph OpenTUI Process
        AppProtocol
        ReactStore
        UIComponents
    end
```
**Sources:** `docs/TUI.md:49-141`, `src/muse_cli/bridge.py:1-35`

---

