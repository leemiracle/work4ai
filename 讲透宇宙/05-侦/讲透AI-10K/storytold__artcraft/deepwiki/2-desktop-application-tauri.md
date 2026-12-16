<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft · page 2 Desktop Application (Tauri) · fetched 2026-11-19 -->

# Desktop Application (Tauri)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/artcraft-macos-publish.yml](.github/workflows/artcraft-macos-publish.yml)
- [_docs/dev_setup.md](_docs/dev_setup.md)

</details>



The Tauri desktop application located in `crates/desktop/artcraft` serves as the native shell and hybrid runtime for the ArtCraft desktop client [_docs/dev_setup.md:6](). It combines a high-performance Rust core with a React/TypeScript frontend via Tauri 2 IPC, providing local system integration, secure cookie and state persistence, local task queues, and direct or backend-routed integrations with AI providers.

As a parent page, this section provides a high-level summary of the Tauri application architecture. For detailed breakdowns, refer to the child pages:
- **Tauri Architecture**: [Tauri Architecture](#2.1)
- **Tauri Commands & Frontend IPC**: [Tauri Commands & Frontend IPC](#2.2)
- **Provider Service Integrations**: [Provider Service Integrations](#2.3)
- **Task Queue & Generation Pipeline**: [Task Queue & Generation Pipeline](#2.4)
- **Local State & Storage**: [Local State & Storage](#2.5)

---

## 1. Tauri Architecture

The Rust core bootstraps via `main.rs` and `lib.rs` inside `crates/desktop/artcraft/src/`, setting up application state, window configurations, thread pools, and native event listeners. Configuration variants such as `tauri.conf.json` and platform-specific overrides (`tauri-mac.conf.json`) govern window permissions, Tauri capabilities, and plugin bindings [.github/workflows/artcraft-macos-publish.yml:55]().

The application incorporates a vendored `tauri-plugin-http` bridge to handle loopback development origins, secure header injection, and cross-origin cookie syncing for first-party API requests [_docs/dev_setup.md:36]().

```mermaid
graph TB
    subgraph "Rust Core Entity Space"
        Main["main.rs<br/>crates/desktop/artcraft/src/main.rs"]
        Lib["lib.rs<br/>crates/desktop/artcraft/src/lib.rs"]
        CoreModule["core/ Module Layout<br/>(lifecycle, windows, threads, state)"]
        TauriConf["tauri.conf.json / tauri-mac.conf.json"]
        HttpPlugin["tauri-plugin-http bridge"]
    end

    Main -->|invokes| Lib
    Lib -->|initializes| CoreModule
    CoreModule -->|loads| TauriConf
    CoreModule -->|configures| HttpPlugin
```
Sources: [_docs/dev_setup.md:36](), [.github/workflows/artcraft-macos-publish.yml:55]()

For full details on bootstrap sequences, window management, thread layouts, and security capabilities, see [Tauri Architecture](#2.1).

---

## 2. Tauri Commands & Frontend IPC

The Rust backend exposes a rich command surface to the React frontend through Tauri IPC. These command modules handle preferences (`app_preferences`), runtime state (`app_state`), cost calculations (`cost_estimate`), file operations (`download`, `media_files`), job enqueuing (`enqueue`, `task_queue`), execution (`generate`), provider credentials (`providers`), and HTTP responses (`response`).

The frontend invokes these routines using typed wrappers in `frontend/libs/tauri-api` and listens for asynchronous backend events emitted through `frontend/libs/tauri-events`.

```mermaid
graph LR
    subgraph "Code Entity Space: Frontend IPC"
        TauriApi["libs/tauri-api"]
        TauriEvents["libs/tauri-events"]
    end

    subgraph "Code Entity Space: Rust Commands"
        CmdModules["Commands: app_preferences, enqueue, generate, task_queue"]
    end

    TauriApi -->|invokes IPC| CmdModules
    CmdModules -->|emits events| TauriEvents
```
Sources: [.github/workflows/artcraft-macos-publish.yml:1-60]()

For a complete catalogue of command handlers, module structures, and event channels, see [Tauri Commands & Frontend IPC](#2.2).

---

## 3. Provider Service Integrations

Located under `crates/desktop/artcraft/src/services`, the provider integration layer coordinates direct communication with external AI services including `storyteller`, `grok`, `midjourney`, `sora`, and `worldlabs`. This service layer manages provider-specific cookie jars, credential stores, custom request serialization, and polling strategies.

Notably, services like Midjourney incorporate specialized webview-based authentication flows to capture session cookies and authorization tokens directly from interactive sign-in windows.

```mermaid
graph TB
    subgraph "Code Entity Space: Provider Services"
        ServiceMod["crates/desktop/artcraft/src/services"]
        StorytellerSvc["storyteller service"]
        GrokSvc["grok service"]
        MidjourneySvc["midjourney service (webview sign-in)"]
        SoraSvc["sora service"]
        WorldlabsSvc["worldlabs service"]
    end

    ServiceMod --> StorytellerSvc
    ServiceMod --> GrokSvc
    ServiceMod --> MidjourneySvc
    ServiceMod --> SoraSvc
    ServiceMod --> WorldlabsSvc
```
Sources: [_docs/dev_setup.md:83](), [.github/workflows/artcraft-macos-publish.yml:1-30]()

For deep dives into request construction, cookie management, and provider workarounds, see [Provider Service Integrations](#2.3).

---

## 4. Task Queue & Generation Pipeline

Content generation requests originate from the React prompt interfaces, passing through `enqueue` and `generate` Tauri commands. The desktop core manages a local SQLite-backed task queue and background polling worker that evaluates estimated costs, submits jobs to the chosen provider or backend API, tracks execution status, and downloads completed artifacts into the local media library.

```mermaid
graph TB
    subgraph "Natural Language & Code Pipeline"
        UI["PromptBox UI / Generation Interface"]
        EnqueueCmd["enqueue & generate Tauri Commands"]
        TaskQueue["Local Task Queue & Polling Worker"]
        CostEstimate["Cost Estimation Module"]
        MediaLib["Media Library / Storage"]
    end

    UI -->|submits request| EnqueueCmd
    EnqueueCmd -->|estimates cost| CostEstimate
    EnqueueCmd -->|registers task| TaskQueue
    TaskQueue -->|downloads assets| MediaLib
```
Sources: [_docs/dev_setup.md:84](), [.github/workflows/artcraft-macos-publish.yml:1-40]()

For detailed specifications on the execution lifecycle, background workers, and progress reporting, see [Task Queue & Generation Pipeline](#2.4).

---

## 5. Local State & Storage

The desktop application relies on robust local persistence mechanisms managed by the Rust core. This includes a SQLite task database initialized via migration scripts under `_database/sql/artcraft_migrations`, `.sqlx` offline query compilation metadata, persistent cookie store crates, local media file caching layers, and user preference stores [_docs/dev_setup.md:84]().

```mermaid
graph TB
    subgraph "Code Entity Space: Local Storage"
        SqliteDB["SQLite Task Database"]
        Migrations["_database/sql/artcraft_migrations"]
        SqlxMeta[".sqlx Offline Query Metadata"]
        CookieStore["Cookie Store & Persistence"]
        MediaCache["Local Media Cache"]
    end

    SqliteDB --> Migrations
    SqliteDB --> SqlxMeta
    SqliteDB --> CookieStore
    SqliteDB --> MediaCache
```
Sources: [_docs/dev_setup.md:84](), [.github/workflows/artcraft-macos-publish.yml:1-25]()

For comprehensive details on database schemas, migration runners, `.sqlx` workflows, and cookie persistence, see [Local State & Storage](#2.5).

---

