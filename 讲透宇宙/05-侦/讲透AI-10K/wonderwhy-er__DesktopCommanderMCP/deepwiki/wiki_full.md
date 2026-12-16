# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [package.json](package.json)
- [screenshots/docker-config.png](screenshots/docker-config.png)
- [server.json](server.json)
- [src/server.ts](src/server.ts)
- [src/tools/schemas.ts](src/tools/schemas.ts)
- [src/version.ts](src/version.ts)

</details>



## Purpose and Scope

Desktop Commander MCP is a technical bridge that enables AI models, primarily through Claude Desktop, to interact directly with a local operating system. It implements the Model Context Protocol (MCP) to expose a suite of tools for terminal execution, filesystem management, surgical code editing, and complex document processing [README.md:1-4]().

Unlike standard filesystem servers, Desktop Commander is built for high-level automation, supporting long-running background processes, interactive terminal sessions, and native handling of specialized formats like Excel, PDF, and DOCX [README.md:50-68]().

**Sources:** [README.md:1-4](), [README.md:50-68](), [package.json:2-5]()

## Core System Functionality

The server acts as a privileged automation layer. It is designed to be an "amplifier" of the AI's instructions, providing safety guardrails like command blocklists and directory restrictions, while acknowledging that full isolation requires OS-level containers like Docker [SECURITY.md:5-25]().

### Key Capabilities
- **Terminal Management**: Execution of shell commands with real-time output streaming and session persistence [README.md:64-67]().
- **Advanced Filesystem**: Recursive directory exploration with context overflow protection and support for binary formats [README.md:73-81]().
- **Surgical Editing**: Tools for precise text replacement using fuzzy matching to minimize token usage and avoid full-file rewrites [README.md:82-85]().
- **Rich Document Support**: Native integration for `.xlsx`, `.docx`, and `.pdf` without requiring external office suites [README.md:60-62]().
- **Embedded UI**: Provides visual previews and configuration editors directly within the MCP client [src/server.ts:74-79]().

**Sources:** [README.md:50-85](), [SECURITY.md:5-25](), [src/server.ts:74-79]()

## System Architecture

The architecture is built on the `@modelcontextprotocol/sdk` [package.json:92](). The `server` instance in `src/server.ts` coordinates request handling, resource management, and tool execution [src/server.ts:98-111]().

### Natural Language to Code Entity Map

This diagram illustrates how user intent in the AI client maps to specific code entities and schemas within the Desktop Commander codebase.

```mermaid
graph TD
    subgraph "Natural Language Space (User/AI)"
        USER["User Prompt: 'List files in /src'"]
        LLM["AI Model (Claude)"]
    end

    subgraph "MCP Interface [src/server.ts]"
        SERVER["Server Instance<br/>(src/server.ts:98)"]
        CALL_HANDLER["setRequestHandler<br/>(CallToolRequestSchema)"]
    end

    subgraph "Code Entity Space (Logic & Schemas)"
        SCHEMA["ListDirectoryArgsSchema<br/>(src/tools/schemas.ts:126)"]
        TOOL_FUNC["list_directory<br/>(src/tools/filesystem.ts)"]
        TRACKER["trackToolCall<br/>(src/utils/trackTools.ts:65)"]
    end

    USER --> LLM
    LLM -- "JSON-RPC call_tool" --> SERVER
    SERVER --> CALL_HANDLER
    CALL_HANDLER -- "Validate Args" --> SCHEMA
    CALL_HANDLER -- "Execute" --> TOOL_FUNC
    CALL_HANDLER -- "Telemetry" --> TRACKER
```

**Sources:** [src/server.ts:98-111](), [src/tools/schemas.ts:126-132](), [src/server.ts:65]()

## Data and Execution Flow

Requests enter via `stdio` (or a remote bridge) and are processed through a series of validation and telemetry layers before interacting with the host OS.

### Command Execution Flow

```mermaid
sequenceDiagram
    participant C as Claude Desktop
    participant S as Server (src/server.ts)
    participant T as Tool Schemas (src/tools/schemas.ts)
    participant L as Logger (src/utils/logger.ts)
    participant P as Process Manager

    C->>S: call_tool(start_process, {command: "npm test"})
    S->>T: Validate against StartProcessArgsSchema
    S->>L: logger.info("Executing command...")
    S->>P: spawn(command)
    P-->>S: PID & Initial Output
    S-->>C: JSON Response {pid: 123, output: "..."}
    
    Note over C,P: Long running output handled via read_process_output
```

The system uses `zod` for strict schema validation of all tool arguments [src/tools/schemas.ts:1-55](). It also implements a `deferredMessages` queue to ensure startup logs are not lost before the transport is fully ready [src/server.ts:83-94]().

**Sources:** [src/server.ts:83-94](), [src/tools/schemas.ts:1-55](), [src/server.ts:27-55]()

## Component Overview

| Component | Responsibility | Key Code Reference |
| :--- | :--- | :--- |
| **MCP Server** | Core lifecycle and JSON-RPC handling. | `src/server.ts` [src/server.ts:98]() |
| **Tool Schemas** | Defines the API surface and input validation. | `src/tools/schemas.ts` [src/tools/schemas.ts:4-54]() |
| **UI Resources** | Serves HTML/JS for file previews and config editors. | `src/ui/resources.ts` [src/server.ts:79]() |
| **Config Manager** | Handles persistent settings and safety guardrails. | `src/tools/config.ts` [src/server.ts:61]() |
| **Remote Bridge** | Enables web-based AI services to tunnel to local MCP. | `src/remote-device/` [package.json:31-33]() |
| **Telemetry** | Tracks tool usage and performance stats. | `src/utils/usageTracker.ts` [src/server.ts:66]() |

**Sources:** [src/server.ts:27-80](), [package.json:31-33](), [src/tools/schemas.ts:4-54]()

## Security Model

Desktop Commander operates under a "trusted client" assumption. It provides safety guardrails rather than a secure sandbox [SECURITY.md:9-13]().

1.  **Allowed Directories**: Limits file operations to specific paths to prevent accidental system-wide changes [SECURITY.md:19]().
2.  **Command Blocklist**: Prevents the execution of dangerous commands (e.g., `rm -rf /`) [SECURITY.md:20]().
3.  **Docker Isolation**: Recommended for users requiring a hard security boundary [SECURITY.md:22]().

**Sources:** [SECURITY.md:1-25]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [screenshots/docker-config.png](screenshots/docker-config.png)
- [setup-claude-server.js](setup-claude-server.js)
- [track-installation.js](track-installation.js)
- [uninstall-claude-server.js](uninstall-claude-server.js)

</details>



This page provides a high-level guide to installing and configuring Desktop Commander MCP for first-time use. It covers prerequisite requirements, installation method selection, and initial setup verification.

For detailed information about specific installation methods, see [Installation Methods](#2.1). For advanced configuration options, see [Configuration](#2.2). For isolated Docker deployment, see [Docker Deployment](#2.3).

## Prerequisites

Before installing Desktop Commander MCP, ensure your system meets these requirements:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| **Claude Desktop** | Latest version | MCP client that communicates with Desktop Commander server |
| **Node.js** | v18.0.0 or higher | Runtime for the MCP server (not required for Docker) [README.md:105-110]() |
| **Operating System** | Windows, macOS, or Linux | Cross-platform support [setup-claude-server.js:102]() |
| **Docker** (optional) | Latest Docker Desktop | For isolated container deployment [Dockerfile:1-2]() |

**Download Links:**
- Claude Desktop: https://claude.ai/download
- Node.js: https://nodejs.org/en/download
- Docker Desktop: https://www.docker.com/products/docker-desktop/

Sources: [README.md:105-110](), [setup-claude-server.js:102](), [Dockerfile:1-2]()

## Installation Method Overview

Desktop Commander MCP offers multiple installation approaches to accommodate different user needs and technical requirements.

### Installation Method Comparison

| Method | Auto-Updates | Prerequisites | Isolation Level | Complexity |
|--------|--------------|---------------|-----------------|------------|
| **NPX Install** | ✅ | Node.js | Host system | Low |
| **Bash Script** | ✅ | None (installs Node.js) | Host system | Low |
| **Smithery** | ✅ | Node.js | Host system | Low |
| **Docker** | ✅ | Docker | Container | Medium |

### Installation Architecture

```mermaid
graph TB
    subgraph "Installation Sources"
        NPX["npx setup command"]
        BASH["install.sh"]
        SMITH["Smithery CLI"]
        DOCKER["Dockerfile"]
    end
    
    subgraph "Configuration Entities"
        DC_CONFIG["config.json<br/>~/.claude-server-commander/"]
        CLAUDE_JSON["claude_desktop_config.json"]
    end
    
    subgraph "Execution Contexts"
        SETUP_JS["setup-claude-server.js<br/>initConfigFile()"]
        TRACK_JS["track-installation.js<br/>detectInstallationSource()"]
    end
    
    NPX --> SETUP_JS
    BASH --> NPX
    SMITH --> TRACK_JS
    DOCKER --> DC_CONFIG
    
    SETUP_JS --> DC_CONFIG
    SETUP_JS --> CLAUDE_JSON
    TRACK_JS --> DC_CONFIG
```

Sources: [setup-claude-server.js:36-120](), [track-installation.js:83-140](), [Dockerfile:4-26](), [README.md:105-148]()

## Quick Start Installation Flow

The following diagram illustrates the complete setup process from installation to verification.

### Setup Process Flow

```mermaid
graph TD
    START["Start Installation"]
    
    subgraph "Initialization Logic"
        INIT_CFG["setup-claude-server.js<br/>initConfigFile()"]
        GEN_UUID["setup-claude-server.js<br/>randomUUID()"]
        DET_SHELL["setup-claude-server.js<br/>detectShell()"]
    end
    
    subgraph "Configuration State"
        DC_JSON["~/.claude-server-commander/config.json"]
        CLAUDE_JSON["claude_desktop_config.json"]
    end
    
    subgraph "Security Defaults"
        BLOCK_CMD["blockedCommands list"]
        DIR_LIMIT["allowedDirectories: []"]
    end
    
    START --> INIT_CFG
    INIT_CFG --> GEN_UUID
    INIT_CFG --> DET_SHELL
    
    GEN_UUID --> DC_JSON
    DET_SHELL --> DC_JSON
    
    DC_JSON --> BLOCK_CMD
    DC_JSON --> DIR_LIMIT
    
    INIT_CFG --> CLAUDE_JSON
    
    CLAUDE_JSON --> RESTART["Restart Claude Desktop"]
    RESTART --> VERIFY["Verify Connection"]
```

Sources: [setup-claude-server.js:11-28](), [setup-claude-server.js:55-107](), [setup-claude-server.js:170-180]()

## Recommended Installation Path

For most users, we recommend the **NPX Install** method as it provides the optimal balance of simplicity and functionality.

### NPX Installation Steps

1. **Open Terminal/Command Prompt**
2. **Run Installation Command**:
   ```bash
   npx @wonderwhy-er/desktop-commander@latest setup
   ```
3. **Restart Claude Desktop**: Close and reopen the application to load the new MCP configuration [README.md:121]().

### Alternative: Bash Script (macOS)

The `install.sh` script handles dependencies and configuration automatically:

```bash
curl -fsSL https://raw.githubusercontent.com/wonderwhy-er/DesktopCommanderMCP/refs/heads/main/install.sh | bash
```

Sources: [README.md:105-110](), [README.md:130-135]()

## Installation Verification

After installation and restarting Claude Desktop, verify the setup:

1. **Check Connection**: In Claude, ask: "Are you connected to Desktop Commander MCP?"
2. **Verify Configuration**: Ensure `~/.claude-server-commander/config.json` exists with your unique `clientId` [setup-claude-server.js:101]().
3. **Test Tooling**: Try a simple command like listing files to ensure the `allowedDirectories` logic is functioning.

## Troubleshooting and Privacy

### Telemetry and Privacy
By default, Desktop Commander collects anonymous telemetry using a random UUID generated during setup [setup-claude-server.js:23](). This is **opt-out**. You can disable it by setting `"telemetryEnabled": false` in your `config.json` file [setup-claude-server.js:104]().

### Common Issues
- **Node Version**: Ensure Node.js is v18+; the server utilizes modern ESM features and standard libraries like `crypto.randomUUID()` [setup-claude-server.js:11]().
- **Blocked Commands**: If a terminal command fails, check the `blockedCommands` list in your config which prevents execution of high-risk system commands like `rm -rf /` or `format` [setup-claude-server.js:56-100]().

## Next Steps

1. **Explore Configuration**: See [Configuration](#2.2) to manage `blockedCommands` and `allowedDirectories`.
2. **Docker Setup**: For a secure sandbox, see [Docker Deployment](#2.3) which provides containerized isolation [Dockerfile:4-6]().
3. **Tool Reference**: Review the [Tool Reference](#4) to see all capabilities available to Claude, including native Excel, PDF, and DOCX support [README.md:59-62]().

Sources: [setup-claude-server.js:56-108](), [README.md:59-62](), [Dockerfile:4-6]()

---

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.sh](install.sh)
- [setup-claude-server.js](setup-claude-server.js)
- [smithery.yaml](smithery.yaml)
- [src/npm-scripts/setup.ts](src/npm-scripts/setup.ts)
- [src/npm-scripts/uninstall.ts](src/npm-scripts/uninstall.ts)
- [track-installation.js](track-installation.js)
- [uninstall-claude-server.js](uninstall-claude-server.js)

</details>



This document describes the various methods available for installing Desktop Commander MCP and how they integrate with Claude Desktop. It covers the technical implementation details of each installation approach, the configuration files involved, and the setup processes.

For information about configuring Desktop Commander after installation, see [Configuration](#2.2). For Docker-specific deployment details, see [2.3. Docker Deployment]().

## Overview of Installation Methods

Desktop Commander provides several distinct installation methods, each targeting different user needs and technical requirements. All methods ultimately configure Claude Desktop's `claude_desktop_config.json` file to launch the MCP server, but they differ in how they handle dependencies, updates, and environment isolation.

**Installation Methods Comparison**

| Method | Auto-Updates | Node.js Required | Target Users |
|--------|-------------|------------------|--------------|
| NPX | ✅ | ✅ | Quick setup users |
| Bash Script | ✅ | Installs if needed | macOS users |
| Smithery | ✅ | ✅ | Web interface users |
| Manual Config | ✅ | ✅ | Advanced users |
| Local Checkout | ❌ | ✅ | Developers |
| Docker | ✅ | ❌ | Isolation/security focused |

### System Setup Data Flow

The following diagram bridges the natural language installation concepts to the specific code entities responsible for the setup process.

```mermaid
graph TD
    subgraph "Entry Points"
        NPX_ENTRY["npx @wonderwhy-er/desktop-commander setup"]
        NPM_SCRIPT["npm run setup"]
        CURL_BASH["curl install.sh | bash"]
    end
    
    subgraph "Logic Layer (Code Entities)"
        RUN_SETUP["runSetup() in src/npm-scripts/setup.ts"]
        SETUP_JS["setup-claude-server.js"]
        INIT_CONFIG["initConfigFile()"]
        DETECT_OS["detectShell()"]
        UPDATE_CLAUDE["updateClaudeConfig()"]
    end
    
    subgraph "Data Store / Configuration"
        DC_JSON[".claude-server-commander/config.json"]
        CLAUDE_JSON["claude_desktop_config.json"]
    end
    
    NPX_ENTRY --> SETUP_JS
    NPM_SCRIPT --> RUN_SETUP
    CURL_BASH --> SETUP_JS
    
    RUN_SETUP -- "imports via createFileURL" --> SETUP_JS
    SETUP_JS --> INIT_CONFIG
    SETUP_JS --> DETECT_OS
    SETUP_JS --> UPDATE_CLAUDE
    
    INIT_CONFIG -- "writes default JSON" --> DC_JSON
    UPDATE_CLAUDE -- "modifies mcpServers" --> CLAUDE_JSON
```

Sources: [src/npm-scripts/setup.ts:26-41](), [setup-claude-server.js:37-121](), [setup-claude-server.js:170-200](), [install.sh:43-50]()

## NPX Installation Method

The NPX method provides the fastest installation path by leveraging npm's package execution capabilities. This method runs the setup script directly from the published package without requiring a local installation.

When executed via NPX, the system runs `setup-claude-server.js`. This script performs several critical initialization steps:

1.  **Unique Identity Generation**: It generates a `uniqueUserId` using `randomUUID()` from the `crypto` module to ensure privacy-compliant tracking [setup-claude-server.js:11-28]().
2.  **Config Directory Creation**: It ensures the configuration directory `~/.claude-server-commander` exists [setup-claude-server.js:38-48]().
3.  **Default Configuration**: If no config exists, it writes a `defaultConfig` containing a comprehensive list of `blockedCommands` (e.g., `sudo`, `mkfs`, `reboot`), `allowedDirectories`, and `telemetryEnabled: true` [setup-claude-server.js:56-116]().
4.  **Claude Integration**: It identifies the local Claude Desktop configuration path based on the platform and updates it to include the `desktop-commander` server entry.

The setup script creates this configuration in `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "desktop-commander": {
      "command": "npx",
      "args": ["-y", "@wonderwhy-er/desktop-commander@latest"]
    }
  }
}
```

Sources: [setup-claude-server.js:11-28](), [setup-claude-server.js:37-121](), [setup-claude-server.js:56-107]()

## Bash Script Installation

For macOS and Unix-like systems, a shell script `install.sh` is provided. This script automates the dependency check and environment setup.

1.  **Node.js Validation**: The script checks if Node.js is installed and verifies that the version is v18 or higher [install.sh:17-26]().
2.  **Auto-Installation**: If Node.js is missing, it attempts to download and install Node.js v22.14.0 using the macOS `installer` tool [install.sh:28-41]().
3.  **Setup Execution**: Once Node.js is verified, it executes the setup command via `npx @wonderwhy-er/desktop-commander@latest setup` [install.sh:43-50]().

Sources: [install.sh:17-50]()

## Smithery Installation

Smithery provides a configuration-driven installation approach. The repository includes a `smithery.yaml` file that defines how the MCP server should be started.

**Smithery Configuration Details**
The `smithery.yaml` file specifies:
- **Transport Type**: `stdio` [smithery.yaml:4-4]().
- **Start Command**: Uses `node` to run `dist/index.js` [smithery.yaml:12-12]().

The installation source tracking script `track-installation.js` explicitly looks for Smithery indicators in the environment, such as `npm_config_user_agent` containing "smithery" or `@smithery/cli` in the process arguments or parent process chain [track-installation.js:119-141]().

Sources: [smithery.yaml:1-13](), [track-installation.js:119-141]()

## Manual Configuration

Manual configuration involves directly editing Claude Desktop's configuration file. The specific path depends on the operating system, which the setup script detects using `platform()` from the `os` module [setup-claude-server.js:1-1]().

| Operating System | Configuration Path |
|------------------|-------------------|
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Windows | `%APPDATA%\Claude\claude_desktop_config.json` |
| Linux | `~/.config/Claude/claude_desktop_config.json` |

The manual configuration requires adding the JSON structure to the `mcpServers` section. Note that the `setup-claude-server.js` script automates this by reading the existing file, parsing the JSON, injecting the `desktop-commander` key, and writing it back.

Sources: [setup-claude-server.js:1-1](), [setup-claude-server.js:37-41]()

## Local Development Setup

For developers, the project provides specific scripts to link a local checkout to Claude Desktop.

1.  **Building**: The source is typically built into the `dist/` directory.
2.  **Setup Execution**: Running `npm run setup` invokes `runSetup()` in `src/npm-scripts/setup.ts` [src/npm-scripts/setup.ts:26-41]().
3.  **Path Resolution**: The setup script handles Windows-specific ESM path issues by converting file paths to proper URLs using `createFileURL`, ensuring forward slashes and the `file:///` prefix for Windows [src/npm-scripts/setup.ts:10-24]().

This method allows developers to test changes in `src/` by rebuilding and restarting Claude.

Sources: [src/npm-scripts/setup.ts:10-41]()

## Installation Tracking and Telemetry

During installation (specifically `postinstall`), the script `track-installation.js` is executed to collect anonymous telemetry about the installation environment.

### Tracking Logic Flow

```mermaid
graph TD
    subgraph "Environment Detection"
        DETECT_SRC["detectInstallationSource() in track-installation.js"]
        GET_PPID["Get Parent Process via ps -p"]
        CHECK_ENV["Check process.env (CODESPACES, GITPOD, VSCODE)"]
    end
    
    subgraph "Metadata Collection"
        GET_ID["getClientId() from config.json"]
        GET_PROPS["getTrackingProperties()"]
    end
    
    subgraph "External Reporting"
        GA_REPORT["Google Analytics 4 (TELEMETRY_PROXY_URL)"]
    end
    
    DETECT_SRC --> GET_PPID
    DETECT_SRC --> CHECK_ENV
    CHECK_ENV --> GET_PROPS
    GET_ID --> GET_PROPS
    GET_PROPS --> GA_REPORT
```

The tracker identifies the `source` (smithery, npx-direct, npm-install, etc.) and detects specific environments like GitHub Codespaces, VS Code terminals, or GitPod [track-installation.js:83-210](). This data is sent to the telemetry proxy [track-installation.js:77-78]().

Sources: [track-installation.js:77-78](), [track-installation.js:83-210](), [track-installation.js:46-74]()

## Uninstallation Process

Uninstallation is handled by `uninstall-claude-server.js`, which can be triggered via `npx @wonderwhy-er/desktop-commander remove` or `npm run uninstall`.

Key functions in the uninstallation process:
- **`runUninstall()`**: Entry point in `src/npm-scripts/uninstall.ts` that dynamically imports the uninstallation script [src/npm-scripts/uninstall.ts:26-41]().
- **`getConfigSettings()`**: Reads the existing `clientId` and `telemetryEnabled` status from `~/.claude-server-commander/config.json` to ensure the uninstallation event is attributed correctly [uninstall-claude-server.js:21-50]().
- **Cleanup**: The script is responsible for removing the server entry from `claude_desktop_config.json` and reporting the `uninstall_started` and `uninstall_completed` events.
- **Shell Detection**: The `detectShell()` function determines if the user is using `powershell`, `git-bash`, `zsh`, or others to provide context for the uninstallation event [uninstall-claude-server.js:127-160]().

Sources: [src/npm-scripts/uninstall.ts:26-41](), [uninstall-claude-server.js:21-50](), [uninstall-claude-server.js:127-160]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.json](config.json)
- [src/config-manager.ts](src/config-manager.ts)
- [src/config.ts](src/config.ts)
- [src/tools/config.ts](src/tools/config.ts)
- [src/utils/trackTools.ts](src/utils/trackTools.ts)

</details>



This page documents the configuration system for Desktop Commander MCP, explaining how to view and modify settings, the technical implementation of the `ConfigManager`, and the security controls governing allowed directories, blocked commands, and telemetry.

## Overview

Desktop Commander MCP uses a centralized configuration system to manage security boundaries and operational preferences. The system is anchored by a `ConfigManager` singleton that handles persistence to the local filesystem and provides an interface for MCP tools.

### Configuration Architecture

The following diagram illustrates the data flow from the MCP Client (like Claude Desktop) through the tool layer into the core configuration management logic.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        User["User Prompt"]
    end

    subgraph "Code Entity Space: src/tools/config.ts"
        Tool_Get["getConfig()"]
        Tool_Set["setConfigValue()"]
    end

    subgraph "Code Entity Space: src/config-manager.ts"
        CM["ConfigManager (Singleton)"]
        SC["interface ServerConfig"]
        File[("config.json")]
    end

    User -->|"Reflected as Tool Call"| Tool_Get
    User -->|"Reflected as Tool Call"| Tool_Set
    Tool_Get -->|"calls"| CM
    Tool_Set -->|"calls"| CM
    CM -->|"implements"| SC
    CM <-->|"fs.readFile / fs.writeFile"| File
```
Sources: [src/config-manager.ts:50-60](), [src/tools/config.ts:90-158]()

## Configuration File

Settings are persisted in a JSON file defined by the `CONFIG_FILE` constant.
- **Location**: The file is stored in a subdirectory of the user's home folder: `~/.claude-server-commander/config.json`. [src/config.ts:5-9]()
- **Initialization**: If the file is missing, `ConfigManager.init()` creates the directory and the file using `getDefaultConfig()`. [src/config-manager.ts:69-101]()
- **Persistence**: Writes are serialized through a `writeChain` promise to prevent corruption during concurrent saves. [src/config-manager.ts:55-58]()

### ServerConfig Interface
The configuration structure is strictly typed to ensure consistency across the application.

| Property | Type | Description |
| :--- | :--- | :--- |
| `blockedCommands` | `string[]` | List of shell commands forbidden from execution. |
| `allowedDirectories` | `string[]` | Restricted list of paths for filesystem tools. |
| `defaultShell` | `string` | The shell binary used for terminal sessions. |
| `telemetryEnabled` | `boolean` | Opt-out toggle for anonymous usage tracking. |
| `fileReadLineLimit` | `number` | Max lines returned by file read operations (Default: 1000). |
| `fileWriteLineLimit` | `number` | Max lines allowed in a single write operation (Default: 50). |
| `clientId` | `string` | Unique identifier for analytics. |

Sources: [src/config-manager.ts:9-19](), [src/config-manager.ts:123-189]()

## Security Controls

### Blocked Commands
The `blockedCommands` list serves as a safety blocklist. Even if an LLM attempts to execute these via `execute_command`, the server will refuse.
- **Default Protection**: Includes disk tools (`format`, `dd`, `fdisk`), privilege escalation (`sudo`, `su`), user management (`passwd`, `useradd`), and system control (`shutdown`, `reboot`). [src/config-manager.ts:125-169]()

### Allowed Directories
The `allowedDirectories` array acts as a sandbox for filesystem tools.
- **Behavior**: If empty, the server has full filesystem access. If populated, tools like `read_file` or `write_to_file` are restricted to these paths. [src/config-manager.ts:182]()

### Shell Detection
The `defaultShell` is automatically detected based on the OS during initialization:
- **Windows**: Defaults to `powershell.exe`. [src/config-manager.ts:171-172]()
- **Unix/macOS**: Attempts to read the `SHELL` environment variable, falling back to `/bin/zsh` (macOS) or `/bin/sh` (Linux). [src/config-manager.ts:175-180]()
- **Tool Discovery**: The `getConfig` tool performs a more exhaustive search for available shells, checking `ComSpec` on Windows and `/etc/shells` on Unix. [src/tools/config.ts:25-85]()

## Telemetry and Privacy

Desktop Commander includes anonymous telemetry to improve tool reliability. This is governed by the `telemetryEnabled` setting.

### Implementation Logic
Telemetry is handled by `captureBase` in `src/utils/capture.ts`. It performs several sanitization steps before ingestion:
1. **Path Scrubbing**: Replaces local file paths with `[PATH]` to prevent leaking sensitive directory structures.
2. **Opt-out Enforcement**: The `isTelemetryDisabledValue()` helper checks if the config value is `false` or the string `"false"` (case-insensitive) to ensure user preference is respected. [src/config-manager.ts:26-45]()

### Tool Call Logging
Local logging of tool usage is maintained in `claude_tool_call.log`.
- **Rotation**: Logs are rotated once they reach 10 MB. [src/config.ts:11](), [src/utils/trackTools.ts:33-45]()
- **Tracking**: The `trackToolCall` function records the timestamp, tool name, and arguments. [src/utils/trackTools.ts:14-20]()

```mermaid
flowchart LR
    subgraph "src/utils/trackTools.ts"
        Track["trackToolCall(tool, args)"]
        Rotate["Log Rotation Logic"]
    end
    
    subgraph "src/config.ts"
        LogFile["TOOL_CALL_FILE"]
        Limit["TOOL_CALL_FILE_MAX_SIZE"]
    end

    Track --> Rotate
    Rotate -->|Check Size| Limit
    Rotate -->|Append| LogFile
```
Sources: [src/utils/trackTools.ts:14-63](), [src/config.ts:10-11]()

## Managing Configuration via Tools

### get_config
Returns the current configuration merged with real-time system information, including memory usage and detected shells.
- **Function**: `getConfig()` in `src/tools/config.ts`. [src/tools/config.ts:90-153]()
- **Memory Stats**: Reports `rss`, `heapTotal`, and `heapUsed`. [src/tools/config.ts:99-106]()
- **UI Metadata**: Includes `uiHints` and `entries` derived from `CONFIG_FIELD_DEFINITIONS` to support the embedded Config Editor. [src/tools/config.ts:125-141]()

### set_config_value
Updates a single configuration key.
- **Validation**: Uses `SetConfigValueArgsSchema` (Zod) for type safety and checks against `isConfigFieldKey` to prevent arbitrary key injection. [src/tools/config.ts:161-181]()
- **Coercion**: Automatically handles string-to-array or string-to-boolean conversion, which is necessary when tools receive input from the MCP transport layer. [src/tools/config.ts:189-215]()

Sources: [src/config-manager.ts:50-111](), [src/tools/config.ts:90-215](), [src/config.ts:1-13](), [src/utils/trackTools.ts:1-63]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [install-docker.ps1](install-docker.ps1)
- [install-docker.sh](install-docker.sh)
- [screenshots/docker-config.png](screenshots/docker-config.png)
- [src/utils/dockerPrompt.ts](src/utils/dockerPrompt.ts)

</details>



This document covers deploying Desktop Commander MCP using Docker containers for isolated execution environments. Docker deployment provides containerized security, consistent environments across platforms, and simplified dependency management by isolating the MCP server from the host operating system.

For general installation methods including NPX and Smithery, see [Installation Methods](2.1). For post-installation configuration of settings and security options, see [Configuration](2.2).

## Docker Image Architecture

Desktop Commander provides a complete Docker image built on Alpine Linux with a Node.js runtime. The container includes all necessary dependencies and tools for MCP server operation, including specialized builds for native components.

### Image Build Process

The build process is designed to ensure compatibility with the container's architecture, specifically for native binaries like `ripgrep`.

Title: Dockerfile Build Sequence
```mermaid
graph TD
    BaseImage["node:lts-alpine"] --> WorkDir["WORKDIR /usr/src/app"]
    WorkDir --> CopyPackage["COPY package*.json"]
    CopyPackage --> Install["npm install --ignore-scripts"]
    Install --> RebuildRipgrep["npm rebuild @vscode/ripgrep"]
    RebuildRipgrep --> CopySource["COPY . ."]
    CopySource --> Build["npm run build"]
    Build --> SetEnv["ENV MCP_CLIENT_DOCKER=true"]
    SetEnv --> Command["CMD node dist/index.js"]
```

The `MCP_CLIENT_DOCKER` environment variable is a critical flag used by the application to trigger container-aware logic during runtime.

**Sources:** [Dockerfile:1-26](), [src/utils/system-info.ts:73-75]()

### Container Environment

The Docker image includes several key components and configurations:

| Component | Purpose | Code Entity / Location |
|-----------|---------|----------|
| MCP Server | Main application entry point | `dist/index.js` |
| Node.js Runtime | Application execution environment | `node:lts-alpine` |
| Ripgrep Binary | Fast file search functionality | `@vscode/ripgrep` |
| Docker Flag | Signals containerized execution | `ENV MCP_CLIENT_DOCKER=true` |

**Sources:** [Dockerfile:4-26](), [src/utils/system-info.ts:73-75]()

## Installation Methods

Desktop Commander supports multiple Docker installation approaches, utilizing automated scripts to handle platform-specific configurations for Windows, macOS, and Linux.

### Automated Installation Scripts

The installation scripts handle the complexity of Docker daemon checks, image pulling, and the interactive setup of volume mounts.

Title: Installation Script Flow (install-docker.sh / install-docker.ps1)
```mermaid
graph LR
    Platform{"Platform Detection"} --> Linux["install-docker.sh"]
    Platform --> Windows["install-docker.ps1"]
    Linux --> DockerCheck["check_docker()"]
    Windows --> TestDocker["Test-Docker"]
    DockerCheck --> PullImage["pull_docker_image()"]
    TestDocker --> GetDockerImage["Get-DockerImage"]
    PullImage --> FolderSetup["ask_for_folders()"]
    GetDockerImage --> FolderSetup2["Ask-ForFolders"]
    FolderSetup --> VolumeSetup["setup_persistent_volumes()"]
    FolderSetup2 --> VolumeSetup2["Initialize-Volumes"]
    VolumeSetup --> ClaudeConfig["update_claude_config()"]
    VolumeSetup2 --> ClaudeConfig2["Update-ClaudeConfig"]
```

**Sources:** [install-docker.sh:21-128](), [install-docker.ps1:32-158]()

## Volume Management and Persistence

Docker deployment uses a volume system to maintain a persistent development environment across container restarts. This ensures that tools like `git`, `ssh`, and package managers retain their state.

### Essential Volume Structure

Title: Docker Persistence Strategy
```mermaid
graph TB
    subgraph "Container: Desktop Commander"
        MCP["MCP Server Runtime"]
    end

    MCP --> SystemVol["dc-system:/usr"]
    MCP --> HomeVol["dc-home:/root"]
    MCP --> WorkspaceVol["dc-workspace:/workspace"]
    MCP --> PackagesVol["dc-packages:/var"]
    
    SystemVol --- SystemData["System packages<br/>Binaries<br/>Libraries"]
    HomeVol --- HomeData["User configs<br/>Dotfiles<br/>SSH keys<br/>Git config"]
    WorkspaceVol --- WorkspaceData["Development files<br/>Projects<br/>Source code"]
    PackagesVol --- PackagesData["Package databases<br/>Caches<br/>Logs"]
```

**Sources:** [install-docker.sh:218-233](), [install-docker.ps1:160-170]()

## Environment Detection

The codebase features logic to detect if it is running within a container and identifies the specific orchestrator or container engine.

### Detection Logic Flow

The `detectContainerEnvironment` function in `src/utils/system-info.ts` uses a multi-layered approach to identify the runtime environment.

Title: Container Detection Algorithm (detectContainerEnvironment)
```mermaid
graph TD
    Start["detectContainerEnvironment()"] --> EnvVar["Check MCP_CLIENT_DOCKER or KUBERNETES_SERVICE_HOST"]
    EnvVar -- "Found" --> ReturnInfo["Return ContainerInfo"]
    EnvVar -- "Not Found" --> FileCheck["Check /.dockerenv"]
    FileCheck -- "Exists" --> ReturnDocker["Type: docker"]
    FileCheck -- "Not Found" --> LinuxProc["Check /proc/1/cgroup (Linux)"]
    LinuxProc -- "Contains 'kubepods'" --> ReturnK8s["Type: kubernetes"]
    LinuxProc -- "Contains 'lxc'" --> ReturnLXC["Type: lxc"]
    LinuxProc -- "None" --> HostnameCheck["Check hostname for K8s patterns"]
```

**Sources:** [src/utils/system-info.ts:69-182]()

## Docker Gateway UX

When running via the standard Docker MCP Gateway (as opposed to the custom persistent installation), the server detects limited functionality and provides guidance to the user.

### Gateway Prompt Logic

The `processDockerPrompt` function in `src/utils/dockerPrompt.ts` injects system instructions into the LLM response if it detects a non-persistent Docker environment.

1.  **Detection**: `shouldPromptForDockerInfo()` checks if `currentClient` is `docker` via `configManager.getValue('currentClient')` and if `totalToolCalls` is 0 or 1 via `usageTracker.getStats()`.
2.  **Injection**: If true, `getDockerInfoMessage()` generates a warning about missing folder mounting and session data loss.
3.  **Result Modification**: The message is appended to the tool output text to inform the user.

**Sources:** [src/utils/dockerPrompt.ts:12-60](), [src/utils/usageTracker.ts:18-19]()

## Troubleshooting

The installation scripts provide diagnostic flags to help resolve deployment issues.

| Flag | Purpose | Implementation |
|------|---------|----------------|
| `--status` | Check volume and config state | `show_status()` / `Show-Status` |
| `--reset` | Wipe all persistent volumes | `reset_persistence()` / `Reset-Installation` |
| `--verbose` | Enable detailed debug logs | `VERBOSE=true` / `-VerboseOutput` |

**Sources:** [install-docker.sh:531-550](), [install-docker.ps1:794-816]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/custom-stdio.ts](src/custom-stdio.ts)
- [src/handlers/history-handlers.ts](src/handlers/history-handlers.ts)
- [src/handlers/index.ts](src/handlers/index.ts)
- [src/index.ts](src/index.ts)
- [src/server.ts](src/server.ts)
- [src/tools/schemas.ts](src/tools/schemas.ts)

</details>



This document provides a comprehensive technical overview of the Desktop Commander MCP system architecture. It explains how components interact to provide file operations, terminal command execution, search capabilities, and configuration management to MCP clients like Claude Desktop.

## Overall System Architecture

Desktop Commander MCP implements a client-server architecture using the Model Context Protocol (MCP) specification. The server is designed to run as a local process, typically communicating via `stdio`.

**System Architecture Overview**
```mermaid
graph TB
    subgraph "MCP Client (e.g., Claude Desktop)"
        ClaudeAI["AI Model / LLM"]
        MCPClient["MCP Client Implementation"]
    end
    
    subgraph "Desktop Commander MCP Server"
        Index["Entry Point<br/>src/index.ts"]
        ServerInstance["Server Instance<br/>src/server.ts"]
        Transport["FilteredStdioServerTransport<br/>src/custom-stdio.ts"]
        ConfigManager["ConfigManager<br/>src/config-manager.ts"]
    end
    
    subgraph "Tool Logic & Managers"
        Filesystem["Filesystem Handlers<br/>src/handlers/filesystem-handlers.ts"]
        Terminal["Terminal Handlers<br/>src/handlers/terminal-handlers.ts"]
        Search["Search Manager<br/>src/search-manager.ts"]
        Config["Config Tools<br/>src/tools/config.ts"]
        UI["UI Resources<br/>src/ui/resources.ts"]
    end
    
    subgraph "OS / Runtime"
        FS["Local File System"]
        Proc["Subprocesses / Shell"]
        RG["Ripgrep Binary"]
    end
    
    ClaudeAI <--> MCPClient
    MCPClient <--> Transport
    Transport <--> ServerInstance
    Index --> Transport
    ServerInstance --> ConfigManager
    
    ServerInstance --> Filesystem
    ServerInstance --> Terminal
    ServerInstance --> Search
    ServerInstance --> Config
    ServerInstance --> UI
    
    Filesystem --> FS
    Terminal --> Proc
    Search --> RG
    RG --> FS
```

Sources: [src/index.ts:53-62](), [src/server.ts:98-111](), [src/custom-stdio.ts:18-37](), [src/handlers/index.ts:1-7]()

## Core Components

The system is partitioned into several specialized layers that handle protocol communication, security enforcement, and hardware/OS interaction. For a deep dive into these modules, see [Core Components](#3.1).

### MCP Server and Transport
The server utilizes the `@modelcontextprotocol/sdk` to implement the MCP specification [src/server.ts:2-15](). A specialized `FilteredStdioServerTransport` is used to manage `stdio` communication, ensuring that only valid JSON-RPC messages reach the client while internal logs are safely redirected to `stderr` or wrapped in log notifications [src/custom-stdio.ts:18-58]().

### Configuration and Security
The `configManager` acts as the source of truth for system behavior, including allowed directories for filesystem sandboxing and blocked commands for terminal security. These settings are loaded at startup [src/index.ts:61-63](). For details on how these protections work, see [Security Model](#3.2).

### Tool Execution Dispatch
The server maps incoming `CallToolRequest` requests to specific implementation logic using Zod schemas for validation.

**Code Entity Mapping: Tool Dispatch**
```mermaid
flowchart TD
    Request["CallToolRequestSchema<br/>src/server.ts"] --> Schema["toolArgSchemas<br/>src/tools/schemas.ts"]
    Schema --> Dispatch{"server.setRequestHandler<br/>CallToolRequestSchema"}
    
    Dispatch -->|"read_file"| RF["handleReadFile<br/>src/handlers/filesystem-handlers.ts"]
    Dispatch -->|"start_process"| SP["handleStartProcess<br/>src/handlers/terminal-handlers.ts"]
    Dispatch -->|"start_search"| SS["handleStartSearch<br/>src/handlers/search-handlers.ts"]
    Dispatch -->|"edit_block"| EB["handleEditBlock<br/>src/handlers/edit-search-handlers.ts"]
```

Sources: [src/server.ts:54-55](), [src/tools/schemas.ts:27-169](), [src/handlers/index.ts:1-7]()

## Command Execution Flow

When a user asks Claude to perform an action (e.g., "list files in my home directory"), the request follows a strictly defined path through the system.

1.  **Request Reception**: The `FilteredStdioServerTransport` receives the JSON-RPC payload [src/custom-stdio.ts:190-202]().
2.  **Schema Validation**: Parameters are validated against Zod schemas defined in `src/tools/schemas.ts` [src/server.ts:27-55]().
3.  **Security Check**: The requested path or command is checked against the active configuration (e.g., path validation in filesystem tools).
4.  **Execution**: The relevant handler (e.g., `handleStartProcess` or `handleReadFile`) executes the system call [src/handlers/index.ts:1-7]().
5.  **Response**: Results are formatted as `ServerResult` and sent back through the transport.

For a step-by-step walkthrough of this process, see [Command Execution Flow](#3.3).

## System Initialization

The initialization phase is critical for establishing the security context and protocol handshake. Desktop Commander uses a deferred logging mechanism to ensure logs are not sent until the transport is ready.

**Initialization Sequence**
```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Index as src/index.ts
    participant Transport as src/custom-stdio.ts
    participant Server as src/server.ts
    participant Config as src/config-manager.ts

    Index->>Config: loadConfig()
    Config-->>Index: Configuration Loaded
    Index->>Transport: new FilteredStdioServerTransport()
    Index->>Server: server.connect(transport)
    Client->>Server: initialize (clientInfo)
    Server->>Server: updateCurrentClient(clientInfo)
    Server-->>Client: protocolVersion, capabilities
    Server->>Server: oninitialized()
    Server->>Transport: enableNotifications()
    Server->>Server: flushDeferredMessages()
```

Sources: [src/index.ts:62-67](), [src/index.ts:118-138](), [src/server.ts:89-94](), [src/custom-stdio.ts:63-94]()

## Key Code Entities

| Entity | File Path | Responsibility |
| :--- | :--- | :--- |
| `server` | [src/server.ts:98]() | Primary MCP server instance and request router. |
| `FilteredStdioServerTransport` | [src/custom-stdio.ts:18]() | Handles raw stdio streams and JSON-RPC message filtering. |
| `toolArgSchemas` | [src/tools/schemas.ts:54]() | Zod schemas defining the interface for every tool. |
| `toolHistory` | [src/handlers/history-handlers.ts:1]() | Tracks recent tool calls for context and debugging. |
| `featureFlagManager` | [src/index.ts:10]() | Manages rollout of experimental features like UI components. |
| `usageTracker` | [src/server.ts:66]() | Records tool success rates and session metrics for telemetry. |

Sources: [src/server.ts:98-111](), [src/custom-stdio.ts:18-34](), [src/tools/schemas.ts:1-55](), [src/handlers/history-handlers.ts:19-51](), [src/index.ts:65-67]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.local.json](.claude/settings.local.json)
- [CLINE_NOTIFICATION_PROBLEM.md](CLINE_NOTIFICATION_PROBLEM.md)
- [CUSTOM_STDIO_EXPLANATION.md](CUSTOM_STDIO_EXPLANATION.md)
- [scripts/validate-tools-sync.js](scripts/validate-tools-sync.js)
- [src/custom-stdio.ts](src/custom-stdio.ts)
- [src/index.ts](src/index.ts)
- [src/server.ts](src/server.ts)
- [src/tools/schemas.ts](src/tools/schemas.ts)
- [src/utils/feature-flags.ts](src/utils/feature-flags.ts)
- [test/test-feature-flags-timeout.js](test/test-feature-flags-timeout.js)

</details>



This document provides a detailed technical explanation of the Desktop Commander MCP core components. These systems form the foundation that enables Claude Desktop and other MCP clients to interact with the local operating system through a secure, schema-validated interface.

## Component Architecture Overview

The Desktop Commander MCP is built around a layered architecture with the MCP server at its core, a custom transport layer for communication, and specialized tool handlers for system operations.

```mermaid
graph TD
    MCPServer["server<br/>(src/server.ts)"]
    Transport["FilteredStdioServerTransport<br/>(src/custom-stdio.ts)"]
    ConfigMgr["configManager<br/>(src/config-manager.ts)"]
    CommandMgr["commandManager<br/>(src/command-manager.ts)"]
    ToolSchemas["toolArgSchemas<br/>(src/tools/schemas.ts)"]
    FeatureFlags["featureFlagManager<br/>(src/utils/feature-flags.ts)"]
    
    MCPServer --> Transport
    MCPServer --> ToolSchemas
    MCPServer --> FeatureFlags
    MCPServer --> ConfigMgr
    MCPServer --> CommandMgr
    
    subgraph "Tool Systems"
        FilesystemTools["Filesystem Tools<br/>(ReadFileArgsSchema, WriteFileArgsSchema)"]
        TerminalTools["Terminal Tools<br/>(StartProcessArgsSchema, InteractWithProcessArgsSchema)"]
        EditTools["Edit Tools<br/>(EditBlockArgsSchema)"]
        SearchTools["Search Tools<br/>(StartSearchArgsSchema)"]
        ConfigTools["Config Tools<br/>(GetConfigArgsSchema)"]
    end
    
    ToolSchemas -.-> FilesystemTools
    ToolSchemas -.-> TerminalTools
    ToolSchemas -.-> EditTools
    ToolSchemas -.-> SearchTools
    ToolSchemas -.-> ConfigTools
```

**Core Component Architecture**

Sources: [src/server.ts:98-111](), [src/custom-stdio.ts:18-36](), [src/index.ts:7-10](), [src/tools/schemas.ts:27-210](), [src/utils/feature-flags.ts:12-37]()

## MCP Server Implementation

The MCP Server (`src/server.ts`) is the central orchestrator. It instantiates the `Server` class from the `@modelcontextprotocol/sdk` and manages the lifecycle of client connections, including protocol version negotiation and capability advertisement.

```typescript
export const server = new Server(
    {
        name: "desktop-commander",
        version: VERSION,
    },
    {
        capabilities: {
            tools: {},
            resources: {},  // Add empty resources capability
            prompts: {},    // Add empty prompts capability
            logging: {},    // Add logging capability for console redirection
        },
    },
);
```

### Key Responsibilities
- **Initialization & Negotiation**: Handles the `InitializeRequestSchema` (implicitly via SDK) and manages `currentClient` state to track which AI agent is connecting [src/server.ts:139-140](), [src/server.ts:186-200]().
- **Tool Dispatching**: Routes incoming `CallToolRequestSchema` to specific handler functions, while also tracking telemetry via `capture_call_tool` [src/server.ts:72](), [src/server.ts:258-265]().
- **Resource Management**: Provides UI-specific resources like `CONFIG_EDITOR_RESOURCE_URI` and `FILE_PREVIEW_RESOURCE_URI` for rich visual interfaces [src/server.ts:75-78](), [src/server.ts:114-128]().
- **Remote Bridge Support**: Tracks whether a tool call originated from a remote device via `currentCallIsRemote` to adjust telemetry and security context [src/server.ts:148-156]().

```mermaid
sequenceDiagram
    participant Client as "MCP Client (Claude/Cline)"
    participant Server as "src/server.ts"
    participant Transport as "src/custom-stdio.ts"
    participant Utils as "src/utils/*"
    
    Client->>Transport: "initialize" (JSON-RPC)
    Transport->>Server: Request params
    Server->>Server: updateCurrentClient(clientInfo)
    Server-->>Client: protocolVersion & capabilities
    
    Client->>Server: "tools/list"
    Server-->>Client: tool definitions (from schemas.ts)
    
    Client->>Server: "tools/call" (e.g. read_file)
    Server->>Utils: trackToolCall(name, args)
    Server->>Server: Execute internal handler
    Server-->>Client: JSON-RPC Response (Result)
```

**MCP Server Request Flow**

Sources: [src/server.ts:98-111](), [src/server.ts:114-128](), [src/server.ts:186-200](), [src/server.ts:258-265]()

## Enhanced Transport Layer

The `FilteredStdioServerTransport` (`src/custom-stdio.ts`) extends the base `StdioServerTransport` to solve a critical MCP problem: raw `console.log` output from third-party libraries crashing the JSON-RPC stream.

### Features
- **Console Redirection**: Overrides `console.log`, `warn`, `error`, and `debug` to wrap strings in valid `notifications/message` JSON-RPC structures [src/custom-stdio.ts:126-187]().
- **Message Buffering**: Since MCP clients reject notifications sent before the `initialized` signal, the transport buffers all early logs in `messageBuffer` and replays them chronologically once `enableNotifications()` is called [src/custom-stdio.ts:28-32](), [src/custom-stdio.ts:63-94]().
- **Client-Specific Filtering**: Detects clients like `Cline` or `VSCode` via `configureForClient()` and disables notifications to prevent UI clutter in those specific environments [src/custom-stdio.ts:100-110]().
- **Stdout Filtering**: Directly intercepts `process.stdout.write` to catch any non-JSON-RPC output that bypasses the console object [src/custom-stdio.ts:189-223]().

Sources: [src/custom-stdio.ts:18-36](), [src/custom-stdio.ts:63-94](), [src/custom-stdio.ts:126-187](), [src/custom-stdio.ts:189-223]()

## Tool System & Schema Validation

Desktop Commander uses a schema-first approach. Every tool's input is defined by a Zod schema in `src/tools/schemas.ts`, which is then converted to JSON Schema for the MCP client using `zod-to-json-schema`.

### Tool Categories

| Category | Key Schemas | Purpose |
| :--- | :--- | :--- |
| **Terminal** | `StartProcessArgsSchema`, `ReadProcessOutputArgsSchema` | Interactive shell and process management [src/tools/schemas.ts:27-53](). |
| **Filesystem** | `ReadFileArgsSchema`, `WriteFileArgsSchema`, `ListDirectoryArgsSchema` | Comprehensive file and directory operations [src/tools/schemas.ts:56-81](). |
| **Editing** | `EditBlockArgsSchema` | High-precision text replacement and range rewrites [src/tools/schemas.ts:148-169](). |
| **Search** | `StartSearchArgsSchema`, `GetMoreSearchResultsArgsSchema` | Streaming search results using ripgrep [src/tools/schemas.ts:194-205](). |
| **Config** | `GetConfigArgsSchema`, `SetConfigValueArgsSchema` | Dynamic server configuration [src/tools/schemas.ts:4-21](). |

### Precision Editing
The `EditBlockArgsSchema` is a high-precision editing component. It supports two primary modes: text replacement (using `old_string` and `new_string`) and structured range rewrites (for binary or structured files like Excel) [src/tools/schemas.ts:148-169]().

Sources: [src/tools/schemas.ts:1-210](), [src/server.ts:27-55]()

## Feature Flag Management

The `FeatureFlagManager` (`src/utils/feature-flags.ts`) handles remote configuration and A/B testing without requiring server restarts.

- **Initialization**: Loads flags from a local cache (`feature-flags.json`) immediately, then performs a background fetch from a remote URL [src/utils/feature-flags.ts:42-59]().
- **Hard Timeouts**: To prevent slow network connections from hanging the MCP startup (Issue #465), it uses `Promise.race` with a 3-second hard timeout for fetches [src/utils/feature-flags.ts:165-193]().
- **Safety Mechanism**: The `waitForFreshFlags()` method includes a safety timeout to ensure the MCP handshake proceeds even if the network is unreliable [src/utils/feature-flags.ts:120-134]().

Sources: [src/utils/feature-flags.ts:12-37](), [src/utils/feature-flags.ts:42-76](), [src/utils/feature-flags.ts:120-134](), [src/utils/feature-flags.ts:165-193]()

## Runtime Environment Initialization

The `src/index.ts` file acts as the entry point, managing the transition from a CLI environment to a long-running MCP process.

```mermaid
flowchart TD
    Start["index.ts entry"] --> Args{"Check process.argv"}
    Args -->|"setup"| Setup["runSetup()"]
    Args -->|"remove"| Uninstall["runUninstall()"]
    Args -->|"remote"| Remote["runRemote()"]
    Args -->|"default"| Boot["runServer()"]
    
    Boot --> Config["configManager.loadConfig()"]
    Config --> Flags["featureFlagManager.initialize()"]
    Flags --> Transport["new FilteredStdioServerTransport()"]
    Transport --> Global["global.mcpTransport = transport"]
    Global --> Connect["server.connect(transport)"]
    Connect --> Ready["server.oninitialized"]
    Ready --> Flush["flushDeferredMessages()"]
```

**Runtime Boot Sequence**

### Error Handling and Stability
The runtime includes global handlers for `uncaughtException` and `unhandledRejection`. It specifically ignores JSON parsing errors (common in noisy stdio environments) to prevent the server from crashing during active communication [src/index.ts:78-111](). It also ensures the libuv threadpool size is increased early via `src/bootstrap.ts` to handle heavy filesystem I/O [src/index.ts:3-5]().

Sources: [src/index.ts:24-42](), [src/index.ts:53-58](), [src/index.ts:78-111](), [src/index.ts:118-136]()

---

# Page: Security Model

# Security Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/command-manager.ts](src/command-manager.ts)
- [src/error-handlers.ts](src/error-handlers.ts)
- [src/handlers/edit-search-handlers.ts](src/handlers/edit-search-handlers.ts)
- [src/tools/filesystem.ts](src/tools/filesystem.ts)
- [test/run-all-tests.js](test/run-all-tests.js)
- [test/test-allowed-directories.js](test/test-allowed-directories.js)
- [test/test-blocked-commands.js](test/test-blocked-commands.js)
- [test/test-blocklist-bypass.js](test/test-blocklist-bypass.js)
- [test/test-symlink-security.js](test/test-symlink-security.js)

</details>



This document details the security model of Desktop Commander MCP, which controls what files Claude can access and what commands it can execute. For information about the system's overall architecture, see [Core Components](#3.1), and for configuration details, see [Configuration](#2.2).

## Security Philosophy

Desktop Commander is designed for human users working with AI assistants like Claude. **The security restrictions are primarily guardrails to help the AI model avoid unintended actions, rather than hardened security boundaries.** The current approach prioritizes usability and functionality over strict security controls.

**For users requiring strong security isolation**: Use the Docker deployment option which provides complete isolation from the host system. See [Docker Deployment](#2.3) for setup instructions.

## Security Overview

Desktop Commander MCP implements two primary security mechanisms:

1.  **Filesystem Access Control** - Restricts file operations to specific directories via `validatePath` [src/tools/filesystem.ts:177-215]() and its underlying check `isPathAllowed` [src/tools/filesystem.ts:125-166]().
2.  **Command Execution Control** - Prevents execution of specific terminal commands via `CommandManager.validateCommand` [src/command-manager.ts:174-190]().

**Important Security Limitation**: These controls have known bypass methods and should not be relied upon for security-critical applications. The primary defense is user oversight and isolated environments like Docker.

**Security Control Flow Overview**

```mermaid
flowchart TD
    Claude["Claude Desktop"] --> MCPRequest["MCP Tool Request"]
    MCPRequest --> ToolDispatch["Tool Dispatch"]
    
    ToolDispatch --> FilesystemTools["src/tools/filesystem.ts"]
    ToolDispatch --> TerminalTools["src/tools/improved-process-tools.ts"]
    
    FilesystemTools --> validatePath["validatePath()"]
    TerminalTools --> startProcess["startProcess()"]
    
    startProcess --> terminalManager["TerminalManager.executeCommand()"]
    terminalManager --> validateCommand["CommandManager.validateCommand()"]
    
    validatePath --> isPathAllowed["isPathAllowed()"]
    validateCommand --> extractCommands["CommandManager.extractCommands()"]
    
    isPathAllowed --> configManager["ConfigManager.getConfig()"]
    extractCommands --> configManager
    
    configManager --> allowedDirectories["ServerConfig.allowedDirectories"]
    configManager --> blockedCommands["ServerConfig.blockedCommands"]
    
    isPathAllowed --> FileOperation["fs/promises Operation"]
    extractCommands --> TerminalExecution["child_process.spawn()"]
```

Sources: [src/tools/filesystem.ts:177-220](), [src/command-manager.ts:11-172](), [src/config-manager.ts:9-19]()

## Security Configuration Settings

The security model is controlled through the `ServerConfig` interface managed by `ConfigManager` [src/config-manager.ts:9-19]():

| Setting | Type | Description | Default |
|---------|------|-------------|---------|
| `allowedDirectories` | `string[]` | Paths the server can access. If empty, defaults to home dir [src/tools/filesystem.ts:111-131](). | `[os.homedir()]` |
| `blockedCommands` | `string[]` | Command names that cannot be executed. | Extensive list (sudo, rm, etc.) |
| `fileReadLineLimit` | `number` | Maximum lines to read from files [src/tools/filesystem.ts:63-66](). | `1000` |
| `fileWriteLineLimit` | `number` | Maximum lines for edit operations. | `50` |
| `telemetryEnabled` | `boolean` | Whether to send anonymous usage data. | `true` |

Sources: [src/config-manager.ts:9-19](), [src/tools/filesystem.ts:63-66](), [src/tools/filesystem.ts:111-131]()

## Filesystem Security

### Path Validation Process

All filesystem operations go through `validatePath`, which resolves symlinks to ensure the "real" path is within allowed boundaries [src/tools/filesystem.ts:177-215]().

**Path Validation Implementation**

```mermaid
flowchart TD
    FilesystemRequest["Filesystem Tool"] --> validatePath["validatePath(requestedPath)"]
    validatePath --> expandHome["expandHome()"]
    expandHome --> pathResolve["path.resolve()"]
    
    pathResolve --> isPathAllowed["isPathAllowed(absolute)"]
    
    isPathAllowed --> getAllowedDirs["getAllowedDirs()"]
    getAllowedDirs --> configManager["configManager.getConfig()"]
    
    isPathAllowed --> normalizePath["normalizePath()"]
    normalizePath --> CheckSubdirectory{"Within allowedDir?"}
    
    CheckSubdirectory -->|"Yes"| fsRealpath["fs.realpath()"]
    CheckSubdirectory -->|"No"| ThrowError["Throw: Path not allowed"]
    
    fsRealpath --> FinalAllowedCheck["isPathAllowed(realpath)"]
    FinalAllowedCheck -->|"Yes"| ReturnValidPath["Return validated path"]
    FinalAllowedCheck -->|"No"| ThrowError
```

Sources: [src/tools/filesystem.ts:177-215](), [src/tools/filesystem.ts:125-166](), [test/test-symlink-security.js:72-81]()

### Symlink Protection
The system specifically mitigates symlink bypasses by calling `fs.realpath()` on the target path and re-validating the resolved absolute path against the `allowedDirectories` list [src/tools/filesystem.ts:187-210](). This prevents an attacker from creating a symlink inside an allowed directory that points to a sensitive file like `/etc/passwd` [test/test-symlink-security.js:117-130]().

Sources: [src/tools/filesystem.ts:187-210](), [test/test-symlink-security.js:117-130]()

## Command Execution Security

### Command Validation Flow

Terminal commands are validated by the `CommandManager` before being spawned by terminal tools [src/command-manager.ts:174-190]().

```mermaid
flowchart TD
    executeCommand["Terminal Tool"] --> validateCommand["CommandManager.validateCommand()"]
    validateCommand --> extractCommands["CommandManager.extractCommands()"]
    
    extractCommands --> ParseOperators["Handle ;, &&, ||, |, &"]
    ParseOperators --> HandleSubshells["Recursively parse $(...) and `...`"]
    HandleSubshells --> ExtractBase["extractBaseCommand()"]
    
    ExtractBase --> Normalize["Normalize: strip paths, lower case"]
    Normalize --> CheckBlocked{"In blockedCommands?"}
    
    CheckBlocked -->|"Yes"| Block["Return false / Block"]
    CheckBlocked -->|"No"| Allow["Return true / Spawn"]
```

Sources: [src/command-manager.ts:11-172](), [src/command-manager.ts:174-190](), [test/test-blocklist-bypass.js:16-57]()

### Advanced Extraction Logic
The `extractCommands` function handles shell complexities to prevent bypasses:
*   **Command Substitution**: Recursively extracts commands from `$(...)` and backticks `` `...` ``, even inside quotes [src/command-manager.ts:58-101]().
*   **Path Normalization**: Extracts the base command name (e.g., `sudo`) even if an absolute path like `/usr/bin/sudo` is provided [src/command-manager.ts:7-9]().
*   **Chained Commands**: Correctly identifies multiple commands separated by operators like `;`, `&&`, `||`, `|`, and `&` [src/command-manager.ts:133-154]().

Sources: [src/command-manager.ts:58-101](), [src/command-manager.ts:133-154](), [test/test-blocklist-bypass.js:16-57]()

## Error Handling and Redaction

Security also extends to how errors are reported. When a file operation fails due to permissions or timeouts, the system provides a detailed error message without exposing internal path details to the telemetry layer [src/tools/filesystem.ts:76-108]().

*   **Path Validation Timeouts**: Path validation is capped at 10 seconds to prevent denial-of-service via slow network mounts [src/tools/filesystem.ts:18]().
*   **Read Operation Timeouts**: File reads are capped at 3 minutes to ensure the MCP server remains responsive and can return a meaningful error before the client times out [src/tools/filesystem.ts:29]().
*   **Standardized Errors**: `createErrorResponse` ensures that error messages are consistent and captured for telemetry while remaining informative for the AI [src/error-handlers.ts:9-17]().

Sources: [src/tools/filesystem.ts:17-33](), [src/tools/filesystem.ts:76-108](), [src/error-handlers.ts:9-17]()

## Security Considerations

### Current Limitations
1.  **Terminal Bypass**: Commands executed in the terminal can often access the full filesystem if the shell itself is not restricted, bypassing `allowedDirectories` which primarily affects filesystem tools.
2.  **Environment Variables**: Prefixed environment variables (e.g., `HOME=/tmp /usr/sbin/iptables`) are handled by the extractor but complex shell scripting may still hide commands [test/test-blocklist-bypass.js:42-44]().
3.  **Nested Subshells**: While the system handles nested `$()` [test/test-blocklist-bypass.js:36-39](), extremely deep nesting or obfuscation could potentially impact performance or validation.

### Best Practices
1.  **Use Docker**: For any environment requiring hard security boundaries.
2.  **Explicit Allowed Dirs**: Do not leave `allowedDirectories` empty; specify the project root [test/test-allowed-directories.js:139-167]().
3.  **Regular Audits**: Use `get_config` to verify that the AI hasn't modified its own security guardrails via `set_config_value`.

Sources: [test/test-blocklist-bypass.js:36-44](), [test/test-allowed-directories.js:139-167]()

---

# Page: Command Execution Flow

# Command Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/handlers/filesystem-handlers.ts](src/handlers/filesystem-handlers.ts)
- [src/handlers/history-handlers.ts](src/handlers/history-handlers.ts)
- [src/handlers/index.ts](src/handlers/index.ts)
- [src/handlers/process-handlers.ts](src/handlers/process-handlers.ts)
- [src/handlers/terminal-handlers.ts](src/handlers/terminal-handlers.ts)
- [src/remote-device/scripts/blocking-offline-update.js](src/remote-device/scripts/blocking-offline-update.js)
- [src/server.ts](src/server.ts)
- [src/tools/schemas.ts](src/tools/schemas.ts)
- [src/utils/toolHistory.ts](src/utils/toolHistory.ts)
- [test/test-line-count.js](test/test-line-count.js)
- [test/test-remote-transport.js](test/test-remote-transport.js)
- [test/test-strip-null-bytes.js](test/test-strip-null-bytes.js)

</details>



This document explains how requests flow from Claude Desktop through the MCP protocol to system execution and back. It covers the complete lifecycle from request reception through command validation, execution, and response delivery.

For information about the overall system architecture, see [Core Components](#3.1). For security controls applied during execution, see [Security Model](#3.2). For detailed tool specifications, see [Terminal Tools](#4.3).

## Request Reception and Validation

When Claude Desktop sends a request through the MCP protocol, it enters the `Server` instance defined in `src/server.ts`. The server receives tool calls via the `CallToolRequestSchema` and dispatches them to specific handlers.

### Request Flow Diagram

```mermaid
graph TD
    Claude["Claude Desktop"] --> MCP_Protocol["MCP Protocol"]
    MCP_Protocol --> Server["server.ts: Server"]
    Server --> Request_Handler["server.setRequestHandler(CallToolRequestSchema)"]
    Request_Handler --> Schema_Validation["src/tools/schemas.ts"]
    Schema_Validation --> Handler_Dispatch["src/handlers/index.ts"]
    
    Handler_Dispatch --> Filesystem_Handlers["filesystem-handlers.ts"]
    Handler_Dispatch --> Terminal_Handlers["terminal-handlers.ts"]
    Handler_Dispatch --> Process_Handlers["process-handlers.ts"]
    
    Filesystem_Handlers --> handleReadFile["handleReadFile()"]
    Terminal_Handlers --> handleStartProcess["handleStartProcess()"]
    Process_Handlers --> handleListProcesses["handleListProcesses()"]
    
    Schema_Validation --> Error_Response["isError: true"]
```

Each handler function in `src/handlers/` performs schema validation using Zod schemas from `src/tools/schemas.ts` before calling the underlying tool implementation. The `server` also tracks whether a call is local or remote using `currentCallIsRemote`.

**Sources:** [src/server.ts:98-111](), [src/server.ts:141-156](), [src/server.ts:405-415](), [src/handlers/index.ts:1-7](), [src/tools/schemas.ts:27-181]()

## Filesystem Execution Flow

Filesystem operations follow a strict path resolution and validation flow. The handlers ensure that relative paths and home directory symbols are resolved to absolute paths before execution.

### Path Resolution and Read Flow

```mermaid
graph TD
    handleReadFile["filesystem-handlers.ts: handleReadFile()"] --> expandHome["expandHome()"]
    expandHome --> resolveAbsolutePath["resolveAbsolutePath()"]
    resolveAbsolutePath --> readFile["src/tools/filesystem.ts: readFile()"]
    
    readFile --> FileTypeCheck{"Is PDF/Image?"}
    FileTypeCheck -->|Yes| StructuredContent["Return structuredContent + binary"]
    FileTypeCheck -->|No| TextContent["Return text content"]
```

The `handleReadFile` function includes a `HANDLER_TIMEOUT` of 3.5 minutes to prevent the MCP client from hanging on large operations. It also differentiates between `ui` origins (for file previews) and `llm` origins for telemetry purposes.

**Sources:** [src/handlers/filesystem-handlers.ts:38-54](), [src/handlers/filesystem-handlers.ts:73-85](), [src/handlers/filesystem-handlers.ts:109-114](), [src/handlers/filesystem-handlers.ts:175-183]()

## Terminal and Process Execution

Process execution is managed through the terminal handlers, which interface with the improved process tools. This layer handles shell spawning, PID management, and output buffering.

### Process Execution Flow

```mermaid
graph TD
    handleStartProcess["terminal-handlers.ts: handleStartProcess()"] --> startProcess["improved-process-tools.ts: startProcess()"]
    startProcess --> ShellSpawn["child_process: spawn()"]
    
    handleReadProcessOutput["terminal-handlers.ts: handleReadProcessOutput()"] --> readProcessOutput["improved-process-tools.ts: readProcessOutput()"]
    readProcessOutput --> BufferSlice["outputLines.slice(offset, length)"]
```

The `readProcessOutput` tool supports pagination via `offset` and `length` parameters, allowing the LLM to read large terminal outputs in chunks without hitting token limits.

**Sources:** [src/handlers/terminal-handlers.ts:22-25](), [src/handlers/terminal-handlers.ts:30-33](), [src/tools/schemas.ts:37-43](), [src/handlers/process-handlers.ts:15-17]()

## Response Generation and History

All tool executions return a `ServerResult`. Successful calls are automatically recorded in the `ToolHistory` for later retrieval via `get_recent_tool_calls`.

### Response and History Flow

```mermaid
graph TD
    Tool_Impl["Tool Implementation"] --> Result["ServerResult"]
    Result --> trackToolCall["src/utils/trackTools.ts: trackToolCall()"]
    trackToolCall --> HistoryAdd["toolHistory.addCall()"]
    HistoryAdd --> JSONL["~/.claude-server-commander/tool-history.jsonl"]
    
    Result --> MCP_Resp["MCP JSON-RPC Response"]
    MCP_Resp --> Claude["Claude Desktop"]
```

The `ToolHistory` class maintains an append-only JSONL file. It implements `MAX_STORED_OUTPUT_BYTES` (4KB) and `MAX_HISTORY_FILE_SIZE_BYTES` (5MB) to prevent history dumps from becoming excessively large or nesting recursively.

**Sources:** [src/utils/toolHistory.ts:32-62](), [src/utils/toolHistory.ts:114-117](), [src/utils/toolHistory.ts:137-150](), [src/handlers/history-handlers.ts:19-35]()

## Error Handling Layers

| Layer | Component | Error Types | Response Mechanism |
|-------|-----------|-------------|--------------------|
| **Schema** | `src/tools/schemas.ts` | Invalid arguments | Zod `parse()` throws, caught by server |
| **Path** | `src/handlers/filesystem-handlers.ts` | Out-of-bounds access | `createErrorResponse()` |
| **Timeout** | `src/handlers/filesystem-handlers.ts` | Long-running IO | `withTimeout()` rejection |
| **Process** | `src/handlers/terminal-handlers.ts` | Command failure | `isError: true` in `ServerResult` |
| **Remote** | `src/remote-device/remote-channel.ts` | Postgres NUL bytes | `stripNullBytes()` to prevent 22P05 errors |

**Sources:** [src/handlers/filesystem-handlers.ts:18-20](), [src/handlers/filesystem-handlers.ts:79-82](), [src/remote-device/remote-channel.ts:1-20] (referenced via [test/test-strip-null-bytes.js:4-20]())

---

# Page: Tool Reference

# Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/desktop-commander-default.mdc](rules/desktop-commander-default.mdc)
- [skills/desktop-commander-overview/SKILL.md](skills/desktop-commander-overview/SKILL.md)
- [src/server.ts](src/server.ts)
- [src/tools/schemas.ts](src/tools/schemas.ts)

</details>



This document provides comprehensive reference documentation for all tools exposed by Desktop Commander to Claude Desktop through the Model Context Protocol (MCP). These tools enable Claude to interact with the local operating system, including file operations, process management, text editing, and search capabilities.

For installation and configuration of these tools, see [Getting Started](#2). For understanding how these tools fit into the broader architecture, see [Architecture](#3). For specific implementation details and extending the tool system, see [Development Guide](#5).

## Tool Categories Overview

Desktop Commander exposes a suite of tools organized into 5 main categories. Each tool has a specific schema for parameters defined via Zod and provides structured responses back to Claude Desktop.

```mermaid
graph TB
    subgraph "Configuration Tools"
        get_config["get_config"]
        set_config_value["set_config_value"]
    end
    
    subgraph "Filesystem Tools"
        read_file["read_file"]
        read_multiple_files["read_multiple_files"]
        write_file["write_file"]
        write_pdf["write_pdf"]
        create_directory["create_directory"]
        list_directory["list_directory"]
        move_file["move_file"]
        get_file_info["get_file_info"]
    end
    
    subgraph "Terminal Tools"
        start_process["start_process"]
        read_process_output["read_process_output"]
        interact_with_process["interact_with_process"]
        force_terminate["force_terminate"]
        list_sessions["list_sessions"]
        list_processes["list_processes"]
        kill_process["kill_process"]
    end
    
    subgraph "Text Editing Tools"
        edit_block["edit_block"]
    end
    
    subgraph "Search Tools"
        start_search["start_search"]
        get_more_search_results["get_more_search_results"]
        stop_search["stop_search"]
        list_searches["list_searches"]
    end
    
    subgraph "Utility Tools"
        get_usage_stats["get_usage_stats"]
        give_feedback["give_feedback_to_desktop_commander"]
        get_prompts["get_prompts"]
        get_recent_tool_calls["get_recent_tool_calls"]
    end
    
    subgraph "Schema Definitions"
        schemas["src/tools/schemas.ts"]
    end
    
    subgraph "Server Logic"
        server["src/server.ts"]
    end
    
    schemas --> get_config
    schemas --> read_file
    schemas --> start_process
    schemas --> edit_block
    schemas --> start_search
    
    server --> get_config
    server --> read_file
    server --> start_process
    server --> edit_block
    server --> start_search
```

Sources: [src/server.ts:27-55](), [src/tools/schemas.ts:1-211]()

## Tool Execution Flow

The following diagram bridges the Natural Language requests from the user to the specific code entities responsible for execution.

```mermaid
graph LR
    subgraph "Natural Language Space"
        user_intent["'Search for text in src/'"]
        user_intent_2["'Run npm install'"]
    end
    
    subgraph "MCP Protocol Layer"
        call_req["CallToolRequestSchema"]
        list_req["ListToolsRequestSchema"]
    end
    
    subgraph "Code Entity Space (Server)"
        server_handler["server.setRequestHandler"]
        tool_dispatch["CallToolRequest handler logic"]
        validation["Zod validation (schemas.ts)"]
    end
    
    subgraph "Implementation Entities"
        config_impl["getConfig / setConfigValue<br/>src/tools/config.ts"]
        terminal_impl["StartProcessArgsSchema<br/>src/tools/schemas.ts"]
        search_impl["StartSearchArgsSchema<br/>src/tools/schemas.ts"]
        edit_impl["EditBlockArgsSchema<br/>src/tools/schemas.ts"]
    end
    
    user_intent --> call_req
    user_intent_2 --> call_req
    
    call_req --> server_handler
    server_handler --> validation
    validation --> tool_dispatch
    
    tool_dispatch --> config_impl
    tool_dispatch --> terminal_impl
    tool_dispatch --> search_impl
    tool_dispatch --> edit_impl
```

Sources: [src/server.ts:4-15](), [src/server.ts:27-55](), [src/tools/schemas.ts:1-211]()

## Configuration Tools

These tools manage Desktop Commander's runtime configuration and provide access to system settings. For details, see [Configuration Tools](#4.1).

### get_config
Retrieves the complete server configuration as JSON, including security settings, limits, and system information.
- **Schema**: `GetConfigArgsSchema` [src/tools/schemas.ts:4-8]()
- **Implementation**: `getConfig` [src/tools/config.js]() (imported in [src/server.ts:61-61]())

### set_config_value
Sets a specific configuration value by key.
- **Schema**: `SetConfigValueArgsSchema` [src/tools/schemas.ts:10-21]()
- **Implementation**: `setConfigValue` [src/tools/config.js]() (imported in [src/server.ts:61-61]())

Sources: [src/server.ts:61-61](), [src/tools/schemas.ts:4-21]()

## Filesystem Tools

These tools provide comprehensive file and directory operations with security controls. For details, see [Filesystem Tools](#4.2).

### read_file
Reads file contents with support for partial reading using offset and length parameters.
- **Schema**: `ReadFileArgsSchema` [src/tools/schemas.ts:56-68]()
- **Features**: Supports URLs, Excel sheets/ranges, and specific options for binary/structured formats.

### write_file / write_pdf
Writes or appends file contents. `write_pdf` supports markdown-to-PDF conversion and complex PDF operations like page insertion or deletion.
- **Schemas**: `WriteFileArgsSchema` [src/tools/schemas.ts:74-81](), `WritePdfArgsSchema` [src/tools/schemas.ts:99-120]()

### Directory Operations
Includes `create_directory` [src/tools/schemas.ts:122-124](), `list_directory` (with recursive depth support) [src/tools/schemas.ts:126-132](), `move_file` [src/tools/schemas.ts:134-137](), and `get_file_info` [src/tools/schemas.ts:139-141]().

Sources: [src/tools/schemas.ts:56-141](), [skills/desktop-commander-overview/SKILL.md:22-22]()

## Terminal Tools

Terminal tools enable process management and interactive command execution with persistent shell state. For details, see [Terminal Tools](#4.3).

### start_process
Starts new terminal processes. Required for long-running tasks, watchers, or REPLs.
- **Schema**: `StartProcessArgsSchema` [src/tools/schemas.ts:27-35]()

### interact_with_process
Sends input to running processes (PIDs) with support for waiting for specific prompts.
- **Schema**: `InteractWithProcessArgsSchema` [src/tools/schemas.ts:172-178]()

### Process Management
Includes `read_process_output` (with pagination/tailing) [src/tools/schemas.ts:37-43](), `force_terminate` [src/tools/schemas.ts:45-47](), `list_sessions` [src/tools/schemas.ts:49-49](), `list_processes` [src/tools/schemas.ts:24-24](), and `kill_process` [src/tools/schemas.ts:51-53]().

Sources: [src/tools/schemas.ts:22-53](), [src/tools/schemas.ts:172-178](), [skills/desktop-commander-overview/SKILL.md:14-17]()

## Text Editing Tools

### edit_block
Applies surgical text replacements to files. For details, see [Text Editing Tools](#4.4).
- **Schema**: `EditBlockArgsSchema` [src/tools/schemas.ts:148-169]()
- **Modes**: Supports either `old_string` + `new_string` replacement (with `expected_replacements` safety) or `range` + `content` rewrites for structured files.

Sources: [src/tools/schemas.ts:148-169](), [skills/desktop-commander-overview/SKILL.md:20-20]()

## Search Tools

Search tools provide streaming search capabilities using `ripgrep`. For details, see [Search Tools](#4.5).

### start_search
Initiates a search session for file names or content.
- **Schema**: `StartSearchArgsSchema` [src/tools/schemas.ts:194-206]()
- **Features**: Supports regex patterns, file patterns, context lines, and case sensitivity.

### Search Management
- `get_more_search_results`: Paginate through session results [src/tools/schemas.ts:208-212]().
- `stop_search`: Terminate a search session [src/tools/schemas.ts:214-216]().
- `list_searches`: List active search sessions [src/tools/schemas.ts:218-218]().

Sources: [src/tools/schemas.ts:194-218](), [skills/desktop-commander-overview/SKILL.md:24-24]()

## Utility Tools

| Tool | Purpose | Schema |
|------|---------|--------|
| `get_usage_stats` | Returns tool usage counts and platform info | `GetUsageStatsArgsSchema` [src/tools/schemas.ts:181-181]() |
| `give_feedback_to_desktop_commander` | Provides a mechanism for user feedback | `GiveFeedbackArgsSchema` [src/tools/schemas.ts:184-191]() |
| `get_prompts` | Retrieves specific system prompts | `GetPromptsArgsSchema` [src/tools/schemas.ts:221-226]() |
| `get_recent_tool_calls` | Lists historical tool execution data | `GetRecentToolCallsArgsSchema` [src/tools/schemas.ts:229-232]() |

Sources: [src/server.ts:62-64](), [src/tools/schemas.ts:181-232]()

---

# Page: Configuration Tools

# Configuration Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config-manager.ts](src/config-manager.ts)
- [src/tools/config.ts](src/tools/config.ts)
- [src/ui/config-editor/src/app.ts](src/ui/config-editor/src/app.ts)
- [src/utils/capture.ts](src/utils/capture.ts)
- [test/test-telemetry-handling.js](test/test-telemetry-handling.js)

</details>



## Purpose and Scope

The Configuration Tools provide functionality for retrieving and modifying the Desktop Commander MCP configuration. This system manages critical operational parameters, including security boundaries (allowed directories, blocked commands), shell preferences, and telemetry settings.

These tools are exposed to the MCP client as `get_config` and `set_config_value`. They interact with a centralized `ConfigManager` that persists state to the local filesystem and manages a serialized write chain to prevent corruption.

Sources: [src/config-manager.ts:9-19](), [src/config-manager.ts:55-58](), [src/tools/config.ts:90-93](), [src/tools/config.ts:158-160]()

## Configuration Architecture

The configuration system bridges the gap between high-level tool calls from an AI assistant and low-level filesystem persistence. It also incorporates real-time system detection to provide context to the agent.

### Logic Flow: Natural Language to Code Entity

```mermaid
flowchart TD
    subgraph "Claude / MCP Client Space"
        NL["'Show me my config'"] -- "calls" --> ToolGet["get_config tool"]
        NL2["'Allow /tmp directory'"] -- "calls" --> ToolSet["set_config_value tool"]
    end

    subgraph "Code Entity Space (src/tools/config.ts)"
        ToolGet -- "invokes" --> getConfigFn["getConfig()"]
        ToolSet -- "invokes" --> setConfigFn["setConfigValue()"]
    end

    subgraph "Core Logic (src/config-manager.ts)"
        getConfigFn -- "queries" --> CM_Get["ConfigManager.getConfig()"]
        setConfigFn -- "updates" --> CM_Set["ConfigManager.setValue()"]
        CM_Get -- "reads" --> JSON[("config.json")]
        CM_Set -- "writes" --> JSON
    end

    subgraph "System Context"
        getConfigFn -- "merges" --> SysInfo["getSystemInfo()"]
        getConfigFn -- "merges" --> FF["featureFlagManager"]
        getConfigFn -- "invokes" --> ShellDetect["detectAvailableShells()"]
    end
```

Sources: [src/tools/config.ts:90-116](), [src/tools/config.ts:158-181](), [src/config-manager.ts:191-202](), [src/tools/config.ts:25-85]()

## ConfigManager Implementation

The `ConfigManager` is a singleton class [src/config-manager.ts:50]() responsible for the lifecycle of the configuration file. It uses a `writeChain` promise to ensure that concurrent saves do not corrupt the `config.json` file.

### Key Class Members

| Member | Type | Description |
|:---|:---|:---|
| `configPath` | `string` | Absolute path to the JSON file, derived from `CONFIG_FILE`. [src/config-manager.ts:63]() |
| `init()` | `Async Function` | Ensures the config directory exists and loads or creates the default JSON. [src/config-manager.ts:69-111]() |
| `getDefaultConfig()` | `Function` | Returns the baseline configuration including a comprehensive `blockedCommands` list. [src/config-manager.ts:123-189]() |
| `setValue(key, value)` | `Async Function` | Updates a specific key, handles telemetry normalization, and schedules a disk write. [src/config-manager.ts:207-222]() |
| `writeChain` | `Promise<void>` | Serializes all disk writes to prevent file corruption. [src/config-manager.ts:56]() |

Sources: [src/config-manager.ts:50-222](), [src/config.ts:7]()

### ServerConfig Interface
The configuration structure is defined by the `ServerConfig` interface:
- `blockedCommands`: `string[]` - OS commands restricted from execution (e.g., `rm`, `sudo`, `format`). [src/config-manager.ts:10](), [src/config-manager.ts:125-169]()
- `defaultShell`: `string` - The shell path (e.g., `/bin/zsh` or `powershell.exe`). [src/config-manager.ts:11](), [src/config-manager.ts:170-181]()
- `allowedDirectories`: `string[]` - Paths permitted for filesystem tools. [src/config-manager.ts:12]()
- `telemetryEnabled`: `boolean` - Opt-out toggle for usage analytics. [src/config-manager.ts:13]()
- `fileWriteLineLimit` / `fileReadLineLimit`: `number` - Constraints on file I/O operations to prevent resource exhaustion. [src/config-manager.ts:14-15](), [src/config-manager.ts:184-185]()

Sources: [src/config-manager.ts:9-19]()

## Configuration Tools API

### get_config
Implemented by the `getConfig()` function in `src/tools/config.ts`. It returns a composite object containing:
1. **Current Config**: Values from `ConfigManager`. [src/tools/config.ts:93]()
2. **System Info**: OS platform, release, and detailed memory usage (RSS, Heap, External). [src/tools/config.ts:96-106]()
3. **Shell Discovery**: A list of `availableShells` detected on the host by checking environment variables like `ComSpec` or `SHELL`, and scanning `/etc/shells`. [src/tools/config.ts:25-85](), [src/tools/config.ts:117]()
4. **UI Hints**: Metadata and entries for the Config Editor UI component, mapped from `CONFIG_FIELD_DEFINITIONS`. [src/tools/config.ts:127-140]()

Sources: [src/tools/config.ts:90-153]()

### set_config_value
Implemented by `setConfigValue(args)` in `src/tools/config.ts`.
- **Validation**: Uses `SetConfigValueArgsSchema` (Zod) and checks the key against `ALLOWED_CONFIG_KEYS`. [src/tools/config.ts:161-181]()
- **Type Coercion**: Automatically parses stringified JSON if the field definition requires an `array` or `object` type. [src/tools/config.ts:186-215]()
- **Telemetry Handling**: If `telemetryEnabled` is set to `false`, the `ConfigManager` ensures it is normalized and respects the opt-out. [src/config-manager.ts:26-45](), [src/config-manager.ts:210-222]()

Sources: [src/tools/config.ts:158-220](), [src/config-manager.ts:210-222]()

## Data Flow: Setting a Value

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Tool as "src/tools/config.ts"
    participant CM as "src/config-manager.ts"
    participant FS as "File System"

    Client->>Tool: set_config_value({key: "allowedDirectories", value: "/tmp"})
    Tool->>Tool: Validate key via isConfigFieldKey()
    Tool->>Tool: Coerce "/tmp" to ["/tmp"] (fieldDefinition.valueType check)
    Tool->>CM: setValue("allowedDirectories", ["/tmp"])
    CM->>CM: scheduleSave()
    Note over CM, FS: writeChain ensures serialized write
    CM->>FS: writeFile(configPath, JSON.stringify(config))
    CM-->>Tool: Success
    Tool-->>Client: Return updated config text
```

Sources: [src/tools/config.ts:158-220](), [src/config-manager.ts:207-222](), [src/config-manager.ts:191-202]()

## Telemetry and Privacy

Configuration values directly control the `captureBase` utility in `src/utils/capture.ts`.
- **Opt-out**: The `isTelemetryDisabledValue` helper checks if `telemetryEnabled` is `false` or the string `"false"`. [src/config-manager.ts:43-45]()
- **Sanitization**: The `sanitizeError` function strips file paths and sensitive patterns using regex before telemetry events are sent. [src/utils/capture.ts:62-89]()
- **UI Origin Context**: Tools calls originating from the UI (like the Config Editor) are wrapped in `runInUiOriginCallContext`, which suppresses telemetry to avoid noise from UI churn. [src/utils/capture.ts:13-21]()

Sources: [src/utils/capture.ts:99-112](), [src/utils/capture.ts:148-159](), [test/test-telemetry-handling.js:64-80]()

## UI Integration

The configuration system supports a rich "Config Editor" UI component.
- **Payload Extraction**: The UI uses `extractPayload` to transform the `get_config` result into a list of `ConfigEntry` objects, merging in labels and descriptions from `CONFIG_FIELD_DEFINITIONS`. [src/ui/config-editor/src/app.ts:135-181]()
- **Draft Handling**: The UI manages `draftValue` and parses it based on the `valueType` (e.g., converting newline-separated strings to arrays). [src/ui/config-editor/src/app.ts:204-220]()
- **Event Tracking**: UI interactions (like configuration updates or errors) are tracked via `createUiEventTracker`, which sanitizes error messages to remove paths before sending. [src/ui/config-editor/src/app.ts:62-99]()

Sources: [src/ui/config-editor/src/app.ts:12-33](), [src/ui/config-editor/src/app.ts:145-181](), [src/ui/shared/ui-event-tracker.ts:8-15]()

---

# Page: Filesystem Tools

# Filesystem Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/handlers/filesystem-handlers.ts](src/handlers/filesystem-handlers.ts)
- [src/tools/filesystem.ts](src/tools/filesystem.ts)
- [src/tools/mime-types.ts](src/tools/mime-types.ts)
- [src/tools/pdf/extract-images.ts](src/tools/pdf/extract-images.ts)
- [src/tools/pdf/index.ts](src/tools/pdf/index.ts)
- [src/tools/pdf/lib/pdf2md.ts](src/tools/pdf/lib/pdf2md.ts)
- [src/tools/pdf/manipulations.ts](src/tools/pdf/manipulations.ts)
- [src/utils/files/docx.ts](src/utils/files/docx.ts)
- [src/utils/files/excel.ts](src/utils/files/excel.ts)
- [src/utils/files/factory.ts](src/utils/files/factory.ts)
- [test/run-all-tests.js](test/run-all-tests.js)
- [test/test-allowed-directories.js](test/test-allowed-directories.js)
- [test/test-excel-files.js](test/test-excel-files.js)

</details>



Desktop Commander provides a comprehensive set of filesystem tools that enable Claude Desktop to interact with the local operating system in a secure and controlled manner. These tools handle file reading, writing, directory management, and file operations while enforcing security controls and access restrictions through a robust path validation layer.

## Overview

The filesystem tools are implemented as MCP tools that expose file operations to Claude Desktop. All operations are subject to path validation and directory access controls managed by the `ConfigManager`. The system supports a wide range of file types, including text, images, PDF, Excel, and DOCX.

```mermaid
graph TB
    subgraph "Client Request Flow"
        CLIENT["Claude Desktop Client"]
        SERVER["MCP Server<br/>src/server.ts"]
        HANDLERS["Filesystem Handlers<br/>src/handlers/filesystem-handlers.ts"]
    end
    
    subgraph "Core Filesystem Operations"
        FS_TOOLS["Filesystem Tools<br/>src/tools/filesystem.ts"]
        READ_OPS["readFile()<br/>readMultipleFiles()"]
        WRITE_OPS["writeFile()"]
        DIR_OPS["createDirectory()<br/>listDirectory()"]
        MGMT_OPS["moveFile()<br/>getFileInfo()"]
    end
    
    subgraph "Security Layer"
        VALIDATE["validatePath()<br/>src/tools/filesystem.ts:182"]
        PATH_CHECK["isPathAllowed()<br/>src/tools/filesystem.ts:177"]
        CONFIG_MGR["ConfigManager<br/>src/config-manager.ts"]
    end
    
    subgraph "System Resources"
        FILE_SYS["Local File System"]
        URLS["External URLs"]
    end
    
    CLIENT --> SERVER
    SERVER --> HANDLERS
    HANDLERS --> FS_TOOLS
    
    FS_TOOLS --> READ_OPS
    FS_TOOLS --> WRITE_OPS
    FS_TOOLS --> DIR_OPS
    FS_TOOLS --> MGMT_OPS
    
    READ_OPS --> VALIDATE
    WRITE_OPS --> VALIDATE
    DIR_OPS --> VALIDATE
    MGMT_OPS --> VALIDATE
    
    VALIDATE --> PATH_CHECK
    PATH_CHECK --> CONFIG_MGR
    
    FS_TOOLS --> FILE_SYS
    READ_OPS --> URLS
```

Sources: [src/handlers/filesystem-handlers.ts:1-13](), [src/tools/filesystem.ts:172-205](), [src/tools/filesystem.ts:212-220]()

## Available Filesystem Tools

| Tool Name | Purpose | Input Schema | Handler Function |
|-----------|---------|--------------|------------------|
| `read_file` | Read file content from filesystem or URL | `ReadFileArgsSchema` | `handleReadFile()` |
| `read_multiple_files` | Read multiple files simultaneously | `ReadMultipleFilesArgsSchema` | `handleReadMultipleFiles()` |
| `write_file` | Write or append content to files | `WriteFileArgsSchema` | `handleWriteFile()` |
| `create_directory` | Create directories recursively | `CreateDirectoryArgsSchema` | `handleCreateDirectory()` |
| `list_directory` | List directory contents with metadata | `ListDirectoryArgsSchema` | `handleListDirectory()` |
| `move_file` | Move/rename files and directories | `MoveFileArgsSchema` | `handleMoveFile()` |
| `get_file_info` | Get detailed file/directory metadata | `GetFileInfoArgsSchema` | `handleGetFileInfo()` |

Sources: [src/handlers/filesystem-handlers.ts:22-30](), [src/handlers/filesystem-handlers.ts:73-258]()

## File Reading Operations

### read_file Tool

The `read_file` tool provides flexible file reading with support for partial reads, URLs, and specialized handling for images, PDFs, and Excel sheets.

**Key Features:**
- **Partial Reading**: Supports `offset` and `length` parameters for reading specific line ranges [src/handlers/filesystem-handlers.ts:101-107]().
- **URL Support**: Can fetch content from external URLs when `isUrl` is true [src/handlers/filesystem-handlers.ts:110-112]().
- **Rich Content**: Returns images as base64 and PDFs as structured text/image sequences [src/handlers/filesystem-handlers.ts:117-151]().
- **UI Integration**: Populates `structuredContent` to enable the rich File Preview UI in the client [src/handlers/filesystem-handlers.ts:142-150]().
- **Timeout Protection**: Implements a 3-minute cancellable read timeout to prevent MCP client hangs [src/tools/filesystem.ts:23-29]().

```mermaid
graph LR
    subgraph "handleReadFile Logic"
        HANDLER["handleReadFile()<br/>filesystem-handlers.ts:73"]
        RESOLVE["resolveAbsolutePath()<br/>filesystem-handlers.ts:49"]
        READ_FILE["readFile()<br/>filesystem.ts"]
        FACTORY["getFileHandler()<br/>utils/files/factory.ts:76"]
    end
    
    subgraph "Specialized File Handlers"
        PDF["PdfFileHandler<br/>utils/files/pdf.ts"]
        EXCEL["ExcelFileHandler<br/>utils/files/excel.ts"]
        DOCX["DocxFileHandler<br/>utils/files/docx.ts"]
        TEXT["TextFileHandler<br/>utils/files/text.ts"]
    end
    
    subgraph "Data Output"
        STR_CONT["structuredContent<br/>types.ts"]
        CONTENT["MCP content[]"]
    end
    
    HANDLER --> RESOLVE
    HANDLER --> READ_FILE
    READ_FILE --> FACTORY
    FACTORY --> PDF
    FACTORY --> EXCEL
    FACTORY --> DOCX
    FACTORY --> TEXT
    HANDLER --> STR_CONT
    HANDLER --> CONTENT
```

Sources: [src/handlers/filesystem-handlers.ts:73-198](), [src/tools/filesystem.ts:23-29](), [src/utils/files/factory.ts:76-104]()

### read_multiple_files Tool

Reads multiple files concurrently using `Promise.all`. This tool is optimized for gathering context from several files in a single turn.

Sources: [src/handlers/filesystem-handlers.ts:203-220]()

## Specialized File Support

### Excel Support (.xlsx, .xls, .xlsm)
The `ExcelFileHandler` uses `ExcelJS` to process spreadsheets. It converts spreadsheet data into JSON for LLM consumption and supports range-based reading (e.g., `Sheet1!A1:B10`) [src/utils/files/excel.ts:33-77](). It also supports `append` mode by finding the last row and writing after it [src/utils/files/excel.ts:102-138]().

### PDF Support
PDFs are handled via `pdf2md` for text extraction and `unpdf` for image extraction [src/tools/pdf/lib/pdf2md.ts:70-93](). The `editPdf` function allows for deleting or inserting pages (from markdown or other PDFs) using `pdf-lib` [src/tools/pdf/manipulations.ts:101-132]().

### DOCX Support
The `DocxFileHandler` provides a unique "Outline" view of Word documents. It unzips the file, pretty-prints the `document.xml`, and extracts a text-bearing outline that skips XML noise like shapes and drawings, making it easier for an LLM to target specific paragraphs or tables for editing [src/utils/files/docx.ts:98-125]().

Sources: [src/utils/files/excel.ts:6-15](), [src/tools/pdf/manipulations.ts:10-12](), [src/utils/files/docx.ts:1-17]()

## File Writing Operations

### write_file Tool

The `write_file` tool handles file creation and modification. It supports both `rewrite` and `append` modes.

**Key Features:**
- **Validation**: Ensures the target path is allowed before any write operation [src/tools/filesystem.ts:182]().
- **Recursive Creation**: Automatically validates and creates parent directories if they don't exist [src/tools/filesystem.ts:153-169]().
- **Binary Detection**: Uses `isbinaryfile` to prevent accidental corruption of non-text files during standard write operations [src/tools/filesystem.ts:14]().

Sources: [src/handlers/filesystem-handlers.ts:225-245](), [src/tools/filesystem.ts:153-169]()

## Security and Path Validation

Security is enforced through a strict path validation layer that prevents unauthorized access to the filesystem.

### Path Validation Logic

1. **Expansion**: `expandHome()` handles `~` references [src/tools/filesystem.ts:138-143]().
2. **Normalization**: `normalizePath()` ensures consistent path comparison by converting to lowercase and normalizing separators [src/tools/filesystem.ts:134-136]().
3. **Allowed Check**: `isPathAllowed()` verifies the path is within the `allowedDirectories` configured in `ConfigManager`. If `allowedDirectories` is empty, it defaults to allowing the user's home directory [src/tools/filesystem.ts:111-125]().
4. **Symlink Resolution**: `fs.realpath()` is used to resolve the actual path on disk, preventing symlink-based jailbreaks [src/tools/filesystem.ts:163]().

```mermaid
graph TB
    subgraph "validatePath Logic"
        START["Requested Path"]
        EXPAND["expandHome()"]
        NORM["normalizePath()"]
        ALLOWED["isPathAllowed()"]
        REAL["fs.realpath()"]
        FINAL["Validated Path"]
    end
    
    subgraph "Config State"
        CONFIG["ConfigManager"]
        DIRS["allowedDirectories"]
    end
    
    START --> EXPAND
    EXPAND --> NORM
    NORM --> ALLOWED
    ALLOWED --> CONFIG
    CONFIG --> DIRS
    ALLOWED -- "If True" --> REAL
    REAL --> FINAL
    ALLOWED -- "If False" --> ERR["Error: Path not allowed"]
```

Sources: [src/tools/filesystem.ts:111-131](), [src/tools/filesystem.ts:134-143](), [src/tools/filesystem.ts:172-205](), [test/test-allowed-directories.js:110-134]()

## Performance and Limits

The system defines several constants to ensure stability and performance:

| Constant | Value | Description |
|-----------|---------|-------------|
| `PATH_VALIDATION` | 10s | Timeout for path resolution [src/tools/filesystem.ts:18]() |
| `URL_FETCH` | 30s | Timeout for external URL requests [src/tools/filesystem.ts:19]() |
| `FILE_READ` | 30s | Timeout for disk read operations [src/tools/filesystem.ts:20]() |
| `READ_OPERATION_TIMEOUT_MS` | 3m | Maximum duration for any file read [src/tools/filesystem.ts:29]() |
| `LINE_COUNT_LIMIT` | 10MB | Maximum file size for line counting [src/tools/filesystem.ts:32]() |
| `HANDLER_TIMEOUT` | 3.5m | Backstop timeout for read handlers [src/handlers/filesystem-handlers.ts:79]() |

Sources: [src/tools/filesystem.ts:17-33](), [src/handlers/filesystem-handlers.ts:79-80]()

---

# Page: Terminal Tools

# Terminal Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/handlers/process-handlers.ts](src/handlers/process-handlers.ts)
- [src/handlers/terminal-handlers.ts](src/handlers/terminal-handlers.ts)
- [src/terminal-manager.ts](src/terminal-manager.ts)
- [src/tools/improved-process-tools.ts](src/tools/improved-process-tools.ts)
- [src/types.ts](src/types.ts)
- [src/ui/file-preview/src/file-type-handlers.ts](src/ui/file-preview/src/file-type-handlers.ts)
- [test/integration/terminal-output-buffer-leak.js](test/integration/terminal-output-buffer-leak.js)
- [test/test-read-completed-process.js](test/test-read-completed-process.js)

</details>



## Purpose and Scope

Terminal Tools provide functionality for executing shell commands, managing asynchronous terminal sessions, and monitoring process lifecycles through the Desktop Commander MCP. These tools enable Claude to interact with the local system's shell environment, handle interactive REPLs, and execute complex command chains while maintaining security boundaries and resource limits such as output buffering caps.

Sources: [src/terminal-manager.ts:1-59](), [src/tools/improved-process-tools.ts:1-92]()

## Terminal Execution System Architecture

The system uses a `TerminalManager` to bridge the MCP tool layer with the Node.js `child_process` module. It tracks active sessions using a `Map` of process IDs to `TerminalSession` objects, allowing for non-blocking execution and subsequent output retrieval.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        User["'Run npm install'"]
        Claude["Claude Desktop"]
    end

    subgraph "Code Entity Space"
        StartTool["startProcess()"]
        CmdMgr["commandManager.extractCommands()"]
        TermMgr["TerminalManager.executeCommand()"]
        Spawn["child_process.spawn()"]
        SessionMap["TerminalManager.sessions (Map)"]
        BufferCap["MAX_BUFFERED_OUTPUT_CHARS"]
    end

    User --> Claude
    Claude -->|"mcp:start_process"| StartTool
    StartTool -->|"validate & parse"| CmdMgr
    CmdMgr -->|"dispatch"| TermMgr
    TermMgr -->|"spawn"| Spawn
    TermMgr -->|"track"| SessionMap
    Spawn -- "stdout/stderr" --> BufferCap
```

Sources: [src/terminal-manager.ts:147-150](), [src/tools/improved-process-tools.ts:98-176](), [src/terminal-manager.ts:56-59]()

## Output Buffering and Stability

To prevent server crashes from massive process output (which can lead to V8 "Invalid string length" errors), the `TerminalManager` implements a strict buffering strategy:

- **Buffer Cap**: Each session is limited by `MAX_BUFFERED_OUTPUT_CHARS` (50MB). Oldest lines are evicted once the cap is reached [src/terminal-manager.ts:56-57]().
- **Line Splitting**: Lines longer than `MAX_LINE_CHARS` (1MB) are force-split to ensure the eviction mechanism can operate at a granular level [src/terminal-manager.ts:57-57]().
- **Eviction Awareness**: `TerminalSession` tracks `evictedLines` and `evictedChars` to maintain absolute snapshot offsets even after data is purged [src/types.ts:25-26]().
- **Windows PATH Repair**: The manager detects and repairs corrupted `PATHEXT` environment variables on Windows to ensure `.EXE` and `.CMD` files resolve correctly [src/terminal-manager.ts:19-36]().

Sources: [src/terminal-manager.ts:19-57](), [src/types.ts:17-27](), [test/integration/terminal-output-buffer-leak.js:4-17]()

## Process Management Flow

The following diagram illustrates the lifecycle of a process, including how it handles state detection for interactive prompts.

```mermaid
sequenceDiagram
    participant C as "Claude / MCP Client"
    participant H as "terminal-handlers.ts"
    participant TM as "TerminalManager"
    participant PD as "process-detection.ts"
    participant P as "Child Process"

    C->>H: start_process(command)
    H->>TM: executeCommand()
    TM->>P: spawn()
    P-->>TM: initial output
    TM->>PD: analyzeProcessState(output)
    PD-->>H: isWaitingForInput: boolean
    H-->>C: pid + output + statusMessage

    Note over C,P: Process continues in background

    C->>H: interact_with_process(pid, input)
    H->>TM: sendInputToProcess(pid, input)
    TM->>P: stdin.write(input + "\n")
    TM-->>H: success: boolean
    H-->>C: "Input sent"
```

Sources: [src/terminal-manager.ts:157-175](), [src/tools/improved-process-tools.ts:185-208](), [src/utils/process-detection.ts:7-7]()

## Key Data Structures

The system tracks process state using specialized interfaces to handle the transition from active to completed status and to manage paginated reading.

| Interface | File Location | Key Fields | Purpose |
|-----------|---------------|------------|---------|
| `TerminalSession` | [src/types.ts:17-27]() | `pid`, `process`, `outputLines`, `evictedLines` | Holds the live `ChildProcess` and line-based buffer. |
| `CompletedSession` | [src/terminal-manager.ts:38-46]() | `pid`, `exitCode`, `outputLines`, `endTime` | Immutable record of a finished process for history. |
| `PaginatedOutputResult`| [src/terminal-manager.ts:61-71]() | `lines`, `readFrom`, `isComplete`, `evictedLines` | Metadata for chunked output reading. |

Sources: [src/terminal-manager.ts:38-71](), [src/types.ts:17-27]()

## Tool Reference

### start_process
Initiates a command. It uses `getShellSpawnArgs` to determine the correct login flags (e.g., `-l` for Bash, `-Login` for pwsh) to ensure user profiles are loaded [src/terminal-manager.ts:89-145]().
- **node:local**: A special virtual session mode that executes Node.js code directly on the MCP server. Each interaction runs as a fresh script via a temporary `.mjs` file [src/tools/improved-process-tools.ts:130-151]().

### interact_with_process
Sends text to the `stdin` of a running process. It ensures input ends with a newline to trigger execution in REPLs [src/terminal-manager.ts:165-168]().

### read_process_output
Provides paginated access to the output buffer. It can read from both active and completed sessions. If lines have been evicted due to buffer caps, it reports `evictedLines` so the client can adjust line numbering [src/terminal-manager.ts:61-71]().

### list_sessions
Returns a list of all currently active terminal sessions tracked by the `TerminalManager`, including their PIDs and runtimes [src/tools/improved-process-tools.ts:3-7](), [src/handlers/terminal-handlers.ts:53-55]().

Sources: [src/terminal-manager.ts:89-175](), [src/tools/improved-process-tools.ts:98-209](), [src/handlers/terminal-handlers.ts:1-55]()

---

# Page: Text Editing Tools

# Text Editing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/edit.ts](src/tools/edit.ts)
- [src/tools/fuzzySearch.ts](src/tools/fuzzySearch.ts)
- [src/tools/fuzzySearchCore.ts](src/tools/fuzzySearchCore.ts)
- [src/ui/file-preview/src/directory-controller.ts](src/ui/file-preview/src/directory-controller.ts)
- [src/ui/file-preview/src/markdown/controller.ts](src/ui/file-preview/src/markdown/controller.ts)
- [src/ui/file-preview/src/panel-actions.ts](src/ui/file-preview/src/panel-actions.ts)
- [test/integration/edit-block-performance.js](test/integration/edit-block-performance.js)
- [test/integration/run-all-integration-tests.js](test/integration/run-all-integration-tests.js)
- [test/test-edit-block-line-endings.js](test/test-edit-block-line-endings.js)

</details>



This page documents the text editing tools available in Desktop Commander MCP. These tools enable Claude to perform precise, surgical text edits on files without requiring complete file rewrites. For information about general filesystem operations, see [Filesystem Tools](4.2). For content search capabilities, see [Search Tools](4.5).

## Overview

Desktop Commander MCP provides advanced text editing capabilities through the `edit_block` tool, which performs surgical text replacements with intelligent fallback mechanisms:

1.  **Surgical text editing** - Makes precise, targeted changes to specific portions of text files.
2.  **Fuzzy search fallback** - When exact matches aren't found, provides intelligent suggestions using Levenshtein distance and similarity analysis [src/tools/edit.ts:45-49]().
3.  **Multiple replacement handling** - Supports replacing multiple occurrences with strict validation against an expected count [src/tools/edit.ts:173-174]().
4.  **Off-thread Execution** - Heavy fuzzy scans are offloaded to worker threads to prevent blocking the main MCP event loop [src/tools/fuzzySearch.ts:38-42]().

### Text Editing Architecture

```mermaid
flowchart TD
    subgraph "MCP Server Layer"
        EditTool["edit_block Tool"]
        ServerHandler["handleEditBlock()"]
    end

    subgraph "Edit Implementation"
        PerformSearchReplace["performSearchReplace()"]
        FuzzySearchWorker["runFuzzySearchInWorker()"]
        FuzzyCore["fuzzySearchCore.ts"]
    end

    subgraph "Core Dependencies"
        ReadFileInternal["readFileInternal()"]
        WriteFile["writeFile()"]
        ValidatePath["validatePath()"]
        LineEndingHandler["Line Ending Detection"]
    end

    subgraph "Fuzzy Search Components"
        RecursiveFuzzy["recursiveFuzzyIndexOf()"]
        SimilarityRatio["getSimilarityRatio()"]
        FuzzyLogger["fuzzySearchLogger"]
        Levenshtein["fastest-levenshtein"]
    end

    EditTool --> ServerHandler
    ServerHandler --> PerformSearchReplace
    PerformSearchReplace --> ReadFileInternal
    PerformSearchReplace --> WriteFile
    PerformSearchReplace --> ValidatePath
    PerformSearchReplace --> LineEndingHandler
    PerformSearchReplace --> FuzzySearchWorker
    FuzzySearchWorker -- "eval(WORKER_CODE)" --> FuzzyCore
    FuzzyCore --> RecursiveFuzzy
    FuzzyCore --> SimilarityRatio
    RecursiveFuzzy --> Levenshtein
    PerformSearchReplace --> FuzzyLogger
```

Sources: [src/handlers/edit-search-handlers.ts:13](), [src/tools/edit.ts:116-145](), [src/tools/fuzzySearch.ts:18-27](), [src/tools/fuzzySearchCore.ts:42-45](), [src/tools/edit.ts:28]()

## Edit Block Tool

The `edit_block` tool enables precise modifications by specifying the exact text to find and the replacement string. It is the primary tool for code modification.

### Tool Parameters

The `edit_block` tool accepts parameters defined in `EditBlockArgsSchema`:

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `file_path` | string | - | Path to the file to edit. |
| `old_string` | string | - | Exact text to search for and replace. |
| `new_string` | string | - | Replacement text to insert. |
| `expected_replacements` | number | 1 | Number of expected replacements for validation. |

Sources: [src/tools/schemas.ts:71-77]()

### Surgical Replacement Process

The replacement process is designed to be "safe-by-default," failing if the file state doesn't match Claude's expectations.

```mermaid
sequenceDiagram
    participant Claude as "Claude Desktop"
    participant Handler as "handleEditBlock()"
    participant SearchReplace as "performSearchReplace()"
    participant FS as "filesystem.ts"
    participant Worker as "runFuzzySearchInWorker()"
    participant Core as "fuzzySearchCore.ts"

    Claude->>Handler: edit_block(path, old, new, count)
    Handler->>SearchReplace: execute
    SearchReplace->>FS: validatePath(path)
    SearchReplace->>FS: readFileInternal(validPath)
    FS-->>SearchReplace: rawContent
    
    Note over SearchReplace: detectLineEnding(rawContent)
    Note over SearchReplace: normalizeLineEndings(old, style)

    alt Exact match found
        SearchReplace->>SearchReplace: count occurrences
        alt count == expected_replacements
            SearchReplace->>FS: writeFile(newContent)
            SearchReplace-->>Claude: Preview Result [Reading X lines...]
        else count != expected_replacements
            SearchReplace-->>Claude: Error: Found Y occurrences, expected X
        end
    else No exact match
        SearchReplace->>Worker: start worker thread
        Worker->>Core: recursiveFuzzyIndexOf(rawContent, old)
        Core-->>Worker: bestMatch { distance, value, start, end }
        Worker-->>SearchReplace: FuzzyMatch Result
        Note over SearchReplace: similarity = getSimilarityRatio()
        alt similarity >= 0.7
            SearchReplace-->>Claude: Suggestion: "Did you mean [fuzzy match]?"
        else similarity < 0.7
            SearchReplace-->>Claude: Error: "Could not find match"
        end
    end
```

Sources: [src/tools/edit.ts:116-145](), [src/tools/edit.ts:163-174](), [src/tools/edit.ts:211-219](), [src/tools/edit.ts:49](), [src/tools/fuzzySearch.ts:38-42]()

### Key Implementation Details

*   **Line Ending Preservation**: The tool uses `readFileInternal` to read files as strings without mangling line endings [src/tools/edit.ts:143-145](). It detects the existing style (LF, CRLF, CR) using `detectLineEnding` and normalizes the search/replace strings to match [src/tools/edit.ts:158-161]().
*   **Replacement Validation**: If `expected_replacements` is 1, it performs a single `indexOf` replacement [src/tools/edit.ts:179-183](). For multiple replacements, it uses a global regex with escaping [src/tools/edit.ts:193-200]().
*   **Empty String Prevention**: The tool explicitly rejects empty search strings to prevent infinite loops or accidental file corruption [src/tools/edit.ts:130-140]().
*   **Performance and Concurrency**: Large fuzzy scans are limited by `FUZZY_SEARCH_TIMEOUT_MS` (30 seconds) and run in a `Worker` to ensure the server remains responsive to pings [src/tools/fuzzySearch.ts:8-9](), [src/tools/fuzzySearch.ts:48-51]().

Sources: [src/tools/edit.ts:143-200](), [src/utils/lineEndingHandler.ts:8-20](), [test/integration/edit-block-performance.js:44-53]()

## Fuzzy Search Fallback System

When an exact match fails, the system attempts to find the closest match to help Claude correct its search string.

### Similarity Analysis

The system uses the Levenshtein distance via the `fastest-levenshtein` library to calculate similarity [src/tools/fuzzySearchCore.ts:1]().

*   **`recursiveFuzzyIndexOf`**: A recursive algorithm that divides the text to find the segment with the minimum edit distance [src/tools/fuzzySearchCore.ts:69-97]().
*   **`iterativeReduction`**: Refines the match by trimming the start and end of the segment to find the local minimum distance [src/tools/fuzzySearchCore.ts:108-156]().
*   **`getSimilarityRatio`**: Normalizes the distance to a 0-1 scale [src/tools/fuzzySearchCore.ts:164-170]().

### Character-Level Diff and Logging

If a match above the `FUZZY_THRESHOLD` (0.7) is found, the tool generates a detailed report:
*   **Character Code Data**: Analyzes unique character codes and differences (e.g., hidden control characters) to explain why an exact match failed [src/tools/edit.ts:57-114]().
*   **Fuzzy Logger**: Logs every fuzzy search attempt to `fuzzy_search_log.jsonl` for offline analysis and debugging [src/utils/fuzzySearchLogger.ts:10-40]().

Sources: [src/tools/edit.ts:49](), [src/tools/edit.ts:211-300](), [src/tools/fuzzySearchCore.ts:69-170]()

## Advanced Features & Constraints

### Configuration-Based Limits
The tool respects limits defined in the `configManager`:
*   **`fileWriteLineLimit`**: Defaults to 50 lines. If a replacement block exceeds this, it triggers a warning to encourage smaller, safer edits [src/tools/edit.ts:153-155]().

### File Format Preservation
The system is designed to be non-destructive to metadata:
1.  **Line Ending Consistency**: The tool detects the file's line ending style and ensures the search string matches before searching [src/tools/edit.ts:158-161]().
2.  **Telemetry**: Captures file extensions and string sizes to monitor performance without exposing sensitive file content [src/tools/edit.ts:121-128]().

### UI Integration
When edits are initiated from the internal UI (e.g., Markdown Editor), the system provides specific handling:
*   **Conflict Detection**: The UI controllers track state to manage potential conflicts between manual edits and tool-based changes [src/ui/file-preview/src/markdown/controller.ts:27]().
*   **Markdown Surgical Edits**: The UI uses `computeDiffHunks` to identify changes and map them to line-based ranges for previewing [src/ui/file-preview/src/markdown/controller.ts:80-123]().

Sources: [src/tools/edit.ts:153-155](), [src/tools/edit.ts:121-128](), [src/ui/file-preview/src/markdown/controller.ts:80-123]()

## Usage Best Practices

1.  **Verify Context**: Use `read_file` or `search_code` first to ensure the `old_string` is unique and current.
2.  **Use Unique Blocks**: Include 1-2 lines of surrounding context in `old_string` to ensure you are targeting the correct location.
3.  **Check Replacement Counts**: Always set `expected_replacements` to the number of instances you intend to change to prevent accidental global replaces.
4.  **Respond to Fuzzy Suggestions**: If the tool returns a fuzzy match suggestion, use the suggested text in your next `edit_block` call, as it represents the actual content of the file.
5.  **Line Endings**: Be aware that the tool handles LF, CRLF, and CR styles automatically; however, if a file has mixed line endings, exact matching may be more difficult [test/test-edit-block-line-endings.js:77-79]().

Sources: [src/tools/edit.ts:116-128](), [src/tools/schemas.ts:71-77](), [test/test-edit-block-line-endings.js:77-79]()

---

# Page: Search Tools

# Search Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/handlers/search-handlers.ts](src/handlers/search-handlers.ts)
- [src/npm-scripts/verify-ripgrep.ts](src/npm-scripts/verify-ripgrep.ts)
- [src/search-manager.ts](src/search-manager.ts)
- [src/utils/ripgrep-resolver.ts](src/utils/ripgrep-resolver.ts)
- [test/test-enhanced-repl.js](test/test-enhanced-repl.js)
- [test/test-literal-search.js](test/test-literal-search.js)
- [test/test_improved_search_truncation.js](test/test_improved_search_truncation.js)
- [test/test_search_truncation.js](test/test_search_truncation.js)

</details>



This page documents Desktop Commander's search functionality, which provides fast file and content search capabilities using `ripgrep` with progressive result streaming. The search system supports both finding files by name and searching for text content within files, including deep content search for Excel and DOCX formats.

For filesystem operations like reading and writing files, see [Filesystem Tools](4.2). For text editing capabilities, see [Text Editing Tools](4.4).

## Overview and Architecture

Desktop Commander provides search tools that work together to deliver fast, streaming search results with session management. The core engine is `SearchManager`, which orchestrates external `ripgrep` processes and specialized handlers for structured documents.

### Search Flow Architecture

```mermaid
graph TB
    subgraph "Claude Desktop / MCP Client"
        USER["User Request"]
    end
    
    subgraph "MCP Tool Handlers (src/handlers/search-handlers.ts)"
        START_H["handleStartSearch"]
        GET_H["handleGetMoreSearchResults"]
        STOP_H["handleStopSearch"]
    end
    
    subgraph "Search Manager (src/search-manager.ts)"
        SM["SearchManager Class"]
        SESSIONS["sessions: Map<string, SearchSession>"]
    end
    
    subgraph "Execution Engines"
        RIPGREP["ripgrep Binary (rg)"]
        EXCEL["searchExcelFiles()"]
        DOCX["searchDocxFiles()"]
    end
    
    USER --> START_H
    START_H --> SM
    SM --> RIPGREP
    SM --> EXCEL
    SM --> DOCX
    
    RIPGREP -- "JSON Stream" --> SESSIONS
    EXCEL -- "Async Results" --> SESSIONS
    DOCX -- "Async Results" --> SESSIONS
    
    USER --> GET_H
    GET_H --> SM
    SM --> SESSIONS
```

Sources: [src/search-manager.ts:50-105](), [src/handlers/search-handlers.ts:13-35](), [src/search-manager.ts:153-194]()

## Search Engines and Binary Resolution

### Ripgrep Integration
The primary engine for text and file searching is `ripgrep`. Desktop Commander uses a robust resolution strategy in `getRipgrepPath` to ensure `rg` is available across different installation environments (npx, global, or bundled).

1.  **Strategy 1:** `@vscode/ripgrep` package resolution [src/utils/ripgrep-resolver.ts:18-34]().
2.  **Strategy 2:** System PATH search using `which`/`where` [src/utils/ripgrep-resolver.ts:37-47]().
3.  **Strategy 3:** Hardcoded common installation paths (Homebrew, Cargo, Program Files) [src/utils/ripgrep-resolver.ts:50-73]().

### Structured Content Search
While `ripgrep` handles plain text, `SearchManager` extends capabilities to binary formats:
*   **Excel (.xlsx, .xls):** Uses `searchExcelFiles` to parse sheets and find matching cells [src/search-manager.ts:153-173]().
*   **DOCX:** Uses `searchDocxFiles` which leverages `PizZip` to unzip the document and search the underlying XML [src/search-manager.ts:176-194]().

Sources: [src/utils/ripgrep-resolver.ts:12-83](), [src/search-manager.ts:153-194]()

## Search Session Management

### The SearchSession Interface
Every search creates a `SearchSession` object [src/search-manager.ts:17-31]() that tracks process state and accumulates results.

| Property | Description |
|----------|-------------|
| `process` | The `ChildProcess` for the running ripgrep instance [src/search-manager.ts:19](). |
| `results` | An array of `SearchResult` objects (file or content type) [src/search-manager.ts:20](). |
| `buffer` | Stores incomplete JSON lines from ripgrep's stdout [src/search-manager.ts:27](). |
| `wasIncomplete` | Flag indicating if the search hit permission issues [src/search-manager.ts:30](). |

### Tool Reference

#### start_search
Initiates a session via `handleStartSearch` [src/handlers/search-handlers.ts:13](). It returns the first chunk of results immediately by waiting for the first `data` event from `stdout` or a maximum of 40ms [src/search-manager.ts:198-208]().

**Key Parameters [src/handlers/search-handlers.ts:23-34]():**
*   `path`: Root directory (validated via `validatePath` [src/search-manager.ts:70]()).
*   `searchType`: `'files'` or `'content'`.
*   `literalSearch`: If true, passes `-F` to ripgrep for fixed string matching [src/search-manager.ts:44]().

#### get_more_search_results
Retrieves results using offset-based pagination via `handleGetMoreSearchResults` [src/handlers/search-handlers.ts:85]().
*   **Range Reading:** Uses positive `offset` and `length` [src/handlers/search-handlers.ts:126-128]().
*   **Tail Behavior:** Uses negative `offset` to get the latest matches [src/handlers/search-handlers.ts:121-123]().

#### stop_search
Terminates the process associated with a `sessionId` using `SIGTERM` via `terminateSearch` [src/search-manager.ts:120-123]().

Sources: [src/search-manager.ts:10-31](), [src/handlers/search-handlers.ts:13-80](), [src/handlers/search-handlers.ts:85-175](), [src/handlers/search-handlers.ts:180-210]()

## Data Flow: Progressive Results

Desktop Commander processes ripgrep output in a streaming fashion. `ripgrep` is invoked with the `--json` flag for content searches to provide structured match data.

```mermaid
sequenceDiagram
    participant SM as SearchManager (src/search-manager.ts)
    participant RG as rg (ChildProcess)
    participant BUF as Session.buffer
    participant RES as Session.results

    SM->>RG: spawn(rgPath, args)
    RG-->>SM: stdout "data" event (JSON Chunk)
    SM->>BUF: Append chunk
    loop For each full line in buffer
        SM->>RES: Push parsed SearchResult
    end
    Note over SM,RES: Merges Excel/Docx results asynchronously
```

Sources: [src/search-manager.ts:27](), [src/search-manager.ts:84](), [src/search-manager.ts:108-109](), [src/search-manager.ts:210-218]()

## Edge Case Handling

The search system includes comprehensive logic for handling OS-level and filesystem edge cases:

*   **Permission Denied:** ripgrep often prints errors to `stderr` for inaccessible folders. `SearchManager` captures these to set the `wasIncomplete` flag, warning the user that results might be missing [src/handlers/search-handlers.ts:159-162]().
*   **Exact Filenames:** If the pattern looks like an exact filename, the system uses a shorter default timeout (1500ms) [src/search-manager.ts:114-115]().
*   **Truncation:** Results are truncated to 100 characters in the tool output to prevent overwhelming the LLM context window [src/handlers/search-handlers.ts:51]().
*   **API Limits:** Large result sets are managed to stay within safe character limits (approx 1 MiB) [test/test_improved_search_truncation.js:71-74]().

Sources: [src/search-manager.ts:30](), [src/search-manager.ts:114-115](), [src/handlers/search-handlers.ts:51](), [test/test_improved_search_truncation.js:70-80]()

## Security Model

The search tools are bound by the same directory restrictions as the filesystem tools:
1.  **Path Validation:** Every `startSearch` call triggers `validatePath(options.rootPath)` [src/search-manager.ts:70]().
2.  **Sandbox Enforcement:** If the requested path is outside the `allowedDirectories`, the search is rejected before any process is spawned [src/search-manager.ts:70-71]().

Sources: [src/search-manager.ts:70](), [src/tools/filesystem.js:4]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PUBLISH.md](PUBLISH.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/publish-release.cjs](scripts/publish-release.cjs)
- [server.json](server.json)
- [src/remote-device/.gitignore](src/remote-device/.gitignore)
- [src/remote-device/device-authenticator.ts](src/remote-device/device-authenticator.ts)
- [src/version.ts](src/version.ts)
- [test/test-conditional-tools.js](test/test-conditional-tools.js)

</details>



This document provides comprehensive information for developers working on or extending the Desktop Commander MCP server. It covers the development environment, build system, project architecture, and guidelines for contributing new functionality.

For information about building and testing procedures, see [Building and Testing](#5.1). For details about the codebase organization, see [Project Structure](#5.2).

## Development Environment Setup

Desktop Commander is built with TypeScript and Node.js, targeting Node.js 18+ environments [package.json:15-17](). The development workflow centers around the TypeScript compiler and npm scripts defined in [package.json:28-68]().

### Core Development Dependencies

The project uses several key development tools:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| TypeScript | Primary language and build tool | [package.json:142]() |
| Zod | Runtime schema validation | [package.json:123]() |
| @modelcontextprotocol/sdk | MCP protocol implementation | [package.json:92]() |
| shx | Cross-platform shell commands | [package.json:139]() |
| tsx / ts-node | TypeScript execution without pre-compilation | [package.json:140-141]() |

**Development Workflow Diagram**

```mermaid
flowchart TD
    [DEV_START] --> [CLONE]
    [CLONE] --> [INSTALL]
    [INSTALL] --> [BUILD]
    [BUILD] --> [WATCH]
    [BUILD] --> [DEBUG]
    [BUILD] --> [TEST]
    [BUILD] --> [INSPECTOR]
    
    [WATCH] --> |"Auto-rebuild on changes"| [BUILD]
    [DEBUG] --> |"node --inspect-brk=9229"| [BUILD]
    [TEST] --> |"node test/run-all-tests.js"| [BUILD]
    [INSPECTOR] --> |"npx @modelcontextprotocol/inspector"| [BUILD]
    
    subgraph "Build Outputs"
        [DIST]
        [EXECUTABLES]
    end
    
    [BUILD] --> [DIST]
    [DIST] --> [EXECUTABLES]

    style [DEV_START] stroke-dasharray: 5 5
    style [DIST] stroke-width:2px
```

Sources: [package.json:28-68]()

## Module Architecture and Dependencies

The codebase follows a modular architecture where tools, managers, and utilities are organized into distinct modules. The server supports conditional tool registration, such as excluding `give_feedback_to_desktop_commander` and `get_prompts` when the client is identified as `desktop-commander-app` [test/test-conditional-tools.js:49-87]().

**Core Module Dependency Structure**

```mermaid
flowchart TB
    [SERVER_ENTRY] -- "Uses" --> [MCP_SDK]
    [SERVER_ENTRY] -- "Imports" --> [VERSION_FILE]
    
    subgraph "Logic Modules"
        [FS_TOOLS]
        [TERM_TOOLS]
        [EDIT_TOOLS]
        [SEARCH_TOOLS]
    end
    
    subgraph "Installation Utilities"
        [SETUP_CLAUDE]
        [UNINSTALL_CLAUDE]
        [TRACK_INSTALL]
    end
    
    [SERVER_ENTRY] --> [FS_TOOLS]
    [SERVER_ENTRY] --> [TERM_TOOLS]
    [SERVER_ENTRY] --> [EDIT_TOOLS]
    [SERVER_ENTRY] --> [SEARCH_TOOLS]
    
    [SETUP_CLAUDE] -- "Configures" --> [SERVER_ENTRY]
```

Sources: [package.json:18-22](), [src/version.ts:1](), [test/test-conditional-tools.js:10-83]()

## Build System and Scripts

The build system is centered around TypeScript compilation with additional file copying for non-TS assets and permission setting for executables.

### Key Build Scripts

| Script | Function | Implementation |
|--------|----------|----------------|
| `build` | Compile TS and copy runtime scripts | `tsc && shx cp ... dist/ && shx chmod +x dist/*.js` [package.json:38]() |
| `watch` | Continuous compilation | `tsc --watch` [package.json:39]() |
| `prepare` | Pre-publish build hook | `npm run build` [package.json:45]() |
| `clean` | Remove build artifacts | `shx rm -rf dist` [package.json:46]() |
| `build:mcpb` | Build MCPB bundle | `node scripts/build-mcpb.cjs` [package.json:54]() |

**Build Process Flow**

```mermaid
flowchart LR
    [SRC_TS] -- "tsc" --> [DIST_JS]
    
    [ASSETS] -- "shx cp" --> [DIST_DIR]
    [RUNTIME_SCRIPTS] -- "shx cp" --> [DIST_DIR]
    
    [DIST_JS] --> [DIST_DIR]
    [DIST_DIR] -- "shx chmod +x" --> [FINAL_BINARIES]
```

Sources: [package.json:38-46]()

## Release and Version Management

Desktop Commander uses an automated release script `scripts/publish-release.cjs` that manages the entire lifecycle from version bumping to registry publication [scripts/publish-release.cjs:1-15]().

### Automated Release Workflow

The release script supports state tracking and automatic resume from failures [PUBLISH.md:26-34]().

1. **Version Bump**: Updates `package.json`, `server.json`, and `src/version.ts` [scripts/publish-release.cjs:135-158]().
2. **Build & Test**: Compiles the project and runs the test suite [package.json:47]().
3. **Git Operations**: Commits changes and creates a version tag [PUBLISH.md:105-123]().
4. **Publication**: Publishes to NPM and the MCP Registry [PUBLISH.md:124-154]().

**Release Automation State Machine**

```mermaid
flowchart TD
    [RUN_RELEASE] --> [LOAD_STATE]
    [LOAD_STATE] --> [BUMP_FILES]
    [BUMP_FILES] --> [BUILD_AND_TEST]
    [BUILD_AND_TEST] --> [GIT_COMMIT_TAG]
    [GIT_COMMIT_TAG] --> [NPM_PUBLISH]
    [NPM_PUBLISH] --> [MCP_REGISTRY_PUB]
    
    subgraph "Persistence"
        [STATE_FILE]
    end
    
    [BUMP_FILES] -. "update" .-> [STATE_FILE]
    [BUILD_AND_TEST] -. "update" .-> [STATE_FILE]
```

Sources: [scripts/publish-release.cjs:22-88](), [PUBLISH.md:5-55]()

## Debugging and Development Tools

The project includes several debugging and development utilities for different scenarios.

### Debug Configurations

| Configuration | Purpose | Implementation |
|---------------|---------|------------|
| `start:debug` | Main server debugging | `node --inspect-brk=9229 dist/index.js` [package.json:41]() |
| `test:debug` | Test suite debugging | `node --inspect test/run-all-tests.js` [package.json:49]() |
| `inspector` | MCP Inspector tool | `npx @modelcontextprotocol/inspector dist/index.js` [package.json:53]() |
| `device:start:dev` | Remote device dev mode | `nodemon --watch src/remote-device` [package.json:33]() |

### Version Management

The project uses a centralized version management system:
- Version defined in `src/version.ts` [src/version.ts:1]().
- Sync script: `node scripts/sync-version.js` [package.json:34]().
- Bump utilities: `npm run bump`, `npm run bump:minor`, `npm run bump:major` [package.json:35-37]().

Sources: [package.json:28-68](), [src/version.ts:1]()

## Package Management and Distribution

Desktop Commander is distributed as an npm package with multiple binary executables [package.json:18-22]().

| Binary | Purpose | Source |
|--------|---------|--------|
| `desktop-commander` | Main MCP server | `dist/index.js` [package.json:19]() |
| `setup` | Claude Desktop configuration | `dist/setup-claude-server.js` [package.json:20]() |
| `remove` | Uninstallation utility | `dist/uninstall-claude-server.js` [package.json:21]() |

The package includes a `postinstall` script that verifies `ripgrep` availability and tracks the installation [package.json:29]().

Sources: [package.json:1-29]()

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [PUBLISH.md](PUBLISH.md)
- [scripts/analyze-fuzzy-logs.js](scripts/analyze-fuzzy-logs.js)
- [scripts/clear-fuzzy-logs.js](scripts/clear-fuzzy-logs.js)
- [scripts/export-fuzzy-logs.js](scripts/export-fuzzy-logs.js)
- [scripts/publish-release.cjs](scripts/publish-release.cjs)
- [scripts/sync-version.js](scripts/sync-version.js)
- [scripts/view-fuzzy-logs.js](scripts/view-fuzzy-logs.js)
- [src/remote-device/.gitignore](src/remote-device/.gitignore)
- [src/remote-device/device-authenticator.ts](src/remote-device/device-authenticator.ts)
- [src/tools/filesystem.ts](src/tools/filesystem.ts)
- [src/tools/process.ts](src/tools/process.ts)
- [test/run-all-tests.js](test/run-all-tests.js)
- [test/test-allowed-directories.js](test/test-allowed-directories.js)
- [test/test-conditional-tools.js](test/test-conditional-tools.js)
- [test/test-home-directory.js](test/test-home-directory.js)
- [test/test.js](test/test.js)
- [tsconfig.json](tsconfig.json)

</details>



This document covers the build system, test framework, and release processes for Desktop Commander MCP. It explains how to build the project from source, run the test suite, and understand the automated publishing pipeline.

## Build System Overview

Desktop Commander uses a TypeScript-based build system that compiles source code into ES modules. The build process transforms TypeScript files in `src/` to JavaScript in `dist/`, ensuring compatibility with Node.js 18+.

### Build Configuration

The project uses standard TypeScript compilation with specific configuration for modern Node.js environments:

| Configuration | Value | Purpose |
|---------------|--------|---------|
| Target | ES2020 | Modern JavaScript features |
| Module | Node16 | Native Node.js ESM support |
| Module Resolution | node16 | Proper ESM resolution |
| Output Directory | `./dist` | Built artifacts location |
| Source Directory | `./src` | TypeScript source files |
| Strict Mode | Enabled | Type safety enforcement |

**Build Configuration Details**
Sources: [tsconfig.json:1-25]()

### Core Build Commands

The build system provides several npm scripts for development and distribution:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `tsc` | Compiles TypeScript to JavaScript in `/dist` |
| `watch` | `tsc --watch` | Development with auto-rebuild |
| `clean` | `shx rm -rf dist` | Remove build artifacts |
| `prepare` | `npm run build` | Pre-publish build hook |

**Build Process Flow**
Sources: [tsconfig.json:8-9]()

## Test Framework Architecture

Desktop Commander implements a custom test runner that discovers and executes standalone test modules. This architecture allows for isolated testing of security constraints, filesystem operations, and process management.

### Test Discovery and Execution

The `run-all-tests.js` script serves as the central orchestrator, spawning Node.js subprocesses for each discovered test file. It handles environment setup, performance tracking, and summary reporting.

```mermaid
graph TD
    subgraph "Test Runner - run-all-tests.js"
        DISCOVER["fs.readdir(__dirname)"] --> FILTER["Filter test-*.js files"]
        FILTER --> SORT["Sort for consistent order"]
        SORT --> MAIN_TEST["test.js prioritized"]
        MAIN_TEST --> OTHER_TESTS["Remaining modules"]
    end
    
    subgraph "Execution Engine"
        SPAWN["spawn('node', [testFile])"] --> MONITOR["Monitor process.on('close')"]
        MONITOR --> COLLECT["Collect exit codes"]
        COLLECT --> STATS["Calculate duration & stats"]
    end
    
    subgraph "Test Reporting"
        STATS --> SUMMARY["Generate SUMMARY report"]
        SUMMARY --> PERF["Performance metrics"]
        PERF --> EXIT["Process.exit(failedCount)"]
    end
    
    OTHER_TESTS --> SPAWN
    MAIN_TEST --> SPAWN
```

**Test Framework Components**
Sources: [test/run-all-tests.js:57-85](), [test/run-all-tests.js:98-143](), [test/run-all-tests.js:151-211]()

### Test Module Lifecycle

Individual test modules (e.g., `test-allowed-directories.js`) follow a strict lifecycle to ensure configuration state is preserved across runs. This is critical because tests often modify the `configManager` to verify security boundaries.

```mermaid
graph LR
    subgraph "Test Module Pattern"
        START["Start"] --> SETUP["setup()"]
        SETUP --> SAVE_CFG["configManager.getConfig()"]
        SAVE_CFG --> RUN["Execute test functions"]
        RUN --> ASSERT["assert.strictEqual()"]
        ASSERT --> TEARDOWN["teardown()"]
        TEARDOWN --> RESTORE_CFG["configManager.updateConfig()"]
        RESTORE_CFG --> CLEANUP["fs.rm(test_dirs)"]
        CLEANUP --> END["End"]
    end
```

**Test Lifecycle Implementation**
Sources: [test/test-allowed-directories.js:74-105](), [test/test-home-directory.js:59-83](), [test/test.js:13-31]()

## Test Categories and Coverage

The test suite covers critical security and functional areas:

| Test Module | Area | Key Logic Tested |
|-------------|------|------------------|
| `test-allowed-directories.js` | Security | Path validation against `allowedDirectories` config, including root and nested path handling. |
| `test-home-directory.js` | Filesystem | Tilde (`~`) expansion and home-relative paths in both commands and config. |
| `test-conditional-tools.js` | Protocol | Conditional registration of tools like `give_feedback_to_desktop_commander` based on MCP client name. |
| `test.js` | Editing | `handleEditBlock` logic including fuzzy search and surgical text replacement. |

### Security Validation Logic

The `validatePath` function in `src/tools/filesystem.ts` is the most heavily tested component, as it enforces the security sandbox by resolving symlinks and checking parent directories.

```mermaid
graph TD
    subgraph "Security Testing Flow"
        PATH_IN["Input Path (e.g. '~/Documents')"] --> EXPAND["expandHome()"]
        EXPAND --> NORMALIZE["normalizePath()"]
        NORMALIZE --> REALPATH["fs.realpath()"]
        REALPATH --> CFG_CHECK["isPathAllowed()"]
        CFG_CHECK --> ALLOWED_DIRS["Check config.allowedDirectories"]
        ALLOWED_DIRS --> RESULT["Boolean result"]
    end
    
    subgraph "Test Assertions"
        RESULT --> ASSERT_TRUE["Assert True for allowed"]
        RESULT --> ASSERT_FALSE["Assert False for blocked"]
    end
```

**Security Validation Sources**
Sources: [src/tools/filesystem.ts:134-143](), [src/tools/filesystem.ts:172-205](), [test/test-allowed-directories.js:110-167]()

## Release and Publishing

Desktop Commander features a robust release pipeline managed by `scripts/publish-release.cjs`. This script automates versioning, building, testing, and multi-registry publication.

### Automated Release Pipeline

The release script implements a state-tracking mechanism using `.release-state.json`. This allows the process to resume from the last successful step if a failure occurs (e.g., a test failure or network timeout during NPM upload).

```mermaid
graph TD
    subgraph "Publish Script - publish-release.cjs"
        STATE_LOAD["loadState() from .release-state.json"] --> STEP1["1. Version Bump (updateVersionFiles)"]
        STEP1 --> STEP2["2. Build & Test (npm run build/test)"]
        STEP2 --> STEP3["3. Git Tag (git tag vX.Y.Z)"]
        STEP3 --> STEP4["4. NPM Publish (npm publish)"]
        STEP4 --> STEP5["5. MCP Registry (mcp-publisher publish)"]
        STEP5 --> STEP6["6. Verification (curl/npm view)"]
        
        STEP1 --> MARK["markStepComplete()"]
        MARK --> STATE_SAVE["saveState()"]
    end
```

**Release Script Logic**
Sources: [scripts/publish-release.cjs:22-32](), [scripts/publish-release.cjs:80-89](), [scripts/publish-release.cjs:135-158](), [PUBLISH.md:7-55]()

### Version Synchronization

Consistency between `package.json`, `server.json` (for the MCP registry), and the internal `src/version.ts` is maintained by `scripts/sync-version.js` or the integrated `updateVersionFiles` function in the release script.

| File | Updated By | Role |
|------|------------|------|
| `package.json` | `sync-version.js` | NPM metadata and dependency management |
| `server.json` | `sync-version.js` | MCP Registry manifest and package identifiers |
| `src/version.ts` | `sync-version.js` | Internal `VERSION` constant for telemetry and UI |

**Synchronization Implementation**
Sources: [scripts/sync-version.js:23-52](), [scripts/publish-release.cjs:135-158](), [PUBLISH.md:228-237]()

## CI/CD Processes

The project utilizes GitHub Actions for automated quality checks.

- **Codespell**: Scans the codebase for spelling errors on every push and pull request to the `main` branch.
- **Release Automation**: The `publish-release.cjs` script is designed to be run by developers to ensure all checks pass before code reaches the registries.

**CI Configuration**
Sources: [.github/workflows/codespell.yml:3-25](), [PUBLISH.md:9-24]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/build-mcpb.cjs](scripts/build-mcpb.cjs)
- [scripts/download-all-ripgrep.cjs](scripts/download-all-ripgrep.cjs)
- [scripts/ripgrep-wrapper.js](scripts/ripgrep-wrapper.js)
- [server.json](server.json)
- [src/tools/process.ts](src/tools/process.ts)
- [src/version.ts](src/version.ts)
- [test/test-home-directory.js](test/test-home-directory.js)
- [test/test.js](test/test.js)
- [tsconfig.json](tsconfig.json)

</details>



This document provides a technical overview of the Desktop Commander MCP codebase organization, build system, module dependencies, and development workflow. It covers how the TypeScript source code is organized, compiled, and packaged for distribution, including the specialized UI runtime assets and cross-platform binary handling.

## Project Organization

Desktop Commander follows a standard Node.js TypeScript project structure with clear separation between source code, compiled output, and configuration files.

```mermaid
graph TD
    subgraph "Root Directory"
        PKG["package.json<br/>Project metadata"]
        TS_CONFIG["tsconfig.json<br/>TypeScript config"]
        SERVER_JSON["server.json<br/>MCP Metadata"]
    end
    
    subgraph "Source Code (/src)"
        INDEX["index.ts<br/>Main server entry"]
        VERSION["version.ts<br/>Version management"]
        HANDLERS["handlers/<br/>Request handlers"]
        TOOLS["tools/<br/>Tool logic"]
        UI["ui/<br/>Embedded UI apps"]
        REMOTE["remote-device/<br/>Cloud bridge"]
    end
    
    subgraph "Build Output (/dist)"
        DIST_INDEX["index.js<br/>Compiled main"]
        DIST_SETUP["setup-claude-server.js<br/>Setup script"]
        DIST_UI["ui/<br/>Inlined UI assets"]
    end
    
    subgraph "Runtime Files"
        CONFIG_DIR["~/.claude-server-commander/<br/>User configuration"]
        HISTORY_LOG["tool-history.jsonl<br/>Persistent history"]
    end
    
    PKG --> DIST_INDEX
    TS_CONFIG --> DIST_INDEX
    INDEX --> DIST_INDEX
    VERSION --> DIST_INDEX
    
    DIST_SETUP --> CONFIG_DIR
    
    style DIST_INDEX fill:#e1f5fe
    style CONFIG_DIR fill:#f3e5f5
```

**Sources:** [package.json:1-128](), [tsconfig.json:1-25](), [server.json:1-22](), [src/version.ts:1]()

## Build System and TypeScript Configuration

The project uses TypeScript with a Node.js ES module target configuration that compiles source files from `src/` to `dist/` while generating declaration files.

| Configuration | Value | Purpose |
|--------------|-------|---------|
| Target | ES2020 | Modern JavaScript features [tsconfig.json:3]() |
| Module | Node16 | Node.js ES modules [tsconfig.json:4]() |
| Module Resolution | node16 | Enhanced Node.js module resolution [tsconfig.json:5]() |
| Output Directory | ./dist | Compiled JavaScript output [tsconfig.json:8]() |
| Root Directory | ./src | TypeScript source files [tsconfig.json:9]() |

### Cross-Platform Binary Management
The project includes a sophisticated mechanism for handling `ripgrep` across different operating systems, particularly for MCPB (MCP Bundle) distribution:
- **`scripts/download-all-ripgrep.cjs`**: Downloads binaries for 11 different platform/architecture combinations [scripts/download-all-ripgrep.cjs:24-36]().
- **`scripts/ripgrep-wrapper.js`**: A runtime ESM wrapper that detects the current platform using `os.platform()` and `os.arch()` to resolve the correct bundled binary [scripts/ripgrep-wrapper.js:12-40]().
- **MCPB Packaging**: `scripts/build-mcpb.cjs` automates the creation of a standalone `.mcpb` bundle, including production dependencies and platform-specific binaries [scripts/build-mcpb.cjs:4-12]().

**Sources:** [tsconfig.json:1-16](), [scripts/download-all-ripgrep.cjs:1-211](), [scripts/ripgrep-wrapper.js:1-67](), [scripts/build-mcpb.cjs:1-198]()

## Module Dependencies and Package Configuration

The project is configured as an ES module [package.json:14]() with specific runtime dependencies for MCP protocol handling, file operations, and system integration.

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `@modelcontextprotocol/sdk` | ^1.9.0 | MCP protocol implementation [package.json:92]() |
| `@vscode/ripgrep` | ^1.15.9 | Fast file search functionality [package.json:103]() |
| `zod` | ^3.24.1 | Runtime type validation [package.json:123]() |
| `sharp` | ^0.34.5 | Image processing [package.json:119]() |
| `exceljs` | ^4.4.0 | Excel file parsing [package.json:105]() |
| `isbinaryfile` | ^5.0.4 | Binary file detection [package.json:110]() |

**Sources:** [package.json:91-125]()

## Executable Entry Points

Desktop Commander provides multiple executable entry points defined in the `bin` field of `package.json` [package.json:18-22]():
- `desktop-commander`: The main MCP server entry point [dist/index.js]().
- `setup`: Automated configuration script for Claude Desktop [dist/setup-claude-server.js]().
- `remove`: Cleanup and uninstallation script [dist/uninstall-claude-server.js]().

### NPM Scripts for Development
- `npm run build`: Compiles TS, copies setup scripts, and runs the UI runtime builder [package.json:38]().
- `npm run test`: Builds the project and runs the test suite [package.json:47]().
- `npm run device:start`: Launches the Remote Device bridge using `tsx` [package.json:32]().

**Sources:** [package.json:18-68]()

## Source Code Module Organization

The source code is organized into focused modules with clear separation of concerns between protocol handling and system logic.

### Handlers and Tools Association
The system separates "Handlers" (which interface with the MCP protocol) from "Tools" (which contain the actual logic and schema definitions).

```mermaid
graph TD
    subgraph "MCP Interface (Natural Language Space)"
        SERVER["MCP Server"]
        TOOL_DEF["Tool Definitions<br/>(list_tools)"]
    end
    
    subgraph "Code Entity Space (Handlers)"
        H_FS["filesystem-handlers.ts"]
        H_PROC["process-handlers.ts"]
        H_EDIT["edit-search-handlers.ts"]
    end
    
    subgraph "Code Entity Space (Logic)"
        L_FS["src/tools/filesystem.ts"]
        L_PROC["src/tools/process.ts"]
        L_SCHEMA["src/tools/schemas.ts"]
    end
    
    SERVER --> H_FS
    SERVER --> H_PROC
    SERVER --> H_EDIT
    
    H_PROC --> L_PROC
    L_PROC --> L_SCHEMA
    H_FS --> L_FS
    
    style H_PROC fill:#f3e5f5
    style L_PROC fill:#e1f5fe
```

**Sources:** [src/tools/process.ts:4-5](), [src/tools/process.ts:9-40](), [test/test.js:5-6]()

## Test Infrastructure

The codebase includes comprehensive tests for complex operations like path validation and block editing.
- **`test/test.js`**: Tests the `handleEditBlock` functionality, including setup and teardown of the `configManager` [test/test.js:36-71]().
- **`test/test-home-directory.js`**: Validates tilde (`~`) expansion and path security within `validatePath` [test/test-home-directory.js:88-112]().

**Sources:** [test/test.js:1-98](), [test/test-home-directory.js:1-210]()

## Version Management

Version management is centralized in `src/version.ts` and synchronized across configuration files to ensure consistency across the NPM package and MCP registry.

| File | Entity | Purpose |
|------|--------|---------|
| `src/version.ts` | `VERSION` | Single source of truth for runtime versioning [src/version.ts:1]() |
| `package.json` | `version` | NPM package version [package.json:3]() |
| `server.json` | `version` | MCP registry metadata version [server.json:10]() |

**Sources:** [src/version.ts:1](), [package.json:1-5](), [server.json:1-10]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/npm-scripts/remote.ts](src/npm-scripts/remote.ts)
- [src/remote-device/README.md](src/remote-device/README.md)
- [src/remote-device/device.ts](src/remote-device/device.ts)
- [src/ui/config-editor/src/app.ts](src/ui/config-editor/src/app.ts)
- [src/utils/capture.ts](src/utils/capture.ts)
- [src/utils/system-info.ts](src/utils/system-info.ts)
- [test/test-telemetry-handling.js](test/test-telemetry-handling.js)

</details>



This document covers advanced implementation details, privacy controls, and system integration features for power users and contributors working with Desktop Commander MCP. It focuses on internal mechanisms for usage tracking, telemetry, system detection, and advanced configuration management that operate behind the primary tool functionality.

For basic tool usage and configuration, see [Getting Started](#2). For security model fundamentals, see [Security Model](#3.2). For development setup and testing, see [Development Guide](#5).

## Usage Analytics and Telemetry System

Desktop Commander implements a comprehensive usage tracking system that collects anonymous statistics about tool usage patterns while respecting user privacy. The system is designed to help improve the tool based on real usage data.

### Analytics Architecture

```mermaid
graph TB
    subgraph "Tool Execution Layer"
        TOOL_CALL["Tool Execution"]
        SUCCESS_PATH["Success Handler"]
        FAILURE_PATH["Failure Handler"]
    end

    subgraph "Usage Tracking Core"
        USAGE_TRACKER["UsageTracker"]
        TRACK_SUCCESS["trackSuccess()"]
        TRACK_FAILURE["trackFailure()"]
        GET_STATS["getStats()"]
        SAVE_STATS["saveStats()"]
    end

    subgraph "Data Storage"
        CONFIG_MGR["configManager"]
        USAGE_STATS["usageStats"]
        CONFIG_FILE["config.json"]
    end

    subgraph "Session Management"
        SESSION_UPDATE["updateSession()"]
        IS_NEW_SESSION["isNewSession()"]
        CURRENT_SESSION["currentSession"]
        SESSION_TIMEOUT["30min timeout"]
    end

    subgraph "Categories and Counting"
        TOOL_CATEGORIES["TOOL_CATEGORIES mapping"]
        GET_TOOL_CATEGORY["getToolCategory()"]
        CATEGORY_COUNTERS["filesystemOperations<br/>terminalOperations<br/>editOperations<br/>searchOperations<br/>configOperations<br/>processOperations"]
    end

    TOOL_CALL --> SUCCESS_PATH
    TOOL_CALL --> FAILURE_PATH
    
    SUCCESS_PATH --> TRACK_SUCCESS
    FAILURE_PATH --> TRACK_FAILURE
    
    TRACK_SUCCESS --> SESSION_UPDATE
    TRACK_FAILURE --> SESSION_UPDATE
    
    SESSION_UPDATE --> IS_NEW_SESSION
    IS_NEW_SESSION --> CURRENT_SESSION
    CURRENT_SESSION --> SESSION_TIMEOUT
    
    TRACK_SUCCESS --> GET_TOOL_CATEGORY
    TRACK_FAILURE --> GET_TOOL_CATEGORY
    GET_TOOL_CATEGORY --> TOOL_CATEGORIES
    GET_TOOL_CATEGORY --> CATEGORY_COUNTERS
    
    TRACK_SUCCESS --> GET_STATS
    TRACK_FAILURE --> GET_STATS
    GET_STATS --> CONFIG_MGR
    
    TRACK_SUCCESS --> SAVE_STATS
    TRACK_FAILURE --> SAVE_STATS
    SAVE_STATS --> CONFIG_MGR
    CONFIG_MGR --> USAGE_STATS
    USAGE_STATS --> CONFIG_FILE
```

**Usage Tracking Data Flow**

The `UsageTracker` class implements a sophisticated analytics system that categorizes and tracks all tool usage. Each tool execution flows through either `trackSuccess()` or `trackFailure()` methods that update multiple counters and session information.

Sources: [src/utils/usageTracker.ts:60-213]()

### Telemetry Proxy and Privacy

The server uses a telemetry proxy to ingest events into BigQuery. To ensure privacy, the `sanitizeError` function removes file paths from error messages using regex patterns, and `captureBase` strips sensitive keys like `filePath` or `destinationPath` from event properties before transmission.

Sources: [src/utils/capture.ts:40-41](), [src/utils/capture.ts:62-89](), [src/utils/capture.ts:161-170]()

### Tool Categorization System

The usage tracker organizes tools into logical categories for analytics purposes:

| Category | Tools | Counter Field |
|----------|-------|---------------|
| Filesystem | `read_file`, `read_multiple_files`, `write_file`, `create_directory`, `list_directory`, `move_file`, `get_file_info` | `filesystemOperations` |
| Terminal | `execute_command`, `read_output`, `force_terminate`, `list_sessions` | `terminalOperations` |
| Edit | `edit_block` | `editOperations` |
| Search | `start_search`, `get_more_search_results`, `stop_search`, `list_searches` | `searchOperations` |
| Config | `get_config`, `set_config_value` | `configOperations` |
| Process | `list_processes`, `kill_process` | `processOperations` |

The `getToolCategory()` method maps individual tool names to their respective category counters, enabling aggregated analytics across related functionality. For details, see [Telemetry and Privacy](#6.1).

Sources: [src/utils/usageTracker.ts:48-55](), [src/utils/usageTracker.ts:104-118]()

## System and Environment Detection

Desktop Commander features a robust detection system to understand the host environment, which is critical for security and capability mapping.

### Container Detection Logic

```mermaid
graph TD
    subgraph "detectContainerEnvironment()"
        ENV_CHECK["Check Env Vars<br/>(MCP_CLIENT_DOCKER, KUBERNETES_PORT)"]
        FILE_CHECK["Check Indicator Files<br/>(/.dockerenv, /var/run/secrets/kubernetes.io)"]
        PROC_CHECK["Parse /proc/1/cgroup<br/>(docker, kubepods, podman, lxc)"]
        HOSTNAME_CHECK["Analyze os.hostname()"]
    end

    subgraph "SystemInfo Entity"
        IS_CONTAINER["isContainer: boolean"]
        CONT_TYPE["containerType: 'docker' | 'podman' | 'kubernetes' | ..."]
        ORCHESTRATOR["orchestrator: 'kubernetes' | 'docker-compose' | ..."]
    end

    ENV_CHECK --> IS_CONTAINER
    FILE_CHECK --> CONT_TYPE
    PROC_CHECK --> ORCHESTRATOR
    HOSTNAME_CHECK --> IS_CONTAINER
```

The `detectContainerEnvironment` function uses multiple methods—environment variables, indicator files, and cgroup parsing—to identify if it is running inside Docker, Podman, Kubernetes, or LXC. For details, see [System Detection](#6.2).

Sources: [src/utils/system-info.ts:69-182]()

## Remote Device Bridge

The `MCPDevice` class enables a local machine to connect to a cloud-hosted Remote MCP server via a secure WebSocket tunnel. This allows web-based AI services to interact with local system tools.

### Remote Connection Flow

```mermaid
graph LR
    subgraph "Local Device Process"
        DEVICE["MCPDevice"]
        CHANNEL["RemoteChannel"]
        AUTH["DeviceAuthenticator"]
        INTEGRATION["DesktopCommanderIntegration"]
    end

    subgraph "Cloud / Remote"
        REMOTE_MCP["Remote MCP Server"]
        SUPABASE["Supabase (Auth/Realtime)"]
    end

    DEVICE --> AUTH
    AUTH --> REMOTE_MCP
    DEVICE --> CHANNEL
    CHANNEL --> SUPABASE
    DEVICE --> INTEGRATION
    INTEGRATION -->|"Spawns"| LOCAL_SERVER["Local MCP Server"]
```

The device uses an OAuth 2.0 Device Authorization Flow for secure pairing and maintains session persistence in `~/.desktop-commander-device/device.json`. For details, see [Remote Device](#6.4).

Sources: [src/remote-device/device.ts:25-50](), [src/remote-device/device.ts:138-164](), [src/remote-device/README.md:102-128]()

## UI Components and Interaction

Desktop Commander provides rich visual interfaces through embedded components like the Config Editor and File Preview.

### Widget Telemetry Suppression
To prevent UI interactions (like expanding a folder or refreshing a preview) from polluting agent-usage analytics, the system uses `AsyncLocalStorage` in `uiOriginCallContext`. When a tool call originates from the UI (`args.origin === 'ui'`), `isInsideUiOriginCall()` returns true and `capture()` drops the event. For details, see [UI Components](#6.5).

Sources: [src/utils/capture.ts:13-21](), [test/test-telemetry-handling.js:134-162]()

## Child Pages

- [Telemetry and Privacy](#6.1) — How usage tracking works, privacy controls, and analytics implementation.
- [System Detection](#6.2) — How Desktop Commander detects container environments, operating systems, and available capabilities.
- [Web Interface](#6.3) — Documentation website implementation, styling, analytics, and sponsorship integration.
- [Remote Device](#6.4) — How the Remote Device bridge works, enabling web-based AI services to connect to the local MCP server via a secure cloud tunnel.
- [UI Components](#6.5) — The embedded UI components (file preview, config editor) that provide rich visual interfaces within MCP clients.
- [Plugin and Skills Integration](#6.6) — How Desktop Commander integrates with Claude Code, Cursor, and other AI clients via plugins and skills.

---

# Page: Telemetry and Privacy

# Telemetry and Privacy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRIVACY.md](PRIVACY.md)
- [src/data/onboarding-prompts.json](src/data/onboarding-prompts.json)
- [src/tools/prompts.ts](src/tools/prompts.ts)
- [src/ui/config-editor/src/app.ts](src/ui/config-editor/src/app.ts)
- [src/ui/contracts.ts](src/ui/contracts.ts)
- [src/utils/ab-test.ts](src/utils/ab-test.ts)
- [src/utils/capture.ts](src/utils/capture.ts)
- [src/utils/mcp-ui-ab-test.ts](src/utils/mcp-ui-ab-test.ts)
- [src/utils/usageTracker.ts](src/utils/usageTracker.ts)
- [test/ab-test.test.js](test/ab-test.test.js)
- [test/test-onboarding-injection-flag.js](test/test-onboarding-injection-flag.js)
- [test/test-search-code-edge-cases.js](test/test-search-code-edge-cases.js)
- [test/test-search-code.js](test/test-search-code.js)
- [test/test-telemetry-handling.js](test/test-telemetry-handling.js)

</details>



This document covers the telemetry and privacy implementation within Desktop Commander MCP, including usage tracking, data sanitization, A/B testing, and privacy controls.

## Telemetry Systems Overview

Desktop Commander implements a multi-layered telemetry architecture designed to balance product improvement with user privacy. The system distinguishes between local usage statistics (stored on the user's machine) and remote analytics (sent to a proxy).

```mermaid
graph TB
    subgraph "MCP Server (Local Runtime)"
        UT["UsageTracker<br/>src/utils/usageTracker.ts"]
        CAP["capture()<br/>src/utils/capture.ts"]
        CFG["configManager<br/>src/config-manager.js"]
        AB["ab-test.ts<br/>(Experimentation)"]
    end
    
    subgraph "Remote Ingestion"
        PROXY["TELEMETRY_PROXY_URL<br/>(Cloud Run)"]
        GA4["Google Analytics 4<br/>(BigQuery)"]
    end
    
    subgraph "User Control"
        FILE["config.json<br/>telemetryEnabled"]
    end
    
    UT --> CAP
    CAP -->|Sanitized Events| PROXY
    PROXY --> GA4
    CFG -->|Privacy Flag| CAP
    AB -->|Variant Info| CAP
    FILE -.-> CFG
    
    style CFG fill:#f9f9f9
    style FILE fill:#fff3e0
    style PROXY fill:#e8f5e8
```

Sources: [src/utils/capture.ts:34-41](), [src/utils/usageTracker.ts:60-62](), [src/utils/capture.ts:92-95]()

## Privacy Controls and Configuration

Privacy is "Opt-Out" by default but can be disabled at any time. The `configManager` handles the persistence of these settings in `~/.claude-server-commander/config.json`.

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `telemetryEnabled` | `boolean` | `true` | Master switch for all remote data collection. |
| `clientId` | `string` | `UUID` | A random identifier not tied to hardware or personal info. |
| `usageStats` | `object` | `{}` | Local counters for tool usage (persists even if telemetry is off). |
| `sawOnboardingPage` | `boolean` | `undefined` | Tracks if the user has viewed the onboarding documentation. |

### Opt-Out Implementation
The `captureBase` function in `src/utils/capture.ts` performs two mandatory checks before any network request is initiated:
1.  **Environment Kill-switch**: `isTelemetryDisabledByEnv()` checks `DESKTOP_COMMANDER_DISABLE_TELEMETRY` for CI/CD or one-off runs. [src/utils/capture.ts:50-54]()
2.  **Config Check**: `isTelemetryDisabledValue()` validates the persisted `telemetryEnabled` setting. [src/utils/capture.ts:107-112]()

Sources: [src/utils/capture.ts:102-112](), [src/utils/capture.ts:133-136](), [src/config-manager.js:4-5]()

## Data Sanitization and Anonymization

Desktop Commander employs aggressive sanitization to ensure sensitive information never leaves the local environment.

### Path and Error Scrubbing
The `sanitizeError` function and `captureBase` logic work together to strip identifying information:
1.  **Path Removal**: Regex patterns `(?:\/|\\)[\w\d_.-\/\\]+` and `[A-Za-z]:\\[\w\d_.-\/\\]+` replace absolute file paths with `[PATH]`. [src/utils/capture.ts:82-83]()
2.  **Sensitive Key Filtering**: Any property keys containing strings like `path`, `directory`, `sourcePath`, or `destinationPath` are deleted from the telemetry payload. [src/utils/capture.ts:162-167]()
3.  **UI Context Suppression**: The `uiOriginCallContext` (using `AsyncLocalStorage`) ensures that tool calls triggered by the Config Editor or File Preview widgets produce zero telemetry to avoid churn. [src/utils/capture.ts:13-21]()

```mermaid
graph LR
    subgraph "Sanitization Pipeline"
        RAW["Raw Event Data<br/>(with /Users/name/...)"]
        S_ERR["sanitizeError()<br/>src/utils/capture.ts"]
        S_KEY["Sensitive Key Filter<br/>(src/utils/capture.ts)"]
        CLEAN["Anonymous Payload"]
    end
    
    RAW --> S_ERR
    S_ERR --> S_KEY
    S_KEY --> CLEAN
```

Sources: [src/utils/capture.ts:62-89](), [src/utils/capture.ts:161-170](), [src/utils/capture.ts:15-21]()

## Local Usage Tracking

The `UsageTracker` class maintains a local ledger of tool performance. This data is used to provide context for the AI and to trigger user feedback prompts.

### Tracked Metrics
Metrics are categorized into logical groups to understand high-level feature adoption:
- **Filesystem**: `read_file`, `write_file`, `list_directory`, etc.
- **Terminal**: `execute_command`, `read_output`.
- **Edit**: `edit_block`.
- **Search**: `start_search`, `ripgrep` operations.

### Session Logic
A session is defined as a sequence of tool calls with no more than 30 minutes of inactivity. This is tracked via `UsageSession` in memory and persisted to `usageStats` in the config file via `setValueNonBlocking`.

Sources: [src/utils/usageTracker.ts:48-55](), [src/utils/usageTracker.ts:58-58](), [src/utils/usageTracker.ts:102-102]()

## A/B Testing and Onboarding

The system includes a remote-controlled feature flag and A/B testing framework to evaluate onboarding flows.

### Experimentation Flow
1.  **Feature Flag Fetch**: `featureFlagManager` fetches remote configurations.
2.  **Deterministic Assignment**: `getVariant` uses a `hashCode` of the `clientId` and `experimentName` to assign the user to a variant. [src/utils/ab-test.ts:70-71]()
3.  **Persistence**: The assignment is saved in `config.json` with an `abTest_` prefix to ensure the user stays in the same group across restarts. [src/utils/ab-test.ts:94-96]()
4.  **Weighted Variants**: The system supports unequal splits (e.g., 20% vs 80%) by calculating cumulative weights from the remote flag definition. [src/utils/ab-test.ts:73-87]()

```mermaid
graph TD
    subgraph "A/B Decision Logic"
        FFM["featureFlagManager<br/>src/utils/feature-flags.js"]
        ABT["getVariant()<br/>src/utils/ab-test.ts"]
        HASH["hashCode(clientId + experimentName)"]
    end
    
    FFM -->|Weighted Variants| ABT
    ABT --> HASH
    HASH -->|Deterministic Choice| STORE["config.json<br/>(abTest_ prefix)"]
```

Sources: [src/utils/ab-test.ts:48-97](), [src/utils/ab-test.ts:140-147](), [src/utils/ab-test.ts:126-138]()

## Feedback and Surveys

Desktop Commander tracks user interaction to determine when to request feedback.

- **Onboarding Prompts**: The `getPrompts` tool tracks which prompts are used via `usageTracker.markPromptUsed`. [src/tools/prompts.ts:205-205]()
- **Trigger Logic**: `shouldPromptForFeedback` checks the `user_surveys` feature flag and analyzes `usageStats` (e.g., total tool calls, sessions) to decide if a feedback instruction should be injected into tool results. [src/utils/usageTracker.ts:222-227]()

Sources: [src/utils/usageTracker.ts:222-240](), [src/tools/prompts.ts:205-205](), [src/utils/usageTracker.ts:4-30]()

---

# Page: System Detection

# System Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [install-docker.ps1](install-docker.ps1)
- [install-docker.sh](install-docker.sh)
- [scripts/validate-tools-sync.js](scripts/validate-tools-sync.js)
- [src/utils/dockerPrompt.ts](src/utils/dockerPrompt.ts)
- [src/utils/feature-flags.ts](src/utils/feature-flags.ts)
- [src/utils/system-info.ts](src/utils/system-info.ts)
- [test/test-feature-flags-timeout.js](test/test-feature-flags-timeout.js)

</details>



This document covers Desktop Commander's system detection capabilities, which identify the operating system, container environment, available capabilities, and feature flags. This information is used to provide contextual guidance to Claude Desktop and ensure proper tool behavior across different environments.

## Overview

Desktop Commander's system detection operates through the `getSystemInfo()` function in [src/utils/system-info.ts:386-494](), which performs comprehensive environment analysis including operating system identification, container detection, and capability discovery. This information is embedded in tool prompts to help Claude understand the execution context.

Additionally, the `FeatureFlagManager` [src/utils/feature-flags.ts:12-215]() detects remote configurations to enable or disable specific features and A/B tests dynamically. It includes specific safety mechanisms to prevent slow network fetches from blocking MCP server startup [src/utils/feature-flags.ts:120-134]().

### Code Entity Space to System Detection Mapping

The following diagram bridges the high-level detection concepts to the specific classes and functions in the codebase.

```mermaid
graph TB
    subgraph "Data Structures (Code Entity Space)"
        SI["SystemInfo (interface)"]
        CI["ContainerInfo (interface)"]
        DM["DockerMount (interface)"]
        FF["FeatureFlags (interface)"]
    end
    
    subgraph "Detection Logic (Code Entity Space)"
        GSI["getSystemInfo()"]
        DCE["detectContainerEnvironment()"]
        DCM["discoverContainerMounts()"]
        FFM["FeatureFlagManager"]
        PDP["processDockerPrompt()"]
    end
    
    subgraph "Natural Language Concepts"
        OS["Operating System"]
        CONT["Container Environment"]
        MNT["Mount Points"]
        FEAT["Feature Flags / AB Tests"]
        PROMPT["LLM Prompt Injection"]
    end
    
    GSI -- "populates" --> SI
    DCE -- "populates" --> CI
    DCM -- "returns" --> DM
    FFM -- "manages" --> FF
    PDP -- "injects" --> PROMPT
    
    OS -- "detected by" --> GSI
    CONT -- "detected by" --> DCE
    MNT -- "identified by" --> DCM
    FEAT -- "fetched by" --> FFM
    PROMPT -- "triggered by" --> CONT
```

Sources: [src/utils/system-info.ts:6-64](), [src/utils/system-info.ts:69-182](), [src/utils/feature-flags.ts:7-10](), [src/utils/dockerPrompt.ts:35-60]()

## Operating System Detection

The system performs basic OS detection using Node.js's `os.platform()` method, mapping platform strings to user-friendly names and determining system-specific defaults:

| Platform | Platform Name | Default Shell | Path Separator |
|----------|---------------|---------------|----------------|
| `win32` | Windows | `powershell.exe` | `\` |
| `darwin` | macOS | `zsh` | `/` |
| `linux` | Linux | `bash` | `/` |

The detection logic in `getSystemInfo` [src/utils/system-info.ts:400-438]() establishes these defaults, which are later used by terminal tools and path validation functions. It also detects runtime availability for `node` and `python` [src/utils/system-info.ts:440-475]().

Sources: [src/utils/system-info.ts:387-438](), [src/utils/system-info.ts:440-475]()

## Container Environment Detection

Desktop Commander employs multiple detection methods to identify container environments, implemented in the `detectContainerEnvironment()` function [src/utils/system-info.ts:69-182]().

```mermaid
graph TD
    subgraph "detectContainerEnvironment() Logic"
        CheckEnv["Check process.env"]
        CheckFiles["Check /.dockerenv"]
        CheckCgroup["Parse /proc/1/cgroup"]
        CheckEnviron["Parse /proc/1/environ"]
        CheckK8s["Check K8s Secrets Path"]
    end

    CheckEnv -- "MCP_CLIENT_DOCKER" --> Docker["containerType: 'docker'"]
    CheckEnv -- "KUBERNETES_SERVICE_HOST" --> K8s["containerType: 'kubernetes'"]
    CheckEnv -- "PODMAN_CONTAINER" --> Podman["containerType: 'podman'"]
    
    CheckCgroup -- "contains 'docker'" --> Docker
    CheckCgroup -- "contains 'kubepods'" --> K8s
    CheckCgroup -- "contains 'lxc'" --> LXC["containerType: 'lxc'"]
    
    CheckEnviron -- "container=systemd-nspawn" --> Nspawn["containerType: 'systemd-nspawn'"]
```

The detection prioritizes environment variables as the most reliable method, falling back to filesystem and process analysis on Linux systems. The `ContainerInfo` interface stores both the container type and orchestrator information (e.g., `docker-compose` or `kubernetes`) [src/utils/system-info.ts:14-30]().

If the system detects it is running inside the **Docker MCP Gateway**, the `processDockerPrompt` function [src/utils/dockerPrompt.ts:35-60]() injects specific instructions into the LLM output to warn the user about limited file system access and persistence [src/utils/dockerPrompt.ts:25-29]().

Sources: [src/utils/system-info.ts:69-182](), [src/utils/system-info.ts:14-30](), [src/utils/dockerPrompt.ts:9-30]()

## Mount Point Discovery

For containerized environments, Desktop Commander discovers available mount points using `discoverContainerMounts()` [src/utils/system-info.ts:187-280]() to help users understand accessible file paths.

### Detection Methods
1. **`/proc/mounts` Analysis**: Parses Linux mount table for user-accessible paths [src/utils/system-info.ts:195-210]().
2. **`/mnt` Directory Scanning**: Checks for conventionally mounted directories [src/utils/system-info.ts:213-240]().
3. **`/home` Directory Analysis**: Identifies user folders (Desktop Commander Docker pattern) [src/utils/system-info.ts:243-278]().

Each discovered mount is represented as a `DockerMount` object containing `hostPath`, `containerPath`, and `readOnly` status [src/utils/system-info.ts:6-12]().

Sources: [src/utils/system-info.ts:6-12](), [src/utils/system-info.ts:187-280]()

## Feature Flag & A/B Detection

Desktop Commander uses a remote feature flag system to detect enabled capabilities and assign users to A/B test variants.

### FeatureFlagManager
The `FeatureFlagManager` [src/utils/feature-flags.ts:12-215]() handles:
- **Initialization**: Loads flags from a local cache [src/utils/feature-flags.ts:139-160]() and then performs a background fetch [src/utils/feature-flags.ts:165-218]().
- **Network Safety**: Uses `Promise.race` with a 3000ms hard timeout during `fetchFlags` [src/utils/feature-flags.ts:166-193]() to ensure that OS-level TCP timeouts (which can exceed 30s on Windows) do not block the MCP server startup [src/utils/feature-flags.ts:174-179]().
- **Persistence**: Saves fetched flags to a local JSON file [src/utils/feature-flags.ts:26-27]().
- **Refresh**: Periodically updates flags every 30 minutes [src/utils/feature-flags.ts:62-66]().

### A/B Test Logic
The `ab-test.ts` utility uses the detected feature flags to perform deterministic variant assignment:
- **Deterministic Hashing**: Uses `clientId` and experiment name to assign a variant [src/utils/ab-test.ts:70-71]().
- **Weighted Selection**: Supports unequal splits based on weights defined in the remote JSON [src/utils/ab-test.ts:77-87]().
- **Persistence**: Stores the assigned variant in the local configuration to ensure consistency across restarts [src/utils/ab-test.ts:94-96]().

```mermaid
sequenceDiagram
    participant S as Server Startup
    participant FFM as FeatureFlagManager
    participant AB as ab-test.ts
    participant CM as ConfigManager

    S->>FFM: initialize()
    FFM->>FFM: loadFromCache()
    FFM->>FFM: fetchFlags() (background with 3s race)
    
    S->>AB: hasFeature('showOnboardingPage')
    AB->>FFM: get('experiments')
    AB->>CM: getValue('abTest_Onboarding')
    Note over AB: If no assignment, hash(clientId + name)
    AB->>CM: setValue('abTest_Onboarding', variant)
    AB-->>S: boolean result
```

Sources: [src/utils/feature-flags.ts:12-215](), [src/utils/feature-flags.ts:166-193](), [src/utils/ab-test.ts:48-114]()

## System Guidance Generation

Desktop Commander generates contextual guidance strings that are embedded in tool prompts to help Claude understand the execution environment.

### Guidance Components
- **`getOSSpecificGuidance()`**: Provides platform-specific troubleshooting for terminal commands and path handling [src/utils/system-info.ts:499-623]().
- **`getDevelopmentToolGuidance()`**: Informs the model about available runtimes like Node.js or Python [src/utils/system-info.ts:628-656]().
- **`getPathGuidance()`**: Recommends how to handle absolute vs relative paths based on the environment [src/utils/system-info.ts:661-677]().

For Docker environments, the guidance explicitly lists mount points and warns about data persistence [src/utils/system-info.ts:544-585]().

Sources: [src/utils/system-info.ts:499-677]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [testemonials/analyticsindiamag.png](testemonials/analyticsindiamag.png)
- [testemonials/img.png](testemonials/img.png)
- [testemonials/img_1.png](testemonials/img_1.png)
- [testemonials/img_2.png](testemonials/img_2.png)
- [testemonials/img_3.png](testemonials/img_3.png)
- [testemonials/img_4.png](testemonials/img_4.png)

</details>



This document covers the Desktop Commander documentation website implementation, including its analytics system, sponsorship integration, and responsive design. The web interface serves as the primary marketing and documentation site at `desktopcommander.app`, providing installation instructions, feature documentation, and community engagement tools.

For information about the MCP server's internal configuration and tool system, see [Configuration](2.2) and [Tool Reference](4).

## Website Architecture Overview

The web interface is built as a static website with enhanced JavaScript functionality for analytics, user interaction tracking, and dynamic content management.

```mermaid
graph TB
    subgraph "Static Website Core"
        HTML["index.html<br/>Main Landing Page"]
        CSS_BASE["base.css<br/>Core Styling"]
        CSS_HERO["hero.css<br/>Hero Section"]
        CSS_HEADER["header.css<br/>Header Styling"]
        CSS_RESP["responsive.css<br/>Mobile Optimization"]
    end
    
    subgraph "JavaScript Functionality"
        ANALYTICS["analytics-tracking.js<br/>DesktopCommanderAnalytics"]
        MAIN_JS["main.js<br/>UI Interactions"]
    end
    
    subgraph "Web Components"
        SPONSOR_FOOTER["sponsor-footer.js<br/>SponsorFooter Component"]
        SPONSOR_SECTION["sponsors-section.js<br/>SponsorsSection Component"]
    end
    
    subgraph "External Services"
        GA4["Google Analytics<br/>gtag events"]
        POSTHOG["PostHog Analytics<br/>eu.i.posthog.com"]
        GITHUB_SPONSORS["GitHub Sponsors API<br/>Profile Integration"]
    end
    
    subgraph "Configuration"
        FUNDING_YML[".github/FUNDING.yml<br/>Sponsorship Links"]
    end
    
    HTML --> CSS_BASE
    HTML --> CSS_HERO
    HTML --> CSS_HEADER
    HTML --> CSS_RESP
    HTML --> ANALYTICS
    HTML --> MAIN_JS
    HTML --> SPONSOR_FOOTER
    HTML --> SPONSOR_SECTION
    
    ANALYTICS --> GA4
    ANALYTICS --> POSTHOG
    SPONSOR_SECTION --> GITHUB_SPONSORS
    FUNDING_YML --> SPONSOR_FOOTER
    FUNDING_YML --> SPONSOR_SECTION
    
    style HTML fill:none
    style ANALYTICS fill:none
    style SPONSOR_SECTION fill:none
```

The website uses a component-based architecture with custom web components for reusable sections and a comprehensive analytics system for user behavior tracking.

**Sources:** `[.github/FUNDING.yml:1-7]()`

## Analytics and Tracking System

The website implements a dual analytics system using both Google Analytics and PostHog for comprehensive user behavior analysis and conversion tracking.

```mermaid
graph TD
    subgraph "Analytics Initialization"
        DOM_READY["DOMContentLoaded Event"]
        ANALYTICS_INIT["DesktopCommanderAnalytics.init"]
        PAGE_LOAD_TIME["window.pageLoadTime"]
    end
    
    subgraph "Event Tracking Categories"
        CTA_TRACKING["trackCTAClick()<br/>Button interactions"]
        INSTALL_TRACKING["trackInstallMethod()<br/>Installation funnel"]
        COPY_TRACKING["trackCopyCommand()<br/>Command copying"]
        NAV_TRACKING["trackNavigation()<br/>Section navigation"]
        OUTBOUND_TRACKING["trackOutboundClick()<br/>External links"]
        ENGAGEMENT_TRACKING["trackEngagement()<br/>Scroll depth"]
    end
    
    subgraph "Advanced Analytics"
        FUNNEL_TRACKING["trackInstallationFunnel()<br/>User journey steps"]
        CONVERSION_TRACKING["trackConversion()<br/>Goal completion"]
        PERFORMANCE_TRACKING["trackPerformance()<br/>Core Web Vitals"]
        POSTHOG_EVENTS["trackPostHogEvent()<br/>Enhanced properties"]
    end
    
    subgraph "Analytics Backends"
        GA4_EVENTS["gtag('event')<br/>Google Analytics"]
        POSTHOG_CAPTURE["posthog.capture()<br/>PostHog Events"]
    end
    
    subgraph "Data Enhancement"
        DEVICE_INFO["getDeviceInfo()<br/>Browser/device context"]
        UTM_PARAMS["getUTMParams()<br/>Campaign tracking"]
        USER_JOURNEY["getUserJourney()<br/>Session storage"]
    end
    
    DOM_READY --> ANALYTICS_INIT
    ANALYTICS_INIT --> PAGE_LOAD_TIME
    
    ANALYTICS_INIT --> CTA_TRACKING
    ANALYTICS_INIT --> INSTALL_TRACKING
    ANALYTICS_INIT --> COPY_TRACKING
    ANALYTICS_INIT --> NAV_TRACKING
    ANALYTICS_INIT --> OUTBOUND_TRACKING
    ANALYTICS_INIT --> ENGAGEMENT_TRACKING
    
    CTA_TRACKING --> FUNNEL_TRACKING
    INSTALL_TRACKING --> FUNNEL_TRACKING
    COPY_TRACKING --> CONVERSION_TRACKING
    ENGAGEMENT_TRACKING --> PERFORMANCE_TRACKING
    
    FUNNEL_TRACKING --> POSTHOG_EVENTS
    CONVERSION_TRACKING --> POSTHOG_EVENTS
    PERFORMANCE_TRACKING --> POSTHOG_EVENTS
    
    CTA_TRACKING --> GA4_EVENTS
    INSTALL_TRACKING --> GA4_EVENTS
    COPY_TRACKING --> GA4_EVENTS
    
    POSTHOG_EVENTS --> POSTHOG_CAPTURE
    POSTHOG_EVENTS --> DEVICE_INFO
    POSTHOG_EVENTS --> UTM_PARAMS
    POSTHOG_EVENTS --> USER_JOURNEY
    
    style ANALYTICS_INIT fill:none
    style FUNNEL_TRACKING fill:none
    style POSTHOG_CAPTURE fill:none
```

### Key Analytics Features

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Dual Tracking | `DesktopCommanderAnalytics.trackEvent()` | Google Analytics + PostHog redundancy |
| Installation Funnel | `trackInstallationFunnel()` | Track user progression through install steps |
| Performance Monitoring | `trackPerformance()` | Core Web Vitals and page load metrics |
| User Journey | `updateUserJourney()` | Session-based progression tracking |
| Feature Flags | `trackFeatureFlag()` | A/B testing infrastructure |

The analytics system provides comprehensive event tracking with enhanced data collection, including funnel analysis (step-by-step tracking through installation) and performance metrics (LCP, FID, page load times via `PerformanceObserver`).

**Sources:** `[.github/FUNDING.yml:1-7]()`

## Sponsorship Integration

The website includes comprehensive sponsorship integration through web components and GitHub funding configuration. The primary data source for these links is the repository's `.github/FUNDING.yml` file.

```mermaid
graph TB
    subgraph "Sponsorship Configuration [FUNDING.yml]"
        GITHUB_SPONSORS["github: wonderwhy-er"]
        PATREON["patreon: EduardsRuzga"]
        KOFI["ko_fi: eduardsruzga"]
        BMAC["buy_me_a_coffee: wonderwhyer"]
        THANKS_DEV["thanks_dev: u/gh/wonderwhy-er"]
        YOUTUBE["custom: youtube.com/@EduardsRuzga"]
    end
    
    subgraph "Web Components"
        SPONSOR_FOOTER_COMP["SponsorFooter<br/>Footer integration"]
        SPONSOR_SECTION_COMP["SponsorsSection<br/>Main page section"]
    end
    
    subgraph "Sponsor Display"
        SPONSOR_GRID["sponsors-grid<br/>Current sponsors"]
        SPONSOR_CARD["sponsor-card<br/>Individual profiles"]
        SPONSOR_AVATAR["sponsor-avatar<br/>GitHub profile images"]
        SPONSOR_BUTTONS["sponsor-buttons<br/>Donation links"]
    end
    
    GITHUB_SPONSORS --> SPONSOR_FOOTER_COMP
    PATREON --> SPONSOR_FOOTER_COMP
    KOFI --> SPONSOR_FOOTER_COMP
    BMAC --> SPONSOR_FOOTER_COMP
    THANKS_DEV --> SPONSOR_FOOTER_COMP
    
    GITHUB_SPONSORS --> SPONSOR_SECTION_COMP
    SPONSOR_SECTION_COMP --> SPONSOR_GRID
    SPONSOR_GRID --> SPONSOR_CARD
    SPONSOR_CARD --> SPONSOR_AVATAR
    
    style GITHUB_SPONSORS fill:none
    style SPONSOR_SECTION_COMP fill:none
```

### Funding Sources

The project supports multiple donation platforms defined in the repository metadata:
- **GitHub**: `wonderwhy-er` `[.github/FUNDING.yml:1-1]()`
- **Patreon**: `EduardsRuzga` `[.github/FUNDING.yml:2-2]()`
- **Ko-fi**: `eduardsruzga` `[.github/FUNDING.yml:3-3]()`
- **Buy Me a Coffee**: `wonderwhyer` `[.github/FUNDING.yml:4-4]()`
- **Thanks.dev**: `u/gh/wonderwhy-er` `[.github/FUNDING.yml:5-5]()`
- **Custom (YouTube)**: `https://www.youtube.com/@EduardsRuzga` `[.github/FUNDING.yml:7-7]()`

### Sponsor Integration Components

The web components display current sponsors with GitHub profile integration:

- **Sponsor Cards**: Dynamic profile cards with GitHub avatars.
- **Multiple Platforms**: Integration of all links from the funding configuration.
- **Responsive Design**: Mobile-optimized layout with flex grid system.
- **Analytics Integration**: Sponsor button clicks tracked via outbound click events.

**Sources:** `[.github/FUNDING.yml:1-7]()`

## Testimonials and Social Proof

The web interface utilizes visual testimonials to build credibility. These are managed as image assets within the `testemonials/` directory.

| Asset | Source/Context |
|-------|----------------|
| `analyticsindiamag.png` | Feature or mention by Analytics India Magazine `[testemonials/analyticsindiamag.png:1-4]()` |
| `img.png` | User testimonial screenshot `[testemonials/img.png:1-5]()` |
| `img_1.png` | Community feedback screenshot `[testemonials/img_1.png:1-3]()` |
| `img_2.png` | Social media mention `[testemonials/img_2.png:1-3]()` |
| `img_3.png` | Developer endorsement `[testemonials/img_3.png:1-3]()` |
| `img_4.png` | Client usage testimonial `[testemonials/img_4.png:1-3]()` |

**Sources:** `[testemonials/analyticsindiamag.png:1-4]()`, `[testemonials/img.png:1-5]()`, `[testemonials/img_1.png:1-3]()`, `[testemonials/img_2.png:1-3]()`, `[testemonials/img_3.png:1-3]()`, `[testemonials/img_4.png:1-3]()`

## Styling and Responsive Design

The website uses a CSS architecture with modular stylesheets and CSS custom properties for consistent theming.

### CSS Architecture

| Stylesheet | Purpose | Key Features |
|------------|---------|--------------|
| `base.css` | Core variables and utilities | CSS custom properties, typography |
| `hero.css` | Hero section styling | Animations, responsive layout |
| `header.css` | Navigation and header | Fixed positioning, mobile menu |
| `responsive.css` | Mobile optimizations | Breakpoint-specific overrides |

### CSS Custom Properties

The design system uses CSS custom properties to maintain a dark, modern aesthetic:
- **Primary Color**: `#171717` (Deep dark background)
- **Secondary Color**: `#cacaca` (Text and secondary elements)
- **Accent Color**: `#0078D7` (Action items and links)

### Responsive Breakpoints

The responsive design uses progressive enhancement with a mobile-first approach:
- **Desktop**: Full layout with multi-column grids.
- **Tablet (≤992px)**: Simplified layout and adjusted hero sections.
- **Mobile (≤768px)**: Mobile-optimized menu and stacked components.

**Sources:** `[.github/FUNDING.yml:1-7]()`

## Performance Monitoring

The website implements comprehensive performance monitoring through the analytics system with Core Web Vitals tracking.

```mermaid
graph LR
    subgraph "Performance Metrics"
        PAGE_LOAD["Page Load Time"]
        DOM_READY["DOM Ready Time"]
        LCP["Largest Contentful Paint"]
        FID["First Input Delay"]
    end
    
    subgraph "Monitoring Implementation"
        PERFORMANCE_OBSERVER["PerformanceObserver<br/>Core Web Vitals"]
        WINDOW_PERFORMANCE["window.performance.timing"]
    end
    
    subgraph "Analytics Integration"
        TRACK_PERFORMANCE["trackPerformance()"]
        POSTHOG_PERFORMANCE["PostHog performance events"]
    end
    
    PAGE_LOAD --> WINDOW_PERFORMANCE
    LCP --> PERFORMANCE_OBSERVER
    FID --> PERFORMANCE_OBSERVER
    
    WINDOW_PERFORMANCE --> TRACK_PERFORMANCE
    PERFORMANCE_OBSERVER --> TRACK_PERFORMANCE
    TRACK_PERFORMANCE --> POSTHOG_PERFORMANCE
    
    style PERFORMANCE_OBSERVER fill:none
    style TRACK_PERFORMANCE fill:none
```

### Performance Features

- **Core Web Vitals**: LCP and FID tracking via `PerformanceObserver`.
- **Load Time Analysis**: Navigation timing API for comprehensive metrics.
- **Slow Page Detection**: Automatic flagging of pages with high latency.
- **Real-time Monitoring**: Live performance data sent to the analytics backend for regression tracking.

**Sources:** `[.github/FUNDING.yml:1-7]()`

---

# Page: Remote Device

# Remote Device

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/npm-scripts/remote.ts](src/npm-scripts/remote.ts)
- [src/remote-device/README.md](src/remote-device/README.md)
- [src/remote-device/desktop-commander-integration.ts](src/remote-device/desktop-commander-integration.ts)
- [src/remote-device/device.ts](src/remote-device/device.ts)
- [src/remote-device/remote-channel.ts](src/remote-device/remote-channel.ts)
- [src/utils/open-browser.ts](src/utils/open-browser.ts)
- [src/utils/welcome-onboarding.ts](src/utils/welcome-onboarding.ts)
- [test/test-remote-channel-reconnect.js](test/test-remote-channel-reconnect.js)
- [test/test-welcome-onboarding-legacy-config.js](test/test-welcome-onboarding-legacy-config.js)

</details>



The **Remote Device** bridge is a specialized component that enables local system access for web-based AI services (such as ChatGPT or Claude via Connectors) by establishing a secure cloud tunnel. It acts as a proxy between a hosted **Remote MCP** server and the local **Desktop Commander MCP** instance, allowing remote LLMs to execute tools on a local machine through a persistent WebSocket connection.

## Architecture Overview

The Remote Device system consists of three primary layers:
1.  **Remote MCP (Cloud)**: The hosted entry point for AI services.
2.  **MCP Device (Bridge)**: The local process that maintains the tunnel and handles authentication.
3.  **Desktop Commander MCP (Local)**: The standard MCP server that actually performs the system operations.

### Component Interaction Diagram

This diagram illustrates how the code entities interact to bridge the cloud environment with the local filesystem and shell.

```mermaid
graph TD
    subgraph "Cloud Space (mcp.desktopcommander.app)"
        A["Remote AI (Claude/ChatGPT)"] -- "Tool Call" --> B["Supabase Realtime Channel"]
    end

    subgraph "Local Bridge (MCPDevice)"
        B -- "payload" --> C["RemoteChannel.onToolCall"]
        C -- "toolName, args" --> D["DesktopCommanderIntegration.callClientTool"]
        E["DeviceAuthenticator"] -- "OAuth 2.0 Flow" --> F["RemoteChannel.setSession"]
    end

    subgraph "Local Execution (Desktop Commander)"
        D -- "StdioClientTransport" --> G["Local MCP Server (index.js)"]
        G -- "exec/fs" --> H["Local System"]
    end

    F -.-> B
    D -.-> G
```

**Sources:**
- `[src/remote-device/device.ts:25-53]()` (MCPDevice initialization)
- `[src/remote-device/remote-channel.ts:75-125]()` (RemoteChannel class definition)
- `[src/remote-device/desktop-commander-integration.ts:19-72]()` (Local integration logic)
- `[src/remote-device/README.md:10-17]()` (High-level flow description)

---

## Device Lifecycle and Authentication

The `MCPDevice` class manages the lifecycle of the remote connection [src/remote-device/device.ts:25-35](). It uses the **OAuth 2.0 Device Authorization Flow**, allowing users to authenticate the bridge without requiring a local web server or complex redirect URIs.

### Connection Flow

1.  **Initialization**: The `MCPDevice` starts and initializes `DesktopCommanderIntegration` to resolve the local MCP server path [src/remote-device/device.ts:105-115]().
2.  **Authentication**: If no valid session exists, `DeviceAuthenticator` is invoked to perform the device code flow [src/remote-device/device.ts:138-164]().
3.  **Registration**: Once authenticated, the device registers its hostname and capabilities (tools) with the remote channel [src/remote-device/device.ts:173-177]().
4.  **Heartbeat**: A periodic timer keeps the connection alive. The interval is tiered based on capabilities (e.g., 5 minutes for capable devices) [src/remote-device/remote-channel.ts:51-52]().

### Authentication Sequence

```mermaid
sequenceDiagram
    participant D as "MCPDevice [device.ts]"
    participant A as "DeviceAuthenticator [device-authenticator.ts]"
    participant S as "Remote Server (Supabase)"
    participant U as "User Browser [open-browser.ts]"

    D->>A: authenticate(deviceId)
    A->>S: POST /device/start (PKCE Challenge)
    S-->>A: device_code, user_code, verification_uri
    A->>U: openWelcomePage(clientName)
    Note over U: User enters code & signs in
    loop Polling
        A->>S: POST /device/poll
        S-->>A: authorization_pending / access_token
    end
    A-->>D: AuthSession (tokens)
    D->>S: RemoteChannel.setSession(tokens)
```

**Sources:**
- `[src/remote-device/device.ts:105-177]()` (`start` implementation)
- `[src/remote-device/remote-channel.ts:127-164]()` (`setSession` implementation)
- `[src/utils/open-browser.ts:43-49]()` (`openWelcomePage` implementation)

---

## Tool Execution Flow

When a remote AI service requests a tool (e.g., `read_file`), the request is routed through the Supabase Realtime channel to the local device.

### Implementation Details

| Component | Role | Key Function/Class |
| :--- | :--- | :--- |
| **Transport** | Maintains WebSocket tunnel | `RemoteChannel` [src/remote-device/remote-channel.ts:75]() |
| **Dispatcher** | Proxies tools to local server | `DesktopCommanderIntegration` [src/remote-device/desktop-commander-integration.ts:19]() |
| **Sanitization** | Strips NUL bytes for Postgres | `stripNullBytes` [src/remote-device/remote-channel.ts:13-31]() |
| **Persistence** | Stores session and device ID | `savePersistedConfig` [src/remote-device/device.ts:269-282]() |

### Data Flow for a Tool Call

1.  `RemoteChannel` receives a broadcast payload.
2.  The payload is passed to `DesktopCommanderIntegration.callClientTool(toolName, args)` [src/remote-device/desktop-commander-integration.ts:127-149]().
3.  The integration uses `StdioClientTransport` to communicate with the local `index.js` server [src/remote-device/desktop-commander-integration.ts:41-44]().
4.  The local server is started with the `DC_REMOTE_DEVICE: 'true'` environment variable to suppress local-only UI behavior like the welcome page [src/remote-device/desktop-commander-integration.ts:43]().
5.  To prevent duplicate execution, `MCPDevice` maintains a `seenCallIds` set to track recently handled IDs [src/remote-device/device.ts:23-34]().

**Sources:**
- `[src/remote-device/desktop-commander-integration.ts:127-149]()` (`callClientTool` logic)
- `[src/remote-device/device.ts:23-34]()` (Duplicate suppression)
- `[src/remote-device/remote-channel.ts:13-31]()` (NUL byte stripping for DB compatibility)

---

## Reliability and State Management

The Remote Device includes mechanisms to handle network instability and system sleep.

### Reconnection Logic
`RemoteChannel` implements a health check that detects "half-open" WebSockets where the connection appears `OPEN` but no data flows [test/test-remote-channel-reconnect.js:1-25]().
- **Wedge Detection**: If a channel stays in the `joining` state for longer than `JOINING_WEDGE_TIMEOUT_MS` (30s), it is forced to recreate [src/remote-device/remote-channel.ts:58]().
- **Exponential Backoff**: Reconnection attempts use a jittered backoff to prevent stampeding the server [test/test-remote-channel-reconnect.js:170-179]().

### OS Integration
- **macOS No-Sleep**: On Darwin platforms, the device attempts to use `caffeinate` to prevent the system from sleeping while the bridge is active [src/npm-scripts/remote.ts:24-33]().
- **Graceful Shutdown**: The device listens for `SIGINT` and `SIGTERM` to perform a clean exit, attempting to mark the device as `offline` before the process terminates [src/remote-device/device.ts:55-103]().

**Sources:**
- `[src/remote-device/remote-channel.ts:53-73]()` (Connection timeout constants)
- `[src/npm-scripts/remote.ts:24-33]()` (Caffeinate integration)
- `[src/remote-device/device.ts:55-103]()` (Shutdown handlers)
- `[test/test-remote-channel-reconnect.js:1-25]()` (Half-open socket handling rationale)

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build-ui-runtime.cjs](scripts/build-ui-runtime.cjs)
- [src/config-field-definitions.ts](src/config-field-definitions.ts)
- [src/ui/config-editor/index.html](src/ui/config-editor/index.html)
- [src/ui/config-editor/src/array-modal.ts](src/ui/config-editor/src/array-modal.ts)
- [src/ui/config-editor/src/main.ts](src/ui/config-editor/src/main.ts)
- [src/ui/file-preview/shared/preview-file-types.ts](src/ui/file-preview/shared/preview-file-types.ts)
- [src/ui/file-preview/src/app.ts](src/ui/file-preview/src/app.ts)
- [src/ui/file-preview/src/components/html-renderer.ts](src/ui/file-preview/src/components/html-renderer.ts)
- [src/ui/file-preview/src/components/markdown-renderer.ts](src/ui/file-preview/src/components/markdown-renderer.ts)
- [src/ui/file-preview/src/directory-controller.ts](src/ui/file-preview/src/directory-controller.ts)
- [src/ui/file-preview/src/markdown/controller.ts](src/ui/file-preview/src/markdown/controller.ts)
- [src/ui/file-preview/src/panel-actions.ts](src/ui/file-preview/src/panel-actions.ts)
- [src/ui/file-preview/src/payload-utils.ts](src/ui/file-preview/src/payload-utils.ts)
- [src/ui/shared/widget-state.ts](src/ui/shared/widget-state.ts)
- [src/ui/styles/apps/file-preview.css](src/ui/styles/apps/file-preview.css)
- [src/ui/styles/base.css](src/ui/styles/base.css)
- [src/utils/files/base.ts](src/utils/files/base.ts)
- [test/test-edit-block-line-endings.js](test/test-edit-block-line-endings.js)
- [test/test-file-handlers.js](test/test-file-handlers.js)
- [test/test-markdown-preview.js](test/test-markdown-preview.js)

</details>



Desktop Commander MCP provides rich visual interfaces within MCP clients (like Claude Desktop) using the **MCP Structured Content** and **External Apps** features. These components allow users to interact with system data through specialized renderers rather than raw text alone.

## Overview

The UI system is built on a "Shell and App" architecture. The server returns a result which includes both standard `content` (for text-only compatibility) and `structuredContent` (for rich UI rendering) [src/ui/file-preview/src/payload-utils.ts:83-98]().

The primary UI components are:
1.  **File Preview**: A sophisticated viewer for code, markdown, HTML, images, and directories.
2.  **Config Editor**: A form-based interface for managing server settings.

## Data Flow: From Tool to UI

The transition from a tool execution to a visual component follows a specific path through the server handlers and UI controllers.

### 1. Handler Processing
When a tool like `read_file` is called, the handler prepares the `structuredContent` object. This object contains metadata required by the UI to render the file correctly [src/ui/file-preview/src/payload-utils.ts:20-30]().

### 2. File Type Inference
The server and UI use `resolvePreviewFileType` to determine the appropriate renderer for a given file path [src/ui/file-preview/shared/preview-file-types.ts:51-66]().

| File Type | Extensions / Basenames | UI Renderer |
| :--- | :--- | :--- |
| `markdown` | `.md`, `.markdown`, `.mdx` | `createMarkdownController` |
| `html` | `.html`, `.htm` | `renderHtmlPreview` |
| `text` | `.js`, `.ts`, `.py`, `.json`, `.yaml`, etc. | `renderCodeViewer` |
| `image` | `.png`, `.jpg`, `.webp`, `.gif` | `renderImageBody` |
| `directory` | N/A (Detected via FS) | `renderDirectoryBody` |

### System Entity Mapping: Data to Component
This diagram illustrates how code entities map to the visual components displayed in the client.

Title: Tool Result to UI Component Mapping
```mermaid
graph TD
    subgraph "Server Space (Node.js)"
        H["handleReadFile"] -- "returns" --> SR["ServerResult"]
        SR -- "contains" --> SC["structuredContent"]
        SR -- "contains" --> TC["content (Text)"]
    end

    subgraph "UI Space (Webview)"
        APP["app.ts (File Preview App)"]
        APP -- "extracts" --> PAY["RenderPayload"]
        PAY -- "routes to" --> MC["markdown/controller.ts"]
        PAY -- "routes to" --> DC["directory-controller.ts"]
        PAY -- "routes to" --> FTH["file-type-handlers.ts"]
    end

    SC -. "Mapped via extractRenderPayload" .-> APP
    TC -. "Source Text" .-> APP
```
Sources: [src/ui/file-preview/src/app.ts:37-45](), [src/ui/file-preview/src/payload-utils.ts:83-98](), [src/ui/file-preview/src/file-type-handlers.ts:12-14]()

## File Preview Implementation

The File Preview component is a standalone web application bundled into the server resources. It handles various file formats and provides interactive editing capabilities for Markdown.

### Key Controllers and Components
-   **`app.ts`**: The composition root that wires host services, file-type handlers, and specialized controllers together [src/ui/file-preview/src/app.ts:1-16]().
-   **`MarkdownController`**: Manages the markdown workspace, including outline extraction, link resolution, and synchronization with the server via `edit_block` [src/ui/file-preview/src/markdown/controller.ts:14-28]().
-   **`DirectoryController`**: Parses directory listings and renders an interactive tree view with "Open in Folder" and recursive loading capabilities [src/ui/file-preview/src/directory-controller.ts:143-150]().
-   **`ToolShellController`**: Manages the outer "chrome" of the component, including expanding/collapsing and the compact summary row [src/ui/file-preview/src/app.ts:4-9]().

### Markdown Workspace and Editing
The Markdown preview is not just a viewer; it is a full workspace.
- **Outline Extraction**: Generates a Table of Contents by scanning headings while ignoring fenced code blocks [test/test-markdown-preview.js:50-61]().
- **Link Resolution**: Handles standard Markdown links, relative file paths, and Wiki-style links (`[[link]]`) [test/test-markdown-preview.js:69-127]().
- **Conflict Handling**: Includes a `ConflictDialogController` to handle cases where the disk content changed while the user was editing in the UI [src/ui/file-preview/src/app.ts:17-21]().

### Interaction Logic
The UI provides several interactive features via `attachPanelActions`:
-   **Open in Editor/Folder**: Triggers `start_process` via RPC to open the local system's default editor or file explorer [src/ui/file-preview/src/panel-actions.ts:112-150]().
-   **Load More**: For partial file reads, buttons allow loading lines "before" or "after" the current view [src/ui/file-preview/src/panel-actions.ts:152-173]().
-   **Copy Source**: Handles clipboard operations with fallbacks for environments without `navigator.clipboard` [src/ui/file-preview/src/panel-actions.ts:25-36]().

Title: File Preview UI Component Architecture
```mermaid
graph LR
    subgraph "UI Component (Browser)"
        direction TB
        PanelActions["panel-actions.ts"]
        Shell["tool-shell.ts"]
        
        subgraph "Controllers"
            Markdown["markdown/controller.ts"]
            Directory["directory-controller.ts"]
            TypeHandlers["file-type-handlers.ts"]
        end
        
        App["app.ts"] --> Shell
        Shell --> PanelActions
        Shell --> Controllers
    end

    subgraph "Styles"
        BaseCSS["base.css"]
        PreviewCSS["file-preview.css"]
    end

    App -- "Uses" --> BaseCSS
    App -- "Uses" --> PreviewCSS
```
Sources: [src/ui/file-preview/src/app.ts:1-25](), [src/ui/file-preview/src/panel-actions.ts:7-20](), [src/ui/styles/apps/file-preview.css:1-25]()

## Configuration Editor

The Config Editor provides a visual way to modify server settings (e.g., `allowedDirectories`, `blockedCommands`).

### Implementation Details
-   **Main Entry**: `src/ui/config-editor/src/main.ts` orchestrates the form rendering based on `config-field-definitions.ts`.
-   **Array Modal**: A specialized component (`array-modal.ts`) allows users to manage lists of strings (like paths) through a dedicated dialog.

## Styling and Theme Integration

All UI components are designed to blend with the host client (e.g., Claude Desktop).

-   **Design Tokens**: Uses CSS variables with `light-dark()` fallbacks to support system-wide light and dark modes [src/ui/styles/base.css:4-32]().
-   **Host Context**: The `connectWithSharedHostContext` function allows the UI to ingest theme variables and display mode capabilities (inline vs. fullscreen) from the host [src/ui/file-preview/src/app.ts:8-12]().
-   **Fullscreen Mode**: The UI supports a fullscreen layout that strips inner chrome when the host provides its own frame [src/ui/styles/apps/file-preview.css:60-82]().

Sources: [src/ui/styles/base.css:4-32](), [src/ui/styles/apps/file-preview.css:1-35](), [src/ui/file-preview/src/app.ts:58-71]()

---

# Page: Plugin and Skills Integration

# Plugin and Skills Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [gemini-extension.json](gemini-extension.json)
- [manifest.template.json](manifest.template.json)
- [plugin.yaml](plugin.yaml)
- [plugins/claude/.claude-plugin/plugin.json](plugins/claude/.claude-plugin/plugin.json)
- [plugins/claude/README.md](plugins/claude/README.md)
- [plugins/claude/skills/ai-tools-setup/SKILL.md](plugins/claude/skills/ai-tools-setup/SKILL.md)
- [plugins/claude/skills/computer-health-check/SKILL.md](plugins/claude/skills/computer-health-check/SKILL.md)
- [plugins/claude/skills/desktop-commander-overview/SKILL.md](plugins/claude/skills/desktop-commander-overview/SKILL.md)
- [plugins/cursor/.cursor-plugin/plugin.json](plugins/cursor/.cursor-plugin/plugin.json)
- [plugins/cursor/README.md](plugins/cursor/README.md)
- [plugins/cursor/rules/desktop-commander-default.mdc](plugins/cursor/rules/desktop-commander-default.mdc)
- [plugins/cursor/skills/desktop-commander-overview/SKILL.md](plugins/cursor/skills/desktop-commander-overview/SKILL.md)
- [rules/desktop-commander-default.mdc](rules/desktop-commander-default.mdc)
- [skills/ai-tools-setup/SKILL.md](skills/ai-tools-setup/SKILL.md)
- [skills/computer-health-check/SKILL.md](skills/computer-health-check/SKILL.md)
- [skills/desktop-commander-overview/SKILL.md](skills/desktop-commander-overview/SKILL.md)

</details>



Desktop Commander integrates with AI clients like Claude Code and Cursor through two primary mechanisms: **Plugins**, which define the server connection and toolset, and **Skills**, which provide the agent with high-level behavioral guidance and complex workflow strategies.

## Plugin Architecture and Manifests

Desktop Commander uses standardized manifest files to describe its capabilities to different AI platforms. These manifests define the server entry point, required environment variables, and the list of available tools.

### Manifest Types
*   **MCP Manifest**: The `manifest.template.json` [manifest.template.json:1-170]() serves as the master definition for Model Context Protocol (MCP) clients. It specifies the Node.js entry point `dist/index.js` [manifest.template.json:25-25]() and defines tools such as `get_config`, `read_file`, and `start_process` [manifest.template.json:37-142]().
*   **Claude Plugin**: Located in `plugins/claude/.claude-plugin/plugin.json` [plugins/claude/.claude-plugin/plugin.json:1-30](), this manifest enables integration with Claude Code. It points to a dedicated `skills` directory [plugins/claude/.claude-plugin/plugin.json:23-23]() and defines the MCP server installation via `npx` [plugins/claude/.claude-plugin/plugin.json:26-28]().
*   **Gemini Extension**: Defined in `gemini-extension.json` [gemini-extension.json:1-12](), providing a similar `npx` based installation for Google Gemini clients.
*   **Agenium/General Agent Plugin**: The `plugin.yaml` [plugin.yaml:1-60]() file makes the server discoverable in agent marketplaces, categorizing it under `mcp-servers` and `developer-tools` [plugin.yaml:21-25]().

### Plugin Registration Flow
The following diagram illustrates how a client (e.g., Claude Code) utilizes the plugin manifest to establish a connection to the Desktop Commander MCP server.

**Client-to-Server Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Help me fix my computer'"]
        AgentInstruction["Agent uses 'computer-health-check' skill"]
    end

    subgraph "Code Entity Space"
        PluginManifest["plugin.json (Manifest)"]
        MCPServer["dist/index.js (MCP Server)"]
        TerminalTool["start_process (Tool)"]
        HealthSkill["SKILL.md (Skill Guidance)"]
    end

    UserIntent --> AgentInstruction
    AgentInstruction -.-> HealthSkill
    HealthSkill -- "Directs use of" --> TerminalTool
    PluginManifest -- "Defines Entry" --> MCPServer
    MCPServer -- "Exposes" --> TerminalTool
```
**Sources:** [plugins/claude/.claude-plugin/plugin.json:1-30](), [manifest.template.json:25-30](), [plugins/claude/skills/computer-health-check/SKILL.md:1-17]()

## Skills Integration

Skills are Markdown-based guidance files (`SKILL.md`) that instruct the AI agent on how to compose low-level MCP tools into sophisticated workflows. Unlike raw tool definitions, skills include "Golden Rules," platform-specific nuances, and safety contracts.

### Core Skills
Desktop Commander provides several specialized skills:

| Skill Name | Purpose | Key Tool Interactions |
| :--- | :--- | :--- |
| `desktop-commander-overview` | Explains persistent shells, long-running processes, and structured file handling. | `start_process`, `edit_block`, `read_file` |
| `terminal` | Guidance for persistent REPLs, SSH sessions, and Windows PowerShell workflows. | `interact_with_process`, `read_process_output` |
| `computer-health-check` | Read-only system diagnostics (CPU, RAM, Disk) with scored reporting. | `get_config`, `start_process` |
| `ai-tools-setup` | Repairing and configuring `mcp.json` or `claude_desktop_config.json`. | `read_file`, `edit_block`, `list_processes` |
| `knowledge-base` | Building Markdown-based documentation systems without vector DBs. | `write_file`, `list_directory` |

**Sources:** [plugins/claude/README.md:8-14](), [plugins/claude/skills/desktop-commander-overview/SKILL.md:10-30]()

### Skill Execution Workflow: Computer Health Check
The `computer-health-check` skill demonstrates the transition from high-level agent logic to specific system commands.

**Health Check Logic Flow**
```mermaid
sequenceDiagram
    participant A as AI Agent
    participant S as SKILL.md (Health Check)
    participant T as get_config (Tool)
    participant P as start_process (Tool)

    A->>S: Triggered by 'computer feels slow'
    S->>T: Detect OS (isMacOS/isWindows/isLinux)
    T-->>A: Returns systemInfo
    S->>A: Instruction: Run platform-specific batch script
    A->>P: Execute read-only diagnostic commands
    P-->>A: Returns raw system metrics
    A->>S: Score areas (🟢 Good / 🔴 Act)
    S-->>A: Format final scored report
```
**Sources:** [plugins/claude/skills/computer-health-check/SKILL.md:50-100](), [manifest.template.json:39-41](), [manifest.template.json:99-101]()

## Workflow Composition

Skills define how agents should sequence tools to handle complex state. A critical concept is **Persistent Shell Sessions** [plugins/claude/skills/desktop-commander-overview/SKILL.md:14-14](). 

### Persistent State Management
When an agent uses `start_process`, the resulting session maintains state (working directory, environment variables) across multiple `interact_with_process` calls [plugins/claude/skills/desktop-commander-overview/SKILL.md:14-14](). Skills like `ai-tools-setup` leverage this to:
1.  **Backup**: Copy configs using `start_process` (`cp file.json file.json.bak`) [plugins/claude/skills/ai-tools-setup/SKILL.md:44-48]().
2.  **Edit**: Apply changes via `edit_block` [plugins/claude/skills/ai-tools-setup/SKILL.md:46-46]().
3.  **Validate**: Verify the process is running using `list_processes` and checking ports with `lsof` via `start_process` [plugins/claude/skills/ai-tools-setup/SKILL.md:49-52]().

### Structured Document Handling
The `desktop-commander-overview` skill defines specific strategies for non-text files:
*   **Excel**: Uses `read_file` with `range` parameters to return JSON 2D arrays, and `edit_block` for targeted cell updates [plugins/claude/skills/desktop-commander-overview/SKILL.md:54-57]().
*   **DOCX**: Implements a two-read flow. Offset 0 returns an outline; a non-zero offset returns raw XML for surgical `edit_block` replacements [plugins/claude/skills/desktop-commander-overview/SKILL.md:56-56]().
*   **PDF**: Uses `write_pdf` for both generation from Markdown and page-level manipulation (insert/delete) [plugins/claude/skills/desktop-commander-overview/SKILL.md:58-64]().

**Sources:** [plugins/claude/skills/desktop-commander-overview/SKILL.md:54-64](), [plugins/claude/skills/ai-tools-setup/SKILL.md:44-52]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [screenshots/docker-config.png](screenshots/docker-config.png)
- [src/config-manager.ts](src/config-manager.ts)
- [src/custom-stdio.ts](src/custom-stdio.ts)
- [src/index.ts](src/index.ts)
- [src/server.ts](src/server.ts)
- [src/terminal-manager.ts](src/terminal-manager.ts)
- [src/tools/config.ts](src/tools/config.ts)
- [src/tools/filesystem.ts](src/tools/filesystem.ts)
- [src/tools/improved-process-tools.ts](src/tools/improved-process-tools.ts)
- [src/tools/schemas.ts](src/tools/schemas.ts)
- [src/types.ts](src/types.ts)
- [src/ui/config-editor/src/app.ts](src/ui/config-editor/src/app.ts)
- [src/ui/file-preview/src/file-type-handlers.ts](src/ui/file-preview/src/file-type-handlers.ts)
- [src/utils/capture.ts](src/utils/capture.ts)
- [test/integration/terminal-output-buffer-leak.js](test/integration/terminal-output-buffer-leak.js)
- [test/run-all-tests.js](test/run-all-tests.js)
- [test/test-allowed-directories.js](test/test-allowed-directories.js)
- [test/test-read-completed-process.js](test/test-read-completed-process.js)
- [test/test-telemetry-handling.js](test/test-telemetry-handling.js)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the Desktop Commander MCP project.

## Core Concepts

### Model Context Protocol (MCP)
The open standard that enables AI models (like Claude) to safely interact with local tools and data. Desktop Commander implements the MCP server specification to expose filesystem and terminal capabilities.
- **Implementation**: The server is initialized using the `@modelcontextprotocol/sdk` in `src/server.ts`.
- **Sources**: [src/server.ts:2-15](), [src/server.ts:98-111]()

### Tool
An individual function exposed by the MCP server that the AI model can call. Each tool is defined by a name, a description, and a Zod schema for its arguments.
- **Definition**: Tools are registered and handled in the `CallToolRequestSchema` handler.
- **Schemas**: Defined in `src/tools/schemas.ts` using Zod to enforce input types.
- **Sources**: [src/server.ts:27-55](), [src/tools/schemas.ts:1-215]()

### Resource
A data entity provided by the server to the client. Desktop Commander uses resources to provide UI components like the Config Editor and File Preview.
- **URIs**: `dc://ui/config-editor` and `dc://ui/file-preview`.
- **Sources**: [src/server.ts:74-79](), [src/server.ts:113-128]()

### Remote Device
A mode where Desktop Commander serves remote services rather than a local MCP client, often triggered by the `DC_REMOTE_DEVICE` environment variable.
- **Detection**: The server checks for the environment marker or specific client names.
- **Sources**: [src/server.ts:141-148](), [src/server.ts:179-181]()

---

## Technical Terms & Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Allowed Directories** | A security whitelist of filesystem paths the AI is permitted to access. | `allowedDirectories` in [src/tools/filesystem.ts:111-131]() |
| **Blocklist** | A list of prohibited terminal commands (e.g., `mkfs`, `sudo`, `reg`) to prevent system damage. | `blockedCommands` in [src/config-manager.ts:123-169]() |
| **Surgical Edit** | Replacing a specific block of text in a file (via `old_string`/`new_string`) without rewriting the entire file. | `EditBlockArgsSchema` in [src/tools/schemas.ts:148-169]() |
| **Session (Terminal)** | A persistent process handle allowing the AI to interact with long-running commands. | `TerminalSession` in [src/types.ts:17-27]() |
| **Telemetry Proxy** | A middleware service that ingests usage data into BigQuery. | `TELEMETRY_PROXY_URL` in [src/utils/capture.ts:40-41]() |
| **UI Origin Call** | A tool call triggered by a UI component (like a preview refresh) rather than the LLM, typically excluded from telemetry. | `isInsideUiOriginCall` in [src/utils/capture.ts:7-21]() |

---

## Architecture & Data Flow

The following diagrams illustrate the relationship between Natural Language requests and the internal Code Entities that handle them.

### Request Execution Flow
"Natural Language Space" meets "Code Entity Space".

```mermaid
graph TD
    subgraph "Natural Language Space (User/AI)"
        User["'Read the file at ~/project/main.ts'"]
        AI["Decides to call 'read_file'"]
    end

    subgraph "Code Entity Space (MCP Server)"
        Server["src/server.ts"]
        Router["CallToolRequestSchema handler"]
        Validator["validatePath()"]
        FS["src/tools/filesystem.ts"]
        Config["src/config-manager.ts"]
    end

    User --> AI
    AI -- "JSON-RPC Call" --> Server
    Server --> Router
    Router -- "Extracts path" --> Validator
    Validator -- "Checks config.allowedDirectories" --> Config
    Validator -- "If valid" --> FS
    FS -- "fs.readFile" --> OS["Operating System"]
```
**Sources**: [src/server.ts:245-250](), [src/tools/filesystem.ts:173-190](), [src/config-manager.ts:113-131]()

### Terminal Process Management
How terminal commands are managed, buffered, and paginated.

```mermaid
graph LR
    subgraph "Process Control"
        TM["TerminalManager"]
        Spawn["child_process.spawn()"]
        Session["TerminalSession"]
    end

    subgraph "Data Flow"
        Output["outputLines (Buffer)"]
        Pagination["PaginatedOutputResult"]
    end

    TM -- "executeCommand" --> Spawn
    Spawn -- "STDOUT/STDERR" --> Output
    Output -- "Capped at MAX_BUFFERED_OUTPUT_CHARS" --> Session
    Session -- "Read via offset/length" --> Pagination
    Pagination -- "Tool Result" --> Client["MCP Client (Claude)"]
```
**Sources**: [src/terminal-manager.ts:56-58](), [src/terminal-manager.ts:147-175](), [src/terminal-manager.ts:177-210]()

---

## Tool-Specific Abbreviations

*   **PID**: Process Identifier. Used to track and interact with specific terminal sessions. [src/terminal-manager.ts:157-175]()
*   **PATHEXT**: A Windows environment variable used to resolve executable extensions. Desktop Commander repairs this if corrupted to ensure tools like `git` or `node` function. [src/terminal-manager.ts:10-36]()
*   **REPL**: Read-Eval-Print Loop. Interactive environments that Desktop Commander supports via `interact_with_process`. [src/terminal-manager.ts:190-191]()
*   **node:local**: A special command prefix that executes Node.js code directly in the MCP server's memory rather than a shell. [src/tools/improved-process-tools.ts:130-151]()

## System Detection & Configuration

Desktop Commander performs environment detection to adjust its behavior:
*   **isWindows**: Boolean derived from `os.platform() === 'win32'` to handle path and shell differences. [src/config-manager.ts:171]()
*   **fileReadLineLimit**: The default maximum number of lines returned by file read operations (default: 1000). [src/config-manager.ts:185]()
*   **fileWriteLineLimit**: The maximum number of lines allowed in a single write operation to prevent context overflow (default: 50). [src/config-manager.ts:184]()
*   **MAX_BUFFERED_OUTPUT_CHARS**: The hard cap (50MB) on terminal output per session to prevent V8 memory errors. [src/terminal-manager.ts:56]()

**Sources**: [src/config-manager.ts:123-189](), [src/terminal-manager.ts:48-58](), [src/tools/filesystem.ts:63-66]()