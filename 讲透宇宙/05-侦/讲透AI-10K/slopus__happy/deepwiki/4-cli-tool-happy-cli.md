<!-- source: DeepWiki mcp.deepwiki.com · repo slopus/happy · page 4 CLI Tool (happy-cli) · fetched 2026-11-19 -->

# CLI Tool (happy-cli)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/happy-cli/package.json](packages/happy-cli/package.json)
- [packages/happy-cli/src/api/apiSession.ts](packages/happy-cli/src/api/apiSession.ts)
- [packages/happy-cli/src/daemon/controlServer.ts](packages/happy-cli/src/daemon/controlServer.ts)
- [packages/happy-cli/src/daemon/run.ts](packages/happy-cli/src/daemon/run.ts)
- [packages/happy-cli/src/index.ts](packages/happy-cli/src/index.ts)
- [packages/happy-cli/src/modules/common/registerCommonHandlers.ts](packages/happy-cli/src/modules/common/registerCommonHandlers.ts)
- [packages/happy-cli/src/openclaw/runOpenClaw.ts](packages/happy-cli/src/openclaw/runOpenClaw.ts)
- [packages/happy-cli/src/persistence.ts](packages/happy-cli/src/persistence.ts)
- [packages/happy-cli/src/ui/doctor.ts](packages/happy-cli/src/ui/doctor.ts)

</details>



This document covers the **happy-cli** package (published to npm as `happy-coder`), which provides a command-line wrapper around AI coding agents such as Claude Code and Codex. The CLI intercepts agent I/O, encrypts messages, and forwards them to the Happy server for remote access. For information about remote session control without running agents locally, see [Remote Agent CLI (happy-agent)](#6). For details about how messages are encrypted and transmitted, see [Encryption & Zero-Knowledge Architecture](#3.3) and [Session Protocol](#3.2).

---

## Package Overview

The **happy-cli** package wraps AI coding agents, enabling remote monitoring and control from mobile/web clients. It acts as a transparent proxy layer between the user's terminal and the AI agent, capturing all interactions and synchronizing them through the Happy backend.

**Key capabilities:**
- Wraps `claude` and `codex` commands as drop-in replacements [packages/happy-cli/src/index.ts:11-35]()
- Encrypts and forwards agent I/O to Happy server [packages/happy-cli/src/api/apiSession.ts:5-15]()
- Supports background daemon for persistent sessions [packages/happy-cli/src/daemon/run.ts:46-109]()
- Provides stable and dev mode isolation for concurrent testing [packages/happy-cli/package.json:72-84]()
- Implements Session Protocol for unified message representation [packages/happy-cli/src/api/apiSession.ts:28-47]()

**Sources:** [packages/happy-cli/package.json:1-150](), [packages/happy-cli/src/index.ts:1-100]()

---

## Package Structure and Binaries

```mermaid
graph TB
    subgraph "Published Package: happy-coder"
        PkgJSON["package.json<br/>name: happy"]
        BinHappy["bin/happy.mjs<br/>Main CLI entry"]
        BinMCP["bin/happy-mcp.mjs<br/>MCP bridge entry"]
        Dist["dist/<br/>Compiled TypeScript"]
        Scripts["scripts/<br/>env-wrapper.cjs<br/>setup-dev.cjs<br/>link-dev.cjs"]
    end
    
    subgraph "CLI Command Mappings"
        HappyCmd["$ happy<br/>Wraps claude"]
        HappyCodex["$ happy codex<br/>Wraps codex"]
        HappyMCP["$ happy-mcp<br/>MCP stdio bridge"]
    end
    
    subgraph "Source Structure"
        SrcIndex["src/index.ts<br/>Command parser"]
        SrcClaude["src/claude/runClaude.ts<br/>Claude wrapper"]
        SrcCodex["src/commands/codexCommand.ts<br/>Codex wrapper"]
        SrcAPI["src/api/apiSession.ts<br/>ApiSessionClient"]
        SrcDaemon["src/daemon/run.ts<br/>Daemon management"]
    end
    
    BinHappy --> SrcIndex
    BinMCP --> SrcCodex
    SrcIndex --> SrcClaude
    SrcIndex --> SrcCodex
    SrcClaude --> SrcAPI
    SrcCodex --> SrcAPI
    
    HappyCmd -.->|executes| BinHappy
    HappyCodex -.->|executes| BinHappy
    HappyMCP -.->|executes| BinMCP
```

**Binary entry points:**
- `happy` - Main CLI command at [packages/happy-cli/package.json:15]()
- `happy-mcp` - MCP bridge at [packages/happy-cli/package.json:16]()

**Exports:**
- Main module: `./dist/index.cjs` [packages/happy-cli/package.json:18]()
- Library module: `./dist/lib.cjs` [packages/happy-cli/package.json:35]()
- MCP bridge: `./dist/codex/happyMcpStdioBridge.cjs` [packages/happy-cli/package.json:45]()

**Sources:** [packages/happy-cli/package.json:11-52](), [packages/happy-cli/src/index.ts:1-100]()

---

## Agent Wrapping Architecture

The CLI wraps AI agents by spawning them as child processes and intercepting their stdio streams. Messages are converted to Session Protocol envelopes and sent to the server encrypted.

```mermaid
graph LR
    subgraph "User Terminal"
        UserInput["User Input<br/>stdin"]
        UserOutput["User Output<br/>stdout/stderr"]
    end
    
    subgraph "Happy CLI Process"
        CLI["happy command<br/>src/index.ts"]
        ClaudeRunner["runClaude()<br/>src/claude/runClaude.ts"]
        CodexRunner["handleCodexCommand()<br/>src/commands/codexCommand.ts"]
        OpenClawRunner["runOpenClaw()<br/>src/openclaw/runOpenClaw.ts"]
        ApiSession["ApiSessionClient<br/>src/api/apiSession.ts"]
        Encryption["encrypt()<br/>src/api/encryption.ts"]
    end
    
    subgraph "AI Agent Child Process"
        ClaudeProcess["claude process"]
        CodexProcess["codex process"]
        OpenClawProcess["openclaw process"]
    end
    
    subgraph "Server Communication"
        Socket["Socket.IO Client<br/>WebSocket transport"]
        REST["Axios HTTP Client<br/>POST /v3/sessions/:id/messages"]
    end
    
    UserInput --> CLI
    CLI -->|spawn| ClaudeProcess
    CLI -->|spawn| CodexProcess
    
    ClaudeProcess -->|stdout/stderr| ClaudeRunner
    OpenClawProcess -->|WebSocket| OpenClawRunner
    
    ClaudeRunner --> ApiSession
    CodexRunner --> ApiSession
    OpenClawRunner --> ApiSession
    
    ApiSession --> Encryption
    Encryption --> Socket
    Encryption --> REST
    
    ClaudeProcess --> UserOutput
```

**Key components:**

| Component | File | Role |
|-----------|------|------|
| `runClaude` | [src/claude/runClaude.ts:11]() | Spawns Claude process and manages turn tracking. |
| `handleCodexCommand` | [src/commands/codexCommand.ts:35]() | Handles logic for OpenAI Codex agent integration. |
| `runOpenClaw` | [src/openclaw/runOpenClaw.ts:133]() | Integrates with OpenClaw gateway via WebSocket. |
| `ApiSessionClient` | [src/api/apiSession.ts:75]() | Core class for session lifecycle and encryption. |

**Sources:** [packages/happy-cli/src/index.ts:11-127](), [packages/happy-cli/src/api/apiSession.ts:75-126](), [packages/happy-cli/src/openclaw/runOpenClaw.ts:133-220]()

---

## Session Protocol Message Flow

The CLI converts agent-specific message formats into a unified format (`ACPMessageData`) before transmission.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent<br/>(claude/codex/openclaw)"
    participant Runner as "Agent Runner<br/>runClaude/runOpenClaw"
    participant API as "ApiSessionClient"
    participant Encrypt as "Encryption Layer"
    participant Server as "Happy Server"
    
    Agent->>Runner: Raw Agent Output<br/>(JSON Lines / WebSocket)
    Runner->>API: mapToSessionEnvelopes()
    Note over API: ev.t = "tool-call-start"<br/>callId = "..."
    API->>Encrypt: encrypt(sessionKey, envelope)
    Encrypt->>Server: POST /v3/sessions/:id/messages<br/>{content: base64(encrypted)}
```

**Unified Message Types (`ACPMessageData`):**
- `message` / `thinking`: Core text and reasoning. [packages/happy-cli/src/api/apiSession.ts:30-32]()
- `tool-call` / `tool-result`: Interactions with external tools. [packages/happy-cli/src/api/apiSession.ts:34-35]()
- `file-edit`: File system modifications. [packages/happy-cli/src/api/apiSession.ts:37]()
- `terminal-output`: Command line results. [packages/happy-cli/src/api/apiSession.ts:39]()

**Sources:** [packages/happy-cli/src/api/apiSession.ts:28-47](), [packages/happy-cli/src/openclaw/runOpenClaw.ts:190-220]()

---

## Data Directory Structure

The CLI stores configuration, credentials, and logs in a home directory. Two modes are supported: **stable** (default `~/.happy/`) and **dev** (`~/.happy-dev/`) for isolated testing.

**Key configuration files:**

| File | Purpose | Reference |
|------|---------|-----------|
| `settings.json` | User configuration and machine ID. | [src/persistence.ts:79]() |
| `access.key` | Encrypted authentication credentials. | [src/persistence.ts:210]() |
| `daemon.state.json` | Running daemon process information. | [src/persistence.ts:70]() |
| `*.log` | Log files stored in `logsDir`. | [src/ui/doctor.ts:48]() |

**Mode selection:**
Isolation is achieved by setting the `HAPPY_HOME_DIR` environment variable, often handled via the `env-wrapper.cjs` script. [packages/happy-cli/package.json:73-74]()

**Sources:** [packages/happy-cli/src/persistence.ts:7-133](), [packages/happy-cli/src/ui/doctor.ts:22-46]()

---

## Command Line Interface

### Main Commands

The `happy` command supports multiple sub-commands for agent wrapping, daemon control, and session management. [packages/happy-cli/src/index.ts:53-127]()

```bash
# Basic agent wrapping
happy                    # Wraps 'claude' command
happy codex              # Wraps 'codex' command

# Daemon management
happy daemon start       # Start background daemon
happy daemon stop        # Stop daemon
happy daemon status      # Check daemon status

# Authentication
happy auth login         # Handle authentication flow
happy auth status        # Check current auth state

# Utilities
happy doctor             # Run diagnostics
happy doctor clean       # Kill runaway happy processes
```

**Sources:** [packages/happy-cli/src/index.ts:53-127](), [packages/happy-cli/package.json:76-84]()

---

## Daemon Architecture

The daemon is a background process that manages active sessions and provides a local control API. [packages/happy-cli/src/daemon/run.ts:46]()

```mermaid
graph TB
    subgraph "Daemon Process [src/daemon/run.ts]"
        DaemonMain["startDaemon()"]
        ControlServer["startDaemonControlServer()<br/>src/daemon/controlServer.ts"]
        PIDMap["pidToTrackedSession<br/>Map"]
    end
    
    subgraph "Control Endpoints"
        ListSessions["/list"]
        StopSession["/stop-session"]
        SpawnSession["/spawn-session"]
    end
    
    subgraph "Session Processes"
        Claude["Claude Session"]
        Codex["Codex Session"]
    end
    
    DaemonMain --> ControlServer
    ControlServer --> ListSessions
    ControlServer --> StopSession
    ControlServer --> SpawnSession
    
    SpawnSession -->|"exec"| Claude
    SpawnSession -->|"exec"| Codex
    Claude -.->|"webhook"| ControlServer
```

**Control Server Endpoints:**
- `POST /list`: Returns all tracked sessions. [packages/happy-cli/src/daemon/controlServer.ts:60]()
- `POST /stop-session`: Terminates a specific session. [packages/happy-cli/src/daemon/controlServer.ts:87]()
- `POST /spawn-session`: Spawns a new agent session (Claude, Codex, Gemini, or OpenClaw). [packages/happy-cli/src/daemon/controlServer.ts:107]()
- `POST /session-started`: Webhook for sessions to report their startup. [packages/happy-cli/src/daemon/controlServer.ts:38]()

**Sources:** [packages/happy-cli/src/daemon/run.ts:46-160](), [packages/happy-cli/src/daemon/controlServer.ts:14-192]()

---

## Development Mode Isolation

The CLI supports running stable (production) and development versions simultaneously with completely isolated data directories via `HAPPY_VARIANT`. [packages/happy-cli/src/daemon/run.ts:34]()

### Environment Wrapper Scripts
The `package.json` defines scripts to wrap the environment for both modes:
- `stable`: Uses standard configuration. [packages/happy-cli/package.json:73]()
- `dev:variant`: Uses `HAPPY_VARIANT=dev` and isolated paths. [packages/happy-cli/package.json:74]()

**Sources:** [packages/happy-cli/package.json:72-84](), [packages/happy-cli/src/daemon/run.ts:31-44]()

---

## Session Management

The `ApiSessionClient` class manages the lifecycle of a session, including Socket.IO connections and message synchronization. [packages/happy-cli/src/api/apiSession.ts:75]()

**Key implementation details:**
- **RPC Handling**: Manages remote procedure calls (e.g., file system access, shell execution) via `RpcHandlerManager`. [packages/happy-cli/src/api/apiSession.ts:121-127]()
- **Synchronization**: Uses `InvalidateSync` for flushing the outbox and fetching messages. [packages/happy-cli/src/api/apiSession.ts:117-118]()
- **Reconnection**: Implements "smart reconnect" logic. [packages/happy-cli/src/api/apiSession.ts:169]()
- **Security**: Validates paths for shell and file operations. [packages/happy-cli/src/modules/common/registerCommonHandlers.ts:145-150]()

**Sources:** [packages/happy-cli/src/api/apiSession.ts:75-176](), [packages/happy-cli/src/modules/common/registerCommonHandlers.ts:136-180]()

---

## Installation & Build Commands

For detailed installation steps, see [Installation & Configuration](#4.1).

**Core scripts:**
- `npm run build`: Cleans and builds the package using `pkgroll`. [packages/happy-cli/package.json:63]()
- `npm run test`: Builds and runs the Vitest suite. [packages/happy-cli/package.json:64]()
- `npm run doctor`: Runs diagnostics for the CLI and daemon. [packages/happy-cli/package.json:87]()

**Sources:** [packages/happy-cli/package.json:60-91]()

---

