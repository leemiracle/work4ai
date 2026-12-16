<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 7 Data and Memory · fetched 2026-11-16 -->

# Data and Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/domains/ironclaw_memory/src/service.rs](crates/domains/ironclaw_memory/src/service.rs)
- [crates/domains/ironclaw_memory/src/test_support.rs](crates/domains/ironclaw_memory/src/test_support.rs)
- [crates/extensions/packages/mem0/src/service.rs](crates/extensions/packages/mem0/src/service.rs)
- [crates/extensions/packages/mem0/tests/live_local_mem0.rs](crates/extensions/packages/mem0/tests/live_local_mem0.rs)
- [crates/extensions/packages/memory-native/prompts/memory-native/write.md](crates/extensions/packages/memory-native/prompts/memory-native/write.md)
- [crates/extensions/packages/memory-native/prompts/memory_curation.md](crates/extensions/packages/memory-native/prompts/memory_curation.md)
- [crates/extensions/packages/memory-native/schemas/memory/document-read.output.v1.json](crates/extensions/packages/memory-native/schemas/memory/document-read.output.v1.json)
- [crates/extensions/packages/memory-native/schemas/memory/document-write.input.v1.json](crates/extensions/packages/memory-native/schemas/memory/document-write.input.v1.json)
- [crates/extensions/packages/memory-native/schemas/memory/document-write.output.v1.json](crates/extensions/packages/memory-native/schemas/memory/document-write.output.v1.json)
- [crates/extensions/packages/memory-native/src/backend.rs](crates/extensions/packages/memory-native/src/backend.rs)
- [crates/extensions/packages/memory-native/src/lib.rs](crates/extensions/packages/memory-native/src/lib.rs)
- [crates/extensions/packages/memory-native/src/service.rs](crates/extensions/packages/memory-native/src/service.rs)
- [crates/extensions/packages/memory-native/tests/memory_service_contract.rs](crates/extensions/packages/memory-native/tests/memory_service_contract.rs)
- [crates/kernel/ironclaw_host_runtime/src/first_party_tools/memory.rs](crates/kernel/ironclaw_host_runtime/src/first_party_tools/memory.rs)
- [tests/integration/group_memory/scenario_always_on_memory_recall_libsql.rs](tests/integration/group_memory/scenario_always_on_memory_recall_libsql.rs)
- [tests/integration/group_memory/scenario_memory_curation_rewrites_standing_document.rs](tests/integration/group_memory/scenario_memory_curation_rewrites_standing_document.rs)

</details>



This page documents IronClaw's persistent storage architecture, covering the dual-backend database system, the workspace memory system with hybrid search, encrypted secrets management, and workspace identity files. It also introduces the **Reborn** substrate crates for filesystem and event storage.

As a parent page, this section provides a high-level overview. For deep technical details, see the child pages linked below.

## Database Backends and Filesystem Substrate

IronClaw supports two primary database backends through a unified `RootFilesystem` trait abstraction [crates/substrates/ironclaw_filesystem/src/root.rs:36-158](). This allows the system to run on PostgreSQL for production or libSQL (SQLite/Turso) for embedded or edge deployments. The filesystem preserves a core containment invariant where runtime code only sees `ScopedPath` while the backend alone touches `HostPath` [docs/reborn/contracts/filesystem.md:15-20]().

### Reborn Unified Filesystem
The `ironclaw_filesystem` crate provides a unified interface over virtual paths [crates/substrates/ironclaw_filesystem/src/lib.rs:1-7](). It supports multiple backends:
*   `PostgresRootFilesystem`: Stores files and records in PostgreSQL [crates/substrates/ironclaw_filesystem/src/postgres.rs:22-24]().
*   `LibSqlRootFilesystem`: Stores files and records in libSQL [crates/substrates/ironclaw_filesystem/src/libsql.rs:23-25]().
*   `DiskFilesystem`: On-disk storage mounted into the virtual namespace [crates/substrates/ironclaw_filesystem/src/local.rs:26-28]().
*   `InMemoryBackend`: A reference implementation for testing and volatile state [crates/substrates/ironclaw_filesystem/src/in_memory.rs:57-59]().

### Backend Capabilities

| Backend | Implementation | Capabilities |
| :--- | :--- | :--- |
| **PostgreSQL** | `PostgresRootFilesystem` | SQL, FTS, Vector (via `pgvector`), Events [crates/substrates/ironclaw_filesystem/src/postgres.rs:22-24]() |
| **libSQL** | `LibSqlRootFilesystem` | SQL, FTS5, Vector (via Rust ranker), Events [crates/substrates/ironclaw_filesystem/src/libsql.rs:120-130]() |
| **Disk** | `DiskFilesystem` | Byte-only read/write, native CAS for files [crates/substrates/ironclaw_filesystem/src/local.rs:186-190]() |

For details on core tables and the migration system, see [Database Schema and Migrations](#7.2).

**Sources:** [crates/substrates/ironclaw_filesystem/src/root.rs:36-158](), [crates/substrates/ironclaw_filesystem/src/postgres.rs:1-70](), [crates/substrates/ironclaw_filesystem/src/libsql.rs:1-130](), [crates/substrates/ironclaw_filesystem/src/local.rs:1-190](), [docs/reborn/contracts/filesystem.md:1-20]()

---

## Workspace and Hybrid Search

The workspace provides persistent memory with a flexible filesystem-like structure. It uses a hybrid search strategy to retrieve relevant context for the agent. For implementation details, see [Workspace and Hybrid Search](#7.1).

### Document Chunking and Embeddings
Documents are partitioned into chunks to maintain context during vector search. The system utilizes `BackendCapabilities` to determine if `IndexFts` or `IndexVector` are supported [crates/substrates/ironclaw_filesystem/src/types.rs:43-50]().

### Hybrid Search (RRF)
IronClaw combines Full-Text Search (FTS) and Semantic (Vector) search.
*   **FTS**: Uses native database search capabilities (e.g., FTS5 in libSQL) [crates/substrates/ironclaw_filesystem/src/libsql.rs:120-130]().
*   **Vector**: Uses cosine similarity [crates/substrates/ironclaw_filesystem/src/vector.rs:25-35]() to rank embeddings decoded from blobs [crates/substrates/ironclaw_filesystem/src/vector.rs:10-20]().
*   **Fusion**: Results are merged to provide a unified relevance score.

**Sources:** [crates/substrates/ironclaw_filesystem/src/vector.rs:1-40](), [crates/substrates/ironclaw_filesystem/src/libsql.rs:120-130](), [crates/substrates/ironclaw_filesystem/src/types.rs:43-60]()

---

## Secrets Management

IronClaw provides a secure `SecretStore` for managing sensitive credentials like API keys and OAuth tokens. For details on encryption and platform integration, see [Secrets Management](#7.3).

### Security Architecture
*   **Encryption**: Uses AES-256-GCM with per-secret HKDF-SHA256 key derivation [crates/substrates/ironclaw_secrets/src/crypto.rs:1-5]().
*   **Key Derivation**: HKDF expands keys using the domain `near-agent-secrets-v1` [crates/substrates/ironclaw_secrets/src/crypto.rs:153-160]().
*   **Leasing**: Supports one-shot `SecretLease` handles that can be consumed, revoked, or expired [crates/substrates/ironclaw_secrets/src/lib.rs:98-115]().
*   **Injection**: Credentials are never exposed to the agent; they are injected into runtimes behind opaque `SecretHandle` values [crates/substrates/ironclaw_secrets/src/lib.rs:2-8]().

**Sources:** [crates/substrates/ironclaw_secrets/src/lib.rs:1-142](), [crates/substrates/ironclaw_secrets/src/crypto.rs:1-160](), [crates/substrates/ironclaw_secrets/src/secret_store.rs:1-50]()

---

## Identity Files and Personality

The "soul" of the agent is defined by a set of Markdown files. These files are injected into the system prompt to provide behavioral constraints and context. For more, see [Identity Files and Personality](#7.4).

### Protected Identity Files
The system identifies sensitive files that influence agent behavior:
*   `IDENTITY.md`: Core agent identification.
*   `SOUL.md`: Core values and behavioral traits.
*   `AGENTS.md`: Technical behavior instructions.
*   `USER.md`: Information about the human user.
*   `HEARTBEAT.md`: Instructions for autonomous background tasks.

### Safety and Sanitization
The `ironclaw_safety` crate provides defense-in-depth for these identity files:
*   **Injection Scanning**: The `Sanitizer` detects suspicious patterns in external data [crates/substrates/ironclaw_safety/src/lib.rs:1-8]().
*   **Leak Detection**: The `LeakDetector` scans content for sensitive material (e.g., credentials) before it crosses boundaries [crates/substrates/ironclaw_safety/src/lib.rs:71-81]().
*   **Sensitive Paths**: Protects specific filesystem paths from unauthorized modification [crates/substrates/ironclaw_safety/src/lib.rs:18]().

**Sources:** [crates/substrates/ironclaw_safety/src/lib.rs:1-110](), [crates/substrates/ironclaw_safety/src/leak_detector.rs:1-50](), [crates/substrates/ironclaw_safety/src/sanitizer.rs:1-50]()

---

## Data and Code Mapping

The following diagrams bridge high-level storage concepts to the code entities that implement them.

Filesystem Entity Mapping
```mermaid
graph TD
    subgraph "FilesystemSubstrate"
        "ScopedFilesystem[crates/substrates/ironclaw_filesystem/src/scoped.rs]" -- "resolves" --> "MountView[ironclaw_host_api]"
        "ScopedFilesystem" -- "delegates" --> "RootFilesystem[crates/substrates/ironclaw_filesystem/src/root.rs]"
        
        "RootFilesystem" <|-- "LibSqlRootFilesystem[crates/substrates/ironclaw_filesystem/src/libsql.rs]"
        "RootFilesystem" <|-- "PostgresRootFilesystem[crates/substrates/ironclaw_filesystem/src/postgres.rs]"
        "RootFilesystem" <|-- "DiskFilesystem[crates/substrates/ironclaw_filesystem/src/local.rs]"
    end

    subgraph "DataStructures"
        "Entry[crates/substrates/ironclaw_filesystem/src/record.rs]" -- "contains" --> "RecordVersion"
        "Entry" -- "contains" --> "ContentType"
        "LibSqlRootFilesystem" -- "queries" --> "root_filesystem_entries"
    end
```
**Sources:** [crates/substrates/ironclaw_filesystem/src/root.rs:36-158](), [crates/substrates/ironclaw_filesystem/src/scoped.rs:40-52](), [crates/substrates/ironclaw_filesystem/src/record.rs:51-53]()

Secrets Service Mapping
```mermaid
graph TD
    subgraph "SecretsLogic"
        "SecretStore[crates/substrates/ironclaw_secrets/src/secret_store.rs]" -- "uses" --> "SecretsCrypto[crates/substrates/ironclaw_secrets/src/crypto.rs]"
        "SecretsCrypto" -- "implements" --> "AES-256-GCM"
        "SecretsCrypto" -- "derives" --> "HKDF-SHA256"
    end

    subgraph "LeaseManagement"
        "CredentialBroker[crates/substrates/ironclaw_secrets/src/lib.rs]" -- "issues" --> "SecretLeaseId"
        "SecretLeaseId" -- "tracks" --> "SecretLeaseStatus"
    end
```
**Sources:** [crates/substrates/ironclaw_secrets/src/lib.rs:62-115](), [crates/substrates/ironclaw_secrets/src/crypto.rs:1-38](), [crates/substrates/ironclaw_secrets/src/secret_store.rs:21-21]()

---

## Child Pages

- [Workspace and Hybrid Search](#7.1) — Memory system: document chunking, embeddings, hybrid search (FTS + vector with RRF), memory tools, and the `ironclaw_memory_native` crate.
- [Database Schema and Migrations](#7.2) — Core tables (messages, sessions, turns, tool_calls), memory tables (documents, chunks), extension tables, and migration system. Covers the `migrations/` directory (V1–V34 SQL files) and the `ironclaw_filesystem` substrate.
- [Secrets Management](#7.3) — `SecretsStore` trait: database encryption (AES-GCM + HKDF), platform keychain integration (macOS/Linux), one-shot leases, and credential injection patterns.
- [Identity Files and Personality](#7.4) — Workspace identity files: `AGENTS.md`, `SOUL.md`, `USER.md`, `IDENTITY.md`, `HEARTBEAT.md`, and their injection into system prompts.

---

