<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page SSE Client Implementation · fetched 2026-11-12 -->

# SSE Client Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/README.md](frontend/README.md)
- [frontend/src/app/agent/chat.tsx](frontend/src/app/agent/chat.tsx)
- [frontend/src/hooks/use-sse.ts](frontend/src/hooks/use-sse.ts)
- [frontend/src/lib/sse-client.ts](frontend/src/lib/sse-client.ts)

</details>



## Purpose and Scope

This document details the frontend SSE streaming implementation for real-time agent communication. It covers the `SSEClient` class (fetch-based SSE client), the `useSSE` React hook wrapper, and connection lifecycle management. For event processing and agent store updates, see page 4.2.2. For chat UI integration, see page 4.2.3. For backend streaming endpoints, see page 3.3.2.

---

## Architecture Overview

The frontend uses a custom fetch-based SSE implementation that provides TypeScript type safety and React integration. The architecture consists of two core layers: the `SSEClient` class and the `useSSE` React hook.

**Diagram: SSE Client Architecture**

```mermaid
graph TB
    subgraph "React Layer"
        Component["React Component"]
        useSSE["useSSE()<br/>frontend/src/hooks/use-sse.ts"]
    end
    
    subgraph "Core SSE Client"
        SSEClient["SSEClient<br/>frontend/src/lib/sse-client.ts"]
        options["SSEOptions<br/>url, headers, timeout"]
        handlers["SSEEventHandlers<br/>onData, onOpen, onClose, onError, onStateChange"]
        readyState["readyState: SSEReadyState<br/>CONNECTING | OPEN | CLOSED"]
        abortController["AbortController"]
    end
    
    subgraph "Fetch API"
        fetch["fetch(url, {method: 'POST'})"]
        response["Response"]
        readableStream["ReadableStream<Uint8Array>"]
        reader["ReadableStreamReader"]
    end
    
    subgraph "Backend"
        agentStream["/api/v1/agent/stream"]
    end
    
    Component -->|"configure & connect"| useSSE
    useSSE -->|"manages lifecycle"| SSEClient
    SSEClient --> options
    SSEClient --> handlers
    SSEClient --> readyState
    SSEClient --> abortController
    
    SSEClient -->|"POST with body"| fetch
    fetch --> agentStream
    agentStream --> response
    response --> readableStream
    readableStream --> reader
    reader -->|"decoded events"| SSEClient
    SSEClient -->|"parsed SSEData"| handlers
    handlers -->|"callback"| useSSE
    useSSE -->|"state update"| Component
```

**Sources:** [frontend/src/hooks/use-sse.ts:1-92](), [frontend/src/lib/sse-client.ts:1-257]()

### SSEReadyState Enum

The `SSEReadyState` enum defines three connection states:

| State | Value | Description | Transitions |
|-------|-------|-------------|-------------|
| `CONNECTING` | 0 | Connection handshake in progress | Initial state after `connect()` called |
| `OPEN` | 1 | Connection active, receiving events | After successful handshake |
| `CLOSED` | 2 | Connection terminated or idle | After timeout, error, or `close()` |

**Sources:** [frontend/src/lib/sse-client.ts:33-37]()

---

## SSEClient Class

The `SSEClient` class at [frontend/src/lib/sse-client.ts:39-257]() implements SSE using the Fetch API with `ReadableStream`, avoiding limitations of the native `EventSource` API (no custom headers, no POST support).

### Class Structure

**Diagram: SSEClient Class Members**

```mermaid
classDiagram
    class SSEClient {
        -options: Required~SSEOptions~
        -currentBody?: BodyInit
        -handlers: SSEEventHandlers
        -readyState: SSEReadyState
        -abortController: AbortController | null
        
        +constructor(options, handlers?)
        +connect(body?: BodyInit) Promise~void~
        +close() void
        +destroy() void
        +get state() SSEReadyState
        
        -startConnection() Promise~void~
        -readStream(body: ReadableStream) Promise~void~
        -processEvent(eventBlock: string) void
        -setReadyState(newState: SSEReadyState) void
        -resolveOptions(options: SSEOptions) Required~SSEOptions~
    }
    
    class SSEOptions {
        +url: string
        +headers?: Record~string, string~
        +timeout?: number
        +fetchOptions?: RequestInit
    }
    
    class SSEEventHandlers {
        +onData?(data: SSEData) void
        +onOpen?() void
        +onError?(error: Error) void
        +onClose?() void
        +onStateChange?(state: SSEReadyState) void
    }
    
    SSEClient --> SSEOptions
    SSEClient --> SSEEventHandlers
```

**Sources:** [frontend/src/lib/sse-client.ts:39-68]()

### Constructor and Initialization

The `SSEClient` constructor at [frontend/src/lib/sse-client.ts:56-59]() accepts:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `options` | `SSEOptions` | Connection configuration (url, headers, timeout) |
| `handlers` | `SSEEventHandlers` | Optional event callbacks |

The `resolveOptions` method at [frontend/src/lib/sse-client.ts:61-68]() applies defaults:
- `timeout`: 30,000ms (30 seconds)
- `headers`: Empty object if not provided
- `fetchOptions`: Empty object if not provided

**Sources:** [frontend/src/lib/sse-client.ts:56-68]()

### Connection Establishment

The `connect` method at [frontend/src/lib/sse-client.ts:73-88]() initiates the connection:

1. Prevents duplicate connections (returns early if `CONNECTING` or `OPEN`)
2. Stores request body in `currentBody`
3. Transitions to `CONNECTING` state
4. Creates new `AbortController`
5. Calls `startConnection()` asynchronously

**Sources:** [frontend/src/lib/sse-client.ts:73-88]()

### Fetch API Request

The `startConnection` method at [frontend/src/lib/sse-client.ts:93-151]() performs the HTTP handshake:

**Diagram: Connection Sequence**

```mermaid
sequenceDiagram
    participant Client as SSEClient
    participant AC as AbortController
    participant Fetch as fetch()
    participant Backend as /api/v1/agent/stream
    
    Client->>AC: new AbortController()
    Client->>Client: setTimeout(timeout)
    Client->>Fetch: POST url with body
    Note over Fetch: Headers:<br/>Accept: text/event-stream<br/>Cache-Control: no-cache<br/>Content-Type: application/json
    Fetch->>Backend: HTTP POST
    Backend-->>Fetch: 200 OK + ReadableStream
    Fetch-->>Client: Response object
    
    alt Response OK
        Client->>Client: setReadyState(OPEN)
        Client->>Client: handlers.onOpen()
        Client->>Client: readStream(response.body)
    else HTTP Error
        Client->>Client: setReadyState(CLOSED)
        Client->>Client: handlers.onError(error)
    end
```

**Headers sent:**

| Header | Value | Purpose |
|--------|-------|---------|
| `Accept` | `text/event-stream` | Indicate SSE protocol expected |
| `Cache-Control` | `no-cache` | Prevent proxy/browser caching |
| `Content-Type` | `application/json` | Request body format |

**Sources:** [frontend/src/lib/sse-client.ts:93-151]()

### Stream Reading and Event Parsing

The `readStream` method at [frontend/src/lib/sse-client.ts:156-192]() processes the response stream:

**Diagram: Stream Processing Pipeline**

```mermaid
graph LR
    subgraph "Input"
        stream["ReadableStream&lt;Uint8Array&gt;"]
    end
    
    subgraph "Stream Reading"
        reader["reader.read()"]
        decoder["TextDecoder.decode()"]
        buffer["String buffer"]
    end
    
    subgraph "Event Extraction"
        split["buffer.indexOf('\\n\\n')"]
        extract["Extract event block"]
        remainder["Update buffer"]
    end
    
    subgraph "Event Parsing"
        processEvent["processEvent(eventBlock)"]
        parseData["Extract 'data:' lines"]
        parseJSON["best-effort-json-parser"]
    end
    
    subgraph "Output"
        onData["handlers.onData(SSEData)"]
    end
    
    stream --> reader
    reader --> decoder
    decoder --> buffer
    buffer --> split
    split --> extract
    extract --> processEvent
    processEvent --> parseData
    parseData --> parseJSON
    parseJSON --> onData
    extract --> remainder
    remainder --> buffer
```

**Implementation details:**

1. **Stream Reading** [frontend/src/lib/sse-client.ts:157-169](): Obtains `ReadableStreamReader`, reads chunks
2. **Text Decoding** [frontend/src/lib/sse-client.ts:158-171](): Uses `TextDecoder` with `{stream: true}` for multi-byte character handling
3. **Buffering** [frontend/src/lib/sse-client.ts:159-171](): Accumulates decoded text in string buffer
4. **Event Extraction** [frontend/src/lib/sse-client.ts:174-184](): Splits on `\n\n` delimiter, processes complete events
5. **Event Processing** [frontend/src/lib/sse-client.ts:180](): Calls `processEvent()` for each complete block

**Sources:** [frontend/src/lib/sse-client.ts:156-192]()

### Event Parsing Logic

The `processEvent` method at [frontend/src/lib/sse-client.ts:197-224]() parses SSE event blocks:

**Processing steps:**

1. **Line Splitting** [frontend/src/lib/sse-client.ts:198](): Splits event block by `\n`
2. **Data Extraction** [frontend/src/lib/sse-client.ts:201-206](): Extracts lines starting with `data:`, concatenates multi-line data
3. **JSON Parsing** [frontend/src/lib/sse-client.ts:214](): Uses `best-effort-json-parser` for resilient parsing
4. **Handler Invocation** [frontend/src/lib/sse-client.ts:217-219](): Calls `onData` with parsed `SSEData` object

**Example SSE event:**

```
data: {"type": "MESSAGE_CHUNK", "content": "Hello"}
data: {"chunk": " world"}

```

The method concatenates multi-line `data:` fields before parsing, then removes trailing newline at [frontend/src/lib/sse-client.ts:211]().

**Error handling:** JSON parse errors are logged to console at [frontend/src/lib/sse-client.ts:220-223]() but don't terminate the connection, allowing recovery from transient issues.

**Sources:** [frontend/src/lib/sse-client.ts:197-224]()

### Connection Cleanup

The `close` method at [frontend/src/lib/sse-client.ts:236-245]() terminates the connection:

1. Transitions to `CLOSED` state via `setReadyState`
2. Aborts active `AbortController` (cancels fetch and timeouts)
3. Invokes `onClose` handler

The `destroy` method at [frontend/src/lib/sse-client.ts:250-253]() additionally clears all handlers, preparing the instance for garbage collection.

**Sources:** [frontend/src/lib/sse-client.ts:236-253]()

---

## useSSE React Hook

The `useSSE` hook at [frontend/src/hooks/use-sse.ts:29-89]() wraps `SSEClient` with React lifecycle management and state synchronization.

### Type Definitions

**Diagram: useSSE Hook Interface**

```mermaid
classDiagram
    class UseSSEOptions {
        <<interface>>
        +url: string
        +headers?: Record~string, string~
        +timeout?: number
        +fetchOptions?: RequestInit
        +handlers?: SSEEventHandlers
        +autoConnect?: boolean
        +body?: BodyInit
    }
    
    class UseSSEReturn {
        <<interface>>
        +isStreaming: boolean
        +connect(body?: BodyInit) Promise~void~
        +close() void
    }
    
    class useSSE {
        <<function>>
        (options: UseSSEOptions) UseSSEReturn
    }
    
    useSSE --> UseSSEOptions
    useSSE --> UseSSEReturn
```

**Sources:** [frontend/src/hooks/use-sse.ts:8-24]()

### Ref-Based Handler Pattern

The hook implements a ref pattern to prevent stale closures when handlers change:

**Diagram: Handler Update Flow**

```mermaid
graph TB
    subgraph "Component Re-render"
        newHandlers["New handlers object"]
    end
    
    subgraph "useSSE Hook"
        handlersRef["handlersRef.current<br/>useRef(handlers)"]
        useEffect["useEffect(() => {<br/>  handlersRef.current = handlers<br/>}, [handlers])"]
    end
    
    subgraph "SSEClient (created once)"
        clientRef["clientRef.current"]
        wrapperOnData["Wrapper: (data) => {<br/>  handlersRef.current?.onData?.(data)<br/>}"]
        wrapperOnError["Wrapper: (err) => {<br/>  handlersRef.current?.onError?.(err)<br/>}"]
    end
    
    newHandlers --> useEffect
    useEffect --> handlersRef
    handlersRef -.->|"always uses latest"| wrapperOnData
    handlersRef -.->|"always uses latest"| wrapperOnError
    
    clientRef --> wrapperOnData
    clientRef --> wrapperOnError
```

**Implementation at [frontend/src/hooks/use-sse.ts:36-68]():**

1. **Client Creation** [frontend/src/hooks/use-sse.ts:52-68](): Creates `SSEClient` once with wrapper handlers
2. **Wrapper Handlers**: Each wrapper calls `handlersRef.current?.handlerName?.()`
3. **Ref Update** [frontend/src/hooks/use-sse.ts:40-42](): `useEffect` updates `handlersRef.current` when handlers change
4. **No Recreation**: Client instance persists across re-renders, avoiding reconnections

This pattern ensures that `SSEClient` always invokes the latest handlers without recreating the client instance.

**Sources:** [frontend/src/hooks/use-sse.ts:36-68]()

### State Synchronization

The hook exposes `isStreaming` boolean state derived from `SSEReadyState`:

**State calculation at [frontend/src/hooks/use-sse.ts:45-49]():**

```typescript
const handleStateChange = useCallback((state: SSEReadyState) => {
  setIsStreaming(
    state === SSEReadyState.OPEN || state === SSEReadyState.CONNECTING,
  );
}, []);
```

| SSEReadyState | isStreaming | UI Implication |
|---------------|-------------|----------------|
| `CONNECTING` | `true` | Show loading indicator |
| `OPEN` | `true` | Show loading indicator, disable input |
| `CLOSED` | `false` | Enable input, hide loading |

**Sources:** [frontend/src/hooks/use-sse.ts:45-49]()

### Exposed Methods

The hook returns two methods at [frontend/src/hooks/use-sse.ts:70-88]():

| Method | Signature | Implementation |
|--------|-----------|----------------|
| `connect` | `(body?: BodyInit) => Promise<void>` | Calls `clientRef.current.connect(body)` |
| `close` | `() => void` | Calls `clientRef.current.close()` |

The `connect` method uses `useCallback` with `body` dependency, allowing the same client to make multiple requests with different bodies.

**Sources:** [frontend/src/hooks/use-sse.ts:70-88]()

---

## Connection Lifecycle

### State Machine

**Diagram: SSEReadyState Transitions**

```mermaid
stateDiagram-v2
    [*] --> CLOSED: SSEClient constructed
    CLOSED --> CONNECTING: connect(body) called
    CONNECTING --> OPEN: HTTP 200 + ReadableStream
    CONNECTING --> CLOSED: Timeout (30s default)
    CONNECTING --> CLOSED: HTTP error (4xx/5xx)
    CONNECTING --> CLOSED: Network error
    OPEN --> CLOSED: ReadableStream ends (done=true)
    OPEN --> CLOSED: close() called
    OPEN --> CLOSED: AbortController aborted
    OPEN --> CLOSED: Stream read error
    CLOSED --> CONNECTING: connect(body) called again
    CLOSED --> [*]: destroy() called
    
    note right of CONNECTING
        setReadyState(CONNECTING)
        new AbortController()
        setTimeout(timeout)
        fetch() in progress
    end note
    
    note right of OPEN
        setReadyState(OPEN)
        handlers.onOpen() invoked
        readStream() processing
        handlers.onData() for each event
    end note
    
    note right of CLOSED
        setReadyState(CLOSED)
        handlers.onClose() or onError()
        AbortController aborted
    end note
```

**Sources:** [frontend/src/lib/sse-client.ts:49-54](), [frontend/src/lib/sse-client.ts:73-151](), [frontend/src/lib/sse-client.ts:236-245]()

### AbortController Integration

The client uses `AbortController` at [frontend/src/lib/sse-client.ts:44]() for request cancellation:

**Cancellation scenarios:**

1. **Handshake Timeout** [frontend/src/lib/sse-client.ts:95-98](): Aborts if no response within `timeout` (default 30s)
2. **Manual Close** [frontend/src/lib/sse-client.ts:239-241](): User calls `close()` method
3. **Connection Superseded** [frontend/src/lib/sse-client.ts:73-79](): Calling `connect()` while `CONNECTING` or `OPEN` prevents duplicate

**Abort handling at [frontend/src/lib/sse-client.ts:134-145]():**

```mermaid
graph TD
    abort["AbortError caught"]
    checkTimeout{"didTimeout?"}
    timeoutError["handlers.onError(<br/>new Error('Handshake timeout'))"]
    normalClose["handlers.onClose()"]
    
    abort --> checkTimeout
    checkTimeout -->|"Yes"| timeoutError
    checkTimeout -->|"No"| normalClose
```

The distinction allows the UI to display appropriate messages (timeout error vs. user-initiated close).

**Sources:** [frontend/src/lib/sse-client.ts:44](), [frontend/src/lib/sse-client.ts:83](), [frontend/src/lib/sse-client.ts:95-98](), [frontend/src/lib/sse-client.ts:134-145]()

---

## Error Handling

### Error Types and Handling

The client handles multiple error scenarios at different stages:

**Diagram: Error Handling Flow**

```mermaid
graph TD
    connect["connect(body) called"]
    startConnection["startConnection()"]
    
    subgraph "Handshake Phase"
        timeout{"Timeout?<br/>(30s default)"}
        httpError{"HTTP error?<br/>(status not OK)"}
        noBody{"No response<br/>body?"}
    end
    
    subgraph "Streaming Phase"
        streamError{"Stream<br/>read error?"}
        parseError{"JSON parse<br/>error?"}
    end
    
    subgraph "Error Handlers"
        onErrorTimeout["onError(Error('Handshake timeout'))"]
        onErrorHTTP["onError(Error('HTTP {status}'))"]
        onErrorEmpty["onError(Error('Response body is empty'))"]
        onErrorStream["onError(streamError)"]
        consoleWarn["console.warn('Failed to parse SSE message')"]
    end
    
    connect --> startConnection
    startConnection --> timeout
    timeout -->|"Yes"| onErrorTimeout
    timeout -->|"No"| httpError
    httpError -->|"Yes"| onErrorHTTP
    httpError -->|"No"| noBody
    noBody -->|"Yes"| onErrorEmpty
    noBody -->|"No"| streamError
    streamError -->|"Yes"| onErrorStream
    streamError -->|"No"| parseError
    parseError -->|"Yes"| consoleWarn
    parseError -->|"No, continue"| streamError
```

**Error handling table:**

| Error Type | Detection | State Transition | Handler Called | Connection State |
|------------|-----------|------------------|----------------|------------------|
| Handshake timeout | `setTimeout` fires before response | → `CLOSED` | `onError` | Terminated |
| HTTP error | `!response.ok` | → `CLOSED` | `onError` | Terminated |
| Empty body | `!response.body` | → `CLOSED` | `onError` | Terminated |
| Stream read error | `reader.read()` throws | → `CLOSED` | `onError` | Terminated |
| JSON parse error | `parse()` throws | No change | None (logged) | Continues |

**Sources:** [frontend/src/lib/sse-client.ts:95-98](), [frontend/src/lib/sse-client.ts:116-150](), [frontend/src/lib/sse-client.ts:186-188](), [frontend/src/lib/sse-client.ts:220-223]()

### Timeout Configuration

The default timeout at [frontend/src/lib/sse-client.ts:64]() is 30,000ms (30 seconds). This can be overridden via `SSEOptions.timeout`.

**Timeout mechanism:**

1. `setTimeout` created at connection start [frontend/src/lib/sse-client.ts:95-98]()
2. Timer fires if handshake doesn't complete
3. `AbortController.abort()` cancels fetch
4. `didTimeout` flag distinguishes timeout from other aborts
5. `onError` invoked with "Handshake timeout" message

**Sources:** [frontend/src/lib/sse-client.ts:64](), [frontend/src/lib/sse-client.ts:95-98](), [frontend/src/lib/sse-client.ts:136-139]()

---

## Real-time UI Updates

### ScrollContainer Auto-scroll

The `ScrollContainer` component provides smart auto-scrolling for streaming content at [frontend/src/components/valuecell/scroll/scroll-container.tsx:18-96]():

```mermaid
graph TB
    subgraph "ScrollContainer"
        OSComponent["OverlayScrollbarsComponent"]
        instance["OverlayScrollbars instance"]
        viewport["Viewport element"]
    end
    
    subgraph "Smart Scroll Logic"
        wasNearBottom["wasNearBottomRef<br/>Tracks previous position"]
        isNearBottom["isNearBottom()<br/>Check current position"]
        threshold["50px threshold"]
    end
    
    subgraph "Triggers"
        scrollEvent["scroll event"]
        childrenChange["children prop change"]
    end
    
    scrollEvent --> isNearBottom
    isNearBottom --> wasNearBottom
    
    childrenChange --> wasNearBottom
    wasNearBottom -->|"was near bottom"| viewport
    viewport -->|"scrollTo({ top, behavior: 'smooth' })"| viewport
    
    threshold --> isNearBottom
```

**Sources:** [frontend/src/components/valuecell/scroll/scroll-container.tsx:1-97]()

### Auto-scroll Behavior

The component implements "smart scroll" logic:

1. **Position Tracking**: Monitors scroll position on every scroll event
2. **Bottom Detection**: User is "near bottom" if within 50px of scroll end
3. **Conditional Scroll**: Only auto-scrolls if user was near bottom when content updated
4. **Smooth Animation**: Uses `behavior: 'smooth'` for visual continuity

This prevents auto-scroll from interrupting users who have scrolled up to read previous messages.

**Sources:** [frontend/src/components/valuecell/scroll/scroll-container.tsx:26-75]()

---

## Integration with Agent Chat

### Usage Pattern in Agent Components

Agent chat components use `useSSE` to stream responses:

```mermaid
sequenceDiagram
    participant User
    participant Chat as AgentChat Component
    participant Hook as useSSE Hook
    participant Client as SSEClient
    participant API as Backend /api/v1/agent/stream
    
    User->>Chat: Type message
    Chat->>Chat: Prepare request body
    Chat->>Hook: connect(body)
    Hook->>Client: connect(body)
    Client->>API: POST with body
    API-->>Client: 200 OK, start stream
    Client-->>Hook: onOpen()
    Hook-->>Chat: isStreaming = true
    
    loop For each SSE event
        API-->>Client: data: {...}
        Client->>Client: parse event
        Client-->>Hook: onData(parsedData)
        Hook-->>Chat: Handler callback
        Chat->>Chat: Update message state
        Chat->>Chat: Trigger re-render
    end
    
    API-->>Client: Stream ends
    Client-->>Hook: onClose()
    Hook-->>Chat: isStreaming = false
```

**Sources:** [frontend/src/app/agent/chat.tsx:6-23]()

### Handler Implementation

Components typically implement these handlers:

| Handler | Typical Implementation |
|---------|----------------------|
| `onData` | Parse event type, update message list, handle tool calls |
| `onOpen` | Show "connecting" indicator, prepare UI |
| `onClose` | Finalize message, enable input, update status |
| `onError` | Display error message, allow retry |

The `onData` handler receives typed `SSEData` objects matching the backend's `BaseResponse` event types (MESSAGE_CHUNK, TOOL_CALL, COMPONENT_GENERATOR, DONE).

**Sources:** [frontend/src/hooks/use-sse.ts:20-30]()

### Connection Lifecycle Example

The typical flow in a chat component:

1. **User Input**: User submits message
2. **Prepare Body**: Create JSON request body with conversation context
3. **Connect**: Call `connect(body)` from `useSSE`
4. **Stream Events**: Handle incoming events via `onData`
5. **Completion**: Receive DONE event, `onClose` invoked
6. **Cleanup**: Connection automatically closed

The component uses `isStreaming` to disable input during active streaming and show loading indicators.

**Sources:** [frontend/src/hooks/use-sse.ts:17-89]()

---

