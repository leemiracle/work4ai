<!-- source: DeepWiki mcp.deepwiki.com · repo ethanplusai/sellbird · page 5 Web Dashboard · fetched 2026-11-17 -->

# Web Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dashboard.gif](docs/dashboard.gif)
- [docs/dashboard.md](docs/dashboard.md)
- [sellbird/dashboard.py](sellbird/dashboard.py)

</details>



## Purpose and Scope

The Web Dashboard provides a local-first management interface for controlling, monitoring, and configuring the Sellbird outreach pipeline. Built as a FastAPI backend paired with a zero-build static Single Page Application (SPA), it exposes controls for the outbox decision desk, pipeline discovery runs, campaign feedback, and system health metrics [Sources: `[sellbird/dashboard.py:1-60]`, `[docs/dashboard.md:1-16]()`].

This page serves as a high-level parent overview. For detailed technical specifications, refer to the child pages:
- [Dashboard API Server](#5.1) — FastAPI routes, middleware, process control, stats/today/live-status endpoints, and environment variable writers.
- [Frontend SPA](#5.2) — Client-side state in `app.js`, UI tabs, outbox review desk, themes, polling, and vendored assets.
- [Dashboard Authentication](#5.3) — Token guard middleware, loopback address binding, token generation in `dashboard-token`, and authorization flows.

---

```mermaid
graph TD
    Client["Browser SPA Client sellbird/web/"] -->|"HTTP / WebSocket + Bearer Token"| Guard["dashboard_auth.DashboardGuard sellbird/dashboard.py:65"]
    Guard -->|"Valid Principal"| Policy["agent_policy.AgentPolicy sellbird/dashboard.py:64"]
    Policy -->|"Context Set"| Home["home_middleware sellbird/dashboard.py:91"]
    Home -->|"ContextVar use_home"| App["FastAPI app sellbird/dashboard.py:60"]
    App -->|"SQL queries"| DB["SQLite DB data/sellbird.db sellbird/dashboard.py:38"]
    App -->|"Process Control"| Proc["Subprocess Popen sellbird/dashboard.py:99"]

    sub-topic-sources[Sources: sellbird/dashboard.py:38-99, docs/dashboard.md:1-16]
```

---

## 5.1 Dashboard API Server

The dashboard backend is implemented as a lightweight FastAPI application configured without public OpenAPI schemas (`docs_url=None`, `redoc_url=None`, `openapi_url=None`) to ensure the endpoints remain strictly dedicated to the local control UI [Sources: `[sellbird/dashboard.py:58-60]()`]. It coordinates process control for background execution, exposes pipeline telemetry endpoints (`/today`, `/stats`), handles live status queries against `data/sellbird.db`, and manages atomic writes to `.env` configuration files [Sources: `[sellbird/dashboard.py:38-185]()`].

For deep technical details on the router handlers, background process management, and configuration persistence routines, see [Dashboard API Server](#5.1).

Sources: `[sellbird/dashboard.py:1-185]()`

---

## 5.2 Frontend SPA

The client-side dashboard consists of vanilla HTML, CSS, and modular JavaScript served directly from `sellbird/web/` without any compilation bundlers or framework build steps [Sources: `[docs/dashboard.md:15-16]()`]. The interface is organized into logical functional groups across the sidebar: **Work** (Today, Outbox, Conversations), **Pipeline** (Signals, Discover, Companies/Contacts, Campaigns), and **System** (Activity, Usage, Controls, Settings, Help) [Sources: `[docs/dashboard.md:22-37]()`]. It features an outbox review desk supporting keyboard shortcuts (`J`/`K` navigation, `A` approval, `E` editing, `R` rejection) and dynamic theme switching [Sources: `[docs/dashboard.md:26-44]()`].

For detailed information regarding state management in `app.js`, tab structures, polling intervals, and vendored styling tokens, see [Frontend SPA](#5.2).

Sources: `[docs/dashboard.md:1-45]()`

---

## 5.3 Dashboard Authentication

Because the dashboard can alter mail transmission configurations, approve outreach emails in the outbox, and trigger pipeline execution, it enforces strict local security boundaries [Sources: `[docs/dashboard.md:9-11]()`]. On startup, a random bearer token is generated and stored in `data/dashboard-token` (restricted to the owner's user profile) [Sources: `[sellbird/dashboard.py:43]()`, `[docs/dashboard.md:9-13]()`]. The FastAPI server binds exclusively to loopback addresses (`127.0.0.1`, `::1`, `localhost`) and validates `Host` headers to prevent cross-site request forgery or external network exposure [Sources: `[docs/dashboard.md:11-12]()`].

```mermaid
graph TD
    Request["Incoming HTTP Request"] --> CheckHost{"Loopback Host Check"}
    CheckHost -->|"Invalid Host"| Refuse1["403 Forbidden"]
    CheckHost -->|"Valid Loopback"| CheckToken{"Authorization: Bearer Token"}
    CheckToken -->|"Missing / Invalid"| Refuse2["401 Unauthorized"]
    CheckToken -->|"Matches data/dashboard-token"| Allow["Execute Route Handler sellbird/dashboard.py:60"]

    sub-topic-sources[Sources: sellbird/dashboard.py:58-66, docs/dashboard.md:9-13]
```

For complete technical specifications on token generation, request guards, loopback enforcement, and authorization middleware, see [Dashboard Authentication](#5.3).

Sources: `[sellbird/dashboard.py:31-66]()`, `[docs/dashboard.md:9-13]()`

---

