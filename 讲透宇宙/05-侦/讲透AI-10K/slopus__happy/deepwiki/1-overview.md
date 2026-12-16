<!-- source: DeepWiki mcp.deepwiki.com · repo slopus/happy · page 1 Overview · fetched 2026-11-19 -->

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

