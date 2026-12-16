<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-obsidian · page 6 Vault Knowledge Base · fetched 2026-11-19 -->

# Vault Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [README.md](README.md)
- [docs/compound-vault-guide.md](docs/compound-vault-guide.md)

</details>



The `wiki/` directory is the core of the `claude-obsidian` system. It functions as a living, compounding knowledge base where raw data from the `.raw/` directory is synthesized into structured, interlinked Markdown notes. Unlike traditional RAG (Retrieval-Augmented Generation) which retrieves isolated chunks, this vault implements the **LLM Wiki Pattern**, where Claude actively maintains a pre-compiled synthesis of the domain.

## System Map: From Code to Knowledge

The following diagram illustrates how the system's code entities (skills and commands) interact with the Vault's filesystem to transform information, including the **DragonScale** memory mechanisms and the **Transaction Engine**.

**Knowledge Synthesis Flow**
```mermaid
graph TD
    subgraph "Code Entity Space (claude_obsidian/)"
        TRANS["transaction.py (Mutation Engine)"]
        CAP["capture.py (CAS Ingest)"]
        LINT["lint_engine.py (Validation)"]
        LEDG["ledgers.py (Provenance)"]
    end

    subgraph "Natural Language Space (Vault)"
        RAW[".raw/ (Immutable Sources)"]
        INBOX["inbox/ (User Intake)"]
        HOT["wiki/hot.md (Hot Cache)"]
        INDEX["wiki/index.md (Master Index)"]
        PAGES["wiki/entities/, wiki/concepts/, etc."]
        LEDGER_FILES["wiki/meta/ledgers/*.json"]
    end

    INBOX --> CAP
    CAP --> RAW
    RAW --> TRANS
    TRANS --> PAGES
    PAGES --> LINT
    LINT --> HOT
    PAGES --> LEDG
    LEDG --> LEDGER_FILES
    
    HOT -.->|"Context Injection"| TRANS
    PAGES --> INDEX
```
Sources: [claude_obsidian/transaction.py:1-50](), [claude_obsidian/capture.py:1-30](), [docs/compound-vault-guide.md:28-44](), [README.md:45-52]().

---

## Core Navigation Files
The vault relies on four high-level files to provide Claude with immediate orientation and "hot" context. These files ensure that even in a large vault, the LLM can find relevant information without scanning every sub-directory.

*   **`wiki/index.md`**: The master catalog. It tracks total page counts, ingested sources, and provides top-level links to domain sub-indexes.
*   **`wiki/hot.md`**: A bounded context cache. It is updated after every operation, tracking the current system version, active DragonScale mechanisms, and recent operation summaries. It is not a transcript of conversation, but a status report of the vault's state [docs/compound-vault-guide.md:41-43]().
*   **`wiki/log.md`**: An append-only ledger of every completed operation performed by the agent (ingests, queries, saves) [docs/compound-vault-guide.md:41-43]().
*   **`wiki/overview.md`**: An executive summary of the vault's purpose and available visual assets.

For details, see [Core Navigation Files](#6.1).

---

## Content Taxonomy
Knowledge is organized into specific sub-folders, each with a dedicated purpose and schema. This structure allows the `wiki-lint` skill to validate the health of the knowledge base.

| Directory | Content Type | Example |
| :--- | :--- | :--- |
| `wiki/entities/` | People, organizations, products, or repositories. | `[[Andrej Karpathy]]` |
| `wiki/concepts/` | Ideas, patterns, frameworks, or technical methods. | `[[LLM Wiki Pattern]]` |
| `wiki/sources/` | One page per raw source, tracking metadata and key claims. | `[[Source: Claude Obsidian README]]` |
| `wiki/questions/` | Answers to complex queries filed for future reference. | `[[How does the pattern work]]` |
| `wiki/folds/` | Extractive rollups of log history created by `wiki-fold`. | `[[fold-2024-Q1-synthesis]]` |

For details, see [Content Taxonomy (Entities, Concepts, Sources, Questions)](#6.2).

---

## Source & Claim Ledgers
The system maintains explicit JSON ledgers in `wiki/meta/ledgers/` to track the provenance and reliability of information. This separates the "truth" (evidence) from the "synthesis" (markdown notes).

*   **`source-ledger.json`**: Tracks content identity, authority, and freshness [claude_obsidian/ledgers.py:1-20]().
*   **`claim-ledger.json`**: Records falsifiable claims, tracking if they are `accepted`, `provisional`, or `contested` [docs/compound-vault-guide.md:130-140]().

For details, see [Source & Claim Ledger Files](#6.3).

---

## Visual Layer
Obsidian provides the "IDE" for the knowledge base. The visual layer consists of:
*   **Canvases**: Interactive JSON Canvas 1.0 maps for visual synthesis.
*   **Graph View**: Configured via `.obsidian/graph.json` to color-code nodes by folder (e.g., entities in purple, concepts in blue).
*   **CSS Snippets**: Custom styling in `.obsidian/snippets/` for cards, image adjustments, and folder-specific colors.

**Visual Component Mapping**
```mermaid
graph LR
    subgraph "Obsidian UI"
        CENTER["Active Note / Canvas"]
        GRAPH["Graph View (graph.json)"]
    end

    subgraph "Filesystem (wiki/)"
        NOTES["Markdown Notes"]
        SNIP[".obsidian/snippets/*.css"]
        CANVAS["*.canvas (JSON Canvas)"]
    end

    NOTES --> CENTER
    CANVAS --> CENTER
    SNIP -.->|"Style Injection"| CENTER
    NOTES -.->|"Color Groups"| GRAPH
```
Sources: [README.md:59-66](), [docs/compound-vault-guide.md:56-62]().

---

## Templates & Sample Vault
The system provides a deterministic scaffold for new vaults and testing.
*   **`templates/vault/`**: The base structure used during `init` to ensure every vault starts with a correct `.gitignore`, folder structure, and core navigation files.
*   **`_templates/`**: Templater-compatible markdown files for creating new entities, concepts, and sources with correct YAML frontmatter.
*   **`examples/sample-vault/`**: A synthetic, pre-populated vault used for CI testing and demonstrating the "evergreen" state of a knowledge base.

For details, see [Templates & Sample Vault](#6.4).

Sources: [README.md:27-52](), [docs/compound-vault-guide.md:1-45](), [claude_obsidian/ledgers.py:1-40]().

---

