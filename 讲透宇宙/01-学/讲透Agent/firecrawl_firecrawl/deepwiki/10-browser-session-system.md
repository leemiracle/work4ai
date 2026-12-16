<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 10 Browser Session System · fetched 2026-11-13 -->

# Browser Session System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/requests/v2/browser.requests.http](apps/api/requests/v2/browser.requests.http)
- [apps/api/src/__tests__/snips/v2/browser-profiles.test.ts](apps/api/src/__tests__/snips/v2/browser-profiles.test.ts)
- [apps/api/src/__tests__/snips/v2/browser-replay.test.ts](apps/api/src/__tests__/snips/v2/browser-replay.test.ts)
- [apps/api/src/controllers/v2/browser.ts](apps/api/src/controllers/v2/browser.ts)
- [apps/api/src/controllers/v2/scrape-browser.ts](apps/api/src/controllers/v2/scrape-browser.ts)
- [apps/api/src/db/schema/public.ts](apps/api/src/db/schema/public.ts)
- [apps/api/src/lib/browser-profiles.test.ts](apps/api/src/lib/browser-profiles.test.ts)
- [apps/api/src/lib/browser-profiles.ts](apps/api/src/lib/browser-profiles.ts)
- [apps/api/src/lib/browser-sessions.ts](apps/api/src/lib/browser-sessions.ts)

</details>



The Browser Session System provides remote browser instances controlled via API, enabling code execution in isolated browser environments with support for Node.js/Playwright, Python, and Bash execution modes [apps/api/src/controllers/v2/browser.ts:41-86](). It is designed for AI agents and developers requiring programmatic browser access, persistent profiles, live view streaming, and comprehensive session management [apps/api/src/controllers/v2/browser.ts:41-73]().

For related web scraping features, see [Web Scraping Engine](#6). For AI-powered extraction, see [Extract and Agent Endpoints](#4.5).

---

## System Architecture

The Browser Session System acts as an intermediary between client applications and an external Browser Service (via Hangar). The Firecrawl API controller handles request validation, session tracking in PostgreSQL (`browser_sessions`), activity logging, and credit settlement [apps/api/src/controllers/v2/browser.ts:41-211](), [apps/api/src/lib/browser-sessions.ts:12-33]().

### Component Architecture Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        Client["API Client / SDK"]
        API["Browser API Controller"]
        Service["External Hangar Browser Service"]
        DB["PostgreSQL Database"]
    end

    subgraph "Code Entity Space"
        ClientReq["POST /v2/browser<br/>POST /v2/browser/:id/execute"]
        Controller["browserCreateController()<br/>browserExecuteController()<br/>apps/api/src/controllers/v2/browser.ts"]
        Hangar["executeHangarBrowser()<br/>createBrowserSession()<br/>apps/api/src/lib/hangar.ts"]
        Schema["browser_sessions<br/>browser_session_activities<br/>apps/api/src/db/schema/public.ts"]
    end

    Client --> ClientReq
    API --> Controller
    Service --> Hangar
    DB --> Schema

    ClientReq --> Controller
    Controller --> Hangar
    Controller --> Schema

    style Client fill:#none
    style API fill:#none
    style Service fill:#none
    style DB fill:#none
    style ClientReq fill:#none
    style Controller fill:#none
    style Hangar fill:#none
    style Schema fill:#none
```

**Sources**: [apps/api/src/controllers/v2/browser.ts:41-211](), [apps/api/src/lib/browser-sessions.ts:12-33](), [apps/api/src/db/schema/public.ts:102-140]()

---

## Session Lifecycle

Remote sessions follow a governed lifecycle spanning creation, activity-based TTL tracking, billing, and ultimate destruction [apps/api/src/controllers/v2/browser.ts:41-73](), [apps/api/src/lib/browser-sessions.ts:35-126](). Sessions support parameters like `ttl`, `activityTtl`, zero-data retention (`zeroDataRetention`), and persistent profiles (`profile`) [apps/api/src/controllers/v2/browser.ts:41-54]().

For detailed documentation on session creation, TTL management, activity tracking, billing, and destruction, see [Session Lifecycle](#10.1).

### Lifecycle and State Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        Creation["Session Creation"]
        Activity["Active Execution"]
        Destruction["Session Destruction"]
    end

    subgraph "Code Entity Space"
        CreateFn["createBrowserSession()<br/>apps/api/src/lib/browser-lifecycle.ts"]
        UpdateFn["updateBrowserSessionActivity()<br/>apps/api/src/lib/browser-sessions.ts"]
        StopFn["stopBrowserSession()<br/>settleBrowserSessionOnce()<br/>apps/api/src/lib/browser-sessions.ts"]
    end

    Creation --> CreateFn
    Activity --> UpdateFn
    Destruction --> StopFn

    style Creation fill:#none
    style Activity fill:#none
    style Destruction fill:#none
    style CreateFn fill:#none
    style UpdateFn fill:#none
    style StopFn fill:#none
```

**Sources**: [apps/api/src/controllers/v2/browser.ts:136-140](), [apps/api/src/controllers/v2/browser.ts:189](), [apps/api/src/lib/browser-sessions.ts:71-107]()

---

## Code Execution Modes

The system supports executing arbitrary snippets against active browser instances across multiple programming runtimes (`node`, `python`, `bash`) with configurable timeouts [apps/api/src/controllers/v2/browser.ts:75-86](). It also supports scraping interaction flows via `/v2/scrape/:jobId/interact` which integrates browser agents and replay scripts [apps/api/src/controllers/v2/scrape-browser.ts:61-123]().

For detailed explanations of Node.js/Playwright, Python, and Bash execution modes with complete examples, see [Code Execution Modes](#10.2).

**Sources**: [apps/api/src/controllers/v2/browser.ts:75-86](), [apps/api/src/controllers/v2/scrape-browser.ts:61-123]()

---

## Browser Service Integration

Firecrawl integrates with external browser infrastructure to manage headless instances, CDP WebSocket streams, live view paths, persistent profile storage, and webhook notifications [apps/api/src/controllers/v2/browser.ts:115-211](), [apps/api/src/lib/browser-sessions.ts:12-33](). Concurrency locks and profile name validations ensure safe multi-tenant access [apps/api/src/lib/browser-profiles.ts:4-14]().

For full details on the external Browser Service API, authentication headers, webhooks, profile locking, and scrape-browser interop, see [Browser Service Integration](#10.3).

**Sources**: [apps/api/src/controllers/v2/browser.ts:115-211](), [apps/api/src/lib/browser-profiles.ts:4-14](), [apps/api/src/lib/browser-sessions.ts:12-33]()

---

