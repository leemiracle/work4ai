<!-- source: DeepWiki mcp.deepwiki.com · repo akitaonrails/ai-memory · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/ai-memory-cli/Cargo.toml](crates/ai-memory-cli/Cargo.toml)
- [crates/ai-memory-cli/src/commands/serve.rs](crates/ai-memory-cli/src/commands/serve.rs)
- [crates/ai-memory-cli/src/config.rs](crates/ai-memory-cli/src/config.rs)
- [crates/ai-memory-cli/templates/config.default.toml](crates/ai-memory-cli/templates/config.default.toml)
- [crates/ai-memory-core/src/routing_snippet.rs](crates/ai-memory-core/src/routing_snippet.rs)
- [crates/ai-memory-hooks/src/router.rs](crates/ai-memory-hooks/src/router.rs)
- [crates/ai-memory-mcp/src/admin.rs](crates/ai-memory-mcp/src/admin.rs)
- [crates/ai-memory-mcp/src/server.rs](crates/ai-memory-mcp/src/server.rs)
- [crates/ai-memory-store/src/lib.rs](crates/ai-memory-store/src/lib.rs)
- [crates/ai-memory-store/src/ops.rs](crates/ai-memory-store/src/ops.rs)
- [crates/ai-memory-store/src/reader.rs](crates/ai-memory-store/src/reader.rs)
- [crates/ai-memory-store/src/writer.rs](crates/ai-memory-store/src/writer.rs)
- [crates/ai-memory-wiki/src/wiki.rs](crates/ai-memory-wiki/src/wiki.rs)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/config-properties.md](docs/config-properties.md)
- [docs/lifecycle-ops.md](docs/lifecycle-ops.md)
- [docs/security-boundaries.md](docs/security-boundaries.md)
- [docs/usage.md](docs/usage.md)

</details>



This page defines the technical terms, architectural components, and domain-specific jargon used throughout the `ai-memory` codebase. It serves as a reference for onboarding engineers to map conceptual requirements to concrete implementation details.

Sources: [docs/ARCHITECTURE.md:1-15]()

---

## Core Concepts & Jargon

### Karpathy-style Wiki
The primary storage philosophy of the system. Instead of treating memory as a raw stream of chat logs or an opaque vector database, `ai-memory` compiles agent activity into a human-readable, git-versioned Markdown wiki. Pages are incrementally rewritten (consolidated) as sessions end, creating a durable narrative of project decisions and facts [docs/ARCHITECTURE.md:16-22]().

Sources: [docs/ARCHITECTURE.md:16-22]()

---

### Supersession (M7)
The versioning mechanism for wiki pages. When a page is updated (e.g., during consolidation), the existing database row is marked `is_latest = 0` and a new row is inserted with `is_latest = 1`. This creates a "supersession chain" in the database while the filesystem reflects only the latest version [CHANGELOG.md:70-74]().

Sources: [CHANGELOG.md:70-74]()

---

### M8 Decay (Retention)
The system's self-healing memory management that calculates a `retention_score` for pages based on their tier, access frequency, and age:
- **Soft-delete:** Pages with a score below the `cold_threshold` are hidden from standard search but remain on disk.
- **Hard-delete:** Pages soft-deleted for longer than `hard_delete_after_days` are purged from the filesystem and database.
- **Observation Pruning:** An opt-in fourth pass deletes raw `observations` rows older than a configured age, provided their session has been distilled into a live summary page [CHANGELOG.md:67-91]().

Sources: [CHANGELOG.md:67-91](), [crates/ai-memory-store/src/decay.rs:57-61]()

---

### Observation
The raw unit of memory capture. Each event recorded by an agent's lifecycle hook (e.g., a prompt submission, tool usage, session start) is stored as an `Observation` row in SQLite. These form the basis for consolidation into coherent wiki pages [crates/ai-memory-store/src/writer.rs:1-10]().

Sources: [crates/ai-memory-store/src/writer.rs:1-10]()

---

### Consolidation
The transformational process converting raw `Observations` into structured, readable `Wiki` pages. Two modes exist:
- **Single-page consolidation:** Generates a session summary page using rule-based heuristics without LLM assistance.
- **Multi-page consolidation (M7b):** Uses an LLM to create detailed concept files categorized as `concepts/`, `decisions/`, `gotchas/`, `procedures/`, and `_rules/` [docs/ARCHITECTURE.md:75-82]().

Sources: [docs/ARCHITECTURE.md:75-82]()

---

### Auto-Improvement Loop
A scheduled background runner that reviews completed sessions, proposes wiki page edits, stages them in the `pending_writes` audit trail, and optionally auto-approves them to apply improvements without user intervention [docs/ARCHITECTURE.md:97-115]().

Sources: [docs/ARCHITECTURE.md:97-115]()

---

### Dream Pass
An optional, LLM-powered maintenance operation that rewrites clusters of cold/decayed pages into a single, condensed coherent page. It merges related ephemeral notes into a durable summary, marking merged members superseded but never deletes them outright. The dream pass runs idle-time and is disabled by default [CHANGELOG.md:60-87]().

Sources: [CHANGELOG.md:60-87]()

---

### Forget-Sweep
A retention enforcement command that removes expired or low-utility pages and their metadata from the store and filesystem. Part of the M8 Decay strategy, it reclaims space and keeps the wiki relevant. Invoked through the `forget-sweep` command or periodic maintenance [crates/ai-memory-mcp/src/server.rs:9-11]().

Sources: [crates/ai-memory-mcp/src/server.rs:9-11]()

---

### Handoff Baton
Records that capture the state and context at session end for cross-agent or cross-session continuity. The baton holds summary information and open issues for subsequent agents to claim, enabling smooth task handoffs with type safety and exactly-once semantics [crates/ai-memory-mcp/src/server.rs:36-43]().

Sources: [crates/ai-memory-mcp/src/server.rs:36-43]()

---

### Admission Chain
A series of external HTTP webhook calls arranged in a chain, executed just before writing page content (frontmatter & body) to the wiki. This allows third-party validation, transformation, or rejection of data before persistence [crates/ai-memory-wiki/src/wiki.rs:1-20]().

Sources: [crates/ai-memory-wiki/src/wiki.rs:1-20]()

---

### Capture Policy
Rules defined in the `.ai-memory.toml` marker file controlling which agent lifecycle events are captured and emitted to the store. Policies include allowlists, denylists, ignore paths, and monorepo-aware patterns to minimize noise and respect privacy [crates/ai-memory-hooks/src/capture_policy.rs:41-45]().

Sources: [crates/ai-memory-hooks/src/capture_policy.rs:41-45]()

---

### Memory Tiers
The classification hierarchy that governs decay behavior:
- **Working:** Current, actively used pages.
- **Episodic:** Sessions and logs.
- **Semantic:** Concepts, decisions, and durable knowledge.
- **Procedural:** Rules and runbooks.

Each tier has custom decay formulas and immunity to forgetting based on pin status and access [crates/ai-memory-store/src/decay.rs:57-61]().

Sources: [crates/ai-memory-store/src/decay.rs:57-61]()

---

### Marker File (`.ai-memory.toml`)
A project-scoped TOML file placed at the project root discovered by the agent `_lib.sh` helper. It declares the workspace name, project identifier, capture policy strategies (e.g., allowlist/denylist paths), and other settings. It is the pivotal source for scope resolution and capture filtering [crates/ai-memory-hooks/src/payload.rs:47-50]().

Sources: [crates/ai-memory-hooks/src/payload.rs:47-50]()

---

### Hook Profile
Agent-specific collections of lifecycle event scripts and support files bundled for installation. Hook profiles enable capturing the activity of diverse agent tools by wiring their event hooks to `ai-memory` ingestion endpoints [crates/ai-memory-cli/src/commands/serve.rs:15-18]().

Sources: [crates/ai-memory-cli/src/commands/serve.rs:15-18]()

---

### Schema Flavor
The JSON schema variant governing structured output from the LLM during consolidations or auto-improvement passes. Different schema flavors define expected object shapes and validation rules ensuring interoperability [crates/ai-memory-mcp/src/server.rs:26-34]().

Sources: [crates/ai-memory-mcp/src/server.rs:26-34]()

---

### Spool
A local disk-backed, persistent queue system for native `ai-memory hook` commands that are emitted asynchronously. It provides idempotency keys, retry semantics, TTL-based cleanup, and locking to ensure low-latency event capture without blocking agent hot paths [docs/ARCHITECTURE.md:53-64]().

Sources: [docs/ARCHITECTURE.md:53-64]()

---

### Workstream
A managed, cross-harness session continuity abstraction that allows agents running with different CLI tools or environments to join, resume, or continue sessions. Workstreams offer global coordination and history tracking across agent types [Cargo.toml:13-13]().

Sources: [Cargo.toml:13-13]()

---

### AI Jail
A sandbox environment invoked by `ai-memory run --yolo` that restricts the execution context to improve security and isolation. The jailed run uses environment variables for tokens and URLs, ensuring safe coupling without leaking credentials on the command line [CHANGELOG.md:101-106]().

Sources: [CHANGELOG.md:101-106]()

---

### Profile Harvest
The process of extracting workspace- and project-wide profile data from sessions and consolidations. These profiles capture habitual patterns, package manager choice, architecture styles, and test layouts, enabling seamless context passing across projects [crates/ai-memory-store/src/lib.rs:80-85]().

Sources: [crates/ai-memory-store/src/lib.rs:80-85]()

---

## Technical Components & Code Entities

### System Data Flow: From Agent Event to Wiki Page

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Lifecycle Event"]
    end

    subgraph "Code Entity Space"
        B["Hook Script (hooks/codex/session-end.sh)"]
        C["POST /hook endpoint (crates/ai-memory-hooks/src/router.rs)"]
        D["HookEnvelope (crates/ai-memory-hooks/src/payload.rs)"]
        E["WriterHandle (crates/ai-memory-store/src/writer.rs)"]
        F["SQLite DB (memory.sqlite)"]
        G["Wiki (crates/ai-memory-wiki/src/wiki.rs)"]
        H["Consolidator (crates/ai-memory-consolidate/src/lib.rs)"]
    end

    A -->|"Triggers"| B
    B -->|"HTTP POST /hook"| C
    C -->|"Parses and validates payload"| D
    D -->|"Ends async work, calls"| E
    E -->|"Writes Observation, Sessions, Handoff"| F
    E -->|"Triggers wiki write-page for session summary"| G
    G -->|"Writes Markdown file to disk"| "Filesystem"
    E -->|"Enqueues session consolidation job"| H
    H -->|"Reads observations"| F
    H -->|"Generates wiki pages and indexes"| G
    G -->|"Writes new markdown files and updates DB"| F
```

Sources: [crates/ai-memory-hooks/src/router.rs:1-35](), [docs/ARCHITECTURE.md:31-52](), [crates/ai-memory-store/src/writer.rs:1-15](), [crates/ai-memory-wiki/src/wiki.rs:1-25]()

---

### Storage Layer Architecture

```mermaid
graph LR
    subgraph "ai-memory-store Module"
        A["Store (crates/ai-memory-store/src/lib.rs)"]
        B["WriterHandle Actor (crates/ai-memory-store/src/writer.rs)"]
        C["ReaderPool (crates/ai-memory-store/src/reader.rs)"]
        D[("SQLite DB: memory.sqlite")]
    end

    A -->|"Spawns"| B
    A -->|"Creates"| C
    B -->|"Sends write commands (WriteCmd via MPSC channel)"| D
    C -->|"Executes read-only queries"| D
```

Sources: [crates/ai-memory-store/src/lib.rs:1-10](), [crates/ai-memory-store/src/reader.rs:1-8](), [docs/ARCHITECTURE.md:36-40]()

---

## Key Terms Table

| Term | Definition | Code Pointer |
|-------|------------|--------------|
| `ObservationKind` | Enum representing agent lifecycle event types like `user-prompt`, `post-tool-use`. | [crates/ai-memory-core/src/lib.rs:18-21]() |
| `AdmittedSession` | Writer-created capability object authorizing follow-up mutations on a persisted session. | [crates/ai-memory-store/src/ops.rs:40-48]() |
| `Sanitizer` | Privacy-layer removing sensitive information during ingestion before storage. | [crates/ai-memory-core/src/lib.rs:14-16]() |
| `Handoff` | DB record passing context (e.g., summary, open issues) between agent sessions for continuity. | [crates/ai-memory-core/src/lib.rs:16-18]() |
| `FTS5` | SQLite Full-Text Search engine enabling text query capabilities. | [docs/ARCHITECTURE.md:20-22]() |
| `RRF` (Reciprocal Rank Fusion) | Algorithm merging rank lists from different retrieval sources (vector + FTS5). | [crates/ai-memory-store/src/reader.rs:104-105]() |
| `Tier` | Classification of page importance/retention (Working, Episodic, Semantic, Procedural). | [crates/ai-memory-core/src/lib.rs:14-14]() |
| `Managed Workstream` | Cross-agent synchronization mechanism for managed session lifecycles across harnesses. | [crates/ai-memory-workstream/src/lib.rs:1-10]() |
| `Belief-strength confidence` | Computed confidence based on sessions supporting each version, their distinctness, and contradiction count (0-LLM). | [crates/ai-memory-store/src/lib.rs:55-55]() |
| `OKF` | Open Knowledge Format, structured YAML frontmatter metadata specification the wiki conforms to. | [crates/ai-memory-wiki/src/wiki.rs:1-10]() |

Sources: [crates/ai-memory-core/src/lib.rs:1-30](), [crates/ai-memory-store/src/ops.rs:40-48](), [docs/ARCHITECTURE.md:20-22]()

---

## Abbreviations & Acronyms

| Abbreviation | Definition | Comments / Code Pointer |
|--------------|------------|-------------------------|
| MCP | Model Context Protocol | Agent-server communication protocol [crates/ai-memory-mcp/src/server.rs:1-10]() |
| WAL | Write-Ahead Logging | SQLite mode enabling safe concurrent readers and a single writer [crates/ai-memory-store/src/lib.rs:1-7]() |
| CWD | Current Working Directory | Used during scope resolution and capture filtering [crates/ai-memory-hooks/src/router.rs:70-78]() |
| RNG | Random Number Generator | Used for bearer token generation [Cargo.toml:117-118]() |

Sources: [crates/ai-memory-mcp/src/server.rs:1-10](), [crates/ai-memory-store/src/lib.rs:1-7](), [Cargo.toml:117-118]()

---

## Extended Explanation: Connecting Natural Language Concepts to Code Entities

This diagram illustrates how the concept of "capture policy," rooted in user configuration, interfaces with data ingestion in code.

```mermaid
graph TD
    A["User workspace: .ai-memory.toml Marker File"]
    B["CapturePolicy Struct (crates/ai-memory-hooks/src/capture_policy.rs)"]
    C["Payload Sanitization (Sanitizer)"]
    D["Hook Envelope Parsing (HookEnvelope)"]
    E["Hook Router POST /hook (router.rs)"]
    F["WriterHandle WriteCmd Queue"]
    G["SQLite Observations Table"]

    A -->|"Defines capture rules"| B
    E -->|"Receives raw JSON event"| D
    D -->|"Applies CapturePolicy.allow"| B
    D -->|"Sanitizes event"| C
    C -->|"Produces cleaned observation"| F
    F -->|"Persists observation"| G
```

This shows how the marker file's capture policy defines what agent events get admitted, sanitized, and stored.

Sources: [crates/ai-memory-hooks/src/router.rs:1-40](), [crates/ai-memory-hooks/src/capture_policy.rs:1-45]()

---

## Extended Explanation: Connecting Natural Language "Memory Tiers" to Internal Data Layer

```mermaid
graph TD
    A["Wiki Page"]
    B["Page Metadata: Tier (Working, Episodic, Semantic, Procedural)"]
    C["DecaySettings & Retention Scores"]
    D["Forget-Sweep Maintenance"]
    E["SQLite Table: pages"]
    F["Search Ranking & Hybrid Retrieval"]

    A --> B
    B --> C
    C --> D
    E -->|"Page metadata rows"| A
    D -->|"Deletes or hides pages"| E
    B --> F
```

Memory tiers are assigned as metadata to wiki pages. DecaySettings compute retention scores per tier, informing the forget-sweep process to decide what pages to soft-delete or hard-delete. This metadata also influences search ranking in hybrid retrieval.

Sources: [crates/ai-memory-store/src/decay.rs:1-65](), [crates/ai-memory-mcp/src/server.rs:1-25](), [docs/ARCHITECTURE.md:1-50]()

---

# References and Sources

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [crates/ai-memory-core/src/lib.rs](crates/ai-memory-core/src/lib.rs)
- [crates/ai-memory-hooks/src/router.rs](crates/ai-memory-hooks/src/router.rs)
- [crates/ai-memory-hooks/src/capture_policy.rs](crates/ai-memory-hooks/src/capture_policy.rs)
- [crates/ai-memory-hooks/src/payload.rs](crates/ai-memory-hooks/src/payload.rs)
- [crates/ai-memory-store/src/writer.rs](crates/ai-memory-store/src/writer.rs)
- [crates/ai-memory-store/src/ops.rs](crates/ai-memory-store/src/ops.rs)
- [crates/ai-memory-store/src/reader.rs](crates/ai-memory-store/src/reader.rs)
- [crates/ai-memory-store/src/decay.rs](crates/ai-memory-store/src/decay.rs)
- [crates/ai-memory-store/src/lib.rs](crates/ai-memory-store/src/lib.rs)
- [crates/ai-memory-wiki/src/wiki.rs](crates/ai-memory-wiki/src/wiki.rs)
- [crates/ai-memory-consolidate/src/lib.rs](crates/ai-memory-consolidate/src/lib.rs)
- [crates/ai-memory-mcp/src/server.rs](crates/ai-memory-mcp/src/server.rs)
- [crates/ai-memory-workstream/src/lib.rs](crates/ai-memory-workstream/src/lib.rs)
- [crates/ai-memory-cli/src/commands/serve.rs](crates/ai-memory-cli/src/commands/serve.rs)

---

This glossary page documents all essential internal and domain-specific terminology to help engineers navigate and understand the `ai-memory` codebase effectively.