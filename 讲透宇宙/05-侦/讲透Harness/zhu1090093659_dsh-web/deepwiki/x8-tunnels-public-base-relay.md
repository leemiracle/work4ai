<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · extra page Tunnels, Public Base & Relay · fetched 2026-11-13 -->

# 4.2.2 Tunnels, Public Base & Relay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-09-doctor-capsule-windows-spawn-and-named-tunnel-flags.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-09-doctor-capsule-windows-spawn-and-named-tunnel-flags.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-09-doctor-capsule-windows-spawn-and-named-tunnel-flags.md](.agents/notes/implemented/bug-fix/2026-09-09-doctor-capsule-windows-spawn-and-named-tunnel-flags.md)
- [.agents/notes/implemented/bug-fix/2026-09-09-doctor-capsule-windows-spawn-and-named-tunnel-flags.zh.md](.agents/notes/implemented/bug-fix/2026-09-09-doctor-capsule-windows-spawn-and-named-tunnel-flags.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-13-remote-web-ui-tunnel-reconnect-trust.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-13-remote-web-ui-tunnel-reconnect-trust.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-13-remote-web-ui-tunnel-reconnect-trust.md](.agents/notes/implemented/bug-fix/2026-09-13-remote-web-ui-tunnel-reconnect-trust.md)
- [.agents/notes/implemented/bug-fix/2026-09-13-remote-web-ui-tunnel-reconnect-trust.zh.md](.agents/notes/implemented/bug-fix/2026-09-13-remote-web-ui-tunnel-reconnect-trust.zh.md)
- [.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.i18n.yaml](.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.md](.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.md)
- [.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.zh.md](.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.zh.md)
- [market/worker/src/relay.js](market/worker/src/relay.js)
- [market/worker/wrangler.jsonc](market/worker/wrangler.jsonc)
- [packages/dsh-doctor/src/agent/capsule.ts](packages/dsh-doctor/src/agent/capsule.ts)
- [packages/dsh-doctor/src/agent/dsh-process.ts](packages/dsh-doctor/src/agent/dsh-process.ts)
- [packages/dsh-doctor/src/agent/launch.ts](packages/dsh-doctor/src/agent/launch.ts)
- [packages/dsh-doctor/src/core/store.ts](packages/dsh-doctor/src/core/store.ts)
- [packages/dsh-doctor/tests/core-store-eperm.spec.ts](packages/dsh-doctor/tests/core-store-eperm.spec.ts)
- [packages/dsh-doctor/tests/core-store.spec.ts](packages/dsh-doctor/tests/core-store.spec.ts)
- [packages/dsh-doctor/tests/dsh-process.spec.ts](packages/dsh-doctor/tests/dsh-process.spec.ts)
- [packages/dsh-remote-web-ui/src/public-base.ts](packages/dsh-remote-web-ui/src/public-base.ts)
- [packages/dsh-remote-web-ui/src/tunnel.ts](packages/dsh-remote-web-ui/src/tunnel.ts)
- [packages/dsh-remote-web-ui/tests/public-base.spec.ts](packages/dsh-remote-web-ui/tests/public-base.spec.ts)
- [packages/dsh-remote-web-ui/tests/tunnel.spec.ts](packages/dsh-remote-web-ui/tests/tunnel.spec.ts)

</details>



This page details the implementation and interactions of the automatic Cloudflare tunnels, the stable-origin relay registry, public base URL resolution, and related firewall/LAN binding mechanisms within the `dsh-web` monorepo. It covers how tunnels are managed, how the system maintains stable public URLs for remote devices, and how the relay system ensures zero-configuration phone pairing with persistent connectivity across restarts.

---

## 1. Purpose and Scope

The `dsh-remote-web-ui` plugin provides automatic Cloudflare tunnels for exposing local services on the public internet without user configuration. It supports two tunnel modes:

- **Quick tunnels**: accountless, ephemeral public URLs minted on each tunnel start (URLs like `xxx.trycloudflare.com`).
- **Named tunnels**: account-bound tunnels with fixed public hostnames, allowing persistent remote device bookmarks and pairing cookies.

To overcome quick tunnels' ephemeral URL churn (which causes remote devices like phones to lose session context on restarts), an additional **stable-origin relay registry** was introduced. This relay provides a persistent URL for each host profile by registering quick tunnel URLs in a D1-backed registry and reverse proxying stable subdomains to them.

This page elaborates on:

- The **Tunnel Manager**, controlling cloudflared tunnel lifecycle, mode switching, URL management, and restart policies.
- The **Public Base Keeper**, an object that maintains the trusted public URL across tunnel restarts, providing grace periods and relay overrides.
- The **Stable-Origin Relay Registry**, hosted by the `dsh-market` Cloudflare Worker backend, which maps stable custom subdomains to in-use quick tunnel URLs.
- Interaction between tunnel lifecycle events, relay registration, and downstream pairing/remote access components.
- Configurations and modes supporting firewall/LAN binding and public base URL retentions.

---

## 2. Cloudflared Tunnel Manager

### 2.1 Overview

The tunnel manager is a lifecycle controller around the Cloudflare `cloudflared` client binary, spawned via the npm package `cloudflared`. It manages:

- Downloading and verifying the correct Cloudflare binary per platform (including reinstallation on failure).
- Starting a tunnel process in either **quick** or **named** mode, injecting the right parameters.
- Surface tunnel lifecycle phases: `stopped`, `starting`, `running`, and `failed`.
- Emitting public URLs when the tunnel is reachable.
- Restarting tunnels after unexpected exits with exponential backoff.
- Timeouts for waiting on public URL publication.

This manager abstracts the underlying tunnel process details and manages both ephemeral and stable hostnames through consistent event emissions.

### 2.2 Tunnel Modes

- **Quick Mode** (`kind: 'quick'`): Spawn a quick temporary tunnel that returns a minted hostname per start. Commonly used for zero-config, ephemeral exposure.

- **Named Mode** (`kind: 'named'`): Uses a Cloudflare account token to create a named tunnel with a fixed public hostname. This supports persistent URLs that survive restarts, allowing remote devices to keep their.cookies and bookmarks.

### 2.3 Key Functions and Classes

- `TunnelManager` (class): Orchestrates tunnel spawning, lifecycle monitoring, binary readiness, and restart logic.

- `binaryRuns(executable: string): Promise<boolean>`: Probes whether the staged cloudflared binary runs successfully on the host. Prevents false positives from incorrectly staged binaries.

- `namedTunnelHandle(...): TunnelHandle`: Wraps a named-tunnel process to conform to a common event structure with quick tunnels, especially providing the fixed URL on the first edge connection event.

- `sameTarget(...)`: Compares tunnel targets for idempotent restarts.

- Event Emission: `TunnelManager` emits `phase` and `url` events that UI and other components listen to.

### 2.4 Lifecycle Flow

1. `start(targetUrl)` is called with a target URL or named token.
2. Tunnel binary readiness is ensured (download and verified).
3. Tunnel process is spawned.
4. Tunnel reports its public URL by emitting a `url` event.
5. On unexpected exits or URL timeouts, the tunnel process is stopped and restarted with exponential backoff.
6. On `stop()`, the tunnel process is killed without restart.

The manager supports injecting all seams (factory, binary readiness, timers) for testability.

---

### Diagram: Tunnel Manager - Main Components and Flow

```mermaid
flowchart TD
  A[Caller: start(target: TunnelTarget)]
  B[TunnelManager]
  C[binaryRuns / install binary]
  D[tunnel process (cloudflared)]
  E[event: 'url']
  F[event: 'exit'/'error']
  G[restart logic: backoff & retry]
  H[stop process]

  A -->|start| B
  B --> C
  C -->|ready| D
  D -->|emit url| E
  D -->|emit exit/error| F
  F --> G
  G --> D
  B -->|stop()| H
```

Sources: `packages/dsh-remote-web-ui/src/tunnel.ts:1-160`(), `packages/dsh-remote-web-ui/tests/tunnel.spec.ts:1-178`()

---

## 3. Public Base URL Posting and Retention

### 3.1 Problem

When a tunnel changes its URL on restart, remote clients referencing the old public URL lose access and receive errors (403 Forbidden). This is particularly problematic for quick tunnels generating ephemeral hostnames per launch.

### 3.2 PublicBaseKeeper

The `PublicBaseKeeper` class manages the **trusted public base URL** exposed to pairing and remote clients. It tracks the effective public URL based on tunnel and relay state, implementing:

- **Mode ownership**: Tracks current tunnel mode `'off' | 'quick' | 'named'`.
- **Tunnel URL**: The last known quick/named tunnel URL.
- **Relay URL**: A stable URL registered via the relay system, preferred over the tunnel URL.
- **Grace Delay**: For quick tunnels, waits 60 seconds before dropping a URL after tunnel stops running to allow in-flight requests to complete.
- Methods to `markRunning(url)`, `markReconnecting()`, and update relay URL.
- Emit changes to downstream listeners to keep pairing fence trust consistent.

### 3.3 Behavior by Tunnel Mode

- `named` mode: Keeps fixed dashboard hostname always trusted, no grace drop.
- `relay` (stable-origin relay registered): Keeps relay URL trusted indefinitely until unregistered.
- `quick` mode: Keeps quick tunnel URL trusted for a grace period (60 seconds) after tunnel stopped. Then drops URL unless a new one arrives.

### 3.4 Relays and Stable Hosts Interaction

`PublicBaseKeeper` prioritizes the **registered relay URL** over the temporary tunnel URL and only falls back to the tunnel URL if no relay is active.

---

### Diagram: PublicBaseKeeper State and Updates

```mermaid
stateDiagram-v2
  state PublicBaseKeeper {
    [*] --> Off : initial
    Off --> Quick : setMode('quick')
    Off --> Named : setMode('named')
    Quick --> Quick : markRunning(url)
    Quick --> QuickGrace : markReconnecting()
    QuickGrace --> Quick : markRunning(newUrl)
    QuickGrace --> QuickGrace : waiting (grace timer)
    QuickGrace --> Off : grace expired (drop)
    Named --> Named : markRunning(url)
  }

  PublicBaseKeeper : relayUrl overrides tunnelUrl
```

Sources: `packages/dsh-remote-web-ui/src/public-base.ts:1-123`(), `packages/dsh-remote-web-ui/tests/public-base.spec.ts:1-85`()

---

## 4. Stable-Origin Relay Registry

### 4.1 Motivation

- The quick tunnel's ephemeral URL causes remote devices (e.g., paired phones) to lose persistent connection and session state across restarts.
- Named tunnels solve persistence but require complex Cloudflare dashboard setup, violating **zero user configuration** goals.
- A stable relay registry creates a **stable subdomain per installed profile** that proxies to the current quick tunnel URL.

### 4.2 Implementation Overview

- The **dsh-market Cloudflare Worker backend** maintains a **D1 database** with two tables:

  - `relay_registrations`: maps `[id]` (profile-installed unique id) → current quick tunnel URL with expiration TTL and hashed secret.
  
  - `relay_rate_limit`: enforces per-IP and per-id rate limits.

- API endpoints:

  - `PUT /api/relay/register`: Registers or refreshes a relay entry.
  - `POST /api/relay/unregister`: Removes a relay mapping.

- Wildcard subdomain routing such as `<id>.dsh-market.com/*` proxy to the registered quick tunnel URL for that id.

- On missing or stale IDs, a bilingual offline page (503) is served.

- Cron cleanup jobs remove expired registrations and rate limit windows.

- The rate limiting and secret hashing mitigate abuse.

### 4.3 Plugin Integration

- Each host profile mints a stable identity id and a 256-bit secret stored securely in `$DSH_HOME/remote-web-ui-registry/<profile>.json` (mode 0600).

- The plugin listens to tunnel lifecycle phases and re-announces the current quick tunnel URL on every tunnel start.

- Registration failures apply exponential backoff, and an `invalid-params` response triggers ID re-claiming in case the registry row is lost.

- The QR code and UI prefer the stable relay public URL as the **public base** while fallback is the raw quick tunnel URL.

- Relay registration is enabled by default but can be toggled off, which disposes the registrar and unregisters the entry.

---

### Diagram: Relay Registration Lifecycle

```mermaid
flowchart LR
  A[Profile Startup] --> B{Profile Identity Exists?}
  B -->|No| C[Generate id + 256-bit secret, persist to $DSH_HOME/remote-web-ui-registry/<profile>.json]
  B -->|Yes| D[Load stored identity]

  D --> E[TunnelManager emits 'running' phase]
  E --> F[Relay Registrar: Send PUT /api/relay/register with id, hash(secret), quick URL]
  F -->|Success| G[Relay Registry updates active mapping with TTL]
  F -->|Fail| H[Backoff and retry]

  G --> I[Cloudflare Worker: Proxy <id>.dsh-market.com/* → registered quick URL]

  subgraph RelayRegistry [dsh-market Worker + D1 DB]
    G
    I
  end
```

Sources: `.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.md`(), `.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.zh.md`()

---

## 5. Firewall, LAN Bind, and Public Base URL Usage

- The tunnel modes and relay registry integrate with the **pairing fence** for trusted origin verification.

- The `PublicBaseKeeper` emits public base URLs used by the pairing service to allow public requests before and during pairing.

- Stable relay URLs ensure that paired phone requests do not 403 due to transient URL changes.

- The system handles tunnel reconnects gracefully via the grace period mechanism and stable relay URLs.

- Local LAN binding remains supported via local URLs, which the tunnel manager exposes internally.

---

## 6. Summary Table: Tunnel Modes and Public Base Behavior

| Tunnel Mode | Public URL Type            | PublicBaseKeeper Behavior                         | Relay Registry Usage     | Restart Persistence        |
|-------------|---------------------------|-------------------------------------------------|-------------------------|----------------------------|
| `off`       | None                      | Clears trusted base immediately                  | No                      | N/A                        |
| `quick`     | Cloudflare minted hostname | Trust stays for 60s grace after tunnel downtime, then drops | Uses quick URL fallback | URL changes on every restart |
| `named`     | User-config fixed hostname | Trusted base never dropped across reconnect     | Not used                | Persistent URL fixed by config |
| `relay`     | Stable subdomain `<id>.dsh-market.com` | Relay URL preferred and held indefinitely       | Yes                     | Stable URL via relay registry |

---

## 7. Important Code References

- **Tunnel Manager and cloudflared integration**

  [packages/dsh-remote-web-ui/src/tunnel.ts:1-160]()

- **Tunnel Manager unit tests**

  [packages/dsh-remote-web-ui/tests/tunnel.spec.ts:1-178]()

- **PublicBaseKeeper: trusted public base management**

  [packages/dsh-remote-web-ui/src/public-base.ts:1-122]()

- **PublicBaseKeeper unit tests for trust retention and grace**

  [packages/dsh-remote-web-ui/tests/public-base.spec.ts:1-84]()

- **Stable-origin relay design notes**

  [.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.md]()

  [.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.zh.md]()

- **Cloudflare Worker `wrangler.jsonc` configuration for dsh-market**

  [market/worker/wrangler.jsonc:1-41]()

---

## 8. Summary Diagram: Overall System

```mermaid
graph TD
  TunnelManager["TunnelManager\n(packages/dsh-remote-web-ui/src/tunnel.ts)"]
  PublicBaseKeeper["PublicBaseKeeper\n(packages/dsh-remote-web-ui/src/public-base.ts)"]
  RelayRegistrar["RelayRegistrar\n(dsh-remote-web-ui plugin)"]
  MarketRelayAPI["dsh-market Worker Relay API\n(Cloudflare Worker + D1)"]
  ProfileStorage["Profile Identity\n$DSH_HOME/remote-web-ui-registry/"]
  CloudflareTunnelProcess["cloudflared process\n(cloudflared npm binary)"]
  QRCodeUI["Remote Web UI Panel\nQR code + Tunnel URL display"]
  PairedPhone["Paired Phone Client"]
  RateLimiter["Relay Rate Limiting"]

  TunnelManager -->|Start Tunnel & emit URL| PublicBaseKeeper
  PublicBaseKeeper -->|Emit trusted base| QRCodeUI
  PublicBaseKeeper -->|Relay URL preference| RelayRegistrar
  RelayRegistrar -->|Register URL with id + secret hash| MarketRelayAPI
  MarketRelayAPI -->|Proxy <id>.dsh-market.com/* → quick URL| PairedPhone
  ProfileStorage -->|Load/Mint id + secret| RelayRegistrar
  TunnelManager --> CloudflareTunnelProcess
  MarketRelayAPI --> RateLimiter

  PairedPhone -->|Access via stable relay URL| MarketRelayAPI
  PairedPhone -->|Fallback to quick URL if relay down| QRCodeUI
```

Sources: Aggregated from all cited source files above.

---

# Summary

This section explained the zero-configuration public access architecture in `dsh-web` via automatic Cloudflare tunnels, stable relay registration, and public base URL management.

- The **TunnelManager** encapsulates launching and supervising auto tunnels in quick or named mode.
- The **PublicBaseKeeper** preserves trust in public URLs persistently between restarts with grace timers.
- The **Stable-Origin Relay Registry** hosted in the dsh-market Cloudflare Worker provides stable subdomain proxies, ensuring remote paired devices keep consistent URLs across restarts without user config.
- The relay design balances zero-config ease, security, abuse mitigation, and stability.
- Test coverage validates lifecycle robustness, URL consistency, and edge cases.

Together, these components form a resilient channel for remote web UI access and pairing in the DSH ecosystem.

---

## Sources

- `packages/dsh-remote-web-ui/src/tunnel.ts:1-160`  
- `packages/dsh-remote-web-ui/tests/tunnel.spec.ts:1-178`  
- `packages/dsh-remote-web-ui/src/public-base.ts:1-123`  
- `packages/dsh-remote-web-ui/tests/public-base.spec.ts:1-85`  
- `.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.md:1-49`  
- `.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.zh.md:1-51`  
- `market/worker/wrangler.jsonc:1-42`

---

