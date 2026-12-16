<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-obsidian · page 10 DragonScale Memory Extension · fetched 2026-11-19 -->

# DragonScale Memory Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/setup-dragonscale.sh](bin/setup-dragonscale.sh)
- [docs/dragonscale-guide.md](docs/dragonscale-guide.md)
- [hooks/hooks.json](hooks/hooks.json)

</details>



DragonScale Memory is an optional, high-performance memory-layer extension for the `claude-obsidian` vault. It provides a principled architecture for vault growth, compaction, and coherence through four distinct mechanisms. While the base vault operates as a standard LLM Wiki, DragonScale introduces advanced features like hierarchical log folding, deterministic addressing, and embedding-based duplicate detection to ensure the knowledge base remains manageable as it scales toward "fractal" complexity [docs/dragonscale-guide.md:3-6]().

DragonScale is designed as an **opt-in extension**; if the setup script is not run, the vault continues to function using standard skills [docs/dragonscale-guide.md:9-13]().

## Core Mechanisms

DragonScale implements four mechanisms designed to maintain vault health and guide autonomous research [docs/dragonscale-guide.md:4-6]().

| Mechanism | Name | Code Entity / Script | Purpose |
| :--- | :--- | :--- | :--- |
| **1** | **Fold Operator** | `wiki-fold` (Skill) | Hierarchical rollups of `wiki/log.md` into meta-pages. |
| **2** | **Deterministic Addresses** | `scripts/allocate-address.sh` | Stable `c-NNNNNN` IDs for every wiki page. |
| **3** | **Semantic Tiling** | `scripts/tiling-check.py` | Embedding-based duplicate detection (Ollama). |
| **4** | **Boundary Scoring** | `scripts/boundary-score.py` | Graph-based frontier scoring for autonomous research. |

### Mechanism 1: Fold Operator (wiki-fold)
The Fold Operator performs flat extractive rollups of `wiki/log.md` entries into meta-pages stored in `wiki/folds/` [docs/dragonscale-guide.md:28-29](). Unlike destructive compaction, DragonScale folds are **additive**—they create a "super-summary" while leaving the original children in place to preserve history [docs/dragonscale-guide.md:31-32]().
*   For details, see [Mechanism 1: Fold Operator (wiki-fold)](#10.2).

### Mechanism 2: Deterministic Page Addresses
This mechanism assigns a stable, unique `address` field to every new page's frontmatter (e.g., `address: c-000042`) [docs/dragonscale-guide.md:41-43](). Modern operations request addresses through the transaction engine, which manages the counter and injects frontmatter atomically [docs/dragonscale-guide.md:41-43]().
*   For details, see [Mechanism 2: Deterministic Page Addresses](#10.3).

### Mechanism 3: Semantic Tiling Lint
Semantic Tiling uses local embeddings (via `ollama` and `nomic-embed-text`) to detect duplicate or highly similar pages [docs/dragonscale-guide.md:53-56](). It flags pages that exceed similarity thresholds, providing a review signal to prevent vault duplication [docs/dragonscale-guide.md:55-56]().
*   For details, see [Mechanism 3: Semantic Tiling Lint](#10.4).

### Mechanism 4: Boundary-First Autoresearch
The boundary scorer ranks pages that may deserve more research based on current graph structure and recency [docs/dragonscale-guide.md:71-72](). This score identifies "frontier pages" to serve as candidates for the `/autoresearch` command when no specific topic is provided [docs/dragonscale-guide.md:78-80]().
*   For details, see [Mechanism 4: Boundary-First Autoresearch](#10.5).

---

## System Integration & Data Flow

The following diagram illustrates how DragonScale scripts and skills interact with the vault's metadata and core files.

**DragonScale Logic Flow**
```mermaid
graph TD
    subgraph "Vault_Filesystem"
        LOG["wiki/log.md"]
        META[".vault-meta/"]
        RAW[".raw/.manifest.json"]
        WIKI["wiki/**/*.md"]
    end

    subgraph "DragonScale_Scripts"
        ALLOC["scripts/allocate-address.sh"]
        TILE["scripts/tiling-check.py"]
        BOUND["scripts/boundary-score.py"]
    end

    subgraph "Skills_Layer"
        FOLD_SKILL["wiki-fold"]
        INGEST_SKILL["wiki-ingest"]
        LINT_SKILL["wiki-lint"]
        RESEARCH_SKILL["autoresearch"]
    end

    FOLD_SKILL -->|Reads| LOG
    FOLD_SKILL -->|Creates| FOLDS["wiki/folds/*.md"]
    
    INGEST_SKILL -->|Requests_Address| ALLOC
    ALLOC -->|Updates| META_CTR[".vault-meta/address-counter.txt"]
    INGEST_SKILL -->|Updates| RAW
    
    LINT_SKILL -->|Invokes| TILE
    TILE -->|Queries| OLLAMA["Ollama_(nomic-embed-text)"]
    
    RESEARCH_SKILL -->|Queries| BOUND
    BOUND -->|Analyzes| WIKI
```
**Sources:** [docs/dragonscale-guide.md:28-34](), [docs/dragonscale-guide.md:41-49](), [docs/dragonscale-guide.md:53-61](), [docs/dragonscale-guide.md:71-76]()

---

## Enablement & State Management

DragonScale is enabled by running the idempotent setup script `bin/setup-dragonscale.sh` [bin/setup-dragonscale.sh:1-2](). This script follows a dry-run-first pattern, requiring an approved plan SHA256 before applying changes [bin/setup-dragonscale.sh:15-26]().

### Created State Files
*   `.vault-meta/address-counter.txt`: The current sequence for the `c-` prefix [docs/dragonscale-guide.md:22-23]().
*   `.vault-meta/tiling-thresholds.json`: Similarity bands for duplicate detection [docs/dragonscale-guide.md:22-23]().
*   `.vault-meta/legacy-pages.txt`: Exception list for pages created before DragonScale [docs/dragonscale-guide.md:22-23]().
*   `.raw/.manifest.json`: Compatibility mapping for legacy address tracking [docs/dragonscale-guide.md:22-23]().

### Dependencies & Prerequisites
| Component | Requirement | Mechanism |
| :--- | :--- | :--- |
| **flock** | Standard utility | 2, 3 (Concurrency control) |
| **ollama** | Local service | 3 (Embeddings) |
| **nomic-embed-text** | Ollama model | 3 (Embeddings) |
| **python3** | Standard runtime | All (Execution) |

**Sources:** [docs/dragonscale-guide.md:53-68](), [bin/setup-dragonscale.sh:17-26]()

---

## Child Pages

*   [DragonScale Setup & Installation](#10.1)
*   [Mechanism 1: Fold Operator (wiki-fold)](#10.2)
*   [Mechanism 2: Deterministic Page Addresses](#10.3)
*   [Mechanism 3: Semantic Tiling Lint](#10.4)
*   [Mechanism 4: Boundary-First Autoresearch](#10.5)
*   [DragonScale Testing & Makefile](#10.6)

---

