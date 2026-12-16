<!-- source: DeepWiki mcp.deepwiki.com · repo code-yeongyu/oh-my-openagent · page 11 Thread Gateway and Daemon · fetched 2026-11-19 -->

# Thread Gateway and Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/omo-thread.md](docs/reference/omo-thread.md)
- [packages/omo-senpi/src/components/thread/AGENTS.md](packages/omo-senpi/src/components/thread/AGENTS.md)
- [packages/omo-senpi/src/components/thread/component.test.ts](packages/omo-senpi/src/components/thread/component.test.ts)
- [packages/omo-senpi/src/components/thread/component.ts](packages/omo-senpi/src/components/thread/component.ts)
- [packages/omo-senpi/src/components/thread/contracts/params.ts](packages/omo-senpi/src/components/thread/contracts/params.ts)
- [packages/omo-senpi/src/components/thread/gateway/adapter.ts](packages/omo-senpi/src/components/thread/gateway/adapter.ts)
- [packages/omo-senpi/src/components/thread/gateway/answer-shape.ts](packages/omo-senpi/src/components/thread/gateway/answer-shape.ts)
- [packages/omo-senpi/src/components/thread/gateway/bindings.test.ts](packages/omo-senpi/src/components/thread/gateway/bindings.test.ts)
- [packages/omo-senpi/src/components/thread/gateway/bindings.ts](packages/omo-senpi/src/components/thread/gateway/bindings.ts)
- [packages/omo-senpi/src/components/thread/gateway/engine.test.ts](packages/omo-senpi/src/components/thread/gateway/engine.test.ts)
- [packages/omo-senpi/src/components/thread/gateway/engine.ts](packages/omo-senpi/src/components/thread/gateway/engine.ts)
- [packages/omo-senpi/src/components/thread/gateway/legacy-mailbox.ts](packages/omo-senpi/src/components/thread/gateway/legacy-mailbox.ts)
- [packages/omo-senpi/src/components/thread/gateway/provenance-config.ts](packages/omo-senpi/src/components/thread/gateway/provenance-config.ts)
- [packages/omo-senpi/src/components/thread/gateway/provenance-delivery.test.ts](packages/omo-senpi/src/components/thread/gateway/provenance-delivery.test.ts)
- [packages/omo-senpi/src/components/thread/gateway/provenance-record.ts](packages/omo-senpi/src/components/thread/gateway/provenance-record.ts)
- [packages/omo-senpi/src/components/thread/gateway/provenance-resolver.test.ts](packages/omo-senpi/src/components/thread/gateway/provenance-resolver.test.ts)
- [packages/omo-senpi/src/components/thread/gateway/provenance-resolver.ts](packages/omo-senpi/src/components/thread/gateway/provenance-resolver.ts)
- [packages/omo-senpi/src/components/thread/gateway/provenance-store.test.ts](packages/omo-senpi/src/components/thread/gateway/provenance-store.test.ts)
- [packages/omo-senpi/src/components/thread/gateway/provenance.test.ts](packages/omo-senpi/src/components/thread/gateway/provenance.test.ts)
- [packages/omo-senpi/src/components/thread/gateway/provenance.ts](packages/omo-senpi/src/components/thread/gateway/provenance.ts)
- [packages/omo-senpi/src/components/thread/gateway/receipt-write-failure.test.ts](packages/omo-senpi/src/components/thread/gateway/receipt-write-failure.test.ts)
- [packages/omo-senpi/src/components/thread/gateway/relay-answer-kinds.test.ts](packages/omo-senpi/src/components/thread/gateway/relay-answer-kinds.test.ts)
- [packages/omo-senpi/src/components/thread/gateway/relay.test.ts](packages/omo-senpi/src/components/thread/gateway/relay.test.ts)
- [packages/omo-senpi/src/components/thread/gateway/relay.ts](packages/omo-senpi/src/components/thread/gateway/relay.ts)
- [packages/omo-senpi/src/components/thread/gateway/schema.ts](packages/omo-senpi/src/components/thread/gateway/schema.ts)
- [packages/omo-senpi/src/components/thread/gateway/store-ops.ts](packages/omo-senpi/src/components/thread/gateway/store-ops.ts)
- [packages/omo-senpi/src/components/thread/gateway/store-relay-ops.ts](packages/omo-senpi/src/components/thread/gateway/store-relay-ops.ts)
- [packages/omo-senpi/src/components/thread/gateway/store-v4-worker.test.ts](packages/omo-senpi/src/components/thread/gateway/store-v4-worker.test.ts)
- [packages/omo-senpi/src/components/thread/gateway/store-v7-whatsapp.test.ts](packages/omo-senpi/src/components/thread/gateway/store-v7-whatsapp.test.ts)
- [packages/omo-senpi/src/components/thread/gateway/store-worker.ts](packages/omo-senpi/src/components/thread/gateway/store-worker.ts)
- [packages/omo-senpi/src/components/thread/gateway/store.test.ts](packages/omo-senpi/src/components/thread/gateway/store.test.ts)
- [packages/omo-senpi/src/components/thread/gateway/store.ts](packages/omo-senpi/src/components/thread/gateway/store.ts)
- [packages/omo-senpi/src/components/thread/gateway/testing/settled.ts](packages/omo-senpi/src/components/thread/gateway/testing/settled.ts)
- [packages/omo-senpi/src/components/thread/gateway/types.ts](packages/omo-senpi/src/components/thread/gateway/types.ts)
- [packages/omo-senpi/src/components/thread/gateway/worker-reply-matchers.test.ts](packages/omo-senpi/src/components/thread/gateway/worker-reply-matchers.test.ts)
- [packages/omo-senpi/src/components/thread/live-surface-answer.test.ts](packages/omo-senpi/src/components/thread/live-surface-answer.test.ts)
- [packages/omo-senpi/src/components/thread/sdk.ts](packages/omo-senpi/src/components/thread/sdk.ts)
- [packages/omo-senpi/src/components/thread/tools/gateway-services.ts](packages/omo-senpi/src/components/thread/tools/gateway-services.ts)
- [packages/omo-senpi/src/components/thread/tools/ports.ts](packages/omo-senpi/src/components/thread/tools/ports.ts)
- [packages/omo-senpi/src/components/thread/tools/relay-tools.ts](packages/omo-senpi/src/components/thread/tools/relay-tools.ts)
- [packages/omo-senpi/src/components/thread/ui-answer.ts](packages/omo-senpi/src/components/thread/ui-answer.ts)

</details>



## Purpose and scope

This page introduces how OmO sessions exchange messages, how external chat threads connect to sessions, and how the gateway relates to the `senpi` host. It is a parent overview: implementation and operational details are covered in [Gateway Store and Delivery Semantics](#11.1), [Thread Tools and Bindings](#11.2), and [omo daemon and Host Lifecycle](#11.3). [packages/omo-senpi/src/components/thread/AGENTS.md:3-5]() [docs/reference/omo-thread.md:1-10]()

Sources: [packages/omo-senpi/src/components/thread/AGENTS.md:3-5](), [docs/reference/omo-thread.md:1-10]()

## Overview of cross-session messaging

The thread gateway connects agent-callable tools, the `omo thread` CLI and SDK, running sessions, and external chat connectors. Sessions can be served by terminal (`tui`) endpoints or `rpc_host` endpoints; the gateway’s address-book layer combines live endpoint listings with session files on disk. [packages/omo-senpi/src/components/thread/AGENTS.md:3-5,14-16]() [docs/reference/omo-thread.md:1-10]()

The shared `GatewayStore` facade provides durable delivery, receipts, bindings, and outbox operations. A dedicated worker thread owns the SQLite connection and executes store requests, separating database work from the session loop. When no endpoint is live, a send can be queued for later delivery rather than requiring a running host. [packages/omo-senpi/src/components/thread/gateway/store.ts:95-117]() [packages/omo-senpi/src/components/thread/gateway/store-worker.ts:1-5]() [docs/reference/omo-thread.md:67-80]()

For store internals and delivery behavior, see [Gateway Store and Delivery Semantics](#11.1).

Sources: [packages/omo-senpi/src/components/thread/AGENTS.md:3-5,14-16](), [docs/reference/omo-thread.md:1-10,67-80](), [packages/omo-senpi/src/components/thread/gateway/store.ts:95-117](), [packages/omo-senpi/src/components/thread/gateway/store-worker.ts:1-5]()

### Message paths: concepts mapped to code

This diagram connects the user-facing idea of a cross-session message to the gateway entities that implement it. [packages/omo-senpi/src/components/thread/AGENTS.md:3-5]() [packages/omo-senpi/src/components/thread/gateway/store.ts:95-117]() [packages/omo-senpi/src/components/thread/gateway/store-worker.ts:1-5]()

**Cross-session message path**

```mermaid
flowchart LR
    Agent["Agent session"] -->|"thread tools"| Tools["registerThreadTools"]
    CLI["omo thread CLI"] -->|"shared operations"| Relay["GatewayRelay"]
    Tools -->|"calls"| Relay
    Relay -->|"uses"| Store["GatewayStore"]
    Store -->|"worker requests"| Worker["store-worker.ts"]
    Worker -->|"runs store operations"| Ops["store-ops.ts"]
    Worker -->|"SQLite connection"| DB["gateway.sqlite"]
```

Sources: [packages/omo-senpi/src/components/thread/AGENTS.md:3-5](), [packages/omo-senpi/src/components/thread/gateway/store.ts:95-117](), [packages/omo-senpi/src/components/thread/gateway/store-worker.ts:1-5](), [packages/omo-senpi/src/components/thread/gateway/store-ops.ts:1-14](), [packages/omo-senpi/src/components/thread/gateway/relay.ts:1-6](), [docs/reference/omo-thread.md:1-10]()

## Gateway store and delivery semantics

The SQLite gateway store is the durable coordination point for cross-session delivery and external relay state. Its API includes operations for enqueueing, claiming, reconciling, recording outcomes, and managing receipts; the worker serializes requests while owning the database connection. [packages/omo-senpi/src/components/thread/gateway/store.ts:95-117]() [packages/omo-senpi/src/components/thread/gateway/store-worker.ts:1-5,40-45,100-120]()

At a high level, the store connects delivery records with idempotency receipts, causal information, and wake markers. These mechanisms support reliable handoff between independent senders and session endpoints. For delivery states, transaction ordering, retries, ownership fencing, and retention behavior, see [Gateway Store and Delivery Semantics](#11.1). [packages/omo-senpi/src/components/thread/gateway/store-ops.ts:1-13,78-85]() [packages/omo-senpi/src/components/thread/gateway/schema.ts:10-71]()

Sources: [packages/omo-senpi/src/components/thread/gateway/store.ts:95-117](), [packages/omo-senpi/src/components/thread/gateway/store-worker.ts:1-5,40-45,100-120](), [packages/omo-senpi/src/components/thread/gateway/store-ops.ts:1-13,78-85](), [packages/omo-senpi/src/components/thread/gateway/schema.ts:10-71]()

## Thread tools and external bindings

The thread component assembles agent-callable tools over a `ThreadHost` port and the gateway store. Its tool surface covers peer-session operations and relay operations for external chat threads; the component documentation describes seventeen tools in total. [packages/omo-senpi/src/components/thread/AGENTS.md:3-5]()

The same relay operations are available outside an agent session through `omo thread`. The CLI does not start a host or create sessions: session lifecycle belongs to the host API. Connectors can bind an existing session to a platform thread, send inbound messages, and consume outbound events through the outbox. For tool contracts, binding behavior, reply tokens, and CLI/SDK usage, see [Thread Tools and Bindings](#11.2). [docs/reference/omo-thread.md:1-10,51-57]() [packages/omo-senpi/src/components/thread/gateway/relay.ts:1-6,23-46]()

Sources: [packages/omo-senpi/src/components/thread/AGENTS.md:3-5](), [docs/reference/omo-thread.md:1-10,51-57](), [packages/omo-senpi/src/components/thread/gateway/relay.ts:1-6,23-46]()

### External chat path: concepts mapped to code

This diagram relates an external chat connector’s message flow to the shared relay, store, and outbox entities. [docs/reference/omo-thread.md:1-10,35-48,82-84]() [packages/omo-senpi/src/components/thread/gateway/relay.ts:1-6,23-46]() [packages/omo-senpi/src/components/thread/gateway/store-relay-ops.ts:1-7,39-47]()

**Connector and relay path**

```mermaid
flowchart LR
    Connector["External chat connector"] -->|"inbound event"| Relay["GatewayRelay.inbound"]
    Relay -->|"bound session delivery"| Store["GatewayStore"]
    Store -->|"delivery"| Session["Session durable ID"]
    Session -->|"report or completion"| Relay
    Relay -->|"outbound event"| Outbox["outbox"]
    Outbox -->|"read and acknowledge"| Connector
    CLI["omo thread"] -->|"shared relay operations"| Relay
    Tools["thread_bind / thread_report / thread_answer"] -->|"session principal"| Relay
```

Sources: [docs/reference/omo-thread.md:1-10,35-48,82-84](), [packages/omo-senpi/src/components/thread/gateway/relay.ts:1-6,23-46](), [packages/omo-senpi/src/components/thread/gateway/store-relay-ops.ts:1-7,39-47]()

## omo daemon and host lifecycle

The thread gateway depends on the host infrastructure for live session operations. The thread component documentation locates host setup and lifecycle supervision in the `senpi` RPC-mode code; the thread CLI documentation makes the boundary explicit: `omo thread` operates on sessions and gateway data but does not start a host. [packages/omo-senpi/src/components/thread/AGENTS.md:3-5]() [docs/reference/omo-thread.md:8-10,51-57]()

When a session is offline, the gateway can still queue a send for delivery when the session runs again. When a connector needs a new session, it must use the host lifecycle API or launch OmO separately, then bind the new session’s durable ID. For daemon commands, adoption, address-book details, and diagnostics, see [omo daemon and Host Lifecycle](#11.3). [docs/reference/omo-thread.md:51-57,67-80]()

Sources: [packages/omo-senpi/src/components/thread/AGENTS.md:3-5](), [docs/reference/omo-thread.md:8-10,51-57,67-80]()

### Host and gateway boundary

The diagram summarizes the boundary between lifecycle ownership and messaging: the host serves live sessions, while `omo thread` and the agent tools use the gateway-facing operations. [packages/omo-senpi/src/components/thread/AGENTS.md:3-5]() [docs/reference/omo-thread.md:1-10,51-57]()

**Host lifecycle and gateway responsibilities**

```mermaid
flowchart LR
    Operator["Operator or connector"] -->|"host lifecycle API"| Host["senpi RPC host"]
    Host -->|"serves"| Sessions["tui / rpc_host sessions"]
    Tools["thread tools"] -->|"gateway operations"| Gateway["GatewayStore"]
    CLI["omo thread"] -->|"gateway operations; does not start host"| Gateway
    Gateway -->|"live endpoint operations"| Host
    Gateway -->|"offline delivery state"| Sessions
```

Sources: [packages/omo-senpi/src/components/thread/AGENTS.md:3-5](), [docs/reference/omo-thread.md:1-10,51-57,67-80]()

## Child pages

- [Gateway Store and Delivery Semantics](#11.1) — SQLite worker, delivery states, receipts, causal safeguards, retention, ownership, and lock behavior. [packages/omo-senpi/src/components/thread/gateway/store-worker.ts:1-5]() [packages/omo-senpi/src/components/thread/gateway/store.ts:95-117]()
- [Thread Tools and Bindings](#11.2) — Thread tools, external bindings, relay operations, outbox, reply tokens, and `omo thread` CLI/SDK. [packages/omo-senpi/src/components/thread/AGENTS.md:3-5]() [docs/reference/omo-thread.md:1-10,29-48]()
- [omo daemon and Host Lifecycle](#11.3) — Daemon/host lifecycle, session adoption, address book, session facts, and diagnostics. [packages/omo-senpi/src/components/thread/AGENTS.md:3-5,14-16]() [docs/reference/omo-thread.md:51-57]()

Sources: [packages/omo-senpi/src/components/thread/gateway/store-worker.ts:1-5](), [packages/omo-senpi/src/components/thread/gateway/store.ts:95-117](), [packages/omo-senpi/src/components/thread/AGENTS.md:3-5,14-16](), [docs/reference/omo-thread.md:1-10,29-57]()

---

