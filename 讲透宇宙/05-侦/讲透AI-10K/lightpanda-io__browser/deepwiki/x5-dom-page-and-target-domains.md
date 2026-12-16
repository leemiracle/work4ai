<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · extra page DOM, Page, and Target Domains · fetched 2026-11-19 -->

# DOM, Page, and Target Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Notification.zig](src/Notification.zig)
- [src/SemanticTree.zig](src/SemanticTree.zig)
- [src/browser/Viewport.zig](src/browser/Viewport.zig)
- [src/browser/interactive.zig](src/browser/interactive.zig)
- [src/browser/js/Platform.zig](src/browser/js/Platform.zig)
- [src/browser/links.zig](src/browser/links.zig)
- [src/browser/tests/cdp/ax_tree.html](src/browser/tests/cdp/ax_tree.html)
- [src/browser/tests/element/bounding_rect_scroll.html](src/browser/tests/element/bounding_rect_scroll.html)
- [src/browser/webapi/Screen.zig](src/browser/webapi/Screen.zig)
- [src/browser/webapi/VisualViewport.zig](src/browser/webapi/VisualViewport.zig)
- [src/main_snapshot_creator.zig](src/main_snapshot_creator.zig)
- [src/server/cdp/AXNode.zig](src/server/cdp/AXNode.zig)
- [src/server/cdp/CDP.zig](src/server/cdp/CDP.zig)
- [src/server/cdp/Node.zig](src/server/cdp/Node.zig)
- [src/server/cdp/domains/browser.zig](src/server/cdp/domains/browser.zig)
- [src/server/cdp/domains/dom.zig](src/server/cdp/domains/dom.zig)
- [src/server/cdp/domains/emulation.zig](src/server/cdp/domains/emulation.zig)
- [src/server/cdp/domains/page.zig](src/server/cdp/domains/page.zig)
- [src/server/cdp/domains/runtime.zig](src/server/cdp/domains/runtime.zig)
- [src/server/cdp/domains/target.zig](src/server/cdp/domains/target.zig)

</details>



This page covers the implementation details of the three foundational Chrome DevTools Protocol (CDP) domains in Lightpanda:

- **DOM Domain**: Node inspection, querying, and manipulation of the Document Object Model (DOM) tree, including maintaining the node registry and search results.
- **Page Domain**: Management of page navigation, lifecycle events, execution contexts, emulation, and page-level actions.
- **Target Domain**: Management of browser contexts, target creation and attachment, and session handling.

Together, these domains provide a comprehensive interface for browser automation, scraping, debugging, and AI agent integration.

---

## Domain Architecture Overview

The following diagram represents the core relationship and data flow among the Target, Page, and DOM domains, emphasizing how browser contexts, pages, nodes, and sessions collaborate.

```mermaid
graph TB
    subgraph "Target Domain"
        BC["BrowserContext<br/>CDP Type"]
        Target["target_id<br/>(frame_id)"]
        Session["session_id<br/>(CDP session)"]
    end

    subgraph "Page Domain"
        BrowserSession["Session<br/>Browser Type"]
        PageInst["Page Instance"]
        Frames["Frame Tree"]
        IsolatedWorlds["IsolatedWorld[]"]
    end

    subgraph "DOM Domain"
        NodeRegistry["Node.Registry<br/>DOM Node Tracking"]
        SearchList["Search.List<br/>Query Results"]
        NodeWriter["Node.Writer<br/>Serialization"]
    end

    BC --> BrowserSession
    BC --> Target
    BC --> Session
    BC --> NodeRegistry
    BC --> SearchList
    BC --> IsolatedWorlds

    BrowserSession --> PageInst
    PageInst --> Frames

    NodeRegistry --> NodeWriter
```

- **BrowserContext (BC)** is the central entity managing sessions, targets, node registries, and search results.
- **Page Domain** handles instances of pages along with their associated frame trees.
- **DOM Domain** provides node registration, serialization, and search capabilities.

Sources: [src/server/cdp/CDP.zig:320-400](), [src/server/cdp/domains/dom.zig:30-90](), [src/server/cdp/domains/target.zig:70-185]()

---

## Node Registry System

Central to DOM operations is the `NodeRegistry`, which maintains a consistent mapping between internal DOM nodes and the CDP node IDs exposed to clients.

### Registry Design and Data Structures

```mermaid
graph TB
    DOMNode["DOMNode<br/>Internal Browser Node"]
    CDPNode["Node<br/>CDP Wrapper"]
    NodeRegistry["Node.Registry"]

    LookupById["lookup_by_id<br/>AutoHashMap<Id, *Node>"]
    LookupByNode["lookup_by_node<br/>HashMap<*DOMNode, *Node>"]
    NodePool["node_pool<br/>MemoryPool<Node>"]

    NodeRegistry --> LookupById
    NodeRegistry --> LookupByNode
    NodeRegistry --> NodePool

    CDPNode --> DOMNode

    LookupById -.->|"find by id"| CDPNode
    LookupByNode -.->|"find by DOM pointer"| CDPNode
    NodePool -.->|"allocates"| CDPNode
```

- The **Node.Registry** stores:
  - `lookup_by_id`: Maps CDP node IDs (u32) to Nodes.
  - `lookup_by_node`: Maps internal DOM node pointers to Nodes, ensuring accurate identification.
  - `node_pool`: A memory pool allocator for efficient Node allocation.

- Each **Node** wraps an internal `DOMNode`, providing a unique CDP ID and tracking additional metadata like whether child nodes have been sent to the client.

Sources: [src/server/cdp/Node.zig:28-56](), [src/server/cdp/Node.zig:70-100]()

### Registration Workflow

When a node is requested by CDP (e.g., via `DOM.querySelector`), the registry follows this procedure:

```mermaid
sequenceDiagram
    participant Client as CDP Client
    participant DOM as DOM Domain
    participant Registry
    participant Pool as node_pool

    Client->>DOM: querySelector(nodeId, selector)
    DOM->>Registry: register(dom_node)

    alt Already registered
        Registry-->>DOM: return existing *Node
    else New node
        Registry->>Pool: allocate new Node
        Pool-->>Registry: *Node
        Registry->>Registry: assign next ID (unique u32)
        Registry->>Registry: insert into both maps
        Registry-->>DOM: return new *Node
    end

    DOM-->>Client: { nodeId: N }
```

This ensures every DOM node exposed via CDP has a stable, unique identifier for the session duration.

Sources: [src/server/cdp/Node.zig:72-97](), [src/server/cdp/domains/dom.zig:210-270]()

---

## DOM Domain

The DOM domain facilitates clients querying and manipulating the DOM tree.

### Command Processing

Incoming CDP commands for the DOM domain are dispatched via the `processMessage` function, supporting a variety of actions:

```mermaid
graph LR
    PM["processMessage(cmd)"]

    enable["enable"]
    getDocument["getDocument"]
    performSearch["performSearch"]
    getSearchResults["getSearchResults"]
    querySelector["querySelector"]
    querySelectorAll["querySelectorAll"]
    resolveNode["resolveNode"]
    describeNode["describeNode"]
    scrollIntoViewIfNeeded["scrollIntoViewIfNeeded"]
    getBoxModel["getBoxModel"]
    getOuterHTML["getOuterHTML"]

    PM --> enable
    PM --> getDocument
    PM --> performSearch
    PM --> getSearchResults
    PM --> querySelector
    PM --> querySelectorAll
    PM --> resolveNode
    PM --> describeNode
    PM --> scrollIntoViewIfNeeded
    PM --> getBoxModel
    PM --> getOuterHTML
```

Sources: [src/server/cdp/domains/dom.zig:40-85]()

### DOM.getDocument

This command returns the root Document node with configurable subtree depth.

Typical flow:

```mermaid
sequenceDiagram
    participant Client
    participant BC as BrowserContext
    participant Registry
    participant Writer as Node.Writer

    Client->>BC: DOM.getDocument(depth=3)
    BC->>BC: Get page main frame document node
    BC->>Registry: register(document node)
    Registry-->>BC: *Node
    BC->>Writer: create writer with depth config
    Writer->>Writer: serialize node tree into JSON
    Writer-->>Client: { root: {...} }
```

The node serialization respects depth to control verbosity, listing attributes, children count, and children nodes recursively.

Sources: [src/server/cdp/domains/dom.zig:84-102](), [src/server/cdp/Node.zig:205-336]()

### DOM.performSearch and DOM.getSearchResults

PerformSearch executes a CSS or XPath query in the page and stores the result set in memory for pagination.

```mermaid
graph TB
    Client["CDP Client"]
    PerformSearch["DOM.performSearch(query)"]
    Selector["Selector.querySelectorAll"]
    SearchList["Search.List (registered node IDs)"]
    GetSearchResults["DOM.getSearchResults(searchId, fromIndex, toIndex)"]

    Client -->|"'div.class'"| PerformSearch
    PerformSearch --> Selector
    Selector -->|DOMNode[]| SearchList
    SearchList -->|store searchId + node list| SearchList
    SearchList -->|send searchId and resultCount| Client

    Client -->|searchId and range| GetSearchResults
    GetSearchResults -->|subset of nodeIds| Client
```

- Search results are stored as arrays of node IDs.
- Clients can request paged results using index ranges.
- Search identifiers are stringified indices ("0", "1", "2", ...).

Sources: [src/server/cdp/domains/dom.zig:95-116](), [src/server/cdp/Node.zig:120-198]()

### DOM.querySelector and querySelectorAll

These commands find nodes by CSS selector within a specified container node.

Interaction sequence:

```mermaid
sequenceDiagram
    participant Client
    participant DOM
    participant Selector
    participant Dispatch as dispatchSetChildNodes

    Client->>DOM: DOM.querySelector(nodeId, selector)
    DOM->>DOM: Lookup *Node by id
    DOM->>Selector: querySelector(node.dom, selector)
    Selector-->>DOM: Element or null
    DOM->>DOM: register found element
    DOM->>Dispatch: dispatchSetChildNodes (send setChildNodes notifications)
    Dispatch->>Client: DOM.setChildNodes events for parent chain
    DOM-->>Client: { nodeId: newNodeId }
```

`dispatchSetChildNodes` ensures clients receive all parent nodes preceding direct result nodes in top-down order, aligning with CDP's tree event requirements.

Sources: [src/server/cdp/domains/dom.zig:210-270]()

### Node.Writer Serialization

Nodes serialize to JSON for CDP clients with the following properties:

| Property          | Description                                              |
|-------------------|----------------------------------------------------------|
| `nodeId`          | Unique CDP node identifier                               |
| `backendNodeId`   | Same as `nodeId`                                         |
| `nodeType`        | Numeric node type (e.g., 1=Element, 3=Text, 9=Document)  |
| `nodeName`        | Node name (tag name for elements)                        |
| `localName`       | Local tag name                                            |
| `attributes`      | Flat array: [name1, value1, name2, value2, ...]          |
| `childNodeCount`  | Number of child nodes                                     |
| `children`        | Array of serialized child nodes (subject to depth limit) |

This custom serialization occurs in `Node.Writer` which interacts closely with `Node.Registry` and the DOM node structures.

Sources: [src/server/cdp/Node.zig:230-334]()

---

## Page Domain

The Page domain handles page lifecycle, navigation, script injection, screenshots, and interactions related to the browsing context.

### Navigation and Frame Identifiers

CDP uses frame IDs to identify page targets, with each frame having a loader ID for navigation instances.

Illustration of identifier conversion:

```mermaid
graph LR
    PageFrameId["page._frame_id (u32)"]
    PageReqId["page.id (u32)"]
    FrameID["Frame ID (string)"]
    LoaderID["Loader ID (string)"]

    PageFrameId -->|"id.toFrameId()"| FrameID
    PageReqId -->|"id.toLoaderId()"| LoaderID
```

This abstraction allows clients to refer to frames and navigation lifecycles reliably.

Sources: [src/server/cdp/domains/page.zig:130-150](), [src/server/cdp/id.zig:20-45]()

### Lifecycle Events Management

When lifecycle event reporting is enabled by the client with `Page.setLifecycleEventsEnabled(true)`:

- The system emits lifecycle events immediately if the page is already loaded.
- It emits `DOMContentLoaded`, `load` events, and network activity related events such as `networkAlmostIdle` and `networkIdle`.

Diagram of events emitted upon enabling lifecycle events:

```mermaid
graph TB
    Init["Page Loaded"]
    DOMContent["DOMContentLoaded"]
    Load["load"]
    NetworkAlmostIdle["networkAlmostIdle"]
    NetworkIdle["networkIdle"]

    Init --> DOMContent
    DOMContent --> Load
    Load --> NetworkAlmostIdle
    NetworkAlmostIdle --> NetworkIdle
```

These events allow automation clients to track loading progress and readiness of the page.

Sources: [src/server/cdp/domains/page.zig:120-160](), [src/server/cdp/domains/page.zig:480-510]()

---

## Target Domain

The Target domain manages browser contexts, targets (pages), and CDP sessions attachment.

### Target and BrowserContext Relationships

```mermaid
graph TB
    subgraph "CDP World"
        BrowserContextId["browserContextId<br/>BID-XXXXXX"]
        TargetId["targetId<br/>frameId"]
        SessionId["sessionId<br/>SID-XXXXXX"]
    end

    subgraph "Internal Browser Structures"
        BC["BrowserContext struct"]
        Session["Session (browser)"]
        Page["Page Instance"]
    end

    BrowserContextId -.->|"maps to"| BC
    TargetId -.->|"maps to"| Page
    SessionId -.->|"identifies"| BC

    BC --> Session
    Session --> Page
    BC -->|"target_id"| TargetId
    BC -->|"session_id"| SessionId
```

- BrowserContext corresponds to a CDP browser context.
- Targets uniquely identify frames/pages.
- Sessions represent individual CDP client sessions attached to targets.

Sources: [src/server/cdp/CDP.zig:320-400](), [src/server/cdp/domains/target.zig:70-185]()

### Target Lifecycle Management

When a client creates a new browser context and targets, the lifecycle is:

```mermaid
sequenceDiagram
    participant Client
    participant TargetDomain
    participant CDP
    participant BrowserContext

    Client->>TargetDomain: createBrowserContext()
    TargetDomain->>CDP: createBrowserContext()
    CDP->>BrowserContext: init()
    CDP-->>Client: { browserContextId: "BID-1" }

    Client->>TargetDomain: createTarget(browserContextId, url)
    TargetDomain->>BrowserContext: session.createPage()
    BrowserContext->>BrowserContext: assign target_id = frameId
    BrowserContext-->>Client: targetCreated event

    alt target_auto_attach enabled
        BrowserContext-->>Client: attachedToTarget event
    end

    TargetDomain-->>Client: { targetId: "FID-000000001" }
```

This flow ensures the creation of isolated browsing contexts, page targets, and session attachment events if auto-attach is enabled.

Sources: [src/server/cdp/domains/target.zig:105-134](), [src/server/cdp/domains/target.zig:147-195]()

---

# Summary Diagram: From Natural Language Concepts to Code Entities

```mermaid
graph TD
    %% Natural Language Concepts (left)
    subgraph "Natural Language Concepts"
        BCNL["Browser Context"]
        PageNL["Page / Tab / Frame"]
        DOMNodeNL["DOM Node"]
        NodeRegNL["Node Registry"]
        SessionNL["CDP Session"]
        SearchNL["Search Results"]
        LifecycleNL["Page Lifecycle Events"]
        TargetNL["Target Management"]
    end

    %% Code Entities (right)
    subgraph "Code Entities"
        BCCode["CDP.BrowserContext (struct)"]
        PageCode["Page.zig / Frame.zig"]
        DOMNodeCode["browser/webapi/Node.zig"]
        NodeRegCode["NodeRegistry.zig"]
        SessionCode["CDP.Session (in BrowserContext)"]
        SearchCode["Search.List (CDP)"]
        LifecycleCode["domains/page.zig - Lifecycle Events"]
        TargetCode["domains/target.zig - Target creation & attach"]
    end

    %% Mapping links
    BCNL --> BCCode
    PageNL --> PageCode
    DOMNodeNL --> DOMNodeCode
    NodeRegNL --> NodeRegCode
    SessionNL --> SessionCode
    SearchNL --> SearchCode
    LifecycleNL --> LifecycleCode
    TargetNL --> TargetCode
```

---

# Detailed Component Interaction: DOM Domain in CDP Server

```mermaid
sequenceDiagram
    participant Client
    participant CDP as CDP Server
    participant DOM as DOM Domain Handler
    participant Registry as Node Registry
    participant Selector as Selector Module
    participant Writer as Node Writer

    Client->>CDP: CDP Message (e.g., DOM.querySelector)
    CDP->>DOM: dispatch to DOM.processMessage
    DOM->>Registry: register node(s)
    Registry-->>DOM: *Node(s) with IDs
    DOM->>Selector: perform CSS/XPath selection
    Selector-->>DOM: DOMNode results
    DOM->>Writer: serialize nodes (Node.Writer)
    Writer-->>Client: JSON node trees
```

This flow illustrates how the CDP server processes a DOM command, interacting with the node registry and selector subsystems to respond to client queries.

Sources: [src/server/cdp/CDP.zig:140-180](), [src/server/cdp/domains/dom.zig:40-90](), [src/server/cdp/Node.zig:68-130]()

---

# Accessibility Tree and Interactive Elements

To support accessibility tooling, the system includes an Accessibility Tree (AXNode) abstraction layered above the DOM.

- The `AXNode.Writer` serializes accessibility nodes with filtering and promotion of `<label>` and hidden inputs.
- Interactive elements are identified using the `interactive.zig` module, which walks the DOM tree considering ARIA roles, contenteditable, event listeners, and focusability.

```mermaid
graph LR
    DOMNode --> AXNode["AXNode (Accessibility abstraction)"]
    interactive["interactive.zig"] -.-> DOMNode
    AXNode.Writer --> JSON[JSON for CDP clients]
```

Sources: [src/server/cdp/AXNode.zig:30-110](), [src/browser/interactive.zig:140-180]()

---

# Browser Context and Page Management in CDP

- A `BrowserContext` encapsulates multiple sessions and targets.
- Each `Page` corresponds to a frame tree and can have multiple isolated JavaScript worlds.
- Lifecycle events are reported via notifications scoped by browser context.

The server maintains resource lifetimes with arenas, such as `frame_arena`, `message_arena`, and `notification_arena` to optimize memory use during command processing.

Sources: [src/server/cdp/CDP.zig:110-170](), [src/server/cdp/domains/page.zig:80-160]()

---

# Summary

The DOM, Page, and Target domains form the core automation interface in Lightpanda's CDP server implementation. They provide:

- Robust DOM node tracking and querying via the `NodeRegistry`.
- Page navigation control, lifecycle event management, and emulation in the Page domain.
- Browser context isolation, target creation, and session management in the Target domain.

These components interoperate tightly, backed by efficient data structures and careful resource management, enabling seamless headless browser automation and advanced tooling support.

---

# Sources

- [src/server/cdp/CDP.zig:30-180]()
- [src/server/cdp/Node.zig:20-100]()
- [src/server/cdp/domains/dom.zig:30-270]()
- [src/server/cdp/domains/page.zig:80-160]()
- [src/server/cdp/domains/target.zig:60-200]()
- [src/browser/interactive.zig:140-180]()
- [src/server/cdp/AXNode.zig:30-110]()
- [src/server/cdp/domains/lp.zig:60-103]()

---

