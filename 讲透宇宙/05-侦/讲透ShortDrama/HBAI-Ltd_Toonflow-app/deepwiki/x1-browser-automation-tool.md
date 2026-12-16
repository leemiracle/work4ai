<!-- source: DeepWiki mcp.deepwiki.com · repo HBAI-Ltd/Toonflow-app · extra page Browser Automation Tool · fetched 2026-11-12 -->

# Browser Automation Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/runtime/subAgent.ts
- apps/server/src/agent/teams/index.ts
- apps/server/src/agent/teams/remote.ts
- apps/server/src/agent/tools/subAgent.ts
- apps/server/src/app.ts
- apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue
- packages/providers/src/media/compshare.ts
- packages/teamScaffold/readme.md
- packages/toolScaffold/src/runtime.ts
- packages/tools/browser/src/host.ts
- packages/tools/canvas/src/nodeFocusCard.vue

</details>



## Purpose and Scope
This page details the implementation of the browser automation tool (`@toonflow/tools/browser`), hosted in `[packages/tools/browser/src/host.ts]()`. It provides agent-driven and programmatic browser control using `puppeteer-core`, managing browser runtimes, session states, element reference maps, Chrome DevTools Protocol (CDP) screencasts, input forwarding, and session cleanup.

Sources: `[packages/tools/browser/src/host.ts:1-717]()`

---

## 1. Runtime Initialization & Puppeteer-Core Integration
The core browser automation environment is initialized via `createBrowserRuntime()`, which manages active browser instances, user-agent metadata, child process handles, isolated sessions, and session ownership mappings [packages/tools/browser/src/host.ts:107-114](). 

The module locates valid browser executables (Chrome, Edge, or Chromium) across operating systems (Windows, macOS, Linux) by inspecting environment variables, standard installation directories, or the system `PATH` via `findExecutable()` [packages/tools/browser/src/host.ts:47-72]().

```mermaid
graph TD
    A["AgentAutomationRequest"] --> B["createBrowserRuntime()"]
    B --> C["findExecutable()"]
    C --> D["puppeteer.launch()"]
    D --> E["BrowserSession"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Runtime Initialization Bridging Agent Requests to `createBrowserRuntime()` and `puppeteer.launch()`*

Sources: `[packages/tools/browser/src/host.ts:47-114]()`

---

## 2. Action Schema & Navigation Operations
The browser tool exposes a structured action schema supporting navigation (`open`, `navigate`), accessibility tree generation (`snapshot`), element interaction (`click`, `type`, `scroll`), visual capture (`screenshot`), and tab lifecycle management (`tabs`) [packages/tools/browser/src/host.ts:7-32](). URL validation routines (`isWebUrl`, `isBrowserPageUrl`) ensure that navigation requests adhere to safe HTTP/HTTPS boundaries [packages/tools/browser/src/host.ts:34-45]().

```mermaid
graph TD
    A["BrowserActionSchema"] --> B["open / navigate"]
    A --> C["snapshot"]
    A --> D["click / type / scroll"]
    A --> E["screenshot"]
    A --> F["tabs"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Action Schema Routing to `BrowserSession` Operations*

Sources: `[packages/tools/browser/src/host.ts:7-45]()`

---

## 3. CDP Screencast Subscription & Event Streaming
Through active CDP sessions (`CDPSession`), the runtime subscribes to real-time screencast frames from browser tabs [packages/tools/browser/src/host.ts:26-28](). Frame events are processed through an internal `emit()` function that manages subscriber queues, retaining only the latest frame per subscriber to implement backpressure control and prevent stream buffering delays [packages/tools/browser/src/host.ts:119-135]().

Sources: `[packages/tools/browser/src/host.ts:26-32]`, `[packages/tools/browser/src/host.ts:119-135]()`

---

## 4. Element Reference Maps & Snapshot Management
Each `BrowserSession` maintains an element reference map (`refs`) linking string identifiers to Puppeteer `ElementHandle` instances, alongside accessibility tree snapshots (`snapshot` and `snapshotVersion`) [packages/tools/browser/src/host.ts:22-24](). This mechanism allows language models and automation scripts to interact with DOM elements consistently across sequential tool calls without re-querying selectors.

Sources: `[packages/tools/browser/src/host.ts:22-24]()`

---

## 5. Input Forwarding & Event Handling
User interactions such as typing and key combinations are handled by `pressKey()`, which parses key strings (including modifier aliases like `Ctrl`, `Cmd`, `Meta`, and `Shift`), dispatches down/press events via `page.keyboard`, and guarantees key-up release cleanup inside `finally` blocks [packages/tools/browser/src/host.ts:74-87]().

Sources: `[packages/tools/browser/src/host.ts:74-87]()`

---

## 6. Session Teardown & Lifecycle Management
Browser sessions support explicit teardown and resource cleanup. Unused browser processes and child process references are tracked in a global `processes` set and forcefully terminated via `SIGKILL` upon process exit (`process.once("exit", ...)`) or when sessions are explicitly closed [packages/tools/browser/src/host.ts:14-32]`, `[packages/tools/browser/src/host.ts:110-117]()`.

Sources: `[packages/tools/browser/src/host.ts:14-32]`, `[packages/tools/browser/src/host.ts:110-117]()`

---

