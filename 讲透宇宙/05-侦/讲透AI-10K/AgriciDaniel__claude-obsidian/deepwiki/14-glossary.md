<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-obsidian · page 14 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SHA256SUMS](SHA256SUMS)
- [bin/setup-retrieve.sh](bin/setup-retrieve.sh)
- [claude_obsidian/transaction.py](claude_obsidian/transaction.py)
- [scripts/boundary-score.py](scripts/boundary-score.py)
- [scripts/contextual-prefix.py](scripts/contextual-prefix.py)
- [skills/wiki-retrieve/SKILL.md](skills/wiki-retrieve/SKILL.md)
- [tests/test_boundary_score.py](tests/test_boundary_score.py)
- [tests/test_contracts.py](tests/test_contracts.py)

</details>



This page defines the technical terms, jargon, and domain-specific concepts used throughout the `claude-obsidian` v2.x codebase. It serves as a reference for onboarding engineers to understand the implementation details, data flow, and transaction safety of the system.

## Core Transactional & Filesystem Jargon

### MutationLock
A process-held lock that ensures only one agent or script can mutate the vault at a time.
*   **Implementation**: A file-descriptor-based lock located at `.vault-meta/mutation.lock` [claude_obsidian/transaction.py:66-66](). It is managed by the `MutationLock` class [claude_obsidian/transaction.py:240-240]().

### apply_bundle & inspect_bundle
The two primary entry points for the transaction engine. `inspect_bundle` generates a JSON plan of proposed changes [claude_obsidian/transaction.py:1005-1005](), while `apply_bundle` executes that plan if the `approval_sha256` matches [claude_obsidian/transaction.py:1174-1174]().

### Transaction Schemas
The codebase uses three primary JSON schemas to ensure structural integrity:
*   **BUNDLE_SCHEMA**: Defines the proposed operations (writes, deletes) [claude_obsidian/transaction.py:41-41]().
*   **JOURNAL_SCHEMA**: Defines the structure of the durable on-disk journal used for recovery [claude_obsidian/transaction.py:43-43]().
*   **RESULT_SCHEMA**: Defines the structure of the execution report returned to the caller [claude_obsidian/transaction.py:42-42]().

### dirfd Confinement
A security and reliability feature where filesystem operations are performed relative to a directory file descriptor (`dirfd`) rather than using absolute paths [claude_obsidian/transaction.py:37-38](). This prevents symlink escapes and ensures all operations stay within the vault root [claude_obsidian/transaction.py:1051-1051]().

### Portable-Filesystem Rules
A set of constraints enforced on every platform to ensure a vault created on Linux/macOS works on Windows.
*   **UNPORTABLE_WRITE_PATH**: A validation error raised if a path contains Windows-reserved characters (`:<>|?*"`) or device names (`CON`, `NUL`, etc.) [claude_obsidian/transaction.py:203-218]().
*   **UNSUPPORTED_PLATFORM**: A refusal message (exit 2) issued when mutation is attempted on a platform without directory-descriptor confinement (e.g., native Windows without WSL) [CHANGELOG.md:52-56]().

### CRLF & NFC Normalization
*   **O_BINARY**: Used during file reads to ensure hashes are calculated byte-exactly, preventing false mismatches on Windows [CHANGELOG.md:34-36]().
*   **NFC Normalization**: Used for path keys and frontmatter to ensure Unicode consistency across different operating systems [claude_obsidian/transaction.py:21-21](), [claude_obsidian/transaction.py:200-200]().

---

## Knowledge Loop & Retrieval Terminology

### Content-Addressed Capture
The process of ingesting sources into `.raw/` where the filename is derived from the content hash [claude_obsidian/capture.py:1-10](). This ensures immutability and prevents duplicate storage of the same source material [README.md:45-46]().

### Retrieval Pipeline
An extension system that builds a local search index.
*   **BM25 Index**: A lexical search index built over wiki chunks [scripts/bm25-index.py:1-15]().
*   **Contextual Prefix**: A 1-2 sentence summary generated for every chunk to improve retrieval quality [scripts/contextual-prefix.py:4-9]().
*   **Nomic v2 MoE**: The default Mixture-of-Experts model used for cosine reranking via Ollama [skills/wiki-retrieve/SKILL.md:71-74]().
*   **Reranking**: The process of re-ordering BM25 candidates using vector similarity [scripts/rerank.py:1-10]().

### Source & Claim Ledgers
Structured JSON files (`wiki/meta/ledgers/`) that track the provenance of knowledge.
*   **SOURCE_SCHEMA**: Tracks the origin (URL, file), author, and authority of a source [claude_obsidian/ledgers.py:1-20]().
*   **CLAIM_SCHEMA**: Tracks individual factual claims, their evidence relations (**supports**, **contradicts**, **context**), and assessment state (**accepted**, **provisional**, etc.) [claude_obsidian/ledgers.py:1-20]().
*   **LedgerValidationError**: Raised when ledger entries violate the defined schema [claude_obsidian/ledgers.py:22-22]().

---

## Product Contracts & Capabilities

### Capability Tier
Capabilities are categorized into **core** (essential), **extension** (optional), and **reference** (documentation only) [config/capabilities.json:1-10]().

### Product Contract
A JSON document (`config/product-contract.json`) that defines the system's promises regarding privacy (local-first), compatibility, and release gates [tests/test_contracts.py:81-103]().

### Write Scope & Confirmation Policy
Each skill defines its `write_scope` (which files it can touch) and its `confirmation_policy` (whether it requires user approval for destructive changes) [config/capabilities.json:1-10](), [tests/test_contracts.py:168-186]().

---

## DragonScale Memory Terminology

DragonScale is an optional extension that adds principled memory management [docs/dragonscale-guide.md:1-10]().

### Deterministic Page Addresses
A convention where every page receives a stable ID (e.g., `address: c-000042`) [scripts/contextual-prefix.py:40-44]().
*   **c- prefix**: Creation-order counter [scripts/contextual-prefix.py:44-44]().
*   **l- prefix**: Legacy page [scripts/contextual-prefix.py:57-57]().
*   **address-counter.txt**: Tracks the next available ID [claude_obsidian/transaction.py:101-101]().

### Semantic Tiling
Embedding-based linting to flag duplicate content.
*   **Tiling Bands**: Cosine similarity thresholds (Error ≥0.90, Review ≥0.80) [CHANGELOG.md:134-136]().
*   **tiling-cache.json**: Caches embeddings to reduce Ollama calls [Makefile:62-62]().

### Boundary-First Autoresearch
*   **Boundary Score**: `(out_degree - in_degree) * Recency_Decay` [scripts/boundary-score.py:7-18]().
*   **Frontier Pages**: Pages with high out-degree but low in-degree, representing the "edge" of the vault [scripts/boundary-score.py:16-18]().
*   **Agenda Control**: Autonomous selection of research topics based on boundary scores [scripts/boundary-score.py:20-22]().

---

## Diagrams

### Diagram: Natural Language Space to Code Entity Space (Commands)
This diagram maps user intent to the specific Python core and skill entities.

```mermaid
graph TD
    User["User Command (e.g. /wiki-ingest)"] -- "Triggers" --> Skill["skills/wiki-ingest/SKILL.md"]
    Skill -- "Calls" --> Capture["claude_obsidian/capture.py"]
    Capture -- "Prepares" --> Bundle["BUNDLE_SCHEMA (JSON)"]
    Bundle -- "Processed by" --> Engine["claude_obsidian/transaction.py"]
    Engine -- "Checks" --> MutationLock[".vault-meta/mutation.lock"]
    Engine -- "Writes" --> Journal["JOURNAL_SCHEMA (JSON)"]
    Engine -- "Updates" --> Vault["wiki/ & .raw/"]
```
Sources: [claude_obsidian/transaction.py:41-43](), [claude_obsidian/capture.py:1-10](), [README.md:161-166]().

### Diagram: DragonScale State & Logic Mapping
This diagram bridges the DragonScale concepts to the scripts and state files that implement them.

```mermaid
graph LR
    subgraph "Mechanism 2: Addressing"
        AddrScript["scripts/allocate-address.sh"] -- "Increments" --> CounterFile[".vault-meta/address-counter.txt"]
        AddrScript -- "Guarded by" --> AddrLock[".vault-meta/.address.lock"]
    end

    subgraph "Mechanism 3: Tiling"
        TilingScript["scripts/tiling-check.py"] -- "Consults" --> Thresholds[".vault-meta/tiling-thresholds.json"]
        TilingScript -- "Uses" --> Ollama["OLLAMA_URL"]
        TilingScript -- "Updates" --> CacheFile["tiling-cache.json"]
    end

    subgraph "Mechanism 4: Autoresearch"
        BoundaryScript["scripts/boundary-score.py"] -- "Calculates" --> Score["Boundary Score"]
        BoundaryScript -- "Ranks" --> Frontier["Frontier Pages"]
    end
```
Sources: [claude_obsidian/transaction.py:77-87](), [scripts/boundary-score.py:7-18](), [scripts/contextual-prefix.py:107-111](), [Makefile:53-65]().

Sources: [claude_obsidian/transaction.py:1-238](), [claude_obsidian/ledgers.py:1-30](), [scripts/boundary-score.py:1-111](), [scripts/contextual-prefix.py:1-145](), [CHANGELOG.md:1-136](), [skills/wiki-retrieve/SKILL.md:1-119](), [tests/test_contracts.py:1-186]().