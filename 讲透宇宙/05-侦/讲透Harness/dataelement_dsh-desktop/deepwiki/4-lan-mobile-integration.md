<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/dsh-desktop · page 4 LAN Mobile Integration · fetched 2026-11-13 -->

# LAN Mobile Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/mobile/lan-mobile-bridge.ts](src/main/mobile/lan-mobile-bridge.ts)
- [src/main/mobile/lan-mobile-pages.ts](src/main/mobile/lan-mobile-pages.ts)

</details>



The **LAN Mobile Integration** allows users to control their DSH Desktop instance from a mobile device within the same local network. It facilitates a secure pairing mechanism, a proxied RPC interface for interacting with the Harness process, and a server-side-rendered mobile UI.

## System Overview

The integration consists of a lightweight HTTP server (`LanMobileBridge`) that serves three primary purposes:
1.  **Pairing**: Generating short-lived tokens and QR codes to establish a trusted connection between the desktop and a mobile device.
2.  **RPC Proxy**: Providing a restricted gateway to the Harness backend, allowing the mobile client to list workspaces, manage sessions, and send prompts.
3.  **UI Delivery**: Serving no-framework, server-side-rendered (SSR) HTML pages for the mobile chat interface and the desktop pairing management screen.

### High-Level Interaction Flow

The following diagram illustrates the relationship between the desktop host, the bridge server, and the mobile client:

```mermaid
graph TD
    subgraph "Desktop Host (Electron Main)"
        [LanMobileBridge]
        [HarnessProcess]
    end

    subgraph "Mobile Device"
        [MobileBrowser]
    end

    [MobileBrowser] -- "1. Scan QR / GET /pair?token=..." --> [LanMobileBridge]
    [LanMobileBridge] -- "2. Notify Desktop" --> [LanMobileBridge]
    [MobileBrowser] -- "3. Long-poll /wait/:id" --> [LanMobileBridge]
    [LanMobileBridge] -- "4. POST /rpc (restricted)" --> [HarnessProcess]
    [HarnessProcess] -- "5. Return Data" --> [LanMobileBridge]
    [LanMobileBridge] -- "6. Proxy JSON" --> [MobileBrowser]
```

**Sources:**
- [src/main/mobile/lan-mobile-bridge.ts:50-61]() (Class definition and constructor)
- [src/main/mobile/lan-mobile-bridge.ts:101-109]() (Pairing URL generation)
- [src/main/mobile/lan-mobile-bridge.ts:12-19]() (RPC allowlist definition)

---

## LanMobileBridge Server

The `LanMobileBridge` class implements a Node.js `http.Server` that handles all mobile-related traffic. It enforces strict security boundaries, including IP filtering to ensure only private network addresses can connect, and timing-safe token comparisons for session validation.

Key responsibilities include:
*   **Token Lifecycle**: Rotating pairing tokens every 5 minutes (`PAIRING_TTL_MS`) [src/main/mobile/lan-mobile-bridge.ts:10-10]().
*   **Endpoint Routing**: Distinguishing between loopback-only `/desktop` routes and LAN-accessible `/mobile` routes [src/main/mobile/lan-mobile-bridge.ts:162-210]().
*   **Security**: Verifying `isPrivateAddress` and `isLoopbackAddress` for every request [src/main/mobile/lan-mobile-bridge.ts:127-128]().

For technical details on the server implementation, security checks, and RPC forwarding, see **[LanMobileBridge Server](#4.1)**.

**Sources:**
- [src/main/mobile/lan-mobile-bridge.ts:70-79]() (Server creation and listening)
- [src/main/mobile/lan-mobile-bridge.ts:112-115]() (Token rotation)

---

## Mobile UI Pages

Instead of shipping a heavy frontend framework to the mobile device, the bridge generates static HTML strings with embedded CSS and minimal vanilla JavaScript. This ensures fast loading over LAN and eliminates the need for a complex mobile build pipeline.

The system renders three distinct views:
1.  **Mobile Chat SPA**: A single-page application for interacting with the AI [src/main/mobile/lan-mobile-pages.ts:5-29]().
2.  **Desktop Pairing Page**: Displays the QR code and active connection status [src/main/mobile/lan-mobile-pages.ts:31-45]().
3.  **Approval Wait Screen**: A polling-based UI shown on the mobile device while waiting for the user to approve the connection on the desktop [src/main/mobile/lan-mobile-pages.ts:47-60]().

For details on the CSS-in-JS approach, markdown rendering, and the polling architecture, see **[Mobile UI Pages](#4.2)**.

**Sources:**
- [src/main/mobile/lan-mobile-pages.ts:1-60]() (UI rendering functions)

---

## Code Entity Map

This diagram maps the natural language concepts of the mobile integration to their specific code entities in the `src/main/mobile` directory.

```mermaid
classDiagram
    class "Pairing System" {
        LanMobileBridge.rotatePairingToken()
        LanMobileBridge.pendingPairings
        renderDesktopPairingPage()
    }
    class "Security Gateway" {
        isPrivateAddress()
        isLoopbackAddress()
        verifySameOrigin()
        RPC_ALLOWLIST
    }
    class "UI Generation" {
        renderMobilePage()
        renderPairingWaitPage()
        MobilePageOptions
    }
    class "Network Bridge" {
        LanMobileBridge.handle()
        preferredLanAddress()
        LanMobileBridgeSnapshot
    }

    "Pairing System" --> "Network Bridge" : Uses
    "UI Generation" <-- "Network Bridge" : Calls
    "Security Gateway" -- "Network Bridge" : Protects
```

**Sources:**
- [src/main/mobile/lan-mobile-bridge.ts:12-19]() (RPC_ALLOWLIST)
- [src/main/mobile/lan-mobile-bridge.ts:30-37]() (Snapshot interface)
- [src/main/mobile/lan-mobile-pages.ts:1-3]() (Options interface)

---

