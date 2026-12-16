<!-- source: DeepWiki mcp.deepwiki.com · repo ChiChou/grapefruit · extra page NSURLSession Network Interception · fetched 2026-11-16 -->

# NSURLSession Network Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/droid/hooks/jni.ts](agent/src/droid/hooks/jni.ts)
- [agent/src/fruity/hooks/url/common.ts](agent/src/fruity/hooks/url/common.ts)
- [agent/src/fruity/hooks/url/connection.ts](agent/src/fruity/hooks/url/connection.ts)
- [agent/src/fruity/hooks/url/index.ts](agent/src/fruity/hooks/url/index.ts)
- [agent/src/fruity/hooks/url/lazy.ts](agent/src/fruity/hooks/url/lazy.ts)
- [agent/src/fruity/hooks/url/session.ts](agent/src/fruity/hooks/url/session.ts)
- [agent/src/fruity/hooks/url/websocket.ts](agent/src/fruity/hooks/url/websocket.ts)
- [src/lib/store/nsurl.ts](src/lib/store/nsurl.ts)

</details>



This page covers the iOS agent's network interception subsystem, which instruments `NSURLSession`, `NSURLConnection`, and `NSURLSessionWebSocketTask` to capture HTTP/HTTPS traffic and WebSocket messages from within a target app process.

For information about how captured network events are stored and served via the backend API, see [4.3](). For the GUI component that displays this traffic, see [5.6]().

---

## Module Structure

The interception subsystem lives entirely under `agent/src/fruity/hooks/url/` and is split into five files by concern:

| File | Responsibility |
|------|---------------|
| `index.ts` | Public `start`, `stop`, `status`, `available` API; coordinates all hook installation |
| `common.ts` | Shared `NetworkEvent` types, serialization helpers, request state map, `emitNetworkEvent` |
| `session.ts` | `NSURLSession` task lifecycle hooks: `hookResume`, `hookTaskCompletion`, `hookSessionCreation`, `hookAsyncMethods` |
| `connection.ts` | `NSURLConnection` hooks: `hookConnectionCreation`, `hookAsyncMethods` |
| `websocket.ts` | `NSURLSessionWebSocketTask` send/receive hooks: `hookWebSocketMethods` |
| `lazy.ts` | Lazy delegate class hooking utilities: `hookDelegateClass`, `injectRespondsToSelector` |

Sources: [agent/src/fruity/hooks/url/index.ts:1-110]()

---

## NetworkEvent Union Type

All intercepted network activity is serialized into one of the following event shapes, all sharing a `requestId` and `timestamp` base:

**`NetworkEvent` union type** — defined in `common.ts`:

```
NetworkEvent =
  | RequestWillBeSentEvent   // request start (url, method, headers, body)
  | ResponseReceivedEvent    // HTTP response received (status, headers, mimeType)
  | DataReceivedEvent        // body chunk received (dataLength in bytes)
  | LoadingFinishedEvent     // request completed successfully
  | LoadingFailedEvent       // request failed with NSError
  | MechanismEvent           // describes which API path was used
  | WebSocketMessageEvent    // WS send or receive
```

Each event carries a `requestId` (a UUID string from `NSUUID.UUID().UUIDString()`) that ties all lifecycle events for a single HTTP request together.

`MechanismEvent.mechanism` is a human-readable string such as `"NSURLSessionDataTask (delegate: SomeClass)"` or `"NSURLSessionDownloadTask (completionHandler)"` that identifies how the request was made.

Sources: [agent/src/fruity/hooks/url/common.ts:52-102]()

---

## Serialized Payloads

Events with structured sub-objects use two interfaces for the request and response:

**`SerializedRequest`**

| Field | Type | Source |
|-------|------|--------|
| `url` | `string` | `NSURLRequest.URL().absoluteString()` |
| `method` | `string` | `NSURLRequest.HTTPMethod()` |
| `headers` | `Record<string, string>` | `NSURLRequest.allHTTPHeaderFields()` |
| `body` | `string?` | `NSURLRequest.HTTPBody()` decoded as UTF-8 |

**`SerializedResponse`**

| Field | Type | Source |
|-------|------|--------|
| `url` | `string?` | `NSURLResponse.URL().absoluteString()` |
| `mimeType` | `string?` | `NSURLResponse.MIMEType()` |
| `expectedContentLength` | `number` | `NSURLResponse.expectedContentLength()` |
| `statusCode` | `number?` | `NSHTTPURLResponse.statusCode()` (if HTTP) |
| `headers` | `Record<string, string>?` | `NSHTTPURLResponse.allHeaderFields()` |

Sources: [agent/src/fruity/hooks/url/common.ts:37-51](), [agent/src/fruity/hooks/url/common.ts:152-209]()

---

## Hooking Architecture Overview

**Diagram: Hook entry points and their targets**

```mermaid
graph TD
    start["start()"]
    start --> hookResume_NSCF["hookResume(__NSCFURLSessionTask)"]
    start --> hookResume_NSTask["hookResume(NSURLSessionTask)"]
    start --> hookResume_Local["hookResume(__NSCFLocalSessionTask)"]
    start --> hookTaskCompletion_NSCF["hookTaskCompletion(__NSCFURLSessionTask)"]
    start --> hookTaskCompletion_NS["hookTaskCompletion(NSURLSessionTask)"]
    start --> hookSessionAsyncMethods["hookAsyncMethods() [session.ts]"]
    start --> hookConnectionAsyncMethods["hookAsyncMethods() [connection.ts]"]
    start --> hookWebSocketMethods["hookWebSocketMethods()"]
    start --> hookSessionCreation["hookSessionCreation()"]
    start --> hookConnectionCreation["hookConnectionCreation()"]

    hookResume_NSCF --> delegatePath["-[delegate URLSession:task:didCompleteWithError:] etc"]
    hookSessionCreation --> delegatePath
    hookResume_NSCF -->|"lazy"| hookDelegateClass["hookDelegateClass()"]
    hookResume_NSCF -->|"lazy"| injectRespondsToSelector["injectRespondsToSelector()"]
    hookSessionCreation --> hookDelegateClass
    hookSessionCreation --> injectRespondsToSelector

    hookSessionAsyncMethods --> blockPath["completion block invoke hooking"]
    hookConnectionAsyncMethods --> blockPath
    hookWebSocketMethods --> wsPath["sendMessage: / receiveMessageWithCompletionHandler:"]
```

Sources: [agent/src/fruity/hooks/url/index.ts:54-101]()

---

## Request Identity: `getOrAssignTaskId`

Every `NSURLSessionTask` (or `NSURLConnection`) is assigned a unique request ID using `ObjC.bind`, which attaches arbitrary JavaScript data to an Objective-C object instance.

The `TaskBoundData` interface `{ id?: string }` is stored on the task. The function `getOrAssignTaskId` reads it back if present or generates a new UUID via `nextRequestId()` and binds it before returning.

This ensures that all events for the same task share the same `requestId` regardless of which hook fires first.

Sources: [agent/src/fruity/hooks/url/common.ts:33-35](), [agent/src/fruity/hooks/url/common.ts:142-150](), [agent/src/fruity/hooks/url/common.ts:111-113]()

---

## `hookResume` — Task Start Interception

**File:** `agent/src/fruity/hooks/url/session.ts`

`hookResume` attaches to the `-resume` instance method on the task class. This is the primary entry point for capturing a request as it starts.

**What it does on `onEnter`:**
1. Wraps `args[0]` as an `NSURLSessionTask`.
2. Skips `AVAggregateAssetDownloadTask` instances (media download — not HTTP).
3. **Lazily hooks the delegate**: calls `task.session().delegate()` and passes it to `hookDelegateClass` and `injectRespondsToSelector`. This covers sessions created before the hook was installed.
4. Pre-reads `currentRequest.HTTPBody()` to avoid thread-safety issues with deferred body access.
5. Assigns a request ID via `getOrAssignTaskId`.
6. Emits a `requestWillBeSent` event if the request hasn't been recorded yet.

The hook is installed on whichever classes expose `-resume` on the current iOS version:

| iOS Version | Task class with `-resume` |
|---|---|
| iOS 7 | `__NSCFLocalSessionTask` |
| iOS 8 | `NSURLSessionTask` |
| iOS 9 | `__NSCFURLSessionTask` |
| iOS 14+ | `NSURLSessionTask` |

The `start()` function installs `hookResume` on all available classes to handle all versions.

Sources: [agent/src/fruity/hooks/url/session.ts:163-200](), [agent/src/fruity/hooks/url/index.ts:60-84]()

---

## `hookSessionCreation` — Delegate Hooking at Session Initialization

**File:** `agent/src/fruity/hooks/url/session.ts`

`hookSessionCreation` attaches to `+[NSURLSession sessionWithConfiguration:delegate:delegateQueue:]` (and its `__NSURLSessionLocal` equivalent) to hook delegates at the point the session is created, rather than waiting for the first `resume`.

On `onEnter`, if `args[3]` (the delegate argument) is non-null, it immediately calls `hookDelegateClass` and `injectRespondsToSelector` on that delegate object.

Sources: [agent/src/fruity/hooks/url/session.ts:241-266]()

---

## Lazy Delegate Hooking — `hookDelegateClass` and `injectRespondsToSelector`

**File:** `agent/src/fruity/hooks/url/lazy.ts`

These two functions handle the fact that `NSURLSession` delegates are arbitrary app-defined classes. The hooks must be installed per-class, not per-instance.

### `hookDelegateClass`

Takes a delegate `ObjC.Object` and a `handlers` map of `selector → InvocationListenerCallbacks`. For each selector:
- Looks up the class by `delegate.$className`.
- Checks a `hookedMethods` set keyed by `"ClassName\tSelector"` to avoid double-hooking.
- Calls `getMethodImp` to get the IMP directly (bypasses frida-objc-bridge property accessors).
- Attaches `Interceptor.attach` and records the listener.

### `injectRespondsToSelector`

Some delegates implement `URLSession:dataTask:didReceiveData:` and `URLSession:task:didCompleteWithError:` but **not** `URLSession:dataTask:didReceiveResponse:completionHandler:`. In this case, the URL loading system won't call `didReceiveResponse:completionHandler:` on the delegate, which means the agent never gets notified about the response headers.

`injectRespondsToSelector` patches the delegate class's `-respondsToSelector:` implementation to return `YES` for `URLSession:dataTask:didReceiveResponse:completionHandler:`, causing the system to start delivering that callback. This is only applied if `didReceiveData:` or `didCompleteWithError:` is present but `didReceiveResponse:completionHandler:` is absent.

A `injectedRtsClasses` set prevents the patch from being applied more than once per class. The state is cleared by `reset()` when the tap is stopped.

Sources: [agent/src/fruity/hooks/url/lazy.ts:1-101]()

---

## Delegate Method Handlers

**File:** `agent/src/fruity/hooks/url/session.ts`

The `delegateMethodHandlers` record defines `onEnter` callbacks for the standard `NSURLSessionDelegate` / `NSURLSessionDataDelegate` / `NSURLSessionDownloadDelegate` methods:

| Selector | Action |
|---|---|
| `URLSession:task:willPerformHTTPRedirection:newRequest:completionHandler:` | Finishes current request ID, creates new ID for redirect, emits new `requestWillBeSent` with `redirectResponse` |
| `URLSession:dataTask:didReceiveResponse:completionHandler:` | Records `responseReceived`, notes mechanism with delegate class name |
| `URLSession:dataTask:didReceiveData:` | Records `dataReceived` with chunk bytes |
| `URLSession:task:didCompleteWithError:` | Records `responseReceived` (fallback), then `loadingFailed` or `loadingFinished`; removes request state |
| `URLSession:dataTask:didBecomeDownloadTask:` | Rebinds the request ID from the data task to the newly created download task |
| `URLSession:downloadTask:didWriteData:totalBytesWritten:totalBytesExpectedToWrite:` | Records response (once) and `dataReceived` with byte count |
| `URLSession:downloadTask:didFinishDownloadingToURL:` | Calls `streamFileData` to read the downloaded file and emit its contents as `dataReceived` chunks |

The redirect handler pattern deserves special note: it calls `nextRequestId()` to generate a fresh ID, then rebinds the task to it via `ObjC.bind`, effectively treating the redirect as a new request.

Sources: [agent/src/fruity/hooks/url/session.ts:56-161]()

---

## `hookTaskCompletion` — Fallback Completion Hook

**File:** `agent/src/fruity/hooks/url/session.ts`

Some tasks have neither a delegate nor a completion handler block — for example, tasks created and resumed without either. In this case the delegate and async method hooks never fire for completion.

`hookTaskCompletion` attaches to `-setState:` on the task class. When the new state is `NSURLSessionTaskStateCompleted` (value `3`):
1. It checks `hasRequestState(requestId)` — if the state has already been removed by a delegate or completion handler, it exits (avoiding duplicate events).
2. If still live, it reads `task.response()` and `task.error()` to emit `responseReceived` and `loadingFinished` or `loadingFailed`.

This is a best-effort fallback and only fires once the delegate/CH path hasn't already cleaned up the request state.

Sources: [agent/src/fruity/hooks/url/session.ts:202-239]()

---

## `hookAsyncMethods` — Block-Based Completion Handlers

**File:** `agent/src/fruity/hooks/url/session.ts`

Apps using the block-based `NSURLSession` convenience methods (e.g., `dataTaskWithRequest:completionHandler:`) do not use delegate callbacks. This function hooks those selectors directly.

**Covered selectors and their handler argument index:**

| Selector | Handler Arg Index |
|---|---|
| `dataTaskWithRequest:completionHandler:` | 3 |
| `dataTaskWithURL:completionHandler:` | 3 |
| `downloadTaskWithRequest:completionHandler:` | 3 |
| `downloadTaskWithResumeData:completionHandler:` | 3 |
| `downloadTaskWithURL:completionHandler:` | 3 |
| `uploadTaskWithRequest:fromData:completionHandler:` | 4 |
| `uploadTaskWithRequest:fromFile:completionHandler:` | 4 |

**Block hooking mechanism:**

ObjC blocks are passed as pointers. Their invoke function pointer sits at `blockPtr + 0x10`. The agent:
1. Calls `_Block_copy` on the block pointer to force it onto the heap, making the address stable. The original stack pointer becomes invalid once the runtime copies it internally.
2. Reads `blockPtr.add(0x10).readPointer()` to get the invoke function.
3. Hooks the invoke function via `Interceptor.attach`.
4. In `onLeave` of the outer selector hook, reads the returned task and binds `{ requestId, isDownload }` onto the block via `ObjC.bind`.
5. When the invoke fires, retrieves the bound metadata to emit the correct events (response, data, finished/failed).
6. Calls `_Block_release` to release the extra retain acquired by `_Block_copy`.

A `hookedInvokers` set (keyed by invoke pointer string) ensures each unique block implementation is only attached once.

**Diagram: Block-based completion handler hook flow**

```mermaid
sequenceDiagram
    participant App as "App Code"
    participant NSURLSession as "NSURLSession"
    participant hookSelector as "hookSelector onEnter/onLeave"
    participant hookCompletionInvoke as "hookCompletionInvoke"
    participant common as "common.ts (record*)"

    App->>NSURLSession: "dataTaskWithRequest:completionHandler:"
    NSURLSession->>hookSelector: "onEnter: copy block to heap, hookCompletionInvoke(heapBlock)"
    hookSelector->>hookCompletionInvoke: "attach Interceptor to invokePtr"
    NSURLSession-->>hookSelector: "onLeave: bind {requestId, isDownload} to block"
    hookSelector->>common: "recordRequestWillBeSent, recordMechanism"
    Note over App,NSURLSession: "...request executes..."
    NSURLSession->>hookCompletionInvoke: "invoke(block, data/url, response, error)"
    hookCompletionInvoke->>common: "recordResponseReceived, recordDataReceived, recordLoadingFinished/Failed"
```

Sources: [agent/src/fruity/hooks/url/session.ts:268-416]()

---

## NSURLConnection Interception

**File:** `agent/src/fruity/hooks/url/connection.ts`

The legacy `NSURLConnection` API is covered by two functions parallel to the `NSURLSession` approach:

**`hookConnectionCreation`** — hooks `initWithRequest:delegate:` and `initWithRequest:delegate:startImmediately:`. On `onEnter`, calls `hookDelegateClass` with the delegate argument.

**`hookAsyncMethods` (connection)** — hooks `+[NSURLConnection sendAsynchronousRequest:queue:completionHandler:]`. Like the session version, it hooks the block's invoke function and binds the request ID to the block. Emits `requestWillBeSent` and the mechanism string immediately on entry, then waits for block invocation to emit response/data/finished events.

The delegate method handlers for `NSURLConnection` use the same `getOrAssignConnectionId` helper (backed by `ObjC.bind`) and emit the same event types as the session handlers.

Sources: [agent/src/fruity/hooks/url/connection.ts:1-199]()

---

## WebSocket Interception

**File:** `agent/src/fruity/hooks/url/websocket.ts`

`hookWebSocketMethods` targets `__NSURLSessionWebSocketTask` and `NSURLSessionWebSocketTask` (whichever is available).

**Send path (`sendMessage:completionHandler:`):**
- `onEnter`: calls `recordWebSocketMessage("send", task, message)` immediately to capture the outgoing message while it is still live.
- Also hooks the completion block's invoke to capture send errors, using `ObjC.bind` to snapshot `requestId`, `messageType`, `dataLength`, and `messageText` onto the block before the method returns.

**Receive path (`receiveMessageWithCompletionHandler:`):**
- `onEnter`: binds the task reference to the completion block.
- The invoke hook calls `recordWebSocketMessage("receive", meta.task, message, error)`.

`recordWebSocketMessage` in `common.ts` reads `message.type()` (0 = binary data, 1 = string) and emits a `WebSocketMessageEvent` with the appropriate fields.

WebSocket messages use `task.taskIdentifier().toString()` as the request ID rather than a UUID assigned via `ObjC.bind`, since the task identifier is stable for the lifetime of a WebSocket connection.

Sources: [agent/src/fruity/hooks/url/websocket.ts:1-159](), [agent/src/fruity/hooks/url/common.ts:285-310]()

---

## Request State Lifecycle

The `requestStates` map in `common.ts` (keyed by `requestId`) tracks in-flight request metadata. The `RequestState` interface holds `{ request: NSURLRequest | null, mechanismRecorded?: boolean }`.

**Diagram: RequestState lifecycle across hook functions**

```mermaid
stateDiagram-v2
    [*] --> Active : "getRequestState(requestId) — map entry created"
    Active --> Active : "recordRequestWillBeSent / recordResponseReceived / recordDataReceived"
    Active --> Removed : "recordLoadingFinished → removeRequestState()"
    Active --> Removed : "recordLoadingFailed → removeRequestState()"
    Removed --> [*]
    Active --> CheckFallback : "hookTaskCompletion fires (setState: = 3)"
    CheckFallback --> Active : "hasRequestState() = true → emit events → removeRequestState()"
    CheckFallback --> [*] : "hasRequestState() = false → already handled, skip"
```

Sources: [agent/src/fruity/hooks/url/common.ts:104-139](), [agent/src/fruity/hooks/url/session.ts:202-239]()

---

## Event Emission

All recording functions call `emitNetworkEvent` which calls Frida's `send()` with `{ subject: "nsurl", ...event }`. The binary response body (if any) is sent as the second argument to `send()` — Frida's binary message channel — rather than as part of the JSON payload.

The server-side `NSURLStore.upsert()` method receives these events, applies them to an in-memory `CapturedRequest` object via the `merge()` function, and persists the result to SQLite. Response body bytes are written to a file in the attachments directory. See [4.3]() for details on `NSURLStore`.

Sources: [agent/src/fruity/hooks/url/common.ts:115-121](), [src/lib/store/nsurl.ts:110-165]()

---

## Start / Stop Lifecycle

The public API exported from `index.ts`:

| Function | Behavior |
|---|---|
| `start()` | Guards with `running` flag; installs all hooks; pushes `InvocationListener` handles into the `hooks` array |
| `stop()` | Sets `running = false`; calls `hook.detach()` on every element of `hooks`; clears the array; calls `reset()` from `lazy.ts` to clear `hookedMethods` and `injectedRtsClasses` sets |
| `status()` | Returns `running` boolean |
| `available()` | Returns `ObjC.available` |

The `hooks` array is the shared collection defined in `common.ts`. All hook installation functions push into it so `stop()` can unconditionally detach everything.

Sources: [agent/src/fruity/hooks/url/index.ts:52-109](), [agent/src/fruity/hooks/url/common.ts:109](), [agent/src/fruity/hooks/url/lazy.ts:98-101]()

---

## Full Hook Coverage Map

**Diagram: ObjC classes, selectors, and the agent functions that hook them**

```mermaid
graph LR
    subgraph SessionClasses["NSURLSession Task Classes"]
        NSURLSessionTask["NSURLSessionTask"]
        __NSCFURLSessionTask["__NSCFURLSessionTask"]
        __NSCFLocalSessionTask["__NSCFLocalSessionTask"]
    end

    subgraph SessionFactories["NSURLSession Factory Classes"]
        NSURLSession["NSURLSession"]
        __NSURLSessionLocal["__NSURLSessionLocal"]
    end

    subgraph ConnectionClass["NSURLConnection"]
        NSURLConnection["NSURLConnection"]
    end

    subgraph WebSocketClasses["WebSocket Classes"]
        __NSURLSessionWebSocketTask["__NSURLSessionWebSocketTask"]
        NSURLSessionWebSocketTask["NSURLSessionWebSocketTask"]
    end

    subgraph AgentFunctions["Agent Hook Functions"]
        hookResume["hookResume()\n[-resume]"]
        hookTaskCompletion["hookTaskCompletion()\n[-setState:]"]
        hookSessionCreation["hookSessionCreation()\n[+sessionWithConfiguration:delegate:delegateQueue:]"]
        hookSessionAsync["hookAsyncMethods() [session.ts]\n[dataTaskWith... / uploadTaskWith...]"]
        hookConnectionCreation["hookConnectionCreation()\n[-initWithRequest:delegate:...]"]
        hookConnectionAsync["hookAsyncMethods() [connection.ts]\n[+sendAsynchronousRequest:queue:completionHandler:]"]
        hookWebSocketMethods["hookWebSocketMethods()\n[-sendMessage:completionHandler:]\n[-receiveMessageWithCompletionHandler:]"]
        hookDelegateClass["hookDelegateClass()\nURLSession delegate selectors"]
    end

    NSURLSessionTask --> hookResume
    NSURLSessionTask --> hookTaskCompletion
    __NSCFURLSessionTask --> hookResume
    __NSCFURLSessionTask --> hookTaskCompletion
    __NSCFLocalSessionTask --> hookResume
    NSURLSession --> hookSessionCreation
    NSURLSession --> hookSessionAsync
    __NSURLSessionLocal --> hookSessionCreation
    __NSURLSessionLocal --> hookSessionAsync
    NSURLConnection --> hookConnectionCreation
    NSURLConnection --> hookConnectionAsync
    __NSURLSessionWebSocketTask --> hookWebSocketMethods
    NSURLSessionWebSocketTask --> hookWebSocketMethods
    hookResume --> hookDelegateClass
    hookSessionCreation --> hookDelegateClass
    hookConnectionCreation --> hookDelegateClass
```

Sources: [agent/src/fruity/hooks/url/index.ts:54-101](), [agent/src/fruity/hooks/url/session.ts:163-266](), [agent/src/fruity/hooks/url/connection.ts:98-199](), [agent/src/fruity/hooks/url/websocket.ts:25-159]()

---

