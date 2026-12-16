<!-- source: DeepWiki mcp.deepwiki.com · repo qdrant/qdrant · page 11 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)

</details>



## Purpose and Scope

This document provides high-level resources, build instructions, and guidelines for developers contributing to or extending Qdrant. It outlines the development environment setup, workspace layout, build processes, and contribution workflows.

This is a **parent page**. Detailed technical information is delegated to the following child pages:
- [Testing Framework](#11.1) — Detailed guide on unit tests, integration tests, consensus tests, and CI test infrastructure.
- [Code Organization Patterns](#11.2) — Documentation on architectural patterns, module organization, trait usage conventions, and code style guidelines.
- [Security and Authentication](#11.3) — Details on API key authentication, JWT-based access control (RBAC), collection-level permissions, and TLS configuration.
- [Qdrant Edge Library](#11.4) — Information on the embedded/edge deployment library (`lib/edge`), shard runtime, FFI, and Python bindings.
- [Inference Service](#11.5) — Documentation on server-side embedding inference, local BM25 models, and pipeline integration.

Sources: [CLAUDE.md:1-5](), [docs/CONTRIBUTING.md:1-14]()

---

## Workspace Layout and Code Entity Architecture

Qdrant is structured as a Cargo workspace with core logic separated into modular libraries located in `lib/*` and server binaries in `src/` [CLAUDE.md:3-4](). 

### System Architecture to Code Entities

The following diagram bridges the high-level system components to exact code entities and module paths within the codebase.

```mermaid
graph TD
    subgraph "InterfaceLayer"
        REST["src/actix/api/"]
        GRPC["src/tonic/api/"]
    end

    subgraph "StorageAndManagement"
        Dispatcher["lib/storage/src/dispatcher.rs"]
        TOC["lib/storage/src/content_manager/toc/"]
        Raft["lib/storage/src/content_manager/consensus/"]
    end

    subgraph "CollectionLayer"
        Collection["lib/collection/"]
        ShardHolder["lib/collection/src/shards/shard_holder/"]
        ReplicaSet["lib/collection/src/shards/replica_set/"]
    end

    subgraph "EngineLayer"
        LocalShard["lib/shard/"]
        Segment["lib/segment/"]
        WAL["lib/collection/src/wal.rs"]
    end

    REST --> Dispatcher
    GRPC --> Dispatcher
    Dispatcher --> TOC
    TOC --> Collection
    Collection --> ShardHolder
    ShardHolder --> ReplicaSet
    ReplicaSet --> LocalShard
    LocalShard --> Segment
    LocalShard --> WAL
```
Sources: [CLAUDE.md:11-37]()

---

## Development Environment Setup and Build

Developers working on Qdrant need a modern Rust toolchain, Protocol Buffers compiler (`protoc`), and `uv` for Python-based test suites [CLAUDE.md:41-50]().

### Local Compilation Guidelines
- **Formatting**: Run `cargo +nightly fmt --all` prior to committing (requires a nightly toolchain) [CLAUDE.md:41]().
- **Linting**: Execute `cargo clippy --workspace --all-targets -- -D warnings` to catch compile-time lints. Avoid `--all-features` locally to bypass the slow GPU backend compilation [CLAUDE.md:42-44]().
- **Profile Selection**: Avoid `--release` for daily local testing due to heavy fat LTO times. Use `--profile perf` for benchmarks and profiling [CLAUDE.md:45-46]().

Sources: [CLAUDE.md:39-51](), [docs/CONTRIBUTING.md:46-52]()

---

## Sub-System Overviews

For detailed implementation patterns and design guidelines across Qdrant's major subsystems, consult the corresponding child documentation pages:

### Testing and Validation
For information on running unit tests with `cargo nextest`, integration scripts, and Raft consensus validation via pytest, see [Testing Framework](#11.1). For details on code organization conventions, module structures, and style guidelines, see [Code Organization Patterns](#11.2).

Sources: [CLAUDE.md:48-50]()

### Security and Edge Deployment
For details on API keys, RBAC, JWT access control rules, and audit logging, see [Security and Authentication](#11.3). For information regarding the `qdrant-edge` embedded library, shard runtime, and FFI bindings, see [Qdrant Edge Library](#11.4).

Sources: [CLAUDE.md:33-37]()

### Inference and Server Pipelines
For documentation covering server-side embedding inference, input types, and how inference integrates into update and query pipelines, see [Inference Service](#11.5).

Sources: [CLAUDE.md:11-32]()

---

## Contribution Workflow

All code contributions must target the `dev` branch; pulls directed to `master` are rejected [docs/CONTRIBUTING.md:4-5](). 

### API and Schema Synchronization
When modifying REST endpoints or data types, updates must be synchronized across Rust types, OpenAPI specs in `openapi/*ytt.yaml`, schema generation scripts, and code generation routines [CLAUDE.md:53-60](). AI-assisted contributions must explicitly disclose their usage and provide the original prompt context in PR descriptions [CLAUDE.md:76-79]().

Sources: [CLAUDE.md:53-80](), [docs/CONTRIBUTING.md:1-103]()

---

