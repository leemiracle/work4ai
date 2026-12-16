<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · extra page Network, Fetch, and Storage Domains · fetched 2026-11-19 -->

# Network, Fetch, and Storage Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/browser/tests/cookie_store.html](src/browser/tests/cookie_store.html)
- [src/browser/webapi/HTMLDocument.zig](src/browser/webapi/HTMLDocument.zig)
- [src/browser/webapi/event/CookieChangeEvent.zig](src/browser/webapi/event/CookieChangeEvent.zig)
- [src/browser/webapi/storage/Cookie.zig](src/browser/webapi/storage/Cookie.zig)
- [src/browser/webapi/storage/CookieStore.zig](src/browser/webapi/storage/CookieStore.zig)
- [src/cookies.zig](src/cookies.zig)
- [src/server/cdp/domains/accessibility.zig](src/server/cdp/domains/accessibility.zig)
- [src/server/cdp/domains/fetch.zig](src/server/cdp/domains/fetch.zig)
- [src/server/cdp/domains/network.zig](src/server/cdp/domains/network.zig)
- [src/server/cdp/domains/storage.zig](src/server/cdp/domains/storage.zig)

</details>



## Purpose and Scope

This page documents the Chrome DevTools Protocol (CDP) domains **Network**, **Fetch**, and **Storage** implemented in Lightpanda browser. These domains provide crucial capabilities for network monitoring, HTTP request interception and modification, cookie management, and HTTP response capturing. They enable external automation clients and debugging tools to:

- Observe HTTP(S) traffic at a fine-grained level.
- Intercept and modify outgoing requests and incoming responses.
- Retrieve and manipulate browser cookies.
- Capture HTTP response bodies.

For a broader overview of the CDP architecture and routing, see [CDP Architecture and Integration](5.1.1). For other related CDP domains, refer to [DOM, Page, and Target Domains](5.1.4).

---

## Network Domain Overview

The **Network domain** provides detailed monitoring of HTTP requests and responses within the browser context, including the ability to set cookies, clear cache (no-op in Lightpanda), inject extra HTTP headers, and capture response bodies.

It is implemented primarily in `src/server/cdp/domains/network.zig`.

### Command Processing

The key entry point is the `processMessage` function which handles incoming Network domain commands and dispatches them to the appropriate handlers:

| Command                   | Purpose                                      | Implementation Location                   |
|---------------------------|----------------------------------------------|-------------------------------------------|
| `Network.enable`           | Enables network monitoring and events        | [src/server/cdp/domains/network.zig:184-210]() |
| `Network.disable`          | Disables network event reporting              | [src/server/cdp/domains/network.zig:211-230]() |
| `Network.setExtraHTTPHeaders` | Specifies extra headers to be sent on each request | [src/server/cdp/domains/network.zig:77-97]() |
| `Network.setCacheDisabled` | Disable caching (no-op)                        | [src/server/cdp/domains/network.zig:52]() |
| `Network.setUserAgentOverride` | Overrides User-Agent header                 | [src/server/cdp/domains/network.zig:148-179]() (delegated to emulation.zig) |
| `Network.getCookies`       | Retrieves cookies optionally filtered by URL | [src/server/cdp/domains/network.zig:184-210]() |
| `Network.setCookie`        | Sets a single cookie                           | [src/server/cdp/domains/network.zig:157-166]() |
| `Network.setCookies`       | Sets multiple cookies                          | [src/server/cdp/domains/network.zig:168-179]() |
| `Network.deleteCookies`    | Deletes matching cookies                        | [src/server/cdp/domains/network.zig:116-148]() |
| `Network.clearBrowserCookies` | Clears all cookies in the browser context    | [src/server/cdp/domains/network.zig:150-155]() |
| `Network.getResponseBody`  | Retrieves the body of captured HTTP responses  | [src/server/cdp/domains/network.zig:212-225]() |

These handlers interact with the browser context and underlying HTTP client to apply network operations and generate protocol events.

---

### Network Event Flow

The Network domain receives internal notifications from the HTTP client and translates them into CDP events, exposing them to the automation client.

```mermaid
graph TB
    subgraph "HTTP Client Layer"
        Transfer["Transfer<br/>(src/browser/HttpClient.zig)"]
        HTTPClient["HttpClient<br/>(src/browser/HttpClient.zig)"]
    end
    
    subgraph "Notification System"
        NotifStart["Notification.RequestStart"]
        NotifHeaderDone["Notification.ResponseHeaderDone"]
        NotifDone["Notification.RequestDone"]
        NotifFail["Notification.RequestFail"]
    end
    
    subgraph "Network Domain Handlers"
        HandlerStart["httpRequestStart()"]
        HandlerHeaderDone["httpResponseHeaderDone()"]
        HandlerDone["httpRequestDone()"]
        HandlerFail["httpRequestFail()"]
    end
    
    subgraph "CDP Events"
        EventWillBeSent["Network.requestWillBeSent"]
        EventResponseReceived["Network.responseReceived"]
        EventLoadingFinished["Network.loadingFinished"]
        EventLoadingFailed["Network.loadingFailed"]
    end
    
    subgraph "Browser Context"
        BC["BrowserContext<br/>bc.extra_headers<br/>bc.captured_responses"]
    end
    
    Transfer -->|"triggers"| NotifStart
    Transfer -->|"triggers"| NotifHeaderDone
    Transfer -->|"triggers"| NotifDone
    Transfer -->|"triggers"| NotifFail
    
    NotifStart --> HandlerStart
    NotifHeaderDone --> HandlerHeaderDone
    NotifDone --> HandlerDone
    NotifFail --> HandlerFail
    
    HandlerStart -->|"injects extra headers"| BC
    HandlerStart --> EventWillBeSent
    HandlerHeaderDone --> EventResponseReceived
    HandlerDone --> EventLoadingFinished
    HandlerFail --> EventLoadingFailed
    
    BC -->|"stores response body"| HandlerHeaderDone
```

- The HTTP client (`Transfer`) emits notifications for request start, response headers received, request done, and request failure.
- Network domain handlers intercept these notifications, injecting extra headers, and send corresponding CDP events: `requestWillBeSent`, `responseReceived`, `loadingFinished`, and `loadingFailed`.
- Captured responses are stored within the browser context (`bc.captured_responses`) keyed by transfer ID for later retrieval.

Sources: [src/server/cdp/domains/network.zig:227-291]()

---

### Extra HTTP Headers Injection

`Network.setExtraHTTPHeaders` stores headers as null-terminated strings in `bc.extra_headers`. These headers are injected into every HTTP request before it is sent.

```mermaid
graph LR
    SetHeaders["Network.setExtraHTTPHeaders<br/>cmd"]
    BrowserContext["bc.extra_headers<br/>ArrayList"]
    RequestStart["httpRequestStart()"]
    Transfer["transfer.req.headers"]
    
    SetHeaders -->|"copies to arena"| BrowserContext
    BrowserContext -->|"read by"| RequestStart
    RequestStart -->|"adds headers"| Transfer
```

- Headers are serialized and stored on the browser context arena.
- At each request start (`httpRequestStart()`), headers in `bc.extra_headers` are injected into the HTTP client's transfer request headers.

Sources: [src/server/cdp/domains/network.zig:77-97](), [src/server/cdp/domains/network.zig:257-260]()

---

### Response Body Capture and Retrieval

The Network domain captures full HTTP response bodies (if enabled) in `bc.captured_responses`, a hash map keyed by transfer IDs, and exposes the bodies via the `Network.getResponseBody` command:

```mermaid
graph TB
    CapturedResponses["bc.captured_responses<br/>HashMap&lt;u64, ArrayList&lt;u8&gt;&gt;"]
    GetResponseBody["Network.getResponseBody"]
    RequestId["requestId: REQ-{d}"]
    
    RequestId -->|"parse to u64"| GetResponseBody
    GetResponseBody -->|"lookup"| CapturedResponses
    CapturedResponses -->|"return body"| GetResponseBody
```

- The request ID follows the protocol format `"REQ-{d}"`, where `{d}` is the internal transfer ID number.
- If the response body is available, it is returned as a base64-encoded string to the client.

Sources: [src/server/cdp/domains/network.zig:212-225](), [src/server/cdp/domains/network.zig:430-435]()

---

### Transfer Serialization Writers

Network domain uses custom JSON writers to serialize HTTP requests and responses for CDP events.

| Writer Name               | Purpose                      | Key Serialized Fields                  |
|---------------------------|------------------------------|--------------------------------------|
| `TransferAsRequestWriter` | Serializes the request part  | url, urlFragment, method, hasPostData, headers |
| `TransferAsResponseWriter`| Serializes the response part | url, status, statusText, mimeType, charset, headers |

The `TransferAsResponseWriter` joins duplicate header names with newlines, matching Chrome's behavior.

Sources: [src/server/cdp/domains/network.zig:304-355](), [src/server/cdp/domains/network.zig:357-428]()

---

## Fetch Domain Overview

The **Fetch domain** enables request interception, allowing clients to pause, modify, fail, or fulfill HTTP requests before they are sent.

Implemented in `src/server/cdp/domains/fetch.zig`.

### InterceptState Structure

The `InterceptState` holds the currently intercepted and paused requests:

```mermaid
graph TB
    subgraph "InterceptState"
        Allocator["allocator: Allocator"]
        Waiting["waiting: AutoArrayHashMapUnmanaged&lt;u32, *Transfer&gt;"]
    end
    
    Put["put(transfer)"]
    Remove["remove(request_id)"]
    PendingTransfers["pendingTransfers()"]
    
    Put -->|"adds"| Waiting
    Remove -->|"removes"| Waiting
    PendingTransfers -->|"returns values"| Waiting
```

- Stores pointers to `Transfer` objects keyed by an internal intercept ID.
- Supports adding paused requests (`put()`), removing by request ID (`remove()`), and listing pending requests.

Stored in browser context state to track requests awaiting client decisions.

Sources: [src/server/cdp/domains/fetch.zig:55-86]()

---

### Request Interception Flow

```mermaid
sequenceDiagram
    participant HTTP as HttpClient.Transfer
    participant Notif as Notification.RequestIntercept
    participant Handler as requestIntercept()
    participant State as InterceptState
    participant CDP as CDP.BrowserContext
    participant Cmd as continueRequest/failRequest/fulfillRequest
    
    HTTP->>Notif: Create notification
    Notif->>Handler: Trigger handler
    Handler->>State: put(transfer)
    Handler->>CDP: Fetch.requestPaused event
    Handler->>Notif: Set wait_for_interception=true
    Note over HTTP: Transfer paused, waiting
    
    CDP->>Cmd: Send command
    Cmd->>State: remove(request_id)
    Cmd->>HTTP: continueTransfer/abortTransfer/fulfillTransfer
    Note over HTTP: Transfer resumes
```

- The HTTP client notifies when a request is intercepted.
- The `requestIntercept` handler adds the transfer to `InterceptState`, sends a `Fetch.requestPaused` event, and sets the transfer to wait.
- Client commands (`continueRequest`, `failRequest`, `fulfillRequest`) resolve the interception, remove from `InterceptState`, and resume or abort the request.

Sources: [src/server/cdp/domains/fetch.zig:187-220]()

---

### Fetch Command Summary

| Command               | Purpose                                | Implementation Location                   |
|-----------------------|----------------------------------------|-------------------------------------------|
| `Fetch.enable`         | Enables request interception           | [src/server/cdp/domains/fetch.zig:148-159]() |
| `Fetch.disable`        | Disables request interception          | [src/server/cdp/domains/fetch.zig:142-146]() |
| `Fetch.continueRequest`| Continues an intercepted request (optionally modified) | [src/server/cdp/domains/fetch.zig:222-273]() |
| `Fetch.failRequest`    | Aborts an intercepted request with error | [src/server/cdp/domains/fetch.zig:367-387]() |
| `Fetch.fulfillRequest` | Fulfills an intercepted request with custom response | [src/server/cdp/domains/fetch.zig:325-365]() |
| `Fetch.continueWithAuth` | Continues with authentication credentials | [src/server/cdp/domains/fetch.zig:282-323]() |

Sources: [src/server/cdp/domains/fetch.zig:34-52]()

---

### Request Modification with `continueRequest`

The `Fetch.continueRequest` command supports modifying intercepted requests before resuming them:

```mermaid
graph TB
    ContinueRequest["Fetch.continueRequest"]
    
    subgraph "Modifiable Parameters"
        URL["url"]
        Method["method"]
        PostData["postData (base64)"]
        Headers["headers"]
    end
    
    subgraph "Transfer Updates"
        UpdateURL["transfer.updateURL()"]
        UpdateMethod["transfer.req.method"]
        UpdateHeaders["transfer.replaceRequestHeaders()"]
        UpdateBody["transfer.req.body"]
    end
    
    ContinueRequest --> URL
    ContinueRequest --> Method
    ContinueRequest --> PostData
    ContinueRequest --> Headers
    
    URL --> UpdateURL
    Method --> UpdateMethod
    PostData --> UpdateBody
    Headers --> UpdateHeaders
    
    UpdateURL --> Continue["http_client.continueTransfer()"]
    UpdateMethod --> Continue
    UpdateBody --> Continue
    UpdateHeaders --> Continue
```

- The `postData` is provided base64-encoded and decoded prior to replacing the request body.
- Headers replacement and URL/method overrides are supported before continuing the request.

Sources: [src/server/cdp/domains/fetch.zig:222-273]()

---

### Handling Authentication Challenges

If the HTTP client receives a `407 Proxy Authentication Required`, the `Fetch` domain forwards a `Fetch.authRequired` event for client handling:

```mermaid
graph TB
    AuthChallenge["407 Response<br/>transfer._auth_challenge"]
    Notification["Notification.RequestAuthRequired"]
    Handler["requestAuthRequired()"]
    Event["Fetch.authRequired"]
    Command["Fetch.continueWithAuth"]
    
    AuthChallenge --> Notification
    Notification --> Handler
    Handler -->|"put in InterceptState"| Event
    Event -->|"CDP client responds"| Command
    
    subgraph "ContinueWithAuth Actions"
        ProvideCredentials["ProvideCredentials<br/>transfer.updateCredentials()"]
        CancelAuth["CancelAuth<br/>transfer.abortAuthChallenge()"]
        Default["Default<br/>transfer.abortAuthChallenge()"]
    end
    
    Command --> ProvideCredentials
    Command --> CancelAuth
    Command --> Default
```

- The credentials string is formed as `"username:password\0"` and updated into the transfer.
- Alternatively, the auth challenge can be canceled or default behavior resumed.

Sources: [src/server/cdp/domains/fetch.zig:389-430](), [src/server/cdp/domains/fetch.zig:282-323]()

---

### Request Pattern Support

`Fetch.enable` accepts an array of `RequestPattern` objects which specify which requests to intercept.

Example default used by Puppeteer/Playwright:

```json
[{"urlPattern":"*","requestStage":"Request"}]
```

Currently, Lightpanda only accepts this pattern exactly; other patterns result in a NotImplemented error.

Sources: [src/server/cdp/domains/fetch.zig:88-119](), [src/server/cdp/domains/fetch.zig:161-185]()

---

## Storage Domain Overview

The Storage domain manages cookie storage via three commands:

| Command             | Purpose                            | Implementation Location               |
|---------------------|----------------------------------|-------------------------------------|
| `Storage.getCookies` | Retrieve all cookies in context   | [src/server/cdp/domains/storage.zig:61-73]() |
| `Storage.setCookies` | Set multiple cookies              | [src/server/cdp/domains/storage.zig:75-93]() |
| `Storage.clearCookies` | Clear all cookies in context      | [src/server/cdp/domains/storage.zig:46-59]() |

All accept an optional `browserContextId` to specify the target browser context.

Sources: [src/server/cdp/domains/storage.zig:30-42]()

---

## Cookie Management Architecture

Both Network and Storage domains share the same underlying cookie jar (`Cookie.Jar`) stored in the browser session state and expose overlapping cookie management CDP commands.

```mermaid
graph TB
    subgraph "CDP Domains"
        NetworkDomain["Network Domain"]
        StorageDomain["Storage Domain"]
    end
    
    subgraph "Cookie Commands"
        NetworkGetCookies["Network.getCookies<br/>(filtered by URLs)"]
        NetworkSetCookie["Network.setCookie"]
        NetworkSetCookies["Network.setCookies"]
        NetworkDeleteCookies["Network.deleteCookies"]
        NetworkClearCookies["Network.clearBrowserCookies"]
        
        StorageGetCookies["Storage.getCookies<br/>(all cookies)"]
        StorageSetCookies["Storage.setCookies"]
        StorageClearCookies["Storage.clearCookies"]
    end
    
    subgraph "Browser Context"
        Session["bc.session"]
        CookieJar["cookie_jar: Cookie.Jar"]
        Cookies["cookies: ArrayList&lt;Cookie&gt;"]
    end
    
    subgraph "Cookie Conversion"
        CdpCookie["CdpCookie<br/>(CDP format)"]
        SetCdpCookie["setCdpCookie()"]
        InternalCookie["Cookie<br/>(src/browser/webapi/storage/storage.zig)"]
        CookieWriter["CookieWriter<br/>(serialization)"]
    end
    
    NetworkDomain --> NetworkGetCookies
    NetworkDomain --> NetworkSetCookie
    NetworkDomain --> NetworkSetCookies
    NetworkDomain --> NetworkDeleteCookies
    NetworkDomain --> NetworkClearCookies
    
    StorageDomain --> StorageGetCookies
    StorageDomain --> StorageSetCookies
    StorageDomain --> StorageClearCookies
    
    NetworkGetCookies --> CookieJar
    NetworkSetCookie --> SetCdpCookie
    NetworkSetCookies --> SetCdpCookie
    NetworkDeleteCookies --> Cookies
    NetworkClearCookies --> CookieJar
    
    StorageGetCookies --> CookieJar
    StorageSetCookies --> SetCdpCookie
    StorageClearCookies --> CookieJar
    
    SetCdpCookie -->|"converts"| CdpCookie
    CdpCookie --> InternalCookie
    InternalCookie --> CookieJar
    CookieJar --> Cookies
    
    Cookies -->|"filtered"| CookieWriter
    CookieWriter -->|"JSON"| NetworkGetCookies
    Cookies -->|"all"| CookieWriter
    CookieWriter -->|"JSON"| StorageGetCookies
    
    Session --> CookieJar
```

- Network domain commands filter cookies by URL when getting cookies.
- Storage domain commands return all cookies regardless of URL filtering.
- Both domains convert between the CDP `CdpCookie` format and internal `Cookie` objects.
  
Sources: [src/server/cdp/domains/network.zig:116-210](), [src/server/cdp/domains/storage.zig:1-100]()

---

### CDP Cookie Format

The `CdpCookie` struct encodes cookies in the CDP domain representation:

| Field       | Type                 | Default      | Notes                        |
|-------------|----------------------|--------------|------------------------------|
| `name`      | `[]const u8`         | required     | Cookie name                   |
| `value`     | `[]const u8`         | required     | Cookie value                  |
| `url`       | `?[:0]const u8`      | `null`       | Used for domain and secure inference |
| `domain`    | `?[]const u8`        | `null`       | Domain attribute              |
| `path`      | `?[:0]const u8`      | `null`       | Defaults to `/`               |
| `secure`    | `?bool`              | `null`       | Defaults based on URL scheme  |
| `httpOnly`  | `bool`               | `false`      | HttpOnly flag                 |
| `sameSite`  | `?[]const u8`        | `null`       | Strict/Lax/None               |
| `expires`   | `?f64`               | `null`       | Expiration timestamp          |
| `priority`  | `?[]const u8`        | `null`       | Currently ignored             |
| `partitionKey` | `?CookiePartitionKey`| `null`      | Partitioned cookies (CHIPS), ignored |

Sources: [src/server/cdp/domains/storage.zig:108-130]()

---

### CDP Cookie Conversion to Internal Cookie

`setCdpCookie` converts an array of `CdpCookie` into internal cookie objects suitable for `CookieJar`:

```mermaid
graph TB
    CdpCookie["CdpCookie"]
    
    subgraph "Domain Parsing"
        ParseDomain["Cookie.parseDomain()<br/>(from url or domain param)"]
        DomainResult["domain: []const u8"]
    end
    
    subgraph "Path Parsing"
        ParsePath["Cookie.parsePath()<br/>(from url or path param)"]
        PathResult["path: []const u8<br/>(default: /)"]
    end
    
    subgraph "Secure Detection"
        CheckSecure["secure param or URL.isHTTPS()"]
        SecureResult["secure: bool"]
    end
    
    subgraph "Internal Cookie"
        Arena["arena: ArenaAllocator"]
        InternalCookie["Cookie<br/>(src/browser/webapi/storage/storage.zig)"]
        CookieJar["cookie_jar.add()"]
    end
    
    CdpCookie --> ParseDomain
    CdpCookie --> ParsePath
    CdpCookie --> CheckSecure
    
    ParseDomain --> DomainResult
    ParsePath --> PathResult
    CheckSecure --> SecureResult
    
    DomainResult --> Arena
    PathResult --> Arena
    SecureResult --> Arena
    
    Arena --> InternalCookie
    InternalCookie --> CookieJar
```

- For each cookie, domain and path are parsed from URL or param defaults.
- Security flags are resolved based on parameters or URL scheme.
- The internally allocated `Cookie` is added atomically to the jar, performing deduplication.

Sources: [src/server/cdp/domains/storage.zig:133-171]()

---

### Cookie Serialization (`CookieWriter`)

Cookies are serialized to JSON responses either filtered by URLs (Network domain) or unfiltered (Storage domain):

```mermaid
graph TB
    CookieWriter["CookieWriter"]
    Cookies["cookies: []const Cookie"]
    URLs["urls: ?[]const PreparedUri"]
    
    subgraph "Filtering Logic"
        CheckURLs{"urls != null?"}
        FilterByCookie["Filter: cookie.appliesTo(url)"]
        AllCookies["Return all cookies"]
    end
    
    subgraph "JSON Output"
        WriteFields["name, value, domain, path<br/>expires, size, httpOnly<br/>secure, session, sameSite"]
    end
    
    CookieWriter --> Cookies
    CookieWriter --> URLs
    
    URLs --> CheckURLs
    CheckURLs -->|"Yes"| FilterByCookie
    CheckURLs -->|"No"| AllCookies
    
    FilterByCookie --> WriteFields
    AllCookies --> WriteFields
```

- Network domain cookies are filtered by matching URL hosts and paths.
- Storage domain returns all cookies without filtering.
- Fields include standard cookie attributes and match Chrome's CDP cookies schema.

Sources: [src/server/cdp/domains/storage.zig:173-244](), [src/server/cdp/domains/network.zig:184-210]()

---

### Cookie Deletion Process

The `Network.deleteCookies` command removes cookies matching name, optionally filtered by URL, domain, and path.

```mermaid
graph TB
    DeleteCookies["Network.deleteCookies"]
    
    subgraph "Parameters"
        Name["name: required"]
        URL["url: optional"]
        Domain["domain: optional"]
        Path["path: optional"]
    end
    
    ParseDomain["Cookie.parseDomain()"]
    ParsePath["Cookie.parsePath()"]
    
    subgraph "Matching Logic"
        MatchName["name == cookie.name"]
        MatchDomain["domain matches (ignoring leading dot)"]
        MatchPath["path == cookie.path"]
        CookieMatches["cookieMatches()"]
    end
    
    SwapRemove["cookies.swapRemove(index)"]
    
    DeleteCookies --> Name
    DeleteCookies --> URL
    DeleteCookies --> Domain
    DeleteCookies --> Path
    
    URL --> ParseDomain
    Domain --> ParseDomain
    URL --> ParsePath
    Path --> ParsePath
    
    ParseDomain --> MatchDomain
    ParsePath --> MatchPath
    Name --> MatchName
    
    MatchName --> CookieMatches
    MatchDomain --> CookieMatches
    MatchPath --> CookieMatches
    
    CookieMatches -->|"if true"| SwapRemove
```

- Domain matching ignores the leading dot (e.g., `.example.com` equals `example.com`).
- Deletion uses a swap-remove pattern on the internal cookies array.

Sources: [src/server/cdp/domains/network.zig:102-114](), [src/server/cdp/domains/network.zig:116-148]()

---

## Integration with HTTP Client and Notifications

Both Network and Fetch domains integrate tightly with the HTTP client layer via the notification system:

```mermaid
graph TB
    subgraph "HTTP Client"
        HTTPClient["HttpClient<br/>browser.http_client"]
        Transfer["Transfer"]
        ContinueTransfer["continueTransfer()"]
        AbortTransfer["abortTransfer()"]
        FulfillTransfer["fulfillTransfer()"]
    end
    
    subgraph "Notifications"
        RequestStart["Notification.RequestStart"]
        RequestIntercept["Notification.RequestIntercept"]
        RequestAuthRequired["Notification.RequestAuthRequired"]
        ResponseHeaderDone["Notification.ResponseHeaderDone"]
        RequestDone["Notification.RequestDone"]
        RequestFail["Notification.RequestFail"]
    end
    
    subgraph "Network Domain"
        NetworkEnabled{"Network enabled?"}
        NetworkHandlers["httpRequestStart()<br/>httpResponseHeaderDone()<br/>httpRequestDone()<br/>httpRequestFail()"]
    end
    
    subgraph "Fetch Domain"
        FetchEnabled{"Fetch enabled?"}
        FetchHandlers["requestIntercept()<br/>requestAuthRequired()"]
        InterceptState["InterceptState"]
    end
    
    Transfer --> RequestStart
    Transfer --> RequestIntercept
    Transfer --> RequestAuthRequired
    Transfer --> ResponseHeaderDone
    Transfer --> RequestDone
    Transfer --> RequestFail
    
    RequestStart --> NetworkEnabled
    ResponseHeaderDone --> NetworkEnabled
    RequestDone --> NetworkEnabled
    RequestFail --> NetworkEnabled
    
    NetworkEnabled -->|"yes"| NetworkHandlers
    
    RequestIntercept --> FetchEnabled
    RequestAuthRequired --> FetchEnabled
    
    FetchEnabled -->|"yes"| FetchHandlers
    FetchHandlers --> InterceptState
    
    InterceptState -->|"continueRequest"| ContinueTransfer
    InterceptState -->|"failRequest"| AbortTransfer
    InterceptState -->|"fulfillRequest"| FulfillTransfer
```

- HTTP client generates notifications for various stages of HTTP transfers.
- Network domain processes standard request/response events if enabled.
- Fetch domain processes intercepted requests and authentication challenges when enabled, managing paused `Transfer`s in `InterceptState`.
- `InterceptState` calls back to HTTP client to continue, abort, or fulfill requests after client commands.

Sources: [src/server/cdp/domains/network.zig:65-75](), [src/server/cdp/domains/fetch.zig:148-159]()

---

## ID Encoding Schemes in Domains

Different ID prefixes distinguish request states and types in CDP:

| Prefix | Purpose            | Domain       | Format Function              |
|--------|--------------------|--------------|------------------------------|
| `REQ-{d}` | Network request ID | Network      | `id.toRequestId(u64)`         |
| `INT-{d}` | Intercepted request ID | Fetch    | `id.toInterceptId(u32)`       |
| `LOD-{d}` | Loader ID           | Network      | `id.toLoaderId(u64)`          |
| `FRM-{d}` | Frame ID            | Network, Fetch | `id.toFrameId(u32)`           |

The numeric suffixes `{d}` correspond to internal transfer or resource IDs. These encoding functions convert internal opaque numeric IDs to string identifiers used by clients.

Sources: [src/server/cdp/domains/network.zig:430-435](), [src/server/cdp/domains/fetch.zig:200-210](), [src/cdp/id.zig]()

---

# Summary

This page details the implementation of the **Network**, **Fetch**, and **Storage** domains in the Lightpanda browser CDP server:

- **Network Domain**: Monitors HTTP requests/responses, injects headers, manages cookies, and captures response bodies.
- **Fetch Domain**: Enables request interception for in-flight modifications, request failures, and mock responses.
- **Storage Domain**: Handles direct cookie management at the browser context level.

These domains integrate with the HTTP client via notifications and support asynchronous command-based control, enabling effective automation and debugging.

---
**Sources:**  
- `src/server/cdp/domains/network.zig:1-474`  
- `src/server/cdp/domains/fetch.zig:1-430`  
- `src/server/cdp/domains/storage.zig:1-100`  
- `src/cookies.zig:1-182`  
- `src/browser/webapi/storage/Cookie.zig:1-180`  
- `src/browser/webapi/storage/CookieStore.zig:1-182`  
- `src/browser/webapi/event/CookieChangeEvent.zig:1-161`  
- `src/cdp/id.zig:1-50`

---

