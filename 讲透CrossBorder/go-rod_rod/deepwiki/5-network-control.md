<!-- source: DeepWiki mcp.deepwiki.com · repo go-rod/rod · page 5 Network Control · fetched 2026-11-17 -->

# Network Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser.go](browser.go)
- [browser_test.go](browser_test.go)
- [hijack.go](hijack.go)
- [hijack_test.go](hijack_test.go)

</details>



## Purpose and Scope

Network Control in Rod provides capabilities to observe, intercept, modify, and mock network traffic between the browser and remote servers. This enables testing scenarios that require simulating network conditions, mocking API responses, injecting authentication credentials, and managing browser state like cookies.

This page covers the high-level architecture and core network control features. For detailed information on specific subsystems:
- Request interception and modification: see [Request Hijacking](#5.1)
- HTTP authentication handling: see [Authentication Handling](#5.2)

## Network Control Capabilities

Rod provides several network control mechanisms that operate at different layers:

| Capability | Scope | Use Cases |
|------------|-------|-----------|
| Request Hijacking | Browser or Page | Mock responses, modify requests/responses, simulate failures |
| Authentication Handling | Browser | Programmatic HTTP Basic Auth, prevent auth dialogs |
| Cookie Management | Browser Context | Session management, testing logged-in states |
| Certificate Control | Browser | Testing with self-signed certificates |
| Download Handling | Browser | Intercept and validate file downloads |

Sources: [hijack.go:1-456](), [browser.go:474-538]()

## Architecture Overview

```mermaid
graph TB
    subgraph "User Code"
        TestCode["Test Code<br/>test functions"]
    end
    
    subgraph "Rod Network Layer"
        BrowserHijack["Browser.HijackRequests()<br/>browser-wide interception"]
        PageHijack["Page.HijackRequests()<br/>page-specific interception"]
        HijackRouter["HijackRouter<br/>pattern matching & routing"]
        HandleAuth["Browser.HandleAuth()<br/>auth credential provider"]
        CookieAPI["GetCookies/SetCookies<br/>cookie management"]
    end
    
    subgraph "Hijack Context"
        Hijack["Hijack<br/>request/response context"]
        HijackRequest["HijackRequest<br/>read & modify request"]
        HijackResponse["HijackResponse<br/>mock or modify response"]
    end
    
    subgraph "CDP Protocol Layer"
        FetchDomain["Fetch Domain<br/>FetchEnable, RequestPaused"]
        FetchContinue["FetchContinueRequest<br/>pass through"]
        FetchFulfill["FetchFulfillRequest<br/>mock response"]
        FetchFail["FetchFailRequest<br/>simulate failure"]
        FetchAuth["FetchContinueWithAuth<br/>provide credentials"]
    end
    
    subgraph "Browser Process"
        NetworkStack["Chrome Network Stack"]
        AuthDialog["HTTP Auth Dialog"]
    end
    
    TestCode --> BrowserHijack
    TestCode --> PageHijack
    TestCode --> HandleAuth
    TestCode --> CookieAPI
    
    BrowserHijack --> HijackRouter
    PageHijack --> HijackRouter
    
    HijackRouter --> Hijack
    Hijack --> HijackRequest
    Hijack --> HijackResponse
    
    HijackRequest --> FetchContinue
    HijackResponse --> FetchFulfill
    HijackResponse --> FetchFail
    
    HandleAuth --> FetchAuth
    
    FetchDomain --> NetworkStack
    FetchContinue --> NetworkStack
    FetchFulfill --> NetworkStack
    FetchFail --> NetworkStack
    FetchAuth --> AuthDialog
    
    CookieAPI --> NetworkStack
```

**Network Control Data Flow**

The network control system intercepts traffic at the Chrome DevTools Protocol (CDP) Fetch domain level. When `FetchEnable` is called, the browser pauses all matching requests and emits `FetchRequestPaused` events. Rod's `HijackRouter` receives these events, matches them against registered patterns, and invokes handlers that can inspect and modify the request/response cycle.

Sources: [hijack.go:17-111](), [browser.go:415-455]()

## Cookie Management

Rod provides browser context-level cookie management through the Storage domain of CDP. Cookies can be retrieved, set, or cleared programmatically.

**Key Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `Browser.GetCookies()` | Retrieve all cookies for browser context | `[]*proto.NetworkCookie` |
| `Browser.SetCookies(cookies)` | Set multiple cookies | `error` |
| `Browser.SetCookies(nil)` | Clear all cookies | `error` |

**Implementation Details:**

The cookie methods operate on `proto.StorageGetCookies` and `proto.StorageSetCookies` CDP commands. They are scoped to the browser's `BrowserContextID`, which means cookies in an incognito browser context are isolated from the main browser context.

Sources: [browser.go:479-498](), [browser_test.go:292-318]()

## Certificate Control

```mermaid
graph LR
    TestCode["Test Code"] --> IgnoreCertErrors["Browser.IgnoreCertErrors(enable)"]
    IgnoreCertErrors --> SecurityDomain["Security.setIgnoreCertificateErrors"]
    SecurityDomain --> NetworkStack["Chrome Network Stack"]
    NetworkStack --> SelfSigned["Accept Self-Signed<br/>Certificates"]
```

**Usage:**

The `Browser.IgnoreCertErrors(enable bool)` method controls whether the browser accepts invalid certificates. This is essential for testing against local development servers or staging environments with self-signed certificates.

```go
err := browser.IgnoreCertErrors(true)
```

Sources: [browser.go:474-477]()

## Download Handling

Rod provides utilities to intercept and validate file downloads through the `Browser.WaitDownload()` mechanism.

```mermaid
stateDiagram-v2
    [*] --> SetBehavior: WaitDownload(dir)
    SetBehavior --> WaitingForDownload: returns wait function
    WaitingForDownload --> DownloadStarted: PageDownloadWillBegin event
    DownloadStarted --> DownloadComplete: PageDownloadProgress (completed)
    DownloadComplete --> RestoreBehavior: wait() returns
    RestoreBehavior --> [*]
```

**Download Process:**

1. `Browser.WaitDownload(dir)` sets download behavior to `AllowAndName` and specifies download directory
2. Returns a wait function that blocks until download completes
3. Listens for `PageDownloadWillBegin` and `PageDownloadProgress` events
4. Matches downloads by GUID and waits for `completed` state
5. Restores previous download behavior after completion

The method handles both regular downloads and data URI downloads (e.g., `data:text/plain` or blob URLs).

Sources: [browser.go:500-538](), [browser_test.go:320-394]()

## Network Control Subsystems

### Request Hijacking Overview

The hijacking system enables complete control over HTTP requests and responses. Handlers can:
- Inspect request headers, body, method, and URL
- Modify requests before sending to destination
- Load real responses and modify them
- Mock entire responses without hitting network
- Simulate network failures

Hijacking can be scoped to:
- **Browser-wide:** `Browser.HijackRequests()` - intercepts all requests across all pages
- **Page-specific:** `Page.HijackRequests()` - intercepts only requests from a single page

For detailed documentation, see [Request Hijacking](#5.1).

Sources: [hijack.go:17-32]()

### Authentication Handling Overview

HTTP Basic Authentication can be handled programmatically through `Browser.HandleAuth()`, which intercepts auth challenges and provides credentials automatically. This prevents browser auth dialogs from blocking automation.

The authentication handler:
- Enables the Fetch domain with `HandleAuthRequests: true`
- Waits for `FetchRequestPaused` and `FetchAuthRequired` events
- Responds with credentials via `FetchContinueWithAuth`

For detailed documentation, see [Authentication Handling](#5.2).

Sources: [hijack.go:412-455]()

## CDP Integration

```mermaid
graph TB
    subgraph "Rod API Layer"
        HijackAPI["HijackRequests()"]
        AuthAPI["HandleAuth()"]
        CookieAPI["GetCookies/SetCookies"]
    end
    
    subgraph "CDP Protocol Commands"
        FetchEnable["Fetch.enable"]
        FetchContinue["Fetch.continueRequest"]
        FetchFulfill["Fetch.fulfillRequest"]
        FetchFail["Fetch.failRequest"]
        FetchAuth["Fetch.continueWithAuth"]
        StorageGetCookies["Storage.getCookies"]
        StorageSetCookies["Storage.setCookies"]
    end
    
    subgraph "CDP Protocol Events"
        RequestPaused["Fetch.requestPaused"]
        AuthRequired["Fetch.authRequired"]
        DownloadBegin["Page.downloadWillBegin"]
        DownloadProgress["Page.downloadProgress"]
    end
    
    HijackAPI --> FetchEnable
    HijackAPI --> FetchContinue
    HijackAPI --> FetchFulfill
    HijackAPI --> FetchFail
    
    AuthAPI --> FetchEnable
    AuthAPI --> FetchAuth
    
    CookieAPI --> StorageGetCookies
    CookieAPI --> StorageSetCookies
    
    FetchEnable -.emits.-> RequestPaused
    FetchEnable -.emits.-> AuthRequired
    
    RequestPaused --> HijackAPI
    AuthRequired --> AuthAPI
    DownloadBegin -.monitored by.-> AuthAPI
    DownloadProgress -.monitored by.-> AuthAPI
```

**Protocol Layer Mapping**

All network control features in Rod are built on top of Chrome DevTools Protocol domains:
- **Fetch domain:** Request interception, authentication, failure simulation
- **Storage domain:** Cookie management
- **Security domain:** Certificate validation control
- **Page domain:** Download event monitoring

The `HijackRouter` internally calls `proto.FetchEnable.Call(client)` to activate interception and registers event handlers via `browser.eachEvent()` to receive `proto.FetchRequestPaused` events.

Sources: [hijack.go:53-111](), [browser.go:474-538]()

## State Management

Rod maintains network-related state in the browser's state cache (`browser.states`) to work around CDP's lack of query APIs for certain operations. For example:
- Previous `BrowserSetDownloadBehavior` settings are cached to restore after `WaitDownload()` completes
- Domain enable/disable states are tracked to manage lifecycle

The state cache uses `sync.Map` for concurrent access and stores CDP command parameters indexed by session ID and method name.

Sources: [browser.go:59-63](), [browser.go:500-538]()

## Error Handling

Network control operations can fail at multiple levels:

| Error Source | Example | Handling |
|--------------|---------|----------|
| CDP command failure | `Fetch.enable` rejected | Returned as `error` from method |
| Network timeout | Request never completes | Context cancellation via `Context()` |
| Handler panic | User code crashes in hijack handler | Captured by goroutine, logged via `OnError` |
| Invalid response | Malformed mock response | CDP validates and returns error |

The `Hijack` context includes an `OnError func(error)` callback that can be customized to handle errors from asynchronous operations like `LoadResponse()` or CDP command calls.

Sources: [hijack.go:201-216](), [hijack_test.go:217-248]()

---

