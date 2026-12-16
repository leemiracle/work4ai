# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [package.json](package.json)
- [plugins/vnc/AGENTS.md](plugins/vnc/AGENTS.md)
- [plugins/youtube/AGENTS.md](plugins/youtube/AGENTS.md)
- [scripts/postinstall.js](scripts/postinstall.js)

</details>



This page provides a high-level introduction to the camofox-browser system: its purpose, architecture, and core abstractions. It serves as a starting point for understanding how the system enables AI agents to browse the web with anti-detection capabilities.

For detailed API documentation, see [REST API Reference](#4). For integration with OpenClaw agents, see [OpenClaw Plugin Integration](#5). For deployment instructions, see [Deployment](#7).

## Purpose and Scope

Camofox-browser is a browser automation server designed specifically for AI agents. It wraps the Camoufox browser engine (a Firefox fork with C++ anti-detection modifications) behind a REST API that exposes web browsing capabilities through token-efficient accessibility snapshots and stable element references.

The system solves two key problems:
1. **Anti-detection**: Standard headless browsers (Playwright, Puppeteer) are easily fingerprinted and blocked by modern websites. Camoufox patches Firefox at the C++ level to spoof browser fingerprints before JavaScript can detect them.
2. **AI-friendly interface**: Raw HTML is too verbose for language models. The system provides ARIA-based snapshots (~90% smaller) and stable element references (`e1`, `e2`, etc.) for reliable interaction.

**Scope of this document**: This overview covers the system's high-level architecture, component relationships, and core abstractions. It does not cover API details, deployment procedures, or advanced features—those are documented in subsequent pages.

Sources: [README.md:1-42](), [package.json:1-6]()

## System Architecture

Camofox-browser operates as a layered system with a REST API server at its core, wrapping the Camoufox browser engine and managing a hierarchical structure of browser sessions and tabs.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "Entry Points"
        ServerJS["server.js<br/>(Express REST API)<br/>Port 9377"]
        PluginTS["plugin.ts<br/>(OpenClaw Plugin)"]
    end
    
    subgraph "Browser Automation Layer"
        PlaywrightExtra["playwright-extra<br/>+stealth plugin"]
        CamofoxJS["camoufox-js<br/>v0.8.5"]
        CamoufoxBinary["Camoufox Binary<br/>(Fetched via postinstall.js)"]
    end
    
    subgraph "Session Hierarchy"
        BrowserInstance["Single Browser<br/>Process"]
        BrowserContexts["BrowserContext<br/>(per userId)"]
        TabGroups["Tab Groups<br/>(per sessionKey/listItemId)"]
        Pages["Page Objects<br/>(individual tabs)"]
    end
    
    subgraph "Support Modules"
        LibMacros["lib/macros.js<br/>Search macros"]
        RefSystem["Element Refs<br/>buildRefs() in lib/snapshot.js"]
        TabLocking["withTabLock()<br/>concurrency control"]
    end
    
    ServerJS --> PlaywrightExtra
    PluginTS --> ServerJS
    PlaywrightExtra --> CamofoxJS
    CamofoxJS --> CamofoxBinary
    CamofoxBinary --> BrowserInstance
    BrowserInstance --> BrowserContexts
    BrowserContexts --> TabGroups
    TabGroups --> Pages
    
    ServerJS --> LibMacros
    ServerJS --> RefSystem
    ServerJS --> TabLocking
```

**Component Responsibilities:**

| Component | File/Module | Responsibility |
|-----------|-------------|----------------|
| REST API Server | `server.js` | Express HTTP server exposing endpoints for tab lifecycle, navigation, and interaction. |
| OpenClaw Plugin | `plugin.ts` | Wraps REST API in OpenClaw tool format; manages server process lifecycle. [package.json:53-108]() |
| Browser Engine | `camoufox-js` | Provides anti-detection Firefox fork with C++ fingerprint spoofing. [package.json:124]() |
| Search Macros | `lib/macros.js` | Predefined URL templates for platforms like Google, YouTube, and Amazon. [AGENTS.md:155]() |
| Element Refs | `lib/snapshot.js` | Stable identifiers (`e1`, `e2`) for page elements generated from ARIA snapshots. [AGENTS.md:154]() |
| Tab Locking | `lib/inflight.js` | Mutex-based serialization of operations on individual tabs. [AGENTS.md:166]() |

Sources: [README.md:32-61](), [AGENTS.md:144-170](), [package.json:53-108]()

### Request Processing Flow

```mermaid
sequenceDiagram
    participant Client as "HTTP Client<br/>(AI Agent)"
    participant Express as "Express Server<br/>server.js"
    participant TabManager as "tabsMap<br/>(In-memory State)"
    participant Lock as "withTabLock()<br/>(lib/inflight.js)"
    participant Page as "Playwright Page"
    participant Camoufox as "Camoufox Browser"
    
    Client->>Express: POST /tabs/:id/click<br/>{userId, ref: "e1"}
    Express->>TabManager: Lookup tab by ID
    TabManager-->>Express: {page, refs, lock}
    Express->>Lock: Acquire tab lock
    Lock-->>Express: Lock acquired
    Express->>Express: Resolve ref "e1" via refToLocator
    Express->>Page: page.click()
    Page->>Camoufox: Execute click via CDP
    Camoufox-->>Page: Click completed
    Page->>Express: waitForPageReady()
    Express->>Express: buildRefs() from snapshot
    Express->>Lock: Release lock
    Lock-->>Express: Lock released
    Express->>Client: {success: true, url, refs}
```

Sources: [AGENTS.md:13-19](), [AGENTS.md:153-156](), [AGENTS.md:166]()

## Core Abstractions

### Browser Session Hierarchy

The system implements a four-tier isolation model for multi-tenant browser automation:

```mermaid
graph TB
    Browser["Camoufox Browser Process<br/>(Single Instance)"]
    
    Browser --> UserA["BrowserContext<br/>userId: 'agent1'"]
    Browser --> UserB["BrowserContext<br/>userId: 'agent2'"]
    
    UserA --> SessionA1["Tab Group<br/>sessionKey: 'task1'"]
    UserA --> SessionA2["Tab Group<br/>sessionKey: 'task2'"]
    
    SessionA1 --> TabA1["Tab<br/>tabId: 'abc123'"]
    SessionA1 --> TabA2["Tab<br/>tabId: 'def456'"]
    
    TabA1 --> RefsA1["refs: {e1, e2, e3}"]
```

**Hierarchy Levels:**

1. **Browser Process**: Single Camoufox instance per server.
2. **BrowserContext** (`userId`): Isolated cookies, storage, and cache per user; auto-expires after inactivity. [AGENTS.md:112-115]()
3. **Tab Group** (`sessionKey`): Logical grouping of tabs by conversation or task (legacy: `listItemId`). [AGENTS.md:113]()
4. **Tab** (`tabId`): Individual page with its own URL, element refs, and navigation history. [AGENTS.md:15-19]()

Sources: [AGENTS.md:110-116](), [README.md:46-47]()

### Element Reference System

Element references (`e1`, `e2`, `e3`, etc.) are stable identifiers for interactive page elements. They are generated from the accessibility tree (ARIA snapshot) after each page load.

**Ref Properties:**
- **Stable**: Refs remain valid until navigation occurs. [AGENTS.md:108]()
- **Compact**: Accessibility snapshots are ~90% smaller than raw HTML. [README.md:44]()
- **Deterministic**: Generated via `buildRefs` in `lib/snapshot.js`. [AGENTS.md:154]()

Sources: [AGENTS.md:102-109](), [README.md:43-44]()

### Search Macro System

Search macros provide a high-level abstraction for navigating to common platforms. Instead of constructing search URLs manually, agents use macros like `@google_search` with a query parameter.

| Macro | Target Platform |
|-------|----------------|
| `@google_search` | Google Search |
| `@youtube_search` | YouTube |
| `@amazon_search` | Amazon |
| `@reddit_search` | Reddit |

Sources: [AGENTS.md:87-101](), [lib/macros.js:1-20]()

## Dual-Mode Operation

Camofox-browser can operate in two distinct modes:

### Mode 1: Standalone REST API Server
The server runs independently via `npm start`, listening on port `9377` (default). It provides a full OpenAPI spec at `/openapi.json` and interactive docs at `/docs`.
Sources: [README.md:24-28](), [README.md:58]()

### Mode 2: OpenClaw Plugin
The system operates as an OpenClaw plugin, exposing tools like `camofox_create_tab` and `camofox_snapshot` to AI agents. It manages the server lifecycle automatically.
Sources: [package.json:53-108](), [README.md:73-79]()

## Technology Stack

- **Browser Engine**: `camoufox-js` (Firefox fork with C++ anti-detection). [package.json:124]()
- **Automation**: `playwright` v1.50.0. [package.json:126]()
- **HTTP Server**: `express` v4.18.2. [package.json:125]()
- **Binary Management**: `scripts/postinstall.js` fetches the Camoufox binary to prevent runtime crashes. [scripts/postinstall.js:1-15]()

---

# Page: What is Camofox-Browser

# What is Camofox-Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [openclaw.plugin.json](openclaw.plugin.json)

</details>



## Purpose and Scope

This page explains the core concept of camofox-browser: a REST API server that wraps Camoufox (a Firefox fork with C++ anti-detection) to enable AI agents to automate web browsing without triggering bot detection systems. It covers the problem being solved, the technical approach, and the basic architecture.

For information about the dual-mode operation (standalone vs. OpenClaw plugin), see [1.3](). For specific API endpoints, see [4](). For anti-detection technical details, see [6]().

## The Problem: Bot Detection

AI agents need to interact with real websites to complete tasks. Traditional browser automation tools face systematic blocking:

| Tool | Detection Method | Typical Outcome |
|------|-----------------|-----------------|
| Playwright/Puppeteer (default) | `navigator.webdriver` flag | Immediate block |
| Headless Chrome | Missing features, font metrics | Cloudflare captcha |
| Stealth plugins | JavaScript-level patches detectable | Eventually fingerprinted |

Bot detection systems (Google, Cloudflare, PerimeterX) analyze dozens of browser properties at both JavaScript and native levels. JavaScript-based evasion techniques can be detected because the detector runs at the same level as the evasion code.

**Sources:** [README.md:32-38]()

## The Core Concept

Camofox-browser is a **REST API server** that wraps the Camoufox browser engine to provide AI agents with undetectable web automation capabilities. The system consists of three layers:

```mermaid
graph TB
    subgraph "Application_Layer"
        RESTServer["REST_API_Server<br/>(server.js)<br/>Express_on_port_9377"]
    end
    
    subgraph "Automation_Layer"
        Playwright["playwright-extra<br/>Browser_control"]
        StealthPlugin["puppeteer-extra-plugin-stealth<br/>JS-level_evasion"]
    end
    
    subgraph "Browser_Engine_Layer"
        CamofoxJS["camoufox-js_package<br/>Binary_launcher"]
        CamofoxBinary["Camoufox_Binary<br/>Firefox_fork_with_C++_patches"]
    end
    
    RESTServer --> Playwright
    Playwright --> StealthPlugin
    Playwright --> CamofoxJS
    CamofoxJS --> CamofoxBinary
    
    RESTServer -.exposes.-> Endpoints["POST_/tabs<br/>GET_/tabs/:id/snapshot<br/>POST_/tabs/:id/click<br/>POST_/tabs/:id/type<br/>POST_/tabs/:id/navigate"]
```

**Diagram: Layered Architecture**

The key innovation is at the **browser engine layer**: Camoufox modifies Firefox's C++ implementation to spoof fingerprints before any JavaScript code (including bot detectors) can observe them.

**Sources:** [README.md:1-14](), [README.md:32-38](), [openclaw.plugin.json:179-194]()

## The Solution: C++ Anti-Detection

Camoufox patches Firefox's C++ codebase to spoof browser fingerprints at the **implementation level**:

| Fingerprint Category | Properties Modified | Detection Difficulty |
|---------------------|-------------------|---------------------|
| Hardware | `navigator.hardwareConcurrency` | Undetectable |
| Graphics | WebGL renderer strings, canvas signatures | Undetectable |
| Audio | AudioContext fingerprints | Undetectable |
| Screen | Screen geometry, pixel density | Undetectable |
| Network | WebRTC leak prevention | Undetectable |

Because these modifications occur in the browser's native code layer, **no JavaScript code can detect the spoofing**. Bot detection systems receive consistent, realistic values through standard JavaScript APIs.

This is fundamentally different from tools like `puppeteer-extra-plugin-stealth` (used as an additional layer in camofox-browser), which override JavaScript APIs but can be detected through various consistency checks.

**Sources:** [README.md:32-38](), [README.md:42]()

## REST API Interface

Camofox-browser exposes its automation capabilities through a RESTful HTTP API. The server implements an Express server that handles browser session management and translates HTTP requests into Playwright commands.

### Key API Categories

```mermaid
graph LR
    Client["AI_Agent_/_HTTP_Client"]
    
    subgraph "API_Categories_in_server.js"
        Lifecycle["Tab_Lifecycle<br/>POST_/tabs<br/>DELETE_/tabs/:id"]
        Navigation["Navigation<br/>POST_/tabs/:id/navigate<br/>POST_/tabs/:id/back"]
        Interaction["Interaction<br/>POST_/tabs/:id/click<br/>POST_/tabs/:id/type"]
        Data["Data_Retrieval<br/>GET_/tabs/:id/snapshot<br/>GET_/tabs/:id/screenshot"]
    end
    
    Client --> Lifecycle
    Client --> Navigation
    Client --> Interaction
    Client --> Data
```

**Diagram: API Categories Mapped to server.js Routes**

### Element Reference System

Instead of CSS selectors or XPath, camofox-browser generates stable **element references** (`e1`, `e2`, `e3`, etc.) from accessibility snapshots:

```
[heading] Example Domain
[paragraph] This domain is for use in illustrative examples.
[link e1] More information...
[button e2] Submit
```

Agents interact using these refs:

```bash
POST /tabs/:id/click
{"userId": "agent1", "ref": "e1"}
```

The ref system is rebuilt on each navigation by the `buildRefs` algorithm, which parses the accessibility tree and assigns sequential identifiers to interactive elements.

**Sources:** [README.md:43-44](), [README.md:79](), [openclaw.plugin.json:167-178]()

## Request/Response Flow

The following diagram illustrates a typical interaction sequence with specific code paths:

```mermaid
sequenceDiagram
    participant Agent as "AI_Agent"
    participant Express as "Express_Server<br/>(server.js)"
    participant Session as "userSessions_Map<br/>(userId_to_context)"
    participant TabState as "tabsData_Map<br/>(tabId_to_metadata)"
    participant Browser as "Camoufox_Browser<br/>(Playwright)"
    
    Agent->>Express: POST_/tabs<br/>{userId, sessionKey, url}
    Express->>Session: Get/create_BrowserContext_for_userId
    Session->>Browser: context.newPage()
    Browser-->>Express: page_object
    Express->>TabState: Store_{page, refs, visitedUrls}
    Express-->>Agent: {tabId, url, title}
    
    Agent->>Express: GET_/tabs/:id/snapshot?userId=X
    Express->>TabState: Retrieve_page, check_userId
    Express->>Browser: page.accessibility.snapshot()
    Browser-->>Express: ARIA_tree
    Express->>Express: buildRefs()_to_generate_e1, e2...
    Express->>TabState: Update_refs_map
    Express-->>Agent: {snapshot, url, title, refs}
    
    Agent->>Express: POST_/tabs/:id/click<br/>{userId, ref: "e1"}
    Express->>TabState: Lookup_ref_to_selector
    Express->>Browser: page.locator(selector).click()
    Browser-->>Express: Success
    Express-->>Agent: {success, url}
```

**Diagram: Typical Request Flow Through server.js**

Key data structures:
- `userSessions`: Map of `userId` to `{ context, tabs, lastActivity, timeoutId }`
- `tabsData`: Map of `tabId` to `{ page, refs, visitedUrls, toolCalls, userId, sessionKey }`

**Sources:** [README.md:46](), [openclaw.plugin.json:47-61]()

## Session Hierarchy

Camofox-browser implements a four-tier isolation model for multi-tenant operation:

```mermaid
graph TB
    Browser["Camoufox_Browser_Process<br/>(Single_instance)"]
    
    Browser --> Context1["BrowserContext<br/>userId:_'agent1'<br/>Isolated_cookies/storage"]
    Browser --> Context2["BrowserContext<br/>userId:_'agent2'<br/>Isolated_cookies/storage"]
    
    Context1 --> Group1["Tab_Group<br/>sessionKey:_'task1'"]
    Context1 --> Group2["Tab_Group<br/>sessionKey:_'task2'"]
    
    Group1 --> Tab1["Tab<br/>tabId:_'abc123'<br/>refs:_{e1, e2}"]
    Group1 --> Tab2["Tab<br/>tabId:_'def456'"]
    
    Group2 --> Tab3["Tab<br/>tabId:_'ghi789'"]
```

**Diagram: Session Hierarchy in userSessions and tabsData Maps**

- **Browser Process**: Single Camoufox instance.
- **BrowserContext**: Isolated per `userId`.
- **Tab Groups**: Identified by `sessionKey`.
- **Individual Tabs**: Each has a unique `tabId`.

Session timeout logic auto-closes contexts after inactivity (default 30 minutes).

**Sources:** [README.md:46](), [openclaw.plugin.json:47-61]()

## Deployment Model

Camofox-browser runs as a **standalone HTTP server** on port 9377 (configurable via `CAMOFOX_PORT` environment variable):

```bash
# Local development
npm install  # Triggers postinstall: npx camoufox-js fetch
npm start    # Starts the server
```

The `postinstall` script automatically downloads the Camoufox binary (~300MB) on first installation. The Docker image pre-bakes this binary to eliminate runtime downloads.

The server can be used in two modes:
1. **Standalone**: Direct HTTP API access (curl, axios, fetch).
2. **OpenClaw Plugin**: The `@skyfallsin/camofox-browser` plugin wraps the server and manages its lifecycle.

**Sources:** [README.md:83-88](), [openclaw.plugin.json:1-46]()

## Key Design Principles

Camofox-browser optimizes for AI agent consumption:

| Principle | Implementation | Benefit |
|-----------|---------------|---------|
| **Token Efficiency** | Accessibility snapshots vs. raw HTML | ~90% size reduction |
| **Stable Identifiers** | Element refs (`e1`, `e2`) regenerated per page | Reliable interaction without CSS fragility |
| **Multi-Tenancy** | `userId` → isolated BrowserContext | Concurrent agent support |
| **Search Abstraction** | Macros like `@google_search` | Avoid URL construction |
| **Anti-Detection** | C++ spoofing via Camoufox | Bypass sophisticated detection |

The accessibility snapshot approach provides semantic structure (headings, links, buttons) without the noise of layout elements, styling, or scripts that inflate HTML size but provide no value to language models.

**Sources:** [README.md:40-61]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [scripts/postinstall.js](scripts/postinstall.js)

</details>



This page details the core features that make `camofox-browser` suitable for AI agent browser automation. Each feature addresses specific challenges in web automation, anti-detection, and token efficiency. For overall architecture concepts, see [Overview](). For detailed API usage, see [REST API Reference]() and [OpenClaw Plugin Integration]().

---

## C++ Level Anti-Detection

Camofox-browser's primary differentiator is **native browser fingerprint spoofing** implemented at the C++ level in the Camoufox browser engine. Unlike JavaScript-based stealth plugins that inject wrapper scripts, Camoufox modifies Firefox's C++ implementation to spoof fingerprints before JavaScript code can access them.

### How It Works

The system launches Camoufox using the `camoufox-js` package [package.json:124](), [server.js:2](), [server.js:70-86](), which provides a modified Firefox browser with properties spoofed at the C++ level. These modifications occur in the browser's native code, making them undetectable by JavaScript-based bot detection systems.

The browser is launched with humanization and OS-specific fingerprinting enabled [server.js:75-80]():

```javascript
const options = await launchOptions({
  headless: true,
  os: hostOS,
  humanize: true,
  enable_cache: true,
});
```

The `hostOS` detection [server.js:63-68]() ensures fingerprints match the deployment environment (macOS, Windows, or Linux).

**Why This Matters**: JavaScript stealth plugins can be detected because they leave traces in the execution environment (function wrapper detection, timing analysis, stack trace inspection). C++ level spoofing bypasses these detection vectors entirely.

Sources: [README.md:32-38](), [server.js:2](), [server.js:70-86](), [server.js:63-68]()

---

## Element Reference System

The element reference system provides **stable, token-efficient identifiers** for page elements, enabling reliable interaction without verbose CSS selectors or XPath expressions.

### Ref Generation

Elements are assigned sequential identifiers (`e1`, `e2`, `e3`, ...) based on their appearance in the ARIA accessibility tree. The `buildRefs` function [server.js:231-326]() implements this:

```mermaid
graph TB
    Page["Page object (Playwright)"]
    AriaSnapshot["page.locator('body').ariaSnapshot() [server.js:246]"]
    Parse["Parse YAML lines [server.js:261-280]"]
    Filter["Filter interactive roles [server.js:283-309]"]
    Refs["refs: Map&lt;refId, {role, name, nth}&gt; [server.js:320]"]
    
    Page --> AriaSnapshot
    AriaSnapshot --> Parse
    Parse --> Filter
    Filter --> Refs
    
    Note["Refs stored in TabState [server.js:135]"]
    Refs -.-> Note
```

### Interactive Role Filtering

The system only creates refs for interactive elements [server.js:283-287](). Notably, `combobox` is excluded to avoid triggering complex date pickers that interfere with agent navigation [server.js:282-309]().

### Ref Resolution

The `refToLocator` function [server.js:336-348]() converts refs back to Playwright locators. The `nth` parameter ensures strict mode compliance when multiple elements share the same role and name [server.js:345]().

### Lifecycle

Refs are **regenerated on every navigation** [server.js:422](), [server.js:606](), [server.js:716](), [server.js:742](), [server.js:768]() because page structure changes. 

```mermaid
graph LR
    Navigate["POST /tabs/:id/navigate [server.js:397]"]
    BuildRefs1["tabState.refs = await buildRefs() [server.js:422]"]
    Click["POST /tabs/:id/click [server.js:530]"]
    BuildRefs2["tabState.refs = await buildRefs() [server.js:606]"]
    Snapshot["GET /tabs/:id/snapshot [server.js:435]"]
    BuildRefs3["tabState.refs = await buildRefs() [server.js:501]"]
    
    Navigate --> BuildRefs1
    Click --> BuildRefs2
    Snapshot --> BuildRefs3
```

Sources: [server.js:231-326](), [server.js:336-348](), [server.js:283-287](), [README.md:43]()

---

## Token-Efficient Snapshots

The snapshot system returns **ARIA accessibility tree representations** instead of raw HTML, reducing token consumption by ~90% while preserving semantic structure.

### Annotation Algorithm

The annotation process [server.js:449-495]() matches ARIA snapshot lines with generated refs by tracking occurrence counts for role+name combinations and inserting `[refId]` annotations into the YAML lines.

### Size Comparison

| Format | Example Size | Use Case |
|--------|--------------|----------|
| Full HTML | ~50-200KB | Human debugging |
| ARIA Snapshot | ~5-20KB | LLM token efficiency [README.md:44]() |
| Screenshot | ~100-500KB | Visual verification |

The `/tabs/:id/snapshot` endpoint [server.js:435-508]() returns the annotated YAML alongside the URL and ref count.

Sources: [server.js:435-508](), [server.js:246](), [server.js:449-495](), [README.md:44]()

---

## Multi-Tenant Session Isolation

The session isolation system provides **secure, isolated browsing contexts** for multiple users and conversation threads.

### Hierarchy and Data Structure

The `sessions` Map [server.js:16]() stores user sessions, where each session contains an isolated `BrowserContext` [server.js:106-108]().

```mermaid
graph TB
    Browser["browser (Camoufox instance) [server.js:13]"]
    
    subgraph "sessions: Map&lt;userId, Session&gt; [server.js:16]"
        User1["userId: 'agent1' [server.js:98]"]
        User2["userId: 'agent2'"]
    end
    
    subgraph "session.tabGroups: Map&lt;sessionKey, TabGroup&gt; [server.js:107]"
        Group1["sessionKey: 'conv1'"]
        Group2["sessionKey: 'task1'"]
    end
    
    subgraph "TabState [server.js:133-140]"
        Tab1["tabId: uuid<br/>page: Page<br/>refs: Map"]
    end
    
    Browser --> User1
    Browser --> User2
    User1 --> Group1
    User1 --> Group2
    Group1 --> Tab1
```

### Isolation and Timeouts

Each context has separate cookie stores, localStorage, and cache [server.js:98-104](). Sessions auto-expire after 30 minutes of inactivity [server.js:18](), [server.js:922-931]().

Sources: [server.js:13-16](), [server.js:93-112](), [server.js:133-140](), [server.js:18](), [server.js:922-931](), [README.md:46]()

---

## Search Macros

Search macros provide **one-line navigation shortcuts** to common platforms, eliminating the need to construct search URLs manually.

### Available Macros

The system includes 13 predefined macros [lib/macros.js:1-15](), including `@google_search`, `@youtube_search`, and `@amazon_search`. The `expandMacro` function [lib/macros.js:17-20]() converts these macros to full URLs during the navigation process [server.js:409-424]().

Sources: [lib/macros.js:1-31](), [server.js:7](), [server.js:397-432](), [README.md:51]()

---

## Tab-Level Operation Locking

To prevent race conditions when multiple operations target the same tab, the system implements **per-tab operation serialization**.

### Lock Mechanism

The `tabLocks` Map [server.js:35]() stores pending promises for each tab. The `withTabLock` function [server.js:37-60]() ensures that operations (like `click`, `navigate`, or `type`) are executed sequentially for a given `tabId`.

```mermaid
graph TB
    Op1["Operation 1<br/>withTabLock(tabId, fn1) [server.js:37]"]
    Check1["Check tabLocks.get(tabId) [server.js:39]"]
    Wait["await pending [server.js:42]"]
    Execute["Execute fn1() [server.js:49]"]
    Store["tabLocks.set(tabId, promise) [server.js:49]"]
    Cleanup["Delete from tabLocks [server.js:52]"]
    
    Op1 --> Check1
    Check1 -->|"None"| Execute
    Check1 -->|"Pending"| Wait
    Wait --> Execute
    Execute --> Store
    Store --> Cleanup
```

Sources: [server.js:33-60](), [server.js:419-424](), [server.js:545-611]()

---

## Page Ready Detection

The `waitForPageReady` function [server.js:142-184]() implements a loading detection algorithm that handles modern JavaScript frameworks.

### Detection Stages

1.  **DOM Content Loaded**: `page.waitForLoadState('domcontentloaded')` [server.js:143]().
2.  **Network Idle**: `page.waitForLoadState('networkidle')` with a 5s timeout [server.js:145]().
3.  **Framework Hydration**: Checks `document.readyState` and ensures no resource loads have occurred in the last 400ms [server.js:156-172]().
4.  **Double RAF**: Ensures paint completion via `requestAnimationFrame` [server.js:166]().
5.  **Consent Dismissal**: Calls `dismissConsentDialogs()` to clear common privacy banners [server.js:181](), [server.js:186-229]().

Sources: [server.js:142-184](), [server.js:186-229](), [server.js:156-172]()

---

## Deployment Flexibility

The system supports local, Docker, and cloud deployment modes.

-   **Local**: Uses `npm start` [package.json:111]() and `run.sh` [README.md:26]().
-   **Docker**: Pre-baked binaries are handled via `Makefile` and `Dockerfile` [README.md:96-116]().
-   **Postinstall**: The `scripts/postinstall.js` [scripts/postinstall.js:1-62]() ensures the Camoufox binary is fetched automatically [package.json:121]().
-   **Health Monitoring**: A `/health` endpoint [server.js:350-363]() provides engine and session status.

Sources: [README.md:56](), [scripts/postinstall.js:1-62](), [server.js:1297-1312](), [server.js:350-363]()

---

# Page: Dual-Mode Architecture

# Dual-Mode Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openclaw.plugin.json](openclaw.plugin.json)
- [plugin.ts](plugin.ts)
- [tests/unit/macros.test.js](tests/unit/macros.test.js)

</details>



## Purpose and Scope

This document explains how camofox-browser operates in two distinct modes using the same underlying implementation: **standalone server mode** (direct REST API access) and **OpenClaw plugin mode** (tool-based integration). It covers the entry points for each mode, how the plugin manages server lifecycle, and how both modes converge on the same browser automation core.

For details on the REST API endpoints, see [API Overview](#4.1). For plugin tool definitions and usage, see [Plugin Overview](#5.1). For deployment strategies specific to each mode, see [Deployment](#7).

---

## Architecture Overview

The camofox-browser system is designed with two parallel entry points that provide different interfaces to the same browser automation capabilities. This dual-mode design allows the system to serve both:

1. **Direct HTTP clients** - Custom AI agents, scripts, or applications that communicate via REST
2. **OpenClaw-based AI agents** - Agents using the OpenClaw framework's tool-calling interface

Both modes execute the same underlying browser operations, ensuring consistent behavior regardless of the entry point.

### Dual Entry Point System

```mermaid
graph TB
    subgraph "Entry Point 1: Standalone"
        ServerJS["server.js<br/>(Express application)"]
        ExpressRoutes["Express routes<br/>POST /tabs<br/>GET /snapshot<br/>POST /click<br/>etc."]
    end
    
    subgraph "Entry Point 2: Plugin"
        PluginTS["plugin.ts<br/>(OpenClaw plugin)"]
        RegisterTools["api.registerTool()<br/>9 tool definitions"]
        ServerMgmt["Server lifecycle<br/>startServer()<br/>checkServerRunning()"]
    end
    
    subgraph "Shared Core"
        ServerProcess["server.js process<br/>(managed or external)"]
        BrowserEngine["Camoufox browser<br/>Playwright API<br/>Session management"]
        LibModules["lib/ modules<br/>macros.js"]
    end
    
    subgraph "Consumers"
        HTTPClient["HTTP Client<br/>curl, fetch, axios"]
        OpenClawAgent["OpenClaw Agent<br/>Tool calls"]
    end
    
    ServerJS --> ExpressRoutes
    PluginTS --> RegisterTools
    PluginTS --> ServerMgmt
    
    HTTPClient --> ExpressRoutes
    OpenClawAgent --> RegisterTools
    
    ExpressRoutes --> ServerProcess
    ServerMgmt -.spawns or connects.-> ServerProcess
    RegisterTools -.HTTP fetch.-> ExpressRoutes
    
    ServerProcess --> BrowserEngine
    ServerProcess --> LibModules
```

**Sources:** [plugin.ts:1-110](), [openclaw.plugin.json:167-178](), [plugin.ts:114-165]()

---

## Mode 1: Standalone Server

In standalone mode, the Express server runs directly as the main process. This mode is used when the server is started via `npm start`, `node server.js`, or the `run.sh` script.

### Entry Point and Initialization

The standalone server initializes as follows:

```mermaid
graph LR
    NodeExec["node server.js"]
    EnvLoad["Load environment<br/>CAMOFOX_PORT<br/>CAMOFOX_ACCESS_KEY"]
    ExpressSetup["Express app setup<br/>JSON body parser<br/>CORS middleware"]
    RouteRegistration["Route registration<br/>20+ endpoints"]
    ServerListen["app.listen(port)<br/>Default: 9377"]
    BrowserInit["Lazy browser init<br/>On first tab creation"]
    
    NodeExec --> EnvLoad
    EnvLoad --> ExpressSetup
    ExpressSetup --> RouteRegistration
    RouteRegistration --> ServerListen
    ServerListen --> BrowserInit
```

**Key characteristics:**
- **Direct execution**: `node server.js` or `npm start`
- **Process ownership**: Server runs as the main process
- **Port binding**: Listens on `CAMOFOX_PORT` (default 9377)
- **Security**: Can be protected via `CAMOFOX_ACCESS_KEY` [openclaw.plugin.json:12-16]()

**Sources:** [openclaw.plugin.json:37-41](), [openclaw.plugin.json:12-16]()

### REST API Surface

The standalone server exposes HTTP endpoints directly. All endpoints follow RESTful conventions:

| Category | Example Endpoints |
|----------|-------------------|
| Tab Lifecycle | `POST /tabs`, `DELETE /tabs/:id` |
| Navigation | `POST /tabs/:id/navigate`, `POST /tabs/:id/back` |
| Interaction | `POST /tabs/:id/click`, `POST /tabs/:id/type` |
| Data Retrieval | `GET /tabs/:id/snapshot`, `GET /tabs/:id/screenshot` |
| Session Management | `DELETE /sessions/:userId`, `GET /tabs` |

**Sources:** [openclaw.plugin.json:167-178]()

---

## Mode 2: OpenClaw Plugin

In plugin mode, `plugin.ts` acts as a wrapper that registers tools and manages the server lifecycle.

### Plugin Registration Flow

```mermaid
graph TB
    OpenClawCore["OpenClaw framework"]
    PluginEntry["register(api)<br/>plugin.ts default export"]
    
    AutoStart{"autoStart<br/>(default: true)"}
    CheckRunning["checkServerRunning(baseUrl)"]
    SpawnServer["startServer(pluginDir, port, log)"]
    ServerProc["serverProcess<br/>(ChildProcess)"]
    
    RegisterTools["api.registerTool(toolDef)<br/>10 iterations"]
    ToolDefs["camofox_create_tab<br/>camofox_snapshot<br/>camofox_click<br/>camofox_type<br/>camofox_navigate<br/>camofox_scroll<br/>camofox_screenshot<br/>camofox_close_tab<br/>camofox_list_tabs<br/>camofox_import_cookies"]
    
    OpenClawCore --> PluginEntry
    PluginEntry --> AutoStart
    
    AutoStart -->|true| CheckRunning
    CheckRunning -->|not running| SpawnServer
    SpawnServer --> ServerProc
    
    AutoStart -->|false| RegisterTools
    CheckRunning -->|already running| RegisterTools
    ServerProc -.ready.-> RegisterTools
    
    RegisterTools --> ToolDefs
```

**Sources:** [plugin.ts:193-215](), [openclaw.plugin.json:167-178](), [plugin.ts:114-156]()

### Server Lifecycle Management

The plugin can operate in two sub-modes:

#### Managed Server (autoStart: true)

When `autoStart` is enabled (default), the plugin spawns and monitors the server process via the `startServer` function [plugin.ts:114-156]().

```mermaid
graph LR
    PluginInit["Plugin initialization"]
    HealthCheck["checkServerRunning(baseUrl)"]
    Decision{"Server<br/>reachable?"}
    LogExists["log: 'already running'"]
    SpawnProc["launchServer(...)<br/>plugin.ts:126"]
    WaitReady["Poll /health endpoint<br/>30 attempts × 500ms"]
    Ready["serverProcess = proc<br/>Server ready"]
    
    PluginInit --> HealthCheck
    HealthCheck --> Decision
    Decision -->|yes| LogExists
    Decision -->|no| SpawnProc
    SpawnProc --> WaitReady
    WaitReady --> Ready
```

The spawned process inherits environment variables and overrides them with plugin configuration like `MAX_SESSIONS` or `SESSION_TIMEOUT_MS` [plugin.ts:121-125]().

**Sources:** [plugin.ts:114-156](), [plugin.ts:201-215]()

#### External Server (autoStart: false)

When `autoStart` is false, the plugin connects to an existing server via `baseUrl` [plugin.ts:196-197]().

**Sources:** [plugin.ts:193-215]()

### Tool-to-API Translation

Each registered tool translates OpenClaw tool calls into HTTP requests using `fetchApi` [plugin.ts:167-185]().

```mermaid
graph TB
    AgentCall["Agent invokes tool<br/>camofox_click(tabId='abc', ref='e1')"]
    ToolExecute["camofox_click.execute()"]
    BuildRequest["Build HTTP request<br/>POST /tabs/abc/click"]
    FetchAPI["fetchApi(baseUrl, path, options)"]
    HTTPRequest["HTTP request to server"]
    
    AgentCall --> ToolExecute
    ToolExecute --> BuildRequest
    BuildRequest --> FetchAPI
    FetchAPI --> HTTPRequest
```

**Sources:** [plugin.ts:167-185](), [plugin.ts:217-231]()

---

## Shared Core Infrastructure

Both modes converge on the same logic and configuration.

### Shared Logic & Macros

Both modes utilize `lib/macros.js` for search expansions like `@google_search` or `@amazon_search`.

| Macro | Expansion Example |
|-------|-------------------|
| `@google_search` | `https://www.google.com/search?q=...` |
| `@youtube_search` | `https://www.youtube.com/results?search_query=...` |
| `@amazon_search` | `https://www.amazon.com/s?k=...` |

**Sources:** [tests/unit/macros.test.js:24-37](), [plugin.ts:13-15]()

---

## Configuration Schema

Configuration is unified via `openclaw.plugin.json` and `lib/config.js`.

| Setting | Description | Default | Source |
|---------|-------------|---------|--------|
| `port` | Server port | 9377 | [openclaw.plugin.json:40]() |
| `autoStart` | Auto-start server | true | [openclaw.plugin.json:45]() |
| `maxSessions` | Max concurrent sessions | 5 | [openclaw.plugin.json:50]() |
| `sessionTimeoutMs` | Inactivity timeout | 600000 | [openclaw.plugin.json:60]() |
| `maxOldSpaceSize` | Node.js heap limit | 128 | [openclaw.plugin.json:70]() |

**Sources:** [openclaw.plugin.json:30-92](), [plugin.ts:28-37]()

---

## Summary

The dual-mode architecture provides flexibility while maintaining code reuse:

| Aspect | Standalone | Plugin |
|--------|-----------|--------|
| **Entry point** | `server.js` | `plugin.ts` |
| **Interface** | REST API | OpenClaw Tools |
| **Process model** | Direct process | Managed child process or external |
| **Configuration** | Environment variables | Plugin config schema |
| **Response format** | JSON | `ToolResult` [plugin.ts:187-191]() |

**Sources:** [plugin.ts:1-231](), [openclaw.plugin.json:1-178]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [scripts/postinstall.js](scripts/postinstall.js)

</details>



This guide covers installation, initial setup, and running your first browser automation task with `camofox-browser`. It walks through the prerequisites, installation methods, server startup options, and a basic workflow example.

For information about the REST API endpoints, see [REST API Reference](#4). For OpenClaw plugin integration, see [OpenClaw Plugin Integration](#5). For deployment options beyond local development, see [Deployment](#7).

---

## Prerequisites

**Node.js Version**: Node.js 18 or higher is required [package.json:34-36]().

**Operating System**: Supports Linux, macOS, and Windows [scripts/postinstall.js:23-32](). Docker deployment is recommended for production [README.md:96-118]().

**Disk Space**: The Camoufox browser binary is approximately 300MB and is downloaded during installation [README.md:87]().

**Optional Dependencies**: `yt-dlp` is recommended for high-performance YouTube transcript extraction [README.md:65-69]().

**Sources:** [package.json:34-36](), [README.md:65-69](), [README.md:87](), [scripts/postinstall.js:23-32]()

---

## Installation

There are three primary installation methods depending on your use case:

### Method 1: npm Package (OpenClaw Plugin)

For using `camofox-browser` as an OpenClaw plugin:

```bash
openclaw plugins install @askjo/camofox-browser
```

This installs the package and triggers the `postinstall` hook to fetch the Camoufox binary [package.json:121]().

**Sources:** [README.md:73-76](), [package.json:121]()

### Method 2: Git Clone (Standalone/Development)

For standalone usage or development:

```bash
git clone https://github.com/jo-inc/camofox-browser
cd camofox-browser
npm install
```

The `npm install` command executes the `postinstall` script [scripts/postinstall.js:1-62](). This script cleans the environment of `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD` to ensure the binary is fetched via `npx camoufox-js fetch` [scripts/postinstall.js:39-47]().

**Sources:** [README.md:83-88](), [package.json:121](), [scripts/postinstall.js:39-47]()

### Method 3: Docker

For containerized deployment, it is recommended to use the provided `Makefile` which handles architecture detection and binary pre-fetching [README.md:98-116]().

```bash
make up
```

**Sources:** [README.md:98-116](), [Dockerfile:1-48]()

### Installation Flow Diagram

```mermaid
graph TD
    Start["Installation Start"]
    Method1["npm install / openclaw plugins install"]
    Method2["git clone + npm install"]
    Method3["make up (Docker)"]
    
    PostInstall["scripts/postinstall.js"]
    FetchCmd["npx camoufox-js fetch"]
    Download["Download Camoufox binary<br/>camoufox-js@^0.8.5"]
    
    MakeFetch["make fetch"]
    DistBin["dist/camoufox binary"]
    DockerBuild["Dockerfile build"]
    
    Ready["Installation Complete"]
    
    Start --> Method1
    Start --> Method2
    Start --> Method3
    
    Method1 --> PostInstall
    Method2 --> PostInstall
    PostInstall --> FetchCmd
    FetchCmd --> Download
    Download --> Ready
    
    Method3 --> MakeFetch
    MakeFetch --> DistBin
    DistBin --> DockerBuild
    DockerBuild --> Ready
```

**Sources:** [package.json:121-124](), [scripts/postinstall.js:43-47](), [README.md:118]()

---

## Starting the Server

Once installed, you can start the server using one of these methods:

### Method 1: npm start (Basic)

```bash
npm start
```

This executes `node server.js` [package.json:111](). The server starts on the default port `9377` [README.md:90]().

**Sources:** [package.json:111](), [README.md:90]()

### Method 2: run.sh (Development with Auto-Reload)

For local development with automatic reload:

```bash
./run.sh
```

The `run.sh` script manages environment setup and uses `nodemon` for auto-restarting the server on file changes [run.sh:35-37]().

**Sources:** [run.sh:1-38](), [package.json:47]()

### Server Startup Options Diagram

```mermaid
graph LR
    NpmStart["npm start<br/>package.json:111"]
    RunSh["./run.sh<br/>run.sh:35"]
    Docker["make up"]
    
    ServerJS["server.js<br/>Express server<br/>Port 9377"]
    
    NpmStart --> ServerJS
    RunSh --> ServerJS
    Docker --> ServerJS
```

**Sources:** [package.json:111](), [run.sh:35-37](), [README.md:102]()

---

## Your First Automation Task

This section walks through a complete workflow using the REST API.

### Step 1: Verify Server Health

```bash
curl http://localhost:9377/health
```

### Step 2: Create a Tab

```bash
curl -X POST http://localhost:9377/tabs \
  -H 'Content-Type: application/json' \
  -d '{
    "userId": "agent1",
    "url": "https://example.com"
  }'
```

**Response:** Returns a `tabId` (e.g., `abc123xyz`) used for all subsequent interactions.

### Step 3: Get Accessibility Snapshot

```bash
curl "http://localhost:9377/tabs/abc123xyz/snapshot?userId=agent1"
```

The response contains a `snapshot` string where interactive elements are marked with refs like `[link e1]`. These are generated by the `buildRefs` algorithm [lib/refs.js:28-112]().

### Step 4: Interact with an Element

Click the link identified as `e1`:

```bash
curl -X POST http://localhost:9377/tabs/abc123xyz/click \
  -H 'Content-Type: application/json' \
  -d '{
    "userId": "agent1",
    "ref": "e1"
  }'
```

### Complete Workflow Diagram

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Server as "server.js"
    participant Browser as "Camoufox Engine"
    
    Client->>Server: POST /tabs (url)
    Server->>Browser: Launch Context/Page
    Browser-->>Server: Page Ready
    Server-->>Client: {"tabId": "abc123xyz"}
    
    Client->>Server: GET /tabs/abc123xyz/snapshot
    Server->>Browser: Request AX Tree
    Browser-->>Server: AX Tree Data
    Note over Server: lib/refs.js: buildRefs()
    Server-->>Client: {"snapshot": "[link e1] ..."}
    
    Client->>Server: POST /tabs/abc123xyz/click (ref: e1)
    Note over Server: lib/refs.js: refToLocator()
    Server->>Browser: click()
    Browser-->>Server: OK
    Server-->>Client: {"success": true}
```

**Sources:** [README.md:73-81](), [AGENTS.md:23-86](), [lib/refs.js:28-112]()

---

## Configuration

The server behavior is customized via environment variables and `camofox.config.json`.

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `CAMOFOX_PORT` | `9377` | The port the Express server listens on. |
| `CAMOFOX_ACCESS_KEY` | (none) | Required for all API requests if set. |
| `CAMOFOX_API_KEY` | (none) | Required for sensitive operations like cookie imports. |
| `CAMOFOX_ADMIN_KEY` | (none) | Required for server control (start/stop/metrics). |
| `DEBUG_RESPONSES` | `false` | If true, includes extra debug info in API responses. |

**Sources:** [lib/config.js:1-60](), [README.md:90]()

---

## Verifying Installation

To confirm the installation is successful:

1. **Check health:** `curl http://localhost:9377/health`.
2. **Run E2E tests:**
   ```bash
   npm run test:e2e
   ```
   This executes the suite in `tests/e2e` covering tab lifecycle and interaction [package.json:113]().

**Sources:** [package.json:113](), [README.md:58]()

---

## Next Steps

- **Learn the API:** See [REST API Reference](#4).
- **Understand Sessions:** Review [Core Concepts](#3) for `userId` and `sessionKey` isolation.
- **Advanced Config:** Explore [Configuration](#2.3) for proxy and plugin settings.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/postinstall.js](scripts/postinstall.js)

</details>



This page covers the installation of `camofox-browser`, including prerequisites, installation methods, and the specialized `postinstall` hook that manages the Camoufox binary lifecycle.

---

## Prerequisites

Before installing `camofox-browser`, ensure your system meets the following requirements:

| Requirement | Specification | Notes |
|-------------|---------------|-------|
| Node.js | >= 18 | Required for runtime execution [package.json:34-36]() |
| npm | Latest stable | Package manager for dependency installation |
| Disk Space | ~500MB | Required for the Camoufox binary (~300MB) and dependencies |
| Operating System | Linux, macOS, Windows | Cross-platform support [scripts/postinstall.js:18-32]() |

### System Dependencies (Linux)

Camoufox is a Firefox fork and requires specific system libraries for rendering. On Debian/Ubuntu-based systems, the following are required:

```bash
apt-get install -y \
  libasound2 libatk-bridge2.0-0 libatk1.0-0 libcups2 libdbus-1-3 \
  libdrm2 libgbm1 libgtk-3-0 libnspr4 libnss3 libxcomposite1 \
  libxdamage1 libxfixes3 libxrandr2 xvfb
```

---

## Installation Methods

### Method 1: NPM Package Installation
Install as a dependency in your project:
```bash
npm install @askjo/camofox-browser
```

### Method 2: Git Repository Clone
For development or standalone server deployment:
```bash
git clone https://github.com/jo-inc/camofox-browser
cd camofox-browser
npm install
```

### Method 3: OpenClaw Plugin Installation
If using the OpenClaw AI agent framework:
```bash
openclaw plugins install @askjo/camofox-browser
```
The framework utilizes the metadata in [openclaw.plugin.json:1-15]() and [package.json:53-108]() to register the browser tools.

**Sources:** [package.json:1-13](), [package.json:53-108](), [openclaw.plugin.json:1-15]()

---

## Installation Implementation Flow

The installation process involves standard npm dependency resolution followed by a custom binary fetching stage.

### Logic Flow: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "NPM Installation Phase"
        Install["npm install"] --> Pkg["Read package.json"]
        Pkg --> Deps["Install Dependencies"]
    end

    subgraph "Post-Install Binary Fetching"
        Deps --> Hook["scripts/postinstall.js"]
        Hook --> Env["Clean Environment<br/>(Delete PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD)"]
        Env --> Spawn["spawnSync('npx camoufox-js fetch')"]
        Spawn --> CacheDir["camoufoxCacheDir()"]
        CacheDir --> Verify["existsSync(version.json)"]
    end

    subgraph "Code Entities"
        Hook -.->|Refers to| PostJS["scripts/postinstall.js"]
        Spawn -.->|Executes| CamoufoxJS["camoufox-js package"]
        Verify -.->|Check| VersionFile["~/.cache/camoufox/version.json"]
    end

    Verify -->|Success| End["Installation Complete"]
    Verify -->|Fail| Fail["fail() with remediation instructions"]
```

**Sources:** [package.json:121](), [scripts/postinstall.js:1-62]()

---

## The postinstall Hook

Unlike standard Playwright installations which may skip browser downloads in certain CI environments, `camofox-browser` uses a dedicated script [scripts/postinstall.js:1-62]() to ensure the environment is ready for anti-detection browsing.

### Key Implementation Details

1.  **Environment Sanitization**: The script explicitly deletes the `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD` environment variable [scripts/postinstall.js:39-40](). This prevents the fetcher from silently skipping the download if the variable was inherited from a parent shell or Docker build argument.
2.  **Cross-Platform Execution**: It uses `node:os` to determine the platform and handles the `npx.cmd` vs `npx` distinction for Windows compatibility [scripts/postinstall.js:42-47]().
3.  **Cache Verification**: After running the fetcher, it explicitly checks for the existence of `version.json` in the platform-specific cache directory [scripts/postinstall.js:52-53]().

### Cache Locations
The `camoufoxCacheDir()` function [scripts/postinstall.js:21-32]() determines where the binary is stored:
*   **macOS**: `~/Library/Caches/camoufox`
*   **Windows**: `%LOCALAPPDATA%\camoufox\camoufox\Cache`
*   **Linux**: `~/.cache/camoufox` (or `$XDG_CACHE_HOME/camoufox`)

**Sources:** [scripts/postinstall.js:21-32](), [scripts/postinstall.js:39-47](), [scripts/postinstall.js:52-61]()

---

## Dependency Architecture

```mermaid
graph TB
    subgraph "Application"
        App["@askjo/camofox-browser"]
    end

    subgraph "Automation & Stealth"
        CFJS["camoufox-js ^0.8.5"]
        PW["playwright ^1.50.0"]
        PWE["playwright-extra ^4.3.6"]
        Stealth["puppeteer-extra-plugin-stealth"]
    end

    subgraph "Web Server"
        Express["express ^4.18.2"]
        Prom["prom-client"]
    end

    App --> CFJS
    App --> PW
    App --> PWE
    App --> Stealth
    App --> Express
    App --> Prom

    CFJS --"Provides Engine"--> CamoufoxBin["Camoufox Binary<br/>(Firefox Fork)"]
    PW --"Controls"--> CamoufoxBin
```

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `camoufox-js` | `^0.8.5` | The primary driver and fetcher for the Camoufox engine [package.json:124](). |
| `playwright` | `^1.50.0` | Provides the automation API [package.json:126](). |
| `express` | `^4.18.2` | Powers the REST API server [package.json:125](). |
| `prom-client` | `^15.1.3` | Handles Prometheus metrics for the `/metrics` endpoint [package.json:129](). |

**Sources:** [package.json:123-132]()

---

## Troubleshooting Installation

### Failed to spawn npx
If the installation fails with "failed to spawn npx", ensure that Node.js and npm are correctly configured in your system `PATH`. On Windows, the script specifically looks for `npx.cmd` [scripts/postinstall.js:43]().

### Cache not populated
If `version.json` is missing after the fetch [scripts/postinstall.js:53-61](), the script provides actionable remediation:
1.  **Network**: Verify your internet connection can reach the binary host.
2.  **Manual Fix**: Run `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD= npx camoufox-js fetch` manually to force a download.

### System Permissions
If the script fails to create the cache directory, ensure the user running `npm install` has write permissions to the home directory (`~/.cache` or `AppData/Local`).

**Sources:** [scripts/postinstall.js:42-47](), [scripts/postinstall.js:53-61]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [plugins/vnc/AGENTS.md](plugins/vnc/AGENTS.md)
- [plugins/youtube/AGENTS.md](plugins/youtube/AGENTS.md)

</details>



This page walks through the minimal steps to start the `camofox-browser` server locally and execute your first browser automation tasks via the REST API. It covers starting the server, creating a tab, retrieving accessibility snapshots with element refs, and performing basic interactions.

For installation prerequisites and dependency setup, see [Installation](#2.1). For environment variable configuration and advanced settings, see [Configuration](#2.3). For comprehensive REST API documentation, see [REST API Reference](#4).

---

## Starting the Server

The `camofox-browser` server can be started in three ways, all listening on port `9377` by default (configurable via `CAMOFOX_PORT` environment variable [lib/config.js:12-12]()).

### Option 1: Using run.sh (Recommended for Development)

The `run.sh` script provides automated setup with hot reload via `nodemon`:

```bash
./run.sh
# Or specify custom port:
./run.sh -p 3001
```

The script performs the following operations:
1. Installs npm dependencies if `node_modules/` is missing [run.sh:16-19]().
2. Fetches the Camoufox browser binary if not present [run.sh:21-25]().
3. Installs `nodemon` globally for auto-reload [run.sh:27-31]().
4. Starts `server.js` with file watching [run.sh:35-37]().

**Sources:** [run.sh:1-38]()

### Option 2: Using npm start

For direct execution without hot reload:

```bash
npm install  # First time only
npm start
```

This invokes `node server.js` directly [package.json](). The `postinstall` hook in `package.json` automatically fetches the Camoufox binary (~300MB) on first install by calling `npx camoufox-js fetch` [README.md:87-94]().

**Sources:** [README.md:83-88](), [package.json]()

### Option 3: Using Docker

For containerized deployment, use the provided `Makefile` which handles binary fetching and architecture detection [README.md:97-118]():

```bash
make up
```

The Dockerfile pre-bakes the Camoufox binary into the image to eliminate runtime downloads [Dockerfile](). See [Docker Deployment](#7.2) for details.

**Sources:** [README.md:97-118](), [Dockerfile]()

---

## Typical Interaction Flow

The following diagram illustrates the standard workflow pattern for browser automation tasks, showing how clients interact with the REST API endpoints defined in `server.js`:

**Diagram: Client Workflow Through REST API Endpoints**

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant API as "server.js (Express App)"
    participant Camoufox as "Camoufox Browser Engine"
    participant Page as "Playwright Page (Tab)"

    Client->>API: POST /tabs {userId, sessionKey, url}
    API->>Camoufox: Create BrowserContext (lib/launcher.js)
    API->>Camoufox: Launch new Page
    Camoufox->>Page: Navigate to url
    Page-->>Camoufox: Page loaded
    API-->>Client: {tabId, url, title}

    Client->>API: GET /tabs/:tabId/snapshot?userId=agent1
    API->>Page: page.accessibility.snapshot()
    Page-->>API: ARIA tree JSON
    API->>API: buildRefs() (lib/snapshot.js)
    API-->>Client: {snapshot, refs, url}

    Client->>API: POST /tabs/:tabId/click {userId, ref: "e1"}
    API->>API: withTabLock() (server.js)
    API->>Page: Locate element by ref selector
    Page->>Page: Click element
    API->>API: Release lock
    API-->>Client: {success: true}

    Client->>API: POST /tabs/:tabId/type {userId, ref: "e2", text}
    API->>Page: Type into element
    API-->>Client: {success: true}

    Client->>API: DELETE /tabs/:tabId?userId=agent1
    API->>Page: page.close()
    API-->>Client: {success: true}
```

**Sources:** [README.md:72-97](), [AGENTS.md:13-19](), [server.js](), [lib/snapshot.js]()

---

## Creating Your First Tab

Tabs are created via `POST /tabs` and require three primary parameters: `userId` (for session isolation), `sessionKey` (for tab grouping), and initial `url` [AGENTS.md:23-28]():

```bash
curl -X POST http://localhost:9377/tabs \
  -H 'Content-Type: application/json' \
  -d '{
    "userId": "agent1",
    "sessionKey": "task1",
    "url": "https://example.com"
  }'
```

**Response:**
```json
{
  "tabId": "550e8400-e29b-41d4-a716-446655440000",
  "url": "https://example.com",
  "title": "Example Domain"
}
```

The `tabId` is a UUID used to reference this tab in subsequent operations.

**Key Concepts:**
- **userId:** Creates an isolated `BrowserContext` with separate cookies/storage [AGENTS.md:112-113]().
- **sessionKey:** Groups tabs within a user session (also known as `listItemId` in legacy contexts) [AGENTS.md:114-114]().
- **url:** Initial navigation target.

**Sources:** [README.md:46-46](), [AGENTS.md:23-28](), [server.js]()

---

## Retrieving an Accessibility Snapshot

Accessibility snapshots provide a token-efficient representation of page content with stable element references (`e1`, `e2`, etc.) [README.md:43-44]():

```bash
curl "http://localhost:9377/tabs/TAB_ID/snapshot?userId=agent1"
```

**Response Example:**
```json
{
  "snapshot": "[heading] Example Domain\n[paragraph] This domain is for use in examples.\n[link e1] More information...",
  "refs": {
    "e1": {
      "role": "link",
      "name": "More information...",
      "nth": 0
    }
  },
  "url": "https://example.com",
  "title": "Example Domain"
}
```

**Snapshot Format:**
- Interactive elements receive a ref identifier: `e1`, `e2`, `e3`, etc. [AGENTS.md:102-105]().
- The `refs` object maps each ref to its selector properties (role, name, nth) for re-locating the element [lib/snapshot.js:111-133]().

**Sources:** [README.md:43-44](), [AGENTS.md:38-47](), [lib/snapshot.js:1-133]()

---

## Interacting with Elements

### Clicking by Ref

Use the ref identifier from the snapshot to click an element [AGENTS.md:49-52]():

```bash
curl -X POST http://localhost:9377/tabs/TAB_ID/click \
  -H 'Content-Type: application/json' \
  -d '{
    "userId": "agent1",
    "ref": "e1"
  }'
```

### Typing Text

Type into an input field by ref, optionally pressing Enter [AGENTS.md:57-61]():

```bash
curl -X POST http://localhost:9377/tabs/TAB_ID/type \
  -H 'Content-Type: application/json' \
  -d '{
    "userId": "agent1",
    "ref": "e2",
    "text": "search query",
    "pressEnter": true
  }'
```

**Important:** Refs are regenerated on each navigation. Always call `/snapshot` after navigating to get updated refs [AGENTS.md:108-108]().

**Sources:** [AGENTS.md:49-62](), [server.js]()

---

## Complete Workflow Example

The following diagram maps the complete workflow to actual code entities in the system:

**Diagram: Code-Level Workflow Mapping**

```mermaid
graph TB
    subgraph "Client_Layer"
        CurlClient["curl / HTTP Client"]
    end

    subgraph "server.js_Express_Routes"
        POSTTabs["POST /tabs"]
        GETSnapshot["GET /tabs/:id/snapshot"]
        POSTClick["POST /tabs/:id/click"]
        POSTType["POST /tabs/:id/type"]
        POSTNavigate["POST /tabs/:id/navigate"]
    end

    subgraph "server.js_Core_Functions"
        WithTabLock["withTabLock()<br/>Tab-level mutex"]
        BuildRefs["buildRefs()<br/>(lib/snapshot.js)"]
        WaitForPageReady["waitForPageReady()<br/>Detect hydration"]
    end

    subgraph "Playwright_Camoufox"
        BrowserContext["browserContext<br/>(per userId)"]
        Page["page object<br/>(tab instance)"]
        AccessibilitySnapshot["page.accessibility.snapshot()"]
    end

    CurlClient-->POSTTabs
    CurlClient-->GETSnapshot
    CurlClient-->POSTClick
    CurlClient-->POSTType

    POSTTabs-->BrowserContext
    POSTTabs-->Page

    GETSnapshot-->WithTabLock
    WithTabLock-->AccessibilitySnapshot
    AccessibilitySnapshot-->BuildRefs
    BuildRefs-->CurlClient

    POSTClick-->WithTabLock
    POSTClick-->Page

    POSTType-->WithTabLock
    POSTType-->Page

    POSTNavigate-->WaitForPageReady
    WaitForPageReady-->Page
```

**Sources:** [server.js](), [lib/snapshot.js](), [lib/launcher.js]()

---

## Navigating with Search Macros

Instead of constructing search URLs manually, use predefined macros handled by `lib/macros.js` [lib/macros.js:1-42]():

```bash
curl -X POST http://localhost:9377/tabs/TAB_ID/navigate \
  -H 'Content-Type: application/json' \
  -d '{
    "userId": "agent1",
    "macro": "@google_search",
    "query": "best coffee beans"
  }'
```

**Sources:** [README.md:51-51](), [AGENTS.md:87-101](), [lib/macros.js:1-42]()

---

## State Lifecycle Diagram

The following diagram shows how tab state transitions through different operations:

**Diagram: Tab State Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Creating: POST /tabs
    Creating --> Ready: page.goto(url)<br/>waitForPageReady()
    Ready --> Locked: withTabLock()<br/>Operation start
    Locked --> Navigating: POST /navigate
    Locked --> Interacting: POST /click<br/>POST /type
    Locked --> Snapshotting: GET /snapshot
    Navigating --> Ready: Release lock
    Interacting --> Ready: Release lock
    Snapshotting --> Ready: Release lock
    Ready --> Closing: DELETE /tabs/:id
    Closing --> [*]: page.close()

    note right of Ready
        Refs available
        Context isolated by userId
    end note

    note right of Locked
        Tab-level mutex (server.js)
        Prevents race conditions
    end note
```

**Sources:** [server.js](), [AGENTS.md:13-19]()

---

## Next Steps

Now that you've completed the basic workflow, explore:

- **[Core Concepts](#3)** — Understand sessions, tab groups, and the ref system in depth.
- **[REST API Reference](#4)** — Comprehensive documentation of all endpoints.
- **[OpenClaw Plugin Integration](#5)** — Use `camofox-browser` as an OpenClaw plugin.
- **[Anti-Detection Features](#6)** — Learn how Camoufox's C++ spoofing works.
- **[Configuration](#2.3)** — Configure `CAMOFOX_PORT` and other settings.

**Sources:** [README.md:1-61](), [AGENTS.md:1-170]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [camofox.config.json](camofox.config.json)
- [lib/config.js](lib/config.js)
- [lib/plugins.js](lib/plugins.js)
- [plugins/persistence/index.js](plugins/persistence/index.js)
- [plugins/persistence/plugin.test.js](plugins/persistence/plugin.test.js)

</details>



This page documents the configuration options available for camofox-browser, including environment variables, file-based configuration via `camofox.config.json`, and the centralized configuration loader in `lib/config.js`.

---

## Configuration Architecture

Configuration in camofox-browser is hierarchical. The system uses a centralized loader that aggregates values from environment variables, hardcoded defaults, and plugin-specific configurations.

**Diagram: Configuration Data Flow**

```mermaid
graph TD
    subgraph "External Inputs"
        Env["process.env<br/>(Environment Variables)"]
        ConfigFile["camofox.config.json<br/>(Static File)"]
    end

    subgraph "Core Logic"
        LoadConfig["loadConfig()<br/>lib/config.js"]
        ReadPluginConfig["readPluginConfig()<br/>lib/plugins.js"]
    end

    subgraph "System State"
        ConfigObj["Config Object<br/>(port, keys, timeouts)"]
        PluginCtx["Plugin Context<br/>(ctx.config)"]
    end

    Env --> LoadConfig
    ConfigFile --> ReadPluginConfig
    LoadConfig --> ConfigObj
    ReadPluginConfig --> PluginCtx
    ConfigObj --> PluginCtx
```

**Sources:** [lib/config.js:49-126](), [lib/plugins.js:77-97]()

---

## Environment Variables

The `loadConfig` function in `lib/config.js` centralizes all `process.env` access for auditability [lib/config.js:1-6]().

### Server & Network
| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `CAMOFOX_PORT` | Integer | `9377` | The port the REST API server listens on [lib/config.js:51](). |
| `NODE_ENV` | String | `development` | Standard Node environment (e.g., `production`, `test`) [lib/config.js:52](). |

### Security & Authentication
| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `CAMOFOX_ACCESS_KEY` | String | `""` | Key required for general API access [lib/config.js:58](). |
| `CAMOFOX_API_KEY` | String | `""` | Secondary API key for integration [lib/config.js:57](). |
| `CAMOFOX_ADMIN_KEY` | String | `""` | Key required for administrative endpoints like `/stop` [lib/config.js:56](). |

### Timeouts & Limits
| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `HANDLER_TIMEOUT_MS` | Integer | `30000` | Global timeout for API request handlers [lib/config.js:64](). |
| `SESSION_TIMEOUT_MS` | Integer | `600000` | How long a session lives before being reaped (10 mins) [lib/config.js:66](). |
| `TAB_INACTIVITY_MS` | Integer | `300000` | How long an idle tab stays open (5 mins) [lib/config.js:67](). |
| `MAX_CONCURRENT_PER_USER` | Integer | `3` | Max simultaneous operations per user [lib/config.js:65](). |
| `MAX_SESSIONS` | Integer | `50` | Maximum number of concurrent browser sessions [lib/config.js:68](). |
| `NAVIGATE_TIMEOUT_MS` | Integer | `25000` | Timeout for page navigation [lib/config.js:71](). |

### Storage Paths
| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `CAMOFOX_COOKIES_DIR` | String | `~/.camofox/cookies` | Directory for bootstrap cookie files [lib/config.js:59](). |
| `CAMOFOX_PROFILE_DIR` | String | `~/.camofox/profiles` | Directory for persisted session state [lib/config.js:60](). |

**Sources:** [lib/config.js:50-91]()

---

## File-based Configuration (`camofox.config.json`)

The `camofox.config.json` file at the project root is used primarily for managing the plugin system. It allows enabling/disabling specific plugins and providing per-plugin settings [lib/plugins.js:68-75]().

**Example Configuration:**
```json
{
  "id": "camofox-browser",
  "version": "1.6.0",
  "plugins": {
    "youtube": { "enabled": true },
    "persistence": { 
      "enabled": true,
      "profileDir": "/custom/data/profiles"
    },
    "vnc": { "resolution": "1920x1080" }
  }
}
```
**Sources:** [camofox.config.json:1-10]()

---

## Proxy Configuration

The system supports complex proxy setups including round-robin rotation and backconnect proxies. These are parsed in `lib/config.js` via `parseProxyPorts` [lib/config.js:26-42]().

| Variable | Description |
| :--- | :--- |
| `PROXY_STRATEGY` | Strategy for selection (e.g., `round_robin`) [lib/config.js:77](). |
| `PROXY_HOST` | Hostname of the proxy server [lib/config.js:79](). |
| `PROXY_PORT` | Port of the proxy server [lib/config.js:80](). |
| `PROXY_PORTS` | Range (`10001-10010`) or list (`10001,10002`) of ports [lib/config.js:26-36](). |
| `PROXY_BACKCONNECT_HOST` | Host for backconnect/residential proxies [lib/config.js:84](). |

**Sources:** [lib/config.js:76-91]()

---

## Implementation Details

### Configuration Loading Logic
The configuration is loaded into a flat object. This object is then passed into the `ctx` (context) provided to every plugin during registration [lib/plugins.js:127-168]().

**Diagram: Entity Association**

```mermaid
graph LR
    subgraph "Code Entities"
        LoadConfigFn["loadConfig()<br/>lib/config.js"]
        ReadPluginFn["readPluginConfig()<br/>lib/plugins.js"]
        RegisterFn["register(app, ctx, config)<br/>plugins/*/index.js"]
    end

    subgraph "Data Structures"
        ConfigObj["Config Object<br/>(Returned by loadConfig)"]
        CtxObj["Plugin Context<br/>(Contains sessions, config, events)"]
    end

    LoadConfigFn --> ConfigObj
    ConfigObj --> CtxObj
    ReadPluginFn --> RegisterFn
    CtxObj --> RegisterFn
```

### Persistence Plugin Configuration
The `persistence` plugin demonstrates how environment variables can override file-based configuration. It resolves the `profileDir` by checking `process.env.CAMOFOX_PROFILE_DIR`, then the plugin-specific config, then the global default [plugins/persistence/index.js:37-41]().

**Sources:** [lib/config.js:128](), [lib/plugins.js:165-166](), [plugins/persistence/index.js:33-41]()

---

## Debugging Configuration

### DEBUG_RESPONSES
While not a core configuration key in the `loadConfig` object, `DEBUG_RESPONSES` is used in the API layer to toggle verbose logging of response payloads.

### Crash Reporting
The system includes an opt-in crash reporter.
- `CAMOFOX_CRASH_REPORT_ENABLED`: Defaults to `true` unless set to `'false'` [lib/config.js:120]().
- `CAMOFOX_CRASH_REPORT_URL`: The endpoint for sending reports [lib/config.js:121]().
- `CAMOFOX_CRASH_REPORT_RATE_LIMIT`: Max reports per interval (default `10`) [lib/config.js:123]().

**Sources:** [lib/config.js:119-124]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server.js](server.js)

</details>



This page introduces the fundamental architectural concepts that govern how camofox-browser organizes browser automation. These concepts form the foundation for understanding session isolation, tab management, element interaction, and page state tracking.

For API endpoint details, see [REST API Reference](#4). For OpenClaw plugin usage, see [OpenClaw Plugin Integration](#5). For deployment and configuration, see [Deployment](#7).

---

## Browser Hierarchy

Camofox-browser implements a **four-tier isolation hierarchy** that provides multi-tenant browser automation with fine-grained resource control:

```mermaid
graph TB
    BrowserProcess["Browser Process<br/>(Camoufox Firefox fork)<br/>Single instance per server"]
    
    UserSession1["BrowserContext<br/>userId: 'agent1'<br/>Isolated cookies/storage<br/>30min timeout"]
    UserSession2["BrowserContext<br/>userId: 'agent2'<br/>Isolated cookies/storage<br/>30min timeout"]
    
    TabGroup1["Tab Group<br/>sessionKey: 'conv1'<br/>Map&lt;tabId, TabState&gt;"]
    TabGroup2["Tab Group<br/>sessionKey: 'task1'<br/>Map&lt;tabId, TabState&gt;"]
    
    Tab1["Tab<br/>tabId: UUID<br/>page: Page<br/>refs: Map<br/>visitedUrls: Set<br/>toolCalls: number"]
    Tab2["Tab<br/>tabId: UUID<br/>page: Page<br/>refs: Map<br/>visitedUrls: Set<br/>toolCalls: number"]
    Tab3["Tab<br/>tabId: UUID<br/>page: Page<br/>refs: Map<br/>visitedUrls: Set<br/>toolCalls: number"]
    
    BrowserProcess --> UserSession1
    BrowserProcess --> UserSession2
    
    UserSession1 --> TabGroup1
    UserSession1 --> TabGroup2
    
    TabGroup1 --> Tab1
    TabGroup1 --> Tab2
    TabGroup2 --> Tab3
```

**Hierarchy Tiers:**

| Tier | Identifier | Scope | Implementation |
|------|-----------|-------|----------------|
| **Browser** | Single process | Global | `browser` variable ([server.js:52-54]()) |
| **User Session** | `userId` | Per-user isolation | `BrowserContext` in `sessions` Map ([server.js:47]()) |
| **Tab Group** | `sessionKey` | Conversation/task grouping | Map within `session.tabGroups` ([server.js:48]()) |
| **Tab** | `tabId` (UUID) | Individual page | `TabState` with `page`, `refs`, `visitedUrls`, `toolCalls` ([server.js:62-69]()) |

**Sources:** [server.js:45-71](), [README.md:46-51]()

---

## Session Isolation (userId → BrowserContext)

Each `userId` receives an isolated **BrowserContext** with separate cookies, local storage, and session storage. This enables multi-tenant browser automation where different users/agents cannot see each other's data.

```mermaid
graph LR
    GetSession["getSession(userId)"]
    SessionsMap["sessions: Map&lt;string, SessionData&gt;"]
    NewContext["browser.newContext()"]
    
    SessionData["SessionData {<br/>  context: BrowserContext,<br/>  tabGroups: Map&lt;sessionKey, TabGroup&gt;,<br/>  lastAccess: timestamp<br/>}"]
    
    Timeout["30min inactivity timeout<br/>SESSION_TIMEOUT_MS"]
    
    GetSession --> SessionsMap
    SessionsMap -- "cache miss" --> NewContext
    NewContext --> SessionData
    SessionData --> Timeout
```

**Key behaviors:**

- **Lazy creation**: Sessions are created on first access via `getSession(userId)`.
- **Automatic expiration**: Sessions expire after 30 minutes of inactivity.
- **Cookie Import**: Authenticated browsing is supported via Netscape-format cookie injection ([README.md:47]()).
- **Context configuration**: Each context is isolated via Playwright's `BrowserContext` to ensure no state leakage between user IDs.

**For details, see [Browser Sessions & User Isolation](#3.1)**

**Sources:** [server.js:47-51](), [README.md:46-47]()

---

## Tab Groups (sessionKey → Tab Collections)

Within a user session, `sessionKey` (often mapped to a `listItemId`) groups related tabs for specific conversations or tasks. This allows organizing multiple browsing contexts without session isolation overhead.

```mermaid
graph TB
    TabGroup["getTabGroup(session, sessionKey)"]
    
    TabGroupsMap["session.tabGroups<br/>Map&lt;sessionKey, Map&lt;tabId, TabState&gt;&gt;"]
    
    Group1["sessionKey: 'conversation_123'<br/>├─ Tab: google.com<br/>├─ Tab: github.com"]
    
    Group2["sessionKey: 'task_research'<br/>├─ Tab: amazon.com"]
    
    TabGroup --> TabGroupsMap
    TabGroupsMap --> Group1
    TabGroupsMap --> Group2
```

**Key Features:**

- **Recycling**: Idle tabs within a group can be recycled to save resources.
- **Lifecycle Management**: Entire groups can be closed at once via `DELETE /tabs/group/:groupId`.
- **Concurrency**: Tab-level locking ensures only one operation executes on a tab at a time.

**For details, see [Tab Groups & Management](#3.2)**

**Sources:** [server.js:48-50](), [README.md:53-54]()

---

## Element References (Refs)

The **ref system** provides stable, token-efficient identifiers for interactive elements on a page. Instead of long CSS selectors or XPaths, elements are labeled `e1`, `e2`, `e3`, etc.

```mermaid
graph LR
    BuildRefs["buildRefs(page)"]
    AriaSnapshot["page.locator('body').ariaSnapshot()<br/>ARIA YAML tree"]
    
    RefMap["refs: Map&lt;refId, RefInfo&gt;<br/>RefInfo: { role, name, nth }"]
    
    AnnotatedYaml["Annotated YAML:<br/>- button 'Submit' [e1]<br/>- link 'More info' [e2]"]
    
    RefToLocator["refToLocator(page, ref, refs)"]
    Locator["page.getByRole(role, { name }).nth(nth)"]
    
    BuildRefs --> AriaSnapshot
    AriaSnapshot --> RefMap
    RefMap --> AnnotatedYaml
    
    RefToLocator --> RefMap
    RefMap --> Locator
```

**Ref Generation Logic:**

1. **ARIA snapshot extraction**: Uses `ariaSnapshot()` to get the accessibility tree ([server.js:155-165]()).
2. **Interactive element filtering**: Includes roles like `button`, `link`, and `textbox` while excluding complex widgets like `combobox` ([server.js:155-159]()).
3. **Stale Ref Handling**: If an agent attempts to use a ref from a previous page state, the system throws a `StaleRefsError` ([server.js:171-178]()).

**For details, see [Element References (Refs)](#3.3)**

**Sources:** [server.js:155-178](), [README.md:43-45]()

---

## Search Macros

Search macros provide high-level abstractions for common platform searches, eliminating the need to construct query URLs manually.

```mermaid
graph LR
    MacroCall["POST /navigate<br/>{ macro: '@google_search',<br/>  query: 'camoufox' }"]
    
    ExpandMacro["expandMacro(macro, query)<br/>[lib/macros.js]"]
    
    MacroMap["SEARCH_MACROS Map<br/>@google_search → URL template<br/>@youtube_search → URL template"]
    
    TargetUrl["targetUrl:<br/>'https://google.com/search?q=camoufox'"]
    
    MacroCall --> ExpandMacro
    ExpandMacro --> MacroMap
    MacroMap --> TargetUrl
```

**Common Macros:**
- `@google_search`
- `@youtube_search`
- `@amazon_search`
- `@reddit_subreddit`

**For details, see [Search Macros](#3.4)**

**Sources:** [server.js:8](), [README.md:51]()

---

## Summary

The core architectural concepts of camofox-browser are:

| Concept | Key Implementation | Purpose |
|---------|-------------------|---------|
| **Browser Hierarchy** | 4-tier: Browser → Session → Group → Tab | Multi-tenant isolation and organization |
| **Session Isolation** | `userId` → `BrowserContext` | Separate cookies/storage per user |
| **Tab Groups** | `sessionKey` → `TabGroup` | Organize tabs by conversation/task |
| **Element Refs** | `e1`, `e2`, `e3` identifiers | Token-efficient element targeting |
| **Search Macros** | Predefined URL templates | Simplify common platform searches |

**Sources:** [server.js:1-136](), [README.md:32-61]()

---

# Page: Browser Sessions & User Isolation

# Browser Sessions & User Isolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/config.js](lib/config.js)
- [server.js](server.js)

</details>



This document explains how camofox-browser isolates browsing state between different users through browser sessions. Each `userId` receives a dedicated `BrowserContext` with separate cookies, local storage, and session data, enabling secure multi-tenant browser automation.

For information about organizing tabs within a session, see [Tab Groups & Management](3.2). For details on the anti-detection capabilities that apply to all sessions, see [Camoufox Engine](6.1).

---

## Overview

Browser sessions in camofox-browser provide **user-level isolation** through Playwright's `BrowserContext` API. Each unique `userId` parameter gets a dedicated context with isolated browsing state, allowing multiple agents or users to browse simultaneously without interfering with each other's cookies, authentication, or storage.

**Key Concepts:**
- **Session** = `userId` → `BrowserContext` mapping with associated tab groups. [server.js:415-419]()
- **Isolation** = Complete separation of cookies, localStorage, sessionStorage, and cache. [server.js:464-475]()
- **Lifecycle** = Automatic creation on first access, timeout after a configurable period (default 10 minutes). [lib/config.js:66-66](), [server.js:2076-2086]()
- **Cleanup** = Background task removes expired sessions and associated resources. [server.js:2076-2086]()

**Sources:** [server.js:415-419](), [lib/config.js:66-66](), [server.js:464-475]()

---

## Session Data Structure

The server maintains an in-memory `Map` named `sessions` that stores all active state:

```javascript
// sessions: Map<userId, SessionData>
// SessionData = { context, tabs, tabGroups, lastAccess, downloads }
```

### Session Hierarchy Diagram

```mermaid
graph TB
    sessionsMap["sessions: Map&lt;userId, SessionData&gt;"]
    
    subgraph "SessionData Structure"
        context["context: BrowserContext<br/>(Playwright API)"]
        tabGroups["tabGroups: Map&lt;sessionKey, Set&lt;tabId&gt;&gt;"]
        tabs["tabs: Map&lt;tabId, TabState&gt;"]
        lastAccess["lastAccess: number<br/>(timestamp in ms)"]
    end
    
    subgraph "BrowserContext Contents"
        cookies["Isolated Cookies"]
        localStorage["Isolated localStorage"]
        sessionStorage["Isolated sessionStorage"]
        cache["Isolated HTTP Cache"]
    end
    
    subgraph "TabState Contents"
        page["page: Page (Playwright)"]
        refs["refs: Map&lt;refId, ElementHandle&gt;"]
        lastAccessTab["lastAccess: number"]
    end
    
    sessionsMap --> context
    sessionsMap --> tabGroups
    sessionsMap --> tabs
    sessionsMap --> lastAccess
    
    context --> cookies
    context --> localStorage
    context --> sessionStorage
    context --> cache
    
    tabs --> TabState
```

**Sources:** [server.js:415-419](), [server.js:421-435]()

---

## Session Creation

Sessions are created **lazily** when first accessed through the `getSession(userId)` function. The server does not pre-create sessions; instead, they are initialized on-demand when an API endpoint receives a `userId` parameter. [server.js:443-450]()

### Session Creation Process

```mermaid
sequenceDiagram
    participant API as "API Endpoint"
    participant getSession as "getSession(userId)"
    participant ensureBrowser as "ensureBrowser()"
    participant Browser as "Camoufox Browser"
    participant SessionsMap as "sessions Map"
    
    API->>getSession: userId="agent1"
    getSession->>SessionsMap: sessions.get("agent1")
    
    alt Session Not Found
        getSession->>ensureBrowser: Ensure browser running
        ensureBrowser->>Browser: Launch via firefox.launch()
        Browser-->>ensureBrowser: Browser instance
        getSession->>Browser: newContext(launchOptions)
        Browser-->>getSession: BrowserContext
        getSession->>SessionsMap: Store new SessionData
        Note over SessionsMap: { context, tabs: Map, tabGroups: Map, lastAccess }
    else Session Exists
        getSession->>SessionsMap: Update lastAccess
    end
    
    getSession-->>API: SessionData
```

**Sources:** [server.js:443-480](), [server.js:370-395]()

### BrowserContext Configuration

Each new `BrowserContext` is configured with settings derived from `camoufox-js` and local overrides. [server.js:464-475]()

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `viewport` | `launchOptions` | Anti-detection screen geometry |
| `proxy` | `lib/proxy.js` | IP rotation and geo-location spoofing |
| `userAgent` | `camoufox-js` | Randomized browser fingerprinting |
| `storageState` | Optional (API) | Import cookies/localStorage from JSON |

**Sources:** [server.js:464-475](), [lib/proxy.js:10-25]()

---

## Isolation Mechanism

Each `BrowserContext` provides complete isolation from other contexts. This is enforced at the browser engine level by Camoufox (Firefox).

### Isolated State Components

```mermaid
graph LR
    subgraph "userId: agent1"
        ctx1["BrowserContext (agent1)"]
        cookies1["Cookies (agent1)"]
        storage1["localStorage (agent1)"]
    end
    
    subgraph "userId: agent2"
        ctx2["BrowserContext (agent2)"]
        cookies2["Cookies (agent2)"]
        storage2["localStorage (agent2)"]
    end
    
    subgraph "Shared Resources"
        browser["Single Firefox Process<br/>(server.js browser)"]
    end
    
    ctx1 --> cookies1
    ctx1 --> storage1
    
    ctx2 --> cookies2
    ctx2 --> storage2
    
    ctx1 -.uses.-> browser
    ctx2 -.uses.-> browser
```

**Isolation Guarantees:**
1. **Cookies**: Each context maintains separate cookie jars. [server.js:1894-1915]()
2. **Storage APIs**: `localStorage` and `sessionStorage` are context-specific. [server.js:1920-1935]()
3. **Network Cache**: HTTP cache is context-specific. [server.js:464-475]()

**Sources:** [server.js:464-475](), [server.js:1894-1915]()

---

## Session Lifecycle

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> NotCreated: Initial state
    NotCreated --> Active: API call with userId<br/>getSession()
    Active --> Active: Any API call<br/>(updates lastAccess)
    Active --> Idle: No activity
    Idle --> Expired: SESSION_TIMEOUT_MS reached
    Expired --> Cleanup: sessionReaper task
    Cleanup --> [*]: context.close()
    Active --> ManualClose: DELETE /sessions/:userId
    ManualClose --> [*]
```

**Sources:** [server.js:2076-2086](), [server.js:1874-1888]()

### Session Activity Tracking

The `lastAccess` timestamp is updated on **every** API call that invokes `getSession(userId)`. [server.js:452-452]()

```javascript
// Inside getSession(userId)
session.lastAccess = Date.now();
```

### Automatic Cleanup (`sessionReaper`)

A background interval task runs every **60 seconds** to remove expired sessions based on the `SESSION_TIMEOUT_MS` configuration. [server.js:2076-2086]()

```javascript
// server.js:2076
const sessionReaper = setInterval(async () => {
  const now = Date.now();
  for (const [userId, session] of sessions.entries()) {
    if (now - session.lastAccess > CONFIG.sessionTimeoutMs) {
      // Close context and cleanup
      await session.context.close().catch(() => {});
      sessions.delete(userId);
    }
  }
}, 60_000);
```

**Default Timeout:** `600,000ms` (10 minutes), configurable via `SESSION_TIMEOUT_MS`. [lib/config.js:66-66]()

**Sources:** [server.js:2076-2086](), [lib/config.js:66-66]()

---

## Session Management API

### Deleting a Session
**Endpoint:** `DELETE /sessions/:userId`  
Immediately terminates the `BrowserContext` and deletes all associated tabs and state for that user. [server.js:1874-1888]()

### Importing/Exporting State
- **Import Cookies**: `POST /sessions/:userId/cookies` allows injecting a Netscape or JSON cookie array into the user's isolated jar. [server.js:1894-1915]()
- **Get Storage State**: `GET /sessions/:userId/storage_state` returns the full serialized cookies and localStorage for the session. [server.js:1920-1935]()

**Sources:** [server.js:1874-1888](), [server.js:1894-1915](), [server.js:1920-1935]()

---

## Code Entity Reference

| Entity | Type | File | Description |
| :--- | :--- | :--- | :--- |
| `sessions` | `Map` | [server.js:415]() | The primary registry for user isolation. |
| `getSession` | `Function` | [server.js:443]() | Retrieves or initializes a `BrowserContext` for a `userId`. |
| `normalizeUserId` | `Function` | [server.js:438]() | Ensures `userId` is a string to prevent Map key mismatches. |
| `SESSION_TIMEOUT_MS` | `Constant` | [lib/config.js:66]() | Duration of inactivity before a session is reaped. |
| `sessionReaper` | `Interval` | [server.js:2076]() | Background process for context cleanup. |

**Sources:** [server.js:415-443](), [lib/config.js:66-66](), [server.js:2076-2086]()

---

# Page: Tab Groups & Management

# Tab Groups & Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openapi.json](openapi.json)
- [server.js](server.js)
- [tests/e2e/viewport.test.js](tests/e2e/viewport.test.js)
- [tests/unit/viewport.test.js](tests/unit/viewport.test.js)

</details>



## Purpose & Scope

This page documents the tab group system in camofox-browser, which provides a two-tier organization model for browser tabs: user sessions contain multiple tab groups, and each tab group contains multiple tabs. Tab groups (identified by `sessionKey` or the legacy `listItemId`) enable organizing tabs by conversation, task, or other logical units within a single user's browsing session.

For information about the user session layer (BrowserContext isolation), see [Browser Sessions & User Isolation](#3.1). For details about element references and tab state, see [Element References (Refs)](#3.3).

---

## Tab Organization Hierarchy

Tab groups provide the middle tier in camofox-browser's three-level isolation hierarchy:

```mermaid
graph TB
    Browser["Browser Process<br/>(Single Camoufox instance)"]
    
    subgraph User1["User Session: userId='agent1'<br/>BrowserContext"]
        Group1A["Tab Group: sessionKey='conv1'<br/>Map&lt;tabId, TabState&gt;"]
        Group1B["Tab Group: sessionKey='task1'<br/>Map&lt;tabId, TabState&gt;"]
    end
    
    subgraph User2["User Session: userId='agent2'<br/>BrowserContext"]
        Group2A["Tab Group: sessionKey='search'<br/>Map&lt;tabId, TabState&gt;"]
    end
    
    subgraph Group1A_Tabs["Tabs in conv1"]
        Tab1["Tab: tabId='uuid-1'<br/>page, refs, visitedUrls"]
        Tab2["Tab: tabId='uuid-2'<br/>page, refs, visitedUrls"]
    end
    
    Browser --> User1
    Browser --> User2
    User1 --> Group1A
    User1 --> Group1B
    User2 --> Group2A
    Group1A --> Tab1
    Group1A --> Tab2
```

**Hierarchy levels:**
1. **Browser Process** - Single Camoufox instance per server
2. **User Session** (`userId`) - Isolated `BrowserContext` with separate cookies/storage
3. **Tab Group** (`sessionKey`) - Logical grouping of related tabs
4. **Individual Tab** (`tabId`) - Single page with element refs and state

Sources: [server.js:45-51](), [server.js:560-562]()

---

## Data Structures

### Sessions Map

The server maintains a global `sessions` Map that stores all active user sessions:

```javascript
// userId (string) -> Session object
const sessions = new Map();
```

**Session Object Structure:**
```javascript
{
  context: BrowserContext,           // Playwright BrowserContext
  tabGroups: Map<sessionKey, Map>,   // sessionKey -> Tab group Map
  lastAccess: number                 // Timestamp for 30min timeout
}
```

**Tab Group Structure (inner Map):**
```javascript
Map<tabId, TabState>
// Where TabState = { page, refs, visitedUrls, toolCalls }
```

Sources: [server.js:45-51](), [server.js:560-562]()

---

## Core Functions

### Session and Group Retrieval

```mermaid
graph LR
    getSession["getSession(userId)"]
    sessions["sessions Map"]
    newContext["newContext()"]
    session["Session object"]
    
    getTabGroup["getTabGroup(session, sessionKey)"]
    tabGroups["session.tabGroups"]
    newMap["new Map()"]
    group["Tab Group Map"]
    
    getSession --> sessions
    sessions -->|miss| newContext
    sessions -->|hit| session
    newContext --> session
    
    getTabGroup --> tabGroups
    tabGroups -->|miss| newMap
    tabGroups -->|hit| group
    newMap --> group
```

**Function: `getSession(userId)`**
- Normalizes `userId` to string [server.js:560-562]().
- Returns existing session or creates new `BrowserContext` [server.js:564-604]().
- Updates `lastAccess` timestamp for 30-minute timeout tracking [server.js:565]().
- Configures viewport, locale, and anti-detection settings via `launchOptions`.

**Function: `getTabGroup(session, listItemId)`**
- Returns existing tab group Map or creates new empty Map [server.js:606-613]().
- Auto-creates groups on first tab creation.
- Groups are identified by `sessionKey` (preferred) or `listItemId` (legacy).

**Function: `findTab(session, tabId)`**
- Searches across all tab groups in a session [server.js:615-623]().
- Returns `{ tabState, listItemId, group }` or `null`.
- Used by most API endpoints to locate tabs.

Sources: [server.js:560-623]()

---

## Tab Group Lifecycle

### Creating Tabs in Groups

```mermaid
sequenceDiagram
    participant Client
    participant POST_tabs as "POST /tabs"
    participant getSession as "getSession(userId)"
    participant getTabGroup as "getTabGroup(session, sessionKey)"
    participant newPage as "session.context.newPage()"
    
    Client->>POST_tabs: {userId, sessionKey, url}
    POST_tabs->>getSession: userId
    getSession-->>POST_tabs: session
    POST_tabs->>getTabGroup: session, sessionKey
    getTabGroup-->>POST_tabs: group Map
    POST_tabs->>newPage: 
    newPage-->>POST_tabs: page
    POST_tabs->>POST_tabs: Create TabState {page, refs, visitedUrls}
    POST_tabs->>POST_tabs: group.set(tabId, tabState)
    POST_tabs-->>Client: {tabId, url}
```

**Tab Creation Flow** [server.js:931-972]():

1. Accept `sessionKey` (preferred) or `listItemId` (legacy) parameter.
2. Validate `userId` and `sessionKey` are provided.
3. Get or create session via `getSession(userId)`.
4. Get or create tab group via `getTabGroup(session, sessionKey)`.
5. Create new page: `session.context.newPage()`.
6. Generate UUID for `tabId`.
7. Create `TabState` object with empty refs/visitedUrls.
8. Store in group: `group.set(tabId, tabState)`.
9. Navigate to URL if provided.
10. Return `{ tabId, url }`.

**TabState Initialization** [server.js:625-632]():
```javascript
{
  page: Page,                    // Playwright Page object
  refs: new Map(),               // Element refs (e1, e2, e3...)
  visitedUrls: new Set(),        // History of navigated URLs
  toolCalls: 0                   // Operation counter
}
```

Sources: [server.js:931-972](), [server.js:625-632]()

---

## Tab State Management

Each tab maintains state that tracks user interactions and element references:

| Field | Type | Purpose |
|-------|------|---------|
| `page` | Playwright Page | Browser page object for automation |
| `refs` | Map<string, RefInfo> | Element references (e1→{role, name, nth}) |
| `visitedUrls` | Set<string> | History of all navigated URLs |
| `toolCalls` | number | Count of operations performed on tab |

**Ref Management:**
- Refs are regenerated on every navigation or snapshot call [server.js:1014]().
- Refs are cleared on `StaleRefsError` to force a refresh [server.js:191-198]().
- Refs are built from ARIA snapshots [server.js:155-165]().

**URL Tracking:**
- Initial URL added on tab creation [server.js:963]().
- URLs added after navigation [server.js:1013]().
- URLs added after clicks that cause navigation [server.js:1257]().

**Tool Call Counter:**
- Incremented on every API operation like navigate [server.js:1001](), click [server.js:1169](), or snapshot [server.js:1484]().
- Used for usage tracking and debugging.
- Exposed via `/tabs/:id/stats` endpoint [server.js:1608]().

Sources: [server.js:625-632](), [server.js:1608-1629]()

---

## Tab Group Operations

### Listing Tabs

**Endpoint:** `GET /tabs?userId=X` [server.js:1738-1765]()

Returns all tabs across all groups for a given user:

```javascript
{
  "running": true,
  "tabs": [
    {
      "targetId": "uuid-1",
      "tabId": "uuid-1",
      "url": "https://example.com",
      "title": "Example Domain",
      "listItemId": "conv1"
    }
  ]
}
```

**Implementation:**
- Iterates through all `session.tabGroups` entries [server.js:1748-1757]().
- Collects tab metadata including `listItemId` (sessionKey).
- Returns empty array if session doesn't exist.

---

### Closing Individual Tabs

**Endpoint:** `DELETE /tabs/:id` [server.js:1632-1650]()

```mermaid
graph TD
    DELETE["DELETE /tabs/:id<br/>{userId}"]
    findTab["findTab(session, tabId)"]
    close["page.close()"]
    deleteTab["group.delete(tabId)"]
    checkEmpty{"group.size === 0?"}
    deleteGroup["tabGroups.delete(sessionKey)"]
    
    DELETE --> findTab
    findTab -->|found| close
    close --> deleteTab
    deleteTab --> checkEmpty
    checkEmpty -->|yes| deleteGroup
    checkEmpty -->|no| End["Return {ok: true}"]
    deleteGroup --> End
```

**Cleanup Logic:**
1. Close the Playwright page [server.js:1638]().
2. Remove tab from group Map [server.js:1639]().
3. If group is now empty, remove group from session [server.js:1640-1642]().
4. This prevents accumulation of empty group Maps.

Sources: [server.js:1632-1650]()

---

### Closing Tab Groups

**Endpoint:** `DELETE /tabs/group/:groupId` [server.js:1653-1670]()

Closes all tabs within a specific group (sessionKey):

```javascript
// Request body
{
  "userId": "agent1"
}

// Path parameter
groupId = "conv1"  // The sessionKey/listItemId
```

**Implementation:**
1. Retrieve group Map: `session.tabGroups.get(groupId)` [server.js:1657]().
2. Iterate through all tabs in group and close each page [server.js:1659-1661]().
3. Delete entire group from session: `session.tabGroups.delete(groupId)` [server.js:1662]().

Sources: [server.js:1653-1670]()

---

### Closing Sessions

**Endpoint:** `DELETE /sessions/:userId` [server.js:1673-1687]()

Closes all tab groups and tabs for a user:

1. Close BrowserContext: `session.context.close()` [server.js:1678]().
2. Remove from sessions Map: `sessions.delete(userId)` [server.js:1679]().
3. All tabs and groups are automatically closed via context closure.

**Automatic Session Cleanup:**
- Sessions timeout after 30 minutes of inactivity.
- Cleanup interval (`SessionReaper`) runs every 60 seconds [server.js:1690-1699]().
- Checks `session.lastAccess` timestamp against `SESSION_TIMEOUT_MS` [server.js:1693]().

Sources: [server.js:1673-1699]()

---

## Tab Statistics

**Endpoint:** `GET /tabs/:id/stats?userId=X` [server.js:1608-1629]()

Returns detailed statistics for a tab:

```javascript
{
  "tabId": "uuid-1",
  "sessionKey": "conv1",
  "listItemId": "conv1",
  "url": "https://example.com",
  "visitedUrls": ["https://example.com"],
  "toolCalls": 5,
  "refsCount": 42
}
```

Sources: [server.js:1608-1629]()

---

## Implementation Walkthrough

### Tab Group Storage Pattern

```mermaid
graph TB
    sessions["sessions: Map&lt;userId, Session&gt;"]
    session["Session {<br/>context: BrowserContext,<br/>tabGroups: Map,<br/>lastAccess: timestamp<br/>}"]
    tabGroups["tabGroups: Map&lt;sessionKey, Group&gt;"]
    group["Group: Map&lt;tabId, TabState&gt;"]
    tabState["TabState {<br/>page: Page,<br/>refs: Map,<br/>visitedUrls: Set,<br/>toolCalls: number<br/>}"]
    
    sessions --> session
    session --> tabGroups
    tabGroups --> group
    group --> tabState
```

**Lookup Path for Tab Operations:**
1. Normalize `userId` to string [server.js:560-562]().
2. Get session: `sessions.get(normalizedUserId)` [server.js:564]().
3. Find tab: `findTab(session, tabId)` iterates through `session.tabGroups` [server.js:615-623]().

Sources: [server.js:560-623]()

---

### Backward Compatibility

The system accepts both `sessionKey` (current) and `listItemId` (legacy) parameters:

**In POST /tabs** [server.js:933-935]():
```javascript
const { userId, sessionKey, listItemId, url } = req.body;
const resolvedSessionKey = sessionKey || listItemId;
```

**In GET /tabs/:id/stats** [server.js:1618-1619]():
```javascript
res.json({
  sessionKey: listItemId,
  listItemId,
  // ...
});
```

Sources: [server.js:933-935](), [server.js:1618-1619]()

---

## Testing

The E2E test suite validates tab group behavior:

**Test Coverage** (See `tests/e2e/tabLifecycle.test.js`):
- Creating multiple tabs in the same group.
- Closing individual tabs while preserving others.
- Closing entire tab groups.
- Session expiration and cleanup logic.

The `viewport` tests also verify that tab-specific state (like dimensions) persists correctly within the group [tests/e2e/viewport.test.js:14-27]().

Sources: [tests/e2e/viewport.test.js:14-27](), [server.js:1690-1699]()

---

# Page: Element References (Refs)

# Element References (Refs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/snapshot.js](lib/snapshot.js)
- [server.js](server.js)
- [tests/e2e/snapshot-truncation.test.js](tests/e2e/snapshot-truncation.test.js)
- [tests/unit/snapshot.test.js](tests/unit/snapshot.test.js)

</details>



Element references (refs) are stable identifiers (`e1`, `e2`, `e3`, etc.) that allow AI agents to reliably target interactive elements on web pages without fragile CSS selectors or XPath queries. Refs are derived from the page's ARIA accessibility tree and automatically annotated in snapshot responses.

This page covers the ref system's data structures, generation algorithm, lifecycle, and usage patterns.

---

## Overview

The ref system solves a fundamental problem in browser automation: **how to give an agent stable, human-readable identifiers for page elements that survive minor DOM changes**. Traditional approaches using CSS selectors (`button.submit-btn`) or XPath (`//div[3]/button[2]`) are brittle and break when developers change class names or DOM structure.

Refs leverage the ARIA accessibility tree, which provides:
- **Semantic roles** (`button`, `link`, `textbox`, etc.)
- **Accessible names** (visible text or aria-label)
- **Hierarchical structure** independent of DOM implementation

Each ref maps to a triple of `{role, name, nth}` where `nth` disambiguates duplicate role+name combinations.

**Sources:** [server.js:155-164](), [server.js:171-178]()

---

## Ref Data Structure

### TabState.refs Map

Refs are stored in the `tab` object (of type `TabState`) for each tab. When a snapshot is taken, the system populates a `Map` where the key is the ref string and the value contains the semantic metadata.

**The refs Map structure:**
- **Key:** String ref ID (`"e1"`, `"e2"`, `"e3"`, ...)
- **Value:** Object with three properties:
  - `role` (string): ARIA role in lowercase (`"button"`, `"link"`, `"textbox"`)
  - `name` (string): Accessible name, empty string if none
  - `nth` (number): Zero-based index among elements with same role+name

**Example refs Map:**
```javascript
Map {
  "e1" => { role: "button", name: "Submit", nth: 0 },
  "e2" => { role: "button", name: "Submit", nth: 1 },
  "e3" => { role: "link", name: "Learn more", nth: 0 },
  "e4" => { role: "textbox", name: "Search", nth: 0 }
}
```

**Sources:** [server.js:336-348](), [server.js:1255-1260]()

---

## Ref Lifecycle

The following diagram illustrates how the `refs` map within a tab's state transitions through different operations.

**Ref Lifecycle and State Transitions**

```mermaid
stateDiagram-v2
    [*] --> Empty: "Tab created (POST /tabs)"
    Empty --> Building: "Snapshot requested"
    Building --> Ready: "buildRefs() completes"
    Ready --> Building: "Navigation occurs (POST /navigate)"
    Ready --> Building: "Interaction (POST /click)"
    Ready --> Invalid: "Tab closed (DELETE /tabs/:id)"
    Invalid --> [*]
    
    note right of Building
        buildRefs() runs:
        1. Wait for page ready
        2. Get ARIA snapshot
        3. Parse interactive elements
        4. Assign ref IDs (e1, e2...)
    end note
    
    note right of Ready
        Refs available for:
        - click operations
        - type operations
        - scroll operations
    end note
```

### When Refs Are Regenerated

Refs are rebuilt or cleared in these scenarios:

1. **After navigation** - [server.js:847-850]()
   The `refs` map is reset and rebuilt following a successful `page.goto()`.
2. **During snapshot request** - [server.js:1255-1260]()
   The `GET /tabs/:id/snapshot` endpoint triggers `buildRefs` to ensure the agent has the latest identifiers.
3. **After interaction** - [server.js:1063-1065]()
   After a `click` operation, the system waits for the page to settle and regenerates refs to account for DOM changes or navigations.
4. **Browser history actions** - [server.js:1425](), [server.js:1455](), [server.js:1485]()
   `back`, `forward`, and `refresh` all trigger a ref rebuild.

**Important:** Refs become stale after any navigation. If a `StaleRefsError` is thrown, the agent must call `/snapshot` again to get fresh refs. [server.js:171-178]()

**Sources:** [server.js:847-850](), [server.js:1063-1065](), [server.js:1255-1260]()

---

## Ref Generation Algorithm (buildRefs)

### High-Level Flow

The `buildRefs` function is the core engine that translates a raw ARIA snapshot into the structured `refs` map.

```mermaid
flowchart TD
    Start["buildRefs(page)"] --> WaitReady["waitForPageReady()<br/>(Network idle & Hydration)"]
    WaitReady --> GetAria["page.ariaSnapshot()<br/>(ARIA tree as YAML)"]
    GetAria --> InitVars["Initialize:<br/>refs = Map()<br/>refCounter = 1<br/>seenCounts = Map()"]
    InitVars --> ParseLoop["For each line in YAML"]
    
    ParseLoop --> Match["Match pattern:<br/>- role &quot;name&quot;"]
    Match -->|No match| ParseLoop
    Match -->|Match found| CheckRole["Is role interactive?<br/>(button, link, textbox, etc.)"]
    
    CheckRole -->|No| ParseLoop
    CheckRole -->|Yes| CheckCombobox["role === 'combobox'?"]
    CheckCombobox -->|Yes| ParseLoop
    CheckCombobox -->|No| CheckSkip["Name matches skip pattern?<br/>(date, calendar, picker)"]
    
    CheckSkip -->|Yes| ParseLoop
    CheckSkip -->|No| GetNth["key = role:name<br/>nth = seenCounts.get(key) || 0<br/>seenCounts.set(key, nth + 1)"]
    
    GetNth --> CreateRef["refId = 'e' + refCounter++<br/>refs.set(refId, {role, name, nth})"]
    CreateRef --> CheckLimit["refCounter > 500?"]
    
    CheckLimit -->|Yes| ReturnRefs["return refs"]
    CheckLimit -->|No| ParseLoop
    ParseLoop -->|Done| ReturnRefs
    
    ReturnRefs --> End["Return Map<refId, {role, name, nth}>"]
```

### Implementation Details

#### Interactive Roles Filter
The algorithm only creates refs for elements with specific ARIA roles to keep the snapshot clean for AI agents.

```javascript
const INTERACTIVE_ROLES = [
  'button', 'link', 'textbox', 'checkbox', 'radio',
  'menuitem', 'tab', 'searchbox', 'slider', 'spinbutton', 'switch'
];
```
**Excluded:** `combobox` is excluded to prevent agents from accidentally opening complex widgets like date pickers that can trap the browser focus. [server.js:155-159]()

#### Skip Patterns
Elements matching these regex patterns are ignored to avoid fragile calendar or picker widgets:
```javascript
const SKIP_PATTERNS = [
  /date/i, /calendar/i, /picker/i, /datepicker/i
];
```
**Sources:** [server.js:162-164]()

#### Nth Disambiguation
When multiple elements share the same `role:name` combination, the `nth` counter disambiguates them. For example, if there are two "Submit" buttons, they become `{role: "button", name: "Submit", nth: 0}` and `{role: "button", name: "Submit", nth: 1}`. [server.js:705-725]()

#### Max Snapshot Nodes
Ref generation stops after 500 elements to prevent performance degradation and token overflow in AI models. [server.js:685]()

---

## Converting Refs to Locators (refToLocator)

The `refToLocator` function converts a ref ID back into a Playwright `Locator` for interaction.

```mermaid
flowchart LR
    Input["ref: 'e1'<br/>refs Map"] --> Lookup["refs.get('e1')<br/>→ {role, name, nth}"]
    Lookup --> GetByRole["page.getByRole(role, {name})"]
    GetByRole --> ApplyNth["locator.nth(nth)"]
    ApplyNth --> Output["Playwright Locator<br/>(ready for click/type)"]
```

### Implementation
The function uses Playwright's `getByRole` and `nth` to target the exact element stored in the map.

```javascript
function refToLocator(page, ref, refs) {
  const info = refs.get(ref);
  if (!info) return null;
  const { role, name, nth } = info;
  let locator = page.getByRole(role, name ? { name } : undefined);
  return locator.nth(nth);
}
```
**Sources:** [server.js:743-754]()

---

## Snapshot Windowing and Refs

Large pages can generate snapshots exceeding the token limits of AI models. The system uses a windowing algorithm to truncate content while preserving critical navigation refs.

### Windowing Logic
The `windowSnapshot` function in `lib/snapshot.js` manages this process:
1. **Budget:** Limits snapshots to ~80,000 characters. [lib/snapshot.js:6]()
2. **Tail Preservation:** Always keeps the last 5,000 characters of the YAML. This ensures that pagination links (which usually appear at the bottom) are always available as refs. [lib/snapshot.js:7]()
3. **Offset:** Allows the agent to request specific "chunks" of the page by providing an `offset` parameter. [lib/snapshot.js:15-39]()

**Sources:** [lib/snapshot.js:1-41](), [tests/unit/snapshot.test.js:36-50]()

### Ref Annotation in Snapshots
When the snapshot is returned to the agent, the YAML is annotated with the ref IDs in brackets.

**Before Annotation:**
```yaml
- link "Next Page"
```

**After Annotation:**
```yaml
- link "Next Page" [e42]
```

This is performed by matching the parsed ARIA lines against the generated `refs` map. [server.js:1262-1310]()

---

## Error Handling: StaleRefsError

If an agent attempts to use a ref that no longer exists in the current tab state, the system throws a `StaleRefsError`. This typically happens if the page navigated or refreshed since the last snapshot.

- **Status Code:** 422 Unprocessable Entity [server.js:189-191]()
- **Message:** "Unknown ref: eX (valid refs: e1-eY). Refs reset after navigation - call snapshot first." [server.js:171-178]()

**Sources:** [server.js:171-178](), [server.js:1052-1057]()

---

## Summary of Key Entities

| Code Entity | File | Role |
| :--- | :--- | :--- |
| `buildRefs` | [server.js:675]() | Generates the `Map` of refs from a page. |
| `refToLocator` | [server.js:743]() | Converts a ref string (e.g., "e1") into a Playwright Locator. |
| `windowSnapshot` | [lib/snapshot.js:15]() | Truncates large snapshots while preserving navigation refs at the tail. |
| `StaleRefsError` | [server.js:171]() | Custom error for invalid or expired element references. |
| `INTERACTIVE_ROLES` | [server.js:155]() | List of ARIA roles eligible for ref assignment. |

**Sources:** [server.js:155-178](), [server.js:675-754](), [lib/snapshot.js:15-41]()

---

# Page: Search Macros

# Search Macros

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/macros.js](lib/macros.js)
- [plugin.ts](plugin.ts)
- [tests/unit/macros.test.js](tests/unit/macros.test.js)

</details>



This document describes the search macro system in camofox-browser: predefined shortcuts for platform-specific search URLs. Search macros allow AI agents to navigate to common search platforms (Google, YouTube, Amazon, etc.) without constructing URL query parameters manually.

For general navigation concepts including URL-based navigation, see [Navigation Endpoints](#4.3). For the browser session architecture that search macros operate within, see [Browser Sessions & User Isolation](#3.1).

## Overview

Search macros are named shortcuts prefixed with `@` that expand to platform-specific search URLs. Instead of constructing `https://www.google.com/search?q=best+coffee+beans`, agents can use `@google_search` with query `"best coffee beans"`. The system handles URL encoding and platform-specific query parameter formatting.

The macro system is implemented in [lib/macros.js:1-31]() and validated through unit tests in [tests/unit/macros.test.js:1-130]().

**Sources:** [lib/macros.js:1-31](), [tests/unit/macros.test.js:1-130]()

## Supported Macros

The system provides 14 predefined search macros covering major platforms and specialized Reddit endpoints:

| Macro Name | Platform | URL Template | Common Use Cases |
|------------|----------|--------------|------------------|
| `@google_search` | Google | `google.com/search?q=` | General web search, research |
| `@youtube_search` | YouTube | `youtube.com/results?search_query=` | Video content discovery |
| `@amazon_search` | Amazon | `amazon.com/s?k=` | Product search, shopping |
| `@reddit_search` | Reddit | `reddit.com/search.json?q=` | Community discussions (JSON) |
| `@reddit_subreddit` | Reddit | `reddit.com/r/{query}.json` | Specific subreddit feed |
| `@wikipedia_search` | Wikipedia | `en.wikipedia.org/wiki/Special:Search?search=` | Encyclopedia lookup |
| `@twitter_search` | Twitter/X | `twitter.com/search?q=` | Social media search |
| `@yelp_search` | Yelp | `yelp.com/search?find_desc=` | Local business reviews |
| `@spotify_search` | Spotify | `open.spotify.com/search/` | Music search |
| `@netflix_search` | Netflix | `netflix.com/search?q=` | Streaming content |
| `@linkedin_search` | LinkedIn | `linkedin.com/search/results/all/?keywords=` | Professional networking |
| `@instagram_search` | Instagram | `instagram.com/explore/tags/` | Image/hashtag search |
| `@tiktok_search` | TikTok | `tiktok.com/search?q=` | Short-form video search |
| `@twitch_search` | Twitch | `twitch.tv/search?term=` | Live streaming search |

All macros automatically apply `encodeURIComponent()` to the query parameter, handling spaces and special characters.

**Sources:** [lib/macros.js:1-15](), [tests/unit/macros.test.js:5-22]()

## Usage in Navigation API

Search macros are used via the `POST /tabs/:id/navigate` endpoint with `macro` and `query` parameters.

### API Request Example
```bash
POST /tabs/:tabId/navigate
{
  "macro": "@google_search",
  "query": "best coffee beans"
}
```

This expands to navigation to `https://www.google.com/search?q=best%20coffee%20beans`.

### Plugin Integration
When using the OpenClaw plugin, the `camofox_navigate` tool accepts these parameters directly. The plugin's `execute` function maps these to the underlying REST API calls.

**Sources:** [plugin.ts:217-231](), [lib/macros.js:18-21]()

## Macro Expansion Flow

The following diagram shows how a macro request flows through the system to generate a final URL:

```mermaid
graph TB
    ClientRequest["Client Request<br/>POST /tabs/:id/navigate<br/>{macro: '@google_search', query: 'test'}"]
    NavigateEndpoint["Navigate Endpoint<br/>server.js"]
    MacroCheck["Macro Present?"]
    ExpandMacro["expandMacro(macro, query)<br/>lib/macros.js:18-21"]
    MacrosLookup["MACROS Object<br/>lib/macros.js:1-16"]
    URLEncoder["encodeURIComponent(query)"]
    FinalURL["Final URL<br/>'https://google.com/search?q=test'"]
    PageNavigate["page.goto(url)<br/>Playwright navigation"]
    ErrorUnknown["Error: 400 Bad Request"]
    
    ClientRequest --> NavigateEndpoint
    NavigateEndpoint --> MacroCheck
    MacroCheck -->|"Yes"| ExpandMacro
    MacroCheck -->|"No, and no url"| ErrorUnknown
    ExpandMacro --> MacrosLookup
    MacrosLookup --> URLEncoder
    URLEncoder --> FinalURL
    FinalURL --> PageNavigate
    
    ExpandMacro -."Unknown macro returns null".-> ErrorUnknown
```

**Diagram: Macro Expansion Flow from API Request to Browser Navigation**

**Sources:** [lib/macros.js:1-21](), [tests/unit/macros.test.js:116-120]()

## Implementation Details

### Core Functions

The macro system exposes three functions from [lib/macros.js]():

#### expandMacro(macro, query)
[lib/macros.js:18-21]()
Expands a macro name and query into a full URL. It retrieves the generator function from the `MACROS` object and executes it. Returns `null` if the macro name is not recognized.

#### getSupportedMacros()
[lib/macros.js:23-25]()
Returns an array of all supported macro keys (e.g., `['@google_search', ...]`). This is primarily used for validation in the test suite.

#### MACROS Object
[lib/macros.js:1-16]()
The internal lookup table mapping macro names to arrow functions.
- **Reddit Search**: Note that `@reddit_search` targets the `.json` endpoint for easier data extraction [lib/macros.js:5]().
- **Reddit Subreddit**: Targets `/r/{query}.json`, defaulting to `all` if no query is provided [lib/macros.js:6]().

**Sources:** [lib/macros.js:1-31](), [tests/unit/macros.test.js:44-47]()

## Code Structure Diagram

The following diagram maps macro system components to their code entities:

```mermaid
graph TB
    subgraph "lib/macros.js"
        MacrosObj["MACROS<br/>Object literal<br/>Line 1-16"]
        ExpandFunc["expandMacro(macro, query)<br/>Function<br/>Line 18-21"]
        GetSupportedFunc["getSupportedMacros()<br/>Function<br/>Line 23-25"]
    end
    
    subgraph "tests/unit/macros.test.js"
        UnitTests["describe('Macro URL Expansion')<br/>Line 3-129"]
        TestExpansion["test('@google_search expands')<br/>Line 24-27"]
        TestEncoding["test('special characters encoded')<br/>Line 94-103"]
    end
    
    subgraph "plugin.ts"
        ToolDef["camofox_navigate<br/>ToolDefinition"]
        ToolExec["execute()<br/>Line 228"]
    end
    
    ToolExec -.calls.-> ExpandFunc
    ExpandFunc --> MacrosObj
    GetSupportedFunc --> MacrosObj
    
    UnitTests -.validates.-> ExpandFunc
    UnitTests -.validates.-> MacrosObj
```

**Diagram: Code Entity Mapping for Search Macro System**

**Sources:** [lib/macros.js:1-31](), [tests/unit/macros.test.js:1-130](), [plugin.ts:217-231]()

## Error Handling & Edge Cases

### Unknown Macros
When an unknown macro string (e.g., `@fake_search`) is passed to `expandMacro`, it returns `null` [lib/macros.js:20](). The calling navigation logic is responsible for converting this into a `400 Bad Request` response.

### Empty or Null Queries
All macro functions use a fallback pattern `(query || '')` or similar to prevent `undefined` from appearing in the URL string [lib/macros.js:2-15]().
- `@google_search` with `null` becomes `https://www.google.com/search?q=` [tests/unit/macros.test.js:105-114]().
- `@reddit_subreddit` defaults to `all` if the query is empty [lib/macros.js:6]().

### URL Encoding
The system uses `encodeURIComponent` for all queries. This ensures that characters like `&`, `?`, and `+` (common in technical queries like "C++") do not break the URL structure [tests/unit/macros.test.js:94-103](). Unicode characters (e.g., "日本語") are also correctly percent-encoded [tests/unit/macros.test.js:122-128]().

**Sources:** [lib/macros.js:1-21](), [tests/unit/macros.test.js:94-128]()

## Adding New Macros

To add a new search macro:

1.  Open [lib/macros.js]().
2.  Add a new key-value pair to the `MACROS` object:
    ```javascript
    '@myplatform_search': (query) => `https://myplatform.com/search?find=${encodeURIComponent(query || '')}`,
    ```
3.  Add a corresponding unit test in [tests/unit/macros.test.js]() to verify expansion and encoding.

**Sources:** [lib/macros.js:1-16](), [tests/unit/macros.test.js:1-22]()

---

# Page: REST API Reference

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

# Page: API Overview

# API Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/auth.js](lib/auth.js)
- [openapi.json](openapi.json)
- [tests/e2e/viewport.test.js](tests/e2e/viewport.test.js)
- [tests/unit/accessKey.test.js](tests/unit/accessKey.test.js)
- [tests/unit/viewport.test.js](tests/unit/viewport.test.js)

</details>



This page documents the REST API conventions, request/response formats, endpoint organization, and authentication model for camofox-browser. For detailed documentation of specific endpoints, see the subsequent sections: [Tab Lifecycle Endpoints](), [Navigation Endpoints](), [Interaction Endpoints](), [Data Retrieval Endpoints](), and [Session Management Endpoints](). For OpenClaw plugin integration, see [Plugin Overview]().

## API Fundamentals

### Base URL and Port

The REST API server listens on port **9377** by default [openapi.json:19](). This port can be configured via the `CAMOFOX_PORT` environment variable.

```bash
# Default (port 9377)
curl http://localhost:9377/health

# Custom port
CAMOFOX_PORT=8080 npm start
curl http://localhost:8080/health
```

### Authentication Keys

The server supports three distinct environment variables for security [openapi.json:58-69]():

1.  **`CAMOFOX_ACCESS_KEY`**: A global "superkey". When set, it gates all routes (except `/health`, cookie imports, and `/stop`) [lib/auth.js:13-16](). It must be provided as a Bearer token in the `Authorization` header [lib/auth.js:124-128]().
2.  **`CAMOFOX_API_KEY`**: A per-route key for sensitive data operations like importing cookies or storage state [lib/auth.js:7-11]().
3.  **`CAMOFOX_ADMIN_KEY`**: Used specifically for administrative actions like the `/stop` endpoint [lib/auth.js:119]().

**Sources:** [openapi.json:17-22](), [openapi.json:58-69](), [lib/auth.js:1-17](), [lib/auth.js:109-131]()

### Request & Response Formats

All POST endpoints accept JSON request bodies. The API returns three response formats depending on the endpoint:

| Format | Content-Type | Endpoints | Example |
|--------|--------------|-----------|---------|
| **JSON** | `application/json` | Most endpoints | `{"ok": true, "url": "https://..."}` |
| **Binary (PNG)** | `image/png` | Screenshots | Raw PNG bytes |
| **Error JSON** | `application/json` | All errors | `{"error": "Tab not found"}` |

Standard success responses include an `ok: true` field. Snapshot responses include additional fields like `snapshot` (ARIA string) and `refsCount` [openapi.json:70-82]().

**Sources:** [openapi.json:70-82](), [openapi.json:166-187]()

## Authentication Model

The system implements a tiered authentication strategy defined in `lib/auth.js`.

### Security Logic Flow

```mermaid
graph TD
    subgraph "Auth Logic (lib/auth.js)"
        Start["Incoming Request"]
        AccessCheck{"CAMOFOX_ACCESS_KEY set?"}
        GlobalMW["accessKeyMiddleware()"]
        Exempt{"Is exempt route?<br/>(/health, /stop, cookie POST)"}
        ValidateAccess["Validate Bearer Token<br/>against ACCESS_KEY"]
        
        RouteMW["requireAuth()"]
        ValidateAPI["Validate Bearer Token<br/>against API_KEY or ACCESS_KEY"]
        
        Allow["Allow Request"]
        Deny["401/403 Reject"]
    end

    Start --> AccessCheck
    AccessCheck -- "Yes" --> GlobalMW
    AccessCheck -- "No" --> RouteMW
    
    GlobalMW --> Exempt
    Exempt -- "Yes" --> RouteMW
    Exempt -- "No" --> ValidateAccess
    
    ValidateAccess -- "Valid" --> RouteMW
    ValidateAccess -- "Invalid" --> Deny
    
    RouteMW --> ValidateAPI
    ValidateAPI -- "Valid" --> Allow
    ValidateAPI -- "Invalid" --> Deny
```

### Key Security Entities

| Entity Name | Code Identifier | Role |
|-------------|-----------------|------|
| **Global Gate** | `accessKeyMiddleware` | Enforces the `CAMOFOX_ACCESS_KEY` globally [lib/auth.js:109](). |
| **Per-Route Auth** | `requireAuth` | Enforces `CAMOFOX_API_KEY` on specific sensitive routes [lib/auth.js:57](). |
| **Superkey Logic** | `timingSafeCompare` | Used by `requireAuth` to also accept `ACCESS_KEY` for convenience [lib/auth.js:72-74](). |
| **Loopback Auth** | `isLoopbackAddress` | Allows local requests in non-production without keys [lib/auth.js:39-42](). |

**Sources:** [lib/auth.js:19-34](), [lib/auth.js:39-42](), [lib/auth.js:57-90](), [lib/auth.js:109-131](), [tests/unit/accessKey.test.js:43-120]()

## Endpoint Categories

The API organizes functionality into several tags as defined in the OpenAPI specification [openapi.json:23-56]().

### API Resource Map

```mermaid
graph LR
    subgraph "System & Browser"
        H["/health (GET)"]
        ST["/start (POST)"]
        SP["/stop (POST)"]
    end

    subgraph "Tabs & Navigation"
        T["/tabs (GET/POST)"]
        NAV["/tabs/{id}/navigate (POST)"]
        VIEW["/tabs/{id}/viewport (POST)"]
    end

    subgraph "Interaction & Content"
        CLK["/tabs/{id}/click (POST)"]
        SNP["/tabs/{id}/snapshot (GET)"]
        SCR["/tabs/{id}/screenshot (GET)"]
    end

    subgraph "Sessions"
        CK["/sessions/{userId}/cookies (POST)"]
        SS["/sessions/{userId}/storage_state (GET)"]
    end

    H --- CK
    T --- NAV
    NAV --- CLK
    CLK --- SNP
```

### Category Descriptions

| Category | Purpose | Key File / Code Entity |
|----------|---------|------------------------|
| **System** | Health, metrics, and server status [openapi.json:25](). | `/health` |
| **Tabs** | Create, list, and destroy browser tabs [openapi.json:29](). | `/tabs` |
| **Navigation** | Navigate to URLs or via search macros [openapi.json:33](). | `/tabs/:id/navigate` |
| **Interaction** | Click, type, scroll, and viewport control [openapi.json:37](). | `/tabs/:id/click`, `/tabs/:id/viewport` |
| **Content** | Snapshots, screenshots, and links [openapi.json:41](). | `/tabs/:id/snapshot` |
| **Sessions** | Per-user session state: cookies and teardown [openapi.json:45](). | `/sessions/:userId/cookies` |

**Sources:** [openapi.json:23-56](), [openapi.json:84-210](), [tests/unit/viewport.test.js:10-16]()

## Parameter Conventions

### Viewport Validation
Endpoints like `POST /tabs/:id/viewport` enforce strict numeric bounds for browser dimensions [tests/unit/viewport.test.js:10-16]():
*   **Minimum:** 100x100 px [tests/unit/viewport.test.js:51-53]().
*   **Maximum:** 4000x4000 px [tests/unit/viewport.test.js:55-57]().
*   **Types:** Must be finite numbers; strings or NaN are rejected [tests/unit/viewport.test.js:27-33]().

### Session Isolation
Every request relies on a `userId` to locate the appropriate `BrowserContext`. This ensures that cookies and local storage are isolated between different users/agents [openapi.json:105-106]().

**Sources:** [tests/unit/viewport.test.js:1-88](), [tests/e2e/viewport.test.js:1-77](), [openapi.json:97-107]()

---

# Page: Tab Lifecycle Endpoints

# Tab Lifecycle Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openapi.json](openapi.json)
- [server.js](server.js)
- [tests/e2e/viewport.test.js](tests/e2e/viewport.test.js)
- [tests/unit/viewport.test.js](tests/unit/viewport.test.js)

</details>



**Purpose & Scope**: This page documents the REST API endpoints that manage the creation, closure, and status inspection of browser tabs. These endpoints control the lifecycle of individual tabs and tab groups within user sessions. For navigating to URLs within existing tabs, see [Navigation Endpoints](). For interacting with page elements, see [Interaction Endpoints](). For session-level operations that affect all tabs for a user, see [Session Management Endpoints]().

## Tab Lifecycle State Machine

The following diagram illustrates the lifecycle of a tab from creation to destruction, including automatic expiration.

```mermaid
stateDiagram-v2
    [*] --> Created: POST /tabs
    Created --> Active: URL loaded
    Active --> Active: Operations (navigate, click, type)
    Active --> Closed: DELETE /tabs/:id
    Active --> Closed: DELETE /tabs/group/:groupId
    Active --> Closed: DELETE /sessions/:userId
    Active --> Expired: 30 min inactivity (SessionReaper)
    Closed --> [*]
    Expired --> [*]
    
    note right of Active
        Stats tracked in TabState:
        - toolCalls counter
        - visitedUrls Set
        - refs Map
    end note
```

**Sources**: [server.js:366-394](), [server.js:864-882](), [server.js:885-902](), [server.js:922-931]()

## Tab Hierarchy Context

Tabs exist within a three-tier isolation model managed by the server. This hierarchy ensures that AI agents can maintain separate browsing contexts (cookies, local storage) while grouping related tabs (e.g., for a specific sub-task).

```mermaid
graph TB
    Browser["browser (Camoufox instance)"]
    
    Browser --> Session1["userId: 'agent1'<br/>(BrowserContext)"]
    Browser --> Session2["userId: 'agent2'<br/>(BrowserContext)"]
    
    Session1 --> Group1["sessionKey: 'conv1'<br/>(Tab Group)"]
    Session1 --> Group2["sessionKey: 'task1'<br/>(Tab Group)"]
    
    Group1 --> Tab1["tabId: uuid-1<br/>TabState"]
    Group1 --> Tab2["tabId: uuid-2<br/>TabState"]
    
    Group2 --> Tab3["tabId: uuid-3<br/>TabState"]
    
    Tab1 --> State1["page: Page object<br/>refs: Map<br/>visitedUrls: Set<br/>toolCalls: number"]
    
    style Browser stroke-dasharray: 5 5
```

**Sources**: [server.js:93-112](), [server.js:114-121](), [server.js:133-140]()

## Endpoint Reference

### POST /tabs

Creates a new browser tab within a user's session and optionally navigates to an initial URL. Returns a unique `tabId` that must be used in subsequent operations on this tab.

**HTTP Request**
```
POST /tabs
Content-Type: application/json
```

**Request Body Parameters**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `userId` | string | Yes | User identifier for session isolation. |
| `sessionKey` | string | Yes | Tab group identifier. Groups related tabs. |
| `listItemId` | string | No | Legacy alias for `sessionKey`. |
| `url` | string | No | Initial URL. If omitted, opens `about:blank`. |

**Response Format**

```json
{
  "tabId": "550e8400-e29b-41d4-a716-446655440000",
  "url": "https://example.com"
}
```

**Implementation Details**

1.  **Session Retrieval**: Normalizes `userId` and retrieves or creates a `BrowserContext` [server.js:89-112]().
2.  **Tab Creation**: Spawns a new `Page` via Playwright and generates a UUID [server.js:378-379]().
3.  **State Initialization**: Creates a `TabState` object with empty `refs` and `visitedUrls` [server.js:133-140]().
4.  **Navigation**: If a `url` is provided, it performs a navigation with a 30-second timeout and updates the `visitedUrls` set [server.js:384-386]().

**Sources**: [server.js:366-394](), [openapi.json:284-361]()

---

### DELETE /tabs/:id

Closes an individual tab and releases associated resources.

**HTTP Request**
```
DELETE /tabs/:tabId
Content-Type: application/json
```

**Path Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `tabId` | string | UUID of the tab to close. |

**Request Body Parameters**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `userId` | string | Yes | User identifier. Must match the tab owner. |

**Implementation Details**

The endpoint calls `page.close()` on the Playwright object and removes the `TabState` from the group's internal map [server.js:870-871](). If the group becomes empty, the group itself is purged from the session [server.js:872-874]().

**Sources**: [server.js:864-882](), [openapi.json:521-579]()

---

### GET /tabs/:id/stats

Retrieves statistics and metadata about a tab without modifying its state.

**HTTP Request**
```
GET /tabs/:tabId/stats?userId=agent1
```

**Response Fields**

| Field | Type | Description |
|-------|------|-------------|
| `tabId` | string | The tab's unique identifier. |
| `url` | string | Current URL of the tab. |
| `visitedUrls` | string[] | Array of all URLs visited in this tab. |
| `toolCalls` | number | Count of operations performed (click, navigate, etc.). |
| `refsCount` | number | Number of element refs currently active. |

**Sources**: [server.js:840-861](), [openapi.json:451-519]()

---

### DELETE /tabs/group/:groupId

Closes all tabs in a specific tab group (identified by `sessionKey`).

**HTTP Request**
```
DELETE /tabs/group/:groupId
Content-Type: application/json
```

**Implementation Details**

The server iterates through all tabs in the group and attempts to close each `page` object [server.js:891-892](). Errors during individual tab closure are caught and ignored to ensure the rest of the group is processed [server.js:892](). Finally, the group is removed from the session's `tabGroups` map [server.js:894]().

**Sources**: [server.js:885-902](), [openapi.json:581-633]()

---

### GET /tabs

Lists all open tabs for a specific user. Used for monitoring and OpenClaw compatibility.

**HTTP Request**
```
GET /tabs?userId=agent1
```

**Sources**: [server.js:956-983](), [openapi.json:240-282]()

## Data Flow: Tab Creation

This diagram bridges the REST request to the internal code entities.

```mermaid
sequenceDiagram
    participant Client
    participant Server as "server.js (app.post)"
    participant Session as "sessions Map"
    participant Context as "BrowserContext"
    participant TabState as "TabState Class"

    Client->>Server: POST /tabs {userId, url}
    Server->>Session: getOrCreateSession(userId)
    Session-->>Server: context
    Server->>Context: context.newPage()
    Context-->>Server: page
    Server->>TabState: new TabState(page)
    TabState-->>Server: tabObj
    Server->>Server: tabId = randomUUID()
    Server->>Client: 200 OK {tabId, url}
```

**Sources**: [server.js:93-112](), [server.js:378-382](), [server.js:133-140]()

## Validation: Viewport Control

While not a lifecycle endpoint in the sense of creation/destruction, the viewport endpoint (`POST /tabs/:id/viewport`) manages the visual state of the tab. It enforces strict bounds to ensure stability for AI vision and interaction.

| Constraint | Value |
|-----------|-------|
| Min Width/Height | 100px |
| Max Width/Height | 4000px |

**Implementation Details**: The server validates these bounds and uses `page.setViewportSize()` to trigger a layout reflow [tests/unit/viewport.test.js:10-16]().

**Sources**: [tests/unit/viewport.test.js:10-16](), [tests/e2e/viewport.test.js:58-75]()

## Error Handling

| HTTP Status | Error Name | Cause |
|-------------|------------|-------|
| 404 | `Tab not found` | The `tabId` does not exist for the provided `userId` [server.js:123-131](). |
| 422 | `StaleRefsError` | Attempting to use an element ref after a navigation has occurred [server.js:171-178](). |
| 500 | `Internal server error` | Playwright-level crash or timeout [server.js:180-186](). |

**Sources**: [server.js:123-131](), [server.js:171-178](), [server.js:180-186]()

---

# Page: Navigation Endpoints

# Navigation Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server.js](server.js)
- [tests/e2e/navigation.test.js](tests/e2e/navigation.test.js)

</details>



Navigation endpoints control tab navigation, including URL loading, search macro execution, and browser history operations. These endpoints modify the active page within a tab and automatically rebuild element references after each navigation completes.

For information about creating and managing tabs themselves, see [Tab Lifecycle Endpoints](#4.2). For interacting with page elements after navigation, see [Interaction Endpoints](#4.4). For retrieving page content after navigation, see [Data Retrieval Endpoints](#4.5).

---

## Overview

The navigation subsystem provides four primary operations:

| Endpoint | Purpose | Ref Rebuilding |
|----------|---------|----------------|
| `POST /tabs/:id/navigate` | Navigate to URL or search macro | Yes |
| `POST /tabs/:id/back` | Go back in history | Yes |
| `POST /tabs/:id/forward` | Go forward in history | Yes |
| `POST /tabs/:id/refresh` | Reload current page | Yes |

All navigation operations are serialized per-tab using the `withTabLock` mechanism to prevent race conditions. After navigation completes, element references are automatically rebuilt, visited URLs are tracked, and tool call counters are incremented.

**Sources:** [server.js:396-432](), [server.js:701-777]()

---

## Navigation Architecture

```mermaid
flowchart TB
    subgraph "Request Entry"
        NavRequest["POST /tabs/:id/navigate<br/>userId, url OR macro+query"]
        BackRequest["POST /tabs/:id/back<br/>userId"]
        ForwardRequest["POST /tabs/:id/forward<br/>userId"]
        RefreshRequest["POST /tabs/:id/refresh<br/>userId"]
    end
    
    subgraph "Session Resolution"
        FindSession["findTab(session, tabId)<br/>returns {tabState, listItemId, group}"]
        TabState["TabState<br/>{page, refs, visitedUrls, toolCalls}"]
    end
    
    subgraph "Serialization Layer"
        TabLock["withTabLock(tabId, operation)<br/>Serialize operations per tab"]
        LockMap["tabLocks: Map<tabId, Promise>"]
    end
    
    subgraph "Macro Expansion"
        MacroCheck{"macro param<br/>provided?"}
        ExpandMacro["expandMacro(macro, query)<br/>lib/macros.js"]
        TargetURL["targetUrl"]
    end
    
    subgraph "Playwright Operations"
        PageGoto["page.goto(url)<br/>waitUntil: domcontentloaded"]
        PageBack["page.goBack()"]
        PageForward["page.goForward()"]
        PageReload["page.reload()"]
    end
    
    subgraph "Post-Navigation State"
        BuildRefs["buildRefs(page)<br/>ARIA snapshot → refs Map"]
        UpdateVisited["visitedUrls.add(url)"]
        IncrToolCalls["toolCalls++"]
    end
    
    subgraph "Response"
        NavResponse["{ok: true, url: page.url()}"]
    end
    
    NavRequest --> FindSession
    BackRequest --> FindSession
    ForwardRequest --> FindSession
    RefreshRequest --> FindSession
    
    FindSession --> TabState
    TabState --> IncrToolCalls
    IncrToolCalls --> TabLock
    
    TabLock --> LockMap
    TabLock --> MacroCheck
    
    MacroCheck -->|Yes| ExpandMacro
    MacroCheck -->|No| TargetURL
    ExpandMacro --> TargetURL
    
    TargetURL --> PageGoto
    TabLock --> PageBack
    TabLock --> PageForward
    TabLock --> PageReload
    
    PageGoto --> BuildRefs
    PageBack --> BuildRefs
    PageForward --> BuildRefs
    PageReload --> BuildRefs
    
    BuildRefs --> UpdateVisited
    UpdateVisited --> NavResponse
```

**Sources:** [server.js:396-432](), [server.js:701-777](), [server.js:33-60](), [lib/macros.js:1-50]()

---

## POST /tabs/:id/navigate

Navigate a tab to a new URL or execute a search macro.

### Request Parameters

**Path Parameters:**
- `id` (string, required) - Tab identifier returned from `POST /tabs`

**Body Parameters:**
- `userId` (string, required) - User identifier for session lookup
- `url` (string, optional) - Direct URL to navigate to
- `macro` (string, optional) - Search macro identifier (e.g., `@google_search`)
- `query` (string, optional) - Query string for macro expansion

**Constraints:** Must provide either `url` OR (`macro` + `query`). If both are provided, macro takes precedence [server.js:409-412]().

### Request Example

```json
POST /tabs/abc-123/navigate
Content-Type: application/json

{
  "userId": "agent1",
  "macro": "@google_search",
  "query": "best coffee beans"
}
```

### Response Format

```json
{
  "ok": true,
  "url": "https://www.google.com/search?q=best+coffee+beans"
}
```

### Implementation Details

The navigate endpoint performs the following sequence:

1. **Session Resolution:** Looks up the tab using `findTab(session, tabId)` [server.js:402-404]().
2. **Macro Expansion:** If `macro` is provided, calls `expandMacro(macro, query)` to resolve the target URL [server.js:409-412]().
3. **Tab Locking:** Wraps the navigation in `withTabLock(tabId, operation)` to serialize concurrent operations [server.js:419-424]().
4. **Playwright Navigation:** Calls `page.goto(targetUrl)` with `waitUntil: 'domcontentloaded'` and a default 30-second timeout [server.js:420]().
5. **State Updates:** 
   - Adds URL to `tabState.visitedUrls` set [server.js:421]().
   - Rebuilds element refs via `buildRefs(page)` [server.js:422]().
   - Increments `tabState.toolCalls` counter [server.js:407]().

### Macro Expansion

When a `macro` parameter is provided, the system delegates to `lib/macros.js` for URL expansion. Supported macros include:

- `@google_search` → `https://www.google.com/search?q={query}`
- `@youtube_search` → `https://www.youtube.com/results?search_query={query}`
- `@amazon_search` → `https://www.amazon.com/s?k={query}`
- Plus additional platform-specific search macros.

**Sources:** [server.js:396-432](), [lib/macros.js:1-50](), [tests/e2e/navigation.test.js:16-32]()

---

## History Navigation

### POST /tabs/:id/back

Navigate to the previous page in the tab's history.

**Request Body:**
```json
{
  "userId": "agent1"
}
```

**Response:**
```json
{
  "ok": true,
  "url": "https://previous-page.com"
}
```

**Implementation:** Calls `page.goBack()` with 10-second timeout, then rebuilds refs via `buildRefs` [server.js:701-725]().

---

### POST /tabs/:id/forward

Navigate to the next page in the tab's history (after going back).

**Request Body:**
```json
{
  "userId": "agent1"
}
```

**Response:**
```json
{
  "ok": true,
  "url": "https://next-page.com"
}
```

**Implementation:** Calls `page.goForward()` with 10-second timeout, then rebuilds refs via `buildRefs` [server.js:727-751]().

---

### POST /tabs/:id/refresh

Reload the current page.

**Request Body:**
```json
{
  "userId": "agent1"
}
```

**Response:**
```json
{
  "ok": true,
  "url": "https://current-page.com"
}
```

**Implementation:** Calls `page.reload()` with 30-second timeout, then rebuilds refs via `buildRefs` [server.js:753-777]().

**Sources:** [server.js:701-777](), [tests/e2e/navigation.test.js:34-105]()

---

## Operation Serialization

All navigation endpoints use the `withTabLock` mechanism to prevent concurrent operations on the same tab from interfering with each other.

### Tab Lock Implementation

```mermaid
sequenceDiagram
    participant Client1 as "Client 1"
    participant Client2 as "Client 2"
    participant Server as "withTabLock(tabId)"
    participant LockMap as "tabLocks Map"
    participant Page as "Playwright Page"
    
    Client1->>Server: navigate(tabId, urlA)
    Server->>LockMap: Check tabLocks.get(tabId)
    LockMap-->>Server: null (no lock)
    Server->>LockMap: tabLocks.set(tabId, promise1)
    Server->>Page: page.goto(urlA)
    
    Note over Client2: Concurrent request
    Client2->>Server: navigate(tabId, urlB)
    Server->>LockMap: Check tabLocks.get(tabId)
    LockMap-->>Server: promise1 (locked)
    Server->>Server: await promise1
    
    Page-->>Server: Navigation complete
    Server->>LockMap: tabLocks.delete(tabId)
    Server-->>Client1: {ok: true, url: urlA}
    
    Note over Server: Lock released, Client2 proceeds
    Server->>LockMap: tabLocks.set(tabId, promise2)
    Server->>Page: page.goto(urlB)
    Page-->>Server: Navigation complete
    Server->>LockMap: tabLocks.delete(tabId)
    Server-->>Client2: {ok: true, url: urlB}
```

The `withTabLock` function maintains a global `Map<tabId, Promise>` called `tabLocks` that tracks in-progress operations. When a new operation arrives:

1. Checks for existing lock with `tabLocks.get(tabId)` [server.js:39]().
2. If locked, waits for the pending promise to complete [server.js:40-46]().
3. Executes the new operation and stores its promise [server.js:49-50]().
4. Cleans up the lock when complete [server.js:56-58]().

**Sources:** [server.js:33-60](), [server.js:419](), [server.js:714](), [server.js:740](), [server.js:766]()

---

## Post-Navigation State Updates

After every navigation operation, the system automatically updates tab state to maintain consistency:

### Ref Rebuilding

Element references are regenerated after each navigation by:

1. Capturing ARIA snapshot of the page via Playwright [server.js:246]().
2. Parsing the YAML structure for interactive elements [server.js:278-323]().
3. Assigning sequential ref IDs (`e1`, `e2`, `e3`, ...) [server.js:319]().
4. Storing refs with role, name, and nth-occurrence data [server.js:320]().

### Visited URLs Tracking

The `visitedUrls` set accumulates all URLs accessed by the tab:

```javascript
tabState.visitedUrls.add(targetUrl);  // After navigate [server.js:421]
```

This set is exposed via the `GET /tabs/:id/stats` endpoint. Note that `visitedUrls` includes URLs from both explicit navigation and click-through navigation.

### Tool Calls Counter

Each navigation operation increments `tabState.toolCalls` at the start of the request [server.js:407](), [server.js:712](), [server.js:738](), [server.js:764](). This counter tracks total API operations performed on the tab.

**Sources:** [server.js:231-326](), [server.js:420-422](), [server.js:715-716](), [server.js:741-742](), [server.js:767-768]()

---

## Error Handling

### Common Error Scenarios

| Error | Condition | HTTP Status | Response |
|-------|-----------|-------------|----------|
| Tab not found | `tabId` not in session | 404 | `{"error": "Tab not found"}` |
| Missing parameters | No `url` or `macro` provided | 400 | `{"error": "url or macro required"}` |
| Navigation timeout | Page load exceeds 30s | 500 | `{"error": "Navigation timeout of 30000ms exceeded"}` |
| Network error | DNS/connection failure | 500 | `{"error": "net::ERR_NAME_NOT_RESOLVED"}` |

### Navigation Timeout Behavior

All navigation operations use timeouts:
- `page.goto()`: 30 seconds [server.js:420]().
- `page.goBack()`: 10 seconds [server.js:715]().
- `page.goForward()`: 10 seconds [server.js:741]().
- `page.reload()`: 30 seconds [server.js:767]().

If a timeout occurs, the operation throws an error, the tab lock is released, and the page remains on its previous URL.

**Sources:** [server.js:420](), [server.js:715](), [server.js:741](), [server.js:767](), [server.js:402-416]()

---

# Page: Interaction Endpoints

# Interaction Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openapi.json](openapi.json)
- [server.js](server.js)
- [tests/e2e/viewport.test.js](tests/e2e/viewport.test.js)
- [tests/unit/viewport.test.js](tests/unit/viewport.test.js)

</details>



## Purpose and Scope

This page documents the REST API endpoints that enable interaction with elements on web pages: clicking, typing text, pressing keyboard keys, scrolling, and managing the viewport. These endpoints support both **element reference** (ref) targeting and **CSS selector** targeting, providing flexibility for different automation scenarios.

For navigation between pages, see [Navigation Endpoints](#4.3). For retrieving page content and element references, see [Data Retrieval Endpoints](#4.5).

**Sources:** [openapi.json:37-39](), [server.js:529-738]()

---

## Overview

The interaction endpoints implement a **dual-targeting model** where elements can be specified either by:
- **Element reference (ref)**: Stable identifiers like `e1`, `e2`, `e3` generated from ARIA snapshots (see [Element References (Refs)](#3.3)).
- **CSS selector**: Standard CSS selector strings for direct DOM targeting.

All interaction endpoints support **tab-level operation locking** via the `withTabLock` utility to serialize concurrent operations on the same tab and prevent race conditions.

### Endpoint Summary

| Endpoint | Method | Purpose | Ref Support | Selector Support |
|----------|--------|---------|-------------|------------------|
| `/tabs/:id/click` | POST | Click element | ✓ | ✓ |
| `/tabs/:id/type` | POST | Type text into input | ✓ | ✓ |
| `/tabs/:id/press` | POST | Press keyboard key | - | - |
| `/tabs/:id/scroll` | POST | Scroll page or element | - | ✓ (page-level) |
| `/tabs/:id/viewport` | POST | Resize browser window | - | - |

**Sources:** [server.js:529-738](), [openapi.json:37-39]()

---

## Request Flow Architecture

The following diagram bridges the high-level API concepts to the internal code entities and Playwright primitives.

```mermaid
graph TB
    Client["HTTP Client"]
    
    subgraph "server.js Route Handlers"
        ClickEndpoint["POST /tabs/:id/click"]
        TypeEndpoint["POST /tabs/:id/type"]
        PressEndpoint["POST /tabs/:id/press"]
        ScrollEndpoint["POST /tabs/:id/scroll"]
        ViewportEndpoint["POST /tabs/:id/viewport"]
    end
    
    subgraph "Tab State & Serialization"
        FindTab["findTab(session, tabId)"]
        TabState["TabState<br/>{page, refs, toolCalls}"]
        WithTabLock["withTabLock(tabId, operation)"]
    end
    
    subgraph "Targeting Logic"
        RefToLocator["refToLocator(page, ref, refs)"]
        PageLocator["page.locator(selector)"]
    end
    
    subgraph "Playwright Core Actions"
        LocatorClick["locator.click()"]
        LocatorFill["locator.fill(text)"]
        PageKeyboard["page.keyboard.press(key)"]
        PageMouse["page.mouse.wheel()"]
        SetViewport["page.setViewportSize()"]
    end
    
    subgraph "Fallback Mechanics"
        ForceClick["click({force: true})"]
        MouseSequence["Mouse event sequence<br/>mouseover→mouseenter→mousedown→mouseup"]
    end
    
    Client --> ClickEndpoint
    Client --> TypeEndpoint
    Client --> PressEndpoint
    Client --> ScrollEndpoint
    Client --> ViewportEndpoint
    
    ClickEndpoint --> FindTab
    TypeEndpoint --> FindTab
    PressEndpoint --> FindTab
    ScrollEndpoint --> FindTab
    ViewportEndpoint --> FindTab
    
    FindTab --> TabState
    TabState --> WithTabLock
    
    WithTabLock --> RefToLocator
    WithTabLock --> PageLocator
    WithTabLock --> SetViewport
    
    RefToLocator --> LocatorClick
    PageLocator --> LocatorClick
    
    RefToLocator --> LocatorFill
    PageLocator --> LocatorFill
    
    WithTabLock --> PageKeyboard
    WithTabLock --> PageMouse
    
    LocatorClick -.error.-> ForceClick
    ForceClick -.error.-> MouseSequence
    
    style WithTabLock fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MouseSequence fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [server.js:33-60](), [server.js:336-348](), [server.js:529-738]()

---

## Click Endpoint

### POST /tabs/:id/click

Clicks an element on the page, specified by element reference or CSS selector. Implements a **three-tier fallback strategy** for stubborn click handlers.

#### Request Format

```json
{
  "userId": "agent1",
  "ref": "e5",
  "selector": "#submitButton"
}
```

#### Click Execution Strategy

The click implementation uses a **cascading fallback approach** to handle various page interaction scenarios:

1.  **Normal Click** ([server.js:572]()): Respects visibility, enabled state, and occlusion checks via Playwright's `locator.click()`.
2.  **Force Click** ([server.js:578]()): Bypasses Playwright's actionability checks when overlays or invisible elements intercept pointer events.
3.  **Full Mouse Sequence** ([server.js:546-565]()): Dispatches a complete `mouseover → mouseenter → mousedown → mouseup` sequence for JavaScript handlers that do not respond to standard click events.

#### Post-Click Processing

After successful click execution:
1.  Wait 500ms for any navigation or DOM updates ([server.js:605]()).
2.  Rebuild element references via `buildRefs(page)` ([server.js:606]()).
3.  Update `visitedUrls` set and return the new URL ([server.js:609-610]()).

**Sources:** [server.js:529-619](), [server.js:545-592]()

---

## Type Endpoint

### POST /tabs/:id/type

Types text into an input element. The implementation uses Playwright's `fill()` method, which **replaces** existing content rather than appending.

#### Request Format

```json
{
  "userId": "agent1",
  "ref": "e2",
  "text": "search query"
}
```

#### Ref Validation

When using `ref` targeting, the system validates the reference against the `tabState.refs` Map. If the ref is missing (e.g., after navigation), it throws a `StaleRefsError` ([server.js:171-178]()).

```javascript
// server.js validation logic
if (ref && !tabState.refs.has(ref)) {
  const maxRef = tabState.refs.size > 0 ? `e${tabState.refs.size}` : 'none';
  throw new StaleRefsError(ref, maxRef, tabState.refs.size);
}
```

**Sources:** [server.js:171-178](), [server.js:622-653]()

---

## Press Endpoint

### POST /tabs/:id/press

Presses a keyboard key at the page level. This sends the key press to whichever element currently has focus.

#### Common Key Values
- `Enter`, `Escape`, `Tab`, `ArrowDown`, `ArrowUp`, `Backspace`.
- Modifier combinations like `Control+A` are supported.

**Sources:** [server.js:656-677]()

---

## Scroll Endpoint

### POST /tabs/:id/scroll

Scrolls the page viewport using `page.mouse.wheel()`.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `direction` | string | `"down"` | `"up"` or `"down"` |
| `amount` | number | `500` | Pixel amount to scroll |

The implementation includes a 300ms `waitForTimeout` after scrolling to allow for "infinite scroll" loading or layout settling ([server.js:696]()).

**Sources:** [server.js:680-699]()

---

## Viewport Endpoint

### POST /tabs/:id/viewport

Resizes the browser window for the specific tab. This is critical for testing responsive layouts or fitting more content into snapshots.

#### Validation Rules

The endpoint enforces strict bounds on dimensions to prevent resource exhaustion or browser crashes ([tests/unit/viewport.test.js:10-16]()):
- **Minimum**: 100 x 100 pixels.
- **Maximum**: 4000 x 4000 pixels.
- **Type**: Must be finite numbers.

#### Implementation

```javascript
// server.js:725-728
const w = Math.round(width);
const h = Math.round(height);
await tabState.page.setViewportSize({ width: w, height: h });
```

**Sources:** [server.js:702-738](), [tests/unit/viewport.test.js:10-16](), [tests/e2e/viewport.test.js:20-23]()

---

## Targeting Logic: Refs vs Selectors

The system uses `refToLocator` to bridge the gap between abstract element references and live DOM elements.

```mermaid
graph LR
    Ref["Element Ref (e1)"] --> MapLookup["tabState.refs.get(ref)"]
    MapLookup --> Info["{role, name, nth}"]
    Info --> GetByRole["page.getByRole(role, {name})"]
    GetByRole --> Disambiguate["locator.nth(nth)"]
    Disambiguate --> FinalLocator["Playwright Locator"]
```

### Disambiguation Strategy

Camofox uses the `nth` index to handle duplicate elements. If two buttons are both named "Submit", the ARIA snapshot builder assigns them sequential `nth` values, which `refToLocator` uses to target the specific instance without triggering Playwright's "strict mode" violations ([server.js:336-348]()).

**Sources:** [server.js:336-348](), [server.js:231-326]()

---

## Concurrency and Locking

To prevent race conditions where two AI agents might try to interact with the same tab simultaneously, Camofox uses a `tabLocks` Map ([server.js:35]()).

```javascript
// server.js:33-60
async function withTabLock(tabId, operation) {
  const pending = tabLocks.get(tabId);
  if (pending) {
    try { await pending; } catch (e) {}
  }
  const promise = operation();
  tabLocks.set(tabId, promise);
  try {
    return await promise;
  } finally {
    if (tabLocks.get(tabId) === promise) tabLocks.delete(tabId);
  }
}
```

This ensures that `click`, `type`, and `navigate` operations are queued and executed one at a time per `tabId`.

**Sources:** [server.js:33-60](), [server.js:35]()

---

# Page: Data Retrieval Endpoints

# Data Retrieval Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/openapi.json](docs/openapi.json)
- [lib/extract.js](lib/extract.js)
- [lib/tracing.js](lib/tracing.js)
- [server.js](server.js)
- [tests/unit/extract.test.js](tests/unit/extract.test.js)
- [tests/unit/tracing.test.js](tests/unit/tracing.test.js)
- [tests/unit/tracingApi.test.js](tests/unit/tracingApi.test.js)

</details>



This document covers the REST API endpoints that retrieve information from browser tabs without modifying state. These endpoints allow inspection of page content via ARIA snapshots, structured data extraction using JSON Schema, link harvesting, capturing screenshots, and retrieving tab statistics.

For endpoints that modify tab state (navigation, interaction), see [Navigation Endpoints](#4.3) and [Interaction Endpoints](#4.4).

---

## Overview

The data retrieval endpoints provide read-only access to tab content through five primary operations:

| Endpoint | Method | Purpose | Response Format |
|----------|--------|---------|-----------------|
| `/tabs/:id/snapshot` | GET | ARIA accessibility snapshot with element refs | JSON with annotated YAML |
| `/tabs/:id/extract` | POST | Structured extraction via JSON Schema + refs | JSON |
| `/tabs/:id/links` | GET | Extract all links from page | JSON with pagination |
| `/tabs/:id/screenshot` | GET | Capture visual screenshot | Binary PNG |
| `/tabs/:id/stats` | GET | Tab metadata and statistics | JSON |

All endpoints require `userId` as a query parameter (or body field for POST) for session isolation. The `/snapshot`, `/extract`, and `/links` endpoints increment the `toolCalls` counter for tab usage tracking.

**Sources:** [server.js:435-861](), [server.js:1074-1126]()

---

## Data Retrieval Flow

```mermaid
graph TB
    subgraph "Client Request"
        ClientA["GET /tabs/:tabId/snapshot?userId=X"]
        ClientB["POST /tabs/:tabId/extract<br/>{userId:X, schema:S}"]
        ClientC["GET /tabs/:tabId/screenshot?userId=X"]
        ClientD["GET /tabs/:tabId/stats?userId=X"]
    end
    
    subgraph "Session Resolution"
        FindSession["sessions.get(userId)"]
        FindTab["findTab(session, tabId)"]
    end
    
    subgraph "Data Extraction - server.js"
        BuildRefs["buildRefs(page)<br/>Lines 231-326<br/>ARIA traversal + shadow DOM"]
        AriaSnapshot["getAriaSnapshot(page)<br/>Lines 328-334<br/>page.locator('body').ariaSnapshot()"]
        ExtractDet["extractDeterministic(schema, refs)<br/>lib/extract.js:50-74"]
        Screenshot["page.screenshot()<br/>Lines 830<br/>type: 'png'"]
    end
    
    subgraph "Response Processing"
        AnnotateYaml["Annotate YAML with refs<br/>Lines 450-495<br/>[e1], [e2] markers"]
        BinaryPNG["Binary Buffer<br/>res.set('Content-Type', 'image/png')"]
        StatsJSON["JSON response<br/>visitedUrls, toolCalls"]
    end
    
    ClientA --> FindSession
    ClientB --> FindSession
    ClientC --> FindSession
    ClientD --> FindSession
    
    FindSession --> FindTab
    
    FindTab -->|snapshot| BuildRefs
    FindTab -->|snapshot| AriaSnapshot
    FindTab -->|extract| ExtractDet
    FindTab -->|screenshot| Screenshot
    FindTab -->|stats| StatsJSON
    
    BuildRefs --> AnnotateYaml
    AriaSnapshot --> AnnotateYaml
    ExtractDet --> StatsJSON
    Screenshot --> BinaryPNG
```

**Diagram: Data Retrieval Pipeline**

This diagram shows how client requests flow through session resolution to data extraction mechanisms. The extraction endpoint specifically leverages the `refs` map generated during the most recent snapshot.

**Sources:** [server.js:435-861](), [lib/extract.js:50-74]()

---

## Snapshot Endpoint

### GET /tabs/:tabId/snapshot

Returns an accessibility tree snapshot of the page in ARIA format with interactive elements annotated with stable reference IDs (`e1`, `e2`, etc.).

#### ARIA Snapshot Format
The snapshot uses Playwright's `ariaSnapshot()` API to generate a hierarchical YAML representation. Interactive elements are annotated with ref IDs.

```yaml
- heading "Example Page" [e1]
- paragraph "Welcome to the site"
- button "Sign In" [e2]
- link "Learn More" [e3]
```

Interactive roles include: `button`, `link`, `textbox`, `checkbox`, `radio`, `menuitem`, `tab`, `searchbox`, `slider`, `spinbutton`, `switch`. The `combobox` role is excluded to avoid triggering complex widgets [server.js:155-164]().

**Sources:** [server.js:435-508](), [server.js:155-164]()

---

## Structured Extraction

### POST /tabs/:tabId/extract

Extracts structured data from the page using a JSON Schema. This endpoint relies on the `refs` table built during the last `GET /snapshot` call.

#### Request Body
- `userId` (string): Required.
- `schema` (object): Required. A JSON Schema where properties use `x-ref` to point to element IDs (e.g., `e1`).

#### Schema Example
```json
{
  "type": "object",
  "properties": {
    "productTitle": { "type": "string", "x-ref": "e1" },
    "price": { "type": "number", "x-ref": "e5" }
  },
  "required": ["productTitle"]
}
```

#### Extraction Logic
The `extractDeterministic` function in `lib/extract.js` iterates through the schema properties. If a property has an `x-ref`, it looks up the element's name in the `refs` map and coerces it to the requested type [lib/extract.js:50-74]().

Supported types for coercion:
- `string`: Trims the text.
- `number`: Parses floats, stripping currency symbols [lib/extract.js:27-30]().
- `integer`: Parses integers [lib/extract.js:31-34]().
- `boolean`: Handles "true/false", "yes/no", "1/0" [lib/extract.js:35-40]().

**Sources:** [lib/extract.js:1-74](), [tests/unit/extract.test.js:114-220]()

---

## Ref Building Algorithm

```mermaid
graph TB
    subgraph "buildRefs() - server.js:231-326"
        Start["page.locator('body').ariaSnapshot()"]
        ParseYAML["Split YAML into lines"]
        
        subgraph "Per Line Processing"
            Match["Regex: /^\s*-\s+(\w+)(?:\s+\"([^\"]*)\")?/"]
            RoleCheck{"Is interactive role?"}
            SkipCheck{"Skip patterns?<br/>(date, calendar)"}
            NthTrack["Track nth occurrence<br/>seenCounts.get(role:name)"]
            CreateRef["refs.set(eN, {role, name, nth})"]
        end
        
        Start --> ParseYAML
        ParseYAML --> Match
        Match --> RoleCheck
        RoleCheck -->|Yes| SkipCheck
        RoleCheck -->|No| Match
        SkipCheck -->|No| NthTrack
        SkipCheck -->|Yes| Match
        NthTrack --> CreateRef
        CreateRef --> Match
    end
```

**Diagram: Ref Generation Logic**

The `buildRefs` function ensures stability by tracking the `nth` occurrence of role/name pairs, allowing `refToLocator` to accurately target elements even when multiple identical buttons exist on a page [server.js:336-348]().

**Sources:** [server.js:231-326](), [server.js:336-348]()

---

## Links Endpoint

### GET /tabs/:id/links

Extracts all hyperlinks from the current page with pagination support.

#### Request Parameters
- `limit` (default: 50): Max links to return.
- `offset` (default: 0): Starting index.

#### Implementation
Links are extracted via `page.evaluate`, capturing the `href` and the first 100 characters of text content [server.js:795-805](). Only `http` and `https` schemes are included [server.js:801]().

**Sources:** [server.js:780-818]()

---

## Screenshot Endpoint

### GET /tabs/:id/screenshot

Captures a PNG screenshot. This endpoint returns **raw binary data** with `Content-Type: image/png` [server.js:831-832]().

#### Query Parameters
- `fullPage` (boolean): If `true`, captures the entire scrollable height of the page [server.js:823]().

**Critical:** Vision-based AI agents can consume this by base64-encoding the binary response [tests/e2e/screenshot.test.js:85-112]().

**Sources:** [server.js:821-837](), [tests/e2e/screenshot.test.js:22-42]()

---

## Stats Endpoint

### GET /tabs/:id/stats

Returns metadata and usage statistics for a tab.

#### Response Fields
- `visitedUrls`: List of all URLs the tab has navigated to [server.js:857]().
- `toolCalls`: Counter of interactions (click, type, snapshot, etc.) [server.js:858]().
- `refsCount`: Number of interactive elements identified in the last snapshot [server.js:859]().

**Sources:** [server.js:840-861]()

---

## Error Handling

| Error Code | Meaning | Context |
|------------|---------|---------|
| `404` | Tab Not Found | Specified `tabId` does not exist for the `userId`. |
| `409` | Conflict | Calling `/extract` before a `/snapshot` has populated the `refs` table [tests/unit/extract.test.js:42-50](). |
| `422` | Unprocessable Entity | Schema validation failed or a `required` property could not be found in `refs` [lib/extract.js:66-68](). |
| `500` | Internal Error | Browser crash or Playwright timeout. |

**Sources:** [server.js:189-204](), [lib/extract.js:66-68](), [tests/unit/extract.test.js:42-50]()

---

# Page: Session Management Endpoints

# Session Management Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cookies.js](lib/cookies.js)
- [lib/inflight.js](lib/inflight.js)
- [lib/persistence.js](lib/persistence.js)
- [server.js](server.js)
- [tests/unit/autoCookieImport.test.js](tests/unit/autoCookieImport.test.js)
- [tests/unit/inflight.test.js](tests/unit/inflight.test.js)

</details>



## Purpose and Scope

Session management endpoints control the lifecycle of browser sessions and provide server-level operations. These endpoints manage the isolation and cleanup of user sessions (`BrowserContext` instances), tab group closure, persistence of session state, and browser engine control.

For creating and closing individual tabs, see [Tab Lifecycle Endpoints](#4.2). For navigation and interaction within tabs, see [Navigation Endpoints](#4.3) and [Interaction Endpoints](#4.4).

**Sources:** [server.js:1-1313](), [README.md:100-136]()

## Session Hierarchy

The server implements a four-tier isolation hierarchy that session management endpoints operate on. This structure ensures that AI agents working on different tasks for the same user remain isolated at the tab group level, while sharing authentication state at the session level.

```mermaid
graph TB
    subgraph "Global State"
        Browser["browser: Browser (server.js:16)"]
        Sessions["sessions: Map&lt;userId, Session&gt; (server.js:16)"]
    end
    
    subgraph "User Session (userId)"
        Session1["Session {<br/>context: BrowserContext<br/>tabGroups: Map&lt;sessionKey, Group&gt;<br/>lastAccess: timestamp<br/>}"]
    end
    
    subgraph "Tab Group (sessionKey / listItemId)"
        Group1["Group: Map&lt;tabId, TabState&gt;"]
        Group2["Group: Map&lt;tabId, TabState&gt;"]
    end
    
    subgraph "Individual Tab (tabId)"
        Tab1["TabState {<br/>page: Page<br/>refs: Map<br/>visitedUrls: Set<br/>}"]
    end
    
    Browser --> Sessions
    Sessions --> Session1
    Session1 --> Group1
    Session1 --> Group2
    Group1 --> Tab1
```

**Sources:** [server.js:12-16](), [server.js:114-121](), [README.md:142-153]()

## Session Lifecycle and Persistence

Sessions are created lazily on first access. If a `PERSIST_DIR` is configured, the server attempts to restore the `storage_state` (cookies and local storage) for that specific `userId`.

```mermaid
sequenceDiagram
    participant Client
    participant Server as server.js:getSession
    participant Persist as lib/persistence.js
    participant Playwright as BrowserContext
    
    Client->>Server: Request with userId "agent1"
    Server->>Persist: loadPersistedStorageState(userId)
    Persist-->>Server: path/to/storage-state.json
    Server->>Playwright: browser.newContext({ storageState })
    Playwright-->>Server: context
    Server->>Server: sessions.set("agent1", session)
    
    Note over Server: After navigation or interaction
    Server->>Persist: persistStorageState(userId, context)
    Persist->>Persist: SHA256(userId)
    Persist->>Persist: Write storage-state.json
```

**Sources:** [server.js:93-112](), [lib/persistence.js:22-43](), [lib/persistence.js:45-83]()

## Core Endpoints

### DELETE /sessions/:userId

Closes all tabs and the browser context for a specific user, removing all associated in-memory data. Note that this does *not* delete persisted storage state on disk if persistence is enabled.

**Route Definition:** [server.js:905-919]()

**Request:**
```http
DELETE /sessions/:userId
```

**Response:**
```json
{
  "ok": true
}
```

**Behavior:**
- Closes the user's `BrowserContext` via `session.context.close()` [server.js:910]().
- Removes session from the `sessions` Map [server.js:911]().
- No-op if session doesn't exist (still returns `ok: true`).

**Sources:** [server.js:905-919](), [README.md:110]()

---

### POST /sessions/:userId/cookies

Manually imports a Netscape-format cookie file into an active user session. This is gated by `CAMOFOX_API_KEY` if configured.

**Route Definition:** [server.js:842-882]()

**Request:**
```http
POST /sessions/:userId/cookies
Content-Type: application/json

{
  "cookiesPath": "my_cookies.txt",
  "domainSuffix": ".google.com"
}
```

**Behavior:**
- Uses `readCookieFile` from `lib/cookies.js` to parse the file [server.js:862]().
- Applies cookies to the context via `context.addCookies()` [server.js:865]().
- Triggers an immediate state persistence to disk [server.js:866]().

**Sources:** [server.js:842-882](), [lib/cookies.js:54-80]()

---

### GET /sessions/:userId/storage_state

Retrieves the full Playwright storage state (cookies + local storage) for a user session.

**Route Definition:** [server.js:819-840]()

**Response:**
```json
{
  "cookies": [...],
  "origins": [...]
}
```

**Sources:** [server.js:819-840]()

---

### DELETE /tabs/group/:groupId

Closes all tabs within a specific tab group (`sessionKey`), but preserves the user's session and other tab groups.

**Route Definition:** [server.js:885-902]()

**Request:**
```http
DELETE /tabs/group/conv_123?userId=agent1
```

**Behavior:**
- Retrieves tab group via `session.tabGroups.get(listItemId)` [server.js:889]().
- Iterates through tabs, calling `page.close()` on each [server.js:891-893]().
- Removes the group from `session.tabGroups` [server.js:894]().

**Sources:** [server.js:885-902](), [README.md:109]()

---

### GET /tabs

Lists all open tabs for a specific user, grouped by their `listItemId` (sessionKey).

**Route Definition:** [server.js:956-983]()

**Request:**
```http
GET /tabs?userId=agent1
```

**Response:**
```json
{
  "running": true,
  "tabs": [
    {
      "tabId": "uuid-1",
      "url": "https://example.com",
      "title": "Example",
      "listItemId": "group_a"
    }
  ]
}
```

**Sources:** [server.js:956-983](), [README.md:106]()

---

### Server Control: /health, /metrics, /start, /stop

These endpoints provide administrative control and observability.

| Endpoint | Method | Purpose | Source |
|----------|--------|---------|--------|
| `/health` | GET | Returns browser connection status and session count | [server.js:351-363]() |
| `/metrics` | GET | Exposes Prometheus metrics (if enabled) | [server.js:344-349]() |
| `/start` | POST | Explicitly launches the Camoufox engine | [server.js:1019-1026]() |
| `/stop` | POST | Stops the browser and clears all sessions (requires `ADMIN_KEY`) | [server.js:1029-1040]() |

**Sources:** [server.js:344-363](), [server.js:1019-1040]()

## Internal Mechanisms

### Automated Cleanup (Reapers)

To prevent memory leaks and resource exhaustion, the server runs a periodic cleanup task every 60 seconds [server.js:922]().

1.  **Session Expiry:** Sessions inactive for more than 30 minutes (`SESSION_TIMEOUT_MS`) are closed and deleted [server.js:925-928]().
2.  **Orphan Page Cleanup:** Any Playwright `Page` objects that are not tracked in the `sessions` Map are forcibly closed to reclaim resources [server.js:923]().

### In-flight Request Coalescing

When multiple requests attempt to initialize the same user session simultaneously, the server uses `coalesceInflight` to ensure only one initialization logic runs, while others await the same promise.

**Logic Flow:**
- `getSession(userId)` is called.
- It uses `coalesceInflight(inflightSessions, userId, ...)` [server.js:96]().
- If a session is already being created, the second request attaches to the existing promise.

**Sources:** [server.js:922-931](), [server.js:96](), [lib/inflight.js:1-14]()

---

# Page: OpenClaw Plugin Integration

# OpenClaw Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openclaw.plugin.json](openclaw.plugin.json)
- [plugin.ts](plugin.ts)
- [tests/unit/macros.test.js](tests/unit/macros.test.js)

</details>



This document covers the OpenClaw plugin adapter that wraps the `camofox-browser` REST API server, enabling AI agents to use browser automation through OpenClaw's tool-based framework. The plugin provides 10 registered tools, automatic server lifecycle management, and CLI commands for server control.

For information about the underlying REST API endpoints, see [REST API Reference](#4). For details on the standalone server operation, see [Getting Started](#2).

---

## Architecture Overview

The OpenClaw plugin operates as an adapter layer that manages the REST API server and translates tool calls into HTTP requests. The plugin can auto-start the server process or connect to an externally managed instance.

### Plugin Integration Architecture

```mermaid
graph TB
    subgraph "OpenClaw Framework"
        Agent["AI Agent"]
        ToolRegistry["Tool Registry"]
        CLICommands["CLI Commands"]
    end
    
    subgraph "plugin.ts - OpenClaw Adapter"
        RegisterFunc["register(api: PluginApi)"]
        ToolFactories["Tool Factories<br/>(10 camofox_* tools)"]
        StartServer["startServer(pluginDir, port, log)"]
        FetchApi["fetchApi(baseUrl, path, options)"]
        ToToolResult["toToolResult(data)"]
        ServerProcess["serverProcess: ChildProcess"]
    end
    
    subgraph "server.js - Express Server"
        RESTEndpoints["REST Endpoints<br/>POST /tabs<br/>GET /snapshot<br/>etc."]
        BrowserContext["Browser Contexts"]
    end
    
    subgraph "Camoufox Engine"
        CamofoxBrowser["Camoufox Binary<br/>(Firefox fork)"]
    end
    
    Agent --> ToolRegistry
    ToolRegistry --> ToolFactories
    ToolFactories --> FetchApi
    FetchApi --> RESTEndpoints
    
    RegisterFunc --> ToolFactories
    RegisterFunc --> StartServer
    RegisterFunc --> CLICommands
    
    StartServer --> ServerProcess
    ServerProcess --> RESTEndpoints
    
    RESTEndpoints --> BrowserContext
    BrowserContext --> CamofoxBrowser
    
    FetchApi --> ToToolResult
    ToToolResult --> Agent
```

**Sources:** [plugin.ts:1-112](), [plugin.ts:193-662](), [openclaw.plugin.json:1-178]()

---

## Plugin Registration System

The plugin entry point is the `register()` function exported from [plugin.ts](), which receives a `PluginApi` interface from OpenClaw. The function registers tools, CLI commands, health checks, and RPC methods.

### Core Plugin Interfaces

| Interface | Purpose | Key Properties |
|-----------|---------|----------------|
| `PluginApi` | Main plugin registration API | `registerTool()`, `registerCommand()`, `registerCli()`, `registerHealthCheck()`, `config`, `log` |
| `PluginConfig` | Plugin configuration schema | `url`, `port` (default: 9377), `autoStart` (default: true), `maxSessions` |
| `ToolContext` | Context passed to tool factories | `sessionKey`, `agentId`, `workspaceDir`, `sandboxed` |
| `ToolResult` | Tool execution result format | `content: Array<{type, text, data, mimeType}>` |

**Sources:** [plugin.ts:28-110](), [openclaw.plugin.json:30-92]()

---

## The 10 Registered Tools

The plugin registers 10 tools using the `api.registerTool()` method. Each tool is defined as a factory function that receives a `ToolContext` and returns a `ToolDefinition`.

### Tool Summary Table

| Tool Name | Method | Endpoint | Description | Key Parameters |
|-----------|--------|----------|-------------|----------------|
| `camofox_create_tab` | POST | `/tabs` | Create new browser tab | `url` (required) |
| `camofox_snapshot` | GET | `/tabs/:id/snapshot` | Get accessibility snapshot with element refs | `tabId` (required) |
| `camofox_click` | POST | `/tabs/:id/click` | Click element by ref or selector | `tabId`, `ref` or `selector` |
| `camofox_type` | POST | `/tabs/:id/type` | Type text into element | `tabId`, `text`, `ref`/`selector` |
| `camofox_navigate` | POST | `/tabs/:id/navigate` | Navigate to URL or search macro | `tabId`, `url` |
| `camofox_scroll` | POST | `/tabs/:id/scroll` | Scroll page | `tabId`, `direction`, `amount` |
| `camofox_screenshot` | GET | `/tabs/:id/screenshot` | Take page screenshot (PNG) | `tabId` (required) |
| `camofox_close_tab` | DELETE | `/tabs/:id` | Close tab | `tabId` (required) |
| `camofox_list_tabs` | GET | `/tabs` | List all open tabs for user | (none) |
| `camofox_import_cookies` | POST | `/sessions/:id/cookies` | Import cookies from file | `cookieFile` (required) |

**Sources:** [plugin.ts:217-478](), [openclaw.plugin.json:167-178]()

---

## Configuration Schema

The plugin configuration is defined in [openclaw.plugin.json]() and enforced through TypeScript interfaces in [plugin.ts]().

### Configuration Properties Detail

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `url` | `string` | `undefined` | Full server URL (overrides `port` if set) |
| `port` | `number` | `9377` | Server port (used if `url` not provided) |
| `autoStart` | `boolean` | `true` | Whether to spawn server process on plugin load |
| `maxSessions` | `number` | `5` | Maximum concurrent browser sessions |
| `maxTabsPerSession`| `number` | `3` | Maximum tabs per session |
| `sessionTimeoutMs` | `number` | `600000` | Session inactivity timeout (ms) |

**Sources:** [openclaw.plugin.json:30-92](), [plugin.ts:28-37]()

---

## Server Lifecycle Management

The plugin can manage the server process lifecycle through the `startServer()` function or connect to an existing server instance.

### Server Startup Logic

```mermaid
sequenceDiagram
    participant Plugin as "plugin.ts"
    participant Launcher as "lib/launcher.js"
    participant Server as "server.js Process"
    participant Health as "/health Endpoint"
    
    Plugin->>Plugin: Check autoStart config
    Plugin->>Health: checkServerRunning(baseUrl)
    
    alt Not Running
        Plugin->>Launcher: launchServer({port, env, log})
        Launcher->>Server: spawn(node server.js)
        loop Startup Polling (15s max)
            Plugin->>Health: fetch('/health')
            Health-->>Plugin: 200 OK
        end
        Plugin->>Plugin: Log "Camoufox server ready"
    else Already Running
        Plugin->>Plugin: Log "Already running at {url}"
    end
```

**Sources:** [plugin.ts:114-156](), [plugin.ts:202-215]()

---

## CLI Commands

The plugin registers a `camofox` command with multiple subcommands for server control and inspection via `api.registerCli()`.

### CLI Subcommands

| Command | Action | Implementation |
|---------|--------|----------------|
| `status` | Show server health | Queries `/health` and returns engine/tabs info |
| `start` | Launch server | Calls `startServer()` if not already running |
| `stop` | Kill process | Kills the managed `serverProcess` |
| `configure` | Show config | Displays `openclaw.json` configuration examples |
| `tabs` | List active tabs | Queries `GET /tabs` for the specified user |

**Sources:** [plugin.ts:538-661]()

---

## Child Pages

For detailed information on specific plugin components, refer to the following sub-pages:

*   **[Plugin Overview](#5.1)**: Deep dive into the tool-based interaction model and internal architecture.
*   **[Tool Reference](#5.2)**: Comprehensive documentation of every `camofox_*` tool, including parameters and response formats.
*   **[Plugin Configuration](#5.3)**: Detailed guide to `openclaw.plugin.json` settings and environment variables like `CAMOFOX_ACCESS_KEY`.
*   **[CLI Commands](#5.4)**: Usage guide for `openclaw camofox` subcommands.
*   **[Server Lifecycle Management](#5.5)**: Technical details on process spawning, health polling, and resource limits like `maxOldSpaceSize`.

---

# Page: Plugin Overview

# Plugin Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openclaw.plugin.json](openclaw.plugin.json)
- [plugin.ts](plugin.ts)
- [tests/unit/macros.test.js](tests/unit/macros.test.js)

</details>



This page explains the OpenClaw plugin integration for `camofox-browser`. The plugin wraps the REST API server and exposes browser automation capabilities as OpenClaw tools, enabling AI agents to use Camoufox's anti-detection features through a tool-based interface.

For detailed documentation of individual tools, see [Tool Reference](). For plugin configuration options, see [Plugin Configuration](). For information about the underlying REST API, see [API Overview]().

---

## What is the OpenClaw Plugin

The OpenClaw plugin is an adapter layer that makes `camofox-browser` available to AI agents using the OpenClaw framework. It operates by:

1.  **Managing the server process**: Automatically starting the server via `launchServer` or connecting to an external instance [plugin.ts:114-156]().
2.  **Translating tool calls**: Converting OpenClaw tool invocations into HTTP requests to the REST API [plugin.ts:167-185]().
3.  **Formatting responses**: Wrapping JSON responses in OpenClaw's `ToolResult` format [plugin.ts:187-191]().

The plugin is defined in [plugin.ts:1-662]() and registered via the `openclaw` field in `package.json`.

**Key Design**: The plugin and standalone server share identical core functionality. Both execute the same browser automation operations through the Express server, but the plugin adds an orchestration layer for the OpenClaw ecosystem, including automatic `userId` propagation for session isolation.

**Sources:** [plugin.ts:1-110](), [openclaw.plugin.json:1-5]()

---

## Plugin Architecture

The plugin operates as a thin wrapper around the REST API server, managing its lifecycle and translating between tool-based and HTTP-based interfaces.

### System Component Diagram

```mermaid
graph TB
    subgraph OpenClaw["OpenClaw Framework"]
        Agent["AI Agent"]
        ToolRegistry["Tool Registry"]
        ToolContext["ToolContext<br/>{sessionKey, agentId}"]
    end
    
    subgraph Plugin["plugin.ts"]
        RegisterFunc["register(api: PluginApi)"]
        StartServer["startServer(pluginDir, port, log)"]
        FetchApi["fetchApi(baseUrl, path, options)"]
        ToToolResult["toToolResult(data)"]
        ToolDefs["10 Tool Definitions<br/>camofox_create_tab<br/>camofox_snapshot<br/>camofox_click<br/>etc."]
    end
    
    subgraph ServerProcess["Server Process"]
        Launcher["lib/launcher.js"]
        ServerJS["server.js<br/>Express REST API"]
        Port["Port 9377"]
    end
    
    subgraph Browser["Camoufox Engine"]
        BrowserContexts["BrowserContexts<br/>(userId isolation)"]
        TabGroups["Tab Groups<br/>(sessionKey)"]
    end
    
    Agent --> ToolRegistry
    ToolRegistry --> RegisterFunc
    RegisterFunc --> ToolDefs
    ToolDefs --> ToolContext
    
    RegisterFunc -.manages.-> StartServer
    StartServer --> Launcher
    Launcher --> ServerJS
    
    ToolDefs --> FetchApi
    FetchApi -->|"HTTP POST/GET/DELETE"| Port
    Port --> ServerJS
    
    ServerJS --> BrowserContexts
    BrowserContexts --> TabGroups
    
    FetchApi --> ToToolResult
    ToToolResult --> ToolRegistry
    
    style RegisterFunc stroke-width:2px
    style ServerJS stroke-width:2px
    style ToolDefs stroke-width:1px
```

**Sources:** [plugin.ts:114-156](), [plugin.ts:217-235](), [openclaw.plugin.json:167-178]()

---

## Tool-Based Interaction Model

The plugin exposes tools that map directly to REST API endpoints. Each tool is registered using `api.registerTool()` with a factory function that captures the `ToolContext`.

### Tool Registration Pattern

All tools follow this pattern defined in [plugin.ts:217-235]():

```typescript
api.registerTool((ctx: ToolContext) => ({
  name: "camofox_create_tab",
  description: "...",
  parameters: { /* JSON schema from openclaw.plugin.json */ },
  async execute(_id, params) {
    const sessionKey = ctx.sessionKey || "default";
    const userId = ctx.agentId || fallbackUserId;
    const result = await fetchApi(baseUrl, "/tabs", {
      method: "POST",
      body: JSON.stringify({ ...params, userId, sessionKey })
    });
    return toToolResult(result);
  }
}));
```

### Tool-to-Endpoint Mapping

| Tool Name | REST Endpoint | HTTP Method | Description |
|-----------|---------------|-------------|-------------|
| `camofox_create_tab` | `/tabs` | POST | Create new tab with initial URL [plugin.ts:218]() |
| `camofox_snapshot` | `/tabs/:tabId/snapshot` | GET | Get ARIA snapshot with refs [plugin.ts:237]() |
| `camofox_click` | `/tabs/:tabId/click` | POST | Click element by ref or selector [plugin.ts:258]() |
| `camofox_type` | `/tabs/:tabId/type` | POST | Type text into element [plugin.ts:280]() |
| `camofox_navigate` | `/tabs/:tabId/navigate` | POST | Navigate to URL or search macro [plugin.ts:303]() |
| `camofox_scroll` | `/tabs/:tabId/scroll` | POST | Scroll page in direction [plugin.ts:326]() |
| `camofox_screenshot` | `/tabs/:tabId/screenshot` | GET | Capture PNG screenshot [plugin.ts:348]() |
| `camofox_close_tab` | `/tabs/:tabId` | DELETE | Close specific tab [plugin.ts:380]() |
| `camofox_list_tabs` | `/tabs` | GET | List all tabs for user [plugin.ts:397]() |
| `camofox_import_cookies`| `/sessions/:userId/cookies` | POST | Import cookies into session [plugin.ts:413]() |

**Sources:** [plugin.ts:217-433](), [openclaw.plugin.json:167-178]()

---

## Context Propagation

The plugin automatically injects session context from the OpenClaw framework into REST API requests to ensure isolation.

### ToolContext to API Parameters

```mermaid
graph LR
    subgraph OpenClaw["OpenClaw Provides"]
        SessionKey["ctx.sessionKey<br/>(Conversation ID)"]
        AgentId["ctx.agentId<br/>(Agent identifier)"]
    end
    
    subgraph Plugin["Plugin Maps To"]
        SessionKeyParam["sessionKey parameter<br/>(Tab grouping)"]
        UserIdParam["userId parameter<br/>(BrowserContext isolation)"]
    end
    
    subgraph API["REST API Uses"]
        GroupTabs["Groups tabs by sessionKey"]
        IsolateUsers["Isolates cookies/storage by userId"]
    end
    
    SessionKey -->|"|| 'default'"| SessionKeyParam
    AgentId -->|"|| randomUUID()"| UserIdParam
    
    SessionKeyParam --> GroupTabs
    UserIdParam --> IsolateUsers
    
    style SessionKeyParam stroke-width:1px
    style UserIdParam stroke-width:1px
```

**Implementation Details**:
- **userId**: Mapped from `ctx.agentId`. If missing, a `fallbackUserId` (UUID) is generated [plugin.ts:199-230]().
- **sessionKey**: Mapped from `ctx.sessionKey`. If missing, defaults to `"default"` [plugin.ts:229]().

**Sources:** [plugin.ts:199-231](), [plugin.ts:66-71]()

---

## Server Lifecycle Management

The plugin manages the `camofox-browser` server process based on the `autoStart` configuration.

### Managed vs External Server

| Mode | Configuration | Behavior |
|------|---------------|----------|
| **Managed** | `autoStart: true` (default) | Plugin spawns and manages `server.js` process [plugin.ts:202-215]() |
| **External** | `autoStart: false` | Plugin connects to an existing instance at `baseUrl` [plugin.ts:196-197]() |

### Server Startup Logic

The `startServer()` function [plugin.ts:114-156]() handles process spawning and health checks:

1.  **Configuration**: Loads environment variables and applies overrides for `MAX_SESSIONS`, `MAX_TABS_PER_SESSION`, etc. [plugin.ts:120-125]().
2.  **Spawning**: Calls `launchServer()` to fork the process [plugin.ts:126]().
3.  **Health Polling**: Attempts to reach `GET /health` every 500ms for up to 30 attempts (15 seconds) [plugin.ts:142-153]().
4.  **Ready State**: Once `/health` returns `ok`, the plugin proceeds with tool registration.

**Sources:** [plugin.ts:114-156](), [plugin.ts:202-215]()

---

## Request/Response Flow

### HTTP Request Execution Flow

```mermaid
graph TB
    ToolCall["Tool Invocation<br/>Agent calls camofox_click"]
    ExecuteFn["execute(_id, params)<br/>[plugin.ts:265]"]
    ExtractTabId["Extract tabId from params"]
    InjectContext["Inject userId from ctx.agentId"]
    FetchApi["fetchApi(baseUrl, path, options)<br/>[plugin.ts:167]"]
    HttpReq["HTTP Request<br/>POST /tabs/:tabId/click"]
    ServerHandle["server.js handles request"]
    JsonResp["JSON Response<br/>{success, snapshot, etc}"]
    ToToolResult["toToolResult(data)<br/>[plugin.ts:187]"]
    ToolResultObj["ToolResult<br/>{content: [{type: 'text', text: JSON}]}"]
    ReturnAgent["Return to AI Agent"]
    
    ToolCall --> ExecuteFn
    ExecuteFn --> ExtractTabId
    ExtractTabId --> InjectContext
    InjectContext --> FetchApi
    FetchApi --> HttpReq
    HttpReq --> ServerHandle
    ServerHandle --> JsonResp
    JsonResp --> ToToolResult
    ToToolResult --> ToolResultObj
    ToolResultObj --> ReturnAgent
    
    style FetchApi stroke-width:2px
    style ToToolResult stroke-width:2px
```

**Sources:** [plugin.ts:167-191](), [plugin.ts:258-278]()

### Response Format Transformation

The plugin transforms REST API JSON responses into OpenClaw's `ToolResult` format.

- **Standard Tools**: Use `toToolResult()`, which stringifies the entire JSON response into a text block [plugin.ts:187-191]().
- **Screenshot Tool**: Specifically formats the response as an `image` type with `mimeType: "image/png"` and base64 `data` [plugin.ts:367-375]().

**Sources:** [plugin.ts:187-191](), [plugin.ts:348-378]()

---

## Search Macros

The plugin's `camofox_navigate` tool supports search macros (e.g., `@google_search`). These are expanded before the request is sent to the server if the server supports it, or handled by the server's navigation logic.

**Supported Macros include:**
- `@google_search`
- `@youtube_search`
- `@amazon_search`
- `@linkedin_search`
- `@reddit_search`

**Sources:** [tests/unit/macros.test.js:5-22](), [plugin.ts:303-324]()

---

## Health and Diagnostics

The plugin registers a health check with the OpenClaw gateway [plugin.ts:480-512]().

- **Status OK**: Server is reachable and returns health data [plugin.ts:484-493]().
- **Status Warn**: Server process is tracked by the plugin but not yet responding (starting up) [plugin.ts:496-500]().
- **Status Error**: Server is unreachable and no managed process exists [plugin.ts:501-505]().

**Sources:** [plugin.ts:480-512]()

---

# Page: Tool Reference

# Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [plugin.ts](plugin.ts)
- [scripts/postinstall.js](scripts/postinstall.js)
- [tests/unit/macros.test.js](tests/unit/macros.test.js)

</details>



This page documents the OpenClaw tools provided by the `camofox-browser` plugin. These tools expose browser automation capabilities through OpenClaw's standardized tool interface, translating tool calls into HTTP requests to the underlying REST API server.

For plugin configuration and lifecycle management, see [Plugin Configuration](#5.3). For the underlying REST API endpoints, see [REST API Reference](#4). For CLI commands to manage the server, see [CLI Commands](#5.4).

## Tool Catalog

The plugin registers tools through the `api.registerTool()` interface. All tool names are prefixed with `camofox_` to namespace them within OpenClaw.

| Tool Name | Purpose | Primary REST Endpoint |
|-----------|---------|----------------------|
| `camofox_create_tab` | Create new browser tab with initial URL | `POST /tabs` |
| `camofox_snapshot` | Get accessibility snapshot with element refs | `GET /tabs/:id/snapshot` |
| `camofox_click` | Click element by ref or selector | `POST /tabs/:id/click` |
| `camofox_type` | Type text into element | `POST /tabs/:id/type` |
| `camofox_navigate` | Navigate to URL or search macro | `POST /tabs/:id/navigate` |
| `camofox_scroll` | Scroll page in direction | `POST /tabs/:id/scroll` |
| `camofox_screenshot` | Capture page screenshot | `GET /tabs/:id/screenshot` |
| `camofox_close_tab` | Close browser tab | `DELETE /tabs/:id` |
| `camofox_list_tabs` | List all open tabs for user | `GET /tabs` |
| `camofox_import_cookies` | Import Netscape cookie file | `POST /sessions/:userId/cookies` |

**Sources:** [package.json:66-107](), [plugin.ts:217-463]()

## Tool Execution Architecture

The diagram below bridges the **Natural Language Space** (Agent requests) to the **Code Entity Space** (plugin implementation and API calls).

```mermaid
graph TB
    subgraph "OpenClaw Agent Layer"
        Agent["AI Agent"]
        ToolCall["Tool Call<br/>{name: 'camofox_create_tab',<br/>params: {url: '...'}}"]
    end
    
    subgraph "Plugin Layer (plugin.ts)"
        ToolDef["Tool Definition<br/>api.registerTool()"]
        ExecuteFunc["execute() function<br/>Lines 228-245"]
        FetchApi["fetchApi() helper<br/>Lines 167-185"]
    end
    
    subgraph "Context Injection"
        ToolContext["ToolContext<br/>{sessionKey, agentId}"]
        UserIdMap["userId = ctx.agentId || fallbackUserId<br/>sessionKey = ctx.sessionKey || 'default'"]
    end
    
    subgraph "HTTP Layer"
        HTTPRequest["HTTP POST<br/>to baseUrl + '/tabs'"]
        JSONPayload["JSON body:<br/>{url, userId, sessionKey}"]
    end
    
    subgraph "REST API Server (server.js)"
        ExpressEndpoint["Express Route<br/>POST /tabs"]
        ServerResponse["JSON Response<br/>{tabId, url, snapshot}"]
    end
    
    subgraph "Response Transformation"
        ToToolResult["toToolResult() helper<br/>Lines 187-191"]
        ToolResultFormat["ToolResult format<br/>{content: [{type: 'text',<br/>text: JSON.stringify(data)}]}"]
    end
    
    Agent --> ToolCall
    ToolCall --> ToolDef
    ToolDef --> ExecuteFunc
    ExecuteFunc --> ToolContext
    ToolContext --> UserIdMap
    UserIdMap --> FetchApi
    FetchApi --> HTTPRequest
    HTTPRequest --> JSONPayload
    JSONPayload --> ExpressEndpoint
    ExpressEndpoint --> ServerResponse
    ServerResponse --> ToToolResult
    ToToolResult --> ToolResultFormat
    ToolResultFormat --> Agent
```

**Sources:** [plugin.ts:167-191](), [plugin.ts:217-245]()

## Tool-to-REST Mapping

This diagram maps the high-level tool names to the specific REST endpoints they consume.

```mermaid
graph LR
    subgraph "OpenClaw Tool Layer"
        CreateTab["camofox_create_tab"]
        Snapshot["camofox_snapshot"]
        Click["camofox_click"]
        Type["camofox_type"]
        Navigate["camofox_navigate"]
        Scroll["camofox_scroll"]
        Screenshot["camofox_screenshot"]
        CloseTab["camofox_close_tab"]
        ListTabs["camofox_list_tabs"]
        ImportCookies["camofox_import_cookies"]
    end
    
    subgraph "REST API Endpoints (server.js)"
        PostTabs["POST /tabs"]
        GetSnapshot["GET /tabs/:id/snapshot"]
        PostClick["POST /tabs/:id/click"]
        PostType["POST /tabs/:id/type"]
        PostNavigate["POST /tabs/:id/navigate"]
        PostScroll["POST /tabs/:id/scroll"]
        GetScreenshot["GET /tabs/:id/screenshot"]
        DeleteTab["DELETE /tabs/:id"]
        GetTabs["GET /tabs"]
        PostCookies["POST /sessions/:userId/cookies"]
    end
    
    CreateTab --> PostTabs
    Snapshot --> GetSnapshot
    Click --> PostClick
    Type --> PostType
    Navigate --> PostNavigate
    Scroll --> PostScroll
    Screenshot --> GetScreenshot
    CloseTab --> DeleteTab
    ListTabs --> GetTabs
    ImportCookies --> PostCookies
```

**Sources:** [plugin.ts:217-463]()

## Context Injection Pattern

All tools follow a consistent pattern for injecting user context from OpenClaw's `ToolContext` into API requests. This ensures tab isolation per agent and groups tabs by conversation/task.

```mermaid
graph TB
    subgraph "OpenClaw Context"
        SessionKey["ctx.sessionKey<br/>(conversation/task ID)"]
        AgentId["ctx.agentId<br/>(agent identifier)"]
    end
    
    subgraph "Mapping Logic (plugin.ts)"
        UserIdMap["userId = ctx.agentId || fallbackUserId"]
        SessionKeyMap["sessionKey = ctx.sessionKey || 'default'"]
    end
    
    subgraph "API Parameters"
        UserIdParam["userId query param<br/>or body field"]
        SessionKeyParam["sessionKey body field<br/>(for tab creation)"]
    end
    
    AgentId --> UserIdMap
    SessionKey --> SessionKeyMap
    UserIdMap --> UserIdParam
    SessionKeyMap --> SessionKeyParam
```

**Sources:** [plugin.ts:229-230](), [plugin.ts:252](), [plugin.ts:272]()

---

## camofox_create_tab

Creates a new browser tab using the Camoufox anti-detection engine. This is the primary entry point for browser automation tasks. The tool description explicitly marks it as `PREFERRED` to encourage agents to use Camoufox instead of built-in Chrome-based tools to bypass bot detection on sites like Google, Amazon, and LinkedIn.

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `url` | string | Yes | Initial URL to navigate to after tab creation |

### Implementation Details

The tool executes a `POST /tabs` request with the URL and injected context:

```javascript
const result = await fetchApi(baseUrl, "/tabs", {
  method: "POST",
  body: JSON.stringify({ ...params, userId, sessionKey }),
});
```

The REST API creates a new Playwright page within an isolated `BrowserContext` (keyed by `userId`), navigates to the URL, and builds element refs from the accessibility snapshot.

**Sources:** [plugin.ts:218-245]()

---

## camofox_snapshot

Retrieves the current accessibility snapshot of a tab, including regenerated element refs (`e1`, `e2`, etc.) for all interactive elements. This is the primary mechanism for agents to understand page content.

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `tabId` | string | Yes | Tab identifier returned by `camofox_create_tab` |

### Implementation Details

The tool executes a `GET /tabs/:id/snapshot?userId=:userId` request. The `userId` is automatically injected from `ctx.agentId`.

```javascript
const result = await fetchApi(baseUrl, `/tabs/${tabId}/snapshot?userId=${userId}`);
```

**Sources:** [plugin.ts:247-264]()

---

## camofox_click

Clicks an element in a browser tab. Supports targeting by element ref (preferred) or CSS selector (fallback).

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `tabId` | string | Yes | Tab identifier |
| `ref` | string | No | Element ref from snapshot (e.g., `"e1"`) |
| `selector` | string | No | CSS selector (alternative to ref) |

### Implementation Details

The tool executes a `POST /tabs/:id/click` request:

```javascript
const result = await fetchApi(baseUrl, `/tabs/${tabId}/click`, {
  method: "POST",
  body: JSON.stringify({ ...rest, userId }),
});
```

**Sources:** [plugin.ts:266-287]()

---

## camofox_type

Types text into an element. Used for filling forms and search boxes.

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `tabId` | string | Yes | Tab identifier |
| `text` | string | Yes | Text to type into the element |
| `ref` | string | No | Element ref from snapshot (e.g., `"e3"`) |
| `selector` | string | No | CSS selector (alternative to ref) |
| `pressEnter` | boolean | No | Press Enter after typing (default: false) |

### Implementation Details

The tool executes a `POST /tabs/:id/type` request:

```javascript
const result = await fetchApi(baseUrl, `/tabs/${tabId}/type`, {
  method: "POST",
  body: JSON.stringify({ ...rest, userId }),
});
```

**Sources:** [plugin.ts:289-312]()

---

## camofox_navigate

Navigates a tab to a URL or executes a search macro. This supports 14 predefined search shortcuts.

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `tabId` | string | Yes | Tab identifier |
| `url` | string | No | Direct URL to navigate to |
| `macro` | string | No | Search macro name (e.g., `"@google_search"`) |
| `query` | string | No | Search query when using a macro |

### Supported Macros

Macros are expanded using the logic in `lib/macros.js`. Examples include:
- `@google_search`: `https://www.google.com/search?q={query}`
- `@youtube_search`: `https://www.youtube.com/results?search_query={query}`
- `@amazon_search`: `https://www.amazon.com/s?k={query}`
- `@reddit_search`: `https://www.reddit.com/search.json?q={query}&limit=25`

**Sources:** [plugin.ts:314-355](), [tests/unit/macros.test.js:7-21]()

---

## camofox_scroll

Scrolls the page in a specified direction.

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `tabId` | string | Yes | Tab identifier |
| `direction` | string | Yes | `"up"`, `"down"`, `"left"`, or `"right"` |
| `amount` | number | No | Pixels to scroll |

### Implementation Details

The tool executes a `POST /tabs/:id/scroll` request:

```javascript
const result = await fetchApi(baseUrl, `/tabs/${tabId}/scroll`, {
  method: "POST",
  body: JSON.stringify({ ...rest, userId }),
});
```

**Sources:** [plugin.ts:357-378]()

---

## camofox_screenshot

Captures a full-page screenshot as a PNG. Returns the image in OpenClaw's image content block format.

### Implementation Details

The tool fetches binary data and converts it to base64 for the agent:

```javascript
const url = `${baseUrl}/tabs/${tabId}/screenshot?userId=${userId}`;
const res = await fetch(url);
const arrayBuffer = await res.arrayBuffer();
const base64 = Buffer.from(arrayBuffer).toString("base64");
return {
  content: [{ type: "image", data: base64, mimeType: "image/png" }],
};
```

**Sources:** [plugin.ts:380-411]()

---

## camofox_import_cookies

Imports a Netscape-formatted cookie file into the user's browser session. **Requires `CAMOFOX_API_KEY` to be set.**

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `cookieFile` | string | Yes | Path to the Netscape cookie file on disk |

### Implementation Details

The tool reads the file using `lib/cookies.js` and sends the parsed cookies to the session endpoint:

```javascript
const cookies = await readCookieFile(params.cookieFile);
const result = await fetchApi(baseUrl, `/sessions/${userId}/cookies`, {
  method: "POST",
  body: JSON.stringify({ cookies }),
});
```

**Sources:** [plugin.ts:444-463]()

---

## Response Transformation

All tools except `camofox_screenshot` use the `toToolResult()` helper to transform REST API JSON responses into OpenClaw's `ToolResult` format:

```javascript
function toToolResult(data: unknown): ToolResult {
  return {
    content: [{ type: "text", text: JSON.stringify(data, null, 2) }],
  };
}
```

**Sources:** [plugin.ts:187-191]()

---

# Page: Plugin Configuration

# Plugin Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/config.js](lib/config.js)
- [openclaw.plugin.json](openclaw.plugin.json)

</details>



This page documents the configuration schema and options for the OpenClaw plugin integration of camofox-browser. Configuration controls server connectivity, port binding, resource limits, and automatic server lifecycle management.

For information about how the plugin manages the server process lifecycle (auto-start behavior, health checks), see [Server Lifecycle Management](#5.5). For details on the plugin's tool definitions and their parameters, see [Tool Reference](#5.2). For general plugin architecture, see [Plugin Overview](#5.1).

---

## Configuration Schema

The plugin defines a comprehensive configuration schema in `openclaw.plugin.json`. These properties control both the OpenClaw plugin behavior and the parameters passed to the underlying `camofox-browser` server.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `url` | `string` | - | Camoufox browser server URL. [openclaw.plugin.json:33-36]() |
| `port` | `number` | `9377` | Server port used if `url` is not set. [openclaw.plugin.json:37-41]() |
| `autoStart` | `boolean` | `true` | Auto-start the server with the Gateway. [openclaw.plugin.json:42-46]() |
| `maxSessions` | `number` | `5` | Max concurrent browser sessions. [openclaw.plugin.json:47-51]() |
| `maxTabsPerSession` | `number` | `3` | Max tabs per session. [openclaw.plugin.json:52-56]() |
| `sessionTimeoutMs` | `number` | `600000` | Session inactivity timeout (10 mins). [openclaw.plugin.json:57-61]() |
| `browserIdleTimeoutMs`| `number` | `300000` | Kill browser after idle (5 mins). [openclaw.plugin.json:62-66]() |
| `maxOldSpaceSize` | `number` | `128` | Node.js V8 heap limit in MB. [openclaw.plugin.json:67-71]() |
| `apiKey` | `string` | - | Secret for cookie import (CAMOFOX_API_KEY). [openclaw.plugin.json:72-75]() |
| `accessKey` | `string` | - | Global Bearer token (CAMOFOX_ACCESS_KEY). [openclaw.plugin.json:76-79]() |
| `crashReportEnabled` | `boolean` | `true` | Enable anonymized telemetry. [openclaw.plugin.json:80-84]() |

**Sources:** [openclaw.plugin.json:30-92](), [lib/config.js:51-73]()

---

## Data Flow: From Config to Code

The configuration flows from the `openclaw.plugin.json` schema definition through the OpenClaw Gateway into the plugin's `register` function, which then initializes the server subprocess.

### Configuration Lifecycle Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Configures Plugin"]
        Limits["Resource Limits"]
    end

    subgraph "Code Entity Space"
        JSON["openclaw.plugin.json"]
        Plugin["plugin.ts [register]"]
        Config["lib/config.js [loadConfig]"]
        Server["server.js"]
        
        User --> JSON
        JSON -- "Schema Validation" --> Plugin
        Plugin -- "Process Env Mapping" --> Server
        Server -- "Initialization" --> Config
        Config -- "Applies" --> Limits
    end
```
**Sources:** [openclaw.plugin.json:30-92](), [lib/config.js:49-126]()

---

## Key Configuration Properties

### Connectivity: url and port
The `url` property specifies the full HTTP endpoint. If omitted, the plugin constructs the URL using `http://localhost:${port}`.

- **Usage**: When `autoStart` is `true`, the plugin ensures the server is listening on the specified `port`. [openclaw.plugin.json:37-41]()
- **Implementation**: The `port` is passed to the server via the `CAMOFOX_PORT` environment variable. [lib/config.js:51]()

### Lifecycle: autoStart
Controls whether the plugin manages the `server.js` process.
- **True (Default)**: Plugin checks for a running instance; if none exists, it spawns a new process. [openclaw.plugin.json:42-46]()
- **False**: Plugin acts as a pure client to an existing remote/external server.

### Resource Constraints: maxSessions and maxTabsPerSession
These settings prevent resource exhaustion by limiting the browser hierarchy.
- **maxSessions**: Maps to `MAX_SESSIONS` in `lib/config.js`. Default is 5 for the plugin but 50 for the standalone server. [openclaw.plugin.json:47-51](), [lib/config.js:68]()
- **maxTabsPerSession**: Maps to `MAX_TABS_PER_SESSION`. Default is 3 for the plugin. [openclaw.plugin.json:52-56](), [lib/config.js:69]()

### Timeouts: sessionTimeoutMs and browserIdleTimeoutMs
- **sessionTimeoutMs**: Time before an inactive session is reaped. [lib/config.js:66]()
- **browserIdleTimeoutMs**: Time the browser process stays alive with zero active sessions. [lib/config.js:73]()

---

## Implementation Details

The configuration is loaded and parsed in `lib/config.js`. This module centralizes all `process.env` access for auditability.

### Environment Mapping Table

| Plugin Config Key | Environment Variable | Server Logic Entity |
|-------------------|----------------------|----------------------|
| `port` | `CAMOFOX_PORT` | `config.port` [lib/config.js:51]() |
| `maxSessions` | `MAX_SESSIONS` | `config.maxSessions` [lib/config.js:68]() |
| `sessionTimeoutMs`| `SESSION_TIMEOUT_MS` | `config.sessionTimeoutMs` [lib/config.js:66]() |
| `accessKey` | `CAMOFOX_ACCESS_KEY` | `config.accessKey` [lib/config.js:58]() |

**Sources:** [lib/config.js:49-126]()

---

## Telemetry and Crash Reporting

The plugin includes an anonymized telemetry system for identifying failure patterns. This is configured via `crashReportEnabled` and `crashReportUrl`.

```mermaid
graph LR
    subgraph "Client Side"
        Reporter["lib/reporter.js"]
        Config["crashReportEnabled"]
    end
    
    subgraph "Relay"
        Worker["Cloudflare Worker [index.ts]"]
    end

    subgraph "Storage"
        GitHub["GitHub Issues / Triage"]
    end

    Config -->|"Checks"| Reporter
    Reporter -->|"Anonymized Payload"| Worker
    Worker -->|"Automated Triage"| GitHub
```
**Sources:** [openclaw.plugin.json:93-118](), [lib/config.js:120-124]()

### Data Collection Policy
The system is designed with a "paranoid anonymization" pipeline:
- **Collected**: Error types, anonymized stack traces, HMAC-hashed private domains. [openclaw.plugin.json:103-109]()
- **Never Collected**: Page content, DOM, cookies, tokens, or full URLs with paths/params. [openclaw.plugin.json:110-116]()

---

## UI Hints and Placeholders

The `openclaw.plugin.json` file provides `uiHints` to ensure a consistent experience across different OpenClaw interfaces (CLI, Web UI).

| Property | Label | Placeholder |
|----------|-------|-------------|
| `maxSessions` | "Max Sessions" | "5" |
| `maxTabsPerSession` | "Max Tabs per Session" | "3" |
| `sessionTimeoutMs` | "Session Timeout (ms)" | "600000" |

**Sources:** [openclaw.plugin.json:119-166]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin.ts](plugin.ts)
- [scripts/exec.js](scripts/exec.js)
- [scripts/plugin.js](scripts/plugin.js)
- [scripts/plugin.test.js](scripts/plugin.test.js)
- [tests/e2e/globalSetup.js](tests/e2e/globalSetup.js)
- [tests/helpers/test-env.js](tests/helpers/test-env.js)
- [tests/unit/macros.test.js](tests/unit/macros.test.js)

</details>



This page documents the command-line interface (CLI) commands provided by the `camofox-browser` OpenClaw plugin. These commands allow users to manage the Camoufox server lifecycle, inspect server status, and manage browser tabs from the terminal.

For information about the plugin's tool-based API (for AI agent consumption), see [Tool Reference](#5.2). For configuration options, see [Plugin Configuration](#5.3).

## Overview

The `camofox-browser` plugin registers CLI commands under the `openclaw camofox` namespace when loaded as an OpenClaw plugin. These commands operate by either managing a plugin-spawned server process or communicating with an external server via HTTP.

The CLI system is implemented through two registration mechanisms in `plugin.ts`:
1. **`registerCommand`** [plugin.ts:435-477]() — Simple command handler for basic operations.
2. **`registerCli`** [plugin.ts:538-661]() — Full CLI integration with subcommands and options using `commander.js`.

Both mechanisms provide overlapping functionality, with `registerCli` offering richer command options and help text.

**Sources:** [plugin.ts:435-661]()

## Command Architecture

The following diagram illustrates how CLI commands flow through the plugin architecture to control the server:

**CLI Command Data Flow**
```mermaid
graph TB
    User["User Terminal<br/>$ openclaw camofox status"]
    
    subgraph "OpenClaw CLI Framework"
        Commander["commander.js<br/>program.command()"]
        CliContext["CliContext<br/>{program, config, logger}"]
    end
    
    subgraph "Plugin CLI Registration"
        RegisterCli["api.registerCli()<br/>plugin.ts:538-661"]
        CommandHandlers["Command Action Handlers<br/>status/start/stop/configure/tabs"]
    end
    
    subgraph "Server Communication Layer"
        FetchApi["fetchApi()<br/>plugin.ts:167-185"]
        CheckServer["checkServerRunning()<br/>plugin.ts:158-165"]
        StartServer["startServer()<br/>plugin.ts:114-156"]
    end
    
    subgraph "Server Process"
        ServerProcess["serverProcess: ChildProcess<br/>plugin.ts:112"]
        RestAPI["REST API<br/>http://localhost:9377"]
    end
    
    User --> Commander
    Commander --> CliContext
    CliContext --> RegisterCli
    RegisterCli --> CommandHandlers
    
    CommandHandlers --> FetchApi
    CommandHandlers --> CheckServer
    CommandHandlers --> StartServer
    
    FetchApi --> RestAPI
    CheckServer --> RestAPI
    StartServer --> ServerProcess
    ServerProcess --> RestAPI
```

**Sources:** [plugin.ts:112-185](), [plugin.ts:538-661]()

## Command Reference

### `openclaw camofox status`

Displays the current status of the Camoufox server, including health information, active tab count, and whether the server is managed by the plugin.

**Implementation:** [plugin.ts:545-566]()

**Behavior:**
1. Attempts to fetch server health via `GET /health` endpoint using `fetchApi` [plugin.ts:167-185]().
2. If successful, displays:
   - Server status (typically "ok").
   - Server URL (e.g., `http://localhost:9377`).
   - Browser engine name (e.g., "camoufox").
   - Number of active tabs.
   - Whether the server is plugin-managed (`serverProcess !== null`).
3. If unreachable, displays an error message with a hint to run the `start` command.

**Sources:** [plugin.ts:545-566](), [plugin.ts:167-185]()

---

### `openclaw camofox start`

Starts the Camoufox server if it is not already running. The plugin spawns a new Node.js process using the `launchServer` utility.

**Implementation:** [plugin.ts:568-588]()

**Behavior:**
1. Checks if a plugin-managed server process already exists [plugin.ts:571]().
2. Checks if an external server is already running at the configured URL using `checkServerRunning` [plugin.ts:574]().
3. If neither exists, calls `startServer()` [plugin.ts:114-156]():
   - Loads configuration via `loadConfig()` [plugin.ts:120]().
   - Invokes `launchServer()` with environment variables like `MAX_SESSIONS` and `SESSION_TIMEOUT_MS` [plugin.ts:122-126]().
   - Waits up to 15 seconds (polling every 500ms) for the server to respond to the `/health` endpoint [plugin.ts:142-153]().
4. Stores process reference in `serverProcess` global variable [plugin.ts:112]().

**Sources:** [plugin.ts:112-156](), [plugin.ts:568-588]()

---

### `openclaw camofox stop`

Stops a plugin-managed Camoufox server process. Does not affect externally-managed servers.

**Implementation:** [plugin.ts:590-601]()

**Behavior:**
1. Checks if the `serverProcess` reference exists [plugin.ts:592]().
2. If it exists, calls `serverProcess.kill()` to send a termination signal [plugin.ts:594]().
3. Sets `serverProcess = null` [plugin.ts:595]().
4. If no managed process exists, displays an informational message.

**Sources:** [plugin.ts:590-601]()

---

### `openclaw camofox configure`

Displays current configuration and instructions for modifying plugin settings in `openclaw.json`.

**Implementation:** [plugin.ts:603-631]()

**Behavior:**
1. Displays current runtime configuration (URL, Port, Auto-start) [plugin.ts:606-611]().
2. Shows an example `openclaw.json` configuration snippet [plugin.ts:613-623]().
3. Provides instructions for disabling built-in browser tools to use camofox exclusively [plugin.ts:625-630]().

**Sources:** [plugin.ts:603-631]()

---

### `openclaw camofox tabs`

Lists all active browser tabs across all users, or filtered by a specific user ID.

**Implementation:** [plugin.ts:633-657]()

**Syntax:**
```bash
openclaw camofox tabs [--user <userId>]
```

**Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--user <userId>` | Filter tabs by user ID | No |

**Behavior:**
1. Constructs the endpoint: `/tabs` or `/tabs?userId=<userId>` [plugin.ts:638-639]().
2. Fetches the tab list via `fetchApi()` [plugin.ts:640]().
3. Iterates through the returned `tabs` array and displays information in a list format [plugin.ts:647-654]().

**Sources:** [plugin.ts:633-657]()

## Command vs CLI Registration

The plugin implements two command registration patterns that provide overlapping functionality:

**CLI Registration Comparison**
```mermaid
graph LR
    subgraph "Simple Command Registration"
        RegCmd["api.registerCommand()<br/>plugin.ts:435-477"]
        SimpleHandler["Single handler function<br/>Switch on args[0]"]
    end
    
    subgraph "Advanced CLI Registration"
        RegCli["api.registerCli()<br/>plugin.ts:538-661"]
        SubCommands["Individual subcommands<br/>with .action() handlers"]
    end
    
    subgraph "Shared Implementation"
        StartSrv["startServer()<br/>plugin.ts:114-156"]
        CheckSrv["checkServerRunning()<br/>plugin.ts:158-165"]
        FetchAPI["fetchApi()<br/>plugin.ts:167-185"]
    end
    
    RegCmd --> SimpleHandler
    RegCli --> SubCommands
    
    SimpleHandler --> StartSrv
    SimpleHandler --> CheckSrv
    SimpleHandler --> FetchAPI
    
    SubCommands --> StartSrv
    SubCommands --> CheckSrv
    SubCommands --> FetchAPI
```

**Comparison:**

| Feature | `registerCommand` | `registerCli` |
|---------|-------------------|---------------|
| Location | [plugin.ts:435-477]() | [plugin.ts:538-661]() |
| Subcommands | Manual parsing of `args[0]` | Native `commander.js` subcommands |
| Help text | Basic description only | Rich descriptions per subcommand |
| Options/flags | Not supported | Supported (e.g., `--user`) |
| Recommended | Legacy/simple use cases | Production use |

**Sources:** [plugin.ts:435-477](), [plugin.ts:538-661]()

## Server Process Management

The CLI commands interact with the server through a global `serverProcess` variable that tracks plugin-managed server instances:

**Server Lifecycle States**
```mermaid
stateDiagram-v2
    [*] --> NoServer: serverProcess = null
    
    NoServer --> Starting: openclaw camofox start
    Starting --> Running: startServer() succeeds
    Starting --> Failed: startServer() fails
    Failed --> NoServer: Error logged
    
    Running --> NoServer: openclaw camofox stop
    Running --> NoServer: Process exits
    Running --> NoServer: Process error
    
    NoServer --> ExternalRunning: External server detected
    ExternalRunning --> ExternalRunning: Commands work via HTTP
```

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `startServer` | [plugin.ts:114-156]() | Spawns process and polls `/health` for 15s. |
| `checkServerRunning` | [plugin.ts:158-165]() | Performs a one-off fetch to `/health`. |
| `launchServer` | [lib/launcher.js]() | Low-level utility to spawn the `ChildProcess`. |

**Sources:** [plugin.ts:112-165](), [plugin.ts:126]()

## HTTP Communication Layer

All CLI commands that query server state use the `fetchApi` helper function to communicate with the REST API:

**CLI to API Communication**
```mermaid
graph TB
    CliCommand["CLI Command<br/>(status/tabs/etc)"]
    
    FetchApi["fetchApi(baseUrl, path, options)<br/>plugin.ts:167-185"]
    
    subgraph "Request Processing"
        BuildURL["Construct URL<br/>baseUrl + path"]
        SetHeaders["Set Content-Type: application/json"]
        SendRequest["fetch() HTTP request"]
    end
    
    subgraph "Response Processing"
        CheckStatus["Check res.ok"]
        ParseJSON["res.json()"]
        ErrorHandler["Throw Error with status text"]
    end
    
    RestEndpoint["REST API Endpoint<br/>/health, /tabs, /tabs/:id"]
    
    CliCommand --> FetchApi
    FetchApi --> BuildURL
    BuildURL --> SetHeaders
    SetHeaders --> SendRequest
    SendRequest --> RestEndpoint
    
    RestEndpoint --> CheckStatus
    CheckStatus -->|res.ok| ParseJSON
    CheckStatus -->|!res.ok| ErrorHandler
    ParseJSON --> CliCommand
    ErrorHandler --> CliCommand
```

**Function Signature:**
```typescript
async function fetchApi(
  baseUrl: string,
  path: string,
  options: RequestInit = {}
): Promise<unknown>
```

**Sources:** [plugin.ts:167-185]()

## Health Check Integration

The plugin registers a health check that integrates with OpenClaw's `openclaw doctor` command via `registerHealthCheck` [plugin.ts:480-512]().

**Health Check Logic:**
1. Checks if the server is running via `checkServerRunning` [plugin.ts:482]().
2. If running, fetches full health details from `/health` [plugin.ts:485]().
3. Returns a `HealthCheckResult` with status `ok`, `warn` (if starting), or `error` [plugin.ts:491-511]().

**Sources:** [plugin.ts:480-512]()

---

# Page: Server Lifecycle Management

# Server Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/images.js](lib/images.js)
- [lib/launcher.js](lib/launcher.js)
- [plugin.ts](plugin.ts)
- [tests/unit/macros.test.js](tests/unit/macros.test.js)

</details>



This document explains how the OpenClaw plugin manages the camofox-browser REST API server process. It covers auto-start behavior, health checks, process spawning, readiness detection, and manual server control through CLI commands.

For information about the plugin's tool registration and API wrapping, see [Plugin Overview](#5.1). For CLI command usage details, see [CLI Commands](#5.4).

---

## Overview

The OpenClaw plugin operates in two distinct server management modes:

**Managed Server Mode**: The plugin spawns and controls a `server.js` child process, monitoring its lifecycle and health. This is the default behavior when `autoStart: true` (default).

**External Server Mode**: The plugin connects to an independently running server instance at a configured URL. Used when `autoStart: false` or when a server is already running at the target URL.

The lifecycle management system handles:
- Process spawning with environment configuration.
- Health check polling to verify readiness.
- Automatic detection of pre-existing servers.
- Process output stream capture and logging.
- Graceful shutdown and cleanup.
- Manual control via CLI commands.

**Sources:** [plugin.ts:1-215](), [lib/launcher.js:1-47]()

---

## Server Lifecycle States

The server transitions through distinct states during its lifecycle, tracked via the `serverProcess` global variable.

```mermaid
stateDiagram-v2
    [*] --> NotStarted: "Plugin loads"
    NotStarted --> CheckingExisting: "autoStart=true"
    NotStarted --> External: "autoStart=false"
    
    CheckingExisting --> AlreadyRunning: "checkServerRunning() → true"
    CheckingExisting --> Spawning: "checkServerRunning() → false"
    
    Spawning --> HealthPolling: "launchServer() → ChildProcess"
    HealthPolling --> Ready: "fetch(/health) → 200 OK"
    HealthPolling --> Failed: "timeout after 15s"
    
    Ready --> Running: "serverProcess !== null"
    AlreadyRunning --> External: "serverProcess === null"
    
    Running --> Stopping: "serverProcess.kill()"
    Stopping --> NotStarted: "exit event"
    
    Running --> NotStarted: "process error/crash"
    External --> CheckingExisting: "manual start command"
    
    Failed --> [*]
```

**State Variables:**
- `serverProcess`: Holds `ChildProcess` reference when managed, `null` otherwise [plugin.ts:112]().
- `port`: Port number from config (default 9377) [plugin.ts:195]().
- `baseUrl`: Constructed URL for health checks [plugin.ts:196]().

**Sources:** [plugin.ts:112-215]()

---

## Auto-Start Mechanism

When the plugin loads, it automatically initiates server startup unless explicitly disabled. The auto-start logic runs asynchronously in an IIFE within the `register` function.

### Auto-Start Flow

```mermaid
sequenceDiagram
    participant Plugin as "register(api)"
    participant Config as "PluginConfig"
    participant Check as "checkServerRunning()"
    participant Start as "startServer()"
    participant Health as "GET /health"
    
    Plugin->>Config: "Read autoStart (default: true)"
    
    alt autoStart === false
        Plugin->>Plugin: "Skip auto-start"
    else autoStart === true (default)
        Plugin->>Check: "await checkServerRunning(baseUrl)"
        Check->>Health: "fetch(`${baseUrl}/health`)"
        
        alt Server already running
            Health-->>Check: "200 OK"
            Check-->>Plugin: "true"
            Plugin->>Plugin: "log: 'already running'"
        else Server not running
            Health-->>Check: "Network error"
            Check-->>Plugin: "false"
            Plugin->>Start: "await startServer(pluginDir, port, log, cfg)"
            Start->>Start: "launchServer({ port, env, nodeArgs })"
            Start->>Start: "Poll /health for 15s"
            Start-->>Plugin: "ChildProcess"
            Plugin->>Plugin: "serverProcess = proc"
        end
    end
```

**Configuration:**
- `autoStart`: Boolean flag, defaults to `true` if not specified [plugin.ts:197]().
- `port`: Defaults to 9377 from `pluginConfig.port` [plugin.ts:195]().
- `baseUrl`: Can be overridden with `pluginConfig.url` [plugin.ts:196]().

**Implementation:**
```typescript
const autoStart = cfg.autoStart !== false; // default true

if (autoStart) {
  (async () => {
    const alreadyRunning = await checkServerRunning(baseUrl);
    if (alreadyRunning) {
      api.log?.info?.(`Camoufox server already running at ${baseUrl}`);
    } else {
      try {
        serverProcess = await startServer(pluginDir, port, api.log, cfg);
      } catch (err) {
        api.log?.error?.(`Failed to auto-start server: ${(err as Error).message}`);
      }
    }
  })();
}
```

**Sources:** [plugin.ts:193-215]()

---

## Process Spawning

The `startServer()` function utilizes `launchServer` to spawn a Node.js child process running `server.js` with configured environment variables and memory limits.

### Spawn Configuration

The `launchServer` function in `lib/launcher.js` handles the low-level process creation using `child_process.spawn`.

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Command | `"node"` | Node.js executable [lib/launcher.js:24]() |
| Args | `[...nodeArgs, serverPath]` | Memory flags and path to `server.js` [lib/launcher.js:23]() |
| `cwd` | `pluginDir` | Working directory for relative paths [lib/launcher.js:25]() |
| `env.CAMOFOX_PORT` | `String(port)` | Port configuration for server [lib/launcher.js:28]() |
| `stdio` | `['ignore', 'pipe', 'pipe']` | Ignore stdin, pipe stdout/stderr [lib/launcher.js:30]() |
| `detached` | `false` | Keep process in parent's process group [lib/launcher.js:31]() |

**Memory Management:**
The plugin can pass `maxOldSpaceSize` from configuration to the Node.js process via `nodeArgs` (e.g., `--max-old-space-size=4096`) [plugin.ts:126]().

**Sources:** [lib/launcher.js:21-45](), [plugin.ts:120-126]()

### Stream Handling

The `launchServer` function captures stdout and stderr streams and pipes them to the plugin's logger:

```javascript
proc.stdout?.on('data', (data) => {
  const msg = data.toString().trim();
  if (msg) log?.info?.(`[server] ${msg}`);
});

proc.stderr?.on('data', (data) => {
  const msg = data.toString().trim();
  if (msg) log?.error?.(`[server] ${msg}`);
});
```

**Sources:** [lib/launcher.js:34-42]()

### Error Handling

The `startServer` function in `plugin.ts` attaches listeners to the returned process to clean up the global `serverProcess` reference:

```typescript
proc.on("error", (err: Error) => {
  log?.error?.(`Server process error: ${err.message}`);
  serverProcess = null;
});

proc.on("exit", (code: number | null) => {
  if (code !== 0 && code !== null) {
    log?.error?.(`Server exited with code ${code}`);
  }
  serverProcess = null;
});
```

**Sources:** [plugin.ts:128-138]()

---

## Health Check & Readiness Detection

After spawning the server process, `startServer()` polls the `/health` endpoint to verify the server is ready to accept requests.

### Health Check Algorithm

```mermaid
flowchart TD
    Start["launchServer() returns ChildProcess"] --> Wait["Wait 500ms"]
    Wait --> Fetch["fetch(`${baseUrl}/health`)"]
    
    Fetch --> CheckResponse{"res.ok?"}
    CheckResponse -->|"Yes (200 OK)"| Success["Log 'server ready'<br/>Return ChildProcess"]
    CheckResponse -->|"No / Error"| CheckRetries{"Retries < 30?"}
    
    CheckRetries -->|"Yes"| Wait
    CheckRetries -->|"No (15s elapsed)"| Failure["proc.kill()<br/>throw Error('failed to start')"]
    
    Success --> End[["Return to caller"]]
    Failure --> End
```

**Polling Configuration:**
- **Max retries**: 30 attempts [plugin.ts:142]().
- **Interval**: 500ms between attempts [plugin.ts:143]().
- **Total timeout**: 15 seconds (30 × 500ms) [plugin.ts:155]().
- **Success condition**: `res.ok` (HTTP 200) [plugin.ts:146]().

**Implementation:**
```typescript
const baseUrl = `http://localhost:${port}`;
for (let i = 0; i < 30; i++) {
  await new Promise((r) => setTimeout(r, 500));
  try {
    const res = await fetch(`${baseUrl}/health`);
    if (res.ok) {
      log.info(`Camoufox server ready on port ${port}`);
      return proc;
    }
  } catch {
    // Server not ready yet
  }
}
proc.kill();
throw new Error("Server failed to start within 15 seconds");
```

**Sources:** [plugin.ts:140-156]()

---

## Managed vs External Server Modes

The plugin supports two operational modes based on server process ownership.

### Mode Comparison

```mermaid
graph TB
    subgraph ManagedMode["Managed Mode (serverProcess !== null)"]
        M1["Plugin spawns server.js via launchServer"]
        M2["Captures stdout/stderr logs"]
        M3["Monitors exit events"]
        M4["Can call .kill() via CLI stop"]
        M5["Health check 'managed' detail: true"]
        
        M1 --> M2
        M2 --> M3
        M3 --> M4
        M4 --> M5
    end
    
    subgraph ExternalMode["External Mode (serverProcess === null)"]
        E1["Server started independently"]
        E2["Plugin connects via baseUrl"]
        E3["No process level control"]
        E4["CLI stop has no effect"]
        E5["Health check 'managed' detail: false"]
        
        E1 --> E2
        E2 --> E3
        E3 --> E4
        E4 --> E5
    end
    
    AutoStart{"autoStart config"} -->|"true (default)"| Check{"Server already<br/>running?"}
    AutoStart -->|"false"| ExternalMode
    
    Check -->|"No"| ManagedMode
    Check -->|"Yes"| ExternalMode
```

### Detection Logic

The `checkServerRunning()` function determines if an external server is available:

```typescript
async function checkServerRunning(baseUrl: string): Promise<boolean> {
  try {
    const res = await fetch(`${baseUrl}/health`);
    return res.ok;
  } catch {
    return false;
  }
}
```

**Sources:** [plugin.ts:158-165]()

---

## Configuration Reference

### Plugin Configuration Schema

The `PluginConfig` interface defines the available settings in `camofox.config.json` or the OpenClaw plugin configuration [plugin.ts:28-37]().

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `url` | `string` | `http://localhost:${port}` | Base URL for server connection [plugin.ts:196]() |
| `port` | `number` | `9377` | Port for server to bind to [plugin.ts:195]() |
| `autoStart` | `boolean` | `true` | Whether to auto-start server on plugin load [plugin.ts:197]() |
| `maxSessions` | `number` | `undefined` | Passed as `MAX_SESSIONS` env [plugin.ts:122]() |
| `maxTabsPerSession` | `number` | `undefined` | Passed as `MAX_TABS_PER_SESSION` env [plugin.ts:123]() |
| `sessionTimeoutMs` | `number` | `undefined` | Passed as `SESSION_TIMEOUT_MS` env [plugin.ts:124]() |
| `maxOldSpaceSize` | `number` | `undefined` | Passed as `--max-old-space-size` flag [plugin.ts:126]() |

**Sources:** [plugin.ts:28-37](), [plugin.ts:120-126]()

### Environment Variables

When the plugin launches the server, it merges the default configuration from `loadConfig()` with overrides from the plugin settings:

```typescript
const cfg = loadConfig();
const env: Record<string, string> = { ...cfg.serverEnv };
if (pluginCfg?.maxSessions != null) env.MAX_SESSIONS = String(pluginCfg.maxSessions);
// ... other overrides
const proc = launchServer({ pluginDir, port, env, log, nodeArgs: ... });
```

**Sources:** [plugin.ts:120-126](), [lib/launcher.js:21-32]()

---

## Summary

The server lifecycle management system provides:

- **Automatic bootstrap**: Default auto-start behavior minimizes manual setup for users.
- **Managed Lifecycle**: The `startServer` and `launchServer` functions handle the complexities of process spawning and logging.
- **Robust readiness**: A 15-second startup polling window ensures the server is fully initialized before tools are used.
- **Environment Isolation**: Plugin-specific configuration is injected into the server process via environment variables and CLI flags.

**Sources:** [plugin.ts:112-215](), [lib/launcher.js:1-47]()

---

# Page: Anti-Detection Features

# Anti-Detection Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [openclaw.plugin.json](openclaw.plugin.json)

</details>



This document explains how camofox-browser achieves anti-detection capabilities through the Camoufox browser engine. It covers the C++ level fingerprint spoofing mechanism, the layered anti-detection stack, and why this approach is superior to JavaScript-only solutions for bypassing bot detection systems.

For information about the overall browser automation architecture and API endpoints, see [Core Concepts](#3) and [REST API Reference](#4). For deployment strategies, see [Deployment](#7).

---

## Overview

Camofox-browser's anti-detection capabilities stem from its use of **Camoufox**, a Firefox fork that implements fingerprint spoofing at the **C++ implementation level** rather than through JavaScript shims. This fundamental architectural difference allows the system to bypass sophisticated bot detection services like Google reCAPTCHA, Cloudflare, and similar systems that can detect JavaScript-based evasion techniques.

The anti-detection system operates in three layers:
1. **C++ Browser Engine Modifications** (Camoufox core) - modifies browser properties before they're exposed to JavaScript.
2. **Browser Control Layer** (playwright-extra + stealth plugin) - additional JavaScript-level protections.
3. **Deployment Strategy** (version pinning, binary pre-baking) - ensures consistent fingerprints across deployments.

Sources: [README.md:12-13](), [README.md:32-38](), [openclaw.plugin.json:180-184]()

---

## Camoufox Engine Architecture

### What is Camoufox

Camoufox is a Firefox fork that patches the browser's C++ implementation to spoof fingerprinting properties. Unlike traditional anti-detection solutions that inject JavaScript to override browser APIs, Camoufox modifies the underlying C++ code that implements these APIs, making the spoofed values indistinguishable from genuine browser behavior.

```mermaid
graph TB
    subgraph "Traditional Browser Stack"
        JSApp1["JavaScript Application"]
        JSShim["JavaScript Stealth Shims<br/>(puppeteer-stealth, etc.)"]
        BrowserAPI1["Browser APIs<br/>(navigator, WebGL, etc.)"]
        CPPImpl1["C++ Implementation<br/>(Chromium/Firefox)"]
    end
    
    subgraph "Camoufox Stack"
        JSApp2["JavaScript Application"]
        BrowserAPI2["Browser APIs<br/>(navigator, WebGL, etc.)"]
        CamofoxCPP["Modified C++ Implementation<br/>(Camoufox Fork)"]
    end
    
    JSApp1 --> JSShim
    JSShim --> BrowserAPI1
    BrowserAPI1 --> CPPImpl1
    
    JSApp2 --> BrowserAPI2
    BrowserAPI2 --> CamofoxCPP
    
    style JSShim stroke-dasharray: 5 5
```

**Diagram: Traditional JavaScript Shimming vs. Camoufox C++ Modification**

The key advantage: JavaScript running on the page cannot detect the spoofing because the values are native at the C++ level, not patched at runtime. For more details on the engine, see [Camoufox Engine](#6.1).

Sources: [README.md:12-13](), [README.md:36-38]()

### Version Pinning and Fetching

Camofox-browser uses a strict version pinning strategy to ensure reproducible builds. The browser binary is fetched during the `postinstall` phase using `camoufox-js`.

| Component | Mechanism | Purpose |
|-----------|-----------|---------|
| `camoufox-js` | `npx camoufox-js fetch` | Downloads the platform-specific C++ binary (~300MB) |
| `postinstall` | `package.json` hook | Automates binary setup on `npm install` |
| `openclaw.plugin.json` | `runtimeDependencies` | Documents verified platforms (linux-x86_64, macos-aarch64, etc.) |

Sources: [openclaw.plugin.json:180-193](), [README.md:83-94]()

---

## C++ Level Anti-Detection Mechanism

### Modified Browser Properties

Camoufox modifies the following browser properties at the C++ implementation level, ensuring they return spoofed values before JavaScript code can access them. For a deep dive into these mechanisms, see [How Anti-Detection Works](#6.2).

```mermaid
graph LR
    subgraph "C++ Engine Layer (Camoufox)"
        NavProps["navigator Properties<br/>hardwareConcurrency<br/>platform<br/>userAgent"]
        WebGL["WebGL Renderer<br/>Mesa OpenGL/EGL<br/>Renderer strings"]
        Audio["AudioContext<br/>Fingerprinting"]
        Screen["Screen Geometry<br/>Xvfb Virtual Display<br/>width/height"]
        WebRTC["WebRTC<br/>IP leakage prevention"]
    end
    
    subgraph "JavaScript API Layer"
        NavAPI["window.navigator"]
        WebGLAPI["WebGL Context"]
        AudioAPI["AudioContext API"]
        ScreenAPI["window.screen"]
        RTCAPI["RTCPeerConnection"]
    end
    
    NavProps --> NavAPI
    WebGL --> WebGLAPI
    Audio --> AudioAPI
    Screen --> ScreenAPI
    WebRTC --> RTCAPI
```

**Diagram: C++ Properties Modified Before JavaScript Access**

#### 1. Hardware & GPU Emulation
Camoufox utilizes **Mesa OpenGL/EGL** for GPU emulation and **Xvfb** for virtual display management, ensuring that even headless environments present a realistic hardware profile.

#### 2. Screen and Audio
Screen geometry and `AudioContext` fingerprints are spoofed to match realistic consumer devices rather than server-side virtualized hardware.

Sources: [README.md:36-38](), [README.md:42-45](), [openclaw.plugin.json:180-185]()

---

## Comparison with JavaScript Solutions

### Why C++ Spoofing is Superior

Traditional anti-detection tools like `puppeteer-stealth` work by injecting JavaScript code that overrides browser APIs. This approach is increasingly detectable by modern bot management systems. For a detailed breakdown, see [Comparison with JavaScript Solutions](#6.3).

```mermaid
graph TB
    subgraph "JavaScript-Only Detection Scenario"
        BotScript["Bot Detection Script"]
        CheckAPI["Check API Properties"]
        CheckProto["Check Prototype Chain"]
        CheckDescriptor["Check Property Descriptors"]
        
        BotScript --> CheckAPI
        BotScript --> CheckProto
        BotScript --> CheckDescriptor
        
        CheckAPI --> Detected1["Properties modified<br/>after page load"]
        CheckProto --> Detected2["Prototype pollution<br/>visible"]
        CheckDescriptor --> Detected3["Non-native descriptors<br/>detected"]
    end
```

**Diagram: JavaScript-Level Detection Vectors**

| Detection Method | JavaScript Shim (Stealth Plugin) | Camoufox C++ |
|------------------|---------------------------------|--------------|
| Property descriptor check | Often detectable (non-native) | Native descriptor |
| Prototype chain analysis | May show modification | Unmodified prototype |
| Timing attacks | Potential overhead | Native performance |
| Implementation "Tells" | Shims can be detected by `toString()` | Native implementation |

Sources: [README.md:32-38]()

---

## Bot Detection Bypass Capabilities

Camofox-browser successfully bypasses major bot detection systems through its C++ anti-detection approach:

| Detection System | Bypass Status | Mechanism |
|------------------|---------------|-----------|
| **Google / reCAPTCHA** | ✅ Bypassed | C++ navigator & hardware spoofing |
| **Cloudflare** | ✅ Bypassed | Native property descriptors & TLS/HTTP2 fingerprints |
| **Generic Fingerprinting** | ✅ Bypassed | C++ level WebGL/Audio/Canvas spoofing |

The system is used in production by [askjo.ai](https://askjo.ai) for web browsing capabilities, demonstrating its effectiveness at scale against "real web" defenses.

Sources: [README.md:12-13](), [README.md:18-20](), [README.md:42]()

---

## Summary of Anti-Detection Stack

The multi-layered approach combines:
1. **Primary Defense**: Camoufox C++ engine modifications (undetectable by JavaScript).
2. **Secondary Defense**: Integrated `playwright-extra` support for additional stealth plugins.
3. **Consistency Layer**: Automatic locale/timezone synchronization via Proxy + GeoIP logic.

For more information on configuring these features, see [Configuration](#2.3) and [Proxy & GeoIP Management](#9.6).

Sources: [README.md:36-48](), [openclaw.plugin.json:180-184]()

---

# Page: Camoufox Engine

# Camoufox Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [package.json](package.json)
- [plugins/youtube/post-install.sh](plugins/youtube/post-install.sh)
- [scripts/install-plugin-deps.sh](scripts/install-plugin-deps.sh)
- [scripts/postinstall.js](scripts/postinstall.js)

</details>



Camoufox is the core browser engine powering `camofox-browser`. It is a specialized **Firefox fork** that implements anti-detection modifications at the C++ level. This approach allows it to bypass sophisticated bot detection (Cloudflare, Akamai, Datadome) by patching browser internals before JavaScript ever executes.

---

## Engine Architecture & Stack

Camoufox sits at the bottom of the execution stack, providing the execution environment that `camofox-browser` controls via Playwright.

```mermaid
graph TD
    subgraph "Application Layer"
        API["server.js (Express API)"]
        Plugin["plugin.ts (OpenClaw)"]
    end

    subgraph "Automation Layer"
        PWExtra["playwright-extra"]
        PWCore["playwright-core (v1.58.0)"]
        Stealth["puppeteer-extra-plugin-stealth"]
    end

    subgraph "Engine Layer (Camoufox)"
        JSWrapper["camoufox-js (v0.8.5)"]
        Binary["camoufox-bin (Firefox Fork)"]
        CPP["C++ Patches (navigator, WebGL, Audio)"]
    end

    API --> PWExtra
    Plugin --> PWExtra
    PWExtra --> PWCore
    PWExtra --> Stealth
    PWCore --> JSWrapper
    JSWrapper --> Binary
    Binary --> CPP
```

**Sources:** [package.json:124-130](), [server.js:1-10]()

---

## Binary Management & Lifecycle

The engine requires a specific browser binary (~300MB) that is not included in the npm package itself. `camofox-browser` uses two distinct strategies to manage this binary.

### 1. Postinstall Fetching (Local Dev)
For local development, the `postinstall.js` script automates binary retrieval. This script is triggered automatically by `npm install`.

- **Script:** `scripts/postinstall.js` [scripts/postinstall.js:1-62]()
- **Mechanism:** Spawns `npx camoufox-js fetch` [scripts/postinstall.js:43-47]().
- **Environment Handling:** It explicitly deletes `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD` to ensure the binary is fetched even if the environment normally suppresses browser downloads [scripts/postinstall.js:39-40]().
- **Verification:** After fetching, it verifies the existence of `version.json` in the platform-specific cache directory (e.g., `~/.cache/camoufox` on Linux) [scripts/postinstall.js:52-61]().

### 2. Pre-baked Binaries (Docker)
In production Docker environments, the binary is "pre-baked" into the image to ensure instant startup and version consistency.

- **Pinned Version:** `135.0.1` (Release `beta.24`) [Dockerfile:5-6]().
- **Extraction:** The binary is unzipped from a local `dist/` directory into `/root/.cache/camoufox` [Dockerfile:47-52]().
- **Metadata:** A `version.json` is manually written to the cache to satisfy the `camoufox-js` wrapper's runtime checks [Dockerfile:51]().

**Sources:** [package.json:121](), [scripts/postinstall.js:1-62](), [Dockerfile:45-53]()

---

## System Dependencies

As a Firefox fork, Camoufox requires a suite of Linux libraries for rendering, even in headless mode. The engine also relies on software rendering for WebGL to avoid hardware-specific fingerprint leaks.

### Required Libraries
| Category | Packages | Purpose |
| :--- | :--- | :--- |
| **Firefox Core** | `libgtk-3-0`, `libdbus-glib-1-2`, `libxt6` | Windowing and system bus integration |
| **Graphics/WebGL** | `libegl1-mesa`, `libgl1-mesa-dri`, `libgbm1` | Mesa OpenGL for software WebGL rendering |
| **Display** | `xvfb` | Virtual display for "headful-like" anti-detection |
| **Fonts** | `fonts-liberation`, `fonts-noto-color-emoji` | Consistent text/emoji rendering across platforms |

**Sources:** [Dockerfile:10-43]()

---

## Engine Integration Flow

The following diagram illustrates how the `server.js` entry point initializes the Camoufox engine and handles the binary lifecycle.

```mermaid
sequenceDiagram
    participant S as server.js
    participant C as camoufox-js
    participant P as playwright-core
    participant B as camoufox-bin

    Note over S, B: Initialization Phase
    S->>C: launch({ headless: true, ... })
    C->>C: Resolve Binary Path (~/.cache/camoufox)
    C->>P: launch(executablePath, args)
    P->>B: Spawn Process (--remote-debugging-port)
    B-->>P: WebSocket Connection (CDP)
    P-->>S: Browser Instance

    Note over S, B: Runtime Operation
    S->>P: newContext(proxy, userAgent)
    P->>B: Create Isolated Profile
    B->>B: Apply C++ Patches to Context
```

**Sources:** [server.js:1-10](), [Dockerfile:47-52](), [package.json:124-127]()

---

## Version Pinning

To prevent "fingerprint drift" (where a browser update changes the detection profile), the engine version is strictly controlled.

- **NPM Level:** `camoufox-js` is pinned to `^0.8.5` [package.json:124]().
- **Binary Level:** The Docker build uses `CAMOUFOX_VERSION=135.0.1` [Dockerfile:5]().
- **Automation Level:** `playwright-core` is pinned to `^1.58.0` to match the expected CDP (Chrome DevTools Protocol) / Firefox protocol version [package.json:127]().

**Sources:** [package.json:123-132](), [Dockerfile:3-7]()

---

# Page: How Anti-Detection Works

# How Anti-Detection Works

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [plugins/youtube/post-install.sh](plugins/youtube/post-install.sh)
- [scripts/install-plugin-deps.sh](scripts/install-plugin-deps.sh)

</details>



## Purpose and Scope

This document explains the technical mechanisms by which Camoufox provides anti-detection capabilities at the C++ implementation level. It details which browser fingerprinting vectors are spoofed, how the spoofing is implemented before JavaScript execution, and why this approach is effective against bot detection systems. 

Camoufox patches Firefox at the **C++ implementation level**—`navigator.hardwareConcurrency`, WebGL renderers, AudioContext, screen geometry, WebRTC—all spoofed before JavaScript ever sees them. This removes the "tells" associated with JavaScript-based shims or stealth plugins.

**Sources:** [README.md:32-36](), [README.md:42-42]()

---

## Anti-Detection Architecture Layers

The anti-detection system operates at multiple layers, with the critical spoofing occurring at the C++ implementation layer.

### Detection vs. Anti-Detection Stack

```mermaid
graph TB
    subgraph "Bot Detection Systems"
        BotDetector["Bot Detection<br/>(Google, Cloudflare, PerimeterX)"]
        FingerprintJS["JavaScript Fingerprinting<br/>(FingerprintJS, CreepJS)"]
    end
    
    subgraph "JavaScript API Layer"
        NavigatorAPI["navigator.*<br/>hardwareConcurrency<br/>deviceMemory"]
        WebGLAPI["WebGL API<br/>getParameter()<br/>getSupportedExtensions()"]
        AudioAPI["AudioContext API<br/>createOscillator()"]
        ScreenAPI["Screen API<br/>screen.width/height"]
        WebRTCAPI["WebRTC API<br/>RTCPeerConnection"]
    end
    
    subgraph "C++ Implementation Layer (Camoufox Patches)"
        NavigatorImpl["dom/base/Navigator.cpp<br/>GetHardwareConcurrency()"]
        WebGLImpl["gfx/gl/GLContext.cpp<br/>Renderer string generation"]
        AudioImpl["dom/media/webaudio/<br/>AudioContext spoofing"]
        ScreenImpl["widget/screen/<br/>Screen geometry calculation"]
        WebRTCImpl["media/webrtc/<br/>Local IP enumeration"]
    end
    
    subgraph "Infrastructure Layer"
        MesaGL["Mesa OpenGL/EGL<br/>(Software Rendering)"]
        Xvfb["Xvfb Virtual Display<br/>(Screen Emulation)"]
    end
    
    BotDetector --> FingerprintJS
    FingerprintJS --> NavigatorAPI
    FingerprintJS --> WebGLAPI
    FingerprintJS --> AudioAPI
    
    NavigatorAPI -.reads.-> NavigatorImpl
    WebGLAPI -.reads.-> WebGLImpl
    AudioAPI -.reads.-> AudioImpl
    
    WebGLImpl --> MesaGL
    ScreenImpl --> Xvfb
```

**Sources:** [README.md:32-38](), [Dockerfile:26-32]()

---

## Spoofed Fingerprinting Vectors

Camoufox patches Firefox at the C++ level to spoof the following vectors:

| Vector | JavaScript API | C++ Implementation | Role in camofox-browser |
|--------|---------------|-------------------|-------------------------|
| **Hardware Concurrency** | `navigator.hardwareConcurrency` | `dom/base/Navigator.cpp` | Bypasses CPU-count detection [README.md:36]() |
| **WebGL Renderer** | `gl.getParameter(RENDERER)` | `gfx/gl/GLContext.cpp` | Spoofs GPU signature [README.md:36]() |
| **AudioContext** | `AudioContext.createOscillator()` | `dom/media/webaudio/` | Prevents audio fingerprinting [README.md:36]() |
| **Screen Geometry** | `screen.width`, `screen.height` | `widget/screen/` | Spoofs desktop dimensions [README.md:36]() |
| **WebRTC Local IPs** | `RTCPeerConnection` | `media/webrtc/` | Prevents IP leakage [README.md:36]() |
| **GPU Emulation** | N/A | `libegl1-mesa` | Software rendering via llvmpipe [Dockerfile:26-30]() |
| **Virtual Display** | N/A | `xvfb` | Provides a "real" display context [Dockerfile:31-32]() |

**Sources:** [README.md:36-36](), [Dockerfile:26-32]()

---

## C++ Level Spoofing Mechanism

### GPU and Display Emulation

In headless environments (like Docker or VPS), browsers often fail WebGL tests or report 0x0 screen dimensions. Camofox-browser addresses this via system-level dependencies:

1.  **Mesa OpenGL/EGL (`libegl1-mesa`, `libgl1-mesa-dri`):** These provide software rendering via `llvmpipe`. Without these, Firefox cannot create WebGL contexts, which is a major bot detection signal. [Dockerfile:26-30]()
2.  **Xvfb (X Virtual Framebuffer):** This runs Camoufox as if it were on a real desktop, providing valid screen geometry and windowing signals that bot detectors expect from human users. [Dockerfile:31-32]()

### Profile-based Configuration

When the browser launches, it uses a specific version and release of the Camoufox engine (e.g., Version 135.0.1, Release beta.24). The C++ patches ensure that even if the underlying hardware is a shared VPS or a Docker container, the values reported to the web are consistent with a real consumer device.

**Sources:** [Dockerfile:5-7](), [Dockerfile:26-32](), [README.md:12-13]()

---

## Integration with camofox-browser

The camofox-browser REST API server manages the lifecycle of these spoofed instances.

### Dependency Chain

```mermaid
graph TB
    subgraph "camofox-browser (Node.js)"
        Server["server.js<br/>Express API"]
        Config["camofox.config.json<br/>Plugin/Browser Config"]
    end
    
    subgraph "Browser Wrapper"
        CamoufoxJS["camoufox-js<br/>NPM Wrapper"]
        Playwright["Playwright<br/>Automation Protocol"]
    end
    
    subgraph "System Binaries"
        CamoufoxBin["camoufox-bin<br/>(Firefox Fork)"]
        YtDlp["yt-dlp<br/>(YouTube Helper)"]
    end
    
    subgraph "C++ Patches"
        NavigatorPatch["Navigator.cpp"]
        GLPatch["GLContext.cpp"]
    end
    
    Server --> CamoufoxJS
    CamoufoxJS --> CamoufoxBin
    CamoufoxBin --> NavigatorPatch
    CamoufoxBin --> GLPatch
    Server -.uses.-> YtDlp
```

**Binary Fetching:** The system uses a `postinstall` hook and a `Makefile` to fetch the specific Camoufox binary (`camoufox-bin`) and required tools like `yt-dlp` into the `dist/` directory for fast deployment. [README.md:92-95](), [Dockerfile:45-56]()

**Sources:** [README.md:87-95](), [Dockerfile:45-56](), [Dockerfile:64-68]()

---

## Detection Layer Bypass

### Why C++ Spoofing Works

| Detection Technique | JavaScript Solution | C++ Solution (Camoufox) |
|--------------------|--------------------|------------------------|
| **Prototype Inspection** | Detectable - `navigator` properties modified | Undetectable - Native implementation |
| **Property Descriptor** | Detectable - shows wrappers/proxies | Undetectable - Native descriptors |
| **toString() Check** | Detectable - `function() { [native code] }` is faked | Undetectable - Actually native |
| **Timing Analysis** | Detectable - Shims add overhead | Undetectable - Native execution speed |

**Real-World Effectiveness:**
By patching at the C++ level, Camoufox bypasses major bot management platforms:
*   **Google:** Evades reCAPTCHA and Search bot detection. [README.md:42]()
*   **Cloudflare:** Bypasses Turnstile and WAF challenges. [README.md:42]()
*   **PerimeterX/DataDome:** Evades behavioral and technical fingerprinting. [README.md:42]()

**Sources:** [README.md:34-42]()

---

## Browser Engine Configuration

### Launch Process

The server initializes the anti-detection environment through the following steps:

1.  **Environment Sanitization:** The `postinstall` script ensures `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD` is handled to prevent missing binaries. [README.md:92-95]()
2.  **Plugin Dependency Injection:** The `scripts/install-plugin-deps.sh` script reads `camofox.config.json` and installs system-level packages (like `apt` dependencies) required by active plugins. [scripts/install-plugin-deps.sh:1-63]()
3.  **Binary Execution:** The Node.js server (`server.js`) launches the `camoufox-bin` via `camoufox-js`. [Dockerfile:78-78]()
4.  **C++ Initialization:** The patched Firefox engine initializes, applying the spoofed hardware and graphics profiles before any page content or third-party scripts are loaded.

**Sources:** [README.md:92-95](), [scripts/install-plugin-deps.sh:12-24](), [Dockerfile:78-78]()

---

## Technical Comparison with JavaScript Solutions

| Vector | JS Stealth Plugins | Camoufox C++ |
|--------|-------------------|--------------|
| **Navigator** | Proxy/Object.defineProperty | Native C++ override |
| **WebGL** | Overwriting `getParameter` | Patched `GLContext` |
| **Audio** | Intercepting `AudioContext` | Patched `webaudio` engine |
| **WebRTC** | Disabling or JS shims | Native IP enumeration block |
| **Performance** | Measurable JS overhead | Zero overhead (native) |

**Key Advantage:** JavaScript-based solutions "become the fingerprint" because the act of hiding is itself detectable. Camoufox avoids this by making the spoofed values indistinguishable from the real native values of a consumer Firefox installation.

**Sources:** [README.md:34-36]()

---

# Page: Comparison with JavaScript Solutions

# Comparison with JavaScript Solutions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package-lock.json](package-lock.json)

</details>



## Purpose and Scope

This page analyzes the technical differences between JavaScript-based browser stealth solutions and C++ level anti-detection implemented in the Camoufox engine. It explains why `camofox-browser` uses a layered approach combining both technologies, and details the detection vectors that each approach can and cannot address. For information about how Camoufox's C++ anti-detection features work internally, see [How Anti-Detection Works](#6.2). For an overview of the Camoufox engine itself, see [Camoufox Engine](#6.1).

---

## JavaScript-Based Stealth Solutions

### Common JavaScript Approaches

JavaScript-based browser stealth operates by **runtime modification** of browser APIs after the JavaScript engine has initialized but before page scripts execute. The most widely deployed implementation is `puppeteer-extra-plugin-stealth`, which `camofox-browser` includes as one layer of its defense stack [package-lock.json:19]().

**Technology Stack Integration:**

```mermaid
graph TB
    subgraph "Browser Automation Layer"
        PlaywrightCore["playwright-core<br/>v1.58.0"]
        PlaywrightExtra["playwright-extra<br/>v4.3.6"]
    end
    
    subgraph "JavaScript Stealth Layer"
        StealthPlugin["puppeteer-extra-plugin-stealth<br/>v2.11.2"]
        Evasions["Evasion Scripts<br/>~30 JavaScript patches"]
    end
    
    subgraph "Browser Engine Layer"
        SpiderMonkey["SpiderMonkey Engine<br/>(Firefox/Camoufox)"]
    end
    
    subgraph "Native Code Layer"
        BrowserCore["Browser C++ Core<br/>DOM, WebGL, Navigator"]
    end
    
    PlaywrightExtra --> StealthPlugin
    PlaywrightExtra --> PlaywrightCore
    StealthPlugin --> Evasions
    
    PlaywrightCore --> SpiderMonkey
    
    Evasions -.runtime patches.-> SpiderMonkey
    
    SpiderMonkey --> BrowserCore
    
    BrowserCore -.exposes.-> SpiderMonkey
```

**Sources:** [package-lock.json:15-19](), [README.md:32-38]()

### How JavaScript Stealth Works

The stealth plugin operates by **intercepting and modifying** JavaScript API responses at runtime. Typical evasions include:

| Detection Vector | JavaScript Approach | Implementation Method |
|------------------|---------------------|----------------------|
| `navigator.webdriver` | Set to `false` or `undefined` | Property descriptor override |
| `navigator.plugins` | Inject fake plugin list | Array proxy with mock data |
| `navigator.permissions` | Mock permission states | Function wrapper replacement |
| Chrome detection | Remove `window.chrome` traces | Property deletion |
| Headless detection | Spoof `navigator.userAgent` | String replacement |
| WebGL vendor | Return generic strings | Function hook on `getParameter()` |

These modifications happen **after** the browser engine initializes but **before** page scripts execute, creating a modified JavaScript execution context.

**Sources:** [package-lock.json:19](), [README.md:32-38]()

---

## Limitations of JavaScript Solutions

### Detection Surface Analysis

JavaScript-based stealth solutions are fundamentally limited by their **execution timing** and **scope of access**. They operate at the JavaScript API layer, but browser engines expose fingerprinting data from C++ implementations that JavaScript cannot fully mask without leaving "tells."

```mermaid
graph LR
    subgraph "Page Script Execution"
        PageJS["Page JavaScript<br/>Bot detection code"]
    end
    
    subgraph "JavaScript Stealth Layer"
        StealthPatches["Stealth Plugin Patches<br/>Property overrides<br/>Function wrappers"]
    end
    
    subgraph "JavaScript Engine"
        JSEngine["JS Engine APIs<br/>navigator, WebGL, etc."]
    end
    
    subgraph "C++ Browser Core"
        NativeAPIs["Native Implementations<br/>navigator.hardwareConcurrency<br/>WebGLRenderingContext<br/>AudioContext<br/>Screen geometry"]
    end
    
    PageJS -.queries.-> JSEngine
    StealthPatches -.intercepts.-> JSEngine
    JSEngine -.reads from.-> NativeAPIs
    
    PageJS -.can detect.-> StealthPatches
    PageJS -.timing analysis.-> JSEngine
```

**Sources:** [README.md:32-38]()

### Fundamental Weaknesses

**1. Property Descriptor Inconsistencies**

JavaScript stealth modifies property descriptors, but detection scripts can verify descriptor consistency. Native properties are often non-configurable, whereas JS-patched properties frequently are.

**2. Prototype Chain Inspection**

Stealth plugins wrap functions, leaving detectable traces in the prototype chain. A common check is verifying if `toString()` returns `[native code]` or the source of the wrapper.

**3. Timing Analysis**

Function wrappers introduce measurable overhead. If a call to `navigator.permissions.query` takes significantly longer than expected for a native call, it indicates a proxy or wrapper is present.

**4. Engine-Level Data Leakage**

JavaScript cannot modify data that originates from C++ implementations before it reaches the JavaScript API layer. For example:

- **Hardware Concurrency:** `navigator.hardwareConcurrency` reads from the OS thread count via C++ [README.md:36-38]().
- **WebGL Renderer:** `WEBGL_debug_renderer_info` exposes GPU strings directly from the driver [README.md:36-38]().
- **AudioContext Fingerprints:** Audio processing results depend on DSP implementations in C++ [README.md:36-38]().

**Sources:** [README.md:32-38]()

---

## C++ Level Anti-Detection in Camoufox

### Pre-JavaScript Spoofing Architecture

Camoufox modifies the Firefox browser engine **at the C++ implementation level**, ensuring that spoofed values are baked into the engine before JavaScript APIs are even exposed to the runtime [README.md:12-14]().

```mermaid
graph TB
    subgraph "Camoufox C++ Core"
        NavigatorImpl["nsIDOMNavigator C++<br/>Spoofed properties"]
        WebGLContext["WebGLContext C++<br/>Spoofed renderer strings"]
        AudioContextImpl["AudioContext C++<br/>Spoofed DSP processing"]
        ScreenImpl["nsIDOMScreen C++<br/>Spoofed geometry"]
        WebRTCImpl["WebRTC Stack C++<br/>Spoofed fingerprints"]
    end
    
    subgraph "SpiderMonkey JS Engine"
        NavigatorJS["navigator API"]
        WebGLJS["WebGL API"]
        AudioJS["AudioContext API"]
        ScreenJS["screen API"]
    end
    
    subgraph "Page JavaScript"
        DetectionCode["Bot Detection Scripts"]
    end
    
    NavigatorImpl --> NavigatorJS
    WebGLContext --> WebGLJS
    AudioContextImpl --> AudioJS
    ScreenImpl --> ScreenJS
    WebRTCImpl --> NavigatorJS
    
    NavigatorJS --> DetectionCode
    WebGLJS --> DetectionCode
    AudioJS --> DetectionCode
    ScreenJS --> DetectionCode
    
    DetectionCode -.sees only spoofed values.-> NavigatorJS
```

**Sources:** [README.md:12-14](), [README.md:32-38]()

### Modification Scope

Camoufox's C++ patches target fingerprinting vectors that are impossible to reliably spoof from JavaScript:

| Property/API | C++ Modification | Why JS Cannot Spoof |
|--------------|------------------|---------------------|
| `navigator.hardwareConcurrency` | Returns configurable thread count | JS cannot override OS-level data [README.md:36-38]() |
| WebGL Renderer | Returns generic "Google Inc. (Intel)" | Extension returns C++ strings directly [README.md:36-38]() |
| `AudioContext` fingerprint | Modifies DSP processing | Audio processing happens in native code [README.md:36-38]() |
| Screen geometry | Reports custom resolution | OS window manager data [README.md:36-38]() |
| WebRTC IP leakage | Strips local IPs | Network stack is below JS layer [README.md:36-38]() |

**Sources:** [README.md:36-38]()

---

## Technical Comparison

### Detection Resistance Matrix

| Detection Technique | JavaScript Stealth | Camoufox C++ | Combined (camofox-browser) |
|---------------------|-------------------|--------------|---------------------------|
| `navigator.webdriver` check | ✓ Blocks | N/A | ✓ Blocks |
| Property descriptor validation | ✗ Detectable | ✓ Native | ✓ Native |
| `toString()` inspection | ✗ Shows wrapper | ✓ Native code | ✓ Native code |
| Timing analysis | ✗ Measurable overhead | ✓ No overhead | ✓ No overhead |
| `hardwareConcurrency` | ✗ Cannot modify | ✓ Spoofed at source | ✓ Spoofed at source |
| WebGL renderer string | ✗ Extension bypasses JS | ✓ Modified in C++ | ✓ Modified in C++ |
| AudioContext fingerprint | ✗ Cannot alter DSP | ✓ Processing modified | ✓ Processing modified |
| Google/Cloudflare bot detection | ✗ Often blocked | ✓ Bypasses | ✓ Bypasses [README.md:42]() |

**Sources:** [README.md:32-42]()

### Performance Comparison

| Metric | JavaScript Stealth | Camoufox C++ |
|--------|-------------------|--------------|
| API call overhead | 0.01-0.5ms per wrapped call | 0ms (native speed) |
| Memory overhead | ~5-10MB (evasion scripts) | 0MB (compiled into binary) |
| Initialization time | ~50-100ms (patch injection) | 0ms (built-in) |
| Detection surface | High (wrapper artifacts) | Minimal (native behavior) |

**Sources:** [README.md:32-38]()

---

## Why Camofox-Browser Uses Both

### Layered Defense Strategy

`camofox-browser` combines both approaches for **comprehensive coverage**:

1. **Camoufox Engine (C++ layer)** — Primary defense against deep fingerprinting of hardware and engine internals [README.md:12-14]().
2. **playwright-extra-plugin-stealth (JS layer)** — Secondary defense against common JavaScript-based automation checks [package-lock.json:19]().
3. **playwright-core** — Modern automation primitives [package-lock.json:16]().

This ensures that:
- C++ modifications block engine-level fingerprinting (Google, Cloudflare).
- JavaScript patches block simple detection scripts (like `navigator.webdriver` checks).
- No single detection technique can reliably identify the automation.

**Sources:** [package-lock.json:13-19](), [README.md:32-42]()

### Case Study: Google Search Bot Detection

Google's bot detection employs both **surface checks** and **deep fingerprinting**:

1. **Quick Rejection (JS-Addressable):**
   - Check `navigator.webdriver === true`.
   - Check `window.chrome` existence.

2. **Deep Fingerprinting (Requires C++):**
   - Collect `navigator.hardwareConcurrency` value [README.md:36]().
   - Create `AudioContext`, measure oscillator output [README.md:36]().
   - Request WebGL renderer via `WEBGL_debug_renderer_info` [README.md:36]().
   - **Cross-reference fingerprints** against known automation patterns.

JavaScript stealth fails at step 2 because the fingerprint data originates from C++ implementations. Camoufox succeeds because it modifies these values **before** JavaScript can read them [README.md:36-38]().

**Sources:** [README.md:32-42]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [plugins/youtube/post-install.sh](plugins/youtube/post-install.sh)
- [railway.toml](railway.toml)
- [scripts/install-plugin-deps.sh](scripts/install-plugin-deps.sh)

</details>



This document covers the deployment options for camofox-browser, including local development, Docker containerization, and cloud platform deployment. The system supports multiple deployment paths from a single codebase, with each approach optimized for different use cases.

For configuration details like environment variables, see [Configuration](#2.3). For information about running the server as an OpenClaw plugin with managed lifecycle, see [Server Lifecycle Management](#5.5).

## Overview

camofox-browser supports three primary deployment modes:

| Deployment Mode | Use Case | Binary Fetching | Port Default |
|----------------|----------|-----------------|--------------|
| Local Development | Development and testing | Runtime via `postinstall` hook | 9377 (configurable via `CAMOFOX_PORT`) |
| Docker Container | Production deployments | Pre-baked via `dist/` bind mount | 9377 (set in Dockerfile) |
| Cloud Platforms | Scalable production | Via Docker image | Platform-specific (Railway defaults to 9377) |

All modes run the same `server.js` entry point and expose the same REST API. The Docker implementation includes advanced features like Mesa OpenGL/EGL for WebGL support and Xvfb for virtual display spoofing to enhance anti-detection.

**Sources:** [Dockerfile:1-78](), [railway.toml:1-11](), [scripts/install-plugin-deps.sh:1-64]()

---

## Deployment Architecture

```mermaid
graph TB
    subgraph "Local Environment"
        "npm_start"["npm start"]
        "postinstall"["postinstall hook"]
    end
    
    subgraph "Docker Build Process"
        "Dockerfile"["Dockerfile"]
        "AptDeps"["apt-get install<br/>libegl1-mesa, xvfb, etc."]
        "DistMount"["--mount=type=bind,source=dist"]
        "PluginDeps"["scripts/install-plugin-deps.sh"]
    end
    
    subgraph "Runtime Artifacts"
        "CamoufoxBin"["/root/.cache/camoufox/<br/>camoufox-bin"]
        "YtDlp"["/usr/local/bin/yt-dlp"]
        "ServerJS"["node server.js"]
    end
    
    subgraph "Cloud Targets"
        "FlyIO"["fly.toml"]
        "Railway"["railway.toml"]
    end
    
    "npm_start" --> "postinstall"
    "postinstall" --> "CamoufoxBin"
    
    "Dockerfile" --> "AptDeps"
    "AptDeps" --> "DistMount"
    "DistMount" --> "CamoufoxBin"
    "DistMount" --> "YtDlp"
    "Dockerfile" --> "PluginDeps"
    
    "CamoufoxBin" --> "ServerJS"
    "YtDlp" --> "ServerJS"
    
    "ServerJS" --> "FlyIO"
    "ServerJS" --> "Railway"
```

**Diagram: Deployment Pipeline from Source to Production**

This diagram shows how build-time dependencies (like the Camoufox binary and system libraries) are integrated into the runtime environment.

**Sources:** [Dockerfile:1-78](), [railway.toml:1-11](), [scripts/install-plugin-deps.sh:1-64]()

---

## Local Development

For local development, the server can be started using standard npm commands.

### Using npm start

Direct execution via npm:

```bash
npm install    # Triggers postinstall binary fetch
npm start      # Starts server.js
```

The `postinstall` hook automatically fetches the Camoufox binary. The default port is 9377 but can be overridden with the `CAMOFOX_PORT` environment variable. For details, see [Local Development](#7.1).

---

## Docker Deployment

Docker deployment uses a pre-baked strategy to ensure the browser environment is fully configured with necessary anti-detection libraries.

### Pre-Baked Binary Strategy
Unlike local installation which fetches binaries at runtime, the Docker build expects the Camoufox binary to be present in a `dist/` directory, which is bind-mounted during the build process [Dockerfile:47-52]().

### System Dependencies & Anti-Detection
The Docker image includes critical libraries for evading bot detection [Dockerfile:10-36]():
- **Mesa OpenGL/EGL**: `libegl1-mesa` and `libgl1-mesa-dri` provide software-rendered WebGL support, preventing "missing WebGL context" signals [Dockerfile:26-30]().
- **Xvfb**: A virtual display server that allows Camoufox to run as if on a real desktop [Dockerfile:31-32]().
- **yt-dlp**: Installed for YouTube transcript extraction via the YouTube plugin [Dockerfile:54-56]().

### Plugin Dependency Management
The Dockerfile executes `scripts/install-plugin-deps.sh` [Dockerfile:71](). This script parses `camofox.config.json` to identify enabled plugins and installs any system-level dependencies defined in their `apt.txt` or `post-install.sh` files [scripts/install-plugin-deps.sh:39-63]().

For detailed Docker instructions, see [Docker Deployment](#7.2).

**Sources:** [Dockerfile:1-87](), [scripts/install-plugin-deps.sh:1-64](), [plugins/youtube/post-install.sh:1-6]()

---

## Cloud Deployment

The repository is designed for cloud-agnostic deployment, with specific optimizations for Fly.io and Railway.

### Railway Configuration
Railway deployment is managed via `railway.toml`, which points to a specific `Dockerfile.ci` [railway.toml:1-3]().
- **Health Checks**: Configured at `/health` with a 120-second timeout to allow for browser engine initialization [railway.toml:7-8]().
- **Memory Management**: The start command passes `--max-old-space-size` to the Node.js process to prevent OOM kills in resource-constrained environments [railway.toml:6]().

### Fly.io and Machine Identity
Deployment to Fly.io leverages the cloud-agnostic design. The server is capable of identifying its environment to handle specific networking or replay headers if required.

For detailed cloud setup, see [Cloud Deployment](#7.3).

**Sources:** [railway.toml:1-11](), [Dockerfile:78]()

---

## Deployment Entity Mapping

```mermaid
graph LR
    subgraph "Code Entities"
        "ServerEntry"["server.js"]
        "Config"["camofox.config.json"]
        "PluginScript"["scripts/install-plugin-deps.sh"]
    end
    
    subgraph "Deployment Targets"
        "DockerCont"["Docker Container"]
        "RailSvc"["Railway Service"]
    end
    
    "ServerEntry" -- "CMD" --> "DockerCont"
    "Config" -- "Plugin Discovery" --> "PluginScript"
    "PluginScript" -- "Build Layer" --> "DockerCont"
    "DockerCont" -- "railway.toml" --> "RailSvc"
```

**Diagram: Mapping Code Entities to Deployment Targets**

This diagram illustrates how core files like `server.js` and `camofox.config.json` drive the configuration of deployment artifacts.

**Sources:** [Dockerfile:64-78](), [railway.toml:1-6](), [scripts/install-plugin-deps.sh:8-23]()

---

# Page: Local Development

# Local Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [run.sh](run.sh)
- [tests/helpers/startServer.js](tests/helpers/startServer.js)
- [tests/unit/cookies.test.js](tests/unit/cookies.test.js)
- [tests/unit/downloads.test.js](tests/unit/downloads.test.js)

</details>



This page covers setting up and running camofox-browser locally for development. It explains the two available startup methods, automatic browser fetching, hot reload configuration, and common development workflows.

For deployment to production environments, see [Docker Deployment](#7.2) and [Cloud Deployment](#7.3). For testing during development, see [Testing Overview](#8.1).

---

## Prerequisites

Local development requires Node.js version 18 or higher, as specified in `package.json`. The system automatically downloads the Camoufox browser binary (~300MB) during the first run via the postinstall hook.

| Requirement | Version/Details |
|-------------|----------------|
| Node.js | ≥18 |
| npm | Included with Node.js |
| Disk Space | ~500MB (includes dependencies and browser) |
| Operating System | Linux, macOS, or Windows with WSL |

**Sources:** [package.json:31-33](), [README.md:55]()

---

## Development Startup Methods

The system provides two approaches for local development: the automated `run.sh` script (recommended) and direct npm commands. Both methods start the same Express server defined in `server.js`.

### Method 1: Using run.sh (Recommended)

The `run.sh` script automates the entire development setup, including dependency installation, browser fetching, and nodemon configuration. It provides automatic file watching and log management.

```bash
# Start with default port (3000)
./run.sh

# Start with custom port
./run.sh -p 9377
```

**What run.sh does:**
1. Parses optional `-p` port flag, defaults to 3000 [run.sh:6-13]()
2. Checks for `node_modules/` and runs `npm install` if missing [run.sh:16-19]()
3. Verifies Camoufox browser installation using `npx camoufox-js --version`, fetches if needed via `npx camoufox-js fetch` [run.sh:22-25]()
4. Installs nodemon globally if not present [run.sh:28-31]()
5. Starts server with nodemon watching `server.js` [run.sh:35]()
6. Logs output to both console and `/tmp/camofox-browser.log` with timestamps [run.sh:34-37]()

**Sources:** [run.sh:1-38]()

### Method 2: Using npm start

The direct npm approach provides manual control over the setup process but requires separate steps for dependencies and browser fetching.

```bash
# Install dependencies (includes postinstall hook)
npm install

# Start server
npm start
```

The `npm install` command triggers the postinstall hook `npx camoufox-js fetch || true` [package.json:55](), which downloads the Camoufox binary. The `npm start` command executes `node server.js` [package.json:50]() without file watching.

**Note:** This method does NOT include auto-reload. Changes to `server.js` require manual restart.

**Sources:** [package.json:49-56](), [README.md:52-56]()

---

## Local Development Workflow

The following diagram maps the natural language workflow to the code entities and scripts used during local development.

**Workflow: Code Entity Mapping**

```mermaid
graph TB
    Clone["git clone repository"]
    ChooseMethod{"Choose startup method"}
    
    subgraph "Method 1: run.sh"
        RunSh["./run.sh -p 9377"]
        CheckModules{"node_modules/<br/>exists?"}
        NPMInstall["npm install"]
        CheckBrowser{"camoufox-js<br/>installed?"}
        FetchBrowser["npx camoufox-js fetch<br/>~300MB download"]
        CheckNodemon{"nodemon<br/>available?"}
        InstallNodemon["npm install -g nodemon"]
        StartNodemon["nodemon --watch server.js<br/>--exec node server.js"]
    end
    
    subgraph "Method 2: npm"
        ManualInstall["npm install<br/>triggers postinstall hook"]
        ManualStart["npm start<br/>node server.js"]
    end
    
    subgraph "Running Server"
        ServerRunning["Express server on<br/>http://localhost:PORT"]
        FileChange["Edit server.js or lib/*"]
        AutoReload{"Using<br/>nodemon?"}
        ManualRestart["Ctrl+C and npm start"]
    end
    
    Clone --> ChooseMethod
    
    ChooseMethod -->|"Automated"| RunSh
    RunSh --> CheckModules
    CheckModules -->|"No"| NPMInstall
    CheckModules -->|"Yes"| CheckBrowser
    NPMInstall --> CheckBrowser
    CheckBrowser -->|"No"| FetchBrowser
    CheckBrowser -->|"Yes"| CheckNodemon
    FetchBrowser --> CheckNodemon
    CheckNodemon -->|"No"| InstallNodemon
    CheckNodemon -->|"Yes"| StartNodemon
    InstallNodemon --> StartNodemon
    
    ChooseMethod -->|"Manual"| ManualInstall
    ManualInstall --> ManualStart
    
    StartNodemon --> ServerRunning
    ManualStart --> ServerRunning
    
    ServerRunning --> FileChange
    FileChange --> AutoReload
    AutoReload -->|"Yes (run.sh)"| StartNodemon
    AutoReload -->|"No (npm start)"| ManualRestart
    ManualRestart --> ServerRunning
```

**Workflow Stages:**

1. **Initial Setup**: Clone repository and choose startup method.
2. **Dependency Resolution**: Install npm packages and fetch Camoufox browser binary.
3. **Server Launch**: Start Express server on configured port.
4. **Development Loop**: Edit code and rely on auto-reload (`run.sh`) or manual restart (`npm start`).

**Sources:** [run.sh:1-38](), [package.json:49-56](), [README.md:52-58]()

---

## Script Implementation Details

The development environment relies on several script entry points and hooks to manage the lifecycle of the `server.js` process and its dependencies.

**Script Interaction Diagram**

```mermaid
graph LR
    subgraph "Script Entry Points"
        RunShScript["run.sh"]
        NPMStart["npm start"]
        NPMInstall["npm install"]
    end
    
    subgraph "Core Process"
        NodemonExec["nodemon<br/>--watch server.js"]
        NodeExec["node server.js"]
        ServerJS["server.js<br/>Express app entry"]
    end
    
    subgraph "Setup Hooks"
        PostInstall["postinstall hook<br/>npx camoufox-js fetch"]
        CamofoxFetch["camoufox-js CLI<br/>downloads browser binary"]
    end
    
    subgraph "File System"
        NodeModules["node_modules/"]
        CamofoxBinary["~/.cache/camoufox/<br/>browser binary"]
        ServerLogs["/tmp/camofox-browser.log"]
    end
    
    RunShScript -->|"checks existence"| NodeModules
    RunShScript -->|"installs if missing"| NPMInstall
    RunShScript -->|"verifies"| CamofoxBinary
    RunShScript -->|"launches"| NodemonExec
    RunShScript -->|"writes to"| ServerLogs
    
    NPMStart -->|"directly executes"| NodeExec
    NPMInstall -->|"triggers"| PostInstall
    PostInstall -->|"executes"| CamofoxFetch
    CamofoxFetch -->|"downloads to"| CamofoxBinary
    
    NodemonExec -->|"watches and restarts"| NodeExec
    NodeExec -->|"executes"| ServerJS
```

**Script Mappings:**

| Script | File Location | Command | Purpose |
|--------|---------------|---------|---------|
| `run.sh` | [run.sh:1-38]() | `./run.sh [-p port]` | Automated dev environment setup with auto-reload |
| `npm start` | [package.json:50]() | `node server.js` | Direct server execution without watching |
| `npm install` | [package.json:55]() | Triggers postinstall hook | Installs deps and fetches Camoufox |
| `postinstall` | [package.json:55]() | `npx camoufox-js fetch \|\| true` | Downloads browser binary (~300MB) |

**Sources:** [run.sh:1-38](), [package.json:49-56]()

---

## Port Configuration

The server port can be configured via the `CAMOFOX_PORT` environment variable. The default port differs between startup methods:

| Method | Default Port | Configuration |
|--------|--------------|---------------|
| `run.sh` | 3000 | `-p` flag or `export CAMOFOX_PORT` |
| `npm start` | 9377 | `export CAMOFOX_PORT` before running |
| Docker | 9377 | Exposed in Dockerfile |

**Examples:**

```bash
# Using run.sh with custom port
./run.sh -p 9377

# Using npm start with custom port
export CAMOFOX_PORT=8080
npm start

# Verifying the port in use
curl http://localhost:9377/health
```

The server reads `process.env.CAMOFOX_PORT` in `server.js` to determine which port to bind. If unset, it defaults to 9377.

**Sources:** [run.sh:6-13](), [README.md:58]()

---

## Auto-Reload with Nodemon

The `run.sh` script uses nodemon to watch `server.js` for changes and automatically restart the server. This eliminates manual restart cycles during development.

**Nodemon Configuration:**

- **Watch Target**: `server.js` only [run.sh:35]()
- **Exec Command**: `node --max-old-space-size=128 server.js` [run.sh:35]()
- **Ignored Files**: `lib/` modules are NOT watched by default in the `run.sh` configuration (it only watches `server.js`).
- **Installation**: Global via `npm install -g nodemon` [run.sh:30]()

**Watched vs. Not Watched:**

| File/Directory | Watched by Nodemon | Restart Behavior |
|----------------|-------------------|------------------|
| `server.js` | Yes | Automatic restart |
| `lib/*.js` | No | Requires manual restart if not imported by `server.js` |
| `package.json` | No | Requires `npm install` and restart |

**Note:** Changes to `lib/` modules (like `lib/launcher.js` or `lib/config.js`) may require manual restart if nodemon is only watching the top-level `server.js`.

**Sources:** [run.sh:27-37]()

---

## Log Management

The `run.sh` script writes all server output to both stdout and a persistent log file.

**Log Configuration:**

| Aspect | Value |
|--------|-------|
| Log File | `/tmp/camofox-browser.log` |
| Format | `[YYYY-MM-DD HH:MM:SS] message` |
| Append Mode | Yes (logs accumulate across restarts) |
| Console Output | Yes (also shown in terminal via `tee`) |

**Viewing Logs:**

```bash
# Tail the log file
tail -f /tmp/camofox-browser.log

# Search for errors
grep -i error /tmp/camofox-browser.log

# Clear old logs
> /tmp/camofox-browser.log
```

The log file location is hardcoded in `run.sh` and persists across server restarts, making it useful for debugging issues that occur during auto-reload cycles.

**Sources:** [run.sh:34-37]()

---

## Development Environment Variables

Additional environment variables can be set to configure debug behavior and testing modes.

| Variable | Purpose | Example |
|----------|---------|---------|
| `CAMOFOX_PORT` | Server port | `export CAMOFOX_PORT=8080` |
| `DEBUG_RESPONSES` | Log full API responses | `export DEBUG_RESPONSES=true` |
| `DEBUG_SERVER` | Show server startup logs in tests | `DEBUG_SERVER=true npm test` |
| `CAMOFOX_API_KEY` | Set API key for auth testing | `CAMOFOX_API_KEY=test-key npm start` |

**Setting Multiple Variables:**

```bash
# In run.sh
export CAMOFOX_PORT=9377
export DEBUG_RESPONSES=true
./run.sh

# Or inline
CAMOFOX_PORT=9377 DEBUG_RESPONSES=true npm start
```

**Sources:** [tests/helpers/startServer.js:32-39](), [tests/unit/cookies.test.js:21](), [run.sh:6-13]()

---

## Troubleshooting Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `EADDRINUSE` error | Port already in use | Change port with `-p` flag or kill existing process |
| Camoufox not found | Binary download failed | Run `npx camoufox-js fetch` manually |
| Nodemon not found | Global install missing | `npm install -g nodemon` or use `npm start` |
| Permission denied on run.sh | Missing execute bit | `chmod +x run.sh` |

**Quick Diagnostics:**

```bash
# Check if port is in use
lsof -i :9377

# Verify Camoufox installation
npx camoufox-js --version

# View recent errors
tail -n 50 /tmp/camofox-browser.log | grep -i error
```

**Sources:** [run.sh:1-38](), [package.json:49-56]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/clawhub-publish.yml](.github/workflows/clawhub-publish.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.ci](Dockerfile.ci)
- [plugins/youtube/post-install.sh](plugins/youtube/post-install.sh)
- [scripts/install-plugin-deps.sh](scripts/install-plugin-deps.sh)

</details>



This page documents building and running `camofox-browser` as a Docker container. It explains the container architecture, the pre-baked Camoufox binary strategy, the plugin system integration within Docker, and runtime configuration for production environments.

## Overview

The `camofox-browser` Docker image is a self-contained, production-ready deployment package. The key design principle is **build-time browser and dependency installation**: the Camoufox binary (~300MB) and all necessary system libraries are embedded into the image during the build phase. This eliminates runtime downloads and ensures version consistency across deployments.

The image uses `node:20-slim` as the base and incorporates several critical components for anti-detection:
- **Mesa OpenGL/EGL**: Provides software-based WebGL rendering via `llvmpipe` to avoid bot detection signals caused by missing GPU contexts [Dockerfile:26-30]().
- **Xvfb**: A virtual framebuffer that allows Camoufox to run as if on a real desktop, which is essential for certain anti-detection features [Dockerfile:31-32]().
- **yt-dlp**: Integrated for high-efficiency YouTube transcript extraction without needing a browser instance [Dockerfile:54-56]().

**Sources:** [Dockerfile:1-43](), [Dockerfile:54-56]()

---

## Dockerfile Architecture

### System Dependency Stack

```mermaid
graph TB
    BaseImage["node:20-slim<br/>Base Image"]
    
    subgraph "System Dependencies [Dockerfile:10-43]"
        FirefoxDeps["Firefox Runtime<br/>libgtk-3-0, libdbus-glib-1-2<br/>libxt6, libasound2, etc."]
        GPU["WebGL Support<br/>libegl1-mesa, libgl1-mesa-dri<br/>libgbm1 (llvmpipe)"]
        Display["Virtual Display<br/>xvfb"]
        FontDeps["Typography<br/>fonts-liberation<br/>fonts-noto-color-emoji"]
        Utils["Utilities<br/>curl, unzip, python3-minimal"]
    end
    
    subgraph "Camoufox Installation [Dockerfile:45-52]"
        DownloadBinary["Bind Mount /dist/ OR<br/>curl from GitHub"]
        ExtractCache["Extract to<br/>/root/.cache/camoufox"]
        CreateVersion["Create version.json<br/>Pin metadata"]
    end
    
    subgraph "Plugin System [Dockerfile:70-71]"
        PluginDeps["scripts/install-plugin-deps.sh<br/>Installs apt.txt + hooks"]
    end
    
    subgraph "Application Layer [Dockerfile:60-78]"
        NPMInstall["npm install --production"]
        CopyCode["Copy server.js, lib/, plugins/"]
        CMD["CMD node server.js"]
    end
    
    BaseImage --> FirefoxDeps
    FirefoxDeps --> GPU
    GPU --> Display
    Display --> FontDeps
    FontDeps --> Utils
    
    Utils --> DownloadBinary
    DownloadBinary --> ExtractCache
    ExtractCache --> CreateVersion
    
    CreateVersion --> NPMInstall
    NPMInstall --> CopyCode
    CopyCode --> PluginDeps
    PluginDeps --> CMD
```

The Dockerfile follows a multi-stage approach for flexibility:
- **Default Stage**: Uses a bind mount for pre-downloaded binaries to speed up local builds [Dockerfile:47]().
- **CI Stage (`Dockerfile.ci`)**: Automatically downloads binaries from GitHub for automated pipelines [Dockerfile.ci:53-62]().
- **Plugin Stage (`with-plugins`)**: Allows rebuilding the image with additional third-party plugins and their specific system dependencies [Dockerfile:82-86]().

**Sources:** [Dockerfile:1-87](), [Dockerfile.ci:1-85]()

---

## Pre-baked Camoufox Binary Strategy

### Implementation Details

To ensure the browser environment is deterministic, the binary is placed in the standard cache directory where the `camoufox` library expects it.

1.  **Version Pinning**: Versions are defined as build arguments [Dockerfile:5-7]().
2.  **Extraction**: The archive is unzipped into `/root/.cache/camoufox` [Dockerfile:49](). Because these archives often contain Unicode filenames that trigger `unzip` warnings (exit code 1), the command uses `|| true` followed by a verification check [Dockerfile:49-52]().
3.  **Metadata**: A `version.json` file is manually created to satisfy the library's version check [Dockerfile:51]().

| File | Purpose | Location in Container |
|------|---------|-----------------------|
| `camoufox-bin` | Main browser executable | `/root/.cache/camoufox/camoufox-bin` |
| `version.json` | Version metadata | `/root/.cache/camoufox/version.json` |
| `yt-dlp` | Media extraction tool | `/usr/local/bin/yt-dlp` |

**Sources:** [Dockerfile:45-58](), [Dockerfile.ci:45-62]()

---

## Plugin System in Docker

The Docker image automatically handles dependencies for plugins. This is managed by `scripts/install-plugin-deps.sh`.

### Dependency Resolution Flow

```mermaid
graph LR
    Config["camofox.config.json"]
    Script["install-plugin-deps.sh"]
    PluginsDir["/app/plugins/"]
    
    Config -->|"Read enabled plugins"| Script
    PluginsDir -->|"Scan directories"| Script
    
    subgraph "Per-Plugin Processing"
        AptFile["apt.txt"]
        Hook["post-install.sh"]
    end
    
    Script --> AptFile
    Script --> Hook
    
    AptFile -->|"apt-get install"| Container["Final Image"]
    Hook -->|"Execute scripts"| Container
```

During the build:
1.  The script parses `camofox.config.json` to identify active plugins [scripts/install-plugin-deps.sh:13-23]().
2.  It scans for `apt.txt` files in each plugin directory and aggregates package names [scripts/install-plugin-deps.sh:41-48]().
3.  It runs any `post-install.sh` scripts found in the plugin folders (e.g., the YouTube plugin uses this to fetch `yt-dlp`) [scripts/install-plugin-deps.sh:58-63](), [plugins/youtube/post-install.sh:1-6]().

**Sources:** [scripts/install-plugin-deps.sh:1-64](), [Dockerfile:71]()

---

## Building and Running

### Build Commands

For local development using the Makefile/bind-mount strategy:
```bash
docker build -t camofox-browser .
```

For CI/CD or automated builds (no local binaries required):
```bash
docker build -f Dockerfile.ci -t camofox-browser .
```

### Runtime Configuration

The container is configured to run the Node.js server with optimized memory management.

| Variable | Default | Description |
|----------|---------|-------------|
| `CAMOFOX_PORT` | `9377` | The port the REST API listens on [Dockerfile:74](). |
| `MAX_OLD_SPACE_SIZE` | `128` | Memory limit for the Node process (not including browser instances) [Dockerfile:78](). |
| `NODE_ENV` | `production` | Sets the application to production mode [Dockerfile:73](). |

**Example Execution:**
```bash
docker run -p 9377:9377 \
  -e MAX_OLD_SPACE_SIZE=256 \
  -e CAMOFOX_API_KEY=my-secret-key \
  ghcr.io/jo-inc/camofox-browser:latest
```

### VNC and Interactive Usage
While the container is primarily for headless API usage, the inclusion of `xvfb` and system fonts [Dockerfile:31-36]() allows for plugins like the VNC plugin to provide a remote view of the browser sessions for debugging or manual intervention.

**Sources:** [Dockerfile:73-78](), [Dockerfile.ci:79-84]()

---

## CI/CD Integration

The repository includes GitHub Actions workflows to automate the publishing of both the Docker image and the OpenClaw plugin package.

- **Docker Publish**: Triggered on releases or manually, it builds for `linux/amd64` and `linux/arm64` using `Dockerfile.ci` and pushes to GHCR [docker.yml:43-51]().
- **ClawHub Publish**: Publishes the browser as a managed package to the ClawHub registry [clawhub-publish.yml:21-28]().

**Sources:** [.github/workflows/docker.yml:1-54](), [.github/workflows/clawhub-publish.yml:1-28]()

---

# Page: Cloud Deployment

# Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/fly.js](lib/fly.js)
- [railway.toml](railway.toml)
- [tests/unit/flyReplay.test.js](tests/unit/flyReplay.test.js)

</details>



This document covers deploying `camofox-browser` to cloud platforms, focusing on Fly.io and Railway. It details the cloud-agnostic design, horizontal scaling mechanisms via Fly.io machine identity, and infrastructure requirements.

## Overview

Camofox-browser is designed for cloud-agnostic deployment through its Docker containerization strategy. The system can be deployed to any platform that supports Docker, with specific logic to handle horizontal scaling on Fly.io using `fly-replay` headers.

**Deployment Architecture:**

```mermaid
graph TB
    subgraph "Local Build"
        Dockerfile["Dockerfile.ci"]
        DockerBuild["docker build"]
        Image["Docker Image<br/>camofox-browser"]
    end
    
    subgraph "Cloud Platforms"
        FlyIO["Fly.io<br/>Machine Cluster"]
        Railway["Railway<br/>Deployment Service"]
    end
    
    subgraph "Deployment Configs"
        FlyToml["fly.toml<br/>Routing Config"]
        RailwayToml["railway.toml<br/>Resource Config"]
    end
    
    subgraph "Runtime Components"
        FlyJS["lib/fly.js<br/>createFlyHelpers()"]
        ServerJS["server.js<br/>Express app"]
        HealthEndpoint["/health endpoint"]
    end
    
    Dockerfile --> DockerBuild
    DockerBuild --> Image
    
    FlyToml --> FlyIO
    RailwayToml --> Railway
    
    Image --> FlyIO
    Image --> Railway
    
    FlyIO --> ServerJS
    Railway --> ServerJS
    
    ServerJS --> FlyJS
    ServerJS --> HealthEndpoint
```

**Sources:** [railway.toml:1-3](), [lib/fly.js:1-9]()

## Fly.io Horizontal Scaling

Fly.io deployments utilize a unique "machine identity" system to support horizontal scaling. Since browser tabs are stateful and tied to a specific process memory, requests for a specific `tabId` must be routed to the machine that owns that tab.

### Machine Identity Encoding
When running on Fly.io (detected via the `FLY_MACHINE_ID` environment variable), `camofox-browser` prefixes all generated Tab IDs with the machine's ID: `{machineId}_{uuid}` [lib/fly.js:4-5]().

*   **`makeTabId()`**: Generates a prefixed ID if `flyMachineId` is present, otherwise returns a plain UUID [lib/fly.js:16-19]().
*   **`parseTabOwner(tabId)`**: Extracts the machine ID from the prefix [lib/fly.js:21-30]().

### The Fly-Replay Mechanism
The `replayMiddleware` in `lib/fly.js` intercepts incoming requests. If a request targets a `tabId` owned by a different machine, the server responds with a `fly-replay` header [lib/fly.js:41-51]().

1.  **Request Arrival**: A request hits any machine in the cluster.
2.  **Ownership Check**: `isLocalTab(tabId)` checks if the current machine owns the tab [lib/fly.js:32-35]().
3.  **Replay Header**: If not local, the server sets `res.set('fly-replay', 'instance=${owner}')` and returns a `307` status [lib/fly.js:48-49]().
4.  **Fly Proxy**: Fly.io's internal proxy sees this header and transparently reroutes the request to the correct machine.

**Code Entity Mapping:**

```mermaid
sequenceDiagram
    participant Proxy as Fly Proxy
    participant M1 as Machine A (Local)
    participant M2 as Machine B (Owner)
    
    Proxy->>M1: POST /tabs/178139e6fe42d8_uuid/navigate
    Note over M1: replayMiddleware() checks tabId
    M1->>M1: parseTabOwner("178139e6fe42d8_uuid")
    M1->>Proxy: 307 (fly-replay: instance=178139e6fe42d8)
    Proxy->>M2: POST /tabs/178139e6fe42d8_uuid/navigate
    M2->>Proxy: 200 OK
```

**Sources:** [lib/fly.js:13-54](), [tests/unit/flyReplay.test.js:7-72]()

## Railway Deployment

Railway deployment is managed via `railway.toml`. It uses `Dockerfile.ci` for builds to ensure a slim, production-ready image.

### Configuration
The `railway.toml` file defines the start command and health check parameters:

*   **Start Command**: `node --max-old-space-size=${MAX_OLD_SPACE_SIZE:-128} server.js` [railway.toml:6](). This limits memory usage to prevent OOM kills in constrained environments.
*   **Port**: Defaults to `9377` but respects the `PORT` environment variable provided by Railway [railway.toml:6]().
*   **Health Check**: Monitors `/health` with a 120-second timeout to allow for browser engine initialization [railway.toml:7-8]().

**Sources:** [railway.toml:1-11]()

## Environment Configuration

### Required Variables
| Variable | Purpose | Source |
| :--- | :--- | :--- |
| `FLY_MACHINE_ID` | Enables Fly.io routing logic. | [lib/fly.js:14]() |
| `CAMOFOX_PORT` | Port the server listens on. | [railway.toml:6]() |
| `MAX_OLD_SPACE_SIZE` | Memory limit for the Node.js process. | [railway.toml:6]() |

### Resource Requirements
Browser automation is resource-intensive. For production deployments:
*   **Memory**: Minimum 512MB (1GB+ recommended). Railway's default is often low; use `MAX_OLD_SPACE_SIZE` to tune [railway.toml:6]().
*   **Health Checks**: Must be generous. Browser startup can take several seconds. Railway uses a 120s timeout [railway.toml:8]().

## Deployment Verification

To verify a cloud deployment, use the following flow to test both the API and the horizontal routing (if on Fly.io):

1.  **Health Check**: `GET /health` should return `200 OK`.
2.  **Tab Creation**: `POST /tabs` returns a `tabId`.
3.  **ID Inspection**: On Fly.io, verify the `tabId` starts with a 14-character hex string followed by an underscore [lib/fly.js:26]().
4.  **Routing Test**: Use a tool like `curl -v` to check for `fly-replay` headers when accessing the tab from a different global region.

**Sources:** [lib/fly.js:21-35](), [railway.toml:7-8]()

---

# Page: Development & Testing

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [jest.config.cjs](jest.config.cjs)
- [release.sh](release.sh)
- [tsconfig.json](tsconfig.json)

</details>



This document covers the testing infrastructure and development workflow for contributors to camofox-browser. It details the Jest-based test suite, test helper utilities, server management during tests, and the patterns used to verify browser automation functionality.

## Purpose and Scope

The testing system provides:
- **E2E test coverage** for all REST API endpoints and browser automation workflows.
- **Unit testing** for internal logic and plugin integration.
- **CI/CD integration** via GitHub Actions to ensure code quality across Node.js versions.
- **Test helper utilities** (`BrowserClient`, `startServer`) for consistent test setup.
- **Multiple test modes** for local development, live site testing, and debugging.

For details, see [Testing Overview](#8.1).

Sources: [.github/workflows/ci.yml:1-91](), [jest.config.cjs:1-45]()

---

## Testing Architecture

The test infrastructure uses a layered architecture where Jest orchestrates test execution, helper utilities manage server lifecycle, and a client wrapper simplifies API interactions.

```mermaid
graph TB
    subgraph "Test Execution Layer"
        Jest["Jest Test Runner<br/>--experimental-vm-modules<br/>maxWorkers: 1"]
        TestSuites["Test Suites<br/>tests/**/*.test.js<br/>plugins/**/*.test.js"]
    end
    
    subgraph "CI Environment"
        GH_Actions["GitHub Actions<br/>ubuntu-latest<br/>Node 24"]
        Xvfb["xvfb-run<br/>Virtual Display"]
    end
    
    subgraph "Test Helper Layer"
        StartServer["startServer.js<br/>Server Lifecycle<br/>waitForServer()"]
        BrowserClient["BrowserClient<br/>client.js<br/>API Wrapper"]
    end
    
    subgraph "Server Under Test"
        ServerJS["server.js<br/>Express REST API"]
        Camoufox["Camoufox Browser<br/>C++ Anti-Detection"]
    end
    
    Jest --> TestSuites
    TestSuites --> GH_Actions
    GH_Actions --> Xvfb
    TestSuites --> StartServer
    StartServer --> ServerJS
    TestSuites --> BrowserClient
    BrowserClient --> ServerJS
    ServerJS --> Camoufox
```

**Key Design Decisions:**
- **Native ESM Support**: Tests run with `--experimental-vm-modules` to support modern JavaScript without heavy transpilation [jest.config.cjs:2-3]().
- **Sequential Execution**: `maxWorkers: 1` prevents browser resource conflicts and race conditions during automation [jest.config.cjs:8]().
- **CI Specialization**: Separate workflows for unit tests and browser-dependent tests (E2E) to optimize runner time and caching [.github/workflows/ci.yml:10-91]().

Sources: [jest.config.cjs:1-45](), [.github/workflows/ci.yml:31-36](), [.github/workflows/ci.yml:76-79]()

---

## Test Infrastructure & Scripts

The project utilizes Jest as the primary test runner, configured to handle the asynchronous nature of browser automation.

| Script | Purpose |
|--------|---------|
| `npm test` | Runs the full test suite including unit and plugin tests. |
| `npm run build` | Compiles TypeScript plugins to JavaScript for testing [tsconfig.json:1-13](). |
| `npm run test:e2e` | Executes end-to-end tests using `jest.config.e2e.cjs` [.github/workflows/ci.yml:78](). |

### Continuous Integration (CI)
The CI pipeline in `.github/workflows/ci.yml` is split into two main jobs:
1. **Unit**: Runs lightweight logic tests and plugin tests [.github/workflows/ci.yml:10-39]().
2. **E2E**: Runs browser-dependent tests using `xvfb-run` to provide a virtual display for the Firefox-based Camoufox engine [.github/workflows/ci.yml:40-91]().

For details, see [Testing Overview](#8.1).

Sources: [.github/workflows/ci.yml:1-91](), [jest.config.cjs:1-45]()

---

## E2E Test Suite

The E2E suite is the most critical part of the testing infrastructure, ensuring that the REST API correctly controls the underlying Camoufox browser.

**Coverage includes:**
- **Tab Lifecycle**: Creating, recycling, and closing tabs.
- **Interaction**: Clicking, typing (with `clear` and `pressEnter` options), and scrolling.
- **Anti-Detection**: Verifying that the browser correctly spoofs fingerprints.
- **Concurrency**: Handling multiple user sessions and tab locks.

For details, see [E2E Test Suite](#8.2).

Sources: [.github/workflows/ci.yml:74-82](), [.github/workflows/publish.yml:50-58]()

---

## Test Helpers

To simplify writing tests, the codebase provides several internal utilities that abstract away the complexity of managing server processes and HTTP requests.

### BrowserClient
A specialized HTTP client for tests that handles:
- Automatic `userId` and `sessionKey` management.
- Polling for snapshots and specific URL patterns.
- Binary data handling for screenshots.

### Server Management
Utilities like `startServer.js` handle the lifecycle of the API server during test runs, including:
- Spawning the `server.js` process.
- Health check polling to ensure the server is ready before tests begin.
- Graceful shutdown of the server and browser processes.

For details, see [Test Helpers](#8.3).

Sources: [.github/workflows/ci.yml:76-79](), [jest.config.cjs:22-24]()

---

## Release & Deployment Workflow

The project includes a `release.sh` script to automate the versioning and publishing process.

```mermaid
graph LR
    subgraph "Local Developer"
        RelScript["release.sh"]
        Check["Pre-flight Checks<br/>(Master branch, Clean tree)"]
        TestLocal["Run Local Tests"]
        Bump["npm version bump"]
    end
    
    subgraph "GitHub / CI"
        Push["git push --follow-tags"]
        PubWF["publish.yml"]
        NPM["npm publish --provenance"]
    end
    
    RelScript --> Check
    Check --> TestLocal
    TestLocal --> Bump
    Bump --> Push
    Push --> PubWF
    PubWF --> NPM
```

**Release Steps:**
1. **Pre-flight**: Verifies the user is on `master` and the working tree is clean [release.sh:27-50]().
2. **Testing**: Runs `npx jest --testPathPattern='tests/unit'` to ensure no regressions [release.sh:53-59]().
3. **Versioning**: Bumps version in `package.json` and syncs `openclaw.plugin.json` [release.sh:62-74]().
4. **Publishing**: Pushes tags to GitHub, which triggers the `.github/workflows/publish.yml` workflow to publish to npm with provenance [release.sh:77-85](), [.github/workflows/publish.yml:97-98]().

Sources: [release.sh:1-86](), [.github/workflows/publish.yml:1-100]()

---

# Page: Testing Overview

# Testing Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [jest.config.cjs](jest.config.cjs)
- [scripts/exec.js](scripts/exec.js)
- [scripts/plugin.js](scripts/plugin.js)
- [scripts/plugin.test.js](scripts/plugin.test.js)
- [tests/e2e/globalSetup.js](tests/e2e/globalSetup.js)
- [tests/helpers/test-env.js](tests/helpers/test-env.js)
- [tsconfig.json](tsconfig.json)

</details>



This page documents the testing infrastructure for camofox-browser, including Jest configuration, available test scripts, and test organization patterns. The system uses Jest as the primary test framework with specialized scripts for different testing scenarios, including unit, E2E, and plugin tests.

---

## Purpose and Scope

The camofox-browser test infrastructure ensures reliable browser automation functionality across multiple scenarios: end-to-end workflows, plugin lifecycle management, and core anti-detection engine stability. The test setup is configured for sequential execution to avoid resource conflicts with the browser processes and virtual displays.

**Sources:** [jest.config.cjs:1-45](), [.github/workflows/ci.yml:1-91]()

---

## Test Infrastructure Architecture

```mermaid
graph TB
    subgraph "Test Execution Layer"
        Jest["Jest Test Runner"]
        CI["GitHub Actions CI<br/>Node 24"]
        Xvfb["xvfb-run<br/>Virtual Display"]
    end
    
    subgraph "Test Configuration"
        JestConfig["jest.config.cjs<br/>maxWorkers: 1<br/>testTimeout: 60000ms"]
        E2EConfig["jest.config.e2e.cjs"]
        TSConfig["tsconfig.json<br/>ES2022 / NodeNext"]
    end
    
    subgraph "Test Organization"
        UnitTests["tests/unit/*.test.js<br/>Logic & Security"]
        E2ETests["tests/e2e/*.test.js<br/>Full API & Browser flow"]
        PluginTests["plugins/**/*.test.js<br/>Plugin integration"]
        ScriptTests["scripts/*.test.js<br/>CLI & Utility tests"]
    end
    
    subgraph "System Under Test"
        Camoufox["Camoufox Browser<br/>Firefox Fork"]
        TestSite["tests/helpers/testSite.js<br/>Express Local Server"]
        PluginMgr["scripts/plugin.js<br/>Plugin Manager"]
    end
    
    CI --> Xvfb
    Xvfb --> Jest
    Jest --> JestConfig
    
    Jest --> UnitTests
    Jest --> E2ETests
    Jest --> PluginTests
    Jest --> ScriptTests
    
    E2ETests --> Camoufox
    E2ETests --> TestSite
    ScriptTests --> PluginMgr
    
    JestConfig -.sequential execution.-> E2ETests
```

**Test Architecture Diagram**

The testing system is structured with Jest at the core, orchestrating sequential test execution. E2E tests leverage a local Express test site and a managed Camoufox instance, often running within an `xvfb` environment in CI to simulate a display.

**Sources:** [jest.config.cjs:1-15](), [.github/workflows/ci.yml:74-81](), [tests/e2e/globalSetup.js:54-58]()

---

## Jest Configuration

The Jest configuration is defined in `jest.config.cjs` and is optimized for browser automation testing where long-running operations and resource contention are primary concerns.

### Key Configuration Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| `testEnvironment` | `'node'` | Run tests in Node.js environment |
| `testTimeout` | `60000` (60 seconds) | Allow time for browser operations and page loads |
| `maxWorkers` | `1` | Force sequential execution to prevent browser resource conflicts |
| `transform` | `{}` | Disabled transforms to use native ESM via `--experimental-vm-modules` |
| `testMatch` | `['**/tests/**/*.test.js', '**/plugins/**/*.test.js', '**/scripts/**/*.test.js']` | Locates tests across the codebase |
| `reporters` | `['default', 'jest-junit']` | Standard output plus XML results for CI integration |

**Sources:** [jest.config.cjs:1-45]()

### Sequential Execution Rationale

The `maxWorkers: 1` setting ([jest.config.cjs:8]()) is critical because:
- **Port Conflicts**: The E2E suite launches a local server and test site on specific ports.
- **Resource Constraints**: Running multiple Firefox instances simultaneously in CI can lead to OOM (Out of Memory) errors or CPU throttling.
- **Global Setup**: The E2E suite uses a `globalSetup` to launch a single server instance shared across test files to improve performance.

**Sources:** [jest.config.cjs:7-8](), [tests/e2e/globalSetup.js:1-10]()

---

## Test Organization & Categories

Tests are organized by their dependencies and execution requirements.

### 1. Unit Tests (`tests/unit/`)
Focus on internal logic, security patterns, and utility functions.
- **Browser-Independent**: Run directly via Jest.
- **Browser-Dependent**: Some unit tests (e.g., `security.test`, `tabRecycling.test`) require a browser and are run under `xvfb` in CI.

### 2. E2E Tests (`tests/e2e/`)
Validate the full stack from REST API to browser rendering.
- Uses `globalSetup.js` to start a `camofox` server and a local `testSite.js`.
- Communicates via `ENV_FILE` (temp JSON) to share server URLs and PIDs between the setup process and test workers.

### 3. Plugin Tests (`plugins/` and `scripts/plugin.test.js`)
- **Plugin Logic**: Individual tests within each plugin directory.
- **Plugin Manager**: `scripts/plugin.test.js` validates the CLI tool for installing, removing, and listing plugins.

**Sources:** [.github/workflows/ci.yml:30-36](), [.github/workflows/ci.yml:74-91](), [scripts/plugin.test.js:1-118](), [tests/e2e/globalSetup.js:1-17]()

---

## Test Script Workflow

```mermaid
graph LR
    subgraph "CI Pipeline (GitHub Actions)"
        UnitJob["Job: unit"]
        E2EJob["Job: e2e"]
    end
    
    subgraph "Unit Execution"
        JestUnit["jest --testPathPattern='tests/unit|plugins'"]
    end
    
    subgraph "E2E Execution"
        XvfbRun["xvfb-run --auto-servernum"]
        JestE2E["jest --config jest.config.e2e.cjs"]
    end
    
    UnitJob --> JestUnit
    E2EJob --> XvfbRun
    XvfbRun --> JestE2E
    
    JestUnit --> Result1["Unit Results"]
    JestE2E --> Result2["E2E Results"]
```

**CI Workflow Diagram**

The CI pipeline splits tests into two jobs: `unit` (fast, mostly browserless) and `e2e` (requires browser system dependencies and a virtual display).

**Sources:** [.github/workflows/ci.yml:9-40](), [.github/workflows/ci.yml:74-79]()

---

## Environment & Helpers

### Global Setup and Teardown
The E2E suite uses `tests/e2e/globalSetup.js` to:
1. Launch the Camofox server using `launchServer` from `lib/launcher.js`.
2. Start the Express-based test site.
3. Wait for the server to become healthy via the `/health` endpoint.
4. Persist configuration (PID, URLs) to a temporary file for workers.

**Sources:** [tests/e2e/globalSetup.js:29-70]()

### Test Environment Constants
The `tests/helpers/test-env.js` file centralizes environment checks:
- `CI`: Boolean flag for CI environments.
- `CI_TIMEOUT`: Extended timeout (60s) for CI vs local (30s).
- `DISPLAY`: The current X11 display string.

**Sources:** [tests/helpers/test-env.js:1-10]()

---

## Plugin Testing Implementation

The plugin manager is tested by simulating CLI commands and verifying filesystem/config changes.

### Plugin Test Case Example (`scripts/plugin.test.js`)
The test suite for the plugin manager handles:
- **Mocking**: Saves and restores `camofox.config.json` before and after tests.
- **Local Installation**: Creates a temporary directory with a valid `index.js` (containing a `register` function) and runs `node scripts/plugin.js install <path>`.
- **Validation**: Checks if the directory was copied to `plugins/` and if the plugin name was added to the config.

**Sources:** [scripts/plugin.test.js:18-29](), [scripts/plugin.test.js:39-70](), [scripts/plugin.js:137-142]()

---

## CI Configuration (GitHub Actions)

The CI pipeline is defined in `.github/workflows/ci.yml` and utilizes Node.js 24.

### Browser Dependencies
In the `e2e` job, Playwright is used to install the necessary Firefox binaries and system dependencies:
```yaml
run: npx playwright install --with-deps firefox
```
This ensures that the environment has the required libraries (like `libgtk-3`, `libdbus`, etc.) to run the Camoufox engine.

### Execution Command
Tests are executed using `node --experimental-vm-modules` to support the project's native ESM structure without a transpilation step.

**Sources:** [.github/workflows/ci.yml:14](), [.github/workflows/ci.yml:68](), [.github/workflows/ci.yml:77]()

---

# Page: E2E Test Suite

# E2E Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/e2e/concurrency.test.js](tests/e2e/concurrency.test.js)
- [tests/e2e/downloadsImages.test.js](tests/e2e/downloadsImages.test.js)
- [tests/e2e/formSubmission.test.js](tests/e2e/formSubmission.test.js)
- [tests/helpers/client.js](tests/helpers/client.js)
- [tests/helpers/testSite.js](tests/helpers/testSite.js)

</details>



This document describes the comprehensive end-to-end (E2E) test suite that validates the camofox-browser REST API server functionality. The test suite covers tab lifecycle management, navigation operations, form interactions, concurrency, and specialized data retrieval like screenshots, images, and downloads. For information about the Jest configuration and test scripts, see [Testing Overview](). For information about the test helper utilities, see [Test Helpers]().

## Purpose and Scope

The E2E test suite provides integration testing for the camofox-browser REST API by running tests against a real server instance with an actual Camoufox browser. These tests validate that:

- Tab creation, management, and closure work correctly.
- Navigation operations (URL navigation, back/forward, refresh) function properly.
- Element interactions (click, type, form submission) operate as expected using both CSS selectors and element references (`refs`).
- Concurrent operations are properly serialized via tab-level locking.
- Binary and structured data (screenshots, images, downloads) are correctly captured and returned.
- Session and tab group management maintain correct isolation between users.

The tests use a local Express test server ([tests/helpers/testSite.js]()) to provide consistent HTML pages for testing, avoiding dependencies on external websites.

**Sources:** [tests/e2e/tabLifecycle.test.js:1-150](), [tests/e2e/navigation.test.js:1-129](), [tests/e2e/formSubmission.test.js:1-126](), [tests/e2e/concurrency.test.js:1-97](), [tests/e2e/downloadsImages.test.js:1-73]()

## Test Suite Architecture

The E2E test suite is organized into functional categories, each testing a specific aspect of the browser automation system:

Title: E2E Test Suite Architecture
```mermaid
graph TB
    TestRunner["Jest Test Runner"]
    
    subgraph "E2E Test Suites"
        TabLifecycle["tabLifecycle.test.js<br/>Tab creation/closure<br/>Session management<br/>Stats tracking"]
        Navigation["navigation.test.js<br/>URL navigation<br/>Back/forward/refresh<br/>Visited URLs"]
        FormSubmit["formSubmission.test.js<br/>Click operations<br/>Form filling<br/>Button clicks"]
        Concurrency["concurrency.test.js<br/>Tab locking<br/>Parallel operations<br/>Multi-client isolation"]
        DownloadsImages["downloadsImages.test.js<br/>Image extraction<br/>Download capture"]
    end
    
    subgraph "Test Infrastructure"
        BrowserClient["BrowserClient<br/>client.js<br/>API wrapper"]
        ServerHelper["startServer/stopServer<br/>startServer.js<br/>Server lifecycle"]
        TestSite["Express Test Server<br/>testSite.js<br/>HTML pages"]
    end
    
    subgraph "System Under Test"
        ServerJS["server.js<br/>REST API Server<br/>Port 9377"]
        Camoufox["Camoufox Browser<br/>Playwright instance"]
    end
    
    TestRunner --> TabLifecycle
    TestRunner --> Navigation
    TestRunner --> FormSubmit
    TestRunner --> Concurrency
    TestRunner --> DownloadsImages
    
    TabLifecycle --> BrowserClient
    Navigation --> BrowserClient
    FormSubmit --> BrowserClient
    Concurrency --> BrowserClient
    DownloadsImages --> BrowserClient
    
    BrowserClient --> ServerHelper
    BrowserClient --> TestSite
    
    ServerHelper --> ServerJS
    ServerJS --> Camoufox
    
    TestSite -.provides test pages.-> BrowserClient
```

**Sources:** [tests/e2e/tabLifecycle.test.js:1-10](), [tests/e2e/navigation.test.js:1-10](), [tests/e2e/formSubmission.test.js:1-10](), [tests/e2e/concurrency.test.js:1-10](), [tests/helpers/client.js:4-12]()

## Test Organization

### Tab Lifecycle Tests

The `tabLifecycle.test.js` suite validates fundamental tab management operations:

| Test Case | Purpose |
|-----------|---------|
| `health check returns camoufox engine` | Validates `/health` endpoint returns `{ok: true, engine: 'camoufox'}`. |
| `create tab without URL` | Tests `POST /tabs` without URL parameter creates `about:blank` tab. |
| `create tab with URL` | Tests `POST /tabs` with URL parameter navigates to specified page. |
| `create multiple tabs in same group` | Validates multiple tabs share same `sessionKey` but have unique `tabId`. |
| `close individual tab` | Tests `DELETE /tabs/:id` closes specific tab without affecting others. |
| `close tab group` | Tests `DELETE /tabs/group/:groupId` closes all tabs in a session group. |
| `close session clears all tabs` | Tests `DELETE /sessions/:userId` removes all tabs for user. |
| `tab stats are tracked correctly` | Validates `GET /tabs/:id/stats` returns `toolCalls` and `visitedUrls`. |

**Sources:** [tests/e2e/tabLifecycle.test.js:22-148]()

### Navigation Tests

The `navigation.test.js` suite validates browser navigation operations:

| Test Case | Purpose |
|-----------|---------|
| `navigate to URL` | Tests `POST /tabs/:id/navigate` with `url` parameter. |
| `navigate back` | Tests `POST /tabs/:id/back` returns to previous page in history. |
| `navigate forward` | Tests `POST /tabs/:id/forward` moves forward in history. |
| `refresh page` | Tests `POST /tabs/:id/refresh` reloads current page. |
| `navigation updates visited URLs` | Validates `visitedUrls` array in stats tracks navigation history. |

The refresh test uses a special test page (`/refresh-test`) that increments a counter on each page load to verify the refresh actually occurred [tests/helpers/testSite.js:141-152]().

**Sources:** [tests/e2e/navigation.test.js:22-127]()

### Form Submission and Interactions

The `formSubmission.test.js` suite validates element interaction and form handling:

| Test Case | Purpose |
|-----------|---------|
| `fill form fields and submit via button click` | Tests complete form workflow: type → click → verify submission. |
| `click button on page` | Tests `POST /tabs/:id/click` with CSS selector triggers button action. |
| `click using ref` | Tests click operation using element reference (e.g., `e1`) instead of selector. |
| `click link to navigate` | Tests clicking anchor element navigates to target URL. |

The `click using ref` test [tests/e2e/formSubmission.test.js:77-104]() demonstrates the system's ability to parse element references from an ARIA snapshot and interact with them directly.

**Sources:** [tests/e2e/formSubmission.test.js:19-125]()

### Downloads and Images

The `downloadsImages.test.js` suite validates the retrieval of non-textual data:

| Test Case | Purpose |
|-----------|---------|
| `GET /tabs/:tabId/images` | Validates extraction of image sources and base64 data. |
| `GET /tabs/:tabId/downloads` | Validates the browser's ability to capture triggered file downloads. |

The download test [tests/e2e/downloadsImages.test.js:37-72]() verifies that clicking a download link [tests/helpers/testSite.js:226]() results in a captured file with a `suggestedFilename` and `dataBase64` content.

**Sources:** [tests/e2e/downloadsImages.test.js:16-72]()

### Concurrency and Locking

The `concurrency.test.js` suite validates thread-safety and isolation:

| Test Case | Purpose |
|-----------|---------|
| `concurrent operations on same tab are serialized` | Validates tab-level locking prevents race conditions during overlapping requests. |
| `parallel operations on different tabs work` | Tests operations on separate tabs execute in parallel without blocking. |
| `multiple clients can work independently` | Validates different `userId` sessions are isolated. |

The serialization test [tests/e2e/concurrency.test.js:16-38]() fires multiple operations (snapshot, navigate, snapshot) concurrently using `Promise.all()`.

**Sources:** [tests/e2e/concurrency.test.js:16-96]()

## BrowserClient Test Helper

The `BrowserClient` class in [tests/helpers/client.js:4-214]() provides a typed JavaScript wrapper around the REST API for testing.

Title: BrowserClient to API Mapping
```mermaid
graph LR
    subgraph "BrowserClient (Code Entity)"
        BC_Create["createTab(url)"]
        BC_Navigate["navigate(tabId, urlOrMacro)"]
        BC_Click["click(tabId, options)"]
        BC_Snap["getSnapshot(tabId, options)"]
        BC_Down["getDownloads(tabId, options)"]
    end
    
    subgraph "REST API Endpoints (System Space)"
        API_Tabs["POST /tabs"]
        API_Nav["POST /tabs/:id/navigate"]
        API_Click["POST /tabs/:id/click"]
        API_Snap["GET /tabs/:id/snapshot"]
        API_Down["GET /tabs/:id/downloads"]
    end
    
    BC_Create --> API_Tabs
    BC_Navigate --> API_Nav
    BC_Click --> API_Click
    BC_Snap --> API_Snap
    BC_Down --> API_Down
```

**Sources:** [tests/helpers/client.js:4-160]()

### Core Request Method

The `request()` method at [tests/helpers/client.js:14-55]() handles all HTTP communication:
- Sets timeout using `AbortController` (default `CI_TIMEOUT`) [tests/helpers/client.js:11-17]().
- Parses response based on `content-type` header: `application/json` for data, `image/` for screenshots (returning `ArrayBuffer`), and `text/` for raw responses [tests/helpers/client.js:33-47]().

### Interaction Logic

The `type()` method at [tests/helpers/client.js:103-121]() includes convenience features:
- If `clear` is specified, it clicks the element and sends `Control+a` before typing [tests/helpers/client.js:107-111]().
- If `pressEnter` is true, it sends an `Enter` key press after typing [tests/helpers/client.js:116-118]().

The `navigate()` method [tests/helpers/client.js:82-90]() supports search macros (e.g., `@google_search`) by parsing the string and sending the `macro` and `query` parameters to the API.

**Sources:** [tests/helpers/client.js:82-121]()

### Polling Utilities

The client includes polling logic to handle asynchronous browser behavior:
- `waitForSnapshotContains(tabId, text)`: Polls the snapshot until specific text appears [tests/helpers/client.js:177-191]().
- `waitForUrl(tabId, pattern)`: Polls until the browser URL matches a string or regex [tests/helpers/client.js:194-213]().

**Sources:** [tests/helpers/client.js:177-213]()

## Test Setup and Teardown Pattern

All E2E test suites utilize a shared environment and standardized lifecycle hooks.

Title: Test Lifecycle Flow
```mermaid
sequenceDiagram
    participant J as Jest
    participant S as Global Setup (sharedEnv.js)
    participant T as Test Case
    participant C as BrowserClient
    participant API as server.js
    
    J->>S: getSharedEnv()
    S-->>J: serverUrl, testSiteUrl
    
    J->>T: Run Test
    T->>C: new BrowserClient(serverUrl)
    T->>C: createTab(testSiteUrl)
    C->>API: POST /tabs
    API-->>C: tabId
    
    T->>C: click(tabId, { selector: '#btn' })
    C->>API: POST /tabs/:id/click
    API-->>C: { ok: true }
    
    T->>C: cleanup()
    C->>API: DELETE /sessions/:userId
    API-->>C: { ok: true }
    J->>T: Test Complete
```

**Sources:** [tests/e2e/sharedEnv.js:1-10](), [tests/e2e/formSubmission.test.js:11-15](), [tests/helpers/client.js:193-206]()

### Cleanup Mechanism

The `cleanup()` method at [tests/helpers/client.js:193-206]() is critical for preventing resource leaks in the test environment. It iterates through all `tabs` created by the client instance and closes them, followed by a `DELETE /sessions/:userId` call to destroy the `BrowserContext`.

**Sources:** [tests/helpers/client.js:193-206]()

---

# Page: Test Helpers

# Test Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run.sh](run.sh)
- [tests/e2e/downloadsImages.test.js](tests/e2e/downloadsImages.test.js)
- [tests/helpers/client.js](tests/helpers/client.js)
- [tests/helpers/startServer.js](tests/helpers/startServer.js)
- [tests/helpers/testSite.js](tests/helpers/testSite.js)
- [tests/unit/cookies.test.js](tests/unit/cookies.test.js)
- [tests/unit/downloads.test.js](tests/unit/downloads.test.js)

</details>



This page documents the test helper utilities that simplify writing end-to-end tests for the camofox-browser REST API. These helpers provide **server lifecycle management** (starting/stopping the server process for isolated test environments), a **fluent client API** (`BrowserClient`), and a **local test server** (`testSite.js`) to provide stable targets for navigation and interaction tests.

For information about the overall test infrastructure and test scripts, see [Testing Overview](#8.1). For documentation of the actual E2E test suite that uses these helpers, see [E2E Test Suite](#8.2).

## Overview

The test helpers are located in `tests/helpers/` and consist of the following modules:

| Module | Purpose | Key Exports |
|--------|---------|-------------|
| `startServer.js` | Server process lifecycle management | `startServer()`, `stopServer()`, `getServerUrl()` |
| `client.js` | Fluent HTTP client for API testing | `BrowserClient` class, `createClient()` |
| `testSite.js` | Local Express server with test pages | `createTestApp()`, `startTestSite()`, `stopTestSite()` |
| `test-env.js` | Shared constants for testing | `CI_TIMEOUT`, `LOCAL_TEST_PORT` |

These helpers enable isolated test execution by spawning ephemeral server instances and providing a type-safe client interface that tracks tab lifecycle and handles cleanup automatically.

**Sources:** [tests/helpers/startServer.js:1-90](), [tests/helpers/client.js:1-224](), [tests/helpers/testSite.js:1-240]()

## Test Helper Architecture

```mermaid
graph TB
    subgraph "Test Suite (Jest)"
        TestFile["E2E Test File<br/>(e.g., tests/e2e/server.test.js)"]
        JestSetup["beforeAll / afterAll"]
    end
    
    subgraph "tests/helpers/startServer.js"
        startServer["startServer(port, extraEnv)"]
        stopServer["stopServer()"]
        launchServer["launchServer() call"]
        serverProcess["serverProcess<br/>(ChildProcess)"]
    end
    
    subgraph "tests/helpers/testSite.js"
        testApp["Express Test App"]
        testSiteRoutes["Routes: /pageA, /typing,<br/>/click, /download-file"]
    end
    
    subgraph "tests/helpers/client.js"
        BrowserClient["BrowserClient Class"]
        tabMethods["createTab(), navigate(),<br/>click(), type(), snapshot()"]
        cleanup["cleanup()"]
    end
    
    subgraph "External Processes"
        CamofoxSrv["Camofox Server Process<br/>(server.js)"]
    end
    
    TestFile --> JestSetup
    JestSetup --> startServer
    JestSetup --> testApp
    startServer --> launchServer
    launchServer -.spawns.-> CamofoxSrv
    
    JestSetup --> BrowserClient
    BrowserClient -.requests.-> CamofoxSrv
    CamofoxSrv -.browses.-> testApp
    
    BrowserClient --> cleanup
    cleanup -.DELETE.-> CamofoxSrv
    
    style BrowserClient fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CamofoxSrv fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [tests/helpers/startServer.js:36-41](), [tests/helpers/client.js:4-12](), [tests/helpers/testSite.js:6-235]()

## Server Management Utilities

The `startServer.js` module manages the camofox-browser server process lifecycle.

### startServer(port, extraEnv)

Spawns a new server process using the `launchServer` utility and waits for the `/health` endpoint to become responsive.

**Signature:** `async function startServer(port = 0, extraEnv = {}): Promise<number>`

**Implementation Details:**
- If `port` is `0`, it selects a random port between 3100 and 4000 [tests/helpers/startServer.js:27]().
- It loads the base configuration via `loadConfig()` and merges it with `extraEnv` [tests/helpers/startServer.js:28-39]().
- It forces `DEBUG_RESPONSES: 'false'` to keep test logs clean [tests/helpers/startServer.js:39]().
- It uses `launchServer` from `lib/launcher.js` to manage the process [tests/helpers/startServer.js:36-41]().
- It polls `http://localhost:${port}/health` using `waitForServer()` until the server is ready [tests/helpers/startServer.js:49]().

**Sources:** [tests/helpers/startServer.js:26-53](), [tests/helpers/startServer.js:11-24]()

### stopServer()

Gracefully terminates the server process.

**Implementation Details:**
- Sends `SIGTERM` to the child process [tests/helpers/startServer.js:64]().
- Sets a 5-second timeout to send `SIGKILL` if the process hasn't exited [tests/helpers/startServer.js:66-70]().
- Resolves once the `close` event is emitted [tests/helpers/startServer.js:58-62]().

**Sources:** [tests/helpers/startServer.js:55-73]()

## BrowserClient Class

The `BrowserClient` class provides a fluent API for interacting with the REST endpoints. It automatically manages `userId` and `sessionKey` (also referred to as `listItemId`) to maintain session isolation during tests.

### Initialization and State

Each instance of `BrowserClient` represents a unique user session.

- **userId**: Generated as a random UUID [tests/helpers/client.js:7]().
- **sessionKey**: Generated as a random UUID [tests/helpers/client.js:8]().
- **tabs**: An array that tracks `tabId`s created by this client for automatic cleanup [tests/helpers/client.js:10]().

**Sources:** [tests/helpers/client.js:4-12]()

### Core Request Wrapper

The `request(method, path, body, options)` method handles all HTTP communication.

- **Timeouts**: Uses `AbortController` to enforce the `CI_TIMEOUT` [tests/helpers/client.js:16-17]().
- **Response Parsing**: Automatically handles `application/json` (returns object), `image/*` (returns `ArrayBuffer`), and plain text [tests/helpers/client.js:33-47]().
- **Error Handling**: Throws errors for non-OK status codes, including the response data for debugging [tests/helpers/client.js:36-41]().

**Sources:** [tests/helpers/client.js:14-55]()

### Key Client Methods

| Method | REST Endpoint | Description |
|--------|---------------|-------------|
| `createTab(url)` | `POST /tabs` | Creates a tab and tracks its ID [tests/helpers/client.js:63-80](). |
| `navigate(id, url)` | `POST /tabs/:id/navigate` | Supports URLs or `@macro` syntax [tests/helpers/client.js:82-90](). |
| `getSnapshot(id)` | `GET /tabs/:id/snapshot` | Retrieves ARIA snapshot with refs [tests/helpers/client.js:92-97](). |
| `click(id, opts)` | `POST /tabs/:id/click` | Clicks via `selector` or `ref` [tests/helpers/client.js:99-101](). |
| `type(id, opts)` | `POST /tabs/:id/type` | Types text; supports `clear: true` and `pressEnter: true` [tests/helpers/client.js:103-121](). |
| `getDownloads(id)` | `GET /tabs/:id/downloads` | Retrieves captured browser downloads [tests/helpers/client.js:154-160](). |
| `cleanup()` | Multiple | Closes all tracked tabs and the session [tests/helpers/client.js:193-206](). |

**Sources:** [tests/helpers/client.js:62-206]()

## Local Test Site (`testSite.js`)

The `testSite.js` module provides a local Express server used as a target for E2E tests. This ensures tests are not dependent on external website availability or changing DOM structures.

### Page Routes and Purpose

| Route | Purpose | Features |
|-------|---------|----------|
| `/pageA`, `/pageB` | Navigation | Simple links between pages [tests/helpers/testSite.js:15-37](). |
| `/typing` | Input testing | Input field with live preview div [tests/helpers/testSite.js:58-72](). |
| `/enter` | Key events | Redirects when Enter is pressed in input [tests/helpers/testSite.js:76-92](). |
| `/form` | Form submission | POST form that redirects to `/submitted` [tests/helpers/testSite.js:108-138](). |
| `/click` | Interaction | Button that updates text on click [tests/helpers/testSite.js:161-176](). |
| `/download-file` | Downloads | Serves a text file with `Content-Disposition: attachment` [tests/helpers/testSite.js:231-236](). |
| `/images-page` | Image extraction | Contains a base64 encoded PNG image [tests/helpers/testSite.js:208-217](). |

**Sources:** [tests/helpers/testSite.js:15-236]()

## Data Flow: Interaction Testing

The following diagram illustrates the flow when a test uses the `BrowserClient` to interact with an element on the local `testSite`.

```mermaid
sequenceDiagram
    participant Test as "Jest Test"
    participant Client as "BrowserClient"
    participant Srv as "Camofox Server"
    participant CF as "Camoufox (Playwright)"
    participant Site as "testSite.js"

    Test->>Client: type(tabId, { ref: 'e1', text: 'hello', pressEnter: true })
    
    Note over Client: clear: true logic
    Client->>Srv: POST /tabs/:id/click { ref: 'e1' }
    Srv->>CF: locator('[data-camofox-ref="e1"]').click()
    
    Client->>Srv: POST /tabs/:id/press { key: 'Control+a' }
    Srv->>CF: page.keyboard.press('Control+a')

    Note over Client: Main typing
    Client->>Srv: POST /tabs/:id/type { ref: 'e1', text: 'hello' }
    Srv->>CF: locator('[data-camofox-ref="e1"]').fill('hello')
    CF->>Site: (DOM Updates)

    Note over Client: pressEnter: true logic
    Client->>Srv: POST /tabs/:id/press { key: 'Enter' }
    Srv->>CF: page.keyboard.press('Enter')
    CF->>Site: GET /entered?value=hello
    Site-->>CF: 200 OK (HTML)
    
    Srv-->>Client: 200 OK { success: true }
    Client-->>Test: result
```

**Sources:** [tests/helpers/client.js:103-121](), [tests/helpers/testSite.js:76-105]()

## Test Environment Setup

Tests typically use `globalSetup.js` and `globalTeardown.js` (referenced in Jest config) to manage the shared server instances.

### Shared Environment
The `tests/e2e/sharedEnv.js` module (implied by usage in [tests/e2e/downloadsImages.test.js:9-12]()) provides the `serverUrl` and `testSiteUrl` to individual test files.

### Downloads and Images Testing
Specialized helpers in `lib/downloads.js` are tested via unit tests to ensure filename sanitization and MIME type guessing work correctly before being used in the E2E flow.

- **Sanitization**: `sanitizeFilename` replaces dangerous characters and truncates long names [tests/unit/downloads.test.js:14-39]().
- **MIME Guessing**: `guessMimeTypeFromName` maps extensions like `.png` to `image/png` [tests/unit/downloads.test.js:41-61]().
- **Cleanup**: `clearTabDownloads` ensures temporary files are deleted from the OS after the tab is closed [tests/unit/downloads.test.js:63-87]().

**Sources:** [tests/unit/downloads.test.js:1-191](), [tests/e2e/downloadsImages.test.js:1-73]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-close-old-reports.yml](.github/workflows/auto-close-old-reports.yml)
- [lib/reporter.js](lib/reporter.js)
- [server.js](server.js)
- [tests/unit/reporter.test.js](tests/unit/reporter.test.js)

</details>



This page provides deep dives into the internal mechanisms and advanced implementation details of camofox-browser. Topics include concurrency control, page loading detection, automatic dialog dismissal, element reference generation, and screenshot handling. These details are useful for contributors, advanced users debugging issues, or those seeking to understand the system's low-level behavior.

For high-level system concepts, see [Core Concepts](#3). For API usage, see [REST API Reference](#4) or [OpenClaw Plugin Integration](#5).

---

## 9.1 Concurrency & Tab Locking

### Overview
camofox-browser implements **per-tab operation locking** to serialize concurrent operations on the same tab. Without this mechanism, race conditions could occur when multiple requests attempt to navigate, click, or snapshot the same tab simultaneously, leading to Playwright errors or inconsistent state.

### Implementation
The locking mechanism uses a `Map<tabId, Promise>` to track active operations per tab:

**Data Structure**: `tabLocks` Map
- **Key**: `tabId` (string UUID)
- **Value**: Promise representing the currently executing operation
- **Location**: [server.js:35]()

**Lock Manager**: `withTabLock(tabId, operation)` function
- **Location**: [server.js:37-60]()
- **Behavior**:
  1. Retrieves pending promise for the tab (if any).
  2. Waits for pending operation to complete (ignoring its error to avoid blocking the queue).
  3. Executes new operation and stores its promise.
  4. Cleans up lock entry when operation completes.

**User-Level Limit**: `withUserLimit(userId, fn)`
- **Location**: [server.js:63-78]()
- **Behavior**: Enforces `MAX_CONCURRENT_SESSIONS` (default: 10) to prevent resource exhaustion [server.js:18]().

### Lock Acquisition Flow

```mermaid
flowchart TD
    Start["Operation Request<br/>(navigate, click, etc)"]
    CheckLock["Check tabLocks.get(tabId)"]
    HasPending{"Pending<br/>operation?"}
    WaitPending["await pending<br/>(serialize)"]
    Execute["Execute operation()"]
    StorePromise["tabLocks.set(tabId, promise)"]
    Complete["Operation completes"]
    Cleanup["if tabLocks.get(tabId) === promise:<br/>tabLocks.delete(tabId)"]
    Return["Return result"]
    
    Start --> CheckLock
    CheckLock --> HasPending
    HasPending -->|Yes| WaitPending
    HasPending -->|No| Execute
    WaitPending --> Execute
    Execute --> StorePromise
    StorePromise --> Complete
    Complete --> Cleanup
    Cleanup --> Return
```

**Diagram: Per-Tab Lock Acquisition and Cleanup**

Sources: [server.js:37-60](), [server.js:63-78]()

For more details on serialization and enforcement, see [Concurrency & Tab Locking](#9.1).

---

## 9.2 Page Ready Detection

### Overview
`waitForPageReady(page, options)` implements a sophisticated algorithm to detect when a page is fully loaded and interactive. This is critical for reliable snapshots and interactions, especially with modern JavaScript frameworks that hydrate content after the initial DOM load.

**Location**: [server.js:142-184]()

### Algorithm Phases
The detection algorithm runs in sequential phases:

1.  **DOM Content Loaded**: `page.waitForLoadState('domcontentloaded')` [server.js:146]().
2.  **Network Idle (Optional)**: Waits for 500ms of network silence [server.js:148-152]().
3.  **Framework Hydration**: Detects React/Next.js/Vue readiness by checking `document.readyState === 'complete'` and verifying that the last 5 network resources were loaded >400ms ago [server.js:156-172]().
4.  **Paint Completion**: Uses a double `requestAnimationFrame` (RAF) and a final 200ms timeout to ensure visual rendering is committed [server.js:169-174]().

For more details on hydration detection and network idle logic, see [Page Ready Detection](#9.2).

---

## 9.3 Consent Dialog Dismissal

### Overview
`dismissConsentDialogs(page)` automatically detects and dismisses common consent/privacy dialogs (cookie banners, GDPR notices) immediately after page load. This clears overlays that might obstruct AI agent interactions.

**Location**: [server.js:186-229]()

### Selector Patterns
The function tests 20+ CSS selectors in sequence, including:
- **OneTrust**: `#onetrust-accept-btn-handler` [server.js:190]().
- **ARIA Patterns**: `button[aria-label="Accept all"]` [server.js:196]().
- **Class Matchers**: `[class*="consent"] button[class*="accept"]` [server.js:207]().

For the full list of selector patterns and the dismissal algorithm, see [Consent Dialog Dismissal](#9.3).

---

## 9.4 Ref Building Algorithm

### Overview
`buildRefs(page)` generates stable element references (e1, e2, e3, ...) from the page's ARIA accessibility tree. These refs provide a token-efficient way for AI agents to refer to interactive elements.

**Location**: [server.js:231-326]()

### Key Logic
- **Interactive Role Filtering**: Includes roles like `button`, `link`, `textbox`, and `checkbox`, but explicitly excludes `combobox` to avoid triggering complex widgets [server.js:283-287]().
- **Nth Disambiguation**: Tracks `seenCounts` for `role:name` pairs to assign unique `nth` indices for duplicate elements [server.js:295-322]().
- **Shadow DOM**: Recursively collects elements from shadow roots up to a depth of 5 [server.js:254-271]().
- **StaleRefsError**: Thrown if an agent attempts to use a ref from a previous page state [server.js:171-178]().

For a deep dive into ARIA parsing and the disambiguation logic, see [Ref Building Algorithm](#9.4).

---

## 9.5 Screenshot Implementation

### Overview
The screenshot endpoint returns binary PNG images. It supports both viewport-only and full-page captures, the latter of which automatically handles scrolling.

**Endpoint**: `GET /tabs/:tabId/screenshot` [server.js:820-837]()

### Details
- **Binary Handling**: Returns raw `image/png` buffers rather than base64 strings to reduce overhead [server.js:833]().
- **Image Extraction**: The system can also extract individual `<img>` tags and background images via `extractPageImages` [lib/images.js]().
- **Downloads**: Captured downloads are tracked and can be retrieved via binary endpoints [lib/downloads.js]().

For details on binary handling and LLM integration, see [Screenshot Implementation](#9.5).

---

## 9.6 Proxy & GeoIP Management

### Overview
camofox-browser supports complex proxy configurations including rotation and GeoIP synchronization to ensure the browser's locale and timezone match the proxy exit point.

### Mechanisms
- **Proxy Pool**: Supports `round_robin` and `backconnect` strategies [lib/proxy.js]().
- **Google Resilience**: Detects Google bot blocks and uses `rotateGoogleTab` to refresh the session [server.js:36]().
- **Locale Sync**: Synchronizes browser `locale` and `timezoneId` with the proxy's physical location [server.js:10]().

For details on rotation strategies and locale synchronization, see [Proxy & GeoIP Management](#9.6).

---

## 9.7 Plugin System

### Overview
The system features a plugin architecture that allows extending the browser's capabilities without modifying the core server.

### Available Plugins
- **VNC Plugin**: Provides a VNC server for interactive logins and manual overrides.
- **YouTube Plugin**: Specialized extraction for YouTube transcripts.
- **Persistence Plugin**: Manages session state and cookie persistence across restarts.

For details on the plugin architecture and `lib/plugins.js`, see [Plugin System](#9.7).

---

## 9.8 Telemetry & Crash Reporting

### Overview
camofox-browser includes an opt-in crash reporter that files anonymized GitHub issues for hangs and crashes.

### Components
- **Paranoid Anonymization**: A pipeline in `lib/reporter.js` that strips IPs, emails, tokens, and local file paths from stack traces [lib/reporter.js:30-104]().
- **Watchdog**: A stall detection mechanism that monitors the event loop and resource usage [server.js:58-71]().
- **Triage**: Automated GitHub Actions that close reports from old versions or those classified as OS sleep/suspend [.github/workflows/auto-close-old-reports.yml]().

For details on the anonymization pipeline and relay architecture, see [Telemetry & Crash Reporting](#9.8).

Sources: [server.js:1-1262](), [lib/reporter.js:1-104](), [lib/proxy.js](), [lib/plugins.js](), [.github/workflows/auto-close-old-reports.yml]()

---

# Page: Concurrency & Tab Locking

# Concurrency & Tab Locking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server.js](server.js)
- [tests/e2e/concurrency.test.js](tests/e2e/concurrency.test.js)
- [tests/e2e/formSubmission.test.js](tests/e2e/formSubmission.test.js)

</details>



This page documents the tab-level operation locking mechanism that serializes concurrent operations on the same browser tab. This ensures data consistency and prevents race conditions when multiple API calls target the same tab simultaneously.

---

## Purpose and Scope

The camofox-browser server is designed to handle concurrent requests from multiple clients, potentially targeting the same browser tabs. Without proper synchronization, concurrent operations on a single tab can cause race conditions, corrupted element references, and navigation conflicts. The tab locking mechanism prevents these issues by serializing operations on a per-tab basis while allowing parallel execution across different tabs.

**Scope of this document:**
- Promise-based operation serialization via `withTabLock`
- Concurrency enforcement via `withUserLimit`
- Which API operations acquire locks and which don't
- Multi-tab and multi-client concurrency patterns
- Error handling and lock cleanup

Sources: [server.js:35-60](), [server.js:106-136]()

---

## Concurrency Architecture Overview

The server implements a **per-tab locking strategy** where operations on the same tab are serialized, but operations on different tabs can execute in parallel. Additionally, it enforces a global concurrency limit per user to prevent resource exhaustion.

### Concurrency Logic Flow

```mermaid
graph TB
    subgraph "Client Requests"
        Req1["Request 1<br/>POST /tabs/T1/navigate"]
        Req2["Request 2<br/>GET /tabs/T1/snapshot"]
        Req3["Request 3<br/>POST /tabs/T2/click"]
    end
    
    subgraph "Concurrency Control"
        WithUserLimit["withUserLimit(userId, operation)<br/>server.js:106-136"]
        WithTabLock["withTabLock(tabId, operation)<br/>server.js:35-60"]
        TabLocks["tabLocks: Map&lt;tabId, Promise&gt;<br/>server.js:35"]
    end
    
    subgraph "Execution"
        OpT1_1["Operation on T1<br/>(navigate)"]
        OpT1_2["Operation on T1<br/>(snapshot)<br/>waits for navigate"]
        OpT2["Operation on T2<br/>(click)<br/>parallel execution"]
    end
    
    Req1 --> WithUserLimit
    Req2 --> WithUserLimit
    Req3 --> WithUserLimit
    
    WithUserLimit --> WithTabLock
    WithTabLock --> TabLocks
    
    TabLocks --> OpT1_1
    TabLocks --> OpT1_2
    TabLocks --> OpT2
    
    OpT1_1 -.completes.-> OpT1_2
```

**Key Design Principles:**

| Principle | Implementation | Benefit |
|-----------|----------------|---------|
| **Tab-level granularity** | Locks keyed by `tabId` | Different tabs don't block each other |
| **User-level limits** | Semaphore via `withUserLimit` | Prevents a single user from overwhelming the server |
| **Promise-based** | Store operation promises, not mutex locks | Non-blocking, idiomatic JavaScript |
| **Automatic cleanup** | Lock removed after operation completes | No manual lock management required |

Sources: [server.js:35-60](), [server.js:106-136](), [tests/e2e/concurrency.test.js:16-38]()

---

## The `withTabLock` Mechanism

The core locking mechanism is implemented in the `withTabLock` function at [server.js:35-60](). This function wraps any async operation that needs to execute atomically on a tab.

### Implementation Details

```mermaid
sequenceDiagram
    participant Req as "Request Handler"
    participant WTL as "withTabLock(tabId, op)"
    participant Map as "tabLocks Map"
    participant Op as "Operation Promise"
    
    Req->>WTL: withTabLock('tab-123', async () => {...})
    WTL->>Map: get('tab-123')
    
    alt Lock exists (operation pending)
        Map-->>WTL: Promise (pending)
        WTL->>WTL: await pending
        Note over WTL: Blocks until previous op completes
    else No lock
        Map-->>WTL: undefined
    end
    
    WTL->>Op: Execute operation()
    WTL->>Map: set('tab-123', promise)
    
    Op-->>WTL: Result or Error
    
    WTL->>Map: delete('tab-123')
    WTL-->>Req: Return result
```

### Code Structure

The `withTabLock` function follows this pattern:

1. **Wait for pending operations** [server.js:39-46]()
   - Check if a lock exists for this `tabId` in the `tabLocks` map.
   - If yes, await the pending promise.
   - Catch and ignore errors from the previous operation to prevent a single failure from deadlocking the tab.

2. **Execute current operation** [server.js:48-50]()
   - Call the provided `operation()` function.
   - Store the returned promise in `tabLocks`.

3. **Cleanup** [server.js:52-59]()
   - Return the operation result.
   - In the `finally` block, remove the lock if it's still the current one associated with that `tabId`.

Sources: [server.js:35-60]()

---

## User Concurrency Limits (`withUserLimit`)

To prevent resource exhaustion, the server implements `withUserLimit` [server.js:106-136](), which limits the number of concurrent active requests per `userId`.

### Key Features:
- **Semaphore Logic:** Uses a counter per `userId` to track active operations.
- **Queueing:** If the limit is reached, requests are queued until a slot becomes available.
- **Timeout:** If a request remains in the queue longer than `CONCURRENCY_WAIT_TIMEOUT_MS` (default 30s), it fails with a 429 status code [server.js:118-121]().
- **Metrics:** Tracks queue depth and timeouts via `tabLockQueueDepth` and `tabLockTimeoutsTotal` [server.js:81-82]().

Sources: [server.js:106-136](), [server.js:81-82]()

---

## Operations That Use Locks

Not all operations need locks. Read-only operations that don't modify page state or element references can execute without locking.

### Locked Operations

These operations modify page state or refs and are wrapped in `withTabLock`:

| Endpoint | Lock Usage | Reason |
|----------|------------|--------|
| **POST /tabs/:id/navigate** | [server.js:456-461]() | Modifies URL, resets refs, and visited history |
| **POST /tabs/:id/click** | [server.js:605-671]() | May trigger navigation or UI changes; rebuilds refs |
| **POST /tabs/:id/type** | [server.js:698-706]() | Modifies input state |
| **POST /tabs/:id/press** | [server.js:728-730]() | May trigger actions/navigation |
| **POST /tabs/:id/back** | [server.js:774-778]() | Changes URL, resets refs |
| **POST /tabs/:id/forward** | [server.js:800-804]() | Changes URL, resets refs |
| **POST /tabs/:id/refresh** | [server.js:826-830]() | Reloads page, resets refs |
| **POST /tabs/:id/act** | [server.js:1255-1372]() | Unified interaction handler; wraps all mutations |

### Unlocked Operations

These operations only read state and typically don't acquire the tab lock:

| Endpoint | Why Unlocked |
|----------|-------------|
| **GET /tabs/:id/snapshot** | Reads page state and builds refs but doesn't modify navigation |
| **GET /tabs/:id/links** | Read-only DOM query |
| **GET /tabs/:id/screenshot** | Read-only rendering |
| **GET /tabs/:id/stats** | Reads metadata only |
| **POST /tabs/:id/scroll** | Non-blocking viewport change |

Sources: [server.js:433-469](), [server.js:588-679](), [server.js:681-713]()

---

## Multi-Tab and Multi-Client Concurrency

The locking strategy enables two key concurrency patterns:

### Pattern 1: Parallel Operations on Different Tabs

Operations on different tabs execute in parallel because each tab has its own lock in the `tabLocks` Map [server.js:35]().

**Test coverage:** [tests/e2e/concurrency.test.js:40-60]() verifies that parallel operations on different tabs complete successfully without interference.

### Pattern 2: Independent Multi-Client Sessions

Multiple clients (different `userId` values) operate independently. While they share the global `tabLocks` map, their `tabId` values are unique UUIDs, preventing collisions.

**Test coverage:** [tests/e2e/concurrency.test.js:62-96]() verifies that multiple clients can operate independently, and closing one client's session doesn't affect others.

Sources: [server.js:35](), [tests/e2e/concurrency.test.js:40-96]()

---

## Error Handling and Lock Cleanup

The locking mechanism is resilient to errors in operations. The `finally` block at [server.js:54-59]() ensures locks are always cleaned up:

```javascript
// From server.js:54-59
try {
  return await promise;
} finally {
  // Clean up if this is still the active lock
  if (tabLocks.get(tabId) === promise) {
    tabLocks.delete(tabId);
  }
}
```

**Why check the identity?**
Only delete if the promise in the map is the *exact* one this operation created. This prevents accidentally deleting a lock if a newer operation has already queued itself and replaced the map entry.

### Handling Previous Operation Failures

At [server.js:39-46](), the code awaits any pending operation but catches errors:

```javascript
// From server.js:39-46
const pending = tabLocks.get(tabId);
if (pending) {
  try {
    await pending;
  } catch (e) {
    // Previous operation failed, continue anyway
  }
}
```

This ensures that a failed navigation or click does not permanently "brick" the tab for future requests.

Sources: [server.js:35-60]()

---

## Performance Characteristics

### Latency Impact

Locking adds minimal overhead when there is no contention. When multiple requests target the same tab, latency increases linearly as operations are queued.

### Throughput Optimization

The system is optimized for **multi-tab throughput**. To maximize performance, AI agents should:
1. Distribute work across multiple tabs.
2. Use `GET /tabs/:id/snapshot` to refresh element references before performing a sequence of interactions.
3. Avoid firing rapid-fire mutations at a single tab without waiting for the previous response.

Sources: [server.js:35-60](), [tests/e2e/concurrency.test.js:16-38]()

---

# Page: Page Ready Detection

# Page Ready Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/metrics.js](lib/metrics.js)
- [lib/request-utils.js](lib/request-utils.js)
- [server.js](server.js)
- [tests/unit/navigationTimeout.test.js](tests/unit/navigationTimeout.test.js)

</details>



## Purpose & Scope

This document explains the internal `waitForPageReady` algorithm that determines when a web page has fully loaded and is ready for interaction. The algorithm goes beyond standard browser load events to handle modern JavaScript frameworks (React, Next.js, Vue) that hydrate content after initial page load.

For information about automatic dismissal of consent dialogs (which happens as part of page ready detection), see [Consent Dialog Dismissal](#9.3). For information about how page ready detection is used during ref building, see [Ref Building Algorithm](#9.4).

**Sources:** [server.js:142-184]()

---

## The Problem: Modern Web Frameworks

Standard browser load events (`DOMContentLoaded`, `load`) fire before single-page applications (SPAs) and server-side rendered frameworks complete their client-side hydration. This creates several issues:

| Issue | Description | Impact |
|-------|-------------|--------|
| **Incomplete Hydration** | React/Next.js/Vue attach event handlers after initial DOM load | Click interactions fail or target wrong elements |
| **Lazy Rendering** | Components render progressively as data fetches complete | ARIA snapshot captures incomplete page structure |
| **Network Activity** | Background API calls continue after load event | Page state changes unexpectedly during automation |
| **Pending Animations** | CSS transitions and JS animations still in progress | Element positions/visibility unstable |

The `waitForPageReady` function addresses these issues by implementing a multi-stage detection algorithm that waits for true page stability.

**Sources:** [server.js:142-184](), [server.js:154-173]()

---

## Algorithm Overview

The `waitForPageReady` function implements a four-stage detection process:

```mermaid
graph TB
    Start["waitForPageReady(page, options)"]
    Stage1["Stage 1: Basic Load State<br/>waitForLoadState('domcontentloaded')"]
    Stage2["Stage 2: Network Idle (Optional)<br/>waitForLoadState('networkidle')"]
    Stage3["Stage 3: Framework Hydration Loop<br/>40 iterations × 250ms max"]
    Stage4["Stage 4: Final Stabilization<br/>200ms timeout + dismissConsentDialogs"]
    Return["return true"]
    Error["catch errors → return false"]
    
    Start --> Stage1
    Stage1 --> Stage2
    Stage2 -->|"timeout allowed"| Stage3
    Stage3 --> Stage4
    Stage4 --> Return
    
    Stage1 -.->|"timeout"| Error
    Stage2 -.->|"timeout (ignored)"| Stage3
    Stage3 -.->|"error (ignored)"| Stage4
    Stage4 -.->|"error"| Return
    
    style Stage3 stroke-width:3px
```

**Diagram: waitForPageReady Algorithm Stages**

The algorithm is designed to be resilient - only Stage 1 failures are fatal. Stages 2-4 catch and log errors but continue execution, ensuring automation doesn't fail on edge cases.

**Sources:** [server.js:142-184]()

---

## Stage 1: Basic Load State

```javascript
await page.waitForLoadState('domcontentloaded', { timeout });
```

This stage waits for the browser's native `DOMContentLoaded` event, which fires when the HTML document has been fully parsed (but not necessarily rendered or hydrated). The default timeout is 10 seconds.

**Purpose:** Ensures the DOM tree exists before attempting further inspection.

**Failure Handling:** Throws exception if timeout expires - this is the only fatal stage.

**Sources:** [server.js:146]()

---

## Stage 2: Network Idle (Optional)

```javascript
if (waitForNetwork) {
  await page.waitForLoadState('networkidle', { timeout: 5000 }).catch(() => {
    console.log('waitForPageReady: networkidle timeout (continuing anyway)');
  });
}
```

This stage uses Playwright's `networkidle` state, which considers the network idle when there are no more than 2 network connections for at least 500ms. This catches most background API calls and resource loads.

**Configuration:** Controlled by the `waitForNetwork` option (default: `true`). Set to `false` when called from `buildRefs` to avoid double-waiting.

**Failure Handling:** Timeout after 5 seconds is caught and logged, but execution continues. This prevents blocking on pages with long-polling or streaming connections.

**Sources:** [server.js:148-152]()

---

## Stage 3: Framework Hydration Detection

This is the most sophisticated stage, implementing a custom detection loop that identifies when React/Next.js/Vue frameworks have completed hydration and the page is truly interactive.

```mermaid
graph TB
    LoopStart["Start: i = 0"]
    CheckCounter{"i < 40?"}
    GetEntries["entries = performance.getEntriesByType('resource')"]
    CheckRecent["recentEntries = entries.slice(-5)"]
    CalcQuiet["netQuiet = all entries > 400ms old"]
    CheckReady{"readyState === 'complete'<br/>AND netQuiet?"}
    DoubleRAF["await requestAnimationFrame × 2"]
    Break["break (exit loop)"]
    Wait["await setTimeout(250ms)"]
    Increment["i++"]
    Continue["continue to next iteration"]
    
    LoopStart --> CheckCounter
    CheckCounter -->|"yes"| GetEntries
    CheckCounter -->|"no (timeout)"| Continue
    GetEntries --> CheckRecent
    CheckRecent --> CalcQuiet
    CalcQuiet --> CheckReady
    CheckReady -->|"yes (ready)"| DoubleRAF
    CheckReady -->|"no (not ready)"| Wait
    DoubleRAF --> Break
    Wait --> Increment
    Increment --> CheckCounter
    
    style CheckReady stroke-width:3px
    style DoubleRAF stroke-width:2px
```

**Diagram: Framework Hydration Loop Logic**

### Implementation Details

The loop executes inside `page.evaluate()` to run client-side JavaScript:

```javascript
await page.evaluate(async () => {
  for (let i = 0; i < 40; i++) {
    // Check if network is quiet (no recent resource loads)
    const entries = performance.getEntriesByType('resource');
    const recentEntries = entries.slice(-5);
    const netQuiet = recentEntries.every(e => (performance.now() - e.responseEnd) > 400);
    
    if (document.readyState === 'complete' && netQuiet) {
      // Double RAF to ensure paint is complete
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      break;
    }
    await new Promise(r => setTimeout(r, 250));
  }
});
```

**Key Parameters:**

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| **Max iterations** | 40 | Allows up to 10 seconds (40 × 250ms) for hydration |
| **Poll interval** | 250ms | Balance between responsiveness and CPU usage |
| **Resource window** | Last 5 entries | Detects ongoing network activity without false positives |
| **Quiet threshold** | 400ms | Resources must be >400ms old to consider network quiet |

**Network Quiet Detection:** Instead of relying on browser load states, this uses `performance.getEntriesByType('resource')` to directly inspect resource timing. The last 5 resource loads must all have completed >400ms ago. This catches React data fetching, lazy-loaded chunks, and API calls.

**Double requestAnimationFrame:** After detecting readiness, the algorithm waits for two animation frames. This ensures:
1. First RAF: Browser has processed pending DOM updates
2. Second RAF: Browser has completed paint and the visual frame is ready

This pattern mirrors the Swift implementation mentioned in the code comments.

**Failure Handling:** Wrapped in a catch block. If the evaluate script fails, execution continues to Stage 4.

**Sources:** [server.js:154-173]()

---

## Stage 4: Final Stabilization & Consent Dismissal

```javascript
await page.waitForTimeout(200);
await dismissConsentDialogs(page);
```

After the hydration loop completes, the algorithm applies two final stabilization steps:

### 200ms Settling Period

An additional 200ms delay allows any final micro-interactions to complete (e.g., focus events, input validation, analytics scripts).

### Automatic Consent Dismissal

The function calls `dismissConsentDialogs(page)`, which attempts to automatically close common cookie consent and privacy dialogs using 20+ selector patterns. This prevents consent overlays from blocking automation.

For detailed information about consent dismissal patterns and logic, see [Consent Dialog Dismissal](#9.3).

**Sources:** [server.js:174-178](), [server.js:186-229]()

---

## Function Signature & Options

```javascript
async function waitForPageReady(page, options = {})
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `page` | Playwright.Page | required | The page object to wait on |
| `options.timeout` | number | `10000` | Max time (ms) for Stage 1 (domcontentloaded) |
| `options.waitForNetwork` | boolean | `true` | Whether to wait for network idle in Stage 2 |

### Return Value

Returns `true` if page is ready, `false` if any stage times out (except Stage 1, which throws).

**Sources:** [server.js:142-143]()

---

## Usage Patterns Across the Codebase

```mermaid
graph LR
    subgraph "Direct Callers"
        BuildRefs["buildRefs(page)"]
        GetSnapshot["getAriaSnapshot(page)"]
        WaitEndpoint["POST /tabs/:id/wait"]
    end
    
    subgraph "waitForPageReady Invocation"
        WaitDefault["waitForPageReady(page,<br/>{waitForNetwork: true})"]
        WaitNoNet["waitForPageReady(page,<br/>{waitForNetwork: false})"]
    end
    
    subgraph "Indirect Callers (via buildRefs)"
        Navigate["POST /tabs/:id/navigate"]
        Click["POST /tabs/:id/click"]
        Back["POST /tabs/:id/back"]
        Forward["POST /tabs/:id/forward"]
        Refresh["POST /tabs/:id/refresh"]
        Snapshot["GET /tabs/:id/snapshot"]
    end
    
    BuildRefs --> WaitNoNet
    GetSnapshot --> WaitNoNet
    WaitEndpoint --> WaitDefault
    
    Navigate -.-> BuildRefs
    Click -.-> BuildRefs
    Back -.-> BuildRefs
    Forward -.-> BuildRefs
    Refresh -.-> BuildRefs
    Snapshot -.-> BuildRefs
    
    style BuildRefs stroke-width:3px
    style WaitNoNet stroke-width:2px
```

**Diagram: waitForPageReady Call Graph**

### Direct Usage

**buildRefs** ([server.js:231-326]()): Calls `waitForPageReady` with `waitForNetwork: false` because it's already been called during navigation. This avoids double-waiting and speeds up ref building.

**getAriaSnapshot** ([server.js:328-334]()): Also uses `waitForNetwork: false` for the same reason - typically called after `buildRefs` which has already waited.

**POST /tabs/:id/wait** ([server.js:511-526]()): Explicit endpoint that allows users to manually trigger page ready detection with custom timeout and network waiting options. Rarely used directly - most operations call `buildRefs` which handles waiting automatically.

### Indirect Usage

Most navigation and interaction endpoints call `buildRefs` after performing their action, which internally calls `waitForPageReady`. This ensures element references are built from a stable, fully-loaded page.

**Sources:** [server.js:239](), [server.js:332](), [server.js:519](), [server.js:422](), [server.js:606](), [server.js:716](), [server.js:742](), [server.js:768](), [server.js:445]()

---

## Comparison with Standard Playwright Waits

Playwright provides several built-in wait mechanisms. The table below compares them with `waitForPageReady`:

| Wait Strategy | What It Detects | Limitation |
|--------------|-----------------|------------|
| `waitForLoadState('load')` | Native `load` event | Fires before framework hydration |
| `waitForLoadState('domcontentloaded')` | DOM tree parsed | No render or hydration detection |
| `waitForLoadState('networkidle')` | <2 connections for 500ms | Misses long-polling, not framework-aware |
| `waitForSelector(selector)` | Specific element appears | Requires knowing what to wait for |
| **`waitForPageReady`** | **Framework hydration + network quiet + paint** | **Holistic readiness detection** |

### Why Custom Logic is Necessary

1. **Framework Hydration:** Playwright has no built-in concept of React/Next.js/Vue hydration. The `readyState === 'complete' && netQuiet` check specifically targets this.

2. **Resource Timing Inspection:** Using `performance.getEntriesByType('resource')` provides more accurate network activity detection than Playwright's networkidle, which can miss ongoing activity.

3. **Double RAF Pattern:** This rendering synchronization technique is not exposed in Playwright's API but is crucial for visual stability.

4. **Automatic Consent Dismissal:** Integrated cleanup that prevents common blockers without requiring explicit handling.

5. **Resilient Timeouts:** Custom error handling allows partial failures (e.g., network idle timeout) without aborting the entire operation.

**Sources:** [server.js:142-184]()

---

## Integration with Other Systems

```mermaid
graph TB
    subgraph "Navigation Flow"
        NavStart["page.goto(url)"]
        NavComplete["URL loaded"]
    end
    
    subgraph "Page Ready Detection (9.2)"
        WaitReady["waitForPageReady(page)"]
        Stage1["domcontentloaded"]
        Stage2["networkidle"]
        Stage3["hydration loop"]
        Stage4["consent dismiss (9.3)"]
    end
    
    subgraph "Ref Building (9.4)"
        BuildStart["buildRefs(page)"]
        AriaSnap["page.ariaSnapshot()"]
        ParseYAML["Parse ARIA YAML"]
        CreateRefs["Create e1, e2, e3..."]
    end
    
    subgraph "Response"
        Return["Return refs to client"]
    end
    
    NavStart --> NavComplete
    NavComplete --> WaitReady
    WaitReady --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> BuildStart
    BuildStart --> AriaSnap
    AriaSnap --> ParseYAML
    ParseYAML --> CreateRefs
    CreateRefs --> Return
    
    style WaitReady stroke-width:3px
    style Stage3 stroke-width:2px
```

**Diagram: Page Ready Detection in Navigation & Ref Building Pipeline**

The `waitForPageReady` function serves as a critical synchronization point between navigation operations and ref building:

1. **After Navigation:** When a tab navigates to a new URL ([POST /tabs/:id/navigate]()), the page loads but may not be interactive yet.

2. **Wait for Readiness:** `waitForPageReady` blocks until all four stages complete, ensuring the page is fully hydrated.

3. **Safe Ref Building:** Only after readiness is confirmed does `buildRefs` proceed to capture the ARIA snapshot and create element references.

4. **Accurate Snapshots:** Clients receive refs that point to stable, interactive elements rather than placeholder or loading states.

This pipeline ensures that automation operates on the "real" page state that a human user would see, not intermediate loading states.

**Sources:** [server.js:419-424](), [server.js:231-326]()

---

## Performance Considerations

### Timeout Budget

The maximum time `waitForPageReady` can take:
- Stage 1 (domcontentloaded): 10s default (configurable)
- Stage 2 (networkidle): 5s (ignored if timeout)
- Stage 3 (hydration loop): 10s max (40 × 250ms)
- Stage 4 (stabilization + consent): ~0.5s

**Total maximum:** ~25 seconds per navigation

**Typical time:** 1-3 seconds for most modern SPAs

### Optimization Strategies

**Skip Network Wait When Safe:** The `waitForNetwork: false` option is used when calling `waitForPageReady` from contexts where network activity has already been confirmed quiet:

```javascript
// In buildRefs - network already checked during navigation
await waitForPageReady(page, { waitForNetwork: false });
```

This saves 5 seconds of potential timeout on pages with streaming connections.

**Poll Interval Tuning:** The 250ms poll interval balances CPU usage with responsiveness. Too fast wastes resources; too slow delays detection unnecessarily.

**Resource Window Size:** Checking only the last 5 resources prevents false positives from cached resources while still catching active loads.

**Sources:** [server.js:239](), [server.js:332]()

---

## Debugging & Observability

The function includes logging for failure cases:

```javascript
console.log('waitForPageReady: networkidle timeout (continuing anyway)');
console.log('waitForPageReady: framework hydration wait failed (continuing anyway)');
console.log(`waitForPageReady: ${err.message}`);
```

When debugging page load issues:

1. **Check server logs** for timeout messages - indicates which stage failed
2. **Use explicit wait endpoint:** Call `POST /tabs/:id/wait` with custom timeout to isolate issues
3. **Disable network waiting:** If pages have streaming connections, set `waitForNetwork: false`
4. **Inspect performance timeline:** The resource timing check can be replicated in browser DevTools

**Sources:** [server.js:150-151](), [server.js:171](), [server.js:181]()

---

## Historical Context

The code comments reference "mirrors Swift WebView.swift logic", indicating this algorithm was ported from another implementation (likely an iOS/macOS browser automation tool). The key innovations retained from that implementation:

1. **40-iteration hydration loop** with 250ms intervals
2. **400ms resource quiet threshold** 
3. **Double RAF pattern** for paint synchronization
4. **Integrated consent dismissal**

This cross-platform consistency ensures similar behavior across different automation environments.

**Sources:** [server.js:154](), [server.js:187]()

---

# Page: Consent Dialog Dismissal

# Consent Dialog Dismissal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server.js](server.js)

</details>



## Purpose and Scope

This document details the automatic consent and privacy dialog dismissal system in `camofox-browser`. The system automatically detects and dismisses common GDPR, CCPA, and cookie consent dialogs that would otherwise block AI agent interaction with web pages.

For information about the broader page readiness detection system that includes consent dismissal, see [9.2 Page Ready Detection](). For general navigation and interaction behavior, see [4.3 Navigation Endpoints]() and [4.4 Interaction Endpoints]().

## Overview

The consent dialog dismissal system automatically clicks "Accept", "Close", or "Dismiss" buttons on privacy banners and cookie consent dialogs during page load. This prevents AI agents from being blocked by mandatory consent flows that are ubiquitous on modern websites.

The system:
- Runs automatically after framework hydration during every navigation.
- Attempts dismissal using 20+ predefined selector patterns.
- Dismisses only one dialog per page load to avoid cascading unintended interactions.
- Operates silently with minimal logging.
- Mirrors patterns from the Swift WebView.swift implementation for cross-platform consistency.

**Sources:** [server.js:186-229]()

## When Dismissal Runs

Consent dialog dismissal is integrated into the `waitForPageReady` algorithm and executes automatically at specific lifecycle points:

### Diagram: Consent Dismissal in Page Load Sequence
```mermaid
graph TB
    Navigate["page.goto()"]
    DOMLoad["waitForLoadState('domcontentloaded')"]
    NetworkIdle["waitForLoadState('networkidle')"]
    FrameworkHydration["Framework Hydration Wait<br/>(40 iterations × 250ms)"]
    ConsentDismissal["dismissConsentDialogs(page)<br/>server.js:186"]
    BuildRefs["buildRefs(page)<br/>server.js:231"]
    ReturnSnapshot["Return snapshot/response"]
    
    Navigate --> DOMLoad
    DOMLoad --> NetworkIdle
    NetworkIdle --> FrameworkHydration
    FrameworkHydration --> ConsentDismissal
    ConsentDismissal --> BuildRefs
    BuildRefs --> ReturnSnapshot
```

The dismissal occurs:
1. **After framework hydration**: Ensures React/Vue/Next.js dialogs have finished rendering [server.js:166-175]().
2. **Before ref building**: Prevents consent dialog elements from cluttering accessibility snapshots [server.js:177-231]().
3. **On every navigation**: Triggered via `POST /tabs/:id/navigate`, `back`, `forward`, and `refresh` [server.js:397-432](), [server.js:702-777]().

**Sources:** [server.js:166-184](), [server.js:186-229](), [server.js:231-239]()

## Selector Pattern Categories

The system uses 20+ CSS selector patterns defined in `dismissSelectors` [server.js:188-214](). These are organized into categories, prioritizing the most common consent frameworks:

| Category | Examples | Priority |
|----------|----------|----------|
| **OneTrust** | `#onetrust-accept-btn-handler`, `#onetrust-reject-all-handler` | Highest (Checked first) |
| **Generic ARIA** | `button[aria-label="Accept all"]`, `button[aria-label="Close"]` | High |
| **Dialog Text** | `dialog button:has-text("Accept")`, `dialog button:has-text("Got it")` | Medium |
| **GDPR/CCPA** | `[class*="consent"] button[class*="accept"]`, `[class*="cookie"] button[class*="close"]` | Medium |
| **Data Attributes** | `button[data-test="cookie-accept-all"]` | Medium |
| **Overlay/Modal** | `[class*="modal"] button[class*="close"]`, `[class*="overlay"] button[class*="close"]` | Low |

### OneTrust Patterns
OneTrust is the dominant consent management platform, so its patterns are checked first to ensure high success rates on enterprise sites [server.js:189-191]().

### Generic Accessibility Patterns
Generic patterns use ARIA labels and common button text to catch dialogs that follow accessibility best practices [server.js:192-195]().

### Dialog-Scoped Patterns
Dialog-scoped patterns use Playwright's `:has-text()` pseudo-selector to match buttons specifically within `<dialog>` elements, reducing false positives [server.js:197-201]().

**Sources:** [server.js:188-214]()

## Implementation Flow

The dismissal algorithm iterates through selector patterns with strict timeout controls to avoid hanging the request.

### Diagram: dismissConsentDialogs Execution Flow
```mermaid
graph TB
    Start["dismissConsentDialogs(page)"]
    IterateSelectors["for selector in dismissSelectors"]
    LocateButton["page.locator(selector).first()"]
    CheckVisible["isVisible({ timeout: 100 })"]
    ClickButton["button.click({ timeout: 1000 })"]
    LogDismissal["console.log('🍪 Auto-dismissed...')"]
    Pause["page.waitForTimeout(300)"]
    Break["break (only dismiss one)"]
    Return["return"]
    
    Start --> IterateSelectors
    IterateSelectors --> LocateButton
    LocateButton --> CheckVisible
    CheckVisible -->|visible| ClickButton
    CheckVisible -->|not visible| IterateSelectors
    ClickButton -->|success| LogDismissal
    ClickButton -->|error| IterateSelectors
    LogDismissal --> Pause
    Pause --> Break
    Break --> Return
    IterateSelectors -->|no more selectors| Return
```

### Key Implementation Details

1. **First Match Only**: The loop breaks after the first successful dismissal [server.js:223](), preventing multiple dialog interactions that could disrupt page state.
2. **Short Timeouts**: 
   - Visibility check: 100ms timeout [server.js:219]().
   - Click operation: 1000ms timeout [server.js:220]().
3. **Error Suppression**: All operations use `.catch(() => {})` to silently handle missing elements or detached nodes [server.js:220-227]().
4. **Post-Dismissal Pause**: A 300ms wait after dismissal [server.js:222]() allows dialog removal animations to complete before the snapshot is taken.

**Sources:** [server.js:186-229]()

## Integration Points

### Logic Association Table

| System Name | Code Entity | File |
|-------------|-------------|------|
| Consent Logic | `dismissConsentDialogs` | [server.js:186]() |
| Readiness Logic | `waitForPageReady` | [server.js:166]() |
| Ref Generator | `buildRefs` | [server.js:231]() |
| Navigation Route | `POST /tabs/:tabId/navigate` | [server.js:397]() |

### Invocation during Navigation
Every navigation operation calls `buildRefs()`, which in turn calls `waitForPageReady()`, triggering the dismissal:

```javascript
// Example of integration in buildRefs
export async function buildRefs(page, options = {}) {
  // ...
  await waitForPageReady(page, options); // calls dismissConsentDialogs
  // ...
}
```

**Sources:** [server.js:177](), [server.js:231-239](), [server.js:397-432]()

## Performance Characteristics

| Metric | Value | Rationale |
|--------|-------|-----------|
| **Max Iteration Time** | ~2.5 seconds | Theoretical max if all 20 patterns are checked with 100ms timeouts. |
| **Typical Success Time** | 150-400ms | OneTrust patterns match early; 100ms check + click time. |
| **No Dialog Overhead** | 200-500ms | Quick timeout failures for all patterns. |
| **Post-Dismissal Pause** | 300ms | Hardcoded wait for DOM stabilization [server.js:222](). |

The short timeouts ensure that consent dismissal does not significantly impact page load performance for the AI agent.

**Sources:** [server.js:219-222]()

## Limitations

1. **Single Dialog Only**: The logic currently breaks after the first successful click [server.js:223](). If a site has multiple layers of privacy dialogs, only the first is handled.
2. **Language Dependency**: Text-based selectors like `:has-text("Accept")` are primarily English-focused [server.js:197-201]().
3. **No Shadow DOM**: Standard Playwright locators are used; elements buried deep in closed Shadow DOMs may be missed.
4. **No Iframe Support**: Consent dialogs hosted in cross-origin iframes are generally inaccessible to the main page selectors.

**Sources:** [server.js:186-229]()

---

# Page: Ref Building Algorithm

# Ref Building Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/snapshot.js](lib/snapshot.js)
- [server.js](server.js)
- [tests/e2e/snapshot-truncation.test.js](tests/e2e/snapshot-truncation.test.js)
- [tests/unit/snapshot.test.js](tests/unit/snapshot.test.js)

</details>



This document provides a detailed explanation of the ref building algorithm implemented in the `buildRefs` function. The algorithm generates stable, short identifiers (`e1`, `e2`, `e3`, etc.) for interactive page elements by parsing accessibility snapshots and applying disambiguation logic.

For high-level information about what refs are and how they're used by API consumers, see [Element References (Refs)](#3.3). For information about how refs are consumed in interaction endpoints, see [Interaction Endpoints](#4.4).

## Purpose and Scope

The ref building algorithm is responsible for:
- Extracting interactive elements from a page's accessibility tree.
- Generating sequential ref identifiers (`e1`, `e2`, ...).
- Disambiguating duplicate elements using nth-index tracking.
- Filtering out problematic elements (date pickers, comboboxes).
- Storing ref-to-locator mappings for reliable element targeting.
- Managing large snapshots via windowing and truncation.

This algorithm runs automatically after navigation, clicks, and when snapshots are requested. It ensures that AI agents have stable, token-efficient identifiers for interacting with web pages.

**Sources:** [server.js:231-326](), [lib/snapshot.js:1-41]()

## Algorithm Overview

The `buildRefs` function executes the following high-level steps:

```mermaid
flowchart TD
    Start["buildRefs(page)"]
    CheckPage["Check page validity<br/>(not closed)"]
    WaitReady["waitForPageReady()<br/>(DOM + network)"]
    GetAria["page.locator('body')<br/>.ariaSnapshot()"]
    GetShadow["Collect shadow DOM<br/>elements (optional)"]
    ParseYaml["Parse ARIA YAML<br/>line by line"]
    FilterRoles["Filter interactive roles<br/>(button, link, textbox...)"]
    TrackNth["Track nth occurrence<br/>of role:name pairs"]
    BuildMap["Build Map<refId, {role, name, nth}>"]
    Return["Return refs Map"]
    
    Start --> CheckPage
    CheckPage --> WaitReady
    WaitReady --> GetAria
    GetAria --> GetShadow
    GetShadow --> ParseYaml
    ParseYaml --> FilterRoles
    FilterRoles --> TrackNth
    TrackNth --> BuildMap
    BuildMap --> Return
    
    CheckPage -->|"page closed"| Return
```

**Diagram:** buildRefs algorithm flow

**Sources:** [server.js:231-326]()

## ARIA Snapshot Acquisition

The algorithm begins by obtaining an accessibility snapshot using Playwright's `ariaSnapshot` API, which returns a YAML representation of the page's accessibility tree.

```mermaid
flowchart LR
    Page["page (Playwright Page)"]
    BodyLocator["page.locator('body')"]
    AriaAPI["ariaSnapshot({timeout: 10000})"]
    YamlOutput["YAML string output"]
    Retry["Retry logic on failure"]
    
    Page --> BodyLocator
    BodyLocator --> AriaAPI
    AriaAPI --> YamlOutput
    AriaAPI -->|"timeout"| Retry
    Retry --> AriaAPI
```

**Diagram:** ARIA snapshot acquisition process

The ARIA snapshot format looks like:

```yaml
- button "Submit"
- link "Learn more"
- textbox "Email"
- button "Cancel"
```

Each line follows the pattern: `- <role> "<name>"` where name is optional.

**Sources:** [server.js:241-251]()

### Shadow DOM Collection

The algorithm also attempts to collect interactive elements from shadow DOM trees (Web Components) for additional coverage:

```mermaid
flowchart TD
    Start["document.querySelectorAll('*')"]
    CheckShadow["el.shadowRoot exists?"]
    Recurse["collectFromShadow(shadowRoot, depth)"]
    MaxDepth["depth > 5?"]
    Walker["TreeWalker traversal"]
    Collect["Collect interactive elements"]
    
    Start --> CheckShadow
    CheckShadow -->|"yes"| MaxDepth
    MaxDepth -->|"no"| Recurse
    Recurse --> Walker
    Walker --> Collect
    MaxDepth -->|"yes"| End["Stop recursion"]
```

**Diagram:** Shadow DOM collection with depth limiting

This collection is best-effort; Playwright's `ariaSnapshot` already traverses shadow roots, but this provides additional coverage.

**Sources:** [server.js:254-271]()

## Interactive Element Filtering

The algorithm filters the ARIA tree to include only interactive elements that agents can meaningfully interact with.

### Included Interactive Roles

| Role | Description | Example Use Case |
|------|-------------|------------------|
| `button` | Clickable buttons | Submit forms, trigger actions |
| `link` | Navigation links | Follow URLs, navigate pages |
| `textbox` | Text input fields | Enter search queries, form data |
| `searchbox` | Search-specific inputs | Site search, filters |
| `checkbox` | Toggle options | Select preferences |
| `radio` | Mutually exclusive options | Choose one from set |
| `menuitem` | Menu selections | Dropdowns, context menus |
| `tab` | Tab navigation | Switch between views |
| `slider` | Range inputs | Adjust numeric values |
| `spinbutton` | Numeric steppers | Increment/decrement numbers |
| `switch` | Binary toggles | Enable/disable features |

**Sources:** [server.js:155-160](), [server.js:282-288]()

### Excluded Elements

The algorithm explicitly **excludes `combobox` role** to avoid triggering complex widgets:

```mermaid
flowchart LR
    AriaLine["ARIA line: combobox 'Select date'"]
    RoleCheck["role === 'combobox'?"]
    Skip["Skip (continue to next line)"]
    DatePicker["Avoids triggering<br/>date picker overlays"]
    
    AriaLine --> RoleCheck
    RoleCheck -->|"yes"| Skip
    Skip --> DatePicker
```

**Diagram:** Combobox exclusion logic

Additional skip patterns for date-related elements:

| Pattern | Regex | Reason |
|---------|-------|--------|
| Date | `/date/i` | Avoids calendar widgets |
| Calendar | `/calendar/i` | Avoids date pickers |
| Picker | `/picker/i` | Avoids complex selectors |
| Datepicker | `/datepicker/i` | Specific widget type |

**Sources:** [server.js:162-164](), [server.js:290-309]()

## Nth Disambiguation Strategy

When multiple elements share the same `role:name` combination, the algorithm uses **nth-index disambiguation** to create unique refs.

### Disambiguation Logic

```mermaid
flowchart TD
    Element["Element: button 'Submit'"]
    BuildKey["key = 'button:Submit'"]
    CheckSeen["seenCounts.has(key)?"]
    GetCount["nth = seenCounts.get(key)"]
    InitCount["nth = 0"]
    Increment["seenCounts.set(key, nth + 1)"]
    CreateRef["refs.set('e1', {role, name, nth})"]
    
    Element --> BuildKey
    BuildKey --> CheckSeen
    CheckSeen -->|"yes"| GetCount
    CheckSeen -->|"no"| InitCount
    GetCount --> Increment
    InitCount --> Increment
    Increment --> CreateRef
```

**Diagram:** Nth-index tracking for disambiguation

### Example Scenario

Consider three "Submit" buttons on a page:

```mermaid
graph LR
    subgraph "ARIA Tree"
        B1["- button 'Submit'"]
        B2["- button 'Submit'"]
        B3["- button 'Submit'"]
    end
    
    subgraph "Ref Map"
        R1["e1: {role: 'button', name: 'Submit', nth: 0}"]
        R2["e2: {role: 'button', name: 'Submit', nth: 1}"]
        R3["e3: {role: 'button', name: 'Submit', nth: 2}"]
    end
    
    B1 --> R1
    B2 --> R2
    B3 --> R3
```

**Diagram:** Nth disambiguation for duplicate elements

When `refToLocator` is called:

```javascript
// For e2 (nth: 1)
let locator = page.getByRole('button', { name: 'Submit' });
locator = locator.nth(1); // Selects second occurrence
```

This **always uses `.nth()`** to avoid Playwright's strict mode violations.

**Sources:** [server.js:295-322](), [server.js:336-348]()

## Ref Storage and Stale Handling

The `buildRefs` function returns a JavaScript `Map` stored in the `TabState`. If an interaction is attempted with a ref that no longer exists in the current map, a `StaleRefsError` is thrown.

### StaleRefsError Handling

```mermaid
flowchart TD
    Req["Interaction Request (e.g., click e5)"]
    CheckRef["Is e5 in current refs Map?"]
    Execute["Execute Playwright Action"]
    ThrowError["Throw StaleRefsError"]
    Res422["Return 422 Unprocessable Entity"]

    Req --> CheckRef
    CheckRef -->|"Yes"| Execute
    CheckRef -->|"No"| ThrowError
    ThrowError --> Res422
```

**Diagram:** Stale ref detection and error flow

**Sources:** [server.js:171-178](), [server.js:189-195]()

## Snapshot Windowing (Truncation)

To handle extremely large pages without overwhelming LLM context windows, the `windowSnapshot` function applies a windowing strategy.

### Windowing Parameters
- **MAX_SNAPSHOT_CHARS**: 80,000 (~20K tokens). [lib/snapshot.js:6]()
- **SNAPSHOT_TAIL_CHARS**: 5,000 (Reserved for footer/pagination). [lib/snapshot.js:7]()

### Truncation Algorithm

```mermaid
flowchart TD
    Input["Full YAML Snapshot"]
    CheckSize["Size > 80,000?"]
    NoTrunc["Return full YAML"]
    GetTail["Extract last 5,000 chars"]
    CalcBudget["Content Budget = 80,000 - 5,000 - marker"]
    GetChunk["Extract chunk from offset to budget"]
    BuildOutput["Chunk + Marker + Tail"]
    
    Input --> CheckSize
    CheckSize -->|"No"| NoTrunc
    CheckSize -->|"Yes"| GetTail
    GetTail --> CalcBudget
    CalcBudget --> GetChunk
    GetChunk --> BuildOutput
```

**Diagram:** Snapshot windowing and tail preservation

This ensures that even in truncated views, critical navigation links (usually found at the bottom of the page) remain accessible to the agent.

**Sources:** [lib/snapshot.js:15-39](), [tests/unit/snapshot.test.js:36-119]()

## RefToLocator Conversion

When an agent references a ref ID in an interaction request, the `refToLocator` function converts it to a Playwright locator:

```mermaid
flowchart TD
    Input["ref: 'e1'"]
    LookupInfo["info = refs.get('e1')"]
    CheckExists["info exists?"]
    ExtractData["Extract: role, name, nth"]
    CreateLocator["locator = page.getByRole(role, {name})"]
    ApplyNth["locator = locator.nth(nth)"]
    ReturnLocator["Return locator"]
    ReturnNull["Return null"]
    
    Input --> LookupInfo
    LookupInfo --> CheckExists
    CheckExists -->|"yes"| ExtractData
    CheckExists -->|"no"| ReturnNull
    ExtractData --> CreateLocator
    CreateLocator --> ApplyNth
    ApplyNth --> ReturnLocator
```

**Diagram:** Ref-to-locator conversion process

**Sources:** [server.js:336-348]()

## Ref Regeneration Triggers

Refs are **regenerated** in the following scenarios to ensure they reflect the current DOM state:

| Trigger | Function | Reason |
|---------|----------|--------|
| Navigation | `POST /tabs/:id/navigate` | Page structure changes entirely. [server.js:422]() |
| Click | `POST /tabs/:id/click` | Clicking may trigger AJAX updates or SPA navigation. [server.js:606]() |
| Form Submission | `POST /tabs/:id/type` (with Enter) | Page state changes. [server.js:644]() |
| Refresh | `POST /tabs/:id/refresh` | Full DOM reload. [server.js:768]() |
| Snapshot | `GET /tabs/:id/snapshot` | Guarantees refs in snapshot match current map. [server.js:445]() |

**Sources:** [server.js:419-424](), [server.js:605-607](), [server.js:715-717](), [tests/e2e/snapshot-truncation.test.js:94-135]()

---

# Page: Screenshot Implementation

# Screenshot Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/images.js](lib/images.js)
- [lib/launcher.js](lib/launcher.js)
- [tests/e2e/screenshot.test.js](tests/e2e/screenshot.test.js)
- [tests/unit/screenshotToolResult.test.js](tests/unit/screenshotToolResult.test.js)
- [tests/unit/sessionCleanup.test.js](tests/unit/sessionCleanup.test.js)

</details>



This document describes the screenshot functionality in camofox-browser, covering the HTTP endpoint implementation, binary PNG handling, base64 encoding for LLM integration, and image extraction from page content.

---

## Overview

The screenshot system captures PNG images of browser tabs through the `GET /tabs/:tabId/screenshot` endpoint. Unlike most other endpoints in camofox-browser that return JSON, this endpoint returns **raw binary PNG data** with `Content-Type: image/png`. This binary format is suitable for direct file storage or can be base64-encoded for integration with LLM vision APIs. Additionally, the system provides image metadata extraction via `lib/images.js`.

**Sources:** [server.js:820-837](), [tests/e2e/screenshot.test.js:1-196]()

---

## HTTP Endpoint

### Endpoint Definition

```
GET /tabs/:tabId/screenshot
```

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `userId` | string | required | User session identifier |
| `fullPage` | boolean | `false` | Capture entire page or viewport only |

**Response:**
- **Content-Type:** `image/png`
- **Body:** Raw PNG binary data
- **Error Response:** JSON with `{ error: string }` and appropriate HTTP status code

**Sources:** [server.js:820-837]()

---

## Implementation Flow

```mermaid
graph TB
    ClientRequest["Client Request<br/>GET /tabs/:tabId/screenshot<br/>?userId=...&fullPage=..."]
    ValidateTab["Validate Tab Exists<br/>normalizeUserId()<br/>findTab(session, tabId)"]
    CallPlaywright["Playwright Screenshot<br/>page.screenshot({<br/>  type: 'png',<br/>  fullPage: boolean<br/>})"]
    SetHeaders["Set Response Headers<br/>Content-Type: image/png"]
    SendBinary["Send Binary Buffer<br/>res.send(buffer)"]
    ErrorJSON["Error Response<br/>res.status(404/500)<br/>.json({ error })"]
    
    ClientRequest --> ValidateTab
    ValidateTab -->|"Tab Found"| CallPlaywright
    ValidateTab -->|"Tab Not Found"| ErrorJSON
    CallPlaywright --> SetHeaders
    SetHeaders --> SendBinary
    CallPlaywright -->|"Exception"| ErrorJSON
```

**Diagram: Screenshot Request Processing Flow**

The endpoint performs the following steps:

1. **Extract Parameters:** Parse `userId` and `fullPage` from query string [server.js:823-824]().
2. **Normalize User ID:** Convert to string format [server.js:825]().
3. **Locate Tab:** Find tab in session hierarchy [server.js:826]().
4. **Validation:** Return 404 JSON if tab not found [server.js:827]().
5. **Capture Screenshot:** Call Playwright's `page.screenshot()` [server.js:830]().
6. **Set Content-Type:** Set `image/png` header [server.js:831]().
7. **Send Binary:** Return PNG buffer directly [server.js:832]().
8. **Error Handling:** Return 500 JSON on exceptions [server.js:834-836]().

**Sources:** [server.js:820-837]()

---

## Image Extraction (lib/images.js)

Beyond full-page screenshots, camofox-browser can extract individual images from the DOM. The `extractPageImages` function uses `page.evaluate()` to scan for `<img>` elements and retrieve metadata or inline data.

### Function: extractPageImages

```javascript
async function extractPageImages(page, { includeData = false, maxBytes = MAX_DOWNLOAD_INLINE_BYTES, limit = 8 } = {})
```

This utility performs the following:
- **Discovery:** Scans for `img` tags using `document.querySelectorAll('img')` [lib/images.js:24]().
- **Metadata:** Captures `src`, `alt`, `width`, and `height` [lib/images.js:33-36]().
- **Inline Data:** If `includeData` is true, it fetches the image (with credentials) or parses data URLs [lib/images.js:45-77]().
- **Size Limits:** Enforces `maxBytes` to prevent excessive memory usage [lib/images.js:54-68]().

**Sources:** [lib/images.js:13-86]()

---

## Binary PNG Format & Magic Bytes

The screenshot endpoint returns raw PNG binary data. This is validated in E2E tests to ensure the presence of PNG magic bytes:

| Byte Index | Value | Character |
|------------|-------|-----------|
| 0          | 0x89  | -         |
| 1          | 0x50  | P         |
| 2          | 0x4E  | N         |
| 3          | 0x47  | G         |

**Sources:** [tests/e2e/screenshot.test.js:27-32](), [tests/unit/screenshotToolResult.test.js:148-152]()

---

## Historical Bug: JSON Parsing Binary Data

A historical bug existed where the OpenClaw plugin attempted to parse the binary PNG response as JSON using `res.json()`.

```mermaid
graph LR
    subgraph "OLD (Broken) Logic"
        OldFetch["fetchApi()<br/>calls res.json()"]
        OldParse["Parse Binary as JSON<br/>⚠️ THROWS ERROR"]
    end
    
    subgraph "NEW (Fixed) Logic"
        NewFetch["Fetch Endpoint"]
        NewBuffer["res.arrayBuffer()"]
        NewBase64["Buffer.from(arrayBuffer)<br/>.toString('base64')"]
        NewBlock["Image Content Block"]
    end
    
    PNGEndpoint["GET /tabs/:id/screenshot"]
    
    PNGEndpoint --> OldFetch
    OldFetch --> OldParse
    
    PNGEndpoint --> NewFetch
    NewFetch --> NewBuffer
    NewBuffer --> NewBase64
    NewBase64 --> NewBlock
```

**Diagram: Plugin Screenshot Handling Evolution**

### The Fix
The corrected logic uses `res.arrayBuffer()` to read the raw data and then converts it to a base64 string for the tool output [tests/unit/screenshotToolResult.test.js:103-126]().

**Sources:** [tests/unit/screenshotToolResult.test.js:62-71](), [tests/unit/screenshotToolResult.test.js:103-126]()

---

## Base64 Encoding for LLM Integration

For AI agents (LLMs) that require vision input, screenshots are converted to base64. The system ensures that this conversion is lossless and compatible with standard image content blocks.

### Conversion Pattern
1. Fetch the binary response [tests/e2e/screenshot.test.js:85-88]().
2. Read as `arrayBuffer` [tests/e2e/screenshot.test.js:90]().
3. Convert to base64 string: `Buffer.from(arrayBuffer).toString('base64')` [tests/e2e/screenshot.test.js:91]().

**Sources:** [tests/e2e/screenshot.test.js:79-106](), [tests/unit/screenshotToolResult.test.js:115-125]()

---

## Screenshot Options: Viewport vs Full Page

The `fullPage` parameter directly affects the binary output size. Full-page screenshots capture the entire scrollable height (e.g., 5000px), resulting in a larger byte length compared to a standard viewport capture.

```javascript
// E2E test verification
expect(fullPageBuf.byteLength).toBeGreaterThan(viewportBuf.byteLength);
```

**Sources:** [tests/e2e/screenshot.test.js:108-136](), [server.js:830]()

---

## Error Handling

Errors are returned as JSON, even though success is binary. This allows clients to distinguish between a valid image and a failure.

| Scenario | HTTP Status | Response Content-Type |
|----------|-------------|-----------------------|
| Success | 200 | `image/png` |
| Tab Not Found | 404 | `application/json` |
| Server Error | 500 | `application/json` |

**Sources:** [server.js:827](), [server.js:831-836](), [tests/e2e/screenshot.test.js:138-154]()

---

## Testing Coverage

The screenshot implementation is verified through:
- **E2E Tests:** Validating the live server's binary responses and magic bytes [tests/e2e/screenshot.test.js:16-36]().
- **Unit Tests:** Simulating mock servers to test plugin-side binary handling and base64 conversion [tests/unit/screenshotToolResult.test.js:128-168]().

**Sources:** [tests/e2e/screenshot.test.js:1-196](), [tests/unit/screenshotToolResult.test.js:1-190]()

---

# Page: Proxy & GeoIP Management

# Proxy & GeoIP Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/config.js](lib/config.js)
- [lib/proxy.js](lib/proxy.js)
- [tests/unit/proxy.test.js](tests/unit/proxy.test.js)
- [tests/unit/proxyRotation.test.js](tests/unit/proxyRotation.test.js)

</details>



This page details the proxy infrastructure and GeoIP synchronization mechanisms in `camofox-browser`. The system supports multiple rotation strategies, provider-specific credential shaping, and resilient handling of bot-detection blocks (specifically targeting Google).

## Proxy Strategies

The system implements two primary proxy strategies, managed via the `createProxyPool` factory in `lib/proxy.js` [lib/proxy.js:175-175]().

### 1. Round Robin
This strategy rotates through a fixed pool of static proxy ports. It is designed for data-center or static ISP proxies where each port corresponds to a different exit IP.
*   **Behavior**: Per-context port rotation [lib/proxy.js:172-172]().
*   **State**: Maintains an internal `index` to iterate through the `ports` array [lib/proxy.js:213-213]().
*   **Rotation**: Does not support session rotation within a single context; the proxy is fixed at context creation [lib/proxy.js:210-210]().

### 2. Backconnect
This strategy uses a single gateway (backconnect host) that routes traffic to a residential pool. It uses "sticky sessions" by embedding session IDs into the proxy username.
*   **Behavior**: Residential backconnect endpoint with provider-shaped sticky sessions [lib/proxy.js:173-173]().
*   **Session Rotation**: Supports per-context session rotation [lib/proxy.js:195-195]().
*   **Session IDs**: Generates unique IDs (e.g., `sess-1234567890ab`) for both the browser launch and individual contexts [lib/proxy.js:29-31]().

### Proxy Strategy Data Flow

Title: Proxy Strategy Implementation and Data Flow
```mermaid
graph TD
    subgraph "Configuration Space"
        ENV["process.env"] -- "PROXY_STRATEGY" --> CONFIG["loadConfig()"]
        ENV -- "PROXY_BACKCONNECT_HOST" --> CONFIG
    end

    subgraph "Code Entity Space: lib/proxy.js"
        CONFIG -- "ProxyConfig" --> POOL_FACTORY["createProxyPool(config)"]
        
        POOL_FACTORY -- "strategy === 'round_robin'" --> RR_POOL["RoundRobinPool"]
        POOL_FACTORY -- "strategy === 'backconnect'" --> BC_POOL["BackconnectPool"]
        
        RR_POOL -- "getNext()" --> RR_PROXY["{server, username, password}"]
        BC_POOL -- "getNext(sessionId)" --> BC_PROXY["{server, username, password, sessionId}"]
        
        BC_POOL -- "uses" --> PROVIDER["Provider Interface"]
        PROVIDER -- "buildSessionUsername()" --> USERNAME["DSL-formatted Username"]
    end

    subgraph "Runtime Space"
        BC_PROXY -- "BrowserContextOptions" --> PLAYWRIGHT["Playwright Context"]
    end
```
Sources: [lib/config.js:76-91](), [lib/proxy.js:175-220](), [tests/unit/proxyRotation.test.js:24-32]()

---

## Provider Interface

The `Provider` interface allows the system to support different residential proxy vendors that use varying DSLs (Domain Specific Languages) for their username-based targeting [lib/proxy.js:34-49]().

| Provider Name | Strategy | Key Characteristics |
| :--- | :--- | :--- |
| `decodo` | Backconnect | Supports granular targeting: country, state, city, zip, and session duration [lib/proxy.js:66-94](). |
| `generic` | Backconnect | Simple pass-through that appends a session suffix to the base username [lib/proxy.js:111-132](). |

### Decodo DSL Implementation
The `decodoProvider` sanitizes inputs and constructs a hyphenated string for the proxy username:
`user-{base}-country-{cc}-state-{st}-session-{id}-sessionduration-{min}` [lib/proxy.js:64-65]().

Sources: [lib/proxy.js:66-132](), [tests/unit/proxy.test.js:54-97]()

---

## GeoIP & Locale Synchronization

To maintain high anonymity, `camofox-browser` synchronizes the browser's internal locale and timezone with the proxy's geographic location.

*   **Credential Normalization**: The system automatically decodes percent-encoded proxy credentials (e.g., passwords containing `=`) to ensure compatibility with Playwright [lib/proxy.js:16-23]().
*   **Targeting Logic**: When using the `decodo` provider, geographic parameters (`country`, `state`, `city`, `zip`) are extracted from environment variables and injected into the proxy username [lib/config.js:86-89](), [lib/proxy.js:72-91]().
*   **Isolation**: Every user session (`userId`) receives a unique `sessionId` in the proxy username, ensuring that their IP remains sticky for that session but isolated from other users [tests/unit/proxyRotation.test.js:46-59]().

Sources: [lib/config.js:86-91](), [lib/proxy.js:7-23](), [lib/proxy.js:72-91]()

---

## Google Resilience Logic

The system includes specific logic to handle Google Search bot detection without restarting the entire browser process. This is primarily handled via `rotateGoogleTab` (and associated logic in the session manager).

### Resilience Mechanism
When a Google Search block is detected (e.g., a CAPTCHA or "Our systems have detected unusual traffic"), the system attempts to rotate the proxy for that specific user session.

1.  **Detection**: The system identifies a block on `google.com/search` URLs [tests/unit/proxyRotation.test.js:121-125]().
2.  **Retry Limit**: Rotation is attempted up to a maximum of 3 times (`googleRetryCount < 3`) [tests/unit/proxyRotation.test.js:108-113]().
3.  **Context Rotation**: Instead of calling `restartBrowser()`, which would kill all active user sessions, the system destroys and recreates only the affected user's `BrowserContext` [tests/unit/proxyRotation.test.js:83-106]().
4.  **Health Preservation**: Because rotation happens at the context level, the global `healthState.isRecovering` flag is not set, and the `/health` endpoint continues to return `200 OK` [tests/unit/proxyRotation.test.js:128-151]().

### Google Tab Rotation Flow

Title: Google Block Detection and Per-Context Rotation
```mermaid
sequenceDiagram
    participant T as Tab (lib/server.js)
    participant S as SessionManager
    participant P as ProxyPool (lib/proxy.js)
    participant H as HealthTracker

    T->>T: Detect Google Block (googleRetryCount < 3)
    Note over T: isGoogleSearchBlocked == true
    T->>S: Request Context Rotation (userId)
    S->>S: Destroy User BrowserContext
    S->>P: getNext(newSessionId)
    P-->>S: New Backconnect Credentials
    S->>S: Create New BrowserContext with New Proxy
    S-->>T: New Context Ready
    Note over H: healthState.isRecovering remains FALSE
    T->>T: Increment googleRetryCount
    T->>T: Navigate to lastRequestedUrl
```
Sources: [tests/unit/proxyRotation.test.js:83-151](), [lib/proxy.js:204-207]()

---

## Configuration Reference

Proxy settings are configured via environment variables and loaded into the `proxy` object within the central configuration [lib/config.js:76-91]().

| Variable | Description | Strategy |
| :--- | :--- | :--- |
| `PROXY_STRATEGY` | Either `round_robin` or `backconnect`. Defaults to `round_robin` [lib/config.js:44-47](). | Both |
| `PROXY_HOST` | Hostname for round-robin proxies [lib/config.js:79-79](). | `round_robin` |
| `PROXY_PORTS` | Range (e.g., `10001-10010`) or list (`10001,10002`) of ports [lib/config.js:26-36](). | `round_robin` |
| `PROXY_BACKCONNECT_HOST` | Gateway hostname for residential proxies [lib/config.js:84-84](). | `backconnect` |
| `PROXY_BACKCONNECT_PORT` | Gateway port (defaults to `7000`) [lib/config.js:85-85](). | `backconnect` |
| `PROXY_PROVIDER` | Vendor name (e.g., `decodo`, `generic`) [lib/config.js:78-78](). | `backconnect` |
| `PROXY_COUNTRY` | 2-letter country code for targeting [lib/config.js:86-86](). | `backconnect` |
| `PROXY_SESSION_DURATION_MINUTES` | TTL for sticky sessions (defaults to 10) [lib/config.js:90-90](). | `backconnect` |

Sources: [lib/config.js:26-47](), [lib/config.js:76-91]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [camofox.config.json](camofox.config.json)
- [lib/plugins.js](lib/plugins.js)
- [plugins/persistence/index.js](plugins/persistence/index.js)
- [plugins/persistence/plugin.test.js](plugins/persistence/plugin.test.js)
- [plugins/vnc/index.js](plugins/vnc/index.js)
- [plugins/vnc/spawn.js](plugins/vnc/spawn.js)
- [plugins/vnc/vnc-launcher.js](plugins/vnc/vnc-launcher.js)
- [plugins/vnc/vnc-watcher.sh](plugins/vnc/vnc-watcher.sh)
- [plugins/vnc/vnc.test.js](plugins/vnc/vnc.test.js)
- [plugins/youtube/apt.txt](plugins/youtube/apt.txt)
- [plugins/youtube/index.js](plugins/youtube/index.js)
- [plugins/youtube/youtube.js](plugins/youtube/youtube.js)

</details>



The Camofox Browser plugin system provides a modular architecture for extending the server's capabilities. Plugins can intercept lifecycle events, modify browser launch options, inject middleware into the Express application, and register custom REST endpoints.

## Architecture Overview

Plugins reside in the `plugins/<name>/index.js` directory and are loaded dynamically during server startup [lib/plugins.js:127-133](). Each plugin must export a `register(app, ctx, pluginConfig)` function [lib/plugins.js:159-166]().

The system uses an `EventEmitter` with an added `emitAsync` method to support mutating hooks where the core must wait for plugin execution before proceeding [lib/plugins.js:111-114]().

### Data Flow: Plugin Registration
The following diagram illustrates how plugins are initialized and integrated into the core system.

**Plugin Initialization Sequence**
```mermaid
sequenceDiagram
    participant Config as "camofox.config.json"
    participant Loader as "lib/plugins.js (loadPlugins)"
    participant Plugin as "plugins/<name>/index.js"
    participant Bus as "lib/plugins.js (createPluginEvents)"
    participant App as "Express app"

    Config->>Loader: Read "plugins" section
    Loader->>Bus: Create EventEmitter
    Loader->>Plugin: Call register(app, ctx, pluginConfig)
    Plugin->>App: Register custom routes (e.g. POST /youtube/transcript)
    Plugin->>Bus: Subscribe to hooks (e.g. session:creating)
    Loader->>Loader: Return list of loaded plugins
```
Sources: [lib/plugins.js:127-175](), [camofox.config.json:5-9](), [plugins/youtube/index.js:11-26]()

## Plugin Configuration

Plugins are configured in `camofox.config.json`. The `plugins` key supports both a simple array of names or an object for per-plugin settings [lib/plugins.js:77-94]().

| Setting | Type | Description |
|:---|:---|:---|
| `enabled` | Boolean | Toggles the plugin (defaults to true if listed) |
| `profileDir` | String | (Persistence) Directory for storage state files |
| `resolution` | String | (VNC) Virtual display resolution (e.g., "1920x1080") |
| `auth` | Boolean | Whether to apply authentication to plugin routes |

Sources: [camofox.config.json:1-10](), [lib/plugins.js:86-93](), [plugins/persistence/index.js:37-41]()

## Lifecycle Hooks

The plugin context (`ctx`) provides an `events` bus with 29 hooks across 7 categories [lib/plugins.js:8-58]().

### Key Event Categories
*   **Browser Lifecycle**: `browser:launching` (allows mutating launch options), `browser:launched`, `browser:closed`.
*   **Session Lifecycle**: `session:creating` (mutate context options like `storageState`), `session:created`, `session:destroying`.
*   **Tab Lifecycle**: `tab:created`, `tab:navigated`, `tab:destroyed`.
*   **Content/Input**: `tab:snapshot`, `tab:click`, `tab:type`, `tab:evaluate`.

Sources: [lib/plugins.js:10-58]()

## Core Plugins

### VNC Plugin (`plugins/vnc`)
The VNC plugin enables visual interaction with the browser for manual tasks like solving CAPTCHAs or performing OAuth logins.

*   **Mechanism**: Overrides `ctx.createVirtualDisplay` to replace the default 1x1 headless Xvfb with a high-resolution display [plugins/vnc/index.js:63-77]().
*   **Subprocesses**: Spawns `vnc-watcher.sh` which manages `x11vnc` (attaching to the dynamically assigned Xvfb display) and `noVNC` (websockify) for web-based access [plugins/vnc/vnc-watcher.sh:42-43](), [plugins/vnc/vnc-launcher.js:36-49]().
*   **Endpoint**: Registers `GET /sessions/:userId/storage_state` to export the current session's cookies and localStorage [plugins/vnc/index.js:109-139]().

### Persistence Plugin (`plugins/persistence`)
This plugin ensures that user sessions (cookies, localStorage) survive server restarts or session timeouts.

*   **Logic**: 
    1.  On `session:creating`, it checks for a saved `storageState` on disk and injects it into Playwright's `contextOptions` [plugins/persistence/index.js:67-73]().
    2.  It checkpoints the state on `session:cookies:import`, `session:destroying`, and `server:shutdown` [plugins/persistence/index.js:96-121]().
*   **Storage**: States are saved in deterministic SHA256-hashed subdirectories under the configured `profileDir` [plugins/persistence/index.js:20-24]().

### YouTube Plugin (`plugins/youtube`)
Provides specialized extraction of video transcripts.

*   **Logic**: Attempts extraction using `yt-dlp` for efficiency [plugins/youtube/index.js:51-53](). If `yt-dlp` is unavailable or fails, it falls back to a browser-based interceptor that navigates to the video and captures `/api/timedtext` network responses [plugins/youtube/index.js:77-100]().
*   **Endpoint**: `POST /youtube/transcript` [plugins/youtube/index.js:26]().

## System Integration Diagram

The following diagram maps the relationship between the Plugin System's code entities and the external processes they manage.

**Entity Relationship & Process Mapping**
```mermaid
graph TD
    subgraph "lib/plugins.js"
        Events["createPluginEvents()"]
        Loader["loadPlugins()"]
    end

    subgraph "plugins/vnc/"
        VNCIdx["index.js (register)"]
        Launcher["vnc-launcher.js (startWatcher)"]
        Watcher["vnc-watcher.sh"]
    end

    subgraph "External Processes"
        Xvfb["Xvfb Display"]
        X11VNC["x11vnc"]
        NoVNC["websockify (noVNC)"]
    end

    Loader --> VNCIdx
    VNCIdx -- "overrides" --> VirtualDisplay["ctx.createVirtualDisplay"]
    VNCIdx --> Launcher
    Launcher --> Watcher
    Watcher -- "detects" --> Xvfb
    Watcher -- "spawns" --> X11VNC
    Watcher -- "spawns" --> NoVNC
    X11VNC -- "attaches to" --> Xvfb
```
Sources: [lib/plugins.js:102-127](), [plugins/vnc/index.js:49-96](), [plugins/vnc/vnc-launcher.js:36-49](), [plugins/vnc/vnc-watcher.sh:47-78]()

---

# Page: Telemetry & Crash Reporting

# Telemetry & Crash Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-close-old-reports.yml](.github/workflows/auto-close-old-reports.yml)
- [.github/workflows/telemetry-deploy.yml](.github/workflows/telemetry-deploy.yml)
- [lib/reporter.js](lib/reporter.js)
- [tests/unit/crashRelay.test.js](tests/unit/crashRelay.test.js)
- [tests/unit/crashRelayWorker.test.js](tests/unit/crashRelayWorker.test.js)
- [tests/unit/noSecrets.test.js](tests/unit/noSecrets.test.js)
- [tests/unit/reporter.test.js](tests/unit/reporter.test.js)
- [workers/crash-reporter/index.ts](workers/crash-reporter/index.ts)
- [workers/crash-reporter/wrangler.toml](workers/crash-reporter/wrangler.toml)

</details>



Camoufox-browser includes a robust, privacy-first telemetry and crash reporting system designed to identify stability issues in the wild without compromising user privacy. The system monitors for process crashes, event loop stalls (hangs), and memory leaks, routing anonymized reports through a Cloudflare Worker relay to GitHub Issues.

## Architecture Overview

The telemetry pipeline is split into three distinct layers to ensure that sensitive information (like API keys or private URLs) never leaves the user's infrastructure in a reversible format.

### Data Flow Diagram

The following diagram illustrates the flow of a crash report from the local instance to the GitHub repository.

"Telemetry Data Flow"
```mermaid
graph TD
    subgraph "Local Environment (User Node)"
        A["lib/reporter.js"] -- "Monitors" --> B["Event Loop / Process"]
        B -- "Crash/Hang" --> A
        A -- "1. Anonymize" --> C["Paranoid Pipeline"]
        C -- "2. Signature" --> D["stackSignature()"]
        D -- "3. HTTPS POST" --> E["Cloudflare Worker Relay"]
    end

    subgraph "Cloud Infrastructure (Relay)"
        E -- "4. Validate" --> F["workers/crash-reporter"]
        F -- "5. Deduplicate" --> G["In-Memory Cache"]
        G -- "6. Authenticate" --> H["GitHub App (JWT)"]
    end

    subgraph "GitHub (Public)"
        H -- "7. File Issue" --> I["GitHub Issues"]
        I -- "8. Triage" --> J["Auto-close Workflow"]
    end
```
Sources: [lib/reporter.js:1-104](), [workers/crash-reporter/index.ts:1-17](), [.github/workflows/auto-close-old-reports.yml:1-15]()

---

## Paranoid Anonymization Pipeline

The `anonymize` function in `lib/reporter.js` is the core of the privacy engine. It uses a multi-stage regex pipeline to strip PII (Personally Identifiable Information) before any data is sent to the relay.

### Key Anonymization Rules

| Category | Implementation | Result Example |
| :--- | :--- | :--- |
| **Secrets** | Matches prefixes like `ghp_`, `sk-`, `AKIA`, `Bearer` | `<token>` |
| **Auth Headers** | Matches Bearer/Basic patterns | `<token>` |
| **Proxy Credentials** | Matches `user:pass@host` in URLs | `<proxy-url>` |
| **URLs** | Strips all URLs except `SAFE_HOSTS` (GitHub, npm, etc.) | `<https-url>` |
| **File Paths** | Strips home/root dirs, preserves only filename | `<path>/server.js` |
| **Networking** | Strips IPv4, IPv6, and non-safe hostnames | `<ip>`, `<host>` |
| **App IDs** | Strips Fly.io machine IDs and Docker container IDs | `<id>` |

### URL Salted Hashing
For private domains not in the `PUBLIC_DOMAINS` list [lib/reporter.js:153-200](), the reporter uses `createUrlAnonymizer`. This creates a per-report HMAC of the domain using a random salt, allowing developers to see if multiple crashes happen on the *same* private site without knowing what that site is.

Sources: [lib/reporter.js:30-104](), [lib/reporter.js:153-200](), [tests/unit/reporter.test.js:11-106]()

---

## Watchdog & Stall Detection

The reporter doesn't just wait for the process to die; it actively monitors health via the `TabHealthTracker` and event loop monitoring.

### Crash & Hang Types

| Type | Detection Mechanism | Code Entity |
| :--- | :--- | :--- |
| `crash` | `process.on('uncaughtException')` | `reportCrash()` |
| `hang` | Operation timeout (e.g., navigation > 30s) | `reportHang()` |
| `stuck` | Event loop delay monitoring via `perf_hooks` | `reportStuckLoop()` |
| `leak` | Resident Set Size (RSS) growth vs Tab count | `reportLeak()` |

### Implementation Details
The `stackSignature` function [lib/reporter.js:110-134]() generates a stable 8-character hex hash based on the error name and the first meaningful stack frame (ignoring `node_modules`). This ensures that 1,000 instances hitting the same bug result in one GitHub issue with 999 comments, rather than 1,000 separate issues.

Sources: [lib/reporter.js:110-144](), [tests/unit/crashRelay.test.js:160-178]()

---

## Cloudflare Worker Relay

The relay (`workers/crash-reporter/index.ts`) acts as a secure bridge. It holds the GitHub App private key, which is never shipped in the npm package [tests/unit/noSecrets.test.js:17-28]().

### Relay Responsibilities
1.  **Rate Limiting**: Limits reports to 30 per IP per hour [workers/crash-reporter/index.ts:27-38]().
2.  **Deduplication**: Uses an in-memory 1-hour window to prevent spamming the GitHub API for the same signature [workers/crash-reporter/index.ts:41-52]().
3.  **Payload Validation**: Strictly enforces the `CrashReport` interface, rejecting malformed data or versions older than the supported minimum [workers/crash-reporter/index.ts:129-147]().
4.  **GitHub Integration**: Searches for existing open issues with the same signature. If found, it adds a comment; otherwise, it creates a new issue [workers/crash-reporter/index.ts:150-194]().

"Relay Logic Space"
```mermaid
classDiagram
    class CrashRelay {
        +rateLimit(ip)
        +isDuplicate(signature)
        +validatePayload(data)
        +getInstallationToken(env)
    }
    class GitHubAPI {
        +findExistingIssue(token, repo, signature)
        +commentOnIssue(token, repo, issueNumber, body)
        +createIssue(token, repo, title, body, labels)
    }
    CrashRelay --> GitHubAPI : "Uses"
```
Sources: [workers/crash-reporter/index.ts:19-194]()

---

## Automated GitHub Triage

Once a report reaches GitHub, a workflow (`.github/workflows/auto-close-old-reports.yml`) performs automated triage to reduce maintainer fatigue.

### Auto-Closing Logic
-   **Old Versions**: Issues from versions below `MIN_VERSION` (e.g., 1.7.4) are automatically closed with an upgrade request [.github/workflows/auto-close-old-reports.yml:18-31]().
-   **OS Sleep**: Stalls detected where the CPU-to-Wall-Clock ratio is near zero are labeled `likely-sleep` and closed, as these are usually caused by laptop lids closing rather than code bugs [.github/workflows/auto-close-old-reports.yml:38-54]().
-   **Idle Stalls**: Event loop stalls that occur when 0 tabs are active are closed, as they do not impact user work [.github/workflows/auto-close-old-reports.yml:57-76]().
-   **Self-Healing Leaks**: Memory leak reports with 0 active sessions are closed, as Camoufox's internal "Tab Reaper" and memory-pressure restarts handle these automatically [.github/workflows/auto-close-old-reports.yml:79-100]().

Sources: [.github/workflows/auto-close-old-reports.yml:1-122]()

---

# Page: Troubleshooting & FAQ

# Troubleshooting & FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-close-old-reports.yml](.github/workflows/auto-close-old-reports.yml)
- [README.md](README.md)
- [lib/reporter.js](lib/reporter.js)
- [tests/unit/reporter.test.js](tests/unit/reporter.test.js)

</details>



This page provides solutions to common issues encountered when running `camofox-browser`, whether as a standalone server or as an OpenClaw plugin. It covers server startup problems, browser automation failures, deployment issues, and frequently asked questions.

---

## Common Issues

### Server Won't Start

**Symptom:** Running `npm start` or `node server.js` fails with errors.

**Common Causes:**

| Error Message | Cause | Solution |
|--------------|-------|----------|
| `EADDRINUSE: address already in use` | Port 9377 already occupied | Change port: `CAMOFOX_PORT=9378 npm start` |
| `Cannot find module 'camoufox'` | Dependencies not installed | Run `npm install` |
| `Browser executable not found` | Camoufox binary not downloaded | Run `npx camoufox-js fetch` manually |
| `Error: spawn EACCES` | Binary lacks execute permission | `chmod +x ~/.cache/camoufox/*/firefox` |

**Verification Steps:**

```bash
# 1. Check if port is available
lsof -i :9377

# 2. Verify dependencies installed
npm list camoufox-js playwright-extra

# 3. Check binary exists
ls -lh ~/.cache/camoufox/
```

**Server Startup Flow Diagram:**

```mermaid
graph TB
    Start["npm start<br/>or node server.js"]
    CheckPort["Check CAMOFOX_PORT<br/>(default 9377)"]
    InitBrowser["Initialize Camoufox<br/>via playwright-extra"]
    FetchBinary["camoufox-js fetch<br/>Download ~300MB binary"]
    BinaryExists{"Binary<br/>cached?"}
    LaunchBrowser["Launch Camoufox process<br/>with stealth plugin"]
    StartExpress["Start Express server<br/>app.listen(port)"]
    HealthEndpoint["Register /health endpoint<br/>Returns browser status"]
    Ready["Server ready<br/>on port 9377"]
    
    PortConflict["Error: EADDRINUSE"]
    BinaryError["Error: Browser not found"]
    PermError["Error: spawn EACCES"]
    
    Start --> CheckPort
    CheckPort -->|Port available| InitBrowser
    CheckPort -->|Port occupied| PortConflict
    
    InitBrowser --> BinaryExists
    BinaryExists -->|Yes| LaunchBrowser
    BinaryExists -->|No| FetchBinary
    FetchBinary -->|Success| LaunchBrowser
    FetchBinary -->|Fail| BinaryError
    
    LaunchBrowser -->|Success| StartExpress
    LaunchBrowser -->|Permission denied| PermError
    
    StartExpress --> HealthEndpoint
    HealthEndpoint --> Ready
```

Sources: [README.md:87-94](), [package.json:1-50]()

---

### Camoufox Binary Download Failures

**Symptom:** `postinstall` hook fails or binary download times out.

**Root Cause:** The `camoufox-js` package downloads a ~300MB Firefox fork during `npm install` via the postinstall hook. The project unsets `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD` during this process to ensure the binary is fetched even if the environment normally skips it.

**Solutions:**

```bash
# 1. Manual fetch with retry
npx camoufox-js fetch

# 2. Pre-fetch in Docker (production deployments)
# Use the provided Makefile which handles binary fetching before building
make fetch
make up

# 3. Skip postinstall during development (not recommended)
npm install --ignore-scripts
# Then manually: npx camoufox-js fetch
```

**Binary Cache Location:**

| Platform | Cache Path |
|----------|------------|
| Linux/macOS | `~/.cache/camoufox/v135.0.1-beta.24/` |
| Windows | `%LOCALAPPDATA%\camoufox\v135.0.1-beta.24\` |
| Docker | Pre-downloaded into `dist/` then mounted or copied |

Sources: [README.md:92-95](), [README.md:98-118]()

---

### Automated Crash & Hang Telemetry

**Symptom:** The server periodically files GitHub issues automatically or restarts.

**Mechanism:** `camofox-browser` includes a `lib/reporter.js` module that monitors the event loop and catches unhandled exceptions. It performs "paranoid anonymization" before sending reports to a relay.

**Telemetry Data Flow:**

```mermaid
graph TD
    Monitor["monitorEventLoopDelay()<br/>lib/reporter.js"]
    Exception["Unhandled Exception<br/>process.on('uncaughtException')"]
    Anonymize["anonymize(text)<br/>Strip IPs, Tokens, Paths"]
    HMAC["createUrlAnonymizer()<br/>Salted HMAC for private domains"]
    Signature["stackSignature(type, error)<br/>FNV-1a hash of stack"]
    Relay["sendToRelay(report)<br/>Cloudflare Worker"]
    GitHub["GitHub Issue<br/>Label: auto-report"]

    Monitor -->|Stall detected| Anonymize
    Exception --> Anonymize
    Anonymize --> HMAC
    HMAC --> Signature
    Signature --> Relay
    Relay --> GitHub
```

**Common "Auto-Closed" Reports:**
The repository uses a GitHub Action `auto-close-old-reports.yml` to triage issues:
- **likely-sleep**: Closed if the CPU/wall ratio is near zero (OS suspend).
- **stuck (0 tabs)**: Closed if a stall occurs but no tabs are active.
- **memory-leak (0 sessions)**: Closed if native memory grows but no sessions exist (handled by self-healing restart).

Sources: [lib/reporter.js:30-104](), [lib/reporter.js:137-144](), [.github/workflows/auto-close-old-reports.yml:38-100]()

---

### Navigation Timeouts and Page Load Failures

**Symptom:** Navigation requests timeout or fail with "Page did not load".

**Page Ready Detection Flow:**

```mermaid
graph TB
    Navigate["POST /tabs/:id/navigate<br/>page.goto(url)"]
    PlaywrightLoad["Playwright navigation<br/>waitUntil: 'domcontentloaded'"]
    WaitPageReady["waitForPageReady()<br/>lib/browser.js"]
    
    CheckFrameworks["Check for frameworks<br/>React, Vue, etc."]
    NetworkIdle["Wait network idle<br/>2 concurrent connections"]
    DoubleRAF["Double requestAnimationFrame<br/>Ensure render complete"]
    
    DismissConsent["dismissConsentDialogs()<br/>20+ selector patterns"]
    
    Ready["Page ready<br/>Return snapshot"]
    
    Navigate --> PlaywrightLoad
    PlaywrightLoad -->|Success| WaitPageReady
    WaitPageReady --> CheckFrameworks
    CheckFrameworks --> NetworkIdle
    NetworkIdle --> DoubleRAF
    DoubleRAF --> DismissConsent
    DismissConsent --> Ready
```

Sources: [lib/reporter.js:7-8](), [README.md:42-51]()

---

### Performance and Resource Issues

**Symptom:** High memory usage or "Native memory growth" reports.

**Resource Management:**
- **Tab Reaper**: Periodically closes idle tabs.
- **Self-Healing Restart**: The server monitors its own memory usage. If memory pressure is detected with 0 active sessions, it can trigger a clean restart to reclaim memory from `jemalloc` fragmentation or CDP buffers.

**Resource Monitoring to Code Mapping:**

```mermaid
graph LR
    Tracker["createTabHealthTracker()<br/>lib/reporter.js"]
    ResourceSnap["collectResourceSnapshot()<br/>lib/resources.js"]
    Metrics["GET /metrics<br/>Express Route"]
    ProcessInfo["process.memoryUsage()<br/>process.cpuUsage()"]

    Tracker --> ResourceSnap
    ResourceSnap --> ProcessInfo
    Metrics --> ResourceSnap
```

Sources: [lib/reporter.js:6-7](), [lib/reporter.js:295-310](), [.github/workflows/auto-close-old-reports.yml:79-100]()

---

## Frequently Asked Questions

### Anti-Detection

**Q: Does Camoufox really bypass Google/Cloudflare bot detection?**

A: Yes, in most cases. Camoufox patches Firefox at the C++ level to spoof `navigator.hardwareConcurrency`, WebGL, AudioContext, and screen geometry. Because these are patched in the engine, they are consistent across all JS APIs and do not leave the "tells" that JS-based stealth plugins do.

Sources: [README.md:32-38]()

**Q: How does the anonymization work in crash reports?**

A: The `anonymize` function in `lib/reporter.js` uses regex patterns to strip:
1. Known secret prefixes (e.g., `ghp_`, `sk-`, `AKIA`).
2. Auth headers (Bearer/Basic).
3. Proxy URLs with credentials.
4. Email addresses and IP addresses.
5. Absolute file paths (preserving only the filename).
6. Private domains (which are HMAC-hashed using a per-report salt).

Sources: [lib/reporter.js:30-104](), [lib/reporter.js:147-210]()

---

### Deployment

**Q: Can I run this on Fly.io or Railway?**

A: Yes. `railway.toml` and `Dockerfile.ci` are included. Note that for cloud deployments, you must use a Dockerfile that downloads binaries at build time (like `Dockerfile.ci`) rather than using the `Makefile` bind-mount strategy used for local development.

Sources: [README.md:120-132]()

**Q: Why does the Docker build require a Makefile?**

A: The local `Dockerfile` uses bind mounts to pull pre-downloaded binaries from `dist/`. This makes local rebuilds extremely fast (~30s). Always use `make up` or `make fetch` before building locally.

Sources: [README.md:98-118]()

---

### Development

**Q: How do I verify the anonymization logic?**

A: You can run the unit tests specifically for the reporter:
`npm test tests/unit/reporter.test.js`

This suite covers stripping of Unix/Windows paths, URLs, IPs, and various API tokens.

Sources: [tests/unit/reporter.test.js:1-185]()

**Q: What is the minimum version supported for crash reporting?**

A: The current infrastructure (via `auto-close-old-reports.yml`) requires a minimum version of `v1.7.4`. Reports from older versions are automatically closed to encourage upgrading to better diagnostics.

Sources: [.github/workflows/auto-close-old-reports.yml:18-22]()

---

# Page: API Reference (Quick Reference)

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

# Page: Glossary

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