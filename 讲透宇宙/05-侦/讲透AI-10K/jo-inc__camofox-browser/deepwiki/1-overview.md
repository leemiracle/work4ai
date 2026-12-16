<!-- source: DeepWiki mcp.deepwiki.com · repo jo-inc/camofox-browser · page 1 Overview · fetched 2026-11-19 -->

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

