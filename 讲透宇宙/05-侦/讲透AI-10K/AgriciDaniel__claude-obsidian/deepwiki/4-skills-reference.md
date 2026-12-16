<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-obsidian · page 4 Skills Reference · fetched 2026-11-19 -->

# Skills Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SHA256SUMS](SHA256SUMS)
- [skills/wiki/SKILL.md](skills/wiki/SKILL.md)

</details>



The skills system is the functional core of `claude-obsidian`, transforming the agent from a chat interface into a **knowledge architect**. Each skill is defined by a `SKILL.md` file that provides specific instructions, triggers, and capability requirements to manage a persistent Obsidian wiki vault.

The system moves beyond simple RAG (Retrieval-Augmented Generation) by treating the vault as a persistent, compounding artifact where cross-references are pre-established and transactions are managed by the Python core [skills/wiki/SKILL.md:8-10]().

## The Skill Definition (SKILL.md)

Every skill follows a standardized format designed for discovery and execution within the Claude environment. Unlike v1.x, v2.x skills focus on orchestrating the `claude-obsidian.py` core rather than direct filesystem manipulation [skills/wiki/SKILL.md:12-18]().

### Discovery and Triggers
Skills are triggered by specific natural language phrases or slash commands defined in their frontmatter. For example, the `wiki` skill triggers on phrases like "set up wiki", "scaffold vault", or the `/wiki` command [skills/wiki/SKILL.md:2-3]().

### The Core-Skill Boundary
Skills act as the "Agent Interface" to the `claude_obsidian/` Python package. They resolve the absolute path to the core script and invoke it for operations like `init`, `adopt`, `ingest`, and `transaction` [skills/wiki/SKILL.md:15-18]().

## Skill Orchestration Architecture

The following diagram illustrates how natural language triggers map to specific `SKILL.md` entities and their corresponding Python core entry points.

**Skill Dispatch and Core Integration**
```mermaid
graph TD
    subgraph "Natural Language Space"
        T1["'/wiki', 'scaffold'"]
        T2["'/wiki-ingest', 'ingest URL'"]
        T3["'/wiki-lint', 'check health'"]
        T4["'/save', 'file this'"]
    end

    subgraph "Skill Entity Space"
        S1["skills/wiki/SKILL.md"]
        S2["skills/wiki-ingest/SKILL.md"]
        S3["skills/wiki-lint/SKILL.md"]
        S4["skills/save/SKILL.md"]
    end

    subgraph "Code Entity Space (Python Core)"
        C1["claude_obsidian/vault_ops.py"]
        C2["claude_obsidian/capture.py"]
        C3["claude_obsidian/lint_engine.py"]
        C4["claude_obsidian/transaction.py"]
    end

    T1 --> S1
    T2 --> S2
    T3 --> S3
    T4 --> S4

    S1 --> C1
    S2 --> C2
    S3 --> C3
    S4 --> C4
```
Sources: [skills/wiki/SKILL.md:63-75](), [claude_obsidian/cli.py:10-50](), [claude_obsidian/transaction.py:1-20]()

## Capability Tiers

Skills are categorized by their impact on the vault and the level of confirmation required.

| Tier | Description | Confirmation Policy |
|------|-------------|----------------------|
| **Core** | Fundamental vault operations (`wiki`, `wiki-ingest`). | Requires explicit `--apply` and `operation-id` [skills/wiki/SKILL.md:35-50](). |
| **Extension** | Enhanced retrieval or automation (`wiki-retrieve`, `autoresearch`). | Requires setup scripts (e.g., `setup-retrieve.sh`). |
| **Reference** | Read-only guidance for the agent (`frontmatter.md`, `provenance.md`). | Implicitly read as needed [skills/wiki/SKILL.md:111-126](). |

## Transactional Workflow

All skills that mutate the vault must adhere to the `claude-obsidian.transaction.v1` contract. This ensures that even complex multi-page updates are atomic and recoverable.

**Transactional Mutation Flow**
```mermaid
sequenceDiagram
    participant A as Agent (Skill)
    participant C as claude_obsidian/transaction.py
    participant V as User Vault
    participant J as .vault-meta/journals/

    A->>C: inspect_bundle (Dry Run)
    C-->>A: Emits Plan + approved_plan_sha256
    A->>A: User Reviews Plan
    A->>C: apply_bundle --approved-plan-sha256
    C->>J: Write Journal (Atomic Lock)
    C->>V: Apply Mutations (FS Ops)
    C->>J: Mark Complete
    C-->>A: Return Result
```
Sources: [claude_obsidian/transaction.py:58-80](), [skills/wiki/SKILL.md:81-90]()

## Detailed Skill Documentation

For in-depth technical specifications, workflows, and templates for each skill, refer to the following sub-pages:

*   **[wiki Skill (Scaffold & Orchestration)](#4.1)**: Full reference for the wiki skill: vault diagnosis, `SCAFFOLD` operation, and vault `init`/`adopt` workflows [skills/wiki/SKILL.md:28-56]().
*   **[wiki-ingest Skill](#4.2)**: Documents the ingestion pipeline, URL processing with `defuddle`, and delta tracking via `.raw/.manifest.json`.
*   **[wiki-query Skill](#4.3)**: Documents the three query modes (Quick, Standard, Deep) and hierarchical read paths.
*   **[wiki-retrieve Skill & Retrieval Pipeline](#4.4)**: Documents the BM25 retrieval pipeline, including `contextual-prefix.py` and `rerank.py`.
*   **[wiki-lint Skill](#4.5)**: Documents the 8 lint checks integrated via `claude_obsidian/lint_engine.py` [claude_obsidian/lint_engine.py:1-50]().
*   **[autoresearch Skill](#4.6)**: Documents the autonomous 3-round research loop and `program.md` configuration.
*   **[save Skill](#4.7)**: Documents the `/save` command, note-type decision tables, and YAML templates.
*   **[canvas Skill](#4.8)**: Documents management of Obsidian JSON Canvas 1.0 files and auto-positioning.
*   **[wiki-fold, wiki-mode & Utility Skills](#4.9)**: Covers extractive rollups, methodology routing, and web-page cleaning.

Sources: [RELEASE_MANIFEST.json:162-176](), [skills/wiki/SKILL.md:63-75](), [claude_obsidian/contracts.py:1-40]()

---

