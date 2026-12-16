<!-- source: DeepWiki mcp.deepwiki.com · repo fcavallarin/wirebrowser · page 4 Network Interceptor · fetched 2026-11-16 -->

# Network Interceptor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/screenshots/wirebrowser-interceptor.png](docs/screenshots/wirebrowser-interceptor.png)
- [src/app/modules/network/network.js](src/app/modules/network/network.js)

</details>



## Purpose and Scope

The Network Interceptor is Wirebrowser's HTTP traffic manipulation system. It intercepts, inspects, blocks, modifies, and replays HTTP requests and responses in real-time using Puppeteer's request interception capabilities built on the Chrome DevTools Protocol (CDP).

This page covers the core interception engine, request/response lifecycle, scope filtering, and blocking mechanisms. For details on the Request and Response data models and serialization formats, see [Request and Response Models](#4.1). For configuration of interception rules, scope, and filters, see [Interception Rules](#4.2). For the UI component used to view and edit requests, see [Request Editor](#4.3).

---

## Architecture Overview

The Network Interceptor operates as a module within the Electron main process, integrating with Puppeteer to control browser traffic. It maintains state for pending requests, dispatches events to the UI via the UI Events bus, and executes actions based on configured rules.

### High-Level Network Interception Flow

```mermaid
graph TB
    subgraph Browser["Chromium Browser Instance"]
        Page["Puppeteer Page"]
        ReqEvent["'request' event"]
        RespEvent["'response' event"]
    end
    
    subgraph NetworkModule["Network Module (network.js)"]
        NetworkClass["Network class"]
        OnRequest["onRequest()"]
        OnResponse["onResponse()"]
        IsInScope["isRequestInScope()"]
        HandleTarget["handleNewTarget()"]
        RequestsList["requestsList Map"]
        PendingRequests["pendingUserRequests Map"]
    end
    
    subgraph StateManagers["Shared Infrastructure"]
        SettingsMgr["Settings Manager"]
        PagesMgr["Pages Manager"]
        IdMgr["ID Manager"]
        UIEvents["UI Events Bus"]
    end
    
    subgraph UI["React UI (Renderer Process)"]
        NetworkUI["Network UI Component"]
    end
    
    Page -->|fires| ReqEvent
    Page -->|fires| RespEvent
    ReqEvent --> OnRequest
    RespEvent --> OnResponse
    
    OnRequest --> IsInScope
    IsInScope -->|check scope settings| SettingsMgr
    IsInScope -->|yes| RequestsList
    IsInScope -->|no, continue unchanged| Page
    
    OnRequest -->|generate ID| IdMgr
    OnRequest -->|get page info| PagesMgr
    OnRequest -->|check block filters| SettingsMgr
    OnRequest -->|dispatch event| UIEvents
    
    UIEvents -->|network.newRequest| NetworkUI
    UIEvents -->|network.newResponse| NetworkUI
    
    OnResponse --> RequestsList
    OnResponse --> UIEvents
    
    HandleTarget -->|set interception| Page
    NetworkClass -->|manages| RequestsList
    NetworkClass -->|manages| PendingRequests
    
    UIEvents -->|network.continueRequest| NetworkClass
    UIEvents -->|network.dropRequest| NetworkClass
    UIEvents -->|network.respondToRequest| NetworkClass
    UIEvents -->|network.sendUserRequest| NetworkClass
```

**Sources:** [src/app/modules/network/network.js:1-253]()

---

## Network Module Class

The `Network` class extends `BaseModule` and serves as the primary controller for request interception. It is instantiated by the main process and coordinates with other system components.

### Class Structure

| Property | Type | Purpose |
|----------|------|---------|
| `pendingRequests` | `Map` | Tracks requests awaiting continuation decisions |
| `requestsList` | `Map<string, Object>` | Maps Puppeteer request IDs to internal request objects with custom IDs |
| `pendingUserRequests` | `Map<number, Object>` | Tracks manually-sent requests initiated from the UI |
| `browser` | Puppeteer Browser | Browser instance from main process |
| `pagesManager` | PagesManager | Tracks page-to-tabId mappings |
| `settingsManager` | SettingsManager | Provides interception configuration |
| `idManager` | IDManager | Generates unique request IDs |
| `uiEvents` | UIEvents | Event bus for main-renderer communication |

### Lifecycle Methods

The module implements two key lifecycle methods:

**`run()`** [src/app/modules/network/network.js:7-119]()
- Initializes state maps
- Registers event listeners on the browser instance
- Attaches to existing browser targets
- Registers UI event handlers for request manipulation

**`stop()`** [src/app/modules/network/network.js:122-131]()
- Unregisters all `network.*` UI events
- Detaches browser event listeners
- Cleans up resources

**Sources:** [src/app/modules/network/network.js:5-131]()

---

## Request Lifecycle

The following sequence diagram illustrates the complete lifecycle of an intercepted request, from browser initiation through response delivery.

### Request/Response Interception Sequence

```mermaid
sequenceDiagram
    participant Browser as "Puppeteer Page"
    participant OnRequest as "onRequest()"
    participant IsInScope as "isRequestInScope()"
    participant Settings as "Settings Manager"
    participant IdMgr as "ID Manager"
    participant RequestsList as "requestsList Map"
    participant UIEvents as "UI Events Bus"
    participant UI as "Network UI"
    participant OnResponse as "onResponse()"
    
    Browser->>OnRequest: 'request' event fires
    OnRequest->>IsInScope: Check if request should be intercepted
    IsInScope->>Settings: Read network.interceptor.scope
    
    alt Request out of scope
        IsInScope-->>OnRequest: false
        OnRequest->>Browser: req.continue() - pass through
    else Request in scope
        IsInScope-->>OnRequest: true
        OnRequest->>Settings: Read network.interceptor.blockFilters
        OnRequest->>IdMgr: Generate unique request ID
        OnRequest->>RequestsList: Store {req, id} mapping
        
        alt Block filter matches
            OnRequest->>UIEvents: Dispatch network.newRequest (blocked=true)
            UIEvents->>UI: Display blocked request
            Note over OnRequest,Browser: Request NOT continued
        else No block match
            OnRequest->>Browser: req.continue()
            OnRequest->>UIEvents: Dispatch network.newRequest (blocked=false)
            UIEvents->>UI: Display in-flight request
            
            Browser->>OnResponse: 'response' event fires
            OnResponse->>RequestsList: Lookup request by Puppeteer ID
            OnResponse->>UIEvents: Dispatch network.newResponse
            UIEvents->>UI: Display response data
        end
    end
```

### Request Flow Steps

1. **Request Initiation** - Browser fires Puppeteer `'request'` event [src/app/modules/network/network.js:180]()
2. **Scope Check** - `isRequestInScope()` verifies URL prefix and resource type [src/app/modules/network/network.js:146-167]()
3. **Block Filter Check** - Block filters evaluated for enabled status, URL regex, and resource type [src/app/modules/network/network.js:197-214]()
4. **ID Generation** - `idManager.nextRequestId()` assigns unique internal ID [src/app/modules/network/network.js:215]()
5. **State Storage** - Request stored in `requestsList` map [src/app/modules/network/network.js:216]()
6. **Event Dispatch** - `network.newRequest` event sent to UI with `Request` model [src/app/modules/network/network.js:218-230]()
7. **Response Capture** - When response arrives, `onResponse()` retrieves stored request [src/app/modules/network/network.js:233-252]()
8. **Response Dispatch** - `network.newResponse` event sent to UI with `Response` model [src/app/modules/network/network.js:251]()

**Sources:** [src/app/modules/network/network.js:180-252]()

---

## Scope Filtering

The `isRequestInScope()` method determines whether a request should be intercepted based on configured scope rules. Requests outside scope are passed through without inspection.

### Scope Decision Logic

```mermaid
flowchart TD
    Start["Request arrives"]
    CheckURLPrefixes["Check URL prefixes<br/>(settings.network.interceptor.scope.prefixes)"]
    URLMatch{"URL starts with<br/>any prefix?"}
    CheckTypes["Check resource type<br/>(settings.network.interceptor.scope.reqType)"]
    TypeMatch{"Type in allowed list?"}
    InScope["Return true<br/>(in scope)"]
    OutScope["Return false<br/>(out of scope)"]
    
    Start --> CheckURLPrefixes
    CheckURLPrefixes --> URLMatch
    URLMatch -->|No prefixes configured| CheckTypes
    URLMatch -->|Matches prefix| CheckTypes
    URLMatch -->|No match| OutScope
    CheckTypes --> TypeMatch
    TypeMatch -->|Yes or no types configured| InScope
    TypeMatch -->|No| OutScope
```

### Scope Configuration

| Setting Path | Type | Purpose |
|--------------|------|---------|
| `network.interceptor.scope.prefixes` | String (newline-separated) | URL prefixes to intercept (e.g., "https://api.example.com") |
| `network.interceptor.scope.reqType` | Array | Resource types to intercept (e.g., ["xhr", "fetch", "document"]) |

### Implementation Details

The method [src/app/modules/network/network.js:146-167]() performs the following checks:

1. **URL Prefix Match** - If `prefixes` is configured and non-empty, URL must start with at least one prefix (case-insensitive)
2. **Empty Prefixes = All URLs** - If `prefixes` is empty or whitespace, all URLs are in scope
3. **Type Filter** - If `reqType` is configured, request's resource type must be in the list
4. **Conjunction Logic** - Both URL and type conditions must be satisfied

**Sources:** [src/app/modules/network/network.js:146-167]()

---

## Block Filters

Block filters determine whether requests in scope should be blocked before reaching the network. Blocked requests are NOT continued to the browser.

### Block Filter Evaluation

The block filter logic [src/app/modules/network/network.js:197-214]() evaluates multiple conditions:

| Condition | Setting Path | Behavior |
|-----------|--------------|----------|
| Enabled | `blockFilters.enabled` | Must be `true` to apply blocking |
| Resource Type | `blockFilters.reqType` | Request type must be in array |
| URL Regex | `blockFilters.urlFilter` | If set, URL must NOT match regex (inverted logic) |
| Page ID | `blockFilters.pageId` | If set, request's page ID must be in array |

### Block Decision Logic

```mermaid
flowchart TD
    Start["Request in scope"]
    Enabled{"blockFilters.enabled<br/>= true?"}
    TypeMatch{"Request type in<br/>blockFilters.reqType?"}
    URLRegex{"URL matches<br/>blockFilters.urlFilter?"}
    PageMatch{"Page ID in<br/>blockFilters.pageId?"}
    Block["Set blocked = true<br/>Do NOT continue request"]
    Continue["req.continue()<br/>Set blocked = false"]
    
    Start --> Enabled
    Enabled -->|No| Continue
    Enabled -->|Yes| TypeMatch
    TypeMatch -->|No| Continue
    TypeMatch -->|Yes| URLRegex
    URLRegex -->|Matches (exemption)| Continue
    URLRegex -->|No match or not set| PageMatch
    PageMatch -->|Not in list| Continue
    PageMatch -->|In list or not set| Block
```

### Block vs Continue

- **Blocked requests** - `req.continue()` is NOT called, so the request never leaves the browser [src/app/modules/network/network.js:213]()
- **Continued requests** - `req.continue()` is called immediately, allowing the request to proceed [src/app/modules/network/network.js:213]()
- **Blocked flag** - The `blocked` property in the `Request` model indicates the blocking decision [src/app/modules/network/network.js:227]()

**Sources:** [src/app/modules/network/network.js:197-214]()

---

## Request Modification

After a request is displayed in the UI, users can modify it before continuation. The `network.continueRequest` event handler enables this workflow.

### Modification Flow

```mermaid
sequenceDiagram
    participant UI as "Network UI"
    participant UIEvents as "UI Events Bus"
    participant Handler as "network.continueRequest handler"
    participant Settings as "Settings Manager"
    participant Request as "Request model"
    participant RequestsList as "requestsList Map"
    participant PptrReq as "Puppeteer req.continue()"
    participant HTTPSend as "httpSend()"
    participant Respond as "req.respond()"
    
    UI->>UIEvents: Emit network.continueRequest(modifiedData)
    UIEvents->>Handler: Invoke handler
    Handler->>Settings: Get global.variables for substitution
    Handler->>Request: Create Request model with modified data
    Handler->>Request: Apply variable substitution:<br/>vurl(), vheaders(), vdata()
    Handler->>RequestsList: Lookup original Puppeteer request by ID
    Handler->>Settings: Check blockFilters.actions for "block-responses"
    
    alt "block-responses" action enabled
        Handler->>HTTPSend: Send request directly via HTTP
        HTTPSend-->>Handler: Response data
        Handler->>UIEvents: Dispatch network.newResponse
    else Normal flow
        Handler->>PptrReq: continue({headers, method, postData, url})
        
        alt continue() succeeds
            PptrReq-->>Handler: Request proceeds to network
        else continue() fails (unsafe headers)
            Handler->>HTTPSend: Fallback to direct HTTP send
            HTTPSend-->>Handler: Response data
            Handler->>Respond: respond({status, headers, body})
        end
    end
```

### Variable Substitution

The `Request` model provides three methods for variable substitution [src/app/modules/network/network.js:31-35]():

- **`vurl(vars)`** - Substitutes variables in URL
- **`vheaders(vars)`** - Substitutes variables in headers
- **`vdata(vars)`** - Substitutes variables in POST data

Variables are provided by `settingsManager.settings.global.variables` and follow a template syntax (details in [Variables and Utilities](#6.3)).

### Continuation Strategies

The handler implements multiple strategies for request continuation:

1. **Block-Responses Mode** [src/app/modules/network/network.js:78-83]()
   - If `blockFilters.actions` includes `"block-responses"`
   - Request is sent directly via `httpSend()` utility
   - Response is dispatched as an event but NOT delivered to browser
   - Useful for inspection without browser-side effects

2. **Normal Continuation** [src/app/modules/network/network.js:86-91]()
   - Calls Puppeteer's `req.continue()` with modified parameters
   - Request proceeds to network with modifications
   - Browser receives actual response

3. **Fallback Mode** [src/app/modules/network/network.js:92-101]()
   - If `continue()` fails (e.g., unsafe headers like `content-length`)
   - Request is sent via `httpSend()` and response is delivered via `req.respond()`
   - This allows modification of headers that Puppeteer normally blocks

**Sources:** [src/app/modules/network/network.js:67-102]()

---

## User-Initiated Requests

The Network module supports manually sending HTTP requests initiated from the UI (e.g., from the Request Editor or API Collection). These requests are tracked separately from intercepted browser requests.

### User Request Flow

```mermaid
sequenceDiagram
    participant UI as "Request Editor / API Collection"
    participant UIEvents as "UI Events Bus"
    participant Handler as "network.sendUserRequest handler"
    participant Request as "Request model"
    participant IdMgr as "ID Manager"
    participant GotSend as "gotSend()"
    participant PendingMap as "pendingUserRequests Map"
    participant GotToResponse as "gotToResponse()"
    
    UI->>UIEvents: Emit network.sendUserRequest(requestData)
    UIEvents->>Handler: Invoke handler
    Handler->>Request: Create Request model
    Handler->>Request: Apply variable substitution
    Handler->>IdMgr: Generate user request ID
    Handler->>GotSend: Initiate HTTP request via Got library
    GotSend-->>Handler: Got request promise
    Handler->>PendingMap: Store request promise by ID
    Handler->>UIEvents: Respond network.sendUserRequestExecuted(reqId)
    UIEvents->>UI: Display executing state
    
    alt Request completes successfully
        GotSend-->>Handler: HTTP response
        Handler->>GotToResponse: Convert to Response model
        Handler->>UIEvents: Respond network.sendUserRequestDone(response)
        UIEvents->>UI: Display response
    else Request fails
        GotSend-->>Handler: Error (not CancelError)
        Handler->>UIEvents: Dispatch Error event
        Handler->>UIEvents: Respond network.sendUserRequestDone(null)
    end
    
    Handler->>PendingMap: Delete request from map
```

### Cancellation Support

User requests can be cancelled mid-flight via the `network.cancelUserRequest` event [src/app/modules/network/network.js:53-65]():

1. UI sends request ID to cancel
2. Handler looks up request in `pendingUserRequests` map
3. Calls `req.cancel()` on the Got promise
4. Request is removed from tracking map

### Key Differences from Intercepted Requests

| Aspect | Intercepted Requests | User Requests |
|--------|---------------------|---------------|
| Tracking | `requestsList` Map keyed by Puppeteer request ID | `pendingUserRequests` Map keyed by generated ID |
| HTTP Library | Puppeteer (via CDP) | Got library (`gotSend()` utility) |
| Lifecycle | Browser-initiated, may be blocked/modified | Always sent, user-initiated |
| Cancellation | Via `req.abort()` | Via `req.cancel()` on Got promise |
| ID Generation | `idManager.nextRequestId()` | `idManager.nextUserRequestId()` |

**Sources:** [src/app/modules/network/network.js:27-65]()

---

## Response Handling

Responses are captured via Puppeteer's `'response'` event and dispatched to the UI for inspection. The Network module also supports responding to requests with custom data.

### Response Capture

The `onResponse()` method [src/app/modules/network/network.js:233-252]() handles incoming responses:

1. **Request Lookup** - Retrieves original request from `requestsList` using Puppeteer request ID
2. **Data Extraction** - Calls `res.text()` to retrieve response body (with error handling)
3. **Model Creation** - Creates `Response` model with status code, headers, and body
4. **Event Dispatch** - Sends `network.newResponse` event to UI

### Custom Response Injection

The `network.respondToRequest` event handler [src/app/modules/network/network.js:110-118]() allows the UI to inject custom responses:

```mermaid
flowchart LR
    UI["Network UI"]
    Handler["network.respondToRequest handler"]
    RequestsList["requestsList Map"]
    Respond["req.respond()"]
    Browser["Browser receives response"]
    
    UI -->|"Emit event with<br/>Response model"| Handler
    Handler -->|"Lookup by reqId"| RequestsList
    Handler -->|"Call with status,<br/>headers, body"| Respond
    Respond --> Browser
```

### Response Model Structure

The `Response` model (documented in [Request and Response Models](#4.1)) includes:

- `reqId` - ID of the request this response corresponds to
- `pageId` - Page ID where response was received (for user requests)
- `statusCode` - HTTP status code (must be a Number)
- `headers` - Response headers object
- `data` - Response body (string or Buffer)

**Important:** The `statusCode` must be a JavaScript Number, not a string, as Puppeteer will fail silently if given a string [src/app/modules/network/network.js:96, 113]().

**Sources:** [src/app/modules/network/network.js:110-118, 233-252]()

---

## Bulk Operations

The Network module supports bulk continuation of multiple blocked requests simultaneously.

### Bulk Continue Handler

The `network.bulkContinueRequest` event handler [src/app/modules/network/network.js:18-25]() accepts an array of request IDs:

```javascript
// Event data format
const requestIds = [123, 456, 789];

// Handler iterates requestsList and continues matching requests
for (const [k, v] of this.requestsList) {
  if (requestIds.includes(v.id)) {
    await v.req.continue();
  }
}
```

After all requests are continued, the handler responds with `network.bulkContinueRequestDone` to notify the UI.

**Use Case:** When multiple requests are blocked and displayed in the UI, users can select multiple and continue them all at once rather than handling each individually.

**Sources:** [src/app/modules/network/network.js:18-25]()

---

## Event System Integration

The Network module integrates with the application through the UI Events bus, a pub-sub system that bridges the Electron main process with the renderer process.

### Outgoing Events (Module → UI)

| Event Name | Payload | Purpose |
|------------|---------|---------|
| `network.newRequest` | `Request` model | Notify UI of intercepted request |
| `network.newResponse` | `Response` model | Notify UI of received response |
| `network.sendUserRequestExecuted` | Request ID (number) | Confirm user request initiated |
| `network.sendUserRequestDone` | `Response` model or `null` | Deliver user request response |
| `network.bulkContinueRequestDone` | Request IDs array | Confirm bulk continuation complete |
| `Error` | Error message (string) | Report errors to console |

### Incoming Events (UI → Module)

| Event Name | Handler Method | Purpose |
|------------|----------------|---------|
| `network.continueRequest` | Anonymous [src/app/modules/network/network.js:67-102]() | Continue modified request |
| `network.dropRequest` | Anonymous [src/app/modules/network/network.js:105-108]() | Abort request |
| `network.respondToRequest` | Anonymous [src/app/modules/network/network.js:110-118]() | Inject custom response |
| `network.sendUserRequest` | Anonymous [src/app/modules/network/network.js:27-51]() | Send manual request |
| `network.cancelUserRequest` | Anonymous [src/app/modules/network/network.js:53-65]() | Cancel pending user request |
| `network.bulkContinueRequest` | Anonymous [src/app/modules/network/network.js:18-25]() | Continue multiple requests |

### Event Registration

All event handlers are registered in the `run()` method [src/app/modules/network/network.js:7-119]() via `this.uiEvents.on()`. During shutdown, `stop()` unregisters all events prefixed with `"network."` [src/app/modules/network/network.js:123-127]().

**Sources:** [src/app/modules/network/network.js:7-131]()

---

## Target Management

The Network module automatically attaches request interception to new browser pages (targets) as they are created.

### Target Lifecycle

```mermaid
sequenceDiagram
    participant Browser as "Puppeteer Browser"
    participant Module as "Network Module"
    participant HandleTarget as "handleNewTarget()"
    participant Page as "Puppeteer Page"
    
    Note over Module: Module.run() called
    Module->>Browser: Register 'targetcreated' listener
    Module->>Browser: Get existing targets()
    loop For each existing page target
        Module->>HandleTarget: Attach to existing page
    end
    
    Note over Browser: User navigates, opens new tab
    Browser->>HandleTarget: 'targetcreated' event fires
    HandleTarget->>Page: target.page()
    HandleTarget->>Page: setRequestInterception(true)
    HandleTarget->>Page: Register 'request' listener
    HandleTarget->>Page: Register 'response' listener
    
    Note over Page: Page now has interception enabled
```

### Target Handler Implementation

The `handleNewTarget()` method [src/app/modules/network/network.js:169-178]() performs the following:

1. **Type Check** - Only processes `'page'` type targets (ignores workers, service workers, etc.)
2. **Page Retrieval** - Calls `target.page()` to get Puppeteer page object
3. **Interception Enable** - Calls `page.setRequestInterception(true)` to enable CDP request interception
4. **Event Registration** - Attaches `onRequest` and `onResponse` handlers to page events

This ensures that all pages, including those opened after the module starts, have request interception enabled.

**Sources:** [src/app/modules/network/network.js:169-178]()

---

## Integration with Other Systems

The Network module depends on and integrates with several core system components:

### Dependency Diagram

```mermaid
graph TB
    Network["Network module<br/>(network.js)"]
    
    subgraph Core["Core Infrastructure"]
        SettingsMgr["Settings Manager<br/>(settings-manager.js)"]
        PagesMgr["Pages Manager<br/>(pages-manager.js)"]
        IdMgr["ID Manager<br/>(id-manager.js)"]
        UIEvents["UI Events Bus<br/>(ui-events.js)"]
    end
    
    subgraph Models["Data Models"]
        Request["Request class<br/>(models.js)"]
        Response["Response class<br/>(models.js)"]
    end
    
    subgraph Utils["Utility Functions"]
        HttpSend["httpSend()<br/>(utils.js)"]
        GotSend["gotSend()<br/>(utils.js)"]
        GotToResponse["gotToResponse()<br/>(utils.js)"]
    end
    
    subgraph Browser["Browser Layer"]
        Puppeteer["Puppeteer Browser"]
        Pages["Puppeteer Pages"]
    end
    
    Network -->|reads config| SettingsMgr
    Network -->|gets pageId| PagesMgr
    Network -->|generates IDs| IdMgr
    Network -->|dispatch/subscribe| UIEvents
    
    Network -->|creates instances| Request
    Network -->|creates instances| Response
    
    Network -->|sends fallback requests| HttpSend
    Network -->|sends user requests| GotSend
    Network -->|converts responses| GotToResponse
    
    Network -->|controls| Puppeteer
    Puppeteer -->|manages| Pages
    Pages -->|fires events to| Network
```

### Settings Integration

The module reads configuration from multiple settings paths:

- `network.interceptor.scope` - URL prefixes and resource types to intercept
- `network.interceptor.blockFilters` - Block filter configuration
- `global.variables` - Template variables for request substitution

See [Interception Rules](#4.2) for detailed configuration options and [Settings and Configuration](#9) for the overall settings system.

### Pages Manager Integration

The Pages Manager provides the mapping between Puppeteer page objects and numeric tab IDs. The Network module uses this to:

- Retrieve the page ID for each intercepted request [src/app/modules/network/network.js:190-192]()
- Associate requests with specific tabs in the UI
- Support per-tab filtering in block rules

See [Pages Manager](#11.1) for details on page tracking.

### ID Manager Integration

The ID Manager generates unique sequential IDs for:

- **Request IDs** - `nextRequestId()` for intercepted requests [src/app/modules/network/network.js:215]()
- **User Request IDs** - `nextUserRequestId()` for manually-sent requests [src/app/modules/network/network.js:36]()

These IDs are used throughout the UI to reference specific requests and correlate them with responses.

**Sources:** [src/app/modules/network/network.js:1-253](), [README.md:14-15, 58-62]()

---

