# Page: Buzz Overview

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

# Page: Architecture & Core Concepts

# Architecture & Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [VISION.md](VISION.md)
- [VISION_AGENT.md](VISION_AGENT.md)
- [VISION_MESH.md](VISION_MESH.md)
- [VISION_PROJECTS.md](VISION_PROJECTS.md)
- [VISION_SOVEREIGN.md](VISION_SOVEREIGN.md)
- [crates/buzz-auth/src/lib.rs](crates/buzz-auth/src/lib.rs)
- [crates/buzz-auth/src/nip_fi/assertion.rs](crates/buzz-auth/src/nip_fi/assertion.rs)
- [crates/buzz-auth/src/nip_fi/config.rs](crates/buzz-auth/src/nip_fi/config.rs)
- [crates/buzz-auth/src/nip_fi/jwks/mesh_tests.rs](crates/buzz-auth/src/nip_fi/jwks/mesh_tests.rs)
- [crates/buzz-auth/src/nip_fi/jwks/mod.rs](crates/buzz-auth/src/nip_fi/jwks/mod.rs)
- [crates/buzz-auth/src/nip_fi/jwks/tests.rs](crates/buzz-auth/src/nip_fi/jwks/tests.rs)
- [crates/buzz-auth/src/nip_fi/mod.rs](crates/buzz-auth/src/nip_fi/mod.rs)
- [crates/buzz-auth/src/nip_fi/startup/tests.rs](crates/buzz-auth/src/nip_fi/startup/tests.rs)
- [crates/buzz-auth/src/nip_fi/verifier.rs](crates/buzz-auth/src/nip_fi/verifier.rs)
- [crates/buzz-auth/src/nip_fi/verifier/tests.rs](crates/buzz-auth/src/nip_fi/verifier/tests.rs)
- [crates/buzz-auth/tests/mesh_jwks_proxy.rs](crates/buzz-auth/tests/mesh_jwks_proxy.rs)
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
- [crates/buzz-relay/src/nip_fi_config.rs](crates/buzz-relay/src/nip_fi_config.rs)
- [crates/buzz-test-client/tests/e2e_workflow_deletion.rs](crates/buzz-test-client/tests/e2e_workflow_deletion.rs)
- [desktop/src/features/workflows/ui/WorkflowDeleteDialog.tsx](desktop/src/features/workflows/ui/WorkflowDeleteDialog.tsx)
- [desktop/src/shared/constants/kinds.ts](desktop/src/shared/constants/kinds.ts)
- [docs/federated-identity-adapter.md](docs/federated-identity-adapter.md)
- [docs/multi-tenant-relay.md](docs/multi-tenant-relay.md)
- [docs/nips/NIP-FA.md](docs/nips/NIP-FA.md)
- [docs/nips/NIP-FI.md](docs/nips/NIP-FI.md)
- [docs/nips/NIP-MP.fixtures.json](docs/nips/NIP-MP.fixtures.json)
- [docs/nips/NIP-MP.fold-fixtures.json](docs/nips/NIP-MP.fold-fixtures.json)
- [docs/nips/NIP-MP.md](docs/nips/NIP-MP.md)
- [docs/operator-community-deletion.md](docs/operator-community-deletion.md)
- [docs/spec/.gitignore](docs/spec/.gitignore)

</details>



Buzz is a self-hostable workspace built on the **Nostr** protocol. It treats the relay as the authoritative source of truth for all workspace state, including messages, git events, workflows, and agent activity. All client interactions and system state changes flow through the relay, ensuring a unified, cryptographically verifiable event history.

---

## Nostr-First Event Model

Buzz embraces a **Nostr-first event model**, where every action — human chat message, agent action, workflow step, or system event — is a cryptographically signed Nostr event identified by a `kind` integer. This event-centric design unifies identity, authorization, data, and workflows under a single extensible protocol layer.

### Key Event Kinds

The Nostr protocol organizes event content by integer `kind`. Buzz registers and validates an extensive set of standardized and custom kinds within its relay event ingestion pipeline. These event kinds serve as the protocol’s semantic building blocks.

| Kind | Symbol | Description |
|---|---|---|
| `1` | `KIND_TEXT_NOTE` | Standard Nostr text note. |
| `5` | `KIND_DELETION` | NIP-09 event deletion marker. |
| `7` | `KIND_REACTION` | NIP-25 reactions (likes, emojis). |
| `9` | `KIND_STREAM_MESSAGE` | NIP-29 group chat message event. |
| `1617` | `KIND_GIT_PATCH` | NIP-34 Git patch event. |
| `1984` | `KIND_REPORT` | NIP-56 report event for moderation. |
| `20001` | `KIND_PRESENCE_UPDATE` | Ephemeral presence updates, stored in Redis. |
| `30078` | `KIND_READ_STATE` | NIP-78 application-specific data (e.g., read state). |
| `30175` | `KIND_PERSONA` | Persona/team data projection. |
| `30176` | `KIND_TEAM` | Team projection event. |
| `30177` | `KIND_MANAGED_AGENT` | Managed agent projection event. |
| `30300` | `KIND_EVENT_REMINDER` | Event reminders and notification triggers. |
| `30315` | `KIND_USER_STATUS` | User status event. |
| `30617` | `KIND_REPO_ANNOUNCEMENT` | Repository metadata announcements. |
| `30618` | `KIND_REPO_STATE` | Repository state synchronization event. |
| `40002` | `KIND_STREAM_MESSAGE_V2` | Version 2 stream message format. |
| `48100-03` | Huddle lifecycle events | Real-time audio huddle lifecycle events. |

These `kind` integers are defined and exported in [desktop/src/shared/constants/kinds.ts:1-140]() and central to event classification in `buzz-relay` ingestion. Standard NIPs are enhanced by Buzz-native additions, enabling advanced features like membership notifications, approvals, and workflows.

Sources: [crates/buzz-db/src/store/event.rs:12-15](), [desktop/src/shared/constants/kinds.ts:1-140](), [README.md:36-41]()

---

## Relay-as-Single-Source-of-Truth Principle

Buzz's architecture positions its relay server as **the immutable, authoritative source of all workspace state**. This centralization simplifies consistency and auditability.

- **Event Persistence:** Events are stored durably in a Postgres database via the `buzz-db` crate, which implements partitioning and indexing for scale.
- **Community-Scoped Authorization:** Before any event handling, the relay resolves the request's community tenant by matching connection host to a `CommunityId`. All queries and writes are scoped accordingly.
- **Signature & Membership Validation:** All incoming events must have valid cryptographic signatures (NIP-42), and membership status is validated (NIP-29) per community.
- **Fan-out and Notifications:** Upon event persistence, the relay fans out updates to WebSocket subscribers locally and across cluster nodes via Redis pub/sub channels.
- **No Gossip, No Replication:** Buzz explicitly avoids P2P or gossip protocols, keeping all state changes strictly funneled through a canonical relay instance or cluster.

### Relay Event Ingest Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["Client sends event over WebSocket"]
        AuthCheck["Relay verifies NIP-42 authentication and membership"]
        Validate["Signature & kind validation (buzz-auth, buzz-core)"]
        DbPersist["Persist event to Postgres (buzz-db)"]
        PubSubNotify["Publish event to Redis pub/sub"]
        FanOut["Fan out event to subscribed clients"]
    end

    subgraph "Code Entity Space"
        WsHandler["WebSocketHandler (buzz-relay/src/ws.rs)"]
        IngestEvent["ingest_event (buzz-relay/src/handlers/ingest.rs)"]
        VerifyEvent["verify_event (buzz-core/src/verification.rs)"]
        Nip42Auth["nip42_auth (buzz-auth/src/lib.rs)"]
        StoreEvent["event::insert_event (buzz-db/src/store/event.rs)"]
        RedisPub["PubSubManager::publish (buzz-pubsub/src/lib.rs)"]
        SubscriptionRegistry["SubscriptionRegistry (buzz-relay/src/state.rs)"]
    end

    UserMsg --> WsHandler
    WsHandler --> Nip42Auth
    Nip42Auth --> VerifyEvent
    VerifyEvent --> IngestEvent
    IngestEvent --> StoreEvent
    StoreEvent --> RedisPub
    RedisPub --> SubscriptionRegistry
    SubscriptionRegistry --> FanOut
```
Title: Relay Event Ingest Flow

This flow ensures that all events pass through strict validation, persistence, and indexing before becoming visible to clients.

Sources: [ARCHITECTURE.md:7-8](), [crates/buzz-db/src/store/event.rs:1-6](), [crates/buzz-db/src/runtime/mod.rs:37-50]()

---

## Community and Tenant Scoping

Buzz supports multi-tenancy via a strict **community scoping** model:

- Every event, channel, member, and related row in the database carries a `community_id` UUID column, enforced as NOT NULL. This tenant key is never client-supplied but resolved from the request host.
- The relay resolves `req.community = resolve_host(connection.host)` prior to authenticating or processing any request, over all protocols (WebSocket, HTTP, media, Git) [ARCHITECTURE.md:12-15]().
- Unknown or unauthorized hosts reject connections immediately (fail-closed).
- This tenant scoping is consistent in the distributed database schema, guarded by foreign key and unique constraints that include `community_id`.

### Database Tenant Isolation Diagram

```mermaid
graph TD
    A[communities table (operator-global)]
    B[channels (community_id, id)]
    C[channel_members (community_id, channel_id, pubkey)]
    D[events (partitioned on created_at, community_id scoped)]
    E[subscriptions (community_id scoped)]

    A --> B
    B --> C
    B --> D
    A --> E
```
Title: Database Tenant Isolation

Every tenant-scoped table includes `community_id` as its leading key column, ensuring data from distinct communities remains isolated.

- The multi-tenant environment is described in `schema/schema.sql` along with triggers that enforce immutability and write fences around `community_id` changes.
- The `CommunityConnectionRegistry` in `buzz-relay/src/state.rs` tracks live WebSocket connections per community to enable bulk disconnects (such as during community deletion or fencing).

Sources: [ARCHITECTURE.md:9-15](), [crates/buzz-db/src/store/deletion.rs:73-112](), [crates/buzz-db/src/store/community.rs:1-10](), [crates/buzz-relay/src/api/operator.rs:20-21]()

---

## Crate Dependency Hierarchy

Buzz is organized as a Rust workspace of interdependent crates:

```mermaid
graph BT
    subgraph "Application Entry Points"
        buzz-relay["buzz-relay\n(Server, Axum WebSocket/HTTP)"]
        buzz-cli["buzz-cli\n(Command line agent)"]
        sprig["sprig\n(Multicall binary wrapper)"]
    end

    subgraph "Core Logic & Domain"
        buzz-core["buzz-core\n(Event Kinds, CommunityId, Verification)"]
        buzz-auth["buzz-auth\n(NIP-42 and NIP-98/Auth state)"]
        buzz-sdk["buzz-sdk\n(Event builders and types)"]
        buzz-workflow["buzz-workflow\n(YAML workflow engine)"]
    end

    subgraph "Infrastructure & Storage"
        buzz-db["buzz-db\n(Postgres persistence, schema)"]
        buzz-pubsub["buzz-pubsub\n(Redis presence, pub/sub)"]
        buzz-search["buzz-search\n(Full-text search index)"]
        buzz-audit["buzz-audit\n(Hash-chain ledger, audit log)"]
        buzz-deletion["buzz-deletion\n(Community deletion engine)"]
    end

    buzz-relay --> buzz-core
    buzz-relay --> buzz-auth
    buzz-relay --> buzz-db
    buzz-relay --> buzz-pubsub
    buzz-relay --> buzz-workflow
    buzz-relay --> buzz-search
    buzz-relay --> buzz-audit
    buzz-relay --> buzz-deletion

    buzz-cli --> buzz-sdk
    buzz-cli --> buzz-ws-client

    sprig --> buzz-acp
    sprig --> buzz-agent
    sprig --> buzz-cli

    buzz-db --> buzz-core
    buzz-auth --> buzz-core
    buzz-search --> buzz-db
    buzz-deletion --> buzz-db
    buzz-deletion --> buzz-core
```
Title: Crate Dependency Hierarchy

- `buzz-relay` is the central server coordinator, combining authentication, event ingestion, subscription management, database handling, RPC, and workflow drivers.
- `buzz-auth` handles NIP-42 signature validation and authentication state, including custom identity assertions.
- `buzz-db` manages database access, migrations, schema state, and implements all SQL persistence for events, memberships, and community state.
- `buzz-pubsub` encapsulates Redis usage for ephemeral presence and global event fan-out.
- `buzz-core` defines core data types, event kinds, verification functions, and tenant scoping types.
- `buzz-sdk` powers client and agent event builders and protocol typing.
- `buzz-deletion` provides the durable whole-community deletion engine and store adapters [crates/buzz-deletion/src/lib.rs:1-4]().

Sources: [crates/buzz-deletion/src/lib.rs:1-4](), [ARCHITECTURE.md:67-68](), [VISION.md:80-83]()

---

## Custom Nostr Improvement Proposals (NIPs)

Buzz defines several custom or extended NIPs to enhance Nostr for multi-tenant, team, and agent collaboration scenarios. These are documented in `docs/nips/` for protocol evolution.

| NIP | Description |
|---|---|
| **NIP-OA** | Owner Approval protocol for action confirmation workflows. |
| **NIP-AA** | Agent Authentication for agent identity claims and sessions. |
| **NIP-PL** | Push Leases for tokenized push notification grants. |
| **NIP-AP** | Agent Persona model describing agent personas and profiles. |
| **NIP-AE** | Agent Events, a schema for agent lifecycle and activity. |
| **NIP-AM** | Agent Metrics for agent telemetry and event tracing. |
| **NIP-RS** | Read State snapshots for concurrent read position syncing. |
| **NIP-MP** | Multi-project grouping for aggregating related git repos. |
| **NIP-FI** | Federated Identity authorization, combining OIDC assertions with NIP-42 key possession proofs. |
| **NIP-FA** | Federated Identity Disconnect API for issuer-initiated session termination. |

### NIP-FI Highlights

- Provides **stateless federated identity authorization** [docs/nips/NIP-FI.md:17-18]().
- Requires a JWS identity assertion signed by a trusted issuer alongside NIP-42 proof [docs/nips/NIP-FI.md:17-18]().
- The relay verifies issuer allowlists per community, assertion correctness, and expiration offline [docs/nips/NIP-FI.md:20-23]().
- Eliminates relay-side persistent identity state; the identity→key binding exists in the token only [docs/nips/NIP-FI.md:119-121]().

More details are in the `docs/nips/NIP-FI.md` document, defining the exact claims expected and validation steps.

Sources: [docs/nips/NIP-FI.md:1-131](), [docs/nips/NIP-FA.md:1-10]()

---

# Summary

This leaf page detailed the foundational architectural principles and core design patterns of Buzz:

- A **Nostr-first** event-driven protocol uniting humans, agents, and workflows into a single auditable event stream.
- The relay acts as the **single source of truth**, with strict **community tenant scoping** resolved from URL hosts to isolate data securely.
- Tenant-aware Postgres schema with community keys on all business data and redundant enforcement via triggers and indexes.
- A layered **crate dependency hierarchy** organizing the monorepo into authentication, storage, relay logic, and agent tooling.
- Definitions of the key **event kinds** that constitute the protocol surface and the custom NIPs extending Nostr semantics.

This architecture balances open extensibility with strong security boundaries and operational clarity, enabling scalable multi-tenant collaboration powered by Nostr’s cryptographic foundations.

---

Sources:
[ARCHITECTURE.md:1-120]()
[crates/buzz-db/src/store/event.rs:1-136]()
[crates/buzz-db/src/store/deletion.rs:1-188]()
[crates/buzz-db/src/runtime/tests.rs:1-197]()
[desktop/src/shared/constants/kinds.ts:1-140]()
[crates/buzz-db/src/runtime/mod.rs:1-195]()
[docs/nips/NIP-FI.md:1-131]()
[VISION.md:1-118]()
[crates/buzz-relay/src/api/operator.rs:1-204]()
[crates/buzz-db/tests/observability_source.rs:1-159]()
[crates/buzz-deletion/src/lib.rs:1-196]()

---

# Page: Getting Started & Local Development

# Getting Started & Local Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/ci/minio/README.md](.github/ci/minio/README.md)
- [.github/workflows/_ci-desktop.yml](.github/workflows/_ci-desktop.yml)
- [.github/workflows/mesh-lifecycle.yml](.github/workflows/mesh-lifecycle.yml)
- [.github/workflows/sprig.yml](.github/workflows/sprig.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Justfile](Justfile)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [bin/.lefthookrc](bin/.lefthookrc)
- [bin/.pnpm-11.4.0.pkg](bin/.pnpm-11.4.0.pkg)
- [bin/pnpm](bin/pnpm)
- [crates/buzz-admin/src/main.rs](crates/buzz-admin/src/main.rs)
- [crates/buzz-db/src/lib.rs](crates/buzz-db/src/lib.rs)
- [crates/buzz-db/src/runtime/migration.rs](crates/buzz-db/src/runtime/migration.rs)
- [crates/buzz-db/src/store/mod.rs](crates/buzz-db/src/store/mod.rs)
- [crates/buzz-relay/CHANGELOG.md](crates/buzz-relay/CHANGELOG.md)
- [crates/buzz-relay/Cargo.toml](crates/buzz-relay/Cargo.toml)
- [crates/buzz-relay/src/api/mod.rs](crates/buzz-relay/src/api/mod.rs)
- [crates/buzz-relay/src/audio/handler.rs](crates/buzz-relay/src/audio/handler.rs)
- [crates/buzz-relay/src/config.rs](crates/buzz-relay/src/config.rs)
- [crates/buzz-relay/src/connection.rs](crates/buzz-relay/src/connection.rs)
- [crates/buzz-relay/src/handlers/auth.rs](crates/buzz-relay/src/handlers/auth.rs)
- [crates/buzz-relay/src/lib.rs](crates/buzz-relay/src/lib.rs)
- [crates/buzz-relay/src/main.rs](crates/buzz-relay/src/main.rs)
- [crates/buzz-relay/src/router.rs](crates/buzz-relay/src/router.rs)
- [crates/buzz-relay/src/state.rs](crates/buzz-relay/src/state.rs)
- [crates/sprig/Cargo.toml](crates/sprig/Cargo.toml)
- [crates/sprig/src/main.rs](crates/sprig/src/main.rs)
- [deny.toml](deny.toml)
- [deploy/charts/buzz/ci/quickstart-values.yaml](deploy/charts/buzz/ci/quickstart-values.yaml)
- [deploy/compose/README.md](deploy/compose/README.md)
- [deploy/compose/compose.yml](deploy/compose/compose.yml)
- [docker-compose.harness.yml](docker-compose.harness.yml)
- [docker-compose.yml](docker-compose.yml)
- [lefthook.yml](lefthook.yml)
- [mobile/android/gradle/wrapper/gradle-wrapper.properties](mobile/android/gradle/wrapper/gradle-wrapper.properties)
- [mobile/android/settings.gradle.kts](mobile/android/settings.gradle.kts)
- [package.json](package.json)
- [patches/isomorphic-git.patch](patches/isomorphic-git.patch)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [renovate.json](renovate.json)
- [schema/schema.sql](schema/schema.sql)
- [scripts/build-sprig.sh](scripts/build-sprig.sh)
- [scripts/check-push-head-scope.sh](scripts/check-push-head-scope.sh)
- [scripts/ci-apt-retry.sh](scripts/ci-apt-retry.sh)
- [scripts/ci-apt-retry.test.mjs](scripts/ci-apt-retry.test.mjs)
- [scripts/ci-mesh-lifecycle-smoke.sh](scripts/ci-mesh-lifecycle-smoke.sh)
- [scripts/ci-required-gates.test.mjs](scripts/ci-required-gates.test.mjs)
- [scripts/ci-runtime-selection.mjs](scripts/ci-runtime-selection.mjs)
- [scripts/run-tests.sh](scripts/run-tests.sh)
- [scripts/test-mobile-gateway-recipes.sh](scripts/test-mobile-gateway-recipes.sh)
- [scripts/without-git-env.sh](scripts/without-git-env.sh)
- [web/package.json](web/package.json)
- [web/src/main.tsx](web/src/main.tsx)
- [web/src/shared/styles/globals.css](web/src/shared/styles/globals.css)
- [web/tailwind.config.js](web/tailwind.config.js)

</details>



This page outlines the prerequisites and workflows for setting up a Buzz development environment. The Buzz codebase is a polyglot monorepo comprising a Rust relay server, a Tauri-based desktop application (React/TypeScript), a Flutter mobile app, and a suite of agent-related tools.

## Prerequisites

Before starting, ensure the following tools are installed on your host machine:

- **Docker & Docker Compose**: Required for running the infrastructure stack including Postgres, Redis, MinIO, etc. [[Justfile:37-41]]()
- **Rust Toolchain**: Rust 1.88 or later is needed to build and run the Rust crates [[Cargo.lock:1-249]]()
- **Node.js & pnpm**: Used for managing frontend dependencies and building desktop and web clients. Node 24+ and pnpm 10+ are recommended [[pnpm-lock.yaml:1-172]]()
- **Flutter**: Used for mobile app development.
- **Just**: The task runner powering all main dev commands in this repo [[Justfile:1-200]]()
- **Hermit (Recommended)**: Manages pinned versions for tools like Rust, Node, and lefthook under the `bin/` directory to keep reproducible dev environments [[Justfile:29-36]]()

Sources: [[Justfile:29-47]](), [[Cargo.lock:1-249]](), [[pnpm-lock.yaml:1-172]]()

---

## Initial Setup

Buzz leverages the `Justfile` task runner for managing all development workflows.

### Steps for Environment Initialization

1. **Activate Hermit**  
   Hermit symlinks pinned versions of required binaries (Rust, Node, etc.) into `bin/`. Activate it in your shell:  
   ```bash
   . ./bin/activate-hermit
   ```

2. **Bootstrap**  
   Downloads Hermit-managed tools by running version `--version` commands, verifies Docker availability, and creates a local `.env` from `.env.example` if needed. It also generates a random stable relay key in `.env` for local relay use:  
   ```bash
   just bootstrap
   ```

3. **Setup**  
   Starts all Docker services (Postgres, Redis, MinIO, Adminer), runs database migrations, and installs desktop JS dependencies:  
   ```bash
   just setup
   ```

#### Data Flow: Local Environment Initialization

```mermaid
graph TD
    C[("Command Line: just setup")]
    S["scripts/dev-setup.sh"]
    M["buzz-admin migration runner"]
    DB["buzz-postgres"]
    REDIS["buzz-redis"]
    MINIO["buzz-minio"]
    ADMINER["buzz-adminer"]
    SEED["scripts/seed-local-community.sh"]

    C --> S
    S --> DB
    S --> REDIS
    S --> MINIO
    S --> ADMINER
    S --> M
    M --> DB
    S --> SEED
    SEED --> DB
```

This flow demonstrates that `just setup` orchestrates the infrastructure startup and schema migrations plus seeds community metadata into Postgres.

Sources: [[Justfile:26-51]](), [[Justfile:187-190]](), [[.env.example:1-16]]()

---

## Local Infrastructure

The root-level `docker-compose.yml` defines the core infrastructure needed to run Buzz locally. `just` ensures these services start and become healthy before proceeding [[Justfile:187-190]]().

| Service         | Default Port | Role                                                   |
|-----------------|--------------|--------------------------------------------------------|
| buzz-postgres   | 5432         | Primary relational event store backing Buzz-relay      |
| buzz-redis      | 6379         | Redis pub/sub for real-time fan-out, presence, typing |
| buzz-minio      | 9000         | S3-compatible blob storage backing buzz-media (Blossom)|
| buzz-adminer    | 8082         | Web UI for database inspection/debugging               |
| buzz-keycloak   | 8180         | Local OIDC/OAuth2 for testing authentication           |
| buzz-prometheus | 9090         | Metrics collection for relay performance                |

This stack provides the database, cache, object storage, and observability layers required for local development.

Sources: [[docker-compose.yml]](), [[Justfile:187-190]](), [[.env.example:21-29]](), [[.env.example:43-44]](), [[.env.example:83-84]]()

---

## Running the Application

### 1. Running the Relay Server

The Buzz relay server is a Rust async HTTP + WebSocket server built with Axum. It acts as the central source of truth, processing Nostr events with multi-tenant, community-aware state management.

Run in dev via:  
```bash
just relay
```

For a release build optimized for production:  
```bash
just relay-release
```

The relay uses the `.env` config (generated from `.env.example`) to bind ports, connect to DB/Redis, and read keys. The `BUZZ_RELAY_PRIVATE_KEY` is essential for the relay's identity and is generated by `just bootstrap` if not present [[crates/buzz-relay/src/main.rs:54-62]](). The relay's configuration is managed by the `Config` struct [[crates/buzz-relay/src/config.rs:117-157]]().

#### Relay Server Startup Flow

```mermaid
graph TD
    A[("main()")] --> B{Load Config};
    B --> C{Connect DB Pools};
    C --> D{Run Migrations};
    D --> E{Initialize Services};
    E --> F{Build Router};
    F --> G{Start Server};

    subgraph Config
        B -- "BUZZ_BIND_ADDR" --> Config_BindAddr[("Config::bind_addr")];
        B -- "DATABASE_URL" --> Config_DbUrl[("Config::database_url")];
        B -- "REDIS_URL" --> Config_RedisUrl[("Config::redis_url")];
        B -- "BUZZ_RELAY_PRIVATE_KEY" --> Config_RelayKey[("Config::relay_keypair_from_config")];
    end

    subgraph Database
        C --> Db_Connect[("Db::connect_writer_pool")];
        D --> Db_Migrate[("migration::run_migrations")];
    end

    subgraph Services
        E --> AuthSvc[("AuthService::new")];
        E --> PubSubMgr[("PubSubManager::new")];
        E --> SearchSvc[("SearchService::new")];
        E --> AuditSvc[("AuditService::new")];
        E --> WorkflowEng[("WorkflowEngine::new")];
    end

    subgraph Server
        F --> Router_Build[("router::build_router")];
        G --> Axum_Serve[("axum::Server::serve")];
    end

    style Config_BindAddr fill:#fff,stroke:#333,stroke-width:2px
    style Config_DbUrl fill:#fff,stroke:#333,stroke-width:2px
    style Config_RedisUrl fill:#fff,stroke:#333,stroke-width:2px
    style Config_RelayKey fill:#fff,stroke:#333,stroke-width:2px
    style Db_Connect fill:#fff,stroke:#333,stroke-width:2px
    style Db_Migrate fill:#fff,stroke:#333,stroke-width:2px
    style AuthSvc fill:#fff,stroke:#333,stroke-width:2px
    style PubSubMgr fill:#fff,stroke:#333,stroke-width:2px
    style SearchSvc fill:#fff,stroke:#333,stroke-width:2px
    style AuditSvc fill:#fff,stroke:#333,stroke-width:2px
    style WorkflowEng fill:#fff,stroke:#333,stroke-width:2px
    style Router_Build fill:#fff,stroke:#333,stroke-width:2px
    style Axum_Serve fill:#fff,stroke:#333,stroke-width:2px
```

This diagram illustrates the main steps the `buzz-relay` takes during startup, from configuration loading to serving requests. Key services like `AuthService`, `PubSubManager`, and `SearchService` are initialized and made available through the `AppState` [[crates/buzz-relay/src/state.rs:19-29]]().

### 2. Running the Desktop App

The desktop client is a Tauri 2 app combining a Rust backend with React/TypeScript frontend.

Run the full backend + desktop app setup with live rebuild/watch including the relay:  
```bash
just dev
```

Note the desktop Tauri build requires so-called *sidecar* binaries (supporting ACP, agents, git auth, relay mesh, etc.) to exist as empty placeholder files under `desktop/src-tauri/binaries/` during dev. The `_ensure-sidecar-stubs` task creates these placeholders automatically [[Justfile:167-180]]().

### 3. Running the Mobile App

The mobile app is a Flutter application located in the `mobile/` directory.

Developers can build, test, and run this app using Flutter tooling. For example, to run on an Android emulator:
```bash
cd mobile
flutter run
```

Sources: [[Justfile:167-180]](), [[crates/buzz-relay/src/main.rs:1-62]](), [[crates/buzz-relay/src/config.rs:117-157]](), [[crates/buzz-relay/src/state.rs:19-29]](), [[crates/buzz-db/src/runtime/migration.rs:32-38]]()

---

## Testing & Quality Workflow

Buzz enforces strict validation and testing standards with git hooks and continuous integration.

### Linting and Formatting

Run all linting, formatting, and style checks with a single command before committing:  
```bash
just check
```

To auto-fix formatting/lint issues:  
```bash
just fix-all
```

These run Rust `cargo fmt` and `clippy`, desktop JS checks, and mobile Dart/Flutter checks [[Justfile:96-166]]().

### Executing Tests

Tests are divided into:

| Test Type        | Command                 | Description                                   |
|------------------|-------------------------|-----------------------------------------------|
| Unit tests       | `just test-unit`         | Rust workspace unit tests without infra      |
| Integration tests | `just test`              | Integration tests requiring Postgres/Redis   |
| End-to-end tests | `just test-e2e`          | End-to-end tests using Playwright (not shown in Justfile snippet) |

The test scripts load `.env` and environment variables before running cargo test on individual crates [[scripts/run-tests.sh:34-50]]().

#### Test Execution Flow

```mermaid
graph TD
    A[("just test")] --> B{Load .env};
    B --> C{Ensure Infra (Docker)};
    C --> D{Run Unit Tests};
    D --> E{Run Integration Tests};
    E --> F{Report Results};

    subgraph Unit_Tests
        D --> D1["cargo test -p buzz-core"];
        D --> D2["cargo test -p buzz-audit"];
        D --> D3["cargo test -p buzz-auth"];
        D --> D4["cargo test -p buzz-pubsub"];
        D --> D5["cargo test -p buzz-db --lib"];
        D --> D6["cargo test -p buzz-sdk --lib"];
        D --> D7["cargo test -p buzz-acp"];
        D --> D8["cargo test -p buzz-dev-mcp"];
        D --> D9["cargo test -p buzz-push-gateway"];
    end

    subgraph Integration_Tests
        E --> E1["cargo test --workspace --tests -- --ignored"];
    end

    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style D1 fill:#fff,stroke:#333,stroke-width:2px
    style D2 fill:#fff,stroke:#333,stroke-width:2px
    style D3 fill:#fff,stroke:#333,stroke-width:2px
    style D4 fill:#fff,stroke:#333,stroke-width:2px
    style D5 fill:#fff,stroke:#333,stroke-width:2px
    style D6 fill:#fff,stroke:#333,stroke-width:2px
    style D7 fill:#fff,stroke:#333,stroke-width:2px
    style D8 fill:#fff,stroke:#333,stroke-width:2px
    style D9 fill:#fff,stroke:#333,stroke-width:2px
    style E1 fill:#fff,stroke:#333,stroke-width:2px
```

This diagram shows how `just test` orchestrates the execution of various test suites, ensuring the environment is ready and then running unit and integration tests across different crates. The `scripts/run-tests.sh` script is central to this process [[scripts/run-tests.sh:1-173]]().

### DCO Sign-off

Every commit requires a Developer Certificate of Origin sign-off with `git commit -s`. The `just hooks` task installs a `commit-msg` git hook to automate adding the sign-off trailer [[Justfile:65]]().

Sources: [[Justfile:54-66]](), [[Justfile:96-166]](), [[scripts/run-tests.sh:1-173]]()

---

## The Hermit Toolchain Environment (`bin/` Directory)

Hermit manages fixed versions of dependencies and tools in `bin/`. The `Justfile` tasks rely on Hermit for stable tooling across dev machines.

Hermit symlinks tools like:

- `cargo`
- `node`
- `pnpm`
- `lefthook`

Hermit's self-downloading and pinning avoids environment issues from incompatible versions or system tool upgrades [[Justfile:29-36]]().

Activating Hermit in your shell ensures tasks pick the pinned versions:

```bash
. ./bin/activate-hermit
```

Sources: [[Justfile:29-36]]()

---

## Justfile Task Runner

The `Justfile` in the root directory is the main entry point for Buzz development operations.

### Key Tasks

| Task              | Description                                       |
|-------------------|-------------------------------------------------|
| `just bootstrap`  | Ensures toolchain with Hermit and creates `.env`|
| `just setup`      | Starts Docker infra, runs migrations, installs deps |
| `just relay`      | Runs the relay server in development mode        |
| `just relay-release` | Runs the relay server in release mode          |
| `just dev`        | Runs full dev mode including desktop app and relay |
| `just reset`      | Deletes all development data but preserves installed Buzz [[Justfile:69-72]]() |
| `just logs`       | Tails Docker service logs for infra components [[Justfile:82-84]]() |

### Sidecar Stub Management

Tauri requires sidecar binaries to be present at build time in `desktop/src-tauri/binaries/`. The task `_ensure-sidecar-stubs` creates empty files for these executables, avoiding rebuild invalidation from touching existing files [[Justfile:167-180]]().

### Desktop Sidecar Architecture

```mermaid
graph LR
    subgraph Tauri_App["desktop/src-tauri"]
        STATE["AppState (Rust)"]
        CMD["commands/ (Rust commands)"]
    end

    subgraph Sidecar_Bins["Sidecar binaries (externalBin)"]
        ACP["buzz-acp"]
        AGENT["buzz-agent"]
        MCP["buzz-dev-mcp"]
        G_CRED["git-credential-nostr"]
        BUZZ_CLI["buzz-cli"]
        K8S["buzz-backend-kubernetes"]    
    end

    STATE -->|manages process| ACP
    ACP -->|ACP wire protocol| AGENT
    AGENT -->|MCP protocol| MCP
    CMD -->|invokes| STATE
```

The Rust AppState manages interactions with these sidecar proxies that support agent harnesses, git credential helpers, and backend compute.

Sources: [[Justfile:167-180]](), [[AGENTS.md:103-132]]()

---

# Summary

This page covers the complete process for getting started and working locally with the Buzz codebase, from prerequisites and environment setup, through running the relay and desktop app, to the testing and quality assurance workflow. The Hermit toolchain environment and the Justfile task runner are core to maintaining a reproducible and robust development experience.

---

Sources:  
- [[Justfile:1-200]]()  
- [[AGENTS.md:103-132]]()  
- [[scripts/run-tests.sh:1-173]]()  
- [[crates/buzz-relay/src/main.rs:1-62]]()  
- [[crates/buzz-relay/src/config.rs:117-157]]()  
- [[crates/buzz-relay/src/state.rs:19-29]]()  
- [[crates/buzz-db/src/runtime/migration.rs:32-38]]()  
- [[.env.example:1-135]]()  
- [[Cargo.lock:1-249]]()  
- [[pnpm-lock.yaml:1-172]]()

---

# Page: Relay Server (buzz-relay)

# Relay Server (buzz-relay)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Justfile](Justfile)
- [crates/buzz-admin/src/main.rs](crates/buzz-admin/src/main.rs)
- [crates/buzz-db/src/lib.rs](crates/buzz-db/src/lib.rs)
- [crates/buzz-db/src/runtime/migration.rs](crates/buzz-db/src/runtime/migration.rs)
- [crates/buzz-db/src/store/mod.rs](crates/buzz-db/src/store/mod.rs)
- [crates/buzz-relay-mesh/Cargo.toml](crates/buzz-relay-mesh/Cargo.toml)
- [crates/buzz-relay-mesh/src/lib.rs](crates/buzz-relay-mesh/src/lib.rs)
- [crates/buzz-relay-mesh/src/membership.rs](crates/buzz-relay-mesh/src/membership.rs)
- [crates/buzz-relay-mesh/src/runtime.rs](crates/buzz-relay-mesh/src/runtime.rs)
- [crates/buzz-relay-mesh/src/telemetry.rs](crates/buzz-relay-mesh/src/telemetry.rs)
- [crates/buzz-relay/CHANGELOG.md](crates/buzz-relay/CHANGELOG.md)
- [crates/buzz-relay/Cargo.toml](crates/buzz-relay/Cargo.toml)
- [crates/buzz-relay/src/api/mod.rs](crates/buzz-relay/src/api/mod.rs)
- [crates/buzz-relay/src/audio/handler.rs](crates/buzz-relay/src/audio/handler.rs)
- [crates/buzz-relay/src/config.rs](crates/buzz-relay/src/config.rs)
- [crates/buzz-relay/src/connection.rs](crates/buzz-relay/src/connection.rs)
- [crates/buzz-relay/src/handlers/auth.rs](crates/buzz-relay/src/handlers/auth.rs)
- [crates/buzz-relay/src/lib.rs](crates/buzz-relay/src/lib.rs)
- [crates/buzz-relay/src/main.rs](crates/buzz-relay/src/main.rs)
- [crates/buzz-relay/src/mesh_boot.rs](crates/buzz-relay/src/mesh_boot.rs)
- [crates/buzz-relay/src/metrics.rs](crates/buzz-relay/src/metrics.rs)
- [crates/buzz-relay/src/router.rs](crates/buzz-relay/src/router.rs)
- [crates/buzz-relay/src/startup_steps.rs](crates/buzz-relay/src/startup_steps.rs)
- [crates/buzz-relay/src/state.rs](crates/buzz-relay/src/state.rs)
- [crates/buzz-relay/src/telemetry.rs](crates/buzz-relay/src/telemetry.rs)
- [crates/buzz-relay/src/test_support.rs](crates/buzz-relay/src/test_support.rs)
- [crates/buzz-relay/tests/boot_lifecycle.rs](crates/buzz-relay/tests/boot_lifecycle.rs)
- [deny.toml](deny.toml)
- [schema/schema.sql](schema/schema.sql)
- [scripts/run-tests.sh](scripts/run-tests.sh)

</details>



The `buzz-relay` crate is the central backbone of the Buzz ecosystem. It is a multi-tenant [Nostr](https://github.com/nostr-protocol/nips) relay implemented as an [Axum](https://github.com/rust-lang/axum) server. It serves as the authoritative event store, WebSocket message broker, and HTTP bridge for all Buzz clients (Desktop, Mobile, CLI, and Agents).

The relay is designed for "Sovereign" operation, meaning an individual or organization can own their data while supporting high-performance features like full-text search, media storage, and automated workflows.

## System Role & Capabilities

The relay performs several distinct roles within the architecture:

- **Event Store**: Persists signed Nostr events to Postgres via the `buzz-db` crate.
- **WebSocket Handler**: Manages long-lived NIP-01/NIP-29 connections for real-time message delivery.
- **Multi-tenant Host**: Resolves the community based on the inbound connection, ensuring strict isolation between different workspaces hosted on the same infrastructure.
- **HTTP Bridge**: Provides REST-like endpoints for events (`POST /events`), queries (`POST /query`), and counts (`POST /count`) to support non-WebSocket clients and agents.
- **Media & Git Server**: Hosts the Blossom-compliant media API and the Git Smart HTTP transport for repository hosting.
- **Audio Signaling**: Handles WebSocket connections for real-time huddle audio signaling and frame relay.

### Code Entity Map: Relay Core

```mermaid
graph LR
    subgraph RelayCore
        Main_rs["crates/buzz-relay/src/main.rs"]
        AppState_rs["crates/buzz-relay/src/state.rs::AppState"]
        Router_rs["crates/buzz-relay/src/router.rs::build_router"]
        Config_rs["crates/buzz-relay/src/config.rs::Config"]
        ConnControl_rs["crates/buzz-relay/src/state.rs::CommunityConnectionControl"]
    end

    Main_rs --> AppState_rs
    Main_rs --> Router_rs
    Router_rs --> ConnControl_rs
    Router_rs --> Config_rs
```

| Component | Code Entity | Responsibility |
|---|---|---|
| Server Entry | `crates/buzz-relay/src/main.rs` | Initializes telemetry, DB pools, and starts the Axum server [crates/buzz-relay/src/main.rs:4-31]() |
| State Management | `crates/buzz-relay/src/state.rs::AppState` | Holds shared resources: `Db`, `PubSubManager`, `AuthService`, and more [crates/buzz-relay/src/state.rs:18-38]() |
| Router | `crates/buzz-relay/src/router.rs::build_router` | Defines HTTP and WebSocket route tree including Git and Media endpoints [crates/buzz-relay/src/router.rs:23-29]() |
| Config | `crates/buzz-relay/src/config.rs::Config` | Loads environment variables for ports, URLs, and security policies [crates/buzz-relay/src/config.rs:117-121]() |
| Connection Control | `crates/buzz-relay/src/state.rs::CommunityConnectionControl` | Manages per-socket lifecycle, including cancellation and disconnect reasons [crates/buzz-relay/src/state.rs:95-111]() |

Sources: [crates/buzz-relay/src/main.rs:4-31](), [crates/buzz-relay/src/state.rs:18-38](), [crates/buzz-relay/src/router.rs:23-29](), [crates/buzz-relay/src/config.rs:117-121](), [crates/buzz-relay/src/state.rs:95-111]().

---

## Subsystem Overview

The relay's functionality is partitioned into several specialized subsystems. Detailed technical coverage is provided in dedicated child pages.

### Event Pipeline & Subscription System

This subsystem handles event ingestion, signature verification (NIP-42), membership gating, Postgres persistence, Redis fan-out, and subscription management.

- Events enter through WebSocket or HTTP endpoints and are passed through an authentication and validation pipeline.
- Membership gating ensures event access aligns with community scope and user roles.
- A `SubscriptionRegistry` maintains a three-tier lookup for efficient fan-out to connected clients.
- Redis is used for cross-instance pub/sub event propagation.

Key classes and functions include `SubscriptionRegistry` [crates/buzz-relay/src/subscription.rs](), connection subscription management [crates/buzz-relay/src/connection.rs](), and the event ingestion pipeline [crates/buzz-relay/src/handlers/auth.rs]().

**For details, see [Event Pipeline & Subscription System](#2.1).**

Sources: [crates/buzz-relay/src/state.rs:37](), [crates/buzz-relay/src/subscription.rs](), [crates/buzz-relay/src/connection.rs](), [crates/buzz-relay/src/handlers/auth.rs]().

---

### Database Layer (buzz-db) & Schema

The Postgres-backed `buzz-db` crate serves as the relay’s durable event store and domain model for communities, channels, members, and more.

- The `events` table is partitioned by month on `created_at` [crates/buzz-db/src/lib.rs:8](), [schema/schema.sql:145]().
- Advisory locking is used for replaceable events consistency [crates/buzz-db/src/runtime/migration.rs:22]().
- Full-text search is implemented using PostgreSQL's `tsvector` [crates/buzz-search/src/lib.rs]().
- The schema and data definitions reside in the `crates/buzz-db/src/store` and `crates/buzz-db/src/runtime` modules [crates/buzz-db/src/lib.rs:24-25]().
- SQL migrations are tracked in the `migrations/` directory [crates/buzz-db/src/runtime/migration.rs:15]().

The `Db` struct manages writer and optional read replica connection pools, enforcing tenant and domain scoping [crates/buzz-db/src/lib.rs:34]().

**For details, see [Database Layer (buzz-db) & Schema](#2.2).**

Sources: [crates/buzz-db/src/lib.rs:8](), [schema/schema.sql:145](), [crates/buzz-db/src/runtime/migration.rs:22](), [crates/buzz-search/src/lib.rs](), [crates/buzz-db/src/lib.rs:24-25](), [crates/buzz-db/src/runtime/migration.rs:15](), [crates/buzz-db/src/lib.rs:34]().

---

### Push Notifications (NIP-PL) & buzz-push-gateway

This pipeline implements push notification support in compliance with NIP-PL:

- "Push Leases" (event kind 30350) represent subscriptions for user notifications [schema/schema.sql:114]().
- Background workers `run_matcher` and `run_delivery_worker` match new events against leases and deliver notifications.
- The `buzz-push-gateway` acts as the last-hop APNs (Apple Push Notification service) delivery proxy.
- Endpoints are secured via dedicated grant tokens and scoped authorizations.

**For details, see [Push Notifications (NIP-PL) & buzz-push-gateway](#2.3).**

Sources: [schema/schema.sql:114](), [crates/buzz-push-gateway/src/main.rs]().

---

### Relay Mesh, Workflows & Supporting Crates

The relay supports advanced features beyond core event hosting:

- **Relay Mesh**: Implements inter-relay replication over QUIC (via `buzz-relay-mesh` crate) [crates/buzz-relay-mesh/src/lib.rs](), enabling federated communities.
- **Workflow Engine**: Executes YAML-as-code automated workflows deployed in the relay (`buzz-workflow` crate) [crates/buzz-relay/src/main.rs:30]().
- **Audit System**: Maintains a cryptographic audit hash-chain for integrity (`buzz-audit` crate) [crates/buzz-relay/src/main.rs:13]().
- **Media Storage**: Uses `buzz-media` (Blossom) for S3-compatible media hosting.
- **Operator CLI & Admin UI**: `buzz-admin` CLI and web interfaces support moderation, reports, feedback, and community management.

These supporting components enable secure distributed operation, live moderation, and extensible automation.

**For details, see [Relay Mesh, Workflows & Supporting Crates](#2.4).**

Sources: [crates/buzz-relay-mesh/src/lib.rs](), [crates/buzz-relay/src/main.rs:30](), [crates/buzz-relay/src/main.rs:13](), [crates/buzz-media/src/lib.rs](), [crates/buzz-admin/src/main.rs]().

---

## High-Level Request Flow

The following diagram illustrates how inbound requests are routed and processed within the relay:

```mermaid
graph TD
    subgraph "Inbound_Request"
        WS["WebSocket Connection (NIP-01)"]
        HTTP_Events["POST /events (NIP-98)"]
        HTTP_Query["POST /query (NIP-98)"]
        HTTP_Media["PUT /media/upload"]
        HTTP_Git["/git/* (Smart HTTP)"]
        HTTP_Huddle["/huddle/{id}/audio (WS)"]
    end

    subgraph "buzz-relay_Axum_Server"
        Router["crates/buzz-relay/src/router.rs::build_router"]
        NipFiGuard["crates/buzz-relay/src/router.rs::nip_fi_assertion_guard"]
        AuthService["buzz-auth::AuthService"]
        EventHandler["crates/buzz-relay/src/connection.rs::handle_connection"]
        BridgeHandler["crates/buzz-relay/src/api/mod.rs::bridge::submit_event"]
        MediaHandler["crates/buzz-relay/src/api/mod.rs::media::upload_blob"]
        GitHandler["crates/buzz-relay/src/api/mod.rs::git::git_router"]
        AudioHandler["crates/buzz-relay/src/audio/handler.rs::ws_audio_handler"]
    end

    subgraph "Shared_Services"
        BuzzDb["buzz-db (Postgres)"]
        BuzzPubSub["buzz-pubsub (Redis)"]
        BuzzSearch["buzz-search (Typesense/Postgres FTS)"]
        BuzzMedia["buzz-media (Blossom/S3)"]
        Workflow["buzz-workflow (Engine)"]
    end

    WS --> Router
    HTTP_Events --> Router
    HTTP_Query --> Router
    HTTP_Media --> Router
    HTTP_Git --> Router
    HTTP_Huddle --> Router

    Router -- "NIP-FI Guard" --> NipFiGuard
    NipFiGuard -- "Upgrade" --> EventHandler
    NipFiGuard -- "NIP-98 Bridge" --> BridgeHandler
    NipFiGuard -- "Blossom" --> MediaHandler
    NipFiGuard -- "Git Transport" --> GitHandler
    NipFiGuard -- "Huddle signaling" --> AudioHandler

    EventHandler -- "Verify & Auth" --> AuthService
    AuthService -- "Persist" --> BuzzDb
    AuthService -- "Fan-out" --> BuzzPubSub
    AuthService -- "Trigger" --> Workflow

    BridgeHandler -- "Query" --> BuzzDb
    BridgeHandler -- "Search" --> BuzzSearch
    
    MediaHandler -- "Store" --> BuzzMedia
```

Sources: [crates/buzz-relay/src/router.rs:34-151](), [crates/buzz-relay/src/connection.rs::handle_connection](), [crates/buzz-relay/src/api/mod.rs](), [crates/buzz-relay/src/audio/handler.rs::ws_audio_handler](), [crates/buzz-db/src/lib.rs](), [crates/buzz-pubsub/src/lib.rs](), [crates/buzz-search/src/lib.rs](), [crates/buzz-media/src/lib.rs](), [crates/buzz-workflow/src/lib.rs]().

---

## Multi-Tenancy & Community Isolation

Multi-tenancy is enforced through a `CommunityId` (a UUID) that tracks the tenant's scope for all socket and event operations [crates/buzz-core/src/community.rs]().

- **Host-Based Resolution**: On connection handshake, the relay resolves the tenant community ID based on the inbound hostname or credential.
- **Strict Isolation**: All WebSocket connections and HTTP API requests are tagged with their community context to ensure cross-tenant data separation.
- **Event Fan-out Policy**: The relay's subscription model filters subscribers by community, so events only broadcast within the proper tenant space.
- **Connection Registry**: The `CommunityConnectionControl` holds active sockets per community, enabling targeted disconnects for policy enforcement like archiving or bans [crates/buzz-relay/src/state.rs:95-111]().

This isolation ensures that each tenant's data and connections remain siloed, providing secure multi-tenant hosting on a single relay instance.

Sources: [crates/buzz-core/src/community.rs](), [crates/buzz-relay/src/state.rs:95-111]().

---

This page serves as the high-level overview parent for the relay server. For intricate technical details of each subsystem, follow the child pages:

- [Event Pipeline & Subscription System](#2.1)
- [Database Layer (buzz-db) & Schema](#2.2)
- [Push Notifications (NIP-PL) & buzz-push-gateway](#2.3)
- [Relay Mesh, Workflows & Supporting Crates](#2.4)

Each expands on the relay’s internals and interactions, including authentication protocols, persistence, message routing, and hosted features.

---

# Page: Event Pipeline & Subscription System

# Event Pipeline & Subscription System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_ci-relay.yml](.github/workflows/_ci-relay.yml)
- [NOSTR.md](NOSTR.md)
- [crates/buzz-core/src/channel.rs](crates/buzz-core/src/channel.rs)
- [crates/buzz-core/src/filter.rs](crates/buzz-core/src/filter.rs)
- [crates/buzz-core/src/kind.rs](crates/buzz-core/src/kind.rs)
- [crates/buzz-db/src/store/channel.rs](crates/buzz-db/src/store/channel.rs)
- [crates/buzz-db/src/store/channel_members.rs](crates/buzz-db/src/store/channel_members.rs)
- [crates/buzz-db/src/store/user.rs](crates/buzz-db/src/store/user.rs)
- [crates/buzz-relay/src/api/bridge.rs](crates/buzz-relay/src/api/bridge.rs)
- [crates/buzz-relay/src/api/gifs.rs](crates/buzz-relay/src/api/gifs.rs)
- [crates/buzz-relay/src/api/profiles.rs](crates/buzz-relay/src/api/profiles.rs)
- [crates/buzz-relay/src/handlers/channel_authz.rs](crates/buzz-relay/src/handlers/channel_authz.rs)
- [crates/buzz-relay/src/handlers/count.rs](crates/buzz-relay/src/handlers/count.rs)
- [crates/buzz-relay/src/handlers/event.rs](crates/buzz-relay/src/handlers/event.rs)
- [crates/buzz-relay/src/handlers/group_state_postgres_tests.rs](crates/buzz-relay/src/handlers/group_state_postgres_tests.rs)
- [crates/buzz-relay/src/handlers/ingest.rs](crates/buzz-relay/src/handlers/ingest.rs)
- [crates/buzz-relay/src/handlers/mod.rs](crates/buzz-relay/src/handlers/mod.rs)
- [crates/buzz-relay/src/handlers/put_user_postgres_tests.rs](crates/buzz-relay/src/handlers/put_user_postgres_tests.rs)
- [crates/buzz-relay/src/handlers/req.rs](crates/buzz-relay/src/handlers/req.rs)
- [crates/buzz-relay/src/handlers/side_effects.rs](crates/buzz-relay/src/handlers/side_effects.rs)
- [crates/buzz-relay/src/handlers/system_channel_postgres_tests.rs](crates/buzz-relay/src/handlers/system_channel_postgres_tests.rs)
- [crates/buzz-relay/src/handlers/system_channels.rs](crates/buzz-relay/src/handlers/system_channels.rs)
- [crates/buzz-search/src/lib.rs](crates/buzz-search/src/lib.rs)
- [crates/buzz-search/src/query.rs](crates/buzz-search/src/query.rs)
- [crates/buzz-search/tests/postgres_fts_integration.rs](crates/buzz-search/tests/postgres_fts_integration.rs)
- [crates/buzz-test-client/tests/e2e_relay.rs](crates/buzz-test-client/tests/e2e_relay.rs)
- [desktop/src/features/messages/lib/membershipGroupPayload.ts](desktop/src/features/messages/lib/membershipGroupPayload.ts)
- [docs/nips/NIP-CL.md](docs/nips/NIP-CL.md)
- [docs/profile-search.md](docs/profile-search.md)

</details>



This page provides a detailed, technical dive into the lifecycle and flow of events in the Buzz relay server. It covers how events are ingested from the network, authenticated via NIP-42 (WebSocket) or NIP-98 (HTTP), cryptographically verified, access-gated via membership checks, persisted to the Postgres-backed `buzz-db`, fanned out across relay pods by Redis, and matched to subscriptions using the `SubscriptionRegistry`'s three-tier lookup strategy.

---

## Event Ingestion Pipeline

The event ingestion pipeline is a transport-neutral path that processes incoming Nostr events irrespective of protocol. Both WebSocket `["EVENT", ...]` frames and HTTP `POST /events` requests ultimately flow into the same logic in the `ingest_event` function [crates/buzz-relay/src/handlers/ingest.rs:1-134]().

### 1. Authentication and Authorization

- **NIP-42 Authentication (WebSocket)**  
  WebSocket clients prove their identity by successfully completing the NIP-42 challenge. This produces an `IngestAuth::Nip42` context that provides the authenticated public key, allowed scopes, and connection ID [crates/buzz-relay/src/handlers/ingest.rs:115-124]().  

- **NIP-98 Authentication (HTTP Bridge)**  
  HTTP requests authenticate with `Authorization: Nostr <base64>` headers containing a signed kind-27235 event per NIP-98. Verification of this token and replay protection is handled in `verify_bridge_auth` [crates/buzz-relay/src/api/bridge.rs:158-166]() and integrated into the `IngestAuth::Http` flow [crates/buzz-relay/src/handlers/ingest.rs:126-133](). A Redis-backed `Nip98ReplayGuard` prevents replay attacks by marking valid proofs as used [crates/buzz-auth/src/nip98.rs:100-100]().

- Both authentication modes ensure only authorized principals may send events, with fine-grained scopes.

### 2. Signature Verification

Post-authentication, events are cryptographically verified to ensure they have valid Schnorr signatures matching their author pubkey, performed by the `verify_event` function in `buzz-core` [crates/buzz-core/src/verification.rs:40-40](). Invalid signatures cause the event to be rejected promptly [crates/buzz-relay/src/handlers/ingest.rs:40](). This enforces authenticity end-to-end.

### 3. Membership Gating

Buzz operates as a multi-tenant relay where access is scoped by community (`CommunityId`):

- **Relay Membership**: For restricted relays, the `relay_members` table controls which pubkeys may send events globally in the relay [crates/buzz-db/src/schema.rs:100-100]().

- **Channel Membership (NIP-29)**: For administrative channel events (kinds 9000–9022), membership checks verify the sender’s role in the channel via the `channel_members` table and gating logic within the ingestion pipeline [crates/buzz-db/src/schema.rs:40-40](). Membership state is cached locally and invalidated on updates for consistency.

- **Author-Only Events**: Certain event kinds (NIP-ER reminders) restrict delivery strictly to the author’s connections, further gating fan-out [crates/buzz-relay/src/handlers/event.rs:133-140]().

### 4. Event Validation and Side Effects

Events are validated depending on their kind and may trigger side effects:

- Parameterized replaceable events (kinds 30000-39999) are validated to ensure atomic updates [crates/buzz-core/src/kind.rs:35-37]().

- Side effects (e.g., updating workflow state, membership cache invalidation) are handled for certain admin kinds and specific event kinds [crates/buzz-relay/src/handlers/side_effects.rs:26-37]().

- For instance, after a user is kicked from a channel, live connections are evicted and workflows disabled to enforce access revocation immediately [crates/buzz-relay/src/handlers/side_effects.rs:66-143]().

### 5. Postgres Persistence (`buzz-db`)

Once validated, events enter Postgres persistence:

- The core `events` table is partitioned by month via `created_at` timestamps to make scaling tractable [crates/buzz-db/src/schema.rs:50-50]().

- Replaceable events take an advisory lock to prevent race conditions during concurrent writes, ensuring linearizability [crates/buzz-db/src/store/channel_members.rs:35-48]().

- Event mentions (recipients in `p` tags) are extracted and inserted into the `event_mentions` table for notification and search purposes [crates/buzz-db/src/schema.rs:60-60]().

- Ephemeral events (kinds 20000–29999) bypass database writes and exist only in Redis fan-out, reflecting their transient nature [crates/buzz-core/src/kind.rs:88-88]().

**Diagram: Event Ingestion Data Flow**

```mermaid
graph TD
    subgraph "Transport Layer"
        WS["WebSocket (NIP-01)"]
        HTTP["HTTP Bridge (NIP-98)"]
    end

    subgraph "buzz-relay :: ingest_event"
        AUTH["IngestAuth Validation (NIP-42/98)"]
        SIG["verify_event (Signature Verification)"]
        GATE["Membership Gate (NIP-29/43)"]
        VALID["Kind-specific Validation & Side Effects"]
    end

    subgraph "buzz-db :: Persistence"
        LOCK["Advisory Lock (Replaceable Events)"]
        PG[("Postgres Events Table Partitioned by Month")]
        MENTIONS["insert_mentions (Event Mentions)"]
    end

    WS --> AUTH
    HTTP --> AUTH
    AUTH --> SIG
    SIG --> GATE
    GATE --> VALID
    VALID --> LOCK
    LOCK --> PG
    PG --> MENTIONS
    MENTIONS --> FANOUT["Redis Fan-out (PubSubManager)"]

    style WS fill:#fff
    style HTTP fill:#fff
```

Sources:
[crates/buzz-relay/src/handlers/ingest.rs:1-134](),
[crates/buzz-core/src/verification.rs:40-40](),
[crates/buzz-relay/src/api/bridge.rs:158-166](),
[crates/buzz-auth/src/nip98.rs:100-100](),
[crates/buzz-db/src/schema.rs:100-100](),
[crates/buzz-db/src/schema.rs:40-40](),
[crates/buzz-relay/src/handlers/event.rs:133-140](),
[crates/buzz-core/src/kind.rs:35-37](),
[crates/buzz-relay/src/handlers/side_effects.rs:26-143](),
[crates/buzz-db/src/schema.rs:50-50](),
[crates/buzz-db/src/store/channel_members.rs:35-48](),
[crates/buzz-db/src/schema.rs:60-60](),
[crates/buzz-core/src/kind.rs:88-88]()

---

## Event Fan-out and Subscription System

After being persisted, events are broadcast to connected clients via a Redis-based pub/sub mechanism and selective filtering based on active subscriptions.

### 1. Redis Pub/Sub Fan-out

The `PubSubManager` manages Redis channels that broadcast events to all relay instances, enabling horizontal scaling [crates/buzz-relay/src/state.rs:35](). Events are published to appropriate `EventTopic` variants such as by channel, community, or pubkey [crates/buzz-pubsub/src/lib.rs:10-10](). This cross-pod messaging guarantees all interested clients, regardless of which pod they connect to, receive events.

### 2. SubscriptionRegistry: Three-Tier Lookup Strategy

The `SubscriptionRegistry` maintains the live set of subscribed Nostr filters (`REQ` commands) and efficiently matches incoming events to those filters [crates/buzz-relay/src/state.rs:35]():

- **Tier 1: Global Filters** - Filters that match events by broad characteristics like event kind or author, without restriction by community.
  
- **Tier 2: Community Filters** - Narrower filters scoped by the `CommunityId`, reflecting tenant boundaries and coarse access control.
  
- **Tier 3: Scoped Filters** - The most specific filters, matching on elements like `channel_id`, `p` tags, or other indexed tags, for channel-scoped or direct message subscriptions.

The registry merges matches from all three tiers to compile the full set of recipient subscription IDs (`SubId`) and connection IDs (`ConnId`).

### 3. ConnectionManager & Backpressure Handling

Each open WebSocket connection is tracked as a `ConnEntry` with an outbound message queue sender and a `backpressure_count` [crates/buzz-relay/src/connection.rs:100-100](). If a connection is slow and its queue fills beyond a configured grace limit, the relay forcefully cancels the connection to preserve system memory and overall relay health.

### 4. Delivery-Time Access Filtering

Just before sending events to clients, the relay re-validates access on a per-connection basis using `filter_fanout_by_access` [crates/buzz-relay/src/handlers/event.rs:115-171]():

- Ensures a connection is bound to the same community as the event (tenant enforcement).
- Checks private channels to confirm the recipient is currently a member to prevent delivery to banned or removed users.
- Gates author-only events to delivery only to the event’s author’s connections.
- Applies shared-read gating for certain event kinds based on event tags.

This final access filter is critical to maintaining strong access guarantees during live fan-out.

**Diagram: Subscription Matching and Delivery**

```mermaid
graph TD
    EVENT["StoredEvent"] --> PUB["PubSubManager (Redis)"]
    PUB --> REG["SubscriptionRegistry"]

    subgraph "SubscriptionRegistry Lookup"
        T1["Tier 1: Global Filters (e.g., kind, author)"]
        T2["Tier 2: Community Filters (community-labeled)"]
        T3["Tier 3: Scoped Filters (channel_id, p-tags)"]
        REG -- "Matches filters" --> T1
        REG -- "Matches filters" --> T2
        REG -- "Matches filters" --> T3
    end

    T1 & T2 & T3 --> MATCH["Matched (ConnId, SubId)"]
    MATCH --> FILTER["filter_fanout_by_access\n(Community & Membership Checks)"]
    FILTER --> MGR["ConnectionManager\n(backpressure & send)"]
    MGR --> WS["WebSocket Frame (sent to client)"]

    style EVENT fill:#fff
    style PUB fill:#fff
    style REG fill:#fff
```

Sources:
[crates/buzz-relay/src/state.rs:35](),
[crates/buzz-pubsub/src/lib.rs:10-10](),
[crates/buzz-relay/src/connection.rs:100-100](),
[crates/buzz-relay/src/handlers/event.rs:115-171]()

---

This detailed flow ensures that every incoming event is properly authenticated, verified, access-controlled, reliably persisted, and efficiently disseminated to the correct set of subscribed clients in a scalable multi-tenant environment. The combined use of NIP-42 and NIP-98 authentication, Postgres advisory locking, Redis pub/sub, and the multi-layered subscription registry implements a robust and resilient event pipeline tailored for the Buzz relay's Nostr-first architecture.

---

# Page: Database Layer (buzz-db) & Schema

# Database Layer (buzz-db) & Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [crates/buzz-db/src/error.rs](crates/buzz-db/src/error.rs)
- [crates/buzz-db/src/runtime/admitted_tx.rs](crates/buzz-db/src/runtime/admitted_tx.rs)
- [crates/buzz-db/src/runtime/mod.rs](crates/buzz-db/src/runtime/mod.rs)
- [crates/buzz-db/src/runtime/observability.rs](crates/buzz-db/src/runtime/observability.rs)
- [crates/buzz-db/src/runtime/tests.rs](crates/buzz-db/src/runtime/tests.rs)
- [crates/buzz-db/src/runtime/tests/reader_pool_postgres_tests.rs](crates/buzz-db/src/runtime/tests/reader_pool_postgres_tests.rs)
- [crates/buzz-db/src/runtime/tests/thread_window_postgres_tests.rs](crates/buzz-db/src/runtime/tests/thread_window_postgres_tests.rs)
- [crates/buzz-db/src/store/admission_postgres_tests.rs](crates/buzz-db/src/store/admission_postgres_tests.rs)
- [crates/buzz-db/src/store/artifact.rs](crates/buzz-db/src/store/artifact.rs)
- [crates/buzz-db/src/store/community.rs](crates/buzz-db/src/store/community.rs)
- [crates/buzz-db/src/store/deletion.rs](crates/buzz-db/src/store/deletion.rs)
- [crates/buzz-db/src/store/event.rs](crates/buzz-db/src/store/event.rs)
- [crates/buzz-db/src/store/feed.rs](crates/buzz-db/src/store/feed.rs)
- [crates/buzz-db/src/store/partition.rs](crates/buzz-db/src/store/partition.rs)
- [crates/buzz-db/src/store/partition/maintenance.rs](crates/buzz-db/src/store/partition/maintenance.rs)
- [crates/buzz-db/src/store/partition/maintenance_tests.rs](crates/buzz-db/src/store/partition/maintenance_tests.rs)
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
- [crates/buzz-relay/src/api/artifact_postgres_tests.rs](crates/buzz-relay/src/api/artifact_postgres_tests.rs)
- [crates/buzz-relay/src/api/operator.rs](crates/buzz-relay/src/api/operator.rs)
- [crates/buzz-relay/src/handlers/artifact.rs](crates/buzz-relay/src/handlers/artifact.rs)
- [crates/buzz-relay/src/handlers/community_provisioning.rs](crates/buzz-relay/src/handlers/community_provisioning.rs)
- [crates/buzz-relay/src/handlers/report.rs](crates/buzz-relay/src/handlers/report.rs)
- [crates/buzz-test-client/tests/e2e_workflow_deletion.rs](crates/buzz-test-client/tests/e2e_workflow_deletion.rs)
- [desktop/src/features/workflows/ui/WorkflowDeleteDialog.tsx](desktop/src/features/workflows/ui/WorkflowDeleteDialog.tsx)
- [docs/operator-community-deletion.md](docs/operator-community-deletion.md)
- [docs/partition-catalog-monitoring.md](docs/partition-catalog-monitoring.md)

</details>



The `buzz-db` crate is the foundational PostgreSQL-backed persistence layer of the Buzz relay server, supporting multi-tenant isolation, scalable event storage, and advanced indexing for querying. It enforces the Buzz multi-tenancy model via a strict community ID tenant scoping, implements high-throughput event ingestion with partitioned tables and advisory locking, supports full-text search via `tsvector` columns, and encapsulates schema lifecycle management through embedded SQL migrations.

---

## Multi-Tenant Architecture & Tenant Scoping

At the core of the database's multi-tenant design is the `"communities"` table, which enumerates tenants in the system and assigns each a stable UUID `community_id`. Every tenant-scoped table includes `community_id NOT NULL` as part of its primary key or unique constraints, ensuring strict data partitioning and isolation per tenant [ARCHITECTURE.md:8-10]().

Tenant identification flows from the relay request's connection host. The `TenantContext` is initialized from this host header and carries the resolved `community_id` through the call stack during request handling, guiding all reads and writes [ARCHITECTURE.md:10-15]().

### Tenant Resolution Data Flow

```mermaid
graph TD
    subgraph "buzz-relay (Axum)"
        A["Client HTTP/WS Request"] --> B["Lookup Host from Request"]
        B --> C["TenantContext::from_host(host)"]
    end
    subgraph "buzz-db (Postgres)"
        C --> D["communities table"]
        D --> E["community_id (UUID)"]
    end
    subgraph "Tenant-Scoped Tables"
        E --> F["channels"]
        E --> G["events (partitioned)"]
        E --> H["relay_members (NIP-43)"]
        E --> I["workflows"]
    end
```

**Sources:** [ARCHITECTURE.md:8-15]()

---

## The Events Table: Partitioning and Replaceable Event Handling

### Partitioned Events Table

The `events` table is the central store for Nostr protocol events. It is partitioned by month using the `created_at` timestamp to improve write throughput, query performance, and management of large volumes of event data. This partitioning is implemented with native PostgreSQL partitioning — the root `events` table holds no rows itself, only references to monthly partitions.

### Inclusion & Exclusion Rules

- **Excluded Events:** Events of kind `22242` (AUTH events) and ephemeral events with kind values in the range `20000–29999` are never persisted in Postgres. The system processes them via Redis or in-memory only [crates/buzz-db/src/store/event.rs:3-5]().
- **Deduplication:** Event deduplication is handled at the application layer using `ON CONFLICT DO NOTHING` during insertion [crates/buzz-db/src/store/event.rs:5]().
- **Invariants:** No foreign keys point to partitioned event tables. Partition constraints enforce settlement across community partitions with scoping.

### Replaceable Events & Advisory Locking

Nostr features *replaceable events* (defined in [NIP-01](https://github.com/nostr-protocol/nips/blob/master/01.md)) and *parameterized replaceable events* ([NIP-33](https://github.com/nostr-protocol/nips/blob/master/33.md)). These mandate that only the latest event per `(pubkey, kind)` or `(pubkey, kind, d_tag)` tuple is retained.

To safely enforce replaceable event semantics under concurrent writes, the database layer uses PostgreSQL advisory locks keyed by the `(pubkey, kind, d_tag)` tuple. This serializes inserts and updates, avoiding race conditions that could otherwise allow a replaced event to persist erroneously.

```mermaid
stateDiagram-v2
    [*] --> AcquireLock : insert/replace event
    AcquireLock --> CheckExisting : pg_advisory_xact_lock(key)
    CheckExisting --> DeleteOld : if replaced event exists
    DeleteOld --> InsertNew : insert new event
    InsertNew --> ReleaseLock : transaction commit/rollback
    ReleaseLock --> [*]
```

The advisory lock key derivation and usage are implemented in `crates/buzz-db/src/store/replaceable.rs`. Any transaction inserting or replacing a NIP-01 or NIP-33 event takes the appropriate lock to ensure atomicity and correctness of event versioning [crates/buzz-db/src/store/replaceable.rs:72-97]().

**Sources:** [crates/buzz-db/src/store/event.rs:3-5](), [crates/buzz-db/src/store/replaceable.rs:72-97]()

---

## Full-Text Search via `tsvector`

The Buzz schema supports efficient full-text search over event content leveraging PostgreSQL's `tsvector` type and its GIN index.

- The schema defines a generated column `search_tsv` on relevant tables, typically the `events` partition, which extracts lexemes from event textual fields.
- A GIN index on this column allows performant search operations with rich linguistic normalization.
- This is exposed to the upper layers implementing NIP-50 search functionality [ARCHITECTURE.md:118-120]().

**Sources:** [ARCHITECTURE.md:118-120]()

---

## Event Mentions & Tag Indexing

To enable fast queries of mentions (e.g., for notification libraries), the system maintains an `event_mentions` table that indexes each event's `p` tags explicitly.

The ingestion process extracts all `p` tags from an event and does multi-row `INSERT ... ON CONFLICT DO NOTHING` to populate this table after inserting the authoritative event row. This operation occurs in its own admitted transaction to avoid bloat and contention on the primary event storage transaction.

```rust
pub async fn insert_mentions(
    pool: &PgPool,
    community_id: CommunityId,
    event: &nostr::Event,
    channel_id: Option<Uuid>,
) -> Result<()> {
    // Begin tenant-local write transaction and insert mention rows atomically.
    // ...
}
```
The `insert_mentions` function [crates/buzz-db/src/runtime/mod.rs:37-50]() acquires a transaction and then calls `insert_mentions_in_transaction` [crates/buzz-db/src/runtime/mod.rs:53-132]() to perform the actual insertion. This indexing supports efficient joins during event queries filtered by mentioned pubkeys.

**Sources:** [crates/buzz-db/src/runtime/mod.rs:37-132]()

---

## Database Handle and Read Replica Support

The `Db` struct abstracts the database connection pools and query logic. It manages a writer pool and optionally a read-replica pool to offload non-critical, potentially stale queries from the primary writer.

To guarantee strong read-after-write consistency for critical read paths, `buzz-db` employs a **replica fence** mechanism. This involves:

1. A background check that determines if the read replica is sufficiently caught up to the primary writer's latest committed events.
2. Routing queries to either the replica or the primary depending on the "fence" open/closed status.

This mechanism prevents clients from observing stale replica state that could violate strong consistency expectations.

---

## Migration System & SQL Schema Layout

Buzz uses embedded and additive SQL migration files maintained in the `migrations/` directory inside the `buzz-db` crate.

- SQL migrations are executed under a session-level exclusive advisory lock (`SCHEMA_DESTRUCTION_LOCK_KEY`) to serialize concurrent schema changes and destructive operations [crates/buzz-db/src/store/deletion.rs:43](). The `run_migrations` function [crates/buzz-db/src/runtime/tests.rs:73]() is responsible for applying these migrations.
- The migration system ensures consistent trigger and constraint application across all event partitions for replica fence and row-level invariants.
- The root SQL manifest declares the schema load order and includes subdirectories for types, functions, tables, partitions, triggers, seeds, and fences. All modifications respect multi-tenant scoping with explicit `community_id` constraints and no cross-tenant unique constraints.
  
```mermaid
classDiagram
    class Db {
        +pool: PgPool
        +max_connections: u32
        +replica_pool: Option~PgPool~
        +run_migrations(): Result<()>
        +insert_mentions(pool, community, event, channel): Result<()>
    }
    class Migrator {
        <<static>>
        +run(conn: PgConnection): Result<()>
        +run_to(version: i64, conn: PgConnection): Result<()>
    }
    Db -- Migrator : uses for migrations
```

**Sources:** [crates/buzz-db/src/store/deletion.rs:43](), [crates/buzz-db/src/runtime/tests.rs:73]()

---

## Schema Modules Summary

The `buzz-db` crate architecture splits responsibility for schema areas into dedicated modules, which encapsulate read/write logic for related tables/features:

| Module                   | Responsibility                                        |
|--------------------------|------------------------------------------------------|
| `channel`                | Channels and NIP-29 membership persistence           |
| `event`                  | Core event storage, ingestion, event queries          |
| `push`                   | NIP-PL push notification leases and outbox            |
| `workflow`               | NIP-WF workflow definitions and run history            |
| `relay_members`          | Relay member roles according to NIP-43                  |
| `moderation`             | User moderation, reports, bans, audit logs              |
| `replaceable`            | NIP-01/33 replaceable event logic with advisory locking |
| `usage`                  | Community-scoped usage metrics for Prometheus           |
| `deletion`               | Durable whole-community deletion lifecycle and PostgreSQL adapter [crates/buzz-db/src/store/deletion.rs:1-3]() |

Each module strictly enforces multi-tenant scoping by requiring `community_id` parameters on all lookups and mutations, reinforcing tenant data isolation.

**Sources:** [crates/buzz-db/src/store/deletion.rs:1-3]()

---

# Summary Diagram: From Natural Language to Code Entities

```mermaid
graph LR
    NL["Natural Language Space"]
    CE["Code Entity Space"]

    NL -->|Tenant Identifier| CE_Community["communities table"]
    NL -->|Events Storage| CE_Events["events partitioned table"]
    NL -->|Replaceable Locks| CE_ReplaceableLock["replaceable advisory locks (pg_advisory_xact_lock)"]
    NL -->|Mention Indexing| CE_EventMentions["event_mentions table"]
    NL -->|Full-text Search| CE_Search["search_tsv (tsvector) + GIN index"]
    NL -->|Schema Migration| CE_Migrator["crates/buzz-db/migrations/"]
    NL -->|Replica Reads| CE_ReplicaFence["replica_fence and read routing"]
    NL -->|Community Deletion| CE_Deletion["community_deletion_requests table"]
    
    CE_Community --> CE_Db["Db struct (PgPool + logic)"]
    CE_Events --> CE_Db
    CE_ReplaceableLock --> CE_Db
    CE_EventMentions --> CE_Db
    CE_Search --> CE_Db
    CE_Migrator --> CE_Db
    CE_ReplicaFence --> CE_Db
    CE_Deletion --> CE_Db
```

---

# Summary

- `buzz-db` implements Buzz's multi-tenant relational persistence model on Postgres.
- Tenant identity scopes all data; community IDs are first-class keys.
- The `events` table is partitioned by month to handle large volumes.
- Replaceable events use advisory locks to prevent duplicate or stale entries.
- Full-text search leverages Postgres `tsvector` indexes.
- Mentions are separately indexed for efficient notification queries.
- Migration safety is enforced with exclusive advisory locks.
- Optional read replicas serve lag-tolerant queries with a verified replica fence mechanism.
- The codebase logically splits schema concerns into concise modules encapsulating logic for channels, events, workflows, push notifications, relay members, moderation, and community deletion.

These design choices ensure high concurrency, strong tenant isolation, stable query semantics, and continuous schema evolution for the Buzz relay's persistent state.

---

**Sources:**  
[ARCHITECTURE.md:8-15](),  
[crates/buzz-db/src/store/event.rs:3-5](),  
[crates/buzz-db/src/store/replaceable.rs:72-97](),  
[crates/buzz-db/src/runtime/mod.rs:37-132](),  
[crates/buzz-db/src/store/deletion.rs:1-3,43](),  
[crates/buzz-db/src/runtime/tests.rs:73]()

---

# Page: Push Notifications (NIP-PL) & buzz-push-gateway

# Push Notifications (NIP-PL) & buzz-push-gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/buzz-db/src/runtime/push_enqueue.rs](crates/buzz-db/src/runtime/push_enqueue.rs)
- [crates/buzz-db/src/store/event_follow_up.rs](crates/buzz-db/src/store/event_follow_up.rs)
- [crates/buzz-db/src/store/event_follow_up_postgres_tests.rs](crates/buzz-db/src/store/event_follow_up_postgres_tests.rs)
- [crates/buzz-db/src/store/push.rs](crates/buzz-db/src/store/push.rs)
- [crates/buzz-db/src/store/push/delivery.rs](crates/buzz-db/src/store/push/delivery.rs)
- [crates/buzz-db/src/store/push/delivery_postgres_tests.rs](crates/buzz-db/src/store/push/delivery_postgres_tests.rs)
- [crates/buzz-push-gateway/src/config.rs](crates/buzz-push-gateway/src/config.rs)
- [crates/buzz-push-gateway/src/http.rs](crates/buzz-push-gateway/src/http.rs)
- [crates/buzz-push-gateway/src/http_delivery_tests.rs](crates/buzz-push-gateway/src/http_delivery_tests.rs)
- [crates/buzz-push-gateway/tests/startup_app_attest.rs](crates/buzz-push-gateway/tests/startup_app_attest.rs)
- [crates/buzz-relay/src/push_runtime.rs](crates/buzz-relay/src/push_runtime.rs)
- [crates/buzz-relay/src/push_runtime/delivery_postgres_tests.rs](crates/buzz-relay/src/push_runtime/delivery_postgres_tests.rs)
- [deploy/charts/buzz-push-gateway/CHANGELOG.md](deploy/charts/buzz-push-gateway/CHANGELOG.md)
- [deploy/charts/buzz-push-gateway/Chart.yaml](deploy/charts/buzz-push-gateway/Chart.yaml)
- [deploy/charts/buzz-push-gateway/README.md](deploy/charts/buzz-push-gateway/README.md)
- [deploy/charts/buzz-push-gateway/templates/deployment.yaml](deploy/charts/buzz-push-gateway/templates/deployment.yaml)
- [deploy/charts/buzz-push-gateway/templates/migration-job.yaml](deploy/charts/buzz-push-gateway/templates/migration-job.yaml)
- [deploy/charts/buzz-push-gateway/templates/service.yaml](deploy/charts/buzz-push-gateway/templates/service.yaml)
- [deploy/charts/buzz-push-gateway/tests/check-external-policy.rb](deploy/charts/buzz-push-gateway/tests/check-external-policy.rb)
- [deploy/charts/buzz-push-gateway/tests/grant-lifetime.sh](deploy/charts/buzz-push-gateway/tests/grant-lifetime.sh)
- [deploy/charts/buzz-push-gateway/tests/migration-annotations.sh](deploy/charts/buzz-push-gateway/tests/migration-annotations.sh)
- [deploy/charts/buzz-push-gateway/tests/render.sh](deploy/charts/buzz-push-gateway/tests/render.sh)
- [deploy/charts/buzz-push-gateway/tests/runtime-options.sh](deploy/charts/buzz-push-gateway/tests/runtime-options.sh)
- [deploy/charts/buzz-push-gateway/values-production.yaml](deploy/charts/buzz-push-gateway/values-production.yaml)
- [deploy/charts/buzz-push-gateway/values.schema.json](deploy/charts/buzz-push-gateway/values.schema.json)
- [deploy/charts/buzz-push-gateway/values.yaml](deploy/charts/buzz-push-gateway/values.yaml)
- [docs/push-gateway-deployment.md](docs/push-gateway-deployment.md)
- [migrations/0034_replica_heartbeat_vacuum_truncate.sql](migrations/0034_replica_heartbeat_vacuum_truncate.sql)
- [schema/triggers/events.sql](schema/triggers/events.sql)
- [scripts/reconcile-schema-after-pgschema.sql](scripts/reconcile-schema-after-pgschema.sql)
- [scripts/repair-events-pkey.sql](scripts/repair-events-pkey.sql)
- [scripts/run-desktop-release-smoke.sh](scripts/run-desktop-release-smoke.sh)
- [scripts/start-isolated-test-relay.sh](scripts/start-isolated-test-relay.sh)
- [scripts/start-relay-for-tests.sh](scripts/start-relay-for-tests.sh)

</details>



## Purpose and scope

This page describes the relay-side NIP-PL push pipeline and the separate `buzz-push-gateway` APNs last hop. It covers the matcher’s durable-job flow, lease and wake data structures, endpoint-grant boundaries, and deployment responsibilities. The provided source excerpts show the matcher’s entry and batch-context setup, but not the remainder of the matcher implementation or the delivery worker’s function body; those details are not inferred here. [crates/buzz-relay/src/push_runtime.rs:1-21]()

Sources: [crates/buzz-relay/src/push_runtime.rs:1-21]()

## Overview of the Push Notification Pipeline

The relay-side push store is community-scoped: its module documentation says operations require a server-resolved `CommunityId`, and client-provided origins do not select rows. [crates/buzz-db/src/store/push.rs:1-4]() An accepted push lease can carry a validated subscription array, a maximum delivery class, endpoint hash, and opaque endpoint grant. [crates/buzz-db/src/store/push.rs:71-82]()

The available code identifies the main stages as:

1. A signed kind-`30350` event supplies lease-version fields including source event ID, creation time, installation generation, and expiration. [crates/buzz-db/src/store/push.rs:58-69]()
2. The relay matcher claims bounded batches, loads active leases and authorization context, and evaluates matches. [crates/buzz-relay/src/push_runtime.rs:41-46]()[crates/buzz-relay/src/push_runtime.rs:78-83]()[crates/buzz-relay/src/push_runtime.rs:126-167]()
3. The database represents a durable wake as a `ClaimedWake`, including a stable job UUID, claim-fencing token, event and channel identifiers, lease generation, endpoint grant, class, and deadline. [crates/buzz-db/src/store/push.rs:119-148]()
4. The standalone gateway is the APNs last hop; it is deployed separately from the relay, which is not to receive APNs credentials. [docs/push-gateway-deployment.md:1-9]()

**Diagram: Pipeline names mapped to code entities**

```mermaid
flowchart LR
    LeaseEvent["kind 30350 lease event"] --> LeaseVersion["LeaseVersion"]
    LeaseVersion --> ActiveLease["ActiveLease"]
    AcceptedEvent["accepted event"] --> MatchLoop["matcher_loop"]
    MatchLoop --> ClaimBatch["claim_due_push_match_batch"]
    ClaimBatch --> MatchContext["MatchContext"]
    MatchContext --> MatchLeases["MatchLease"]
    MatchContext --> MembershipPairs["membership_pairs"]
    MatchContext --> NamedChannels["NamedOnlyChannels"]
    MatchContext --> WakeOutbox["durable wake outbox"]
    WakeOutbox --> ClaimedWake["ClaimedWake"]
    ClaimedWake --> DeliveryRequest["DeliveryRequest"]
    DeliveryRequest --> Gateway["buzz-push-gateway"]
    Gateway --> APNs["APNs"]
```

Sources: [crates/buzz-db/src/store/push.rs:58-82]()[crates/buzz-db/src/store/push.rs:119-172]()[crates/buzz-relay/src/push_runtime.rs:78-83]()[crates/buzz-relay/src/push_runtime.rs:126-167]()[crates/buzz-relay/src/push_runtime.rs:57-76]()[docs/push-gateway-deployment.md:1-9]()

## Push Leases (Kind 30350)

`LeaseVersion` captures the signed lease event’s ID and timestamp, a strictly increasing installation generation, and public NIP-40 expiration. [crates/buzz-db/src/store/push.rs:58-69]() The database API defines `AcceptLeaseOutcome` outcomes for acceptance, stale addressable-event ordering, and a generation that does not exceed the durable watermark. [crates/buzz-db/src/store/push.rs:174-182]()

The effective active lease stores an endpoint SHA-256 hash, an opaque gateway-issued endpoint grant, the maximum permitted delivery class, and validated subscriptions. [crates/buzz-db/src/store/push.rs:71-82]() The matcher’s `MatchLease` representation includes the lease author, installation ID, generation, validated subscription array, and expiry. [crates/buzz-db/src/store/push.rs:159-172]()

| Lease or wake field | Role |
|---|---|
| `source_event_id`, `source_created_at` | Identify and order the signed lease version. [crates/buzz-db/src/store/push.rs:58-69]() |
| `generation` | Monotonic installation version used for lease replacement and captured by matches. [crates/buzz-db/src/store/push.rs:65-69]()[crates/buzz-db/src/store/push.rs:159-172]() |
| `subscriptions` | Validated subscription data used by the matcher. [crates/buzz-db/src/store/push.rs:78-82]()[crates/buzz-db/src/store/push.rs:159-172]() |
| `endpoint_hash`, `endpoint_grant` | Endpoint identity hash and opaque capability associated with an active APNs lease. [crates/buzz-db/src/store/push.rs:71-82]() |
| `expires_at` | Lease expiration, or the delivery deadline when carried by a wake. [crates/buzz-db/src/store/push.rs:65-69]()[crates/buzz-db/src/store/push.rs:139-147]() |

Sources: [crates/buzz-db/src/store/push.rs:58-82]()[crates/buzz-db/src/store/push.rs:159-182]()

## Background Tasks in `buzz-relay`

### `run_matcher`

`run_matcher` passes `state.config.push_enabled` and the relay’s `push_cancel` token to `run_push_task`, which returns immediately when disabled and otherwise selects between cancellation and the supplied work future. [crates/buzz-relay/src/push_runtime.rs:26-39]()[crates/buzz-relay/src/push_runtime.rs:78-90]()

`matcher_loop` claims due jobs using `claim_due_push_match_batch` with `MATCH_BATCH_LIMIT` of 64 and a claim expiry of 30 seconds. [crates/buzz-relay/src/push_runtime.rs:41-46]()[crates/buzz-relay/src/push_runtime.rs:92-108]() It processes a returned batch, backs off when idle from 250 ms up to 2 seconds, and waits two seconds after claim errors. [crates/buzz-relay/src/push_runtime.rs:92-122]() A periodic exhausted-job reap runs every 30 seconds, separately from the claim path. [crates/buzz-relay/src/push_runtime.rs:52-55]()[crates/buzz-relay/src/push_runtime.rs:92-103]()

For a batch, `load_match_context` loads active leases for its community, deduplicates the event channel IDs and lease-author keys, fetches membership pairs for those sets, and obtains typed named-only channels. [crates/buzz-relay/src/push_runtime.rs:126-167]() If loading the shared context fails, `process_match_batch` records a context-error metric and attempts to return the batch’s event IDs for retry after two seconds. [crates/buzz-relay/src/push_runtime.rs:169-194]()

**Diagram: Matcher code path**

```mermaid
flowchart TD
    RunMatcher["run_matcher"] --> RunTask["run_push_task"]
    RunTask --> MatcherLoop["matcher_loop"]
    MatcherLoop --> Reap["reap_exhausted_push_matches"]
    MatcherLoop --> Claim["claim_due_push_match_batch"]
    Claim -->|"batch"| Process["process_match_batch"]
    Claim -->|"idle"| Backoff["idle_delay: 250ms to 2s"]
    Claim -->|"error"| ErrorWait["2s error wait"]
    Process --> LoadContext["load_match_context"]
    LoadContext --> ActiveLeases["active_push_match_leases"]
    LoadContext --> Memberships["membership_pairs"]
    LoadContext --> NamedOnly["named_only_channels_among"]
    LoadContext --> Evaluate["batch matching"]
```

Sources: [crates/buzz-relay/src/push_runtime.rs:26-55]()[crates/buzz-relay/src/push_runtime.rs:78-124]()[crates/buzz-relay/src/push_runtime.rs:126-194]()

### Delivery request and job ownership

`DeliveryRequest` contains protocol version `v`, the endpoint grant, a request UUID, and an expiration timestamp. [crates/buzz-relay/src/push_runtime.rs:57-63]() The response enum recognizes `accepted`, `invalid_endpoint` (with generation and optional invalidation time), and `retry` (with an optional delay). [crates/buzz-relay/src/push_runtime.rs:65-76]()

A claimed wake’s UUID is documented as the stable gateway/APNs request ID, and its `claim_id` is a fencing token required by completion operations. [crates/buzz-db/src/store/push.rs:119-128]() The wake also carries the captured lease generation and endpoint grant. [crates/buzz-db/src/store/push.rs:129-148]() The provided excerpts do not include the delivery worker’s implementation, so they do not establish its exact HTTP route, retry schedule, or completion call sequence.

The runtime explicitly warns that dropping a SQL transaction rolls it back, committed claims remain leased until expiry, and cancellation cannot recall HTTP requests already accepted by the gateway. It therefore says not to acknowledge, delete, or retry a job merely on cancellation. [crates/buzz-relay/src/push_runtime.rs:23-25]()

Sources: [crates/buzz-relay/src/push_runtime.rs:23-25]()[crates/buzz-relay/src/push_runtime.rs:57-76]()[crates/buzz-db/src/store/push.rs:119-157]()

## `buzz-push-gateway`

`buzz-push-gateway` is a standalone APNs last-hop service. Deployment guidance says to build it with `Dockerfile.push-gateway`, keep it out of the relay image, and not give relays APNs credentials. [docs/push-gateway-deployment.md:1-4]() Its public listener defaults to `0.0.0.0:8080`; its private health listener defaults to `0.0.0.0:8081`, with `/_liveness` and `/_readiness` probes. [docs/push-gateway-deployment.md:5-9]()

The gateway’s identity and APNs configuration are server-owned: one gateway serves one configured Apple application, and clients or relay grants cannot select the App Attest app ID, APNs topic, certificate, or environment. [docs/push-gateway-deployment.md:26-30]() The configured App Attest root is mounted read-only; APNs credentials and both AEAD keyrings are to be mounted from a secret manager. [docs/push-gateway-deployment.md:61-65]()

The Helm chart identifies itself as `buzz-push-gateway` and describes the application as a public capability-gated APNs last-hop gateway. [deploy/charts/buzz-push-gateway/Chart.yaml:1-8]() Its deployment template configures separate public and health ports, injects App Attest and APNs configuration, reads `DATABASE_URL`, `BUZZ_PUSH_GRANT_KEYS`, and `BUZZ_PUSH_TOKEN_KEYS` from a Kubernetes Secret, and mounts the App Attest root and APNs identity read-only. [deploy/charts/buzz-push-gateway/templates/deployment.yaml:38-71]()

**Diagram: Gateway deployment and code configuration**

```mermaid
flowchart LR
    Relay["buzz-relay delivery request"] --> PublicListener["BUZZ_PUSH_BIND_ADDR :8080"]
    PublicListener --> Gateway["buzz-push-gateway"]
    Gateway --> Authority["DATABASE_URL PostgreSQL authority"]
    Gateway --> GrantKeys["BUZZ_PUSH_GRANT_KEYS"]
    Gateway --> TokenKeys["BUZZ_PUSH_TOKEN_KEYS"]
    Gateway --> AttestRoot["BUZZ_PUSH_APP_ATTEST_ROOT_CERT_PATH"]
    Gateway --> AppIdentity["BUZZ_PUSH_APP_ATTEST_APP_ID"]
    Gateway --> APNsConfig["BUZZ_PUSH_APNS_TOPIC and BUZZ_PUSH_APNS_ENVIRONMENT"]
    Gateway --> APNs["APNs"]
    HealthListener["BUZZ_PUSH_HEALTH_ADDR :8081"] --> Liveness["/_liveness"]
    HealthListener --> Readiness["/_readiness"]
```

Sources: [docs/push-gateway-deployment.md:1-30]()[deploy/charts/buzz-push-gateway/templates/deployment.yaml:38-71]()

### Deployment chart

The chart’s default values specify two replicas, a `buzz-push-gateway` image repository, a Secret for runtime configuration, and separate migration credentials. [deploy/charts/buzz-push-gateway/values.yaml:1-19]() The runtime database credentials are intended to have DML privileges, while the migration job uses DDL-capable credentials. [deploy/charts/buzz-push-gateway/values.yaml:9-19]()[docs/push-gateway-deployment.md:11-24]()

The chart defaults to a 30-day maximum grant lifetime and an App Attest application ID and APNs topic that production deployments must override with their real application identity. [deploy/charts/buzz-push-gateway/values.yaml:23-36]() It also defaults to a two-replica deployment, a disruption budget with one available pod, and an enabled NetworkPolicy; APNs and PostgreSQL egress CIDRs are configurable. [deploy/charts/buzz-push-gateway/values.yaml:1-1]()[deploy/charts/buzz-push-gateway/values.yaml:52-69]()

The chart’s current version is `0.4.0`. [deploy/charts/buzz-push-gateway/Chart.yaml:1-8]() The chart changelog says this release uses `application` settings and unprefixed application/APNs environment variables and requires the matching `buzz-push-v1` gateway image and a fresh authority store. [deploy/charts/buzz-push-gateway/CHANGELOG.md:1-6]()

Sources: [deploy/charts/buzz-push-gateway/Chart.yaml:1-8]()[deploy/charts/buzz-push-gateway/values.yaml:1-36]()[deploy/charts/buzz-push-gateway/values.yaml:52-69]()[deploy/charts/buzz-push-gateway/CHANGELOG.md:1-6]()

## Endpoint Grant Security Model

The code distinguishes endpoint grants from token-custody keys. The relay-side `ActiveLease` and `ClaimedWake` carry an opaque endpoint grant, while the gateway configuration requires separate `BUZZ_PUSH_GRANT_KEYS` and `BUZZ_PUSH_TOKEN_KEYS` keyrings. [crates/buzz-db/src/store/push.rs:71-82]()[crates/buzz-db/src/store/push.rs:129-143]()[docs/push-gateway-deployment.md:11-24]() Deployment guidance explicitly says not to reuse the grant and token keys. [docs/push-gateway-deployment.md:61-65]()

| Boundary | Code/config entity | Security purpose |
|---|---|---|
| Tenant selection | `CommunityId` | Push-store operations require a server-resolved community; client-provided origins do not choose rows. [crates/buzz-db/src/store/push.rs:1-4]() |
| Lease replacement | `LeaseVersion`, `AcceptLeaseOutcome` | Lease updates include event-ordering and generation checks, with stale outcomes represented explicitly. [crates/buzz-db/src/store/push.rs:58-69]()[crates/buzz-db/src/store/push.rs:174-182]() |
| Relay-to-gateway capability | `endpoint_grant`, `BUZZ_PUSH_GRANT_KEYS` | The relay carries an opaque endpoint capability; the gateway is configured with a grant AEAD keyring. [crates/buzz-db/src/store/push.rs:71-82]()[docs/push-gateway-deployment.md:11-24]() |
| Token custody | `BUZZ_PUSH_TOKEN_KEYS` | The gateway uses a separate token-custody AEAD keyring; the deployment guidance prohibits reusing grant keys. [docs/push-gateway-deployment.md:11-24]()[docs/push-gateway-deployment.md:61-65]() |
| Application identity | `BUZZ_PUSH_APP_ATTEST_APP_ID`, `BUZZ_PUSH_APNS_TOPIC` | The gateway deployment configures the application identity and APNs topic; clients and grants cannot override them. [docs/push-gateway-deployment.md:19-30]() |
| Database access | `DATABASE_URL` | Runtime credentials require DML on gateway tables; migration credentials are separate and DDL-capable. [docs/push-gateway-deployment.md:11-24]()[deploy/charts/buzz-push-gateway/values.yaml:9-19]() |

The gateway stores APNs tokens encrypted in PostgreSQL. Database backups therefore contain ciphertext and authority metadata and must be protected accordingly. [docs/push-gateway-deployment.md:61-65]() Key rotation retains decrypt-only predecessors until capabilities or tokens encrypted under them have expired or been re-encrypted; grant and token key IDs and bytes must remain distinct. [docs/push-gateway-deployment.md:61-65]()

**Diagram: Grant and identity boundaries mapped to code/config**

```mermaid
flowchart LR
    LeaseVersion["LeaseVersion"] --> ActiveLease["ActiveLease"]
    ActiveLease --> EndpointGrant["endpoint_grant"]
    EndpointGrant --> ClaimedWake["ClaimedWake.endpoint_grant"]
    ClaimedWake --> DeliveryRequest["DeliveryRequest.endpoint_grant"]
    DeliveryRequest --> Gateway["buzz-push-gateway"]
    Gateway --> GrantKeyring["BUZZ_PUSH_GRANT_KEYS"]
    Gateway --> TokenKeyring["BUZZ_PUSH_TOKEN_KEYS"]
    Gateway --> AppAttest["BUZZ_PUSH_APP_ATTEST_APP_ID"]
    Gateway --> Topic["BUZZ_PUSH_APNS_TOPIC"]
    Gateway --> APNs["BUZZ_PUSH_APNS_ENVIRONMENT"]
```

Sources: [crates/buzz-db/src/store/push.rs:58-82]()[crates/buzz-db/src/store/push.rs:119-148]()[crates/buzz-relay/src/push_runtime.rs:57-63]()[docs/push-gateway-deployment.md:11-30]()

## Summary

The visible implementation establishes a community-scoped lease and wake model, with generation-aware lease versions and opaque endpoint grants. [crates/buzz-db/src/store/push.rs:1-4]()[crates/buzz-db/src/store/push.rs:58-82]() The relay matcher claims bounded work batches and loads leases, memberships, and named-only channel context before matching. [crates/buzz-relay/src/push_runtime.rs:41-46]()[crates/buzz-relay/src/push_runtime.rs:78-83]()[crates/buzz-relay/src/push_runtime.rs:126-167]() A standalone gateway is responsible for the APNs last hop and owns the configured application identity and APNs credentials. [docs/push-gateway-deployment.md:1-9]()[docs/push-gateway-deployment.md:26-30]()

Sources: [crates/buzz-db/src/store/push.rs:1-4]()[crates/buzz-db/src/store/push.rs:58-82]()[crates/buzz-relay/src/push_runtime.rs:41-46]()[crates/buzz-relay/src/push_runtime.rs:78-83]()[crates/buzz-relay/src/push_runtime.rs:126-167]()[docs/push-gateway-deployment.md:1-9]()[docs/push-gateway-deployment.md:26-30]()

---

# Page: Relay Mesh, Workflows & Supporting Crates

# Relay Mesh, Workflows & Supporting Crates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-web/src/App.tsx](admin-web/src/App.tsx)
- [admin-web/src/api.ts](admin-web/src/api.ts)
- [admin-web/src/styles.css](admin-web/src/styles.css)
- [admin-web/src/types.ts](admin-web/src/types.ts)
- [admin-web/tests/routes.spec.ts](admin-web/tests/routes.spec.ts)
- [crates/buzz-cli/src/commands/workflows.rs](crates/buzz-cli/src/commands/workflows.rs)
- [crates/buzz-core/src/lib.rs](crates/buzz-core/src/lib.rs)
- [crates/buzz-core/src/nip10.rs](crates/buzz-core/src/nip10.rs)
- [crates/buzz-core/src/tenant.rs](crates/buzz-core/src/tenant.rs)
- [crates/buzz-db/src/store/admin_moderation.rs](crates/buzz-db/src/store/admin_moderation.rs)
- [crates/buzz-db/src/store/relay_admin_actions.rs](crates/buzz-db/src/store/relay_admin_actions.rs)
- [crates/buzz-relay-mesh/Cargo.toml](crates/buzz-relay-mesh/Cargo.toml)
- [crates/buzz-relay-mesh/src/lib.rs](crates/buzz-relay-mesh/src/lib.rs)
- [crates/buzz-relay-mesh/src/membership.rs](crates/buzz-relay-mesh/src/membership.rs)
- [crates/buzz-relay-mesh/src/runtime.rs](crates/buzz-relay-mesh/src/runtime.rs)
- [crates/buzz-relay-mesh/src/telemetry.rs](crates/buzz-relay-mesh/src/telemetry.rs)
- [crates/buzz-relay/src/api/admin/auth.rs](crates/buzz-relay/src/api/admin/auth.rs)
- [crates/buzz-relay/src/api/admin/direct.rs](crates/buzz-relay/src/api/admin/direct.rs)
- [crates/buzz-relay/src/api/admin/error.rs](crates/buzz-relay/src/api/admin/error.rs)
- [crates/buzz-relay/src/api/admin/mod.rs](crates/buzz-relay/src/api/admin/mod.rs)
- [crates/buzz-relay/src/api/admin/reads.rs](crates/buzz-relay/src/api/admin/reads.rs)
- [crates/buzz-relay/src/api/admin/reads_tests.rs](crates/buzz-relay/src/api/admin/reads_tests.rs)
- [crates/buzz-relay/src/api/bridge/thread_window/postgres_tests.rs](crates/buzz-relay/src/api/bridge/thread_window/postgres_tests.rs)
- [crates/buzz-relay/src/handlers/admin_action_worker.rs](crates/buzz-relay/src/handlers/admin_action_worker.rs)
- [crates/buzz-relay/src/handlers/admin_outbox_worker.rs](crates/buzz-relay/src/handlers/admin_outbox_worker.rs)
- [crates/buzz-relay/src/handlers/edit_metadata_postgres_tests.rs](crates/buzz-relay/src/handlers/edit_metadata_postgres_tests.rs)
- [crates/buzz-relay/src/handlers/report_resolution.rs](crates/buzz-relay/src/handlers/report_resolution.rs)
- [crates/buzz-relay/src/mesh_boot.rs](crates/buzz-relay/src/mesh_boot.rs)
- [crates/buzz-relay/src/metrics.rs](crates/buzz-relay/src/metrics.rs)
- [crates/buzz-relay/src/startup_steps.rs](crates/buzz-relay/src/startup_steps.rs)
- [crates/buzz-relay/src/telemetry.rs](crates/buzz-relay/src/telemetry.rs)
- [crates/buzz-relay/src/test_support.rs](crates/buzz-relay/src/test_support.rs)
- [crates/buzz-relay/tests/boot_lifecycle.rs](crates/buzz-relay/tests/boot_lifecycle.rs)
- [crates/buzz-workflow/src/schema.rs](crates/buzz-workflow/src/schema.rs)
- [deploy/compose/.env.example](deploy/compose/.env.example)
- [desktop/src-tauri/src/commands/workflows.rs](desktop/src-tauri/src/commands/workflows.rs)
- [desktop/src-tauri/src/commands/workflows_tests.rs](desktop/src-tauri/src/commands/workflows_tests.rs)
- [desktop/src-tauri/src/events/workflows.rs](desktop/src-tauri/src/events/workflows.rs)
- [desktop/src/features/agents/ui/AgentsScreen.tsx](desktop/src/features/agents/ui/AgentsScreen.tsx)
- [desktop/src/features/projects/ui/ProjectsScreen.tsx](desktop/src/features/projects/ui/ProjectsScreen.tsx)
- [desktop/src/features/workflows/hooks.ts](desktop/src/features/workflows/hooks.ts)
- [desktop/src/features/workflows/ui/WorkflowActionsMenu.tsx](desktop/src/features/workflows/ui/WorkflowActionsMenu.tsx)
- [desktop/src/features/workflows/ui/WorkflowCard.tsx](desktop/src/features/workflows/ui/WorkflowCard.tsx)
- [desktop/src/features/workflows/ui/WorkflowDetailPanel.tsx](desktop/src/features/workflows/ui/WorkflowDetailPanel.tsx)
- [desktop/src/features/workflows/ui/WorkflowDialog.tsx](desktop/src/features/workflows/ui/WorkflowDialog.tsx)
- [desktop/src/features/workflows/ui/WorkflowFormBuilder.tsx](desktop/src/features/workflows/ui/WorkflowFormBuilder.tsx)
- [desktop/src/features/workflows/ui/WorkflowRunTrace.tsx](desktop/src/features/workflows/ui/WorkflowRunTrace.tsx)
- [desktop/src/features/workflows/ui/WorkflowStepCard.tsx](desktop/src/features/workflows/ui/WorkflowStepCard.tsx)
- [desktop/src/features/workflows/ui/WorkflowsView.tsx](desktop/src/features/workflows/ui/WorkflowsView.tsx)
- [desktop/src/features/workflows/ui/workflowDefinition.test.mjs](desktop/src/features/workflows/ui/workflowDefinition.test.mjs)
- [desktop/src/features/workflows/ui/workflowDefinition.ts](desktop/src/features/workflows/ui/workflowDefinition.ts)
- [desktop/src/features/workflows/ui/workflowFormTypes.test.mjs](desktop/src/features/workflows/ui/workflowFormTypes.test.mjs)
- [desktop/src/features/workflows/ui/workflowFormTypes.ts](desktop/src/features/workflows/ui/workflowFormTypes.ts)
- [desktop/src/shared/api/tauriWorkflows.ts](desktop/src/shared/api/tauriWorkflows.ts)
- [desktop/src/shared/api/workflowTypes.ts](desktop/src/shared/api/workflowTypes.ts)
- [desktop/tests/e2e/workflows.spec.ts](desktop/tests/e2e/workflows.spec.ts)
- [docs/admin/README.md](docs/admin/README.md)

</details>



This page details several key components of the Buzz ecosystem that extend beyond the core relay functionality. It covers the inter-relay QUIC mesh (`buzz-relay-mesh`), the YAML-as-code workflow engine (`buzz-workflow`), the audit hash-chain (`buzz-audit`), media storage (`buzz-media`/Blossom), the operator CLI (`buzz-admin`), and the admin-web moderation UI.

---

## Relay Mesh (`buzz-relay-mesh`)

The `buzz-relay-mesh` crate provides an inter-relay communication layer enabling relays to form a secure, low-latency QUIC mesh network. This facilitates distributed features such as cross-relay signaling, state sharing, and real-time audio in huddles.

### Implementation & Integration

- The mesh leverages the [`iroh`](https://github.com/iroh-rs/iroh) crate for QUIC transport with TLS support, using the "ring" cryptography backend for integration consistency [crates/buzz-relay-mesh/Cargo.toml:19-20]().
- `buzz-relay-mesh` is consumed by `buzz-relay` to enable relay discovery and communication for mesh-aware features [crates/buzz-relay/Cargo.toml:29-30]().
- The mesh is booted during relay startup via `boot_mesh` [crates/buzz-relay/src/mesh_boot.rs:21-22](), which binds the iroh endpoint, publishes a `ReadyRecord` to Redis, starts the `MeshRuntime` loops (accept, reconcile/dial, gossip), and spawns a drain watcher [crates/buzz-relay/src/mesh_boot.rs:1-17]().
- Consumers interact with the mesh through `MeshHandle` [crates/buzz-relay/src/mesh_boot.rs:136-152](), which provides access to the session directory, transport, membership information, and a dispatcher for inbound traffic [crates/buzz-relay/src/mesh_boot.rs:136-152]().

### Mesh Startup Steps

The relay's startup process includes specific steps for initializing the mesh when enabled:
- `MeshBoot`: Overall mesh initialization [crates/buzz-relay/src/startup_steps.rs:69]().
- `MeshBind`: Binds the mesh UDP endpoint [crates/buzz-relay/src/startup_steps.rs:70]().
- `MeshPublish`: Publishes the runtime's ready record to Redis [crates/buzz-relay/src/startup_steps.rs:71]().
- `MeshInitialReconcile`: Performs the first registry scan and peer-dial pass [crates/buzz-relay/src/startup_steps.rs:72]().

```mermaid
graph TD
    A[Relay Startup] --> B{BUZZ_MESH=on?}
    B -- Yes --> C[crates/buzz-relay/src/mesh_boot.rs::boot_mesh]
    C --> D[crates/buzz-relay/src/startup_steps.rs::MeshBind]
    C --> E[crates/buzz-relay/src/startup_steps.rs::MeshPublish]
    C --> F[crates/buzz-relay/src/startup_steps.rs::MeshInitialReconcile]
    C --> G[Start MeshRuntime (accept, reconcile/dial, gossip)]
    C --> H[Spawn Drain Watcher]
    G --> I[MeshHandle for consumers]
    I --> J[SessionDirectory]
    I --> K[RelayPeerTransport]
    I --> L[RelayMeshMembership]
    I --> M[MeshInboundDispatcher]
    B -- No --> N[Mesh is off, no-op]
```
Sources:
* [crates/buzz-relay-mesh/Cargo.toml:19-20]()
* [crates/buzz-relay/Cargo.toml:29-30]()
* [crates/buzz-relay/src/mesh_boot.rs:1-17]()
* [crates/buzz-relay/src/mesh_boot.rs:21-22]()
* [crates/buzz-relay/src/mesh_boot.rs:136-152]()
* [crates/buzz-relay/src/startup_steps.rs:69]()
* [crates/buzz-relay/src/startup_steps.rs:70]()
* [crates/buzz-relay/src/startup_steps.rs:71]()
* [crates/buzz-relay/src/startup_steps.rs:72]()

---

## Workflows (`buzz-workflow`)

The `buzz-workflow` crate implements a YAML-as-code workflow engine, allowing automated processes defined in structured YAML to respond to Nostr events or external webhook triggers. This enables powerful, flexible automation within Buzz.

### Core Components

- **Workflow Definition:** Workflows are stored as `kind:30620` Nostr events, with the YAML definition in the event content [desktop/src-tauri/src/commands/workflows.rs:18-23]().
- **WorkflowEngine:** Central executor handling workflows, instantiated in `buzz-relay` state and integrated into event pipelines for trigger evaluation [crates/buzz-workflow/src/schema.rs:1-10]().
- **Workflow Runs:** Persistent records of workflow executions stored within the `buzz-db` crate tables [crates/buzz-db/src/store/workflow_runs.rs:1-10]().
- **Webhooks:** Externally facing endpoints (`/hooks/{id}`) allow secret-authenticated runs bypassing NIP-98 auth [crates/buzz-relay/src/api/hooks.rs:20-60]().

### Desktop App Integration

The desktop client interacts with workflows through Tauri commands, exposing:

- `get_channel_workflows()`: Fetches workflows associated with a channel by querying `kind:30620` events with `#h` tags matching the channel ID [desktop/src-tauri/src/commands/workflows.rs:91-105]().
- `get_channels_workflows()`: Fetches workflows across multiple channels, batching requests to the relay [desktop/src-tauri/src/commands/workflows.rs:125-140]().
- `get_workflow(id)`: Retrieves definitions and metadata of a specific workflow using its `#d` tag [desktop/src-tauri/src/commands/workflows.rs:177-196]().
- `create_workflow()`: Creates a new workflow, handling channel selection, naming, and YAML definition [desktop/tests/e2e/workflows.spec.ts:48-137]().
- `WorkflowWire`: A struct representing the workflow definition as the desktop frontend expects it, derived from the `kind:30620` event [desktop/src-tauri/src/commands/workflows.rs:29-41]().

### Workflow Execution Flow

```mermaid
graph TD
    A[Nostr Event or Webhook Trigger] --> B{buzz-relay::api::hooks::workflow_webhook}
    B --> C[buzz-relay::handlers::workflow_trigger::handle_workflow_trigger]
    C --> D[buzz-db::store::workflow_runs::insert_run]
    D --> E[buzz-workflow::WorkflowEngine::execute]
    E --> F{Evaluate conditions from YAML definition}
    F -- Conditions met --> G[Execute Workflow Steps (e.g., HTTP request, Emit Nostr Event)]
    F -- Conditions not met --> H[Terminate Workflow Run]
    G --> I[Update run status in buzz-db]
    I --> J[Desktop WorkflowsView queries run history]
```
Sources:
* [crates/buzz-workflow/src/schema.rs:1-10]()
* [crates/buzz-db/src/store/workflow_runs.rs:1-10]()
* [crates/buzz-relay/src/api/hooks.rs:20-60]()
* [desktop/src-tauri/src/commands/workflows.rs:18-23]()
* [desktop/src-tauri/src/commands/workflows.rs:29-41]()
* [desktop/src-tauri/src/commands/workflows.rs:91-105]()
* [desktop/src-tauri/src/commands/workflows.rs:125-140]()
* [desktop/src-tauri/src/commands/workflows.rs:177-196]()
* [desktop/tests/e2e/workflows.spec.ts:48-137]()

---

## Federated Identity & Audit (`buzz-auth`, `buzz-audit`)

Buzz employs **NIP-FI** (Nostr Identity Proof) as a federated identity system to authorize keys and enforce access control with cryptographically attested identity assertions.

### NIP-FI Verification (buzz-auth)

- Assertions are JWT tokens signed by trusted issuers (identity providers).
- The relay performs full offline verification of JWT signatures and claims using per-issuer JWKS snapshots cached and managed internally.
- The `FederatedAssertionVerifier` enforces validity intervals (`nbf`, `iat`, `exp`) and issuer policies [crates/buzz-auth/src/nip_fi/verifier.rs:1-179]().

### Audit Hash-chain (buzz-audit)

- Administrative operations, especially on deployment-admin routes, are recorded in an immutable cryptographic audit log managed by the `buzz-audit` crate [crates/buzz-relay/Cargo.toml:27]().
- This audit trail supports forensic verification and replay protection of admin commands.
- The relay enforces replay resistance for NIP-98 authentication events via `nip98_replay` guards, which cache event IDs with TTL to reject duplicates [crates/buzz-relay/src/api/admin/auth.rs:200-209]().

Sources:
* [crates/buzz-auth/src/nip_fi/verifier.rs:1-179]()
* [crates/buzz-relay/Cargo.toml:27]()
* [crates/buzz-relay/src/api/admin/auth.rs:200-209]()

---

## Media Storage (`buzz-media` / Blossom)

The `buzz-media` crate implements the Blossom media storage protocol on top of S3-compatible blob stores.

### Features

- Uses `rust-s3` for fully async S3 communication and supports AWS, MinIO, and compatible backends [crates/buzz-relay/Cargo.toml:68]().
- Validates media content based on MIME types, often detecting container formats (e.g., MP4 / ISO-BMFF) to handle streaming efficiently.
- Integrates with relay API routes to expose upload (`PUT /media/upload`) and download (`GET /media/{sha256_ext}`) endpoints [crates/buzz-relay/src/api/media.rs:4-129]().

### Upload Flow

- The `AuthenticatedUpload` extractor ensures NIP-98 authentication and rate limiting is checked before reading the request body.
- Upload concurrency per pubkey is throttled to prevent abuse.

### Download Flow

- Requests for media files identified by SHA-256 hashes are served from underlying storage transparently.

Sources:
* [crates/buzz-relay/Cargo.toml:68]()
* [crates/buzz-relay/src/api/media.rs:4-129]()

---

## Operator CLI & Admin Web UI

### Operator CLI (`buzz-cli`)

- The `buzz-cli` crate provides a CLI tool for relay operators and administrators.
- It includes commands for managing workflows, such as listing, creating, updating, and deleting them [crates/buzz-cli/src/commands/workflows.rs:1-10]().
- Supports community provisioning (`provision_community`) and lifecycle management, including idempotent archiving of communities [crates/buzz-relay/src/api/admin/direct.rs:1-10]().
- All operator API routes require NIP-98 authorization as the security model, enforced by matching requester pubkeys against a configured list of authorized `RELAY_OPERATOR_PUBKEYS` [crates/buzz-relay/src/api/admin/auth.rs:108-110]().

### Admin Web UI (`admin-web`)

- The `admin-web` project provides a private, deployment-wide moderation dashboard [docs/admin/README.md:1-3]().
- It exposes routes for viewing reports, feedback, communities, members, and events [crates/buzz-relay/src/api/admin/mod.rs:50-79]().
- The UI allows operators to resolve reports (dismiss, escalate, delete, kick, ban, timeout) and manage the operator roster [docs/admin/README.md:128-134]().
- Authentication is primarily via NIP-98, with support for `nip98` or `disabled` modes configured by `BUZZ_ADMIN_AUTH` [docs/admin/README.md:20-22]().
- The `ProbeResponse` [crates/buzz-relay/src/api/admin/mod.rs:147-164]() endpoint allows the desktop to discover the auth mode, role, and available capabilities before rendering the console UI.

### Git Smart HTTP Transport

- Buzz implements a Git Smart HTTP transport for repositories hosted on relay [crates/buzz-relay/src/api/git/transport.rs:1-159]().
- Authentication is NIP-98 on every request.
- The server shells out to `git --stateless-rpc` subprocesses to handle push and clone commands.
- Repositories are hydrated dynamically from object storage (S3/MinIO) to serve filesystem operations.

```mermaid
graph TD
    A[Operator CLI (buzz-cli)] --> B[buzz-relay::api::admin::direct]
    A --> C[buzz-relay::api::admin::mod::router]
    D[Admin Web UI (admin-web)] --> C
    C --> E{NIP-98 Auth (buzz-relay::api::admin::auth)}
    E -- Valid --> F[Access Admin API (reports, feedback, members, events)]
    E -- Valid --> G[Manage Operators (GET/PUT/DELETE /operators)]
    E -- Invalid --> H[401 Unauthorized]
    I[Git Client (clone/push)] --> J[buzz-relay::api::git::transport]
    J --> E
    J --> K[git --stateless-rpc subprocess]
    K --> L[Object Storage (S3/MinIO)]
```
Sources:
* [crates/buzz-cli/src/commands/workflows.rs:1-10]()
* [crates/buzz-relay/src/api/admin/direct.rs:1-10]()
* [crates/buzz-relay/src/api/admin/auth.rs:108-110]()
* [docs/admin/README.md:1-3]()
* [docs/admin/README.md:20-22]()
* [docs/admin/README.md:128-134]()
* [crates/buzz-relay/src/api/admin/mod.rs:50-79]()
* [crates/buzz-relay/src/api/admin/mod.rs:147-164]()
* [crates/buzz-relay/src/api/git/transport.rs:1-159]()

---

# Relationships Diagram: Natural Language Components to Code Entities

```mermaid
flowchart TD
    subgraph "Relay Mesh"
        RM["buzz-relay-mesh (QUIC mesh)"]
        MB["crates/buzz-relay/src/mesh_boot.rs::boot_mesh"]
        SS["crates/buzz-relay/src/startup_steps.rs::StartupStep"]
        RM --> MB
        MB --> SS
        MB --> "MeshRuntime"
        MB --> "MeshHandle"
    end

    subgraph "Workflows"
        WF_CRATE["buzz-workflow (YAML executor)"]
        WF_EVENT["kind:30620 Nostr Event"]
        WF_ENGINE["WorkflowEngine"]
        WF_DB["buzz-db::store::workflow_runs"]
        WF_HOOKS["buzz-relay/src/api/hooks.rs"]
        WF_TAURI["desktop/src-tauri/src/commands/workflows.rs"]
        WF_CRATE --> WF_ENGINE
        WF_ENGINE --> WF_DB
        WF_EVENT --> WF_HOOKS
        WF_HOOKS --> WF_ENGINE
        WF_TAURI --> WF_EVENT
        WF_TAURI --> WF_DB
    end

    subgraph "Federated Identity & Audit"
        FI_CRATE["buzz-auth (NIP-FI verification)"]
        BA_CRATE["buzz-audit (Admin audit trail)"]
        NIP_FI_VERIFIER["crates/buzz-auth/src/nip_fi/verifier.rs::FederatedAssertionVerifier"]
        ADMIN_AUTH["crates/buzz-relay/src/api/admin/auth.rs"]
        FI_CRATE --> NIP_FI_VERIFIER
        ADMIN_AUTH --> NIP_FI_VERIFIER
        ADMIN_AUTH --> BA_CRATE
    end

    subgraph "Media Storage"
        BM_CRATE["buzz-media (Blossom protocol)"]
        MEDIA_API["crates/buzz-relay/src/api/media.rs"]
        BM_CRATE --> MEDIA_API
        MEDIA_API --> "S3-compatible Blob Store"
    end

    subgraph "Operator CLI & Admin Web UI"
        CLI_CRATE["buzz-cli (Operator CLI)"]
        ADMIN_WEB["admin-web (Moderation UI)"]
        ADMIN_API_MOD["crates/buzz-relay/src/api/admin/mod.rs::router"]
        ADMIN_API_DIRECT["crates/buzz-relay/src/api/admin/direct.rs"]
        GIT_TRANSPORT["crates/buzz-relay/src/api/git/transport.rs"]
        CLI_CRATE --> ADMIN_API_DIRECT
        ADMIN_WEB --> ADMIN_API_MOD
        ADMIN_API_MOD --> ADMIN_AUTH
        GIT_TRANSPORT --> ADMIN_AUTH
        GIT_TRANSPORT --> "git --stateless-rpc"
    end

    ADMIN_AUTH --> "NIP-98 Authentication"
```

---

# Summary

This section covers the instrumental supporting crates and subsystems that augment Buzz's core relay capabilities, enabling a federated, multi-tenant, and extensible communication platform.

- The **Relay Mesh** uses a QUIC transport for inter-relay pod communication and distributed real-time audio features, with its startup carefully integrated into the relay's lifecycle.
- The **Workflow engine** allows YAML-defined automation reacting to Nostr events and external triggers, seamlessly integrated into the relay and desktop UI.
- The system's **Federated Identity (NIP-FI)** approach underpins its robust authentication and authorization, complemented by a cryptographic audit trail for operator activities.
- **Media Storage** implements secure and efficient blob management on S3-compatible services, carefully integrated with relay endpoint authentication and validation.
- The **Operator CLI** and **Admin Web UI** provide management tools and a moderation dashboard, while **Git integration** offers hosting support, all fully protected by the NIP-98 authorization model.

These components collectively ensure Buzz is a secure, flexible, and scalable real-time collaboration platform.

---

Sources:
* [crates/buzz-relay-mesh/Cargo.toml:19-20]()
* [crates/buzz-relay/Cargo.toml:27-30]()
* [crates/buzz-relay/Cargo.toml:68]()
* [crates/buzz-relay/src/mesh_boot.rs:1-17]()
* [crates/buzz-relay/src/mesh_boot.rs:21-22]()
* [crates/buzz-relay/src/mesh_boot.rs:136-152]()
* [crates/buzz-relay/src/startup_steps.rs:69-72]()
* [crates/buzz-workflow/src/schema.rs:1-10]()
* [crates/buzz-db/src/store/workflow_runs.rs:1-10]()
* [crates/buzz-relay/src/api/hooks.rs:20-60]()
* [desktop/src-tauri/src/commands/workflows.rs:18-23]()
* [desktop/src-tauri/src/commands/workflows.rs:29-41]()
* [desktop/src-tauri/src/commands/workflows.rs:91-105]()
* [desktop/src-tauri/src/commands/workflows.rs:125-140]()
* [desktop/src-tauri/src/commands/workflows.rs:177-196]()
* [desktop/tests/e2e/workflows.spec.ts:48-137]()
* [crates/buzz-auth/src/nip_fi/verifier.rs:1-179]()
* [crates/buzz-relay/src/api/admin/auth.rs:108-110]()
* [crates/buzz-relay/src/api/admin/auth.rs:200-209]()
* [crates/buzz-relay/src/api/media.rs:4-129]()
* [crates/buzz-cli/src/commands/workflows.rs:1-10]()
* [crates/buzz-relay/src/api/admin/direct.rs:1-10]()
* [docs/admin/README.md:1-3]()
* [docs/admin/README.md:20-22]()
* [docs/admin/README.md:128-134]()
* [crates/buzz-relay/src/api/admin/mod.rs:50-79]()
* [crates/buzz-relay/src/api/admin/mod.rs:147-164]()
* [crates/buzz-relay/src/api/git/transport.rs:1-159]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release/desktop-candidate.json](.release/desktop-candidate.json)
- [CHANGELOG.md](CHANGELOG.md)
- [desktop/package.json](desktop/package.json)
- [desktop/playwright.config.ts](desktop/playwright.config.ts)
- [desktop/scripts/check-file-sizes.mjs](desktop/scripts/check-file-sizes.mjs)
- [desktop/src-tauri/Cargo.lock](desktop/src-tauri/Cargo.lock)
- [desktop/src-tauri/Cargo.toml](desktop/src-tauri/Cargo.toml)
- [desktop/src-tauri/src/commands/agent_discovery.rs](desktop/src-tauri/src/commands/agent_discovery.rs)
- [desktop/src-tauri/src/commands/agent_models.rs](desktop/src-tauri/src/commands/agent_models.rs)
- [desktop/src-tauri/src/commands/agents.rs](desktop/src-tauri/src/commands/agents.rs)
- [desktop/src-tauri/src/lib.rs](desktop/src-tauri/src/lib.rs)
- [desktop/src-tauri/src/managed_agents/discovery.rs](desktop/src-tauri/src/managed_agents/discovery.rs)
- [desktop/src-tauri/src/managed_agents/restore.rs](desktop/src-tauri/src/managed_agents/restore.rs)
- [desktop/src-tauri/src/managed_agents/runtime.rs](desktop/src-tauri/src/managed_agents/runtime.rs)
- [desktop/src-tauri/src/managed_agents/runtime/tests.rs](desktop/src-tauri/src/managed_agents/runtime/tests.rs)
- [desktop/src-tauri/src/managed_agents/types.rs](desktop/src-tauri/src/managed_agents/types.rs)
- [desktop/src-tauri/tauri.conf.json](desktop/src-tauri/tauri.conf.json)
- [desktop/src/app/AppShell.tsx](desktop/src/app/AppShell.tsx)
- [desktop/src/features/channels/ui/ChannelScreenHeader.tsx](desktop/src/features/channels/ui/ChannelScreenHeader.tsx)
- [desktop/src/features/chat/ui/ChatHeader.tsx](desktop/src/features/chat/ui/ChatHeader.tsx)
- [desktop/src/features/sidebar/ui/AppSidebar.tsx](desktop/src/features/sidebar/ui/AppSidebar.tsx)
- [desktop/src/features/sidebar/ui/CustomChannelSection.tsx](desktop/src/features/sidebar/ui/CustomChannelSection.tsx)
- [desktop/src/features/sidebar/ui/SidebarSection.tsx](desktop/src/features/sidebar/ui/SidebarSection.tsx)
- [desktop/src/shared/api/tauri.ts](desktop/src/shared/api/tauri.ts)
- [desktop/src/shared/api/types.ts](desktop/src/shared/api/types.ts)
- [desktop/src/testing/e2eBridge.ts](desktop/src/testing/e2eBridge.ts)
- [desktop/tests/helpers/bridge.ts](desktop/tests/helpers/bridge.ts)
- [mobile/CHANGELOG.md](mobile/CHANGELOG.md)
- [mobile/ios/Podfile](mobile/ios/Podfile)
- [mobile/ios/Podfile.lock](mobile/ios/Podfile.lock)
- [mobile/pubspec.lock](mobile/pubspec.lock)
- [mobile/pubspec.yaml](mobile/pubspec.yaml)

</details>





The Buzz desktop application is a cross-platform client built using the **Tauri** framework, combining a **Rust** backend with a **React 19** frontend. It is designed for high-performance messaging, agent interaction, and Nostr-native identity management.

The application follows a dual-process architecture: the Rust process manages the SQLite database, secret storage (keyring), and low-level networking (relay connections), while the React frontend handles complex UI state, virtualized timelines, and rich text editing.

---

### Architecture Overview

Buzz leverages Tauri's IPC (Inter-Process Communication) bridge to execute sensitive operations securely in Rust while preserving a fluid, responsive UI in React.

| Layer              | Technology           | Responsibility                                 |
|--------------------|----------------------|-----------------------------------------------|
| **Frontend UI**     | React 19, Tailwind CSS | Layout, component lifecycle, styling          |
| **State Management**| TanStack Query, Router | Server state caching, client-side routing     |
| **Desktop Bridge**  | Tauri 2.0            | Window management, IPC, native plugins        |
| **Rust Backend**    | Rust, `buzz-core`    | Nostr event signing, SQLite persistence, relay connections |
| **Local Storage**   | SQLite (`rusqlite`)  | Caching events, read states, community metadata |

This is reflected in `desktop/package.json` dependencies and `desktop/src-tauri/Cargo.toml` which outline the JavaScript/TypeScript and Rust dependencies respectively, establishing the dual-language ecosystem Buzz operates in.
Sources: [desktop/package.json:27-90](), [desktop/src-tauri/Cargo.toml:77-124]()

---

### System Architecture Diagram

This diagram illustrates the communication and responsibility separation between the React frontend and the Tauri/Rust backend services.

```mermaid
graph TD
  subgraph "Frontend (React/TypeScript)"
    AppShell["AppShell.tsx"]
    Router["TanStack Router"]
    QueryClient["TanStack Query"]
    TauriAPI["@tauri-apps/api"]
  end

  subgraph "Backend (Tauri/Rust)"
    TauriCore["Tauri Runtime"]
    AppState["AppState (Rust)"]
    SQLite["rusqlite (SQLite)"]
    Keyring["keyring-rs"]
    RelayConnection["Relay Connection"]
  end

  AppShell --> Router
  AppShell --> QueryClient
  QueryClient -- "IPC Invoke" --> TauriAPI
  TauriAPI -- "JSON-RPC" --> TauriCore
  TauriCore --> AppState
  AppState --> SQLite
  AppState --> Keyring
  AppState --> RelayConnection
```

Sources: [desktop/src/app/AppShell.tsx:110-130](), [desktop/src-tauri/src/lib.rs:56-78](), [desktop/src-tauri/tauri.conf.json:16-41]()

---

### Core Feature Areas

The desktop app is organized into several major UI domains, each managed by specialized React features and corresponding Tauri backend commands:

#### 1. App Shell & Navigation  
The root `AppShell` component coordinates user authentication, community switching, and global app state. It includes the `CommunityRail` for tenant context and handles global keyboard shortcuts, read state management, theming, and optimization techniques like deferred startup rendering.  
For details, see [App Shell, Navigation & Sidebar](#3.1).
Sources: [desktop/src/app/AppShell.tsx:110-130]()

#### 2. Messaging & Channel UI  
This area provides the interface for reading and composing messages inside channels. It uses Tiptap for rich text editing and Virtua for high-performance, anchored, virtualized timelines. It supports features such as threaded replies, drafts, reactions, emoji, advanced Markdown rendering with an image lightbox, and anchored scroll context.  
For details, see [Messaging & Channel UI](#3.2).
Sources: [desktop/package.json:58-63](), [desktop/package.json:88-88]()

#### 3. Channel Management & Members  
Supports full channel lifecycle management across multiple channel types (stream/forum/DM/ephemeral). Includes UI for channel creation, member list sidebars, mention autocompletion and revalidation, membership classification (distinguishing people vs. bots), and moderation features like bans and timeouts. Also includes a channel browser interface.  
For details, see [Channel Management & Members](#3.3).

#### 4. Home Feed & Inbox  
Provides a consolidated view of activity (thread grouping, notifications) and mail-style inbox interfaces. Employs a transformation pipeline to build Inbox items, categorizing them under “Needs Action” and “Agent Activity” to surface important unread notifications and actions.  
For details, see [Home Feed & Inbox](#3.4).

#### 5. Settings, Profile & Onboarding  
Covers user identity management, multiple settings panels (notifications, appearance, experimental features), onboarding flows (machine onboarding, identity setup, and community onboarding), profile popovers, presence, and update checking via the integrated `tauri-plugin-updater`.  
For details, see [Settings, Profile & Onboarding](#3.5).
Sources: [desktop/package.json:57-57]()

#### 6. Desktop Backend (Rust)  
The Rust backend crate `buzz-desktop` implements low-level functionality exposed via Tauri commands: AppState initialization, SQLite schema migrations, secret storage, relay connection management, media upload proxying, deep link handling, egress guard enforcement, and application-level build and release pipelines.  
For details, see [Desktop Backend (Tauri/Rust)](#3.6).
Sources: [desktop/src-tauri/src/lib.rs:3-55]()

#### 7. Projects, Workflows & Terminal Surfaces  
Contains the Projects view UI, repository panels, PR/issue lists, activity streams, and project git execution surfaces. Also supports workflows driven by the `buzz-workflow` crate and embedded terminal UI using the `buzz-terminal` crate and `TerminalBootstrap`.  
For details, see [Projects, Workflows & Terminal Surfaces](#3.7).
Sources: [desktop/src-tauri/Cargo.toml:115-115]()

---

### UI Component to Code Entity Mapping

This diagram relates natural language UI concepts with their primary source code entities, facilitating codebase navigation for developers.

```mermaid
graph LR
  subgraph "UI Space"
    Shell["Main Layout & Shell"]
    Sidebar["Sidebar Navigation"]
    Messaging["Messaging & Channels"]
    Agents["Agent Management UI"]
    E2E["End-to-End Test Bridge"]
  end

  subgraph "Code Entity Space"
    AppShell["AppShell.tsx"]
    AppSidebar["AppSidebar.tsx"]
    ChannelScreen["ChannelScreen.tsx"]
    ManagedAgents["managed_agents/runtime.rs"]
    E2EBridge["testing/e2eBridge.ts"]
  end

  Shell --> AppShell
  Sidebar --> AppSidebar
  Messaging --> ChannelScreen
  Agents --> ManagedAgents
  E2E --> E2EBridge
```

Sources: [desktop/src/app/AppShell.tsx:110-110](), [desktop/src/features/sidebar/ui/AppSidebar.tsx:78-78](), [desktop/src/features/chat/ui/ChatHeader.tsx:1-1](), [desktop/src-tauri/src/managed_agents/runtime.rs:130-150](), [desktop/src/testing/e2eBridge.ts:1-35]()

---

### Startup & Boot Sequence

The Buzz desktop app undergoes a precise initialization sequence:

1.  **Tokio Runtime Configuration**  
    On macOS, when the `mesh-llm` feature is enabled, a multi-threaded Tokio runtime with increased stack size (8 MiB) is initialized to prevent overflow faults during concurrent execution.  
    Sources: [desktop/src-tauri/src/lib.rs:100-116]()

2.  **Plugin Registration**  
    Essential Tauri plugins for window state persistence, deep-link handling, single-instance enforcement, and notifications are registered at startup.  
    Sources: [desktop/src-tauri/src/lib.rs:124-145]()

3.  **Initial Window Reveal**  
    The executable defers showing the main window until a stable geometry configuration and the first React render are complete, improving visual stability and user experience.  
    Sources: [desktop/src-tauri/src/lib.rs:147-173]()

4.  **Identity Resolution**  
    The backend locates persisted identities through secure storage mechanisms or defaults to local storage policies, ensuring users have cryptographic keys unlocked before UI interaction.  
    Sources: [desktop/src-tauri/src/lib.rs:56-56]()

5.  **E2E Test Bridge**  
    If running in the special `e2e` mode, the backend loads an IPC mock bridge (`e2eBridge.ts`) that simulates native commands for deterministic end-to-end testing environments.  
    Sources: [desktop/src/testing/e2eBridge.ts:1-33]()

6.  **Local Storage and Theming**  
    The React frontend runs localStorage quota recovery, migrates legacy community storage, applies theme preferences, and integrates startup state management prior to rendering the app shell.  
    Sources: [desktop/src/app/AppShell.tsx:110-130]()

Together, these steps ensure quick, stable startup while providing the complex synchronous infrastructure Buzz requires.

---

For more detailed technical descriptions of each major functional area, please refer to the corresponding child pages:

-   [App Shell, Navigation & Sidebar](#3.1)  
-   [Messaging & Channel UI](#3.2)  
-   [Channel Management & Members](#3.3)  
-   [Home Feed & Inbox](#3.4)  
-   [Settings, Profile & Onboarding](#3.5)  
-   [Desktop Backend (Tauri/Rust)](#3.6)  
-   [Projects, Workflows & Terminal Surfaces](#3.7)  

---

This overview establishes the foundation for understanding Buzz’s desktop architecture and how its Rust backend and React frontend collaborate through Tauri's IPC to enable its rich, performant experience.

---

# Page: App Shell, Navigation & Sidebar

# App Shell, Navigation & Sidebar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/playwright.config.ts](desktop/playwright.config.ts)
- [desktop/scripts/check-file-sizes.mjs](desktop/scripts/check-file-sizes.mjs)
- [desktop/src-tauri/crates/buzz-terminal/src/damage.rs](desktop/src-tauri/crates/buzz-terminal/src/damage.rs)
- [desktop/src-tauri/crates/buzz-terminal/tests/clusters.rs](desktop/src-tauri/crates/buzz-terminal/tests/clusters.rs)
- [desktop/src-tauri/src/commands/agent_discovery.rs](desktop/src-tauri/src/commands/agent_discovery.rs)
- [desktop/src-tauri/src/commands/agent_models.rs](desktop/src-tauri/src/commands/agent_models.rs)
- [desktop/src-tauri/src/commands/agents.rs](desktop/src-tauri/src/commands/agents.rs)
- [desktop/src-tauri/src/lib.rs](desktop/src-tauri/src/lib.rs)
- [desktop/src-tauri/src/managed_agents/discovery.rs](desktop/src-tauri/src/managed_agents/discovery.rs)
- [desktop/src-tauri/src/managed_agents/restore.rs](desktop/src-tauri/src/managed_agents/restore.rs)
- [desktop/src-tauri/src/managed_agents/runtime.rs](desktop/src-tauri/src/managed_agents/runtime.rs)
- [desktop/src-tauri/src/managed_agents/runtime/tests.rs](desktop/src-tauri/src/managed_agents/runtime/tests.rs)
- [desktop/src-tauri/src/managed_agents/types.rs](desktop/src-tauri/src/managed_agents/types.rs)
- [desktop/src-tauri/src/terminal_runtime.rs](desktop/src-tauri/src/terminal_runtime.rs)
- [desktop/src-tauri/src/terminal_transport.rs](desktop/src-tauri/src/terminal_transport.rs)
- [desktop/src/app/AppHuddleShell.tsx](desktop/src/app/AppHuddleShell.tsx)
- [desktop/src/app/AppShell.helpers.test.mjs](desktop/src/app/AppShell.helpers.test.mjs)
- [desktop/src/app/AppShell.helpers.ts](desktop/src/app/AppShell.helpers.ts)
- [desktop/src/app/AppShell.tsx](desktop/src/app/AppShell.tsx)
- [desktop/src/app/AppShellChannelSurface.tsx](desktop/src/app/AppShellChannelSurface.tsx)
- [desktop/src/app/AppShellContext.tsx](desktop/src/app/AppShellContext.tsx)
- [desktop/src/app/AppTopChrome.tsx](desktop/src/app/AppTopChrome.tsx)
- [desktop/src/app/BuzzThemeSurfaces.tsx](desktop/src/app/BuzzThemeSurfaces.tsx)
- [desktop/src/app/useWebviewZoomShortcuts.ts](desktop/src/app/useWebviewZoomShortcuts.ts)
- [desktop/src/features/channels/readState/readStateFormat.test.mjs](desktop/src/features/channels/readState/readStateFormat.test.mjs)
- [desktop/src/features/channels/readState/readStateFormat.ts](desktop/src/features/channels/readState/readStateFormat.ts)
- [desktop/src/features/channels/readState/readStateManager.test.mjs](desktop/src/features/channels/readState/readStateManager.test.mjs)
- [desktop/src/features/channels/readState/readStateManager.ts](desktop/src/features/channels/readState/readStateManager.ts)
- [desktop/src/features/channels/readState/readStateStorage.test.mjs](desktop/src/features/channels/readState/readStateStorage.test.mjs)
- [desktop/src/features/channels/readState/readStateStorage.ts](desktop/src/features/channels/readState/readStateStorage.ts)
- [desktop/src/features/channels/readState/useReadState.ts](desktop/src/features/channels/readState/useReadState.ts)
- [desktop/src/features/channels/ui/ChannelScreenHeader.tsx](desktop/src/features/channels/ui/ChannelScreenHeader.tsx)
- [desktop/src/features/channels/unreadChannelCounts.ts](desktop/src/features/channels/unreadChannelCounts.ts)
- [desktop/src/features/channels/unreadReadMarker.test.mjs](desktop/src/features/channels/unreadReadMarker.test.mjs)
- [desktop/src/features/channels/useLiveChannelUpdates.ts](desktop/src/features/channels/useLiveChannelUpdates.ts)
- [desktop/src/features/channels/useUnreadChannels.ts](desktop/src/features/channels/useUnreadChannels.ts)
- [desktop/src/features/chat/ui/ChatHeader.tsx](desktop/src/features/chat/ui/ChatHeader.tsx)
- [desktop/src/features/home/useHomeInboxReadState.test.mjs](desktop/src/features/home/useHomeInboxReadState.test.mjs)
- [desktop/src/features/home/useHomeInboxReadState.ts](desktop/src/features/home/useHomeInboxReadState.ts)
- [desktop/src/features/notifications/hooks.test.mjs](desktop/src/features/notifications/hooks.test.mjs)
- [desktop/src/features/notifications/lib/homeBadge.ts](desktop/src/features/notifications/lib/homeBadge.ts)
- [desktop/src/features/settings/ui/AppearanceSettingsControls.tsx](desktop/src/features/settings/ui/AppearanceSettingsControls.tsx)
- [desktop/src/features/settings/ui/ExperimentalFeaturesCard.tsx](desktop/src/features/settings/ui/ExperimentalFeaturesCard.tsx)
- [desktop/src/features/sidebar/lib/useUnreadOverflow.test.mjs](desktop/src/features/sidebar/lib/useUnreadOverflow.test.mjs)
- [desktop/src/features/sidebar/lib/useUnreadOverflow.ts](desktop/src/features/sidebar/lib/useUnreadOverflow.ts)
- [desktop/src/features/sidebar/ui/AppSidebar.tsx](desktop/src/features/sidebar/ui/AppSidebar.tsx)
- [desktop/src/features/sidebar/ui/AppSidebarPinnedHeader.tsx](desktop/src/features/sidebar/ui/AppSidebarPinnedHeader.tsx)
- [desktop/src/features/sidebar/ui/CommunityRail.tsx](desktop/src/features/sidebar/ui/CommunityRail.tsx)
- [desktop/src/features/sidebar/ui/CustomChannelSection.tsx](desktop/src/features/sidebar/ui/CustomChannelSection.tsx)
- [desktop/src/features/sidebar/ui/MoreUnreadButton.test.mjs](desktop/src/features/sidebar/ui/MoreUnreadButton.test.mjs)
- [desktop/src/features/sidebar/ui/MoreUnreadButton.tsx](desktop/src/features/sidebar/ui/MoreUnreadButton.tsx)
- [desktop/src/features/sidebar/ui/SidebarSection.tsx](desktop/src/features/sidebar/ui/SidebarSection.tsx)
- [desktop/src/features/terminal/TerminalBootstrap.test.mjs](desktop/src/features/terminal/TerminalBootstrap.test.mjs)
- [desktop/src/features/terminal/TerminalBootstrap.tsx](desktop/src/features/terminal/TerminalBootstrap.tsx)
- [desktop/src/features/terminal/TerminalSubstrate.test.mjs](desktop/src/features/terminal/TerminalSubstrate.test.mjs)
- [desktop/src/features/terminal/TerminalSubstrate.tsx](desktop/src/features/terminal/TerminalSubstrate.tsx)
- [desktop/src/features/terminal/terminalRenderer.test.mjs](desktop/src/features/terminal/terminalRenderer.test.mjs)
- [desktop/src/features/terminal/terminalRenderer.ts](desktop/src/features/terminal/terminalRenderer.ts)
- [desktop/src/main.tsx](desktop/src/main.tsx)
- [desktop/src/shared/api/tauri.ts](desktop/src/shared/api/tauri.ts)
- [desktop/src/shared/api/types.ts](desktop/src/shared/api/types.ts)
- [desktop/src/shared/features/manifest.ts](desktop/src/shared/features/manifest.ts)
- [desktop/src/shared/features/resolveEnabled.test.mjs](desktop/src/shared/features/resolveEnabled.test.mjs)
- [desktop/src/shared/features/resolveEnabled.ts](desktop/src/shared/features/resolveEnabled.ts)
- [desktop/src/shared/features/types.ts](desktop/src/shared/features/types.ts)
- [desktop/src/shared/features/useFeatureEnabled.ts](desktop/src/shared/features/useFeatureEnabled.ts)
- [desktop/src/shared/lib/fontSizePreference.test.mjs](desktop/src/shared/lib/fontSizePreference.test.mjs)
- [desktop/src/shared/lib/fontSizePreference.ts](desktop/src/shared/lib/fontSizePreference.ts)
- [desktop/src/shared/styles/globals/components.css](desktop/src/shared/styles/globals/components.css)
- [desktop/src/shared/styles/globals/terminal.css](desktop/src/shared/styles/globals/terminal.css)
- [desktop/src/shared/styles/globals/theme.css](desktop/src/shared/styles/globals/theme.css)
- [desktop/src/shared/styles/globals/typography.css](desktop/src/shared/styles/globals/typography.css)
- [desktop/src/shared/theme/ThemePreviewFrame.tsx](desktop/src/shared/theme/ThemePreviewFrame.tsx)
- [desktop/src/shared/theme/ThemeProvider.tsx](desktop/src/shared/theme/ThemeProvider.tsx)
- [desktop/src/shared/theme/theme-loader.ts](desktop/src/shared/theme/theme-loader.ts)
- [desktop/src/shared/ui/UnreadPill.tsx](desktop/src/shared/ui/UnreadPill.tsx)
- [desktop/src/shared/ui/rich-link-preview-attachment.tsx](desktop/src/shared/ui/rich-link-preview-attachment.tsx)
- [desktop/src/shared/ui/sidebar.tsx](desktop/src/shared/ui/sidebar.tsx)
- [desktop/src/testing/e2eBridge.ts](desktop/src/testing/e2eBridge.ts)
- [desktop/tailwind.config.js](desktop/tailwind.config.js)
- [desktop/test-loader-hooks.mjs](desktop/test-loader-hooks.mjs)
- [desktop/tests/e2e/appearance-previews.spec.ts](desktop/tests/e2e/appearance-previews.spec.ts)
- [desktop/tests/e2e/buzz-theme-screenshots.spec.ts](desktop/tests/e2e/buzz-theme-screenshots.spec.ts)
- [desktop/tests/e2e/community-rail.spec.ts](desktop/tests/e2e/community-rail.spec.ts)
- [desktop/tests/e2e/inbox-refactor-screenshots.spec.ts](desktop/tests/e2e/inbox-refactor-screenshots.spec.ts)
- [desktop/tests/e2e/sidebar-more-unread-overlap.spec.ts](desktop/tests/e2e/sidebar-more-unread-overlap.spec.ts)
- [desktop/tests/e2e/sidebar-offcanvas-rail.spec.ts](desktop/tests/e2e/sidebar-offcanvas-rail.spec.ts)
- [desktop/tests/e2e/terminal-wheel.spec.ts](desktop/tests/e2e/terminal-wheel.spec.ts)
- [desktop/tests/e2e/top-chrome-zoom-clearance.spec.ts](desktop/tests/e2e/top-chrome-zoom-clearance.spec.ts)
- [desktop/tests/helpers/bridge.ts](desktop/tests/helpers/bridge.ts)
- [desktop/tsconfig.json](desktop/tsconfig.json)
- [desktop/vite.config.ts](desktop/vite.config.ts)
- [preview-features.json](preview-features.json)
- [web/tsconfig.json](web/tsconfig.json)

</details>



The `AppShell` serves as the root container for the authenticated Buzz experience. It coordinates global UI elements including the navigation sidebar, the community switcher rail, and top chrome, while managing shared application state such as read-status markers and global keyboard shortcuts.

---

## AppShell Architecture

`AppShell` is the primary layout wrapper for all internal routes. It provides the `AppShellProvider` context and `SidebarProvider` to its children, ensuring that navigation state and layout constraints are consistent across different views (Home, Channels, Agents, etc.) [desktop/src/app/AppShell.tsx:7-11](), [desktop/src/app/AppShell.tsx:80-82](), [desktop/src/app/AppShell.tsx:110-130]().

### Component Hierarchy

The following Mermaid diagram demonstrates the structural relationship between the root application entry points and main shell UI components.

```mermaid
graph TD
  subgraph "App.tsx (Root Gates)"
    App["App Component"]
    LoadingGate["AppLoadingGate"]
    OnboardingGate["OnboardingFlow"]
    ShellMount["AppShell (Main UI)"]
  end

  subgraph "AppShell.tsx (Authenticated Container)"
    AppShell["AppShell"]
    TopChrome["AppTopChrome"]
    CommRail["CommunityRail"]
    Sidebar["AppSidebar"]
    MainContent["Outlet (Router)"]
    Huddle["AppHuddleShell"]
  end

  App -->|Identity Check| LoadingGate
  App -->|First Run| OnboardingGate
  App -->|Authenticated| ShellMount

  ShellMount --> TopChrome
  ShellMount --> CommRail
  ShellMount --> Sidebar
  ShellMount --> MainContent
  ShellMount --> Huddle
```

### Key Functions & Logic

- **Community Switching**: `handleSwitchCommunity` performs navigation to home (clearing current channel context) before switching communities, preventing stale read-state updates from previous community channels [desktop/src/features/sidebar/ui/AppSidebar.tsx:129]().

- **Deferred Startup**: The `useDeferredStartup` hook orchestrates a phased boot sequence, ensuring responsive UI rendering while background data syncs (like `useAgentObserverIngestion`) and offline data loads run async [desktop/src/app/AppShell.tsx:53](), [desktop/src/app/AppShell.tsx:96]().

Sources:
[desktop/src/app/AppShell.tsx:7-11](),
[desktop/src/app/AppShell.tsx:80-82](),
[desktop/src/app/AppShell.tsx:110-130](),
[desktop/src/features/sidebar/ui/AppSidebar.tsx:129](),
[desktop/src/app/AppShell.tsx:53](),
[desktop/src/app/AppShell.tsx:96](),
[desktop/tests/e2e/community-rail.spec.ts:53-57]()

---

## Navigation & Top Chrome

Navigation is primarily handled by `@tanstack/react-router` combined with custom hooks that simulate a browser-like history within the Tauri window.

### ChatHeader Component

`ChatHeader` handles the title, iconography, and metadata display for the current view or channel, supporting modes like `home`, `channel`, `agents`, `workflows`, `pulse`, and `projects`. Icons vary accordingly (e.g., house icon for home, bot for agents) and respect channel visibility (private/public) with lock or hash icons.

It supports copy-to-clipboard functionality of the current channel title and can opt to render below system chrome, adding backdrop blur to accommodate macOS traffic lights in the window frame [desktop/src/features/chat/ui/ChatHeader.tsx:43-85](), [desktop/src/features/chat/ui/ChatHeader.tsx:177-190]().

### Global Keyboard Shortcuts

The shell registers a set of global keyboard shortcuts to support rapid navigation, marking channels read, and more:

- The `useAppShellKeyboardShortcuts` hook consolidates all global key bindings for the shell UI [desktop/src/app/AppShell.tsx:23]().

- Custom shortcuts are defined for channel browsing and marking read state via helpers like `markAllReadSources` [desktop/src/app/AppShell.tsx:5](), [desktop/src/app/AppShell.tsx:21](), and [desktop/src/features/sidebar/ui/CustomChannelSection.tsx:206]().

Sources:
[desktop/src/features/chat/ui/ChatHeader.tsx:43-85](),
[desktop/src/features/chat/ui/ChatHeader.tsx:177-190](),
[desktop/src/app/AppShell.tsx:5](),
[desktop/src/app/AppShell.tsx:21-23](),
[desktop/src/features/sidebar/ui/CustomChannelSection.tsx:206]()

---

## AppSidebar & CommunityRail

### Sidebar Overview

The `AppSidebar` is the primary navigation surface for channels, direct messages (DMs), and user-defined custom sections. It integrates the following:

- **Sectional Channel Grouping**: Channels are organized into Starred, Channels, Forums, and DMs. Users may create `CustomChannelSection` groups to organize channels further [desktop/src/features/sidebar/ui/AppSidebar.tsx:10-12](), [desktop/src/features/sidebar/ui/CustomChannelSection.tsx:42-48]().

- **Pinned Headers & Primary Menus**: `AppSidebarPinnedHeader` includes global navigation views such as Home, Pulse, Agents, and Workflows [desktop/src/features/sidebar/ui/AppSidebarPinnedHeader.tsx:33-35]().

- **CommunityRail**: A persistent, vertical rail for switching between multiple communities (i.e., Nostr relay connections). It features a two-tier unread indicator: a numeric badge for mentions and a dot badge for general unread activity [desktop/src/features/sidebar/ui/CommunityRail.tsx:80-110]().

- **Loading States & Deferred Loading**: The sidebar leverages the `useDeferredLoad` hook to stagger loading of complex components, ensuring smooth initial startup. When loading, it displays skeleton content (`SidebarLoadingContent`) [desktop/src/features/sidebar/ui/AppSidebar.tsx:8-12](), [desktop/src/features/sidebar/ui/AppSidebar.tsx:59-61]().

### Sidebar Data Flow

This diagram maps the flow of real-time and local data into the sidebar UI components:

```mermaid
graph LR
  subgraph "Data Sources"
    Relay["Nostr Relay"]
    LocalDB["SQLite (Tauri)"]
  end

  subgraph "Hooks & State Management"
    useChannels["useLiveChannelUpdates (Channels)"]
    useSections["useChannelSections (Sectioning)"]
    useUnread["useUnreadChannels (Unread State)"]
    useTurns["activeAgentTurnsStore (Agent Turns)"]
  end

  subgraph "UI Components"
    Sidebar["AppSidebar"]
    Section["SidebarSection"]
    Badge["UnreadCountBadge"]
    Working["ChannelWorkingBadge"]
  end

  Relay --> useChannels
  LocalDB --> useSections
  useChannels --> Sidebar
  useSections --> Sidebar
  useUnread --> Badge
  useTurns --> Working
  Sidebar --> Section
  Section --> Badge
  Section --> Working
```

### Read-State Management

Buzz tracks read/unread state primarily using the NIP-RS protocol, storing hierarchical read markers as encrypted blobs in kind `30078` events.

- **Event Kinds For Unread**: Unread triggers include kinds tagged as channel messages (e.g., `KIND_TEXT_NOTE (1)`, `KIND_STREAM_MESSAGE_EDIT (1310)`, Git-related kinds). Direct messages have a specific set defined as `DM_NOTIFIABLE_EVENT_KINDS` [desktop/src/features/channels/useUnreadChannels.ts:78-81](), [desktop/src/testing/e2eBridge.ts:53-78]().

- **UI Badges**: Sidebar items render read-state badges via `UnreadCountBadge` (numbered counts) and dot indicators, ensuring that users can see both detailed count and subtle presence of unread activity [desktop/src/shared/ui/UnreadPill.tsx:41](), [desktop/src/features/sidebar/ui/AppSidebar.tsx:157](), [desktop/src/features/sidebar/ui/MoreUnreadButton.tsx:38-40]().

- **Overflow Handling**: When the sidebar's visible area cannot show all unread channel badges, `useSidebarUnreadOverflow` manages "more unread" indicators that allow scrolling to hidden channels [desktop/src/features/sidebar/ui/AppSidebar.tsx:157](), [desktop/src/features/sidebar/ui/MoreUnreadButton.tsx:38-40]().

Sources:
[desktop/src/features/sidebar/ui/AppSidebar.tsx:10-12](),
[desktop/src/features/sidebar/ui/SidebarSection.tsx:42](),
[desktop/src/features/channels/useUnreadChannels.ts:39](),
[desktop/src/features/agents/activeAgentTurnsStore.ts:42](),
[desktop/src/testing/e2eBridge.ts:53-78](),
[desktop/src/features/sidebar/ui/AppSidebar.tsx:157](),
[desktop/src/features/sidebar/ui/MoreUnreadButton.tsx:38-40](),
[desktop/src/shared/ui/UnreadPill.tsx:41]()

---

## Deferred Startup Strategy

To optimize the user experience by improving Time to Interactive (TTI), Buzz implements a deferred loading strategy:

- **`useDeferredLoad` Hook**: Used within the sidebar and other heavy components to defer expensive rendering and data processing until after initial interactive frames [desktop/src/features/sidebar/ui/AppSidebar.tsx:8-9]().

- **Loading Skeletons**: While channels and sections are still loading from local storage or the network, `SidebarLoadingContent` presents a lightweight skeleton placeholder to avoid layout shifts [desktop/src/features/sidebar/ui/AppSidebar.tsx:59-61]().

- **Modal Opening Deferral**: The `useDeferredModalOpen` hook delays modal animations until background sync completes or the UI is idle, preventing janky interactions during startup [desktop/src/features/sidebar/ui/AppSidebar.tsx:62]().

Sources:
[desktop/src/features/sidebar/ui/AppSidebar.tsx:8-9](),
[desktop/src/features/sidebar/ui/AppSidebar.tsx:59-62]()

---

## Update Management

The application checks for updates dynamically during runtime, integrating update notifications into sidebar UI components:

- **SidebarUpdateCard**: Renders in the sidebar footer when an update is available, allowing the user to view and trigger update actions [desktop/src/features/sidebar/ui/AppSidebar.tsx:63-65]().

- **Visibility Control**: `shouldShowSidebarUpdateCard` hook determines card visibility based on the app's `UpdaterProvider` status [desktop/src/features/settings/sidebarUpdateCardVisibility.ts:7]().

- **ChatHeader Update Indicator**: Independently, the `UpdateIndicator` component shows a small alert icon in the chat header to inform users of pending updates even if the sidebar is collapsed [desktop/src/features/chat/ui/ChatHeader.tsx:166]().

Sources:
[desktop/src/features/sidebar/ui/AppSidebar.tsx:63-65](),
[desktop/src/features/settings/sidebarUpdateCardVisibility.ts:7](),
[desktop/src/features/chat/ui/ChatHeader.tsx:166]()

---

# Summary of Key Code Entities

```mermaid
graph TD
  subgraph "AppShell and Navigation"
    AppShell["AppShell (desktop/src/app/AppShell.tsx)"]
    TopChrome["AppTopChrome (desktop/src/app/AppTopChrome.tsx)"]
    ChatHeader["ChatHeader (desktop/src/features/chat/ui/ChatHeader.tsx)"]
    useAppShellKeys["useAppShellKeyboardShortcuts (desktop/src/app/AppShell.tsx)"]
  end

  subgraph "Sidebar Components"
    AppSidebar["AppSidebar (desktop/src/features/sidebar/ui/AppSidebar.tsx)"]
    ChannelSections["useChannelSections (desktop/src/features/sidebar/lib/useChannelSections.ts)"]
    SidebarSection["SidebarSection (desktop/src/features/sidebar/ui/SidebarSection.tsx)"]
    CustomChannelSection["CustomChannelSection (desktop/src/features/sidebar/ui/CustomChannelSection.tsx)"]
    CommunityRail["CommunityRail (desktop/src/features/sidebar/ui/CommunityRail.tsx)"]
    MoreUnreadButton["MoreUnreadButton (desktop/src/features/sidebar/ui/MoreUnreadButton.tsx)"]
    SidebarLoading["SidebarLoadingContent (desktop/src/features/sidebar/ui/sidebarLoadingSkeleton.tsx)"]
  end

  subgraph "Channels & Read State"
    useLiveChannelUpdates["useLiveChannelUpdates (desktop/src/features/channels/useLiveChannelUpdates.ts)"]
    useUnreadChannels["useUnreadChannels (desktop/src/features/channels/useUnreadChannels.ts)"]
    activeAgentTurns["activeAgentTurnsStore (desktop/src/features/agents/activeAgentTurnsStore.ts)"]
  end

  subgraph "Theming"
    ThemeProvider["ThemeProvider (desktop/src/shared/theme/ThemeProvider.tsx)"]
  end

  AppShell --> TopChrome
  AppShell --> AppSidebar
  AppShell --> CommunityRail
  AppShell --> useAppShellKeys

  AppSidebar --> ChannelSections
  AppSidebar --> SidebarSection
  SidebarSection --> CustomChannelSection
  SidebarSection --> MoreUnreadButton
  AppSidebar --> SidebarLoading

  AppSidebar --> useLiveChannelUpdates
  AppSidebar --> useUnreadChannels
  useUnreadChannels --> activeAgentTurns

  AppShell --> ThemeProvider
```

---

This comprehensive structure enables the Buzz desktop app shell to balance responsive navigation, advanced read-state tracking, and flexible theming while delivering a rich sidebar UI optimized for multiple communities and channels.

# End of 3.1 - App Shell, Navigation & Sidebar

---

**Sources:**
- [desktop/src/app/AppShell.tsx:7-11](), [desktop/src/app/AppShell.tsx:80-82](), [desktop/src/app/AppShell.tsx:110-130]()
- [desktop/src/features/sidebar/ui/AppSidebar.tsx:1-194](), [desktop/src/features/sidebar/ui/CustomChannelSection.tsx:1-203](), [desktop/src/features/sidebar/ui/SidebarSection.tsx:1-194]()
- [desktop/src/features/channels/useUnreadChannels.ts:1-179](), [desktop/src/features/channels/useLiveChannelUpdates.ts:1-195]()
- [desktop/src/features/chat/ui/ChatHeader.tsx:1-195]()
- [desktop/src/shared/theme/ThemeProvider.tsx:1-205]()
- [desktop/src/features/sidebar/ui/CommunityRail.tsx:1-183]()
- [desktop/src/features/sidebar/ui/sidebarLoadingSkeleton.tsx:1-63]()
- [desktop/src/features/sidebar/ui/MoreUnreadButton.tsx:1-50]()
- [desktop/src/features/settings/sidebarUpdateCardVisibility.ts:1-7]()
- [desktop/tests/e2e/community-rail.spec.ts:50-180]()

---

# Page: Messaging & Channel UI

# Messaging & Channel UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/buzz-acp/src/prompt_framing.rs](crates/buzz-acp/src/prompt_framing.rs)
- [desktop/src-tauri/src/commands/media.rs](desktop/src-tauri/src/commands/media.rs)
- [desktop/src-tauri/src/commands/media_download.rs](desktop/src-tauri/src/commands/media_download.rs)
- [desktop/src-tauri/src/commands/mod.rs](desktop/src-tauri/src/commands/mod.rs)
- [desktop/src/app/useSettingsShortcuts.ts](desktop/src/app/useSettingsShortcuts.ts)
- [desktop/src/features/channels/lib/channelDescription.test.mjs](desktop/src/features/channels/lib/channelDescription.test.mjs)
- [desktop/src/features/channels/lib/channelDescription.ts](desktop/src/features/channels/lib/channelDescription.ts)
- [desktop/src/features/channels/ui/ChannelManagementSheetRows.test.mjs](desktop/src/features/channels/ui/ChannelManagementSheetRows.test.mjs)
- [desktop/src/features/channels/ui/ChannelPane.helpers.test.mjs](desktop/src/features/channels/ui/ChannelPane.helpers.test.mjs)
- [desktop/src/features/channels/ui/ChannelPane.helpers.ts](desktop/src/features/channels/ui/ChannelPane.helpers.ts)
- [desktop/src/features/channels/ui/ChannelPane.tsx](desktop/src/features/channels/ui/ChannelPane.tsx)
- [desktop/src/features/channels/ui/ChannelPane.types.ts](desktop/src/features/channels/ui/ChannelPane.types.ts)
- [desktop/src/features/channels/ui/ChannelScreen.tsx](desktop/src/features/channels/ui/ChannelScreen.tsx)
- [desktop/src/features/channels/useChannelPaneHandlers.ts](desktop/src/features/channels/useChannelPaneHandlers.ts)
- [desktop/src/features/custom-emoji/ui/EmojiPicker.tsx](desktop/src/features/custom-emoji/ui/EmojiPicker.tsx)
- [desktop/src/features/custom-emoji/ui/emojiMartPrewarm.test.mjs](desktop/src/features/custom-emoji/ui/emojiMartPrewarm.test.mjs)
- [desktop/src/features/custom-emoji/ui/emojiMartPrewarm.ts](desktop/src/features/custom-emoji/ui/emojiMartPrewarm.ts)
- [desktop/src/features/messages/hooks.ts](desktop/src/features/messages/hooks.ts)
- [desktop/src/features/messages/lib/autoPinMentionedAgentsPreference.test.mjs](desktop/src/features/messages/lib/autoPinMentionedAgentsPreference.test.mjs)
- [desktop/src/features/messages/lib/autoPinMentionedAgentsPreference.ts](desktop/src/features/messages/lib/autoPinMentionedAgentsPreference.ts)
- [desktop/src/features/messages/lib/channelLink.test.mjs](desktop/src/features/messages/lib/channelLink.test.mjs)
- [desktop/src/features/messages/lib/channelLink.ts](desktop/src/features/messages/lib/channelLink.ts)
- [desktop/src/features/messages/lib/channelWindowReconciliation.ts](desktop/src/features/messages/lib/channelWindowReconciliation.ts)
- [desktop/src/features/messages/lib/channelWindowResponse.test.mjs](desktop/src/features/messages/lib/channelWindowResponse.test.mjs)
- [desktop/src/features/messages/lib/channelWindowResponse.ts](desktop/src/features/messages/lib/channelWindowResponse.ts)
- [desktop/src/features/messages/lib/channelWindowStore.test.mjs](desktop/src/features/messages/lib/channelWindowStore.test.mjs)
- [desktop/src/features/messages/lib/channelWindowStore.ts](desktop/src/features/messages/lib/channelWindowStore.ts)
- [desktop/src/features/messages/lib/composerMessageLinkNode.test.mjs](desktop/src/features/messages/lib/composerMessageLinkNode.test.mjs)
- [desktop/src/features/messages/lib/composerMessageLinkNode.ts](desktop/src/features/messages/lib/composerMessageLinkNode.ts)
- [desktop/src/features/messages/lib/formatTimelineMessages.ts](desktop/src/features/messages/lib/formatTimelineMessages.ts)
- [desktop/src/features/messages/lib/messageLink.test.mjs](desktop/src/features/messages/lib/messageLink.test.mjs)
- [desktop/src/features/messages/lib/messageLink.ts](desktop/src/features/messages/lib/messageLink.ts)
- [desktop/src/features/messages/lib/messageMerge.ts](desktop/src/features/messages/lib/messageMerge.ts)
- [desktop/src/features/messages/lib/pageOlderMessages.ts](desktop/src/features/messages/lib/pageOlderMessages.ts)
- [desktop/src/features/messages/lib/persistentAgentAudience.test.mjs](desktop/src/features/messages/lib/persistentAgentAudience.test.mjs)
- [desktop/src/features/messages/lib/persistentAgentAudience.ts](desktop/src/features/messages/lib/persistentAgentAudience.ts)
- [desktop/src/features/messages/lib/projectChannelWindow.test.mjs](desktop/src/features/messages/lib/projectChannelWindow.test.mjs)
- [desktop/src/features/messages/lib/projectChannelWindow.ts](desktop/src/features/messages/lib/projectChannelWindow.ts)
- [desktop/src/features/messages/lib/remarkChannelDeepLinks.test.mjs](desktop/src/features/messages/lib/remarkChannelDeepLinks.test.mjs)
- [desktop/src/features/messages/lib/remarkChannelDeepLinks.ts](desktop/src/features/messages/lib/remarkChannelDeepLinks.ts)
- [desktop/src/features/messages/lib/remarkMessageLinks.ts](desktop/src/features/messages/lib/remarkMessageLinks.ts)
- [desktop/src/features/messages/lib/rowHeightEstimate.test.mjs](desktop/src/features/messages/lib/rowHeightEstimate.test.mjs)
- [desktop/src/features/messages/lib/rowHeightEstimate.ts](desktop/src/features/messages/lib/rowHeightEstimate.ts)
- [desktop/src/features/messages/lib/threadPanel.test.mjs](desktop/src/features/messages/lib/threadPanel.test.mjs)
- [desktop/src/features/messages/lib/threadPanel.ts](desktop/src/features/messages/lib/threadPanel.ts)
- [desktop/src/features/messages/lib/threadTreeLayout.test.mjs](desktop/src/features/messages/lib/threadTreeLayout.test.mjs)
- [desktop/src/features/messages/lib/threadTreeLayout.ts](desktop/src/features/messages/lib/threadTreeLayout.ts)
- [desktop/src/features/messages/lib/timelineLoadingState.test.mjs](desktop/src/features/messages/lib/timelineLoadingState.test.mjs)
- [desktop/src/features/messages/lib/timelineLoadingState.ts](desktop/src/features/messages/lib/timelineLoadingState.ts)
- [desktop/src/features/messages/lib/timelineSnapshot.test.mjs](desktop/src/features/messages/lib/timelineSnapshot.test.mjs)
- [desktop/src/features/messages/lib/timelineSnapshot.ts](desktop/src/features/messages/lib/timelineSnapshot.ts)
- [desktop/src/features/messages/lib/useAttachmentEditing.ts](desktop/src/features/messages/lib/useAttachmentEditing.ts)
- [desktop/src/features/messages/lib/useDrafts.test.mjs](desktop/src/features/messages/lib/useDrafts.test.mjs)
- [desktop/src/features/messages/lib/useDrafts.ts](desktop/src/features/messages/lib/useDrafts.ts)
- [desktop/src/features/messages/lib/useMediaUpload.ts](desktop/src/features/messages/lib/useMediaUpload.ts)
- [desktop/src/features/messages/lib/useRichTextEditor.ts](desktop/src/features/messages/lib/useRichTextEditor.ts)
- [desktop/src/features/messages/lib/videoReviewContext.test.mjs](desktop/src/features/messages/lib/videoReviewContext.test.mjs)
- [desktop/src/features/messages/lib/videoReviewContext.ts](desktop/src/features/messages/lib/videoReviewContext.ts)
- [desktop/src/features/messages/lib/virtualizedTimelineItems.test.mjs](desktop/src/features/messages/lib/virtualizedTimelineItems.test.mjs)
- [desktop/src/features/messages/lib/virtualizedTimelineItems.ts](desktop/src/features/messages/lib/virtualizedTimelineItems.ts)
- [desktop/src/features/messages/types.ts](desktop/src/features/messages/types.ts)
- [desktop/src/features/messages/ui/ChannelIntroBlock.test.mjs](desktop/src/features/messages/ui/ChannelIntroBlock.test.mjs)
- [desktop/src/features/messages/ui/ChannelIntroBlock.tsx](desktop/src/features/messages/ui/ChannelIntroBlock.tsx)
- [desktop/src/features/messages/ui/ComposerAttachments.tsx](desktop/src/features/messages/ui/ComposerAttachments.tsx)
- [desktop/src/features/messages/ui/ComposerEmojiPicker.tsx](desktop/src/features/messages/ui/ComposerEmojiPicker.tsx)
- [desktop/src/features/messages/ui/ComposerImageEditor.tsx](desktop/src/features/messages/ui/ComposerImageEditor.tsx)
- [desktop/src/features/messages/ui/DayDivider.tsx](desktop/src/features/messages/ui/DayDivider.tsx)
- [desktop/src/features/messages/ui/DraftsPanel.tsx](desktop/src/features/messages/ui/DraftsPanel.tsx)
- [desktop/src/features/messages/ui/DraftsPanelPredicate.test.mjs](desktop/src/features/messages/ui/DraftsPanelPredicate.test.mjs)
- [desktop/src/features/messages/ui/MessageActionBar.tsx](desktop/src/features/messages/ui/MessageActionBar.tsx)
- [desktop/src/features/messages/ui/MessageComposer.tsx](desktop/src/features/messages/ui/MessageComposer.tsx)
- [desktop/src/features/messages/ui/MessageComposerDraftImagePersist.test.mjs](desktop/src/features/messages/ui/MessageComposerDraftImagePersist.test.mjs)
- [desktop/src/features/messages/ui/MessageComposerDraftPredicate.test.mjs](desktop/src/features/messages/ui/MessageComposerDraftPredicate.test.mjs)
- [desktop/src/features/messages/ui/MessageComposerToolbar.tsx](desktop/src/features/messages/ui/MessageComposerToolbar.tsx)
- [desktop/src/features/messages/ui/MessageReactions.tsx](desktop/src/features/messages/ui/MessageReactions.tsx)
- [desktop/src/features/messages/ui/MessageRow.tsx](desktop/src/features/messages/ui/MessageRow.tsx)
- [desktop/src/features/messages/ui/MessageThreadPanel.tsx](desktop/src/features/messages/ui/MessageThreadPanel.tsx)
- [desktop/src/features/messages/ui/MessageThreadSummaryRow.tsx](desktop/src/features/messages/ui/MessageThreadSummaryRow.tsx)
- [desktop/src/features/messages/ui/MessageTimeline.tsx](desktop/src/features/messages/ui/MessageTimeline.tsx)
- [desktop/src/features/messages/ui/SentFromThreadLine.tsx](desktop/src/features/messages/ui/SentFromThreadLine.tsx)
- [desktop/src/features/messages/ui/SystemMessageRow.tsx](desktop/src/features/messages/ui/SystemMessageRow.tsx)
- [desktop/src/features/messages/ui/TimelineMessageList.tsx](desktop/src/features/messages/ui/TimelineMessageList.tsx)
- [desktop/src/features/messages/ui/draftSubmitKey.ts](desktop/src/features/messages/ui/draftSubmitKey.ts)
- [desktop/src/features/messages/ui/persistentAgentAudienceHosts.test.mjs](desktop/src/features/messages/ui/persistentAgentAudienceHosts.test.mjs)
- [desktop/src/features/messages/ui/useAnchoredScroll.lifecycle.test.mjs](desktop/src/features/messages/ui/useAnchoredScroll.lifecycle.test.mjs)
- [desktop/src/features/messages/ui/useAnchoredScroll.ts](desktop/src/features/messages/ui/useAnchoredScroll.ts)
- [desktop/src/features/messages/ui/useDraftPersistSnapshot.ts](desktop/src/features/messages/ui/useDraftPersistSnapshot.ts)
- [desktop/src/features/messages/ui/useMentionSendFlow.ts](desktop/src/features/messages/ui/useMentionSendFlow.ts)
- [desktop/src/features/messages/ui/useSettleGatedPrependMessages.ts](desktop/src/features/messages/ui/useSettleGatedPrependMessages.ts)
- [desktop/src/features/messages/ui/useUpwardPaginationWheel.ts](desktop/src/features/messages/ui/useUpwardPaginationWheel.ts)
- [desktop/src/features/messages/ui/useVirtualizedBottomSettle.test.mjs](desktop/src/features/messages/ui/useVirtualizedBottomSettle.test.mjs)
- [desktop/src/features/messages/ui/useVirtualizedBottomSettle.ts](desktop/src/features/messages/ui/useVirtualizedBottomSettle.ts)
- [desktop/src/features/messages/ui/virtuaWheelModePatch.test.mjs](desktop/src/features/messages/ui/virtuaWheelModePatch.test.mjs)
- [desktop/src/features/sidebar/ui/SidebarDnd.tsx](desktop/src/features/sidebar/ui/SidebarDnd.tsx)
- [desktop/src/features/sidebar/ui/sidebarSectionStyles.ts](desktop/src/features/sidebar/ui/sidebarSectionStyles.ts)
- [desktop/src/shared/api/relayClient.ts](desktop/src/shared/api/relayClient.ts)
- [desktop/src/shared/api/tauriMedia.ts](desktop/src/shared/api/tauriMedia.ts)
- [desktop/src/shared/lib/rehypeImageGallery.ts](desktop/src/shared/lib/rehypeImageGallery.ts)
- [desktop/src/shared/lib/videoPlaybackSpeedPreference.test.mjs](desktop/src/shared/lib/videoPlaybackSpeedPreference.test.mjs)
- [desktop/src/shared/lib/videoPlaybackSpeedPreference.ts](desktop/src/shared/lib/videoPlaybackSpeedPreference.ts)
- [desktop/src/shared/styles/globals.css](desktop/src/shared/styles/globals.css)
- [desktop/src/shared/styles/globals/composer.css](desktop/src/shared/styles/globals/composer.css)
- [desktop/src/shared/styles/globals/markdown.css](desktop/src/shared/styles/globals/markdown.css)
- [desktop/src/shared/styles/globals/video-review.css](desktop/src/shared/styles/globals/video-review.css)
- [desktop/src/shared/ui/VideoPlayer.tsx](desktop/src/shared/ui/VideoPlayer.tsx)
- [desktop/src/shared/ui/VideoReviewNavigation.tsx](desktop/src/shared/ui/VideoReviewNavigation.tsx)
- [desktop/src/shared/ui/VideoReviewPosterPreview.tsx](desktop/src/shared/ui/VideoReviewPosterPreview.tsx)
- [desktop/src/shared/ui/VideoReviewTimecodeButton.tsx](desktop/src/shared/ui/VideoReviewTimecodeButton.tsx)
- [desktop/src/shared/ui/attachment.tsx](desktop/src/shared/ui/attachment.tsx)
- [desktop/src/shared/ui/compact-link-preview-attachment.tsx](desktop/src/shared/ui/compact-link-preview-attachment.tsx)
- [desktop/src/shared/ui/markdown.test.mjs](desktop/src/shared/ui/markdown.test.mjs)
- [desktop/src/shared/ui/markdown.tsx](desktop/src/shared/ui/markdown.tsx)
- [desktop/src/shared/ui/markdown/BuzzLinkChip.tsx](desktop/src/shared/ui/markdown/BuzzLinkChip.tsx)
- [desktop/src/shared/ui/markdown/ChannelDeepLink.tsx](desktop/src/shared/ui/markdown/ChannelDeepLink.tsx)
- [desktop/src/shared/ui/markdown/CodeBlock.tsx](desktop/src/shared/ui/markdown/CodeBlock.tsx)
- [desktop/src/shared/ui/markdown/FileCard.tsx](desktop/src/shared/ui/markdown/FileCard.tsx)
- [desktop/src/shared/ui/markdown/MessageLinkPill.tsx](desktop/src/shared/ui/markdown/MessageLinkPill.tsx)
- [desktop/src/shared/ui/markdown/types.ts](desktop/src/shared/ui/markdown/types.ts)
- [desktop/src/shared/ui/markdown/useInlineTooltipPosition.test.mjs](desktop/src/shared/ui/markdown/useInlineTooltipPosition.test.mjs)
- [desktop/src/shared/ui/markdown/useInlineTooltipPosition.ts](desktop/src/shared/ui/markdown/useInlineTooltipPosition.ts)
- [desktop/src/shared/ui/markdown/utils.ts](desktop/src/shared/ui/markdown/utils.ts)
- [desktop/src/shared/ui/markdownUtils.ts](desktop/src/shared/ui/markdownUtils.ts)
- [desktop/src/shared/ui/mentionChip.ts](desktop/src/shared/ui/mentionChip.ts)
- [desktop/src/shared/ui/smoothCorners.test.mjs](desktop/src/shared/ui/smoothCorners.test.mjs)
- [desktop/src/shared/ui/smoothCorners.ts](desktop/src/shared/ui/smoothCorners.ts)
- [desktop/src/shared/ui/videoReviewTimecode.test.mjs](desktop/src/shared/ui/videoReviewTimecode.test.mjs)
- [desktop/src/shared/ui/videoReviewTimecode.ts](desktop/src/shared/ui/videoReviewTimecode.ts)
- [desktop/tests/e2e/channel-composer-overflow.spec.ts](desktop/tests/e2e/channel-composer-overflow.spec.ts)
- [desktop/tests/e2e/composer-image-draw.spec.ts](desktop/tests/e2e/composer-image-draw.spec.ts)
- [desktop/tests/e2e/composer-tooltip-dismiss.spec.ts](desktop/tests/e2e/composer-tooltip-dismiss.spec.ts)
- [desktop/tests/e2e/custom-emoji.spec.ts](desktop/tests/e2e/custom-emoji.spec.ts)
- [desktop/tests/e2e/drafts-screenshots.spec.ts](desktop/tests/e2e/drafts-screenshots.spec.ts)
- [desktop/tests/e2e/file-attachment.spec.ts](desktop/tests/e2e/file-attachment.spec.ts)
- [desktop/tests/e2e/message-copy-link.spec.ts](desktop/tests/e2e/message-copy-link.spec.ts)
- [desktop/tests/e2e/messaging.spec.ts](desktop/tests/e2e/messaging.spec.ts)
- [desktop/tests/e2e/navigation.spec.ts](desktop/tests/e2e/navigation.spec.ts)
- [desktop/tests/e2e/persistent-agent-audience.spec.ts](desktop/tests/e2e/persistent-agent-audience.spec.ts)
- [desktop/tests/e2e/reaction-order.spec.ts](desktop/tests/e2e/reaction-order.spec.ts)
- [desktop/tests/e2e/scroll-history.spec.ts](desktop/tests/e2e/scroll-history.spec.ts)
- [desktop/tests/e2e/spoiler.spec.ts](desktop/tests/e2e/spoiler.spec.ts)
- [desktop/tests/e2e/thread-reply-anchor-roleplay.spec.ts](desktop/tests/e2e/thread-reply-anchor-roleplay.spec.ts)
- [desktop/tests/e2e/timeline-no-shift.spec.ts](desktop/tests/e2e/timeline-no-shift.spec.ts)
- [desktop/tests/e2e/video-attachment.spec.ts](desktop/tests/e2e/video-attachment.spec.ts)
- [desktop/tests/e2e/virtualization.spec.ts](desktop/tests/e2e/virtualization.spec.ts)
- [desktop/tests/fixtures/github-pr-5629-og.png](desktop/tests/fixtures/github-pr-5629-og.png)
- [patches/virtua@0.49.3.patch](patches/virtua@0.49.3.patch)

</details>



The Messaging & Channel UI is the primary surface for interaction within the Buzz desktop application. It manages the presentation of message streams, real-time composition, threaded conversations, and complex media rendering. The system is built for high performance using virtualization and an anchored scroll system to handle large message histories without layout shifts.

## Channel Layout & Coordination

The `ChannelScreen` acts as the top-level container for channel views, coordinating between the main message timeline and auxiliary panels like the `MessageThreadPanel` or `MembersSidebar`.

### Key Components
*   **`ChannelScreen`**: The root authenticated view for a channel. It manages the state for threads, profiles, and forum posts [desktop/src/features/channels/ui/ChannelScreen.tsx:90-103](). It utilizes `useChannelPanelHistoryState` to track panel visibility and thread selection across navigation [desktop/src/features/channels/ui/ChannelScreen.tsx:126-144]().
*   **`ChannelPane`**: A memoized layout component that arranges the `MessageTimeline`, `MessageComposer`, and right-side panels [desktop/src/features/channels/ui/ChannelPane.tsx:78-172](). It handles complex conditional rendering for non-member views, huddle transcripts, and welcome experiences [desktop/src/features/channels/ui/ChannelPane.tsx:364-375]().
*   **`RightAuxiliaryPane`**: Manages the visibility of the Thread Panel, Profile Panel, or Member List based on application state [desktop/src/features/channels/ui/RightAuxiliaryPane.tsx:1-10]().
*   **`ThreadPanelSurface`**: Provides the layout context for threaded replies, supporting both standalone and focus modes [desktop/src/features/channels/ui/ThreadPanelSurface.tsx:34-36]().

### UI State Flow
The following diagram illustrates how a user interaction in the `ChannelPane` flows through the system to update the UI, mapping natural language concepts to code entities.

**Interaction to Code Entity Map**
```mermaid
graph TD
    User["User Interaction"] --> CP["ChannelPane [desktop/src/features/channels/ui/ChannelPane.tsx]"]
    CP -->|onSendMessage| MSM["useSendMessageMutation [desktop/src/features/messages/hooks.ts:42-42]"]
    MSM -->|invoke| Tauri["tauri::send_channel_message [desktop/src/shared/api/tauri.ts]"]
    Tauri -->|Event| Relay["buzz-relay"]
    Relay -->|Live Event| US["useChannelSubscription [desktop/src/features/messages/hooks.ts:38-38]"]
    US -->|Update Cache| CWS["ChannelWindowStore [desktop/src/features/messages/lib/channelWindowStore.ts]"]
    CWS -->|Re-render| MT["MessageTimeline [desktop/src/features/messages/ui/MessageTimeline.tsx]"]
```
Sources: [desktop/src/features/channels/ui/ChannelPane.tsx:149-152](), [desktop/src/features/messages/hooks.ts:42-42](), [desktop/src/features/channels/ui/ChannelScreen.tsx:126-144](), [desktop/src/features/messages/hooks.ts:38-38]()

---

## Message Timeline & Virtualization

The `MessageTimeline` renders the list of messages using a virtualized list to maintain performance even with thousands of events.

### Virtualization with `virtua`
The system uses the `virtua` library (specifically `VList`) to manage the DOM nodes for messages [desktop/src/features/messages/ui/TimelineMessageList.tsx:2-3](). 

*   **`TimelineMessageList`**: Transforms raw `TimelineMessage` arrays into `TimelineItems` (which include day headings and unread dividers) and passes them to the virtualizer [desktop/src/features/messages/ui/TimelineMessageList.tsx:127-173]().
*   **Row Height Estimation**: Since messages have variable heights (Markdown, images, etc.), the system uses `estimateVirtualizedTimelineItemHeight` to provide initial estimates to the virtualizer [desktop/src/features/messages/lib/virtualizedTimelineItems.ts:16-19]().
*   **Timeline Snapshots**: To prevent blocking the main thread on channel entry, the timeline uses a deferred rendering strategy via `TimelineSnapshot` [desktop/src/features/messages/ui/MessageTimeline.tsx:136-156]().

### Anchored Scroll System
To prevent the "jumping" effect when new messages are prepended (scrollback) or appended (live messages), Buzz uses a custom `useAnchoredScroll` hook.

*   **Scroll Anchoring**: When history is prepended, the scroll position is adjusted to maintain the relative position of the previously visible messages [desktop/src/features/messages/ui/useAnchoredScroll.ts:1-50]().
*   **`settleAtBottom`**: A specialized function in `TimelineVirtualizerApi` that ensures the view stays latched to the bottom when new messages arrive if the user is already at the bottom [desktop/src/features/messages/ui/TimelineMessageList.tsx:37-45]().

Sources: [desktop/src/features/messages/ui/MessageTimeline.tsx:26-26](), [desktop/src/features/messages/ui/TimelineMessageList.tsx:127-173](), [desktop/src/features/messages/lib/virtualizedTimelineItems.ts:14-19](), [desktop/src/features/messages/ui/TimelineMessageList.tsx:37-45]()

---

## Message Composition (Tiptap)

The `MessageComposer` is built on the Tiptap rich-text framework, supporting Markdown, mentions, and media attachments.

### Implementation Details
*   **Rich Text Editor**: Uses `useRichTextEditor` to initialize the Tiptap instance with custom extensions for mentions, custom emojis, and code blocks [desktop/src/features/messages/lib/useRichTextEditor.ts:151-166]().
*   **Mentions**: The `useMentions` hook and `MentionAutocomplete` component provide a popover for selecting users [desktop/src/features/messages/ui/MessageComposer.tsx:30-30](), [desktop/src/features/messages/ui/MessageComposer.tsx:46-47]().
*   **Drafts**: The `useDrafts` hook persists unsent content to the local SQLite database, keyed by `draftKey` [desktop/src/features/messages/lib/useDrafts.ts:8-8]().
*   **Attachments**: Integrated with `useMediaUpload` and `useBackgroundMediaUpload` to handle drag-and-drop and background processing [desktop/src/features/messages/ui/MessageComposer.tsx:21-27]().

### Send Pipeline
1.  **Capture Context**: `onCaptureSendContext` records the current thread/parent ID synchronously before async operations [desktop/src/features/messages/ui/MessageComposer.tsx:87-87]().
2.  **NIP-92 Imeta**: Media tags are extracted using `findSpoileredImetaMediaUrls` and merged into the Nostr event tags [desktop/src/features/messages/lib/imetaMediaMarkdown.ts:16-20]().
3.  **Optimistic UI**: The `useSendMessageMutation` generates a temporary event ID to show the message in the timeline immediately while the backend processes the send [desktop/src/features/messages/hooks.ts:42-42]().

Sources: [desktop/src/features/messages/ui/MessageComposer.tsx:104-160](), [desktop/src/features/messages/lib/useRichTextEditor.ts:3-87](), [desktop/src/features/messages/lib/useDrafts.ts:8-8](), [desktop/src/features/messages/lib/imetaMediaMarkdown.ts:16-20](), [desktop/src/features/messages/hooks.ts:42-42]()

---

## Threaded Replies

Buzz supports deep threading with a visual "rail" system to show parent-child relationships.

### Thread Tree Layout
The visual representation of threads is calculated in `threadTreeLayout.ts`.
*   **Indentation**: Each reply is indented based on its depth using `getThreadReplyIndentRem` [desktop/src/features/messages/lib/threadTreeLayout.ts:27-27]().
*   **Connectors**: SVG paths (connectors) are drawn between parent and child messages using `getThreadReplyConnectorLayout` [desktop/src/features/messages/lib/threadTreeLayout.ts:26-26]().

### Thread Panel
When a user clicks a thread summary or reply, the `MessageThreadPanel` opens in the auxiliary pane.
*   **Context Isolation**: The thread panel maintains its own `MessageComposer` and its own list of `threadReplies` [desktop/src/features/messages/ui/MessageThreadPanel.tsx:54-139]().
*   **Summary Rows**: In the main timeline, multiple replies are collapsed into a `MessageThreadSummaryRow` showing participant avatars [desktop/src/features/messages/ui/MessageThreadSummaryRow.tsx:1-40]().

Sources: [desktop/src/features/messages/ui/MessageRow.tsx:22-30](), [desktop/src/features/messages/ui/MessageThreadPanel.tsx:144-185](), [desktop/src/features/messages/lib/threadTreeLayout.ts:26-27](), [desktop/src/features/messages/ui/MessageThreadSummaryRow.tsx:1-40]()

---

## Markdown & Media Rendering

The `Markdown` component renders Nostr content using a customized `react-markdown` pipeline.

### Renderer Features
*   **Custom Components**: Overrides default HTML tags with custom UI components like `MarkdownCodeBlock`, `MessageLinkPill`, and `ProgressiveImage` [desktop/src/shared/ui/markdown.tsx:51-53](), [desktop/src/shared/ui/markdown.tsx:112-114]().
*   **Link Previews**: `LinkPreviewList` renders OpenGraph data for URLs fetched via `useComposerLinkPreviews` [desktop/src/shared/ui/markdown.tsx:26-26](), [desktop/src/features/messages/ui/MessageComposer.tsx:113-117]().
*   **Spoilers**: Inline and block spoilers are supported via `SpoilerInline` [desktop/src/shared/ui/markdown.tsx:123-123]().

### Image Lightbox
Images in the timeline can be expanded into a full-screen lightbox.
*   **`imageLightbox`**: Manages the zoom, pan, and gallery navigation logic [desktop/src/shared/ui/markdown/imageLightbox.ts:71-110]().
*   **Smooth Transitions**: Uses `motion` for layout projections, allowing an image to "grow" from its position in the timeline into the lightbox [desktop/src/shared/ui/markdown.tsx:5-5]().

**Markdown Rendering Logic**
```mermaid
graph LR
    Raw["Raw Content (Nostr Event)"] --> P["Remark Parser"]
    P --> T["Tiptap Schema / Markdown AST"]
    T --> Comp["Markdown Component [desktop/src/shared/ui/markdown.tsx]"]
    Comp --> Img["ProgressiveImage [desktop/src/shared/ui/markdown/ProgressiveImage.tsx]"]
    Comp --> Code["MarkdownCodeBlock [desktop/src/shared/ui/markdown/CodeBlock.tsx]"]
    Comp --> Link["MessageLinkPill [desktop/src/shared/ui/markdown/MessageLinkPill.tsx]"]
    Img --> LB["ImageLightbox [desktop/src/shared/ui/markdown/imageLightbox.ts]"]
```
Sources: [desktop/src/shared/ui/markdown.tsx:1-192](), [desktop/src/shared/ui/markdown/imageLightbox.ts:71-110](), [desktop/src/shared/ui/markdown.tsx:26-26](), [desktop/src/features/messages/ui/MessageComposer.tsx:113-117](), [desktop/src/shared/ui/markdown.tsx:123-123]()

---

# Page: Channel Management & Members

# Channel Management & Members

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/scripts/check-pubkey-truncation.mjs](desktop/scripts/check-pubkey-truncation.mjs)
- [desktop/src-tauri/src/commands/agent_discovery/relay_directory.rs](desktop/src-tauri/src/commands/agent_discovery/relay_directory.rs)
- [desktop/src-tauri/src/commands/relay_members.rs](desktop/src-tauri/src/commands/relay_members.rs)
- [desktop/src/app/AppHuddleBar.tsx](desktop/src/app/AppHuddleBar.tsx)
- [desktop/src/app/AppProfilePanelProvider.tsx](desktop/src/app/AppProfilePanelProvider.tsx)
- [desktop/src/features/agents/lib/agentAutocompleteEligibility.test.mjs](desktop/src/features/agents/lib/agentAutocompleteEligibility.test.mjs)
- [desktop/src/features/agents/lib/agentAutocompleteEligibility.ts](desktop/src/features/agents/lib/agentAutocompleteEligibility.ts)
- [desktop/src/features/agents/openCreateAgentEvent.ts](desktop/src/features/agents/openCreateAgentEvent.ts)
- [desktop/src/features/channels/hooks.ts](desktop/src/features/channels/hooks.ts)
- [desktop/src/features/channels/ui/ChannelBrowserDialog.tsx](desktop/src/features/channels/ui/ChannelBrowserDialog.tsx)
- [desktop/src/features/channels/ui/ChannelManagementSheet.tsx](desktop/src/features/channels/ui/ChannelManagementSheet.tsx)
- [desktop/src/features/channels/ui/MembersSidebar.tsx](desktop/src/features/channels/ui/MembersSidebar.tsx)
- [desktop/src/features/channels/ui/MembersSidebarMemberCard.tsx](desktop/src/features/channels/ui/MembersSidebarMemberCard.tsx)
- [desktop/src/features/community-members/ui/AddMemberDialog.tsx](desktop/src/features/community-members/ui/AddMemberDialog.tsx)
- [desktop/src/features/community-members/ui/CommunityInviteDialog.tsx](desktop/src/features/community-members/ui/CommunityInviteDialog.tsx)
- [desktop/src/features/community-members/ui/CommunityMembersSettingsCard.tsx](desktop/src/features/community-members/ui/CommunityMembersSettingsCard.tsx)
- [desktop/src/features/community-members/ui/InviteLinkSection.tsx](desktop/src/features/community-members/ui/InviteLinkSection.tsx)
- [desktop/src/features/forum/ui/ForumComposer.lifecycle.test.mjs](desktop/src/features/forum/ui/ForumComposer.lifecycle.test.mjs)
- [desktop/src/features/forum/ui/ForumComposer.tsx](desktop/src/features/forum/ui/ForumComposer.tsx)
- [desktop/src/features/forum/ui/ForumComposer.types.ts](desktop/src/features/forum/ui/ForumComposer.types.ts)
- [desktop/src/features/forum/ui/ForumComposerCompactLayout.tsx](desktop/src/features/forum/ui/ForumComposerCompactLayout.tsx)
- [desktop/src/features/forum/ui/ForumPostCard.tsx](desktop/src/features/forum/ui/ForumPostCard.tsx)
- [desktop/src/features/forum/ui/ForumThreadPanel.tsx](desktop/src/features/forum/ui/ForumThreadPanel.tsx)
- [desktop/src/features/forum/ui/ForumView.tsx](desktop/src/features/forum/ui/ForumView.tsx)
- [desktop/src/features/forum/ui/useCompactComposerInteractions.ts](desktop/src/features/forum/ui/useCompactComposerInteractions.ts)
- [desktop/src/features/forum/ui/useForumDraftRecovery.ts](desktop/src/features/forum/ui/useForumDraftRecovery.ts)
- [desktop/src/features/forum/ui/useForumMentionPreparation.ts](desktop/src/features/forum/ui/useForumMentionPreparation.ts)
- [desktop/src/features/home/ui/FeedSection.tsx](desktop/src/features/home/ui/FeedSection.tsx)
- [desktop/src/features/home/ui/RecentNotesSection.tsx](desktop/src/features/home/ui/RecentNotesSection.tsx)
- [desktop/src/features/messages/lib/agentMentionRevalidation.test.mjs](desktop/src/features/messages/lib/agentMentionRevalidation.test.mjs)
- [desktop/src/features/messages/lib/agentMentionRevalidation.ts](desktop/src/features/messages/lib/agentMentionRevalidation.ts)
- [desktop/src/features/messages/lib/extractMentionPubkeys.ts](desktop/src/features/messages/lib/extractMentionPubkeys.ts)
- [desktop/src/features/messages/lib/hasMention.ts](desktop/src/features/messages/lib/hasMention.ts)
- [desktop/src/features/messages/lib/mentionCandidates.test.mjs](desktop/src/features/messages/lib/mentionCandidates.test.mjs)
- [desktop/src/features/messages/lib/mentionCandidates.ts](desktop/src/features/messages/lib/mentionCandidates.ts)
- [desktop/src/features/messages/lib/mentionHighlightExtension.test.mjs](desktop/src/features/messages/lib/mentionHighlightExtension.test.mjs)
- [desktop/src/features/messages/lib/mentionHighlightExtension.ts](desktop/src/features/messages/lib/mentionHighlightExtension.ts)
- [desktop/src/features/messages/lib/mentionRanking.test.mjs](desktop/src/features/messages/lib/mentionRanking.test.mjs)
- [desktop/src/features/messages/lib/mentionRanking.ts](desktop/src/features/messages/lib/mentionRanking.ts)
- [desktop/src/features/messages/lib/orderMentionPubkeys.test.mjs](desktop/src/features/messages/lib/orderMentionPubkeys.test.mjs)
- [desktop/src/features/messages/lib/orderMentionPubkeys.ts](desktop/src/features/messages/lib/orderMentionPubkeys.ts)
- [desktop/src/features/messages/lib/useChannelLinks.test.mjs](desktop/src/features/messages/lib/useChannelLinks.test.mjs)
- [desktop/src/features/messages/lib/useChannelLinks.ts](desktop/src/features/messages/lib/useChannelLinks.ts)
- [desktop/src/features/messages/lib/useEmojiAutocomplete.ts](desktop/src/features/messages/lib/useEmojiAutocomplete.ts)
- [desktop/src/features/messages/lib/useMentions.test.mjs](desktop/src/features/messages/lib/useMentions.test.mjs)
- [desktop/src/features/messages/lib/useMentions.ts](desktop/src/features/messages/lib/useMentions.ts)
- [desktop/src/features/messages/ui/ChannelAutocomplete.tsx](desktop/src/features/messages/ui/ChannelAutocomplete.tsx)
- [desktop/src/features/messages/ui/DirectMessageIntroAvatarStack.tsx](desktop/src/features/messages/ui/DirectMessageIntroAvatarStack.tsx)
- [desktop/src/features/messages/ui/EmojiAutocomplete.tsx](desktop/src/features/messages/ui/EmojiAutocomplete.tsx)
- [desktop/src/features/messages/ui/MentionAutocomplete.tsx](desktop/src/features/messages/ui/MentionAutocomplete.tsx)
- [desktop/src/features/messages/ui/NonMemberMentionDialog.tsx](desktop/src/features/messages/ui/NonMemberMentionDialog.tsx)
- [desktop/src/features/profile/ui/SelectedRecipientChip.tsx](desktop/src/features/profile/ui/SelectedRecipientChip.tsx)
- [desktop/src/features/profile/ui/UserProfileAgentManagementRows.tsx](desktop/src/features/profile/ui/UserProfileAgentManagementRows.tsx)
- [desktop/src/features/profile/ui/UserProfilePanel.tsx](desktop/src/features/profile/ui/UserProfilePanel.tsx)
- [desktop/src/features/profile/ui/UserProfilePanelSections.tsx](desktop/src/features/profile/ui/UserProfilePanelSections.tsx)
- [desktop/src/features/profile/ui/UserProfilePanelTabs.tsx](desktop/src/features/profile/ui/UserProfilePanelTabs.tsx)
- [desktop/src/features/profile/ui/UserProfilePopover.tsx](desktop/src/features/profile/ui/UserProfilePopover.tsx)
- [desktop/src/features/pulse/ui/AgentActivityCard.tsx](desktop/src/features/pulse/ui/AgentActivityCard.tsx)
- [desktop/src/features/pulse/ui/NoteCard.tsx](desktop/src/features/pulse/ui/NoteCard.tsx)
- [desktop/src/features/pulse/ui/PulseView.tsx](desktop/src/features/pulse/ui/PulseView.tsx)
- [desktop/src/features/search/ui/SearchPromptPlaceholder.tsx](desktop/src/features/search/ui/SearchPromptPlaceholder.tsx)
- [desktop/src/features/sidebar/ui/CreateChannelDialog.tsx](desktop/src/features/sidebar/ui/CreateChannelDialog.tsx)
- [desktop/src/shared/api/relayMembers.test.mjs](desktop/src/shared/api/relayMembers.test.mjs)
- [desktop/src/shared/api/relayMembers.ts](desktop/src/shared/api/relayMembers.ts)
- [desktop/src/shared/lib/emojiSearch.test.mjs](desktop/src/shared/lib/emojiSearch.test.mjs)
- [desktop/src/shared/lib/emojiSearch.ts](desktop/src/shared/lib/emojiSearch.ts)
- [desktop/src/shared/lib/mentionPattern.ts](desktop/src/shared/lib/mentionPattern.ts)
- [desktop/src/shared/lib/remarkChannelLinks.ts](desktop/src/shared/lib/remarkChannelLinks.ts)
- [desktop/src/shared/lib/remarkMentions.ts](desktop/src/shared/lib/remarkMentions.ts)
- [desktop/src/shared/lib/resolveMentionNames.ts](desktop/src/shared/lib/resolveMentionNames.ts)
- [desktop/src/shared/ui/alert-dialog.tsx](desktop/src/shared/ui/alert-dialog.tsx)
- [desktop/src/shared/ui/dialog.tsx](desktop/src/shared/ui/dialog.tsx)
- [desktop/tests/e2e/channel-browser.spec.ts](desktop/tests/e2e/channel-browser.spec.ts)
- [desktop/tests/e2e/channels.spec.ts](desktop/tests/e2e/channels.spec.ts)
- [desktop/tests/e2e/invite-link-copy.spec.ts](desktop/tests/e2e/invite-link-copy.spec.ts)
- [desktop/tests/e2e/invites-settings-screenshots.spec.ts](desktop/tests/e2e/invites-settings-screenshots.spec.ts)
- [desktop/tests/e2e/mentions.spec.ts](desktop/tests/e2e/mentions.spec.ts)

</details>



This page details the implementation of channel lifecycles, membership management, channel discovery, moderation, and the mention system within the Buzz desktop application. It covers the technical flow from Nostr event structures and Tauri APIs to the React UI components responsible for channel configuration, member classification, and mention revalidation.

---

## 1. Channel Lifecycle & Types

Buzz supports multiple channel types, primarily driven by NIP-29 (Groups) metadata events and custom extensions for ephemeral huddles and forums [desktop/src/features/channels/hooks.ts:74-97]().

### Channel Classification
Channels are categorized by their `channelType` and `visibility`, which are parsed from group metadata structures:

| Type | Nostr Identifier | Visibility | Description | Source Reference |
| :--- | :--- | :--- | :--- | :--- |
| **Stream** | `stream` | `open` | Publicly discoverable and joinable chat channels | `[desktop/src/features/channels/hooks.ts:75-76]()` |
| **Forum** | `forum` | `open` | Thread-centric public discussion groups | `[desktop/src/features/channels/hooks.ts:76-77]()` |
| **DM** | `dm` | `private` | Private group messages, identified by participant sets | `[desktop/src/features/channels/hooks.ts:77-78]()` |
| **Ephemeral** | `huddle` | `private` | Short-lived channels for audio/video with a time-to-live (`ttlSeconds`) tag | `[desktop/src/features/channels/ui/ChannelManagementSheet.tsx:27-28]()` |

### Data Flow: Channel Creation & Optimistic Caching
When a user instantiates a channel through the UI, `createChannel` is invoked via the Tauri IPC bridge [desktop/src/features/channels/hooks.ts:12-12](). To maintain snappy UI feedback without waiting for a round-trip relay query, the application uses `upsertCachedChannelMember` to optimistically patch the `channelsQueryKey` cache [desktop/src/features/channels/hooks.ts:56-56]() [desktop/src/features/channels/hooks.ts:179-212]().

For **Ephemeral Huddles**, the lifecycle relies on specialized event kinds:
1. **Start:** A `KIND_HUDDLE_STARTED` (48100) event is emitted to notify peers [desktop/tests/e2e/channels.spec.ts:4-5]().
2. **End:** A `KIND_HUDDLE_ENDED` (48103) event marks session termination [desktop/tests/e2e/channels.spec.ts:4-4]().

Sources: `[desktop/src/features/channels/hooks.ts:74-97]()`, `[desktop/tests/e2e/channels.spec.ts:4-7]()`, `[desktop/src/features/channels/ui/ChannelManagementSheet.tsx:27-28]()`, `[desktop/src/features/channels/hooks.ts:179-212]()`

---

## 2. Channel Management Sheet

The `ChannelManagementSheet` serves as the auxiliary panel interface for modifying channel metadata, adjusting permissions, and executing destructive actions (such as archiving or deletion) [desktop/src/features/channels/ui/ChannelManagementSheet.tsx:99-110]().

### Capability Model & Authorization
Permissions within the sheet are derived from the user's role and identity standing:
* **Management:** `canManageChannel` is evaluated by `useChannelModerationCapabilities`, which verifies if the active user holds an `owner` or `admin` role [desktop/src/features/channels/ui/ChannelManagementSheet.tsx:147-148]().
* **Deletion:** Permitted exclusively for authorized administrators via `useDeleteChannelMutation` [desktop/src/features/channels/ui/ChannelManagementSheet.tsx:18-18]().
* **Membership States:** The sheet computes `canJoin` and `canLeave` dynamically based on whether the viewer's pubkey is present in `membersQuery.data` and whether the channel is archived [desktop/src/features/channels/ui/ChannelManagementSheet.tsx:153-164]().

### Draft States & TTL Configuration
To prevent background refetches from overwriting active user edits, the component maintains isolated draft states:
* `nameDraft`, `descriptionDraft`, and `isPrivateDraft` preserve local modifications until committed via `updateChannelDetailsMutation` [desktop/src/features/channels/ui/ChannelManagementSheet.tsx:167-170]().
* For ephemeral channels, `isEphemeralDraft` and `ttlSecondsDraft` govern time-to-live expiration constraints [desktop/src/features/channels/ui/ChannelManagementSheet.tsx:171-174]().
* Archival states are toggled via `useArchiveChannelMutation` and `useUnarchiveChannelMutation` [desktop/src/features/channels/ui/ChannelManagementSheet.tsx:14-21]().

Sources: `[desktop/src/features/channels/ui/ChannelManagementSheet.tsx:99-186]`, `[desktop/src/features/channels/hooks.ts:9-26]()`

---

## 3. Channel Browser

The `ChannelBrowserDialog` provides a searchable directory for discovering and joining channels or creating new ones [desktop/src/features/channels/ui/ChannelBrowserDialog.tsx:102-111]().

* **Fuzzy Search & Scoring:** Search input is canonicalized via `canonicalChannelName` and scored using `scoreChannelMatch` to prioritize exact matches and high-relevance names [desktop/src/features/channels/ui/ChannelBrowserDialog.tsx:134-135]().
* **Tab Categorization:** Channels are filtered into discrete tabs (`all`, `joined`, `archived`) and restricted by `channelTypeFilter` (`stream` vs `forum`) [desktop/src/features/channels/ui/ChannelBrowserDialog.tsx:55-55]().
* **Integrated Creation:** When a search query yields no exact match, the view surfaces an inline creation form via `useCreateChannelForm` [desktop/src/features/channels/ui/ChannelBrowserDialog.tsx:156-163]().

Sources: `[desktop/src/features/channels/ui/ChannelBrowserDialog.tsx:102-203]`, `[desktop/tests/e2e/channels.spec.ts:12-15]()`

---

## 4. Membership & Classification

Membership is synchronized via NIP-29 event streams. The frontend processes these records into discrete categories to structure the members sidebar.

### Member Categories
The `useClassifiedMembers` hook partitions raw `ChannelMember` arrays into operational groupings [desktop/src/features/channels/ui/MembersSidebar.tsx:18-18]():
1. **People:** Standard human participant accounts [desktop/src/features/channels/ui/MembersSidebar.tsx:177-177]().
2. **Bots:** Automated actors, separated into `managedAgents` (locally executed runtimes) and `relayAgents` (discovered via relay metadata) [desktop/src/features/channels/ui/MembersSidebar.tsx:178-178]().
3. **Archived:** Former members or globally archived identities filtered through `useIsArchivedPredicate` [desktop/src/features/channels/ui/MembersSidebar.tsx:17-17]().

### Diagram: Membership Data Flow (Code Entity Space)
This diagram maps the architectural boundary from Nostr NIP-29 event stores in Rust to the React frontend classification and rendering components.

```mermaid
graph TD
    subgraph "Nostr Protocol Space"
        K39002[""kind:39002 NIP-29 Member List""]
        K0[""kind:0 Metadata & Profile Event""]
    end

    subgraph "Tauri Rust Backend"
        CmdMembers[""get_channel_members()""]
        TauriAPI[""tauri.ts Bridge Client""]
    end

    subgraph "React Frontend State & UI"
        MemQuery[""useChannelMembersQuery()""]
        HookClassified[""useClassifiedMembers.ts""]
        Sidebar[""MembersSidebar.tsx""]
        MemberCard[""MembersSidebarMemberCard.tsx""]
    end

    K39002 --> CmdMembers
    CmdMembers --> TauriAPI
    TauriAPI --> MemQuery
    MemQuery --> HookClassified
    K0 --> HookClassified
    HookClassified --> Sidebar
    Sidebar --> MemberCard
```
Sources: `[desktop/src/features/channels/ui/MembersSidebar.tsx:138-196]`, `[desktop/src/shared/api/tauri.ts:1-29]`, `[desktop/src/features/channels/lib/useClassifiedMembers.ts:1-1]()`

---

## 5. Moderation & Bot Management

Moderation actions and agent controls are encapsulated within `MembersSidebarMemberCard` and coordinated via parent hooks [desktop/src/features/channels/ui/MembersSidebarMemberCard.tsx:121-150]().

### Moderation Actions & Role Enforcement
* **Role Promotion/Demotion:** Owners and administrators can alter member roles using `changeChannelMemberRole`, which invalidates cache queries upon settlement [desktop/src/features/channels/ui/MembersSidebar.tsx:160-170]().
* **Bans & Timeouts:** Moderators can apply timed restrictions with presets ("1 hour", "24 hours", "7 days") via `onTimeout` and `onBan` [desktop/src/features/channels/ui/MembersSidebarMemberCard.tsx:89-93]().
* **Restoration:** Access is restored through `onUntimeout` and `onUnban` callbacks [desktop/src/features/channels/ui/MembersSidebarMemberCard.tsx:73-74]().

### Bot & Agent Controls
* **Activity Inspection:** Viewers who own an agent can invoke `onViewActivity` to open its execution transcript [desktop/src/features/channels/ui/MembersSidebarMemberCard.tsx:152-155]().
* **Respond-To Policies:** Agents expose configuration settings limiting responses to "Anyone", "Only me", or a specified member "Allowlist" [desktop/src/features/channels/ui/MembersSidebarMemberCard.tsx:110-119]().

Sources: `[desktop/src/features/channels/ui/MembersSidebarMemberCard.tsx:88-162]`, `[desktop/src/features/channels/ui/MembersSidebar.tsx:160-170]()`

---

## 6. Mention System & Mention Revalidation

The `useMentions` hook manages inline mention resolution, candidate ranking, and asynchronous revalidation for the message composer [desktop/src/features/messages/lib/useMentions.ts:76-81]().

### Implementation Mechanics
* **Candidate Sourcing:** Merges channel membership records (`useChannelMembersQuery`), active agent directories (`useManagedAgentsQuery`, `useRelayAgentsQuery`), and global user search results (`useInfiniteUserSearchQuery`) [desktop/src/features/messages/lib/useMentions.ts:104-121]().
* **Ranking & Filtering:** Suggestions are sorted and weighted using `rankMentionCandidates` to prioritize existing channel members and active workspace bots [desktop/src/features/messages/lib/useMentions.ts:60-60]().
* **Revalidation:** `useAgentMentionRevalidation` verifies that mentioned agents remain eligible and authorized within the current channel context [desktop/src/features/messages/lib/useMentions.ts:38-38]().

### Diagram: Mention Resolution Pipeline (Code Entity Space)
This diagram illustrates how user input flows from the editor component through mention selection hooks and query providers.

```mermaid
graph LR
    subgraph "Editor UI"
        Input[""message-composer input""]
        Autocomplete[""MentionAutocomplete.tsx""]
    end

    subgraph "Mention Hooks"
        UseMentions[""useMentions.ts""]
        Ranker[""rankMentionCandidates.ts""]
        Revalidation[""useAgentMentionRevalidation.ts""]
    end

    subgraph "API & Query Providers"
        MemQuery[""useChannelMembersQuery()""]
        AgentQuery[""useManagedAgentsQuery()""]
        RelayAgentQuery[""useRelayAgentsQuery()""]
        UserSearch[""useInfiniteUserSearchQuery()""]
    end

    Input --> UseMentions
    UseMentions --> MemQuery
    UseMentions --> AgentQuery
    UseMentions --> RelayAgentQuery
    UseMentions --> UserSearch
    MemQuery & AgentQuery & RelayAgentQuery & UserSearch --> Ranker
    Ranker --> Autocomplete
    UseMentions --> Revalidation
```
Sources: `[desktop/src/features/messages/lib/useMentions.ts:76-121]`, `[desktop/src/features/messages/ui/MentionAutocomplete.tsx:71-85]()`, `[desktop/src/features/messages/lib/useMentions.ts:38-38]()`

---

## 7. Forum Views

The application provides dedicated UI components for interacting with forum-type channels, focusing on threaded discussions.

### Forum Composer
The `ForumComposer` component is a specialized message composer tailored for forum posts and replies [desktop/src/features/forum/ui/ForumComposer.tsx:43-49](). It integrates with the mention system (`useMentions`) and channel linking (`useChannelLinks`) [desktop/src/features/forum/ui/ForumComposer.tsx:98-101]().
* **Draft Management:** Utilizes `useDrafts` and `useDraftPersistLifecycle` for saving and restoring post drafts [desktop/src/features/forum/ui/ForumComposer.tsx:7-8]().
* **Media Uploads:** Integrates `useMediaUpload` for attaching files to forum posts [desktop/src/features/forum/ui/ForumComposer.tsx:102-102]().
* **Rich Text Editing:** Leverages `useRichTextEditor` for Markdown support and other formatting features [desktop/src/features/forum/ui/ForumComposer.tsx:19-20]().

### Forum Thread Panel
The `ForumThreadPanel` displays a single forum post and its associated replies in a threaded view [desktop/src/features/forum/ui/ForumThreadPanel.tsx:145-163]().
* **Reply Rendering:** Each reply is rendered by `ReplyRow`, showing author, timestamp, and content [desktop/src/features/forum/ui/ForumThreadPanel.tsx:58-142]().
* **Mention Resolution:** Mentions within posts and replies are resolved using `resolveMentionProps` to display user-friendly names [desktop/src/features/forum/ui/ForumThreadPanel.tsx:85-87]().
* **Deletion Capabilities:** `DeleteActionMenu` is provided for authorized users to delete posts or replies [desktop/src/features/forum/ui/ForumThreadPanel.tsx:23-23]().

Sources: `[desktop/src/features/forum/ui/ForumComposer.tsx:43-166]()`, `[desktop/src/features/forum/ui/ForumThreadPanel.tsx:145-214]()`

---

# Page: Home Feed & Inbox

# Home Feed & Inbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/src-tauri/src/observed_unread.rs](desktop/src-tauri/src/observed_unread.rs)
- [desktop/src-tauri/src/unread_catch_up.rs](desktop/src-tauri/src/unread_catch_up.rs)
- [desktop/src/app/navigation/searchHitNavigation.test.mjs](desktop/src/app/navigation/searchHitNavigation.test.mjs)
- [desktop/src/app/navigation/searchHitNavigation.ts](desktop/src/app/navigation/searchHitNavigation.ts)
- [desktop/src/app/navigation/useAppNavigation.ts](desktop/src/app/navigation/useAppNavigation.ts)
- [desktop/src/app/routeTree.gen.ts](desktop/src/app/routeTree.gen.ts)
- [desktop/src/app/routes.ts](desktop/src/app/routes.ts)
- [desktop/src/app/routes/index.tsx](desktop/src/app/routes/index.tsx)
- [desktop/src/app/routes/projects.$projectId.tsx](desktop/src/app/routes/projects.$projectId.tsx)
- [desktop/src/app/routes/projects.tsx](desktop/src/app/routes/projects.tsx)
- [desktop/src/app/useAppShellDesktopNotifications.ts](desktop/src/app/useAppShellDesktopNotifications.ts)
- [desktop/src/features/channels/observedUnreadNative.test.mjs](desktop/src/features/channels/observedUnreadNative.test.mjs)
- [desktop/src/features/channels/observedUnreadNativeRig.mjs](desktop/src/features/channels/observedUnreadNativeRig.mjs)
- [desktop/src/features/home/focusRefetchPolicy.test.mjs](desktop/src/features/home/focusRefetchPolicy.test.mjs)
- [desktop/src/features/home/hooks.ts](desktop/src/features/home/hooks.ts)
- [desktop/src/features/home/lib/inbox.ts](desktop/src/features/home/lib/inbox.ts)
- [desktop/src/features/home/lib/inboxViewHelpers.ts](desktop/src/features/home/lib/inboxViewHelpers.ts)
- [desktop/src/features/home/ui/HomeScreen.tsx](desktop/src/features/home/ui/HomeScreen.tsx)
- [desktop/src/features/home/ui/HomeView.tsx](desktop/src/features/home/ui/HomeView.tsx)
- [desktop/src/features/home/ui/InboxDetailPane.tsx](desktop/src/features/home/ui/InboxDetailPane.tsx)
- [desktop/src/features/home/ui/InboxListPane.tsx](desktop/src/features/home/ui/InboxListPane.tsx)
- [desktop/src/features/home/ui/InboxMessageRow.tsx](desktop/src/features/home/ui/InboxMessageRow.tsx)
- [desktop/src/features/home/useHomeInboxContextMessages.ts](desktop/src/features/home/useHomeInboxContextMessages.ts)
- [desktop/src/features/home/useInboxEditMessage.ts](desktop/src/features/home/useInboxEditMessage.ts)
- [desktop/src/features/home/useInboxThreadContext.ts](desktop/src/features/home/useInboxThreadContext.ts)
- [desktop/src/features/messages/lib/dateFormatters.test.mjs](desktop/src/features/messages/lib/dateFormatters.test.mjs)
- [desktop/src/features/messages/lib/dateFormatters.ts](desktop/src/features/messages/lib/dateFormatters.ts)
- [desktop/src/features/messages/ui/MessageAgentOwner.tsx](desktop/src/features/messages/ui/MessageAgentOwner.tsx)
- [desktop/src/features/messages/ui/MessageTimestamp.tsx](desktop/src/features/messages/ui/MessageTimestamp.tsx)
- [desktop/src/features/notifications/hooks.ts](desktop/src/features/notifications/hooks.ts)
- [desktop/src/features/notifications/lib/desktop.test.mjs](desktop/src/features/notifications/lib/desktop.test.mjs)
- [desktop/src/features/notifications/lib/desktop.ts](desktop/src/features/notifications/lib/desktop.ts)
- [desktop/src/features/notifications/lib/desktopActivations.test.mjs](desktop/src/features/notifications/lib/desktopActivations.test.mjs)
- [desktop/src/features/notifications/lib/feed.ts](desktop/src/features/notifications/lib/feed.ts)
- [desktop/src/features/notifications/lib/notificationFormat.test.mjs](desktop/src/features/notifications/lib/notificationFormat.test.mjs)
- [desktop/src/features/notifications/lib/notificationFormat.ts](desktop/src/features/notifications/lib/notificationFormat.ts)
- [desktop/src/features/notifications/use-feed-desktop-notifications.ts](desktop/src/features/notifications/use-feed-desktop-notifications.ts)
- [desktop/src/features/sidebar/lib/useSidebarUnreadOverflow.test.mjs](desktop/src/features/sidebar/lib/useSidebarUnreadOverflow.test.mjs)
- [desktop/src/features/sidebar/lib/useSidebarUnreadOverflow.ts](desktop/src/features/sidebar/lib/useSidebarUnreadOverflow.ts)
- [desktop/src/features/sidebar/ui/AppSidebar.types.ts](desktop/src/features/sidebar/ui/AppSidebar.types.ts)
- [desktop/src/features/sidebar/ui/ChannelActivityPopover.tsx](desktop/src/features/sidebar/ui/ChannelActivityPopover.tsx)
- [desktop/src/shared/api/tauriObservedUnread.ts](desktop/src/shared/api/tauriObservedUnread.ts)
- [desktop/src/shared/lib/platform.test.mjs](desktop/src/shared/lib/platform.test.mjs)
- [desktop/src/shared/lib/platform.ts](desktop/src/shared/lib/platform.ts)
- [desktop/src/testing/e2eBridgeSubscriptions.test.mjs](desktop/src/testing/e2eBridgeSubscriptions.test.mjs)
- [desktop/src/testing/e2eBridgeSubscriptions.ts](desktop/src/testing/e2eBridgeSubscriptions.ts)
- [desktop/tests/e2e/badge.spec.ts](desktop/tests/e2e/badge.spec.ts)
- [desktop/tests/e2e/channel-activity-popover.spec.ts](desktop/tests/e2e/channel-activity-popover.spec.ts)
- [desktop/tests/e2e/channel-mute.spec.ts](desktop/tests/e2e/channel-mute.spec.ts)
- [desktop/tests/e2e/dm-double-notification.spec.ts](desktop/tests/e2e/dm-double-notification.spec.ts)
- [desktop/tests/e2e/inbox-edit.spec.ts](desktop/tests/e2e/inbox-edit.spec.ts)
- [desktop/tests/e2e/inbox-reactions.spec.ts](desktop/tests/e2e/inbox-reactions.spec.ts)
- [desktop/tests/e2e/integration.spec.ts](desktop/tests/e2e/integration.spec.ts)
- [desktop/tests/e2e/mock-subscription-readiness.spec.ts](desktop/tests/e2e/mock-subscription-readiness.spec.ts)
- [desktop/tests/e2e/smoke.spec.ts](desktop/tests/e2e/smoke.spec.ts)
- [desktop/tests/e2e/stream.spec.ts](desktop/tests/e2e/stream.spec.ts)
- [desktop/tests/e2e/thread-unread.spec.ts](desktop/tests/e2e/thread-unread.spec.ts)
- [desktop/tests/e2e/unread-pill.spec.ts](desktop/tests/e2e/unread-pill.spec.ts)

</details>



The Home Feed and Inbox system provides a centralized, cross-channel view of activity tailored to the user. It employs a master-detail layout to manage notifications, mentions, and thread activity, utilizing a transformation pipeline to group disparate Nostr events into coherent conversation threads.

## HomeView Architecture

The `HomeView` is the primary container for the inbox experience, implementing a master-detail pattern with a resizable `InboxListPane` and an `InboxDetailPane` [desktop/src/features/home/ui/HomeView.tsx:48-49]().

### Layout and State Management
The view manages two tiers of selection to balance user intent with automatic UI updates:
1.  **Explicit Selection:** Authored by user interaction and mirrored to the URL via `?item=`. This ensures that browser back/forward navigation restores the specific detail view [desktop/src/features/home/ui/HomeView.tsx:125-129](), [desktop/src/features/home/ui/HomeView.tsx:159-162]().
2.  **Automatic Selection:** A local-only selection used on desktop when no URL anchor is present. It is derived from the first available item in the feed and never triggers history pushes [desktop/src/features/home/ui/HomeView.tsx:129-131]().

### Master-Detail Data Flow
```mermaid
graph TD
    subgraph "Data_Source"
        Relay["HomeFeedResponse (Nostr Events)"]
    end

    subgraph "Transformation_Pipeline"
        BI["buildInboxItems()"]
        Grouping["Thread Grouping by conversationId"]
    end

    subgraph "UI_Components"
        HV["HomeView.tsx"]
        ILP["InboxListPane.tsx"]
        IDP["InboxDetailPane.tsx"]
    end

    Relay --> BI
    BI --> Grouping
    Grouping --> HV
    HV --> ILP
    HV --> IDP
    
    ILP -- "onSelect(itemId)" --> HV
    HV -- "applyInboxSearchPatch()" --> BrowserHistory["URL ?item=ID"]
```
Sources: [desktop/src/features/home/ui/HomeView.tsx:101-162](), [desktop/src/features/home/lib/inbox.ts:37-62]()

## The Transformation Pipeline: `buildInboxItems`

The core logic for the inbox resides in `buildInboxItems` [desktop/src/features/home/lib/inbox.ts:16](). This function transforms a flat array of `FeedItem` objects into a structured list of `InboxItem` objects.

### Thread Grouping and Representative Events
Events are grouped by a stable `conversationId`. For thread replies, this is the NIP-10 root event ID; for repository-scoped work, it is a stable repository root [desktop/src/features/home/lib/inbox.ts:40-45]().
*   **Representative Event:** The latest event in a group becomes the "representative" (`item.id`), driving the preview text and timestamp in the master list [desktop/src/features/home/lib/inbox.ts:46-60]().
*   **Latched Selection Anchors:** To prevent the detail view from jumping when new replies arrive, the UI uses `useInboxSelectionAnchor`. Even if `item.id` advances as the conversation progresses, the `selectedEventId` remains fixed on the specific event the user selected [desktop/src/features/home/ui/HomeView.tsx:17](), [desktop/src/features/home/ui/InboxDetailPane.tsx:101-102]().

### Filtering Categories
The inbox supports several specialized filters defined in `InboxFilter` [desktop/src/features/home/lib/inbox.ts:27-35]():

| Filter | Description |
| :--- | :--- |
| `mention` | Events where the user is explicitly @-mentioned [desktop/src/features/home/lib/inbox.ts:168-170](). |
| `needs_action` | High-priority events requiring user response, such as job requests or approval workflows [desktop/src/features/home/lib/inbox.ts:198-199](). |
| `agent_activity` | Filtered view for events involving Managed Agents (Bots) [desktop/src/features/home/lib/inbox.ts:172-174](). |
| `reminders` | User-set reminders (Kind 40007) [desktop/src/features/home/lib/inbox.ts:147-148](). |
| `drafts` | Local message drafts managed via `useHomePersonalInbox` [desktop/src/features/home/ui/HomeView.tsx:136-143]().

Sources: [desktop/src/features/home/lib/inbox.ts:137-205](), [desktop/src/features/home/ui/InboxListPane.tsx:55-64](), [desktop/src/features/home/ui/HomeView.tsx:115-143]()

## Inbox Detail & Anchored Scroll

The `InboxDetailPane` routes selections to either canonical message threads or project-specific detail views like `ProjectInboxDetail` [desktop/src/features/home/ui/InboxDetailPane.tsx:147-157](). It uses `useAnchoredScroll` to maintain visual stability [desktop/src/features/messages/ui/useAnchoredScroll.ts]() (cited in [desktop/src/features/home/ui/InboxDetailPane.tsx:47]()).

### Context Resolution
The detail pane renders the conversation context surrounding the selected inbox item:
1.  **Messages:** The `InboxContextMessage` array contains the thread context leading up to the anchor [desktop/src/features/home/ui/InboxDetailPane.tsx:90]().
2.  **Replies:** Live and historical replies to the anchor event [desktop/src/features/home/ui/InboxDetailPane.tsx:92]().
3.  **Grouping:** Messages in the detail pane are visually grouped using `isWithinGroupingWindow` and `hasSameMessageAuthor` [desktop/src/features/messages/lib/messageGrouping.ts:33-36]() (cited in [desktop/src/features/home/ui/InboxDetailPane.tsx:34-36]()).

Sources: [desktop/src/features/home/ui/InboxDetailPane.tsx:166-201](), [desktop/src/features/home/ui/InboxMessageRow.tsx:52-67](), [desktop/src/features/messages/lib/messageGrouping.ts:33-36]()

## Desktop Notifications & Badging

The desktop app integrates with native notification systems to alert users of new activity. This is managed via `useNotificationSettings` [desktop/src/features/notifications/hooks.ts:182]() and the `@tauri-apps/plugin-notification` [desktop/src/features/notifications/lib/desktop.ts:8]().

### Notification Pipeline
1.  **Event Observation:** The `useFeedDesktopNotifications` hook monitors the home feed for new events [desktop/src/features/notifications/use-feed-desktop-notifications.ts]() (cited in [desktop/src/features/notifications/hooks.ts:25]()).
2.  **Filtering:** Notifications are suppressed if the user is already viewing the target channel, unless `notifyWhileViewing` is enabled [desktop/src/features/notifications/hooks.ts:59]().
3.  **Dispatch:** Native notifications include a `buzzNotificationTarget` payload, allowing the app to navigate directly to the event when the notification is clicked [desktop/src/features/notifications/lib/desktop.ts:71](), [desktop/src/features/notifications/lib/desktop.ts:115-127]().

### App Badging
The application badge (e.g., dock icon badge on macOS) reflects the total count of unread items in the Home Feed.
*   The `buildHomeBadgeFeedItems` function determines which `FeedItem`s contribute to the badge count [desktop/src/features/notifications/lib/homeBadge.ts:29]().
*   `isHomeBadgeFeedItemUnread` and `shouldCountTowardHomeBadgeSubtotal` define the criteria for an item to be considered unread and included in the badge count [desktop/src/features/notifications/lib/homeBadge.ts:30-31]().
*   The `AppBadgeState` type defines the possible states for the app badge: `none`, `dot`, or `count` [desktop/src/features/notifications/lib/desktop.ts:27-29]().
*   The `getBadgeState` function in E2E tests retrieves the current badge state for verification [desktop/tests/e2e/badge.spec.ts:42-53]().

### Entity Association Diagram: Data and Filtering
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_Item[""An Inbox Item""]
        NL_Filter[""Filter: Mentions""]
        NL_Marker[""Read Marker""]
    end

    subgraph "Code_Entity_Space"
        NL_Item --> T_InboxItem[""type InboxItem (inbox.ts)""]
        NL_Filter --> T_InboxFilter[""type InboxFilter (inbox.ts)""]
        NL_Marker --> F_markContextRead[""markContextRead (useReadState.ts)""]
    end
```
Sources: [desktop/src/features/home/lib/inbox.ts:27-62](), [desktop/src/features/notifications/lib/desktop.ts:27-36]()

### Entity Association Diagram: Notification Target Dispatch
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_Target[""Notification Click Target""]
        NL_Badge[""App Badge State""]
    end

    subgraph "Code_Entity_Space"
        NL_Target --> T_Target[""type DesktopNotificationTarget (desktop.ts)""]
        NL_Badge --> T_Badge[""type AppBadgeState (desktop.ts)""]
    end
```
Sources: [desktop/src/features/notifications/lib/desktop.ts:27-40]()

## Video Review Integration

The Inbox supports rich media and specialized thread types, including Video Reviews.

### Video Review Context
When an inbox item refers to a video review, the `InboxDetailPane` wraps the content in a `VideoReviewNavigationProvider` [desktop/src/features/home/ui/InboxDetailPane.tsx:160-163](). The `getInboxVideoReviewCommentRootId` function traverses the event tags to find the original video message that started the review thread [desktop/src/features/home/ui/InboxListPane.tsx:134-160]().

Sources: [desktop/src/features/home/ui/InboxDetailPane.tsx:41-43](), [desktop/src/features/home/ui/InboxListPane.tsx:134-160]()

---

# Page: Settings, Profile & Onboarding

# Settings, Profile & Onboarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/scripts/texture-card/README.md](desktop/scripts/texture-card/README.md)
- [desktop/scripts/texture-card/generate-card-texture.mjs](desktop/scripts/texture-card/generate-card-texture.mjs)
- [desktop/src-tauri/src/builderlab.rs](desktop/src-tauri/src/builderlab.rs)
- [desktop/src-tauri/src/commands/agents_profile.rs](desktop/src-tauri/src/commands/agents_profile.rs)
- [desktop/src-tauri/src/commands/workspace.rs](desktop/src-tauri/src/commands/workspace.rs)
- [desktop/src/app/App.tsx](desktop/src/app/App.tsx)
- [desktop/src/features/communities/hostedCommunityApi.test.mjs](desktop/src/features/communities/hostedCommunityApi.test.mjs)
- [desktop/src/features/communities/hostedCommunityApi.ts](desktop/src/features/communities/hostedCommunityApi.ts)
- [desktop/src/features/communities/resolveCommunityUpdateResult.test.mjs](desktop/src/features/communities/resolveCommunityUpdateResult.test.mjs)
- [desktop/src/features/communities/ui/AddCommunityDialog.tsx](desktop/src/features/communities/ui/AddCommunityDialog.tsx)
- [desktop/src/features/communities/ui/CommunityApplyErrorScreen.tsx](desktop/src/features/communities/ui/CommunityApplyErrorScreen.tsx)
- [desktop/src/features/communities/ui/CommunityChangeOverlay.tsx](desktop/src/features/communities/ui/CommunityChangeOverlay.tsx)
- [desktop/src/features/communities/ui/HostedCommunityCreateFlow.tsx](desktop/src/features/communities/ui/HostedCommunityCreateFlow.tsx)
- [desktop/src/features/communities/ui/HostedCommunityOnboarding.tsx](desktop/src/features/communities/ui/HostedCommunityOnboarding.tsx)
- [desktop/src/features/communities/ui/WelcomeSetup.tsx](desktop/src/features/communities/ui/WelcomeSetup.tsx)
- [desktop/src/features/communities/useCommunityInit.ts](desktop/src/features/communities/useCommunityInit.ts)
- [desktop/src/features/custom-emoji/ui/CustomEmojiSettingsCard.tsx](desktop/src/features/custom-emoji/ui/CustomEmojiSettingsCard.tsx)
- [desktop/src/features/onboarding/communityOnboarding.tsx](desktop/src/features/onboarding/communityOnboarding.tsx)
- [desktop/src/features/onboarding/hooks.ts](desktop/src/features/onboarding/hooks.ts)
- [desktop/src/features/onboarding/ui/BackupStep.tsx](desktop/src/features/onboarding/ui/BackupStep.tsx)
- [desktop/src/features/onboarding/ui/CommunityOnboardingFlow.tsx](desktop/src/features/onboarding/ui/CommunityOnboardingFlow.tsx)
- [desktop/src/features/onboarding/ui/DefaultConfigStep.tsx](desktop/src/features/onboarding/ui/DefaultConfigStep.tsx)
- [desktop/src/features/onboarding/ui/InviteRedeemForm.tsx](desktop/src/features/onboarding/ui/InviteRedeemForm.tsx)
- [desktop/src/features/onboarding/ui/MachineOnboardingFlow.tsx](desktop/src/features/onboarding/ui/MachineOnboardingFlow.tsx)
- [desktop/src/features/onboarding/ui/MembershipDenied.tsx](desktop/src/features/onboarding/ui/MembershipDenied.tsx)
- [desktop/src/features/onboarding/ui/NostrKeyImportForm.tsx](desktop/src/features/onboarding/ui/NostrKeyImportForm.tsx)
- [desktop/src/features/onboarding/ui/OnboardingChrome.tsx](desktop/src/features/onboarding/ui/OnboardingChrome.tsx)
- [desktop/src/features/onboarding/ui/OnboardingFlow.tsx](desktop/src/features/onboarding/ui/OnboardingFlow.tsx)
- [desktop/src/features/onboarding/ui/OnboardingSlideTransition.tsx](desktop/src/features/onboarding/ui/OnboardingSlideTransition.tsx)
- [desktop/src/features/onboarding/ui/ProfileStep.tsx](desktop/src/features/onboarding/ui/ProfileStep.tsx)
- [desktop/src/features/onboarding/ui/SetupStep.tsx](desktop/src/features/onboarding/ui/SetupStep.tsx)
- [desktop/src/features/onboarding/ui/onboardingRuntimeSelection.test.mjs](desktop/src/features/onboarding/ui/onboardingRuntimeSelection.test.mjs)
- [desktop/src/features/onboarding/ui/onboardingRuntimeSelection.ts](desktop/src/features/onboarding/ui/onboardingRuntimeSelection.ts)
- [desktop/src/features/onboarding/ui/types.ts](desktop/src/features/onboarding/ui/types.ts)
- [desktop/src/features/presence/hooks.ts](desktop/src/features/presence/hooks.ts)
- [desktop/src/features/presence/lib/presence.test.mjs](desktop/src/features/presence/lib/presence.test.mjs)
- [desktop/src/features/presence/lib/presence.ts](desktop/src/features/presence/lib/presence.ts)
- [desktop/src/features/presence/lib/presenceSubscriptionReconciler.test.mjs](desktop/src/features/presence/lib/presenceSubscriptionReconciler.test.mjs)
- [desktop/src/features/presence/lib/presenceSubscriptionReconciler.ts](desktop/src/features/presence/lib/presenceSubscriptionReconciler.ts)
- [desktop/src/features/profile/ui/AvatarUpload.tsx](desktop/src/features/profile/ui/AvatarUpload.tsx)
- [desktop/src/features/profile/ui/ProfilePopover.tsx](desktop/src/features/profile/ui/ProfilePopover.tsx)
- [desktop/src/features/profile/useAvatarUpload.ts](desktop/src/features/profile/useAvatarUpload.ts)
- [desktop/src/features/settings/SidebarUpdateCard.tsx](desktop/src/features/settings/SidebarUpdateCard.tsx)
- [desktop/src/features/settings/UpdateChecker.tsx](desktop/src/features/settings/UpdateChecker.tsx)
- [desktop/src/features/settings/UpdateIndicator.tsx](desktop/src/features/settings/UpdateIndicator.tsx)
- [desktop/src/features/settings/hooks/use-updater.ts](desktop/src/features/settings/hooks/use-updater.ts)
- [desktop/src/features/settings/sidebarUpdateCardVisibility.test.mjs](desktop/src/features/settings/sidebarUpdateCardVisibility.test.mjs)
- [desktop/src/features/settings/sidebarUpdateCardVisibility.ts](desktop/src/features/settings/sidebarUpdateCardVisibility.ts)
- [desktop/src/features/settings/ui/ChannelTemplatesSettingsCard.tsx](desktop/src/features/settings/ui/ChannelTemplatesSettingsCard.tsx)
- [desktop/src/features/settings/ui/HostedCommunitiesSettingsCard.tsx](desktop/src/features/settings/ui/HostedCommunitiesSettingsCard.tsx)
- [desktop/src/features/settings/ui/KeyboardShortcutsCard.tsx](desktop/src/features/settings/ui/KeyboardShortcutsCard.tsx)
- [desktop/src/features/settings/ui/NotificationSettingsCard.tsx](desktop/src/features/settings/ui/NotificationSettingsCard.tsx)
- [desktop/src/features/settings/ui/ProfileSettingsCard.tsx](desktop/src/features/settings/ui/ProfileSettingsCard.tsx)
- [desktop/src/features/settings/ui/SettingsPanels.tsx](desktop/src/features/settings/ui/SettingsPanels.tsx)
- [desktop/src/features/settings/ui/SettingsScreen.tsx](desktop/src/features/settings/ui/SettingsScreen.tsx)
- [desktop/src/features/settings/ui/SettingsSectionHeader.tsx](desktop/src/features/settings/ui/SettingsSectionHeader.tsx)
- [desktop/src/features/settings/ui/SettingsView.tsx](desktop/src/features/settings/ui/SettingsView.tsx)
- [desktop/src/features/sidebar/ui/SidebarProfileCard.tsx](desktop/src/features/sidebar/ui/SidebarProfileCard.tsx)
- [desktop/src/features/user-status/hooks.ts](desktop/src/features/user-status/hooks.ts)
- [desktop/src/features/user-status/ui/SetStatusDialog.tsx](desktop/src/features/user-status/ui/SetStatusDialog.tsx)
- [desktop/src/shared/api/presenceRelaySubscription.test.mjs](desktop/src/shared/api/presenceRelaySubscription.test.mjs)
- [desktop/src/shared/api/presenceRelaySubscription.ts](desktop/src/shared/api/presenceRelaySubscription.ts)
- [desktop/src/shared/api/tauriWorkspace.ts](desktop/src/shared/api/tauriWorkspace.ts)
- [desktop/src/shared/ui/assets/card-texture.png](desktop/src/shared/ui/assets/card-texture.png)
- [desktop/src/shared/ui/card-texture.css](desktop/src/shared/ui/card-texture.css)
- [desktop/src/shared/ui/card.tsx](desktop/src/shared/ui/card.tsx)
- [desktop/tests/e2e/add-community-screenshots.spec.ts](desktop/tests/e2e/add-community-screenshots.spec.ts)
- [desktop/tests/e2e/deep-link-invite.spec.ts](desktop/tests/e2e/deep-link-invite.spec.ts)
- [desktop/tests/e2e/hosted-communities-settings-screenshots.spec.ts](desktop/tests/e2e/hosted-communities-settings-screenshots.spec.ts)
- [desktop/tests/e2e/identity-lost.spec.ts](desktop/tests/e2e/identity-lost.spec.ts)
- [desktop/tests/e2e/onboarding-agent-defaults.spec.ts](desktop/tests/e2e/onboarding-agent-defaults.spec.ts)
- [desktop/tests/e2e/onboarding-backup.spec.ts](desktop/tests/e2e/onboarding-backup.spec.ts)
- [desktop/tests/e2e/onboarding-docked-cta-screenshots.spec.ts](desktop/tests/e2e/onboarding-docked-cta-screenshots.spec.ts)
- [desktop/tests/e2e/onboarding.spec.ts](desktop/tests/e2e/onboarding.spec.ts)
- [desktop/tests/e2e/profile.spec.ts](desktop/tests/e2e/profile.spec.ts)
- [desktop/tests/e2e/sidebar.spec.ts](desktop/tests/e2e/sidebar.spec.ts)
- [desktop/tests/helpers/settings.ts](desktop/tests/helpers/settings.ts)

</details>



This page covers the user-facing configuration surfaces, the initial identity setup and community onboarding flows, profile popovers, presence tracking, and application update checks within the desktop client.

## Onboarding Flow

The onboarding flow guides new users through local machine initialization, identity creation or import, harness configuration, and community membership validation. It is structured into two main phases: **Machine Onboarding** and **Community Onboarding**.

### Initialization & Gates

The application entry point manages initial loading and authentication gates. A "Cold Boot Gate" displays a `FlappingBee` animation for a minimum of 1,200ms to allow community and identity state resolution without visual flashes [desktop/src/app/App.tsx:82-88](), [desktop/src/app/App.tsx:147-168](). The `bootSplashHoldMs` function evaluates environment parameters to configure or bypass this hold during end-to-end testing [desktop/src/app/App.tsx:106-116](). 

The onboarding state is managed by `useAppOnboardingState`, which inspects local storage keys (such as `buzz-onboarding-complete.v1:[pubkey]`) to determine if setup requirements have been satisfied [desktop/src/app/App.tsx:27](), [desktop/tests/e2e/onboarding.spec.ts:93-102]().

Sources: [desktop/src/app/App.tsx:82-168](), [desktop/tests/e2e/onboarding.spec.ts:93-102]()

### Machine Onboarding

Handled by `MachineOnboardingFlow.tsx`, this sequence provisions cryptographic identity and agent harness preferences on the local filesystem:
1. **Identity Setup**: Users create a fresh cryptographic key pair using `loadFreshIdentity` or import an existing private key via `importIdentity` [desktop/src/features/onboarding/ui/MachineOnboardingFlow.tsx:75-186]().
2. **Backup**: Private keys are backed up using `BackupStep.tsx` and the encrypted backup session hooks [desktop/src/features/onboarding/ui/MachineOnboardingFlow.tsx:113-124](), [desktop/src/features/onboarding/ui/BackupStep.tsx]().
3. **Harness Discovery**: `SetupStep.tsx` scans the system for local agent runtimes (such as Claude Code or Codex) using `useAcpRuntimesQueryForced` [desktop/src/features/onboarding/ui/SetupStep.tsx:70-88]().
4. **Default Configuration**: `DefaultConfigStep.tsx` persists the user's preferred agent harness and runtime defaults [desktop/src/features/onboarding/ui/DefaultConfigStep.tsx]().

Sources: [desktop/src/features/onboarding/ui/MachineOnboardingFlow.tsx:75-186](), [desktop/src/features/onboarding/ui/BackupStep.tsx](), [desktop/src/features/onboarding/ui/SetupStep.tsx:70-88](), [desktop/src/features/onboarding/ui/DefaultConfigStep.tsx]()

### Community Onboarding

Implemented in `CommunityOnboardingFlow.tsx`, this flow manages the transition into a specific relay community:
1. **Invite Redemption**: Users redeem invite tokens via `InviteRedeemForm.tsx` and `useClaimInvite` [desktop/src/features/onboarding/ui/CommunityOnboardingFlow.tsx:10](), [desktop/src/features/onboarding/ui/InviteRedeemForm.tsx]().
2. **Membership Validation**: The application validates relay membership status. If membership is denied, `MembershipDenied.tsx` is rendered to handle restricted access errors [desktop/src/features/onboarding/ui/CommunityOnboardingFlow.tsx:43-51](), [desktop/src/features/onboarding/ui/MembershipDenied.tsx]().
3. **Profile Finalization**: Users define their `Kind 0` metadata, including display names and avatars via `ProfileAvatarEditor` [desktop/src/features/onboarding/ui/CommunityOnboardingFlow.tsx:164-180]().

Sources: [desktop/src/features/onboarding/ui/CommunityOnboardingFlow.tsx:10-180](), [desktop/src/features/onboarding/ui/InviteRedeemForm.tsx](), [desktop/src/features/onboarding/ui/MembershipDenied.tsx]()

---

## Settings System

The `SettingsView` component provides a categorized configuration panel organized into "Personal", "Communities", and "App" navigation groups [desktop/src/features/settings/ui/SettingsView.tsx:51-76]().

### Settings Architecture

Navigation items are defined by `settingsSections` descriptors [desktop/src/features/settings/ui/SettingsPanels.tsx:153-237](). Sections can feature-gate visibility based on the global feature snapshot (`featureGate`) [desktop/src/features/settings/ui/SettingsView.tsx:132-146](). The active section's panel is rendered dynamically [desktop/src/features/settings/ui/SettingsPanels.tsx:33]().

### Key Panels
*   **Profile**: Backed by `ProfileSettingsCard`, allowing modification of relay profile metadata (`Kind 0`) and private key backups [desktop/src/features/settings/ui/ProfileSettingsCard.tsx:135-146]().
*   **Appearance**: Managed via `AppearanceSettingsControls.tsx`, controlling themes, accents, glass backgrounds, and layout options [desktop/src/features/settings/ui/SettingsPanels.tsx:57-63]().
*   **Notifications**: Configured through `NotificationSettingsCard.tsx` and notification hooks for sound slots and desktop permissions [desktop/src/features/settings/ui/NotificationSettingsCard.tsx]().
*   **Experimental Features**: Exposed via `ExperimentalFeaturesCard.tsx` for early access feature toggles [desktop/src/features/settings/ui/ExperimentalFeaturesCard.tsx]().
*   **Mobile Pairing**: Managed by `MobilePairingCard.tsx` to link mobile client sessions with the desktop relay [desktop/src/features/settings/ui/MobilePairingCard.tsx]().

Sources: [desktop/src/features/settings/ui/SettingsView.tsx:51-161](), [desktop/src/features/settings/ui/SettingsPanels.tsx:153-237](), [desktop/src/features/settings/ui/ProfileSettingsCard.tsx:135-146](), [desktop/src/features/settings/ui/SettingsPanels.tsx:57-63](), [desktop/src/features/settings/ui/NotificationSettingsCard.tsx](), [desktop/src/features/settings/ui/ExperimentalFeaturesCard.tsx](), [desktop/src/features/settings/ui/MobilePairingCard.tsx]()

---

## Profile Popovers & Presence

User profiles, agent configurations, and presence indicators are displayed using dedicated popover cards and side panels.

### Profile Popovers
Hovering or clicking on user avatars invokes `ProfilePopover.tsx` or the full `UserProfilePanel`. These components coordinate profile queries, avatar presentation states via `useAvatarPresentation`, and multi-tab inspect views (info, runtime, channels, memories) [desktop/tests/e2e/profile.spec.ts:143-164]().

### Presence Tracking
Presence status is managed by hooks in `desktop/src/features/presence/hooks.ts` and core logic in `desktop/src/features/presence/lib/presence.ts`, publishing and subscribing to presence state across connected relay peers.

Sources: [desktop/src/features/profile/ui/ProfilePopover.tsx](), [desktop/src/features/presence/hooks.ts](), [desktop/src/features/presence/lib/presence.ts](), [desktop/tests/e2e/profile.spec.ts:143-164]()

---

## Update Checker

The application includes an integrated update mechanism leveraging Tauri's release plugin ecosystem.

### Update Lifecycle
The `UpdateChecker.tsx` component orchestrates checking, downloading, and installing binary updates [desktop/src/features/settings/UpdateChecker.tsx](). Tauri's `getVersion()` API retrieves the current runtime version for display inside `SettingsView` [desktop/src/features/settings/ui/SettingsView.tsx:164-173]().

Sources: [desktop/src/features/settings/UpdateChecker.tsx](), [desktop/src/features/settings/ui/SettingsView.tsx:164-173]()

---

## Technical Diagrams

### Onboarding & Identity Data Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["UserInputsNameAndAvatar"] --> NL2["PublishesProfileKind0"]
        NL3["UserImportsKey"] --> NL4["ValidatesIdentity"]
    end

    subgraph "CodeEntitySpace"
        CF["CommunityOnboardingFlow.tsx"] -- "updateProfile" --> TP["tauriProfiles.ts"]
        TP -- "NostrEvent" --> Relay["buzz-relay"]
        MF["MachineOnboardingFlow.tsx"] -- "importIdentity" --> TI["tauriIdentity.ts"]
        TI -- "PersistSecret" --> Keyring["OSKeyring"]
        SS["SetupStep.tsx"] -- "useAcpRuntimesQueryForced" --> ACP["AgentCommunicationProtocol"]
    end
```
Sources: [desktop/src/features/onboarding/ui/MachineOnboardingFlow.tsx:75-186](), [desktop/src/features/onboarding/ui/CommunityOnboardingFlow.tsx:10-180](), [desktop/src/features/onboarding/ui/SetupStep.tsx:70-88]()

### Settings & Update State Machine

```mermaid
stateDiagram-v2
    state "Application Lifecycle" as AppLifecycle {
        [*] --> Idle
        Idle --> Checking : "checkForUpdate()"
        Checking --> Available : "Update found"
        Checking --> UpToDate : "No update"
        Available --> Downloading : "Download started"
        Downloading --> Ready : "Download complete"
        Ready --> Installing : "installAndRelaunch()"
    }

    subgraph "CodeEntitySpace"
        SV["SettingsView.tsx"] --> UC["UpdateChecker.tsx"]
        SV --> PSC["ProfileSettingsCard.tsx"]
        UC --> TauriApp["@tauri-apps/api/app"]
        TauriApp --> GetVersion["getVersion()"]
        PSC --> Mutate["useUpdateProfileMutation()"]
    end
```
Sources: [desktop/src/features/settings/ui/SettingsView.tsx:51-173](), [desktop/src/features/settings/UpdateChecker.tsx](), [desktop/src/features/settings/ui/ProfileSettingsCard.tsx:135-146]()

---

# Page: Desktop Backend (Tauri/Rust)

# Desktop Backend (Tauri/Rust)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release/desktop-candidate.json](.release/desktop-candidate.json)
- [CHANGELOG.md](CHANGELOG.md)
- [desktop/package.json](desktop/package.json)
- [desktop/src-tauri/Cargo.lock](desktop/src-tauri/Cargo.lock)
- [desktop/src-tauri/Cargo.toml](desktop/src-tauri/Cargo.toml)
- [desktop/src-tauri/build.rs](desktop/src-tauri/build.rs)
- [desktop/src-tauri/src/commands/channel_reconnect_repair.rs](desktop/src-tauri/src/commands/channel_reconnect_repair.rs)
- [desktop/src-tauri/src/commands/channels.rs](desktop/src-tauri/src/commands/channels.rs)
- [desktop/src-tauri/src/commands/channels_tests.rs](desktop/src-tauri/src/commands/channels_tests.rs)
- [desktop/src-tauri/src/commands/dms.rs](desktop/src-tauri/src/commands/dms.rs)
- [desktop/src-tauri/src/commands/export_util.rs](desktop/src-tauri/src/commands/export_util.rs)
- [desktop/src-tauri/src/commands/identity.rs](desktop/src-tauri/src/commands/identity.rs)
- [desktop/src-tauri/src/commands/messages.rs](desktop/src-tauri/src/commands/messages.rs)
- [desktop/src-tauri/src/commands/pairing.rs](desktop/src-tauri/src/commands/pairing.rs)
- [desktop/src-tauri/src/commands/profile.rs](desktop/src-tauri/src/commands/profile.rs)
- [desktop/src-tauri/src/commands/reconnect_hook_config.rs](desktop/src-tauri/src/commands/reconnect_hook_config.rs)
- [desktop/src-tauri/src/commands/relay_reconnect.rs](desktop/src-tauri/src/commands/relay_reconnect.rs)
- [desktop/src-tauri/src/deep_link.rs](desktop/src-tauri/src/deep_link.rs)
- [desktop/src-tauri/src/events.rs](desktop/src-tauri/src/events.rs)
- [desktop/src-tauri/src/identity_storage.rs](desktop/src-tauri/src/identity_storage.rs)
- [desktop/src-tauri/src/key_backup.rs](desktop/src-tauri/src/key_backup.rs)
- [desktop/src-tauri/src/key_backup_tests.rs](desktop/src-tauri/src/key_backup_tests.rs)
- [desktop/src-tauri/src/media_proxy.rs](desktop/src-tauri/src/media_proxy.rs)
- [desktop/src-tauri/src/models.rs](desktop/src-tauri/src/models.rs)
- [desktop/src-tauri/src/nostr_bind.rs](desktop/src-tauri/src/nostr_bind.rs)
- [desktop/src-tauri/src/nostr_convert.rs](desktop/src-tauri/src/nostr_convert.rs)
- [desktop/src-tauri/src/relay.rs](desktop/src-tauri/src/relay.rs)
- [desktop/src-tauri/tauri.conf.json](desktop/src-tauri/tauri.conf.json)
- [desktop/src/features/agents/lib/agentParallelism.test.mjs](desktop/src/features/agents/lib/agentParallelism.test.mjs)
- [desktop/src/features/agents/lib/agentParallelism.ts](desktop/src/features/agents/lib/agentParallelism.ts)
- [desktop/src/features/channels/hooks.test.mjs](desktop/src/features/channels/hooks.test.mjs)
- [desktop/src/features/channels/lib/channelRecency.test.mjs](desktop/src/features/channels/lib/channelRecency.test.mjs)
- [desktop/src/features/channels/lib/channelRecency.ts](desktop/src/features/channels/lib/channelRecency.ts)
- [desktop/src/features/channels/lib/channelRecencyMerge.ts](desktop/src/features/channels/lib/channelRecencyMerge.ts)
- [desktop/src/features/messages/lib/messageQueryKeys.test.mjs](desktop/src/features/messages/lib/messageQueryKeys.test.mjs)
- [desktop/src/features/messages/lib/messageQueryKeys.ts](desktop/src/features/messages/lib/messageQueryKeys.ts)
- [desktop/src/features/messages/useFetchOlderMessages.ts](desktop/src/features/messages/useFetchOlderMessages.ts)
- [desktop/src/features/messages/useThreadReplies.test.mjs](desktop/src/features/messages/useThreadReplies.test.mjs)
- [desktop/src/features/onboarding/lib/encryptedBackup.test.mjs](desktop/src/features/onboarding/lib/encryptedBackup.test.mjs)
- [desktop/src/features/profile/hooks.ts](desktop/src/features/profile/hooks.ts)
- [desktop/src/features/profile/lib/nostrBindCallback.test.mjs](desktop/src/features/profile/lib/nostrBindCallback.test.mjs)
- [desktop/src/features/profile/lib/nostrBindCallback.ts](desktop/src/features/profile/lib/nostrBindCallback.ts)
- [desktop/src/features/profile/lib/selfProfileStorage.test.mjs](desktop/src/features/profile/lib/selfProfileStorage.test.mjs)
- [desktop/src/features/profile/lib/selfProfileStorage.ts](desktop/src/features/profile/lib/selfProfileStorage.ts)
- [desktop/src/features/profile/profileBatchResilience.test.mjs](desktop/src/features/profile/profileBatchResilience.test.mjs)
- [desktop/src/features/profile/ui/NostrBindConsentDialog.tsx](desktop/src/features/profile/ui/NostrBindConsentDialog.tsx)
- [desktop/src/features/settings/ui/MobilePairingCard.tsx](desktop/src/features/settings/ui/MobilePairingCard.tsx)
- [desktop/src/features/settings/ui/SettingsOptionGroup.tsx](desktop/src/features/settings/ui/SettingsOptionGroup.tsx)
- [desktop/src/features/settings/ui/SignOutSection.tsx](desktop/src/features/settings/ui/SignOutSection.tsx)
- [desktop/src/features/user-status/ui/StatusEmoji.tsx](desktop/src/features/user-status/ui/StatusEmoji.tsx)
- [desktop/src/shared/api/channelReconnectRepair.ts](desktop/src/shared/api/channelReconnectRepair.ts)
- [desktop/src/shared/api/relayAuthPolicy.test.mjs](desktop/src/shared/api/relayAuthPolicy.test.mjs)
- [desktop/src/shared/api/relayAuthPolicy.ts](desktop/src/shared/api/relayAuthPolicy.ts)
- [desktop/src/shared/api/relayClientSession.ts](desktop/src/shared/api/relayClientSession.ts)
- [desktop/src/shared/api/relayClientShared.test.mjs](desktop/src/shared/api/relayClientShared.test.mjs)
- [desktop/src/shared/api/relayClientShared.ts](desktop/src/shared/api/relayClientShared.ts)
- [desktop/src/shared/api/relayClosedPolicy.test.mjs](desktop/src/shared/api/relayClosedPolicy.test.mjs)
- [desktop/src/shared/api/relayClosedPolicy.ts](desktop/src/shared/api/relayClosedPolicy.ts)
- [desktop/src/shared/api/relayClosedRecovery.test.mjs](desktop/src/shared/api/relayClosedRecovery.test.mjs)
- [desktop/src/shared/api/relayClosedRecovery.ts](desktop/src/shared/api/relayClosedRecovery.ts)
- [desktop/src/shared/api/relayConnectionStateEmitter.test.mjs](desktop/src/shared/api/relayConnectionStateEmitter.test.mjs)
- [desktop/src/shared/api/relayConnectionStateEmitter.ts](desktop/src/shared/api/relayConnectionStateEmitter.ts)
- [desktop/src/shared/api/relayGateBoundary.ts](desktop/src/shared/api/relayGateBoundary.ts)
- [desktop/src/shared/api/relayInboundBuffer.test.mjs](desktop/src/shared/api/relayInboundBuffer.test.mjs)
- [desktop/src/shared/api/relayInboundBuffer.ts](desktop/src/shared/api/relayInboundBuffer.ts)
- [desktop/src/shared/api/relayReconnectController.test.mjs](desktop/src/shared/api/relayReconnectController.test.mjs)
- [desktop/src/shared/api/relayReconnectController.ts](desktop/src/shared/api/relayReconnectController.ts)
- [desktop/src/shared/api/relayReconnectPolicy.ts](desktop/src/shared/api/relayReconnectPolicy.ts)
- [desktop/src/shared/api/relayReconnectReplay.test.mjs](desktop/src/shared/api/relayReconnectReplay.test.mjs)
- [desktop/src/shared/api/relayReconnectReplay.ts](desktop/src/shared/api/relayReconnectReplay.ts)
- [desktop/src/shared/api/relayResumeTriggerPolicy.test.mjs](desktop/src/shared/api/relayResumeTriggerPolicy.test.mjs)
- [desktop/src/shared/api/relayResumeTriggerPolicy.ts](desktop/src/shared/api/relayResumeTriggerPolicy.ts)
- [desktop/src/shared/api/relayStallWatchdog.test.mjs](desktop/src/shared/api/relayStallWatchdog.test.mjs)
- [desktop/src/shared/api/relayStallWatchdog.ts](desktop/src/shared/api/relayStallWatchdog.ts)
- [desktop/src/shared/api/useReconnectRelay.ts](desktop/src/shared/api/useReconnectRelay.ts)
- [desktop/src/shared/api/useRelayAutoHeal.test.mjs](desktop/src/shared/api/useRelayAutoHeal.test.mjs)
- [desktop/src/shared/api/useRelayAutoHeal.ts](desktop/src/shared/api/useRelayAutoHeal.ts)
- [desktop/src/shared/api/useRelayResumeTriggers.ts](desktop/src/shared/api/useRelayResumeTriggers.ts)
- [desktop/src/shared/deep-link.ts](desktop/src/shared/deep-link.ts)
- [desktop/src/shared/lib/mediaUrl.test.mjs](desktop/src/shared/lib/mediaUrl.test.mjs)
- [desktop/src/shared/lib/mediaUrl.ts](desktop/src/shared/lib/mediaUrl.ts)
- [desktop/src/shared/lib/relayError.ts](desktop/src/shared/lib/relayError.ts)
- [desktop/src/shared/ui/styled-qr-code.test.mjs](desktop/src/shared/ui/styled-qr-code.test.mjs)
- [desktop/src/shared/ui/styled-qr-code.tsx](desktop/src/shared/ui/styled-qr-code.tsx)
- [desktop/tests/e2e/mobile-pairing-qr.spec.ts](desktop/tests/e2e/mobile-pairing-qr.spec.ts)
- [desktop/tests/e2e/nostr-bind.spec.ts](desktop/tests/e2e/nostr-bind.spec.ts)
- [desktop/tests/e2e/relay-reconnect.spec.ts](desktop/tests/e2e/relay-reconnect.spec.ts)
- [desktop/tests/e2e/signout-screenshots.spec.ts](desktop/tests/e2e/signout-screenshots.spec.ts)
- [mobile/CHANGELOG.md](mobile/CHANGELOG.md)
- [mobile/ios/Podfile](mobile/ios/Podfile)
- [mobile/ios/Podfile.lock](mobile/ios/Podfile.lock)
- [mobile/pubspec.lock](mobile/pubspec.lock)
- [mobile/pubspec.yaml](mobile/pubspec.yaml)

</details>



The Buzz desktop backend is a Tauri-powered Rust application that manages the application lifecycle, secure identity storage, relay communications, media proxy pipelines, deep links, and managed agent processes. It serves as the bridge between the React frontend and low-level system resources like the OS keyring, local filesystem, and network sockets [desktop/src-tauri/src/app_state.rs:1-122]().

Sources: [desktop/src-tauri/src/app_state.rs:1-122]()

---

## AppState & Initialization

The `AppState` struct is the central container for application-wide state, initialized during the Tauri `setup` lifecycle. It is managed as a thread-safe `tauri::State` and injected into commands [desktop/src-tauri/src/app_state.rs:19-122]().

### Key Components of AppState

| Component | Role | Implementation |
| :--- | :--- | :--- |
| `keys` | Active Nostr identity | `Mutex<Keys>` [desktop/src-tauri/src/app_state.rs:20-20]() |
| `identity_storage` | Durable backend holding keys | `AtomicU8` [desktop/src-tauri/src/app_state.rs:21-23]() |
| `http_client` | General HTTP client | `reqwest::Client` [desktop/src-tauri/src/app_state.rs:24-24]() |
| `media_fetch_client` | No-redirect client for authenticated media fetches | `reqwest::Client` [desktop/src-tauri/src/app_state.rs:25-33]() |
| `relay_url_override` | Workspace relay override URL | `Mutex<Option<String>>` [desktop/src-tauri/src/app_state.rs:34-34]() |
| `managed_agent_processes` | Registry of running agent PIDs and handles | `Mutex<HashMap<ManagedAgentRuntimeKey, ManagedAgentPairRuntime>>` [desktop/src-tauri/src/app_state.rs:53-53]() |
| `keyring_locked` | Sentinel for unreachable OS keyring | `AtomicBool` [desktop/src-tauri/src/app_state.rs:74-78]() |
| `identity_lost` | Sentinel for missing keys despite migration marker | `AtomicBool` [desktop/src-tauri/src/app_state.rs:79-90]() |
| `huddle_state` | State for audio/video sessions | `Mutex<HuddleState>` [desktop/src-tauri/src/app_state.rs:55-55]() |
| `session_config_cache` | Cached ACP session configurations | `Mutex<HashMap<ManagedAgentRuntimeKey, SessionConfigCache>>` [desktop/src-tauri/src/app_state.rs:105-108]() |

Sources: [desktop/src-tauri/src/app_state.rs:1-122]()

---

## Data Migrations & Worktree Sync

The backend performs several critical data reconciliations on launch to ensure consistency across dev worktrees and legacy renames [desktop/src-tauri/src/migration.rs:1-157]().

*   **Worktree Sync**: When `BUZZ_SHARE_IDENTITY=1` is set, `sync_shared_agent_data` creates symlinks from the current worktree data directory to a canonical dev directory (`xyz.block.buzz.app.dev`). This allows multiple dev instances to share `managed-agents.json`, `personas.json`, and `teams.json` [desktop/src-tauri/src/migration.rs:3-16](), [desktop/src-tauri/src/migration.rs:32-40]().
*   **Legacy Renames**: `migrate_legacy_app_data_dir` handles the transition from legacy identifiers by renaming data directories and migrating configuration layouts [desktop/src-tauri/src/migration.rs:59-69]().
*   **Provider Reconciliation**: `reconcile_provider_mcp_commands` ensures that managed agents always use the canonical `mcp_command` for known providers, preventing drift when harness definitions change [desktop/src-tauri/src/migration.rs:13-16]().

Sources: [desktop/src-tauri/src/migration.rs:1-157]()

---

## Secret Store & Identity Management

Buzz uses a unified `SecretStore` to manage Nostr private keys (`nsec`). It prioritizes security by leveraging the OS keyring (macOS Keychain, Windows Credential Manager, Linux Secret Service) via the `keyring` crate [desktop/src-tauri/src/secret_store.rs:1-44]().

### Identity Resolution Flow
The system attempts to resolve the user's identity in the following order:
1.  **Environment Override**: `BUZZ_PRIVATE_KEY` always takes precedence [desktop/src-tauri/src/commands/identity.rs:107-115]().
2.  **OS Keyring**: Attempts to load from the service `buzz-desktop` using blob storage maps [desktop/src-tauri/src/secret_store.rs:42-44]().
3.  **Plaintext Fallback**: Checks local fallback stores for cases where the keyring is unavailable or locked [desktop/src-tauri/src/app_state.rs:74-90]().

### Identity Commands
*   `get_identity`: Returns the current `IdentityInfo`, including status flags for `lost`, `locked`, and `reset_failed` states [desktop/src-tauri/src/commands/identity.rs:54-78]().
*   `import_identity`: Persists a new `nsec` into the secure store and updates the global `AppState` under `identity_mutation` serialization [desktop/src-tauri/src/app_state.rs:91-96]().
*   `sign_event`: A `spawn_blocking` task that signs a Nostr event using the active keys [desktop/src-tauri/src/commands/identity.rs:135-157]().

Sources: [desktop/src-tauri/src/commands/identity.rs:54-157](), [desktop/src-tauri/src/secret_store.rs:1-115]()

---

## Relay Connection & API Bridge

The backend manages connections to Nostr relays using a hybrid WebSocket and HTTP bridge architecture for complex queries, media uploads, and NIP-98 authenticated requests [desktop/src-tauri/src/relay.rs:1-125]().

### Frontend Session Management
The `RelayClient` class in the frontend coordinates with the Rust backend via Tauri `invoke` calls [desktop/src/shared/api/relayClientSession.ts:1-79](). It manages:
*   **Connection State**: Tracks `idle`, `connecting`, `connected`, `stalled`, and `error` states [desktop/src/shared/api/relayClientSession.ts:106-114]().
*   **Stall Watchdog**: Uses `RelayStallWatchdog` to detect hung connections and trigger resets [desktop/src/shared/api/relayClientSession.ts:107-114]().
*   **Backoff & Reconnect**: Implements exponential backoff for reconnection attempts [desktop/src/shared/api/relayClientSession.ts:62-68]().

Title: "Relay Identity Resolution Sequence"
```mermaid
sequenceDiagram
    participant FE as "React Frontend"
    participant CMD as "commands::identity::get_identity"
    participant STATE as "AppState"
    participant SS as "SecretStore"
    participant OS as "OS Keyring"

    FE->>CMD: "get_identity()"
    CMD->>STATE: "lock keys Mutex"
    STATE-->>CMD: "Keys object"
    CMD->>SS: "probe('identity')"
    SS->>OS: "Access Keychain / Credential Manager"
    OS-->>SS: "nsec blob"
    SS-->>CMD: "Decrypted Key"
    CMD-->>FE: "IdentityInfo { pubkey, lost, locked }"
```

Sources: [desktop/src/shared/api/relayClientSession.ts:1-150](), [desktop/src-tauri/src/commands/identity.rs:54-78](), [desktop/src-tauri/src/relay.rs:1-162]()

---

## Media Upload & Proxy Subsystem

The media pipeline handles raw file uploads, transcoding, HEIC conversions, and local proxy streaming [desktop/src-tauri/src/commands/media.rs:1-43]().

*   **Blocked MIME Types**: Executables and active-content XSS vectors (such as `application/javascript` and `image/svg+xml`) are blocked from upload [desktop/src-tauri/src/commands/media.rs:125-139]().
*   **Blob Descriptors**: Successful uploads yield a `BlobDescriptor` carrying hashes, dimensions, blurhash strings, and duration metadata [desktop/src-tauri/src/commands/media.rs:22-43]().
*   **Local Media Proxy**: The backend runs a local streaming proxy (`media_proxy.rs`) bound to a dynamic port (`media_proxy_port`) stored in `AppState` [desktop/src-tauri/src/app_state.rs:64-64]().

Sources: [desktop/src-tauri/src/commands/media.rs:1-43](), [desktop/src-tauri/src/app_state.rs:64-64]()

---

## Deep Links & Egress Guard

The desktop app integrates deep linking handlers to process custom URI schemes (e.g., `buzz://`) for relay invitations, community onboarding, and authentication handshakes [desktop/src-tauri/src/deep_link.rs:1-50](). Additionally, network requests are bounded by the egress guard mechanism (`egress_guard_tests.rs`) to prevent out-of-scope external requests and SSRF vulnerabilities [desktop/src-tauri/src/app_state.rs:25-33]().

Sources: [desktop/src-tauri/src/deep_link.rs:1-50](), [desktop/src-tauri/src/app_state.rs:25-33]()

---

## Tauri Capabilities & Build/Release Pipeline

The desktop build and release process relies on Tauri capabilities, sidecar bundling, and GitHub Actions release workflows [desktop/src-tauri/Cargo.toml:1-130]().

*   **External Binaries**: Sidecars such as `buzz-acp`, `buzz-agent`, and `buzz-dev-mcp` are bundled under Tauri configuration [desktop/src-tauri/tauri.conf.json:52-62]().
*   **Cargo Features**:
    *   `system-keyring`: Enables OS keyring integration [desktop/src-tauri/Cargo.toml:29-29]().
    *   `mesh-llm`: Enables the in-process Mesh-LLM node and coordinator [desktop/src-tauri/Cargo.toml:26-28]().

Sources: [desktop/src-tauri/Cargo.toml:1-130](), [desktop/src-tauri/tauri.conf.json:52-62]()

---

## Backend Entity Map

This diagram maps high-level desktop backend subsystems to their corresponding Rust modules and code structures.

Title: "Backend Entity Architecture"
```mermaid
graph TD
    subgraph "CoreState"
        AppState["AppState"] --> AppStateRs["app_state.rs"]
    end

    subgraph "StorageSecurity"
        SecretStore["SecretStore"] --> SecretStoreRs["secret_store.rs"]
        AgentStorage["AgentStorage"] --> AgentStorageRs["managed_agents/storage.rs"]
        DataMigrations["DataMigrations"] --> MigrationRs["migration.rs"]
    end

    subgraph "CommandsIPC"
        IdentityCmd["identity_commands"] --> IdentityRs["commands/identity.rs"]
        MediaCmd["media_commands"] --> MediaRs["commands/media.rs"]
        ChannelCmd["channel_commands"] --> ChannelsRs["commands/channels.rs"]
    end

    AppStateRs -.-> IdentityRs
    SecretStoreRs -.-> IdentityRs
    MigrationRs -.-> AgentStorageRs
    ChannelsRs -.-> MediaRs
```

Sources: [desktop/src-tauri/src/app_state.rs:1-122](), [desktop/src-tauri/src/migration.rs:1-157](), [desktop/src-tauri/src/commands/mod.rs:1-136](), [desktop/src-tauri/src/secret_store.rs:1-50]()

---

# Page: Projects, Workflows & Terminal Surfaces

# Projects, Workflows & Terminal Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/buzz-cli/src/commands/workflows.rs](crates/buzz-cli/src/commands/workflows.rs)
- [crates/buzz-core/src/lib.rs](crates/buzz-core/src/lib.rs)
- [crates/buzz-core/src/nip10.rs](crates/buzz-core/src/nip10.rs)
- [crates/buzz-workflow/src/schema.rs](crates/buzz-workflow/src/schema.rs)
- [desktop/src-tauri/crates/buzz-terminal/src/damage.rs](desktop/src-tauri/crates/buzz-terminal/src/damage.rs)
- [desktop/src-tauri/crates/buzz-terminal/tests/clusters.rs](desktop/src-tauri/crates/buzz-terminal/tests/clusters.rs)
- [desktop/src-tauri/src/commands/project_git.rs](desktop/src-tauri/src/commands/project_git.rs)
- [desktop/src-tauri/src/commands/project_git_exec.rs](desktop/src-tauri/src/commands/project_git_exec.rs)
- [desktop/src-tauri/src/commands/workflows.rs](desktop/src-tauri/src/commands/workflows.rs)
- [desktop/src-tauri/src/commands/workflows_tests.rs](desktop/src-tauri/src/commands/workflows_tests.rs)
- [desktop/src-tauri/src/events/workflows.rs](desktop/src-tauri/src/events/workflows.rs)
- [desktop/src-tauri/src/terminal_runtime.rs](desktop/src-tauri/src/terminal_runtime.rs)
- [desktop/src-tauri/src/terminal_transport.rs](desktop/src-tauri/src/terminal_transport.rs)
- [desktop/src/app/AppHuddleShell.tsx](desktop/src/app/AppHuddleShell.tsx)
- [desktop/src/app/AppShellChannelSurface.tsx](desktop/src/app/AppShellChannelSurface.tsx)
- [desktop/src/app/BuzzThemeSurfaces.tsx](desktop/src/app/BuzzThemeSurfaces.tsx)
- [desktop/src/features/agents/ui/AgentsScreen.tsx](desktop/src/features/agents/ui/AgentsScreen.tsx)
- [desktop/src/features/projects/hooks.ts](desktop/src/features/projects/hooks.ts)
- [desktop/src/features/projects/lib/projectBranches.test.mjs](desktop/src/features/projects/lib/projectBranches.test.mjs)
- [desktop/src/features/projects/lib/projectBranches.ts](desktop/src/features/projects/lib/projectBranches.ts)
- [desktop/src/features/projects/lib/projectCloneUrl.test.mjs](desktop/src/features/projects/lib/projectCloneUrl.test.mjs)
- [desktop/src/features/projects/lib/projectCloneUrl.ts](desktop/src/features/projects/lib/projectCloneUrl.ts)
- [desktop/src/features/projects/lib/projectRepoAvailability.test.mjs](desktop/src/features/projects/lib/projectRepoAvailability.test.mjs)
- [desktop/src/features/projects/lib/projectRepoAvailability.ts](desktop/src/features/projects/lib/projectRepoAvailability.ts)
- [desktop/src/features/projects/lib/projectRepoHost.ts](desktop/src/features/projects/lib/projectRepoHost.ts)
- [desktop/src/features/projects/ui/ProjectCards.tsx](desktop/src/features/projects/ui/ProjectCards.tsx)
- [desktop/src/features/projects/ui/ProjectCommitDetailPanel.tsx](desktop/src/features/projects/ui/ProjectCommitDetailPanel.tsx)
- [desktop/src/features/projects/ui/ProjectDetailFeedPanels.tsx](desktop/src/features/projects/ui/ProjectDetailFeedPanels.tsx)
- [desktop/src/features/projects/ui/ProjectDetailScreen.tsx](desktop/src/features/projects/ui/ProjectDetailScreen.tsx)
- [desktop/src/features/projects/ui/ProjectOverviewPanel.tsx](desktop/src/features/projects/ui/ProjectOverviewPanel.tsx)
- [desktop/src/features/projects/ui/ProjectPullRequestFilesChangedPanel.tsx](desktop/src/features/projects/ui/ProjectPullRequestFilesChangedPanel.tsx)
- [desktop/src/features/projects/ui/ProjectReadmePanel.tsx](desktop/src/features/projects/ui/ProjectReadmePanel.tsx)
- [desktop/src/features/projects/ui/ProjectRepositoryPanel.tsx](desktop/src/features/projects/ui/ProjectRepositoryPanel.tsx)
- [desktop/src/features/projects/ui/ProjectRepositorySource.tsx](desktop/src/features/projects/ui/ProjectRepositorySource.tsx)
- [desktop/src/features/projects/ui/ProjectWorkspaceTabList.tsx](desktop/src/features/projects/ui/ProjectWorkspaceTabList.tsx)
- [desktop/src/features/projects/ui/ProjectWorkspaceTabs.tsx](desktop/src/features/projects/ui/ProjectWorkspaceTabs.tsx)
- [desktop/src/features/projects/ui/ProjectsActivityFeed.tsx](desktop/src/features/projects/ui/ProjectsActivityFeed.tsx)
- [desktop/src/features/projects/ui/ProjectsIssuesList.tsx](desktop/src/features/projects/ui/ProjectsIssuesList.tsx)
- [desktop/src/features/projects/ui/ProjectsOverviewPanel.tsx](desktop/src/features/projects/ui/ProjectsOverviewPanel.tsx)
- [desktop/src/features/projects/ui/ProjectsPullRequestsList.tsx](desktop/src/features/projects/ui/ProjectsPullRequestsList.tsx)
- [desktop/src/features/projects/ui/ProjectsScreen.tsx](desktop/src/features/projects/ui/ProjectsScreen.tsx)
- [desktop/src/features/projects/ui/ProjectsToolbar.tsx](desktop/src/features/projects/ui/ProjectsToolbar.tsx)
- [desktop/src/features/projects/ui/ProjectsView.tsx](desktop/src/features/projects/ui/ProjectsView.tsx)
- [desktop/src/features/projects/ui/RepositoryCards.tsx](desktop/src/features/projects/ui/RepositoryCards.tsx)
- [desktop/src/features/projects/ui/projectDetailHelpers.ts](desktop/src/features/projects/ui/projectDetailHelpers.ts)
- [desktop/src/features/projects/ui/projectsViewWorkItems.ts](desktop/src/features/projects/ui/projectsViewWorkItems.ts)
- [desktop/src/features/projects/useCreateProject.ts](desktop/src/features/projects/useCreateProject.ts)
- [desktop/src/features/terminal/TerminalBootstrap.test.mjs](desktop/src/features/terminal/TerminalBootstrap.test.mjs)
- [desktop/src/features/terminal/TerminalBootstrap.tsx](desktop/src/features/terminal/TerminalBootstrap.tsx)
- [desktop/src/features/terminal/TerminalSubstrate.test.mjs](desktop/src/features/terminal/TerminalSubstrate.test.mjs)
- [desktop/src/features/terminal/TerminalSubstrate.tsx](desktop/src/features/terminal/TerminalSubstrate.tsx)
- [desktop/src/features/terminal/terminalRenderer.test.mjs](desktop/src/features/terminal/terminalRenderer.test.mjs)
- [desktop/src/features/terminal/terminalRenderer.ts](desktop/src/features/terminal/terminalRenderer.ts)
- [desktop/src/features/workflows/hooks.ts](desktop/src/features/workflows/hooks.ts)
- [desktop/src/features/workflows/ui/WorkflowActionsMenu.tsx](desktop/src/features/workflows/ui/WorkflowActionsMenu.tsx)
- [desktop/src/features/workflows/ui/WorkflowCard.tsx](desktop/src/features/workflows/ui/WorkflowCard.tsx)
- [desktop/src/features/workflows/ui/WorkflowDetailPanel.tsx](desktop/src/features/workflows/ui/WorkflowDetailPanel.tsx)
- [desktop/src/features/workflows/ui/WorkflowDialog.tsx](desktop/src/features/workflows/ui/WorkflowDialog.tsx)
- [desktop/src/features/workflows/ui/WorkflowFormBuilder.tsx](desktop/src/features/workflows/ui/WorkflowFormBuilder.tsx)
- [desktop/src/features/workflows/ui/WorkflowRunTrace.tsx](desktop/src/features/workflows/ui/WorkflowRunTrace.tsx)
- [desktop/src/features/workflows/ui/WorkflowStepCard.tsx](desktop/src/features/workflows/ui/WorkflowStepCard.tsx)
- [desktop/src/features/workflows/ui/WorkflowsView.tsx](desktop/src/features/workflows/ui/WorkflowsView.tsx)
- [desktop/src/features/workflows/ui/workflowDefinition.test.mjs](desktop/src/features/workflows/ui/workflowDefinition.test.mjs)
- [desktop/src/features/workflows/ui/workflowDefinition.ts](desktop/src/features/workflows/ui/workflowDefinition.ts)
- [desktop/src/features/workflows/ui/workflowFormTypes.test.mjs](desktop/src/features/workflows/ui/workflowFormTypes.test.mjs)
- [desktop/src/features/workflows/ui/workflowFormTypes.ts](desktop/src/features/workflows/ui/workflowFormTypes.ts)
- [desktop/src/shared/api/projectGit.ts](desktop/src/shared/api/projectGit.ts)
- [desktop/src/shared/api/tauriWorkflows.ts](desktop/src/shared/api/tauriWorkflows.ts)
- [desktop/src/shared/api/workflowTypes.ts](desktop/src/shared/api/workflowTypes.ts)
- [desktop/src/shared/hooks/useIncrementalMount.test.mjs](desktop/src/shared/hooks/useIncrementalMount.test.mjs)
- [desktop/src/shared/styles/globals/components.css](desktop/src/shared/styles/globals/components.css)
- [desktop/src/shared/styles/globals/terminal.css](desktop/src/shared/styles/globals/terminal.css)
- [desktop/src/shared/ui/sidebar.tsx](desktop/src/shared/ui/sidebar.tsx)
- [desktop/tests/e2e/project-commit-detail.spec.ts](desktop/tests/e2e/project-commit-detail.spec.ts)
- [desktop/tests/e2e/project-pr-review.spec.ts](desktop/tests/e2e/project-pr-review.spec.ts)
- [desktop/tests/e2e/sidebar-offcanvas-rail.spec.ts](desktop/tests/e2e/sidebar-offcanvas-rail.spec.ts)
- [desktop/tests/e2e/terminal-wheel.spec.ts](desktop/tests/e2e/terminal-wheel.spec.ts)
- [desktop/tests/e2e/workflows.spec.ts](desktop/tests/e2e/workflows.spec.ts)

</details>



This page covers three integrated technical surfaces in the Buzz desktop environment: the desktop **Projects** view and its secure Git execution subprocess layer, the **Workflows** automation system (backed by Tauri commands and the `buzz-workflow` crate), and the embedded **Terminal Substrate** (`TerminalBootstrap` and `buzz-terminal`).

---

## 1. Desktop Projects View & Git Substrate

The Projects subsystem provides a repository-centric workspace within the desktop client. It aggregates multi-repository snapshots, pull requests, issues, commit histories, and activity feeds into a cohesive view.

### UI Architecture & Components
The Projects view is anchored by `ProjectsView` [desktop/src/features/projects/ui/ProjectsView.tsx:111-147]() which manages filtering, search states, and view modes across community repositories. 

When a user selects a specific project or repository, the application mounts `ProjectDetailScreen` [desktop/src/features/projects/ui/ProjectDetailScreen.tsx:87-148](). This screen coordinates several sub-components:
- **Workspace Tabs (`WorkspaceTabs`)** [desktop/src/features/projects/ui/ProjectWorkspaceTabs.tsx:86-188](): Manages switching between code browsing (`RepositoryFilesPanel`), issues (`ProjectIssuesPanel`), pull requests (`PullRequestsPanel`), activity feeds (`ActivityPanel`), and commit details (`ProjectCommitDetailPanel`).
- **Repository Panel (`RepositoryFilesPanel`)** [desktop/src/features/projects/ui/ProjectRepositoryPanel.tsx:137-155](): Renders file trees, language detections, and inline commit metadata parsed from repository snapshots.

### Data Flow for Projects
The Projects view relies heavily on React Query hooks defined in `desktop/src/features/projects/hooks.ts` to fetch and manage data from the relay and local Git operations.

**Project Data Fetching:**
- `useProjectsQuery`: Fetches a list of all projects [desktop/src/features/projects/hooks.ts:70]().
- `useProjectQuery`: Fetches details for a specific project [desktop/src/features/projects/ui/ProjectDetailScreen.tsx:100]().
- `useProjectLocalRepositoriesQuery`: Retrieves information about local Git repositories associated with projects [desktop/src/features/projects/ui/ProjectsView.tsx:127-129]().
- `useRepoStateQuery`: Loads the trusted relay state to resolve a repository's live refs [desktop/src/features/projects/hooks.ts:182-201](). This uses `KIND_REPO_STATE` events.
- `useProjectIssuesQuery`: Fetches issues for a given repository, combining `KIND_GIT_ISSUE`, status, comment, and assignment events [desktop/src/features/projects/hooks.ts:203-229]().
- `useProjectPullRequestsQuery`: Fetches pull requests for a given repository, combining `KIND_GIT_PULL_REQUEST`, `KIND_GIT_PR_UPDATE`, status, comment, and assignment events [desktop/src/features/projects/hooks.ts:231-257]().

**Git Operations:**
- `getProjectLocalRepoDiff`, `getProjectRepoDiff`: Retrieve differences between local and remote repository states [desktop/src/features/projects/hooks.ts:9-10]().
- `getProjectLocalRepoSnapshot`, `getProjectRepoSnapshot`: Obtain snapshots of local and remote repositories [desktop/src/features/projects/hooks.ts:11-12]().
- `listProjectLocalRepositories`: Lists local repositories [desktop/src/features/projects/hooks.ts:13]().
- `useCloneProjectRepositoryMutation`, `usePullProjectLocalRepositoryMutation`, `usePushProjectLocalRepositoryMutation`: Handle mutations for cloning, pulling, and pushing local repositories [desktop/src/features/projects/repoSyncHooks]().

**Event Kinds:**
The Projects feature utilizes several custom Nostr event kinds:
- `KIND_GIT_ISSUE` (30618): For issues [desktop/src/features/projects/hooks.ts:17]().
- `KIND_GIT_PATCH` (30619): For patches [desktop/src/features/projects/hooks.ts:18]().
- `KIND_GIT_PULL_REQUEST` (30617): For pull requests [desktop/src/features/projects/hooks.ts:19]().
- `KIND_GIT_PR_UPDATE` (30621): For pull request updates [desktop/src/features/projects/hooks.ts:18]().
- `KIND_REPO_STATE` (30616): For repository state (branches, tags, head) [desktop/src/features/projects/hooks.ts:24]().
- `KIND_TEXT_NOTE` (1): Used for comments on issues and pull requests [desktop/src/features/projects/hooks.ts:25]().

### Secure Git Substructure (`project_git_exec.rs`)
Local and remote repository interactions (clone, fetch, push, pull, ls-remote) are handled via a secure Rust subprocess harness in `desktop/src-tauri/src/commands/project_git_exec.rs`.

To prevent private keys from leaking onto disk or into global Git configuration files, `run_git` [desktop/src-tauri/src/commands/project_git_exec.rs:63-129]() executes the system `git` binary with an isolated, environment-only authentication configuration:
1. **Global Config Neutralization**: Sets `GIT_CONFIG_GLOBAL` to `/dev/null` and strips inherited environment variables (`GIT_DIR`, `GIT_SSH_COMMAND`, etc.) [desktop/src-tauri/src/commands/project_git_exec.rs:131-148]().
2. **Credential Helper Injection**: For operations requiring credentials (`git-needs-credentials`), `NOSTR_PRIVATE_KEY` is injected strictly into the child process environment, mapping authentication requests to `git-credential-nostr` without storing secrets on disk [desktop/src-tauri/src/commands/project_git_exec.rs:171-181]().
3. **Timeouts**: Enforces hard wall-clock limits (`LOCAL_GIT_TIMEOUT` at 60s, `REMOTE_GIT_TIMEOUT` at 300s) via background pipe-draining threads to prevent subprocess deadlocks [desktop/src-tauri/src/commands/project_git_exec.rs:14-119]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User triggers Git Pull / Push"] --> B["Desktop UI invokes Tauri command"]
    end

    subgraph "Code Entity Space"
        B["`usePullProjectLocalRepositoryMutation` / `usePushProjectLocalRepositoryMutation`"] --> C["`project_git::pull_project_local_repository` / `project_git::push_project_local_repository`"]
        C --> D["`project_git_exec::run_git`"]
        D --> E["`configure_git_auth()` removes global config"]
        E --> F["Injects `NOSTR_PRIVATE_KEY` env var"]
        F --> G["Spawns system `git` with `git-credential-nostr`"]
        G --> H["Git subprocess executes via Stdio pipes"]
    end

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
```

*Sources: [desktop/src/features/projects/ui/ProjectsView.tsx:111-147](), [desktop/src/features/projects/ui/ProjectDetailScreen.tsx:87-148](), [desktop/src/features/projects/ui/ProjectWorkspaceTabs.tsx:86-188](), [desktop/src/features/projects/ui/ProjectRepositoryPanel.tsx:137-155](), [desktop/src-tauri/src/commands/project_git_exec.rs:1-183](), [desktop/src/features/projects/hooks.ts:70](), [desktop/src/features/projects/ui/ProjectDetailScreen.tsx:100](), [desktop/src/features/projects/ui/ProjectsView.tsx:127-129](), [desktop/src/features/projects/hooks.ts:182-201](), [desktop/src/features/projects/hooks.ts:203-229](), [desktop/src/features/projects/hooks.ts:231-257](), [desktop/src/features/projects/hooks.ts:9-10](), [desktop/src/features/projects/hooks.ts:11-12](), [desktop/src/features/projects/hooks.ts:13](), [desktop/src/features/projects/repoSyncHooks](), [desktop/src/features/projects/hooks.ts:17](), [desktop/src/features/projects/hooks.ts:18](), [desktop/src/features/projects/hooks.ts:19](), [desktop/src/features/projects/hooks.ts:24](), [desktop/src/features/projects/hooks.ts:25](), [desktop/src-tauri/src/commands/project_git.rs]()*

---

## 2. Workflows UI & `buzz-workflow` Engine

Workflows provide channel-scoped automations driven by Nostr event definitions and executed by the backend workflow engine.

### UI Components
The main entry point for workflows is `WorkflowsView` [desktop/src/features/workflows/ui/WorkflowsView.tsx](). This component displays a list of workflows, allows creation via `WorkflowDialog` [desktop/src/features/workflows/ui/WorkflowDialog.tsx](), and shows individual workflow details in `WorkflowDetailPanel` [desktop/src/features/workflows/ui/WorkflowDetailPanel.tsx](). Workflows are represented by `WorkflowCard` [desktop/src/features/workflows/ui/WorkflowCard.tsx]() components. The `WorkflowFormBuilder` [desktop/src/features/workflows/ui/WorkflowFormBuilder.tsx]() handles the creation and editing of workflow definitions.

### Protocol & Tauri Commands (`workflows.rs`)
Workflows are stored on the relay as **kind `30620`** replaceable events. The event content contains the raw YAML definition; tags include `#d` (workflow UUID) and `#h` (channel scoping) [desktop/src-tauri/src/commands/workflows.rs:15-41]().

The Tauri backend exposes workflow state through command handlers in `desktop/src-tauri/src/commands/workflows.rs` [desktop/src-tauri/src/commands/workflows.rs:91-196]():
- `get_channel_workflows`: Queries the relay for kind `30620` events filtered by `#h` [desktop/src-tauri/src/commands/workflows.rs:91-106]().
- `get_channels_workflows`: Batches queries across multiple channel IDs in chunks of 128 (`WORKFLOW_QUERY_CHANNEL_BATCH_SIZE`) to ensure compatibility with older relay filter limits while avoiding NIP-01 multi-value narrowing bugs [desktop/src-tauri/src/commands/workflows.rs:111-140](). The `channel_workflow_filter_batches` function handles this batching [desktop/src-tauri/src/commands/workflows.rs:155-160]().
- `get_workflow`: Fetches a single workflow by its `workflow_id` (d-tag) [desktop/src-tauri/src/commands/workflows.rs:178-196]().

The `WorkflowWire` struct [desktop/src-tauri/src/commands/workflows.rs:29-41]() defines the data structure for workflows as expected by the desktop frontend, mirroring `RawWorkflow` in `desktop/src/shared/api/tauriWorkflows.ts` [desktop/src/shared/api/tauriWorkflows.ts](). It includes `id`, `revision`, `name`, `owner_pubkey`, `channel_id`, `definition` (parsed YAML), `status`, `created_at`, and `updated_at`.

### Engine Implementation (`buzz-workflow`)
The `buzz-workflow` crate manages sequential execution, variable substitution, and triggers [crates/buzz-core/src/lib.rs]().

- **`WorkflowEngine`**: Core struct holding a database pool (`Db`), configuration limits (`WorkflowConfig`), an in-memory last-fired timestamp map for interval triggers, and a short-TTL Moka cache (`workflow_cache`) keyed by `(CommunityId, Uuid)` [crates/buzz-core/src/lib.rs]().
- **Authority Gates (SEC-006)**: Because workflows execute with their owner's standing authority long after definition creation, `check_owner_authority` re-verifies that the owner is an active member of the channel—and holds `owner` or `admin` roles if the workflow employs exfiltration-capable actions like `call_webhook` [crates/buzz-core/src/lib.rs]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Incoming event or schedule trigger"] --> B["Workflow engine evaluates triggers"]
    end

    subgraph "Code Entity Space"
        B["`buzz-relay` event processing"] --> C["`buzz-workflow::WorkflowEngine::on_event()`"]
        C --> D["`buzz-workflow::WorkflowEngine::check_owner_authority()`"]
        D --> E["Database role lookup `get_member_role()`"]
        E --> F["Sequential execution via `executor::execute()`"]
        F --> G["Side-effects dispatched via `ActionSink`"]
    end

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
```

*Sources: [desktop/src-tauri/src/commands/workflows.rs:15-196](), [crates/buzz-core/src/lib.rs](), [desktop/src/features/workflows/ui/WorkflowsView.tsx](), [desktop/src/features/workflows/ui/WorkflowDialog.tsx](), [desktop/src/features/workflows/ui/WorkflowDetailPanel.tsx](), [desktop/src/features/workflows/ui/WorkflowCard.tsx](), [desktop/src/features/workflows/ui/WorkflowFormBuilder.tsx](), [desktop/src-tauri/src/commands/workflows.rs:111-140](), [desktop/src-tauri/src/commands/workflows.rs:155-160](), [desktop/src-tauri/src/commands/workflows.rs:178-196](), [desktop/src-tauri/src/commands/workflows.rs:29-41](), [desktop/src/shared/api/tauriWorkflows.ts]()*

---

## 3. Embedded Terminal Substrate

The desktop client includes an embedded terminal substrate that permits running shell commands, workspace debugging, and project git operations directly inside the Tauri application shell.

### Implementation & Bootstrap
The terminal substrate centers around the `TerminalBootstrap` component [desktop/src/features/terminal/TerminalBootstrap.tsx]() and `TerminalSubstrate` [desktop/src/features/terminal/TerminalSubstrate.tsx]().

- **Shell Provisioning**: Coordinates with the Tauri backend to spawn pseudoterminals (PTEs) configured with environment overrides appropriate for the current project context.
- **Context Integration**: Binds terminal sessions to active community directories or project worktrees, ensuring custom commands execute with correct working directories and auth variables.
- **`useOpenProjectTerminal`**: A hook [desktop/src/features/projects/ui/useOpenProjectTerminal.ts]() that provides functionality to open a terminal session for a specific project, passing the project's `repoAddress` and `localPath` to the terminal. This is used in `ProjectsView` [desktop/src/features/projects/ui/ProjectsView.tsx:83]() and `ProjectDetailScreen` [desktop/src/features/projects/ui/ProjectDetailScreen.tsx:60]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User clicks 'Open Terminal' in Project View"] --> B["Desktop UI invokes terminal opening logic"]
    end

    subgraph "Code Entity Space"
        B["`useOpenProjectTerminal`"] --> C["`TerminalBootstrap`"]
        C --> D["Tauri backend (Rust)"]
        D --> E["Spawns pseudoterminal (PTE)"]
        E --> F["Configures environment with project context"]
        F --> G["Terminal session starts with correct CWD and auth"]
    end

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
```

*Sources: [desktop/src/features/terminal/TerminalBootstrap.tsx](), [desktop/src/features/terminal/TerminalSubstrate.tsx](), [desktop/src/features/projects/ui/useOpenProjectTerminal.ts](), [desktop/src/features/projects/ui/ProjectsView.tsx:83](), [desktop/src/features/projects/ui/ProjectDetailScreen.tsx:60]()*

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/buzz-acp/README.md](crates/buzz-acp/README.md)
- [crates/buzz-acp/src/acp.rs](crates/buzz-acp/src/acp.rs)
- [crates/buzz-acp/src/config.rs](crates/buzz-acp/src/config.rs)
- [crates/buzz-acp/src/edit_routing.rs](crates/buzz-acp/src/edit_routing.rs)
- [crates/buzz-acp/src/lib.rs](crates/buzz-acp/src/lib.rs)
- [crates/buzz-acp/src/pool.rs](crates/buzz-acp/src/pool.rs)
- [crates/buzz-acp/src/queue.rs](crates/buzz-acp/src/queue.rs)
- [crates/buzz-acp/src/relay.rs](crates/buzz-acp/src/relay.rs)
- [crates/buzz-acp/src/scope.rs](crates/buzz-acp/src/scope.rs)
- [crates/buzz-acp/src/session_model_channel.md](crates/buzz-acp/src/session_model_channel.md)
- [crates/buzz-acp/src/session_model_thread.md](crates/buzz-acp/src/session_model_thread.md)
- [crates/buzz-acp/src/setup_mode.rs](crates/buzz-acp/src/setup_mode.rs)
- [crates/buzz-acp/src/usage.rs](crates/buzz-acp/src/usage.rs)
- [crates/buzz-agent/README.md](crates/buzz-agent/README.md)
- [crates/buzz-agent/src/agent.rs](crates/buzz-agent/src/agent.rs)
- [crates/buzz-agent/src/catalog.rs](crates/buzz-agent/src/catalog.rs)
- [crates/buzz-agent/src/config.rs](crates/buzz-agent/src/config.rs)
- [crates/buzz-agent/src/handoff.rs](crates/buzz-agent/src/handoff.rs)
- [crates/buzz-agent/src/lib.rs](crates/buzz-agent/src/lib.rs)
- [crates/buzz-agent/src/llm.rs](crates/buzz-agent/src/llm.rs)
- [crates/buzz-agent/src/permission.rs](crates/buzz-agent/src/permission.rs)
- [crates/buzz-agent/src/types.rs](crates/buzz-agent/src/types.rs)
- [crates/buzz-agent/src/wire.rs](crates/buzz-agent/src/wire.rs)
- [crates/buzz-agent/tests/bin/fake_mcp.rs](crates/buzz-agent/tests/bin/fake_mcp.rs)
- [crates/buzz-agent/tests/common/mod.rs](crates/buzz-agent/tests/common/mod.rs)
- [crates/buzz-agent/tests/databricks_oauth.rs](crates/buzz-agent/tests/databricks_oauth.rs)
- [crates/buzz-agent/tests/fake_llm.rs](crates/buzz-agent/tests/fake_llm.rs)
- [crates/buzz-agent/tests/permission_boundary.rs](crates/buzz-agent/tests/permission_boundary.rs)
- [crates/buzz-agent/tests/regressions.rs](crates/buzz-agent/tests/regressions.rs)
- [crates/buzz-relay/src/handlers/command_executor.rs](crates/buzz-relay/src/handlers/command_executor.rs)
- [crates/buzz-relay/src/workflow_sink.rs](crates/buzz-relay/src/workflow_sink.rs)
- [crates/buzz-workflow/src/action_sink.rs](crates/buzz-workflow/src/action_sink.rs)
- [crates/buzz-workflow/src/executor.rs](crates/buzz-workflow/src/executor.rs)
- [crates/buzz-workflow/src/lib.rs](crates/buzz-workflow/src/lib.rs)
- [desktop/src-tauri/src/commands/agent_models_databricks.rs](desktop/src-tauri/src/commands/agent_models_databricks.rs)
- [desktop/src-tauri/src/commands/agent_models_discovery_config.rs](desktop/src-tauri/src/commands/agent_models_discovery_config.rs)
- [desktop/src-tauri/src/commands/agent_models_openrouter.rs](desktop/src-tauri/src/commands/agent_models_openrouter.rs)
- [desktop/src-tauri/src/commands/agent_models_tests.rs](desktop/src-tauri/src/commands/agent_models_tests.rs)
- [desktop/src/features/agents/ui/buzzAgentConfig.ts](desktop/src/features/agents/ui/buzzAgentConfig.ts)
- [desktop/src/shared/lib/configNudge.test.mjs](desktop/src/shared/lib/configNudge.test.mjs)
- [desktop/src/shared/lib/configNudge.ts](desktop/src/shared/lib/configNudge.ts)
- [desktop/src/shared/ui/config-nudge-attachment.tsx](desktop/src/shared/ui/config-nudge-attachment.tsx)
- [docs/MCP_DRIVEN_HOOKS.md](docs/MCP_DRIVEN_HOOKS.md)

</details>



The Agent System is a multi-layered stack designed to run Large Language Models (LLMs) as autonomous participants within the Buzz ecosystem. It bridges high-level user personas and team configurations with low-level process management and the **Agent Control Protocol (ACP)**.

The system is divided into three primary domains:
1.  **The Harness & Runner (`buzz-acp`, `buzz-agent`)**: The execution environment that manages the ACP wire protocol and translates LLM capabilities into Nostr actions.
2.  **Managed Agents (Desktop Backend)**: The Tauri-based lifecycle manager that discovers runtimes, manages child processes (PIDs, logs), and persists agent state in the local Nest.
3.  **Agent UI & Observation (Desktop Frontend)**: The React-based interface for interacting with agents, viewing their thoughts via the observer feed, and managing their configurations.

## System Architecture Overview

The following diagram illustrates the flow from a user's interaction in the Desktop UI down to the LLM execution in the harness, linking natural language concepts to their code entities.

### Full Agent Stack Flow
```mermaid
graph TD
    subgraph "Desktop Application (Tauri/React)"
        UI["AgentSessionTranscriptList / ObserverFeed"] -- "Tauri Command" --> CMD["commands/agents.rs"]
        CMD -- "Process Spawn" --> MA["managed_agents::runtime"]
        MA -- "Config Injection" --> NEST[".agents/nest"]
    end

    subgraph "Harness Layer (Rust)"
        MA -- "Spawn Process" --> ACP["buzz_acp::runtime::AgentRuntime"]
        ACP -- "Nostr Events" --> RELAY["buzz_acp::relay::HarnessRelay"]
        ACP -- "ACP Protocol (stdio)" --> AGENT["buzz_acp::acp::AcpClient"]
    end

    subgraph "Execution Layer"
        AGENT -- "Tool Calls" --> MCP["buzz_agent::mcp::McpRegistry"]
        AGENT -- "Inference" --> LLM["buzz_agent::llm::Llm"]
    end

    NEST -.-> MA
    RELAY -.-> ACP
```
Sources: [crates/buzz-acp/src/lib.rs:8-13](), [desktop/src-tauri/src/managed_agents/runtime.rs:70-73](), [desktop/src/features/agents/ui/AgentSessionTranscriptList.tsx:78-143]()

## Subsystems

### 4.1 [buzz-acp Harness & buzz-agent LLM Runner](#4.1)
The **Harness** (`buzz-acp`) acts as the agent's nervous system. It connects to Nostr relays, listens for messages in authorized channels using an event loop, and manages a pool of agent instances via `AgentPool` [crates/buzz-acp/src/pool.rs:6-18](). It translates Nostr events into ACP commands using `AcpClient` [crates/buzz-acp/src/acp.rs:148-171](). The **Runner** (`buzz-agent`) is the LLM-specific implementation that handles provider authentication, context window management, and Model Context Protocol (MCP) tool integration via `McpRegistry` [crates/buzz-agent/src/mcp.rs]().

*   **Key Entities**: `AgentPool` [crates/buzz-acp/src/pool.rs:51-54](), `AcpClient` [crates/buzz-acp/src/acp.rs:148-171](), `TurnUsage` [crates/buzz-acp/src/usage.rs:28-29](), `Llm` [crates/buzz-agent/src/llm.rs:40-53]().
*   For details, see [buzz-acp Harness & buzz-agent LLM Runner](#4.1).

Sources: [crates/buzz-acp/src/lib.rs:42-45](), [crates/buzz-acp/src/pool.rs:120-144](), [crates/buzz-acp/src/acp.rs:24-24](), [crates/buzz-agent/src/llm.rs:40-53]()

### 4.2 [Managed Agents: Lifecycle & Discovery](#4.2)
Managed Agents are agent processes controlled directly by the Buzz Desktop application. The system handles **Discovery** (finding installed runtimes via `KNOWN_ACP_RUNTIMES`), **Readiness** checks, and **Lifecycle** management (spawning, heartbeats, and sweeping orphaned processes via `sweep_orphaned_agent_processes` [desktop/src-tauri/src/managed_agents/runtime.rs:91-94]()). The desktop side manages the mapping of persona snapshots to active ACP runtimes.

*   **Key Entities**: `RawManagedAgent` [desktop/src/shared/api/tauri.ts:114-158](), `ManagedAgentPairRuntime` [desktop/src-tauri/src/managed_agents/runtime.rs:7-13]().
*   For details, see [Managed Agents: Lifecycle & Discovery](#4.2).

Sources: [desktop/src-tauri/src/managed_agents/runtime.rs:70-75](), [desktop/src-tauri/src/managed_agents/runtime.rs:136-166](), [desktop/src/shared/api/tauri.ts:172-200]()

### 4.3 [Personas, Teams & Agent Configuration](#4.3)
Agents are instantiated from **Personas**—blueprints containing system prompts, model preferences, and environment variables. Configuration includes author gates (`RespondTo` [crates/buzz-acp/src/config.rs:98-105]()) and permission mode settings (`PermissionMode` [crates/buzz-acp/src/config.rs:126-148]()) for tool execution. The system reconciles these configurations during the spawn process in `sync_managed_agent_processes` [desktop/src-tauri/src/managed_agents/runtime.rs:107-110]().

*   **Key Entities**: `MockPersonaSeed` [desktop/src/testing/e2eBridge.ts:159-176](), `RawAcpRuntimeCatalogEntry` [desktop/src/shared/api/tauri.ts:172-200](), `Config` [crates/buzz-acp/src/config.rs:220-220]().
*   For details, see [Personas, Teams & Agent Configuration](#4.3).

Sources: [desktop/src/testing/e2eBridge.ts:159-176](), [desktop/src-tauri/src/managed_agents/runtime.rs:107-110](), [crates/buzz-acp/src/config.rs:98-105](), [crates/buzz-acp/src/config.rs:126-148]()

### 4.4 [Agent Session UI & Observer Feed](#4.4)
The frontend provides transparency into agent operations. The **Observer Feed** renders telemetry via observer frames, allowing users to see an agent's internal thought process. The `AgentSessionTranscriptList` groups events into readable turns. Active agent stores drive sidebar working badges to indicate when an agent is processing [desktop/src/testing/e2eBridge.ts:42-48]().

*   **Key Entities**: `AgentSessionTranscriptList`, `useAgentObserverIngestion` [desktop/src/app/AppShell.tsx:53-53]().
*   For details, see [Agent Session UI & Observer Feed](#4.4).

Sources: [desktop/src/testing/e2eBridge.ts:42-48](), [desktop/src/app/AppShell.tsx:50-53]()

## Code Entity Map

The following table maps conceptual agent states to the code symbols that manage them in the harness and runner.

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **ACP Client** | `AcpClient` | [crates/buzz-acp/src/acp.rs:148-171]() |
| **Agent Pool** | `AgentPool` | [crates/buzz-acp/src/pool.rs:51-54]() |
| **Managed Agent Record** | `ManagedAgentRecord` | [desktop/src-tauri/src/managed_agents/runtime.rs:7-13]() |
| **Event Queue** | `EventQueue` | [crates/buzz-acp/src/queue.rs:200-200]() |
| **Session State** | `SessionState` | [crates/buzz-acp/src/pool.rs:130-147]() |
| **MCP Server Config** | `McpServer` | [crates/buzz-acp/src/acp.rs:35-42]() |
| **Turn Usage** | `TurnUsage` | [crates/buzz-acp/src/usage.rs:28-29]() |
| **LLM Runner** | `Llm` | [crates/buzz-agent/src/llm.rs:40-53]() |
| **Agent Configuration** | `Config` | [crates/buzz-agent/src/config.rs:220-220]() |
| **Permission Mode** | `PermissionMode` | [crates/buzz-acp/src/config.rs:126-148]() |

Sources: [crates/buzz-acp/src/acp.rs:24-34](), [crates/buzz-acp/src/pool.rs:6-18](), [crates/buzz-acp/src/queue.rs:47-47](), [desktop/src-tauri/src/managed_agents/runtime.rs:7-13](), [crates/buzz-agent/src/llm.rs:40-53](), [crates/buzz-agent/src/config.rs:220-220](), [crates/buzz-acp/src/config.rs:126-148]()

### Process Lifecycle State Machine
```mermaid
stateDiagram-v2
    state "buzz-acp Harness" as Harness
    state "buzz-agent LLM Runner" as Runner

    [*] --> Harness : "Desktop spawns buzz-acp"
    Harness --> AcpClientSpawn : "buzz_acp::acp::AcpClient::spawn()"
    AcpClientSpawn --> Runner : "buzz-agent process"
    Runner --> AcpClientInitialize : "buzz_acp::acp::AcpClient::initialize()"
    AcpClientInitialize --> Harness : "Initialized"

    Harness --> SessionNew : "buzz_acp::acp::AcpClient::session_new()"
    SessionNew --> Runner : "Session created"
    Runner --> SessionPrompt : "buzz_acp::acp::AcpClient::session_prompt_with_idle_timeout()"
    SessionPrompt --> Runner : "buzz_agent::llm::Llm::complete()"

    Runner --> StopReason : "buzz_acp::acp::StopReason"
    StopReason --> Harness : "EndTurn / Cancelled"

    Harness --> PublishPresence : "buzz_acp::publish_presence()"
    PublishPresence --> [*] : "online/away/offline"

    Harness --> [*] : "buzz-acp exits"
    Runner --> [*] : "buzz-agent exits"
```
Sources: [crates/buzz-acp/src/lib.rs:88-119](), [crates/buzz-acp/src/pool.rs:5-18](), [desktop/src-tauri/src/managed_agents/runtime.rs:70-75](), [crates/buzz-acp/src/acp.rs:148-171](), [crates/buzz-agent/src/llm.rs:87-94]()

---

# Page: buzz-acp Harness & buzz-agent LLM Runner

# buzz-acp Harness & buzz-agent LLM Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/buzz-acp/README.md](crates/buzz-acp/README.md)
- [crates/buzz-acp/src/acp.rs](crates/buzz-acp/src/acp.rs)
- [crates/buzz-acp/src/base_prompt.md](crates/buzz-acp/src/base_prompt.md)
- [crates/buzz-acp/src/config.rs](crates/buzz-acp/src/config.rs)
- [crates/buzz-acp/src/edit_routing.rs](crates/buzz-acp/src/edit_routing.rs)
- [crates/buzz-acp/src/engram_fetch.rs](crates/buzz-acp/src/engram_fetch.rs)
- [crates/buzz-acp/src/lib.rs](crates/buzz-acp/src/lib.rs)
- [crates/buzz-acp/src/pool.rs](crates/buzz-acp/src/pool.rs)
- [crates/buzz-acp/src/queue.rs](crates/buzz-acp/src/queue.rs)
- [crates/buzz-acp/src/relay.rs](crates/buzz-acp/src/relay.rs)
- [crates/buzz-acp/src/scope.rs](crates/buzz-acp/src/scope.rs)
- [crates/buzz-acp/src/session_model_channel.md](crates/buzz-acp/src/session_model_channel.md)
- [crates/buzz-acp/src/session_model_thread.md](crates/buzz-acp/src/session_model_thread.md)
- [crates/buzz-acp/src/setup_mode.rs](crates/buzz-acp/src/setup_mode.rs)
- [crates/buzz-acp/src/usage.rs](crates/buzz-acp/src/usage.rs)
- [crates/buzz-agent/README.md](crates/buzz-agent/README.md)
- [crates/buzz-agent/src/agent.rs](crates/buzz-agent/src/agent.rs)
- [crates/buzz-agent/src/catalog.rs](crates/buzz-agent/src/catalog.rs)
- [crates/buzz-agent/src/config.rs](crates/buzz-agent/src/config.rs)
- [crates/buzz-agent/src/handoff.rs](crates/buzz-agent/src/handoff.rs)
- [crates/buzz-agent/src/lib.rs](crates/buzz-agent/src/lib.rs)
- [crates/buzz-agent/src/llm.rs](crates/buzz-agent/src/llm.rs)
- [crates/buzz-agent/src/llm_fqn_tests.rs](crates/buzz-agent/src/llm_fqn_tests.rs)
- [crates/buzz-agent/src/model_capabilities.rs](crates/buzz-agent/src/model_capabilities.rs)
- [crates/buzz-agent/src/permission.rs](crates/buzz-agent/src/permission.rs)
- [crates/buzz-agent/src/types.rs](crates/buzz-agent/src/types.rs)
- [crates/buzz-agent/src/wire.rs](crates/buzz-agent/src/wire.rs)
- [crates/buzz-agent/tests/bin/fake_mcp.rs](crates/buzz-agent/tests/bin/fake_mcp.rs)
- [crates/buzz-agent/tests/common/mod.rs](crates/buzz-agent/tests/common/mod.rs)
- [crates/buzz-agent/tests/databricks_oauth.rs](crates/buzz-agent/tests/databricks_oauth.rs)
- [crates/buzz-agent/tests/fake_llm.rs](crates/buzz-agent/tests/fake_llm.rs)
- [crates/buzz-agent/tests/fqn_capabilities.rs](crates/buzz-agent/tests/fqn_capabilities.rs)
- [crates/buzz-agent/tests/permission_boundary.rs](crates/buzz-agent/tests/permission_boundary.rs)
- [crates/buzz-agent/tests/regressions.rs](crates/buzz-agent/tests/regressions.rs)
- [crates/buzz-relay/src/handlers/command_executor.rs](crates/buzz-relay/src/handlers/command_executor.rs)
- [crates/buzz-relay/src/workflow_sink.rs](crates/buzz-relay/src/workflow_sink.rs)
- [crates/buzz-workflow/src/action_sink.rs](crates/buzz-workflow/src/action_sink.rs)
- [crates/buzz-workflow/src/executor.rs](crates/buzz-workflow/src/executor.rs)
- [crates/buzz-workflow/src/lib.rs](crates/buzz-workflow/src/lib.rs)
- [desktop/src-tauri/src/commands/agent_models_databricks.rs](desktop/src-tauri/src/commands/agent_models_databricks.rs)
- [desktop/src-tauri/src/commands/agent_models_discovery_config.rs](desktop/src-tauri/src/commands/agent_models_discovery_config.rs)
- [desktop/src-tauri/src/commands/agent_models_openrouter.rs](desktop/src-tauri/src/commands/agent_models_openrouter.rs)
- [desktop/src-tauri/src/commands/agent_models_tests.rs](desktop/src-tauri/src/commands/agent_models_tests.rs)
- [desktop/src-tauri/src/managed_agents/nest.rs](desktop/src-tauri/src/managed_agents/nest.rs)
- [desktop/src-tauri/src/managed_agents/nest/tests.rs](desktop/src-tauri/src/managed_agents/nest/tests.rs)
- [desktop/src-tauri/src/managed_agents/nest_agents.md](desktop/src-tauri/src/managed_agents/nest_agents.md)
- [desktop/src/features/agents/AGENTS.md](desktop/src/features/agents/AGENTS.md)
- [desktop/src/features/agents/lib/agentCardModelLabel.test.mjs](desktop/src/features/agents/lib/agentCardModelLabel.test.mjs)
- [desktop/src/features/agents/lib/formatAgentModelLabel.ts](desktop/src/features/agents/lib/formatAgentModelLabel.ts)
- [desktop/src/features/agents/ui/buzzAgentConfig.ts](desktop/src/features/agents/ui/buzzAgentConfig.ts)
- [desktop/src/features/agents/ui/modelCapabilities.ts](desktop/src/features/agents/ui/modelCapabilities.ts)
- [desktop/src/features/agents/ui/modelCapabilitiesCorpus.test.mjs](desktop/src/features/agents/ui/modelCapabilitiesCorpus.test.mjs)
- [desktop/src/shared/lib/configNudge.test.mjs](desktop/src/shared/lib/configNudge.test.mjs)
- [desktop/src/shared/lib/configNudge.ts](desktop/src/shared/lib/configNudge.ts)
- [desktop/src/shared/ui/config-nudge-attachment.tsx](desktop/src/shared/ui/config-nudge-attachment.tsx)
- [docs/MCP_DRIVEN_HOOKS.md](docs/MCP_DRIVEN_HOOKS.md)
- [docs/nips/NIP-AE.md](docs/nips/NIP-AE.md)
- [scripts/model-capabilities.json](scripts/model-capabilities.json)
- [scripts/normative-corpus.json](scripts/normative-corpus.json)

</details>



The Agent System in Buzz relies on two primary Rust components to bridge the Nostr protocol with Large Language Models (LLMs): `buzz-acp` and `buzz-agent`. Together, they implement the **Agent Control Protocol (ACP)**, a JSON-RPC based wire protocol that enables long-running, stateful interactions between the Buzz harness and various LLM backends, supported by the `buzz-dev-mcp` MCP server for workspace tooling.

---

## 1. buzz-acp: The Harness

`buzz-acp` acts as the bridge between the Nostr relay mesh and the local agent process. It manages the lifecycle of agent subprocesses, handles channel discovery, and implements the event loop that transforms Nostr events into structured agent prompts.

### Channel Discovery and Event Loop
The harness subscribes to events based on the configured `SubscribeMode` (e.g., `Mentions`, `All`, or `Config`) [crates/buzz-acp/src/config.rs:54-59](). When a relevant event is received via `HarnessRelay` [crates/buzz-acp/src/relay.rs:1-23](), it is placed into a per-channel queue managed by `EventQueue` [crates/buzz-acp/src/queue.rs:1-7](). The `QueuedEvent` struct holds details like `channel_id`, `scope`, `event`, `received_at`, `prompt_tag`, and `edit` information [crates/buzz-acp/src/queue.rs:100-116]().

The event queue handles concurrency using two primary dedup modes [crates/buzz-acp/src/config.rs:62-65]():
*   **Drop** (default): While a prompt is in-flight for a channel, new events for that channel are silently dropped (debug-logged). Events for other channels queue normally [crates/buzz-acp/src/queue.rs:11-14]().
*   **Queue**: All events accumulate and are batched on the next flush cycle into a `FlushBatch` [crates/buzz-acp/src/queue.rs:14-15]().

The queue also defines `MAX_PENDING_PER_SCOPE` (500 events per session scope) and `MAX_PENDING_PER_CHANNEL` (500 events across all scopes of a channel) to prevent unbounded backlogs [crates/buzz-acp/src/queue.rs:27-42](). Events are drained into batches with a `MAX_BATCH_EVENTS` limit of 50 [crates/buzz-acp/src/queue.rs:81-82]().

### Author Gate and Security
Before an event triggers a turn, it must pass the inbound author gate defined by `RespondTo` [crates/buzz-acp/src/config.rs:98-105]():
*   `OwnerOnly`: Only the agent's registered owner (resolved via `BUZZ_AUTH_TAG` NIP-OA attestation or `--agent-owner`) is permitted [crates/buzz-acp/src/lib.rs:151-171](). This is the default [crates/buzz-acp/src/config.rs:101-101]().
*   `Allowlist`: Owner plus an explicit set of pubkeys defined in allowlists [crates/buzz-acp/src/config.rs:102-102]().
*   `Anyone`: Open access without author filtering [crates/buzz-acp/src/config.rs:103-103]().
*   `Nobody`: Heartbeat-only mode where all inbound events are dropped [crates/buzz-acp/src/config.rs:104-104]().

The `MultipleEventHandling` enum [crates/buzz-acp/src/config.rs:68-90]() defines how new mentions are handled while a turn is in-flight: `Queue`, `Steer`, `Interrupt`, or `OwnerInterrupt`. `Steer` is the default mid-turn delivery path [crates/buzz-acp/src/config.rs:78-78]().

### Heartbeat, Parallel Agents & Base Prompt
The harness coordinates periodic heartbeats to keep idle sessions active and manage parallel task executions through `AgentPool` [crates/buzz-acp/src/pool.rs:1-21](). The `AgentPool` manages `OwnedAgent` instances, each encapsulating an `AcpClient` [crates/buzz-acp/src/pool.rs:1-21](). It uses a `JoinSet` for in-flight tasks and an `mpsc` channel for results [crates/buzz-acp/src/pool.rs:7-10]().

Each agent process receives a standardized instruction set from the embedded base prompt (`base_prompt.md`), instructing it to use the `buzz` CLI as its primary tool for channel interaction, pull requests, and workspace state manipulation [crates/buzz-acp/src/base_prompt.md:1-26](). The base prompt also details communication patterns like mentions and callback mentions [crates/buzz-acp/src/base_prompt.md:43-55]().

Sources: `[crates/buzz-acp/src/lib.rs:151-171]()`, `[crates/buzz-acp/src/config.rs:54-105]`, `[crates/buzz-acp/src/queue.rs:1-116]()`, `[crates/buzz-acp/src/pool.rs:1-21]()`, `[crates/buzz-acp/src/base_prompt.md:1-55]()`, `[crates/buzz-acp/src/relay.rs:1-23]()`.

---

## 2. buzz-agent: The LLM Runner

`buzz-agent` is the ACP-compliant runner that interacts with LLM providers (Anthropic, OpenAI, Databricks). It manages conversation history, token bounds, and tool dispatch.

### ACP Wire Protocol & Provider Support
The runner communicates with the harness over standard input/output using JSON-RPC 2.0 (NDJSON) [crates/buzz-acp/src/acp.rs:1-3](). The `AcpClient` [crates/buzz-acp/src/acp.rs:144-148]() manages this communication. Core protocol methods include:
*   `initialize`: Protocol version negotiation and capability exchange [crates/buzz-acp/src/acp.rs:133-142](). The `PROTOCOL_VERSION` is 2 [crates/buzz-agent/src/config.rs:3-3]().
*   `session/new`: Creates a new conversation context with system prompts and MCP server configurations [crates/buzz-acp/src/acp.rs:7-7](). `McpServer` [crates/buzz-acp/src/acp.rs:36-42]() defines the structure for these server configurations.
*   `session/prompt`: Sends user messages and receives streaming responses until a `StopReason` (`EndTurn`, `Cancelled`, `MaxTokens`, `MaxTurnRequests`, `Refusal`) is reached [crates/buzz-acp/src/acp.rs:55-84]().

`buzz-agent` normalizes interactions across providers via `Llm::complete` [crates/buzz-agent/src/llm.rs:87-94](). A key feature is `ThinkingEffort`, which maps generalized effort levels to provider-specific parameters [crates/buzz-agent/src/config.rs:18-30]():
*   **Anthropic**: Mapped via `anthropic_budget_tokens` and adaptive effort strings [crates/buzz-agent/src/config.rs:36-74](). `normalize_effort_for_anthropic_route` handles specific Anthropic requirements [crates/buzz-agent/src/config.rs:155-159]().
*   **OpenAI**: Mapped via `openai_effort_str` for reasoning models [crates/buzz-agent/src/config.rs:47-58](). `resolve_openai_effort` handles mapping requested effort to supported levels [crates/buzz-agent/src/config.rs:89-143]().
*   **Databricks / DatabricksV2**: Dynamically routed to Anthropic Messages, OpenAI Responses, or MLflow Chat Completions based on model family [crates/buzz-agent/src/llm.rs:126-160](). Databricks uses `DATABRICKS_CLIENT_ID` for OAuth [crates/buzz-agent/src/llm.rs:19-22]().

The `Llm` struct [crates/buzz-agent/src/llm.rs:40-53]() manages the HTTP client, auto-upgrade logic for OpenAI APIs, and token authentication via `TokenSource` [crates/buzz-agent/src/llm.rs:9-9]().

### Model Capabilities & MCP Tool Integration
The agent operates as an MCP client via `McpRegistry` [crates/buzz-agent/src/agent.rs:15-16](), registering local tools and enforcing security bounds. It includes execution safeguards such as `MAX_TOOL_CALLS_PER_TURN` (default 5) [crates/buzz-agent/src/config.rs:13](), result size limits (`MAX_TOOL_RESULT_BYTES`) [crates/buzz-agent/src/config.rs:10](), and a `reply-guard` that reminds agents to publish deliverables to Buzz before ending a turn [crates/buzz-agent/src/agent.rs:82-93](). The `is_buzz_reply_call` function [crates/buzz-agent/src/agent.rs:106-108]() checks if a tool call is an attempt to publish a reply.

The `PermissionMode` enum [crates/buzz-acp/src/config.rs:118-148]() defines how agents handle tool permissions, ranging from `Default` to `BypassPermissions` or `Plan`.

Sources: `[crates/buzz-acp/src/acp.rs:1-84]()`, `[crates/buzz-acp/src/acp.rs:133-142]()`, `[crates/buzz-acp/src/acp.rs:144-148]()`, `[crates/buzz-acp/src/config.rs:118-148]()`, `[crates/buzz-agent/src/llm.rs:87-160]()`, `[crates/buzz-agent/src/llm.rs:19-22]()`, `[crates/buzz-agent/src/llm.rs:40-53]()`, `[crates/buzz-agent/src/config.rs:3-74]`, `[crates/buzz-agent/src/config.rs:89-143]()`, `[crates/buzz-agent/src/config.rs:155-159]()`, `[crates/buzz-agent/src/agent.rs:15-93]()`, `[crates/buzz-agent/src/agent.rs:106-108]()`.

---

## 3. buzz-dev-mcp: Developer Tooling

`buzz-dev-mcp` is a specialized MCP server bundled with Buzz that exposes workspace utilities, file inspection helpers, and git integrations. It works in tandem with the `buzz` CLI, which agents invoke as their primary execution substrate for repository management, message composition, and workflow automation. The `BUZZ_PI_ACP_NAME` constant refers to `buzz-pi-acp` [crates/buzz-acp/src/acp.rs:29-29](), indicating its role in the ACP ecosystem. The `nest_agents.md` file [desktop/src-tauri/src/managed_agents/nest_agents.md]() and `nest_skill.md` [desktop/src-tauri/src/managed_agents/nest.rs:44-44]() provide default content for agent configuration and skills within the Buzz Nest (`~/.buzz`) [desktop/src-tauri/src/managed_agents/nest.rs:1-5]().

Sources: `[crates/buzz-acp/src/base_prompt.md:8-26]()`, `[crates/buzz-acp/src/acp.rs:29-29]()`, `[desktop/src-tauri/src/managed_agents/nest.rs:1-5]()`, `[desktop/src-tauri/src/managed_agents/nest.rs:44-44]()`, `[desktop/src-tauri/src/managed_agents/nest_agents.md]()`.

---

## System Architecture Diagrams

### ACP Request/Response Flow
This diagram maps Natural Language operations to the concrete Rust code entities in `buzz-acp` and `buzz-agent`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["'Hey Agent, list files'"]
    end

    subgraph "Code Entity Space (buzz-acp & buzz-agent)"
        Relay["HarnessRelay (crates/buzz-acp/src/relay.rs)"]
        Queue["EventQueue (crates/buzz-acp/src/queue.rs)"]
        Pool["AgentPool (crates/buzz-acp/src/pool.rs)"]
        Client["AcpClient (crates/buzz-acp/src/acp.rs)"]
        RunCtx["execute_calls (crates/buzz-agent/src/agent.rs)"]
        Llm["Llm::complete (crates/buzz-agent/src/llm.rs)"]
        McpRegistry["McpRegistry (crates/buzz-agent/src/mcp.rs)"]
    end

    UserMsg -- "Nostr Event" --> Relay
    Relay -- "QueuedEvent" --> Queue
    Queue -- "FlushBatch" --> Pool
    Pool -- "JSON-RPC session/prompt" --> Client
    Client -- "NDJSON over stdin" --> RunCtx
    RunCtx -- "Tool Calls" --> McpRegistry
    RunCtx -- "LLM Request" --> Llm
    Llm -- "Provider API" --> LLM_API["Anthropic/OpenAI API"]
    McpRegistry -- "buzz-dev-mcp" --> BuzzDevMcp["buzz-dev-mcp (crates/buzz-dev-mcp)"]
```
Sources: `[crates/buzz-acp/src/relay.rs]()`, `[crates/buzz-acp/src/queue.rs]()`, `[crates/buzz-acp/src/pool.rs]()`, `[crates/buzz-acp/src/acp.rs]()`, `[crates/buzz-agent/src/agent.rs]()`, `[crates/buzz-agent/src/llm.rs]()`, `[crates/buzz-agent/src/mcp.rs]()`.

### Agent Lifecycle & Session Management
This diagram illustrates how `buzz-acp` maintains state across multiple session scopes and tracks agent capabilities.

```mermaid
graph LR
    subgraph "buzz-acp Harness"
        Pool["AgentPool (crates/buzz-acp/src/pool.rs)"]
        State["SessionState (crates/buzz-acp/src/pool.rs)"]
        subgraph "OwnedAgent (crates/buzz-acp/src/pool.rs)"
            AcpClient["AcpClient (crates/buzz-acp/src/acp.rs)"]
            Caps["AgentModelCapabilities (crates/buzz-acp/src/pool.rs)"]
        end
    end

    Pool -- "Manages" --> OwnedAgent
    OwnedAgent -- "Holds" --> AcpClient
    OwnedAgent -- "Stores" --> Caps
    
    State -- "Maps SessionScope to session_id" --> Sessions["sessions HashMap (crates/buzz-acp/src/pool.rs)"]
    State -- "Tracks turn counts per scope" --> Turns["turn_counts HashMap (crates/buzz-acp/src/pool.rs)"]
    State -- "Stores core prompt sections" --> CoreSections["core_sections HashMap (crates/buzz-acp/src/pool.rs)"]
    State -- "Stores channel canvas metadata" --> ChannelCanvas["channel_canvas_sections HashMap (crates/buzz-acp/src/pool.rs)"]
    
    AcpClient -- "session/new" --> State
    AcpClient -- "session/prompt" --> Turns
    AcpClient -- "initialize" --> Caps
```
Sources: `[crates/buzz-acp/src/pool.rs:119-147]`, `[crates/buzz-acp/src/acp.rs:141-166]()`, `[crates/buzz-acp/src/pool.rs:95-110]()`.

---

# Page: Managed Agents: Lifecycle & Discovery

# Managed Agents: Lifecycle & Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/nextest.toml](.config/nextest.toml)
- [crates/buzz-acp/TESTING.md](crates/buzz-acp/TESTING.md)
- [crates/buzz-acp/src/acp/system_prompt_tests.rs](crates/buzz-acp/src/acp/system_prompt_tests.rs)
- [crates/buzz-acp/src/pool/pi_prompt_tests.rs](crates/buzz-acp/src/pool/pi_prompt_tests.rs)
- [crates/buzz-acp/src/pool/system_prompt_tests.rs](crates/buzz-acp/src/pool/system_prompt_tests.rs)
- [desktop/playwright.config.ts](desktop/playwright.config.ts)
- [desktop/public/harness-logos/CREDITS.md](desktop/public/harness-logos/CREDITS.md)
- [desktop/public/harness-logos/devin.svg](desktop/public/harness-logos/devin.svg)
- [desktop/public/harness-logos/pi.svg](desktop/public/harness-logos/pi.svg)
- [desktop/scripts/check-file-sizes.mjs](desktop/scripts/check-file-sizes.mjs)
- [desktop/src-tauri/src/commands/agent_config.rs](desktop/src-tauri/src/commands/agent_config.rs)
- [desktop/src-tauri/src/commands/agent_config_tests.rs](desktop/src-tauri/src/commands/agent_config_tests.rs)
- [desktop/src-tauri/src/commands/agent_discovery.rs](desktop/src-tauri/src/commands/agent_discovery.rs)
- [desktop/src-tauri/src/commands/agent_models.rs](desktop/src-tauri/src/commands/agent_models.rs)
- [desktop/src-tauri/src/commands/agents.rs](desktop/src-tauri/src/commands/agents.rs)
- [desktop/src-tauri/src/commands/mesh_llm.rs](desktop/src-tauri/src/commands/mesh_llm.rs)
- [desktop/src-tauri/src/lib.rs](desktop/src-tauri/src/lib.rs)
- [desktop/src-tauri/src/managed_agents/config_bridge/reader_tests.rs](desktop/src-tauri/src/managed_agents/config_bridge/reader_tests.rs)
- [desktop/src-tauri/src/managed_agents/config_bridge/reader_tests_ext.rs](desktop/src-tauri/src/managed_agents/config_bridge/reader_tests_ext.rs)
- [desktop/src-tauri/src/managed_agents/discovery.rs](desktop/src-tauri/src/managed_agents/discovery.rs)
- [desktop/src-tauri/src/managed_agents/discovery/presets.rs](desktop/src-tauri/src/managed_agents/discovery/presets.rs)
- [desktop/src-tauri/src/managed_agents/discovery/tests.rs](desktop/src-tauri/src/managed_agents/discovery/tests.rs)
- [desktop/src-tauri/src/managed_agents/discovery/tests/codex_version.rs](desktop/src-tauri/src/managed_agents/discovery/tests/codex_version.rs)
- [desktop/src-tauri/src/managed_agents/env_vars.rs](desktop/src-tauri/src/managed_agents/env_vars.rs)
- [desktop/src-tauri/src/managed_agents/env_vars/tests.rs](desktop/src-tauri/src/managed_agents/env_vars/tests.rs)
- [desktop/src-tauri/src/managed_agents/mod.rs](desktop/src-tauri/src/managed_agents/mod.rs)
- [desktop/src-tauri/src/managed_agents/readiness.rs](desktop/src-tauri/src/managed_agents/readiness.rs)
- [desktop/src-tauri/src/managed_agents/relay_mesh.rs](desktop/src-tauri/src/managed_agents/relay_mesh.rs)
- [desktop/src-tauri/src/managed_agents/reserved_env_keys.rs](desktop/src-tauri/src/managed_agents/reserved_env_keys.rs)
- [desktop/src-tauri/src/managed_agents/restore.rs](desktop/src-tauri/src/managed_agents/restore.rs)
- [desktop/src-tauri/src/managed_agents/runtime.rs](desktop/src-tauri/src/managed_agents/runtime.rs)
- [desktop/src-tauri/src/managed_agents/runtime/tests.rs](desktop/src-tauri/src/managed_agents/runtime/tests.rs)
- [desktop/src-tauri/src/managed_agents/types.rs](desktop/src-tauri/src/managed_agents/types.rs)
- [desktop/src-tauri/src/mesh_llm/catalog.rs](desktop/src-tauri/src/mesh_llm/catalog.rs)
- [desktop/src-tauri/src/mesh_llm/coordinator.rs](desktop/src-tauri/src/mesh_llm/coordinator.rs)
- [desktop/src-tauri/src/mesh_llm/discovery.rs](desktop/src-tauri/src/mesh_llm/discovery.rs)
- [desktop/src-tauri/src/mesh_llm/mod.rs](desktop/src-tauri/src/mesh_llm/mod.rs)
- [desktop/src-tauri/src/mesh_llm/mod_tests.rs](desktop/src-tauri/src/mesh_llm/mod_tests.rs)
- [desktop/src-tauri/src/mesh_llm/recovery.rs](desktop/src-tauri/src/mesh_llm/recovery.rs)
- [desktop/src/app/AppShell.tsx](desktop/src/app/AppShell.tsx)
- [desktop/src/features/agents/ui/runtimeAvailabilityWarning.test.mjs](desktop/src/features/agents/ui/runtimeAvailabilityWarning.test.mjs)
- [desktop/src/features/channels/ui/ChannelScreenHeader.tsx](desktop/src/features/channels/ui/ChannelScreenHeader.tsx)
- [desktop/src/features/chat/ui/ChatHeader.tsx](desktop/src/features/chat/ui/ChatHeader.tsx)
- [desktop/src/features/mesh-compute/ui/MeshComputeSettingsCard.tsx](desktop/src/features/mesh-compute/ui/MeshComputeSettingsCard.tsx)
- [desktop/src/features/messages/ui/AudioMessageAttachment.tsx](desktop/src/features/messages/ui/AudioMessageAttachment.tsx)
- [desktop/src/features/onboarding/ui/RuntimeIcon.tsx](desktop/src/features/onboarding/ui/RuntimeIcon.tsx)
- [desktop/src/features/onboarding/ui/presetLogos.test.mjs](desktop/src/features/onboarding/ui/presetLogos.test.mjs)
- [desktop/src/features/settings/ui/harnessCatalogCopy.test.mjs](desktop/src/features/settings/ui/harnessCatalogCopy.test.mjs)
- [desktop/src/features/settings/ui/harnessCatalogCopy.ts](desktop/src/features/settings/ui/harnessCatalogCopy.ts)
- [desktop/src/features/settings/ui/harnessGalleryLogic.test.mjs](desktop/src/features/settings/ui/harnessGalleryLogic.test.mjs)
- [desktop/src/features/sidebar/ui/AppSidebar.tsx](desktop/src/features/sidebar/ui/AppSidebar.tsx)
- [desktop/src/features/sidebar/ui/CustomChannelSection.tsx](desktop/src/features/sidebar/ui/CustomChannelSection.tsx)
- [desktop/src/features/sidebar/ui/SidebarSection.tsx](desktop/src/features/sidebar/ui/SidebarSection.tsx)
- [desktop/src/shared/api/tauri.ts](desktop/src/shared/api/tauri.ts)
- [desktop/src/shared/api/tauriMesh.ts](desktop/src/shared/api/tauriMesh.ts)
- [desktop/src/shared/api/types.ts](desktop/src/shared/api/types.ts)
- [desktop/src/shared/ui/config-nudge-attachment.test.mjs](desktop/src/shared/ui/config-nudge-attachment.test.mjs)
- [desktop/src/testing/e2eBridge.ts](desktop/src/testing/e2eBridge.ts)
- [desktop/tests/e2e/empty-edit-delete.spec.ts](desktop/tests/e2e/empty-edit-delete.spec.ts)
- [desktop/tests/e2e/huddle-transcription.spec.ts](desktop/tests/e2e/huddle-transcription.spec.ts)
- [desktop/tests/e2e/mesh-compute.spec.ts](desktop/tests/e2e/mesh-compute.spec.ts)
- [desktop/tests/e2e/voice-note.spec.ts](desktop/tests/e2e/voice-note.spec.ts)
- [desktop/tests/helpers/bridge.ts](desktop/tests/helpers/bridge.ts)

</details>



Managed Agents are agent processes spawned and orchestrated directly by the Buzz desktop application. Unlike remote agents that connect to a relay independently, Managed Agents are lifecycle-bound to the desktop app, which handles their configuration, binary discovery, process supervision, readiness checks, mesh-LLM shared compute, and health monitoring.

## ACP Runtime Discovery

Buzz uses a discovery system to locate Agent Control Protocol (ACP) compatible runtimes on the user's system. This allows the app to support various backends like Goose, Claude Code, or the native `buzz-agent` without requiring manual path configuration for every tool.

### Discovery Mechanism
The discovery process relies on `KNOWN_ACP_RUNTIMES`, a static catalog of supported agent harnesses [desktop/src-tauri/src/managed_agents/discovery.rs:20-20](). For each runtime, Buzz performs:

1.  **Standard Path Probing**: Checks common binary locations including Homebrew, Linuxbrew, and platform-specific shims like `mise`, `asdf`, `volta`, and `bun` [desktop/src-tauri/src/managed_agents/discovery.rs:59-66](). On Windows, it probes `%APPDATA%\npm`, `%LOCALAPPDATA%\Programs\OpenAI\Codex`, and `%USERPROFILE%\goose` [desktop/src-tauri/src/managed_agents/discovery.rs:68-88]().
2.  **Login Shell Probing**: Executes a login shell (via `login_shell_path`) to resolve binaries that are only available in the user's interactive environment, particularly useful for NVM-managed Node.js versions [desktop/src-tauri/src/managed_agents/discovery.rs:21-22]().
3.  **Auth Status Probing**: For runtimes requiring authentication, Buzz uses `auth_status_cache` to determine if the user is logged into the underlying CLI [desktop/src-tauri/src/managed_agents/discovery.rs:11-11]().

### Runtime Catalog Entity Space
The following diagram bridges the logical runtime concepts to the `RawAcpRuntimeCatalogEntry` fields used to communicate availability to the React frontend.

Title: ACP Runtime Discovery Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["HarnessIdentity"]
        B["BinaryDiscovery"]
        C["AuthStatus"]
        D["InstallCapability"]
        E["LLMEnvironment"]
    end

    subgraph "CodeEntitySpace"
        ID["id: string"]
        LABEL["label: string"]
        BPATH["binary_path: string | null"]
        ASTA["auth_status: AuthStatus"]
        CINST["can_auto_install: boolean"]
        MEV["model_env_var: string | null"]
        PEV["provider_env_var: string | null"]

        A --> ID
        A --> LABEL
        B --> BPATH
        C --> ASTA
        D --> CINST
        E --> MEV
        E --> PEV
    end
```
Sources: [desktop/src/shared/api/tauri.ts:172-200](), [desktop/src-tauri/src/managed_agents/discovery.rs:1-30](), [desktop/src-tauri/src/managed_agents/types.rs:16-93]()

## Persona Snapshots & Instance Configuration

Managed Agents are derived from **Personas**, but they maintain their own instance-specific state and environmental parameters.

*   **Persona Snapshots**: Definitions created from an `AgentDefinition` can be folded into instance records via `AgentDefinition::into_agent_record` [desktop/src-tauri/src/managed_agents/types.rs:121-138]() and backed by `backfill_persona_snapshots` [desktop/src-tauri/src/lib.rs:83-83]().
*   **Persona Drift**: Buzz tracks if an agent's configuration has drifted from its source persona using `persona_drift_state` [desktop/src-tauri/src/managed_agents/runtime.rs:123-141](). If the persona's content hash changes, the agent is marked as `persona_out_of_date` [desktop/src/shared/api/tauri.ts:136-136]().
*   **Config Bridge**: The `config_bridge` translates desktop-side configuration into the specific environment variables or files required by the ACP harness [desktop/src-tauri/src/managed_agents/mod.rs]().
*   **Logging**: Every managed agent has its output redirected to a log file located at `managed_agent_log_path` [desktop/src-tauri/src/managed_agents/runtime.rs:9-9]().

Sources: [desktop/src-tauri/src/managed_agents/types.rs:121-138](), [desktop/src-tauri/src/managed_agents/runtime.rs:123-141](), [desktop/src-tauri/src/lib.rs:81-87]()

## Process Management & Lifecycle

Managed Agents are spawned as child processes of the Tauri application. Buzz maintains a strict ownership model to ensure that one instance of Buzz does not interfere with agents managed by another instance.

### Ownership & Orphan Sweeping
Buzz stamps every spawned agent with a marker to identify its parent instance.

*   **Orphan Sweep**: On launch, Buzz scans the system process table via `sweep_orphaned_agent_processes` [desktop/src-tauri/src/managed_agents/runtime.rs:91-95]().
*   **Instance Matching**: It checks if a process has a Buzz marker via `process_has_buzz_marker` [desktop/src-tauri/src/managed_agents/runtime.rs:83-86](). If the marker matches a previous instance that is no longer running, it terminates the process via `terminate_untracked_pair_runtime` [desktop/src-tauri/src/managed_agents/runtime.rs:83-86]().
*   **PGID Signaling**: On Unix, Buzz uses `resolve_pgids_and_kill` to send signals to the entire Process Group (PGID) [desktop/src-tauri/src/managed_agents/runtime.rs:97-98](). This ensures that if a harness (like `goose`) spawns its own sub-processes for tool execution, the entire tree is cleaned up.

### Readiness Checks
Before an agent is considered ready, it must pass checks defined in `managed_agents/readiness.rs`. These include:
*   **Command Resolution**: The harness binary must be found via `resolve_command` [desktop/src-tauri/src/managed_agents/runtime.rs:10-10]().
*   **CLI Probing**: Specific harnesses may undergo a `cli_probe` to verify version compatibility or internal state [desktop/src-tauri/src/managed_agents/readiness/cli_probe.rs]().
*   **Spawn Key Refusal**: If an agent lacks the necessary keys or configuration to authenticate with the relay, it may be held in a `spawn_key_refusal` state [desktop/src-tauri/src/managed_agents/runtime.rs:10-11]().

Title: Managed Agent Process Lifecycle
```mermaid
sequenceDiagram
    participant T as "TauriAppState"
    participant S as "managed_agents::lifecycle"
    participant P as "OSProcessPGID"
    participant R as "managed_agents::readiness"

    T->>S: "start_managed_agent_runtime(pubkey)"
    S->>R: "valid_agent_runtime_receipt()"
    R-->>S: "Ready"
    S->>P: "Command::spawn() with PGID"
    Note over P: "Environment: BUZZ_INSTANCE_ID"
    S->>S: "Track PID in ManagedAgentPairRuntime"
    
    Note over T,P: "Supervision: process_is_running()"
    
    T->>S: "stop_managed_agent_runtime()"
    S->>P: "terminate_process() via PGID"
    P-->>S: "SIGTERM/SIGKILL"
    S->>T: "Update Status to Stopped"
```
Sources: [desktop/src-tauri/src/managed_agents/runtime.rs:40-110](), [desktop/src-tauri/src/lib.rs:80-87](), [desktop/src/shared/api/tauri.ts:114-158]()

## Mesh-LLM Shared Compute

When the `mesh-llm` feature is compiled in, Buzz enables distributed local LLM execution capabilities across the agent network.

*   **Big-Stack Tokio Runtime**: Because mesh-llm asynchronous inference chains exceed Tokio's default 2 MiB thread stacks, Buzz initializes an 8 MiB worker stack runtime via `tokio::runtime::Builder` using `MESH_WORKER_STACK_SIZE` [desktop/src-tauri/src/lib.rs:103-118]().
*   **Mesh Preflight Checks**: Before spawning local agent pairs that utilize mesh compute models, `ensure_relay_mesh_for_record` validates model availability and mesh node readiness [desktop/src-tauri/src/commands/agents.rs:61-77]().

Title: Process Lifecycle and Mesh Compute Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        W["WorkerStackAllocation"]
        M["MeshPreflightValidation"]
        O["OrphanProcessSweeping"]
    end

    subgraph "CodeEntitySpace"
        MSIZE["MESH_WORKER_STACK_SIZE"]
        ENMESH["ensure_relay_mesh_for_record"]
        SWEEP["sweep_orphaned_agent_processes"]

        W --> MSIZE
        M --> ENMESH
        O --> SWEEP
    end
```
Sources: [desktop/src-tauri/src/lib.rs:103-124](), [desktop/src-tauri/src/commands/agents.rs:61-77](), [desktop/src-tauri/src/managed_agents/runtime.rs:91-95]()

## Multi-Phase Restore-on-Launch

When the desktop app starts, lifecycle hooks trigger a series of backend reconciliations.

1.  **Phase 1: Nest Validation**: Buzz ensures the "Nest" (the local directory for agent data and logs) is intact via `ensure_nest` [desktop/src-tauri/src/lib.rs:81-81]().
2.  **Phase 2: Orphan Sweep**: The app calls `sweep_orphaned_agent_processes` to clear the workspace of dead processes from previous sessions [desktop/src-tauri/src/managed_agents/runtime.rs:91-95]().
3.  **Phase 3: Runtime Reconciliation**: `reconcile_managed_agent_runtimes` compares the desired state from the database with the live process state [desktop/src-tauri/src/lib.rs:82-82]().
4.  **Phase 4: Auto-Restart**: For agents where `start_on_app_launch` is true [desktop/src/shared/api/tauri.ts:151-152](), Buzz attempts to spawn them automatically.

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Discovery** | `KNOWN_ACP_RUNTIMES` | The authoritative list of ACP runtimes Buzz knows how to probe [desktop/src-tauri/src/managed_agents/discovery.rs:20-20](). |
| **Workspace Key** | `workspace_pair_key` | Generates a unique key for an agent instance bound to a specific relay [desktop/src-tauri/src/managed_agents/runtime.rs:148-158](). |
| **Instance Reaper** | `reap_dead_instance_agents` | Background task that cleans up process metadata when agents exit unexpectedly [desktop/src-tauri/src/managed_agents/runtime.rs:100-101](). |
| **Path Augmentation** | `build_augmented_path` | Dynamically builds the PATH for agent processes to include managed tool directories [desktop/src-tauri/src/managed_agents/runtime/path.rs:19-19](). |

Sources: [desktop/src-tauri/src/managed_agents/discovery.rs:1-178](), [desktop/src-tauri/src/managed_agents/runtime.rs:1-180](), [desktop/src/shared/api/tauri.ts:114-158](), [desktop/src-tauri/src/lib.rs:1-100]()

---

# Page: Personas, Teams & Agent Configuration

# Personas, Teams & Agent Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/buzz-acp/src/base_prompt.md](crates/buzz-acp/src/base_prompt.md)
- [crates/buzz-acp/src/engram_fetch.rs](crates/buzz-acp/src/engram_fetch.rs)
- [crates/buzz-test-client/tests/e2e_managed_agent.rs](crates/buzz-test-client/tests/e2e_managed_agent.rs)
- [crates/buzz-test-client/tests/e2e_persona.rs](crates/buzz-test-client/tests/e2e_persona.rs)
- [desktop/src-tauri/src/app_state.rs](desktop/src-tauri/src/app_state.rs)
- [desktop/src-tauri/src/commands/agents_deploy.rs](desktop/src-tauri/src/commands/agents_deploy.rs)
- [desktop/src-tauri/src/commands/agents_tests.rs](desktop/src-tauri/src/commands/agents_tests.rs)
- [desktop/src-tauri/src/commands/personas/mod.rs](desktop/src-tauri/src/commands/personas/mod.rs)
- [desktop/src-tauri/src/event_sync_tests.rs](desktop/src-tauri/src/event_sync_tests.rs)
- [desktop/src-tauri/src/managed_agents/global_config/tests.rs](desktop/src-tauri/src/managed_agents/global_config/tests.rs)
- [desktop/src-tauri/src/managed_agents/nest.rs](desktop/src-tauri/src/managed_agents/nest.rs)
- [desktop/src-tauri/src/managed_agents/nest/tests.rs](desktop/src-tauri/src/managed_agents/nest/tests.rs)
- [desktop/src-tauri/src/managed_agents/nest_agents.md](desktop/src-tauri/src/managed_agents/nest_agents.md)
- [desktop/src-tauri/src/managed_agents/persona_events.rs](desktop/src-tauri/src/managed_agents/persona_events.rs)
- [desktop/src-tauri/src/managed_agents/persona_events/tests.rs](desktop/src-tauri/src/managed_agents/persona_events/tests.rs)
- [desktop/src-tauri/src/managed_agents/personas.rs](desktop/src-tauri/src/managed_agents/personas.rs)
- [desktop/src-tauri/src/managed_agents/personas/tests.rs](desktop/src-tauri/src/managed_agents/personas/tests.rs)
- [desktop/src-tauri/src/managed_agents/reconcile.rs](desktop/src-tauri/src/managed_agents/reconcile.rs)
- [desktop/src-tauri/src/managed_agents/reconcile/tests.rs](desktop/src-tauri/src/managed_agents/reconcile/tests.rs)
- [desktop/src-tauri/src/managed_agents/storage.rs](desktop/src-tauri/src/managed_agents/storage.rs)
- [desktop/src-tauri/src/managed_agents/team_repair.rs](desktop/src-tauri/src/managed_agents/team_repair.rs)
- [desktop/src-tauri/src/managed_agents/teams.rs](desktop/src-tauri/src/managed_agents/teams.rs)
- [desktop/src-tauri/src/migration.rs](desktop/src-tauri/src/migration.rs)
- [desktop/src-tauri/src/migration_tests.rs](desktop/src-tauri/src/migration_tests.rs)
- [desktop/src-tauri/src/secret_store.rs](desktop/src-tauri/src/secret_store.rs)
- [desktop/src/features/agents/lib/catalog.test.mjs](desktop/src/features/agents/lib/catalog.test.mjs)
- [desktop/src/features/agents/lib/teamPersonas.test.mjs](desktop/src/features/agents/lib/teamPersonas.test.mjs)
- [desktop/src/features/agents/lib/useBotRecents.test.mjs](desktop/src/features/agents/lib/useBotRecents.test.mjs)
- [desktop/src/features/agents/lib/useBotRecents.ts](desktop/src/features/agents/lib/useBotRecents.ts)
- [desktop/src/features/agents/ui/AgentConfigFields.tsx](desktop/src/features/agents/ui/AgentConfigFields.tsx)
- [desktop/src/features/agents/ui/AgentDefaultsEditor.tsx](desktop/src/features/agents/ui/AgentDefaultsEditor.tsx)
- [desktop/src/features/agents/ui/AgentDefinitionDialog.tsx](desktop/src/features/agents/ui/AgentDefinitionDialog.tsx)
- [desktop/src/features/agents/ui/AgentHarnessField.tsx](desktop/src/features/agents/ui/AgentHarnessField.tsx)
- [desktop/src/features/agents/ui/AgentInstanceEditDialog.tsx](desktop/src/features/agents/ui/AgentInstanceEditDialog.tsx)
- [desktop/src/features/agents/ui/EditAgentAdvancedFields.tsx](desktop/src/features/agents/ui/EditAgentAdvancedFields.tsx)
- [desktop/src/features/agents/ui/EnvVarsEditor.test.mjs](desktop/src/features/agents/ui/EnvVarsEditor.test.mjs)
- [desktop/src/features/agents/ui/EnvVarsEditor.tsx](desktop/src/features/agents/ui/EnvVarsEditor.tsx)
- [desktop/src/features/agents/ui/PersonaAdvancedFields.tsx](desktop/src/features/agents/ui/PersonaAdvancedFields.tsx)
- [desktop/src/features/agents/ui/PersonaDropdownField.tsx](desktop/src/features/agents/ui/PersonaDropdownField.tsx)
- [desktop/src/features/agents/ui/PersonaModelCombobox.tsx](desktop/src/features/agents/ui/PersonaModelCombobox.tsx)
- [desktop/src/features/agents/ui/PersonaProviderApiKeyField.tsx](desktop/src/features/agents/ui/PersonaProviderApiKeyField.tsx)
- [desktop/src/features/agents/ui/agentConfigControls.test.mjs](desktop/src/features/agents/ui/agentConfigControls.test.mjs)
- [desktop/src/features/agents/ui/agentConfigControls.tsx](desktop/src/features/agents/ui/agentConfigControls.tsx)
- [desktop/src/features/agents/ui/agentConfigFieldsContract.test.mjs](desktop/src/features/agents/ui/agentConfigFieldsContract.test.mjs)
- [desktop/src/features/agents/ui/agentConfigOptions.test.mjs](desktop/src/features/agents/ui/agentConfigOptions.test.mjs)
- [desktop/src/features/agents/ui/agentConfigOptions.tsx](desktop/src/features/agents/ui/agentConfigOptions.tsx)
- [desktop/src/features/agents/ui/agentInstanceEditPinning.test.mjs](desktop/src/features/agents/ui/agentInstanceEditPinning.test.mjs)
- [desktop/src/features/agents/ui/editAgentProviderDiscovery.test.mjs](desktop/src/features/agents/ui/editAgentProviderDiscovery.test.mjs)
- [desktop/src/features/agents/ui/personaRuntimeModel.ts](desktop/src/features/agents/ui/personaRuntimeModel.ts)
- [desktop/src/features/agents/ui/relayMeshModelPicker.ts](desktop/src/features/agents/ui/relayMeshModelPicker.ts)
- [desktop/src/features/agents/ui/usePersonaModelDiscovery.test.mjs](desktop/src/features/agents/ui/usePersonaModelDiscovery.test.mjs)
- [desktop/src/features/agents/ui/usePersonaModelDiscovery.ts](desktop/src/features/agents/ui/usePersonaModelDiscovery.ts)
- [desktop/src/features/agents/ui/useRequiredCredentialState.ts](desktop/src/features/agents/ui/useRequiredCredentialState.ts)
- [desktop/tests/e2e/agent-readiness-screenshots.spec.ts](desktop/tests/e2e/agent-readiness-screenshots.spec.ts)
- [desktop/tests/e2e/edit-agent.spec.ts](desktop/tests/e2e/edit-agent.spec.ts)
- [desktop/tests/e2e/global-agent-config-screenshots.spec.ts](desktop/tests/e2e/global-agent-config-screenshots.spec.ts)
- [desktop/tests/e2e/persona-env-vars.spec.ts](desktop/tests/e2e/persona-env-vars.spec.ts)
- [desktop/tests/e2e/persona-model-combobox-screenshots.spec.ts](desktop/tests/e2e/persona-model-combobox-screenshots.spec.ts)
- [docs/nips/NIP-AE.md](docs/nips/NIP-AE.md)
- [docs/nips/NIP-AP.md](docs/nips/NIP-AP.md)

</details>



This section details the data models and implementation for **Personas** (blueprints for agents) and **Teams** (logical groupings of personas). It covers how these definitions are persisted, their representation in the **Buzz Nest**, the mechanisms for sharing them via Nostr events (NIP-AP), the desktop Tauri command bridge, agent snapshots, env var layering, agent dialogs/config fields, and the `examples/` directory (`countdown-bot`, `meadow-core` persona pack).

## 1. The Persona Data Model & `.persona.md` Format

A **Persona** is a reusable template used to instantiate Managed Agents. Unlike a running agent, which has a specific Nostr identity (pubkey) and process ID, a persona defines the blueprint: system prompts, model preferences, environment variables, and name pools.

### Implementation: `AgentDefinition`
The core Rust data structure is `AgentDefinition`, representing both built-in personas and user-created personas [desktop/src-tauri/src/managed_agents/personas.rs:8-16]().

| Field | Description |
| :--- | :--- |
| `id` | A unique UUID v4 identifier or `builtin:` prefixed string [desktop/src-tauri/src/managed_agents/personas.rs:13]() |
| `display_name` | The human-readable name of the persona [desktop/src-tauri/src/managed_agents/personas.rs:9]() |
| `system_prompt` | The core instructions provided to the LLM [desktop/src-tauri/src/managed_agents/personas.rs:11]() |
| `runtime` | The preferred ACP runtime ID (e.g., `buzz-agent`) [desktop/src-tauri/src/managed_agents/personas.rs:15]() |
| `model` | The specific LLM model ID (e.g., `gpt-4o`) [desktop/src-tauri/src/managed_agents/personas.rs:16]() |
| `name_pool` | A list of random names used when instantiating new agents [desktop/src-tauri/src/managed_agents/personas.rs:12]() |

**Sources:** [desktop/src-tauri/src/managed_agents/personas.rs:7-16]()

### The `.persona.md` Format & Persona Pack Spec (NIP-AP)
Personas and Teams can be distributed as Markdown files following the `.persona.md` specification and **NIP-AP** (Nostr Implementation Possibility for Agent Packs). A persona pack package contains frontmatter metadata with YAML frontmatter specifying configuration parameters, paired with markdown content defining system prompts and guidelines.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMD[".persona.md File"] --> Frontmatter["YAML Frontmatter (name, runtime, model)"]
        UserMD --> Body["Markdown Body (System Prompt)"]
    end

    subgraph "Code Entity Space"
        Frontmatter --> Parser["buzz-persona Crate Parser"]
        Body --> Parser
        Parser --> Def["AgentDefinition Struct"]
        Def --> TauriCmd["tauri::invoke('create_persona')"]
        TauriCmd --> Store["personas.json Store"]
    end
```
**Sources:** [docs/nips/NIP-AP.md](), [desktop/src-tauri/src/commands/personas/mod.rs:79-93]()

## 2. Teams: Persona Groupings
A **Team** is a collection of personas designed to work together. The `AgentTeam` struct manages these associations, allowing for batch deployment of agent rosters to channels (via `AddChannelBotDialog` and `AddTeamToChannelDialog`) [desktop/src/features/agents/ui/AgentConfigFields.tsx:67-72]().

### Team Logic Flow
Teams are managed through Tauri commands handling CRUD operations and synchronization with underlying storage (`teams.json`) [desktop/src-tauri/src/migration.rs:35]().

```mermaid
graph TD
    subgraph "Frontend (React)"
        A["AgentDefinitionDialog"] -- "calls" --> B["tauri.invoke('create_persona')"]
        D["TeamsSection"] -- "calls" --> E["tauri.invoke('create_team')"]
    end

    subgraph "Backend (Rust)"
        B --> C["load_personas()"]
        C --> F["save_personas()"]
        F -- "writes" --> G["personas.json"]
        E --> H["load_teams()"]
        H --> I["save_teams()"]
        I -- "writes" --> J["teams.json"]
    end
    
    subgraph "Logic Entities"
        C -- "Validates" --> K["validate_persona_deletion"]
        B -- "Signs" --> L["AgentDefinition"]
    end
```
**Sources:** [desktop/src-tauri/src/commands/personas/mod.rs:149-163](), [desktop/src-tauri/src/migration.rs:35](), [desktop/src/features/agents/ui/AgentConfigFields.tsx:67-72]()

## 3. The Buzz Nest (`~/.buzz`) & Directory Structure

The **Nest** is a persistent workspace directory created on the user's filesystem to provide agents with a shared environment for research, planning, and logging [desktop/src-tauri/src/managed_agents/nest.rs:1-5]().

### Directory Structure & Boot Migrations
The nest is initialized via `init_nest_dir` during boot migrations [desktop/src-tauri/src/migration.rs:131-140](). It distinguishes between production (`~/.buzz`) and development (`~/.buzz-dev`) based on the Tauri app data directory name [desktop/src-tauri/src/managed_agents/nest.rs:64-85]().

The `NEST_DIRS` constant defines subdirectories created inside the nest:
*   `GUIDES`, `RESEARCH`, `PLANS`, `WORK_LOGS`, `OUTBOX`, `.scratch` [desktop/src-tauri/src/managed_agents/nest.rs:31-38]().

The `ensure_nest_at` function creates the root directory, writes the `AGENTS.md` index, and provisions the `buzz-cli` skill [desktop/src-tauri/src/managed_agents/nest.rs:133-161]().

### `AGENTS.md` Synchronization
`AGENTS.md` acts as a human-readable entry point to the agent workspace. It contains a "Buzz Managed" section that is updated whenever agents are added or removed [desktop/src-tauri/src/managed_agents/nest.rs:57-58](). The `NEST_AGENTS_VERSION` constant triggers a refresh of template content if the embedded version increases [desktop/src-tauri/src/managed_agents/nest.rs:51]().

**Sources:** [desktop/src-tauri/src/migration.rs:131-140](), [desktop/src-tauri/src/managed_agents/nest.rs:26-38](), [desktop/src-tauri/src/managed_agents/nest.rs:42-55](), [desktop/src-tauri/src/managed_agents/nest.rs:84-90]()

## 4. Configuration Bridge & Environment Variables

The configuration bridge maps high-level persona settings to the environment variables required by the `buzz-acp` harness and LLM providers.

### Configuration Hierarchy & Layering
When an agent is instantiated, its configuration is derived from three hierarchical layers:
1.  **Global Defaults**: Managed in `AgentDefaultsDialog` and stored globally [desktop/src/features/agents/ui/AgentDefaultsEditor.tsx:1-10]().
2.  **Persona Definition**: Defined in `AgentDefinitionDialog` [desktop/src/features/agents/ui/AgentDefinitionDialog.tsx:123-140]().
3.  **Instance Overrides**: Managed in `AgentInstanceEditDialog` [desktop/src/features/agents/ui/AgentInstanceEditDialog.tsx:99-115]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User Input"] --> Disp["Display Name"]
        User --> Prompt["System Prompt"]
    end

    subgraph "Code Entity Space"
        Disp --> Def["AgentDefinition"]
        Prompt --> Def
        Def --> Store["save_personas()"]
        Store --> JSON["personas.json"]
        
        Def --> ACP["start_managed_agent()"]
        ACP --> ENV["BUZZ_AGENT_SYSTEM_PROMPT"]
    end
```
**Sources:** [desktop/src/features/agents/ui/AgentDefaultsEditor.tsx:1-10](), [desktop/src/features/agents/ui/AgentDefinitionDialog.tsx:123-140](), [desktop/src/features/agents/ui/AgentInstanceEditDialog.tsx:99-115]()

### Secret Storage
Sensitive credentials (like `ANTHROPIC_API_KEY`) are stored in the OS keyring via `SecretStore` [desktop/src-tauri/src/secret_store.rs:1-6](). Secrets are namespaced (e.g., `agent:<pubkey>`) to prevent collisions with the user's primary identity [desktop/src-tauri/src/managed_agents/storage.rs:18-20]().

**Sources:** [desktop/src-tauri/src/secret_store.rs:1-6](), [desktop/src-tauri/src/managed_agents/storage.rs:18-20]()

## 5. Agent Snapshots (Steganography)

Buzz supports sharing agents via PNG snapshots that contain embedded JSON configuration.

*   **Creation**: `create_agent_snapshot` takes an `AgentSnapshot` struct and embeds JSON data within PNG image bytes using steganography [desktop/src-tauri/src/managed_agents/persona_events.rs:20-21]().
*   **Import**: `parse_agent_snapshot` extracts hidden JSON to reconstruct the `AgentSnapshot` object [desktop/src-tauri/src/managed_agents/persona_events.rs:36-37]().

The snapshot includes the agent's `pubkey`, `name`, `system_prompt`, `model`, `provider`, and `env_vars` [desktop/src-tauri/src/managed_agents/persona_events.rs:16-24]().

**Sources:** [desktop/src-tauri/src/managed_agents/persona_events.rs:16-37]()

## 6. Examples Directory (`examples/`)

The repository includes reference implementations in the `examples/` directory to demonstrate persona and bot creation:
*   **`countdown-bot`**: A lightweight agent example built on `buzz-sdk` and `buzz-cli` that parses commands and emits countdown events.
*   **`meadow-core`**: A reference persona pack illustrating team declarations, multi-agent hierarchies, and customized `.persona.md` system prompts.

**Sources:** [crates/buzz-acp/src/base_prompt.md:8-18](), [crates/buzz-test-client/tests/e2e_persona.rs]()

---

# Page: Agent Session UI & Observer Feed

# Agent Session UI & Observer Feed

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/src/features/agents/activeAgentTurnsStore.test.mjs](desktop/src/features/agents/activeAgentTurnsStore.test.mjs)
- [desktop/src/features/agents/activeAgentTurnsStore.ts](desktop/src/features/agents/activeAgentTurnsStore.ts)
- [desktop/src/features/agents/channelAgents.ts](desktop/src/features/agents/channelAgents.ts)
- [desktop/src/features/agents/hooks.ts](desktop/src/features/agents/hooks.ts)
- [desktop/src/features/agents/ingestArchivedObserverEvents.test.mjs](desktop/src/features/agents/ingestArchivedObserverEvents.test.mjs)
- [desktop/src/features/agents/observerRelayStore.ts](desktop/src/features/agents/observerRelayStore.ts)
- [desktop/src/features/agents/observerTranscriptRetention.test.mjs](desktop/src/features/agents/observerTranscriptRetention.test.mjs)
- [desktop/src/features/agents/ui/AddTeamToChannelDialog.tsx](desktop/src/features/agents/ui/AddTeamToChannelDialog.tsx)
- [desktop/src/features/agents/ui/AgentSessionToolItem.tsx](desktop/src/features/agents/ui/AgentSessionToolItem.tsx)
- [desktop/src/features/agents/ui/AgentSessionTranscriptList.tsx](desktop/src/features/agents/ui/AgentSessionTranscriptList.tsx)
- [desktop/src/features/agents/ui/AgentsView.tsx](desktop/src/features/agents/ui/AgentsView.tsx)
- [desktop/src/features/agents/ui/ManagedAgentRow.tsx](desktop/src/features/agents/ui/ManagedAgentRow.tsx)
- [desktop/src/features/agents/ui/ManagedAgentSessionPanel.tsx](desktop/src/features/agents/ui/ManagedAgentSessionPanel.tsx)
- [desktop/src/features/agents/ui/ModelPicker.tsx](desktop/src/features/agents/ui/ModelPicker.tsx)
- [desktop/src/features/agents/ui/PromptSectionAccordion.tsx](desktop/src/features/agents/ui/PromptSectionAccordion.tsx)
- [desktop/src/features/agents/ui/TeamDialog.tsx](desktop/src/features/agents/ui/TeamDialog.tsx)
- [desktop/src/features/agents/ui/TeamsSection.tsx](desktop/src/features/agents/ui/TeamsSection.tsx)
- [desktop/src/features/agents/ui/UnifiedAgentsSection.tsx](desktop/src/features/agents/ui/UnifiedAgentsSection.tsx)
- [desktop/src/features/agents/ui/agentSessionTranscript.test.mjs](desktop/src/features/agents/ui/agentSessionTranscript.test.mjs)
- [desktop/src/features/agents/ui/agentSessionTranscript.ts](desktop/src/features/agents/ui/agentSessionTranscript.ts)
- [desktop/src/features/agents/ui/agentSessionTranscriptGrouping.test.mjs](desktop/src/features/agents/ui/agentSessionTranscriptGrouping.test.mjs)
- [desktop/src/features/agents/ui/agentSessionTranscriptGrouping.ts](desktop/src/features/agents/ui/agentSessionTranscriptGrouping.ts)
- [desktop/src/features/agents/ui/agentSessionTranscriptHelpers.test.mjs](desktop/src/features/agents/ui/agentSessionTranscriptHelpers.test.mjs)
- [desktop/src/features/agents/ui/agentSessionTranscriptHelpers.ts](desktop/src/features/agents/ui/agentSessionTranscriptHelpers.ts)
- [desktop/src/features/agents/ui/agentSessionTypes.ts](desktop/src/features/agents/ui/agentSessionTypes.ts)
- [desktop/src/features/agents/ui/agentSessionUtils.ts](desktop/src/features/agents/ui/agentSessionUtils.ts)
- [desktop/src/features/agents/ui/archivePagingState.ts](desktop/src/features/agents/ui/archivePagingState.ts)
- [desktop/src/features/agents/ui/personaLibraryCopy.ts](desktop/src/features/agents/ui/personaLibraryCopy.ts)
- [desktop/src/features/agents/ui/useLoadArchivedObserverEvents.test.mjs](desktop/src/features/agents/ui/useLoadArchivedObserverEvents.test.mjs)
- [desktop/src/features/agents/ui/useManagedAgentActions.ts](desktop/src/features/agents/ui/useManagedAgentActions.ts)
- [desktop/src/features/agents/ui/useObserverEvents.ts](desktop/src/features/agents/ui/useObserverEvents.ts)
- [desktop/src/features/agents/ui/usePersonaActions.ts](desktop/src/features/agents/ui/usePersonaActions.ts)
- [desktop/src/features/agents/ui/useTeamActions.ts](desktop/src/features/agents/ui/useTeamActions.ts)
- [desktop/src/features/channels/ui/AddChannelBotDialog.tsx](desktop/src/features/channels/ui/AddChannelBotDialog.tsx)
- [desktop/src/features/channels/ui/AddChannelBotPersonasSection.tsx](desktop/src/features/channels/ui/AddChannelBotPersonasSection.tsx)
- [desktop/src/features/channels/ui/AddChannelBotTeamsSection.tsx](desktop/src/features/channels/ui/AddChannelBotTeamsSection.tsx)
- [desktop/src/features/channels/ui/AgentSessionThreadPanel.tsx](desktop/src/features/channels/ui/AgentSessionThreadPanel.tsx)
- [desktop/src/features/channels/ui/useChannelAgentSessions.ts](desktop/src/features/channels/ui/useChannelAgentSessions.ts)
- [desktop/tests/e2e/agents.spec.ts](desktop/tests/e2e/agents.spec.ts)
- [desktop/tests/e2e/observer-feed-screenshots.spec.ts](desktop/tests/e2e/observer-feed-screenshots.spec.ts)

</details>



The Agent Session UI provides a real-time "Observer Feed" that visualizes the internal state, tool execution, and reasoning of Buzz agents. This subsystem bridges the gap between low-level **Agent Control Protocol (ACP)** events and a human-readable transcript. It handles the ingestion of event streams, complex grouping logic for tool bursts, and the UI indicators that signal agent activity across the application.

---

## 1. Observer Data Flow & Persistence

The observer system operates as a reactive pipeline from the relay to the desktop client. Events are ingested via `observerRelayStore.ts`, which serves as the single source of truth for agent activity during a session `[desktop/src/features/agents/observerRelayStore.ts:4-7]()`.

### Implementation Details
*   **Ingestion**: `observerRelayStore.ts` subscribes to ACP events and maintains an ordered buffer of `ObserverEvent` objects capped at `MAX_OBSERVER_EVENTS` (3000) with a low-water eviction mark at `OBSERVER_EVENTS_LOW_WATER` `[desktop/src/features/agents/observerRelayStore.ts:33-42]()`. It manages `knownAgentPubkeys` to ensure only events for actively managed agents are decrypted, and buffers unknown frames in `pendingUnknownAgentFrames` `[desktop/src/features/agents/observerRelayStore.ts:145-154]()`.
*   **Reactivity**: Components use the `useObserverEvents` hook to subscribe to specific agent/channel event streams, merging live scoped events with archived channel history `[desktop/src/features/agents/ui/useObserverEvents.ts:1-25]()`.
*   **Watermarking**: To prevent duplicate processing during replays, the system uses a composite watermark (timestamp + sequence number) managed within `activeAgentTurnsStore.ts` `[desktop/src/features/agents/activeAgentTurnsStore.ts:1-20]()`.
*   **Harness Transmission**: The `buzz-acp` crate handles the harness-side connection, managing WebSocket pings, NIP-42 authentication, and rate-limiting for observer telemetry frames `[crates/buzz-acp/src/relay.rs:8-22]()`. It uses a `GATED_OBSERVER_QUEUE_CAP` to park frames during rate-limit gates or socket downtime `[crates/buzz-acp/src/relay.rs:115-115]()`.

### System Architecture Diagram
Title: Observer Event Pipeline

```mermaid
graph TD
    BZZ["buzz-relay"] -- "ACP Events (Kind 300xx)" --> WS["WebSocket"]

    subgraph "Desktop Code Entity Space"
        WS -- "JSON-RPC" --> ORS["observerRelayStore.ts"]
        ORS -- "notifyListeners()" --> UOE["useObserverEvents.ts"]
        
        subgraph "UI Processing"
            UOE -- "ObserverEvent[]" --> AST["agentSessionTranscript.ts"]
            AST -- "TranscriptItem[]" --> ASG["agentSessionTranscriptGrouping.ts"]
            ASG -- "TranscriptDisplayBlock[]" --> ASTL["AgentSessionTranscriptList.tsx"]
        end
        
        ORS -- "compareObserverEvents()" --> AATS["activeAgentTurnsStore.ts"]
        AATS -- "ActiveTurnSummary" --> BAB["BotActivityBar.tsx"]
    end
```
Sources: `[desktop/src/features/agents/observerRelayStore.ts:4-7]()`, `[desktop/src/features/agents/ui/useObserverEvents.ts:1-25]()`, `[desktop/src/features/agents/activeAgentTurnsStore.ts:1-20]()`, `[crates/buzz-acp/src/relay.rs:8-115]()`, `[desktop/src/features/agents/observerRelayStore.ts:145-154]()`.

---

## 2. Transcript Generation & Grouping

The raw ACP event stream is transformed into a structured history by `agentSessionTranscript.ts` and `agentSessionTranscriptGrouping.ts`.

### Transcript Item Construction
The `buildTranscript` function iterates through `ObserverEvent` objects to create `TranscriptItem` entries `[desktop/src/features/agents/ui/agentSessionTranscript.ts:34-65]()`. Key transformations include:
*   **Prompt Extraction**: Parsing `session/prompt` payloads to separate standing context from user messages via `extractPromptBlocks` `[desktop/src/features/agents/ui/agentSessionTranscriptHelpers.ts:9-20]()`. The `parsePromptBlocks` function handles slash-command preambles before semantic prompt blocks `[desktop/src/features/agents/ui/agentSessionTranscriptHelpers.ts:31-49]()`. The parser extracts metadata like `userEventId` and `userPubkey` to link the transcript to actual Nostr events `[desktop/src/features/agents/ui/agentSessionTranscriptHelpers.ts:51-95]()`.
*   **System Prompt Parsing**: The `parseSystemPromptSections` function uses deterministic extraction passes to split a `systemPrompt` into its `Base`, `System`, `Team Instructions`, `Core Memory`, and `Channel Canvas` sub-sections `[desktop/src/features/agents/ui/agentSessionTranscriptHelpers.ts:138-171]()`.
*   **Tool Classification**: Mapping tool calls to semantic classes for targeted UI rendering `[desktop/src/features/agents/ui/agentSessionToolCatalog.ts:1-13]()`.
*   **Permission Correlation**: Tracking JSON-RPC request IDs in `pendingPermissions` to match `session/request_permission` calls with their eventual user responses `[desktop/src/features/agents/ui/agentSessionTranscript.ts:46-49]()`.

### Grouping Logic
To maintain readability, the UI groups related items into `TranscriptDisplayBlock` structures `[desktop/src/features/agents/ui/agentSessionTranscriptGrouping.ts:1-30]`:
1.  **Turn Buckets**: All items belonging to a single `turnId` are grouped together.
2.  **Prompt Bundles**: User prompts are bundled with their setup lifecycle events and prompt context metadata.
3.  **Tool Summaries**: Consecutive tool calls of the same kind are collapsed into a single summary row with a count badge.

### Data Entity Association
Title: ACP Event to UI Component Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        ACP["ACP Method"]
        UI["UI Representation"]
    end

    subgraph "Code Entity Space"
        ACP -- "session/prompt" --> ASTH["agentSessionTranscriptHelpers.ts:extractPromptText"]
        ASTH --> UMB["UserMessageBubble.tsx"]
        
        ACP -- "tool_call" --> ASTC["agentSessionToolCatalog.ts:classifyTool"]
        ASTC --> ASTI["AgentSessionToolItem.tsx"]
        
        ACP -- "session/new" --> PSP["parseSystemPromptSections"]
        PSP --> RA["RawRailActivity.tsx"]
    end
```
Sources: `[desktop/src/features/agents/ui/agentSessionTranscriptHelpers.ts:9-20]`, `[desktop/src/features/agents/ui/agentSessionTranscriptGrouping.ts:1-30]`, `[desktop/src/features/agents/ui/agentSessionTranscript.ts:34-65]()`, `[desktop/src/features/agents/ui/agentSessionTranscriptHelpers.ts:31-49]()`, `[desktop/src/features/agents/ui/agentSessionToolCatalog.ts:1-13]()`.

---

## 3. Bot Activity Bar & Sidebar Badges

The `activeAgentTurnsStore.ts` module drives global UI indicators that signal when an agent is thinking or working.

### Active Turn Tracking
*   **Liveness**: The harness emits liveness pings; the store tracks these updates to maintain a list of active turns `[desktop/src/features/agents/activeAgentTurnsStore.ts:1-20]()`.
*   **Clock Skew Correction**: Since agents and the desktop client may have divergent system clocks, the store calculates a clock offset by sampling the running minimum delta between `Date.now()` and event timestamps `[desktop/src/features/agents/activeAgentTurnsStore.ts:80-95]()`.
*   **Pruning & Eviction**: Turns are automatically removed after inactivity timeouts to prevent ghost badges. A cap of `MAX_TURNS_PER_AGENT` (32) limits parallel execution tracking per agent `[desktop/src/features/agents/activeAgentTurnsStore.ts:34-37]()`.

### UI Components
*   **BotActivityBar**: Rendered in the message composer, this component shows a rotating headline of the agent's current activity derived from latest transcript items `[desktop/src/features/channels/ui/BotActivityBar.tsx:1-40]()`.
*   **Sidebar Badges**: The store provides selectors like `getActiveTurnsByChannel` used to drive working badges in the sidebar `[desktop/src/features/agents/activeAgentTurnsStore.ts:1-20]()`.

Sources: `[desktop/src/features/agents/activeAgentTurnsStore.ts:1-20]()`, `[desktop/src/features/agents/activeAgentTurnsStore.ts:80-95]()`, `[desktop/src/features/agents/activeAgentTurnsStore.ts:34-37]()`, `[desktop/src/features/channels/ui/BotActivityBar.tsx:1-40]()`.

---

## 4. Managed Agent Session Panel

`AgentSessionThreadPanel.tsx` and `ManagedAgentSessionPanel.tsx` serve as the primary container for the observer feed.

### Key Features
*   **Anchored Scroll**: The panel maintains scroll position at the bottom of the feed as new events arrive, anchoring on real DOM rows to prevent UI jitter `[desktop/src/features/messages/ui/useAnchoredScroll.ts:1-10]()`.
*   **Session Boundaries**: Injects visual dividers between different session IDs, labeling them as "Current", "Most Recent", or "Earlier" based on `getLatestLiveSessionId` `[desktop/src/features/agents/observerRelayStore.ts:118-128]()`.
*   **Turn Liveness Indicator**: Displays a real-time status based on `activeAgentTurnsStore` state, allowing users to inspect exact run durations.
*   **Raw Feed Toggle**: Users can toggle a "Raw Feed" view to see the unprocessed observer events, which is useful for debugging `[desktop/src/features/channels/ui/AgentSessionThreadPanel.tsx:163-175]()`.
*   **Transcript Animation and Timestamp Preferences**: Users can enable/disable transcript animations and timestamps via dropdown menu options `[desktop/src/features/channels/ui/AgentSessionThreadPanel.tsx:57-63]()`.
*   **Interrupt Turn**: If `canInterruptTurn` is true, a button is available to cancel the agent's current turn `[desktop/src/features/channels/ui/AgentSessionThreadPanel.tsx:112-113]()`.

Sources: `[desktop/src/features/channels/ui/AgentSessionThreadPanel.tsx:103-115]()`, `[desktop/src/features/agents/observerRelayStore.ts:118-128]()`, `[desktop/src/features/agents/activeAgentTurnsStore.ts:1-20]()`, `[desktop/src/features/messages/ui/useAnchoredScroll.ts:1-10]()`, `[desktop/src/features/channels/ui/AgentSessionThreadPanel.tsx:163-175]()`, `[desktop/src/features/channels/ui/AgentSessionThreadPanel.tsx:57-63]()`, `[desktop/src/features/channels/ui/AgentSessionThreadPanel.tsx:112-113]()`.

---

# Page: Mobile Application (Flutter)

# Mobile Application (Flutter)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/src/features/channels/lib/channelMemberAdmission.test.mjs](desktop/src/features/channels/lib/channelMemberAdmission.test.mjs)
- [desktop/src/features/channels/lib/channelMemberAdmission.ts](desktop/src/features/channels/lib/channelMemberAdmission.ts)
- [mobile/README.md](mobile/README.md)
- [mobile/android/.gitignore](mobile/android/.gitignore)
- [mobile/android/app/build.gradle.kts](mobile/android/app/build.gradle.kts)
- [mobile/android/app/src/main/AndroidManifest.xml](mobile/android/app/src/main/AndroidManifest.xml)
- [mobile/android/app/src/main/kotlin/xyz/block/buzz/mobile/MainActivity.kt](mobile/android/app/src/main/kotlin/xyz/block/buzz/mobile/MainActivity.kt)
- [mobile/ios/.gitignore](mobile/ios/.gitignore)
- [mobile/ios/Flutter/Debug.xcconfig](mobile/ios/Flutter/Debug.xcconfig)
- [mobile/ios/Flutter/Release.xcconfig](mobile/ios/Flutter/Release.xcconfig)
- [mobile/ios/Runner/Info.plist](mobile/ios/Runner/Info.plist)
- [mobile/lib/app.dart](mobile/lib/app.dart)
- [mobile/lib/features/channels/channel.dart](mobile/lib/features/channels/channel.dart)
- [mobile/lib/features/channels/channel_directory.dart](mobile/lib/features/channels/channel_directory.dart)
- [mobile/lib/features/channels/channel_snapshot.dart](mobile/lib/features/channels/channel_snapshot.dart)
- [mobile/lib/features/channels/channel_typing_provider.dart](mobile/lib/features/channels/channel_typing_provider.dart)
- [mobile/lib/features/channels/channels_page/community_switcher.dart](mobile/lib/features/channels/channels_page/community_switcher.dart)
- [mobile/lib/features/channels/channels_provider.dart](mobile/lib/features/channels/channels_provider.dart)
- [mobile/lib/features/channels/channels_provider_lifecycle.dart](mobile/lib/features/channels/channels_provider_lifecycle.dart)
- [mobile/lib/features/settings/settings_page.dart](mobile/lib/features/settings/settings_page.dart)
- [mobile/lib/features/settings/settings_page/notifications_section.dart](mobile/lib/features/settings/settings_page/notifications_section.dart)
- [mobile/lib/main.dart](mobile/lib/main.dart)
- [mobile/lib/shared/channels/channel_list_snapshot.dart](mobile/lib/shared/channels/channel_list_snapshot.dart)
- [mobile/lib/shared/community/community_provider.dart](mobile/lib/shared/community/community_provider.dart)
- [mobile/lib/shared/push/push_setup_recovery.dart](mobile/lib/shared/push/push_setup_recovery.dart)
- [mobile/lib/shared/push/push_subscription_provider.dart](mobile/lib/shared/push/push_subscription_provider.dart)
- [mobile/lib/shared/relay/nostr_models.dart](mobile/lib/shared/relay/nostr_models.dart)
- [mobile/lib/shared/relay/relay_session.dart](mobile/lib/shared/relay/relay_session.dart)
- [mobile/test/features/channels/channel_messages_journey_test.dart](mobile/test/features/channels/channel_messages_journey_test.dart)
- [mobile/test/features/channels/channel_test.dart](mobile/test/features/channels/channel_test.dart)
- [mobile/test/features/channels/channels_page_test/unread_readiness_tests.dart](mobile/test/features/channels/channels_page_test/unread_readiness_tests.dart)
- [mobile/test/features/channels/channels_provider_test.dart](mobile/test/features/channels/channels_provider_test.dart)
- [mobile/test/features/channels/channels_sync_journey_test.dart](mobile/test/features/channels/channels_sync_journey_test.dart)
- [mobile/test/features/settings/notification_recovery_test.dart](mobile/test/features/settings/notification_recovery_test.dart)
- [mobile/test/features/settings/settings_page_loading_test.dart](mobile/test/features/settings/settings_page_loading_test.dart)
- [mobile/test/features/settings/settings_page_test.dart](mobile/test/features/settings/settings_page_test.dart)
- [mobile/test/helpers/fake_relay.dart](mobile/test/helpers/fake_relay.dart)
- [mobile/test/shared/community/push_opt_out_url_test.dart](mobile/test/shared/community/push_opt_out_url_test.dart)
- [mobile/test/shared/push/push_root_isolation_test.dart](mobile/test/shared/push/push_root_isolation_test.dart)
- [mobile/test/shared/relay/relay_session_test.dart](mobile/test/shared/relay/relay_session_test.dart)
- [scripts/mobile-worktree-clean.sh](scripts/mobile-worktree-clean.sh)
- [scripts/mobile-worktree-overrides.sh](scripts/mobile-worktree-overrides.sh)
- [scripts/test-mobile-worktree-overrides.sh](scripts/test-mobile-worktree-overrides.sh)

</details>



The Buzz mobile application is a cross-platform client built with Flutter for iOS and Android. It implements a reactive architecture that treats the Nostr relay as the single source of truth, mirroring the capabilities of the desktop application while optimizing for mobile constraints like backgrounding, resource management, and push notifications.

This is a parent page providing a high-level overview of the Flutter application architecture, state management, and core surfaces. For deeper details, consult the child pages:
- [Mobile Channels & Messaging](#5.1)
- [Mobile Platform Integration & Settings](#5.2)

## Architecture & State Management

The application utilizes **Riverpod** (`hooks_riverpod`) for state management and dependency injection [mobile/lib/features/channels/channels_provider.dart:7-8](). The architecture is centered around a "Session" model where the UI reacts to streams of Nostr events delivered via a persistent WebSocket connection managed by `RelaySessionNotifier` [mobile/lib/shared/relay/relay_session.dart:81-140]().

### Relay Session Management
The `RelaySessionNotifier` manages the lifecycle of the connection to the Buzz relay [mobile/lib/shared/relay/relay_session.dart:81-140](). It handles NIP-42 authentication [mobile/lib/shared/relay/relay_session.dart:163-164](), automatic reconnection with exponential backoff [mobile/lib/shared/relay/relay_session.dart:107-108](), and event batching to prevent UI jank during high-traffic bursts [mobile/lib/shared/relay/relay_session.dart:109]().

*   **History Fetching**: Collects events until an `EOSE` is received for one-shot `REQ` commands [mobile/lib/shared/relay/relay_session.dart:31-40]().
*   **Live Subscriptions**: Maintains filters that are automatically re-connected upon network recovery, replaying missed events using a `since` filter [mobile/lib/shared/relay/relay_session.dart:42-59]().
*   **HTTP Bridge**: Provides `queryRelay()` to execute high-performance queries via the relay's HTTP POST endpoint (`/query`), which is used for large batch fetches like initial channel metadata [mobile/lib/shared/relay/relay_session.dart:173-180]().

### Data Flow Diagram

The following diagram illustrates how raw Nostr events flow from the network layer into typed Riverpod notifiers that drive UI widgets.

```mermaid
graph TD
    subgraph "Network Space"
        RelayServer["Relay Server (WebSocket/HTTP)"]
    end

    subgraph "Core Entity Space (mobile/lib/shared/relay/)"
        RelaySocket["RelaySocket"]
        RelaySession["RelaySessionNotifier"]
        NostrEvent["NostrEvent (NIP-01)"]
    end

    subgraph "Feature Space (mobile/lib/features/)"
        ChannelsNotifier["ChannelsNotifier"]
        ChannelMessagesNotifier["ChannelMessagesNotifier"]
        ReadStateNotifier["ReadStateNotifier"]
    end

    RelayServer <--> RelaySocket
    RelaySocket <--> RelaySession
    RelaySession -- "Raw JSON" --> NostrEvent
    NostrEvent -- "Kind:39000/39002" --> ChannelsNotifier
    NostrEvent -- "Kind:9/40002/45001" --> ChannelMessagesNotifier
    NostrEvent -- "Kind:30078" --> ReadStateNotifier
    
    ChannelsNotifier --> ChannelsPage["ChannelsPage (UI)"]
    ChannelMessagesNotifier --> ChannelDetailPage["ChannelDetailPage (UI)"]
    ReadStateNotifier --> UnreadBadge["UnreadBadge (UI)"]
```
Sources: [mobile/lib/shared/relay/relay_session.dart:81-140](), [mobile/lib/features/channels/channels_provider.dart:48-79](), [mobile/lib/shared/relay/nostr_models.dart:103-136]()

---

## Core Feature Areas

### Channels & Messaging
The messaging system identifies memberships via `kind:39002` and fetches channel metadata via `kind:39000` [mobile/lib/features/channels/channels_provider.dart:39-42](). `ChannelsNotifier` loads the user's conversation list and resolves participant names asynchronously [mobile/lib/features/channels/channels_provider.dart:48-79]().

For details on the channel list page, message timeline, threaded replies, compose bar, mentions, media upload, reactions, and read state management, see [Mobile Channels & Messaging](#5.1).

### Activity & Read State
The mobile app features an **Activity** inbox for tracking notifications, mentions, and agent activity. Read state is synchronized across devices using Nostr `kind:30078`, managed by `ReadStateNotifier` [mobile/lib/features/channels/channels_provider.dart:18]().

For details on settings, activity, search, home pages, native configurations (`Info.plist`, `AndroidManifest.xml`), deep links, and push notifications (`BuzzPushKit`), see [Mobile Platform Integration & Settings](#5.2).

### Message Sending Sequence

This diagram shows how UI components interact with providers to perform optimistic message publishing over the relay session.

```sequence
participant UI as ComposeBar
participant Prov as ChannelMessagesNotifier
participant Session as RelaySessionNotifier
participant Relay as Relay (NIP-01)

UI->>Prov: addLocalMessage(event)
Note over Prov: Update local state (Optimistic)
Prov->>Session: publishEvent(event)
Session->>Relay: ["EVENT", { ... }]
Relay-->>Session: ["OK", event_id, true, ""]
Session-->>Prov: Success
Note over Prov: _confirmLocalMessages(id)
```
Sources: [mobile/lib/shared/relay/relay_session.dart:81-140]()

---

## Code Organization

| Directory / File | Responsibility |
| :--- | :--- |
| `lib/features/channels` | Channel list, detail, and thread views [mobile/lib/features/channels/channels_provider.dart]() |
| `lib/features/activity` | Inbox management and notification tracking [mobile/lib/app.dart:17-19]() |
| `lib/shared/relay` | Nostr protocol implementation, WebSocket management, and `RelaySessionNotifier` [mobile/lib/shared/relay/relay_session.dart:81]() |
| `lib/shared/read_state` | Cross-device read state persistence [mobile/lib/features/channels/channels_provider.dart:18]() |
| `ios/Runner/Info.plist` | iOS permissions, URL schemes, and app group identifiers [mobile/ios/Runner/Info.plist:1-41]() |
| `android/app/src/main/AndroidManifest.xml` | Android permissions, activities, and intent filters |

Sources: [mobile/README.md:1-153](), [mobile/lib/app.dart:1-185]()

---

# Page: Mobile Channels & Messaging

# Mobile Channels & Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_ci-clients.yml](.github/workflows/_ci-clients.yml)
- [mobile/ios/NativeControlTests/MeAgentAccessibilityTests.swift](mobile/ios/NativeControlTests/MeAgentAccessibilityTests.swift)
- [mobile/ios/Runner/NativeMessageMenu.swift](mobile/ios/Runner/NativeMessageMenu.swift)
- [mobile/ios/Runner/NativeMessagePresentationCoordinator.swift](mobile/ios/Runner/NativeMessagePresentationCoordinator.swift)
- [mobile/ios/Runner/NativeProfileTextEditor.swift](mobile/ios/Runner/NativeProfileTextEditor.swift)
- [mobile/ios/Runner/NativeReactionDetails.swift](mobile/ios/Runner/NativeReactionDetails.swift)
- [mobile/ios/RunnerTests/NativeMessageImageLoaderTests.swift](mobile/ios/RunnerTests/NativeMessageImageLoaderTests.swift)
- [mobile/lib/features/activity/activity_page.dart](mobile/lib/features/activity/activity_page.dart)
- [mobile/lib/features/activity/activity_page/header_actions.dart](mobile/lib/features/activity/activity_page/header_actions.dart)
- [mobile/lib/features/activity/inbox_local_state_provider.dart](mobile/lib/features/activity/inbox_local_state_provider.dart)
- [mobile/lib/features/activity/inbox_read_state.dart](mobile/lib/features/activity/inbox_read_state.dart)
- [mobile/lib/features/agents/agents_sheet.dart](mobile/lib/features/agents/agents_sheet.dart)
- [mobile/lib/features/agents/create_agent_sheet.dart](mobile/lib/features/agents/create_agent_sheet.dart)
- [mobile/lib/features/agents/delete_agent_action.dart](mobile/lib/features/agents/delete_agent_action.dart)
- [mobile/lib/features/channels/agent_activity/agent_activity_sheet.dart](mobile/lib/features/channels/agent_activity/agent_activity_sheet.dart)
- [mobile/lib/features/channels/agent_activity/transcript_item_widget.dart](mobile/lib/features/channels/agent_activity/transcript_item_widget.dart)
- [mobile/lib/features/channels/channel_actions_sheet.dart](mobile/lib/features/channels/channel_actions_sheet.dart)
- [mobile/lib/features/channels/channel_detail_page.dart](mobile/lib/features/channels/channel_detail_page.dart)
- [mobile/lib/features/channels/channel_detail_page/app_bar.dart](mobile/lib/features/channels/channel_detail_page/app_bar.dart)
- [mobile/lib/features/channels/channel_detail_page/message_bubble.dart](mobile/lib/features/channels/channel_detail_page/message_bubble.dart)
- [mobile/lib/features/channels/channel_detail_page/message_list.dart](mobile/lib/features/channels/channel_detail_page/message_list.dart)
- [mobile/lib/features/channels/channel_detail_page/system_rows.dart](mobile/lib/features/channels/channel_detail_page/system_rows.dart)
- [mobile/lib/features/channels/channel_details_page.dart](mobile/lib/features/channels/channel_details_page.dart)
- [mobile/lib/features/channels/channel_event_order.dart](mobile/lib/features/channels/channel_event_order.dart)
- [mobile/lib/features/channels/channel_management_actions.dart](mobile/lib/features/channels/channel_management_actions.dart)
- [mobile/lib/features/channels/channel_management_provider.dart](mobile/lib/features/channels/channel_management_provider.dart)
- [mobile/lib/features/channels/channel_messages_provider.dart](mobile/lib/features/channels/channel_messages_provider.dart)
- [mobile/lib/features/channels/channel_mutes/channel_mutes_manager.dart](mobile/lib/features/channels/channel_mutes/channel_mutes_manager.dart)
- [mobile/lib/features/channels/channel_mutes/channel_mutes_storage.dart](mobile/lib/features/channels/channel_mutes/channel_mutes_storage.dart)
- [mobile/lib/features/channels/channel_sections/channel_sections_manager.dart](mobile/lib/features/channels/channel_sections/channel_sections_manager.dart)
- [mobile/lib/features/channels/channel_sections/channel_sections_storage.dart](mobile/lib/features/channels/channel_sections/channel_sections_storage.dart)
- [mobile/lib/features/channels/channel_stars/channel_stars_manager.dart](mobile/lib/features/channels/channel_stars/channel_stars_manager.dart)
- [mobile/lib/features/channels/channel_stars/channel_stars_storage.dart](mobile/lib/features/channels/channel_stars/channel_stars_storage.dart)
- [mobile/lib/features/channels/channel_typing_indicator.dart](mobile/lib/features/channels/channel_typing_indicator.dart)
- [mobile/lib/features/channels/channel_window.dart](mobile/lib/features/channels/channel_window.dart)
- [mobile/lib/features/channels/channels_page.dart](mobile/lib/features/channels/channels_page.dart)
- [mobile/lib/features/channels/channels_page/body.dart](mobile/lib/features/channels/channels_page/body.dart)
- [mobile/lib/features/channels/channels_page/channel_tile.dart](mobile/lib/features/channels/channels_page/channel_tile.dart)
- [mobile/lib/features/channels/channels_page/header_actions.dart](mobile/lib/features/channels/channels_page/header_actions.dart)
- [mobile/lib/features/channels/channels_page/sections.dart](mobile/lib/features/channels/channels_page/sections.dart)
- [mobile/lib/features/channels/compose_bar.dart](mobile/lib/features/channels/compose_bar.dart)
- [mobile/lib/features/channels/compose_bar/compose_bar_widget.dart](mobile/lib/features/channels/compose_bar/compose_bar_widget.dart)
- [mobile/lib/features/channels/compose_bar/dock.dart](mobile/lib/features/channels/compose_bar/dock.dart)
- [mobile/lib/features/channels/compose_bar/draft_lifecycle.dart](mobile/lib/features/channels/compose_bar/draft_lifecycle.dart)
- [mobile/lib/features/channels/compose_bar/helpers.dart](mobile/lib/features/channels/compose_bar/helpers.dart)
- [mobile/lib/features/channels/compose_bar/layout.dart](mobile/lib/features/channels/compose_bar/layout.dart)
- [mobile/lib/features/channels/compose_bar/markdown_editing_controller.dart](mobile/lib/features/channels/compose_bar/markdown_editing_controller.dart)
- [mobile/lib/features/channels/compose_bar/suggestions.dart](mobile/lib/features/channels/compose_bar/suggestions.dart)
- [mobile/lib/features/channels/inline_agent_typing.dart](mobile/lib/features/channels/inline_agent_typing.dart)
- [mobile/lib/features/channels/me/me_assistant_list.dart](mobile/lib/features/channels/me/me_assistant_list.dart)
- [mobile/lib/features/channels/me/me_chat_assistant.dart](mobile/lib/features/channels/me/me_chat_assistant.dart)
- [mobile/lib/features/channels/me/me_page.dart](mobile/lib/features/channels/me/me_page.dart)
- [mobile/lib/features/channels/me/native_new_me_chat.dart](mobile/lib/features/channels/me/native_new_me_chat.dart)
- [mobile/lib/features/channels/me/new_me_chat.dart](mobile/lib/features/channels/me/new_me_chat.dart)
- [mobile/lib/features/channels/members_sheet.dart](mobile/lib/features/channels/members_sheet.dart)
- [mobile/lib/features/channels/members_sheet/member_section.dart](mobile/lib/features/channels/members_sheet/member_section.dart)
- [mobile/lib/features/channels/mentions/mention_candidates.dart](mobile/lib/features/channels/mentions/mention_candidates.dart)
- [mobile/lib/features/channels/mentions/mention_candidates_provider.dart](mobile/lib/features/channels/mentions/mention_candidates_provider.dart)
- [mobile/lib/features/channels/mentions/mention_ranking.dart](mobile/lib/features/channels/mentions/mention_ranking.dart)
- [mobile/lib/features/channels/message_actions.dart](mobile/lib/features/channels/message_actions.dart)
- [mobile/lib/features/channels/message_content.dart](mobile/lib/features/channels/message_content.dart)
- [mobile/lib/features/channels/message_content/token_pill.dart](mobile/lib/features/channels/message_content/token_pill.dart)
- [mobile/lib/features/channels/message_long_press_region.dart](mobile/lib/features/channels/message_long_press_region.dart)
- [mobile/lib/features/channels/reaction_row.dart](mobile/lib/features/channels/reaction_row.dart)
- [mobile/lib/features/channels/reply_summary_link.dart](mobile/lib/features/channels/reply_summary_link.dart)
- [mobile/lib/features/channels/thread_detail_page.dart](mobile/lib/features/channels/thread_detail_page.dart)
- [mobile/lib/features/channels/thread_detail_page/nested_thread_summary_row.dart](mobile/lib/features/channels/thread_detail_page/nested_thread_summary_row.dart)
- [mobile/lib/features/channels/thread_replies_provider.dart](mobile/lib/features/channels/thread_replies_provider.dart)
- [mobile/lib/features/channels/timeline_message.dart](mobile/lib/features/channels/timeline_message.dart)
- [mobile/lib/features/channels/typing_avatar_cluster.dart](mobile/lib/features/channels/typing_avatar_cluster.dart)
- [mobile/lib/features/channels/typing_motion_preview.dart](mobile/lib/features/channels/typing_motion_preview.dart)
- [mobile/lib/features/channels/unread_badge/observed_unread_event.dart](mobile/lib/features/channels/unread_badge/observed_unread_event.dart)
- [mobile/lib/features/channels/unread_badge/unread_badge_provider.dart](mobile/lib/features/channels/unread_badge/unread_badge_provider.dart)
- [mobile/lib/features/forum/forum_post_card.dart](mobile/lib/features/forum/forum_post_card.dart)
- [mobile/lib/features/forum/forum_posts_view.dart](mobile/lib/features/forum/forum_posts_view.dart)
- [mobile/lib/features/forum/forum_thread_page.dart](mobile/lib/features/forum/forum_thread_page.dart)
- [mobile/lib/features/home/home_page.dart](mobile/lib/features/home/home_page.dart)
- [mobile/lib/features/profile/presence_cache_provider.dart](mobile/lib/features/profile/presence_cache_provider.dart)
- [mobile/lib/features/profile/profile_avatar.dart](mobile/lib/features/profile/profile_avatar.dart)
- [mobile/lib/features/profile/settings_profile_header.dart](mobile/lib/features/profile/settings_profile_header.dart)
- [mobile/lib/features/profile/user_profile_sheet.dart](mobile/lib/features/profile/user_profile_sheet.dart)
- [mobile/lib/features/search/search_page.dart](mobile/lib/features/search/search_page.dart)
- [mobile/lib/features/search/search_page/message_tile.dart](mobile/lib/features/search/search_page/message_tile.dart)
- [mobile/lib/shared/custom_emoji/custom_emoji_render.dart](mobile/lib/shared/custom_emoji/custom_emoji_render.dart)
- [mobile/lib/shared/me/me_agent_inventory.dart](mobile/lib/shared/me/me_agent_inventory.dart)
- [mobile/lib/shared/me/me_assistants.dart](mobile/lib/shared/me/me_assistants.dart)
- [mobile/lib/shared/me/me_chat_creation.dart](mobile/lib/shared/me/me_chat_creation.dart)
- [mobile/lib/shared/mentions/agent_identity_provider.dart](mobile/lib/shared/mentions/agent_identity_provider.dart)
- [mobile/lib/shared/read_state/message_read_state.dart](mobile/lib/shared/read_state/message_read_state.dart)
- [mobile/lib/shared/read_state/read_state_format.dart](mobile/lib/shared/read_state/read_state_format.dart)
- [mobile/lib/shared/read_state/read_state_manager.dart](mobile/lib/shared/read_state/read_state_manager.dart)
- [mobile/lib/shared/read_state/read_state_provider.dart](mobile/lib/shared/read_state/read_state_provider.dart)
- [mobile/lib/shared/relay/media_upload.dart](mobile/lib/shared/relay/media_upload.dart)
- [mobile/lib/shared/theme/app_markdown_theme.dart](mobile/lib/shared/theme/app_markdown_theme.dart)
- [mobile/lib/shared/theme/code_style.dart](mobile/lib/shared/theme/code_style.dart)
- [mobile/lib/shared/widgets/avatar_image_native.dart](mobile/lib/shared/widgets/avatar_image_native.dart)
- [mobile/lib/shared/widgets/native_message_presentation.dart](mobile/lib/shared/widgets/native_message_presentation.dart)
- [mobile/test/features/activity/activity_page_test.dart](mobile/test/features/activity/activity_page_test.dart)
- [mobile/test/features/channels/agent_activity/transcript_item_widget_test.dart](mobile/test/features/channels/agent_activity/transcript_item_widget_test.dart)
- [mobile/test/features/channels/channel_actions_sheet_test.dart](mobile/test/features/channels/channel_actions_sheet_test.dart)
- [mobile/test/features/channels/channel_detail_page_test.dart](mobile/test/features/channels/channel_detail_page_test.dart)
- [mobile/test/features/channels/channel_detail_page_test/bubble_tests.dart](mobile/test/features/channels/channel_detail_page_test/bubble_tests.dart)
- [mobile/test/features/channels/channel_detail_page_test/presence_tests.dart](mobile/test/features/channels/channel_detail_page_test/presence_tests.dart)
- [mobile/test/features/channels/channel_management_provider_test.dart](mobile/test/features/channels/channel_management_provider_test.dart)
- [mobile/test/features/channels/channel_messages_provider_test.dart](mobile/test/features/channels/channel_messages_provider_test.dart)
- [mobile/test/features/channels/channel_reader_recovery_test.dart](mobile/test/features/channels/channel_reader_recovery_test.dart)
- [mobile/test/features/channels/channel_sections/channel_sections_manager_test.dart](mobile/test/features/channels/channel_sections/channel_sections_manager_test.dart)
- [mobile/test/features/channels/channel_sections/channel_sections_storage_test.dart](mobile/test/features/channels/channel_sections/channel_sections_storage_test.dart)
- [mobile/test/features/channels/channel_send_journey_test.dart](mobile/test/features/channels/channel_send_journey_test.dart)
- [mobile/test/features/channels/channel_typing_provider_test.dart](mobile/test/features/channels/channel_typing_provider_test.dart)
- [mobile/test/features/channels/channel_window_test.dart](mobile/test/features/channels/channel_window_test.dart)
- [mobile/test/features/channels/channels_page_test.dart](mobile/test/features/channels/channels_page_test.dart)
- [mobile/test/features/channels/channels_page_test/presence_tests.dart](mobile/test/features/channels/channels_page_test/presence_tests.dart)
- [mobile/test/features/channels/channels_page_test/read_seed_journey.dart](mobile/test/features/channels/channels_page_test/read_seed_journey.dart)
- [mobile/test/features/channels/compose_bar_test.dart](mobile/test/features/channels/compose_bar_test.dart)
- [mobile/test/features/channels/compose_bar_test/durable_mention_tests.dart](mobile/test/features/channels/compose_bar_test/durable_mention_tests.dart)
- [mobile/test/features/channels/compose_bar_test/exact_mention_tests.dart](mobile/test/features/channels/compose_bar_test/exact_mention_tests.dart)
- [mobile/test/features/channels/inline_agent_typing_test.dart](mobile/test/features/channels/inline_agent_typing_test.dart)
- [mobile/test/features/channels/me/chat_preflight_test.dart](mobile/test/features/channels/me/chat_preflight_test.dart)
- [mobile/test/features/channels/me/me_chat_assistant_test.dart](mobile/test/features/channels/me/me_chat_assistant_test.dart)
- [mobile/test/features/channels/me/me_page_test.dart](mobile/test/features/channels/me/me_page_test.dart)
- [mobile/test/features/channels/me/me_unread_test.dart](mobile/test/features/channels/me/me_unread_test.dart)
- [mobile/test/features/channels/me/solo_creation_tags_test.dart](mobile/test/features/channels/me/solo_creation_tags_test.dart)
- [mobile/test/features/channels/media_viewer_page/video_viewer_test.dart](mobile/test/features/channels/media_viewer_page/video_viewer_test.dart)
- [mobile/test/features/channels/members_sheet_test.dart](mobile/test/features/channels/members_sheet_test.dart)
- [mobile/test/features/channels/mentions/mention_candidates_test.dart](mobile/test/features/channels/mentions/mention_candidates_test.dart)
- [mobile/test/features/channels/mentions/mention_search_community_test.dart](mobile/test/features/channels/mentions/mention_search_community_test.dart)
- [mobile/test/features/channels/message_actions_test.dart](mobile/test/features/channels/message_actions_test.dart)
- [mobile/test/features/channels/message_content_custom_emoji_test.dart](mobile/test/features/channels/message_content_custom_emoji_test.dart)
- [mobile/test/features/channels/message_content_test.dart](mobile/test/features/channels/message_content_test.dart)
- [mobile/test/features/channels/reaction_row_test.dart](mobile/test/features/channels/reaction_row_test.dart)
- [mobile/test/features/channels/read_state/message_read_state_test.dart](mobile/test/features/channels/read_state/message_read_state_test.dart)
- [mobile/test/features/channels/read_state/read_state_format_test.dart](mobile/test/features/channels/read_state/read_state_format_test.dart)
- [mobile/test/features/channels/read_state/read_state_manager_test.dart](mobile/test/features/channels/read_state/read_state_manager_test.dart)
- [mobile/test/features/channels/read_state/read_state_provider_test.dart](mobile/test/features/channels/read_state/read_state_provider_test.dart)
- [mobile/test/features/channels/sidebar_sync_fixture.dart](mobile/test/features/channels/sidebar_sync_fixture.dart)
- [mobile/test/features/channels/thread_replies_provider_test.dart](mobile/test/features/channels/thread_replies_provider_test.dart)
- [mobile/test/features/channels/thread_reply_refresh_cases.dart](mobile/test/features/channels/thread_reply_refresh_cases.dart)
- [mobile/test/features/channels/timeline_message_test.dart](mobile/test/features/channels/timeline_message_test.dart)
- [mobile/test/features/channels/unread_badge/unread_badge_provider_test.dart](mobile/test/features/channels/unread_badge/unread_badge_provider_test.dart)
- [mobile/test/features/forum/forum_widgets_test.dart](mobile/test/features/forum/forum_widgets_test.dart)
- [mobile/test/features/profile/presence_cache_provider_test.dart](mobile/test/features/profile/presence_cache_provider_test.dart)
- [mobile/test/features/profile/presence_snapshot_test.dart](mobile/test/features/profile/presence_snapshot_test.dart)
- [mobile/test/features/profile/profile_avatar_test.dart](mobile/test/features/profile/profile_avatar_test.dart)
- [mobile/test/features/search/search_page_lazy_test.dart](mobile/test/features/search/search_page_lazy_test.dart)
- [mobile/test/features/search/search_page_test.dart](mobile/test/features/search/search_page_test.dart)
- [mobile/test/shared/me/me_assistants_test.dart](mobile/test/shared/me/me_assistants_test.dart)
- [mobile/test/shared/me/me_chat_creation_test.dart](mobile/test/shared/me/me_chat_creation_test.dart)
- [mobile/test/shared/relay/media_upload_test.dart](mobile/test/shared/relay/media_upload_test.dart)

</details>





This page details the implementation of the messaging, channel management, composition, rendering, and read-state synchronization systems within the Buzz Flutter mobile application (`mobile/`). Built on top of the Nostr protocol and managed via Riverpod, the mobile channels package coordinates real-time data streams, offline state preservation, and rich user interactions.

Sources: [mobile/lib/features/channels/channels_page.dart:1-169](), [mobile/lib/features/channels/channel_detail_page.dart:1-169](), [mobile/lib/features/channels/compose_bar.dart:1-79]()

---

## Channel Navigation & List

The primary navigation entry point for communities and messaging is `ChannelsPage`, which renders categorized lists of channels (streams, forums, and DMs) for which the authenticated user holds membership [mobile/lib/features/channels/channels_page.dart:110-121]().

### Implementation Details
- **Channel Discovery**: The `ChannelsNotifier` fetches memberships via `kind:39002` events tagged with the user's pubkey and resolves metadata using `kind:39000` events [mobile/lib/features/channels/channels_provider.dart:33-42]().
- **Real-time Subscriptions**: Active channels maintain live subscriptions via the `#h` tag to update `lastMessageAt` timestamps and unread counters [mobile/lib/features/channels/channels_provider.dart:40-42]().
- **Session Lifecycle**: `ChannelsNotifier` integrates with `relaySessionProvider` to invalidate and reload data upon connection restoration or app foreground resume [mobile/lib/features/channels/channels_provider.dart:115-135]().
- **Direct Message (DM) Resolution**: Participant names and avatars are resolved by querying `kind:0` profile metadata for non-local participants [mobile/lib/features/channels/channels_provider.dart:98-106]().
- **Unread Computation**: The `_computeUnreadChannelIds` function computes unread channel IDs by evaluating the `effectiveTimestamp` from the read state against the `latestObserved` event timestamp per channel [mobile/lib/features/channels/channels_page/body.dart:187-190]().
- **Channel Sections**: Channels can be organized into sections (e.g., "Starred", "Channels", "DMs") managed by `channelSectionsProvider` [mobile/lib/features/channels/channels_page/body.dart:110-111](). These sections can be expanded or collapsed, and their state is managed by `useState` hooks [mobile/lib/features/channels/channels_page/body.dart:147-149]().

### Data Flow: Channel List
The following diagram details how `ChannelsPage` interacts with Riverpod providers and `buzz-relay` to populate the channel list.

Title: Channel List Data Flow
```mermaid
graph TD
    subgraph "Relay Space"
        R["buzz-relay"]
    end

    subgraph "Flutter Provider Space"
        CP["channelsProvider(ChannelsNotifier)"]
        RS["relaySessionProvider"]
        CSP["channelSectionsProvider"]
        RSP["readStateProvider"]
    end

    subgraph "UI Space"
        CPage["ChannelsPage"]
        CSL["_SliverChannelsList"]
    end

    RS -- "fetchHistory(kind:39002)" --> R
    R -- "Membership Events" --> CP
    CP -- "fetchHistory(kind:39000)" --> R
    R -- "Channel Metadata" --> CP
    CP -- "watch" --> CPage
    CPage -- "build" --> CSL
    CSL -- "watch" --> CSP
    CSL -- "watch" --> RSP
```
Sources: [mobile/lib/features/channels/channels_provider.dart:97-152](), [mobile/lib/features/channels/channels_page.dart:123-170](), [mobile/lib/features/channels/channels_page/body.dart:108-112]()

---

## Messaging Surfaces

Messaging surfaces encompass the Channel Detail, Thread Detail, and Forum views.

### Channel Detail Page
`ChannelDetailPage` renders a virtualized message timeline using `ScrollablePositionedList` [mobile/lib/features/channels/channel_detail_page.dart:19-19]().
- **Deep Linking**: Supports jumping directly to target messages via `initialMessageId` using `_loadDeepLinkEvents` to fetch events outside the active window [mobile/lib/features/channels/channel_detail_page.dart:117-126]().
- **Typing Indicators**: Scopes typing events to the active channel via `channelTypingProvider` [mobile/lib/features/channels/channel_detail_page.dart:58-58]().
- **Member Preloading**: `_preloadMembers` loads channel members and caches their user profiles into `userCacheProvider` to ensure fast resolution of mentions and avatars [mobile/lib/features/channels/channel_detail_page.dart:128-150]().
- **DM Identity Gating**: For 1:1 DMs, `_subscribeToDmIdentityUpdates` subscribes to `kind:0` and `kind:10100` (Agent Identity) events to verify participant statuses [mobile/lib/features/channels/channel_detail_page.dart:152-169]().
- **Huddle Integration**: The page integrates with `MobileHuddleController` to manage in-channel audio/video calls, including participant lists and controls [mobile/lib/features/channels/channel_detail_page.dart:76-76]().

### Thread Detail Page
`ThreadDetailPage` focuses on a root message thread head and its direct replies [mobile/lib/features/channels/thread_detail_page.dart:81-108]().
- **Authoritative Subtree**: Queries the relay for the root thread tree, filtering for direct children of the active head [mobile/lib/features/channels/thread_detail_page.dart:133-140]().
- **Live Event Union**: Merges one-shot query results with live channel events via `mergeThreadEvents` to reflect incoming reactions, edits, and deletions instantly [mobile/lib/features/channels/thread_detail_page.dart:158-160]().

Sources: [mobile/lib/features/channels/channel_detail_page.dart:117-169](), [mobile/lib/features/channels/thread_detail_page.dart:81-163]()

---

## Message Composition & Mentions

The `ComposeBar` provides rich-text input, mention resolution, emoji pickers, and media upload handling [mobile/lib/features/channels/compose_bar.dart:71-72]().

### Mentions and Autocomplete
- **Trigger Detection**: The `findTrigger` utility identifies `@` or `#` triggers at word boundaries [mobile/lib/features/channels/compose_bar/helpers.dart:190-209]().
- **Candidate Ranking**: Mention suggestions are ranked using `MentionRanking` based on community membership and recent activity [mobile/lib/features/channels/mentions/mention_ranking.dart]().
- **Agent Integration**: Preloads relay agents and owner profiles so agents appear seamlessly in mention lists [mobile/lib/features/channels/compose_bar.dart:21-21]().
- **Draft Persistence**: Unsent message text is saved via `composeDraftsProvider`, preventing data loss across channel switches [mobile/lib/features/activity/compose_drafts_provider.dart]().

### Media Uploads
- **Blossom Integration**: Media uploads route through `mediaUploadServiceProvider` [mobile/lib/features/channels/compose_bar.dart:79]().
- **Native Platform Channels**: Uses `_mediaUploadPlatformChannel` and `_nativeAttachmentPopoverChannel` to interface with native iOS/Android pickers and popovers [mobile/test/features/channels/compose_bar_test.dart:145-162]().
- **Voice Notes**: The compose bar supports recording and attaching voice notes using `voiceNoteRecorderFactoryProvider` and `voiceNotePlayerFactoryProvider` [mobile/test/features/channels/compose_bar_test.dart:220-226]().

Sources: [mobile/lib/features/channels/compose_bar.dart:71-72](), [mobile/lib/features/channels/mentions/mention_ranking.dart](), [mobile/lib/features/channels/compose_bar/helpers.dart:190-209](), [mobile/test/features/channels/compose_bar_test.dart:145-162](), [mobile/test/features/channels/compose_bar_test.dart:220-226]()

---

## Message Rendering & Actions

Message contents are rendered via `MessageContent`, supporting custom markdown flavors, media carousels, and token pills [mobile/lib/features/channels/message_content.dart:95-183]().

### Content Pipeline
1. **Markdown Processing**: Parses raw Nostr event contents into structured widgets using `gpt_markdown` [mobile/lib/features/channels/message_content.dart:12-12]().
2. **Media Handling**: Extracts `imeta` tags to render image galleries, video previews, and file downloads via `openDownloadedFileProvider` [mobile/lib/features/channels/message_content.dart:59-82]().
3. **Reactions & Edits**: Renders reaction rows (`kind:7`) and applies updates for message edits (`kind:40003`) [mobile/lib/features/channels/reaction_row.dart](), [mobile/lib/features/channels/timeline_message.dart]()
4. **Mentions and Channel Links**: `MessageContent` renders `@mentions` and `#channel` links, providing tap handlers for navigation [mobile/lib/features/channels/message_content.dart:138-143](). Agent mentions receive a distinct robot treatment [mobile/lib/features/channels/message_content.dart:127-128]().

### Message Actions
`showMessageActions` provides context menus or bottom sheets for messages:
- **Copy & Share**: Copies message text/IDs or shares content via platform bridges [mobile/lib/features/channels/message_actions.dart:79-117]().
- **Moderation**: Provides options to delete messages (`kind:5`) or report content based on user roles [mobile/lib/features/channels/message_actions.dart:79-117]().
- **Reactions**: Users can add or remove emoji reactions to messages, managed by `reactionRowProvider` [mobile/lib/features/channels/reaction_row.dart]().

Sources: [mobile/lib/features/channels/message_content.dart:59-183](), [mobile/lib/features/channels/message_actions.dart:79-117](), [mobile/lib/features/channels/reaction_row.dart]()

---

## Read State Management

Read state is synchronized across devices using a hierarchical frontier rule, ensuring that viewing a channel or thread marks all nested messages as read unless specifically overridden.

### Implementation
- **Marking Read**: Triggered via `markContextRead` on the `readStateProvider` notifier when views mount or update [mobile/lib/features/activity/activity_page.dart:161-171]().
- **Unread Badges**: `ObservedUnreadEvent` evaluates individual event unread status by comparing event timestamps against effective channel read markers [mobile/lib/features/channels/unread_badge/observed_unread_event.dart]().
- **Deferred Updates**: `deferReadStateUpdate` is used to batch read state updates, preventing excessive writes and ensuring UI responsiveness [mobile/lib/shared/read_state/deferred_read_state_update.dart]().
- **Initial Seed**: The `_SliverChannelsList` seeds the read state for visible channels that don't have an existing read marker, using the `lastMessageAt` timestamp [mobile/lib/features/channels/channels_page/body.dart:171-183]().

### System Architecture: Messaging State
The following diagram maps UI interactions to the underlying Riverpod providers and state managers.

Title: Messaging Logic & Code Entities
```mermaid
graph LR
    subgraph "UI Space"
        CB["ComposeBar"]
        MC["MessageContent"]
        ML["ChannelDetailPage"]
        TD["ThreadDetailPage"]
    end

    subgraph "Provider Space"
        CMP["channelMessagesProvider"]
        RSP["readStateProvider"]
        SMP["sendMessageProvider"]
        TRP["threadRepliesProvider"]
    end

    subgraph "Storage & Core Logic"
        RSN["ReadStateNotifier"]
        TME["TimelineMessage"]
    end

    CB -- "onSend" --> SMP
    SMP -- "publish event" --> CMP
    ML -- "itemBuilder" --> TME
    TD -- "itemBuilder" --> TME
    TME -- "render" --> MC
    ML -- "onVisible" --> RSN
    TD -- "onVisible" --> RSN
    RSN -- "update" --> RSP
    TD -- "watch" --> TRP
```
Sources: [mobile/lib/features/channels/channel_detail_page.dart:1-12](), [mobile/lib/features/channels/compose_bar.dart:73-79](), [mobile/lib/features/channels/timeline_message.dart](), [mobile/lib/features/channels/channel_messages_provider.dart:28-60](), [mobile/lib/features/channels/thread_detail_page.dart:133-140]()

---

# Page: Mobile Platform Integration & Settings

# Mobile Platform Integration & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/buzz-push.md](docs/buzz-push.md)
- [mobile/README.md](mobile/README.md)
- [mobile/android/.gitignore](mobile/android/.gitignore)
- [mobile/android/app/build.gradle.kts](mobile/android/app/build.gradle.kts)
- [mobile/android/app/src/main/AndroidManifest.xml](mobile/android/app/src/main/AndroidManifest.xml)
- [mobile/android/app/src/main/kotlin/xyz/block/buzz/mobile/MainActivity.kt](mobile/android/app/src/main/kotlin/xyz/block/buzz/mobile/MainActivity.kt)
- [mobile/ios/.gitignore](mobile/ios/.gitignore)
- [mobile/ios/Flutter/Debug.xcconfig](mobile/ios/Flutter/Debug.xcconfig)
- [mobile/ios/Flutter/Release.xcconfig](mobile/ios/Flutter/Release.xcconfig)
- [mobile/ios/Runner.xcodeproj/project.pbxproj](mobile/ios/Runner.xcodeproj/project.pbxproj)
- [mobile/ios/Runner/AppDelegate.swift](mobile/ios/Runner/AppDelegate.swift)
- [mobile/ios/Runner/Base.lproj/Main.storyboard](mobile/ios/Runner/Base.lproj/Main.storyboard)
- [mobile/ios/Runner/Info.plist](mobile/ios/Runner/Info.plist)
- [mobile/ios/Runner/IosNavigationBar.swift](mobile/ios/Runner/IosNavigationBar.swift)
- [mobile/ios/Runner/SceneDelegate.swift](mobile/ios/Runner/SceneDelegate.swift)
- [mobile/ios/RunnerTests/RunnerTests.swift](mobile/ios/RunnerTests/RunnerTests.swift)
- [mobile/lib/features/channels/channel_mutes/channel_mutes_provider.dart](mobile/lib/features/channels/channel_mutes/channel_mutes_provider.dart)
- [mobile/lib/features/channels/channel_sections/channel_sections_provider.dart](mobile/lib/features/channels/channel_sections/channel_sections_provider.dart)
- [mobile/lib/features/channels/channel_sort/channel_sort_provider.dart](mobile/lib/features/channels/channel_sort/channel_sort_provider.dart)
- [mobile/lib/features/channels/channel_stars/channel_stars_provider.dart](mobile/lib/features/channels/channel_stars/channel_stars_provider.dart)
- [mobile/lib/features/channels/voice_note_recording.dart](mobile/lib/features/channels/voice_note_recording.dart)
- [mobile/lib/features/onboarding/hosted_connect_sheet.dart](mobile/lib/features/onboarding/hosted_connect_sheet.dart)
- [mobile/lib/features/pairing/pairing_page.dart](mobile/lib/features/pairing/pairing_page.dart)
- [mobile/lib/features/pairing/pairing_page/onboarding_connection_view.dart](mobile/lib/features/pairing/pairing_page/onboarding_connection_view.dart)
- [mobile/lib/features/pairing/pairing_page/pairing_welcome_view.dart](mobile/lib/features/pairing/pairing_page/pairing_welcome_view.dart)
- [mobile/lib/features/pairing/pairing_page/two_finger_double_tap.dart](mobile/lib/features/pairing/pairing_page/two_finger_double_tap.dart)
- [mobile/lib/features/pairing/pairing_provider.dart](mobile/lib/features/pairing/pairing_provider.dart)
- [mobile/lib/features/pairing/pairing_qr_scanner.dart](mobile/lib/features/pairing/pairing_qr_scanner.dart)
- [mobile/lib/features/pairing/pairing_qr_scanner/dynamic_island_portal.dart](mobile/lib/features/pairing/pairing_qr_scanner/dynamic_island_portal.dart)
- [mobile/lib/features/pairing/pairing_qr_scanner/scanner_camera.dart](mobile/lib/features/pairing/pairing_qr_scanner/scanner_camera.dart)
- [mobile/lib/hosted_app_gate.dart](mobile/lib/hosted_app_gate.dart)
- [mobile/lib/onboarding_app_entry.dart](mobile/lib/onboarding_app_entry.dart)
- [mobile/lib/shared/community/community.dart](mobile/lib/shared/community/community.dart)
- [mobile/lib/shared/community/community_storage.dart](mobile/lib/shared/community/community_storage.dart)
- [mobile/lib/shared/hosted/builderlab_account.dart](mobile/lib/shared/hosted/builderlab_account.dart)
- [mobile/lib/shared/hosted/hosted_communities.dart](mobile/lib/shared/hosted/hosted_communities.dart)
- [mobile/lib/shared/hosted/hosted_flow.dart](mobile/lib/shared/hosted/hosted_flow.dart)
- [mobile/lib/shared/hosted/hosted_identity_service.dart](mobile/lib/shared/hosted/hosted_identity_service.dart)
- [mobile/lib/shared/identity_transfer/nsec_import_sheet.dart](mobile/lib/shared/identity_transfer/nsec_import_sheet.dart)
- [mobile/lib/shared/push/dev_push_lease.dart](mobile/lib/shared/push/dev_push_lease.dart)
- [mobile/lib/shared/push/push_bootstrap.dart](mobile/lib/shared/push/push_bootstrap.dart)
- [mobile/lib/shared/push/push_relay_capability_provider.dart](mobile/lib/shared/push/push_relay_capability_provider.dart)
- [mobile/lib/shared/push/push_subscription.dart](mobile/lib/shared/push/push_subscription.dart)
- [mobile/lib/shared/relay/relay_provider.dart](mobile/lib/shared/relay/relay_provider.dart)
- [mobile/lib/shared/theme/buzz_icons.dart](mobile/lib/shared/theme/buzz_icons.dart)
- [mobile/lib/shared/theme/community_theme_provider.dart](mobile/lib/shared/theme/community_theme_provider.dart)
- [mobile/lib/shared/widgets/app_route_observer.dart](mobile/lib/shared/widgets/app_route_observer.dart)
- [mobile/lib/shared/widgets/frosted_app_bar.dart](mobile/lib/shared/widgets/frosted_app_bar.dart)
- [mobile/lib/shared/widgets/frosted_scaffold.dart](mobile/lib/shared/widgets/frosted_scaffold.dart)
- [mobile/lib/shared/widgets/ios_navigation_bar.dart](mobile/lib/shared/widgets/ios_navigation_bar.dart)
- [mobile/test/features/onboarding/hosted_communities_test.dart](mobile/test/features/onboarding/hosted_communities_test.dart)
- [mobile/test/features/onboarding/hosted_journeys_test.dart](mobile/test/features/onboarding/hosted_journeys_test.dart)
- [mobile/test/features/onboarding/onboarding_entry_routes_test.dart](mobile/test/features/onboarding/onboarding_entry_routes_test.dart)
- [mobile/test/features/pairing/pairing_page_test.dart](mobile/test/features/pairing/pairing_page_test.dart)
- [mobile/test/features/pairing/pairing_provider_test.dart](mobile/test/features/pairing/pairing_provider_test.dart)
- [mobile/test/features/pairing/pairing_qr_scanner_test.dart](mobile/test/features/pairing/pairing_qr_scanner_test.dart)
- [mobile/test/features/settings/notification_toggle_test.dart](mobile/test/features/settings/notification_toggle_test.dart)
- [mobile/test/helpers/hosted_journey_fixture.dart](mobile/test/helpers/hosted_journey_fixture.dart)
- [mobile/test/shared/community/community_provider_test.dart](mobile/test/shared/community/community_provider_test.dart)
- [mobile/test/shared/community/community_storage_test.dart](mobile/test/shared/community/community_storage_test.dart)
- [mobile/test/shared/community/community_test.dart](mobile/test/shared/community/community_test.dart)
- [mobile/test/shared/crypto/reconnect_crypto_test.dart](mobile/test/shared/crypto/reconnect_crypto_test.dart)
- [mobile/test/shared/push/dev_push_lease_test.dart](mobile/test/shared/push/dev_push_lease_test.dart)
- [mobile/test/shared/push/push_bootstrap_test.dart](mobile/test/shared/push/push_bootstrap_test.dart)
- [mobile/test/shared/push/push_subscription_test.dart](mobile/test/shared/push/push_subscription_test.dart)
- [mobile/test/shared/push/push_unconfigured_build_test.dart](mobile/test/shared/push/push_unconfigured_build_test.dart)
- [mobile/test/shared/relay/relay_config_auth_test.dart](mobile/test/shared/relay/relay_config_auth_test.dart)
- [mobile/test/shared/theme/tabler_icon_render_test.dart](mobile/test/shared/theme/tabler_icon_render_test.dart)
- [mobile/test/shared/widgets/frosted_app_bar_test.dart](mobile/test/shared/widgets/frosted_app_bar_test.dart)
- [mobile/test/shared/widgets/frosted_scaffold_test.dart](mobile/test/shared/widgets/frosted_scaffold_test.dart)
- [mobile/test/widget_test.dart](mobile/test/widget_test.dart)
- [scripts/mobile-worktree-clean.sh](scripts/mobile-worktree-clean.sh)
- [scripts/mobile-worktree-overrides.sh](scripts/mobile-worktree-overrides.sh)
- [scripts/test-mobile-worktree-overrides.sh](scripts/test-mobile-worktree-overrides.sh)

</details>



## Purpose and Scope
This page covers the native platform integration layer and global application surfaces of the Buzz mobile client (Flutter/iOS/Android). It details native configuration files (`Info.plist`, `AndroidManifest.xml`, `AppDelegate.swift`), push notification architecture via `BuzzPushKit` and APNs/FCM, worktree-aware debug build isolation, secure key storage, device pairing (NIP-AB), frosted-glass UI styling, and the implementation of primary global surfaces: Home, Activity (Inbox), Search, and Settings.

---

## Native Configuration & Build Integration

Buzz relies on platform-specific entry points, build settings, and manifests to configure hardware access, notification service extensions, and isolation for local multi-worktree development.

### iOS Integration (`Info.plist` & `AppDelegate`)
*   **Permissions & Privacy**: `Info.plist` defines requirements for camera usage (profile photos and QR pairing), photo library access (message attachments), microphone usage (Huddles and voice notes), and Face ID for sensitive credential transfers [mobile/ios/Runner/Info.plist:50-59](). It also defines URL schemes for deep linking [mobile/ios/Runner/Info.plist:29-40]().
*   **App Delegate & Method Channels**: `AppDelegate.swift` acts as the native host bridging Flutter to platform services. It sets up method channels for media uploads (`buzz/media_upload`), push notifications (`buzz/push`), haptics (`buzz/haptics`), QR scanning (`buzz/qr_sampler`), and inline photo pickers [mobile/ios/Runner/AppDelegate.swift:114-140](). It also registers platform view factories like `IosMediaCarouselFactory` and `IosNavigationBarFactory` [mobile/ios/Runner/AppDelegate.swift:70-73]().
*   **Notification Service Extension**: `NotificationService.swift` and `BuzzPushKit` are integrated directly into the iOS build target (`Runner.xcodeproj`) to process incoming encrypted payloads in the background [mobile/ios/Runner.xcodeproj/project.pbxproj:18-21]().

### Android Integration (`AndroidManifest.xml`)
*   **Intent Filters**: `MainActivity.kt` configures custom URI schemes (`buzz://`) to handle incoming deep links and push notification taps directly.
*   **Window Management**: Custom window soft input adjustments handle viewport resizing when the software keyboard appears, preserving visibility of the `ComposeBar`.

### Worktree-Aware Debug Identity
To support running multiple local development branches simultaneously, Buzz applies a worktree-aware identity system during debug builds [mobile/README.md:92-104]().
*   **iOS**: `WorktreeOverrides.xcconfig` assigns a unique bundle identifier suffix based on the worktree directory name (`xyz.block.buzz.dev.mobile.<slug>`) [mobile/README.md:107-112]().
*   **Android**: `build.gradle.kts` consumes `worktree.properties` to set an `applicationIdSuffix` for debug builds, ensuring side-by-side installations of different branches without login collisions [mobile/README.md:113-128]().

**Sources:**
* [mobile/ios/Runner/AppDelegate.swift:9-140]()
* [mobile/ios/Runner.xcodeproj/project.pbxproj:18-21]()
* [mobile/ios/Runner/Info.plist:29-59]()
* [mobile/README.md:92-128]()

---

## Push Notification Setup (`BuzzPushKit`)

Buzz implements a fail-closed, relay-scoped push notification architecture using `BuzzPushKit` and the `buzz-push-gateway` service.

### Push Lifecycle & Enrollment
1.  **Capability Discovery**: Following authenticated connection to a relay advertising a NIP-11 `nip-pl` push descriptor, Buzz queries the device push authorization status.
2.  **APNs/FCM Registration**: If authorized, the native app registers with Apple Push Notification service (or Firebase on Android) to obtain a device token. The `AppDelegate` handles `didRegisterForRemoteNotificationsWithDeviceToken` to capture the APNs token [mobile/ios/Runner/AppDelegate.swift:128-130]().
3.  **Endpoint Grant & Snapshot Bridge**: `BuzzPushEndpointGrantKeychainStore` securely stores enrollment credentials in the keychain, synchronized across app extensions via `BuzzPushSnapshotBridge` using app group containers [mobile/ios/Runner/AppDelegate.swift:18-32]().
4.  **Gateway URL**: Configured via the `BUZZ_PUSH_GATEWAY_URL` build setting (validated at compile time to require an HTTPS origin without an explicit port) [mobile/README.md:145-149]().
5.  **Bootstrap**: `BuzzPushRegistrationBootstrap` manages the registration process, including retries for failed attempts [mobile/lib/shared/push/push_bootstrap.dart:102-140]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Relay Push Capability"
        "APNs Registration"
        "Keychain Grant Storage"
        "Push Bootstrap"
    end

    subgraph "Code Entity Space"
        AppDel["AppDelegate [mobile/ios/Runner/AppDelegate.swift]"]
        GrantStore["BuzzPushEndpointGrantKeychainStore [mobile/ios/Runner/AppDelegate.swift:18]"]
        SnapshotBridge["BuzzPushSnapshotBridge [mobile/ios/Runner/AppDelegate.swift:27]"]
        PushBootstrap["BuzzPushRegistrationBootstrap [mobile/lib/shared/push/push_bootstrap.dart:102]"]
    end

    "Relay Push Capability" --> AppDel
    "APNs Registration" --> AppDel
    AppDel --> GrantStore
    GrantStore --> SnapshotBridge
    PushBootstrap --> AppDel
```
*Figure 1: Push Notification Initialization and Storage Bridge*

**Sources:**
* [mobile/ios/Runner/AppDelegate.swift:18-32]()
* [mobile/ios/Runner.xcodeproj/project.pbxproj:18-21]()
* [mobile/README.md:145-149]()
* [mobile/lib/shared/push/push_bootstrap.dart:102-140]()

---

## Deep Link Handling & Community Pairing (NIP-AB)

### Deep Linking
Deep links (such as `buzz://channel/id`) are intercepted by platform intents and dispatched into the Flutter application state via `pendingDeepLinkProvider` [mobile/lib/features/pairing/pairing_page.dart:128-131](). Navigation services resolve these links to specific routes or message threads, even if they fall outside the current pagination window.

### Community Pairing Flow
Device-to-device pairing transfers identity and relay configurations from a desktop client to mobile using NIP-AB protocols.
1.  **QR Scanning**: The user scans a `nostrpair://` QR code via `PairingPage` [mobile/lib/features/pairing/pairing_page.dart:92-100](). The `openScanner` function handles the UI for this, potentially using a dynamic island portal on iOS [mobile/lib/features/pairing/pairing_page.dart:145-169]().
2.  **SAS Verification**: A Short Authentication String (SAS) confirmation view (`_SasVerificationView`) ensures cryptographic binding between devices before committing credentials. The `confirmSas` method in `PairingNotifier` handles this user approval [mobile/lib/features/pairing/pairing_provider.dart:133-142]().
3.  **Secure Storage**: Transferred keys and secrets are written directly to platform-native secure storage. The `authorizeIdentityExport` method in `PairingNotifier` handles authorization for sensitive identity transfers, potentially using biometrics [mobile/lib/features/pairing/pairing_provider.dart:102-131]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        "QR Code Scan"
        "SAS Verification"
        "Identity Transfer"
    end

    subgraph "Code Entity Space"
        PairingPage["PairingPage [mobile/lib/features/pairing/pairing_page.dart]"]
        PairingNotifier["PairingNotifier [mobile/lib/features/pairing/pairing_provider.dart]"]
        AuthStorage["Secure Key Storage (Keychain/KeyStore)"]
        PendingDeepLinkProvider["pendingDeepLinkProvider [mobile/lib/shared/deeplink/pending_deep_link_provider.dart]"]
    end

    "QR Code Scan" --> PairingPage
    PairingPage -- "calls pair()" --> PairingNotifier
    PairingPage -- "handles deep links" --> PendingDeepLinkProvider
    PairingNotifier -- "confirmSas()" --> PairingPage
    PairingNotifier -- "authorizeIdentityExport()" --> AuthStorage
```
*Figure 2: Pairing Architecture and Data Flow*

**Sources:**
* [mobile/lib/features/pairing/pairing_page.dart:92-169]()
* [mobile/lib/features/pairing/pairing_provider.dart:102-142]()

---

## Secure Storage & Theming Architecture

### Secure Storage
Sensitive credentials (such as the Nostr private key `nsec` and relay session tokens) are stored using `flutter_secure_storage`, which relies on the iOS **Keychain** and Android **AES KeyStore**. Caching layers like `userCacheProvider` and `userStatusCacheProvider` handle user profile preloading to eliminate redundant network round-trips during navigation.

### Theming & Frosted Surfaces
The mobile app utilizes a catppuccin-inspired color palette governed by `AppTheme`.
*   **Frosted Glass Effect**: `FrostedScaffold` and `FrostedAppBar` apply runtime backdrop filters (`ImageFilter.blur`) combined with translucent surface opacities [mobile/lib/shared/widgets/frosted_app_bar.dart:144-155](). The `IosNavigationBarFactory` also uses `UIGlassEffect` on iOS 26.0+ for native frosted effects [mobile/ios/Runner/IosNavigationBar.swift:34-37]().
*   **Dynamic Geometry**: Methods like `frostedAppBarHeight` dynamically calculate header layout heights based on device platforms, safe areas, and dynamic text scalar metrics [mobile/lib/shared/widgets/frosted_app_bar.dart:67-86](). `FrostedScaffold` uses `IosNavigationMetrics` to account for native large titles [mobile/lib/shared/widgets/frosted_scaffold.dart:70-72]().

**Sources:**
* [mobile/lib/shared/widgets/frosted_app_bar.dart:67-155]()
* [mobile/lib/shared/widgets/frosted_scaffold.dart:70-72]()
* [mobile/ios/Runner/IosNavigationBar.swift:34-37]()

---

## Global Surfaces: Home, Activity, Search & Settings

### Home & Tab Navigation (`HomePage`)
`HomePage` manages the primary root scaffold containing the bottom navigation bar and active tab views (`ChannelsPage`, `ActivityPage`, and `SearchPage`).
*   **Floating Navigation Bar**: Renders a pill-style navigation bar with smooth icon-weight transitions and unread badge animations.
*   **Settings Transition Backdrops**: Coordinates background scale transforms and gradients when navigating into modal settings surfaces.

### Activity Page (Inbox)
`ActivityPage` provides a conversation-oriented inbox aggregating mentions, replies, and notifications. Row interactions trigger `markItemRead`, synchronizing read states across the client session.

### Search Page
`SearchPage` delivers global search across channels, messages, and member accounts.
*   **Dynamic Search Header**: Features a fluid search field transition that animates from an idle header bar into an active search input with a cancellation action.
*   **Filter Integration**: Utilizes `_SearchFilter` chips (`all`, `messages`, `channels`, `people`) to narrow result queries dynamically.

### Settings Page
`SettingsPage` provides centralized control over user accounts and application preferences.
*   **Sections**: Modularized into profile headers, status updates (`_StatusSection`), profile attributes (`_ProfileSection`), notification toggles (`_NotificationsSection`), connection details (`_ConnectionSection`), and package version footers (`_VersionFooter`).
*   **Native Gestures**: Incorporates iOS glass close buttons and standard platform haptic feedback on dismissal.

| Surface | Key Widget / Class | Core Responsibilities |
| :--- | :--- | :--- |
| **Home Navigation** | `HomePage` | Manages bottom tabs, floating tab bar, and modal transitions |
| **Activity Inbox** | `ActivityPage` | Aggregates notifications, mentions, and thread replies |
| **Search View** | `SearchPage` | Provides filtered search across messages, channels, and people |
| **Settings Panel** | `SettingsPage` | Manages profile info, push notifications, and device pairing |

**Sources:**
* No new sources were provided for this section.

---

# Page: Web Application & Git Integration

# Web Application & Git Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/buzz-auth/src/nip98.rs](crates/buzz-auth/src/nip98.rs)
- [crates/buzz-cli/src/commands/repo_default_branch.rs](crates/buzz-cli/src/commands/repo_default_branch.rs)
- [crates/buzz-cli/src/commands/repos.rs](crates/buzz-cli/src/commands/repos.rs)
- [crates/buzz-db/src/store/artifact_postgres_tests.rs](crates/buzz-db/src/store/artifact_postgres_tests.rs)
- [crates/buzz-db/src/store/artifact_query.rs](crates/buzz-db/src/store/artifact_query.rs)
- [crates/buzz-db/src/store/personal_read/projection.rs](crates/buzz-db/src/store/personal_read/projection.rs)
- [crates/buzz-relay/src/api/bridge/thread_window.rs](crates/buzz-relay/src/api/bridge/thread_window.rs)
- [crates/buzz-relay/src/api/git/cas_publish.rs](crates/buzz-relay/src/api/git/cas_publish.rs)
- [crates/buzz-relay/src/api/git/hydrate.rs](crates/buzz-relay/src/api/git/hydrate.rs)
- [crates/buzz-relay/src/api/git/manifest.rs](crates/buzz-relay/src/api/git/manifest.rs)
- [crates/buzz-relay/src/api/git/mod.rs](crates/buzz-relay/src/api/git/mod.rs)
- [crates/buzz-relay/src/api/git/settings.rs](crates/buzz-relay/src/api/git/settings.rs)
- [crates/buzz-relay/src/api/git/settings_tests.rs](crates/buzz-relay/src/api/git/settings_tests.rs)
- [crates/buzz-relay/src/api/git/store.rs](crates/buzz-relay/src/api/git/store.rs)
- [crates/buzz-relay/src/api/git/transport.rs](crates/buzz-relay/src/api/git/transport.rs)
- [crates/buzz-relay/src/api/invites.rs](crates/buzz-relay/src/api/invites.rs)
- [crates/buzz-relay/src/api/media.rs](crates/buzz-relay/src/api/media.rs)
- [crates/buzz-relay/src/api/workflows.rs](crates/buzz-relay/src/api/workflows.rs)
- [crates/buzz-relay/src/invite_token.rs](crates/buzz-relay/src/invite_token.rs)
- [crates/buzz-relay/src/nip_fi_shadow.rs](crates/buzz-relay/src/nip_fi_shadow.rs)
- [desktop/src-tauri/src/commands/join_policy.rs](desktop/src-tauri/src/commands/join_policy.rs)
- [desktop/src/features/communities/ui/CommunityEditForm.tsx](desktop/src/features/communities/ui/CommunityEditForm.tsx)
- [desktop/src/features/onboarding/communityOnboarding.test.mjs](desktop/src/features/onboarding/communityOnboarding.test.mjs)
- [desktop/src/features/onboarding/ui/PendingInviteGate.tsx](desktop/src/features/onboarding/ui/PendingInviteGate.tsx)
- [desktop/src/features/onboarding/useClaimInvite.ts](desktop/src/features/onboarding/useClaimInvite.ts)
- [desktop/src/shared/api/inviteHelpers.test.mjs](desktop/src/shared/api/inviteHelpers.test.mjs)
- [desktop/src/shared/api/inviteHelpers.ts](desktop/src/shared/api/inviteHelpers.ts)
- [desktop/src/shared/api/invites.test.mjs](desktop/src/shared/api/invites.test.mjs)
- [desktop/src/shared/api/invites.ts](desktop/src/shared/api/invites.ts)
- [docs/git-on-object-storage.md](docs/git-on-object-storage.md)
- [docs/spec/GitOnObjectStore.cfg](docs/spec/GitOnObjectStore.cfg)
- [docs/spec/GitOnObjectStore.tla](docs/spec/GitOnObjectStore.tla)
- [web/src/features/invite/invite-api.ts](web/src/features/invite/invite-api.ts)
- [web/src/features/invite/ui/InvitePage.tsx](web/src/features/invite/ui/InvitePage.tsx)
- [web/src/features/repos/git-client.ts](web/src/features/repos/git-client.ts)
- [web/src/features/repos/use-git-browse.ts](web/src/features/repos/use-git-browse.ts)
- [web/src/shared/lib/buzz-download.ts](web/src/shared/lib/buzz-download.ts)
- [web/src/shared/lib/nip98.ts](web/src/shared/lib/nip98.ts)
- [web/src/shared/lib/nostr-client.ts](web/src/shared/lib/nostr-client.ts)
- [web/src/shared/lib/nostr-signer.ts](web/src/shared/lib/nostr-signer.ts)
- [web/tests/e2e/smoke.spec.ts](web/tests/e2e/smoke.spec.ts)

</details>



The Buzz ecosystem extends beyond the desktop client through a standalone Web Application and a suite of Git integration tools. The web application serves as a lightweight repository browser and the primary landing surface for community invites [web/src/features/invite/ui/InvitePage.tsx:42-61](). The Git integration leverages the Nostr protocol for repository management, supported by a specialized Smart HTTP transport in the relay that operates over object storage rather than a persistent filesystem [crates/buzz-relay/src/api/git/transport.rs:3-9]().

### System Overview

The web application is built with React and Vite, providing a read-only interface for repository browsing and a portal for claiming community invites [web/src/features/invite/ui/InvitePage.tsx:42-61](). It interacts with `buzz-relay` through a Git Smart HTTP transport that implements NIP-98 authentication [crates/buzz-relay/src/api/git/transport.rs:3-9]().

#### Code Entity Mapping: Web & Git Pipeline

```mermaid
graph TD
    subgraph "Web App (React/Vite)"
        RepoUI["ReposPage / RepoDetailPage"] -- "uses" --> GitClient["git-client.ts"]
        GitClient -- "calls" --> IsoGit["isomorphic-git"]
        IsoGit -- "NIP-98 Auth" --> RelayGit["transport.rs (Axum)"]
        InvitePage["InvitePage.tsx"] -- "claims invite" --> InviteAPI["invite-api.ts"]
        InviteAPI -- "POST /api/invites/claim" --> RelayInvites["invites.rs"]
    end

    subgraph "Relay (Rust/Axum)"
        RelayGit["transport.rs"] -- "hydrates" --> Hydrate["hydrate.rs"]
        Hydrate -- "reads" --> GitStore["store.rs"]
        GitStore -- "accesses" --> S3["Object Storage (S3/MinIO)"]
        RelayInvites["invites.rs"] -- "manages" --> InviteToken["invite_token.rs"]
        RelayInvites -- "persists" --> Db["buzz-db"]
    end

    subgraph "Local Git Tooling"
        GitCLI["git push/pull"] -- "helper" --> CredHelper["git-credential-nostr"]
        CredHelper -- "signs" --> NIP98["Kind 27235 Event"]
    end

    NIP98 -.-> RelayGit
```
Sources: [web/src/features/invite/ui/InvitePage.tsx:42-61](), [crates/buzz-relay/src/api/git/transport.rs:3-9](), [crates/buzz-relay/src/api/git/hydrate.rs:34-37](), [crates/buzz-relay/src/api/git/cas_publish.rs:22-28](), [web/src/features/invite/invite-api.ts](), [crates/buzz-relay/src/api/invites.rs](), [crates/buzz-relay/src/invite_token.rs]()

---

## Web Repo Browser & Invite UI

The web application provides a read-only view of a community's code assets and handles the entry flow for new members. It manages repository files, trees, references, and `README` rendering while offering seamless onboarding via relay invite tokens [web/src/features/invite/ui/InvitePage.tsx:42-61](). The `InvitePage` component handles the logic for displaying join policies, age attestation, and the actual claiming of an invite, either in the desktop app or directly in the browser using a NIP-07 provider [web/src/features/invite/ui/InvitePage.tsx:107-133](). The relay's `/api/invites/claim` endpoint is deliberately exempt from the relay-membership gate, as its purpose is to allow non-members to join [crates/buzz-relay/src/api/invites.rs:8-10]().

For deep technical details on the web app's `ReposPage`, `RepoDetailPage`, blob viewer, `OrgSidebar`, invite token flows, and the relay-side git-on-object-storage transport, see [Web Repo Browser & Invite UI](#6.1).

Sources: [web/src/features/invite/ui/InvitePage.tsx:42-61](), [web/src/features/invite/ui/InvitePage.tsx:107-133](), [crates/buzz-relay/src/api/invites.rs:8-10]()

---

## buzz-cli & buzz-sdk

The `buzz-cli` and `buzz-sdk` provide the foundational tools for interacting with the Buzz protocol from the command line and programmatically, specifically optimized for agentic workflows. Agents use the CLI as their primary tool for workspace interaction, handling channels, messages, pull requests, workflows, patches, and issues. The `buzz-sdk` provides typed event builders for constructing Nostr events that conform to the Buzz protocol.

For deep technical details on the command set, typed event builders, and agent workspace operations, see [buzz-cli & buzz-sdk](#6.2).

Sources: [crates/buzz-relay/src/api/git/transport.rs:3-9]()

---

## Git Smart HTTP Integration

Buzz relays implement a Git Smart HTTP backend that authenticates via Nostr NIP-98 tokens. The relay does not store permanent bare repositories on disk; instead, it materializes ephemeral workspaces on-demand from an object-store manifest [crates/buzz-relay/src/api/git/hydrate.rs:34-37]().

### The Git-on-Object-Storage Protocol

The relay implements a specialized protocol for hosting Git repositories on S3-compatible backends with no persistent filesystem [docs/git-on-object-storage.md:7-12]().

*   **Content Addressing**: Pack and manifest keys are cryptographic digests of their bytes, treated as immutable by protocol discipline [docs/git-on-object-storage.md:95-101]().
*   **CAS Pointer Swap**: The current state of every ref is captured by a single mutable *manifest pointer* updated by atomic compare-and-swap (CAS) [crates/buzz-relay/src/api/git/cas_publish.rs:22-28]().
*   **Hydration**: Every request materializes an ephemeral bare repo from the manifest via `hydrate_for_read` or `hydrate_for_write`, runs the Git subprocess, and discards the tree on scope exit [crates/buzz-relay/src/api/git/hydrate.rs:34-37]().

### Authentication & Authorization

Authentication is handled by the `GitAuth` extractor, which validates NIP-98 events (Kind 27235) in the `Authorization` header [crates/buzz-relay/src/api/git/transport.rs:62-77]().

*   **Read Access**: Requires active membership in the repository's bound channel, verified during the request lifecycle [crates/buzz-relay/src/api/git/transport.rs:67-69]().
*   **Write Access**: Push authorization is additionally handled by a `pre-receive` hook which checks role-based protection rules [crates/buzz-relay/src/api/git/transport.rs:69-72]().

#### Sequence Diagram: Git Push Flow

```mermaid
sequenceDiagram
    participant Git as "git push"
    participant Helper as "git-credential-nostr"
    participant Relay as "buzz-relay (transport.rs)"
    participant S3 as "Object Storage"
    
    Git->>Helper: "get credentials"
    Helper-->>Git: "password = base64(NIP-98 Event)"
    Git->>Relay: "POST /git-receive-pack (Auth: Nostr <token>)"
    Relay->>Relay: "GitAuth::from_request_parts()"
    Relay->>Relay: "hydrate_for_write()"
    Relay->>Relay: "run git-receive-pack"
    Relay->>Relay: "cas_publish()"
    Relay->>S3: "put_pack & CAS manifest pointer"
    Relay-->>Git: "200 OK (or 409 Conflict)"
```
Sources: [crates/buzz-relay/src/api/git/transport.rs:62-77](), [crates/buzz-relay/src/api/git/hydrate.rs:34-37](), [crates/buzz-relay/src/api/git/cas_publish.rs:22-28](), [docs/git-on-object-storage.md:7-12]()

---

# Page: Web Repo Browser & Invite UI

# Web Repo Browser & Invite UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sprig.yml](.github/workflows/sprig.yml)
- [bin/.pnpm-11.4.0.pkg](bin/.pnpm-11.4.0.pkg)
- [bin/pnpm](bin/pnpm)
- [crates/buzz-auth/src/nip98.rs](crates/buzz-auth/src/nip98.rs)
- [crates/buzz-cli/src/commands/repo_default_branch.rs](crates/buzz-cli/src/commands/repo_default_branch.rs)
- [crates/buzz-cli/src/commands/repos.rs](crates/buzz-cli/src/commands/repos.rs)
- [crates/buzz-db/src/store/artifact_postgres_tests.rs](crates/buzz-db/src/store/artifact_postgres_tests.rs)
- [crates/buzz-db/src/store/artifact_query.rs](crates/buzz-db/src/store/artifact_query.rs)
- [crates/buzz-db/src/store/personal_read/projection.rs](crates/buzz-db/src/store/personal_read/projection.rs)
- [crates/buzz-relay/src/api/bridge/thread_window.rs](crates/buzz-relay/src/api/bridge/thread_window.rs)
- [crates/buzz-relay/src/api/git/cas_publish.rs](crates/buzz-relay/src/api/git/cas_publish.rs)
- [crates/buzz-relay/src/api/git/hydrate.rs](crates/buzz-relay/src/api/git/hydrate.rs)
- [crates/buzz-relay/src/api/git/manifest.rs](crates/buzz-relay/src/api/git/manifest.rs)
- [crates/buzz-relay/src/api/git/mod.rs](crates/buzz-relay/src/api/git/mod.rs)
- [crates/buzz-relay/src/api/git/settings.rs](crates/buzz-relay/src/api/git/settings.rs)
- [crates/buzz-relay/src/api/git/settings_tests.rs](crates/buzz-relay/src/api/git/settings_tests.rs)
- [crates/buzz-relay/src/api/git/store.rs](crates/buzz-relay/src/api/git/store.rs)
- [crates/buzz-relay/src/api/git/transport.rs](crates/buzz-relay/src/api/git/transport.rs)
- [crates/buzz-relay/src/api/invites.rs](crates/buzz-relay/src/api/invites.rs)
- [crates/buzz-relay/src/api/media.rs](crates/buzz-relay/src/api/media.rs)
- [crates/buzz-relay/src/api/workflows.rs](crates/buzz-relay/src/api/workflows.rs)
- [crates/buzz-relay/src/invite_token.rs](crates/buzz-relay/src/invite_token.rs)
- [crates/buzz-relay/src/nip_fi_shadow.rs](crates/buzz-relay/src/nip_fi_shadow.rs)
- [crates/sprig/Cargo.toml](crates/sprig/Cargo.toml)
- [crates/sprig/src/main.rs](crates/sprig/src/main.rs)
- [desktop/src-tauri/src/commands/join_policy.rs](desktop/src-tauri/src/commands/join_policy.rs)
- [desktop/src/features/communities/ui/CommunityEditForm.tsx](desktop/src/features/communities/ui/CommunityEditForm.tsx)
- [desktop/src/features/onboarding/communityOnboarding.test.mjs](desktop/src/features/onboarding/communityOnboarding.test.mjs)
- [desktop/src/features/onboarding/ui/PendingInviteGate.tsx](desktop/src/features/onboarding/ui/PendingInviteGate.tsx)
- [desktop/src/features/onboarding/useClaimInvite.ts](desktop/src/features/onboarding/useClaimInvite.ts)
- [desktop/src/shared/api/inviteHelpers.test.mjs](desktop/src/shared/api/inviteHelpers.test.mjs)
- [desktop/src/shared/api/inviteHelpers.ts](desktop/src/shared/api/inviteHelpers.ts)
- [desktop/src/shared/api/invites.test.mjs](desktop/src/shared/api/invites.test.mjs)
- [desktop/src/shared/api/invites.ts](desktop/src/shared/api/invites.ts)
- [docs/git-on-object-storage.md](docs/git-on-object-storage.md)
- [docs/spec/GitOnObjectStore.cfg](docs/spec/GitOnObjectStore.cfg)
- [docs/spec/GitOnObjectStore.tla](docs/spec/GitOnObjectStore.tla)
- [mobile/android/gradle/wrapper/gradle-wrapper.properties](mobile/android/gradle/wrapper/gradle-wrapper.properties)
- [mobile/android/settings.gradle.kts](mobile/android/settings.gradle.kts)
- [package.json](package.json)
- [patches/isomorphic-git.patch](patches/isomorphic-git.patch)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/build-sprig.sh](scripts/build-sprig.sh)
- [web/package.json](web/package.json)
- [web/src/features/invite/invite-api.ts](web/src/features/invite/invite-api.ts)
- [web/src/features/invite/ui/InvitePage.tsx](web/src/features/invite/ui/InvitePage.tsx)
- [web/src/features/repos/git-client.ts](web/src/features/repos/git-client.ts)
- [web/src/features/repos/use-git-browse.ts](web/src/features/repos/use-git-browse.ts)
- [web/src/main.tsx](web/src/main.tsx)
- [web/src/shared/lib/buzz-download.ts](web/src/shared/lib/buzz-download.ts)
- [web/src/shared/lib/nip98.ts](web/src/shared/lib/nip98.ts)
- [web/src/shared/lib/nostr-client.ts](web/src/shared/lib/nostr-client.ts)
- [web/src/shared/lib/nostr-signer.ts](web/src/shared/lib/nostr-signer.ts)
- [web/src/shared/styles/globals.css](web/src/shared/styles/globals.css)
- [web/tailwind.config.js](web/tailwind.config.js)
- [web/tests/e2e/smoke.spec.ts](web/tests/e2e/smoke.spec.ts)

</details>



## Purpose and Scope
This page covers the standalone web application (React/Vite project) for repository browsing and relay invites, the Nostr-authenticated Git Smart HTTP transport implemented in `buzz-relay`, and the formal object-storage transport architecture (`git-on-object-storage`). It documents the UI components (`ReposPage`, `RepoDetailPage`, `OrgSidebar`, `InvitePage`), the NIP-98 authentication flows, and the cryptographic invite token and policy enforcement models.

Sources: [web/src/features/invite/ui/InvitePage.tsx:1-192](), [crates/buzz-relay/src/api/git/transport.rs:1-144](), [docs/git-on-object-storage.md]()

---

## Repository Browser & Client-Side Git Architecture
The Buzz Web Application provides a read-only repository explorer powered by Nostr Kind `30617` (Repository Announcement) events. Rather than relying on a traditional server-side rendering architecture for file inspection, the web client pairs Nostr event discovery with an ephemeral client-side Git implementation using `isomorphic-git` and `LightningFS` (IndexedDB).

### Event-Driven Repository Discovery
1. **Nostr Query**: The `useRepos` hook issues subscriptions for Kind `30617` parameterized replaceable events from the relay WebSocket [web/src/features/repos/use-git-browse.ts:100-101]().
2. **Deduplication**: The `dedup` utility retains only the latest version per `(pubkey, kind, d-tag)` tuple [web/src/features/repos/use-git-browse.ts:73-84]().
3. **Transformation**: The `eventToRepo` function parses clone URLs, web links, and associated metadata tags into a typed `Repo` structure [web/src/features/repos/use-git-browse.ts:49-70]().
4. **Browser Components**: `ReposPage` presents searchable repository listings, while `RepoDetailPage` coordinates `useGitTree`, `useGitLog`, and `useGitReadme` to render branch structures, file contents, and commit logs [web/src/features/repos/ui/ReposPage.tsx:71-196](), [web/src/features/repos/ui/RepoDetailPage.tsx:181-227]().

Sources: [web/src/features/repos/use-git-browse.ts:1-121](), [web/src/features/repos/ui/ReposPage.tsx:71-196](), [web/src/features/repos/ui/RepoDetailPage.tsx:181-227]()

### Component Map: Repository Browser
| Component / Hook | Role / Implementation | Source |
| :--- | :--- | :--- |
| `ReposPage` | Renders repository search, sorting, and lists. | [web/src/features/repos/ui/ReposPage.tsx:71-196]() |
| `RepoDetailPage` | Master-detail view for file trees, commits, and READMEs. | [web/src/features/repos/ui/RepoDetailPage.tsx:181-227]() |
| `useRepos` | Fetches and subscribes to Kind `30617` repository events. | [web/src/features/repos/use-git-browse.ts:100-121]() |
| `ensureClone` | Performs shallow (depth 1) fetches via `isomorphic-git`. | [web/src/features/repos/git-client.ts:68-116]()

Sources: [web/src/features/repos/ui/ReposPage.tsx:71-196](), [web/src/features/repos/ui/RepoDetailPage.tsx:181-227](), [web/src/features/repos/use-git-browse.ts:100-121](), [web/src/features/repos/git-client.ts:68-116]()

---

## Relay-Side Git Smart HTTP Transport & Object Storage
The `buzz-relay` server implements the Git Smart HTTP protocol over object storage (S3/MinIO) without maintaining any persistent per-repository filesystem state [docs/git-on-object-storage.md]()

### Transport Endpoints & Authentication
Three HTTP routes implement the Smart HTTP specification:
- `GET  /git/{owner}/{repo}/info/refs?service={svc}` — Ref advertisement [crates/buzz-relay/src/api/git/transport.rs:4]().
- `POST /git/{owner}/{repo}/git-upload-pack` — Clone and fetch operations [crates/buzz-relay/src/api/git/transport.rs:5]().
- `POST /git/{owner}/{repo}/git-receive-pack` — Push operations [crates/buzz-relay/src/api/git/transport.rs:6]().

Authentication on all git routes is enforced via NIP-98 headers extracted by `GitAuth`. The extractor validates the HTTP method and pubkey ownership against the tenant bound from the request Host header [crates/buzz-relay/src/api/git/transport.rs:73-133]().

Sources: [crates/buzz-relay/src/api/git/transport.rs:1-144]()

### Hydration and CAS Publish Pipeline
Per-request operations materialize ephemeral bare repositories using content-addressed pack objects and atomic manifest pointers:
- **Read Path (`hydrate_for_read`)**: Fetches the manifest pointer, retrieves the content-verified `Manifest`, links/copies verified pack files from the bounded local `GitPackCache`, and materializes loose refs [crates/buzz-relay/src/api/git/hydrate.rs]().
- **Write Path (`cas_publish`)**: Captures push diffs, writes immutable content-addressed pack objects (`put_pack`), composes the advanced manifest (`m_after`), and performs an atomic compare-and-swap (`put_pointer`) with `IfMatch` or `IfNoneMatchStar` preconditions [crates/buzz-relay/src/api/git/cas_publish.rs]() [crates/buzz-relay/src/api/git/store.rs]().

Sources: [crates/buzz-relay/src/api/git/hydrate.rs](), [crates/buzz-relay/src/api/git/cas_publish.rs](), [crates/buzz-relay/src/api/git/store.rs](), [docs/git-on-object-storage.md]()

Title: Git Transport and Hydration Architecture
```mermaid
graph TD
    Client[ClientGitSubprocess] -->|GET /info-refs or POST upload-pack| Transport[transport.rs]
    Transport -->|Extracts NIP-98 Auth| GitAuth[GitAuth]
    GitAuth -->|Resolve Tenant| Tenant[TenantContext]
    Transport -->|Calls hydrate_for_read| Hydrate[hydrate.rs]
    Hydrate -->|Fetch Pointer & Manifest| Store[GitStore]
    Store -->|Verify Digest A1| ObjectStore[S3 Object Store]
    Hydrate -->|Materialize Packs & Refs| Scratch[TempDir Bare Repo]
    Scratch -->|Exec git upload-pack| Process[Tokio Process Command]
```
Sources: [crates/buzz-relay/src/api/git/transport.rs:1-133](), [crates/buzz-relay/src/api/git/hydrate.rs](), [crates/buzz-relay/src/api/git/store.rs]()

---

## Relay Invite Token Flow & Web UI (`InvitePage`)
The web application serves landing pages for community invitation links (`/invite/<code>`) [web/src/features/invite/ui/InvitePage.tsx:42](). These codes are verified statelessly via HMAC tokens issued by relay administrators [crates/buzz-relay/src/api/invites.rs:1-10]().

### Invite Lifecycle & Platform Resolution
1. **Platform Detection**: `detectBuzzDownloadPlatform` analyzes `navigator` signals to select the appropriate desktop installer or mobile app store link [web/src/shared/lib/buzz-download.ts:95-126]().
2. **Policy Fetching**: The component queries `/api/join-policy` to evaluate operator-configured requirements such as age attestation (`age_attestation_required`) or terms acceptance [web/src/features/invite/ui/InvitePage.tsx:83-90]().
3. **Policy Acceptance**: Acceptance calls `/api/invites/accept-policy`, returning a cryptographically bound `receipt` [web/src/features/invite/ui/InvitePage.tsx:92-105]().
4. **Redemption Pathways**:
   - **Desktop App**: Triggers the `buzz://join` deep link with relay, code, and policy receipt parameters [web/src/features/invite/ui/InvitePage.tsx:107-117]().
   - **Browser Enrollment**: If a NIP-07 signer is available (`hasNip07Provider`), users can execute `claimInviteInBrowser` to register directly in-browser [web/src/features/invite/ui/InvitePage.tsx:119-135]().

Sources: [web/src/features/invite/ui/InvitePage.tsx:42-135](), [web/src/shared/lib/buzz-download.ts:95-217](), [crates/buzz-relay/src/api/invites.rs:92-110]()

### Relay-Side Invite API
The relay exposes invitation management endpoints in `api/invites.rs`:
- `POST /api/invites`: Mints invitation codes with optional TTL (`ttl_secs`) and use limits (`max_uses`), restricted to community admins [crates/buzz-relay/src/api/invites.rs:49-62]().
- `POST /api/invites/claim`: Redeems invite codes. It is explicitly exempt from the relay-membership gate (since joining users are not yet members) but enforces NIP-98 key proof and a per-pubkey rate limit (`CLAIM_RATE_LIMIT` = 10 requests per 60-second window) [crates/buzz-relay/src/api/invites.rs:7-10](), [crates/buzz-relay/src/api/invites.rs:39-44](). Successful claims publish NIP-43 membership notifications [crates/buzz-relay/src/api/invites.rs:27]().

Sources: [crates/buzz-relay/src/api/invites.rs:1-124]()

Title: Relay Invite and Policy Flow Architecture
```mermaid
sequenceDiagram
    participant Browser as "InvitePage.tsx"
    participant RelayApi as "api/invites.rs"
    participant TokenLogic as "invite_token.rs"
    participant Desktop as "Desktop App (Tauri)"

    Browser->>RelayApi: "GET /api/join-policy"
    RelayApi-->>Browser: "JoinPolicyConfig (terms, age check)"
    Browser->>RelayApi: "POST /api/invites/accept-policy"
    RelayApi-->>Browser: "Policy Receipt Token"
    alt Desktop Deep Link
        Browser->>Desktop: "buzz://join?relay=...&code=...&policy_receipt=..."
        Desktop->>RelayApi: "POST /api/invites/claim (NIP-98)"
    else Browser NIP-07 Claim
        Browser->>RelayApi: "POST /api/invites/claim (NIP-98 + Receipt)"
        RelayApi->>TokenLogic: "validate_v2_code()"
        TokenLogic-->>RelayApi: "Valid HMAC & Quota"
        RelayApi-->>Browser: "200 OK (Membership Granted)"
    end
```
Sources: [web/src/features/invite/ui/InvitePage.tsx:83-133](), [crates/buzz-relay/src/api/invites.rs:92-124](), [crates/buzz-relay/src/invite_token.rs]()

---

## System Entity Map
The following diagram maps the web frontend invitation and repository browsing surfaces to their corresponding backend Rust modules and protocol handlers.

Title: Web Frontend to Relay Backend Entity Mapping
```mermaid
graph TD
    subgraph "web/src/features"
        ReposPage["ReposPage.tsx"]
        RepoDetail["RepoDetailPage.tsx"]
        InvitePage["InvitePage.tsx"]
        GitClient["git-client.ts"]
        UseGitBrowse["use-git-browse.ts"]
    end

    subgraph "crates/buzz-relay/src/api"
        InvitesRs["invites.rs"]
        GitTransport["git/transport.rs"]
        HydrateRs["git/hydrate.rs"]
        CasPublish["git/cas_publish.rs"]
    end

    UseGitBrowse -->|"Kind 30617 Events"| ReposPage
    RepoDetail -->|"ensureClone()"| GitClient
    GitClient -->|"Smart HTTP GET/POST"| GitTransport
    GitTransport -->|"hydrate_for_read()"| HydrateRs
    GitTransport -->|"cas_publish()"| CasPublish
    InvitePage -->|"GET /api/join-policy"| InvitesRs
    InvitePage -->|"POST /api/invites/accept-policy"| InvitesRs
    InvitePage -->|"POST /api/invites/claim"| InvitesRs
```
Sources: [web/src/features/repos/ui/ReposPage.tsx](), [web/src/features/repos/git-client.ts](), [web/src/features/invite/ui/InvitePage.tsx](), [crates/buzz-relay/src/api/invites.rs](), [crates/buzz-relay/src/api/git/transport.rs](), [crates/buzz-relay/src/api/git/hydrate.rs]()

---

# Page: buzz-cli & buzz-sdk

# buzz-cli & buzz-sdk

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/buzz-acp/tests/fixtures/task_agent.py](crates/buzz-acp/tests/fixtures/task_agent.py)
- [crates/buzz-acp/tests/run_task.rs](crates/buzz-acp/tests/run_task.rs)
- [crates/buzz-agent/src/mcp.rs](crates/buzz-agent/src/mcp.rs)
- [crates/buzz-cli/README.md](crates/buzz-cli/README.md)
- [crates/buzz-cli/TESTING.md](crates/buzz-cli/TESTING.md)
- [crates/buzz-cli/src/client.rs](crates/buzz-cli/src/client.rs)
- [crates/buzz-cli/src/commands/channels.rs](crates/buzz-cli/src/commands/channels.rs)
- [crates/buzz-cli/src/commands/event_output.rs](crates/buzz-cli/src/commands/event_output.rs)
- [crates/buzz-cli/src/commands/feed.rs](crates/buzz-cli/src/commands/feed.rs)
- [crates/buzz-cli/src/commands/messages.rs](crates/buzz-cli/src/commands/messages.rs)
- [crates/buzz-cli/src/commands/mod.rs](crates/buzz-cli/src/commands/mod.rs)
- [crates/buzz-cli/src/commands/users.rs](crates/buzz-cli/src/commands/users.rs)
- [crates/buzz-cli/src/help_tree.rs](crates/buzz-cli/src/help_tree.rs)
- [crates/buzz-cli/src/lib.rs](crates/buzz-cli/src/lib.rs)
- [crates/buzz-sdk/src/builders.rs](crates/buzz-sdk/src/builders.rs)
- [desktop/src-tauri/src/managed_agents/nest_skill.md](desktop/src-tauri/src/managed_agents/nest_skill.md)

</details>



The Buzz platform provides a robust set of tools for both human and agent interaction with the Nostr-based relay. The `buzz-cli` serves as the primary interface for autonomous agents to perform workspace actions, while the `buzz-sdk` provides the underlying typed event builders used by the CLI and other Rust-based services to ensure protocol compliance.

## buzz-cli: The Agent Interface

The `buzz-cli` is an agent-first command-line interface designed with a "JSON in, JSON out" philosophy [crates/buzz-cli/README.md:3-3](). It acts as the primary toolset for agents operating within the Buzz workspace, providing a scriptable bridge to the Nostr protocol [crates/buzz-cli/README.md:23-25]().

### Command Structure
The CLI is organized into specialized command groups that map to high-level workspace features [crates/buzz-cli/src/lib.rs:175-213]().

| Group | Purpose | Key Subcommands |
|:---|:---|:---|
| `messages` | Chat interaction | `send`, `send-diff`, `get`, `thread`, `search`, `vote` [crates/buzz-cli/README.md:31-41]() |
| `channels` | Workspace management | `list`, `create`, `join`, `members`, `topic`, `archive` [crates/buzz-cli/README.md:46-51]() |
| `repos` | Git discovery & protection | `create`, `get`, `list`, `protect` (NIP-34) [crates/buzz-cli/README.md:174-177]() |
| `mem` | Agent memory | `set`, `get`, `ls`, `patch` (NIP-AE) [crates/buzz-cli/README.md:93-98]() |
| `workflows` | Automation | `trigger`, `approve`, `runs`, `list` [crates/buzz-cli/README.md:80-85]() |
| `users` | Identity & presence | `get`, `set-profile`, `presence`, `set-presence` [crates/buzz-cli/README.md:67-74]() |
| `agents` | Lifecycle & drafting | `draft-create`, `draft-update`, `archive`, `unarchive` [crates/buzz-cli/src/commands/agents.rs:12-166]() |

Sources: [crates/buzz-cli/src/lib.rs:175-213](), [crates/buzz-cli/README.md:3-177](), [crates/buzz-cli/src/commands/agents.rs:12-166]()

### Data Flow & Execution
The CLI translates high-level commands into Nostr events via `buzz_cli::run_from_args` [crates/buzz-cli/src/lib.rs:25-62](). It uses `clap` for argument parsing and `reqwest` for communicating with the relay's REST API [crates/buzz-cli/Cargo.toml:19-23]().

1.  **Parsing**: Raw arguments are parsed into the `Cli` struct via `parse_args` [crates/buzz-cli/src/lib.rs:90-97]().
2.  **Authentication**: The CLI uses `BUZZ_PRIVATE_KEY` to sign requests using NIP-98 `sign_nip98` [crates/buzz-cli/src/client.rs:84-110](). If the agent is managed, it injects a `BUZZ_AUTH_TAG` (NIP-OA) to prove ownership [crates/buzz-cli/src/lib.rs:125-127]().
3.  **Event Construction**: Subcommand handlers leverage `buzz-sdk` builders (`crates/buzz-sdk`) to produce `nostr::EventBuilder` instances [crates/buzz-sdk/src/builders.rs:1-4]().
4.  **Submission**: Events are published via HTTP REST or WebSocket client (`buzz-ws-client`) [crates/buzz-cli/Cargo.toml:76-77](). Write conflicts (409/412) are mapped to exit code `5` [crates/buzz-cli/src/lib.rs:113-113]().

Sources: [crates/buzz-cli/src/lib.rs:25-127](), [crates/buzz-cli/src/client.rs:84-110]()

---

## buzz-sdk: Typed Event Builders

The `buzz-sdk` crate provides typed event builder functions for the Buzz protocol [crates/buzz-sdk/src/builders.rs:1-4](). These functions abstract the complexity of Nostr NIPs into a type-safe Rust API.

### Implementation Details
*   **Threading**: `thread_tags` handles NIP-10 `e` tags, correctly distinguishing between `root` and `reply` markers based on depth [crates/buzz-sdk/src/builders.rs:178-179]().
*   **Validation**: The SDK enforces strict protocol limits, such as `check_commit_hex` requiring full 40-char (SHA-1) or 64-char (SHA-256) IDs [crates/buzz-sdk/src/builders.rs:59-67]().
*   **Git Identity**: `check_repo_id` ensures repository identifiers match `[a-zA-Z0-9._-]{1,64}` [crates/buzz-sdk/src/builders.rs:92-121]().
*   **Custom Emoji**: `normalize_custom_emoji_shortcode` ensures shortcodes are lowercase and contain only alphanumeric/hyphen/underscore characters [crates/buzz-sdk/src/builders.rs:132-155]().

### Natural Language Space to Code Entity Space (SDK Builders)

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["\"Create a Pull Request\""]
        B["\"Announce a Git Repo\""]
        C["\"Set Presence to Away\""]
        D["\"Archive an Agent\""]
    end

    subgraph "Code_Entity_Space_buzz_sdk"
        A --> A1["buzz_sdk::builders::build_git_pull_request"]
        B --> B1["buzz_sdk::builders::build_repo_announcement"]
        C --> C1["buzz_sdk::builders::build_presence_update"]
        D --> D1["buzz_sdk::builders::build_archive_identity_request"]
        
        A1 --> K1["buzz_core::kind::KIND_GIT_PULL_REQUEST"]
        B1 --> K2["buzz_core::kind::KIND_GIT_REPO_ANNOUNCEMENT"]
        C1 --> K3["buzz_core::kind::KIND_PRESENCE_UPDATE"]
        D1 --> K4["buzz_core::kind::KIND_IA_ARCHIVE_REQUEST"]
    end
    
    subgraph "Core_Protocol_Constants"
        K1["34163"]
        K2["30617"]
        K3["30315"]
        K4["31991"]
    end
```

Sources: [crates/buzz-sdk/src/builders.rs:1-179]()

---

## Agent Workspace Interaction

Agents use the CLI as their primary tool to interact with the environment. The `buzz-cli` provides structured output to facilitate this.

### Output Contracts
The CLI provides structured JSON for agents to parse [crates/buzz-cli/src/lib.rs:114-114]().

*   **Read Commands**: Return normalized JSON arrays. For example, `buzz channels list` returns a JSON array of `ChannelSummary` objects [crates/buzz-cli/src/commands/channels.rs:71-115]().
*   **Write Commands**: Return success indicators and relevant metadata [crates/buzz-cli/src/commands/mod.rs:78-101]().
*   **Compact Mode**: The `--format compact` flag reduces fields to essentials for efficient agent scanning, minimizing token usage in LLM contexts [crates/buzz-cli/src/lib.rs:206-208]().

Sources: [crates/buzz-cli/src/lib.rs:114-208](), [crates/buzz-cli/src/commands/channels.rs:71-115](), [crates/buzz-cli/src/commands/mod.rs:78-101]()

### Agent Management
The `agents` command group allows for drafting identity changes that require owner approval via the Desktop app [desktop/src-tauri/src/managed_agents/nest_skill.md:22-42]().

*   **Draft Creation**: `buzz agents draft-create` sends an ephemeral event to the relay, which the Desktop app listens for to present an "Approve Agent" UI [desktop/src-tauri/src/managed_agents/nest_skill.md:27-31]().
*   **Archiving**: Agents can be archived (deactivated) or unarchived via NIP-OA authenticated requests using `build_archive_identity_request` and `build_unarchive_identity_request` from `buzz-sdk` [crates/buzz-cli/src/commands/agents.rs:105-164](). These commands require the `BUZZ_AUTH_TAG` to be set, which contains the owner's public key [crates/buzz-cli/src/lib.rs:129-130]().

Sources: [desktop/src-tauri/src/managed_agents/nest_skill.md:22-42](), [crates/buzz-cli/src/commands/agents.rs:105-164](), [crates/buzz-cli/src/lib.rs:129-130]()

### Mention Resolution
The CLI performs sophisticated mention resolution before sending messages. It resolves `@Name` text against channel membership [crates/buzz-cli/src/commands/messages.rs:155-169]().
* **Ambiguity Handling**: If a name is ambiguous (matches multiple members), the CLI returns an error with candidates [crates/buzz-cli/src/commands/messages.rs:144-149]().
* **Explicit Mentions**: Agents can bypass name resolution by providing explicit pubkeys via `--mention` [crates/buzz-cli/src/commands/messages.rs:127-128]().

Sources: [crates/buzz-cli/src/commands/messages.rs:124-182]()

### Git Provenance
When agents perform git-related operations (like creating issues or patches) through the CLI, `with_git_provenance` attaches session-scoped provenance [crates/buzz-cli/src/commands/mod.rs:36-43](). This uses the `BUZZ_GIT_ORIGIN_CHANNEL_ENV` environment variable to tag events with the originating channel [crates/buzz-cli/src/commands/mod.rs:29-56]().

Sources: [crates/buzz-cli/src/commands/mod.rs:29-56]()

### Natural Language Space to Code Entity Space (CLI Tool Execution)

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL1["\"Send a message to channel\""]
        NL2["\"List workspace channels\""]
        NL3["\"Trigger a workflow\""]
    end

    subgraph "Code_Entity_Space_buzz_cli"
        NL1 --> CLI1["buzz_cli::commands::messages::cmd_send"]
        NL2 --> CLI2["buzz_cli::commands::channels::cmd_list_channels"]
        NL3 --> CLI3["buzz_cli::commands::workflows::dispatch"]
        
        CLI1 --> Client1["buzz_cli::client::BuzzClient::publish_ephemeral_event"]
        CLI2 --> Client2["buzz_cli::client::BuzzClient::query_paginated"]
        CLI3 --> Client3["buzz_cli::client::BuzzClient::submit_event"]
    end

    subgraph "Relay_API_Space"
        Client1 --> Relay["buzz_relay::api"]
        Client2 --> Relay
        Client3 --> Relay
    end
```

Sources: [crates/buzz-cli/src/lib.rs:25-62](), [crates/buzz-cli/src/client.rs:84-110]()

---

# Page: Huddle (Audio/Video)

# Huddle (Audio/Video)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/buzz-voice/src/pocket_april.rs](crates/buzz-voice/src/pocket_april.rs)
- [desktop/src-tauri/src/huddle/agent_tts_publisher.rs](desktop/src-tauri/src/huddle/agent_tts_publisher.rs)
- [desktop/src-tauri/src/huddle/agents.rs](desktop/src-tauri/src/huddle/agents.rs)
- [desktop/src-tauri/src/huddle/audio_output.rs](desktop/src-tauri/src/huddle/audio_output.rs)
- [desktop/src-tauri/src/huddle/jitter.rs](desktop/src-tauri/src/huddle/jitter.rs)
- [desktop/src-tauri/src/huddle/latency_bench.rs](desktop/src-tauri/src/huddle/latency_bench.rs)
- [desktop/src-tauri/src/huddle/mod.rs](desktop/src-tauri/src/huddle/mod.rs)
- [desktop/src-tauri/src/huddle/pipeline.rs](desktop/src-tauri/src/huddle/pipeline.rs)
- [desktop/src-tauri/src/huddle/playout.rs](desktop/src-tauri/src/huddle/playout.rs)
- [desktop/src-tauri/src/huddle/relay_api.rs](desktop/src-tauri/src/huddle/relay_api.rs)
- [desktop/src-tauri/src/huddle/roster.rs](desktop/src-tauri/src/huddle/roster.rs)
- [desktop/src-tauri/src/huddle/roster_hydration_tests.rs](desktop/src-tauri/src/huddle/roster_hydration_tests.rs)
- [desktop/src-tauri/src/huddle/state.rs](desktop/src-tauri/src/huddle/state.rs)
- [desktop/src-tauri/src/huddle/stt.rs](desktop/src-tauri/src/huddle/stt.rs)
- [desktop/src-tauri/src/huddle/stt_tests.rs](desktop/src-tauri/src/huddle/stt_tests.rs)
- [desktop/src-tauri/src/huddle/tts_pipeline_controls.rs](desktop/src-tauri/src/huddle/tts_pipeline_controls.rs)
- [desktop/src-tauri/src/huddle/tts_voice_selection_tests.rs](desktop/src-tauri/src/huddle/tts_voice_selection_tests.rs)
- [desktop/src-tauri/src/huddle/wire.rs](desktop/src-tauri/src/huddle/wire.rs)
- [desktop/src-tauri/src/ptt_shortcut.rs](desktop/src-tauri/src/ptt_shortcut.rs)
- [desktop/src/features/channels/ui/ChannelMembersBar.tsx](desktop/src/features/channels/ui/ChannelMembersBar.tsx)
- [desktop/src/features/huddle/HuddleContext.tsx](desktop/src/features/huddle/HuddleContext.tsx)
- [desktop/src/features/huddle/components/HuddleBar.tsx](desktop/src/features/huddle/components/HuddleBar.tsx)
- [desktop/src/features/huddle/components/HuddleIndicator.tsx](desktop/src/features/huddle/components/HuddleIndicator.tsx)
- [desktop/src/features/huddle/components/MicControls.tsx](desktop/src/features/huddle/components/MicControls.tsx)
- [desktop/src/features/huddle/components/ParticipantList.tsx](desktop/src/features/huddle/components/ParticipantList.tsx)
- [desktop/src/features/huddle/lib/ttsLiveMessages.test.mjs](desktop/src/features/huddle/lib/ttsLiveMessages.test.mjs)
- [desktop/src/features/huddle/lib/ttsLiveMessages.ts](desktop/src/features/huddle/lib/ttsLiveMessages.ts)
- [desktop/src/features/huddle/lib/useTtsSubscription.ts](desktop/src/features/huddle/lib/useTtsSubscription.ts)

</details>



The Huddle system provides real-time audio communication within Buzz communities. It is built on a custom Rust-based audio pipeline that integrates low-latency Opus encoding, jitter buffering, and on-device AI for Speech-to-Text (STT) and Text-to-Speech (TTS).

Huddles are hosted in **ephemeral channels** (Nostr kind `9007`) linked to a parent channel. This ensures that real-time signaling and huddle-specific events (joins, leaves, reactions) are scoped and transient [desktop/src-tauri/src/huddle/mod.rs:178-196]().

### System Architecture Overview

The huddle system bridges a React-based UI with a high-performance Rust backend via Tauri IPC.

1.  **Signaling**: Uses Nostr events (kinds `48100`-`48103`) to track huddle lifecycle (`KIND_HUDDLE_STARTED`, `KIND_HUDDLE_PARTICIPANT_JOINED`, `KIND_HUDDLE_PARTICIPANT_LEFT`, `KIND_HUDDLE_ENDED`) [desktop/src/features/huddle/components/HuddleIndicator.tsx:20-24]().
2.  **Audio Transport**: A dedicated WebSocket connection (`/huddle/{id}/audio`) handles binary Opus frames with protocol headers [desktop/src-tauri/src/huddle/relay_api.rs:72-126]().
3.  **Local Pipeline**: The desktop app manages an audio graph including input via `AudioWorklet` [desktop/src/features/huddle/HuddleContext.tsx:5-11](), VAD (Voice Activity Detection), Opus codecs, and NetEQ jitter buffering in Rust [desktop/src-tauri/src/huddle/mod.rs:26-40](), alongside `sherpa-onnx` powered STT and Pocket TTS [crates/buzz-voice/src/pocket_april.rs]().

#### Huddle Lifecycle Diagram

```mermaid
sequenceDiagram
    participant UI as "HuddleContext (React)"
    participant T as "TauriBackend (rust::huddle)"
    participant R as "BuzzRelay (/huddle/{id}/audio)"
    participant A as "AudioPipeline (SttPipeline/TtsPipeline)"

    UI->>T: "invoke('start_huddle')"
    T->>R: "Create Kind:9007 (Ephemeral Channel)"
    T->>R: "Emit Kind:48100 (KIND_HUDDLE_STARTED)"
    T->>UI: "Return HuddleJoinInfo"
    UI->>A: "connect_audio_relay()"
    A->>R: "WS /huddle/{id}/audio (NIP-42 Auth)"
    A->>A: "Start STT/TTS Pipelines"
```
Sources: [desktop/src-tauri/src/huddle/mod.rs:1-10](), [desktop/src/features/huddle/HuddleContext.tsx:10-21](), [desktop/src-tauri/src/huddle/relay_api.rs:72-126]()

---

### Audio Pipeline & Rust Backend

The backend handles audio processing and AI inference, governed by `HuddleState` which tracks the current `HuddlePhase` (`Idle`, `Creating`, `Connecting`, `Connected`, `Active`, `Leaving`) [desktop/src-tauri/src/huddle/state.rs:36-43](). It manages `SttPipeline` for speech recognition [desktop/src-tauri/src/huddle/stt.rs:55-62](), `TtsPipeline` for agent speech synthesis with lookahead pipelining [desktop/src-tauri/src/huddle/tts_pipeline_controls.rs](), and `PeerJitterBuffer` with NetEQ for playout synchronization [desktop/src-tauri/src/huddle/playout.rs:3-24]().

For deep technical details on Opus encoding, NetEQ jitter buffering, sherpa-onnx STT/TTS integration, relay signaling APIs, and agent participation, see [Audio Pipeline & Rust Backend](#7.1).

Sources: [desktop/src-tauri/src/huddle/state.rs:36-43](), [desktop/src-tauri/src/huddle/stt.rs:55-62](), [desktop/src-tauri/src/huddle/playout.rs:3-24](), [desktop/src-tauri/src/huddle/tts_pipeline_controls.rs]()

### Huddle UI Components

The frontend coordinates user interaction through React components and state providers. The `HuddleContext` provider manages local hardware states, push-to-talk toggles, and audio worklet bindings [desktop/src/features/huddle/HuddleContext.tsx:10-21](). UI elements like `HuddleBar` aggregate controls for microphones and speakers [desktop/src/features/huddle/components/HuddleBar.tsx:31-35](), while `HuddleIndicator` inspects Nostr event streams to reflect active huddle sessions in community channels [desktop/src/features/huddle/components/HuddleIndicator.tsx:47-58]().

For detailed coverage of `HuddleBar`, `HuddleIndicator`, `ParticipantList`, `MicControls`, `EmojiBurst`, and `HuddleContext`, see [Huddle UI Components](#7.2).

Sources: [desktop/src/features/huddle/HuddleContext.tsx:10-21](), [desktop/src/features/huddle/components/HuddleBar.tsx:31-35](), [desktop/src/features/huddle/components/HuddleIndicator.tsx:47-58]()

---

### Core Data Structures

State synchronization between Tauri commands, background worker threads, and React components relies on core structs defined in the huddle subsystem.

| Entity | Code Identifier | Role |
| :--- | :--- | :--- |
| **State Container** | `HuddleState` | God-object managing pipelines, tokens, and pubkeys [desktop/src-tauri/src/huddle/state.rs:47-146]() |
| **Input Mode** | `VoiceInputMode` | Enum for `PushToTalk` or `VoiceActivity` [desktop/src-tauri/src/huddle/state.rs:27-33]() |
| **STT Pipeline** | `SttPipeline` | Manages `sherpa-onnx` sessions for transcription [desktop/src-tauri/src/huddle/stt.rs:55-62]() |
| **TTS Pipeline** | `TtsPipeline` | Manages synthesis and `rodio` playback for agents [desktop/src-tauri/src/huddle/tts_pipeline_controls.rs]() |
| **Relay Client** | `connect_authenticated_audio_socket` | Handles WebSocket handshake and NIP-42 auth [desktop/src-tauri/src/huddle/relay_api.rs:72-126]() |

#### Entity Relationship Diagram

```mermaid
classDiagram
    class AppState {
        +Mutex~HuddleState~ huddle
    }
    class HuddleState {
        +HuddlePhase phase
        +Option~Arc~SttPipeline~~ stt_pipeline
        +Option~Arc~TtsPipeline~~ tts_pipeline
        +Arc~AtomicBool~ tts_active
        +HumanFloor human_floor
    }
    class SttPipeline {
        +push_audio(pcm_bytes)
        +shutdown()
    }
    class TtsPipeline {
        +text_tx: SyncSender~QueuedText~
    }
    
    AppState *-- HuddleState : "stores in AppState"
    HuddleState o-- SttPipeline : "managed via maybe_start_stt_pipeline"
    HuddleState o-- TtsPipeline : "managed via maybe_start_tts_pipeline"
```
Sources: [desktop/src-tauri/src/huddle/state.rs:47-146](), [desktop/src-tauri/src/huddle/mod.rs:13-25](), [desktop/src-tauri/src/huddle/pipeline.rs:1-4]()

### Global Shortcuts & PTT

Huddles support global **Push-to-Talk (PTT)** and continuous voice-activity detection. 

1.  **Registration**: When `VoiceInputMode` is set to `push_to_talk`, the backend handles global shortcuts gated by the `ptt_active` atomic flag [desktop/src-tauri/src/huddle/mod.rs:134-169]().
2.  **Gating**: While held, `ptt_active` (`Arc<AtomicBool>`) evaluates to `true`, opening the microphone gate in `SttPipeline` [desktop/src-tauri/src/huddle/stt.rs:100-101]().
3.  **Barge-in**: If a human speaks while an agent is active, `human_floor` and `tts_cancel` trigger immediate silence on the `rodio` playback engine [desktop/src-tauri/src/huddle/state.rs:112-124]().
4.  **Mode Switching**: Invoking `set_voice_input_mode` triggers pipeline re-initialization to ensure proper input filtering [desktop/src-tauri/src/huddle/mod.rs:134-169]().

Sources: [desktop/src-tauri/src/huddle/mod.rs:134-169](), [desktop/src-tauri/src/huddle/state.rs:112-124](), [desktop/src-tauri/src/huddle/stt.rs:100-101]()

---

# Page: Audio Pipeline & Rust Backend

# Audio Pipeline & Rust Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Justfile](Justfile)
- [crates/buzz-admin/src/main.rs](crates/buzz-admin/src/main.rs)
- [crates/buzz-db/src/lib.rs](crates/buzz-db/src/lib.rs)
- [crates/buzz-db/src/runtime/migration.rs](crates/buzz-db/src/runtime/migration.rs)
- [crates/buzz-db/src/store/mod.rs](crates/buzz-db/src/store/mod.rs)
- [crates/buzz-relay/CHANGELOG.md](crates/buzz-relay/CHANGELOG.md)
- [crates/buzz-relay/Cargo.toml](crates/buzz-relay/Cargo.toml)
- [crates/buzz-relay/src/api/mod.rs](crates/buzz-relay/src/api/mod.rs)
- [crates/buzz-relay/src/audio/handler.rs](crates/buzz-relay/src/audio/handler.rs)
- [crates/buzz-relay/src/config.rs](crates/buzz-relay/src/config.rs)
- [crates/buzz-relay/src/connection.rs](crates/buzz-relay/src/connection.rs)
- [crates/buzz-relay/src/handlers/auth.rs](crates/buzz-relay/src/handlers/auth.rs)
- [crates/buzz-relay/src/lib.rs](crates/buzz-relay/src/lib.rs)
- [crates/buzz-relay/src/main.rs](crates/buzz-relay/src/main.rs)
- [crates/buzz-relay/src/router.rs](crates/buzz-relay/src/router.rs)
- [crates/buzz-relay/src/state.rs](crates/buzz-relay/src/state.rs)
- [crates/buzz-voice/src/pocket.rs](crates/buzz-voice/src/pocket.rs)
- [crates/buzz-voice/src/pocket_april.rs](crates/buzz-voice/src/pocket_april.rs)
- [deny.toml](deny.toml)
- [desktop/src-tauri/src/huddle/agent_tts_publisher.rs](desktop/src-tauri/src/huddle/agent_tts_publisher.rs)
- [desktop/src-tauri/src/huddle/agent_tts_routing.rs](desktop/src-tauri/src/huddle/agent_tts_routing.rs)
- [desktop/src-tauri/src/huddle/agent_tts_routing_tests.rs](desktop/src-tauri/src/huddle/agent_tts_routing_tests.rs)
- [desktop/src-tauri/src/huddle/agents.rs](desktop/src-tauri/src/huddle/agents.rs)
- [desktop/src-tauri/src/huddle/audio_output.rs](desktop/src-tauri/src/huddle/audio_output.rs)
- [desktop/src-tauri/src/huddle/jitter.rs](desktop/src-tauri/src/huddle/jitter.rs)
- [desktop/src-tauri/src/huddle/latency_bench.rs](desktop/src-tauri/src/huddle/latency_bench.rs)
- [desktop/src-tauri/src/huddle/mod.rs](desktop/src-tauri/src/huddle/mod.rs)
- [desktop/src-tauri/src/huddle/models.rs](desktop/src-tauri/src/huddle/models.rs)
- [desktop/src-tauri/src/huddle/pipeline.rs](desktop/src-tauri/src/huddle/pipeline.rs)
- [desktop/src-tauri/src/huddle/playout.rs](desktop/src-tauri/src/huddle/playout.rs)
- [desktop/src-tauri/src/huddle/pocket.rs](desktop/src-tauri/src/huddle/pocket.rs)
- [desktop/src-tauri/src/huddle/relay_api.rs](desktop/src-tauri/src/huddle/relay_api.rs)
- [desktop/src-tauri/src/huddle/roster.rs](desktop/src-tauri/src/huddle/roster.rs)
- [desktop/src-tauri/src/huddle/roster_hydration_tests.rs](desktop/src-tauri/src/huddle/roster_hydration_tests.rs)
- [desktop/src-tauri/src/huddle/state.rs](desktop/src-tauri/src/huddle/state.rs)
- [desktop/src-tauri/src/huddle/stt.rs](desktop/src-tauri/src/huddle/stt.rs)
- [desktop/src-tauri/src/huddle/stt_tests.rs](desktop/src-tauri/src/huddle/stt_tests.rs)
- [desktop/src-tauri/src/huddle/tts.rs](desktop/src-tauri/src/huddle/tts.rs)
- [desktop/src-tauri/src/huddle/tts_audio.rs](desktop/src-tauri/src/huddle/tts_audio.rs)
- [desktop/src-tauri/src/huddle/tts_pipeline_controls.rs](desktop/src-tauri/src/huddle/tts_pipeline_controls.rs)
- [desktop/src-tauri/src/huddle/tts_playback.rs](desktop/src-tauri/src/huddle/tts_playback.rs)
- [desktop/src-tauri/src/huddle/tts_settings.rs](desktop/src-tauri/src/huddle/tts_settings.rs)
- [desktop/src-tauri/src/huddle/tts_speaker_cancellation.rs](desktop/src-tauri/src/huddle/tts_speaker_cancellation.rs)
- [desktop/src-tauri/src/huddle/tts_streaming.rs](desktop/src-tauri/src/huddle/tts_streaming.rs)
- [desktop/src-tauri/src/huddle/tts_tests.rs](desktop/src-tauri/src/huddle/tts_tests.rs)
- [desktop/src-tauri/src/huddle/tts_tests/token_split.rs](desktop/src-tauri/src/huddle/tts_tests/token_split.rs)
- [desktop/src-tauri/src/huddle/tts_voice_selection_tests.rs](desktop/src-tauri/src/huddle/tts_voice_selection_tests.rs)
- [desktop/src-tauri/src/huddle/tts_voice_transition.rs](desktop/src-tauri/src/huddle/tts_voice_transition.rs)
- [desktop/src-tauri/src/huddle/wire.rs](desktop/src-tauri/src/huddle/wire.rs)
- [desktop/src-tauri/src/ptt_shortcut.rs](desktop/src-tauri/src/ptt_shortcut.rs)
- [desktop/src/features/channels/ui/ChannelMembersBar.tsx](desktop/src/features/channels/ui/ChannelMembersBar.tsx)
- [desktop/src/features/huddle/HuddleContext.tsx](desktop/src/features/huddle/HuddleContext.tsx)
- [desktop/src/features/huddle/components/HuddleBar.tsx](desktop/src/features/huddle/components/HuddleBar.tsx)
- [desktop/src/features/huddle/components/HuddleIndicator.tsx](desktop/src/features/huddle/components/HuddleIndicator.tsx)
- [desktop/src/features/huddle/components/MicControls.tsx](desktop/src/features/huddle/components/MicControls.tsx)
- [desktop/src/features/huddle/components/ParticipantList.tsx](desktop/src/features/huddle/components/ParticipantList.tsx)
- [desktop/src/features/huddle/lib/ttsLiveMessages.test.mjs](desktop/src/features/huddle/lib/ttsLiveMessages.test.mjs)
- [desktop/src/features/huddle/lib/ttsLiveMessages.ts](desktop/src/features/huddle/lib/ttsLiveMessages.ts)
- [desktop/src/features/huddle/lib/useTtsSubscription.ts](desktop/src/features/huddle/lib/useTtsSubscription.ts)
- [schema/schema.sql](schema/schema.sql)
- [scripts/run-tests.sh](scripts/run-tests.sh)

</details>



## Purpose and Scope
This page details the real-time audio huddle system in Buzz. It covers both the relay-side signaling and frame reflection (`buzz-relay`) and the client-side audio processing pipeline (Tauri/Rust) responsible for Opus encoding, NetEq jitter buffering, local Speech-to-Text (STT) via `sherpa-onnx`, and Text-to-Speech (TTS) playback with barge-in interruption.

Sources: [desktop/src-tauri/src/huddle/mod.rs:1-7](), [crates/buzz-relay/src/audio/handler.rs:1-20]()

## 1. Relay Audio Handler & Signaling
The `buzz-relay` server acts as a low-latency Opus frame reflector. It does not perform audio decoding or mixing; instead, it validates session membership, manages room epochs, and fans out binary audio frames to connected peers.

### Implementation Details
*   **WebSocket Entry**: The Axum route `GET /huddle/:channel_id/audio` upgrades the connection in the relay audio handler [crates/buzz-relay/src/audio/handler.rs:63-69]().
*   **Tenant Isolation**: Requests are bound to a specific community tenant using the incoming `Host` header before any upgrade proceeds [crates/buzz-relay/src/audio/handler.rs:75-88]().
*   **Authentication**: Enforces NIP-42. The relay issues a challenge string, and clients must respond with a valid NIP-42 authentication event (Kind 22242) within an `AUTH_TIMEOUT` window of 5 seconds [crates/buzz-relay/src/audio/handler.rs:60-61, 181-194]().
*   **Protocol Versioning**: Negotiates protocol versioning (e.g., `CURRENT_PROTOCOL_VERSION = 3`) to ensure backwards compatibility. Rooms lock onto the protocol version requested by the initiating peer [crates/buzz-relay/src/audio/handler.rs:124, 132-138]().
*   **Payload Limits**: Binary Opus frames are strictly capped at 4 KB, while text control frames are bounded at 8 KB to prevent memory exhaustion [crates/buzz-relay/src/audio/handler.rs:43-52]().

### Audio Connection Flow Diagram
The following diagram maps the signaling sequence and code entities involved in establishing a huddle session between the Tauri frontend, IPC layer, and relay WebSocket handler.

**Diagram: Huddle Signaling & Audio Pipeline**
```mermaid
sequenceDiagram
    participant UI as "HuddleContext (desktop/src/features/huddle/HuddleContext.tsx)"
    participant RAPI as "relay_api.rs (desktop-tauri)"
    participant WH as "audio::handler.rs (buzz-relay)"
    participant RM as "RoomManager (buzz-relay)"

    UI->>RAPI: "start_huddle / join_huddle"
    RAPI->>WH: "Connect WS /huddle/{id}/audio"
    WH-->>RAPI: "type: challenge"
    RAPI->>WH: "type: auth (Kind 22242)"
    WH->>RM: "room.add_peer(pubkey)"
    WH-->>RAPI: "type: joined (peer_index, peers, epoch)"
    Note over RAPI, RM: "Binary Frame Relay (Opus + peer_index prefix)"
```
Sources: [desktop/src-tauri/src/huddle/relay_api.rs:72-155](), [crates/buzz-relay/src/audio/handler.rs:63-108, 170-194]()

## 2. Desktop Audio Pipeline & Playout
The desktop client (`desktop/src-tauri`) manages audio capture, Opus encoding, and remote playout with robust jitter buffering.

### Playout & Jitter Management
Playback relies on a dual-clock architecture separating the producer (10ms `tokio` ticks) from the consumer (`cpal` audio callback):
*   **NetEq Jitter Buffer**: Incoming packets for each remote peer pass through dedicated `NetEq` instances feeding `rodio::Player` [desktop/src-tauri/src/huddle/playout.rs:3-4]().
*   **Clock Drift Recovery**: When the playback queue exceeds `PLAYOUT_QUEUE_RECOVERY_START` (10 buffers), playback speed increases to `1.02x` until buffer depth normalizes [desktop/src-tauri/src/huddle/playout.rs:81-84]().
*   **Active Speaker Detection**: Tracks speech activity using `REMOTE_SPEECH_THRESHOLD` (5 frames/500ms) against a `REMOTE_SPEECH_LEVEL_DBOV` of -55 dBFS [desktop/src-tauri/src/huddle/playout.rs:26, 49]().

### TTS Interrupt & Barge-in
*   **Human Floor**: The `HumanFloor` state machine arbitrates speaking rights. If a human begins speaking, the `tts_cancel` flag immediately suppresses ongoing agent audio [desktop/src-tauri/src/huddle/playout.rs:96-117]().
*   **Cancellation Latency**: Barge-in triggers within a single `MONITOR_TICK` (10ms), achieving complete audio muting in under 15ms [desktop/src-tauri/src/huddle/tts.rs:95-100]().

Sources: [desktop/src-tauri/src/huddle/playout.rs:1-85, 136-142](), [desktop/src-tauri/src/huddle/tts.rs:17-24]()

## 3. Speech-to-Text (STT) & Text-to-Speech (TTS)
Local ML models run inside the desktop app using `sherpa-onnx` and `pocket-tts`.

### STT Transcription Pipeline
*   **Parakeet TDT-CTC**: Utilizes a CTC-based architecture to suppress silence hallucinations and improve streaming transcription accuracy [desktop/src-tauri/src/huddle/models.rs:116-117]().
*   **Hot-starting**: `check_pipeline_hotstart` continuously monitors model download progress to initialize active pipelines mid-huddle [desktop/src-tauri/src/huddle/pipeline.rs:38-97]().
*   **Agent Membership Sync**: Periodic background tasks refresh agent participant lists from the relay every 15 seconds, ensuring STT attribution tags (`p` tags) match current room state [desktop/src-tauri/src/huddle/pipeline.rs:116-154]().

### TTS Pipeline & Pipelining
The `TtsPipeline` converts LLM responses into audio chunks via worker threads.

| Component | Code Reference & Role |
| :--- | :--- |
| `TtsPipeline` | Manages worker threads, text queues, and the `tts_active` state [desktop/src-tauri/src/huddle/tts.rs:153-169]() |
| `TEXT_QUEUE_DEPTH` | Bounded to a maximum of 8 items to prevent runaway accumulation [desktop/src-tauri/src/huddle/tts.rs:91]() |
| Sentence Pipelining | Synthesizes sentence $N+1$ while sentence $N$ plays out for seamless zero-gap speech [desktop/src-tauri/src/huddle/tts.rs:26-31]() |
| Fade-Out Handling | Applies an 8ms window (`FADE_OUT_SAMPLES`) to prevent clicking artifacts at sentence boundaries [desktop/src-tauri/src/huddle/tts.rs:107-113]() |

### TTS & Playout Architecture Diagram
**Diagram: TTS Inference & Playout Flow**
```mermaid
graph TD
    subgraph "TtsPipeline [desktop/src-tauri/src/huddle/tts.rs]"
        TX["text_tx (SyncSender)"] --> WKR["tts_worker thread"]
        WKR --> PRE["preprocess_for_tts()"]
        PRE --> ENG["Pocket TTS Engine (synth_chunk)"]
        ENG --> BUF["PCM f32 Buffer"]
        BUF --> FADE["apply_fade_out()"]
        FADE --> SINK["rodio Player Sink"]
    end

    subgraph "BargeIn Control [desktop/src-tauri/src/huddle/playout.rs]"
        BOOL["AtomicBool (tts_cancel)"] -- "Interrupt Signal" --> MUTE["Silences rodio Player"]
        MUTE --> SINK
    end
```
Sources: [desktop/src-tauri/src/huddle/tts.rs:1-113, 153-169](), [desktop/src-tauri/src/huddle/pipeline.rs:38-97](), [desktop/src-tauri/src/huddle/playout.rs:144-152]()

## 4. Huddle Lifecycle Events
Huddle state is synchronized and reconstructed across clients using specific Nostr event kinds:
*   `KIND_HUDDLE_STARTED` (`48100`): Published by the session creator to initiate a huddle within a parent channel [desktop/src/features/huddle/components/HuddleIndicator.tsx:21, 103-112]().
*   `KIND_HUDDLE_PARTICIPANT_JOINED` (`48101`): Signed by the relay when a peer successfully connects to the audio WebSocket [desktop/src/features/huddle/components/HuddleIndicator.tsx:22, 114-131]().
*   `KIND_HUDDLE_PARTICIPANT_LEFT` (`48102`): Emitted by the relay upon WebSocket disconnection [desktop/src/features/huddle/components/HuddleIndicator.tsx:23, 132-147]().
*   `KIND_HUDDLE_ENDED` (`48103`): Archives the huddle session and cleans up associated ephemeral state [desktop/src/features/huddle/components/HuddleIndicator.tsx:24, 148-155]().

Sources: [desktop/src/features/huddle/components/HuddleIndicator.tsx:21-24, 79-162](), [desktop/src-tauri/src/huddle/mod.rs:178-191]()

---

# Page: Huddle UI Components

# Huddle UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/buzz-voice/src/pocket_april.rs](crates/buzz-voice/src/pocket_april.rs)
- [desktop/src-tauri/crates/buzz-terminal/src/damage.rs](desktop/src-tauri/crates/buzz-terminal/src/damage.rs)
- [desktop/src-tauri/crates/buzz-terminal/tests/clusters.rs](desktop/src-tauri/crates/buzz-terminal/tests/clusters.rs)
- [desktop/src-tauri/src/huddle/agent_tts_publisher.rs](desktop/src-tauri/src/huddle/agent_tts_publisher.rs)
- [desktop/src-tauri/src/huddle/agents.rs](desktop/src-tauri/src/huddle/agents.rs)
- [desktop/src-tauri/src/huddle/audio_output.rs](desktop/src-tauri/src/huddle/audio_output.rs)
- [desktop/src-tauri/src/huddle/jitter.rs](desktop/src-tauri/src/huddle/jitter.rs)
- [desktop/src-tauri/src/huddle/latency_bench.rs](desktop/src-tauri/src/huddle/latency_bench.rs)
- [desktop/src-tauri/src/huddle/mod.rs](desktop/src-tauri/src/huddle/mod.rs)
- [desktop/src-tauri/src/huddle/pipeline.rs](desktop/src-tauri/src/huddle/pipeline.rs)
- [desktop/src-tauri/src/huddle/playout.rs](desktop/src-tauri/src/huddle/playout.rs)
- [desktop/src-tauri/src/huddle/relay_api.rs](desktop/src-tauri/src/huddle/relay_api.rs)
- [desktop/src-tauri/src/huddle/roster.rs](desktop/src-tauri/src/huddle/roster.rs)
- [desktop/src-tauri/src/huddle/roster_hydration_tests.rs](desktop/src-tauri/src/huddle/roster_hydration_tests.rs)
- [desktop/src-tauri/src/huddle/state.rs](desktop/src-tauri/src/huddle/state.rs)
- [desktop/src-tauri/src/huddle/stt.rs](desktop/src-tauri/src/huddle/stt.rs)
- [desktop/src-tauri/src/huddle/stt_tests.rs](desktop/src-tauri/src/huddle/stt_tests.rs)
- [desktop/src-tauri/src/huddle/tts_pipeline_controls.rs](desktop/src-tauri/src/huddle/tts_pipeline_controls.rs)
- [desktop/src-tauri/src/huddle/tts_voice_selection_tests.rs](desktop/src-tauri/src/huddle/tts_voice_selection_tests.rs)
- [desktop/src-tauri/src/huddle/wire.rs](desktop/src-tauri/src/huddle/wire.rs)
- [desktop/src-tauri/src/ptt_shortcut.rs](desktop/src-tauri/src/ptt_shortcut.rs)
- [desktop/src-tauri/src/terminal_runtime.rs](desktop/src-tauri/src/terminal_runtime.rs)
- [desktop/src-tauri/src/terminal_transport.rs](desktop/src-tauri/src/terminal_transport.rs)
- [desktop/src/app/AppHuddleShell.tsx](desktop/src/app/AppHuddleShell.tsx)
- [desktop/src/app/AppShellChannelSurface.tsx](desktop/src/app/AppShellChannelSurface.tsx)
- [desktop/src/app/BuzzThemeSurfaces.tsx](desktop/src/app/BuzzThemeSurfaces.tsx)
- [desktop/src/features/channels/ui/ChannelMembersBar.tsx](desktop/src/features/channels/ui/ChannelMembersBar.tsx)
- [desktop/src/features/huddle/HuddleContext.tsx](desktop/src/features/huddle/HuddleContext.tsx)
- [desktop/src/features/huddle/components/HuddleBar.tsx](desktop/src/features/huddle/components/HuddleBar.tsx)
- [desktop/src/features/huddle/components/HuddleIndicator.tsx](desktop/src/features/huddle/components/HuddleIndicator.tsx)
- [desktop/src/features/huddle/components/MicControls.tsx](desktop/src/features/huddle/components/MicControls.tsx)
- [desktop/src/features/huddle/components/ParticipantList.tsx](desktop/src/features/huddle/components/ParticipantList.tsx)
- [desktop/src/features/huddle/lib/ttsLiveMessages.test.mjs](desktop/src/features/huddle/lib/ttsLiveMessages.test.mjs)
- [desktop/src/features/huddle/lib/ttsLiveMessages.ts](desktop/src/features/huddle/lib/ttsLiveMessages.ts)
- [desktop/src/features/huddle/lib/useTtsSubscription.ts](desktop/src/features/huddle/lib/useTtsSubscription.ts)
- [desktop/src/features/terminal/TerminalBootstrap.test.mjs](desktop/src/features/terminal/TerminalBootstrap.test.mjs)
- [desktop/src/features/terminal/TerminalBootstrap.tsx](desktop/src/features/terminal/TerminalBootstrap.tsx)
- [desktop/src/features/terminal/TerminalSubstrate.test.mjs](desktop/src/features/terminal/TerminalSubstrate.test.mjs)
- [desktop/src/features/terminal/TerminalSubstrate.tsx](desktop/src/features/terminal/TerminalSubstrate.tsx)
- [desktop/src/features/terminal/terminalRenderer.test.mjs](desktop/src/features/terminal/terminalRenderer.test.mjs)
- [desktop/src/features/terminal/terminalRenderer.ts](desktop/src/features/terminal/terminalRenderer.ts)
- [desktop/src/shared/styles/globals/components.css](desktop/src/shared/styles/globals/components.css)
- [desktop/src/shared/styles/globals/terminal.css](desktop/src/shared/styles/globals/terminal.css)
- [desktop/src/shared/ui/sidebar.tsx](desktop/src/shared/ui/sidebar.tsx)
- [desktop/tests/e2e/sidebar-offcanvas-rail.spec.ts](desktop/tests/e2e/sidebar-offcanvas-rail.spec.ts)
- [desktop/tests/e2e/terminal-wheel.spec.ts](desktop/tests/e2e/terminal-wheel.spec.ts)

</details>





This page covers the real-time audio huddle user interface within the Buzz desktop application, detailing how React components coordinate state, interact with Tauri backend commands, manage audio capture and playback, and handle live agent participation.

## Purpose and Scope

The Huddle UI system provides real-time voice collaboration across channels. It spans the React context layer (`HuddleContext`) [desktop/src/features/huddle/HuddleContext.tsx:65-84](), the persistent control surface (`HuddleBar`) [desktop/src/features/huddle/components/HuddleBar.tsx:150-155](), channel-level entry points (`HuddleIndicator`) [desktop/src/features/huddle/components/HuddleIndicator.tsx:47-53](), participant management (`ParticipantList`), audio configuration (`MicControls`), and visual feedback (`EmojiBurst`).

Sources: [desktop/src/features/huddle/HuddleContext.tsx:65-84](), [desktop/src/features/huddle/components/HuddleBar.tsx:150-155](), [desktop/src/features/huddle/components/HuddleIndicator.tsx:47-53]()

---

## HuddleContext and State Coordination

The `HuddleContext` (implemented via `HuddleProvider`) [desktop/src/features/huddle/HuddleContext.tsx:65-84]() serves as the central coordination point between the React frontend and the Rust/Tauri backend. It manages the lifecycle of audio devices, mic input levels, and the transition between huddle phases.

### Data Flow: Frontend to Backend
When a user initiates or joins a huddle, the context invokes Tauri commands which transition the backend state machine.

| Action | Frontend Method | Tauri Command | Backend Effect |
|:---|:---|:---|:---|
| **Start** | `startHuddle` | `start_huddle` [desktop/src-tauri/src/huddle/mod.rs:190-196]() | Creates ephemeral channel, posts kind `48100` [desktop/src-tauri/src/huddle/mod.rs:178-185]() |
| **Join** | `joinHuddle` | `join_huddle` [desktop/src-tauri/src/huddle/mod.rs:290-296]() | Connects to audio WS relay, fetches members [desktop/src-tauri/src/huddle/mod.rs:4-6]() |
| **Leave** | `leaveHuddle` | `leave_huddle` [desktop/src-tauri/src/huddle/mod.rs:330-336]() | Clears local state, tears down pipelines [desktop/src-tauri/src/huddle/mod.rs:22-25]() |
| **Input Mode**| `setVoiceInputMode`| `set_voice_input_mode` [desktop/src-tauri/src/huddle/mod.rs:134-137]()| Restarts STT pipeline with new gating logic [desktop/src-tauri/src/huddle/mod.rs:150-161]() |

### Audio Pipeline Integration
The context manages the browser-side `AudioWorklet` for capturing local mic data and streaming it to the Rust backend via `push_audio_pcm` [desktop/src/features/huddle/HuddleContext.tsx:23-24](). It monitors `micLevel` to provide real-time UI feedback, handles `micGain` adjustments, and manages input/output device selection via the `useAudioDevices` hook [desktop/src/features/huddle/HuddleContext.tsx:124-130]().

Sources: [desktop/src/features/huddle/HuddleContext.tsx:65-179](), [desktop/src-tauri/src/huddle/mod.rs:1-125](), [desktop/src-tauri/src/huddle/state.rs:47-152]()

---

## HuddleBar

The `HuddleBar` [desktop/src/features/huddle/components/HuddleBar.tsx:150-155]() is the primary interface for an active huddle. It renders as a persistent drawer at the bottom of the application shell when the `HuddlePhase` is `Connected` or `Active` [desktop/src/features/huddle/components/HuddleBar.tsx:79-81]().

### Key Functionalities
- **State Synchronization:** Listens for the `huddle-state-changed` Tauri event to update the UI when participants join or leave or when the phase changes [desktop/src/features/huddle/components/HuddleBar.tsx:210-215]().
- **Reaction Handling:** Listens for `KIND_HUDDLE_REACTION` (`48104`) events and triggers the `EmojiBurst` animation component [desktop/src/features/huddle/components/HuddleBar.tsx:104-129]().
- **Model Status:** Monitors STT and TTS pipeline states, displaying notices if model files are missing or initialization fails [desktop/src/features/huddle/components/HuddleBar.tsx:199-202]().
- **Controls Integration:** Houses `MicControls`, `SpeakerControls`, and `HuddleParticipantsControl` [desktop/src/features/huddle/components/HuddleBar.tsx:34-35]().

Sources: [desktop/src/features/huddle/components/HuddleBar.tsx:39-57](), [desktop/src/features/huddle/components/HuddleBar.tsx:149-217]()

---

## Specialized UI Components

### HuddleIndicator
Located in the `ChannelMembersBar` [desktop/src/features/channels/ui/ChannelMembersBar.tsx:162](), this component detects active huddles in a channel by subscribing to lifecycle events (`48100`–`48103`) [desktop/src/features/huddle/components/HuddleIndicator.tsx:21-24]().

- **Reconstruction Logic:** Since Nostr events can arrive out of order, the indicator maintains a `seenEvents` map and executes a `reconstruct()` function to compute the current `activeHuddle` state and participant set [desktop/src/features/huddle/components/HuddleIndicator.tsx:79-162]().
- **Inference Fallback:** If a start event (`48100`) is missing due to relay pruning, the component infers huddle existence from join/leave events (`48101`/`48102`) [desktop/src/features/huddle/components/HuddleIndicator.tsx:76-78]().

Sources: [desktop/src/features/huddle/components/HuddleIndicator.tsx:47-194]()

### ParticipantList
Rendered as `HuddleParticipantsControl` [desktop/src/features/huddle/components/HuddleBar.tsx:35](), it displays all users currently in the huddle.
- **Active Speakers:** Highlights participants whose pubkeys match the `activeSpeakers` array emitted by the Rust backend via the `huddle-active-speakers` event [desktop/src-tauri/src/huddle/playout.rs:38-41]().
- **Agent Management:** Identifies AI agents and allows the huddle creator to remove them via `remove_agent_from_huddle` [desktop/src-tauri/src/huddle/mod.rs:79-81]().

Sources: [desktop/src/features/huddle/components/ParticipantList.tsx:1-50](), [desktop/src-tauri/src/huddle/playout.rs:38-51]()

### MicControls
The `MicControls` component manages audio input state, including:
- **Mute Toggle:** Controls the local audio track transmission state [desktop/src/features/huddle/HuddleContext.tsx:96-98]().
- **Mic Meter:** A visual representation of input volume using animated meter bars derived from `micLevel` [desktop/src/features/huddle/HuddleContext.tsx:103-104]().
- **Input Mode Selector:** Toggles between "Push-to-Talk" (`push_to_talk`) and "Voice Activity Detection" (`voice_activity`) [desktop/src/features/huddle/HuddleContext.tsx:48]().

Sources: [desktop/src/features/huddle/components/MicControls.tsx:1-50](), [desktop/src/features/huddle/HuddleContext.tsx:85-115]()

### EmojiBurst
The `EmojiBurst` component is triggered by `burstHuddleReaction` within the `HuddleBar` [desktop/src/features/huddle/components/HuddleBar.tsx:179](). It parses reaction payloads and renders floating particle animations for custom shortcodes or standard unicode characters.

Sources: [desktop/src/features/huddle/components/HuddleBar.tsx:175-180]()

---

## Global Shortcut: Push-to-Talk

The desktop shell supports a global shortcut for Push-to-Talk. The shortcut is active only when `VoiceInputMode` is `PushToTalk` [desktop/src-tauri/src/huddle/state.rs:31](). The shared `ptt_active` atomic [desktop/src-tauri/src/huddle/state.rs:150-151]() gates the STT pipeline's audio processing buffer [desktop/src-tauri/src/huddle/stt.rs:85-88]().

Diagram: Push-to-Talk Shortcut Activation and State Propagation
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User joins Huddle"]
        UserMode["User configures Push-to-Talk shortcut mode"]
    end

    subgraph "Code Entity Space"
        HContext["desktop/src/features/huddle/HuddleContext.tsx"]
        TauriCmd["desktop/src-tauri/src/huddle/mod.rs::set_voice_input_mode"]
        HState["desktop/src-tauri/src/huddle/state.rs::HuddleState"]
        PTTLogic["desktop/src/features/huddle/lib/useHuddlePttState.ts"]
        STTWorker["desktop/src-tauri/src/huddle/stt.rs::stt_worker"]
    end

    UserAction --> HContext
    UserMode --> HContext
    HContext -- "invoke(set_voice_input_mode)" --> TauriCmd
    TauriCmd -- "updates" --> HState
    HState -- "ptt_active Arc" --> STTWorker
    HContext -- "tracks" --> PTTLogic
```
Sources: [desktop/src-tauri/src/huddle/mod.rs:134-169](), [desktop/src-tauri/src/huddle/state.rs:27-33](), [desktop/src-tauri/src/huddle/stt.rs:98-125]()

---

## Huddle Lifecycle and Pipeline Management

Transitioning from a standard channel to a live huddle involves generating an ephemeral channel, establishing an audio WebSocket transport, and instantiating speech pipelines.

Diagram: Pipeline Construction Sequence
```mermaid
sequenceDiagram
    participant UI as "HuddleBar (React)"
    participant TS as "HuddleContext (TS)"
    participant RS as "AppState (Rust)"
    participant PL as "desktop/src-tauri/src/huddle/pipeline.rs"

    UI->>TS: "startHuddle()"
    TS->>RS: "start_huddle (Tauri Command)"
    RS->>RS: "Transition to HuddlePhase::Creating"
    RS->>PL: "post_connect_setup()"
    par "Initialize Pipelines"
        PL->>PL: "maybe_start_tts_pipeline()"
        PL->>PL: "maybe_start_stt_pipeline()"
    end
    PL-->>RS: "Audio WS Connected"
    RS-->>TS: "HuddleJoinInfo (ephemeral_channel_id)"
    TS->>TS: "setupAudioWorklet()"
    RS->>RS: "Transition to HuddlePhase::Active"
    RS-->>UI: "huddle-state-changed Event"
```
Sources: [desktop/src-tauri/src/huddle/mod.rs:1-25](), [desktop/src-tauri/src/huddle/pipeline.rs:178-182](), [desktop/src/features/huddle/HuddleContext.tsx:22-28]()

---

## Agent Enrollment, Voice & Human Floor

AI agents join huddles through membership events. The background worker regularly synchronizes the roster to maintain accurate STT and TTS routing.

- **Authoritative Roster:** The `check_pipeline_hotstart` routine periodically fetches channel participants to update `agent_pubkeys` and `participants` lists [desktop/src-tauri/src/huddle/pipeline.rs:115-173]().
- **Transcription Auto-Enable:** When agents are detected, transcription can be automatically enabled via `maybe_auto_enable_transcription_for_agents` [desktop/src-tauri/src/huddle/pipeline.rs:157-161]().

Diagram: Human Floor and Agent Audio Arbitration
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSpeaks["Human speaks over agent response"]
        AgentSpeaks["Agent streams voice output"]
    end

    subgraph "Code Entity Space"
        STT["desktop/src-tauri/src/huddle/stt.rs::stt_worker"]
        TTS["desktop/src-tauri/src/huddle/tts.rs::tts_worker"]
        Floor["desktop/src-tauri/src/huddle/human_floor.rs::HumanFloor"]
        Playout["desktop/src-tauri/src/huddle/playout.rs::playout_tick"]
    end

    UserSpeaks --> STT
    AgentSpeaks --> TTS
    STT -- "detects speech" --> Floor
    Playout -- "detects remote activity" --> Floor
    Floor -- "hard cancels / blocks" --> TTS
    TTS -- "tts_active flag" --> STT
```
Sources: [desktop/src-tauri/src/huddle/stt.rs:98-125](), [desktop/src-tauri/src/huddle/tts.rs:1-35](), [desktop/src-tauri/src/huddle/playout.rs:1-60](), [desktop/src-tauri/src/huddle/state.rs:121-124]()

---

# Page: Deployment & Infrastructure

# Deployment & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/ci/minio/README.md](.github/ci/minio/README.md)
- [.github/workflows/_ci-desktop.yml](.github/workflows/_ci-desktop.yml)
- [.github/workflows/auto-tag-on-release-pr-merge.yml](.github/workflows/auto-tag-on-release-pr-merge.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/helm-chart.yml](.github/workflows/helm-chart.yml)
- [.github/workflows/mesh-lifecycle.yml](.github/workflows/mesh-lifecycle.yml)
- [.github/workflows/mobile-release-candidate.yml](.github/workflows/mobile-release-candidate.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [RELEASING.md](RELEASING.md)
- [TESTING.md](TESTING.md)
- [crates/buzz-media/src/bucket_index.rs](crates/buzz-media/src/bucket_index.rs)
- [crates/buzz-relay/src/storage_sweep.rs](crates/buzz-relay/src/storage_sweep.rs)
- [crates/buzz-relay/src/storage_sweep/postgres_tests.rs](crates/buzz-relay/src/storage_sweep/postgres_tests.rs)
- [deploy/charts/buzz/Chart.yaml](deploy/charts/buzz/Chart.yaml)
- [deploy/charts/buzz/README.md](deploy/charts/buzz/README.md)
- [deploy/charts/buzz/ci/quickstart-values.yaml](deploy/charts/buzz/ci/quickstart-values.yaml)
- [deploy/charts/buzz/examples/argocd-app.yaml](deploy/charts/buzz/examples/argocd-app.yaml)
- [deploy/charts/buzz/examples/flux-helmrelease.yaml](deploy/charts/buzz/examples/flux-helmrelease.yaml)
- [deploy/charts/buzz/templates/NOTES.txt](deploy/charts/buzz/templates/NOTES.txt)
- [deploy/charts/buzz/templates/_helpers.tpl](deploy/charts/buzz/templates/_helpers.tpl)
- [deploy/charts/buzz/templates/_operator-jobs.tpl](deploy/charts/buzz/templates/_operator-jobs.tpl)
- [deploy/charts/buzz/templates/_validate.tpl](deploy/charts/buzz/templates/_validate.tpl)
- [deploy/charts/buzz/templates/deployment.yaml](deploy/charts/buzz/templates/deployment.yaml)
- [deploy/charts/buzz/templates/hpa.yaml](deploy/charts/buzz/templates/hpa.yaml)
- [deploy/charts/buzz/templates/pairing-relay.yaml](deploy/charts/buzz/templates/pairing-relay.yaml)
- [deploy/charts/buzz/templates/pdb.yaml](deploy/charts/buzz/templates/pdb.yaml)
- [deploy/charts/buzz/templates/storage-accounting-cronjob.yaml](deploy/charts/buzz/templates/storage-accounting-cronjob.yaml)
- [deploy/charts/buzz/tests/fixtures/ha-values.yaml](deploy/charts/buzz/tests/fixtures/ha-values.yaml)
- [deploy/charts/buzz/tests/fixtures/production-existing-secret-values.yaml](deploy/charts/buzz/tests/fixtures/production-existing-secret-values.yaml)
- [deploy/charts/buzz/tests/hpa_test.yaml](deploy/charts/buzz/tests/hpa_test.yaml)
- [deploy/charts/buzz/tests/render_test.yaml](deploy/charts/buzz/tests/render_test.yaml)
- [deploy/charts/buzz/tests/storage_accounting_test.yaml](deploy/charts/buzz/tests/storage_accounting_test.yaml)
- [deploy/charts/buzz/tests/validation_test.yaml](deploy/charts/buzz/tests/validation_test.yaml)
- [deploy/charts/buzz/tests/version_label_test.yaml](deploy/charts/buzz/tests/version_label_test.yaml)
- [deploy/charts/buzz/values.schema.json](deploy/charts/buzz/values.schema.json)
- [deploy/charts/buzz/values.yaml](deploy/charts/buzz/values.yaml)
- [deploy/compose/README.md](deploy/compose/README.md)
- [deploy/compose/compose.yml](deploy/compose/compose.yml)
- [desktop/scripts/build-release-config.mjs](desktop/scripts/build-release-config.mjs)
- [docker-compose.harness.yml](docker-compose.harness.yml)
- [docker-compose.yml](docker-compose.yml)
- [docs/deployment-identity.md](docs/deployment-identity.md)
- [docs/usage-metrics.md](docs/usage-metrics.md)
- [scripts/bundle-sidecars.sh](scripts/bundle-sidecars.sh)
- [scripts/ci-apt-retry.sh](scripts/ci-apt-retry.sh)
- [scripts/ci-apt-retry.test.mjs](scripts/ci-apt-retry.test.mjs)
- [scripts/ci-mesh-lifecycle-smoke.sh](scripts/ci-mesh-lifecycle-smoke.sh)
- [scripts/ci-required-gates.test.mjs](scripts/ci-required-gates.test.mjs)
- [scripts/ci-runtime-selection.mjs](scripts/ci-runtime-selection.mjs)
- [scripts/ci-selection.test.mjs](scripts/ci-selection.test.mjs)
- [scripts/mobile-release-source.sh](scripts/mobile-release-source.sh)
- [scripts/mobile-release.sh](scripts/mobile-release.sh)
- [scripts/publish-mobile-release-candidate.sh](scripts/publish-mobile-release-candidate.sh)
- [scripts/release-rulesets.sh](scripts/release-rulesets.sh)
- [scripts/test-mobile-release-candidate-publisher.sh](scripts/test-mobile-release-candidate-publisher.sh)
- [scripts/test-mobile-release-contract.sh](scripts/test-mobile-release-contract.sh)
- [scripts/test-relay-image-eligibility-workflow.sh](scripts/test-relay-image-eligibility-workflow.sh)
- [scripts/test-release-ref-contract.sh](scripts/test-release-ref-contract.sh)

</details>



This page provides a high-level overview of all deployment paths for the Buzz platform, ranging from single-node local environments via Docker Compose to production-grade high-availability deployments on Kubernetes using the official Helm chart. It also outlines the multi-lane CI/CD release pipeline that governs desktop, relay, and mobile releases.

For deep technical details, configuration guides, and operator checklists, refer to the child pages:
- **Docker Compose & Single-Node Deployment** ([#8.1]())
- **Helm Chart & Kubernetes Deployment** ([#8.2]())
- **CI/CD & Release Pipeline** ([#8.3]())

---

## High-Level Deployment Architecture

The Buzz platform coordinates a central WebSocket and REST relay (`buzz-relay`), underlying state stores (PostgreSQL and Redis), object storage (S3-compatible buckets like MinIO or Silo), and client platforms (Desktop, Mobile, Web).

Relay deployment bifurcates into two main operational paths:
1. **Docker Compose**: Targeted at local development, testing, and small single-node instances.
2. **Helm Chart**: Targeted at production environments managed via GitOps (ArgoCD/Flux) with horizontal scaling and advanced telemetry.

### Bridge: Natural Language to Code Entities (Deployment)

| System Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Relay Binary** | `buzz-relay` [Dockerfile:78-78]() | The core Nostr relay server built with Axum. |
| **Multicall Binary** | `sprig` [RELEASING.md:10]() | All-in-one Linux binary bundling the agent harness and tools. |
| **Sidecar Bundler** | `bundle-sidecars.sh` [.github/workflows/release.yml:95-95]() | Bundles supporting binaries into Tauri's runtime `binaries/` directory. |
| **Release Tagger** | `buzz-release-bot` [.github/workflows/auto-tag-on-release-pr-merge.yml:18-22]() | GitHub App responsible for creating immutable release tags upon merge. |
| **Admin CLI** | `buzz-admin` [Dockerfile:79-79]() | Operator utility for relay database migrations and administration. |

Sources: [Dockerfile:78-80](), [.github/workflows/release.yml:95-95](), [.github/workflows/auto-tag-on-release-pr-merge.yml:18-22](), [RELEASING.md:6-14]()

---

## Docker Compose & Single-Node Deployment

The Docker Compose configuration (`docker-compose.yml`) provides a complete "Buzz in a box" stack for local development and offline evaluation [TESTING.md:43-58]().

*   **Infrastructure Requirements**: The stack provisions PostgreSQL for event persistence, Redis for pub/sub fan-out, and MinIO for S3-compatible object storage [docker-compose.yml:4-151]().
*   **Environment Bootstrapping**: Configuration is managed via a root `.env` file derived from `.env.example`, controlling relay keys, database URLs, and storage parameters [TESTING.md:45-49]().
*   **Automation & Lifecycle**: The `Justfile` provides targets (`just setup`, `just reset`) to orchestrate container lifecycle, execute database migrations, and clean local state [TESTING.md:47-61]().

For deep dives into the `deploy/compose` bundle, Caddy TLS termination, environment variables, and backup procedures, see **[Docker Compose & Single-Node Deployment](#8.1)**.

Sources: [docker-compose.yml:4-151](), [TESTING.md:43-61]()

---

## Helm Chart & Kubernetes Deployment

The official Buzz Helm chart (`deploy/charts/buzz`) supports two explicit profiles tailored to deployment scales [deploy/charts/buzz/README.md:5-11]():

*   **Production Profile**: Designed for GitOps tools like ArgoCD and Flux. It relies on external managed databases, Redis instances, and S3-compatible object stores, requiring explicit secret binding via `secrets.existingSecret` [deploy/charts/buzz/README.md:55-72](), [deploy/charts/buzz/values.yaml:5-8]().
*   **Quickstart Profile**: Bundles in-cluster stateful subcharts (PostgreSQL, Redis, MinIO) for rapid evaluation and single-node testing [deploy/charts/buzz/README.md:12-31](), [deploy/charts/buzz/values.yaml:10-14]().
*   **High Availability & Scaling**: Multi-replica deployments (`replicaCount >= 2`) mandate Redis for `buzz-pubsub` coordination. Horizontal Pod Autoscalers (HPA) can scale based on active WebSocket connections (`buzz_ws_connections_active`) [deploy/charts/buzz/values.yaml:33-51]().
*   **Graceful Degradation**: Configurable `drainJitterMs` prevents connection stampedes and database pool exhaustion during rolling updates by scattering WebSocket disconnect frames [deploy/charts/buzz/values.yaml:110-119]().

For details on container probes, schema migration strategies, metrics endpoints, and the `buzz-push-gateway` chart, see **[Helm Chart & Kubernetes Deployment](#8.2)**.

Sources: [deploy/charts/buzz/README.md:5-72](), [deploy/charts/buzz/values.yaml:5-119]()

---

## CI/CD & Release Pipeline

Buzz utilizes GitHub Actions to execute an automated, multi-lane CI/CD pipeline managing **Desktop**, **Relay**, and **Mobile** releases independently [RELEASING.md:1-16]().

### Release Lanes Overview

| Lane | Entry Point / Trigger | Tag Prefix | Primary Artifact |
| :--- | :--- | :--- | :--- |
| **Desktop** | `just release-desktop <version>` [RELEASING.md:20-23]() | `desktop-v` [RELEASING.md:8]() | Packaged desktop app (signed/notarized macOS, unsigned Windows, and Linux) |
| **Relay** | `just release-relay` [RELEASING.md:31-32]() | `relay-v` [RELEASING.md:9]() | `ghcr.io/block/buzz` container image |
| **Mobile** | `scripts/mobile-release.sh candidate` [RELEASING.md:35-36]() | `mobile-v` [RELEASING.md:10]() | Exact `mobile-vX.Y.Z-rc.N` source identity |

### Bridge: Release Workflow to Code Symbols

Diagram: Relay Release and Build Pipeline
```mermaid
graph TD
  A["MergePRrelayrelease[RELEASING.md:78-80]"] --> B["autotagonreleaseprmergeyml[.github/workflows/auto-tag-on-release-pr-merge.yml:7-22]"]
  B --> C["PushTagrelayv[RELEASING.md:81-82]"]
  C --> D["Triggerdockeryml[RELEASING.md:83-84]"]
  D --> E["CompileDockerfile[Dockerfile:78-80]"]
  E --> F["Binarytargetreleasebuzzrelay[Dockerfile:78-78]"]
  E --> G["Staticwebwebdist[Dockerfile:127-127]"]
  F & G --> H["Containerghcrioblockbuzz[Dockerfile:135-140]"]
```
Sources: [RELEASING.md:78-84](), [.github/workflows/auto-tag-on-release-pr-merge.yml:7-22](), [Dockerfile:78-80](), [Dockerfile:127-127](), [Dockerfile:135-140]()

### Build & Packaging Highlights
*   **Sidecar Bundling**: The desktop release workflow compiles secondary Rust executables (`buzz-acp`, `buzz-agent`, `buzz-backend-kubernetes`, `buzz-dev-mcp`, `git-credential-nostr`, `buzz-cli`) and packages them into Tauri's structure via `bundle-sidecars.sh` [.github/workflows/release.yml:92-95]().
*   **Relay Variant Strategy**: The multi-stage `Dockerfile` produces both stripped production images and `debug-` variants containing DWARF line tables for performance profiling [Dockerfile:31-88]().
*   **Ref Verification**: The `verify-release-ref.sh` script enforces that release workflows compile strictly against immutable tags rather than floating branches [scripts/test-release-ref-contract.sh:19-38]().

For details on Apple notarization, Tauri auto-updater signing, the `fix-appimage.sh` Linux post-processor, and canary workflows, see **[CI/CD & Release Pipeline](#8.3)**.

Sources: [.github/workflows/release.yml:92-95](), [Dockerfile:31-88](), [RELEASING.md:1-90](), [scripts/test-release-ref-contract.sh:19-38]()

---

# Page: Docker Compose & Single-Node Deployment

# Docker Compose & Single-Node Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/minio/README.md](.github/ci/minio/README.md)
- [.github/workflows/_ci-desktop.yml](.github/workflows/_ci-desktop.yml)
- [.github/workflows/mesh-lifecycle.yml](.github/workflows/mesh-lifecycle.yml)
- [deploy/charts/buzz/ci/quickstart-values.yaml](deploy/charts/buzz/ci/quickstart-values.yaml)
- [deploy/compose/README.md](deploy/compose/README.md)
- [deploy/compose/compose.yml](deploy/compose/compose.yml)
- [docker-compose.harness.yml](docker-compose.harness.yml)
- [docker-compose.yml](docker-compose.yml)
- [scripts/ci-apt-retry.sh](scripts/ci-apt-retry.sh)
- [scripts/ci-apt-retry.test.mjs](scripts/ci-apt-retry.test.mjs)
- [scripts/ci-mesh-lifecycle-smoke.sh](scripts/ci-mesh-lifecycle-smoke.sh)
- [scripts/ci-required-gates.test.mjs](scripts/ci-required-gates.test.mjs)
- [scripts/ci-runtime-selection.mjs](scripts/ci-runtime-selection.mjs)

</details>



This page covers the infrastructure and configuration required for single-node deployments of the Buzz platform. It details the Docker orchestration for local development, the multi-stage container build process, Caddy TLS termination, the `run.sh` script, backup checklist, and the configuration surface for production-ready single-node instances.

## Overview of Deployment Infrastructure

Buzz is designed to be a "relay-in-a-box," where a single binary (`buzz-relay`) handles WebSocket connections, REST APIs, and serves the web UI. For local development and single-node production, Docker Compose provides the orchestration layer for the relay and its required sidecars: PostgreSQL (event store), Redis (pub/sub), and S3-compatible storage (media/Git).

### Code-to-Infrastructure Mapping

The following diagram associates specific code entities and build artifacts with their deployment roles.

**Diagram: Entity-to-Infrastructure Mapping**
```mermaid
graph TD
    subgraph "Build Artifacts (Dockerfile)"
        BR_BIN["buzz-relay (axum server)"]
        BA_BIN["buzz-admin (CLI tool)"]
        BPR_BIN["buzz-pair-relay (pairing service)"]
        WEB_DIST["web/dist (Vite bundle)"]
    end

    subgraph "Services (docker-compose.yml / Single-Node)"
        RELAY["buzz-relay container"]
        POSTGRES["PostgreSQL 17"]
        REDIS["Redis 7 (Pub/Sub)"]
        MINIO["MinIO (S3 Storage)"]
        MINIO_INIT["minio-init (Bucket Setup)"]
        PROMETHEUS["Prometheus (Metrics)"]
        ADMINER["Adminer (DB UI)"]
        KEYCLOAK["Keycloak (Auth)"]
    end

    BR_BIN --> RELAY
    BA_BIN --> RELAY
    BPR_BIN --> RELAY
    WEB_DIST --> RELAY

    RELAY -- "sqlx migrations" --> POSTGRES
    RELAY -- "buzz-pubsub" --> REDIS
    RELAY -- "BUZZ_S3_ENDPOINT" --> MINIO
    MINIO_INIT -- "Initializes buckets" --> MINIO
    ADMINER -- "Connects to" --> POSTGRES
    PROMETHEUS -- "Scrapes metrics from" --> RELAY

    style RELAY stroke-width:4px
```
Sources: [docker-compose.yml:4-171](), [deploy/compose/compose.yml:4-124]()

---

## Local Development Infrastructure

The root `docker-compose.yml` provides the infrastructure for local development. All defaults are designed to work with `docker compose up` out of the box.

### Key Services and Ports
| Service | Image | Default Port | Role |
| :--- | :--- | :--- | :--- |
| **Postgres** | `postgres:17-alpine` | 5432 | Persistent event and metadata store [docker-compose.yml:4-31]() |
| **Redis** | `redis:7-alpine` | 6379 | Pub/sub for real-time event fan-out [docker-compose.yml:33-53]() |
| **Adminer** | `adminer:latest` | 8082 | Database browser UI [docker-compose.yml:55-74]() |
| **Keycloak** | `quay.io/keycloak/keycloak:26.0` | 8180 | Identity and access management [docker-compose.yml:76-101]() |
| **MinIO** | `pgsty/silo:RELEASE.2026-09-16T00-00-00Z` | 9000 (API), 9001 (Console) | S3-compatible object storage [docker-compose.yml:103-131]() |
| **MinIO Init** | `pgsty/mc:RELEASE.2026-09-16T00-00-00Z` | N/A | Initializes MinIO buckets [docker-compose.yml:133-150]() |
| **Prometheus** | `prom/prometheus:latest` | 9090 | Monitoring system for metrics [docker-compose.yml:152-171]() |

### Data Flow & Initialization
The relay performs a startup handshake to ensure the environment is ready. This includes establishing connection pools for Postgres and Redis, and optionally serving the web UI bundle from `BUZZ_WEB_DIR`.

**Diagram: Local Development Infrastructure Overview**
```mermaid
graph TD
    subgraph "Local Development Environment"
        C[Client/Desktop App]
        R[buzz-relay]
        P[buzz-postgres]
        D[buzz-redis]
        M[buzz-minio]
        MI[buzz-minio-init]
        A[buzz-adminer]
        K[buzz-keycloak]
        PR[buzz-prometheus]
    end

    C -- "Connects to" --> R
    R -- "Stores data in" --> P
    R -- "Pub/Sub, Caching" --> D
    R -- "Object Storage" --> M
    MI -- "Configures" --> M
    A -- "Manages" --> P
    K -- "Authentication" --> R
    PR -- "Scrapes metrics from" --> R

    P -- "Data Volume" --> PV[buzz-postgres-data]
    M -- "Data Volume" --> MV[buzz-minio-data]
    PR -- "Data Volume" --> PRV[buzz-prometheus-data]

    subgraph "buzz-net"
        P
        D
        M
        MI
        A
        K
        PR
        R
    end
```
Sources: [docker-compose.yml:1-192]()

---

## Configuration & Environment Variables

Single-node deployments are configured primarily through environment variables. In a Docker Compose setup, these are typically defined in a `.env` file. The `deploy/compose/compose.yml` uses variables from a `.env` file for production deployments [deploy/compose/compose.yml:6-7]().

### Critical Configuration Variables (Production)
*   **`BUZZ_IMAGE`**: The Docker image for the Buzz relay (default: `ghcr.io/block/buzz:main`) [deploy/compose/compose.yml:5]().
*   **`BUZZ_BIND_ADDR`**: The host and port the relay binary binds to (default: `0.0.0.0:3000`) [deploy/compose/compose.yml:9]().
*   **`BUZZ_HTTP_PORT`**: The external HTTP port for the relay (default: `3000`) [deploy/compose/compose.yml:24]().
*   **`DATABASE_URL`**: Connection string for the primary PostgreSQL instance [deploy/compose/compose.yml:12]().
*   **`REDIS_URL`**: Connection string for the Redis instance used for pub/sub and rate limiting [deploy/compose/compose.yml:13]().
*   **`BUZZ_S3_ENDPOINT`**: Endpoint for the S3-compatible storage (default: `http://minio:9000`) [deploy/compose/compose.yml:14]().
*   **`BUZZ_S3_ACCESS_KEY`**, **`BUZZ_S3_SECRET_KEY`**: Credentials for S3 storage [deploy/compose/compose.yml:17-18]().
*   **`BUZZ_S3_BUCKET`**: Name of the S3 bucket (default: `buzz-media`) [deploy/compose/compose.yml:19]().
*   **`BUZZ_RELAY_PRIVATE_KEY`**: 32-byte hex private key for the relay's Nostr identity. This must be preserved across restarts.
*   **`RELAY_OWNER_PUBKEY`**: Public key of the relay owner, used for membership gating [deploy/compose/README.md:33-34]().
*   **`BUZZ_AUTO_MIGRATE`**: Whether to run database migrations automatically on startup (default: `false`) [deploy/compose/compose.yml:21]().

Sources: [deploy/compose/compose.yml:4-124](), [deploy/compose/README.md:27-49]()

---

## Caddy TLS Termination & run.sh Orchestration

Production single-node configurations often deploy a compose bundle (located in `deploy/compose/`) that includes Caddy for automatic TLS termination and reverse-proxy routing alongside the core services.

*   **Caddy Integration**: The `BUZZ_COMPOSE_TLS=true` flag in `run.sh` enables Caddy. Caddy acts as the edge proxy, handling ACME certificate provisioning via Let's Encrypt or ZeroSSL, terminating TLS on port 443, and forwarding client traffic down to the `buzz-relay` container on port 3000 [deploy/compose/README.md:15-16]().
*   **`run.sh` Helper**: The deployment bundle provides a shell script (`run.sh`) to automate environment verification, `.env` generation from templates, and executing `docker compose up -d` with proper volume mapping [deploy/compose/README.md:12]().

Sources: [deploy/compose/compose.yml](), [deploy/compose/README.md]()

---

## Backup Checklist

For single-node deployments, maintaining backups of the following components is mandatory to prevent data loss:

1.  **Relay Private Key (`BUZZ_RELAY_PRIVATE_KEY`)**: The identity of the relay. If lost, the relay's pubkey changes, breaking existing client configurations.
2.  **PostgreSQL Database**: Contains all stored Nostr events, community metadata, and the `relay_operators` table. The data is stored in the `buzz-postgres-data` volume [deploy/compose/compose.yml:59]().
3.  **Redis Data**: While primarily used for pub/sub, it also handles rate limiting and admission control. The data is stored in the `buzz-redis-data` volume [deploy/compose/compose.yml:76]().
4.  **MinIO Data**: Contains all S3-compatible object storage, including media and Git repositories. The data is stored in the `buzz-minio-data` volume [deploy/compose/compose.yml:95]().
5.  **Git Data**: The `buzz-git-data` volume stores Git repositories [deploy/compose/compose.yml:26]().

Sources: [deploy/compose/compose.yml:125-137](), [deploy/compose/README.md:51]()

---

## Container Build Process

The project uses a multi-stage `Dockerfile` to produce optimized production images published to container registries.

*   **Multi-Stage Build**: Uses `cargo-chef` to cache Rust dependencies independently of source code.
*   **Web Assets**: The frontend builder stage uses `pnpm` to build the React frontend (`buzz-web`) and `admin-web` moderation UI.
*   **Stripped Binaries**: The release image contains stripped ELF files to minimize size, while matching debug artifacts retain line-table information for profiling.
*   **Runtime Image**: The final runtime stage is based on Debian slim and includes `git` (required for repository operations) and `ca-certificates`.

Sources: [deploy/compose/compose.yml:5]()

---

# Page: Helm Chart & Kubernetes Deployment

# Helm Chart & Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/buzz-media/src/bucket_index.rs](crates/buzz-media/src/bucket_index.rs)
- [crates/buzz-push-gateway/src/config.rs](crates/buzz-push-gateway/src/config.rs)
- [crates/buzz-push-gateway/src/http.rs](crates/buzz-push-gateway/src/http.rs)
- [crates/buzz-push-gateway/src/http_delivery_tests.rs](crates/buzz-push-gateway/src/http_delivery_tests.rs)
- [crates/buzz-push-gateway/tests/startup_app_attest.rs](crates/buzz-push-gateway/tests/startup_app_attest.rs)
- [crates/buzz-relay/src/storage_sweep.rs](crates/buzz-relay/src/storage_sweep.rs)
- [crates/buzz-relay/src/storage_sweep/postgres_tests.rs](crates/buzz-relay/src/storage_sweep/postgres_tests.rs)
- [deploy/charts/buzz-push-gateway/CHANGELOG.md](deploy/charts/buzz-push-gateway/CHANGELOG.md)
- [deploy/charts/buzz-push-gateway/Chart.yaml](deploy/charts/buzz-push-gateway/Chart.yaml)
- [deploy/charts/buzz-push-gateway/README.md](deploy/charts/buzz-push-gateway/README.md)
- [deploy/charts/buzz-push-gateway/templates/deployment.yaml](deploy/charts/buzz-push-gateway/templates/deployment.yaml)
- [deploy/charts/buzz-push-gateway/templates/migration-job.yaml](deploy/charts/buzz-push-gateway/templates/migration-job.yaml)
- [deploy/charts/buzz-push-gateway/templates/service.yaml](deploy/charts/buzz-push-gateway/templates/service.yaml)
- [deploy/charts/buzz-push-gateway/tests/check-external-policy.rb](deploy/charts/buzz-push-gateway/tests/check-external-policy.rb)
- [deploy/charts/buzz-push-gateway/tests/grant-lifetime.sh](deploy/charts/buzz-push-gateway/tests/grant-lifetime.sh)
- [deploy/charts/buzz-push-gateway/tests/migration-annotations.sh](deploy/charts/buzz-push-gateway/tests/migration-annotations.sh)
- [deploy/charts/buzz-push-gateway/tests/render.sh](deploy/charts/buzz-push-gateway/tests/render.sh)
- [deploy/charts/buzz-push-gateway/tests/runtime-options.sh](deploy/charts/buzz-push-gateway/tests/runtime-options.sh)
- [deploy/charts/buzz-push-gateway/values-production.yaml](deploy/charts/buzz-push-gateway/values-production.yaml)
- [deploy/charts/buzz-push-gateway/values.schema.json](deploy/charts/buzz-push-gateway/values.schema.json)
- [deploy/charts/buzz-push-gateway/values.yaml](deploy/charts/buzz-push-gateway/values.yaml)
- [deploy/charts/buzz/Chart.yaml](deploy/charts/buzz/Chart.yaml)
- [deploy/charts/buzz/README.md](deploy/charts/buzz/README.md)
- [deploy/charts/buzz/examples/argocd-app.yaml](deploy/charts/buzz/examples/argocd-app.yaml)
- [deploy/charts/buzz/examples/flux-helmrelease.yaml](deploy/charts/buzz/examples/flux-helmrelease.yaml)
- [deploy/charts/buzz/templates/NOTES.txt](deploy/charts/buzz/templates/NOTES.txt)
- [deploy/charts/buzz/templates/_helpers.tpl](deploy/charts/buzz/templates/_helpers.tpl)
- [deploy/charts/buzz/templates/_operator-jobs.tpl](deploy/charts/buzz/templates/_operator-jobs.tpl)
- [deploy/charts/buzz/templates/_validate.tpl](deploy/charts/buzz/templates/_validate.tpl)
- [deploy/charts/buzz/templates/deployment.yaml](deploy/charts/buzz/templates/deployment.yaml)
- [deploy/charts/buzz/templates/hpa.yaml](deploy/charts/buzz/templates/hpa.yaml)
- [deploy/charts/buzz/templates/pairing-relay.yaml](deploy/charts/buzz/templates/pairing-relay.yaml)
- [deploy/charts/buzz/templates/pdb.yaml](deploy/charts/buzz/templates/pdb.yaml)
- [deploy/charts/buzz/templates/storage-accounting-cronjob.yaml](deploy/charts/buzz/templates/storage-accounting-cronjob.yaml)
- [deploy/charts/buzz/tests/fixtures/ha-values.yaml](deploy/charts/buzz/tests/fixtures/ha-values.yaml)
- [deploy/charts/buzz/tests/fixtures/production-existing-secret-values.yaml](deploy/charts/buzz/tests/fixtures/production-existing-secret-values.yaml)
- [deploy/charts/buzz/tests/hpa_test.yaml](deploy/charts/buzz/tests/hpa_test.yaml)
- [deploy/charts/buzz/tests/render_test.yaml](deploy/charts/buzz/tests/render_test.yaml)
- [deploy/charts/buzz/tests/storage_accounting_test.yaml](deploy/charts/buzz/tests/storage_accounting_test.yaml)
- [deploy/charts/buzz/tests/validation_test.yaml](deploy/charts/buzz/tests/validation_test.yaml)
- [deploy/charts/buzz/tests/version_label_test.yaml](deploy/charts/buzz/tests/version_label_test.yaml)
- [deploy/charts/buzz/values.schema.json](deploy/charts/buzz/values.schema.json)
- [deploy/charts/buzz/values.yaml](deploy/charts/buzz/values.yaml)
- [docs/deployment-identity.md](docs/deployment-identity.md)
- [docs/usage-metrics.md](docs/usage-metrics.md)

</details>





The Buzz infrastructure is designed for containerized orchestration, providing a comprehensive Helm chart (`buzz`) and a companion push gateway chart (`buzz-push-gateway`) to support single-node evaluation, production HA GitOps deployments, and public capability-gated APNs last-hop services [deploy/charts/buzz/README.md:1-10](), [deploy/charts/buzz-push-gateway/Chart.yaml:4-6]().

## Deployment Profiles

The Buzz Helm chart operates under two primary profiles determined by values configured during installation [deploy/charts/buzz/README.md:5-10]():

| Profile | Target Use Case | Characteristics |
| :--- | :--- | :--- |
| **Production** (default) | Self-hosted multi-tenant, regulated environments, or GitOps-managed clusters (ArgoCD / Flux) | Requires external managed Postgres, Redis, and S3; uses `secrets.existingSecret`; no chart-side autogeneration; HA-capable (`replicaCount ≥ 2`) [deploy/charts/buzz/README.md:5-10](), [deploy/charts/buzz/values.yaml:3-8]() |
| **Quickstart** | Local evaluation, single-node testing, one-off demos | Bundles in-cluster Postgres, Redis, and MinIO (using the maintained `pgsty/silo` fork) via subcharts/Deployments; chart auto-generates relay and service secrets; single replica [deploy/charts/buzz/README.md:10-31]() |

For immutable production deliveries, operators can pin the OCI image digest instead of a mutable tag [deploy/charts/buzz/README.md:33-39]() in `deploy/charts/buzz/values.yaml` [deploy/charts/buzz/values.yaml:25-30]().

Sources: [deploy/charts/buzz/README.md:1-54](), [deploy/charts/buzz/values.yaml:1-24]()

## Required Inputs

To prevent runtime initialization failures, the chart validates required inputs during `helm install` or `helm template` rendering via validation templates [deploy/charts/buzz/README.md:73-83]().

*   `relayUrl`: The public `wss://` WebSocket URL that client applications connect to [deploy/charts/buzz/values.yaml:71-76]().
*   `ownerPubkey`: The 64-character lowercase hex Nostr public key of the relay operator, mandatory when `relay.requireRelayMembership=true` (the production default) [deploy/charts/buzz/values.yaml:79-82]().
*   `secrets.existingSecret`: The name of a pre-created Kubernetes Secret containing `BUZZ_RELAY_PRIVATE_KEY`, `DATABASE_URL`, `REDIS_URL`, and S3 access credentials for GitOps workflows [deploy/charts/buzz/README.md:55-60](), [deploy/charts/buzz/values.yaml:84-97]().
*   External Service URLs: When bundled subcharts are disabled (default), external provider URLs (`externalPostgresql.url`, `externalRedis.url`, and `s3.endpoint`) must be supplied [deploy/charts/buzz/README.charts/buzz/README.md:80-81]().

Sources: [deploy/charts/buzz/README.md:73-83](), [deploy/charts/buzz/values.yaml:71-97]()

## Architecture & Data Flow

The deployment architecture cleanly separates stateless relay processing from persistent relational and object stores. Even in high-availability modes with multiple replicas, Buzz does not require a `ReadWriteMany` (RWX) volume because Git ref and object states are backed by S3-compatible object storage, while repo uniqueness constraints are enforced in PostgreSQL [deploy/charts/buzz/values.yaml:32-37]().

```mermaid
graph TD
    subgraph "Kubernetes_Cluster"
        Ingress["Ingress / HTTPRoute"] --> Service["Service: buzz-relay"]
        Service --> Pods["Deployment: buzz-relay Pods"]
        
        subgraph "Relay_Pod"
            RelayBin["buzz-relay (crates/buzz-relay)"]
            PairingSidecar["buzz-pair-relay"]
            RelayBin --- PairingSidecar
        end
        
        InitContainer["wait-for-bucket (initContainers)"] --> RelayBin
    end

    RelayBin --> DB_Writer[("Postgres Writer (buzz-db)")]
    RelayBin --> Cache[("Redis (buzz-pubsub)")]
    RelayBin --> S3[("S3 / MinIO (Media/Git CAS)")]

    %% Code Entity Mapping
    RelayBin -- "Env: BUZZ_BIND_ADDR" --> Config["deploy/charts/buzz/templates/deployment.yaml:116"]
    RelayBin -- "Env: RELAY_URL" --> Config2["deploy/charts/buzz/templates/deployment.yaml:119"]
    RelayBin -- "Metrics: /metrics" --> Metrics["crates/buzz-relay/src/metrics.rs:154-180"]
    RelayBin -- "Probe: /_readiness" --> Probes["deploy/charts/buzz/templates/deployment.yaml:151-158"]
```

Sources: [deploy/charts/buzz/templates/deployment.yaml:1-160](), [deploy/charts/buzz/values.yaml:32-38](), [crates/buzz-relay/src/metrics.rs:154-180]()

## High Availability (HA) & Redis

When the `replicaCount` is greater than 1, the chart hard-requires Redis to coordinate distributed event subscriptions (`buzz-pubsub`) [deploy/charts/buzz/values.yaml:32-33](). 

1.  **Distributed Pub/Sub**: Multiple relay instances rely on Redis to propagate subscription state and filter events across pods.
2.  **Git Serialization**: Writer operations use object-store pointer Compare-And-Swap (CAS), meaning each replica can mount independent `ReadWriteOnce` (RWO) storage or none at all [deploy/charts/buzz/values.yaml:34-37]().
3.  **Huddle Audio**: In-process huddle audio is safe only for single-pod deployments until an external SFU is integrated. The chart automatically sets `huddleAudioAvailable` to `false` when `replicaCount > 1` unless explicitly overridden by the operator [deploy/charts/buzz/values.yaml:125-129]().
4.  **S3 Addressing Styles**: The chart supports both `path` (`https://endpoint/bucket/key`) and `virtual` (`https://bucket.endpoint/key`) S3 addressing styles via `s3.addressingStyle`, rendering `BUZZ_S3_ADDRESSING_STYLE` and `BUZZ_S3_REGION` for SigV4 signing [deploy/charts/buzz/README.md:86-105]().

Sources: [deploy/charts/buzz/README.md:55-106](), [deploy/charts/buzz/values.yaml:32-38](), [deploy/charts/buzz/values.yaml:125-129]()

## Pairing Relay Sidecar

The `buzz-pair-relay` is a lightweight, stateless WebSocket relay binary included in the main container image for device pairing workflows [deploy/charts/buzz/README.md:1-3](), [deploy/charts/buzz/templates/deployment.yaml:97-98]().

*   **Discovery**: Its public endpoint is injected into the main relay container via the `BUZZ_PAIRING_RELAY_URL` environment variable [deploy/charts/buzz/templates/deployment.yaml:120-122]().
*   **Validation**: The chart template requires `pairingRelay.url` to be specified if pairing functionality is actively leveraged by client onboarding [deploy/charts/buzz/templates/deployment.yaml:120-122]().

Sources: [deploy/charts/buzz/templates/deployment.yaml:97-124]()

## Schema Migration & Lifecycle

Database schema updates are embedded and executed directly by the `buzz-relay` binary upon startup.

*   **Startup & Readiness Probes**: The relay exposes `/_liveness` and `/_readiness` HTTP endpoints [deploy/charts/buzz/templates/deployment.yaml:143-158](). During startup, the relay executes an S3 object-store conformance probe; a failure here is fatal, causing the process to exit and preventing Kubernetes readiness from opening prematurely [deploy/charts/buzz/README.md:125-131]().
*   **Drain Jitter**: To prevent a thundering herd of client reconnections against the database connection pool during rolling deployments, `drainJitterMs` spreads out TCP socket closes across a random delay upon receiving a `SIGTERM` signal [deploy/charts/buzz/values.yaml:110-119]().
*   **Termination Grace Period**: Pod specifications set `terminationGracePeriodSeconds` to ensure sufficient headroom for the drain jitter and graceful connection termination [deploy/charts/buzz/templates/deployment.yaml:35]().

Sources: [deploy/charts/buzz/templates/deployment.yaml:35-158](), [deploy/charts/buzz/README.md:125-131](), [deploy/charts/buzz/values.yaml:110-119]()

## Metrics, Telemetry & Autoscaling

The `buzz-relay` server builds its Prometheus metrics instrumentation via `crates/buzz-relay/src/metrics.rs`, exposing custom histograms, counters, and gauges [crates/buzz-relay/src/metrics.rs:1-25]().

*   **Metrics Scrape Endpoint**: Exposed on a dedicated port (`metricsPort`, defaulting to `9102`), serving scraped metrics in Prometheus text format [crates/buzz-relay/src/metrics.rs:1-11]().
*   **Horizontal Pod Autoscaling (HPA)**: The chart supports HPA configuration driven by CPU utilization or custom WebSocket connection metrics (`buzz_ws_connections_active`) [deploy/charts/buzz/values.yaml:44-51]().
*   **Stabilization Window**: Scale-down actions incorporate a default 600-second stabilization window to prevent oscillation during volatile connection loads [deploy/charts/buzz/values.yaml:63-65]().

Sources: [deploy/charts/buzz/values.yaml:44-69](), [crates/buzz-relay/src/metrics.rs:1-180]()

## Push Gateway Chart (`buzz-push-gateway`)

The `buzz-push-gateway` is a separate, capability-gated microservice chart responsible for the public APNs last-hop push notification delivery [deploy/charts/buzz-push-gateway/Chart.yaml:4-8](), [deploy/charts/buzz-push-gateway/README.md:1-5]().

### Configuration & Security Model
*   **App Attest & APNs**: Requires provisioning Apple App Attest roots (`BUZZ_PUSH_APP_ATTEST_ROOT_CERT_PATH`) and environment-specific APNs identity certificates (`BUZZ_PUSH_DOGFOOD_APNS_CERT_PATH`) [deploy/charts/buzz-push-gateway/templates/deployment.yaml:51-55]().
*   **AEAD Keyrings**: Uses authenticated encryption key sets (`BUZZ_PUSH_GRANT_KEYS`, `BUZZ_PUSH_TOKEN_KEYS`) injected via Kubernetes secrets to secure push endpoint grants [deploy/charts/buzz-push-gateway/templates/deployment.yaml:56-59]().
*   **Migration Job**: Executes database migrations via a pre-install and pre-upgrade Helm hook Job (`--migrate-only`), using DDL-privileged credentials isolated from the runtime pod's DML-only database role [deploy/charts/buzz-push-gateway/values.yaml:10-22](), [deploy/charts/buzz-push-gateway/tests/render.sh:68-76]().

### Push Delivery Flow

```mermaid
sequenceDiagram
    participant Relay as "buzz-relay Pod"
    participant DB as "Postgres (gateway_db)"
    participant Gateway as "buzz-push-gateway"
    participant APNs as "Apple Push (APNs)"

    Note over Relay: Event Matcher (NIP-PL)
    Relay->>Gateway: POST /v1/deliveries/apns
    Gateway->>DB: Check Quota & Grants
    Gateway->>Gateway: Decrypt Token (AEAD)
    Gateway->>APNs: HTTP/2 Delivery
```

Sources: [deploy/charts/buzz-push-gateway/Chart.yaml:1-8](), [deploy/charts/buzz-push-gateway/values.yaml:1-108](), [deploy/charts/buzz-push-gateway/templates/deployment.yaml:1-83](), [deploy/charts/buzz-push-gateway/tests/render.sh:1-122]()

---

# Page: CI/CD & Release Pipeline

# CI/CD & Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/scripts/codex-security-review.js](.github/scripts/codex-security-review.js)
- [.github/scripts/codex-security-review.test.js](.github/scripts/codex-security-review.test.js)
- [.github/workflows/_ci-rust.yml](.github/workflows/_ci-rust.yml)
- [.github/workflows/auto-tag-on-release-pr-merge.yml](.github/workflows/auto-tag-on-release-pr-merge.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codex-security-review.yml](.github/workflows/codex-security-review.yml)
- [.github/workflows/desktop-release-cache-proof.yml](.github/workflows/desktop-release-cache-proof.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/helm-chart.yml](.github/workflows/helm-chart.yml)
- [.github/workflows/linux-canary.yml](.github/workflows/linux-canary.yml)
- [.github/workflows/macos-intel-canary.yml](.github/workflows/macos-intel-canary.yml)
- [.github/workflows/mobile-release-candidate.yml](.github/workflows/mobile-release-candidate.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/signed-macos-canary.yml](.github/workflows/signed-macos-canary.yml)
- [.github/workflows/sprig.yml](.github/workflows/sprig.yml)
- [.github/workflows/windows-canary.yml](.github/workflows/windows-canary.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.push-gateway](Dockerfile.push-gateway)
- [Dockerfile.sprig](Dockerfile.sprig)
- [RELEASING.md](RELEASING.md)
- [TESTING.md](TESTING.md)
- [benchmarks/harbor-buzz-orchestra/scripts/benchmark.py](benchmarks/harbor-buzz-orchestra/scripts/benchmark.py)
- [bin/.actionlint-1.7.12.pkg](bin/.actionlint-1.7.12.pkg)
- [bin/.pnpm-11.4.0.pkg](bin/.pnpm-11.4.0.pkg)
- [bin/actionlint](bin/actionlint)
- [bin/pnpm](bin/pnpm)
- [crates/buzz-agent/src/builtin.rs](crates/buzz-agent/src/builtin.rs)
- [crates/buzz-agent/src/hints.rs](crates/buzz-agent/src/hints.rs)
- [crates/buzz-agent/tests/hints_integration.rs](crates/buzz-agent/tests/hints_integration.rs)
- [crates/sprig/Cargo.toml](crates/sprig/Cargo.toml)
- [crates/sprig/src/main.rs](crates/sprig/src/main.rs)
- [desktop/scripts/build-release-config.mjs](desktop/scripts/build-release-config.mjs)
- [desktop/src/features/agents/ui/PersonaAddedBy.tsx](desktop/src/features/agents/ui/PersonaAddedBy.tsx)
- [mobile/android/gradle/wrapper/gradle-wrapper.properties](mobile/android/gradle/wrapper/gradle-wrapper.properties)
- [mobile/android/settings.gradle.kts](mobile/android/settings.gradle.kts)
- [package.json](package.json)
- [patches/isomorphic-git.patch](patches/isomorphic-git.patch)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/build-sprig.sh](scripts/build-sprig.sh)
- [scripts/bundle-sidecars.sh](scripts/bundle-sidecars.sh)
- [scripts/ci-selection.test.mjs](scripts/ci-selection.test.mjs)
- [scripts/desktop-native-toolchain-id.sh](scripts/desktop-native-toolchain-id.sh)
- [scripts/desktop-release-cache-key.py](scripts/desktop-release-cache-key.py)
- [scripts/mobile-release-source.sh](scripts/mobile-release-source.sh)
- [scripts/mobile-release.sh](scripts/mobile-release.sh)
- [scripts/publish-mobile-release-candidate.sh](scripts/publish-mobile-release-candidate.sh)
- [scripts/release-rulesets.sh](scripts/release-rulesets.sh)
- [scripts/test-desktop-release-cache-key.sh](scripts/test-desktop-release-cache-key.sh)
- [scripts/test-desktop-release-cache-workflow.sh](scripts/test-desktop-release-cache-workflow.sh)
- [scripts/test-mobile-release-candidate-publisher.sh](scripts/test-mobile-release-candidate-publisher.sh)
- [scripts/test-mobile-release-contract.sh](scripts/test-mobile-release-contract.sh)
- [scripts/test-relay-image-eligibility-workflow.sh](scripts/test-relay-image-eligibility-workflow.sh)
- [scripts/test-release-ref-contract.sh](scripts/test-release-ref-contract.sh)
- [scripts/test-signed-canary-contract.sh](scripts/test-signed-canary-contract.sh)
- [web/package.json](web/package.json)
- [web/src/main.tsx](web/src/main.tsx)
- [web/src/shared/styles/globals.css](web/src/shared/styles/globals.css)
- [web/tailwind.config.js](web/tailwind.config.js)

</details>



The CI/CD and release pipeline of Buzz manages the independent release cycles of its Desktop, Relay, and Mobile components using a multi-lane GitHub Actions architecture [RELEASING.md:3-5](). The pipeline automates version validation, multi-architecture compilation (including macOS Metal GPU acceleration), code signing and notarization via OIDC, Tauri auto-updater configuration, sidecar bundling, the Sprig multicall binary packaging, canary validation, automated Codex security reviews, and Linux AppImage post-processing [RELEASING.md:8-10](), [.github/workflows/release.yml:58-181](), [.github/workflows/sprig.yml:3-9](), [.github/workflows/codex-security-review.yml:1-12]().

## Release Lanes & Orchestration

Buzz operates three independent release lanes, each controlled via release PRs or explicit release-candidate tags [RELEASING.md:3-5](). Each lane maintains an independent version manifest and changelog history [RELEASING.md:12-14]().

| Lane | Entry Point | Manifest Authority | Artifact |
| :--- | :--- | :--- | :--- |
| **Desktop** | `just release-desktop <version>` | `desktop/package.json` | Signed/notarized macOS `.dmg`, unsigned Windows, and Linux AppImage [RELEASING.md:8](), [RELEASING.md:133]() |
| **Relay** | `just release-relay` | `crates/buzz-relay/Cargo.toml` | Multi-arch Docker image (`ghcr.io/block/buzz`) [RELEASING.md:9](), [RELEASING.md:134]() |
| **Mobile** | `scripts/mobile-release.sh candidate X.Y.Z` | `mobile-vX.Y.Z-rc.N` tag | Immutable RC Tag & private Buildkite artifact [RELEASING.md:10](), [RELEASING.md:135]() |

### Automation Flow & Merge Gating
Release PRs are created via `just` commands [RELEASING.md:20-32](). When a release PR merges, the `auto-tag-on-release-pr-merge.yml` workflow triggers [ .github/workflows/auto-tag-on-release-pr-merge.yml:28-32](). It resolves the release lane from the branch prefix (`version-bump/*`, `relay-release/*`, or chart paths) [.github/workflows/auto-tag-on-release-pr-merge.yml:54-85](), executes `scripts/verify-desktop-release-merge.sh` to validate candidate metadata and check runs [.github/workflows/auto-tag-on-release-pr-merge.yml:104-120](), and creates the immutable tag using a short-lived installation token from the `buzz-release-bot` GitHub App [.github/workflows/auto-tag-on-release-pr-merge.yml:121-153]().

```mermaid
graph TD
  subgraph "Release Orchestration Code Entities"
    [ReleasePR] -->|Merge Event| [AutoTagWorkflow[.github/workflows/auto-tag-on-release-pr-merge.yml:1-32]]
    [AutoTagWorkflow] -->|Extract Branch Prefix| [ReleaseScript[scripts/verify-desktop-release-merge.sh]]
    [ReleaseScript] -->|Validate Check Runs| [CheckFilter[scripts/required-check-succeeded.jq]]
    [CheckFilter] -->|Mint App Token| [TaggerApp[actions/create-github-app-token]]
    [TaggerApp] -->|Push Immutable Tag| [TagRef[refs/tags/desktop-vX.Y.Z]]
  end
```
**Sources:** [RELEASING.md:1-40](), [.github/workflows/auto-tag-on-release-pr-merge.yml:1-163](), [scripts/test-release-ref-contract.sh:1-144]().

---

## Desktop Release Pipeline (`release.yml`)

The desktop release pipeline handles multi-architecture macOS compilation, sidecar bundling, LLM native compilation, and Apple-mandated signing protocols [.github/workflows/release.yml:52-181]().

### System Overview Diagram

```mermaid
graph TD
  subgraph "GitHub Actions Workflow [release.yml]"
    SetupJob["Setup Job"] -- "Verify Tag & Ref" --> SourceVerification["scripts/verify-release-ref.sh"]
    SourceVerification -- "Install desktop dependencies" --> InstallDeps["just desktop-install-ci"]
    InstallDeps -- "Patch version" --> PatchVersion["desktop/scripts/set-version-from-tag.mjs"]
    PatchVersion -- "Generate release config" --> GenerateConfig["desktop/scripts/build-release-config.mjs"]
    GenerateConfig -- "Build sidecars" --> SidecarBundling["scripts/bundle-sidecars.sh"]
    SidecarBundling -- "Resolve mesh-llm rev" --> MeshRev["Resolve mesh-llm rev"]
    MeshRev -- "Build mesh llama native libraries" --> LlamaBuild["scripts/prepare-llama.sh"]
    LlamaBuild -- "Build unsigned Tauri app" --> TauriBuild["pnpm tauri build --no-sign"]
    TauriBuild -- "Locate unsigned DMG" --> LocateDMG["Locate unsigned DMG"]
    LocateDMG -- "Set DMG Finder label text size" --> SetDMGTextSize["desktop/scripts/set-dmg-finder-text-size.sh"]
    SetDMGTextSize -- "Sign & Notarize DMG" --> AppleCodesign["block/apple-codesign-action"]
    AppleCodesign -- "Sign updater artifacts" --> UpdaterSign["tauri-plugin-updater"]
    UpdaterSign -- "Upload artifacts" --> UploadArtifacts["actions/upload-artifact"]
    UploadArtifacts -- "Create GitHub Release" --> CreateRelease["gh release create"]
    CreateRelease -- "Update rolling updater manifest" --> UpdateUpdaterManifest["Update rolling updater manifest"]
  end

  subgraph "Code Entities & Artifacts"
    SidecarBundling --> B1["buzz-acp"]
    SidecarBundling --> B2["buzz-agent"]
    SidecarBundling --> B3["buzz-backend-kubernetes"]
    SidecarBundling --> B4["buzz-dev-mcp"]
    SidecarBundling --> B5["git-credential-nostr"]
    SidecarBundling --> B6["buzz-cli"]
    LlamaBuild --> L1["libllama.dylib (Metal)"]
    TauriBuild --> T1["Buzz.dmg (unsigned)"]
    AppleCodesign --> A1["Buzz.dmg (signed & notarized)"]
    UpdaterSign --> U1["Buzz.app.tar.gz.sig"]
  end
```
**Sources:** [.github/workflows/release.yml:52-181](), [scripts/bundle-sidecars.sh]().

### 1. Versioning & Configuration
The pipeline reads the version from the release tag, sets the version across manifests using `desktop/scripts/set-version-from-tag.mjs`, and generates `src-tauri/tauri.release.conf.json` via `desktop/scripts/build-release-config.mjs` [.github/workflows/release.yml:83-90](). This config injects `BUZZ_UPDATER_PUBLIC_KEY` and the rolling `latest.json` updater endpoint [desktop/scripts/build-release-config.mjs:40-53]().

### 2. Sidecar and Binary Bundling
Tauri requires external binaries to match platform-specific naming conventions. The `scripts/bundle-sidecars.sh` script compiles and renames workspace binaries into `desktop/src-tauri/binaries/` with appropriate host triples [scripts/bundle-sidecars.sh]():
- `buzz-acp`: ACP agent harness [scripts/bundle-sidecars.sh]()
- `buzz-agent`: ACP-compliant LLM runner [scripts/bundle-sidecars.sh]()
- `buzz-backend-kubernetes`: Kubernetes backend [scripts/bundle-sidecars.sh]()
- `buzz-dev-mcp`: Developer MCP server [scripts/bundle-sidecars.sh]()
- `git-credential-nostr`: Nostr git credential helper [scripts/bundle-sidecars.sh]()
- `buzz-cli`: Command-line interface [scripts/bundle-sidecars.sh]()

### 3. Mesh-LLM & Metal Acceleration
To ensure Apple Silicon macOS builds leverage `Metal` GPU acceleration for local inference, the workflow resolves the `mesh-llm-sdk` revision from `Cargo.lock` [.github/workflows/release.yml:98-105](), restores or builds llama native libraries using `scripts/prepare-llama.sh` with `LLAMA_STAGE_BACKEND=metal` [.github/workflows/release.yml:106-129](), and enforces `CMAKE_OSX_DEPLOYMENT_TARGET=10.15` [.github/workflows/release.yml:127]().

### 4. Security & Updates
- **Apple Notarization**: Uses `block/apple-codesign-action` under OIDC permissions (`id-token: write`) [.github/workflows/release.yml:58-60]().
- **Tauri Auto-Updater**: Generates cryptographically signed payloads via `TAURI_SIGNING_PRIVATE_KEY` [.github/workflows/release.yml:142-143]().

**Sources:** [.github/workflows/release.yml:52-181](), [scripts/bundle-sidecars.sh](), [desktop/scripts/build-release-config.mjs:1-67]().

---

## Relay Release Pipeline (`docker.yml`)

The relay release lane builds and publishes multi-architecture container images to GitHub Container Registry (`ghcr.io/block/buzz`) [.github/workflows/docker.yml:1-3]().

### Multi-Arch Build Strategy & Variants
To bypass slow QEMU emulation for Rust compilation, the workflow executes native builders in parallel [.github/workflows/docker.yml:7-11]():
- `linux/amd64` runs on `ubuntu-24.04` [.github/workflows/docker.yml:100]()
- `linux/arm64` runs on `ubuntu-24.04-arm` [.github/workflows/docker.yml:103]()

Per-architecture images are built using `Dockerfile`, which employs `cargo-chef` for dependency caching [Dockerfile:31-68]() and compiles `buzz-relay`, `buzz-admin`, and `buzz-pair-relay` [Dockerfile:78-80](). The pipeline generates two distinct image variants per release [Dockerfile:82-88](), [.github/workflows/docker.yml:3-5]():
1. **Standard Images**: Contains stripped ELF binaries for production deployments [Dockerfile:84-88]().
2. **Debug Images**: Prefixed with `debug-`, retaining DWARF line-table debug information (`CARGO_PROFILE_RELEASE_DEBUG=line-tables-only`) for native profiling [Dockerfile:64]().

**Sources:** [.github/workflows/docker.yml:1-161](), [Dockerfile:1-148](), [RELEASING.md:76-91]().

---

## Sprig Multicall Binary (`sprig.yml`)

Sprig is a deploy-anywhere Linux multicall binary combining `buzz-acp`, `buzz-agent`, and `buzz-dev-mcp` into a single statically-linked executable [.github/workflows/sprig.yml:3-7]().

- **Targets**: `x86_64-unknown-linux-musl` and `aarch64-unknown-linux-musl` [.github/workflows/sprig.yml:41-42]().
- **Compilation**: Uses `cross` with a `musl` toolchain to eliminate dynamic runtime library dependencies [.github/workflows/sprig.yml:49-52]().
- **Distribution Channels**: Triggers on pushes to `main` to publish a rolling `sprig-latest` release, or on `sprig-v*` tags to publish versioned GitHub releases [.github/workflows/sprig.yml:11-14]().

**Sources:** [.github/workflows/sprig.yml:1-183](), [Dockerfile.sprig](), [crates/sprig/Cargo.toml]().

---

## Mobile Release Pipeline

Mobile releases are driven by immutable candidate tags (`mobile-vX.Y.Z-rc.N`) created directly from `main` [RELEASING.md:4-5]().

### Workflow Execution
1. **Candidate Script**: `scripts/mobile-release.sh candidate X.Y.Z` queries remote `main`, computes the next release candidate index, and publishes an annotated Git tag [RELEASING.md:131-138]().
2. **Handoff**: Due to security constraints separating OSS CI from internal private pipelines, the resulting tag is manually passed to the private Buildkite `buzz-releases` pipeline for signing and app store distribution [RELEASING.md:14-15]().

**Sources:** [RELEASING.md:1-137](), [scripts/mobile-release.sh](), [scripts/publish-mobile-release-candidate.sh](), [.github/workflows/mobile-release-candidate.yml]().

---

## Canary Workflows & Linux Post-Processing

Buzz implements continuous canary validations and post-processing tools across target operating systems to catch regressions prior to official tagging.

- **Signed macOS Canary (`signed-macos-canary.yml`)**: Exercises the macOS signing and notarization pipeline on schedule or via manual dispatch [.github/workflows/signed-macos-canary.yml]().
- **Windows Canary (`windows-canary.yml`)**: Builds and verifies Windows packaging artifacts [.github/workflows/windows-canary.yml]().
- **Linux Canary (`linux-canary.yml`) & AppImage Post-Processor (`fix-appimage.sh`)**: Validates Linux builds. Because standard AppImage generation tooling relies on FUSE which is unavailable in containerized CI runners, `fix-appimage.sh` unpacks, repatches internal shared library references, and re-compresses AppImage artifacts without requiring host FUSE kernel modules [.github/workflows/linux-canary.yml:7-11]().

**Sources:** [.github/workflows/signed-macos-canary.yml](), [.github/workflows/windows-canary.yml](), [.github/workflows/linux-canary.yml]().

---

## Codex Security Review (`codex-security-review.yml`)

To assist maintainers with vulnerability detection, the `.github/workflows/codex-security-review.yml` workflow runs an automated LLM-assisted security audit on incoming pull requests [.github/workflows/codex-security-review.yml:1-12]().

### Security Gate & Execution Flow
1. **Authorization Check**: The `prepare-review` job inspects PR permissions and checks for maintainer invocation or authorized PR opening conditions [.github/workflows/codex-security-review.yml:15-34]().
2. **Script Delegation**: Core review logic is executed via `.github/scripts/codex-security-review.js`, which handles diff extraction, prompting, and posting advisory security comments back to the PR [.github/workflows/codex-security-review.yml:54-61]().
3. **Reconciliation**: A base reconciliation loop (`prepare-base-reconciliation` and `reconcile-base-reviews`) automatically invalidates or updates review statuses when base commits shift or new commits are synchronized [.github/workflows/codex-security-review.yml:62-142]().

**Sources:** [.github/workflows/codex-security-review.yml:1-178](), [.github/scripts/codex-security-review.js](), [.github/scripts/codex-security-review.test.js]().

---

## Continuous Integration (`ci.yml`)

The CI suite (`.github/workflows/ci.yml`) uses path-based filtering (`dorny/paths-filter`) to execute only relevant test suites [.github/workflows/ci.yml:17-36]().

### CI Logic Diagram

```mermaid
graph LR
  GitHubEvent["GitHub Event (push, pull_request)"] -- "dorny/paths-filter" --> ChangeDetection["Detect Changed Paths (.github/workflows/ci.yml:17-36)"]
  
  ChangeDetection -- "rust: true" --> RustJobs["Rust Linting & Tests"]
  ChangeDetection -- "desktop: true" --> DesktopJobs["Desktop Frontend & Rust Tests"]
  ChangeDetection -- "web: true" --> WebJobs["Web Frontend Tests"]
  ChangeDetection -- "mobile: true" --> MobileJobs["Mobile Tests"]
  
  subgraph "Rust Jobs"
    RustJobs --> RustLint["just clippy"]
    RustJobs --> RustUnitTests["just test-unit"]
    RustJobs --> RustIntegrationTests["just test"]
    RustJobs --> PostgresTestDiscovery["Validate PostgreSQL test discovery"]
  end

  subgraph "Desktop Jobs"
    DesktopJobs --> DesktopInstall["just desktop-install-ci"]
    DesktopJobs --> DesktopTests["pnpm test"]
    DesktopJobs --> DesktopE2E["pnpm playwright test"]
  end

  subgraph "Web Jobs"
    WebJobs --> WebInstall["pnpm install --filter web"]
    WebJobs --> WebTests["pnpm test --filter web"]
  end

  subgraph "Mobile Jobs"
    MobileJobs --> MobileTests["flutter test"]
  end

  ChangeDetection --> ContractChecks["Release & CI Contract Checks"]
  ContractChecks --> ReleaseWorkflowContract["scripts/test-release-ref-contract.sh"]
  ContractChecks --> RelayImageEligibility["scripts/test-relay-image-eligibility-workflow.sh"]
  ContractChecks --> DesktopReleaseCandidate["scripts/test-desktop-release-candidate.sh"]
  ContractChecks --> MobileReleaseContract["scripts/test-mobile-release-contract.sh"]
  ContractChecks --> CodexSecurityReviewContract["just security-review-check"]
  ContractChecks --> CIPathSelectionRegression["node --test scripts/ci-selection.test.mjs"]
  ContractChecks --> FileSizePolicy["just file-size-check"]
```
**Sources:** [.github/workflows/ci.yml:1-162](), [scripts/test-release-ref-contract.sh:1-70](), [scripts/ci-selection.test.mjs](), [TESTING.md:1-8]().

---

# Page: Benchmarking & Testing

# Benchmarking & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/buzz-dataset/README.md](benchmarks/buzz-dataset/README.md)
- [benchmarks/harbor-buzz-orchestra/README.md](benchmarks/harbor-buzz-orchestra/README.md)
- [benchmarks/harbor-buzz-orchestra/scripts/run_leaderboard.py](benchmarks/harbor-buzz-orchestra/scripts/run_leaderboard.py)
- [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/__init__.py](benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/__init__.py)
- [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/agent.py](benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/agent.py)
- [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py](benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py)
- [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/task_fixtures.py](benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/task_fixtures.py)
- [benchmarks/harbor-buzz-orchestra/testbed/src/harbor_buzz_testbed/buzz_cli.py](benchmarks/harbor-buzz-orchestra/testbed/src/harbor_buzz_testbed/buzz_cli.py)
- [benchmarks/harbor-buzz-orchestra/testbed/src/harbor_buzz_testbed/provisioner.py](benchmarks/harbor-buzz-orchestra/testbed/src/harbor_buzz_testbed/provisioner.py)
- [benchmarks/harbor-buzz-orchestra/testbed/tests/test_benchmark.py](benchmarks/harbor-buzz-orchestra/testbed/tests/test_benchmark.py)
- [benchmarks/harbor-buzz-orchestra/testbed/tests/test_keys.py](benchmarks/harbor-buzz-orchestra/testbed/tests/test_keys.py)
- [benchmarks/harbor-buzz-orchestra/testbed/tests/test_provisioner_live.py](benchmarks/harbor-buzz-orchestra/testbed/tests/test_provisioner_live.py)
- [benchmarks/harbor-buzz-orchestra/testbed/tests/test_provisioner_unit.py](benchmarks/harbor-buzz-orchestra/testbed/tests/test_provisioner_unit.py)
- [benchmarks/harbor-buzz-orchestra/tests/test_agent.py](benchmarks/harbor-buzz-orchestra/tests/test_agent.py)
- [benchmarks/harbor-buzz-orchestra/tests/test_container_runtime.py](benchmarks/harbor-buzz-orchestra/tests/test_container_runtime.py)
- [benchmarks/harbor-buzz-orchestra/tests/test_expanded_buzz_native_verifiers.py](benchmarks/harbor-buzz-orchestra/tests/test_expanded_buzz_native_verifiers.py)
- [benchmarks/harbor-buzz-orchestra/tests/test_manifest.py](benchmarks/harbor-buzz-orchestra/tests/test_manifest.py)
- [desktop/playwright.config.ts](desktop/playwright.config.ts)
- [desktop/scripts/check-file-sizes.mjs](desktop/scripts/check-file-sizes.mjs)
- [desktop/src-tauri/src/commands/agent_discovery.rs](desktop/src-tauri/src/commands/agent_discovery.rs)
- [desktop/src-tauri/src/commands/agent_models.rs](desktop/src-tauri/src/commands/agent_models.rs)
- [desktop/src-tauri/src/commands/agents.rs](desktop/src-tauri/src/commands/agents.rs)
- [desktop/src-tauri/src/lib.rs](desktop/src-tauri/src/lib.rs)
- [desktop/src-tauri/src/managed_agents/discovery.rs](desktop/src-tauri/src/managed_agents/discovery.rs)
- [desktop/src-tauri/src/managed_agents/restore.rs](desktop/src-tauri/src/managed_agents/restore.rs)
- [desktop/src-tauri/src/managed_agents/runtime.rs](desktop/src-tauri/src/managed_agents/runtime.rs)
- [desktop/src-tauri/src/managed_agents/runtime/tests.rs](desktop/src-tauri/src/managed_agents/runtime/tests.rs)
- [desktop/src-tauri/src/managed_agents/types.rs](desktop/src-tauri/src/managed_agents/types.rs)
- [desktop/src/app/AppShell.tsx](desktop/src/app/AppShell.tsx)
- [desktop/src/features/channels/ui/ChannelScreenHeader.tsx](desktop/src/features/channels/ui/ChannelScreenHeader.tsx)
- [desktop/src/features/chat/ui/ChatHeader.tsx](desktop/src/features/chat/ui/ChatHeader.tsx)
- [desktop/src/features/sidebar/ui/AppSidebar.tsx](desktop/src/features/sidebar/ui/AppSidebar.tsx)
- [desktop/src/features/sidebar/ui/CustomChannelSection.tsx](desktop/src/features/sidebar/ui/CustomChannelSection.tsx)
- [desktop/src/features/sidebar/ui/SidebarSection.tsx](desktop/src/features/sidebar/ui/SidebarSection.tsx)
- [desktop/src/shared/api/tauri.ts](desktop/src/shared/api/tauri.ts)
- [desktop/src/shared/api/types.ts](desktop/src/shared/api/types.ts)
- [desktop/src/testing/e2eBridge.ts](desktop/src/testing/e2eBridge.ts)
- [desktop/tests/helpers/bridge.ts](desktop/tests/helpers/bridge.ts)

</details>



The Buzz codebase employs a multi-layered testing strategy designed to ensure the reliability of its Nostr-based event system, the performance of the `buzz-relay`, and the accuracy of AI agents. This strategy spans from isolated unit tests to complex multi-agent benchmarking frameworks.

For details on the test pyramid, MockBridge patterns, and CI infrastructure, see [Testing Strategy & E2E Infrastructure](#9.1). For details on manifest formats, container networks, and benchmark provisioners, see [Harbor Buzz Orchestra Benchmarking](#9.2).

---

## Testing Strategy Overview

Buzz follows a standard test pyramid, moving from fast, infrastructure-free unit tests to comprehensive end-to-end (E2E) suites. The testing infrastructure is managed primarily through `just` commands and Docker-backed services.

| Tier | Tooling | Scope | Command |
| :--- | :--- | :--- | :--- |
| **Unit** | `cargo nextest`, `vitest` | Logic, event parsing, filter matching | `just test-unit` |
| **Integration** | `buzz-test-client`, Postgres, Redis | Relay event pipeline, DB persistence, Auth | `just test` |
| **E2E (Desktop)** | Playwright, `e2eBridge.ts` | Tauri UI, IPC bridge, MockBridge pattern | `just desktop-tauri-test` |
| **Benchmarking** | Harbor Buzz Orchestra | Agent performance, team coordination, latency | `just benchmark` |

The Desktop application utilizes a sophisticated `e2eBridge` [desktop/src/testing/e2eBridge.ts:211-217]() to simulate Tauri IPC commands and seed the UI with mock identities [desktop/tests/helpers/bridge.ts:6-37](), managed agents [desktop/src/testing/e2eBridge.ts:110-138](), and personas [desktop/src/testing/e2eBridge.ts:159-176]().

### Natural Language to Code Mapping: Testing

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        A["Unit Testing"]
        B["Integration Testing"]
        C["E2E UI Testing"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        A1["just_test-unit"]
        A2["cargo_nextest"]
        B1["buzz-test-client"]
        C1["e2eBridge.ts"]
        C2["mockIPC"]
        C3["mockWindows"]
        C4["installMockBridge"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    C --> C1
    C1 --> C2
    C1 --> C3
    C1 --> C4
```
**Sources:** [desktop/src/testing/e2eBridge.ts:1-11](), [desktop/playwright.config.ts:4-21](), [desktop/tests/helpers/bridge.ts:39-45]()

---

## Harbor Buzz Orchestra Benchmarking

The **Harbor Buzz Orchestra** is a specialized benchmarking framework used to evaluate the performance of AI agents within the Buzz ecosystem. Unlike standard tests, benchmarks focus on the quality of agent interactions, response latency, and the ability of "teams" to solve complex tasks defined in manifests.

### Key Components
*   **`BuzzOrchestraAgent`**: A specialized adapter that allows the benchmarking harness to drive agents through the standard `buzz-acp` (Agent Control Protocol).
*   **Team Rosters**: Manifest-defined groups of agents that are provisioned into a temporary testbed to perform collaborative tasks.
*   **Relay Forwarder**: Manages container networking to ensure agents, the benchmark runner, and the relay can communicate across Docker boundaries.
*   **Leaderboard**: A system for submitting and tracking performance metrics across different LLM providers and agent versions.

For details on manifest formats and the provisioner, see [Harbor Buzz Orchestra Benchmarking](#9.2).

### Natural Language to Code Mapping: Benchmarking

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        BA["Agent Adapter"]
        BM["Benchmark Manifest"]
        BT["Testbed Provisioner"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        BA1["BuzzOrchestraAgent"]
        BM1["task.toml"]
        BT1["harbor_buzz_orchestra/container_runtime.py"]
        SC["sprig"]
    end

    BA --> BA1
    BM --> BM1
    BT --> BT1
    BA1 --> SC
```
**Sources:** [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:1-20](), [benchmarks/buzz-dataset/README.md](), [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/agent.py](), [benchmarks/harbor-buzz-orchestra/testbed/src/harbor_buzz_testbed/provisioner.py]()

---

## Continuous Integration & Quality Gates

Testing is enforced through automated workflows and local `just` recipes. The CI pipeline ensures code quality via linting, unit tests, and cross-platform build verification.

*   **Rust Validation**: The codebase utilizes strict recursion limits for complex Tauri command futures [desktop/src-tauri/src/lib.rs:1-1]() and manages stack sizes for heavy async chains like `mesh-llm` [desktop/src-tauri/src/lib.rs:100-124]().
*   **Desktop Build**: Validates the Tauri application build and runs Playwright tests categorized into specific specs [desktop/playwright.config.ts:18-169]().
*   **Managed Agent Lifecycle**: Rust-side tests verify process management, including orphaned process sweeping [desktop/src-tauri/src/managed_agents/runtime.rs:91-94]() and PID verification via `process_is_running` [desktop/src-tauri/src/managed_agents/runtime.rs:83-86]().
*   **File Size Ratcheting**: A custom script `check-file-sizes.mjs` enforces a strict file-size policy to prevent technical debt in core directories [desktop/scripts/check-file-sizes.mjs:5-14]().

### Test Projects
Playwright tests are split into specific feature specs to optimize CI feedback loops [desktop/playwright.config.ts:18-169]():
1.  **Smoke**: Covers core UI functionality, identity management, and basic messaging [desktop/playwright.config.ts:22-43]().
2.  **Agent Logic**: Covers agent readiness, error states, and lifecycle feedback [desktop/playwright.config.ts:65-67](), [desktop/playwright.config.ts:159-161]().

**Sources:** [desktop/playwright.config.ts:1-169](), [desktop/scripts/check-file-sizes.mjs:1-21](), [desktop/src-tauri/src/lib.rs:1-174](), [desktop/src-tauri/src/managed_agents/runtime.rs:77-94]()

---

## Child Pages
*   [Testing Strategy & E2E Infrastructure](#9.1)
*   [Harbor Buzz Orchestra Benchmarking](#9.2)

---

# Page: Testing Strategy & E2E Infrastructure

# Testing Strategy & E2E Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_ci-relay.yml](.github/workflows/_ci-relay.yml)
- [NOSTR.md](NOSTR.md)
- [crates/buzz-core/src/channel.rs](crates/buzz-core/src/channel.rs)
- [crates/buzz-core/src/filter.rs](crates/buzz-core/src/filter.rs)
- [crates/buzz-core/src/kind.rs](crates/buzz-core/src/kind.rs)
- [crates/buzz-db/src/store/channel.rs](crates/buzz-db/src/store/channel.rs)
- [crates/buzz-db/src/store/channel_members.rs](crates/buzz-db/src/store/channel_members.rs)
- [crates/buzz-db/src/store/user.rs](crates/buzz-db/src/store/user.rs)
- [crates/buzz-relay/src/api/bridge.rs](crates/buzz-relay/src/api/bridge.rs)
- [crates/buzz-relay/src/handlers/channel_authz.rs](crates/buzz-relay/src/handlers/channel_authz.rs)
- [crates/buzz-relay/src/handlers/count.rs](crates/buzz-relay/src/handlers/count.rs)
- [crates/buzz-relay/src/handlers/event.rs](crates/buzz-relay/src/handlers/event.rs)
- [crates/buzz-relay/src/handlers/group_state_postgres_tests.rs](crates/buzz-relay/src/handlers/group_state_postgres_tests.rs)
- [crates/buzz-relay/src/handlers/ingest.rs](crates/buzz-relay/src/handlers/ingest.rs)
- [crates/buzz-relay/src/handlers/mod.rs](crates/buzz-relay/src/handlers/mod.rs)
- [crates/buzz-relay/src/handlers/put_user_postgres_tests.rs](crates/buzz-relay/src/handlers/put_user_postgres_tests.rs)
- [crates/buzz-relay/src/handlers/req.rs](crates/buzz-relay/src/handlers/req.rs)
- [crates/buzz-relay/src/handlers/side_effects.rs](crates/buzz-relay/src/handlers/side_effects.rs)
- [crates/buzz-relay/src/handlers/system_channel_postgres_tests.rs](crates/buzz-relay/src/handlers/system_channel_postgres_tests.rs)
- [crates/buzz-relay/src/handlers/system_channels.rs](crates/buzz-relay/src/handlers/system_channels.rs)
- [crates/buzz-test-client/tests/e2e_relay.rs](crates/buzz-test-client/tests/e2e_relay.rs)
- [desktop/playwright.config.ts](desktop/playwright.config.ts)
- [desktop/scripts/check-file-sizes.mjs](desktop/scripts/check-file-sizes.mjs)
- [desktop/src-tauri/src/commands/agent_discovery.rs](desktop/src-tauri/src/commands/agent_discovery.rs)
- [desktop/src-tauri/src/commands/agent_models.rs](desktop/src-tauri/src/commands/agent_models.rs)
- [desktop/src-tauri/src/commands/agents.rs](desktop/src-tauri/src/commands/agents.rs)
- [desktop/src-tauri/src/lib.rs](desktop/src-tauri/src/lib.rs)
- [desktop/src-tauri/src/managed_agents/discovery.rs](desktop/src-tauri/src/managed_agents/discovery.rs)
- [desktop/src-tauri/src/managed_agents/restore.rs](desktop/src-tauri/src/managed_agents/restore.rs)
- [desktop/src-tauri/src/managed_agents/runtime.rs](desktop/src-tauri/src/managed_agents/runtime.rs)
- [desktop/src-tauri/src/managed_agents/runtime/tests.rs](desktop/src-tauri/src/managed_agents/runtime/tests.rs)
- [desktop/src-tauri/src/managed_agents/types.rs](desktop/src-tauri/src/managed_agents/types.rs)
- [desktop/src/app/AppShell.tsx](desktop/src/app/AppShell.tsx)
- [desktop/src/app/routes/index.tsx](desktop/src/app/routes/index.tsx)
- [desktop/src/features/channels/ui/ChannelScreenHeader.tsx](desktop/src/features/channels/ui/ChannelScreenHeader.tsx)
- [desktop/src/features/chat/ui/ChatHeader.tsx](desktop/src/features/chat/ui/ChatHeader.tsx)
- [desktop/src/features/home/focusRefetchPolicy.test.mjs](desktop/src/features/home/focusRefetchPolicy.test.mjs)
- [desktop/src/features/home/hooks.ts](desktop/src/features/home/hooks.ts)
- [desktop/src/features/home/lib/inbox.ts](desktop/src/features/home/lib/inbox.ts)
- [desktop/src/features/home/lib/inboxViewHelpers.ts](desktop/src/features/home/lib/inboxViewHelpers.ts)
- [desktop/src/features/home/ui/HomeScreen.tsx](desktop/src/features/home/ui/HomeScreen.tsx)
- [desktop/src/features/home/ui/HomeView.tsx](desktop/src/features/home/ui/HomeView.tsx)
- [desktop/src/features/home/ui/InboxDetailPane.tsx](desktop/src/features/home/ui/InboxDetailPane.tsx)
- [desktop/src/features/home/ui/InboxListPane.tsx](desktop/src/features/home/ui/InboxListPane.tsx)
- [desktop/src/features/home/ui/InboxMessageRow.tsx](desktop/src/features/home/ui/InboxMessageRow.tsx)
- [desktop/src/features/home/useHomeInboxContextMessages.ts](desktop/src/features/home/useHomeInboxContextMessages.ts)
- [desktop/src/features/home/useInboxEditMessage.ts](desktop/src/features/home/useInboxEditMessage.ts)
- [desktop/src/features/home/useInboxThreadContext.ts](desktop/src/features/home/useInboxThreadContext.ts)
- [desktop/src/features/messages/lib/dateFormatters.test.mjs](desktop/src/features/messages/lib/dateFormatters.test.mjs)
- [desktop/src/features/messages/lib/dateFormatters.ts](desktop/src/features/messages/lib/dateFormatters.ts)
- [desktop/src/features/messages/lib/membershipGroupPayload.ts](desktop/src/features/messages/lib/membershipGroupPayload.ts)
- [desktop/src/features/messages/ui/MessageAgentOwner.tsx](desktop/src/features/messages/ui/MessageAgentOwner.tsx)
- [desktop/src/features/messages/ui/MessageTimestamp.tsx](desktop/src/features/messages/ui/MessageTimestamp.tsx)
- [desktop/src/features/sidebar/ui/AppSidebar.tsx](desktop/src/features/sidebar/ui/AppSidebar.tsx)
- [desktop/src/features/sidebar/ui/CustomChannelSection.tsx](desktop/src/features/sidebar/ui/CustomChannelSection.tsx)
- [desktop/src/features/sidebar/ui/SidebarSection.tsx](desktop/src/features/sidebar/ui/SidebarSection.tsx)
- [desktop/src/shared/api/tauri.ts](desktop/src/shared/api/tauri.ts)
- [desktop/src/shared/api/types.ts](desktop/src/shared/api/types.ts)
- [desktop/src/testing/e2eBridge.ts](desktop/src/testing/e2eBridge.ts)
- [desktop/tests/e2e/inbox-edit.spec.ts](desktop/tests/e2e/inbox-edit.spec.ts)
- [desktop/tests/e2e/integration.spec.ts](desktop/tests/e2e/integration.spec.ts)
- [desktop/tests/e2e/smoke.spec.ts](desktop/tests/e2e/smoke.spec.ts)
- [desktop/tests/e2e/stream.spec.ts](desktop/tests/e2e/stream.spec.ts)
- [desktop/tests/helpers/bridge.ts](desktop/tests/helpers/bridge.ts)
- [docs/nips/NIP-CL.md](docs/nips/NIP-CL.md)

</details>



Buzz employs a multi-tiered testing strategy designed to validate the protocol-level correctness of the relay server, the UI/UX flows of the desktop application, and the complex lifecycle management of local agents. The infrastructure ranges from standard unit tests to a sophisticated Playwright-based E2E environment that mocks the Tauri IPC layer to simulate various backend states.

## Test Pyramid Overview

The testing hierarchy is divided into three primary levels, each targeting a specific layer of the stack.

| Level | Crate/Tool | Scope |
| :--- | :--- | :--- |
| **Unit Tests** | `cargo nextest` | Logic within individual crates (e.g., event validation, schema migrations, path resolution). |
| **Integration** | `buzz-test-client` | Real-world interaction between a Rust client and a live `buzz-relay` backed by Postgres, Redis, and Minio. |
| **E2E (Desktop)** | Playwright | Full UI testing of the React frontend using a mocked Tauri bridge (`e2eBridge.ts`). |

### 1. Unit Testing
Unit tests are executed via `just test-unit`. These tests cover critical backend logic such as:
*   **Model Tests:** Validating data structures and internal state transitions [desktop/src-tauri/src/lib.rs:31-31]().
*   **Process Management:** Identifying and sweeping orphan agent processes based on binary name fragments like `buzz-acp` or `goose` [desktop/src-tauri/src/managed_agents/runtime.rs:88-94]().
*   **Event Conversion:** Validating the transformation between Nostr events and internal Buzz types [desktop/src-tauri/src/lib.rs:37-37]().

### 2. Relay Integration Testing
The `buzz-test-client` crate provides a test harness for the relay. These tests require a running infrastructure (Postgres, Redis, and Minio via Docker) and validate:
*   **Relay Connectivity:** Testing the ability to establish and maintain WebSocket connections to the relay [desktop/playwright.config.ts:98-98]().
*   **Relay Restart Resilience:** Ensuring the client correctly handles relay restarts and auto-heals connections [desktop/playwright.config.ts:90-91]().
*   **State Parity:** Ensuring complex event hierarchies are correctly synchronized.

### 3. Playwright E2E Infrastructure
The desktop application uses Playwright for E2E testing [desktop/playwright.config.ts:1-4](). Because the app runs as a Tauri application, the E2E suite runs against a web-build of the frontend, mocking the Tauri IPC calls to simulate the Rust backend [desktop/src/testing/e2eBridge.ts:7-8]().

Sources: [desktop/playwright.config.ts:1-169](), [desktop/src/testing/e2eBridge.ts:7-8](), [desktop/src-tauri/src/lib.rs:31-37](), [desktop/src-tauri/src/managed_agents/runtime.rs:88-94]().

---

## The MockBridge / e2eBridge Pattern

To test the frontend without requiring a compiled Rust binary for every CI run, Buzz uses a sophisticated mocking layer defined in `desktop/src/testing/e2eBridge.ts` [desktop/src/testing/e2eBridge.ts:1-34](). This allows tests to "seed" the state of the backend (agents, personas, communities) and intercept WebSocket traffic.

### Implementation Detail: `mockIPC`
The infrastructure uses `mockIPC` and `mockWindows` from `@tauri-apps/api/mocks` to intercept calls to the Rust backend and simulate window behavior [desktop/src/testing/e2eBridge.ts:8-8]().

Title: "E2E Bridge IPC Interception Architecture"
```mermaid
graph TD
    subgraph "Playwright Test Runner"
        TestSpec["spec.ts"] -- "1. Seeds Config" --> E2eConfig["E2eConfig"]
    end

    subgraph "Tauri Frontend Mock Layer"
        MockIPC["mockIPC"] -- "2. Intercepts" --> TauriInvoke["tauriInvoke('get_managed_agents')"]
        TauriInvoke -- "3. Invokes" --> E2eBridge["desktop/src/testing/e2eBridge.ts"]
        E2eBridge -- "4. Returns Seeded Data" --> TauriInvoke
    end
    
    E2eConfig -- "Configures" --> E2eBridge
```

### Key Mocking Capabilities
*   **Agent Lifecycle:** Simulates agent startup, exit codes, and error states using `MockManagedAgentSeed` [desktop/src/testing/e2eBridge.ts:116-138]().
*   **Identity Management:** Mocks the existence of NSEC keys or simulates identity states via `TestIdentity` [desktop/src/testing/e2eBridge.ts:104-108]().
*   **Relay Simulation:** Intercepts WebSocket sends and provides `MockRelayAgentSeed` to simulate presence and activity [desktop/src/testing/e2eBridge.ts:146-158]().
*   **Custom Harnesses:** Supports merging and managing custom agent harnesses through `mergeMockCustomHarnesses` [desktop/src/testing/e2eBridge.ts:13-16]().

Sources: [desktop/src/testing/e2eBridge.ts:1-217](), [desktop/tests/helpers/bridge.ts:1-200]().

---

## Lint and File Size Guard Infrastructure

To prevent regressions in bundle size, module bloat, or anti-patterns, the codebase includes automated checks:

*   **File Size Policy:** Enforced via `desktop/scripts/check-file-sizes.mjs` and core size check logic `scripts/check-file-sizes-core.mjs` [desktop/scripts/check-file-sizes.mjs:1-21](). This is triggered in CI via `just file-size-check`.
*   **Dead Token Reference Guard:** A dedicated CI step in `.github/workflows/_ci-relay.yml` scans client code to ensure deprecated API token patterns (`TokenScope`, `MintTokenResponse`, `hasApiToken`, etc.) do not reappear in desktop or mobile clients.

Sources: [desktop/scripts/check-file-sizes.mjs:1-21](), [.github/workflows/_ci-relay.yml]().

---

## CI Infrastructure & Playwright Sharding

Buzz uses GitHub Actions to run the full test suite across multiple projects and shards to maintain fast feedback loops.

### CI Environment Setup
The CI workflow provisions the following environment for tests:
1.  **Playwright Configuration:** Configured with a `smoke` project that runs key validation suites [desktop/playwright.config.ts:18-22]().
2.  **Web Server:** A local server serves the application on port `4173` [desktop/playwright.config.ts:12-13]().
3.  **Sharding:** Playwright tests are mapped against specific spec files to allow modular execution [desktop/playwright.config.ts:21-169]().

Title: "Playwright Smoke Project Sharding Layout"
```mermaid
graph TD
    subgraph "Playwright Configuration"
        Config["desktop/playwright.config.ts"] -- "defines project" --> SmokeProject["projects: [{ name: 'smoke' }]"]
    end

    subgraph "Spec Files"
        SmokeProject -- "matches" --> ChannelsSpec["channels.spec.ts"]
        SmokeProject -- "matches" --> MessagingSpec["messaging.spec.ts"]
        SmokeProject -- "matches" --> PerfSpec["cold-switch-longtask.perf.ts"]
        SmokeProject -- "matches" --> VirtualizationSpec["virtualization.spec.ts"]
    end
```

Sources: [desktop/playwright.config.ts:1-169](), [.github/workflows/_ci-relay.yml]().

---

## Performance & Relay Bus Scaling Harness

The test suite includes performance-specific specs to measure UI responsiveness under load, such as switching between channels with long timelines and validating virtualization layers:

*   **`cold-switch-longtask.perf.ts`**: Measures the "long task" duration when performing a cold switch to a large channel [desktop/playwright.config.ts:127-127]().
*   **`virtualization.spec.ts`**: Validates the performance of virtualized message timelines [desktop/playwright.config.ts:117-117]().
*   **`markdown-parse-cache.spec.ts`**: Verifies the effectiveness of the Markdown node cache during timeline rendering [desktop/playwright.config.ts:123-124]().

Sources: [desktop/playwright.config.ts:117-127]().

---

# Page: Harbor Buzz Orchestra Benchmarking

# Harbor Buzz Orchestra Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/buzz-dataset/README.md](benchmarks/buzz-dataset/README.md)
- [benchmarks/harbor-buzz-orchestra/README.md](benchmarks/harbor-buzz-orchestra/README.md)
- [benchmarks/harbor-buzz-orchestra/scripts/run_leaderboard.py](benchmarks/harbor-buzz-orchestra/scripts/run_leaderboard.py)
- [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/__init__.py](benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/__init__.py)
- [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/agent.py](benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/agent.py)
- [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py](benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py)
- [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/task_fixtures.py](benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/task_fixtures.py)
- [benchmarks/harbor-buzz-orchestra/testbed/src/harbor_buzz_testbed/buzz_cli.py](benchmarks/harbor-buzz-orchestra/testbed/src/harbor_buzz_testbed/buzz_cli.py)
- [benchmarks/harbor-buzz-orchestra/testbed/src/harbor_buzz_testbed/provisioner.py](benchmarks/harbor-buzz-orchestra/testbed/src/harbor_buzz_testbed/provisioner.py)
- [benchmarks/harbor-buzz-orchestra/testbed/tests/test_benchmark.py](benchmarks/harbor-buzz-orchestra/testbed/tests/test_benchmark.py)
- [benchmarks/harbor-buzz-orchestra/testbed/tests/test_keys.py](benchmarks/harbor-buzz-orchestra/testbed/tests/test_keys.py)
- [benchmarks/harbor-buzz-orchestra/testbed/tests/test_provisioner_live.py](benchmarks/harbor-buzz-orchestra/testbed/tests/test_provisioner_live.py)
- [benchmarks/harbor-buzz-orchestra/testbed/tests/test_provisioner_unit.py](benchmarks/harbor-buzz-orchestra/testbed/tests/test_provisioner_unit.py)
- [benchmarks/harbor-buzz-orchestra/tests/test_agent.py](benchmarks/harbor-buzz-orchestra/tests/test_agent.py)
- [benchmarks/harbor-buzz-orchestra/tests/test_container_runtime.py](benchmarks/harbor-buzz-orchestra/tests/test_container_runtime.py)
- [benchmarks/harbor-buzz-orchestra/tests/test_expanded_buzz_native_verifiers.py](benchmarks/harbor-buzz-orchestra/tests/test_expanded_buzz_native_verifiers.py)
- [benchmarks/harbor-buzz-orchestra/tests/test_manifest.py](benchmarks/harbor-buzz-orchestra/tests/test_manifest.py)

</details>



Harbor Buzz Orchestra is the automated benchmarking framework used to evaluate multi-agent performance and coordination within the Buzz ecosystem [benchmarks/harbor-buzz-orchestra/README.md:1-9](). It leverages the Agent Control Plane (ACP) protocol to orchestrate teams of agents across containerized environments, measuring their ability to solve complex tasks while interacting over Nostr relays [benchmarks/harbor-buzz-orchestra/README.md:3-9]().

## BuzzOrchestraAgent Adapter

The `BuzzOrchestraAgent` is a custom Harbor agent implementation that coordinates manifest-defined teams through a Buzz trial [benchmarks/harbor-buzz-orchestra/README.md:3-9](). It bridges the Harbor benchmark harness and the Buzz production stack without requiring any modifications or forks to Harbor itself [benchmarks/harbor-buzz-orchestra/README.md:3-9]().

### Key Lifecycle Implementation
*   **Provisioning**: The harness provisions distinct cryptographic identities and creates private communication channels via the trial provisioner [benchmarks/harbor-buzz-orchestra/README.md:60-63]().
*   **Binary Injection**: Linux static builds of `buzz-acp`, `buzz-agent`, and `buzz-dev-mcp` are uploaded to the task container directory structure (`REMOTE_BIN`) [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:39-43](), [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:96-99]().
*   **Execution**: `BuzzContainerRuntime.run()` spawns the process tree (`buzz-acp` → `buzz-agent` → `buzz-dev-mcp`) inside the container [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:3-9](), [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:129-176]().
*   **Observation**: The harness observes the relay channel until the orchestrator publishes a `DONE` event or the trial clock budget runs out [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:6-8]().

```mermaid
graph TD
    subgraph "Harbor_Harness_Space"
        BuzzOrchestraAgent["BuzzOrchestraAgent"] -->|"invokes run()"| BuzzContainerRuntime["BuzzContainerRuntime"]
        BuzzContainerRuntime -->|"calls _install_stack()"| REMOTE_BIN["REMOTE_BIN (/opt/buzz/bin)"]
    end

    subgraph "Task_Container_Space"
        REMOTE_BIN -->|"spawns process"| buzz_acp["buzz-acp"]
        buzz_acp -->|"spawns runner"| buzz_agent["buzz-agent"]
        buzz_agent -->|"spawns toolset"| buzz_dev_mcp["buzz-dev-mcp"]
        buzz_dev_mcp -->|"executes CLI"| buzz_cli["buzz CLI binary"]
    end

    subgraph "Container_Networking_Space"
        buzz_acp -->|"dials localhost:3600"| relay_forwarder["relay-forwarder"]
        relay_forwarder -->|"bridges stream"| Host_Relay["Host Relay Server"]
    end
```
Sources: [benchmarks/harbor-buzz-orchestra/README.md:3-9](), [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:39-50](), [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:87-105]()

## Team Rosters and Manifests

Benchmarks are governed by an `ExperimentManifest` defining the team roster [benchmarks/harbor-buzz-orchestra/README.md:13-34](). Each entry specifies an agent class count, role, endpoint mapping, generation parameters, and pinned prompt hashes [benchmarks/harbor-buzz-orchestra/README.md:13-34]().

### Configuration Parameters
*   **`roster`**: A list of objects specifying `id`, `kind` (orchestrator or worker), `role`, `count`, and `endpoint` [benchmarks/harbor-buzz-orchestra/README.md:19-34]().
*   **`thinking_effort`**: If a roster entry omits reasoning effort, `THINKING_EFFORT` (defaulting to `"medium"`) is explicitly injected by `BuzzContainerRuntime` to maintain comparable condition hashes [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:38]().
*   **`EndpointLaunchConfig`**: Maps manifest endpoint names to provider types and API key environment variables [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:70-78]().
*   **Prompt Pinning**: Manifests reference prompt file paths along with their expected `sha256` checksums, which are verified fail-closed during startup [benchmarks/harbor-buzz-orchestra/README.md:25](), [benchmarks/harbor-buzz-orchestra/tests/test_container_runtime.py:159-168]().

Sources: [benchmarks/harbor-buzz-orchestra/README.md:13-38](), [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:38-78](), [benchmarks/harbor-buzz-orchestra/tests/test_container_runtime.py:31-70]()

## Benchmark Execution, Relay Forwarder & Task Fixtures

Benchmark runs are initiated via the `just benchmark` command wrapper [benchmarks/harbor-buzz-orchestra/README.md:76-81](), which executes `scripts/benchmark.py` [benchmarks/harbor-buzz-orchestra/testbed/tests/test_benchmark.py:12-16]().

### The Relay Forwarder
Because the relay server validates host-header community bindings, containerized agents must target a canonical loopback address [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:45-50](). The `relay-forwarder` binary runs inside the task container and proxies TCP/WebSocket streams to the external host gateway [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:45-50]().

### Task Fixtures and Seeding
`BuzzTaskFixture` configures pre-execution relay state needed before agents receive prompts [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/task_fixtures.py:44-55]():
*   **`directory`**: A collection of `DirectoryEntry` objects (users and bots) seeded into the community directory [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/task_fixtures.py:9-16](), [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/task_fixtures.py:47]().
*   **`scripted_messages`**: `ScriptedMessage` items injected immediately after the task trigger event to simulate prior conversation history [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/task_fixtures.py:25-33]().
*   **`memory_seeds`**: `MemorySeed` key-value pairs seeded into the orchestrator's cold-memory store for explicit retrieval tasks [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/task_fixtures.py:36-41]().

### Evaluation Layers
The `buzz-dataset` categorizes tasks into two evaluation layers via `task.toml` configuration [benchmarks/buzz-dataset/README.md:26-34]():
1.  **Regression**: Deterministic product and prompt verification checks (defaulting to `k=1` trials) [benchmarks/buzz-dataset/README.md:32]().
2.  **Workflow**: Multi-step collaborative exercises testing coordination capabilities (defaulting to `k=3` trials) [benchmarks/buzz-dataset/README.md:33]().

```mermaid
sequenceDiagram
    participant script as "benchmark.py"
    participant runtime as "BuzzContainerRuntime"
    participant forwarder as "relay-forwarder"
    participant relay as "Host Relay Server"

    script->>runtime: run(manifest, trial)
    runtime->>runtime: _install_stack() to REMOTE_BIN
    runtime->>forwarder: _start_forwarder()
    runtime->>runtime: _seed_memories() via buzz CLI
    runtime->>relay: Publish ScriptedMessages
    runtime->>runtime: _launch_agent() (buzz-acp)
    forwarder-->>relay: Proxy Agent WebSocket traffic
    runtime->>runtime: Poll for TURN_ENDED_MARKERS
```
Sources: [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:129-176](), [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/task_fixtures.py:44-55](), [benchmarks/harbor-buzz-orchestra/testbed/tests/test_benchmark.py:12-16]()

## Results and Evidence

Once the agent process tree terminates, the runtime aggregates trial data for verification and leaderboard submission [benchmarks/harbor-buzz-orchestra/README.md:116-122]().

### Evidence Collection
For tasks with `requires_evidence = True`, the runtime exports a JSON relay state snapshot to `/logs/artifacts/buzz-evidence.json` [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:44](), [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/task_fixtures.py:52-55](). This file contains:
*   **`messages`**: All events published within the trial channel [benchmarks/harbor-buzz-orchestra/tests/test_expanded_buzz_native_verifiers.py:63]().
*   **`identities`**: Role-to-pubkey mappings [benchmarks/harbor-buzz-orchestra/tests/test_expanded_buzz_native_verifiers.py:57-60]().
*   **`directory`**: Final community directory participants [benchmarks/harbor-buzz-orchestra/tests/test_expanded_buzz_native_verifiers.py:61]().

Task verifiers execute against this evidence file rather than querying live databases, ensuring secure and reproducible scoring [benchmarks/harbor-buzz-orchestra/README.md:116-122](), [benchmarks/buzz-dataset/memory-retrieval/tests/verify.py:49-117](). If snapshot export fails, the trial fails explicitly as a harness error rather than a model zero-score [benchmarks/harbor-buzz-orchestra/README.md:120-123]().

Sources: [benchmarks/harbor-buzz-orchestra/README.md:116-128](), [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:25-56](), [benchmarks/buzz-dataset/memory-retrieval/tests/verify.py:49-117]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [VISION.md](VISION.md)
- [VISION_AGENT.md](VISION_AGENT.md)
- [VISION_MESH.md](VISION_MESH.md)
- [VISION_PROJECTS.md](VISION_PROJECTS.md)
- [VISION_SOVEREIGN.md](VISION_SOVEREIGN.md)
- [crates/buzz-auth/src/lib.rs](crates/buzz-auth/src/lib.rs)
- [crates/buzz-auth/src/nip_fi/assertion.rs](crates/buzz-auth/src/nip_fi/assertion.rs)
- [crates/buzz-auth/src/nip_fi/config.rs](crates/buzz-auth/src/nip_fi/config.rs)
- [crates/buzz-auth/src/nip_fi/jwks/mesh_tests.rs](crates/buzz-auth/src/nip_fi/jwks/mesh_tests.rs)
- [crates/buzz-auth/src/nip_fi/jwks/mod.rs](crates/buzz-auth/src/nip_fi/jwks/mod.rs)
- [crates/buzz-auth/src/nip_fi/jwks/tests.rs](crates/buzz-auth/src/nip_fi/jwks/tests.rs)
- [crates/buzz-auth/src/nip_fi/mod.rs](crates/buzz-auth/src/nip_fi/mod.rs)
- [crates/buzz-auth/src/nip_fi/startup/tests.rs](crates/buzz-auth/src/nip_fi/startup/tests.rs)
- [crates/buzz-auth/src/nip_fi/verifier.rs](crates/buzz-auth/src/nip_fi/verifier.rs)
- [crates/buzz-auth/src/nip_fi/verifier/tests.rs](crates/buzz-auth/src/nip_fi/verifier/tests.rs)
- [crates/buzz-auth/tests/mesh_jwks_proxy.rs](crates/buzz-auth/tests/mesh_jwks_proxy.rs)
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
- [crates/buzz-relay/src/nip_fi_config.rs](crates/buzz-relay/src/nip_fi_config.rs)
- [crates/buzz-test-client/tests/e2e_workflow_deletion.rs](crates/buzz-test-client/tests/e2e_workflow_deletion.rs)
- [desktop/src/features/workflows/ui/WorkflowDeleteDialog.tsx](desktop/src/features/workflows/ui/WorkflowDeleteDialog.tsx)
- [desktop/src/shared/constants/kinds.ts](desktop/src/shared/constants/kinds.ts)
- [docs/federated-identity-adapter.md](docs/federated-identity-adapter.md)
- [docs/multi-tenant-relay.md](docs/multi-tenant-relay.md)
- [docs/nips/NIP-FA.md](docs/nips/NIP-FA.md)
- [docs/nips/NIP-FI.md](docs/nips/NIP-FI.md)
- [docs/nips/NIP-MP.fixtures.json](docs/nips/NIP-MP.fixtures.json)
- [docs/nips/NIP-MP.fold-fixtures.json](docs/nips/NIP-MP.fold-fixtures.json)
- [docs/nips/NIP-MP.md](docs/nips/NIP-MP.md)
- [docs/operator-community-deletion.md](docs/operator-community-deletion.md)
- [docs/spec/.gitignore](docs/spec/.gitignore)

</details>





This glossary defines the technical terms, custom Nostr NIPs, protocol abbreviations, and domain concepts specific to the Buzz codebase. It serves as a comprehensive reference for onboarding engineers to understand how high-level architectural concepts map to implementation details across the relay, database, desktop, and agent subsystems.

Sources: [README.md:1-40](), [ARCHITECTURE.md:1-16]()

---

## Core Protocol Concepts (Nostr & NIPs)

Buzz is built on the **Nostr** (Notes and Other Stuff Transmitted by Relays) protocol. It utilizes several standard and custom NIPs (Nostr Implementation Possibilities) to achieve its functionality as a self-hostable workspace where humans and agents collaborate.

| Term | Definition | Code Reference |
|:---|:---|:---|
| **Event** | The fundamental data unit. All Buzz data (messages, reactions, workflows, code announcements) are signed JSON objects. | `nostr::Event` in [crates/buzz-db/src/store/event.rs:8-8]() |
| **Pubkey** | A 32-byte hex-encoded Schnorr public key used as a unique cryptographic identifier for users and agents. | `nostr::PublicKey` in [crates/buzz-relay/src/api/operator.rs:127-127]() |
| **NIP-01** | Base Nostr protocol specifying event structure, filters, and relay WebSocket communication. | `nostr` crate in [crates/buzz-db/src/store/event.rs:8-8]() |
| **NIP-29** | Relayed groups and permission management (underpins Buzz Communities and channels). | `KIND_NIP29_DELETE_EVENT` in [desktop/src/shared/constants/kinds.ts:7-7]() |
| **NIP-42** | Authentication via challenge-response. Required for authorized `REQ` and `EVENT` actions on the relay. | `NIP-42 auth` in [ARCHITECTURE.md:86-86]() |
| **NIP-FI** | Federated Identity Authorization: a stateless mechanism for authorizing Nostr keys using issuer-qualified identity assertions (JWTs). | [docs/nips/NIP-FI.md:1-131]() |
| **NIP-98** | HTTP Authentication using signed Nostr events passed in the HTTP `Authorization` header. | `authorize_operator_request` in [crates/buzz-relay/src/api/operator.rs:195-204]() |
| **NIP-MP** | Multi-Repository Projects (`kind:30621`): named, addressable groupings of NIP-34 repository announcements. | `KIND_PROJECT_ANNOUNCEMENT` in [desktop/src/shared/constants/kinds.ts:73-73]() |

### Buzz-Specific Event Kinds
Buzz defines custom event kinds to handle specialized workspace data, repository management, agent telemetry, and moderation.

| Kind | Name | Description | Code Reference |
|:---|:---|:---|:---|
| `1` | `KIND_TEXT_NOTE` | Standard Nostr text note fallback. | [desktop/src/shared/constants/kinds.ts:3-3]() |
| `5` | `KIND_DELETION` | NIP-09 event deletion marker. | [desktop/src/shared/constants/kinds.ts:1-1]() |
| `7` | `KIND_REACTION` | NIP-25 emoji reaction. | [desktop/src/shared/constants/kinds.ts:2-2]() |
| `9` | `KIND_STREAM_MESSAGE` | Primary chat message in a stream channel. | [desktop/src/shared/constants/kinds.ts:4-4]() |
| `9005` | `KIND_NIP29_DELETE_EVENT` | Buzz-native deletion marker that triggers relay soft-deletes and system notifications. | [desktop/src/shared/constants/kinds.ts:7-7]() |
| `30078` | `KIND_READ_STATE` | NIP-78 application-specific data (read state, channel sections, mutes, stars, theme). | [desktop/src/shared/constants/kinds.ts:48-54]() |
| `30175` | `KIND_PERSONA` | Persona definition snapshot for managed agents. | [desktop/src/shared/constants/kinds.ts:58-58]() |
| `30176` | `KIND_TEAM` | Team configuration snapshot. | [desktop/src/shared/constants/kinds.ts:59-59]() |
| `30177` | `KIND_MANAGED_AGENT` | Managed agent runtime definition snapshot. | [desktop/src/shared/constants/kinds.ts:60-60]() |
| `30350` | `KIND_PUSH_LEASE` | NIP-PL subscription for mobile push notification dispatch. | `KIND_PUSH_LEASE` in [crates/buzz-db/src/store/event.rs:12-12]() (indirectly via `buzz_core::kind`) |
| `30617` | `KIND_REPO_ANNOUNCEMENT` | NIP-34 repository announcement and metadata. | [desktop/src/shared/constants/kinds.ts:70-70]() |
| `30621` | `KIND_PROJECT_ANNOUNCEMENT` | NIP-MP multi-repository project container. | [desktop/src/shared/constants/kinds.ts:73-73]() |
| `40002` | `KIND_STREAM_MESSAGE_V2` | Rich content stream message. | [desktop/src/shared/constants/kinds.ts:19-19]() |
| `40099` | `KIND_SYSTEM_MESSAGE` | Relay-generated system notification (joins, leaves, deletions). | [desktop/src/shared/constants/kinds.ts:25-25]() |
| `24200` | `KIND_AGENT_OBSERVER_FRAME` | Real-time streaming of agent execution logs and thoughts. | [desktop/src/shared/constants/kinds.ts:67-67]() |

### Mapping: Protocol Concepts to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_EVENT[""Signed Workspace Message or Artifact""]
        NL_KIND[""Event Category / Switch""]
        NL_AUTH[""NIP-42 Proof of Possession""]
        NL_FED_ID[""Federated Identity (NIP-FI)""]
    end

    subgraph "CodeEntitySpace"
        CE_EVENT[""nostr::Event""]
        CE_KIND[""buzz_core::kind::KIND_STREAM_MESSAGE (9) / KIND_PROJECT_ANNOUNCEMENT (30621)""]
        CE_AUTH[""buzz_relay::handlers::ingest::verify_auth""]
        CE_NIP_FI_VERIFIER[""buzz_auth::nip_fi::verifier::verify_assertion""]

        NL_EVENT --> CE_EVENT
        NL_KIND --> CE_KIND
        NL_AUTH --> CE_AUTH
        NL_FED_ID --> CE_NIP_FI_VERIFIER

        CE_EVENT --"uses"--> CE_KIND
        CE_AUTH --"validates"--> CE_EVENT
        CE_NIP_FI_VERIFIER --"authenticates"--> CE_AUTH
    end
```
Sources: [desktop/src/shared/constants/kinds.ts:1-85](), [ARCHITECTURE.md:86-86](), [docs/nips/NIP-MP.md:1-10](), [docs/nips/NIP-FI.md:1-131](), [crates/buzz-db/src/store/event.rs:8-8](), [crates/buzz-relay/src/api/operator.rs:127-127]()

---

## Agent System Terms

The Agent system involves several layers of abstraction to manage LLM-backed entities securely and concurrently.

### ACP (Agent Control Protocol)
The communication harness wrapping LLM runtimes, providing a standardized interface via stdio using JSON-RPC 2.0.
*   **Implementation:** The `buzz-acp` crate manages protocol framing and process supervision.
*   **Client:** `AcpClient` handles subprocess initialization and asynchronous message dispatch.

### Agent Pool
Manages a collection of `AcpClient` concurrent session instances and dispatches prompt tasks.
*   **Implementation:** `AgentPool` in [crates/buzz-db/src/store/event.rs:12-12]() (indirectly via `buzz_core::kind::KIND_HUDDLE_STARTED`).
*   **Task Metadata:** Tracks in-flight turns and execution metrics using `TaskMeta`.

### Managed Agent
An agent process whose lifecycle (spawning, readiness checks, PID management, PGID signal propagation) is handled directly by the desktop backend.
*   **Record:** `ManagedAgentRecord` defines the persisted state.
*   **Runtime:** `ManagedAgentPairRuntime` tracks live process execution and workspace bindings.

### Persona Drift
A state where an active agent's configuration diverges from its source persona definition file (`.persona.md`).
*   **Implementation:** `persona_drift_state` evaluates whether an agent instance is `out_of_date` or `orphaned`.

### Mapping: Agent Concepts to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_AI[""The Autonomous AI Teammate""]
        NL_PROC[""Background Agent Process""]
        NL_THOUGHT[""Agent Log Stream & Inner Monologue""]
    end

    subgraph "CodeEntitySpace"
        CE_PERSONA[""KIND_PERSONA (30175) / .persona.md""]
        CE_AGENT[""ManagedAgentRecord & AcpClient""]
        CE_FRAME[""KIND_AGENT_OBSERVER_FRAME (24200)""]

        NL_AI --> CE_PERSONA
        NL_PROC --> CE_AGENT
        NL_THOUGHT --> CE_FRAME

        CE_PERSONA --"instantiates"--> CE_AGENT
        CE_AGENT --"emits"--> CE_FRAME
    end
```
Sources: [desktop/src/shared/constants/kinds.ts:58-67]()

---

## Relay & Database Terms

### Ingest Pipeline
The transport-neutral entry point for incoming events. Both WebSocket `["EVENT", ...]` messages and HTTP `POST /events` payloads converge into a unified validation and persistence pipeline.
*   **Logic:** The `EVENT pipeline` in the `buzz-relay` diagram represents this [ARCHITECTURE.md:86-86]().

### Community Scoping
A Buzz **community** represents the tenant boundary: one workspace, one authoritative URL domain, and an isolated world of channels, members, profiles, DMs, repositories, and search indexes.
*   **Reference:** `CommunityId` in [crates/buzz-db/src/store/event.rs:15-15](), and the `resolve_host` logic described in [ARCHITECTURE.md:9-15]().

### Database Partitioning
The primary `events` table in Postgres is partitioned by month based on `created_at` timestamps to ensure high-throughput query performance at scale.
*   **Implementation:** The `events` table is listed in `EXPECTED_SCOPED_TABLES` for deletion, implying its existence and management [crates/buzz-db/src/store/deletion.rs:90-90]().

### Replaceable Events
Events where only the latest version per composite key `(kind, pubkey, d-tag)` is stored. The database layer utilizes Postgres advisory locks to prevent race conditions during concurrent updates.
*   **Implementation:** `is_parameterized_replaceable` in [crates/buzz-db/src/store/event.rs:12-12]().

### Serving Write Guard
A durable, heartbeated lease acquired before performing external side effects (e.g., S3/Redis operations) to ensure that a community is not undergoing deletion. This prevents stale operations from continuing after a deletion has been initiated.
*   **Implementation:** `ServingWriteGuard` struct and its methods (`verify`, `protect`, `finish`) in [crates/buzz-deletion/src/lib.rs:61-172]().
*   **Acquisition:** `acquire_serving_write` in [crates/buzz-deletion/src/lib.rs:180-184]().
*   **Error Handling:** `is_lease_lost` and `acquisition_is_fenced` for checking lease status [crates/buzz-deletion/src/lib.rs:123-133]().

### Mapping: Relay System Components to Code Entities

```mermaid
graph LR
    subgraph "RelayIngest"
        H_ING[""buzz-relay::EVENT_pipeline""]
    end

    subgraph "StorageAndState"
        DB[""buzz-db::Postgres""]
        REDIS[""Redis_PubSub_Fanout""]
    end

    subgraph "DesktopBackend"
        TAURI[""Tauri_Rust_Backend""]
        SQLITE[""SQLite_Local_Cache""]
    end

    H_ING --"persists_to"--> DB
    H_ING --"notifies"--> REDIS
    TAURI --"syncs_from"--> H_ING
    TAURI --"caches_in"--> SQLITE
```
Sources: [ARCHITECTURE.md:86-106](), [crates/buzz-db/src/store/event.rs:1-136](), [crates/buzz-deletion/src/lib.rs:61-172]()

---

## UI & Desktop Terms

### AppShell
The root authenticated container component for the desktop application, coordinating sidebar navigation, active community binding, real-time huddles, and global keyboard shortcuts.
*   **Implementation:** `AppShell` in the desktop application.

### E2E Bridge
A test harness architecture enabling Playwright automation scripts to mock Tauri IPC commands, inject relay events, and inspect internal application state.
*   **Implementation:** `e2eBridge.ts` in the desktop application.

### Deferred Startup
An optimization strategy that defers the initialization of non-critical subsystems (such as background archive synchronization, agent discovery, and extension loading) until after the main UI frame is rendered and responsive.
*   **Hook:** `useDeferredStartup` in the desktop application.

### Huddle
Real-time audio/video collaboration system integrated directly into channels, managed via a Rust audio pipeline and WebSockets.
*   **Implementation:** `KIND_HUDDLE_STARTED` event [desktop/src/shared/constants/kinds.ts:40-40]().
*   **UI:** `HuddleContext` and related components.

Sources: [desktop/src/shared/constants/kinds.ts:40-40]()