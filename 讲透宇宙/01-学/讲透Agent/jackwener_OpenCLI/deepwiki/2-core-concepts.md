<!-- source: DeepWiki mcp.deepwiki.com · repo jackwener/OpenCLI · page 2 Core Concepts · fetched 2026-11-13 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cli-manifest.json](cli-manifest.json)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/adapters/index.md](docs/adapters/index.md)
- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [skills/opencli-usage/SKILL.md](skills/opencli-usage/SKILL.md)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)

</details>



This page introduces the fundamental architectural concepts that underpin OpenCLI's design. Understanding these four pillars—adapters and registration, authentication strategies, browser sessions and tab leases, and the declarative pipeline/template layer—is essential for both using and extending OpenCLI.

**Scope**: This document provides conceptual overviews with architectural context. For detailed implementation guides, see child pages:
- [Adapters and the Registry](#2.1) — What an adapter is, registration via `cli()`, metadata, and the `cli-manifest.json` fast path.
- [Authentication Strategies](#2.2) — The `Strategy` enum (`PUBLIC`, `COOKIE`, `HEADER/INTERCEPT`, `UI`, `LOCAL`), performance tradeoffs, and capability routing.
- [Browser Sessions, Tabs and Slots](#2.3) — Browser Bridge extension, session leases, foreground/background windows, and the slot scheduler (`OPENCLI_SITE_SLOTS`).
- [Template Engine and Expression Syntax](#2.4) — The `${{}}` syntax, pipeline variables, and `render()` / `evalExpr()` implementation.

---

## Adapters and the Registry

An **adapter** is the fundamental unit of functionality in OpenCLI. Each adapter defines how to retrieve data from a specific website endpoint or application, transforming it into a standardized CLI command [cli-manifest.json:1-31](). OpenCLI maintains a central registry of commands [src/registry.ts:125-130]().

The registration system supports a high-performance **Fast Path** via `cli-manifest.json` compiled by `src/build-manifest.ts`, which registers command definitions instantly without loading full implementations [src/discovery.ts:98-116](). When a command is invoked, the execution engine (`src/execution.ts`) validates arguments (`coerceAndValidateArgs`) and dispatches to either an imperative JavaScript function `func(args)` or `func(page, args)`, or executes a declarative pipeline [src/execution.ts:53-153]().

For details, see [Adapters and the Registry](#2.1).

**Adapter Discovery and Execution Flow**
```mermaid
graph TB
    subgraph "Natural_Language_Space"
    A[""User Command""] --> B[""Fast Path Manifest""]
    end

    subgraph "Code_Entity_Space"
    B --> C[""loadFromManifest() in src/discovery.ts""]
    C --> D[""registerCommand() in src/registry.ts""]
    D --> E[""coerceAndValidateArgs() in src/execution.ts""]
    E --> F[""runCommand() in src/execution.ts""]
    end

    Sources: ["src/discovery.ts:122-161, src/registry.ts:131-157, src/execution.ts:53-153"]
```

---

## Authentication Strategies

The `Strategy` enum defines authentication tiers that balance performance against access requirements [src/registry.ts:7-13](). Strategies dictate whether commands execute in a lightweight Node.js context or inside an authenticated browser session via the Browser Bridge daemon [src/registry.ts:184-201]().

### Strategy Summary

| Strategy Enum | Auth Model | Execution Context | Description |
|---|---|---|---|
| `PUBLIC` | None | Node.js (Fastest) | Unauthenticated public APIs and public endpoints [src/registry.ts:8]() |
| `LOCAL` | Local file/env | Node.js | Local device or environment inspection [src/registry.ts:9]() |
| `COOKIE` | Session cookies | Browser Bridge | Reuses logged-in browser cookies [src/registry.ts:10]() |
| `INTERCEPT` | XHR / Store Tapping | Browser Bridge | Intercepts internal API payloads and responses [src/registry.ts:11]() |
| `UI` | DOM Automation | Browser Bridge | Drives UI interactions (click, type, navigate) [src/registry.ts:12]() |

For details, see [Authentication Strategies](#2.2).

**Strategy Routing to Execution Context**
```mermaid
graph TB
    subgraph "Natural_Language_Space"
    NL1[""Public API Request""] --> S1[""Strategy.PUBLIC""]
    NL2[""Browser Login Session""] --> S2[""Strategy.COOKIE / INTERCEPT / UI""]
    end

    subgraph "Code_Entity_Space"
    S1 --> C1[""NonBrowserCommandFunc in src/registry.ts""]
    S2 --> C2[""browserSession() in src/runtime.ts""]
    end

    Sources: ["src/registry.ts:7-13, src/registry.ts:86-90, src/runtime.ts:60-82"]
```

---

## Browser Sessions, Tabs and Slots

OpenCLI implements a three-tier architecture connecting the CLI client, a local micro-daemon (`localhost:19825`), and the Chrome extension [src/runtime.ts:1-15](). Browser automation relies on named `--session` leases, ephemeral vs persistent `siteSession` lifecycles, and owned-tab cleanup (`OPENCLI_CLOSE_OWNED_TAB`) [README.md:124-140]().

To prevent site rate-limiting or concurrency contention, the `OPENCLI_SITE_SLOTS` scheduler queues concurrent requests per domain using `src/site-slots.ts` [src/execution.ts:33-34]().

For details, see [Browser Sessions, Tabs and Slots](#2.3).

**Browser Session and Slot Architecture**
```mermaid
graph TB
    subgraph "Natural_Language_Space"
    NL[""Concurrent Browser Task""] --> S[""Site Slot Scheduler""]
    end

    subgraph "Code_Entity_Space"
    S --> C1[""acquireSiteSlot() in src/browser/daemon-client.ts""]
    C1 --> C2[""browserSession() in src/runtime.ts""]
    C2 --> C3[""BrowserBridge in src/browser/index.js""]
    end

    Sources: ["src/execution.ts:33-34, src/runtime.ts:1-15, src/browser/daemon-client.ts:34"]
```

---

## Template Engine and Expression Syntax

Pipeline adapters and declarative definitions utilize a `${{ }}` expression template syntax for dynamic argument resolution and data manipulation. The evaluation engine (`src/pipeline/template.ts`) binds variables such as `args`, `item`, `index`, and `data`, supporting pipe filters, path resolution, and arithmetic operations.

For details, see [Template Engine and Expression Syntax](#2.4).

**Template Evaluation Pipeline**
```mermaid
graph TB
    subgraph "Natural_Language_Space"
    T[""Expression Template ${{ item.title }}""] --> E[""Template Evaluator""]
    end

    subgraph "Code_Entity_Space"
    E --> F[""render() / evalExpr() in src/pipeline/template.ts""]
    F --> G[""executePipeline() in src/pipeline/index.ts""]
    end

    Sources: ["src/execution.ts:28, src/registry.ts:49"]
```

---

## Core Entity Mapping

This diagram maps high-level OpenCLI concepts to their corresponding code entities in the codebase:

**Natural Language to Code Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
    NC1[""Adapter Registry""]
    NC2[""Authentication Tier""]
    NC3[""Browser Factory""]
    NC4[""Site Slot Queue""]
    end

    subgraph "Code_Entity_Space"
    CE1[""getRegistry() in src/registry.ts""]
    CE2[""Strategy enum in src/registry.ts""]
    CE3[""BrowserBridge in src/runtime.ts""]
    CE4[""acquireSiteSlot() in src/site-slots.ts""]
    end

    NC1 --> CE1
    NC2 --> CE2
    NC3 --> CE3
    NC4 --> CE4

    Sources: ["src/registry.ts:7-13, src/registry.ts:159-161, src/runtime.ts:1-15, src/site-slots.ts"]
```

---

## Summary of Relationships

- **Adapters** are registered via `cli()` and stored in the central registry managed in `src/registry.ts` [src/registry.ts:125-157]().
- The **Strategy** assigned to an adapter determines execution routing, opting into `browserSession` execution when credentials or DOM interaction are required [src/registry.ts:184-201](), [src/runtime.ts:60-82]().
- **Browser Automation** coordinates through the daemon and `BrowserBridge` with concurrency managed by `acquireSiteSlot()` [src/runtime.ts:1-15](), [src/browser/daemon-client.ts:34]().
- **Pipelines and Templates** provide declarative transformation capabilities using `${{ }}` syntax processed via `src/pipeline/index.ts` [src/execution.ts:28]().

For deep dives into each sub-topic, see the child pages:
- [Adapters and the Registry](#2.1)
- [Authentication Strategies](#2.2)
- [Browser Sessions, Tabs and Slots](#2.3)
- [Template Engine and Expression Syntax](#2.4)

---

