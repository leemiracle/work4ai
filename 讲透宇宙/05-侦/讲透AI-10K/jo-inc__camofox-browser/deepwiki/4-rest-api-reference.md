<!-- source: DeepWiki mcp.deepwiki.com · repo jo-inc/camofox-browser · page 4 REST API Reference · fetched 2026-11-19 -->

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/openapi.json](docs/openapi.json)
- [lib/extract.js](lib/extract.js)
- [lib/tracing.js](lib/tracing.js)
- [openapi.json](openapi.json)
- [server.js](server.js)
- [tests/e2e/viewport.test.js](tests/e2e/viewport.test.js)
- [tests/unit/extract.test.js](tests/unit/extract.test.js)
- [tests/unit/tracing.test.js](tests/unit/tracing.test.js)
- [tests/unit/tracingApi.test.js](tests/unit/tracingApi.test.js)
- [tests/unit/viewport.test.js](tests/unit/viewport.test.js)

</details>



This document provides comprehensive technical documentation for all REST API endpoints exposed by the camofox-browser server. The REST API is the primary interface for direct HTTP client access to browser automation capabilities.

For integration through the OpenClaw plugin framework, see [OpenClaw Plugin Integration](#5). For conceptual information about sessions, tabs, and element references, see [Core Concepts](#3). For deployment and server configuration, see [Deployment](#7).

---

## API Overview

The camofox-browser REST API is an Express.js HTTP server that operates on port `9377` by default (configurable via `CAMOFOX_PORT`). It manages a hierarchical structure of browser sessions, tab groups, and individual tabs, providing a token-efficient interface for AI agents.

### Base Configuration

| Property | Value | Source |
|----------|-------|--------|
| Default Port | `9377` | [openapi.json:19]() |
| Content-Type | `application/json` | [server.js:104]() |
| Body Size Limit | `100kb` | [server.js:104]() |

### Authentication Model

Camofox-browser implements three levels of security keys via `accessKeyMiddleware`:
1.  **`CAMOFOX_ACCESS_KEY`**: A "superkey" that gates all routes except `/health`. [openapi.json:64-68](), [server.js:145-149]()
2.  **`CAMOFOX_API_KEY`**: Gates sensitive session endpoints like cookie imports and trace management. [openapi.json:59-63]()
3.  **`CAMOFOX_ADMIN_KEY`**: Specifically gates the `/stop` endpoint to prevent unauthorized server termination. [server.js:145-149]()

For details, see [API Overview](#4.1).

**Sources:** [server.js:103-104](), [server.js:145-150](), [openapi.json:58-69]()

---

## Endpoint Categories and Request Flow

The API organizes endpoints into functional categories. The following diagram maps HTTP routes to their handler functions in `server.js`.

### Diagram: API Route → Handler Mapping

```mermaid
graph TB
    subgraph "Tab Lifecycle Routes"
        PostTabs["POST /tabs"]
        GetTabs["GET /tabs"]
        DeleteTab["DELETE /tabs/:tabId"]
        DeleteGroup["DELETE /tabs/group/:groupId"]
        GetStats["GET /tabs/:tabId/stats"]
    end
    
    subgraph "Navigation Routes"
        PostNavigate["POST /tabs/:tabId/navigate"]
        PostBack["POST /tabs/:tabId/back"]
        PostForward["POST /tabs/:tabId/forward"]
        PostRefresh["POST /tabs/:tabId/refresh"]
    end
    
    subgraph "Interaction Routes"
        PostClick["POST /tabs/:tabId/click"]
        PostType["POST /tabs/:tabId/type"]
        PostPress["POST /tabs/:tabId/press"]
        PostScroll["POST /tabs/:tabId/scroll"]
        PostViewport["POST /tabs/:tabId/viewport"]
    end
    
    subgraph "Data Retrieval Routes"
        GetSnapshot["GET /tabs/:tabId/snapshot"]
        GetLinks["GET /tabs/:tabId/links"]
        GetScreenshot["GET /tabs/:tabId/screenshot"]
        PostExtract["POST /tabs/:tabId/extract"]
    end
    
    subgraph "Session Management Routes"
        DeleteSession["DELETE /sessions/:userId"]
        PostCookies["POST /sessions/:userId/cookies"]
        GetHealth["GET /health"]
        PostStop["POST /stop"]
    end
    
    subgraph "Handler Logic in server.js"
        CreateTabHandler["app.post('/tabs')"]
        ListTabsHandler["app.get('/tabs')"]
        CloseTabHandler["app.delete('/tabs/:tabId')"]
        NavigateHandler["app.post('/tabs/:tabId/navigate')"]
        ClickHandler["app.post('/tabs/:tabId/click')"]
        SnapshotHandler["app.get('/tabs/:tabId/snapshot')"]
        ExtractHandler["app.post('/tabs/:tabId/extract')"]
        HealthHandler["app.get('/health')"]
    end
    
    PostTabs --> CreateTabHandler
    GetTabs --> ListTabsHandler
    DeleteTab --> CloseTabHandler
    PostNavigate --> NavigateHandler
    PostClick --> ClickHandler
    GetSnapshot --> SnapshotHandler
    PostExtract --> ExtractHandler
    GetHealth --> HealthHandler
```

**Sources:** [server.js:351-1313](), [openapi.json:84-500]()

---

### Diagram: Request Processing Pipeline

This diagram shows the internal data flow from HTTP request to browser action, highlighting the concurrency locking mechanism.

```mermaid
graph LR
    HTTPRequest["HTTP Request<br/>userId + tabId"]
    Normalize["normalizeUserId()"]
    GetSession["getSession(userId)"]
    FindTab["findTab(session, tabId)"]
    WithTabLock["withTabLock(tabId, op)<br/>line 37"]
    PageOp["Playwright Page API<br/>page.click(), page.goto()"]
    BuildRefs["buildRefs(page)<br/>line 231"]
    JSONRes["JSON Response"]
    
    HTTPRequest --> Normalize
    Normalize --> GetSession
    GetSession --> FindTab
    FindTab --> WithTabLock
    WithTabLock --> PageOp
    PageOp --> BuildRefs
    BuildRefs --> JSONRes
```

The `withTabLock` function serializes all operations on the same tab to prevent race conditions. [server.js:37-60]()

**Sources:** [server.js:37-60](), [server.js:88-140](), [server.js:231-326]()

---

## Tab Lifecycle Endpoints

These endpoints manage the creation, listing, and closure of browser tabs and groups. For details, see [Tab Lifecycle Endpoints](#4.2).

*   **POST /tabs**: Creates a new tab. If it's the first tab for a `userId`, a new `BrowserContext` is spawned. [server.js:366-394]()
*   **GET /tabs**: Lists all active tabs for a user. [server.js:956-983]()
*   **DELETE /tabs/:id**: Closes a specific tab. [server.js:864-882]()
*   **DELETE /tabs/group/:groupId**: Closes a cluster of tabs identified by a `sessionKey`. [server.js:885-902]()

---

## Navigation Endpoints

These endpoints control the browser's URL and history. For details, see [Navigation Endpoints](#4.3).

*   **POST /tabs/:id/navigate**: Navigates to a URL or expands a search macro (e.g., `@google_search`). [server.js:397-432](), [lib/macros.js:1-50]()
*   **POST /tabs/:id/back / forward / refresh**: Standard browser history controls. [server.js:702-777]()

---

## Interaction Endpoints

These endpoints enable interaction with page elements using either stable element references (`refs`) or CSS selectors. For details, see [Interaction Endpoints](#4.4).

*   **POST /tabs/:id/click**: Performs a multi-stage click (Normal -> Force -> Mouse Sequence). [server.js:529-619]()
*   **POST /tabs/:id/type**: Fills input fields. [server.js:622-653]()
*   **POST /tabs/:id/press**: Dispatches keyboard events (e.g., `Enter`, `Escape`). [server.js:656-677]()
*   **POST /tabs/:id/viewport**: Resizes the browser window (100px to 4000px). [tests/unit/viewport.test.js:10-16]()

---

## Data Retrieval Endpoints

These endpoints extract content from the current page. For details, see [Data Retrieval Endpoints](#4.5).

*   **GET /tabs/:id/snapshot**: Returns a token-efficient ARIA accessibility tree annotated with `[e1]`, `[e2]` references. [server.js:435-508]()
*   **POST /tabs/:id/extract**: Performs structured data extraction using a JSON Schema and element `refs`. [lib/extract.js:50-74]()
*   **GET /tabs/:id/screenshot**: Returns a raw PNG buffer of the current view. [server.js:821-837]()
*   **GET /tabs/:id/links**: Returns a paginated list of absolute hyperlinks found on the page. [server.js:780-818]()

---

## Session Management Endpoints

These endpoints manage user state, persistence, and server-wide control. For details, see [Session Management Endpoints](#4.6).

*   **POST /sessions/:userId/cookies**: Imports cookies into a user's context for authenticated browsing. [openapi.json:85-210]()
*   **DELETE /sessions/:userId**: Hard reset of a user's context, closing all tabs and clearing memory. [server.js:905-919]()
*   **GET /health**: Detailed server health including tab counts and failure metrics. [server.js:351-363]()
*   **GET /sessions/:userId/traces**: Manages Playwright execution traces for debugging. [lib/tracing.js:41-68]()

---

## Error Handling

The API uses standard HTTP status codes:
*   **422 Unprocessable Entity**: Returned for `StaleRefsError` when a client attempts to use an element reference from a previous page state. [server.js:171-178](), [server.js:190-192]()
*   **409 Conflict**: Returned when attempting to enable tracing on an already active session. [tests/unit/tracingApi.test.js:65-69]()
*   **400 Bad Request**: Validation errors (e.g., invalid viewport dimensions). [tests/unit/viewport.test.js:10-16]()

**Sources:** [server.js:171-192](), [tests/unit/viewport.test.js:10-16](), [tests/unit/tracingApi.test.js:65-69]()

---

