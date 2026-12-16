<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/kimi-cli · page 4 User Interface Modes · fetched 2026-11-19 -->

# User Interface Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/__init__.py](src/kimi_cli/__init__.py)
- [src/kimi_cli/soul/__init__.py](src/kimi_cli/soul/__init__.py)
- [src/kimi_cli/soul/agent.py](src/kimi_cli/soul/agent.py)
- [src/kimi_cli/ui/__init__.py](src/kimi_cli/ui/__init__.py)
- [src/kimi_cli/ui/acp/__init__.py](src/kimi_cli/ui/acp/__init__.py)
- [src/kimi_cli/ui/print/__init__.py](src/kimi_cli/ui/print/__init__.py)
- [src/kimi_cli/ui/shell/replay.py](src/kimi_cli/ui/shell/replay.py)
- [src/kimi_cli/wire/__init__.py](src/kimi_cli/wire/__init__.py)
- [tests/conftest.py](tests/conftest.py)

</details>



Purpose and Scope: This page provides a high-level overview of the user interface modes supported by `kimi-cli`, detailing how different interaction channels interface with the core execution engine (`KimiSoul`, `run_soul`) via the `Wire` communication layer [src/kimi_cli/soul/__init__.py:104-188](), [src/kimi_cli/wire/__init__.py:18-56](). Because this is a parent page, detailed technical deep dives are delegated to the respective child sections (4.1 through 4.7).

---

## Overview

`kimi-cli` decouples the agent execution core from the user interface layer. Every UI mode wraps a `Soul` protocol implementation [src/kimi_cli/soul/__init__.py:104-141](), adapts user input for transmission, and consumes `WireMessage` streams emitted by the runtime [src/kimi_cli/wire/__init__.py:18-56]().

| Mode | Entrypoint / Flag | Implementation Class / Module | Primary Use Case |
|---|---|---|---|
| **Shell** | `kimi` (default) | `Shell` (`kimi_cli.ui.shell`) | Interactive terminal REPL with `prompt-toolkit` |
| **Print** | `kimi --print` | `Print` (`kimi_cli.ui.print.__init__:Print`) [src/kimi_cli/ui/print/__init__.py:36-61]() | Non-interactive scripting, pipes, and CI/CD pipelines |
| **ACP** | `kimi acp` | `ACP` (`kimi_cli.ui.acp.__init__:ACP`) [src/kimi_cli/ui/acp/__init__.py:90-99]() | IDE integration (Zed, JetBrains) via Agent Client Protocol |
| **Wire** | `kimi --wire` | `WireServer` (stdio) | Low-level JSON-RPC IPC for external tools |
| **Web** | `kimi web` | FastAPI + React (`kimi_cli.ui.web`) | Browser-based chat UI with WebSocket streaming |

Sources: [src/kimi_cli/ui/acp/__init__.py:90-99](), [src/kimi_cli/ui/print/__init__.py:36-61](), [src/kimi_cli/soul/__init__.py:104-141](), [src/kimi_cli/wire/__init__.py:18-56]()

---

## Bridging Natural Language Space to Code Entity Space

The following diagram maps the high-level user interface concepts (Natural Language Space) directly to their corresponding Python execution loops, classes, and modules (Code Entity Space) within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N_SHELL["Interactive Terminal REPL"]
        N_PRINT["Scripted / Pipe Output"]
        N_ACP["IDE Client Integration"]
        N_WIRE["Raw IPC / External Tool"]
        N_WEB["Browser Chat Interface"]
    end

    subgraph "CodeEntitySpace"
        C_SHELL["Shell.run() in kimi_cli.ui.shell"]
        C_PRINT["Print.run() in kimi_cli.ui.print:Print"]
        C_ACP["ACP.run() in kimi_cli.ui.acp:ACP"]
        C_WIRE["run_wire_stdio() in kimi_cli.cli"]
        C_WEB["FastAPI / web worker in kimi_cli.ui.web"]
    end

    N_SHELL --> C_SHELL
    N_PRINT --> C_PRINT
    N_ACP --> C_ACP
    N_WIRE --> C_WIRE
    N_WEB --> C_WEB
```
Sources: [src/kimi_cli/ui/acp/__init__.py:90-99](), [src/kimi_cli/ui/print/__init__.py:36-61](), [src/kimi_cli/soul/__init__.py:104-141]()

---

## Wire Protocol Data Flow

All UI drivers interact with the underlying `KimiSoul` execution engine (`run_soul`) through a publish-subscribe `Wire` channel [src/kimi_cli/soul/__init__.py:179-188](), [src/kimi_cli/wire/__init__.py:18-56](). The UI publishes user input (or steering signals) and consumes streaming `WireMessage` objects [src/kimi_cli/wire/__init__.py:120-128]().

```mermaid
sequenceDiagram
    participant User as "User / External Caller"
    participant UI as "UI Driver (Shell/Print/ACP/Web)"
    participant Wire as "Wire (kimi_cli.wire:Wire)"
    participant Soul as "KimiSoul (kimi_cli.soul.kimisoul)"

    User->>UI: "Input Event (Keyboard / RPC)"
    UI->>Wire: "send(UserInput / SteerInput)"
    Wire->>Soul: "Dispatch via asyncio.Queue"
    Soul->>Soul: "_turn() / _step() execution loop"
    Soul->>Wire: "Emit ContentPart / ToolCallPart"
    Wire->>UI: "receive() via WireUISide"
    UI->>User: "Render output (Rich / JSON / HTML)"
```

Sources: [src/kimi_cli/soul/__init__.py:179-188](), [src/kimi_cli/wire/__init__.py:18-56](), [src/kimi_cli/wire/__init__.py:120-128]()

---

## Detailed UI Modes and Sub-Topics

### 4.1 Shell Mode - Interactive REPL
The default interactive interface powered by `prompt-toolkit`. It manages a main event loop in `Shell.run()`, utilizes `CustomPromptSession` for multi-line and completion support, executes slash commands, and provides a runtime toggle between Agent mode and local Shell mode [src/kimi_cli/ui/shell/replay.py:45-85]().
- For details, see [Shell Mode - Interactive REPL](#4.1).

### 4.2 Live Visualization and Feedback
The rendering subsystem responsible for translating agent telemetry into terminal views. It implements the `visualize()` function, streaming message displays, diff renderers, and interactive approval or question panels using `rich`.
- For details, see [Live Visualization and Feedback](#4.2).

### 4.3 Print Mode - Scriptable Output
Designed for non-interactive automation and shell pipelines. Managed by `Print.run()` [src/kimi_cli/ui/print/__init__.py:36-61](), it handles `InputFormat` and `OutputFormat` settings (such as `text` or `stream-json`) [src/kimi_cli/ui/print/__init__.py:58-60]() and manages background task reconciliation upon exit [src/kimi_cli/ui/print/__init__.py:118-159]().
- For details, see [Print Mode - Scriptable Output](#4.3).
- Sources: [src/kimi_cli/ui/print/__init__.py:36-61](), [src/kimi_cli/ui/print/__init__.py:118-159]()

### 4.4 ACP Mode - IDE Integration
Exposes an Agent Client Protocol server via `acp.run_agent()` [src/kimi_cli/ui/acp/__init__.py:90-99](), enabling editors like Zed and JetBrains to treat Kimi as a standardized language server agent. The legacy `kimi --acp` flag redirects to `kimi acp` [src/kimi_cli/ui/acp/__init__.py:11-15]().
- For details, see [ACP Mode - IDE Integration](#4.4).
- Sources: [src/kimi_cli/ui/acp/__init__.py:11-99]()

### 4.5 Wire Mode - IPC Protocol
Provides a low-level stdio-based IPC server (`WireServer`) that exposes raw event streams (`WireFile`, `WireMessage`) for custom tool integrations and the KLIP-12 initialize handshake [src/kimi_cli/wire/__init__.py:18-56]().
- For details, see [Wire Mode - IPC Protocol](#4.5).
- Sources: [src/kimi_cli/wire/__init__.py:18-56]()

### 4.6 Web UI Mode
A browser-based architecture built around a FastAPI backend and a React frontend. It uses WebSocket transport via `useSessionStream`, supporting robust session management, file uploads, and "Open In" capabilities.
- For details, see [Web UI Mode](#4.6).

### 4.7 Prompt Session and Input Handling
Governs input parsing, completers (`SlashCommandCompleter`, `LocalFileMentionCompleter`), clipboard paste management, and keybindings within the `CustomPromptSession` architecture.
- For details, see [Prompt Session and Input Handling](#4.7).

---

## Mode Capability Matrix

| Feature | Shell Mode | Print Mode | ACP Mode | Wire Mode | Web UI Mode |
|---|---|---|---|---|---|
| **Primary Interface** | Terminal REPL (`prompt-toolkit`) | Stdin / Arguments | JSON-RPC (stdio) | JSON-RPC (stdio) | WebSocket / HTTP |
| **Approval Flow** | Interactive Terminal Panel | Auto-approve (AFK fallback) | IDE Dialogs | External IPC Request | Web UI Dialogs |
| **Slash Commands** | Full Support | Limited / None | Supported | Supported | Supported |
| **Session Replay** | Supported [src/kimi_cli/ui/shell/replay.py:45]() | Not Supported | Not Supported | Not Supported | Supported |
| **Media Handling** | Clipboard paste / Paths | Not Supported | Supported | Supported | Upload / Drag-and-drop |

Sources: [src/kimi_cli/ui/print/__init__.py:36-100](), [src/kimi_cli/ui/shell/replay.py:45-85]()

---

