<!-- source: DeepWiki mcp.deepwiki.com · repo CapacitorSet/box-js · page 4 Browser/HTA Boilerplate Environment · fetched 2026-11-16 -->

# Browser/HTA Boilerplate Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boilerplate.js](boilerplate.js)
- [require_override.js](require_override.js)

</details>



## Purpose and Scope

When `box-js` analyzes HTML Applications (HTAs), browser-targeted HTML files, or Node.js-based malicious scripts, the standard sandbox environment must be extended to support web and Node APIs. Because `box-js` executes synchronously in a Node.js runtime, it prepends a comprehensive boilerplate script (`boilerplate.js`) and intercepts Node's module loading mechanism (`require_override.js`) [boilerplate.js:1-215](), [require_override.js:1-52](). 

This page provides a high-level overview of how these environments are emulated. For detailed implementation specifics, refer to the child pages:
- [DOM, Window and HTA Emulation](#4.1)
- [Node Module Overrides and Network Stubs](#4.2)

```mermaid
graph TD
    A["SampleInput"] --> B["sandboxSetup"]
    B --> C["boilerplate.js"]
    B --> D["require_override.js"]
    C --> E["DOM_Window_HTA_Emulation"]
    D --> F["Node_Module_Overrides"]

    subgraph "Boilerplate Layer"
        C
        D
    end
    
    subgraph "Target Emulation"
        E
        F
    end
```
Sources: `boilerplate.js:1-215`, `require_override.js:1-53`

---

## 4.1 DOM, Window and HTA Emulation

For browser-targeted and HTA samples, scripts expect a complete Document Object Model (DOM), window context, navigation objects, and HTA-specific components. The boilerplate initializes global stubs for `window`, `document`, `navigator`, `location`, and fake DOM elements. It intercepts operations like `innerHTML` and `document.write`, handles dynamic click handlers, and processes embedded script extraction via `extractJSFromHTA` [boilerplate.js:1-166]().

Additionally, the boilerplate includes synchronous implementations of browser-native classes that are normally asynchronous in real browsers, such as a synchronous `Blob` implementation, `Enumerator` and `VBArray` collection helpers, and wrapped decoding functions (`decodeURIComponent`) that automatically log indicators of compromise (IOCs) when suspicious URLs or base64 blobs are decoded [boilerplate.js:128-211]().

For details, see [DOM, Window and HTA Emulation](#4.1).

Sources: `boilerplate.js:1-215`

---

## 4.2 Node Module Overrides and Network Stubs

Many modern malware samples written in JavaScript target Node.js environments or bundle common Node modules. To securely execute these scripts without allowing real system compromise or outbound network traffic, `box-js` overrides the global `require()` function via `require_override.js` [require_override.js:1-52]().

The module override layer intercepts calls to core and third-party packages—such as `child_process`, `fs`, `http`, `net`, `axios`, `socket.io-client`, and `node-machine-id`—redirecting them to controlled sandbox stubs [require_override.js:3-43](). Furthermore, network primitives like `XMLHttpRequest`, `fetch`, local storage helpers, and `URL` objects are stubbed to capture network requests and data manipulation safely.

```mermaid
graph TD
    subgraph "Node_Module_Overrides"
        REQ["require(arg)"] --> CHK{"Is overridden?"}
        CHK -->|Yes| STUB["Return Sandbox Stub"]
        CHK -->|No| ORIG["_origRequire(arg)"]
        
        STUB --> CP["child_process (_execSync, _spawn, _fork)"]
        STUB --> FS["fs (_writeFileSync, _existsSync)"]
        STUB --> NET["net / http / axios / socket.io"]
    end
```
Sources: `require_override.js:1-53`

For details, see [Node Module Overrides and Network Stubs](#4.2).

Sources: `require_override.js:1-53`

---

