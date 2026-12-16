<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/kimi-cli · page 7 Session and Context Management · fetched 2026-11-19 -->

# Session and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/metadata.py](src/kimi_cli/metadata.py)
- [src/kimi_cli/session.py](src/kimi_cli/session.py)
- [src/kimi_cli/soul/context.py](src/kimi_cli/soul/context.py)
- [src/kimi_cli/utils/export.py](src/kimi_cli/utils/export.py)
- [src/kimi_cli/utils/string.py](src/kimi_cli/utils/string.py)
- [src/kimi_cli/web/store/sessions.py](src/kimi_cli/web/store/sessions.py)

</details>



This page provides a high-level overview of session lifecycle management, persistence mechanisms, and context handling strategies in Kimi Code CLI. Sessions provide project isolation, allowing users to resume conversations across multiple invocations, track state (such as approval settings and plan mode), and manage background tasks.

For detailed information on specific sub-topics, see the following child pages:
- [Session Lifecycle](#7.1) — Details on `Session.create`, `Session.find`, and directory structures.
- [Context Persistence](#7.2) — Details on `context.jsonl`, `wire.jsonl`, and system prompt freezing.
- [Context Compaction](#7.3) — Details on the `SimpleCompaction` algorithm and token management.
- [D-Mail and Context Checkpoints](#7.4) — Details on the checkpoint system and `BackToTheFuture` time travel.
- [Session Export and Import](#7.5) — Details on `/export`, `/import`, and ZIP archive formats.
- [Background Tasks and Notifications](#7.6) — Details on the background task manager and notification system.

## Overview

The session system maintains synchronized persistence layers across disk and memory to ensure crash resilience and seamless UI synchronization:

1. **Session metadata** — Work directory mapping, session IDs, and last-used tracking via `WorkDirMeta` [src/kimi_cli/metadata.py:21-40]().
2. **Conversation context** — Message history stored sequentially in `context.jsonl` [src/kimi_cli/session.py:33-34]().
3. **Session state** — Approval decisions, plan mode status, and workspace scope persisted via `SessionState` [src/kimi_cli/session.py:39-41]().
4. **Wire events** — Complete protocol event log in `wire.jsonl` [src/kimi_cli/session.py:35-37]() via `WireFile`.

Sessions are scoped to a work directory and identified by unique UUIDs [src/kimi_cli/session.py:144-145]().

Sources: [src/kimi_cli/session.py:23-46](), [src/kimi_cli/metadata.py:21-40]()

## Session Architecture and Entity Mapping

The following diagram bridges natural language session concepts to the exact code entities and classes defined in the codebase.

Title: Session Component Entity Mapping
```mermaid
classDiagram
    class Session {
        +str id
        +KaosPath work_dir
        +WorkDirMeta work_dir_meta
        +Path context_file
        +WireFile wire_file
        +SessionState state
        +save_state()
        +refresh()
    }
    
    class WorkDirMeta {
        +Path sessions_dir
        +str last_session_id
    }
    
    class SessionState {
        +ApprovalStateData approval
        +bool plan_mode
        +list additional_dirs
        +str custom_title
        +bool archived
    }
    
    class WireFile {
        +Path path
        +iter_records()
        +is_empty()
    }

    Session "1" *-- "1" WorkDirMeta : "metadata"
    Session "1" *-- "1" SessionState : "state"
    Session "1" *-- "1" WireFile : "events"
```

The `Session` class [src/kimi_cli/session.py:23-47]() serves as the central orchestration point. It binds the filesystem context file with logical state containers. In web frontends, these are wrapped as `JointSession` models to combine runtime server status with underlying CLI metadata [src/kimi_cli/web/store/sessions.py:60-66]().

Sources: [src/kimi_cli/session.py:23-47](), [src/kimi_cli/metadata.py:21-40](), [src/kimi_cli/web/store/sessions.py:60-66]()

## Directory Structure Hierarchy

Session directories are organized hierarchically under the shared configuration directory, utilizing workspace path hashing for isolation.

Title: Session Storage Directory Hierarchy
```mermaid
graph TB
    subgraph "Code Entity Space"
        KIMI_DIR["~/.kimi/ (get_share_dir)"]
        META_FILE["kimi.json (Metadata)"]
        SESSIONS_ROOT["sessions/"]
        WD_HASH["{work_dir_hash}/ (WorkDirMeta)"]
        SESSION_UUID["{session_uuid}/ (Session.dir)"]
        
        CONTEXT_JSONL["context.jsonl (Context)"]
        WIRE_JSONL["wire.jsonl (WireFile)"]
        STATE_JSON["state.json (SessionState)"]
        SUBAGENTS_DIR["subagents/"]
    end

    KIMI_DIR --> META_FILE
    KIMI_DIR --> SESSIONS_ROOT
    SESSIONS_ROOT --> WD_HASH
    WD_HASH --> SESSION_UUID
    SESSION_UUID --> CONTEXT_JSONL
    SESSION_UUID --> WIRE_JSONL
    SESSION_UUID --> STATE_JSON
    SESSION_UUID --> SUBAGENTS_DIR
```

Each session directory provides dedicated subfolders for nested subagent executions [src/kimi_cli/session.py:56-60]() and wire event logging [src/kimi_cli/session.py:35-37]().

Sources: [src/kimi_cli/session.py:35-60](), [src/kimi_cli/metadata.py:17-40]()

## Sub-Topic Summaries

### Session Lifecycle
Sessions are created via `Session.create()` [src/kimi_cli/session.py:130-181]() and queried via `Session.find()` [src/kimi_cli/session.py:184-201](). Titles and timestamps are refreshed dynamically from wire logs [src/kimi_cli/session.py:106-128](). For details, see [Session Lifecycle](#7.1).

### Context Persistence
The `Context` class manages history serialization into `context.jsonl` [src/kimi_cli/soul/context.py:20-29](). System prompts are frozen at the top of the file [src/kimi_cli/soul/context.py:91-122](). For details, see [Context Persistence](#7.2).

### Context Compaction
When context tokens grow too large, compaction algorithms reduce historical overhead while preserving essential instructions. For details, see [Context Compaction](#7.3).

### D-Mail and Context Checkpoints
The checkpoint system (`Context.checkpoint()` and `Context.revert_to()`) allows the agent or user to establish safe rollback boundaries [src/kimi_cli/soul/context.py:123-162](). For details, see [D-Mail and Context Checkpoints](#7.4).

### Session Export and Import
Sessions can be exported to Markdown or JSON archives, enabling sharing or forking of past executions using helper utilities [src/kimi_cli/utils/export.py:84-160](). For details, see [Session Export and Import](#7.5).

### Background Tasks and Notifications
Long-running jobs execute in background runner processes, communicating state changes and notifications back into the session context. For details, see [Background Tasks and Notifications](#7.6).

Sources: [src/kimi_cli/session.py:106-201](), [src/kimi_cli/soul/context.py:20-162](), [src/kimi_cli/utils/export.py:84-160]()

---

