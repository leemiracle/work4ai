<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · page 6 Sync, Sharing, and Plugins · fetched 2026-11-19 -->

# Sync, Sharing, and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/sign-plugin.mjs](scripts/sign-plugin.mjs)
- [scripts/smoke-plugin-socket.mjs](scripts/smoke-plugin-socket.mjs)
- [src/plugins/cli.ts](src/plugins/cli.ts)
- [src/plugins/exporter.ts](src/plugins/exporter.ts)
- [src/plugins/keys.ts](src/plugins/keys.ts)
- [src/plugins/loader.ts](src/plugins/loader.ts)
- [src/plugins/manifest.ts](src/plugins/manifest.ts)
- [src/sharing/client.ts](src/sharing/client.ts)
- [src/sharing/host.ts](src/sharing/host.ts)
- [src/sharing/pairing.ts](src/sharing/pairing.ts)
- [src/sharing/share-run.ts](src/sharing/share-run.ts)
- [src/sharing/share-server.ts](src/sharing/share-server.ts)
- [src/sharing/store.ts](src/sharing/store.ts)
- [src/sync/cli.ts](src/sync/cli.ts)
- [src/sync/config.ts](src/sync/config.ts)
- [src/sync/consent.ts](src/sync/consent.ts)
- [src/sync/schedule-installer.ts](src/sync/schedule-installer.ts)
- [src/text-table.ts](src/text-table.ts)
- [tests/plugin-exporter.test.ts](tests/plugin-exporter.test.ts)
- [tests/plugin-signing.test.ts](tests/plugin-signing.test.ts)
- [tests/plugin-socket.test.ts](tests/plugin-socket.test.ts)
- [tests/plugin-tar-security.test.ts](tests/plugin-tar-security.test.ts)
- [tests/sharing/host.test.ts](tests/sharing/host.test.ts)
- [tests/sharing/malformed-request.test.ts](tests/sharing/malformed-request.test.ts)
- [tests/sharing/pairing.test.ts](tests/sharing/pairing.test.ts)
- [tests/sharing/transport.test.ts](tests/sharing/transport.test.ts)
- [tests/sync-consent.test.ts](tests/sync-consent.test.ts)

</details>



This parent wiki page provides a high-level overview of CodeBurn's optional networked features and extension mechanisms: opt-in cloud synchronization via OpenTelemetry (OTLP), local peer-to-peer device sharing, the secure plugin socket architecture, and privacy safeguards. 

CodeBurn is fundamentally a local-first application, meaning all core accounting, cost analysis, and turn classification operate entirely offline without network communication. Networked features are strictly opt-in and controlled by explicit user consent, cryptographic verification, and local sandboxing.

For detailed technical specifications, implementation internals, and operational guides, refer to the child pages:
- [Sync and OTLP Push](#6.1)
- [Device Sharing and Combined Scope](#6.2)
- [Plugin System](#6.3)
- [Telemetry and Privacy](#6.4)

---

## 6.1. Opt-in Cloud Sync and OTLP Push

CodeBurn supports pushing anonymized AI usage metrics and attribution ledgers to remote OTLP-compatible endpoints [src/sync/cli.ts:111-115](). Cloud sync is governed by a consent-once acceptance model [src/sync/consent.ts:2-6](). When configured via `codeburn sync setup <url>` [src/sync/cli.ts:118-120](), the CLI fetches a remote discovery document [src/sync/discovery.js](), negotiates OIDC authentication parameters [src/sync/auth.js](), and prompts the user with an explicit cryptographic disclosure [src/sync/consent.ts:73-108]().

The core sync pipeline computes an acceptance fingerprint (`FingerprintInput`) that binds the outbound field set, destination URL, cadence (`daily` or `hourly`), and work-matching state to a SHA-256 hash [src/sync/consent.ts:50-62](). Background synchronization is orchestrated via OS scheduling primitives such as macOS LaunchAgents [src/sync/schedule-installer.ts:14-24](). Data is batched and serialized into OpenTelemetry protocol buffers [src/sync/otlp.js]() before being transmitted securely [src/sync/push.js]().

For deep dives into configuration storage [src/sync/config.ts](), credential management [src/sync/credentials.js](), OTLP wire formats, and path-privacy scrubbing, see [Sync and OTLP Push](#6.1).

```mermaid
title "Sync Pipeline Architecture"
graph TD
    A[codeburn sync auto run] --> B[readSyncConfig]
    B --> C[collectUnsentCalls]
    C --> D[batchCalls]
    D --> E[sendBatches]
    E --> F[Remote OTLP Endpoint]
    
    subgraph "Consent & Auth"
    G[computeAcceptanceFingerprint] --> H[OIDC PKCE Flow]
    H --> I[credentialStore]
    end
```
Sources: [src/sync/cli.ts:1-122](), [src/sync/consent.ts:41-62](), [src/sync/schedule-installer.ts:1-69]()

---

## 6.2. Device Sharing and Combined Scope

CodeBurn provides local device discovery and peer-to-peer usage sharing across machines on the same local network [src/sharing/host.ts:1-12](). The sharing subsystem enables users to aggregate metrics from multiple development nodes (e.g., a desktop workstation and a laptop) into a unified combined scope [src/sharing/host.ts:91-112]().

The module architecture centers around mutual TLS pairing [src/sharing/pairing.ts](), a local HTTP share server [src/sharing/share-server.ts](), local device identity generation [src/sharing/identity.js](), and automatic payload sanitization [src/sharing/sanitize.js](). Remote devices are discovered via local network beacons [src/sharing/discovery.js]() and stored persistently [src/sharing/store.ts]().

For implementation details on transport protocols, PIN verification, pairing approval flows, and combined usage summarization, see [Device Sharing and Combined Scope](#6.2).

```mermaid
title "Local Device Sharing Architecture"
graph TD
    A[codeburn share] --> B[loadOrCreateIdentity]
    B --> C[ShareServer]
    C --> D[handleHello / handlePair]
    
    E[codeburn link] --> F[pairingCode]
    F --> G[pairRequest]
    G --> H[Remote Device]
    
    subgraph "Aggregation"
    H --> I[summarizeDeviceUsage]
    I --> J[CombinedUsage Payload]
    end
```
Sources: [src/sharing/host.ts:1-112](), [src/sharing/pairing.ts:1-50]()

---

## 6.3. Plugin System and Manifest Socket

CodeBurn features an extensible plugin architecture governed by a strict deny-by-default manifest loader [src/plugins/loader.ts:1-12](). Plugins reside in the user configuration directory (`~/.config/codeburn/plugins/<name>/`) and must declare their capabilities, commands, and sync attributes in a `codeburn-plugin.json` manifest [src/plugins/manifest.ts]() subject to a strict 64 KiB size limit [src/plugins/loader.ts:187-190]().

The plugin loader verifies cryptographic signatures (`codeburn-plugin.sig`) using Ed25519 public keys [src/plugins/loader.ts:53-117](). Unsigned plugins are rejected unless development mode (`CODEBURN_PLUGIN_DEV=1`) is explicitly set [src/plugins/loader.ts:59-60](). The plugin CLI (`codeburn plugin list|info|verify`) provides a read-only inspector for auditing loaded and rejected extensions [src/plugins/cli.ts:28-146](). Additionally, the plugin exporter seam (`exporters/sync.mjs`) allows plugins to enrich OTLP payloads with custom per-call attributes and extra spans [src/plugins/exporter.ts:1-37]().

For detailed specifications on tarball security, socket smoke tests, signing utilities, and GUI integration, see [Plugin System](#6.3).

```mermaid
title "Plugin Verification and Loading Flow"
graph TD
    A[loadPlugins] --> B[readManifest]
    B --> C{verifyPlugin}
    C -->|CODEBURN_PLUGIN_DEV=1| D[Loaded Successfully]
    C -->|Has Valid Sig & Key| D
    C -->|Unsigned or Tampered| E[Rejected with Reason]
    D --> F[filterPluginAttributes]
    F --> G[OtlpPayload]
```
Sources: [src/plugins/loader.ts:1-182](), [src/plugins/cli.ts:28-146](), [src/plugins/exporter.ts:1-37]()

---

## 6.4. Telemetry, Redaction, and Privacy Guarantees

CodeBurn enforces strict path privacy and redaction guarantees across all telemetry surfaces [src/sync/consent.ts:100-104](). Raw AI prompts, chat message bodies, and absolute file paths are never transmitted to remote endpoints or cloud sync destinations [src/sync/consent.ts:100-103](). 

When work matching is active, project paths are scrubbed to project basenames, and only authorized telemetry attributes defined in `CORE_SYNC_FIELD_MEANINGS` are exported [src/sync/consent.ts:12-39](). Electron and Tauri desktop surfaces surface explicit telemetry opt-in notices and guarantee local data sovereignty.

For complete details on opt-in usage snapshot schemas (`telemetry-snapshot.ts`) and scrubbing rules, see [Telemetry and Privacy](#6.4).

```mermaid
title "Privacy and Redaction Boundary"
graph TD
    A[Raw Local Sessions & Prompts] --> B[Local Parser & Aggregator]
    B --> C{Scrubbing & Sanitization}
    C -->|Absolute Paths, Raw Prompts| D[Local Storage Only]
    C -->|Allowed Attributes & Basenames| E[OTLP Push / Cloud Sync]
```
Sources: [src/sync/consent.ts:12-108](), [src/sync/otlp.js:1-50]()

---

