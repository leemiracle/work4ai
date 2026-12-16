# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/REPO_COLLAB_GUIDE.md](docs/REPO_COLLAB_GUIDE.md)
- [docs/histories/2026-04/20260422-1459-clarify-english-reply-rule.md](docs/histories/2026-04/20260422-1459-clarify-english-reply-rule.md)
- [docs/histories/2026-04/20260422-1601-require-pull-latest-before-push.md](docs/histories/2026-04/20260422-1601-require-pull-latest-before-push.md)
- [packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift](packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift)

</details>



Open Computer Use is an open-source framework and **Model Context Protocol (MCP)** server designed to enable AI agents to control desktop environments across **macOS, Linux, and Windows**. It provides a standardized interface for GUI automation by leveraging native accessibility APIs to perceive screen content and simulate user input.

The project is a cross-platform evolution of early computer-use implementations, adding robust CLI diagnostics, multi-platform runtimes (Swift, Go, Python, PowerShell), and a sophisticated visual cursor system for observability.

## Key Capabilities

*   **Cross-Platform Support**: Unified 9-tool interface across macOS (Swift), Linux (Go/Python), and Windows (Go/PowerShell) [README.md:82-84]().
*   **MCP Server**: Native support for the Model Context Protocol over `stdio`, allowing seamless integration with MCP clients like Claude Desktop or Qwen Code [README.md:28-39]().
*   **Accessibility-First Perception**: Generates semantic UI trees (snapshots) using platform-native accessibility frameworks rather than relying solely on raw pixel coordinates [docs/ARCHITECTURE.md:65-66]().
*   **CLI Tooling**: A comprehensive `open-computer-use` command-line interface for diagnostics (`doctor`), manual tool execution (`call`), and state inspection (`snapshot`) [README.md:41-57]().
*   **Visual Feedback**: A software-driven cursor overlay that mimics natural human movement, providing visual transparency for agent actions [docs/ARCHITECTURE.md:70-71]().

Sources: [README.md:1-91](), [docs/ARCHITECTURE.md:1-73]()

---

## System Architecture

The system is organized into three primary layers that bridge high-level natural language intent to low-level OS calls.

### 1. The Interface Layer (MCP & CLI)
This layer handles communication with the outside world. It parses incoming JSON-RPC requests via the `StdioMCPServer` or CLI arguments via `OpenComputerUseCLI` and routes them to the dispatcher [docs/ARCHITECTURE.md:47-60]().

### 2. The Orchestration Layer (Tool Dispatcher)
The `ComputerUseToolDispatcher` acts as the central router. It validates input schemas for the 9 standard tools and coordinates with the `ComputerUseService` to execute actions and capture state [docs/ARCHITECTURE.md:61-63]().

### 3. The Runtime Layer (Platform Services)
Platform-specific implementations (macOS Swift, Linux Go, Windows Go) handle the heavy lifting of interacting with OS APIs like `Accessibility`, `ScreenCaptureKit`, or `UI Automation` [docs/ARCHITECTURE.md:3-35]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level concepts map to specific entities within the codebase.

**Logic Flow: From Intent to Action**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Intent["'Click the Submit button'"]
    end

    subgraph "Interface Layer (Code)"
        CLI["OpenComputerUseCLI [packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift:7-152]()"]
        MCP["StdioMCPServer [docs/ARCHITECTURE.md:47-59]()"]
    end

    subgraph "Orchestration Layer (Code)"
        Dispatcher["ComputerUseToolDispatcher [docs/ARCHITECTURE.md:61-63]()"]
        Service["ComputerUseService [docs/ARCHITECTURE.md:63-73]()"]
    end

    subgraph "Platform Runtime (Code)"
        AX["Accessibility API / AXWindow [docs/ARCHITECTURE.md:65-66]()"]
        Cursor["SoftwareCursorOverlay [docs/ARCHITECTURE.md:70-73]()"]
    end

    Intent --> CLI
    Intent --> MCP
    CLI --> Dispatcher
    MCP --> Dispatcher
    Dispatcher --> Service
    Service --> AX
    Service --> Cursor
```
Sources: [docs/ARCHITECTURE.md:47-73](), [packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift:7-152]()

---

## Subsystem Relationships

The following diagram details the interaction between the CLI, the macOS App Agent Proxy (required for permissions), and the core tool logic.

**Component Interaction: macOS Proxy Model**
```mermaid
graph LR
    subgraph "User Process (Terminal/Node)"
        UserCLI["open-computer-use call [README.md:43-57]()"]
    end

    subgraph "App Agent (Background Process)"
        Proxy["Unix Domain Socket Proxy [docs/ARCHITECTURE.md:42-42]()"]
        Kit["OpenComputerUseKit [docs/ARCHITECTURE.md:17-24]()"]
        Onboarding["PermissionOnboardingApp [docs/ARCHITECTURE.md:38-46]()"]
    end

    subgraph "Operating System"
        TCC["TCC Permissions (Accessibility/Screen) [README.md:22-26]()"]
        Capture["SCScreenshotManager [README.md:67-67]()"]
    end

    UserCLI -- "Socket Request" --> Proxy
    Proxy -- "Verify Permissions" --> TCC
    TCC -- "Prompt if Missing" --> Onboarding
    Proxy --> Kit
    Kit -- "Capture Pixels" --> Capture
```
Sources: [README.md:22-67](), [docs/ARCHITECTURE.md:38-46]()

---

## Child Pages

For detailed technical information, refer to the following sections:

### [Getting Started](#1.1)
Covers the installation of the `@qwen-code/open-computer-use` package, initial permission setup for macOS, and using the `doctor` command to verify your environment.
*   **Key Files**: `README.md`, `apps/OpenComputerUse`.

### [Tool Reference](#1.2)
Detailed documentation for the 9 standard Computer Use tools: `list_apps`, `get_app_state`, `click`, `drag`, `scroll`, `type_text`, `press_key`, `set_value`, and `perform_secondary_action`. Includes JSON schemas and behavior for the `element_index` state.
*   **Key Files**: `packages/OpenComputerUseKit`, `docs/ARCHITECTURE.md`.

---
**Next Page**: [Getting Started](#1.1)

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift](apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift)
- [docs/histories/2026-04/20260420-1806-remove-python-from-installers.md](docs/histories/2026-04/20260420-1806-remove-python-from-installers.md)
- [docs/histories/2026-04/20260420-1834-remove-rsync-from-plugin-installer.md](docs/histories/2026-04/20260420-1834-remove-rsync-from-plugin-installer.md)
- [docs/histories/2026-04/20260422-1816-add-gemini-opencode-mcp-installers.md](docs/histories/2026-04/20260422-1816-add-gemini-opencode-mcp-installers.md)
- [docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md](docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md)
- [docs/histories/2026-05/20260516-1117-open-computer-use-skill.md](docs/histories/2026-05/20260516-1117-open-computer-use-skill.md)
- [docs/histories/2026-05/20260520-1641-fix-permission-onboarding-stale-panel.md](docs/histories/2026-05/20260520-1641-fix-permission-onboarding-stale-panel.md)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift)
- [scripts/install-claude-mcp.sh](scripts/install-claude-mcp.sh)
- [scripts/install-config-helper.mjs](scripts/install-config-helper.mjs)
- [scripts/install-gemini-mcp.sh](scripts/install-gemini-mcp.sh)
- [scripts/install-opencode-mcp.sh](scripts/install-opencode-mcp.sh)
- [scripts/npm/build-packages.mjs](scripts/npm/build-packages.mjs)
- [scripts/package-skill.sh](scripts/package-skill.sh)
- [skills/open-computer-use/agents/openai.yaml](skills/open-computer-use/agents/openai.yaml)
- [skills/open-computer-use/references/installation.md](skills/open-computer-use/references/installation.md)
- [skills/open-computer-use/references/troubleshooting.md](skills/open-computer-use/references/troubleshooting.md)
- [skills/open-computer-use/references/usage.md](skills/open-computer-use/references/usage.md)

</details>



This page provides technical instructions for installing, configuring, and verifying the Open Computer Use environment. It covers the multi-platform installation process via npm, the macOS-specific permission onboarding flow, and the integration of the Model Context Protocol (MCP) server into various agent clients.

## Installation

Open Computer Use is distributed as a scoped npm package `@qwen-code/open-computer-use` and a global alias `open-computer-use`. The package bundles native runtimes for macOS (Swift), Linux (Go/Python), and Windows (Go/PowerShell) [scripts/npm/build-packages.mjs:27-68]().

### Prerequisites
*   **Node.js**: Version 24 or higher is recommended for the CLI and packaging scripts [scripts/npm/build-packages.mjs:213-216]().
*   **OS-Specifics**:
    *   **macOS**: 12.0+ (requires ScreenCaptureKit and Accessibility APIs).
    *   **Linux**: Requires a logged-in graphical session with AT-SPI2 enabled [skills/open-computer-use/references/usage.md:86-88]().
    *   **Windows**: Requires a logged-in desktop session for UI Automation access [skills/open-computer-use/references/usage.md:81-84]().

### Global Installation
Install the CLI globally using npm:

```bash
npm install -g open-computer-use
```
[skills/open-computer-use/references/installation.md:10-11]()

## First-Run Setup & macOS Permissions

On macOS, the system requires explicit user approval for **Accessibility** (to inspect and control UI elements) and **Screen Recording** (to capture screenshots for the vision model) [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:6-16]().

### The `doctor` Workflow
The `doctor` command is the primary entry point for environment verification. It executes the `PermissionDiagnostics` check and launches the `PermissionOnboardingApp` if permissions are missing [scripts/npm/build-packages.mjs:238-238]().

1.  **Run Diagnostics**:
    ```bash
    open-computer-use doctor
    ```
2.  **Onboarding UI**: If `PermissionDiagnostics.current().allGranted` is false, a native macOS accessory app launches [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift:10-13]().
3.  **TCC Granting**: The UI guides the user to System Settings. The `PermissionSupport.requestAccessibilityPrompt()` function is called to trigger the system trust dialog [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift:105-106]().

### Permission State Logic
The system uses a hybrid approach to verify permissions, combining TCC (Transparency, Consent, and Control) database checks with runtime preflights.

| Component | Logic | File Reference |
| :--- | :--- | :--- |
| **Accessibility** | `AXIsProcessTrusted()` | [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:73-73]() |
| **Screen Capture** | `CGPreflightScreenCaptureAccess()` | [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:74-74]() |
| **Persisted Store** | `TCCAuthorizationStore.current` | [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:72-72]() |

#### Data Flow: Permission Verification
The following diagram illustrates how `PermissionDiagnostics` aggregates signals to determine the system state.

```mermaid
graph TD
    subgraph "Code Entity Space"
        PD["PermissionDiagnostics.current()"]
        TCC["TCCAuthorizationStore"]
        AX["AXIsProcessTrusted()"]
        CG["CGPreflightScreenCaptureAccess()"]
        POA["PermissionOnboardingApp"]
    end

    subgraph "System Space"
        TCC_DB[("macOS TCC.db")]
        OS_AX["Accessibility API"]
        OS_SC["ScreenCaptureKit"]
    end

    PD --> TCC
    PD --> AX
    PD --> CG
    
    TCC -.-> TCC_DB
    AX -.-> OS_AX
    CG -.-> OS_SC

    PD -- "allGranted == false" --> POA
    POA -- "PermissionSupport.openSystemSettings" --> TCC_DB
```
Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:67-108](), [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift:10-38]()

## MCP Client Configuration

The `open-computer-use` CLI includes automated installers for popular MCP-compatible agents. These installers modify the respective JSON/TOML configuration files to add the `mcp` command as a stdio server [scripts/install-config-helper.mjs:78-209]().

### Automated Installers
*   **Claude Desktop**: `open-computer-use install-claude-mcp`
*   **Gemini CLI**: `open-computer-use install-gemini-mcp`
*   **OpenCode**: `open-computer-use install-opencode-mcp`

### Manual Configuration
For other clients, add the following entry to your `mcpServers` configuration:

```json
{
  "mcpServers": {
    "open-computer-use": {
      "command": "open-computer-use",
      "args": ["mcp"]
    }
  }
}
```
[skills/open-computer-use/references/installation.md:53-62]()

## Verification Steps

After installation and permission granting, verify the toolchain using the following sequence:

1.  **Check CLI version**:
    ```bash
    open-computer-use --version
    ```
2.  **List active applications**:
    ```bash
    open-computer-use call list_apps
    ```
    *This verifies that the runtime can communicate with the OS accessibility bus.* [skills/open-computer-use/references/installation.md:17-17]()
3.  **Capture a snapshot**:
    ```bash
    open-computer-use call get_app_state --args '{"app":"Finder"}'
    ```
    *This verifies both Accessibility (for the tree) and Screen Recording (for the image) permissions.* [skills/open-computer-use/references/installation.md:92-92]()

### Troubleshooting Common Issues
*   **Stale Permissions**: If the UI shows "Allow" after granting in System Settings, the app may require a restart. The `PermissionOnboardingApp` provides a `Restart` button that calls `relaunchCurrentAppBundle()` [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift:138-148]().
*   **Empty Snapshots**: Ensure the target app is not minimized and is on the active workspace. Minimized windows are often elided by the `SnapshotBuilder` [skills/open-computer-use/references/troubleshooting.md:28-38]().

#### Logic Flow: CLI to Native Runtime
The CLI acts as a launcher that selects the appropriate binary based on the current platform and architecture.

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User Command"]
    end

    subgraph "Code Entity Space (scripts/npm/build-packages.mjs)"
        Launcher["renderLauncher()"]
        PT["platformLaunchTable"]
        Target["runtimeTargets"]
    end

    subgraph "Platform Runtimes"
        Mac["Open Computer Use.app"]
        Lin["open-computer-use (Linux)"]
        Win["open-computer-use.exe (Windows)"]
    end

    User --> Launcher
    Launcher --> PT
    PT --> Target
    Target -- "darwin-arm64/x64" --> Mac
    Target -- "linux-arm64/x64" --> Lin
    Target -- "win32-arm64/x64" --> Win
```
Sources: [scripts/npm/build-packages.mjs:27-68](), [scripts/npm/build-packages.mjs:213-256]()

---

# Page: Tool Reference

# Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/OpenComputerUse/Sources/OpenComputerUse/OpenComputerUseMain.swift](apps/OpenComputerUse/Sources/OpenComputerUse/OpenComputerUseMain.swift)
- [apps/OpenComputerUseLinux/main.go](apps/OpenComputerUseLinux/main.go)
- [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift](apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift)
- [apps/OpenComputerUseWindows/main.go](apps/OpenComputerUseWindows/main.go)
- [docs/exec-plans/active/20260422-remaining-tool-official-alignment.md](docs/exec-plans/active/20260422-remaining-tool-official-alignment.md)
- [docs/exec-plans/templates/execution-plan.md](docs/exec-plans/templates/execution-plan.md)
- [docs/histories/2026-04/20260422-1113-align-remaining-tool-defaults.md](docs/histories/2026-04/20260422-1113-align-remaining-tool-defaults.md)
- [docs/histories/2026-05/20260507-1905-require-ax-window-for-snapshot.md](docs/histories/2026-05/20260507-1905-require-ax-window-for-snapshot.md)
- [docs/releases/feature-release-notes.md](docs/releases/feature-release-notes.md)
- [package.json](package.json)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Errors.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Errors.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/FixtureBridge.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/FixtureBridge.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/KeyMapping.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/KeyMapping.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseCLI.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseCLI.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ToolDefinitions.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ToolDefinitions.swift)

</details>



The Open Computer Use system exposes a suite of 9 tools designed to enable LLMs to interact with desktop operating systems (macOS, Linux, and Windows) via the Model Context Protocol (MCP) or Command Line Interface (CLI) [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ToolDefinitions.swift:32-145](). These tools provide a standardized interface for GUI automation, abstracting platform-specific Accessibility APIs into a unified semantic model.

## Core Interaction Model: Element Indexing

The system utilizes an **element_index targeting model**. Before performing actions, an agent calls `get_app_state` to receive an accessibility tree where interactive elements are assigned stable integer indices [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:15-16](). 

### Data Flow: Natural Language to Code Entity
The following diagram illustrates how a user's natural language request is transformed through the tool definitions into executable logic within the `ComputerUseService`.

**Tool Invocation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User: 'Click the login button'"]
    end

    subgraph "MCP / CLI Layer"
        MCP["StdioMCPServer"]
        Dispatcher["ComputerUseToolDispatcher"]
        Definitions["ToolDefinitions.all"]
    end

    subgraph "Code Entity Space (Service Layer)"
        Service["ComputerUseService"]
        Click["click(app:element_index:x:y:...)"]
        Type["typeText(app:text:)"]
        State["getAppState(app:)"]
    end

    User --> MCP
    MCP --> Dispatcher
    Dispatcher --> Definitions
    Dispatcher -- "Routes to" --> Service
    Service --> Click
    Service --> Type
    Service --> State
```
Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:83-90](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift:1-50](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ToolDefinitions.swift:32-145]()

---

## Tool Reference

### 1. list_apps
Lists running and recently used applications.
*   **Input Schema:** Empty object `{}`.
*   **Behavior:** Returns a list of apps used within the last 14 days, including usage frequency [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ToolDefinitions.swift:79-82]().
*   **Implementation:** Queries the system for active processes and LaunchServices history.

### 2. get_app_state
Captures the current state of a target application's key window.
*   **Input Schema:** `{"app": "String"}` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ToolDefinitions.swift:71-76]().
*   **Output:** Returns a textual accessibility tree (with indices) and a base64-encoded PNG screenshot [apps/OpenComputerUseLinux/main.go:120-132]().
*   **Error Handling:** If no window is visible or the window is minimized, it returns the official error string: `Apple event error -10005: cgWindowNotFound` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Errors.swift:3-4](), [docs/histories/2026-05/20260507-1905-require-ax-window-for-snapshot.md:43-44]().

### 3. click
Performs a mouse click on an element or coordinate.
*   **Input Schema:** 
    *   `app`: App name/bundle ID (Required).
    *   `element_index`: Index from `get_app_state`.
    *   `x`, `y`: Pixel coordinates from screenshot.
    *   `click_count`: Default 1.
    *   `mouse_button`: `left`, `right`, or `middle`.
*   **Fallback Logic:** Semantic `AXAction` (macOS) -> PID-targeted mouse event -> Global pointer fallback (if enabled) [docs/releases/feature-release-notes.md:33-33]().

### 4. type_text
Types literal text into the active element or target app.
*   **Input Schema:** `{"app": "String", "text": "String"}` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ToolDefinitions.swift:140-145]().
*   **Implementation:** On macOS, utilizes grapheme cluster batching for Unicode stability and `AXValue` injection for Electron apps [docs/releases/feature-release-notes.md:8-8]().

### 5. press_key
Sends a key or key-combination (e.g., "Return", "super+c").
*   **Input Schema:** `{"app": "String", "key": "String"}` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ToolDefinitions.swift:101-107]().
*   **Syntax:** Supports `xdotool` syntax and common aliases like `BackSpace`, `Page_Up`, and `F1-F12` [docs/releases/feature-release-notes.md:35-35]().

### 6. scroll
Scrolls a specific element in a given direction.
*   **Input Schema:** `{"app": "String", "direction": "up|down|left|right", "element_index": "String", "pages": "Number"}` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ToolDefinitions.swift:113-121]().

### 7. drag
Drags from one coordinate to another.
*   **Input Schema:** `{"app": "String", "from_x": "Number", "from_y": "Number", "to_x": "Number", "to_y": "Number"}` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ToolDefinitions.swift:56-65]().

### 8. set_value
Directly sets the value of a settable accessibility element (e.g., a text field).
*   **Behavior:** Checks `kAXValueAttribute` settability before writing. If not settable, it returns a clear error rather than falling back to keyboard simulation [docs/releases/feature-release-notes.md:37-37]().

### 9. perform_secondary_action
Invokes non-default accessibility actions (e.g., "AXShowMenu").
*   **Input Schema:** `{"app": "String", "element_index": "String", "action": "String"}` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ToolDefinitions.swift:88-95]().

---

## Technical Architecture: Tool Execution

The `StdioMCPServer` receives JSON-RPC calls and routes them through the `ComputerUseToolDispatcher`. On macOS, if the CLI is invoked from a terminal, it proxies the call to a running `Open Computer Use.app` agent via a Unix domain socket to ensure the process has the necessary TCC (Accessibility/Screen Recording) permissions [apps/OpenComputerUse/Sources/OpenComputerUse/OpenComputerUseMain.swift:36-38](), [docs/releases/feature-release-notes.md:21-21]().

**Execution Flow Diagram**
```mermaid
sequenceDiagram
    participant C as MCP Client (e.g. Claude)
    participant S as StdioMCPServer
    participant D as ComputerUseToolDispatcher
    participant SVC as ComputerUseService
    participant R as Platform Runtime (Swift/Go)

    C->>S: tools/call (name="click", args={...})
    S->>D: dispatch("click", args)
    D->>SVC: click(app, element_index, x, y)
    SVC->>R: Resolve element_index to AXUIElement
    R->>R: Perform AXAction or Mouse Event
    R-->>SVC: Success/Failure
    SVC-->>D: ToolCallResult
    D-->>S: JSON-RPC Result
    S-->>C: { "result": { "content": [...], "isError": false } }
```
Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:83-90](), [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift:52-73](), [apps/OpenComputerUse/Sources/OpenComputerUse/OpenComputerUseMain.swift:41-50]()

### Coordinate Systems
Tools using `x` and `y` (click, drag) operate in **Screenshot Pixel Coordinates**. The `ComputerUseService` is responsible for transforming these into **Window Points** or **Screen Coordinates** based on the target application's DPI and scale factor [docs/releases/feature-release-notes.md:31-31]().

Sources:
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ToolDefinitions.swift:1-145]()
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:1-150]()
- [apps/OpenComputerUse/Sources/OpenComputerUse/OpenComputerUseMain.swift:1-98]()
- [docs/releases/feature-release-notes.md:1-50]()

---

# Page: Architecture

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

# Page: MCP Server and CLI

# MCP Server and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/OpenComputerUse/Sources/OpenComputerUse/MCPAppRuntime.swift](apps/OpenComputerUse/Sources/OpenComputerUse/MCPAppRuntime.swift)
- [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift](apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift)
- [apps/OpenComputerUse/Sources/OpenComputerUse/OpenComputerUseMain.swift](apps/OpenComputerUse/Sources/OpenComputerUse/OpenComputerUseMain.swift)
- [apps/OpenComputerUseWindows/main_test.go](apps/OpenComputerUseWindows/main_test.go)
- [apps/OpenComputerUseWindows/runtime.ps1](apps/OpenComputerUseWindows/runtime.ps1)
- [docs/exec-plans/completed/20260417-visual-cursor-overlay.md](docs/exec-plans/completed/20260417-visual-cursor-overlay.md)
- [docs/histories/2026-04/20260417-1901-visual-cursor-overlay.md](docs/histories/2026-04/20260417-1901-visual-cursor-overlay.md)
- [package.json](package.json)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseCLI.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseCLI.swift)

</details>



This page provides a deep dive into the communication and execution layers of Open Computer Use. It covers the **Model Context Protocol (MCP)** implementation for tool-use by LLMs, the **Command Line Interface (CLI)** for direct human interaction and scripting, and the specialized **MCPAppRuntime** that bridges these interfaces with the system's graphical event loop.

## System Architecture Overview

The system operates across three primary boundaries: the user's natural language intent, the JSON-RPC communication layer, and the native platform execution.

### Data Flow Diagram

The following diagram illustrates how a request flows from an MCP Client through the server and dispatcher to the underlying platform services.

**Figure 1: Request Flow and Routing**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User/LLM"]
    end

    subgraph "MCP & CLI Layer (Code Entity Space)"
        Client["MCP Client (Claude/OpenCode)"]
        CLI["OpenComputerUseCLI [OpenComputerUseCLI.swift]"]
        Server["StdioMCPServer [MCPServer.swift]"]
        Dispatcher["ComputerUseToolDispatcher [ComputerUseToolDispatcher.swift]"]
    end

    subgraph "Execution Layer"
        Service["ComputerUseService"]
        Runtime["MCPAppRuntime [MCPAppRuntime.swift]"]
    end

    User -->|Prompt| Client
    Client -->|JSON-RPC 2.0| Server
    User -->|Command| CLI
    
    Server -->|callTool| Dispatcher
    CLI -->|runOpenComputerUseCall| Dispatcher
    
    Dispatcher -->|Invoke| Service
    Service -.->|UI Feedback| Runtime
```
**Sources:** [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:20-25](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift:3-10](), [apps/OpenComputerUse/Sources/OpenComputerUse/OpenComputerUseMain.swift:34-50]()

---

## StdioMCPServer (JSON-RPC 2.0)

The `StdioMCPServer` implements the Model Context Protocol over standard input/output (`stdio`). It handles the serialization and deserialization of JSON-RPC 2.0 messages and routes tool calls to the dispatcher.

### Key Implementation Details
- **Protocol Version:** The server identifies as `2025-03-26` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:54]().
- **Tool Discovery:** Responds to `tools/list` by mapping internal `ToolDefinitions` to the MCP schema [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:76-82]().
- **Instruction Injection:** Provides a specialized `computerUseServerInstructions` string during initialization to guide LLM behavior regarding tool selection and safety [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:3-18]().
- **Error Handling:** Maps internal `ComputerUseError` types to JSON-RPC error codes (e.g., `-32601` for Method not found) or returns a `ToolCallResult` with `isError: true` for tool-specific failures [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:91-119]().

**Sources:** [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:20-149]()

---

## OpenComputerUseCLI Command Parser

The CLI provides a robust interface for executing single tools or complex sequences. It is defined in `OpenComputerUseCLI.swift` and used by the `OpenComputerUseMain` entry point.

### Command Structure
The `parseOpenComputerUseCLI` function maps string arguments to the `OpenComputerUseCLICommand` enum [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseCLI.swift:60-99]().

| Command | Role |
| :--- | :--- |
| `mcp` | Starts the JSON-RPC server. |
| `doctor` | Runs permission diagnostics and launches onboarding if needed. |
| `call` | Executes a specific tool or a JSON sequence of tools. |
| `snapshot` | Dumps the accessibility tree for a specific application. |
| `turn-ended` | Notifies the runtime to reset visual state (e.g., hide software cursor). |

### Sequence Execution Model
The `call` command supports a sequence mode (`--calls` or `--calls-file`) which allows for atomic multi-step operations [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseCLI.swift:172-185]().

1. **Inter-call Delay:** Defaults to 1 second (`openComputerUseDefaultInterCallDelay`) to allow UI animations to settle [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseCLI.swift:21]().
2. **Error Propagation:** The sequence execution stops immediately after the first tool result where `isError` is true [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseCLI.swift:188]().
3. **State Persistence:** Running sequences in a single process allows follow-up actions to reuse cached element indices from `get_app_state`.

**Sources:** [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseCLI.swift:1-190](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift:151-194]()

---

## ComputerUseToolDispatcher Routing

The `ComputerUseToolDispatcher` acts as the central router between the transport layers (MCP/CLI) and the core `ComputerUseService`.

### Tool Mapping logic
It extracts arguments from the generic `[String: Any]` dictionary provided by JSON-RPC and performs type-safe conversion (e.g., `optionalDouble`, `requireString`) before calling the service methods [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift:81-115]().

**Figure 2: Dispatcher Logic Flow**
```mermaid
flowchart LR
    subgraph "Input"
        A["name: String"]
        B["arguments: [String: Any]"]
    end

    subgraph "Dispatcher [ComputerUseToolDispatcher.swift]"
        C{Switch name}
        D["call service.click()"]
        E["call service.typeText()"]
        F["call service.getAppState()"]
    end

    A --> C
    B --> D
    B --> E
    B --> F
    
    C -->|"click"| D
    C -->|"type_text"| E
    C -->|"get_app_state"| F
```
**Sources:** [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseToolDispatcher.swift:10-65]()

---

## MCPAppRuntime and Event Loop

On macOS, displaying a visual cursor overlay or interacting with certain AppKit APIs requires a running `NSApplication` event loop. The `MCPAppRuntime` provides this environment.

### Execution Flow
When `VisualCursorSupport.isEnabled` is true, the `main` function switches from a simple `server.run()` to `MCPAppRuntime.run(server:)` [apps/OpenComputerUse/Sources/OpenComputerUse/OpenComputerUseMain.swift:41-50]().

1. **Main Thread Isolation:** The `NSApplication` event loop runs on the main thread to handle UI rendering and notifications [apps/OpenComputerUse/Sources/OpenComputerUse/MCPAppRuntime.swift:15-26]().
2. **IO Threading:** The blocking `server.run()` loop (which reads from `stdin`) is moved to a detached background thread [apps/OpenComputerUse/Sources/OpenComputerUse/MCPAppRuntime.swift:38]().
3. **Notification Handling:** The runtime listens for `openComputerUseTurnEndedNotificationName` to trigger `resetOpenComputerUseVisualCursor()`, ensuring the software cursor is cleared between agent turns [apps/OpenComputerUse/Sources/OpenComputerUse/MCPAppRuntime.swift:29-37]().

### Visual Cursor Integration
If the MCP server receives a `notifications/turn-ended` message, it dispatches a reset command to the main thread via `VisualCursorSupport.performOnMain` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:69-73]().

**Sources:** [apps/OpenComputerUse/Sources/OpenComputerUse/MCPAppRuntime.swift:1-63](), [apps/OpenComputerUse/Sources/OpenComputerUse/OpenComputerUseMain.swift:41-50](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/MCPServer.swift:69-73]()

---

# Page: macOS App Agent Proxy

# macOS App Agent Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift](apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift)
- [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift](apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift)
- [apps/OpenComputerUseWindows/main_test.go](apps/OpenComputerUseWindows/main_test.go)
- [apps/OpenComputerUseWindows/runtime.ps1](apps/OpenComputerUseWindows/runtime.ps1)
- [docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md](docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md)
- [docs/histories/2026-05/20260507-2115-restart-stale-app-agent.md](docs/histories/2026-05/20260507-2115-restart-stale-app-agent.md)
- [docs/histories/2026-05/20260520-1641-fix-permission-onboarding-stale-panel.md](docs/histories/2026-05/20260520-1641-fix-permission-onboarding-stale-panel.md)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift)
- [scripts/npm/build-packages.mjs](scripts/npm/build-packages.mjs)

</details>



The macOS App Agent Proxy is a critical architectural component that bridges the gap between the command-line interface (CLI) and the macOS Transparency, Consent, and Control (TCC) permission system. Because macOS restricts sensitive APIs—such as Accessibility (`AXUIElement`) and Screen Recording (`ScreenCaptureKit`)—to signed and notarized `.app` bundles, the CLI cannot directly execute automation tasks. Instead, it proxies commands to a background agent running within the validated application bundle.

## Purpose and Mechanism

The proxy solves the "CLI Permission Gap." While a user can grant permissions to a binary, macOS often revokes or ignores these permissions for raw CLI tools, especially across updates or when launched via SSH/scripts. By forwarding requests to an agent inside `Open Computer Use.app`, the system ensures that:
1.  **TCC Scope is Preserved**: Permissions are attached to the bundle identifier `com.qwenlm.opencomputeruse` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:112-114]().
2.  **User Experience is Seamless**: The agent runs as an `LSUIElement` (agent-style app), meaning it has no Dock icon and does not steal focus from the user's active work [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:166]().
3.  **State is Persistent**: A single background agent can maintain state (like the visual cursor) across multiple CLI tool calls.

### Data Flow: CLI to App Agent

The following diagram illustrates the transition from a Natural Language request in the CLI to the execution context within the Swift App Agent.

**Diagram: CLI Proxy Request Flow**
```mermaid
graph TD
    subgraph "CLI Space (User Process)"
        A["open-computer-use call click"] -- "1. Invoke" --> B["MacOSAppAgentProxy.runProxy()"]
        B -- "2. Check Socket" --> C{"Agent Running?"}
        C -- "No" --> D["NSWorkspace.openApplication()"]
        C -- "Yes" --> E["AppAgentSocketClient.connect()"]
    end

    subgraph "App Agent Space (Validated .app Bundle)"
        D -- "3. Launch with --app-agent" --> F["MacOSAppAgentRuntime"]
        F -- "4. Listen" --> G["AppAgentSocketListener"]
        E -- "5. Send JSON Request" --> G
        G -- "6. Dispatch" --> H["ComputerUseToolDispatcher"]
        H -- "7. Execute" --> I["ComputerUseService"]
    end

    I -- "8. Return JSON" --> G
    G -- "9. Response" --> E
    E -- "10. Stdout/Stderr" --> B
```
Sources: [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:34-52](), [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:76-108](), [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:164-171]()

## Implementation Details

### Proxy Activation Logic
The decision to proxy is governed by `shouldUseMacOSAppAgentProxy`. It evaluates the environment and the specific command being run. For example, `doctor` or `version` commands might run locally, whereas `mcp` or `call` require the proxy [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:24-31]().

Users can force-disable the proxy by setting the environment variable `OPEN_COMPUTER_USE_DISABLE_APP_AGENT_PROXY=1` [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:7-8]().

### Unix Domain Socket Communication
The CLI and Agent communicate over a Unix domain socket located at `NSTemporaryDirectory()` named `open-computer-use-agent.sock` [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:68-73]().

*   **Handshake & Validation**: When the CLI connects, it verifies if the agent is "stale." If the agent's executable modification time is older than the current CLI, or if it belongs to a different bundle path, the CLI terminates the old agent and spawns a fresh one [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:81-90]().
*   **Request Types**: The protocol supports `mcp` (streaming lines), `cli` (one-off command execution), and `terminate` [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:116-133]().

### TCC Permission Scoping
The proxy relies on `PermissionDiagnostics` to ensure the environment is ready. It merges two types of signals:
1.  **Persisted Permissions**: Checks the TCC database for the bundle ID [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:72-78]().
2.  **Runtime Permissions**: Uses `AXIsProcessTrusted()` and `CGPreflightScreenCaptureAccess()` to check if the *current* process has been granted access [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:73-74]().

If permissions are missing, the agent can trigger the `PermissionOnboardingApp`, which provides a GUI for the user to grant the necessary rights [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift:10-22]().

## Agent Runtime Configuration

The agent is implemented in `MacOSAppAgentRuntime`. It sets its activation policy to `.accessory` to remain hidden from the Dock and Cmd+Tab switcher [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:166]().

**Key Functions in `MacOSAppAgentRuntime`**:
| Function | Role |
| :--- | :--- |
| `run(socketPath:)` | Initializes the `NSApplication` and starts the event loop [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:164-171](). |
| `applicationDidFinishLaunching` | Sets up a `DistributedNotificationCenter` observer for `turnEnded` events to reset the visual cursor [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:173-192](). |
| `AppAgentSocketListener` | Manages the lifecycle of the Unix domain socket and handles incoming JSON-RPC-style requests [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:185-187](). |

**Diagram: System Entity Mapping**
This diagram maps the logical proxy components to their specific implementation classes and files.

```mermaid
classDiagram
    class MacOSAppAgentProxy {
        <<Logic>>
        +isAgentInvocation(arguments)
        +runProxy(command, arguments)
        +shouldProxy(command)
    }
    class MacOSAppAgentRuntime {
        <<Agent>>
        +run(socketPath)
        +applicationDidFinishLaunching()
    }
    class AppAgentSocketClient {
        <<Communication>>
        +connect(path)
        +request(payload)
    }
    class AppAgentSocketListener {
        <<Communication>>
        +start()
        +stop()
    }
    class PermissionSupport {
        <<TCC>>
        +currentAppBundleURL()
        +requestAccessibilityPrompt()
    }

    MacOSAppAgentProxy ..> AppAgentSocketClient : uses
    MacOSAppAgentRuntime ..> AppAgentSocketListener : owns
    AppAgentSocketClient --|> AppAgentSocketListener : connects to
    MacOSAppAgentProxy ..> PermissionSupport : locates bundle
```
Sources: [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:10-146](), [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:154-201](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:110-161]()

## Relaunch and Refresh Behavior
Because macOS may not immediately apply TCC changes to a running process, the proxy and onboarding app include a "Relaunch" mechanism. If a user grants permission while the onboarding UI is open, the app detects the change and offers a `relaunchCurrentAppBundle()` action [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift:138-148](). This ensures the new agent process inherits the updated TCC database state [docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md:13-15]().

Sources:
- [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift:1-201]()
- [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift:1-150]()
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:1-161]()
- [docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md:1-28]()
- [docs/histories/2026-05/20260507-2115-restart-stale-app-agent.md:1-30]()

---

# Page: ComputerUseService

# ComputerUseService

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift](apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift)
- [docs/histories/2026-04/20260417-1510-nonintrusive-computer-use.md](docs/histories/2026-04/20260417-1510-nonintrusive-computer-use.md)
- [docs/histories/2026-04/20260417-1619-add-codex-mitm-dump-script.md](docs/histories/2026-04/20260417-1619-add-codex-mitm-dump-script.md)
- [docs/histories/2026-04/20260417-1812-normalize-repo-path-links.md](docs/histories/2026-04/20260417-1812-normalize-repo-path-links.md)
- [docs/histories/2026-04/20260421-2120-disable-click-global-pointer-default.md](docs/histories/2026-04/20260421-2120-disable-click-global-pointer-default.md)
- [docs/histories/2026-04/20260422-1705-fix-targeted-mouse-coordinate-space.md](docs/histories/2026-04/20260422-1705-fix-targeted-mouse-coordinate-space.md)
- [docs/histories/2026-05/20260512-1817-fix-macos-unicode-type-text.md](docs/histories/2026-05/20260512-1817-fix-macos-unicode-type-text.md)
- [docs/histories/2026-05/20260512-1852-avoid-synthetic-row-side-action-clicks.md](docs/histories/2026-05/20260512-1852-avoid-synthetic-row-side-action-clicks.md)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/InputSimulation.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/InputSimulation.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift)
- [scripts/run-tool-smoke-tests.sh](scripts/run-tool-smoke-tests.sh)

</details>



`ComputerUseService` is the central automation engine of the Open Computer Use system. It serves as the primary bridge between high-level tool requests (e.g., `click`, `type_text`) and the low-level OS-specific input simulation APIs. It manages the coordinate transformation pipeline, implements non-intrusive input fallbacks, and handles complex interactions like Unicode chunking and semantic accessibility actions.

## 1. Interaction Fallback Strategy

The service implements a multi-layered fallback strategy designed to minimize user intrusion. It prioritizes semantic Accessibility (AX) actions over physical mouse movement.

### 1.1 Click Fallback Chain
When a `click` tool is invoked, `ComputerUseService` follows this sequence:
1.  **Semantic AX Action**: Attempts to trigger `AXPress`, `AXConfirm`, or `AXShowMenu` on the target element [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:2120-2120]().
2.  **Hit-Test (Targeted Input)**: If AX actions fail or are unavailable, it performs a hit-test to find the target PID and posts a `CGEvent` directly to that PID [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/InputSimulation.swift:70-80]().
3.  **Global Pointer (Physical Fallback)**: As a last resort, it moves the system cursor and posts a global HID event. This is disabled by default and requires `OPEN_COMPUTER_USE_ALLOW_GLOBAL_POINTER_FALLBACKS=1` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:112-121]().

### 1.2 Coordinate Transformation Pipeline
The service handles three distinct coordinate spaces:
*   **Screenshot Pixels**: The coordinates used by the model, based on the captured image.
*   **Window Points**: Logical points within a specific application window (Retina-aware).
*   **AppKit Global Points**: The coordinate system used by macOS for window placement and `NSPanel` (y-up).
*   **Screen State Points**: The coordinate system used by `Quartz` and `CGEvent` (y-down).

#### Coordinate Flow Diagram
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Tool Call (x, y)"]
    end

    subgraph "Code Entity Space (ComputerUseService.swift)"
        B["screenshotPixelToWindowPoint()"]
        C["screenStatePointToAppKitGlobalPoint()"]
        D["InputSimulation.postMouseEvent()"]
    end

    A -->|"Screenshot Pixels"| B
    B -->|"Window Points"| C
    C -->|"AppKit Global (y-up)"| D
    B -->|"Quartz Global (y-down)"| D
    
    style B fill:none,stroke-width:2px
    style C fill:none,stroke-width:2px
    style D fill:none,stroke-width:2px
```
Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:144-157](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:29-44]()

## 2. Key Implementations

### 2.1 typeText Unicode Chunking
To prevent character corruption or reordering in Electron-based applications (like Lark/Feishu), `typeText` does not send individual UTF-16 code units. Instead, it aggregates text into "Unicode extended grapheme clusters" and sends them as small batches using `keyboardSetUnicodeString` [docs/histories/2026-05/20260512-1817-fix-macos-unicode-type-text.md:9-13]().

*   **Max Chunk Length**: 64 characters [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/InputSimulation.swift:46-46]().
*   **Focused AX Fallback**: If the focused element is a settable text field, the service may append text directly to the `AXValue` to ensure reliability [docs/histories/2026-05/20260512-1817-fix-macos-unicode-type-text.md:10-12]().

### 2.2 Click Strategy & Side-Action Protection
The service includes logic to avoid "side-action" traps (e.g., clicking a "Done" button that hovers over a list item).
*   **Synthetic Text Handling**: For elements that are summaries of rows, the service shifts the click anchor to the left side (`0.3` of width) rather than the center [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:173-189]().
*   **Side-Action Filtering**: Candidates with labels like "done", "complete", or "archive" are deprioritized when clicking container rows [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:191-218]().

### 2.3 Scroll and Drag
*   **Scroll**: Implemented via `CGEvent(scrollWheelEvent2Source:...)`. It supports both targeted (PID-specific) and global scrolling [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/InputSimulation.swift:82-100]().
*   **Drag**: Performed as a sequence of 10 interpolation steps between the start and end points to simulate natural movement and ensure the OS registers the drag gesture [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/InputSimulation.swift:102-140]().

## 3. Data Flow Architecture

The following diagram illustrates how a tool request is routed through `ComputerUseService` to the underlying OS.

```mermaid
sequenceDiagram
    participant Dispatcher as ComputerUseToolDispatcher
    participant Service as ComputerUseService
    participant Sim as InputSimulation
    participant OS as macOS (Quartz/AX)

    Dispatcher->>Service: performAction(tool, params)
    Service->>Service: screenshotPixelToWindowPoint()
    
    alt is Semantic Action (Click/Set)
        Service->>OS: AXUIElementPerformAction(AXPress)
    else is Targeted Input
        Service->>Sim: clickTargeted(point, pid)
        Sim->>OS: CGEvent.postToPid(pid)
    else is Global Fallback (Opt-in)
        Service->>Sim: clickGlobally(point)
        Sim->>OS: CGEvent.post(tap: .cghidEventTap)
    end
```
Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:2120-2120](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/InputSimulation.swift:70-80](), [docs/histories/2026-04/20260421-2120-disable-click-global-pointer-default.md:16-18]()

## 4. Coordinate Transformation Functions

| Function | Input | Output | Purpose |
| :--- | :--- | :--- | :--- |
| `screenshotPixelScale` | `CGSize` (Pixels), `CGRect` (Points) | `CGSize` (Scale) | Calculates the ratio between screenshot size and window bounds (e.g., 2.0 for Retina) [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:123-142](). |
| `screenshotPixelToWindowPoint` | `CGPoint` (Pixels) | `CGPoint` (Points) | Maps model-provided coordinates to window-local logical points [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:144-157](). |
| `screenStatePointToAppKitGlobalPoint` | `CGPoint` (y-down) | `CGPoint` (y-up) | Converts Quartz screen coordinates to AppKit global coordinates for `NSPanel` placement [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:29-44](). |

Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:123-157](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:29-44]()

---

# Page: Accessibility Snapshot and Tree Rendering

# Accessibility Snapshot and Tree Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/exec-plans/completed/20260507-feishu-electron-snapshot-stability.md](docs/exec-plans/completed/20260507-feishu-electron-snapshot-stability.md)
- [docs/histories/2026-05/20260507-1638-feishu-electron-snapshot-stability.md](docs/histories/2026-05/20260507-1638-feishu-electron-snapshot-stability.md)
- [docs/histories/2026-05/20260507-1747-align-electron-snapshot-rendering.md](docs/histories/2026-05/20260507-1747-align-electron-snapshot-rendering.md)
- [docs/histories/2026-05/20260507-1825-polish-accessibility-formatting.md](docs/histories/2026-05/20260507-1825-polish-accessibility-formatting.md)
- [docs/histories/2026-05/20260507-1846-webarea-container-rendering.md](docs/histories/2026-05/20260507-1846-webarea-container-rendering.md)
- [docs/histories/2026-05/20260507-2047-list-apps-frontmost.md](docs/histories/2026-05/20260507-2047-list-apps-frontmost.md)
- [docs/histories/2026-05/20260508-1022-align-feishu-state-wrappers.md](docs/histories/2026-05/20260508-1022-align-feishu-state-wrappers.md)
- [docs/histories/2026-05/20260508-1045-headless-smoke-fixture.md](docs/histories/2026-05/20260508-1045-headless-smoke-fixture.md)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AppDiscovery.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AppDiscovery.swift)

</details>



The `AppSnapshot` is the primary data structure used by the model to understand the state of a target application. It encapsulates a semantic representation of the UI hierarchy (the Accessibility Tree), window metadata, and visual state (screenshots). This system is designed to provide a high-fidelity representation of both native AppKit/UIKit and complex Electron/WebView-based interfaces while staying within the token budgets of Large Language Models.

### Snapshot Generation Pipeline

The `SnapshotBuilder` is the central entry point for generating snapshots. It coordinates window discovery, accessibility tree traversal, and screenshot capture.

#### Pipeline Flow
1.  **Window Recovery**: Before capturing, the builder attempts to locate the target application's window. If the application has no visible windows, it performs a "window recovery" by activating the application and waiting for a short delay (`windowVisibilityRecoveryDelay` of 0.7s) [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:142-142]().
2.  **AX Policy Setup**: It enables `AXManualAccessibility` and `AXEnhancedUserInterface` for the target process to ensure Electron and other web-backed applications expose their full DOM tree via the accessibility API [docs/histories/2026-05/20260507-1747-align-electron-snapshot-rendering.md:19-19]().
3.  **Tree Traversal**: The `TreeRenderer` performs a depth-first search of the `AXUIElement` hierarchy.
4.  **Screenshot Capture**: Simultaneously, the `SCScreenshotManager` captures the visual state, respecting timeouts to prevent stalling the entire request [docs/histories/2026-05/20260507-1638-feishu-electron-snapshot-stability.md:17-17]().
5.  **Post-Processing**: The tree is pruned, text nodes are merged, and the final `AppSnapshot` is assembled.

```mermaid
graph TD
    subgraph ["SnapshotBuilder Pipeline"]
        A["SnapshotBuilder.build(for:)"] --> B["Window Discovery & Recovery"]
        B --> C["AX Policy Setup (Enhanced UI)"]
        C --> D["TreeRenderer.render()"]
        C --> E["SCScreenshotManager.captureImage()"]
        D --> F["Node Elision & Text Merging"]
        E --> G["Image Downsampling (ImageCaptureConfig)"]
        F --> H["Assemble AppSnapshot"]
        G --> H
    end

    subgraph ["Code Entities"]
        direction LR
        SBuilder["SnapshotBuilder"]
        TRenderer["TreeRenderer"]
        SCM["SCScreenshotManager"]
        ARecord["ElementRecord"]
    end

    A -.-> SBuilder
    D -.-> TRenderer
    E -.-> SCM
    H -.-> ARecord
```

**Sources:** [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:192-196](), [docs/histories/2026-05/20260507-1747-align-electron-snapshot-rendering.md:19-19](), [docs/histories/2026-05/20260507-1638-feishu-electron-snapshot-stability.md:17-17]().

---

### TreeRenderer and Node Elision

The `TreeRenderer` converts the raw macOS Accessibility (AX) tree into a human-readable and model-parseable text format. Because AX trees can be extremely deep (especially in Electron apps), several rules are applied to compress the hierarchy without losing semantic meaning.

#### Budget and Limits
*   **Max Node Count**: 1200 nodes. This was increased from 500 to accommodate deep WebView content in apps like Feishu/Lark [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:40-40]().
*   **Max Depth**: 64 levels [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:41-41]().

#### Elision Rules
To keep the output concise, the following nodes are elided or transformed:
1.  **Generic Wrappers**: `AXGroup` nodes that lack titles or descriptions and have only a single child are "flattened" (the child is promoted) [docs/histories/2026-05/20260508-1022-align-feishu-state-wrappers.md:9-9]().
2.  **Noise Filtering**: Nodes representing `AXScrollToVisible`, empty strings, or redundant boolean states (e.g., `selected=false`) are suppressed [docs/histories/2026-05/20260507-1638-feishu-electron-snapshot-stability.md:16-16]().
3.  **Text Merging**: Sibling text nodes are merged into single lines to represent paragraphs or labels more naturally [docs/histories/2026-05/20260507-1747-align-electron-snapshot-rendering.md:22-22]().
4.  **WebArea Special Handling**: `AXWebArea` nodes (the root of a WebView) are rendered with their URL and a specific role description ("HTML 内容") to match official Computer Use formatting [docs/histories/2026-05/20260507-1747-align-electron-snapshot-rendering.md:23-23]().

**Sources:** [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:40-41](), [docs/histories/2026-05/20260508-1022-align-feishu-state-wrappers.md:9-9](), [docs/histories/2026-05/20260507-1747-align-electron-snapshot-rendering.md:22-23]().

---

### ElementRecord and Indexing

Every interactive or semantic node in the rendered tree is assigned a unique integer index. This index is stored in an `ElementRecord` and is used by the model to target actions (e.g., `click(32)`).

| Field | Description |
| :--- | :--- |
| `index` | The integer ID used for tool targeting. |
| `identifier` | The `AXIdentifier` (if available). |
| `element` | The underlying `AXUIElement` reference. |
| `localFrame` | The `CGRect` of the element in window coordinates. |
| `rawActions` | The list of available AX actions (e.g., `AXPress`). |
| `isSyntheticText` | Flag for nodes created during text merging/summarization. |

**Sources:** [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:7-33]().

---

### Electron and WebView Handling

Electron applications present a challenge due to their nested DOM-to-AX mapping. The renderer includes specific logic to ensure these apps are navigable:

*   **URL Exposure**: For `AXWebArea` and certain `AXLink` nodes, the `AXURL` attribute is extracted and rendered in Markdown format `[Title](URL)` [docs/histories/2026-05/20260508-1022-align-feishu-state-wrappers.md:13-13]().
*   **Settable Booleans**: Tabs and toggles in Electron are often rendered as `boolean` with `off`/`on` values rather than just "selected" [docs/histories/2026-05/20260507-1747-align-electron-snapshot-rendering.md:21-21]().
*   **Container Promotion**: Useful group descriptions are promoted into titles, and `AXGroup` is rendered as `container` [docs/histories/2026-05/20260507-1747-align-electron-snapshot-rendering.md:17-17]().
*   **Text Entry**: `text entry area` values are formatted without redundant "Value:" prefixes to save tokens [docs/histories/2026-05/20260507-1747-align-electron-snapshot-rendering.md:17-17]().

```mermaid
graph TD
    subgraph ["AX Tree Traversal Logic"]
        Root["AXUIElement (Root)"] --> Child["AXUIElement (Child)"]
        Child --> IsWebArea{"Is AXWebArea?"}
        IsWebArea -- "Yes" --> WebLogic["Extract URL + Set Policy"]
        IsWebArea -- "No" --> GenericLogic["Standard Traversal"]
        
        WebLogic --> DepthCheck{"Depth < 64?"}
        GenericLogic --> DepthCheck
        
        DepthCheck -- "Yes" --> NodeCount{"Nodes < 1200?"}
        NodeCount -- "Yes" --> ProcessNode["Process Node"]
        
        ProcessNode --> Elide{"Should Elide?"}
        Elide -- "No" --> CreateRecord["Create ElementRecord"]
        CreateRecord --> RenderLine["Append to treeLines"]
    end

    subgraph ["Classes & Constants"]
        TR["TreeRenderer"]
        ER["ElementRecord"]
        Budget["accessibilityTreeMaxNodeCount"]
    end

    ProcessNode -.-> TR
    CreateRecord -.-> ER
    NodeCount -.-> Budget
```

**Sources:** [docs/histories/2026-05/20260507-1747-align-electron-snapshot-rendering.md:17-23](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:40-41]().

---

### Image Capture Configuration

The visual component of the snapshot is managed by `ImageCaptureConfig`. This struct allows for runtime tuning of the screenshot pipeline via environment variables, ensuring the resulting PNG fits within the model's token/byte constraints.

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `OPEN_COMPUTER_USE_IMAGE_CAPTURE_TIMEOUT` | 5.0s | Max wait time for ScreenCaptureKit. |
| `OPEN_COMPUTER_USE_IMAGE_MAX_BYTES` | 900,000 | Target PNG size; downsampling iterates until this is met. |
| `OPEN_COMPUTER_USE_IMAGE_MAX_DIMENSION` | 1280px | Initial long-edge pixel cap. |
| `OPEN_COMPUTER_USE_IMAGE_MIN_SCALE` | 0.25 | Minimum allowed downscale ratio. |

Coordinate accuracy is maintained regardless of downsampling. The system calculates `screenshotPixelToWindowPoint` by reading the actual dimensions of the returned PNG and rescaling coordinates against the live window bounds [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:62-65]().

**Sources:** [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:43-90]().

---

# Page: Screenshot Capture and Image Pipeline

# Screenshot Capture and Image Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/IMAGE_CAPTURE.md](docs/IMAGE_CAPTURE.md)
- [docs/histories/2026-05/20260507-1825-polish-accessibility-formatting.md](docs/histories/2026-05/20260507-1825-polish-accessibility-formatting.md)
- [docs/histories/2026-05/20260508-1022-align-feishu-state-wrappers.md](docs/histories/2026-05/20260508-1022-align-feishu-state-wrappers.md)
- [docs/histories/2026-05/20260508-1508-bound-screenshot-result-size.md](docs/histories/2026-05/20260508-1508-bound-screenshot-result-size.md)
- [docs/histories/2026-05/20260508-1518-release-0.1.48.md](docs/histories/2026-05/20260508-1518-release-0.1.48.md)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift)

</details>



The Screenshot Capture and Image Pipeline is responsible for generating visual feedback for the AI model after every tool execution. On macOS, this involves a sophisticated three-stage pipeline that captures specific window content, downsamples it to fit within token and byte budgets, and encodes it as a PNG. This pipeline is designed to balance image clarity with performance while maintaining strict coordinate accuracy for subsequent mouse interactions.

## 1. Pipeline Overview

The pipeline is triggered by `get_app_state` and all action-based tools (e.g., `click`, `type_text`, `scroll`) [docs/IMAGE_CAPTURE.md:9-11](). It captures the state of the target window **after** the action has been performed [docs/IMAGE_CAPTURE.md:13-13]().

### Three-Stage Pipeline (macOS)
The macOS implementation uses `ScreenCaptureKit` to provide high-performance window-level capture [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:5-5]().

| Stage | Process | Component / Function |
| :--- | :--- | :--- |
| **1. Capture** | High-resolution (Retina 2x) native pixel capture of the target window. | `SCScreenshotManager.captureImage` |
| **2. Downsample** | Iterative scaling to meet `maxDimension` and `maxPNGBytes` constraints. | `boundedScreenshotPNGData` |
| **3. Encode** | Final conversion to PNG and Base64 for MCP transport. | `NSBitmapImageRep` |

### System Data Flow: Capture to MCP Result

This diagram illustrates how the capture logic is integrated into the `ComputerUseService` and how it interacts with the `ImageCaptureConfig`.

**Title: Image Capture Data Flow**
```mermaid
graph TD
  subgraph "ComputerUseService_Space"
    A["ComputerUseService.snapshotResult()"] --> B["SnapshotBuilder.build()"]
  end

  subgraph "AccessibilitySnapshot_Space"
    B --> C["WindowCapture.captureImage()"]
    C --> D["SCScreenshotManager (macOS)"]
    D --> E["CGImage (Native Resolution)"]
    E --> F["boundedScreenshotPNGData()"]
    F --> G["ImageCaptureConfig.fromEnvironment()"]
    G -.-> H["ProcessInfo.processInfo.environment"]
    F --> I["PNG Data (Downsampled)"]
  end

  I --> J["AppSnapshot.screenshotPNGData"]
  J --> K["MCP Tool Result (Base64)"]
```
Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:147-161](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:192-195](), [docs/IMAGE_CAPTURE.md:19-25]()

## 2. Image Capture Configuration

The pipeline is governed by `ImageCaptureConfig`, which reads parameters from environment variables at runtime [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:43-47](). This allows operators to tune the image budget without rebuilding the application.

### Environment Variables (`OPEN_COMPUTER_USE_IMAGE_*`)

| Variable | Default | Description |
| :--- | :--- | :--- |
| `OPEN_COMPUTER_USE_IMAGE_CAPTURE_TIMEOUT` | `5.0` | Seconds to wait for `ScreenCaptureKit` before failing the image block [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:86-86](). |
| `OPEN_COMPUTER_USE_IMAGE_MAX_BYTES` | `900,000` | Target byte budget for the final PNG. Iterative downsampling stops when reached [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:87-87](). |
| `OPEN_COMPUTER_USE_IMAGE_MAX_DIMENSION` | `1280` | Caps the longest edge (width or height) in pixels [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:88-88](). |
| `OPEN_COMPUTER_USE_IMAGE_MIN_SCALE` | `0.25` | The "floor" for downsampling. Prevents the image from becoming unreadable [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:89-89](). |

Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:66-90](), [docs/IMAGE_CAPTURE.md:81-86]()

## 3. Coordinate Accuracy Preservation

A critical feature of the pipeline is that downsampling **does not** break coordinate precision [docs/IMAGE_CAPTURE.md:95-95](). Even if an image is scaled to 25% of its original size, the system can map a pixel coordinate provided by the AI model back to the exact window point.

### The Transformation Pipeline
When a tool like `click(x, y)` is called, the `ComputerUseService` performs the following calculation:
1. **Read PNG Metadata**: The service uses `CGImageSourceCopyPropertiesAtIndex` to determine the *actual* pixel dimensions of the returned PNG [docs/IMAGE_CAPTURE.md:107-107]().
2. **Calculate Scale**: `scale = (PNG Width) / (Window Logical Width)` [docs/IMAGE_CAPTURE.md:101-101]().
3. **Map to Window**: `Window Point = (Pixel Coordinate) / scale` [docs/IMAGE_CAPTURE.md:102-102]().
4. **Map to Screen**: `Screen Point = Window Point + Window Origin` [docs/IMAGE_CAPTURE.md:103-104]().

**Title: Coordinate Mapping Logic**
```mermaid
graph LR
    subgraph "AI_Model_Space"
        A["Pixel Coord (x, y)"]
    end

    subgraph "ComputerUseService_Mapping"
        B["screenshotPixelSize()"]
        C["screenshotPixelToWindowPoint()"]
        D["Window Logical Bounds"]
    end

    subgraph "OS_Input_Space"
        E["Global Screen Point"]
    end

    A --> C
    B --> C
    D --> C
    C --> E
```
Sources: [docs/IMAGE_CAPTURE.md:97-107](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:62-65]()

## 4. Implementation Details: `boundedScreenshotPNGData`

The downsampling logic in `AccessibilitySnapshot.swift` uses an iterative approach to satisfy the `maxPNGBytes` constraint while respecting the `minScale` floor.

1. **Initial Scale**: Calculated as `max(min(1, maxDimension / largestDimension), minScale)` [docs/IMAGE_CAPTURE.md:46-47]().
2. **Iterative Reduction**: If the resulting PNG exceeds `maxPNGBytes`, the scale is multiplied by `0.85` in a loop [docs/IMAGE_CAPTURE.md:54-58]().
3. **Termination**: The loop exits when the byte budget is met OR the `scale` reaches `minScale` [docs/IMAGE_CAPTURE.md:59-60]().

Sources: [docs/IMAGE_CAPTURE.md:43-61](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:52-60]()

## 5. Platform Differences

The advanced downsampling and iterative compression pipeline is currently exclusive to the macOS runtime. Other platforms return native-size images without byte-budget enforcement.

| Platform | Capture Method | Image Constraints |
| :--- | :--- | :--- |
| **macOS** | `ScreenCaptureKit` | Full `OPEN_COMPUTER_USE_IMAGE_*` support [docs/IMAGE_CAPTURE.md:154-154](). |
| **Windows** | `System.Drawing.CopyFromScreen` | Native size PNG; no downsampling [docs/IMAGE_CAPTURE.md:155-155](). |
| **Linux** | GDK `pixbuf_get_from_window` | Native size PNG; no downsampling [docs/IMAGE_CAPTURE.md:156-156](). |

Sources: [docs/IMAGE_CAPTURE.md:150-158]()

---

# Page: Platform Runtimes

# Platform Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [apps/OpenComputerUseLinux/main.go](apps/OpenComputerUseLinux/main.go)
- [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift](apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift)
- [apps/OpenComputerUseWindows/main.go](apps/OpenComputerUseWindows/main.go)
- [docs/releases/feature-release-notes.md](docs/releases/feature-release-notes.md)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift)

</details>



Open Computer Use provides a unified automation interface across macOS, Linux, and Windows. While the underlying implementation for each platform differs—ranging from native Swift on macOS to embedded script bridges on Linux and Windows—all three runtimes expose the same 9-tool surface to the MCP client and CLI [README.md:83-88]().

### Unified Tool Surface

Regardless of the platform, the following tools are available with consistent schemas and behaviors:
1.  `list_apps`
2.  `get_app_state`
3.  `click`
4.  `drag`
5.  `scroll`
6.  `type_text`
7.  `press_key`
8.  `set_value`
9.  `perform_secondary_action`

### Platform Abstraction Model

The system bridges high-level Natural Language intents to platform-specific Code Entities through a request/response model.

**Runtime Communication Architecture**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent (e.g. 'Click the Login button')"]
    end

    subgraph "MCP / CLI Layer"
        ToolCall["MCP Tool Call (tools/call)"]
        Dispatcher["ComputerUseToolDispatcher"]
    end

    subgraph "Code Entity Space (Platform Runtimes)"
        MacOS["macOS Runtime (Swift)"]
        Linux["Linux Runtime (Go + Python)"]
        Windows["Windows Runtime (Go + PowerShell)"]
    end

    UserIntent --> ToolCall
    ToolCall --> Dispatcher
    Dispatcher --> MacOS
    Dispatcher --> Linux
    Dispatcher --> Windows

    MacOS -.-> AXAPI["Accessibility API / ScreenCaptureKit"]
    Linux -.-> ATSPI["AT-SPI2 / runtime.py"]
    Windows -.-> UIA["UI Automation / runtime.ps1"]
```
**Sources:** [README.md:8-10](), [apps/OpenComputerUseLinux/main.go:24-25](), [apps/OpenComputerUseWindows/main.go:21-22]()

---

### macOS Runtime

The macOS runtime is the primary and most feature-complete implementation. It is built using Swift and the `OpenComputerUseKit` library. It leverages native Apple frameworks like `AppKit`, `Accessibility` (AXUIElement), and `ScreenCaptureKit` for high-performance screen recording and UI manipulation [README.md:61-71]().

*   **Technology:** Swift, AppKit, ScreenCaptureKit.
*   **Security:** Managed via TCC (Transparency, Consent, and Control) permissions for Accessibility and Screen Recording [README.md:22-26]().
*   **Special Features:** Adaptive image downsampling to fit MCP byte budgets [README.md:68-70](), and a visual software cursor overlay [docs/releases/feature-release-notes.md:31-31]().

For details, see [macOS Runtime](#3.1).

**Sources:** [README.md:61-71](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift:3-3]()

---

### Linux Runtime (Experimental)

The Linux runtime is an experimental implementation that uses a Go binary to orchestrate a Python-based bridge. The Go side handles the MCP/CLI interface, while `runtime.py` interacts with the desktop via the AT-SPI2 bus [apps/OpenComputerUseLinux/main.go:24-27]().

*   **Technology:** Go, Python, AT-SPI2.
*   **Mechanism:** The Go binary embeds `runtime.py` using `//go:embed` and executes it to perform actions [apps/OpenComputerUseLinux/main.go:24-25]().
*   **Environment:** Dynamically discovers `DBUS_SESSION_BUS_ADDRESS` and `DISPLAY` to operate within the user's graphical session [docs/releases/feature-release-notes.md:27-27]().

For details, see [Linux Runtime](#3.2).

**Sources:** [apps/OpenComputerUseLinux/main.go:1-27](), [docs/releases/feature-release-notes.md:27-28]()

---

### Windows Runtime (Experimental)

The Windows runtime follows a similar architecture to the Linux version, using a Go binary to wrap a PowerShell-based automation bridge. It targets the Windows UI Automation (UIA) framework [apps/OpenComputerUseWindows/main.go:21-24]().

*   **Technology:** Go, PowerShell, UI Automation.
*   **Mechanism:** The Go binary embeds `runtime.ps1` and invokes it to traverse the UI tree and send inputs [apps/OpenComputerUseWindows/main.go:21-22]().
*   **Fallback:** Uses Win32 window messages when UIA patterns are not supported by the target application [apps/OpenComputerUseWindows/main.go:24-24]().

For details, see [Windows Runtime](#3.3).

**Sources:** [apps/OpenComputerUseWindows/main.go:1-24](), [docs/releases/feature-release-notes.md:32-32]()

---

### Platform Comparison

| Feature | macOS | Linux | Windows |
| :--- | :--- | :--- | :--- |
| **Primary Language** | Swift [README.md:80-84]() | Go + Python [apps/OpenComputerUseLinux/main.go:24-25]() | Go + PowerShell [apps/OpenComputerUseWindows/main.go:21-22]() |
| **UI Framework** | Accessibility (AX) [README.md:8]() | AT-SPI2 [apps/OpenComputerUseLinux/main.go:27]() | UI Automation (UIA) [apps/OpenComputerUseWindows/main.go:24]() |
| **Screenshot** | ScreenCaptureKit [README.md:67]() | Native/X11 [apps/OpenComputerUseLinux/main.go:74]() | Native [apps/OpenComputerUseWindows/main.go:74]() |
| **Image Tuning** | Supported (Env Vars) [README.md:63]() | Native size only [README.md:74]() | Native size only [README.md:74]() |
| **Permissions** | TCC (AX/Screen) [README.md:22]() | Session Bus access [docs/releases/feature-release-notes.md:27]() | Standard User [README.md:22]() |

**Runtime Interaction Mapping**

```mermaid
classDiagram
    class ComputerUseService {
        <<Interface>>
        +list_apps()
        +get_app_state()
        +click()
        +type_text()
    }

    class MacOSRuntime {
        +SCScreenshotManager
        +AXUIElement
        +TreeRenderer
    }

    class LinuxRuntime {
        +main.go
        +runtime.py
        +AT-SPI2
    }

    class WindowsRuntime {
        +main.go
        +runtime.ps1
        +UIAutomation
    }

    ComputerUseService <|-- MacOSRuntime
    ComputerUseService <|-- LinuxRuntime
    ComputerUseService <|-- WindowsRuntime
```
**Sources:** [apps/OpenComputerUseLinux/main.go:170-208](), [apps/OpenComputerUseWindows/main.go:167-204](), [README.md:61-75]()

---

# Page: macOS Runtime

# macOS Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Package.swift](Package.swift)
- [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift](apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift)
- [docs/exec-plans/active/20260417-permission-onboarding-app.md](docs/exec-plans/active/20260417-permission-onboarding-app.md)
- [docs/histories/2026-04/20260417-2122-fix-permission-panel-tracking.md](docs/histories/2026-04/20260417-2122-fix-permission-panel-tracking.md)
- [docs/histories/2026-04/20260417-2255-add-codex-mcp-installer.md](docs/histories/2026-04/20260417-2255-add-codex-mcp-installer.md)
- [docs/histories/2026-04/20260417-2310-add-claude-mcp-installer.md](docs/histories/2026-04/20260417-2310-add-claude-mcp-installer.md)
- [docs/histories/2026-04/20260417-2340-bump-open-computer-use-to-0.1.7.md](docs/histories/2026-04/20260417-2340-bump-open-computer-use-to-0.1.7.md)
- [docs/histories/2026-04/20260419-2135-refine-permission-panel-transition-and-back-button.md](docs/histories/2026-04/20260419-2135-refine-permission-panel-transition-and-back-button.md)
- [docs/histories/2026-04/20260420-2033-integrate-set-value-visual-cursor.md](docs/histories/2026-04/20260420-2033-integrate-set-value-visual-cursor.md)
- [docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md](docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md)
- [docs/histories/2026-05/20260520-1641-fix-permission-onboarding-stale-panel.md](docs/histories/2026-05/20260520-1641-fix-permission-onboarding-stale-panel.md)
- [experiments/CursorMotion/README.md](experiments/CursorMotion/README.md)
- [experiments/CursorMotion/Sources/CursorMotion/SynthesizedCursorGlyphView.swift](experiments/CursorMotion/Sources/CursorMotion/SynthesizedCursorGlyphView.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift)
- [scripts/npm/build-packages.mjs](scripts/npm/build-packages.mjs)

</details>



The macOS runtime is the primary implementation of the Open Computer Use framework, built using Swift and AppKit. It leverages native macOS technologies such as the Accessibility (AX) API for UI interaction and ScreenCaptureKit for high-performance screen recording. The runtime is packaged as both a Command Line Interface (CLI) and a macOS App bundle to satisfy Transparency, Consent, and Control (TCC) permission requirements while providing a robust automation engine.

## OpenComputerUseKit Structure

`OpenComputerUseKit` is the core library providing the automation primitives used by the CLI and the App Agent. It is defined as a library product in the root `Package.swift` [Package.swift:10-14]().

### Package Targets
The macOS runtime is divided into several targets within the Swift Package Manager (SPM) manifest:

| Target | Type | Path | Purpose |
| :--- | :--- | :--- | :--- |
| `OpenComputerUseKit` | Library | `packages/OpenComputerUseKit/Sources/OpenComputerUseKit` | Core logic: AX tree traversal, input simulation, and permission logic. |
| `OpenComputerUse` | Executable | `apps/OpenComputerUse/Sources/OpenComputerUse` | The main entry point for both the MCP server and the Permission Onboarding UI. |
| `OpenComputerUseFixture` | Executable | `apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture` | A dedicated app used for end-to-end smoke testing. |

**Sources:** [Package.swift:36-55]()

## Permission Management and TCC

Automating macOS requires two critical permissions: **Accessibility** (to inspect and interact with UI elements) and **Screen Recording** (to capture screenshots for the visual model). These are managed by the system's TCC (Transparency, Consent, and Control) framework.

### Permission Diagnostics
The `PermissionDiagnostics` struct provides a unified way to check the current authorization status by merging persisted TCC database records with runtime preflight checks [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:67-86]().

*   **Accessibility:** Checked via `AXIsProcessTrusted()` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:73]().
*   **Screen Recording:** Checked via `CGPreflightScreenCaptureAccess()` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:74]().

### TCC Logic Flow
The runtime treats either a persisted grant in the TCC database or a successful runtime preflight as a valid "granted" signal [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:10-12](). This ensures that if a user grants permission to the `.app` bundle, the associated CLI processes (which share the bundle identity) also reflect the correct status [docs/histories/2026-05/20260520-1641-fix-permission-onboarding-stale-panel.md:9-12]().

### Code Entity to System Permission Mapping

The following diagram maps internal Swift enums and classes to the macOS System Settings panes they target.

**Title: Permission Mapping Architecture**
```mermaid
graph TD
    subgraph "OpenComputerUseKit (Code Space)"
        A["SystemPermissionKind (.accessibility)"] --> B["PermissionSupport.openSystemSettings(for:)"]
        C["SystemPermissionKind (.screenRecording)"] --> B
        D["PermissionDiagnostics.current()"] --> E["TCCAuthorizationStore"]
        D --> F["AXIsProcessTrusted()"]
        D --> G["CGPreflightScreenCaptureAccess()"]
    end

    subgraph "macOS System Settings (System Space)"
        B --> H["Privacy & Security > Accessibility"]
        B --> I["Privacy & Security > Screen & System Audio Recording"]
    end

    E -.->|"Reads SQLite"| J["/Library/Application Support/com.apple.TCC/TCC.db"]
```
**Sources:** [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:6-36](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:71-86](), [docs/histories/2026-05/20260520-1641-fix-permission-onboarding-stale-panel.md:9-12]()

## PermissionOnboardingApp UI Flow

The `PermissionOnboardingApp` provides a graphical interface to guide users through the complex macOS permission granting process. It runs as an `LSUIElement` (agent-style app) with an `.accessory` activation policy [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift:16](), [docs/exec-plans/active/20260417-permission-onboarding-app.md:77]().

### Key Components
1.  **PermissionWindowController**: Manages the main onboarding window containing cards for each required permission [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift:57-89]().
2.  **PermissionContentController**: Displays the status of each permission and provides "Allow" buttons that trigger system deep links [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift:181-190]().
3.  **PermissionAccessoryPanelController**: A secondary floating panel that appears over System Settings to guide the user on where to drag the app icon for authorization [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift:59-61](), [docs/exec-plans/active/20260417-permission-onboarding-app.md:78-79]().

### Relaunch Logic
Because macOS often requires a process restart to recognize new TCC grants (especially for Screen Recording), the UI detects when a permission is granted in the background and prompts the user to "Restart" [docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md:9-12](). The `relaunchCurrentAppBundle()` function uses `NSWorkspace` to spawn a new instance before terminating the current one [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift:138-148]().

**Sources:** [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift:7-38](), [docs/exec-plans/active/20260417-permission-onboarding-app.md:5-15](), [docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md:1-16]()

## Visual Cursor Integration

The macOS runtime includes a software-rendered cursor overlay (`SoftwareCursorOverlay`) that provides visual feedback during `click` and `set_value` operations [docs/histories/2026-04/20260420-2033-integrate-set-value-visual-cursor.md:15-18]().

### SoftwareCursorGlyphRenderer
The cursor is rendered procedurally using `SoftwareCursorGlyphRenderer`. It mimics the official "Codex" cursor style, featuring a pointer body and a "fog" (glow) effect [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:58-103]().

*   **Metrics**: The window size is fixed at 126x126 points with a tip anchor at (60.35, 70.3) [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:41-43]().
*   **Drawing**: The renderer uses `CGContext` to draw the radial gradient fog [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:130-184]() and the pointer path [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:186-195]().
*   **State**: The `SoftwareCursorGlyphRenderState` controls rotation, body offset (for motion blur/squash effects), and click pulse progress [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:5-39]().

**Sources:** [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:5-51](), [docs/histories/2026-04/20260420-2033-integrate-set-value-visual-cursor.md:48-51]()

## Build and Distribution

The macOS runtime is distributed as part of an npm package, but it requires a native `.app` bundle to function correctly with TCC.

### Universal Binary
The build script `scripts/build-open-computer-use-app.sh` creates a universal binary (supporting both `arm64` and `x64`) [scripts/npm/build-packages.mjs:172-178](). The final bundle is structured as follows:
*   **Executable**: `Open Computer Use.app/Contents/MacOS/OpenComputerUse` [scripts/npm/build-packages.mjs:22-23]().
*   **Bundle Identifier**: `com.qwenlm.opencomputeruse` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:112]().

### Runtime Target Mapping
The npm distribution logic maps the host OS and CPU architecture to the specific native executable within the package [scripts/npm/build-packages.mjs:27-40]().

**Title: macOS Runtime Distribution Flow**
```mermaid
graph LR
    subgraph "Build Process"
        A["swift build"] --> B["Universal Binary (lipo)"]
        B --> C["Open Computer Use.app"]
    end

    subgraph "npm Package Structure"
        C --> D["@qwen-code/open-computer-use"]
        E["scripts/npm/build-packages.mjs"] --> D
    end

    subgraph "Execution (darwin-arm64/x64)"
        D --> F["open-computer-use CLI (Node.js Launcher)"]
        F --> G["OpenComputerUse (Native Executable)"]
        G --> H{"Is .app mode?"}
        H -- "Yes" --> I["PermissionOnboardingApp.launch()"]
        H -- "No (mcp/doctor)" --> J["ComputerUseService / StdioMCPServer"]
    end
```
**Sources:** [scripts/npm/build-packages.mjs:27-68](), [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift:10-22](), [Package.swift:41-45]()

---

# Page: Linux Runtime

# Linux Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/OpenComputerUseLinux/go.mod](apps/OpenComputerUseLinux/go.mod)
- [apps/OpenComputerUseLinux/main.go](apps/OpenComputerUseLinux/main.go)
- [apps/OpenComputerUseLinux/main_test.go](apps/OpenComputerUseLinux/main_test.go)
- [apps/OpenComputerUseLinux/runtime.py](apps/OpenComputerUseLinux/runtime.py)
- [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift](apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift)
- [apps/OpenComputerUseWindows/main.go](apps/OpenComputerUseWindows/main.go)
- [docs/exec-plans/active/20260422-linux-computer-use-runtime.md](docs/exec-plans/active/20260422-linux-computer-use-runtime.md)
- [docs/exec-plans/active/20260423-cross-platform-npm-distribution.md](docs/exec-plans/active/20260423-cross-platform-npm-distribution.md)
- [docs/histories/2026-04/20260423-1151-add-cross-platform-npm-packages.md](docs/histories/2026-04/20260423-1151-add-cross-platform-npm-packages.md)
- [docs/histories/2026-04/20260423-1236-auto-linux-codex-mcp-session-env.md](docs/histories/2026-04/20260423-1236-auto-linux-codex-mcp-session-env.md)
- [docs/releases/feature-release-notes.md](docs/releases/feature-release-notes.md)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift)
- [scripts/build-open-computer-use-linux.sh](scripts/build-open-computer-use-linux.sh)

</details>



The Linux Runtime is an experimental implementation of the Computer Use toolset for Linux desktop environments, primarily targeting Ubuntu GNOME. Unlike the macOS runtime which is built with Swift and AppKit, the Linux runtime uses a Go-based orchestration layer that embeds and executes a Python-based AT-SPI2 bridge to interact with the desktop accessibility bus.

## Architecture Overview

The runtime consists of a Go binary (`apps/OpenComputerUseLinux/main.go`) that handles the MCP (Model Context Protocol) and CLI entry points, and an embedded Python script (`runtime.py`) that performs the actual UI automation using the AT-SPI2 (Assistive Technology Service Provider Interface) library.

### Implementation Stack
- **Orchestration**: Go 1.22 [apps/OpenComputerUseLinux/go.mod:3-3]().
- **UI Bridge**: Python GI (GObject Introspection) with `Atspi` and `Gdk` [apps/OpenComputerUseLinux/main_test.go:80-86]().
- **Protocol**: JSON-RPC 2.0 over stdio for MCP [apps/OpenComputerUseLinux/main_test.go:52-58]().
- **Automation Model**: Semantic AT-SPI actions are prioritized over coordinate-based input [apps/OpenComputerUseLinux/main.go:27-27]().

### Data Flow: CLI/MCP to Desktop
The following diagram illustrates how a tool call traverses from the Go entry point through the Python bridge to the Linux Desktop.

**Linux Runtime Execution Flow**
```mermaid
graph TD
    subgraph "Go Space (main.go)"
        "CLI/MCP_Entry"["CLI/MCP Entry"] -- "callTool()" --> "Service"["service.callTool"]
        "Service" -- "JSON Request" --> "BridgeRunner"["Python Bridge Runner"]
    end

    subgraph "Python Space (runtime.py)"
        "BridgeRunner" -- "embedded script" --> "RuntimePy"["runtime.py"]
        "RuntimePy" -- "Atspi.DeviceEventController" --> "Input"["Input Synthesis"]
        "RuntimePy" -- "Atspi.Accessible" --> "Tree"["Accessibility Tree"]
    end

    subgraph "Linux System"
        "Tree" -- "D-Bus" --> "ATSPI_Bus"["AT-SPI2 Session Bus"]
        "Input" -- "Gdk/X11/Wayland" --> "DisplayServer"["Display Server"]
        "ATSPI_Bus" --> "TargetApp"["Target Application"]
    end
```
Sources: [apps/OpenComputerUseLinux/main.go:162-170](), [apps/OpenComputerUseLinux/main.go:24-25](), [apps/OpenComputerUseLinux/main_test.go:80-86]().

## Session Bus Discovery

Linux automation via AT-SPI2 requires access to the user's D-Bus session bus. When the runtime is started (e.g., via an MCP client like Codex), it may lack the necessary environment variables (`DBUS_SESSION_BUS_ADDRESS`, `DISPLAY`, `XDG_RUNTIME_DIR`).

The Go runtime implements a discovery mechanism that scans `/proc` for processes owned by the current user to recover these variables [docs/histories/2026-04/20260423-1236-auto-linux-codex-mcp-session-env.md:9-9]().

### Discovery Logic
1. **Identify UID**: Get the current user ID [apps/OpenComputerUseLinux/main_test.go:99-99]().
2. **Scan /proc**: Look for active desktop processes (like `gnome-shell` or `ptyxis`) [docs/histories/2026-04/20260423-1236-auto-linux-codex-mcp-session-env.md:43-43]().
3. **Environment Recovery**: Extracts `DBUS_SESSION_BUS_ADDRESS` and `WAYLAND_DISPLAY`/`DISPLAY` to ensure the Python bridge can connect to the desktop session [apps/OpenComputerUseLinux/main_test.go:92-107]().
4. **Validation**: Checks for the existence of the bus socket in `/run/user/<uid>/bus` [apps/OpenComputerUseLinux/main_test.go:112-112]().

Sources: [apps/OpenComputerUseLinux/main_test.go:92-124](), [docs/histories/2026-04/20260423-1236-auto-linux-codex-mcp-session-env.md:16-16]().

## Tool Implementation Detail

The Linux runtime exposes the standard 9-tool surface defined in the Open Computer Use specification [apps/OpenComputerUseLinux/main.go:171-220]().

### Accessibility Snapshot (`get_app_state`)
The `appSnapshot` structure contains the window title, bounds, and a serialized accessibility tree [apps/OpenComputerUseLinux/main.go:83-92]().
- **Tree Depth**: The Linux bridge uses a traversal depth of 64 to accommodate complex GNOME applications [docs/exec-plans/active/20260422-linux-computer-use-runtime.md:97-97]().
- **Text Rendering**: The `renderedText()` function formats the tree into a human-readable string for the LLM, including focused element summaries and selected text [apps/OpenComputerUseLinux/main.go:94-118]().

### Input Synthesis (`click`, `type_text`, `set_value`)
The runtime follows a strict hierarchy for input:
1. **Semantic Actions**: Uses AT-SPI2 `Action` interface (e.g., `click`, `press`) directly on the accessible object [apps/OpenComputerUseLinux/main.go:27-27]().
2. **Editable Text**: Uses `Atspi.EditableText` for `set_value` and `type_text` when available [docs/exec-plans/active/20260422-linux-computer-use-runtime.md:37-37]().
3. **Coordinate Fallback**: If semantic actions fail, it falls back to raw mouse/keyboard event synthesis via `generate_mouse_event` or `generate_keyboard_event` [apps/OpenComputerUseLinux/main_test.go:84-86]().

### Screenshot Limitations
On Wayland, standard GDK root window capture often returns black frames due to compositor security policies (Portals).
- **Behavior**: If the bridge detects a completely black screenshot, it omits the image block from the MCP result to avoid misleading the agent [docs/exec-plans/active/20260422-linux-computer-use-runtime.md:44-45]().
- **Format**: Screenshots are returned as native-size PNGs encoded in Base64 [apps/OpenComputerUseLinux/main.go:87-87]().

Sources: [apps/OpenComputerUseLinux/main.go:27-27](), [apps/OpenComputerUseLinux/main.go:120-132](), [docs/exec-plans/active/20260422-linux-computer-use-runtime.md:96-98]().

## Code Entity Mapping

The following diagram maps the logical system components to the specific Go and Python entities.

**Entity Mapping: Go Logic to Python Bridge**
```mermaid
classDiagram
    class Go_Service {
        +snapshots map[string]*appSnapshot
        +callTool(name, args)
        +listApps()
        +getAppState(app)
    }
    class Go_LinuxRequest {
        +Tool string
        +App string
        +Element elementRecord
        +X, Y float64
    }
    class Python_Runtime {
        +get_atspi_tree(app_name)
        +execute_action(element_id, action)
        +generate_mouse_event(x, y, button)
        +capture_screen()
    }

    Go_Service ..> Go_LinuxRequest : "creates"
    Go_LinuxRequest --|> Python_Runtime : "JSON via Stdin"
    Python_Runtime --|> Go_Service : "JSON via Stdout"
```
Sources: [apps/OpenComputerUseLinux/main.go:134-153](), [apps/OpenComputerUseLinux/main.go:162-170](), [apps/OpenComputerUseLinux/main_test.go:80-86]().

## Build and Distribution

The Linux runtime is cross-compiled from macOS or Linux using the `build-open-computer-use-linux.sh` script.

- **Targets**: `linux/arm64` and `linux/amd64` [scripts/build-open-computer-use-linux.sh:49-55]().
- **Compilation**: Uses `CGO_ENABLED=0` to produce a statically linked binary where possible, though the Python bridge relies on system-level GObject libraries [scripts/build-open-computer-use-linux.sh:64-68]().
- **NPM Integration**: The resulting binaries are bundled into the `@qwen-code/open-computer-use` npm package under `dist/linux/` [docs/exec-plans/active/20260423-cross-platform-npm-distribution.md:11-11]().
- **Launcher**: A Node.js launcher identifies the platform via `process.platform` and executes the correct binary [docs/histories/2026-04/20260423-1151-add-cross-platform-npm-packages.md:10-10]().

Sources: [scripts/build-open-computer-use-linux.sh:1-72](), [docs/exec-plans/active/20260423-cross-platform-npm-distribution.md:9-14]().

---

# Page: Windows Runtime

# Windows Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift](apps/OpenComputerUse/Sources/OpenComputerUse/MacOSAppAgentProxy.swift)
- [apps/OpenComputerUseLinux/main_test.go](apps/OpenComputerUseLinux/main_test.go)
- [apps/OpenComputerUseWindows/go.mod](apps/OpenComputerUseWindows/go.mod)
- [apps/OpenComputerUseWindows/main_test.go](apps/OpenComputerUseWindows/main_test.go)
- [apps/OpenComputerUseWindows/runtime.ps1](apps/OpenComputerUseWindows/runtime.ps1)
- [docs/exec-plans/active/20260422-linux-computer-use-runtime.md](docs/exec-plans/active/20260422-linux-computer-use-runtime.md)
- [docs/exec-plans/active/20260422-windows-computer-use-runtime.md](docs/exec-plans/active/20260422-windows-computer-use-runtime.md)
- [docs/exec-plans/active/20260423-cross-platform-npm-distribution.md](docs/exec-plans/active/20260423-cross-platform-npm-distribution.md)
- [docs/histories/2026-04/20260422-1246-add-windows-computer-use-runtime.md](docs/histories/2026-04/20260422-1246-add-windows-computer-use-runtime.md)
- [docs/histories/2026-04/20260423-1151-add-cross-platform-npm-packages.md](docs/histories/2026-04/20260423-1151-add-cross-platform-npm-packages.md)
- [docs/histories/2026-04/20260423-1236-auto-linux-codex-mcp-session-env.md](docs/histories/2026-04/20260423-1236-auto-linux-codex-mcp-session-env.md)
- [scripts/build-open-computer-use-windows.sh](scripts/build-open-computer-use-windows.sh)

</details>



The Windows runtime is an experimental, standalone automation engine designed to extend Open Computer Use capabilities to Windows environments. Unlike the macOS runtime, which is a Swift-based `.app` bundle, the Windows runtime is a self-contained Go binary that leverages an embedded PowerShell bridge to interface with Windows UI Automation (UIA) and Win32 APIs [docs/exec-plans/active/20260422-windows-computer-use-runtime.md:88-91]().

## Overview and Purpose

The Windows runtime provides a native `.exe` boundary that exposes the standard 9-tool Computer Use surface via CLI and MCP [apps/OpenComputerUseWindows/main_test.go:10-14](). It is designed to operate within a logged-in desktop session to ensure visibility of top-level windows and accessibility elements [docs/exec-plans/active/20260422-windows-computer-use-runtime.md:32-34]().

### Key Characteristics
*   **Decoupled Architecture**: Does not depend on Swift or macOS AppKit [docs/histories/2026-04/20260422-1246-add-windows-computer-use-runtime.md:25-27]().
*   **Hybrid Implementation**: Go manages the MCP/CLI protocol, state, and process lifecycle, while a PowerShell script (`runtime.ps1`) performs the actual UI interactions [docs/exec-plans/active/20260422-windows-computer-use-runtime.md:34-36]().
*   **Background-First Policy**: By default, the runtime avoids actions that steal foreground focus, such as auto-launching apps or forcing window focus [apps/OpenComputerUseWindows/main_test.go:77-90]().

## System Architecture

The runtime follows a "Bridge" pattern where the Go entry point communicates with a persistent or per-invocation PowerShell instance.

### Data Flow: Natural Language to Win32
The following diagram illustrates how a tool call (e.g., `type_text`) traverses from the MCP layer down to the Win32 message queue.

**Windows Tool Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Intent (e.g., 'Type hello in Notepad')"]
    end

    subgraph "Code Entity Space (Go)"
        Dispatcher["main.go: runCallCommand"]
        Service["main.go: newService"]
        MCP["main.go: handleMCPRequest"]
    end

    subgraph "Bridge Space (PowerShell)"
        PSBridge["runtime.ps1: param($OperationPath)"]
        SendText["runtime.ps1: Send-TextToEditHandle"]
        UIA["UIAutomationClient.dll"]
    end

    subgraph "Windows OS Space"
        Win32["user32.dll: PostMessage (WM_CHAR / EM_REPLACESEL)"]
        TargetApp["Target Application (e.g., Notepad.exe)"]
    end

    User --> MCP
    MCP --> Dispatcher
    Dispatcher --> Service
    Service -- "JSON Operation File" --> PSBridge
    PSBridge --> SendText
    SendText --> UIA
    SendText --> Win32
    Win32 --> TargetApp
```
Sources: [apps/OpenComputerUseWindows/main.go:1-100](), [apps/OpenComputerUseWindows/runtime.ps1:1-46](), [apps/OpenComputerUseWindows/runtime.ps1:205-215]()

## Implementation Details

### PowerShell Bridge (`runtime.ps1`)
The bridge utilizes `.NET` assemblies to access the Windows UI Automation framework and `P/Invoke` to call native `user32.dll` functions [apps/OpenComputerUseWindows/runtime.ps1:8-46]().

*   **Win32 Fallbacks**: The bridge defines constants for standard window messages like `WM_LBUTTONDOWN` (0x0201), `WM_KEYDOWN` (0x0100), and `EM_REPLACESEL` (0x00C2) [apps/OpenComputerUseWindows/runtime.ps1:48-62]().
*   **Coordinate Transformation**: Functions like `Get-ElementFrame` and `Get-ScreenPoint` calculate coordinates relative to window bounds or screen pixels to support both semantic and coordinate-based clicks [apps/OpenComputerUseWindows/runtime.ps1:103-126]().

### Tool Implementation Strategies

| Tool | Primary Implementation | Fallback / Behavior |
| :--- | :--- | :--- |
| `list_apps` | Enumerates top-level HWNDs and UIA elements. | Filters for visible windows with titles. |
| `type_text` | `EM_SETSEL` / `EM_REPLACESEL` via `SendMessage`. | `WM_CHAR` or UIA `ValuePattern` (if enabled). |
| `click` | `PostMessage` (`WM_LBUTTONDOWN/UP`) to specific HWND. | Uses `ScreenToClient` for accurate targeting. |
| `scroll` | `WM_MOUSEWHEEL` / `WM_MOUSEHWHEEL` messages. | Calculates delta based on `pages` parameter. |
| `set_value` | UIA `ValuePattern.SetValue`. | Requires element to support the pattern. |

Sources: [apps/OpenComputerUseWindows/runtime.ps1:128-203](), [apps/OpenComputerUseWindows/runtime.ps1:205-215](), [docs/exec-plans/active/20260422-windows-computer-use-runtime.md:95-98]()

## Background vs. Foreground Policy

To maintain a "background" operation model, several potentially disruptive behaviors are gated behind environment variables [apps/OpenComputerUseWindows/main_test.go:77-90]().

**Background Action Logic**
```mermaid
flowchart TD
    Start["Action Request (e.g., SetFocus)"]
    CheckOptIn{"Check Env: OPEN_COMPUTER_USE_WINDOWS_ALLOW_FOCUS_ACTIONS"}
    
    CheckOptIn -- "Enabled (1/true)" --> Execute["Execute Win32 SetFocus / UIA SetFocus"]
    CheckOptIn -- "Disabled (Default)" --> Error["Return Error: Action requires explicit opt-in"]

    subgraph "Environment Variables"
        LAUNCH["OPEN_COMPUTER_USE_WINDOWS_ALLOW_APP_LAUNCH"]
        FOCUS["OPEN_COMPUTER_USE_WINDOWS_ALLOW_FOCUS_ACTIONS"]
        TEXT["OPEN_COMPUTER_USE_WINDOWS_ALLOW_UIA_TEXT_FALLBACK"]
    end
```
Sources: [apps/OpenComputerUseWindows/runtime.ps1:64-71](), [apps/OpenComputerUseWindows/main_test.go:77-90]()

## Build and Distribution

The Windows runtime is cross-compiled from the repository root using a dedicated Go build script [scripts/build-open-computer-use-windows.sh:1-72]().

*   **Target Architectures**: Supports `arm64` and `amd64` [scripts/build-open-computer-use-windows.sh:49-55]().
*   **NPM Integration**: The resulting `.exe` is bundled into the `open-computer-use` npm package. A Node.js launcher detects the `win32` platform and executes the appropriate binary from `dist/windows/[arch]/open-computer-use.exe` [docs/histories/2026-04/20260423-1151-add-cross-platform-npm-packages.md:9-11]().

## Current Limitations vs. macOS

| Feature | macOS Runtime | Windows Runtime (Experimental) |
| :--- | :--- | :--- |
| **Cursor System** | Full Visual Cursor Overlay (NSPanel) | No software cursor overlay [docs/exec-plans/active/20260422-windows-computer-use-runtime.md:18]() |
| **Permissions** | TCC (Accessibility/Screen Recording) | Standard user session permissions [docs/exec-plans/active/20260422-windows-computer-use-runtime.md:32-34]() |
| **Input Model** | Global AX events | Win32 Message / UIA Pattern hybrid |
| **Screenshots** | ScreenCaptureKit (High perf) | GDI/BitBlt (Basic implementation) |

Sources: [docs/exec-plans/active/20260422-windows-computer-use-runtime.md:5-20](), [docs/exec-plans/active/20260422-windows-computer-use-runtime.md:36-37]()

---

# Page: Visual Cursor System

# Visual Cursor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Package.swift](Package.swift)
- [apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift](apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift)
- [docs/histories/2026-04/20260420-2033-integrate-set-value-visual-cursor.md](docs/histories/2026-04/20260420-2033-integrate-set-value-visual-cursor.md)
- [experiments/CursorMotion/README.md](experiments/CursorMotion/README.md)
- [experiments/CursorMotion/Sources/CursorMotion/SynthesizedCursorGlyphView.swift](experiments/CursorMotion/Sources/CursorMotion/SynthesizedCursorGlyphView.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift)
- [scripts/run-tool-smoke-tests.sh](scripts/run-tool-smoke-tests.sh)

</details>



The **Visual Cursor System** provides a non-intrusive software-based cursor overlay that simulates natural human-like movement during automation tasks. Unlike standard hardware cursor jumps, this system renders a procedural or asset-based cursor glyph that follows complex motion paths, providing visual feedback and better alignment with GUI state expectations during `click` and `set_value` operations.

## Overview

The system is designed to bridge the gap between discrete tool calls (like "click at 100, 200") and the continuous visual experience of a user-driven interface. It integrates directly into the `ComputerUseService` to ensure that before an action is performed, the visual state of the cursor matches the intent of the agent.

### Key Components

| Component | Responsibility |
| :--- | :--- |
| **`SoftwareCursorOverlay`** | A high-level manager using an `NSPanel` to display the cursor across the screen without stealing focus. |
| **`ComputerUseService`** | The integration point that resolves pixel coordinates into `VisualCursorTarget` points and triggers motion. |
| **`CursorMotionModel`** | Calculates heading-driven paths (direct, turn, orbit, etc.) and applies spring physics for realistic acceleration. |
| **`SoftwareCursorGlyphRenderer`** | Handles the visual representation, including rotation, motion blur (fog), and click animations. |

### Architecture and Integration

The visual cursor is triggered primarily within `ComputerUseService.swift`. When a `click` or `set_value` tool is invoked, the service converts the target into a `VisualCursorTarget` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:6-9](). This target includes both the global AppKit point and the specific `targetWindowID` to ensure the overlay is ordered correctly in the window stack [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:63-76]().

The following diagram illustrates the flow from a tool request to the visual rendering:

**Visual Cursor Request Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Intent: 'Click the button'"]
    end

    subgraph "Code Entity Space"
        Dispatcher["ComputerUseToolDispatcher"]
        Service["ComputerUseService"]
        Overlay["SoftwareCursorOverlay (NSPanel)"]
        Renderer["SoftwareCursorGlyphRenderer"]
        
        Service -- "makeVisualCursorTarget()" --> Service
        Service -- "moveCursor(to:in:)" --> Overlay
        Overlay -- "draw(in:context:state:)" --> Renderer
    end

    User --> Dispatcher
    Dispatcher --> Service
```
Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:63-76](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:186-201](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:58-65]()

## Core Subsystems

### 1. Overlay Management
The system uses an `NSPanel`-based overlay managed by the `SoftwareCursorOverlay` enum [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:186](). It is enabled by default but can be toggled via the `OPEN_COMPUTER_USE_VISUAL_CURSOR` environment variable [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:27-33]().

### 2. Coordinate Transformation
Because macOS uses different coordinate systems for screen capture (Y-down) and AppKit window placement (Y-up), the system includes a robust mapping pipeline:
* **`VisualCursorScreenMapping`**: Stores the relationship between display bounds and AppKit frames [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:11-14]().
* **`screenStatePointToAppKitGlobalPoint`**: Converts coordinates to ensure the cursor appears exactly where the agent intended [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:29-44]().

### 3. Motion and Dynamics
The cursor does not simply move in a straight line. It utilizes a **Heading-Driven Motion Model** that selects from various path candidates (e.g., "turn", "brake", "orbit") based on the starting orientation and target destination.
* **Physics**: Uses a spring-based animator with a default response of `1.4` and damping fraction of `0.9` to mimic official computer-use behaviors.
* **Idle Behavior**: When not moving, the cursor performs a subtle "wobble" or rotation amplitude of `0.09` to remain visually "alive" [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:75-77]().

For details, see [SoftwareCursorOverlay and Motion Model](#4.1).

### 4. Glyph Rendering
The visual appearance of the cursor is handled by the `SoftwareCursorGlyphRenderer`. It supports:
* **Procedural Rendering**: Drawing the pointer and "fog" (motion blur) using Core Graphics [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:88-103]().
* **Asset Support**: Loading a reference 252x252 PNG asset for high-fidelity reproduction [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:44-50]().
* **Dynamics**: Adjusting rotation based on movement heading and scaling the "pulse" during clicks [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:111-124]().

For details, see [Cursor Glyph Rendering](#4.2).

## Experimental Labs
The project includes standalone "labs" for testing cursor behavior outside of the main automation runtime:
* **`experiments/CursorMotion`**: A SwiftUI-based lab for tuning arc sizes, spring constants, and path flow [experiments/CursorMotion/README.md:1-20]().
* **`experiments/StandaloneCursor`**: Focuses on direct Python-to-Swift reconstruction of reverse-engineered motion patterns.

For details, see [CursorMotion Experiments](#4.3).

## Data Flow and State
The cursor's state is encapsulated in `CursorVisualDynamicsState`, which tracks its position, rotation, and visual effects like fog opacity.

**Cursor State Transformation**
```mermaid
graph LR
    subgraph "Input"
        Target["VisualCursorTarget (CGPoint)"]
    end

    subgraph "Processing"
        Model["Motion Model (Spring Physics)"]
        Dynamics["CursorVisualDynamicsState"]
    end

    subgraph "Output"
        View["SoftwareCursorView"]
        Screen["macOS Screen Overlay"]
    end

    Target --> Model
    Model --> Dynamics
    Dynamics --> View
    View --> Screen
```
Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:191-195](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:5-12]()

---

## Child Pages
- [SoftwareCursorOverlay and Motion Model](#4.1)
- [Cursor Glyph Rendering](#4.2)
- [CursorMotion Experiments](#4.3)

---

# Page: SoftwareCursorOverlay and Motion Model

# SoftwareCursorOverlay and Motion Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift](apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift)
- [docs/histories/2026-04/20260417-2130-window-aware-cursor-path-selection.md](docs/histories/2026-04/20260417-2130-window-aware-cursor-path-selection.md)
- [docs/histories/2026-04/20260421-1211-align-cursor-initial-origin.md](docs/histories/2026-04/20260421-1211-align-cursor-initial-origin.md)
- [docs/histories/2026-04/20260422-1156-align-runtime-cursor-speed.md](docs/histories/2026-04/20260422-1156-align-runtime-cursor-speed.md)
- [docs/histories/2026-04/20260422-1638-shorten-visual-cursor-idle-timeout.md](docs/histories/2026-04/20260422-1638-shorten-visual-cursor-idle-timeout.md)
- [docs/histories/2026-04/20260422-1649-fix-visual-cursor-target-z-order.md](docs/histories/2026-04/20260422-1649-fix-visual-cursor-target-z-order.md)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/CursorMotionModel.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/CursorMotionModel.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift)
- [scripts/run-tool-smoke-tests.sh](scripts/run-tool-smoke-tests.sh)

</details>



The Visual Cursor System provides a high-fidelity software overlay that mimics the movement and appearance of a physical cursor during automation tasks. This system is primarily implemented within `OpenComputerUseKit` and is designed to provide visual feedback to users while the agent performs actions.

## SoftwareCursorOverlay (NSPanel)

The `SoftwareCursorOverlay` is the primary manager for the visual cursor on macOS. It utilizes a specialized `NSPanel` (subclassed as `CursorPanel`) to render a custom cursor glyph above the target application window.

### Key Characteristics
- **Window Class**: Uses an `NSPanel` with `.nonactivatingPanel` style mask to ensure it does not take focus from the target application [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:245-255]().
- **Z-Order Management**: The overlay maintains its position above the target application by calling `order(.above, relativeTo: targetWindow.windowID)` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:209-210](). It periodically reaffirms this order to prevent being covered if the user manually activates the target app [docs/histories/2026-04/20260422-1649-fix-visual-cursor-target-z-order.md:15-20]().
- **Coordinate System**: While window placement uses AppKit global coordinates (y-up), the internal motion model and glyph rendering interpret state using a y-down screen state, requiring a Y-axis multiplier of `-1` during state transitions [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:58-62]().

### Life Cycle and State Flow
The overlay transitions through several phases: `hidden`, `moving`, and `idle`.

| Phase | Description |
| :--- | :--- |
| **Hidden** | Initial state or after a 30s timeout [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:71-73](). |
| **Moving** | Active interpolation along a Bezier path toward a target point [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:216-217](). |
| **Idle** | A "wobble" animation state after reaching the target, keeping the cursor visible for context [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:111-121](). |

Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:1-200](), [docs/histories/2026-04/20260422-1638-shorten-visual-cursor-idle-timeout.md:15-20]()

## HeadingDrivenCursorMotionModel

The motion model generates human-like trajectories using Bezier curves and "path families." Instead of moving in a straight line, the system evaluates multiple candidate paths.

### Path Families
The `CursorMotionPath` generator creates various trajectories categorized by their behavior:
- **Direct**: A standard Bezier curve with minimal deviation.
- **Turn**: Paths designed for significant heading changes.
- **Brake**: Deceleration-focused curves.
- **Orbit/Launch**: More complex arcs used for long-distance travel.

### Best Motion Candidate Selection
When a movement is requested, the system generates a set of `CursorMotionCandidate` objects. The selection process involves:
1. **Window Awareness**: If a `windowID` is provided, the system performs a hit-test on the candidate path's control points and samples. Paths that stay within the target window's bounds are prioritized [docs/histories/2026-04/20260417-2130-window-aware-cursor-path-selection.md:15-21]().
2. **Scoring**: Candidates are scored based on "angle change energy" and total turn distance to ensure smooth, natural movement [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/CursorMotionModel.swift:189-198]().
3. **Conservative Fallback**: If all curved paths fail the window hit-test, the system falls back to a strict linear path [docs/histories/2026-04/20260417-2130-window-aware-cursor-path-selection.md:16-16]().

Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/CursorMotionModel.swift:10-187](), [docs/histories/2026-04/20260417-2130-window-aware-cursor-path-selection.md:1-27]()

## CursorMotionProgressAnimator

The animator controls the temporal progression along the chosen Bezier path using spring physics to achieve realistic acceleration and deceleration.

### Spring Physics Configuration
The system uses a specific spring configuration calibrated to match official computer-use behaviors:
- **Response**: `1.4`
- **Damping Fraction**: `0.9`
- **Duration**: The travel duration is calibrated to approximately `1.429s` (343/240) to align with endpoint-lock timing [docs/histories/2026-04/20260422-1156-align-runtime-cursor-speed.md:15-18]().

### Idle Wobble
Once the progress reaches the threshold, the cursor enters an `idle` state. This state applies a subtle sinusoidal rotation (wobble) to the cursor:
- **Amplitude**: `0.09` radians [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:75-77]().
- **Logic**: `sin(phase * 0.8) * amplitude` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:116-121]().

Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/CursorMotionModel.swift:205-215](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:71-121](), [docs/histories/2026-04/20260422-1156-align-runtime-cursor-speed.md:1-27]()

## Data Flow: Logic to Visuals

The following diagram illustrates how high-level motion requests are transformed into visual updates on screen.

### Motion Logic to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Move to Button'"]
        B["'Stay on Top'"]
        C["'Natural Arc'"]
    end

    subgraph "Code Entity Space (OpenComputerUseKit)"
        A --> D["ComputerUseService.moveCursor"]
        D --> E["SoftwareCursorOverlay.moveCursor"]
        E --> F["CursorMotionPath(start, end)"]
        F --> G["CursorMotionCandidate"]
        G --> H["bestMotionCandidate selection"]
        
        B --> I["SoftwareCursorOverlay.configureOrdering"]
        I --> J["NSPanel.order(.above, relativeTo:)"]
        
        C --> K["CursorMotionSpringConfiguration"]
        K --> L["CursorMotionProgressAnimator"]
    end

    subgraph "Rendering"
        L --> M["SoftwareCursorView.updateState"]
        M --> N["SoftwareCursorGlyphRenderer"]
    end
```
Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:201-230](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/CursorMotionModel.swift:189-215]()

## Turn-Ended Cleanup Hook

To ensure the environment is reset between automation turns, the system provides a cleanup mechanism triggered by a distributed notification.

- **Notification Name**: `com.qwenlm.opencomputeruse.turn-ended` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:135-135]().
- **Function**: `postOpenComputerUseTurnEndedNotification()` broadcasts the end of a sequence [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:137-144]().
- **Reset**: `resetOpenComputerUseVisualCursor()` clears the current panel, timers, and state, effectively hiding the cursor until the next interaction [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:147-149]().

### Sequence Execution and Cleanup
```mermaid
sequenceDiagram
    participant S as ComputerUseService
    participant O as SoftwareCursorOverlay
    participant N as DistributedNotificationCenter

    S->>O: moveCursor(to:point)
    O->>O: prepareWindowIfNeeded()
    O->>O: animate to target
    Note over O: Cursor stays in Idle (30s)
    
    S->>N: post(openComputerUseTurnEndedNotificationName)
    N-->>O: observe notification
    O->>O: reset()
    O->>O: panel.orderOut()
```
Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:135-149](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:201-210]()

---

# Page: Cursor Glyph Rendering

# Cursor Glyph Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Package.swift](Package.swift)
- [docs/histories/2026-04/20260419-2219-refresh-official-overlay-arrow-findings.md](docs/histories/2026-04/20260419-2219-refresh-official-overlay-arrow-findings.md)
- [docs/histories/2026-04/20260420-1828-fix-release-codesign-identity-resolution.md](docs/histories/2026-04/20260420-1828-fix-release-codesign-identity-resolution.md)
- [docs/histories/2026-04/20260420-2033-integrate-set-value-visual-cursor.md](docs/histories/2026-04/20260420-2033-integrate-set-value-visual-cursor.md)
- [docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-pointer-raw-crop.png](docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-pointer-raw-crop.png)
- [docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-window-252-center-crop.png](docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-window-252-center-crop.png)
- [docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-window-252.png](docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-window-252.png)
- [docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-window.png](docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-window.png)
- [experiments/CursorMotion/README.md](experiments/CursorMotion/README.md)
- [experiments/CursorMotion/Sources/CursorMotion/SynthesizedCursorGlyphView.swift](experiments/CursorMotion/Sources/CursorMotion/SynthesizedCursorGlyphView.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift)
- [scripts/render-synthesized-software-cursor.swift](scripts/render-synthesized-software-cursor.swift)

</details>



The software cursor system in Open Computer Use utilizes a sophisticated rendering pipeline to provide visual feedback that mimics the motion and interaction style of the original "computer-use" environment. This system is primarily implemented in the `SoftwareCursorGlyphRenderer` within `OpenComputerUseKit`.

## Overview

The rendering engine is responsible for drawing the cursor glyph, which consists of a central pointer and a surrounding "fog" or motion-blur effect. It supports two rendering modes:
1.  **Reference Image Rendering**: Uses an official 252×252 PNG asset captured from the target environment.
2.  **Procedural Rendering**: A high-fidelity fallback that draws the cursor using `CoreGraphics` paths and radial gradients when the asset is unavailable.

Sources: `[packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:58-103]()`, `[docs/histories/2026-04/20260420-2033-integrate-set-value-visual-cursor.md:45-50]()`

## SoftwareCursorGlyphRenderState

The visual state of the cursor is encapsulated in the `SoftwareCursorGlyphRenderState` struct. This state is updated every frame by the motion model and passed to the renderer.

| Property | Type | Description |
| :--- | :--- | :--- |
| `rotation` | `CGFloat` | The current heading/angle of the cursor. |
| `cursorBodyOffset` | `CGVector` | Translation of the main pointer body (used for motion compression). |
| `fogOffset` | `CGVector` | Translation of the trailing fog effect. |
| `fogOpacity` | `CGFloat` | Current transparency of the fog. |
| `fogScale` | `CGFloat` | Current size multiplier for the fog. |
| `clickProgress` | `CGFloat` | A value from 0.0 to 1.0 representing the click pulse animation state. |

### Coordinate Flip
Because the renderer uses AppKit/CoreGraphics, it must handle the Y-axis difference between the global screen space (Y-down) and the drawing context (Y-up). The `appKitDrawingState` computed property performs this transformation by negating the rotation and the Y-components of vectors.

Sources: `[packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:5-39]()`

## Rendering Logic Flow

The following diagram illustrates how the `SoftwareCursorGlyphRenderer` processes the state to produce the final visual output.

### Cursor Rendering Pipeline
```mermaid
graph TD
    A["SoftwareCursorGlyphRenderState"] --> B["appKitDrawingState (Coordinate Flip)"]
    B --> C{"Reference Image Available?"}
    
    C -- "Yes" --> D["drawReferenceImage(...)"]
    C -- "No" --> E["Procedural Path"]
    
    D --> D1["Apply Motion Compression"]
    D1 --> D2["Apply Pulse Scaling"]
    D2 --> D3["CGContext.draw(NSImage)"]
    
    E --> E1["drawFog(...)"]
    E --> E2["drawPointer(...)"]
    
    E1 --> E1_1["CGContext.drawRadialGradient"]
    E2 --> E2_1["NSBezierPath (Procedural Contour)"]
    E2_1 --> E2_2["Apply Pulse & Shadow"]
    E2_2 --> E2_3["CGContext.stroke/fill"]
```
Sources: `[packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:61-103]()`

## Visual Dynamics and Effects

### Rotation and Heading
The cursor's rotation follows the movement heading during active motion. When the cursor settles, it smoothly transitions back to a neutral "resting" angle and may perform a subtle "idle wobble" or angle oscillation.
*   **Neutral Heading**: Defined as `-(3 * CGFloat.pi / 4)`.
*   **Procedural Calibration**: The procedural contour is offset by `-96.5` degrees to align with the artwork's neutral axis.

### Fog (Motion Blur)
The "fog" is a multi-layered radial gradient that lags slightly behind the cursor body during movement to simulate motion blur.
*   **Outer Glow**: Uses colors like `calibratedRed: 0.38, green: 0.36, blue: 0.35` with variable opacity.
*   **Core Glow**: A tighter, fainter gradient centered on the fog anchor.
*   **Pulse Interaction**: The `clickProgress` expands the fog radius and increases its opacity slightly.

### Click Pulse Animation
When a click is triggered, the `clickProgress` value (driven by a spring or sine wave) causes:
1.  **Vertical Offset**: The pointer body shifts slightly on the Y-axis.
2.  **Scaling**: The pointer undergoes "compression" (shrinking on X, expanding on Y) to simulate a physical press.
3.  **Shadow**: The shadow blur radius increases as the "button" is pressed.

Sources: `[packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:41-56]()`, `[packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:130-184]()`, `[scripts/render-synthesized-software-cursor.swift:173-212]()`

## Asset vs. Procedural Fallback

The system prioritizes the official asset for maximum visual fidelity.

| Method | Implementation Detail |
| :--- | :--- |
| **Reference Asset** | `official-software-cursor-window-252.png`. A 252×252 PNG (126×126 points @2x). The anchor point is calibrated at `(60.35, 70.3)`. |
| **Procedural** | Draws a pointer using a custom `NSBezierPath`. The fill color is a dark gray (`0.38, 0.36, 0.35`) with a light gray stroke (`0.90`). |

### Component Association
```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["Cursor Tip"]
        N2["Motion Blur"]
        N3["Click Animation"]
    end

    subgraph "Code Entity Space"
        C1["SoftwareCursorGlyphMetrics.tipAnchor"]
        C2["SoftwareCursorGlyphRenderer.drawFog"]
        C3["SoftwareCursorGlyphRenderState.clickProgress"]
    end

    N1 --- C1
    N2 --- C2
    N3 --- C3
```
Sources: `[packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:41-51]()`, `[packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:105-128]()`, `[docs/histories/2026-04/20260419-2219-refresh-official-overlay-arrow-findings.md:19-20]()`

## Implementation Details

### Reference Image Drawing
When drawing the reference image, the renderer applies `motionCompression` based on the velocity (hypotenuse of `cursorBodyOffset`) and `pulseCompression` based on `clickProgress`.
*   **Motion Compression Limit**: Capped at `0.018`.
*   **Interpolation**: Set to `.high` to ensure the asset remains crisp during rotation and scaling.

### Procedural Pointer Path
The procedural pointer is drawn within a `21x21` rect. It includes a shadow with a blur radius of `3.2` points (scaled by pulse) and an alpha of `0.11`.

Sources: `[packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:105-128]()`, `[packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:186-215]()`

---

# Page: CursorMotion Experiments

# CursorMotion Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/exec-plans/active/20260418-standalone-cursor-lab.md](docs/exec-plans/active/20260418-standalone-cursor-lab.md)
- [docs/exec-plans/active/20260419-official-cursor-motion-reconstruction.md](docs/exec-plans/active/20260419-official-cursor-motion-reconstruction.md)
- [docs/exec-plans/active/20260420-cursor-slider-binary-investigation.md](docs/exec-plans/active/20260420-cursor-slider-binary-investigation.md)
- [docs/exec-plans/completed/20260419-overlay-official-cursor-motion-alignment.md](docs/exec-plans/completed/20260419-overlay-official-cursor-motion-alignment.md)
- [docs/exec-plans/completed/20260419-standalone-cursor-from-python-reconstruction.md](docs/exec-plans/completed/20260419-standalone-cursor-from-python-reconstruction.md)
- [docs/exec-plans/completed/20260419-visual-cursor-pose-dynamics-refactor.md](docs/exec-plans/completed/20260419-visual-cursor-pose-dynamics-refactor.md)
- [docs/histories/2026-04/20260418-1430-standalone-cursor-lab.md](docs/histories/2026-04/20260418-1430-standalone-cursor-lab.md)
- [docs/histories/2026-04/20260419-1333-add-binary-guided-cursor-motion-re-demo.md](docs/histories/2026-04/20260419-1333-add-binary-guided-cursor-motion-re-demo.md)
- [docs/histories/2026-04/20260419-2010-align-overlay-motion-with-official-model.md](docs/histories/2026-04/20260419-2010-align-overlay-motion-with-official-model.md)
- [docs/histories/2026-04/20260419-2300-add-standalone-cursor-from-python-reconstruction.md](docs/histories/2026-04/20260419-2300-add-standalone-cursor-from-python-reconstruction.md)
- [docs/histories/2026-04/20260420-1151-investigate-cursor-slider-binary-mapping.md](docs/histories/2026-04/20260420-1151-investigate-cursor-slider-binary-mapping.md)
- [docs/histories/2026-04/20260420-1238-confirm-official-overlay-trigger-matrix.md](docs/histories/2026-04/20260420-1238-confirm-official-overlay-trigger-matrix.md)
- [docs/histories/2026-04/20260420-1828-fix-hardened-runtime-for-notarization.md](docs/histories/2026-04/20260420-1828-fix-hardened-runtime-for-notarization.md)
- [docs/histories/2026-04/20260422-1705-build-warning-cleanup.md](docs/histories/2026-04/20260422-1705-build-warning-cleanup.md)
- [experiments/CursorMotion/Sources/CursorMotion/CursorMotionApp.swift](experiments/CursorMotion/Sources/CursorMotion/CursorMotionApp.swift)
- [experiments/StandaloneCursor/README.md](experiments/StandaloneCursor/README.md)
- [experiments/StandaloneCursor/Sources/StandaloneCursor/StandaloneCursorApp.swift](experiments/StandaloneCursor/Sources/StandaloneCursor/StandaloneCursorApp.swift)
- [experiments/StandaloneCursor/Sources/StandaloneCursor/StandaloneCursorRootView.swift](experiments/StandaloneCursor/Sources/StandaloneCursor/StandaloneCursorRootView.swift)
- [experiments/StandaloneCursor/Sources/StandaloneCursorSupport/StandaloneCursorModel.swift](experiments/StandaloneCursor/Sources/StandaloneCursorSupport/StandaloneCursorModel.swift)
- [experiments/StandaloneCursor/Tests/StandaloneCursorSupportTests/StandaloneCursorSupportTests.swift](experiments/StandaloneCursor/Tests/StandaloneCursorSupportTests/StandaloneCursorSupportTests.swift)
- [scripts/build-cursor-motion-dmg.sh](scripts/build-cursor-motion-dmg.sh)
- [scripts/cursor-motion-re/README.md](scripts/cursor-motion-re/README.md)
- [scripts/cursor-motion-re/official_cursor_motion.py](scripts/cursor-motion-re/official_cursor_motion.py)
- [scripts/cursor-motion-re/reconstruct_cursor_motion.py](scripts/cursor-motion-re/reconstruct_cursor_motion.py)

</details>



The CursorMotion experiments represent a dedicated research and development laboratory within the Open Computer Use project. These labs are decoupled from the production `OpenComputerUseKit` runtime to allow for high-fidelity simulation, parameter tuning, and reverse-engineering of official cursor motion models without destabilizing the main MCP tool execution pipeline [docs/exec-plans/active/20260418-standalone-cursor-lab.md:3-17]().

## 1. Overview and Purpose

The experimentation suite is divided into two primary tracks:
1.  **CursorMotion Lab**: A SwiftUI-based interactive environment for real-time parameter tuning (e.g., Spring response, Arc size) and visual debugging [experiments/CursorMotion/Sources/CursorMotion/CursorLabRootView.swift:1-50]().
2.  **StandaloneCursor / RE Scripts**: A set of Python and Swift utilities focused on the direct "lift" of logic from official binary analysis, including candidate path generation and `VelocityVerlet` simulation [scripts/cursor-motion-re/README.md:1-10]().

### Laboratory Data Flow
The following diagram illustrates how reverse-engineering insights flow from binary analysis into the experimental labs and eventually inform the production runtime.

**Figure 1: Knowledge Transfer Pipeline**
```mermaid
graph TD
    subgraph "Reverse Engineering Space"
        A["SkyComputerUseService (Binary)"] -- "otool / llvm-objdump" --> B["scripts/cursor-motion-re/"]
        B -- "official_cursor_motion.py" --> C["Binary-Lifted Constants"]
    end

    subgraph "Experimental Space"
        C -- "Direct Reconstruction" --> D["experiments/StandaloneCursor/"]
        C -- "Inferred Parameters" --> E["experiments/CursorMotion/"]
        E -- "Slider Tuning" --> F["CursorLabRootView"]
    end

    subgraph "Production Space"
        F -- "Validated Model" --> G["SoftwareCursorOverlay (OpenComputerUseKit)"]
        D -- "Validated Logic" --> G
    end

    style F stroke-width:2px
    style G stroke-width:2px
```
Sources: [docs/exec-plans/active/20260418-standalone-cursor-lab.md:91-110](), [docs/histories/2026-04/20260419-1333-add-binary-guided-cursor-motion-re-demo.md:11-25]()

---

## 2. CursorMotion Lab (CursorLabRootView)

The `CursorMotion` target provides a GUI for adjusting the motion model. It uses a `HeadingDrivenCursorMotionModel` to generate candidate paths (Direct, Arched, Turn, Brake, Launch) and selects the best candidate based on start/end heading alignment [docs/exec-plans/active/20260418-standalone-cursor-lab.md:59-67]().

### 2.1 Slider Parameters
The `CursorLabRootView` exposes five primary sliders that map to the underlying geometry and timing engines [docs/exec-plans/active/20260418-standalone-cursor-lab.md:77-81]():

| Parameter | Code Mapping | Functional Impact |
| :--- | :--- | :--- |
| **START HANDLE** | `startControl` / `startExtent` | Adjusts the guide reach and normal bias of the initial path segment. |
| **END HANDLE** | `endControl` / `endExtent` | Adjusts the guide reach and normal bias of the terminal path segment. |
| **ARC SIZE** | `arcHeight` / `curveScale` | Controls the lateral offset of cubic Bezier control points; influences "arched" family preference. |
| **ARC FLOW** | `arcPhase` / `cubicBias` | Shifts the peak of the arc toward the start or end of the chord. |
| **SPRING** | `response` / `dampingFraction` | Maps to `VelocityVerlet` parameters; controls total travel duration and "snap" feel. |

Sources: [docs/exec-plans/active/20260418-standalone-cursor-lab.md:77-81](), [docs/exec-plans/active/20260420-cursor-slider-binary-investigation.md:1-15]()

---

## 3. StandaloneCursor and RE Scripts

The `StandaloneCursor` and `cursor-motion-re` scripts focus on mathematical accuracy relative to the official `SkyComputerUseService` binary.

### 3.1 Reverse Engineering (RE) Scripts
The Python scripts in `scripts/cursor-motion-re/` perform Mach-O section parsing to extract Swift field metadata and constants [scripts/cursor-motion-re/official_cursor_motion.py:29-71]().

*   **Key Functionality**:
    *   **Candidate Generation**: Reconstructs the 20 candidate paths (2 base, 18 arched) using constants extracted from binary offset `0x10005fd98` [docs/exec-plans/active/20260419-official-cursor-motion-reconstruction.md:70-73]().
    *   **Scoring Engine**: Implements the official score formula: `320 * excessLengthRatio + 140 * angleEnergy + 180 * maxAngle + 18 * totalTurn + 45 * outOfBounds` [docs/exec-plans/active/20260419-official-cursor-motion-reconstruction.md:72]().
    *   **Timing Simulation**: Implements `VelocityVerletSimulation` with a fixed `dt=1/240` and `response=1.4` [scripts/cursor-motion-re/official_cursor_motion.py:65]().

### 3.2 StandaloneCursor Implementation
The `StandaloneCursor` Swift target is a direct port of the Python reconstruction, ensuring the Swift runtime can execute the exact mathematical model discovered during RE [docs/histories/2026-04/20260419-2300-add-standalone-cursor-from-python-reconstruction.md:1-15]().

**Figure 2: StandaloneCursor Class Relationships**
```mermaid
classDiagram
    class "StandaloneCursorModel" {
        +generateCandidates(start, end)
        +scoreCandidate(path)
        +selectBest(candidates)
    }
    class "VelocityVerletSimulation" {
        +stiffness: Double
        +drag: Double
        +update(dt)
    }
    class "CursorMotionPath" {
        +segments: List~Segment~
        +sample(progress)
    }
    
    "StandaloneCursorModel" ..> "CursorMotionPath" : Creates
    "StandaloneCursorModel" ..> "VelocityVerletSimulation" : Drives progress
```
Sources: [docs/histories/2026-04/20260419-1333-add-binary-guided-cursor-motion-re-demo.md:16-22](), [scripts/cursor-motion-re/README.md:62-81]()

---

## 4. Visual Dynamics and Rendering

The experiments introduced a "dual-layer" motion model that was eventually backported to production [docs/exec-plans/completed/20260419-visual-cursor-pose-dynamics-refactor.md:1-6]():
1.  **Path Layer**: Provides the `currentInterpolatedOrigin` (the target coordinate) [docs/exec-plans/completed/20260419-visual-cursor-pose-dynamics-refactor.md:31]().
2.  **Visual Dynamics Layer**: A separate simulation that handles velocity-driven "fog" effects, body lag, and rotation [docs/exec-plans/completed/20260419-visual-cursor-pose-dynamics-refactor.md:74-76]().

### Rendering Pipeline
The labs use a `SynthesizedCursorGlyphView` which supports both the official 252x252 PNG asset and a procedural fallback [docs/exec-plans/active/20260418-standalone-cursor-lab.md:68-75]().

*   **Coordinate Flip**: The glyph renderer performs a y-down (SwiftUI) to y-up (AppKit) conversion for angle and offset calculations to prevent vertical mirroring of the cursor during motion [docs/exec-plans/active/20260418-standalone-cursor-lab.md:76]().
*   **Anchor Point**: The cursor is driven by its "tip-anchor" rather than the image center to ensure precise alignment with the motion sample points [docs/exec-plans/active/20260418-standalone-cursor-lab.md:62]().

Sources: [docs/exec-plans/active/20260418-standalone-cursor-lab.md:62-76](), [docs/exec-plans/completed/20260419-visual-cursor-pose-dynamics-refactor.md:74-76]()

---

## 5. Build and Distribution

The `CursorMotion` lab can be built as a standalone macOS `.app` and packaged into a DMG for distribution [scripts/build-cursor-motion-dmg.sh:1-25]().

*   **Build Script**: `scripts/build-cursor-motion-dmg.sh` handles universal binary creation (arm64/x86_64) via `lipo` [scripts/build-cursor-motion-dmg.sh:233-245]().
*   **Code Signing**: Requires `--options runtime` (Hardened Runtime) for successful Apple notarization [docs/histories/2026-04/20260420-1828-fix-hardened-runtime-for-notarization.md:15-17]().
*   **Asset Management**: The build script ensures the official `official-software-cursor-window-252.png` is copied into the app bundle's `Resources` directory [scripts/build-cursor-motion-dmg.sh:219-223]().

Sources: [scripts/build-cursor-motion-dmg.sh:1-245](), [docs/histories/2026-04/20260420-1828-fix-hardened-runtime-for-notarization.md:1-20]()

---

# Page: Testing and Quality

# Testing and Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/QUALITY_SCORE.md](docs/QUALITY_SCORE.md)
- [docs/RELIABILITY.md](docs/RELIABILITY.md)
- [docs/SECURITY.md](docs/SECURITY.md)
- [docs/exec-plans/active/20260417-official-tool-alignment.md](docs/exec-plans/active/20260417-official-tool-alignment.md)
- [docs/histories/2026-04/20260421-1624-document-official-computer-use-sender-auth.md](docs/histories/2026-04/20260421-1624-document-official-computer-use-sender-auth.md)
- [docs/histories/2026-05/20260507-1534-shrink-denylist-to-password-managers.md](docs/histories/2026-05/20260507-1534-shrink-denylist-to-password-managers.md)
- [packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift](packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift)
- [scripts/ci.sh](scripts/ci.sh)

</details>



This page provides a high-level overview of the testing strategy and quality standards for the Open Computer Use project. The system employs a multi-layered approach to ensure reliability across macOS, Windows, and Linux runtimes, ranging from standard unit tests to end-to-end smoke suites using a dedicated fixture application.

## Testing Strategy Overview

The testing architecture is designed to validate the 9 core Computer Use tools while managing the complexities of GUI automation and system permissions.

| Component | Purpose | Key Entities |
| :--- | :--- | :--- |
| **Unit Tests** | Logic verification for CLI parsing and image processing. | `OpenComputerUseKitTests` [packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift:6-127]() |
| **Smoke Suite** | End-to-end tool validation against a controlled GUI environment. | `OpenComputerUseSmokeSuite` [docs/ARCHITECTURE.md:11-12]() |
| **Fixture App** | A predictable GUI target for automation testing. | `OpenComputerUseFixture` [docs/ARCHITECTURE.md:9-10]() |
| **Platform CI** | Cross-platform build and basic test verification. | `scripts/ci.sh` [scripts/ci.sh:1-30]() |

### Quality to Code Mapping

The following diagram illustrates how quality concepts map to specific code entities and scripts within the repository.

**Quality System Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["End-to-End Validation"]
        B["Permission Diagnostics"]
        C["Tool Logic Tests"]
        D["Cross-Platform Gate"]
    end

    subgraph "Code Entity Space"
        A1["OpenComputerUseSmokeSuite"]
        A2["run-tool-smoke-tests.sh"]
        B1["open-computer-use doctor"]
        C1["OpenComputerUseKitTests.swift"]
        D1["scripts/ci.sh"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    C --> C1
    D --> D1
```
Sources: [docs/ARCHITECTURE.md:11-12](), [docs/RELIABILITY.md:5-12](), [scripts/ci.sh:1-30]()

## Smoke Suite and Fixture App

The primary method for verifying the 9-tool surface is the **Smoke Suite**. It operates by launching the `OpenComputerUseFixture` app and executing a sequence of JSON-RPC calls via a real MCP client.

*   **Fixture Application**: Provides a low-risk environment for clicking, typing, and dragging without affecting the user's actual desktop state [docs/ARCHITECTURE.md:9-10]().
*   **Sequence Execution**: The suite tests the full tool lifecycle, including app discovery, indexed clicking, coordinate-based actions, and `set_value` [docs/ARCHITECTURE.md:67-68]().
*   **Visual Cursor Verification**: Includes assertions for the software cursor motion model, ensuring it anchors correctly and exhibits the expected "wobble" during idle states [docs/ARCHITECTURE.md:12-12]().

For details, see [Smoke Suite and Fixture App](#5.1).

## Reliability and Safety Policies

Quality is measured through a structured **QUALITY_SCORE** matrix that evaluates product surface, runtime stability, and observability [docs/QUALITY_SCORE.md:12-21]().

### Reliability Baseline
The project maintains a strict "minimum verification line" that includes:
1.  Successful `swift build` and `swift test` [docs/RELIABILITY.md:5-6]().
2.  Passing the end-to-end smoke tests via `run-tool-smoke-tests.sh` [docs/RELIABILITY.md:7-7]().
3.  Successful Go test execution for Linux and Windows runtimes [scripts/ci.sh:19-28]().

### Security and Safety
The system implements a `AppSafetyPolicy` that includes a denylist for password managers (e.g., 1Password, Bitwarden) to prevent automated interaction with sensitive credentials [docs/SECURITY.md:19-21](). Additionally, the macOS runtime utilizes a proxy mechanism to ensure all automation occurs within the security context of the `.app` bundle rather than the terminal [docs/ARCHITECTURE.md:42-43]().

**Safety and Reliability Pipeline**
```mermaid
graph LR
    subgraph "Safety Checks"
        P1["AppSafetyPolicy"]
        P2["Bundle Denylist"]
    end

    subgraph "Reliability Checks"
        R1["doctor command"]
        R2["snapshot command"]
        R3["Smoke Suite"]
    end

    subgraph "Core Service"
        S1["ComputerUseService"]
    end

    P1 --> S1
    P2 --> S1
    S1 --> R1
    S1 --> R2
    S1 --> R3
```
Sources: [docs/SECURITY.md:19-21](), [docs/RELIABILITY.md:10-12](), [docs/ARCHITECTURE.md:63-63]()

For details, see [Reliability, Security, and Safety Policies](#5.2).

## Diagnostic Tools

The project provides built-in CLI commands for local troubleshooting:
*   `open-computer-use doctor`: Verifies system permissions and triggers the onboarding UI if necessary [docs/RELIABILITY.md:23-23]().
*   `open-computer-use snapshot <app>`: Captures the current AX tree and screenshot to diagnose transport or rendering issues [docs/RELIABILITY.md:25-25]().
*   `open-computer-use list-apps`: Confirms app discovery and Spotlight metadata availability [docs/RELIABILITY.md:24-24]().

Sources: [packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift:6-127](), [docs/ARCHITECTURE.md:1-73](), [docs/RELIABILITY.md:1-36](), [docs/QUALITY_SCORE.md:1-21](), [docs/SECURITY.md:1-40](), [docs/exec-plans/active/20260417-official-tool-alignment.md:1-81](), [scripts/ci.sh:1-31](), [docs/histories/2026-05/20260507-1534-shrink-denylist-to-password-managers.md:1-30](), [docs/histories/2026-04/20260421-1624-document-official-computer-use-sender-auth.md:1-34]()

---

# Page: Smoke Suite and Fixture App

# Smoke Suite and Fixture App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift](apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift)
- [apps/OpenComputerUseLinux/main.go](apps/OpenComputerUseLinux/main.go)
- [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift](apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift)
- [apps/OpenComputerUseWindows/main.go](apps/OpenComputerUseWindows/main.go)
- [docs/histories/2026-05/20260507-1945-local-validation-before-release.md](docs/histories/2026-05/20260507-1945-local-validation-before-release.md)
- [docs/histories/2026-05/20260508-1203-release-0.1.47.md](docs/histories/2026-05/20260508-1203-release-0.1.47.md)
- [docs/releases/feature-release-notes.md](docs/releases/feature-release-notes.md)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift)
- [scripts/run-tool-smoke-tests.sh](scripts/run-tool-smoke-tests.sh)

</details>



The **OpenComputerUseSmokeSuite** is an end-to-end (E2E) testing framework designed to verify the functional integrity of the Computer Use tools across different platform runtimes. It utilizes a dedicated **OpenComputerUseFixture** app to provide a deterministic UI environment for validating tool actions such as clicking, typing, scrolling, and dragging without impacting the user's actual workspace.

## OpenComputerUseSmokeSuite

The smoke suite is a Swift-based command-line tool that acts as a Model Context Protocol (MCP) client. It spawns the `OpenComputerUse` server process and communicates via JSON-RPC 2.0 over standard I/O to execute a sequence of automation tasks [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift:12-32]().

### MCPClient Implementation
The `MCPClient` class encapsulates the JSON-RPC lifecycle, including process management and message serialization [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift:12-151]().

| Method | Description |
| :--- | :--- |
| `initialize()` | Sends the `initialize` request and `notifications/initialized` notification [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift:34-45](). |
| `listTools()` | Calls `tools/list` to verify the availability of all 9 tools [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift:47-50](). |
| `callTool(_:arguments:)` | Executes a tool and extracts text content from the `tool/call` response [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift:52-73](). |
| `readResponse(expectedID:)` | Synchronously reads stdout with a 20-second timeout to match IDs [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift:109-145](). |

### The 10-Step Smoke Sequence
The `runFullSmoke` function executes a rigorous sequence to ensure the entire toolchain is operational [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift:190-280]():

1.  **list_apps**: Verifies the fixture app is discoverable.
2.  **get_app_state**: Retrieves the initial accessibility tree and element indices.
3.  **click (indexed)**: Performs a semantic click on the "Increment Counter" button.
4.  **click (coordinate)**: Performs a fallback click using raw X/Y coordinates derived from the snapshot.
5.  **perform_secondary_action**: Executes platform-specific actions (e.g., `Raise`).
6.  **set_value**: Directly sets the value of an accessibility-settable text field.
7.  **type_text**: Simulates keyboard input into a focused field.
8.  **press_key**: Sends specific key codes (e.g., `Enter`, `Tab`).
9.  **scroll**: Tests vertical scrolling within a scroll view.
10. **drag**: Validates mouse drag operations between two coordinates.

**Sources:** [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift:12-280]()

## OpenComputerUseFixture

The fixture app is a native macOS application (LSUIElement) that presents a standardized UI for testing [apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift:79-121](). It can run in **headless mode** (default in CI) to prevent window stealing during automated tests [docs/releases/feature-release-notes.md:11-11]().

### UI Components and Testing Hooks
The fixture exposes specific elements with stable `accessibilityIdentifier` values to allow the smoke suite to find them reliably [apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift:130-170]():

*   **fixture-increment**: A button that increments a counter.
*   **fixture-input**: A text field for `set_value` and `type_text` validation.
*   **fixture-key-capture**: A custom `KeyCaptureView` that logs `press_key` events [apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift:7-44]().
*   **fixture-scroll-view**: An `NSScrollView` for testing scroll offsets [apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift:149-150]().
*   **fixture-drag-pad**: A `DragPadView` that records start and end coordinates of drag operations [apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift:47-76]().

### FixtureBridge
The fixture communicates its internal state back to the smoke suite via a shared state file and uses `DistributedNotificationCenter` to listen for system-wide "turn-ended" events [apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift:101-102](). When a tool execution finishes, the suite can signal the fixture to reset or update its exported state.

**Sources:** [apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift:7-170](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:135-144]()

## Data Flow and Orchestration

The following diagram illustrates the relationship between the Smoke Suite, the MCP Server, and the Fixture App.

### Smoke Suite Execution Flow
```mermaid
sequenceDiagram
    participant S as OpenComputerUseSmokeSuite
    participant M as OpenComputerUse (MCP Server)
    participant F as OpenComputerUseFixture
    participant K as OpenComputerUseKit

    S->>F: spawn process (headless)
    S->>M: spawn process (mcp mode)
    S->>M: JSON-RPC: initialize
    S->>M: JSON-RPC: tools/call ("get_app_state")
    M->>K: SnapshotBuilder.build(appName: "OpenComputerUseFixture")
    K->>F: AX Tree Traversal
    F-->>K: AX Elements (fixture-increment, etc.)
    K-->>M: AppSnapshot (JSON)
    M-->>S: JSON-RPC Result (Tree + Index)
    S->>M: JSON-RPC: tools/call ("click", index: 1)
    M->>K: ComputerUseService.click(elementIndex: 1)
    K->>F: AXPress Action
    F->>F: increment counter
    S->>K: DistributedNotificationCenter.post("turn-ended")
    K->>F: Reset/Cleanup UI state
```
**Sources:** [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift:157-196](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:173-189](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:137-144]()

## Execution and Automation

Tests are typically executed via the `run-tool-smoke-tests.sh` script, which builds the project and runs the suite in two passes: one for standard tool verification and one specifically for visual cursor idle behavior [scripts/run-tool-smoke-tests.sh:1-12]().

### Key Environment Variables
| Variable | Impact |
| :--- | :--- |
| `OPEN_COMPUTER_USE_VISUAL_CURSOR` | Set to `0` to disable the software cursor overlay during functional tests [scripts/run-tool-smoke-tests.sh:10-10](). |
| `OPEN_COMPUTER_USE_ALLOW_GLOBAL_POINTER_FALLBACKS` | Controls whether the suite can move the physical system cursor [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:112-121](). |

### Smoke Suite Components
```mermaid
graph TD
    subgraph "Smoke Suite Binary"
        Main["main.swift"]
        Client["MCPClient (JSON-RPC)"]
        Seq["runFullSmoke sequence"]
    end

    subgraph "Target Environment"
        Server["OpenComputerUse (Server)"]
        Fixture["OpenComputerUseFixture (App)"]
    end

    Main --> Client
    Main --> Seq
    Seq -->|tools/call| Client
    Client <-->|stdio| Server
    Server -->|AX API| Fixture
    Seq -.->|DistributedNotification| Fixture
```
**Sources:** [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift:157-164](), [scripts/run-tool-smoke-tests.sh:9-11](), [apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift:101-102]()

---

# Page: Reliability, Security, and Safety Policies

# Reliability, Security, and Safety Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/tool-comparisons/20260417-focus-behavior/README.md](artifacts/tool-comparisons/20260417-focus-behavior/README.md)
- [artifacts/tool-comparisons/20260417-focus-behavior/computer-use/get_app_state-activity-monitor.json](artifacts/tool-comparisons/20260417-focus-behavior/computer-use/get_app_state-activity-monitor.json)
- [artifacts/tool-comparisons/20260417-focus-behavior/open-codex-computer-use/click-activity-monitor-coordinate.json](artifacts/tool-comparisons/20260417-focus-behavior/open-codex-computer-use/click-activity-monitor-coordinate.json)
- [artifacts/tool-comparisons/20260417-focus-behavior/open-codex-computer-use/get_app_state-activity-monitor.json](artifacts/tool-comparisons/20260417-focus-behavior/open-codex-computer-use/get_app_state-activity-monitor.json)
- [docs/QUALITY_SCORE.md](docs/QUALITY_SCORE.md)
- [docs/RELIABILITY.md](docs/RELIABILITY.md)
- [docs/SECURITY.md](docs/SECURITY.md)
- [docs/exec-plans/active/20260417-official-tool-alignment.md](docs/exec-plans/active/20260417-official-tool-alignment.md)
- [docs/exec-plans/completed/20260417-nonintrusive-computer-use.md](docs/exec-plans/completed/20260417-nonintrusive-computer-use.md)
- [docs/histories/2026-04/20260421-1624-document-official-computer-use-sender-auth.md](docs/histories/2026-04/20260421-1624-document-official-computer-use-sender-auth.md)
- [docs/histories/2026-05/20260507-1534-shrink-denylist-to-password-managers.md](docs/histories/2026-05/20260507-1534-shrink-denylist-to-password-managers.md)
- [scripts/ci.sh](scripts/ci.sh)

</details>



This page outlines the reliability baselines, security constraints, and safety policies governing the Open Computer Use system. It defines how the system ensures stable operation across platforms, protects sensitive user data (such as passwords), and maintains a secure communication channel between the MCP host and the automation runtimes.

## Reliability Baseline and Diagnostics

The project maintains a strict reliability baseline to ensure that changes do not regress core automation capabilities. Reliability is verified through a tiered testing and diagnostic strategy.

### Minimum Verification Line
Before any release or significant merge, the following suite must pass:
*   **Build & Unit Tests:** Successful execution of `swift build` and `swift test` [docs/RELIABILITY.md:5-6]().
*   **End-to-End Smoke Suite:** Running `./scripts/run-tool-smoke-tests.sh` to verify all 9 tools against the fixture app [docs/RELIABILITY.md:7]().
*   **Linux Runtime Validation:** Specific Go tests and build scripts for the Linux environment [docs/RELIABILITY.md:8]().

### Troubleshooting Workflow
When failures occur, developers and users should follow a standardized diagnostic order:
1.  **Permission Check:** Run `open-computer-use doctor`. This tool verifies TCC (Accessibility/Screen Recording) status and can trigger the `.app` agent to show onboarding windows [docs/RELIABILITY.md:23]().
2.  **Discovery Check:** Use `open-computer-use list-apps` to ensure the target application is visible to the system [docs/RELIABILITY.md:24]().
3.  **Snapshot Analysis:** Run `open-computer-use snapshot <app>` to determine if the issue lies in the transport layer, the Accessibility (AX) tree traversal, or action execution [docs/RELIABILITY.md:25]().
4.  **Baseline Verification:** Execute the smoke suite against the internal fixture app to isolate system-specific issues from application-specific ones [docs/RELIABILITY.md:26]().

### Diagnostic Data Flow
The following diagram illustrates the flow of diagnostic information from the system to the developer via the CLI.

**Title: Diagnostic Information Pipeline**
```mermaid
graph TD
    subgraph "System_Environment"
        "TCC.db"["TCC Permissions DB"]
        "AXTree"["macOS/Linux AX Tree"]
        "LS"["LaunchServices / RunningApps"]
    end

    subgraph "OpenComputerUse_CLI"
        "doctor"["open-computer-use doctor"]
        "snapshot"["open-computer-use snapshot"]
        "list_apps"["open-computer-use list-apps"]
    end

    "doctor" --> "TCC.db"
    "snapshot" --> "AXTree"
    "list_apps" --> "LS"

    "doctor" -- "Trigger Onboarding" --> "AppAgent"["Open Computer Use.app"]
    "snapshot" -- "JSON/Image Output" --> "User"["Developer/CI"]
```
Sources: [docs/RELIABILITY.md:9-28](), [docs/SECURITY.md:7-8]()

---

## Security Model and Transport

Open Computer Use adheres to a "Local-Only" security model, ensuring that automation capabilities are not exposed to external networks.

### Transport Security
*   **Local Stdio:** The primary interface for MCP hosts is `stdio`. There are no listening TCP or HTTP ports [docs/SECURITY.md:5]().
*   **Unix Domain Sockets:** On macOS, the CLI communicates with the `.app` agent via a Unix domain socket located in the user's temporary directory. This socket is restricted to current user read/write access [docs/SECURITY.md:5]().
*   **Process Isolation:** By forwarding requests to a signed `.app` agent via `LaunchServices`, the system avoids requiring broad TCC permissions for the terminal or Node.js process [docs/SECURITY.md:7]().

### Data Handling
*   **In-Memory Screenshots:** Screenshots are typically encoded as PNGs in memory and transmitted as MCP `image` blocks. They are not persisted to disk by default [docs/SECURITY.md:12]().
*   **No Third-Party Uploads:** The codebase does not introduce third-party services; no AX trees, screenshots, or keystrokes are uploaded to external servers [docs/SECURITY.md:15]().

Sources: [docs/SECURITY.md:1-16]()

---

## Safety Policies and Denylists

The system implements safety boundaries to prevent unauthorized or accidental access to highly sensitive applications, specifically password managers.

### AppSafetyPolicy Denylist
The `AppSafetyPolicy` (implemented in `AppDiscovery.swift`) maintains a hardcoded denylist of password managers. Any `get_app_state` or action call targeting these apps results in a `safety denial` [docs/SECURITY.md:19-22]().

| Category | Blocked Applications |
| :--- | :--- |
| **Password Managers** | 1Password, Bitwarden, Dashlane, LastPass, NordPass, Proton Pass |
| **Permitted (Removed)** | Chrome, iTerm2, Atlas, System Components (e.g., SecurityAgent) |

*   **Behavior:** When an app is in the denylist, the system returns a result similar to `not allowed to use the app '<bundle-id>'` [docs/exec-plans/active/20260417-official-tool-alignment.md:78]().
*   **Discovery:** These applications are also excluded from the default results of `list_apps` to prevent discovery by the agent [docs/SECURITY.md:22]().

### FixtureBridge Scope
The `FixtureBridge` is a specialized communication channel used for deterministic testing.
*   **Constraint:** It is strictly for the internal fixture app and must not be used to provide capabilities for real-world applications [docs/SECURITY.md:36-37]().

Sources: [docs/SECURITY.md:19-38](), [docs/histories/2026-05/20260507-1534-shrink-denylist-to-password-managers.md:15-21](), [docs/exec-plans/active/20260417-official-tool-alignment.md:78-80]()

---

## Quality Matrix (QUALITY_SCORE)

The project uses a `QUALITY_SCORE.md` matrix to track the maturity of various subsystems.

| Area | Score | Current Status |
| :--- | :--- | :--- |
| **Product Surface** | B | 9 tools aligned with official schema; default app mode onboarding implemented [docs/QUALITY_SCORE.md:14](). |
| **Security** | B | Local-only stdio, TCC boundaries, and password manager denylist active [docs/QUALITY_SCORE.md:20](). |
| **Testing** | B | `swift test` + smoke suite covering 9 tools; focus-stealing regression samples collected [docs/QUALITY_SCORE.md:18](). |
| **Windows/Linux** | C | Experimental Go runtimes; functional tool calls but lacks full installer/signing stability [docs/QUALITY_SCORE.md:15-16](). |
| **Observability** | C | Basic `doctor` and `snapshot` tools exist; needs unified logging levels [docs/QUALITY_SCORE.md:19](). |

### Focus Behavior and Non-Intrusiveness
A key quality metric is the "Non-Intrusive" behavior. The system strives to perform actions without stealing focus or moving the physical cursor unless necessary.
*   **Strategy:** `get_app_state` does not activate the target app. Clicks prioritize AX actions/hit-testing over global HID events [docs/exec-plans/completed/20260417-nonintrusive-computer-use.md:67]().
*   **Verification:** Comparison samples are stored in `artifacts/tool-comparisons/` to verify that `frontmost_app` remains unchanged during state inspection [artifacts/tool-comparisons/20260417-focus-behavior/open-codex-computer-use/get_app_state-activity-monitor.json:27]().

**Title: Security and Safety Logic Flow**
```mermaid
graph TD
    "ToolCall"["MCP Tool Call (e.g., click)"] --> "AppSafetyPolicy"["AppSafetyPolicy (AppDiscovery.swift)"]
    
    subgraph "Safety_Check"
        "AppSafetyPolicy" -- "Is in Denylist?" --> "Deny"["Return Safety Denial Error"]
        "AppSafetyPolicy" -- "Is Allowed?" --> "Permit"["Proceed to ComputerUseService"]
    end

    "Permit" --> "FocusCheck"["Non-Intrusive Logic (ComputerUseService.swift)"]
    
    subgraph "Execution_Strategy"
        "FocusCheck" -- "Action Type" --> "AXAction"["AXUIElementPerformAction"]
        "FocusCheck" -- "Fallback" --> "HID"["CGEvent.post (Global HID)"]
    end
```
Sources: [docs/exec-plans/completed/20260417-nonintrusive-computer-use.md:67](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AppDiscovery.swift:1-100](), [docs/SECURITY.md:19-23]()

---

# Page: Build, Release, and Distribution

# Build, Release, and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/CICD.md](docs/CICD.md)
- [docs/histories/2026-04/20260417-2218-fix-npm-auth-mode-selection.md](docs/histories/2026-04/20260417-2218-fix-npm-auth-mode-selection.md)
- [docs/histories/2026-04/20260422-1205-harden-npm-release-retry.md](docs/histories/2026-04/20260422-1205-harden-npm-release-retry.md)
- [docs/releases/RELEASE_GUIDE.md](docs/releases/RELEASE_GUIDE.md)
- [scripts/build-open-computer-use-app.sh](scripts/build-open-computer-use-app.sh)
- [scripts/npm/publish-packages.mjs](scripts/npm/publish-packages.mjs)
- [scripts/release-package.sh](scripts/release-package.sh)
- [skills/open-computer-use/SKILL.md](skills/open-computer-use/SKILL.md)

</details>



The Open Computer Use project employs a unified build and release pipeline designed to distribute a platform-neutral MCP server and CLI across macOS, Linux, and Windows. The primary distribution vehicle is the `@qwen-code/open-computer-use` npm package, which bundles native binaries for all three platforms.

### Pipeline Overview

The release process is driven by Git tags and managed via GitHub Actions. It bridges Swift (macOS), Go (Linux/Windows), and Node.js (Distribution) environments into a single cohesive artifact.

Title: Release Pipeline Flow
```mermaid
graph TD
    subgraph "Source Space"
        TAG["Git Tag (vX.Y.Z)"]
        MANIFEST["plugin.json (Version Source)"]
    end

    subgraph "Build Space (scripts/)"
        MACOS["build-open-computer-use-app.sh"]
        LINUX["build-open-computer-use-linux.sh"]
        WIN["build-open-computer-use-windows.sh"]
    end

    subgraph "Distribution Space (scripts/npm/)"
        STAGING["build-packages.mjs"]
        PUBLISH["publish-packages.mjs"]
    end

    TAG -->|Triggers| MACOS
    MANIFEST -->|Provides Version| STAGING
    MACOS --> STAGING
    LINUX --> STAGING
    WIN --> STAGING
    STAGING -->|Staged Directory| PUBLISH
    PUBLISH -->|npm publish| NPM["npmjs.org (@qwen-code)"]
```
Sources: [.github/workflows/release.yml:1-18](), [docs/releases/RELEASE_GUIDE.md:30-43](), [scripts/release-package.sh:1-17]()

### macOS Build and Code Signing
The macOS runtime is built as a universal binary (arm64/x86_64) and packaged into a `.app` bundle. Because the agent requires sensitive TCC permissions (Accessibility, Screen Recording), code signing is critical for identity stability. The pipeline supports both ad-hoc signing for local development and official `Developer ID Application` signing for distribution.

Key entities:
*   `build-open-computer-use-app.sh`: The main entry point for Swift compilation and bundle assembly.
*   `codesign_app_bundle`: A shell function that applies hardened runtime options and signatures.
*   `notarize_app_bundle`: Integrates with Apple's Notary Service to ensure Gatekeeper compatibility.

For details, see [macOS Build and Code Signing](#6.1).

Sources: [scripts/build-open-computer-use-app.sh:80-97](), [scripts/build-open-computer-use-app.sh:203-243](), [docs/CICD.md:7-10]()

### npm Distribution and Publishing
The distribution system uses a staging engine to prepare the scoped package `@qwen-code/open-computer-use`. Unlike typical JS packages, this package contains a `dist/` directory with platform-specific subdirectories for macOS (`.app`), Linux (Go binaries), and Windows (`.exe`).

The publishing logic is hardened to handle registry flakiness and authentication complexities:
*   **Trusted Publishing**: Prefers GitHub Actions OIDC over static tokens.
*   **Resilience**: Implements `publishWithRetry` with 3 attempts and pre-flight checks via `npmPackageVersionExists`.
*   **Staging**: `build-packages.mjs` organizes artifacts into the final layout before `npm pack`.

For details, see [npm Distribution and Publishing](#6.2).

Sources: [scripts/npm/publish-packages.mjs:10-15](), [scripts/npm/publish-packages.mjs:161-207](), [docs/histories/2026-04/20260422-1205-harden-npm-release-retry.md:9-16]()

### CI/CD Workflow
The project uses a GitHub Actions workflow (`release.yml`) to automate the end-to-end process. It orchestrates the environment setup (Node 24, Go 1.22, macOS keychain) and handles the secure injection of signing certificates.

Title: Release Workflow Entity Mapping
```mermaid
graph LR
    subgraph "GitHub Actions (release.yml)"
        STEP_SIGN["Prepare Signing Config"]
        STEP_BUILD["Build npm release artifacts"]
        STEP_PUB["Publish packages to npm"]
    end

    subgraph "Code Entities"
        SCRIPT_APP["build-open-computer-use-app.sh"]
        SCRIPT_PACK["build-packages.mjs"]
        SCRIPT_PUB["publish-packages.mjs"]
    end

    STEP_SIGN -->|Sets ENV| SCRIPT_APP
    STEP_BUILD -->|Calls npm:pack| SCRIPT_PACK
    STEP_PUB -->|Calls| SCRIPT_PUB
```
Sources: [.github/workflows/release.yml:25-138](), [docs/CICD.md:1-10]()

### Release Checklist and Versioning
To maintain consistency across the multi-language codebase, the `RELEASE_GUIDE.md` mandates a manual synchronization of version strings in several files before a tag is pushed.

| Component | File Path |
| :--- | :--- |
| **Plugin Manifest** | `plugins/open-computer-use/.codex-plugin/plugin.json` |
| **macOS Framework** | `packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift` |
| **Linux Runtime** | `apps/OpenComputerUseLinux/main.go` |
| **Windows Runtime** | `apps/OpenComputerUseWindows/main.go` |
| **CLI** | `scripts/computer-use-cli/main.go` |

For details, see [CI/CD Workflow](#6.3).

Sources: [docs/releases/RELEASE_GUIDE.md:46-61](), [docs/releases/RELEASE_GUIDE.md:87-106]()

---

# Page: macOS Build and Code Signing

# macOS Build and Code Signing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [assets/app-icons/open-computer-use-1024.png](assets/app-icons/open-computer-use-1024.png)
- [docs/CICD.md](docs/CICD.md)
- [docs/exec-plans/active/20260418-standalone-cursor-lab.md](docs/exec-plans/active/20260418-standalone-cursor-lab.md)
- [docs/histories/2026-04/20260417-2215-fix-bundle-display-name-and-icon.md](docs/histories/2026-04/20260417-2215-fix-bundle-display-name-and-icon.md)
- [docs/histories/2026-04/20260418-1430-standalone-cursor-lab.md](docs/histories/2026-04/20260418-1430-standalone-cursor-lab.md)
- [docs/histories/2026-04/20260420-1828-fix-hardened-runtime-for-notarization.md](docs/histories/2026-04/20260420-1828-fix-hardened-runtime-for-notarization.md)
- [docs/histories/2026-04/20260420-1828-fix-release-codesign-identity-resolution.md](docs/histories/2026-04/20260420-1828-fix-release-codesign-identity-resolution.md)
- [docs/histories/2026-04/20260420-2028-shrink-app-icon-safe-area.md](docs/histories/2026-04/20260420-2028-shrink-app-icon-safe-area.md)
- [scripts/build-apple-iconset.sh](scripts/build-apple-iconset.sh)
- [scripts/build-cursor-motion-dmg.sh](scripts/build-cursor-motion-dmg.sh)
- [scripts/build-open-computer-use-app.sh](scripts/build-open-computer-use-app.sh)
- [scripts/render-open-computer-use-icon.swift](scripts/render-open-computer-use-icon.swift)
- [skills/open-computer-use/SKILL.md](skills/open-computer-use/SKILL.md)

</details>



This page details the macOS build pipeline and code signing infrastructure for the Open Computer Use project. The primary build artifact is the `Open Computer Use.app` bundle, which serves as a proxy for the CLI/MCP server to maintain TCC (Transparency, Consent, and Control) permissions.

## Build Pipeline Overview

The macOS build process is orchestrated by `scripts/build-open-computer-use-app.sh`. This script handles everything from Swift compilation to bundle assembly and code signing.

### Key Build Stages
1.  **Swift Compilation**: Invokes `swift build` for target architectures (arm64 and/or x86_64) [[scripts/build-open-computer-use-app.sh:80-97]]().
2.  **Universal Binary Creation**: If `arch_mode` is set to `universal`, the script uses the `lipo` tool to merge single-architecture binaries into a fat binary [[scripts/build-open-computer-use-app.sh:66-69]]().
3.  **Bundle Structure Assembly**: Creates a standard macOS `.app` structure:
    *   `Contents/MacOS/`: Contains the executable [[scripts/build-open-computer-use-app.sh:96-96]]().
    *   `Contents/Resources/`: Contains assets like the app icon and cursor PNGs [[scripts/build-cursor-motion-dmg.sh:223-223]]().
    *   `Contents/Info.plist`: Generated to define the bundle identifier and display name [[scripts/build-cursor-motion-dmg.sh:214-215]]().

### Build Execution Flow
The following diagram illustrates the flow from source code to a signed application bundle.

**Build and Packaging Data Flow**
```mermaid
graph TD
    subgraph "Source Space"
        SwiftSource["Swift Sources (OpenComputerUseKit)"]
        PkgJson["package.json (Version)"]
        IconAsset["App Icon (PNG)"]
    end

    subgraph "Build Entity Space (build-open-computer-use-app.sh)"
        SwiftBuild["swift build (Product: OpenComputerUse)"]
        LipoTool["lipo -create (Universal Binary)"]
        BundleCreator["Bundle Assembly (Info.plist + Resources)"]
    end

    subgraph "Signing & Notarization (Security & xcrun)"
        SignAdhoc["codesign (Ad-hoc '-')"]
        SignIdentity["codesign --options runtime (Developer ID)"]
        NotaryTool["xcrun notarytool (Apple Notary Service)"]
        Stapler["xcrun stapler (Staple Ticket)"]
    end

    SwiftSource --> SwiftBuild
    PkgJson --> BundleCreator
    IconAsset --> BundleCreator
    SwiftBuild --> LipoTool
    LipoTool --> BundleCreator
    
    BundleCreator --> SignAdhoc
    BundleCreator --> SignIdentity
    SignIdentity --> NotaryTool
    NotaryTool --> Stapler
    Stapler --> FinalApp[".app Bundle"]
```
Sources: `[scripts/build-open-computer-use-app.sh:1-244]()`, `[scripts/build-cursor-motion-dmg.sh:213-246]()`

---

## Code Signing Infrastructure

The project supports three signing modes: `adhoc`, `identity`, and `none`. The mode is controlled via the `OPEN_COMPUTER_USE_CODESIGN_MODE` environment variable [[scripts/build-open-computer-use-app.sh:8-10]]().

### Signing Modes
| Mode | Identity | Requirement | Use Case |
| :--- | :--- | :--- | :--- |
| `adhoc` | `-` | None | Local development and smoke tests. |
| `identity` | Specified ID | Valid Certificate in Keychain | Official releases and CI/CD. |
| `auto` | Discovered | `Developer ID Application` or `Apple Development` | Default behavior in build scripts. |

### Hardened Runtime and Notarization
For official distribution, the application must be signed with a **Developer ID Application** certificate and have the **Hardened Runtime** enabled.
*   **Hardened Runtime**: Enabled via `codesign --options runtime`. This is mandatory for notarization [[scripts/build-open-computer-use-app.sh:220-222]]().
*   **Notarization**: Submitted via `xcrun notarytool`. This process uploads the app to Apple for security scanning [[scripts/build-open-computer-use-app.sh:244-246]]().
*   **Stapling**: After successful notarization, the ticket is "stapled" to the bundle using `xcrun stapler`, allowing Gatekeeper to verify the app offline [[scripts/build-open-computer-use-app.sh:235-237]]().

### CI/CD Keychain Setup
In GitHub Actions, the signing identity is resolved dynamically from an imported `.p12` certificate. The `release.yml` workflow creates a temporary keychain, imports the certificate, and sets the partition list to allow the `codesign` tool to access the private key without user interaction [[.github/workflows/release.yml:71-75]]().

**CI Signing Resolution Logic**
```mermaid
graph LR
    subgraph "GitHub Secrets"
        P12["P12 Base64"]
        P12Pass["P12 Password"]
    end

    subgraph "Runner Environment"
        CreateKC["security create-keychain"]
        ImportCert["security import (signing.p12)"]
        SetPart["security set-key-partition-list"]
        FindID["security find-identity -v -p codesigning"]
    end

    P12 --> ImportCert
    P12Pass --> ImportCert
    CreateKC --> ImportCert
    ImportCert --> SetPart
    SetPart --> FindID
    FindID --> Identity["OPEN_COMPUTER_USE_CODESIGN_IDENTITY"]
```
Sources: `[.github/workflows/release.yml:51-93]()`, `[docs/histories/2026-04/20260420-1828-fix-release-codesign-identity-resolution.md:15-17]()`

---

## Cursor Motion DMG Build

A specialized pipeline exists for the `Cursor Motion` experimental lab, managed by `scripts/build-cursor-motion-dmg.sh`.

### Implementation Details
*   **Icon Generation**: Uses `sips` and `iconutil` to convert a 1024x1024 master PNG into a macOS `.icns` file [[scripts/build-cursor-motion-dmg.sh:217-218]]().
*   **Resource Embedding**: Explicitly copies the official `252x252` cursor PNG into the bundle to ensure visual consistency between development and packaged builds [[scripts/build-cursor-motion-dmg.sh:219-223]]().
*   **DMG Creation**: Uses `hdiutil` to package the signed `.app` into a distributable Disk Image [[scripts/build-cursor-motion-dmg.sh:225-225]]().

### Key Functions and Classes
| Code Entity | File | Role |
| :--- | :--- | :--- |
| `build_binary()` | `scripts/build-open-computer-use-app.sh` | Handles multi-architecture Swift builds. |
| `codesign_app_bundle()` | `scripts/build-open-computer-use-app.sh` | Wraps the `codesign` CLI with keychain management. |
| `notarize_app_bundle()` | `scripts/build-open-computer-use-app.sh` | Orchestrates Apple Notary Service submission. |
| `run_with_codesign_keychain()` | `scripts/build-cursor-motion-dmg.sh` | Temporarily modifies the keychain search list for signing. |

Sources: `[scripts/build-open-computer-use-app.sh:80-246]()`, `[scripts/build-cursor-motion-dmg.sh:102-211]()`, `[docs/histories/2026-04/20260420-1828-fix-hardened-runtime-for-notarization.md:15-17]()`

---

# Page: npm Distribution and Publishing

# npm Distribution and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift](apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift)
- [docs/histories/2026-04/20260417-2206-enable-npm-trusted-publishing.md](docs/histories/2026-04/20260417-2206-enable-npm-trusted-publishing.md)
- [docs/histories/2026-04/20260417-2214-enable-tag-release-and-bump-to-0.1.5.md](docs/histories/2026-04/20260417-2214-enable-tag-release-and-bump-to-0.1.5.md)
- [docs/histories/2026-04/20260417-2218-fix-npm-auth-mode-selection.md](docs/histories/2026-04/20260417-2218-fix-npm-auth-mode-selection.md)
- [docs/histories/2026-04/20260419-2203-document-release-guide.md](docs/histories/2026-04/20260419-2203-document-release-guide.md)
- [docs/histories/2026-04/20260422-1205-harden-npm-release-retry.md](docs/histories/2026-04/20260422-1205-harden-npm-release-retry.md)
- [docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md](docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md)
- [docs/histories/2026-05/20260520-1641-fix-permission-onboarding-stale-panel.md](docs/histories/2026-05/20260520-1641-fix-permission-onboarding-stale-panel.md)
- [docs/releases/README.md](docs/releases/README.md)
- [docs/releases/RELEASE_GUIDE.md](docs/releases/RELEASE_GUIDE.md)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift)
- [scripts/npm/build-packages.mjs](scripts/npm/build-packages.mjs)
- [scripts/npm/publish-packages.mjs](scripts/npm/publish-packages.mjs)
- [scripts/release-package.sh](scripts/release-package.sh)

</details>



The `open-computer-use` project employs a multi-stage automated pipeline to package and distribute the system across macOS, Linux, and Windows. The distribution system is centered around a unified npm package that bundles native artifacts for all supported platforms, utilizing a resilient publishing engine designed for both local staging and CI/CD environments.

## Distribution Architecture

The distribution strategy consolidates platform-specific runtimes into a single scoped package: `@qwen-code/open-computer-use` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:118-120](). This package acts as a universal entry point, using a Node.js launcher to detect the host environment and delegate execution to the appropriate native binary.

### Artifact Layout and Manifest
The `build-packages.mjs` script defines the `runtimeTargets` [scripts/npm/build-packages.mjs:27-68]() which determine the structure of the distributed package.

| Platform | Architecture | Kind | Binary Path in Package |
| :--- | :--- | :--- | :--- |
| `darwin` | `arm64` / `x64` | macOS App | `dist/Open Computer Use.app/Contents/MacOS/OpenComputerUse` |
| `linux` | `arm64` / `amd64` | Binary | `dist/linux/[arch]/open-computer-use` |
| `win32` | `arm64` / `amd64` | Binary | `dist/windows/[arch]/open-computer-use.exe` |

The build process generates a `release-manifest.json` [scripts/release-package.sh:29-63]() containing the Git SHA, generation timestamp, and a list of artifacts with their sizes to ensure traceability of the release.

**Sources:** [scripts/npm/build-packages.mjs:27-68](), [scripts/release-package.sh:29-63](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:118-120]()

---

## Staging Engine: build-packages.mjs

The `build-packages.mjs` script serves as the staging engine. It orchestrates the compilation of all platform runtimes and assembles the npm package structure.

### Key Implementation Details
1.  **Build Orchestration**: It invokes platform-specific shell scripts (`build-open-computer-use-app.sh`, `build-open-computer-use-linux.sh`, etc.) to generate the raw artifacts [scripts/npm/build-packages.mjs:172-194]().
2.  **Launcher Generation**: It dynamically generates a `bin/open-computer-use` Node.js script. This launcher contains a `platformLaunchTable` [scripts/npm/build-packages.mjs:201-210]() that maps `process.platform` and `process.arch` to the correct internal binary path [scripts/npm/build-packages.mjs:213-256]().
3.  **Package Assembly**: It copies the compiled `.app` bundles and Go binaries into a `dist/npm` staging directory, ensuring that junk files like `.DS_Store` are removed to maintain a clean distribution [scripts/npm/build-packages.mjs:154-170]().

### Distribution Flow
The following diagram illustrates how `build-packages.mjs` bridges the source code runtimes to the final npm package structure.

**Entity Mapping: Build to Package**
```mermaid
graph TD
    subgraph "Source Space"
        MA["macOS Swift App"]
        LX["Linux Go Runtime"]
        WN["Windows Go Runtime"]
    end

    subgraph "Staging Engine (build-packages.mjs)"
        EB["ensureBuilt()"]
        RL["renderLauncher()"]
        PLT["platformLaunchTable()"]
    end

    subgraph "npm Package Space (@qwen-code/open-computer-use)"
        BIN["bin/open-computer-use (Node Launcher)"]
        D_MAC["dist/Open Computer Use.app"]
        D_LIN["dist/linux/arm64|amd64/"]
        D_WIN["dist/windows/arm64|amd64/"]
    end

    MA --> EB
    LX --> EB
    WN --> EB
    EB --> D_MAC
    EB --> D_LIN
    EB --> D_WIN
    PLT --> RL
    RL --> BIN
```
**Sources:** [scripts/npm/build-packages.mjs:27-68](), [scripts/npm/build-packages.mjs:172-194](), [scripts/npm/build-packages.mjs:201-210]()

---

## Publication System: publish-packages.mjs

The `publish-packages.mjs` script provides a resilient mechanism for uploading staged packages to the npm registry. It is designed to handle the complexities of CI/CD environments, specifically GitHub Actions.

### Resilience Features
*   **Pre-flight Check**: Before attempting a publish, it calls `npmPackageVersionExists` [scripts/npm/publish-packages.mjs:102-120](). This uses `npm view <package>@<version>` to see if the version is already live. If it exists, the script skips publication to avoid "403 Forbidden" errors on re-runs [scripts/npm/publish-packages.mjs:162-165]().
*   **Retry Logic**: The `publishWithRetry` function [scripts/npm/publish-packages.mjs:161-207]() implements a 3-attempt retry loop [scripts/npm/publish-packages.mjs:10](). It includes an exponential backoff (5s, 10s) between attempts [scripts/npm/publish-packages.mjs:192-197]().
*   **Auth Multi-tenancy**: The script identifies `publishEnvCandidates` [scripts/npm/publish-packages.mjs:122-159](). It prioritizes **OIDC Trusted Publishing** (via GitHub Actions) over traditional `NODE_AUTH_TOKEN` fallbacks [docs/histories/2026-04/20260422-1205-harden-npm-release-retry.md:11-12]().

### Publication Logic Flow
```mermaid
sequenceDiagram
    participant CI as GitHub Actions
    participant P as publish-packages.mjs
    participant N as npm Registry

    CI->>P: run main()
    P->>P: npmPackageVersionExists()
    alt Version Exists
        P->>CI: Skip (Already Published)
    else Version New
        loop Max 3 Attempts
            P->>N: npm publish --provenance (OIDC)
            alt Success
                P->>CI: Done
            else Failure (404/500)
                P->>P: sleep(attempt * 5000)
            end
        end
    end
```
**Sources:** [scripts/npm/publish-packages.mjs:10-11](), [scripts/npm/publish-packages.mjs:102-120](), [scripts/npm/publish-packages.mjs:161-207](), [docs/histories/2026-04/20260422-1205-harden-npm-release-retry.md:11-14]()

---

## Release Process and Versioning

Release integrity is managed through a strict checklist defined in `RELEASE_GUIDE.md` [docs/releases/RELEASE_GUIDE.md:1-185]().

### Version Sources
The system enforces synchronization across multiple version strings [docs/releases/RELEASE_GUIDE.md:31-43]():
1.  **npm Manifest**: `plugins/open-computer-use/.codex-plugin/plugin.json` is the primary source of truth for the npm package version.
2.  **Swift/Go Constants**: Versions must be manually aligned in `OpenComputerUseVersion.swift`, `main.go` (Linux/Windows), and the CLI Go script [docs/releases/RELEASE_GUIDE.md:50-56]().

### Release Checklist
A release is triggered by pushing a git tag (e.g., `v0.1.14`). The workflow then:
1.  **Builds**: Runs `build-packages.mjs` to stage artifacts.
2.  **Signs/Notarizes**: Applies Developer ID signatures to the macOS `.app` bundle [docs/releases/RELEASE_GUIDE.md:153-155]().
3.  **Publishes**: Executes `publish-packages.mjs` to push to npm.
4.  **GitHub Release**: Creates a GitHub release with a `CursorMotion-<version>.dmg` asset and generated notes [docs/releases/RELEASE_GUIDE.md:102-106]().

### Handling Failures
If a release fails partially (e.g., some packages published, others failed), the `publish-packages.mjs` script allows for safe re-runs of the same tag by detecting existing versions [docs/releases/RELEASE_GUIDE.md:140](). If a tag is pointed at the wrong commit, the guide dictates deleting the remote tag and re-pushing after correction [docs/releases/RELEASE_GUIDE.md:158-175]().

**Sources:** [docs/releases/RELEASE_GUIDE.md:31-61](), [docs/releases/RELEASE_GUIDE.md:102-106](), [docs/releases/RELEASE_GUIDE.md:158-175]()

---

# Page: CI/CD Workflow

# CI/CD Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/CICD.md](docs/CICD.md)
- [docs/histories/2026-04/20260417-2218-fix-npm-auth-mode-selection.md](docs/histories/2026-04/20260417-2218-fix-npm-auth-mode-selection.md)
- [docs/histories/2026-04/20260420-1908-refresh-node24-compatible-actions.md](docs/histories/2026-04/20260420-1908-refresh-node24-compatible-actions.md)
- [docs/histories/2026-04/20260422-1205-harden-npm-release-retry.md](docs/histories/2026-04/20260422-1205-harden-npm-release-retry.md)
- [docs/releases/RELEASE_GUIDE.md](docs/releases/RELEASE_GUIDE.md)
- [scripts/build-open-computer-use-app.sh](scripts/build-open-computer-use-app.sh)
- [scripts/npm/publish-packages.mjs](scripts/npm/publish-packages.mjs)
- [scripts/release-package.sh](scripts/release-package.sh)
- [skills/open-computer-use/SKILL.md](skills/open-computer-use/SKILL.md)

</details>



The Open Computer Use build and release pipeline is a multi-platform automation system that transforms source code into signed, notarized macOS applications and cross-platform npm packages. The workflow is primarily driven by GitHub Actions and local shell scripts, enforcing strict version synchronization and security standards through code signing and npm trusted publishing (OIDC).

## Release Trigger and Environment

The primary entry point for automated releases is the GitHub Actions workflow defined in `.github/workflows/release.yml`. It supports two trigger conditions:
1.  **Semver Tags**: Pushing tags matching `v*` or `*.*.*` triggers a full production release, including npm publishing and macOS notarization [ .github/workflows/release.yml:3-7 ]().
2.  **Workflow Dispatch**: Manual triggers allow for test builds. By default, these do not publish to npm unless the `publish_to_npm` input is explicitly set [ .github/workflows/release.yml:8-19 ]().

### Build Environment
The workflow executes on a `macos-latest` runner (specifically pinned to `macos-26` in the current configuration) to support the Swift/AppKit build toolchain [ .github/workflows/release.yml:27 ]().
*   **Node.js 24**: Required for modern npm features and action compatibility [ .github/workflows/release.yml:33-37 ]().
*   **Go 1.22.x**: Used for compiling the Linux and Windows runtime binaries [ .github/workflows/release.yml:38-41 ]().
*   **npm 11.5.1+**: Explicitly verified to ensure support for **Trusted Publishing** via OIDC [ .github/workflows/release.yml:43-50 ]().

## Release Pipeline Architecture

The release process follows a "Gate and Build" pattern, where environment variables and secrets determine the security level of the output (e.g., ad-hoc vs. Developer ID signing).

### Data Flow: From Source to npm
The following diagram illustrates the flow from a git tag to the final distribution of `@qwen-code/open-computer-use`.

**Release Artifact Generation Flow**
```mermaid
graph TD
    Tag["Git Tag (vX.Y.Z)"] --> Trigger[".github/workflows/release.yml"]
    Trigger --> Keychain["Setup macOS Keychain (Certificate Import)"]
    Keychain --> BuildApp["scripts/build-open-computer-use-app.sh"]
    BuildApp --> Notarize["xcrun notarytool (Conditional)"]
    Notarize --> BuildNPM["scripts/npm/build-packages.mjs"]
    BuildNPM --> Pack["npm pack"]
    Pack --> Publish["scripts/npm/publish-packages.mjs"]
    
    subgraph "Signing Identity"
        SecretP12["OPEN_COMPUTER_USE_CODESIGN_P12_BASE64"] --> Keychain
        SecretPass["OPEN_COMPUTER_USE_CODESIGN_P12_PASSWORD"] --> Keychain
    end
    
    subgraph "npm Distribution"
        Publish --> OIDC["GitHub Actions OIDC (Trusted Publishing)"]
        Publish --> Token["NODE_AUTH_TOKEN (Fallback)"]
    end
```
Sources: [ .github/workflows/release.yml:51-93 ](), [ scripts/npm/publish-packages.mjs:122-159 ](), [ docs/CICD.md:5-10 ]()

## macOS Keychain and Code Signing

To produce binaries that pass Gatekeeper, the CI environment must import a `Developer ID Application` certificate.

1.  **Keychain Creation**: A temporary keychain is created in `${RUNNER_TEMP}` with a unique password [ .github/workflows/release.yml:65-71 ]().
2.  **Certificate Import**: the P12 certificate is decoded from `OPEN_COMPUTER_USE_CODESIGN_P12_BASE64` and imported into the keychain [ .github/workflows/release.yml:69-74 ]().
3.  **Identity Resolution**: The script `resolve_codesign_identity` in `build-open-computer-use-app.sh` searches the keychain for a valid identity [ scripts/build-open-computer-use-app.sh:155-195 ]().
4.  **Ad-hoc Fallback**: If no secrets are provided, the system falls back to `OPEN_COMPUTER_USE_CODESIGN_MODE=adhoc`, which signs with `-` [ .github/workflows/release.yml:58-63 ](), [ scripts/build-open-computer-use-app.sh:228-229 ]().

### Notarization
On production tag pushes, the workflow sets `OPEN_COMPUTER_USE_NOTARIZE=1` [ .github/workflows/release.yml:100 ](). This triggers `notarize_app_bundle` in the build script, which uses `xcrun notarytool` to submit the `.app` to Apple and then staples the ticket to the bundle [ scripts/build-open-computer-use-app.sh:235-244 ]().

## npm Distribution System

The project uses a resilient publishing strategy implemented in `scripts/npm/publish-packages.mjs`.

### Trusted Publishing (OIDC)
The workflow requests `id-token: write` permissions [ .github/workflows/release.yml:23 ](). This allows npm to authenticate the GitHub Actions runner directly without a long-lived secret.
*   **Priority**: OIDC is prioritized. The script `publishEnvCandidates` checks for `ACTIONS_ID_TOKEN_REQUEST_URL` [ scripts/npm/publish-packages.mjs:125-136 ]().
*   **Provenance**: If using OIDC, the `--provenance` flag is automatically added to the `npm publish` command to provide a verifiable build link [ scripts/npm/publish-packages.mjs:171 ]().

### Publish Resilience
To prevent failures during intermittent registry issues or partial releases:
1.  **Pre-flight Check**: `npmPackageVersionExists` calls `npm view` to check if the version is already live. If so, it skips publishing that specific package [ scripts/npm/publish-packages.mjs:102-120 ]().
2.  **Retry Logic**: The `publishWithRetry` function attempts up to 3 tries with exponential backoff (5s, 10s) [ scripts/npm/publish-packages.mjs:161-204 ]().
3.  **Auth Fallback**: If OIDC fails, the script falls back to using `NODE_AUTH_TOKEN` if configured [ scripts/npm/publish-packages.mjs:138-149 ]().

## Version Synchronization

The `RELEASE_GUIDE.md` mandates a strict checklist to ensure consistency across the three platform runtimes and the npm wrapper.

**Version Source Mapping**
| Target | File Path |
| :--- | :--- |
| **npm Staging** | `plugins/open-computer-use/.codex-plugin/plugin.json` |
| **macOS Swift** | `packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift` |
| **Linux Go** | `apps/OpenComputerUseLinux/main.go` |
| **Windows Go** | `apps/OpenComputerUseWindows/main.go` |
| **CLI Go** | `scripts/computer-use-cli/main.go` |
| **Smoke Suite** | `apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift` |

Sources: [ docs/releases/RELEASE_GUIDE.md:32-61 ]()

## Implementation Details

### The CI Gate (`scripts/ci.sh`)
Before any release, the environment is validated via a "gate" script. While the workflow calls `npm run npm:pack`, local developers are encouraged to use `scripts/ci.sh` to stack validation commands like `swift test` [ docs/CICD.md:22-23 ]().

### Build Artifact Layout
The `build-packages.mjs` script organizes the cross-compiled binaries into a specific structure within the npm package:
*   `dist/Open Computer Use.app` (macOS)
*   `dist/linux/arm64/open-computer-use`
*   `dist/windows/arm64/open-computer-use.exe`

The root npm package `@qwen-code/open-computer-use` bundles all these platform-specific artifacts into a single distribution [ docs/releases/RELEASE_GUIDE.md:151-156 ]().

**CI/CD Code Entity Map**
```mermaid
classDiagram
    class ReleaseWorkflow {
        <<GitHub Action>>
        +release.yml
        +package-npm job
    }
    class BuildScript {
        <<Bash>>
        +build-open-computer-use-app.sh
        +codesign_app_bundle()
        +notarize_app_bundle()
    }
    class NPMPublisher {
        <<Node.js>>
        +publish-packages.mjs
        +publishWithRetry()
        +npmPackageVersionExists()
    }
    class NPMBuilder {
        <<Node.js>>
        +build-packages.mjs
    }

    ReleaseWorkflow --> BuildScript : triggers app build
    ReleaseWorkflow --> NPMBuilder : triggers staging
    ReleaseWorkflow --> NPMPublisher : triggers publish
    NPMBuilder ..> BuildScript : invokes for macOS app
```
Sources: [ .github/workflows/release.yml:105-134 ](), [ scripts/npm/publish-packages.mjs:161 ](), [ scripts/build-open-computer-use-app.sh:203-244 ]()

---

# Page: Skills and Agent Integration

# Skills and Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md](docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md)
- [docs/histories/2026-04/20260420-1806-remove-python-from-installers.md](docs/histories/2026-04/20260420-1806-remove-python-from-installers.md)
- [docs/histories/2026-04/20260420-1834-remove-rsync-from-plugin-installer.md](docs/histories/2026-04/20260420-1834-remove-rsync-from-plugin-installer.md)
- [docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md](docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md)
- [docs/histories/2026-04/20260422-1816-add-gemini-opencode-mcp-installers.md](docs/histories/2026-04/20260422-1816-add-gemini-opencode-mcp-installers.md)
- [docs/histories/2026-05/20260516-1117-open-computer-use-skill.md](docs/histories/2026-05/20260516-1117-open-computer-use-skill.md)
- [docs/references/README.md](docs/references/README.md)
- [scripts/install-claude-mcp.sh](scripts/install-claude-mcp.sh)
- [scripts/install-config-helper.mjs](scripts/install-config-helper.mjs)
- [scripts/install-gemini-mcp.sh](scripts/install-gemini-mcp.sh)
- [scripts/install-opencode-mcp.sh](scripts/install-opencode-mcp.sh)
- [scripts/package-skill.sh](scripts/package-skill.sh)
- [skills/open-computer-use/agents/openai.yaml](skills/open-computer-use/agents/openai.yaml)
- [skills/open-computer-use/references/installation.md](skills/open-computer-use/references/installation.md)
- [skills/open-computer-use/references/troubleshooting.md](skills/open-computer-use/references/troubleshooting.md)
- [skills/open-computer-use/references/usage.md](skills/open-computer-use/references/usage.md)

</details>



Open Computer Use is packaged as a high-level "skill" for AI agents, allowing them to interact with graphical user interfaces across different operating systems. This integration is achieved through a combination of structured documentation (SKILL.md), Model Context Protocol (MCP) installers, and agent-specific configuration files.

## Skill Packaging Structure

The codebase defines a skill in the `skills/open-computer-use/` directory. This structure follows a "progressive disclosure" model where the agent first reads a lightweight entry point and then fetches detailed reference files as needed for specific tasks [docs/histories/2026-05/20260516-1117-open-computer-use-skill.md:16-18]().

### Core Components
*   **SKILL.md**: The primary entry point and Table of Contents for the agent [skills/open-computer-use/SKILL.md](). It contains YAML frontmatter with the skill name and description [scripts/package-skill.sh:40-48]().
*   **Agent Metadata**: Located in `agents/openai.yaml`, this file provides display names (`Open Computer Use(OCU)`) and default system prompts for the agent [skills/open-computer-use/agents/openai.yaml:1-5]().
*   **Reference Documentation**: Specialized Markdown files located in `references/` that the agent can read on-demand:
    *   `installation.md`: Instructions for CLI setup, macOS permissions, and MCP configuration [skills/open-computer-use/references/installation.md:1-4]().
    *   `usage.md`: Guidance on choosing tool targets (app names vs. bundle IDs) and platform-specific behavior [skills/open-computer-use/references/usage.md:1-4]().
    *   `troubleshooting.md`: Recovery steps for "App Not Found" errors or missing accessibility permissions [skills/open-computer-use/references/troubleshooting.md:1-4]().

### Packaging Workflow
The `scripts/package-skill.sh` script automates the validation and creation of skill artifacts. It performs the following steps:
1.  **Validation**: Checks for the existence of `SKILL.md` and validates its frontmatter using a Node.js sub-process [scripts/package-skill.sh:28-56]().
2.  **Compression**: Zips the `skills/open-computer-use/` directory into `open-computer-use-skill.zip` [scripts/package-skill.sh:61-64]().
3.  **Manifest Generation**: Creates a `package-manifest.json` containing SHA256 hashes of the zip and `.skill` files, along with a UTC timestamp [scripts/package-skill.sh:67-96]().

**Sources:** [scripts/package-skill.sh:5-128](), [docs/histories/2026-05/20260516-1117-open-computer-use-skill.md:8-14]()

---

## Agent Integration and MCP Installers

Open Computer Use integrates with agents via the Model Context Protocol (MCP) using `stdio` transport. The CLI provides built-in idempotent installers for popular agent environments.

### The Installation Helper
The logic for modifying agent configuration files resides in `scripts/install-config-helper.mjs`. This helper handles JSON manipulation for various config formats:
*   **Claude**: Modifies `~/.claude.json` to add the `open-computer-use` server under the current project root [scripts/install-config-helper.mjs:78-109]().
*   **Gemini**: Modifies the `mcpServers` object in the Gemini configuration file [scripts/install-config-helper.mjs:111-135]().
*   **OpenCode**: Manages primary and secondary configurations for the OpenCode environment [scripts/install-config-helper.mjs:137-209]().

### Data Flow: Agent to CLI
The following diagram illustrates how an agent (like Claude or Gemini) interacts with the system once the skill is installed.

**Agent-to-Tool Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Request"] --> B["Agent (Claude/Gemini/Codex)"]
        B --> C["SKILL.md & references/"]
    end

    subgraph "Agent Integration Layer"
        B -- "JSON-RPC (stdio)" --> D["open-computer-use mcp"]
        E["install-config-helper.mjs"] -- "Configures" --> B
    end

    subgraph "Code Entity Space"
        D --> F["ComputerUseToolDispatcher"]
        F --> G["ComputerUseService"]
        G --> H["Platform Runtimes (macOS/Linux/Win)"]
    end
```
**Sources:** [scripts/install-config-helper.mjs:11-18](), [skills/open-computer-use/references/usage.md:7-40](), [docs/histories/2026-05/20260516-1117-open-computer-use-skill.md:16-18]()

---

## Installation and Verification

The skill provides clear paths for both global installation and agent-specific setup.

### Installation Methods
| Method | Command | Target |
| :--- | :--- | :--- |
| **NPM Global** | `npm install -g open-computer-use` | System-wide CLI [skills/open-computer-use/references/installation.md:10-11]() |
| **Claude MCP** | `open-computer-use install-claude-mcp` | `~/.claude.json` [skills/open-computer-use/references/installation.md:45]() |
| **Gemini MCP** | `open-computer-use install-gemini-mcp` | Gemini MCP config [skills/open-computer-use/references/installation.md:46]() |
| **Skill Add** | `npx skills add iFurySt/open-codex-computer-use` | Codex/Claude Code [skills/open-computer-use/references/installation.md:69-76]() |

### Verification Pipeline
The `open-computer-use doctor` command is the primary tool for verifying the integration state. On macOS, it specifically checks for TCC (Transparency, Consent, and Control) permissions [skills/open-computer-use/references/installation.md:33-36]().

**Verification Logic Flow**
```mermaid
graph LR
    subgraph "Diagnostic Entities"
        DOC["open-computer-use doctor"]
        CALL["open-computer-use call list_apps"]
    end

    subgraph "System Checks"
        DOC --> TCC["macOS Accessibility/ScreenRecording"]
        DOC --> SESS["Desktop Session Check (Win/Linux)"]
        CALL --> PROC["Process Enumeration"]
    end

    subgraph "Success State"
        TCC -- "Authorized" --> OK["Ready for Automation"]
        SESS -- "Active" --> OK
        PROC -- "Apps Found" --> OK
    end
```
**Sources:** [skills/open-computer-use/references/installation.md:26-38](), [skills/open-computer-use/references/troubleshooting.md:7-13](), [scripts/install-claude-mcp.sh:35]()

---

## Technical Constraints and Safety

When integrated as a skill, the agent is instructed to follow specific safety and operational constraints:
*   **Session Requirement**: Automation must run in a logged-in graphical session. SSH or detached service contexts will fail to access the GUI [skills/open-computer-use/references/troubleshooting.md:50-54]().
*   **Targeting Priority**: Agents are told to prefer `list_apps` and `get_app_state` for semantic targeting before falling back to raw coordinate-based actions [skills/open-computer-use/references/usage.md:68-74]().
*   **Safety Policy**: Agents must pause and request user confirmation before performing actions with external visibility (e.g., sending messages, deleting files, or interacting with password managers) [skills/open-computer-use/references/usage.md:89-92]().

**Sources:** [skills/open-computer-use/references/usage.md:89-92](), [skills/open-computer-use/references/troubleshooting.md:58-62]()

---

# Page: Reference Documentation and Research

# Reference Documentation and Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md](docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md)
- [docs/histories/2026-04/20260421-1659-archive-official-computer-use-bundles.md](docs/histories/2026-04/20260421-1659-archive-official-computer-use-bundles.md)
- [docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md](docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md)
- [docs/references/README.md](docs/references/README.md)
- [docs/references/codex-computer-use-reverse-engineering/assets/README.md](docs/references/codex-computer-use-reverse-engineering/assets/README.md)
- [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/1.0.750.zip](docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/1.0.750.zip)
- [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/1.0.755.zip](docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/1.0.755.zip)
- [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/README.md](docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/README.md)
- [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/SHA256SUMS](docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/SHA256SUMS)

</details>



This section provides an overview of the external reference materials, reverse-engineering artifacts, and historical logs that inform the development of Open Computer Use. These resources serve as the "ground truth" for the system's design, particularly the cursor motion model and background automation capabilities derived from the official Codex implementation.

## Research and Reference Overview

The `docs/references/` directory contains curated materials that the engineering team and AI Agents rely on for framework dependencies, API conventions, and reverse-engineering conclusions [docs/references/README.md:1-12](). This repository intentionally avoids bloating the codebase with raw vendor documentation, focusing instead on processed findings and reproducible methodologies.

### Reverse-Engineering Artifacts
A significant portion of the research focuses on the official `Codex Computer Use.app`. This includes:
*   **Binary Archives**: Official bundles (versions 1.0.750 and 1.0.755) are stored via Git LFS for version comparison and asset extraction [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/README.md:1-10]().
*   **Visual Assets**: Extracted PNGs such as the `official-software-cursor-window-252.png` which is a direct dependency for the software cursor rendering [docs/references/README.md:16-17]().
*   **Methodology**: Documentation on using free toolchains (Ghidra, radare2) to investigate Mach-O binaries for private APIs like `CGEventSetWindowLocation` and `postToPid` [docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md:9-12]().

### Execution Monitoring and History
The system maintains a rigorous history of changes and execution contexts. This allows developers to trace the "Design Intent" behind specific architectural decisions, such as the prioritization of LLM call dumps over local SQLite logs when debugging MCP issues [docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md:19-20]().

### Relationship: Research to Implementation
The following diagram illustrates how reverse-engineered artifacts and research methodologies bridge the gap between the official binary space and the Open Computer Use code entities.

**Figure 1: Research to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Official Binary Space (Reverse Engineering)"
        A["official-bundles/1.0.755.zip"] -- "Extracted" --> B["software-cursor-computeruse.png"]
        C["Ghidra / radare2 Analysis"] -- "Discovers" --> D["postToPid / CGEventSetWindowLocation"]
    end

    subgraph "Open Computer Use (Code Entity Space)"
        E["SoftwareCursorGlyphRenderer"] -- "Uses" --> B
        F["ComputerUseService"] -- "Implements" --> D
        G["docs/references/README.md"] -- "Catalogs" --> E
    end

    A -.-> G
    C -.-> F
```
**Sources:** [docs/references/README.md:14-18](), [docs/references/codex-computer-use-reverse-engineering/assets/README.md:1-15](), [docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md:12-13]()

---

## 8.1 Reverse Engineering Reference
The reverse engineering documentation provides the technical foundation for mimicking the official "Computer Use" behavior. This includes the reconstruction of the cursor motion model and the extraction of high-fidelity assets.

*   **Official Bundles**: Archives of the `computer-use` plugin used for version diffing [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/README.md:1-10]().
*   **Extracted Assets**: Direct exports of `HintArrow` and `SoftwareCursor` from `Package_SlimCore.bundle` and `Assets.car` [docs/references/codex-computer-use-reverse-engineering/assets/README.md:9-20]().
*   **Local Research**: Large analysis files (Ghidra projects, etc.) are excluded via `.gitignore` [/.gitignore:7-8](), but the methodologies for recreating them are documented in the `background-click-free-tooling.md` [docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md:20-24]().

For details, see [Reverse Engineering Reference](#8.1).

**Sources:** [docs/references/codex-computer-use-reverse-engineering/assets/README.md:1-28](), [docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md:1-16]()

---

## 8.2 Execution Plans and History
This section covers the "why" behind the code. The `docs/histories/` directory contains structured logs that capture the user query, the agent's design intent, and the specific files modified during a task.

*   **Task Logs**: Every major change is recorded with an `Agent ID`, `Base Model`, and `Runtime` context [docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md:1-7]().
*   **Observability Runbooks**: Documentation on how to query local `logs_2.sqlite` and monitor `stdio` MCP parameters [docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md:15-18]().
*   **Collaboration Rules**: The `REPO_COLLAB_GUIDE` (referenced in histories) ensures that all contributors follow the same pattern for documenting design motivations.

**Figure 2: History and Log Lifecycle**
```mermaid
graph LR
    subgraph "Execution Context"
        H["User Query"] --> I["Agent Design Intent"]
        I --> J["Files Modified"]
    end

    subgraph "Persistence"
        J --> K["docs/histories/YYYY-MM/"]
        L["logs_2.sqlite"] -- "Observation" --> K
    end

    subgraph "Code Entity Space"
        K -- "References" --> M["ComputerUseService"]
        K -- "References" --> N["MCP Server"]
    end
```
**Sources:** [docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md:1-27](), [docs/histories/2026-04/20260421-1659-archive-official-computer-use-bundles.md:1-29]()

For details, see [Execution Plans and History](#8.2).

---

# Page: Reverse Engineering Reference

# Reverse Engineering Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [docs/exec-plans/active/20260420-cursor-slider-binary-investigation.md](docs/exec-plans/active/20260420-cursor-slider-binary-investigation.md)
- [docs/histories/2026-04/20260419-2219-refresh-official-overlay-arrow-findings.md](docs/histories/2026-04/20260419-2219-refresh-official-overlay-arrow-findings.md)
- [docs/histories/2026-04/20260420-1151-investigate-cursor-slider-binary-mapping.md](docs/histories/2026-04/20260420-1151-investigate-cursor-slider-binary-mapping.md)
- [docs/histories/2026-04/20260420-1238-confirm-official-overlay-trigger-matrix.md](docs/histories/2026-04/20260420-1238-confirm-official-overlay-trigger-matrix.md)
- [docs/histories/2026-04/20260421-1659-archive-official-computer-use-bundles.md](docs/histories/2026-04/20260421-1659-archive-official-computer-use-bundles.md)
- [docs/references/codex-computer-use-reverse-engineering/assets/README.md](docs/references/codex-computer-use-reverse-engineering/assets/README.md)
- [docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-pointer-raw-crop.png](docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-pointer-raw-crop.png)
- [docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-window-252-center-crop.png](docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-window-252-center-crop.png)
- [docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-window-252.png](docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-window-252.png)
- [docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-window.png](docs/references/codex-computer-use-reverse-engineering/assets/extracted-2026-04-19/official-software-cursor-window.png)
- [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/1.0.750.zip](docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/1.0.750.zip)
- [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/1.0.755.zip](docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/1.0.755.zip)
- [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/README.md](docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/README.md)
- [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/SHA256SUMS](docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/SHA256SUMS)
- [scripts/cursor-motion-re/README.md](scripts/cursor-motion-re/README.md)
- [scripts/cursor-motion-re/official_cursor_motion.py](scripts/cursor-motion-re/official_cursor_motion.py)
- [scripts/render-synthesized-software-cursor.swift](scripts/render-synthesized-software-cursor.swift)

</details>



This page documents the reverse engineering efforts and artifacts derived from the official `Codex Computer Use.app` (versions 1.0.750 and 1.0.755). These investigations informed the implementation of the visual cursor system and motion models within Open Computer Use.

## Overview and Scope

The reverse engineering project focuses on extracting and reconstructing the proprietary cursor motion and rendering logic found in the official binary. This includes:
*   **Binary Analysis**: Investigating the `SkyComputerUseService` Mach-O binary to recover Swift type metadata, field names, and geometric constants.
*   **Asset Extraction**: Isolating runtime-rendered window assets and bundled static PNGs.
*   **Motion Reconstruction**: Implementing Python-based lifts of the internal path selection and physics models.

Sources: [docs/references/codex-computer-use-reverse-engineering/assets/README.md:1-28](), [scripts/cursor-motion-re/README.md:1-9]()

## Official Binary Bundles and Assets

Official bundles are archived via Git LFS to support version-diffing and verification of extracted constants.

### Binary Archives
| File | Version | SHA-256 |
| :--- | :--- | :--- |
| `1.0.750.zip` | 1.0.750 | `7afe231e98ddb3b95030c8c56bb178a0217e98fcbb08abf9e1b467fd7ead5b9d` |
| `1.0.755.zip` | 1.0.755 | `cfabe3f41bfec1ea1d5f99ca2f5424eac98487e9474a099394c372d5df7a6460` |

### Extracted Visual Assets
Investigation revealed that the final pointer is a composite of code-driven layers rather than a single static asset. However, key components were extracted from `Package_SlimCore.bundle` and `Package_ComputerUse.bundle`:
*   `SoftwareCursor`: 200x230 PNG (bundled asset).
*   `HintArrow`: 57x66 PNG (bundled asset).
*   `official-software-cursor-window-252.png`: A 252x252 pixel runtime capture of the `Software Cursor` window, confirming the true resolution of the software overlay.

Sources: [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/README.md:1-17](), [docs/histories/2026-04/20260419-2219-refresh-official-overlay-arrow-findings.md:15-24](), [docs/references/codex-computer-use-reverse-engineering/assets/README.md:7-21]()

## Cursor Motion Reconstruction

The motion model was reconstructed by analyzing the `SkyComputerUseService` binary for Swift field metadata and constants.

### Binary Analysis Data Flow
The following diagram illustrates how raw Mach-O sections are processed to recover the internal motion model parameters.

**Mach-O Section Recovery to Motion Model**
```mermaid
graph TD
    subgraph "Binary File (Mach-O)"
        B1["__TEXT,__swift5_reflstr"]
        B2["__TEXT,__swift5_fieldmd"]
        B3["__TEXT,__const"]
    end

    subgraph "official_cursor_motion.py"
        P1["MachOBinary Class"]
        P2["extract_motion_type_fields()"]
        P3["EXTRACTED_DOUBLE_CONSTANTS"]
    end

    subgraph "Reconstructed Entities"
        E1["CursorMotionPath"]
        E2["VelocityVerletSimulation"]
        E3["SpringParameters"]
    end

    B1 --> P2
    B2 --> P2
    B3 --> P3
    P1 --> P2
    P2 --> E1
    P2 --> E2
    P3 --> E1
    E2 --> E3
```
Sources: [scripts/cursor-motion-re/official_cursor_motion.py:29-71](), [scripts/cursor-motion-re/official_cursor_motion.py:111-193](), [scripts/cursor-motion-re/official_cursor_motion.py:196-200]()

### Key Motion Functions and Logic
The reconstruction scripts implement the following logic extracted from binary control flows:
*   **`sample(progress)`**: Implements the piecewise geometric interpolation of the cursor path.
*   **`measure_path()`**: Calculates path metrics (arc size, span) used for scoring.
*   **`VelocityVerlet`**: A direct translation of the physics simulation used for timing, with confirmed constants: `response=1.4` and `dampingFraction=0.9`.

Sources: [scripts/cursor-motion-re/README.md:62-81](), [scripts/cursor-motion-re/official_cursor_motion.py:65-67]()

## Binary Investigation Tools

Two primary scripts are used to perform the reverse engineering and validate the findings.

### 1. `reconstruct_cursor_motion.py`
A CLI tool that interfaces with `official_cursor_motion.py` to inspect the binary and generate demo paths.

| Command | Purpose |
| :--- | :--- |
| `inspect` | Recovers Swift types, field metadata, and constants from the local `SkyComputerUseService` binary. |
| `demo` | Generates candidate paths between start/end points using binary-lifted scoring. |
| `slider-study` | Analyzes how external "sliders" (from video evidence) map to internal geometric constants. |

Sources: [scripts/cursor-motion-re/README.md:19-59](), [scripts/cursor-motion-re/reconstruct_cursor_motion.py:1-16]()

### 2. `render-synthesized-software-cursor.swift`
A standalone AppKit script used to replicate the official overlay's visual behavior, including the "fog" effect and wobble.

**Visual Synthesis Logic**
```mermaid
graph TD
    subgraph "render-synthesized-software-cursor.swift"
        V1["CursorView.draw()"]
        V2["drawReferenceImage()"]
        V3["drawFog()"]
        V4["drawPointer()"]
    end

    subgraph "Parameters"
        P1["idleRotationAmplitude: .pi/12"]
        P2["fogDiameter: 66"]
        P3["pointerSize: 21x21"]
    end

    V1 --> V2
    V1 --> V3
    V1 --> V4
    P1 --> V2
    P2 --> V3
    P3 --> V4
```
Sources: [scripts/render-synthesized-software-cursor.swift:35-40](), [scripts/render-synthesized-software-cursor.swift:99-129](), [scripts/render-synthesized-software-cursor.swift:131-144]()

## Findings on Parameter Mapping

Investigation of the shipping binary revealed that while specific "slider" strings (e.g., `ARC FLOW`) are not present in the release bundle (suggesting they are part of a internal debug UI), the underlying constants they manipulate are present in the `__const` section.

| Slider Name | Binary Mapping / Inference |
| :--- | :--- |
| `START HANDLE` | `startControl` vector offsets. |
| `END HANDLE` | `endControl` vector offsets. |
| `ARC SIZE` | `distance_scale_primary` and secondary constants. |
| `SPRING` | `SpringParameters` (response/damping). |

Sources: [docs/exec-plans/active/20260420-cursor-slider-binary-investigation.md:3-17](), [docs/histories/2026-04/20260420-1151-investigate-cursor-slider-binary-mapping.md:15-22]()

---

# Page: Execution Plans and History

# Execution Plans and History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/REPO_COLLAB_GUIDE.md](docs/REPO_COLLAB_GUIDE.md)
- [docs/histories/2026-04/20260417-1510-nonintrusive-computer-use.md](docs/histories/2026-04/20260417-1510-nonintrusive-computer-use.md)
- [docs/histories/2026-04/20260417-1619-add-codex-mitm-dump-script.md](docs/histories/2026-04/20260417-1619-add-codex-mitm-dump-script.md)
- [docs/histories/2026-04/20260417-1812-normalize-repo-path-links.md](docs/histories/2026-04/20260417-1812-normalize-repo-path-links.md)
- [docs/histories/2026-04/20260422-1338-fix-visual-cursor-coordinate-space.md](docs/histories/2026-04/20260422-1338-fix-visual-cursor-coordinate-space.md)
- [docs/histories/2026-04/20260422-1403-sequence-call-inter-operation-sleep.md](docs/histories/2026-04/20260422-1403-sequence-call-inter-operation-sleep.md)
- [docs/histories/2026-04/20260422-1447-add-language-mirroring-rule-to-agents.md](docs/histories/2026-04/20260422-1447-add-language-mirroring-rule-to-agents.md)
- [docs/histories/2026-04/20260422-1452-sanitize-example-paths-and-sample-app-names.md](docs/histories/2026-04/20260422-1452-sanitize-example-paths-and-sample-app-names.md)
- [docs/histories/2026-04/20260422-1459-clarify-english-reply-rule.md](docs/histories/2026-04/20260422-1459-clarify-english-reply-rule.md)
- [docs/histories/2026-04/20260422-1601-require-pull-latest-before-push.md](docs/histories/2026-04/20260422-1601-require-pull-latest-before-push.md)

</details>



This page describes the systems used to track, plan, and audit the evolution of the Open Computer Use codebase. Because this project is designed as an "Agent-first" repository, it employs rigorous documentation discipline to ensure that both human developers and AI agents can understand the context, intent, and impact of every change.

## Overview of Change Management

The repository uses two primary directories to manage the lifecycle of technical tasks:
1.  `docs/exec-plans/`: High-level design documents for complex or high-risk tasks.
2.  `docs/histories/`: Granular logs of completed work, providing a searchable audit trail of what was changed and why.

These systems are governed by the `REPO_COLLAB_GUIDE.md`, which mandates that code, documentation, and history must be updated in the same task cycle [AGENTS.md:7-8]().

### The Collaboration Workflow

The following diagram illustrates how an Agent or developer moves from a user query to a completed, documented change.

**Figure 1: Task Execution and Documentation Lifecycle**
```mermaid
graph TD
    UserQuery["User Query / Task"] --> Decision{"Complex or High Risk?"}
    Decision -- "Yes" --> CreatePlan["Create Execution Plan<br/>(docs/exec-plans/active/)"]
    Decision -- "No" --> Implement["Implementation & Testing"]
    
    CreatePlan --> Implement
    Implement --> Verify["Verification<br/>(make check-docs / Smoke Suite)"]
    
    Verify --> RecordHistory["Record History Log<br/>(docs/histories/YYYY-MM/)"]
    RecordHistory --> UpdateDocs["Sync Reference Docs<br/>(docs/ARCHITECTURE.md, etc.)"]
    
    UpdateDocs --> CompletePlan["Move Plan to Completed<br/>(docs/exec-plans/completed/)"]
    CompletePlan --> FinalCommit["Git Push (after pull)"]
```
Sources: [docs/REPO_COLLAB_GUIDE.md:21-27](), [AGENTS.md:41-43]()

---

## Execution Plans (`docs/exec-plans/`)

Execution plans are required for any "complex or high-risk" change [docs/REPO_COLLAB_GUIDE.md:26-26](). They serve as a blueprint to prevent "prompt-and-pray" development and ensure that architectural constraints are respected.

### Lifecycle States
-   **Active**: Plans currently being implemented are stored in `docs/exec-plans/active/` (if the subdirectory structure is used) or at the root of the plans folder.
-   **Completed**: Once the task is verified and the history is recorded, the plan is moved to `docs/exec-plans/completed/` [docs/histories/2026-04/20260417-1510-nonintrusive-computer-use.md:29-29]().

### Plan Content Requirements
A standard execution plan typically includes:
1.  **Objective**: What specific problem is being solved.
2.  **Proposed Changes**: Specific files to be modified and new entities (classes/functions) to be created.
3.  **Impact Analysis**: Potential side effects on coordinate systems, TCC permissions, or platform runtimes.
4.  **Verification Steps**: The exact commands (e.g., `swift test` or `scripts/run-tool-smoke-tests.sh`) used to prove success.

---

## History Logs (`docs/histories/`)

History logs are the "source of truth" for the repository's evolution. Unlike Git commit messages, which can be terse, history logs provide structured context for AI agents to understand the "Why" behind a change [docs/histories/2026-04/20260417-1510-nonintrusive-computer-use.md:20-21]().

### Naming Conventions
History files are organized by month and follow a strict naming pattern:
`docs/histories/YYYY-MM/YYYYMMDD-HHMM-kebab-case-description.md`

Example: `docs/histories/2026-04/20260422-1403-sequence-call-inter-operation-sleep.md` [docs/histories/2026-04/20260422-1403-sequence-call-inter-operation-sleep.md:1-1]()

### Log Structure
Each log must contain specific metadata to assist Agent navigation:

| Section | Description |
| :--- | :--- |
| **Task Header** | The timestamp and a brief summary of the task. |
| **Execution Context** | The Agent ID, Base Model (e.g., GPT-5), and Runtime used. |
| **User Query** | The original prompt that triggered the change. |
| **Changes Overview** | High-level summary of actions (e.g., "[Sequence sleep option]"). |
| **Design Intent** | The technical reasoning (the "Why"). |
| **Files Modified** | A complete list of affected file paths. |

Sources: [docs/histories/2026-04/20260417-1510-nonintrusive-computer-use.md:1-34](), [docs/histories/2026-04/20260422-1403-sequence-call-inter-operation-sleep.md:1-22]()

---

## Collaboration Rules (REPO_COLLAB_GUIDE)

The `REPO_COLLAB_GUIDE.md` defines the "Agent-first" discipline. Key rules include:

1.  **Relative Paths Only**: No machine-specific absolute paths are allowed in documentation or scripts [docs/REPO_COLLAB_GUIDE.md:18-18]().
2.  **Sync Before Push**: Developers must pull the latest remote code before pushing to avoid state drift [docs/REPO_COLLAB_GUIDE.md:24-24]().
3.  **Language Mirroring**: The Agent must reply in the same language used by the user (e.g., English query = English reply) [AGENTS.md:37-38]().
4.  **Atomic Documentation**: If a behavior changes, the documentation (e.g., `ARCHITECTURE.md`) must be updated in the same commit as the code [docs/REPO_COLLAB_GUIDE.md:17-17]().

### Data Flow for Documentation Updates

The following diagram shows how the system ensures documentation stays in sync with code entities like `ComputerUseService` or `OpenComputerUseCLI`.

**Figure 2: Documentation Sync Flow**
```mermaid
graph LR
    subgraph "Code Entity Space"
        CLI["OpenComputerUseCLI.swift"]
        Service["ComputerUseService.swift"]
        Dispatcher["ComputerUseToolDispatcher.swift"]
    end

    subgraph "Natural Language Space"
        Plan["Execution Plan"]
        History["History Log"]
        ArchDoc["ARCHITECTURE.md"]
    end

    CLI -- "Adds --sleep option" --> Plan
    Service -- "Fixes Coordinate Space" --> History
    Dispatcher -- "Updates Tool Routing" --> ArchDoc

    Plan -. "Validates" .-> CLI
    History -. "Audits" .-> Service
    ArchDoc -. "Explains" .-> Dispatcher
```
Sources: [docs/histories/2026-04/20260422-1403-sequence-call-inter-operation-sleep.md:15-17](), [docs/histories/2026-04/20260422-1338-fix-visual-cursor-coordinate-space.md:14-17](), [docs/REPO_COLLAB_GUIDE.md:9-11]()

---

## Navigating Subsystem History

Key subsystems have undergone significant evolution documented in the history logs.

### 1. Non-Intrusive Input Evolution
The transition from "aggressive" focus-stealing to "gentle" AX-based interaction is a primary theme in the history logs.
-   **Initial State**: All clicks triggered `activate()` on the target application.
-   **Improvement**: Added `AXRaise` and PID-targeted events in `InputSimulation.swift` to reduce focus stealing [docs/histories/2026-04/20260417-1510-nonintrusive-computer-use.md:15-16]().
-   **Refinement**: Implemented `AX hit-test` priority for coordinate clicks, falling back to global HID only if necessary [docs/histories/2026-04/20260417-1510-nonintrusive-computer-use.md:39-40]().

### 2. Coordinate Space Corrections
The `ComputerUseService` was updated to reconcile differences between AX screen-space and AppKit global coordinates for the `SoftwareCursorOverlay` [docs/histories/2026-04/20260422-1338-fix-visual-cursor-coordinate-space.md:15-15]().

### 3. CLI Sequence Execution
The `OpenComputerUseCLI` and `ComputerUseToolDispatcher` were updated to support inter-operation delays (`--sleep`) during sequence calls, facilitating better observability during automation [docs/histories/2026-04/20260422-1403-sequence-call-inter-operation-sleep.md:15-16]().

### 4. Sanitization and Safety
History logs record the removal of specific product names from tests and logs, replacing them with generic placeholders like `TextEdit` or `Sample Chat` to ensure the repository remains a clean template [docs/histories/2026-04/20260422-1452-sanitize-example-paths-and-sample-app-names.md:16-17]().

Sources: [docs/histories/2026-04/20260417-1510-nonintrusive-computer-use.md](), [docs/histories/2026-04/20260422-1338-fix-visual-cursor-coordinate-space.md](), [docs/histories/2026-04/20260422-1403-sequence-call-inter-operation-sleep.md](), [docs/histories/2026-04/20260422-1452-sanitize-example-paths-and-sample-app-names.md]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift](apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift)
- [apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift](apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift)
- [apps/OpenComputerUseLinux/main.go](apps/OpenComputerUseLinux/main.go)
- [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift](apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift)
- [apps/OpenComputerUseWindows/main.go](apps/OpenComputerUseWindows/main.go)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/IMAGE_CAPTURE.md](docs/IMAGE_CAPTURE.md)
- [docs/exec-plans/active/20260418-standalone-cursor-lab.md](docs/exec-plans/active/20260418-standalone-cursor-lab.md)
- [docs/histories/2026-04/20260418-1430-standalone-cursor-lab.md](docs/histories/2026-04/20260418-1430-standalone-cursor-lab.md)
- [docs/histories/2026-04/20260420-1828-fix-hardened-runtime-for-notarization.md](docs/histories/2026-04/20260420-1828-fix-hardened-runtime-for-notarization.md)
- [docs/histories/2026-05/20260507-1825-polish-accessibility-formatting.md](docs/histories/2026-05/20260507-1825-polish-accessibility-formatting.md)
- [docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md](docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md)
- [docs/histories/2026-05/20260508-1022-align-feishu-state-wrappers.md](docs/histories/2026-05/20260508-1022-align-feishu-state-wrappers.md)
- [docs/histories/2026-05/20260520-1641-fix-permission-onboarding-stale-panel.md](docs/histories/2026-05/20260520-1641-fix-permission-onboarding-stale-panel.md)
- [docs/releases/feature-release-notes.md](docs/releases/feature-release-notes.md)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift)
- [packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift](packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift)
- [scripts/build-cursor-motion-dmg.sh](scripts/build-cursor-motion-dmg.sh)
- [scripts/npm/build-packages.mjs](scripts/npm/build-packages.mjs)
- [scripts/run-tool-smoke-tests.sh](scripts/run-tool-smoke-tests.sh)

</details>



This glossary defines the core technical terms, domain concepts, and abbreviations used throughout the Open Computer Use codebase. It serves as a reference for onboarding engineers to understand the implementation of cross-platform GUI automation and the specific data structures used in the system.

## Core System Concepts

### App Agent Proxy
On macOS, the CLI tools (`mcp`, `call`, `snapshot`) do not perform automation directly. Instead, they act as a proxy that forwards requests to a running `.app` bundle via a Unix domain socket [docs/ARCHITECTURE.md:42-43](). This ensures that Accessibility and Screen Recording permissions are tied to the signed `.app` bundle rather than the terminal emulator [docs/ARCHITECTURE.md:49-51]().

### ComputerUseService
The central engine in `OpenComputerUseKit` that maps tool requests to platform-specific capabilities [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:63-65](). It handles coordinate transformations, click fallbacks, and input simulation [docs/ARCHITECTURE.md:63-65]().

### Element Index
A numeric identifier assigned to UI elements during a `get_app_state` call. It allows subsequent action tools (like `click` or `set_value`) to target specific elements without recalculating coordinates [docs/ARCHITECTURE.md:67-69](). Indices are derived from the order of elements in the rendered accessibility tree [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:8-10]().

### TCC (Transparency, Consent, and Control)
The macOS security framework governing permissions for Accessibility and Screen Recording. The system uses `PermissionDiagnostics` to check both persisted TCC records and runtime preflight status [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:71-86]().

## Technical Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AX** | Accessibility (specifically Apple's Accessibility API). | [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:40-41]() |
| **MCP** | Model Context Protocol. The JSON-RPC 2.0 based protocol used for agent communication. | [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift:6-10]() |
| **SCK** | ScreenCaptureKit. The high-performance macOS framework used for screenshotting. | [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:50-51]() |
| **UIA** | UI Automation. The Windows framework used by the Windows runtime. | [apps/OpenComputerUseWindows/main.go:24-25]() |
| **AT-SPI** | Assistive Technology Service Provider Interface. The Linux accessibility framework. | [apps/OpenComputerUseLinux/main.go:27-28]() |

**Sources:** [docs/ARCHITECTURE.md:42-51](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:8-10](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:71-86]()

## Visual Cursor System

### Software Cursor Overlay
A transparent `NSPanel` (specifically `CursorPanel`) that renders a simulated cursor over the target application [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:186-194](). This provides visual feedback of agent actions without moving the user's actual physical mouse pointer [docs/ARCHITECTURE.md:70-72]().

### Heading-Driven Motion
A motion model that calculates cursor paths based on the current "heading" (orientation) of the cursor. It generates C-shaped or arched trajectories to mimic human-like movement [docs/ARCHITECTURE.md:70-72]().

### Visual Dynamics State
The internal state tracking the cursor's physical properties during movement, including velocity, rotation, and "fog" (motion blur/transparency) [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:195-196]().

### Cursor Motion to Code Mapping
The following diagram bridges the natural language description of cursor movement to the specific Swift entities responsible for the physics and rendering.

**Cursor Motion Entity Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Cursor Path"]
        B["Spring Physics"]
        C["Visual Effects"]
        D["Idle Movement"]
    end

    subgraph "Code Entity Space"
        A1["HeadingDrivenCursorMotionModel"]
        B1["CursorMotionProgressAnimator"]
        C1["SoftwareCursorGlyphRenderer"]
        D1["visualCursorIdleRotationAmplitude"]
    end

    A -- "defines" --> A1
    B -- "calculates" --> B1
    C -- "renders" --> C1
    D -- "configures" --> D1
```
**Sources:** [docs/ARCHITECTURE.md:70-73](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:75-77](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:195-200]()

## Data Structures & Flow

### ElementRecord
A data structure representing a single interactive node in the accessibility tree. It contains the element's index, its `AXUIElement` reference, its frame, and supported actions [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:7-15]().

### ImageCaptureConfig
A configuration struct that governs how screenshots are captured and downsampled. It includes settings for `maxPNGBytes`, `maxDimension`, and `minScale` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:66-70](). These can be tuned via environment variables like `OPEN_COMPUTER_USE_IMAGE_MAX_BYTES` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:52-54]().

### Tool Call Flow
The following diagram illustrates the data flow from a Natural Language intent to the execution of a tool within the code.

**Intent to Tool Execution Bridge**
```mermaid
sequenceDiagram
    participant Agent as "Agent Intent"
    participant MCP as "StdioMCPServer"
    participant Dispatcher as "ComputerUseToolDispatcher"
    participant Service as "ComputerUseService"
    participant Platform as "Platform Runtime (Swift/Go)"

    Agent->>MCP: "Click the 'Login' button"
    Note over MCP: JSON-RPC tools/call
    MCP->>Dispatcher: callTool(name: "click", args: {...})
    Dispatcher->>Service: performClick(app: "...", element_index: 5)
    Service->>Platform: AXUIElementPerformAction(kAXPressAction)
    Platform-->>Service: Success
    Service-->>Dispatcher: ToolCallResult
    Dispatcher-->>MCP: JSON Result
    MCP-->>Agent: "Click performed"
```
**Sources:** [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift:52-56](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:63-65](), [apps/OpenComputerUseLinux/main.go:170-175](), [apps/OpenComputerUseWindows/main.go:167-172]()

## Platform Runtimes

*   **macOS Runtime**: Implemented in Swift using `AppKit` and `Accessibility` frameworks. It is the primary runtime [docs/ARCHITECTURE.md:7-8]().
*   **Linux Runtime**: Experimental Go binary that embeds a Python script (`runtime.py`) to interface with the `AT-SPI2` bus [apps/OpenComputerUseLinux/main.go:24-25]().
*   **Windows Runtime**: Experimental Go binary that embeds a PowerShell script (`runtime.ps1`) to interface with `UI Automation` [apps/OpenComputerUseWindows/main.go:21-22]().

**Sources:** [docs/ARCHITECTURE.md:13-16](), [apps/OpenComputerUseLinux/main.go:24-28](), [apps/OpenComputerUseWindows/main.go:21-25]()