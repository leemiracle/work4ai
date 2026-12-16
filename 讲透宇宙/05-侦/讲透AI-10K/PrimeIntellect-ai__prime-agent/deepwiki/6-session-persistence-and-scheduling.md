<!-- source: DeepWiki mcp.deepwiki.com · repo PrimeIntellect-ai/prime-agent · page 6 Session Persistence and Scheduling · fetched 2026-11-19 -->

# Session Persistence and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-daemon/src/session_store.rs](crates/pa-daemon/src/session_store.rs)
- [crates/pa-daemon/src/session_store/index.rs](crates/pa-daemon/src/session_store/index.rs)
- [crates/pa-daemon/src/session_store/page_walk_tests.rs](crates/pa-daemon/src/session_store/page_walk_tests.rs)
- [crates/pa-daemon/src/session_store/read.rs](crates/pa-daemon/src/session_store/read.rs)
- [crates/pa-daemon/src/session_store/view.rs](crates/pa-daemon/src/session_store/view.rs)
- [crates/pa-daemon/src/session_store/write.rs](crates/pa-daemon/src/session_store/write.rs)
- [crates/pa-daemon/src/session_store_window_tests.rs](crates/pa-daemon/src/session_store_window_tests.rs)
- [crates/pa-daemon/src/session_tree.rs](crates/pa-daemon/src/session_tree.rs)
- [crates/pa-daemon/src/worker_resume_settings_tests.rs](crates/pa-daemon/src/worker_resume_settings_tests.rs)

</details>



This section introduces how Prime Agent persists and navigates sessions, and points to the child page covering rosters, usage, and scheduled jobs. It stays at the subsystem level; see the linked pages for implementation details.

Sources: [crates/pa-daemon/src/session_store.rs:1-5]()

---

## 6.1 Session Store and Tree Navigation

Sessions are stored as JSONL files under `<agent-dir>/sessions/<uuid>.jsonl`. A file begins with a `session` header, followed by entries whose parent IDs form a tree [crates/pa-daemon/src/session_store.rs:1-5](). The `SessionFile` interface exposes session entries and the active leaf; its view walks parent links from that leaf to obtain the active branch [crates/pa-daemon/src/session_store.rs:91-104]()[crates/pa-daemon/src/session_store/view.rs:76-113]().

The store’s read, write, and view responsibilities are split into modules beneath `session_store`; `read.rs` parses session headers and opens files, while `write.rs` provides append and rewrite operations [crates/pa-daemon/src/session_store.rs:40-59]()[crates/pa-daemon/src/session_store/read.rs:122-175]()[crates/pa-daemon/src/session_store/write.rs:28-71](). For details on file layout, tree navigation, forking, discovery, and related persistence behavior, see [Session Store and Tree Navigation](#6.1).

Sources: [crates/pa-daemon/src/session_store.rs:1-5]()[crates/pa-daemon/src/session_store.rs:40-59]()[crates/pa-daemon/src/session_store.rs:91-104]()[crates/pa-daemon/src/session_store/read.rs:122-175]()[crates/pa-daemon/src/session_store/view.rs:76-113]()[crates/pa-daemon/src/session_store/write.rs:28-71]()

### Session Persistence: Concepts and Code Entities

This diagram connects the user-facing idea of a session history to the store and module names used in the codebase.

```mermaid
flowchart LR
    User["Conversation history"] -->|"append_message"| SessionFile["SessionFile"]
    SessionFile -->|"open"| Read["session_store/read.rs"]
    SessionFile -->|"append and rewrite"| Write["session_store/write.rs"]
    SessionFile -->|"active branch view"| View["session_store/view.rs"]
```

Sources: [crates/pa-daemon/src/session_store.rs:40-59]()[crates/pa-daemon/src/session_store/read.rs:122-175]()[crates/pa-daemon/src/session_store/view.rs:76-113]()[crates/pa-daemon/src/session_store/write.rs:28-71]()

### Active Branch and Session Entries

Entries carry IDs and optional parent IDs. `SessionFile::branch` walks from the active leaf toward the root, providing the store’s active path through the session tree [crates/pa-daemon/src/session_store.rs:91-104]()[crates/pa-daemon/src/session_store/view.rs:86-113](). This diagram maps that navigation concept to the entry and view entities.

```mermaid
flowchart TD
    Leaf["Active leaf: leaf_id"] -->|"parent_id links"| Entry["SessionEntry"]
    Entry -->|"parent_id links"| Ancestor["Ancestor SessionEntry"]
    Entry -->|"indexed by id"| ById["SessionFile entry lookup"]
    Leaf -->|"branch walk"| Branch["SessionFile::branch"]
```

Sources: [crates/pa-daemon/src/session_store.rs:91-104]()[crates/pa-daemon/src/session_store/view.rs:76-113]()

---

## 6.2 Rosters, Usage, and Scheduled Jobs

This child page covers the roster, usage, and scheduling topics associated with session lifecycle management. For details on agent and supervisor roster updates, passivation, state getters, usage and cost sidecars, cron storage, heartbeats, and the scheduling catalog, see [Rosters, Usage, and Scheduled Jobs](#6.2).

Sources: [crates/pa-daemon/src/session_store.rs:1-5]()

### Session Lifecycle Topics and Child Page

The following diagram is a navigation map: it links the roster and scheduling topics in natural-language terms to the child page that documents them. It does not specify implementation paths or runtime flows.

```mermaid
flowchart LR
    Lifecycle["Agent and supervisor rosters"] --> Child["Rosters, Usage, and Scheduled Jobs"]
    Usage["Session usage and cost"] --> Child
    Scheduling["Cron and heartbeat scheduling"] --> Child
```

Sources: [crates/pa-daemon/src/session_store.rs:1-5]()

---

## Summary

Session persistence is centered on JSONL files and a `SessionFile` view of entries and the active branch [crates/pa-daemon/src/session_store.rs:1-5]()[crates/pa-daemon/src/session_store/view.rs:76-113](). The child pages provide the deeper coverage: [Session Store and Tree Navigation](#6.1) for persistence and navigation, and [Rosters, Usage, and Scheduled Jobs](#6.2) for roster, usage, and scheduling topics.

Sources: [crates/pa-daemon/src/session_store.rs:1-5]()[crates/pa-daemon/src/session_store/view.rs:76-113]()

---

