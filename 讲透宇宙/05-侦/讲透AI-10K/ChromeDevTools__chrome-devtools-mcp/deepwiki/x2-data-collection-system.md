<!-- source: DeepWiki mcp.deepwiki.com · repo ChromeDevTools/chrome-devtools-mcp · extra page Data Collection System · fetched 2026-11-19 -->

# Data Collection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/collectors/PageCollector.ts](src/collectors/PageCollector.ts)
- [src/tools/console.ts](src/tools/console.ts)
- [src/tools/network.ts](src/tools/network.ts)
- [src/tools/performance.ts](src/tools/performance.ts)
- [src/tools/snapshot.ts](src/tools/snapshot.ts)
- [tests/collectors/PageCollector.test.ts](tests/collectors/PageCollector.test.ts)
- [tests/tools/network.test.ts](tests/tools/network.test.ts)
- [tests/tools/performance.test.ts](tests/tools/performance.test.ts)

</details>



This page describes how `chrome-devtools-mcp` collects and stores browser events — such as network requests, console messages, and DevTools issues — on a per-page, per-navigation basis. It covers the generic `PageCollector` base class, its concrete subclasses `ConsoleCollector` and `NetworkCollector`, and the stable ID mechanism.

For how collected data is formatted and exposed in tool responses, see [src/tools/network.ts:35-147]() and [src/tools/console.ts:43-131](). For how tools invoke retrieval of this data (`list_network_requests`, `list_console_messages`, etc.), see [4 Tool Reference]().

---

## Overview

The data collection system is responsible for:
- **Subscribing** to Puppeteer and CDP events on each open page.
- **Storing** collected items in a per-page, per-navigation ring buffer (`storage`) [src/collectors/PageCollector.ts:68]().
- **Assigning** stable sequential numeric IDs to each item using `stableIdSymbol` [src/collectors/PageCollector.ts:82]() so tools can reference them by ID.
- **Providing** retrieval APIs that expose either the current navigation's data or data preserved across past navigations [src/collectors/PageCollector.ts:163-175]().

The core implementation resides in [src/collectors/PageCollector.ts:56-424]().

---

## `PageCollector<T>` — Generic Base Class

`PageCollector` is a generic class that tracks items emitted by page events [src/collectors/PageCollector.ts:56](). It manages navigation-split storage, maintaining a ring buffer of navigation buckets so data from previous navigations can be optionally retrieved.

### Storage Model

```mermaid
flowchart LR
    subgraph "PageCollectorInstance"
        storage["storage: Array<Array<WithSymbolId<T>>>"]
        subgraph "NavigationBuckets"
            nav0["storage[0]: Current Navigation Items"]
            nav1["storage[1]: Previous Navigation Items"]
            nav2["storage[2]: Older Navigation Items"]
        end
        storage --> nav0
    end
    nav0 --> id1["item_{stableIdSymbol: 1}"]
    nav0 --> id2["item_{stableIdSymbol: 2}"]
    nav1 --> id3["item_{stableIdSymbol: 3}"]
```
*Figure 1: Navigation-split ring buffer architecture in `PageCollector`.*

Sources: [src/collectors/PageCollector.ts:56-175]()

### Navigation Splitting and History Rotation

On each main-frame `framenavigated` event, the base class checks if the navigation belongs to the main frame and is not a same-document (SPA) navigation [src/collectors/PageCollector.ts:95-113](). If it is a cross-document main frame navigation, it calls `splitAfterNavigation()` [src/collectors/PageCollector.ts:112](), which unshifts a new empty bucket and limits history length to `maxNavigationSaved` (default 3) [src/collectors/PageCollector.ts:61, 157-161]().

```mermaid
flowchart TD
    A["Event: pptrPage.on('framenavigated', frame)"] --> B{"frame === pptrPage.mainFrame()?"}
    B -- "No" --> C["Ignore (Subframe navigation)"]
    B -- "Yes" --> D{"#pendingSameDocumentNavigation is true?"}
    D -- "Yes" --> E["Reset flag & skip split (SPA Navigation)"]
    D -- "No" --> F["Call splitAfterNavigation()"]
    F --> G["storage.unshift([])"]
    G --> H["storage.splice(maxNavigationSaved)"]
```
*Bridge Diagram: Mapping Natural Language Navigation Events to `PageCollector` Code Entities.*

Sources: [src/collectors/PageCollector.ts:95-161]()

### Data Retrieval

`getData(includePreservedData?: boolean)` [src/collectors/PageCollector.ts:163-175]() returns:
- `storage[0]` when `includePreservedData` is falsy [src/collectors/PageCollector.ts:164-166]().
- A concatenated array of items across all stored navigation buckets (up to `maxNavigationSaved`) when `includePreservedData` is true [src/collectors/PageCollector.ts:168-174]().

`getById(stableId: number)` searches all navigation buckets for an item matching the stable ID symbol [src/collectors/PageCollector.ts:181-189]().

Sources: [src/collectors/PageCollector.ts:163-189]()

---

## Stable ID Assignment

Every collected item is decorated with a stable numeric ID using a Symbol key [src/collectors/PageCollector.ts:80-83]().

```mermaid
flowchart LR
    ItemIn["Raw Collected Item (T)"] --> Listener["Listener Callback (collect)"]
    Listener --> Gen["idGenerator()"]
    Gen --> Assign["withId[stableIdSymbol] = id"]
    Assign --> Store["storage[0].push(withId)"]
```
*Figure 2: Stable ID assignment pipeline during event collection.*

- `stableIdSymbol` is attached to each collected resource [src/collectors/PageCollector.ts:82]().
- `getIdForResource(resource)` retrieves the ID or returns `-1` if absent [src/collectors/PageCollector.ts:177-179]().

Sources: [src/collectors/PageCollector.ts:78-93, 177-179]()

---

## Concrete Collectors: `ConsoleCollector` and `NetworkCollector`

### `ConsoleCollector`
`ConsoleCollector` extends `PageCollector` to capture console messages, uncaught errors, DevTools issues, and exceptions [src/collectors/PageCollector.ts:204-206](). It initializes a `PageEventSubscriber` to listen to CDP domain events such as `Runtime.exceptionThrown` and `Audits.issueAdded` [src/collectors/PageCollector.ts:221-222]().

### `NetworkCollector`
`NetworkCollector` extends `PageCollector<HTTPRequest>` to track network requests across page navigations. It preserves network requests and supports pagination, resource type filtering, and preserved request views [src/tools/network.ts:35-89]().

Sources: [src/collectors/PageCollector.ts:204-224](), [src/tools/network.ts:35-89]()

---

## Architecture Summary

```mermaid
classDiagram
    class PageCollector~T~ {
        #pptrPage: Page
        #storage: Array~Array~WithSymbolId~T~~~
        #maxNavigationSaved: number
        +getData(includePreservedData?)
        +getIdForResource(resource)
        +getById(stableId)
        +find(filter)
        +dispose()
        #splitAfterNavigation()
    }

    class ConsoleCollector {
        #subscriber: PageEventSubscriber
    }

    class NetworkCollector {
        +MAX_REQUESTS_PER_NAVIGATION: number
    }

    class PageEventSubscriber {
        #session: CDPSession
        +subscribe()
        +unsubscribe()
    }

    PageCollector <|-- ConsoleCollector
    PageCollector <|-- NetworkCollector
    ConsoleCollector *-- PageEventSubscriber
```
*Figure 3: Class hierarchy of collectors within `chrome-devtools-mcp`.*

Sources: [src/collectors/PageCollector.ts:56-424]()

---

