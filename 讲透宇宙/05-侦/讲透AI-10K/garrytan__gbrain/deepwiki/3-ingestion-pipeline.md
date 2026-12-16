<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · page 3 Ingestion Pipeline · fetched 2026-11-19 -->

# Ingestion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/files-and-sync-1.md](docs/architecture/key-files/files-and-sync-1.md)
- [docs/architecture/key-files/files-and-sync-2.md](docs/architecture/key-files/files-and-sync-2.md)
- [src/commands/doctor/checks/local-audits.ts](src/commands/doctor/checks/local-audits.ts)
- [src/commands/doctor/checks/purge-parks.ts](src/commands/doctor/checks/purge-parks.ts)
- [src/commands/doctor/checks/rename-identity-downgrades.ts](src/commands/doctor/checks/rename-identity-downgrades.ts)
- [src/commands/import.ts](src/commands/import.ts)
- [src/commands/sources-harden.ts](src/commands/sources-harden.ts)
- [src/commands/sources-pull-strategy.ts](src/commands/sources-pull-strategy.ts)
- [src/commands/sync/deletes.ts](src/commands/sync/deletes.ts)
- [src/commands/sync/finalize.ts](src/commands/sync/finalize.ts)
- [src/commands/sync/full.ts](src/commands/sync/full.ts)
- [src/commands/sync/imports.ts](src/commands/sync/imports.ts)
- [src/commands/sync/preflight.ts](src/commands/sync/preflight.ts)
- [src/commands/sync/renames.ts](src/commands/sync/renames.ts)
- [src/commands/sync/sync-run.ts](src/commands/sync/sync-run.ts)
- [src/core/brain-repo-durability.ts](src/core/brain-repo-durability.ts)
- [src/core/git-remote.ts](src/core/git-remote.ts)
- [src/core/markdown.ts](src/core/markdown.ts)
- [src/core/npm-squat-check.ts](src/core/npm-squat-check.ts)
- [src/core/persistence/align-stored.ts](src/core/persistence/align-stored.ts)
- [src/core/persistence/purge-parks.ts](src/core/persistence/purge-parks.ts)
- [src/core/repair/rename-identity.ts](src/core/repair/rename-identity.ts)
- [src/core/sync-identity-downgrades.ts](src/core/sync-identity-downgrades.ts)
- [src/core/sync-rename-identity.ts](src/core/sync-rename-identity.ts)
- [src/core/sync.ts](src/core/sync.ts)
- [test/brain-repo-durability.serial.test.ts](test/brain-repo-durability.serial.test.ts)
- [test/divergence-safe-pull-5429.serial.test.ts](test/divergence-safe-pull-5429.serial.test.ts)
- [test/doctor-npm-squat.test.ts](test/doctor-npm-squat.test.ts)
- [test/filing-rules-resolution.serial.test.ts](test/filing-rules-resolution.serial.test.ts)
- [test/git-remote.test.ts](test/git-remote.test.ts)
- [test/markdown.test.ts](test/markdown.test.ts)
- [test/npm-squat-check.test.ts](test/npm-squat-check.test.ts)
- [test/pathological/a18-ledger-path-text.test.ts](test/pathological/a18-ledger-path-text.test.ts)
- [test/purge-deleted-parks-v3.test.ts](test/purge-deleted-parks-v3.test.ts)
- [test/sources-pull-strategy-5429.test.ts](test/sources-pull-strategy-5429.test.ts)
- [test/sync-classic-uncommitted-7130.test.ts](test/sync-classic-uncommitted-7130.test.ts)
- [test/sync-full-committed-progress-gbra133.test.ts](test/sync-full-committed-progress-gbra133.test.ts)
- [test/sync-imports-pool-line-6366.test.ts](test/sync-imports-pool-line-6366.test.ts)
- [test/sync-inexact-rename-6729.test.ts](test/sync-inexact-rename-6729.test.ts)
- [test/sync.test.ts](test/sync.test.ts)
- [test/yaml-load-bounded-only.test.ts](test/yaml-load-bounded-only.test.ts)

</details>



The GBrain ingestion pipeline governs the lifecycle of content as it enters the system and is transformed into a rich, searchable knowledge base. This pipeline covers Markdown and code parsing, hashing for idempotency, chunking into fine-grained semantic units, vector embeddings, link and atom extraction, and durable transactional writes to the database. It supports initial bulk imports and efficient incremental sync via git changes [src/commands/import.ts:12-12](), [src/core/import-file.ts:12-12]().

This page provides a high-level overview of how these components interact. Detailed technical workings of each topic are covered in linked child pages.

---

## High-Level Workflow

Content ingestion begins typically via `importFile()` or `importFromContent()` (both in `src/core/import-file.ts`), which orchestrate parsing, hashing, chunking, embedding, and writing to persistent storage [src/commands/import.ts:12-12]().

The flow maps raw files from the file system or git sync into database entities through a chain of processing steps:

### Diagram: Ingestion Workflow Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["MarkdownFile(.md/.mdx)"]
        NL2["CodeFile(.ts/.py/.sql)"]
    end

    subgraph "src/core/import-file.ts"
        IF1["importFile()"]
        PM["parseMarkdown()"]
        CH["contentHash()"]
        PC["prepareMarkdownChunks()"]
        CC["prepareCodeChunks()"]
        EMB["embedBatchWithBackoff()"]
    end

    subgraph "CodeEntitySpace"
        DBTX["BrainEngine.transaction()"]
        PAGE["BrainEngine.putPage()"]
        CHUNKS["BrainEngine.upsertChunks()"]
        TAGS["BrainEngine.addTag()"]
    end

    NL1 --> PM
    PM --> CH
    PM --> PC
    NL2 --> CC
    PC --> EMB
    CC --> EMB
    EMB --> IF1
    IF1 --> DBTX
    DBTX --> PAGE
    DBTX --> CHUNKS
    DBTX --> TAGS
```
Sources: [src/commands/import.ts:12-12](), [src/core/import-file.ts:12-12]()

This pipeline ensures atomicity and consistency by batching page, chunk, tag, and embedding writes inside transactions.

---

## 3.1 Markdown Parsing & Import

When importing, Markdown files are parsed to extract frontmatter and split into structural body fields such as `compiled_truth` and `timeline` [src/core/markdown.ts:75-101](). Each page is assigned a stable slug using `resolveSlugForPath` or `slugifyPath` to convert paths into URL-safe canonical forms [src/core/markdown.ts:3-3]().

GBrain uses content hashing to guarantee idempotency, skipping import for unchanged content [src/commands/import.ts:45-45](). The pipeline supports checkpointing and resumable progress to avoid costly full re-imports [src/commands/import.ts:35-40]().

For full details on frontmatter parsing, tag reconciliation, and `ImportResult` statuses, see [Markdown Parsing & Import](#3.1).

Sources: [src/core/markdown.ts:75-101](), [src/core/markdown.ts:3-3](), [src/commands/import.ts:45-45](), [src/commands/import.ts:35-40]()

---

## 3.2 3-Tier Chunking System & Code Intelligence

After parsing, pages are segmented into chunks optimized for vector embedding and search:
- **Recursive Chunking:** Prose is split hierarchically on paragraphs, sentences, and tokens.
- **Code Chunking:** Source code files use tree-sitter to produce chunks with qualified symbols and structural code edges [src/core/sync.ts:80-129]().

For details on token estimation, the tree-sitter code chunker, and contextual retrieval synopses, see [3-Tier Chunking System & Code Intelligence](#3.2).

Sources: [src/core/sync.ts:80-129]()

---

## 3.3 Embedding Service & Multi-Provider Support

Vector embeddings of chunks enable semantically rich retrieval:
- Embeddings are requested in batches using `embedBatchWithBackoff()` to gracefully handle rate limits and transient errors.
- Vector reuse and caching are handled to optimize generation costs on unchanged content.

For multi-provider support, dimension probing, and adaptive batching details, see [Embedding Service & Multi-Provider Support](#3.3).

Sources: [src/commands/import.ts:47-48]()

---

## 3.4 Git Sync & Multi-Source Brains

The command `gbrain sync` scans repositories, generating manifests of file changes (`git diff --name-status -M`) [src/commands/sync/preflight.ts:24-24](), [src/core/sync.ts:131-140](). Diff entries flow through `buildSyncManifest()` which classifies changes and filters syncable files via `isSyncable()` [test/sync.test.ts:12-20](), [test/sync.test.ts:87-93](). The `confirmRenameIdentities` function handles inexact Git renames to ensure page identity is maintained correctly [src/core/sync-rename-identity.ts:6-29](), [test/sync-inexact-rename-6729.test.ts:1-8]().

### Diagram: Git Sync Flow & Code Entity Space
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        GIT["GitWorkingTreeFiles"]
    end

    subgraph "src/core/sync.ts"
        SM["buildSyncManifest()"]
        CRI["confirmRenameIdentities()"]
        IS["isSyncable()"]
        PS["pathToSlug()"]
    end

    subgraph "CodeEntitySpace"
        DEL["BrainEngine.deletePage()"]
        IMP["importFile()"]
    end

    GIT --> SM
    SM --> CRI
    CRI --> IS
    IS --> PS
    PS --> DEL
    PS --> IMP
```
Sources: [src/commands/sync/preflight.ts:24-24](), [src/core/sync.ts:131-140](), [test/sync.test.ts:12-20](), [test/sync.test.ts:87-93](), [src/core/sync-rename-identity.ts:6-29](), [test/sync-inexact-rename-6729.test.ts:1-8]()

For incremental vs. full sync topologies, TTL locks, and multi-source federation, see [Git Sync & Multi-Source Brains](#3.4).

---

## 3.5 Link Extraction, Atoms & Facts Extraction

Beyond content storage, GBrain extracts semantic links and structured facts:
- Link extraction (`extractEntityRefs`, wikilinks) deterministically resolves inter-page references.
- Fact and atom extraction pipelines parse hidden rows and conversation facts [src/commands/doctor/checks/local-audits.ts:10-11]().

For details on precise extractors and link resolution rules, see [Link Extraction, Atoms & Facts Extraction](#3.5).

Sources: [src/commands/doctor/checks/local-audits.ts:10-11]()

---

## Transactional Persistence & Verification

All entity updates for a single page import run inside a transaction to ensure atomicity, coupled with post-write read-back verification guards to prevent desyncs.

| Entity | Action | Code / Test Reference |
|---|---|---|
| **Page** | `importManagedFile` | Engine call from import: `importManagedFile(engine, ...)` [src/commands/import.ts:45-45]() |
| **Transaction** | `engine.transaction` | `engine.transaction(async tx => ...)` [src/core/engine.ts:10-10]() |
| **Verification** | `readPageSnapshot` | Read-back verification guard |

Sources: [src/commands/import.ts:45-45](), [src/core/engine.ts:10-10]()

---

For implementation detail, configuration, and error handling, consult the respective child pages:

- [Markdown Parsing & Import](#3.1)
- [3-Tier Chunking System & Code Intelligence](#3.2)
- [Embedding Service & Multi-Provider Support](#3.3)
- [Git Sync & Multi-Source Brains](#3.4)
- [Link Extraction, Atoms & Facts Extraction](#3.5)

---

