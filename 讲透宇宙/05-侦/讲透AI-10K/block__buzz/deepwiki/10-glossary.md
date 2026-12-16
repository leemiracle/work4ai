<!-- source: DeepWiki mcp.deepwiki.com · repo block/buzz · page 10 Glossary · fetched 2026-11-19 -->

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