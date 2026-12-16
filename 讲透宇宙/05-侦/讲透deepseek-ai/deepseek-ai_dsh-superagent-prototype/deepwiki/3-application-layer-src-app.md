<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/dsh-superagent-prototype · page 3 Application Layer (src/app) · fetched 2026-11-19 -->

# Application Layer (src/app)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/001-domain.md](docs/001-domain.md)
- [src/app/effects.ts](src/app/effects.ts)
- [src/app/runtime.ts](src/app/runtime.ts)
- [src/app/sessions.ts](src/app/sessions.ts)
- [src/app/settings.ts](src/app/settings.ts)

</details>



The application layer (`src/app`) serves as the runtime host and composition root for `dsh-superagent`. It bridges the core domain engine (`src/core`) with external channels, persistence, configuration blocks, background effects, management HTTP APIs, and agent tools. It acts as the orchestration layer that coordinates state transitions, process execution, and service lifecycles [src/app/runtime.ts:54-58]().

### Runtime Composition and Subsystems

Title: Runtime Composition and Subsystems

```mermaid
graph TD
  subgraph NaturalLanguageSpace
    NL_Startup["RuntimeHostStartup"]
    NL_Store["StoreAccess"]
    NL_Effects["AsyncEffects"]
    NL_Settings["ConfigValidation"]
  end
  subgraph CodeEntitySpace
    CE_Runtime["Runtime in src/app/runtime.ts"]
    CE_Store["Store in src/app/store.ts"]
    CE_Effects["Effects in src/app/effects.ts"]
    CE_Settings["Settings in src/app/settings.ts"]
  end
  NL_Startup --> CE_Runtime
  NL_Store --> CE_Store
  NL_Effects --> CE_Effects
  NL_Settings --> CE_Settings
  CE_Runtime --> CE_Store
  CE_Runtime --> CE_Effects
  CE_Runtime --> CE_Settings
  classDef default stroke:#000,fill:#fff;
```
Sources: [src/app/runtime.ts:59-88](), [src/app/store.ts:1-50](), [src/app/effects.ts:46-60](), [src/app/settings.ts:82-90](), [src/app/http.ts:1-50]()

---

## 3.1 Runtime Composition and Lifecycle

The runtime composition root [src/app/runtime.ts:59-88]() initializes and links core subsystems, including database locking, startup probes, pass scheduling, and graceful shutdown handling. For full details on the runtime service, state directory locking via `proper-lockfile`, retry-health tracking, and version management, see [Runtime Composition and Lifecycle](#3.1).

Sources: [src/app/runtime.ts:59-88]()

---

## 3.2 Persistence: Store and Migrations

Persistence is anchored by SQLite via [src/app/store.ts](), providing atomic block-scoped updates, memory repositories, key-value stores (`KV`), and automated schema migrations. For details on SQLite store read-paths, memory caching, and migration passes, see [Persistence: Store and Migrations](#3.2).

Sources: [src/app/store.ts:1-60]()

---

## 3.3 Effects Queue and Delivery

Side effects—such as asynchronous assessments, ticket launches, delivery callbacks, and outbox replies—are managed through a durable SQLite-backed queue [src/app/effects.ts:43-59](). The queue handles concurrency limits, exponential backoff, and the `Later` control signal when worker slots are full. For details on effect kinds, retry parameters, and notices, see [Effects Queue and Delivery](#3.3).

Title: Effects Queue and Delivery Dispatch

```mermaid
graph TD
  subgraph NaturalLanguageSpace
    NL_Enqueue["EnqueueSideEffect"]
    NL_Run["RunPayloadHandler"]
    NL_Rate["RateLimitBackoff"]
  end
  subgraph CodeEntitySpace
    CE_Effects["Effects in src/app/effects.ts"]
    CE_Enqueue["enqueue method"]
    CE_Dispatch["dispatch method"]
  end
  NL_Enqueue --> CE_Enqueue
  NL_Run --> CE_Dispatch
  NL_Rate --> CE_Effects
  CE_Enqueue --> CE_Effects
  CE_Dispatch --> CE_Effects
  classDef default stroke:#000,fill:#fff;
```
Sources: [src/app/effects.ts:43-85]()

---

## 3.4 Settings and Configuration Blocks

Block-scoped settings validation, optimistic concurrency controls, and origin guards are implemented in `Settings` [src/app/settings.ts:82-90](). It handles policy synchronization across sources and environment adjustments. For details on settings history, optimistic revisions, and policy versioning, see [Settings and Configuration Blocks](#3.4).

Sources: [src/app/settings.ts:82-107]()

---

## 3.5 Model Surface: Resources, Cards, and Views

The application layer exposes structured views, card projections, and markdown resources under `src/app/views` and `src/app/cards.ts`. These render system states for the management panel and session contexts. For details on `readResource` routes, view renderers, and text caching, see [Model Surface: Resources, Cards, and Views](#3.5).

Sources: [src/app/runtime.ts:117-122]()

---

## 3.6 HTTP API and Panel Server

Management routes are hosted under `/orchestrator/api`, providing the backend contract for the embedded React management panel, link generation, and client navigation [src/app/http.ts](). For details on API endpoints, request handling, and navigation contracts, see [HTTP API and Panel Server](#3.6).

Sources: [src/app/runtime.ts:32-32](), [src/app/http.ts:1-50]()

---

