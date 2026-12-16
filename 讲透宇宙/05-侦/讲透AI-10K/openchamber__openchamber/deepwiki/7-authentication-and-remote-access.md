<!-- source: DeepWiki mcp.deepwiki.com · repo openchamber/openchamber · page 7 Authentication and Remote Access · fetched 2026-11-19 -->

# Authentication and Remote Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/auth/SessionAuthGate.behavior.test.tsx](packages/ui/src/components/auth/SessionAuthGate.behavior.test.tsx)
- [packages/ui/src/components/auth/SessionAuthGate.test.ts](packages/ui/src/components/auth/SessionAuthGate.test.ts)
- [packages/ui/src/components/auth/SessionAuthGate.tsx](packages/ui/src/components/auth/SessionAuthGate.tsx)
- [packages/ui/src/components/auth/sessionAuthGateState.ts](packages/ui/src/components/auth/sessionAuthGateState.ts)
- [packages/ui/src/components/chat/message/timeFormat.ts](packages/ui/src/components/chat/message/timeFormat.ts)
- [packages/ui/src/components/sections/openchamber/PasskeySettings.tsx](packages/ui/src/components/sections/openchamber/PasskeySettings.tsx)
- [packages/ui/src/components/sections/shared/SettingsSection.tsx](packages/ui/src/components/sections/shared/SettingsSection.tsx)
- [packages/ui/src/hooks/useKeybind.test.ts](packages/ui/src/hooks/useKeybind.test.ts)
- [packages/ui/src/hooks/useKeybind.ts](packages/ui/src/hooks/useKeybind.ts)
- [packages/ui/src/lib/passkeys.ts](packages/ui/src/lib/passkeys.ts)
- [packages/ui/src/lib/shortcuts.test.ts](packages/ui/src/lib/shortcuts.test.ts)
- [packages/ui/src/lib/timeFormat.ts](packages/ui/src/lib/timeFormat.ts)
- [packages/web/server/lib/notifications/push-runtime.js](packages/web/server/lib/notifications/push-runtime.js)
- [packages/web/server/lib/notifications/push-runtime.test.js](packages/web/server/lib/notifications/push-runtime.test.js)
- [packages/web/server/lib/security/request-security.js](packages/web/server/lib/security/request-security.js)
- [packages/web/server/lib/security/request-security.test.js](packages/web/server/lib/security/request-security.test.js)
- [packages/web/server/lib/tts/openai-sdk.js](packages/web/server/lib/tts/openai-sdk.js)
- [packages/web/server/lib/ui-auth/DOCUMENTATION.md](packages/web/server/lib/ui-auth/DOCUMENTATION.md)
- [packages/web/server/lib/ui-auth/session-cookie.js](packages/web/server/lib/ui-auth/session-cookie.js)
- [packages/web/server/lib/ui-auth/session-cookie.test.js](packages/web/server/lib/ui-auth/session-cookie.test.js)
- [packages/web/server/lib/ui-auth/ui-auth.js](packages/web/server/lib/ui-auth/ui-auth.js)
- [packages/web/server/lib/ui-auth/ui-auth.test.js](packages/web/server/lib/ui-auth/ui-auth.test.js)
- [packages/web/server/lib/ui-auth/ui-passkeys.js](packages/web/server/lib/ui-auth/ui-passkeys.js)

</details>



This page details the security architecture, authentication runtimes, and remote access layers of OpenChamber. It covers the `SessionAuthGate` state machine, server-side `ui-auth` and `request-security` modules, cookie-based sessions, client tokens, passkey integration, TunnelSettings for Cloudflare tunnels, the OpenChamber Relay transport, dev tunnels, SSH-based remote instances, and the desktop host switcher.

---

## SessionAuthGate State Machine and UI-Auth Runtime

The `SessionAuthGate` React component is the main gatekeeper for UI authentication, ensuring users must authenticate before accessing the main application. Its internal state machine handles session status polling and login flows.

The main states are:

- `pending`: On initial mount, the gate polls `/auth/session` to check session validity.
- `authenticated`: Session is valid, UI renders normally.
- `locked`: Session invalid or absent; prompts for password or passkey login.
- `rate-limited`: When backend returns a rate-limit error due to excessive login attempts.
- `error`: Network or unexpected errors with exponential backoff retry.

```mermaid
flowchart TD
  AppMount["App Mount"] --> CheckRuntime["isVSCodeRuntime()?"]
  CheckRuntime -- Yes --> Auth["State: authenticated"]
  CheckRuntime -- No --> FetchStat["Fetch /auth/session"]

  FetchStat -- 200 --> Auth
  FetchStat -- 401 --> Locked["State: locked"]
  FetchStat -- 429 --> RateLimited["State: rate-limited"]
  FetchStat -- 5xx/NetworkError --> Retry{"Retries < 4?"}
  
  Retry -- Yes --> FetchStat
  Retry -- No --> Error["State: error"]

  Locked --> Submit["submitPassword()"]
  Submit -- Success --> Auth
  Submit -- Failure --> Locked
```

This state machine also integrates passkey authentication flows and fallback password submission.

### UI-Auth Runtime (Backend)

The backend `ui-auth` runtime manages:

- Session cookie issuance and validation via the `oc_ui_session` cookie scoped by host and port to isolate sessions.
- Rate limiting with lockout and retry windows to mitigate brute force attempts.
- Authentication endpoints including session creation, validation, passkey registration and authentication, session resetting.
- Support for bearer client tokens, enabling trusted-device access that decouples client authentication from UI sessions.

Session cookies are scoped with `HttpOnly` and `SameSite=Lax` flags, with TTL defaults of 12 hours for regular sessions and 7 days for trusted device sessions [packages/web/server/lib/ui-auth/ui-auth.js:16-29]().

The rate limiter tracks failures keyed by client IP or a "no-ip" sentinel when unavailable and enforces a maximum attempts window with a lockout period [packages/web/server/lib/ui-auth/ui-auth.js:33-37]().

The cookie name architecture accounts for a browser security quirk where cookies are shared across ports on the same hostname. The cookie name appends the port (e.g. `oc_ui_session_3000`) when an explicit port is present, isolating sessions per instance [packages/web/server/lib/security/request-security.test.js:84-95]().

```mermaid
graph LR
  UIAuth["UI-Auth Runtime (ui-auth.js)"] -->|Issue and validate| SessionCookie["Cookie: oc_ui_session_<port>"]
  UIAuth -->|Rate limiting| RateLimiter["RateLimiter (IP + no-IP keys)"]
  UIAuth -->|Bearer tokens| ClientTokens["Trusted device client tokens (client-auth)"]
```

Sources:  
`[packages/ui/src/components/auth/SessionAuthGate.tsx:1-172]()`  
`[packages/ui/src/components/auth/sessionAuthGateState.ts:1-10]()`  
`[packages/web/server/lib/ui-auth/ui-auth.js:1-220]()`  
`[packages/web/server/lib/ui-auth/DOCUMENTATION.md]()`  
`[packages/web/server/lib/ui-auth/session-cookie.js]()`  
`[packages/web/server/lib/security/request-security.test.js:84-95]()`

---

## Request Security and Cookie-Based Sessions

The `request-security` runtime provides middleware to protect incoming HTTP requests, particularly WebSocket upgrades, with:

- Enforcement of allowed origins, including trusted packaged client origins (`openchamber-ui://app`, Capacitor WebView origins) [packages/web/server/lib/security/request-security.js:65-69]().
- Extraction of session tokens from well-scoped cookies matching the request host and port [packages/web/server/lib/security/request-security.js:71-92]().
- Rejection of unauthorized WebSocket upgrade attempts with proper HTTP error codes [packages/web/server/lib/security/request-security.js:94-124]().
- Recognition of external hosts via trusted forwarded headers (`x-forwarded-host` and `x-forwarded-proto`), supporting reverse proxy TLS termination scenarios [packages/web/server/lib/security/request-security.js:134-151]().

This ensures that cookies used for session identity are isolated per port (linking with `ui-auth` session cookie naming), and WebSocket connections from unauthorized origins are rejected to prevent CSRF or cross-origin attacks.

```mermaid
sequenceDiagram
  participant Client
  participant ServerSec as RequestSecurity
  participant UIAuth
  Client->>ServerSec: HTTP or WebSocket request with Origin / Cookie
  ServerSec->>UIAuth: Extract session cookie name (per port)
  UIAuth->>ServerSec: Validate session token
  ServerSec-->>Client: Accept or reject (401/403)
```

Sources:  
`[packages/web/server/lib/security/request-security.js:1-164]()`  
`[packages/web/server/lib/security/request-security.test.js:1-154]()`  
`[packages/web/server/lib/ui-auth/session-cookie.js]()`

---

## Passkeys Authentication

OpenChamber supports passwordless authentication using WebAuthn passkeys:

- The browser uses client APIs (`@simplewebauthn/browser`) to register and authenticate passkeys bound to the user [packages/ui/src/components/auth/SessionAuthGate.tsx:2-30]().
- Server-side facilities exist to manage passkey registration options, verify signed assertions, list registered passkeys, and revoke them [packages/web/server/lib/ui-auth/ui-auth.js:12-14]().
- Passkeys bind a credential to the user session with challenge TTLs and secure challenge issuance.
- The `SessionAuthGate` UI integrates passkey login alongside password fallback, providing a smooth user experience [packages/ui/src/components/auth/SessionAuthGate.tsx:23-30]()
- Passkey enrollment status is queried via the authentication runtime [packages/ui/src/components/auth/SessionAuthGate.tsx:26-28]().

This leverages the `ui-passkeys.js` module and associated server APIs to manage WebAuthn lifecycles securely.

Sources:  
`[packages/ui/src/components/auth/SessionAuthGate.tsx:2-30]()`  
`[packages/web/server/lib/ui-auth/ui-passkeys.js]()`  
`[packages/web/server/lib/ui-auth/DOCUMENTATION.md]()`

---

## TunnelSettings and Cloudflare Tunnels

Remote access configuration is exposed to users via the `TunnelSettings` component, allowing control over Cloudflare tunnel modes:

| Mode            | Description                                                  |
|-----------------|--------------------------------------------------------------|
| Quick Tunnel    | Ephemeral tunnels on `trycloudflare.com` for ad-hoc usage.   |
| Managed Remote  | Persistent Cloudflare-managed tunnels with configured domains.|
| Managed Local   | Local daemon controls tunnel lifecycle with custom tokens.   |

Connect links issued with tunnels embed bootstrap tokens (`BootstrapTTL`) typically ranging from 3 minutes to 24 hours, controlling initial connection time limits.

Session cookies issued within tunnel connections have their own TTL (`SessionTTL`), ranging from minutes to days, to balance security with usability.

The `TunnelSettings` UI manages these modes and related bootstrap/token lifecycle parameters.

Sources:  
`[packages/ui/src/components/sections/openchamber/TunnelSettings.tsx]()`

---

## OpenChamber Relay Transport and Dev Tunnels

OpenChamber's Relay transport enables NAT traversal and firewall bypass by relaying encrypted traffic through a hosted or self-hosted relay service:

- The Relay service (often deployed as a Cloudflare Worker) acts as a stateless message broker.
- Hosts establish outgoing WebSocket connections maintaining control and data tunnels.
- Clients connect through the relay, which multiplexes streams (HTTP, SSE, WebSocket).
- Encryption leverages ECDH key agreement with AEAD framing, ensuring end-to-end encrypted tunnels.
- The protocol handles flow control, downstream scheduling, and codec framing.
- Dev tunnels support local developer forwards and debugging, integrating with Electron's relay-dev-tunnel bridge and the server runtime.

```mermaid
graph TD
  RelayService["OpenChamber Relay Service (Cloudflare Worker)"]
  HostClient["Host Client (server/lib/relay/host-client.js)"]
  UIClient["Client Library (ui/src/lib/relay/tunnel-client.ts)"]

  HostClient -->|WebSocket Control/Data| RelayService
  UIClient -->|WebSocket| RelayService
  RelayService -.->|End-to-end encryption layer| EncryptedTunnel
  EncryptedTunnel --> Multiplexer["Tunnel Multiplexing (HTTP, SSE, WS)"]
```

This architecture enables universal connectivity across network boundaries.

Sources:  
`[packages/web/server/lib/relay/DOCUMENTATION.md]()`  
`[packages/web/server/lib/relay/service.js]()`  
`[packages/ui/src/lib/desktopHosts.ts]()`  
`[packages/electron/relay-dev-tunnel.mjs]()`  
`[packages/web/server/lib/dev-tunnel/runtime.js]()`

---

## Desktop Host Switcher, SSH Remotes, and Remote Instances

Multiple OpenChamber instances, including remote hosts, are managed via the desktop app and UI components:

- **DesktopHostSwitcher.tsx** maintains a list of known hosts with status and authentication tokens (`clientToken`) scoped per host [packages/ui/src/components/desktop/DesktopHostSwitcher.tsx:11]().
- Hosts are probed asynchronously to check status (`desktopHostProbe`), with states including online, offline, relayed, and error.
- SSH-based remote instances leverage `desktopSshConnect()` lifecycle managing SSH config resolution, key authentication, control master processes, remote probe, OpenChamber serve startup, and port forwarding phases.

```mermaid
stateDiagram-v2
    [*] --> config_resolved : "Resolve SSH Config"
    config_resolved --> auth_check : "Verify Keys"
    auth_check --> master_connecting : "Spawn SSH ControlMaster"
    master_connecting --> remote_probe : "Check Remote Binary"
    remote_probe --> server_starting : "Run 'openchamber serve'"
    server_starting --> forwarding : "Setup Port Forwards"
    forwarding --> ready : "Tunnel Active"
    ready --> [*]
    
    state ErrorHandling {
      remote_probe --> Error : "Probe Failure"
      server_starting --> Error : "Startup Error"
    }
```

- The `RemoteInstancesPage.tsx` provides UI for onboarding, managing, and pairing remote hosts via pairing links or QR codes.
- Client tokens allow secure desktop host runtime API authentication independent of browser session cookies [packages/ui/src/components/auth/SessionAuthGate.tsx:142-162]().
- Relay-based hosts and SSH remotes coexist transparently for users through integrated host lists and status indicators.

Sources:  
`[packages/ui/src/components/desktop/DesktopHostSwitcher.tsx:1-181]()`  
`[packages/ui/src/lib/desktopHosts.ts]()`  
`[packages/ui/src/lib/desktopSsh.ts]()`  
`[packages/ui/src/components/sections/remote-instances/RemoteInstancesPage.tsx]()`  
`[packages/ui/src/components/auth/SessionAuthGate.tsx:142-162]()`

---

## Child Pages for Details

This page provides a high-level overview of authentication and remote access. For full technical and implementation details, see:

- **7.1 Relay and Tunnels** — Detailed documentation of the OpenChamber Relay transport internals (tunnel-host, host-client), encryption, flow control, Cloudflare Quick and Managed tunnel modes, tunnel authentication, and lifecycle of connect links.
- **7.2 Remote Instances and Host Switching** — Covers the `DesktopHostSwitcher`, probing and status management of desktop hosts, remote SSH instances, onboarding flows, runtime configuration and the `SessionAuthGate` integration.

---

# Summary Diagram

```mermaid
graph LR
  subgraph Authentication
    SessionAuthGate["SessionAuthGate (ui/src/components/auth)"]
    UiAuth["UI-Auth Runtime (web/server/lib/ui-auth)"]
    RequestSec["Request Security Middleware (web/server/lib/security)"]
    Passkeys["Passkeys (ui/src/lib/passkeys.ts)"]
  end

  subgraph Session
    CookieSessions["Cookie-Based Sessions (oc_ui_session)"]
    ClientTokens["Desktop Client Tokens (desktopHosts.ts)"]
  end

  subgraph RemoteAccess
    TunnelSettings["TunnelSettings UI (ui/src/components/sections/openchamber/TunnelSettings.tsx)"]
    RelayTransport["Relay Transport (web/server/lib/relay/, ui/src/lib/relay/)"]
    DevTunnels["Dev Tunnels (electron/relay-dev-tunnel.mjs)"]
    DesktopSwitcher["DesktopHostSwitcher (ui/src/components/desktop/DesktopHostSwitcher.tsx)"]
    RemoteInstances["RemoteInstancesPage (ui/src/components/sections/remote-instances/RemoteInstancesPage.tsx)"]
    SSHRemote["SSH Remote Instances (lib/desktopSsh.ts)"]
  end

  SessionAuthGate --> UiAuth
  UiAuth --> CookieSessions
  SessionAuthGate --> Passkeys
  SessionAuthGate --> ClientTokens
  TunnelSettings --> RelayTransport
  RelayTransport --> DesktopSwitcher
  DesktopSwitcher --> RemoteInstances
  RemoteInstances --> SSHRemote
  RelayTransport <--> DevTunnels
```

---

**Sources:**  
- `[packages/ui/src/components/auth/SessionAuthGate.tsx:1-172]()`  
- `[packages/ui/src/components/auth/sessionAuthGateState.ts:1-10]()`  
- `[packages/web/server/lib/ui-auth/ui-auth.js:1-220]()`  
- `[packages/web/server/lib/security/request-security.js:1-164]()`  
- `[packages/ui/src/lib/passkeys.ts]()`  
- `[packages/ui/src/components/sections/openchamber/TunnelSettings.tsx]()`  
- `[packages/web/server/lib/relay/DOCUMENTATION.md]()`  
- `[packages/web/server/lib/relay/service.js]()`  
- `[packages/ui/src/lib/desktopHosts.ts]()`  
- `[packages/electron/relay-dev-tunnel.mjs]()`  
- `[packages/ui/src/components/desktop/DesktopHostSwitcher.tsx:1-181]()`  
- `[packages/ui/src/components/sections/remote-instances/RemoteInstancesPage.tsx]()`  
- `[packages/ui/src/lib/desktopSsh.ts]()`

---

