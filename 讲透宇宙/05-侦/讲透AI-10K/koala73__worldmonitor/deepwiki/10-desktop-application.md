<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 10 Desktop Application · fetched 2026-11-19 -->

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [deploy/nginx/brotli-api-proxy.conf](deploy/nginx/brotli-api-proxy.conf)
- [docs/TAURI_VALIDATION_REPORT.md](docs/TAURI_VALIDATION_REPORT.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/desktop-package.mjs](scripts/desktop-package.mjs)
- [scripts/download-node.sh](scripts/download-node.sh)
- [scripts/sync-desktop-version.mjs](scripts/sync-desktop-version.mjs)
- [settings.html](settings.html)
- [src-tauri/.cargo/config.local.toml.example](src-tauri/.cargo/config.local.toml.example)
- [src-tauri/.cargo/config.toml](src-tauri/.cargo/config.toml)
- [src-tauri/.gitignore](src-tauri/.gitignore)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/nsis/installer-hooks.nsh](src-tauri/nsis/installer-hooks.nsh)
- [src-tauri/sidecar/local-api-server.mjs](src-tauri/sidecar/local-api-server.mjs)
- [src-tauri/sidecar/local-api-server.test.mjs](src-tauri/sidecar/local-api-server.test.mjs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src-tauri/tauri.finance.conf.json](src-tauri/tauri.finance.conf.json)
- [src-tauri/tauri.tech.conf.json](src-tauri/tauri.tech.conf.json)
- [src/components/RuntimeConfigPanel.ts](src/components/RuntimeConfigPanel.ts)
- [src/services/runtime-config.ts](src/services/runtime-config.ts)
- [src/services/runtime.ts](src/services/runtime.ts)
- [src/settings-main.ts](src/settings-main.ts)
- [src/styles/settings-window.css](src/styles/settings-window.css)
- [tests/docker-sidecar-auth-config.test.mjs](tests/docker-sidecar-auth-config.test.mjs)

</details>



**Purpose**: This page documents the Tauri-based desktop application architecture, including the native Rust backend, local API sidecar, OS keychain integration, and desktop-specific features. The desktop app provides enhanced security (user-managed API keys), bypasses CORS restrictions, and enables local-first data fetching with cloud fallback.

**Scope**: Covers the high-level desktop architecture, runtime detection, and how the desktop and web runtimes differ. For detailed documentation of specific subsystems:
- [Tauri Backend & Native Integration](#10.1) — Document main.rs, IPC commands, OS keychain integration, persistent cache, and menu system
- [Local API Sidecar](#10.2) — Document local-api-server.mjs, port resolution, token authentication, secret validation, and cloud fallback mechanism
- [Runtime Configuration & Secret Management](#10.3) — Document runtime-config service, feature toggles, secret management, RuntimeConfigPanel, and settings window integration
- [Desktop vs Web Runtime Differences](#10.4) — Document installRuntimeFetchPatch, API routing differences, security models, and deployment-specific behaviors

---

## Architecture Overview

The desktop application wraps the same TypeScript frontend used by the web app in a native shell powered by Tauri v2 [src-tauri/tauri.conf.json:1-6](). The desktop runtime provides three core enhancements:

1.  **OS Keychain Storage**: API keys are stored in macOS Keychain, Windows Credential Manager, or Linux Secret Service via the `keyring` crate [src-tauri/Cargo.toml:15]().
2.  **Local API Sidecar**: A Node.js HTTP server running on a dynamic port executes the same edge function handlers as Vercel but with direct keychain access [src-tauri/src/main.rs:68-88]().
3.  **CORS Bypass**: The native environment avoids browser CORS restrictions when calling external APIs, allowing direct connections to services like Yahoo Finance or government endpoints [src-tauri/tauri.conf.json:31-33]().

### Desktop Application Component Diagram

```mermaid
graph TB
    subgraph "Frontend (WebView)"
        TSApp["TypeScript Application"]
        RuntimePatch["installRuntimeFetchPatch()<br/>runtime.ts"]
        TauriBridge["Tauri IPC Bridge<br/>tauri-bridge.ts"]
    end
    
    subgraph "Tauri Native Backend (Rust)"
        MainRS["main.rs<br/>IPC Command Handlers"]
        SecretsCache["SecretsCache<br/>In-memory vault mirror"]
        PersistentCache["PersistentCache<br/>JSON file mirror"]
        Keychain["OS Keychain<br/>keyring-rs"]
        SidecarProcess["Child Process<br/>Node.js sidecar"]
    end
    
    subgraph "Local API Sidecar (Node.js)"
        SidecarServer["local-api-server.mjs<br/>HTTP Server"]
        HandlerRouter["Route Table<br/>api/*.js handlers"]
        SecretInjection["Environment Injection<br/>from IPC"]
        CloudFallback["tryCloudFallback()"]
    end
    
    subgraph "External Services"
        VercelEdge["Vercel Edge Functions<br/>api.worldmonitor.app"]
        UpstreamAPIs["Upstream APIs<br/>(FRED, EIA, etc.)"]
    end
    
    TSApp --> RuntimePatch
    RuntimePatch -->|"/api/*"| TauriBridge
    TauriBridge -->|IPC| MainRS
    
    MainRS --> SecretsCache
    MainRS --> PersistentCache
    MainRS --> Keychain
    MainRS -->|spawn| SidecarProcess
    
    SidecarProcess --> SidecarServer
    SidecarServer --> HandlerRouter
    HandlerRouter --> SecretInjection
    HandlerRouter --> UpstreamAPIs
    HandlerRouter --> CloudFallback
    CloudFallback --> VercelEdge
    
    SecretsCache -.load once.-> Keychain
    PersistentCache -.debounced writes.-> Keychain
```

**Sources**: [src-tauri/src/main.rs:68-105](), [src-tauri/sidecar/local-api-server.mjs:1-136](), [src/services/runtime.ts:264-415](), [src-tauri/tauri.conf.json:31-33]()

---

## Tauri Backend (`main.rs`)

The Rust backend implements IPC commands that the frontend invokes via the Tauri bridge. Commands are gated by `TRUSTED_WINDOWS` to ensure only the main window, settings window, and live-channels window can execute sensitive operations [src-tauri/src/main.rs:33]().

### IPC Commands Summary

| Category | Commands | Purpose |
| :--- | :--- | :--- |
| **Secrets** | `get_secret`, `set_secret` | Interface with OS Keychain [src-tauri/src/main.rs:107-160]() |
| **Cache** | `read_cache_entry`, `write_cache_entry` | Manage `persistent-cache.json` for local data persistence [src-tauri/src/main.rs:162-210]() |
| **Lifecycle** | `get_local_api_port`, `get_local_api_token` | Sidecar auth and connectivity [src-tauri/src/main.rs:242-260]() |
| **Windows** | `open_settings_window_command` | Launch native sub-windows [src-tauri/src/main.rs:635-660]() |

**Sources**: [src-tauri/src/main.rs:33-66](), [src-tauri/src/main.rs:107-210](), [src-tauri/src/main.rs:242-660]()

### Secrets Vault Migration

The desktop app migrates individual keychain entries to a consolidated `secrets-vault` JSON blob on first launch to reduce the number of OS-level permission prompts (e.g., macOS Keychain "Allow" dialogs) [src-tauri/src/main.rs:108-160]().

```mermaid
sequenceDiagram
    participant App as main.rs
    participant Cache as SecretsCache
    participant KC as OS Keychain
    
    App->>Cache: load_from_keychain()
    Cache->>KC: Read "secrets-vault"
    alt Vault exists
        KC-->>Cache: JSON blob
    else Vault missing
        Cache->>KC: Read individual keys (GROQ_API_KEY, etc.)
        Cache->>Cache: Consolidate into Map
        Cache->>KC: Write "secrets-vault"
        Cache->>KC: Delete individual entries
    end
```

**Sources**: [src-tauri/src/main.rs:108-160]()

---

## Local API Sidecar

The sidecar (`local-api-server.mjs`) is a Node.js HTTP server spawned as a child process by the Rust backend [src-tauri/src/main.rs:698-880](). It handles requests to `/api/*` by executing local JavaScript handlers bundled with the application [src-tauri/sidecar/local-api-server.mjs:1-12]() [src-tauri/tauri.conf.json:54-61]().

### Key Sidecar Features
- **IPv4 Force**: Monkey-patches `globalThis.fetch` to use IPv4 for government APIs (NASA, FRED, EIA) that have broken IPv6 endpoints [src-tauri/sidecar/local-api-server.mjs:19-24]().
- **Rate Gating**: Implements a global 600ms gate (`sidecarYahooGate`) for Yahoo Finance requests to prevent 429 errors [src-tauri/sidecar/local-api-server.mjs:104-114]().
- **SSRF Protection**: Blocks requests to private/reserved IP ranges via `assertSafeSidecarFetchUrl` [src-tauri/sidecar/local-api-server.mjs:183-193]().
- **Cloud Fallback**: Proxies requests to the remote API if local keys are missing or handlers fail [src-tauri/sidecar/local-api-server.mjs:828-889]().

**Sources**: [src-tauri/sidecar/local-api-server.mjs:19-114](), [src-tauri/sidecar/local-api-server.mjs:183-193](), [src-tauri/sidecar/local-api-server.mjs:828-889]()

---

## Runtime Detection & Fetch Patching

The frontend detects the desktop environment and intercepts `fetch` calls to redirect them to the local sidecar [src/services/runtime.ts:98-114]().

### Desktop Runtime Detection Logic

```mermaid
flowchart TD
    Start["isDesktopRuntime()"]
    CheckGlobals{"__TAURI__ in window?"}
    CheckUA{"User-Agent has 'Tauri'?"}
    CheckProto{"Protocol is 'tauri:' or 'asset:'?"}
    
    Desktop["Return: true"]
    Web["Return: false"]
    
    Start --> CheckGlobals
    CheckGlobals -->|Yes| Desktop
    CheckGlobals -->|No| CheckUA
    CheckUA -->|Yes| Desktop
    CheckUA -->|No| CheckProto
    CheckProto -->|Yes| Desktop
    CheckProto -->|No| Web
```

**Sources**: [src/services/runtime.ts:73-114]()

---

## Secret Management System

Secrets are managed via the `RuntimeConfigPanel` and persisted to the OS keychain via Rust IPC [src/components/RuntimeConfigPanel.ts:34-51]().

### Supported Secret Keys
The system supports specific keys defined in `SUPPORTED_SECRET_KEYS` [src-tauri/src/main.rs:36-66]():
- **AI**: `GROQ_API_KEY`, `OPENROUTER_API_KEY`, `OLLAMA_API_URL` [src-tauri/src/main.rs:37-59]()
- **Markets/Energy**: `FINNHUB_API_KEY`, `FRED_API_KEY`, `EIA_API_KEY` [src-tauri/src/main.rs:42-56]()
- **Tracking**: `AISSTREAM_API_KEY`, `WINGBITS_API_KEY`, `OPENSKY_CLIENT_ID` [src-tauri/src/main.rs:49-54]()

**Sources**: [src-tauri/src/main.rs:36-66](), [src/components/RuntimeConfigPanel.ts:1-20]()

---

## Build & Distribution

The application uses a multi-stage build process to package the frontend, sidecar, and native binary [package.json:58-65]().

| Platform | Format | Build Command |
| :--- | :--- | :--- |
| **macOS** | `.dmg`, `.app` | `npm run build:desktop` (triggered by Tauri) [package.json:59]() |
| **Windows** | `.exe`, `.msi` | `npm run build:desktop` [package.json:59]() |
| **Linux** | `.AppImage` | `tauri build` [src-tauri/tauri.conf.json:37-43]() |

**Sources**: [package.json:58-65](), [src-tauri/tauri.conf.json:35-43]()

---

