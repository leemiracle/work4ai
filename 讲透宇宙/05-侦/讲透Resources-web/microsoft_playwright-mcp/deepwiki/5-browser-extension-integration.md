<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright-mcp · page 5 Browser Extension Integration · fetched 2026-11-16 -->

# Browser Extension Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.d.ts](config.d.ts)

</details>



## Purpose and Scope

The browser extension mode provides an alternative execution pathway for Playwright MCP, allowing the server to connect to **existing browser sessions** (such as Chrome or Edge) rather than launching new, isolated browser instances [config.d.ts:106-110](). This enables LLM clients to automate pages inside a user's running browser instance, preserving authentication states, cookies, extensions, and bookmarks.

This is a parent page providing a high-level overview of the extension architecture, its configuration, and how it differs from standalone mode. For detailed implementation and setup instructions, see [Extension Setup and Usage](#5.1). For internal CDP relay mechanics, see [CDP Relay and Connection System](#5.2).

Sources: [config.d.ts:106-110](), [extension/manifest.json:1-35]()

## Extension Mode vs Standalone Mode

The Playwright MCP server operates in two distinct execution modes defined by the configuration schema [config.d.ts:33-110](). In standalone mode, Playwright launches a fresh browser instance with a dedicated or temporary user data directory [config.d.ts:37-52](). In extension mode, enabled via `extension: true` [config.d.ts:110](), the server bypasses browser launch and instead attaches to an active user browser tab through a WebSocket relay bridge.

| Aspect | Standalone Mode | Extension Mode |
|--------|----------------|----------------|
| **Lifecycle** | Managed entirely by the MCP server | Managed by user browser & extension service worker |
| **State & Profile** | Temporary or custom `userDataDir` [config.d.ts:49-52]() | User's live profile, extensions, and cookies |
| **Connection** | Direct Playwright driver / IPC | WebSocket relay via `RelayConnection` [extension/src/relayConnection.ts:39-178]() |
| **Targeting** | Automatic page creation / navigation | User-selected browser tab via `ConnectApp` [extension/src/ui/connect.tsx:32-230]() |

Sources: [config.d.ts:37-110](), [extension/src/background.ts:35-220](), [extension/src/relayConnection.ts:39-178]()

### Architectural Overview

The integration bridges natural language automation requests with Chrome DevTools Protocol (CDP) commands executed inside the browser extension.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NLP1["Browser Extension Service Worker"]
        NLP2["Tab Selection & UI Workflow"]
        NLP3["WebSocket CDP Relay Bridge"]
    end

    subgraph CodeEntitySpace
        CE1["TabShareExtension (extension/src/background.ts:35-220)"]
        CE2["ConnectApp (extension/src/ui/connect.tsx:32-230)"]
        CE3["RelayConnection (extension/src/relayConnection.ts:39-178)"]
    end

    NLP1 --- CE1
    NLP2 --- CE2
    NLP3 --- CE3

    CE1 --> CE3
    CE2 --> CE1
    CE3 --> WebSocketProtocol["Chrome Debugger API / CDP"]
```

**Figure 1:** *Mapping natural language extension concepts to code entities.*

Sources: [extension/src/background.ts:35-220](), [extension/src/ui/connect.tsx:32-230](), [extension/src/relayConnection.ts:39-178]()

```mermaid
graph TD
    ConfigEntity["Config (config.d.ts:33-208)"] --> StandaloneMode["Standalone Browser Mode (config.d.ts:37-103)"]
    ConfigEntity --> ExtensionMode["Extension Mode (config.d.ts:106-110)"]
    ExtensionMode --> ExtensionFlag["extension?: boolean"]
    ExtensionFlag --> ExtensionBridge["Playwright Extension Bridge"]

    subgraph CodeEntitySpace
        ConfigEntity
        StandaloneMode
        ExtensionMode
        ExtensionFlag
        ExtensionBridge
    end

    subgraph NaturalLanguageSpace
        NL1["Playwright MCP Server Config"]
        NL2["Launch Fresh Browser Session"]
        NL3["Connect to Existing User Browser"]
    end

    NL1 --- ConfigEntity
    NL2 --- StandaloneMode
    NL3 --> ExtensionMode
```

**Figure 2:** *Configuration schema mapping for browser execution modes.*

Sources: [config.d.ts:33-208](), [config.d.ts:106-110]()

---

## Extension Setup and Usage

To use the extension, you must install the Playwright MCP Bridge extension into your Chromium-based browser (Chrome or Edge) and configure the MCP server with the `--extension` flag or `extension: true` setting [config.d.ts:110](). The extension provides a user interface for selecting which browser tab to expose to the MCP server, alongside support for automated authentication tokens during testing.

For detailed instructions on installation, CLI flags, configuration options, tab selection UI, and test tokens, see [Extension Setup and Usage](#5.1).

Sources: [config.d.ts:106-110](), [extension/src/ui/connect.tsx:32-230]()

---

## CDP Relay and Connection System

Once a browser tab is selected, the extension establishes a WebSocket communication channel with the MCP server. The underlying relay source—housed within extension and core packages—translates incoming MCP tool instructions into Chrome DevTools Protocol (CDP) messages. These messages are forwarded directly to the browser tab using Chrome's `chrome.debugger` API, bridging the gap between remote automation clients and local browser tabs.

For details on the WebSocket relay mechanics, integration with `playwright-core` extension sources, and handling of `cdpEndpoint` and `cdpHeaders`, see [CDP Relay and Connection System](#5.2).

Sources: [extension/src/relayConnection.ts:39-178](), [config.d.ts:70-82]()

---

