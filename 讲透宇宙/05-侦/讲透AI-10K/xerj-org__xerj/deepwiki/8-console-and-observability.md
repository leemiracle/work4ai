<!-- source: DeepWiki mcp.deepwiki.com · repo xerj-org/xerj · page 8 Console and Observability · fetched 2026-11-19 -->

# Console and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/playbooks/CONSOLE_UX_REWORK.md](demo/playbooks/CONSOLE_UX_REWORK.md)
- [engine/crates/xerj-console-api/src/bootstrap.rs](engine/crates/xerj-console-api/src/bootstrap.rs)
- [engine/crates/xerj-console-api/src/dashboards.rs](engine/crates/xerj-console-api/src/dashboards.rs)
- [engine/crates/xerj-console-api/src/error.rs](engine/crates/xerj-console-api/src/error.rs)
- [engine/crates/xerj-console-api/src/indices.rs](engine/crates/xerj-console-api/src/indices.rs)
- [engine/crates/xerj-console-api/src/lib.rs](engine/crates/xerj-console-api/src/lib.rs)
- [engine/crates/xerj-console-api/src/router.rs](engine/crates/xerj-console-api/src/router.rs)
- [engine/crates/xerj-console-api/src/seed.rs](engine/crates/xerj-console-api/src/seed.rs)
- [landing/docs/metrics.html](landing/docs/metrics.html)
- [xerj-ux/assets/base.css](xerj-ux/assets/base.css)
- [xerj-ux/index.html](xerj-ux/index.html)
- [xerj-ux/src/dashboards/agent-memory.js](xerj-ux/src/dashboards/agent-memory.js)
- [xerj-ux/src/dashboards/second-brain.js](xerj-ux/src/dashboards/second-brain.js)
- [xerj-ux/src/data/backends/xerj.js](xerj-ux/src/data/backends/xerj.js)
- [xerj-ux/src/data/dashboard-api.js](xerj-ux/src/data/dashboard-api.js)
- [xerj-ux/src/data/dashboard-store.js](xerj-ux/src/data/dashboard-store.js)
- [xerj-ux/src/data/panel-query.js](xerj-ux/src/data/panel-query.js)
- [xerj-ux/src/data/second-brain-api.js](xerj-ux/src/data/second-brain-api.js)
- [xerj-ux/src/ux/ego-ledger.js](xerj-ux/src/ux/ego-ledger.js)
- [xerj-ux/src/ux/panel-render.js](xerj-ux/src/ux/panel-render.js)
- [xerj-ux/src/xerj-console-auth.js](xerj-ux/src/xerj-console-auth.js)
- [xerj-ux/src/xerj-console-sync.js](xerj-ux/src/xerj-console-sync.js)

</details>



This page provides a high-level overview of XERJ's built-in console and its observability features. The console offers a web-based user interface for managing and interacting with XERJ, while the observability features expose Prometheus metrics for monitoring the system's health and performance. Detailed information for each of these areas can be found in their respective child pages.

## Built-in Console (xerj-console-api and xerj-ux)

XERJ includes a built-in web console, accessible via the `/_xerj-console/*` URL namespace. This console is composed of two main components: `xerj-console-api` (the backend API) and `xerj-ux` (the frontend user interface). The `xerj-console-api` crate provides the HTTP API endpoints for authentication, user preferences, dashboard management, data source configuration, and more. The `xerj-ux` crate contains the Single Page Application (SPA) assets, including `index.html`, `login.html`, and `setup.html`, along with the JavaScript dashboards.

The console's API router, defined in [engine/crates/xerj-console-api/src/router.rs](), handles various functionalities such as magic-link and passkey authentication flows. It also exposes endpoints for managing dashboards, which are stored as editable backend data rather than fixed code. This allows operators to customize dashboard layouts, panel geometry, and queries. The `xerj-ux` frontend then renders these dashboards, offering insights into different aspects of XERJ, such as AI Overview, RAG Quality, Vector Index, Agent Memory, Second Brain, Logs, and Anomaly Detection.

For details, see [Built-in Console (xerj-console-api and xerj-ux)](#8.1).

### Console Architecture Overview

The console's architecture separates the backend API from the frontend assets, allowing for flexible deployment and interaction. The `xerj-console-api` provides the data and logic, while `xerj-ux` consumes these APIs to present a rich user experience.

```mermaid
graph TD
    subgraph "XERJ Server"
        A[":8080 /_xerj-console/*"] --> B(axum Router)
        B --> C{/_xerj-console/api/v1/...}
        B --> D{/_xerj-console/assets}
    end

    subgraph "xerj-console-api (Rust Crate)"
        C --> C1(auth::magic::redeem)
        C --> C2(dashboards::list)
        C --> C3(data_sources::search)
        C --> C4(seed::seed_specs)
        C --> C5(indices::ensure_all)
    end

    subgraph "xerj-ux (Frontend SPA)"
        D --> D1(index.html)
        D --> D2(login.html)
        D --> D3(setup.html)
        D --> D4(CSS/JS/Fonts)
        D1 -- API Calls --> C
        D2 -- API Calls --> C
        D3 -- API Calls --> C
        D4 -- Renders --> D5(Dashboards: "AI Overview", "Second Brain", etc.)
        D5 -- Interacts with --> C
    end

    style C1 fill:#f9f,stroke:#333,stroke-width:2px
    style C2 fill:#f9f,stroke:#333,stroke-width:2px
    style C3 fill:#f9f,stroke:#333,stroke-width:2px
    style C4 fill:#f9f,stroke:#333,stroke-width:2px
    style C5 fill:#f9f,stroke:#333,stroke-width:2px
    style D5 fill:#ccf,stroke:#333,stroke-width:2px
```
Sources: [engine/crates/xerj-console-api/src/router.rs:42-147](), [engine/crates/xerj-console-api/src/seed.rs:1-57](), [xerj-ux/index.html](), [xerj-ux/src/dashboards/second-brain.js:1-92]()

### Dashboard Seeding

Upon first launch, XERJ seeds a set of built-in dashboards into the `.xerj_dashboards` index. This process, managed by the `seed.rs` module in `xerj-console-api`, transforms hardcoded dashboard definitions from `xerj-ux/src/dashboards/*.js` into editable data. Each seeded dashboard receives a stable, deterministic ID (e.g., `default-ai-overview`) and is marked as `managed = true` and `owner = "system"`. This ensures that while these default dashboards are immediately available, they can also be customized and persisted by the operator. The seeding process is idempotent, meaning it only creates dashboards if they don't already exist or if a new `SEED_REVISION` is detected, preventing accidental overwrites of user modifications.

```mermaid
graph TD
    A[xerj-console-api/src/seed.rs] --> B{seed_specs()}
    B --> C{BUILTIN_DASHBOARD_COUNT}
    C --> D[DashboardSpec: "ai-overview"]
    C --> E[DashboardSpec: "second-brain"]
    D --> D1[PanelSpec: "queries", "metric"]
    D --> D2[PanelSpec: "tokenFlow", "flowband"]
    E --> E1[PanelSpec: "ego", "ego"]
    E --> E2[PanelSpec: "scrub", "scrub"]
    B -- on every boot --> F{Check .xerj_dashboards index}
    F -- absent ID or new SEED_REVISION --> G[Create/Update Dashboard Document]
    F -- present ID, version > 1 --> H[Skip (user edit)]
    G --> I[.xerj_dashboards index]
    I -- read by --> J[xerj-ux Dashboards]
```
Sources: [engine/crates/xerj-console-api/src/seed.rs:1-141](), [engine/crates/xerj-console-api/src/seed.rs:136-137](), [xerj-ux/src/dashboards/second-brain.js:41-89]()

## Metrics and Observability

XERJ provides a Prometheus-compatible metrics endpoint at `/v1/metrics` for monitoring its internal state and performance. This endpoint exposes various metrics, including `IntCounterVec` for cumulative counts and `HistogramVec` for measuring distributions, categorized by index and query type.

The `prometheus` crate, specified in [engine/Cargo.toml:90-92](), is used for metrics collection. Notably, XERJ configures this dependency with `default-features = false` to avoid pulling in the `protobuf` feature, which could introduce security vulnerabilities related to uncontrolled recursion during protobuf parsing. XERJ only encodes metrics to the text exposition format, not parsing protobuf.

Key observability patterns include the `ActiveSearchGuard` RAII pattern, which ensures proper metric recording for search operations, and the `ingest_memory_trace` module for tracking Resident Set Size (RSS) memory usage during data ingestion. Comprehensive documentation for these metrics is available at `landing/docs/metrics.html`.

For details, see [Metrics and Observability](#8.2).

### Metrics Collection Flow

```mermaid
graph TD
    A[XERJ Engine Operations] --> B{Metrics Collection}
    B --> C(IntCounterVec: "query_count", "ingest_docs_total")
    B --> D(HistogramVec: "query_latency_seconds")
    C -- by index, query type --> E[Prometheus Metrics Struct]
    D -- by index, query type --> E
    F[ActiveSearchGuard RAII] --> B
    G[ingest_memory_trace module] --> B
    E --> H[/:8080/v1/metrics Endpoint]
    H -- Scraped by --> I[Prometheus Server]
    I --> J[Grafana/Alerting]
```
Sources: [engine/crates/xerj-common/src/metrics.rs](), [engine/Cargo.toml:90-92]()

---

