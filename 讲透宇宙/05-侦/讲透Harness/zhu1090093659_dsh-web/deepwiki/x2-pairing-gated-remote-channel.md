<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · extra page Pairing & Gated Remote Channel · fetched 2026-11-13 -->

# 4.2.1 Pairing & Gated Remote Channel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-05-remote-web-ui-loopback-proxy-teardown.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-05-remote-web-ui-loopback-proxy-teardown.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-05-remote-web-ui-loopback-proxy-teardown.md](.agents/notes/implemented/bug-fix/2026-09-05-remote-web-ui-loopback-proxy-teardown.md)
- [.agents/notes/implemented/bug-fix/2026-09-05-remote-web-ui-loopback-proxy-teardown.zh.md](.agents/notes/implemented/bug-fix/2026-09-05-remote-web-ui-loopback-proxy-teardown.zh.md)
- [.agents/notes/implemented/testing/2026-09-08-loopback-abort-poll.i18n.yaml](.agents/notes/implemented/testing/2026-09-08-loopback-abort-poll.i18n.yaml)
- [.agents/notes/implemented/testing/2026-09-08-loopback-abort-poll.md](.agents/notes/implemented/testing/2026-09-08-loopback-abort-poll.md)
- [.agents/notes/implemented/testing/2026-09-08-loopback-abort-poll.zh.md](.agents/notes/implemented/testing/2026-09-08-loopback-abort-poll.zh.md)
- [packages/dsh-i18n/src/client/ru/remote-web-ui.ts](packages/dsh-i18n/src/client/ru/remote-web-ui.ts)
- [packages/dsh-remote-web-ui/README.i18n.yaml](packages/dsh-remote-web-ui/README.i18n.yaml)
- [packages/dsh-remote-web-ui/README.md](packages/dsh-remote-web-ui/README.md)
- [packages/dsh-remote-web-ui/README.zh.md](packages/dsh-remote-web-ui/README.zh.md)
- [packages/dsh-remote-web-ui/src/client/RemoteEntry.tsx](packages/dsh-remote-web-ui/src/client/RemoteEntry.tsx)
- [packages/dsh-remote-web-ui/src/client/RemotePanel.tsx](packages/dsh-remote-web-ui/src/client/RemotePanel.tsx)
- [packages/dsh-remote-web-ui/src/client/RemoteSettingsCard.tsx](packages/dsh-remote-web-ui/src/client/RemoteSettingsCard.tsx)
- [packages/dsh-remote-web-ui/src/client/locales.ts](packages/dsh-remote-web-ui/src/client/locales.ts)
- [packages/dsh-remote-web-ui/src/client/pair-api.ts](packages/dsh-remote-web-ui/src/client/pair-api.ts)
- [packages/dsh-remote-web-ui/src/client/remote-channel.ts](packages/dsh-remote-web-ui/src/client/remote-channel.ts)
- [packages/dsh-remote-web-ui/src/client/remote.module.css](packages/dsh-remote-web-ui/src/client/remote.module.css)
- [packages/dsh-remote-web-ui/src/index.ts](packages/dsh-remote-web-ui/src/index.ts)
- [packages/dsh-remote-web-ui/src/loopback-proxy.ts](packages/dsh-remote-web-ui/src/loopback-proxy.ts)
- [packages/dsh-remote-web-ui/src/pairing.persist.test.ts](packages/dsh-remote-web-ui/src/pairing.persist.test.ts)
- [packages/dsh-remote-web-ui/src/pairing.ts](packages/dsh-remote-web-ui/src/pairing.ts)
- [packages/dsh-remote-web-ui/src/remote-api.ts](packages/dsh-remote-web-ui/src/remote-api.ts)
- [packages/dsh-remote-web-ui/src/remote-channel-boot.ts](packages/dsh-remote-web-ui/src/remote-channel-boot.ts)
- [packages/dsh-remote-web-ui/src/remote-channel-rules.ts](packages/dsh-remote-web-ui/src/remote-channel-rules.ts)
- [packages/dsh-remote-web-ui/src/remote-methods.ts](packages/dsh-remote-web-ui/src/remote-methods.ts)
- [packages/dsh-remote-web-ui/src/routes.ts](packages/dsh-remote-web-ui/src/routes.ts)
- [packages/dsh-remote-web-ui/tests/loopback-proxy.spec.ts](packages/dsh-remote-web-ui/tests/loopback-proxy.spec.ts)
- [packages/dsh-remote-web-ui/tests/pairing.spec.ts](packages/dsh-remote-web-ui/tests/pairing.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-api.spec.ts](packages/dsh-remote-web-ui/tests/remote-api.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-channel-boot.spec.ts](packages/dsh-remote-web-ui/tests/remote-channel-boot.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-channel.spec.ts](packages/dsh-remote-web-ui/tests/remote-channel.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-contract.spec.ts](packages/dsh-remote-web-ui/tests/remote-contract.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-entry.spec.tsx](packages/dsh-remote-web-ui/tests/remote-entry.spec.tsx)
- [packages/dsh-remote-web-ui/tests/remote-upgrade.spec.ts](packages/dsh-remote-web-ui/tests/remote-upgrade.spec.ts)
- [packages/dsh-remote-web-ui/tests/routes.spec.ts](packages/dsh-remote-web-ui/tests/routes.spec.ts)

</details>



This page documents the implementation, data flow, and design of the pairing system and gated remote channel in the dsh-web project, specifically the `dsh-remote-web-ui` plugin. It covers the host-side `PairingService`, device session management, the `/api/pair` routes for pairing operations, the gating of the `/remote` API channel for paired device access, loopback proxying, and related boot and gating rules that enforce pairing security.

---

## Purpose and Scope

The `dsh-remote-web-ui` plugin enables remote access to the DeepSeek Harness (DSH) Web GUI by allowing pairing of remote devices such as phones or other PCs through a QR code token-based flow. The host half manages pairing tokens and device sessions, providing HTTP routes under `/api/pair` that handle token issuance, acceptance, revocation, and heartbeat. 

A gated `/remote` channel proxy acts as the secure transport that trusted paired devices use to forward all GUI-related API requests. The system enforces a strict pairing cookie-based gate on that channel, ensuring only authorized remote devices can access the full Web GUI.

This approach enables seamless remote use of the exact same official Web GUI on mobile or desktop browsers without a separate client interface. The pairing tokens are single-use with expiration, and paired device sessions can be revoked. The system supports LAN binding and optional public tunneling through Cloudflare-based relays.

---

## Key Components

### PairingService (Host-side device session manager)

- Central service maintaining issued pairing tokens and associated *device sessions*.
- Issues one-time pairing tokens with time-limited expiration.
- Tracks active paired devices, marks them online or offline based on heartbeat.
- Supports device session revocation and idle expiration.
- Persists device sessions to disk (default at `$DSH_HOME/remote-web-ui-devices.json`).
- Enforces limits such as maximum paired devices, configuration of offline timeout, and idle expiry.
- Exposes an API for verifying and touching device sessions by device ID.

Defined and implemented in `src/pairing.ts`, including constants for default expiry and offline thresholds, and methods for issuing tokens, accepting tokens to create sessions, revoking sessions, and sweeping expired devices [src/pairing.ts:1-270](), [src/index.ts:24-75]().

---

### Device Sessions and Cookies

- Upon accepting a pairing token, the client receives an HttpOnly cookie carrying a device ID.
- This paired-device cookie authenticates requests over the gated remote channel (`/remote`) and is validated on every request.
- The device ID is never directly rendered for privacy.
- The session can be revoked by stopping the remote access, cutting off all paired devices.

---

### `/api/pair` Route Family (Pairing API)

The plugin mounts multiple exact HTTP routes under `/api/pair/*` that implement pairing operations:

- `POST /api/pair/issue`: Issues a new pairing token and returns a URL containing that token for scanning.
- `POST /api/pair/accept`: Consumes a token to create a paired device session and sets the device cookie.
- `POST /api/pair/stop`: Revokes all paired sessions and active tokens, effectively disabling remote access.
- `POST /api/pair/heartbeat`: Updates last-seen activity for a paired device to keep session online.
- `GET /api/pair/status`: Provides real-time status about paired devices and remote access state.
- `GET /api/pair/events`: Server-Sent Events (SSE) stream providing live updates of pairing state.

These routes enforce strict origin and authority fences:

- Control routes like `/stop` are loopback-only (localhost) for security.
- Accept and heartbeat routes allow LAN or public base URL origins to enable mobile pairing.
- A strong origin and Host header validation ensures requests are same-origin or from trusted LAN hosts.
- The routes set and read the pairing cookie securely.

The full route logic, validation, and fence implementation is in `src/routes.ts` with helper functions like `isTrustedApiRequest()`, `isTrustedHost()`, and cookie readers [src/routes.ts:1-150](), [src/routes.ts:160-280]().

---

### Pairing Gate Listener (`api/gate` Event)

- The plugin listens on the `api/gate` event emitted on every `/api` prefixed request (except on the harness official 0.1.2-alpha.2 runtime cohort this event is un-emitted, but the listener is wired for future compatibility).
- The gate listener calls `isPairedDeviceRequest()` to validate paired-device cookies on remote API calls.
- This enforces an access control layer rejecting unpaired remote requests with HTTP 403.
- It protects the remote channel from unauthorized API calls.

This gate enforcement logic is part of the host plugin main entry in `src/gate.ts` and integrated in `src/index.ts` [src/gate.ts:1-70](), [src/index.ts:10-100]().

---

### Gated `/remote` Channel and Loopback Proxy

- The `/remote` HTTP and WebSocket channel implements the actual remote desktop data transport.
- It proxies approved paired requests to the locally running server on loopback (127.0.0.1) with Host headers rewritten and Origin and cookies stripped.
- This avoids requiring `--trusted-host` flags, as proxy requests appear local to the sibling plugin fences.
- The channel gates every request by checking the pairing cookie before proxying.
- Requests to specific control plane routes (`/api/pair/*`, `/api/update/*`, `/api/plugin-manager/*`) remain local and not proxied.
- Enforcement respects a live policy flag (`requirePairingForLan`) configurable through settings to gate or allow requests without pairing cookie.

Implemented in `src/remote-api.ts`, with:

- `innerPathOf()` to parse incoming `/remote` URL and map to inner local target path.
- `pairedDeviceIdOf()` to extract and verify paired-device cookie or header.
- Proxy functions `proxyLoopbackHttp()` and `proxyLoopbackUpgrade()` to forward HTTP/WebSocket.
- Middleware rejecting requests failing pairing or unsafe paths.

[ src/remote-api.ts:1-170 ]()

---

### Remote Channel Boot & Rules

- The client boot script (`remote-channel-boot.ts`) injects hooks on non-loopback devices to override transport behavior for the remote channel.
- The boot script sets a global flag `__DSH_TRANSPORT__.ownsHost = true` that switches the official Web UI into host mode when run remotely on a paired device.
- This integration allows the configuration plane (settings, credentials, presets) to operate transparently through the gated channel.
- Some paths remain local-only for security.

---

### Loopback Proxy Behavior

- All proxied requests over `/remote` are rewritten to loopback style requests to maintain plugin sandbox security.
- Loopback-only denials enforce that certain sensitive internal endpoints cannot be proxied remotely.
- The loopback proxy drops Origin, cookies, and rewrites Host headers so sibling plugins accept calls as if local.
- Proxied requests forward the internal browser-auth cookie to maintain seamless session.

---

### Live Presence Sweep and Status

- The plugin continuously sweeps device sessions for expiration and offline marking.
- The `/api/pair/events` endpoint streams live device status to the client in Server-Sent Events format.
- The sidebar UI subscribes to this stream for live pairing status updates.

---

## Data Flow Diagram: From User Interaction to Device Session Creation

```mermaid
sequenceDiagram
  participant User
  participant BrowserUI as Browser UI (Client Half)
  participant WebServer
  participant PairingService
  participant DeviceSessionStore

  User->>BrowserUI: Click "Remote Access" / Scan QR code
  BrowserUI->>WebServer: POST /api/pair/issue (request token)
  WebServer->>PairingService: issue() -> generate token + URL
  PairingService->>DeviceSessionStore: store token with expiry
  PairingService-->>WebServer: token + link + LAN addresses
  WebServer-->>BrowserUI: Respond with token link
  User->>BrowserUI: Scan QR or open pairing URL on phone/PC
  BrowserUI->>WebServer: POST /api/pair/accept with token
  WebServer->>PairingService: accept(token)
  PairingService->>DeviceSessionStore: create device session, mark online
  PairingService-->>WebServer: deviceId
  WebServer-->>BrowserUI: Set device cookie, respond OK
  BrowserUI->>User: Load official Web GUI with paired device cookie
```

---

## Component to Code Association Diagram

```mermaid
graph TD
  PairingService[PairingService (src/pairing.ts)]
  Routes[/api/pair Route Family (src/routes.ts)]
  Gate[API Gate Listener (src/gate.ts)]
  RemoteApi[/remote Channel Proxy (src/remote-api.ts)]
  DeviceSessions[Device Session Store]
  LoopbackProxy[Loopback Proxy Functions (src/loopback-proxy.ts)]
  RemoteChannelBoot[Remote Channel Boot Script (src/remote-channel-boot.ts)]

  PairingService --> DeviceSessions
  Routes --> PairingService
  Routes --> Gate
  Gate --> RemoteApi
  RemoteApi --> LoopbackProxy
  RemoteChannelBoot --> RemoteApi
```

---

## Detailed Implementation Notes

### `src/index.ts`

- The plugin entry point exports the `PairingService` and sets up route families.
- Mounts `/api/pair` and `/api/remote` routes, installs the `api/gate` listener which checks every `/api` request for a valid pairing cookie (if enabled by `requirePairingForLan`).
- Handles LAN binding detection, firewall management, tunnel plans for public access, and initialization of the presence sweep pet (`startRemotePresencePet`) that sweeps device sessions on intervals.
- Provides update routes alongside pairing logic.
- Has a declaration merging extending Cordis' `Events` interface for `api/gate` event handler signature.

### `src/pairing.ts`

- Defines state types for tokens, paired devices.
- Uses UUID or random tokens for pairing tokens.
- Methods like:

  - `issue()` to create a new pairing token with expiry.
  - `accept(token)` to exchange token for a new device session and clear token.
  - `revoke(deviceId?)` revoke device sessions selectively or all.
  - `sweep()` periodic cleanup to remove expired or idle sessions.
  - `touchDevice(id)` updates device lastSeen timestamp, returns false if device unknown.

- Supports persistence to disk through JSON file, reloads on startup.

### `src/routes.ts`

- Implements precise route handlers for each `/api/pair/*` endpoint.
- Uses schema validation (Zod) for request bodies.
- Enforces request fences with:

  - `isTrustedApiRequest()` for origin and Host header validation.
  - Loopback checks for control endpoints.
- Sets secure cookies with device ID on accept.
- Responds with structured JSON responses confirming operation status.

### `src/gate.ts`

- Implements `makeGateListener()` which listens to the `api/gate` event.
- Calls `isPairedDeviceRequest()` on incoming requests to validate their paired cookie.
- Returns HTTP 403 if the request lacks valid pairing or is disallowed.
- Ensures that remote `/api` requests must carry validated pairing credentials before they reach sensitive API handlers.

### `src/remote-api.ts`

- Defines enabled methods, route validation, and proxy routing logic.
- Provides `makeRemoteApiRoutes()` to create handlers for the `/remote` prefix.
- On each request:

  - Validates paired-device cookie presence if pairing required.
  - Validates safe paths with no traversal.
  - Enforces local-only control-plane routes.
  - Proxies approved requests to the loopback web server with header rewrite.
- On WebSocket upgrades (`/remote` WS requests), similarly validates and proxies.
- Local webServer port and pairing service instance are provided as dependencies.

### `src/remote-channel-boot.ts`

- Contains a boot script injected into remote clients on boot for the paired devices.
- Sets `__DSH_TRANSPORT__.ownsHost = true` when running on a non-loopback origin.
- This flag causes the official Web GUI client to operate in a host mode, where local settings and control surfaces are accessible remotely through the gate.

---

## Summary Table of Relevant Routes

| Route                  | Purpose                          | Origin Fence               | Cookie Required                 |
|------------------------|---------------------------------|----------------------------|--------------------------------|
| POST `/api/pair/issue` | Issue one-time pairing token    | loopback only              | no                             |
| POST `/api/pair/accept`| Accept a pairing token           | LAN or public base URL     | no (sets pairing cookie)       |
| POST `/api/pair/stop`  | Revoke all devices and tokens    | loopback only              | yes                            |
| POST `/api/pair/heartbeat` | Refresh device lastSeen     | LAN or public base URL     | yes (cookie or header)         |
| GET `/api/pair/status` | Get live pairing state           | LAN or public base URL     | yes                            |
| GET `/api/pair/events` | Server-Sent Events update stream | LAN or public base URL     | yes                            |
| `/remote/*`            | Proxy remote desktop API requests| Any paired device (gated)  | yes                            |

---

## Security Model Summary

- When the `requirePairingForLan` setting is **true (default)**, every remote `/remote/*` API call must carry a valid paired-device cookie or header credential.
- The gate listener blocks any `/api` call from unpaired remote origins.
- Loopback callers (`127.0.0.1`) bypass pairing enforcement.
- The pairing token is single-use and expires, preventing unauthorized reuse.
- Stop/revoke operations disable pairing sessions and thus remote access immediately.
- Local control planes and sensitive endpoints do not proxy or permit remote calls.
- The token issuance and acceptance flow enforces strict origin and host header checking to prevent DNS rebinding / CSRF.

---

## Sources

- `packages/dsh-remote-web-ui/src/index.ts:1-145`  
- `packages/dsh-remote-web-ui/src/pairing.ts:1-270`  
- `packages/dsh-remote-web-ui/src/routes.ts:1-150,160-280`  
- `packages/dsh-remote-web-ui/src/gate.ts:1-70`  
- `packages/dsh-remote-web-ui/src/remote-api.ts:1-170`  
- `packages/dsh-remote-web-ui/src/remote-channel-boot.ts`  
- `packages/dsh-remote-web-ui/README.md:1-35`  
- `packages/dsh-remote-web-ui/README.zh.md:1-65`

---

