<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 4 MemoryCore: Skill System · fetched 2026-11-19 -->

# MemoryCore: Skill System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/SKILL.md](MemoryCore/SKILL.md)

</details>



The Skill system in MemoryCore provides a mechanism for capturing successful task executions as reusable **Standard Procedures (SOPs)**. Unlike Chat Memory (L0-L3), which focuses on episodic and declarative information, the Skill system focuses on procedural knowledge—identifying "how" a task was solved so that future agents can replicate the success [MemoryCore/SKILL.md:7-15]().

Skills are versioned, permission-controlled, and can include both structured metadata and binary resource attachments. They are stored in a specialized Skill Store that supports full-text search and vector retrieval.

### System Overview

The Skill system operates through an asynchronous pipeline that analyzes conversation transcripts to extract procedural patterns. Once extracted, skills enter a managed lifecycle where they can be refined, versioned, and shared across teams.

#### Relationship between Natural Language and Code Entities

The following diagram illustrates how high-level Skill concepts map to specific classes and files within the `MemoryCore` service.

**Skill Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SOP["Standard Operating Procedure (Skill)"]
        Extraction["Skill Extraction Pipeline"]
        Storage["Skill Lifecycle & Storage"]
    end

    subgraph "Code Entity Space"
        SkillCore["SkillCore Class"]
        SkillExtractor["SkillExtractor Class"]
        SkillStore["ISkillStore Interface"]
        Worker["SkillConversationExtractWorker"]
    end

    SOP --> SkillCore
    Extraction --> SkillExtractor
    Extraction --> Worker
    Storage --> SkillStore

    style SOP stroke-dasharray: 5 5
    style Extraction stroke-dasharray: 5 5
    style Storage stroke-dasharray: 5 5
```
Sources: [MemoryCore/SKILL.md:7-15]()

---

### Skill Extraction Pipeline

The extraction pipeline is responsible for identifying reusable patterns from raw `L0` conversation data. This process is managed by the `SkillExtractor` and executed asynchronously to avoid blocking the main agent loop.

*   **Triggering**: Conversations are added to a processing queue via the `SkillConversationExtractWorker`.
*   **Analysis**: The `SkillExtractor` uses an LLM to analyze transcripts. It applies head-tail truncation to focus on relevant context while staying within token limits.
*   **Tooling**: The extractor utilizes `SkillTools` to perform operations such as `create`, `update`, `patch`, and `delete` on the skill repository based on the conversation outcome.

For details on the extraction logic and queue architecture, see **[Skill Extraction Pipeline](#4.1)**.

Sources: [MemoryCore/SKILL.md:90-95]()

---

### Skill Lifecycle and Storage

Once a skill is identified, it is managed by `SkillCore`. The system enforces strict multi-tenancy and versioning to ensure that procedures are reliable and traceable.

*   **Write Actions**: Supports `create`, `update`, `patch`, `delete`, `writeFiles` (for attachments), and `removeFiles`.
*   **Read Actions**: Provides `get`, `list`, `search`, and `listVersions` for retrieval.
*   **Versioning**: All changes are recorded in an append-only history, allowing agents to refer to specific iterations of an SOP.
*   **Permissions**: `SkillPermission` checks ensure that only authorized users or teams can modify or access specific skills (`assertOwner`, `assertTeamMatch`).
*   **Storage Backends**: Skills are persisted using either `SQLite` (with FTS5 support) or `TCVDB` for high-scale vector search.

For details on storage implementation and version control, see **[Skill Lifecycle and Storage](#4.2)**.

Sources: [MemoryCore/SKILL.md:109]()

---

### Data Architecture

The Skill system maintains its own data structure separate from the standard memory layers, though it resides within the same base data directory (typically `~/.openclaw/state/memory-tdai/` in OpenClaw environments [MemoryCore/SKILL.md:156-156]()).

**Skill Storage Hierarchy**
```mermaid
graph TD
    DataDir["Data Directory (~/.openclaw/state/memory-tdai/)"]
    
    subgraph "Skill Subsystem"
        SkillsDB["vectors.db (SQLite/FTS5)"]
        Resources["SkillResourceStore (Binary Files)"]
        Meta[".metadata/skill_index.json"]
    end

    DataDir --> SkillsDB
    DataDir --> Resources
    DataDir --> Meta

    subgraph "Code Components"
        SkillCore_C["SkillCore"]
        Store_C["SQLiteSkillStore"]
    end

    SkillCore_C --> Store_C
    Store_C --> SkillsDB
```
Sources: [MemoryCore/SKILL.md:156-157]()

### Diagnostic and Migration Tools

The Skill system includes built-in diagnostics for troubleshooting extraction and recall issues.

| Tool / Resource | Purpose | File Reference |
| :--- | :--- | :--- |
| **Setup Skill** | Standard workflow for installing and validating the plugin in OpenClaw environments. | [MemoryCore/SKILL.md:7-15]() |

*   **Setup**: The `memory-tencentdb` plugin supports zero-config startup but can be tuned via `recall`, `extraction`, and `embedding` configuration blocks [MemoryCore/SKILL.md:66-79]().

Sources: [MemoryCore/SKILL.md:1-201]()

---

