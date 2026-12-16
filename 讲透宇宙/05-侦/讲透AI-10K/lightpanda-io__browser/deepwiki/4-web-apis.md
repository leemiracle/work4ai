<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · page 4 Web APIs · fetched 2026-11-19 -->

# Web APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/browser/ScriptManager.zig](src/browser/ScriptManager.zig)
- [src/browser/ScriptManagerBase.zig](src/browser/ScriptManagerBase.zig)
- [src/browser/tests/net/fetch.html](src/browser/tests/net/fetch.html)
- [src/browser/tests/net/request.html](src/browser/tests/net/request.html)
- [src/browser/tests/net/response.html](src/browser/tests/net/response.html)
- [src/browser/tests/net/xhr.html](src/browser/tests/net/xhr.html)
- [src/browser/webapi/net/Fetch.zig](src/browser/webapi/net/Fetch.zig)
- [src/browser/webapi/net/Request.zig](src/browser/webapi/net/Request.zig)
- [src/browser/webapi/net/Response.zig](src/browser/webapi/net/Response.zig)
- [src/browser/webapi/net/XMLHttpRequest.zig](src/browser/webapi/net/XMLHttpRequest.zig)
- [src/browser/webapi/net/body_init.zig](src/browser/webapi/net/body_init.zig)
- [src/testing.zig](src/testing.zig)

</details>



## Purpose and Scope

This document covers Lightpanda's implementation of Web APIs - the standardized JavaScript interfaces that browsers expose for interacting with web content, making network requests, manipulating the DOM, handling streams, and managing forms.

Web APIs provide the bridge between JavaScript code and native browser functionality implemented in Zig. They enable scripts to:
- Make HTTP requests (`fetch()`, `XMLHttpRequest`)
- Read and write streaming data (`ReadableStream`, `WritableStream`)
- Create and manipulate HTML elements (`document.createElement()`, element properties)
- Handle form data and text selection

This page provides an overview of Web API architecture and implementation patterns. Specific API categories are documented in:
- **[Network APIs (Fetch and XMLHttpRequest)](#4.1)**: HTTP request APIs
- **[Streams, Encoding and Compression](#4.2)**: Streaming data interfaces
- **[HTML Element APIs](#4.3)**: Standard HTML elements and behaviors
- **[Form Elements and Selection](#4.4)**: Form handling and text selection
- **[Storage APIs](#4.5)**: Client-side storage mechanisms
- **[Crypto, Blob, and File APIs](#4.6)**: Cryptography, binary data, and file handling
- **[Canvas, SVG, and Graphics](#4.7)**: Graphics rendering and manipulation
- **[Navigation, History, and Location](#4.8)**: Browser navigation and history management
- **[Misc APIs: Navigator, Performance, Console, Messaging](#4.9)**: Various utility and communication APIs

For the underlying systems that Web APIs build upon, see:
- [JavaScript Runtime Integration](#2.2) for the JS-Zig bridge mechanism
- [HTTP Client and Network Stack](#2.4) for network request infrastructure
- [Node, Element, and Document](#3.1) for DOM object hierarchy

---

## Web API Architecture

Web APIs form the interface layer between JavaScript code and browser functionality implemented in Zig. Lightpanda uses a structured hierarchy where specific Web API classes (like `HTMLDivElement`) inherit from `Element`, which inherits from `Node`, which finally inherits from `EventTarget`.

### System Overview

**Diagram: Web API Layer in Browser Architecture**

```mermaid
graph TB
    subgraph "JavaScript Execution Environment"
        JSCode["JavaScript Code<br/>(User Scripts)"]
        V8["V8 JavaScript Engine"]
    end
    
    subgraph "Web API Layer"
        NetworkAPIs["Network APIs<br/>fetch(), XMLHttpRequest"]
        StreamAPIs["Streams API<br/>ReadableStream, WritableStream"]
        DOMAPIs["DOM APIs<br/>Element, Node, Document"]
        FormAPIs["Form APIs<br/>HTMLInputElement, Selection"]
        StorageAPIs["Storage APIs<br/>localStorage, IndexedDB"]
        CryptoAPIs["Crypto, Blob, File APIs<br/>SubtleCrypto, Blob, File"]
        GraphicsAPIs["Canvas, SVG, Graphics<br/>CanvasRenderingContext2D, SVGElement"]
        NavigationAPIs["Navigation, History, Location<br/>Navigation, History, Location"]
        MiscAPIs["Misc APIs<br/>Navigator, Performance, Console"]
    end
    
    subgraph "JS-Zig Bridge"
        Bridge["js.Bridge<br/>Type Conversion"]
        JsApiLookup["JsApiLookup<br/>Type Registry"]
        Caller["Caller<br/>Argument Marshalling"]
    end
    
    subgraph "Browser Core Systems"
        Page["Page<br/>src/browser/Page.zig"]
        Factory["Factory<br/>Object Creation"]
        HTTPClient["HttpClient<br/>src/network/HttpClient.zig"]
        EventManager["EventManager<br/>src/browser/EventManager.zig"]
        SQLite["SQLite<br/>src/sys/sqlite.zig"]
        LibCrypto["libcrypto<br/>src/sys/libcrypto.zig"]
    end
    
    JSCode --> V8
    V8 --> NetworkAPIs
    V8 --> StreamAPIs
    V8 --> DOMAPIs
    V8 --> FormAPIs
    V8 --> StorageAPIs
    V8 --> CryptoAPIs
    V8 --> GraphicsAPIs
    V8 --> NavigationAPIs
    V8 --> MiscAPIs
    
    NetworkAPIs --> Bridge
    StreamAPIs --> Bridge
    DOMAPIs --> Bridge
    FormAPIs --> Bridge
    StorageAPIs --> Bridge
    CryptoAPIs --> Bridge
    GraphicsAPIs --> Bridge
    NavigationAPIs --> Bridge
    MiscAPIs --> Bridge
    
    Bridge --> JsApiLookup
    Bridge --> Caller
    
    Bridge --> Page
    Bridge --> Factory
    
    NetworkAPIs --> HTTPClient
    DOMAPIs --> EventManager
    StorageAPIs --> SQLite
    CryptoAPIs --> LibCrypto
```

**Sources:** [src/browser/webapi/Element.zig:22-35](), [src/browser/webapi/Node.zig:46-62](), [src/browser/webapi/Document.zig:48-90](), [src/network/HttpClient.zig](), [src/sys/sqlite.zig](), [src/sys/libcrypto.zig]()

### Web API Categories

Lightpanda implements Web APIs across several functional categories, often organized by their JS prototype chain.

| Category | Purpose | Key Classes | Location |
|----------|---------|-------------|----------|
| **Network APIs** | HTTP requests and responses | `fetch()`, `XMLHttpRequest`, `Request`, `Response` | [src/browser/webapi/net/]() |
| **Streams API** | Streaming data processing | `ReadableStream`, `WritableStream`, `TransformStream` | [src/browser/webapi/streams/]() |
| **DOM Core** | Fundamental document structures | `Node`, `Element`, `Document`, `Attr` | [src/browser/webapi/]() |
| **HTML Elements** | Specific element behaviors | `HTMLAnchorElement`, `HTMLScriptElement`, `HTMLIFrameElement` | [src/browser/webapi/element/html/]() |
| **Workers** | Background script execution | `Worker`, `WorkerGlobalScope` | [src/browser/webapi/Worker.zig]() |
| **Utility APIs** | Browser utilities | `Console`, `Crypto`, `Location` | [src/browser/webapi/]() |

**Sources:** [src/browser/webapi/Element.zig:37-41](), [src/browser/webapi/element/Html.zig:31-96](), [src/browser/webapi/Worker.zig:41-51]()

---

## Core DOM APIs

The DOM APIs are the most pervasive Web APIs, providing the structure for all web content.

### Node and Element Hierarchy
All DOM objects participate in a strict type hierarchy. An `Element` is a specialized `Node`, and an `HTMLDocument` is a specialized `Document`.

**Diagram: DOM Entity Hierarchy**

```mermaid
graph TD
    ET["EventTarget<br/>src/browser/webapi/EventTarget.zig"]
    Node["Node<br/>src/browser/webapi/Node.zig"]
    Element["Element<br/>src/browser/webapi/Element.zig"]
    Document["Document<br/>src/browser/webapi/Document.zig"]
    Attr["Attribute<br/>src/browser/webapi/element/Attribute.zig"]
    
    HtmlElement["HtmlElement<br/>src/browser/webapi/element/Html.zig"]
    SvgElement["Svg<br/>src/browser/webapi/element/Svg.zig"]
    
    ET --> Node
    Node --> Element
    Node --> Document
    Node --> Attr
    
    Element --> HtmlElement
    Element --> SvgElement
```

**Sources:** [src/browser/webapi/Node.zig:55-62](), [src/browser/webapi/Element.zig:108-111](), [src/browser/webapi/Document.zig:86-90]()

### Document and Element Creation
The `Document` class provides the primary entry points for creating new Web API objects via `createElement` and `createElementNS`.

- **`createElement`**: Creates an element in the HTML namespace for HTML documents, lowercasing the tag name [src/browser/webapi/Document.zig:141-167]().
- **`createElementNS`**: Creates an element in a specific namespace without lowercasing [src/browser/webapi/Document.zig:169-188]().
- **`createAttribute`**: Creates an `Attr` node [src/browser/webapi/Document.zig:190-198]().

### Attribute Management
Attributes are managed via the `Attribute.List` in Zig, which is exposed to JS as a `NamedNodeMap`.
- **`Attribute`**: A specialized Node representing a single key-value pair [src/browser/webapi/element/Attribute.zig:42-47]().
- **Lazy Identity**: To save memory, `Attribute` nodes are created lazily only when requested via JS (e.g., `getAttributeNode`). Identity is maintained via `page._attribute_lookup` [src/browser/webapi/element/Attribute.zig:112-130]().

**Sources:** [src/browser/webapi/Document.zig:141-205](), [src/browser/webapi/element/Attribute.zig:112-130]()

---

## Utility and Environment APIs

### Console API
The `Console` API [src/browser/webapi/Console.zig]() provides logging and timing utilities. It bridges JS calls to the internal `lightpanda.log` system.
- **Logging**: Supports `log`, `info`, `warn`, `error`, `debug`, and `trace` [src/browser/webapi/Console.zig:32-66]().
- **Timing/Counting**: Implements `time`/`timeEnd` and `count`/`countReset` using internal hash maps to track labels [src/browser/webapi/Console.zig:72-129]().

### Worker API
Lightpanda supports Web Workers, providing a separate execution context for background tasks.
- **`Worker`**: The parent-side object that manages the lifecycle of the background thread/context [src/browser/webapi/Worker.zig:41-56]().
- **`WorkerGlobalScope`**: The global object inside the worker, acting as a hybrid of `Page` and `Window` [src/browser/webapi/WorkerGlobalScope.zig:44-75]().
- **Messaging**: Implements `postMessage` using structured cloning to pass data between the page context and the worker context [src/browser/webapi/WorkerGlobalScope.zig:192-215]().

**Sources:** [src/browser/webapi/Console.zig:185-200](), [src/browser/webapi/Worker.zig:63-119](), [src/browser/webapi/WorkerGlobalScope.zig:77-106]()

---

## Memory and Scheduling

### Web API Lifecycle
Most Web API objects are allocated via the `Factory` and managed within the `Page` or `Session` arenas. 
- **DOM Nodes**: Allocated in the `page.arena` and typically persist until the page is destroyed or navigates [src/browser/webapi/Node.zig:200-210]().
- **Worker Contexts**: Have their own dedicated arenas to ensure background tasks don't block the main thread's memory management [src/browser/webapi/Worker.zig:70-71]().

### Task Scheduling
Web APIs often interact with the `Scheduler` to perform asynchronous operations like `setTimeout` or processing fetch results.
- **High vs Low Priority**: The scheduler maintains two queues [src/browser/js/Scheduler.zig:38-40]().
- **Macrotasks**: Used for events, timers, and I/O callbacks [src/browser/js/Scheduler.zig:82-86]().

**Sources:** [src/browser/js/Scheduler.zig:27-48](), [src/browser/webapi/Worker.zig:70-71](), [src/browser/webapi/Node.zig:53-62]()

---

## Child Pages

For detailed implementation details of specific Web API subsystems, refer to the following pages:

- **[Network APIs (Fetch and XMLHttpRequest)](#4.1)**: Implementation of `fetch`, `XHR`, `Headers`, and `Request/Response` objects.
- **[Streams, Encoding and Compression](#4.2)**: Details on `ReadableStream`, `WritableStream`, `TransformStream`, `TextEncoder`/`TextDecoder`, and compression streams.
- **[HTML Element APIs](#4.3)**: Specific behaviors for `<a>`, `<script>`, `<iframe>`, `<img>`, and other standard elements.
- **[Form Elements and Selection](#4.4)**: Handling of `<input>`, `<textarea>`, `<form>` submission, and the `Selection` API.
- **[Storage APIs](#4.5)**: `localStorage`, `sessionStorage`, cookies, `CookieStore`, `IndexedDB`, and `CacheStorage` with their SQLite backend.
- **[Crypto, Blob, and File APIs](#4.6)**: `SubtleCrypto` algorithms, `CryptoKey`, `Blob`, `File`, and `FileReader`.
- **[Canvas, SVG, and Graphics](#4.7)**: `Canvas`/`OffscreenCanvas` with 2D/WebGL contexts, `ImageData`, SVG element hierarchy, and `DOMMatrix`/`DOMPoint`.
- **[Navigation, History, and Location](#4.8)**: `Navigation` API, `NavigationHistoryEntry`, `History`, `Location`, and related events.
- **[Misc APIs: Navigator, Performance, Console, Messaging](#4.9)**: `Navigator`, `Performance`/`PerformanceObserver`, `Console`, `Animation`, `MessagePort`/`MessageChannel`, `DOMException`, and `Notification`.

---

