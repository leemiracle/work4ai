# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/metrics-graphana/SKILL.md](.agents/skills/metrics-graphana/SKILL.md)
- [.github/logotype-light.png](.github/logotype-light.png)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [package.json](package.json)
- [packages/codium/.gitignore](packages/codium/.gitignore)
- [packages/codium/electron.vite.config.ts](packages/codium/electron.vite.config.ts)
- [packages/codium/package.json](packages/codium/package.json)
- [packages/codium/sources/app/components/terminal/TerminalHost.tsx](packages/codium/sources/app/components/terminal/TerminalHost.tsx)
- [packages/codium/sources/app/components/terminal/TerminalPane.tsx](packages/codium/sources/app/components/terminal/TerminalPane.tsx)
- [packages/codium/tsconfig.node.json](packages/codium/tsconfig.node.json)
- [packages/codium/tsconfig.web.json](packages/codium/tsconfig.web.json)
- [packages/happy-app/sources/components/ChatList.tsx](packages/happy-app/sources/components/ChatList.tsx)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



## What is Happy

Happy is a **distributed AI agent control platform** designed to provide remote access to powerful coding agents like Claude Code and Codex with **end-to-end encryption**. It allows developers to start an AI task on their workstation and monitor, approve, or take over the session from a mobile device, web browser, or another terminal.

The project is organized as a pnpm monorepo consisting of seven core packages:

| Package directory | Role |
|-------------------|------|
| `packages/happy-cli` | The main CLI wrapper (published as `happy`) for Claude, Codex, and Gemini. |
| `packages/happy-agent` | Remote control CLI (`@slopus/agent`) for programmatic session management. |
| `packages/happy-app` | Multi-platform client (iOS, Android, Web) built with Expo. |
| `packages/happy-server` | Backend for encrypted synchronization and real-time routing. |
| `packages/happy-wire` | Shared protocol definitions and TypeScript types. |
| `packages/happy-app-logs` | Utility for application log management. |
| `packages/codium` | Electron-based desktop application for native AI coding experiences. |

Sources: [package.json:27-37](), [pnpm-workspace.yaml:1-9](), [README.md:67-73]()

---

## Key Features

- **Mobile & Web Access**: Check progress on AI builds via the iOS/Android apps or web client while away from your desk. [README.md:61-61]()
- **Push Notifications**: Receive alerts when an agent requires manual permission or hits an error. [README.md:62-62]()
- **Instant Handoff**: Switch control between mobile and desktop seamlessly with a single keypress. [README.md:63-63]()
- **Zero-Knowledge Security**: All code and conversation data are end-to-end encrypted. The server only stores ciphertext it cannot decrypt. [README.md:64-64]()
- **Agent Agnostic**: Supports wrapping multiple agents including `claude` and `codex`. [README.md:49-53]()

---

## High-Level Architecture

Happy operates on a **Session-based model**. A session represents a live conversation between a user and an AI agent, tied to a specific machine and working directory.

### System Component Interaction

The following diagram illustrates how the various code entities across the monorepo interact through the central server hub.

```mermaid
graph TB
    subgraph LocalMachine["Local Workstation"]
        HCLI["packages/happy-cli"]
        DAEMON["Daemon Process"]
        AGENT["AI Agent (Claude/Codex)"]
        HCLI --> DAEMON
        DAEMON <--> AGENT
    end

    subgraph Clients["Control Clients"]
        HAPP["packages/happy-app (Expo)"]
        CODIUM["packages/codium (Electron)"]
        HAGENT["packages/happy-agent (CLI)"]
    end

    SERVER["packages/happy-server<br/>(Fastify + Socket.IO)"]
    
    DAEMON <-->|"E2E Encrypted<br/>Socket.IO + REST"| SERVER
    HAPP <-->|"E2E Encrypted<br/>Socket.IO + REST"| SERVER
    CODIUM <-->|"E2E Encrypted<br/>Socket.IO"| SERVER
    HAGENT -->|"REST API"| SERVER

    classDef package fill:none,stroke-width:2px;
    class HCLI,HAPP,SERVER,HAGENT,CODIUM package;
```

### Bridging Natural Language to Code Entities

This diagram maps system concepts to specific classes and files within the codebase to assist in navigation.

```mermaid
graph LR
    subgraph "Logic & Protocol"
        SE["SessionEnvelope<br/>(happy-wire)"]
        ASC["ApiSessionClient<br/>(happy-cli)"]
        SYNC["Sync Class<br/>(happy-app)"]
    end

    subgraph "Storage & State"
        MMKV["MMKV Storage<br/>(happy-app)"]
        PGLITE["PGlite / Prisma<br/>(happy-server)"]
        JOTAI["Jotai Atoms<br/>(codium)"]
    end

    ASC -- "Sends" --> SE
    SE -- "Received by" --> SYNC
    SYNC -- "Persists to" --> MMKV
    SERVER_ENTITY["happy-server"] -- "Persists to" --> PGLITE
    CODIUM_ENTITY["codium"] -- "Manages UI with" --> JOTAI

    style SE stroke-dasharray: 5 5
```

Sources: [packages/happy-app/sources/components/ChatList.tsx:16-25](), [packages/codium/package.json:83-85](), [package.json:44-56]()

---

## Detailed Documentation Sections

To dive deeper into specific parts of the system, please refer to the following child pages:

### [Monorepo Structure](#1.1)
Details the `pnpm` workspace organization, dependency management (including `onlyBuiltDependencies` for native modules like `node-pty` and `better-sqlite3`), and the purpose of each of the seven packages.
*See [Monorepo Structure](#1.1) for more.*

### [System Components](#1.2)
A deep dive into the individual components:
- **happy-cli**: The Node.js wrapper that manages the lifecycle of AI sessions.
- **happy-app**: The React Native/Expo frontend that handles decryption and UI rendering.
- **happy-server**: The Fastify backend that routes encrypted traffic.
- **codium**: The new Electron-based desktop interface.
- **happy-agent**: The lightweight CLI for remote automation.
*See [System Components](#1.2) for more.*

Sources: [package.json:27-37](), [package.json:44-56](), [packages/codium/package.json:1-12]()

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dev-environments.md](docs/dev-environments.md)
- [environments/environments.ts](environments/environments.ts)
- [package.json](package.json)
- [packages/codium/.gitignore](packages/codium/.gitignore)
- [packages/codium/electron.vite.config.ts](packages/codium/electron.vite.config.ts)
- [packages/codium/package.json](packages/codium/package.json)
- [packages/codium/sources/app/components/terminal/TerminalHost.tsx](packages/codium/sources/app/components/terminal/TerminalHost.tsx)
- [packages/codium/sources/app/components/terminal/TerminalPane.tsx](packages/codium/sources/app/components/terminal/TerminalPane.tsx)
- [packages/codium/tsconfig.node.json](packages/codium/tsconfig.node.json)
- [packages/codium/tsconfig.web.json](packages/codium/tsconfig.web.json)
- [packages/happy-app-logs/package.json](packages/happy-app-logs/package.json)
- [packages/happy-app-logs/src/server.ts](packages/happy-app-logs/src/server.ts)
- [packages/happy-app-logs/tsconfig.json](packages/happy-app-logs/tsconfig.json)
- [packages/happy-app/sources/sync/serverConfig.ts](packages/happy-app/sources/sync/serverConfig.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This page documents the **pnpm workspace** organization of the Happy monorepo, including the seven core packages, their interdependencies, workspace configuration, and build script delegation. For details on individual components and their functionality, see [System Components](1.2). For build and release processes, see [Build System & Release](10).

---

## Package Organization

The Happy monorepo is organized as a **pnpm workspace** containing seven packages under the `packages/` directory. Each package serves a distinct role in the distributed AI agent control platform, ranging from core libraries to desktop applications.

| Package | Published Name | Type | Description |
|---------|---------------|------|-------------|
| `packages/happy-app` | Not published | Application | React Native/Expo mobile and web client |
| `packages/happy-agent` | `@slopus/agent` | CLI Tool | Standalone CLI for remote session control |
| `packages/happy-cli` | `happy-coder` | CLI Tool | AI agent wrapper (Claude Code, Codex, Gemini) |
| `packages/happy-server` | Not published | Backend | Session management and encrypted sync server |
| `packages/happy-wire` | `@slopus/happy-wire` | Library | Shared protocol definitions and types |
| `packages/happy-app-logs` | Not published | Utility | Log management service for the mobile app |
| `packages/codium` | Not published | Desktop App | Electron-based desktop interface for AI sessions |

**Sources:** [package.json:27-37](), [pnpm-workspace.yaml:1-8]()

---

## Workspace Configuration

The monorepo's workspace configuration is defined in the root `package.json` and `pnpm-workspace.yaml`. The system enforces the use of **pnpm 10.11.0** [package.json:58]().

### Package Declaration

The workspace explicitly includes all seven packages to allow cross-package dependency resolution and shared `node_modules`.

```yaml
packages:
  - "packages/happy-app"
  - "packages/happy-agent"
  - "packages/happy-cli"
  - "packages/happy-server"
  - "packages/happy-wire"
  - "packages/happy-app-logs"
  - "packages/codium"
```

**Sources:** [pnpm-workspace.yaml:1-8]()

### Native Dependency Handling

The workspace uses `onlyBuiltDependencies` to whitelist packages that require native compilation. This is critical for tools like `node-pty` (used in Codium for terminal emulation) and `better-sqlite3`.

```json
"onlyBuiltDependencies": [
    "better-sqlite3",
    "electron",
    "node-pty",
    "prisma",
    "@prisma/client"
]
```

**Sources:** [package.json:44-56]()

---

## Workspace Dependency Graph

`happy-wire` serves as the foundational dependency, consumed by all other packages for protocol consistency. The new `codium` package introduces a desktop-specific stack while still relying on the core protocol.

### Diagram: Package Dependencies

```mermaid
graph TB
    subgraph Core["Core Protocol"]
        Wire["packages/happy-wire<br/>@slopus/happy-wire<br/>(Shared Types)"]
    end
    
    subgraph CLITools["CLI Tools"]
        CLI["packages/happy-cli<br/>happy-coder"]
        Agent["packages/happy-agent<br/>@slopus/agent"]
    end
    
    subgraph Apps["User Interfaces"]
        App["packages/happy-app<br/>(Mobile/Web)"]
        Codium["packages/codium<br/>(Electron Desktop)"]
    end
    
    subgraph Backend["Infrastructure"]
        Server["packages/happy-server"]
        Logs["packages/happy-app-logs"]
    end
    
    CLI --> Wire
    Agent --> Wire
    App --> Wire
    Server --> Wire
    Codium --> Wire
    Logs --> App
    
    CLI -.->|"runtime sync"| Server
    Agent -.->|"remote control"| Server
    App -.->|"state sync"| Server
```

**Sources:** [package.json:27-37](), [pnpm-lock.yaml:16-115]()

---

## Directory Structure

The monorepo layout includes environments for local development and specialized configurations for the Electron-based Codium.

### Diagram: Filesystem Layout

```mermaid
graph TB
    Root["/"]
    
    Packages["packages/"]
    Scripts["scripts/"]
    Envs["environments/"]
    
    Root --> Packages
    Root --> Scripts
    Root --> Envs
    Root --> RootPkg["package.json"]
    Root --> PnpmLock["pnpm-lock.yaml"]
    
    Packages --> HappyApp["happy-app/"]
    Packages --> HappyAgent["happy-agent/"]
    Packages --> HappyCLI["happy-cli/"]
    Packages --> HappyServer["happy-server/"]
    Packages --> HappyWire["happy-wire/"]
    Packages --> HappyLogs["happy-app-logs/"]
    Packages --> Codium["codium/"]
    
    Codium --> CodiumSrc["sources/"]
    CodiumSrc --> CodiumBoot["boot/ (Main/Preload)"]
    CodiumSrc --> CodiumApp["app/ (Renderer)"]
    
    Envs --> EnvData["data/ (Isolated Homes)"]
    Envs --> EnvTS["environments.ts"]
```

### Key Directories

| Path | Purpose |
|------|---------|
| `packages/` | Workspace packages (7 total) [package.json:27-37]() |
| `environments/` | Isolated dev environments with unique `HAPPY_HOME_DIR` [environments/environments.ts:13-15]() |
| `scripts/` | Build and release orchestration (`release.cjs`, `postinstall.cjs`) [package.json:6,10]() |
| `packages/codium/sources/boot` | Electron Main and Preload process entry points [packages/codium/electron.vite.config.ts:11,19]() |

---

## Root Scripts and Environment Management

The root `package.json` provides a comprehensive suite of scripts for managing the monorepo and its isolated development environments.

### Diagram: Environment-Aware Execution

```mermaid
graph LR
    Dev["Developer"]
    EnvManager["environments.ts"]
    
    Dev -->|"pnpm env:use"| EnvManager
    Dev -->|"pnpm env:cli"| EnvManager
    
    EnvManager -->|"Configures"| EnvVars["HAPPY_HOME_DIR<br/>HAPPY_SERVER_URL<br/>HAPPY_PROJECT_DIR"]
    
    EnvVars -->|"Injected Into"| HappyCLI["happy-cli"]
    EnvVars -->|"Injected Into"| HappyServer["happy-server"]
```

### Script Definitions

#### Workspace Delegation
- **`pnpm cli`**: Runs `happy-cli` via pnpm filter [package.json:5]().
- **`pnpm codium`**: Starts Codium in development mode [package.json:8]().
- **`pnpm app-logs`**: Starts the log management server [package.json:9]().

#### Environment Management (`pnpm env:*`)
The `environments/environments.ts` script manages isolated development stacks. Each environment has its own:
- **`HAPPY_HOME_DIR`**: Isolated configuration and key storage [docs/dev-environments.md:15]().
- **Allocated Ports**: Dynamic port allocation for the server and Expo [environments/environments.ts:57-72]().
- **Project Fixture**: A copy of `lab-rat-todo-project` for testing [environments/environments.ts:145-150]().

**Sources:** [package.json:11-25](), [docs/dev-environments.md:7-20]()

---

## Codium Package Structure

`packages/codium` is a specialized Electron package using `electron-vite`. It is structured to handle the three-process model of Electron (Main, Preload, Renderer).

- **Main Process**: Located in `sources/boot/main/index.ts`. It manages window lifecycle and native integrations like `node-pty` [packages/codium/electron.vite.config.ts:11]().
- **Preload Script**: Located in `sources/boot/preload/index.ts`. It exposes safe IPC bridges to the renderer, such as `window.pty` for terminal access [packages/codium/electron.vite.config.ts:19](), [packages/codium/sources/app/components/terminal/TerminalPane.tsx:19]().
- **Renderer**: A React application located in `sources/`. It uses `jotai` for state management and `react-router-dom` for navigation [packages/codium/package.json:83,99]().

**Sources:** [packages/codium/electron.vite.config.ts:1-38](), [packages/codium/package.json:1-115]()

---

## Summary

The Happy monorepo leverages **pnpm workspaces** to coordinate seven specialized packages. The architecture centers on `happy-wire` for protocol definitions, while the `environments/` system provides high-fidelity isolation for development. The addition of `codium` expands the monorepo into native desktop territory, utilizing `electron-vite` to manage complex multi-process builds while sharing core logic with the rest of the Happy ecosystem.

**Sources:** [package.json:1-59](), [pnpm-workspace.yaml:1-8](), [environments/environments.ts:1-110]()

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/metrics-graphana/SKILL.md](.agents/skills/metrics-graphana/SKILL.md)
- [.github/logotype-light.png](.github/logotype-light.png)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/README.md](docs/README.md)
- [docs/multi-process.md](docs/multi-process.md)
- [docs/realtime-sync-and-rpc.md](docs/realtime-sync-and-rpc.md)
- [docs/voice-architecture.md](docs/voice-architecture.md)
- [package.json](package.json)
- [packages/codium/.gitignore](packages/codium/.gitignore)
- [packages/codium/electron.vite.config.ts](packages/codium/electron.vite.config.ts)
- [packages/codium/package.json](packages/codium/package.json)
- [packages/codium/sources/app/components/terminal/TerminalHost.tsx](packages/codium/sources/app/components/terminal/TerminalHost.tsx)
- [packages/codium/sources/app/components/terminal/TerminalPane.tsx](packages/codium/sources/app/components/terminal/TerminalPane.tsx)
- [packages/codium/tsconfig.node.json](packages/codium/tsconfig.node.json)
- [packages/codium/tsconfig.web.json](packages/codium/tsconfig.web.json)
- [packages/happy-app/sources/components/ChatList.tsx](packages/happy-app/sources/components/ChatList.tsx)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



## Purpose and Scope

This page describes the role of each package in the Happy monorepo: `happy-cli` (the AI agent wrapper), `happy-app` (the Expo mobile/web UI), `happy-server` (the encrypted sync backend), `happy-agent` (the remote control CLI), `happy-wire` (the shared protocol types layer), and `codium` (the Electron desktop application).

For information about the monorepo workspace structure, see page 1.1. For detailed documentation on each component, see the respective child pages.

## Component Overview

The Happy system consists of seven packages organized as a pnpm workspace monorepo. Five are user-facing runtime components; one is a shared types library; one is a specialized log viewer.

| Package Directory | Published Name | Binary | Primary Responsibility |
|---|---|---|---|
| `packages/happy-cli` | `happy` | `happy`, `happy-mcp` | Wraps AI agent CLIs (Claude Code, Codex, Gemini) and synchronizes sessions with the server via encrypted WebSocket/REST. |
| `packages/happy-app` | _(private)_ | _(n/a)_ | React Native/Expo mobile (iOS/Android) and web UI for remote session monitoring and control. |
| `packages/happy-server` | _(private)_ | _(n/a)_ | Fastify/Socket.IO backend; stores encrypted session data and routes real-time updates. |
| `packages/happy-agent` | `@slopus/agent` | `happy-agent` | Standalone remote-control CLI for scripting and CI; creates, queries, and stops sessions. |
| `packages/codium` | _(private)_ | _(n/a)_ | Electron-based desktop application providing a native interface for AI coding sessions. |
| `packages/happy-wire` | `@slopus/happy-wire` | _(n/a)_ | Shared TypeScript types and Zod schemas for protocol definitions. |
| `packages/happy-app-logs`| _(private)_ | _(n/a)_ | Specialized log viewer for application debugging. |

**Sources:** [package.json:27-36](), [pnpm-workspace.yaml:1-9](), [README.md:67-73]()

## `happy-cli` — AI Agent Wrapper

Published to npm as `happy`. The user runs `happy` instead of `claude` or `happy codex` instead of `codex`.

### Key Responsibilities

- **Agent process management**: Spawns and controls agent subprocesses (Claude Code, Codex, Gemini) via `runAcp` and `AcpBackend`.
- **Session lifecycle**: Manages session metadata and agent state through the `ApiSessionClient`.
- **Message protocol**: Maps agent-specific output formats to the unified Session Protocol format.
- **Daemon**: Manages a background daemon process for long-running sessions, controlled via `daemon` commands.
- **Encryption**: Encrypts all outgoing session data using AES-256-GCM or legacy TweetNaCl secretbox.

**Sources:** [README.md:44-53](), [docs/cli-architecture.md:1-12](), [docs/session-protocol-claude.md:1-16]()

---

## `happy-app` — Mobile and Web UI

The Expo application targeting iOS, Android, and browser. Built with React Native + Expo Router + Zustand state management.

### Key Responsibilities

- **Session display**: Renders sessions list via `ChatList.tsx` and message history via `MessageView.tsx`.
- **Encrypted sync**: Decrypts all session data client-side. The `Sync` class orchestrates fetch/decrypt/store cycles.
- **State management**: Uses a Zustand store with `MMKV` persistence for offline-first operation.
- **Voice integration**: Features ElevenLabs voice assistant integration with VAD detection.

**Diagram: happy-app internal state management — bridging code entities**

```mermaid
graph TD
    Sync["Sync class<br/>sources/sync/sync.ts"]
    SessionSync["InvalidateSync&lt;Session&gt;<br/>sessionInvalidator"]
    MessageSync["InvalidateSync&lt;Messages&gt;<br/>messagesInvalidator"]
    ENC["encryption.ts<br/>decryptWithSessionKey()"]
    STORE["storage.ts<br/>useSession() / useSessionMessages()"]
    MMKV["MMKV<br/>react-native-mmkv"]
    SERVER["happy-server<br/>WebSocket + REST"]
    REDUCER["reducer.ts<br/>sessionsReducer()"]

    Sync --> SessionSync
    Sync --> MessageSync
    
    SessionSync -->|"fetch encrypted"| SERVER
    MessageSync -->|"fetch encrypted"| SERVER
    
    SessionSync --> ENC
    MessageSync --> ENC
    
    ENC --> REDUCER
    REDUCER -->|"apply updates"| STORE
    STORE <-->|"persist/load"| MMKV
    
    SERVER -->|"Socket.IO 'update'"| Sync
```

**Sources:** [packages/happy-app/sources/components/ChatList.tsx:1-25](), [docs/voice-architecture.md:1-20](), [docs/README.md:1-28]()

---

## `happy-server` — Encrypted Sync Backend

A Fastify + Socket.IO server. Stores only ciphertext.

### Key Responsibilities

- **WebSocket relay**: Routes `update` events from CLI to app clients via Socket.IO broadcast using the `eventRouter`.
- **Multi-process scaling**: Uses the Socket.IO Redis streams adapter to forward `io.to(...).emit(...)` between replicas.
- **RPC Routing**: Routes web-to-daemon requests through Socket.IO rooms named `rpc:<userId>:<method>`.
- **Presence tracking**: Resolves target sockets via `fetchSockets()` to handle cross-replica communication.

**Sources:** [docs/multi-process.md:1-152](), [docs/realtime-sync-and-rpc.md:1-20]()

---

## `codium` — Electron Desktop App

A native desktop interface for Happy sessions, built with Electron, Vite, and React.

### Key Responsibilities

- **Three-process model**: Utilizes Main, Preload, and Renderer processes for secure desktop execution.
- **PTY Integration**: Provides a native terminal experience via `node-pty`, exposed through the `window.pty` IPC bridge.
- **State management**: Uses Jotai atoms for reactive UI state.
- **IPC bridge**: Preload scripts expose `window.pty` and `window.win` APIs to the renderer.

**Sources:** [packages/codium/package.json:1-115](), [packages/codium/electron.vite.config.ts:1-38](), [packages/codium/tsconfig.node.json:1-11]()

---

## `happy-agent` — Remote Control CLI

A standalone CLI for scripting and CI pipelines.

### Key Responsibilities

- **Authentication**: Links to a Happy account via QR code flow, storing credentials in `~/.happy/agent.key`.
- **Session Control**: Provides commands like `list`, `create`, `send`, `history`, and `wait` (which blocks until the agent is idle).
- **Encryption**: Derives content keypairs and handles NaCl box encryption for secure session creation.

**Sources:** [README.md:71](), [package.json:30](), [docs/README.md:12-15]()

## Component Communication Architecture

**Diagram: Inter-component communication — actual file paths and protocols**

```mermaid
graph TB
    subgraph "Local Machine"
        CLI["happy-cli process<br/>packages/happy-cli"]
        AgentProc["AI Agent subprocess<br/>Claude Code / Codex"]
        Codium["codium Desktop App<br/>packages/codium"]
        PTY["node-pty<br/>window.pty IPC"]
    end
    
    subgraph "Backend Infrastructure"
        Server["happy-server<br/>packages/happy-server"]
        Redis["Redis Streams<br/>Socket.IO Adapter"]
    end
    
    subgraph "Client Devices"
        App["happy-app<br/>packages/happy-app"]
        Agent["happy-agent<br/>packages/happy-agent"]
    end
    
    CLI -->|"WebSocket / REST"| Server
    Codium --> PTY
    Codium -->|"REST / WebSocket"| Server
    
    App -->|"WebSocket / REST"| Server
    Agent -->|"REST / WebSocket"| Server
    
    Server <--> Redis
```

**Sources:** [docs/multi-process.md:12-34](), [packages/codium/electron.vite.config.ts:1-38](), [package.json:27-36]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/metrics-graphana/SKILL.md](.agents/skills/metrics-graphana/SKILL.md)
- [.github/logotype-light.png](.github/logotype-light.png)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [packages/happy-agent/.release-it.json](packages/happy-agent/.release-it.json)
- [packages/happy-agent/.release-it.notes.js](packages/happy-agent/.release-it.notes.js)
- [packages/happy-agent/README.md](packages/happy-agent/README.md)
- [packages/happy-agent/package.json](packages/happy-agent/package.json)
- [packages/happy-app/sources/components/ChatList.tsx](packages/happy-app/sources/components/ChatList.tsx)
- [packages/happy-cli/package.json](packages/happy-cli/package.json)
- [packages/happy-cli/src/api/apiSession.ts](packages/happy-cli/src/api/apiSession.ts)
- [packages/happy-wire/package.json](packages/happy-wire/package.json)

</details>



This page provides step-by-step instructions for installing and setting up the Happy system components. It covers installation of `happy-cli` (published as `happy`) and `happy-agent`, authentication workflows, and basic usage examples to get you running AI coding sessions with mobile/web access.

For high-level system architecture and component overview, see [Overview](#1). For comprehensive CLI documentation, see [CLI Tool (happy-cli)](#4). For remote agent control details, see [Remote Agent CLI (happy-agent)](#6).

---

## Prerequisites

Before installing Happy, ensure you have:

| Requirement | Version | Purpose |
|------------|---------|---------|
| **Node.js** | >= 20.0.0 | Runtime for CLI tools [packages/happy-agent/README.md:168-169]() |
| **pnpm** | >= 10.11.0 | Recommended package manager [packages/happy-cli/package.json:150-150]() |
| **Claude Code** or **Codex** | Latest | AI agent to wrap (install separately) [README.md:45-53]() |
| **Mobile/Web App** | Latest | For QR authentication and remote access [README.md:26-32]() |

**Sources:** [README.md:26-53](), [packages/happy-agent/README.md:168-169](), [packages/happy-cli/package.json:150-150]()

---

## Installation

### Installing happy-cli (happy)

The `happy-cli` package is published to npm as `happy` (migrated from `happy-coder`) and provides the `happy` command wrapper for Claude Code and Codex.

```bash
# Global installation (recommended for daily use)
npm install -g happy

# Verify installation
happy --version
```

The installation creates two binaries in your global npm bin directory:
- `happy` - Main CLI wrapper [packages/happy-cli/package.json:15-15]()
- `happy-mcp` - MCP bridge command [packages/happy-cli/package.json:16-16]()

**Sources:** [README.md:34-42](), [packages/happy-cli/package.json:14-17]()

---

### Installing happy-agent

The `happy-agent` package provides remote session control capabilities without running the agent locally.

```bash
# Global installation
npm install -g happy-agent

# Verify installation
happy-agent --version
```

**Sources:** [packages/happy-agent/README.md:7-19](), [packages/happy-agent/package.json:11-13]()

---

### Installing from Source (Development)

For development or testing unreleased features, clone and build from the monorepo:

```mermaid
graph LR
    Clone["git clone<br/>slopus/happy"] --> Install["pnpm install<br/>(root)"]
    Install --> Build["pnpm build<br/>(all workspaces)"]
    Build --> LinkCLI["pnpm link:dev<br/>(creates happy-dev)"]
    Build --> LinkAgent["cd packages/happy-agent<br/>pnpm link --global"]
    
    LinkCLI --> BinCLI["/usr/local/bin/happy-dev"]
    LinkAgent --> BinAgent["/usr/local/bin/happy-agent"]
```

**Sources:** [docs/CONTRIBUTING.md:54-60](), [docs/CONTRIBUTING.md:101-105]()

```bash
# Clone repository
git clone https://github.com/slopus/happy.git
cd happy

# Install dependencies
pnpm install

# Build the CLI
pnpm --filter happy build

# Create global happy-dev command for testing local changes
cd packages/happy-cli
pnpm link:dev
```

**Sources:** [docs/CONTRIBUTING.md:54-60](), [docs/CONTRIBUTING.md:91-105]()

---

## Initial Setup

### Mobile/Web App Setup

Before authenticating the CLI tools, install the Happy mobile or web app:

```mermaid
graph TB
    subgraph "Installation Options"
        iOS["iOS App<br/>App Store"]
        Android["Android App<br/>Google Play"]
        Web["Web App<br/>app.happy.engineering"]
    end
    
    iOS --> Account["Create Account<br/>or Login"]
    Android --> Account
    Web --> Account
    
    Account --> Ready["Ready for<br/>QR Authentication"]
```

**Sources:** [README.md:17-32]()

| Platform | Installation |
|----------|--------------|
| **iOS** | [App Store](https://apps.apple.com/us/app/happy-claude-code-client/id6748571505) |
| **Android** | [Google Play](https://play.google.com/store/apps/details?id=com.ex3ndr.happy) |
| **Web** | [https://app.happy.engineering](https://app.happy.engineering) |

---

### CLI Authentication Flow

The `happy` CLI uses QR code authentication to link with your Happy account. This is a one-time setup process.

```mermaid
sequenceDiagram
    participant CLI as "happy CLI<br/>~/.happy/access.key"
    participant Server as "Happy Server<br/>api.cluster-fluster.com"
    participant App as "Happy Mobile/Web App"
    
    CLI->>CLI: "happy auth login"
    CLI->>CLI: "Generate ephemeral keypair"
    CLI->>Server: "Request session-scoped token"
    Server-->>CLI: "QR Code Data"
    CLI->>CLI: "Display QR code in terminal"
    
    Note over App: User scans QR code
    App->>Server: "Authorize CLI access"
    Server->>CLI: "Socket.IO: Auth Success"
    
    CLI->>CLI: "Store encryption keys"
    CLI->>CLI: "Save to ~/.happy/access.key"
    CLI->>CLI: "Authentication complete ✓"
```

**Sources:** [packages/happy-cli/src/api/apiSession.ts:133-145](), [packages/happy-agent/README.md:21-36]()

Run the authentication command:

```bash
# Authenticate with Happy account
happy auth login

# The CLI displays a QR code - scan it with the Happy mobile/web app
```

**Data Isolation:**
The CLI keeps stable and development data completely separate to avoid configuration conflicts.

| Mode | Data Directory | Start Command |
|------|----------------|---------------|
| **Stable** | `~/.happy/` | `npm run stable:daemon:start` |
| **Development** | `~/.happy-dev/` | `npm run dev:daemon:start` |

**Sources:** [docs/CONTRIBUTING.md:109-118]()

---

### Agent Authentication Flow

The `happy-agent` CLI uses the same QR authentication flow but stores credentials specifically for remote control use cases.

```bash
# Authenticate happy-agent
happy-agent auth login

# Credentials are stored at ~/.happy/agent.key
happy-agent auth status
```

**Sources:** [packages/happy-agent/README.md:21-36]()

---

## First Steps

### Starting an AI Session

The `happy` command wraps `claude` or `codex`, intercepting the terminal output and syncing it to your mobile device via an end-to-end encrypted WebSocket connection.

```mermaid
graph LR
    User["User Terminal"] --> HappyBin["happy<br/>(bin/happy.mjs)"]
    HappyBin --> ApiSessionClient["ApiSessionClient<br/>(src/api/apiSession.ts)"]
    ApiSessionClient --> Agent["Claude Code / Codex"]
    
    ApiSessionClient --> Socket["Socket.IO<br/>(v1/updates)"]
    Socket --> Server["Happy Server"]
    Server --> App["Mobile/Web App"]
    
    subgraph "Data Flow"
        Agent -- "Raw Output" --> ApiSessionClient
        ApiSessionClient -- "SessionEnvelope" --> Socket
    end
```

**Sources:** [packages/happy-cli/src/api/apiSession.ts:75-145](), [README.md:44-53]()

```bash
# Use happy instead of your usual agent command
happy claude
# or
happy codex
```

**Sources:** [README.md:48-53]()

---

### Remote Control via happy-agent

The `happy-agent` tool allows you to interact with existing sessions or spawn new ones on remote machines.

```bash
# List all active sessions
happy-agent list --active

# Send a message to a session (supports ID prefix matching)
happy-agent send abc123def "Refactor the authentication logic" --wait

# Wait for an agent to finish its task
happy-agent wait abc123def --timeout 60
```

**Sources:** [packages/happy-agent/README.md:40-148]()

---

## Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `HAPPY_SERVER_URL` | API server URL | `https://api.cluster-fluster.com` |
| `HAPPY_HOME_DIR` | Directory for keys and logs | `~/.happy` |

**Sources:** [packages/happy-agent/README.md:152-155](), [docs/CONTRIBUTING.md:109-118]()

---

## Next Steps

- **Architecture Details:** See [Architecture](#3) for encryption and sync protocol details.
- **CLI Commands:** See [CLI Tool (happy-cli)](#4) for full `happy` command reference.
- **Agent Integration:** See [AI Agent Integration](#5) for how Happy maps agent outputs.

**Sources:** [README.md:67-73](), [docs/CONTRIBUTING.md:132-142]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/api.md](docs/api.md)
- [docs/backend-architecture.md](docs/backend-architecture.md)
- [docs/cli-architecture.md](docs/cli-architecture.md)
- [docs/encryption.md](docs/encryption.md)
- [docs/multi-process.md](docs/multi-process.md)
- [docs/protocol.md](docs/protocol.md)
- [docs/realtime-sync-and-rpc.md](docs/realtime-sync-and-rpc.md)
- [docs/voice-architecture.md](docs/voice-architecture.md)

</details>



Happy is a distributed platform designed for remote control of AI coding agents (Claude Code, Codex, Gemini) from mobile and web devices. The architecture prioritizes **end-to-end encryption (E2EE)**, ensuring that the server remains a "blind" relay for user content while providing real-time synchronization across devices.

## System Overview

The system is organized as a monorepo containing several specialized packages that communicate over a unified protocol.

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **happy-cli** | Node.js, TypeScript | Wraps AI agents (Claude, Codex), manages local sessions, and runs the background daemon. |
| **happy-server** | Fastify, Socket.IO, PostgreSQL | Routes encrypted messages, manages presence, and provides zero-knowledge storage. |
| **happy-app** | React Native (Expo) | Mobile/Web UI for remote agent control and real-time session monitoring. |
| **happy-agent** | Node.js | Standalone remote control CLI for programmatic session interaction. |
| **happy-wire** | TypeScript | Shared Zod schemas and protocol type definitions used by all components. |

**Sources:** [docs/backend-architecture.md:7-39](), [docs/cli-architecture.md:7-39](), [docs/README.md:1-28]()

## Core Architectural Patterns

### Distributed Communication Flow

```mermaid
graph TB
    subgraph "Local Environment"
        CLI["happy-cli<br/>(Daemon)"]
        Agent["AI Agent<br/>(Claude/Codex)"]
        PTY["node-pty<br/>(Terminal)"]
    end
    
    subgraph "Happy Server (Relay)"
        API["Fastify API<br/>socket.ts"]
        WS["Socket.IO<br/>rpcHandler.ts"]
        DB[("PostgreSQL<br/>Encrypted Blobs")]
        Redis[("Redis Streams<br/>Multi-process Sync")]
    end
    
    subgraph "Remote Clients"
        App["happy-app<br/>(Mobile/Web)"]
        RemoteCLI["happy-agent<br/>(Remote CLI)"]
    end
    
    Agent <--> PTY
    CLI <--> Agent
    CLI -- "Encrypted WS" --> WS
    App -- "Encrypted WS" --> WS
    RemoteCLI -- "Encrypted WS" --> WS
    WS <--> Redis
    API <--> DB
```

**Sources:** [docs/backend-architecture.md:7-39](), [docs/multi-process.md:13-33](), [docs/realtime-sync-and-rpc.md:1-22]()

### Component Roles
*   **CLI & Daemon**: The `happy-cli` acts as the primary host. It spawns the AI agent processes and uses an `ApiSessionClient` to bridge the agent's local output to the encrypted server relay. [docs/cli-architecture.md:193-215]()
*   **Server Relay**: The `happy-server` uses **Socket.IO rooms** to route messages. It is designed to scale horizontally using a **Redis streams adapter** for cross-replica event fan-out. [docs/multi-process.md:13-33]()
*   **State Synchronization**: Clients maintain local state via a sequence-based sync mechanism. The server assigns monotonic sequence numbers (`seq`) to updates, allowing clients to catch up after disconnects. [docs/protocol.md:10-20]()

## Subsystem Overviews

### Communication Layer
Happy uses a dual-channel approach: **HTTPS** for RESTful state fetching and **Socket.IO** for real-time events and point-to-point RPC. Connections are scoped (user, session, or machine) to minimize data exposure.
For details, see [Communication Layer](#3.1).

**Sources:** [docs/realtime-sync-and-rpc.md:11-28](), [docs/protocol.md:27-50]()

### Session Protocol
The platform uses a unified **Session Protocol** to normalize different agent outputs (Claude's JSON lines, Codex's MCP, etc.) into a single `SessionEnvelope` format. This includes support for text, tool calls, and file artifacts.
For details, see [Session Protocol](#3.2).

**Sources:** [docs/session-protocol.md:1-15](), [docs/protocol.md:74-117]()

### Encryption & Zero-Knowledge Architecture
Security is handled via a multi-tier E2EE scheme. Content is encrypted using **AES-256-GCM** (for newer data) or **TweetNaCl** (for legacy support). The server only sees base64-encoded encrypted blobs and never possesses the keys required to decrypt session content or agent states.
For details, see [Encryption & Zero-Knowledge Architecture](#3.3).

**Sources:** [docs/encryption.md:40-62](), [docs/encryption.md:157-195]()

### Message Flow & Synchronization
Message delivery utilizes an outbox pattern with optimistic updates. The `EventRouter` handles fan-out to all active clients (e.g., mobile app and web dashboard) while the server persists the encrypted history for late-joining clients.
For details, see [Message Flow & Synchronization](#3.4).

**Sources:** [docs/backend-architecture.md:206-222](), [docs/multi-process.md:111-134]()

## Voice & Real-time Interaction
The architecture includes a specialized pipeline for **ElevenLabs voice integration**. It manages Voice Activity Detection (VAD) and context batching, allowing users to talk to coding agents. The `RealtimeSession` manages the lifecycle of these voice interactions, routing tool calls from the voice agent back into the active coding session.

**Sources:** [docs/voice-architecture.md:1-28](), [docs/voice-architecture.md:103-138]()

## Cross-Process RPC
Beyond simple message passing, Happy implements a point-to-point RPC system over WebSockets. This allows a remote client (like the mobile app) to trigger specific actions on the host machine (like `bash` execution or `readFile`) through the daemon. The server resolves the target socket using room-based routing and manages the request-response lifecycle with built-in timeouts and presence checks.

**Sources:** [docs/multi-process.md:35-83](), [docs/realtime-sync-and-rpc.md:50-60]()

---

# Page: Communication Layer

# Communication Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/session-protocol-impl.md](docs/plans/session-protocol-impl.md)
- [packages/happy-app/package.json](packages/happy-app/package.json)
- [packages/happy-app/release.cjs](packages/happy-app/release.cjs)
- [packages/happy-app/sources/sync/apiSocket.ts](packages/happy-app/sources/sync/apiSocket.ts)
- [packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts](packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts)
- [packages/happy-app/sources/sync/sync.ts](packages/happy-app/sources/sync/sync.ts)
- [packages/happy-server/package.json](packages/happy-server/package.json)
- [packages/happy-server/sources/app/api/socket.ts](packages/happy-server/sources/app/api/socket.ts)
- [packages/happy-server/sources/app/api/socket/artifactUpdateHandler.ts](packages/happy-server/sources/app/api/socket/artifactUpdateHandler.ts)
- [packages/happy-server/sources/app/api/socket/machineUpdateHandler.ts](packages/happy-server/sources/app/api/socket/machineUpdateHandler.ts)
- [packages/happy-server/sources/app/api/socket/rpcHandler.ts](packages/happy-server/sources/app/api/socket/rpcHandler.ts)
- [packages/happy-server/sources/app/api/socket/sessionUpdateHandler.ts](packages/happy-server/sources/app/api/socket/sessionUpdateHandler.ts)
- [packages/happy-server/sources/app/api/utils/enableMonitoring.ts](packages/happy-server/sources/app/api/utils/enableMonitoring.ts)
- [packages/happy-server/sources/app/events/eventRouter.ts](packages/happy-server/sources/app/events/eventRouter.ts)
- [packages/happy-server/sources/app/monitoring/metrics2.ts](packages/happy-server/sources/app/monitoring/metrics2.ts)
- [scripts/release.cjs](scripts/release.cjs)

</details>



This document describes the dual-channel communication architecture used by Happy clients (`happy-cli`, `happy-agent`, `happy-app`, `codium`) to communicate with `happy-server`. It covers the WebSocket/Socket.IO real-time channel, the HTTPS REST API, and the update event system that synchronizes state across all connected clients.

For details about the message format and protocol used over these channels, see [Session Protocol](). For details about end-to-end encryption applied to all communication, see [Encryption & Zero-Knowledge Architecture](). For message queuing and synchronization logic, see [Message Flow & Synchronization]().

---

## Dual-Channel Architecture

The Happy system uses two complementary communication channels between clients and the server:

1.  **WebSocket (Socket.IO)** - Real-time bidirectional event streaming for live updates, state changes, RPC calls, and interactive control [packages/happy-server/sources/app/api/socket.ts:18-47]().
2.  **HTTPS REST API** - Request/response operations for CRUD operations on sessions, messages, and metadata [packages/happy-app/sources/sync/sync.ts:54-67]().

Both channels are authenticated using JWT bearer tokens and transmit end-to-end encrypted payloads. The server cannot decrypt message contents or session metadata—it acts purely as an encrypted relay.

### Channel Responsibilities

```mermaid
graph TB
    subgraph "Client (happy-app, happy-cli, happy-agent)"
        CreateOps["Create/Delete Operations<br/>• POST /v1/sessions<br/>• DELETE /v1/sessions/:id"]
        FetchOps["Fetch Operations<br/>• GET /v1/sessions<br/>• GET /v3/sessions/:id/messages"]
        RealTime["Real-time Operations<br/>• Socket.IO Events<br/>• Ephemeral Activity<br/>• RPC Calls"]
    end
    
    subgraph "happy-server"
        RestAPI["REST API<br/>(Fastify)"]
        SocketIO["Socket.IO Server<br/>(/v1/updates)"]
        EventRouter["eventRouter.ts"]
        DB[("PostgreSQL / Prisma")]
    end
    
    CreateOps -->|"HTTPS POST/DELETE"| RestAPI
    FetchOps -->|"HTTPS GET"| RestAPI
    RealTime -->|"WebSocket"| SocketIO
    
    RestAPI --> DB
    SocketIO --> EventRouter
    EventRouter --> DB
    
    EventRouter -.->|"Broadcast 'update' events"| SocketIO
    
    style CreateOps fill:#e1f5ff
    style FetchOps fill:#fff4e1
    style RealTime fill:#ffe1e1
```
Sources: [packages/happy-server/sources/app/api/socket.ts:18-47](), [packages/happy-server/sources/app/events/eventRouter.ts:207-233](), [packages/happy-app/sources/sync/sync.ts:54-67]()

---

## WebSocket Channel (Socket.IO)

### Connection Configuration

Clients establish Socket.IO connections at path `/v1/updates` [packages/happy-server/sources/app/api/socket.ts:29-29](). The server supports both `websocket` and `polling` transports [packages/happy-server/sources/app/api/socket.ts:26-26]().

### Authentication and Scoping

Connections authenticate via an `auth` object in the handshake [packages/happy-server/sources/app/api/socket.ts:82-121](). Clients specify a `clientType` to determine their scope:

| Scope | Requirement | Room Subscription |
|-------|-------------|-------------------|
| `user-scoped` | Default | `user:{userId}`, `user:{userId}:user-scoped` |
| `session-scoped` | `sessionId` | `user:{userId}:session:{sessionId}` |
| `machine-scoped` | `machineId` | `user:{userId}:machine:{machineId}` |

Sources: [packages/happy-server/sources/app/api/socket.ts:82-121](), [packages/happy-server/sources/app/events/eventRouter.ts:218-233]()

### RPC System (Remote Procedure Calls)

Happy implements an RPC layer over Socket.IO to allow clients (like the app) to call methods on remote daemons (like `happy-cli`).

*   **Registration**: A daemon calls `rpc-register` with a method name (e.g., `bash`). The server joins that socket to a room `rpc:{userId}:{method}` [packages/happy-server/sources/app/api/socket/rpcHandler.ts:130-138]().
*   **Calling**: A caller emits `rpc-call` with a prefixed method name (e.g., `sessionId:bash`). The server looks up sockets in the corresponding room and forwards the request [packages/happy-server/sources/app/api/socket/rpcHandler.ts:160-200]().
*   **Cross-Replica Support**: In distributed deployments, the server uses a Redis streams adapter to fetch sockets across multiple server instances [packages/happy-server/sources/app/api/socket/rpcHandler.ts:7-11]().

Sources: [packages/happy-server/sources/app/api/socket/rpcHandler.ts:1-180]()

---

## Update Event System

The `EventRouter` class manages the distribution of two types of events: **Persistent Updates** and **Ephemeral Events**.

### Event Types

| Type | Persistence | Examples |
|------|-------------|----------|
| **UpdateEvent** | Saved to DB, assigned `seq` | `new-message`, `update-session`, `new-machine`, `kv-batch-update` |
| **EphemeralEvent** | Transient, memory-only | `activity`, `machine-activity`, `usage`, `machine-status` |

Sources: [packages/happy-server/sources/app/events/eventRouter.ts:42-186]()

### Update Event Flow

```mermaid
sequenceDiagram
    participant C as Client (happy-app)
    participant S as Server (Socket.IO)
    participant R as Redis (Adapter)
    participant D as Database (Prisma)

    C->>S: emit('session-alive', {sid, time})
    S->>D: Update lastActiveAt (Debounced)
    S->>S: buildSessionActivityEphemeral()
    S->>R: Broadcast to user room
    R->>C: 'ephemeral' {type: 'activity', id: sid, active: true}
    
    Note over C,D: Persistent Update Example
    S->>D: INSERT INTO SessionMessage
    S->>S: buildNewMessageUpdate()
    S->>R: Broadcast 'update' event
    R->>C: 'update' {type: 'new-message', sessionId, message}
```
Sources: [packages/happy-server/sources/app/api/socket/sessionUpdateHandler.ts:140-180](), [packages/happy-server/sources/app/events/eventRouter.ts:241-280]()

---

## Client-Side Implementation (`ApiSocket` & `Sync`)

In the `happy-app` package, the communication layer is managed by `ApiSocket` for raw connectivity and `Sync` for high-level state orchestration.

### `ApiSocket` Class
*   **Initialization**: Configures the `socket.io-client` with JWT tokens and `user-scoped` type [packages/happy-app/sources/sync/apiSocket.ts:53-85]().
*   **RPC Helpers**: Provides `sessionRPC` and `machineRPC` methods which handle automatic encryption/decryption of parameters and results [packages/happy-app/sources/sync/apiSocket.ts:127-162]().
*   **HTTP Proxy**: The `request()` method wraps standard `fetch` with required authentication and client headers [packages/happy-app/sources/sync/apiSocket.ts:180-201]().

### `Sync` Class and Synchronization
The `Sync` class maintains the local state by listening to server events and fetching data via REST when necessary.
*   **InvalidateSync**: Uses an invalidation pattern to trigger refetches for `sessions`, `settings`, `profile`, and `machines` [packages/happy-app/sources/sync/sync.ts:120-131]().
*   **Outbox Management**: Manages a `pendingOutbox` for messages sent while offline, ensuring they are eventually pushed to the server [packages/happy-app/sources/sync/sync.ts:91-93]().
*   **Activity Accumulator**: Batches ephemeral activity updates (like "thinking" status or presence) to reduce socket traffic [packages/happy-app/sources/sync/sync.ts:108-108]().

Sources: [packages/happy-app/sources/sync/apiSocket.ts:38-201](), [packages/happy-app/sources/sync/sync.ts:79-160]()

---

## Monitoring and Metrics

The server tracks communication health using Prometheus metrics:
*   `websocket_connections_total`: Active connections labeled by `client_type` (ios, android, cli, etc.) [packages/happy-server/sources/app/monitoring/metrics2.ts:42-47]().
*   `rpc_calls_total`: Total RPC calls labeled by `method` and `result` [packages/happy-server/sources/app/api/socket/rpcHandler.ts:36-41]().
*   `redis_stream_lag_ms`: Measures the delay in the Redis streams adapter for cross-replica event delivery [packages/happy-server/sources/app/monitoring/metrics2.ts:132-136]().

Sources: [packages/happy-server/sources/app/monitoring/metrics2.ts:1-139](), [packages/happy-server/sources/app/api/socket/rpcHandler.ts:36-64]()

---

# Page: Session Protocol

# Session Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/session-protocol-claude.md](docs/session-protocol-claude.md)
- [docs/session-protocol.md](docs/session-protocol.md)
- [packages/happy-app/sources/components/tools/knownTools.tsx](packages/happy-app/sources/components/tools/knownTools.tsx)
- [packages/happy-app/sources/sync/reducer/reducer.spec.ts](packages/happy-app/sources/sync/reducer/reducer.spec.ts)
- [packages/happy-app/sources/sync/reducer/reducer.ts](packages/happy-app/sources/sync/reducer/reducer.ts)
- [packages/happy-app/sources/sync/reducer/reducerTracer.spec.ts](packages/happy-app/sources/sync/reducer/reducerTracer.spec.ts)
- [packages/happy-app/sources/sync/reducer/reducerTracer.ts](packages/happy-app/sources/sync/reducer/reducerTracer.ts)
- [packages/happy-app/sources/sync/typesRaw.spec.ts](packages/happy-app/sources/sync/typesRaw.spec.ts)
- [packages/happy-app/sources/sync/typesRaw.ts](packages/happy-app/sources/sync/typesRaw.ts)
- [packages/happy-cli/src/claude/utils/sessionProtocolMapper.test.ts](packages/happy-cli/src/claude/utils/sessionProtocolMapper.test.ts)
- [packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts](packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts)
- [packages/happy-cli/src/codex/__tests__/sessionProtocolMapper.test.ts](packages/happy-cli/src/codex/__tests__/sessionProtocolMapper.test.ts)
- [packages/happy-cli/src/codex/utils/sessionProtocolMapper.ts](packages/happy-cli/src/codex/utils/sessionProtocolMapper.ts)
- [packages/happy-cli/src/sessionProtocol/types.test.ts](packages/happy-cli/src/sessionProtocol/types.test.ts)
- [packages/happy-cli/src/sessionProtocol/types.ts](packages/happy-cli/src/sessionProtocol/types.ts)
- [packages/happy-wire/src/sessionProtocol.test.ts](packages/happy-wire/src/sessionProtocol.test.ts)
- [packages/happy-wire/src/sessionProtocol.ts](packages/happy-wire/src/sessionProtocol.ts)

</details>



This page documents the **unified Session Protocol** used to transmit agent activity from the CLI to the mobile/web app. It covers the `SessionEnvelope` wire format, the per-agent mapper functions that convert native agent output into envelopes, and the `RawRecordSchema` normalization applied on the app side when messages are received.

For details on how envelopes are transmitted over WebSocket and HTTP (encryption, sequencing, the outbox queue), see [Communication Layer](#3.1). For the encryption applied to envelope payloads before transmission, see [Encryption & Zero-Knowledge Architecture](#3.3).

---

## Purpose

The Session Protocol defines a single, flat, provider-agnostic event stream for all agent types. It replaces the earlier per-provider formats (`output` for Claude JSONL, `codex` for Codex MCP events, `acp` for generic agents), which required the app to implement separate rendering paths for each agent backend.

Old sessions continue to use legacy formats. New sessions emit the session protocol exclusively. The app accepts both through `RawRecordSchema`.

---

## The `SessionEnvelope` Format

Every agent event is wrapped in a `SessionEnvelope`. The schema is defined in the `@slopus/happy-wire` package and validated by `sessionEnvelopeSchema`.

**Envelope structure**

```json
{
  "id":       "<cuid2>",          // unique message id
  "time":     1739347200000,      // Unix ms
  "role":     "user" | "agent",
  "turn":     "<cuid2>",          // required on all agent messages; set by turn-start
  "subagent": "<cuid2>",          // optional; identifies a spawned subagent
  "ev":       { "t": "...", ... } // event body, discriminated by t
}
```

| Field | Type | Notes |
|---|---|---|
| `id` | cuid2 | Globally unique per message |
| `time` | number | Unix timestamp in milliseconds |
| `role` | `"user"` \| `"agent"` | Who produced the event |
| `turn` | cuid2? | Set by `turn-start`; required on agent messages |
| `subagent` | cuid2? | Adapter-generated cuid2; must not be a provider-native id |
| `ev` | object | Discriminated by `ev.t` |

The `subagent` field must be a valid cuid2. Provider-native identifiers (e.g., Claude's `toolu_*` tool ids, Codex call ids) are never used directly; mappers translate them to adapter-generated cuid2s stored in the mapper state.

Sources: [docs/session-protocol.md:36-58](), [packages/happy-cli/src/sessionProtocol/types.test.ts:56-68](), [packages/happy-app/sources/sync/typesRaw.ts:101-125]()

---

## Event Types

There are 9 event types, all discriminated by the `t` field on `ev`.

| `ev.t` | Role | Description |
|---|---|---|
| `text` | user or agent | Text content (markdown). Optional `thinking: true` for internal reasoning. |
| `service` | agent only | Service/status text shown as-is. |
| `tool-call-start` | agent | Starts a tool invocation with `call`, `name`, `title`, `description`, `args`. |
| `tool-call-end` | agent | Closes the matching `tool-call-start` by `call` id. |
| `file` | user or agent | File attachment by server upload `ref`; optional `image` metadata (width, height, thumbhash). |
| `turn-start` | agent | Opens a turn. The envelope's `turn` field carries the turn id. |
| `turn-end` | agent | Closes the current turn. Carries `status`: `"completed"` \| `"failed"` \| `"cancelled"`. |
| `start` | agent | Subagent lifecycle marker: subagent has started. |
| `stop` | agent | Subagent lifecycle marker: subagent has stopped. |

Turn membership: all agent events within a turn share the same `turn` cuid2. `turn-start` establishes the id; all subsequent events until `turn-end` repeat it. Agent messages without a `turn` field are dropped by the app.

Sources: [docs/session-protocol.md:70-189](), [packages/happy-app/sources/sync/typesRaw.ts:34-99](), [packages/happy-cli/src/sessionProtocol/types.test.ts:11-52]()

---

## Envelope Stream Structure

**Diagram: Turn and subagent lifecycle in the event stream**

```mermaid
sequenceDiagram
    participant "user" as "role:user"
    participant "agent" as "role:agent"
    participant "sub" as "role:agent (subagent=<cuid2>)"

    "user"->>"agent": "ev:{t:text, text:...}"
    Note over "agent": turn-start establishes turn id
    "agent"->>"agent": "ev:{t:turn-start}"
    "agent"->>"agent": "ev:{t:text, text:...}"
    "agent"->>"agent": "ev:{t:tool-call-start, call:tc1, name:...}"
    "sub"->>"sub": "ev:{t:start}"
    "sub"->>"sub": "ev:{t:text, text:...}"
    "sub"->>"sub": "ev:{t:stop}"
    "agent"->>"agent": "ev:{t:tool-call-end, call:tc1}"
    "agent"->>"agent": "ev:{t:turn-end, status:completed}"
```

Sources: [docs/session-protocol.md:190-218]()

---

## Message Mappers (CLI Side)

The CLI does not send raw agent output. Each agent's native format passes through a **mapper** that converts it into `SessionEnvelope` arrays. The shared helper `createEnvelope` from `@slopus/happy-wire` is used by all mappers to construct envelopes with auto-generated `id` and `time`.

**Diagram: Mapper pipeline**

```mermaid
flowchart TD
    CL["Claude JSONL\n(RawJSONLines)"] --> CLM["mapClaudeLogMessageToSessionEnvelopes\n(claude/utils/sessionProtocolMapper.ts)"]
    CO["Codex MCP event\n(Record<string,unknown>)"] --> COM["mapCodexMcpMessageToSessionEnvelopes\n(codex/utils/sessionProtocolMapper.ts)"]

    CLM --> ENV["SessionEnvelope[]"]
    COM --> ENV

    ENV --> SSP["ApiSessionClient.sendSessionProtocolMessage\n(api/apiSession.ts)"]
    SSP --> EQ["enqueueSessionProtocolEnvelope\n(pendingOutbox)"]
    EQ --> SRV["happy-server\n(encrypted POST /v3/sessions/{id}/messages)"]
```

Sources: [packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts:1-25](), [packages/happy-cli/src/codex/utils/sessionProtocolMapper.ts:179-220]()

---

### Claude Mapper

**File:** `packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts`

**Entry points:**
- `mapClaudeLogMessageToSessionEnvelopes(message, state)` — converts one `RawJSONLines` record to envelopes.
- `closeClaudeTurnWithStatus(state, status)` — emits a `turn-end` and resets state.

**State object:** `ClaudeSessionProtocolState`

| State field | Purpose |
|---|---|
| `currentTurnId` | Active turn cuid2; `null` when no turn is open |
| `providerSubagentToSessionSubagent` | Maps Claude provider ids (e.g. `toolu_*`) → adapter cuid2 |
| `taskPromptToSubagents` | Maps normalized Task prompt text → pending subagent id queue |
| `bufferedSubagentMessages` | Holds orphan sidechain messages waiting for their parent `Task` registration |
| `startedSubagents` | Prevents duplicate `start` events per subagent |
| `activeSubagents` | Tracks subagents that need a `stop` event on turn close |

**Orphan buffering:** If a sidechain message arrives with `parent_tool_use_id = X` before the `Task` tool use with `id = X` is seen, the message is stored in `bufferedSubagentMessages[X]`. When the parent `Task` tool use is processed, the mapper immediately replays the buffer with the correct `subagent` cuid2.

Sources: [packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts:9-19](), [packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts:108-120](), [packages/happy-cli/src/claude/utils/sessionProtocolMapper.test.ts:153-189]()

---

### Codex Mapper

**File:** `packages/happy-cli/src/codex/utils/sessionProtocolMapper.ts`

**Entry points:**
- `mapCodexMcpMessageToSessionEnvelopes(message, state)` — converts Codex MCP events.

**State object:** `CodexTurnState`

| State field | Purpose |
|---|---|
| `currentTurnId` | Active turn cuid2 |
| `startedSubagents` | Tracks emitted `start` envelopes |
| `activeSubagents` | Tracks subagents awaiting `stop` |
| `providerSubagentToSessionSubagent` | Maps Codex provider call ids → adapter cuid2s |

**Codex MCP event mapping:**

| Codex MCP `type` | Emitted envelopes |
|---|---|
| `task_started` | `turn-start` (new turn cuid2 created) |
| `task_complete` | `stop` for all active subagents, then `turn-end(completed)` |
| `turn_aborted` | `stop` for all active subagents, then `turn-end(cancelled)` |

Sources: [packages/happy-cli/src/codex/utils/sessionProtocolMapper.ts:7-12](), [packages/happy-cli/src/codex/utils/sessionProtocolMapper.ts:179-218]()

---

## App-Side Normalization & Reducer

**File:** `packages/happy-app/sources/sync/typesRaw.ts` and `packages/happy-app/sources/sync/reducer/reducer.ts`

When the app receives a message, it decrypts the payload and runs it through `RawRecordSchema`. This Zod schema performs **WOLOG Content Normalization** — transforming hyphenated types (`tool-call`) into canonical underscore types (`tool_use`) to ensure compatibility across different agent SDKs.

### Content Normalization

| Raw Type | Canonical Type | Transformation |
|---|---|---|
| `tool-call` | `tool_use` | `callId` → `id` |
| `tool-call-result` | `tool_result` | `callId` → `tool_use_id`, `output` → `content` |

Sources: [packages/happy-app/sources/sync/typesRaw.ts:168-204](), [packages/happy-app/sources/sync/typesRaw.spec.ts:23-99]()

### Message Reducer & Tracer

The `reducer` transforms normalized messages into structured history, handling deduplication and tool lifecycles.

1. **Deduplication**: Uses `localId` for user messages and `messageId` for agent messages.
2. **Tracer**: The `reducerTracer` tracks relationships between Task tool calls and sidechain messages.
3. **Sidechains**: Sidechain messages inherit the `sidechainId` (the ID of the Task tool call) via parent UUID propagation.

**Diagram: Reducer & Tracer Flow**

```mermaid
flowchart TD
    NM["NormalizedMessage[]"] --> TRC["traceMessages\n(reducerTracer.ts)"]
    TRC --> RED["reducer\n(reducer.ts)"]
    RED --> SM["Structured Messages\n(typesMessage.ts)"]
    
    subgraph "Tracer Logic"
        TASK["Task/Agent Tool Call"] --> PTM["promptToTaskId Map"]
        SC["Sidechain Root Message"] --> PTM
        SC --> UUID["uuidToSidechainId Map"]
    end
```

Sources: [packages/happy-app/sources/sync/reducer/reducer.ts:1-111](), [packages/happy-app/sources/sync/reducer/reducerTracer.ts:1-57](), [packages/happy-app/sources/sync/reducer/reducerTracer.ts:176-177]()

---

## `createEnvelope` Utility

`createEnvelope` from `@slopus/happy-wire` is the standard way all mappers construct envelopes. It auto-generates `id` (cuid2) and `time` (Date.now()) when not provided.

```typescript
createEnvelope(role, ev, options?)
```

Sources: [packages/happy-cli/src/sessionProtocol/types.test.ts:116-148](), [packages/happy-wire/src/sessionProtocol.ts:1-10]()

---

# Page: Encryption & Zero-Knowledge Architecture

# Encryption & Zero-Knowledge Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [docs/backend-architecture.md](docs/backend-architecture.md)
- [docs/cli-architecture.md](docs/cli-architecture.md)
- [docs/encryption.md](docs/encryption.md)
- [docs/plans/session-protocol-impl.md](docs/plans/session-protocol-impl.md)
- [docs/protocol.md](docs/protocol.md)
- [packages/happy-agent/src/api.test.ts](packages/happy-agent/src/api.test.ts)
- [packages/happy-agent/src/credentials.ts](packages/happy-agent/src/credentials.ts)
- [packages/happy-agent/src/encryption.test.ts](packages/happy-agent/src/encryption.test.ts)
- [packages/happy-agent/src/encryption.ts](packages/happy-agent/src/encryption.ts)
- [packages/happy-app/package.json](packages/happy-app/package.json)
- [packages/happy-app/release.cjs](packages/happy-app/release.cjs)
- [packages/happy-app/sources/sync/apiSocket.ts](packages/happy-app/sources/sync/apiSocket.ts)
- [packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts](packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts)
- [packages/happy-app/sources/sync/sync.ts](packages/happy-app/sources/sync/sync.ts)
- [scripts/release.cjs](scripts/release.cjs)

</details>



## Purpose and Scope

This document details the end-to-end encryption architecture that ensures the Happy server **cannot decrypt** session data. It covers the key hierarchy (account secret → content keypair → session keys), the two encryption variants (AES-256-GCM and legacy TweetNaCl), the QR code-based authentication flow, HMAC-based key derivation, and cryptographic primitives.

For server deployment architecture, see [8.1](). For the Session Protocol that defines message formats, see [3.2]().

---

## Zero-Knowledge Server Design

The Happy system implements a **zero-knowledge architecture** where the server stores encrypted data but cannot decrypt it. This is achieved through a three-tier key hierarchy:

```mermaid
graph TB
    AccountSecret["Account Secret<br/>(32 bytes)<br/>Never sent to server"]
    
    ContentKeyPair["Content KeyPair<br/>deriveContentKeyPair(secret)<br/>Public: stored on server<br/>Secret: client-only"]
    
    SessionKey1["Session Key 1<br/>(32 bytes random)<br/>Encrypted with content public key"]
    SessionKey2["Session Key 2<br/>(32 bytes random)<br/>Encrypted with content public key"]
    SessionKeyN["Session Key N<br/>(32 bytes random)<br/>Encrypted with content public key"]
    
    Metadata1["Encrypted Metadata 1"]
    Messages1["Encrypted Messages 1"]
    AgentState1["Encrypted Agent State 1"]
    
    Metadata2["Encrypted Metadata 2"]
    Messages2["Encrypted Messages 2"]
    AgentState2["Encrypted Agent State 2"]
    
    Server[("Server Storage<br/>Has: encrypted session keys,<br/>encrypted data<br/>Cannot decrypt: lacks secret")]
    
    AccountSecret -->|"HMAC-SHA512 tree"| ContentKeyPair
    ContentKeyPair -->|"NaCl box encrypt"| SessionKey1
    ContentKeyPair -->|"NaCl box encrypt"| SessionKey2
    ContentKeyPair -->|"NaCl box encrypt"| SessionKeyN
    
    SessionKey1 -->|"AES-256-GCM"| Metadata1
    SessionKey1 -->|"AES-256-GCM"| Messages1
    SessionKey1 -->|"AES-256-GCM"| AgentState1
    
    SessionKey2 -->|"AES-256-GCM"| Metadata2
    SessionKey2 -->|"AES-256-GCM"| Messages2
    SessionKey2 -->|"AES-256-GCM"| AgentState2
    
    ContentKeyPair -.->|"public key only"| Server
    SessionKey1 -.->|"encrypted blob"| Server
    SessionKey2 -.->|"encrypted blob"| Server
    Metadata1 -.->|"encrypted blob"| Server
    Messages1 -.->|"encrypted blob"| Server
    AgentState1 -.->|"encrypted blob"| Server
    Metadata2 -.->|"encrypted blob"| Server
    Messages2 -.->|"encrypted blob"| Server
    AgentState2 -.->|"encrypted blob"| Server
```

**Key Properties:**

| Layer | Location | Server Has | Server Can Do |
|-------|----------|------------|---------------|
| Account Secret | Client only (`~/.happy/agent.key`) | ❌ Never sent | ❌ Cannot derive content keypair |
| Content KeyPair | Client holds secret key | ✅ Public key only | ❌ Cannot decrypt session keys |
| Session Keys | Client holds plaintext | ✅ Encrypted blobs | ❌ Cannot decrypt without secret key |
| Session Data | Client holds plaintext | ✅ Encrypted blobs | ❌ Cannot decrypt without session keys |

Sources: [packages/happy-agent/src/encryption.ts:74-81](), [packages/happy-agent/src/api.ts:65-81](), [docs/encryption.md:35-39]()

---

## Key Hierarchy

### Account Secret

The root of trust is a 32-byte random account secret generated during authentication. It is:
- Generated on the mobile app during account creation.
- Never transmitted in plaintext to the server.
- Encrypted with an ephemeral public key during device linking via QR code.
- Stored at `~/.happy/agent.key` in base64 format for the CLI and Agent.

Sources: [packages/happy-agent/src/credentials.ts:15-29](), [docs/encryption.md:132-135]()

### Content KeyPair Derivation

From the account secret, a deterministic **content keypair** is derived using HMAC-SHA512-based key derivation. The derivation path includes a specific usage string `"Happy EnCoder"` and a child index `"content"`.

```mermaid
graph LR
    Secret["Account Secret<br/>(32 bytes)"]
    
    Root["deriveSecretKeyTreeRoot<br/>HMAC-SHA512<br/>key = 'Happy EnCoder Master Seed'<br/>data = secret"]
    
    Child["deriveSecretKeyTreeChild<br/>chainCode = root.chainCode<br/>index = 'content'"]
    
    Seed["Derived Seed<br/>(32 bytes)"]
    
    Hash["SHA-512(seed)<br/>→ 64 bytes"]
    
    BoxSecret["boxSecretKey = hash[0:32]"]
    
    KeyPair["tweetnacl.box.keyPair.fromSecretKey<br/>publicKey: 32 bytes<br/>secretKey: 32 bytes"]
    
    Secret --> Root
    Root -->|"key + chainCode"| Child
    Child --> Seed
    Seed --> Hash
    Hash --> BoxSecret
    BoxSecret --> KeyPair
```

Sources: [packages/happy-agent/src/encryption.ts:49-81](), [packages/happy-agent/src/encryption.test.ts:105-153]()

### Per-Session Keys

For each session, a random 32-byte AES-256-GCM key is generated client-side. This session key is encrypted with the content **public** key using NaCl box (`tweetnacl.box`).

**Encryption Bundle Format:**
```
[version byte 0x00][32-byte ephemeral pubkey][24-byte nonce][ciphertext]
```

**Code Flow:**

```mermaid
sequenceDiagram
    participant Client as "Client<br/>(happy-agent)"
    participant Encryption as "encryption.ts"
    participant Server as "Server"
    
    Note over Client: createSession()
    Client->>Encryption: getRandomBytes(32)
    Encryption-->>Client: sessionKey (32 bytes)
    
    Client->>Encryption: libsodiumEncryptForPublicKey(sessionKey, contentKeyPair.publicKey)
    Note over Encryption: Generate ephemeral keypair<br/>Encrypt with NaCl box
    Encryption-->>Client: encryptedKey blob
    
    Client->>Client: Prepend version byte 0x00
    Client->>Client: Base64 encode → dataEncryptionKey
    
    Client->>Server: POST /v1/sessions<br/>{dataEncryptionKey, encrypted(metadata)}
    Server-->>Client: Session created
```

Sources: [packages/happy-agent/src/api.ts:179-216](), [packages/happy-agent/src/encryption.ts:183-194](), [docs/encryption.md:107-156]()

---

## Encryption Variants

The system supports two encryption variants for backward compatibility:

### dataKey Variant (Current)

**Algorithm:** AES-256-GCM  
**Usage:** All new sessions created by `happy-agent`, `happy-cli`, and `happy-app`.  
**Bundle Format:**
```
[1-byte version=0][12-byte nonce][ciphertext][16-byte auth tag]
```

Sources: [packages/happy-agent/src/encryption.ts:85-99](), [docs/encryption.md:84-106]()

**Encryption Flow:**

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1. Serialize | `JSON.stringify(data)` | [packages/happy-agent/src/encryption.ts:88]() |
| 2. Generate nonce | `getRandomBytes(12)` | [packages/happy-agent/src/encryption.ts:86]() |
| 3. Encrypt | `createCipheriv('aes-256-gcm', dataKey, nonce)` | [packages/happy-agent/src/encryption.ts:87]() |
| 4. Get auth tag | `cipher.getAuthTag()` | [packages/happy-agent/src/encryption.ts:90]() |
| 5. Assemble bundle | `[version][nonce][ciphertext][authTag]` | [packages/happy-agent/src/encryption.ts:93-98]() |

### legacy Variant (Backward Compatibility)

**Algorithm:** TweetNaCl secretbox (XSalsa20-Poly1305)  
**Usage:** Sessions created by older versions of `happy-cli`.  
**Bundle Format:**
```
[24-byte nonce][ciphertext + MAC]
```

Sources: [packages/happy-agent/src/encryption.ts:119-141](), [docs/encryption.md:66-82]()

---

## Authentication Flow

Authentication uses a QR code mechanism where the mobile app encrypts the account secret with an ephemeral public key generated by the CLI/Agent:

```mermaid
sequenceDiagram
    participant CLI as "happy-agent<br/>auth.ts"
    participant Crypto as "encryption.ts"
    participant Server as "Server<br/>/v1/auth/account"
    participant App as "Happy Mobile App"
    
    Note over CLI: authLogin(config)
    CLI->>Crypto: getRandomBytes(32)
    Crypto-->>CLI: seed
    CLI->>Crypto: tweetnacl.box.keyPair.fromSecretKey(seed)
    Crypto-->>CLI: ephemeralKeyPair
    
    CLI->>CLI: publicKeyBase64 = encodeBase64(publicKey)
    CLI->>Server: POST /request<br/>{publicKey: publicKeyBase64}
    
    CLI->>CLI: qrData = happy:///account?<br/>+ encodeBase64Url(publicKey)
    CLI->>CLI: Display QR code in terminal
    
    loop Polling
        CLI->>Server: Poll for authorized response
        App->>Server: POST /response<br/>{publicKey, response: box.encrypt(accountSecret)}
        Server-->>CLI: {state: 'authorized', token, response}
        CLI->>Crypto: decryptBoxBundle(response, ephemeralKeyPair.secretKey)
        Crypto-->>CLI: accountSecret
        CLI->>CLI: writeCredentials(config, token, accountSecret)
    end
```

Sources: [packages/happy-agent/src/auth.ts:17-82](), [packages/happy-agent/src/encryption.ts:196-205]()

---

## Real-time and Mobile Integration

### Sync and Encryption Cache

The `happy-app` maintains an `Encryption` class instance and an `EncryptionCache` to manage session-specific keys in memory. When a session is loaded, the app resolves the `dataEncryptionKey` using the local account secret.

| Entity | Role | File Reference |
|--------|------|----------------|
| `Sync` | Orchestrates fetching and decryption | [packages/happy-app/sources/sync/sync.ts:79]() |
| `Encryption` | Manages key resolution and variant selection | [packages/happy-app/sources/sync/encryption/encryption.ts]() |
| `ApiSocket` | Handles encrypted RPC calls | [packages/happy-app/sources/sync/apiSocket.ts:127-162]() |

### Encrypted RPC

Real-time communication via WebSockets uses encrypted RPC calls. Parameters are encrypted before emission, and results are decrypted upon receipt using the session-specific key.

```typescript
// From apiSocket.ts:127-142
async sessionRPC<R, A>(sessionId: string, method: string, params: A): Promise<R> {
    const sessionEncryption = this.encryption!.getSessionEncryption(sessionId);
    const result = await this.socket!.emitWithAck('rpc-call', {
        method: `${sessionId}:${method}`,
        params: await sessionEncryption.encryptRaw(params)
    });
    if (result.ok) {
        return await sessionEncryption.decryptRaw(result.result) as R;
    }
    throw new Error('RPC call failed');
}
```

Sources: [packages/happy-app/sources/sync/apiSocket.ts:127-162](), [packages/happy-app/sources/sync/sync.ts:95-97]()

---

## Cryptographic Primitives

### Algorithms Summary

| Purpose | Algorithm | Implementation |
|---------|-----------|----------------|
| Session data (current) | AES-256-GCM | `node:crypto` / `libsodium` |
| Session data (legacy) | XSalsa20-Poly1305 | `tweetnacl.secretbox` |
| Key wrapping | Curve25519 + XSalsa20-Poly1305 | `tweetnacl.box` |
| Key derivation | HMAC-SHA512 | `node:crypto` |
| Hashing | SHA-512 | `node:crypto` |

Sources: [packages/happy-agent/src/encryption.ts:1-117](), [docs/encryption.md:42-62]()

### Credential Storage

Credentials are stored in a local JSON file with restricted permissions (`0o600`).

```json
{
  "token": "JWT_TOKEN",
  "secret": "BASE64_ACCOUNT_SECRET"
}
```

Sources: [packages/happy-agent/src/credentials.ts:32-36](), [docs/cli-architecture.md:83-89]()

---

# Page: Message Flow & Synchronization

# Message Flow & Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/happy-wire.md](docs/happy-wire.md)
- [docs/plans/cli-v3-messages-api.md](docs/plans/cli-v3-messages-api.md)
- [docs/plans/session-protocol-impl.md](docs/plans/session-protocol-impl.md)
- [docs/plans/session-protocol-unification-v2-draft.md](docs/plans/session-protocol-unification-v2-draft.md)
- [packages/happy-app/package.json](packages/happy-app/package.json)
- [packages/happy-app/release.cjs](packages/happy-app/release.cjs)
- [packages/happy-app/sources/sync/apiSocket.ts](packages/happy-app/sources/sync/apiSocket.ts)
- [packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts](packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts)
- [packages/happy-app/sources/sync/sync.ts](packages/happy-app/sources/sync/sync.ts)
- [packages/happy-cli/package.json](packages/happy-cli/package.json)
- [packages/happy-cli/src/api/apiSession.test.ts](packages/happy-cli/src/api/apiSession.test.ts)
- [packages/happy-cli/src/api/apiSession.ts](packages/happy-cli/src/api/apiSession.ts)
- [packages/happy-cli/src/codex/__tests__/emitReadyIfIdle.test.ts](packages/happy-cli/src/codex/__tests__/emitReadyIfIdle.test.ts)
- [packages/happy-cli/src/codex/emitReadyIfIdle.ts](packages/happy-cli/src/codex/emitReadyIfIdle.ts)
- [packages/happy-wire/README.md](packages/happy-wire/README.md)
- [scripts/release.cjs](scripts/release.cjs)

</details>



This page describes how messages flow through the Happy system, covering the outbox queuing pattern, sequence-based synchronization, fast-path optimization for contiguous messages, and catch-up mechanisms when gaps are detected. The focus is on the bidirectional message pipeline: how the CLI sends agent output to the server and how all clients (CLI, app, agent) receive and synchronize messages.

For the session protocol envelope format, see [3.2](). For message encryption, see [3.3](). For the underlying WebSocket/REST communication layer, see [3.1]().

---

## Overview

Three client types send and receive messages through `happy-server`:

- **CLI** (`ApiSessionClient` in `happy-cli`) — Session-scoped Socket.IO connection. Sends agent output, receives user messages. [packages/happy-cli/src/api/apiSession.ts:75-145]()
- **App** (`Sync` class in `happy-app`) — User-scoped Socket.IO connection. Sends user messages, receives all session updates. [packages/happy-app/sources/sync/sync.ts:79-139]()
- **Agent** (`SessionClient` in `happy-agent`) — Session-scoped Socket.IO connection. Sends control messages, receives session state.

All clients follow a common message flow pattern:
1. **Encrypt message** client-side with session key. [packages/happy-cli/src/api/apiSession.ts:338-341]()
2. **Queue in outbox** array (pending send). [packages/happy-cli/src/api/apiSession.ts:342-345]()
3. **Flush outbox** via `POST /v3/sessions/{id}/messages` (batch upload). [packages/happy-cli/src/api/apiSession.ts:311-325]()
4. **Server assigns `seq`** (monotonic sequence number per session). [packages/happy-cli/src/api/apiSession.ts:327-332]()
5. **Broadcast via WebSocket** to all connected clients for that session/user. [packages/happy-cli/src/api/apiSession.ts:178-180]()
6. **Fast-path or catch-up** — clients either decrypt inline (if `seq` is contiguous) or call `fetchMessages()` to fill gaps. [packages/happy-cli/src/api/apiSession.ts:182-195]()

This ensures reliable, ordered message delivery even with intermittent connectivity.

Sources: [packages/happy-cli/src/api/apiSession.ts:75-195](), [packages/happy-app/sources/sync/sync.ts:79-139]()

---

## Outbox Pattern & Message Queuing

Messages are not sent to the server immediately. Instead, they are encrypted and queued in a local `pendingOutbox` array. An `InvalidateSync` instance (`sendSync`) debounces flush operations, batching multiple messages into a single HTTP POST.

**CLI Outbox (`ApiSessionClient`)**

```typescript
private pendingOutbox: Array<{ content: string; localId: string }> = [];
private readonly sendSync: InvalidateSync;

constructor(...) {
    this.sendSync = new InvalidateSync(() => this.flushOutbox());
}

private enqueueMessage(content: unknown, invalidate: boolean = true) {
    const encrypted = encodeBase64(encrypt(this.encryptionKey, this.encryptionVariant, content));
    this.pendingOutbox.push({
        content: encrypted,
        localId: randomUUID()
    });
    if (invalidate) {
        this.sendSync.invalidate();
    }
}
```

Sources: [packages/happy-cli/src/api/apiSession.ts:103-104](), [packages/happy-cli/src/api/apiSession.ts:117](), [packages/happy-cli/src/api/apiSession.ts:337-346]()

**App Outbox (`Sync`)**

The app uses per-session outbox maps and per-session `InvalidateSync` instances to handle multiple concurrent sessions.

```typescript
private pendingOutbox = new Map<string, OutboxMessage[]>();
private sendSync = new Map<string, InvalidateSync>();

private getSendSync(sessionId: string): InvalidateSync {
    let sync = this.sendSync.get(sessionId);
    if (!sync) {
        sync = new InvalidateSync(() => this.flushOutbox(sessionId));
        this.sendSync.set(sessionId, sync);
    }
    return sync;
}
```

When `sendMessage(sessionId, text)` is called, the message is encrypted, added to `pendingOutbox`, and `getSendSync(sessionId).invalidate()` is called to schedule a flush.

Sources: [packages/happy-app/sources/sync/sync.ts:88-91](), [packages/happy-app/sources/sync/sync.ts:121-125]()

**Flush Operation**

Both CLI and app flush the outbox by POSTing the batch to `/v3/sessions/{id}/messages`:

```typescript
private async flushOutbox() {
    if (this.pendingOutbox.length === 0) {
        return;
    }

    const batch = this.pendingOutbox.slice();
    const response = await axios.post<V3PostSessionMessagesResponse>(
        `${configuration.serverUrl}/v3/sessions/${encodeURIComponent(this.sessionId)}/messages`,
        { messages: batch },
        { headers: this.authHeaders(), timeout: 60000 }
    );

    this.pendingOutbox.splice(0, batch.length);

    const messages = Array.isArray(response.data.messages) ? response.data.messages : [];
    const maxSeq = messages.reduce((acc, message) => (
        message.seq > acc ? message.seq : acc
    ), this.lastSeq);
    this.lastSeq = maxSeq;
}
```

The server assigns `seq` numbers to each message and returns them in the response. The client updates `lastSeq` to the highest value seen.

Sources: [packages/happy-cli/src/api/apiSession.ts:311-335](), [packages/happy-cli/src/api/apiSession.ts:51-73]()

---

## Sequence Tracking & Fast-path Optimization

Each message sent to the server is assigned a monotonic `seq` number (per session). Clients track `lastSeq` to detect gaps. When a WebSocket `update` event arrives with a `new-message` body, the client checks:

```typescript
if (this.lastSeq === 0) {
    // No prior messages loaded yet — fetch history first
    this.receiveSync.invalidate();
    return;
}
if (typeof messageSeq !== 'number' || messageSeq !== this.lastSeq + 1 || data.body.message.content.t !== 'encrypted') {
    // Gap detected or non-encrypted — re-fetch
    this.receiveSync.invalidate();
    return;
}
// Fast-path: decrypt inline
const body = decrypt(this.encryptionKey, this.encryptionVariant, decodeBase64(data.body.message.content.c));
this.routeIncomingMessage(body);
this.lastSeq = messageSeq;
```

This **fast-path optimization** avoids a full catch-up fetch when messages arrive in order. The message is decrypted and routed immediately.

Sources: [packages/happy-cli/src/api/apiSession.ts:182-195]()

**Sequence tracking diagram (CLI)**

```mermaid
sequenceDiagram
    participant Agent as "AI Agent<br/>(Claude/Codex)"
    participant CLI as "ApiSessionClient<br/>happy-cli"
    participant Server as "happy-server<br/>POST /v3/sessions/{id}/messages"
    participant WS as "Socket.IO<br/>'update' event"
    participant User as "Mobile App<br/>Sync.fetchMessages()"

    Agent->>CLI: "sendSessionProtocolMessage(envelope)"
    CLI->>CLI: "enqueueMessage() → pendingOutbox.push()"
    CLI->>CLI: "sendSync.invalidate()"
    CLI->>Server: "flushOutbox() → POST { messages: [...] }"
    Server-->>CLI: "{ messages: [{id, seq, localId}] }"
    CLI->>CLI: "lastSeq = max(seq)"
    Server->>WS: "broadcast 'update' { t: 'new-message', message: { seq, content: {t: 'encrypted', c: '...'} } }"
    WS->>User: "'update' event"
    User->>User: "seq == lastSeq+1? → decrypt inline : receiveSync.invalidate()"
    WS->>CLI: "'update' event"
    CLI->>CLI: "seq == lastSeq+1? → decrypt inline (fast-path)"
```

Sources: [packages/happy-cli/src/api/apiSession.ts:182-195](), [packages/happy-cli/src/api/apiSession.ts:311-335]()

---

## Catch-up Sync (`fetchMessages`)

When a sequence gap is detected (or on initial load, or when a session becomes visible), clients call `fetchMessages()` to paginate through missed messages.

**CLI `fetchMessages` implementation**

```typescript
private async fetchMessages() {
    let afterSeq = this.lastSeq;
    while (true) {
        const response = await axios.get<V3GetSessionMessagesResponse>(
            `${configuration.serverUrl}/v3/sessions/${encodeURIComponent(this.sessionId)}/messages`,
            {
                params: { after_seq: afterSeq, limit: 100 },
                headers: this.authHeaders(),
                timeout: 60000
            }
        );

        const messages = Array.isArray(response.data.messages) ? response.data.messages : [];
        let maxSeq = afterSeq;

        for (const message of messages) {
            if (message.seq > maxSeq) maxSeq = message.seq;
            if (message.content?.t !== 'encrypted') continue;

            try {
                const body = decrypt(this.encryptionKey, this.encryptionVariant, decodeBase64(message.content.c));
                this.routeIncomingMessage(body);
            } catch (error) {
                logger.debug('[API] Failed to decrypt fetched message', { seq: message.seq, error });
            }
        }

        this.lastSeq = Math.max(this.lastSeq, maxSeq);
        if (!response.data.hasMore || maxSeq === afterSeq) break;
        afterSeq = maxSeq;
    }
}
```

Sources: [packages/happy-cli/src/api/apiSession.ts:256-309]()

---

## Message Queue Processing (App)

The app does not apply messages directly after decryption. Instead, messages are enqueued in a per-session queue, and a dedicated processing loop drains the queue under an `AsyncLock`. This ensures messages are applied in order even if multiple fetch operations complete concurrently.

**Queue and lock structures**

```typescript
private sessionMessageQueue = new Map<string, NormalizedMessage[]>();
private sessionQueueProcessing = new Set<string>();
private sessionMessageLocks = new Map<string, AsyncLock>();
```

Sources: [packages/happy-app/sources/sync/sync.ts:92-94]()

**Processing loop**

The `scheduleQueuedMessagesProcessing(sessionId)` function uses an `AsyncLock` to ensure that even if `fetchMessages()` is called multiple times, the messages are applied serially to the Zustand store.

Sources: [packages/happy-app/sources/sync/sync.ts:79-115](), [packages/happy-app/sources/sync/sync.ts:40]()

---

## Complete Message Flow Diagram

**Diagram: End-to-end message flow (CLI → Server → App)**

```mermaid
sequenceDiagram
    participant Agent as "runAcp<br/>runClaude"
    participant CLI as "ApiSessionClient<br/>happy-cli"
    participant OutboxCLI as "pendingOutbox<br/>(CLI)"
    participant SyncCLI as "sendSync<br/>InvalidateSync"
    participant Server as "POST /v3/sessions/{id}/messages<br/>happy-server"
    participant WS as "Socket.IO<br/>'update' broadcast"
    participant App as "Sync<br/>happy-app"
    participant Queue as "sessionMessageQueue"
    participant Store as "storage<br/>(Zustand)"

    Agent->>CLI: "sendSessionProtocolMessage(envelope)"
    CLI->>CLI: "encrypt(envelope)"
    CLI->>OutboxCLI: "enqueueMessage() → push"
    CLI->>SyncCLI: "sendSync.invalidate()"
    SyncCLI->>Server: "flushOutbox() → POST batch"
    Server-->>SyncCLI: "{ messages: [{id, seq}] }"
    SyncCLI->>CLI: "lastSeq = max(seq)"
    Server->>WS: "broadcast { t: 'new-message', seq, content: {t: 'encrypted', c: '...'} }"
    WS->>App: "'update' event"
    App->>App: "seq == lastSeq+1?"
    alt Fast-path
        App->>App: "decrypt inline"
        App->>Queue: "enqueueMessages()"
    else Catch-up
        App->>Server: "fetchMessages(after_seq)"
        Server-->>App: "{ messages: [...] }"
        App->>Queue: "enqueueMessages()"
    end
    Queue->>Store: "applyMessages() → reducer"
```

Sources: [packages/happy-cli/src/api/apiSession.ts:337-346](), [packages/happy-cli/src/api/apiSession.ts:311-335](), [packages/happy-app/sources/sync/sync.ts:79-139]()

---

## Code Entity Map

**Diagram: Key classes and their roles in the event system**

```mermaid
graph LR
    subgraph "happy-cli"
        ASC["ApiSessionClient\napiSession.ts"]
        RS["receiveSync\nInvalidateSync"]
        SS["sendSync\nInvalidateSync"]
        FM["fetchMessages()"]
        FO["flushOutbox()"]
        RHM["RpcHandlerManager\nrpc/RpcHandlerManager.ts"]
    end

    subgraph "happy-app"
        SY["Sync\nsync/sync.ts"]
        SES["sessionsSync\nInvalidateSync"]
        MSG["messagesSync\nMap[id, InvalidateSync]"]
        ST["storage\nsync/storage.ts\n(MMKV + Zustand)"]
        NRM["normalizeRawMessage()\ntypesRaw.ts"]
        AP["applyMessages()"]
    end

    subgraph "happy-server"
        SRV["Socket.IO server\n/v1/updates"]
    end

    SRV -->|"'update' event"| ASC
    SRV -->|"'update' event"| SY
    ASC --> RS
    ASC --> SS
    RS --> FM
    SS --> FO
    ASC --> RHM
    SY --> SES
    SY --> MSG
    MSG --> NRM
    NRM --> AP
    SES --> ST
    AP --> ST
```

Sources: [packages/happy-cli/src/api/apiSession.ts:75-165](), [packages/happy-app/sources/sync/sync.ts:79-139](), [packages/happy-app/sources/sync/storage.ts:6]()

---

# Page: CLI Tool (happy-cli)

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

# Page: Installation & Configuration

# Installation & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/generic-acp-runner.md](docs/plans/generic-acp-runner.md)
- [packages/happy-cli/README.md](packages/happy-cli/README.md)
- [packages/happy-cli/package.json](packages/happy-cli/package.json)
- [packages/happy-cli/src/agent/acp/AcpSessionManager.test.ts](packages/happy-cli/src/agent/acp/AcpSessionManager.test.ts)
- [packages/happy-cli/src/agent/acp/AcpSessionManager.ts](packages/happy-cli/src/agent/acp/AcpSessionManager.ts)
- [packages/happy-cli/src/agent/acp/acpAgentConfig.test.ts](packages/happy-cli/src/agent/acp/acpAgentConfig.test.ts)
- [packages/happy-cli/src/agent/acp/acpAgentConfig.ts](packages/happy-cli/src/agent/acp/acpAgentConfig.ts)
- [packages/happy-cli/src/api/apiSession.ts](packages/happy-cli/src/api/apiSession.ts)

</details>



This page covers the installation of the `happy` npm package (formerly `happy-coder`), workspace build commands for contributors, and the configuration mechanisms that govern the CLI and agent runtimes. It details how the system handles environment-based state isolation and data directory management.

---

## Installation

### Global npm Install

The primary way to install the Happy CLI is via npm. The package provides the `happy` binary for session management and the `happy-mcp` binary for Model Context Protocol bridging.

```bash
npm install -g happy
```

The binaries are defined in the package manifest:

| Binary | Entry Point | Description |
| :--- | :--- | :--- |
| `happy` | `./bin/happy.mjs` | Main CLI for starting Claude, Codex, and Gemini sessions. |
| `happy-mcp` | `./bin/happy-mcp.mjs` | Bridge for MCP-compatible agents. |

Upon installation, a `postinstall` script [packages/happy-cli/package.json:71-71]() executes `scripts/unpack-tools.cjs` to prepare bundled assets.

Sources: [packages/happy-cli/package.json:14-17](), [packages/happy-cli/README.md:9-11]()

### Building from Source

For development within the monorepo, dependencies are managed via `pnpm`.

1. **Install dependencies**: `pnpm install`
2. **Build the workspace**: `pnpm run build` (runs `tsc` and `pkgroll` [packages/happy-cli/package.json:63-63]())
3. **Run via tsx**: `pnpm run cli` (executes `src/index.ts` directly [packages/happy-cli/package.json:66-66]())

Sources: [packages/happy-cli/package.json:60-70](), [packages/happy-cli/README.md:111-118]()

---

## Environment Configuration

The runtime behavior of both `happy-cli` and `happy-agent` is governed by specific environment variables.

| Variable | Default Value | Purpose |
| :--- | :--- | :--- |
| `HAPPY_HOME_DIR` | `~/.happy` | Root directory for auth keys, daemon state, and logs. |
| `HAPPY_SERVER_URL` | `https://api.cluster-fluster.com` | The backend API endpoint for encrypted synchronization. |
| `HAPPY_WEBAPP_URL` | `https://app.happy.engineering` | The URL for the web-based remote control interface. |

Sources: [packages/happy-cli/README.md:91-100](), [packages/happy-cli/src/api/apiSession.ts:133-145]()

---

## Data Directory Layout

The `HAPPY_HOME_DIR` contains all sensitive cryptographic material and local state.

**Entity Mapping: Files to Code Roles**

```mermaid
graph TD
    subgraph "Filesystem (Natural Language Space)"
        ROOT["~/.happy/"]
        AK["access.key"]
        AGK["agent.key"]
        DS["daemon.state.json"]
        LOGS["logs/"]
    end

    subgraph "Code Entities (Code Space)"
        CONFIG["configuration.ts"]
        AUTH["ApiSessionClient"]
        DAEMON["Daemon Management"]
    end

    ROOT -.->|Defined by| CONFIG
    AK -.->|Used by| AUTH
    DS -.->|Read/Write by| DAEMON
    AGK -.->|Remote Auth| AUTH
```

| Path | Description |
| :--- | :--- |
| `access.key` | Contains the account secret and CLI authentication token. |
| `agent.key` | Specific credentials for the `happy-agent` remote controller. |
| `daemon.state.json` | Stores the PID and socket path for the background daemon. |
| `logs/` | Directory containing rotating logs for the background service. |

Sources: [packages/happy-cli/README.md:56-63](), [packages/happy-cli/src/api/apiSession.ts:75-118]()

---

## Stable vs Development Isolation

Happy supports side-by-side execution of production and development versions by toggling the `HAPPY_HOME_DIR`. This ensures that experimental agent configurations do not corrupt stable session data.

**Isolation Logic**

```mermaid
flowchart LR
    subgraph "scripts/env-wrapper.cjs"
        WRAP["Environment Wrapper"]
    end

    subgraph "Stable Environment"
        S_ENV["HAPPY_HOME_DIR=~/.happy"]
        S_DATA["~/.happy/access.key"]
    end

    subgraph "Dev Environment"
        D_ENV["HAPPY_HOME_DIR=~/.happy-dev"]
        D_DATA["~/.happy-dev/access.key"]
    end

    WRAP -->|npm run stable| S_ENV
    WRAP -->|npm run dev:variant| D_ENV
    S_ENV --> S_DATA
    D_ENV --> D_DATA
```

The CLI provides convenience scripts to manage these environments:
- `npm run stable:daemon:start` [packages/happy-cli/package.json:76-76]()
- `npm run dev:daemon:start` [packages/happy-cli/package.json:81-81]()

Sources: [packages/happy-cli/package.json:72-84]()

---

## Developer Link Management

To test local changes globally without reinstalling the package, use the linking scripts:

1. **`npm run link:dev`**: Creates a `happy-dev` symlink in your global npm `bin` directory [packages/happy-cli/package.json:89-89]().
2. **`npm run setup:dev`**: Initializes the directory structures for both stable and dev modes [packages/happy-cli/package.json:86-86]().

| Command | Target |
| :--- | :--- |
| `happy` | The production binary installed via `npm install -g`. |
| `happy-dev` | The local source code in your workspace. |

Sources: [packages/happy-cli/package.json:85-90]()

---

## Configuration Flow: Session Initialization

When a session starts (e.g., via `happy claude`), the `ApiSessionClient` is initialized using the configuration resolved from the environment and local keys.

**Code Entity Flow: Session Startup**

```mermaid
sequenceDiagram
    participant CLI as "bin/happy.mjs"
    participant CFG as "src/configuration.ts"
    participant ASC as "ApiSessionClient"
    participant SOC as "socket.io-client"

    CLI->>CFG: Resolve HAPPY_SERVER_URL
    CLI->>ASC: new ApiSessionClient(token, session)
    ASC->>SOC: io(configuration.serverUrl, { auth })
    Note over ASC, SOC: Uses sessionId & clientType: 'session-scoped'
```

The `ApiSessionClient` handles the lifecycle of the connection, including the end-to-end encryption setup using the `encryptionKey` found in the session metadata [packages/happy-cli/src/api/apiSession.ts:107-118]().

Sources: [packages/happy-cli/src/api/apiSession.ts:133-145](), [packages/happy-cli/src/api/apiSession.ts:151-160]()

---

# Page: CLI Commands & Usage

# CLI Commands & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/happy-cli/src/commands/codexCommand.test.ts](packages/happy-cli/src/commands/codexCommand.test.ts)
- [packages/happy-cli/src/commands/codexCommand.ts](packages/happy-cli/src/commands/codexCommand.ts)
- [packages/happy-cli/src/daemon/controlServer.ts](packages/happy-cli/src/daemon/controlServer.ts)
- [packages/happy-cli/src/daemon/ensureDaemonRunning.test.ts](packages/happy-cli/src/daemon/ensureDaemonRunning.test.ts)
- [packages/happy-cli/src/daemon/ensureDaemonRunning.ts](packages/happy-cli/src/daemon/ensureDaemonRunning.ts)
- [packages/happy-cli/src/daemon/run.ts](packages/happy-cli/src/daemon/run.ts)
- [packages/happy-cli/src/index.ts](packages/happy-cli/src/index.ts)
- [packages/happy-cli/src/modules/common/registerCommonHandlers.ts](packages/happy-cli/src/modules/common/registerCommonHandlers.ts)
- [packages/happy-cli/src/openclaw/runOpenClaw.ts](packages/happy-cli/src/openclaw/runOpenClaw.ts)
- [packages/happy-cli/src/persistence.ts](packages/happy-cli/src/persistence.ts)
- [packages/happy-cli/src/ui/doctor.ts](packages/happy-cli/src/ui/doctor.ts)

</details>



This page documents the command-line interface for `happy-cli` (published as `happy-coder`), the wrapper that intercepts and monitors AI coding agents like Claude Code, Codex, and Gemini. For installation details, see [Installation & Configuration](). For daemon lifecycle management internals, see [Daemon Management](). For session management APIs, see [Session Management](). For development environment setup, see [Development Modes]().

---

## Command Overview

The `happy-cli` package exposes binary entry points defined in [packages/happy-cli/package.json:12-14](). The main `happy` command acts as a drop-in replacement for AI coding agent CLIs, intercepting their I/O streams and forwarding them through an encrypted channel to the Happy backend.

| Binary | Purpose | Primary Use Case |
|--------|---------|------------------|
| `happy` | AI agent wrapper | Replaces `claude`, `codex`, or `gemini` commands to enable remote access |
| `happy-mcp` | MCP bridge | Provides MCP protocol bridging for agent communication |

**Sources:** [packages/happy-cli/package.json:12-14](), [packages/happy-cli/src/index.ts:38-47]()

---

## Main Wrapper Commands

### Claude Code Wrapper
```bash
# Instead of: claude
# Use: happy
happy
```
When invoked without subcommands, `happy` executes `runClaude.ts`. It spawns the underlying `claude` process, intercepts JSON Lines output, and maps them to `SessionEnvelope` types for the Happy platform.

**Sources:** [packages/happy-cli/src/index.ts:11](), [packages/happy-cli/src/index.ts:1257-1260]()

### Codex Wrapper
```bash
# Instead of: codex
# Use: happy codex
happy codex
```
The `codex` subcommand handles the Codex CLI integration. It ensures the daemon is running via `ensureDaemonRunning()` before calling `runCodex()`.

**Sources:** [packages/happy-cli/src/commands/codexCommand.ts:7-27](), [packages/happy-cli/src/index.ts:114-126]()

### Gemini Wrapper
```bash
happy gemini model set gemini-2.5-pro
happy gemini model get
```
The Gemini integration allows configuring specific models (e.g., `gemini-2.5-pro`, `gemini-2.5-flash`) which are stored in `~/.gemini/config.json`.

**Sources:** [packages/happy-cli/src/index.ts:127-180]()

### OpenClaw Wrapper
```bash
happy openclaw
```
Integrates with OpenClaw gateways. It queries the `openclaw` binary for gateway configuration and translates the gateway protocol to Happy's `AgentMessage` format.

**Sources:** [packages/happy-cli/src/openclaw/runOpenClaw.ts:133-190]()

---

## Command Hierarchy & Data Flow

```mermaid
graph TB
    subgraph "CLI Entry"
        HappyBin["happy binary<br/>(src/index.ts)"]
    end

    subgraph "Subcommand Routers"
        Auth["handleAuthCommand()"]
        Connect["handleConnectCommand()"]
        Sandbox["handleSandboxCommand()"]
        Resume["handleResumeCommand()"]
        Codex["handleCodexCommand()"]
    end

    subgraph "Agent Runners"
        RunClaude["runClaude()"]
        RunCodex["runCodex()"]
        RunOpenClaw["runOpenClaw()"]
    end

    subgraph "Background Services"
        Daemon["startDaemon()<br/>(src/daemon/run.ts)"]
        ControlServer["startDaemonControlServer()"]
    end

    HappyBin --> Auth
    HappyBin --> Connect
    HappyBin --> Sandbox
    HappyBin --> Resume
    HappyBin --> Codex
    HappyBin --> RunClaude
    
    Codex --> RunCodex
    Resume --> RunClaude
    
    RunClaude --> ApiSession["ApiSessionClient<br/>(api/apiSession.ts)"]
    RunCodex --> ApiSession
    RunOpenClaw --> ApiSession

    HappyBin -->|ensureDaemonRunning| Daemon
    Daemon --> ControlServer

    style HappyBin fill:#f9f9f9
    style ApiSession fill:#f9f9f9
    style Daemon fill:#f9f9f9
```

**Sources:** [packages/happy-cli/src/index.ts:53-126](), [packages/happy-cli/src/daemon/run.ts:46-109](), [packages/happy-cli/src/commands/codexCommand.ts:18-26]()

---

## Daemon Management Commands

The daemon maintains persistent WebSocket connections and enables remote control. It is managed via the following subcommands:

### Daemon Lifecycle
*   **Start**: `happy daemon start` (or `start-sync`). Starts the background process and acquires a file lock at `configuration.daemonLockFile`. [packages/happy-cli/src/daemon/run.ts:129-133]()
*   **Stop**: `happy daemon stop`. Terminates the process and cleans up stale state. [packages/happy-cli/src/daemon/controlClient.ts:18]()
*   **Status**: `happy daemon status`. Slim diagnostic output showing PID, Port, and Version. [packages/happy-cli/src/ui/doctor.ts:70-98]()

**Sources:** [packages/happy-cli/src/daemon/run.ts:46-126](), [packages/happy-cli/src/ui/doctor.ts:71-86]()

---

## Diagnostic & Troubleshooting

### Doctor Command
The `happy doctor` command provides comprehensive diagnostics, split into:
1.  **Process List**: Finds all `happy` related processes (daemon, user sessions, dev variants). [packages/happy-cli/src/ui/doctor.ts:110-143]()
2.  **Environment**: Logs `PWD`, `HAPPY_HOME_DIR`, `NODE_ENV`, and `HAPPY_SERVER_URL`. [packages/happy-cli/src/ui/doctor.ts:22-46]()
3.  **Logs**: Lists recent logs from `configuration.logsDir`. [packages/happy-cli/src/ui/doctor.ts:157-178]()

### Clean Command
```bash
happy doctor clean
```
Kills runaway Happy processes that may be lingering after crashes.

**Sources:** [packages/happy-cli/src/index.ts:53-62](), [packages/happy-cli/src/daemon/doctor.ts:20]()

---

## Available CLI Flags & Environment Variables

### Happy-Specific Flags
| Flag | Description | Source |
|------|-------------|--------|
| `--version` | Displays CLI version from `package.json` | [packages/happy-cli/src/index.ts:42]() |
| `--no-sandbox` | Disables sandbox restrictions for the agent session | [packages/happy-cli/src/utils/sandboxFlags.ts:32]() |
| `--started-by` | Indicates if session was started by `daemon` or `terminal` | [packages/happy-cli/src/commands/codexCommand.ts:13]() |
| `--resume` | Resumes a specific thread ID (Codex) | [packages/happy-cli/src/codex/cliArgs.ts:3]() |

### Environment Variables
| Variable | Purpose |
|----------|---------|
| `HAPPY_HOME_DIR` | Base directory for settings and keys (e.g., `~/.happy` vs `~/.happy-dev`) |
| `HAPPY_VARIANT` | Distinguishes between `stable` and `dev` environments |
| `HAPPY_SERVER_URL` | Overrides the default backend API endpoint |
| `DEBUG` | Enables verbose internal logging |

**Sources:** [packages/happy-cli/src/ui/doctor.ts:22-31](), [packages/happy-cli/src/daemon/run.ts:34-44]()

---

## Execution Sequence: Agent Session

```mermaid
sequenceDiagram
    participant User
    participant CLI as "happy (index.ts)"
    participant Daemon as "Daemon (run.ts)"
    participant Agent as "Agent Process (Claude/Codex)"
    participant Server as "Happy Server"

    User->>CLI: happy codex
    CLI->>CLI: authAndSetupMachineIfNeeded()
    CLI->>Daemon: ensureDaemonRunning()
    Note over Daemon: Acquire Lock & Start ControlServer
    CLI->>Agent: spawn(agent_bin)
    CLI->>Server: getOrCreateSession()
    
    loop Message Loop
        Agent->>CLI: Stdout (JSONL/MCP)
        CLI->>CLI: Map to SessionEnvelope
        CLI->>Server: Encrypted WebSocket Message
        Server-->>UserApp: Forward to Mobile/Web
    end

    User->>CLI: Ctrl+C / Exit
    CLI->>Agent: SIGTERM
    CLI->>Server: Close Session
```

**Sources:** [packages/happy-cli/src/index.ts:114-126](), [packages/happy-cli/src/commands/codexCommand.ts:7-27](), [packages/happy-cli/src/daemon/ensureDaemonRunning.ts:5-23](), [packages/happy-cli/src/openclaw/runOpenClaw.ts:159-180]()

---

# Page: Daemon Management

# Daemon Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/happy-cli/src/daemon/controlServer.ts](packages/happy-cli/src/daemon/controlServer.ts)
- [packages/happy-cli/src/daemon/daemon.integration.test.ts](packages/happy-cli/src/daemon/daemon.integration.test.ts)
- [packages/happy-cli/src/daemon/run.ts](packages/happy-cli/src/daemon/run.ts)
- [packages/happy-cli/src/index.ts](packages/happy-cli/src/index.ts)
- [packages/happy-cli/src/modules/common/registerCommonHandlers.ts](packages/happy-cli/src/modules/common/registerCommonHandlers.ts)
- [packages/happy-cli/src/openclaw/openclaw.integration.test.ts](packages/happy-cli/src/openclaw/openclaw.integration.test.ts)
- [packages/happy-cli/src/openclaw/runOpenClaw.ts](packages/happy-cli/src/openclaw/runOpenClaw.ts)
- [packages/happy-cli/src/persistence.ts](packages/happy-cli/src/persistence.ts)
- [packages/happy-cli/src/test-setup.ts](packages/happy-cli/src/test-setup.ts)
- [packages/happy-cli/src/testing/currentIntegrationEnv.ts](packages/happy-cli/src/testing/currentIntegrationEnv.ts)
- [packages/happy-cli/src/testing/installIntegrationEnvironment.ts](packages/happy-cli/src/testing/installIntegrationEnvironment.ts)
- [packages/happy-cli/src/testing/integration.setup.authenticated.ts](packages/happy-cli/src/testing/integration.setup.authenticated.ts)
- [packages/happy-cli/src/testing/integration.setup.empty.ts](packages/happy-cli/src/testing/integration.setup.empty.ts)
- [packages/happy-cli/src/testing/integrationEnvironment.ts](packages/happy-cli/src/testing/integrationEnvironment.ts)
- [packages/happy-cli/src/ui/doctor.ts](packages/happy-cli/src/ui/doctor.ts)

</details>



The daemon is a long-running background process that manages AI coding sessions and enables remote control from mobile and web clients. It provides session lifecycle management, keeps the system alive when the user is away, and automatically updates itself when the CLI version changes.

## Purpose and Architecture

The daemon serves three primary functions:

1.  **Remote Session Management**: Spawns and tracks AI agent sessions on behalf of remote clients (mobile app, web app).
2.  **Version Management**: Detects CLI upgrades and automatically restarts with the latest version.
3.  **Session Discovery**: Tracks both daemon-spawned sessions and user-started terminal sessions via a webhook mechanism.

### Daemon Architecture Diagram

```mermaid
graph TB
    subgraph "CLI Entry Point"
        CLIMain["index.ts<br/>main()"]
        DaemonCmd["'daemon' subcommand<br/>handler"]
    end
    
    subgraph "Daemon Process"
        StartDaemon["startDaemon()<br/>daemon/run.ts:46"]
        ControlServer["startDaemonControlServer()<br/>daemon/controlServer.ts:14"]
        HTTPEndpoints["HTTP Endpoints<br/>Fastify Server"]
        SessionMap["pidToTrackedSession<br/>Map&lt;number, TrackedSession&gt;"]
        Heartbeat["Version Check Loop<br/>60s interval"]
    end
    
    subgraph "State Management"
        StateFile["daemon.state.json<br/>DaemonLocallyPersistedState"]
        LockFile["daemon.state.json.lock<br/>Exclusive Lock"]
        Logger["Logger<br/>*-daemon.log files"]
    end
    
    subgraph "Control Communication"
        ControlClient["daemon/controlClient.ts"]
        ListSessions["listDaemonSessions()"]
        StopSession["stopDaemonSession()"]
        StopDaemon["stopDaemon()"]
    end
    
    CLIMain --> DaemonCmd
    DaemonCmd --> StartDaemon
    StartDaemon --> ControlServer
    StartDaemon --> LockFile
    ControlServer --> HTTPEndpoints
    StartDaemon --> SessionMap
    StartDaemon --> Heartbeat
    StartDaemon --> StateFile
    StartDaemon --> Logger
    
    ControlClient --> HTTPEndpoints
    ListSessions -.-> ControlClient
    StopSession -.-> ControlClient
    StopDaemon -.-> ControlClient
```

**Sources**: [packages/happy-cli/src/daemon/run.ts:46-139](), [packages/happy-cli/src/daemon/controlServer.ts:14-26](), [packages/happy-cli/src/index.ts:38-113]()

## Daemon State and Persistence

The daemon maintains local state to allow other CLI processes to discover and communicate with it.

| File | Type | Purpose | Location |
| :--- | :--- | :--- | :--- |
| `daemon.state.json` | State | PID, port, version, log path | `~/.happy/daemon.state.json` |
| `daemon.state.json.lock` | Lock | Exclusive lock (prevents multiple daemons) | `~/.happy/daemon.state.json.lock` |

### DaemonLocallyPersistedState Schema

The state file stores the following structure defined in `persistence.ts`:

```typescript
export interface DaemonLocallyPersistedState {
  pid: number;              // Process ID of daemon
  httpPort: number;         // Random port for control server
  startTime: string;        // ISO start time
  startedWithCliVersion: string;  // CLI version at startup
  lastHeartbeat?: string;   // Last heartbeat timestamp
  daemonLogPath?: string;   // Path to daemon log file
}
```

**Sources**: [packages/happy-cli/src/persistence.ts:70-77](), [packages/happy-cli/src/daemon/run.ts:35-44]()

### Lock File Mechanism

The daemon uses a lock file to ensure singleton status. It attempts to acquire an exclusive lock using `O_CREAT | O_EXCL` flags. If the file exists but the PID inside is dead, it cleans up the stale lock.

**Sources**: [packages/happy-cli/src/daemon/run.ts:129-133](), [packages/happy-cli/src/persistence.ts:154-180]()

## Daemon Lifecycle Management

### Starting the Daemon

The daemon is typically started via `happy daemon start`, which spawns a detached background process.

#### Start Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant CLI["index.ts"]
    participant Check["isDaemonRunningCurrentlyInstalledHappyVersion()"]
    participant Spawn["spawnHappyCLI(['daemon', 'start-sync'])"]
    participant DaemonProc["Daemon Process"]
    participant Lock["acquireDaemonLock()"]
    
    User->>CLI: happy daemon start
    CLI->>Check: Check if running & version matches
    Check-->>CLI: false
    CLI->>Spawn: Spawn detached
    Spawn->>DaemonProc: New process
    DaemonProc->>Lock: Acquire exclusive lock
    DaemonProc->>DaemonProc: Start control server
    DaemonProc->>DaemonProc: writeDaemonState()
```

**Sources**: [packages/happy-cli/src/daemon/run.ts:114-126](), [packages/happy-cli/src/index.ts:387-412]()

### Version Management and Auto-Restart

The daemon monitors the local `package.json` version. If it detects that the installed CLI version has changed (e.g., after an `npm install -g`), it automatically restarts itself.

1.  **Detection**: The daemon compares `packageJson.version` with its own `startedWithCliVersion` during its heartbeat loop.
2.  **Restart**: It spawns a new daemon process and then initiates its own graceful shutdown.
3.  **Cleanup**: The new daemon calls `stopDaemon()` to ensure any old version is killed before taking the lock.

**Sources**: [packages/happy-cli/src/daemon/run.ts:114-121](), [packages/happy-cli/src/daemon/controlClient.ts:142-185]()

## HTTP Control Server

The daemon runs a `fastify` server on a random localhost port to handle management requests.

### Control Server Endpoints

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/session-started` | POST | Webhook for sessions to report their PID and metadata. |
| `/list` | POST | Returns all tracked sessions (PID, Session ID, StartedBy). |
| `/stop-session` | POST | Requests the daemon to kill a specific session. |
| `/spawn-session` | POST | Commands the daemon to spawn a new agent process. |
| `/stop` | POST | Commands the daemon to shut itself down. |

**Sources**: [packages/happy-cli/src/daemon/controlServer.ts:38-192]()

### Session Tracking

The daemon tracks sessions in a `pidToTrackedSession` Map. Sessions are categorized by `startedBy`:
*   `daemon`: Sessions spawned via the `/spawn-session` endpoint (usually triggered by remote apps).
*   `terminal`: Sessions started directly by the user which "check-in" with the daemon via the `/session-started` webhook.

**Sources**: [packages/happy-cli/src/daemon/run.ts:150-161](), [packages/happy-cli/src/daemon/controlServer.ts:50-57]()

## Diagnostics and Troubleshooting

The `happy doctor` command provides deep visibility into daemon health.

### Doctor Status Output

The `runDoctorDaemon` function displays:
*   Running status and PID.
*   Control server port.
*   Start time and version.
*   Raw content of the `daemon.state.json` file.

**Sources**: [packages/happy-cli/src/ui/doctor.ts:70-98]()

### Process Identification

The `findAllHappyProcesses` utility scans the system process list to identify "runaway" happy processes, categorizing them into `daemon`, `user-session`, `dev-daemon`, etc., to assist in manual cleanup via `happy doctor clean`.

**Sources**: [packages/happy-cli/src/ui/doctor.ts:110-151](), [packages/happy-cli/src/index.ts:53-64]()

### Daemon Logs

Daemon logs are stored in `~/.happy/logs/` with a `-daemon.log` suffix. The path to the current log is stored in the daemon state.

**Sources**: [packages/happy-cli/src/ui/logger.ts:19-20](), [packages/happy-cli/src/persistence.ts:76-77]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/happy-app/sources/sync/storageTypes.ts](packages/happy-app/sources/sync/storageTypes.ts)
- [packages/happy-cli/package.json](packages/happy-cli/package.json)
- [packages/happy-cli/src/api/apiSession.ts](packages/happy-cli/src/api/apiSession.ts)
- [packages/happy-cli/src/api/types.ts](packages/happy-cli/src/api/types.ts)
- [packages/happy-cli/src/utils/createSessionMetadata.test.ts](packages/happy-cli/src/utils/createSessionMetadata.test.ts)
- [packages/happy-cli/src/utils/createSessionMetadata.ts](packages/happy-cli/src/utils/createSessionMetadata.ts)

</details>



This document describes the **session management layer** in `happy-cli`, which maintains persistent encrypted sessions between CLI instances and the Happy server. Session management handles session lifecycle, metadata updates, agent state tracking, message transmission/reception, and real-time synchronization via WebSocket.

For authentication and encryption setup, see [Encryption & Zero-Knowledge Architecture](#3.3). For the unified message format sent through sessions, see [Session Protocol](#3.2). For agent-specific protocol mapping details, see [Session Protocol Mapping](#5.2).

---

## ApiSessionClient Architecture

The `ApiSessionClient` class ([packages/happy-cli/src/api/apiSession.ts:75-604]()) is the core session manager. It coordinates WebSocket communication, message encryption/decryption, metadata/state updates, and RPC handler registration.

### Core Components

```mermaid
graph TB
    subgraph "ApiSessionClient [packages/happy-cli/src/api/apiSession.ts]"
        Socket["socket: Socket<br/>(Socket.IO)"]
        Token["token: string"]
        SessionId["sessionId: string"]
        EncKey["encryptionKey: Uint8Array"]
        EncVariant["encryptionVariant: 'legacy' | 'dataKey'"]
        Metadata["metadata: Metadata<br/>metadataVersion: number"]
        AgentState["agentState: AgentState<br/>agentStateVersion: number"]
        RpcMgr["rpcHandlerManager: RpcHandlerManager"]
        SendSync["sendSync: InvalidateSync"]
        ReceiveSync["receiveSync: InvalidateSync"]
        PendingOutbox["pendingOutbox: Array<{content, localId}>"]
        ClaudeState["claudeSessionProtocolState: ClaudeSessionProtocolState"]
    end
    
    Socket -->|"emits"| RpcMgr
    SendSync -->|"triggers"| FlushOutbox["flushOutbox()"]
    ReceiveSync -->|"triggers"| FetchMessages["fetchMessages()"]
    PendingOutbox -->|"flushed by"| FlushOutbox
    ClaudeState -->|"used by"| SendClaudeMessage["sendClaudeSessionMessage()"]
    Metadata -->|"updated via"| UpdateMetadata["updateMetadata()"]
    AgentState -->|"updated via"| UpdateAgentState["updateAgentState()"]
```

**Sources:** [packages/happy-cli/src/api/apiSession.ts:75-121]()

### Constructor and Initialization

The constructor ([packages/happy-cli/src/api/apiSession.ts:107-145]()) accepts a `token` and `Session` object, then:

1. Initializes encryption state (`encryptionKey`, `encryptionVariant`) ([packages/happy-cli/src/api/apiSession.ts:115-116]())
2. Stores initial `metadata` and `agentState` with version tracking ([packages/happy-cli/src/api/apiSession.ts:111-114]())
3. Creates `RpcHandlerManager` and registers common handlers ([packages/happy-cli/src/api/apiSession.ts:121-127]())
4. Configures Socket.IO client with authentication and `session-scoped` client type ([packages/happy-cli/src/api/apiSession.ts:133-145]())
5. Registers event handlers for `connect`, `disconnect`, `update`, `rpc-request` ([packages/happy-cli/src/api/apiSession.ts:151-178]())
6. Initializes `InvalidateSync` instances for send/receive queues ([packages/happy-cli/src/api/apiSession.ts:117-118]())

**Sources:** [packages/happy-cli/src/api/apiSession.ts:107-145]()

---

## Session Lifecycle

### Session Creation

Sessions are created by the API client before instantiating `ApiSessionClient`. The CLI uses `createSessionMetadata` ([packages/happy-cli/src/utils/createSessionMetadata.ts:70-96]()) to generate the initial payload.

```mermaid
sequenceDiagram
    participant CLI as CLI Main
    participant Factory as createSessionMetadata()
    participant API as ApiClient
    participant Server as Happy Server
    participant SessionClient as ApiSessionClient
    
    CLI->>Factory: flavor, machineId, sandbox
    Factory-->>CLI: {state, metadata}
    CLI->>API: getOrCreateSession({tag, metadata, state})
    API->>Server: POST /v3/sessions
    Server-->>API: CreateSessionResponse
    API-->>CLI: Session object
    CLI->>SessionClient: new ApiSessionClient(token, session)
    SessionClient->>Server: WebSocket connect
```

**Sources:** [packages/happy-cli/src/utils/createSessionMetadata.ts:70-96](), [packages/happy-cli/src/api/apiSession.ts:107-145]()

### Session States

Sessions maintain two primary state objects defined by Zod schemas ([packages/happy-app/sources/sync/storageTypes.ts:7-52]()):

| State Object | Type | Purpose | Versioning |
|---|---|---|---|
| `metadata` | `Metadata` | Session configuration (path, flavor, sandbox, machineId) | `metadataVersion` |
| `agentState` | `AgentState` | Runtime status (controlledByUser, tool requests) | `agentStateVersion` |

Both states are:
- **Encrypted** with `encryptionKey` before transmission.
- **Versioned** using optimistic locking to prevent concurrent update conflicts.
- **Synchronized** via Socket.IO acknowledged events (`update-metadata`, `update-state`).

**Sources:** [packages/happy-app/sources/sync/storageTypes.ts:7-76](), [packages/happy-cli/src/api/apiSession.ts:78-81]()

### Session Termination

The `close()` method ([packages/happy-cli/src/api/apiSession.ts:598-603]()) terminates a session:

1. Stop `sendSync` and `receiveSync` queues.
2. Close WebSocket connection.
3. Optionally send `session-end` event via `sendSessionDeath()` ([packages/happy-cli/src/api/apiSession.ts:490-492]()).

**Sources:** [packages/happy-cli/src/api/apiSession.ts:598-603](), [packages/happy-cli/src/api/apiSession.ts:490-492]()

---

## Message Flow

### Outbound Message Pipeline

Messages flow through an encryption and queueing pipeline before transmission. The system supports a unified `ACPMessageData` format ([packages/happy-cli/src/api/apiSession.ts:28-47]()).

```mermaid
graph LR
    Source["Agent Output<br/>(Claude/Codex/etc)"]
    Mapper["Protocol Mapper<br/>mapClaudeLogMessageToSessionEnvelopes()"]
    Envelope["SessionEnvelope<br/>(from @slopus/happy-wire)"]
    Enqueue["enqueueSessionProtocolEnvelope()"]
    Encrypt["encrypt(encryptionKey, variant, content)"]
    Outbox["pendingOutbox<br/>Array<{content, localId}>"]
    Flush["flushOutbox()"]
    HTTP["POST /v3/sessions/:id/messages"]
    
    Source --> Mapper
    Mapper --> Envelope
    Envelope --> Enqueue
    Enqueue --> Encrypt
    Encrypt --> Outbox
    Outbox --> Flush
    Flush --> HTTP
```

**Key functions:**

- `sendSessionProtocolMessage(envelope)` ([packages/happy-cli/src/api/apiSession.ts:413-425]()): Encapsulates an envelope and queues it.
- `enqueueMessage(content, invalidate)` ([packages/happy-cli/src/api/apiSession.ts:337-346]()): Encrypts and adds to `pendingOutbox`.
- `flushOutbox()` ([packages/happy-cli/src/api/apiSession.ts:311-335]()): Batch POSTs messages to the server using `axios`.

**Sources:** [packages/happy-cli/src/api/apiSession.ts:311-425]()

### Inbound Message Pipeline

Messages arrive via **fast-path WebSocket** updates or **catch-up HTTP polling**.

#### Fast-Path WebSocket

The `socket.on('update')` handler ([packages/happy-cli/src/api/apiSession.ts:178-215]()) processes incoming messages:
1. Validates sequence continuity (`seq === lastSeq + 1`).
2. Decrypts `content.c` using `decrypt()` ([packages/happy-cli/src/api/encryption.ts]()).
3. Routes to `routeIncomingMessage()`.

If a sequence gap is detected, it triggers `receiveSync.invalidate()` to perform a full catch-up fetch.

**Sources:** [packages/happy-cli/src/api/apiSession.ts:178-215]()

#### Catch-Up HTTP Polling

The `fetchMessages()` method ([packages/happy-cli/src/api/apiSession.ts:256-309]()) paginates through messages after `lastSeq`:
1. Requests `GET /v3/sessions/:id/messages?after_seq={lastSeq}`.
2. Decrypts each message in the batch.
3. Updates `lastSeq` to maintain synchronization.

**Sources:** [packages/happy-cli/src/api/apiSession.ts:256-309]()

---

## Metadata and Agent State Management

### Metadata Updates

Metadata updates use optimistic locking with automatic retry on version mismatches:

```mermaid
sequenceDiagram
    participant Caller
    participant Lock as metadataLock (AsyncLock)
    participant Handler as updateMetadata(fn)
    participant Server as socket.emitWithAck('update-metadata')
    
    Caller->>Handler: updateMetadata((meta) => newMeta)
    Handler->>Lock: Acquire lock
    Handler->>Handler: newMeta = fn(metadata)
    Handler->>Handler: Encrypt newMeta
    Handler->>Server: {sid, expectedVersion, metadata}
    Server-->>Handler: {result: 'success', version, metadata}
    alt result === 'success'
        Handler->>Handler: Update local metadata + version
    else result === 'version-mismatch'
        Handler->>Handler: Decrypt server metadata, retry fn
    end
    Handler->>Lock: Release lock
```

**Sources:** [packages/happy-cli/src/api/apiSession.ts:528-547](), [packages/happy-cli/src/api/apiSession.ts:87]()

### Keep-Alive and Status

The `keepAlive()` method ([packages/happy-cli/src/api/apiSession.ts:475-485]()) sends volatile heartbeats via `session-alive`:
- `thinking`: Boolean indicating if the agent is active.
- `mode`: `'local'` or `'remote'`.
- `time`: Current timestamp.

**Sources:** [packages/happy-cli/src/api/apiSession.ts:475-485]()

---

## Encryption and Security

### Encryption Flow

All data is encrypted before leaving the CLI. The `ApiSessionClient` supports two variants: `legacy` (TweetNaCl) and `dataKey` (AES-256-GCM) ([packages/happy-cli/src/api/apiSession.ts:88-89]()).

| Step | Action | Reference |
|---|---|---|
| **Encrypt** | `encrypt(key, variant, plaintext)` | [packages/happy-cli/src/api/encryption.ts]() |
| **Encode** | `encodeBase64(ciphertext)` | [packages/happy-cli/src/api/encryption.ts]() |
| **Wrap** | `{ t: 'encrypted', c: base64 }` | [packages/happy-cli/src/api/apiSession.ts:340]() |

**Sources:** [packages/happy-cli/src/api/apiSession.ts:337-346](), [packages/happy-cli/src/api/apiSession.ts:115-116]()

---

## Protocol Mapping (Claude)

The CLI manages complex subagent lifecycles for Claude sessions using `ClaudeSessionProtocolState` ([packages/happy-cli/src/api/apiSession.ts:91-101]()).

| State Field | Purpose |
|---|---|
| `uuidToProviderSubagent` | Maps internal message UUIDs to Claude subagent IDs. |
| `bufferedSubagentMessages` | Stores messages that arrive before their subagent is registered. |
| `activeSubagents` | Tracks subagents currently processing tasks. |

**Sources:** [packages/happy-cli/src/api/apiSession.ts:91-101](), [packages/happy-cli/src/api/apiSession.ts:15-20]()

---

# Page: Development Modes

# Development Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dev-environments.md](docs/dev-environments.md)
- [environments/environments.ts](environments/environments.ts)
- [packages/happy-app-logs/package.json](packages/happy-app-logs/package.json)
- [packages/happy-app-logs/src/server.ts](packages/happy-app-logs/src/server.ts)
- [packages/happy-app-logs/tsconfig.json](packages/happy-app-logs/tsconfig.json)
- [packages/happy-app/sources/sync/serverConfig.ts](packages/happy-app/sources/sync/serverConfig.ts)
- [packages/happy-cli/src/daemon/controlServer.ts](packages/happy-cli/src/daemon/controlServer.ts)
- [packages/happy-cli/src/daemon/run.ts](packages/happy-cli/src/daemon/run.ts)
- [packages/happy-cli/src/index.ts](packages/happy-cli/src/index.ts)
- [packages/happy-cli/src/modules/common/registerCommonHandlers.ts](packages/happy-cli/src/modules/common/registerCommonHandlers.ts)
- [packages/happy-cli/src/openclaw/runOpenClaw.ts](packages/happy-cli/src/openclaw/runOpenClaw.ts)
- [packages/happy-cli/src/persistence.ts](packages/happy-cli/src/persistence.ts)
- [packages/happy-cli/src/ui/doctor.ts](packages/happy-cli/src/ui/doctor.ts)

</details>



## Purpose and Scope

This document describes the development mode system in `happy-cli`, which allows running stable and development versions of the CLI side-by-side with completely isolated data. This is achieved through environment variable manipulation, specifically `HAPPY_HOME_DIR`, ensuring that configuration, authentication, and daemon processes remain distinct.

---

## Overview

The Happy system supports two primary isolated runtime environments for the CLI and its associated daemon:

| Mode | Data Directory | Purpose | Visual Indicator |
|------|----------------|---------|------------------|
| **Stable** | `~/.happy/` | Production-ready version | `✅ STABLE MODE` |
| **Dev** | `~/.happy-dev/` | Local development/testing | `🔧 DEV MODE` |

Both modes can run simultaneously. Each maintains separate authentication credentials, daemon processes (on different ports), session histories, and log files.

**Sources:** [packages/happy-cli/src/daemon/run.ts:34-44](), [packages/happy-cli/src/ui/doctor.ts:22-31]()

---

## Environment Variable Mechanism

### HAPPY_HOME_DIR Resolution

The entire isolation system is built on the `HAPPY_HOME_DIR` environment variable. The system configuration logic resolves this variable to determine where to store all persistent state.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["'Run in Dev Mode'"]
    end

    subgraph "Code Entity Space"
        ENV_VAR["process.env.HAPPY_HOME_DIR"]
        CONFIG["configuration.ts"]
        LOGS["logsDir"]
        SETTINGS["settingsFile"]
        DAEMON["daemonStateFile"]
    end

    UserIntent --> ENV_VAR
    ENV_VAR --> CONFIG
    CONFIG --> LOGS
    CONFIG --> SETTINGS
    CONFIG --> DAEMON
```

**Diagram: Data Directory Resolution**

When `HAPPY_HOME_DIR` is set (e.g., to `~/.happy-dev`), the following entities are redirected:
- **Settings:** `settings.json` [packages/happy-cli/src/persistence.ts:80-82]()
- **Credentials:** `access.key` [packages/happy-cli/src/persistence.ts:210-215]()
- **Daemon State:** `daemon.state.json` [packages/happy-cli/src/ui/doctor.ts:90-91]()
- **Logs:** The directory used by the `logger` [packages/happy-cli/src/ui/doctor.ts:157-159]()

**Sources:** [packages/happy-cli/src/ui/doctor.ts:22-45](), [packages/happy-cli/src/persistence.ts:121-124]()

---

## Implementation Details

### Daemon Isolation

The daemon process (`startDaemon`) utilizes a `HAPPY_VARIANT` environment variable to further distinguish between modes. If `HAPPY_VARIANT` is set to `dev`, the daemon appends a `-dev` suffix to the hostname in its machine metadata.

```mermaid
sequenceDiagram
    participant CLI as "happy-cli"
    participant RUN as "daemon/run.ts"
    participant META as "initialMachineMetadata"
    
    CLI->>RUN: startDaemon()
    RUN->>RUN: Check process.env.HAPPY_VARIANT
    alt is 'dev'
        RUN->>META: host = hostname + '-dev'
    else is stable
        RUN->>META: host = hostname
    end
    RUN->>META: happyHomeDir = configuration.happyHomeDir
```

**Diagram: Daemon Metadata Differentiation**

**Sources:** [packages/happy-cli/src/daemon/run.ts:34-44](), [packages/happy-cli/src/daemon/run.ts:46-47]()

### Process Tracking

The `doctor` command identifies processes based on their type and mode. It distinguishes between standard daemon processes and `dev-daemon` processes by inspecting the command line and environment.

**Sources:** [packages/happy-cli/src/ui/doctor.ts:110-143](), [packages/happy-cli/src/daemon/doctor.ts:1-10]()

---

## Development Environment Manager

The repository includes a dedicated environment manager in `environments/environments.ts` to facilitate testing isolated stacks (server + web + CLI).

### Environment Configuration

Each environment created via the manager maintains a `environment.json` file containing:
- `HAPPY_HOME_DIR`: Isolated CLI data.
- `HAPPY_SERVER_URL`: Pointing to a local server instance.
- `serverPort` / `expoPort`: Unique ports to avoid collisions.

**Sources:** [environments/environments.ts:78-88](), [environments/environments.ts:112-123]()

### Wrapper Scripts

The manager generates an `env.sh` script for each environment. Sourcing this script applies the isolation variables to the current shell.

```bash
# Example env.sh content generated by buildEnvSh
export HAPPY_HOME_DIR="..."
export HAPPY_SERVER_URL="http://localhost:..."
```

**Sources:** [environments/environments.ts:124-127](), [docs/dev-environments.md:13-20]()

---

## Comparison of Modes

| Feature | Stable Mode | Dev Mode |
| :--- | :--- | :--- |
| **Primary Variable** | Default (unset) | `HAPPY_HOME_DIR=~/.happy-dev` |
| **Variant Flag** | Unset | `HAPPY_VARIANT=dev` |
| **Daemon Lock** | `~/.happy/daemon.lock` | `~/.happy-dev/daemon.lock` |
| **Machine Name** | `hostname` | `hostname-dev` |
| **Process Type** | `daemon` | `dev-daemon` |

**Sources:** [packages/happy-cli/src/daemon/run.ts:34-44](), [packages/happy-cli/src/daemon/run.ts:129-133](), [packages/happy-cli/src/ui/doctor.ts:121-131]()

---

## Example Workflow: Isolated CLI Testing

1. **Create Environment**: `pnpm env:new my-test-env` creates a directory in `environments/data/envs/my-test-env`.
2. **Use Environment**: `pnpm env:use my-test-env` sets this as the active dev target.
3. **Run CLI**: `pnpm env:cli daemon start` launches the daemon using the isolated `HAPPY_HOME_DIR`.

This workflow ensures that `authAndSetupMachineIfNeeded()` [packages/happy-cli/src/daemon/run.ts:147]() interacts only with the dev-specific `access.key` and settings.

**Sources:** [docs/dev-environments.md:7-11](), [docs/dev-environments.md:29-40]()

---

# Page: AI Agent Integration

# AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/happy-app/sources/components/tools/ToolView.tsx](packages/happy-app/sources/components/tools/ToolView.tsx)
- [packages/happy-cli/src/agent/acp/AcpBackend.ts](packages/happy-cli/src/agent/acp/AcpBackend.ts)
- [packages/happy-cli/src/agent/acp/runAcp.test.ts](packages/happy-cli/src/agent/acp/runAcp.test.ts)
- [packages/happy-cli/src/agent/acp/runAcp.ts](packages/happy-cli/src/agent/acp/runAcp.ts)
- [packages/happy-cli/src/agent/acp/sessionConfigMetadata.test.ts](packages/happy-cli/src/agent/acp/sessionConfigMetadata.test.ts)
- [packages/happy-cli/src/agent/acp/sessionConfigMetadata.ts](packages/happy-cli/src/agent/acp/sessionConfigMetadata.ts)
- [packages/happy-cli/src/codex/codex.integration.test.ts](packages/happy-cli/src/codex/codex.integration.test.ts)
- [packages/happy-cli/src/codex/codexAppServerClient.test.ts](packages/happy-cli/src/codex/codexAppServerClient.test.ts)
- [packages/happy-cli/src/codex/codexAppServerClient.ts](packages/happy-cli/src/codex/codexAppServerClient.ts)
- [packages/happy-cli/src/codex/codexAppServerTypes.ts](packages/happy-cli/src/codex/codexAppServerTypes.ts)
- [packages/happy-cli/src/codex/runCodex.ts](packages/happy-cli/src/codex/runCodex.ts)
- [packages/happy-cli/src/openclaw/openclawAuth.test.ts](packages/happy-cli/src/openclaw/openclawAuth.test.ts)

</details>



This document provides an overview of how `happy-cli` integrates with AI coding agent backends: Claude Code, Codex, Gemini, and generic ACP agents. Each agent uses a different subprocess communication model, but all produce `SessionEnvelope` messages that flow through `ApiSessionClient` to the server.

## Agent Integration Overview

| Agent | Backend Flavor | `ApiSessionClient` Send Method | Mapper |
|-------|---------------|-------------------------------|--------|
| Claude Code | `claude` | `sendClaudeSessionMessage()` | `mapClaudeLogMessageToSessionEnvelopes` |
| Codex | `codex` | `sendSessionProtocolMessage()` directly | `mapCodexMcpMessageToSessionEnvelopes` |
| Gemini | `gemini` | `sendAgentMessage('gemini', ...)` | ACP format, app-side rendering |
| Generic ACP | `acp` | `sendAgentMessage(provider, ...)` | ACP format, app-side rendering |

All agents share session creation via `createSessionMetadata()` in [packages/happy-cli/src/utils/createSessionMetadata.ts:1-96](), producing `BackendFlavor`-tagged `Metadata` and `AgentState` objects for session initialization.

Sources: [packages/happy-cli/src/api/apiSession.ts:352-450](), [packages/happy-cli/src/utils/createSessionMetadata.ts:1-96](), [packages/happy-cli/src/codex/runCodex.ts:66-100](), [packages/happy-cli/src/agent/acp/runAcp.ts:101-115]()

## Integration Architecture

**Agent Integration Data Flow**: How each agent backend maps provider-specific events to the unified `SessionEnvelope` stream.

```mermaid
graph TB
    subgraph "Entry Points (happy-cli)"
        RunClaude["runClaude()\nrunClaude.ts"]
        RunCodex["runCodex()\nrunCodex.ts"]
        RunAcp["runAcp()\nrunAcp.ts"]
    end

    subgraph "Agent Subprocess Communication"
        ClaudeLoop["loop()\nclaude/loop.ts\nClaude SDK stream or JSONL"]
        CodexApp["CodexAppServerClient\ncodex/codexAppServerClient.ts\nJSON-RPC 2.0 over STDIO"]
        AcpBackend["AcpBackend\nagent/acp/AcpBackend.ts\nACP over STDIO"]
    end

    subgraph "Message Mappers"
        ClaudeMapper["mapClaudeLogMessageToSessionEnvelopes()\nclaude/utils/sessionProtocolMapper.ts"]
        CodexMapper["mapCodexMcpMessageToSessionEnvelopes()\ncodex/utils/sessionProtocolMapper.ts"]
        AcpFormat["ACPMessageData format\napiSession.ts"]
    end

    subgraph "ApiSessionClient (api/apiSession.ts)"
        SendClaude["sendClaudeSessionMessage()"]
        SendCodex["sendSessionProtocolMessage()"]
        SendAgent["sendAgentMessage(provider, body)"]
        Envelope["SessionEnvelope\n@slopus/happy-wire"]
    end

    SRV["happy-server\n(stores encrypted SessionEnvelopes)"]

    RunClaude --> ClaudeLoop --> ClaudeMapper --> SendClaude --> Envelope
    RunCodex --> CodexApp --> CodexMapper --> SendCodex --> Envelope
    RunAcp --> AcpBackend --> AcpFormat --> SendAgent --> Envelope
    Envelope --> SRV
```

Sources: [packages/happy-cli/src/api/apiSession.ts:352-450](), [packages/happy-cli/src/codex/runCodex.ts:110-132](), [packages/happy-cli/src/codex/codexAppServerClient.ts:1-14](), [packages/happy-cli/src/agent/acp/runAcp.ts:124-228]()

## Common Entry Point Pattern

All agent entry points follow a consistent initialization pattern:

1. **Session Metadata**: Call `createSessionMetadata({ flavor, machineId, startedBy, sandbox })` in [packages/happy-cli/src/utils/createSessionMetadata.ts:101-106]() to produce typed `Metadata` and `AgentState`.
2. **Session Creation**: Generate `sessionTag` with `randomUUID()`, call `api.getOrCreateSession({ tag, metadata, state })` [packages/happy-cli/src/codex/runCodex.ts:101-107]().
3. **Machine Registration**: Read `machineId` from settings, call `api.getOrCreateMachine()` with `initialMachineMetadata` [packages/happy-cli/src/codex/runCodex.ts:84-95]().
4. **Offline Handling**: Use `setupOfflineReconnection()` to create a stub `ApiSessionClient` if the server is unreachable [packages/happy-cli/src/codex/runCodex.ts:117-130]().
5. **Message Queue**: Create `MessageQueue2<EnhancedMode>` with a mode hash function; used to detect when permission mode or model changes require agent restart [packages/happy-cli/src/codex/runCodex.ts:148-151]().
6. **Happy MCP Server**: Start `startHappyServer(session)` to expose the `happy-mcp` HTTP bridge for MCP tools [packages/happy-cli/src/codex/runCodex.ts:20]().
7. **Permission Handlers**: Instantiate agent-specific permission handler (e.g., `CodexPermissionHandler`) [packages/happy-cli/src/codex/runCodex.ts:113]().
8. **RPC Registration**: Register `abort` and `killSession` RPC handlers on `session.rpcHandlerManager` [packages/happy-cli/src/codex/runCodex.ts:26]().

**Session Initialization Sequence**

```mermaid
sequenceDiagram
    participant Entry as "runX() Entry Point"
    participant CSM as "createSessionMetadata()"
    participant API as "ApiClient"
    participant SRV as "happy-server"
    participant ASC as "ApiSessionClient"
    participant MQ as "MessageQueue2"

    Entry->>CSM: "createSessionMetadata({ flavor, machineId, ... })"
    CSM-->>Entry: "{ state: AgentState, metadata: Metadata }"
    Entry->>API: "getOrCreateSession({ tag, metadata, state })"
    API->>SRV: "POST /v1/sessions"
    SRV-->>API: "session or null (offline)"
    alt "Server Online"
        API-->>Entry: "Session object"
        Entry->>ASC: "api.sessionSyncClient(session)"
    else "Server Offline"
        Entry->>ASC: "createOfflineSessionStub()"
        Note over Entry,ASC: "setupOfflineReconnection() handles hot-swap"
    end
    Entry->>API: "getOrCreateMachine({ machineId, metadata })"
    Entry->>MQ: "new MessageQueue2<EnhancedMode>(hashFn)"
    Entry->>ASC: "session.onUserMessage(callback)"
```

Sources: [packages/happy-cli/src/codex/runCodex.ts:84-132](), [packages/happy-cli/src/agent/acp/runAcp.ts:3-17](), [packages/happy-cli/src/api/apiSession.ts:105-227]()

## Message Queue and Mode Boundaries

All agents use `MessageQueue2<EnhancedMode>` to buffer user messages and enforce mode boundaries. When the hash changes between messages, the queue signals `isolate: true` and the agent restarts its session with updated configuration.

`EnhancedMode` fields tracked per agent:

| Agent | Fields in hash | Restart Behavior |
|-------|---------------|-----------------|
| Claude | `permissionMode`, `model`, `fallbackModel`, `customSystemPrompt`, etc. | Kills `claudeProcess`, spawns new subprocess |
| Codex | `permissionMode`, `model` | Calls `client.reconnectAndResumeThread()`, starts new Codex session |
| ACP/Gemini | `permissionMode`, `model` | Creates new `AcpBackend` instance |

Sources: [packages/happy-cli/src/codex/runCodex.ts:148-151](), [packages/happy-cli/src/agent/acp/runAcp.ts:11-12]()

## Protocol-Specific Integration

### Codex Integration

`runCodex()` ([packages/happy-cli/src/codex/runCodex.ts]()) uses `CodexAppServerClient` ([packages/happy-cli/src/codex/codexAppServerClient.ts]()) to drive Codex via the JSON-RPC 2.0 protocol (`codex app-server`). This replaces legacy MCP-based clients to support interactive approvals and mobile routing for `exec:request`, `patch:request`, and `mcp:call`.

For details, see [Session Protocol Mapping](#5.2).

### ACP and Gemini Integration

Gemini and other ACP-compatible agents run through `runAcp()` ([packages/happy-cli/src/agent/acp/runAcp.ts]()) using the `AcpBackend` class, which provides a universal backend implementation over the official `@agentclientprotocol/sdk`.

**ACP Integration Pipeline**

```mermaid
graph TB
    RA["runAcp()\nacp/runAcp.ts"]
    AB["AcpBackend\nagent/acp/AcpBackend.ts"]
    SDK["@agentclientprotocol/sdk\nClientSideConnection"]
    PROC["Agent Child Process\n(opencode, gemini, etc.)"]
    TH["TransportHandler\nagent/transport/*.ts"]
    ASC["ApiSessionClient\nsendAgentMessage()"]
    
    RA -->|"constructs"| AB
    AB -->|"spawns"| PROC
    AB -->|"creates"| SDK
    SDK <---|"ndJSON over STDIO"| PROC
    AB -->|"delegates to"| TH
    AB -->|"maps to"| ASC
```

For details, see [Agent Communication Protocol (ACP)](#5.1).

## Message Normalization

To ensure consistency across various agent outputs (which may use hyphenated or underscored naming conventions), `happy-cli` applies normalization via Zod schemas. This transforms types like `tool-call` to the canonical `tool_use` form before the messages are stored or transmitted.

For details, see [Message Normalization](#5.3).

Sources: [packages/happy-cli/src/agent/acp/runAcp.ts:124-228](), [packages/happy-cli/src/agent/acp/sessionUpdateHandlers.ts:102-109]()

---

# Page: Agent Communication Protocol (ACP)

# Agent Communication Protocol (ACP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/generic-acp-runner.md](docs/plans/generic-acp-runner.md)
- [packages/happy-app/sources/components/tools/ToolView.tsx](packages/happy-app/sources/components/tools/ToolView.tsx)
- [packages/happy-cli/README.md](packages/happy-cli/README.md)
- [packages/happy-cli/src/agent/acp/AcpBackend.ts](packages/happy-cli/src/agent/acp/AcpBackend.ts)
- [packages/happy-cli/src/agent/acp/AcpSessionManager.test.ts](packages/happy-cli/src/agent/acp/AcpSessionManager.test.ts)
- [packages/happy-cli/src/agent/acp/AcpSessionManager.ts](packages/happy-cli/src/agent/acp/AcpSessionManager.ts)
- [packages/happy-cli/src/agent/acp/acpAgentConfig.test.ts](packages/happy-cli/src/agent/acp/acpAgentConfig.test.ts)
- [packages/happy-cli/src/agent/acp/acpAgentConfig.ts](packages/happy-cli/src/agent/acp/acpAgentConfig.ts)
- [packages/happy-cli/src/agent/acp/runAcp.test.ts](packages/happy-cli/src/agent/acp/runAcp.test.ts)
- [packages/happy-cli/src/agent/acp/runAcp.ts](packages/happy-cli/src/agent/acp/runAcp.ts)
- [packages/happy-cli/src/agent/acp/sessionConfigMetadata.test.ts](packages/happy-cli/src/agent/acp/sessionConfigMetadata.test.ts)
- [packages/happy-cli/src/agent/acp/sessionConfigMetadata.ts](packages/happy-cli/src/agent/acp/sessionConfigMetadata.ts)
- [packages/happy-cli/src/openclaw/openclawAuth.test.ts](packages/happy-cli/src/openclaw/openclawAuth.test.ts)

</details>



## Purpose & Scope

This page documents how `happy-cli` integrates with AI agent subprocesses using the Agent Client Protocol (ACP). It covers the `runAcp` function, the `AcpBackend` class, child process lifecycle management, session config metadata propagation, and permission handling.

The ACP integration allows Happy to wrap any compatible AI agent CLI (like `gemini`, `opencode`, or custom agents) and expose them to the remote control platform with end-to-end encryption.

---

## Architecture Overview

The ACP integration bridges the gap between the official `@agentclientprotocol/sdk` (which handles stdio-based JSON-RPC) and the Happy `SessionProtocol` (which handles encrypted remote events).

**Diagram: ACP Integration Code Entities**

```mermaid
graph TD
    subgraph "Happy CLI Space"
        runAcp["runAcp()"]
        AcpBackend["AcpBackend Class"]
        AcpSessionManager["AcpSessionManager Class"]
        GenericAcpPH["GenericAcpPermissionHandler"]
    end

    subgraph "External Process Space"
        AgentProc["Agent Subprocess (e.g. gemini)"]
        HappyMCP["happy-mcp.mjs (MCP Bridge)"]
    end

    subgraph "Network Space"
        ApiSessionClient["ApiSessionClient"]
        WireProtocol["@slopus/happy-wire"]
    end

    runAcp --> AcpBackend
    runAcp --> AcpSessionManager
    runAcp --> GenericAcpPH
    AcpBackend --> AgentProc
    runAcp --> HappyMCP
    AcpSessionManager --> WireProtocol
    runAcp --> ApiSessionClient
```
Sources: [packages/happy-cli/src/agent/acp/runAcp.ts:1-20](), [packages/happy-cli/src/agent/acp/AcpBackend.ts:1-30](), [packages/happy-cli/src/agent/acp/AcpSessionManager.ts:1-31]()

---

## The `runAcp` Function

`runAcp` is the top-level entry point for all ACP-based agents. It initializes the environment, spawns the agent, and manages the main communication loop.

### Startup Sequence

**Diagram: `runAcp` Startup Flow**

```mermaid
sequenceDiagram
    participant CLI as "happy CLI"
    participant runAcp as "runAcp()"
    participant Api as "ApiClient"
    participant Backend as "AcpBackend"
    participant Manager as "AcpSessionManager"

    CLI->>runAcp: "Invoke with command + args"
    runAcp->>Api: "getOrCreateSession()"
    runAcp->>Manager: "new AcpSessionManager()"
    runAcp->>Backend: "new AcpBackend(options)"
    runAcp->>Backend: "startSession()"
    Backend-->>runAcp: "acpSessionId"
    runAcp->>runAcp: "Enter message loop"
```
Sources: [packages/happy-cli/src/agent/acp/runAcp.ts:450-550]()

### Message Loop & Turn Lifecycle

After startup, `runAcp` enters a loop waiting for user messages. It utilizes `AcpSessionManager` to track "turns" (single request/response cycles).

1.  **Turn Start**: When a message is received, `sessionManager.startTurn()` is called to emit a `turn-start` envelope [packages/happy-cli/src/agent/acp/runAcp.ts:896-900]().
2.  **Prompting**: The prompt is sent to the backend via `backend.sendPrompt(acpSessionId, prompt)` [packages/happy-cli/src/agent/acp/runAcp.ts:912-915]().
3.  **Status Monitoring**: The loop waits for the backend to return to an `idle` status [packages/happy-cli/src/agent/acp/runAcp.ts:917-920]().
4.  **Turn End**: `sessionManager.endTurn('completed')` is called to finalize the cycle [packages/happy-cli/src/agent/acp/runAcp.ts:922-925]().

---

## `AcpBackend` Class

`AcpBackend` implements the `AgentBackend` interface and manages the underlying child process.

### Process Lifecycle
The class uses `node:child_process`'s `spawn` to start the agent [packages/happy-cli/src/agent/acp/AcpBackend.ts:380-395](). It converts Node.js streams to Web Streams to satisfy the `@agentclientprotocol/sdk` requirements [packages/happy-cli/src/agent/acp/AcpBackend.ts:217-250]().

### Error Handling & Retries
The backend implements an exponential backoff retry mechanism for the `initialize` and `newSession` ACP handshake steps [packages/happy-cli/src/agent/acp/AcpBackend.ts:41-48]().
*   **Max Attempts**: 3
*   **Base Delay**: 1000ms
*   **Max Delay**: 5000ms

### Transport Handlers
`AcpBackend` uses a `TransportHandler` to perform agent-specific stream filtering. This is crucial for agents that might print non-JSON noise to `stdout` [packages/happy-cli/src/agent/acp/AcpBackend.ts:201-203]().

---

## `AcpSessionManager`

This class is responsible for mapping internal `AgentMessage` types into the unified `SessionEnvelope` format used by the Happy Wire protocol.

### Mapping Logic

| AgentMessage Type | SessionEnvelope Event | Notes |
| :--- | :--- | :--- |
| `model-output` | `text` | Accumulates text deltas until a flush is triggered [packages/happy-cli/src/agent/acp/AcpSessionManager.ts:133-143](). |
| `event (thinking)` | `text (thinking: true)` | Handles both streaming and non-streaming thought blocks [packages/happy-cli/src/agent/acp/AcpSessionManager.ts:104-127](). |
| `tool-call` | `tool-call-start` | Maps ACP `callId` to a unique `cuid2` for session tracking [packages/happy-cli/src/agent/acp/AcpSessionManager.ts:145-159](). |
| `tool-result` | `tool-call-end` | Closes the tool call using the mapped ID [packages/happy-cli/src/agent/acp/AcpSessionManager.ts:161-168](). |

Sources: [packages/happy-cli/src/agent/acp/AcpSessionManager.ts:103-171]()

---

## Session Configuration & Metadata

ACP agents can provide dynamic configuration options (like model selection or operating modes). `runAcp` listens for these updates and propagates them to the session metadata.

### Configuration Extraction
The `sessionConfigMetadata.ts` utility extracts `configOptions`, `modes`, and `models` from ACP payloads [packages/happy-cli/src/agent/acp/sessionConfigMetadata.ts:127-171]().

### Metadata Merging
The `mergeAcpSessionConfigIntoMetadata` function integrates these options into the session state, allowing the Happy mobile/web app to render appropriate UI selectors for:
*   **Operating Modes** (e.g., "Ask" vs "Code")
*   **Models** (e.g., "Claude 3.5 Sonnet")
*   **Thought Levels**

Sources: [packages/happy-cli/src/agent/acp/sessionConfigMetadata.ts:173-219]()

---

## Permission Handling

ACP includes a protocol-level permission system. Happy bridges this to its own permission UI.

1.  **Request**: The agent subprocess sends a `requestPermission` via JSON-RPC.
2.  **Bridge**: `AcpBackend` catches this and calls the `AcpPermissionHandler` [packages/happy-cli/src/agent/acp/AcpBackend.ts:563-580]().
3.  **UI Resolution**: `GenericAcpPermissionHandler` (in `runAcp`) triggers a remote permission request on the Happy App [packages/happy-cli/src/agent/acp/runAcp.ts:406-430]().
4.  **Response**: Once the user approves or denies, the result is mapped back to ACP-specific `optionId` values (e.g., `proceed_once`, `cancel`) and returned to the agent [packages/happy-cli/src/agent/acp/AcpBackend.ts:650-680]().

Sources: [packages/happy-cli/src/agent/acp/AcpBackend.ts:161-174](), [packages/happy-cli/src/agent/acp/runAcp.ts:406-430]()

---

# Page: Session Protocol Mapping

# Session Protocol Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/happy-app/sources/components/tools/knownTools.tsx](packages/happy-app/sources/components/tools/knownTools.tsx)
- [packages/happy-app/sources/sync/reducer/reducer.spec.ts](packages/happy-app/sources/sync/reducer/reducer.spec.ts)
- [packages/happy-app/sources/sync/reducer/reducer.ts](packages/happy-app/sources/sync/reducer/reducer.ts)
- [packages/happy-app/sources/sync/reducer/reducerTracer.spec.ts](packages/happy-app/sources/sync/reducer/reducerTracer.spec.ts)
- [packages/happy-app/sources/sync/reducer/reducerTracer.ts](packages/happy-app/sources/sync/reducer/reducerTracer.ts)
- [packages/happy-cli/src/claude/utils/sessionProtocolMapper.test.ts](packages/happy-cli/src/claude/utils/sessionProtocolMapper.test.ts)
- [packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts](packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts)
- [packages/happy-cli/src/codex/codex.integration.test.ts](packages/happy-cli/src/codex/codex.integration.test.ts)
- [packages/happy-cli/src/codex/codexAppServerClient.test.ts](packages/happy-cli/src/codex/codexAppServerClient.test.ts)
- [packages/happy-cli/src/codex/codexAppServerClient.ts](packages/happy-cli/src/codex/codexAppServerClient.ts)
- [packages/happy-cli/src/codex/codexAppServerTypes.ts](packages/happy-cli/src/codex/codexAppServerTypes.ts)
- [packages/happy-cli/src/codex/runCodex.ts](packages/happy-cli/src/codex/runCodex.ts)

</details>



## Purpose and Scope

This page documents how agent-specific message formats are mapped to the unified Session Protocol (`SessionEnvelope` format). Each AI agent (Claude, Codex, Gemini) produces output in its own native format. The CLI translates these formats into a standardized stream of session protocol envelopes before transmission to the server.

For the Session Protocol specification itself (envelope structure, event types), see [Session Protocol](#3.2). For app-side message normalization and validation, see [Message Normalization](#5.3).

---

## Mapper Architecture

Each agent has its own mapper module that implements the translation from agent-native format to session protocol envelopes:

| Agent | Native Format | Mapper Module | Main Function |
|-------|--------------|---------------|---------------|
| Claude | `RawJSONLines` | [packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts]() | `mapClaudeLogMessageToSessionEnvelopes()` |
| Codex | MCP / app-server events | [packages/happy-cli/src/codex/utils/sessionProtocolMapper.ts]() | `mapCodexMcpMessageToSessionEnvelopes()` |

All mappers return a `MapperResult` structure containing:
- `currentTurnId: string | null` - Updated turn state
- `envelopes: SessionEnvelope[]` - Zero or more protocol envelopes to emit

The mappers are **stateful**. They maintain turn tracking and subagent resolution state across multiple invocations.

### Session Protocol Output Format

Mappers produce `SessionEnvelope` objects defined in `@slopus/happy-wire`:

```typescript
{
  id: string,           // cuid2
  time: number,         // Unix timestamp (ms)
  role: 'user' | 'agent',
  turn?: string,        // cuid2, required on all agent messages
  subagent?: string,    // cuid2, for subagent-scoped messages
  ev: SessionEvent      // Discriminated union by ev.t
}
```

**Sources:** [packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts:3-7](), [packages/happy-cli/src/codex/utils/sessionProtocolMapper.ts:1-5]()

---

## Integration with ApiSessionClient

The `ApiSessionClient` class orchestrates mapper invocations and envelope transmission:

**Diagram: Mapper Integration Flow**

```mermaid
graph TD
    Agent["Agent Process<br/>(Claude/Codex)"]
    Mapper["Mapper Function<br/>mapX...ToSessionEnvelopes()"]
    Client["ApiSessionClient"]
    State["Mapper State<br/>currentTurnId<br/>subagent maps"]
    Queue["MessageQueue2"]
    Server["happy-server"]
    
    Agent --> Mapper
    Mapper --> State
    State --> Mapper
    Mapper --> Client
    Client -->|"sendSessionProtocolMessage()"| Queue
    Queue -->|"flushOutbox()"| Server
```

**Sources:** [packages/happy-cli/src/api/apiSession.ts:352-385](), [packages/happy-cli/src/codex/runCodex.ts:148-151]()

### Claude Integration

```typescript
// ApiSessionClient stores Claude-specific state
private claudeSessionProtocolState: ClaudeSessionProtocolState = {
    currentTurnId: null,
    uuidToProviderSubagent: new Map(),
    taskPromptToSubagents: new Map(),
    providerSubagentToSessionSubagent: new Map(),
    bufferedSubagentMessages: new Map(),
    hiddenParentToolCalls: new Set(),
    startedSubagents: new Set(),
    activeSubagents: new Set(),
};

// Called for each Claude log message
sendClaudeSessionMessage(body: RawJSONLines) {
    const mapped = mapClaudeLogMessageToSessionEnvelopes(
        body, 
        this.claudeSessionProtocolState
    );
    this.claudeSessionProtocolState.currentTurnId = mapped.currentTurnId;
    for (const envelope of mapped.envelopes) {
        this.sendSessionProtocolMessage(envelope);
    }
}
```

**Sources:** [packages/happy-cli/src/api/apiSession.ts:89-99](), [packages/happy-cli/src/api/apiSession.ts:352-377]()

### Codex Integration

Codex integration uses `CodexAppServerClient` to drive the `codex app-server` JSON-RPC protocol.

```typescript
// Codex maintains turn state in runCodex.ts
let currentTurnId: string | null = null;
let codexStartedSubagents = new Set<string>();
let codexActiveSubagents = new Set<string>();
let codexProviderSubagentToSessionSubagent = new Map<string, string>();

client.setEventHandler((msg) => {
    const mapped = mapCodexMcpMessageToSessionEnvelopes(msg, {
        currentTurnId,
        startedSubagents: codexStartedSubagents,
        activeSubagents: codexActiveSubagents,
        providerSubagentToSessionSubagent: codexProviderSubagentToSessionSubagent,
    });
    currentTurnId = mapped.currentTurnId;
    for (const envelope of mapped.envelopes) {
        session.sendSessionProtocolMessage(envelope);
    }
});
```

**Sources:** [packages/happy-cli/src/codex/runCodex.ts:114-132](), [packages/happy-cli/src/codex/codexAppServerClient.ts:110-149]()

---

## Claude Session Protocol Mapper

### Overview

The Claude mapper handles JSON Lines format from local session files or remote SDK streams. It manages lazy turn initialization and complex subagent lifecycle mapping.

### Claude Mapper: Core Flow

```mermaid
sequenceDiagram
    participant Claude as Claude Output
    participant Mapper as mapClaudeLogMessageToSessionEnvelopes
    participant State as ClaudeSessionProtocolState
    participant Result as MapperResult
    
    Claude->>Mapper: RawJSONLines message
    Mapper->>Mapper: resolveProviderSubagent()
    Mapper->>State: check providerSubagentToSessionSubagent
    
    alt Subagent not yet registered
        Mapper->>State: bufferSubagentMessage()
        Mapper->>Result: empty envelopes[]
    else Subagent known or no subagent
        Mapper->>Mapper: process message
        Mapper->>Mapper: ensureTurn() if needed
        Mapper->>Mapper: maybeEmitSubagentStart()
        Mapper->>Mapper: map content blocks
        Mapper->>Result: envelopes[]
    end
    
    Result-->>Claude: {currentTurnId, envelopes}
```

**Sources:** [packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts:427-593]()

### Subagent Handling in Claude

Claude subagents (Task/Agent tool calls) require special handling to map provider-native IDs (e.g., `toolu_abc123`) to session `cuid2` identifiers.

**Diagram: Claude Subagent Resolution**

```mermaid
flowchart TD
    Input["RawJSONLines message"]
    
    Input --> HasParent{"Has parent_tool_use_id?"}
    HasParent -->|yes| ProviderID["Use as provider subagent"]
    HasParent -->|no| HasUUID{"Has parentUuid?"}
    
    HasUUID -->|yes| Inherit["Lookup in uuidToProviderSubagent"]
    HasUUID -->|no| IsSidechain{"isSidechain == true?"}
    
    IsSidechain -->|yes| HasPrompt{"Has root prompt?"}
    IsSidechain -->|no| NoSubagent["No subagent"]
    
    HasPrompt -->|yes| MatchPrompt["consumeTaskPromptSubagent()"]
    HasPrompt -->|no| SinglePending["consumeSinglePendingTaskSubagent()"]
    
    ProviderID --> MapToSession["Get/create session cuid2"]
    Inherit --> MapToSession
    MatchPrompt --> MapToSession
    SinglePending --> MapToSession
    
    MapToSession --> HasMapping{"Mapping exists?"}
    HasMapping -->|yes| Emit["Emit envelopes with subagent"]
    HasMapping -->|no| Buffer["Buffer in bufferedSubagentMessages"]
    
    NoSubagent --> EmitNoSub["Emit envelopes without subagent"]
```

**Sources:** [packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts:26-268](), [packages/happy-cli/src/claude/utils/sessionProtocolMapper.test.ts:129-151]()

---

## Codex Session Protocol Mapper

### Overview

The Codex mapper processes messages from `CodexAppServerClient`. It translates JSON-RPC notifications and events into the session protocol.

### Codex Event Mapping Table

| Codex Event Method | Session Protocol Output |
|--------------------|------------------------|
| `turn/started` | `turn-start` (new cuid2 turn) |
| `turn/completed` | `stop` for active subagents, then `turn-end(status='completed')` |
| `thread/status/changed` | Optional `turn-end` if status is terminal |
| `item/added` (text) | `text` |
| `item/added` (reasoning) | `text` with `thinking: true` |
| `exec_command_begin` | `tool-call-start` with `name: 'CodexBash'` |
| `patch_apply_begin` | `tool-call-start` with `name: 'CodexPatch'` |

**Sources:** [packages/happy-cli/src/codex/utils/sessionProtocolMapper.ts:179-384](), [packages/happy-cli/src/codex/codexAppServerClient.ts:180-201]()

---

## Turn Tracking and State Management

### Subagent Lifecycle State

Both mappers track subagent state to ensure `start` and `stop` events are emitted correctly within the turn boundaries.

**Diagram: Subagent Lifecycle in Reducer**

```mermaid
stateDiagram-v2
    [*] --> Pending: Task/Agent Tool Call
    Pending --> Active: first message from subagent
    Active --> Active: map content to envelopes
    Active --> [*]: turn-end / explicit stop
    
    state Active {
        direction LR
        StartEvent --> ContentEvents
    }
```

**Sources:** [packages/happy-app/sources/sync/reducer/reducer.ts:15-31](), [packages/happy-app/sources/sync/reducer/reducerTracer.ts:5-23]()

### Reducer Integration

The `reducer.ts` in `happy-app` processes these envelopes to build the final UI state, handling deduplication via `localId` and matching tool calls to permissions.

| Mechanism | Implementation |
|-----------|----------------|
| **Deduplication** | `localIds` and `messageIds` maps in `ReducerState` |
| **Sidechains** | `ReducerTracer` links sidechain messages to parent `Task` tools |
| **Tool Lifecycle** | Matches `tool-call-start` to `AgentState` permissions |

**Sources:** [packages/happy-app/sources/sync/reducer/reducer.ts:144-165](), [packages/happy-app/sources/sync/reducer/reducerTracer.ts:67-81]()

---

## Example Mapping Flows

### Example: Codex Bash Execution

**Input (Codex Event):**
```json
{
  "method": "item/added",
  "params": {
    "item": {
      "type": "call",
      "call": {
        "type": "exec",
        "command": ["ls", "-la"],
        "cwd": "/src"
      }
    }
  }
}
```

**Output (SessionEnvelopes):**
```json
[
  {
    "role": "agent",
    "turn": "turn-cuid",
    "ev": {
      "t": "tool-call-start",
      "call": "exec-id",
      "name": "CodexBash",
      "args": {"command": "ls -la", "cwd": "/src"}
    }
  }
]
```

**Sources:** [packages/happy-cli/src/codex/utils/sessionProtocolMapper.ts:285-305](), [packages/happy-app/sources/components/tools/knownTools.tsx:60-74]()

### Example: Claude Subagent Orphan Buffering

**Input Sequence:**
1. Assistant message with `parent_tool_use_id: "sub-1"` arrives.
2. Mapper checks `providerSubagentToSessionSubagent`. Not found.
3. Message is stored in `bufferedSubagentMessages`.
4. Later, `tool_use` for `id: "sub-1"` arrives.
5. Mapper creates `cuid2`, replays `bufferedSubagentMessages` with the new subagent ID.

**Sources:** [packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts:108-120](), [packages/happy-cli/src/claude/utils/sessionProtocolMapper.test.ts:153-188]()

---

# Page: Message Normalization

# Message Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/session-protocol-claude.md](docs/session-protocol-claude.md)
- [docs/session-protocol.md](docs/session-protocol.md)
- [packages/happy-app/sources/components/tools/knownTools.tsx](packages/happy-app/sources/components/tools/knownTools.tsx)
- [packages/happy-app/sources/sync/reducer/reducer.spec.ts](packages/happy-app/sources/sync/reducer/reducer.spec.ts)
- [packages/happy-app/sources/sync/reducer/reducer.ts](packages/happy-app/sources/sync/reducer/reducer.ts)
- [packages/happy-app/sources/sync/reducer/reducerTracer.spec.ts](packages/happy-app/sources/sync/reducer/reducerTracer.spec.ts)
- [packages/happy-app/sources/sync/reducer/reducerTracer.ts](packages/happy-app/sources/sync/reducer/reducerTracer.ts)
- [packages/happy-app/sources/sync/typesRaw.spec.ts](packages/happy-app/sources/sync/typesRaw.spec.ts)
- [packages/happy-app/sources/sync/typesRaw.ts](packages/happy-app/sources/sync/typesRaw.ts)
- [packages/happy-cli/src/claude/utils/sessionProtocolMapper.test.ts](packages/happy-cli/src/claude/utils/sessionProtocolMapper.test.ts)
- [packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts](packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts)
- [packages/happy-cli/src/codex/__tests__/sessionProtocolMapper.test.ts](packages/happy-cli/src/codex/__tests__/sessionProtocolMapper.test.ts)
- [packages/happy-cli/src/codex/utils/sessionProtocolMapper.ts](packages/happy-cli/src/codex/utils/sessionProtocolMapper.ts)
- [packages/happy-cli/src/sessionProtocol/types.test.ts](packages/happy-cli/src/sessionProtocol/types.test.ts)
- [packages/happy-cli/src/sessionProtocol/types.ts](packages/happy-cli/src/sessionProtocol/types.ts)

</details>



## Purpose and Scope

Message normalization is the process of transforming agent messages from different providers into a single canonical format for consistent processing in the Happy mobile/web app. Different AI agent providers (Claude, Codex, Gemini) use different naming conventions for tool calls and tool results. The normalization layer accepts both hyphenated types (e.g., `tool-call`, `tool-call-result`) and underscore types (e.g., `tool_use`, `tool_result`), transforming them into the canonical underscore format during validation.

This page covers the app-side normalization layer only. For information about the Session Protocol format used for transmission, see [3.2 Session Protocol](). For agent-specific mapping from provider formats to session protocol, see [5.2 Session Protocol Mapping]().

**Sources:** [packages/happy-app/sources/sync/typesRaw.ts:1-463]()

---

## Cross-Agent Format Compatibility

### The Format Divergence Problem

Different agent providers emit tool call events with incompatible naming conventions:

| Provider | Tool Call Type | Tool Result Type | ID Field | Content Field |
|----------|---------------|------------------|----------|---------------|
| Claude SDK | `tool_use` | `tool_result` | `id` | `content` |
| Codex | `tool-call` | `tool-call-result` | `callId` | `output` |
| Gemini | `tool-call` | `tool-call-result` | `callId` | `output` |

Without normalization, the app would need provider-specific rendering logic for each format variant. Normalization eliminates this complexity by converting all formats to Claude's canonical underscore convention.

**Sources:** [packages/happy-app/sources/sync/typesRaw.ts:191-226](), [packages/happy-app/sources/sync/typesRaw.spec.ts:418-474]()

---

## Normalization Architecture

### Zod Preprocessing Pipeline

```mermaid
flowchart TB
    Raw["Raw Encrypted Message"]
    Decrypt["Decrypt with sessionKey"]
    Preprocess["preprocessMessageContent()"]
    Validate["RawRecordSchema.safeParse()"]
    Normalized["Normalized Message"]
    Error["Validation Error"]

    Raw --> Decrypt
    Decrypt --> Preprocess
    Preprocess --> Validate
    Validate -->|success| Normalized
    Validate -->|failure| Error

    subgraph "Preprocessing Step"
        Preprocess
        CheckType{"Check content.type"}
        CheckType -->|"tool-call"| Transform1["normalizeToToolUse()"]
        CheckType -->|"tool-call-result"| Transform2["normalizeToToolResult()"]
        CheckType -->|other| PassThrough["Pass through unchanged"]
    end

    subgraph "Field Remapping"
        Transform1 -->|"callId → id"| Remap1["type: 'tool_use'"]
        Transform2 -->|"callId → tool_use_id<br/>output → content"| Remap2["type: 'tool_result'"]
    end
```

The normalization uses Zod's `.preprocess()` hook at the root schema level to avoid "unmergable intersection" issues with transforms inside complex discriminated unions. The preprocessing function runs before validation, transforming hyphenated types to canonical forms while preserving all other fields via object spread.

**Sources:** [packages/happy-app/sources/sync/typesRaw.ts:383-431](), [packages/happy-app/sources/sync/typesRaw.ts:433-458]()

---

## Hyphenated to Canonical Transformation

### Tool Call Normalization

The `normalizeToToolUse` function transforms hyphenated tool-call blocks:

**Input Format (Codex/Gemini):**
```typescript
{
  type: 'tool-call',
  callId: 'call_abc123',
  name: 'Bash',
  input: { command: 'ls -la' },
  // ... unknown fields preserved via .passthrough()
}
```

**Output Format (Canonical):**
```typescript
{
  type: 'tool_use',
  id: 'call_abc123',        // callId → id
  name: 'Bash',
  input: { command: 'ls -la' },
  // ... unknown fields preserved
}
```

The transformation preserves all fields from the input via object spread, ensuring future API compatibility when providers add new fields.

**Sources:** [packages/happy-app/sources/sync/typesRaw.ts:232-240](), [packages/happy-app/sources/sync/typesRaw.spec.ts:24-61]()

---

### Tool Result Normalization

The `normalizeToToolResult` function transforms hyphenated tool-call-result blocks:

**Input Format (Codex/Gemini):**
```typescript
{
  type: 'tool-call-result',
  callId: 'call_abc123',
  output: 'file1.txt\nfile2.txt',
  is_error: false,
  // ... unknown fields preserved
}
```

**Output Format (Canonical):**
```typescript
{
  type: 'tool_result',
  tool_use_id: 'call_abc123',    // callId → tool_use_id
  content: 'file1.txt\nfile2.txt', // output → content
  is_error: false,
  // ... unknown fields preserved
}
```

The function handles both `output` and `content` fields, preferring `output` when present (Codex format) and falling back to `content` (already normalized) or empty string.

**Sources:** [packages/happy-app/sources/sync/typesRaw.ts:245-255](), [packages/happy-app/sources/sync/typesRaw.spec.ts:63-99]()

---

## Field Remapping Rules

### Complete Field Mapping

| Hyphenated Field | Canonical Field | Transformation Logic |
|------------------|-----------------|---------------------|
| `callId` | `id` (tool_use) | Direct copy |
| `callId` | `tool_use_id` (tool_result) | Direct copy |
| `output` | `content` | Copy with fallback to `content` or `''` |
| `is_error` | `is_error` | Copy with fallback to `false` |

### Idempotency Guarantee

Canonical formats pass through unchanged—applying normalization twice produces the same result:

```typescript
normalize(normalize(message)) === normalize(message)
```

This property ensures that:
1. Old CLI messages using canonical format continue working
2. Re-processing cached messages is safe
3. Mixed format messages normalize correctly

**Sources:** [packages/happy-app/sources/sync/typesRaw.spec.ts:142-252]()

---

## Preprocessing Implementation

### The preprocessMessageContent Function

```mermaid
flowchart LR
    Input["Raw Message<br/>(any format)"]
    CheckRole{"role === 'agent'"}
    CheckContentType{"content.type<br/>=== 'output'"}
    CheckMessageContent{"message.content<br/>is array?"}
    MapContent["map(normalizeContent)"]
    SessionCheck{"role === 'session'"}
    SessionTransform["Wrap in canonical<br/>session structure"]
    Output["Preprocessed<br/>Message"]

    Input --> CheckRole
    CheckRole -->|yes| CheckContentType
    CheckRole -->|no| SessionCheck
    CheckContentType -->|yes| CheckMessageContent
    CheckContentType -->|no| Output
    CheckMessageContent -->|yes| MapContent
    CheckMessageContent -->|no| Output
    MapContent --> Output
    SessionCheck -->|yes| SessionTransform
    SessionCheck -->|no| Output
    SessionTransform --> Output
```

The preprocessing function handles:
1. **Assistant messages:** Normalizes content array items
2. **User messages:** Normalizes tool result content arrays
3. **Session messages:** Wraps unwrapped session envelopes in canonical structure
4. **All other messages:** Pass through unchanged

**Sources:** [packages/happy-app/sources/sync/typesRaw.ts:385-431]()

---

## Schema Structure

### Content Type Unions

```mermaid
graph TB
    RawAgentContentInput["rawAgentContentInputSchema<br/>(Accepts all formats)"]
    
    RawAgentContentInput --> Text["rawTextContentSchema<br/>type: 'text'"]
    RawAgentContentInput --> ToolUse["rawToolUseContentSchema<br/>type: 'tool_use'"]
    RawAgentContentInput --> ToolResult["rawToolResultContentSchema<br/>type: 'tool_result'"]
    RawAgentContentInput --> Thinking["rawThinkingContentSchema<br/>type: 'thinking'"]
    RawAgentContentInput --> HyphenCall["rawHyphenatedToolCallSchema<br/>type: 'tool-call'"]
    RawAgentContentInput --> HyphenResult["rawHyphenatedToolResultSchema<br/>type: 'tool-call-result'"]
    
    Text --> PassThrough["All use .passthrough()<br/>for unknown fields"]
    ToolUse --> PassThrough
    ToolResult --> PassThrough
    Thinking --> PassThrough
    HyphenCall --> PassThrough
    HyphenResult --> PassThrough
```

Each content schema uses `.passthrough()` to preserve unknown fields, ensuring forward compatibility when providers add new fields in future API versions.

**Sources:** [packages/happy-app/sources/sync/typesRaw.ts:218-273]()

---

## Session Protocol Normalization

### Converting Session Envelopes

The `normalizeSessionEnvelope` function converts session protocol envelopes into the app's internal `NormalizedMessage` format. This is a separate normalization step from content normalization.

**Key transformations:**

| Session Event Type | Normalized Role | Normalized Content |
|-------------------|-----------------|-------------------|
| `text` (agent) | `'agent'` | `[{ type: 'text', text, uuid, parentUUID }]` |
| `text` (user) | `'user'` | `{ type: 'text', text }` |
| `tool-call-start` | `'agent'` | `[{ type: 'tool-call', id: call, ... }]` |
| `tool-call-end` | `'agent'` | `[{ type: 'tool-result', tool_use_id: call, ... }]` |
| `turn-end` | `'event'` | `{ type: 'ready' }` |
| `service` | `'agent'` | `[{ type: 'text', text, uuid, parentUUID }]` |
| `file` | `'agent'` | `[{ type: 'tool-call', name: 'file', ... }]` |

Session envelopes with `subagent` become sidechain messages (`isSidechain: true`, `parentUUID: subagent`).

**Sources:** [packages/happy-app/sources/sync/typesRaw.ts:533-713](), [packages/happy-app/sources/sync/typesRaw.ts:715-870]()

---

## Unknown Field Preservation

### Robust Future Compatibility

All content schemas use `.passthrough()` to accept and preserve unknown fields:

```typescript
const rawToolUseContentSchema = z.object({
    type: z.literal('tool_use'),
    id: z.string(),
    name: z.string(),
    input: z.any(),
}).passthrough();  // Preserves unknown fields
```

When normalization transforms a message, it uses object spread to preserve all fields:

```typescript
function normalizeToToolUse(input: RawHyphenatedToolCall) {
    return {
        ...input,  // Preserves all fields including unknown ones
        type: 'tool_use' as const,
        id: input.callId,
    };
}
```

This ensures that:
- Future provider API fields are not lost
- Debugging metadata is preserved
- Provider-specific extensions are retained

**Sources:** [packages/happy-app/sources/sync/typesRaw.ts:143-175](), [packages/happy-app/sources/sync/typesRaw.spec.ts:101-139]()

---

## Validation and Error Handling

### Validation Flow

```mermaid
sequenceDiagram
    participant Decrypt as "Decryption Layer"
    participant Parse as "normalizeRawMessage()"
    participant Schema as "RawRecordSchema.safeParse()"
    participant Reducer as "Session Reducer"
    participant Logger as "Console Error"

    Decrypt->>Parse: Raw decrypted message
    Parse->>Schema: Apply preprocessing & validate
    
    alt Validation Success
        Schema->>Parse: { success: true, data: normalized }
        Parse->>Reducer: Return NormalizedMessage
    else Validation Failure
        Schema->>Parse: { success: false, error: ZodError }
        Parse->>Logger: Log validation error with raw message
        Parse->>Reducer: Return null (drop message)
    end
```

When validation fails, the app:
1. Logs the full Zod error and raw message to console
2. Returns `null` to drop the malformed message
3. Continues processing subsequent messages [packages/happy-app/sources/sync/typesRaw.ts:715-724]().

This prevents a single malformed message from breaking the entire session.

**Sources:** [packages/happy-app/sources/sync/typesRaw.ts:715-724]()

---

## Testing Strategy

### Comprehensive Test Coverage

The test suite verifies normalization via black-box testing of the public schema API:

**Test Categories:**

1. **Hyphenated Type Acceptance** [packages/happy-app/sources/sync/typesRaw.spec.ts:23-100]():
   - `tool-call` → `tool_use` transformation with field remapping
   - `tool-call-result` → `tool_result` transformation with field remapping
   - Unknown field preservation during transformation

2. **Canonical Type Idempotency** [packages/happy-app/sources/sync/typesRaw.spec.ts:142-252]():
   - `tool_use` passes through unchanged
   - `tool_result` passes through unchanged
   - Text content passes through unchanged

3. **Unknown Type Rejection** [packages/happy-app/sources/sync/typesRaw.spec.ts:254-287]():
   - Clear error messages for invalid discriminated union values

4. **Mixed Format Handling** [packages/happy-app/sources/sync/typesRaw.spec.ts:289-380]():
   - Arrays with both hyphenated and canonical types
   - Tool results with both format variants

5. **Backwards Compatibility** [packages/happy-app/sources/sync/typesRaw.spec.ts:382-416]():
   - Old CLI messages with canonical types continue working

6. **Provider-Specific Paths** [packages/happy-app/sources/sync/typesRaw.spec.ts:418-474]():
   - Codex messages via `codex` schema path (no transformation)
   - Gemini messages via `acp` schema path

**Sources:** [packages/happy-app/sources/sync/typesRaw.spec.ts:1-800]()

---

## Integration Points

### Message Processing Pipeline

```mermaid
flowchart LR
    Server["Happy Server<br/>(Encrypted Storage)"]
    Decrypt["decrypt()<br/>with sessionKey"]
    Normalize["normalizeRawMessage()<br/>(this page)"]
    Reducer["Session Reducer<br/>UI State Update"]
    UI["React Components"]

    Server -->|"Encrypted message"| Decrypt
    Decrypt -->|"Raw decrypted JSON"| Normalize
    Normalize -->|"NormalizedMessage | null"| Reducer
    Reducer -->|"State change"| UI

    style Normalize fill:#fff4e1
```

Normalization sits between decryption and the session reducer [packages/happy-app/sources/sync/reducer/reducer.ts:100-111](), ensuring all messages reaching the reducer follow a consistent schema regardless of which agent provider produced them.

**Sources:** [packages/happy-app/sources/sync/typesRaw.ts:715-747](), [packages/happy-app/sources/sync/reducer/reducer.ts:100-111]()

---

## Key Implementation Files

| File | Purpose | Lines of Interest |
|------|---------|------------------|
| `packages/happy-app/sources/sync/typesRaw.ts` | Main normalization logic | [191-273]() (schemas), [385-431]() (preprocessing), [715-747]() (normalizeRawMessage) |
| `packages/happy-app/sources/sync/typesRaw.spec.ts` | Comprehensive test suite | [1-800]() (full test coverage) |
| `packages/happy-app/sources/sync/reducer/reducer.ts` | Consumes normalized messages | [1-111]() (Processing engine overview) |

**Sources:** [packages/happy-app/sources/sync/typesRaw.ts:1-463](), [packages/happy-app/sources/sync/typesRaw.spec.ts:1-800](), [packages/happy-app/sources/sync/reducer/reducer.ts:1-111]()

---

# Page: Remote Agent CLI (happy-agent)

# Remote Agent CLI (happy-agent)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/happy-agent.md](docs/plans/happy-agent.md)
- [packages/happy-agent/.release-it.json](packages/happy-agent/.release-it.json)
- [packages/happy-agent/.release-it.notes.js](packages/happy-agent/.release-it.notes.js)
- [packages/happy-agent/README.md](packages/happy-agent/README.md)
- [packages/happy-agent/bin/happy-agent.mjs](packages/happy-agent/bin/happy-agent.mjs)
- [packages/happy-agent/package.json](packages/happy-agent/package.json)
- [packages/happy-agent/src/api.ts](packages/happy-agent/src/api.ts)
- [packages/happy-agent/src/auth.test.ts](packages/happy-agent/src/auth.test.ts)
- [packages/happy-agent/src/auth.ts](packages/happy-agent/src/auth.ts)
- [packages/happy-agent/src/index.test.ts](packages/happy-agent/src/index.test.ts)
- [packages/happy-agent/src/index.ts](packages/happy-agent/src/index.ts)
- [packages/happy-agent/src/output.test.ts](packages/happy-agent/src/output.test.ts)
- [packages/happy-agent/src/output.ts](packages/happy-agent/src/output.ts)
- [packages/happy-agent/src/session.test.ts](packages/happy-agent/src/session.test.ts)
- [packages/happy-agent/src/session.ts](packages/happy-agent/src/session.ts)
- [packages/happy-agent/vitest.config.ts](packages/happy-agent/vitest.config.ts)
- [packages/happy-wire/package.json](packages/happy-wire/package.json)

</details>



This page covers the `packages/happy-agent` package — a standalone CLI binary (`happy-agent`) for remotely controlling Happy Coder agent sessions from any machine or script. It is a **control-only** client: it does not run AI agents locally. For information about running AI agents (Claude, Codex, ACP), see the CLI Tool documentation ([CLI Tool (happy-cli)](#4)). For information about the server-side API these commands call, see the Server documentation ([Server (happy-server)](#8)).

---

## Overview

`happy-agent` is a self-contained CLI with its own authentication, credential storage, and encryption layer. It shares no code with `happy-cli`. Its intended use cases are:

- Scripting and automation (CI pipelines, cron jobs)
- Monitoring sessions from a remote machine
- Creating and sending messages to sessions without starting a local agent subprocess
- Remote machine management (spawning/resuming sessions on remote hosts)

The package is published to npm as `happy-agent` and exposes a single binary, `happy-agent`, via `bin/happy-agent.mjs`.

**Package name:** `happy-agent`  
**Binary entry:** [packages/happy-agent/bin/happy-agent.mjs:1-39]()  
**Main source:** [packages/happy-agent/src/index.ts:1-306]()  
**Credential file:** `~/.happy/agent.key` (separate from `happy-cli`'s `~/.happy/access.key`)

Sources: [packages/happy-agent/package.json:1-13](), [packages/happy-agent/README.md:1-7](), [docs/plans/happy-agent.md:1-16]()

---

## Package Structure

| File | Role |
|------|------|
| `src/index.ts` | CLI entry point, all `commander` command definitions |
| `src/auth.ts` | QR code login flow, logout, status |
| `src/api.ts` | HTTP REST client (`listSessions`, `createSession`, `listMachines`, etc.) |
| `src/session.ts` | Socket.IO client (`SessionClient`) for real-time session control |
| `src/encryption.ts` | All crypto primitives: AES-256-GCM, NaCl secretbox, key derivation |
| `src/credentials.ts` | Read/write/clear `~/.happy/agent.key` |
| `src/config.ts` | Load config from environment variables |
| `src/output.ts` | Human-readable and JSON output formatters |
| `src/machineRpc.ts` | Logic for spawning and resuming sessions on remote machines |

Sources: [packages/happy-agent/src/index.ts:1-15](), [packages/happy-agent/src/api.ts:1-250](), [packages/happy-agent/src/session.ts:1-250](), [packages/happy-agent/src/encryption.ts:1-150]()

---

## Configuration

Two environment variables control runtime behavior:

| Variable | Default | Purpose |
|----------|---------|---------|
| `HAPPY_SERVER_URL` | `https://api.cluster-fluster.com` | API server base URL |
| `HAPPY_HOME_DIR` | `~/.happy` | Directory for credential storage |

The credential path is derived as `${HAPPY_HOME_DIR}/agent.key`.

Sources: [packages/happy-agent/src/config.ts:1-10](), [docs/plans/happy-agent.md:80-81]()

---

## Authentication

`happy-agent` uses the same account-auth flow as the Happy mobile app's "Link New Device" feature. Authentication produces a `token` (JWT for API calls) and a 32-byte `secret` (for deriving encryption keys).

**Credential file format** (`~/.happy/agent.key`):
```json
{
  "token": "jwt-auth-token",
  "secret": "base64-encoded-32-byte-account-secret"
}
```

The `contentKeyPair` (used for decrypting per-session keys) is derived deterministically from `secret` at load time via `deriveContentKeyPair(secret)` in `src/encryption.ts`. It is never stored on disk.

For a detailed walkthrough of the QR code login flow and the polling protocol, see [Authentication Flow](#6.2).

**Auth command map:**

| Command | Function | Behavior |
|---------|----------|----------|
| `happy-agent auth login` | `authLogin` in `src/auth.ts` | Generates ephemeral keypair, displays QR code, polls server |
| `happy-agent auth logout` | `authLogout` in `src/auth.ts` | Deletes `agent.key` |
| `happy-agent auth status` | `authStatus` in `src/auth.ts` | Reads credentials, prints status and public key |

Sources: [packages/happy-agent/src/auth.ts:17-107](), [packages/happy-agent/src/credentials.ts:1-50]()

---

## Command Reference

All session and machine commands accept an ID **prefix** — you can provide the first few characters and the CLI resolves the full ID via `resolveByPrefix()` in `src/index.ts`. Ambiguous prefixes (multiple matches) produce an error.

### Command Summary

```bash
happy-agent auth login
happy-agent auth logout
happy-agent auth status

happy-agent machines     [--active] [--json]
happy-agent list         [--active] [--json]
happy-agent status       <session-id> [--json]
happy-agent create       --tag <tag> [--path <path>] [--json]
happy-agent spawn        --machine <id> --path <path> [--agent <type>] [--json]
happy-agent resume       <session-id> [--json]
happy-agent send         <session-id> <message> [--wait] [--json]
happy-agent history      <session-id> [--limit <n>] [--json]
happy-agent stop         <session-id>
happy-agent wait         <session-id> [--timeout <seconds>]
```

### Command Details

| Command | Key Flags | Behavior |
|---------|-----------|----------|
| `machines` | `--active`, `--json` | Lists all remote machines registered to the account |
| `list` | `--active`, `--json` | Calls `listSessions`; decrypts and displays all sessions |
| `status` | `--json` | Connects `SessionClient`, waits for state update, then disconnects |
| `spawn` | `--machine`, `--path` | Remotely starts a new agent process on a target machine |
| `resume` | — | Restarts an existing session on its original machine via RPC |
| `send` | `--wait`, `--json` | Connects `SessionClient`, calls `sendMessage`; with `--wait`, calls `waitForIdle()` |
| `history` | `--limit <n>`, `--json` | Calls `getSessionMessages`; sorts by `createdAt` ascending |
| `wait` | `--timeout` | Blocks until agent is idle or timeout; exits 0 on idle, 1 on timeout |

Sources: [packages/happy-agent/src/index.ts:119-306](), [packages/happy-agent/README.md:38-149]()

---

## Internal Architecture

The diagram below maps CLI commands to the internal code entities they invoke.

**Diagram: CLI Command → Code Entity Map**

```mermaid
graph TD
    CLI["happy-agent binary\n(bin/happy-agent.mjs)"]
    INDEX["src/index.ts\n(commander program)"]

    CLI --> INDEX

    subgraph "Auth Commands"
        ALOGIN["authLogin()"]
        ALOGOUT["authLogout()"]
        ASTATUS["authStatus()"]
    end

    subgraph "HTTP API (src/api.ts)"
        LSESS["listSessions()"]
        LMACH["listMachines()"]
        CSESS["createSession()"]
        GMSG["getSessionMessages()"]
    end

    subgraph "SessionClient (src/session.ts)"
        SC["SessionClient"]
        SEND["sendMessage()"]
        WAIT["waitForIdle()"]
    end

    subgraph "Machine RPC (src/machineRpc.ts)"
        SPAWN["spawnSessionOnMachine()"]
        RESUME["resumeSessionOnMachine()"]
    end

    INDEX -->|"auth login"| ALOGIN
    INDEX -->|"auth logout"| ALOGOUT
    INDEX -->|"auth status"| ASTATUS

    INDEX -->|"list"| LSESS
    INDEX -->|"machines"| LMACH
    INDEX -->|"create"| CSESS
    INDEX -->|"history"| GMSG

    INDEX -->|"spawn"| SPAWN
    INDEX -->|"resume"| RESUME

    INDEX -->|"status, send, wait"| SC
    SC --> SEND
    SC --> WAIT
```

Sources: [packages/happy-agent/src/index.ts:119-306](), [packages/happy-agent/src/auth.ts:17-107](), [packages/happy-agent/src/api.ts:212-250](), [packages/happy-agent/src/session.ts:89-233]()

---

## HTTP API Client (`src/api.ts`)

The `api.ts` module wraps `axios` REST calls to the server and handles session decryption.

**Key types:**

| Type | Description |
|------|-------------|
| `RawSession` | Wire format from server (base64-encoded ciphertext) |
| `DecryptedSession` | Decrypted session with `metadata`, `agentState`, and `encryption` fields |
| `RawMachine` | Remote machine record from server |
| `DecryptedMachine` | Decrypted machine record with `metadata` and `daemonState` |

**API endpoints used:**

| Function | Method + Path |
|----------|---------------|
| `listSessions` | `GET /v1/sessions` |
| `listMachines` | `GET /v1/machines` |
| `createSession` | `POST /v1/sessions` |
| `getSessionMessages` | `GET /v1/sessions/:id/messages` |

Sources: [packages/happy-agent/src/api.ts:18-92](), [packages/happy-agent/src/api.ts:212-250]()

---

## Session Encryption Key Resolution

Every session has one of two encryption modes, determined by the presence of `dataEncryptionKey` on the server response.

**Diagram: resolveRecordEncryption() Logic**

```mermaid
flowchart TD
    RAW["RawSession / RawMachine"]
    CHECK{"dataEncryptionKey\npresent?"}

    RAW --> CHECK

    CHECK -->|"yes"| STRIP["Strip version byte [0]\nfrom base64-decoded key"]
    STRIP --> DECRYPT["decryptBoxBundle(bundle,\ncontentKeyPair.secretKey)"]
    DECRYPT --> DATAKEY["RecordEncryption\n{ key: sessionKey,\n  variant: 'dataKey' }"]

    CHECK -->|"no"| LEGACY["RecordEncryption\n{ key: creds.secret,\n  variant: 'legacy' }"]

    DATAKEY --> USE["Decrypt fields via\ndecryptWithDataKey"]
    LEGACY --> USE2["Decrypt fields via\ndecryptLegacy"]
```

- **`dataKey` variant**: Used by new sessions. The per-session 32-byte AES key is stored encrypted on the server, wrapped with the user's `contentKeyPair.publicKey`.
- **`legacy` variant**: Used by older sessions. The account `secret` is used directly as the NaCl secretbox key.

Sources: [packages/happy-agent/src/api.ts:96-127](), [docs/plans/happy-agent.md:13]()

---

## SessionClient (`src/session.ts`)

`SessionClient` provides real-time control via Socket.IO. For implementation details, see [Real-time Session Control](#6.5).

**Events emitted by `SessionClient`:**

| Event | Payload | Trigger |
|-------|---------|---------|
| `message` | `DecryptedMessage` | Decrypted `new-message` update |
| `state-change` | `{ metadata, agentState }` | Decrypted `update-session` update |

**Idle Detection:**
The agent is considered **idle** when `controlledByUser !== true` and `requests` is empty. This is monitored via `waitForIdle()`.

Sources: [packages/happy-agent/src/session.ts:22-42](), [packages/happy-agent/src/session.ts:139-187]()

---

## Output Formatting (`src/output.ts`)

All commands support `--json` for machine-readable output. Human-readable output uses markdown-style sections.

| Function | Used by |
|----------|---------|
| `formatSessionTable` | `list` command |
| `formatMachineTable` | `machines` command |
| `formatSessionStatus` | `status` command |
| `formatMessageHistory` | `history` command |

Sources: [packages/happy-agent/src/output.ts:92-200]()

---

## Testing

Tests are run with Vitest.

| Test file | Coverage |
|-----------|---------|
| `src/encryption.test.ts` | Key derivation vectors, AES-GCM round-trips |
| `src/auth.test.ts` | Auth polling flow and credential persistence |
| `src/session.test.ts` | `SessionClient` message handling and idle detection |
| `src/index.test.ts` | CLI argument parsing and help output |

Sources: [packages/happy-agent/src/index.test.ts:28-180](), [packages/happy-agent/src/session.test.ts:151-224]()

---

# Page: Installation & Overview

# Installation & Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/happy-agent.md](docs/plans/happy-agent.md)
- [packages/happy-agent/.release-it.json](packages/happy-agent/.release-it.json)
- [packages/happy-agent/.release-it.notes.js](packages/happy-agent/.release-it.notes.js)
- [packages/happy-agent/README.md](packages/happy-agent/README.md)
- [packages/happy-agent/bin/happy-agent.mjs](packages/happy-agent/bin/happy-agent.mjs)
- [packages/happy-agent/package.json](packages/happy-agent/package.json)
- [packages/happy-agent/src/api.ts](packages/happy-agent/src/api.ts)
- [packages/happy-agent/src/auth.test.ts](packages/happy-agent/src/auth.test.ts)
- [packages/happy-agent/src/auth.ts](packages/happy-agent/src/auth.ts)
- [packages/happy-agent/src/index.test.ts](packages/happy-agent/src/index.test.ts)
- [packages/happy-agent/src/index.ts](packages/happy-agent/src/index.ts)
- [packages/happy-agent/src/output.test.ts](packages/happy-agent/src/output.test.ts)
- [packages/happy-agent/src/output.ts](packages/happy-agent/src/output.ts)
- [packages/happy-agent/src/session.test.ts](packages/happy-agent/src/session.test.ts)
- [packages/happy-agent/src/session.ts](packages/happy-agent/src/session.ts)
- [packages/happy-agent/vitest.config.ts](packages/happy-agent/vitest.config.ts)
- [packages/happy-wire/package.json](packages/happy-wire/package.json)

</details>



This document covers the installation and high-level architecture of **happy-agent** (`@slopus/agent`), a standalone CLI tool for programmatic remote control of Happy Coder agent sessions. It provides commands to authenticate, create sessions, send messages, read history, and monitor agent state without running an agent runtime itself.

For authentication implementation details, see [Authentication Flow](#6.2). For individual command usage, see [Session Control Commands](#6.3). For encryption internals, see [Encryption & Key Management](#6.4).

---

## Purpose and Scope

`happy-agent` is a lightweight client for the Happy server API that enables:

- **Remote session control**: Create, send messages to, stop, and monitor sessions created by `happy-cli` or other clients.
- **Programmatic workflows**: Scriptable session management with `--json` output for automation.
- **Cross-client interop**: Sessions created by `happy-agent` are fully compatible with `happy-app` and `happy-cli`.

Unlike `happy-cli` which wraps AI agents (Claude Code, Codex), `happy-agent` only controls sessions remotely. It does not run agent runtimes or execute tools locally.

**Sources:** [docs/plans/happy-agent.md:3-16](), [packages/happy-agent/README.md:1-6]()

---

## Installation Methods

### Global Installation via npm

```bash
npm install -g @slopus/agent
```

This installs the `happy-agent` binary globally.

**Sources:** [packages/happy-agent/package.json:1-65](), [packages/happy-agent/README.md:7-19]()

---

### Workspace Build (Monorepo Development)

From the monorepo root:

```bash
pnpm workspace happy-agent build
```

The binary is available at `packages/happy-agent/bin/happy-agent.mjs`.

Optionally, link globally for development:

```bash
cd packages/happy-agent && npm link
```

**Sources:** [packages/happy-agent/package.json:34-41](), [packages/happy-agent/README.md:10-19]()

---

### Requirements

| Requirement | Version |
|-------------|---------|
| Node.js | >= 20.0.0 |
| Happy mobile app | Any version (for QR code authentication) |

**Sources:** [packages/happy-agent/README.md:167-170]()

---

## Package Structure

The following diagram maps the high-level system components to their corresponding implementation files and classes.

### Code Entity Mapping: Package Architecture
```mermaid
graph TB
    subgraph "Entry Point"
        BinWrapper["bin/happy-agent.mjs<br/>Binary wrapper"]
        MainEntry["src/index.ts<br/>CLI entrypoint"]
    end
    
    subgraph "Command Layer"
        Commander["commander.Command<br/>Argument parsing"]
        AuthCmd["auth commands<br/>login/logout/status"]
        SessionCmd["session commands<br/>list/status/create"]
        ControlCmd["control commands<br/>send/history/stop/wait"]
    end
    
    subgraph "Core API Layer"
        ApiModule["src/api.ts<br/>listSessions()<br/>createSession()<br/>listMachines()"]
        SessionClient["src/session.ts<br/>SessionClient class<br/>Socket.IO connection"]
        AuthModule["src/auth.ts<br/>authLogin()<br/>authLogout()"]
    end
    
    subgraph "Infrastructure Layer"
        Encryption["src/encryption.ts<br/>encrypt()/decrypt()<br/>deriveContentKeyPair()"]
        Credentials["src/credentials.ts<br/>readCredentials()<br/>writeCredentials()"]
        Config["src/config.ts<br/>loadConfig()"]
        Output["src/output.ts<br/>formatSessionTable()<br/>formatJson()"]
    end
    
    BinWrapper --> MainEntry
    MainEntry --> Commander
    Commander --> AuthCmd
    Commander --> SessionCmd
    Commander --> ControlCmd
    
    AuthCmd --> AuthModule
    SessionCmd --> ApiModule
    ControlCmd --> SessionClient
    ControlCmd --> ApiModule
    
    AuthModule --> Credentials
    ApiModule --> Encryption
    SessionClient --> Encryption
    
    Credentials --> Config
    ApiModule --> Config
    SessionClient --> Config
    
    SessionCmd --> Output
    ControlCmd --> Output
```

**Sources:** [packages/happy-agent/src/index.ts:1-117](), [packages/happy-agent/package.json:11-28](), [packages/happy-agent/bin/happy-agent.mjs:1-39]()

---

## Command Dispatch Flow

This diagram illustrates the data flow from a CLI invocation through the resolution and execution layers.

### Code Entity Mapping: Execution Flow
```mermaid
graph LR
    CLI["happy-agent<br/>CLI invocation"]
    
    subgraph "Command Router"
        ProgramParse["program.parseAsync()<br/>commander"]
        AuthGroup["auth subcommand"]
        SessionGroup["list/status/create"]
        MachineGroup["machines"]
        MessageGroup["send/history"]
    end
    
    subgraph "Resolution Layer"
        ResolveSession["resolveSession()<br/>ID prefix matching"]
        ResolveMachine["resolveMachine()<br/>ID prefix matching"]
        CreateClient["createClient()<br/>SessionClient factory"]
    end
    
    subgraph "API Layer"
        ListAPI["listSessions(config, creds)"]
        ListMachinesAPI["listMachines(config, creds)"]
        CreateAPI["createSession(config, creds, opts)"]
        MessagesAPI["getSessionMessages(config, creds, sessionId)"]
    end
    
    subgraph "Session Control Layer"
        SessionConnect["client.socket.connect()"]
        SessionSend["client.sendMessage(text)"]
        SessionWait["client.waitForIdle(timeoutMs)"]
    end
    
    CLI --> ProgramParse
    ProgramParse --> AuthGroup
    ProgramParse --> SessionGroup
    ProgramParse --> MachineGroup
    ProgramParse --> MessageGroup
    
    SessionGroup --> ResolveSession
    MachineGroup --> ResolveMachine
    MessageGroup --> ResolveSession
    
    SessionGroup --> ListAPI
    MachineGroup --> ListMachinesAPI
    SessionGroup --> CreateAPI
    
    MessageGroup --> CreateClient
    CreateClient --> SessionConnect
    SessionConnect --> SessionSend
    
    MessageGroup --> MessagesAPI
```

**Sources:** [packages/happy-agent/src/index.ts:21-54](), [packages/happy-agent/src/index.ts:119-301](), [packages/happy-agent/src/session.ts:89-190]()

---

## Command Structure

The CLI provides several primary operations organized into command groups:

| Command | Description | JSON Output | Requires Auth |
|---------|-------------|-------------|---------------|
| `auth login` | Authenticate via QR code scan | No | No |
| `auth logout` | Clear stored credentials | No | No |
| `auth status` | Show authentication status | No | No |
| `machines [--active] [--json]` | List all machines | Yes | Yes |
| `list [--active] [--json]` | List all sessions | Yes | Yes |
| `status <session-id> [--json]` | Get live session state | Yes | Yes |
| `create --tag <tag> [--path <path>] [--json]` | Create new session | Yes | Yes |
| `spawn --machine <id> --path <p> [--agent <a>]` | Spawn session on machine | Yes | Yes |
| `send <session-id> <message> [--wait] [--json]` | Send message to session | Yes | Yes |
| `history <session-id> [--limit <n>] [--json]` | Read message history | Yes | Yes |
| `stop <session-id>` | Stop a session | No | Yes |
| `wait <session-id> [--timeout <s>]` | Wait for agent to become idle | No | Yes |

**Sources:** [packages/happy-agent/src/index.ts:125-301](), [packages/happy-agent/README.md:38-150]()

---

## Core Components

### Configuration System

**File:** `packages/happy-agent/src/config.ts`

```typescript
export type Config = {
    serverUrl: string;       // Default: https://api.cluster-fluster.com
    homeDir: string;         // Default: ~/.happy
    credentialPath: string;  // Resolved: ${homeDir}/agent.key
}
```

Environment variables:
- `HAPPY_SERVER_URL` - Override API server URL.
- `HAPPY_HOME_DIR` - Override home directory path.

**Sources:** [packages/happy-agent/src/config.ts:1-20](), [packages/happy-agent/README.md:152-155]()

---

### Credential Management

**File:** `packages/happy-agent/src/credentials.ts`

```typescript
export type Credentials = {
    token: string;
    secret: Uint8Array;
    contentKeyPair: {
        publicKey: Uint8Array;
        secretKey: Uint8Array;
    };
}
```

Credentials are stored at `~/.happy/agent.key` in JSON format. The `contentKeyPair` is derived deterministically from the account secret using `deriveContentKeyPair` at load time.

**Sources:** [packages/happy-agent/src/credentials.ts:1-53](), [docs/plans/happy-agent.md:80-86]()

---

### HTTP API Client

**File:** `packages/happy-agent/src/api.ts`

Key functions:

| Function | Endpoint | Purpose |
|----------|----------|---------|
| `listSessions` | `GET /v1/sessions` | Fetch all sessions for the account. |
| `listMachines` | `GET /v1/machines` | Fetch registered machines. |
| `createSession` | `POST /v1/sessions` | Create a new encrypted session record. |
| `getSessionMessages`| `GET /v1/sessions/:id/messages` | Fetch history with decryption. |

All requests include `Authorization: Bearer <token>` and `X-Happy-Client` headers.

**Sources:** [packages/happy-agent/src/api.ts:203-258](), [docs/plans/happy-agent.md:10-15]()

---

### Session Client (Socket.IO)

**File:** `packages/happy-agent/src/session.ts`

The `SessionClient` class manages real-time interaction via WebSockets:

- **Authentication**: Uses `session-scoped` client type with a JWT token.
- **Updates**: Listens for `update` events, specifically `new-message` and `update-session`.
- **Encryption**: Automatically decrypts incoming messages using the session's `encryptionKey` and `encryptionVariant` (AES-256-GCM or Legacy).

**Sources:** [packages/happy-agent/src/session.ts:89-190](), [docs/plans/happy-agent.md:14-16]()

---

### Encryption Layer

**File:** `packages/happy-agent/src/encryption.ts`

Encryption variants supported:

| Variant | Implementation | Usage |
|---------|----------------|-------|
| `dataKey` | AES-256-GCM | Default for new sessions. |
| `legacy` | TweetNaCl secretbox | Backward compatibility for older sessions. |

The master content keypair is derived via `deriveKey(secret, 'Happy EnCoder', ['content'])`.

**Sources:** [packages/happy-agent/src/api.ts:18-23](), [docs/plans/happy-agent.md:13-13]()

---

### Output Formatters

**File:** `packages/happy-agent/src/output.ts`

The CLI uses markdown-style tables and sections for terminal output:
- `formatSessionTable`: Lists sessions with ID, Name, Path, and Status.
- `formatMachineTable`: Lists machines with Host, Platform, and Status.
- `formatSessionStatus`: Detailed view including Agent state (idle/busy).
- `formatJson`: Sanitized JSON output for programmatic use.

**Sources:** [packages/happy-agent/src/output.ts:92-180]()

---

## Session & Machine Resolution

All commands that accept an ID support **prefix matching** via `resolveByPrefix`. This allows users to provide only the first few characters of a long UUID.

```typescript
function resolveByPrefix<T extends { id: string }>(items: T[], value: string, label: string): T {
    const matches = items.filter(item => item.id.startsWith(value));
    // Throws if 0 matches or > 1 match (ambiguous)
    return matches[0];
}
```

**Sources:** [packages/happy-agent/src/index.ts:21-33](), [packages/happy-agent/README.md:157-161]()

---

## Idle Detection Logic

The `wait` command and `SessionClient.waitForIdle()` determine if an agent is ready for the next command using `checkIdleState`:

1. Check if `lifecycleState` is `archived`.
2. Check `agentState.controlledByUser` (must be `false`).
3. Check `agentState.requests` (must be empty/null).

**Sources:** [packages/happy-agent/src/session.ts:22-42](), [packages/happy-agent/src/session.ts:214-234]()

---

# Page: Authentication Flow

# Authentication Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/happy-agent.md](docs/plans/happy-agent.md)
- [packages/happy-agent/bin/happy-agent.mjs](packages/happy-agent/bin/happy-agent.mjs)
- [packages/happy-agent/src/api.test.ts](packages/happy-agent/src/api.test.ts)
- [packages/happy-agent/src/api.ts](packages/happy-agent/src/api.ts)
- [packages/happy-agent/src/auth.test.ts](packages/happy-agent/src/auth.test.ts)
- [packages/happy-agent/src/auth.ts](packages/happy-agent/src/auth.ts)
- [packages/happy-agent/src/credentials.ts](packages/happy-agent/src/credentials.ts)
- [packages/happy-agent/src/encryption.test.ts](packages/happy-agent/src/encryption.test.ts)
- [packages/happy-agent/src/encryption.ts](packages/happy-agent/src/encryption.ts)
- [packages/happy-agent/src/index.test.ts](packages/happy-agent/src/index.test.ts)
- [packages/happy-agent/src/index.ts](packages/happy-agent/src/index.ts)
- [packages/happy-agent/src/output.test.ts](packages/happy-agent/src/output.test.ts)
- [packages/happy-agent/src/output.ts](packages/happy-agent/src/output.ts)
- [packages/happy-agent/src/session.test.ts](packages/happy-agent/src/session.test.ts)
- [packages/happy-agent/src/session.ts](packages/happy-agent/src/session.ts)
- [packages/happy-agent/vitest.config.ts](packages/happy-agent/vitest.config.ts)

</details>



This page covers the authentication mechanism in the `happy-agent` package: how a new device (running `happy-agent`) registers with the Happy server by scanning a QR code with the Happy mobile app, how credentials are stored and loaded, and the underlying encryption and key derivation logic.

---

## Overview

`happy-agent` uses the same account-linking flow used when pairing a new device in the Happy mobile app. An ephemeral keypair is generated locally, registered with the server, and a QR code is displayed in the terminal. The user scans the QR code with the mobile app, which encrypts the account secret for the ephemeral key and posts it to the server. `happy-agent` polls until the server reports the authorization is complete, then decrypts the account secret and saves it.

The resulting credential file contains a JWT token and the raw 32-byte account secret. A content keypair for encrypting session keys is derived deterministically from the account secret on every load.

**Credential file:** `~/.happy/agent.key` (or `$HAPPY_HOME_DIR/agent.key`)

---

## Auth Commands

All three subcommands are registered under `happy-agent auth` in [packages/happy-agent/src/index.ts:125-144]().

| Subcommand | Function | Purpose |
|---|---|---|
| `auth login` | `authLogin(config)` | Full QR code flow; saves credentials |
| `auth logout` | `authLogout(config)` | Deletes credential file via `clearCredentials` |
| `auth status` | `authStatus(config)` | Reads file; prints status + content public key |

Sources: [packages/happy-agent/src/index.ts:125-144](), [packages/happy-agent/src/auth.ts:17-107]()

---

## Login Flow (`authLogin`)

**Sequence: `happy-agent auth login`**

```mermaid
sequenceDiagram
    participant CLI as "happy-agent (authLogin)"
    participant SRV as "happy-server (/v1/auth/account/request)"
    participant APP as "Happy mobile app"

    CLI->>CLI: "tweetnacl.box.keyPair.fromSecretKey(randomBytes(32))"
    CLI->>SRV: "POST /v1/auth/account/request { publicKey: base64(ephemeralPubKey) }"
    SRV-->>CLI: "{ state: 'requested' }"
    CLI->>CLI: "qrcode.generate('happy:///account?' + base64url(ephemeralPubKey))"
    CLI->>CLI: "print QR code + instructions to terminal"

    loop "Poll every 1s (max 120s)"
        CLI->>SRV: "POST /v1/auth/account/request { publicKey }"
        SRV-->>CLI: "{ state: 'requested' | 'authorized', token?, response? }"
    end

    APP->>SRV: "POST /v1/auth/account/response { publicKey, response: box.encrypt(accountSecret, ephemeralPubKey) }"
    Note over APP,SRV: "User scans QR code with mobile app"

    CLI->>SRV: "POST /v1/auth/account/request (next poll)"
    SRV-->>CLI: "{ state: 'authorized', token: JWT, response: base64(encrypted secret) }"

    CLI->>CLI: "decryptBoxBundle(decodeBase64(response), ephemeralSecretKey) => accountSecret (32 bytes)"
    CLI->>CLI: "writeCredentials(config, token, accountSecret)"
    CLI->>CLI: "print '- Status: Authenticated'"
```

Sources: [packages/happy-agent/src/auth.ts:17-88](), [docs/plans/happy-agent.md:11-13]()

### Step-by-step breakdown

**1. Ephemeral keypair generation**

[packages/happy-agent/src/auth.ts:18-20]()

A random 32-byte seed is passed to `tweetnacl.box.keyPair.fromSecretKey()`. This keypair is ephemeral — it exists only for the duration of the login flow to receive the encrypted account secret.

**2. Registration request**

[packages/happy-agent/src/auth.ts:22-29]()

`POST /v1/auth/account/request` with `{ publicKey: base64(keypair.publicKey) }`. This tells the server to create a pending auth request identified by this public key.

**3. QR code display**

[packages/happy-agent/src/auth.ts:37-48]()

The QR code encodes `happy:///account?<base64url(ephemeralPubKey)>`. `qrcode-terminal` renders it inline in the terminal. The user is instructed to go to **Settings → Account → Link New Device** in the mobile app.

**4. Polling loop**

[packages/happy-agent/src/auth.ts:50-70]()

`POST /v1/auth/account/request` is called every `POLL_INTERVAL_MS` (1000ms) until either:
- `state === 'authorized'` with a `token` and `response` field, or
- `AUTH_TIMEOUT_MS` (120,000ms = 2 minutes) elapses.

**5. Secret decryption**

[packages/happy-agent/src/auth.ts:70-76]()

The `response` field is a base64-encoded NaCl box bundle. `decryptBoxBundle(encryptedResponse, keypair.secretKey)` decrypts it using the ephemeral secret key, yielding the 32-byte account secret.

**6. Credential write**

[packages/happy-agent/src/auth.ts:79]()

`writeCredentials(config, token, secret)` serializes and writes the credential file to disk.

---

## Credential Storage

**File:** `${config.homeDir}/agent.key` — defaults to `~/.happy/agent.key`, overridden by `$HAPPY_HOME_DIR`.

**Separation from `happy-cli`:** `happy-cli` uses `~/.happy/access.key`. `happy-agent` uses its own `agent.key` to ensure it acts as a separate "device" in the Happy ecosystem.

### On-disk format

```json
{
  "token": "<JWT string>",
  "secret": "<base64-encoded 32-byte account secret>"
}
```

Sources: [docs/plans/happy-agent.md:11-13](), [packages/happy-agent/src/credentials.ts:32-36]()

### Loading credentials: `readCredentials`

**Diagram: Credential load → content keypair derivation**

```mermaid
flowchart TD
    FILE["agent.key\n(JSON on disk)"] --> READ["readCredentials(config)"]
    READ --> PARSE["JSON.parse\n{ token, secret }"]
    PARSE --> DECODE["decodeBase64(secret)\n=> Uint8Array (32 bytes)"]
    DECODE --> DERIVE["deriveContentKeyPair(secret)"]
    DERIVE --> DKEY["deriveKey(secret, 'Happy EnCoder', ['content'])\n=> seed (32 bytes)"]
    DKEY --> SHA["SHA-512(seed)[0:32]\n=> boxSecretKey"]
    SHA --> KP["tweetnacl.box.keyPair.fromSecretKey(boxSecretKey)\n=> { publicKey, secretKey }"]
    KP --> CREDS["Credentials\n{ token, secret, contentKeyPair }"]
```

Sources: [packages/happy-agent/src/credentials.ts:15-30](), [docs/plans/happy-agent.md:53-57]()

The `Credentials` type is:

```ts
type Credentials = {
    token: string;
    secret: Uint8Array;
    contentKeyPair: {
        publicKey: Uint8Array;
        secretKey: Uint8Array;
    };
};
```

`contentKeyPair` is used in `api.ts` when resolving per-session encryption keys (`resolveSessionEncryption`). The `publicKey` is used to encrypt new per-session AES keys; the `secretKey` decrypts them for existing sessions.

| Field | Source | Use |
|---|---|---|
| `token` | JWT from server | `Authorization: Bearer` header on all API calls |
| `secret` | 32-byte account secret | Legacy session encryption key fallback |
| `contentKeyPair.publicKey` | Derived from `secret` | Encrypts per-session AES keys on `createSession` |
| `contentKeyPair.secretKey` | Derived from `secret` | Decrypts per-session AES keys on `resolveSessionEncryption` |

Sources: [packages/happy-agent/src/api.ts:96-113](), [packages/happy-agent/src/credentials.ts:10-14]()

---

## Key Derivation Reference

The content keypair is derived using an HMAC-SHA-512 based tree, matching the derivation used in the mobile app to ensure cross-device compatibility.

**Diagram: Key derivation from account secret → content keypair**

```mermaid
flowchart LR
    SECRET["secret\n(Uint8Array, 32 bytes)"] --> ROOT["deriveSecretKeyTreeRoot(secret, 'Happy EnCoder')\nHMAC-SHA512(key='Happy EnCoder Master Seed', data=secret)\n=> { key[0:32], chainCode[32:64] }"]
    ROOT --> CHILD["deriveSecretKeyTreeChild(chainCode, 'content')\nHMAC-SHA512(key=chainCode, data=[0x00, ...UTF8('content')])\n=> { key[0:32], chainCode[32:64] }"]
    CHILD --> SEED["seed = key (32 bytes)"]
    SEED --> HASH["SHA-512(seed)[0:32]\n=> boxSecretKey"]
    HASH --> KEYPAIR["tweetnacl.box.keyPair.fromSecretKey(boxSecretKey)\n=> { publicKey, secretKey }"]
```

Sources: [docs/plans/happy-agent.md:53-57](), [packages/happy-agent/src/encryption.test.ts:105-154]()

The derivation is deterministic: the same account secret always produces the same content keypair.

---

## Error Handling Summary

| Situation | Error message |
|---|---|
| Network error during initial POST | `Failed to initiate auth: <axios message>` |
| Network error during polling | `Auth polling failed: <axios message>` |
| Response decryption fails (wrong key) | `Failed to decrypt auth response` |
| 2-minute timeout with no authorization | `Authentication timed out. Please try again.` |
| Credential file missing on any session command | `Run happy-agent auth login first` |
| API returns 401 Unauthorized | `Authentication expired. Run happy-agent auth login to re-authenticate.` |

Sources: [packages/happy-agent/src/auth.ts:24-87](), [packages/happy-agent/src/credentials.ts:46-52](), [packages/happy-agent/src/api.ts:179-184]()

---

# Page: Session Control Commands

# Session Control Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/happy-agent.md](docs/plans/happy-agent.md)
- [packages/happy-agent/bin/happy-agent.mjs](packages/happy-agent/bin/happy-agent.mjs)
- [packages/happy-agent/src/api.ts](packages/happy-agent/src/api.ts)
- [packages/happy-agent/src/auth.test.ts](packages/happy-agent/src/auth.test.ts)
- [packages/happy-agent/src/auth.ts](packages/happy-agent/src/auth.ts)
- [packages/happy-agent/src/happy-agent.integration.test.ts](packages/happy-agent/src/happy-agent.integration.test.ts)
- [packages/happy-agent/src/index.test.ts](packages/happy-agent/src/index.test.ts)
- [packages/happy-agent/src/index.ts](packages/happy-agent/src/index.ts)
- [packages/happy-agent/src/machineRpc.ts](packages/happy-agent/src/machineRpc.ts)
- [packages/happy-agent/src/output.test.ts](packages/happy-agent/src/output.test.ts)
- [packages/happy-agent/src/output.ts](packages/happy-agent/src/output.ts)
- [packages/happy-agent/src/session.test.ts](packages/happy-agent/src/session.test.ts)
- [packages/happy-agent/src/session.ts](packages/happy-agent/src/session.ts)
- [packages/happy-agent/vitest.config.ts](packages/happy-agent/vitest.config.ts)

</details>



This document covers the session control commands provided by the `happy-agent` CLI tool for remote management of Happy Coder sessions. These commands enable creating sessions, sending messages, monitoring state, reading history, and controlling session lifecycle without running an AI agent locally.

For authentication setup required before using these commands, see [Authentication Flow](#6.2). For encryption and key management details, see [Encryption & Key Management](#6.4). For real-time session monitoring implementation, see [Real-time Session Control](#6.5).

---

## Command Architecture

The `happy-agent` CLI exposes session control commands implemented in [packages/happy-agent/src/index.ts](). Each command follows a consistent pattern: load configuration, require credentials, perform the operation, and format output based on the `--json` flag.

### Natural Language to Code Entity Space

The following diagram maps user-facing CLI commands to their underlying implementation functions and classes.

```mermaid
graph TB
    CLI["happy-agent CLI<br/>(index.ts)"]
    
    subgraph "Core Commands"
        List["list<br/>listSessions()"]
        Status["status<br/>resolveSession() + SessionClient"]
        Create["create<br/>createSession()"]
        Send["send<br/>resolveSession() + SessionClient"]
        History["history<br/>resolveSession() + getSessionMessages()"]
        Stop["stop<br/>resolveSession() + SessionClient"]
        Wait["wait<br/>resolveSession() + SessionClient"]
        Spawn["spawn<br/>spawnSessionOnMachine()"]
        Resume["resume<br/>resumeSessionOnMachine()"]
    end
    
    subgraph "Helper Functions"
        ResolveSession["resolveSession()<br/>(index.ts:35-38)"]
        CreateClient["createClient()<br/>(index.ts:45-54)"]
    end
    
    subgraph "Logic Layers"
        API["api.ts"]
        RPC["machineRpc.ts"]
        SessionClientClass["SessionClient<br/>(session.ts)"]
    end
    
    subgraph "Output"
        FormatOutput["output.ts<br/>formatSessionTable()<br/>formatSessionStatus()<br/>formatMessageHistory()<br/>formatJson()"]
    end
    
    CLI --> List
    CLI --> Status
    CLI --> Create
    CLI --> Send
    CLI --> History
    CLI --> Stop
    CLI --> Wait
    CLI --> Spawn
    CLI --> Resume
    
    List --> API
    Status --> ResolveSession
    Create --> API
    Send --> ResolveSession
    History --> ResolveSession
    Stop --> ResolveSession
    Wait --> ResolveSession
    Spawn --> RPC
    Resume --> RPC
    
    Status --> CreateClient
    Send --> CreateClient
    Stop --> CreateClient
    Wait --> CreateClient
    
    ResolveSession --> API
    CreateClient --> SessionClientClass
    
    List --> FormatOutput
    Status --> FormatOutput
    Create --> FormatOutput
    History --> FormatOutput
```
**Sources:** [packages/happy-agent/src/index.ts:1-300](), [packages/happy-agent/src/api.ts:212-250](), [packages/happy-agent/src/machineRpc.ts:59-206]()

---

## Command: list

Lists all sessions or only active sessions. Supports filtering and JSON output.

### Syntax
```bash
happy-agent list [--active] [--json]
```

### Flags
| Flag | Type | Description |
|------|------|-------------|
| `--active` | boolean | Show only active sessions |
| `--json` | boolean | Output raw JSON instead of formatted table |

### Implementation
The `list` command calls either `listSessions()` or `listActiveSessions()` from [packages/happy-agent/src/api.ts](), then formats the output using `formatSessionTable()` or `formatJson()` from [packages/happy-agent/src/output.ts]().

```mermaid
sequenceDiagram
    participant User
    participant CLI as "list command"
    participant API as "listSessions() / listActiveSessions()"
    participant Server as "Happy Server"
    participant Format as "formatSessionTable() / formatJson()"
    
    User->>CLI: "happy-agent list --active"
    CLI->>API: "listActiveSessions(config, creds)"
    API->>Server: "GET /v1/sessions/active"
    Server-->>API: "{sessions: RawSession[]}"
    API->>API: "resolveSessionEncryption()<br/>decryptField()"
    API-->>CLI: "DecryptedSession[]"
    CLI->>Format: "formatSessionTable(sessions)"
    Format-->>CLI: "Markdown table string"
    CLI-->>User: "Display formatted output"
```

**Sources:** [packages/happy-agent/src/index.ts:164-180](), [packages/happy-agent/src/api.ts:212-227](), [packages/happy-agent/src/output.ts:92-114]()

---

## Command: status

Retrieves and displays live session state including metadata, agent status, and pending requests.

### Syntax
```bash
happy-agent status <session-id> [--json]
```

### Implementation
The `status` command resolves the session ID to a full session object, creates a `SessionClient`, connects via Socket.IO to receive live state updates, then displays the result.

```mermaid
graph LR
    Input["session-id prefix"]
    Resolve["resolveSession()<br/>(index.ts:35-38)"]
    Client["createClient()<br/>(index.ts:45-54)"]
    Connect["SessionClient<br/>socket.connect()"]
    Wait["Wait for state-change<br/>or 3s timeout"]
    Format["formatSessionStatus()"]
    Output["Display status"]
    
    Input --> Resolve
    Resolve --> Client
    Client --> Connect
    Connect --> Wait
    Wait --> Format
    Format --> Output
```

The command attempts to receive a `state-change` event within 3 seconds to get the most recent live data. If no update is received, it displays cached data from the initial session fetch.

**Sources:** [packages/happy-agent/src/index.ts:182-233](), [packages/happy-agent/src/session.ts:139-187](), [packages/happy-agent/src/output.ts:145-180]()

---

## Command: create

Creates a new session with the specified tag and metadata.

### Syntax
```bash
happy-agent create --tag <tag> [--path <path>] [--json]
```

### Implementation
The `create` command constructs a metadata object and calls `createSession()` from [packages/happy-agent/src/api.ts](). The API function generates a random 32-byte AES key for the session, encrypts it with the content public key, encrypts the metadata, and POSTs both to the server.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "create command"
    participant API as "createSession()"
    participant Crypto as "encryption.ts"
    participant Server as "Happy Server"
    
    User->>CLI: "happy-agent create --tag my-project"
    CLI->>CLI: "Construct metadata<br/>{tag, path, host}"
    CLI->>API: "createSession(config, creds, opts)"
    API->>Crypto: "getRandomBytes(32)"
    Crypto-->>API: "sessionKey"
    API->>Crypto: "libsodiumEncryptForPublicKey(<br/>sessionKey, contentKeyPair.publicKey)"
    Crypto-->>API: "encryptedKey"
    API->>Crypto: "encryptWithDataKey(metadata, sessionKey)"
    Crypto-->>API: "encryptedMetadata"
    API->>Server: "POST /v1/sessions"
    Server-->>API: "{session: RawSession}"
    API->>API: "decryptSession(raw, creds)"
    API-->>CLI: "DecryptedSession"
    CLI-->>User: "Session ID: abc123..."
```

**Sources:** [packages/happy-agent/src/index.ts:281-308](), [packages/happy-agent/src/api.ts:260-305]()

---

## Command: send

Sends a message to a session, optionally waiting for the agent to become idle before disconnecting.

### Syntax
```bash
happy-agent send <session-id> <message> [--wait] [--json]
```

### Implementation
The `send` command resolves the session, creates a `SessionClient`, sends the encrypted message via Socket.IO, and optionally waits for the agent to become idle using `waitForIdle()`.

```mermaid
graph TB
    Start["send command"]
    Resolve["resolveSession()"]
    CreateClient["createClient()"]
    Connect["socket.connect()"]
    SendMsg["sendMessage(text)"]
    WaitCheck{--wait flag?}
    WaitIdle["waitForIdle()"]
    Delay["500ms delay"]
    Close["client.close()"]
    
    Start --> Resolve
    Resolve --> CreateClient
    CreateClient --> Connect
    Connect --> SendMsg
    SendMsg --> WaitCheck
    WaitCheck -->|Yes| WaitIdle
    WaitCheck -->|No| Delay
    WaitIdle --> Close
    Delay --> Close
```

The message is encrypted client-side using the session's encryption key before transmission. `SessionClient.sendMessage()` constructs a message object with `role: 'user'`, wraps the text in a `content` object, adds metadata including `sentFrom: 'happy-agent'`, and emits via Socket.IO.

**Sources:** [packages/happy-agent/src/index.ts:310-348](), [packages/happy-agent/src/session.ts:192-212]()

---

## Command: history

Retrieves and displays the message history for a session in chronological order.

### Syntax
```bash
happy-agent history <session-id> [--limit <n>] [--json]
```

### Implementation
The `history` command resolves the session, fetches messages via `getSessionMessages()`, sorts them chronologically by `createdAt`, applies the limit if specified, and formats the output.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "history command"
    participant API as "getSessionMessages()"
    participant Server as "Happy Server"
    participant Format as "formatMessageHistory()"
    
    User->>CLI: "happy-agent history abc123"
    CLI->>CLI: "resolveSession(config, creds, 'abc123')"
    CLI->>API: "getSessionMessages(config, creds, sessionId, encryption)"
    API->>Server: "GET /v1/sessions/{id}/messages"
    Server-->>API: "{messages: RawMessage[]}"
    API->>API: "Decrypt each message.content"
    API-->>CLI: "DecryptedMessage[]"
    CLI->>CLI: "Sort by createdAt ascending"
    CLI->>Format: "formatMessageHistory(messages)"
    Format-->>CLI: "Markdown formatted history"
    CLI-->>User: "Display message history"
```

Each message is decrypted using the session's encryption key and variant (either `dataKey` or `legacy`). The `decryptField()` helper in [packages/happy-agent/src/api.ts:131-141]() handles dispatching to the correct decryption function.

**Sources:** [packages/happy-agent/src/index.ts:350-381](), [packages/happy-agent/src/api.ts:326-353](), [packages/happy-agent/src/output.ts:190-216]()

---

## Command: stop

Sends a stop signal to terminate a session.

### Syntax
```bash
happy-agent stop <session-id>
```

### Implementation
The `stop` command resolves the session, creates a `SessionClient`, connects, and sends a `session-end` event via Socket.IO.

```typescript
// From packages/happy-agent/src/session.ts:251-256
sendStop(): void {
    this.socket.emit('session-end', {
        sid: this.sessionId,
        time: Date.now(),
    });
}
```

**Sources:** [packages/happy-agent/src/index.ts:383-408](), [packages/happy-agent/src/session.ts:251-256]()

---

## Command: wait

Waits for a session's agent to become idle, with a configurable timeout.

### Syntax
```bash
happy-agent wait <session-id> [--timeout <seconds>]
```

### Idle Detection Criteria
An agent is considered idle when:
1. `metadata.lifecycleState` is not `'archived'`.
2. `agentState.controlledByUser` is not `true`.
3. `agentState.requests` is empty or undefined (no pending tool calls).

**Sources:** [packages/happy-agent/src/index.ts:410-441](), [packages/happy-agent/src/session.ts:22-42](), [packages/happy-agent/src/session.ts:214-249]()

---

## Output Formatting and JSON Mode

All commands support dual output modes: human-readable markdown and machine-readable JSON.

### Formatter Functions
| Function | Input | Human Output | JSON Output |
|----------|-------|--------------|-------------|
| `formatSessionTable()` | `DecryptedSession[]` | Markdown sections with ID, name, path, status, last active | Raw session array |
| `formatSessionStatus()` | `DecryptedSession` | Markdown bullet list with metadata, agent state, pending requests | Raw session object |
| `formatMessageHistory()` | `DecryptedMessage[]` | Markdown sections with time, role, text in code blocks | Raw message array |
| `formatJson()` | `unknown` | N/A | Pretty-printed JSON |

### JSON Sanitization
The `formatJson()` function strips sensitive fields and serializes `Uint8Array` values:

```typescript
// From packages/happy-agent/src/output.ts:220-230
export function formatJson(data: unknown): string {
    return JSON.stringify(data, (key, value) => {
        if (key === 'encryption' || key === 'dataEncryptionKey') return undefined;
        if (value instanceof Uint8Array) {
            return Buffer.from(value).toString('base64');
        }
        return value;
    }, 2);
}
```

**Sources:** [packages/happy-agent/src/output.ts:220-230]()

---

# Page: Encryption & Key Management

# Encryption & Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/happy-agent.md](docs/plans/happy-agent.md)
- [packages/happy-agent/bin/happy-agent.mjs](packages/happy-agent/bin/happy-agent.mjs)
- [packages/happy-agent/src/api.test.ts](packages/happy-agent/src/api.test.ts)
- [packages/happy-agent/src/api.ts](packages/happy-agent/src/api.ts)
- [packages/happy-agent/src/auth.test.ts](packages/happy-agent/src/auth.test.ts)
- [packages/happy-agent/src/auth.ts](packages/happy-agent/src/auth.ts)
- [packages/happy-agent/src/credentials.ts](packages/happy-agent/src/credentials.ts)
- [packages/happy-agent/src/encryption.test.ts](packages/happy-agent/src/encryption.test.ts)
- [packages/happy-agent/src/encryption.ts](packages/happy-agent/src/encryption.ts)
- [packages/happy-agent/src/index.test.ts](packages/happy-agent/src/index.test.ts)
- [packages/happy-agent/src/index.ts](packages/happy-agent/src/index.ts)
- [packages/happy-agent/src/output.test.ts](packages/happy-agent/src/output.test.ts)
- [packages/happy-agent/src/output.ts](packages/happy-agent/src/output.ts)
- [packages/happy-agent/src/session.test.ts](packages/happy-agent/src/session.test.ts)
- [packages/happy-agent/src/session.ts](packages/happy-agent/src/session.ts)
- [packages/happy-agent/vitest.config.ts](packages/happy-agent/vitest.config.ts)

</details>



This document describes the encryption primitives and key management system used by `happy-agent` to secure session data and authenticate with the Happy server. It covers the key derivation hierarchy, encryption variants, session key management, and credential storage.

For the broader zero-knowledge architecture and how encryption fits into the overall system, see [Encryption & Zero-Knowledge Architecture](#3.3). For the authentication flow using QR codes, see [Authentication Flow](#6.2).

---

## Key Hierarchy

The encryption system uses a hierarchical key derivation scheme where all cryptographic keys are derived from a single 32-byte account secret. This secret is obtained during QR code authentication and stored in `~/.happy/agent.key`.

Title: Key Derivation Hierarchy
```mermaid
graph TB
    AccountSecret["Account Secret<br/>(32 bytes)<br/>From QR auth"]
    
    AccountSecret -->|"deriveKey(secret, 'Happy EnCoder', ['content'])"| ContentSeed["Content Seed<br/>(32 bytes)"]
    
    ContentSeed -->|"SHA-512(seed)[0:32]"| BoxSecretKey["Box Secret Key<br/>(32 bytes)"]
    
    BoxSecretKey -->|"tweetnacl.box.keyPair.fromSecretKey()"| ContentKeyPair["Content Key Pair<br/>publicKey: 32 bytes<br/>secretKey: 32 bytes"]
    
    AccountSecret -->|"For legacy sessions"| LegacyEncryption["Direct encryption<br/>with secret"]
    
    ContentKeyPair -->|"Encrypts per-session keys"| SessionKeys["Per-Session AES Keys<br/>(32 bytes each)"]
    
    SessionKeys -->|"AES-256-GCM"| SessionData["Session Metadata<br/>Agent State<br/>Messages"]
```

**Sources:** [packages/happy-agent/src/encryption.ts:74-81](), [docs/plans/happy-agent.md:13-13](), [packages/happy-agent/src/credentials.ts:25-38]()

---

## HMAC-SHA512 Key Derivation Tree

The `deriveKey` function implements a deterministic key derivation tree using HMAC-SHA512. This allows multiple keys to be derived from a single master secret while maintaining cryptographic independence.

Title: HMAC-SHA512 Tree Derivation
```mermaid
graph TB
    Master["Master Secret<br/>(seed)"]
    
    Master -->|"deriveSecretKeyTreeRoot(seed, usage)"| Root["Root State<br/>key: 32 bytes<br/>chainCode: 32 bytes"]
    
    Root -->|"deriveSecretKeyTreeChild(chainCode, 'child1')"| Child1["Child1 State<br/>key: 32 bytes<br/>chainCode: 32 bytes"]
    
    Child1 -->|"deriveSecretKeyTreeChild(chainCode, 'child2')"| Child2["Child2 State<br/>key: 32 bytes<br/>chainCode: 32 bytes"]
    
    Child2 --> FinalKey["Final Derived Key<br/>(32 bytes)"]
    
    subgraph "Root Derivation"
        Usage["usage + ' Master Seed'"]
        Usage -->|"HMAC-SHA512(key=usage, data=seed)"| HMAC1["64-byte output"]
        HMAC1 --> RootKey["key = [0:32]"]
        HMAC1 --> RootChain["chainCode = [32:64]"]
    end
    
    subgraph "Child Derivation"
        Index["[0x00] + UTF-8(index)"]
        Index -->|"HMAC-SHA512(key=chainCode, data=index)"| HMAC2["64-byte output"]
        HMAC2 --> ChildKey["key = [0:32]"]
        HMAC2 --> ChildChain["chainCode = [32:64]"]
    end
```

**Implementation Details:**

| Function | Purpose | Inputs | Outputs |
|----------|---------|--------|---------|
| `hmac_sha512(key, data)` | HMAC-SHA512 primitive | key: Uint8Array, data: Uint8Array | 64-byte Uint8Array |
| `deriveSecretKeyTreeRoot(seed, usage)` | Derive root of key tree | seed: Uint8Array, usage: string | `{ key: Uint8Array, chainCode: Uint8Array }` |
| `deriveSecretKeyTreeChild(chainCode, index)` | Derive child key | chainCode: Uint8Array, index: string | `{ key: Uint8Array, chainCode: Uint8Array }` |
| `deriveKey(master, usage, path)` | Derive key at path | master: Uint8Array, usage: string, path: string[] | Uint8Array (32 bytes) |

**Test Vector:**
- Seed: `UTF-8('test seed')`
- Usage: `'test usage'`
- Path: `['child1', 'child2']`
- Expected Root Key: `E6E55652456F9FE47D6FF46CA3614E85B499F77E7B340FBBB1553307CEDC1E74` [packages/happy-agent/src/encryption.test.ts:113-117]()
- Expected Final Key: `1011C097D2105D27362B987A631496BBF68B836124D1D072E9D1613C6028CF75` [packages/happy-agent/src/encryption.test.ts:119-123]()

**Sources:** [packages/happy-agent/src/encryption.ts:34-72](), [docs/plans/happy-agent.md:53-57](), [packages/happy-agent/src/encryption.test.ts:105-138]()

---

## Content Keypair Derivation

The content keypair is a NaCl box keypair used to encrypt per-session AES keys. It is deterministically derived from the account secret, allowing the same keypair to be reconstructed on any device with access to the account secret.

Title: Content Keypair Construction
```mermaid
sequenceDiagram
    participant Secret as "Account Secret<br/>(32 bytes)"
    participant DeriveKey as "deriveKey()"
    participant Hash as "SHA-512"
    participant NaCl as "tweetnacl.box"
    participant KeyPair as "Content KeyPair"
    
    Secret->>DeriveKey: deriveKey(secret, 'Happy EnCoder', ['content'])
    DeriveKey->>DeriveKey: Root: HMAC-SHA512(key='Happy EnCoder Master Seed', data=secret)
    DeriveKey->>DeriveKey: Child: HMAC-SHA512(key=rootChainCode, data=[0x00]+'content')
    DeriveKey-->>Hash: seed (32 bytes)
    Hash->>Hash: SHA-512(seed)
    Hash-->>NaCl: boxSecretKey = hash[0:32]
    NaCl->>NaCl: keyPair.fromSecretKey(boxSecretKey)
    NaCl-->>KeyPair: { publicKey: 32 bytes, secretKey: 32 bytes }
```

**Code Flow:**

The content keypair is derived using the `deriveContentKeyPair` function: [packages/happy-agent/src/encryption.ts:74-81]().

The content keypair is cached in the `Credentials` object after being derived during credential loading in `readCredentials`: [packages/happy-agent/src/credentials.ts:25-38]().

**Sources:** [packages/happy-agent/src/encryption.ts:74-81](), [packages/happy-agent/src/credentials.ts:25-38](), [docs/plans/happy-agent.md:57-57]()

---

## Encryption Variants

The system supports two encryption schemes: **dataKey** (AES-256-GCM) for new sessions and **legacy** (TweetNaCl secretbox) for existing sessions created by older clients.

Title: Encryption Schemes
```mermaid
graph LR
    subgraph "dataKey Variant (New Sessions)"
        DataKey["AES-256-GCM Key<br/>(32 bytes)"]
        DataKey -->|"encryptWithDataKey(data, key)"| DataBundle["Bundle Format:<br/>[1-byte version=0]<br/>[12-byte nonce]<br/>[ciphertext]<br/>[16-byte auth tag]"]
    end
    
    subgraph "legacy Variant (Old Sessions)"
        LegacyKey["Account Secret<br/>(32 bytes)"]
        LegacyKey -->|"encryptLegacy(data, secret)"| LegacyBundle["Bundle Format:<br/>[24-byte nonce]<br/>[ciphertext + MAC]"]
    end
    
    DataBundle -->|"decryptWithDataKey(bundle, key)"| Plaintext1["Decrypted Data"]
    LegacyBundle -->|"decryptLegacy(bundle, secret)"| Plaintext2["Decrypted Data"]
```

### AES-256-GCM (dataKey Variant)

| Property | Value |
|----------|-------|
| Algorithm | AES-256-GCM |
| Key Size | 32 bytes |
| Nonce Size | 12 bytes (randomly generated per encryption) |
| Auth Tag Size | 16 bytes |
| Bundle Format | `[version(1)] + [nonce(12)] + [ciphertext] + [authTag(16)]` |
| Version Byte | `0x00` |

**Functions:**
- `encryptWithDataKey(data: unknown, dataKey: Uint8Array): Uint8Array` [packages/happy-agent/src/encryption.ts:84-102]()
- `decryptWithDataKey(bundle: Uint8Array, dataKey: Uint8Array): unknown | null` [packages/happy-agent/src/encryption.ts:104-126]()

### TweetNaCl Secretbox (legacy Variant)

| Property | Value |
|----------|-------|
| Algorithm | TweetNaCl secretbox (XSalsa20-Poly1305) |
| Key Size | 32 bytes |
| Nonce Size | 24 bytes (randomly generated per encryption) |
| Bundle Format | `[nonce(24)] + [ciphertext + MAC]` |
| Use Case | Backward compatibility with sessions created by `happy-cli` |

**Functions:**
- `encryptLegacy(data: unknown, secret: Uint8Array): Uint8Array` [packages/happy-agent/src/encryption.ts:129-136]()
- `decryptLegacy(data: Uint8Array, secret: Uint8Array): unknown | null` [packages/happy-agent/src/encryption.ts:138-143]()

### Dispatcher Functions

The `encrypt` and `decrypt` functions dispatch to the appropriate variant based on the `EncryptionVariant` parameter: [packages/happy-agent/src/encryption.ts:145-159]().

**Sources:** [packages/happy-agent/src/encryption.ts:84-159](), [docs/plans/happy-agent.md:58-64](), [packages/happy-agent/src/api.ts:18-23]()

---

## Session Key Management

For each new session created by `happy-agent`, a random 32-byte AES-256-GCM key is generated and encrypted with the content keypair's public key using NaCl box encryption. The encrypted key is stored on the server as `dataEncryptionKey`.

Title: Session Key Lifecycle
```mermaid
sequenceDiagram
    participant Agent as "happy-agent"
    participant Crypto as "Encryption Layer"
    participant Server as "Happy Server"
    
    Note over Agent: createSession()
    Agent->>Crypto: Generate random 32-byte sessionKey
    Agent->>Crypto: libsodiumEncryptForPublicKey(sessionKey, contentKeyPair.publicKey)
    
    Note over Crypto: NaCl Box Encryption
    Crypto->>Crypto: Generate ephemeral keypair
    Crypto->>Crypto: box(sessionKey, nonce, publicKey, ephemeralSecretKey)
    Crypto-->>Agent: encryptedBundle = [ephemPubKey(32)] + [nonce(24)] + [ciphertext]
    
    Agent->>Agent: Prepend version byte [0x00]
    Agent->>Agent: Base64 encode
    Agent->>Crypto: encryptWithDataKey(metadata, sessionKey)
    
    Agent->>Server: POST /v1/sessions<br/>{ tag, metadata, dataEncryptionKey }
    Server-->>Agent: { session: RawSession }
```

### Creating a Session with Encrypted Key

New sessions are created via the `createSession` function: [packages/happy-agent/src/api.ts:250-288](). This function generates a random key, encrypts it for the account's public key, and sends the bundle to the server.

### NaCl Box Bundle Format

The `libsodiumEncryptForPublicKey` function creates a bundle containing: [packages/happy-agent/src/encryption.ts:183-195]()

| Offset | Size | Field |
|--------|------|-------|
| 0 | 32 bytes | Ephemeral public key |
| 32 | 24 bytes | Nonce |
| 56 | Variable | Ciphertext (encrypted session key) |

**Decryption** uses `decryptBoxBundle` with the content keypair's secret key to recover the session key: [packages/happy-agent/src/encryption.ts:197-205]().

**Sources:** [packages/happy-agent/src/api.ts:250-288](), [packages/happy-agent/src/encryption.ts:183-205](), [docs/plans/happy-agent.md:65-66]()

---

## Encryption Resolution Logic

When fetching an existing session from the server, `happy-agent` must determine which encryption variant to use. This is handled by the `resolveRecordEncryption` helper.

Title: Encryption Resolution Flow
```mermaid
flowchart TD
    Start["resolveRecordEncryption(record, creds)"]
    Start --> CheckKey{"record.dataEncryptionKey<br/>exists?"}
    
    CheckKey -->|"Yes (New Session)"| StripVersion["Strip version byte [0]<br/>from dataEncryptionKey"]
    StripVersion --> Decrypt["decryptBoxBundle(bundle,<br/>creds.contentKeyPair.secretKey)"]
    Decrypt --> CheckDecrypt{"Decryption<br/>successful?"}
    CheckDecrypt -->|"Yes"| ReturnDataKey["Return:<br/>{ key: sessionKey,<br/>variant: 'dataKey' }"]
    CheckDecrypt -->|"No"| ThrowError["Throw Error:<br/>'Failed to decrypt session key'"]
    
    CheckKey -->|"No (Legacy Session)"| ReturnLegacy["Return:<br/>{ key: creds.secret,<br/>variant: 'legacy' }"]
```

**Implementation:**

The core logic resides in `resolveRecordEncryption`: [packages/happy-agent/src/api.ts:96-113](). It is specifically wrapped for sessions and machines via `resolveSessionEncryption` and `resolveMachineEncryption`: [packages/happy-agent/src/api.ts:115-127]().

**Usage in API Functions:**

| Function | Resolves Encryption | Usage |
|----------|---------------------|-------|
| `listSessions()` | `decryptSession()` | Decrypt metadata and agentState [packages/happy-agent/src/api.ts:212-227]() |
| `listMachines()` | `decryptMachine()` | Decrypt metadata and daemonState [packages/happy-agent/src/api.ts:229-248]() |
| `getSessionMessages()` | `resolveSessionEncryption()` | Decrypt all message content fields [packages/happy-agent/src/api.ts:305-326]() |

**Sources:** [packages/happy-agent/src/api.ts:96-127](), [packages/happy-agent/src/api.ts:143-175](), [docs/plans/happy-agent.md:64-64]()

---

## Credential Storage

Credentials are stored in `~/.happy/agent.key` (or `$HAPPY_HOME_DIR/agent.key`) as JSON with the account secret base64-encoded. The content keypair is derived on load and cached in memory.

### File Format

```json
{
  "token": "jwt-auth-token",
  "secret": "base64-encoded-32-byte-account-secret"
}
```

### Credential Operations

| Function | Purpose | File Operations |
|----------|---------|-----------------|
| `readCredentials(config)` | Load credentials from disk | Read `agent.key`, parse JSON, derive content keypair [packages/happy-agent/src/credentials.ts:25-38]() |
| `writeCredentials(config, token, secret)` | Save credentials to disk | Create directory with mode `0o700`, write file with mode `0o600` [packages/happy-agent/src/credentials.ts:40-52]() |
| `clearCredentials(config)` | Delete credentials | Unlink `agent.key` file [packages/happy-agent/src/credentials.ts:54-58]() |
| `requireCredentials(config)` | Load or throw error | Call `readCredentials`, throw if null [packages/happy-agent/src/credentials.ts:60-66]() |

Title: Credential Management Flow
```mermaid
sequenceDiagram
    participant FS as "File System"
    participant Creds as "credentials.ts"
    participant Crypto as "encryption.ts"
    participant App as "Application"
    
    Note over App: Authentication completed
    App->>Creds: writeCredentials(config, token, secret)
    Creds->>FS: mkdir ~/.happy (mode 0o700)
    Creds->>Creds: JSON.stringify({ token, secret: base64(secret) })
    Creds->>FS: writeFile agent.key (mode 0o600)
    
    Note over App: Later: Application restart
    App->>Creds: requireCredentials(config)
    Creds->>FS: readFile agent.key
    FS-->>Creds: JSON string
    Creds->>Creds: JSON.parse({ token, secret })
    Creds->>Creds: decodeBase64(secret)
    Creds->>Crypto: deriveContentKeyPair(secret)
    Crypto-->>Creds: { publicKey, secretKey }
    Creds-->>App: Credentials { token, secret, contentKeyPair }
```

**Sources:** [packages/happy-agent/src/credentials.ts:1-66](), [docs/plans/happy-agent.md:80-86](), [packages/happy-agent/src/config.ts:1-21]()

---

## Additional Cryptographic Primitives

### Auth Challenge (Token Refresh)

The `authChallenge` function creates a signed challenge for token refresh operations. It derives a signing keypair from the account secret and signs a random 32-byte challenge: [packages/happy-agent/src/encryption.ts:163-179]().

### Base64 Encoding

The system uses both standard and URL-safe base64 encoding:

| Function | Use Case | Characters |
|----------|----------|------------|
| `encodeBase64(buffer)` | Server API, stored data | `A-Za-z0-9+/=` [packages/happy-agent/src/encryption.ts:1-7]() |
| `decodeBase64(base64)` | Reverse of above | - [packages/happy-agent/src/encryption.ts:9-11]() |
| `encodeBase64Url(buffer)` | QR codes, URLs | `A-Za-z0-9-_` (no padding) [packages/happy-agent/src/encryption.ts:13-19]() |
| `decodeBase64Url(base64url)` | Reverse of above | - [packages/happy-agent/src/encryption.ts:21-28]() |

**Sources:** [packages/happy-agent/src/encryption.ts:1-28](), [packages/happy-agent/src/encryption.ts:163-179](), [packages/happy-agent/src/auth.ts:38-38]()

---

# Page: Real-time Session Control

# Real-time Session Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/happy-agent.md](docs/plans/happy-agent.md)
- [packages/happy-agent/bin/happy-agent.mjs](packages/happy-agent/bin/happy-agent.mjs)
- [packages/happy-agent/src/api.ts](packages/happy-agent/src/api.ts)
- [packages/happy-agent/src/auth.test.ts](packages/happy-agent/src/auth.test.ts)
- [packages/happy-agent/src/auth.ts](packages/happy-agent/src/auth.ts)
- [packages/happy-agent/src/happy-agent.integration.test.ts](packages/happy-agent/src/happy-agent.integration.test.ts)
- [packages/happy-agent/src/index.test.ts](packages/happy-agent/src/index.test.ts)
- [packages/happy-agent/src/index.ts](packages/happy-agent/src/index.ts)
- [packages/happy-agent/src/machineRpc.ts](packages/happy-agent/src/machineRpc.ts)
- [packages/happy-agent/src/output.test.ts](packages/happy-agent/src/output.test.ts)
- [packages/happy-agent/src/output.ts](packages/happy-agent/src/output.ts)
- [packages/happy-agent/src/session.test.ts](packages/happy-agent/src/session.test.ts)
- [packages/happy-agent/src/session.ts](packages/happy-agent/src/session.ts)
- [packages/happy-agent/vitest.config.ts](packages/happy-agent/vitest.config.ts)

</details>



This page documents the real-time session control mechanisms in `happy-agent`, specifically the `SessionClient` class that manages WebSocket connections to the Happy server. For information about session control commands (`send`, `wait`, `stop`, etc.), see [6.3 Session Control Commands](). For encryption key management, see [6.4 Encryption & Key Management]().

## Overview

The `SessionClient` provides real-time bidirectional communication with the Happy server using Socket.IO over WebSocket. It handles:

- **Connection management**: Establishing and maintaining Socket.IO connections with authentication. [packages/happy-agent/src/session.ts:111-124]()
- **Update streaming**: Receiving and decrypting real-time messages and session state changes. [packages/happy-agent/src/session.ts:139-187]()
- **Message sending**: Encrypting and transmitting user messages to agents. [packages/happy-agent/src/session.ts:192-214]()
- **Idle detection**: Monitoring agent state via `AgentState` to determine when the agent is idle and ready for new input. [packages/happy-agent/src/session.ts:22-42]()
- **State synchronization**: Maintaining local cached copies of session metadata and agent state. [packages/happy-agent/src/session.ts:94-97]()

**Sources:** [packages/happy-agent/src/session.ts:1-255]()

## SessionClient Architecture

### Class Structure

```mermaid
classDiagram
    class SessionClient {
        +string sessionId
        -Uint8Array encryptionKey
        -EncryptionVariant encryptionVariant
        -Socket socket
        -unknown metadata
        -number metadataVersion
        -unknown agentState
        -number agentStateVersion
        
        +constructor(opts)
        +sendMessage(text, meta?)
        +getMetadata() unknown
        +getAgentState() unknown
        +waitForConnect(timeoutMs) Promise
        +waitForIdle(timeoutMs) Promise
        +sendStop()
        +close()
    }
    
    class EventEmitter {
        <<external>>
    }
    
    class Socket {
        <<socket.io-client>>
        +connected boolean
        +emit(event, data)
        +on(event, handler)
        +close()
    }
    
    SessionClient --|> EventEmitter : extends
    SessionClient --> Socket : uses
```

**Sources:** [packages/happy-agent/src/session.ts:89-255]()

### Initialization Options

| Field | Type | Description |
|-------|------|-------------|
| `sessionId` | `string` | Session ID to connect to |
| `encryptionKey` | `Uint8Array` | Session encryption key (32 bytes) |
| `encryptionVariant` | `'dataKey' \| 'legacy'` | Encryption algorithm variant |
| `token` | `string` | JWT authentication token |
| `serverUrl` | `string` | Server base URL |
| `initialAgentState` | `unknown \| null` | Optional cached agent state to initialize with |

**Sources:** [packages/happy-agent/src/session.ts:8-15]()

## Socket.IO Connection

### Connection Establishment

The `SessionClient` connects to the server at the `/v1/updates` path with specific authentication parameters.

```mermaid
sequenceDiagram
    participant Client as SessionClient
    participant Socket as socket.io-client
    participant Server as Happy Server<br/>/v1/updates
    
    Client->>Socket: new SessionClient(opts)
    Note over Client: Socket created with:<br/>auth.token<br/>auth.clientType="session-scoped"<br/>auth.sessionId
    
    Socket->>Socket: connect()
    Socket->>Server: WebSocket handshake<br/>[auth params in query]
    Server-->>Socket: connection established
    Socket-->>Client: emit("connected")
    
    Note over Client,Server: Connection is now active
    
    Server->>Socket: emit("update", data)
    Socket->>Client: emit("update", data)
    Client->>Client: decrypt & process
    Client-->>Client: emit("message" | "state-change")
```

**Socket.IO Configuration:**

- **Path**: `/v1/updates` [packages/happy-agent/src/session.ts:117-117]()
- **Auth parameters**:
  - `token`: JWT authentication token [packages/happy-agent/src/session.ts:113-113]()
  - `clientType`: Always `'session-scoped'` [packages/happy-agent/src/session.ts:114-114]()
  - `sessionId`: Target session ID [packages/happy-agent/src/session.ts:115-115]()
- **Transport**: `['websocket']` (WebSocket only) [packages/happy-agent/src/session.ts:122-122]()
- **Reconnection**: Enabled with exponential backoff [packages/happy-agent/src/session.ts:118-121]()

**Sources:** [packages/happy-agent/src/session.ts:111-124]()

## Update Event Processing

### Update Message Types

The server sends `'update'` events with two primary body types:

#### 1. New Message Updates (`new-message`)

```mermaid
graph LR
    A["Server sends 'update'<br/>body.t='new-message'"] --> B["Extract encrypted content<br/>msg.content.c"]
    B --> C["decrypt() with<br/>encryptionKey + variant"]
    C --> D["emit 'message' event<br/>with decrypted content"]
```

Message structure received:
- `body.t`: `'new-message'` [packages/happy-agent/src/session.ts:144-144]()
- `body.message.content.t`: `'encrypted'` [packages/happy-agent/src/session.ts:144-144]()
- `body.message.content.c`: Base64-encoded encrypted content [packages/happy-agent/src/session.ts:149-149]()

**Sources:** [packages/happy-agent/src/session.ts:144-159]()

#### 2. Session State Updates (`update-session`)

The client maintains version numbers for both `metadata` and `agentState` to avoid applying stale updates.

```mermaid
graph TB
    A["Server sends 'update'<br/>body.t='update-session'"] --> B{"Has metadata?"}
    B -->|Yes| C["Check metadata.version<br/>> current metadataVersion"]
    C -->|Newer| D["decrypt() metadata.value<br/>Update cached metadata"]
    
    B -->|No| F{"Has agentState?"}
    D --> F
    
    F -->|Yes| G["Check agentState.version<br/>> current agentStateVersion"]
    G -->|Newer| H["decrypt() agentState.value<br/>Update cached agentState"]
    
    H --> J["emit 'state-change'<br/>with metadata & agentState"]
```

**Sources:** [packages/happy-agent/src/session.ts:160-183]()

### Decryption Process

All encrypted fields are decrypted using the session's encryption key and variant via the `decrypt` dispatcher:

```typescript
// From session.ts:146-150
const decrypted = decrypt(
    this.encryptionKey,
    this.encryptionVariant,
    decodeBase64(msg.content.c),
);
```

**Sources:** [packages/happy-agent/src/session.ts:146-151](), [packages/happy-agent/src/encryption.ts:153-159]()

## Sending Messages

### Message Encryption and Transmission

The `sendMessage` method encrypts user messages client-side before transmission:

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Client as SessionClient
    participant Encrypt as encrypt()
    participant Socket as Socket.IO
    participant Server as Happy Server
    
    App->>Client: sendMessage("Hello", {meta})
    
    Note over Client: Build message structure:<br/>{role: "user",<br/>content: {type: "text", text},<br/>meta: {sentFrom: "happy-agent", ...}}
    
    Client->>Encrypt: encrypt(key, variant, content)
    Encrypt-->>Client: encrypted Uint8Array
    Client->>Client: encodeBase64(encrypted)
    
    Client->>Socket: emit("message", {sid, message})
```

**Sources:** [packages/happy-agent/src/session.ts:192-214]()

## Idle Detection

### AgentState Inspection

The system determines if an agent is idle by inspecting `AgentState`:

1. **`controlledByUser`**: If `true`, the agent is actively being manipulated by a human (e.g., terminal input). [packages/happy-agent/src/session.ts:35-35]()
2. **`requests`**: If this object contains keys, the agent is waiting for tool call approvals or execution results. [packages/happy-agent/src/session.ts:36-40]()

**Sources:** [packages/happy-agent/src/session.ts:22-42]()

### waitForIdle Logic

The `waitForIdle` method blocks until the agent reaches a non-busy state:

```mermaid
stateDiagram-v2
    [*] --> CheckState: waitForIdle() called
    
    CheckState --> Archived: lifecycleState === "archived"
    CheckState --> NoState: agentState === null
    CheckState --> CheckBusy: agentState exists
    
    CheckBusy --> Busy: controlledByUser === true<br/>OR requests not empty
    CheckBusy --> Idle: controlledByUser !== true<br/>AND requests empty
    
    NoState --> WaitForUpdate: Wait for state-change event
    Busy --> WaitForUpdate: Wait for state-change event
    
    WaitForUpdate --> CheckState: state-change emitted
    
    Idle --> [*]: resolve()
    Archived --> [*]: reject(archived error)
```

**Sources:** [packages/happy-agent/src/session.ts:220-278]()

## Usage Examples

### Waiting for Agent Completion

The `wait` command in the CLI uses `waitForIdle` to block until the agent finishes processing:

```typescript
// From index.ts:311-325
const client = createClient(session, creds, config);
try {
    await client.waitForConnect();
    await client.waitForIdle(opts.timeout * 1000);
    console.log('Session idle');
} finally {
    client.close();
}
```

**Sources:** [packages/happy-agent/src/index.ts:311-325]()

### Connection Lifecycle

Clients must ensure the Socket.IO connection is established before sending commands:

```typescript
// From session.ts:192-216
waitForConnect(timeoutMs = 10_000): Promise<void> {
    if (this.socket.connected) return Promise.resolve();
    // ... wait for 'connected' event ...
}

close(): void {
    this.socket.close();
}
```

**Sources:** [packages/happy-agent/src/session.ts:192-216](), [packages/happy-agent/src/session.ts:287-289]()

---

# Page: Mobile & Web App (happy-app)

# Mobile & Web App (happy-app)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/session-protocol-impl.md](docs/plans/session-protocol-impl.md)
- [packages/happy-app/app.config.js](packages/happy-app/app.config.js)
- [packages/happy-app/package.json](packages/happy-app/package.json)
- [packages/happy-app/release.cjs](packages/happy-app/release.cjs)
- [packages/happy-app/sources/realtime/RealtimeProvider.tsx](packages/happy-app/sources/realtime/RealtimeProvider.tsx)
- [packages/happy-app/sources/realtime/RealtimeProvider.web.tsx](packages/happy-app/sources/realtime/RealtimeProvider.web.tsx)
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx](packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx)
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx](packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx)
- [packages/happy-app/sources/realtime/types.ts](packages/happy-app/sources/realtime/types.ts)
- [packages/happy-app/sources/sync/apiSocket.ts](packages/happy-app/sources/sync/apiSocket.ts)
- [packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts](packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts)
- [packages/happy-app/sources/sync/storage.ts](packages/happy-app/sources/sync/storage.ts)
- [packages/happy-app/sources/sync/sync.ts](packages/happy-app/sources/sync/sync.ts)
- [patches/fix-livekit-room-reuse.cjs](patches/fix-livekit-room-reuse.cjs)
- [patches/fix-pglite-prisma-bytes.cjs](patches/fix-pglite-prisma-bytes.cjs)
- [scripts/postinstall.cjs](scripts/postinstall.cjs)
- [scripts/release.cjs](scripts/release.cjs)

</details>



## Purpose and Scope

This document covers the `happy-app` package, a React Native/Expo application providing mobile (iOS/Android) and web interfaces for monitoring and controlling AI coding agents. The app consumes encrypted data from `happy-server`, manages application state via Zustand, and provides real-time updates via WebSocket and ElevenLabs voice integration. For server deployment details, see [Server (happy-server)](#8). For the session protocol specification, see [Session Protocol](#3.2). For encryption implementation details, see [Encryption & Zero-Knowledge Architecture](#3.3).

**Sources:** [packages/happy-app/package.json:1-194](), [packages/happy-app/sources/sync/sync.ts:1-79]()

---

## Application Overview

The `happy-app` is a cross-platform application built with React Native and Expo. It runs on iOS, Android, and Web (with experimental macOS support via Tauri), providing a unified interface for:

- **Session monitoring**: View active AI coding sessions in real-time.
- **Remote control**: Send messages, approve permissions, and stop sessions.
- **Real-time Voice**: Conversational AI interface using ElevenLabs and LiveKit.
- **Machine management**: Monitor connected development machines.
- **Artifact management**: Create and view session artifacts.
- **Social features**: Friend management and activity feed.
- **In-app purchases**: RevenueCat integration for premium features.

The app communicates exclusively via encrypted channels—it never sees unencrypted session data on the server. For details, see [Application Overview](#7.1).

### Technology Stack

| Component | Technology |
|-----------|-----------|
| Framework | React Native 0.83.1, Expo 55.0.8 [packages/happy-app/package.json:80-141]() |
| State Management | Zustand 5.0.6 [packages/happy-app/package.json:160-160]() |
| Persistence | MMKV 3.3.3 [packages/happy-app/package.json:149-149]() |
| Encryption | libsodium-wrappers 0.8.2 [packages/happy-app/package.json:133-133]() |
| Real-time | Socket.IO Client 4.8.1 [packages/happy-app/package.json:159-159]() |
| Voice | ElevenLabs SDK, LiveKit [packages/happy-app/package.json:48-55]() |

**Sources:** [packages/happy-app/package.json:46-176](), [packages/happy-app/app.config.js:25-163]()

---

## State Management Architecture

The app uses a central **Zustand store** (`storage.ts`) for reactive state and a **Sync class** (`sync.ts`) to orchestrate data flows. For details, see [State Management Architecture](#7.2).

### State Orchestration Diagram

```mermaid
graph TB
    subgraph "State Layer (Zustand)"
        Zustand["storage.ts<br/>StorageState"]
        Reducer["reducer.ts<br/>Message Reducer"]
    end
    
    subgraph "Orchestration Layer"
        SyncClass["Sync Class<br/>sync.ts"]
        InvSync["InvalidateSync<br/>utils/sync.ts"]
    end
    
    subgraph "Communication Layer"
        ApiSocket["apiSocket.ts<br/>Socket.IO"]
        ApiRest["REST API<br/>Axios/Fetch"]
    end

    SyncClass --> InvSync
    InvSync --> ApiRest
    SyncClass --> ApiSocket
    ApiSocket --> Zustand
    ApiRest --> Zustand
    Zustand --> Reducer
```

**Sources:** [packages/happy-app/sources/sync/sync.ts:79-130](), [packages/happy-app/sources/sync/storage.ts:138-166]()

---

## Data Synchronization

Data is synchronized using the **InvalidateSync pattern**, which queues and deduplicates fetch requests for sessions, machines, artifacts, and settings. The app operates **offline-first**, persisting data to MMKV and queuing messages in a `pendingOutbox` during connectivity loss. For details, see [Data Synchronization](#7.3).

**Sources:** [packages/happy-app/sources/sync/sync.ts:121-130](), [packages/happy-app/sources/sync/persistence.ts:1-24]()

---

## Message Processing

Messages are received as encrypted `RawRecord` objects via WebSocket or REST. They undergo decryption, normalization via `RawRecordSchema`, and are then processed by the `applyMessages` reducer to update the session state. For details, see [Message Processing](#7.4).

### Message Flow Diagram

```mermaid
graph LR
    subgraph "Input"
        EncMsg["Encrypted Message<br/>RawRecord"]
    end
    
    subgraph "Processing"
        Decrypt["Encryption.decryptRawRecord()<br/>AES-256-GCM"]
        Normalize["normalizeRawMessage()<br/>typesRaw.ts"]
        Reducer["applyMessages()<br/>reducer.ts"]
    end
    
    subgraph "Output"
        UIReady["Message[]<br/>SessionMessages"]
    end

    EncMsg --> Decrypt
    Decrypt --> Normalize
    Normalize --> Reducer
    Reducer --> UIReady
```

**Sources:** [packages/happy-app/sources/sync/sync.ts:256-305](), [packages/happy-app/sources/sync/typesRaw.ts:17-18](), [packages/happy-app/sources/sync/reducer/reducer.ts:14-14]()

---

## Voice & Realtime Features

The app integrates **ElevenLabs Conversational AI** and **LiveKit** for low-latency voice interaction. It features a Voice Activity Detection (VAD) pipeline to manage the `realtimeMode` (idle, user-speaking, agent-speaking). For details, see [Voice & Realtime Features](#7.5).

### Voice Architecture Diagram

```mermaid
graph TB
    subgraph "UI Component"
        RealtimeProvider["RealtimeProvider.tsx"]
        RealtimeVoiceSession["RealtimeVoiceSession.tsx"]
    end

    subgraph "Voice SDKs"
        ElevenLabs["@elevenlabs/react-native"]
        LiveKit["@livekit/react-native"]
    end

    subgraph "State"
        VoiceStore["storage.getState().setRealtimeMode()"]
    end

    RealtimeProvider --> RealtimeVoiceSession
    RealtimeVoiceSession --> ElevenLabs
    ElevenLabs --> LiveKit
    RealtimeVoiceSession -.->|VAD Score| VoiceStore
```

**Sources:** [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:19-106](), [packages/happy-app/sources/realtime/RealtimeProvider.tsx:5-12](), [packages/happy-app/sources/sync/storage.ts:161-162]()

---

## Key Classes and Functions Reference

| Entity | File | Purpose |
|--------|------|---------|
| `Sync` | [packages/happy-app/sources/sync/sync.ts:79-130]() | Orchestrates all data synchronization and encryption. |
| `storage` | [packages/happy-app/sources/sync/storage.ts:138-166]() | Zustand store holding the entire application state. |
| `ApiSocket` | [packages/happy-app/sources/sync/apiSocket.ts:38-47]() | Manages Socket.IO connection and RPC calls. |
| `RealtimeVoiceSessionImpl` | [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:19-106]() | Implementation of ElevenLabs voice session lifecycle. |
| `InvalidateSync` | [packages/happy-app/sources/utils/sync.ts:10-10]() | Helper for managing idempotent sync operations. |

**Sources:** [packages/happy-app/sources/sync/sync.ts](), [packages/happy-app/sources/sync/storage.ts](), [packages/happy-app/sources/sync/apiSocket.ts](), [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx]()

---

# Page: Application Overview

# Application Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/session-protocol-impl.md](docs/plans/session-protocol-impl.md)
- [packages/happy-app/eas.json](packages/happy-app/eas.json)
- [packages/happy-app/package.json](packages/happy-app/package.json)
- [packages/happy-app/release.cjs](packages/happy-app/release.cjs)
- [packages/happy-app/sources/sync/apiSocket.ts](packages/happy-app/sources/sync/apiSocket.ts)
- [packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts](packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts)
- [packages/happy-app/sources/sync/sync.ts](packages/happy-app/sources/sync/sync.ts)
- [scripts/release.cjs](scripts/release.cjs)

</details>



## Purpose and Scope

The `happy-app` package is a cross-platform React Native/Expo application that provides mobile, web, and desktop interfaces for monitoring and controlling AI coding agents (Claude Code, Codex, Gemini) running on remote machines. The app enables users to view agent activity in real-time, receive push notifications when agents require permission or encounter errors, send messages to agents, and seamlessly switch control between mobile devices and desktop machines.

This document covers the application's platform support, core capabilities, build configuration, and technology stack. For details on state management architecture, see **7.2 State Management Architecture**. For data synchronization mechanisms, see **7.3 Data Synchronization**. For message processing specifics, see **7.4 Message Processing**.

**Sources:** [packages/happy-app/package.json:1-42](), [packages/happy-app/sources/sync/sync.ts:1-78]()

---

## Platform Support

The application runs on multiple platforms through Expo's universal app framework and Tauri for native desktop integration:

| Platform | Distribution | Runtime Environment |
|----------|-------------|---------------------|
| **iOS** | App Store ([id6748571505](https://apps.apple.com/us/app/happy-claude-code-client/id6748571505)) | React Native via Expo |
| **Android** | Google Play Store | React Native via Expo |
| **Web** | [app.happy.engineering](https://app.happy.engineering) | React Native Web |
| **macOS Desktop** | Tauri builds (dev/preview/production) | Tauri + React Native Web |

The app uses a unified codebase with platform-specific adaptations handled through Expo's platform detection and conditional rendering. The function `getHappyClientId()` [packages/happy-app/sources/sync/apiSocket.ts:8-15]() specifically identifies the runtime environment, distinguishing between standard web and Tauri-based desktop builds.

**Sources:** [packages/happy-app/package.json:7-11](), [packages/happy-app/package.json:38-41](), [packages/happy-app/sources/sync/apiSocket.ts:8-15]()

---

## Core Capabilities

### Real-Time Agent Monitoring

The app provides live visibility into AI coding agent activity through WebSocket connections to the `happy-server`:

- **Session State Tracking**: View current status (idle/active) and session metadata.
- **Message Streaming**: Receive agent outputs, tool calls, reasoning steps, and file modifications in real-time.
- **Sequence Tracking**: Uses sequence numbers (`seq`) and local IDs to ensure message ordering and deduplication [packages/happy-app/sources/sync/sync.ts:59-67]().
- **Artifact Management**: Browse, create, and update files (artifacts) generated by agents [packages/happy-app/sources/sync/sync.ts:45-47]().

### Remote Control Features

- **Message Sending**: Send text prompts to agents running on remote machines. The `Sync` class manages an `OutboxMessage` queue to handle intermittent connectivity [packages/happy-app/sources/sync/sync.ts:69-72]().
- **Permission Handling**: Approve or deny tool execution requests (shell commands, file writes) via RPC calls [packages/happy-app/sources/sync/apiSocket.ts:127-142]().
- **Voice Integration**: Supports real-time voice interaction via ElevenLabs [packages/happy-app/sources/sync/sync.ts:41-41]().

### Push Notifications

Integration with `expo-notifications` alerts users when agents require attention [packages/happy-app/sources/sync/sync.ts:13-14](). The app registers push tokens with the server to enable targeted delivery of alerts for specific sessions [packages/happy-app/sources/sync/sync.ts:132-138]().

**Sources:** [packages/happy-app/sources/sync/sync.ts:41-72](), [packages/happy-app/sources/sync/apiSocket.ts:127-142](), [packages/happy-app/sources/sync/sync.ts:132-138]()

---

## Application Architecture

### Component Hierarchy and Data Flow

The following diagram bridges the high-level UI components to the core synchronization and networking logic.

```mermaid
graph TB
    subgraph "UI & Routing (Expo Router)"
        Routes["(app)/_layout.tsx"]
        SessionList["SessionList Screen"]
        SessionDetail["SessionDetail Screen"]
    end
    
    subgraph "State Management (Zustand)"
        Store["storage.ts<br/>[storage]"]
    end
    
    subgraph "Orchestration Layer"
        SyncClass["sync.ts<br/>[Sync]"]
        InvalidateSync["utils/sync.ts<br/>[InvalidateSync]"]
    end

    subgraph "Networking & Protocol"
        ApiSocket["apiSocket.ts<br/>[ApiSocket]"]
        Encryption["encryption.ts<br/>[Encryption]"]
    end
    
    SyncClass -->|"updates"| Store
    SyncClass -->|"uses"| InvalidateSync
    SyncClass -->|"calls"| ApiSocket
    ApiSocket -->|"decrypts via"| Encryption
    Store -.->|"reactive state"| SessionList
    Store -.->|"reactive state"| SessionDetail
```

**Sources:** [packages/happy-app/sources/sync/sync.ts:79-131](), [packages/happy-app/sources/sync/apiSocket.ts:38-57]()

---

### Data Synchronization Logic

The `Sync` class manages multiple `InvalidateSync` instances to handle various data types independently [packages/happy-app/sources/sync/sync.ts:121-130]().

```mermaid
graph LR
    subgraph "happy-server"
        REST["REST API<br/>/v3/sessions"]
        WS["WebSocket<br/>/v1/updates"]
    end
    
    subgraph "Sync Orchestrator"
        sessionsSync["sessionsSync<br/>(InvalidateSync)"]
        messagesSync["messagesSync<br/>(Map&lt;string, InvalidateSync&gt;)"]
        apiSocket["apiSocket<br/>(ApiSocket)"]
    end

    subgraph "Encryption Layer"
        sessionEnc["SessionEncryption<br/>(NaCl Box/SecretBox)"]
    end

    WS -->|"update event"| apiSocket
    apiSocket -->|"triggers"| sessionsSync
    sessionsSync -->|"GET /v3/sessions"| REST
    REST -->|"Encrypted Data"| sessionsSync
    sessionsSync -->|"decrypts"| sessionEnc
```

**Sources:** [packages/happy-app/sources/sync/sync.ts:121-130](), [packages/happy-app/sources/sync/apiSocket.ts:70-85](), [packages/happy-app/sources/sync/apiSocket.ts:127-142]()

---

## Build Variants and Configuration

The app utilizes `eas.json` and `package.json` to define environment-specific configurations:

### Environment Variants

| Variant | Purpose | `APP_ENV` | Distribution |
|---------|---------|-----------|--------------|
| **development** | Local testing, hot reload | `development` | Internal / Dev Client |
| **preview** | Staging/TestFlight builds | `preview` | Internal / Store |
| **production** | App Store/Play Store | `production` | Store |

**Sources:** [packages/happy-app/eas.json:6-53]()

### Build and Release Scripts

The release process is managed by `release.cjs` which supports both interactive and non-interactive modes [packages/happy-app/release.cjs:100-130]().

- **Developer Builds**: `release:build:developer` builds dev and preview profiles for iOS/Android [packages/happy-app/package.json:14]().
- **App Store Builds**: `release:build:appstore` runs production builds and auto-submits [packages/happy-app/package.json:16]().
- **OTA Updates**: `release:ota:preview` and `release:ota:release` publish updates via EAS Update [packages/happy-app/package.json:18-19]().

**Sources:** [packages/happy-app/package.json:14-22](), [packages/happy-app/release.cjs:7-50]()

---

## Technology Stack

### Core Framework & UI
- **React Native & Expo**: Core runtime and native module management [packages/happy-app/package.json:80-141]().
- **@shopify/flash-list**: Optimized list rendering for long chat histories [packages/happy-app/package.json:67]().
- **@shopify/react-native-skia**: High-performance 2D graphics [packages/happy-app/package.json:68]().

### Networking & Security
- **Socket.IO**: Real-time bidirectional communication [packages/happy-app/sources/sync/apiSocket.ts:1]().
- **libsodium-wrappers**: Cryptographic primitives for end-to-end encryption [packages/happy-app/package.json:133]().
- **Zod**: Schema validation for incoming messages and protocol envelopes [docs/plans/session-protocol-impl.md:65-78]().

### Persistence & Payments
- **MMKV**: High-speed local key-value storage [packages/happy-app/package.json:149]().
- **RevenueCat**: Cross-platform subscription and in-app purchase management [packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts:24-36]().

**Sources:** [packages/happy-app/package.json:46-175](), [packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts:1-36]()

---

## Integration Points

### happy-server Integration
The app communicates with the backend via:
1. **REST API**: For bulk data fetching (sessions, artifacts, profile) [packages/happy-app/sources/sync/apiSocket.ts:180-201]().
2. **WebSocket (Socket.IO)**: For real-time updates and low-latency RPC calls [packages/happy-app/sources/sync/apiSocket.ts:127-142]().

### happy-wire Protocol
The app implements the **Session Protocol**, normalizing various agent outputs into a unified stream of events (`text`, `tool-call-start`, `tool-call-end`, etc.) [docs/plans/session-protocol-impl.md:65-78](). This is handled in `normalizeRawMessage()` which converts `RawRecord` shapes into `NormalizedMessage` structures for the UI [packages/happy-app/sources/sync/sync.ts:17-18]().

**Sources:** [packages/happy-app/sources/sync/apiSocket.ts:127-142](), [packages/happy-app/sources/sync/sync.ts:17-18](), [docs/plans/session-protocol-impl.md:65-78]()

---

# Page: State Management Architecture

# State Management Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/session-protocol-impl.md](docs/plans/session-protocol-impl.md)
- [packages/happy-app/app.config.js](packages/happy-app/app.config.js)
- [packages/happy-app/package.json](packages/happy-app/package.json)
- [packages/happy-app/release.cjs](packages/happy-app/release.cjs)
- [packages/happy-app/sources/realtime/RealtimeProvider.tsx](packages/happy-app/sources/realtime/RealtimeProvider.tsx)
- [packages/happy-app/sources/realtime/RealtimeProvider.web.tsx](packages/happy-app/sources/realtime/RealtimeProvider.web.tsx)
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx](packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx)
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx](packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx)
- [packages/happy-app/sources/realtime/types.ts](packages/happy-app/sources/realtime/types.ts)
- [packages/happy-app/sources/sync/apiSocket.ts](packages/happy-app/sources/sync/apiSocket.ts)
- [packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts](packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts)
- [packages/happy-app/sources/sync/storage.ts](packages/happy-app/sources/sync/storage.ts)
- [packages/happy-app/sources/sync/sync.ts](packages/happy-app/sources/sync/sync.ts)
- [patches/fix-livekit-room-reuse.cjs](patches/fix-livekit-room-reuse.cjs)
- [patches/fix-pglite-prisma-bytes.cjs](patches/fix-pglite-prisma-bytes.cjs)
- [scripts/postinstall.cjs](scripts/postinstall.cjs)
- [scripts/release.cjs](scripts/release.cjs)

</details>



This document describes the state management architecture of the `happy-app` React Native application. It covers the three-tier architecture pattern (Sync orchestration, Zustand store, MMKV persistence), the structure of application state, and how data flows from the server to the UI components.

For information about how data is synchronized with the server, see [Data Synchronization](#7.3). For details on message processing and the reducer pattern, see [Message Processing](#7.4).

---

## Three-Tier Architecture

The `happy-app` uses a layered architecture with clear separation of concerns:

**Diagram: Three-Tier State Management Architecture**

```mermaid
graph TB
    Server["happy-server<br/>(REST + WebSocket)"]
    
    subgraph "Orchestration Layer"
        SyncClass["Sync class<br/>packages/happy-app/sources/sync/sync.ts"]
        SessionsSync["InvalidateSync<br/>sessionsSync"]
        MachinesSync["InvalidateSync<br/>machinesSync"]
        SettingsSync["InvalidateSync<br/>settingsSync"]
        ProfileSync["InvalidateSync<br/>profileSync"]
        ArtifactsSync["InvalidateSync<br/>artifactsSync"]
        FriendsSync["InvalidateSync<br/>friendsSync"]
        FeedSync["InvalidateSync<br/>feedSync"]
        
        SyncClass --> SessionsSync
        SyncClass --> MachinesSync
        SyncClass --> SettingsSync
        SyncClass --> ProfileSync
        SyncClass --> ArtifactsSync
        SyncClass --> FriendsSync
        SyncClass --> FeedSync
    end
    
    subgraph "State Store Layer"
        Zustand["Zustand Store<br/>storage const<br/>packages/happy-app/sources/sync/storage.ts"]
        StorageState["StorageState interface<br/>sessions, machines, artifacts,<br/>settings, profile, friends, etc."]
        
        Zustand --> StorageState
    end
    
    subgraph "Persistence Layer"
        MMKV["MMKV<br/>packages/happy-app/sources/sync/persistence.ts"]
        Functions["loadSettings()<br/>saveSettings()<br/>loadSessionDrafts()<br/>saveSessionDrafts()"]
        
        MMKV --> Functions
    end
    
    subgraph "UI Layer"
        ReactComponents["React Components<br/>useShallow hook"]
    end
    
    Server -->|"fetch & decrypt"| SyncClass
    SyncClass -->|"apply*()"| Zustand
    Zustand <-->|"load/save"| MMKV
    Zustand -->|"reactive updates"| ReactComponents
```

**Sources:** [packages/happy-app/sources/sync/sync.ts:79-156](), [packages/happy-app/sources/sync/storage.ts:1-247](), [packages/happy-app/sources/sync/persistence.ts:24-207]()

The three layers are:

1. **Orchestration Layer (`Sync` class)** - Manages data fetching, decryption, and applies updates to the store.
2. **State Store Layer (`Zustand`)** - Central reactive state container with typed records.
3. **Persistence Layer (`MMKV`)** - Local storage for offline-first operation.

---

## Zustand Store Structure

The Zustand store is created in `storage.ts` and serves as the central reactive state container. It is accessed throughout the app via the `storage` constant.

**Diagram: StorageState Interface Structure**

```mermaid
graph TB
    StorageState["StorageState interface"]
    
    subgraph "Core Data"
        Sessions["sessions:<br/>Record&lt;string, Session&gt;"]
        SessionMessages["sessionMessages:<br/>Record&lt;string, SessionMessages&gt;"]
        Machines["machines:<br/>Record&lt;string, Machine&gt;"]
        Artifacts["artifacts:<br/>Record&lt;string, DecryptedArtifact&gt;"]
    end
    
    subgraph "User Data"
        Settings["settings: Settings<br/>settingsVersion: number | null"]
        LocalSettings["localSettings: LocalSettings"]
        Profile["profile: Profile"]
        Purchases["purchases: Purchases"]
    end
    
    subgraph "Social Data"
        Friends["friends:<br/>Record&lt;string, UserProfile&gt;"]
        Users["users:<br/>Record&lt;string, UserProfile | null&gt;"]
        FeedItems["feedItems: FeedItem[]<br/>feedHead: string | null<br/>feedTail: string | null"]
    end
    
    subgraph "UI State"
        SessionListViewData["sessionListViewData:<br/>SessionListViewItem[] | null"]
        SocketStatus["socketStatus: disconnected | connecting | connected | error<br/>socketLastConnectedAt: number | null"]
        RealtimeStatus["realtimeStatus: disconnected | connecting | connected | error<br/>realtimeMode: idle | agent-speaking | user-speaking"]
        DataReady["isDataReady: boolean"]
    end
    
    subgraph "Methods"
        ApplyMethods["applySessions()<br/>applyMessages()<br/>applySettings()<br/>applyMachines()<br/>applyArtifacts()<br/>applyFriends()"]
        UpdateMethods["updateSessionDraft()<br/>updateSessionPermissionMode()<br/>updateSessionModelMode()"]
        GetMethods["getActiveSessions()<br/>getProjects()<br/>getUser()"]
    end
    
    StorageState --> Sessions
    StorageState --> SessionMessages
    StorageState --> Machines
    StorageState --> Artifacts
    StorageState --> Settings
    StorageState --> LocalSettings
    StorageState --> Profile
    StorageState --> Purchases
    StorageState --> Friends
    StorageState --> Users
    StorageState --> FeedItems
    StorageState --> SessionListViewData
    StorageState --> SocketStatus
    StorageState --> RealtimeStatus
    StorageState --> DataReady
    StorageState --> ApplyMethods
    StorageState --> UpdateMethods
    StorageState --> GetMethods
```

**Sources:** [packages/happy-app/sources/sync/storage.ts:138-247]()

### Key State Objects

| State Object | Type | Purpose |
|--------------|------|---------|
| `sessions` | `Record<string, Session>` | All sessions indexed by ID. |
| `sessionMessages` | `Record<string, SessionMessages>` | Messages and reducer state per session. |
| `machines` | `Record<string, Machine>` | All machines indexed by ID. |
| `artifacts` | `Record<string, DecryptedArtifact>` | User artifacts (notes, documents). |
| `settings` | `Settings` | Synced user settings. |
| `localSettings` | `LocalSettings` | Device-local settings (not synced). |
| `profile` | `Profile` | User profile information. |
| `purchases` | `Purchases` | RevenueCat purchase data. |
| `friends` | `Record<string, UserProfile>` | All relationships (friends, pending, etc.). |
| `users` | `Record<string, UserProfile \| null>` | Global user cache, `null` = 404. |
| `feedItems` | `FeedItem[]` | Social feed items. |

**Sources:** [packages/happy-app/sources/sync/storage.ts:138-167](), [packages/happy-app/sources/sync/storageTypes.ts:1-177]()

### Session State Structure

The `Session` interface contains rich metadata about each AI agent session:

```typescript
interface Session {
  id: string
  seq: number
  createdAt: number
  updatedAt: number
  active: boolean
  activeAt: number
  metadata: Metadata | null
  metadataVersion: number
  agentState: AgentState | null
  agentStateVersion: number
  thinking: boolean
  thinkingAt: number
  presence: "online" | number
  todos?: Array<{...}>
  draft?: string | null
}
```

**Sources:** [packages/happy-app/sources/sync/storageTypes.ts:71-105]()

### SessionMessages Structure

Each session has an associated `SessionMessages` object containing messages, message lookup map, reducer state, and load status:

```typescript
interface SessionMessages {
    messages: Message[];
    messagesMap: Record<string, Message>;
    reducerState: ReducerState;
    isLoaded: boolean;
}
```

**Sources:** [packages/happy-app/sources/sync/storage.ts:64-69]()

The `reducerState` is maintained by the message reducer and contains derived state like tool call mappings. The `latestUsage` field is extracted from `reducerState` and copied to the `Session` object for immediate availability.

---

## The Sync Class

The `Sync` class orchestrates all data synchronization between the server and the Zustand store. It is instantiated as a singleton and manages multiple `InvalidateSync` instances.

**Diagram: Sync Class Structure**

```mermaid
graph TB
    SyncClass["Sync class"]
    
    subgraph "Core Properties"
        Encryption["encryption: Encryption<br/>encryptionCache: EncryptionCache"]
        Credentials["credentials: AuthCredentials<br/>serverID: string<br/>anonID: string"]
    end
    
    subgraph "InvalidateSync Instances"
        SessionsSync["sessionsSync: InvalidateSync"]
        SettingsSync["settingsSync: InvalidateSync"]
        ProfileSync["profileSync: InvalidateSync"]
        PurchasesSync["purchasesSync: InvalidateSync"]
        MachinesSync["machinesSync: InvalidateSync"]
        ArtifactsSync["artifactsSync: InvalidateSync"]
        FriendsSync["friendsSync: InvalidateSync"]
        FeedSync["feedSync: InvalidateSync"]
    end
    
    subgraph "Message Management"
        PendingOutbox["pendingOutbox:<br/>Map&lt;string, OutboxMessage[]&gt;"]
        SessionMessageQueue["sessionMessageQueue:<br/>Map&lt;string, NormalizedMessage[]&gt;"]
    end
    
    subgraph "Public Methods"
        PublicMethods["sendMessage(sessionId, text)<br/>applySettings(delta)<br/>refreshPurchases()<br/>createArtifact(title, body)"]
    end
    
    SyncClass --> Encryption
    SyncClass --> Credentials
    SyncClass --> SessionsSync
    SyncClass --> SettingsSync
    SyncClass --> ProfileSync
    SyncClass --> PurchasesSync
    SyncClass --> MachinesSync
    SyncClass --> ArtifactsSync
    SyncClass --> FriendsSync
    SyncClass --> FeedSync
    SyncClass --> PendingOutbox
    SyncClass --> SessionMessageQueue
    SyncClass --> PublicMethods
```

**Sources:** [packages/happy-app/sources/sync/sync.ts:79-139]()

### Key Responsibilities

The `Sync` class handles:

1. **Data Fetching** - Fetches sessions, machines, and messages from the server.
2. **Decryption** - Decrypts data encryption keys and encrypted content via the `Encryption` class.
3. **State Application** - Calls `storage.getState().apply*()` methods to update Zustand.
4. **Message Sending** - Manages outbox queue and sends encrypted messages.
5. **Key Management** - Stores decrypted data encryption keys in memory (e.g., `sessionDataKeys`).
6. **Background Sync** - Handles app state changes and invalidates syncs when foregrounding.

**Sources:** [packages/happy-app/sources/sync/sync.ts:90-115](), [packages/happy-app/sources/sync/sync.ts:142-156]()

---

## InvalidateSync Pattern

The `InvalidateSync` class is a reusable abstraction for managing data fetching with invalidation-based refresh logic.

**Diagram: InvalidateSync Pattern**

```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant Storage as "storage.getState()"
    participant Sync as "Sync class"
    participant InvalidateSync as "InvalidateSync instance"
    participant FetchFn as "fetch function<br/>(e.g., fetchSessions)"
    participant Server as "happy-server"
    
    Component->>Storage: "Access state (e.g., sessions)"
    
    Component->>Sync: "onSessionVisible(sessionId)"
    Sync->>InvalidateSync: "invalidate()"
    Note over InvalidateSync: "Marks as dirty,<br/>schedules fetch"
    
    InvalidateSync->>FetchFn: "Execute fetch"
    FetchFn->>Server: "GET /v1/sessions"
    Server-->>FetchFn: "Encrypted sessions"
    
    FetchFn->>FetchFn: "Decrypt sessions"
    FetchFn->>Storage: "applySessions(sessions)"
    
    Storage-->>Component: "Reactive update"
```

**Sources:** [packages/happy-app/sources/sync/sync.ts:121-130](), [packages/happy-app/sources/sync/sync.ts:155]()

### InvalidateSync Usage

Each data type has its own `InvalidateSync` instance initialized in the `Sync` constructor:

```typescript
this.sessionsSync = new InvalidateSync(this.fetchSessions);
this.settingsSync = new InvalidateSync(this.syncSettings);
this.profileSync = new InvalidateSync(this.fetchProfile);
this.machinesSync = new InvalidateSync(this.fetchMachines);
```

**Sources:** [packages/happy-app/sources/sync/sync.ts:121-125]()

---

## Real-time Voice State

The state management also handles real-time voice interaction states, integrating with ElevenLabs.

| State Property | Values | Purpose |
|----------------|--------|---------|
| `realtimeStatus` | `disconnected`, `connecting`, `connected`, `error` | Connection status of the voice session. |
| `realtimeMode` | `idle`, `agent-speaking`, `user-speaking` | Current active speaker in the conversation. |

**Sources:** [packages/happy-app/sources/sync/storage.ts:161-162](), [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:140-171]()

Voice state updates are debounced and driven by Voice Activity Detection (VAD) scores:

```typescript
onVadScore: (data) => {
    const { vadScore } = data;
    if (agentIsSpeaking) return;

    if (vadScore > VAD_THRESHOLD) {
        storage.getState().setRealtimeMode('user-speaking', true);
    } else {
        // ... silence timer logic
        storage.getState().setRealtimeMode('idle');
    }
}
```

**Sources:** [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:151-171]()

---

## Persistence Layer

The persistence layer uses MMKV for high-performance local storage, defined in `persistence.ts`.

| Data Type | Load Function | Save Function |
|-----------|---------------|---------------|
| Settings | `loadSettings()` | `saveSettings()` |
| Local Settings | `loadLocalSettings()` | `saveLocalSettings()` |
| Session Drafts | `loadSessionDrafts()` | `saveSessionDrafts()` |
| Purchases | `loadPurchases()` | `savePurchases()` |
| Profile | `loadProfile()` | `saveProfile()` |

**Sources:** [packages/happy-app/sources/sync/persistence.ts:24-207]()

The Zustand store calls these functions during `apply*` methods to ensure state is persisted across app restarts.

---

## Session List View Data

The `sessionListViewData` is a computed array of list items optimized for rendering in components like `FlashList`.

**Diagram: Session List View Structure**

```mermaid
graph TB
    SessionListViewData["sessionListViewData:<br/>SessionListViewItem[]"]
    
    subgraph "Item Types"
        ActiveSessions["{ type: 'active-sessions',<br/>sessions: SessionRowData[] }"]
        Header["{ type: 'header',<br/>title: string }"]
        Session["{ type: 'session',<br/>session: SessionRowData }"]
        ProjectGroup["{ type: 'project-group',<br/>displayPath: string }"]
    end
    
    SessionListViewData --> ActiveSessions
    SessionListViewData --> Header
    SessionListViewData --> Session
    SessionListViewData --> ProjectGroup
```

**Sources:** [packages/happy-app/sources/sync/storage.ts:128-133](), [packages/happy-app/sources/sync/storage.ts:146]()

`SessionRowData` is a cheap-to-compare primitive representation of a session, containing derived UI state like `state: 'thinking' | 'waiting' | 'permission_required'`.

**Sources:** [packages/happy-app/sources/sync/storage.ts:74-92](), [packages/happy-app/sources/sync/storage.ts:94-125]()

---

# Page: Data Synchronization

# Data Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/session-protocol-impl.md](docs/plans/session-protocol-impl.md)
- [packages/happy-app/package.json](packages/happy-app/package.json)
- [packages/happy-app/release.cjs](packages/happy-app/release.cjs)
- [packages/happy-app/sources/app/(app)/new/index.tsx](packages/happy-app/sources/app/(app)/new/index.tsx)
- [packages/happy-app/sources/components/ActiveSessionsGroup.tsx](packages/happy-app/sources/components/ActiveSessionsGroup.tsx)
- [packages/happy-app/sources/components/ActiveSessionsGroupCompact.tsx](packages/happy-app/sources/components/ActiveSessionsGroupCompact.tsx)
- [packages/happy-app/sources/components/SessionsList.tsx](packages/happy-app/sources/components/SessionsList.tsx)
- [packages/happy-app/sources/hooks/useNewSessionDraft.ts](packages/happy-app/sources/hooks/useNewSessionDraft.ts)
- [packages/happy-app/sources/sync/apiSocket.ts](packages/happy-app/sources/sync/apiSocket.ts)
- [packages/happy-app/sources/sync/persistence.ts](packages/happy-app/sources/sync/persistence.ts)
- [packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts](packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts)
- [packages/happy-app/sources/sync/sync.ts](packages/happy-app/sources/sync/sync.ts)
- [packages/happy-app/sources/utils/sessionUtils.ts](packages/happy-app/sources/utils/sessionUtils.ts)
- [scripts/release.cjs](scripts/release.cjs)

</details>



This page covers the data synchronization layer inside `happy-app`: how the `Sync` class fetches, decrypts, and applies remote data to the local Zustand store, and how the `storage` store is structured. For real-time WebSocket event delivery (the server push side), see **3.1 Communication Layer**. For encryption internals, see **3.3 Encryption & Zero-Knowledge Architecture**. For message normalization and `RawRecordSchema`, see **7.4 Message Processing**.

---

## Overview

The synchronization layer in `happy-app` has three responsibilities:

1.  **Fetching** — Pulling data from the server over REST for each entity (sessions, machines, messages, settings, profile, purchases, artifacts, friends, feed).
2.  **Decrypting** — All session and message data is end-to-end encrypted; the `Sync` class holds keys and decrypts before writing to state.
3.  **Applying** — Writing decrypted data into the Zustand `storage` store, which React components subscribe to.

These three steps are wired together by `InvalidateSync`, a debounce-queue utility that coalesces rapid invalidation requests into single fetch executions.

---

## Core Classes

| Class / Module | File | Role |
| :--- | :--- | :--- |
| `Sync` | [packages/happy-app/sources/sync/sync.ts:79]() | Orchestrator: fetch, decrypt, apply, send |
| `storage` (Zustand store) | [packages/happy-app/sources/sync/storage.ts:72]() | Reactive in-memory state |
| `InvalidateSync` | [packages/happy-app/sources/utils/sync.ts:1]() | Debounced fetch queue per entity |
| `Encryption` | [packages/happy-app/sources/sync/encryption/encryption.ts:1]() | Key management, encrypt/decrypt |
| `EncryptionCache` | [packages/happy-app/sources/sync/encryption/encryptionCache.ts:1]() | Session key cache |
| `AsyncLock` | [packages/happy-app/sources/utils/lock.ts:1]() | Prevents race conditions on message apply |
| MMKV (`persistence.ts`) | [packages/happy-app/sources/sync/persistence.ts:8]() | Synchronous local storage for settings, profile, purchases |

Sources: [packages/happy-app/sources/sync/sync.ts:79-114](), [packages/happy-app/sources/sync/persistence.ts:1-13]()

---

## Sync Lifecycle

The `Sync` class exposes two entry points depending on context:

### `create(credentials, encryption)`

Called when the user first authenticates (fresh login). Runs `#init()` and then **awaits** three syncs before resolving, so the app has fresh data when the UI first renders:

```typescript
await this.settingsSync.awaitQueue();
await this.profileSync.awaitQueue();
await this.purchasesSync.awaitQueue();
```

Sources: [packages/happy-app/sources/sync/sync.ts:162-172]()

### `restore(credentials, encryption)`

Called on app restart when credentials already exist on disk. Runs `#init()` but does **not await** any sync — data is restored synchronously from MMKV, and fetches happen in the background.

Sources: [packages/happy-app/sources/sync/sync.ts:175-183]()

### `#init()` — Common Initialization

Both paths call `#init()`, which:

1.  Calls `subscribeToUpdates()` to connect the WebSocket via `apiSocket` and register event handlers [packages/happy-app/sources/sync/sync.ts:186]().
2.  Invalidates **all** `InvalidateSync` queues (sessions, settings, profile, purchases, machines, push token, native update, artifacts, friends, feed) [packages/happy-app/sources/sync/sync.ts:192-202]().
3.  Waits for `sessionsSync` and `machinesSync` to complete, then calls `storage.getState().applyReady()` to set `isDataReady = true`, which unblocks the loading screen [packages/happy-app/sources/sync/sync.ts:213-222]().

**Initialization sequence diagram:**

```mermaid
sequenceDiagram
    participant "App" as App
    participant "Sync.create/restore" as Sync
    participant "#init()" as init
    participant "InvalidateSync" as IS
    participant "storage (Zustand)" as Store

    App->>Sync: credentials, encryption
    Sync->>init: await #init()
    init->>IS: invalidate all queues
    init->>Store: subscribeToUpdates() (WebSocket)
    IS-->>IS: fetch sessions, machines, etc.
    IS->>Store: applySessions(), applyMachines()
    Store-->>init: sessionsSync + machinesSync done
    init->>Store: applyReady() → isDataReady = true
```

Sources: [packages/happy-app/sources/sync/sync.ts:185-224]()

---

## Per-Entity InvalidateSync Queues

Each data entity has a dedicated `InvalidateSync` instance [packages/happy-app/sources/sync/sync.ts:121-130](). Calling `.invalidate()` on one schedules a fetch; if a fetch is already running, the next one is queued after it completes.

**Entity → sync queue → fetch function mapping:**

| `InvalidateSync` field | Fetch function | Endpoint / Action |
| :--- | :--- | :--- |
| `sessionsSync` | `fetchSessions` | `GET /v1/sessions` |
| `machinesSync` | `fetchMachines` | `GET /v1/machines` |
| `settingsSync` | `syncSettings` | Bidirectional settings sync |
| `profileSync` | `fetchProfile` | `GET /v1/profile` |
| `purchasesSync` | `syncPurchases` | RevenueCat + server sync |
| `nativeUpdateSync` | `fetchNativeUpdate` | App update check |
| `artifactsSync` | `fetchArtifactsList` | `GET /v1/artifacts` |
| `friendsSync` | `fetchFriends` | `GET /v1/friends` |
| `feedSync` | `fetchFeed` | `GET /v1/feed` |
| `pushTokenSync` | `registerPushToken` | Push registration |

Messages and outbox queues are per-session: `messagesSync` and `sendSync` are `Map<string, InvalidateSync>`, keyed by session ID, created lazily on first access via `getMessagesSync(sessionId)` and `getSendSync(sessionId)` [packages/happy-app/sources/sync/sync.ts:240-256]().

Sources: [packages/happy-app/sources/sync/sync.ts:121-130](), [packages/happy-app/sources/sync/sync.ts:240-256]()

---

## App State & Invalidation

The `Sync` constructor registers an `AppState` listener [packages/happy-app/sources/sync/sync.ts:142](). When the app returns to the foreground (`nextAppState === 'active'`), it invalidates all entity syncs to refresh stale data.

When transitioning to background with pending outbox messages, a 30-second watchdog timer is started via `maybeStartBackgroundSendWatchdog()` [packages/happy-app/sources/sync/sync.ts:319](). If the timer fires before messages are sent, `failPendingOutboxMessages()` is called to fail them with a user-visible error [packages/happy-app/sources/sync/sync.ts:397]().

Sources: [packages/happy-app/sources/sync/sync.ts:142-156](), [packages/happy-app/sources/sync/sync.ts:319-438]()

---

## Session Fetch & Decryption

`fetchSessions` illustrates the general pattern used by the sync layer:

**Session fetch flow diagram:**

```mermaid
flowchart TD
    A["fetchSessions()"] --> B["GET /v1/sessions"]
    B --> C["for each session: decrypt dataEncryptionKey\n(Encryption.decryptEncryptionKey)"]
    C --> D["Encryption.initializeSessions(sessionKeys)"]
    D --> E["for each session:\ndecryptMetadata + decryptAgentState"]
    E --> F["applySessions(decryptedSessions)\n→ storage.getState().applySessions()"]
```

1.  The server returns sessions with an encrypted `dataEncryptionKey` field per session [packages/happy-app/sources/sync/sync.ts:688]().
2.  The `Encryption` module decrypts each key using the user's master key [packages/happy-app/sources/sync/sync.ts:705]().
3.  `initializeSessions` registers each key so subsequent per-session operations can look up the right key [packages/happy-app/sources/sync/sync.ts:718]().
4.  `decryptMetadata` and `decryptAgentState` use the session-specific `SessionEncryption` instance [packages/happy-app/sources/sync/sync.ts:723-740]().
5.  Decrypted sessions are passed to `storage.getState().applySessions()` [packages/happy-app/sources/sync/sync.ts:758]().

Sources: [packages/happy-app/sources/sync/sync.ts:688-766]()

---

## Message Fetch & Apply Pipeline

Messages are loaded lazily — only when a session becomes visible. The entry point is `onSessionVisible(sessionId)`, which calls `getMessagesSync(sessionId).invalidate()` [packages/happy-app/sources/sync/sync.ts:240]().

**Message pipeline diagram:**

```mermaid
flowchart TD
    V["onSessionVisible(sessionId)"] --> MS["getMessagesSync(sessionId).invalidate()"]
    MS --> FM["fetchMessages(sessionId)\nGET /v3/sessions/{id}/messages"]
    FM --> DEC["SessionEncryption.decryptMessage()\nfor each ApiMessage"]
    DEC --> NRM["normalizeRawMessage()\n→ NormalizedMessage[]"]
    NRM --> EQ["enqueueMessages(sessionId, messages)"]
    EQ --> AM["applyMessages() via AsyncLock\n→ storage.getState().applyMessages()"]
    AM --> RD["reducer(reducerState, messages, agentState)\n→ Message[]"]
    RD --> ST["sessionMessages[sessionId]\n{messages, messagesMap, reducerState}"]
```

The `enqueueMessages` mechanism uses an `AsyncLock` per session to ensure messages are applied sequentially even if multiple batches arrive concurrently from WebSocket pushes and REST fetches [packages/happy-app/sources/sync/sync.ts:276]().

Sources: [packages/happy-app/sources/sync/sync.ts:240-305](), [packages/happy-app/sources/sync/storage.ts:483-559]()

---

## Outbox (Sending Messages)

`sendMessage(sessionId, text)` is the public API for sending a user message from the UI [packages/happy-app/sources/sync/sync.ts:441]().

**Outbox flow:**

```mermaid
sequenceDiagram
    participant "UI" as UI
    participant "Sync" as Sync
    participant "pendingOutbox" as OB
    participant "sendSync" as SS
    participant "Server" as SRV
    participant "storage" as Store

    UI->>Sync: sendMessage(sessionId, text)
    Sync->>Sync: encrypt content (SessionEncryption.encryptRawRecord)
    Sync->>Store: enqueueMessages (optimistic local insert)
    Sync->>OB: push {localId, encryptedContent}
    Sync->>SS: invalidate()
    SS->>Sync: flushOutbox()
    Sync->>SRV: POST /v3/sessions/{id}/messages
    SRV-->>Sync: {messages: [{id, seq, localId}]}
```

The message is inserted optimistically into the local store before the network request completes, using a `localId` generated via `randomUUID()` [packages/happy-app/sources/sync/sync.ts:450]().

Sources: [packages/happy-app/sources/sync/sync.ts:441-518]()

---

## Zustand `storage` Store

The `storage` store is the single source of truth for all UI state in the app [packages/happy-app/sources/sync/storage.ts:72]().

**StorageState shape:**

| Field | Type | Description |
| :--- | :--- | :--- |
| `sessions` | `Record<string, Session>` | All sessions keyed by ID |
| `sessionMessages` | `Record<string, SessionMessages>` | Per-session messages + reducer state |
| `machines` | `Record<string, Machine>` | All machines keyed by ID |
| `artifacts` | `Record<string, DecryptedArtifact>` | Artifacts keyed by ID |
| `settings` | `Settings` | Synced user settings |
| `localSettings` | `LocalSettings` | Device-local settings |
| `purchases` | `Purchases` | RevenueCat purchase state |
| `profile` | `Profile` | User backend profile |
| `isDataReady` | `boolean` | True after first sessions + machines load |

Sources: [packages/happy-app/sources/sync/storage.ts:72-149]()

---

## Persistence Layer (MMKV)

Certain state is persisted locally via `react-native-mmkv` so it survives app restarts [packages/happy-app/sources/sync/persistence.ts:8]().

**MMKV keys and their content:**

| MMKV Key | Load Function | Content |
| :--- | :--- | :--- |
| `'settings'` | `loadSettings()` | `{ settings: Settings, version: number }` |
| `'local-settings'` | `loadLocalSettings()` | `LocalSettings` |
| `'pending-settings'` | `loadPendingSettings()` | `Partial<Settings>` (unsynced changes) |
| `'purchases'` | `loadPurchases()` | `Purchases` |
| `'new-session-draft-v1'` | `loadNewSessionDraft()` | `NewSessionDraft` |

Sources: [packages/happy-app/sources/sync/persistence.ts:1-178]()

---

## Summary Diagram: Full Data Flow

```mermaid
flowchart LR
    SRV["happy-server"]
    WS["WebSocket\n(apiSocket.ts)"]
    HTTP["REST API\n(fetch)"]
    
    subgraph "Sync Class"
        IS_sess["sessionsSync"]
        IS_msg["messagesSync"]
        IS_set["settingsSync"]
        IS_send["sendSync"]
        ENC["Encryption.ts"]
        OB["pendingOutbox"]
    end

    subgraph "Zustand Store"
        ST_sess["sessions"]
        ST_msg["sessionMessages"]
        ST_set["settings"]
        ST_mach["machines"]
    end

    subgraph "MMKV Persistence"
        P_set["'settings'"]
        P_pur["'purchases'"]
        P_dr["'new-session-draft-v1'"]
    end

    SRV --> WS
    WS -->|"rpc-call"| IS_sess
    IS_sess -->|"GET /v1/sessions"| HTTP
    IS_msg -->|"GET /v3/sessions/{id}/messages"| HTTP
    
    HTTP --> ENC
    ENC --> ST_sess
    ENC --> ST_msg
    HTTP --> ST_set
    
    ST_set --> P_set
    ST_sess --> P_dr

    OB --> IS_send
    IS_send -->|"POST /v3/sessions/{id}/messages"| SRV
```

Sources: [packages/happy-app/sources/sync/sync.ts:79-224](), [packages/happy-app/sources/sync/storage.ts:247-471](), [packages/happy-app/sources/sync/persistence.ts:1-229]()

---

# Page: Message Processing

# Message Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/happy-app/app.config.js](packages/happy-app/app.config.js)
- [packages/happy-app/sources/components/tools/knownTools.tsx](packages/happy-app/sources/components/tools/knownTools.tsx)
- [packages/happy-app/sources/realtime/RealtimeProvider.tsx](packages/happy-app/sources/realtime/RealtimeProvider.tsx)
- [packages/happy-app/sources/realtime/RealtimeProvider.web.tsx](packages/happy-app/sources/realtime/RealtimeProvider.web.tsx)
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx](packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx)
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx](packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx)
- [packages/happy-app/sources/realtime/types.ts](packages/happy-app/sources/realtime/types.ts)
- [packages/happy-app/sources/sync/reducer/reducer.spec.ts](packages/happy-app/sources/sync/reducer/reducer.spec.ts)
- [packages/happy-app/sources/sync/reducer/reducer.ts](packages/happy-app/sources/sync/reducer/reducer.ts)
- [packages/happy-app/sources/sync/reducer/reducerTracer.spec.ts](packages/happy-app/sources/sync/reducer/reducerTracer.spec.ts)
- [packages/happy-app/sources/sync/reducer/reducerTracer.ts](packages/happy-app/sources/sync/reducer/reducerTracer.ts)
- [packages/happy-app/sources/sync/storage.ts](packages/happy-app/sources/sync/storage.ts)
- [packages/happy-cli/src/claude/utils/sessionProtocolMapper.test.ts](packages/happy-cli/src/claude/utils/sessionProtocolMapper.test.ts)
- [packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts](packages/happy-cli/src/claude/utils/sessionProtocolMapper.ts)
- [patches/fix-livekit-room-reuse.cjs](patches/fix-livekit-room-reuse.cjs)
- [patches/fix-pglite-prisma-bytes.cjs](patches/fix-pglite-prisma-bytes.cjs)
- [scripts/postinstall.cjs](scripts/postinstall.cjs)

</details>



This document describes how the Happy mobile and web app receives, decrypts, validates, normalizes, and processes messages from the server to update the UI. This covers the message flow from the Socket.IO connection through to the Zustand store updates that drive React component re-renders.

---

## Message Reception Pipeline

The app receives encrypted messages via two paths:

1.  **Real-time path**: Socket.IO `update` events deliver new messages as they arrive.
2.  **Catch-up path**: HTTP `GET /v3/sessions/:id/messages` fetches missed messages after reconnection.

Both paths converge at the same decryption and normalization pipeline before being queued for processing.

### Real-Time Reception via Socket.IO

```mermaid
graph TB
    Server["happy-server<br/>Socket.IO Broadcast"]
    Socket["apiSocket.on('update')"]
    FastPath["Fast-Path Check<br/>seq validation"]
    Decrypt["decrypt()<br/>AES-256-GCM or TweetNaCl"]
    Route["routeIncomingMessage()"]
    Queue["Message Queue<br/>sessionMessageQueue"]
    
    Server -->|"update event"| Socket
    Socket --> FastPath
    FastPath -->|"seq match"| Decrypt
    FastPath -->|"seq mismatch"| CatchUp["Invalidate receiveSync<br/>trigger fetchMessages()"]
    Decrypt --> Route
    Route --> Queue
    
    style Decrypt fill:#f0f0f0
    style Queue fill:#f0f0f0
```

The `update` event handler performs a **fast-path optimization**: if the incoming message sequence number (`seq`) is exactly `lastSeq + 1`, it decrypts and routes the message immediately [packages/happy-app/sources/sync/sync.ts:182-195](). Otherwise, it triggers a catch-up sync to fetch any missing messages.

**Sources:**
- [packages/happy-app/sources/sync/sync.ts:173-215]()

---

## Decryption and Normalization

Messages arrive encrypted with either the `dataKey` (AES-256-GCM) or `legacy` (TweetNaCl secretbox) variant. The `EncryptionCache` maintains decrypted session keys in memory.

### Schema Validation via RawRecordSchema

After decryption, raw message bodies are validated and normalized using Zod schemas. The `RawRecordSchema` is a discriminated union that accepts multiple message roles and types [packages/happy-app/sources/sync/typesRaw.ts:433-458]().

A critical preprocessing step in `RawRecordSchema` normalizes hyphenated types (used by some agent backends) to canonical underscore types used throughout the app [packages/happy-app/sources/sync/typesRaw.ts:385-431]():

| Input Type | Output Type | Field Mapping |
| :--- | :--- | :--- |
| `tool-call` | `tool_use` | `callId` → `id` |
| `tool-call-result` | `tool_result` | `callId` → `tool_use_id` |

**Sources:**
- [packages/happy-app/sources/sync/typesRaw.ts:385-458]()
- [packages/happy-app/sources/sync/typesRaw.ts:179-256]()

---

## Message Reducer Architecture

The core of the processing logic resides in the `reducer.ts`. This engine transforms `NormalizedMessage` objects into structured, deduplicated message history for the UI [packages/happy-app/sources/sync/reducer/reducer.ts:4-7]().

### Processing Phases

The reducer processes messages in specific phases to handle dependencies between text, tool calls, and permissions:

1.  **Phase 0 (Permissions)**: Processes pending and completed permission requests from `AgentState` [packages/happy-app/sources/sync/reducer/reducer.ts:36-40]().
2.  **Phase 0.5 (Events)**: Parses messages to check if they should be converted to events (e.g., user commands) [packages/happy-app/sources/sync/reducer/reducer.ts:42-46]().
3.  **Phase 1 (User/Text)**: Processes user messages and agent text with deduplication [packages/happy-app/sources/sync/reducer/reducer.ts:48-52]().
4.  **Phase 2 (Tool Calls)**: Matches incoming tool calls from agents to existing permission messages [packages/happy-app/sources/sync/reducer/reducer.ts:53-58]().
5.  **Phase 4 (Sidechains)**: Handles nested conversation branches linked to parent tools [packages/happy-app/sources/sync/reducer/reducer.ts:64-68]().

### Permission Matching Algorithm

When a tool call arrives, the reducer matches it to a permission by checking for an approved status, matching tool name, and deep equality of arguments [packages/happy-app/sources/sync/reducer/reducer.ts:88-96](). This ensures that the UI correctly transitions a "Requesting Permission" UI state into a "Running Tool" state without duplicating the entry.

**Sources:**
- [packages/happy-app/sources/sync/reducer/reducer.ts:32-72]()
- [packages/happy-app/sources/sync/reducer/reducer.ts:86-97]()

---

## UI State Synchronization

The results of the reducer are stored in the Zustand `storage` store.

### Storage and Session Data

The `storage.ts` file manages the `sessionMessages` record, which maps session IDs to their respective `Message[]` arrays and `ReducerState` [packages/happy-app/sources/sync/storage.ts:64-69]().

```mermaid
graph TD
    Sync["Sync Class"]
    Reducer["reducer.ts<br/>(reducer function)"]
    Storage["storage.ts<br/>(Zustand Store)"]
    UI["React Components<br/>(useShallow)"]

    Sync -->|"applyMessages()"| Storage
    Storage -->|"calls"| Reducer
    Reducer -->|"returns new messages"| Storage
    Storage -->|"reactive update"| UI
```

### Session Online State

The UI derives the session state (e.g., `thinking`, `waiting`, `permission_required`) by checking the `active` flag and the `agentState` for pending requests [packages/happy-app/sources/sync/storage.ts:94-108]().

**Sources:**
- [packages/happy-app/sources/sync/storage.ts:64-108]()
- [packages/happy-app/sources/sync/storage.ts:144-150]()

---

## Real-time Voice Integration

Happy supports real-time voice processing via ElevenLabs. The `RealtimeVoiceSession` (and its web variant) manages the lifecycle of these sessions [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:19-21]().

### VAD and Mode Switching

The system uses Voice Activity Detection (VAD) to switch between `user-speaking`, `agent-speaking`, and `idle` modes. Agent speech takes priority; if the agent is speaking, the mode is locked to `agent-speaking` [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:140-150]().

```mermaid
graph LR
    VAD["onVadScore"]
    Mode["onModeChange<br/>(ElevenLabs)"]
    Store["Storage State<br/>realtimeMode"]

    VAD -->|"score > 0.5"| Store
    Mode -->|"speaking"| Store
```

**Sources:**
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:137-171]()
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx:141-173]()
- [packages/happy-app/sources/realtime/types.ts:18-20]()

### Tool Execution in Voice Sessions

Voice sessions can trigger client-side tools. The `realtimeClientTools` are registered during session initialization to allow the AI to perform actions like searching or executing code while in a voice call [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:109-111]().

**Sources:**
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:109-111]()
- [packages/happy-app/sources/components/tools/knownTools.tsx:57-60]()

---

# Page: Voice & Realtime Features

# Voice & Realtime Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/paid-voice.md](docs/paid-voice.md)
- [docs/user-identity.md](docs/user-identity.md)
- [packages/happy-app/app.config.js](packages/happy-app/app.config.js)
- [packages/happy-app/sources/app/(app)/settings/voice.tsx](packages/happy-app/sources/app/(app)/settings/voice.tsx)
- [packages/happy-app/sources/app/_layout.tsx](packages/happy-app/sources/app/_layout.tsx)
- [packages/happy-app/sources/realtime/RealtimeProvider.tsx](packages/happy-app/sources/realtime/RealtimeProvider.tsx)
- [packages/happy-app/sources/realtime/RealtimeProvider.web.tsx](packages/happy-app/sources/realtime/RealtimeProvider.web.tsx)
- [packages/happy-app/sources/realtime/RealtimeSession.ts](packages/happy-app/sources/realtime/RealtimeSession.ts)
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx](packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx)
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx](packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx)
- [packages/happy-app/sources/realtime/types.ts](packages/happy-app/sources/realtime/types.ts)
- [packages/happy-app/sources/realtime/voiceExperiment.ts](packages/happy-app/sources/realtime/voiceExperiment.ts)
- [packages/happy-app/sources/sync/apiVoice.ts](packages/happy-app/sources/sync/apiVoice.ts)
- [packages/happy-app/sources/sync/localSettings.ts](packages/happy-app/sources/sync/localSettings.ts)
- [packages/happy-app/sources/sync/storage.ts](packages/happy-app/sources/sync/storage.ts)
- [packages/happy-server/.env.dev](packages/happy-server/.env.dev)
- [packages/happy-server/prisma/migrations/20260407053500_add_voice_conversation/migration.sql](packages/happy-server/prisma/migrations/20260407053500_add_voice_conversation/migration.sql)
- [packages/happy-server/prisma/schema.prisma](packages/happy-server/prisma/schema.prisma)
- [packages/happy-server/sources/app/api/routes/voiceRoutes.ts](packages/happy-server/sources/app/api/routes/voiceRoutes.ts)
- [packages/happy-wire/src/index.ts](packages/happy-wire/src/index.ts)
- [packages/happy-wire/src/voice.ts](packages/happy-wire/src/voice.ts)
- [patches/fix-livekit-room-reuse.cjs](patches/fix-livekit-room-reuse.cjs)
- [patches/fix-pglite-prisma-bytes.cjs](patches/fix-pglite-prisma-bytes.cjs)
- [scripts/postinstall.cjs](scripts/postinstall.cjs)

</details>



The Happy platform integrates high-fidelity voice interaction using ElevenLabs Conversational AI. This feature allows users to interact with AI agents through natural speech, utilizing a Voice Activity Detection (VAD) pipeline to manage turn-taking and a WebRTC-based transport for low-latency audio.

## Overview & Data Flow

The voice system operates by bridging the mobile/web application with ElevenLabs via the `happy-server`. The server acts as a gatekeeper, verifying user entitlements and usage limits before issuing a temporary WebRTC token.

### Realtime Voice Data Flow
Title: Realtime Voice Architecture
```mermaid
graph TD
    subgraph "Client (happy-app)"
        A["RealtimeVoiceSession (UI)"] -- "calls" --> B["RealtimeSession.ts"]
        B -- "fetchVoiceCredentials" --> C["apiVoice.ts"]
        B -- "startSession" --> D["RealtimeVoiceSessionImpl"]
        D -- "useConversation" --> E["ElevenLabs SDK"]
    end

    subgraph "Backend (happy-server)"
        F["voiceRoutes.ts"] -- "deriveElevenUserId" --> G["User Identity"]
        F -- "getVoiceUsage" --> H["ElevenLabs API"]
        F -- "checkSub" --> I["RevenueCat"]
        F -- "mint token" --> J["ElevenLabs ConvAI"]
    end

    C -- "POST /v1/voice/conversations" --> F
    E -- "WebRTC Audio/VAD" --> J
    J -- "Tools/Context" --> E
```
Sources: [packages/happy-app/sources/realtime/RealtimeSession.ts:28-157](), [packages/happy-server/sources/app/api/routes/voiceRoutes.ts:85-180](), [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:19-106]()

## RealtimeSession Lifecycle

The lifecycle of a voice session is managed by `RealtimeSession.ts`. It handles permission requests, credential fetching, and experiment/upsell logic.

1.  **Initiation**: `startRealtimeSession(sessionId)` is called [packages/happy-app/sources/realtime/RealtimeSession.ts:28]().
2.  **Permissions**: The system requests microphone access using `requestMicrophonePermission()` [packages/happy-app/sources/realtime/RealtimeSession.ts:42]().
3.  **Authentication**: It retrieves credentials from `TokenStorage` and calls the backend [packages/happy-app/sources/realtime/RealtimeSession.ts:66-73]().
4.  **Gating**: The server checks usage limits (e.g., `VOICE_FREE_LIMIT_SECONDS` = 1200s) and subscription status via RevenueCat [packages/happy-server/sources/app/api/routes/voiceRoutes.ts:7-152]().
5.  **Activation**: If allowed, the ElevenLabs SDK `startSession` is invoked with a `conversationToken` or a direct `agentId` (bypass mode) [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:57]().
6.  **Termination**: `stopRealtimeSession()` triggers the SDK `endSession()` and resets global UI state to `disconnected` [packages/happy-app/sources/realtime/RealtimeSession.ts:159-174]().

Sources: [packages/happy-app/sources/realtime/RealtimeSession.ts:28-174](), [packages/happy-server/sources/app/api/routes/voiceRoutes.ts:7-152]()

## VAD & State Management

The system tracks three primary realtime modes in the `storage` state: `idle`, `agent-speaking`, and `user-speaking` [packages/happy-app/sources/sync/storage.ts:162]().

### VAD Pipeline
The Voice Activity Detection (VAD) logic ensures the UI responds immediately to user speech while avoiding "flickering" through a debounce mechanism.

*   **Thresholds**: `VAD_THRESHOLD` is set to `0.5`, and `VAD_SILENCE_MS` is `300` [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:13-14]().
*   **Priority**: Agent speaking always takes priority. If `agentIsSpeaking` is true, VAD scores are ignored [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:153]().
*   **Transitions**:
    *   `onModeChange`: Updates `agentIsSpeaking` and sets state to `agent-speaking` [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:141-150]().
    *   `onVadScore`: If the score exceeds the threshold, it sets `user-speaking` immediately. If it falls below, it starts a `vadSilenceTimer` before returning to `idle` [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:151-171]().

Sources: [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:13-171](), [packages/happy-app/sources/sync/storage.ts:162]()

## Platform Implementations

Happy uses platform-specific implementations for voice to leverage native capabilities on iOS/Android while maintaining web compatibility.

| Feature | Native (`RealtimeVoiceSession.tsx`) | Web (`RealtimeVoiceSession.web.tsx`) |
| :--- | :--- | :--- |
| **SDK** | `@elevenlabs/react-native` | `@elevenlabs/react` |
| **Permissions** | `requestMicrophonePermission()` (custom) | `navigator.mediaDevices.getUserMedia` |
| **Provider** | `ElevenLabsProvider` (Native) | `ElevenLabsProvider` (Web) |
| **Transport** | WebRTC (LiveKit via Native modules) | WebRTC (Browser standard) |

### LiveKit Patching
Due to specific incompatibilities between ElevenLabs and LiveKit, a post-install patch `fix-livekit-room-reuse.cjs` is applied to:
1.  Force `singlePeerConnection: false` to skip the unsupported `/rtc/v1` path on ElevenLabs servers [patches/fix-livekit-room-reuse.cjs:80-121]().
2.  Add `token` to the dependency array of `useLiveKitRoom` to prevent stale Room instance reuse [patches/fix-livekit-room-reuse.cjs:18-77]().

Sources: [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:2](), [packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx:2](), [patches/fix-livekit-room-reuse.cjs:1-126]()

## Voice Routing & Context

Voice sessions are associated with specific Happy sessions via `sessionId`. This allows the AI to access the current conversation history and tools.

*   **Dynamic Variables**: The `sessionId` and `initialContext` are passed as dynamic variables to the ElevenLabs agent [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:44-47]().
*   **System Prompts**: Prompts are dynamically built using `buildVoiceSystemPrompt`, which can include onboarding instructions or upsell messaging based on the user's `voiceMessageCount` [packages/happy-app/sources/realtime/RealtimeSession.ts:119-124]().
*   **Client Tools**: The `realtimeClientTools` object defines functions that the voice agent can call on the client side [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:110]().

Sources: [packages/happy-app/sources/realtime/RealtimeSession.ts:119-139](), [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:38-55]()

## Usage & Entitlements

The server enforces a multi-tier usage model:
*   **Free Tier**: Limited to `VOICE_FREE_LIMIT_SECONDS` (20 minutes) per 30 days [packages/happy-server/sources/app/api/routes/voiceRoutes.ts:7]().
*   **Subscribed (Pro)**: Extends limits but still subject to a `VOICE_HARD_LIMIT_SECONDS` (5 hours) to prevent abuse [packages/happy-server/sources/app/api/routes/voiceRoutes.ts:8-137]().
*   **User Identity**: User IDs are hashed using `deriveElevenUserId` with a `HANDY_MASTER_SECRET` to maintain privacy while tracking usage on the ElevenLabs side [packages/happy-server/sources/app/api/routes/voiceRoutes.ts:12-22]().

Sources: [packages/happy-server/sources/app/api/routes/voiceRoutes.ts:7-137]()

---

# Page: Server (happy-server)

# Server (happy-server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/portable-binary.md](docs/plans/portable-binary.md)
- [packages/happy-server/.gitignore](packages/happy-server/.gitignore)
- [packages/happy-server/CLAUDE.md](packages/happy-server/CLAUDE.md)
- [packages/happy-server/README.md](packages/happy-server/README.md)
- [packages/happy-server/package.json](packages/happy-server/package.json)
- [packages/happy-server/sources/app/api/api.ts](packages/happy-server/sources/app/api/api.ts)
- [packages/happy-server/sources/app/api/socket.ts](packages/happy-server/sources/app/api/socket.ts)
- [packages/happy-server/sources/app/api/socket/artifactUpdateHandler.ts](packages/happy-server/sources/app/api/socket/artifactUpdateHandler.ts)
- [packages/happy-server/sources/app/api/socket/machineUpdateHandler.ts](packages/happy-server/sources/app/api/socket/machineUpdateHandler.ts)
- [packages/happy-server/sources/app/api/socket/rpcHandler.ts](packages/happy-server/sources/app/api/socket/rpcHandler.ts)
- [packages/happy-server/sources/app/api/socket/sessionUpdateHandler.ts](packages/happy-server/sources/app/api/socket/sessionUpdateHandler.ts)
- [packages/happy-server/sources/app/api/utils/enableMonitoring.ts](packages/happy-server/sources/app/api/utils/enableMonitoring.ts)
- [packages/happy-server/sources/app/events/eventRouter.ts](packages/happy-server/sources/app/events/eventRouter.ts)
- [packages/happy-server/sources/app/monitoring/metrics2.ts](packages/happy-server/sources/app/monitoring/metrics2.ts)
- [packages/happy-server/sources/main.ts](packages/happy-server/sources/main.ts)
- [packages/happy-server/sources/standalone.ts](packages/happy-server/sources/standalone.ts)
- [packages/happy-server/sources/storage/db.ts](packages/happy-server/sources/storage/db.ts)
- [packages/happy-server/sources/storage/files.ts](packages/happy-server/sources/storage/files.ts)
- [packages/happy-server/sources/storage/pgliteLoader.ts](packages/happy-server/sources/storage/pgliteLoader.ts)

</details>



The `happy-server` package is the backend service providing encrypted session storage, real-time message synchronization, and infrastructure for Happy clients. It is built on **Fastify** [packages/happy-server/package.json:53]() and **Socket.IO** [packages/happy-server/package.json:68](), utilizing a zero-knowledge architecture where all sensitive data is encrypted client-side.

For implementation details on specific deployment scenarios, see:
- [Deployment Architecture](#8.1) — Overview of standalone vs distributed models.
- [Standalone Server](#8.2) — Embedded PGlite and local storage.
- [Distributed Deployment](#8.3) — External PostgreSQL and horizontal scaling.
- [Web Application Deployment](#8.4) — Expo web export and Nginx.

---

## Core Architecture

The server acts as a relay and persistent store for encrypted blobs. It does not possess the keys to decrypt session content, ensuring user privacy.

### System Connectivity
The following diagram maps high-level system components to their specific code entities within the `happy-server` package.

```mermaid
graph TB
    subgraph "API Layer"
        Fastify["Fastify Instance<br/>sources/app/api/api.ts"]
        SocketServer["Socket.IO Server<br/>sources/app/api/socket.ts"]
    end
    
    subgraph "Event Routing"
        EventRouter["EventRouter Class<br/>sources/app/events/eventRouter.ts"]
        RPC["rpcHandler<br/>sources/app/api/socket/rpcHandler.ts"]
    end
    
    subgraph "Storage Layer"
        Prisma["PrismaClient<br/>sources/storage/db.ts"]
        FileStore["File Storage<br/>sources/storage/files.ts"]
    end

    SocketServer --> EventRouter
    SocketServer --> RPC
    EventRouter --> Prisma
    Fastify --> Prisma
    Fastify --> FileStore
```
**Sources:** [packages/happy-server/sources/app/api/socket.ts:18-19](), [packages/happy-server/sources/app/events/eventRouter.ts:207-214](), [packages/happy-server/sources/storage/db.ts:39-57](), [packages/happy-server/sources/storage/files.ts:5-14]()

---

## Real-time Communication

The server uses Socket.IO for real-time updates. It supports three connection scopes: `user-scoped`, `session-scoped`, and `machine-scoped` [packages/happy-server/sources/app/events/eventRouter.ts:10-30]().

### Event Flow & RPC
The server facilitates Remote Procedure Calls (RPC) between clients (e.g., a mobile app calling a command on a remote CLI daemon).

```mermaid
sequenceDiagram
    participant Client as "User Client (App)"
    participant Server as "happy-server (Socket.IO)"
    participant Daemon as "Machine Daemon (CLI)"

    Daemon->>Server: emit('rpc-register', {method: 'bash'})
    Note over Server: Joins room 'rpc:userId:bash'
    
    Client->>Server: emit('rpc-call', {method: 'bash', params})
    Server->>Server: fetchSockets('rpc:userId:bash')
    Server->>Daemon: emit('rpc-call', request)
    Daemon-->>Server: callback(response)
    Server-->>Client: callback(response)
```
**Sources:** [packages/happy-server/sources/app/api/socket/rpcHandler.ts:130-138](), [packages/happy-server/sources/app/api/socket/rpcHandler.ts:160-200]()

---

## Storage & Database

Happy supports two database providers configured via the `DB_PROVIDER` environment variable [packages/happy-server/sources/storage/db.ts:40]().

### Database Providers
| Provider | Implementation | Use Case |
|----------|----------------|----------|
| `pglite` | [PGlite](https://pglite.dev/) (WASM) | Standalone/Portable deployments with zero external dependencies. |
| `postgres` | Standard PostgreSQL | Distributed/Production deployments requiring high availability. |

The `standalone.ts` entry point includes a custom migration engine that applies Prisma SQL migrations to the PGlite instance manually [packages/happy-server/sources/standalone.ts:27-108]().

### File Storage
Files (artifacts, photos) are stored either in a local directory (`DATA_DIR/files`) or an S3-compatible bucket [packages/happy-server/sources/storage/files.ts:5-7]().
- **Local:** Default when `S3_HOST` is not provided.
- **S3:** Enabled via `S3_HOST`, `S3_ACCESS_KEY`, and `S3_SECRET_KEY` [packages/happy-server/sources/storage/files.ts:15-30]().

**Sources:** [packages/happy-server/sources/storage/db.ts:39-54](), [packages/happy-server/sources/storage/files.ts:34-48]()

---

## Monitoring & Metrics

The server exports Prometheus metrics via `prom-client` [packages/happy-server/package.json:64]().

- **HTTP Metrics:** Tracks request counts and duration [packages/happy-server/sources/app/api/utils/enableMonitoring.ts:12-25]().
- **WebSocket Metrics:** Tracks active connections and event frequency [packages/happy-server/sources/app/monitoring/metrics2.ts:42-80]().
- **Database Metrics:** Periodically counts records in key tables (`accounts`, `sessions`, `messages`, `machines`) [packages/happy-server/sources/app/monitoring/metrics2.ts:106-120]().
- **Redis Metrics:** In distributed mode, tracks lag in the Socket.IO Redis streams adapter [packages/happy-server/sources/app/api/socket.ts:64-72]().

**Sources:** [packages/happy-server/sources/app/monitoring/metrics2.ts:1-139](), [packages/happy-server/sources/app/api/utils/enableMonitoring.ts:6-46]()

---

## Deployment & Scripts

The `package.json` defines several entry points for different environments:

- `npm run dev`: Starts the server with `tsx` and local environment files [packages/happy-server/package.json:15]().
- `npm run standalone`: Runs the server using the PGlite provider [packages/happy-server/package.json:13]().
- `npm run build:standalone`: Compiles a portable binary using Bun, bundling WASM assets and migrations [packages/happy-server/package.json:11]().

For detailed deployment guides, see [Standalone Server](#8.2) and [Distributed Deployment](#8.3).

---

# Page: Deployment Architecture

# Deployment Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.server](Dockerfile.server)
- [Dockerfile.webapp](Dockerfile.webapp)
- [docs/plans/portable-binary.md](docs/plans/portable-binary.md)
- [packages/happy-server/.gitignore](packages/happy-server/.gitignore)
- [packages/happy-server/CLAUDE.md](packages/happy-server/CLAUDE.md)
- [packages/happy-server/README.md](packages/happy-server/README.md)
- [packages/happy-server/sources/app/api/api.ts](packages/happy-server/sources/app/api/api.ts)
- [packages/happy-server/sources/main.ts](packages/happy-server/sources/main.ts)
- [packages/happy-server/sources/standalone.ts](packages/happy-server/sources/standalone.ts)
- [packages/happy-server/sources/storage/db.ts](packages/happy-server/sources/storage/db.ts)
- [packages/happy-server/sources/storage/files.ts](packages/happy-server/sources/storage/files.ts)
- [packages/happy-server/sources/storage/pgliteLoader.ts](packages/happy-server/sources/storage/pgliteLoader.ts)

</details>



This document describes the deployment architecture for the Happy system, covering the three primary deployment models: **standalone server**, **distributed server**, and **web application**. Each model uses multi-stage Docker builds optimized for different production scenarios.

---

## Overview

The Happy system supports three distinct deployment configurations. The choice between standalone and distributed models depends on the scale of the deployment and the available infrastructure.

| Deployment Model | Use Case | Database | File Storage | Container Count |
|-----------------|----------|----------|--------------|-----------------|
| **Standalone Server** | Single-container, local dev, or low-resource VPS | PGlite (embedded) | Local Filesystem | 1 |
| **Distributed Server** | Production deployments requiring horizontal scaling | External PostgreSQL | S3/MinIO | 1+ (scalable) |
| **Web Application** | Static web client for browser access | None (stateless) | N/A | 1+ (scalable) |

### Architecture Diagram

```mermaid
graph TB
    subgraph Standalone["Standalone Server (Dockerfile)"]
        StandaloneContainer["node:20-slim Container"]
        StandaloneContainer --> PGlite["PGlite Loader<br/>(pgliteLoader.ts)"]
        StandaloneContainer --> LocalFS["Local Filesystem<br/>(storage/files.ts)"]
        StandaloneCmd["CMD: standalone.ts<br/>migrate && serve"]
        StandaloneContainer --> StandaloneCmd
    end
    
    subgraph Distributed["Distributed Server (Dockerfile.server)"]
        DistContainer["node:20 Container"]
        DistContainer --> ExtDB[("External PostgreSQL<br/>via PrismaClient")]
        DistContainer --> S3["S3/MinIO Client<br/>(storage/files.ts)"]
        DistCmd["CMD: pnpm start"]
        DistContainer --> DistCmd
    end
    
    subgraph WebApp["Web Application (Dockerfile.webapp)"]
        WebContainer["nginx:alpine Container"]
        WebContainer --> StaticFiles["Expo Export Output<br/>(/usr/share/nginx/html)"]
        WebNginx["Nginx SPA Routing"]
        WebContainer --> WebNginx
    end
    
    Client[("Clients<br/>CLI, Agent, App")] -.->|HTTP/WS| StandaloneContainer
    Client -.->|HTTP/WS| DistContainer
    Client -.->|HTTP| WebContainer
```

**Sources:** [Dockerfile:1-61](), [Dockerfile.server:1-60](), [Dockerfile.webapp:1-101](), [packages/happy-server/sources/storage/files.ts:5-30]()

---

## Multi-Stage Docker Build Process

All three deployment models use multi-stage Docker builds to optimize image size and build efficiency. The build process follows a consistent pattern across deployment types.

### Build Stage Flow

```mermaid
graph LR
    subgraph Stage1["Stage 1: deps"]
        BaseImage["node:20"]
        BaseImage --> PnpmSetup["corepack enable pnpm"]
        PnpmSetup --> CopyPackageJson["COPY package.json,<br/>pnpm-lock.yaml"]
        CopyPackageJson --> CopyPostinstall["COPY patches, prisma,<br/>scripts, tools"]
        CopyPostinstall --> PnpmInstall["pnpm install<br/>SKIP_HAPPY_WIRE_BUILD=1"]
    end
    
    subgraph Stage2["Stage 2: builder"]
        FromDeps["FROM deps"]
        FromDeps --> CopySource["COPY packages/<br/>happy-wire,<br/>happy-server or happy-app"]
        CopySource --> BuildWire["pnpm --filter<br/>@slopus/happy-wire build"]
        BuildWire --> BuildTarget["Build target package"]
    end
    
    subgraph Stage3["Stage 3: runner"]
        RuntimeImage["Runtime Base Image"]
        RuntimeImage --> CopyArtifacts["COPY --from=builder"]
        CopyArtifacts --> SetEnv["Set ENV variables"]
        SetEnv --> Cmd["CMD start command"]
    end
    
    Stage1 --> Stage2
    Stage2 --> Stage3
```

**Sources:** [Dockerfile:4-61](), [Dockerfile.server:2-60](), [Dockerfile.webapp:2-101]()

---

## Standalone Deployment

The standalone model is designed for portability and zero external dependencies. It utilizes `PGlite` (an embedded WASM version of PostgreSQL) and the local filesystem for storage.

### Data Persistence and Database
The standalone server uses `standalone.ts` as its entry point. It manages database migrations manually by reading SQL files from the Prisma migrations directory and executing them against the PGlite instance.

- **Implementation**: `packages/happy-server/sources/standalone.ts` handles the `migrate` and `serve` commands [packages/happy-server/sources/standalone.ts:122-151]().
- **Database Loader**: `createPGlite` in `pgliteLoader.ts` attempts to find and load the `pglite.wasm` and `pglite.data` files [packages/happy-server/sources/storage/pgliteLoader.ts:36-42]().
- **Storage**: When `S3_HOST` is not set, `storage/files.ts` defaults to `useLocalStorage`, saving files to `DATA_DIR/files` [packages/happy-server/sources/storage/files.ts:5-7]().

### Standalone Runtime Command
```bash
# Migration and Server start
tsx sources/standalone.ts migrate && exec tsx sources/standalone.ts serve
```
**Sources:** [Dockerfile:61](), [packages/happy-server/sources/standalone.ts:27-117]()

---

## Distributed Deployment

The distributed model is intended for production environments where horizontal scaling and high availability are required.

- **Database**: Connects to an external PostgreSQL instance via `DATABASE_URL` using the standard Prisma client [packages/happy-server/sources/storage/db.ts:54]().
- **File Storage**: Uses a MinIO/S3 client for object storage when `S3_HOST` is configured [packages/happy-server/sources/storage/files.ts:15-30]().
- **Pub/Sub**: Redis can be utilized for cross-process communication (Socket.IO adapter) and event bus synchronization, though it is optional [packages/happy-server/sources/standalone.ts:146]().

**Sources:** [Dockerfile.server:39-60](), [packages/happy-server/sources/storage/db.ts:40-54]()

---

## Web Application Deployment

The web application is built using Expo and served via Nginx. The Dockerfile for the web app includes a custom Nginx configuration to handle Single Page Application (SPA) routing.

### Nginx SPA Routing Implementation
The configuration ensures that all non-asset requests are redirected to `index.html`, allowing the React application to handle routing.

```nginx
location / {
    root   /usr/share/nginx/html;
    index  index.html index.htm;
    try_files $uri $uri.html $uri/index.html $uri/index.htm $uri/ /index.html /index.htm =404;
}
```

**Sources:** [Dockerfile.webapp:42-95]()

---

## Environment Configuration

### Server Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `DATA_DIR` | `./data` | Base directory for local storage and PGlite [packages/happy-server/sources/standalone.ts:24]() |
| `PGLITE_DIR` | `DATA_DIR/pglite` | Location of embedded DB files [packages/happy-server/sources/standalone.ts:25]() |
| `DB_PROVIDER` | `postgres` | Switch between `pglite` and `postgres` [packages/happy-server/sources/storage/db.ts:40]() |
| `HANDY_MASTER_SECRET` | Required | Master secret for auth and encryption [packages/happy-server/sources/standalone.ts:148]() |
| `S3_HOST` | Optional | If set, switches file storage to S3 mode [packages/happy-server/sources/storage/files.ts:5]() |

### Web App Build Arguments
- `POSTHOG_API_KEY`: Analytics integration [Dockerfile.webapp:35]().
- `REVENUE_CAT_STRIPE`: Payment processing integration [Dockerfile.webapp:36]().

---

## Deployment Entity Mapping

This diagram bridges the conceptual deployment models to the specific source files and logic that implement them.

```mermaid
graph TB
    subgraph Logic["Code Entity Space"]
        StandaloneTS["standalone.ts<br/>(CLI Entry)"]
        DBLogic["storage/db.ts<br/>(createClient)"]
        PGLiteLoader["pgliteLoader.ts<br/>(createPGlite)"]
        FileLogic["storage/files.ts<br/>(loadFiles)"]
    end

    subgraph Config["Deployment Space"]
        StandaloneEnv["DB_PROVIDER=pglite"]
        DistEnv["DATABASE_URL=postgres://..."]
    end

    StandaloneEnv --> DBLogic
    DistEnv --> DBLogic
    DBLogic -->|if pglite| PGLiteLoader
    StandaloneTS -->|migrate| PGLiteLoader
    StandaloneTS -->|serve| StandaloneEnv
    FileLogic -->|if !S3_HOST| LocalStorage["Local FS"]
```

**Sources:** [packages/happy-server/sources/standalone.ts:120-151](), [packages/happy-server/sources/storage/db.ts:39-55](), [packages/happy-server/sources/storage/files.ts:5-30]()

---

## Patch Management

The build process applies specific patches to ensure compatibility between PGlite, Prisma, and the JS environment. For example, `crypto.subtle.importKey` is patched in `standalone.ts` to normalize base64 to base64url for Ed25519 keys, which is required by certain runtimes like Bun [packages/happy-server/sources/standalone.ts:3-18]().

**Sources:** [packages/happy-server/sources/standalone.ts:3-18](), [Dockerfile:13-14]()

---

# Page: Standalone Server

# Standalone Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.server](Dockerfile.server)
- [Dockerfile.webapp](Dockerfile.webapp)
- [docs/plans/portable-binary.md](docs/plans/portable-binary.md)
- [packages/happy-server/.gitignore](packages/happy-server/.gitignore)
- [packages/happy-server/CLAUDE.md](packages/happy-server/CLAUDE.md)
- [packages/happy-server/README.md](packages/happy-server/README.md)
- [packages/happy-server/sources/app/api/api.ts](packages/happy-server/sources/app/api/api.ts)
- [packages/happy-server/sources/main.ts](packages/happy-server/sources/main.ts)
- [packages/happy-server/sources/standalone.ts](packages/happy-server/sources/standalone.ts)
- [packages/happy-server/sources/storage/db.ts](packages/happy-server/sources/storage/db.ts)
- [packages/happy-server/sources/storage/files.ts](packages/happy-server/sources/storage/files.ts)
- [packages/happy-server/sources/storage/pgliteLoader.ts](packages/happy-server/sources/storage/pgliteLoader.ts)

</details>



The standalone server is a self-contained deployment mode for `happy-server` that requires no external dependencies. It uses an embedded **PGlite** database and local filesystem storage, making it ideal for simple deployments, development environments, and single-container scenarios where horizontal scaling is not required.

For distributed production deployments with external PostgreSQL databases, see [Distributed Deployment](#8.3). For web application deployment, see [Web Application Deployment](#8.4).

## Overview

The standalone server is packaged as a multi-stage Docker image defined in `Dockerfile`. Unlike the distributed deployment mode, it:

- Uses **PGlite** (embedded Postgres) instead of an external database [Dockerfile:1-2]().
- Stores all data in a single local filesystem directory defined by `DATA_DIR` [Dockerfile:49]().
- Requires no Redis or external service dependencies [Dockerfile:2]().
- Exposes port **3005** [Dockerfile:57]().
- Orchestrates migrations and serving via the `standalone.ts` entry point [Dockerfile:61]().

**Sources:** [Dockerfile:1-61](), [packages/happy-server/sources/standalone.ts:1-151]()

## Docker Build Pipeline

The standalone server uses a three-stage build process to optimize for size and build speed.

### Pipeline Architecture

```mermaid
graph LR
    subgraph "Stage 1: deps"
        Base1["node:20"]
        Base1 --> InstallBuildTools["apt-get install<br/>python3, make, g++"]
        InstallBuildTools --> CopyManifests["Copy package.json<br/>pnpm-lock.yaml<br/>pnpm-workspace.yaml"]
        CopyManifests --> PnpmInstall["pnpm install<br/>--frozen-lockfile<br/>SKIP_HAPPY_WIRE_BUILD=1"]
    end
    
    subgraph "Stage 2: builder"
        PnpmInstall --> CopySource["Copy happy-wire<br/>happy-server source"]
        CopySource --> BuildWire["pnpm --filter<br/>@slopus/happy-wire build"]
        BuildWire --> BuildServer["pnpm --filter<br/>happy-server build"]
    end
    
    subgraph "Stage 3: runner"
        BuildServer --> SlimBase["node:20-slim"]
        SlimBase --> InstallFFmpeg["apt-get install ffmpeg, curl"]
        InstallFFmpeg --> CopyArtifacts["Copy node_modules<br/>happy-wire<br/>happy-server"]
        CopyArtifacts --> SetEnv["ENV NODE_ENV=production<br/>DATA_DIR=/data<br/>PGLITE_DIR=/data/pglite"]
        SetEnv --> ExposePort["EXPOSE 3005"]
        ExposePort --> VolumeMount["VOLUME /data"]
        VolumeMount --> CMD["CMD: migrate && serve"]
    end
```

**Sources:** [Dockerfile:1-62]()

### Stage 1: Dependency Installation
The `deps` stage installs system build tools and Node.js dependencies. It copies specific directories required for `postinstall` hooks, such as `patches/` and `prisma/` [Dockerfile:13-28](). The `SKIP_HAPPY_WIRE_BUILD=1` flag is used to prevent the postinstall script from attempting to build the `happy-wire` package before its source code is available [Dockerfile:30]().

### Stage 2: Source Compilation
The `builder` stage copies the actual source code for `happy-wire` and `happy-server` [Dockerfile:35-36](). It runs the build commands for these packages specifically using `pnpm --filter` [Dockerfile:38-39]().

### Stage 3: Runtime Image
The final `runner` stage uses `node:20-slim` to minimize the image footprint [Dockerfile:42](). It installs `ffmpeg` for media processing [Dockerfile:46](). It sets default paths for data persistence:
- `DATA_DIR`: `/data` [Dockerfile:49]()
- `PGLITE_DIR`: `/data/pglite` [Dockerfile:50]()

## Implementation: standalone.ts

The `standalone.ts` file serves as the unified entry point for the portable distribution. It handles two primary sub-commands: `migrate` and `serve` [packages/happy-server/sources/standalone.ts:123-134]().

### Command: migrate
The `migrate()` function manually manages database schema updates because standard Prisma CLI tools do not natively support the PGlite driver adapter during the migration phase [docs/plans/portable-binary.md:10]().

1.  **Initialize PGlite**: It creates a PGlite instance using `createPGlite(pgliteDir)` [packages/happy-server/sources/standalone.ts:31]().
2.  **Migration Tracking**: It creates a `_prisma_migrations` table to mirror standard Prisma behavior [packages/happy-server/sources/standalone.ts:34-43]().
3.  **SQL Execution**: It reads SQL files from `prisma/migrations/`, sorts them, and executes them against the PGlite instance [packages/happy-server/sources/standalone.ts:64-99]().

### Command: serve
The `serve()` function prepares the environment for the main application:
1.  Sets `DB_PROVIDER` to `"pglite"` [packages/happy-server/sources/standalone.ts:112]().
2.  Sets `PGLITE_DIR` [packages/happy-server/sources/standalone.ts:113]().
3.  Dynamically imports `./main` to start the Fastify server [packages/happy-server/sources/standalone.ts:116]().

**Sources:** [packages/happy-server/sources/standalone.ts:27-117]()

## Storage and Database Integration

The standalone server relies on `pglite-prisma-adapter` to allow Prisma to communicate with the WASM-based PGlite [packages/happy-server/sources/storage/db.ts:3]().

### Database Initialization Flow

```mermaid
graph TB
    subgraph "Code Entity Space"
        DB_TS["sources/storage/db.ts"]
        PG_LOADER["sources/storage/pgliteLoader.ts"]
        PRISMA["PrismaClient"]
        ADAPTER["PrismaPGlite Adapter"]
    end

    subgraph "System Runtime"
        WASM["pglite.wasm"]
        PGLITE_INSTANCE["PGlite Instance"]
        STORAGE["/data/pglite/"]
    end

    DB_TS -->|"calls"| PG_LOADER
    PG_LOADER -->|"finds"| WASM
    PG_LOADER -->|"initializes"| PGLITE_INSTANCE
    PGLITE_INSTANCE -->|"persists to"| STORAGE
    DB_TS -->|"wraps instance"| ADAPTER
    ADAPTER -->|"injected into"| PRISMA
```

**Sources:** [packages/happy-server/sources/storage/db.ts:39-57](), [packages/happy-server/sources/storage/pgliteLoader.ts:36-42]()

### Local Filesystem Storage
When `S3_HOST` is not set, the server defaults to local filesystem storage [packages/happy-server/sources/storage/files.ts:5-6]().
- **Path**: Data is stored in `DATA_DIR/files` [packages/happy-server/sources/storage/files.ts:7]().
- **Serving**: The API registers a static route `/files/*` to serve these assets directly via Fastify [packages/happy-server/sources/app/api/api.ts:60-75]().
- **URLs**: `getPublicUrl` generates links pointing back to the server's own host and port [packages/happy-server/sources/storage/files.ts:43-46]().

**Sources:** [packages/happy-server/sources/storage/files.ts:5-62](), [packages/happy-server/sources/app/api/api.ts:59-75]()

## Configuration Summary

| Variable | Description | Standalone Behavior |
| :--- | :--- | :--- |
| `DB_PROVIDER` | Database driver selector | Set to `pglite` by `standalone.ts` |
| `DATA_DIR` | Base path for files | Defaults to `./data` |
| `PGLITE_DIR` | Path for database files | Defaults to `DATA_DIR/pglite` |
| `PORT` | HTTP/WS Port | Defaults to `3005` |
| `S3_HOST` | S3 API endpoint | If unset, triggers Local Storage mode |

**Sources:** [packages/happy-server/sources/standalone.ts:24-25](), [packages/happy-server/sources/storage/files.ts:5-7](), [packages/happy-server/sources/app/api/api.ts:95]()

---

# Page: Distributed Deployment

# Distributed Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.server](Dockerfile.server)
- [Dockerfile.webapp](Dockerfile.webapp)
- [packages/happy-server/deploy/base/kustomization.yaml](packages/happy-server/deploy/base/kustomization.yaml)
- [packages/happy-server/deploy/handy.yaml](packages/happy-server/deploy/handy.yaml)
- [packages/happy-server/deploy/overlays/local/grafana.yaml](packages/happy-server/deploy/overlays/local/grafana.yaml)
- [packages/happy-server/deploy/overlays/local/kustomization.yaml](packages/happy-server/deploy/overlays/local/kustomization.yaml)
- [packages/happy-server/deploy/overlays/local/minio.yaml](packages/happy-server/deploy/overlays/local/minio.yaml)
- [packages/happy-server/deploy/overlays/local/postgres.yaml](packages/happy-server/deploy/overlays/local/postgres.yaml)
- [packages/happy-server/deploy/overlays/local/prometheus.yaml](packages/happy-server/deploy/overlays/local/prometheus.yaml)
- [packages/happy-server/deploy/overlays/local/secrets.yaml](packages/happy-server/deploy/overlays/local/secrets.yaml)

</details>



This document covers the distributed deployment model for `happy-server`, which utilizes a dedicated server container, external PostgreSQL integration, and horizontal scaling capabilities. This pattern is designed for production environments requiring high availability, managed database services, and separation of concerns.

For single-container deployments with embedded databases, see [Standalone Server (8.2)](). For deploying the web application frontend, see [Web Application Deployment (8.4)]().

---

## Architecture Overview

The distributed deployment architecture separates the `happy-server` application from its data persistence and caching layers. This enables independent scaling of the compute layer while leveraging managed services for state.

**Distributed System Components**

```mermaid
graph TB
    subgraph "Load Balancing Layer"
        LB["Load Balancer<br/>(Nginx / Ingress)"]
    end

    subgraph "Application Layer (happy-server)"
        S1["Server Instance 1<br/>sources/index.ts"]
        S2["Server Instance 2<br/>sources/index.ts"]
        SN["Server Instance N"]
    end
    
    subgraph "Data & State Layer"
        PG[("PostgreSQL<br/>(External Service)")]
        Redis[("Redis<br/>(StatefulSet)")]
        S3["S3 / MinIO<br/>(Object Storage)"]
    end
    
    LB --> S1
    LB --> S2
    LB --> SN
    
    S1 & S2 & SN --> PG
    S1 & S2 & SN --> Redis
    S1 & S2 & SN --> S3
```

**Sources:** [packages/happy-server/deploy/handy.yaml:1-140](), [Dockerfile.server:1-60]()

### Component Roles

| Component | Code Entity / Image | Role |
| :--- | :--- | :--- |
| **App Server** | `happy-server` | Handles WebSocket (Socket.IO) and REST API traffic. [Dockerfile.server:60]() |
| **Database** | `postgres:16-alpine` | Primary persistent storage for sessions, users, and encrypted messages. [packages/happy-server/deploy/overlays/local/postgres.yaml:27]() |
| **Cache/PubSub** | `redis:7-alpine` | Facilitates Socket.IO event broadcasting across multiple server instances. [packages/happy-server/deploy/handy.yaml:156]() |
| **Object Store** | `minio/minio` | Stores binary artifacts, photos, and voice recordings. [packages/happy-server/deploy/overlays/local/minio.yaml:37]() |

---

## Multi-Stage Docker Build

The distributed server uses a optimized three-stage build process in `Dockerfile.server`. This differs from the standalone `Dockerfile` by focusing on external connectivity rather than local PGlite storage.

**Build Pipeline Flow**

```mermaid
graph LR
    subgraph "Stage 1: deps"
        D1["Base: node:20"]
        D2["Install: python3, ffmpeg, build-essential"]
        D3["pnpm install --frozen-lockfile"]
    end
    
    subgraph "Stage 2: builder"
        B1["Build: @slopus/happy-wire"]
        B2["Build: happy-server"]
    end
    
    subgraph "Stage 3: runner"
        R1["Base: node:20"]
        R2["Copy node_modules"]
        R3["Copy built packages"]
        R4["CMD: pnpm start"]
    end
    
    D3 --> B1
    B1 --> B2
    B2 --> R2
    R2 --> R3
    R3 --> R4
```

**Sources:** [Dockerfile.server:1-60]()

### Build Configuration Details
- **Environment:** `NODE_ENV=production` is set in the runner stage [Dockerfile.server:48]().
- **Dependency Optimization:** Uses `SKIP_HAPPY_WIRE_BUILD=1` during initial `pnpm install` to prevent premature compilation before source code is copied [Dockerfile.server:27]().
- **Runtime Tools:** Includes `ffmpeg` for media processing and `python3` for potential native module requirements [Dockerfile.server:44]().

---

## Kubernetes Deployment (K8s)

The repository provides a complete set of Kubernetes manifests for distributed deployment, located in `packages/happy-server/deploy/`.

### Deployment Strategy
The server uses a `RollingUpdate` strategy with `maxUnavailable: 0` to ensure zero-downtime deployments across the replica set [packages/happy-server/deploy/handy.yaml:6-11]().

### External PostgreSQL Integration
Unlike the standalone mode which uses PGlite [Dockerfile:50](), the distributed server connects to PostgreSQL via a `DATABASE_URL` secret. In the local overlay, this is defined as:
`postgresql://happy:happy@happy-postgres:5432/happy` [packages/happy-server/deploy/overlays/local/secrets.yaml:7]().

### Redis StatefulSet
For horizontal scaling, a Redis instance is deployed as a `StatefulSet` with persistent volume claims to manage Socket.IO adapter state and pub/sub [packages/happy-server/deploy/handy.yaml:135-201]().

**Resource Management:**
- **Redis Requests:** 100m CPU, 512Mi Memory [packages/happy-server/deploy/handy.yaml:168-171]().
- **Redis Limits:** 500m CPU, 2Gi Memory [packages/happy-server/deploy/handy.yaml:172-174]().

**Sources:** [packages/happy-server/deploy/handy.yaml:1-201](), [packages/happy-server/deploy/overlays/local/secrets.yaml:1-15]()

---

## Horizontal Scaling Considerations

### 1. WebSocket Session Affinity
When running multiple replicas (e.g., `replicas: 3`), the system relies on the `REDIS_URL` environment variable [packages/happy-server/deploy/handy.yaml:34-35]() to synchronize events. Clients connecting via WebSocket must be routed consistently or the server must use the Redis adapter to broadcast events across the cluster.

### 2. Object Storage (S3/MinIO)
In a distributed setup, local filesystem storage is insufficient. The deployment configures `S3_PUBLIC_URL` and related keys to ensure all server instances can access shared artifacts [packages/happy-server/deploy/handy.yaml:36-37](), [packages/happy-server/deploy/overlays/local/secrets.yaml:9-14]().

### 3. Monitoring and Observability
The deployment includes built-in support for Prometheus scraping:
- **Metrics Path:** `/metrics` [packages/happy-server/deploy/handy.yaml:22]().
- **Metrics Port:** `9090` (Prometheus) and `9121` (Redis Exporter) [packages/happy-server/deploy/handy.yaml:21](), [packages/happy-server/deploy/handy.yaml:178]().

**Sources:** [packages/happy-server/deploy/handy.yaml:19-22](), [packages/happy-server/deploy/overlays/local/prometheus.yaml:1-132]()

---

## Environment Configuration Summary

The following variables are critical for a successful distributed deployment:

| Variable | Source | Purpose |
| :--- | :--- | :--- |
| `DATABASE_URL` | `handy-secrets` | Connection to external PostgreSQL. [packages/happy-server/deploy/overlays/local/secrets.yaml:7]() |
| `REDIS_URL` | `Deployment` env | URL for Redis Pub/Sub synchronization. [packages/happy-server/deploy/handy.yaml:35]() |
| `S3_PUBLIC_URL` | `Deployment` env | Public endpoint for accessing uploaded files. [packages/happy-server/deploy/handy.yaml:37]() |
| `NODE_ENV` | `Deployment` env | Must be set to `production`. [packages/happy-server/deploy/handy.yaml:31]() |

**Sources:** [packages/happy-server/deploy/handy.yaml:29-37](), [packages/happy-server/deploy/overlays/local/secrets.yaml:6-14]()

---

# Page: Web Application Deployment

# Web Application Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.server](Dockerfile.server)
- [Dockerfile.webapp](Dockerfile.webapp)
- [docs/plans/session-protocol-impl.md](docs/plans/session-protocol-impl.md)
- [packages/happy-app/package.json](packages/happy-app/package.json)
- [packages/happy-app/release.cjs](packages/happy-app/release.cjs)
- [packages/happy-app/sources/sync/apiSocket.ts](packages/happy-app/sources/sync/apiSocket.ts)
- [packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts](packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts)
- [packages/happy-app/sources/sync/sync.ts](packages/happy-app/sources/sync/sync.ts)
- [scripts/release.cjs](scripts/release.cjs)

</details>



This document describes the deployment process for the web version of the `happy-app` application, which is a React Native/Expo project targeting iOS, Android, and Web platforms. It covers the Docker-based build pipeline, the Expo web export mechanism, and the Nginx configuration for serving the static web application as a Single Page Application (SPA).

For information about deploying the backend server, see [Standalone Server](#8.2) and [Distributed Deployment](#8.3). For details on the mobile app architecture and state management, see [Mobile & Web App (happy-app)](#7).

---

## Overview

The web application deployment uses a three-stage Docker build process defined in [Dockerfile.webapp:1-101](). The stages are:

1.  **deps** - Install workspace dependencies with monorepo context using `pnpm`.
2.  **builder** - Build the `@slopus/happy-wire` package and export the Expo web app into a static directory.
3.  **runner** - Serve static files via Nginx with custom SPA routing logic.

The final container serves the web application on port 80 without requiring Node.js at runtime.

**Sources:** [Dockerfile.webapp:1-101]()

---

## Build Pipeline Architecture

The following diagram illustrates the multi-stage Docker build process and the flow from monorepo source to Nginx runtime.

```mermaid
graph TB
    subgraph Stage1["Stage 1: deps (node:20-alpine)"]
        S1_Package["package.json<br/>pnpm-lock.yaml<br/>pnpm-workspace.yaml"]
        S1_Workspaces["Workspace package.json files<br/>happy-app, happy-server<br/>happy-cli, happy-wire"]
        S1_PostInstall["Postinstall requirements<br/>patches/, prisma/<br/>scripts/, tools/"]
        S1_Install["pnpm install<br/>--frozen-lockfile<br/>SKIP_HAPPY_WIRE_BUILD=1"]
        
        S1_Package --> S1_Install
        S1_Workspaces --> S1_Install
        S1_PostInstall --> S1_Install
    end
    
    subgraph Stage2["Stage 2: builder"]
        S2_Source["Source code<br/>happy-wire/<br/>happy-app/"]
        S2_WireBuild["pnpm --filter @slopus/happy-wire build"]
        S2_ExpoExport["pnpm --filter happy-app exec expo export<br/>--platform web --output-dir dist"]
        S2_Output["Static files in<br/>packages/happy-app/dist/"]
        
        S2_Source --> S2_WireBuild
        S2_WireBuild --> S2_ExpoExport
        S2_ExpoExport --> S2_Output
    end
    
    subgraph Stage3["Stage 3: runner (nginx:alpine)"]
        S3_Copy["Copy dist/ to<br/>/usr/share/nginx/html"]
        S3_NginxConf["Custom nginx config<br/>SPA routing + static files"]
        S3_Expose["EXPOSE 80"]
        
        S2_Output --> S3_Copy
        S3_Copy --> S3_NginxConf
        S3_NginxConf --> S3_Expose
    end
    
    S1_Install --> Stage2
```

**Sources:** [Dockerfile.webapp:1-101]()

---

## Dependency Installation Stage

The first stage ([Dockerfile.webapp:1-25]()) establishes the monorepo workspace context required for dependency resolution using `pnpm`. It uses `node:20-alpine` as the base image and performs the following steps:

| Step | Files Copied | Purpose |
| :--- | :--- | :--- |
| 1 | `package.json`, `pnpm-lock.yaml`, `pnpm-workspace.yaml`, `.npmrc` | Root workspace configuration [Dockerfile.webapp:8]() |
| 2 | `packages/*/package.json` | Workspace package manifests for dependency resolution [Dockerfile.webapp:14-17]() |
| 3 | `packages/happy-app/patches/` | Dependency patches for the mobile/web app [Dockerfile.webapp:20]() |
| 4 | `packages/happy-server/prisma/` | Prisma schema required for postinstall scripts [Dockerfile.webapp:21]() |
| 5 | `packages/happy-cli/scripts/`, `tools/` | CLI-specific tools required for postinstall [Dockerfile.webapp:22-23]() |

The installation command sets `SKIP_HAPPY_WIRE_BUILD=1` [Dockerfile.webapp:25]() to prevent the build of the wire protocol during the initial dependency fetch. This is an optimization that defers compilation until the source code is copied in the next stage.

**Sources:** [Dockerfile.webapp:1-25]()

---

## Build Stage

### Source Code Preparation

The builder stage ([Dockerfile.webapp:27-42]()) copies the source code for the wire protocol and the application:

```dockerfile
COPY packages/happy-wire ./packages/happy-wire
COPY packages/happy-app ./packages/happy-app
```

**Sources:** [Dockerfile.webapp:38-39]()

### Build Arguments and Environment Variables

The build stage accepts optional arguments for configuring analytics and payment integrations at build time [Dockerfile.webapp:30-36]():

| Build Argument | Environment Variable | Purpose |
| :--- | :--- | :--- |
| `POSTHOG_API_KEY` | `EXPO_PUBLIC_POSTHOG_API_KEY` | PostHog analytics API key |
| `REVENUE_CAT_STRIPE` | `EXPO_PUBLIC_REVENUE_CAT_STRIPE` | RevenueCat Stripe integration key |

The `EXPO_PUBLIC_` prefix ensures these variables are bundled into the client-side JavaScript by the Expo compiler.

**Sources:** [Dockerfile.webapp:30-36]()

### Expo Web Export

The web application is generated using Expo's export command [Dockerfile.webapp:41-42]():

```bash
pnpm --filter @slopus/happy-wire build
pnpm --filter happy-app exec expo export --platform web --output-dir dist
```

This command:
- Compiles the React Native code for web using the Metro bundler.
- Generates optimized, minified JavaScript bundles.
- Copies static assets from the `packages/happy-app/assets` directory.
- Outputs all static files to `packages/happy-app/dist/`.

**Sources:** [Dockerfile.webapp:41-42](), [packages/happy-app/package.json:11]()

---

## Runtime Stage - Nginx Configuration

### Static File Serving

The runtime stage ([Dockerfile.webapp:44-101]()) uses `nginx:alpine`. The exported application is copied to `/usr/share/nginx/html`. A custom Nginx configuration is generated directly within the Dockerfile to handle SPA routing and static assets.

```mermaid
graph LR
    Request["HTTP Request"]
    
    Request -->|"/_expo/*"| ExpoStatic["Static files<br/>try_files $uri =404"]
    Request -->|"/assets/*"| AssetsStatic["Static files<br/>try_files $uri =404"]
    Request -->|"/.well-known/*"| WellKnown["Static files<br/>try_files $uri =404"]
    Request -->|"/*"| SPARouting["SPA routing<br/>try_files $uri ... /index.html"]
    
    SPARouting -->|"404"| Handle404["@handle_404"]
    Handle404 -->|"try 404.html"| RedirectToIndex["@redirect_to_index<br/>return 302 /"]
```

**Sources:** [Dockerfile.webapp:44-101]()

### Static Asset Paths

Specific location blocks handle static assets with strict file existence checks [Dockerfile.webapp:56-69]():

1.  **`/_expo/`**: Expo framework files and generated JS/CSS bundles.
2.  **`/assets/`**: Application assets like images, fonts, and icons.
3.  **`/.well-known/`**: Metadata files for deep linking and app association.

These use `try_files $uri =404`, ensuring that missing assets do not fall back to the SPA entry point, which would cause incorrect content-type headers for binary files.

**Sources:** [Dockerfile.webapp:56-69]()

### SPA Routing and Fallback

The root location block implements Single Page Application routing [Dockerfile.webapp:71-75]():

```nginx
location / {
    root   /usr/share/nginx/html;
    index  index.html index.htm;
    try_files $uri $uri.html $uri/index.html $uri/index.htm $uri/ /index.html /index.htm =404;
}
```

This logic allows the browser to refresh on any URL path (e.g., `/chat/123`) while the server returns the main `index.html`, allowing the `expo-router` or `react-navigation` logic within the app to handle the route client-side.

**Sources:** [Dockerfile.webapp:71-75](), [packages/happy-app/package.json:120]()

### Error Handling and Redirection

Custom error handlers provide graceful degradation [Dockerfile.webapp:77-94]():

| Error Code | Handler | Behavior |
| :--- | :--- | :--- |
| 500-504 | `/50x.html` | Fallback to `@redirect_to_index` if missing. |
| 404 | `@handle_404` | Attempts to find `/404.html`, then falls back to home page. |

The `@redirect_to_index` location uses a `302` redirect to the root `/` path [Dockerfile.webapp:92-94]().

**Sources:** [Dockerfile.webapp:77-94]()

---

## Deployment and Execution

### Container Execution

The container exposes port 80 [Dockerfile.webapp:98](). Nginx starts automatically in the foreground as the default entry point of the `nginx:alpine` image.

To build and run the web application:

```bash
# Build the image with production variables
docker build -f Dockerfile.webapp \
  --build-arg POSTHOG_API_KEY=your_key \
  -t happy-webapp .

# Run the container
docker run -p 8080:80 happy-webapp
```

**Sources:** [Dockerfile.webapp:98](), [Dockerfile.webapp:30-35]()

### Build Optimization

The `.dockerignore` file prevents the inclusion of local build artifacts and large `node_modules` directories in the build context, reducing build time and image size.

```text
.git
node_modules
**/node_modules
**/dist
**/.turbo
```

**Sources:** [.dockerignore:1-8]()

### Release Automation

The `happy-app` package includes scripts for Over-The-Air (OTA) updates and store builds, though the web deployment primarily relies on the Docker pipeline. The `release.cjs` script in the `happy-app` workspace provides interactive options for triggering these pipelines.

```bash
# From packages/happy-app
pnpm release ota-preview
```

**Sources:** [packages/happy-app/release.cjs:7-50](), [packages/happy-app/package.json:13-22]()

---

# Page: Codium Desktop App

# Codium Desktop App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/codium/.gitignore](packages/codium/.gitignore)
- [packages/codium/electron.vite.config.ts](packages/codium/electron.vite.config.ts)
- [packages/codium/package.json](packages/codium/package.json)
- [packages/codium/sources/app/components/MainSidebar.tsx](packages/codium/sources/app/components/MainSidebar.tsx)
- [packages/codium/sources/app/components/terminal/TerminalHost.tsx](packages/codium/sources/app/components/terminal/TerminalHost.tsx)
- [packages/codium/sources/app/components/terminal/TerminalPane.tsx](packages/codium/sources/app/components/terminal/TerminalPane.tsx)
- [packages/codium/sources/app/layouts/MainLayout.tsx](packages/codium/sources/app/layouts/MainLayout.tsx)
- [packages/codium/sources/app/layouts/RootLayout.tsx](packages/codium/sources/app/layouts/RootLayout.tsx)
- [packages/codium/sources/app/routes.tsx](packages/codium/sources/app/routes.tsx)
- [packages/codium/sources/app/state.ts](packages/codium/sources/app/state.ts)
- [packages/codium/sources/boot/main/index.ts](packages/codium/sources/boot/main/index.ts)
- [packages/codium/sources/boot/preload/index.d.ts](packages/codium/sources/boot/preload/index.d.ts)
- [packages/codium/sources/boot/preload/index.ts](packages/codium/sources/boot/preload/index.ts)
- [packages/codium/sources/env.d.ts](packages/codium/sources/env.d.ts)
- [packages/codium/sources/index.css](packages/codium/sources/index.css)
- [packages/codium/tsconfig.node.json](packages/codium/tsconfig.node.json)
- [packages/codium/tsconfig.web.json](packages/codium/tsconfig.web.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



The **Codium** package (`packages/codium`) is an Electron-based desktop application providing a native interface for AI coding sessions within the Happy ecosystem [package.json:35](). It leverages a multi-process architecture to provide a high-performance UI alongside native capabilities like Pseudo-Terminal (PTY) management and system theme integration.

### High-Level Component Interaction

The following diagram illustrates how the Codium desktop application bridges the user's natural language intent with local code execution via the PTY and IPC layers.

**Diagram: Codium Process & Entity Mapping**
```mermaid
graph TD
    subgraph "Renderer Process (Web Context)"
        UI["React UI (sources/app)"]
        Router["react-router-dom (router)"]
        Jotai["Jotai State (sidebarOpenAtom)"]
        WTerm["@wterm/react (TerminalHost)"]
    end

    subgraph "Preload Script (Bridge)"
        WindowPTY["window.pty API"]
        WindowWin["window.win API"]
        WindowTheme["window.theme API"]
    end

    subgraph "Main Process (Node.js Context)"
        IPCMain["ipcMain Handlers"]
        PTYMgr["node-pty (ptys Map)"]
        NativeTheme["electron.nativeTheme"]
        BrowserWin["BrowserWindow Instance"]
    end

    UI --> WindowPTY
    WindowPTY -- "ipcRenderer.invoke('pty:create')" --> IPCMain
    IPCMain --> PTYMgr
    PTYMgr -- "p.onData" --> WindowPTY
    WindowPTY -- "pty:data:id" --> WTerm
    
    NativeTheme -- "nativeTheme.on('updated')" --> WindowTheme
    WindowTheme -- "theme:updated" --> UI
```
Sources: [packages/codium/sources/boot/main/index.ts:26-56](), [packages/codium/sources/boot/preload/index.ts:30-49](), [packages/codium/sources/app/state.ts:1-12](), [packages/codium/sources/app/layouts/MainLayout.tsx:1-10]()

---

## Architecture & Build Pipeline

Codium uses `electron-vite` to manage the distinct build requirements of the Main, Preload, and Renderer processes [electron.vite.config.ts:6-38]().

*   **Main Process**: Runs in a Node.js environment, handling window lifecycle, native menus, and PTY spawning via `node-pty` [packages/codium/sources/boot/main/index.ts:6-7]().
*   **Preload Script**: Acts as a secure bridge, exposing specific IPC-based APIs to the renderer via `contextBridge` while keeping the renderer isolated [packages/codium/sources/boot/preload/index.ts:51-60]().
*   **Renderer Process**: A standard React application styled with Tailwind CSS [electron.vite.config.ts:31]().

For details on the build configuration and process isolation, see [Architecture & Build Pipeline](#9.1).

**Sources:** [packages/codium/electron.vite.config.ts:1-38](), [packages/codium/package.json:8-9]()

---

## IPC & PTY Integration

The core desktop functionality is powered by a custom IPC protocol that enables the React frontend to interact with the host operating system.

### PTY Management
Codium manages a collection of pseudo-terminals using a `Map<string, pty.IPty>` in the main process [packages/codium/sources/boot/main/index.ts:26](). The `pty:create` handler initializes shells (e.g., `zsh`, `powershell.exe`) and pipes data back to the renderer via specific ID-based channels like `pty:data:${id}` [packages/codium/sources/boot/main/index.ts:31-51]().

### Window & Theme APIs
*   **Theme API**: Synchronizes the application's CSS variables with the system's light/dark mode [packages/codium/sources/boot/preload/index.ts:7-16]().
*   **Win API**: Provides synchronous and asynchronous checks for fullscreen states to adjust UI layouts [packages/codium/sources/boot/preload/index.ts:20-28]().

For details on the IPC bridge and terminal lifecycle, see [IPC & PTY Integration](#9.2).

**Sources:** [packages/codium/sources/boot/main/index.ts:26-83](), [packages/codium/sources/boot/preload/index.ts:30-49](), [packages/codium/sources/boot/preload/index.d.ts:12-19]()

---

## UI & Application Pages

The renderer is a React application utilizing `react-router-dom` for navigation and `jotai` for atomic state management [packages/codium/sources/app/routes.tsx:13-40]().

### Routing Structure
The application uses a `HashRouter` to support Electron's filesystem-based loading [packages/codium/sources/app/routes.tsx:13](). Major routes include:
*   `/chat/new` and `/chat/:id`: Primary AI interaction interfaces [packages/codium/sources/app/routes.tsx:21-22]().
*   `/terminal/:id`: Native terminal sessions integrated into the UI [packages/codium/sources/app/routes.tsx:25]().
*   `/settings/*`: Configuration for appearance and general app behavior [packages/codium/sources/app/routes.tsx:31-36]().

### State Management
Jotai atoms like `sidebarOpenAtom` and `terminalsAtom` manage the UI's reactive state across layouts [packages/codium/sources/app/state.ts:3-12]().

For details on the component library and page implementations, see [UI & Application Pages](#9.3).

**Sources:** [packages/codium/sources/app/routes.tsx:1-40](), [packages/codium/sources/app/state.ts:1-18](), [packages/codium/sources/app/layouts/MainLayout.tsx:11-34]()

---

## Technical Summary Table

| Feature | Implementation Detail | File Reference |
| :--- | :--- | :--- |
| **Main Entry** | `sources/boot/main/index.ts` | [package.json:6]() |
| **PTY Library** | `node-pty` | [package.json:89]() |
| **UI Framework** | React 19 | [package.json:28]() |
| **Styling** | Tailwind CSS 4 | [packages/codium/sources/index.css:1]() |
| **IPC Bridge** | `contextBridge.exposeInMainWorld` | [packages/codium/sources/boot/preload/index.ts:53-57]() |
| **State** | Jotai Atoms | [packages/codium/sources/app/state.ts:1-12]() |

**Diagram: Entity Association (Code to UI)**
This diagram maps the code-level identifiers to their functional roles in the user interface.

```mermaid
graph LR
    subgraph "Code Entities"
        Router["router (routes.tsx)"]
        MainLayout["MainLayout.tsx"]
        PTYMap["ptys (Map<string, IPty>)"]
        ThemeHandler["nativeTheme.on('updated')"]
    end

    subgraph "UI Concepts"
        Sidebar["Sidebar Navigation"]
        ChatPage["Chat Session View"]
        TermHost["Terminal Pane"]
        DarkMode["System Dark Mode Sync"]
    end

    Router -- "defines" --> ChatPage
    MainLayout -- "contains" --> Sidebar
    PTYMap -- "powers" --> TermHost
    ThemeHandler -- "triggers" --> DarkMode
```
Sources: [packages/codium/sources/app/routes.tsx:13-40](), [packages/codium/sources/app/layouts/MainLayout.tsx:11-34](), [packages/codium/sources/boot/main/index.ts:19-26]()

---

# Page: Architecture & Build Pipeline

# Architecture & Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/codium/.gitignore](packages/codium/.gitignore)
- [packages/codium/electron.vite.config.ts](packages/codium/electron.vite.config.ts)
- [packages/codium/package.json](packages/codium/package.json)
- [packages/codium/sources/app/components/MainSidebar.tsx](packages/codium/sources/app/components/MainSidebar.tsx)
- [packages/codium/sources/app/components/terminal/TerminalHost.tsx](packages/codium/sources/app/components/terminal/TerminalHost.tsx)
- [packages/codium/sources/app/components/terminal/TerminalPane.tsx](packages/codium/sources/app/components/terminal/TerminalPane.tsx)
- [packages/codium/sources/app/layouts/MainLayout.tsx](packages/codium/sources/app/layouts/MainLayout.tsx)
- [packages/codium/sources/app/layouts/RootLayout.tsx](packages/codium/sources/app/layouts/RootLayout.tsx)
- [packages/codium/sources/app/routes.tsx](packages/codium/sources/app/routes.tsx)
- [packages/codium/sources/app/state.ts](packages/codium/sources/app/state.ts)
- [packages/codium/sources/boot/main/index.ts](packages/codium/sources/boot/main/index.ts)
- [packages/codium/sources/boot/preload/index.d.ts](packages/codium/sources/boot/preload/index.d.ts)
- [packages/codium/sources/boot/preload/index.ts](packages/codium/sources/boot/preload/index.ts)
- [packages/codium/sources/env.d.ts](packages/codium/sources/env.d.ts)
- [packages/codium/sources/index.css](packages/codium/sources/index.css)
- [packages/codium/tsconfig.json](packages/codium/tsconfig.json)
- [packages/codium/tsconfig.node.json](packages/codium/tsconfig.node.json)
- [packages/codium/tsconfig.web.json](packages/codium/tsconfig.web.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



The **Codium** desktop application is built using the Electron framework and managed via the `electron-vite` build tool [packages/codium/package.json:8-9](). It serves as a native interface for the Happy system, providing specialized features like integrated terminal management (PTY) and a desktop-optimized UI [packages/codium/sources/boot/main/index.ts:26-83]().

## Electron Process Model

Codium follows the standard Electron three-process architecture to ensure security and performance.

| Process | Role | Key Responsibilities |
| :--- | :--- | :--- |
| **Main** | Node.js context | Manages window lifecycle, PTY spawning, native theme state, and IPC handlers [packages/codium/sources/boot/main/index.ts:1-162](). |
| **Preload** | Bridge context | Exposes safe, restricted APIs from the Main process to the Renderer using `contextBridge` [packages/codium/sources/boot/preload/index.ts:51-60](). |
| **Renderer** | Web context | Runs the React application, handles UI state via Jotai, and renders pages [packages/codium/sources/app/routes.tsx:13-40](). |

### Process Interaction Diagram

This diagram illustrates how system-level operations (like terminal creation) flow from the UI to the underlying Node.js environment.

**Process & Data Flow**
```mermaid
graph TD
    subgraph "Renderer Process (Web Context)"
        [TerminalHost.tsx] --> |"window.pty.create()"| [Preload Bridge]
        [TerminalPane.tsx] --> |"window.pty.write()"| [Preload Bridge]
    end

    subgraph "Preload Script (Bridge)"
        [Preload Bridge] --> |"ipcRenderer.invoke('pty:create')"| [Main Process]
        [Preload Bridge] --> |"ipcRenderer.send('pty:write')"| [Main Process]
    end

    subgraph "Main Process (Node.js Context)"
        [Main Process] --> |"pty.spawn()"| [node-pty]
        [Main Process] --> |"ptys.set(id, p)"| [PTY Map]
        [node-pty] -.-> |"p.onData()"| [Main Process]
    end

    [Main Process] -.-> |"wc.send('pty:data:id')"| [Preload Bridge]
    [Preload Bridge] -.-> |"cb(data)"| [TerminalPane.tsx]
```
**Sources:** [packages/codium/sources/boot/main/index.ts:26-59](), [packages/codium/sources/boot/preload/index.ts:30-49](), [packages/codium/sources/app/layouts/MainLayout.tsx:9-24]()

## Build Pipeline & Configuration

Codium utilizes `electron-vite` to coordinate the compilation of the three distinct processes, each with its own TypeScript configuration and environment requirements.

### TypeScript Contexts
The project maintains separate TS configs to enforce environment boundaries:
*   **tsconfig.node.json**: Used for the Main and Preload processes, providing access to Node.js types and Electron Main APIs [packages/codium/tsconfig.node.json:1-11]().
*   **tsconfig.web.json**: Used for the Renderer process, targeting DOM and browser APIs [packages/codium/package.json:11]().

### Vite Orchestration
The `electron.vite.config.ts` file defines the entry points and plugins for each process:
*   **Main/Preload**: Uses `externalizeDepsPlugin` to ensure that native modules like `node-pty` and `better-sqlite3` are not bundled into the source code but are instead loaded as external dependencies at runtime [packages/codium/electron.vite.config.ts:8-16]().
*   **Renderer**: Configures the React plugin, Tailwind CSS integration, and path aliases (e.g., `@/` pointing to `sources/`) [packages/codium/electron.vite.config.ts:23-37]().

**Build System Diagram**
```mermaid
graph LR
    subgraph "Build Command: electron-vite build"
        [Main Config] --> |"Entry: boot/main/index.ts"| [out/main/index.js]
        [Preload Config] --> |"Entry: boot/preload/index.ts"| [out/preload/index.mjs]
        [Renderer Config] --> |"Entry: index.html"| [out/renderer/index.html]
    end

    subgraph "Native Dependencies"
        [node-pty]
        [better-sqlite3]
    end

    [externalizeDepsPlugin] --> |"Excludes"| [Native Dependencies]
    [out/main/index.js] --> |"Requires at runtime"| [Native Dependencies]
```
**Sources:** [packages/codium/electron.vite.config.ts:1-38](), [package.json:44-56]()

## Process-Specific Implementations

### Main Process & PTY Lifecycle
The Main process manages a collection of pseudo-terminals (PTYs) using the `node-pty` library. Terminals are identified by a `randomUUID` and stored in a `Map<string, pty.IPty>` [packages/codium/sources/boot/main/index.ts:26-41](). 

Key handlers include:
*   `pty:create`: Spawns a shell (PowerShell on Windows, Zsh/Shell on Unix) and sets up data listeners [packages/codium/sources/boot/main/index.ts:28-59]().
*   `pty:write`: Forwards user input from the UI to the specific PTY instance [packages/codium/sources/boot/main/index.ts:61-63]().
*   `pty:kill`: Cleans up the process and removes it from the internal map [packages/codium/sources/boot/main/index.ts:75-83]().

### Preload API Exposure
The preload script uses `contextBridge.exposeInMainWorld` to attach specific APIs to the `window` object. This allows the Renderer to interact with native features without having full access to Node.js primitives [packages/codium/sources/boot/preload/index.ts:51-57]().

| API | Functionality |
| :--- | :--- |
| `window.theme` | Retrieves and sets `nativeTheme` (light/dark/system) [packages/codium/sources/boot/preload/index.ts:7-16](). |
| `window.pty` | Methods for terminal creation, resizing, and data streaming [packages/codium/sources/boot/preload/index.ts:30-49](). |
| `window.win` | Synchronous check for fullscreen status and event listeners for window changes [packages/codium/sources/boot/preload/index.ts:20-28](). |

### Renderer Routing & State
The Renderer is a React SPA using `react-router-dom` with a `HashRouter` [packages/codium/sources/app/routes.tsx:13](). 

The UI is organized into layouts:
*   **MainLayout**: Includes the `Toolbar`, `MainSidebar`, and a `TerminalHost` for overlaying terminal instances [packages/codium/sources/app/layouts/MainLayout.tsx:11-34]().
*   **SettingsLayout**: Dedicated layout for appearance, general, and about settings [packages/codium/sources/app/routes.tsx:29-37]().

Global state is managed using **Jotai** atoms, such as `sidebarOpenAtom`, `terminalsAtom`, and `fullscreenAtom` [packages/codium/sources/app/state.ts:3-18]().

**Sources:** [packages/codium/sources/boot/preload/index.ts:1-73](), [packages/codium/sources/app/routes.tsx:13-40](), [packages/codium/sources/app/state.ts:1-19]()

---

# Page: IPC & PTY Integration

# IPC & PTY Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/codium/.gitignore](packages/codium/.gitignore)
- [packages/codium/electron.vite.config.ts](packages/codium/electron.vite.config.ts)
- [packages/codium/package.json](packages/codium/package.json)
- [packages/codium/sources/app/components/MainSidebar.tsx](packages/codium/sources/app/components/MainSidebar.tsx)
- [packages/codium/sources/app/components/terminal/TerminalHost.tsx](packages/codium/sources/app/components/terminal/TerminalHost.tsx)
- [packages/codium/sources/app/components/terminal/TerminalPane.tsx](packages/codium/sources/app/components/terminal/TerminalPane.tsx)
- [packages/codium/sources/app/layouts/MainLayout.tsx](packages/codium/sources/app/layouts/MainLayout.tsx)
- [packages/codium/sources/app/layouts/RootLayout.tsx](packages/codium/sources/app/layouts/RootLayout.tsx)
- [packages/codium/sources/app/routes.tsx](packages/codium/sources/app/routes.tsx)
- [packages/codium/sources/app/state.ts](packages/codium/sources/app/state.ts)
- [packages/codium/sources/boot/main/index.ts](packages/codium/sources/boot/main/index.ts)
- [packages/codium/sources/boot/preload/index.d.ts](packages/codium/sources/boot/preload/index.d.ts)
- [packages/codium/sources/boot/preload/index.ts](packages/codium/sources/boot/preload/index.ts)
- [packages/codium/sources/env.d.ts](packages/codium/sources/env.d.ts)
- [packages/codium/sources/index.css](packages/codium/sources/index.css)
- [packages/codium/tsconfig.node.json](packages/codium/tsconfig.node.json)
- [packages/codium/tsconfig.web.json](packages/codium/tsconfig.web.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This page documents the communication architecture between the Electron Main process and the Renderer process in the Codium desktop application. It covers the IPC bridge, Pseudo-Terminal (PTY) lifecycle management, and window state synchronization.

## IPC Bridge Architecture

Codium utilizes a three-process model (Main, Preload, and Renderer) facilitated by `electron-vite` [packages/codium/electron.vite.config.ts:6-38](). The Preload script acts as a secure bridge, exposing specific APIs to the Renderer process via `contextBridge` while keeping Node.js primitives isolated [packages/codium/sources/boot/preload/index.ts:51-60]().

### Preload API Exposure
The bridge is organized into three primary namespaces exposed on the global `window` object:
- `window.pty`: Management of shell sessions.
- `window.win`: Window state and event listeners.
- `window.theme`: System and application theme synchronization.

The following diagram illustrates the data flow across these process boundaries:

**Codium IPC Process Bridge**
```mermaid
graph TD
    subgraph "Renderer Process (React)"
        [UI_Components] --> |"window.pty.create()"| [PTY_Proxy]
        [UI_Components] --> |"window.win.isFullScreenSync()"| [Win_Proxy]
    end

    subgraph "Preload Script (Bridge)"
        [PTY_Proxy] --> |"ipcRenderer.invoke('pty:create')"| [IPC_Channel]
        [Win_Proxy] --> |"ipcRenderer.sendSync('win:sync:is-fullscreen')"| [IPC_Sync_Channel]
    end

    subgraph "Main Process (Node.js)"
        [IPC_Channel] --> [PTY_Manager]
        [IPC_Sync_Channel] --> [BrowserWindow_Instance]
        [PTY_Manager] --> |"node-pty.spawn()"| [Shell_Process]
    end

    [Shell_Process] -.-> |"onData"| [PTY_Manager]
    [PTY_Manager] -.-> |"ipcMain.send('pty:data:id')"| [UI_Components]
```
Sources: [packages/codium/sources/boot/preload/index.ts:30-49](), [packages/codium/sources/boot/main/index.ts:26-83](), [packages/codium/sources/boot/preload/index.d.ts:12-34]()

## PTY Lifecycle Management

Terminal functionality is powered by `node-pty`, which spawns real shell processes (e.g., `zsh`, `powershell.exe`) in the Main process [packages/codium/sources/boot/main/index.ts:31-40]().

### PTY Creation and Data Flow
1.  **Creation**: The Renderer calls `window.pty.create()`. The Main process spawns a shell using `pty.spawn` and generates a `randomUUID` to track the instance in a `ptys` Map [packages/codium/sources/boot/main/index.ts:26-57]().
2.  **Streaming**: Data from the shell is captured via `p.onData` and piped to the specific renderer's `webContents` using a unique channel: `pty:data:${id}` [packages/codium/sources/boot/main/index.ts:51]().
3.  **Input**: The Renderer sends keyboard input via `window.pty.write(id, data)`, which the Main process routes to the corresponding PTY instance [packages/codium/sources/boot/main/index.ts:61-63]().
4.  **Cleanup**: When a shell exits or the application quits, PTY instances are explicitly killed to prevent zombie processes [packages/codium/sources/boot/main/index.ts:75-94]().

### PTY API Reference
| Method | Description | Implementation |
| :--- | :--- | :--- |
| `create(opts)` | Spawns a new shell process. | `ipcMain.handle('pty:create', ...)` [packages/codium/sources/boot/main/index.ts:28-59]() |
| `write(id, data)` | Sends string data to the shell. | `ipcMain.on('pty:write', ...)` [packages/codium/sources/boot/main/index.ts:61-63]() |
| `resize(id, cols, rows)`| Updates terminal dimensions. | `ipcMain.on('pty:resize', ...)` [packages/codium/sources/boot/main/index.ts:65-73]() |
| `kill(id)` | Forcefully terminates a shell. | `ipcMain.on('pty:kill', ...)` [packages/codium/sources/boot/main/index.ts:75-83]() |

Sources: [packages/codium/sources/boot/preload/index.ts:30-49](), [packages/codium/sources/boot/main/index.ts:26-83]()

## Theme & Window Integration

The application synchronizes visual state (dark/light mode) and window metrics (fullscreen status) between the OS and the React UI.

### Theme Synchronization
The `nativeTheme` module in the Main process monitors OS-level theme changes. When an update occurs, it broadcasts the new `ThemeState` to all open windows [packages/codium/sources/boot/main/index.ts:19-24]().
- `theme:get`: Returns current `ThemeSource` and `shouldUseDarkColors` [packages/codium/sources/boot/main/index.ts:14]().
- `theme:set`: Allows the UI to override the theme (system/light/dark) [packages/codium/sources/boot/main/index.ts:15-18]().

### Window State
Window state is managed via `ipcMain.on` listeners and exposed through the `window.win` API.
- **Fullscreen**: The Renderer tracks fullscreen state using `fullscreenAtom` [packages/codium/sources/app/state.ts:14-18](). It initializes via a synchronous check (`win:sync:is-fullscreen`) and updates reactively via `onFullScreenChange` [packages/codium/sources/boot/preload/index.ts:20-28]().

**Natural Language to Code Entity Mapping**
| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Shell Process** | `pty.IPty` | [packages/codium/sources/boot/main/index.ts:26]() |
| **Bridge Definition** | `contextBridge.exposeInMainWorld` | [packages/codium/sources/boot/preload/index.ts:53-57]() |
| **Terminal Storage** | `const ptys = new Map<string, pty.IPty>()` | [packages/codium/sources/boot/main/index.ts:26]() |
| **Theme Event** | `nativeTheme.on('updated', ...)` | [packages/codium/sources/boot/main/index.ts:19]() |
| **IPC Handler** | `ipcMain.handle('pty:create', ...)` | [packages/codium/sources/boot/main/index.ts:28]() |

Sources: [packages/codium/sources/boot/main/index.ts:9-24](), [packages/codium/sources/boot/preload/index.ts:7-28](), [packages/codium/sources/app/state.ts:14-19]()

---

# Page: UI & Application Pages

# UI & Application Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/codium/sources/app/components/Composer.tsx](packages/codium/sources/app/components/Composer.tsx)
- [packages/codium/sources/app/components/ComposerEditor.tsx](packages/codium/sources/app/components/ComposerEditor.tsx)
- [packages/codium/sources/app/components/MainSidebar.tsx](packages/codium/sources/app/components/MainSidebar.tsx)
- [packages/codium/sources/app/components/Page.tsx](packages/codium/sources/app/components/Page.tsx)
- [packages/codium/sources/app/components/chat/AssistantMessage.tsx](packages/codium/sources/app/components/chat/AssistantMessage.tsx)
- [packages/codium/sources/app/components/chat/PermissionPrompt.tsx](packages/codium/sources/app/components/chat/PermissionPrompt.tsx)
- [packages/codium/sources/app/components/chat/UserMessage.tsx](packages/codium/sources/app/components/chat/UserMessage.tsx)
- [packages/codium/sources/app/layouts/MainLayout.tsx](packages/codium/sources/app/layouts/MainLayout.tsx)
- [packages/codium/sources/app/layouts/RootLayout.tsx](packages/codium/sources/app/layouts/RootLayout.tsx)
- [packages/codium/sources/app/layouts/SettingsLayout.tsx](packages/codium/sources/app/layouts/SettingsLayout.tsx)
- [packages/codium/sources/app/pages/Automations.tsx](packages/codium/sources/app/pages/Automations.tsx)
- [packages/codium/sources/app/pages/Chat.tsx](packages/codium/sources/app/pages/Chat.tsx)
- [packages/codium/sources/app/pages/NewChat.tsx](packages/codium/sources/app/pages/NewChat.tsx)
- [packages/codium/sources/app/pages/Plugins.tsx](packages/codium/sources/app/pages/Plugins.tsx)
- [packages/codium/sources/app/pages/settings/About.tsx](packages/codium/sources/app/pages/settings/About.tsx)
- [packages/codium/sources/app/pages/settings/Appearance.tsx](packages/codium/sources/app/pages/settings/Appearance.tsx)
- [packages/codium/sources/app/pages/settings/General.tsx](packages/codium/sources/app/pages/settings/General.tsx)
- [packages/codium/sources/app/routes.tsx](packages/codium/sources/app/routes.tsx)
- [packages/codium/sources/app/state.ts](packages/codium/sources/app/state.ts)
- [packages/codium/sources/boot/main/index.ts](packages/codium/sources/boot/main/index.ts)
- [packages/codium/sources/boot/preload/index.d.ts](packages/codium/sources/boot/preload/index.d.ts)
- [packages/codium/sources/boot/preload/index.ts](packages/codium/sources/boot/preload/index.ts)
- [packages/codium/sources/env.d.ts](packages/codium/sources/env.d.ts)
- [packages/codium/sources/index.css](packages/codium/sources/index.css)

</details>



This page documents the React renderer application for the Codium desktop interface. It covers the routing architecture, layout management, sidebar navigation, and the global state management using Jotai.

The Codium UI is built as a Single Page Application (SPA) that runs within an Electron renderer process, communicating with the Main process via a specialized IPC bridge.

## Routing Structure

The application uses `react-router-dom` with a `HashRouter` to manage navigation within the Electron environment. The route tree is organized into two primary hierarchies: the **Main Interface** (chat, terminals, automations) and the **Settings Interface**.

### Application Route Map

| Path | Component | Description |
| :--- | :--- | :--- |
| `/` | `Navigate` | Redirects to `/chat/new` |
| `/chat/new` | `NewChatPage` | Landing page for starting a new AI session |
| `/chat/:id` | `ChatPage` | Active conversation interface for a specific session |
| `/automations` | `AutomationsPage` | Interface for managing automated workflows |
| `/plugins` | `PluginsPage` | Plugin management and discovery |
| `/terminal/:id` | `null` | Placeholder route; terminal content is rendered by `TerminalHost` |
| `/settings` | `SettingsLayout` | Parent for all settings sub-routes |
| `/settings/appearance`| `AppearanceSettings` | Theme and visual customization |
| `/settings/general` | `GeneralSettings` | Core application behavior toggles |
| `/settings/about` | `AboutSettings` | Version info and legal |

**Sources:** [packages/codium/sources/app/routes.tsx:1-41]()

### Data Flow: Navigation & Layouts

The UI uses a nested layout strategy. `RootLayout` handles global concerns like themes and search dialogs, while `MainLayout` and `SettingsLayout` provide specific navigation contexts.

**Codium UI Component Hierarchy**
```mermaid
graph TD
    subgraph "Root Context"
        RL["RootLayout"] --> SD["SearchDialog"]
        RL --> TH["useTheme() Hook"]
    end

    RL --> ML["MainLayout"]
    RL --> SL["SettingsLayout"]

    subgraph "Main Interface"
        ML --> TB["Toolbar"]
        ML --> MS["MainSidebar"]
        ML --> THost["TerminalHost"]
        ML --> MO["Outlet (Chat/Automations/Plugins)"]
    end

    subgraph "Settings Interface"
        SL --> SS["SettingsSidebar"]
        SL --> SO["Outlet (Appearance/General/About)"]
    end
```
**Sources:** [packages/codium/sources/app/layouts/RootLayout.tsx:8-34](), [packages/codium/sources/app/layouts/MainLayout.tsx:11-34](), [packages/codium/sources/app/layouts/SettingsLayout.tsx:1-20]()

---

## Main Layout & Sidebar

The `MainLayout` provides the primary workspace. It includes a `Toolbar` for window controls and a `MainSidebar` for navigating between core features.

### Sidebar Functionality
The `MainSidebar` ([packages/codium/sources/app/components/MainSidebar.tsx]()) manages:
*   **Navigation Links:** Standard `NavLink` items for Chat, Automations, and Plugins.
*   **Search Trigger:** A button that updates `searchOpenAtom` to display the command palette ([packages/codium/sources/app/components/MainSidebar.tsx:126-134]()).
*   **Terminal Management:** A "New terminal" button that generates a unique ID (using `crypto.randomUUID`) and adds a new entry to the `terminalsAtom` ([packages/codium/sources/app/components/MainSidebar.tsx:92-103]()).

### Toolbar & Controls
The `Toolbar` contains buttons for toggling the sidebar and navigating history. The sidebar's visibility is controlled by the `sidebarOpenAtom`, which applies the `.app--sidebar-hidden` class to the root container when false ([packages/codium/sources/app/layouts/RootLayout.tsx:22-29]()).

**Sources:** [packages/codium/sources/app/layouts/MainLayout.tsx:11-34](), [packages/codium/sources/app/components/MainSidebar.tsx:80-160](), [packages/codium/sources/index.css:181-193]()

---

## State Management (Jotai Atoms)

Global UI state is managed using **Jotai** atoms. These provide a reactive way to share state across the component tree without prop-drilling.

### Key State Atoms

| Atom | Type | Purpose |
| :--- | :--- | :--- |
| `sidebarOpenAtom` | `boolean` | Tracks whether the main sidebar is expanded. |
| `searchOpenAtom` | `boolean` | Controls the visibility of the `SearchDialog` (⌘K). |
| `terminalsAtom` | `TerminalEntry[]` | List of active terminal sessions (ID and Title). |
| `fullscreenAtom` | `boolean` | Syncs with Electron's window fullscreen state. |
| `preSettingsPathAtom`| `string` | Stores the last location before entering Settings to allow "Back" functionality. |

**Sources:** [packages/codium/sources/app/state.ts:1-19]()

### Natural Language to Code Mapping: State & IPC

The following diagram illustrates how user actions in the UI update the Jotai state and interact with the Electron Main process through the IPC bridge.

**State & IPC Bridge Interaction**
```mermaid
graph LR
    subgraph "Renderer Process (React)"
        User["User Interaction"] -- "Click Sidebar Toggle" --> SA["sidebarOpenAtom"]
        User -- "Press ⌘K" --> SO["searchOpenAtom"]
        User -- "New Terminal" --> TA["terminalsAtom"]
        
        TA -- "Effect Hook" --> PTY_API["window.pty.create()"]
    end

    subgraph "Preload Script (Bridge)"
        PTY_API -- "ipcRenderer.invoke" --> IPC["'pty:create'"]
    end

    subgraph "Main Process (Node.js)"
        IPC --> PTY_SPAWN["node-pty spawn()"]
        PTY_SPAWN --> PTY_MAP["ptys Map&lt;id, IPty&gt;"]
    end
```
**Sources:** [packages/codium/sources/app/state.ts:1-19](), [packages/codium/sources/boot/preload/index.ts:30-49](), [packages/codium/sources/boot/main/index.ts:28-59]()

---

## Styling & Themes

The application uses Tailwind CSS for utility styling and CSS Variables for theme management. Themes are defined in `index.css` under `.electron-dark` and `.electron-light` classes.

### Theme Synchronization
The `useTheme` hook ([packages/codium/sources/theme.ts]()) listens for theme updates from the Electron Main process via `window.theme.onUpdate`. When the system theme changes or the user manually toggles it in `AppearanceSettings`, the hook applies the appropriate class to the `<html>` element.

**Theme Variable Definitions:**
*   **Surface Colors:** `--color-background-surface`, `--color-background-panel`.
*   **Accents:** `--color-accent-blue`, `--color-accent-purple`.
*   **Borders:** `--color-border`, `--color-border-heavy`.

**Sources:** [packages/codium/sources/index.css:1-61](), [packages/codium/sources/boot/preload/index.ts:7-16](), [packages/codium/sources/boot/main/index.ts:8-24]()

---

## Terminal & Chat Integration

### Terminal Management
Terminals are treated as first-class entities. When a terminal is created, it is added to the `terminalsAtom`. The `TerminalHost` component ([packages/codium/sources/app/components/terminal/TerminalHost.tsx]()) renders the actual terminal emulator, while the sidebar provides the management interface.

### Chat Interface
The `ChatPage` ([packages/codium/sources/app/pages/Chat.tsx]()) and `NewChatPage` ([packages/codium/sources/app/pages/NewChat.tsx]()) utilize a `Composer` component for user input. The `Composer` uses `ComposerEditor` for rich text input and handles submission by navigating to specific chat IDs.

**Sources:** [packages/codium/sources/app/components/MainSidebar.tsx:92-112](), [packages/codium/sources/app/pages/NewChat.tsx:5-21](), [packages/codium/sources/app/layouts/MainLayout.tsx:24-31]()

---

# Page: Build System & Release

# Build System & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cli-smoke-test.yml](.github/workflows/cli-smoke-test.yml)
- [.github/workflows/typecheck.yml](.github/workflows/typecheck.yml)
- [.npmrc](.npmrc)
- [docs/plans/session-protocol-impl.md](docs/plans/session-protocol-impl.md)
- [packages/happy-app/package.json](packages/happy-app/package.json)
- [packages/happy-app/release.cjs](packages/happy-app/release.cjs)
- [packages/happy-app/sources/sync/apiSocket.ts](packages/happy-app/sources/sync/apiSocket.ts)
- [packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts](packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts)
- [packages/happy-app/sources/sync/sync.ts](packages/happy-app/sources/sync/sync.ts)
- [scripts/release.cjs](scripts/release.cjs)

</details>



This document describes the monorepo build system, dependency management, CI/CD workflows, and package release processes. The Happy monorepo uses `pnpm` workspaces to manage seven packages with interdependent build pipelines and coordinated release orchestration.

For development environment setup and local builds, see [Development](#11). For Docker deployment builds, see [Docker Build Pipeline](#10.5). For package-specific implementation details, see the individual component pages: [CLI Tool (happy-cli)](#4), [Remote Agent CLI (happy-agent)](#6), [Mobile & Web App (happy-app)](#7), [Server (happy-server)](#8), [Codium Desktop App](#9).

---

## Monorepo Architecture

The Happy repository is a `pnpm` workspace monorepo with seven packages and centralized build tooling.

### Workspace Structure

```mermaid
graph TB
    Root["monorepo root<br/>package.json"]
    
    subgraph "Packages"
        Wire["happy-wire<br/>Shared protocol types"]
        CLI["happy-cli<br/>Published as happy-coder"]
        Agent["happy-agent<br/>Published as @slopus/agent"]
        Server["happy-server<br/>Backend API"]
        App["happy-app<br/>React Native/Expo"]
        Logs["happy-app-logs<br/>Log aggregation"]
        Codium["codium<br/>Electron Desktop App"]
    end
    
    subgraph "Build Scripts"
        Release["scripts/release.cjs<br/>Release orchestrator"]
        Postinstall["scripts/postinstall.cjs<br/>Build automation"]
    end
    
    Root -->|"pnpm-workspace.yaml"| Wire
    Root -->|"pnpm-workspace.yaml"| CLI
    Root -->|"pnpm-workspace.yaml"| Agent
    Root -->|"pnpm-workspace.yaml"| Server
    Root -->|"pnpm-workspace.yaml"| App
    Root -->|"pnpm-workspace.yaml"| Logs
    Root -->|"pnpm-workspace.yaml"| Codium
    
    CLI -.->|"depends on"| Wire
    Agent -.->|"depends on"| Wire
    Server -.->|"depends on"| Wire
    App -.->|"depends on"| Wire
    Codium -.->|"depends on"| Wire
    
    Root -->|"scripts.release"| Release
    Root -->|"scripts.postinstall"| Postinstall
    
    Release -->|"pnpm --filter X run release"| CLI
    Release -->|"pnpm --filter X run release"| Agent
    Release -->|"pnpm --filter X run release"| App
```

**Sources:** [scripts/release.cjs:13-48](), [packages/happy-app/package.json:69]()

The root configuration defines workspace paths and delegates commands to individual packages. The `packageManager` field enforces `pnpm` for deterministic dependency resolution.

### Build Tool Chain

| Package | Build Tool | Entry Point | Output Format |
|---------|-----------|-------------|---------------|
| `happy-wire` | `tsc` | `src/index.ts` | CommonJS + ESM dual-build |
| `happy-cli` | `pkgroll` | `src/index.ts` | CommonJS + ESM with type declarations |
| `happy-agent` | `pkgroll` | `src/index.ts` | CommonJS + ESM with type declarations |
| `happy-server` | `tsc` | `src/index.ts` | CommonJS |
| `happy-app` | `expo` | `index.ts` | Platform-specific bundles |
| `codium` | `electron-vite` | `src/main/index.ts` | Electron Main/Renderer bundles |

**Sources:** [packages/happy-app/package.json:6](), [.github/workflows/cli-smoke-test.yml:40]()

All packages use TypeScript for consistency. The `pkgroll` tool generates dual CommonJS/ESM builds for CLI tools, while `expo` handles platform-specific bundling for iOS, Android, and web. `electron-vite` manages the specialized three-process build for the Codium desktop app.

---

## Build Dependency Graph

The build system enforces a specific dependency order to ensure shared types are available before dependent packages compile.

```mermaid
graph LR
    Wire["happy-wire<br/>pnpm build"]
    CLI["happy-cli<br/>pnpm build"]
    Agent["happy-agent<br/>pnpm build"]
    Server["happy-server<br/>pnpm build"]
    App["happy-app<br/>expo prebuild"]
    Codium["codium<br/>pnpm build"]
    
    Wire --> CLI
    Wire --> Agent
    Wire --> Server
    Wire --> App
    Wire --> Codium
    
    CLI -->|"postinstall hook"| Patch["patch-package<br/>Apply native fixes"]
    App -->|"postinstall hook"| Skia["setup-skia-web<br/>Web assets"]
    
    style Wire fill:#f0f0f0
```

**Sources:** [.github/workflows/cli-smoke-test.yml:40](), [packages/happy-app/package.json:24]()

The `happy-wire` package must build first because all other packages import its type definitions. The `scripts/postinstall.cjs` script (and associated package-level scripts) ensures the environment is ready after `pnpm install`.

### Environment Variable Control

Build optimization is controlled via environment variables:

| Variable | Purpose | Effect |
|----------|---------|--------|
| `SKIP_HAPPY_WIRE_BUILD` | Skip wire package rebuild | Docker layer caching optimization |
| `HAPPY_HOME_DIR` | Isolate runtime data | Enables stable vs dev mode isolation |
| `APP_ENV` | App build variant | Controls `development`/`preview`/`production` configs |

**Sources:** [packages/happy-app/package.json:27-35]()

---

## Package Distribution Strategy

Each package has a distinct distribution strategy based on its target audience.

### Distribution Matrix

```mermaid
graph TB
    subgraph "npm Registry"
        NPMCli["happy-coder<br/>Public package"]
        NPMAgent["@slopus/agent<br/>Public package"]
    end
    
    subgraph "App Stores"
        AppStore["App Store<br/>iOS"]
        PlayStore["Google Play<br/>Android"]
    end
    
    subgraph "Web Hosting"
        WebApp["app.happy.engineering<br/>Nginx static"]
    end
    
    subgraph "Docker Hub"
        DockerStandalone["happy-standalone<br/>PGlite embedded"]
        DockerServer["happy-server<br/>External DB"]
    end
    
    CLI["happy-cli"] --> NPMCli
    Agent["happy-agent"] --> NPMAgent
    
    App["happy-app"] --> AppStore
    App --> PlayStore
    App --> WebApp
    
    Server["happy-server"] --> DockerStandalone
    Server --> DockerServer
```

**Sources:** [packages/happy-app/package.json:10-17](), [.github/workflows/cli-smoke-test.yml:45-48]()

The CLI and Agent packages publish to npm. The app distributes via app stores (EAS builds) and web hosting (Expo export). The server deploys via Docker images in standalone or distributed configurations.

---

## Workspace Scripts

The root configuration defines delegation scripts that forward commands to workspace packages using `pnpm --filter`.

For details, see [Workspace Scripts](#10.1).

---

## Dependency Management

The monorepo uses `pnpm` with a `pnpm-lock.yaml` file for deterministic resolution. Native modules like `node-pty` and `better-sqlite3` require specific `onlyBuiltDependencies` rules.

For details, see [Dependency Management](#10.2).

---

## CI/CD Pipeline Overview

The repository uses GitHub Actions for automated testing and validation. Workflows are path-filtered to run only when relevant files change.

### Workflow Trigger Matrix

```mermaid
graph TB
    subgraph "Triggers"
        Push["Push to main"]
        PR["Pull request"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Workflows"
        Smoke[".github/workflows/cli-smoke-test.yml<br/>Linux + Windows<br/>Node 20 + 24"]
        Typecheck[".github/workflows/typecheck.yml<br/>Ubuntu<br/>Node 20"]
    end
    
    subgraph "Path Filters"
        CLIPaths["packages/happy-cli/**"]
        AppPaths["packages/happy-app/**"]
    end
    
    Push --> Smoke
    PR --> Smoke
    Manual --> Smoke
    
    Push --> Typecheck
    PR --> Typecheck
    
    Smoke -->|"runs when changed"| CLIPaths
    Typecheck -->|"runs when changed"| AppPaths
```

**Sources:** [.github/workflows/cli-smoke-test.yml:3-14](), [.github/workflows/typecheck.yml:3-14]()

### CLI Smoke Test Steps

The smoke test workflow verifies that the package can be installed and executed:

1. Build package: `pnpm --filter happy build`
2. Pack tarball: `pnpm --filter happy pack`
3. Install globally: `npm install -g ./packages/happy-cli/*.tgz`
4. Test commands: `happy --help`, `happy --version`, `happy doctor`, `happy daemon status`

**Sources:** [.github/workflows/cli-smoke-test.yml:40-75]()

For detailed CI/CD configuration, see [CI/CD Workflows](#10.3).

---

## Release Orchestration Flow

The `scripts/release.cjs` script provides an interactive CLI for selecting which package to release, then delegates to that package's `release` script.

### Release Target Selection

```mermaid
stateDiagram-v2
    [*] --> ParseArgs: pnpm release
    
    ParseArgs --> FindTarget: Argument provided
    ParseArgs --> PromptUser: No argument
    
    PromptUser --> SelectTarget: Interactive menu
    SelectTarget --> FindTarget
    
    FindTarget --> RunRelease: Target found
    
    RunRelease --> ExecScript: pnpm --filter X run release
    ExecScript --> [*]: Exit with script status
```

**Sources:** [scripts/release.cjs:162-188]()

The release script scans workspace package.json files for packages defining a `release` script. Users can specify targets by short ID, npm package name, or workspace path.

### App Build Variants

The `happy-app` package supports multiple build configurations controlled by the `APP_ENV` environment variable, managed via `packages/happy-app/release.cjs`.

| Variant | Purpose | EAS Profile | Distribution |
|---------|---------|-------------|--------------|
| `development` | Local dev builds | `development` | Ad-hoc install |
| `preview` | Internal testing | `preview` | TestFlight |
| `production` | Public release | `production` | App Store |

**Sources:** [packages/happy-app/package.json:27-35](), [packages/happy-app/release.cjs:7-50]()

For detailed release process mechanics, see [Release Process](#10.4).

---

## Docker Build Pipeline

The server and standalone environments are distributed as Docker images. The pipeline utilizes multi-stage builds to compile `happy-wire` and install dependencies efficiently.

For details, see [Docker Build Pipeline](#10.5).

---

# Page: Workspace Scripts

# Workspace Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/session-protocol-impl.md](docs/plans/session-protocol-impl.md)
- [package.json](package.json)
- [packages/codium/.gitignore](packages/codium/.gitignore)
- [packages/codium/electron.vite.config.ts](packages/codium/electron.vite.config.ts)
- [packages/codium/package.json](packages/codium/package.json)
- [packages/codium/sources/app/components/terminal/TerminalHost.tsx](packages/codium/sources/app/components/terminal/TerminalHost.tsx)
- [packages/codium/sources/app/components/terminal/TerminalPane.tsx](packages/codium/sources/app/components/terminal/TerminalPane.tsx)
- [packages/codium/tsconfig.node.json](packages/codium/tsconfig.node.json)
- [packages/codium/tsconfig.web.json](packages/codium/tsconfig.web.json)
- [packages/happy-app/package.json](packages/happy-app/package.json)
- [packages/happy-app/release.cjs](packages/happy-app/release.cjs)
- [packages/happy-app/sources/sync/apiSocket.ts](packages/happy-app/sources/sync/apiSocket.ts)
- [packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts](packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts)
- [packages/happy-app/sources/sync/sync.ts](packages/happy-app/sources/sync/sync.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/release.cjs](scripts/release.cjs)

</details>



This document describes the root package scripts defined in the monorepo [package.json:1-59]() and their role in orchestrating workspace operations. The repository has migrated to `pnpm` as the primary package manager, utilizing its workspace filtering capabilities to delegate commands to individual packages.

## Script Overview

The root `package.json` defines several primary scripts that serve as the monorepo's operational interface. These are categorized into high-level application entry points, release automation, and environment management.

| Script | Command | Purpose |
|--------|---------|---------|
| `cli` | `pnpm --filter happy cli` | Delegates to `happy-cli` development mode |
| `release` | `node ./scripts/release.cjs` | Executes the release automation workflow |
| `web` | `pnpm --filter happy-app web` | Starts the Expo web development server |
| `codium` | `pnpm --filter codium dev` | Starts the Codium Electron app in dev mode |
| `app-logs` | `pnpm --filter happy-app-logs start` | Starts the centralized logging utility |
| `postinstall` | `node ./scripts/postinstall.cjs` | Runs post-dependency-installation tasks |

**Sources:** [package.json:4-10]()

## Script Execution Flow

The following diagram illustrates how root-level commands are dispatched either to specific scripts in the `scripts/` directory or delegated to workspace packages via `pnpm --filter`.

**Root Script Dispatcher**
```mermaid
graph TB
    User["Developer / CI System"]
    
    subgraph RootScripts["Root package.json Scripts"]
        CLI["pnpm cli"]
        Release["pnpm release"]
        Web["pnpm web"]
        Codium["pnpm codium"]
        Postinstall["pnpm postinstall (automatic)"]
    end
    
    subgraph PnpmDelegation["pnpm --filter Delegation"]
        CLI --> CLIFilter["pnpm --filter happy cli"]
        Web --> WebFilter["pnpm --filter happy-app web"]
        Codium --> CodiumFilter["pnpm --filter codium dev"]
    end
    
    subgraph DirectExecution["Direct Node Execution"]
        Release --> ReleaseScript["node ./scripts/release.cjs"]
        Postinstall --> PostinstallScript["node ./scripts/postinstall.cjs"]
    end
    
    subgraph TargetPackages["Target Packages"]
        CLIFilter --> HappyCLI["packages/happy-cli"]
        WebFilter --> HappyApp["packages/happy-app"]
        CodiumFilter --> CodiumApp["packages/codium"]
    end
    
    subgraph ScriptFiles["Logic Files"]
        ReleaseScript --> ReleaseCJS["scripts/release.cjs"]
        PostinstallScript --> PostinstallCJS["scripts/postinstall.cjs"]
    end
    
    User --> CLI
    User --> Release
    User --> Web
    User --> Codium
    PnpmInstall["pnpm install"] --> Postinstall
```
**Sources:** [package.json:4-10](), [scripts/release.cjs:1-7]()

## Release Orchestration

The `release` script executes `scripts/release.cjs`, which acts as a centralized orchestrator for publishing the various packages in the monorepo.

### Target Discovery
The script dynamically identifies "releasable" packages by:
1. Reading the root `workspaces.packages` list [scripts/release.cjs:14-15]().
2. Iterating through each workspace directory to find a `package.json` [scripts/release.cjs:22-30]().
3. Checking if the workspace `package.json` contains a `release` script [scripts/release.cjs:33-35]().

### Interactive vs. Non-Interactive
- **Interactive**: If run without arguments in a TTY, it uses `@inquirer/prompts` to let the user select a target [scripts/release.cjs:123-151]().
- **Non-Interactive**: Accepts a target ID (e.g., `happy-app`) and optional arguments to pass through to the underlying workspace script [scripts/release.cjs:169-185]().

### Release Execution Logic
Once a target is selected, the script ensures `release-it` is available if required [scripts/release.cjs:64-81](). It then executes the release via `pnpm --filter <workspaceName> run release`, augmenting the `PATH` to include both the root and workspace `node_modules/.bin` directories [scripts/release.cjs:83-114]().

**Sources:** [scripts/release.cjs:1-194](), [packages/happy-app/release.cjs:1-161]()

## Workspace Delegation Patterns

The system relies on `pnpm`'s workspace filtering to maintain a clean root interface while isolating package-specific build logic.

**Workspace Relationship Diagram**
```mermaid
classDiagram
    class MonorepoRoot {
        +pnpm cli
        +pnpm release
        +pnpm codium
        +pnpm postinstall
    }
    class HappyApp {
        +expo start
        +release.cjs
    }
    class Codium {
        +electron-vite dev
        +electron-vite build
    }
    class HappyCLI {
        +cli (development)
    }
    
    MonorepoRoot ..> HappyApp : --filter happy-app
    MonorepoRoot ..> Codium : --filter codium
    MonorepoRoot ..> HappyCLI : --filter happy
```

### Codium Development
The `codium` script delegates to `packages/codium`, which uses `electron-vite` for its build pipeline [packages/codium/package.json:8-9](). The root script `pnpm codium` is a shortcut for `pnpm --filter codium dev` [package.json:8]().

### Happy-App Development
The `web` script delegates to `packages/happy-app`, invoking `expo start --web` [packages/happy-app/package.json:11](). This is accessed at the root via `pnpm web` [package.json:7]().

**Sources:** [package.json:7-8](), [packages/codium/package.json:7-12](), [packages/happy-app/package.json:5-42]()

## Environment Management Scripts

The root `package.json` includes a comprehensive suite of `env:*` scripts used to manage local development stacks and testing environments. These scripts wrap the `environments/environments.ts` utility using `tsx`.

| Script | Purpose |
|--------|---------|
| `env:new` / `env:use` | Manage isolated local environment configurations [package.json:11-13](). |
| `env:up` / `env:down` | Spin up or tear down the environment infrastructure [package.json:22-24](). |
| `env:server` / `env:web` | Run specific components within the active environment context [package.json:16-17](). |
| `env:cli` | Execute the CLI against the environment's data directory [package.json:20](). |

**Sources:** [package.json:11-25]()

## Package Manager Enforcement

The monorepo enforces the use of `pnpm` via the `packageManager` field:

```json
"packageManager": "pnpm@10.11.0"
```

This ensures deterministic dependency resolution across development environments and CI. Additionally, the `pnpm.onlyBuiltDependencies` field is used to explicitly allow native module compilation for critical packages such as `node-pty`, `better-sqlite3`, and `electron` [package.json:44-57]().

**Sources:** [package.json:38-58]()

## Postinstall Automation

The `postinstall` script [package.json:10]() executes `scripts/postinstall.cjs`. This script is responsible for:
1. Applying local patches to dependencies (e.g., fixes for `pglite` or `livekit`).
2. Building `@slopus/happy-wire` to ensure shared protocol types and encryption logic are available to other packages [package.json:33]().
3. Running package-specific post-installation hooks, such as `patch-package` in `happy-app` [packages/happy-app/package.json:24]().

**Sources:** [package.json:10](), [packages/happy-app/package.json:24]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/codium/.gitignore](packages/codium/.gitignore)
- [packages/codium/electron.vite.config.ts](packages/codium/electron.vite.config.ts)
- [packages/codium/package.json](packages/codium/package.json)
- [packages/codium/sources/app/components/terminal/TerminalHost.tsx](packages/codium/sources/app/components/terminal/TerminalHost.tsx)
- [packages/codium/sources/app/components/terminal/TerminalPane.tsx](packages/codium/sources/app/components/terminal/TerminalPane.tsx)
- [packages/codium/tsconfig.node.json](packages/codium/tsconfig.node.json)
- [packages/codium/tsconfig.web.json](packages/codium/tsconfig.web.json)
- [packages/happy-app/app.config.js](packages/happy-app/app.config.js)
- [packages/happy-app/sources/realtime/RealtimeProvider.tsx](packages/happy-app/sources/realtime/RealtimeProvider.tsx)
- [packages/happy-app/sources/realtime/RealtimeProvider.web.tsx](packages/happy-app/sources/realtime/RealtimeProvider.web.tsx)
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx](packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx)
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx](packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx)
- [packages/happy-app/sources/realtime/types.ts](packages/happy-app/sources/realtime/types.ts)
- [packages/happy-app/sources/sync/storage.ts](packages/happy-app/sources/sync/storage.ts)
- [patches/fix-livekit-room-reuse.cjs](patches/fix-livekit-room-reuse.cjs)
- [patches/fix-pglite-prisma-bytes.cjs](patches/fix-pglite-prisma-bytes.cjs)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/postinstall.cjs](scripts/postinstall.cjs)

</details>



This page documents the dependency management strategy in the Happy monorepo, including pnpm workspace configuration, onlyBuiltDependencies rules for native modules, lockfile management, and patch application. It covers how dependencies are installed, resolved, and maintained across the seven workspace packages.

For information about the overall monorepo structure and build scripts, see [10.1 Workspace Scripts](). For Docker-specific dependency installation, see [10.5 Docker Build Pipeline]().

---

## pnpm Workspace Configuration

The Happy monorepo uses **pnpm 10.11.0** workspaces to manage dependencies across seven packages. The root `package.json` defines the workspace structure and shared dependency management rules.

### Workspace Package Definitions

```mermaid
graph TB
    Root["Root package.json<br/>workspaces.packages"]
    
    App["packages/happy-app<br/>React Native/Expo"]
    Agent["packages/happy-agent<br/>@slopus/agent CLI"]
    CLI["packages/happy-cli<br/>happy-coder wrapper"]
    Server["packages/happy-server<br/>Backend API"]
    Wire["packages/happy-wire<br/>Shared protocol types"]
    Logs["packages/happy-app-logs<br/>Log viewer"]
    Codium["packages/codium<br/>Electron Desktop App"]
    
    Root --> App
    Root --> Agent
    Root --> CLI
    Root --> Server
    Root --> Wire
    Root --> Logs
    Root --> Codium
    
    App -.->|depends on| Wire
    Agent -.->|depends on| Wire
    CLI -.->|depends on| Wire
    Server -.->|depends on| Wire
    Codium -.->|uses| Electron["electron<br/>node-pty<br/>better-sqlite3"]
    App -.->|uses| Native["react-native-libsodium<br/>expo-audio"]
```

**Sources:** [package.json:27-37](), [packages/codium/package.json:1-35]()

The workspace configuration declares seven packages in the `workspaces.packages` array [package.json:27-37](). Each package maintains its own `package.json` with specific dependencies, but pnpm uses a content-addressable store to share packages efficiently across the monorepo.

### Package Manager Enforcement

```json
"packageManager": "pnpm@10.11.0"
```

The `packageManager` field enforces the pnpm version via Corepack, ensuring consistent dependency resolution across all development and CI environments [package.json:58]().

---

## Native Module Execution Rules

Happy relies on several native modules that require compilation or execution of install scripts. pnpm's `onlyBuiltDependencies` configuration provides a security sandbox by explicitly allow-listing packages permitted to run build scripts.

### Built Dependencies Configuration

| Package | Purpose | Package Usage |
|---------|---------|---------------|
| `node-pty` | Pseudo-terminal interface | `codium` [packages/codium/package.json:89]() |
| `better-sqlite3` | High-performance SQLite | `codium` [packages/codium/package.json:72]() |
| `electron` | Desktop application framework | `codium` [packages/codium/package.json:26]() |
| `@more-tech/react-native-libsodium` | Native encryption | `happy-app` [packages/happy-app/app.config.js:105]() |
| `prisma` / `@prisma/client` | Database ORM | `happy-server` [package.json:46-54]() |
| `sharp` | Image processing | Root [package.json:55]() |

**Sources:** [package.json:44-56]()

### Codium Externalization
In the `codium` package, native dependencies like `node-pty` and `better-sqlite3` are managed through the `externalizeDepsPlugin` in `electron.vite.config.ts` [packages/codium/electron.vite.config.ts:8-16](). This ensures that these native modules are not bundled into the Electron frontend but are instead loaded via the Node.js runtime in the Main and Preload processes.

---

## Deterministic Dependency Resolution

The `pnpm-lock.yaml` file [pnpm-lock.yaml:1-12]() ensures deterministic dependency installation across all environments. pnpm generates this file to lock all transitive dependencies to specific versions and integrity hashes.

### Dependency Overrides
To resolve version conflicts or security vulnerabilities, the monorepo uses the `pnpm.overrides` field:

```json
"pnpm": {
    "overrides": {
        "whatwg-url": "14.2.0",
        "parse-path": "7.0.3",
        "@types/parse-path": "7.0.3"
    }
}
```

**Sources:** [package.json:38-43](), [pnpm-lock.yaml:7-10]()

These overrides force all packages in the monorepo to use specific versions of problematic transitive dependencies, such as `whatwg-url`, which is frequently a source of conflicts between React Native and Node.js environments.

---

## Patch Management

The monorepo applies runtime patches to third-party packages to fix bugs or incompatibilities. Patches are stored in the `patches/` directory and applied automatically via the `postinstall` hook.

### Postinstall Execution Flow

```mermaid
sequenceDiagram
    participant PNPM as "pnpm install"
    participant PostInstall as "scripts/postinstall.cjs"
    participant Patch1 as "patches/fix-pglite-prisma-bytes.cjs"
    participant Patch2 as "patches/fix-livekit-room-reuse.cjs"
    participant Wire as "@slopus/happy-wire build"
    
    PNPM->>PostInstall: node scripts/postinstall.cjs
    PostInstall->>Patch1: require()
    Patch1->>PostInstall: Patched pglite-prisma-adapter
    PostInstall->>Patch2: require()
    Patch2->>PostInstall: Patched @livekit/components-react
    
    alt SKIP_HAPPY_WIRE_BUILD != 1
        PostInstall->>Wire: pnpm --filter @slopus/happy-wire build
        Wire-->>PostInstall: Done
    else SKIP_HAPPY_WIRE_BUILD == 1
        PostInstall->>PostInstall: Skip Build
    end
```

**Sources:** [package.json:10](), [scripts/postinstall.cjs:1-15]()

### LiveKit & ElevenLabs Patches
The `fix-livekit-room-reuse.cjs` patch addresses two critical issues in the voice communication stack:

1.  **Stale Room Reuse**: Patches `@livekit/components-react` to include the `token` in the `useEffect` dependency array of `useLiveKitRoom`, preventing silent reconnection failures [patches/fix-livekit-room-reuse.cjs:18-77]().
2.  **v1 RTC 404**: Forces `@elevenlabs/react-native` to use the v0 RTC path by setting `singlePeerConnection: false`, bypassing a 404 error on ElevenLabs' servers [patches/fix-livekit-room-reuse.cjs:79-121]().

### PGlite Prisma Adapter Patch
The `fix-pglite-prisma-bytes.cjs` patch modifies the `pglite-prisma-adapter` to ensure `Bytes` columns are correctly serialized as plain number arrays rather than `Uint8Array` objects, which Prisma cannot natively process across certain boundaries [scripts/postinstall.cjs:4]().

---

## Dependency Contexts

Dependencies are segmented by their runtime environment across the monorepo:

### Node.js (CLI & Server)
- **happy-cli**: Wraps AI agents using `node-pty` for terminal emulation [packages/codium/package.json:180]().
- **happy-server**: Uses `prisma` and `pglite` for database operations [package.json:46-54]().

### React Native (Mobile)
- **happy-app**: Uses Expo-specific plugins like `@more-tech/react-native-libsodium` and `@livekit/react-native-expo-plugin` [packages/happy-app/app.config.js:104-108]().
- Voice features are implemented using `@elevenlabs/react-native` [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:2]().

### Electron (Desktop)
- **codium**: Combines Node.js native modules (`node-pty`) with a React renderer [packages/codium/package.json:1-115]().
- Uses `electron-vite` for process-specific bundling [packages/codium/electron.vite.config.ts:1-38]().

### Web
- **happy-app (web)**: Uses `@elevenlabs/react` (the web-specific variant) and standard web APIs like `navigator.mediaDevices.getUserMedia` [packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx:2-33]().

**Sources:** [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:1-106](), [packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx:1-110](), [packages/codium/package.json:1-115]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cli-smoke-test.yml](.github/workflows/cli-smoke-test.yml)
- [.github/workflows/typecheck.yml](.github/workflows/typecheck.yml)
- [.npmrc](.npmrc)

</details>



## Purpose and Scope

This document describes the automated CI/CD workflows implemented via GitHub Actions in the Happy monorepo. These workflows ensure code quality and cross-platform compatibility through automated testing and type checking. The system focuses on validating the `happy-cli` (published as `happy-coder`) across different operating systems and Node.js runtimes, as well as ensuring type safety for the `happy-app`.

**Sources:** [.github/workflows/cli-smoke-test.yml:1-221](), [.github/workflows/typecheck.yml:1-37]()

---

## Workflow Architecture

The Happy repository implements two primary GitHub Actions workflows using `pnpm` as the package manager.

| Workflow | File | Purpose | Trigger Paths |
|----------|------|---------|---------------|
| **CLI Smoke Test** | `cli-smoke-test.yml` | Validates `happy-cli` installation and basic command execution on Linux and Windows | `packages/happy-cli/**`, workflow file |
| **Expo App Typecheck** | `typecheck.yml` | Validates TypeScript types in `happy-app` | `packages/happy-app/**`, workflow file |

Both workflows use **path-based filtering** to run only when relevant files change, optimizing CI resource usage.

**Sources:** [.github/workflows/cli-smoke-test.yml:1-15](), [.github/workflows/typecheck.yml:1-14]()

---

## Workflow Execution Flow

The following diagram maps the high-level CI triggers to the specific jobs and environments defined in the YAML configurations.

```mermaid
graph TB
    subgraph "Trigger_Events"
        Push["push: main"]
        PR["pull_request: main"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Path_Filters"
        CliPath["packages/happy-cli/**"]
        AppPath["packages/happy-app/**"]
    end
    
    subgraph "CLI_Smoke_Test_Workflow"
        CliMatrix["Strategy Matrix<br/>node-version: [20, 24]"]
        LinuxJob["smoke-test-linux<br/>ubuntu-latest"]
        WindowsJob["smoke-test-windows<br/>windows-latest"]
        
        CliMatrix --> LinuxJob
        CliMatrix --> WindowsJob
    end
    
    subgraph "Typecheck_Workflow"
        TypecheckJob["typecheck<br/>ubuntu-latest<br/>Node: 20<br/>timeout: 15m"]
    end
    
    Push --> CliPath
    PR --> CliPath
    Manual --> CliPath
    
    Push --> AppPath
    PR --> AppPath
    
    CliPath --> CliMatrix
    AppPath --> TypecheckJob
```

**Sources:** [.github/workflows/cli-smoke-test.yml:3-21](), [.github/workflows/typecheck.yml:3-18]()

---

## CLI Smoke Test Workflow

The `cli-smoke-test.yml` workflow validates that the `happy-cli` package can be built, packed, installed globally, and executed.

### Matrix Strategy

Both Linux and Windows jobs use a matrix strategy to test against multiple Node.js versions:

```yaml
strategy:
  matrix:
    node-version: [20, 24]
```

This ensures compatibility with both the current LTS and newer Node.js releases.

**Sources:** [.github/workflows/cli-smoke-test.yml:19-21](), [.github/workflows/cli-smoke-test.yml:81-83]()

### Linux Test Job Execution

The Linux job runs on `ubuntu-latest`. It follows a strict sequence to simulate a fresh user installation.

```mermaid
graph TD
    Start["pnpm install --frozen-lockfile"]
    Build["pnpm --filter happy build"]
    Pack["pnpm --filter happy pack"]
    Install["npm install -g ./*.tgz"]
    
    subgraph "Smoke_Tests"
        Help["happy --help"]
        Ver["happy --version"]
        Doc["happy doctor"]
        Daemon["happy daemon status"]
    end
    
    Start --> Build
    Build --> Pack
    Pack --> Install
    Install --> Help
    Help --> Ver
    Ver --> Doc
    Doc --> Daemon
```

1. **Dependency Management**: Uses `pnpm/action-setup@v4` and `actions/setup-node@v4` with `cache: 'pnpm'`.
2. **Build & Pack**: Runs `pnpm --filter happy build` followed by `pnpm --filter happy pack` to create a distributable tarball in `packages/happy-cli`.
3. **Global Installation**: Installs the resulting `.tgz` file globally via `npm install -g`.
4. **Command Validation**: Executes four core commands with `timeout` protection to ensure they don't hang.

**Sources:** [.github/workflows/cli-smoke-test.yml:27-77]()

---

## Windows Test Job Execution

The Windows job (`windows-latest`) addresses platform-specific binary resolution and pathing.

### Path and Binary Handling

Windows requires explicit path configuration for global npm binaries. The workflow uses `shell: cmd` to manipulate the environment:

```cmd
for /f "tokens=*" %%i in ('npm config get prefix') do set NPM_PREFIX=%%i
set PATH=%NPM_PREFIX%;%PATH%
```

**Sources:** [.github/workflows/cli-smoke-test.yml:145-154]()

### Debugging Infrastructure

Because Windows environments can be sensitive to line endings and path separators, the workflow includes extensive debugging:
- **NPM Prefix Check**: Validates the `NPM_PREFIX` and lists its contents.
- **Package Verification**: Checks for the existence of `node_modules\happy\dist`.
- **Encoding Check**: Uses PowerShell to dump the first 50 bytes of `happy.cmd` to verify line endings and file integrity.

**Sources:** [.github/workflows/cli-smoke-test.yml:112-142](), [.github/workflows/cli-smoke-test.yml:163-172]()

### Execution Logic

The test steps use a fallback mechanism to execute the binary, checking for `happy.cmd` in the prefix before falling back to a raw command call:

```cmd
if exist "%NPM_PREFIX%\happy.cmd" (
  "%NPM_PREFIX%\happy.cmd" --help
) else (
  happy --help
)
```

**Sources:** [.github/workflows/cli-smoke-test.yml:173-182]()

---

## TypeScript Typecheck Workflow

The `typecheck.yml` workflow focuses on the `happy-app` package (Expo/React Native).

### Configuration

- **Runner**: `ubuntu-latest`.
- **Node Version**: Fixed at `20`.
- **Command**: `pnpm --filter happy-app typecheck`.
- **Timeout**: 15 minutes to account for large TypeScript projects.

**Sources:** [.github/workflows/typecheck.yml:16-36]()

### Dependency Strategy

The workflow uses `pnpm install --frozen-lockfile` to ensure that the CI environment exactly matches the committed `pnpm-lock.yaml`.

**Sources:** [.github/workflows/typecheck.yml:32-33]()

---

## Path-Based Filtering Logic

To conserve CI minutes, workflows are only triggered when relevant files are modified.

### CLI Filters
Triggers on changes to:
- `packages/happy-cli/**`
- `.github/workflows/cli-smoke-test.yml`

**Sources:** [.github/workflows/cli-smoke-test.yml:6-13]()

### App Filters
Triggers on changes to:
- `packages/happy-app/**`
- `.github/workflows/typecheck.yml`

**Sources:** [.github/workflows/typecheck.yml:5-13]()

---

## Test Command Coverage

The smoke tests validate the following functional areas of the CLI:

| Command | Timeout | Validates |
|---------|---------|-----------|
| `happy --help` | 30s | CLI entry point, `commander` setup, and help text generation. |
| `happy --version` | 10s | `package.json` version extraction and display. |
| `happy doctor` | 30s | Environment diagnostics and dependency checks. |
| `happy daemon status` | 10s | Daemon communication logic and process state retrieval. |

**Sources:** [.github/workflows/cli-smoke-test.yml:50-75](), [.github/workflows/cli-smoke-test.yml:173-217]()

---

## Caching and Performance

The workflows utilize `pnpm`'s built-in caching features within GitHub Actions.

- **Setup**: `pnpm/action-setup@v4` installs the specific version of pnpm.
- **Node Integration**: `actions/setup-node@v4` with `cache: 'pnpm'` automatically caches the `pnpm` store based on the lockfile.
- **Hoisting**: The project uses `shamefully-hoist=true` and `node-linker=hoisted` in `.npmrc`, which ensures that global installations and builds in CI correctly find dependencies in the monorepo structure.

**Sources:** [.github/workflows/cli-smoke-test.yml:27-34](), [.github/workflows/typecheck.yml:23-30](), [.npmrc:1-2]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release/SKILL.md](.agents/skills/release/SKILL.md)
- [docs/plans/session-protocol-impl.md](docs/plans/session-protocol-impl.md)
- [packages/happy-app/package.json](packages/happy-app/package.json)
- [packages/happy-app/release.cjs](packages/happy-app/release.cjs)
- [packages/happy-app/sources/sync/apiSocket.ts](packages/happy-app/sources/sync/apiSocket.ts)
- [packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts](packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts)
- [packages/happy-app/sources/sync/sync.ts](packages/happy-app/sources/sync/sync.ts)
- [scripts/release.cjs](scripts/release.cjs)

</details>



This document describes the release pipeline for publishing packages in the Happy monorepo. The system provides a unified release interface that delegates to package-specific workflows, handling version management, git tagging, GitHub release creation, and publishing to npm or app stores.

For information about workspace scripts that invoke release commands, see [10.1](). For CI/CD automation that runs alongside releases, see [10.3]().

---

## Overview

The Happy monorepo contains multiple publishable packages with different release requirements:

| Package | Distribution | Release Mechanism |
|---------|--------------|-------------------|
| `happy-cli` (`happy-coder`) | npm | `release-it` or Claude Skill → npm registry |
| `happy-agent` (`@slopus/agent`) | npm | `release-it` → npm registry |
| `happy-app` | App Store/Play Store | EAS Build + Submit |
| `happy-app` | OTA Updates | EAS Update |
| `happy-server` | Docker images | Manual Docker build |
| `happy-wire` | npm (internal) | No release script |
| `codium` | Desktop | Electron build pipeline |

The release process is initiated from the repository root using `pnpm release`, which invokes `scripts/release.cjs` [scripts/release.cjs:1-194](). This script presents an interactive package selector or accepts a package identifier as an argument.

**Sources:** [scripts/release.cjs:1-194](), [packages/happy-app/package.json:13](), [.agents/skills/release/SKILL.md:1-225]()

---

## Release Orchestration Script

### Command Interface

The `scripts/release.cjs` script acts as a high-level router for the monorepo's various release targets.

```mermaid
graph TB
    User["User runs pnpm release"]
    Script["scripts/release.cjs"]
    
    User -->|"pnpm release"| Script
    User -->|"pnpm release -- happy-cli"| Script
    User -->|"pnpm release -- happy-app"| Script
    
    Script -->|"No arg provided"| Interactive["promptForTarget()"]
    Script -->|"Arg provided"| Direct["findTarget()"]
    
    Interactive -->|"Select from list"| Execute["runRelease(target)"]
    Direct -->|"Match target"| Execute
    
    Execute -->|"pnpm --filter X run release"| PackageScript["Package release script"]
    
    style Script stroke-dasharray: 5 5
```

**Package Selection Logic:**

The script scans workspace packages defined in the root configuration and filters for those with a `release` script in their `package.json` [scripts/release.cjs:13-48](). Each target is identified by:

- `id`: The package directory name (e.g., `happy-cli`, `happy-agent`) [scripts/release.cjs:39]()
- `workspaceName`: The npm package name (e.g., `happy-coder`, `@slopus/agent`) [scripts/release.cjs:40]()
- `workspacePath`: Relative path from repo root [scripts/release.cjs:41]()
- `requiresReleaseIt`: Boolean flag indicating if `release-it` is used [scripts/release.cjs:43]()

**Sources:** [scripts/release.cjs:13-48](), [scripts/release.cjs:50-57](), [scripts/release.cjs:162-188]()

### Target Discovery and Execution

The script sets up the `PATH` environment variable to include both workspace-local and root `node_modules/.bin` directories, ensuring binaries like `release-it` or `eas` can be found regardless of where they are hoisted [scripts/release.cjs:96-100]().

```mermaid
sequenceDiagram
    participant U as User
    participant R as release.cjs
    participant W as Workspace
    participant PS as Package Script (release.cjs/release-it)
    participant Ext as External (npm/EAS/GH)

    U->>R: pnpm release -- happy-app
    R->>R: findTarget('happy-app')
    R->>W: pnpm --filter happy-app run release
    W->>PS: node ./release.cjs
    PS->>Ext: Trigger Build/Publish
    Ext-->>U: Success/Failure
```

**Sources:** [scripts/release.cjs:83-121](), [scripts/release.cjs:59-81]()

---

## AI-Native Release (CLI)

The `happy-cli` (published as `happy-coder`) release process has transitioned to a Claude Code-native experience defined in the `release` skill [.agents/skills/release/SKILL.md:1-225]().

### Release Operator Flow
When an operator invokes the release skill, the system follows a structured 11-step pipeline:

1.  **State Gathering**: Checks `npm view happy dist-tags`, local version, and git status [.agents/skills/release/SKILL.md:42-58]().
2.  **Version Bump**: Edits `package.json` directly to avoid pnpm workspace protocol issues [.agents/skills/release/SKILL.md:70-74]().
3.  **Build**: Runs `pnpm --filter happy run build` [.agents/skills/release/SKILL.md:76-81]().
4.  **Unit Test**: Executes `vitest run --project unit` as the primary gate [.agents/skills/release/SKILL.md:85-94]().
5.  **Publish**: Uses `pnpm publish --tag {channel} --no-git-checks --ignore-scripts` [.agents/skills/release/SKILL.md:97-105]().
6.  **Git Tagging**: Creates tags using the `cli-X.Y.Z` namespace [.agents/skills/release/SKILL.md:116-122]().
7.  **GitHub Release**: Uses `gh release create` with auto-generated notes [.agents/skills/release/SKILL.md:135-140]().

### Tag Namespacing
To support multiple release streams in a single repo, Happy uses specific prefixes:
- **CLI**: `cli-X.Y.Z` [.agents/skills/release/SKILL.md:37]()
- **Native**: `native-<runtime-version>` [.agents/skills/release/SKILL.md:38]()
- **OTA**: `ota-<ota-version>` [.agents/skills/release/SKILL.md:39]()

**Sources:** [.agents/skills/release/SKILL.md:29-152]()

---

## Mobile & Web App Releases (happy-app)

The `happy-app` package uses a dedicated `packages/happy-app/release.cjs` script to manage Expo Application Services (EAS) builds and Over-The-Air (OTA) updates [packages/happy-app/release.cjs:1-160]().

### Release Action Matrix

| Action ID | Description | Scripts Triggered |
|-----------|-------------|-------------------|
| `developer-build` | Dev/Preview builds + TestFlight | `release:build:developer` |
| `appstore-build` | Production builds + Auto-submit | `release:build:appstore` |
| `ota-preview` | JS update to preview channel | `release:ota:preview` |
| `ota-release` | JS update to production channel | `release:ota:release` |

**Sources:** [packages/happy-app/release.cjs:7-50](), [packages/happy-app/package.json:14-22]()

### OTA Update Pipeline
OTA updates allow for immediate patching of the React Native bundle without a full App Store review.

```mermaid
graph LR
    Start["pnpm release ota-preview"]
    Changelog["parseChangelog.ts"]
    Check["pnpm typecheck"]
    EAS["eas update --branch preview"]
    
    Start --> Changelog
    Changelog --> Check
    Check --> EAS
```

The `ota:production` command triggers a GitHub Actions workflow `ota.yaml` for automated deployment [packages/happy-app/package.json:22]().

**Sources:** [packages/happy-app/package.json:18-22](), [packages/happy-app/release.cjs:39-49]()

---

## Versioning and Registry Configuration

### npm Configuration
The CLI and Agent packages are published to the public npm registry.

- **CLI Package**: `happy-coder` (from `packages/happy-cli`) [.agents/skills/release/SKILL.md:19-32]()
- **Agent Package**: `@slopus/agent` (from `packages/happy-agent`)

### Version Verification
The release process includes a mandatory smoke check where `happy --version` is executed locally after installation to ensure the baked-in version matches the npm metadata [.agents/skills/release/SKILL.md:142-152]().

**Sources:** [.agents/skills/release/SKILL.md:142-152](), [packages/happy-app/sources/sync/apiSocket.ts:8-15]()

---

## Server and Web Infrastructure

### Server Release
The `happy-server` is distributed as a Docker image. The release involves building the multi-stage Dockerfile and deploying to K8s via TeamCity [.agents/skills/release/SKILL.md:22]().

### Web Release
The web version of `happy-app` follows a separate pipeline:
1. `expo export --platform web`
2. Wrap in `nginx:alpine` static serve
3. Docker build and push to `docker.korshakov.com/happy-app:{version}`
4. Deployment to K8s via TeamCity (`Lab_HappyWeb`) [.agents/skills/release/SKILL.md:209-220]().

**Sources:** [.agents/skills/release/SKILL.md:207-220]()

---

# Page: Docker Build Pipeline

# Docker Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.server](Dockerfile.server)
- [Dockerfile.webapp](Dockerfile.webapp)
- [packages/happy-server/deploy/base/kustomization.yaml](packages/happy-server/deploy/base/kustomization.yaml)
- [packages/happy-server/deploy/handy.yaml](packages/happy-server/deploy/handy.yaml)
- [packages/happy-server/deploy/overlays/local/minio.yaml](packages/happy-server/deploy/overlays/local/minio.yaml)
- [packages/happy-server/deploy/overlays/local/postgres.yaml](packages/happy-server/deploy/overlays/local/postgres.yaml)
- [packages/happy-server/deploy/overlays/local/secrets.yaml](packages/happy-server/deploy/overlays/local/secrets.yaml)

</details>



The Docker build pipeline provides containerized deployment options for the Happy platform through three distinct Dockerfile configurations. These multi-stage builds handle workspace dependency resolution, package compilation, and runtime environment setup using `pnpm` workspace orchestration.

## Multi-Stage Build Architecture

All three Dockerfiles follow a consistent multi-stage pattern: a `deps` stage for dependency installation, a `builder` stage for compilation, and a `runner` stage for the final runtime image. This separation minimizes final image size and isolates build-time dependencies from runtime requirements.

```mermaid
graph TB
    subgraph "Stage 1: deps [node:20]"
        BaseImage["node:20 Base Image"]
        BaseImage --> CopyPackageJSON["Copy package.json<br/>pnpm-lock.yaml<br/>pnpm-workspace.yaml"]
        CopyPackageJSON --> CreateDirs["mkdir packages/*"]
        CreateDirs --> CopyPackageJSONs["Copy all<br/>packages/*/package.json"]
        CopyPackageJSONs --> CopyPostinstall["Copy postinstall requirements<br/>patches/<br/>prisma/<br/>scripts/<br/>tools/"]
        CopyPostinstall --> PnpmInstall["pnpm install --frozen-lockfile<br/>SKIP_HAPPY_WIRE_BUILD=1"]
    end
    
    subgraph "Stage 2: builder"
        PnpmInstall --> CopySource["Copy package source<br/>happy-wire/<br/>happy-server/ or happy-app/"]
        CopySource --> BuildWire["pnpm --filter @slopus/happy-wire build"]
        BuildWire --> BuildPackage["pnpm --filter <package> build<br/>or expo export"]
    end
    
    subgraph "Stage 3: runner"
        BuildPackage --> RuntimeImage["Runtime Base Image<br/>node:20-slim or nginx:alpine"]
        RuntimeImage --> CopyArtifacts["COPY --from=builder<br/>node_modules/<br/>packages/happy-wire/<br/>packages/happy-server/"]
        CopyArtifacts --> SetEnv["ENV NODE_ENV=production<br/>DATA_DIR, PGLITE_DIR"]
        SetEnv --> ExposePort["EXPOSE 3005/3000/80"]
        ExposePort --> CMD["CMD start command"]
    end
```

**Sources:** [Dockerfile:4-61](), [Dockerfile.server:1-60](), [Dockerfile.webapp:1-100]()

## Standalone Server Build

The standalone server build ([Dockerfile]()) creates a self-contained image with an embedded PGlite database and local filesystem storage. This configuration is designed for single-container deployments without external dependencies.

### Stage 1: Dependency Installation

The `deps` stage installs build tools and workspace dependencies. It explicitly enables `corepack` to use `pnpm@10.11.0` as defined in the repository requirements [Dockerfile:8-9]().

```mermaid
graph LR
    Start["FROM node:20"] --> InstallBuildTools["apt-get install<br/>python3<br/>make<br/>g++<br/>build-essential"]
    InstallBuildTools --> SetupWorkspace["Create packages/*<br/>directories"]
    SetupWorkspace --> CopyManifests["Copy package.json files<br/>for all workspaces"]
    CopyManifests --> CopyPostinstallDeps["Copy patches/<br/>prisma/<br/>scripts/<br/>tools/"]
    CopyPostinstallDeps --> Install["SKIP_HAPPY_WIRE_BUILD=1<br/>pnpm install<br/>--frozen-lockfile"]
```

The environment variable `SKIP_HAPPY_WIRE_BUILD=1` prevents premature compilation of `@slopus/happy-wire` during the `pnpm install` postinstall phase before source code is copied [Dockerfile:30]().

**Sources:** [Dockerfile:5-30]()

### Stage 2: Builder

The `builder` stage compiles TypeScript packages using `pnpm` filters to target specific workspaces:

| Task | Command | Output |
|------|---------|--------|
| Copy wire source | `COPY packages/happy-wire` | Source for protocol definitions |
| Copy server source | `COPY packages/happy-server` | Source for server implementation |
| Build wire | `pnpm --filter @slopus/happy-wire build` | Compiled protocol types [Dockerfile:38]() |
| Build server | `pnpm --filter happy-server build` | Compiled server application [Dockerfile:39]() |

**Sources:** [Dockerfile:33-39]()

### Stage 3: Runtime

The runtime stage uses `node:20-slim` and configures the standalone environment with `ffmpeg` for media processing [Dockerfile:46]().

```mermaid
graph TB
    Base["FROM node:20-slim"] --> InstallRuntime["apt-get install ffmpeg curl"]
    InstallRuntime --> SetEnv["ENV NODE_ENV=production<br/>DATA_DIR=/data<br/>PGLITE_DIR=/data/pglite"]
    SetEnv --> CopyFromBuilder["COPY --from=builder<br/>node_modules/<br/>happy-wire/<br/>happy-server/"]
    CopyFromBuilder --> Volume["VOLUME /data"]
    Volume --> Expose["EXPOSE 3005"]
    Expose --> Command["CMD standalone.ts migrate && serve"]
```

The final `CMD` uses `tsx` to execute database migrations followed by the server startup using the `standalone.ts` entry point [Dockerfile:61]().

**Environment Variables:**
- `NODE_ENV=production`: Enables production optimizations [Dockerfile:48]().
- `DATA_DIR=/data`: Root directory for file storage [Dockerfile:49]().
- `PGLITE_DIR=/data/pglite`: PGlite database location [Dockerfile:50]().

**Sources:** [Dockerfile:42-61]()

## Dedicated Server Build

The dedicated server build ([Dockerfile.server]()) is designed for distributed deployments with external PostgreSQL and Redis. It uses a standard `node:20` image for the runner to ensure all native dependencies are available.

### Key Differences from Standalone

| Aspect | Standalone | Dedicated |
|--------|-----------|-----------|
| Base image (runner) | `node:20-slim` | `node:20` [Dockerfile.server:39]() |
| Runtime packages | `ffmpeg`, `curl` | `python3`, `ffmpeg` [Dockerfile.server:44]() |
| Exposed port | 3005 | 3000 [Dockerfile.server:56]() |
| Database | PGlite (embedded) | PostgreSQL (external) |
| CMD | `standalone.ts migrate && serve` | `pnpm --filter happy-server start` [Dockerfile.server:60]() |

The dedicated build retains `python3` in the runtime stage for potential native module requirements [Dockerfile.server:44]().

**Sources:** [Dockerfile.server:1-60]()

## Web Application Build

The web application build ([Dockerfile.webapp]()) exports the Expo app as static files and serves them with Nginx.

### Stage 2: Expo Export

The builder stage accepts build-time arguments for third-party service configuration, mapping them to `EXPO_PUBLIC_` variables required by the Expo build process [Dockerfile.webapp:30-36]().

```mermaid
graph LR
    Args["ARG POSTHOG_API_KEY<br/>ARG REVENUE_CAT_STRIPE"] --> EnvVars["ENV NODE_ENV=production<br/>EXPO_PUBLIC_POSTHOG_API_KEY<br/>EXPO_PUBLIC_REVENUE_CAT_STRIPE"]
    EnvVars --> CopySource["COPY happy-wire/<br/>COPY happy-app/"]
    CopySource --> BuildWire["pnpm --filter @slopus/happy-wire build"]
    BuildWire --> ExpoExport["pnpm --filter happy-app exec expo export --platform web --output-dir dist"]
```

**Sources:** [Dockerfile.webapp:28-42]()

### Stage 3: Nginx Runtime

The runtime stage uses `nginx:alpine` and configures SPA routing. The configuration defines specific location blocks for Expo assets and handles client-side routing by falling back to `index.html` [Dockerfile.webapp:53-95]().

| Location | Behavior |
|----------|----------|
| `/_expo/` | Serve Expo framework files [Dockerfile.webapp:56]() |
| `/assets/` | Serve static assets [Dockerfile.webapp:61]() |
| `/` | Try URI, fallback to `/index.html` for SPA routing [Dockerfile.webapp:71-74]() |
| Error handlers | Custom 404 and 50x handling with index redirect [Dockerfile.webapp:84-94]() |

**Sources:** [Dockerfile.webapp:45-101]()

## Build Optimization & Workspace Logic

### SKIP_HAPPY_WIRE_BUILD Optimization

The `SKIP_HAPPY_WIRE_BUILD=1` flag is critical for the `deps` stage of all builds [Dockerfile:30](), [Dockerfile.server:27](), [Dockerfile.webapp:25](). It prevents the workspace postinstall scripts from attempting to compile `@slopus/happy-wire` before its source code has been copied into the container.

### Workspace Postinstall Requirements

Because `pnpm install` triggers postinstall scripts, specific files must be present in the `deps` stage:
- **Patches:** `packages/happy-app/patches` are required for applying fixes during install [Dockerfile:25]().
- **Prisma:** `packages/happy-server/prisma` is required for Prisma client generation [Dockerfile:26]().
- **CLI Tools:** `packages/happy-cli/scripts` and `packages/happy-cli/tools` are required for CLI-specific post-installation logic [Dockerfile:27-28]().

**Sources:** [Dockerfile:24-30](), [Dockerfile.server:21-27](), [Dockerfile.webapp:19-25]()

### Layer Caching Strategy

The Dockerfiles optimize caching by copying metadata before source code:
1. Copy root manifests (`package.json`, `pnpm-lock.yaml`, `pnpm-workspace.yaml`) [Dockerfile:12]().
2. Create package directories [Dockerfile:16]().
3. Copy workspace-specific `package.json` files [Dockerfile:18-22]().
4. Run `pnpm install` [Dockerfile:30]().

This ensures that the expensive `pnpm install` layer is only invalidated when dependencies change, not when source code changes.

**Sources:** [Dockerfile:12-30](), [Dockerfile.server:10-27](), [Dockerfile.webapp:8-25]()

## Deployment Artifacts

### Kubernetes Resources

The repository includes K8s manifests for deploying the dedicated server in a distributed environment:
- **handy.yaml**: Defines the `Deployment` with 3 replicas, `Service`, and `StatefulSet` for Redis [packages/happy-server/deploy/handy.yaml:1-141]().
- **PostgreSQL Overlay**: Local development setup using `postgres:16-alpine` [packages/happy-server/deploy/overlays/local/postgres.yaml:27]().
- **Minio Overlay**: Local S3-compatible storage for artifacts [packages/happy-server/deploy/overlays/local/minio.yaml:37]().

**Sources:** [packages/happy-server/deploy/handy.yaml:1-201](), [packages/happy-server/deploy/overlays/local/postgres.yaml:1-37](), [packages/happy-server/deploy/overlays/local/minio.yaml:1-55]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dev-environments.md](docs/dev-environments.md)
- [docs/plans/agent-sdk-upgrade-plan-mode-fix.md](docs/plans/agent-sdk-upgrade-plan-mode-fix.md)
- [environments/environments.ts](environments/environments.ts)
- [packages/happy-app-logs/package.json](packages/happy-app-logs/package.json)
- [packages/happy-app-logs/src/server.ts](packages/happy-app-logs/src/server.ts)
- [packages/happy-app-logs/tsconfig.json](packages/happy-app-logs/tsconfig.json)
- [packages/happy-app/sources/sync/gitStatusSync.ts](packages/happy-app/sources/sync/gitStatusSync.ts)
- [packages/happy-app/sources/sync/serverConfig.ts](packages/happy-app/sources/sync/serverConfig.ts)
- [packages/happy-cli/src/claude/claude.integration.test.ts](packages/happy-cli/src/claude/claude.integration.test.ts)
- [packages/happy-cli/src/claude/claudeRemote.ts](packages/happy-cli/src/claude/claudeRemote.ts)
- [packages/happy-cli/src/claude/planMode.integration.test.ts](packages/happy-cli/src/claude/planMode.integration.test.ts)
- [packages/happy-cli/src/testing/planModeTestFixture.ts](packages/happy-cli/src/testing/planModeTestFixture.ts)
- [packages/happy-cli/vitest.config.ts](packages/happy-cli/vitest.config.ts)

</details>



This document describes the tools, practices, and workflows for developing the Happy codebase. It covers workspace management, build commands, testing infrastructure, and release procedures for maintainers.

For detailed environment setup instructions, see [Environment Setup](#11.1). For testing specifics, see [Testing Infrastructure](#11.2). For postinstall automation, see [Postinstall Scripts & Patches](#11.3).

---

## Monorepo Structure

The Happy codebase is organized as a **pnpm workspace** monorepo (migrated from Yarn) containing seven primary packages.

```mermaid
graph TB
    Root["monorepo root<br/>(pnpm-workspace.yaml)"]
    
    subgraph "Packages"
        CLI["packages/happy-cli<br/>(happy-coder on npm)"]
        Agent["packages/happy-agent<br/>(@slopus/agent on npm)"]
        App["packages/happy-app<br/>(React Native / Expo)"]
        Server["packages/happy-server<br/>(Node.js / Express)"]
        Wire["packages/happy-wire<br/>(@slopus/happy-wire)"]
        Codium["packages/codium<br/>(Electron Desktop)"]
        Logs["packages/happy-app-logs<br/>(Log Receiver)"]
    end
    
    Root --> CLI
    Root --> Agent
    Root --> App
    Root --> Server
    Root --> Wire
    Root --> Codium
    Root --> Logs
    
    CLI -.->|depends on| Wire
    Agent -.->|depends on| Wire
    App -.->|depends on| Wire
    Server -.->|depends on| Wire
    Codium -.->|depends on| Wire
```

**Sources:** [package.json:1-20](), [packages/happy-app-logs/package.json:1-5]()

---

## Local Development Environments

Happy uses a sophisticated environment manager located in `environments/environments.ts` to spin up isolated local stacks. This allows developers to run the server, web app, and CLI in a sandboxed configuration with unique ports and data directories.

### Environment Lifecycle

| Command | Action |
|---------|--------|
| `pnpm env:new` | Generates a new named environment (e.g., `clever-ocean`) with unique ports. [environments/environments.ts:50-51]() |
| `pnpm env:use <name>` | Sets the active environment in `environments/data/current.json`. [environments/environments.ts:107-110]() |
| `pnpm env:cli` | Runs the CLI using the current environment's `HAPPY_HOME_DIR`. [docs/dev-environments.md:29-41]() |
| `pnpm env:server` | Starts the backend server on the environment's allocated port. [docs/dev-environments.md:9-9]() |

### Sandbox Isolation
Each environment is assigned:
- **Unique Ports:** Allocated dynamically via `allocatePort()`. [environments/environments.ts:57-72]()
- **Isolated Home:** `HAPPY_HOME_DIR` points to `environments/data/envs/<name>/cli/home`. [docs/dev-environments.md:15-15]()
- **Fixture Project:** A copy of the `lab-rat-todo-project` is provided for agent testing. [environments/environments.ts:145-150]()

**Sources:** [environments/environments.ts:12-18](), [docs/dev-environments.md:1-27]()

---

## Testing Infrastructure

Happy employs a multi-tiered testing strategy using **Vitest**, ranging from unit tests to heavy integration tests that interact with real AI models.

### Test Projects (happy-cli)
The `packages/happy-cli/vitest.config.ts` defines several test "projects" to isolate different behaviors:

| Project Name | Scope | Configuration |
|--------------|-------|---------------|
| `unit` | Core logic and utilities | `include: ['src/**/*.test.ts']` [packages/happy-cli/vitest.config.ts:13-15]() |
| `integration-empty` | Fresh session interactions | `setupFiles: ['./src/testing/integration.setup.empty.ts']` [packages/happy-cli/vitest.config.ts:24-35]() |
| `integration-plan-mode` | Permission flow validation | 180s timeout for Claude "Plan Mode" logic. [packages/happy-cli/vitest.config.ts:44-57]() |
| `integration-authenticated`| Daemon and account logic | `setupFiles: ['./src/testing/integration.setup.authenticated.ts']` [packages/happy-cli/vitest.config.ts:61-71]() |

### Integration Test Patterns
Integration tests often use the `createPlanModeFixture()` utility to generate temporary git repositories under `/tmp/` so that AI agents have a realistic workspace for file manipulation tests. [packages/happy-cli/src/testing/planModeTestFixture.ts:20-29]()

**Sources:** [packages/happy-cli/vitest.config.ts:1-95](), [packages/happy-cli/src/claude/planMode.integration.test.ts:1-12]()

---

## Development Utilities

### App Log Receiver (`happy-app-logs`)
For debugging the React Native application (especially on physical devices), a dedicated log receiver is available. It listens on port `8787` and writes incoming JSON logs to `~/.happy/app-logs/`.

```mermaid
sequenceDiagram
    participant App as happy-app (Mobile/Web)
    participant Receiver as happy-app-logs (Server)
    participant Disk as Local Filesystem
    
    App->>Receiver: POST /logs { timestamp, message, level }
    Receiver->>Receiver: formatTime(timestamp)
    Receiver->>Disk: write to .log file
    Receiver->>Disk: write to stdout
```

**Sources:** [packages/happy-app-logs/src/server.ts:6-23](), [packages/happy-app/sources/sync/serverConfig.ts:24-36]()

---

## Build & Release Process

### Postinstall Automation
The monorepo uses a `postinstall.cjs` script to automate critical setup tasks:
- **Patching:** Fixes issues in external dependencies like `pglite` (Prisma byte support) and `livekit-client`.
- **Binary Unpacking:** Ensures agent binaries (Claude/Codex) are ready for execution within the CLI package.

### Release Orchestration
Releases are managed via `scripts/release.cjs`, which provides an interactive prompt to select packages. It utilizes `release-it` to handle version bumping, git tagging, and NPM publishing.

**Sources:** [package.json:8-8](), [packages/happy-cli/package.json:69-69]()

---

## Child Pages
- [Environment Setup](#11.1) — Detailed guide on `pnpm env` and local configuration.
- [Testing Infrastructure](#11.2) — Deep dive into Vitest projects and integration fixtures.
- [Postinstall Scripts & Patches](#11.3) — Documentation on the automated patching system and binary distribution.

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dev-environments.md](docs/dev-environments.md)
- [environments/.gitignore](environments/.gitignore)
- [environments/environments.ts](environments/environments.ts)
- [environments/lab-rat-todo-project/README.md](environments/lab-rat-todo-project/README.md)
- [environments/lab-rat-todo-project/app.js](environments/lab-rat-todo-project/app.js)
- [environments/lab-rat-todo-project/index.html](environments/lab-rat-todo-project/index.html)
- [environments/lab-rat-todo-project/styles.css](environments/lab-rat-todo-project/styles.css)
- [environments/snapshots/.gitkeep](environments/snapshots/.gitkeep)
- [packages/happy-app-logs/package.json](packages/happy-app-logs/package.json)
- [packages/happy-app-logs/src/server.ts](packages/happy-app-logs/src/server.ts)
- [packages/happy-app-logs/tsconfig.json](packages/happy-app-logs/tsconfig.json)
- [packages/happy-app/sources/sync/serverConfig.ts](packages/happy-app/sources/sync/serverConfig.ts)

</details>



This document covers the initial setup of a development environment for contributing to the Happy codebase, including dependency installation, workspace building, development mode configuration, and the use of the local environment manager for isolated stacks.

---

## Prerequisites

Before setting up the development environment, ensure the following tools are installed:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| **Node.js** | 20.0.0 | JavaScript runtime |
| **pnpm** | 9.x | Package manager (enforced by `packageManager` field) |
| **Git** | Any recent | Version control |

**Optional dependencies:**
- **Claude CLI** - Required for testing `happy-cli` wrapper functionality.
- **Expo CLI** - Required for running `happy-app` on mobile/web platforms.

**Sources:** [package.json:28-28](), [packages/happy-cli/CONTRIBUTING.md:4-9]()

---

## Initial Repository Setup

### Clone and Install

```bash
# Clone the repository
git clone https://github.com/slopus/happy.git
cd happy

# Install all workspace dependencies
pnpm install
```

The `pnpm install` command automatically triggers the postinstall hook, which performs critical setup tasks such as building the protocol layer and applying compatibility patches.

**Sources:** [package.json:8-8](), [scripts/postinstall.cjs:1-10]()

---

## Postinstall Automation

### Postinstall Script Execution Flow

```mermaid
graph TB
    PNPMInstall["pnpm install"]
    PostinstallScript["scripts/postinstall.cjs"]
    CheckWire["Check happy-wire build status"]
    BuildWire["Build happy-wire package"]
    ApplyPatches["Apply patches/ directory"]
    FixPglite["fix-pglite-prisma-bytes.cjs"]
    UnpackTools["Unpack CLI tools (happy-cli)"]
    Complete["Installation complete"]

    PNPMInstall -->|"triggers"| PostinstallScript
    PostinstallScript --> CheckWire
    CheckWire -->|"not built"| BuildWire
    CheckWire -->|"already built"| ApplyPatches
    BuildWire --> ApplyPatches
    ApplyPatches --> FixPglite
    FixPglite --> UnpackTools
    UnpackTools --> Complete
```

The postinstall script performs the following tasks:
1. **Builds `happy-wire`**: Compiles the shared protocol types [scripts/postinstall.cjs:24-35]().
2. **Applies patches**: Fixes third-party package issues, such as the PGlite Prisma bytes fix [scripts/postinstall.cjs:54-65]().
3. **Unpacks CLI tools**: Extracts bundled binaries for agents [scripts/postinstall.cjs:67-75]().

**Sources:** [package.json:8-8](), [scripts/postinstall.cjs:1-80]()

---

## Workspace Architecture

### Monorepo Structure

Happy uses a pnpm workspace organization with seven primary packages:

| Package | Directory | Role |
|---------|-----------|------|
| `happy-app` | `packages/happy-app` | React Native/Expo mobile & web application |
| `happy-agent` | `packages/happy-agent` | Remote control CLI (@slopus/agent) |
| `happy-cli` | `packages/happy-cli` | Agent wrapper CLI (happy-coder) |
| `happy-server` | `packages/happy-server` | Backend API and WebSocket server |
| `happy-wire` | `packages/happy-wire` | Shared protocol and encryption types |
| `happy-app-logs` | `packages/happy-app-logs` | Local log receiver for mobile debugging |
| `codium` | `packages/codium` | Electron-based desktop application |

**Sources:** [package.json:10-21](), [packages/happy-app-logs/package.json:2-2]()

---

## Local Environment Manager (`pnpm env:*`)

The `environments/environments.ts` utility manages isolated local development stacks. This allows developers to run a full Happy stack (Server, Web, CLI) with isolated data directories and unique ports.

### Environment Management Flow

```mermaid
graph TD
    subgraph "Environment Manager (environments.ts)"
        NewEnv["pnpm env:new"] -->|"creates"| EnvData["environments/data/envs/&lt;name&gt;/"]
        EnvData -->|"contains"| EnvConfig["environment.json"]
        EnvData -->|"contains"| EnvSh["env.sh"]
        EnvData -->|"contains"| LabRat["project/ (Lab Rat Todo)"]
        
        UseEnv["pnpm env:use &lt;name&gt;"] -->|"updates"| CurrentJson["environments/data/current.json"]
    end

    subgraph "Execution"
        CLI_Run["pnpm env:cli"] -->|"reads"| CurrentJson
        CLI_Run -->|"injects"| EnvVars["HAPPY_HOME_DIR<br/>HAPPY_SERVER_URL<br/>HAPPY_PROJECT_DIR"]
        EnvVars -->|"launches"| HappyCLI["happy-cli binary"]
    end
```

### Key Functions
- **`allocatePort()`**: Dynamically finds available ports for the server and Expo [environments/environments.ts:57-72]().
- **`generateName()`**: Creates random human-readable names (e.g., `clever-ocean`) for environments [environments/environments.ts:49-51]().
- **`writeEnvironmentConfig()`**: Generates `env.sh` and `environment.json` within the environment directory [environments/environments.ts:117-129]().

### The Lab Rat Project
Every new environment includes a copy of the **Lab Rat Todo Project**. This is a lightweight, frontend-only fixture used to exercise coding agents without external dependencies [environments/lab-rat-todo-project/README.md:1-16]().

**Sources:** [environments/environments.ts:12-17](), [docs/dev-environments.md:5-28](), [environments/lab-rat-todo-project/README.md:1-10]()

---

## Development Mode Isolation

### Data Directory Isolation

The CLI supports side-by-side execution of stable and dev versions using `HAPPY_HOME_DIR` [docs/dev-environments.md:13-20]().

| Mode | Home Directory | Purpose |
|------|----------------|---------|
| **Stable** | `~/.happy` | Normal user operations |
| **Dev** | `~/.happy-dev` | Testing local changes |
| **Env Manager** | `environments/data/envs/<name>/cli/home` | Isolated testing stacks |

### Environment Wrapper
The script at `packages/happy-cli/scripts/env-wrapper.cjs` facilitates this isolation by setting the environment variables before executing the CLI binary.

**Sources:** [docs/dev-environments.md:29-57](), [packages/happy-cli/package.json:71-72]()

---

## Running in Development

### CLI Development
| Task | Command | Description |
|------|---------|-------------|
| Run via TSX | `pnpm cli` | Runs TypeScript source directly |
| Build binary | `pnpm build` | Bundles using `pkgroll` |
| Link Dev | `pnpm link:dev` | Creates `happy-dev` global symlink |

**Sources:** [packages/happy-cli/package.json:58-66](), [packages/happy-cli/CONTRIBUTING.md:23-37]()

### App Log Receiver
For mobile development, `happy-app-logs` provides a local HTTP server to receive and store logs from the mobile application [packages/happy-app-logs/src/server.ts:53-87]().
- **Default Port**: 8787 [packages/happy-app-logs/src/server.ts:6-6]()
- **Storage**: Logs are written to `HAPPY_HOME_DIR/app-logs/` [packages/happy-app-logs/src/server.ts:16-23]()

**Sources:** [packages/happy-app-logs/src/server.ts:1-36](), [packages/happy-app/sources/sync/serverConfig.ts:24-28]()

---

## Common Development Workflows

### Creating a New Isolated Stack
```bash
# 1. Create the environment
pnpm env:new

# 2. Run the server in background
pnpm env:server

# 3. Use the CLI within this environment
pnpm env:cli codex
```

### Manual Environment Sourcing
If you prefer a shell-native workflow, you can source the generated environment file directly:
```bash
source environments/data/envs/<name>/env.sh
happy daemon status
```

**Sources:** [docs/dev-environments.md:30-49](), [environments/environments.ts:124-127]()

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `happy-wire` missing | Run `pnpm workspace @slopus/happy-wire build` |
| Port conflicts | The environment manager uses `allocatePort()` to avoid this; check `lsof -i tcp:<port>` [environments/environments.ts:152-159]() |
| Logs not showing | Check `HAPPY_HOME_DIR/logs` or use `pnpm env:cli daemon logs` |
| PGlite errors | Ensure `pnpm install` completed to apply patches in `scripts/postinstall.cjs` |

**Sources:** [environments/environments.ts:152-159](), [scripts/postinstall.cjs:54-65]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/agent-sdk-upgrade-plan-mode-fix.md](docs/plans/agent-sdk-upgrade-plan-mode-fix.md)
- [packages/happy-app/sources/sync/gitStatusSync.ts](packages/happy-app/sources/sync/gitStatusSync.ts)
- [packages/happy-cli/src/claude/claude.integration.test.ts](packages/happy-cli/src/claude/claude.integration.test.ts)
- [packages/happy-cli/src/claude/claudeRemote.ts](packages/happy-cli/src/claude/claudeRemote.ts)
- [packages/happy-cli/src/claude/planMode.integration.test.ts](packages/happy-cli/src/claude/planMode.integration.test.ts)
- [packages/happy-cli/src/daemon/daemon.integration.test.ts](packages/happy-cli/src/daemon/daemon.integration.test.ts)
- [packages/happy-cli/src/openclaw/openclaw.integration.test.ts](packages/happy-cli/src/openclaw/openclaw.integration.test.ts)
- [packages/happy-cli/src/test-setup.ts](packages/happy-cli/src/test-setup.ts)
- [packages/happy-cli/src/testing/currentIntegrationEnv.ts](packages/happy-cli/src/testing/currentIntegrationEnv.ts)
- [packages/happy-cli/src/testing/installIntegrationEnvironment.ts](packages/happy-cli/src/testing/installIntegrationEnvironment.ts)
- [packages/happy-cli/src/testing/integration.setup.authenticated.ts](packages/happy-cli/src/testing/integration.setup.authenticated.ts)
- [packages/happy-cli/src/testing/integration.setup.empty.ts](packages/happy-cli/src/testing/integration.setup.empty.ts)
- [packages/happy-cli/src/testing/integrationEnvironment.ts](packages/happy-cli/src/testing/integrationEnvironment.ts)
- [packages/happy-cli/src/testing/planModeTestFixture.ts](packages/happy-cli/src/testing/planModeTestFixture.ts)
- [packages/happy-cli/vitest.config.ts](packages/happy-cli/vitest.config.ts)
- [packages/happy-server/deploy/integration-tests/AGENTS.md](packages/happy-server/deploy/integration-tests/AGENTS.md)
- [packages/happy-server/deploy/integration-tests/POSTMORTEM.md](packages/happy-server/deploy/integration-tests/POSTMORTEM.md)
- [packages/happy-server/deploy/integration-tests/run-all.sh](packages/happy-server/deploy/integration-tests/run-all.sh)
- [packages/happy-server/deploy/integration-tests/stress-prod-realistic.mjs](packages/happy-server/deploy/integration-tests/stress-prod-realistic.mjs)
- [packages/happy-server/deploy/integration-tests/stress-rpc-registration.mjs](packages/happy-server/deploy/integration-tests/stress-rpc-registration.mjs)
- [packages/happy-server/deploy/integration-tests/test-rpc-dead-daemon.mjs](packages/happy-server/deploy/integration-tests/test-rpc-dead-daemon.mjs)

</details>



## Purpose and Scope

The Happy system employs a multi-layered testing infrastructure designed to validate a distributed, end-to-end encrypted AI agent platform. This includes unit tests for core logic, integration tests for the CLI daemon and AI agent backends, and high-pressure stress tests for the server's real-time communication layer.

The testing infrastructure emphasizes:
- **Environment Isolation**: Using dedicated data directories (e.g., `~/.happy-dev-test`) to prevent interference with production data [packages/happy-cli/src/configuration.ts:30-80]().
- **Real-world Agent Simulation**: Integration tests for Claude and Codex agents using live or mocked gateways [packages/happy-cli/src/openclaw/openclaw.integration.test.ts:1-15]().
- **Distributed Reliability**: Stress tests targeting multi-replica server deployments, focusing on RPC registration and pod-kill recovery [packages/happy-server/deploy/integration-tests/AGENTS.md:1-50]().

---

## Test Framework & Execution

The Happy monorepo primarily uses **Vitest** for package-level testing and **Node.js custom scripts** for server-side integration/stress testing.

### CLI Test Suites (Vitest)
The `happy-cli` package organizes tests into several projects within `vitest.config.ts` [packages/happy-cli/vitest.config.ts:9-77]():
- **unit**: Core logic tests excluding integration files.
- **integration-empty**: Tests requiring a clean environment (Claude/Codex/Sandbox).
- **integration-plan-mode**: Specifically for validating AI agent permission flows.
- **integration-authenticated**: Tests requiring a running daemon and valid credentials.

### Global Setup
A global setup script [packages/happy-cli/src/test-setup.ts:10-23]() ensures the CLI is built via `pnpm build` before any integration tests execute.

---

## CLI Integration Environments

Integration tests provision isolated environments using the `IntegrationEnvironment` class [packages/happy-cli/src/testing/integrationEnvironment.ts:1-50]().

### Isolation Architecture

```mermaid
graph TB
    subgraph "Test Process (Vitest)"
        Suite["Integration Suite"]
        Env["IntegrationEnvironment"]
    end
    
    subgraph "Isolated Workspace"
        TestHome["HAPPY_HOME_DIR<br/>/tmp/happy-integ-xxx"]
        ProjPath["Project Path<br/>/tmp/lab-rat-copy"]
        AccessKey["access.key<br/>(Test Credentials)"]
    end
    
    subgraph "External Dependencies"
        Gateway["OpenClaw Gateway<br/>ws://127.0.0.1:18789"]
        Server["Happy Server<br/>http://localhost:3000"]
    end
    
    Suite --> Env
    Env -->|"Provision"| TestHome
    Env -->|"Copy Fixture"| ProjPath
    TestHome --> AccessKey
    Suite --> Gateway
    Suite --> Server
```
**Sources:** [packages/happy-cli/src/testing/currentIntegrationEnv.ts:1-40](), [packages/happy-cli/src/testing/integrationEnvironment.ts:1-30]()

### Daemon Lifecycle Validation
Tests in `daemon.integration.test.ts` validate the full flow of daemon startup and session tracking [packages/happy-cli/src/daemon/daemon.integration.test.ts:1-8]().
- **Startup**: Uses `spawnHappyCLI(['daemon', 'start'])` and waits for `readDaemonState()` [packages/happy-cli/src/daemon/daemon.integration.test.ts:62-75]().
- **Tracking**: Verifies that sessions started via terminal are reported to the daemon via `notifyDaemonSessionStarted` [packages/happy-cli/src/daemon/daemon.integration.test.ts:105-115]().
- **Graceful Stop**: Validates `stopDaemonHttp()` cleans up the `daemon.state.json` file [packages/happy-cli/src/daemon/daemon.integration.test.ts:160-165]().

---

## AI Agent Integration Testing

### Claude & Plan Mode
The system tests the "Plan Mode" permission flow, ensuring that safety-critical tools like `ExitPlanMode` always trigger a `canCallTool` check [packages/happy-cli/src/claude/planMode.integration.test.ts:1-10]().

| Feature | Test File | Key Validation |
|---------|-----------|----------------|
| **Multi-turn Context** | `claude.integration.test.ts` | Resume functionality across model switches [packages/happy-cli/src/claude/claude.integration.test.ts:4-10]() |
| **Plan Approval** | `planMode.integration.test.ts` | Claude continues execution after plan approval [packages/happy-cli/src/claude/planMode.integration.test.ts:79-115]() |
| **Plan Denial** | `planMode.integration.test.ts` | Files remain untouched if plan is rejected [packages/happy-cli/src/claude/planMode.integration.test.ts:139-183]() |

### OpenClaw Backend
Tests for the `OpenClawBackend` verify connectivity to a live gateway and the mapping of streaming agent messages to `SessionEnvelope` formats [packages/happy-cli/src/openclaw/openclaw.integration.test.ts:9-12]().

---

## Server Stress & Reliability Infrastructure

Server tests are designed to run against multi-replica deployments (e.g., on Minikube) to detect race conditions in the distributed WebSocket/Redis layer [packages/happy-server/deploy/integration-tests/AGENTS.md:1-10]().

### RPC Reliability & Pod Kills
The `stress-rpc-registration.mjs` test simulates the real client behavior where the daemon emits `rpc-register` on connect without waiting for an acknowledgment [packages/happy-server/deploy/integration-tests/stress-rpc-registration.mjs:1-7]().

**Scenario: Fire-and-Forget**
- **Daemon**: Connects and emits `rpc-register`.
- **Caller**: Immediately fires an RPC call.
- **Goal**: Verify the server's async auth doesn't drop the registration event [packages/happy-server/deploy/integration-tests/stress-rpc-registration.mjs:118-156]().

### Production Pressure Simulation
The `stress-prod-realistic.mjs` test floods the Redis stream at rates of ~5,000 entries/sec to simulate background keepalive noise [packages/happy-server/deploy/integration-tests/stress-prod-realistic.mjs:1-10]().

```mermaid
sequenceDiagram
    participant Flood as "stress-prod-realistic.mjs"
    participant Redis as "Redis Stream (socket.io)"
    participant ServerA as "happy-server (Pod A)"
    participant ServerB as "happy-server (Pod B)"
    
    Flood->>Redis: XADD (5000/s) heartbeats
    Note over Redis: Stream reaches MAXLEN 50k
    ServerA->>ServerA: rpc-call (fetchSockets)
    ServerA->>Redis: Broadcast request
    ServerB->>Redis: Write response
    Note over Redis: Pressure trims response!
    Redis-->>ServerA: Response missing (Timeout)
```
**Sources:** [packages/happy-server/deploy/integration-tests/stress-prod-realistic.mjs:80-143](), [packages/happy-server/deploy/integration-tests/POSTMORTEM.md:131-154]()

---

## Test Utilities & Helpers

### `test-rpc-dead-daemon.mjs`
A canonical test for cross-replica failure detection. It uses `kubectl port-forward` to connect a daemon to Pod A and a caller to Pod B, then deletes Pod A to ensure the caller receives an immediate "RPC target disconnected" error [packages/happy-server/deploy/integration-tests/test-rpc-dead-daemon.mjs:149-170]().

### `run-all.sh`
The primary entry point for server integration tests. It handles [packages/happy-server/deploy/integration-tests/run-all.sh:85-133]():
- **Minikube Tunneling**: Establishing routes that survive pod kills.
- **Redis Port-Forwarding**: For direct stream flooding.
- **Pod Recovery**: Waiting for Kubernetes to restore replicas between destructive tests.

| Script | Purpose |
|--------|---------|
| `local.sh` | Builds image and deploys full stack (Postgres, Redis, MinIO) [packages/happy-server/deploy/integration-tests/AGENTS.md:15-18]() |
| `stress-sync-degradation.mjs` | Tests sync recovery after full server outages [packages/happy-server/deploy/integration-tests/AGENTS.md:90-93]() |
| `test-rpc-dead-daemon.mjs` | Validates "Presence Poll" detection of dead sockets [packages/happy-server/deploy/integration-tests/test-rpc-dead-daemon.mjs:138]() |

**Sources:** [packages/happy-server/deploy/integration-tests/run-all.sh:1-50](), [packages/happy-server/deploy/integration-tests/AGENTS.md:33-41]()

---

# Page: Postinstall Scripts & Patches

# Postinstall Scripts & Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/happy-app/app.config.js](packages/happy-app/app.config.js)
- [packages/happy-app/sources/realtime/RealtimeProvider.tsx](packages/happy-app/sources/realtime/RealtimeProvider.tsx)
- [packages/happy-app/sources/realtime/RealtimeProvider.web.tsx](packages/happy-app/sources/realtime/RealtimeProvider.web.tsx)
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx](packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx)
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx](packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx)
- [packages/happy-app/sources/realtime/types.ts](packages/happy-app/sources/realtime/types.ts)
- [packages/happy-app/sources/sync/storage.ts](packages/happy-app/sources/sync/storage.ts)
- [patches/fix-livekit-room-reuse.cjs](patches/fix-livekit-room-reuse.cjs)
- [patches/fix-pglite-prisma-bytes.cjs](patches/fix-pglite-prisma-bytes.cjs)
- [scripts/postinstall.cjs](scripts/postinstall.cjs)

</details>



## Purpose and Scope

This document describes the automated postinstall system that runs after dependency installation in the Happy monorepo. The system handles three critical tasks: applying specialized patches to third-party dependencies in `node_modules` (fixing bugs in `pglite-prisma-adapter`, `@livekit/components-react`, and `@elevenlabs/react-native`), building the `@slopus/happy-wire` package, and ensuring the monorepo is in a consistent, buildable state across different platforms (Web, Mobile, and Desktop).

---

## Postinstall Execution Flow

The postinstall hook is registered in the root `package.json` and executes automatically after `pnpm install`.

```mermaid
graph TB
    PnpmInstall["pnpm install"]
    PostinstallHook["package.json<br/>postinstall hook"]
    PostinstallScript["scripts/postinstall.cjs"]
    
    subgraph Patches["Patch Application Stage"]
        PatchPrisma["patches/fix-pglite-prisma-bytes.cjs"]
        PatchLiveKit["patches/fix-livekit-room-reuse.cjs"]
    end
    
    SkipCheck{"SKIP_HAPPY_WIRE_BUILD<br/>== '1'?"}
    WireBuild["pnpm --filter @slopus/happy-wire build"]
    Complete["Installation Complete"]
    
    PnpmInstall --> PostinstallHook
    PostinstallHook --> PostinstallScript
    PostinstallScript --> PatchPrisma
    PostinstallScript --> PatchLiveKit
    PatchLiveKit --> SkipCheck
    SkipCheck -->|Yes| Complete
    SkipCheck -->|No| WireBuild
    WireBuild --> Complete
```

**Sources:** [scripts/postinstall.cjs:1-15]()

### Script Implementation

The `scripts/postinstall.cjs` implementation coordinates the setup of the workspace:

1.  **Patch Application**: Executes `require()` on patch scripts to modify files within `node_modules` [scripts/postinstall.cjs:4-5]().
2.  **Environment Check**: Checks `process.env.SKIP_HAPPY_WIRE_BUILD`. If set to `'1'`, it exits early [scripts/postinstall.cjs:7-10]().
3.  **Workspace Build**: Triggers the build for `@slopus/happy-wire` using `pnpm --filter` to ensure shared types and protocol logic are available [scripts/postinstall.cjs:12-14]().

---

## Patch Application System

The patch system uses Node.js scripts to perform regex-based replacements on compiled dependency files. This is preferred over standard `.patch` files to handle slight variations in transpiled code across package versions.

### PGlite Prisma Adapter Patch

This patch fixes a serialization issue in `pglite-prisma-adapter` [patches/fix-pglite-prisma-bytes.cjs:1-11]().

*   **Problem**: The adapter's `parsePgBytes` returns a `Uint8Array`. When sent across the JS-WASM boundary to the Prisma engine, it serializes as a JSON object (e.g., `{"0":104, ...}`) instead of a plain array or base64 string, causing Prisma to crash [patches/fix-pglite-prisma-bytes.cjs:2-7]().
*   **Fix**: Replaces `Uint8Array.from` with `Array.from` in the adapter's distribution files [patches/fix-pglite-prisma-bytes.cjs:29-33]().

**Sources:** [patches/fix-pglite-prisma-bytes.cjs:1-44]()

### LiveKit & ElevenLabs Patch

This script (`patches/fix-livekit-room-reuse.cjs`) addresses two critical bugs affecting the Realtime Voice features [patches/fix-livekit-room-reuse.cjs:1-12]().

| Target Package | Bug Description | Fix Implementation |
| :--- | :--- | :--- |
| `@livekit/components-react` | **Stale Room Reuse**: `useLiveKitRoom` omits `token` from its dependency array. Disconnecting and reconnecting causes the hook to reuse a dead `Room` instance [patches/fix-livekit-room-reuse.cjs:4-6](). | Adds `token` (variable `e` in ESM, `t` in CJS) to the `useEffect` dependency array [patches/fix-livekit-room-reuse.cjs:30-33](). |
| `@elevenlabs/react-native` | **v1 RTC 404**: ElevenLabs' servers don't support the LiveKit `/rtc/v1` path. The client retrying from v1 to v0 is slow and unreliable [patches/fix-livekit-room-reuse.cjs:8-11](). | Forces `singlePeerConnection: false` in `LiveKitRoom` options to use the v0 path directly [patches/fix-livekit-room-reuse.cjs:94-97](). |

**Sources:** [patches/fix-livekit-room-reuse.cjs:1-126]()

---

## Realtime Voice Integration

The patches described above directly support the `RealtimeVoiceSession` implementation used in `happy-app`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSpeech["User Speaking"]
        AgentSpeech["AI Assistant Speaking"]
    end

    subgraph "Code Entity Space"
        RVS["RealtimeVoiceSessionImpl"]
        UC["useConversation (ElevenLabs)"]
        LK["LiveKitRoom (Patched)"]
        VAD["onVadScore"]
        Storage["storage.setRealtimeMode"]
    end

    UserSpeech --> VAD
    VAD -->|vadScore > 0.5| Storage
    AgentSpeech --> UC
    UC -->|onModeChange| Storage
    RVS --> UC
    UC --> LK
```

### Voice Session Lifecycle

The `RealtimeVoiceSessionImpl` class manages the connection state [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:19](). It uses the patched `ElevenLabs` and `LiveKit` components to provide low-latency voice interaction.

*   **Initialization**: The `startSession` method configures the `ElevenLabs` agent and handles language preferences [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:21-55]().
*   **Voice Activity Detection (VAD)**: The `onVadScore` handler monitors user speech. It uses a `VAD_THRESHOLD` of `0.5` and a `VAD_SILENCE_MS` of `300` to transition the app state between `user-speaking` and `idle` [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:13-15, 151-171]().
*   **Mode Priority**: Agent speech always takes priority over VAD detection to prevent the UI from flickering while the assistant is responding [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:153]().

**Sources:** [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:1-175](), [packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx:1-152]()

---

## Build Automation & Optimization

### SKIP_HAPPY_WIRE_BUILD

In Docker environments, the postinstall script supports an optimization flag.

*   **Logic**: If `SKIP_HAPPY_WIRE_BUILD === '1'`, the script skips the `pnpm --filter @slopus/happy-wire build` step [scripts/postinstall.cjs:7-10]().
*   **Use Case**: This allows Docker multi-stage builds to install dependencies in one layer without needing the source code for `happy-wire` (which is often copied in a later stage).

### Cross-Platform Realtime Providers

The build system handles platform-specific providers for the voice system:
*   **Native**: Uses `ElevenLabsProvider` from `@elevenlabs/react-native` [packages/happy-app/sources/realtime/RealtimeProvider.tsx:7]().
*   **Web**: Uses a simplified provider wrapper [packages/happy-app/sources/realtime/RealtimeProvider.web.tsx:4-11]().

**Sources:** [scripts/postinstall.cjs:1-15](), [packages/happy-app/sources/realtime/RealtimeProvider.tsx:1-13](), [packages/happy-app/sources/realtime/RealtimeProvider.web.tsx:1-12]()

---

## Summary of Code Entities

| Entity | Path | Role |
| :--- | :--- | :--- |
| `postinstall.cjs` | [scripts/postinstall.cjs]() | Entry point for all post-installation logic. |
| `fix-pglite-prisma-bytes.cjs` | [patches/fix-pglite-prisma-bytes.cjs]() | Fixes Uint8Array serialization for Prisma/PGlite. |
| `fix-livekit-room-reuse.cjs` | [patches/fix-livekit-room-reuse.cjs]() | Fixes connection persistence in LiveKit and 404s in ElevenLabs. |
| `RealtimeVoiceSessionImpl` | [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:19]() | Manages voice session state and interaction logic. |
| `VoiceSessionConfig` | [packages/happy-app/sources/realtime/types.ts:1]() | Interface for configuring realtime voice sessions. |

**Sources:** [scripts/postinstall.cjs:1-15](), [patches/fix-pglite-prisma-bytes.cjs:1-44](), [patches/fix-livekit-room-reuse.cjs:1-126](), [packages/happy-app/sources/realtime/types.ts:1-20]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/metrics-graphana/SKILL.md](.agents/skills/metrics-graphana/SKILL.md)
- [.github/logotype-light.png](.github/logotype-light.png)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/plans/happy-agent.md](docs/plans/happy-agent.md)
- [packages/happy-agent/bin/happy-agent.mjs](packages/happy-agent/bin/happy-agent.mjs)
- [packages/happy-agent/src/api.ts](packages/happy-agent/src/api.ts)
- [packages/happy-agent/src/auth.test.ts](packages/happy-agent/src/auth.test.ts)
- [packages/happy-agent/src/auth.ts](packages/happy-agent/src/auth.ts)
- [packages/happy-agent/src/index.test.ts](packages/happy-agent/src/index.test.ts)
- [packages/happy-agent/src/index.ts](packages/happy-agent/src/index.ts)
- [packages/happy-agent/src/output.test.ts](packages/happy-agent/src/output.test.ts)
- [packages/happy-agent/src/output.ts](packages/happy-agent/src/output.ts)
- [packages/happy-agent/src/session.test.ts](packages/happy-agent/src/session.test.ts)
- [packages/happy-agent/src/session.ts](packages/happy-agent/src/session.ts)
- [packages/happy-agent/vitest.config.ts](packages/happy-agent/vitest.config.ts)
- [packages/happy-app/sources/components/ChatList.tsx](packages/happy-app/sources/components/ChatList.tsx)
- [packages/happy-app/sources/text/_default.ts](packages/happy-app/sources/text/_default.ts)
- [packages/happy-app/sources/text/translations/ca.ts](packages/happy-app/sources/text/translations/ca.ts)
- [packages/happy-app/sources/text/translations/en.ts](packages/happy-app/sources/text/translations/en.ts)
- [packages/happy-app/sources/text/translations/es.ts](packages/happy-app/sources/text/translations/es.ts)
- [packages/happy-app/sources/text/translations/it.ts](packages/happy-app/sources/text/translations/it.ts)
- [packages/happy-app/sources/text/translations/ja.ts](packages/happy-app/sources/text/translations/ja.ts)
- [packages/happy-app/sources/text/translations/pl.ts](packages/happy-app/sources/text/translations/pl.ts)
- [packages/happy-app/sources/text/translations/pt.ts](packages/happy-app/sources/text/translations/pt.ts)
- [packages/happy-app/sources/text/translations/ru.ts](packages/happy-app/sources/text/translations/ru.ts)
- [packages/happy-app/sources/text/translations/zh-Hans.ts](packages/happy-app/sources/text/translations/zh-Hans.ts)
- [packages/happy-app/sources/text/translations/zh-Hant.ts](packages/happy-app/sources/text/translations/zh-Hant.ts)
- [packages/happy-cli/src/codex/codex.integration.test.ts](packages/happy-cli/src/codex/codex.integration.test.ts)
- [packages/happy-cli/src/codex/codexAppServerClient.test.ts](packages/happy-cli/src/codex/codexAppServerClient.test.ts)
- [packages/happy-cli/src/codex/codexAppServerClient.ts](packages/happy-cli/src/codex/codexAppServerClient.ts)
- [packages/happy-cli/src/codex/codexAppServerTypes.ts](packages/happy-cli/src/codex/codexAppServerTypes.ts)
- [packages/happy-cli/src/codex/runCodex.ts](packages/happy-cli/src/codex/runCodex.ts)
- [packages/happy-server/package.json](packages/happy-server/package.json)
- [packages/happy-server/sources/app/api/socket.ts](packages/happy-server/sources/app/api/socket.ts)
- [packages/happy-server/sources/app/api/socket/artifactUpdateHandler.ts](packages/happy-server/sources/app/api/socket/artifactUpdateHandler.ts)
- [packages/happy-server/sources/app/api/socket/machineUpdateHandler.ts](packages/happy-server/sources/app/api/socket/machineUpdateHandler.ts)
- [packages/happy-server/sources/app/api/socket/rpcHandler.ts](packages/happy-server/sources/app/api/socket/rpcHandler.ts)
- [packages/happy-server/sources/app/api/socket/sessionUpdateHandler.ts](packages/happy-server/sources/app/api/socket/sessionUpdateHandler.ts)
- [packages/happy-server/sources/app/api/utils/enableMonitoring.ts](packages/happy-server/sources/app/api/utils/enableMonitoring.ts)
- [packages/happy-server/sources/app/events/eventRouter.ts](packages/happy-server/sources/app/events/eventRouter.ts)
- [packages/happy-server/sources/app/monitoring/metrics2.ts](packages/happy-server/sources/app/monitoring/metrics2.ts)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the Happy ecosystem. It serves as a technical reference for onboarding engineers to understand the underlying implementation and data structures.

## Core System Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Agent** | An AI coding assistant (e.g., Claude Code, Codex) wrapped by Happy. | [packages/happy-cli/src/codex/runCodex.ts:38-43]() |
| **Machine** | A physical or virtual environment where an agent is running. Identified by a unique `machineId`. | [packages/happy-agent/src/index.ts:147-161]() |
| **Session** | A specific instance of an interaction with an agent, containing message history and state. | [packages/happy-cli/src/codex/runCodex.ts:101-107]() |
| **Flavor** | The specific AI engine powering a session (e.g., `claude`, `codex`, `gemini`). | [packages/happy-agent/src/index.ts:19-19]() |
| **Daemon** | A background process in `happy-cli` that manages session persistence and remote connectivity. | [packages/happy-cli/src/codex/runCodex.ts:133-146]() |

**Sources:** `packages/happy-cli/src/codex/runCodex.ts`, `packages/happy-agent/src/index.ts`.

---

## Technical Concepts

### 1. Session Protocol & Envelopes
The unified communication format used to synchronize state between the CLI, Server, and Mobile App.
*   **SessionEnvelope**: The standard wrapper for all session events (text, tool calls, etc.).
*   **Turn**: A single exchange in the conversation, tracked via `turnId`.

### 2. Encryption & Security
Happy uses a Zero-Knowledge architecture where the server cannot read user data.
*   **Account Secret**: The master seed generated on the device, never sent to the server.
*   **Content Keypair**: A NaCl keypair derived from the Account Secret used for session key exchange.
*   **dataKey**: An AES-256-GCM key used for encrypting session content.
*   **Legacy Variant**: TweetNaCl `secretbox` encryption used in older versions.

### 3. Communication Patterns
*   **RPC (Remote Procedure Call)**: Used for cross-device control (e.g., a mobile app telling a desktop CLI to execute a command). Implemented via Socket.IO rooms.
*   **App-Server**: The JSON-RPC 2.0 protocol over stdio used to communicate with the Codex CLI.

### 4. Code-to-System Mapping
The following diagram bridges the natural language concepts to their specific implementations in the codebase.

**Diagram: Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language"
        A["User Account"]
        B["Remote CLI"]
        C["AI Agent"]
    end

    subgraph "Code Entity Space"
        A1["Account Secret (Uint8Array)"]
        A2["deriveContentKeyPair()"]
        B1["happy-agent package"]
        B2["SessionClient class"]
        C1["CodexAppServerClient"]
        C2["runCodex() function"]
    end

    A -- "Derived from" --> A1
    A1 -- "Input to" --> A2
    B -- "Implemented in" --> B1
    B1 -- "Uses" --> B2
    C -- "Managed by" --> C2
    C2 -- "Communicates via" --> C1
```
**Sources:** `packages/happy-agent/src/credentials.ts`, `packages/happy-agent/src/session.ts`, `packages/happy-cli/src/codex/runCodex.ts`, `packages/happy-cli/src/codex/codexAppServerClient.ts`.

---

## RPC Implementation Detail

The `happy-server` facilitates remote control using Socket.IO rooms as a discovery mechanism for daemons.

**Diagram: RPC Data Flow**
```mermaid
sequenceDiagram
    participant App as "Happy App / happy-agent"
    participant Server as "happy-server (Socket.IO)"
    participant Daemon as "happy-cli (Daemon)"

    Note over Daemon: rpc-register(method: 'bash')
    Daemon->>Server: join room "rpc:U:bash"
    Note over Server: [packages/happy-server/sources/app/api/socket/rpcHandler.ts:130-143]()

    App->>Server: rpc-call(method: 'bash', params)
    Note over Server: io.in(room).fetchSockets()
    Server->>Daemon: emit "rpc-call"
    Daemon-->>Server: callback(response)
    Server-->>App: response
```

**Sources:** `packages/happy-server/sources/app/api/socket/rpcHandler.ts`.

---

## Encryption Key Hierarchy

The security model relies on a deterministic key tree derived from the user's account secret.

| Level | Entity | Implementation |
| :--- | :--- | :--- |
| **Root** | Account Secret | 32-byte random seed generated on first run. |
| **Intermediate** | Master Seed | `hmac_sha512(usage, secret)` [packages/happy-agent/src/encryption.ts:53-55]() |
| **Leaf** | Content Keypair | `deriveKey` with path `['content']` [packages/happy-agent/src/encryption.ts:57-57]() |
| **Per-Session** | dataKey | Random AES-256-GCM key encrypted for Content Public Key. |

**Sources:** `docs/plans/happy-agent.md`, `packages/happy-agent/src/encryption.ts`.

---

## CLI & Agent State

The `AgentState` enum (or string union) tracks the availability of the agent for remote interaction.

*   **`controlledByUser`**: The agent is currently waiting for input or processing a command triggered by the local terminal.
*   **`idle`**: The agent is waiting for a new task.
*   **`busy`**: The agent is actively executing tools or generating text.

**Sources:** `packages/happy-cli/src/codex/emitReadyIfIdle.ts`, `packages/happy-agent/src/session.ts`.