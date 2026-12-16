<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTNextWeb/NextChat · page 6 Desktop Application (Tauri) · fetched 2026-11-19 -->

# Desktop Application (Tauri)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/plugin.module.scss](app/components/plugin.module.scss)
- [app/components/plugin.tsx](app/components/plugin.tsx)
- [app/global.d.ts](app/global.d.ts)
- [app/store/plugin.ts](app/store/plugin.ts)
- [app/utils/stream.ts](app/utils/stream.ts)
- [public/macos.png](public/macos.png)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/icons/128x128.png](src-tauri/icons/128x128.png)
- [src-tauri/icons/Square107x107Logo.png](src-tauri/icons/Square107x107Logo.png)
- [src-tauri/icons/Square142x142Logo.png](src-tauri/icons/Square142x142Logo.png)
- [src-tauri/icons/Square150x150Logo.png](src-tauri/icons/Square150x150Logo.png)
- [src-tauri/icons/Square44x44Logo.png](src-tauri/icons/Square44x44Logo.png)
- [src-tauri/icons/Square71x71Logo.png](src-tauri/icons/Square71x71Logo.png)
- [src-tauri/icons/Square89x89Logo.png](src-tauri/icons/Square89x89Logo.png)
- [src-tauri/icons/StoreLogo.png](src-tauri/icons/StoreLogo.png)
- [src-tauri/icons/icon.icns](src-tauri/icons/icon.icns)
- [src-tauri/icons/icon.png](src-tauri/icons/icon.png)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/stream.rs](src-tauri/src/stream.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



This document covers the Tauri-based desktop application implementation of NextChat, including its native capabilities, configuration, custom streaming system, and integration with the core web application. This desktop version provides enhanced functionality compared to the web version, including native file system access, system notifications, and optimized HTTP request handling.

For information about other deployment options, see [Installation & Deployment](#2.1). For details about the native Rust implementation and window management, see [Native Features & Rust Backend](#6.2).

## Architecture Overview

The desktop application is built using Tauri, which combines a Rust backend with the existing Next.js frontend. This hybrid architecture allows NextChat to leverage native operating system capabilities while maintaining the same user interface and core functionality as the web version.

```mermaid
graph TB
    subgraph "Desktop Application Architecture"
        subgraph "Frontend Layer"
            NEXTJS["Next.js App<br/>(localhost:3000)"]
            TAURI_API["window.__TAURI__<br/>global.d.ts"]
            STREAM_UTILS["app/utils/stream.ts<br/>fetch() wrapper"]
        end
        
        subgraph "Tauri Runtime"
            WEBVIEW["WebView Container"]
            IPC["IPC Bridge"]
        end
        
        subgraph "Rust Backend"
            MAIN["src-tauri/src/main.rs<br/>main() Entry"]
            STREAM_CMD["src-tauri/src/stream.rs<br/>stream_fetch()"]
            PLUGINS["tauri_plugin_window_state"]
        end
        
        subgraph "Native APIs"
            FS["File System"]
            NOTIF["Notifications"]
            CLIPBOARD["Clipboard"]
            DIALOG["Native Dialogs"]
            HTTP["reqwest Client"]
        end
    end
    
    NEXTJS --> TAURI_API
    TAURI_API --> IPC
    IPC --> MAIN
    MAIN --> STREAM_CMD
    MAIN --> PLUGINS
    
    STREAM_CMD --> HTTP
    PLUGINS --> FS
    PLUGINS --> NOTIF
    PLUGINS --> CLIPBOARD
    PLUGINS --> DIALOG
    
    STREAM_UTILS -.->|"if window.__TAURI__"| TAURI_API
```

**Desktop Application Architecture Diagram**
Sources: [src-tauri/src/main.rs:6-12](), [src-tauri/tauri.conf.json:1-120](), [app/utils/stream.ts:22-108](), [app/global.d.ts:13-43]()

## Tauri Configuration & Build

The desktop application's behavior is controlled by the `tauri.conf.json` configuration file and Rust dependencies defined in `Cargo.toml`. The build process transforms the Next.js frontend into a native binary.

For details, see [Tauri Configuration & Build](#6.1).

```mermaid
graph LR
    subgraph "Tauri Configuration Structure"
        CONF["tauri.conf.json"]
        
        subgraph "Build Settings"
            BUILD["beforeBuildCommand<br/>yarn export"]
            DEV["beforeDevCommand<br/>yarn export:dev"]
            DIST["distDir: ../out"]
        end
        
        subgraph "Security Allowlist"
            SHELL["shell.open"]
            DIALOG["dialog.all"]
            CLIP["clipboard.all"]
            WIN["window.all: false"]
            FS["fs.all: true"]
            NOTIF["notification.all"]
            HTTP["http.request"]
        end
        
        subgraph "Window Config"
            SIZE["960x600"]
            TITLE["NextChat"]
            STYLE["titleBarStyle: Overlay"]
        end
    end
    
    CONF --> BUILD
    CONF --> DEV
    CONF --> DIST
    CONF --> SHELL
    CONF --> DIALOG
    CONF --> CLIP
    CONF --> WIN
    CONF --> FS
    CONF --> NOTIF
    CONF --> HTTP
    CONF --> SIZE
    CONF --> TITLE
    CONF --> STYLE
```

**Tauri Configuration Components**
Sources: [src-tauri/tauri.conf.json:3-9](), [src-tauri/tauri.conf.json:15-58](), [src-tauri/tauri.conf.json:108-118]()

### Key Build Features

| Feature | Implementation |
|---------|----------------|
| **Frontend Export** | Triggered by `yarn export` into the `../out` directory ([src-tauri/tauri.conf.json:4-7]()) |
| **Rust Dependencies** | Managed in `Cargo.toml`, including `reqwest` and `tauri-plugin-window-state` ([src-tauri/Cargo.toml:39-41]()) |
| **Auto-Updater** | Configured via GitHub releases endpoint with minisign public key ([src-tauri/tauri.conf.json:97-107]()) |

Sources: [src-tauri/tauri.conf.json:3-9](), [src-tauri/Cargo.toml:1-50](), [src-tauri/tauri.conf.json:97-107]()

## Native Features & Rust Backend

The desktop application implements a custom HTTP streaming system in Rust to bypass browser limitations and provides direct access to native APIs.

For details, see [Native Features & Rust Backend](#6.2).

```mermaid
sequenceDiagram
    participant FE as "Frontend<br/>app/utils/stream.ts"
    participant TAURI as "Tauri IPC Bridge"
    participant RUST as "Rust Backend<br/>src-tauri/src/stream.rs"
    participant HTTP as "reqwest Client"
    
    FE->>TAURI: invoke('stream_fetch', {url, method, headers, body})
    TAURI->>RUST: stream_fetch()
    
    Note over RUST: REQUEST_COUNTER.fetch_add(1)
    
    RUST->>HTTP: request.send()
    
    loop Stream Response
        HTTP-->>RUST: bytes chunk
        RUST->>TAURI: emit('stream-response', ChunkPayload)
        TAURI->>FE: listen('stream-response')
        FE->>FE: writer.write(chunk)
    end
    
    RUST->>TAURI: emit('stream-response', EndPayload)
    FE->>FE: writer.close()
```

**Native HTTP Streaming Sequence**
Sources: [app/utils/stream.ts:22-108](), [src-tauri/src/stream.rs:35-144]()

### Native Implementation Details

- **Custom Fetch**: The `app/utils/stream.ts` file overrides the standard `fetch` when `window.__TAURI__` is detected, using `invoke("stream_fetch")` ([app/utils/stream.ts:22-23](), [app/utils/stream.ts:77-78]()).
- **Rust Streaming**: `stream.rs` uses an `AtomicU32` counter to track concurrent requests and emits `ChunkPayload` via `window.emit` ([src-tauri/src/stream.rs:12-16](), [src-tauri/src/stream.rs:100-100]()).
- **Type Definitions**: `app/global.d.ts` provides TypeScript interfaces for the `window.__TAURI__` object, covering `fs`, `notification`, `dialog`, and `updater` ([app/global.d.ts:13-43]()).
- **Window State**: The application uses `tauri-plugin-window-state` in `main.rs` to persist window dimensions and position ([src-tauri/src/main.rs:9-9]()).

Sources: [app/utils/stream.ts:22-108](), [src-tauri/src/stream.rs:1-144](), [app/global.d.ts:13-43](), [src-tauri/src/main.rs:1-13]()

## Plugin System Desktop Integration

The plugin system has special logic for the desktop environment, particularly regarding network requests and authentication.

| Feature | Implementation Logic |
|---------|----------------------|
| **Environment Check** | Determined by `getClientConfig()?.isApp` ([app/store/plugin.ts:10-10]()) |
| **Request Adapter** | Uses a custom `adapter` when `window.__TAURI__` is present ([app/store/plugin.ts:74-74]()) |
| **Base URL** | Skips `/api/proxy` in desktop mode, using the direct `serverURL` ([app/store/plugin.ts:57-57]()) |

Sources: [app/store/plugin.ts:10-78]()

---

