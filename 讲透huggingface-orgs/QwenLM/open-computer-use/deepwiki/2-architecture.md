<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/open-computer-use · page 2 Architecture · fetched 2026-11-18 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift](apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift)
- [apps/OpenComputerUse/Sources/OpenComputerUse/OpenComputerUseMain.swift](apps/OpenComputerUse/Sources/OpenComputerUse/OpenComputerUseMain.swift)
- [apps/OpenComputerUseWindows/main_test.go](apps/OpenComputerUseWindows/main_test.go)
- [apps/OpenComputerUseWindows/runtime.ps1](apps/OpenComputerUseWindows/runtime.ps1)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [package.json](package.json)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseCLI.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseCLI.swift)
- [packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift](packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift)

</details>



Open Computer Use is organized into a three-layered architecture designed to bridge high-level Model Context Protocol (MCP) requests with low-level OS automation APIs. The system supports macOS, Windows, and Linux, with the macOS implementation serving as the reference architecture.

### System Overview Diagram

This diagram illustrates the flow from a Natural Language Agent through the MCP transport to the specific code entities that handle tool execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["AI Agent (e.g., Claude/Codex)"]
    end

    subgraph "Code Entity Space: MCP & CLI Layer"
        MCP["StdioMCPServer [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:20-149]()"]
        CLI["OpenComputerUseCLI [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseCLI.swift:60-99]()"]
        Dispatcher["ComputerUseToolDispatcher [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift:3-116]()"]
    end

    subgraph "Code Entity Space: Tool Service Layer"
        CUService["ComputerUseService [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift]()"]
        VisualCursor["SoftwareCursorOverlay [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift]()"]
    end

    Agent -- "JSON-RPC over Stdio" --> MCP
    Agent -- "Shell Command" --> CLI
    MCP --> Dispatcher
    CLI --> Dispatcher
    Dispatcher --> CUService
    CUService --> VisualCursor
```
**Sources:** [docs/ARCHITECTURE.md:47-61](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:20-149](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift:3-116]()

---

### 1. App Mode Layer
On macOS, the system operates in an "App Mode" to satisfy Apple's Transparency, Consent, and Control (TCC) requirements. 

*   **LSUIElement Agent:** The `Open Computer Use.app` runs as an agent-style application (`LSUIElement`), meaning it has no Dock icon but can present UI for permission onboarding [docs/ARCHITECTURE.md:40-45]().
*   **App Agent Proxy:** When a user runs `open-computer-use` from a terminal, the CLI (running as a child of the terminal) forwards the request to the `.app` bundle via a Unix domain socket [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:34-52](). This ensures that automation actions (Accessibility/Screen Recording) are performed under the security context of the signed app bundle rather than the terminal.

For details, see [macOS App Agent Proxy](#2.2).

**Sources:** [docs/ARCHITECTURE.md:40-45](), [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:34-52]()

---

### 2. MCP Layer
The MCP layer handles the communication protocol between the AI agent and the toolset.

*   **StdioMCPServer:** Implements JSON-RPC 2.0 over standard input/output [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:20-37]().
*   **Tool Dispatching:** The `ComputerUseToolDispatcher` maps MCP method calls like `tools/call` to internal service methods [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift:10-65]().
*   **Sequence Execution:** The CLI supports running multiple tools in a single process via `call --calls`, allowing follow-up actions to reuse `element_index` values from a previous `get_app_state` call [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseCLI.swift:172-190]().

For details, see [MCP Server and CLI](#2.1).

**Sources:** [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:20-37](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift:10-65](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseCLI.swift:172-190]()

---

### 3. Tool Service Layer
This is the core engine where abstract tool definitions are translated into platform-specific OS calls.

*   **ComputerUseService:** The central coordinator for all 9 tools (click, scroll, type_text, etc.) [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift:10-65]().
*   **Platform Runtimes:**
    *   **macOS:** Uses `OpenComputerUseKit` (Swift) leveraging Accessibility (AX) and ScreenCaptureKit [docs/ARCHITECTURE.md:17-24]().
    *   **Windows:** Uses a Go binary that embeds a PowerShell UI Automation bridge (`runtime.ps1`) [apps/OpenComputerUseWindows/runtime.ps1:1-45]().
    *   **Linux:** Uses a Go binary that embeds a Python AT-SPI2 bridge [docs/ARCHITECTURE.md:15-16]().

For details, see [ComputerUseService](#2.3), [Accessibility Snapshot and Tree Rendering](#2.4), and [Screenshot Capture and Image Pipeline](#2.5).

### Tool Execution Logic (Code Mapping)

This diagram maps the high-level tool names to the internal functions within `ComputerUseToolDispatcher`.

```mermaid
graph LR
    subgraph "Tool Surface"
        T1["list_apps"]
        T2["get_app_state"]
        T3["click"]
        T4["type_text"]
    end

    subgraph "ComputerUseToolDispatcher [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift]"
        D1["callTool(name: 'list_apps') [12-13]()"]
        D2["callTool(name: 'get_app_state') [14-15]()"]
        D3["callTool(name: 'click') [16-24]()"]
        D4["callTool(name: 'type_text') [46-50]()"]
    end

    subgraph "ComputerUseService"
        S1["service.listApps()"]
        S2["service.getAppState()"]
        S3["service.click()"]
        S4["service.typeText()"]
    end

    T1 --> D1 --> S1
    T2 --> D2 --> S2
    T3 --> D3 --> S3
    T4 --> D4 --> S4
```
**Sources:** [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift:10-65]()

---

### Platform Runtime Matrix

| Feature | macOS (Swift) | Windows (Go/PS1) | Linux (Go/Python) |
| :--- | :--- | :--- | :--- |
| **Primary Engine** | `OpenComputerUseKit` | `runtime.ps1` | `runtime.py` |
| **UI Inspection** | Accessibility API | UI Automation (UIA) | AT-SPI2 |
| **Input Method** | `CGEvent` / `PostMessage` | Win32 `PostMessage` | Python Bridge |
| **Permissions** | TCC (Screen/AX) | N/A (User Session) | DBus Session Bus |

**Sources:** [docs/ARCHITECTURE.md:3-35](), [apps/OpenComputerUseWindows/runtime.ps1:8-45](), [apps/OpenComputerUseWindows/main_test.go:77-90]()

---

