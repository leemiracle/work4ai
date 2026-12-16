<!-- source: DeepWiki mcp.deepwiki.com · repo slopus/happy · page 3 Architecture · fetched 2026-11-19 -->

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

