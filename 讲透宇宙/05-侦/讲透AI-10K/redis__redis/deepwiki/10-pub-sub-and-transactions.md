<!-- source: DeepWiki mcp.deepwiki.com · repo redis/redis · page 10 Pub/Sub and Transactions · fetched 2026-11-19 -->

# Pub/Sub and Transactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/multi.c](src/multi.c)
- [src/pubsub.c](src/pubsub.c)
- [tests/unit/multi.tcl](tests/unit/multi.tcl)

</details>



This section covers Redis's implementation of asynchronous messaging via the Pub/Sub paradigm and atomic execution of command sequences through Transactions. While Pub/Sub allows for decoupled communication between clients, Transactions ensure that a sequence of commands is executed as a single, isolated unit.

Sources: [src/multi.c:13-196](), [src/pubsub.c:19-29]()

## Pub/Sub Messaging

Redis Pub/Sub implements a messaging system where senders (publishers) do not programmatically target specific receivers (subscribers). Instead, published messages are characterized into channels, without knowledge of what (if any) subscribers there may be.

The implementation is centered around the `pubsubtype` abstraction [src/pubsub.c:21-29](), which unifies the logic for global channels and shard-level channels. Global subscriptions are managed via `server.pubsub_channels`, while shard-level subscriptions (optimized for Cluster mode) are managed via `server.pubsubshard_channels` [src/pubsub.c:25](). The system also supports pattern-based subscriptions via `PSUBSCRIBE` and keyspace notifications via `notify.c`.

### Messaging Architecture

The following diagram maps the logical Pub/Sub entities to their internal C structures and storage mechanisms, including the provenance tracking for ACLs introduced in recent versions.

**Pub/Sub Entity Mapping**
```mermaid
graph TD
    subgraph "Client_Space [client struct]"
        C["client"]
        C_CHANNELS["pubsub_channels (dict*)"]
        C_PATTERNS["pubsub_patterns (dict*)"]
        C_SHARD["pubsubshard_channels (dict*)"]
    end

    subgraph "Server_Global_Space [redisServer]"
        S_CHANNELS["pubsub_channels (kvstore*)"]
        S_PATTERNS["pubsub_patterns (dict*)"]
        S_SHARD["pubsubshard_channels (kvstore*)"]
    end

    subgraph "Internal_Abstraction [pubsubtype]"
        PST["pubsubtype struct"]
        PST_SHARD["shard (int flag)"]
        PST_CB["clientPubSubChannels (callback)"]
    end

    C --> C_CHANNELS
    C --> C_PATTERNS
    C --> C_SHARD
    
    PST --> PST_SHARD
    PST --> PST_CB
    
    C_CHANNELS -.-> S_CHANNELS
    C_PATTERNS -.-> S_PATTERNS
    C_SHARD -.-> S_SHARD
```
Sources: [src/pubsub.c:21-29](), [src/pubsub.c:91-107](), [src/pubsub.c:139-142]()

For details, see [Pub/Sub Messaging](#10.1).

## Transactions (MULTI/EXEC)

Redis transactions allow the execution of a group of commands in a single step. The core guarantee is that commands are executed in order and as a single atomic operation; no request from another client will be served in the middle of the execution of a Redis transaction.

The transaction lifecycle involves:
1.  **MULTI**: Switches the client to "multi" mode by setting the `CLIENT_MULTI` flag [src/multi.c:91-99]().
2.  **Queuing**: Subsequent commands are not executed immediately but moved from the client's `pending_cmds` into the `client->mstate` queue via `queueMultiCommand()` [src/multi.c:35-75]().
3.  **EXEC**: Triggers the execution of all queued commands in a loop within `execCommand()`, checking ACLs and command flags at execution time [src/multi.c:127-196]().
4.  **WATCH**: Provides optimistic locking by monitoring keys for changes; if a watched key is modified or expires, the transaction is aborted [src/multi.c:140-142]().

### Transaction Execution Flow

This diagram illustrates how a client's state transitions from normal command processing to a queued transaction state within the `multi.c` implementation.

**Transaction State Machine**
```mermaid
stateDiagram-v2
    [*] --> NORMAL
    NORMAL --> MULTI_STATE : "multiCommand()"
    MULTI_STATE --> QUEUED : "queueMultiCommand()"
    QUEUED --> QUEUED : "Command_Queuing"
    QUEUED --> EXECUTION : "execCommand()"
    EXECUTION --> NORMAL : "Finalize_EXEC"
    QUEUED --> NORMAL : "discardTransaction()"
    
    note right of MULTI_STATE
        "c->flags |= CLIENT_MULTI"
    end note
    
    note right of QUEUED
        "pcmd = popPendingCommandFromHead(&c->pending_cmds)"
        "c->mstate.commands[c->mstate.count] = pcmd"
    end note
```
Sources: [src/multi.c:16-24](), [src/multi.c:35-41](), [src/multi.c:56-59](), [src/multi.c:77-82](), [src/multi.c:91-99]()

### Error Handling and Aborts
Transactions can fail in two primary ways:
*   **Queuing errors**: If a command is syntactically incorrect or fails ACL checks during queuing, the transaction is flagged with `CLIENT_DIRTY_EXEC` via `flagTransaction()` [src/multi.c:86-89]().
*   **WATCH failures**: If a watched key is modified by another client (or expires) before `EXEC`, the transaction is flagged with `CLIENT_DIRTY_CAS` [src/multi.c:140-142]().

In both cases, `execCommand` will discard the transaction using `discardTransaction()` and return an error or a null reply [src/multi.c:150-159]().

For details, see [Transactions (MULTI/EXEC)](#10.2).

## Relationship Between Subsystems

While Pub/Sub and Transactions are distinct, they interact within the Redis event loop and share common client infrastructure:
*   **Atomicity**: Commands executed within a `MULTI/EXEC` block that trigger `PUBLISH` will result in messages being sent only when the transaction is successfully committed during the `EXEC` loop [src/multi.c:186-191]().
*   **Client State**: Both systems rely on the `client` structure to maintain state: subscriptions for Pub/Sub [src/pubsub.c:91-92]() and command queues for Transactions in `c->mstate` [src/multi.c:16-24]().
*   **Blocking**: Redis prohibits blocking commands (like `BLMOVEM` or `XREAD`) inside a transaction block by setting `CLIENT_DENY_BLOCKING` during `EXEC` [src/multi.c:164-165]().

| Feature | Scope | Persistence | Mechanism |
| :--- | :--- | :--- | :--- |
| **Pub/Sub** | Transient | No | `kvstore` of channels to client lists [src/pubsub.c:21-29]() |
| **Transactions** | Connection-local | Yes (via AOF/RDB) | `multiState` command queue [src/multi.c:16-24]() |
| **WATCH** | Key-based | No | `watchedKey` checks via `isWatchedKeyExpired` [src/multi.c:140-142]() |

Sources: [src/multi.c:16-24](), [src/multi.c:140-142](), [src/pubsub.c:21-29]()

---

