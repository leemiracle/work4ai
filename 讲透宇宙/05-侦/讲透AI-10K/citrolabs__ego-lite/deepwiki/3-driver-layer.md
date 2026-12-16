<!-- source: DeepWiki mcp.deepwiki.com · repo citrolabs/ego-lite · page 3 Driver Layer · fetched 2026-11-19 -->

# Driver Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release.yml](.github/release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package/ego-browser/src/driver/observe.test.mjs](package/ego-browser/src/driver/observe.test.mjs)
- [package/ego-browser/src/driver/observe.ts](package/ego-browser/src/driver/observe.ts)
- [package/ego-browser/src/run-output-sink.test.mjs](package/ego-browser/src/run-output-sink.test.mjs)
- [package/ego-browser/src/run.ts](package/ego-browser/src/run.ts)

</details>



The `driver/` subdirectory in `package/ego-browser/src/` contains capability-scoped modules responsible for translating high-level helper calls into Chrome DevTools Protocol (CDP) commands. These modules form the core of how `ego-lite` interacts with the browser, abstracting away the complexities of CDP for agent scripts. Each driver module focuses on a specific area of browser interaction, such as input, navigation, or observation.

This page provides a high-level overview of these driver modules and their roles. For detailed explanations of each driver's functionality, including specific helper functions and their underlying CDP interactions, refer to the linked child pages.

Sources:
- [package/ego-browser/src/helpers.ts:1-20]()
- [CONTRIBUTING.md:50-56]()

## Driver Module Overview

The `driver/` directory organizes browser interaction logic into distinct files, each handling a specific set of functionalities. This modular approach enhances maintainability and clarity, allowing developers to quickly locate and understand the code responsible for a particular browser action.

The main `helpers.ts` file re-exports functions from these driver modules, making them available to agent scripts. For example, `click` from `pointer.ts` and `snapshot` from `observe.ts` are directly exposed as top-level helpers via the `helperContext`.

The following diagram illustrates the relationship between the `helpers.ts` entry point and the individual driver modules:

### Driver Architecture
```mermaid
graph TD
    subgraph "Agent Script"
        A["Agent Heredoc (stdin)"]
    end

    subgraph "ego-browser Node.js Runtime"
        A -- "Calls Helper" --> H["src/helpers.ts (helperContext)"]
        H -- "Logic Delegate" --> P["driver/pointer.ts"]
        H -- "Logic Delegate" --> K["driver/keyboard.ts"]
        H -- "Logic Delegate" --> N["driver/nav.ts"]
        H -- "Logic Delegate" --> O["driver/observe.ts"]
        H -- "Logic Delegate" --> W["driver/waits.ts"]
        H -- "Logic Delegate" --> F["driver/files.ts"]
        H -- "Logic Delegate" --> S["driver/screencast.ts"]
    end

    subgraph "CDP Communication"
        P -- "cdp()" --> CDP_API["browser-runtime.ts (sendCDPMessage)"]
        K -- "cdp()" --> CDP_API
        N -- "cdp()" --> CDP_API
        O -- "cdp()" --> CDP_API
        W -- "cdp()" --> CDP_API
        F -- "cdp()" --> CDP_API
        S -- "cdp()" --> CDP_API
    end

    CDP_API -- "JSON-RPC" --> Browser["ego-browser (Chromium)"]
```
Sources:
- [package/ego-browser/src/helpers.ts:25-56]()
- [CONTRIBUTING.md:143-173]()
- [AGENTS.md:8-23]()

### Page Observation: Snapshots and Screenshots

The `observe.ts` module provides functionalities for capturing the state of the web page, including text snapshots, raw DOM snapshots, and screenshots. It also handles evaluating JavaScript expressions within the page context and draining browser events via `drainEvents`. This module is crucial for agents to perceive the current state of the UI and populates the `browserRefMap` used for element resolution.

For details on the `snapshot` workflow, how `browserSnapshotRefsToRefMap` is populated, `captureScreenshot` with DPR scaling, and `drainEvents`, see [Page Observation: Snapshots and Screenshots](#3.1).

Sources:
- [package/ego-browser/src/driver/observe.ts:45-80]()
- [package/ego-browser/src/driver/observe.ts:97-139]()
- [AGENTS.md:17-18]()

### Element Resolution and the RefMap

The `element-resolver.ts` module is responsible for locating elements on the page based on various input types, such as `@N` references, `loc=` locators, CSS selectors, and XPath expressions. It translates these high-level references into `backendNodeId` or `objectId` for CDP interactions. This module is fundamental for any helper that needs to interact with a specific element.

For a deep dive into how `@N` refs, `loc=` locators, CSS selectors, and XPath are resolved, the `RefMap` data structure, `parseRef`, stale-ref fallback via the Accessibility tree, and iframe session routing, see [Element Resolution and the RefMap](#3.2).

Sources:
- [package/ego-browser/src/element-resolver.ts:1-20]()
- [AGENTS.md:16-17]()

### Pointer and Keyboard Input

The `pointer.ts` and `keyboard.ts` modules manage all user input simulations. `pointer.ts` handles mouse-related actions like `click`, `doubleClick`, `hover`, `dragMouse`, and various scrolling operations. `keyboard.ts` manages keyboard interactions such as `pressKey`, `typeText`, `fillInput`, and `dispatchKey`. These modules utilize CDP's `Input.dispatchMouseEvent` and `Input.dispatchKeyEvent` to simulate user input.

For detailed information on CDP `Input` dispatching, key definition mapping, modifier bitfields, and the input event synchronization pattern for reactive frameworks, see [Pointer and Keyboard Input](#3.3).

Sources:
- [CONTRIBUTING.md:51-52]()
- [AGENTS.md:18-18]()

### Navigation, Waits, and File Uploads

This category encompasses several modules that manage page navigation, waiting conditions, and file interactions.
- `nav.ts` provides helpers for navigating to URLs (`gotoUrl`, `gotoAndWait`), managing tabs (`listTabs`, `currentTab`, `switchTab`, `newTab`, `openOrReuseTab`), and handling iframes (`iframeTarget`).
- `waits.ts` offers functions to pause execution until specific conditions are met, such as `waitForLoad`, `waitForElement`, and `waitForNetworkIdle`.
- `files.ts` handles file upload operations via `uploadFile`.
- `downloads.ts` handles monitoring and managing browser file downloads.

For comprehensive details on navigation, tab management, wait primitives, and file operations, see [Navigation, Waits, and File Uploads](#3.4).

Sources:
- [CONTRIBUTING.md:53-56]()
- [AGENTS.md:18-18]()

### Screencast and Video Recording

The `screencast.ts` driver provides the ability to record the browser viewport to a video file. It leverages CDP `Page.startScreencast` to receive frames and uses an internal `VideoRecorder` class (which typically wraps `ffmpeg`) to encode these frames into a WebM file.

For details on `startScreencast`, `stopScreencast`, the `VideoRecorder` implementation, and the `EGO_BROWSER_FFMPEG_PATH` configuration, see [Screencast and Video Recording](#3.5).

Sources:
- [package/ego-browser/src/helpers.ts:55-56]()
- [AGENTS.md:18-18]()

### Input Resolution Mapping
This diagram shows how natural language intent (like "click the button") flows through the code entities in the driver layer to resolve an element and dispatch an event.

```mermaid
graph LR
    subgraph "Input Logic"
        C["click(refOrSelector)"]
    end

    subgraph "Resolution Logic"
        ER["element-resolver.ts"]
        RM["RefMap (@N)"]
        AC["Accessibility Tree"]
    end

    subgraph "CDP Driver"
        P["driver/pointer.ts"]
        DIS["Input.dispatchMouseEvent"]
    end

    C --> ER
    ER -- "Lookup" --> RM
    ER -- "Fallback" --> AC
    ER -- "backendNodeId" --> P
    P --> DIS
```
Sources:
- [package/ego-browser/src/element-resolver.ts:1-17]()
- [package/ego-browser/src/driver/observe.ts:82-90]()
- [AGENTS.md:16-18]()

---

