<!-- source: DeepWiki mcp.deepwiki.com · repo jo-inc/camofox-browser · page 3 Core Concepts · fetched 2026-11-19 -->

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

