<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-obsidian · page 3 Python Core (claude_obsidian/) · fetched 2026-11-19 -->

# Python Core (claude_obsidian/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CITATION.cff](CITATION.cff)
- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SHA256SUMS](SHA256SUMS)
- [claude_obsidian/__init__.py](claude_obsidian/__init__.py)

</details>



The `claude_obsidian/` directory contains the standard-library Python core of the system. This package is designed with a **fail-closed philosophy**, ensuring that vault mutations are only performed within a strictly validated transaction lifecycle [claude_obsidian/__init__.py:1-6](). It has no third-party runtime dependencies, ensuring portability across Claude Code, Gemini CLI, and other agent runtimes [claude_obsidian/__init__.py:3-5]().

### Design Philosophy: The Fail-Closed Boundary

The core serves as the enforcement layer between the LLM (Natural Language Space) and the Obsidian Vault (Code/Filesystem Space). Every operation that modifies the vault must pass through the `TransactionEngine`, which validates the state before and after execution to prevent data loss or corruption [claude_obsidian/transaction.py:1-10]().

#### Natural Language to Code Entity Mapping

The following diagram bridges how high-level agent requests map to specific Python modules and their primary entry points.

**Core Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent)"
        A["'Ingest this URL'"]
        B["'Check for broken links'"]
        C["'Save this synthesis'"]
    end

    subgraph "Code Entity Space (claude_obsidian/)"
        A --> |"calls"| D["capture.py: capture_to_raw()"]
        B --> |"calls"| E["lint_engine.py: lint_vault()"]
        C --> |"calls"| F["transaction.py: apply_bundle()"]
        
        D --> G["Raw Payload (.raw/)"]
        E --> H["Lint Report"]
        F --> I["Vault Mutation (wiki/)"]
    end

    subgraph "Supporting Utilities"
        F --> J["checkpoint.py: create_checkpoint()"]
        F --> K["ledgers.py: validate_ledger()"]
    end
```
Sources: [claude_obsidian/capture.py:1-10](), [claude_obsidian/lint_engine.py:1-10](), [claude_obsidian/transaction.py:1-15](), [claude_obsidian/checkpoint.py:1-5]().

---

### Core Modules & Sub-systems

The Python core is partitioned into specialized modules, each handling a specific domain of the vault lifecycle.

#### Transaction Engine
The `transaction.py` module is the heart of the core. it implements a five-step lifecycle: **Lock → Expand → Prepare → Journal → Apply**. It uses a `MutationLock` to prevent concurrent writes and provides a `_restore_journal` mechanism for rollback in case of failure [claude_obsidian/transaction.py:100-150]().
*   **For details, see [Transaction Engine](#3.1)**.

#### Capture & Content-Addressed Storage
`capture.py` handles the ingestion of external data. It follows an offline-first, create-only policy where payloads are stored in `.raw/` using content-addressed hashes to ensure deduplication and provenance [claude_obsidian/capture.py:20-60]().
*   **For details, see [Capture & Content-Addressed Storage](#3.2)**.

#### Lint Engine
The `lint_engine.py` provides a deterministic, read-only API to audit the vault. It checks for orphans, dead links, and schema violations, producing a standardized `LintReport` [claude_obsidian/lint_engine.py:50-120]().
*   **For details, see [Lint Engine](#3.3)**.

#### Source & Claim Ledgers
`ledgers.py` manages the structured evidence tracking. It defines the `SOURCE_SCHEMA` and `CLAIM_SCHEMA` used to maintain the ground truth of where information originated and how claims are assessed [claude_obsidian/ledgers.py:10-80]().
*   **For details, see [Source & Claim Ledgers](#3.4)**.

#### Contracts & Capabilities
`contracts.py` enforces the "Honest Capability" boundary. It evaluates what the current environment allows (e.g., read-only vs. read-write) based on `capabilities.json` and `product-contract.json` [claude_obsidian/contracts.py:5-40]().
*   **For details, see [Contracts, Capabilities & Product Validation](#3.5)**.

#### Supporting Utilities
A collection of modules handles cross-cutting concerns like path safety (`paths.py`), Git-based state management (`checkpoint.py`), and platform compatibility (`gates.py`) [claude_obsidian/paths.py:1-20](), [claude_obsidian/checkpoint.py:10-30]().
*   **For details, see [Checkpoint, Paths & Supporting Utilities](#3.6)**.

---

### System Integration Flow

This diagram illustrates how a single command (e.g., `/save`) traverses the Python core modules to ensure a safe mutation.

**Transaction Execution Flow**
```mermaid
sequenceDiagram
    participant Agent as "Agent (Skill)"
    participant TX as "transaction.py"
    participant Path as "paths.py"
    participant Check as "checkpoint.py"
    participant Vault as "Filesystem"

    Agent->>TX: "apply_bundle(MutationBundle)"
    TX->>Path: "assert_within(vault_root)"
    TX->>Vault: "Acquire MutationLock"
    TX->>Check: "create_checkpoint() (Git Index)"
    TX->>TX: "Prepare Journal (_prepare_journal)"
    TX->>Vault: "Write Files & Update Log"
    TX->>Vault: "Release Lock"
    TX-->>Agent: "TransactionResult (SUCCESS)"
```
Sources: [claude_obsidian/transaction.py:200-350](), [claude_obsidian/paths.py:45-60](), [claude_obsidian/checkpoint.py:15-40]().

### Platform Compatibility
The core includes specific handling for Windows/WSL environments. While read-only operations are supported on native Windows, mutations require a `dirfd` confinement environment (typically WSL or Linux/macOS) to meet the system's security invariants [CHANGELOG.md:29-56](). Windows-specific path rules are enforced via `UNPORTABLE_WRITE_PATH` checks to ensure vaults remain portable [CHANGELOG.md:57-62]().

Sources: [claude_obsidian/transaction.py:1-50](), [claude_obsidian/paths.py:1-30](), [CHANGELOG.md:23-72](), [claude_obsidian/__init__.py:1-11]().

---

