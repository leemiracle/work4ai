# Page: AgentDock Overview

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

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agentdock/command_nexus.go](cmd/agentdock/command_nexus.go)
- [cmd/agentdock/command_service.go](cmd/agentdock/command_service.go)
- [cmd/agentdock/command_skill.go](cmd/agentdock/command_skill.go)
- [cmd/agentdock/command_version.go](cmd/agentdock/command_version.go)
- [cmd/agentdock/main.go](cmd/agentdock/main.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/config_test.go](internal/config/config_test.go)
- [internal/config/instructions_test.go](internal/config/instructions_test.go)

</details>



AgentDock is a Model Context Protocol (MCP) runtime designed to provide AI agents with a secure, extensible environment for executing tools. This page details the installation, configuration lifecycle, and command-line interface (CLI) operations required to manage the AgentDock service.

## Environment Configuration

AgentDock is configured primarily through environment variables prefixed with `AGENTDOCK_`. The configuration is encapsulated in the `Config` struct defined in [internal/config/config.go:32-60]().

### Core Environment Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `AGENTDOCK_HOME` | `~/.agentdock` | The state directory for logs, skill-store, and identity. |
| `AGENTDOCK_DEFAULT_DIR` | `~/AgentDock` | The default workspace for file operations. |
| `AGENTDOCK_HOST` | `127.0.0.1` | The network interface to bind the HTTP server. |
| `AGENTDOCK_PORT` | `8765` | The port for the MCP and Runtime API. |
| `AGENTDOCK_AUTH_TOKEN` | (empty) | Static bearer token for API authentication. |
| `AGENTDOCK_OAUTH_ENABLED` | `false` | Enables OAuth2 PKCE flow for browser-based auth. |
| `AGENTDOCK_LOG_LEVEL` | `info` | Logging verbosity (debug, info, warn, error). |
| `AGENTDOCK_STDIO` | `false` | Enables stdio transport for MCP. |
| `AGENTDOCK_INSTRUCTIONS_FILE` | (empty) | Path to a Markdown file containing agent instructions. |

### Config Lifecycle: FromEnv → Normalize → ValidateAuth

The configuration process follows a strict pipeline to ensure security and path integrity.

1.  **FromEnv**: Loads raw values from the environment into the `Config` struct [internal/config/config.go:62-143](). It handles type conversion for integers, booleans, and JSON-encoded slices/maps (e.g., `AGENTDOCK_ACP_ARGS_JSON`).
2.  **Normalize**: Resolves absolute paths for home and workspace directories [internal/config/config.go:145-185](). It ensures directories exist and calls `securepath.EnsurePrivate` to set `0700` permissions [internal/config/config.go:181-183](). It also loads the `InstructionsFile` content if specified, enforcing a 64KB limit [internal/config/config.go:20-26]().
3.  **ValidateAuth**: Enforces security constraints [internal/config/config.go:264-301](). If `OAuthEnabled` is true, it requires `AGENTDOCK_SERVER_URL`, `AGENTDOCK_OAUTH_PASSWORD` (min 12 chars), and `AGENTDOCK_OAUTH_TOKEN_SECRET` (min 32 chars) [internal/config/config.go:278-299]().

**Sources:**
- [internal/config/config.go:20-60]()
- [internal/config/config.go:62-143]()
- [internal/config/config.go:145-204]()
- [internal/config/config.go:264-301]()

## CLI Sub-commands

The `agentdock` binary serves as both the service runner and a management utility. Sub-command dispatch occurs in the `run` function in [cmd/agentdock/main.go:27-76]().

### Command Overview

| Command | Entry Point | Purpose |
| :--- | :--- | :--- |
| `service` | `runServiceCommand` | Manages the background service lifecycle and core launch. |
| `tunnel` | `RunTunnelCommand` | Configures Cloudflare Tunnels for public access. |
| `config` | `RunConfigCommand` | Reads and writes the `runtime.json` manifest. |
| `skill` | `runSkillCommand` | Installs and manages tool bundles (skills). |
| `nexus` | `runNexusCommand` | Handles pairing and status with NexusDock coordination service. |
| `update` | `selfupdate.Run` | Triggers the self-update mechanism. |

### Skill Bootstrapping
The `skill bootstrap` command is critical for initial setup. It takes a bundle directory and installs core skills into the `skill-store` located within `AGENTDOCK_HOME` [cmd/agentdock/command_skill.go:17-58]().

### NexusDock Pairing
The `nexus pair` command establishes a secure link to a remote NexusDock instance using a one-time pairing code [cmd/agentdock/command_nexus.go:28-53](). This saves a device token to `AGENTDOCK_HOME` which the `nexusbridge` uses for automatic connection on service start.

**Sources:**
- [cmd/agentdock/main.go:27-76]()
- [cmd/agentdock/command_service.go:13-32]()
- [cmd/agentdock/command_skill.go:17-58]()
- [cmd/agentdock/command_nexus.go:15-27]()
- [internal/config/config.go:318-326]()

## Data Flow: Configuration to Runtime

The following diagram illustrates how environment variables and CLI flags are transformed into the active `app.Runtime`.

### Configuration Initialization Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        ENV["Environment Variables (AGENTDOCK_*)"]
        FLAGS["CLI Flags (--bundle, --endpoint)"]
    end

    subgraph "Code Entity Space"
        FE["config.FromEnv()"]
        NORM["config.Normalize()"]
        VAL["config.ValidateAuth()"]
        CFG["config.Config struct"]
        
        SKILL["skill.New(skillstate.Store)"]
        NEXUS["nexusbridge.Pair()"]
        RUN["runServer()"]
    end

    ENV --> FE
    FE --> CFG
    CFG --> NORM
    NORM --> VAL
    VAL --> RUN
    
    FLAGS --> NEXUS
    FLAGS --> SKILL
    
    RUN -->|"Uses Config"| MCP["mcp.Server"]
    RUN -->|"Uses Config"| RT["app.Runtime"]
```
**Sources:**
- [internal/config/config.go:62-143]()
- [internal/config/config.go:145-185]()
- [cmd/agentdock/main.go:60-75]()
- [cmd/agentdock/command_nexus.go:40-47]()

## Security Defaults

AgentDock enforces several security defaults to protect the host machine:

1.  **Private Directories**: All state and workspace directories are forced to `0700` (read/write/execute by owner only) via `securepath.EnsurePrivate` [internal/config/config.go:181-183]().
2.  **Auth Enforcement**: If `AGENTDOCK_HOST` is set to anything other than `127.0.0.1` (e.g., `0.0.0.0`), the system enforces that either a static `AuthToken` or `OAuthEnabled` must be configured [internal/config/config.go:264-275]().
3.  **Path Resolution**: All directory configurations must be absolute paths. Relative paths are rejected during normalization to prevent ambiguity in file tool operations [internal/config/config.go:168-170]().
4.  **Credential Strength**: OAuth secrets are validated for minimum length (32 bytes for the token secret) to ensure cryptographic integrity [internal/config/config.go:294-298]().

### Service Launch Sequence
When running `agentdock service launch-core`, the system bypasses standard shell wrappers to prevent environment leakage and ensure clean process management.

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant Main as cmd/agentdock/main.go
    participant SVC as cmd/agentdock/runServiceCommand
    participant DTR as internal/desktopruntime
    participant Core as runServer

    OS->>Main: exec(agentdock service launch-core --runtime-root path)
    Main->>SVC: runServiceCommand(args)
    SVC->>DTR: PrepareCoreEnvironment(runtimeRoot)
    Note over DTR: Restores config & DPAPI credentials
    SVC->>Core: runServer(ctx, nil, stderr)
    Note over Core: Initializes app.Runtime & HTTP/MCP Transports
```

**Sources:**
- [cmd/agentdock/command_service.go:14-30]()
- [internal/config/config.go:264-301]()
- [internal/fs/securepath/securepath.go:1-20]() (implied by config usage)

---

# Page: Build, Packaging & CI/CD

# Build, Packaging & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-installer.yml](.github/workflows/windows-installer.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [internal/buildinfo/buildinfo.go](internal/buildinfo/buildinfo.go)
- [internal/tool/browser/browser_integration_test.go](internal/tool/browser/browser_integration_test.go)
- [internal/tool/browser/service.go](internal/tool/browser/service.go)
- [internal/tool/browser/snapshot.go](internal/tool/browser/snapshot.go)
- [internal/tool/command/command_env_other.go](internal/tool/command/command_env_other.go)
- [internal/tool/command/command_env_other_test.go](internal/tool/command/command_env_other_test.go)
- [internal/tool/command/command_env_windows.go](internal/tool/command/command_env_windows.go)
- [internal/tool/command/command_env_windows_test.go](internal/tool/command/command_env_windows_test.go)
- [internal/tool/command/command_invocation.go](internal/tool/command/command_invocation.go)
- [internal/tool/command/command_invocation_test.go](internal/tool/command/command_invocation_test.go)
- [packaging/docker/smoke-docker.sh](packaging/docker/smoke-docker.sh)

</details>



AgentDock utilizes a multi-layered build and distribution system designed to support cross-platform execution (macOS, Windows, Linux) and containerized deployments. The system integrates Go compilation, .NET publishing for Windows GUI components, and specialized Python scripts for skill bundling.

## Build System & Makefile

The project uses a `Makefile` as the primary entry point for development and local builds. It centralizes common tasks such as formatting, testing, and multi-stage Docker builds.

| Target | Description |
| :--- | :--- |
| `make build` | Compiles the main Go binary to `./bin/agentdock` using `cmd/agentdock` [Makefile:40-41](). |
| `make check` | Runs a full validation suite: `fmt-check`, `test`, `test-scripts`, `vet`, and `build` [Makefile:43](). |
| `make docker-build` | Builds the production-ready `runtime` stage of the Dockerfile [Makefile:69-70](). |
| `make docker-browser-build` | Builds the `browser` variant containing Chromium for automation [Makefile:75-76](). |

### Build Information Injection
During compilation, metadata is injected into the `internal/buildinfo` package using `-ldflags`. This allows the runtime to report its exact version, commit hash, and build date via the `Info` struct [internal/buildinfo/buildinfo.go:16-22]().

Sources: [Makefile:1-99](), [internal/buildinfo/buildinfo.go:1-57]()

## Docker Architecture

AgentDock provides a multi-stage `Dockerfile` to produce different environment variants while keeping the final production image slim.

### Multi-Stage Build Pipeline

```mermaid
graph TD
    subgraph "Build Stage"
        B["golang:1.26-bookworm"] -- "go build" --> Bin["agentdock binary"]
    end

    subgraph "Base Runtime Stage"
        RB["node:22-slim"] -- "apt install" --> Deps["git, python3, tini, etc."]
        Bin --> RB
        SkillScript["build-core-skill-bundle.py"] -- "packages" --> CoreSkills["/usr/local/share/agentdock/core-skills"]
        CoreSkills --> RB
    end

    RB --> Runtime["Target: runtime (Production)"]
    RB --> Dev["Target: dev (Includes Go Toolchain)"]
    RB --> Browser["Target: browser (Includes Chromium)"]
    Browser --> BrowserTest["Target: browser-test (Xvfb + Integration Tests)"]
```
Sources: [Dockerfile:3-118]()

### Docker Variants
1.  **runtime**: The standard production image. It includes the `agentdock` binary, core dependencies (Node.js, Python3, Git), and the pre-packaged core skills [Dockerfile:118]().
2.  **dev**: Includes the Go toolchain and build essentials for development within the container [Dockerfile:72-84]().
3.  **browser**: Adds `chromium` and configured flags (e.g., `--no-sandbox`) to enable browser automation tools [Dockerfile:88-101]().

### Docker Compose Profiles
The `docker-compose.yml` defines profiles for optional infrastructure, specifically for Cloudflare Tunnels:
*   `cloudflare-quick`: Launches a temporary public tunnel for testing [docker-compose.yml:31-38]().
*   `cloudflare-named`: Launches a persistent tunnel using a provided `TUNNEL_TOKEN` [docker-compose.yml:42-52]().

Sources: [Dockerfile:1-118](), [docker-compose.yml:1-55]()

## Core-Skill Bundle Packaging

AgentDock ships with "bootstrap" skills (e.g., skill management, authoring) that must be available immediately upon installation. These are packaged using `packaging/build-core-skill-bundle.py`.

*   **Functionality**: The script traverses the `core-skills` directory, validates the `SKILL.md` structure, and bundles them into a directory structure that the runtime's `skill_package` tool can consume.
*   **Integration**: This script is executed during the Docker build [Dockerfile:55-58]() and during the GitHub Actions release pipeline for Linux, macOS, and Windows [ .github/workflows/release.yml:52]().

Sources: [Dockerfile:53-58](), [.github/workflows/release.yml:52]()

## CI/CD Release Pipeline

The project uses GitHub Actions to automate testing and multi-platform distribution.

### CI Workflow (`ci.yml`)
Runs on every push to `main` and all pull requests.
*   **Matrix Testing**: Executes `go test` and `go vet` across Ubuntu, macOS, and Windows [ .github/workflows/ci.yml:13-19]().
*   **Browser Integration**: Runs a specialized job using `Xvfb` (Virtual Framebuffer) to test `chromedp` logic in a headless Linux environment [ .github/workflows/ci.yml:103-127]().

### Release Workflow (`release.yml`)
Triggered by version tags (e.g., `v1.0.0`).

| Platform | Build Process |
| :--- | :--- |
| **Linux** | Compiles static Go binaries for `amd64` and `arm64`, bundles core skills, and creates `.tar.gz` archives [.github/workflows/release.yml:19-54](). |
| **macOS** | Compiles binaries, runs `packaging/macos/build-app.sh` to create a Universal (Intel+Silicon) App Bundle, and packages it into a `.dmg` [.github/workflows/release.yml:65-192](). |
| **Windows** | Compiles `agentdock.exe`, publishes the .NET 8 Control Panel and Tray application, signs binaries (if secrets available), and generates the Inno Setup installer [.github/workflows/release.yml:194-275](). |

### Code-to-System Mapping

```mermaid
graph LR
    subgraph "Code Entities"
        main["cmd/agentdock/main.go"]
        binfo["internal/buildinfo/buildinfo.go"]
        ps_script["scripts/install/install.ps1"]
        py_bundle["packaging/build-core-skill-bundle.py"]
    end

    subgraph "System Artifacts"
        bin["agentdock (Binary)"]
        bundle["core-skills.tar.gz"]
        setup["AgentDock-Setup.exe"]
    end

    main -- "Compiled by Makefile/Go" --> bin
    binfo -- "Injects Version/Commit" --> bin
    py_bundle -- "Packages Skills" --> bundle
    ps_script -- "Orchestrates Install" --> setup
    bin -- "Included in" --> setup
```

Sources: [.github/workflows/ci.yml:1-137](), [.github/workflows/release.yml:1-300](), [.github/workflows/windows-installer.yml:1-175]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/acp_tools_test.go](internal/app/acp_tools_test.go)
- [internal/app/agentdock_context.go](internal/app/agentdock_context.go)
- [internal/app/agentdock_context_test.go](internal/app/agentdock_context_test.go)
- [internal/app/runtime.go](internal/app/runtime.go)
- [internal/app/runtime_validation_test.go](internal/app/runtime_validation_test.go)
- [internal/app/specs.go](internal/app/specs.go)
- [internal/mcp/registry.go](internal/mcp/registry.go)
- [internal/mcp/registry_test.go](internal/mcp/registry_test.go)
- [internal/tool/recall/memory.go](internal/tool/recall/memory.go)
- [internal/tool/recall/recall.go](internal/tool/recall/recall.go)

</details>



The AgentDock architecture follows a **hub-and-spoke model** centered around a unified `Runtime`. It coordinates multiple specialized tool services, handles strict JSON schema validation, and exposes capabilities to AI agents through the **Model Context Protocol (MCP)**.

### The Runtime Hub

The `app.Runtime` struct is the central orchestrator of the system [internal/app/runtime.go:34-55](). It is responsible for the lifecycle of all subsystems, including file operations, command execution, browser automation, and remote NexusDock integration.

#### Initialization & Lifecycle
When `NewRuntime` is called, it initializes the following core components:
*   **Workspace Management**: Enforces path boundaries via `workspace.Workspace` [internal/app/runtime.go:62-65]().
*   **Environment Isolation**: Manages per-skill environment variables using `envstore` [internal/app/runtime.go:66-69]().
*   **Tool Services**: Instantiates internal services like `toolcommand.Service`, `toolfile.Service`, and `toolbrowser.Service` [internal/app/runtime.go:89-99]().
*   **Protocol Gateways**: Initializes the `acp.Manager` for Agent Control Protocol and `mcpclient.Manager` for dynamic MCP server consumption [internal/app/runtime.go:74-77, 110-123]().

#### Runtime Component Wiring
The following diagram illustrates how the `Runtime` bridges Natural Language Space (AI Tool Calls) to the Code Entity Space (Internal Services).

**Runtime Hub-and-Spoke Overview**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AI Agent (LLM)"]
    end

    subgraph "Protocol Layer"
        B["mcp.Server"]
        C["httpx.Serve"]
    end

    subgraph "Code Entity Space: app.Runtime"
        RT["app.Runtime"]
        TS["toolSpecs Registry"]
        VAL["InputValidator"]
        
        RT --> TS
        RT --> VAL
        
        subgraph "Internal Services"
            S1["toolfile.Service"]
            S2["toolcommand.Service"]
            S3["toolbrowser.Service"]
            S4["toolrecall.Service"]
            S5["toolskill.Service"]
        end
        
        RT --> S1
        RT --> S2
        RT --> S3
        RT --> S4
        RT --> S5
    end

    A -- "JSON-RPC (Tool Call)" --> B
    B -- "Call()" --> RT
    RT -- "Dispatch" --> S1
```
**Sources:** [internal/app/runtime.go:34-126](), [internal/app/specs.go:23-33](), [internal/mcp/registry.go:1-5]()

---

### Tool Registration System

AgentDock uses a declarative `ToolSpec` registry to define tools. This system decouples the tool's interface (JSON Schema) from its implementation (Handler).

*   **ToolSpec**: The source of truth for a tool, containing its `Name`, `Description`, `Contract` (Schemas), and `Handler` [internal/app/specs.go:23-33]().
*   **ToolDefinition**: The protocol-facing representation generated from a `ToolSpec`, including `UIBinding` for interactive resources [internal/app/specs.go:43-53]().
*   **ToolAnnotations**: Metadata hints for the AI, such as `ReadOnlyHint` or `DestructiveHint`, to guide safe execution [internal/app/specs.go:35-41]().

#### Execution Pipeline
1.  **Validation**: Every call to `Runtime.Call` first passes through a `toolcontract.InputValidator` compiled from the tool's JSON schema [internal/app/runtime.go:208-212](), [internal/app/specs.go:128-150]().
2.  **Dispatch**: The `Runtime` locates the `ToolHandler` associated with the tool name.
3.  **Execution**: The handler executes, typically delegating to one of the internal services (e.g., `toolfile`).
4.  **Result**: The tool returns a `toolcore.Result` (a `map[string]any`) which is then sent back through the protocol layer [internal/app/runtime.go:214-222]().

**Tool Execution Sequence**
```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant MCP as mcp.Server
    participant RT as app.Runtime
    participant VAL as toolcontract.InputValidator
    participant SVC as Internal Service (e.g. toolfile)

    Agent->>MCP: Call("read_file", {path: "..."})
    MCP->>RT: Call(ctx, "read_file", args)
    RT->>VAL: validateToolArguments("read_file", args)
    Note over VAL: Enforces strict JSON Schema
    VAL-->>RT: OK
    RT->>SVC: files.Read(ctx, args)
    SVC-->>RT: toolcore.Result
    RT-->>MCP: Result
    MCP-->>Agent: JSON-RPC Response
```
**Sources:** [internal/app/runtime.go:208-223](), [internal/app/specs.go:128-150](), [internal/app/runtime_validation_test.go:12-19]()

---

### Core Capabilities & Subsystems

The architecture is partitioned into several specialized areas, detailed in the child pages:

| Subsystem | Responsibility | Details |
| :--- | :--- | :--- |
| **Runtime & Registry** | Central dispatch, schema validation, and tool lifecycle. | [Runtime & Tool Registry](#2.1) |
| **Protocol Layer** | Implementation of the Model Context Protocol (MCP) for transport. | [MCP Server & Protocol Layer](#2.2) |
| **HTTP & Auth** | Serving the API, handling OAuth2 PKCE flows, and security middleware. | [HTTP Server, Auth & OAuth](#2.3) |
| **Interactive UI** | Bridging tools to rich HTML/Template-based interactive resources. | [MCP Apps & UI Resources](#2.4) |

#### Structured Context (`agentdock_context`)
A unique feature of the architecture is the `agentdock_context` tool. Instead of a flat prompt, it provides a structured index of the environment, including available `Skills`, `DynamicMCP` servers, and `Recall` (memory) items [internal/app/agentdock_context.go:15-36](). This serves as the "bootstrap" for the AI agent to understand its current capabilities and constraints [internal/app/agentdock_context.go:95-104]().

**Sources:** [internal/app/agentdock_context.go:15-104](), [internal/app/runtime.go:84-99]()

---

# Page: Runtime & Tool Registry

# Runtime & Tool Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/acp_tools_test.go](internal/app/acp_tools_test.go)
- [internal/app/command_runtime_windows_test.go](internal/app/command_runtime_windows_test.go)
- [internal/app/contract_drift_test.go](internal/app/contract_drift_test.go)
- [internal/app/file_runtime_other_test.go](internal/app/file_runtime_other_test.go)
- [internal/app/file_runtime_windows_test.go](internal/app/file_runtime_windows_test.go)
- [internal/app/input_decode.go](internal/app/input_decode.go)
- [internal/app/output_contract_coverage_test.go](internal/app/output_contract_coverage_test.go)
- [internal/app/output_contract_runtime_test.go](internal/app/output_contract_runtime_test.go)
- [internal/app/runtime.go](internal/app/runtime.go)
- [internal/app/runtime_validation_test.go](internal/app/runtime_validation_test.go)
- [internal/app/schema_input_test.go](internal/app/schema_input_test.go)
- [internal/app/specs.go](internal/app/specs.go)
- [internal/app/specs_acp.go](internal/app/specs_acp.go)
- [internal/app/specs_browser.go](internal/app/specs_browser.go)
- [internal/app/specs_command.go](internal/app/specs_command.go)
- [internal/app/specs_context.go](internal/app/specs_context.go)
- [internal/app/specs_evolution.go](internal/app/specs_evolution.go)
- [internal/app/specs_file.go](internal/app/specs_file.go)
- [internal/app/specs_mcp.go](internal/app/specs_mcp.go)
- [internal/app/specs_media.go](internal/app/specs_media.go)
- [internal/app/specs_recall.go](internal/app/specs_recall.go)
- [internal/app/specs_registry.go](internal/app/specs_registry.go)
- [internal/app/specs_skill.go](internal/app/specs_skill.go)
- [internal/app/specs_task.go](internal/app/specs_task.go)
- [internal/mcp/registry.go](internal/mcp/registry.go)
- [internal/mcp/registry_test.go](internal/mcp/registry_test.go)
- [internal/tool/recall/memory.go](internal/tool/recall/memory.go)
- [internal/tool/recall/recall.go](internal/tool/recall/recall.go)

</details>



The `app.Runtime` struct serves as the central hub of AgentDock, orchestrating tool execution, lifecycle management, and workspace isolation. It bridges the gap between the Model Context Protocol (MCP) layer and the underlying capability services (Filesystem, Shell, Browser, etc.).

## Runtime Initialization

The `app.Runtime` is initialized via `NewRuntime(cfg config.Config)` [internal/app/runtime.go:57-125](). During this phase, it performs the following critical tasks:

1.  **Contract Compilation**: Compiles JSON schemas and input validators for all tools based on the provided configuration [internal/app/runtime.go:58-61]().
2.  **Workspace Setup**: Initializes the `workspace.Workspace` to enforce path boundaries [internal/app/runtime.go:62-65]().
3.  **Service Instantiation**: Constructs internal services for each tool category (e.g., `toolfile.Service`, `toolcommand.Service`, `toolbrowser.Service`) [internal/app/runtime.go:89-99]().
4.  **Feature Gating**: Conditionally initializes optional components like the Agent Control Protocol (ACP) manager if `cfg.ACPEnabled` is true [internal/app/runtime.go:100-124]().

### Data Flow: Runtime Creation
"Runtime Initialization Flow"
```mermaid
graph TD
    subgraph "Config Space"
        ENV["Environment Variables"] --> CFG["config.Config"]
    end

    subgraph "Code Entity Space: app.NewRuntime"
        CFG --> VAL["compileAvailableToolContracts"]
        CFG --> WS["workspace.New"]
        
        VAL --> RN["app.Runtime Struct"]
        WS --> RN
        
        RN --> S_FILE["toolfile.New"]
        RN --> S_CMD["toolcommand.New"]
        RN --> S_BROWSER["toolbrowser.New"]
        RN --> S_ACP["toolacp.New (Conditional)"]
    end
```
**Sources:** [internal/app/runtime.go:57-125](), [internal/app/specs.go:128-150]()

## Tool Registry & Lifecycle

AgentDock uses a multi-stage transformation to turn static tool definitions into executable handlers.

### Tool Entity Lifecycle
1.  **ToolSpec**: The static registration entry defined in `specs_*.go` files. It contains the name, title, availability logic, and the raw `ToolHandler` [internal/app/specs.go:23-33]().
2.  **ToolDefinition**: A processed, configuration-aware version of a `ToolSpec`. It includes the resolved JSON schemas (Input/Output) and metadata for the MCP protocol [internal/app/specs.go:43-53]().
3.  **ToolHandler**: A function signature `func(context.Context, *Runtime, map[string]any) (Result, error)` that implements the actual tool logic [internal/app/specs.go:12]().

### Tool Registration Files
Tools are categorized into specific `specs_*.go` files within the `app` package:
*   `specs_file.go`: Filesystem operations (`read_file`, `file_edit`).
*   `specs_command.go`: Shell execution (`exec_command`).
*   `specs_browser.go`: Browser automation (`browser_act`, `browser_snapshot`).
*   `specs_acp.go`: Agent Control Protocol (`acp_session`, `acp_prompt`) [internal/app/specs_acp.go:9-21]().
*   `specs_recall.go`: NexusDock memory integration (`recall_read`, `recall_write`) [internal/app/specs_recall.go:1-20]().

**Sources:** [internal/app/specs.go:21-53](), [internal/app/specs_acp.go:9-21]()

## Call Dispatch & Validation

When a tool is invoked via `Runtime.Call`, it follows a strict validation and dispatch pipeline [internal/app/runtime.go:208-220]().

### The Call Path
1.  **Lookup**: Checks if the tool exists in the `toolValidators` map [internal/app/runtime.go:210-213]().
2.  **Input Validation**: Validates the `map[string]any` arguments against the tool's JSON schema using `validateToolArguments` [internal/app/runtime.go:214-216](). This enforces `additionalProperties: false` to prevent model hallucinations [internal/app/runtime_validation_test.go:12-19]().
3.  **Dispatch**: Retrieves the `ToolSpec` and executes the `Handler` [internal/app/runtime.go:217-219]().

"Tool Execution Pipeline"
```mermaid
sequenceDiagram
    participant C as MCP Client
    participant R as app.Runtime
    participant V as toolcontract.InputValidator
    participant H as ToolHandler
    participant S as Capability Service

    C->>R: Call(ctx, name, args)
    R->>V: Validate(args)
    Note over V: Enforces JSON Schema<br/>(Strict Root)
    V-->>R: OK / ValidationError
    R->>H: Invoke Handler(ctx, R, args)
    H->>S: Service Logic (e.g. toolfile.Read)
    S-->>H: toolcore.Result
    H-->>R: Result
    R-->>C: JSON Response
```
**Sources:** [internal/app/runtime.go:208-220](), [internal/app/runtime_validation_test.go:12-19](), [internal/app/specs.go:128-150]()

## Tool Annotations & Hints

Tools are decorated with `ToolAnnotations` to inform the AI model and the UI about the nature of the operation [internal/app/specs.go:35-41]().

| Hint | Description | Example |
| :--- | :--- | :--- |
| `ReadOnlyHint` | Indicates the tool does not modify state. | `read_file`, `list_dir` |
| `DestructiveHint` | Indicates the tool may delete or overwrite data. | `file_edit`, `acp_session` (delete) |
| `IdempotentHint` | Indicates multiple calls with same args yield same state. | `recall_read` |
| `OpenWorldHint` | Indicates the tool interacts with the external world (Network/PTY). | `exec_command`, `browser_act` |

These hints are often generated via helper functions like `mutatingToolAnnotations(destructive, openWorld)` [internal/app/specs.go:160-162]().

**Sources:** [internal/app/specs.go:35-41](), [internal/app/specs.go:156-162](), [internal/app/acp_tools_test.go:106-120]()

## Schema & Contract Management

AgentDock maintains strict consistency between code and schemas through automated inventory checks.

### Output Schema Validation
The system uses an `outputContractCoverageInventory` to ensure every public tool has a corresponding success path validated against its output schema in tests [internal/app/output_contract_coverage_test.go:17-48]().

### Dynamic Schema Adjustments
Schemas are not always static; they can adapt based on the `config.Config`. For example, `task_manage` hides Nexus-specific fields (like `learning_checks`) if `NexusEndpoint` is not configured [internal/app/schema_input_test.go:13-37]().

**Sources:** [internal/app/output_contract_coverage_test.go:17-48](), [internal/app/schema_input_test.go:13-37](), [internal/mcp/registry_test.go:26-50]()

---

# Page: MCP Server & Protocol Layer

# MCP Server & Protocol Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/dynamic_mcp_test.go](internal/app/dynamic_mcp_test.go)
- [internal/app/mcp_contract_test.go](internal/app/mcp_contract_test.go)
- [internal/app/recall_citation_test.go](internal/app/recall_citation_test.go)
- [internal/app/tool_migration_test.go](internal/app/tool_migration_test.go)
- [internal/mcp/client/environment_test.go](internal/mcp/client/environment_test.go)
- [internal/mcp/client/manager.go](internal/mcp/client/manager.go)
- [internal/mcp/client/manager_test.go](internal/mcp/client/manager_test.go)
- [internal/mcp/client/protocol.go](internal/mcp/client/protocol.go)
- [internal/mcp/client/schema.go](internal/mcp/client/schema.go)
- [internal/mcp/client/schema_test.go](internal/mcp/client/schema_test.go)
- [internal/mcp/client/transport_error_test.go](internal/mcp/client/transport_error_test.go)
- [internal/mcp/client/types.go](internal/mcp/client/types.go)
- [internal/mcp/instructions.go](internal/mcp/instructions.go)
- [internal/mcp/schema.go](internal/mcp/schema.go)
- [internal/mcp/server.go](internal/mcp/server.go)
- [internal/mcp/server_test.go](internal/mcp/server_test.go)
- [internal/mcp/stdio_test.go](internal/mcp/stdio_test.go)
- [internal/nexusbridge/client.go](internal/nexusbridge/client.go)
- [internal/nexusbridge/client_test.go](internal/nexusbridge/client_test.go)
- [internal/publicartifacts/store.go](internal/publicartifacts/store.go)
- [internal/publicartifacts/store_test.go](internal/publicartifacts/store_test.go)

</details>



The **MCP Server & Protocol Layer** is the primary interface through which AgentDock exposes its internal capabilities to AI models and external orchestrators. It implements the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/), acting as a bridge between the high-level `app.Runtime` and various transport mechanisms like HTTP/SSE and Stdio.

## Server Initialization & Tool Registration

The `mcp.Server` struct encapsulates the official MCP Go SDK and manages the translation of AgentDock's internal `ToolDefinition` into MCP-compliant tool descriptors.

During initialization via `NewServer`, the system iterates through all tools provided by the `app.Runtime` and registers them with the SDK [internal/mcp/server.go:28-43]().

### Tool Transformation Logic
When a tool is registered, AgentDock maps its internal metadata to MCP `Tool` fields:
*   **Safety Annotations**: `ReadOnlyHint`, `DestructiveHint`, and `OpenWorldHint` are passed to the SDK to inform the model about the risk level of the tool [internal/mcp/server.go:126-134]().
*   **UI Bindings**: If a tool has an associated interactive UI (e.g., for file diffs), this is embedded in the tool's `Meta` field under the `ui` key [internal/mcp/server.go:178-182]().
*   **File Rewriting**: Paths for OpenAI-style file handling are injected into the metadata to support specific model provider requirements [internal/mcp/server.go:183-194]().

### MCP Server Data Flow
The following diagram illustrates how a tool request flows from a client through the MCP layer into the core runtime.

**Diagram: Tool Execution Pipeline**
```mermaid
sequenceDiagram
    participant Client as "MCP Client (Model/Proxy)"
    participant SDK as "mcpsdk.Server"
    participant MCPSrv as "mcp.Server"
    participant Runtime as "app.Runtime"

    Client->>SDK: JSON-RPC "tools/call"
    SDK->>MCPSrv: callTool(ctx, name, request)
    MCPSrv->>MCPSrv: json.Unmarshal(request.Params.Arguments)
    MCPSrv->>Runtime: Call(ctx, name, arguments)
    Runtime-->>MCPSrv: (result, error)
    MCPSrv->>MCPSrv: toolEnvelope(name, result, error)
    MCPSrv-->>SDK: *mcpsdk.CallToolResult
    SDK-->>Client: JSON-RPC Response
```
**Sources:** [internal/mcp/server.go:140-176](), [internal/mcp/server.go:95-101]()

## Transports

AgentDock supports two primary transport methods for the MCP protocol:

1.  **HTTP/SSE (Streamable HTTP)**: Used for remote connections and the web-based Runtime API. It uses `mcpsdk.NewStreamableHTTPHandler` to provide a stateless, JSON-based interface [internal/mcp/server.go:44-55]().
2.  **Stdio**: Used when AgentDock is launched as a subprocess by a local AI IDE (e.g., Claude Desktop). The `ServeStdio` function binds the SDK to `stdin` and `stdout` using an `IOTransport` [internal/mcp/server.go:107-115]().

### Instructions & Context
The server provides dynamic instructions to the model during the `initialize` phase. These instructions change based on whether AgentDock is connected to **NexusDock** [internal/mcp/instructions.go:10-20]().
*   **Base**: Focuses on `agentdock_context` and `task_manage` [internal/mcp/instructions.go:6-6]().
*   **Nexus-Enhanced**: Adds instructions for `recall_*` (long-term memory) and `workflow_template_manage` [internal/mcp/instructions.go:7-7]().

## The Tool Contract Hash

To ensure consistency between AgentDock and remote coordinators (like NexusDock), the server calculates a **Tool Contract Hash**. This is a SHA-256 hash of all registered tool descriptors [internal/mcp/server.go:80-86]().

When the `nexusbridge.Client` connects, it sends this hash in the `MessageNodeHello` handshake [internal/nexusbridge/client.go:125-130](). This allows the remote service to verify that the local AgentDock instance supports the exact tool versions and schemas expected by the orchestrator.

**Sources:** [internal/mcp/server.go:80-86](), [internal/nexusbridge/client.go:167-180]()

## Tool Envelope & Error Transformation

AgentDock does not return raw tool outputs directly to the MCP client. Instead, it wraps every result in a standardized **Tool Envelope** via `toolEnvelope`.

| Field | Description |
| :--- | :--- |
| `content` | An array of MCP content objects (Text or Image). |
| `structuredContent` | The raw JSON result from the tool for programmatic use. |
| `isError` | Boolean flag indicating if the tool execution failed. |

### Image Handling
If a tool result contains internal image markers (`_mcp_image_base64`), the envelope logic extracts these into official MCP `image` content types while stripping the internal fields from `structuredContent` to prevent data leakage [internal/mcp/server_test.go:130-148]().

### Error Transformation
Errors from the `app.Runtime` are caught and transformed into a user-friendly format within the envelope, ensuring that the model receives a clear explanation of what went wrong without breaking the JSON-RPC connection [internal/mcp/server.go:155-162]().

**Sources:** [internal/mcp/server.go:145-176](), [internal/mcp/server_test.go:130-148]()

## External MCP Client Manager

AgentDock can also act as an MCP **Client**, consuming tools from other MCP servers. This is managed by the `client.Manager` (accessed via the `mcp_manage` tool).

### Architecture of the Client Layer
The `sdkProtocolClient` handles the lifecycle of external server connections [internal/mcp/client/protocol.go:32-40]().

*   **Process Management**: For `stdio` servers, AgentDock uses a `processcontrol.Controller` to ensure that external server processes and their children are terminated when AgentDock shuts down [internal/mcp/client/protocol.go:166-185]().
*   **Isolation**: Each external server can have its own environment variables managed via `envstore` [internal/mcp/client/protocol.go:95-98]().
*   **Dynamic Tool Naming**: Tools from external servers are prefixed with the server name (e.g., `figma:get_file`) to avoid collisions with built-in tools [internal/app/dynamic_mcp_test.go:153-165]().

**Diagram: Consuming External MCP Servers**
```mermaid
graph TD
    subgraph AgentDock_Process["AgentDock Process"]
        Manager["client.Manager"]
        Runtime["app.Runtime"]
        SDKClient["sdkProtocolClient"]
    end

    subgraph External_Process["External MCP Server (Stdio)"]
        ExtTool["External Tool Logic"]
    end

    Runtime -- "mcp_tool_call" --> Manager
    Manager --> SDKClient
    SDKClient -- "JSON-RPC over Stdio" --> ExtTool
    ExtTool -- "Result" --> SDKClient
    SDKClient -- "Wrapped Result" --> Runtime
```
**Sources:** [internal/mcp/client/protocol.go:94-124](), [internal/mcp/client/protocol.go:144-153](), [internal/app/dynamic_mcp_test.go:85-172]()

## Key Entities & Functions

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `Server` struct | [internal/mcp/server.go:21-26]() | Main MCP server implementation. |
| `NewServer` | [internal/mcp/server.go:28-57]() | Initializes SDK and registers tools. |
| `callTool` | [internal/mcp/server.go:145-176]() | Bridge between SDK requests and Runtime execution. |
| `ToolContractHash` | [internal/mcp/server.go:80-86]() | Generates stable version fingerprint for tools. |
| `sdkProtocolClient` | [internal/mcp/client/protocol.go:32-40]() | Client for connecting to external MCP servers. |
| `NodeAPI` interface | [internal/nexusbridge/client.go:32-40]() | Interface used by Nexus Bridge to interact with the MCP layer. |

**Sources:** [internal/mcp/server.go](), [internal/mcp/client/protocol.go](), [internal/nexusbridge/client.go]()

---

# Page: HTTP Server, Auth & OAuth

# HTTP Server, Auth & OAuth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agentdock/server.go](cmd/agentdock/server.go)
- [internal/auth/bearer.go](internal/auth/bearer.go)
- [internal/auth/oauth.go](internal/auth/oauth.go)
- [internal/auth/oauth_manager.go](internal/auth/oauth_manager.go)
- [internal/auth/oauth_manager_test.go](internal/auth/oauth_manager_test.go)
- [internal/auth/oauth_test.go](internal/auth/oauth_test.go)
- [internal/auth/oauth_token_store.go](internal/auth/oauth_token_store.go)
- [internal/httpx/middleware.go](internal/httpx/middleware.go)
- [internal/httpx/oauth_authorize_page.go](internal/httpx/oauth_authorize_page.go)
- [internal/httpx/oauth_authorize_page.html](internal/httpx/oauth_authorize_page.html)
- [internal/httpx/oauth_authorize_page_test.go](internal/httpx/oauth_authorize_page_test.go)
- [internal/httpx/oauth_flow_test.go](internal/httpx/oauth_flow_test.go)
- [internal/httpx/runtime_api.go](internal/httpx/runtime_api.go)
- [internal/httpx/runtime_mcp_api_test.go](internal/httpx/runtime_mcp_api_test.go)
- [internal/httpx/runtime_skill_files_test.go](internal/httpx/runtime_skill_files_test.go)
- [internal/httpx/server.go](internal/httpx/server.go)
- [internal/httpx/server_test.go](internal/httpx/server_test.go)
- [internal/httpx/status_page.go](internal/httpx/status_page.go)
- [internal/httpx/status_page.html](internal/httpx/status_page.html)
- [internal/httpx/status_page_test.go](internal/httpx/status_page_test.go)
- [internal/mcp/app.html](internal/mcp/app.html)

</details>



The AgentDock HTTP server serves as the primary gateway for all external interactions, including Model Context Protocol (MCP) communication, internal runtime management, and secure artifact delivery. It implements a robust authentication layer supporting both static bearer tokens and a full OAuth2 PKCE flow for dynamic client registration.

## Server Architecture & Entrypoint

The HTTP server is initialized via `httpx.Serve`, which configures the routing table, middleware, and lifecycle management. The server uses a standard `http.ServeMux` but wraps it in defensive middleware for logging and security hardening [internal/httpx/server.go:20-62]().

### Core Endpoints

| Endpoint | Purpose | Auth Requirement |
| :--- | :--- | :--- |
| `/` | HTML Status Page (Self-contained) | None |
| `/healthz` | JSON health check and version info | None |
| `/.well-known/mcp.json` | MCP Server Card for discovery | None |
| `/mcp` | Main MCP JSON-RPC endpoint | Token or OAuth |
| `/artifacts/public/*` | Secure artifact file server | HMAC Signed URL |
| `/oauth/*` | OAuth2 Authorization & Token endpoints | Password (Authz) |
| `/internal/runtime/*` | Management API (Tasks, Skills, Status) | Token or OAuth |

### Server Hardening
The server is configured with defensive timeouts to prevent resource exhaustion attacks:
- **ReadHeaderTimeout**: 10s [internal/httpx/server.go:91]()
- **ReadTimeout**: 15s [internal/httpx/server.go:92]()
- **IdleTimeout**: 60s [internal/httpx/server.go:93]()
- **MaxHeaderBytes**: 1MB [internal/httpx/server.go:94]()
- **Body Limit**: Requests to the MCP and Runtime API are capped (e.g., 1MB for MCP, 64KB for Runtime POSTs) [internal/httpx/server_test.go:97-106](), [internal/httpx/runtime_api.go:75]().

**Sources:** `internal/httpx/server.go` [20-96](), `internal/httpx/runtime_api.go` [19-30](), `internal/httpx/status_page.go` [39-56]().

---

## Authentication Mechanisms

AgentDock supports two primary authentication modes, which can be active simultaneously depending on the `AGENTDOCK_AUTH_TOKEN` and `AGENTDOCK_OAUTH_ENABLED` configurations [internal/httpx/server.go:21-29]().

### 1. Static Bearer Token
If `AGENTDOCK_AUTH_TOKEN` is set, the server expects an `Authorization: Bearer <token>` header. The `auth.Bearer` struct handles validation [internal/httpx/runtime_api.go:33-41]().

### 2. OAuth2 with PKCE
AgentDock implements a full OAuth2 stack tailored for local AI agents, utilizing **Proof Key for Code Exchange (PKCE)** to secure the flow without requiring client secrets.

#### OAuth Data Flow (Natural Language to Code Space)

```mermaid
sequenceDiagram
    participant Client as "MCP Client (e.g. Claude Desktop)"
    participant Server as "httpx.Serve /oauth"
    participant Store as "auth.OAuthStore"
    participant Persistent as "auth.PersistentOAuthStore"

    Note over Client, Server: Dynamic Registration
    Client->>Server: POST /register (client_metadata)
    Server->>Store: RegisterClient()
    Store->>Persistent: persistStateLocked()
    Server-->>Client: 201 Created (client_id)

    Note over Client, Server: Authorization (PKCE)
    Client->>Server: GET /oauth/authorize (code_challenge)
    Server->>Server: handleAuthorize (Password Prompt)
    Server-->>Client: 302 Redirect (code)

    Note over Client, Server: Token Exchange
    Client->>Server: POST /oauth/token (code_verifier)
    Server->>Store: ExchangeCode()
    Store->>Store: VerifyPKCE()
    Server-->>Client: 200 OK (access_token, refresh_token)
```

**Sources:** `internal/auth/oauth.go` [35-112](), `internal/httpx/oauth_flow_test.go` [21-172](), `internal/httpx/server.go` [22-29]().

---

## OAuth Persistence & Store

The `OAuthStore` manages the lifecycle of clients, authorization codes, and grants. To ensure that agent connections survive restarts, AgentDock uses a `PersistentOAuthStore` which flushes state to `oauth/state-v1.json` [internal/httpx/server.go:24-28]().

### Data Entities
- **OAuthClientRegistration**: Stores client metadata and allowed redirect URIs [internal/auth/oauth.go:70-76]().
- **OAuthGrant**: Tracks the relationship between a client and the resource, including token hashes and expiration [internal/auth/oauth.go:57-68]().
- **OAuthCode**: Temporary storage for authorization codes and their associated PKCE challenges [internal/auth/oauth.go:47-55]().

### Security Features
- **Token Hashing**: Access tokens are stored as SHA-256 hashes to prevent leakage from the state file [internal/auth/oauth.go:60]().
- **Signing Key**: Refresh tokens are signed using a persistent key (often derived from `AGENTDOCK_OAUTH_TOKEN_SECRET`) to prevent tampering [internal/auth/oauth.go:114-125]().
- **Pruning**: The store automatically prunes expired codes and idle clients (180-day TTL) [internal/auth/oauth.go:206-212](), [internal/auth/oauth.go:31]().

**Sources:** `internal/auth/oauth.go` [23-96](), `internal/auth/oauth_token_store.go` [1-50]().

---

## Runtime API Dispatcher

The `/internal/runtime/*` endpoints provide a programmatic interface to the AgentDock core. Rather than mapping every sub-resource to a unique Go handler, AgentDock uses a **Dispatcher** pattern [internal/httpx/runtime_api.go:56-61]().

### Dispatch Flow (Code Entity Space)

```mermaid
graph TD
    A["httpx.runtimeAPIHandler"] -- "Extracts" --> B["runtimeapi.Request"]
    B -- "Method, Path, Body" --> C["runtimeapi.Dispatch"]
    C -- "GET /internal/runtime/status" --> D["handleStatus"]
    C -- "GET /internal/runtime/tasks" --> E["handleTasks"]
    C -- "POST /internal/runtime/skills" --> F["handleSkillInstall"]
    D & E & F -- "Return" --> G["runtimeapi.Result"]
    G -- "JSON Encode" --> H["http.ResponseWriter"]
```

### Request Validation
The dispatcher enforces strict method allowed checks based on the path using `runtimeapi.MethodAllowed` [internal/httpx/runtime_api.go:36-40](). For example:
- `GET /internal/runtime/skills` is allowed.
- `DELETE /internal/runtime/skills` is rejected with `405 Method Not Allowed`.

**Sources:** `internal/httpx/runtime_api.go` [32-68](), `internal/httpx/server.go` [55]().

---

## Public Artifacts & Security

The `publicartifacts.Store` handles serving files generated by tools (like browser screenshots or media exports).

- **HMAC Enforcement**: Artifacts are served from `/artifacts/public/`. Access requires a valid signature in the URL to prevent unauthorized browsing of the artifacts directory [internal/httpx/server.go:50-52]().
- **CSP Sandboxing**: When serving HTML or SVG artifacts, the server applies a restrictive Content-Security-Policy to prevent XSS within the artifact context.
- **Cleanup**: The server triggers a cleanup of old artifacts on startup, typically enforcing a 24-hour retention policy [internal/httpx/server.go:35-37]().

**Sources:** `internal/httpx/server.go` [31-37](), `internal/publicartifacts/store.go` [1-100]().

---

# Page: MCP Apps & UI Resources

# MCP Apps & UI Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agentdock/server.go](cmd/agentdock/server.go)
- [internal/app/mcp_apps.go](internal/app/mcp_apps.go)
- [internal/httpx/runtime_mcp_api_test.go](internal/httpx/runtime_mcp_api_test.go)
- [internal/mcp/app.html](internal/mcp/app.html)
- [internal/mcp/apps.go](internal/mcp/apps.go)
- [internal/mcp/apps_test.go](internal/mcp/apps_test.go)

</details>



AgentDock serves rich, interactive UI components as MCP resources, enabling AI agents to provide structured visual feedback and interactive widgets within supporting client interfaces. This system bridges the gap between raw tool output and a polished user experience by binding specific tool results to specialized HTML templates.

## Overview & Architecture

The MCP Apps system allows AgentDock to register a set of virtual resources that contain HTML, CSS, and JavaScript. These resources are designed to render specific types of data (e.g., file diffs, task progress, browser snapshots) in a sandboxed environment.

### Data Flow

1.  **Tool Execution**: A tool (e.g., `file_edit`) is executed by the `app.Runtime`.
2.  **UI Binding**: The `app.Runtime` identifies if a `UIBinding` exists for the tool [internal/app/mcp_apps.go:12-21]().
3.  **Resource Advertisement**: The `mcp.Server` advertises these resources via the `appResourceDefinitions` registry [internal/mcp/apps.go:22-88]().
4.  **Client Rendering**: Supporting MCP clients (like NexusDock) request the resource URI and render the returned HTML template within an iframe.
5.  **PostMessage Interaction**: The UI component communicates with the host environment using a standard `postMessage` protocol for interactivity.

### Natural Language to Code Entity Space

The following diagram maps the conceptual UI components to their implementation entities within the codebase.

**UI Resource Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["File Change UI"]
        B["Task Progress UI"]
        C["Artifact Summary UI"]
        D["Recall Search UI"]
    end

    subgraph "Code Entity Space (internal/mcp/apps.go)"
        A1["protocol.FileChangeUIResourceURI"]
        B1["protocol.TaskProgressUIResourceURI"]
        C1["protocol.ArtifactUIResourceURI"]
        D1["protocol.RecallUIResourceURI"]
        
        REG["appResourceDefinitions()"]
        TMP["mcpAppHTMLTemplate"]
    end

    subgraph "Tool Bindings (internal/app/mcp_apps.go)"
        T1["file_edit"]
        T2["task_manage"]
        T3["file_publish"]
        T4["recall_write"]
        BIND["toolUIBindings"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    T1 --> BIND
    T2 --> BIND
    T3 --> BIND
    T4 --> BIND

    BIND --> A1
    BIND --> B1
    BIND --> C1
    BIND --> D1

    A1 --> REG
    B1 --> REG
    C1 --> REG
    D1 --> REG
    REG --> TMP
```
**Sources:** [internal/mcp/apps.go:22-88](), [internal/app/mcp_apps.go:12-21](), [internal/mcp/apps.go:189]()

## The Resource Registry

The `mcp.Server` maintains a registry of "App Resources". These are not physical files on disk but virtual resources served via the MCP `resources/read` request.

### appResourceDefinition
Each UI app is defined by the `appResourceDefinition` struct:
- `URI`: The unique MCP resource identifier (e.g., `mcp://agentdock/apps/file-change`).
- `Name`: A slug for the app.
- `Title`: Human-readable title.
- `HTML`: The full HTML content generated from the shared template.

**Key Functions:**
- `appResourceDefinitions()`: Returns the list of available UI resources based on current configuration (e.g., Nexus connectivity or ACP status) [internal/mcp/apps.go:22-88]().
- `registerAppResources()`: Iterates through definitions and calls `s.sdk.AddResource` to hook into the MCP SDK [internal/mcp/apps.go:107-127]().

**Sources:** [internal/mcp/apps.go:14-20](), [internal/mcp/apps.go:22-88](), [internal/mcp/apps.go:107-127]()

## Tool-to-UI Bindings

The `toolUIBindings` map in `internal/app/mcp_apps.go` defines which tools are associated with which UI resources. When an agent calls a tool, the client can use this metadata to determine which UI to render for the result.

| Tool Name | Resource URI | Purpose |
| :--- | :--- | :--- |
| `agentdock_context` | `protocol.ContextUIResourceURI` | Summary of agent capabilities |
| `file_edit` | `protocol.FileChangeUIResourceURI` | Visual diff of file changes |
| `task_manage` | `protocol.TaskProgressUIResourceURI` | Checkpoint and step status |
| `mcp_tool_call` | `protocol.DynamicMCPUIResourceURI` | External tool execution view |
| `file_publish` | `protocol.ArtifactUIResourceURI` | Download links for generated files |

**Sources:** [internal/app/mcp_apps.go:12-21]()

## HTML Template System

AgentDock uses a single, embedded HTML template (`app.html`) to serve all UI resources. This template is populated at runtime with specific "View" identifiers.

### Template Injection
The function `mcpAppHTML(view, title)` performs a string replacement on `{{VIEW}}` and `{{TITLE}}` markers within the template [internal/mcp/apps.go:184-186](). The template is embedded into the binary using `//go:embed` [internal/mcp/apps.go:188-189]().

### Security & CSP
To protect the host and the agent, every UI resource is served with strict Content Security Policy (CSP) metadata [internal/mcp/apps.go:159-171]():
- `default-src 'none'`
- `style-src 'unsafe-inline'`
- `script-src 'unsafe-inline'`
- `img-src data:`
- `connect-src 'none'` (preventing unauthorized network calls from the widget)

The `appResourceMeta` function also attaches the `widgetDomain` derived from the `OAuthServerURL` to ensure the client can validate the origin of the resource [internal/mcp/apps.go:159-182]().

**Sources:** [internal/mcp/apps.go:159-186](), [internal/mcp/app.html:6-6]()

## Nexus Bridge Interface

The `ReadAppResource` method serves as a bridge for the `nexusbridge` package to retrieve UI components for remote consumption.

**Implementation Flow**
```mermaid
sequenceDiagram
    participant Nexus as NexusBridge
    participant Server as mcp.Server
    participant Def as appResourceDefinitions

    Nexus->>Server: ReadAppResource(uri)
    Server->>Def: Get definitions
    Def-->>Server: []appResourceDefinition
    Server->>Server: Match URI & Generate Meta
    Server-->>Nexus: map[string]any (HTML + CSP Meta)
```

This interface intentionally restricts access to only AgentDock-owned UI resources, preventing arbitrary file system access through this specific bridge path [internal/mcp/apps.go:131-148]().

**Sources:** [internal/mcp/apps.go:131-148](), [internal/mcp/apps.go:92-105]()

## UI Interaction Protocol

Interaction within the UI (e.g., toggling a diff view, expanding a task step) is handled by the client-side JavaScript within `app.html`.

1.  **Initialization**: The client host sends the tool result data to the iframe via `window.postMessage`.
2.  **Rendering**: The script inside the iframe listens for the message, parses the JSON data, and updates the DOM based on the `{{VIEW}}` type.
3.  **State Management**: The UI is generally read-only for tool results, but interactive elements like the `compact-toggle` [internal/mcp/app.html:11-11]() allow users to expand/collapse details locally within the iframe.

**Sources:** [internal/mcp/app.html:11-15]()

---

# Page: Tool Implementations

# Tool Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/acp_tools_test.go](internal/app/acp_tools_test.go)
- [internal/app/runtime.go](internal/app/runtime.go)
- [internal/app/runtime_validation_test.go](internal/app/runtime_validation_test.go)
- [internal/app/specs.go](internal/app/specs.go)
- [internal/mcp/registry.go](internal/mcp/registry.go)
- [internal/mcp/registry_test.go](internal/mcp/registry_test.go)
- [internal/tool/recall/memory.go](internal/tool/recall/memory.go)
- [internal/tool/recall/recall.go](internal/tool/recall/recall.go)

</details>



This page provides a high-level overview of the tool categories exposed to AI agents within the AgentDock environment. The runtime utilizes a hub-and-spoke model where the `app.Runtime` struct coordinates various specialized service packages, each responsible for a specific domain of agent capabilities.

Tools are registered via `ToolSpec` objects which bind descriptions, JSON schemas (contracts), and implementation handlers [internal/app/specs.go:23-33](). The runtime enforces strict input validation against these schemas before dispatching calls to the underlying services [internal/app/runtime.go:208-212]().

### Tool Registry Architecture

The following diagram illustrates how natural language tool requests are bridged to internal code entities through the `Runtime` dispatcher.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_REQ["Agent Tool Call (e.g., 'read_file')"]
        NL_ARGS["JSON Arguments"]
    end

    subgraph "Code Entity Space: internal/app"
        RT["Runtime Struct"]
        VAL["InputValidator"]
        SPEC["ToolSpec Registry"]
        DISP["Call() Method"]
    end

    subgraph "Code Entity Space: internal/tool/*"
        FS["toolfile.Service"]
        CMD["toolcommand.Service"]
        REC["toolrecall.Service"]
        TSK["tooltask.Service"]
    end

    NL_REQ --> DISP
    NL_ARGS --> VAL
    DISP --> SPEC
    VAL -- "Validates" --> DISP
    DISP -- "Dispatches to" --> FS
    DISP -- "Dispatches to" --> CMD
    DISP -- "Dispatches to" --> REC
    DISP -- "Dispatches to" --> TSK
```
**Sources:** [internal/app/runtime.go:34-55](), [internal/app/specs.go:23-33](), [internal/app/runtime_validation_test.go:132-143]()

---

### Tool Categories

#### 3.1 [File System Tools](#3.1)
Handles all interactions with the local filesystem. These tools operate within a bounded abstraction enforced by the `workspace` package to ensure security. Key operations include reading, writing, and atomic patching of files.
*   **Key Tools:** `read_file`, `file_edit`, `list_dir`, `git_apply_patch`.
*   **Implementation:** [internal/app/runtime.go:90]().

#### 3.2 [Command Execution Tools](#3.2)
Provides a managed environment for executing shell commands. It supports both synchronous and asynchronous modes, session persistence, and PTY/ConPTY support for interactive-like output.
*   **Key Tools:** `exec_command`.
*   **Implementation:** [internal/app/runtime.go:89]().

#### 3.3 [Browser Automation Tools](#3.3)
Exposes a headless Chrome instance via the Chrome DevTools Protocol (CDP). It allows agents to navigate the web, interact with DOM elements, and capture visual snapshots.
*   **Key Tools:** `browser_action`, `browser_snapshot`.
*   **Implementation:** [internal/app/runtime.go:93-96]().

#### 3.4 [Recall & Memory Tools](#3.4)
Integrates with the NexusDock backend to provide long-term semantic memory. It supports searching through past interactions, reading/writing "cards" (structured facts), and maintaining the memory index.
*   **Key Tools:** `recall_search`, `recall_read`, `recall_write`, `recall_maintain`.
*   **Implementation:** [internal/tool/recall/recall.go:21-155](), [internal/app/runtime.go:97]().

#### 3.5 [Task Management & Evolution Tools](#3.5)
Manages the lifecycle of complex, multi-step agent tasks. It tracks state transitions and hooks into the evolution system to learn from successful workflows.
*   **Key Tools:** `task_manage`.
*   **Implementation:** [internal/app/runtime.go:99]().

#### 3.6 [Skill Management Tools](#3.6)
Handles the installation and activation of "Skills"—bundles of specialized tools and environment configurations. This includes the bootstrap process for core system skills.
*   **Key Tools:** `skill_package`.
*   **Implementation:** [internal/app/runtime.go:70]().

#### 3.7 [ACP (Agent Control Protocol) Tools](#3.7)
Facilitates communication with sub-agents or specialized process runtimes using a JSON-RPC based protocol. It manages session states, steering, and interaction flows.
*   **Key Tools:** `acp_session`, `acp_prompt`, `acp_interaction`.
*   **Implementation:** [internal/app/runtime.go:100-124](), [internal/app/acp_tools_test.go:12-26]().

#### 3.8 [Media & MCP Management Tools](#3.8)
A collection of utility tools for handling media (images) and dynamically managing external Model Context Protocol (MCP) servers.
*   **Key Tools:** `view_image`, `mcp_manage`, `mcp_tool_call`.
*   **Implementation:** [internal/app/runtime.go:91-92]().

---

### Tool Execution Flow

The `Runtime` serves as the central orchestrator, ensuring that every tool call passes through a standardized pipeline of validation and lifecycle management.

**Tool Execution Pipeline**
```mermaid
sequenceDiagram
    participant A as Agent (MCP Client)
    participant R as app.Runtime
    participant V as toolcontract.InputValidator
    participant S as Tool Service (e.g. toolfile)

    A->>R: Call(ctx, "read_file", args)
    R->>V: validateToolArguments("read_file", args)
    alt Invalid Arguments
        V-->>R: Validation Error
        R-->>A: ToolError (INVALID_ARGUMENT)
    else Valid Arguments
        R->>S: Handler(ctx, runtime, args)
        S-->>R: toolcore.Result
        R-->>A: JSON Result
    end
```
**Sources:** [internal/app/runtime.go:208-220](), [internal/app/runtime_validation_test.go:132-143](), [internal/app/specs.go:127-150]()

---

# Page: File System Tools

# File System Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/acp/notifications.go](internal/acp/notifications.go)
- [internal/acp/notifications_privacy_test.go](internal/acp/notifications_privacy_test.go)
- [internal/tool/file/ignore.go](internal/tool/file/ignore.go)
- [internal/tool/file/ignore_test.go](internal/tool/file/ignore_test.go)
- [internal/tool/file/runtime_files.go](internal/tool/file/runtime_files.go)
- [internal/tool/file/runtime_files_unix_test.go](internal/tool/file/runtime_files_unix_test.go)
- [internal/tool/file/wsl_files_windows.go](internal/tool/file/wsl_files_windows.go)
- [internal/workspace/workspace.go](internal/workspace/workspace.go)
- [internal/workspace/workspace_test.go](internal/workspace/workspace_test.go)
- [internal/workspace/workspace_windows_test.go](internal/workspace/workspace_windows_test.go)

</details>



The File System subsystem provides a secure, bounded, and cross-platform abstraction for file operations. It enables AI agents to interact with the host filesystem and WSL (Windows Subsystem for Linux) environments while enforcing path safety, respecting ignore patterns, and ensuring atomic operations for file editing.

## Workspace & Path Resolution

The `workspace.Workspace` struct is the central authority for path resolution [internal/workspace/workspace.go:12-16](). It enforces a "bounded" file abstraction where paths are resolved relative to a root directory, while still allowing explicit access to absolute paths or home directories if permitted.

### Key Resolution Logic
*   **Root Enforcement**: The workspace refuses to use the filesystem root (e.g., `/` or `C:\`) as its base [internal/workspace/workspace.go:44-46]().
*   **Symlink Evaluation**: `ResolveExisting` uses `filepath.EvalSymlinks` to ensure the final path reflects the real location on disk [internal/workspace/workspace.go:122-126]().
*   **Write Safety**: `ResolveForWrite` ensures that the parent directory of a new file exists and is not a restricted location [internal/workspace/workspace.go:128-150]().
*   **Platform Neutrality**: It handles `~/` and `~\` expansions across Windows and Unix-like systems [internal/workspace/workspace.go:101-119]().

### Data Flow: Path Resolution
The following diagram shows how a raw string from a tool call is transformed into a secure absolute path.

**Path Resolution Pipeline**
```mermaid
graph TD
    "Input String"["Raw Path String"] --> "workspace.resolve()"["workspace.resolve(raw, mustExist)"]
    "workspace.resolve()" --> "HomeExpansion"["Home Expansion (~/)"]
    "workspace.resolve()" --> "CWDJoining"["Join with DefaultCWD"]
    "HomeExpansion" --> "filepath.Clean()"["filepath.Clean()"]
    "CWDJoining" --> "filepath.Clean()"
    "filepath.Clean()" --> "EvalSymlinks"["filepath.EvalSymlinks()"]
    "EvalSymlinks" --> "PathStruct"["workspace.Path {Abs, Display, Exists}"]
```
Sources: [internal/workspace/workspace.go:92-150](), [internal/workspace/workspace.go:18-22]()

## Tool Implementations

The `file.Service` implements the core logic for the MCP tools.

### File Reading (`read_file`)
The `ReadFile` function performs bounded reads to prevent memory exhaustion.
*   **Limit Enforcement**: It uses `readBoundedFile` with a hard limit (`maxTextFileReadBytes`) [internal/tool/file/runtime_files.go:46-49]().
*   **Binary Detection**: Tools will block if the file content is detected as binary [internal/tool/file/runtime_files.go:62-64]().
*   **Pagination**: Supports `StartLine` and `EndLine` parameters, returning a `next_start_line` for large files [internal/tool/file/runtime_files.go:69-77]().

### Directory Listing (`list_dir`)
`ListDir` provides a recursive view of the filesystem with built-in filtering.
*   **Depth Control**: Configurable `max_depth` (default 1, max 20) [internal/tool/file/runtime_files.go:105]().
*   **Ignore Logic**: Automatically skips `.git` directories and paths matching `.gitignore` rules [internal/tool/file/runtime_files.go:147-206]().
*   **Permission Handling**: If a subdirectory is unreadable, it is added to `skipped_paths` rather than failing the entire operation [internal/tool/file/runtime_files.go:160-168]().

### Ignore Pattern Matching
The `ignoreMatcher` implements the `.gitignore` specification, including support for nested ignore files and `!negation` rules [internal/tool/file/ignore.go:10-14]().

**Entity Mapping: Ignore Logic**
```mermaid
graph LR
    subgraph "Logic Entities"
        "Rule"["gitignoreRule"]
        "Matcher"["ignoreMatcher"]
    end
    subgraph "Code Entities"
        "parseGitignoreRule"["parseGitignoreRule()"]
        "loadIgnoreRules"["loadIgnoreRules()"]
        "Ignored"["ignoreMatcher.Ignored()"]
    end
    "Rule" --- "parseGitignoreRule"
    "Matcher" --- "loadIgnoreRules"
    "Matcher" --- "Ignored"
```
Sources: [internal/tool/file/ignore.go:10-23](), [internal/tool/file/ignore.go:34-49]()

## WSL File Operations

On Windows hosts, AgentDock supports file operations inside WSL distributions using a Python-based helper script (`wsl_file_helper.py`) [internal/tool/file/wsl_files_windows.go:20-21]().

### Execution Flow
1.  **Path Conversion**: Windows-style paths (e.g., `C:\Users`) are converted to WSL mount points (e.g., `/mnt/c/Users`) using `workspace.WindowsPathToWSL` [internal/tool/file/wsl_files_windows.go:55-57]().
2.  **Helper Invocation**: The system executes `wsl.exe --distribution <name> --exec python3 -c ...` [internal/tool/file/wsl_files_windows.go:82]().
3.  **JSON Communication**: Request parameters are piped via `stdin`, and the helper returns a JSON `Result` via `stdout` [internal/tool/file/wsl_files_windows.go:93-133]().
4.  **Error Translation**: WSL-specific errors (e.g., `CROSS_DEVICE_MOVE`) are mapped to standard tool error phases [internal/tool/file/wsl_files_windows.go:25-45]().

Sources: [internal/tool/file/wsl_files_windows.go:69-124]()

## Security and Constraints

| Feature | Enforcement Mechanism |
| :--- | :--- |
| **Path Traversal** | `filepath.Clean` and `workspace.resolve` boundary checks [internal/workspace/workspace.go:120-150]() |
| **Memory Safety** | `maxTextFileReadBytes` (typically 4MB) limit on file reads [internal/tool/file/runtime_files.go:46]() |
| **Process Leaks** | Context timeouts (60s) for WSL operations [internal/tool/file/wsl_files_windows.go:88-89]() |
| **Hidden Files** | `IncludeHidden` flag in `ListRequest` (defaults to false) [internal/tool/file/runtime_files.go:189-194]() |
| **Binary Data** | `looksBinary` check prevents agents from reading executable/blob data as text [internal/tool/file/runtime_files.go:62-64]() |

Sources: [internal/tool/file/runtime_files.go:1-250](), [internal/workspace/workspace.go:1-204]()

---

# Page: Command Execution Tools

# Command Execution Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [internal/acp/process_start_unix.go](internal/acp/process_start_unix.go)
- [internal/acp/process_start_windows.go](internal/acp/process_start_windows.go)
- [internal/acp/process_start_windows_test.go](internal/acp/process_start_windows_test.go)
- [internal/process/process_unix.go](internal/process/process_unix.go)
- [internal/process/process_windows.go](internal/process/process_windows.go)
- [internal/process/process_windows_test.go](internal/process/process_windows_test.go)
- [internal/tool/command/close.go](internal/tool/command/close.go)
- [internal/tool/command/command.go](internal/tool/command/command.go)
- [internal/tool/command/command_env_other.go](internal/tool/command/command_env_other.go)
- [internal/tool/command/command_env_other_test.go](internal/tool/command/command_env_other_test.go)
- [internal/tool/command/command_env_test.go](internal/tool/command/command_env_test.go)
- [internal/tool/command/command_env_windows.go](internal/tool/command/command_env_windows.go)
- [internal/tool/command/command_env_windows_test.go](internal/tool/command/command_env_windows_test.go)
- [internal/tool/command/command_invocation.go](internal/tool/command/command_invocation.go)
- [internal/tool/command/command_invocation_test.go](internal/tool/command/command_invocation_test.go)
- [internal/tool/command/command_path_darwin.go](internal/tool/command/command_path_darwin.go)
- [internal/tool/command/command_path_darwin_test.go](internal/tool/command/command_path_darwin_test.go)
- [internal/tool/command/command_path_other.go](internal/tool/command/command_path_other.go)
- [internal/tool/command/session/runner.go](internal/tool/command/session/runner.go)
- [internal/tool/command/session/session.go](internal/tool/command/session/session.go)
- [internal/tool/command/session/session_test.go](internal/tool/command/session/session_test.go)
- [internal/tool/command/session/session_windows_test.go](internal/tool/command/session/session_windows_test.go)

</details>



The `exec_command` tool and its underlying session management system provide the core capability for AI agents to interact with the host operating system. This system manages process lifecycles, handles multi-platform differences (Windows, macOS, Linux, and WSL), and provides robust output buffering and terminal emulation.

## Service Architecture and Execution Flow

The command execution system is centered around the `command.Service` and a `session.Store`. It supports three execution modes to balance responsiveness with the need for long-running tasks.

### Execution Modes
*   **Sync (`sync`)**: The tool call blocks until the command completes or the request context is canceled [internal/tool/command/command.go:124-129]().
*   **Async (`async`)**: The tool returns immediately with a `session_id`, allowing the agent to poll for results later [internal/tool/command/command.go:122-123]().
*   **Auto (`auto`)**: The default mode. The command runs synchronously for a short "yield" duration (default 5s). If it exceeds this threshold, it automatically transitions to a background session and returns the current state [internal/tool/command/command.go:130-139]().

### Data Flow: Natural Language to Code Entity
The following diagram maps the logical components of a command execution request to the specific Go entities that handle them.

**Command Execution Dispatch**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["'Run npm install'"]
        Mode["'Run in background'"]
    end

    subgraph "Code Entity Space (internal/tool/command)"
        Request["ExecRequest struct"]
        SvcExec["Service.Exec()"]
        Invoc["commandInvocation struct"]
        Sess["session.Session struct"]
        Store["session.Store"]
    end

    Input --> Request
    Mode --> Request
    Request --> SvcExec
    SvcExec --> Invoc
    Invoc --> Sess
    Sess --> Store
    SvcExec -- "Returns" --> Result["Result (JSON Map)"]
```
Sources: [internal/tool/command/command.go:33-57](), [internal/tool/command/session/session.go:36-64]()

## Session Lifecycle and Management

Sessions are stored in a `session.Store`, which enforces resource limits and handles cleanup.

### Lifecycle States
1.  **Reserved**: A slot is taken in the `maxConcurrentCommandSessions` (limit: 32) before the process starts [internal/tool/command/command.go:59-69]().
2.  **Starting**: The process is being initialized. The `FinishStart` call marks the transition to a state where the process can be safely managed/killed [internal/tool/command/session/session.go:157-167]().
3.  **Running**: The process is active. Output is being buffered into internal `bytes.Buffer` fields [internal/tool/command/session/session.go:52-57]().
4.  **Exited/Timeout**: The process has terminated. Completed sessions are retained for 1 hour before pruning [internal/tool/command/command.go:23-24]().

### Output Buffering and Limits
To prevent memory exhaustion, the system imposes a **4MB cap** (`maxCommandOutputBytes`) on buffered output per session [internal/tool/command/command.go:28-29](). The `Snapshot` mechanism tracks total bytes produced versus bytes retained, reporting truncated or omitted data to the agent [internal/tool/command/session/session.go:66-85]().

Sources: [internal/tool/command/command.go:23-31](), [internal/tool/command/session/session.go:94-112](), [internal/tool/command/session/session.go:126-153]()

## Platform-Specific Implementation

The system utilizes specialized "Runners" and "Controllers" to handle process group management across different operating systems.

### Windows: Job Objects and ConPTY
On Windows, AgentDock uses **Job Objects** to ensure that a tree of processes (e.g., a shell and its children) is terminated atomically.
*   **Job Objects**: Processes are assigned to a Job Object with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` [internal/process/process_windows.go:61-70]().
*   **ConPTY**: If a TTY is requested, the system uses the Windows Pseudo Console (ConPTY) to provide a rich terminal environment [internal/tool/command/session/session_windows_test.go:47-63]().
*   **WSL Support**: The system can translate Windows paths to WSL paths (e.g., `C:\` to `/mnt/c/`) and forward environment variables via `WSLENV` [internal/tool/command/command_invocation.go:123-145]().

### Unix: Process Groups
On macOS and Linux, the system uses `setpgid` to create a new process group for each command. Termination is handled by sending `SIGKILL` to the negative PID (representing the entire group) [internal/process/process_unix.go:18-20](), [internal/process/process_unix.go:38-49]().

### Environment Preparation
*   **macOS**: The `PATH` is augmented to include common locations like `/opt/homebrew/bin` and `/usr/local/bin` to ensure developer tools are accessible [internal/tool/command/command_path_darwin.go:11-17]().
*   **Security**: Sensitive host environment variables like `PYTHONPATH`, `NODE_OPTIONS`, and `JAVA_TOOL_OPTIONS` are explicitly blocked from leaking into the command environment to prevent code injection [internal/tool/command/command_env_windows_test.go:99-120]().

**Process Controller Abstraction**
```mermaid
classDiagram
    class Controller {
        <<Interface>>
        +Terminate() error
        +Close() error
    }
    class WindowsController {
        -job windows.Handle
        -pid uint32
        +Terminate()
    }
    class UnixController {
        -pid int
        +Terminate()
    }
    Controller <|-- WindowsController
    Controller <|-- UnixController
```
Sources: [internal/process/process_windows.go:18-24](), [internal/process/process_unix.go:13-15](), [internal/tool/command/command_path_darwin.go:9-19]()

## Graceful Shutdown Sequence

The `Service.Close` sequence is designed to prevent "zombie" processes by ensuring all startup operations complete before triggering a global kill.

1.  **BeginClose**: Sets the `closing` flag in the `Store` to reject new reservations [internal/tool/command/close.go:11-16]().
2.  **WaitForStarts**: Waits up to 3 seconds for sessions in the "Starting" window to finish initialization [internal/tool/command/close.go:18-32]().
3.  **WaitForReservations**: Waits for foreground (sync) commands to either finish or transition to the store [internal/tool/command/close.go:42-43]().
4.  **KillAll**: Iterates through all tracked sessions and invokes their respective `Controller.Terminate()` methods [internal/tool/command/close.go:54-56]().

Sources: [internal/tool/command/close.go:9-58](), [internal/tool/command/session/session.go:169-201]()

---

# Page: Browser Automation Tools

# Browser Automation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/browser_integration_test.go](internal/app/browser_integration_test.go)
- [internal/app/evolution_test.go](internal/app/evolution_test.go)
- [internal/buildinfo/buildinfo.go](internal/buildinfo/buildinfo.go)
- [internal/tool/browser/actions.go](internal/tool/browser/actions.go)
- [internal/tool/browser/browser_integration_test.go](internal/tool/browser/browser_integration_test.go)
- [internal/tool/browser/diagnostics.go](internal/tool/browser/diagnostics.go)
- [internal/tool/browser/diagnostics_test.go](internal/tool/browser/diagnostics_test.go)
- [internal/tool/browser/errors.go](internal/tool/browser/errors.go)
- [internal/tool/browser/service.go](internal/tool/browser/service.go)
- [internal/tool/browser/service_test.go](internal/tool/browser/service_test.go)
- [internal/tool/browser/snapshot.go](internal/tool/browser/snapshot.go)

</details>



The Browser Automation subsystem provides high-level tools for AI agents to interact with web pages. It leverages the **Chrome DevTools Protocol (CDP)** via the `chromedp` library to manage browser lifecycles, execute complex action sequences, and capture detailed page snapshots for agent reasoning.

## Service Initialization & Discovery

The `browser.Service` acts as the central coordinator for all browser-related operations. It manages a table of active sessions and handles the discovery of local browser executables or remote CDP endpoints.

### Executable Discovery
The service identifies usable browsers (Chrome, Chromium, or Edge) based on the host platform.
*   **Auto-discovery**: It searches standard installation paths for supported browsers [internal/tool/browser/service_test.go:79-89]().
*   **Explicit Path**: Users can override discovery by providing a specific path via `AGENTDOCK_BROWSER_EXECUTABLE_PATH` [internal/app/browser_integration_test.go:20-23]().

### CDP Discovery
AgentDock can connect to existing browser instances already exposing a CDP interface.
*   **Discovery Loop**: The service can be configured to discover CDP endpoints on the loopback interface [internal/tool/browser/service.go:33-34]().
*   **Trust Boundary**: External CDP URLs are validated to ensure they remain within the loopback trust boundary unless explicitly configured otherwise [internal/tool/browser/service.go:105-108]().

### Browser Tool Architecture
The following diagram illustrates the relationship between the `app.Runtime`, the `browser.Service`, and the underlying CDP implementation.

**Browser Automation Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Intent"]
        B["Browser Session"]
        C["Page Snapshot"]
    end

    subgraph "Code Entity Space"
        R["app.Runtime"]
        S["browser.Service"]
        SN["browser.session"]
        D["browser.diagnostics"]
        
        R -- "Call('browser_session')" --> S
        S -- "Manages" --> SN
        SN -- "ListenTarget" --> D
        
        S -- "chromedp.NewContext" --> CD["chromedp (CDP)"]
    end

    A --> R
    B --> SN
    C --> S
```
Sources: [internal/tool/browser/service.go:25-45](), [internal/tool/browser/service.go:109-124](), [internal/tool/browser/diagnostics.go:49-51]()

## Session Management

Browser interactions are organized into sessions, identified by a unique `session_id`. Each session maintains its own `chromedp` context, allocator, and profile state.

### Launch & Reuse Modes
1.  **Ephemeral**: A temporary profile is created and deleted after the session closes [internal/tool/browser/service.go:136-140]().
2.  **Persistent**: A `profile_id` is provided, allowing cookies and local storage to persist across sessions [internal/tool/browser/service.go:130-135]().
3.  **External**: Connects to an existing browser via a `CDPURL`. In this mode, profile mutations (like injecting cookies) are rejected [internal/tool/browser/service_test.go:39-51]().

### Lifecycle Control
*   **Start**: Initializes the browser process and opens a target URL [internal/tool/browser/service.go:47-62]().
*   **Close**: Gracefully shuts down the browser and releases profile locks [internal/tool/browser/service.go:44-50]().
*   **Cleanup**: A background process removes stale sessions (default age 6 hours) to prevent resource leaks [internal/tool/browser/service.go:14-15](), [internal/tool/browser/service_test.go:125-137]().

## Browser Actions & Execution

The `browser_act` tool allows executing a sequence of actions in a single call. This minimizes the latency of round-trips between the agent and the runtime.

### Supported Actions
| Action | Implementation |
| :--- | :--- |
| `goto` | Navigates to a URL and waits for lifecycle events (e.g., `load`, `DOMContentLoaded`) [internal/tool/browser/actions.go:111-116](). |
| `click` | Simulates a mouse click on a CSS selector [internal/tool/browser/actions.go:117-118](). |
| `fill` | Sets the value of an input field [internal/tool/browser/actions.go:119-120](). |
| `press` | Focuses an element and sends a keyboard key [internal/tool/browser/actions.go:121-128](). |
| `wait_for_selector` | Polls the DOM until a selector reaches a specific state (visible/hidden/attached) [internal/tool/browser/actions.go:131-132](). |
| `wait_for_response` | Intercepts network traffic to wait for a specific HTTP response [internal/tool/browser/actions.go:137-138](). |

### Action Flow
When `Service.act` is called, the service selects the target page and executes the actions sequentially. If `close_after` is set, the session is terminated immediately after the final action and snapshot capture [internal/tool/browser/actions.go:99-106]().

## Snapshot & Diagnostics

Snapshots provide the agent with a comprehensive view of the page state, including the DOM structure, visual screenshots, and execution errors.

### DOM Snapshotting
The system executes a custom JavaScript expression (`domSnapshotExpression`) within the page to extract:
*   **Interactive Elements**: Links, buttons, and inputs, including their accessibility names and CSS selectors [internal/tool/browser/snapshot.go:184-188]().
*   **Truncated Text**: The visible text content of the page, limited to a configurable maximum (default 8,000 chars) [internal/tool/browser/snapshot.go:64-70]().
*   **Metadata**: URL, Title, and Viewport dimensions [internal/tool/browser/snapshot.go:150-157]().

### Diagnostic Capture
The `diagnostics` struct listens to CDP events to record errors that occur during page execution:
*   **Console Errors**: Captured via `runtime.EventConsoleAPICalled` and `log.EventEntryAdded` [internal/tool/browser/diagnostics.go:95-112]().
*   **Network Failures**: Captured via `network.EventLoadingFailed`. It filters out "benign" aborts (e.g., 204 No Content responses on some platforms) [internal/tool/browser/diagnostics.go:84-93](), [internal/tool/browser/diagnostics_test.go:10-29]().
*   **Page Exceptions**: Unhandled JavaScript exceptions [internal/tool/browser/diagnostics.go:99-107]().

### Artifact Publishing Flow
When a screenshot is captured, it is published via the `ScreenshotPublisher` callback. This typically saves the PNG to the `public-artifacts` store and returns a stable URL [internal/tool/browser/snapshot.go:88-112]().

**Artifact Publishing Sequence**
```mermaid
sequenceDiagram
    participant R as app.Runtime
    participant S as browser.Service
    participant C as chromedp
    participant P as publicartifacts.Store

    R->>S: Call("browser_snapshot")
    S->>C: page.CaptureScreenshot()
    C-->>S: PNG Bytes
    S->>S: publishScreenshot(ctx, png, 200)
    S->>P: Publish("screenshot.png")
    P-->>S: ArtifactID / URL
    S-->>R: Snapshot + Artifact Info
```
Sources: [internal/tool/browser/snapshot.go:13-52](), [internal/tool/browser/snapshot.go:88-112](), [internal/app/browser_integration_test.go:96-99]()

## Error Handling

The browser subsystem uses a structured `browser.Error` type to categorize failures [internal/tool/browser/errors.go:42-48]().

| Error Code | Meaning |
| :--- | :--- |
| `BROWSER_NOT_FOUND` | No suitable browser executable could be located [internal/tool/browser/errors.go:6](). |
| `LAUNCH_FAILED` | The browser process failed to start or time out [internal/tool/browser/errors.go:7](). |
| `PROFILE_IN_USE` | Attempted to use a persistent profile already locked by another session [internal/tool/browser/errors.go:8](). |
| `SESSION_NOT_FOUND` | The provided `session_id` does not exist or has expired [internal/tool/browser/errors.go:9](). |
| `CDP_FAILED` | A protocol-level error occurred while communicating with the browser [internal/tool/browser/errors.go:14](). |

Sources: [internal/tool/browser/errors.go:5-16](), [internal/tool/browser/service_test.go:53-77]()

---

# Page: Recall & Memory Tools

# Recall & Memory Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/specs.go](internal/app/specs.go)
- [internal/mcp/registry.go](internal/mcp/registry.go)
- [internal/mcp/registry_test.go](internal/mcp/registry_test.go)
- [internal/tool/recall/context_index_test.go](internal/tool/recall/context_index_test.go)
- [internal/tool/recall/memory.go](internal/tool/recall/memory.go)
- [internal/tool/recall/memory_edit.go](internal/tool/recall/memory_edit.go)
- [internal/tool/recall/recall.go](internal/tool/recall/recall.go)
- [internal/tool/recall/recall_auto_test.go](internal/tool/recall/recall_auto_test.go)
- [internal/tool/skill/service_helpers_test.go](internal/tool/skill/service_helpers_test.go)

</details>



The Recall and Memory system provides a structured interface for agents to persist, search, and retrieve long-term information. Unlike local file operations, these tools integrate with the **NexusDock** backend to provide vector-based semantic search and structured "card" storage.

## Overview & Purpose

The Recall system serves as the agent's long-term memory, partitioned into two primary formats:
1.  **Cards**: Structured data (JSON-like) stored with specific titles and tags, typically used for facts, preferences, and entity definitions.
2.  **Markdown**: Unstructured text documents used for project notes, logs, and detailed documentation.

These tools are only available when AgentDock is paired with a NexusDock endpoint `[internal/app/specs.go:152-152]()`.

### Core Tools
| Tool | Purpose | Destructive |
| :--- | :--- | :--- |
| `recall_search` | Semantic search across all memory or specific kinds (cards/markdown). | No |
| `recall_read` | Retrieves the content of a specific memory path. | No |
| `recall_write` | Creates, updates, patches, or deletes memory entries. | Yes (conditionally) |
| `recall_maintain` | Administrative tasks: listing, linting, and reindexing embeddings. | No |

Sources: `[internal/tool/recall/recall.go:21-149]()`, `[internal/tool/recall/recall.go:155-210]()`

## Data Flow: Agent to NexusDock

The `recall` package acts as a proxy and decorator for the NexusDock API. It handles path escaping, result decoration with stable URLs, and safety confirmations.

### Memory Tool Execution Path

```mermaid
graph TD
    A["Agent Tool Call"] --> B["app.Runtime.Call"]
    B --> C["recall.Service.Handler"]
    C --> D{"Tool Name"}
    
    D -- "recall_search" --> E["recall.Service.Search"]
    D -- "recall_write" --> F["recall.Service.Write"]
    
    E --> G["recall.Service.memorySearch"]
    F --> H["recall.Service.memoryWrite"]
    
    G & H --> I["recall.Service.request"]
    I --> J["nexusclient.Client.Do"]
    J --> K["NexusDock API (/v1/recall/...)"]
    
    K -- "JSON Response" --> L["decorateRecallResult"]
    L --> M["Stable URL Decoration"]
    M --> N["Result returned to Agent"]
```
Sources: `[internal/tool/recall/recall.go:21-149]()`, `[internal/tool/recall/memory.go:166-203]()`

## Recall Write Operations

`recall_write` is a polymorphic tool that handles multiple targets and actions. It enforces a "Safety First" approach for destructive actions.

### Target & Action Matrix
| Target | Actions | Confirmation Logic |
| :--- | :--- | :--- |
| `card` | `plan`, `create` | Requires `confirmed=true` for `create` unless `dry_run=true` `[internal/tool/recall/recall.go:91-99]()`. |
| `markdown` | `plan`, `create`, `replace`, `append`, `patch`, `update_fact`, `diff`, `delete` | `delete` and `replace` strictly require `confirmed=true` `[internal/tool/recall/recall.go:117-148]()`. |

### Path Mapping & Escaping
Internal paths are mapped to backend-specific prefixes. For example, cards are prefixed with `recall/managed/cards` `[internal/tool/recall/recall.go:27-28]()`. All paths sent to the backend are escaped using `escapeMemoryPath` to ensure URL compatibility `[internal/tool/recall/memory.go:47-47]()`.

Sources: `[internal/tool/recall/recall.go:71-149]()`, `[internal/tool/recall/memory.go:110-137]()`

## Advanced Memory Editing

The `recall_write` tool supports granular updates to Markdown files through the `patch` and `update_fact` actions, implemented in `memory_edit.go`.

### Update Fact Mechanism
The `update_fact` action allows updating specific key-value pairs within a Markdown document without rewriting the entire file.

1.  **Read**: Fetches current content via `memoryReadContent` `[internal/tool/recall/memory_edit.go:156-159]()`.
2.  **Identify**: Searches for specific keys or sections `[internal/tool/recall/memory_edit.go:160-177]()`.
3.  **Apply**: Updates the line if found, or appends if `append_if_missing` is true `[internal/tool/recall/memory_edit.go:172-177]()`.
4.  **Diff**: Generates a unified diff for the agent to review if `confirmed=false` `[internal/tool/recall/memory_edit.go:187-188]()`.

### Patch Operations
The `patch` action supports `memoryPatchOperation` structures, allowing for:
*   Regex-based replacement (`pattern` and `replacement`) `[internal/tool/recall/memory_edit.go:27-28]()`.
*   Heading-based content replacement `[internal/tool/recall/memory_edit.go:29-30]()`.

Sources: `[internal/tool/recall/memory_edit.go:82-116]()`, `[internal/tool/recall/memory_edit.go:134-202]()`

## Bootstrap: ContextIndex

The `ContextIndex` is a specialized mechanism used during the `agentdock_context` bootstrap process. It is **not** exposed as a standalone tool to the agent `[internal/tool/recall/recall.go:12-12]()`.

It calls the `/v1/recall/context-index` endpoint on NexusDock to retrieve a compact index of essential project information, profiles, and rules `[internal/tool/recall/memory.go:21-24]()`. This ensures the agent starts every session with a baseline "working memory" without needing to perform manual searches.

Sources: `[internal/tool/recall/recall.go:12-19]()`, `[internal/tool/recall/memory.go:17-25]()`, `[internal/tool/recall/context_index_test.go:13-54]()`

## Result Decoration

Every result returned from the Recall service is processed by `decorateRecallResult`.

*   **Stable URLs**: If a NexusDock endpoint is configured, search results are decorated with stable URLs for cards and documents `[internal/tool/recall/recall.go:47-47]()`.
*   **Result Relabeling**: For card operations, keys are normalized to provide a consistent schema to the agent `[internal/tool/recall/recall.go:49-50]()`.
*   **Content Truncation**: To protect context window limits, `recall_read` by default excludes raw content unless `include_raw` is explicitly set `[internal/tool/recall/memory.go:57-72]()`.

Sources: `[internal/tool/recall/recall.go:46-52]()`, `[internal/tool/recall/memory.go:42-73]()`

## Implementation Details

### Timeouts
Recall operations have specific timeouts. While standard requests use a configurable default, embedding reindexing (`/v1/embeddings/reindex`) uses a hardcoded 180-second window to accommodate large dataset processing `[internal/tool/recall/memory.go:156-164]()`.

### Security & Scope
Tools enforce scope boundaries. For example, `recall_read` and `recall_write` explicitly block access to the `private-notes/` prefix, directing agents to use the `private_note_manage` tool instead `[internal/tool/recall/recall.go:56-58]()`, `[internal/tool/recall/recall.go:68-70]()`.

Sources: `[internal/tool/recall/memory.go:156-164]()`, `[internal/tool/recall/recall.go:56-70]()`

---

# Page: Task Management & Evolution Tools

# Task Management & Evolution Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/self-evolution-architecture.md](docs/self-evolution-architecture.md)
- [internal/app/evolution.go](internal/app/evolution.go)
- [internal/app/specs_evolution.go](internal/app/specs_evolution.go)
- [internal/app/specs_task.go](internal/app/specs_task.go)
- [internal/evolution/client.go](internal/evolution/client.go)
- [internal/evolution/service.go](internal/evolution/service.go)
- [internal/evolution/service_test.go](internal/evolution/service_test.go)
- [internal/evolution/types.go](internal/evolution/types.go)
- [internal/taskstate/evolution.go](internal/taskstate/evolution.go)
- [internal/taskstate/store.go](internal/taskstate/store.go)
- [internal/taskstate/store_test.go](internal/taskstate/store_test.go)
- [internal/taskstate/template.go](internal/taskstate/template.go)
- [internal/tool/task/service.go](internal/tool/task/service.go)

</details>



The Task Management and Evolution subsystems provide a robust framework for long-running agent activities and a three-stage learning pipeline. While `task_manage` ensures that substantial operations survive session restarts via file-based persistence, the `evolve` system captures, validates, and promotes reusable knowledge (runbooks, preferences, and constraints) based on task outcomes.

## Task Lifecycle & Persistence

The `taskstate.Store` manages the lifecycle of tasks, transitioning them through a defined state machine. All task data is persisted as JSON files within a secure root directory, utilizing inter-process file locking to prevent corruption during concurrent access [internal/taskstate/store.go:16-35]().

### Task State Machine

Tasks progress through phases and statuses, tracking both high-level goals and granular step progress.

| State / Phase | Description | Code Entity |
|:---|:---|:---|
| **Phase** | Categorizes the current stage: `check`, `execute`, `verify`, or `cleanup`. | `taskstate.Phase` |
| **Status** | The overall task condition: `active`, `blocked`, `completed`, or `failed`. | `taskstate.Status` |
| **Step Status** | Individual step progress: `pending`, `in_progress`, or `completed`. | `taskstate.StepPending`, `StepInProgress`, `StepCompleted` |

**Task Progression Logic:**
1.  **Create**: Initializes a task with a goal, completion conditions, and a list of `TaskStepInput` [internal/taskstate/store_test.go:22-31]().
2.  **Checkpoint**: Updates the status of specific steps and the overall task summary. It enforces forward-only progress (e.g., cannot move from `completed` back to `pending`) [internal/taskstate/store_test.go:49-55]().
3.  **Final Review**: A mandatory stage before completion. The agent must provide `VerifiedFacts` for a "pass" or `OpenRisks` for a "failed" status [internal/taskstate/store_test.go:62-69]().
4.  **Complete**: Marks the task as finished and sets the `CompletedAt` timestamp [internal/taskstate/store_test.go:70-76]().

### Implementation: Persistence & Locking

The `Store` uses `filelock.Acquire` on a `.store.lock` file within the task root to ensure atomic mutations [internal/taskstate/store.go:38-51]().

**Task Management Flow**
Title: Task Persistence and Mutation Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        TM["task_manage (Tool)"]
        TS["taskstate.Store"]
        FL["filelock.Acquire"]
        F["Task JSON File"]
    end

    subgraph "Natural Language Space"
        Goal["'Deploy Service'"]
        Step["'Check Health'"]
    end

    Goal --> TM
    Step --> TM
    TM -->|ManageRequest| TS
    TS -->|Lock| FL
    FL -->|Write| F
    F -->|Persist| TS
```
Sources: [internal/taskstate/store.go:38-51](), [internal/app/specs_task.go:10-13](), [internal/taskstate/store_test.go:16-34]()

---

## Evolution & Learning System

AgentDock implements a three-stage self-evolution architecture designed to transform session experiences into verified organizational knowledge [docs/self-evolution-architecture.md:9-10]().

### The Three Stages of Evolution

1.  **Stage 1: In-Session Learning**: The agent identifies patterns (e.g., a bug fix or user preference) and calls `evolve(intent: "propose")` [docs/self-evolution-architecture.md:40-52]().
2.  **Stage 2: Task-Guided Evaluation**:
    *   **Guidance**: When a task starts, `evolution.Service` injects relevant `active` or `verified` records into the context [internal/evolution/service.go:50-67]().
    *   **Evaluation**: Agents pre-bind "Learning Checks" to a task. If the task succeeds, it supports the knowledge; if it fails, it contradicts it [internal/evolution/service.go:98-132]().
3.  **Stage 3: NexusDock Cross-History**: A remote NexusDock instance analyzes history across multiple nodes to suggest new candidates, which are pushed back to AgentDock via the `RuntimeEvolve` API [docs/self-evolution-architecture.md:318-331](), [internal/app/evolution.go:33-47]().

### Learning Checks & Anti-Self-Proof

To prevent circular reasoning, AgentDock enforces a **Self-Proof Prevention** rule: if a piece of knowledge was provided as *Guidance* for a task, that same task cannot be used to *Support* it [docs/self-evolution-architecture.md:247-260]().

**Evolution Data Flow**
Title: Evolution Knowledge Lifecycle
```mermaid
graph LR
    subgraph "Natural Language Space"
        P["Preference / Runbook"]
        V["Validation Fact"]
    end

    subgraph "Code Entity Space"
        EV["evolve (Tool)"]
        ES["evolution.Service"]
        NC["nexusclient (Remote)"]
        LC["LearningCheck"]
    end

    P --> EV
    EV -->|propose| ES
    ES -->|transition| NC
    V --> LC
    LC -->|ResolveBindings| ES
    ES -->|Status Update| NC
```
Sources: [internal/evolution/service.go:32-48](), [internal/evolution/service.go:134-190](), [internal/app/evolution.go:11-29](), [docs/self-evolution-architecture.md:180-196]()

---

## Workflow Template Management

The `workflow_template_manage` tool allows agents to interact with immutable workflow definitions stored in NexusDock.

*   **Template Matching**: Uses `MatchRule` (keywords, devices, type) to find relevant templates for a user's request [internal/taskstate/template.go:12-16]().
*   **Step Composition**: Templates define a series of `TemplateStep` entities, which include a `Phase` and `Title` [internal/taskstate/template.go:18-22]().
*   **Version Control**: Templates are immutable once published; new versions must be explicitly published to update the workflow [internal/app/specs_task.go:16-18]().

| Function | Role | File |
|:---|:---|:---|
| `SetGuidanceContext` | Injects evolution records into a task for agent guidance. | [internal/taskstate/evolution.go:30-52]() |
| `BindEvolution` | Associates a learning check with a task before execution starts. | [internal/taskstate/evolution.go:71-95]() |
| `ResolveBindings` | Finalizes support/contradiction counts after task completion. | [internal/evolution/service.go:100-132]() |
| `propose` | Handles the creation of new knowledge candidates. | [internal/evolution/service.go:134-190]() |

Sources: [internal/taskstate/template.go:24-39](), [internal/app/specs_task.go:15-19](), [internal/taskstate/evolution.go:1-149]()

---

# Page: Skill Management Tools

# Skill Management Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/skill_tools_test.go](internal/app/skill_tools_test.go)
- [internal/app/specs_skill.go](internal/app/specs_skill.go)
- [internal/skill/bundle/bootstrap.go](internal/skill/bundle/bootstrap.go)
- [internal/skill/bundle/bootstrap_test.go](internal/skill/bundle/bootstrap_test.go)
- [internal/skill/install_test.go](internal/skill/install_test.go)
- [internal/skill/skilldoc.go](internal/skill/skilldoc.go)
- [internal/skill/skilldoc_test.go](internal/skill/skilldoc_test.go)
- [internal/skill/validate.go](internal/skill/validate.go)
- [internal/tool/skill/resource.go](internal/tool/skill/resource.go)

</details>



The Skill Management system provides the infrastructure for extending AgentDock's capabilities through modular, versioned packages called **Skills**. Unlike core tools implemented in Go, Skills are document-driven definitions that allow AI agents to learn new workflows, access specific reference materials, and manage isolated environment configurations.

## System Architecture

The skill system is divided into three layers: the **Tool Layer** (providing the `skill_package` tool), the **Management Layer** (handling installation and validation), and the **State Layer** (managing the filesystem layout and versioning).

### Skill Management Data Flow
The following diagram illustrates the lifecycle of a Skill from an external source to an active runtime tool.

**Diagram: Skill Installation and Activation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User / Agent Request"]
        SKILLMD["SKILL.md (Markdown + YAML)"]
    end

    subgraph "Code Entity Space (internal/skill)"
        Manager["Manager struct"]
        Validate["Validate() function"]
        Install["Install() function"]
        SkillDoc["SkillDocument struct"]
    end

    subgraph "Persistence Layer (internal/skill/state)"
        Store["Store struct"]
        SkillStoreDir["skill-store/ directory"]
        SelectionJSON["selection.json"]
    end

    User -->|PackageRequest| Manager
    Manager -->|calls| Validate
    Validate -->|reads| SKILLMD
    SKILLMD -->|parsed into| SkillDoc
    Manager -->|calls| Install
    Install -->|writes to| SkillStoreDir
    Install -->|updates| SelectionJSON
    SelectionJSON -->|activates| Store
```
**Sources:** [internal/app/specs_skill.go:9-13](), [internal/skill/validate.go:12-47](), [internal/skill/skilldoc.go:16-26](), [internal/skill/bundle/bootstrap.go:49-138]()

---

## The `skill_package` Tool

The `skill_package` tool is the primary interface for agents to interact with the skill system. It is registered in the runtime with `mutatingToolAnnotations(true, true)`, indicating it is a destructive and state-changing operation [internal/app/specs_skill.go:10]().

### Core Operations
| Operation | Implementation | Description |
| :--- | :--- | :--- |
| **Validate** | `Manager.Validate` | Checks `SKILL.md` format, verifies SHA256 digests, and ensures no illegal files (like `.env`) exist. |
| **Install** | `Manager.Install` | Downloads or copies the skill into the `skill-store`, supporting both directories and ZIP archives. |
| **Activate** | `Store.Activate` | Updates the `selection.json` for a skill to point to a specific version. |
| **Rollback** | `Store.Rollback` | Reverts to a previous known-good version if an installation or activation fails. |

**Sources:** [internal/app/specs_skill.go:10-12](), [internal/skill/validate.go:12-47](), [internal/skill/bundle/bootstrap.go:87-118]()

---

## SKILL.md Document Format

AgentDock Skills are "document-only" [internal/skill/skilldoc.go:114](). Every skill must contain a `SKILL.md` file at its root. This file uses YAML frontmatter to define metadata and Markdown for the skill's instructions.

### Specification
*   **Frontmatter**: Must be enclosed by `---` [internal/skill/skilldoc.go:31-43]().
*   **Name**: Must match `^[a-z][a-z0-9-]{1,62}$` [internal/skill/skilldoc.go:12]().
*   **Version**: Must be a valid Semantic Version (SemVer) [internal/skill/skilldoc.go:13]().
*   **Body**: Contains the actual instructions or "system prompt" extension that the agent will adopt when the skill is active.

### Validation Rules
The `ValidatePackage` function enforces security and structural constraints:
1.  **No Symlinks**: Symlinks are strictly forbidden to prevent path traversal [internal/skill/skilldoc.go:122-124]().
2.  **No Secret Files**: Files named `.env` are rejected; secrets must be managed via the `skill-data` environment store [internal/skill/skilldoc.go:125-127]().
3.  **No Legacy Manifests**: Files like `agentdock.yaml` are no longer supported [internal/skill/skilldoc.go:113-115]().

**Sources:** [internal/skill/skilldoc.go:11-68](), [internal/skill/skilldoc.go:112-130]()

---

## Skill Bundle Bootstrapping

When AgentDock starts, it performs a **Bootstrap** process to ensure core skills are installed and up-to-date. This is handled by the `bundle` package.

### Bootstrap Lifecycle
1.  **Load Manifest**: Reads `manifest.json` from the bundle directory [internal/skill/bundle/bootstrap.go:140-183]().
2.  **Validate Bundle**: Ensures all skills in the manifest exist and match their declared digests [internal/skill/bundle/bootstrap.go:185-200]().
3.  **Atomic Replacement**: If a bundled skill already exists at the same version, the bootstrap process backs up the existing version, replaces it with the official content, and commits the change [internal/skill/bundle/bootstrap.go:84-105]().
4.  **Transaction Rollback**: If any skill fails to activate, `rollbackBootstrap` restores all previously active versions from snapshots [internal/skill/bundle/bootstrap.go:123-124]().

**Sources:** [internal/skill/bundle/bootstrap.go:49-138](), [internal/skill/bundle/bootstrap_test.go:18-55]()

---

## Internal Directory Layout

The `skillstate.Store` manages the `skill-store` directory, which is organized to support multiple versions of the same skill concurrently.

```text
skill-store/
├── skill-name/
│   ├── v1.0.0/             # Installed skill files
│   │   ├── SKILL.md
│   │   └── .agentdock-install.json
│   ├── v1.1.0/
│   └── selection.json      # Points to the current active version
├── bundled-skills.json     # List of skills managed by the bootstrap process
└── locks/                  # File-based locks for atomic operations
```

**Sources:** [internal/skill/state/store.go] (referenced via logic in) [internal/skill/bundle/bootstrap.go:85-100](), [internal/skill/bundle/bootstrap_test.go:193-197]()

---

## Core Bootstrap Skills

AgentDock ships with three core skills that are essential for the system's self-management and evolution:

1.  **skill-authoring**: Provides instructions for the agent to create new `SKILL.md` documents and package them correctly.
2.  **skill-installation**: Guides the agent through the `skill_package` tool usage for deploying new capabilities.
3.  **skill-vetter-runtime**: Used during the self-evolution process to validate and "vet" the performance of other skills.

**Sources:** [internal/skill/bundle/bootstrap_test.go:22-23](), [internal/app/skill_tools_test.go:22-23]()

---

## Resource Resolution

Skills can reference internal files using a custom URI scheme: `skill://<skill-name>/<path>`. The `ResolveResource` function ensures these paths are safe and stay within the skill's directory.

**Diagram: Skill Resource Resolution**
```mermaid
graph LR
    subgraph "Input"
        URI["skill://my-skill/docs/readme.md"]
    end

    subgraph "Logic (internal/tool/skill/resource.go)"
        Resolve["ResolveResource()"]
        Parse["url.Parse()"]
        Clean["path.Clean()"]
        Eval["filepath.EvalSymlinks()"]
    end

    subgraph "Output"
        FSPath["/path/to/skill-store/my-skill/v1.0.0/docs/readme.md"]
    end

    URI --> Parse
    Parse --> Clean
    Clean --> Eval
    Eval --> FSPath
```

**Implementation Details:**
*   **Path Escaping**: The system checks if the resolved path escapes the skill root using `filepath.Rel` [internal/tool/skill/resource.go:46-49]().
*   **Symlink Handling**: It uses `filepath.EvalSymlinks` on both the root and the candidate path to ensure consistency [internal/tool/skill/resource.go:34-39]().

**Sources:** [internal/tool/skill/resource.go:11-53]()

---

# Page: ACP (Agent Control Protocol) Tools

# ACP (Agent Control Protocol) Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/acp/adapter_identity_test.go](internal/acp/adapter_identity_test.go)
- [internal/acp/capabilities.go](internal/acp/capabilities.go)
- [internal/acp/codex_false_success_test.go](internal/acp/codex_false_success_test.go)
- [internal/acp/compatibility.go](internal/acp/compatibility.go)
- [internal/acp/connection.go](internal/acp/connection.go)
- [internal/acp/connection_close_test.go](internal/acp/connection_close_test.go)
- [internal/acp/connection_panic_test.go](internal/acp/connection_panic_test.go)
- [internal/acp/diagnostics_test.go](internal/acp/diagnostics_test.go)
- [internal/acp/interactions.go](internal/acp/interactions.go)
- [internal/acp/manager.go](internal/acp/manager.go)
- [internal/acp/manager_test.go](internal/acp/manager_test.go)
- [internal/acp/path.go](internal/acp/path.go)
- [internal/acp/process.go](internal/acp/process.go)
- [internal/acp/process_initialize_test.go](internal/acp/process_initialize_test.go)
- [internal/acp/prompts.go](internal/acp/prompts.go)
- [internal/acp/sessions.go](internal/acp/sessions.go)
- [internal/acp/steering_compatibility_test.go](internal/acp/steering_compatibility_test.go)
- [internal/acp/store.go](internal/acp/store.go)
- [internal/acp/store_security_test.go](internal/acp/store_security_test.go)
- [internal/acp/terminal_transition_test.go](internal/acp/terminal_transition_test.go)
- [internal/acp/types.go](internal/acp/types.go)
- [internal/app/specs_acp.go](internal/app/specs_acp.go)
- [internal/tool/acp/actions.go](internal/tool/acp/actions.go)

</details>



The Agent Control Protocol (ACP) is a JSON-RPC based communication layer that allows AgentDock to interface with external agent adapters (e.g., Claude, Codex). The ACP tools (`acp_session`, `acp_prompt`, and `acp_interaction`) provide a standardized interface for managing persistent agent sessions, executing asynchronous prompts with event streaming, and handling interactive permission requests.

## ACP Architecture & Data Flow

The ACP system is centered around the `acp.Manager`, which orchestrates the lifecycle of agent processes and maintains the state of active runs and sessions.

### Natural Language to Code Entity Mapping

| System Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Protocol Manager** | `acp.Manager` | [internal/acp/manager.go:13-35]() |
| **Agent Process** | `acp.agentProcess` | [internal/acp/process.go:19-29]() |
| **RPC Connection** | `acp.Connection` | [internal/acp/connection.go:39-57]() |
| **Session State** | `acp.SessionRecord` | [internal/acp/types.go:95-108]() |
| **Prompt Execution** | `acp.Run` | [internal/acp/types.go:144-163]() |
| **Tool Entrypoints** | `toolacp.Service` | [internal/tool/acp/actions.go:10-189]() |

### Communication Sequence Diagram

This diagram illustrates how a tool call from the MCP layer triggers an ACP interaction with an external adapter process.

```mermaid
sequenceDiagram
    participant MCP as MCP Runtime
    participant Tool as tool/acp.Service
    participant Manager as acp.Manager
    participant Proc as acp.agentProcess
    participant Adapter as External Adapter (stdio)

    MCP->>Tool: Call("acp_prompt", {action: "start"})
    Tool->>Manager: StartPrompt(ctx, sessionID, text)
    Manager->>Manager: ensureProcess(ctx)
    Note over Manager, Proc: Start process if not running
    Manager->>Proc: Request("prompt/start", params)
    Proc->>Adapter: JSON-RPC over stdin
    Adapter-->>Proc: JSON-RPC Result over stdout
    Proc-->>Manager: PromptStartResult
    Manager-->>Tool: Result
    Tool-->>MCP: {run_id: "acpr_..."}
    
    Note over Manager, Adapter: Asynchronous Event Streaming
    Adapter->>Proc: Notification("prompt/event")
    Proc->>Manager: handleNotification()
    Manager->>Manager: appendEventLocked()
```
**Sources:** [internal/acp/manager.go:141-193](), [internal/acp/process.go:31-100](), [internal/acp/connection.go:73-126](), [internal/tool/acp/actions.go:121-135]()

---

## Agent Process Lifecycle

The `agentProcess` represents a long-running external executable. Communication occurs via JSON-RPC 2.0 over `stdin` and `stdout`.

### Process Initialization
When `ensureProcess` is called, the manager executes the configured command and performs a handshake:
1.  **Start**: `exec.Command` is used with a minimal system environment [internal/acp/process.go:32-54]().
2.  **Attach**: A `processcontrol.Controller` is attached to manage the process tree [internal/acp/process.go:55-60]().
3.  **Handshake**: An `initialize` request is sent to negotiate the protocol version and discover `AgentCapabilities` and `AuthMethods` [internal/acp/process.go:66-98]().

### Error Redaction and Safety
To prevent leaking sensitive environment variables (like API keys) in error messages or logs, the `agentProcess` implements redaction logic:
*   **Redaction**: `redactEnvironmentValues` scans strings for values found in the process environment and replaces them with `[REDACTED]` [internal/acp/process.go:156-165]().
*   **Truncation**: Large error details are capped at 64KiB via `redactAndLimit` to prevent memory exhaustion [internal/acp/process.go:167-173]().
*   **Stderr Capture**: A `tailBuffer` captures the last 64KiB of `stderr` for diagnostic inclusion in wrapped errors [internal/acp/process.go:175-208]().

**Sources:** [internal/acp/process.go:19-100](), [internal/acp/process.go:131-173]()

---

## Session Management (`acp_session`)

Sessions represent persistent agent state. The `acp.Manager` tracks sessions through a state machine and persists them to a `sessionStore`.

### Session State Machine
```mermaid
stateDiagram-v2
    [*] --> new: acp_session(action:"new")
    new --> ready: persistNewSession()
    ready --> running: acp_prompt(action:"start")
    running --> ready: RunCompleted
    ready --> interrupted: Steering/Remote Error
    interrupted --> ready: acp_session(action:"load/resume")
    ready --> closed: acp_session(action:"close")
    closed --> [*]: acp_session(action:"delete")
```
**Sources:** [internal/acp/types.go:86-93](), [internal/acp/sessions.go:54-174]()

### Key Actions
*   **new**: Resolves the CWD and additional directories, then requests `session/new` from the adapter [internal/acp/sessions.go:54-83]().
*   **load/resume**: Restores a session by ID. If the adapter lacks `loadSession` capability, AgentDock enforces safety checks [internal/acp/sessions.go:85-174]().
*   **fork**: Creates a new session based on the state of an existing one, potentially changing the CWD [internal/acp/sessions.go:176-215]().

---

## Prompting and Event Streaming (`acp_prompt`)

Prompts are executed asynchronously to allow for long-running generations and interactive steering.

### Execution Flow (`StartPrompt`)
1.  **Slot Acquisition**: The manager limits concurrent runs via the `runSlots` channel [internal/acp/prompts.go:65-69]().
2.  **Run Initialization**: A unique `acpr_` ID is generated, and a `Run` struct is initialized to track events [internal/acp/prompts.go:82-96]().
3.  **Background Execution**: `runPrompt` sends the `prompt/start` request and handles the response stream [internal/acp/prompts.go:115]().

### Event Streaming (`PromptEvents`)
Clients poll for events using `action: "events"`. 
*   **Sequencing**: Every event has a monotonically increasing `Seq` number [internal/acp/types.go:121]().
*   **Long Polling**: If no new events are available, the manager waits up to `wait_ms` (max 25s) for new data [internal/acp/prompts.go:173-190]().
*   **Truncation**: To handle high-volume output, individual event updates are truncated at 512KiB, and the total event history is capped at 512 events [internal/acp/types.go:14-21]().

**Sources:** [internal/acp/prompts.go:49-117](), [internal/acp/prompts.go:173-200](), [internal/acp/types.go:14-21]()

---

## Interaction Handling (`acp_interaction`)

Interactions occur when an agent requires human intervention (e.g., tool permissions).

1.  **Request**: The adapter sends a `permission_request` event.
2.  **Registry**: The manager stores the `Interaction` and assigns a unique ID [internal/acp/interactions.go:12-45]().
3.  **Policy Filtering**: Options provided by the agent are filtered against the local `AgentDock` policy. For example, if a policy only allows "once", the "always" option is stripped [internal/acp/manager_test.go:65-72]().
4.  **Response**: The user calls `acp_interaction(action: "respond")`, which sends the selected `optionId` back to the adapter [internal/acp/interactions.go:102-140]().

**Sources:** [internal/acp/interactions.go:12-140](), [internal/acp/manager_test.go:17-89]()

---

## Compatibility and Steering Fallbacks

The ACP system includes specialized logic to handle quirks in specific agent adapters (e.g., Claude, Codex).

*   **Steering Fallbacks**: Certain versions of adapters do not support native steering (modifying a running prompt). AgentDock detects these versions and implements a fallback by cancelling the current run and starting a new one with the steered text [internal/acp/steering_compatibility_test.go:8-69]().
*   **Codex False Success**: Detects cases where the Codex adapter reports success despite internal remote errors by inspecting `_meta` fields in `session_info_update` events [internal/acp/types.go:184-218]().

**Sources:** [internal/acp/steering_compatibility_test.go:8-69](), [internal/acp/types.go:184-218]()

---

# Page: Media & MCP Management Tools

# Media & MCP Management Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/specs_mcp.go](internal/app/specs_mcp.go)
- [internal/app/specs_media.go](internal/app/specs_media.go)
- [internal/envstore/parser.go](internal/envstore/parser.go)
- [internal/envstore/permissions.go](internal/envstore/permissions.go)
- [internal/envstore/store.go](internal/envstore/store.go)
- [internal/envstore/store_test.go](internal/envstore/store_test.go)
- [internal/envstore/validation.go](internal/envstore/validation.go)
- [internal/tool/mcp/service_actions.go](internal/tool/mcp/service_actions.go)

</details>



This section covers the tools and internal systems used for media processing, public artifact publishing, and the dynamic management of external Model Context Protocol (MCP) servers. It also details the `envstore` system, which provides isolated environment variable management for both skills and MCP servers.

## Media & Artifact Tools

Media tools allow agents to process visual data and publish files to public URLs for external consumption.

### View Image (`view_image`)
The `view_image` tool loads images from various sources (local paths, AgentDock artifacts, or remote URLs) and returns them as standard MCP image content.
*   **Implementation**: `r.media.ViewImage` [internal/app/specs_media.go:10-12]().
*   **Behavior**: Converts the input into a base64-encoded data URI or direct MCP image object depending on the runtime context.

### File Publishing (`file_publish`)
The `file_publish` tool creates immutable snapshots of files or directories.
*   **Implementation**: `r.media.FilePublish` [internal/app/specs_media.go:16-18]().
*   **Artifact Storage**: Files are stored under `~/.agentdock/public-artifacts` [internal/app/specs_media.go:16]().
*   **Packaging**: Directories are automatically packaged as `tar.gz` archives [internal/app/specs_media.go:16]().
*   **Signed URLs**: Returns a temporary signed download URL if a reachable base URL is configured.

**Sources:** [internal/app/specs_media.go:1-19]()

---

## Dynamic MCP Management

AgentDock allows agents to dynamically extend their capabilities by connecting to external MCP servers. These servers are managed separately from built-in tools.

### MCP Management Operations
The `mcp_manage` tool provides a lifecycle management interface for these external servers [internal/app/specs_mcp.go:11-13]().

| Action | Description | Code Reference |
| :--- | :--- | :--- |
| `add` | Registers a new MCP server (stdio or SSE). | [internal/tool/mcp/service_actions.go:28-46]() |
| `list` | Lists all registered dynamic servers. | [internal/tool/mcp/service_actions.go:18-20]() |
| `inspect` | Returns the configuration and status of a specific server. | [internal/tool/mcp/service_actions.go:21-27]() |
| `refresh` | Restarts a server and re-fetches its tool list. | [internal/tool/mcp/service_actions.go:67-73]() |
| `remove` | Deletes a server registration. | [internal/tool/mcp/service_actions.go:47-52]() |
| `enable`/`disable` | Toggles the active status of a server. | [internal/tool/mcp/service_actions.go:53-59]() |
| `env_*` | Manages environment variables for the server process. | [internal/tool/mcp/service_actions.go:60-66]() |

### Tool Discovery and Invocation
Once a server is registered, agents interact with its tools using the following:
1.  **`mcp_tool_search`**: Searches tool summaries across enabled dynamic servers [internal/app/specs_mcp.go:14-16]().
2.  **`mcp_tool_inspect`**: Retrieves the full JSON schema for a specific tool (`server:tool` format) [internal/app/specs_mcp.go:17-19]().
3.  **`mcp_tool_call`**: Executes a tool. Arguments are validated against the discovered schema before the request is forwarded to the external server [internal/app/specs_mcp.go:20-22]().

### MCP Execution Data Flow

Title: Dynamic MCP Tool Invocation Flow
```mermaid
sequenceDiagram
    participant A as AI Agent
    participant R as app.Runtime
    participant S as tool.mcp.Service
    participant C as mcp.client.Manager
    participant E as External MCP Server

    A->>R: Call "mcp_tool_call" (name="weather:get", args={...})
    R->>S: Call(ctx, request) [internal/app/specs_mcp.go:21]
    S->>C: Call(ctx, "weather:get", args) [internal/tool/mcp/service_actions.go:124]
    Note over C: Validate args against cached schema
    C->>E: JSON-RPC "tools/call"
    E-->>C: Result JSON
    C-->>S: Result
    S-->>R: tool.mcp.Result
    R-->>A: MCP Tool Result
```
**Sources:** [internal/app/specs_mcp.go:9-24](), [internal/tool/mcp/service_actions.go:1-130]()

---

## Environment Store (`envstore`)

The `envstore` package provides a secure, file-based persistence layer for environment variables. It is used to isolate configurations for different **Skills** and **MCP Servers**.

### Storage Architecture
*   **Root Directory**: Located at `~/.agentdock/env/` [internal/envstore/store.go:46]().
*   **Scopes**: Data is segregated into two subdirectories: `mcp/` and `skill/` [internal/envstore/store.go:20-22]().
*   **File Format**: Standard `.env` shell syntax (e.g., `KEY='value'`) [internal/envstore/parser.go:152-159]().
*   **Security**: Directories are restricted to `0700` and files to `0600` permissions [internal/envstore/permissions.go:12-19]().

### Concurrency and Safety
*   **Locking**: The store uses a global file lock (`.store.lock`) to prevent data loss during concurrent writes from different processes [internal/envstore/store.go:53-66]().
*   **Atomic Writes**: Updates use `atomicfile.Write` to ensure files are never left in a partially written state [internal/envstore/store.go:212]().
*   **Validation**: 
    *   Scope names must match `^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$` [internal/envstore/validation.go:11]().
    *   Keys must match `^[A-Za-z_][A-Za-z0-9_]*$` [internal/envstore/validation.go:12]().
    *   Maximum file size is limited to 1MB [internal/envstore/store.go:24]().

### Logic to Code Mapping

Title: EnvStore Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Scope["Environment Scope"]
        Action["Env Management"]
        Persist["File Persistence"]
    end

    subgraph "Code Entity Space"
        ScopeStruct["envstore.Scope (Kind, Name)"]
        StoreObj["envstore.Store"]
        SetFunc["Store.Set()"]
        LoadFunc["Store.Load()"]
        LockFile[".store.lock"]
        Atomic["atomicfile.Write()"]
    end

    Scope --> ScopeStruct
    Action --> SetFunc
    Action --> LoadFunc
    Persist --> LockFile
    Persist --> Atomic

    SetFunc -- uses --> LockFile
    SetFunc -- calls --> Atomic
    ScopeStruct -- defines path in --> StoreObj
```

**Sources:** [internal/envstore/store.go:1-214](), [internal/envstore/validation.go:1-31](), [internal/envstore/permissions.go:1-28](), [internal/envstore/parser.go:1-205]()

---

# Page: NexusDock Integration

# NexusDock Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/mcp/server.go](internal/mcp/server.go)
- [internal/mcp/server_test.go](internal/mcp/server_test.go)
- [internal/nexusbridge/client.go](internal/nexusbridge/client.go)
- [internal/nexusbridge/client_test.go](internal/nexusbridge/client_test.go)
- [internal/nexusbridge/identity.go](internal/nexusbridge/identity.go)
- [internal/nexusbridge/identity_test.go](internal/nexusbridge/identity_test.go)
- [internal/publicartifacts/store.go](internal/publicartifacts/store.go)
- [internal/publicartifacts/store_test.go](internal/publicartifacts/store_test.go)

</details>



AgentDock integrates with **NexusDock**, a remote coordination service that enables cross-history learning, remote tool invocation, and secure artifact sharing. This integration allows an AgentDock instance to function as a "Node" within a larger AI ecosystem, facilitating self-evolution and centralized management of generated assets.

The connection is managed primarily through the `nexusbridge` package, which maintains a persistent WebSocket connection to the NexusDock endpoint configured in the environment.

### Integration Architecture

The following diagram illustrates how the `nexusbridge.Client` connects the local `app.Runtime` to the remote `NexusDock` service.

**NexusDock Connectivity Overview**
```mermaid
graph TD
    subgraph "AgentDock Node"
        [app.Runtime] --> |"Invoke()"| [nexusbridge.NodeAPI]
        [nexusbridge.Client] --> |"Implements"| [nexusbridge.NodeAPI]
        [nexusbridge.Client] --> |"Manages"| [publicartifacts.Store]
        [evolution.Service] --> |"Subscribes"| [app.Runtime]
    end

    subgraph "NexusDock Service (Remote)"
        [NexusDock]
    end

    [nexusbridge.Client] <== "WebSocket (JSON-RPC)" ==> [NexusDock]
    [publicartifacts.Store] -.-> |"HTTPS + HMAC Sig"| [NexusDock]

    style [nexusbridge.Client] stroke-width:2px
```
**Sources:** [internal/nexusbridge/client.go:32-56](), [internal/nexusbridge/client.go:93-165]()

---

## 4.1 Nexus Bridge & Remote Tool Invocation
The `nexusbridge.Client` handles the lifecycle of the connection to NexusDock. It uses the `NodeAPI` interface to expose local capabilities—such as tool execution and resource reading—to the remote service.

- **Connection Management:** Uses `gorilla/websocket` with an exponential backoff strategy for reconnections [internal/nexusbridge/client.go:58-78]().
- **Handshake Protocol:** Upon connection, the client sends a `MessageNodeHello` containing the `ToolContractHash`, local tool descriptors, and UI capabilities [internal/nexusbridge/client.go:125-130]().
- **Request Dispatching:** Remote `OperationToolCall` requests are unmarshaled and dispatched to the local `Runtime.Call` method [internal/nexusbridge/client.go:217-230]().
- **Safety & Resilience:** Includes panic recovery per-invocation to prevent a single faulty tool call from crashing the entire bridge [internal/nexusbridge/client.go:187-203]().

For details, see [Nexus Bridge & Remote Tool Invocation](#4.1).

**Sources:** [internal/nexusbridge/client.go:32-40](), [internal/nexusbridge/client.go:167-180]()

---

## 4.2 Public Artifacts Store
The `publicartifacts.Store` provides a mechanism for tools to share files (e.g., browser screenshots, generated reports) via secure, expiring URLs. 

- **Signed Access:** Generates URLs protected by HMAC signatures, ensuring that only authorized clients can access the files during their retention period [internal/publicartifacts/store.go:198-208]().
- **Retention Policy:** Defaults to 24 hours, with a maximum allowable retention of 7 days [internal/publicartifacts/store.go:15-18]().
- **Integrity:** Every artifact is stored with a SHA256 checksum, which is verified upon reading to detect tampering [internal/publicartifacts/store.go:176-180]().
- **Security Sandbox:** Served artifacts include strict `Content-Security-Policy` headers to prevent XSS when rendering HTML or SVG content.

For details, see [Public Artifacts Store](#4.2).

**Sources:** [internal/publicartifacts/store.go:20-38](), [internal/publicartifacts/store.go:67-105]()

---

## 4.3 Self-Evolution Architecture
AgentDock implements a three-stage evolution system designed to improve agent performance over time by learning from successful task completions.

- **Stage 1 (Local Learning):** Captures session history and successful tool patterns within a single task context.
- **Stage 2 (Task-Guided Evaluation):** Uses the `task_manage` tool to verify if the agent's actions met the defined objectives.
- **Stage 3 (Cross-History):** Leverages NexusDock to synchronize "verified" skills and patterns across different nodes and sessions.
- **Lifecycle Management:** The `evolution.Service` tracks candidates through statuses: `provisional`, `active`, `verified`, `quarantine`, and `retired`.

For details, see [Self-Evolution Architecture](#4.3).

---

## Technical Mapping: Bridge to Code

The following table maps the protocol-level operations to the internal Go entities that handle them.

| Protocol Operation | Code Entity | File Reference |
| :--- | :--- | :--- |
| `MessageNodeHello` | `bridgeHello` | [internal/nexusbridge/client.go:167]() |
| `OperationToolCall` | `c.node.Invoke` | [internal/nexusbridge/client.go:217]() |
| `OperationRuntimeRequest`| `c.dispatchRuntimeRequest` | [internal/nexusbridge/client.go:208]() |
| `MessageToolCancel` | `c.cancel` | [internal/nexusbridge/client.go:160]() |
| `ArtifactRead` | `c.artifacts.ReadChunk` | [internal/nexusbridge/client.go:240]() |

**Code Entity Association**
```mermaid
classDiagram
    class NodeAPI {
        <<interface>>
        +ToolNames()
        +ToolDescriptors()
        +Invoke(ctx, name, args)
        +AgentDockLocalContext(ctx)
    }
    class Server {
        +Invoke(ctx, name, args)
        +ToolContractHash()
    }
    class Client {
        -identity Identity
        -node NodeAPI
        +Run(ctx)
        -connect(ctx)
        -invoke(parent, socket, msg)
    }
    class Store {
        +Publish(req)
        +ReadChunk(id, offset, length)
    }

    Client ..> NodeAPI : consumes
    Server ..|> NodeAPI : implements
    Client --> Store : manages
```
**Sources:** [internal/nexusbridge/client.go:32-56](), [internal/mcp/server.go:21-26](), [internal/publicartifacts/store.go:20-25]()

---

# Page: Nexus Bridge & Remote Tool Invocation

# Nexus Bridge & Remote Tool Invocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/mcp/server.go](internal/mcp/server.go)
- [internal/mcp/server_test.go](internal/mcp/server_test.go)
- [internal/nexusbridge/client.go](internal/nexusbridge/client.go)
- [internal/nexusbridge/client_test.go](internal/nexusbridge/client_test.go)
- [internal/nexusbridge/connection_state.go](internal/nexusbridge/connection_state.go)
- [internal/nexusbridge/connection_state_test.go](internal/nexusbridge/connection_state_test.go)
- [internal/nexusbridge/identity.go](internal/nexusbridge/identity.go)
- [internal/nexusbridge/identity_test.go](internal/nexusbridge/identity_test.go)
- [internal/nexusclient/client.go](internal/nexusclient/client.go)
- [internal/publicartifacts/store.go](internal/publicartifacts/store.go)
- [internal/publicartifacts/store_test.go](internal/publicartifacts/store_test.go)

</details>



The Nexus Bridge provides a persistent, bidirectional communication channel between an AgentDock instance and the NexusDock remote coordination service. It enables remote tool invocation, allowing external agents to call tools locally on the node via a WebSocket connection. The bridge handles connection management, protocol handshakes, tool contract synchronization, and safe execution of remote requests.

## Architecture Overview

The bridge is implemented as a `nexusbridge.Client` that establishes a WebSocket connection to the NexusDock `/v1/nodes/connect` endpoint [internal/nexusbridge/client.go:104-105](). It uses the `NodeAPI` interface to interact with the local AgentDock runtime, abstracting the specific implementation of tool execution and resource reading.

### Data Flow: Natural Language to Code Entity Space

| Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Bridge Client** | `nexusbridge.Client` | [internal/nexusbridge/client.go:42-52]() |
| **Node Interface** | `nexusbridge.NodeAPI` | [internal/nexusbridge/client.go:32-40]() |
| **Protocol Messages** | `protocol.Message` | [internal/nexusbridge/client.go:125-131]() |
| **Connection State** | `nexusbridge.ConnectionState` | [internal/nexusbridge/connection_state.go:7-9]() |
| **Tool Execution** | `NodeAPI.Invoke` | [internal/nexusbridge/client.go:38]() |
| **Remote Dispatch** | `Client.dispatchRuntimeRequest` | [internal/nexusbridge/client.go:237-251]() |

### System Connectivity Diagram

```mermaid
graph TD
    subgraph "NexusDock (Remote)"
        ND["NexusDock Server"]
    end

    subgraph "AgentDock Node (Local)"
        BC["nexusbridge.Client"]
        CS["ConnectionState"]
        NAPI["NodeAPI Interface"]
        RT["app.Runtime"]
        APS["publicartifacts.Store"]
    end

    BC <-->|WebSocket /v1/nodes/connect| ND
    BC -->|Updates| CS
    BC -->|Invokes| NAPI
    NAPI -->|Calls| RT
    BC -->|Reads/Writes| APS
    
    style BC stroke-width:2px
    style NAPI stroke-dasharray: 5 5
```
**Sources:** [internal/nexusbridge/client.go:32-56](), [internal/nexusbridge/connection_state.go:7-9]()

## Connection Management

The `Client.Run` method manages the lifecycle of the WebSocket connection [internal/nexusbridge/client.go:58-78]().

1.  **Exponential Backoff**: If the connection is lost, the client waits for a duration starting at 1 second, doubling each time up to a maximum of 30 seconds, with a 500ms random jitter [internal/nexusbridge/client.go:60-77]().
2.  **Handshake Protocol**:
    *   **MessageNodeHello**: The client sends its identity, capabilities (tool names), tool descriptors, and a `ToolContractHash` [internal/nexusbridge/client.go:125-130]().
    *   **MessageNodeReady**: NexusDock responds with a ready message and a heartbeat interval [internal/nexusbridge/client.go:131-141]().
3.  **Heartbeat**: A background goroutine sends periodic heartbeats to maintain the connection [internal/nexusbridge/client.go:147]().

**Sources:** [internal/nexusbridge/client.go:58-165]()

## Remote Tool Invocation

When NexusDock sends a `protocol.MessageToolInvoke`, the bridge dispatches the request to the appropriate handler.

### Invocation Lifecycle

```mermaid
sequenceDiagram
    participant ND as NexusDock
    participant BC as nexusbridge.Client
    participant RT as app.Runtime
    participant PS as publicartifacts.Store

    ND->>BC: protocol.MessageToolInvoke (OperationToolCall)
    BC->>BC: Add to invokeWG
    BC->>BC: Register CancelFunc in c.cancels
    BC->>RT: NodeAPI.Invoke(ctx, tool, args)
    RT-->>BC: result, error
    alt has _artifact_id
        BC->>PS: ReadChunk(artifactID, ...)
    end
    BC->>ND: protocol.MessageToolResult
    BC->>BC: Remove from c.cancels
    BC->>BC: Done for invokeWG
```
**Sources:** [internal/nexusbridge/client.go:182-235](), [internal/nexusbridge/client.go:275-300]()

### Key Features

*   **Request Cancellation**: The client maintains a `cancels` map [internal/nexusbridge/client.go:51](). If a `MessageToolCancel` is received, the bridge calls the `context.CancelFunc` associated with the `RequestID` [internal/nexusbridge/client.go:160-161]().
*   **Panic Recovery**: The invocation goroutine includes a `recover()` block. If a tool call panics, the bridge catches it, logs the stack trace, and sends a `protocol.MessageToolError` with code `NODE_OPERATION_FAILED` to prevent the entire node from crashing [internal/nexusbridge/client.go:187-203]().
*   **In-flight Drain**: During shutdown, `drainInvocations` waits up to 5 seconds for active tool calls to complete via a `sync.WaitGroup` before exiting [internal/nexusbridge/client.go:80-91]().
*   **Artifact Integration**: If a tool result contains an `_artifact_id`, the bridge automatically fetches the artifact data from the `publicartifacts.Store` and attaches it to the response [internal/nexusbridge/client.go:275-300]().

**Sources:** [internal/nexusbridge/client.go:182-235](), [internal/nexusbridge/client.go:80-91]()

## Tool Contract Synchronization

To ensure the remote agent has an accurate view of local capabilities, the bridge synchronizes tool definitions during the handshake.

*   **ToolContractHash**: A SHA256 hash of all tool descriptors [internal/mcp/server.go:80-86](). This allows NexusDock to quickly determine if the node's toolset has changed.
*   **Descriptor Transformation**: The `bridgeToolDescriptors` function converts internal tool definitions into the `protocol.ToolDescriptor` format required by the bridge [internal/nexusbridge/client.go:121]().
*   **Metadata Preservation**: Safety annotations (e.g., `ReadOnlyHint`, `DestructiveHint`) and UI bindings (e.g., `resourceUri`) are preserved and transmitted to the remote service [internal/mcp/server.go:117-134](), [internal/nexusbridge/client_test.go:18-36]().

**Sources:** [internal/mcp/server.go:80-93](), [internal/nexusbridge/client.go:167-180]()

## Identity and Pairing

Before connecting, a node must be paired with NexusDock to obtain a `DeviceToken`.

*   **Pairing Flow**: The `Pair` function sends a pairing code and a generated `deviceID` to NexusDock [internal/nexusbridge/identity.go:55-109]().
*   **Identity Persistence**: Successful pairing results in an `Identity` struct (containing `NodeID`, `DeviceID`, and `DeviceToken`) being saved to `nexus/device.json` with `0600` permissions [internal/nexusbridge/identity.go:146-160]().
*   **Security**: The `Status` struct is used for UI display and excludes the `DeviceToken` to prevent accidental exposure [internal/nexusbridge/identity.go:34-40]().

**Sources:** [internal/nexusbridge/identity.go:25-53](), [internal/nexusbridge/identity.go:129-144]()

---

# Page: Public Artifacts Store

# Public Artifacts Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/mcp/server.go](internal/mcp/server.go)
- [internal/mcp/server_test.go](internal/mcp/server_test.go)
- [internal/nexusbridge/client.go](internal/nexusbridge/client.go)
- [internal/nexusbridge/client_test.go](internal/nexusbridge/client_test.go)
- [internal/publicartifacts/store.go](internal/publicartifacts/store.go)
- [internal/publicartifacts/store_test.go](internal/publicartifacts/store_test.go)

</details>



The `publicartifacts.Store` is a specialized subsystem for managing, snapshotting, and serving files generated by tools (e.g., browser screenshots, generated reports, or media files). It provides a secure mechanism for making local files available to agents or users via signed, time-limited URLs, or via a chunked internal API for remote bridge consumption.

## Core Responsibilities

*   **Immutable Snapshots**: When a file or directory is published, the store creates a dedicated copy in the `public-artifacts` directory to ensure the artifact remains stable even if the original source is modified or deleted `[internal/publicartifacts/store.go:67-94]()`.
*   **Secure Path Enforcement**: Prevents directory traversal attacks by validating artifact IDs against strict hex-encoded patterns and ensuring all reads stay within the artifact's root directory `[internal/publicartifacts/store.go:222]()`.
*   **Signed URL Generation**: Uses HMAC-SHA256 signatures to authorize public access to artifacts without requiring standard session authentication, enabling direct embedding in LLM responses `[internal/publicartifacts/store.go:201-207]()`.
*   **Automatic Retention**: Implements a 24-hour default retention policy (configurable up to 7 days), with automatic cleanup of expired artifacts during new publish operations `[internal/publicartifacts/store.go:15-18]()`, `[internal/publicartifacts/store.go:222]()`.

## Data Flow: Publishing an Artifact

The following diagram illustrates the lifecycle of an artifact from a tool's request to a signed public URL.

**Artifact Publishing Sequence**
```mermaid
sequenceDiagram
    participant T as Tool Implementation
    participant S as publicartifacts.Store
    participant FS as File System
    
    T->>S: Publish(PublishRequest)
    Note over S: Cleanup() expired artifacts
    S->>S: prepareArtifactDir()
    FS-->>S: Create randomHex(16) directory
    
    alt is Directory
        S->>FS: writeTarGz() to payload
    else is File
        S->>FS: copyFile() to payload
    end
    
    S->>S: finishPublishedPayload()
    S->>FS: Write metadata.json
    S->>S: sign(Secret, ID, Filename, Expires, SHA256)
    S-->>T: PublishResult { URL, Metadata }
```
**Sources:** `[internal/publicartifacts/store.go:67-105]()`, `[internal/publicartifacts/store.go:151-168]()`, `[internal/publicartifacts/store.go:170-210]()`

## Implementation Details

### The Store Struct
The `Store` manages the artifact lifecycle using a root directory within the AgentDock home folder.

| Field | Description |
| :--- | :--- |
| `Root` | The base directory for artifacts: `[AgentDockHome]/public-artifacts` `[internal/publicartifacts/store.go:64]()`. |
| `SecretPath` | Location of the HMAC signing secret: `[AgentDockHome]/secrets/public-url-secret` `[internal/publicartifacts/store.go:64]()`. |
| `ServerURL` | The base URL used for generating public links `[internal/publicartifacts/store.go:24]()`. |

### Security & Validation
*   **Atomic Secret Initialization**: The signing secret is generated once and stored. `ensureSecret()` uses a sync.Once-like pattern (via file existence check) to ensure consistency `[internal/publicartifacts/store.go:222]()`.
*   **Checksum Verification**: The `Read` and `ReadChunk` APIs verify the payload's SHA256 hash against the stored `metadata.json` before returning data, ensuring artifact integrity `[internal/publicartifacts/store.go:222]()`.
*   **Path Guarding**: The `checkSafePath` function resolves the absolute path of the artifact payload and verifies it is a child of the intended artifact directory, preventing symlink escapes `[internal/publicartifacts/store.go:222]()`.

### Bridge Integration (Internal API)
For environments where the agent is connected via the Nexus Bridge, the `ReadChunk` API allows streaming artifacts in `MaxArtifactChunkBytes` (1MB) segments.

**Entity Mapping: Bridge to Store**
```mermaid
graph TD
    subgraph "NexusBridge Space"
        NBC["nexusbridge.Client"]
        NBC_R["dispatchRuntimeRequest()"]
    end

    subgraph "PublicArtifacts Space"
        PAS["publicartifacts.Store"]
        PAS_RC["ReadChunk(id, offset, length)"]
        PAS_M["Metadata struct"]
    end

    NBC_R -- "Operation: artifact.read_chunk" --> PAS_RC
    PAS_RC -- "Returns" --> PAS_M
```
**Sources:** `[internal/nexusbridge/client.go:222-227]()`, `[internal/publicartifacts/store.go:222]()`

## Serving Artifacts via HTTP

The `ServeHTTP` method handles the retrieval of artifacts via the public signed URLs.

### URL Structure
`[BaseURL]/artifacts/public/[ArtifactID]/[Filename]?expires=[Timestamp]&sig=[HMAC]`

### Security Headers
When serving content, the store applies strict security headers to mitigate XSS and other web-based attacks `[internal/publicartifacts/store.go:222]()`:
*   **Content-Security-Policy**: Set to `default-src 'none'; img-src 'self' data:; style-src 'unsafe-inline';`, effectively sandboxing HTML or SVG artifacts.
*   **X-Content-Type-Options**: `nosniff`.
*   **Content-Disposition**: Defaults to `attachment` unless the file is a known safe-to-view type (e.g., images).

### Signature Verification
The server recalculates the HMAC using the `ArtifactID`, `Filename`, `expires` timestamp, and the `SHA256` hash from the local metadata. If the provided `sig` does not match, the request is rejected with a `403 Forbidden` `[internal/publicartifacts/store.go:222]()`.

**Sources:** `[internal/publicartifacts/store.go:222]()`, `[internal/publicartifacts/store.go:222]()`

---

# Page: Self-Evolution Architecture

# Self-Evolution Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/self-evolution-architecture.md](docs/self-evolution-architecture.md)
- [internal/app/browser_integration_test.go](internal/app/browser_integration_test.go)
- [internal/app/evolution.go](internal/app/evolution.go)
- [internal/app/evolution_test.go](internal/app/evolution_test.go)
- [internal/app/specs_evolution.go](internal/app/specs_evolution.go)
- [internal/evolution/client.go](internal/evolution/client.go)
- [internal/evolution/service.go](internal/evolution/service.go)
- [internal/evolution/service_test.go](internal/evolution/service_test.go)
- [internal/evolution/types.go](internal/evolution/types.go)
- [internal/taskstate/evolution.go](internal/taskstate/evolution.go)
- [internal/tool/task/service.go](internal/tool/task/service.go)

</details>



AgentDock implements a three-stage self-evolution system designed to capture, validate, and apply agentic experience across sessions. The architecture centers on the `evolution.Service`, which enforces a deterministic lifecycle policy for "Evolution Records" stored in NexusDock.

## 1. Evolution Engine Core

AgentDock is the primary **Evolution Engine**. While NexusDock provides global persistence and cross-history semantic analysis, the lifecycle policy (maturity, support/contradict counts, and state transitions) is owned exclusively by the AgentDock runtime [docs/self-evolution-architecture.md:9-16]().

### The Three Stages
1.  **Stage 1: Session Learning**: The active agent captures corrected preferences, decisions, or bug patterns from the current conversation via the `evolve` tool [docs/self-evolution-architecture.md:40-50]().
2.  **Stage 2: Task-Guided Evaluation**: AgentDock automatically injects mature knowledge into task contexts as "Guidance" and uses pre-declared "Learning Checks" to gather independent evidence from task outcomes [docs/self-evolution-architecture.md:116-125]().
3.  **Stage 3: NexusDock Cross-History**: A low-frequency background process on NexusDock analyzes long-term patterns across multiple devices and tasks, proposing new candidates to AgentDock [docs/self-evolution-architecture.md:318-332]().

### Evolution Data Flow
The following diagram illustrates the relationship between the `evolution.Service` in the `internal/evolution` package and the external `NexusDock` storage.

```mermaid
graph TD
    subgraph "AgentDock Runtime"
        [evolve_tool] -- "Manage(propose/bind)" --> [evolution.Service]
        [task_manage_tool] -- "ResolveBindings" --> [evolution.Service]
        [evolution.Service] -- "transitionRequest" --> [evolution.client]
    end

    subgraph "NexusDock (Remote)"
        [evolution.client] -- "POST /internal/recall/lifecycle/transition" --> [Nexus_Lifecycle_API]
        [Nexus_Lifecycle_API] -- "CAS Update" --> [Recall_DB]
    end

    [Nexus_Stage3_Worker] -- "RuntimeEvolve(propose)" --> [evolution.Service]
```
**Sources:** [internal/evolution/service.go:20-48](), [internal/evolution/client.go:32-38](), [internal/app/evolution.go:33-47](), [docs/self-evolution-architecture.md:334-353]()

---

## 2. Candidate Lifecycle & Statuses

Knowledge candidates progress through a formal lifecycle defined by `evolution.Record` statuses [internal/evolution/types.go:7-13]().

| Status | Description |
| :--- | :--- |
| `provisional` | Initial state for empirical patterns (e.g., Stage 3 proposals or bug patterns). Requires Stage 2 validation [internal/evolution/types.go:8](). |
| `active` | Knowledge is mature enough to be used as **Guidance** for the agent. Requires `support_count >= 2` [internal/evolution/types.go:9](). |
| `verified` | High-confidence knowledge. Requires 3+ independent support evidences, including at least one blinded validation [internal/evolution/types.go:10](). |
| `quarantine` | Temporarily disabled due to contradictions (`contradict_count > 0`) [internal/evolution/types.go:11](). |
| `retired` | Permanently superseded or retracted [internal/evolution/types.go:12](). |

**Sources:** [internal/evolution/types.go:7-13](), [docs/self-evolution-architecture.md:108-113](), [internal/evolution/service_test.go:207-221]()

---

## 3. Stage 2: Guidance & Evaluation

Stage 2 decouples knowledge application from knowledge validation to prevent self-reinforcing loops.

### Guidance (Execution-Prep)
When a task starts or resumes, `evolution.Service.Guidance` queries NexusDock for `active` or `verified` records matching the task's `project`, `scope`, or `goal` [internal/evolution/service.go:50-66](). These are injected into the agent's prompt via the `taskstate.Task.GuidanceContext` [internal/taskstate/evolution.go:30-52]().

### Anti-Self-Proof Mechanism
To prevent "Self-Proof" (where an agent supports a rule simply because it was told to follow it), AgentDock enforces two strict rules:
1.  **Blinded Validation**: If a `LearningCheck` is bound to a specific `evolution_id`, that record is **explicitly withheld** from the `GuidanceContext` for that task [internal/evolution/service.go:57-59]().
2.  **Guidance Rejection**: If a record was seen as guidance (`EvolutionGuidanceSeen`), the `evolution.Service` will reject any `support` relation for that ID from the same task, returning `ErrSelfProof` [internal/evolution/service.go:221-224]().

### Evaluation (ResolveBindings Flow)
Evidence is gathered through `LearningCheck` bindings created *before* task execution [internal/taskstate/evolution.go:87-89]().

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant TM as task_manage Tool
    participant TS as taskstate.Store
    participant ES as evolution.Service

    Agent->>TM: create(learning_checks: [{id: "evo_1", on_success: "support"}])
    TM->>TS: BindEvolution("evo_1")
    Note over Agent, TS: Task Execution Happens...
    Agent->>TM: final_review(status: "pass", verified_facts: ["..."])
    TM->>TS: FinalReview(status: pass)
    TM->>ES: ResolveBindings(task)
    ES->>ES: relationForReview(binding, pass) -> "support"
    ES->>ES: assess(intent: "assess", relation: "support")
    ES->>Nexus: transition(Record + Evidence)
```
**Sources:** [internal/evolution/service.go:100-132](), [internal/taskstate/evolution.go:71-95](), [docs/self-evolution-architecture.md:181-196]()

---

## 4. Technical Implementation Details

### evolution.Service
The `Service` struct coordinates between the task store and the Nexus API.
-   `Manage(ctx, Request)`: The entry point for all evolution intents (`propose`, `bind`, `assess`, `retract`, `supersede`) [internal/evolution/service.go:32-48]().
-   `ResolveBindings(ctx, Task)`: Iterates through pre-bound `LearningCheck` items and converts task outcomes into `assess` calls [internal/evolution/service.go:100-132]().

### ResolveBindings & Rationale
When `ResolveBindings` triggers an assessment, it uses the `review_revision` from the `taskstate.FinalReview` to ensure evidence is tied to a specific, immutable snapshot of the task's outcome [internal/evolution/service.go:119-121]().

### Nexus Communication
The `evolution.client` handles communication with NexusDock using a `nexusclient.Client` [internal/evolution/client.go:56-57](). It uses a `transitionRequest` which includes an `ExpectedRevision` to perform Optimistic Concurrency Control (OCC) during state updates [internal/evolution/types.go:109-116](). If the revision on the server has changed, it returns `ErrRevisionConflict` [internal/evolution/client.go:75-77]().

### Stage 3 Proposals
Stage 3 uses the `RuntimeEvolve` method, which is restricted to the `propose` intent and automatically tags the source as `nexus-stage3` [internal/app/evolution.go:33-47](). These candidates are forced into the `provisional` status, requiring human or Stage 2 task validation before becoming `active` [internal/app/evolution_test.go:175-180]().

**Sources:** [internal/evolution/service.go:20-30](), [internal/evolution/client.go:20-40](), [internal/app/evolution.go:33-47](), [internal/taskstate/evolution.go:23-28]()

---

# Page: Desktop Applications

# Desktop Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/macos/AgentDockApp/Sources/AppDelegate.swift](desktop/macos/AgentDockApp/Sources/AppDelegate.swift)
- [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift](desktop/macos/AgentDockApp/Sources/SetupWindowController.swift)
- [desktop/windows/control-panel/App.xaml.cs](desktop/windows/control-panel/App.xaml.cs)
- [desktop/windows/control-panel/MainWindow.xaml](desktop/windows/control-panel/MainWindow.xaml)
- [desktop/windows/control-panel/MainWindow.xaml.cs](desktop/windows/control-panel/MainWindow.xaml.cs)
- [desktop/windows/control-panel/Models/RuntimeModels.cs](desktop/windows/control-panel/Models/RuntimeModels.cs)
- [desktop/windows/control-panel/Services/RuntimeService.cs](desktop/windows/control-panel/Services/RuntimeService.cs)
- [packaging/macos/build-app.sh](packaging/macos/build-app.sh)

</details>



The AgentDock platform provides native desktop applications for macOS and Windows. These applications serve as the primary management interface for the end-user, providing a graphical UI to control the background `agentdock` service, manage Cloudflare tunnels, configure Model Context Protocol (MCP) settings, and monitor health status.

While the core runtime is written in Go, the desktop applications are built using platform-native frameworks (Swift for macOS, WPF/.NET 8 for Windows) to ensure seamless integration with system features like menu bars, system trays, and secure credential storage (Keychain and DPAPI).

### System Overview

The desktop applications act as orchestrators for the underlying `agentdock` binary. They communicate with the service via HTTP health checks [desktop/windows/control-panel/Services/RuntimeService.cs:85-86]() and manage its lifecycle using platform-specific service managers (e.g., `SMAppService` on macOS [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:67-70]() or Scheduled Tasks on Windows [desktop/windows/control-panel/App.xaml.cs:44-49]()).

#### Application Architecture Mapping

The following diagram bridges the high-level GUI concepts to the underlying code entities:

```mermaid
graph TD
    subgraph "GUI Layer (Native)"
        macOS["macOS Menu Bar (Swift)"]
        WinCP["Windows Control Panel (WPF)"]
    end

    subgraph "Code Entity Space"
        AppDelegate["AppDelegate.swift"]
        ServiceController["ServiceController.swift"]
        MainWindow["MainWindow.xaml.cs"]
        RuntimeService["RuntimeService.cs"]
    end

    subgraph "Core Service"
        CoreBinary["agentdock (Go)"]
        Manifest["runtime.json"]
    end

    macOS --> AppDelegate
    AppDelegate --> ServiceController
    WinCP --> MainWindow
    MainWindow --> RuntimeService
    
    ServiceController --> CoreBinary
    RuntimeService --> CoreBinary
    RuntimeService -.-> Manifest
    ServiceController -.-> Manifest
```
**Sources:** [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:5-17](), [desktop/windows/control-panel/MainWindow.xaml.cs:15-21](), [desktop/windows/control-panel/Services/RuntimeService.cs:38-42]()

---

## macOS Menu Bar App

The macOS application is a Swift-based utility that resides in the system menu bar. It focuses on background service persistence and providing quick access to MCP connection details.

*   **Lifecycle Management:** Managed by `AppDelegate`, which handles background launching (`--background` flag) and status polling [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:8-11]().
*   **Service Control:** Uses `ServiceController` to interact with the `agentdock` binary and manage background registration via `SMAppService` [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:67-70]().
*   **Configuration UI:** The `SetupWindowController` provides a tabbed interface for switching between tunnel modes (Local, Quick, Named) and managing NexusDock pairing [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift:11-21]().
*   **Permissions:** Includes a dedicated `DesktopPermissionsWindowController` to guide users through granting necessary macOS permissions (Screen Recording, Accessibility, etc.) [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift:78-78]().

For details, see [macOS Menu Bar App](#5.1).

**Sources:** [desktop/macos/AgentDockApp/Sources/AppDelegate.swift](), [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift]()

---

## Windows Control Panel & Tray

The Windows implementation is a .NET 8 WPF application that provides a comprehensive control panel for service management and advanced configuration.

*   **Runtime Monitoring:** The `RuntimeService` class provides a `GetSnapshotAsync` method that aggregates the state of the core process, health checks, tunnel status, and NexusDock connectivity [desktop/windows/control-panel/Services/RuntimeService.cs:43-46]().
*   **Privilege Escalation:** To perform administrative actions (like installing the service or managing scheduled tasks), the app uses a specialized `--task-admin` mode [desktop/windows/control-panel/App.xaml.cs:44-49]().
*   **Secure Storage:** Sensitive credentials like the `Bearer Token`, `OAuth Password`, and `Tunnel Token` are encrypted using Windows DPAPI via `ReadProtectedText` [desktop/windows/control-panel/Services/RuntimeService.cs:122-124]().
*   **System Tray:** Integrated via `Forms.NotifyIcon` within `App.xaml.cs`, allowing the application to run in the background with a persistent status indicator [desktop/windows/control-panel/App.xaml.cs:25-28]().

For details, see [Windows Control Panel & Tray](#5.2).

**Sources:** [desktop/windows/control-panel/MainWindow.xaml.cs](), [desktop/windows/control-panel/Services/RuntimeService.cs](), [desktop/windows/control-panel/App.xaml.cs]()

---

## Desktop Runtime Integration

Both applications share a common logic pattern for bridging the GUI to the Go-based core. This is defined by the `runtime.json` manifest, which acts as the source of truth for file paths and configuration [desktop/windows/control-panel/Services/RuntimeService.cs:38-42]().

### Desktop Service Interaction Flow

This diagram illustrates how a user action in the UI propagates to the background service:

```mermaid
sequenceDiagram
    participant User
    participant GUI as "GUI (MainWindow / SetupWindow)"
    participant Controller as "ServiceController / RuntimeService"
    participant OS as "OS Service Manager (launchd / TaskSchd)"
    participant Core as "agentdock core"

    User->>GUI: Click "Start Service"
    GUI->>Controller: RunActionAsync("start")
    Controller->>OS: Trigger Service Start
    OS->>Core: Launch process
    loop Health Check
        Controller->>Core: GET /health
        Core-->>Controller: 200 OK (Version, Healthy)
    end
    Controller-->>GUI: Update Status (Healthy)
    GUI-->>User: Show "Running"
```
**Sources:** [desktop/windows/control-panel/MainWindow.xaml.cs:58-60](), [desktop/windows/control-panel/Services/RuntimeService.cs:131-160](), [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift:33-34]()

### Shared Features Table

| Feature | macOS Implementation | Windows Implementation |
| :--- | :--- | :--- |
| **Service Manager** | `SMAppService` [AppDelegate.swift:67]() | Scheduled Tasks [App.xaml.cs:44]() |
| **Auth Storage** | Keychain (via `ServiceController`) | DPAPI (`auth-token.dpapi`) [RuntimeService.cs:122]() |
| **Update Check** | `InstallerRunner` [SetupWindowController.swift:12]() | `CheckForUpdatesAsync` [RuntimeService.cs:162]() |
| **Tunnel Control** | `reconcileTunnelRegistration` [AppDelegate.swift:38]() | `RunTunnelActionAsync` [RuntimeService.cs:137]() |
| **UI Framework** | AppKit / Swift | WPF / .NET 8 |

**Sources:** [desktop/macos/AgentDockApp/Sources/AppDelegate.swift](), [desktop/windows/control-panel/Services/RuntimeService.cs](), [desktop/windows/control-panel/App.xaml.cs]()

---

# Page: macOS Menu Bar App

# macOS Menu Bar App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/macos/AgentDockApp/Sources/ACPConfiguration.swift](desktop/macos/AgentDockApp/Sources/ACPConfiguration.swift)
- [desktop/macos/AgentDockApp/Sources/AdvancedSettingsWindowController.swift](desktop/macos/AgentDockApp/Sources/AdvancedSettingsWindowController.swift)
- [desktop/macos/AgentDockApp/Sources/AppDelegate.swift](desktop/macos/AgentDockApp/Sources/AppDelegate.swift)
- [desktop/macos/AgentDockApp/Sources/AppPaths.swift](desktop/macos/AgentDockApp/Sources/AppPaths.swift)
- [desktop/macos/AgentDockApp/Sources/AppVersion.swift](desktop/macos/AgentDockApp/Sources/AppVersion.swift)
- [desktop/macos/AgentDockApp/Sources/ApplicationMenu.swift](desktop/macos/AgentDockApp/Sources/ApplicationMenu.swift)
- [desktop/macos/AgentDockApp/Sources/DesktopPermissionChecker.swift](desktop/macos/AgentDockApp/Sources/DesktopPermissionChecker.swift)
- [desktop/macos/AgentDockApp/Sources/DesktopPermissionsWindowController.swift](desktop/macos/AgentDockApp/Sources/DesktopPermissionsWindowController.swift)
- [desktop/macos/AgentDockApp/Sources/FileAccessPermissionChecker.swift](desktop/macos/AgentDockApp/Sources/FileAccessPermissionChecker.swift)
- [desktop/macos/AgentDockApp/Sources/FileAccessPermissionsWindowController.swift](desktop/macos/AgentDockApp/Sources/FileAccessPermissionsWindowController.swift)
- [desktop/macos/AgentDockApp/Sources/InstallerConfiguration.swift](desktop/macos/AgentDockApp/Sources/InstallerConfiguration.swift)
- [desktop/macos/AgentDockApp/Sources/InstallerRunner.swift](desktop/macos/AgentDockApp/Sources/InstallerRunner.swift)
- [desktop/macos/AgentDockApp/Sources/PermissionUIComponents.swift](desktop/macos/AgentDockApp/Sources/PermissionUIComponents.swift)
- [desktop/macos/AgentDockApp/Sources/ServiceConfigurationController.swift](desktop/macos/AgentDockApp/Sources/ServiceConfigurationController.swift)
- [desktop/macos/AgentDockApp/Sources/ServiceController.swift](desktop/macos/AgentDockApp/Sources/ServiceController.swift)
- [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift](desktop/macos/AgentDockApp/Sources/SetupWindowController.swift)
- [desktop/macos/AgentDockApp/Sources/main.swift](desktop/macos/AgentDockApp/Sources/main.swift)
- [desktop/macos/AgentDockApp/Tests/InstallerConfigurationTests.swift](desktop/macos/AgentDockApp/Tests/InstallerConfigurationTests.swift)
- [desktop/macos/AgentDockApp/Tests/PermissionCheckerTests.swift](desktop/macos/AgentDockApp/Tests/PermissionCheckerTests.swift)
- [desktop/macos/AgentDockApp/Tests/ServiceControllerValidationTests.swift](desktop/macos/AgentDockApp/Tests/ServiceControllerValidationTests.swift)
- [internal/desktopruntime/control_darwin_test.go](internal/desktopruntime/control_darwin_test.go)
- [packaging/macos/build-app.sh](packaging/macos/build-app.sh)

</details>



The **AgentDockApp** is a Swift-based macOS application that serves as the graphical control interface for the AgentDock runtime. It resides in the macOS menu bar and manages the lifecycle of background services, public access tunnels, and system-level permissions.

## Architecture Overview

The application follows a delegate-based architecture centered around the `AppDelegate`, which orchestrates the menu bar presence and coordinates between the service controller and the configuration UI.

### Core Components

| Component | Responsibility |
| :--- | :--- |
| `AppDelegate` | Application lifecycle, menu bar integration, and update handoff logic. |
| `ServiceController` | Wrapper for `SMAppService` to manage background `launchd` agents. |
| `SetupWindowController` | Primary configuration UI for service installation and tunnel modes. |
| `InstallerRunner` | Orchestrates the installation transaction, including file snapshots and rollbacks. |
| `MenuLoginAgentController` | Manages the `AgentDockLoginHelper` for "Launch at Login" functionality. |
| `AppPaths` | Centralized definition of all file system locations within the App Bundle and `Application Support`. |

### Natural Language to Code Entity Mapping

The following diagram bridges system concepts to their specific Swift implementation entities.

**Entity Association Map**
```mermaid
graph TD
    subgraph "macOS System Space"
        SystemTray["NSStatusBar / NSStatusItem"]
        Launchd["launchd (SMAppService)"]
        LoginItems["SMLoginItem / Login Helper"]
        TCC["TCC (Permissions)"]
    end

    subgraph "AgentDock Code Entity Space"
        AppDel["AppDelegate [desktop/macos/AgentDockApp/Sources/AppDelegate.swift]"]
        SvcCtrl["ServiceController [desktop/macos/AgentDockApp/Sources/ServiceController.swift]"]
        SetupWin["SetupWindowController [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift]"]
        InstRunner["InstallerRunner [desktop/macos/AgentDockApp/Sources/InstallerRunner.swift]"]
        LoginAgent["MenuLoginAgentController [desktop/macos/AgentDockApp/Sources/MenuLoginAgentController.swift]"]
        PermCheck["DesktopPermissionChecker [desktop/macos/AgentDockApp/Sources/DesktopPermissionChecker.swift]"]
    end

    AppDel -->|"manages"| SystemTray
    SvcCtrl -->|"wraps"| Launchd
    LoginAgent -->|"registers"| LoginItems
    PermCheck -->|"queries"| TCC
    
    AppDel --> SvcCtrl
    SetupWin --> InstRunner
    InstRunner --> SvcCtrl
```
**Sources:** [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:5-17](), [desktop/macos/AgentDockApp/Sources/ServiceController.swift:80-90](), [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift:11-16]()

---

## Application Lifecycle & Background Services

The app utilizes Apple's `ServiceManagement` framework (`SMAppService`) to ensure the AgentDock Core and Tunnel processes run as background agents.

### Service Management
AgentDock defines two primary background labels:
1.  `com.uvwt.agentdock.core`: The main Go-based runtime [desktop/macos/AgentDockApp/Sources/ServiceController.swift:81]().
2.  `com.uvwt.agentdock.tunnel`: The `cloudflared` process for public access [desktop/macos/AgentDockApp/Sources/ServiceController.swift:82]().

The `ServiceController` manages these via `SMAppService.agent(plistName:)`. It provides methods to `start()`, `stop()`, and `restart()` services by registering or unregistering these agents with the system [desktop/macos/AgentDockApp/Sources/ServiceController.swift:138-156]().

### Update Handoff Protocol
When the app is updated, the `AppDelegate` executes a specific recovery sequence in `restoreBackgroundServicesAfterUpdate`:
1.  Loads the previous service state from `update-services.json` [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:60-62]().
2.  Re-registers the `SMAppService` agents to ensure the new bundle's definitions are active [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:67-70]().
3.  Writes a handoff ACK to `update-handoff.json` to signal the external updater that the new version has successfully taken control [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:72]().
4.  Reconciles the tunnel state based on the persistent configuration [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:89]().

**Sources:** [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:56-113](), [desktop/macos/AgentDockApp/Sources/ServiceController.swift:80-136]()

---

## Installation and Configuration Logic

The `InstallerRunner` class handles the transition from a "Missing" state to an "Installed" state. It treats configuration changes as atomic transactions.

### Installation Transaction Flow
```mermaid
sequenceDiagram
    participant UI as SetupWindowController
    participant IR as InstallerRunner
    participant Mig as LegacyDesktopRuntimeMigration
    participant SC as ServiceController
    participant Env as ManagedEnvironment

    UI->>IR: run(request)
    IR->>IR: validatePersistentAppLocation()
    IR->>SC: stop() services
    IR->>IR: snapshotManagedFiles()
    IR->>Mig: begin() migration
    IR->>Env: prepareConfiguration()
    IR->>SC: runInBackground (write files)
    IR->>SC: start() Core
    alt Tunnel Mode != local
        IR->>SC: setTunnelEnabled(true)
        IR->>IR: waitForQuickTunnelURL()
    end
    IR->>Mig: commit()
    IR-->>UI: InstallResult
```
**Sources:** [desktop/macos/AgentDockApp/Sources/InstallerRunner.swift:40-116](), [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift:356-380]()

### Tunnel Modes
The application supports three tunnel modes defined in `TunnelMode`:
*   `local` (`none`): No public access [desktop/macos/AgentDockApp/Sources/InstallerConfiguration.swift:10]().
*   `quick`: Automatically generated temporary Cloudflare URL [desktop/macos/AgentDockApp/Sources/InstallerConfiguration.swift:11]().
*   `named`: User-provided custom HTTPS domain and Cloudflare Tunnel Token [desktop/macos/AgentDockApp/Sources/InstallerConfiguration.swift:12]().

### Configuration Persistence
Configurations are stored in `agentdock.env` and `cloudflared.env` within the `~/Library/Application Support/AgentDock` directory [desktop/macos/AgentDockApp/Sources/AppPaths.swift:18-20](). The `ManagedEnvironment` class (tested in `InstallerConfigurationTests`) handles parsing and updating these key-value pairs while preserving comments [desktop/macos/AgentDockApp/Tests/InstallerConfigurationTests.swift:30-58]().

**Sources:** [desktop/macos/AgentDockApp/Sources/InstallerConfiguration.swift:3-26](), [desktop/macos/AgentDockApp/Sources/AppPaths.swift:3-33]()

---

## Permission Management

AgentDock requires specific system permissions to operate effectively as an AI agent runtime. The app includes specialized checkers to verify these statuses.

### Permission Checkers
*   **Desktop Permission Checker**: Uses `CGPreflightScreenCaptureAccess()` and `AXIsProcessTrusted()` to check for Screen Recording and Accessibility permissions [desktop/macos/AgentDockApp/Sources/DesktopPermissionChecker.swift:5-20]().
*   **File Access Checker**: Verifies that the app can read/write to the user's home directory and the AgentDock workspace. It attempts to write a temporary `.permission_test` file to confirm actual sandbox escape or TCC approval [desktop/macos/AgentDockApp/Sources/FileAccessPermissionChecker.swift:20-45]().

### UI Integration
The `DesktopPermissionsWindowController` provides a unified view for the user to check and request these permissions, providing deep links to the macOS System Settings "Privacy & Security" panels [desktop/macos/AgentDockApp/Sources/DesktopPermissionsWindowController.swift:40-60]().

**Sources:** [desktop/macos/AgentDockApp/Sources/DesktopPermissionChecker.swift:1-30](), [desktop/macos/AgentDockApp/Sources/FileAccessPermissionChecker.swift:1-50]()

---

## Advanced Settings & ACP

The `AdvancedSettingsWindowController` manages complex runtime configurations, including the **Agent Control Protocol (ACP)** and Browser Automation settings.

### ACP Configuration
Users can enable the "Coding Agent" and select presets like `codex` or `grok` [desktop/macos/AgentDockApp/Sources/AdvancedSettingsWindowController.swift:44-46](). 
*   The `ACPAgentPreset` enum resolves the specific command and arguments required for the selected agent [desktop/macos/AgentDockApp/Sources/ACPConfiguration.swift:40-60]().
*   The configuration is persisted as `AGENTDOCK_ACP_COMMAND` and `AGENTDOCK_ACP_ARGS_JSON` in the environment file [desktop/macos/AgentDockApp/Sources/ServiceConfigurationController.swift:93-94]().

### Browser CDP
The app allows toggling Browser automation. It can either manage an isolated browser instance or reuse an existing one by detecting local Chrome/Edge installations [desktop/macos/AgentDockApp/Sources/AdvancedSettingsWindowController.swift:4-27]().

**Sources:** [desktop/macos/AgentDockApp/Sources/AdvancedSettingsWindowController.swift:29-130](), [desktop/macos/AgentDockApp/Sources/ServiceConfigurationController.swift:80-100]()

---

## AgentDockLoginHelper

The `AgentDockLoginHelper` is a minimal standalone Swift executable located in the `Helpers` directory of the app bundle [packaging/macos/build-app.sh:108](). 

Its sole purpose is to launch the main `AgentDock.app` with the `--background` flag when the user logs in, provided the "Launch at Login" setting is enabled [desktop/macos/AgentDockApp/Sources/MenuLoginAgentController.swift:5-15](). This ensures the menu bar icon appears automatically without interrupting the user with the setup window.

**Sources:** [packaging/macos/build-app.sh:90-100](), [desktop/macos/AgentDockApp/Sources/MenuLoginAgentController.swift:1-40]()

---

# Page: Windows Control Panel & Tray

# Windows Control Panel & Tray

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agentdock-tray/main_windows.go](cmd/agentdock-tray/main_windows.go)
- [desktop/windows/control-panel/AgentDock.ControlPanel.csproj](desktop/windows/control-panel/AgentDock.ControlPanel.csproj)
- [desktop/windows/control-panel/App.xaml](desktop/windows/control-panel/App.xaml)
- [desktop/windows/control-panel/App.xaml.cs](desktop/windows/control-panel/App.xaml.cs)
- [desktop/windows/control-panel/MainWindow.xaml](desktop/windows/control-panel/MainWindow.xaml)
- [desktop/windows/control-panel/MainWindow.xaml.cs](desktop/windows/control-panel/MainWindow.xaml.cs)
- [desktop/windows/control-panel/Models/RuntimeModels.cs](desktop/windows/control-panel/Models/RuntimeModels.cs)
- [desktop/windows/control-panel/Services/KillOnCloseJob.cs](desktop/windows/control-panel/Services/KillOnCloseJob.cs)
- [desktop/windows/control-panel/Services/RuntimeService.cs](desktop/windows/control-panel/Services/RuntimeService.cs)
- [desktop/windows/control-panel/Services/TaskAdminService.cs](desktop/windows/control-panel/Services/TaskAdminService.cs)
- [desktop/windows/control-panel/UpdateProgressWindow.xaml](desktop/windows/control-panel/UpdateProgressWindow.xaml)
- [desktop/windows/control-panel/UpdateProgressWindow.xaml.cs](desktop/windows/control-panel/UpdateProgressWindow.xaml.cs)
- [desktop/windows/control-panel/app.manifest](desktop/windows/control-panel/app.manifest)
- [desktop/windows/tray/app_windows.go](desktop/windows/tray/app_windows.go)
- [packaging/assets/agentdock.png](packaging/assets/agentdock.png)
- [packaging/windows/assets/agentdock.ico](packaging/windows/assets/agentdock.ico)
- [packaging/windows/includes/messages.iss](packaging/windows/includes/messages.iss)
- [scripts/test/windows_ui_test.go](scripts/test/windows_ui_test.go)

</details>



The AgentDock Windows desktop environment consists of a WPF-based Control Panel for configuration and a lightweight Go-based system tray application for status monitoring and quick actions. These components coordinate the lifecycle of the core Go service and Cloudflare tunnels on the Windows platform.

## Overview and UI Structure

The Control Panel is a .NET 8 WPF application providing a graphical interface for managing the AgentDock runtime. It is structured into three primary tabs:

*   **Overview**: Displays the current status of the service, health checks, Nexus connection, and version information. It provides controls for starting, stopping, and restarting the service, as well as managing access credentials (Bearer Token and OAuth Password) [desktop/windows/control-panel/MainWindow.xaml:33-109]().
*   **Public Access**: Configures the tunnel mode (`none`, `quick`, or `named`). It allows users to set up Cloudflare Tunnels with custom domains and manage the associated Tunnel Tokens [desktop/windows/control-panel/MainWindow.xaml:111-178]().
*   **Advanced Settings**: Manages internal service parameters including port selection, log levels, browser automation settings (CDP URL, reuse modes), and Agent Control Protocol (ACP) configurations [desktop/windows/control-panel/MainWindow.xaml:180-280]().

### Runtime Snapshot Pattern

The UI does not maintain long-lived state directly. Instead, it uses a polling/snapshot pattern managed by `RuntimeService.GetSnapshotAsync` [desktop/windows/control-panel/Services/RuntimeService.cs:43-120]().

| Entity | Role | Source |
| :--- | :--- | :--- |
| `RuntimeSnapshot` | A record containing the full state of the manifest, settings, and process health. | [desktop/windows/control-panel/Models/RuntimeModels.cs:101-118]() |
| `RefreshAsync` | Orchestrates the background refresh gate to update the UI from a new snapshot. | [desktop/windows/control-panel/MainWindow.xaml.cs:41-70]() |
| `ApplySnapshot` | Maps the data from a `RuntimeSnapshot` to specific WPF XAML elements. | [desktop/windows/control-panel/MainWindow.xaml.cs:72-143]() |

**Sources:** [desktop/windows/control-panel/MainWindow.xaml:33-280](), [desktop/windows/control-panel/MainWindow.xaml.cs:41-143](), [desktop/windows/control-panel/Services/RuntimeService.cs:43-120](), [desktop/windows/control-panel/Models/RuntimeModels.cs:101-118]()

---

## Process & Privilege Management

AgentDock handles process elevation and cleanup using native Windows features to ensure the core service can perform administrative tasks when requested.

### Privilege Escalation via Scheduled Tasks
To allow the core service to run with administrator privileges without repeated UAC prompts, the application uses the Windows Task Scheduler. The `TaskAdminService` manages a task named `AgentDock` configured with `TaskRunLevelHighest` [desktop/windows/control-panel/Services/TaskAdminService.cs:11-16]().

*   **Elevation Broker**: The Control Panel launches itself with the `--task-admin` flag to perform administrative actions (create/remove/enable tasks) [desktop/windows/control-panel/App.xaml.cs:44-49]().
*   **Task Configuration**: The task is tied to the specific user SID to prevent cross-user execution [desktop/windows/control-panel/Services/TaskAdminService.cs:137-148]().

### Job Objects for Process Cleanup
To prevent "zombie" processes when the Control Panel is closed, it utilizes Windows Job Objects via `KillOnCloseJob`. This ensures that if the Control Panel UI is responsible for a process tree, the entire tree is terminated when the parent handle is closed.

### Credential Storage (DPAPI)
Sensitive credentials, such as the `auth-token`, `oauth-password`, and `cloudflared-token`, are never stored in plain text. The `RuntimeService` utilizes the Windows Data Protection API (DPAPI) to encrypt these values at rest, bound to the current user context [desktop/windows/control-panel/Services/RuntimeService.cs:122-124]().

**Sources:** [desktop/windows/control-panel/Services/TaskAdminService.cs:11-49](), [desktop/windows/control-panel/App.xaml.cs:44-49](), [desktop/windows/control-panel/Services/RuntimeService.cs:122-124]()

---

## System Tray Integration

The `agentdock-tray.exe` is a Go application that provides a native Win32 system tray icon. It acts as a lightweight controller that remains active even when the main Control Panel window is closed.

### Implementation Architecture
The tray application is built using direct calls to `user32.dll` and `shell32.dll` rather than a heavyweight UI framework [desktop/windows/tray/app_windows.go:77-108]().

### Code Entity Mapping
The following diagram bridges the Win32 API concepts to the tray implementation:

```mermaid
graph TD
    subgraph "Win32 Space"
        WND["Window Procedure (HWND)"]
        NOTIFY["Shell_NotifyIconW"]
        MENU["TrackPopupMenu"]
    end

    subgraph "Tray Implementation (Go)"
        RUN["tray.Run()"]
        LOOP["runMessageLoop()"]
        PROC["windowProcedure()"]
        STATE["trayState"]
    end

    RUN -->|LockOSThread| LOOP
    LOOP -->|RegisterClassExW| WND
    LOOP -->|procShellNotifyIconW| NOTIFY
    WND -->|DispatchMessageW| PROC
    PROC -->|menuStatus| MENU
    PROC -->|wmTimer| STATE
    
    style RUN stroke-dasharray: 5 5
    style WND stroke-width:2px
```

**Sources:** [cmd/agentdock-tray/main_windows.go:1-17](), [desktop/windows/tray/app_windows.go:188-220](), [desktop/windows/tray/app_windows.go:77-118]()

---

## Update Pipeline

AgentDock includes a dedicated update flow that coordinates between the C# Control Panel and the Go core binary's update logic.

### Update Flow Sequence
1.  **Check**: `RuntimeService.CheckForUpdatesAsync` calls the core binary with `service status` to retrieve version info [desktop/windows/control-panel/Services/RuntimeService.cs:162-166]().
2.  **UI Trigger**: If an update is available, `MainWindow` opens `UpdateProgressWindow` [desktop/windows/control-panel/MainWindow.xaml.cs:167-175]().
3.  **Execution**: The `UpdateProgressWindow` calls `RuntimeService.PerformUpdateAsync`, which subscribes to an `IProgress<UpdateProgress>` stream [desktop/windows/control-panel/UpdateProgressWindow.xaml.cs:1-50]().
4.  **Progress Mapping**: The percentage and status messages are piped directly to the WPF `ProgressBar` and `StatusText` elements [desktop/windows/control-panel/UpdateProgressWindow.xaml:34-39]().

### Entity Interaction Diagram

```mermaid
sequenceDiagram
    participant UI as MainWindow.xaml.cs
    participant RS as RuntimeService.cs
    participant UPW as UpdateProgressWindow.xaml
    participant CORE as agentdock.exe (Go)

    UI->>RS: CheckForUpdatesAsync()
    RS->>CORE: service status --json
    CORE-->>RS: UpdateCheckResult
    RS-->>UI: updateAvailable = true
    UI->>UPW: ShowDialog()
    UPW->>RS: PerformUpdateAsync(progress)
    loop Update Steps
        RS->>CORE: update apply
        CORE-->>RS: Progress JSON
        RS->>UPW: Report(UpdateProgress)
        UPW->>UPW: Update ProgressBar.Value
    end
    UPW-->>UI: Close
```

**Sources:** [desktop/windows/control-panel/Services/RuntimeService.cs:162-166](), [desktop/windows/control-panel/UpdateProgressWindow.xaml:21-49](), [desktop/windows/control-panel/Models/RuntimeModels.cs:145-160]()

---

# Page: Installation & Deployment

# Installation & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-installer.yml](.github/workflows/windows-installer.yml)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [scripts/install/install-linux-platform.sh](scripts/install/install-linux-platform.sh)
- [scripts/install/install-macos-platform.sh](scripts/install/install-macos-platform.sh)
- [scripts/install/manage-windows.ps1](scripts/install/manage-windows.ps1)
- [scripts/test/test-install-macos.sh](scripts/test/test-install-macos.sh)
- [scripts/test/testdata/fake-cloudflared/main.go](scripts/test/testdata/fake-cloudflared/main.go)

</details>



AgentDock is designed for cross-platform availability, providing native installers and management tools for Windows, macOS, and Linux. The deployment architecture focuses on secure, repeatable installations that include both the core Go runtime and necessary sidecars like `cloudflared` for secure tunneling.

### Platform Availability

| Platform | Deployment Method | Primary Installer/Script |
| :--- | :--- | :--- |
| **Windows** | Inno Setup Graphical Installer | `AgentDock.iss`, `install.ps1` |
| **macOS** | App Bundle / DMG | `build-app.sh`, `install-macos-platform.sh` |
| **Linux** | Shell Script / systemd | `install.sh`, `install-linux-platform.sh` |
| **Docker** | Container Image | `Dockerfile` |

Sources: [README.md:75-84](), [.github/workflows/release.yml:19-112]()

---

## Deployment Architecture Overview

The installation process generally follows a tiered approach: 
1. **Packaging**: Assets are compiled and bundled (binaries, core-skills, and sidecars).
2. **Distribution**: Bundles are uploaded as GitHub Releases or Docker images.
3. **Installation**: Platform-specific scripts handle environment setup, service registration, and initial authentication.

### Unified Deployment Flow

The following diagram illustrates how the build system translates into deployed entities across different operating systems.

**Build to Deployment Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        B["Build Process"]
        I["Installation"]
        U["Update"]
    end

    subgraph "Code Entity Space"
        CI[".github/workflows/release.yml"]
        PK["packaging/build-core-skill-bundle.py"]
        
        subgraph "Windows Entities"
            ISS["AgentDock.iss (Inno Setup)"]
            IPS["scripts/install/install.ps1"]
            MNG_W["scripts/install/manage-windows.ps1"]
        end

        subgraph "Unix Entities"
            IMS["scripts/install/install-macos-platform.sh"]
            ILS["scripts/install/install-linux-platform.sh"]
            UPD["internal/update/update.go"]
        end
    end

    B --> CI
    CI --> PK
    I --> ISS
    I --> IPS
    I --> IMS
    I --> ILS
    U --> UPD
    IPS -.-> MNG_W
```
Sources: [.github/workflows/release.yml:43-53](), [.github/workflows/windows-installer.yml:63-98](), [scripts/install/manage-windows.ps1:1-30]()

---

## Windows Deployment (Inno Setup & PowerShell)

Windows installation utilizes a hybrid approach. A graphical **Inno Setup** wizard (`AgentDock.iss`) provides the user interface, while a robust **PowerShell engine** (`install.ps1`) performs the heavy lifting, including:
* **Tunnel Configuration**: Setting up Quick or Named Cloudflare tunnels.
* **Privilege Management**: Using a broker (`launch-windows-process.ps1`) via Scheduled Tasks to handle elevation.
* **Diagnostics**: An INI-based channel for reporting installation progress to the UI.

For details, see [Windows Installer (Inno Setup + PowerShell)](#6.1).

Sources: [.github/workflows/windows-installer.yml:51-61](), [scripts/install/manage-windows.ps1:1-20]()

---

## macOS & Linux Installation

On macOS and Linux, AgentDock provides streamlined shell-based installation paths.

* **macOS**: The deployment involves a universal app bundle created via `build-app.sh` using `lipo` to combine `amd64` and `arm64` binaries. It integrates with `LaunchAgents` for service persistence.
* **Linux**: A unified `install.sh` script detects the environment and utilizes `install-linux-platform.sh` to configure `systemd` or `openrc` services.

For details, see [macOS & Linux Installation](#6.2).

Sources: [scripts/install/install-macos-platform.sh:39-55](), [scripts/install/install-linux-platform.sh:185-201]()

---

## Self-Update System

AgentDock features a built-in self-update mechanism designed to be transactional and safe. The system ensures that if an update fails, the previous working version is restored.

**Update Transaction Lifecycle**
```mermaid
sequenceDiagram
    participant U as update.go
    participant P as Platform Logic (apply_unix.go / desktop_apply_windows.go)
    participant F as Filesystem

    U->>P: Start Update
    P->>F: Install (Extract new binary)
    alt Success
        P->>F: Commit (Swap binaries)
        P->>U: Success
    else Failure
        P->>F: Restore (Rollback to backup)
        P->>U: Error
    end
    U->>P: Finish (Cleanup)
```

Key components include:
* **`update.go`**: The central orchestrator.
* **Transactional Pipeline**: (Install → Restore → Finish → Commit) ensures atomic updates on Unix-like systems.
* **Platform Specialization**: `desktop_apply_darwin.go` handles macOS codesign validation, while `desktop_apply_windows.go` manages service restarts.

For details, see [Self-Update System](#6.3).

Sources: [.github/workflows/release.yml:49-51](), [scripts/install/manage-windows.ps1:10-18]()

---

# Page: Windows Installer (Inno Setup + PowerShell)

# Windows Installer (Inno Setup + PowerShell)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/desktopruntime/service_startup_windows.go](internal/desktopruntime/service_startup_windows.go)
- [internal/desktopruntime/tunnel_state_windows.go](internal/desktopruntime/tunnel_state_windows.go)
- [internal/desktopruntime/tunnel_state_windows_test.go](internal/desktopruntime/tunnel_state_windows_test.go)
- [packaging/windows/AgentDock.iss](packaging/windows/AgentDock.iss)
- [packaging/windows/includes/code.iss](packaging/windows/includes/code.iss)
- [packaging/windows/languages/ChineseSimplified.isl](packaging/windows/languages/ChineseSimplified.isl)
- [scripts/install/install.ps1](scripts/install/install.ps1)
- [scripts/install/launch-windows-process.ps1](scripts/install/launch-windows-process.ps1)
- [scripts/install/uninstall-windows.ps1](scripts/install/uninstall-windows.ps1)
- [scripts/test/test-install-windows.ps1](scripts/test/test-install-windows.ps1)

</details>



The AgentDock Windows deployment system is a multi-stage pipeline combining **Inno Setup** for the wizard UI and package management, and a robust **PowerShell engine** for environment configuration, security initialization, and service orchestration. It is designed to handle both fresh installations and upgrades from legacy PowerShell-managed versions while enforcing security boundaries via DPAPI and Task Scheduler elevation.

## System Architecture Overview

The installation process transitions from a Pascal-based setup environment into a privileged PowerShell execution context.

### Installer Components and Data Flow

| Component | Technology | Role |
| :--- | :--- | :--- |
| `AgentDock.iss` | Inno Setup | Entry point, architecture detection, file extraction, and uninstaller registration. |
| `code.iss` | Pascal Script | Logic for detecting existing installs, resolving paths, and bridging to PowerShell. |
| `install.ps1` | PowerShell 5.1+ | The "Engine": Configures `runtime.json`, initializes OAuth/DPAPI secrets, and manages Cloudflare tunnels. |
| `launch-windows-process.ps1` | PowerShell | Elevation Broker: Uses ephemeral Scheduled Tasks to launch processes outside the Installer's restricted token. |
| `uninstall-windows.ps1` | PowerShell | Cleanup: Gracefully stops processes, removes registry keys, and purges data if requested. |

### Process Elevation Flow
```mermaid
graph TD
    A["AgentDockSetup.exe (Standard User)"] --> B["code.iss: DetectExistingInstallation"]
    B --> C["code.iss: ResolveInstallRoot"]
    C --> D["Inno Setup: Extract Files to {tmp}"]
    D --> E["code.iss: LaunchRuntimeProcess"]
    E --> F["launch-windows-process.ps1"]
    F --> G["Scheduled Task (Limited/Interactive)"]
    G --> H["install.ps1 (The Engine)"]
    H --> I["runtime.json / DPAPI Secrets"]
    H --> J["agentdock-tray.exe (Launch)"]
```
**Sources:** `packaging/windows/AgentDock.iss` [1-87](), `packaging/windows/includes/code.iss` [185-209](), `scripts/install/launch-windows-process.ps1` [52-73]()

---

## Inno Setup & Pascal Logic (`code.iss`)

The Pascal script handles environmental discovery before the actual file deployment begins.

### Key Functions
- **`ResolveInstallRoot`**: Determines the target directory. It prioritizes the `/DIR=` parameter, followed by existing registry entries in `Software\Microsoft\Windows\CurrentVersion\Uninstall\{AppId}_is1`, defaulting to `{localappdata}\AgentDock` [packaging/windows/includes/code.iss:36-54]().
- **`DetectExistingInstallation`**: Identifies if AgentDock was previously installed via a legacy PowerShell script or a prior Inno Setup version by checking for `agentdock.exe` and `runtime.json` in the resolved root [packaging/windows/includes/code.iss:61-92]().
- **`LaunchRuntimeProcess`**: A critical wrapper that calls `launch-windows-process.ps1`. This is necessary because Inno Setup 6.7+ enables `ProcessRedirectionTrustPolicy`, which can interfere with long-lived runtime processes. Using a broker ensures the runtime starts in a clean user context [packaging/windows/includes/code.iss:185-209]().

**Sources:** `packaging/windows/includes/code.iss` [36-54](), [61-92](), [185-209]()

---

## PowerShell Installation Engine (`install.ps1`)

`install.ps1` is the core deployment script. It is invoked by the installer with parameters derived from the Wizard UI (e.g., `TunnelMode`, `CorePrivilegeMode`).

### 1. Credential & Secret Initialization
The script ensures that every installation has unique, machine-bound secrets using Windows **Data Protection API (DPAPI)**.
- **`New-AgentDockSecret`**: Generates cryptographically secure random hex strings [scripts/install/install.ps1:135-146]().
- **`Write-ProtectedText`**: Wraps `[System.Security.Cryptography.ProtectedData]::Protect` to encrypt secrets (OAuth passwords, tokens) so they can only be decrypted by the same Windows user [scripts/install/install.ps1:152-165]().

### 2. Manifest Management (`runtime.json`)
The script generates a `runtime.json` manifest which the `desktopruntime` Go package uses to manage the service lifecycle. It maps installer choices to the following fields:
- `privilege_mode`: `standard` or `elevated`.
- `tunnel_mode`: `none`, `quick`, or `named`.
- `auth_token_path`: Points to the `.dpapi` file created during installation.

### 3. Cloudflare Tunnel Configuration
The engine supports three modes for public access:
- **Quick**: Launches `cloudflared` to generate a temporary `.trycloudflare.com` URL, which is then scraped from logs and written to `quick-tunnel-url.txt` [scripts/install/install.ps1:123-125]().
- **Named**: Uses a persistent `ServerUrl` and `TunnelToken` provided during setup.
- **None**: Local access only.

**Sources:** `scripts/install/install.ps1` [135-165](), [123-125](), `internal/desktopruntime/tunnel_state_windows.go` [169-200]()

---

## Elevation Broker (`launch-windows-process.ps1`)

Because the installer might run with different permissions than the final service, and to bypass Inno Setup's process tree restrictions, `launch-windows-process.ps1` acts as a broker.

### Implementation Details
- **Task Creation**: It dynamically creates a Windows Scheduled Task using `New-ScheduledTaskAction` and `New-ScheduledTaskPrincipal` [scripts/install/launch-windows-process.ps1:52-58]().
- **Environment Preservation**: It encodes current environment variables (like `AGENTDOCK_HOME`) into a Base64-encoded PowerShell command to ensure the child process inherits the correct context [scripts/install/launch-windows-process.ps1:25-32]().
- **Execution**: The task is registered with `RunLevel Limited` and `LogonType Interactive` to ensure it runs as the logged-in user, then immediately triggered and deleted [scripts/install/launch-windows-process.ps1:66-73]().

**Sources:** `scripts/install/launch-windows-process.ps1` [25-73]()

---

## Diagnostic & State Files

The installer and runtime communicate via specific files in the installation root to maintain state across updates and provide diagnostic data.

| File | Purpose | Logic |
| :--- | :--- | :--- |
| `runtime.json` | Main configuration manifest. | `internal/desktopruntime/manifest.go` |
| `cloudflared-mode.txt` | Persists the selected tunnel mode. | `internal/desktopruntime/tunnel_state_windows.go:58` |
| `server-url.txt` | The current active public URL. | `internal/desktopruntime/tunnel_state_windows.go:59` |
| `auth-token.dpapi` | DPAPI-encrypted static bearer token. | `internal/desktopruntime/tunnel_state_windows.go:176` |
| `install-result.ini` | Diagnostic channel for Inno Setup. | `packaging/windows/includes/code.iss` |

### Diagnostic Channel Mapping
```mermaid
classDiagram
    class InnoSetupLogic {
        +InstallWarningCode
        +ResultFilePath
        +GetLocalizedMessage()
    }
    class PowerShellInstaller {
        +$ResultFile
        +Write-TextAtomically()
        +Update-RuntimePublicUrl()
    }
    class RuntimeManifest {
        +PrivilegeMode
        +TunnelMode
        +PublicURL
    }
    InnoSetupLogic --> PowerShellInstaller : Invokes with -ResultFile
    PowerShellInstaller --> RuntimeManifest : Writes runtime.json
    PowerShellInstaller --> InnoSetupLogic : Writes .ini diagnostic
```
**Sources:** `packaging/windows/includes/code.iss` [16-17](), `scripts/install/install.ps1` [18-20](), `internal/desktopruntime/tunnel_state_windows.go` [91-98]()

---

## Uninstallation Logic (`uninstall-windows.ps1`)

The uninstaller performs a graceful teardown of the AgentDock environment.
- **Process Termination**: Uses `Get-CimInstance Win32_Process` to find and stop `agentdock.exe`, `agentdock-tray.exe`, and `cloudflared.exe` by their specific binary paths to avoid killing unrelated processes [scripts/install/uninstall-windows.ps1:29-38]().
- **Task Cleanup**: Removes the "AgentDock" scheduled task. If the task was created by an administrator, it triggers a UAC prompt via the tray helper to allow removal [scripts/install/uninstall-windows.ps1:100-136]().
- **Registry Cleanup**: Deletes the `AgentDock` and `AgentDockTray` keys from `HKCU\...\Run` [scripts/install/uninstall-windows.ps1:156-160]().

**Sources:** `scripts/install/uninstall-windows.ps1` [29-38](), [100-136](), [156-160]()

---

# Page: macOS & Linux Installation

# macOS & Linux Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/macos/AgentDockApp/Sources/AppDelegate.swift](desktop/macos/AgentDockApp/Sources/AppDelegate.swift)
- [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift](desktop/macos/AgentDockApp/Sources/SetupWindowController.swift)
- [packaging/macos/build-app.sh](packaging/macos/build-app.sh)
- [scripts/install/install-linux-platform.sh](scripts/install/install-linux-platform.sh)
- [scripts/install/install-macos-platform.sh](scripts/install/install-macos-platform.sh)
- [scripts/install/manage-windows.ps1](scripts/install/manage-windows.ps1)
- [scripts/test/test-install-macos.sh](scripts/test/test-install-macos.sh)
- [scripts/test/testdata/fake-cloudflared/main.go](scripts/test/testdata/fake-cloudflared/main.go)

</details>



This page details the build, packaging, and installation infrastructure for AgentDock on non-Windows platforms. It covers the creation of macOS universal app bundles, Linux binary distributions, and the unified shell-based installation scripts that manage service lifecycles and environment configurations.

## macOS App Bundle Build Process

The macOS application is built as a self-contained `.app` bundle using `packaging/macos/build-app.sh`. This script automates the compilation of Swift sources, resource management, and the inclusion of core service binaries.

### Universal Binary Creation
AgentDock supports both `arm64` (Apple Silicon) and `x86_64` (Intel) architectures. The build process uses `lipo` to create universal binaries for the main application and its helpers [packaging/macos/build-app.sh:111-123]().

1.  **Swift Compilation**: The script uses `xcrun swiftc` to compile the `AgentDockApp` and `AgentDockLoginHelper` for each target architecture [packaging/macos/build-app.sh:80-100]().
2.  **Lipo Stitching**: If multiple architectures are specified in `AGENTDOCK_MACOS_ARCHES`, `lipo -create` combines them into a single Mach-O universal file [packaging/macos/build-app.sh:114-121]().
3.  **Icon Generation**: A high-resolution PNG is converted into a multi-resolution `.icns` file using `sips` and `iconutil` [packaging/macos/build-app.sh:125-146]().

### Bundle Payload Integration
Unlike standard macOS apps, AgentDock bundles its Go-based core service and dependencies directly within the `Contents/Resources` and `Contents/Helpers` directories [packaging/macos/build-app.sh:148-152]().

| Component | Bundle Location | Description |
| :--- | :--- | :--- |
| `agentdock` | `Contents/MacOS/agentdock` | The Go runtime service. |
| `cloudflared` | `Contents/Helpers/cloudflared` | Cloudflare Tunnel binary for public access. |
| `core-skills` | `Contents/Resources/core-skills` | Pre-packaged MCP skills (authoring, installation). |
| `AgentDockLoginHelper` | `Contents/Helpers/AgentDockLoginHelper` | Background process for menu bar persistence. |

**Sources:** [packaging/macos/build-app.sh:65-123](), [packaging/macos/build-app.sh:148-190]()

---

## Linux & macOS Unified Installation

AgentDock provides a unified entry point for shell-based installation via `install.sh` (which dispatches to platform-specific scripts).

### macOS Platform Script (`install-macos-platform.sh`)
This script manages the installation of AgentDock as a user-level `launchd` service.

*   **Environment Management**: It creates and maintains `~/Library/Application Support/AgentDock/agentdock.env` to store configuration like `AGENTDOCK_HOST`, `AGENTDOCK_PORT`, and `AGENTDOCK_AUTH_TOKEN` [scripts/install/install-macos-platform.sh:41-43]().
*   **Service Registration**: It generates `.plist` files for `com.uvwt.agentdock` and `com.uvwt.agentdock.cloudflared` in `~/Library/LaunchAgents` [scripts/install/install-macos-platform.sh:44-48]().
*   **Atomic Updates**: During installation, existing binaries are backed up to `~/.agentdock/backups/bin` before being replaced [scripts/install/install-macos-platform.sh:61-64]().

### Linux Platform Script (`install-linux-platform.sh`)
The Linux installer is designed for server environments and supports multiple init systems.

*   **Service Managers**: It automatically detects `systemd` or `openrc` [scripts/install/install-linux-platform.sh:185-201]().
*   **User Isolation**: The script encourages running the service under a dedicated `agentdock` user [scripts/install/install-linux-platform.sh:11-12]().
*   **Non-Interactive Mode**: Supports `AGENTDOCK_NONINTERACTIVE=true` for automated CI/CD or container deployments [scripts/install/install-linux-platform.sh:44-54]().

### Installation Data Flow
The following diagram illustrates how the installation script transforms environment variables and user input into a persistent service state.

**Installer Data Flow (Shell Space to System Space)**
```mermaid
graph TD
    ENV["Environment Variables (AGENTDOCK_*)"] --> Script["install-platform.sh"]
    CLI["CLI Flags (--tunnel, --port)"] --> Script
    
    subgraph "Persistence Layer"
        Script --> ENV_FILE["agentdock.env (Key-Value Store)"]
        Script --> BIN["Binary Target (/usr/local/bin)"]
        Script --> SKILLS["Skill Store (~/.agentdock/skill-store)"]
    end
    
    subgraph "Process Manager"
        Script --> PLIST["macOS: LaunchAgent (.plist)"]
        Script --> SYSTEMD["Linux: systemd (.service)"]
    end
```
**Sources:** [scripts/install/install-macos-platform.sh:73-125](), [scripts/install/install-linux-platform.sh:56-81]()

---

## macOS Desktop Management

The macOS desktop application (`AgentDockApp`) acts as a wrapper around the core service, providing a GUI for configuration and service control.

### Service Controller Lifecycle
The `ServiceController` (Swift) interacts with the underlying Go service via the `desktopruntime` package.

*   **Setup UI**: `SetupWindowController` provides a tabbed interface for managing local MCP settings, Tunnel modes (None, Quick, Named), and Nexus connectivity [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift:37-52]().
*   **Background Handoff**: `AppDelegate` manages the application lifecycle, including restoring background services after an update via `restoreBackgroundServicesAfterUpdate` [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:56-80]().
*   **Login Integration**: `MenuLoginAgentController` ensures the menu bar app starts automatically upon user login [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:136-146]().

**Sources:** [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift:11-54](), [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:5-50]()

---

## Windows Management Utilities

While primarily a macOS/Linux page, the codebase includes `manage-windows.ps1`, a PowerShell utility used for post-install management on Windows systems that mirrors the logic found in the Unix scripts.

### Key Functions in `manage-windows.ps1`
*   **`Resolve-RuntimeManagedPath`**: Handles path relocation when the `runtime.json` manifest is moved [scripts/install/manage-windows.ps1:126-168]().
*   **`Write-ProtectedText`**: Uses Windows DPAPI (`System.Security.Cryptography.ProtectedData`) to securely store sensitive tokens at rest [scripts/install/manage-windows.ps1:220-233]().
*   **`Action` Dispatcher**: A central switch for `start`, `stop`, `restart`, and `set-mode` (tunnel configuration) [scripts/install/manage-windows.ps1:1-30]().

**Sources:** [scripts/install/manage-windows.ps1:1-30](), [scripts/install/manage-windows.ps1:220-233]()

---

## Build and Installation Logic Mapping

This diagram maps the natural language requirements of "Installation" to the specific code entities responsible for executing them.

**Installation Entity Mapping**
```mermaid
graph LR
    subgraph "macOS Build"
        B1["build-app.sh"] -- "invokes" --> B2["lipo"]
        B1 -- "packages" --> B3["core-skills bundle"]
    end

    subgraph "Service Management"
        S1["install-macos-platform.sh"] -- "configures" --> S2["com.uvwt.agentdock.plist"]
        S3["install-linux-platform.sh"] -- "configures" --> S4["systemd / openrc"]
    end

    subgraph "Credential Security"
        C1["manage-windows.ps1"] -- "calls" --> C2["ProtectedData.Protect (DPAPI)"]
        S1 -- "chmod 600" --> C3["agentdock.env"]
    end
```

**Sources:** [packaging/macos/build-app.sh:1-50](), [scripts/install/install-macos-platform.sh:39-60](), [scripts/install/manage-windows.ps1:220-240]()

---

# Page: Self-Update System

# Self-Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agentdock/main_test.go](cmd/agentdock/main_test.go)
- [desktop/macos/AgentDockApp/Sources/DesktopUpdateHandoff.swift](desktop/macos/AgentDockApp/Sources/DesktopUpdateHandoff.swift)
- [desktop/macos/AgentDockApp/Sources/MenuLoginAgentController.swift](desktop/macos/AgentDockApp/Sources/MenuLoginAgentController.swift)
- [desktop/macos/AgentDockLoginHelper/main.swift](desktop/macos/AgentDockLoginHelper/main.swift)
- [internal/desktopruntime/service_process_windows.go](internal/desktopruntime/service_process_windows.go)
- [internal/selfupdate/apply_unix.go](internal/selfupdate/apply_unix.go)
- [internal/selfupdate/apply_windows.go](internal/selfupdate/apply_windows.go)
- [internal/selfupdate/desktop_apply_darwin.go](internal/selfupdate/desktop_apply_darwin.go)
- [internal/selfupdate/desktop_apply_windows.go](internal/selfupdate/desktop_apply_windows.go)
- [internal/selfupdate/desktop_apply_windows_test.go](internal/selfupdate/desktop_apply_windows_test.go)
- [internal/selfupdate/desktop_update_darwin.go](internal/selfupdate/desktop_update_darwin.go)
- [internal/selfupdate/desktop_update_darwin_test.go](internal/selfupdate/desktop_update_darwin_test.go)
- [internal/selfupdate/desktop_update_other.go](internal/selfupdate/desktop_update_other.go)
- [internal/selfupdate/desktop_update_windows.go](internal/selfupdate/desktop_update_windows.go)
- [internal/selfupdate/desktop_update_windows_test.go](internal/selfupdate/desktop_update_windows_test.go)
- [internal/selfupdate/health.go](internal/selfupdate/health.go)
- [internal/selfupdate/health_test.go](internal/selfupdate/health_test.go)
- [internal/selfupdate/repair_desktop_other.go](internal/selfupdate/repair_desktop_other.go)
- [internal/selfupdate/repair_desktop_windows.go](internal/selfupdate/repair_desktop_windows.go)
- [internal/selfupdate/repair_desktop_windows_test.go](internal/selfupdate/repair_desktop_windows_test.go)
- [internal/selfupdate/service.go](internal/selfupdate/service.go)
- [internal/selfupdate/service_darwin.go](internal/selfupdate/service_darwin.go)
- [internal/selfupdate/service_darwin_test.go](internal/selfupdate/service_darwin_test.go)
- [internal/selfupdate/service_linux.go](internal/selfupdate/service_linux.go)
- [internal/selfupdate/service_other.go](internal/selfupdate/service_other.go)
- [internal/selfupdate/update.go](internal/selfupdate/update.go)
- [internal/selfupdate/update_test.go](internal/selfupdate/update_test.go)
- [scripts/test/test-macos-app.sh](scripts/test/test-macos-app.sh)

</details>



The Self-Update System is responsible for discovering, downloading, and applying updates to the AgentDock core binary and its platform-specific desktop applications. It implements a transactional update logic to ensure system integrity, particularly on macOS and Windows where service management and code signing are involved.

## Update Orchestration

The update process is driven by the `Run` function in `internal/selfupdate/update.go`, which follows a multi-stage inspection and execution pipeline.

### Update Inspection Flow
The system first calls `inspectUpdate` to compare the local version against the latest GitHub release.

1.  **Version Comparison**: Fetches the latest release from the GitHub API [internal/selfupdate/update.go:29-45]().
2.  **Asset Matching**: Identifies the correct binary archive (e.g., `.zip` for Windows, `.tar.gz` for Linux/macOS) based on `runtime.GOOS` and `runtime.GOARCH` [internal/selfupdate/update.go:128-143]().
3.  **Desktop Detection**: Checks if a desktop application (AgentDock.app or AgentDock Control Panel) is installed to include it in the update scope [internal/selfupdate/update.go:127]().
4.  **Repair Mode**: If the core binary is up-to-date but the desktop component is missing or older, the system triggers a `DesktopUpdateAvailable` flag to "repair" the installation [internal/selfupdate/update_test.go:94-126]().

### Code Entity Mapping: Orchestrator
The following diagram maps the high-level update logic to the internal Go structures and functions.

Title: Update Orchestration Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Update Trigger"]
        B["GitHub API"]
        C["Local Filesystem"]
    end

    subgraph "Code Entity Space"
        direction TB
        Run["Run(ctx, output)"]
        Inspect["inspectUpdate(ctx, opts)"]
        Opts["options struct"]
        Apply["applyPlatformUpdate(ctx, req)"]
        
        Run --> Opts
        Opts --> Inspect
        Inspect -- "Fetch" --> B
        Inspect -- "Detect" --> C
        Run -- "Exec" --> Apply
    end

    A --> Run
```
Sources: [internal/selfupdate/update.go:99-166](), [internal/selfupdate/update.go:66-80]()

## Unix Transactional Pipeline (macOS/Linux)

On Unix-like systems, the update is managed via a transactional interface defined in `internal/selfupdate/apply_unix.go`. This ensures that if any part of the update (Core, Skills, or Desktop) fails, the system can roll back to the previous state.

### Transaction Phases
The `applyPlatformUpdate` function orchestrates these steps:

1.  **Install**: Copies new binaries to a temporary location, terminates running processes, and renames the new binary to the target path [internal/selfupdate/apply_unix.go:84-135]().
2.  **Restore**: If a failure occurs after `Install`, this phase renames the backup binaries back to their original paths and cleans up temporary files [internal/selfupdate/apply_unix.go:138-171]().
3.  **Finish**: Restarts the services. On macOS, this involves a specific "handoff" protocol for the desktop app [internal/selfupdate/desktop_apply_darwin.go:173-198]().
4.  **Commit**: Once health checks pass, the backup files are permanently deleted [internal/selfupdate/desktop_apply_darwin.go:200-212]().

Sources: [internal/selfupdate/apply_unix.go:1-50](), [internal/selfupdate/desktop_apply_darwin.go:84-212]()

## macOS Desktop Update & Handoff

macOS updates are complex due to `SMAppService` management and Gatekeeper requirements. The system uses a handoff protocol to ensure the new `.app` bundle is correctly registered by `LaunchServices`.

### Validation and Security
Before applying a macOS update, the system performs rigorous checks:
*   **Code Signing**: Executes `/usr/bin/codesign --verify --deep` to ensure the staged `.app` is valid [internal/selfupdate/desktop_update_darwin.go:192-196]().
*   **Structure Validation**: Checks for required components like `AgentDockLoginHelper` and the `com.uvwt.agentdock.menu-login.plist` [internal/selfupdate/desktop_update_darwin.go:203-210]().

### The Handoff Protocol
When the updater replaces the `.app` bundle, it cannot simply restart the process. It must use `/usr/bin/open` to let the system re-index the bundle [internal/selfupdate/desktop_apply_darwin.go:188-192]().

1.  **Write Result**: The updater writes `update-result.json` to `~/Library/Application Support/AgentDock/` [internal/selfupdate/desktop_apply_darwin.go:182-184]().
2.  **Launch**: The updater calls `open -g AgentDock.app --args --background` [internal/selfupdate/desktop_apply_darwin.go:188]().
3.  **Handoff Signal**: The new App instance reads the result, initializes, and writes `update-handoff.json` [internal/selfupdate/desktop_apply_darwin.go:29-32]().
4.  **Wait**: The updater waits for this file to appear before considering the transaction successful [internal/selfupdate/desktop_apply_darwin.go:197]().

Title: macOS Handoff Sequence
```mermaid
sequenceDiagram
    participant U as update.go (Updater)
    participant S as System (LaunchServices)
    participant A as AgentDock.app (New Version)
    
    U->>U: Install() - Atomic Rename
    U->>U: write update-result.json
    U->>S: /usr/bin/open AgentDock.app
    S->>A: Launch Process
    A->>A: Read update-result.json
    A->>U: write update-handoff.json
    U->>U: Commit() - Delete Backups
```
Sources: [internal/selfupdate/desktop_apply_darwin.go:173-198](), [internal/selfupdate/desktop_update_darwin_test.go:159-201]()

## Windows Update Pipeline

On Windows, binaries cannot be replaced while running. The system uses a "helper" pattern where the current binary copies itself to a temporary location to act as the finalizer.

### Update Finalization
1.  **Plan Generation**: The main process creates a `windowsUpdatePlan` containing paths and the `RestartMode` (Service, Task, or Native) [internal/selfupdate/apply_windows.go:26-40]().
2.  **Helper Execution**: The main process launches a copy of itself with the `__update-finalize` flag and then exits [internal/selfupdate/apply_windows.go:121-129]().
3.  **Process Wait**: The helper waits for the parent PID to exit [internal/selfupdate/apply_windows.go:163-165]().
4.  **Service Management**: The helper stops the `agentdock` service or scheduled task, replaces the files, and restarts them [internal/selfupdate/apply_windows.go:182-205]().

Sources: [internal/selfupdate/apply_windows.go:42-132](), [internal/selfupdate/apply_windows.go:162-210]()

## Health Checks

Post-update, the system verifies the new version is functional via the `/healthz` endpoint.

| Function | Purpose | Logic |
| :--- | :--- | :--- |
| `findHealthyURL` | Locates the active service port | Probes `AGENTDOCK_PORT` or default `8765` [internal/selfupdate/health.go:41-50]() |
| `waitForVersion` | Confirms the new version is up | Requires **two consecutive** successful responses matching the target version [internal/selfupdate/health.go:52-90]() |
| `readHealth` | Low-level HTTP probe | Decodes `healthResponse` JSON [internal/selfupdate/health.go:92-110]() |

Sources: [internal/selfupdate/health.go:1-110](), [internal/selfupdate/health_test.go:13-31]()

## Repair Flows

The system includes "Repair" logic to handle partial installations or corrupted desktop components.

*   **macOS Repair**: Triggered if `detectDesktopUpdateTarget` finds a valid path but `validateMacOSDesktopRuntime` fails. It re-downloads the ZIP and performs a fresh extraction [internal/selfupdate/update.go:167-169]().
*   **Windows Repair**: Managed via `handleWindowsDesktopRepairCommand`. It can fix broken tray shortcuts or missing binaries by re-applying the desktop portion of the release archive [internal/selfupdate/apply_windows.go:134-137]().

Sources: [internal/selfupdate/update.go:127-143](), [internal/selfupdate/desktop_update_darwin.go:20-38](), [internal/selfupdate/apply_windows.go:134-160]()

---

# Page: Desktop Runtime & Tunnel Management

# Desktop Runtime & Tunnel Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [desktop/windows/control-panel/Services/AcpAdapterResolver.cs](desktop/windows/control-panel/Services/AcpAdapterResolver.cs)
- [internal/desktopcontrol/control.go](internal/desktopcontrol/control.go)
- [internal/desktopcontrol/control_test.go](internal/desktopcontrol/control_test.go)
- [internal/desktopcontrol/control_unix.go](internal/desktopcontrol/control_unix.go)
- [internal/desktopcontrol/control_windows.go](internal/desktopcontrol/control_windows.go)
- [internal/desktopcontrol/json_test.go](internal/desktopcontrol/json_test.go)
- [internal/desktopruntime/acp_adapter_windows.go](internal/desktopruntime/acp_adapter_windows.go)
- [internal/desktopruntime/acp_adapter_windows_test.go](internal/desktopruntime/acp_adapter_windows_test.go)
- [internal/desktopruntime/config_command.go](internal/desktopruntime/config_command.go)
- [internal/desktopruntime/config_command_test.go](internal/desktopruntime/config_command_test.go)
- [internal/desktopruntime/config_windows.go](internal/desktopruntime/config_windows.go)
- [internal/desktopruntime/control.go](internal/desktopruntime/control.go)
- [internal/desktopruntime/manifest.go](internal/desktopruntime/manifest.go)
- [internal/desktopruntime/manifest_test.go](internal/desktopruntime/manifest_test.go)
- [internal/desktopruntime/quick_tunnel_log.go](internal/desktopruntime/quick_tunnel_log.go)
- [internal/desktopruntime/quick_tunnel_log_test.go](internal/desktopruntime/quick_tunnel_log_test.go)
- [internal/desktopruntime/service_command.go](internal/desktopruntime/service_command.go)
- [internal/desktopruntime/service_command_test.go](internal/desktopruntime/service_command_test.go)
- [internal/desktopruntime/service_environment_windows.go](internal/desktopruntime/service_environment_windows.go)
- [internal/desktopruntime/service_startup_windows.go](internal/desktopruntime/service_startup_windows.go)
- [internal/desktopruntime/service_startup_windows_test.go](internal/desktopruntime/service_startup_windows_test.go)
- [internal/desktopruntime/tunnel_state_windows.go](internal/desktopruntime/tunnel_state_windows.go)
- [internal/desktopruntime/tunnel_state_windows_test.go](internal/desktopruntime/tunnel_state_windows_test.go)
- [internal/desktopruntime/tunnel_unix.go](internal/desktopruntime/tunnel_unix.go)
- [internal/desktopruntime/tunnel_windows.go](internal/desktopruntime/tunnel_windows.go)
- [scripts/install/uninstall-windows.ps1](scripts/install/uninstall-windows.ps1)

</details>



The `desktopruntime` package serves as the bridge between platform-specific GUI applications (macOS Swift app, Windows WPF Control Panel) and the core AgentDock service. It manages the lifecycle of the background service, handles Cloudflare tunnel orchestration for public access, and maintains the `runtime.json` manifest which synchronizes state between the GUI and the CLI.

## Service Lifecycle Management

AgentDock provides a unified interface for managing the core service across platforms through the `service` sub-command. This command abstracts away platform-specific service managers like `SMAppService` on macOS and Scheduled Tasks on Windows.

### Service Commands and Data Flow
The `RunServiceCommand` function in [internal/desktopruntime/service_command.go:29-90]() dispatches lifecycle actions.

| Command | Implementation | Description |
| :--- | :--- | :--- |
| `status` | `platformServiceStatus` | Returns a `ServiceStatus` JSON containing `Running`, `Healthy`, and `NexusConnected` states. |
| `start` | `platformServiceAction` | Triggers the platform-specific service start (e.g., `Start-ScheduledTask` on Windows). |
| `stop` | `platformServiceAction` | Stops the background service. |
| `restart` | `platformServiceAction` | Performs a stop followed by a start, often used after configuration changes. |
| `autostart` | `platformSetAutostart` | Configures the service to launch at system login. |

**Sources:** [internal/desktopruntime/service_command.go:35-89](), [internal/desktopruntime/control.go:35-41]()

### Windows Service Implementation
On Windows, the service is managed via Scheduled Tasks to handle privilege escalation requirements.
*   **Environment Preparation:** `platformPrepareCoreEnvironment` loads settings from `control-panel-settings.json` and populates `AGENTDOCK_*` environment variables [internal/desktopruntime/service_environment_windows.go:59-154]().
*   **Credential Protection:** Sensitive tokens (Bearer tokens, OAuth secrets) are stored using Windows DPAPI via `readProtectedText` [internal/desktopruntime/service_environment_windows.go:80-83]().
*   **Startup Validation:** The system parses Scheduled Task XML to verify if the service is enabled [internal/desktopruntime/service_startup_windows_test.go:10-23]().

## Tunnel Management & Cloudflare Integration

AgentDock supports two primary modes for exposing the local MCP server to the internet: **Quick Tunnels** (ephemeral URLs) and **Named Tunnels** (fixed domains).

### Tunnel Lifecycle State Machine

```mermaid
graph TD
    "Init[None Mode]" -- "platformConfigureTunnel(quick)" --> "QuickStart[Start cloudflared --url]"
    "QuickStart" -- "findQuickTunnelURL" --> "QuickReady[Update manifest + quick-tunnel-url.txt]"
    "Init[None Mode]" -- "platformConfigureTunnel(named)" --> "NamedStart[Load TUNNEL_TOKEN]"
    "NamedStart" -- "waitCloudflaredRunning" --> "NamedReady[Update manifest + server-url.txt]"
    "QuickReady" -- "regenerate" --> "QuickStart"
    "NamedReady" -- "stop" --> "Init[None Mode]"
    
    subgraph "Code Entities"
    "platformConfigureTunnel"
    "findQuickTunnelURL"
    "runQuickTunnel"
    "regenerateQuickTunnel"
    end
```
**Sources:** [internal/desktopruntime/tunnel_windows.go:55-81](), [internal/desktopruntime/tunnel_unix.go:94-145]()

### Quick Tunnels
Quick tunnels use an ephemeral `trycloudflare.com` URL. 
1.  **Launch:** The system executes `cloudflared tunnel --url http://127.0.0.1:[port]` [internal/desktopruntime/tunnel_windows.go:156-157]().
2.  **Detection:** The runtime pipes `stdout/stderr` and scans for the assigned URL using `findQuickTunnelURL` [internal/desktopruntime/tunnel_windows.go:220-230]().
3.  **Finalization:** Once the URL is found, it is written to `quick-tunnel-url.txt` and the core service is restarted to update its OAuth Origins [internal/desktopruntime/tunnel_windows.go:200-217]().

### Named Tunnels
Named tunnels require a pre-configured Cloudflare Tunnel Token.
*   The token is read from `cloudflare-tunnel-token` (protected by DPAPI on Windows) [internal/desktopruntime/tunnel_windows.go:159-162]().
*   The runtime sets the `TUNNEL_TOKEN` environment variable before launching the `cloudflared` process [internal/desktopruntime/tunnel_unix.go:210-214]().

## Runtime Configuration Management

The `runtime.json` manifest and `control-panel-settings.json` act as the source of truth for the desktop environment.

### Configuration Update Flow
When a user updates settings via the GUI, the `RunConfigCommand` is invoked:

1.  **Validation:** `validateConfigUpdate` checks port ranges, log levels, and CDP URL formats [internal/desktopruntime/config_command.go:75-115]().
2.  **Snapshot:** On Windows, `snapshotFile` creates backups of current configs to allow for atomic rollbacks [internal/desktopruntime/config_windows.go:24-40]().
3.  **ACP Adaptation:** The `resolveDesktopACPAdapter` function maps selected Coding Agents (Codex, Claude, Grok) to specific executable paths and arguments [internal/desktopruntime/config_windows.go:70-82]().
4.  **Atomic Write:** Settings are persisted to `control-panel-settings.json` using `atomicfile.Write` [internal/desktopruntime/config_windows.go:129-136]().
5.  **Service Restart:** The runtime triggers a restart of both the core service and the tunnel to apply changes [internal/desktopruntime/config_windows.go:156-163]().

### Data Entities Association

```mermaid
classDiagram
    class ConfigUpdateRequest {
        +String RuntimeRoot
        +int Port
        +String LogLevel
        +bool BrowserEnabled
        +String ACPAgent
    }
    class ServiceStatus {
        +bool Running
        +bool Healthy
        +bool StartupEnabled
        +bool NexusConnected
    }
    class controlPanelSettings {
        +int Port
        +String LogLevel
        +bool BrowserEnabled
        +String ACPCommand
    }
    
    ConfigUpdateRequest --|> controlPanelSettings : "platformUpdateConfig"
    controlPanelSettings --|> ServiceStatus : "platformServiceStatus"
```
**Sources:** [internal/desktopruntime/config_command.go:16-26](), [internal/desktopruntime/service_command.go:17-22](), [internal/desktopruntime/service_environment_windows.go:46-57]()

## Local IPC: DesktopControl

The `desktopcontrol` package provides a JSON-RPC over Unix Domain Sockets (or Named Pipes on Windows) for communication between the GUI and the background service.

*   **Dispatching:** `DispatchControlRequest` handles incoming IPC calls such as `ping`, `service.status`, and `tunnel.status` [internal/desktopruntime/control.go:22-47]().
*   **Transport:** The `Call` function facilitates the request-response cycle, ensuring that the GUI can query the service status even if the main HTTP API is not yet healthy [internal/desktopcontrol/control.go:41-44]().

**Sources:** [internal/desktopruntime/control.go:32-46](), [internal/desktopcontrol/control_test.go:26-40]()

---

# Page: Infrastructure & Filesystem Utilities

# Infrastructure & Filesystem Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/buildinfo/buildinfo.go](internal/buildinfo/buildinfo.go)
- [internal/envstore/parser.go](internal/envstore/parser.go)
- [internal/envstore/permissions.go](internal/envstore/permissions.go)
- [internal/envstore/store.go](internal/envstore/store.go)
- [internal/envstore/store_test.go](internal/envstore/store_test.go)
- [internal/envstore/validation.go](internal/envstore/validation.go)
- [internal/tool/browser/browser_integration_test.go](internal/tool/browser/browser_integration_test.go)
- [internal/tool/browser/service.go](internal/tool/browser/service.go)
- [internal/tool/browser/snapshot.go](internal/tool/browser/snapshot.go)
- [internal/tool/file/ignore.go](internal/tool/file/ignore.go)
- [internal/tool/file/ignore_test.go](internal/tool/file/ignore_test.go)
- [internal/workspace/workspace.go](internal/workspace/workspace.go)
- [internal/workspace/workspace_test.go](internal/workspace/workspace_test.go)
- [internal/workspace/workspace_windows_test.go](internal/workspace/workspace_windows_test.go)

</details>



This page details the internal utility packages that provide foundational services for AgentDock, focusing on crash-safe filesystem operations, security enforcement, environment isolation, and workspace management.

## Filesystem & Path Security

AgentDock implements several layers of protection and utility for filesystem access to ensure that tool execution remains bounded and resilient to system failures.

### Workspace Management
The `workspace` package manages path resolution and the Current Working Directory (CWD) for the agent's session. It handles the mapping between "Display Paths" (relative to the workspace root) and "Absolute Paths" on the host filesystem.

- **Root Enforcement**: The `Workspace` rejects using the filesystem root as a default directory [internal/workspace/workspace.go:44-46]().
- **Symlink Evaluation**: All resolutions via `ResolveExisting` or `ResolveForWrite` perform `filepath.EvalSymlinks` to ensure the runtime is operating on real paths [internal/workspace/workspace.go:122-126, 139-142]().
- **Home Expansion**: Supports `~` and `~/` expansion based on the operating system's user home directory [internal/workspace/workspace.go:101-112]().

### Secure Path Enforcement
The `securepath` package (referenced by `envstore`) ensures that sensitive directories and files (like environment variables or credentials) are created with restricted permissions.
- **Private Access**: `EnsurePrivate` is used to enforce `0o700` for directories and `0o600` for files on Unix-like systems [internal/envstore/permissions.go:11-21]().

### Atomic & Locked Operations
To prevent data corruption during crashes or concurrent access:
- **`atomicfile`**: Used for writing environment files. It writes to a temporary file and performs a rename to ensure the target file is never in a partially written state [internal/envstore/store.go:210-212]().
- **`filelock`**: Provides inter-process locking using a `.store.lock` file to synchronize access to shared resources like the `envstore` [internal/envstore/store.go:53-66]().

**Sources:** [internal/workspace/workspace.go:1-204](), [internal/envstore/store.go:53-66](), [internal/envstore/permissions.go:1-28]()

---

## Environment Store (`envstore`)

The `envstore` package provides per-skill and per-MCP-server environment variable isolation. It persists these variables in `.env` files within the AgentDock home directory.

### Scope and Isolation
Variables are scoped by `ScopeKind`:
- **`ScopeSkill`**: Environment variables specific to an AgentDock Skill.
- **`ScopeMCP`**: Variables for external MCP servers.

### Data Flow: Environment Persistence
The following diagram illustrates how environment variables are validated, locked, and written to disk.

```mermaid
graph TD
    subgraph "Public API"
        Set["Store.Set(Scope, Key, Value)"]
        Load["Store.Load(Scope)"]
    end

    subgraph "Concurrency Control"
        AL["acquireStoreLock()"]
        FL[".store.lock (filelock)"]
        MU["sync.Mutex"]
    end

    subgraph "Validation & Security"
        VK["ValidateKey(key)"]
        VS["validateScope(scope)"]
        SP["securepath.EnsurePrivate"]
    end

    subgraph "Storage Layer"
        AF["atomicfile.Write"]
        ENV[".env file"]
    end

    Set --> VS
    Set --> VK
    Set --> AL
    AL --> MU
    AL --> FL
    Set --> AF
    AF --> SP
    SP --> ENV
    Load --> AL
    Load --> ENV
```
**Sources:** [internal/envstore/store.go:18-40](), [internal/envstore/store.go:77-97](), [internal/envstore/permissions.go:11-21]()

### Implementation Details
- **Size Limits**: To prevent resource exhaustion, environment files are limited to 1MB (`maxEnvironmentFileBytes`) [internal/envstore/store.go:24]().
- **Shell Compatibility**: The parser supports standard shell syntax, including `export` prefixes, single/double quotes, and comments [internal/envstore/store_test.go:119-135]().
- **Permission Enforcement**: Files are strictly `0o600` and directories `0o700` [internal/envstore/store.go:210-214]().

---

## Ignore Logic & Pattern Matching

AgentDock implements a custom `.gitignore` parser to honor project-level exclusions during file searches and directory listings.

- **Hierarchy Support**: The `ignoreMatcher` traverses the directory tree to find and apply nested `.gitignore` files [internal/tool/file/ignore.go:43-49]().
- **Git Compatibility**: It specifically handles `!negation` rules, `dir/` only patterns, and `rooted` patterns (starting with `/`) [internal/tool/file/ignore.go:103-138]().
- **Special Paths**: It automatically resolves `.git/info/exclude` and handles Git worktrees by reading the `commondir` pointer [internal/tool/file/ignore.go:192-226]().

**Sources:** [internal/tool/file/ignore.go:1-226](), [internal/tool/file/ignore_test.go:12-50]()

---

## Build Information

The `buildinfo` package captures metadata at compile time to assist in debugging and version reporting.

| Field | Description | Source |
| :--- | :--- | :--- |
| `Version` | Semantic version string (e.g., `0.8.1`) | [internal/buildinfo/buildinfo.go:9]() |
| `Commit` | 12-character VCS revision (git hash) | [internal/buildinfo/buildinfo.go:47-52]() |
| `BuildDate` | Timestamp of the build | [internal/buildinfo/buildinfo.go:53-55]() |
| `GoVersion` | The version of the Go compiler used | [internal/buildinfo/buildinfo.go:29]() |
| `Platform` | Target OS and Architecture (e.g., `darwin/arm64`) | [internal/buildinfo/buildinfo.go:30]() |

The `Current()` function populates this data using `runtime/debug.ReadBuildInfo()` if the values weren't injected via linker flags [internal/buildinfo/buildinfo.go:24-57]().

**Sources:** [internal/buildinfo/buildinfo.go:1-57]()

---

## Browser Utilities

While browser automation is covered in the Tools section, the infrastructure provides core primitives for session and snapshot management.

### Session Lifecycle
The `browser.Service` manages a map of active browser sessions, each associated with a specific `chromedp` context.

```mermaid
graph LR
    subgraph "browser.Service"
        SessMap["sessions map[string]*session"]
        ProfMap["profiles map[string]string"]
    end

    subgraph "browser.session"
        BCtx["browserCtx (context.Context)"]
        ACtx["allocatorCtx (context.Context)"]
        Targets["ownedTargets map[target.ID]struct{}"]
    end

    subgraph "External Process"
        CDP["Chrome/Edge Process"]
    end

    SessMap --> BCtx
    BCtx -- "CDP Protocol" --> CDP
    ProfMap -- "UserDataDir" --> CDP
```

### Snapshotting Logic
The `snapshot` method captures the current state of a page, including:
1. **DOM Snapshot**: A custom JavaScript expression (`domSnapshotExpression`) extracts visible text, focused elements, and interactive elements (buttons, links, inputs) [internal/tool/browser/snapshot.go:159-195]().
2. **Layout Metrics**: Captures viewport and full-page dimensions [internal/tool/browser/snapshot.go:89-101]().
3. **Visuals**: Captures a PNG screenshot, optionally covering the full page height [internal/tool/browser/snapshot.go:102-108]().
4. **Diagnostics**: Aggregates console errors, network failures, and unhandled exceptions [internal/tool/browser/snapshot.go:34-39]().

**Sources:** [internal/tool/browser/service.go:25-45](), [internal/tool/browser/snapshot.go:13-52](), [internal/tool/browser/snapshot.go:159-195]()

---

# Page: Testing & Scripts

# Testing & Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [desktop/macos/AgentDockApp/Sources/DesktopUpdateHandoff.swift](desktop/macos/AgentDockApp/Sources/DesktopUpdateHandoff.swift)
- [desktop/macos/AgentDockApp/Sources/MenuLoginAgentController.swift](desktop/macos/AgentDockApp/Sources/MenuLoginAgentController.swift)
- [desktop/macos/AgentDockLoginHelper/main.swift](desktop/macos/AgentDockLoginHelper/main.swift)
- [desktop/windows/control-panel/UpdateProgressWindow.xaml](desktop/windows/control-panel/UpdateProgressWindow.xaml)
- [desktop/windows/control-panel/UpdateProgressWindow.xaml.cs](desktop/windows/control-panel/UpdateProgressWindow.xaml.cs)
- [internal/selfupdate/apply_unix.go](internal/selfupdate/apply_unix.go)
- [internal/selfupdate/desktop_apply_darwin.go](internal/selfupdate/desktop_apply_darwin.go)
- [internal/selfupdate/desktop_update_darwin.go](internal/selfupdate/desktop_update_darwin.go)
- [internal/selfupdate/desktop_update_darwin_test.go](internal/selfupdate/desktop_update_darwin_test.go)
- [internal/tool/command/command_env_other.go](internal/tool/command/command_env_other.go)
- [internal/tool/command/command_env_other_test.go](internal/tool/command/command_env_other_test.go)
- [internal/tool/command/command_env_windows.go](internal/tool/command/command_env_windows.go)
- [internal/tool/command/command_env_windows_test.go](internal/tool/command/command_env_windows_test.go)
- [internal/tool/command/command_invocation.go](internal/tool/command/command_invocation.go)
- [internal/tool/command/command_invocation_test.go](internal/tool/command/command_invocation_test.go)
- [scripts/install/install-linux-platform.sh](scripts/install/install-linux-platform.sh)
- [scripts/install/install-macos-platform.sh](scripts/install/install-macos-platform.sh)
- [scripts/install/manage-windows.ps1](scripts/install/manage-windows.ps1)
- [scripts/test/check-scripts.sh](scripts/test/check-scripts.sh)
- [scripts/test/test-install-macos.sh](scripts/test/test-install-macos.sh)
- [scripts/test/test-macos-app.sh](scripts/test/test-macos-app.sh)
- [scripts/test/testdata/fake-cloudflared/main.go](scripts/test/testdata/fake-cloudflared/main.go)
- [scripts/test/windows_ui_test.go](scripts/test/windows_ui_test.go)

</details>



AgentDock utilizes a multi-layered testing strategy to ensure reliability across Go backend logic, platform-specific desktop integrations (macOS/Windows), and deployment scripts. The infrastructure includes standard Go unit tests, integration tests for browser automation, and specialized validation scripts for CI/CD pipelines.

## CI/CD Infrastructure

The primary validation engine is defined in `.github/workflows/ci.yml`, which executes a matrix of tests across Ubuntu, macOS, and Windows runners [.github/workflows/ci.yml:14-19]().

### CI Pipeline Components
| Job | Platform | Description |
| :--- | :--- | :--- |
| **Go check** | All | Runs `gofmt`, `go test ./...`, `go vet`, and `go build` [.github/workflows/ci.yml:30-61](). |
| **Race Detection** | Linux | Executes tests with the `-race` flag to detect concurrency issues [.github/workflows/ci.yml:52-54](). |
| **Script Validation** | Linux/macOS | Runs `make test-scripts` and `make test-scripts-macos` [.github/workflows/ci.yml:62-69](). |
| **Windows Installer** | Windows | Validates the PowerShell installer engine and DPAPI credential encryption [.github/workflows/ci.yml:70-100](). |
| **Browser Integration** | Linux | Uses `xvfb-run` to test real browser interactions using the `browser_integration` build tag [.github/workflows/ci.yml:103-127](). |
| **Container Check** | Linux | Verifies Docker image builds via `test-docker-images.sh` [.github/workflows/ci.yml:129-137](). |

**Sources:** [.github/workflows/ci.yml:1-137]()

## Go Test Patterns

The Go codebase follows standard testing conventions, often using `t.TempDir()` for filesystem isolation and specialized build tags for platform-specific logic.

### Command Environment Testing
Testing the command execution environment is critical for cross-platform consistency. `internal/tool/command/command_env_windows_test.go` validates that the Windows environment baseline is preserved while preventing sensitive host variable leakage (e.g., `PYTHONPATH`, `NODE_OPTIONS`) [internal/tool/command/command_env_windows_test.go:78-120]().

### WSL Path Mapping
Tests in `internal/tool/command/command_invocation_test.go` ensure that Windows paths are correctly translated to WSL mount points (e.g., `D:\` to `/mnt/d`) and that environment variables are correctly forwarded through `WSLENV` without being exposed in command-line arguments [internal/tool/command/command_invocation_test.go:33-95]().

### macOS Update Handoff
`internal/selfupdate/desktop_update_darwin_test.go` simulates the complex handoff between the background update service and the macOS GUI app. It validates:
- **Signature Verification**: Ensures only signed apps are extracted [internal/selfupdate/desktop_update_darwin_test.go:17-43]().
- **Plist Hardening**: Rejects updates if the `LaunchAgents` plist contains unsafe keys like `KeepAlive` or incorrect program arguments [internal/selfupdate/desktop_update_darwin_test.go:45-94]().
- **Atomic Handoff**: Tests the `update-handoff.json` protocol where the new App version signals successful takeover to the updater [internal/selfupdate/desktop_update_darwin_test.go:159-201]().

**Sources:** [internal/tool/command/command_env_windows_test.go:1-215](), [internal/tool/command/command_invocation_test.go:1-117](), [internal/selfupdate/desktop_update_darwin_test.go:1-228]()

## Windows UI & Integration Tests

Because the Windows Control Panel is built with WPF (.NET), the Go test suite includes "Contract Tests" in `scripts/test/windows_ui_test.go` to ensure the XAML UI remains synchronized with the Go backend's expectations.

### UI Contract Validation
The `TestWindowsControlPanelShowsLiveNexusStatusInsideRuntimeStatus` function scans XAML and C# files to verify that:
1. The UI contains the expected `NexusStatusText` element [scripts/test/windows_ui_test.go:55]().
2. The C# `RuntimeService` correctly calls `service status --runtime-root` [scripts/test/windows_ui_test.go:74]().
3. The JSON property `nexus_connected` is correctly mapped in the `RuntimeModels.cs` [scripts/test/windows_ui_test.go:69]().

**Sources:** [scripts/test/windows_ui_test.go:1-101]()

## Deployment & Utility Scripts

AgentDock relies on a suite of PowerShell and Bash scripts for installation and runtime management.

### Windows Management (`manage-windows.ps1`)
This script serves as the primary interface for the Windows Desktop App to control the core service. It includes logic for:
- **Path Resolution**: `Resolve-RuntimeManagedPath` handles relocating paths if the `AgentDock` home directory changes [scripts/install/manage-windows.ps1:126-168]().
- **Atomic Writes**: `Write-JsonAtomically` ensures configuration files are not corrupted during updates [scripts/install/manage-windows.ps1:198-205]().
- **Credential Protection**: `Write-ProtectedText` uses Windows DPAPI to encrypt sensitive tokens [scripts/install/manage-windows.ps1:220-233]().

### macOS Testing Utilities
- `test-macos-app.sh`: Validates the structure of the built `.app` bundle, ensuring the `AgentDockLoginHelper` and required plists are present in the `Contents` directory.
- `fake-cloudflared`: A Go-based helper tool used in tests to simulate the behavior of the Cloudflare tunnel binary without requiring a real network connection [scripts/test/testdata/fake-cloudflared/main.go]().

### Script Validation (`check-scripts.sh`)
This utility performs static analysis on shell scripts to ensure they follow safety best practices (e.g., `set -e`, proper quoting).

**Sources:** [scripts/install/manage-windows.ps1:1-246](), [desktop/macos/AgentDockApp/Sources/MenuLoginAgentController.swift:114-129]()

## Entity Mapping: Testing Space to Code Space

The following diagram illustrates how testing entities map to specific code implementations across the repository.

### Logic & UI Contract Mapping
```mermaid
graph TD
    subgraph "Testing Logic"
        GCT["Go Check (ci.yml)"]
        WUI["Windows UI Test (windows_ui_test.go)"]
        MUT["macOS Update Test (desktop_update_darwin_test.go)"]
    end

    subgraph "Code Entities"
        CMD["internal/tool/command/Service"]
        XAML["desktop/windows/control-panel/MainWindow.xaml"]
        HDO["internal/selfupdate/macOSDesktopUpdate"]
        LHA["desktop/macos/AgentDockApp/Sources/MenuLoginAgentController.swift"]
    end

    GCT -- "validates" --> CMD
    WUI -- "checks XAML names" --> XAML
    MUT -- "verifies transaction" --> HDO
    MUT -- "validates plists" --> LHA
```
**Sources:** [.github/workflows/ci.yml:13-61](), [scripts/test/windows_ui_test.go:49-101](), [internal/selfupdate/desktop_update_darwin_test.go:96-118](), [desktop/macos/AgentDockApp/Sources/MenuLoginAgentController.swift:4-17]()

### Environment & Path Flow
```mermaid
graph LR
    subgraph "Test Inputs"
        WIN_PATH["D:\Project\synapse"]
        ENV_IN["TOKEN=secret"]
    end

    subgraph "Processing Logic"
        W2W["workspace.WindowsPathToWSL"]
        BWPE["command.buildWSLProcessEnv"]
        RRMP["scripts/install/manage-windows.ps1:Resolve-RuntimeManagedPath"]
    end

    subgraph "System State"
        WSL_PATH["/mnt/d/Project/synapse"]
        WSL_ENV["WSLENV=TOKEN/p"]
        MANAGED["C:\Users\...\AgentDock\bin"]
    end

    WIN_PATH --> W2W --> WSL_PATH
    ENV_IN --> BWPE --> WSL_ENV
    WIN_PATH --> RRMP --> MANAGED
```
**Sources:** [internal/tool/command/command_invocation_test.go:73-95](), [internal/tool/command/command_invocation.go:165-234](), [scripts/install/manage-windows.ps1:126-168]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-installer.yml](.github/workflows/windows-installer.yml)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cmd/agentdock/main.go](cmd/agentdock/main.go)
- [desktop/windows/control-panel/App.xaml.cs](desktop/windows/control-panel/App.xaml.cs)
- [desktop/windows/control-panel/MainWindow.xaml](desktop/windows/control-panel/MainWindow.xaml)
- [desktop/windows/control-panel/MainWindow.xaml.cs](desktop/windows/control-panel/MainWindow.xaml.cs)
- [desktop/windows/control-panel/Models/RuntimeModels.cs](desktop/windows/control-panel/Models/RuntimeModels.cs)
- [desktop/windows/control-panel/Services/RuntimeService.cs](desktop/windows/control-panel/Services/RuntimeService.cs)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/acp/manager_test.go](internal/acp/manager_test.go)
- [internal/acp/process.go](internal/acp/process.go)
- [internal/acp/process_initialize_test.go](internal/acp/process_initialize_test.go)
- [internal/acp/sessions.go](internal/acp/sessions.go)
- [internal/app/evolution.go](internal/app/evolution.go)
- [internal/app/mcp_apps.go](internal/app/mcp_apps.go)
- [internal/app/specs.go](internal/app/specs.go)
- [internal/auth/oauth.go](internal/auth/oauth.go)
- [internal/auth/oauth_test.go](internal/auth/oauth_test.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/config_test.go](internal/config/config_test.go)
- [internal/evolution/client.go](internal/evolution/client.go)
- [internal/evolution/service.go](internal/evolution/service.go)
- [internal/evolution/service_test.go](internal/evolution/service_test.go)
- [internal/evolution/types.go](internal/evolution/types.go)
- [internal/httpx/oauth_flow_test.go](internal/httpx/oauth_flow_test.go)
- [internal/httpx/runtime_api.go](internal/httpx/runtime_api.go)
- [internal/httpx/server.go](internal/httpx/server.go)
- [internal/httpx/server_test.go](internal/httpx/server_test.go)
- [internal/mcp/apps.go](internal/mcp/apps.go)
- [internal/mcp/apps_test.go](internal/mcp/apps_test.go)
- [internal/mcp/registry.go](internal/mcp/registry.go)
- [internal/mcp/registry_test.go](internal/mcp/registry_test.go)
- [internal/mcp/server.go](internal/mcp/server.go)
- [internal/mcp/server_test.go](internal/mcp/server_test.go)
- [internal/nexusbridge/client.go](internal/nexusbridge/client.go)
- [internal/nexusbridge/client_test.go](internal/nexusbridge/client_test.go)
- [internal/process/process_unix.go](internal/process/process_unix.go)
- [internal/publicartifacts/store.go](internal/publicartifacts/store.go)
- [internal/publicartifacts/store_test.go](internal/publicartifacts/store_test.go)
- [internal/taskstate/evolution.go](internal/taskstate/evolution.go)
- [internal/taskstate/store.go](internal/taskstate/store.go)
- [internal/taskstate/store_test.go](internal/taskstate/store_test.go)
- [internal/taskstate/template.go](internal/taskstate/template.go)
- [internal/tool/acp/actions.go](internal/tool/acp/actions.go)
- [internal/tool/command/close.go](internal/tool/command/close.go)
- [internal/tool/command/command.go](internal/tool/command/command.go)
- [internal/tool/command/session/runner.go](internal/tool/command/session/runner.go)
- [internal/tool/command/session/session.go](internal/tool/command/session/session.go)
- [internal/tool/command/session/session_test.go](internal/tool/command/session/session_test.go)
- [internal/tool/command/session/session_windows_test.go](internal/tool/command/session/session_windows_test.go)
- [internal/tool/recall/memory.go](internal/tool/recall/memory.go)
- [internal/tool/recall/recall.go](internal/tool/recall/recall.go)
- [internal/tool/task/service.go](internal/tool/task/service.go)
- [packaging/windows/AgentDock.iss](packaging/windows/AgentDock.iss)
- [packaging/windows/includes/code.iss](packaging/windows/includes/code.iss)
- [scripts/install/install.ps1](scripts/install/install.ps1)
- [scripts/install/launch-windows-process.ps1](scripts/install/launch-windows-process.ps1)
- [scripts/test/test-install-windows.ps1](scripts/test/test-install-windows.ps1)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used within the AgentDock codebase. It serves as a reference for onboarding engineers to understand the mapping between natural language requirements and code entities.

## Core System Concepts

### ACP (Agent Control Protocol)
A protocol allowing AgentDock to host local coding-agent adapters (e.g., for Claude or Codex). It manages agent lifecycles and permission prompts.
*   **Code Pointers:**
    *   `internal/acp/manager.go` (Manager implementation)
    *   `internal/acp/process.go` (JSON-RPC process handling)
    *   `internal/acp/sessions.go` (Session state management)
*   **Relevant Tools:** `acp_session`, `acp_prompt`, `acp_interaction`.

### AgentDock Home (`AgentDockHome`)
The primary directory for internal state, configuration, and session data. Defaults to `~/.agentdock`.
*   **Implementation:** Initialized and normalized in `internal/config/config.go` [internal/config/config.go:153-155]().
*   **Security:** Enforced as a private directory via `securepath.EnsurePrivate` [internal/config/config.go:181-183]().

### MCP (Model Context Protocol)
The primary communication layer used to expose AgentDock tools to AI clients (like ChatGPT or Claude).
*   **Implementation:** Uses the `github.com/modelcontextprotocol/go-sdk/mcp` package [internal/mcp/server.go:15]().
*   **Server Entity:** `mcp.Server` handles tool registration and transport [internal/mcp/server.go:21-26]().

### NexusDock
A remote coordination service that AgentDock can pair with for multi-device synchronization and long-term memory.
*   **Code Pointers:** `internal/nexusbridge/client.go` handles the WebSocket connection.
*   **Availability:** Certain tools (e.g., `recall_search`, `private_note_manage`) are only available when `NexusEndpoint` is configured [internal/app/specs.go:152](), [internal/mcp/registry_test.go:160-176]().

---

## Code Entity Mapping

The following diagrams bridge the gap between high-level concepts and the specific Go structs and functions that implement them.

### Diagram 1: Tool Registration & Execution Flow
This diagram shows how a `ToolSpec` defined in the codebase becomes an executable tool in the MCP server.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Tool Requirement"]
        B["Tool Capability"]
    end

    subgraph "Code Entity Space (internal/app)"
        C["ToolSpec struct"]
        D["ToolHandler func"]
        E["ToolDefinition struct"]
    end

    subgraph "Protocol Space (internal/mcp)"
        F["mcp.Server.registerTool()"]
        G["mcpsdk.Tool"]
    end

    A --> C
    B --> D
    C -- "definition(cfg)" --> E
    D -- "Bound to" --> C
    E -- "Passed to" --> F
    F -- "Wraps into" --> G
```
**Sources:** [internal/app/specs.go:23-53](), [internal/mcp/server.go:117-143]()

### Diagram 2: Configuration Lifecycle
How environment variables are transformed into a validated system state.

```mermaid
graph LR
    subgraph "Environment Space"
        ENV["AGENTDOCK_* Env Vars"]
    end

    subgraph "Logic Space (internal/config)"
        FE["FromEnv()"]
        CONF["Config struct"]
        NORM["Normalize()"]
        VAL["ValidateAuth()"]
    end

    ENV --> FE
    FE --> CONF
    CONF --> NORM
    NORM --> VAL
    VAL -- "Ready" --> Runtime["app.NewRuntime(cfg)"]
```
**Sources:** [internal/config/config.go:62-143](), [internal/config/config.go:145-208]()

---

## Technical Terms & Definitions

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Artifact** | A file generated or published by a tool for public/remote access. | `internal/publicartifacts/store.go` |
| **Bearer Token** | A static string used for HTTP Authorization when OAuth is disabled. | `internal/config/config.go:37` |
| **CDP** | Chrome DevTools Protocol, used for browser automation. | `internal/config/config.go:47` |
| **Contract Hash** | A SHA256 hash of all tool definitions to ensure client/server sync. | `internal/mcp/server.go:80-86` |
| **Destructive Hint**| A safety annotation indicating a tool can modify or delete data. | `internal/app/specs.go:38` |
| **EnvStore** | Per-skill environment variable isolation mechanism. | `internal/app/specs.go:186-187` |
| **MCP App** | A rich UI resource (HTML/JS) served via MCP for interactive widgets. | `internal/mcp/apps.go:14-20` |
| **Recall** | The subsystem responsible for long-term memory and card storage. | `internal/tool/recall/recall.go` |
| **Runtime** | The central hub managing tool dispatch and lifecycle. | `internal/app/runtime.go` (referenced in [internal/mcp/server.go:22]()) |
| **Skill** | A packaged set of tools or extensions for AgentDock. | `internal/app/specs.go:185-208` |
| **ToolSpec** | The internal registry entry for a tool, including its handler and schema. | `internal/app/specs.go:23-33` |

---

## Data Flow: Tool Call Dispatch

When an AI agent calls a tool, the request flows through several layers of validation and transformation:

1.  **Transport Layer:** `mcpsdk.StreamableHTTPHandler` receives the request [internal/mcp/server.go:44]().
2.  **Protocol Layer:** `mcp.Server.callTool` unmarshals arguments and logs the start [internal/mcp/server.go:145-154]().
3.  **Application Layer:** `app.Runtime.Call` validates the input against the JSON schema and dispatches to the `ToolHandler` [internal/mcp/server.go:155]().
4.  **Result Envelope:** The handler's output is wrapped in a `toolEnvelope` which handles structured content and image conversion [internal/mcp/server.go:162](), [internal/mcp/server_test.go:130-148]().

**Sources:**
*   `internal/mcp/server.go`
*   `internal/app/specs.go`
*   `internal/config/config.go`
*   `internal/httpx/server.go`