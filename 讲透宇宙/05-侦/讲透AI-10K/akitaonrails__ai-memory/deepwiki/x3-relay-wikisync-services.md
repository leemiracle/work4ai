<!-- source: DeepWiki mcp.deepwiki.com · repo akitaonrails/ai-memory · extra page Relay & Wikisync Services · fetched 2026-11-19 -->

# Relay & Wikisync Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companions/ai-memory-relay/README.md](companions/ai-memory-relay/README.md)
- [companions/ai-memory-relay/src/ack.rs](companions/ai-memory-relay/src/ack.rs)
- [companions/ai-memory-relay/src/http.rs](companions/ai-memory-relay/src/http.rs)
- [companions/ai-memory-relay/src/queue.rs](companions/ai-memory-relay/src/queue.rs)
- [companions/ai-memory-relay/src/relay.rs](companions/ai-memory-relay/src/relay.rs)
- [companions/ai-memory-relay/tests/relay.rs](companions/ai-memory-relay/tests/relay.rs)
- [companions/ai-memory-wikisync/Cargo.lock](companions/ai-memory-wikisync/Cargo.lock)
- [companions/ai-memory-wikisync/Cargo.toml](companions/ai-memory-wikisync/Cargo.toml)
- [companions/ai-memory-wikisync/README.md](companions/ai-memory-wikisync/README.md)
- [companions/ai-memory-wikisync/src/bidi.rs](companions/ai-memory-wikisync/src/bidi.rs)
- [companions/ai-memory-wikisync/src/client.rs](companions/ai-memory-wikisync/src/client.rs)
- [companions/ai-memory-wikisync/src/lib.rs](companions/ai-memory-wikisync/src/lib.rs)
- [companions/ai-memory-wikisync/src/main.rs](companions/ai-memory-wikisync/src/main.rs)
- [companions/ai-memory-wikisync/src/mcp.rs](companions/ai-memory-wikisync/src/mcp.rs)
- [companions/ai-memory-wikisync/src/state.rs](companions/ai-memory-wikisync/src/state.rs)
- [companions/ai-memory-wikisync/src/sync.rs](companions/ai-memory-wikisync/src/sync.rs)
- [companions/ai-memory-wikisync/tests/api_server.rs](companions/ai-memory-wikisync/tests/api_server.rs)
- [docs/companion-crates.md](docs/companion-crates.md)
- [docs/design-client-sdk.md](docs/design-client-sdk.md)
- [tests/e2e/external_relay_smoke.py](tests/e2e/external_relay_smoke.py)
- [tests/e2e/test_external_relay_smoke.py](tests/e2e/test_external_relay_smoke.py)

</details>



This page documents the **Relay** and **Wikisync** companion services for the ai-memory system, focusing on their implementation, data flow, key functions, classes, and integration test harnesses. These services function as critical middlewares complementing ai-memory's core lifecycle event capture and wiki page management. The **Relay** provides reliable, persistent lifecycle event capture through queued delivery, while the **Wikisync** maintains bidirectional synchronization between the ai-memory server's indexed wiki pages and a local Git-based Markdown repository, ensuring the team's shared memory is consistent and reviewable.

---

## Overview

- **ai-memory-relay:**  
  A local SQLite-backed queue service that persists externally captured lifecycle events and reliably delivers them to the ai-memory server's `/hook/batch` HTTP endpoint [companions/ai-memory-relay/README.md:1-7](). It supports ordering, batching, retries, partial acknowledgements, and failure isolation based on session and event identity scopes.

- **ai-memory-wikisync:**  
  A standalone Rust Cargo package acting as a team wiki synchronization daemon [companions/ai-memory-wikisync/README.md:1-15](). It keeps allowlisted wiki page families in sync between the live ai-memory server and a checked-in Markdown directory inside a Git project. It supports unidirectional export and bidirectional sync with conflict detection, dry-run plan modes, CI gating, and post-merge Git hook installation for automation.

Both services have their own test suites and end-to-end smoke tests validating delivery, idempotency, correct synchronous semantics, and error handling.

Sources: `docs/companion-crates.md:1-134](), `companions/ai-memory-wikisync/README.md:1-143](), `companions/ai-memory-relay/README.md:1-157]()

---

## 1. ai-memory-relay: Queue, Acknowledgement & Identity Service

### Purpose and Role

The `ai-memory-relay` complements ai-memory deployment scenarios where lifecycle event delivery must be durable and survive process restarts or network interruptions [companions/ai-memory-relay/README.md:1-7](). Events captured externally (e.g., from orchestrators) may be enqueued locally and asynchronously flushed in batches to the server's `/hook/batch` endpoint. This decouples event capture from immediate network dependency on the ai-memory server.

### Core Components

- **Queue Storage:**  
  Built on an embedded SQLite queue stored at a configured directory (`--queue-dir`) [companions/ai-memory-relay/README.md:26-37](). The queue contains serialized event batches and retains multiple delivery attempts with deterministic `ingest_key` deduplication [companions/ai-memory-relay/README.md:96-106]().

- **Identity & Validation:**  
  Events are validated for proper schema and identity using the `identity` module, ensuring strict session and event deduplication and policy compliance [companions/ai-memory-relay/README.md:82-89](). The queue rejects conflicting reuse of ingest keys.

- **Flush & Delivery:**  
  Flush operations pull at most one event at a time per session to maintain order, producing a batch to send over HTTP [companions/ai-memory-relay/README.md:107-113](). HTTP responses with partial acknowledgements are parsed and applied atomically to the queue [companions/ai-memory-relay/README.md:118-125]().

- **Concurrent Safety & Recovery:**  
  A single flush holds a lock to prevent concurrent flushes [companions/ai-memory-relay/README.md:113-116](). Crashes leave the queue in a consistent state. Receipt acknowledgements are robustly validated to prevent message loss or duplication.

### Key Functions & Data Flow

- **`enqueue(dir, path)`**: Enqueues an event batch from a JSON array file at `path` into the SQLite queue under `dir`. Validates schema and identities at insertion [companions/ai-memory-relay/src/relay.rs:126-143]().  

- **`flush(dir)`**: Sends queued events in batches to the configured server URL, handling partial or noncontiguous acknowledgments robustly [companions/ai-memory-relay/README.md:118-125](). On successful acknowledgement, purges those events from the queue [companions/ai-memory-relay/README.md:118-125]().

- **`status(dir)`**: Provides a JSON summary of the queue's current state, including pending items and receipt counts [companions/ai-memory-relay/README.md:157-157]().

Sources: `companions/ai-memory-relay/README.md:1-157](), `companions/ai-memory-relay/src/relay.rs:1-176]()

---

## 2. ai-memory-wikisync: Bidirectional Sync Daemon

### Purpose and Role

The `ai-memory-wikisync` companion maintains a two-way synchronization between pages hosted on a running ai-memory server and a local Git-tracked Markdown directory inside a project repository [companions/ai-memory-wikisync/README.md:1-15]():

- Export pages from the server to Markdown files (`export` command) [companions/ai-memory-wikisync/README.md:9-10]().
- Import Markdown edits on disk back to the server via MCP tools (`sync` command) [companions/ai-memory-wikisync/README.md:10-12]().
- Handle conflicts, deletes, and versioning explicitly [companions/ai-memory-wikisync/README.md:49-53]().
- Provide a `plan` mode to dry-run changes without writing [companions/ai-memory-wikisync/README.md:36-42]().
- Integrate with Git via a post-merge hook that automatically triggers sync after merges [companions/ai-memory-wikisync/README.md:12-14]().
- Store a per-clone sync state file to track file versions and server ETag values [companions/ai-memory-wikisync/README.md:91-96]().

### Architecture and Modules

- **Modules:**
  - **`client`**: Read-only frontend HTTP client using `/api/v1` paths to incrementally list and fetch server pages with ETag validation [companions/ai-memory-wikisync/README.md:118-123]().
  - **`state`**: Manages the per-clone JSON state file `.ai-memory-wikisync/state.json`, recording file SHA-256s and server ETags for three-way version control [companions/ai-memory-wikisync/README.md:91-96]().
  - **`sync`**: Drives the three-way classification of pages comparing (Disk file, Base synced state, Server body), handling writes and divergent edits carefully [companions/ai-memory-wikisync/src/sync.rs:1-10]().
  - **`bidi`**: Implements two-way sync decision logic, resolving conflicts, propagating deletes optionally, and creating import and export actions [companions/ai-memory-wikisync/src/bidi.rs:1-17](). Uses MCP calls for server writes/deletes with version precondition checks [companions/ai-memory-wikisync/src/bidi.rs:11-16]().
  - **`mcp`**: MCP protocol client to invoke `memory_write_page` and `memory_delete_page` tools conditionally with expected version IDs to maintain server consistency.
  - **`page_file`**: Serialization of pages as Markdown files with YAML frontmatter [companions/ai-memory-wikisync/README.md:73-83]().
- **CLI**: The standalone binary `ai-memory-wikisync` exposes subcommands (`plan`, `export`, `sync`, `install-hook`, `uninstall-hook`) [companions/ai-memory-wikisync/README.md:36-53]().

### Data Flow for Two-Way Synchronization

1. **Listing and Reading Server Pages** (`client::ApiClient`):  
   Uses incremental paging via `/api/v1` endpoints plus individual page fetches with ETag caching [companions/ai-memory-wikisync/README.md:118-123]().

2. **Local File Scan and Read**:  
   Reads Markdown files from specified families within a destination directory [companions/ai-memory-wikisync/README.md:63-66](). Files include validated paths, frontmatter metadata, and body [companions/ai-memory-wikisync/README.md:73-83]().

3. **Load Clone Sync State** (`state::load`):  
   Deserializes `.ai-memory-wikisync/state.json` recording SHA-256 and server ETags of the last export for each page [companions/ai-memory-wikisync/README.md:91-96]().

4. **Three-Way Classification per Page** (`sync::classify`):  
   Compares on-disk file, base state, and current server body bytes and hashes to decide classification (`Unchanged`, `Write`, `Divergent`) [companions/ai-memory-wikisync/src/sync.rs:63-72]().

5. **Two-Way Sync Decision Logic** (`bidi::decide`):  
   Considers disk, base state, server versions, conflict policies (`prefer`), and delete propagation to decide actions (`Export`, `Import`, `Conflict`, `DeleteOnServer`, etc.) [companions/ai-memory-wikisync/src/bidi.rs:74-98]().

6. **Write to Server via MCP** (`mcp::McpClient`):  
   Calls `memory_write_page` or `memory_delete_page` with version preconditions to enforce conditional writes preventing lost updates [companions/ai-memory-wikisync/src/bidi.rs:11-16]().

7. **Update State File Atomically** (`state::save`):  
   After writes/deletes succeed, the sync state is updated and saved atomically to avoid inconsistency on crashes [companions/ai-memory-wikisync/src/sync.rs:7-9]().

### Diagram: Wikisync Natural Language to Code Entity Mapping

```mermaid
flowchart TB
    NL["Natural Language Space"]
    CE["Code Entity Space"]

    NL -->|ReadsServerPages| Client["client::ApiClient"]
    NL -->|ClassifiesFiles| Sync["sync::classify & sync::run"]
    NL -->|TracksSyncState| State["state::SyncState & state::acquire_write_lock"]
    NL -->|SendsServerWrites| Mcp["mcp::McpClient"]
    NL -->|ResolvesConflicts| Bidi["bidi::decide"]

    classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px,font-family:monospace;
    class Client,Sync,State,Mcp,Bidi code;
```

Sources: `companions/ai-memory-wikisync/README.md:1-143](), `companions/ai-memory-wikisync/src/sync.rs:1-196](), `companions/ai-memory-wikisync/src/bidi.rs:1-176](), `companions/ai-memory-wikisync/src/state.rs:1-177]()

---

## 3. Integration & External Test Harnesses

### ai-memory-relay Test Harness

- Written in Rust under `companions/ai-memory-relay/tests/relay.rs` [companions/ai-memory-relay/tests/relay.rs:1-10]().
- Uses sandboxed temporary directories for queue hosting to retain failed test evidence [companions/ai-memory-relay/tests/relay.rs:33-54]().
- Implements an HTTP stub server scripting different response types (JSON payloads, acceptance, redirects, closed sockets) [companions/ai-memory-relay/tests/relay.rs:101-194]().

### ai-memory-wikisync Fixture Server & Tests

- `companions/ai-memory-wikisync/tests/api_server.rs` provides an in-process fixture HTTP server mocking `/api/v1` responses [companions/ai-memory-wikisync/tests/api_server.rs:1-6]().
- Validates paging, authorization, state file behaviors, three-way classification, divergent file handling, and MCP client conditional write preconditions [companions/ai-memory-wikisync/tests/api_server.rs:1-6]().

### External Relay Smoke Test

- `tests/e2e/external_relay_smoke.py` is a Python end-to-end test launching isolated ai-memory server, relay, and HTTP proxy layers [tests/e2e/external_relay_smoke.py:1-15, 87-147]().
- Validates real-process interaction, token-based authentication, queue flushes with dropped and intermittent responses, exit codes, and precise error markers [tests/e2e/external_relay_smoke.py:50-85, 148-182]().

Sources: `companions/ai-memory-relay/tests/relay.rs:1-201](), `companions/ai-memory-wikisync/tests/api_server.rs:1-194](), `tests/e2e/external_relay_smoke.py:1-182]()

---

## 4. Sample Data Flow Diagrams

### Diagram 1: ai-memory-relay Event Enqueue & Flush Flow

```mermaid
sequenceDiagram
    participant Producer as "EventProducer"
    participant Relay as "ai-memory-relay"
    participant Queue as "queue::Queue"
    participant Server as "ServerEndpoint(/hook/batch)"

    Producer->>Relay: "enqueue_events"
    Relay->>Queue: "Queue::enqueue"
    loop FlushLoop
        Relay->>Queue: "Queue::poll_batch"
        Relay->>Server: "POST /hook/batch"
        Server-->>Relay: "BatchAckResponse"
        Relay->>Queue: "Queue::acknowledge"
    end
```

Sources: `companions/ai-memory-relay/src/relay.rs:1-176](), `companions/ai-memory-relay/tests/relay.rs:1-201]()

---

### Diagram 2: ai-memory-wikisync Two-Way Sync Data Flow

```mermaid
flowchart LR
    NL["NaturalLanguageSpace"]
    CE["CodeEntitySpace"]

    Server["/api/v1 Server"] --> ApiClient["client::ApiClient"]
    Files["Local Markdown Files"] --> SyncMod["sync::classify"]
    StateFile[".ai-memory-wikisync/state.json"] --> StateMod["state::SyncState"]
    
    SyncMod --> BidiMod["bidi::decide"]
    ApiClient --> BidiMod
    BidiMod --> McpClient["mcp::McpClient"]
    McpClient --> Server
    BidiMod --> FileWrite["sync::write_if_unchanged"]
    FileWrite --> Files

    classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px,font-family:monospace;
    class ApiClient,SyncMod,StateMod,BidiMod,McpClient,FileWrite code;
```

Sources: `companions/ai-memory-wikisync/src/client.rs:1-50](), `companions/ai-memory-wikisync/src/sync.rs:1-100](), `companions/ai-memory-wikisync/src/bidi.rs:1-100](), `companions/ai-memory-wikisync/src/state.rs:1-100]()

---

## Summary Table

| Service | Purpose | Key Modules / Files | Testing Strategy |
| --- | --- | --- | --- |
| **ai-memory-relay** | Persistent queued lifecycle event delivery | `companions/ai-memory-relay/src/relay.rs](), `companions/ai-memory-relay/src/queue.rs]() | In-Rust stub tests & Python e2e smoke tests [tests/e2e/external_relay_smoke.py:1-182]() |
| **ai-memory-wikisync** | Bidirectional team wiki synchronization | `companions/ai-memory-wikisync/src/bidi.rs](), `companions/ai-memory-wikisync/src/sync.rs]() | In-process axum fixture server tests [companions/ai-memory-wikisync/tests/api_server.rs:1-194]() |

Sources: `docs/companion-crates.md:1-134](), `companions/ai-memory-relay/README.md:1-157](), `companions/ai-memory-wikisync/README.md:1-143]()

---

