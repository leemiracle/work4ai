<!-- source: DeepWiki mcp.deepwiki.com · repo block/buzz · page 2 Relay Server (buzz-relay) · fetched 2026-11-19 -->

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

