<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 10 Browser Session System · fetched 2026-11-17 -->

# Browser Session System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v2/__tests__/browser-mcp-credits.test.ts](apps/api/src/controllers/v2/__tests__/browser-mcp-credits.test.ts)
- [apps/api/src/controllers/v2/__tests__/scrape-browser.test.ts](apps/api/src/controllers/v2/__tests__/scrape-browser.test.ts)
- [apps/api/src/controllers/v2/browser.ts](apps/api/src/controllers/v2/browser.ts)
- [apps/api/src/controllers/v2/scrape-browser.ts](apps/api/src/controllers/v2/scrape-browser.ts)
- [apps/api/src/lib/browser-billing.ts](apps/api/src/lib/browser-billing.ts)
- [apps/api/src/lib/browser-lifecycle.ts](apps/api/src/lib/browser-lifecycle.ts)
- [apps/api/src/routes/shared.ts](apps/api/src/routes/shared.ts)
- [apps/api/src/services/autumn/hosted-mcp-gate.ts](apps/api/src/services/autumn/hosted-mcp-gate.ts)

</details>



The Browser Session System provides remote browser instances controlled via API, enabling code execution in isolated browser environments with support for Node.js/Playwright, Python, and Bash execution modes [apps/api/src/controllers/v2/browser.ts:41-86](). It is designed for AI agents and developers requiring programmatic browser access, persistent profiles, live view streaming, and comprehensive session management [apps/api/src/controllers/v2/browser.ts:41-73]().

For related web scraping features, see [Web Scraping Engine](#6). For AI-powered extraction, see [Extract and Agent Endpoints](#4.5).

Sources: [apps/api/src/controllers/v2/browser.ts:41-86]()

---

## System Architecture

The Browser Session System acts as an intermediary between client applications and an external Browser Service (via Hangar). The Firecrawl API controller handles request validation, session tracking in PostgreSQL (`browser_sessions`), activity logging, and credit settlement [apps/api/src/controllers/v2/browser.ts:41-211](), [apps/api/src/lib/browser-sessions.ts:12-33]().

### Component Architecture Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Client["API Client / SDK"]
        API["Browser API Controller"]
        Service["External Hangar Browser Service"]
        DB["PostgreSQL Database"]
    end

    subgraph "CodeEntitySpace"
        ClientReq["POST /v2/browser"]
        Controller["browserCreateController()"]
        Hangar["executeHangarBrowser()"]
        Schema["browser_sessions"]
    end

    Client --> ClientReq
    API --> Controller
    Service --> Hangar
    DB --> Schema

    ClientReq --> Controller
    Controller --> Hangar
    Controller --> Schema
```

Sources: [apps/api/src/controllers/v2/browser.ts:41-211](), [apps/api/src/lib/browser-sessions.ts:12-33]()

---

## Session Lifecycle

Remote sessions follow a governed lifecycle spanning creation, activity-based TTL tracking, billing, and ultimate destruction [apps/api/src/controllers/v2/browser.ts:41-73](), [apps/api/src/lib/browser-sessions.ts:35-126](). Sessions support parameters like `ttl`, `activityTtl`, zero-data retention (`zeroDataRetention`), and persistent profiles (`profile`) [apps/api/src/controllers/v2/browser.ts:41-54]().

For detailed documentation on session creation, TTL management, activity tracking, billing, and destruction, see [Session Lifecycle](#10.1).

### Lifecycle and State Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Creation["Session Creation"]
        Activity["Active Execution"]
        Destruction["Session Destruction"]
    end

    subgraph "CodeEntitySpace"
        CreateFn["createBrowserSession()"]
        UpdateFn["updateBrowserSessionActivity()"]
        StopFn["stopBrowserSession()"]
    end

    Creation --> CreateFn
    Activity --> UpdateFn
    Destruction --> StopFn
```

Sources: [apps/api/src/controllers/v2/browser.ts:136-140](), [apps/api/src/lib/browser-sessions.ts:71-107]()

---

## Code Execution Modes

The system supports executing arbitrary snippets against active browser instances across multiple programming runtimes (`node`, `python`, `bash`) with configurable timeouts [apps/api/src/controllers/v2/browser.ts:75-86](). It also supports scraping interaction flows via `/v2/scrape/:jobId/interact` which integrates browser agents and replay scripts [apps/api/src/controllers/v2/scrape-browser.ts:61-123]().

For detailed explanations of Node.js/Playwright, Python, and Bash execution modes with complete examples, see [Code Execution Modes](#10.2).

Sources: [apps/api/src/controllers/v2/browser.ts:75-86](), [apps/api/src/controllers/v2/scrape-browser.ts:61-123]()

---

## Browser Service Integration

Firecrawl integrates with external browser infrastructure to manage headless instances, CDP WebSocket streams, live view paths, persistent profile storage, and webhook notifications [apps/api/src/controllers/v2/browser.ts:115-211](), [apps/api/src/lib/browser-sessions.ts:12-33](). Concurrency locks and profile name validations ensure safe multi-tenant access [apps/api/src/lib/browser-profiles.ts:4-14]().

For full details on the external Browser Service API, authentication headers, webhooks, profile locking, and scrape-browser interop, see [Browser Service Integration](#10.3).

Sources: [apps/api/src/controllers/v2/browser.ts:115-211](), [apps/api/src/lib/browser-sessions.ts:12-33]()

---

