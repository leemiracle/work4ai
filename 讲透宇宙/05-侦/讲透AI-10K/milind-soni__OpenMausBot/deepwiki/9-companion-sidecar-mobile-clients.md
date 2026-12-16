<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · page 9 Companion Sidecar & Mobile Clients · fetched 2026-11-19 -->

# Companion Sidecar & Mobile Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companion/README.md](companion/README.md)
- [companion/package.json](companion/package.json)
- [companion/src/control.ts](companion/src/control.ts)
- [companion/src/devices.ts](companion/src/devices.ts)
- [companion/src/index.ts](companion/src/index.ts)
- [companion/src/json-scrub.ts](companion/src/json-scrub.ts)
- [companion/src/listener.ts](companion/src/listener.ts)
- [companion/src/mdns.ts](companion/src/mdns.ts)
- [companion/src/proxy.ts](companion/src/proxy.ts)
- [companion/src/routes.ts](companion/src/routes.ts)
- [companion/src/state.ts](companion/src/state.ts)
- [companion/src/wire.ts](companion/src/wire.ts)
- [companion/test/control.test.ts](companion/test/control.test.ts)
- [companion/test/devices.test.ts](companion/test/devices.test.ts)
- [companion/test/json-scrub.test.ts](companion/test/json-scrub.test.ts)
- [companion/test/large-json.test.ts](companion/test/large-json.test.ts)
- [companion/test/listener.test.ts](companion/test/listener.test.ts)
- [companion/test/mdns.test.ts](companion/test/mdns.test.ts)
- [companion/test/ports.test.ts](companion/test/ports.test.ts)
- [companion/test/proxy-response.test.ts](companion/test/proxy-response.test.ts)
- [companion/test/proxy.test.ts](companion/test/proxy.test.ts)
- [companion/test/relay-auth.test.ts](companion/test/relay-auth.test.ts)
- [companion/test/routes.test.ts](companion/test/routes.test.ts)
- [companion/test/upstream-failure.test.ts](companion/test/upstream-failure.test.ts)
- [companion/test/wire.test.ts](companion/test/wire.test.ts)
- [electron/companion.mjs](electron/companion.mjs)
- [scripts/smoke-phone-relay-auth.cjs](scripts/smoke-phone-relay-auth.cjs)
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)

</details>



The companion system enables secure, remote access and control of an OpenMausBot installation from mobile devices. It consists of a Node.js sidecar process (`companion/src/index.ts`), a desktop-side pairing and device management workflow [src/components/PhoneSetupFlow.tsx:1-21](), a SwiftUI iOS application [ios/App/Session.swift:1-15](), a Jetpack Compose Android application [android/core/Session.kt](), and an ADB-backed phone control skill [skills/phone-harness/SKILL.md:1-10](). The architecture maintains a local-first security posture while supporting seamless failover across local networks, Tailscale tailnets, and managed HTTPS cloud endpoints.

---

## Companion Sidecar (`companion/`)

The companion sidecar runs as a separate Node.js process (`companion/src/index.ts`) to maintain a strict security barrier between public networks and the local harness [companion/src/index.ts:6-12](). It manages discrete ports for devices, control, and harness forwarding:
- **Device Port (`:8810`)**: Public HTTP/WebSocket interface for authenticated mobile devices [companion/src/index.ts:73](). Incoming requests are checked against a strict method/path allowlist (`companion/src/routes.ts`) and scrubbed for provider session tokens (`companion/src/wire.ts`) via `createProxyHandler` (`companion/src/proxy.ts`) [companion/src/proxy.ts:1-13]().
- **Control Port (`:8811`)**: Loopback-only interface hosting the desktop control plane (`companion/src/control.ts`), managing pairing tokens via `DeviceRegistry`, and handling device revocation [companion/src/control.ts:1-14]().
- **Harness Port (`:8799`)**: Local connection target where verified requests are forwarded over loopback [companion/src/index.ts:72]().

For deep technical details on sockets, allowlists, scrubbing, and `DeviceRegistry`, see [Companion Sidecar (companion/)](#9.1).

```mermaid
graph TD
    subgraph "Mobile Device Space"
        iOS["iOSApp"]
        Android["AndroidApp"]
    end

    subgraph "Sidecar Process companion/src/"
        Proxy["createProxyHandler (proxy.ts)"]
        Auth["DeviceRegistry (devices.ts)"]
        Routes["denyReason (routes.ts)"]
        Scrubber["createJsonScrubber (json-scrub.ts)"]
        WireScrubber["createSseScrubber (wire.ts)"]
    end

    subgraph "Local Harness Space"
        Harness["HarnessServer (port 8799)"]
    end

    iOS -- "HTTP/WS Request (Bearer Token)" --> Proxy
    Android -- "HTTP/WS Request (Bearer Token)" --> Proxy
    Proxy -- "authenticate(token)" --> Auth
    Proxy -- "denyReason(method, path)" --> Routes
    Routes -- "Allowed Request" --> Proxy
    Proxy -- "Forward to 127.0.0.1:8799" --> Harness
    Harness -- "HTTP/WS Response" --> Proxy
    Proxy -- "scrub(responseBody)" --> Scrubber
    Proxy -- "createSseScrubber(sseStream)" --> WireScrubber
    Scrubber -- "Sanitized JSON" --> iOS
    WireScrubber -- "Sanitized SSE" --> Android
```
**Sources:** [companion/src/index.ts:6-12](), [companion/src/proxy.ts:1-27](), [companion/src/routes.ts:1-34](), [companion/src/devices.ts:1-20](), [companion/src/wire.ts:1-15](), [companion/src/json-scrub.ts:1-10]()

---

## Phone Setup Flow (Desktop Side)

The desktop application integrates the companion lifecycle directly into the settings interface through `PhoneSetupFlow.tsx` [src/components/PhoneSetupFlow.tsx:1-21](). Pairing is managed via cryptographic verification using `DeviceRegistry` and local advertising via Bonjour (`MdnsResponder`) [companion/src/index.ts:125-133](), [companion/src/control.ts:23-46]().

- **Pairing Wizards**: `PhoneSetupFlow` coordinates QR code generation and connection handshakes [src/components/PhoneSetupFlow.tsx:1-31](). It uses `companionPairingRoute` and `companionPairingRoutePin` to determine the best connection method (hosted, local, Tailscale) [src/lib/companion-pairing.ts:66-187]().
- **State Machine**: `phoneSetupReducer` tracks provisioning states, local fallbacks, and token handshakes [src/lib/phone-setup.ts:37-85]().

For configuration options, settings panels, and pairing state machines, see [Phone Setup Flow (Desktop Side)](#9.2).

```mermaid
graph TD
    DesktopUI["PhoneSetupFlow.tsx (Desktop UI)"]
    CompanionBridge["companionBridge (Electron IPC)"]
    CompanionSidecar["Companion Sidecar (Node.js)"]
    DeviceRegistry["DeviceRegistry (companion/src/devices.ts)"]
    MdnsResponder["MdnsResponder (companion/src/mdns.ts)"]
    PhoneApp["Mobile Companion App"]

    DesktopUI -- "Request Pairing Code/QR" --> CompanionBridge
    CompanionBridge -- "POST /api/pair (via control.ts)" --> CompanionSidecar
    CompanionSidecar -- "Generate Code/Token" --> DeviceRegistry
    CompanionSidecar -- "Advertise via mDNS" --> MdnsResponder
    DesktopUI -- "Display QR Code/Manual Code" --> PhoneApp
    PhoneApp -- "Scan QR / Enter Code" --> CompanionSidecar
    CompanionSidecar -- "Redeem Code" --> DeviceRegistry
    DeviceRegistry -- "Issue Bearer Token" --> PhoneApp
    PhoneApp -- "Connect with Token" --> CompanionSidecar
```
**Sources:** [src/components/PhoneSetupFlow.tsx:22-58](), [src/lib/phone-setup.ts:37-85](), [src/lib/companion-pairing.ts:66-187](), [companion/src/control.ts:23-46](), [companion/src/index.ts:125-133]()

---

## iOS Companion App (`ios/`)

The iOS companion application is structured around a SwiftUI presentation layer and a portable core engine (`CompanionCore`) [ios/App/Session.swift:1-15](). 

- **Session & Client**: `Session.swift` acts as the primary coordinator, driving connection retries and fallback endpoints across LAN, Tailscale, and managed cloud tunnels [ios/App/Session.swift:20-60]().
- **State & Reducer**: `CompanionState` manages incoming message feeds, task lists, and active attention notifications.
- **Views**: SwiftUI screens handle real-time chat rendering, tool approval cards, and computer use streaming [ios/Sources/CompanionCore/Models.swift:16-68]().

For detailed breakdowns of Swift models, view hierarchies, and core connection logic, see [iOS Companion App](#9.3), along with its children:
- [iOS Core: Session, Client & Store](#9.3.1)
- [iOS UI: Chat, Pairing & Views](#9.3.2)

**Sources:** [ios/App/Session.swift:1-25](), [ios/Sources/CompanionCore/Models.swift:16-68]()

---

## Android Companion App (`android/`)

The Android companion application mirrors the feature set of the iOS client using Jetpack Compose and Kotlin [android/core/Session.kt](). 

- **Modular Gradle Design**: Separates domain logic (`core`) from presentation (`app`).
- **Platform Lifecycle**: Employs foreground services and NSD (Network Service Discovery) for zero-config local pairing and background connection persistence.

For implementation specifics, see [Android Companion App](#9.4), and its children:
- [Android Core: Session, Client & Failover](#9.4.1)
- [Android UI & Platform Services](#9.4.2)

**Sources:** [android/core/Session.kt:1-30]()

---

## Android Phone Control (ADB Skill)

Unlike mobile companion apps that act as remote controllers for the desktop bot, the Android phone control system allows the desktop bot to command an Android device [skills/phone-harness/SKILL.md:1-10]().

- **MCP Protocol over ADB**: The `phone-proxy` server maps Model Context Protocol tool calls (e.g., `tap_text`, `read_screen`) to ADB commands [server/drivers/phone-proxy.ts:1-20]().
- **Desktop Interactivity**: `AndroidDevicePanel.tsx` renders live screen frames and telemetry inside the Electron UI via IPC bridges (`electron/android-device.mjs`) [electron/android-device.mjs]().

For documentation on skills, proxy implementation, and tool schemas, see [Android Phone Control (ADB Skill)](#9.5).

```mermaid
graph LR
    subgraph "Desktop Electron Shell"
        UI["AndroidDevicePanel.tsx"]
        IPC["electron/android-device.mjs"]
    end

    subgraph "Harness Server"
        Proxy["server/drivers/phone-proxy.ts"]
    end

    subgraph "Target Device"
        ADB["ADB Daemon / Emulator"]
    end

    UI -- "IPC Request" --> IPC
    IPC -- "MCP Tool Calls" --> Proxy
    Proxy -- "ADB Shell Commands" --> ADB
```
**Sources:** [skills/phone-harness/SKILL.md:1-10](), [server/drivers/phone-proxy.ts:1-15](), [electron/android-device.mjs:1-20]()

---

## Relay Service (`relay/`)

The `relay/` service is a standalone WebSocket relay designed to connect mobile clients to desktop OpenMausBot instances across different networks, especially when direct connections (LAN, Tailscale) are not feasible.

- **WebSocket Splice Pipelines**: `relay/src/server.ts` handles WebSocket connections, splicing data between clients and hosts.
- **Token Authentication**: Ensures secure communication and host registration.
- **Host Registry**: Manages active desktop instances available for connection.

This service is crucial for enabling connectivity in complex network environments and complements the companion sidecar's direct connection capabilities. For details on its architecture, deployment, and how it integrates with the companion system, see [Relay Service (relay/)](#9.6).

**Sources:** [relay/src/server.ts]()

---

