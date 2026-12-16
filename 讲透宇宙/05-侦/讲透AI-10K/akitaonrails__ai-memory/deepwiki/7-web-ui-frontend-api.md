<!-- source: DeepWiki mcp.deepwiki.com · repo akitaonrails/ai-memory · page 7 Web UI & Frontend API · fetched 2026-11-19 -->

# Web UI & Frontend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-web/src/html_auth.rs](crates/ai-memory-web/src/html_auth.rs)
- [crates/ai-memory-web/src/lib.rs](crates/ai-memory-web/src/lib.rs)
- [crates/ai-memory-web/src/mount.rs](crates/ai-memory-web/src/mount.rs)
- [crates/ai-memory-web/src/routes/index.rs](crates/ai-memory-web/src/routes/index.rs)
- [crates/ai-memory-web/src/routes/mod.rs](crates/ai-memory-web/src/routes/mod.rs)
- [crates/ai-memory-web/templates/projects.html](crates/ai-memory-web/templates/projects.html)

</details>



## Purpose and Scope

This page provides a high-level overview of the read-only web interface and JSON API exposed by `ai-memory` when web services are enabled [crates/ai-memory-web/src/lib.rs:1-8]. While primary agent interactions occur via the Model Context Protocol (MCP) or direct lifecycle hooks, the `ai-memory-web` crate delivers a transparency layer for human developers to audit consolidated knowledge, inspect project state, and query memory via custom frontends [crates/ai-memory-web/src/lib.rs:1-37]().

This is a parent page. Detailed technical specifications are documented in its child pages:
- **[Templates, Routes & Markdown Rendering](#7.1)** — Covers Askama template definitions, route modules (`index`, `project`, `page`, `search`, `statics`, `inbox`, `agents`), Tailwind assets, mount wiring, and the markdown rendering pipeline [crates/ai-memory-web/src/lib.rs:9-32]().
- **[JSON Frontend API (/api/v1)](#7.2)** — Covers the read-only JSON API surface exposed under `/api/v1`, dual-auth models, and HTTPS-via-proxy deployment topologies [crates/ai-memory-web/src/lib.rs:33-37]().

Sources: `[crates/ai-memory-web/src/lib.rs:1-37]()`

---

## High-Level Architecture & Request Flow

The HTTP server is powered by [Axum](https://github.com/tokio-rs/axum) and orchestrated via mount wiring routines in `crates/ai-memory-web/src/mount.rs` [crates/ai-memory-web/src/mount.rs:1-8](). Requests are dispatched to either server-rendered HTML views or the JSON API, both sharing a unified application state (`WebState`) containing a SQLite `ReaderPool` and a versioned filesystem `Wiki` reference [crates/ai-memory-web/src/lib.rs:71-87]().

### Web Subsystem Request Flow
```mermaid
graph TD
    Client["Client Browser / API Client"] --> Router["axum::Router crates/ai-memory-web/src/mount.rs"]
    Router --> SSR["Server-Side Rendering Stack crates/ai-memory-web/src/routes/"]
    Router --> API["JSON Frontend API crates/ai-memory-web/src/routes/api.rs"]
    
    SSR --> WebState["WebState crates/ai-memory-web/src/state.rs"]
    API --> WebState
    
    WebState --> ReaderPool["ai_memory_store::ReaderPool"]
    WebState --> WikiFS["ai_memory_wiki::Wiki"]
```
Sources: `[crates/ai-memory-web/src/mount.rs:1-15](), [crates/ai-memory-web/src/lib.rs:71-87]()`

---

## Templates, Routes & Markdown Rendering

The server-side rendering stack translates database metadata and filesystem markdown files into type-safe HTML using [Askama](https://github.com/djc/askama) templates [crates/ai-memory-web/src/routes/index.rs:6-15](). Route modules handle index cards, project views, individual page reads, FTS5 search queries, mail inboxes, and agent sessions [crates/ai-memory-web/src/lib.rs:9-32](). Markdown content is processed with support for custom wikilinks and strict sanitization.

### Web UI Component Interaction
```mermaid
graph TD
    User["User Browser"] --> Request["HTTP Request"]
    Request --> AxumRouter["axum::Router crates/ai-memory-web/src/mount.rs"]
    
    subgraph Server-Side Rendering
        AxumRouter --> IndexRoute["/ crates/ai-memory-web/src/routes/index.rs"]
        AxumRouter --> ProjectRoute["/w/:ws/:proj crates/ai-memory-web/src/routes/project.rs"]
        AxumRouter --> PageRoute["/w/:ws/:proj/p/*path crates/ai-memory-web/src/routes/page.rs"]
        AxumRouter --> SearchRoute["/search crates/ai-memory-web/src/routes/search.rs"]
        AxumRouter --> StaticRoute["/static/*path crates/ai-memory-web/src/routes/statics.rs"]
    end

    IndexRoute --> ProjectsView["templates::ProjectsView crates/ai-memory-web/src/templates.rs"]
    ProjectRoute --> ProjectView["templates::ProjectView crates/ai-memory-web/src/templates.rs"]
    PageRoute --> PageView["templates::PageView crates/ai-memory-web/src/templates.rs"]
    SearchRoute --> SearchView["templates::SearchView crates/ai-memory-web/src/templates.rs"]

    ProjectsView --> BaseHTML["templates/base.html"]
    ProjectView --> BaseHTML
    PageView --> BaseHTML
    SearchView --> BaseHTML

    BaseHTML --> TailwindCSS["static/tailwind.css"]
    BaseHTML --> LogoPNG["static/logo.png"]

    ProjectsView --> ReaderPool
    ProjectView --> ReaderPool
    PageView --> ReaderPool
    SearchRoute --> ReaderPool

    PageRoute --> WikiFS
```
Sources: `[crates/ai-memory-web/src/lib.rs:9-32](), [crates/ai-memory-web/src/routes/index.rs:1-150](), [crates/ai-memory-web/src/mount.rs:1-25]()`

The `ai-memory-web` crate uses `askama` for server-side rendering, with templates defined in the `templates/` directory [crates/ai-memory-web/templates/projects.html:1-5](). The root project listing and dashboard render summary metrics, capture health statistics, and pending OKF migration notices [crates/ai-memory-web/templates/projects.html:6-86]().

For detailed documentation on routing modules, Askama view models, Tailwind styling assets, prefix normalization, and markdown parsing, see **[Templates, Routes & Markdown Rendering](#7.1)**.

Sources: `[crates/ai-memory-web/src/lib.rs:1-45](), [crates/ai-memory-web/templates/projects.html:1-86](), [crates/ai-memory-web/src/routes/index.rs:1-150]()`

---

## JSON Frontend API (`/api/v1`)

The `/api/v1` namespace provides a strictly read-only JSON interface for querying workspaces, projects, page metadata, full markdown contents, back-links, and search results [crates/ai-memory-web/src/lib.rs:33-37](). Mutating operations are deliberately excluded from this surface; all writes must route through administrative endpoints or MCP tools [crates/ai-memory-web/src/lib.rs:33-37](). The authentication model supports both human session mechanisms and machine Bearer tokens via Axum extractors and middleware [crates/ai-memory-web/src/routes/mod.rs:38-115]().

For detailed endpoint schemas, error models, and HTTPS reverse-proxy deployment guidance, see **[JSON Frontend API (/api/v1)](#7.2)**.

Sources: `[crates/ai-memory-web/src/lib.rs:33-37](), [crates/ai-memory-web/src/routes/mod.rs:38-115]()`

---

