<!-- source: DeepWiki mcp.deepwiki.com · repo exo-explore/exo · page 6 Router and Messaging · fetched 2026-11-19 -->

# Router and Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [rust/exo_rs/exo_rs.pyi](rust/exo_rs/exo_rs.pyi)
- [rust/exo_rs/src/networking.rs](rust/exo_rs/src/networking.rs)
- [rust/networking/Cargo.toml](rust/networking/Cargo.toml)
- [rust/networking/src/discovery.rs](rust/networking/src/discovery.rs)
- [rust/networking/src/lib.rs](rust/networking/src/lib.rs)
- [rust/networking/src/membership.rs](rust/networking/src/membership.rs)
- [rust/networking/src/swarm.rs](rust/networking/src/swarm.rs)
- [src/exo/routing/membership.py](src/exo/routing/membership.py)
- [src/exo/routing/router.py](src/exo/routing/router.py)
- [src/exo/routing/tests/fake_networking.py](src/exo/routing/tests/fake_networking.py)
- [src/exo/shared/election.py](src/exo/shared/election.py)
- [src/exo/shared/tests/test_election.py](src/exo/shared/tests/test_election.py)
- [src/exo/shared/tests/test_election_heartbeat.py](src/exo/shared/tests/test_election_heartbeat.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the Router component and the topic-based messaging system that enables distributed communication across nodes in `exo`. The Router acts as a message bus built on a Rust-backed **Zenoh** implementation via `exo_rs`, providing publish/subscribe channels (topics) through which all cluster components communicate. 

This page summarizes the architecture of the networking layer, message distribution, event resequencing, and topology discovery. For in-depth technical details, refer to the child pages:
- For topics, publish policies, `ForwarderEvent`, and NACK recovery, see [Message Topics and ForwarderEvent](#6.1).
- For cluster topology, reachability, edges, and info gathering, see [Topology Discovery](#6.2).
- For the Rust networking layer (`swarm.rs`, `discovery.rs`, `membership.rs`), PyO3 bindings, and the wire protocol, see [Rust Networking Layer and Wire Protocol](#6.3).

Sources: `[src/exo/routing/router.py:37-140]()`, `[rust/networking/src/lib.rs:51-113]()`

---

## Router Architecture and Rust Bindings

The Router utilizes the **Zenoh** protocol for high-performance, decentralized peer-to-peer messaging. The core networking logic is implemented in Rust (`rust/networking`) and exposed to Python via PyO3 bindings (`rust/exo_rs`) [rust/exo_rs/src/networking.rs:24-32](). Each node runs a `Router` instance that manages a `NetworkingHandle` for communication [src/exo/routing/router.py:116-140]().

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NodeCluster["Distributed AI Node Cluster"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Router["Router [src/exo/routing/router.py]"]
        TopicRouter["TopicRouter [src/exo/routing/router.py]"]
        NH["NetworkingHandle [rust/exo_rs/src/networking.rs]"]
        Swarm["Swarm [rust/networking/src/swarm.rs]"]
        Discovery["Discovery [rust/networking/src/discovery.rs]"]
    end
    
    NodeCluster --> Router
    Router --> NH
    NH --> Swarm
    Swarm --> Discovery
    TopicRouter -.->|"manages"| Router
```
*(Title: Router Architecture and Code Mapping)*

**Router Initialization Steps**
1. **Handle Creation**: `NetworkingHandle.new(...)` initializes the Rust-backed Zenoh session `[src/exo/routing/router.py:130-139]()`.
2. **Topic Registration**: `router.register_topic(topic)` sets up a `TopicRouter` and subscribes to the underlying GossipSub topic `[src/exo/routing/router.py:151-161]`.
3. **Event Loop**: `router.run()` runs asynchronous loops via `TaskGroup` to dispatch inbound and outbound messages `[src/exo/routing/router.py:51-66]()`.

For details on the Rust swarm and wire protocol implementation, see [Rust Networking Layer and Wire Protocol](#6.3).

Sources: `[src/exo/routing/router.py:116-140]()`, `[rust/exo_rs/src/networking.rs:24-32]()`, `[rust/networking/src/lib.rs:51-113]()`

---

## Topic-Based Message Distribution

The system uses `TopicRouter` to manage distribution policies for different message categories [src/exo/routing/router.py:37-50](). It ensures that messages are either broadcast to the network or restricted locally based on active subscribers.

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Pub["Publisher"]
        Sub["Subscribers"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        S["Sender[T] [src/exo/utils/channels.py]"]
        TR["TopicRouter [src/exo/routing/router.py]"]
        NH["NetworkingHandle [rust/exo_rs/src/networking.rs]"]
        R["Receiver[T] [src/exo/utils/channels.py]"]
    end

    Pub --> S
    S --> TR
    TR -->|"_send_out"| NH
    NH --"Zenoh Pub/Sub"--> NH
    NH --> TR
    TR --> R
    R --> Sub
```
*(Title: Topic Distribution Data Flow)*

- **PublishPolicy.Minimal**: Sends to the network only if there are no local subscribers `[src/exo/routing/router.py:56-61]()`.
- **PublishPolicy.Always**: Always broadcasts messages across the network `[src/exo/routing/router.py:62-63]()`.

For full details on topic categories (`GLOBAL_EVENTS`, `LOCAL_EVENTS`, `STATE_SNAPSHOTS`, `COMMANDS`, etc.), serialization, and unreadable message handling, see [Message Topics and ForwarderEvent](#6.1).

Sources: `[src/exo/routing/router.py:37-114]()`, `[src/exo/routing/topics.py:27-28]()`

---

## EventRouter and Resequencing

To maintain a consistent event-sourced state across distributed nodes, events are wrapped in a `ForwarderEvent` containing origin metadata, sequence indices, and session identifiers `[src/exo/routing/event_router.py:42-58]()`. 

When gaps occur in the incoming stream of messages, the `EventRouter` uses an `OrderedBuffer` and NACK (Negative Acknowledgment) retries with exponential backoff to request missing log entries `[src/exo/routing/event_router.py:116-182]()`.

For details on resequencing logic and NACK handling, see [Message Topics and ForwarderEvent](#6.1).

Sources: `[src/exo/routing/event_router.py:42-182]`, `[src/exo/utils/event_buffer.py:20-54]()`

---

## Topology and Discovery

The Router underpins cluster topology tracking. It monitors peer discovery via UDP multicast (`rust/networking/src/discovery.rs`) and liveliness tokens (`rust/networking/src/swarm.rs`), translating low-level network states into high-level cluster membership views `[src/exo/routing/membership.py:1-13]()`.

For details on topology snapshots, socket vs. RDMA edges, cycle detection, and Thunderbolt bridge detection, see [Topology Discovery](#6.2).

Sources: `[rust/networking/src/discovery.rs:45-140]()`, `[rust/networking/src/swarm.rs:106-187]()`, `[src/exo/routing/membership.py:1-13]()`

---

## Child Pages

- [Message Topics and ForwarderEvent](#6.1) — Detailed documentation of gossipsub topics, publish policies, `TypedTopic`, `ForwarderEvent`, and `EventRouter` resequencing/NACK recovery.
- [Topology Discovery](#6.2) — Technical deep-dive into cluster topology graphs, socket/RDMA edges, cycle detection, Thunderbolt bridge detection, and info gathering.
- [Rust Networking Layer and Wire Protocol](#6.3) — In-depth coverage of `rust/networking` (`swarm.rs`, `discovery.rs`, `membership.rs`), `exo_rs` PyO3 bindings, and wire protocol compatibility checks.

---

