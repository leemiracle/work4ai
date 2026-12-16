<!-- source: DeepWiki mcp.deepwiki.com · repo ChiChou/grapefruit · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/common/threads.ts](agent/src/common/threads.ts)
- [agent/src/droid/router.ts](agent/src/droid/router.ts)
- [agent/src/fruity/router.ts](agent/src/fruity/router.ts)
- [bun.lock](bun.lock)
- [gui/src/App.tsx](gui/src/App.tsx)
- [gui/src/components/layout/Workspace.tsx](gui/src/components/layout/Workspace.tsx)
- [gui/src/components/panels/ThreadsPanel.tsx](gui/src/components/panels/ThreadsPanel.tsx)
- [gui/src/lib/rpc.ts](gui/src/lib/rpc.ts)
- [gui/src/locales/cn/translation.json](gui/src/locales/cn/translation.json)
- [gui/src/locales/en/translation.json](gui/src/locales/en/translation.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/build-bun.ts](scripts/build-bun.ts)
- [src/lib/assets.ts](src/lib/assets.ts)
- [src/lib/env.ts](src/lib/env.ts)
- [src/lib/xvii.ts](src/lib/xvii.ts)
- [src/ws.ts](src/ws.ts)

</details>



This page introduces Grapefruit at a high level: what it is, what components make it up, how those components interact, and what analysis capabilities it provides. For detailed information on any specific component, follow the links to the relevant sub-pages.

---

## What Is Grapefruit?

Grapefruit (package name `igf`) is a runtime mobile application analysis tool. It uses [Frida](https://frida.re) to inject JavaScript agents into running iOS and Android app processes, and exposes the collected data through a browser-based GUI. It is designed for security researchers and developers who need deep runtime visibility into mobile apps.

The tool supports two target platforms:

| Platform | Agent file | Identifier in routes |
|---|---|---|
| iOS | `agent/dist/fruity.js` | `fruity` |
| Android | `agent/dist/droid.js` | `droid` |

---

## Component Overview

Grapefruit is composed of three distinct components that run in separate processes and communicate over HTTP and WebSockets.

**Component map:**

```mermaid
graph TD
    subgraph "Target Device"
        AppProc["App Process"]
        FridaAgent["Frida Agent\n(fruity.js / droid.js)"]
        AppProc <-->|"injected"| FridaAgent
    end

    subgraph "Backend Server (src/)"
        IndexTS["src/index.ts"]
        AppTS["src/app.ts (Hono)"]
        WsTS["src/ws.ts (Socket.IO)"]
        SessionTS["src/session.ts"]
        Routes["src/routes/\ndevices.ts / transfer.ts / data.ts"]
        StoreLayer["src/lib/store/\nBaseLogStore + specializations"]
        DB["SQLite (better-sqlite3\n+ drizzle-orm)"]
        IndexTS --> AppTS
        IndexTS --> WsTS
        WsTS --> SessionTS
        AppTS --> Routes
        Routes --> StoreLayer
        StoreLayer --> DB
    end

    subgraph "Web GUI (gui/src/)"
        AppTSX["gui/src/App.tsx"]
        WorkspaceTSX["layout/Workspace.tsx"]
        SessionCtx["context/SessionContext"]
        Tabs["50+ Tab Components"]
        AppTSX --> WorkspaceTSX
        WorkspaceTSX --> SessionCtx
        WorkspaceTSX --> Tabs
    end

    FridaAgent <-->|"Socket.IO /session\nRPC + events"| WsTS
    GUI <-->|"HTTP REST /api/*"| AppTS
    GUI <-->|"Socket.IO /devices + /session"| WsTS
    FridaAgent -.->|"file upload/download"| Routes
```

Sources: [src/index.ts](), [src/app.ts](), [src/ws.ts](), [gui/src/App.tsx](), [agent/src/fruity/router.ts](), [agent/src/droid/router.ts]()

---

## The Three Layers

### 1. Backend Server

The server is a Node.js/Bun process (entry point: `src/index.ts`) running two service layers in parallel:

- **Hono HTTP layer** (`src/app.ts`): serves the GUI static files and REST API endpoints under `/api/`.
- **Socket.IO layer** (`src/ws.ts`): manages the `/devices` namespace (device change broadcasts) and the `/session` namespace (bidirectional RPC and event streaming between the GUI and the Frida agent).

Session lifecycle is handled by `src/session.ts`. Captured runtime data is persisted to a SQLite database via Drizzle ORM, accessible through a set of log stores in `src/lib/store/`.

For a full breakdown, see [Backend Server](#4).

### 2. Web GUI

A React SPA (entry: `gui/src/App.tsx`) served by the backend. The workspace is a panel-based layout managed by `DockviewReact`. A `SessionProvider` establishes the Socket.IO connection and exposes platform-specific typed RPC handles (`AsyncFruityRPC` / `AsyncDroidRPC`) via `SessionContext`.

Navigation begins at the device/app selection screen and transitions into the workspace at the route `/workspace/:platform/:device/:mode/:target`.

For a full breakdown, see [Web GUI](#5).

### 3. Frida Agents

Two compiled JavaScript bundles, one per platform, are injected into the target process by the server:

| Bundle | Source root | Router |
|---|---|---|
| `fruity.js` | `agent/src/fruity/` | `agent/src/fruity/router.ts` |
| `droid.js` | `agent/src/droid/` | `agent/src/droid/router.ts` |

Both agents export an `rpc.exports` contract (`invoke`, `restore`, `snapshot`) and share a set of common modules from `agent/src/common/`. Each platform also has platform-specific modules registered in its router.

For a full breakdown, see [Frida Agents](#6).

---

## Communication Flow

The following diagram maps the runtime communication paths to the actual code entities involved.

**Runtime communication paths:**

```mermaid
sequenceDiagram
    participant GUI as "gui/src\n(React SPA)"
    participant Server as "src/ws.ts\n(Socket.IO Server)"
    participant Session as "src/session.ts"
    participant Agent as "agent/src/fruity/index.ts\nor droid/index.ts"

    GUI->>Server: "connect /session (query: device, pid/bundle, platform)"
    Server->>Session: "parse() + connect(socket, params)"
    Session->>Agent: "frida.attach() → script.load()"
    Agent-->>Server: "emit ready(pid)"
    Server-->>GUI: "emit ready(pid)"
    GUI->>Server: "emit rpc(mod, method, args)"
    Server->>Agent: "script.exports.invoke(mod, method, args)"
    Agent-->>Server: "return result"
    Server-->>GUI: "ack(null, result)"
    Agent->>Server: "send() → nsurl / xpc / hook / crypto events"
    Server-->>GUI: "emit nsurl / xpc / hook / crypto"
```

Sources: [src/ws.ts](), [gui/src/lib/rpc.ts:215-249](), [gui/src/lib/rpc.ts:267-309]()

The typed RPC interfaces that cross this boundary are defined in `gui/src/lib/rpc.ts`:

- `SessionClientEvents` — events the GUI receives from the server (e.g., `ready`, `nsurl`, `xpc`, `hook`, `crypto`, `memoryScan`)
- `SessionServerEvents` — events the GUI sends to the server (e.g., `rpc`, `eval`, `clearLog`)
- `AsyncFruityRPC` / `AsyncDroidRPC` — typed async wrappers built by `createProxy` over `createExecutor`

---

## Analysis Capabilities

The table below lists every analysis feature, organized by category, along with the agent module or GUI tab that implements it.

### iOS (Fruity) Capabilities

| Category | Feature | Agent Module | GUI Tab / Panel |
|---|---|---|---|
| App Info | Bundle info, URL schemes, entitlements | `fruity/modules/info`, `entitlements`, `url` | `FruityGeneralPanel`, `FruityInfoPlistTab`, `FruityEntitlementsTab` |
| Files | File system browse, read, write | `fruity/modules/fs` | `FinderTab` |
| Open files | List file descriptors / sockets | `fruity/modules/lsof` | `FruityHandlesTab` |
| Security | Keychain item dump | `fruity/modules/keychain` | `FruityKeychainTab` |
| Data | Cookies CRUD | `fruity/modules/cookies` | `FruityBinaryCookieTab` |
| Data | NSUserDefaults read/write | `fruity/modules/userdefaults` | `FruityUserDefaultsTab` |
| Data | SQLite table dump and query | `common/sqlite` | `SQLiteEditorTab` |
| Runtime | ObjC class dump, method/ivar inspection | `fruity/modules/classdump` | `FruityClassesPanel`, `FruityClassDetailTab`, `FruityClassDumpTab` |
| Runtime | UIView hierarchy dump | `fruity/modules/ui` | `FruityUIDumpTab` |
| Runtime | WebView inspection and JS eval | `fruity/modules/webview` | `FruityWebViewTab` |
| Runtime | JSContext enumeration, script eval | `fruity/modules/jsc` | `FruityJSCTab` |
| Runtime | Geolocation spoofing | `fruity/modules/geolocation` | `FruityGeolocationPanel` |
| Network | NSURLSession traffic capture | `fruity/taps` (nsurl) | `FruityNSURLTab` |
| IPC | XPC / NSXPC message tracing | `fruity/hooks/xpc` | `FruityXPCTab` |
| Binary | Module imports/exports/symbols/sections | `common/symbol` | `ModulesPanel`, module detail tabs |
| Binary | Decrypted binary dump | `src/routes/transfer.ts` | dump button in `ModulesPanel` |
| Memory | Memory read/write/scan | `common/memory` | `MemoryPreviewTab`, `MemoryScanTab` |
| Hooking | Built-in hook groups (pasteboard, fileops, deviceid, biometric, sqlite) | `fruity/hooks/index` | `FruityHooksPanel`, `HookResultsView` |
| Hooking | Crypto API interception | `fruity/crypto` | `CryptoResultsView` |
| Hooking | Privacy API monitor | `fruity/hooks` (privacy tap) | `PrivacyTab` |
| Cross-platform | React Native instance inspection | `fruity/modules/rn` | `ReactNativeTab` |
| Cross-platform | Thread enumeration | `common/threads` | `ThreadsPanel` |
| Cross-platform | Native function hooks | `common/hooks/native` | `FruityHooksPanel` user hooks |

### Android (Droid) Capabilities

| Category | Feature | Agent Module | GUI Tab / Panel |
|---|---|---|---|
| App Info | Package info, manifest analysis | `droid/modules/app`, `manifest` | `DroidGeneralPanel`, `DroidManifestTab` |
| Components | Activities, services, receivers, providers | `droid/modules/activities`, `services`, `receivers`, `provider` | `DroidComponentsPanel`, `DroidProvidersTab` |
| Security | Android Keystore inspection | `droid/modules/keystore` | `DroidKeystoreTab` |
| Files | File system browse | `droid/modules/fs` | `FinderTab` |
| Open files | List open file descriptors | `droid/modules/lsof` | `DroidHandlesTab` |
| Data | SQLite table dump and query | `common/sqlite` | `SQLiteEditorTab` |
| Runtime | Java class inspection and hooking | `droid/modules/classes` | `DroidClassesPanel`, `DroidClassDetailTab` |
| Network | HTTP/HTTPS traffic capture | `droid/taps` (http) | `DroidHttpTab` |
| IPC | JNI function tracing | `droid/hooks` (jni tap) | `JNITab` |
| Cross-framework | Flutter platform channel capture | agent taps | `FlutterMethodChannelsTab` |
| Binary | Module imports/exports/symbols/sections | `common/symbol` | `ModulesPanel`, module detail tabs |
| Memory | Memory read/write/scan | `common/memory` | `MemoryPreviewTab`, `MemoryScanTab` |
| Hooking | Built-in hook groups (clipboard, broadcast, intents, SharedPreferences) | `droid/hooks/index` | `DroidHooksPanel`, `HookResultsView` |
| Hooking | Crypto API interception | `droid/crypto` | `CryptoResultsView` |
| Cross-platform | React Native inspection | `droid/modules/rn` | `ReactNativeTab` |
| Cross-platform | Thread enumeration | `common/threads` | `ThreadsPanel` |
| Cross-platform | Native function hooks | `common/hooks/native` | user hook UI |

Sources: [agent/src/fruity/router.ts](), [agent/src/droid/router.ts](), [gui/src/components/layout/Workspace.tsx:156-199](), [gui/src/locales/en/translation.json]()

---

## Agent Module Registry

Both agent routers export a flat namespace of modules. The diagram below maps module names to their source files.

**iOS agent module registry (`agent/src/fruity/router.ts`):**

```mermaid
graph LR
    FruityRouter["fruity/router.ts\n(rpc.exports)"]
    FruityRouter --> checksec["checksec\nfruity/modules/checksec"]
    FruityRouter --> classdump["classdump\nfruity/modules/classdump"]
    FruityRouter --> cookies["cookies\nfruity/modules/cookies"]
    FruityRouter --> crypto["crypto\nfruity/crypto/index"]
    FruityRouter --> entitlements["entitlements\nfruity/modules/entitlements"]
    FruityRouter --> fs_f["fs\nfruity/modules/fs"]
    FruityRouter --> geolocation["geolocation\nfruity/modules/geolocation"]
    FruityRouter --> hook["hook\nfruity/hooks/index"]
    FruityRouter --> info["info\nfruity/modules/info"]
    FruityRouter --> jsc["jsc\nfruity/modules/jsc"]
    FruityRouter --> keychain["keychain\nfruity/modules/keychain"]
    FruityRouter --> lsof["lsof\nfruity/modules/lsof"]
    FruityRouter --> memory["memory\ncommon/memory"]
    FruityRouter --> native["native\ncommon/hooks/native"]
    FruityRouter --> sqlite["sqlite\ncommon/sqlite"]
    FruityRouter --> symbol["symbol\ncommon/symbol"]
    FruityRouter --> taps["taps\nfruity/taps"]
    FruityRouter --> ui["ui\nfruity/modules/ui"]
    FruityRouter --> uidevice["uidevice\nfruity/modules/uidevice"]
    FruityRouter --> userdefaults["userdefaults\nfruity/modules/userdefaults"]
    FruityRouter --> webview["webview\nfruity/modules/webview"]
    FruityRouter --> threads["threads\ncommon/threads"]
    FruityRouter --> rn["rn\nfruity/modules/rn"]
```

Sources: [agent/src/fruity/router.ts]()

**Android agent module registry (`agent/src/droid/router.ts`):**

```mermaid
graph LR
    DroidRouter["droid/router.ts\n(rpc.exports)"]
    DroidRouter --> activities["activities\ndroid/modules/activities"]
    DroidRouter --> app["app\ndroid/modules/app"]
    DroidRouter --> classes["classes\ndroid/modules/classes"]
    DroidRouter --> crypto_d["crypto\ndroid/crypto/index"]
    DroidRouter --> device["device\ndroid/modules/device"]
    DroidRouter --> fs_d["fs\ndroid/modules/fs"]
    DroidRouter --> hook_d["hook\ndroid/hooks/index"]
    DroidRouter --> keystore["keystore\ndroid/modules/keystore"]
    DroidRouter --> lsof_d["lsof\ndroid/modules/lsof"]
    DroidRouter --> manifest["manifest\ndroid/modules/manifest"]
    DroidRouter --> provider["provider\ndroid/modules/provider"]
    DroidRouter --> receivers["receivers\ndroid/modules/receivers"]
    DroidRouter --> services["services\ndroid/modules/services"]
    DroidRouter --> memory_d["memory\ncommon/memory"]
    DroidRouter --> native_d["native\ncommon/hooks/native"]
    DroidRouter --> sqlite_d["sqlite\ncommon/sqlite"]
    DroidRouter --> symbol_d["symbol\ncommon/symbol"]
    DroidRouter --> taps_d["taps\ndroid/taps"]
    DroidRouter --> threads_d["threads\ncommon/threads"]
    DroidRouter --> rn_d["rn\ndroid/modules/rn"]
```

Sources: [agent/src/droid/router.ts]()

---

## Technology Stack Summary

| Layer | Technology |
|---|---|
| Backend runtime | Bun / Node.js (≥22.18) |
| Backend HTTP framework | Hono (`src/app.ts`) |
| Backend WebSocket | Socket.IO (`src/ws.ts`) |
| Database | SQLite via `better-sqlite3` + `drizzle-orm` |
| Frida binding | `frida` (v17) or `frida16` (v16), switchable via `FRIDA_VERSION` env |
| GUI framework | React + React Router |
| GUI panel manager | DockviewReact (`gui/src/components/layout/Workspace.tsx`) |
| GUI build tool | Vite |
| GUI styling | Tailwind CSS |
| GUI code editor | Monaco Editor |
| Agent compiler | `frida-compile` |
| CLI distribution | Bun SEA (single executable archive embedding `assets.tgz`) |

Sources: [package.json](), [src/lib/env.ts](), [src/lib/assets.ts](), [gui/src/components/layout/Workspace.tsx]()

---

## Related Pages

- For installation and build instructions, see [Getting Started](#3).
- For the backend HTTP routes, Socket.IO events, and data stores in detail, see [Backend Server](#4) and its sub-pages.
- For the GUI workspace, panel system, and all tab components, see [Web GUI](#5) and its sub-pages.
- For the agent RPC contract, tap system, and each platform's module set, see [Frida Agents](#6) and its sub-pages.

---

