<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · page 2 Core Browser Architecture · fetched 2026-11-19 -->

# Core Browser Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/browser/Browser.zig](src/browser/Browser.zig)
- [src/browser/Frame.zig](src/browser/Frame.zig)
- [src/browser/Page.zig](src/browser/Page.zig)
- [src/browser/Runner.zig](src/browser/Runner.zig)
- [src/browser/Session.zig](src/browser/Session.zig)
- [src/browser/js/bridge.zig](src/browser/js/bridge.zig)
- [src/browser/webapi/CData.zig](src/browser/webapi/CData.zig)
- [src/browser/webapi/Document.zig](src/browser/webapi/Document.zig)
- [src/browser/webapi/DocumentFragment.zig](src/browser/webapi/DocumentFragment.zig)
- [src/browser/webapi/Element.zig](src/browser/webapi/Element.zig)
- [src/browser/webapi/Node.zig](src/browser/webapi/Node.zig)
- [src/browser/webapi/ShadowRoot.zig](src/browser/webapi/ShadowRoot.zig)
- [src/browser/webapi/Window.zig](src/browser/webapi/Window.zig)
- [src/browser/webapi/cdata/Text.zig](src/browser/webapi/cdata/Text.zig)
- [src/browser/webapi/element/Html.zig](src/browser/webapi/element/Html.zig)

</details>





This document provides an overview of the main architectural components of the Lightpanda browser and how they interact with each other. For detailed information about specific components, refer to their respective child sections.

## Core Components Overview

Lightpanda's architecture follows a hierarchical design with distinct responsibilities at each level. The core runtime consists of three principal layers: the `Browser`, the `Session`, and the `Page`. This layered model supports a clean separation of concerns, efficient resource management, and accurate lifecycle control.

### Component Hierarchy and Relationships

The `Browser` is the top-level container managing the JavaScript environment (V8 Isolate) and a single `Session` representing a browsing context group. The `Session` maintains state like cookies, storage, and page navigation history, while managing multiple `Page` instances. Each `Page` owns the DOM tree, scripts, styles, and event handling for a particular loaded document and its frames.

```mermaid
flowchart TD
    App["App
    - Global configuration
    - HTTP client
    - Platform integration"]

    Browser["Browser
    - js.Env (V8 isolate)
    - Single Session
    - ArenaPool access"]

    Session["Session
    - Browsing Context Group
    - CookieJar & Storage
    - Navigation & History"]

    Page["Page
    - Root Frame + Child Frames
    - DOM (Window, Document, Nodes)
    - ScriptManager
    - EventManager
    - StyleManager"]

    App -->|"creates"| Browser
    Browser -->|"has 0..1"| Session
    Session -->|"has 0..*"| Page
    Page -->|owns| Frame["Frame (root & iframes)"]

    subgraph SharedResources["Shared Resources"]
        HTTP["HttpClient (libcurl)"]
        V8["V8 JS Engine"]
        ArenaPool["ArenaPool"]
    end

    Browser -.->|"owns"| HTTP
    Browser -.->|"owns"| V8
    Session -.->|"uses"| ArenaPool
    Page -.->|"allocates from"| ArenaPool
```

This architecture supports future extensions such as multiple sessions per browser or multiple pages per session.

Sources: [src/browser/Browser.zig:32-43](), [src/browser/Session.zig:51-111](), [src/browser/Page.zig:79-173]()


## Browser Component

The `Browser` is the main instance encapsulating the environment and state for a set of browsing contexts. It owns a single V8 `js.Env` isolate, the HTTP client for network operations, and manages resource pools like the arena allocator. The `Browser` maintains an active `Session` which groups one or more pages with shared storage, cookies, and navigation state.

### Browser Key Attributes and Methods

```mermaid
classDiagram
    class Browser {
        +env: js.Env
        +app: *App
        +session: ?Session
        +allocator: Allocator
        +arena_pool: *ArenaPool
        +http_client: HttpClient
        +permissions: std.StringHashMapUnmanaged(PermissionState)
        +frame_id_gen: u32
        +init(app: *App, opts: InitOpts) !void
        +deinit() void
        +nextFrameId() u32
        +runMacrotasks() void
        +runMicrotasks() void
    }
```

Some important responsibilities and fields:

- `env` manages the JavaScript isolate and runtime environment [Browser.zig:46-47]().
- `session` holds the current browsing context group, managing pages [Browser.zig:48]().
- `http_client` is a shared HTTP client based on libcurl for all network fetches [Browser.zig:51]().
- The `frame_id_gen` guarantees unique frame IDs across the Browser lifecycle [Browser.zig:99-122]().
- The `permissions` map holds granted permissions across navigations [Browser.zig:63-68]().

The Browser also hooks into Watchdog for health checking and manages memory pressure notifications to V8.

For full details on JavaScript integration including V8 Isolate management, see [JavaScript Runtime Integration](#2.2).

Sources: [src/browser/Browser.zig:30-153]()


## Session Component

A `Session` represents a browsing context group containing one or more pages with shared storage, cookies, IndexedDB, CacheStorage, and navigation history. The Session manages lifecycle and state persistence across page navigations.

### Session Responsibilities

- Manage multiple live `Page` instances that correspond to navigable documents [Session.zig:74-75]().
- Maintain cookie jars and storage sheds used by pages [Session.zig:58-60]().
- Manage IndexedDB and CacheStorage engine instances per origin [Session.zig:59-60]().
- Handle navigation queues and page replacements to avoid re-entrancy issues when navigating during script execution [Session.zig:96-103]().
- Provide cancellation support enabling interruption of long-running operations [Session.zig:146-154]().

### Session Data Structure (simplified)

```mermaid
classDiagram
    class Session {
        +browser: *Browser
        +arena: *lp.Arena
        +pages: std.ArrayList(*Page)
        +cookie_jar: storage.Cookie.Jar
        +idb: IdbManager
        +cache_store: CacheStore
        +load_resources: Config.LoadResources
        +download_behavior: enum
        +cancel_hook: ?CancelHook
        +init(browser: *Browser, notification: *Notification) !void
        +isCancelled() bool
        +createPage() *Page
        +closePage(page: *Page) void
    }
```

The Session also manages workers like `SharedWorkerGlobalScope` and `ServiceWorkerGlobalScope` scoped to origins within the session.

For lifecycle and page/frame/runner management in detail, see [Browser, Session, and Page](#2.1).

Sources: [src/browser/Session.zig:45-155]()


## Page Component

A `Page` represents a fully loaded web document with a root `Frame` and its descendant `Frame`s (iframes). It contains the DOM tree (`Document`, `Node`, `Element`), JavaScript execution context, event handling, and style management for the page.

### Page Core Attributes

- Holds a pointer back to its owning `Session` [Page.zig:59]().
- Maintains a `dom_version` counter to invalidate cached state and a `style_version` for style computations [Page.zig:61-76]().
- Owns a DOM `Factory` responsible for creating nodes and elements within the page [Page.zig:90-92]().
- Has internal hash maps for attribute nodes, style caches, class lists etc., optimized for minimal per-node memory overhead [Page.zig:98-140]().
- Contains `EventManager`, `ScriptManager`, and `StyleManager` instances to coordinate event dispatch, script evaluation, and CSS style application [Page.zig:147-149]().

### Page Structure Overview

```mermaid
classDiagram
    class Page {
        +session: *Session
        +dom_version: usize
        +style_version: usize
        +factory: Factory
        +_event_manager: EventManager
        +_script_manager: ScriptManager
        +_style_manager: StyleManager
        +attribute_lookup: HashMap
        +element_styles: HashMap
        +element_class_lists: HashMap
        +init(session: *Session)
        +deinit(navigation: bool)
    }
```

The `Page` manages a memory arena for its lifetime to allocate DOM and script-related objects efficiently, resetting on navigations. It also tracks JavaScript errors, manages event queues, and stores style and computed style caches.

For detailed lifecycle, frame management, and navigation queues, see [Browser, Session, and Page](#2.1).

Sources: [src/browser/Page.zig:50-141]()


## Frames and DOM Nodes

While a `Page` is the high-level document container, each document is represented internally by one or more `Frame` objects—one root frame and zero or more subframes (iframes).

- `Frame` encapsulates the browsing context of each frame, managing its own document, resource load state, event manager, script manager, and style manager [Frame.zig:90-166]().
- Frames have unique IDs (`_frame_id`) generated by the Browser and are associated with a single `Page` [Frame.zig:92-111]().
- DOM Nodes are created via the `Factory` instance owned by the `Page` and have distinct subtypes (`Element`, `Document`, `Text`, etc.) [Node.zig:43-160]().
- Elements have specific HTML or SVG subtypes with specialized behavior [Element.zig:50-185]().
- The DOM hierarchy supports event dispatch, mutation observers, style invalidation, and contextual insertion [Node.zig, Element.zig].

For comprehensive details on frame navigation, DOM structure, and Event system, see [Browser, Session, and Page](#2.1), [Event System](#2.3).

Sources: [src/browser/Frame.zig:90-166](), [src/browser/webapi/Node.zig:43-160](), [src/browser/webapi/Element.zig:52-185]()


## JavaScript Runtime Integration

Lightpanda integrates the V8 JavaScript engine via the `js.Env` abstraction owned by the `Browser`. This layer manages execution contexts, isolates, and heap lifetimes.

- The `js.Env` instance is initialized per `Browser` with bindings to browser APIs.
- JavaScript values and objects are marshalled between Zig and JS using bridges and caller abstractions [js/bridge.zig]().
- Script execution is orchestrated by the `ScriptManager` owned by the `Page`.
- Promises, snapshots, scheduler integration, and inspector hooks are tied into this runtime environment.

For full details, see [JavaScript Runtime Integration](#2.2).

Sources: [src/browser/js/bridge.zig:1-148](), [src/browser/Browser.zig:46-60]() 


## Network Stack and HTTP Client

All network requests in Lightpanda flow through a centralized `HttpClient`, wrapping `libcurl`. This handles the HTTP request lifecycle, caching, request gating (e.g., CORS, robots.txt), and resource fetching.

- The `HttpClient` is owned by the `Browser` and shared by all `Session`s and `Page`s.
- Supports connection pooling, request pipelining, and transport protocols including WebSockets.
- Works closely with the ScriptManager for script, stylesheet, and subresource loading.

For detailed architecture, see [HTTP Client and Network Stack](#2.4).

Sources: [src/browser/Browser.zig:51](), [src/browser/HttpClient.zig]()


## Summary Diagram Bridging Components to Code Entities

```mermaid
flowchart TD
    Browser["Browser (Browser.zig)"]
    Session["Session (Session.zig)"]
    Page["Page (Page.zig)"]
    Frame["Frame (Frame.zig)"]
    Node["Node (webapi/Node.zig)"]
    Element["Element (webapi/Element.zig)"]
    JSEnv["js.Env (Browser.zig, js/js.zig)"]
    HttpClient["HttpClient (Browser.zig, network/HttpClient.zig)"]
    ScriptManager["ScriptManager (Page.zig, ScriptManager.zig)"]
    StyleManager["StyleManager (Page.zig, StyleManager.zig)"]
    EventManager["EventManager (Page.zig, EventManager.zig)"]

    Browser -->|owns| JSEnv
    Browser -->|owns| HttpClient
    Browser -->|has| Session
    Session -->|manages| Page
    Page -->|owns| Frame
    Frame -->|owns DOM nodes| Node
    Node -->|specialized by| Element
    Page -->|contains| ScriptManager
    Page -->|contains| StyleManager
    Page -->|contains| EventManager
```

This diagram shows primary code files containing core browser components and their relationships.

Sources: [src/browser/Browser.zig](), [src/browser/Session.zig](), [src/browser/Page.zig](), [src/browser/Frame.zig](), [src/browser/webapi/Node.zig](), [src/browser/webapi/Element.zig](), [src/browser/js/bridge.zig](), [src/browser/network/HttpClient.zig]()


---

For each core subsystem introduced above, detailed child pages exist covering full implementation, data structures, and workflows:

- [Browser, Session, and Page](#2.1) — Lifecycle and navigation management across these components
- [JavaScript Runtime Integration](#2.2) — V8 environment, context handling, and JS-Zig bridging
- [Event System](#2.3) — DOM event dispatching, typed event classes, capture/bubble phases
- [HTTP Client and Network Stack](#2.4) — Networking pipeline, caching, gating and transports
- [Script Management and Module Loading](#2.5) — Script loading order, async/defer modules, ES module caching
- [URL System](#2.6) — URL parsing, resolution, encoding and public suffix handling
- [HTML and CSS Parsing](#2.7) — Integration of html5ever parser, DOMParser, CSS tokenizer/parser
- [Workers and Concurrency](#2.8) — Worker scopes, scheduling, timers, web locks


This structure allows both high-level understanding and deep dives into each subsystem as needed.

Sources: Combined from all cited files above.

---

