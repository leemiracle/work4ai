<!-- source: DeepWiki mcp.deepwiki.com · repo slopus/happy · page 6 Remote Agent CLI (happy-agent) · fetched 2026-11-19 -->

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

