<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [VERSION](VERSION)
- [docs/architecture/canonical-writers.tsv](docs/architecture/canonical-writers.tsv)
- [docs/architecture/key-files/commands-2-continued.md](docs/architecture/key-files/commands-2-continued.md)
- [docs/architecture/key-files/commands-2.md](docs/architecture/key-files/commands-2.md)
- [docs/architecture/key-files/core-persistence-continued.md](docs/architecture/key-files/core-persistence-continued.md)
- [docs/architecture/key-files/core-persistence.md](docs/architecture/key-files/core-persistence.md)
- [docs/architecture/key-files/core-utilities-2.md](docs/architecture/key-files/core-utilities-2.md)
- [docs/architecture/key-files/google-and-loops-continued.md](docs/architecture/key-files/google-and-loops-continued.md)
- [docs/architecture/key-files/persistence-stalls.md](docs/architecture/key-files/persistence-stalls.md)
- [docs/architecture/key-files/providers.md](docs/architecture/key-files/providers.md)
- [docs/architecture/system-of-record.md](docs/architecture/system-of-record.md)
- [docs/guides/error-codes.md](docs/guides/error-codes.md)
- [docs/guides/live-sync.md](docs/guides/live-sync.md)
- [docs/guides/repair.md](docs/guides/repair.md)
- [docs/guides/troubleshooting.md](docs/guides/troubleshooting.md)
- [docs/guides/write-refusals.md](docs/guides/write-refusals.md)
- [llms-full.txt](llms-full.txt)
- [package.json](package.json)
- [scripts/module-size-limits.tsv](scripts/module-size-limits.tsv)
- [scripts/page-body-readers-baseline.tsv](scripts/page-body-readers-baseline.tsv)
- [src/commands/config.ts](src/commands/config.ts)
- [src/commands/embed.ts](src/commands/embed.ts)
- [src/commands/repair.ts](src/commands/repair.ts)
- [src/core/behavior-change-notice.ts](src/core/behavior-change-notice.ts)
- [src/core/cli-flag-registry.generated.ts](src/core/cli-flag-registry.generated.ts)
- [src/core/config.ts](src/core/config.ts)
- [src/core/embed-stale.ts](src/core/embed-stale.ts)
- [src/core/error-registry.ts](src/core/error-registry.ts)
- [src/core/persistence/prepared-maintenance.ts](src/core/persistence/prepared-maintenance.ts)
- [src/core/persistence/preview-approval.ts](src/core/persistence/preview-approval.ts)
- [src/core/repair/core.ts](src/core/repair/core.ts)
- [src/core/repair/registry.ts](src/core/repair/registry.ts)
- [src/core/sync-config-keys.ts](src/core/sync-config-keys.ts)
- [src/core/wire-skew.ts](src/core/wire-skew.ts)
- [test/embed.serial.test.ts](test/embed.serial.test.ts)
- [test/error-registry-6317-contract.test.ts](test/error-registry-6317-contract.test.ts)
- [test/fix-wave-5-integration.test.ts](test/fix-wave-5-integration.test.ts)
- [test/fixtures/goldens/exports/runtime.json](test/fixtures/goldens/exports/runtime.json)
- [test/fixtures/goldens/exports/types.json](test/fixtures/goldens/exports/types.json)
- [test/postgres-unit-arms.txt](test/postgres-unit-arms.txt)
- [test/repair-explicit-only.test.ts](test/repair-explicit-only.test.ts)
- [test/sync-config-keys-6712.test.ts](test/sync-config-keys-6712.test.ts)

</details>



This glossary provides definitions for technical terms, architectural patterns, domain-specific jargon, and abbreviations used across the GBrain codebase. It is designed to help engineers and contributors understand terminology alongside key code entities, implementation details, and data flows.

Sources: [CLAUDE.md:1-8](), [docs/architecture/KEY_FILES.md:1-5]()

---

## Core Concepts & Architectural Jargon

### Brains vs. Sources
GBrain knowledge is organized along two orthogonal axes that both users and agents must navigate to prevent query misrouting:

- **Brain (`--brain`, `GBRAIN_BRAIN_ID`)**: Represents WHICH DATABASE instance is accessed. A personal brain (`host`) can mount additional team-published brains, each with independent database files and access policies, via `gbrain mounts add` [llms-full.txt:26-29]().
- **Source (`--source`, `GBRAIN_SOURCE`)**: Represents WHICH REPO OR NAMESPACE inside the database. A single brain holds multiple sources (such as `wiki`, `gstack`, `openclaw`, or `essays`), scoping page slugs and search visibility [llms-full.txt:30-33]().

Sources: [llms-full.txt:26-33](), [src/core/config.ts:1-25]()

---

### BrainEngine Interface
The pluggable interface encapsulating all knowledge storage and retrieval operations in GBrain, abstracting database specifics from the core business logic layer.

- **Implementations:**
  - `PostgresEngine`: Production backend utilizing Supabase or standard PostgreSQL, supporting hybrid search and advanced vector indexing [src/core/postgres-engine.ts:1-114]().
  - `PGliteEngine`: Embedded WASM-based Postgres engine for local, zero-config deployments and agent sandboxes [src/core/pglite-engine.ts:1-116]().
- **Key Responsibilities:** Page CRUD (`getPage`, `putPage`), search execution (`searchKeyword`, `searchVector`), link management (`addLinksBatch`), schema migrations (`initSchema`), background task handling, and maintenance operations.

**Summary Mermaid Diagram: BrainEngine Implementations**

```mermaid
graph LR
  BE[BrainEngine Interface] --> PG[PostgresEngine]
  BE --> PGL[PGliteEngine]

  PG ---|Uses PostgreSQL + pgvector| DBPG[(Supabase/Postgres DB)]
  PGL ---|Embedded WASM Postgres| DBPGL[(Local PGLite DB)]
```

Sources: [src/core/engine.ts:241-320](), [src/core/postgres-engine.ts:1-114](), [src/core/pglite-engine.ts:1-116]()

---

### Compiled Truth
The "Above the Line" content in a GBrain page: the AI-generated, current best-knowledge snapshot representing the canonical state of an entity.

- Stored within the `compiled_truth` JSONB column of the `pages` table [test/fixtures/goldens/exports/types.json:47-52]().
- Written through ingestion or import pipelines such as `put_page` [test/fixtures/goldens/exports/types.json:77-78]().
- Provides stable, deterministic knowledge without temporal noise from historical timeline entries.
- Acts as the main source of truth for agents and queries requiring fresh, synthesized knowledge.

Sources: [llms-full.txt:3-4](), [test/fixtures/goldens/exports/types.json:47-52](), [test/fixtures/goldens/exports/types.json:77-78]()

---

### Timeline
The "Below the Line" section of a page capturing a reverse-chronological sequence of parsed events, observations, and historical evidence.

- Stored in the `timeline` column of the `pages` table and broken out into structured chunks in `timeline_entries` [test/fixtures/goldens/exports/types.json:62-63]().
- Acts as an append-only provenance log for tracking how an entity's state evolved over time.
- Timeline entries include granular observations, source references, and interactions often extracted asynchronously by Minions.

Sources: [llms-full.txt:3-4](), [test/fixtures/goldens/exports/types.json:62-63]()

---

### Takes vs. Facts
An epistemological distinction essential to GBrain's knowledge model:

- **Takes:** Subjective, attributed claims, betting-like annotations or opinions that carry confidence scores and can be graded over time. They are managed via calibration workflows (`propose_takes`, `grade_takes`) to evaluate claim quality and alignment.
- **Facts:** Objective, structured data points representing verified real-world events or metrics, ingested from external sources or extracted deterministically from content.

This distinction enables nuanced reasoning about certainty, contradictions, and confidence in knowledge.

Sources: [test/fixtures/goldens/exports/types.json:61-62](), [test/fixtures/goldens/exports/types.json:74-75]()

---

### Atoms
Extracted atomic concepts, entity mentions, and relationship nodes derived from raw page text during ingestion and Minions-driven background cycles.

- Processed via the `extract-atoms` pipeline to represent fine-grained concepts for link resolution and graph traversal.
- Atoms enable structured knowledge graphs beyond raw pages or chunks.
- Often populated after initial ingestion by scanning text for entity references, wikilinks, and typed extractions.

Sources: [test/fixtures/goldens/exports/types.json:61-62](), [test/fixtures/goldens/exports/types.json:74-75]()

---

### Schema Packs
Versioned collections of taxonomies, database schema migrations, and mutation policies defining structural capabilities and content types inside a brain.

- The core packs like `gbrain-base-v2` define fundamental page types, tags, and feature enabling.
- Schema packs govern which fields can be set, default behaviors, and expected invariants, ensuring backward compatibility and upgrade paths for brain storage.
- Managed in the subsystem around `ops/schema-packs.ts`.

Sources: [src/core/cli-flag-registry.generated.ts:21-22]()

---

### Storage Tiers & Phantom Redirects
GBrain manages binary files (attachments, images, blobs) with multi-tier storage lifecycles to balance performance and cost:

- **Storage Tiers (`gbrain.yml`)**:
  - **db_tracked**: Metadata indexed in Postgres (with file hashes, paths) but content stored externally (e.g., S3, Supabase storage).
  - **db_only**: Content tracked only within the database or locally with no external mirroring.
- **Phantom Redirects**: When files migrate from local to remote storage, breadcrumb `.redirect` marker files are left in the original paths, transparently redirecting resolution calls without user disruption.

This tiered approach facilitates transparent backend changes and efficient large file handling.

Sources: [docs/architecture/key-files/core-persistence.md:1-10]()

---

### Knobs Hash
A composite cache invalidation hash capturing dynamic search configuration parameters, relevance weights, reranking flags, and AI model settings:

- Used to invalidate search caches if parameters like ranking knobs or expansion modes change.
- Cached consistently during query processing to guarantee deterministic retrieval behavior.
- Included in hybrid search and reranking layers to detect stale cache entries and trigger recomputations.

Sources: [llms-full.txt:42-49](), [src/core/cli-flag-registry.generated.ts:21-22]()

---

### Ratchets
Automated quality gates and resource usage guards implemented via CI scripts and tooling to prevent regression in the codebase:

- Includes ratchets on module sizes, exported symbols, wasm bundle embedding, API shape changes, and privacy constraints.
- For example, `scripts/module-size-limits.tsv` defines ceilings for module sizes, enforced by `scripts/check-module-size.sh` [scripts/module-size-limits.tsv:1-5]().
- Guard repository hygiene and maintain compatibility with ecosystem contracts.

Sources: [scripts/module-size-limits.tsv:1-5](), [package.json:1-117]()

---

### Segmented Storage
A storage optimization for very large pages where the page body is split into multiple segments. This allows for more efficient updates and retrieval of parts of a large page without loading the entire content into memory.

- **Implementation**: Large pages are broken down into `page_segments` rows, each storing a portion of the page's content.
- **Benefits**: Reduces memory footprint for operations on large pages, improves write performance for append-only updates, and enables more granular caching.
- **Example**: `test/large-pages/append-concurrency.test.ts` demonstrates how segmented pages are handled during appends and re-embedding.

Sources: [test/large-pages/append-concurrency.test.ts:1-10](), [test/large-pages/chunk-retirement-plan.test.ts:1-10]()

---

### Native Locks
A C++ N-API module (`src/native/locks.cc`) providing cross-process locking mechanisms, primarily used for `PGLiteEngine` to ensure single-writer consistency across multiple GBrain processes.

- **Purpose**: Prevents data corruption when multiple GBrain instances or CLI commands attempt to write to the same PGLite database file concurrently.
- **Mechanism**: Utilizes platform-specific IPC primitives (e.g., named pipes on Windows, `flock` on Unix-like systems) to acquire and release file-based locks.
- **Integration**: Exposed to TypeScript via `src/core/pglite-lock.ts` and used by `PGLiteEngine` for its `acquireLock` and `releaseLock` methods.

Sources: [package.json:44-44]()

---

## Protocols, APIs & Agent Integrations

### Contract-First Operations
All system capabilities and data mutation methods are declared centrally in `src/core/operations.ts`.

- Enables automatic CLI command generation and Model Context Protocol (MCP) server tool exposure.
- Enforces operation scopes (`read`, `write`, `admin`) and runtime security boundaries like source-scoping and trust context (`remote` flag).
- Supports modular operation clusters: pages, search, takes, tags, links, timeline, skills, jobs, calibration, and more.

Sources: [src/core/cli-flag-registry.generated.ts:16-17](), [llms-full.txt:40-45]()

---

### MEMORY_VERBS v1
The frozen protocol defining seven core ambient memory verbs for brain-agent conversation:

- Verbs: `recall`, `remember`, `entity`, `synthesize`, `forget`, `context_pack`, and `delta`.
- Protocol version `1` (Cathedral 1) ensures backward compatibility.
- Implemented mainly in `src/core/verbs.ts` and exposed as a distinct surface slice via the MCP server with flag `--surface verbs`.
- Enable agents to do efficient context management and manage episodic memory states.

Sources: [llms-full.txt:41-42]()

---

### MCP Surface Modes
The Model Context Protocol server supports configurable surface exposure profiles for agents:

- **Full**: All system operations and commands available.
- **Starter**: Subset optimized for onboarding or minimal initial agent toolset.
- **Verbs**: Restricts access exclusively to MEMORY_VERBS v1 for lightweight context operations.
- Modes adjust the set of auto-exposed tools and affect client initialization.

Sources: [llms-full.txt:41-42]()

---

### Retrieval Reflex
A deterministic, per-turn context injection mechanism embedded within MCP server tool dispatch:

- Automatically injects relevant entity pointers, ambient memory snippets, and other grounding facts into the prompt context used by LLM calls.
- Designed to stabilize AI response grounding and reduce per-turn lookup costs.
- Implemented in `src/mcp/server.ts` with hooks triggering before tool invocation.

Sources: [llms-full.txt:41-42]()

---

### Minions Background Job Queue
A Postgres-native asynchronous task queue managing distributed background work:

- `MinionQueue`: Responsible for job enqueuing, prioritization, and transactional consistency.
- `MinionWorker`: Executes job handlers with lock management, stall detection, timeouts, and idempotency guarantees.
- Supports job dependencies, parent-child DAGs, and backpressure controls.

Minions enable asynchronous maintenance, extraction, enrichment, and batch processing.

Sources: [package.json:20-20]()

---

## Technical Terms & Jargon Reference Table

| Term | Definition | Code Pointer |
|---|---|---|
| **Brain** | Physical database instance (Postgres DB or PGLite directory) housing multiple sources. | [llms-full.txt:26-29]() |
| **Source** | Logical repository namespace inside a Brain, partitioning slugs and access scopes. | [llms-full.txt:30-33]() |
| **Slug** | Unique URL-safe page identifier, validated as lowercase alphanumeric segments separated by `/`. | [test/fixtures/goldens/exports/types.json:77-78]() |
| **Compiled Truth** | Synthesized AI-generated best knowledge snapshot of an entity stored above the line. | [test/fixtures/goldens/exports/types.json:47-52]() |
| **Timeline** | Append-only chronological log of events and evidence stored below the line. | [test/fixtures/goldens/exports/types.json:62-63]() |
| **Takes** | Attributed, gradeable claims expressing author opinion, managed via calibration workflows. | [test/fixtures/goldens/exports/types.json:61-62]() |
| **Facts** | Objective, structured data points representing verified real-world events or metrics. | [test/fixtures/goldens/exports/types.json:74-75]() |
| **Atoms** | Extracted atomic concepts and entity relationship nodes derived from parsed page text. | [test/fixtures/goldens/exports/types.json:61-62]() |
| **Schema Packs** | Versioned configuration bundles defining taxonomies and database migration policies. | [src/core/cli-flag-registry.generated.ts:21-22]() |
| **Knobs Hash** | Composite cache invalidation hash tracking search configuration parameters and weights. | [src/core/cli-flag-registry.generated.ts:21-22]() |
| **Ratchets** | Automated test and bundle size gates preventing regressions in repository structure. | [scripts/module-size-limits.tsv:1-5]() |
| **Segmented Storage** | Storing large page bodies in multiple database rows (`page_segments`) for efficiency. | [test/large-pages/append-concurrency.test.ts:1-10]() |
| **Native Locks** | Cross-process locking mechanism for PGLite using a C++ N-API module. | [package.json:44-44]() |
| **Minions** | Postgres-native asynchronous background job queue and worker supervision system. | [package.json:20-20]() |
| **MEMORY_VERBS v1** | Frozen v1 protocol verbs (`recall`, `remember`, `entity`, `synthesize`, `forget`, etc.). | [llms-full.txt:41-42]() |
| **Retrieval Reflex**| MCP server feature injecting deterministic entity references per tool turn for grounding. | [llms-full.txt:41-42]() |
| **Trust Boundary** | `OperationContext.remote` boolean distinguishing trusted CLI callers from untrusted MCP agents. | [llms-full.txt:46-58]() |
| **Maintenance Authority** | Durable write authority for persistence operations, checking caller grants and scopes. | [src/core/persistence/prepared-maintenance.ts:1-10]() |
| **Claim Leases** | Mechanisms for acquiring exclusive or shared locks on resources (e.g., sources, worktrees) to prevent concurrent modifications. | [test/claim-lease-holder-only-6712.test.ts:1-10]() |
| **Sync Lanes/Holds** | Managed sync execution engine's internal queues and mechanisms to pause or defer processing of sync items. | [test/postgres-unit-arms.txt:124-125]() |
| **Graduation** | The process of migrating a PGLite brain to a Postgres brain, involving inventory, copying, verification, and custody transfer. | [test/postgres-unit-arms.txt:102-109]() |
| **Explicit-Only Repairs** | Remediation actions that require explicit user approval or confirmation before execution, often for sensitive data modifications. | [src/core/repair/core.ts:1-10]() |
| **Write Refusals** | Conditions under which a write operation is rejected by the persistence layer, often due to revision conflicts, invalid state, or security policies. | [docs/guides/write-refusals.md:1-5]() |

Sources: [llms-full.txt:26-58](), [src/core/cli-flag-registry.generated.ts:21-22](), [scripts/module-size-limits.tsv:1-5](), [package.json:20-20](), [llms-full.txt:41-42](), [test/claim-lease-holder-only-6712.test.ts:1-10](), [test/postgres-unit-arms.txt:124-125](), [test/postgres-unit-arms.txt:102-109](), [src/core/repair/core.ts:1-10](), [docs/guides/write-refusals.md:1-5](), [test/large-pages/append-concurrency.test.ts:1-10](), [package.json:44-44](), [test/fixtures/goldens/exports/types.json:77-78](), [test/fixtures/goldens/exports/types.json:47-52](), [test/fixtures/goldens/exports/types.json:62-63](), [test/fixtures/goldens/exports/types.json:61-62](), [test/fixtures/goldens/exports/types.json:74-75](), [src/core/persistence/prepared-maintenance.ts:1-10]()

---

## Data Flow Diagrams

### Natural Language Query to Core Operations Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["User Query Text"]
        QueryIntent["src/core/search/expansion.ts: expandQuery()"]
        RRFLogic["src/core/search/hybrid.ts: hybridSearch()"]
    end

    subgraph "CodeEntitySpace"
        Ops["src/core/cli-flag-registry.generated.ts: CLI_FLAG_REGISTRY"]
        KeywordSearch["test/fixtures/goldens/exports/types.json: countKeywordPages()"]
        VectorSearch["test/fixtures/goldens/exports/types.json: searchVector()"]
        EmbedCol["src/commands/embed.ts: embed()"]
        SQLRanking["test/fixtures/goldens/exports/types.json: getAdjacencyBoosts()"]
        DedupLayer["test/fixtures/goldens/exports/types.json: dedupResults()"]
    end

    UserQuery --> QueryIntent
    QueryIntent --> RRFLogic
    RRFLogic --> Ops
    Ops --> EmbedCol
    Ops --> KeywordSearch
    Ops --> VectorSearch
    KeywordSearch --> SQLRanking
    VectorSearch --> SQLRanking
    SQLRanking --> DedupLayer
    DedupLayer --> SearchResults["SearchResult[]"]
```

This diagram bridges natural language query ingestion through query expansion and Reciprocal Rank Fusion (RRF) into core operations, embedding column resolution, and dual-path search execution with layered deduplication.

Sources: [src/core/cli-flag-registry.generated.ts:16-17](), [test/fixtures/goldens/exports/types.json:70-71](), [test/fixtures/goldens/exports/types.json:98-99](), [src/commands/embed.ts:1-10](), [test/fixtures/goldens/exports/types.json:70-71]()

---

### Content Ingestion & Parsing Pipeline

```mermaid
sequenceDiagram
    participant Agent as "AI Agent / CLI"
    participant Ops as "src/core/cli-flag-registry.generated.ts: CLI_FLAG_REGISTRY"
    participant Import as "test/fixtures/goldens/exports/types.json: importFromContent()"
    participant Embed as "src/commands/embed.ts: embed()"
    participant Engine as "test/fixtures/goldens/exports/types.json: BrainEngine"

    Agent->>Ops: "Send slug + Markdown payload"
    Ops->>Import: "Parse frontmatter & split compiled truth / timeline"
    Import->>Embed: "Generate vector embeddings for content chunks"
    Embed-->>Import: "Return normalized embedding vectors"
    Import->>Engine: "Execute transactional page and chunk write"
    Engine->>Engine: "Store page, chunks, timeline entries, and graph links"
    Engine-->>Ops: "Return ImportResult status and IDs"
    Ops-->>Agent: "Return Operation Response"
```

The ingestion flow transforms raw Markdown text into structured pages, chunks, and vector embeddings through transactional engine writes.

Sources: [src/core/cli-flag-registry.generated.ts:16-17](), [test/fixtures/goldens/exports/types.json:70-71](), [src/commands/embed.ts:1-10]()

---

## Notes on the Trust Boundary (`remote` Flag)

GBrain enforces a strict trust boundary separating local operators from remote AI clients:

- **`OperationContext.remote`**: A required boolean property on every execution context, distinguishing trusted local CLI callers (`remote: false`) from untrusted agent-facing MCP/HTTP clients (`remote: true`) [llms-full.txt:46-58]().
- Trusted callers typically initiate from direct CLI use (`src/cli.ts`) while remote callers come from MCP requests or HTTP agents (`src/mcp/server.ts`).
- Security-sensitive operations (e.g., file uploads, shell job spawning, access to protected credentials) apply tightened validation or deny requests from untrusted contexts.
- This fail-closed boundary preserves brain integrity and enforces strict source scoping in reads and writes.

Sources: [llms-full.txt:46-58]()

---

# End of Glossary