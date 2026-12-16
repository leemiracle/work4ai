<!-- source: DeepWiki mcp.deepwiki.com · repo ChromeDevTools/chrome-devtools-mcp · extra page McpPage and McpWorker · fetched 2026-11-16 -->

# McpPage and McpWorker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/McpPage.ts](src/McpPage.ts)
- [src/McpWorker.ts](src/McpWorker.ts)
- [src/collectors/ServiceWorkerCollector.ts](src/collectors/ServiceWorkerCollector.ts)
- [src/utils/WaitForHelper.ts](src/utils/WaitForHelper.ts)
- [tests/McpPage.test.ts](tests/McpPage.test.ts)
- [tests/McpWorker.test.ts](tests/McpWorker.test.ts)
- [tests/collectors/ServiceWorkerCollector.test.ts](tests/collectors/ServiceWorkerCollector.test.ts)
- [tests/index.test.js.snapshot](tests/index.test.js.snapshot)
- [tests/utils/WaitForHelper.test.ts](tests/utils/WaitForHelper.test.ts)

</details>



## Purpose and Scope
This document covers the technical implementation of `McpPage` (`src/McpPage.ts`) and `McpWorker` (`src/McpWorker.ts`), alongside associated execution helpers and worker collectors (`src/utils/WaitForHelper.ts` and `src/collectors/ServiceWorkerCollector.ts`). These classes encapsulate per-page and per-worker state, browser target wrappers, action synchronization, dialog handling, element UID resolution, and background extension logging.

---

## 1. McpPage Architecture and Puppeteer Wrapping

`McpPage` implements the `ContextPage` interface and serves as a per-page state wrapper [src/McpPage.ts:36-40, src/McpPage.ts:130]. It consolidates dialog monitoring, text snapshots, backend node ID mappings, emulation settings, and lifecycle flags that were previously scattered across map structures in `McpContext`.

### Key Fields and State Management
*   `target`: The underlying Puppeteer `Target` associated with the page [src/McpPage.ts:131].
*   `id`: A numeric sequential page identifier [src/McpPage.ts:132].
*   `textSnapshot`: Holds the active `TextSnapshot` instance for element coordinate and UID resolution [src/McpPage.ts:140].
*   `uniqueBackendNodeIdToMcpId`: A lookup map mapping DevTools backend node IDs to MCP element UIDs [src/McpPage.ts:141].
*   `emulationSettings`: Configuration object for viewport, user agent, geolocation, and network conditions [src/McpPage.ts:145].

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
      A["Agent Tool Execution"] --> B["McpContext"]
      B --> C["McpPage"]
      C --> D["Target (Puppeteer Target)"]
      C --> E["TextSnapshot"]
      C --> F["NetworkCollector"]
      C --> G["ConsoleCollector"]
    end
```
*Sources: [src/McpPage.ts:130-166]*

---

## 2. Element UID Resolution and HTML Schema Transformation

To allow AI agents to interact with DOM elements through simple string UIDs, the server transforms JSON schemas containing `HTMLElement` types into UID parameters [src/McpPage.ts:57-73]. 

The utility function `replaceHtmlElementsWithUids` recursively traverses schema definitions (properties, array items, `anyOf`, `allOf`, `oneOf`) and replaces any schema object specifying `x-mcp-type: "HTMLElement"` with a strict `{ uid: { type: 'string' } }` schema definition [src/McpPage.ts:57-106].

```mermaid
graph TD
    subgraph "Schema Transformation Pipeline"
      S1["JSONSchema7Definition"] --> S2["replaceHtmlElementsWithUids"]
      S2 --> S3{"Check x-mcp-type === HTMLElement"}
      S3 -- Yes --> S4["Replace properties with {uid: string}"]
      S3 -- No --> S5["Recurse into properties/items/anyOf"]
    end
```
*Sources: [src/McpPage.ts:57-106], [tests/McpPage.test.ts:28-227]*

---

## 3. Dialog Interception and Action Coordination (`WaitForHelper`)

Page interactions that trigger JavaScript dialogs (`alert`, `confirm`, `prompt`) or page navigation are coordinated by `WaitForHelper` (`src/utils/WaitForHelper.ts`).

### Action Execution and Dialog Interruption
`WaitForHelper.waitForEventsAfterAction` wraps tool actions, attaching a temporary dialog event listener [src/utils/WaitForHelper.ts:115-156]. 

```mermaid
graph TD
    subgraph "Action Execution and Dialog Coordination"
      W1["waitForEventsAfterAction"] --> W2["Attach Dialog Listener"]
      W2 --> W3["Execute Tool Action Callback"]
      W3 --> W4{"Dialog Triggered?"}
      W4 -- Yes --> W5{"handleDialog Provided?"}
      W5 -- Yes --> W6["Accept or Dismiss Dialog"]
      W5 -- No --> W7["Abort Action Signal / Throw Error"]
      W4 -- No --> W8["WaitForStableDom / Navigation Probe"]
    end
```
*Sources: [src/utils/WaitForHelper.ts:13-160]*

Key behaviors of `WaitForHelper`:
*   **Dialog Detection**: Any unhandled dialog aborts the active signal with an `Action interrupted by a dialog` error [src/utils/WaitForHelper.ts:151-154].
*   **Stable DOM Observation**: Monitors `MutationObserver` events inside the renderer context to guarantee the DOM is quiescent before returning control to the agent [src/utils/WaitForHelper.ts:44-100].

---

## 4. McpWorker and Service Worker Collection

Background execution contexts, service workers, and extension workers are modeled via `McpWorker` (`src/McpWorker.ts`) and monitored by `ServiceWorkerConsoleCollector` (`src/collectors/ServiceWorkerCollector.ts`).

### McpWorker Implementation
`McpWorker` wraps a Puppeteer worker `Target`, exposing a stable string ID prefixed by its worker type (`sw` for service workers, `dw` for dedicated workers, `shw` for shared workers) [src/McpWorker.ts:14-26, src/McpWorker.ts:43-52].

### Service Worker Log Collection
`ServiceWorkerConsoleCollector` listens to browser target creation and destruction events [src/collectors/ServiceWorkerCollector.ts:69-94]. For each extension service worker target, a `ServiceWorkerSubscriber` attaches a CDP session, enables `Runtime`, and forwards console messages and uncaught exception details into bounded internal storage [src/collectors/ServiceWorkerCollector.ts:22-67].

```mermaid
graph TD
    subgraph "Worker Subscriptions and Console Collection"
      BW["Browser Target"] -->|targetcreated| SWC["ServiceWorkerConsoleCollector"]
      SWC --> SWS["ServiceWorkerSubscriber"]
      SWS -->|Runtime.enable| CDP["CDPSession"]
      CDP -->|console / exceptionThrown| LOG["addLog Storage"]
    end
```
*Sources: [src/McpWorker.ts:43-89], [src/collectors/ServiceWorkerCollector.ts:22-142]*

---

