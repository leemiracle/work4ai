<!-- source: DeepWiki mcp.deepwiki.com · repo liguobao/ds-harness-remote · page 8 Other Clients and Relay Server · fetched 2026-11-13 -->

# Other Clients and Relay Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/server.ts](apps/server/src/server.ts)
- [apps/server/src/store.ts](apps/server/src/store.ts)
- [apps/server/web/index.html](apps/server/web/index.html)
- [apps/server/web/src/DevicesPage.tsx](apps/server/web/src/DevicesPage.tsx)
- [apps/server/web/src/SiteFooter.tsx](apps/server/web/src/SiteFooter.tsx)
- [apps/server/web/src/main.tsx](apps/server/web/src/main.tsx)
- [apps/vscode/src/extension.ts](apps/vscode/src/extension.ts)
- [apps/vscode/src/remote.ts](apps/vscode/src/remote.ts)
- [apps/vscode/tests/controller.test.ts](apps/vscode/tests/controller.test.ts)
- [apps/vscode/tests/remote.test.ts](apps/vscode/tests/remote.test.ts)
- [apps/vscode/tests/server-api.test.ts](apps/vscode/tests/server-api.test.ts)
- [apps/vscode/tests/sign-out.test.ts](apps/vscode/tests/sign-out.test.ts)

</details>



This page provides an overview of the secondary client applications and the self-hosted infrastructure components in the `ds-harness-remote` ecosystem. This includes the VS Code extension (`apps/vscode`), the browser extension (`apps/browser`), and the self-hosted relay and signaling server (`apps/server`). These components allow users to securely interact with remote DeepSeek Harness workspaces from IDE environments and web browsers, backed by an orchestrating signaling and relay gateway.

For deep technical details, see the child pages:
- [VS Code Extension](#8.1)
- [Browser Extension](#8.2)
- [Relay/Signaling Server](#8.3)

---

## 8.1 VS Code Extension

The VS Code extension (`apps/vscode`) integrates remote DeepSeek Harness workspaces directly into the Visual Studio Code sidebar and command palette. Upon activation, it initializes an extension context, registers tree data providers for remote hosts, and sets up a webview login panel [apps/vscode/src/extension.ts:16-36]().

Key architectural components include:
- **`Controller`**: Manages the extension's lifecycle, user authentication state (`ServerApi`), active host connections, and command routing [apps/vscode/src/extension.ts:44-72]().
- **`RemoteConnection`**: Coordinates secure end-to-end transport sessions with remote hosts using `AdaptiveTransport` and `RemoteClientCore` [apps/vscode/src/remote.ts:22-52](). It uses `werift`-backed WebRTC factories via `loadNodeRtcFactory` when direct or TURN connectivity is available, falling back to relay routing when necessary [apps/vscode/src/remote.ts:36-53]().
- **`ServerApi`**: Handles user login, QR code authentication polling, and device authorization against the relay server [apps/vscode/src/extension.ts:94-117]().

For detailed information on extension activation, remote controllers, server APIs, werift RTC integration, and packaging, see [VS Code Extension](#8.1).

Sources:
- `apps/vscode/src/extension.ts:16-149` [apps/vscode/src/extension.ts:16-149]()
- `apps/vscode/src/remote.ts:22-85` [apps/vscode/src/remote.ts:22-85]()

---

## 8.2 Browser Extension

The browser extension (`apps/browser`) provides lightweight access to remote workspaces directly from web browsers. It packages a background service worker, extension manifest configurations, and a web-based UI client that communicates with the remote server API.

The extension enables users to inspect online devices, check workspace availability, and manage authentication credentials without requiring a dedicated desktop or mobile installation.

For detailed information on the browser extension manifest, background worker logic, UI components, and API client implementation, see [Browser Extension](#8.2).

---

## 8.3 Relay/Signaling Server

The self-hosted relay and signaling server (`apps/server`) acts as the central coordinator for all P2P connection attempts, device registrations, and authentication flows between remote hosts and clients. 

Key architectural components include:
- **`createRemoteServer`**: Initializes the Node.js HTTP server, configures trusted proxy validation, and loads static assets for the web admin UI [apps/server/src/server.ts:154-161]().
- **`Store`**: Manages single-process persistence for registered device descriptors, token hashes, and scrypt-hashed account verifiers [apps/server/src/store.ts:19-31](). It issues short-lived access tokens and refresh tokens [apps/server/src/store.ts:54-63]().
- **Web Admin UI**: Built with React and Ant Design (`apps/server/web/`), providing pages like `DevicesPage` for viewing online host status, renaming devices, and managing authentication state [apps/server/web/src/DevicesPage.tsx:10-70](), [apps/server/web/src/main.tsx:19-67]().

### Diagram: Relay Server and Client Interaction Architecture

```mermaid
graph TD
    subgraph "Clients"
        VSCode["Controller (apps/vscode/src/extension.ts)"]
        Browser["BrowserExt (apps/browser)"]
    end

    subgraph "Relay Server"
        Server["Server (apps/server/src/server.ts)"]
        Store["Store (apps/server/src/store.ts)"]
        Gateway["Gateway (apps/server/src/gateway.ts)"]
    end

    VSCode -->|"ServerApi REST / WebSocket"| Server
    Browser -->|"API Client"| Server
    Server -->|"Reads/Writes Device & Token State"| Store
    Server -->|"Signaling & Relay Transport"| Gateway
```

Sources:
- `apps/server/src/server.ts:1-161` [apps/server/src/server.ts:1-161]()
- `apps/server/src/store.ts:19-96` [apps/server/src/store.ts:19-96]()
- `apps/server/web/src/DevicesPage.tsx:10-72` [apps/server/web/src/DevicesPage.tsx:10-72]()
- `apps/server/web/src/main.tsx:1-68` [apps/server/web/src/main.tsx:1-68]()

For detailed information on gateway routing, ICE/TURN configurations, environment variables, Docker deployment, and the web admin UI, see [Relay/Signaling Server](#8.3).

---

