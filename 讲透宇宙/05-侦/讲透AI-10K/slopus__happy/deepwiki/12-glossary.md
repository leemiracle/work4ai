<!-- source: DeepWiki mcp.deepwiki.com · repo slopus/happy · page 12 Glossary · fetched 2026-11-19 -->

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