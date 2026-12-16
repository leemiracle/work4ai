<!-- source: DeepWiki mcp.deepwiki.com · repo jo-inc/camofox-browser · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-close-old-reports.yml](.github/workflows/auto-close-old-reports.yml)
- [lib/config.js](lib/config.js)
- [lib/reporter.js](lib/reporter.js)
- [openclaw.plugin.json](openclaw.plugin.json)
- [plugin.ts](plugin.ts)
- [server.js](server.js)
- [tests/unit/macros.test.js](tests/unit/macros.test.js)
- [tests/unit/reporter.test.js](tests/unit/reporter.test.js)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the `camofox-browser` system. It serves as a technical reference for onboarding engineers to bridge the gap between high-level features and implementation details.

## Core System Terms

### Camoufox
The core browser engine used by this project. It is a specialized fork of Firefox modified at the C++ level to provide advanced anti-detection capabilities. Unlike JavaScript-based "stealth" plugins, Camoufox spoofs browser fingerprints (WebGL, AudioContext, Navigator, etc.) natively to evade sophisticated bot detection systems like Cloudflare or Akamai [server.js:1-3]().
*   **Source:** [server.js:1-3](), [openclaw.plugin.json:180-184]()

### Element Ref (Ref)
A stable, short-hand identifier (e.g., `e1`, `e2`) assigned to interactive elements in an **ARIA Snapshot**. Refs allow AI agents to interact with elements without passing large CSS selectors or XPaths back to the server. They are generated during the snapshot process and are valid until the next navigation or snapshot [server.js:171-178]().
*   **Source:** [server.js:171-178](), [plugin.ts:218-220]()

### ARIA Snapshot
A tree-like representation of the page's accessibility tree, filtered for interactive elements. It includes `role`, `name`, and the associated `ref`. This format is highly token-efficient for LLMs compared to raw HTML [server.js:14-15]().
*   **Source:** [server.js:14-15](), [plugin.ts:245-248]()

### BrowserContext
A Playwright concept used for user isolation. Each `userId` in Camofox is mapped to a unique `BrowserContext`, which maintains its own cookies, local storage, and cache, preventing cross-user data leakage [lib/config.js:59-60]().
*   **Source:** [lib/config.js:59-60](), [server.js:47-50]()

## Concurrency & Lifecycle

### TabLock
A mutex mechanism that ensures only one operation (click, type, navigate) happens on a specific tab at a time. It prevents race conditions where an LLM might attempt to click a button while the page is still navigating.
*   **Key Function:** `withTabLock` (Implementation logic in `server.js`)
*   **Source:** [server.js:81-82]()

### SessionKey / listItemId
In the OpenClaw plugin context, a `sessionKey` (often referred to as `listItemId` in UI components) identifies a specific conversation or task. It is used to group tabs so that an agent can manage multiple pages within a single session [plugin.ts:229-231]().
*   **Source:** [plugin.ts:229-231]()

### Reapers (Tab, Session, Orphan)
Background processes responsible for resource cleanup:
*   **TabReaper:** Closes tabs that have been inactive for `TAB_INACTIVITY_MS` [lib/config.js:67]().
*   **SessionReaper:** Expires entire user sessions after `SESSION_TIMEOUT_MS` [lib/config.js:66]().
*   **OrphanPageReaper:** Cleans up Playwright pages that no longer have a corresponding internal tab object [server.js:34-35]().
*   **Source:** [lib/config.js:66-67](), [server.js:84-85]()

## Navigation & Interaction

### Search Macro
Syntactic sugar for common search engines. Instead of a full URL, users can navigate to `@google_search <query>`, which the server expands into a fully qualified search URL [lib/macros.js:1-10]().
*   **Key Function:** `expandMacro` [server.js:8-9]()
*   **Source:** [tests/unit/macros.test.js:1-22]()

### buildRefs
The internal algorithm that parses the DOM/Accessibility tree to generate the `e1`, `e2` mapping. It filters out non-interactive roles and applies `SKIP_PATTERNS` to avoid problematic elements like date pickers [server.js:155-164]().
*   **Source:** [server.js:155-164](), [lib/config.js:72]()

### refToLocator
The logic that resolves a string like `e5` back into a Playwright `Locator`. If the ref is unknown or the page has changed significantly, it throws a `StaleRefsError` [server.js:171-178]().
*   **Source:** [server.js:171-178]()

### withUserLimit
A middleware or logic gate that enforces `MAX_CONCURRENT_PER_USER`, preventing a single user from spawning excessive browser processes and exhausting server memory [lib/config.js:65]().
*   **Source:** [lib/config.js:65]()

## Infrastructure & Environment

### VirtualDisplay / Xvfb
On Linux systems, Camoufox requires a display server. The `VirtualDisplay` class (wrapping Xvfb) creates a "fake" monitor in memory so the browser can render pages and take screenshots without a physical GPU or monitor attached [server.js:2]().
*   **Source:** [server.js:2]()

### Backconnect Proxy
A proxy configuration where the server connects to a single "entry" gateway (the backconnect host), which then rotates the exit IP automatically. Configured via `PROXY_BACKCONNECT_HOST` [lib/config.js:84-85]().
*   **Source:** [lib/config.js:84-85]()

### Storage State
A JSON representation of a browser's cookies and localStorage. This can be exported via `GET /sessions/:userId/storage_state` and re-imported to persist logins across server restarts [lib/config.js:59-60]().
*   **Source:** [lib/config.js:59-60]()

### Netscape Cookie Format
A legacy tab-separated text format for cookies. Camofox supports importing these via the `camofox_import_cookies` tool, often used for migrating sessions from manual browser exports [plugin.ts:15-16]().
*   **Source:** [plugin.ts:15-16](), [plugin.ts:177]()

## Monitoring & Reliability

### Paranoid Anonymization
A multi-stage regex pipeline in the `reporter` that strips PII (emails, tokens, absolute file paths, IP addresses) from error logs before they are sent to the crash reporting service [lib/reporter.js:30-104]().
*   **Source:** [lib/reporter.js:30-104](), [tests/unit/reporter.test.js:11-50]()

### stackSignature
A stable hash generated from an Error's name and its primary stack frame. Used to group identical crashes together in GitHub Issues even if the specific memory addresses differ [lib/reporter.js:110-134]().
*   **Source:** [lib/reporter.js:110-134]()

### TabHealthTracker
A utility that monitors tab performance and resource usage. It detects if a tab is "stuck" (e.g., event loop stall) or if a proxy is consistently failing [server.js:36]().
*   **Source:** [server.js:36](), [lib/reporter.js:7]()

## System Diagrams

### Entity Relationship: Request to Code
The following diagram maps high-level API concepts to their corresponding classes and files in the codebase.

Title: API Request to Code Entity Mapping
```mermaid
graph TD
    subgraph "External API Space"
        REQ["HTTP Request"]
        AUTH_KEY["CAMOFOX_ACCESS_KEY"]
    end

    subgraph "Logic & Middleware Space"
        AM["accessKeyMiddleware (lib/auth.js)"]
        RL["withUserLimit (lib/config.js)"]
        TL["withTabLock (server.js)"]
    end

    subgraph "Core Entity Space"
        SESS["Session (sessions Map)"]
        TAB["Tab Object"]
        PAGE["Playwright Page"]
    end

    REQ --> AM
    AM --> RL
    RL --> SESS
    SESS --> TL
    TL --> TAB
    TAB --> PAGE
```
**Sources:** [server.js:13-14](), [server.js:107-136](), [lib/config.js:65-68]()

### Data Flow: Crash Reporting & Anonymization
This diagram illustrates how a runtime error is processed, anonymized, and reported.

Title: Error Reporting Pipeline
```mermaid
graph LR
    subgraph "Error Generation"
        ERR["Runtime Error / Stall"]
        THT["TabHealthTracker (lib/reporter.js)"]
    end

    subgraph "Anonymization Pipeline"
        ANON["anonymize() (lib/reporter.js)"]
        SIG["stackSignature() (lib/reporter.js)"]
    end

    subgraph "External Storage"
        CR["Crash Reporter (workers/crash-reporter)"]
        GH["GitHub Issues (auto-report label)"]
    end

    ERR --> THT
    THT --> ANON
    THT --> SIG
    ANON --> CR
    SIG --> CR
    CR --> GH
```
**Sources:** [lib/reporter.js:1-7](), [lib/reporter.js:30-39](), [.github/workflows/auto-close-old-reports.yml:1-12]()

## Configuration Keys

| Key | Description | Source |
| :--- | :--- | :--- |
| `CAMOFOX_ACCESS_KEY` | Global bearer token for API authentication. | [lib/config.js:58]() |
| `CAMOFOX_API_KEY` | Specifically gates the cookie import endpoint. | [lib/config.js:57]() |
| `CAMOFOX_ADMIN_KEY` | Gates server control routes (e.g., `/stop`). | [lib/config.js:56]() |
| `camofox.config.json` | Local file for persistent server configuration. | [server.js:9]() |

**Sources:** [lib/config.js:56-58](), [server.js:9](), [openclaw.plugin.json:7-16]()