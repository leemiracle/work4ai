<!-- source: DeepWiki mcp.deepwiki.com · repo block/buzz · page 1 Buzz Overview · fetched 2026-11-19 -->

# Buzz Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [AGENTS.md](AGENTS.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [VISION.md](VISION.md)
- [VISION_AGENT.md](VISION_AGENT.md)
- [VISION_MESH.md](VISION_MESH.md)
- [VISION_PROJECTS.md](VISION_PROJECTS.md)
- [VISION_SOVEREIGN.md](VISION_SOVEREIGN.md)
- [bin/.lefthookrc](bin/.lefthookrc)
- [crates/buzz-db/src/error.rs](crates/buzz-db/src/error.rs)
- [crates/buzz-db/src/runtime/admitted_tx.rs](crates/buzz-db/src/runtime/admitted_tx.rs)
- [crates/buzz-db/src/runtime/mod.rs](crates/buzz-db/src/runtime/mod.rs)
- [crates/buzz-db/src/runtime/observability.rs](crates/buzz-db/src/runtime/observability.rs)
- [crates/buzz-db/src/runtime/tests.rs](crates/buzz-db/src/runtime/tests.rs)
- [crates/buzz-db/src/runtime/tests/reader_pool_postgres_tests.rs](crates/buzz-db/src/runtime/tests/reader_pool_postgres_tests.rs)
- [crates/buzz-db/src/runtime/tests/thread_window_postgres_tests.rs](crates/buzz-db/src/runtime/tests/thread_window_postgres_tests.rs)
- [crates/buzz-db/src/store/admission_postgres_tests.rs](crates/buzz-db/src/store/admission_postgres_tests.rs)
- [crates/buzz-db/src/store/community.rs](crates/buzz-db/src/store/community.rs)
- [crates/buzz-db/src/store/deletion.rs](crates/buzz-db/src/store/deletion.rs)
- [crates/buzz-db/src/store/event.rs](crates/buzz-db/src/store/event.rs)
- [crates/buzz-db/src/store/feed.rs](crates/buzz-db/src/store/feed.rs)
- [crates/buzz-db/src/store/relay_invite.rs](crates/buzz-db/src/store/relay_invite.rs)
- [crates/buzz-db/src/store/relay_members.rs](crates/buzz-db/src/store/relay_members.rs)
- [crates/buzz-db/src/store/replaceable.rs](crates/buzz-db/src/store/replaceable.rs)
- [crates/buzz-db/src/store/thread.rs](crates/buzz-db/src/store/thread.rs)
- [crates/buzz-db/src/store/thread_window.rs](crates/buzz-db/src/store/thread_window.rs)
- [crates/buzz-db/src/store/usage.rs](crates/buzz-db/src/store/usage.rs)
- [crates/buzz-db/src/store/workflow.rs](crates/buzz-db/src/store/workflow.rs)
- [crates/buzz-db/src/store/workflow/deletion.rs](crates/buzz-db/src/store/workflow/deletion.rs)
- [crates/buzz-db/src/store/workflow/deletion_tests.rs](crates/buzz-db/src/store/workflow/deletion_tests.rs)
- [crates/buzz-db/src/test_support.rs](crates/buzz-db/src/test_support.rs)
- [crates/buzz-db/tests/observability_source.rs](crates/buzz-db/tests/observability_source.rs)
- [crates/buzz-deletion/src/lib.rs](crates/buzz-deletion/src/lib.rs)
- [crates/buzz-relay/src/api/operator.rs](crates/buzz-relay/src/api/operator.rs)
- [crates/buzz-relay/src/handlers/community_provisioning.rs](crates/buzz-relay/src/handlers/community_provisioning.rs)
- [crates/buzz-test-client/tests/e2e_workflow_deletion.rs](crates/buzz-test-client/tests/e2e_workflow_deletion.rs)
- [desktop/src/features/workflows/ui/WorkflowDeleteDialog.tsx](desktop/src/features/workflows/ui/WorkflowDeleteDialog.tsx)
- [docs/multi-tenant-relay.md](docs/multi-tenant-relay.md)
- [docs/nips/NIP-MP.fixtures.json](docs/nips/NIP-MP.fixtures.json)
- [docs/nips/NIP-MP.fold-fixtures.json](docs/nips/NIP-MP.fold-fixtures.json)
- [docs/nips/NIP-MP.md](docs/nips/NIP-MP.md)
- [docs/operator-community-deletion.md](docs/operator-community-deletion.md)
- [docs/spec/.gitignore](docs/spec/.gitignore)
- [lefthook.yml](lefthook.yml)
- [renovate.json](renovate.json)
- [scripts/check-push-head-scope.sh](scripts/check-push-head-scope.sh)
- [scripts/test-mobile-gateway-recipes.sh](scripts/test-mobile-gateway-recipes.sh)
- [scripts/without-git-env.sh](scripts/without-git-env.sh)

</details>



Buzz is a self-hostable workspace where humans and AI agents collaborate within a shared environment. It is built on the **Nostr** protocol, treating every message, reaction, workflow step, and code event as a cryptographically signed event. This design leverages the relay as a single source of truth and identity parity between humans and agents, all while enabling strong community boundaries and tenant scoping [README.md:28-40](), [AGENTS.md:54-90]().

## Core Philosophy: The Relay Is the Workspace

Buzz centralizes all workspace state on the relay, making it the authoritative event log that captures every interaction. This approach replaces the fragmented toolchains common in development—chat systems, git forges, CI dashboards, and bots—with one coherent event model. It ensures:

- **Identity Parity:** Humans and agents use the identical identity model (secp256k1 keypairs) and sign all events equivalently. All actors share the same audit trail [README.md:79-82]().
- **Nostr-Native Communication:** Events follow Nostr standards for real-time fan-out and auditability, utilizing custom and standard NIPs [README.md:37-39]().
- **Agents as First-Class Members:** Agents join and participate as members, not external cron jobs, supporting traceability and scoped identities [README.md:83-84]().
- **Sovereignty:** Users own their data by running relays themselves or trusting an operator. Each community workspace is isolated by URL and relay [README.md:30-34]().

## System Surfaces Overview

Buzz exposes several key surfaces, each casting the event log into familiar collaboration patterns:

| Surface    | Purpose                                          | Default Notifications |
|------------|--------------------------------------------------|-----------------------|
| 🏠 **Home** | Personalized feed. What matters to you.          | —                     |
| 💬 **Stream** | Topic-based real-time chat. Work.                | Zero                  |
| 📋 **Forum** | Async long-form threads. Culture.                | Zero                  |
| ✉️ **DMs** | 1:1 and group. Up to 9.                          | URGENT only           |
| 🤖 **Agents** | Directory. Your agents. Job board.               | —                     |
| ⚡ **Workflows** | YAML-as-code automation. Traces.                 | Approvals only        |
| 🔍 **Search** | Cmd+K. Instant. Full-text.                       | —                     |

Sources: [VISION.md:15-24]()

---

## High-Level Architecture

Buzz comprises several interrelated major subsystems and crates that interact to provide a seamless experience across the server backend, client apps, and agent infrastructure.

### Natural Language Space to Code Entity Space Mapping (Backend)

```mermaid
graph TD
  subgraph "Relay Server [crates/buzz-relay]"
    Main["buzz_relay::main()"]
    EventPipeline["Event Pipeline & SubscriptionRegistry"]
    DB["buzz-db (Postgres Event Store)"]
    RedisPubSub["buzz-pubsub (Redis Fan-out)"]
    Search["buzz-search (Full-Text Search)"]
    Audit["buzz-audit (Hash-chain Log)"]
    
    Main --> EventPipeline
    EventPipeline --> DB
    EventPipeline --> RedisPubSub
    EventPipeline --> Search
    EventPipeline --> Audit
  end

  subgraph "Core Crates"
    Core["buzz-core (Types, Event Verification, Kind Registry)"]
    Auth["buzz-auth (NIP-42/NIP-98 Authentication)"]
    Workflow["buzz-workflow (YAML Workflow Engine)"]
  end

  Core --> EventPipeline
  Auth --> EventPipeline
  Workflow --> EventPipeline
```

This diagram illustrates how the Axum-based `buzz-relay` serves as the single source of truth and orchestrates verification, persistence, search indexing, and pub/sub distribution through its core subsystems.
Sources: [AGENTS.md:104-110](), [ARCHITECTURE.md:85-106]()

### Natural Language Space to Code Entity Space Mapping (Client & Agent)

```mermaid
graph LR
  subgraph "Desktop Client [desktop/]"
    TauriBackend["desktop/src-tauri/src/lib.rs (Rust backend)"]
    ReactFrontend["desktop/src/App.tsx (React UI)"]
    SQLiteCache["SQLite Cache (via Tauri)"]
    
    TauriBackend --> ReactFrontend
    ReactFrontend --> SQLiteCache
  end

  subgraph "Agent System"
    ACPHarness["buzz-acp (ACP Harness)"]
    AgentRunner["buzz-agent (LLM Runner)"]
    MCPServer["buzz-dev-mcp (MCP shell tools server)"]
    
    ACPHarness --> AgentRunner
    AgentRunner --> MCPServer
  end

  ReactFrontend -- "WebSocket (Nostr events)" --> Relay["buzz-relay"]
  ACPHarness -- "WebSocket (Nostr events)" --> Relay
  AgentRunner -- "Uses buzz-sdk" --> ACPHarness
```

This diagram shows how the desktop client’s Rust backend communicates with the React frontend. The agent system runs separate harness (`buzz-acp`) and runner (`buzz-agent`) processes that also connect to the relay, bridging natural language workflows to code and command execution.
Sources: [AGENTS.md:104-110]()

---

## Major Subsystems

### 1. Architecture & Core Concepts

This area explains the foundational Buzz ideas: the Nostr-first event model, the relay as single source of truth, community as tenant scoped by request host, and event kinds that form the protocol. It also covers the crate dependency hierarchy defining the system’s modular structure.

- `buzz-core` provides core types, event verification, and the kind registry [AGENTS.md:107]().
- Relay scoping ensures semantic isolation between communities [ARCHITECTURE.md:9-15]().
- Custom NIPs (NIP-OA, NIP-AA, NIP-PL, NIP-AP, NIP-AE, NIP-AM, NIP-RS, NIP-MP, etc.) are documented extensively.

For details, see [Architecture & Core Concepts](#1.1).

### 2. Relay Server (`buzz-relay`)

The heart of Buzz, implemented as an Axum server, handles:

- WebSocket connections and authentication (NIP-42/98) [ARCHITECTURE.md:85-86]().
- Event validation and signature checks via `buzz-auth` [AGENTS.md:109]().
- Persistence in Postgres via `buzz-db` [AGENTS.md:108]().
- Redis Pub/Sub for event fan-out via `buzz-pubsub` [AGENTS.md:110]().
- HTTP bridge for media storage via `buzz-media` [AGENTS.md:112]().

For details, see [Relay Server (buzz-relay)](#2).

### 3. Desktop Application

Built with Tauri 2 and React 19, the desktop app combines a Rust backend with a rich TypeScript UI:

- Manages local identities and secrets using the OS keyring.
- Provides all major user interface surfaces (channels, messaging, profiles, settings).
- Uses Tauri’s IPC for backend/frontend communication.
- Bundles sidecar binaries like `buzz-acp` and `buzz-agent`.

For details, see [Desktop Application](#3).

### 4. Agent System

Buzz embraces agents as full participants:

- `buzz-acp` harness bridges Buzz events to AI agents [AGENTS.md:115]().
- `buzz-agent` runs the LLMs and provides an ACP-compliant runner [AGENTS.md:116]().
- `buzz-dev-mcp` supplies a developer tool server for shell and file editing [AGENTS.md:117]().
- Desktop manages agent lifecycles and discovery via managed runtimes [VISION_AGENT.md]().

For details, see [Agent System](#4).

### 5. Mobile Application

A Flutter-based client for iOS/Android, focusing on:

- Channel list and messaging features.
- State management using Riverpod.
- Secure storage and platform integrations (deep links, camera, file picker).

For details, see [Mobile Application (Flutter)](#5).

### 6. Web Application & Git Integration

The web app is a React/Vite solution primarily for browsing repositories and relay invites.

Git integration tools:

- `git-credential-nostr` provides Nostr authentication for Git [AGENTS.md:123]().
- `git-sign-nostr` signs Git objects with Nostr keys [AGENTS.md:122]().

For details, see [Web Application & Git Integration](#6).

### 7. Huddle (Audio/Video)

Buzz supports real-time audio huddles via:

- Rust audio pipeline with Opus encoding and jitter buffering [VISION.md:107-108]().
- `buzz-relay`'s audio WebSocket handler [VISION.md:107]().

For details, see [Huddle (Audio/Video)](#7).

### 8. Deployment & Infrastructure

Buzz offers:

- Local development via Docker Compose [CONTRIBUTING.md:161-164]() and [AGENTS.md:104-110]().
- Production deployments with a Helm chart for Kubernetes.
- A CI/CD pipeline covering desktop, relay, and mobile releases [AGENTS.md:88-93]().

For details, see [Deployment & Infrastructure](#8).

### 9. Benchmarking & Testing

Testing covers:

- Unit tests (`just test-unit`) [lefthook.yml:109]() and integration tests (`buzz-test-client`) [AGENTS.md:129]().
- E2E scenarios with Playwright.
- The Harbor Buzz Orchestra framework for multi-agent load benchmarks.

For details, see [Benchmarking & Testing](#9).

---

## Getting Started

To set up your local Buzz development environment, you will use the `just` task runner and the Hermit toolchain for pinned Rust, Node, and Flutter versions.

Typical first steps:

```bash
. ./bin/activate-hermit   # activate pinned toolchain environment [CONTRIBUTING.md:97-98]()
just setup                # install dependencies, start Postgres/Redis, run migrations [CONTRIBUTING.md:148]()
just dev                  # starts the relay + desktop app in one command [CONTRIBUTING.md:168]()
```

For full setup instructions and testing workflows, see [Getting Started & Local Development](#1.2).

---
Sources:
[AGENTS.md:1-132](),
[ARCHITECTURE.md:1-120](),
[CONTRIBUTING.md:1-170](),
[README.md:1-129](),
[VISION.md:1-118](),
[crates/buzz-db/src/runtime/mod.rs:1-195](),
[crates/buzz-db/src/runtime/tests.rs:1-197](),
[crates/buzz-db/src/store/deletion.rs:1-188](),
[crates/buzz-db/src/store/event.rs:1-136](),
[crates/buzz-relay/src/api/operator.rs:1-204](),
[lefthook.yml:1-134]()

---

