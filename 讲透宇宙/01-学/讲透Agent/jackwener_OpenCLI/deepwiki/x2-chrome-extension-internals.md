<!-- source: DeepWiki mcp.deepwiki.com · repo jackwener/OpenCLI · extra page Chrome Extension Internals · fetched 2026-11-13 -->

# Chrome Extension Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [extension/.gitignore](extension/.gitignore)
- [extension/dist/background.js](extension/dist/background.js)
- [extension/icons/icon-128.png](extension/icons/icon-128.png)
- [extension/icons/icon-16.png](extension/icons/icon-16.png)
- [extension/icons/icon-32.png](extension/icons/icon-32.png)
- [extension/icons/icon-48.png](extension/icons/icon-48.png)
- [extension/popup.html](extension/popup.html)
- [extension/popup.js](extension/popup.js)
- [extension/src/background.test.ts](extension/src/background.test.ts)
- [extension/src/background.ts](extension/src/background.ts)
- [extension/src/cdp.test.ts](extension/src/cdp.test.ts)
- [extension/src/cdp.ts](extension/src/cdp.ts)
- [extension/src/protocol.ts](extension/src/protocol.ts)
- [src/browser/cdp.test.ts](src/browser/cdp.test.ts)
- [src/browser/cdp.ts](src/browser/cdp.ts)
- [src/browser/daemon-client.ts](src/browser/daemon-client.ts)
- [src/browser/page.test.ts](src/browser/page.test.ts)
- [src/browser/page.ts](src/browser/page.ts)
- [src/extension-manifest-regression.test.ts](src/extension-manifest-regression.test.ts)
- [src/types.ts](src/types.ts)

</details>



This page covers the technical internals of the `extension/` package, which acts as the Browser Bridge extension for OpenCLI. It implements a Manifest V3 background service worker, a Chrome Debugger Protocol (CDP) client wrapper, a command journal for idempotent execution, a popup UI, and container-window lease management.

---

## 1. Manifest V3 Permissions and Service Worker Lifecycle

The extension runs under Chrome Manifest V3, communicating with the OpenCLI daemon over a WebSocket (`ws://localhost:19825/ext`). The background service worker initializes its runtime identity, handles reconnect loops, and forwards console logs to the daemon [extension/src/background.ts:1-110]().

The service worker gate keeps state rehydration safe: because MV3 workers can be woken by background events before storage has fully reloaded lease states, `workerReady` acts as a synchronization promise that event handlers `await` before processing [extension/src/background.ts:24-36]().

### Natural Language Space to Code Entity Space: Extension Initialization & Connection

```mermaid
graph TD
    A["BackgroundServiceWorkerWake"] --> B["initialize()"]
    B --> C["workerReadyPromise"]
    C --> D["getCurrentContextId()"]
    D --> E["chrome.storage.local.get('opencli_context_id_v1')"]
    E --> F["connect()"]
    F --> G["fetch(DAEMON_PING_URL)"]
    G --> H["WebSocket(DAEMON_WS_URL)"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```

*Sources: [extension/src/background.ts:1-166](), [extension/src/protocol.ts:1-135]()*

---

## 2. Background Service Worker Protocol and Command Journal

The extension processes commands received from the daemon via WebSocket. Each command conforms to the `Command` interface, specifying an `action` and associated parameters [extension/src/protocol.ts:27-106]().

To protect against transient network failures or duplicate deliveries, commands pass through an execution journal (`executeWithJournal`), which caches outcomes for identical command IDs [extension/src/background.ts:15]().

### Command & Journal Execution Flow

```mermaid
graph TD
    A["DaemonWebSocketMessage"] --> B["executeWithJournal"]
    B --> C["CheckJournalCache"]
    C -->|Hit| D["ReturnCachedResult"]
    C -->|Miss| E["DispatchToExecutor"]
    E --> F["cdp.ts / chrome-api.ts"]
    F --> G["StoreInJournalCache"]
    G --> H["ReturnResultToDaemon"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```

*Sources: [extension/src/background.ts:10-16](), [extension/src/protocol.ts:27-124]() *

---

## 3. CDP Attach Logic and Debugger Integration

The CDP wrapper (`extension/src/cdp.ts`) manages connections using `chrome.debugger`. It enforces safety checks by filtering out uninspectable URLs like `chrome://` or `chrome-extension://` tabs [extension/src/cdp.ts:111-114]().

`ensureAttached(tabId, aggressiveRetry)` handles attaching the debugger, running health checks via `Runtime.evaluate`, and retrying upon interference from other extensions [extension/src/cdp.ts:116-171](). `sendDebuggerCommand` wraps `chrome.debugger.sendCommand` with a timeout guard (`CDP_COMMAND_TIMEOUT_MS`) to prevent infinite hangs when pages hit native dialogs [extension/src/cdp.ts:77-108]().

### Sources
*Sources: [extension/src/cdp.ts:1-171]*

---

## 4. Popup UI and Context Management

The extension includes a popup interface (`extension/popup.html`, `extension/popup.js`) that displays connection status, active leases, and profile identities. The profile identity (`context_id`) is stored via `chrome.storage.local` under the key `opencli_context_id_v1` [extension/src/background.ts:20-21]().

### Sources
*Sources: [extension/src/background.ts:38-59](), [extension/popup.html](), [extension/popup.js]()*

---

## 5. Tab Lease and Container-Window Management

OpenCLI manages automation sessions using tab leases and container windows. The background worker tracks attached tabs, window modes (`foreground` vs `background`), and ownership flags (`OPENCLI_CLOSE_OWNED_TAB`) [extension/src/background.test.ts:1-30]() to ensure tabs are correctly grouped, reused, or cleaned up when sessions terminate.

### Sources
*Sources: [extension/src/background.test.ts:1-178]*

---

## 6. Build Scripts and Extension Regression Tests

The extension build pipeline bundles TypeScript modules into distributable artifacts. Regression tests validate the extension manifest structure, permissions, and background compatibility ranges against expected specifications [src/extension-manifest-regression.test.ts]().

### Sources
*Sources: [src/extension-manifest-regression.test.ts]()*

---

