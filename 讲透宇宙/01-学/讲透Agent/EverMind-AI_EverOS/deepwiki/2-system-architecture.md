<!-- source: DeepWiki mcp.deepwiki.com · repo EverMind-AI/EverOS · page 2 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.md](CITATION.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/openapi.json](docs/openapi.json)
- [docs/overview.md](docs/overview.md)
- [pyproject.toml](pyproject.toml)
- [tests/unit/test_entrypoints/test_cli/test_cascade_root_position.py](tests/unit/test_entrypoints/test_cli/test_cascade_root_position.py)
- [uv.lock](uv.lock)

</details>



EverOS is designed around **Domain-Driven Design (DDD)** and **Hexagonal Architecture** principles, enforcing a strict separation between business logic and infrastructure concerns [docs/architecture.md:5-21](). The system is built as a modular framework that supports a "three-piece" storage strategy (Markdown + SQLite + Derived Index) and a single-direction dependency flow [docs/architecture.md:29-83]().

This page provides a high-level overview of the layered architecture. For detailed exploration of each major layer, refer to the child pages:
- [Entrypoints: CLI, HTTP API, and TUI Demo](#2.1) — Presentation layer components.
- [Service Layer: Use Case Orchestration](#2.2) — Application orchestration layer.
- [Component Layer: LLM, Embedding, Rerank, Tokenizer](#2.3) — Cross-cutting injectable providers.
- [Core Layer: Observability, Lifespan, and Persistence Primitives](#2.4) — Runtime base and primitives.

Sources: [docs/architecture.md:5-21](), [docs/overview.md:53-61]()

---

## 1. DDD Layered Architecture Overview

The codebase is organized into four primary functional layers that represent the core domain and its boundaries, alongside cross-cutting helper modules [docs/architecture.md:7-27]().

```
┌──────────────────────────────────────────────────────┐
│  entrypoints/  (Presentation Layer)                   │
│    cli + api + tui                                    │
├──────────────────────────────────────────────────────┤
│  service/      (Application Layer — Use Case)         │
│    memorize / search / get / knowledge                │
├──────────────────────────────────────────────────────┤
│  memory/       (Domain Layer — Business Core)         │
│    models + extract + search + cascade + reflection   │
├──────────────────────────────────────────────────────┤
│  infra/persistence  (Infrastructure Layer)            │
│    markdown + sqlite + derived index (LanceDB/Milvus) │
└──────────────────────────────────────────────────────┘

Cross-cutting layers (accessible across the architecture):
  component/  ← Injectable providers (LLM, Embedding, Rerank)
  core/       ← Runtime base (observability, lifespan, sqlite engine)
  config/     ← Configuration data (Settings schema, default.toml)
```

Sources: [docs/architecture.md:7-27](), [docs/overview.md:53-61]()

---

## 2. Cross-Cutting Layers

In addition to the main vertical layers, EverOS defines cross-cutting packages that supply shared infrastructure capabilities without violating the single-direction dependency rule:

- **`everos.component`**: Contains injectable providers such as LLM clients, embedding providers, rerankers, tokenizers, and usage trackers [docs/architecture.md:24](). It implements a soft-dependency model where missing configurations or API keys report `available=False` rather than crashing during initialization. For details, see [Component Layer: LLM, Embedding, Rerank, Tokenizer](#2.3).
- **`everos.core`**: Supplies the runtime base, including structlog logging, Prometheus metrics, OpenTelemetry tracing spans, lifespan management, and fundamental persistence primitives like the SQLite async engine and locking primitives [docs/architecture.md:25](). For details, see [Core Layer: Observability, Lifespan, and Persistence Primitives](#2.4).
- **`everos.config`**: Houses configuration schemas (`Settings`), environment variable resolution, and default configuration templates (`default.toml`) [docs/architecture.md:26]().

Sources: [docs/architecture.md:23-27]()

---

## 3. Dependency Direction and import-linter

EverOS enforces a strict **single-direction, downward-only** dependency rule. Outer layers may depend on inner layers, but inner layers must never depend on outer presentation or application concerns [docs/architecture.md:29-33]().

### Diagram: Layer Dependency Flow
```mermaid
graph TD
    Entry["everos.entrypoints"] --> Service["everos.service"]
    Service --> Memory["everos.memory"]
    Memory --> Infra["everos.infra"]

    Entry -.-> Component["everos.component"]
    Service -.-> Core["everos.core"]
    Memory -.-> Config["everos.config"]
    Infra -.-> Component
    Memory -.-> Component
```
Sources: [docs/architecture.md:29-61](), [docs/overview.md:56-59]()

| From | To | Allowed? |
|---|---|---|
| `entrypoints` | `service` | ✅ |
| `entrypoints` | `memory` / `infra` | ❌ (must route through `service`) |
| `service` | `memory` | ✅ |
| `memory` | `infra` | ✅ |
| `infra` | `memory` | ❌ |
| `any` | `component / core / config` | ✅ |

This dependency contract is programmatically enforced in CI via `import-linter` configured in `pyproject.toml` [pyproject.toml:161-171](), [docs/architecture.md:46-61]().

Sources: [docs/architecture.md:29-61](), [pyproject.toml:161-171]()

---

## 4. Technical Mapping: Space to Code

The following diagrams map abstract architectural concepts to concrete code symbols and files across the repository structure.

### Diagram: Write Path Code Entity Flow
```mermaid
sequenceDiagram
    participant API as "everos.entrypoints.api.app"
    participant SVC as "everos.service.memorize"
    participant EXT as "everos.memory.extract.pipeline"
    participant MD as "everos.infra.persistence.markdown"
    participant SQL as "everos.infra.persistence.sqlite"

    API->>SVC: "POST /api/v2/memory/add"
    SVC->>EXT: "extract_and_store()"
    EXT->>MD: "MarkdownWriter.write()"
    MD-->>EXT: "fsync success"
    EXT->>SQL: "md_change_state queue"
    EXT-->>SVC: "MemoryResult"
    SVC-->>API: "HTTP 200"
```
Sources: [docs/architecture.md:85-107]()

### Diagram: Storage Three-Piece Set Code Mapping
```mermaid
graph TD
    LogicalTruth["Markdown Truth Source"] -.-> CodeTruth["everos.infra.persistence.markdown"]
    LogicalState["SQLite State Queue"] -.-> CodeState["everos.infra.persistence.sqlite"]
    LogicalIndex["LanceDB Search Index"] -.-> CodeIndex["everos.infra.persistence.lancedb"]

    CodeTruth --> DiskTruth["EVEROS_MEMORY__ROOT/"]
    CodeState --> DiskState[".index/sqlite/system.db"]
    CodeIndex --> DiskIndex[".index/lancedb/"]
```
Sources: [docs/architecture.md:63-83](), [docs/overview.md:39-46]()

---

