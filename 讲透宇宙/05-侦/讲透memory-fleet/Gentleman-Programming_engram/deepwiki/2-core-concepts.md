<!-- source: DeepWiki mcp.deepwiki.com · repo Gentleman-Programming/engram · page 2 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [docs/codebase/memory-core.md](docs/codebase/memory-core.md)
- [internal/mcp/mcp.go](internal/mcp/mcp.go)
- [internal/mcp/mcp_save_relevance_test.go](internal/mcp/mcp_save_relevance_test.go)
- [internal/mcp/mcp_test.go](internal/mcp/mcp_test.go)
- [internal/project/detect.go](internal/project/detect.go)
- [internal/project/detect_test.go](internal/project/detect_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_e2e_test.go](internal/server/server_e2e_test.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/store/candidate_relevance.go](internal/store/candidate_relevance.go)
- [internal/store/candidate_relevance_equivalence_test.go](internal/store/candidate_relevance_equivalence_test.go)
- [internal/store/candidate_relevance_test.go](internal/store/candidate_relevance_test.go)
- [internal/store/store.go](internal/store/store.go)
- [internal/store/store_test.go](internal/store/store_test.go)

</details>



This page defines Engram's fundamental conceptual model, including sessions, observations, prompts, the Memory Protocol, progressive disclosure, deduplication, and project identity resolution. As a high-level parent page, it provides an architectural overview of these concepts and links to detailed child pages for deeper technical dives.

For interface bindings, see [User Interfaces](#3). For database schema implementation details, see [Store Module (SQLite + FTS5)](#5.1).

---

## 2.1. Sessions and Observations

Engram's data model is anchored by three core entities: **sessions**, which group a contiguous unit of work; **observations**, which capture curated atomic memories (decisions, bugfixes, discoveries); and **prompts**, which record user instructions and goals [docs/codebase/memory-core.md:29-40](). All entities are persisted in SQLite with full-text search index support [internal/store/store.go:1-5]().

The relationship between natural language memory concepts and their underlying code implementations in `internal/store` is illustrated below.

```mermaid
graph TD
    subgraph "Natural Language Space"
        S["Agent Session"] --> O["Curated Observation"]
        S --> P["User Prompt"]
    end

    subgraph "Code Entity Space"
        StoreGo["internal/store/store.go"] --> SessionsTable["sessions table"]
        StoreGo --> ObservationsTable["observations table"]
        StoreGo --> PromptsTable["user_prompts table"]
        StoreGo --> FTSIndex["observations_fts / prompts_fts"]
    end

    S -.-> SessionsTable
    O -.-> ObservationsTable
    P -.-> PromptsTable
```
*Diagram: Bridging Session and Observation concepts to `internal/store/store.go` entities.*

For complete data model specifications, field attributes, and state transitions, see [Sessions and Observations](#2.1).

Sources: [internal/store/store.go:1-5](), [docs/codebase/memory-core.md:29-40]()

---

## 2.2. Memory Protocol

The Memory Protocol establishes mandatory behavioral rules governing when and how AI coding agents interact with Engram [docs/codebase/memory-core.md:43-52](). It specifies rules for proactive saving upon completing tasks, reactive and proactive searching, closing sessions cleanly, and recovering context following a compaction event.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Agent["AI Coding Agent"] --> Save["Save Triggers"]
        Agent --> Search["Search Strategy"]
        Agent --> Close["Session Close"]
        Agent --> Recover["Post-Compaction"]
    end

    subgraph "Code Entity Space"
        MCPGo["internal/mcp/mcp.go"] --> Tools["mem_save, mem_search, mem_session_end"]
        StoreGo2["internal/store/store.go"] --> Persist["Store Operations"]
    end

    Save -.-> Tools
    Search -.-> Tools
    Close -.-> Tools
    Recover -.-> Tools
```
*Diagram: Bridging Memory Protocol actions to `internal/mcp/mcp.go` tool registrations.*

For detailed protocol specifications and agent behavioral constraints, see [Memory Protocol](#2.2).

Sources: [internal/mcp/mcp.go:1-14](), [docs/codebase/memory-core.md:43-52]()

---

## 2.3. Progressive Disclosure Pattern

To optimize token consumption, Engram implements a three-tier retrieval strategy known as the Progressive Disclosure Pattern [docs/codebase/memory-core.md:52](). Rather than injecting full observation histories into agent contexts, agents initially fetch compact search summaries (`mem_search`), optionally inspect chronological neighborhoods (`mem_timeline`), and retrieve full details (`mem_get_observation`) only when strictly necessary [docs/codebase/memory-core.md:26]().

For detailed tier definitions and search optimization workflows, see [Progressive Disclosure Pattern](#2.3).

Sources: [docs/codebase/memory-core.md:26](), [docs/codebase/memory-core.md:52]()

---

## 2.4. Topic Keys and Deduplication

Engram maintains memory hygiene through two primary mechanisms: **topic-key upserts**, which update existing records for evolving subjects rather than creating duplicate rows, and **content-based deduplication**, which detects identical content within a rolling time window (`DedupeWindow`) and increments duplicate counters [docs/codebase/memory-core.md:86]().

For deeper mechanics on revision tracking, upsert logic, and conflict resolution, see [Topic Keys and Deduplication](#2.4).

Sources: [internal/store/store_test.go:35](), [docs/codebase/memory-core.md:86]()

---

## 2.5. Project Detection, Identity and Aliases

Engram automatically resolves the canonical project context for any session or write operation by inspecting local git metadata (remotes, root directories), fallback directory basenames, or explicit process-level overrides (`ENGRAM_PROJECT` / `--project`) implemented in `internal/project` [internal/project/detect.go:36-58](). When multiple git repositories exist in the working directory without disambiguation, the system returns an ambiguous-project error to prevent incorrect data partitioning [internal/project/detect.go:24-26]().

For configuration precedence rules, alias administration, and ambiguity resolution, see [Project Detection, Identity and Aliases](#2.5).

Sources: [internal/project/detect.go:24-58]()

---

