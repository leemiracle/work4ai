<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/open-computer-use · page 1 Overview · fetched 2026-11-18 -->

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

