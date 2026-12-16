<!-- source: DeepWiki mcp.deepwiki.com · repo jo-inc/camofox-browser · page 11 API Reference (Quick Reference) · fetched 2026-11-19 -->

# API Reference (Quick Reference)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/openapi.json](docs/openapi.json)
- [lib/extract.js](lib/extract.js)
- [lib/openapi.js](lib/openapi.js)
- [lib/tracing.js](lib/tracing.js)
- [openapi.json](openapi.json)
- [tests/e2e/snapshotScreenshot.test.js](tests/e2e/snapshotScreenshot.test.js)
- [tests/e2e/viewport.test.js](tests/e2e/viewport.test.js)
- [tests/unit/extract.test.js](tests/unit/extract.test.js)
- [tests/unit/openapi.test.js](tests/unit/openapi.test.js)
- [tests/unit/tracing.test.js](tests/unit/tracing.test.js)
- [tests/unit/tracingApi.test.js](tests/unit/tracingApi.test.js)
- [tests/unit/viewport.test.js](tests/unit/viewport.test.js)

</details>



This page provides a condensed reference of all REST API endpoints exposed by camofox-browser. For detailed explanations, request/response examples, and usage patterns, see the comprehensive [REST API Reference](#4). For OpenClaw plugin tool definitions, see [Tool Reference](#5.2).

## Base Configuration

| Property | Default | Environment Variable |
|----------|---------|---------------------|
| Base URL | `http://localhost:9377` | - |
| Port | `9377` | `CAMOFOX_PORT` |
| Request Body Format | JSON (`application/json`) | - |
| Max Body Size | 5MB | - |

---

## Core Endpoints

### Tab Lifecycle

| Method | Endpoint | Parameters | Response | Notes |
|--------|----------|------------|----------|-------|
| `POST` | `/tabs` | Body: `userId`, `sessionKey`, `url?`, `trace?` | `{ tabId, url }` | Creates new tab. `trace: true` enables Playwright tracing. [openapi.json:1152-1172]() |
| `GET` | `/tabs` | Query: `userId` | `{ running, tabs[] }` | Lists all tabs for user. [openapi.json:1101-1143]() |
| `GET` | `/tabs/:tabId/stats` | Query: `userId` | `{ tabId, sessionKey, url, toolCalls, ... }` | Returns tab usage statistics. [openapi.json:1175-1224]() |
| `DELETE` | `/tabs/:tabId` | Body: `userId` | `{ ok: true }` | Closes single tab. [openapi.json:1227-1256]() |
| `DELETE` | `/tabs/group/:groupId` | Body: `userId` | `{ ok: true }` | Closes all tabs in a group. [openapi.json:1259-1288]() |
| `DELETE` | `/sessions/:userId` | - | `{ ok: true }` | Closes all tabs and browser context for user. [openapi.json:1337-1365]() |

**Sources:** [openapi.json:1101-1365](), [tests/unit/tracingApi.test.js:56-97]()

---

### Navigation & History

| Method | Endpoint | Parameters | Response | Notes |
|--------|----------|------------|----------|-------|
| `POST` | `/tabs/:tabId/navigate` | Body: `userId`, `url?`, `macro?`, `query?` | `{ ok, url }` | Navigate to URL or search macro. [openapi.json:1372-1430]() |
| `POST` | `/tabs/:tabId/back` | Body: `userId` | `{ ok, url }` | Navigate back in history. [openapi.json:1730-1763]() |
| `POST` | `/tabs/:tabId/forward` | Body: `userId` | `{ ok, url }` | Navigate forward in history. [openapi.json:1766-1799]() |
| `POST` | `/tabs/:tabId/refresh` | Body: `userId` | `{ ok, url }` | Reload current page. [openapi.json:1802-1835]() |
| `POST` | `/tabs/:tabId/wait` | Body: `userId`, `timeout?` | `{ ok, ready }` | Wait for page ready state. [openapi.json:1516-1547]() |

**Sources:** [openapi.json:1372-1835]()

---

### Interaction

| Method | Endpoint | Parameters | Response | Notes |
|--------|----------|------------|----------|-------|
| `POST` | `/tabs/:tabId/click` | Body: `userId`, `ref?`, `selector?` | `{ ok, url }` | Click by ref (e.g. `e1`) or selector. [openapi.json:1554-1605]() |
| `POST` | `/tabs/:tabId/type` | Body: `userId`, `ref?`, `text` | `{ ok }` | Type text into input element. [openapi.json:1608-1662]() |
| `POST` | `/tabs/:tabId/press` | Body: `userId`, `key` | `{ ok }` | Press keyboard key (e.g. `Enter`). [openapi.json:1665-1698]() |
| `POST` | `/tabs/:tabId/scroll` | Body: `userId`, `direction?` | `{ ok }` | Scroll `up` or `down`. [openapi.json:1701-1727]() |
| `POST` | `/tabs/:tabId/viewport` | Body: `userId`, `width`, `height` | `{ ok, width, height }` | Resize viewport (100-4000px). [openapi.json:1473-1513]() |

**Sources:** [openapi.json:1473-1727](), [tests/unit/viewport.test.js:10-16]()

---

### Data Extraction & Content

| Method | Endpoint | Parameters | Response | Notes |
|--------|----------|------------|----------|-------|
| `GET` | `/tabs/:tabId/snapshot` | Query: `userId`, `includeScreenshot?` | `{ url, snapshot, ... }` | ARIA snapshot with refs. [openapi.json:1842-1896]() |
| `POST` | `/tabs/:tabId/extract` | Body: `userId`, `schema` | `{ ok, data }` | Structured extraction via JSON Schema. [openapi.json:1946-2016]() |
| `GET` | `/tabs/:tabId/links` | Query: `userId`, `limit?` | `{ links[] }` | Extract all `<a href>` links. [openapi.json:2019-2067]() |
| `GET` | `/tabs/:tabId/screenshot` | Query: `userId`, `fullPage?` | Binary PNG | Returns PNG image. [openapi.json:2070-2096]() |

**Sources:** [openapi.json:1842-2096](), [lib/extract.js:50-74]()

---

### Session & Trace Management

| Method | Endpoint | Parameters | Response | Notes |
|--------|----------|------------|----------|-------|
| `POST` | `/sessions/:userId/cookies` | Body: `cookies[]` | `{ ok, count }` | Import cookies (BearerAuth req). [openapi.json:85-210]() |
| `GET` | `/sessions/:userId/traces` | - | `{ traces[] }` | List trace ZIP files. [openapi.json:284-332]() |
| `GET` | `/sessions/:userId/traces/:file` | - | Binary ZIP | Download specific trace. [openapi.json:335-373]() |
| `DELETE` | `/sessions/:userId/traces/:file` | - | `{ ok: true }` | Delete specific trace. [openapi.json:376-414]() |

**Sources:** [openapi.json:85-414](), [lib/tracing.js:41-68]()

---

## Request/Response Flow

```mermaid
graph TB
    subgraph "Client Request"
        HTTPReq["HTTP Request<br/>(e.g. POST /tabs/:id/extract)"]
    end
    
    subgraph "Express Router - server.js"
        Auth["requireAuth()<br/>API Key Validation"]
        BodyParse["express.json()<br/>5MB Limit"]
        Route["Route Handler<br/>(server.js)"]
    end
    
    subgraph "Business Logic"
        SessLookup["getSession(userId)<br/>(lib/sessions.js)"]
        TabLock["withTabLock(tabId)<br/>(server.js:33)"]
        Extract["extractDeterministic()<br/>(lib/extract.js:50)"]
        Tracing["listUserTraces()<br/>(lib/tracing.js:41)"]
    end
    
    subgraph "Browser Engine"
        Camoufox["Camoufox (Firefox)<br/>C++ Anti-Detection"]
        Playwright["Playwright Page<br/>(context.newPage)"]
    end
    
    HTTPReq --> Auth
    Auth --> BodyParse
    BodyParse --> Route
    Route --> SessLookup
    Route --> TabLock
    TabLock --> Extract
    TabLock --> Playwright
    Route --> Tracing
    Playwright --> Camoufox
```

**Diagram: HTTP Request Flow to Logic Entities**

This diagram maps incoming HTTP requests through the authentication and routing layers to the specific business logic functions and browser engine.

**Sources:** [server.js:1-100](), [lib/extract.js:50-74](), [lib/tracing.js:10-40](), [openapi.json:57-83]()

---

## Parameter Reference

### Common Request Parameters

| Parameter | Type | Used In | Description |
|-----------|------|---------|-------------|
| `userId` | string | All | Session owner identifier. [openapi.json:105]() |
| `tabId` | string | Path | UUID for specific browser tab. [openapi.json:1181]() |
| `ref` | string | Interaction | Element ref (e.g. `e1`) from snapshot. [openapi.json:1571]() |
| `schema` | object | `/extract` | JSON Schema with `x-ref` mapping. [openapi.json:1967]() |
| `trace` | boolean | `/tabs` POST | Enable Playwright trace recording. [tests/unit/tracingApi.test.js:11]() |

**Sources:** [openapi.json:100-2000](), [lib/extract.js:3-22]()

---

## Structured Extraction System

The `/extract` endpoint uses a deterministic mapper to pull values from the last ARIA snapshot based on `x-ref` annotations in a JSON Schema.

```mermaid
graph TD
    subgraph "Input Space"
        Schema["JSON Schema<br/>{ 'title': { 'type': 'string', 'x-ref': 'e1' } }"]
        Refs["tabState.refs<br/>Map(e1 -> 'Example')"]
    end
    
    subgraph "Logic: lib/extract.js"
        Validate["validateSchema()<br/>Check type/properties"]
        Coerce["coerceValue()<br/>string -> number/bool"]
        Det["extractDeterministic()<br/>Loop props + lookup refs"]
    end
    
    subgraph "Output Space"
        JSON["Structured JSON<br/>{ 'title': 'Example' }"]
    end
    
    Schema --> Validate
    Validate --> Det
    Refs --> Det
    Det --> Coerce
    Coerce --> JSON
```

**Diagram: Structured Extraction Data Flow**

Mapping of the `extractDeterministic` function which bridges the gap between raw element references and structured JSON output for AI agents.

**Sources:** [lib/extract.js:1-74](), [tests/unit/extract.test.js:114-150]()

---

## Macro Expansion Reference

Search macros are expanded by `expandMacro()` in `lib/macros.js`.

| Macro | Base URL |
|-------|-----------|
| `@google_search` | `https://www.google.com/search?q=` |
| `@youtube_search` | `https://www.youtube.com/results?search_query=` |
| `@amazon_search` | `https://www.amazon.com/s?k=` |
| `@reddit_search` | `https://www.reddit.com/search/?q=` |
| `@wikipedia_search` | `https://en.wikipedia.org/wiki/Special:Search?search=` |

**Sources:** [openapi.json:1385-1395](), [tests/unit/openapi.test.js:140-152]()

---

## Health & System Status

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Basic connectivity and tab counts. [openapi.json:211-255]() |
| `GET` | `/metrics` | Detailed internal counters and timing. [openapi.json:258-281]() |
| `POST` | `/start` | Launch browser engine (idempotent). [openapi.json:1295-1313]() |
| `POST` | `/stop` | Shutdown browser engine. [openapi.json:1316-1334]() |

**Sources:** [openapi.json:211-1334](), [lib/openapi.js:40-50]()

---

