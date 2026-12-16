<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · extra page CDP Domains Overview · fetched 2026-11-19 -->

# CDP Domains Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Notification.zig](src/Notification.zig)
- [src/server/cdp/CDP.zig](src/server/cdp/CDP.zig)
- [src/server/cdp/domains/browser.zig](src/server/cdp/domains/browser.zig)
- [src/server/cdp/domains/lp.zig](src/server/cdp/domains/lp.zig)
- [src/server/cdp/domains/page.zig](src/server/cdp/domains/page.zig)
- [src/server/cdp/domains/runtime.zig](src/server/cdp/domains/runtime.zig)
- [src/server/cdp/domains/target.zig](src/server/cdp/domains/target.zig)

</details>



## Purpose and Scope

This document details the architecture and implementation of the Chrome DevTools Protocol (CDP) domains within Lightpanda. It covers the organization of domains, command processing patterns, notification event integration, arena lifecycle management for memory, and the unique custom `lp` domain enhancing Lightpanda’s introspection and automation capabilities.

CDP domains encapsulate browser features such as DOM probing, network monitoring, runtime evaluation, page navigation, and target management. They serve as modular units that map incoming protocol commands into browser core operations, and dispatch asynchronous notifications.

For broader CDP server internals and message transport, see page 5.1.1. For domain-specific deep dives, see pages 5.1.3 through 5.1.5.

---

## Domain Architecture

Lightpanda organizes CDP functionality into discrete domain modules located under `src/server/cdp/domains/`. Incoming CDP commands, identified by a dotted "DomainName.Method" string, are dispatched to their respective domain handler based on domain name prefixes.

### Domain Routing Mechanism

The `dispatchCommand` function in `src/server/cdp/CDP.zig` efficiently routes messages by matching the domain name prefix substring length, progressively refining matches into the domain handler call:

```mermaid
flowchart TD
    A["Incoming CDP Message<br>(JSON over WebSocket)"]
    B["Parse JSON and extract<br>method field (e.g. Page.navigate)"]
    C["Split method at '.'<br>Extract domain prefix and action"]
    D["dispatchCommand()"]
    E2[/"2-char match: 'LP'"/]
    E3[/"3-char match: 'DOM','Log','CSS'"/]
    E4[/"4-char match: 'Page'"/]
    E5[/"5-char match: 'Fetch','Input'"/]
    E6[/"6-char match: 'Target'"/]
    E7[/"7-char match: 'Browser','Runtime','Network','Storage'"/]
    E8[/"8-char match: 'Security'"/]
    E9[/"9-char match: 'Emulation','Inspector'"/]
    E11[/"11-char match: 'Performance'"/]
    E13[/"13-char match: 'Accessibility'"/]
    FH["Domain Handler (processMessage)"]
    ER["error.UnknownDomain"]

    A --> B --> C --> D
    D -->|2-char| E2 --> FH
    D -->|3-char| E3 --> FH
    D -->|4-char| E4 --> FH
    D -->|5-char| E5 --> FH
    D -->|6-char| E6 --> FH
    D -->|7-char| E7 --> FH
    D -->|8-char| E8 --> FH
    D -->|9-char| E9 --> FH
    D -->|11-char| E11 --> FH
    D -->|13-char| E13 --> FH
    D -->|no match| ER
```

This matching uses `@bitCast(uN, domain_prefix)` to cast the domain substring to integers, enabling constant-time switch dispatch [src/server/cdp/CDP.zig:212-270]().

### Domain Modules and Files

Each CDP domain is a Zig module named after its domain prefix, implementing a `processMessage` function. The prominent domains and their source files include:

| Domain         | Source File                        | Notes                         |
|----------------|----------------------------------|-------------------------------|
| DOM            | `src/server/cdp/domains/dom.zig`   | Node registry, DOM manipulation |
| Page           | `src/server/cdp/domains/page.zig`  | Navigation, lifecycle events  |
| Target         | `src/server/cdp/domains/target.zig`| Target and context management |
| Network        | `src/server/cdp/domains/network.zig`| Network requests and events  |
| Fetch          | `src/server/cdp/domains/fetch.zig` | Request interception          |
| Input          | `src/server/cdp/domains/input.zig` | Input event simulation        |
| Runtime        | `src/server/cdp/domains/runtime.zig`| JS runtime integration       |
| Browser        | `src/server/cdp/domains/browser.zig`| Browser-level commands       |
| LP (custom)    | `src/server/cdp/domains/lp.zig`     | Lightpanda extensions        |
| Security       | `src/server/cdp/domains/security.zig`| Security-related commands   |

The dispatcher invokes the `processMessage` function in the appropriate domain module to parse, handle, and respond to commands [src/server/cdp/CDP.zig:212-274]().

Sources:
- [src/server/cdp/CDP.zig:212-274]()
- [src/server/cdp/domains/dom.zig:1-33]()
- [src/server/cdp/domains/page.zig:20-37]()
- [src/server/cdp/domains/target.zig:19-29]()
- [src/server/cdp/domains/browser.zig:19-21]()

---

## Command Processing Pattern

### Command Structure

All CDP commands are processed through a generic `Command` struct template defined in `src/server/cdp/CDP.zig`. This struct encapsulates:

- An arena allocator (`arena`) for temporary memory during processing.
- Reference to the overall CDP instance (`cdp`).
- Optional `browser_context` pointer to the current browsing context.
- Input data parsed from the incoming message, including the action string and untyped JSON params.
- Methods for parameter parsing (`params`), sending results (`sendResult`), errors (`sendError`), and emitting events (`sendEvent`).

A simplified UML representation:

```mermaid
classDiagram
    class Command {
        +arena: Allocator
        +cdp: *CDP
        +browser_context: ?*BrowserContext
        +input: Input
        +paramParse(T) T
        +sendResult(result, opts)
        +sendError(code, message, opts)
        +sendEvent(method, params, opts)
    }
    class Input {
        +id: ?i64
        +action: string
        +session_id: ?string
        +params: ?RawJSON
    }
```

The `Command.input.action` string is the per-domain method name (e.g., `"navigate"` in `"Page.navigate"`), which `processMessage` parses into an enum of valid commands.

Sources:
- [src/server/cdp/CDP.zig:783-853]()

### Message Processing Lifecycle

Commands are processed using a scoped arena allocator, `message_arena`, that is reset after each processed message to efficiently free temporary allocations:

```mermaid
sequenceDiagram
    participant Client
    participant CDPServer as "CDP"
    participant DomainHandler
    participant BrowserCore
    
    Client->>CDPServer: Send CDP message
    CDPServer->>CDPServer: Reset message_arena
    CDPServer->>DomainHandler: dispatchCommand(command)
    DomainHandler->>CDPServer: parse params using arena
    DomainHandler->>BrowserCore: execute command
    BrowserCore-->>DomainHandler: command result
    DomainHandler->>Client: sendResult/sendError
    CDPServer->>CDPServer: reset message_arena
```

The reset retains a small buffer (16 KB) for efficiency, avoiding repeated allocations [src/server/cdp/CDP.zig:116-126,140-164]().

---

## Domain Implementation Pattern

Each domain's `processMessage` function follows a similar structure:

```zig
pub fn processMessage(cmd: *CDP.Command) !void {
    const action = std.meta.stringToEnum(enum {
        enable,
        getDocument,
        navigate,
        // ...
    }, cmd.input.action) orelse return error.UnknownMethod;

    switch (action) {
        .enable => return cmd.sendResult(null, .{}),
        .getDocument => return getDocument(cmd),
        .navigate => return navigate(cmd),
        // ...
    }
}
```

This pattern parses the action string statically into an enum, ensuring strong typing and exhaustive handling. Unknown actions return a protocol error.

### Command Handlers

Handlers receive the `cmd` parameter providing access to:

- The message arena allocator `cmd.arena` for transient allocations.
- Typed parsed parameters via `cmd.params(StructType)`.
- The optional `cmd.browser_context` for state and behaviors.
- Methods to send responses or errors.

Example from DOM domain:

```zig
fn getDocument(cmd: *CDP.Command) !void {
    const Params = struct {
        depth: i32 = 3,
        pierce: bool = false,
    };
    const params = try cmd.params(Params) orelse Params{};

    const bc = cmd.browser_context orelse return error.BrowserContextNotLoaded;
    const page = bc.session.currentPage() orelse return error.PageNotLoaded;

    const node = try bc.node_registry.register(page.window._document.asNode());
    return cmd.sendResult(.{ .root = bc.nodeWriter(node, .{ .depth = params.depth }) }, .{});
}
```

Sources:
- [src/server/cdp/domains/dom.zig:34-72]()
- [src/server/cdp/domains/page.zig:38-81]()

---

## Arena Lifecycle Management

CDP uses multiple arenas to optimize memory usage over different lifecycles:

```mermaid
graph TD
    subgraph CDP_Instance
        message_arena["message_arena<br>ArenaAllocator"]
        notification_arena["notification_arena<br>ArenaAllocator"]
        frame_arena["frame_arena<br>ArenaAllocator"]
        browser_context_arena["browser_context_arena<br>ArenaAllocator"]
    end
    
    subgraph LifecycleScopes
        MSG["Per-message: reset after command"]
        NOTIF["Per-notification: reset after notification"]
        FRAME["Per-frame navigation lifetime"]
        BC["Per-browser-context lifetime"]
    end
    
    message_arena -.-> MSG
    notification_arena -.-> NOTIF
    frame_arena -.-> FRAME
    browser_context_arena -.-> BC
```

| Arena                    | Declared at                     | Reset at                           | Purpose                                                              |
|--------------------------|--------------------------------|-----------------------------------|----------------------------------------------------------------------|
| `message_arena`           | `src/server/cdp/CDP.zig:86-88` | After each command processing     | Parsing parameters and generating responses                          |
| `notification_arena`      | `src/server/cdp/CDP.zig:89-91` | After each notification handler   | Allocations valid during event emission                              |
| `frame_arena`             | `src/server/cdp/CDP.zig:94-96` | Per page navigation lifetime      | DOM node registries, HTTP capture buffers during one navigation     |
| `browser_context_arena`   | `src/server/cdp/CDP.zig:98-100`| Until context disposal            | Persistent data associated with the browser context lifecycle       |

For example, `message_arena` resets before and after each command, retaining a 16KB buffer for efficiency. `notification_arena` persists during event dispatch, allowing domains to allocate memory for async notifications safely.

`frame_arena` backs the node registry and HTTP capture buffers that need to survive multiple commands but only for the current page/frame navigation.

When navigating to a new page, `frame_arena` is reset with a larger 512KB retain threshold to effectively clear previous page data.

Sources:
- [src/server/cdp/CDP.zig:71-101]()
- [src/server/cdp/CDP.zig:122-126]()
- [src/server/cdp/CDP.zig:584-665]()
- [src/server/cdp/domains/page.zig:295-305]()

---

## Notification System

The CDP system integrates with the browser's internal notification framework (`Notification.zig`) to dispatch internal browser events up to protocol clients asynchronously.

### Notification Registration

During `BrowserContext.init()`, callbacks are registered for various internal events:

| Notification Event          | BrowserContext Callback               | Domain Handler Called                 |
|----------------------------|-------------------------------------|-------------------------------------|
| `page_navigate`             | `onPageNavigate`                     | `page.zig: pageNavigate`             |
| `page_navigated`            | `onPageNavigated`                    | `page.zig: pageNavigated`            |
| `http_request_start`        | `onHttpRequestStart`                 | `network.zig: httpRequestStart`      |
| `http_request_intercept`    | `onHttpRequestIntercept`             | `fetch.zig: requestIntercept`        |
| `http_response_headers_done`| `onHttpResponseHeadersDone`          | `network.zig: httpResponseHeadersDone` |
| `http_request_auth_required`| `onHttpRequestAuthRequired`          | `network.zig: httpRequestAuthRequired`|

These handlers use the `notification_arena` to allocate any needed temporary objects during event processing before sending CDP event notifications [src/server/cdp/CDP.zig:430-435,580-665]().

---

## The Custom LP Domain

Lightpanda extends CDP with an `lp` domain, implemented in `src/server/cdp/domains/lp.zig`. This domain provides advanced browser introspection and automation commands specific to Lightpanda’s features.

### Features

- Extract semantic page trees and markdown dumps.
- Discover interactive elements (links, forms).
- Access structured data (JSON-LD, OpenGraph).
- Perform node-level interactions such as click, fill, scroll.
- Wait for selector matching (like Puppeteer waitForSelector).
- Configure CDP and loading behaviors.
- Retrieve Lightpanda version info.

### Command Processing

The domain uses the same standardized `processMessage` pattern inspecting `cmd.input.action` for commands such as:

- `dump`
- `getMarkdown`
- `getSemanticTree`
- `clickNode`
- `fillNode`
- `waitForSelector`
- `version`

Example:

```zig
pub fn processMessage(cmd: *CDP.Command) !void {
    const action = std.meta.stringToEnum(enum {
        dump,
        getMarkdown,
        getSemanticTree,
        clickNode,
        fillNode,
        waitForSelector,
        version,
    }, cmd.input.action) orelse return error.UnknownMethod;

    switch (action) {
        .dump => return dump(cmd),
        .getMarkdown => return getMarkdown(cmd),
        .getSemanticTree => return getSemanticTree(cmd),
        .clickNode => return clickNode(cmd),
        .fillNode => return fillNode(cmd),
        .waitForSelector => return waitForSelector(cmd),
        .version => return version(cmd),
    }
}
```

This custom domain extends CDP beyond standard protocol capabilities, enabling richer automation and content extraction scenarios [src/server/cdp/domains/lp.zig:30-72]().

---

## Summary: CDP Domains and Components Mapping

This diagram bridges user-facing protocol domain names and their key code entities in Lightpanda:

```mermaid
graph TD
    CDP[/"CDP server (src/server/cdp/CDP.zig)"/]
    DOM["DOM Domain\n(src/server/cdp/domains/dom.zig)"]
    Page["Page Domain\n(src/server/cdp/domains/page.zig)"]
    Target["Target Domain\n(src/server/cdp/domains/target.zig)"]
    Runtime["Runtime Domain\n(src/server/cdp/domains/runtime.zig)"]
    Browser["Browser Domain\n(src/server/cdp/domains/browser.zig)"]
    LP["LP Domain (Lightpanda custom)\n(src/server/cdp/domains/lp.zig)"]
    Notification["Notification System\n(src/Notification.zig)"]
    Arena["Arenas:\nmessage_arena\nnotification_arena\nframe_arena\nbrowser_context_arena\n(src/server/cdp/CDP.zig)"]
    NodeRegistry["Node Registry\n(src/cdp/Node.zig)"]
    BrowserCore["Browser Core\n(src/browser)"]
    
    CDP --> DOM
    CDP --> Page
    CDP --> Target
    CDP --> Runtime
    CDP --> Browser
    CDP --> LP
    CDP --> Notification
    CDP --> Arena
    
    DOM --> NodeRegistry
    Page --> BrowserCore
    Target --> BrowserCore
    Runtime --> BrowserCore
    Browser --> BrowserCore
    LP --> BrowserCore
```

---

# References

Sources:

- [src/server/cdp/CDP.zig:19-181,212-274,430-661]()
- [src/server/cdp/domains/dom.zig:20-87]()
- [src/server/cdp/domains/page.zig:20-81,282-305]()
- [src/server/cdp/domains/target.zig:19-62,66-90,115-183]()
- [src/server/cdp/domains/browser.zig:19-170]()
- [src/server/cdp/domains/runtime.zig:28-87,130-184]()
- [src/server/cdp/domains/lp.zig:20-72,119-159]()
- [src/Notification.zig:60-105,107-139]()
- [src/cdp/Node.zig:25-100,200-343]()

---

