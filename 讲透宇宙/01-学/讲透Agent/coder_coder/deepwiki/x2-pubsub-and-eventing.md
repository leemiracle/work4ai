<!-- source: DeepWiki mcp.deepwiki.com · repo coder/coder · extra page Pubsub and Eventing · fetched 2026-11-13 -->

# Pubsub and Eventing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/database/migrations/000369_nullable_conn_log_ip.down.sql](coderd/database/migrations/000369_nullable_conn_log_ip.down.sql)
- [coderd/database/migrations/000369_nullable_conn_log_ip.up.sql](coderd/database/migrations/000369_nullable_conn_log_ip.up.sql)
- [coderd/database/modelqueries.go](coderd/database/modelqueries.go)
- [coderd/httpapi/websocket.go](coderd/httpapi/websocket.go)
- [coderd/httpapi/websocket_internal_test.go](coderd/httpapi/websocket_internal_test.go)
- [coderd/httpmw/loggermw/logger.go](coderd/httpmw/loggermw/logger.go)
- [coderd/httpmw/loggermw/logger_full.go](coderd/httpmw/loggermw/logger_full.go)
- [coderd/httpmw/loggermw/logger_internal_test.go](coderd/httpmw/loggermw/logger_internal_test.go)
- [coderd/httpmw/loggermw/logger_slim.go](coderd/httpmw/loggermw/logger_slim.go)
- [coderd/searchquery/search.go](coderd/searchquery/search.go)
- [coderd/searchquery/search_test.go](coderd/searchquery/search_test.go)
- [coderd/tailnet.go](coderd/tailnet.go)
- [coderd/tailnet_internal_test.go](coderd/tailnet_internal_test.go)
- [coderd/tailnet_test.go](coderd/tailnet_test.go)
- [coderd/workspaceagents_internal_test.go](coderd/workspaceagents_internal_test.go)
- [coderd/workspaceapps/proxy.go](coderd/workspaceapps/proxy.go)
- [coderd/workspaceapps/proxy_internal_test.go](coderd/workspaceapps/proxy_internal_test.go)
- [coderd/workspaceapps/proxy_test.go](coderd/workspaceapps/proxy_test.go)
- [enterprise/audit/backends/slog_test.go](enterprise/audit/backends/slog_test.go)
- [enterprise/coderd/coderdenttest/proxytest.go](enterprise/coderd/coderdenttest/proxytest.go)
- [enterprise/coderd/workspaceproxy.go](enterprise/coderd/workspaceproxy.go)
- [enterprise/coderd/workspaceproxy_test.go](enterprise/coderd/workspaceproxy_test.go)
- [enterprise/replicasync/replicasync.go](enterprise/replicasync/replicasync.go)
- [enterprise/replicasync/replicasync_test.go](enterprise/replicasync/replicasync_test.go)
- [enterprise/wsproxy/tokenprovider.go](enterprise/wsproxy/tokenprovider.go)
- [enterprise/wsproxy/wsproxy.go](enterprise/wsproxy/wsproxy.go)
- [enterprise/wsproxy/wsproxy_test.go](enterprise/wsproxy/wsproxy_test.go)
- [enterprise/wsproxy/wsproxysdk/wsproxysdk.go](enterprise/wsproxy/wsproxysdk/wsproxysdk.go)
- [enterprise/wsproxy/wsproxysdk/wsproxysdk_test.go](enterprise/wsproxy/wsproxysdk/wsproxysdk_test.go)
- [httpmw/recover.go](httpmw/recover.go)
- [httpmw/recover_test.go](httpmw/recover_test.go)
- [testutil/fake_sink.go](testutil/fake_sink.go)
- [testutil/fake_sink_test.go](testutil/fake_sink_test.go)

</details>



## Purpose and scope

This page describes the codebase’s event-broadcasting paths: PostgreSQL `LISTEN`/`NOTIFY`, the NATS pubsub implementation, and enterprise replica synchronization. It also maps the Tailnet Coordinator’s pubsub integration to the code entities named in the existing implementation references. `coderd` accepts a `pubsub.Pubsub` dependency in its server options. [coderd/coderd.go:159-173]()

Sources: [coderd/coderd.go:159-173]()

---

## 1. PostgreSQL LISTEN/NOTIFY Pubsub Implementation

### 1.1 Overview

The PostgreSQL pubsub implementation uses PostgreSQL `LISTEN`/`NOTIFY` as its event transport. `PGPubsub` manages a PostgreSQL listener and subscriptions; notifications are placed into per-event `MsgQueue` instances for delivery to subscriber handlers. [coderd/database/pubsub/pubsub.go:72-238]()

Sources: [coderd/database/pubsub/pubsub.go:72-238]()

### 1.2 Architecture & Data Flow

The implementation’s flow is:

1. A PostgreSQL notification is received by `pq.Listener`.
2. `PGPubsub` routes the event and payload to the corresponding `MsgQueue`.
3. The queue delivers messages to subscribers asynchronously. [coderd/database/pubsub/pubsub.go:72-238]()

Latency measurement uses probe messages on unique channels. [coderd/database/pubsub/latency.go:1-103]()

Sources: [coderd/database/pubsub/pubsub.go:72-238](), [coderd/database/pubsub/latency.go:1-103]()

### 1.3 Key Components

| Component | Role |
|---|---|
| `PGPubsub` | Manages the PostgreSQL listener and subscriptions. [coderd/database/pubsub/pubsub.go:217-238]() |
| `MsgQueue` | Provides a fixed-size, concurrent-safe message queue; the buffer size is `BufferSize = 2048`. [coderd/database/pubsub/pubsub.go:72-185]() |
| Latency probe | Measures pubsub latency using probe messages on unique channels. [coderd/database/pubsub/latency.go:1-103]() |

Sources: [coderd/database/pubsub/pubsub.go:72-238](), [coderd/database/pubsub/latency.go:1-103]()

### 1.4 Data Flow Diagram: PostgreSQL Pubsub

```mermaid
flowchart TD
  Listener["pq.Listener"]
  PG["database.PGPubsub"]
  Queue["database.MsgQueue"]
  Handler["SubscriberCallback"]

  Listener -->|"notification"| PG
  PG -->|"enqueue event"| Queue
  Queue -->|"dispatch message"| Handler
```

Sources: [coderd/database/pubsub/pubsub.go:72-238]()

---

## 2. NATS-based Pubsub in `coderd/x/nats`

### 2.1 Overview

The NATS pubsub implementation lives in `coderd/x/nats`. Its `Pubsub` type manages NATS connections and subscriptions, and provides event publication and delivery to local subscribers. [coderd/x/nats/pubsub.go:1-169]()

Sources: [coderd/x/nats/pubsub.go:1-169]()

### 2.2 Architecture & Data Flow

A `Pubsub` instance uses a connection pool to communicate with NATS. Publishing selects a connection using `pickConn`, which hashes the subject. Local subscriptions are represented by `LocalSub`; local subscribers to the same subject share a `GroupSub` and its underlying `nats.Subscription`. Messages received from NATS are dispatched asynchronously to subscriber callbacks. [coderd/x/nats/pubsub.go:1-169]()

Sources: [coderd/x/nats/pubsub.go:1-169]()

### 2.3 Key Components

| Component | Role |
|---|---|
| `Options` | Configures the NATS server, connection pools, routing, TLS, and metrics. [coderd/x/nats/pubsub.go:82-163]() |
| `Pubsub` | Manages connections, subscriptions, and message dispatch. [coderd/x/nats/pubsub.go:1-169]() |
| `LocalSub` | Represents a local subscriber. [coderd/x/nats/pubsub.go:1-169]() |
| `GroupSub` | Shares the NATS subscription for local subscribers to the same subject. [coderd/x/nats/pubsub.go:1-169]() |
| `conn` | Abstracts NATS connection operations. [coderd/x/nats/pubsub.go:1-169]() |

Sources: [coderd/x/nats/pubsub.go:1-169]()

### 2.4 Data Flow Diagram: NATS Pubsub

```mermaid
flowchart LR
  Publisher["CoderApplication"]
  Pool["PubsubConnectionPool"]
  Server["NATSServer"]
  Group["GroupSub"]
  Local["LocalSub"]
  Callback["SubscriberCallback"]

  Publisher -->|"publish by subject"| Pool
  Pool -->|"publish"| Server
  Server -->|"deliver subject message"| Group
  Group -->|"dispatch"| Local
  Local -->|"invoke asynchronously"| Callback
```

Sources: [coderd/x/nats/pubsub.go:1-169]()

---

## 3. Replicasync: Replica Synchronization and Cross-Replica Event Propagation

### 3.1 Overview

The enterprise `replicasync` package coordinates replica state using the database and pubsub. Its `Manager` handles replica information and synchronization; the subsystem also performs liveness checks against peer relay network addresses. [enterprise/replicasync/replicasync.go:116-232]()

Sources: [enterprise/replicasync/replicasync.go:116-232]()

### 3.2 How It Works

At startup, a replica registers its metadata in the database. Replicas publish a `"replica"` event containing their ID, and subscribers respond by refreshing the replica list from the database through `syncReplicas`. Peer liveness is checked using HTTP `HEAD` requests to relay network addresses. [enterprise/replicasync/replicasync.go:1-232]()

Sources: [enterprise/replicasync/replicasync.go:1-232]()

### 3.3 Key Components

| Component | Role |
|---|---|
| `Manager` | Manages replica information, update and callback loops, and synchronized state. [enterprise/replicasync/replicasync.go:116-132]() |
| `New` | Initializes the manager, registers it in the database, and starts subscription loops. [enterprise/replicasync/replicasync.go:1-232]() |
| `syncReplicas` | Refreshes the replica list in response to replica events. [enterprise/replicasync/replicasync.go:1-232]() |

Sources: [enterprise/replicasync/replicasync.go:1-232]()

### 3.4 Data Flow Diagram: Replicasync Event Sync

```mermaid
sequenceDiagram
    participant Manager as "replicasync.Manager"
    participant Store as "database.Store"
    participant Pubsub as "PubsubBackend"
    participant Peers as "PeerReplicas"

    Manager->>Store: "register replica metadata"
    Manager->>Pubsub: "publish replica event with ID"
    Pubsub->>Manager: "deliver replica event"
    Manager->>Manager: "syncReplicas"
    Manager->>Peers: "HTTP HEAD liveness check"
```

Sources: [enterprise/replicasync/replicasync.go:1-232]()

### 3.5 Event-to-Code Mapping

The event name `"replica"` connects replica registration and event publication to the manager’s synchronization path. The database is the source for refreshed replica state, while pubsub signals that replicas should refresh. [enterprise/replicasync/replicasync.go:1-232]()

Sources: [enterprise/replicasync/replicasync.go:1-232]()

---

## 4. Tailnet Coordinator – Eventing Integration in Enterprise

### 4.1 Architecture Overview

The enterprise Tailnet Coordinator uses PostgreSQL pubsub to propagate peer and tunnel updates and heartbeat events across Coder instances. The coordinator’s eventing flow includes the `binder`, `tunneler`, and `handshaker` processing paths. [coderd/tailnet.go:94-99]()

Sources: [coderd/tailnet.go:94-99]()

### 4.2 Key Pubsub Roles in Coordinator

| Role | Code entity | Purpose |
|---|---|---|
| Pubsub backend | `pubsub.Pubsub` | Event-broker dependency. [coderd/tailnet.go:94-99]() |
| Publisher functions | `publishPeerUpdate`, `publishTunnelUpdate` | Emit peer and tunnel update events. [coderd/tailnet.go:94-99]() |
| Subscriber | `pgCoord.querier` | Receives pubsub events for node updates. [coderd/tailnet.go:94-99]() |
| Event processing loops | `binder`, `tunneler`, `handshaker` | Process state changes and database writes. [coderd/tailnet.go:94-99]() |

Sources: [coderd/tailnet.go:94-99]()

### 4.3 Data Flow Diagram: Tailnet Coordinator Eventing

```mermaid
flowchart LR
  Conn["ConnIO"]
  Binder["binder"]
  Tunneler["tunneler"]
  Store["database.Store"]
  Pubsub["pubsub.Pubsub"]
  Querier["pgCoord.querier"]

  Conn -->|"node update"| Binder
  Conn -->|"tunnel change"| Tunneler
  Binder -->|"write state"| Store
  Tunneler -->|"write state"| Store
  Store -->|"PostgreSQL notifications"| Pubsub
  Pubsub -->|"deliver update event"| Querier
  Querier -->|"propagate state"| Conn
```

Sources: [coderd/tailnet.go:94-99]()

---

## 5. Entity Mapping Diagrams

### 5.1 Pubsub Layer: Natural Language to Code Entities

This diagram maps the system-level concepts—PostgreSQL pubsub, NATS pubsub, replica synchronization, and the server’s pubsub dependency—to their code entities. `coderd.Options` includes a `Pubsub` field typed as `pubsub.Pubsub`. [coderd/coderd.go:159-173]()

```mermaid
flowchart LR
  subgraph "Pubsub and eventing"
    Interface["pubsub.Pubsub"]
    PG["database.PGPubsub"]
    NATS["coderd/x/nats.Pubsub"]
    Manager["replicasync.Manager"]
  end

  subgraph "Control plane"
    Options["coderd.Options.Pubsub"]
    Store["database.Store"]
  end

  PG -->|"implements"| Interface
  NATS -->|"implements"| Interface
  Options -->|"accepts dependency"| Interface
  Manager -->|"registers and refreshes replica state"| Store
  Manager -->|"publishes and subscribes"| Interface
```

Sources: [coderd/database/pubsub/pubsub.go:1-238](), [coderd/x/nats/pubsub.go:1-169](), [enterprise/replicasync/replicasync.go:1-232](), [coderd/coderd.go:159-173]()

### 5.2 Replica Event: Natural Language to Code Entities

This diagram maps the cross-replica event path to the manager, the `"replica"` event, the pubsub dependency, and the database refresh. [enterprise/replicasync/replicasync.go:1-232]()

```mermaid
sequenceDiagram
    participant ReplicaA as "replicasync.Manager"
    participant Broker as "pubsub.Pubsub"
    participant ReplicaB as "replicasync.Manager"
    participant Store as "database.Store"

    ReplicaA->>Store: "register replica metadata"
    ReplicaA->>Broker: "publish replica event"
    Broker->>ReplicaB: "deliver replica event"
    ReplicaB->>Store: "refresh replica list"
    ReplicaB->>ReplicaB: "syncReplicas"
```

Sources: [enterprise/replicasync/replicasync.go:1-232]()

---

