<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright · extra page Chrome Extension and CDP Relay · fetched 2026-11-19 -->

# 8.3.1 Chrome Extension and CDP Relay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/README.md](packages/extension/README.md)
- [packages/extension/src/background.ts](packages/extension/src/background.ts)
- [packages/extension/src/connectedTabGroup.ts](packages/extension/src/connectedTabGroup.ts)
- [packages/extension/src/pendingConnection.ts](packages/extension/src/pendingConnection.ts)
- [packages/extension/src/relayConnection.ts](packages/extension/src/relayConnection.ts)
- [packages/extension/src/ui/connect.css](packages/extension/src/ui/connect.css)
- [packages/extension/src/ui/connect.tsx](packages/extension/src/ui/connect.tsx)
- [packages/extension/src/ui/status.tsx](packages/extension/src/ui/status.tsx)
- [packages/extension/src/ui/tabItem.tsx](packages/extension/src/ui/tabItem.tsx)
- [packages/playwright-core/src/tools/index.ts](packages/playwright-core/src/tools/index.ts)
- [packages/playwright-core/src/tools/mcp/browserFactory.ts](packages/playwright-core/src/tools/mcp/browserFactory.ts)
- [packages/playwright-core/src/tools/mcp/browserModel.ts](packages/playwright-core/src/tools/mcp/browserModel.ts)
- [packages/playwright-core/src/tools/mcp/cdpRelay.ts](packages/playwright-core/src/tools/mcp/cdpRelay.ts)
- [packages/playwright-core/src/tools/mcp/cdpRelayV2.ts](packages/playwright-core/src/tools/mcp/cdpRelayV2.ts)
- [packages/playwright-core/src/tools/mcp/extensionContextFactory.ts](packages/playwright-core/src/tools/mcp/extensionContextFactory.ts)
- [packages/playwright-core/src/tools/mcp/protocol.ts](packages/playwright-core/src/tools/mcp/protocol.ts)
- [packages/playwright-core/src/tools/utils/extension.ts](packages/playwright-core/src/tools/utils/extension.ts)
- [packages/utils/chromiumChannels.ts](packages/utils/chromiumChannels.ts)
- [tests/extension/cli.spec.ts](tests/extension/cli.spec.ts)
- [tests/extension/extension-fixtures.ts](tests/extension/extension-fixtures.ts)
- [tests/extension/extension.spec.ts](tests/extension/extension.spec.ts)
- [tests/extension/multi-connection.spec.ts](tests/extension/multi-connection.spec.ts)
- [tests/extension/playwright.config.ts](tests/extension/playwright.config.ts)
- [tests/extension/tab-grouping.spec.ts](tests/extension/tab-grouping.spec.ts)
- [tests/extension/tab-management.spec.ts](tests/extension/tab-management.spec.ts)
- [tests/mcp/remote-endpoint.spec.ts](tests/mcp/remote-endpoint.spec.ts)

</details>



This page documents the Playwright Chrome Extension and the associated CDP (Chrome DevTools Protocol) Relay that bridges the extension tabs to Playwright over CDP. It covers the core implementation details of the `packages/extension` components, including the background service worker, the relay connection to the CLI/MCP server, management of connected tab groups, the connection UI, and the `cdpRelay` server that facilitates browser automation connections. This leaf page provides a comprehensive technical overview of key components, data flows, class responsibilities, and important functions/classes.

---

## Overview and Purpose

Playwright uses a specialized Chromium extension to enable deep browser automation functionalities in MCP (Model Context Protocol) mode. The extension consists of a background service worker and UI pages that manage tab connections, user permissions, and debugging attachments. It connects over WebSocket to a local CDP relay server, which then connects to Playwright's MCP backend. This design enables Playwright to control browser tabs remotely via CDP while integrating tightly with the Chrome extension to mimic native DevTools debugging communication.

The CDP Relay server acts as a bridge, forwarding Chrome DevTools Protocol commands and events bidirectionally between the Playwright MCP server and the Chrome extension. It provides distinct WebSocket endpoints for both the Playwright CLI/MCP server (`/cdp/{uuid}`) and the extension WebSocket (`/extension/{uuid}`). The extension UI (connect page) allows users to select and authorize tabs for automation and manages connection status.

---

## Core Components and Their Responsibilities

### 1. Background Service Worker (`packages/extension/src/background.ts`)

- **Role:** The core persistent part of the Chrome extension that manages all active connections and communication with Playwright clients.
- **Responsibilities:**
  - Listening to inbound messages from UI pages and tabs.
  - Maintaining connection state and managing `ConnectedTabGroup` instances representing connected tab groups.
  - Handling messages for:
    - `connectionRequested` — storing pending connections for user approval.
    - `getTabs` — enumerating all tabs eligible for debugging (excluding non-debuggable ones and already connected tabs).
    - `connectToTab` — authorizing and creating an active connected tab group for a specific tab.
    - `getConnectionStatus` — reporting all active connections and their tabs.
    - `disconnect` — terminating active connections.
    - `keepalive` — keeping the background service worker alive in Manifest v3.
  - Managing tab grouping under a uniquely styled Chrome tab group to visually cluster tabs connected by Playwright.
  - Enforcing one-client-per-tab exclusivity and closing the selection tab after connecting a real tab.
  - Opening a status tab when the extension icon is clicked.
- **Key Class:** `PlaywrightExtension`

### 2. CDP Relay Server (`packages/playwright-core/src/tools/mcp/cdpRelay.ts`)

- **Role:** A WebSocket server that bridges Playwright MCP and the Chrome extension, forwarding CDP messages and Firefox DevTools-like communication transparently.
- **Key Class:** `CDPRelayServer`
- **Functionality:**
  - Serves two WebSocket endpoints:
    - `/cdp/{uuid}`: Full CDP interface exposed to Playwright MCP.
    - `/extension/{uuid}`: Extension WebSocket connection to the relay.
  - Generates unique endpoint paths with UUIDs on each run.
  - Exposes methods to:
    - Start listening on an ephemeral port.
    - Open the extension connect page inside the browser with relay URL, client info, and protocol version query parameters.
    - Await extension connection with a timeout, optionally secured with a token.
    - Forward messages bidirectionally between the MCP server and the extension.
    - Handle protocol version compatibility and connection errors gracefully.
  - Uses environment variables to override protocol version and extension connection timeout for testing.
  - Invokes Playwright to connect to the Chromium extension via CDP through the relay.
- **Message Flow:** Relays CDP commands/events from MCP server to extension, which uses Chrome debugger APIs to control tabs.
  
### 3. Extension Browser Factory (`packages/playwright-core/src/tools/mcp/extensionContextFactory.ts`)

- **Role:** Factory function to create a Playwright `Browser` instance connected to the browser via extension relay.
- **Function:** `createExtensionBrowser(channel, executablePath, customUserDataDir, profileDirName, clientName)`
- **Process:**
  - Determines the user-data directory and profile containing the extension, either from environment or defaults.
  - Validates the extension is installed in the profile directory using `findPlaywrightExtensionProfile` and `isExtensionInstalledInProfile`.
  - Instantiates `CDPRelayServer` and starts the relay.
  - Waits for the extension to connect to the relay server, opening the extension's connect page automatically.
  - Connects Playwright to the relay's CDP endpoint using `chromium.connectOverCDP`.
  - Attaches `disconnected` event to clean up the relay server on browser closure.
- **Errors:** Throws if the extension is not installed or executable is not found.

### 4. Extension UI (Connect Page) (`packages/extension/src/ui/connect.tsx`)

- **Role:** React-based user interface for the extension's connection page (`connect.html`) where users authorize Playwright connections.
- **Functionality:**
  - Parses query parameters for relay URL (`mcpRelayUrl`), protocol version, and optional token.
  - Validates that the relay URL points to localhost to ensure security.
  - Checks protocol version compatibility, displaying an error UI if the client asks for an unsupported version.
  - Sends a `connectionRequested` message to the background service worker to register the connection attempt.
  - Displays a tab selector UI where users can see available tabs.
  - Presents warnings and security notices explaining the risks of allowing full browser access.
  - Allows user to "Allow & select" a tab to authorize its connection to Playwright.
  - Automatically tries to connect if a valid auth token is provided in URL (token-bypass).
  - Sends periodic keepalive pings to keep the MV3 service worker from being suspended during user interaction.
- **UI States:** Connecting, Connected, Error (including version mismatch), and tab selection.
- **Security:** Prevents unauthorized connections with token and hostname checks.

### 5. Relay Connection (`packages/extension/src/relayConnection.ts`)

- **Role:** Manages the in-extension WebSocket connection to the CDP relay server and forwarding of CDP commands/events.
- **Responsibilities:**
  - Opens WebSocket connection to the relay server's extension WebSocket endpoint.
  - Maintains a registry of tabs with active debugger attachments.
  - Handles attaching/detaching Chrome debugger to tabs using the Chrome `debugger` API.
  - Forwards predetermined allowed Chrome commands (`chrome.debugger.attach`, `chrome.debugger.detach`, `chrome.debugger.sendCommand`, `chrome.tabs.create`, `chrome.tabs.remove`) from the relay to Chrome APIs.
  - Listens to Chrome debugger events (`onEvent`, `onDetach`) and Chrome tabs events (`onCreated`, `onRemoved`) and forwards them back to the relay.
  - Implements automatic reattach logic for detached tabs with cooldowns to provide reliability.
  - Provides `ontabattached`, `ontabdetached`, and `onclose` callbacks for higher-level management.
  - Supports a handshake with Playwright indicating initialization completed to enable replaying buffered CDP traffic.

---

## Data Flow and Interactions

```mermaid
flowchart TD
  subgraph Playwright_MCP_Server
    MCP[Playwright MCP CLI/Server]
    CDPRelay["CDPRelayServer (cdpRelay.ts)"]
    ExtFactory["createExtensionBrowser() (extensionContextFactory.ts)"]
  end

  subgraph Chromium_Browser
    Browser[Chromium Browser with Playwright Extension]
    ConnectPage["Extension Connect Page UI (ui/connect.tsx)"]
    Background["Extension Background SW (background.ts)"]
    RelayConn["RelayConnection (relayConnection.ts)"]
    ConnectedGroup["ConnectedTabGroup (connectedTabGroup.ts)"]
    Tabs["Chrome Tabs (via chrome.debugger API)"]
  end

  MCP -- WebSocket CDP connection --> CDPRelay
  CDPRelay -- WebSocket relay --> RelayConn
  RelayConn -- chrome.debugger API --> Tabs
  Background -- manages --> ConnectedGroup
  ConnectPage <-- Messaging --> Background
  ConnectPage -- connects --> RelayConn
  ExtFactory -- launches --> Browser
  Browser -- hosts --> ConnectPage & Background & Tabs
```

- Playwright MCP launches a browser connected over CDP via `createExtensionBrowser`.
- `CDPRelayServer` exposes WebSocket endpoints and manages relay of CDP messages.
- Extension UI (`connect.html`) connects to the relay's extension endpoint to establish communication.
- The background service worker manages connection states and user interactions.
- `RelayConnection` inside the extension handles all Chrome debugger API forwarding.
- Connected tabs are grouped visually using `ConnectedTabGroup`.
- Chrome tabs are controlled via the debugger APIs exposed by the extension.

---

## Detailed Technical Explanation

### CDP Relay Server (`CDPRelayServer`)

- Instantiated with browser channel, executable path, user data directory, and profile directory parameters.
- Generates unique WebSocket paths for CDP (`/cdp/{uuid}`) and extension WebSocket (`/extension/{uuid}`).
- Uses `WSServer` to listen on an ephemeral port, only allowing upgrade requests to these paths.
- Incoming `/cdp/{uuid}` connections are accepted as MCP CLI clients; `/extension/{uuid}` are accepted as extension clients.
- Upon start, launches a Chromium browser process and opens the extension's connect page with parameters including:
  - `mcpRelayUrl` (WebSocket URL of the relay)
  - `client` JSON-encoded client info (client name)
  - Requested `protocolVersion`
  - Optional authorization `token`
- Awaits extension WebSocket connection, enforcing a timeout (default 30 seconds).
- Upon connection:
  - Establishes a `chromium.connectOverCDP` connection to the relay's CDP endpoint.
  - Returns the Playwright `Browser` instance for automation.
- Failure to connect yields informative errors including instructions to verify extension installation or token correctness.
- Supports protocol version overriding via the `PWTEST_EXTENSION_PROTOCOL` environment variable.

### Background Service Worker (`PlaywrightExtension`)

- Holds sets of active connections (`_connections`) and pending connections awaiting user approval (`_pendingConnections`).
- Assigns unique increasing IDs to connection groups.
- Listens on the Chrome runtime message bus for commands such as:
  - `connectionRequested`: Adds a new pending connection keyed by the selector tab.
  - `getTabs`: Returns tabs excluding:
    - Non-debuggable URLs (e.g., `chrome:`, `edge:`, `devtools:` schemes).
    - Tabs already connected to other clients.
  - `connectToTab`: Converts a pending connection into an active `ConnectedTabGroup`.
    - Creates a new `ConnectedTabGroup` that manages tab grouping and RelayConnection lifecycle.
    - Moves the selected tab into a uniquely styled Playwright group for that client.
    - Removes the connect page tab to clean up UI.
  - `getConnectionStatus`: Returns current clients and connected tabs for status UI.
  - `disconnect`: Closes a connected tab group by ID.
  - `keepalive`: Used by the connect page to keep the service worker alive.
- Listens on the extension icon click to open a status page (`status.html`) listing connection statuses.
- Handles tab grouping, attaching/detaching tabs, and lifecycle events through `ConnectedTabGroup`.

### Extension UI (`ConnectApp` React Component)

- On load, parses URL parameters:
  - Checks `mcpRelayUrl` for relay WebSocket URL; enforces localhost access.
  - Reads requested `protocolVersion` and validates compatibility (supports version 2).
  - Obtains optional `token` for auto-authorization.
- Sends `connectionRequested` message to background script to start handshake.
- If token matches expected value, automatically connects; otherwise, displays list of tabs.
- Queries tabs via background messaging for user selection.
- Allows user to authorize connection by clicking "Allow & select" on a tab item.
- Presents connection status banners:
  - Warnings about exposure of browser data.
  - Errors for invalid token or protocol mismatch.
- Issues `keepalive` messages every 20 seconds to prevent MV3 background worker suspension.

### Relay Connection (`RelayConnection`)

- Manages a WebSocket connection to the relay server's extension endpoint.
- Maintains a set of attached tab IDs for which the debugger is attached.
- Forwards chrome.* API commands coming from the relay only if they belong to the allow-list:
  - `chrome.debugger.attach`
  - `chrome.debugger.detach`
  - `chrome.debugger.sendCommand`
  - `chrome.tabs.create`
  - `chrome.tabs.remove`
- Receives Chrome debugger API events and forwards them to the relay:
  - Debugger events such as `onEvent`, `onDetach`
  - Tab events such as `onCreated`, `onRemoved`
- Implements logic to automatically re-attach debugger after unexpected detach events with back-off cooldown.
- Provides methods to attach/detach tabs explicitly from the connected tab group.
- Signals relay client once initialization completes by sending `extension.initialized` event.

---

## Mapping System Names to Code Entities

```mermaid
flowchart TD
  subgraph MCP_Server
    MCP[Model Context Protocol (MCP) CLI/Server]
    CDPRelay["CDPRelayServer\n(packages/playwright-core/src/tools/mcp/cdpRelay.ts)"]
    ExtFactory["createExtensionBrowser()\n(packages/playwright-core/src/tools/mcp/extensionContextFactory.ts)"]

    MCP --> CDPRelay
    CDPRelay --> ExtFactory
  end

  subgraph Chrome_Extension
    ExtBackground["PlaywrightExtension (background.ts)\n(packages/extension/src/background.ts)"]
    ExtRelayConn["RelayConnection (relayConnection.ts)\n(packages/extension/src/relayConnection.ts)"]
    ExtUI["ConnectApp React UI (ui/connect.tsx)\n(packages/extension/src/ui/connect.tsx)"]
    ConnectedTabGroup["ConnectedTabGroup\n(packages/extension/src/connectedTabGroup.ts)"]

    ExtUI --> ExtBackground
    ExtBackground --> ConnectedTabGroup
    ExtBackground --> ExtRelayConn
    ExtRelayConn --> ConnectedTabGroup
  end

  CDPRelayServer <--> RelayConnection
```

- The Playwright MCP CLI/Server communicates with the `CDPRelayServer`.
- `createExtensionBrowser` bootstraps the browser and relay connection.
- The Chrome extension background worker `PlaywrightExtension` manages active connections.
- `RelayConnection` bridges WebSocket messages and the Chrome Debugger API.
- The `ConnectApp` React component provides the tab connection UI.
- `ConnectedTabGroup` manages tabs grouped for a specific client.

---

## Summary Table of Key Components

| Component                      | Location                                                         | Role                                                    |
|-------------------------------|------------------------------------------------------------------|---------------------------------------------------------|
| `CDPRelayServer`               | `packages/playwright-core/src/tools/mcp/cdpRelay.ts`           | WebSocket server relaying CDP between MCP and extension.|
| `createExtensionBrowser()`    | `packages/playwright-core/src/tools/mcp/extensionContextFactory.ts` | Initializes browser connection over extension relay.    |
| `PlaywrightExtension`          | `packages/extension/src/background.ts`                         | Background service worker managing tab connections.      |
| `RelayConnection`              | `packages/extension/src/relayConnection.ts`                     | Forwards CDP commands and manages Chrome debugger API.   |
| `ConnectApp React component`   | `packages/extension/src/ui/connect.tsx`                         | UI for selecting and authorizing tabs for Playwright.   |
| `ConnectedTabGroup`            | `packages/extension/src/connectedTabGroup.ts`                   | Tracks and manages tab groups connected to Playwright.  |

---

## Additional Details and Notes

- **Extension Installation Validation:** The relay and extension browser factory validate that the Playwright extension is installed in the browser profile by inspecting expected directories and Preferences files (`findPlaywrightExtensionProfile`, `isExtensionInstalledInProfile`).
- **Manifest V3:** The Chrome extension uses Manifest V3 service workers in the background, requiring keepalive pings to avoid suspension.
- **Security:** Connections may be token-protected using `PLAYWRIGHT_MCP_EXTENSION_TOKEN`. Connect page ensures the relay URL is local loopback only.
- **Protocol Versioning:** Relay supports protocol version control. The connect page checks requested version compatibility, rejecting unsupported clients.
- **Tab Grouping:** Tabs authorized for Playwright are grouped under uniquely colored and titled Chrome tab groups (e.g., "Playwright · clientName") to visually distinguish automation-controlled tabs.
- **Tests and Coverage:** The `tests/extension` directory contains extensive test scenarios validating tab connection, navigation, worker evaluation, snapshotting, and group behavior.

---

# References

- `packages/playwright-core/src/tools/mcp/cdpRelay.ts:64-146`  
- `packages/playwright-core/src/tools/mcp/extensionContextFactory.ts:29-50`  
- `packages/extension/src/background.ts:41-161`  
- `packages/extension/src/ui/connect.tsx:17-192`  
- `packages/extension/src/relayConnection.ts:61-197`  
- `packages/extension/src/connectedTabGroup.ts:72-130`  
- `packages/playwright-core/src/tools/utils/extension.ts:17-101`

---

This detailed documentation provides an in-depth understanding of Playwright's Chrome extension-based automation architecture, how it connects and manages browser tabs via the CDP relay, and enables secure and robust browser automation within Chromium-based browsers.

---

