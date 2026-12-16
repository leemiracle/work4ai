<!-- source: DeepWiki mcp.deepwiki.com · repo The-Vibe-Company/quivr · page 7 Quivr Search Web App · fetched 2026-11-19 -->

# Quivr Search Web App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quivr-search/README.md](quivr-search/README.md)
- [quivr-search/feed.mjs](quivr-search/feed.mjs)
- [quivr-search/package-lock.json](quivr-search/package-lock.json)
- [quivr-search/package.json](quivr-search/package.json)
- [quivr-search/server.mjs](quivr-search/server.mjs)
- [quivr-search/src/App.tsx](quivr-search/src/App.tsx)
- [quivr-search/src/components/feed/FeedPage.tsx](quivr-search/src/components/feed/FeedPage.tsx)
- [quivr-search/src/components/feed/Reader.tsx](quivr-search/src/components/feed/Reader.tsx)
- [quivr-search/src/components/feed/SideColumn.tsx](quivr-search/src/components/feed/SideColumn.tsx)
- [quivr-search/src/dashboard.css](quivr-search/src/dashboard.css)
- [quivr-search/src/lib/feed.ts](quivr-search/src/lib/feed.ts)
- [quivr-search/src/lib/search.ts](quivr-search/src/lib/search.ts)
- [quivr-search/src/vite-env.d.ts](quivr-search/src/vite-env.d.ts)
- [quivr-search/tests/dashboard.spec.ts](quivr-search/tests/dashboard.spec.ts)
- [quivr-search/tests/feed.spec.ts](quivr-search/tests/feed.spec.ts)
- [quivr-search/tests/server.test.mjs](quivr-search/tests/server.test.mjs)
- [scripts/demo.py](scripts/demo.py)

</details>



Overview of the `quivr-search` Node/React facade and dashboard sitting in front of the engine [quivr-search/README.md:1-3](). This page covers the architecture of the web application layer, which provides a monitoring dashboard [quivr-search/README.md:3](), ingestion handlers, live Server-Sent Events (SSE) change streams, and explorer tools. 

For details, see the child pages:
- [Facade Server](#7.1) — server.mjs auth/session cookies, proxying to `QUIVR_API_URL`, SSE multiplexing, feed.mjs catalog hydration and resync, explore.mjs, admin.mjs, alerts.mjs, caching and CSRF protections.
- [React UI Components](#7.2) — App.tsx view switching, Feed/Alerts/Sources/Admin/Explorer views, lib/ clients, styling and theme, RailIcons and shared ui.tsx.
- [Frontend Testing](#7.3) — node:test server suites, Playwright specs (dashboard, feed, explorer, connectors, admin-health-live), journeys e2e config, fake engine harness, perf scripts.

---

## Architecture Overview

The Quivr Search application (`quivr-search/`) bridges browser clients to the underlying Go engine through an isomorphic Node.js facade (`server.mjs`) [quivr-search/server.mjs:1-3]() and a React 19 single-page application (`src/App.tsx`) [quivr-search/src/App.tsx:1-12](). Engine credentials (`QUIVR_API_KEY`) and internal topology remain strictly server-side, protecting downstream components from direct browser exposure [quivr-search/server.mjs:1]().

```mermaid
title "Quivr Search Request Flow"
graph TD
  Browser["Browser Client (React / Vite)"] -->|"/v0/* or /demo/*"| Facade["Facade Server (server.mjs)"]
  Facade -->|"Proxy / Resync / SSE Multiplex"| Engine["Quivr Go Core Engine (QUIVR_API_URL)"]
  
  subgraph "Facade Subsystems"
    Facade --> Feed["feed.mjs (Catalog & Feed)"]
    Facade --> Explore["explore.mjs (Explorer & Facets)"]
    Facade --> Admin["admin.mjs (Admin & Metrics)"]
    Facade --> Alerts["alerts.mjs (Alerts & Matches)"]
  end

  classDef primary fill:#f5f5f5,stroke:#333,stroke-width:1px;
  class Browser,Facade,Engine primary;
```
Sources: [quivr-search/README.md:1-15](), [quivr-search/server.mjs:1-176]()

---

## Subsystem Summary

### 1. Facade Server (`server.mjs`)
The Node.js backend handles session cookies, proxies requests to `QUIVR_API_URL`, manages SSE multiplexing, coordinates catalog resynchronization, and enforces CSRF and same-origin policies. For implementation details, see [Facade Server](#7.1).

### 2. React UI Components (`src/App.tsx`)
Built with React 19 and Vite, the frontend features a slim navigation rail, view routing (`Feed`, `Alerts`, `Sources`, `Admin`, and `Explorer`), and unified state management libraries. For UI layouts and styling paradigms, see [React UI Components](#7.2).

### 3. Frontend Testing Framework (`tests/`)
Comprises `node:test` server test suites, Playwright functional specs against real or fake engine harnesses (`tests/dashboard.spec.ts`), end-to-end user journeys, and bundle performance regression metrics. For testing methodologies, see [Frontend Testing](#7.3).

```mermaid
title "Frontend Component to Code Entity Mapping"
graph LR
  UI["React View (App.tsx)"] --> APIClient["HTTP Client (src/lib/search.ts)"]
  APIClient --> FacadeRoute["Facade Route (server.mjs)"]
  FacadeRoute --> CoreAPI["Engine API Handler"]

  classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
  class UI,APIClient,FacadeRoute,CoreAPI code;
```
Sources: [quivr-search/server.mjs:1-50](), [quivr-search/src/App.tsx:1-100](), [quivr-search/src/lib/search.ts:1-77]()

---

