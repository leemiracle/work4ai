<!-- source: DeepWiki mcp.deepwiki.com · repo lopopolo/harness-engineering · page 5 Source Library · fetched 2026-11-13 -->

# Source Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sources/AGENTS.md](sources/AGENTS.md)
- [sources/CLAUDE.md](sources/CLAUDE.md)
- [sources/README.md](sources/README.md)
- [sources/sources.json](sources/sources.json)

</details>



The `sources/` directory serves as the evidence base for the Harness Engineering repository. It contains a curated bibliography of intellectual lineage, first-party essays, technical snapshots, and a captured social media corpus. This library is designed to be both human-readable and machine-verifiable, ensuring that every claim made in the [Core Theses: The Twelve Arguments](#2) is backed by stable, versioned evidence.

## Provenance and Manifest Model

The library is governed by a canonical manifest, `sources/sources.json`, which tracks the provenance, licensing, and inspection methods for every source. Unlike a simple list of links, the manifest distinguishes between the "kind" of a source (e.g., article, commit, pull request) and the "evidence type" used to verify it.

### Evidence Types
- **`linked`**: Points to a canonical URL and, where possible, a Wayback Machine archive.
- **`snapshot`**: A local, byte-preserved copy of the source text or media.
- **`repository_note`**: First-party observations authored directly within this repository.
- **`private_review`**: Records that a source was reviewed but cannot be redistributed due to access or rights boundaries.

For details on the schema and redistribution policies, see [Source Manifest and Provenance Model](#5.1).

Sources: [sources/README.md:6-8](), [sources/sources.json:1-11](), [sources/AGENTS.md:5-7]()

## Source Navigation for Agents and Humans

The library is structured to allow agents (like Claude or GitHub Copilot) to verify quotations and dates while providing humans with readable indexes.

### Source Retrieval Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        [README.md] --> |"Human Index"| [Thesis Documents]
        [Thesis Documents] --> |"Citations"| [Source ID]
    end

    subgraph "Code Entity Space"
        [Source ID] --> |"Lookup"| [sources.json]
        [sources.json] --> |"evidence.type == snapshot"| [sources/raw/*]
        [sources.json] --> |"evidence.type == linked"| [Upstream URL]
        [sources.json] --> |"kind == x_post"| [sources/twitter/lopopolo-public-x-2026.json]
    end

    [scripts/validate_manifest.py] --> |"Integrity Check"| [sources.json]
    [scripts/test_manifest.py] --> |"Byte Verification"| [sources/raw/*]
```

Sources: [sources/AGENTS.md:1-8](), [sources/README.md:1-11]()

## Major Source Categories

### 1. Raw Snapshots and Essays
The repository preserves the full text of Ryan Lopopolo's "hyperbo.la" articles and the seminal OpenAI "Harness Engineering" essay. These are stored as MDX files to maintain formatting while remaining grep-friendly.
*   **Key Entities**: `sources/raw/hyperbola/`, `sources/raw/acp/` (Agent Client Protocol).
*   **For details, see [Raw Source Snapshots](#5.3).**

### 2. Twitter/X Corpus
A specialized corpus of public posts from `lopopolo` (2023–2026) is maintained to document the real-time evolution of harness engineering principles. Individual posts are selected by `status_id` and cross-referenced in the manifest.
*   **Key Entities**: `sources/twitter/lopopolo-public-x-2026.json`.
*   **For details, see [Twitter/X Corpus and Ryan's Notes](#5.4).**

### 3. Intellectual Lineage
The library tracks the "prior art" that informs the harness model, including matklad's `ARCHITECTURE.md` and the Artichoke Ruby project's evolution.
*   **Key Entities**: `matklad-architecture-md`, `artichoke-architecture`.
*   **For details, see [Source Manifest and Provenance Model](#5.1).**

## Automation and Validation

The integrity of the library is maintained through Python-based tooling. These scripts ensure that content hashes match the manifest, links are valid, and the JSON schema is respected.

| Script | Purpose |
| :--- | :--- |
| `validate_manifest.py` | Validates `sources.json` against its internal schema and logic. |
| `test_manifest.py` | Verifies local file existence and content hashes for snapshots. |
| `fetch_openai.py` | Specialized tool to retrieve the OpenAI essay, bypassing Cloudflare challenges. |

**For details, see [Source Scripts: Validation and Retrieval Tools](#5.2).**

Sources: [sources/scripts/validate_manifest.py:1-20](), [sources/scripts/fetch_openai.py:1-10](), [sources/AGENTS.md:32-40]()

## Summary Table: Source Entities

| Entity Name | Code Identifier (ID) | Primary Location |
| :--- | :--- | :--- |
| **Harness Engineering Essay** | `harness-engineering-openai` | `sources/raw/openai/` |
| **Architecture MD** | `matklad-architecture-md` | `sources.json` (Linked) |
| **Twitter Corpus** | `lopopolo-x-corpus` | `sources/twitter/` |
| **Ryan's Notes** | `ryan-notes` | `sources/ryan-notes.md` |

Sources: [sources/sources.json:11-100](), [sources/README.md:28-43]()

---

