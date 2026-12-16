<!-- source: DeepWiki mcp.deepwiki.com · repo uvwt/agentdock · page 1 AgentDock Overview · fetched 2026-11-16 -->

# AgentDock Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-installer.yml](.github/workflows/windows-installer.yml)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cmd/agentdock/main.go](cmd/agentdock/main.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/config_test.go](internal/config/config_test.go)

</details>



AgentDock is a specialized tool runtime designed for AI agents, providing them with secure, controlled, and verifiable access to local computers, remote servers, and containers. It operates as an implementation of the **Model Context Protocol (MCP)**, bridging the gap between high-level AI reasoning (like ChatGPT or Claude) and real-world system operations.

The core philosophy of AgentDock is to provide a "hub-and-spoke" architecture where a central runtime manages various tool categories—ranging from filesystem operations to browser automation—while enforcing strict security boundaries.

### Core Purpose
AgentDock allows AI agents to:
*   Perform atomic file edits and directory traversals with secure path enforcement [internal/config/config.go:17-18]().
*   Execute shell commands with PTY support and output buffering [README.md:114-117]().
*   Automate browser sessions via Chrome DevTools Protocol (CDP) [internal/config/config.go:45-48]().
*   Manage long-running tasks and self-evolve through session learning [README.md:162-172]().

### High-Level Architecture

The system is built around a central `Runtime` that dispatches requests to specialized services. The following diagram illustrates how natural language requests from an AI client translate into code-level entity executions.

**Request Flow: From AI to System Execution**
```mermaid
graph TD
    subgraph "Natural Language Space (AI Client)"
        A["AI Agent (ChatGPT/Claude)"] -- "MCP JSON-RPC Request" --> B["MCP Transport (HTTP/Stdio)"]
    end

    subgraph "Code Entity Space (AgentDock Runtime)"
        B -- "mcp.Server.Handle" --> C["app.Runtime.Call"]
        C -- "Dispatch" --> D["ToolRegistry"]
        
        D --> E["FileService (internal/fs)"]
        D --> F["ExecService (internal/exec)"]
        D --> G["BrowserService (internal/browser)"]
        D --> H["SkillManager (internal/skill)"]
    end

    subgraph "Operating System Space"
        E --> I["File System (securepath)"]
        F --> J["Shell Processes (PTY/ConPTY)"]
        G --> K["Chrome/Chromium (CDP)"]
    end
```
**Sources:** [README.md:41-54](), [cmd/agentdock/main.go:60-75](), [internal/config/config.go:32-60]()

---

### Key Subsystems

AgentDock is composed of several major components that work in tandem to provide a seamless agentic experience:

| Subsystem | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **MCP Protocol Layer** | Handles communication with AI clients via HTTP or Stdio. | `mcp.Server`, `httpx.Serve` |
| **Runtime & Registry** | The central hub for tool discovery and execution. | `app.Runtime`, `ToolSpec`, `ToolHandler` |
| **Desktop Runtime** | Manages platform-specific lifecycle (macOS/Windows). | `internal/desktopruntime`, `AgentDockApp` |
| **Tool Implementations** | The actual logic for files, commands, and browsers. | `internal/fs`, `internal/exec`, `internal/browser` |
| **NexusDock Bridge** | Coordinates multi-device state and remote memory. | `nexusbridge.Client`, `publicartifacts.Store` |

**System Interaction Map**
```mermaid
graph LR
    subgraph "Entry Points"
        CLI["cmd/agentdock/main.go"]
        GUI["Desktop App (Swift/WPF)"]
    end

    subgraph "Core Runtime"
        Config["internal/config/Config"]
        Runtime["app.Runtime"]
        Auth["OAuth/Bearer Token"]
    end

    subgraph "External Integration"
        Nexus["NexusDock Service"]
        Skills["Skill Store"]
    end

    CLI --> Config
    GUI --> Config
    Config --> Runtime
    Runtime <--> Auth
    Runtime <--> Nexus
    Runtime <--> Skills
```
**Sources:** [cmd/agentdock/main.go:18-76](), [internal/config/config.go:32-60](), [README.md:127-143]()

---

### Configuration and Lifecycle

AgentDock is configured primarily through environment variables prefixed with `AGENTDOCK_` [internal/config/config.go:62-143](). The configuration lifecycle involves:
1.  **FromEnv**: Loading variables into the `Config` struct.
2.  **Normalize**: Resolving absolute paths for `AgentDockHome` and `AgentDockDefaultDir` [internal/config/config.go:145-185]().
3.  **ValidateAuth**: Ensuring secure access via Static Tokens or OAuth2 PKCE [internal/config/config.go:215-250]().

For details on setting up your environment, see **[Getting Started & Configuration](#1.1)**.

### Build and Deployment

The project supports multiple platforms and deployment modes:
*   **Docker**: Multi-stage builds for containerized environments [README.md:77]().
*   **macOS**: A native Swift menu bar application [README.md:80]().
*   **Windows**: A WPF-based control panel and Inno Setup installer [README.md:81]().
*   **CI/CD**: GitHub Actions automate the cross-compilation and release of binaries and "core-skill" bundles [.github/workflows/release.yml:19-54]().

For details on the build pipeline and packaging, see **[Build, Packaging & CI/CD](#1.2)**.

---

### Further Exploration

This overview serves as the entry point to the technical documentation. For deeper dives into specific areas, refer to the following sections:

*   **[Core Architecture](#2)**: Details on the hub-and-spoke runtime, tool registration, and the MCP protocol implementation.
*   **[Tool Implementations](#3)**: Deep dives into the logic for file manipulation, shell execution, and browser automation.
*   **[NexusDock Integration](#4)**: How AgentDock connects to remote coordination services and handles public artifacts.
*   **[Desktop Applications](#5)**: Implementation details of the macOS and Windows GUI managers.
*   **[Installation & Deployment](#6)**: Platform-specific installation scripts and the self-update mechanism.

---

