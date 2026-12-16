<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright · page 3 Core API · fetched 2026-11-19 -->

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/api/class-browsercontext.md](docs/src/api/class-browsercontext.md)
- [docs/src/api/class-elementhandle.md](docs/src/api/class-elementhandle.md)
- [docs/src/api/class-frame.md](docs/src/api/class-frame.md)
- [docs/src/api/class-framelocator.md](docs/src/api/class-framelocator.md)
- [docs/src/api/class-locator.md](docs/src/api/class-locator.md)
- [docs/src/api/class-page.md](docs/src/api/class-page.md)
- [docs/src/api/class-playwright.md](docs/src/api/class-playwright.md)
- [docs/src/api/class-selectors.md](docs/src/api/class-selectors.md)
- [docs/src/api/class-websocketroute.md](docs/src/api/class-websocketroute.md)
- [docs/src/api/params.md](docs/src/api/params.md)
- [docs/src/emulation.md](docs/src/emulation.md)
- [docs/src/extensibility.md](docs/src/extensibility.md)
- [docs/src/mock.md](docs/src/mock.md)
- [docs/src/navigations.md](docs/src/navigations.md)
- [docs/src/network.md](docs/src/network.md)
- [packages/playwright-client/types/types.d.ts](packages/playwright-client/types/types.d.ts)
- [packages/playwright-core/types/types.d.ts](packages/playwright-core/types/types.d.ts)
- [tests/page/locator-frame.spec.ts](tests/page/locator-frame.spec.ts)
- [tests/page/page-check.spec.ts](tests/page/page-check.spec.ts)
- [utils/doclint/cli.js](utils/doclint/cli.js)

</details>



This page introduces the public automation API surface of Playwright: the major objects users interact with to control browsers, create isolated contexts, navigate pages, access frames, work with locators and elements, intercept network traffic, and issue HTTP requests. It outlines how these objects relate and the client-server split that enables Playwright’s cross-platform communication with browsers.

For detailed technical descriptions and examples, see the child pages dedicated to each subsystem:  
- Browser lifecycle and contexts: [Browser and Context Management](#3.1)  
- Page and frame control: [Page and Frame Management](#3.2)  
- Element locating and interactions: [Locator and Element Interactions](#3.3)  
- Network interception: [Network Interception](#3.4)  
- HTTP request API context: [API Request Context](#3.5)  
- Internal protocol layer bridging client and server: [Protocol Communication Architecture](#8.2)  

---

## API Object Hierarchy

Playwright’s public API follows a strict ownership hierarchy reflecting browser automation’s containment model. Each object is created and scoped by its parent object, which governs its lifetime.

```mermaid
graph TD
  BT["BrowserType\n(chromium / firefox / webkit)"]
  B["Browser"]
  BC["BrowserContext"]
  P["Page"]
  F["Frame"]
  L["Locator"]
  EH["ElementHandle"]
  Req["Request"]
  Res["Response"]
  Route["Route"]
  ARC["APIRequestContext"]
  WS["WebSocket"]

  BT --> B
  B --> BC
  BC --> P
  BC --> ARC
  P --> F
  F --> L
  F --> EH
  P --> Req
  Req --> Res
  Req --> Route
  P --> WS
```

- `BrowserType` creates `Browser` instances.  
- `Browser` creates isolated `BrowserContext`s.  
- `BrowserContext` creates `Page`s (tabs).  
- Each `Page` contains a tree of `Frame`s.  
- `Frame`s create `Locator`s (robust selectors) and `ElementHandle`s (direct element references).  
- `Page`s track network `Request`, `Response`, and `Route` objects for interceptions.  
- `APIRequestContext` exists outside browser contexts as an HTTP client.  
- `WebSocket` objects represent browser-initiated WebSocket connections.

Sources: [packages/playwright-core/types/types.d.ts:41-83]()

---

## Client–Server Split

The Playwright API surface is split into client-side and server-side layers communicating over an internal protocol:

| API Object           | Client Class (User API Surface)             | Server Class (Execution & Browser Control)         |
|---------------------|---------------------------------------------|----------------------------------------------------|
| `BrowserType`       | `client/browserType.ts`                      | `server/browserType.ts`                             |
| `Browser`           | `client/browser.ts`                          | `server/browser.ts`                                 |
| `BrowserContext`    | `client/browserContext.ts`                   | `server/browserContext.ts`                          |
| `Page`              | `client/page.ts`                            | `server/page.ts`                                    |
| `Frame`             | `client/frame.ts`                           | `server/frames.ts`                                  |
| `Request` / `Response` / `Route` | `client/network.ts`                         | `server/network.ts`                                 |
| `Locator`           | `client/locator.ts`                          | — (implemented via browser-injected script)         |
| `ElementHandle`     | `client/elementHandle.ts`                    | `server/dom.ts`                                     |
| `APIRequestContext` | `client/fetch.ts`                           | `server/fetch.ts`                                   |

Users write code against client-side classes, which forward commands using `ChannelOwner` wrappers to server-side dispatchers managing browser interaction.

Sources:  
[packages/playwright-core/src/client/page.ts:90-130](),  
[packages/playwright-core/src/server/dispatchers/pageDispatcher.ts:1-20](),  
[packages/playwright-core/src/server/dispatchers/browserContextDispatcher.ts:1-20]()  

---

## Internal Protocol Bridge

All client objects extend `ChannelOwner`, which wraps communication channels to corresponding server-side dispatcher objects. Client API calls serialize arguments, send them over channels, and receive asynchronous responses.

This enables the Playwright API to support:

- Remote browsers across machines  
- Multiple language bindings via protocol translation layers  
- Parallel and out-of-process execution  

```mermaid
graph LR
  subgraph "Client Process (ChannelOwner classes)"
    PageClient["Page (client/page.ts)"]
    BCClient["BrowserContext (client/browserContext.ts)"]
    FrameClient["Frame (client/frame.ts)"]
  end

  subgraph "Server Process (Dispatcher classes)"
    PageDisp["PageDispatcher (server/dispatchers/pageDispatcher.ts)"]
    BCDisp["BrowserContextDispatcher (server/dispatchers/browserContextDispatcher.ts)"]
    PageServer["Page (server/page.ts)"]
    BCServer["BrowserContext (server/browserContext.ts)"]
  end
  
  PageClient -- "channel calls" --> PageDisp
  BCClient -- "channel calls" --> BCDisp
  PageDisp --> PageServer
  BCDisp --> BCServer
```

The message schema and validation are auto-generated from `protocol.yml`.

Sources:  
[packages/playwright-core/src/client/page.ts:90-90](),  
[packages/playwright-core/src/server/dispatchers/pageDispatcher.ts:1-20](),  
[packages/playwright-core/src/server/dispatchers/browserContextDispatcher.ts:1-20]()  

---

## Major API Objects Overview

### BrowserType

The `BrowserType` is the entry point for launching or connecting to browsers. Playwright exposes `chromium`, `firefox`, and `webkit` instances for their respective browser engines.

Key capabilities:  
- `launch` to start new browser process  
- `launchPersistentContext` to launch with persistent storage  
- `connect` for WebSocket connections to running browsers  
- `connectOverCDP` for Chromium-based browser connections via DevTools protocol

See [Browser and Context Management](#3.1) for details.

Sources:  
[packages/playwright-core/types/types.d.ts:42-45](),  
[packages/playwright-core/src/client/browserType.ts:1-50]()  

---

### Browser

A `Browser` instance represents a running browser process. It can manage multiple `BrowserContext`s which provide session isolation.

Important methods include:  
- `newContext(options)` to create a fresh context  
- `contexts()` to list active contexts  
- `close()` to shut down the browser  
- `version()` to get browser version string

See [Browser and Context Management](#3.1) for details.

Sources:  
[packages/playwright-core/types/types.d.ts:42-45]()  

---

### BrowserContext

`BrowserContext` models an isolated browser session with separate cookies, storage, and cache, enabling multiple parallel sessions within one browser.

Key features:  
- Isolated browsing environment for pages  
- Permissions management and geolocation emulation  
- WebAuthn credential management (`credentials` property)  
- Network interception with route handlers (`route`, `unroute`)  
- Cookie and storage state export/import  
- Clock mocking for time-sensitive tests (`clock` property)  
- Supports creating pages (`newPage()`) and enumerating pages

See [Browser and Context Management](#3.1) for details.

Sources:  
[packages/playwright-core/src/server/browserContext.ts:125-140](),  
[docs/src/api/class-browsercontext.md:1-20]()  

---

### Page

A `Page` corresponds to a single browser tab or view. Pages are owned by a `BrowserContext` and contain a single root `Frame`.

The `Page` class manages:  
- Input abstractions: keyboard, mouse, touchscreen  
- Navigation and lifecycle management  
- JavaScript evaluation and execution context injection  
- Frames access and management  
- Locator creation (`locator()`, `getByRole()`, etc.)  
- Network events (`request`, `response`) and interception  
- Clock control (`clock` property)  
- Media capture and screenshots  
- WebSocket communication

Example structure:

```mermaid
graph TD
  PageClient["Page (client/page.ts)"]
  Keyboard["Keyboard (client/input.ts)"]
  Mouse["Mouse (client/input.ts)"]
  Clock["Clock (client/clock.ts)"]
  WebStorage["WebStorage (client/webStorage.ts)"]

  PageClient --> Keyboard
  PageClient --> Mouse
  PageClient --> Clock
  PageClient --> WebStorage
```

See [Page and Frame Management](#3.2) for details.

Sources:  
[packages/playwright-core/src/client/page.ts:133-149](),  
[docs/src/api/class-page.md:1-20]()  

---

### Frame

`Frame` represents a `<frame>` or `<iframe>` inside a page. Pages maintain a tree of frames with one main frame.

Frames support:  
- Navigation and waiting for lifecycle events  
- JavaScript evaluation scoped to the frame  
- Creating locators scoped to elements within the frame  
- Access to child frames and frame hierarchy

Frames lifecycle events (attached, navigated, detached) are tracked by the server-side `FrameManager`.

See [Page and Frame Management](#3.2) for details.

Sources:  
[packages/playwright-core/src/client/page.ts:141-143](),  
[packages/playwright-core/src/client/frame.ts:38-38](),  
[docs/src/api/class-frame.md:1-208]()  

---

### Locator

Locators provide a resilient selector mechanism that allows auto-waiting, retrying, and built-in actionability checks for robust element interaction.

Key points:  
- Created from `Page` or `Frame` via selector methods (`locator`, `getByRole`, `getByText`, etc.)  
- Represent selector queries resolved at action time (lazy evaluation)  
- Enable retryable actions like `click()`, `fill()`, `hover()`  
- Powered by injected JavaScript execution in the browser context  
- Preferred over `ElementHandle` for interactability and stability

See [Locator and Element Interactions](#3.3) for details.

Sources:  
[docs/src/api/class-locator.md:4-8](),  
[packages/playwright-core/src/client/locator.ts:1-50]()  

---

### Network Primitives: Request, Response, Route

Playwright offers rich network APIs to monitor and modify HTTP traffic:

| API Object | Description                                   |
|------------|-----------------------------------------------|
| `Request`  | Immutable outgoing HTTP request snapshot      |
| `Response` | Received HTTP response with body access       |
| `Route`    | Allows interception: continue, fulfill, abort |

Network interception is available at the `Page` and `BrowserContext` levels with `route()` handlers.

Browser-specific implementations handle underlying protocol differences.

See [Network Interception](#3.4) for details.

Sources:  
[packages/playwright-core/src/client/page.ts:43-43](),  
[packages/playwright-core/src/client/network.ts:1-50](),  
[docs/src/network.md:1-249]()  

---

### APIRequestContext

`APIRequestContext` provides an independent HTTP request client usable outside the browser automation. It supports cookie management, client certificates, multipart form data uploads, and response parsing.

Offerings:  
- RESTful HTTP methods: `get()`, `post()`, `put()`, `delete()`, etc.  
- Can share state with browser contexts or operate standalone  
- Enables external API testing or setup/teardown scripts outside of page automation

See [API Request Context](#3.5) for details.

Sources:  
[packages/playwright-core/src/client/page.ts:101-101](),  
[packages/playwright-core/src/server/browserContext.ts:135-135]()  

---

## Navigation Lifecycle Events

Playwright monitors page navigation lifecycle with granular readiness states expressed as the `WaitUntilState` enum. These can be used to await specific milestones during navigation:

| State             | Description                                      |
|-------------------|------------------------------------------------|
| `commit`          | Network response received, document started loading |
| `domcontentloaded` | DOMContentLoaded event fired                    |
| `load` (default)  | Load event fired                                |
| `networkidle`     | **DISCOURAGED** No network connections for 500ms |

Navigation methods such as `page.goto()` accept this `waitUntil` option to allow precise control of navigation readiness.

Sources:  
[docs/src/api/params.md:1-9](),  
[packages/playwright-core/src/client/frame.ts:56-59]()  

---

# Summary

This page provided a high-level orientation of Playwright's core public automation API, highlighting the main objects: `BrowserType`, `Browser`, `BrowserContext`, `Page`, `Frame`, `Locator`, network primitives, and `APIRequestContext`. It outlined their relationships, client-server architecture, and linked to more detailed subsystem pages.

For comprehensive understanding and code-level details, consult the following pages:  
- [Browser and Context Management](#3.1)  
- [Page and Frame Management](#3.2)  
- [Locator and Element Interactions](#3.3)  
- [Network Interception](#3.4)  
- [API Request Context](#3.5)  
- [Protocol Communication Architecture](#8.2)  

---

### Sources

- [packages/playwright-core/types/types.d.ts:41-84]()  
- [packages/playwright-core/src/client/page.ts:90-157]()  
- [packages/playwright-core/src/client/browserType.ts:1-50]()  
- [packages/playwright-core/src/server/browserContext.ts:125-140]()  
- [docs/src/api/class-browsercontext.md:1-50]()  
- [docs/src/api/class-page.md:1-246]()  
- [docs/src/api/class-frame.md:1-208]()  
- [docs/src/api/class-locator.md:1-238]()  
- [packages/playwright-core/src/client/locator.ts:1-50]()  
- [packages/playwright-core/src/client/network.ts:1-50]()  
- [docs/src/api/params.md:1-47]()  
- [packages/playwright-core/src/server/dispatchers/pageDispatcher.ts:1-20]()  
- [packages/playwright-core/src/server/dispatchers/browserContextDispatcher.ts:1-20]()

---

