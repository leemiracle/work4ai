# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/common/threads.ts](agent/src/common/threads.ts)
- [agent/src/droid/router.ts](agent/src/droid/router.ts)
- [agent/src/fruity/router.ts](agent/src/fruity/router.ts)
- [drizzle.config.ts](drizzle.config.ts)
- [gui/src/App.tsx](gui/src/App.tsx)
- [gui/src/components/layout/Workspace.tsx](gui/src/components/layout/Workspace.tsx)
- [gui/src/components/panels/ThreadsPanel.tsx](gui/src/components/panels/ThreadsPanel.tsx)
- [gui/src/lib/rpc.ts](gui/src/lib/rpc.ts)
- [gui/src/locales/cn/translation.json](gui/src/locales/cn/translation.json)
- [gui/src/locales/en/translation.json](gui/src/locales/en/translation.json)
- [src/app.ts](src/app.ts)
- [src/index.ts](src/index.ts)
- [src/lib/cli.ts](src/lib/cli.ts)
- [src/lib/reset.ts](src/lib/reset.ts)
- [src/lib/serializer.ts](src/lib/serializer.ts)
- [src/tests/ws.test.ts](src/tests/ws.test.ts)
- [src/ws.ts](src/ws.ts)

</details>



This page describes the three-layer architecture of Grapefruit: the backend server, the web GUI, and the Frida agents. It focuses on how the layers are structured and how they communicate. For detailed documentation of individual subsystems, see [Backend Server](#4), [Web GUI](#5), and [Frida Agents](#6).

---

## Overview

Grapefruit consists of three independently deployable layers that coordinate at runtime:

| Layer | Technology | Entry Point |
|---|---|---|
| Backend Server | Hono + Bun/Node.js | `src/index.ts` |
| Web GUI | React SPA (Vite + TypeScript) | `gui/src/App.tsx` |
| Frida Agent (iOS) | TypeScript compiled via frida-compile | `agent/src/fruity/` |
| Frida Agent (Android) | TypeScript compiled via frida-compile | `agent/src/droid/` |

The backend is the central coordinator. It serves the GUI as static assets, proxies HTTP REST calls from the browser, manages Frida device connections, and relays real-time events between agents and the GUI over Socket.IO.

---

## Layer Communication

**Top-Level Data Flow Diagram**

```mermaid
graph TD
    subgraph "Target Device"
        A["iOS/Android App Process"]
        B["Frida Agent\n(fruity.js or droid.js)"]
        A <-->|"injected"| B
    end

    subgraph "Backend (src/)"
        C["Hono HTTP Server\nsrc/app.ts"]
        D["Socket.IO Server\nsrc/ws.ts"]
        E["API Routes\n/api/devices\n/api/download\n/api/upload\n/api/history/*"]
        F["Session Manager\nsrc/session.ts"]
        G["Log Stores\n(SQLite via Drizzle ORM)"]
        C --> E
        D --> F
        F --> G
        E --> G
    end

    subgraph "Web GUI (gui/src/)"
        H["React Router\ngui/src/App.tsx"]
        I["Workspace\ngui/src/components/layout/Workspace.tsx"]
        J["SessionContext\n+ DockContext"]
        H --> I
        I --> J
    end

    B <-->|"Socket.IO /session\nRPC + events"| D
    H <-->|"HTTP REST /api/*"| C
    H <-->|"Socket.IO /devices + /session"| D
    B -.->|"file upload/download"| E
```

Sources: [src/index.ts:1-62](), [src/ws.ts:1-39](), [src/app.ts:1-53](), [gui/src/App.tsx:1-104]()

The two Socket.IO namespaces serve distinct purposes:

| Namespace | Direction | Purpose |
|---|---|---|
| `/devices` | Server → GUI | Broadcasts device list changes |
| `/session` | Bidirectional | Per-session RPC calls and real-time event streaming |

---

## Backend Server

**Backend Internal Structure Diagram**

```mermaid
graph TD
    subgraph "Entry (src/index.ts)"
        idx["serve(app.fetch)\nattach(server)"]
    end

    subgraph "HTTP Layer"
        app["src/app.ts\nHono app"]
        dr["src/routes/devices.ts\nGET /devices\nGET /device/:udid/apps\nGET /device/:udid/processes"]
        tr["src/routes/transfer.ts\nGET /download/:device/:pid\nPOST /upload/:device/:pid\nGET /dump/:device/:pid"]
        da["src/routes/data.ts\nGET|DELETE /hooks/*\nGET|DELETE /history/crypto/*\nGET|DELETE /history/nsurl/*\nGET /history/*/har"]
        llm["src/routes/llm.ts"]
        app --> dr
        app --> tr
        app --> da
        app --> llm
    end

    subgraph "WebSocket Layer (src/ws.ts)"
        wsdev["/devices namespace\nonDeviceChange -> emit('change')"]
        wssess["/session namespace\nparse() + connect()"]
        sess["src/session.ts\nagent lifecycle"]
        wssess --> sess
    end

    subgraph "Storage Layer"
        schema["src/lib/schema.ts\nDrizzle table definitions"]
        base["BaseLogStore\nsrc/lib/store/base.ts"]
        stores["HookStore\nCryptoStore\nNSURLStore\nXPCStore\nFlutterStore\nJNIStore\nTapStore"]
        schema --> base
        base --> stores
    end

    idx --> app
    idx --> wsdev
    idx --> wssess
    da --> stores
```

Sources: [src/index.ts:1-62](), [src/app.ts:1-53](), [src/ws.ts:1-39]()

The entry point in `src/index.ts` starts the HTTP server with `serve()`, then immediately calls `attach(server)` from `src/ws.ts` to layer Socket.IO on top of the same port. Static GUI assets are served via `serveStatic` when running in production or as a Bun single-executable application (SEA).

`src/app.ts` composes the Hono application with three middleware layers—`logger()` and `prettyJSON()`—and mounts four route groups under the `/api` prefix.

---

## Web GUI

**GUI Component Hierarchy Diagram**

```mermaid
graph TD
    subgraph "React Router (gui/src/App.tsx)"
        route1["/ -> WelcomePage"]
        route2["/list/:udid/apps -> AppsView"]
        route3["/list/:udid/processes -> ProcessesView"]
        route4["/workspace/:platform/:device/:mode/:target -> Workspace"]
    end

    subgraph "Workspace Shell (layout/Workspace.tsx)"
        SP["SessionProvider\n(gui/src/components/providers/SessionProvider)"]
        R2P["R2Provider"]
        DV["DockviewReact\n(dockable panel manager)"]
        LP["LeftPanelView"]
        BP["BottomPanelView"]
        SB["StatusBar"]
        CP["CommandPalette\n(Ctrl+K)"]
        SP --> R2P --> DV
        DV --> LP
        DV --> BP
        DV --> SB
        DV --> CP
    end

    subgraph "React Contexts"
        SC["SessionContext\nplatform / mode / device / pid\nfruity: AsyncFruityRPC\ndroid: AsyncDroidRPC\nsocket / status"]
        DC["DockContext\nopenSingletonPanel()\nopenFilePanel()\nresetLayout()"]
    end

    subgraph "Tab Components (gui/src/components/tabs/)"
        tabs["HomeTab\nFinderTab\nFruityNSURLTab\nFruityXPCTab\nDroidJNITab\nSQLiteEditorTab\nHexPreviewTab\nMemoryScanTab\n... (50+ total)"]
    end

    route4 --> SP
    SP --> SC
    DV --> DC
    DV --> tabs
    tabs -->|"useSession()"| SC
    tabs -->|"useDock()"| DC
```

Sources: [gui/src/App.tsx:1-104](), [gui/src/components/layout/Workspace.tsx:1-317](), [gui/src/lib/rpc.ts:215-376]()

The `Workspace` component in `gui/src/components/layout/Workspace.tsx` owns the DockviewReact panel manager. It registers all tab component types in a `components` map (lines [gui/src/components/layout/Workspace.tsx:156-199]()) and persists/restores the panel layout to `localStorage` keyed by `workspace-dockview-layout:{device}:{mode}:{target}`.

`SessionContext` is populated by `SessionProvider`, which establishes the Socket.IO connection and creates typed RPC handles via `createAPI()` in `gui/src/lib/rpc.ts`.

---

## Frida Agents

Each platform has a compiled agent bundle that runs inside the target process. Both expose an identical `rpc.exports` contract (`invoke`, `restore`, `snapshot`) to the backend session layer.

**Agent Module Registry Diagram**

```mermaid
graph LR
    subgraph "iOS Agent (agent/src/fruity/router.ts)"
        fi["fruity router"]
        fi --> fm1["fs"]
        fi --> fm2["keychain"]
        fi --> fm3["classdump"]
        fi --> fm4["cookies"]
        fi --> fm5["userdefaults"]
        fi --> fm6["info"]
        fi --> fm7["hook"]
        fi --> fm8["taps"]
        fi --> fm9["crypto"]
        fi --> fm10["jsc"]
        fi --> fm11["webview"]
        fi --> fm12["ui / uidevice"]
        fi --> fm13["lsof / url"]
        fi --> fm14["geolocation"]
        fi --> fm15["objc / plugins"]
        fi --> fc["common modules"]
    end

    subgraph "Android Agent (agent/src/droid/router.ts)"
        di["droid router"]
        di --> dm1["activities"]
        di --> dm2["app / manifest"]
        di --> dm3["classes"]
        di --> dm4["keystore"]
        di --> dm5["provider"]
        di --> dm6["receivers / services"]
        di --> dm7["device / lsof"]
        di --> dm8["hook"]
        di --> dm9["taps"]
        di --> dm10["crypto"]
        di --> dc["common modules"]
    end

    subgraph "Common (agent/src/common/)"
        fc --> c1["symbol"]
        fc --> c2["memory"]
        fc --> c3["native"]
        fc --> c4["sqlite"]
        fc --> c5["script"]
        fc --> c6["syslog"]
        fc --> c7["threads"]
        fc --> c8["rn"]
        dc --> c1
        dc --> c2
        dc --> c3
        dc --> c4
        dc --> c5
        dc --> c6
        dc --> c7
        dc --> c8
    end
```

Sources: [agent/src/fruity/router.ts:1-65](), [agent/src/droid/router.ts:1-49]()

Both routers import the same common modules from `@/common/` and supplement them with platform-specific modules. The router object becomes the namespace registry: a call like `rpc("fs", "ls", [args])` is dispatched to `router.fs.ls(args)` inside the agent.

---

## RPC Call Path

This diagram traces a single RPC call from a GUI component through to the agent and back.

**End-to-End RPC Call Flow**

```mermaid
sequenceDiagram
    participant Tab as "Tab Component\n(gui/src/components/tabs/)"
    participant SC as "SessionContext\n(AsyncFruityRPC)"
    participant Exec as "createExecutor(socket)\n(gui/src/lib/rpc.ts)"
    participant SIO_C as "Socket.IO Client\n/session namespace"
    participant SIO_S as "Socket.IO Server\n(src/ws.ts)"
    participant Sess as "src/session.ts\nconnect()"
    participant Agent as "Frida Agent\nrpc.exports.invoke()"
    participant Router as "fruity/router.ts\nor droid/router.ts"

    Tab->>SC: api.fruity.fs.ls("bundle")
    SC->>Exec: executor("fs", "ls", ["bundle"])
    Exec->>SIO_C: socket.emit("rpc", "fs", "ls", [...], ack)
    SIO_C->>SIO_S: rpc event
    SIO_S->>Sess: session.rpc("fs", "ls", [...])
    Sess->>Agent: script.exports.invoke("fs", "ls", [...])
    Agent->>Router: router["fs"]["ls"]("bundle")
    Router-->>Agent: result
    Agent-->>Sess: result
    Sess-->>SIO_S: ack(null, result)
    SIO_S-->>SIO_C: ack callback
    SIO_C-->>Exec: resolve(result)
    Exec-->>Tab: Promise resolves
```

Sources: [gui/src/lib/rpc.ts:267-376](), [src/ws.ts:21-36](), [agent/src/fruity/router.ts:36-65]()

The `createExecutor` function in `gui/src/lib/rpc.ts` manages a `pending` queue: if the socket's `ready` event has not yet fired, calls are enqueued and flushed once the agent signals it is ready. On disconnect, all pending calls are rejected immediately.

`createProxy<T>` wraps the executor in a two-level ES `Proxy` so that any property access produces a callable that dispatches the correct `(namespace, method, args)` tuple. `createAPI()` returns both `fruity` and `droid` typed handles; the non-matching platform returns a `createThrowingProxy` that throws at call time with a descriptive error.

---

## Real-Time Event Path

Agents emit events (network intercepts, hook results, XPC messages, etc.) directly to the server session, which relays them to the GUI over the Socket.IO `/session` namespace.

**Event Relay Flow**

```mermaid
graph LR
    A["Agent\nsend('nsurl', payload)"]
    B["src/session.ts\nscript.message listener"]
    C["src/relay.ts\nNSURLStore.insert()"]
    D["Socket.IO /session\nsocket.emit('nsurl', event)"]
    E["GUI: FruityNSURLTab\nusesocket.on('nsurl')"]

    A --> B
    B --> C
    B --> D
    D --> E
    C --> F["SQLite DB\n(Drizzle ORM)"]
```

Sources: [src/ws.ts:1-39](), [gui/src/lib/rpc.ts:215-231]()

The `SessionClientEvents` interface in `gui/src/lib/rpc.ts` defines all event types the GUI can receive: `hook`, `crypto`, `nsurl`, `droidHttp`, `xpc`, `jni`, `flutter`, `memoryScan`, `hermes`, `log`, `syslog`, `fatal`, and control signals (`ready`, `denied`, `invalid`).

---

## Key Data Types Crossing Layer Boundaries

| Type | Defined In | Direction |
|---|---|---|
| `NSURLEvent` | `gui/src/lib/rpc.ts:75` | Agent → GUI |
| `HttpEvent` | `gui/src/lib/rpc.ts:193` | Agent → GUI |
| `XPCSocketEvent` | `gui/src/lib/rpc.ts:100` | Agent → GUI |
| `MemoryScanEvent` | `gui/src/lib/rpc.ts:206` | Agent → GUI |
| `SessionClientEvents` | `gui/src/lib/rpc.ts:215` | Server → GUI |
| `SessionServerEvents` | `gui/src/lib/rpc.ts:233` | GUI → Server |
| `AsyncFruityRPC` | `gui/src/lib/rpc.ts:251` | GUI → Agent (via server) |
| `AsyncDroidRPC` | `gui/src/lib/rpc.ts:252` | GUI → Agent (via server) |
| `SerializedDevice` | `src/lib/serializer.ts:3` | Server REST → GUI |
| `SerializedApp` | `src/lib/serializer.ts:10` | Server REST → GUI |

Sources: [gui/src/lib/rpc.ts:1-377](), [src/lib/serializer.ts:1-64]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/bun.lock](agent/bun.lock)
- [agent/package.json](agent/package.json)
- [agent/patches/frida-compile@19.0.4.patch](agent/patches/frida-compile@19.0.4.patch)
- [bun.lock](bun.lock)
- [gui/bun.lock](gui/bun.lock)
- [gui/package.json](gui/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/build-bun.ts](scripts/build-bun.ts)
- [src/index.ts](src/index.ts)
- [src/lib/assets.ts](src/lib/assets.ts)
- [src/lib/cli.ts](src/lib/cli.ts)
- [src/lib/env.ts](src/lib/env.ts)
- [src/lib/reset.ts](src/lib/reset.ts)
- [src/lib/xvii.ts](src/lib/xvii.ts)
- [src/tests/ws.test.ts](src/tests/ws.test.ts)

</details>



This page covers the prerequisites, installation steps, configuration options (CLI flags and environment variables), and build procedures for all three components of Grapefruit: the backend server, the web GUI, and the Frida agents. It also explains the Bun Single Executable Application (SEA) deployment model.

For a conceptual introduction to what Grapefruit does and its overall design, see [Architecture](#2). For information on the backend server subsystems themselves, see [Backend Server](#4).

---

## Prerequisites

| Requirement | Notes |
|---|---|
| **Bun** runtime | Required to run and build the server |
| **Node.js** >= 22.18.0 | Required for npm-packaged usage |
| **Frida 16 or 17** | Selected at runtime via `--frida` flag or `FRIDA_VERSION` env |
| **frida-server** on device | Must be running on the target iOS or Android device |
| **ADB** (Android) | Required for Android device connectivity |

The server depends on both `frida` (v17) and `frida16` (v16 alias) as direct npm dependencies, allowing runtime selection between the two. See [src/lib/xvii.ts]() for the compatibility shim.

---

## Repository Layout

The repository contains three independently buildable subprojects:

```
/
├── src/           # Backend server (Bun/Node.js, Hono, Socket.IO)
├── gui/           # Web frontend (React, Vite)
├── agent/         # Frida agents (iOS: fruity.js, Android: droid.js)
├── drizzle/       # DB migration files (included in SEA bundle)
└── scripts/       # Build and dev tooling
```

Each subproject has its own `package.json`. Dependencies must be installed separately for `gui/` and `agent/`.

Sources: [package.json:1-84](), [gui/package.json:1-66](), [agent/package.json:1-47]()

---

## Development Setup

### 1. Install Dependencies

```sh
# Root (server)
bun i

# GUI
bun run install:gui   # equivalent to: cd gui && npm i

# Agent
bun run install:agent # equivalent to: cd agent && npm i
```

### 2. Build the Agents

The agents must be built before the server can inject them.

```sh
cd agent
bun run build         # builds fruity.js and droid.js into agent/dist/
```

Individual targets:

```sh
bun run build:fruity     # agent/dist/fruity.js
bun run build:droid      # agent/dist/droid.js
bun run build:transport  # agent/dist/transport.js
```

Agent builds use `frida-compile` to bundle TypeScript source into a single JS file.

Sources: [agent/package.json:11-24]()

### 3. Build the GUI

```sh
cd gui
bun run build   # runs: tsgo -b && vite build → output: gui/dist/
```

For GUI development with hot-reload:

```sh
cd gui
bun run dev     # starts Vite dev server (default port 5173)
```

Sources: [gui/package.json:9-14]()

### 4. Start the Server

```sh
# Start server (development mode, with file watching)
bun run dev

# Or start without watching
bun run start
```

In development mode (`NODE_ENV=development`), the server does **not** serve the GUI static files, expecting the Vite dev server to handle them instead. In production or SEA mode, it serves `gui/dist/` directly.

To start both the backend and GUI dev servers together:

```sh
bun run dev:both   # runs: node scripts/dev.ts
```

Sources: [src/index.ts:19-30](), [package.json:17-31]()

---

## CLI Options

CLI arguments are parsed by `parseArgs` using the schema defined in [src/lib/cli.ts]().

| Flag | Type | Description |
|---|---|---|
| `--frida <16\|17>` | string | Frida major version to use |
| `--host <address>` | string | Hostname or IP to bind the HTTP server to |
| `--port <number>` | string | TCP port for the HTTP server |
| `--help`, `-h` | boolean | Show help |
| `--dry-run` | boolean | Simulate reset without deleting files |

Example:

```sh
bun src/index.ts --frida 16 --host 0.0.0.0 --port 8080
```

Sources: [src/lib/cli.ts:1-14]()

---

## Environment Variables

When both a CLI flag and its corresponding environment variable are set, the CLI flag takes precedence. A warning is printed to stderr.

| Variable | CLI Flag Equivalent | Default | Description |
|---|---|---|---|
| `FRIDA_VERSION` | `--frida` | `17` | Frida major version: `16` or `17` |
| `HOST` | `--host` | `hostname()` (dev) / `localhost` (prod) | Server bind address |
| `PORT` | `--port` | `31337` | Server HTTP port |
| `BACKEND_PORT` | — | `31337` | Overrides `PORT` in dev mode only |
| `WEB_PORT` | — | Same as `PORT` in prod | Frontend port (used for CORS/proxying in dev) |
| `FRIDA_TIMEOUT` | — | `1000` | Frida connection timeout in milliseconds |
| `NODE_ENV` | — | — | `development` or `production` |

The `env` object is the central config export from [src/lib/env.ts](). It exposes:

- `env.bunSEA` — `true` when running as a compiled Bun SEA binary
- `env.frida` — resolved Frida version integer
- `env.dev` / `env.production` — mode flags
- `env.host`, `env.port`, `env.frontend`, `env.timeout`

Sources: [src/lib/env.ts:1-50]()

---

## Configuration Resolution Diagram

**Diagram: env.ts configuration resolution**

```mermaid
flowchart TD
  A["process.argv"] --> P["parseArgs(schema)\nsrc/lib/cli.ts"]
  E["process.env"] --> P
  P --> V["argv.frida / argv.host / argv.port"]
  E --> EV["process.env.FRIDA_VERSION\nprocess.env.HOST\nprocess.env.PORT\nprocess.env.FRIDA_TIMEOUT\nprocess.env.BACKEND_PORT\nprocess.env.WEB_PORT"]
  V --> ENV["env object\nsrc/lib/env.ts"]
  EV --> ENV
  ENV --> S["src/index.ts\nserve(port, host)"]
  ENV --> FR["src/lib/xvii.ts\nimport frida | frida16"]
```

Sources: [src/lib/env.ts:1-50](), [src/lib/cli.ts:1-14](), [src/index.ts:1-43]()

---

## Production Builds

### npm Package

The npm package distributes the server as ES modules alongside pre-built GUI and agent assets.

```sh
bun run build:npm   # runs: node scripts/build-npm.ts && tsdown
```

Published files (defined in `package.json` `files` field):

| Path | Contents |
|---|---|
| `dist/` | Compiled server (CommonJS/ESM via tsdown) |
| `gui/dist/` | Built React SPA |
| `agent/dist/` | Compiled Frida agents |
| `agent/types/` | TypeScript type declarations |
| `drizzle/` | Database migration files |

The package exposes `igf` as a CLI binary mapping to `dist/bin.mjs`.

Sources: [package.json:1-84]()

### Bun Single Executable Application (SEA)

The SEA build produces a standalone binary that includes the server, GUI, agents, and database migrations, with no external runtime dependencies.

**Build for current platform:**

```sh
bun run build:cli   # output: build/Release/igf
```

**Cross-compile for all supported targets:**

```sh
bun run build:all   # output: build/Release/igf-{platform}-{arch}
```

Supported targets:

| Bun Target | OS | Arch |
|---|---|---|
| `bun-linux-x64` | Linux | x64 |
| `bun-windows-x64` | Windows | x64 |
| `bun-darwin-x64` | macOS | x64 |
| `bun-darwin-arm64` | macOS | ARM64 |

Sources: [scripts/build-bun.ts:7-15]()

---

## SEA Build Pipeline Diagram

**Diagram: scripts/build-bun.ts SEA compilation flow**

```mermaid
flowchart LR
  GD["gui/dist/"] --> TAR["assets.tgz\ntar cvf"]
  AD["agent/dist/"] --> TAR
  DR["drizzle/"] --> TAR
  TAR --> BC["bun build --compile\nsrc/index.ts + assets.tgz"]
  FP["node_modules/frida\nprebuild-install (napi)"] --> BC
  F16["node_modules/frida16\nprebuild-install (napi)"] --> BC
  BC --> BIN["build/Release/igf\n(or igf-{target})"]
```

Sources: [scripts/build-bun.ts:31-85]()

---

## SEA Asset Extraction at Runtime

When the server starts as a Bun SEA binary, it cannot access the filesystem paths that existed at build time. The `asset()` function in [src/lib/assets.ts]() handles this transparently.

**Diagram: asset() resolution at runtime**

```mermaid
flowchart TD
  START["asset(...components)\nsrc/lib/assets.ts"] --> CHECK["env.bunSEA ?"]
  CHECK -- "yes" --> IMPORT["import assets.tgz\n(embedded file)"]
  IMPORT --> STAT["stat(paths.cache / name)\ncheck if extracted"]
  STAT -- "not found" --> EXTRACT["Bun.Archive.extract()\nto paths.cache"]
  EXTRACT --> RETURN["path.join(assetsRoot, ...components)"]
  STAT -- "found" --> RETURN
  CHECK -- "no (dev/npm)" --> BASEPATH["URL(../../, import.meta.url)\nor URL(../ in production)"]
  BASEPATH --> RETURN
```

- `paths.cache` resolves to a platform-specific user cache directory via `env-paths` with the app identifier `ist.codecolor.grapefruit`.
- The tarball name includes a content hash, so re-extraction only happens if the file is absent.

Sources: [src/lib/assets.ts:1-58](), [src/lib/env.ts:36-39]()

---

## Resetting Application Data

To remove all stored data (SQLite database, cached assets, config files, logs):

```sh
igf --dry-run   # preview what would be removed
igf             # actually remove (when reset logic is triggered)
```

The `reset()` function in [src/lib/reset.ts]() removes the following directories managed by `env-paths`:

| Directory type | Purpose |
|---|---|
| `paths.data` | SQLite database and persistent storage |
| `paths.cache` | Extracted SEA assets |
| `paths.config` | Configuration files |
| `paths.log` | Log files |

This does not remove browser-side data such as localStorage used by the Web UI.

Sources: [src/lib/reset.ts:1-43]()

---

## Quick Reference

**Start in development:**

```sh
bun i && bun run install:gui && bun run install:agent
cd agent && bun run build && cd ..
cd gui && bun run build && cd ..
bun run dev
```

**Build standalone binary:**

```sh
bun run build:cli
./build/Release/igf --frida 17 --host 0.0.0.0 --port 31337
```

**Select Frida version:**

```sh
# CLI flag
bun run start --frida 16

# Or environment variable
FRIDA_VERSION=16 bun run start
```

The server prints its address to stdout on startup:

```
Server is running on http://localhost:31337
```

Sources: [src/index.ts:38-42](), [src/lib/env.ts:24]()

---

# Page: Backend Server

# Backend Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drizzle.config.ts](drizzle.config.ts)
- [gui/src/lib/rpc.ts](gui/src/lib/rpc.ts)
- [src/app.ts](src/app.ts)
- [src/index.ts](src/index.ts)
- [src/lib/cli.ts](src/lib/cli.ts)
- [src/lib/reset.ts](src/lib/reset.ts)
- [src/lib/serializer.ts](src/lib/serializer.ts)
- [src/tests/ws.test.ts](src/tests/ws.test.ts)
- [src/ws.ts](src/ws.ts)

</details>



This page describes the backend server subsystem: its entry point, HTTP middleware stack, routing structure, WebSocket layer, and how it connects to the storage and session subsystems. For details on individual REST endpoints see [HTTP API](#4.1). For the Socket.IO event model and RPC protocol see [WebSocket & RPC Layer](#4.2). For the database and log stores see [Data Storage](#4.3).

---

## Purpose

The backend server is the central coordinator of Grapefruit. It:

- Serves the React SPA (the compiled GUI) as static files.
- Exposes a REST API for device management, file transfer, and log history.
- Hosts a Socket.IO server that relays real-time events between Frida agents and the GUI.
- Persists captured data (hooks, network traffic, crypto calls, etc.) to a local SQLite database via Drizzle ORM.

It is implemented in TypeScript and runs under Bun (or Node.js). The two primary source files are `src/index.ts` (startup) and `src/app.ts` (Hono application factory).

---

## Entry Point and Startup

`src/index.ts` is the server entry point. Its startup sequence is:

1. Validate the `--frida` CLI flag (must be `16` or `17`); exit with an error if invalid.
2. When running as a Bun SEA binary (`env.bunSEA`) or in non-development mode, register `serveStatic` handlers on the Hono app so the compiled GUI is served from `gui/dist`.
3. Call `serve()` from `@hono/node-server`, passing the Hono `app.fetch` handler, the configured `port` and `hostname`.
4. Inside the `serve()` callback, call `attach(server)` from `src/ws.ts` to bind the Socket.IO server to the same HTTP server instance.
5. Register process signal handlers (`SIGINT`, `SIGTERM`, `SIGBEAK`) that call `server.close()` and exit.

**Startup sequence diagram**

```mermaid
sequenceDiagram
    participant CLI as "CLI / process"
    participant index as "src/index.ts"
    participant app as "src/app.ts"
    participant ws as "src/ws.ts"
    participant env as "src/lib/env.ts"

    CLI->>index: "launch"
    index->>env: "read frida, port, host, bunSEA, dev"
    index->>app: "import app (Hono instance)"
    index->>app: "conditionally register serveStatic"
    index->>index: "serve(app.fetch, port, hostname)"
    index->>ws: "attach(server)"
    ws->>ws: "new Server(server) → /devices + /session"
```

Sources: [src/index.ts:1-62](), [src/ws.ts:1-39]()

---

## HTTP Layer

The Hono application is constructed in `src/app.ts`. A root `app` instance wraps a nested `api` router mounted at `/api`.

**Hono middleware and routing structure**

```mermaid
graph TD
    appInstance["app\n(Hono root)"]
    loggerMW["logger()\nmiddleware"]
    prettyMW["prettyJSON()\non /api/*"]
    apiRouter["api\n(Hono sub-router → /api)"]

    versionRoute["GET /api/version\n→ frida + igf versions"]
    dtsRoute["GET /api/d.ts/pack\n→ agent type definitions JSON"]

    deviceRoutes["src/routes/devices.ts\n/devices, /device/:udid/*"]
    transferRoutes["src/routes/transfer.ts\n/download, /upload, /dump"]
    dataRoutes["src/routes/data.ts\n/hooks, /history/*, /logs/*"]
    llmRoutes["src/routes/llm.ts\n/llm/*"]

    staticAssets["serveStatic\n/assets/*, /*\n(GUI SPA)"]

    appInstance --> loggerMW
    appInstance --> prettyMW
    appInstance --> apiRouter
    appInstance --> staticAssets
    apiRouter --> versionRoute
    apiRouter --> dtsRoute
    apiRouter --> deviceRoutes
    apiRouter --> transferRoutes
    apiRouter --> dataRoutes
    apiRouter --> llmRoutes
```

Sources: [src/app.ts:1-53](), [src/index.ts:19-29]()

### Middleware

| Middleware | Scope | Purpose |
|---|---|---|
| `logger()` | All routes | Logs each HTTP request/response to stdout |
| `prettyJSON()` | `/api/*` | Pretty-prints JSON responses when `?pretty` is in the query |
| `serveStatic` | `/assets/*`, `/*` | Serves compiled GUI from `gui/dist` (production / SEA mode) |

### Built-in API Routes

Two small routes are defined directly in `src/app.ts` rather than in route files:

- `GET /api/version` — Returns the Frida runtime version (resolved via `getVersion()`) and the `igf` package version from `package.json`.
- `GET /api/d.ts/pack` — Reads the bundled TypeScript type definitions for the agent (`frida16.json` or `frida17.json`) from the assets archive and returns them as JSON. Used by the Monaco editor in the GUI for autocompletion.

Sources: [src/app.ts:23-49]()

---

## Socket.IO Layer

The Socket.IO server is attached to the same underlying HTTP server in `src/ws.ts`. It exposes two named namespaces.

**Socket.IO namespaces**

```mermaid
graph LR
    ioServer["Server\n(socket.io)"]
    devicesNS["/devices namespace"]
    sessionNS["/session namespace"]
    deviceMgr["manager\n(frida DeviceManager)\nsrc/session.ts"]
    sessionMgr["connect(socket, params)\nsrc/session.ts"]

    ioServer --> devicesNS
    ioServer --> sessionNS
    devicesNS -->|"emit change"| deviceMgr
    sessionNS -->|"on connection"| sessionMgr
```

### `/devices` Namespace

- Stateless namespace; no per-socket logic.
- Listens to `manager.changed` (a Frida signal from `src/session.ts`).
- On any device change, broadcasts `emit("change")` to all connected clients.
- Clients use this to refresh the device and app list in the GUI.

### `/session` Namespace

- Handles one socket per analysis session (one Frida agent attachment).
- On `connection`, calls `parse(socket.handshake.query)` to extract connection parameters (device ID, bundle/PID).
- If parameters are valid, calls `connect(socket, params)` which manages the Frida agent lifecycle.
- If parameters are missing or invalid, emits `"invalid"` and disconnects the socket after 100 ms.

Sources: [src/ws.ts:1-39]()

---

## Session Lifecycle

Session creation and teardown are managed by `src/session.ts`. The `connect` function:

1. Resolves the Frida device by UDID.
2. Spawns or attaches to the target process.
3. Loads the appropriate agent script (`fruity.js` or `droid.js`).
4. Wires agent messages to Socket.IO events emitted on the session socket.
5. Forwards `rpc` and `eval` events from the client to the agent.
6. Cleans up when the socket disconnects.

The `parse` function validates that the handshake query contains either a `bundle` (spawn mode) or `pid` (attach mode) and a `device` UDID.

For full RPC event type definitions, see [WebSocket & RPC Layer](#4.2).

---

## Data Serialization

`src/lib/serializer.ts` provides three serialization helpers used by device routes to convert Frida internal types to plain JSON-safe objects:

| Function | Input Type | Output Shape |
|---|---|---|
| `device(dev)` | `frida.Device` | `{ id, name, type, removable }` |
| `app(app)` | `frida.Application` | `{ name, identifier, pid }` |
| `process(proc)` | `frida.Process` | `{ name, pid, path, user, ppid, started }` |

`removable` is `true` only for remote devices that are not the `"Local Socket"` device.

Sources: [src/lib/serializer.ts:1-64]()

---

## CLI and Environment

The server reads configuration from command-line arguments (parsed via `src/lib/cli.ts`) and environment variables (resolved in `src/lib/env.ts`).

| Option | Type | Description |
|---|---|---|
| `--frida` | string | Frida major version to use: `16` or `17` |
| `--host` | string | Bind hostname |
| `--port` | string | Bind port |
| `--help` / `-h` | boolean | Print help and exit |
| `--dry-run` | boolean | Used with the reset command; no files deleted |

Sources: [src/lib/cli.ts:1-14]()

### Data Reset

`src/lib/reset.ts` exports the `reset(dryRun: boolean)` function. It uses `env-paths` to locate the application's data, cache, config, and log directories under the `ist.codecolor.grapefruit` namespace, then removes them. Invoked via the CLI when the user wants to uninstall or clear all stored data.

Sources: [src/lib/reset.ts:1-43]()

---

## Subsystem Map

The following diagram shows how the four major subsystems of the backend relate to each other in terms of code files.

```mermaid
graph TD
    subgraph Entry ["Entry"]
        indexts["src/index.ts\nserve + attach"]
    end

    subgraph HTTP ["HTTP (Hono)"]
        appts["src/app.ts\napp + api router"]
        devR["src/routes/devices.ts"]
        xferR["src/routes/transfer.ts"]
        dataR["src/routes/data.ts"]
        llmR["src/routes/llm.ts"]
    end

    subgraph WS ["WebSocket (Socket.IO)"]
        wsts["src/ws.ts\nattach(server)"]
        sessionts["src/session.ts\nparse + connect"]
    end

    subgraph Storage ["Storage (Drizzle + SQLite)"]
        schema["src/lib/schema.ts\ntable definitions"]
        base["src/lib/store/base.ts\nBaseLogStore"]
        stores["HookStore\nCryptoStore\nNSURLStore\nXPCStore\nFlutterStore\nJNIStore\nPrivacyStore\nTapStore"]
    end

    indexts --> appts
    indexts --> wsts
    appts --> devR
    appts --> xferR
    appts --> dataR
    appts --> llmR
    wsts --> sessionts
    dataR --> stores
    base --> stores
    schema --> base
```

Sources: [src/index.ts:1-62](), [src/app.ts:1-53](), [src/ws.ts:1-39](), [drizzle.config.ts:1-7]()

---

# Page: HTTP API

# HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drizzle.config.ts](drizzle.config.ts)
- [drizzle/meta/_journal.json](drizzle/meta/_journal.json)
- [src/app.ts](src/app.ts)
- [src/lib/schema.ts](src/lib/schema.ts)
- [src/lib/serializer.ts](src/lib/serializer.ts)
- [src/lib/store/base.ts](src/lib/store/base.ts)
- [src/lib/store/crypto.ts](src/lib/store/crypto.ts)
- [src/lib/store/flutter.ts](src/lib/store/flutter.ts)
- [src/lib/store/hooks.ts](src/lib/store/hooks.ts)
- [src/lib/store/privacy.ts](src/lib/store/privacy.ts)
- [src/lib/store/xpc.ts](src/lib/store/xpc.ts)
- [src/relay.ts](src/relay.ts)
- [src/routes/data.ts](src/routes/data.ts)
- [src/session.ts](src/session.ts)
- [src/tests/app.test.ts](src/tests/app.test.ts)
- [src/types.ts](src/types.ts)

</details>



This page documents every REST endpoint exposed by the Grapefruit backend server under the `/api` prefix. It covers device enumeration, file transfer, text log retrieval, and all history/event-store endpoints. For the WebSocket/RPC layer that runs alongside the HTTP API, see [WebSocket & RPC Layer](#4.2). For the underlying storage models that back the history endpoints, see [Data Storage](#4.3).

---

## Overview

The HTTP layer is a [Hono](https://hono.dev/) application assembled in [src/app.ts]() and mounted at the path prefix `/api`. Route modules are composed via `api.route("/", ...)` calls:

**Route assembly diagram**

```mermaid
graph TD
    A["src/app.ts\nHono app"] -->|"app.route('/api', api)"| B["api (Hono sub-router)"]
    B -->|"api.route('/', deviceRoutes)"| C["src/routes/devices.ts"]
    B -->|"api.route('/', transferRoutes)"| D["src/routes/transfer.ts"]
    B -->|"api.route('/', dataRoutes)"| E["src/routes/data.ts"]
    B -->|"api.route('/', llmRoutes)"| F["src/routes/llm.ts"]
    B --> G["GET /version"]
    B --> H["GET /d.ts/pack"]
```

Sources: [src/app.ts:1-53]()

Two Hono middleware are applied globally:

| Middleware | Scope | Effect |
|---|---|---|
| `logger()` | All routes | Console-logs every request/response |
| `prettyJSON()` | `/api/*` | Formats JSON responses when `?pretty` is in the query |

Sources: [src/app.ts:18-19]()

---

## Utility Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/version` | Returns the running Frida version and Grapefruit (`igf`) package version |
| `GET` | `/api/d.ts/pack` | Returns the bundled Frida TypeScript type pack JSON for the configured Frida version |

**`GET /api/version` response shape:**
```json
{ "frida": "16.x.x", "igf": "1.x.x" }
```

Sources: [src/app.ts:23-44]()

---

## Device Management Endpoints

Routes live in `src/routes/devices.ts` and are mounted at `/api`.

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/devices` | List all connected Frida devices |
| `GET` | `/api/device/:udid/info` | Device system info (`name`, `platform`, `arch`) |
| `GET` | `/api/device/:udid/apps` | Enumerate installed applications |
| `GET` | `/api/device/:udid/processes` | Enumerate running processes |
| `GET` | `/api/device/:udid/icon/:bundle` | Fetch the icon for a bundle ID; `404` if not found |
| `PUT` | `/api/devices/remote/:host` | Register a remote Frida device by hostname |
| `DELETE` | `/api/devices/remote/:host` | Remove a previously added remote device; `404` if unknown |

**App list item shape** (from `src/lib/serializer.ts`):
```json
{ "name": "...", "identifier": "...", "pid": 1234 }
```

**Process list item shape:**
```json
{ "name": "...", "pid": 1234, "path": "...", "user": "...", "ppid": 0, "started": "..." }
```

Sources: [src/lib/serializer.ts:1-64](), [src/tests/app.test.ts:38-105]()

---

## File Transfer Endpoints

Routes live in `src/routes/transfer.ts`.

| Method | Path | Query params | Description |
|---|---|---|---|
| `GET` | `/api/download/:device/:pid` | `path` (required) | Download a file from the target app sandbox. Returns `400` if `path` is missing, `501` for `Range` requests |
| `POST` | `/api/upload/:device/:pid` | `path` (required) | Upload a file into the target app sandbox. Returns `400` if `path` is missing |
| `GET` | `/api/dump/:device/:pid` | — | Pull a decrypted copy of the app binary (iOS only) |

The `:pid` parameter is the PID of the process that the Frida session is attached to, used to route the file operation through the correct agent session.

Sources: [src/tests/app.test.ts:120-150]()

---

## Log File Endpoints

These endpoints serve raw text log files written to disk during a session. Routes are defined inline in `src/routes/data.ts`.

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/logs/:device/:identifier/:type` | Read a log file. `type` must be `syslog` or `agent`. Returns `400` for invalid types, empty string if no file exists yet |
| `DELETE` | `/api/logs/:device/:identifier` | Delete the entire log directory for a session |

**Log tail behavior:** Files up to 1 MB (`LOG_TAIL_BYTES = 1024 * 1024`) are returned in full. Larger files return the last 1 MB, trimmed to the nearest line boundary.

**`?download` query param:** When set, the `GET` endpoint sets `Content-Disposition: attachment` and streams the complete file regardless of size.

Sources: [src/routes/data.ts:220-278]()

---

## History / Event Store Endpoints

Most history endpoints follow a common pattern. The `createHistoryRoutes` factory function in `src/routes/data.ts` generates a `GET` + `DELETE` pair for every DB-backed log store.

**`createHistoryRoutes` factory pattern**

```mermaid
graph LR
    F["createHistoryRoutes(config)"] --> G["GET /{path}/:device/:identifier"]
    F --> H["DELETE /{path}/:device/:identifier"]
    G --> I["config.createStore(deviceId, identifier)"]
    I --> J["store.query(options, defaultLimit)"]
    I --> K["store.count(filters)"]
    G --> L["JSON response\n{responseKey, total, limit, offset}"]
    H --> M["store.rm()"]
    H --> N["204 No Content"]
```

Sources: [src/routes/data.ts:38-104]()

### Common Query Parameters

All paginated `GET` endpoints accept these parameters:

| Parameter | Type | Default | Description |
|---|---|---|---|
| `limit` | integer | store-specific | Max records to return |
| `offset` | integer | `0` | Records to skip (for pagination) |
| `since` | ISO timestamp string | — | Return only records with `timestamp` after this value |

Additional store-specific filter parameters are documented per endpoint below.

**Paginated response envelope:**
```json
{
  "hooks|logs|requests": [...],
  "total": 42,
  "limit": 1000,
  "offset": 0
}
```

Sources: [src/routes/data.ts:22-104]()

---

### Hooks

Route path prefix: `/api/hooks`  
Backed by: `HookStore` (`src/lib/store/hooks.ts`)  
Default limit: `1000`

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/hooks/:device/:identifier` | Query hook events |
| `DELETE` | `/api/hooks/:device/:identifier` | Clear all hook records |

**Extra filter:**

| Parameter | Description |
|---|---|
| `category` | Filter by hook category (e.g. `crypto`, `network`, `flutter.channel`) |

**Record shape:**
```json
{
  "id": 1,
  "timestamp": "...",
  "category": "crypto",
  "symbol": "CCCrypt",
  "direction": "out",
  "line": "...",
  "extra": { ... },
  "createdAt": "..."
}
```

Sources: [src/routes/data.ts:106-122](), [src/lib/store/hooks.ts:1-36]()

---

### Crypto

Route path prefix: `/api/history/crypto`  
Backed by: `CryptoStore` (`src/lib/store/crypto.ts`)  
Default limit: `1000`

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/history/crypto/:device/:identifier` | Query crypto intercept records |
| `DELETE` | `/api/history/crypto/:device/:identifier` | Clear all crypto records |

**Record shape:**
```json
{
  "id": 1,
  "timestamp": "...",
  "symbol": "CCCrypt",
  "direction": "encrypt",
  "line": "...",
  "extra": { "algo": "AES" },
  "backtrace": ["0x1000", ...],
  "data": "<base64-encoded bytes>",
  "createdAt": "..."
}
```

The `data` field contains the raw intercepted buffer encoded as Base64.

Sources: [src/routes/data.ts:124-140](), [src/lib/store/crypto.ts:1-35]()

---

### NSURLSession (iOS Network)

Route path prefix: `/api/history/nsurl`  
Backed by: `NSURLStore` (`src/lib/store/nsurl.ts`)  
Default limit: `5000`

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/history/nsurl/:device/:identifier` | Query captured NSURLSession requests |
| `DELETE` | `/api/history/nsurl/:device/:identifier` | Clear all NSURL records |
| `GET` | `/api/history/nsurl/:device/:identifier/har` | Export all requests as a HAR archive (sets `Content-Disposition: attachment`) |
| `GET` | `/api/history/nsurl/:device/:identifier/attachment/:requestId` | Stream the response body attachment for a specific request |

The NSURL routes are defined individually (not via the factory), as the request lifecycle involves upsert semantics — a single `requestId` accumulates multiple event types (`requestWillBeSent`, `responseReceived`, `dataReceived`, `loadingFinished`).

**`GET /history/nsurl` response shape:**
```json
{
  "requests": [ { "method": "GET", "url": "...", "statusCode": 200, ... } ],
  "total": 1,
  "limit": 5000,
  "offset": 0
}
```

Sources: [src/routes/data.ts:284-371]()

---

### HTTP (Android Network)

Route path prefix: `/api/history/http`  
Backed by: `HttpStore` (`src/lib/store/http.ts`)  
Default limit: `5000`

Mirrors the NSURL endpoint set exactly. Used for Android OkHttp/HttpURLConnection interception.

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/history/http/:device/:identifier` | Query captured Android HTTP requests |
| `DELETE` | `/api/history/http/:device/:identifier` | Clear all HTTP records |
| `GET` | `/api/history/http/:device/:identifier/har` | Export as HAR (filename: `<identifier>-http.har`) |
| `GET` | `/api/history/http/:device/:identifier/attachment/:requestId` | Stream response body attachment |

Sources: [src/routes/data.ts:373-458]()

---

### XPC (iOS IPC)

Route path prefix: `/api/history/xpc`  
Backed by: `XPCStore` (`src/lib/store/xpc.ts`)  
Default limit: `5000`

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/history/xpc/:device/:identifier` | Query XPC/NSXPC message records |
| `DELETE` | `/api/history/xpc/:device/:identifier` | Clear all XPC records |

**Extra filter:**

| Parameter | Values | Description |
|---|---|---|
| `protocol` | `xpc`, `nsxpc` | Filter by protocol type |

**Record shape:**
```json
{
  "id": 1,
  "timestamp": "...",
  "protocol": "nsxpc",
  "event": "received",
  "direction": "<",
  "service": "com.apple.cfprefsd",
  "peer": 42,
  "message": { ... },
  "backtrace": [...],
  "createdAt": "..."
}
```

Sources: [src/routes/data.ts:179-197](), [src/lib/store/xpc.ts:1-41]()

---

### Flutter

Route path prefix: `/api/history/flutter`  
Backed by: `FlutterStore` (`src/lib/store/flutter.ts`)  
Default limit: `5000`

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/history/flutter/:device/:identifier` | Query Flutter method channel events |
| `DELETE` | `/api/history/flutter/:device/:identifier` | Clear all Flutter records |

**Record shape:**
```json
{
  "id": 1,
  "timestamp": "...",
  "type": "method",
  "direction": "native",
  "channel": "plugins.flutter.io/share",
  "data": { "method": "share", "args": { "text": "hello" } },
  "createdAt": "..."
}
```

Sources: [src/routes/data.ts:163-177](), [src/lib/store/flutter.ts:1-27]()

---

### JNI (Android Native Interface)

Route path prefix: `/api/history/jni`  
Backed by: `JNIStore` (`src/lib/store/jni.ts`)  
Default limit: `5000`

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/history/jni/:device/:identifier` | Query JNI call records |
| `DELETE` | `/api/history/jni/:device/:identifier` | Clear all JNI records |

**Extra filter:**

| Parameter | Description |
|---|---|
| `method` | Filter by JNI method name (e.g. `FindClass`, `GetStringUTFChars`) |

**Record shape:**
```json
{
  "id": 1,
  "timestamp": "...",
  "type": "call",
  "method": "FindClass",
  "callType": "JNIEnv",
  "threadId": 1,
  "args": ["com/example/Test"],
  "ret": "0x5678",
  "backtrace": [...],
  "library": "libnative.so",
  "createdAt": "..."
}
```

Sources: [src/routes/data.ts:142-161]()

---

### Privacy

Route path prefix: `/api/history/privacy`  
Backed by: `PrivacyStore` (`src/lib/store/privacy.ts`)  
Default limit: `1000`

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/history/privacy/:device/:identifier` | Query privacy-sensitive API access records |
| `DELETE` | `/api/history/privacy/:device/:identifier` | Clear all privacy records |

**Extra filters:**

| Parameter | Description |
|---|---|
| `category` | Filter by category (e.g. `location`, `camera`) |
| `severity` | Filter by severity level |

Sources: [src/routes/data.ts:199-217](), [src/lib/store/privacy.ts:1-41]()

---

### Hermes Bytecode

Route path prefix: `/api/hermes`  
Backed by: `HermesStore` (`src/lib/store/hermes.ts`)  
Default limit: `100`

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/hermes/:device/:identifier` | List captured Hermes bytecode bundles |
| `GET` | `/api/hermes/:device/:identifier/download/:id` | Download a specific Hermes blob by DB row ID |
| `DELETE` | `/api/hermes/:device/:identifier/:id` | Delete a single Hermes record |
| `DELETE` | `/api/hermes/:device/:identifier` | Clear all Hermes records |

**List record shape:**
```json
{
  "id": 1,
  "url": "https://...",
  "hash": "sha256hex...",
  "size": 12345,
  "createdAt": "..."
}
```

The download endpoint sets `Content-Type: application/octet-stream` and derives the filename from the URL's last path segment.

Sources: [src/routes/data.ts:463-535]()

---

### Taps Snapshot

Route path prefix: `/api/taps`  
Backed by: `createTapStore` (`src/lib/store/taps.ts`)

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/taps/:device/:identifier` | Load the persisted tap rule set; returns `null` if none saved |
| `DELETE` | `/api/taps/:device/:identifier` | Clear the tap snapshot |

Taps are not a paginated event log — they store the current set of active interception rules (e.g. `[{ type: "builtin", id: "crypto" }, { type: "objc", cls: "NSURLSession", sel: "dataTaskWithRequest:" }]`) as a JSON snapshot.

Sources: [src/routes/data.ts:537-554]()

---

## Complete Endpoint Map

The following diagram maps every endpoint to the code entity that handles it.

```mermaid
graph TD
    subgraph "src/app.ts"
        VER["GET /api/version"]
        DTS["GET /api/d.ts/pack"]
    end

    subgraph "src/routes/devices.ts"
        DEVLIST["GET /api/devices"]
        DEVINFO["GET /api/device/:udid/info"]
        APPS["GET /api/device/:udid/apps"]
        PROCS["GET /api/device/:udid/processes"]
        ICON["GET /api/device/:udid/icon/:bundle"]
        REMPUT["PUT /api/devices/remote/:host"]
        REMDEL["DELETE /api/devices/remote/:host"]
    end

    subgraph "src/routes/transfer.ts"
        DL["GET /api/download/:device/:pid"]
        UL["POST /api/upload/:device/:pid"]
        DUMP["GET /api/dump/:device/:pid"]
    end

    subgraph "src/routes/data.ts"
        LOGSGET["GET /api/logs/:device/:identifier/:type"]
        LOGSDEL["DELETE /api/logs/:device/:identifier"]

        HOOKSGET["GET /api/hooks/:device/:identifier"]
        HOOKSDEL["DELETE /api/hooks/:device/:identifier"]

        CRYPTOGET["GET /api/history/crypto/:device/:identifier"]
        CRYPTODEL["DELETE /api/history/crypto/:device/:identifier"]

        NSURLGET["GET /api/history/nsurl/:device/:identifier"]
        NSURLDEL["DELETE /api/history/nsurl/:device/:identifier"]
        NSURLHAR["GET /api/history/nsurl/:device/:identifier/har"]
        NSURLATT["GET /api/history/nsurl/:device/:identifier/attachment/:requestId"]

        HTTPGET["GET /api/history/http/:device/:identifier"]
        HTTPDEL["DELETE /api/history/http/:device/:identifier"]
        HTTPHAR["GET /api/history/http/:device/:identifier/har"]
        HTTPATT["GET /api/history/http/:device/:identifier/attachment/:requestId"]

        XPCGET["GET /api/history/xpc/:device/:identifier"]
        XPCDEL["DELETE /api/history/xpc/:device/:identifier"]

        FLUTTERGET["GET /api/history/flutter/:device/:identifier"]
        FLUTTERDEL["DELETE /api/history/flutter/:device/:identifier"]

        JNIGET["GET /api/history/jni/:device/:identifier"]
        JNIDEL["DELETE /api/history/jni/:device/:identifier"]

        PRIVGET["GET /api/history/privacy/:device/:identifier"]
        PRIVDEL["DELETE /api/history/privacy/:device/:identifier"]

        HERMESGET["GET /api/hermes/:device/:identifier"]
        HERMESDL["GET /api/hermes/:device/:identifier/download/:id"]
        HERMESDEL1["DELETE /api/hermes/:device/:identifier/:id"]
        HERMESDEL2["DELETE /api/hermes/:device/:identifier"]

        TAPSGET["GET /api/taps/:device/:identifier"]
        TAPSDEL["DELETE /api/taps/:device/:identifier"]
    end
```

Sources: [src/app.ts:1-53](), [src/routes/data.ts:1-556]()

---

## Store-to-Endpoint Mapping

```mermaid
graph LR
    subgraph "Stores (src/lib/store/)"
        HS["HookStore\nhooks.ts"]
        CS["CryptoStore\ncrypto.ts"]
        NS["NSURLStore\nnsurl.ts"]
        HTTPS["HttpStore\nhttp.ts"]
        XS["XPCStore\nxpc.ts"]
        FS["FlutterStore\nflutter.ts"]
        JS["JNIStore\njni.ts"]
        PS["PrivacyStore\nprivacy.ts"]
        HES["HermesStore\nhermes.ts"]
        TS["createTapStore\ntaps.ts"]
    end

    subgraph "HTTP Endpoints (src/routes/data.ts)"
        E1["/api/hooks/*"]
        E2["/api/history/crypto/*"]
        E3["/api/history/nsurl/*"]
        E4["/api/history/http/*"]
        E5["/api/history/xpc/*"]
        E6["/api/history/flutter/*"]
        E7["/api/history/jni/*"]
        E8["/api/history/privacy/*"]
        E9["/api/hermes/*"]
        E10["/api/taps/*"]
    end

    HS --> E1
    CS --> E2
    NS --> E3
    HTTPS --> E4
    XS --> E5
    FS --> E6
    JS --> E7
    PS --> E8
    HES --> E9
    TS --> E10
```

Sources: [src/routes/data.ts:1-60](), [src/lib/store/hooks.ts:1-36](), [src/lib/store/crypto.ts:1-35](), [src/lib/store/xpc.ts:1-41](), [src/lib/store/flutter.ts:1-27](), [src/lib/store/privacy.ts:1-41]()

---

## Error Handling

All history `GET` endpoints catch store errors and fall back to an empty response rather than returning a `5xx`. Log routes return `400` for invalid `type` parameters. Attachment endpoints return `404` if no attachment record is found or the file no longer exists on disk.

| Condition | Status code |
|---|---|
| Invalid log type parameter | `400` |
| Non-existent device | `404` or `500` (Frida throws) |
| Non-existent remote device on DELETE | `404` |
| Missing `path` query param on transfer | `400` |
| `Range` header on download | `501` |
| No attachment for `requestId` | `404` |
| Store query failure | `200` with empty array |
| Store clear failure | `500` with plain text error |

Sources: [src/routes/data.ts:83-100](), [src/tests/app.test.ts:71-150]()

---

# Page: WebSocket & RPC Layer

# WebSocket & RPC Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drizzle/meta/_journal.json](drizzle/meta/_journal.json)
- [gui/src/lib/rpc.ts](gui/src/lib/rpc.ts)
- [src/lib/schema.ts](src/lib/schema.ts)
- [src/lib/store/privacy.ts](src/lib/store/privacy.ts)
- [src/relay.ts](src/relay.ts)
- [src/routes/data.ts](src/routes/data.ts)
- [src/session.ts](src/session.ts)
- [src/types.ts](src/types.ts)
- [src/ws.ts](src/ws.ts)

</details>



This page covers the Socket.IO server, its two namespaces (`/devices` and `/session`), the typed event interfaces, the session lifecycle on the server, the event relay from Frida agents to GUI clients, and the client-side RPC proxy pattern used to call agent methods.

For the HTTP endpoints exposed alongside this server, see [4.1](#4.1). For how the GUI's `SessionContext` holds the RPC handles and uses them in tab components, see [5.1](#5.1). For the data stores that receive persisted events, see [4.3](#4.3).

---

## Server Initialization

The Socket.IO server is created in [src/ws.ts:1-39](). The exported `attach()` function accepts the Hono/Node HTTP server instance and wraps it with a `Server` from `socket.io`, typed with `ClientToServerEvents` and `ServerToClientEvents`.

Two namespaces are registered:

| Namespace | Purpose |
|---|---|
| `/devices` | Broadcasts device list changes to all connected GUI clients |
| `/session` | Per-analysis-session channel between the GUI and a Frida agent |

The Frida device manager's `changed` signal is wired to push a `change` event to all clients on `/devices` whenever a USB or network device connects or disconnects [src/ws.ts:10-18]().

Sources: [src/ws.ts:1-39]()

---

## Event Type Interfaces

All Socket.IO event types are defined in [src/types.ts](). The server imports these into the `Server<ClientToServerEvents, ServerToClientEvents>` constructor, giving full TypeScript coverage to every `socket.emit` and `socket.on` call.

### `ServerToClientEvents` — server → GUI

Defined in [src/types.ts:44-66]().

| Event | Payload | Description |
|---|---|---|
| `ready` | `pid: number` | Agent loaded and attached; carries the target PID |
| `change` | — | Device list changed (used on `/devices`) |
| `denied` | — | Bundle is restricted |
| `detached` | `reason: string` | Frida session detached |
| `log` | `level, text` | Agent `console.*` output |
| `syslog` | `text` | Device syslog line |
| `invalid` | — | Session query params were malformed |
| `hook` | `BaseHookMessage` | Hook event (userspace, privacy) |
| `flutter` | `FlutterEvent` | Flutter method channel message |
| `crypto` | `BaseHookMessage, data?` | Crypto hook result, optional binary payload |
| `nsurl` | `NSURLEvent` | iOS NSURLSession network event |
| `droidHttp` | `HttpEvent` | Android HTTP event |
| `xpc` | `XPCEvent` | XPC / NSXPC message |
| `jni` | `JNIEvent` | JNI call event |
| `privacy` | `PrivacyMessage` | Privacy-sensitive API call |
| `hermes` | `{url, hash, size}` | Hermes bytecode bundle captured |
| `memoryScan` | `MemoryScanEvent, data?` | Memory scan result |
| `fatal` | `detail` | Unrecoverable agent error |
| `lifecycle` | `"inactive"\|"active"\|...` | App lifecycle transition |

### `ClientToServerEvents` — GUI → server

Defined in [src/types.ts:70-74]().

| Event | Payload | Description |
|---|---|---|
| `rpc` | `mod, method, args[], ack` | Call an agent RPC method |
| `eval` | `source, name, ack` | Evaluate an arbitrary script string in the agent |
| `clearLog` | `type, ack` | Truncate a `syslog` or `agent` log file |

All three use Socket.IO acknowledgement callbacks (`ack(err, result)`).

Sources: [src/types.ts:44-74]()

---

## `/session` Namespace: Connection and Lifecycle

**Server-side diagram — connection path:**

```mermaid
sequenceDiagram
    participant "GUI Browser" as GUI
    participant "src/ws.ts attach()" as WS
    participant "src/session.ts parse()" as Parse
    participant "src/session.ts connect()" as Connect
    participant "Frida Device" as Frida

    GUI->>WS: "Socket.IO connect /session?device=&platform=&mode=&bundle="
    WS->>Parse: "parse(socket.handshake.query)"
    alt "invalid params"
        Parse-->>WS: "null"
        WS->>GUI: "emit('invalid')"
        WS->>GUI: "disconnect()"
    else "valid params → SessionParams"
        Parse-->>WS: "SessionParams"
        WS->>Connect: "connect(socket, params)"
        Connect->>Frida: "manager.getDeviceById()"
        Connect->>Frida: "device.spawn() or use existing pid"
        Connect->>Frida: "device.attach(pid)"
        Connect->>Frida: "session.createScript(agentSource)"
        Connect->>Connect: "setupRelay(socket, script, logger, stores)"
        Connect->>Connect: "setupSocketHandlers(socket, script, session, logger)"
        Connect->>Frida: "script.load()"
        Connect->>GUI: "emit('ready', pid)"
    end
```

Sources: [src/ws.ts:21-36](), [src/session.ts:141-225]()

### `parse()` — Query Parameter Validation

[src/session.ts:141-159]() reads `device`, `platform`, `mode`, `bundle`, and `pid` from the Socket.IO handshake query and returns a typed `SessionParams` object, or `null` on validation failure.

```
SessionParams {
  platform:  "fruity" | "droid"
  mode:      "app" | "daemon"
  deviceId:  string
  bundle?:   string   // required when mode === "app"
  pid?:      number   // required when mode === "daemon"
  name?:     string
}
```

### `connect()` — Session Bootstrap

[src/session.ts:161-225]() performs the full attachment sequence:

1. Resolves the device via Frida's device manager.
2. In `app` mode: checks the bundle against the restricted-bundle list, then spawns/attaches to the process via `resolveAppPid()`.
3. In `daemon` mode: attaches directly to the provided PID.
4. Constructs a `SessionStores` bundle (one store per data type).
5. Opens a `LogWriter` for syslog and agent log files.
6. Creates and loads the Frida script.
7. Calls `setupRelay()` and `setupSocketHandlers()`.
8. Emits `ready` with the actual PID.

### `setupSocketHandlers()` — Inbound Event Handling

[src/session.ts:65-139]() wires the `rpc`, `eval`, `clearLog`, and `disconnect` Socket.IO events on the server socket.

| Socket event | Server action |
|---|---|
| `rpc` | Calls `script.exports.invoke(ns, method, args)`, calls `ack` with result or error string |
| `eval` | Calls `script.exports.invoke("script", "evaluate", [source, name])` |
| `clearLog` | Calls `logger.empty(type)` |
| `disconnect` | Unloads the script, detaches the session, closes the logger |

Sources: [src/session.ts:65-139](), [src/session.ts:141-225]()

---

## Event Relay: Agent → GUI

The relay ([src/relay.ts]()) bridges the Frida `script.message` signal to the Socket.IO socket. It is called from `connect()` as `setupRelay(socket, script, logger, stores)`.

**Relay subject routing:**

```mermaid
flowchart TD
    A["script.message (Frida)"]
    A -->|"type == 'send'"| B["switch payload.subject"]
    B -->|"syslog"| C["socket.emit('syslog')\nlogger.appendSyslog()"]
    B -->|"nsurl"| D["socket.emit('nsurl')\nstores.nsurl.upsert()\nchainWrite() if data"]
    B -->|"http"| E["socket.emit('droidHttp')\nstores.http.upsert()\nchainWrite() if data"]
    B -->|"flutter"| F["socket.emit('flutter')\nstores.flutter.append()"]
    B -->|"xpc"| G["socket.emit('xpc')\nstores.xpc.append()"]
    B -->|"jni"| H["socket.emit('jni')\nstores.jni.append()"]
    B -->|"hook"| I["socket.emit('hook')\nstores.hooks.append()"]
    B -->|"crypto"| J["socket.emit('crypto')\nstores.crypto.append()"]
    B -->|"hermes"| K["socket.emit('hermes')\nstores.hermes.append()"]
    B -->|"privacy"| L["socket.emit('privacy')\nstores.privacy.append()"]
    B -->|"memoryScan"| M["socket.emit('memoryScan')"]
    B -->|"fatal"| N["socket.emit('fatal')"]
    B -->|"lifecycle"| O["socket.emit('lifecycle')"]
    B -->|"frida:load-bridge"| P["loadBridge() → script.post()"]
    A -->|"logHandler"| Q["socket.emit('log')\nlogger.appendAgentLog()"]
```

Each subject results in two effects: a real-time push to the connected GUI socket, and persistence into the matching `SessionStore`. Binary data (the second argument to Frida's `send()`) is handled through `chainWrite()`, which serializes async file writes per `requestId` to avoid race conditions [src/relay.ts:43-59]().

Sources: [src/relay.ts:32-278]()

---

## Client-Side RPC

The GUI's typed RPC layer lives in [gui/src/lib/rpc.ts](). It converts Socket.IO acknowledgement-based calls into Promises and builds a two-level Proxy object that maps `rpc.namespace.method(...args)` to the appropriate `socket.emit("rpc", ...)` call.

### `createExecutor()` — Pending-Queue Pattern

[gui/src/lib/rpc.ts:267-309]() returns an `executor` function. Before the server sends `ready`, any call queued against the executor is stored in a `pending` array. On `ready`, the entire queue is flushed and run in order. On `disconnect`, all pending items are rejected with a `"socket disconnected"` error.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> "not ready (pending queue)"
    "not ready (pending queue)" --> "ready" : "socket 'ready' event → flush queue"
    "ready" --> "not ready (pending queue)" : "socket 'disconnect' event → reject all"
    "ready" --> "ready" : "executor() → immediate socket.emit('rpc')"
    "not ready (pending queue)" --> "not ready (pending queue)" : "executor() → push to pending[]"
```

### `createProxy<T>()` — Two-Level Proxy

[gui/src/lib/rpc.ts:311-326]() builds a `Proxy` of a `Proxy`. Accessing `proxy.namespace` returns a nested proxy. Accessing `proxy.namespace.method` returns a variadic function that calls `executor(namespace, method, args)`.

This lets the GUI write:

```ts
fruity.keychain.list()
fruity.memory.scan(pattern, options)
droid.classes.inspect(className)
```

…with no boilerplate — each call compiles to `socket.emit("rpc", "keychain", "list", [], ack)`.

### `createThrowingProxy<T>()` — Platform Guard

[gui/src/lib/rpc.ts:328-347]() returns a proxy where every method call throws an error like `"Cannot use fruity API when connected to droid platform"`. This ensures that `fruity.*` calls are rejected at runtime when the session is an Android session, and vice versa.

### `createAPI()` — Entry Point

[gui/src/lib/rpc.ts:359-376]() is the public factory consumed by `SessionProvider` in the GUI. Given a socket and a `platform` string, it creates one real proxy and one throwing proxy, returning `{ fruity: AsyncFruityRPC, droid: AsyncDroidRPC }`.

**RPC call data flow:**

```mermaid
sequenceDiagram
    participant "Tab Component" as Tab
    participant "createProxy (Proxy trap)" as Proxy
    participant "createExecutor executor()" as Executor
    participant "socket.emit('rpc')" as Socket
    participant "setupSocketHandlers" as Server
    participant "script.exports.invoke()" as Agent

    Tab->>Proxy: "fruity.keychain.list()"
    Proxy->>Executor: "executor('keychain', 'list', [])"
    alt "ready === false"
        Executor->>Executor: "push { run, reject } to pending[]"
        Note over Executor: "waits for 'ready' event"
    end
    Executor->>Socket: "socket.emit('rpc', 'keychain', 'list', [], ack)"
    Socket->>Server: "on('rpc', ns, method, args, ack)"
    Server->>Agent: "script.exports.invoke('keychain', 'list', [])"
    Agent-->>Server: "result"
    Server-->>Socket: "ack(null, result)"
    Socket-->>Executor: "resolve(result)"
    Executor-->>Tab: "Promise<result>"
```

Sources: [gui/src/lib/rpc.ts:267-376]()

---

## Type Aliases

[gui/src/lib/rpc.ts:251-263]() defines the following exported type aliases used throughout the GUI:

| Type | Description |
|---|---|
| `AsyncFruityRPC` | `RemoteRPC<FruityRPCRoute>` — full iOS agent surface |
| `AsyncDroidRPC` | `RemoteRPC<DroidRPCRoute>` — full Android agent surface |
| `CommonRPC` | `Pick<AsyncFruityRPC, "symbol" \| "memory" \| "native" \| "sqlite" \| "script" \| "syslog" \| "rn" \| "threads">` — shared modules usable on either platform |
| `PlatformAPIs` | `{ fruity: AsyncFruityRPC, droid: AsyncDroidRPC }` — the object returned by `createAPI()` |

`RemoteRPC<T>` is defined in the agent registry files and converts each synchronous agent export into an `async` function returning a `Promise`.

The client-side `SessionClientEvents` ([gui/src/lib/rpc.ts:215-231]()) and `SessionServerEvents` ([gui/src/lib/rpc.ts:233-249]()) mirror the server-side `ServerToClientEvents` / `ClientToServerEvents` from [src/types.ts](), providing end-to-end type safety through the Socket.IO client.

Sources: [gui/src/lib/rpc.ts:215-263](), [src/types.ts:44-74]()

---

# Page: Data Storage

# Data Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drizzle.config.ts](drizzle.config.ts)
- [drizzle/meta/_journal.json](drizzle/meta/_journal.json)
- [src/app.ts](src/app.ts)
- [src/lib/schema.ts](src/lib/schema.ts)
- [src/lib/serializer.ts](src/lib/serializer.ts)
- [src/lib/store/base.ts](src/lib/store/base.ts)
- [src/lib/store/crypto.ts](src/lib/store/crypto.ts)
- [src/lib/store/flutter.ts](src/lib/store/flutter.ts)
- [src/lib/store/hooks.ts](src/lib/store/hooks.ts)
- [src/lib/store/privacy.ts](src/lib/store/privacy.ts)
- [src/lib/store/xpc.ts](src/lib/store/xpc.ts)
- [src/relay.ts](src/relay.ts)
- [src/routes/data.ts](src/routes/data.ts)
- [src/session.ts](src/session.ts)
- [src/tests/app.test.ts](src/tests/app.test.ts)
- [src/types.ts](src/types.ts)

</details>



This page documents the SQLite-backed persistence layer used by the Grapefruit backend server to store intercepted events from Frida agents. It covers the Drizzle ORM schema, the `BaseLogStore` abstract class, and every specialized store. For how these stores are exposed over HTTP, see [HTTP API](#4.1). For how events arrive at the stores from the agent, see [WebSocket & RPC Layer](#4.2).

---

## Overview

Each analysis session produces a stream of events (hooks, network requests, crypto calls, JNI calls, etc.). The storage layer persists these events to a local SQLite database so they survive page reloads and can be queried via the REST API later. Each store instance is scoped to a `(deviceId, identifier)` pair, providing data isolation between devices and between target applications.

There is also a separate file-based store (`TapStore`) that holds tap/hook rule configurations as JSON, not in the database.

```mermaid
graph TD
    FridaAgent["Frida Agent"]
    Relay["src/relay.ts\n(setup)"]
    SessionStores["SessionStores\n(src/types.ts)"]

    subgraph Stores["SQLite-backed Stores"]
        HookStore["HookStore"]
        CryptoStore["CryptoStore"]
        NSURLStore["NSURLStore"]
        HttpStore["HttpStore"]
        XPCStore["XPCStore"]
        FlutterStore["FlutterStore"]
        JNIStore["JNIStore"]
        HermesStore["HermesStore"]
        PrivacyStore["PrivacyStore"]
    end

    TapStore["TapStore\n(file-based JSON)"]
    SQLite["SQLite Database\n(drizzle/db.ts)"]
    DataRoutes["src/routes/data.ts"]

    FridaAgent -->|"message events"| Relay
    Relay --> SessionStores
    SessionStores --> Stores
    Stores --> SQLite
    DataRoutes -->|"GET / DELETE"| Stores
    DataRoutes -->|"GET / DELETE"| TapStore
```

Sources: [src/relay.ts:32-278](), [src/types.ts:76-86](), [src/routes/data.ts:1-556]()

---

## Database Setup

The database uses SQLite accessed through [Drizzle ORM](https://orm.drizzle.team/). The schema is defined in `src/lib/schema.ts`, and the shared database connection object is exported from `src/lib/store/db.ts` (imported in every store as `db`). Migrations are managed via `drizzle-kit` and tracked in `drizzle/meta/_journal.json`, which shows four applied migrations.

Configuration is in [drizzle.config.ts:1-7]():

```
schema: "./src/lib/schema.ts"
out:    "./drizzle"
dialect: sqlite
```

Sources: [drizzle.config.ts:1-7](), [drizzle/meta/_journal.json:1-34]()

---

## Schema Definitions

All table definitions are in [src/lib/schema.ts]().

### Table Summary

| Table name | Schema export | Primary store | Key columns |
|---|---|---|---|
| `hooks` | `hooks` | `HookStore` | `category`, `symbol`, `direction`, `line`, `extra` |
| `crypto` | `crypto` | `CryptoStore` | `symbol`, `direction`, `line`, `extra`, `backtrace`, `data` (blob) |
| `nsurl_requests` | `nsurlRequests` | `NSURLStore` | `requestId`, `data` (JSON), `attachment`, `mime` |
| `http_requests` | `httpRequests` | `HttpStore` | `requestId`, `data` (JSON), `attachment`, `mime` |
| `xpc_logs` | `xpcLogs` | `XPCStore` | `protocol`, `event`, `direction`, `service`, `peer`, `message`, `backtrace` |
| `flutter` | `flutter` | `FlutterStore` | `type`, `direction`, `channel`, `data` (JSON) |
| `jni` | `jni` | `JNIStore` | `type`, `method`, `callType`, `threadId`, `args`, `ret`, `backtrace`, `library` |
| `hbc` | `hermes` | `HermesStore` | `url`, `hash`, `size`, `data` (blob) |
| `privacy` | `privacy` | `PrivacyStore` | `category`, `severity`, `symbol`, `direction`, `line`, `extra`, `backtrace` |
| `preferences` | `preferences` | *(system)* | `key`, `value` |

Every event table includes `deviceId`, `identifier`, `timestamp`, and `createdAt` columns.

### Indexing Strategy

Each table has a composite index on `(deviceId, identifier)` for scoped queries. Additional indexes are placed on `timestamp` (for `since`-based incremental queries) and on filterable columns like `category`, `protocol`, `method`, and `severity`.

```mermaid
erDiagram
    hooks {
        integer id PK
        text device_id
        text identifier
        text timestamp
        text category
        text symbol
        text direction
        text line
        text extra
        text created_at
    }
    crypto {
        integer id PK
        text device_id
        text identifier
        text timestamp
        text symbol
        text direction
        text line
        text extra
        text backtrace
        blob data
        text created_at
    }
    nsurl_requests {
        integer id PK
        text device_id
        text identifier
        text request_id
        text data
        text attachment
        text mime
        text created_at
        text updated_at
    }
    xpc_logs {
        integer id PK
        text device_id
        text identifier
        text timestamp
        text protocol
        text event
        text direction
        text service
        integer peer
        text message
        text backtrace
        text created_at
    }
    privacy {
        integer id PK
        text device_id
        text identifier
        text timestamp
        text category
        text severity
        text symbol
        text direction
        text line
        text extra
        text backtrace
        text created_at
    }
    hbc {
        integer id PK
        text device_id
        text identifier
        text url
        text hash
        text size
        blob data
        text created_at
    }
```

Sources: [src/lib/schema.ts:1-221]()

---

## BaseLogStore

`BaseLogStore` is the abstract generic base class for all SQLite-backed log stores. It is defined in [src/lib/store/base.ts]().

```mermaid
classDiagram
    class BaseLogStore {
        #table: TTable
        #deviceId: string
        #identifier: string
        #extraFilters: ExtraFilter[]
        +query(options, defaultLimit) TTable_inferSelect[]
        +count(filters?) number
        +rm() void
    }
    class ExtraFilter {
        +column: SQLiteColumn
        +queryParam: string
    }
    BaseLogStore --> ExtraFilter

    class HookStore {
        +append(message HookInput) void
    }
    class CryptoStore {
        +append(message CryptoInput, data?) void
    }
    class FlutterStore {
        +append(event FlutterEvent) void
    }
    class XPCStore {
        +append(payload XPCEvent) void
    }
    class PrivacyStore {
        +append(message PrivacyInput) void
    }
    class NSURLStore {
        +attachmentsDir: string
        +upsert(event NSURLEvent) string?
        +getAttachment(requestId) object?
    }
    class HttpStore {
        +attachmentsDir: string
        +upsert(event HttpEvent) string?
        +getAttachment(requestId) object?
    }
    class HermesStore {
        +append(event, buf Buffer) void
        +getBlob(id) object?
        +rmOne(id) void
    }

    BaseLogStore <|-- HookStore
    BaseLogStore <|-- CryptoStore
    BaseLogStore <|-- FlutterStore
    BaseLogStore <|-- XPCStore
    BaseLogStore <|-- PrivacyStore
    BaseLogStore <|-- NSURLStore
    BaseLogStore <|-- HttpStore
    BaseLogStore <|-- HermesStore
```

Sources: [src/lib/store/base.ts:1-103]()

### `query(options, defaultLimit)`

[src/lib/store/base.ts:30-67]()

Executes a `SELECT` scoped to `(deviceId, identifier)`. Supports:

| Option | Type | Description |
|---|---|---|
| `limit` | `number` | Max rows returned; falls back to `defaultLimit` |
| `offset` | `number` | Row offset for pagination |
| `since` | `string` | ISO timestamp; filters `timestamp > since` for incremental fetch |
| `filters` | `Record<string, ...>` | Column-level equality filters declared via `extraFilters` |

Results are ordered by `id DESC` (newest first).

### `count(filters?)`

[src/lib/store/base.ts:69-91]()

Returns a total row count for the same scope, applying the same optional column filters. Used by API responses to return the `total` field alongside paginated results.

### `rm()`

[src/lib/store/base.ts:93-102]()

Deletes all rows for the `(deviceId, identifier)` scope. Called by the `DELETE` HTTP endpoints.

### Extra Filters

Stores declare filterable columns at construction time by passing an `ExtraFilter[]` array. For example, `HookStore` registers `hooks.category` under the query param `"category"`, and `XPCStore` registers `xpcLogs.protocol` under `"protocol"`. The `query` and `count` methods use these declarations to translate incoming filter maps into SQL `WHERE` conditions.

Sources: [src/lib/store/base.ts:17-28](), [src/lib/store/hooks.ts:15-20](), [src/lib/store/xpc.ts:16-21]()

---

## Specialized Stores

### HookStore

**File:** [src/lib/store/hooks.ts]()  
**Table:** `hooks` (schema export: `hooks`)

Stores generic hook events emitted from the iOS and Android hook systems. Filterable by `category`.

**Insert interface (`HookInput`):**

| Field | Type | Notes |
|---|---|---|
| `category` | `string` | e.g. `"network"`, `"crypto"`, `"flutter.channel"` |
| `symbol` | `string` | Hooked function or method name |
| `dir` | `string` | Direction, e.g. `"in"`, `"out"`, `"enter"`, `"leave"` |
| `line` | `string?` | Optional supplementary text |
| `extra` | `Record<string, unknown>?` | JSON-serialized metadata |

---

### CryptoStore

**File:** [src/lib/store/crypto.ts]()  
**Table:** `crypto`

Records cryptographic API intercepts. Unlike other stores, `append` accepts an optional binary `data` buffer (the plaintext or ciphertext), stored as a SQLite blob.

**Insert interface (`CryptoInput`):**

| Field | Type | Notes |
|---|---|---|
| `symbol` | `string` | e.g. `"CCCrypt"`, `"SecKeyEncrypt"` |
| `dir` | `string` | e.g. `"encrypt"`, `"decrypt"` |
| `line` | `string?` | |
| `extra` | `Record<string, unknown>?` | JSON-serialized |
| `backtrace` | `string[]?` | JSON-serialized array of addresses |

The HTTP response converts `data` to base64 before sending.

---

### XPCStore

**File:** [src/lib/store/xpc.ts]()  
**Table:** `xpc_logs`

Records XPC and NSXPC messages intercepted on iOS. Filterable by `protocol`.

**Insert interface (`XPCEvent`):**

| Field | Type | Notes |
|---|---|---|
| `event` | `"received" \| "sent"` | |
| `dir` | `"<" \| ">"` | |
| `name` | `string?` | Service name |
| `peer` | `number?` | PID of peer process |
| `message` | `object?` | Serialized XPC/NSXPC dict |
| `backtrace` | `string[]?` | |

The `protocol` column (`"xpc"` or `"nsxpc"`) is derived from `message.type` during `append`.

---

### FlutterStore

**File:** [src/lib/store/flutter.ts]()  
**Table:** `flutter`

Stores Flutter method channel events. Fields beyond `type`, `dir`, and `channel` are packed into the `data` JSON column.

**Input type:** `FlutterEvent` ([src/types.ts:18-25]())

| Field | Type |
|---|---|
| `type` | `"method" \| "event" \| "message"` |
| `dir` | `"native" \| "dart"` |
| `channel` | `string` |
| `method` | `string?` |
| `args` | `unknown?` |
| `result` | `unknown?` |

---

### JNIStore

**File:** `src/lib/store/jni.ts`  
**Table:** `jni`

Stores Android JNI call intercepts. Filterable by `method`.

**Insert interface (inferred from schema and test):**

| Field | Type |
|---|---|
| `subject` | `string` |
| `type` | `string` (e.g. `"call"`) |
| `method` | `string` |
| `callType` | `string` (e.g. `"JNIEnv"`) |
| `threadId` | `number` |
| `args` | `unknown[]?` |
| `ret` | `string?` |
| `backtrace` | `string[]?` |
| `library` | `string?` |

Sources: [src/lib/schema.ts:82-104](), [src/tests/app.test.ts:645-705]()

---

### PrivacyStore

**File:** [src/lib/store/privacy.ts]()  
**Table:** `privacy`

Stores privacy-sensitive API access events. Filterable by both `category` and `severity`.

**Insert interface (`PrivacyInput`):**

| Field | Type |
|---|---|
| `category` | `string` |
| `severity` | `string` |
| `symbol` | `string` |
| `dir` | `string` |
| `line` | `string?` |
| `extra` | `Record<string, unknown>?` |
| `backtrace` | `string[]?` |

Sources: [src/lib/store/privacy.ts:1-41](), [src/lib/schema.ts:151-173]()

---

### NSURLStore and HttpStore

**Files:** `src/lib/store/nsurl.ts`, `src/lib/store/http.ts`  
**Tables:** `nsurl_requests`, `http_requests`

These two stores use a different insert pattern: `upsert(event)` instead of `append()`. A single HTTP request/response lifecycle arrives as a sequence of events (`requestWillBeSent`, `responseReceived`, `dataReceived`, `loadingFinished`, etc.). The store merges these into a single row, keyed by `(deviceId, identifier, requestId)` with a `UNIQUE` index.

`upsert` returns a filesystem path if the event carries a body that should be saved as a file attachment. The caller (`src/relay.ts`) then writes the binary data to that path using a per-request `chainWrite` promise chain to serialize concurrent writes.

Both stores expose:

| Member | Description |
|---|---|
| `attachmentsDir` | Directory path for response body files |
| `upsert(event)` | Inserts or updates the row; returns attachment path or `null` |
| `getAttachment(requestId)` | Returns `{ path, mimeType }` or `null` |

The `data` column stores a JSON snapshot of accumulated request/response fields. The `attachment` column stores the relative path of the response body file.

`NSURLStore` supports HAR export via `toHAR()` from `src/lib/har.ts`, exposed at `GET /api/history/nsurl/:device/:identifier/har`. `HttpStore` provides the same endpoint at `/api/history/http/...`.

Sources: [src/lib/schema.ts:16-40](), [src/lib/schema.ts:175-199](), [src/relay.ts:98-191](), [src/routes/data.ts:284-459]()

---

### HermesStore

**File:** `src/lib/store/hermes.ts`  
**Table:** `hbc`

Stores captured Hermes bytecode bundles (React Native). Unlike other stores, each row holds a full binary blob (`data` column, buffer mode). Rows are deduplicated by SHA-256 hash via a `UNIQUE` index on `hash`.

**Key methods (beyond base):**

| Method | Description |
|---|---|
| `append(event, buf)` | Inserts a new bundle; `event` has `url`, `hash`, `size` |
| `getBlob(id)` | Returns `{ url, data }` for binary download |
| `rmOne(id)` | Deletes a single row by primary key |

Sources: [src/lib/schema.ts:132-149](), [src/routes/data.ts:462-535](), [src/relay.ts:213-220]()

---

## TapStore

**File:** `src/lib/store/taps.ts`  
**Pattern:** File-based JSON (not SQLite)

`TapStore` persists the set of active tap/hook rules for a session as a JSON file on disk. It is created via the `createTapStore(deviceId, identifier)` factory function. Unlike all other stores, it does not use the database.

**Methods:**

| Method | Description |
|---|---|
| `save(rules)` | Serializes and writes the rule array to a JSON file |
| `load()` | Reads and parses the file; returns `null` if absent |
| `clear()` | Deletes the file |

Sources: [src/routes/data.ts:537-554](), [src/tests/app.test.ts:809-856]()

---

## Session Lifecycle and Store Instantiation

When a session connects, `src/session.ts` instantiates all stores and bundles them into a `SessionStores` object ([src/types.ts:76-86]()), which is then passed to `setupRelay`.

```mermaid
sequenceDiagram
    participant Client as "GUI Client"
    participant WS as "Socket.IO /session"
    participant Session as "src/session.ts connect()"
    participant Relay as "src/relay.ts setup()"
    participant DB as "SQLite (db)"

    Client->>WS: "connect with params"
    WS->>Session: "connect(socket, params)"
    Session->>Session: "new NSURLStore, HookStore,\nCryptoStore, FlutterStore,\nJNIStore, XPCStore,\nHermesStore, PrivacyStore"
    Session->>Relay: "setup(socket, script, logger, stores)"
    Note over Relay: "script.message.connect()"
    Relay-->>DB: "stores.*.append() / upsert()\non each agent event"
```

Sources: [src/session.ts:203-214](), [src/relay.ts:32-278]()

---

## HTTP Route Integration

The routes in `src/routes/data.ts` construct store instances on demand (per request) and call `query`, `count`, or `rm` accordingly. The `createHistoryRoutes` factory ([src/routes/data.ts:38-104]()) generates a `GET` + `DELETE` pair for each store type that follows the standard pattern. Stores with different access patterns (NSURLStore, HttpStore, HermesStore) have their routes written explicitly.

**Standard route pattern:**

| Method | Path pattern | Action |
|---|---|---|
| `GET` | `/api/hooks/:device/:identifier` | `store.query(...)` + `store.count(...)` |
| `DELETE` | `/api/hooks/:device/:identifier` | `store.rm()` |

**Query parameters accepted by standard routes:**

| Param | Type | Effect |
|---|---|---|
| `limit` | `number` | Page size |
| `offset` | `number` | Page start |
| `since` | `string` | ISO timestamp lower bound |
| `category` | `string` | Filter (HookStore, PrivacyStore) |
| `severity` | `string` | Filter (PrivacyStore) |
| `protocol` | `string` | Filter (XPCStore) |
| `method` | `string` | Filter (JNIStore) |

Sources: [src/routes/data.ts:38-104](), [src/routes/data.ts:106-217]()

---

## Data Flow Summary

The diagram below maps the full path from an agent event to persistent storage and back to the HTTP client.

```mermaid
graph LR
    Agent["Frida Agent\n(fruity.js / droid.js)"]

    subgraph relay["src/relay.ts"]
        MsgHandler["script.message.connect()"]
    end

    subgraph stores["Store instances (SessionStores)"]
        HS["HookStore\n.append()"]
        CS["CryptoStore\n.append()"]
        NS["NSURLStore\n.upsert()"]
        XS["XPCStore\n.append()"]
        FS["FlutterStore\n.append()"]
        JS["JNIStore\n.append()"]
        PS["PrivacyStore\n.append()"]
        HES["HermesStore\n.append()"]
        HTS["HttpStore\n.upsert()"]
    end

    DB["SQLite\nhooks / crypto / nsurl_requests\nxpc_logs / flutter / jni\nprivacy / hbc / http_requests"]

    subgraph api["src/routes/data.ts"]
        GETroute["GET .query() + .count()"]
        DELroute["DELETE .rm()"]
        HARroute["GET /har -> toHAR()"]
        ATTroute["GET /attachment/:requestId"]
    end

    GUIClient["Web GUI\n(React SPA)"]

    Agent -->|"script.message"| MsgHandler
    MsgHandler --> HS & CS & NS & XS & FS & JS & PS & HES & HTS
    HS & CS & NS & XS & FS & JS & PS & HES & HTS --> DB
    DB --> GETroute & DELroute & HARroute & ATTroute
    GETroute & DELroute & HARroute & ATTroute --> GUIClient
```

Sources: [src/relay.ts:67-278](), [src/routes/data.ts:106-556](), [src/lib/store/base.ts:1-103]()

---

# Page: Web GUI

# Web GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/bun.lock](gui/bun.lock)
- [gui/package.json](gui/package.json)
- [gui/src/components/layout/Workspace.tsx](gui/src/components/layout/Workspace.tsx)
- [gui/src/context/SessionContext.ts](gui/src/context/SessionContext.ts)
- [gui/src/locales/cn/translation.json](gui/src/locales/cn/translation.json)
- [gui/src/locales/en/translation.json](gui/src/locales/en/translation.json)

</details>



## Purpose and Scope

The Web GUI (`gui/`) is the React SPA that provides Grapefruit's user-facing interface. It communicates with the backend server over HTTP REST and Socket.IO, renders a dockable multi-panel workspace, and dispatches typed RPC calls through to Frida agents running inside target processes.

This page covers the GUI's tech stack, build configuration, application routing, the workspace shell architecture, the `SessionContext` and `DockContext` React contexts, the full tab component registry, and the internationalization setup.

For feature-area detail, see:
- Workspace navigation, sidebar, status bar, and command palette: [5.1](#5.1)
- Device, app, and process selection flow: [5.2](#5.2)
- File explorer: [5.3](#5.3)
- Binary / module analysis: [5.4](#5.4)
- Class inspection: [5.5](#5.5)
- Network traffic monitoring: [5.6](#5.6)
- Runtime event monitoring: [5.7](#5.7)
- Data viewers and editors: [5.8](#5.8)
- Backend REST API: [4.1](#4.1)
- WebSocket and RPC layer: [4.2](#4.2)

---

## Tech Stack

The GUI is an independent Vite project. Its build script (`gui/package.json` `scripts.build`) runs `tsgo -b && vite build`, where `tsgo` is the `@typescript/native-preview` native compiler and `vite` is the rolldown-based bundler (`rolldown-vite`).

| Package | Version | Role |
|---------|---------|------|
| `react` | 19 | UI framework |
| `vite` (rolldown-vite) | 7.x | Build tool and dev server |
| `@typescript/native-preview` (`tsgo`) | 7.0-dev | TypeScript type checking and compilation |
| `tailwindcss` | 4 | Utility-first CSS |
| `dockview` | 4.11 | Dockable, draggable panel manager |
| `react-resizable-panels` | 4 | Resizable outer panel layout |
| `@tanstack/react-query` | 5 | Server-state fetching and caching |
| `socket.io-client` | 4.8 | Real-time events and RPC transport |
| `@monaco-editor/react` | 4.7 | Code editor widget (REPL, text editor) |
| `react-router` | 7 | Client-side routing |
| `i18next` + `react-i18next` | 25 + 16 | Internationalization |
| `@xterm/xterm` | 6 | Terminal emulator (agent log panel) |
| `@tanstack/react-virtual` + `react-window` | 3 + 2 | Virtualized list rendering |
| `@tanstack/react-table` | 8 | Headless table component |
| `cmdk` | 1.1 | Command palette |
| `sonner` | 2 | Toast notifications |
| `lucide-react` | 0.552 | Icon library |
| `leaflet` | 1.9 | Maps (geolocation simulation panel) |
| `magika` | 1.0 | ML-based file type detection |
| `@frida/react-use-r2` | 2.0 | radare2 integration hook |

Sources: [gui/package.json:1-66]()

---

## Application Routes

The top-level router in `gui/src/App.tsx` defines four routes:

| Path | Component | Purpose |
|------|-----------|---------|
| `/` | `WelcomePage` | Device list landing page |
| `/list/:udid/apps` | `AppsView` | App list for a selected device |
| `/list/:udid/processes` | `ProcessesView` | Running process list for a device |
| `/workspace/:platform/:device/:mode/:target` | `Workspace` | Full analysis workspace |

In the workspace route, `:platform` is `fruity` (iOS) or `droid` (Android); `:mode` is `app` or `daemon`; `:target` is a bundle ID (app mode) or a PID string (daemon mode).

---

## Workspace Shell

`Workspace` in `gui/src/components/layout/Workspace.tsx` is the root component of the analysis interface. It wraps two providers and then renders `WorkspaceContent`.

### Component Hierarchy

**Diagram: Workspace Shell — Component and Provider Hierarchy**

```mermaid
graph TD
    Workspace["Workspace\nlayout/Workspace.tsx"] --> SessionProvider["SessionProvider\nproviders/SessionProvider"]
    SessionProvider --> R2Provider["R2Provider\nproviders/R2Provider"]
    R2Provider --> WorkspaceContent["WorkspaceContent\n(internal component)"]
    WorkspaceContent --> DockCtx["DockContext.Provider\nvalue: openSingletonPanel, openFilePanel, resetLayout"]
    DockCtx --> HGroup["ResizablePanelGroup\norientation=horizontal\nautoSaveId=workspace-left-split"]
    HGroup --> LeftPanel["ResizablePanel 20%\nLeftPanelView"]
    HGroup --> VGroup["ResizablePanelGroup\norientation=vertical\nautoSaveId=workspace-bottom-split"]
    VGroup --> DockPanel["ResizablePanel id=dock\nDockviewReact\ntheme=dockview-theme-app"]
    VGroup --> BottomPanel["ResizablePanel id=bottom\nBottomPanelView\n(collapsible)"]
    WorkspaceContent --> StatusBar["StatusBar"]
    WorkspaceContent --> CommandPalette["CommandPalette\ntriggered by Ctrl+K / Cmd+K"]
```

Sources: [gui/src/components/layout/Workspace.tsx:77-317]()

### DockviewReact Configuration

A custom theme constant `themeApp` (`{ name: 'app', className: 'dockview-theme-app' }`) is passed to `DockviewReact`. The `components` map registers all panel types by string key; `tabComponents` registers `noClose: NoCloseTabHeader` for panels that should not display a close button (e.g., the `home` tab).

Sources: [gui/src/components/layout/Workspace.tsx:72-75](), [gui/src/components/layout/Workspace.tsx:156-203]()

### Layout Persistence

The dockview layout is saved and restored from `localStorage`. The persistence key is:

```
workspace-dockview-layout:{device}:{mode}:{target}
```

where `{target}` is the bundle ID or PID. The serialized object contains `{ device, mode, target, layout }` where `layout` is the output of `dockApi.toJSON()`. On `DockviewReadyEvent`, if a saved layout exists it is restored via `dockApi.fromJSON(layout)`, otherwise `createDefaultLayout` adds a single non-closeable `home` tab.

The bottom panel collapsed/expanded state is stored separately under `workspace-bottom-panel-visible`.

Sources: [gui/src/components/layout/Workspace.tsx:114-237]()

---

## React Contexts

### SessionContext

`SessionContext` (`gui/src/context/SessionContext.ts`) holds the active session state and is the primary shared data source for all tab components. It is populated by `SessionProvider` and consumed via `useSession()`.

**Diagram: SessionContext — Fields and Types**

```mermaid
graph LR
    useSession["useSession()\ncontext/SessionContext.ts"] --> platform["platform: PlatformType\n'fruity' | 'droid'"]
    useSession --> mode["mode: ModeType\n'app' | 'daemon'"]
    useSession --> device["device: string (UDID)"]
    useSession --> bundle["bundle: string\n(bundle ID / package name)"]
    useSession --> pid["pid: number"]
    useSession --> identifier["identifier: string\n(used for /api/* calls)"]
    useSession --> fruity["fruity: AsyncFruityRPC\n(iOS RPC proxy)"]
    useSession --> droid["droid: AsyncDroidRPC\n(Android RPC proxy)"]
    useSession --> status["status: StatusType\n'connecting' | 'ready' | 'disconnected'"]
    useSession --> socket["socket: Socket\n<SessionClientEvents, SessionServerEvents>"]
    useSession --> fridaMajor["fridaMajor: number\n(16 or 17, defaults to 17)"]
```

`Platform`, `Mode`, and `Status` are exported as `const` objects (typed union strings, not enums). Tab components that need platform-specific RPC calls branch on `platform` and use either `fruity` or `droid`. Calling `fruity` when connected to an Android target (or vice versa) will throw.

Sources: [gui/src/context/SessionContext.ts:1-69]()

### DockContext

`DockContext` (`gui/src/context/DockContext.ts`) exposes panel management actions to any component in the workspace tree. The context value is built by `useDockActions(dockApi)` in `WorkspaceContent` and includes:

| Action | Signature | Effect |
|--------|-----------|--------|
| `openSingletonPanel` | `(id, component, params?)` | Opens a panel or focuses it if already open |
| `openFilePanel` | `(path, component, params?)` | Opens a file-keyed panel (one per unique path) |
| `resetLayout` | `()` | Removes localStorage layout key, closes all panels, recreates default layout |
| `api` | `DockviewApi \| null` | Direct access to the dockview API |

Sources: [gui/src/components/layout/Workspace.tsx:113-154]()

---

## Tab Component Registry

All panel components are registered in the `components` object inside `WorkspaceContent` and passed to `DockviewReact`. The string key matches the `component` field used in `dockApi.addPanel(...)` calls.

**Diagram: Tab Registry by Feature Category**

```mermaid
graph TD
    registry["components map\nWorkspace.tsx:156-199"] --> generalGroup["General"]
    registry --> fileGroup["Files and Data"]
    registry --> binaryGroup["Binary Analysis"]
    registry --> classGroup["Class Inspection"]
    registry --> networkGroup["Network and IPC"]
    registry --> runtimeGroup["Runtime Monitoring"]
    registry --> previewGroup["File Preview and Editors"]
    registry --> memoryGroup["Memory"]

    generalGroup --> home["home → HomeTab"]

    fileGroup --> finder["finder → FinderTab"]
    fileGroup --> keychain["keychain → FruityKeychainTab"]
    fileGroup --> binaryCookie["binaryCookie → FruityBinaryCookieTab"]
    fileGroup --> userdefaults["userdefaults → FruityUserDefaultsTab"]
    fileGroup --> sqliteEditor["sqliteEditor → SQLiteEditorTab"]
    fileGroup --> keystore["keystore → DroidKeystoreTab"]
    fileGroup --> droidProviders["droidProviders → DroidProvidersTab"]

    binaryGroup --> moduleImports["moduleImports → ModuleImportsTab"]
    binaryGroup --> moduleSections["moduleSections → ModuleSectionsTab"]
    binaryGroup --> moduleClasses["moduleClasses → ModuleClassesTab"]
    binaryGroup --> moduleSymbols["moduleSymbols → ModuleSymbolsTab"]
    binaryGroup --> moduleExported["moduleExported → ModuleExportedTab"]
    binaryGroup --> disassembly["disassembly → FruityDisassemblyTab"]

    classGroup --> classDetail["classDetail → FruityClassDetailTab"]
    classGroup --> classDump["classDump → FruityClassDumpTab"]
    classGroup --> javaClassDetail["javaClassDetail → DroidClassDetailTab"]

    networkGroup --> nsurl["nsurl → FruityNSURLTab"]
    networkGroup --> droidHttp["droidHttp → DroidHttpTab"]
    networkGroup --> xpc["xpc → FruityXPCTab"]
    networkGroup --> jni["jni → JNITab"]
    networkGroup --> flutterChannels["flutterChannels → FlutterMethodChannelsTab"]

    runtimeGroup --> privacy["privacy → PrivacyTab"]
    runtimeGroup --> xcprivacy["xcprivacy → XCPrivacyTab"]
    runtimeGroup --> reactNative["reactNative → ReactNativeTab"]
    runtimeGroup --> uiDump["uiDump → FruityUIDumpTab"]
    runtimeGroup --> webview["webview → FruityWebViewTab"]
    runtimeGroup --> jsc["jsc → FruityJSCTab"]

    previewGroup --> hexPreview["hexPreview → HexPreviewTab"]
    previewGroup --> textEditor["textEditor → TextEditorTab"]
    previewGroup --> imagePreview["imagePreview → ImagePreviewTab"]
    previewGroup --> fontPreview["fontPreview → FontPreviewTab"]
    previewGroup --> plistPreview["plistPreview → FruityPlistPreviewTab"]

    memoryGroup --> memory["memory → MemoryPreviewTab"]
    memoryGroup --> memoryScan["memoryScan → MemoryScanTab"]
```

Sources: [gui/src/components/layout/Workspace.tsx:156-203]()

**Platform availability per tab:**

| Component Key | Component File | Platform |
|--------------|----------------|---------|
| `home` | `HomeTab` | Both |
| `finder` | `FinderTab` | Both |
| `handles` | `FruityHandlesTab` | iOS |
| `infoPlist` | `FruityInfoPlistTab` | iOS |
| `infoPlistInsights` | `FruityInfoPlistInsightsTab` | iOS |
| `entitlements` | `FruityEntitlementsTab` | iOS |
| `moduleImports` / `moduleDetail` | `ModuleImportsTab` | Both |
| `moduleSections` | `ModuleSectionsTab` | Both |
| `moduleClasses` | `ModuleClassesTab` | Both |
| `moduleSymbols` | `ModuleSymbolsTab` | Both |
| `moduleExported` | `ModuleExportedTab` | Both |
| `classDetail` | `FruityClassDetailTab` | iOS |
| `classDump` | `FruityClassDumpTab` | iOS |
| `javaClassDetail` | `DroidClassDetailTab` | Android |
| `imagePreview` | `ImagePreviewTab` | Both |
| `hexPreview` | `HexPreviewTab` | Both |
| `textEditor` | `TextEditorTab` | Both |
| `plistPreview` | `FruityPlistPreviewTab` | iOS |
| `sqliteEditor` | `SQLiteEditorTab` | Both |
| `fontPreview` | `FontPreviewTab` | Both |
| `binaryCookie` | `FruityBinaryCookieTab` | iOS |
| `keychain` | `FruityKeychainTab` | iOS |
| `uiDump` | `FruityUIDumpTab` | iOS |
| `memory` | `MemoryPreviewTab` | Both |
| `memoryScan` | `MemoryScanTab` | Both |
| `webview` | `FruityWebViewTab` | iOS |
| `jsc` | `FruityJSCTab` | iOS |
| `userdefaults` | `FruityUserDefaultsTab` | iOS |
| `disassembly` | `FruityDisassemblyTab` | Both |
| `nsurl` | `FruityNSURLTab` | iOS |
| `flutterChannels` | `FlutterMethodChannelsTab` | Both |
| `jni` | `JNITab` | Android |
| `droidHandles` | `DroidHandlesTab` | Android |
| `keystore` | `DroidKeystoreTab` | Android |
| `droidManifest` | `DroidManifestTab` | Android |
| `droidProviders` | `DroidProvidersTab` | Android |
| `xpc` | `FruityXPCTab` | iOS |
| `reactNative` | `ReactNativeTab` | Both |
| `privacy` | `PrivacyTab` | Android |
| `xcprivacy` | `XCPrivacyTab` | iOS |
| `droidHttp` | `DroidHttpTab` | Android |

Sources: [gui/src/components/layout/Workspace.tsx:156-203]()

---

## Internationalization

The GUI ships two locales:

| Locale | File | Language |
|--------|------|---------|
| `en` | `gui/src/locales/en/translation.json` | English |
| `cn` | `gui/src/locales/cn/translation.json` | Simplified Chinese |

Both files contain the same ~530 keys covering all UI strings: panel titles, error messages, field labels, confirmation dialogs, and feature descriptions. The `t()` function from `i18next` is used throughout components for all user-visible text. The `i` in the language selector in the translation files uses emoji flags: `🇬🇧 English` and `🇨🇳 简体中文`.

Example keys covering the core workspace elements include `"home"`, `"reset_layout"`, `"command_palette"`, `"session_menu"`, `"kill_process"`, `"detach"`, and `"reload"`. Hook-specific keys (e.g., `"hook_sqlite"`, `"hook_pasteboard"`, `"hook_biometric"`) and Android manifest analysis keys (e.g., `"manifest_debuggable_on_title"`, `"manifest_cleartext_title"`) are also present in both locales.

Sources: [gui/src/locales/en/translation.json:1-530](), [gui/src/locales/cn/translation.json:1-522]()

---

# Page: Workspace & Navigation

# Workspace & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/fruity/hooks/privacy/misc.ts](agent/src/fruity/hooks/privacy/misc.ts)
- [gui/src/components/layout/CommandPalette.tsx](gui/src/components/layout/CommandPalette.tsx)
- [gui/src/components/layout/LeftPanelView.tsx](gui/src/components/layout/LeftPanelView.tsx)
- [gui/src/components/layout/StatusBar.tsx](gui/src/components/layout/StatusBar.tsx)
- [gui/src/components/layout/Workspace.tsx](gui/src/components/layout/Workspace.tsx)
- [gui/src/components/tabs/HomeTab.tsx](gui/src/components/tabs/HomeTab.tsx)
- [gui/src/components/tabs/PrivacyTab.tsx](gui/src/components/tabs/PrivacyTab.tsx)
- [gui/src/components/tabs/XCPrivacyTab.tsx](gui/src/components/tabs/XCPrivacyTab.tsx)
- [gui/src/components/ui/command.tsx](gui/src/components/ui/command.tsx)
- [gui/src/context/DockContext.ts](gui/src/context/DockContext.ts)
- [gui/src/context/SessionContext.ts](gui/src/context/SessionContext.ts)
- [gui/src/lib/features.ts](gui/src/lib/features.ts)
- [gui/src/locales/cn/translation.json](gui/src/locales/cn/translation.json)
- [gui/src/locales/en/translation.json](gui/src/locales/en/translation.json)

</details>



This page covers the **Workspace shell** — the persistent UI container rendered after a target process is selected. It documents the layout structure, the `SessionContext` and `DockContext` React contexts, the sidebar navigation model, the `StatusBar`, and the `CommandPalette`, including how available features are filtered by platform and mode.

For how a device and target are selected *before* entering the workspace, see [Device & App Selection](#5.2). For individual analysis tab implementations (FinderTab, ModulesPanel, etc.) see sections [5.3](#5.3) through [5.8](#5.8).

---

## Component Hierarchy

The `Workspace` export in `gui/src/components/layout/Workspace.tsx` is the top-level component mounted at the `/workspace/:platform/:device/:mode/:target` route. It wraps three providers before rendering any UI:

**Workspace mount order diagram**

```mermaid
graph TD
  WS["Workspace()"]
  SP["SessionProvider"]
  R2["R2Provider"]
  WC["WorkspaceContent()"]
  DC["DockContext.Provider"]

  WS --> SP --> R2 --> WC --> DC

  WC --> RPG["ResizablePanelGroup (horizontal)"]
  RPG --> LP["ResizablePanel: LeftPanelView"]
  RPG --> RP["ResizablePanel (right)"]
  RP --> RPGV["ResizablePanelGroup (vertical)"]
  RPGV --> DV["ResizablePanel: DockviewReact"]
  RPGV --> BP["ResizablePanel: BottomPanelView"]
  WC --> SB["StatusBar"]
  WC --> CP["CommandPalette (modal)"]
```

Sources: [gui/src/components/layout/Workspace.tsx:1-317]()

The left panel has a fixed minimum width of 15% (`minSize="15%"`, default 20%) and is separated from the right area by a `ResizableHandle`. The bottom panel is collapsible (collapses to `0`); its visibility state is persisted to `localStorage` under the key `workspace-bottom-panel-visible`.

---

## SessionContext

`SessionContext` (defined in `gui/src/context/SessionContext.ts`) is the primary session state. It is populated by `SessionProvider` and consumed throughout the workspace via the `useSession()` hook.

| Field | Type | Description |
|---|---|---|
| `platform` | `"fruity" \| "droid" \| undefined` | Target platform |
| `mode` | `"app" \| "daemon" \| undefined` | How the target was attached |
| `device` | `string \| undefined` | Device UDID |
| `bundle` | `string \| undefined` | Bundle ID (app mode only) |
| `pid` | `number \| undefined` | Process ID (daemon mode only) |
| `identifier` | `string \| undefined` | Identifier for history/log API calls |
| `fruity` | `AsyncFruityRPC \| null` | iOS RPC handle (null if Android) |
| `droid` | `AsyncDroidRPC \| null` | Android RPC handle (null if iOS) |
| `status` | `"connecting" \| "ready" \| "disconnected"` | Connection state |
| `socket` | `Socket<SessionClientEvents, SessionServerEvents> \| null` | Raw Socket.IO socket |
| `fridaMajor` | `number` | Frida major version (16 or 17, defaults to 17) |

The `Status`, `Platform`, and `Mode` constant objects (e.g. `Status.Ready`, `Platform.Fruity`) are exported alongside the types for use in conditionals throughout tab components.

Sources: [gui/src/context/SessionContext.ts:1-68]()

---

## DockContext

`DockContext` (defined in `gui/src/context/DockContext.ts`) wraps `DockviewApi` and exposes three operations to tab components and the sidebar via `useDock()`.

**DockContext API diagram**

```mermaid
graph LR
  useDock["useDock()"] --> ctx["DockContext"]
  ctx --> api["api: DockviewApi | null"]
  ctx --> osp["openSingletonPanel(options)"]
  ctx --> ofp["openFilePanel(options)"]
  ctx --> rl["resetLayout()"]

  osp --> check1{"panel exists?"}
  check1 -->|yes| upd["updateParameters() + setActive()"]
  check1 -->|no| add1["api.addPanel(options)"]

  ofp --> check2{"panel exists?"}
  check2 -->|yes| focus["setActive()"]
  check2 -->|no| add2["api.addPanel(options)"]

  rl --> clear["close all panels"]
  clear --> def["createDefaultLayout(dockApi)"]
```

Sources: [gui/src/context/DockContext.ts:1-70]()

The key behavioral distinction between the two open methods:
- `openSingletonPanel` — calls `existingPanel.api.updateParameters(options.params)` before focusing if the panel already exists. Used for analysis panels (Finder, Keychain, etc.) where refreshing state on re-open is expected.
- `openFilePanel` — only focuses on existing panels without updating parameters. Used for file viewer tabs (HexPreview, TextEditor, etc.) where the file content should not change on re-navigation.

The `useDockActions(api)` hook in `DockContext.ts` implements both functions as memoized `useCallback` wrappers. This hook is called once in `WorkspaceContent` and the result is spread into the `DockContext.Provider` value.

The `DockContext` is instantiated in `WorkspaceContent` [gui/src/components/layout/Workspace.tsx:146-154]() and the `DockviewApi` reference is captured via the `onReady` callback from `DockviewReact`.

### Layout Persistence

On `DockviewReadyEvent`, the workspace tries to restore a saved layout from `localStorage`. The key is:

```
workspace-dockview-layout:${device}:${mode}:${target}
```

where `target` is `bundle` (app mode) or `pid` (daemon mode). On every `onDidLayoutChange` event, the serialized layout (`event.api.toJSON()`) is written back to this key. On `resetLayout()`, the key is deleted and `createDefaultLayout()` re-creates just the Home tab.

The default layout is a single panel:

```
{ id: "home_tab", component: "home", tabComponent: "noClose", title: t("home") }
```

Sources: [gui/src/components/layout/Workspace.tsx:115-247]()

---

## Registered Panel Components

`WorkspaceContent` registers all tab implementations in a `components` map that `DockviewReact` uses to render panels by component name:

| Component Key | Implementation |
|---|---|
| `home` | `HomeTab` |
| `finder` | `FinderTab` |
| `handles` | `FruityHandlesTab` |
| `infoPlist` | `FruityInfoPlistTab` |
| `entitlements` | `FruityEntitlementsTab` |
| `moduleImports` / `moduleSections` / `moduleClasses` / `moduleSymbols` / `moduleExported` | Module view tabs |
| `classDetail` | `FruityClassDetailTab` |
| `classDump` | `FruityClassDumpTab` |
| `javaClassDetail` | `DroidClassDetailTab` |
| `imagePreview` / `hexPreview` / `textEditor` / `plistPreview` / `fontPreview` | File preview tabs |
| `sqliteEditor` | `SQLiteEditorTab` |
| `binaryCookie` / `keychain` / `userdefaults` | iOS data tabs |
| `uiDump` / `webview` / `jsc` | iOS UI/runtime tabs |
| `memory` / `memoryScan` / `disassembly` | Memory tabs |
| `nsurl` | `FruityNSURLTab` |
| `xpc` | `FruityXPCTab` |
| `flutterChannels` | `FlutterMethodChannelsTab` |
| `jni` | `JNITab` |
| `droidHandles` / `keystore` / `droidManifest` / `droidProviders` | Android data tabs |
| `droidHttp` | `DroidHttpTab` |
| `reactNative` | `ReactNativeTab` |
| `privacy` / `xcprivacy` | Privacy tabs |

A second map `tabComponents` registers `noClose: NoCloseTabHeader`, used for the Home tab to prevent it from being closed.

Sources: [gui/src/components/layout/Workspace.tsx:156-203]()

---

## LeftPanelView & Route Navigation

`LeftPanelView` (`gui/src/components/layout/LeftPanelView.tsx`) renders a 64px-wide icon rail on the left side of the screen. Navigation items are dynamically determined by calling `getRouteFeatures(platform, mode)` with the current session values.

**LeftPanelView structure diagram**

```mermaid
graph TD
  LPV["LeftPanelView()"]
  sidebar["w-16 sidebar column"]
  logo["Logo → Link /list/${device}/apps"]
  navitems["NavItem list (from getRouteFeatures)"]
  outlet["&lt;Outlet /&gt; (route content)"]
  settings["LanguageSelector + DarkmodeToggle"]

  LPV --> sidebar
  LPV --> outlet
  sidebar --> logo
  sidebar --> navitems
  sidebar --> settings

  navitems --> ni["NavItem: NavLink to basePath/route"]
```

Each `NavItem` links to `${basePath}/${feature.route}` where:

```
basePath = /workspace/${platform}/${device}/${mode}/${target}
```

`target` is `bundle` when `mode === "app"`, or `pid` when `mode === "daemon"`.

Active routes are highlighted with `border-l-2 border-primary` via React Router's `NavLink` `isActive` prop.

Sources: [gui/src/components/layout/LeftPanelView.tsx:1-130]()

---

## Feature System: PanelFeature and RouteFeature

`gui/src/lib/features.ts` defines all navigable and openable features for the workspace. Two interfaces define the two kinds of features:

- `RouteFeature` — navigates within the nested React Router, displayed in the left sidebar icon rail.
- `PanelFeature` — opens a `DockviewReact` panel, displayed as launcher cards in `HomeTab` and searchable in `CommandPalette`.

Features are indexed by a composite key `FeatureKey = "${PlatformType}:${ModeType}"`. Two lookup functions are exported:

- `getRouteFeatures(platform, mode)` — returns `RouteFeature[]`
- `getPanelFeatures(platform, mode)` — returns `PanelFeature[]`

**Feature availability by platform/mode**

| Feature Key | Route Features | Panel Features |
|---|---|---|
| `fruity:app` | general, modules, classes, urls, extensions, hooks, device, geolocation, threads | finder, lsof, Info.plist, plist insights, cookies, userdefaults, entitlements, keychain, UI dump, webview, JSContext, memory scan, NSURL, flutter, XPC, React Native, privacy |
| `fruity:daemon` | modules, classes, hooks, device, threads | finder, lsof, memory scan, NSURL, XPC, privacy |
| `droid:app` | general, components, classes, urls, hooks, modules, device, threads | finder, lsof, AndroidManifest.xml, keystore, content providers, JNI trace, flutter, React Native, privacy, HTTP |
| `droid:daemon` | modules, classes, threads | finder, lsof, memory scan, JNI trace |

Each `PanelFeature` carries an `id`, `component` (component map key), `icon`, `label`, `desc`, and optional `params`. When `openSingletonPanel` is called from `HomeTab` or `CommandPalette`, the `params` dict is passed directly as panel parameters.

Sources: [gui/src/lib/features.ts:1-298]()

**Feature to code entity mapping**

```mermaid
graph LR
  subgraph "RouteFeature (sidebar)"
    rf1["general → route: general"]
    rf2["modules → route: modules"]
    rf3["classes → route: classes"]
  end

  subgraph "PanelFeature (launcher / palette)"
    pf1["finder_tab → component: finder → FinderTab"]
    pf2["nsurl_tab → component: nsurl → FruityNSURLTab"]
    pf3["xpc_tab → component: xpc → FruityXPCTab"]
    pf4["jni_trace_tab → component: jni → JNITab"]
    pf5["memory_scan_tab → component: memoryScan → MemoryScanTab"]
    pf6["keychain_tab → component: keychain → FruityKeychainTab"]
  end

  subgraph "DockviewReact components map"
    c1["finder → FinderTab"]
    c2["nsurl → FruityNSURLTab"]
    c3["xpc → FruityXPCTab"]
    c4["jni → JNITab"]
    c5["memoryScan → MemoryScanTab"]
    c6["keychain → FruityKeychainTab"]
  end

  pf1 --> c1
  pf2 --> c2
  pf3 --> c3
  pf4 --> c4
  pf5 --> c5
  pf6 --> c6
```

Sources: [gui/src/lib/features.ts:114-282](), [gui/src/components/layout/Workspace.tsx:156-199]()

---

## HomeTab

`HomeTab` (`gui/src/components/tabs/HomeTab.tsx`) is the default panel. It calls `getPanelFeatures(platform, mode)` to get the feature list and renders each as a `LauncherItem` button. Clicking a `LauncherItem` calls `openSingletonPanel` via `useDock()` with the panel's `id`, `component`, `title`, and `params`.

This is the primary entry point for opening analysis panels; the same operations are also reachable from `CommandPalette`.

Sources: [gui/src/components/tabs/HomeTab.tsx:1-58]()

---

## StatusBar

`StatusBar` (`gui/src/components/layout/StatusBar.tsx`) is a fixed footer rendered below the workspace. It is color-coded by connection status:

| Status | Color class | Icon |
|---|---|---|
| `ready` | `bg-green-600` | Filled circle |
| `disconnected` | `bg-orange-500` | Alert circle |
| `connecting` | `bg-muted` | Spinning loader |

**Session controls dropdown** (triggered by clicking the status indicator):

| Action | Behavior |
|---|---|
| Reload Page | `window.location.reload()` |
| Kill Process | `POST /api/device/${device}/kill/${pid}` → navigate to `/list/${device}/apps` |
| Detach | Navigate to `/list/${device}/apps` without killing |

**Right-side controls:**

| Control | Action |
|---|---|
| `⌘K` button | Opens `CommandPalette` |
| Reset Workspace | Calls `onResetLayout` → `resetLayout()` from `DockContext` |
| Panel toggle | Shows/hides `BottomPanelView` |

Kill Process is disabled when `status !== Status.Ready`. Detach is always available.

Sources: [gui/src/components/layout/StatusBar.tsx:1-175]()

---

## CommandPalette

`CommandPalette` (`gui/src/components/layout/CommandPalette.tsx`) is a modal dialog built with the `cmdk` library (via `@/components/ui/command`). It is toggled by `Ctrl+K` / `⌘K`, which is registered as a global `keydown` listener in `WorkspaceContent`.

**Command palette structure**

```mermaid
graph TD
  CP["CommandPalette"]
  CD["CommandDialog (modal)"]
  CI["CommandInput (search)"]
  CL["CommandList"]

  CG1["CommandGroup: Navigation (getRouteFeatures)"]
  CG2["CommandGroup: Tools (getPanelFeatures)"]
  CG3["CommandGroup: Actions"]

  A1["navigate(basePath/route)"]
  A2["openSingletonPanel(...)"]
  A3["setTheme / resetLayout"]

  CP --> CD --> CI
  CD --> CL
  CL --> CG1 --> A1
  CL --> CG2 --> A2
  CL --> CG3 --> A3
```

- Navigation items call `navigate(basePath + "/" + r.route)` and close the dialog.
- Tools items call `openSingletonPanel({ id, component, title, params })` from `useDock()`.
- Action items: toggle dark/light theme, reset dock layout.

The search input fuzzy-filters all items in all groups simultaneously via cmdk's built-in filtering.

Sources: [gui/src/components/layout/CommandPalette.tsx:1-119]()

---

## Data Flow Summary

The following diagram ties together the data flow from session state to panel rendering:

```mermaid
graph TD
  URL["/workspace/fruity/udid/app/com.example"]
  URL --> SP["SessionProvider\n(populates SessionContext)"]

  SP --> SC["SessionContext\nplatform, mode, device, bundle, pid\nfruity (AsyncFruityRPC)\nstatus, socket"]

  SC --> LPV["LeftPanelView\ngetRouteFeatures(platform, mode)"]
  SC --> HT["HomeTab\ngetPanelFeatures(platform, mode)"]
  SC --> SB["StatusBar\nstatus, device, pid"]
  SC --> CPAL["CommandPalette\ngetRouteFeatures + getPanelFeatures"]

  LPV -->|"NavLink"| RouterOutlet["React Router Outlet\n(general, modules, classes, ...)"]

  HT -->|"openSingletonPanel()"| DCX["DockContext\nopenSingletonPanel\nopenFilePanel\nresetLayout"]

  CPAL -->|"navigate or openSingletonPanel"| DCX

  DCX --> DVR["DockviewReact\ncomponents map\n→ renders tab"]
```

Sources: [gui/src/components/layout/Workspace.tsx:77-317](), [gui/src/context/SessionContext.ts:35-68](), [gui/src/context/DockContext.ts:34-69](), [gui/src/lib/features.ts:284-298]()

---

# Page: Device & App Selection

# Device & App Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/common/threads.ts](agent/src/common/threads.ts)
- [agent/src/droid/router.ts](agent/src/droid/router.ts)
- [agent/src/fruity/router.ts](agent/src/fruity/router.ts)
- [drizzle.config.ts](drizzle.config.ts)
- [gui/src/App.tsx](gui/src/App.tsx)
- [gui/src/components/panels/ThreadsPanel.tsx](gui/src/components/panels/ThreadsPanel.tsx)
- [gui/src/types/device.d.ts](gui/src/types/device.d.ts)
- [src/app.ts](src/app.ts)
- [src/lib/serializer.ts](src/lib/serializer.ts)

</details>



This page documents the pre-workspace flow: how the GUI discovers connected devices, enumerates apps and running processes, and constructs the URL that launches the `Workspace`. For details on what happens *after* a target is selected, see [Workspace & Navigation](#5.1). For the backend endpoints that supply device and app data, see [HTTP API](#4.1).

---

## Overview

Before any analysis begins, the user must navigate three steps:

1. **Device List** — the `WelcomePage` fetches and displays all Frida-visible devices.
2. **App or Process selection** — `AppsView` or `ProcessesView` lists the targets on the chosen device.
3. **Workspace launch** — selecting a target navigates to `/workspace/:platform/:device/:mode/:target`, handing control to the `Workspace` component.

---

## Route Structure

The relevant routes are declared in [gui/src/App.tsx:70-83]().

**Route tree for the pre-workspace flow:**

```mermaid
graph TD
    root["/ (WelcomePage)"]
    default["index → DefaultMessage"]
    apps["list/:udid/apps → AppsView"]
    procs["list/:udid/processes → ProcessesView"]
    workspace["/workspace/:platform/:device/:mode/:target → Workspace"]

    root --> default
    root --> apps
    root --> procs
    apps -->|"select app"| workspace
    procs -->|"select process"| workspace
```

Sources: [gui/src/App.tsx:70-83]()

---

## WelcomePage

`WelcomePage` is the shell component that wraps the device-selection sidebar. It renders as the parent route at `/` and contains `DefaultMessage`, `AppsView`, and `ProcessesView` as nested child routes.

The device list is populated by calling the backend endpoint `GET /api/devices` (documented in [HTTP API](#4.1)). Each entry in the list is a `SerializedDevice`, whose shape is defined in [src/lib/serializer.ts:3-8]():

| Field | Type | Description |
|---|---|---|
| `id` | `string` | Device UDID — used as the `:udid` route parameter |
| `name` | `string` | Human-readable device name |
| `type` | `"usb" \| "local" \| "remote"` | Connection type |
| `removable` | `boolean` | `true` for user-removable remote devices |

Clicking a device navigates to `list/:udid/apps` or `list/:udid/processes` depending on whether the user wants to attach to a full app bundle or a raw process.

Sources: [gui/src/App.tsx:71-78](), [src/lib/serializer.ts:3-27]()

---

## AppsView

`AppsView` renders at `list/:udid/apps`. It fetches installed applications by calling `GET /api/device/:udid/apps`. The response is a list of `SerializedApp` objects:

| Field | Type | Description |
|---|---|---|
| `name` | `string` | Display name of the application |
| `identifier` | `string` | Bundle ID (e.g. `com.example.app`) — used as `:target` |
| `pid` | `number` | Currently running PID, or `0` if not running |

When the user selects an app, the GUI navigates to the workspace route. The mode is `spawn` if the app is not running, or `attach` if `pid > 0`.

Sources: [gui/src/App.tsx:75](), [src/lib/serializer.ts:10-15]()

---

## ProcessesView

`ProcessesView` renders at `list/:udid/processes`. It fetches the live process list by calling `GET /api/device/:udid/processes`. The response is a list of `SerializedProcess` objects:

| Field | Type | Description |
|---|---|---|
| `name` | `string` | Process name |
| `pid` | `number` | Process ID — used as `:target` when attaching |
| `path` | `string?` | Executable path |
| `user` | `string?` | Owning user |
| `ppid` | `number?` | Parent process ID |
| `started` | `string?` | Start timestamp |

Selecting a process always uses `attach` mode since the process is already running.

Sources: [gui/src/App.tsx:77](), [src/lib/serializer.ts:17-37]()

---

## DeviceInfo Type

After a device is selected, the GUI may also fetch extended device metadata via `GET /api/device/:udid/info`. This response is typed as `DeviceInfo`, defined in [gui/src/types/device.d.ts:1-16]():

```
DeviceInfo {
  arch: string           // e.g. "arm64"
  udid: string           // matches the :udid route param
  name: string           // device display name
  platform: string       // "ios" or "android" — maps to platform segment
  access: string
  os: {
    version: string
    id: string
    name: string         // e.g. "iOS", "Android"
  }
  interfaces?: Array<{
    type: string
    address: string
  }>
}
```

The `platform` field from `DeviceInfo` determines which agent (`fruity` or `droid`) will be used and is encoded into the workspace URL.

Sources: [gui/src/types/device.d.ts:1-16]()

---

## Workspace URL Construction

Once a target is chosen, the GUI constructs and navigates to a URL matching the pattern:

```
/workspace/:platform/:device/:mode/:target
```

**Diagram: URL Segment Mapping**

```mermaid
graph LR
    subgraph "Route Segments"
        platform["`:platform`"]
        device["`:device`"]
        mode["`:mode`"]
        target["`:target`"]
    end

    subgraph "Source Data"
        pval["\"fruity\" or \"droid\"\n(from DeviceInfo.platform)"]
        dval["Device UDID\n(from SerializedDevice.id)"]
        mval["\"spawn\" or \"attach\"\n(inferred from app state)"]
        tval["Bundle ID or PID\n(from SerializedApp.identifier\nor SerializedProcess.pid)"]
    end

    pval --> platform
    dval --> device
    mval --> mode
    tval --> target
```

**Example URLs:**

| Scenario | URL |
|---|---|
| Attach to running iOS app | `/workspace/fruity/00008120-XXXX/attach/com.example.app` |
| Spawn an iOS app | `/workspace/fruity/00008120-XXXX/spawn/com.example.app` |
| Attach to Android process | `/workspace/droid/emulator-5554/attach/1234` |

This URL is consumed by the `Workspace` component via `useParams()`, which extracts all four segments and stores them in `SessionContext` (see [Workspace & Navigation](#5.1)).

Sources: [gui/src/App.tsx:81-98]()

---

## Full Selection Flow

**Diagram: Component and Data Flow**

```mermaid
sequenceDiagram
    participant U as "User"
    participant WP as "WelcomePage"
    participant AV as "AppsView / ProcessesView"
    participant API as "GET /api/device/:udid/*"
    participant R as "React Router"
    participant WS as "Workspace"

    U->>WP: "open /"
    WP->>API: "GET /api/devices"
    API-->>WP: "SerializedDevice[]"
    U->>WP: "select device (udid)"
    WP->>R: "navigate to list/:udid/apps"
    R->>AV: "render AppsView"
    AV->>API: "GET /api/device/:udid/apps"
    API-->>AV: "SerializedApp[]"
    U->>AV: "select app (identifier)"
    AV->>R: "navigate to /workspace/:platform/:device/:mode/:target"
    R->>WS: "render Workspace"
```

Sources: [gui/src/App.tsx:70-99](), [src/lib/serializer.ts:1-64](), [gui/src/types/device.d.ts:1-16]()

---

# Page: File Explorer

# File Explorer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/src/components/tabs/DirectoryTree.tsx](gui/src/components/tabs/DirectoryTree.tsx)
- [gui/src/components/tabs/FileTable.tsx](gui/src/components/tabs/FileTable.tsx)
- [gui/src/components/tabs/FinderTab.tsx](gui/src/components/tabs/FinderTab.tsx)
- [gui/src/lib/explorer.ts](gui/src/lib/explorer.ts)

</details>



This page covers the File Explorer feature: the `FinderTab`, `DirectoryTree`, and `FileTable` components, the `explorer.ts` type library, and all file operations (browse, download, upload, rename, delete, preview). For the backend download and upload HTTP endpoints these components call, see page [4.1](#4.1). For the preview tabs that the file explorer opens (hex, text, SQLite, image, etc.), see page [5.8](#5.8).

---

## Overview

The File Explorer is a split-panel workspace tab that lets analysts navigate the on-device filesystem of an attached iOS or Android process. It exposes two root locations—the app's home/data directory (`~`) and its bundle/APK directory (`!`)—and delegates all filesystem I/O to the Frida agent via the `fsApi` abstraction (`fruity.fs.*` on iOS, `droid.fs.*` on Android).

The layout is a resizable left/right split: the left panel holds a collapsible `DirectoryTree` sidebar for navigation, and the right panel holds a `FileTable` for the contents of the selected directory.

---

## Component Structure

**Component hierarchy for the File Explorer:**

```mermaid
graph TD
  FinderTab["FinderTab\ngui/src/components/tabs/FinderTab.tsx"]
  DirectoryTree["DirectoryTree\ngui/src/components/tabs/DirectoryTree.tsx"]
  FileTable["FileTable\ngui/src/components/tabs/FileTable.tsx"]
  ExplorerLib["explorer.ts\ngui/src/lib/explorer.ts"]
  SessionCtx["SessionContext\n(fruity | droid, pid, device, platform, mode)"]
  DockCtx["DockContext\n(openSingletonPanel)"]

  FinderTab --> DirectoryTree
  FinderTab --> FileTable
  FinderTab -->|"useSession()"| SessionCtx
  FinderTab -->|"useDock()"| DockCtx
  FinderTab -->|"types + utils"| ExplorerLib
  DirectoryTree -->|"types"| ExplorerLib
  FileTable -->|"typeFor, formatSize, formatDate"| ExplorerLib
```

Sources: [gui/src/components/tabs/FinderTab.tsx:1-30](), [gui/src/components/tabs/DirectoryTree.tsx:1-19](), [gui/src/components/tabs/FileTable.tsx:1-50](), [gui/src/lib/explorer.ts:1-31]()

---

## Types and Interfaces

All shared types live in `gui/src/lib/explorer.ts`.

| Type / Interface | Definition | Purpose |
|---|---|---|
| `RootType` | `"!" \| "~"` | Identifies the root: `"!"` = bundle/APK, `"~"` = home/data |
| `FinderTabParams` | `{ path: string }` | Dockview panel params passed to `FinderTab` |
| `TreeNode` | `{ meta: MetaData, children: TreeNode[] \| null, isLoading: boolean, isExpanded: boolean }` | One node in the directory tree |
| `LoadDirectoryFn` | `(path: string) => Promise<DirectoryListing>` | Callback signature for loading a directory |
| `DirectorySelectFn` | `(path: string) => void` | Callback signature for directory navigation |
| `UploadFile` | `{ name: string, progress: number, error?: string }` | Upload progress entry in the progress dialog |

Sources: [gui/src/lib/explorer.ts:1-31]()

The `MetaData` and `DirectoryListing` types are imported from the agent module at `@agent/fruity/modules/fs`, shared between iOS and Android agents.

---

## Root Model

The File Explorer exposes two root locations per session, determined by calling `fsApi.fs.roots()` on mount:

```mermaid
graph LR
  roots["fsApi.fs.roots()\n→ { home: string, bundle: string }"]
  home["home root\nRootType = '~'\ne.g. /var/mobile/Containers/Data/Application/UUID"]
  bundle["bundle root\nRootType = '!'\ne.g. /var/containers/Bundle/Application/UUID"]
  roots --> home
  roots --> bundle
```

The `activeTab` state (`"home"` or `"bundle"`) controls which root is active. The `"bundle"` tab is hidden when `mode === Mode.Daemon` because daemon mode has no bundle container.

Sources: [gui/src/components/tabs/FinderTab.tsx:77-96](), [gui/src/components/tabs/FinderTab.tsx:405-422]()

---

## FinderTab

`FinderTab` in `gui/src/components/tabs/FinderTab.tsx` is the top-level orchestrator. It receives `IDockviewPanelProps<FinderTabParams>` from DockView and manages all shared state.

### State

| State variable | Type | Purpose |
|---|---|---|
| `activeTab` | `"home" \| "bundle"` | Which root tab is shown; persisted |
| `fullCwd` | `string \| null` | Absolute path of the currently displayed directory |
| `cwdWritable` | `boolean` | Whether the current directory allows writes |
| `items` | `MetaData[]` | File entries in the current directory, sorted (dirs first) |
| `roots` | `{ home: string, bundle: string } \| null` | Root paths from agent |
| `isLoading` | `boolean` | Directory load in progress |
| `uploadFiles` | `UploadFile[]` | Entries shown in the upload progress dialog |

Sources: [gui/src/components/tabs/FinderTab.tsx:104-120]()

### `fsApi` Abstraction

`FinderTab` selects the correct agent RPC handle based on platform:

```
const fsApi = isDroid ? droid : fruity;
```

Both `droid` and `fruity` expose an identical `fs` sub-module interface, so all subsequent calls (`fsApi.fs.ls`, `fsApi.fs.mv`, `fsApi.fs.rm`, `fsApi.fs.roots`) work without branching.

Sources: [gui/src/components/tabs/FinderTab.tsx:114-115]()

### Directory Loading

`loadDirectory` wraps `fsApi.fs.ls(path)` and returns a `Promise<DirectoryListing>`. `handleDirectorySelect` calls `loadDirectory`, sorts results (directories first, then alphabetically), and updates `items`, `fullCwd`, and `cwdWritable`.

Sources: [gui/src/components/tabs/FinderTab.tsx:122-172]()

### File Operations

**Overview of all file operation data flows:**

```mermaid
sequenceDiagram
  participant User
  participant FinderTab
  participant fsApi as "fsApi (fruity | droid)"
  participant HTTP as "HTTP /api/*"

  User->>FinderTab: "click folder in FileTable"
  FinderTab->>fsApi: "fs.ls(path)"
  fsApi-->>FinderTab: "DirectoryListing"

  User->>FinderTab: "rename file"
  FinderTab->>fsApi: "fs.mv(src, dst)"
  fsApi-->>FinderTab: "boolean"

  User->>FinderTab: "delete file"
  FinderTab->>fsApi: "fs.rm(path)"
  fsApi-->>FinderTab: "boolean"

  User->>FinderTab: "download file"
  FinderTab->>HTTP: "GET /api/download/:device/:pid?path=..."
  HTTP-->>User: "file bytes"

  User->>FinderTab: "upload file(s)"
  FinderTab->>HTTP: "POST /api/upload/:device/:pid (FormData)"
  HTTP-->>FinderTab: "ok"
```

Sources: [gui/src/components/tabs/FinderTab.tsx:132-241](), [gui/src/components/tabs/FinderTab.tsx:243-305]()

| Operation | Handler | Mechanism |
|---|---|---|
| Browse directory | `handleDirectorySelect` | `fsApi.fs.ls(path)` via RPC |
| Navigate into folder | `handleNavigate` | calls `handleDirectorySelect(fullCwd + "/" + folderName)` |
| Download file | `handleDownload` | HTTP GET `/api/download/${device}/${pid}?path=...` via `location.replace` |
| Upload files | `uploadFileList` | HTTP POST `/api/upload/${device}/${pid}` with `FormData` |
| Rename | `handleRename` | `renameMutation` → `fsApi.fs.mv(src, dst)` |
| Delete | `handleDelete` | `deleteMutation` → `fsApi.fs.rm(path)` |
| Batch delete | `handleBatchDelete` | iterates `deleteMutation` for each selected file |
| Preview | `handlePreview` | `openSingletonPanel` with a component type string |

Sources: [gui/src/components/tabs/FinderTab.tsx:174-380]()

### Rename and Delete Mutations

Rename and delete use `useFruityMutation` / `useDroidMutation` wrappers (from `@/lib/queries`) which are selected at runtime:

```
const renameMutation = isDroid ? droidRenameMutation : fruityRenameMutation;
const deleteMutation = isDroid ? droidDeleteMutation : fruityDeleteMutation;
```

After a successful rename or delete, the current directory is refreshed by calling `handleDirectorySelect(fullCwd)`.

Sources: [gui/src/components/tabs/FinderTab.tsx:132-151]()

### Upload: Drag-and-Drop and File Picker

Two upload entry points are supported:

- **File picker**: clicking the Upload button triggers a hidden `<input type="file" multiple>` via `fileInputRef`. Selected files are passed to `uploadFileList`.
- **Drag-and-drop**: the right panel div handles `onDrop`. The `readAllEntries` function recursively walks `FileSystemDirectoryEntry` hierarchies (via `webkitGetAsEntry`) to support dropping entire folders, preserving relative paths.

Upload progress is shown in a modal `Dialog` displaying a `Progress` bar per file. The dialog can be dismissed to abort the remaining queue via `uploadAbortRef.current = true`.

Sources: [gui/src/components/tabs/FinderTab.tsx:29-67](), [gui/src/components/tabs/FinderTab.tsx:307-403](), [gui/src/components/tabs/FinderTab.tsx:544-577]()

### File Preview

`handlePreview` maps a file type string to a panel component name and calls `openSingletonPanel` from `DockContext`. The `typeFor` utility in `explorer.ts` determines the type from the file extension.

| Preview type | Component name | Triggered extensions |
|---|---|---|
| `text` | `textEditor` | `.txt`, `.md`, `.js`, `.css`, `.xml`, `.json`, `.ini`, `.pem` |
| `hex` | `hexPreview` | all others / unknown |
| `sqlite` | `sqliteEditor` | `.sqlite`, `.db` |
| `image` | `imagePreview` | `.jpg`, `.png`, `.gif`, `.tiff`, `.webp` |
| `plist` | `plistPreview` | `.plist`, `.strings`, `.loctable`, `.archiver` |
| `xcprivacy` | `xcprivacy` | `.xcprivacy` |
| `font` | `fontPreview` | `.ttf`, `.otf`, `.woff`, `.woff2` |

Sources: [gui/src/components/tabs/FinderTab.tsx:186-212](), [gui/src/lib/explorer.ts:46-91]()

### State Persistence

The active tab and current working directory are persisted to `localStorage` under a key scoped to the session:

```
`finder-state:${device}:${identifier}`
```

On mount, if a saved state exists, the explorer restores the saved `activeTab` and navigates directly to the saved `fullCwd`. This is skipped if `FinderTabParams.path` is an absolute path (e.g. opened from lsof), which takes priority.

Sources: [gui/src/components/tabs/FinderTab.tsx:77-99](), [gui/src/components/tabs/FinderTab.tsx:438-446]()

---

## DirectoryTree

`DirectoryTree` in `gui/src/components/tabs/DirectoryTree.tsx` renders the collapsible left-panel tree of directories only (files are excluded).

### Props

| Prop | Type | Purpose |
|---|---|---|
| `root` | `RootType` | `"!"` or `"~"`, used as the logical root node label |
| `rootPath` | `string` | Absolute on-device path of the root |
| `apiReady` | `boolean` | Delays loading until the agent session is established |
| `loadDirectory` | `LoadDirectoryFn` | Provided by `FinderTab` |
| `onDirectorySelect` | `DirectorySelectFn` | Notifies `FinderTab` of selection |
| `currentPath` | `string \| null` | External path to sync the tree highlight/expansion to |

Sources: [gui/src/components/tabs/DirectoryTree.tsx:12-19]()

### Tree Node Loading and Expansion

Tree nodes are loaded lazily. Initially, only the root directory's children are fetched. Clicking an unexpanded node with no loaded children triggers `loadDirectory` and populates `node.children` with directory-only entries via `buildDirectoryNodes`.

The `currentPath` prop enables bidirectional sync: when `FinderTab` navigates via the right-panel file list (e.g. double-clicking a folder), the tree automatically expands and highlights the corresponding node by walking `absoluteToTreePath` to convert the absolute path back to a tree-relative segment array.

**Tree state machine per node:**

```mermaid
stateDiagram-v2
  [*] --> "collapsed_unloaded": "node created"
  "collapsed_unloaded" --> "loading": "user clicks"
  "loading" --> "expanded_loaded": "loadDirectory resolves"
  "loading" --> "expanded_empty": "loadDirectory fails / empty"
  "expanded_loaded" --> "collapsed_loaded": "user clicks"
  "collapsed_loaded" --> "expanded_loaded": "user clicks"
```

Sources: [gui/src/components/tabs/DirectoryTree.tsx:109-265]()

### Internal vs. External Navigation

A `lastInternalNavRef` ref prevents feedback loops: when the tree itself triggers `onDirectorySelect`, it records the path so that the responding `currentPath` prop update is ignored by the sync effect.

Sources: [gui/src/components/tabs/DirectoryTree.tsx:107](), [gui/src/components/tabs/DirectoryTree.tsx:136-201](), [gui/src/components/tabs/DirectoryTree.tsx:203-215]()

---

## FileTable

`FileTable` in `gui/src/components/tabs/FileTable.tsx` renders the directory contents in a sortable table.

### Props

| Prop | Type | Purpose |
|---|---|---|
| `items` | `MetaData[]` | Pre-sorted file and folder entries |
| `isLoading` | `boolean` | Shows a spinner while directory loads |
| `cwd` | `string` | Displayed in the status bar at the bottom |
| `onDownload` | `(fileName: string) => void` | Triggers HTTP download |
| `onPreview` | `(fileName: string, type: string) => void` | Opens a preview panel |
| `onNavigate` | `(folderName: string) => void` | Enters a subdirectory |
| `onRename` | `(oldName, newName) => Promise<void>` | Inline rename |
| `onDelete` | `(fileName) => Promise<void>` | Single-file delete |
| `onBatchDelete` | `(fileNames[]) => Promise<void>` | Multi-file delete |
| `onUpload` | `() => void \| undefined` | Absent when directory is read-only |
| `onRefresh` | `() => void \| undefined` | Re-fetches the current directory |
| `isReadOnly` | `boolean` | Hides rename, delete, upload, and selection controls |

Sources: [gui/src/components/tabs/FileTable.tsx:50-78]()

### Inline Rename

Clicking the pencil icon for a row sets `editingFile` and replaces the name cell with a text `Input`. Pressing `Enter` confirms; `Escape` cancels. The selection range is automatically set to exclude the file extension.

Sources: [gui/src/components/tabs/FileTable.tsx:146-172](), [gui/src/components/tabs/FileTable.tsx:133-144]()

### Multi-Select and Batch Delete

A header checkbox selects/deselects all visible items. Selecting any item reveals a "Batch Delete" button which opens a confirmation `Dialog` before calling `onBatchDelete`. Selection is cleared whenever `items` changes (i.e. on directory navigation).

Sources: [gui/src/components/tabs/FileTable.tsx:84](), [gui/src/components/tabs/FileTable.tsx:195-228]()

### "Open With" Menu

For files, an `SquareArrowOutUpRight` button opens a `DropdownMenu` with explicit viewer choices (text, hex, SQLite, image, plist, font), bypassing the automatic `typeFor` detection. This lets analysts force-open any file in any viewer.

Sources: [gui/src/components/tabs/FileTable.tsx:487-542]()

### Scroll Position Preservation

DockView hides inactive panels with `display: none`, which resets `scrollTop`. `FileTable` works around this by tracking `scrollTop` in a `scrollTopRef` and restoring it via an `IntersectionObserver` that fires when the panel becomes visible again.

Sources: [gui/src/components/tabs/FileTable.tsx:89-130]()

---

## Data Flow Summary

**End-to-end data flow for the File Explorer:**

```mermaid
flowchart TD
  DV["DockviewReact\n(panel props: FinderTabParams)"]
  FT["FinderTab\nFinderTab.tsx"]
  SC["SessionContext\n(fruity | droid, pid, device)"]
  LS["localStorage\nfinder-state:device:identifier"]
  FSAPI["fsApi.fs\n.ls() .mv() .rm() .roots()"]
  AGENT["Frida Agent\n(fruity.js | droid.js)"]
  HTTPD["HTTP /api/download/:device/:pid"]
  HTTPU["HTTP /api/upload/:device/:pid"]
  DT["DirectoryTree\nDirectoryTree.tsx"]
  FTBL["FileTable\nFileTable.tsx"]

  DV -->|"params.path"| FT
  FT -->|"useSession()"| SC
  FT <-->|"read/write"| LS
  FT -->|"loadDirectory / handleDirectorySelect"| DT
  FT -->|"items, callbacks"| FTBL
  FT --> FSAPI
  FSAPI <-->|"Socket.IO RPC"| AGENT
  FT -->|"download"| HTTPD
  FT -->|"upload FormData"| HTTPU
  FTBL -->|"onNavigate / onPreview / onRename / onDelete"| FT
  DT -->|"onDirectorySelect"| FT
```

Sources: [gui/src/components/tabs/FinderTab.tsx:69-116](), [gui/src/components/tabs/FinderTab.tsx:122-305](), [gui/src/components/tabs/DirectoryTree.tsx:95-102](), [gui/src/components/tabs/FileTable.tsx:65-78]()

---

# Page: Binary Analysis

# Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/fruity/modules/classdump.ts](agent/src/fruity/modules/classdump.ts)
- [gui/src/components/panels/ModulesPanel.tsx](gui/src/components/panels/ModulesPanel.tsx)
- [gui/src/components/shared/SymbolsTableView.tsx](gui/src/components/shared/SymbolsTableView.tsx)
- [gui/src/components/views/ClassesListView.tsx](gui/src/components/views/ClassesListView.tsx)
- [gui/src/components/views/ExportedListView.tsx](gui/src/components/views/ExportedListView.tsx)
- [gui/src/components/views/ImportsListView.tsx](gui/src/components/views/ImportsListView.tsx)
- [gui/src/components/views/SectionsListView.tsx](gui/src/components/views/SectionsListView.tsx)
- [gui/src/components/views/SymbolsListView.tsx](gui/src/components/views/SymbolsListView.tsx)
- [gui/src/context/ReplContext.tsx](gui/src/context/ReplContext.tsx)
- [gui/src/context/useRepl.ts](gui/src/context/useRepl.ts)

</details>



This page covers the binary analysis subsystem in the Grapefruit GUI: the module list panel, per-module detail views (imports, exports, symbols, sections, classes), the decrypted binary dump feature, and hook code generation via the REPL. For class inspection details (ObjC methods, ivars, swizzle, Android Java methods), see [Class Inspection](#5.5). For the memory preview and disassembly panels that are opened from within these views, see the Memory Tabs described in [Web GUI](#5).

---

## Overview

When a session is active, the binary analysis subsystem lets analysts enumerate every module loaded in the target process, then drill into each module to inspect its imported symbols, exported symbols, debug symbols, memory sections, and (on iOS) Objective-C classes. From any symbol entry, analysts can immediately install a native hook or append Frida hook code to the REPL.

The subsystem is entirely GUI-side. It calls the common `symbol` RPC module on the Frida agent (documented in [Common Agent Modules](#6.3)) and, for ObjC classes, the `classdump` module on the iOS agent ([iOS Introspection Modules](#6.1.2)).

---

## Component Map

**Panel and view component flow diagram:**

```mermaid
flowchart TD
    MP["ModulesPanel\ngui/src/components/panels/ModulesPanel.tsx"]
    DD["DropdownMenu\n(per ModuleRow)"]
    ILV["ImportsListView\ngui/src/components/views/ImportsListView.tsx"]
    ELV["ExportedListView\ngui/src/components/views/ExportedListView.tsx"]
    SLV["SymbolsListView\ngui/src/components/views/SymbolsListView.tsx"]
    SCLV["SectionsListView\ngui/src/components/views/SectionsListView.tsx"]
    CLV["ClassesListView\ngui/src/components/views/ClassesListView.tsx"]
    STV["SymbolsTableView\ngui/src/components/shared/SymbolsTableView.tsx"]

    MP --> DD
    DD -->|"component: moduleImports"| ILV
    DD -->|"component: moduleExported"| ELV
    DD -->|"component: moduleSymbols"| SLV
    DD -->|"component: moduleSections"| SCLV
    DD -->|"component: moduleClasses\niOS only"| CLV
    ELV --> STV
    SLV --> STV
```

Sources: [gui/src/components/panels/ModulesPanel.tsx:1-197](), [gui/src/components/views/ImportsListView.tsx:1-10](), [gui/src/components/views/ExportedListView.tsx:1-16](), [gui/src/components/views/SymbolsListView.tsx:1-16](), [gui/src/components/views/SectionsListView.tsx:1-10](), [gui/src/components/views/ClassesListView.tsx:1-12]()

---

## ModulesPanel

`ModulesPanel` ([gui/src/components/panels/ModulesPanel.tsx:24-86]()) is a virtualized list of all modules currently loaded in the target process. It lives in the left navigation area of the Workspace.

### Data Fetching

```
api.symbol.modules()  →  ModuleInfo[]
```

The query key is `["modules"]`. It uses `usePlatformQuery`, which automatically routes to either `fruity` or `droid` RPC based on `platform` from `SessionContext`. The `ModuleInfo` type is defined in `@agent/common/symbol`.

Each loaded module exposes:
- `name` — display name of the module
- `path` — full filesystem path
- `base` — base address (hex string)
- `size` — byte size

### Search and Virtualization

The search input filters `ModuleInfo[]` by both `name` and `path` (case-insensitive). The filtered count is displayed as `filteredModules.length / modules.length`. The list is rendered using the `List` component from `react-window`, with a fixed `ITEM_HEIGHT` of 72px per row ([gui/src/components/panels/ModulesPanel.tsx:22]()).

### ModuleRow and Panel Dispatch

Each `ModuleRow` ([gui/src/components/panels/ModulesPanel.tsx:88-196]()) renders:

| UI element | Action |
|---|---|
| Module name (button) | Opens `moduleExported` panel immediately |
| `⋮` dropdown → Imports | Opens `moduleImports` panel |
| `⋮` dropdown → Exports | Opens `moduleExported` panel |
| `⋮` dropdown → Symbols | Opens `moduleSymbols` panel |
| `⋮` dropdown → Sections | Opens `moduleSections` panel |
| `⋮` dropdown → Classes (iOS only) | Opens `moduleClasses` panel |
| `⋮` dropdown → Dump Decrypted (iOS only) | Downloads decrypted binary |

All panel dispatches go through `openFilePanel` from `useDock()`. The panel `id` is built as `` `module_${mod.base}_${component}` `` to ensure uniqueness per module per view type. The `params` object always carries `{ path: mod.path }`.

Sources: [gui/src/components/panels/ModulesPanel.tsx:110-118](), [gui/src/components/panels/ModulesPanel.tsx:128-186]()

---

## Module Detail Views

### Imports View — `ImportsListView`

`ImportsListView` ([gui/src/components/views/ImportsListView.tsx:36-478]()) displays imports grouped by the module they are resolved from.

**Data fetching:**
```
rpc.symbol.importsGrouped(path)  →  ImportGroup[]
```
Each `ImportGroup` has `module: string` and `imports: Imported[]`. Each `Imported` has `name`, `addr`, `type`, and optional `demangled`.

**Layout:** A collapsible tree table. Group header rows show the source module name and import count badge. Clicking a group row toggles expansion. "Expand All" / "Collapse All" buttons control all groups at once.

**Columns:**

| Column | Default width | Notes |
|---|---|---|
| Actions | 90px | Hook/code-gen buttons (functions only) |
| Name | 300px | Symbol name, monospace |
| Address | 140px | Clickable if function or ObjC class ref |
| Demangled | 400px | C++ demangled name or `-` |

All columns are resizable via drag handles.

**Address click behavior:**
- If `imp.name` starts with `OBJC_CLASS_$_`, strips the prefix and opens a `classDetail` panel.
- If `imp.type === "f"` and `imp.addr` is set, opens a `disassembly` panel.

**Hook actions** (function rows only, on hover):
- Anchor icon → opens `NativeHookDialog` → calls `api.native.hook(module, name, sig)` → navigates to the hooks route.
- Code icon → calls `appendCode(native(target, fridaMajor))` to push a generated Frida hook script into the REPL.

Sources: [gui/src/components/views/ImportsListView.tsx:36-213]()

---

### Exports View — `ExportedListView`

`ExportedListView` ([gui/src/components/views/ExportedListView.tsx:1-16]()) is a thin wrapper that fetches exports and delegates all rendering to `SymbolsTableView`:

```
rpc.symbol.exports(path)  →  Exported[]
```

Query key: `["exports", path]`. Uses `usePlatformQuery`.

Sources: [gui/src/components/views/ExportedListView.tsx:1-16]()

---

### Symbols View — `SymbolsListView`

`SymbolsListView` ([gui/src/components/views/SymbolsListView.tsx:1-16]()) fetches debug symbols and delegates to `SymbolsTableView` with `selectable={false}`:

```
rpc.symbol.symbols(path)  →  Symbol[]
```

Query key: `["symbols", path]`. Uses `usePlatformQuery`.

Sources: [gui/src/components/views/SymbolsListView.tsx:1-16]()

---

### Sections View — `SectionsListView`

`SectionsListView` ([gui/src/components/views/SectionsListView.tsx:18-93]()) renders a simple table of memory sections.

```
rpc.symbol.sections(path)  →  Section[]
```

Query key: `["sections", path]`. Uses `usePlatformQuery`.

**Columns:** Name, Address, Size (hex). Clicking a non-null address opens a `memory` panel via `openFilePanel` with `{ address, size }` params.

Sources: [gui/src/components/views/SectionsListView.tsx:18-93]()

---

### Classes View — `ClassesListView` (iOS only)

`ClassesListView` ([gui/src/components/views/ClassesListView.tsx:13-121]()) lists Objective-C classes belonging to the module. It is only reachable from the `ModuleRow` dropdown when `!isDroid`.

```
api.classdump.classesForModule(path)  →  string[]
```

Query key: `["moduleClasses", path]`. Uses `useFruityQuery` (iOS-only variant of `usePlatformQuery`).

The class list is displayed as a searchable flex-wrap grid of buttons. Matching substrings are highlighted in yellow. Clicking any class name opens a `classDetail` panel. Detailed inspection of that panel is covered in [Class Inspection](#5.5).

**Agent-side:** `classesForModule` in [agent/src/fruity/modules/classdump.ts:43-47]() uses `ObjC.enumerateLoadedClassesSync` filtered by a `ModuleMap` predicate matching the given path.

Sources: [gui/src/components/views/ClassesListView.tsx:13-121](), [agent/src/fruity/modules/classdump.ts:43-47]()

---

## SymbolsTableView — Shared Virtualized Symbol Table

`SymbolsTableView` ([gui/src/components/shared/SymbolsTableView.tsx:46-518]()) is the shared rendering component used by both `ExportedListView` and `SymbolsListView`.

**Virtualization:** Uses `@tanstack/react-virtual`'s `useVirtualizer` with estimated row height of 32px and 20-row overscan, enabling smooth scrolling through tens of thousands of symbols.

**Table management:** Uses `@tanstack/react-table` with `getCoreRowModel` and `getFilteredRowModel`. Columns are resizable (drag handles on column headers, `columnResizeMode: "onChange"`).

**Column layout:**

| Column id | Default width | Notes |
|---|---|---|
| `select` | 90px | Checkbox + hook/code-gen buttons; functions only |
| `type` | 32px | `FileCode` icon for `f`, `Database` icon for `v` |
| `name` | 300px | Symbol name |
| `addr` | 140px | Clickable address (disassembly or class detail) |
| `demangled` | 400px | C++ demangled or `-` |

The `select` column is omitted when `selectable={false}` (used by `SymbolsListView`).

**Batch code generation:** When `selectable={true}`, a toolbar above the table shows a "Batch Generate Hook Code" button that is enabled when one or more function rows are selected. It calls `appendCode(codes.join("\n"))` for all selected function items. ([gui/src/components/shared/SymbolsTableView.tsx:190-210]())

**Address click behavior:** Same logic as `ImportsListView` — ObjC class references open `classDetail`, typed functions open `disassembly`.

Sources: [gui/src/components/shared/SymbolsTableView.tsx:46-518]()

---

## Data and Navigation Flow Diagram

```mermaid
sequenceDiagram
    participant U as "User"
    participant MP as "ModulesPanel"
    participant DP as "DockContext.openFilePanel"
    participant DV as "Detail View"
    participant RPC as "Frida Agent RPC"
    participant REPL as "ReplContext.appendCode"

    U->>MP: "clicks module name or dropdown item"
    MP->>DP: "openFilePanel({ component, path })"
    DP-->>DV: "mounts detail panel"
    DV->>RPC: "api.symbol.{exports|imports|symbols|sections}(path)"
    RPC-->>DV: "symbol data"
    DV-->>U: "renders table"
    U->>DV: "clicks code-gen icon on a function row"
    DV->>REPL: "appendCode(native(target, fridaMajor))"
    REPL-->>U: "repl:content-added event"
```

Sources: [gui/src/components/panels/ModulesPanel.tsx:110-118](), [gui/src/components/views/ImportsListView.tsx:205-213](), [gui/src/components/shared/SymbolsTableView.tsx:177-210](), [gui/src/context/ReplContext.tsx:25-33]()

---

## Dump Decrypted Binary

The "Dump Decrypted" menu item in `ModuleRow` ([gui/src/components/panels/ModulesPanel.tsx:172-184]()) targets iOS only (`!isDroid`). It:

1. Sends a `HEAD` request to `/api/dump/${device}/${pid}?path=${encodeURIComponent(mod.path)}`.
2. If the response is `ok`, triggers a browser download via `location.replace(url)`.
3. If the response is not `ok`, shows a toast warning (`dump_decrypted_error` i18n key).

The server-side handler for `/api/dump/:device/:pid` is documented in [HTTP API](#4.1). It is not available for Android modules.

Sources: [gui/src/components/panels/ModulesPanel.tsx:172-184]()

---

## Hook Code Generation via the REPL

Both `ImportsListView` and `SymbolsTableView` share the same REPL-append pattern. The flow is:

1. User clicks the code (`Code`) icon on a function-typed symbol row.
2. The view calls `native(target, fridaMajor)` from `@/lib/codegen/hookjs` where `target` is a `NativeHookTarget` with `type: "native"`, the module path, and the symbol name.
3. The generated snippet is passed to `appendCode()` from `useRepl()`.
4. `ReplContext` ([gui/src/context/ReplContext.tsx:25-33]()) appends the code to the current REPL buffer (with a blank-line separator if needed), marks the buffer dirty, and dispatches the `repl:content-added` DOM event so the REPL panel can scroll to the new content.

The REPL buffer is persisted to `localStorage` under the key `igf:repl:content` ([gui/src/context/ReplContext.tsx:4]()).

**Direct hook installation** (anchor icon) bypasses code generation entirely and calls `api.native.hook(module, name, sig)` directly via the RPC channel, then navigates the user to the hooks route. This path goes through `NativeHookDialog` for signature configuration.

Sources: [gui/src/context/useRepl.ts:1-21](), [gui/src/context/ReplContext.tsx:1-40](), [gui/src/components/views/ImportsListView.tsx:177-213](), [gui/src/components/shared/SymbolsTableView.tsx:148-210]()

---

## RPC to Agent Symbol Module

The following table maps each view to the RPC call it makes on the Frida agent's common `symbol` module:

| View | RPC call | Return type |
|---|---|---|
| `ModulesPanel` | `api.symbol.modules()` | `ModuleInfo[]` |
| `ImportsListView` | `rpc.symbol.importsGrouped(path)` | `ImportGroup[]` |
| `ExportedListView` | `api.symbol.exports(path)` | `Exported[]` |
| `SymbolsListView` | `api.symbol.symbols(path)` | `Symbol[]` |
| `SectionsListView` | `api.symbol.sections(path)` | `Section[]` |
| `ClassesListView` | `api.classdump.classesForModule(path)` | `string[]` |

All calls except `classesForModule` are available on both iOS and Android. `classesForModule` is iOS-only and is gated at the UI level by the `!isDroid` check.

Sources: [gui/src/components/panels/ModulesPanel.tsx:31-34](), [gui/src/components/views/ImportsListView.tsx:72-75](), [gui/src/components/views/ExportedListView.tsx:10-14](), [gui/src/components/views/SymbolsListView.tsx:10-13](), [gui/src/components/views/SectionsListView.tsx:24-27](), [gui/src/components/views/ClassesListView.tsx:18-21]()

---

# Page: Class Inspection

# Class Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/droid/lib/weak.ts](agent/src/droid/lib/weak.ts)
- [agent/src/droid/modules/classes.ts](agent/src/droid/modules/classes.ts)
- [agent/src/droid/modules/rn.ts](agent/src/droid/modules/rn.ts)
- [agent/src/fruity/lib/weak.ts](agent/src/fruity/lib/weak.ts)
- [agent/src/fruity/modules/classdump.ts](agent/src/fruity/modules/classdump.ts)
- [agent/src/fruity/modules/jsc.ts](agent/src/fruity/modules/jsc.ts)
- [agent/src/fruity/modules/rn.ts](agent/src/fruity/modules/rn.ts)
- [agent/src/fruity/modules/webview.ts](agent/src/fruity/modules/webview.ts)
- [gui/src/components/panels/FruityUserHooksList.tsx](gui/src/components/panels/FruityUserHooksList.tsx)
- [gui/src/components/shared/SymbolsTableView.tsx](gui/src/components/shared/SymbolsTableView.tsx)
- [gui/src/components/tabs/DroidClassDetailTab.tsx](gui/src/components/tabs/DroidClassDetailTab.tsx)
- [gui/src/components/tabs/FruityClassDetailTab.tsx](gui/src/components/tabs/FruityClassDetailTab.tsx)
- [gui/src/components/tabs/FruityClassDumpTab.tsx](gui/src/components/tabs/FruityClassDumpTab.tsx)
- [gui/src/components/tabs/FruityNSURLTab.tsx](gui/src/components/tabs/FruityNSURLTab.tsx)
- [gui/src/components/views/ImportsListView.tsx](gui/src/components/views/ImportsListView.tsx)
- [gui/src/context/ReplContext.tsx](gui/src/context/ReplContext.tsx)
- [gui/src/context/useRepl.ts](gui/src/context/useRepl.ts)
- [gui/src/lib/codegen/header.ts](gui/src/lib/codegen/header.ts)

</details>



This page covers the class inspection features of Grapefruit: how iOS Objective-C class details are presented and acted upon (`FruityClassDetailTab`, `FruityClassDumpTab`), how Android Java class details are presented (`DroidClassDetailTab`), how header text is synthesised from ObjC type encodings, and how generated Frida hook snippets are fed back into the REPL via `ReplContext`.

For the list of classes associated with a binary module (i.e., the panel that leads to these tabs), see [Binary Analysis](#5.4). For runtime event monitoring triggered after hooks are installed, see [Runtime Event Monitoring](#5.7).

---

## Overview

Class inspection sits between binary analysis and runtime instrumentation. When a user selects a class from a module or class list, a detail panel is opened that exposes the full introspection output from the Frida agent. From that panel, the user can:

- Read the class's method signatures, instance variables, superclass chain, and protocols.
- Swizzle (hook) individual or batch-selected methods directly into the running process.
- Generate Frida hook code snippets and append them to the REPL editor.
- View a synthesised Objective-C header (iOS only).

**Component-to-panel mapping:**

| Panel component ID | React component | Platform |
|---|---|---|
| `classDetail` | `FruityClassDetailTab` | iOS |
| `classDump` | `FruityClassDumpTab` | iOS |
| `javaClassDetail` | `DroidClassDetailTab` | Android |

---

## Agent-Side Data Contracts

### iOS: `ClassDetail`

[agent/src/fruity/modules/classdump.ts:32-41]()

The agent's `inspect(name)` function queries the ObjC runtime and returns a `ClassDetail` object.

| Field | Type | Description |
|---|---|---|
| `name` | `string` | Class name |
| `protocols` | `string[]` | Adopted protocol names |
| `methods` | `Method[]` | All methods (own + inherited) |
| `ownMethods` | `string[]` | Selector names defined on this class only |
| `proto` | `string[]` | Superclass chain, root-first |
| `ivars` | `Ivar[]` | Instance variables with name, offset, type |
| `module` | `string` | Module path that owns the class |
| `properties` | `Record<string, Property>` | ObjC `@property` attributes keyed by name |

`Method` has fields `name` (selector string), `impl` (implementation address as string), and `types` (ObjC type encoding string).

`Ivar` has fields `name`, `offset` (integer), and `type` (ObjC type encoding).

[agent/src/fruity/modules/classdump.ts:20-41]()

### Android: `JavaClassDetail`

[agent/src/droid/modules/classes.ts:18-25]()

The agent's `inspect(name)` function uses Java reflection (`getDeclaredMethods`, `getDeclaredFields`, `getSuperclass`, `getInterfaces`) to return a `JavaClassDetail` object.

| Field | Type | Description |
|---|---|---|
| `name` | `string` | Fully-qualified class name |
| `superClass` | `string \| null` | Superclass name |
| `interfaces` | `string[]` | Implemented interface names |
| `methods` | `JavaMethod[]` | Declared methods |
| `ownMethods` | `string[]` | Method names on this class |
| `fields` | `JavaField[]` | Declared fields |

`JavaMethod` carries `name`, `returnType`, `argumentTypes[]`, and `isStatic`.
`JavaField` carries `name`, `type`, and `isStatic`.

[agent/src/droid/modules/classes.ts:5-25]()

---

**Agent inspection flow:**

```mermaid
flowchart TD
    FRUI["FruityClassDetailTab\n(useFruityQuery)"] -->|"api.classdump.inspect(name)"| FAgent["agent/src/fruity/modules/classdump.ts\ninspect()"]
    FAgent -->|"ObjC.classes[name]"| ObjCRuntime["ObjC Runtime\n($methods, $protocols, $ownMethods)"]
    FAgent -->|"class_copyIvarList()"| IvarAPI["libobjc.A.dylib\nclass_copyIvarList / ivar_*"]
    FAgent -->|"class_copyPropertyList()"| PropAPI["libobjc.A.dylib\nclass_copyPropertyList / property_*"]
    FAgent --> ClassDetail["ClassDetail\n{ name, methods, ivars, protocols, proto, module, properties }"]

    DROID["DroidClassDetailTab\n(useDroidQuery)"] -->|"api.classes.inspect(name)"| DAgent["agent/src/droid/modules/classes.ts\ninspect()"]
    DAgent -->|"Java.use(name).class"| JavaRef["Java Reflection\ngetDeclaredMethods / getDeclaredFields\ngetSuperclass / getInterfaces"]
    DAgent --> JavaClassDetail["JavaClassDetail\n{ name, methods, fields, superClass, interfaces }"]
```

Sources: [agent/src/fruity/modules/classdump.ts:208-250](), [agent/src/droid/modules/classes.ts:35-100]()

---

## iOS: `FruityClassDetailTab`

[gui/src/components/tabs/FruityClassDetailTab.tsx:119-468]()

### Opening the Tab

Opened via `openFilePanel` with `component: "classDetail"`. The panel's params type is `ClassDetailParams { className: string }`. Can be triggered from:

- The classes view in a module's binary analysis panel.
- Clicking an `OBJC_CLASS_$_*` symbol address in the imports or symbols table.
- Clicking a superclass or protocol name within another `FruityClassDetailTab`.

### Layout

The tab has two main regions: a **methods list** (left, fills available width) and an **optional sidebar** (right, 256px, shown only when protocols or ivars are present).

```mermaid
flowchart LR
    subgraph "FruityClassDetailTab"
        Header["Superclass chain + class name\n(proto[] links + name)"]
        subgraph "Left: methods section"
            Toolbar["Toolbar:\nCheckbox (select all)\nBatch Hook\nBatch Generate Code\nshow_inherited toggle\nSearch input"]
            MethodList["react-window List\nMethodRow x N\n(32px per row)"]
        end
        subgraph "Right: sidebar (optional)"
            Protocols["Protocols list\n(badge chips)"]
            Ivars["ivar Table\n(offset, name)"]
        end
    end
    Header --> Toolbar
    Toolbar --> MethodList
```

Sources: [gui/src/components/tabs/FruityClassDetailTab.tsx:296-468]()

### Method List

The method list is rendered with `react-window`'s `List` component using a fixed row height of `32px`. Each row is rendered by the `MethodRow` component.

[gui/src/components/tabs/FruityClassDetailTab.tsx:37-117]()

Each row displays:

| Column | Content |
|---|---|
| Checkbox | Selects the method for batch operations |
| Method name | Selector string, monospace, truncated |
| Type encoding | Raw ObjC type string (`types` field), dimmed |
| Anchor button | Calls `fruity.objc.swizzle(className, methodName)` |
| Code button | Calls `objc()` codegen, then `appendCode()` |
| Impl address | Clickable link → opens `disassembly` panel |

The `showInherited` toggle filters the `methods` array against `ownMethods` (a `Set<string>` built from `classInfo.ownMethods`). When off, only methods defined on the class itself are shown.

[gui/src/components/tabs/FruityClassDetailTab.tsx:162-182]()

### Swizzling (Hooking) Methods

Swizzling a single method calls `fruity.objc.swizzle(classInfo.name, methodName)`. On success, the router navigates to the hooks path and dispatches a `hooks:refresh` custom event so the hooks panel refreshes.

[gui/src/components/tabs/FruityClassDetailTab.tsx:184-199]()

Batch hooking iterates `selectedMethods` set and calls `fruity.objc.swizzle` for each. Failures per-method are logged but do not abort the batch.

[gui/src/components/tabs/FruityClassDetailTab.tsx:253-275]()

### Code Generation

Calling the **Code** button (per method) or the **Generate Code** batch button invokes `objc(target: ObjCHookTarget)` from `gui/src/lib/codegen/hookjs`, then calls `appendCode(code)` from `useRepl`.

The `ObjCHookTarget` shape passed is `{ type: "objc", cls: classInfo.name, sel: methodName }`.

[gui/src/components/tabs/FruityClassDetailTab.tsx:202-214](), [gui/src/components/tabs/FruityClassDetailTab.tsx:239-251]()

---

## iOS: `FruityClassDumpTab`

[gui/src/components/tabs/FruityClassDumpTab.tsx:23-113]()

This tab generates and displays a synthesised Objective-C header (`.h` file) for the selected class.

### Opening the Tab

Opened with `component: "classDump"` and params `ClassDumpParams { className: string }`. It calls the same RPC method as `FruityClassDetailTab` — `api.classdump.inspect(params.className)` — so the data may be served from the React Query cache if `FruityClassDetailTab` was already opened for the same class.

### Header Generation

The raw `ClassDetail` is passed to `header(info: ClassDumpInfo)` from [gui/src/lib/codegen/header.ts:253-346](). This function:

1. Writes the `@interface ClassName : Superclass <Protocols>` declaration.
2. Iterates `properties`, parsing the `T` attribute of each via `ObjCTypeParser.parseType()` and emitting `@property` lines.
3. Iterates `methods`, parsing the full `types` encoding via `ObjCTypeParser.parse()` to reconstruct the return type and argument types, then writes a method signature line in the form `- (RetType) sel:(Arg1Type)arg1 ...;`.

### `ObjCTypeParser`

[gui/src/lib/codegen/header.ts:33-251]()

`ObjCTypeParser` is a recursive-descent parser for ObjC runtime type encoding strings.

| Encoding | Parsed type |
|---|---|
| `i` | `int` |
| `q` | `long long` |
| `@"NSString"` | `NSString *` |
| `@?` | `id /* block */` |
| `^i` | `int *` |
| `{CGRect=...}` | `struct CGRect` |
| `v24@0:8@16` | `void`, with args `[id, SEL, id]` |

The static method `ObjCTypeParser.parse(signature)` parses a full method encoding, returning `{ ret: string, args: string[] }`. The first two args (`self`, `_cmd`) are stripped when building the header.

### Display

The generated header string is rendered in a Monaco Editor instance configured as read-only with `language: "objective-c"`. A toolbar above provides **Copy** and **Download** (as `ClassName.h`) buttons.

[gui/src/components/tabs/FruityClassDumpTab.tsx:71-113]()

---

## Android: `DroidClassDetailTab`

[gui/src/components/tabs/DroidClassDetailTab.tsx:30-335]()

### Opening the Tab

Opened with `component: "javaClassDetail"` and params `JavaClassDetailParams { className: string }`. Calls `api.classes.inspect(params.className)` via `useDroidQuery`.

### Layout

```mermaid
flowchart TD
    subgraph "DroidClassDetailTab"
        ClassHeader["Header:\nsuperClass (clickable link)\n/ className\ninterface badges"]
        subgraph "Tabs (shadcn Tabs component)"
            MethodsTab["methods tab\n(TabsContent value=methods)"]
            FieldsTab["fields tab\n(TabsContent value=fields)"]
        end
        subgraph "MethodsTab internals"
            MToolbar["Toolbar:\nCheckbox (select all)\nSearch input\nHook (N) button (if selected)"]
            MTable["shadcn Table:\nCheckbox | static badge | name | returnType | argumentTypes | Code button"]
        end
        subgraph "FieldsTab internals"
            FSearch["Search input"]
            FTable["shadcn Table:\nstatic badge | name | type"]
        end
    end
    ClassHeader --> MethodsTab
    ClassHeader --> FieldsTab
    MethodsTab --> MToolbar
    MethodsTab --> MTable
    FieldsTab --> FSearch
    FieldsTab --> FTable
```

Sources: [gui/src/components/tabs/DroidClassDetailTab.tsx:128-334]()

### Methods Tab

The methods tab allows:

- **Search** by method name.
- **Checkbox** per row for multi-selection; a header checkbox toggles all visible methods.
- Per-method **Code button** (`Code2` icon) → calls `java({ type: "java", cls, name, argumentTypes, returnType })` → `appendCode()`.
- **Batch "Hook (N)" button** → calls `javaBatch(classInfo.name, selectedMethods)` → `appendCode()`, where `selectedMethods` is an array of `JavaMethod` objects sorted by their original index in `classInfo.methods`.

[gui/src/components/tabs/DroidClassDetailTab.tsx:92-99](), [gui/src/components/tabs/DroidClassDetailTab.tsx:238-259]()

### Fields Tab

Displays `classInfo.fields` in a searchable table with columns: static badge, `name`, `type`. No code-generation actions on fields.

[gui/src/components/tabs/DroidClassDetailTab.tsx:270-320]()

### Navigation to Superclass

The header renders `classInfo.superClass` as a clickable button. Clicking it calls `openFilePanel` with `component: "javaClassDetail"` for the superclass name, opening a new dockview panel.

[gui/src/components/tabs/DroidClassDetailTab.tsx:49-56](), [gui/src/components/tabs/DroidClassDetailTab.tsx:133-144]()

---

## ReplContext: Code Snippet Integration

[gui/src/context/ReplContext.tsx:1-40](), [gui/src/context/useRepl.ts:1-22]()

All three class inspection tabs use `useRepl()` to access `appendCode`. The `ReplContext` manages a string buffer stored in `localStorage` (key `igf:repl:content`) that feeds the REPL editor panel.

`appendCode(code: string)` appends the given code to the existing content, inserting a double newline separator if needed, and dispatches a `repl:content-added` DOM custom event so the REPL panel can scroll to the newly added content.

```mermaid
flowchart LR
    FruityDetail["FruityClassDetailTab\nobjc(target)\nappendCode(code)"] --> ReplCtx
    FruityBatch["FruityClassDetailTab\nBatch generate\ncodes.join()"] --> ReplCtx
    DroidDetail["DroidClassDetailTab\njava(target)\njavaBatch(cls, methods)\nappendCode(code)"] --> ReplCtx
    ReplCtx["ReplContext\nappendCode()\ncontent in localStorage\nigf:repl:content"] -->|"repl:content-added event"| REPLEditor["REPL Editor Panel\n(Monaco Editor)"]
```

Sources: [gui/src/context/ReplContext.tsx:25-33](), [gui/src/context/useRepl.ts:3-9]()

---

## Full Data and Interaction Flow

```mermaid
sequenceDiagram
    participant U as "User"
    participant Tab as "FruityClassDetailTab\n/ DroidClassDetailTab"
    participant RQ as "React Query Cache"
    participant WS as "Socket.IO /session"
    participant Agent as "classdump.inspect()\n/ classes.inspect()"
    participant Repl as "ReplContext.appendCode()"

    U->>Tab: "Open class panel (className)"
    Tab->>RQ: "useFruityQuery / useDroidQuery\n['classDetail', className]"
    RQ->>WS: "RPC: classdump.inspect(className)"
    WS->>Agent: "invoke module"
    Agent-->>WS: "ClassDetail / JavaClassDetail"
    WS-->>RQ: "result"
    RQ-->>Tab: "classInfo"
    Tab-->>U: "Renders methods, ivars, protocols/fields"

    U->>Tab: "Click Code button on method"
    Tab->>Tab: "objc(target) or java(target)"
    Tab->>Repl: "appendCode(generatedSnippet)"
    Repl-->>U: "REPL panel updated"

    U->>Tab: "Click Anchor / Hook button"
    Tab->>WS: "RPC: fruity.objc.swizzle(cls, sel)"
    WS->>Agent: "install hook"
    Agent-->>WS: "ok"
    Tab-->>U: "Navigate to hooks path"
```

Sources: [gui/src/components/tabs/FruityClassDetailTab.tsx:136-199](), [gui/src/components/tabs/DroidClassDetailTab.tsx:44-99](), [gui/src/context/ReplContext.tsx:25-33]()

---

## Summary of Key Functions and Components

| Symbol | File | Role |
|---|---|---|
| `inspect(name)` | `agent/src/fruity/modules/classdump.ts` | Returns `ClassDetail` from ObjC runtime |
| `inspect(name)` | `agent/src/droid/modules/classes.ts` | Returns `JavaClassDetail` via Java reflection |
| `FruityClassDetailTab` | `gui/src/components/tabs/FruityClassDetailTab.tsx` | iOS ObjC class detail panel |
| `FruityClassDumpTab` | `gui/src/components/tabs/FruityClassDumpTab.tsx` | iOS ObjC header generation panel |
| `DroidClassDetailTab` | `gui/src/components/tabs/DroidClassDetailTab.tsx` | Android Java class detail panel |
| `MethodRow` | `gui/src/components/tabs/FruityClassDetailTab.tsx` | Virtualized row renderer for ObjC methods |
| `ObjCTypeParser` | `gui/src/lib/codegen/header.ts` | Parses ObjC type encodings to C types |
| `header(info)` | `gui/src/lib/codegen/header.ts` | Generates `@interface ... @end` header text |
| `objc(target)` | `gui/src/lib/codegen/hookjs` | Generates a Frida ObjC hook snippet |
| `java(target)` | `gui/src/lib/codegen/hookjs` | Generates a single Frida Java hook snippet |
| `javaBatch(cls, methods)` | `gui/src/lib/codegen/hookjs` | Generates batch Frida Java hook snippets |
| `useRepl` / `appendCode` | `gui/src/context/useRepl.ts` | Appends generated code to the REPL editor |
| `ReplProvider` | `gui/src/context/ReplContext.tsx` | Context provider managing REPL buffer state |

---

# Page: Network Traffic Monitoring

# Network Traffic Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/droid/hooks/jni.ts](agent/src/droid/hooks/jni.ts)
- [agent/src/fruity/hooks/url/common.ts](agent/src/fruity/hooks/url/common.ts)
- [agent/src/fruity/hooks/url/connection.ts](agent/src/fruity/hooks/url/connection.ts)
- [agent/src/fruity/hooks/url/index.ts](agent/src/fruity/hooks/url/index.ts)
- [agent/src/fruity/hooks/url/lazy.ts](agent/src/fruity/hooks/url/lazy.ts)
- [agent/src/fruity/hooks/url/session.ts](agent/src/fruity/hooks/url/session.ts)
- [agent/src/fruity/hooks/url/websocket.ts](agent/src/fruity/hooks/url/websocket.ts)
- [drizzle/meta/_journal.json](drizzle/meta/_journal.json)
- [gui/src/components/panels/FruityUserHooksList.tsx](gui/src/components/panels/FruityUserHooksList.tsx)
- [gui/src/components/tabs/DroidClassDetailTab.tsx](gui/src/components/tabs/DroidClassDetailTab.tsx)
- [gui/src/components/tabs/FruityClassDetailTab.tsx](gui/src/components/tabs/FruityClassDetailTab.tsx)
- [gui/src/components/tabs/FruityClassDumpTab.tsx](gui/src/components/tabs/FruityClassDumpTab.tsx)
- [gui/src/components/tabs/FruityNSURLTab.tsx](gui/src/components/tabs/FruityNSURLTab.tsx)
- [gui/src/lib/codegen/header.ts](gui/src/lib/codegen/header.ts)
- [src/lib/schema.ts](src/lib/schema.ts)
- [src/lib/store/nsurl.ts](src/lib/store/nsurl.ts)
- [src/lib/store/privacy.ts](src/lib/store/privacy.ts)
- [src/relay.ts](src/relay.ts)
- [src/routes/data.ts](src/routes/data.ts)
- [src/session.ts](src/session.ts)
- [src/types.ts](src/types.ts)

</details>



This page documents how Grapefruit captures, relays, stores, and displays HTTP/HTTPS network traffic for both iOS and Android target applications. It covers the full pipeline: agent-side instrumentation, server relay, SQLite persistence, REST API, and the GUI tab. For the general event monitoring infrastructure (XPC, JNI, Flutter, Crypto), see [5.7](#5.7). For the backend data storage layer shared by all stores, see [4.3](#4.3).

---

## Overview

Grapefruit intercepts outbound network calls by hooking into platform networking APIs at the process level using Frida:

- **iOS** — hooks `NSURLSession`, `NSURLConnection`, and `NSURLSessionWebSocketTask` via the fruity agent.
- **Android** — hooks Java HTTP client libraries via the droid agent.

Captured events flow from the agent → server relay → SQLite store and simultaneously → the GUI over Socket.IO.

---

## NetworkEvent Types (iOS)

The iOS agent defines a union type `NetworkEvent` in [agent/src/fruity/hooks/url/common.ts:52-102]() that represents the lifecycle of a single HTTP request:

| Event type | Interface | When emitted |
|---|---|---|
| `requestWillBeSent` | `RequestWillBeSentEvent` | Task's `resume` is called; includes method, URL, headers, body |
| `responseReceived` | `ResponseReceivedEvent` | Response headers received; includes status code, MIME, response headers |
| `dataReceived` | `DataReceivedEvent` | Each chunk of response body received; carries `dataLength` |
| `loadingFinished` | `LoadingFinishedEvent` | Task completed successfully; may carry `hasBody` flag |
| `loadingFailed` | `LoadingFailedEvent` | Task failed; includes error string |
| `mechanism` | `MechanismEvent` | Identifies which hook path captured this request (e.g. `NSURLSessionDataTask (delegate: ...)`) |
| `webSocketSend` / `webSocketReceive` | `WebSocketMessageEvent` | WebSocket frame sent or received |

Each event carries a `requestId` (a UUID assigned by `nextRequestId()` from `NSUUID.UUID().UUIDString()`) and a `timestamp` (milliseconds since epoch).

The `emitNetworkEvent()` function in [agent/src/fruity/hooks/url/common.ts:115-121]() sends each event using Frida's `send()` with `subject: "nsurl"`. For `dataReceived` events, the raw bytes are passed as a binary attachment.

---

## iOS Agent Instrumentation

**Title: iOS Network Hook Entry Points**

```mermaid
graph TD
    start["start()"]
    hookResume["hookResume(klass)"]
    hookTaskCompletion["hookTaskCompletion(klass)"]
    hookSessionCreation["hookSessionCreation()"]
    hookSessionAsyncMethods["hookAsyncMethods() session.ts"]
    hookConnectionCreation["hookConnectionCreation()"]
    hookConnectionAsyncMethods["hookAsyncMethods() connection.ts"]
    hookWebSocketMethods["hookWebSocketMethods()"]

    start --> hookResume
    start --> hookTaskCompletion
    start --> hookSessionCreation
    start --> hookSessionAsyncMethods
    start --> hookConnectionCreation
    start --> hookConnectionAsyncMethods
    start --> hookWebSocketMethods

    hookResume --> |"attaches to __NSCFURLSessionTask\nNSURLSessionTask\n__NSCFLocalSessionTask"| resumeIMP["resume IMP"]
    hookTaskCompletion --> |"attaches to setState:"| stateIMP["setState: IMP"]
    hookSessionCreation --> |"intercepts sessionWithConfiguration:delegate:delegateQueue:"| sessionCtor["NSURLSession ctor"]
    hookSessionAsyncMethods --> |"intercepts dataTaskWith...\ndownloadTaskWith...\nuploadTaskWith..."| asyncTasks["completion handler tasks"]
    hookConnectionCreation --> |"intercepts initWithRequest:delegate:"| connCtor["NSURLConnection init"]
    hookWebSocketMethods --> |"sendMessage:completionHandler:\nreceiveMessageWithCompletionHandler:"| wsOps["WebSocket ops"]
```

Sources: [agent/src/fruity/hooks/url/index.ts:54-101](), [agent/src/fruity/hooks/url/session.ts](), [agent/src/fruity/hooks/url/connection.ts](), [agent/src/fruity/hooks/url/websocket.ts]()

### Hooking Strategies

There are three interception paths, all ultimately calling the `record*` helpers in `common.ts`:

**1. Delegate-based sessions** — `hookResume()` in [agent/src/fruity/hooks/url/session.ts:163-200]() intercepts every task's `resume` method. On enter, it reads the session's `delegate` and calls `hookDelegateClass()` from [agent/src/fruity/hooks/url/lazy.ts:13-38]() to hook the relevant `URLSession:dataTask:didReceive*:` and `URLSession:task:didCompleteWithError:` methods on the delegate class. Each method is hooked at most once (tracked in `hookedMethods` Set).

**2. Completion-handler-based tasks** — `hookAsyncMethods()` in [agent/src/fruity/hooks/url/session.ts:273-416]() intercepts the factory methods (`dataTaskWithRequest:completionHandler:`, etc.). The block pointer is copied to the heap so it has a stable address, then the block's `invoke` function pointer is hooked to capture the response when the handler fires.

**3. Fallback** — `hookTaskCompletion()` in [agent/src/fruity/hooks/url/session.ts:208-239]() hooks `setState:` on the task class. It only emits an event if the request's state has not already been cleaned up by a delegate or completion handler (checked via `hasRequestState()`).

### Request State Tracking

Each in-flight request has a `RequestState` entry in the `requestStates` Map in `common.ts`. Helper functions manage this:

- `getOrAssignTaskId(task)` — reads or assigns a UUID bound to the task via `ObjC.bind(task, { id })`
- `getRequestState(id)` / `removeRequestState(id)` — lifecycle management
- `hasRequestState(id)` — used by the fallback hook to avoid duplicate events

### Tap Lifecycle

The `start()` and `stop()` functions in [agent/src/fruity/hooks/url/index.ts:54-101]() are the public interface. `stop()` calls `.detach()` on all collected `InvocationListener` objects stored in the `hooks` array and clears lazy state.

---

## Server Relay

When the agent sends a message with `subject: "nsurl"`, the relay in [src/relay.ts:98-133]() handles it:

1. If the event is `dataReceived` and there is binary data attached, the `requestId` is added to `requestsWithBody`.
2. If the event is `loadingFinished` and the `requestId` is in `requestsWithBody`, the event is augmented with `hasBody: true` to signal that a response body attachment exists.
3. The event is forwarded to the GUI via `socket.emit("nsurl", event)`.
4. `stores.nsurl.upsert(event)` persists the event to SQLite.
5. If an attachment path is returned and binary data is present, `chainWrite()` appends the data chunk to the attachment file.

The `chainWrite()` function serializes writes per `requestId` using a `Map<string, Promise<void>>` to prevent concurrent file writes.

An identical pattern exists for Android HTTP under `subject: "http"`, emitting `socket.emit("droidHttp", event)` and calling `stores.http.upsert(event)`.

**Title: nsurl Event Relay Flow**

```mermaid
sequenceDiagram
    participant Agent as "Frida Agent (nsurl)"
    participant Relay as "src/relay.ts"
    participant NSURLStore as "NSURLStore.upsert()"
    participant FS as "Attachment File"
    participant Socket as "Socket.IO (nsurl event)"
    participant GUI as "FruityNSURLTab"

    Agent->>Relay: "send({subject:'nsurl', event, requestId}, data?)"
    Relay->>Socket: "socket.emit('nsurl', event)"
    Relay->>NSURLStore: "stores.nsurl.upsert(event)"
    NSURLStore-->>Relay: "attachmentPath"
    alt "dataReceived with binary data"
        Relay->>FS: "chainWrite(requestId, dir, path, buf, 'append')"
    end
    Socket->>GUI: "socket.on('nsurl', onNsurl)"
```

Sources: [src/relay.ts:98-133](), [src/types.ts:58-60]()

---

## Data Storage

### NSURLStore

`NSURLStore` in [src/lib/store/nsurl.ts:167-331]() manages the `nsurl_requests` table (defined in [src/lib/schema.ts:16-40]()).

Each row stores:
- `requestId` — the UUID identifying the request
- `data` — the full `CapturedRequest` object serialized as JSON
- `attachment` — filesystem path to the response body file
- `mime` — MIME type of the response

The `upsert(event)` method in [src/lib/store/nsurl.ts:177-240]():
1. Queries for an existing row by `(deviceId, identifier, requestId)`.
2. Deserializes the existing `CapturedRequest` JSON, or creates a new empty one.
3. Calls `merge(req, event)` to apply the event's data.
4. Inserts or updates the row using `onConflictDoUpdate`.
5. Returns the `attachment` path (used by the relay for file writes).

The `getAttachment(requestId)` method in [src/lib/store/nsurl.ts:269-288]() returns `{ path, mimeType }` for downloading the response body.

`rm()` in [src/lib/store/nsurl.ts:305-330]() deletes all rows and asynchronously unlinks attachment files.

### CapturedRequest shape

```
CapturedRequest {
  id, method, url,
  statusCode?, mimeType?, size,
  startTime, endTime?, duration?,
  requestHeaders, responseHeaders?,
  requestBody?, error?, mechanism?,
  isWebSocket?, wsMessages?,
  attachment?
}
```

Defined in [src/lib/store/nsurl.ts:19-38]().

### Android: HttpStore

The Android equivalent `HttpStore` follows the same interface pattern and serves the `http_requests` table defined in [src/lib/schema.ts:175-199](), with the same `upsert`, `query`, `getAttachment`, `count`, and `rm` methods.

Sources: [src/lib/store/nsurl.ts](), [src/lib/schema.ts:16-40](), [src/lib/schema.ts:175-199]()

---

## REST API Endpoints

The data routes in [src/routes/data.ts:284-458]() expose the following endpoints:

**Title: Network History API Routes**

```mermaid
graph LR
    subgraph "iOS (NSURLStore)"
        GN["GET /api/history/nsurl/:device/:identifier"]
        DN["DELETE /api/history/nsurl/:device/:identifier"]
        HARN["GET /api/history/nsurl/:device/:identifier/har"]
        ATN["GET /api/history/nsurl/:device/:identifier/attachment/:requestId"]
    end

    subgraph "Android (HttpStore)"
        GH["GET /api/history/http/:device/:identifier"]
        DH["DELETE /api/history/http/:device/:identifier"]
        HARH["GET /api/history/http/:device/:identifier/har"]
        ATH["GET /api/history/http/:device/:identifier/attachment/:requestId"]
    end

    GN --> NSURLStore1["NSURLStore.query()"]
    DN --> NSURLStore2["NSURLStore.rm()"]
    HARN --> HAR1["toHAR(requests)"]
    ATN --> NSURLStore3["NSURLStore.getAttachment()"]

    GH --> HttpStore1["HttpStore.query()"]
    DH --> HttpStore2["HttpStore.rm()"]
    HARH --> HAR2["toHAR(requests)"]
    ATH --> HttpStore3["HttpStore.getAttachment()"]
```

| Endpoint | Description |
|---|---|
| `GET /api/history/nsurl/:device/:identifier` | Paginated list (`limit`, `offset` params); returns `{ requests, total, limit, offset }` |
| `DELETE /api/history/nsurl/:device/:identifier` | Clears all records and attachment files |
| `GET /api/history/nsurl/:device/:identifier/har` | Exports all records as a HAR file; `Content-Disposition: attachment` |
| `GET /api/history/nsurl/:device/:identifier/attachment/:requestId` | Streams the response body file; sets correct `Content-Type` from stored MIME |
| `GET /api/history/http/:device/:identifier` | Same as above for Android |
| `DELETE /api/history/http/:device/:identifier` | Clears Android HTTP records |
| `GET /api/history/http/:device/:identifier/har` | HAR export for Android HTTP |
| `GET /api/history/http/:device/:identifier/attachment/:requestId` | Android response body download |

HAR export uses the `toHAR()` function imported from `src/lib/har.ts`. It generates a standard HAR 1.2 object from all `CapturedRequest` records.

Sources: [src/routes/data.ts:284-458]()

---

## GUI: FruityNSURLTab

`FruityNSURLTab` in [gui/src/components/tabs/FruityNSURLTab.tsx]() is the primary iOS network monitoring view.

### State Management

The component maintains an internal `Map<string, CapturedRequest>` called `requests` (React state). Events from Socket.IO are buffered through `pendingRef` (a `NSURLEvent[]`) and flushed into state via a 100ms `setTimeout` timer to avoid excessive re-renders on high-traffic applications.

```
pendingRef → timerRef (100ms) → flushPending() → setRequests(prev => Map merge)
```

The `handleEventPure()` function in [gui/src/components/tabs/FruityNSURLTab.tsx:126-207]() performs stateless event merging on the `Map` — each event type updates only the relevant fields of the `CapturedRequest` entry.

### Historical Data Loading

On mount, the component queries `GET /api/history/nsurl/:device/:identifier?limit=5000` via `useQuery` (React Query). The result is loaded into `requests` state in reverse order (oldest first, matching the natural append order).

```
staleTime: Infinity, gcTime: 0
```

This means historical data is fetched once per mount and not automatically re-fetched.

### Tap Control

The component reads the initial tap state via `fruity.taps.active("nsurl")` using `useFruityQuery`. The start/stop buttons call:

```
fruity.taps.start("nsurl")   // enables NSURLSession hooks
fruity.taps.stop("nsurl")    // detaches all NSURLSession hooks
```

The constant `TAP_ID = "nsurl"` is defined at [gui/src/components/tabs/FruityNSURLTab.tsx:43]().

### Request Detail Panel

Clicking a row opens a resizable detail panel with three tabs:

- **Request** — method, path, host, mechanism label, query parameters, request headers, request body. Includes `CopyAsButtons` which generates curl, fetch, or other format snippets via the `generate()` function from `gui/src/lib/codegen/nsurl`.
- **Response** — status code, response headers (with cookie parsing), response body rendered via `HttpResponseBodyView`. The body is fetched from `/api/history/nsurl/:device/:identifier/attachment/:requestId`.
- **Messages** (WebSocket only) — table of `WebSocketMessage` entries with direction arrows, message type, and content.

### UI Layout

```mermaid
graph TD
    FruityNSURLTab["FruityNSURLTab"]
    Toolbar["Toolbar\n(Start/Stop, Export HAR, Clear, Scroll-to-bottom)"]
    RequestList["Request List (ScrollArea + Table)\nmethod, url, status, mime, size, time"]
    DetailPanel["Detail Panel (ResizablePanel)"]
    RequestTab["Request tab\n(headers, body, CopyAsButtons)"]
    ResponseTab["Response tab\n(headers, HttpResponseBodyView)"]
    WsTab["Messages tab (WebSocket only)"]

    FruityNSURLTab --> Toolbar
    FruityNSURLTab --> RequestList
    RequestList --> |"click row"| DetailPanel
    DetailPanel --> RequestTab
    DetailPanel --> ResponseTab
    DetailPanel --> WsTab
```

Sources: [gui/src/components/tabs/FruityNSURLTab.tsx]()

---

## Full Pipeline Diagram

**Title: End-to-End Network Capture Flow**

```mermaid
graph TD
    subgraph "iOS App Process"
        NS["NSURLSession / NSURLConnection\n/ NSURLSessionWebSocketTask"]
        HookResume["hookResume()"]
        HookDelegate["hookDelegateClass()"]
        HookAsync["hookAsyncMethods()"]
        HookWS["hookWebSocketMethods()"]
        CommonTs["common.ts\nrecordRequestWillBeSent()\nrecordResponseReceived()\nrecordDataReceived()\nrecordLoadingFinished()\nrecordLoadingFailed()"]
        EmitNet["emitNetworkEvent()\nsend({subject:'nsurl',...}, data?)"]
    end

    subgraph "Backend (src/relay.ts)"
        RelayNsurl["case 'nsurl':\nrequestsWithBody tracking"]
        SocketEmit["socket.emit('nsurl', event)"]
        NSURLStoreUpsert["NSURLStore.upsert(event)"]
        ChainWrite["chainWrite()\n→ fs.appendFile(attachment)"]
    end

    subgraph "Backend (src/routes/data.ts)"
        ApiList["GET /history/nsurl/:device/:identifier"]
        ApiHar["GET /history/nsurl/.../har → toHAR()"]
        ApiAttach["GET /history/nsurl/.../attachment/:id"]
        ApiDelete["DELETE /history/nsurl/:device/:identifier"]
    end

    subgraph "GUI (FruityNSURLTab.tsx)"
        SocketOn["socket.on('nsurl', onNsurl)"]
        PendingRef["pendingRef[] → 100ms flush"]
        HandleEvent["handleEventPure(map, event)"]
        RequestState["Map<string, CapturedRequest>"]
        HistoryFetch["useQuery GET /history/nsurl/..."]
        TapControl["fruity.taps.start/stop('nsurl')"]
    end

    NS --> HookResume
    NS --> HookDelegate
    NS --> HookAsync
    NS --> HookWS
    HookResume --> CommonTs
    HookDelegate --> CommonTs
    HookAsync --> CommonTs
    HookWS --> CommonTs
    CommonTs --> EmitNet
    EmitNet --> RelayNsurl
    RelayNsurl --> SocketEmit
    RelayNsurl --> NSURLStoreUpsert
    RelayNsurl --> ChainWrite
    NSURLStoreUpsert --> |"nsurlRequests table"| ApiList
    NSURLStoreUpsert --> ApiHar
    ChainWrite --> |"attachment file"| ApiAttach
    SocketEmit --> SocketOn
    SocketOn --> PendingRef
    PendingRef --> HandleEvent
    HandleEvent --> RequestState
    HistoryFetch --> ApiList
    RequestState --> |"renders"| RequestState
    TapControl --> |"RPC"| HookResume
```

Sources: [agent/src/fruity/hooks/url/common.ts](), [src/relay.ts:98-133](), [src/lib/store/nsurl.ts](), [src/routes/data.ts:284-422](), [gui/src/components/tabs/FruityNSURLTab.tsx]()

---

## Android HTTP Monitoring

The Android agent emits events with `subject: "http"` and a different event schema (`HttpEvent` from `src/lib/store/http.ts`). The relay in [src/relay.ts:135-191]() handles this under `case "http"`, tracking `requestsWithBody` separately and emitting `socket.emit("droidHttp", event)`.

The event types for Android HTTP differ from the iOS `NSURLEvent` union. They use `type` fields such as `responseBody`, `responseBodyChunk`, `responseBodyEnd`, `callEnd`, `callFailed` rather than the Chrome DevTools Protocol-style `event` field used for iOS.

On the GUI side, a separate Android HTTP tab component (analogous to `FruityNSURLTab`) subscribes to `socket.on("droidHttp", ...)` and uses the `GET /api/history/http/:device/:identifier` endpoint for history and `GET /api/history/http/:device/:identifier/har` for export.

The `HttpStore` persists to the `http_requests` table ([src/lib/schema.ts:175-199]()), which has the same columns as `nsurlRequests`.

Sources: [src/relay.ts:135-191](), [src/lib/schema.ts:175-199](), [src/routes/data.ts:372-458](), [src/types.ts:60]()

---

# Page: Runtime Event Monitoring

# Runtime Event Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/fruity/hooks/privacy/misc.ts](agent/src/fruity/hooks/privacy/misc.ts)
- [drizzle/meta/_journal.json](drizzle/meta/_journal.json)
- [gui/src/components/shared/CryptoResultsView.tsx](gui/src/components/shared/CryptoResultsView.tsx)
- [gui/src/components/shared/HookResultsView.tsx](gui/src/components/shared/HookResultsView.tsx)
- [gui/src/components/shared/LogTable.tsx](gui/src/components/shared/LogTable.tsx)
- [gui/src/components/shared/XPCTreeView.tsx](gui/src/components/shared/XPCTreeView.tsx)
- [gui/src/components/tabs/DroidJNITab.tsx](gui/src/components/tabs/DroidJNITab.tsx)
- [gui/src/components/tabs/FlutterMethodChannelsTab.tsx](gui/src/components/tabs/FlutterMethodChannelsTab.tsx)
- [gui/src/components/tabs/FruityXPCTab.tsx](gui/src/components/tabs/FruityXPCTab.tsx)
- [gui/src/components/tabs/PrivacyTab.tsx](gui/src/components/tabs/PrivacyTab.tsx)
- [gui/src/components/tabs/XCPrivacyTab.tsx](gui/src/components/tabs/XCPrivacyTab.tsx)
- [gui/src/hooks/useLogStream.ts](gui/src/hooks/useLogStream.ts)
- [gui/src/lib/features.ts](gui/src/lib/features.ts)
- [gui/src/lib/format.ts](gui/src/lib/format.ts)
- [src/lib/schema.ts](src/lib/schema.ts)
- [src/lib/store/privacy.ts](src/lib/store/privacy.ts)
- [src/relay.ts](src/relay.ts)
- [src/routes/data.ts](src/routes/data.ts)
- [src/session.ts](src/session.ts)
- [src/types.ts](src/types.ts)

</details>



This page covers the set of GUI tabs and supporting infrastructure that capture and display runtime events from a live Frida session: XPC/NSXPC messages, JNI calls, Flutter method channel traffic, cryptographic operations, pre-built hook groups, and privacy-sensitive API accesses. All of these tabs share a common data pipeline built on the `useLogStream` hook and the `LogTable` component.

For network request monitoring (NSURLSession / Android HTTP), see page [5.6](#5.6). For the hook system that lets users define custom ObjC/native hooks, see page [6.1.4](#6.1.4). For the backend store implementations, see page [4.3](#4.3).

---

## System Overview

The monitoring tabs are display surfaces sitting at the end of a pipeline that starts in the Frida agent and ends in the browser. The relay layer on the server fans out events to both the Socket.IO connection (live streaming) and SQLite (persistence).

**Event pipeline diagram**

```mermaid
flowchart LR
    subgraph "Agent (iOS/Android)"
        A["Frida hook\n(tap module)"]
        B["send(subject, payload)"]
        A --> B
    end

    subgraph "Server (src/relay.ts)"
        C["script.message.connect()"]
        D["socket.emit(event, ...)"]
        E["store.append(event)"]
        C --> D
        C --> E
    end

    subgraph "Storage (SQLite)"
        F["XPCStore / JNIStore\nFlutterStore / CryptoStore\nHookStore / PrivacyStore"]
        E --> F
    end

    subgraph "GUI"
        G["useLogStream hook"]
        H["LogTable / react-window List"]
        G --> H
    end

    B --> C
    D -->|"Socket.IO /session"| G
    F -->|"GET /api/history/*"| G
```

Sources: [src/relay.ts:67-271](), [gui/src/hooks/useLogStream.ts:1-155](), [gui/src/components/shared/LogTable.tsx:1-151]()

---

## The `useLogStream` Hook

`useLogStream` is defined in [gui/src/hooks/useLogStream.ts]() and is used by every monitoring tab except `FruityXPCTab` (which implements the same pattern manually). It combines:

1. **History fetch** — a React Query `useQuery` call to `GET /api/{path}/{device}/{identifier}?limit={limit}` on mount.
2. **Live Socket.IO subscription** — attaches a handler on the named Socket.IO event. Incoming events are pushed into a `pendingRef` buffer and flushed on a configurable throttle interval (default 100 ms) to avoid excessive React renders.
3. **Capped buffer** — the merged array is trimmed to `max` entries (default 8000) when flushed.
4. **Clear mutation** — a `useMutation` that calls `DELETE /api/{path}/{device}/{identifier}` and resets local state.

**useLogStream data flow**

```mermaid
sequenceDiagram
    participant "Component" as Comp
    participant "useLogStream" as ULS
    participant "REST API" as API
    participant "Socket.IO" as Sock

    Comp->>ULS: "mount / device change"
    ULS->>API: "GET /api/{path}/{device}/{identifier}"
    API-->>ULS: "{ [key]: records[] }"
    ULS->>ULS: "fromRecord() → setEntries()"

    Sock-->>ULS: "emit(event, ...args)"
    ULS->>ULS: "fromEvent() → pendingRef.push()"
    ULS->>ULS: "setTimeout(flushPending, throttle)"
    ULS->>ULS: "setEntries(prev + incoming, max cap)"

    Comp->>ULS: "clear()"
    ULS->>API: "DELETE /api/{path}/{device}/{identifier}"
    API-->>ULS: "204"
    ULS->>ULS: "setEntries([])"
```

Sources: [gui/src/hooks/useLogStream.ts:23-155]()

### Configuration interface

```
UseLogStreamConfig<TEntry>
  event       string            Socket.IO event name to listen on
  path        string            REST path segment after /api/
  key         string            JSON property name in history response
  limit       number            max records to fetch (default 5000)
  fromRecord  (record, id) => TEntry   maps a history JSON record to a display entry
  fromEvent   (id, ...args) => TEntry | null   maps a live socket payload to a display entry
  max         number            max in-memory entries (default 8000)
  throttle    number            flush interval in ms (default 100)
  enabled     boolean           gate for the history query
```

Returning `null` from `fromEvent` suppresses the entry (used in `HookResultsView` to drop `crypto` category events from the general hook stream).

Sources: [gui/src/hooks/useLogStream.ts:11-21]()

---

## The `LogTable` Component

`LogTable` in [gui/src/components/shared/LogTable.tsx]() is the shared virtualized table used by most monitoring tabs. It wraps `@tanstack/react-table` for column definitions and `@tanstack/react-virtual` for row virtualization.

| Prop | Type | Purpose |
|---|---|---|
| `data` | `T[]` | Row data; `T` must have an `id: number` field |
| `columns` | `ColumnDef<T>[]` | Column definitions |
| `selectedId` | `number \| null` | Highlighted row ID |
| `onSelect` | `(id) => void` | Row click callback |
| `scrollRef` | `RefObject<HTMLDivElement>` | Optional external scroll container ref |

Row height is fixed at 32 px (`ROW_HEIGHT = 32`). Keyboard navigation with `ArrowUp`/`ArrowDown` is supported and calls `rowVirtualizer.scrollToIndex` to keep the selected row visible.

Sources: [gui/src/components/shared/LogTable.tsx:10-151]()

---

## Tap Lifecycle

Several monitors require the user to explicitly start and stop interception. The server-side agent exposes a `taps` RPC namespace. The GUI calls `api.taps.start(TAP_ID)` and `api.taps.stop(TAP_ID)` via the typed RPC proxy, and tracks the active state in a local `useState`.

**Tap start/stop sequence**

```mermaid
sequenceDiagram
    participant "ToggleButton" as Btn
    participant "fruity/droid (RPC)" as RPC
    participant "Frida Agent" as Agent
    participant "Socket.IO" as Sock

    Btn->>RPC: "taps.start(TAP_ID)"
    RPC->>Agent: "invoke('taps', 'start', [TAP_ID])"
    Agent-->>RPC: "ok"
    RPC-->>Btn: "resolved"
    Btn->>Btn: "setIsActive(true)"

    Agent->>Sock: "send({ subject: TAP_ID, ...event })"
    Sock-->>Btn: "socket.emit(TAP_ID, event)"
```

The initial active state is fetched with `api.taps.active(TAP_ID)` via `useQuery` when the session is ready. The state is reset to `false` whenever `device` or `identifier` changes.

Sources: [gui/src/components/tabs/FlutterMethodChannelsTab.tsx:159-220](), [gui/src/components/tabs/DroidJNITab.tsx:155-203](), [gui/src/components/tabs/PrivacyTab.tsx:232-280]()

---

## Individual Monitor Tabs

### `FruityXPCTab` — iOS XPC/NSXPC Monitor

**File:** [gui/src/components/tabs/FruityXPCTab.tsx]()  
**Feature key:** `xpc` (fruity:app, fruity:daemon)  
**Socket.IO event:** `xpc`  
**History endpoint:** `GET /api/history/xpc/:device/:identifier`

This tab does not use `useLogStream`. It manages two independent state arrays—`xpcEntries` and `nsxpcEntries`—because XPC and NSXPC messages have fundamentally different structures and are displayed in separate sub-tabs.

The tab distinguishes message types using the `isNSXPCMessage()` type guard from [gui/src/lib/rpc.ts](). An NSXPC message has a `sel` field (ObjC selector). XPC messages are plain `XPCNode` trees.

**Internal data types:**

| Type | Key fields |
|---|---|
| `XPCEntry` | `dir`, `name` (service name), `peer` (PID), `message: XPCNode`, `backtrace?` |
| `NSXPCEntry` | `dir`, `name`, `peer`, `sel`, `args: string[]`, `description`, `backtrace?` |
| `XPCHistoryLog` | Persisted shape from `/api/history/xpc` |

The throttle is implemented inline with `pendingXpcRef`, `pendingNsxpcRef`, and a `timerRef` using `THROTTLE_MS = 100`. The maximum per-list is `MAX_ENTRIES = 8000`.

**`XPCTreeView` component:** [gui/src/components/shared/XPCTreeView.tsx]() renders an `XPCNode` as a collapsible tree, with type-specific color classes for `string`, `bool`, `int64`, `uuid`, `data`, `fd`, `date`, `null`, `error` leaf types. Dictionaries and arrays are expandable; nodes at depth < 3 are expanded by default.

Sources: [gui/src/components/tabs/FruityXPCTab.tsx:33-624](), [gui/src/components/shared/XPCTreeView.tsx:1-203]()

---

### `JNITab` — Android JNI Tracer

**File:** [gui/src/components/tabs/DroidJNITab.tsx]()  
**Feature key:** `jni` (droid:app, droid:daemon)  
**TAP_ID:** `"jni"`  
**Socket.IO event:** `jni`  
**History endpoint:** `GET /api/history/jni/:device/:identifier`

Displays JNI calls made by the running Android process. Uses `useLogStream` with `mapHistory` and `mapSocket` adapters.

**`JNIEntry` shape:**

| Field | Description |
|---|---|
| `type` | `"trace"` or `"load"` (library load event) |
| `method` | JNI method name |
| `callType` | `"JNIEnv"` or `"JavaVM"` |
| `threadId` | OS thread ID |
| `args` | String-serialized arguments |
| `ret` | String-serialized return value |
| `backtrace?` | Array of stack frame strings |
| `library?` | Populated for `type === "load"` |

The detail panel shows all fields plus a formatted backtrace. The filter input searches across `method`, `args`, and `library`.

Sources: [gui/src/components/tabs/DroidJNITab.tsx:1-390]()

---

### `FlutterMethodChannelsTab` — Flutter Channel Monitor

**File:** [gui/src/components/tabs/FlutterMethodChannelsTab.tsx]()  
**Feature key:** `flutterChannels` (fruity:app, droid:app)  
**TAP_ID:** `"flutter"`  
**Socket.IO event:** `flutter`  
**History endpoint:** `GET /api/history/flutter/:device/:identifier`

Monitors Flutter method channel and event channel traffic bidirectionally (Dart → Native, Native → Dart). Uses `useLogStream`.

Before showing controls, the tab first queries `api.taps.available("flutter")` to confirm Flutter is detected in the process. If `flutterAvailable` is false or still loading, Start/Stop are disabled.

**`FlutterEntry` shape:**

| Field | Description |
|---|---|
| `type` | `"method"`, `"event"`, or `"message"` |
| `channel` | Flutter channel name string |
| `method` | Method or event name |
| `direction` | `"dart"` (→ Native) or `"native"` (→ Dart) |
| `event.args` | Arbitrary payload (previewed inline) |
| `event.result` | Return value (shown in detail pane) |

Direction filter checkboxes (`showDart`, `showNative`) and a search input filter the `entries` array via `useMemo`.

Sources: [gui/src/components/tabs/FlutterMethodChannelsTab.tsx:1-392]()

---

### `CryptoResultsView` — Crypto API Monitor

**File:** [gui/src/components/shared/CryptoResultsView.tsx]()  
**Feature key:** displayed inside the "Crypto" panel  
**Socket.IO event:** `crypto`  
**History endpoint:** `GET /api/history/crypto/:device/:identifier`

Monitors cryptographic API calls. Unlike the other tabs, individual sub-groups are toggled via `api.crypto.start(groupId)` / `api.crypto.stop(groupId)` rather than a single tap.

**Platform-specific groups:**

| Platform | Groups |
|---|---|
| iOS (fruity) | `cccrypt`, `x509`, `hash`, `hmac` |
| Android (droid) | `cipher`, `pbkdf`, `keygen` |

The status of each group is fetched with `api.crypto.status()` on mount. Each group has its own `Switch` toggle.

`CryptoResultsView` uses `useLogStream` with `max: 10000`. Unlike `LogTable`, it uses `react-window`'s `List` for virtualization with `ROW_HEIGHT = 32`, and supports auto-scroll behaviour tracked by `autoScroll` state.

**Detail panel tabs:**

| Tab | Condition | Content |
|---|---|---|
| `detail` | always | symbol, direction, extra fields |
| `hexdump` | `data` present | `formatHexDump(buffer)` output |
| `backtrace` | `backtrace` present | stack frames |

The `data` field (raw bytes from the crypto call) is transmitted as a binary Socket.IO message and stored as a `blob` in the `crypto` table ([src/lib/schema.ts:201-220]()). When loaded from history, it arrives as a base64 string and is decoded with `base64ToArrayBuffer`.

Sources: [gui/src/components/shared/CryptoResultsView.tsx:1-500](), [src/lib/schema.ts:201-220]()

---

### `HookResultsView` — Hook Event Log

**File:** [gui/src/components/shared/HookResultsView.tsx]()  
**Socket.IO event:** `hook`  
**History endpoint:** `GET /api/hooks/:device/:identifier`

Displays events fired by the pre-built hook groups (pasteboard, fileops, deviceid, biometric, sqlite, firebase). Uses `useLogStream` with `max: 10000`.

Crypto-category events are explicitly filtered out: both `mapHistory` and `mapSocket` return `null` when `record.category === "crypto"`. This avoids double-displaying entries that also appear in `CryptoResultsView`.

**`HookEntry` shape:**

| Field | Source |
|---|---|
| `message.category` | Hook group name (drives `CategoryIcon`) |
| `message.symbol` | Hooked symbol name |
| `message.dir` | `"enter"` or `"leave"` |
| `message.line` | Human-readable summary string |
| `message.backtrace?` | Stack frames |

The summary field is displayed in a `SummaryPopover` (click-to-expand with copy button). The backtrace is shown in a `StackTracePopover`. Both use `@radix-ui/react-popover` via the `Popover` component.

The list renders with `react-window`'s `List`, auto-scrolling when new entries arrive and the scroll position is near the bottom.

Sources: [gui/src/components/shared/HookResultsView.tsx:1-362]()

---

### `PrivacyTab` — Privacy API Monitor

**File:** [gui/src/components/tabs/PrivacyTab.tsx]()  
**Feature key:** `privacy` (fruity:app, fruity:daemon, droid:app)  
**TAP_ID:** `"privacy"`  
**Socket.IO event:** `privacy`  
**History endpoint:** `GET /api/history/privacy/:device/:identifier`

Monitors accesses to privacy-sensitive system APIs (camera, microphone, location, health, Bluetooth, HomeKit, etc.). Uses `useLogStream`.

**Severity levels and display:**

| Severity | Badge color class |
|---|---|
| `critical` | Red |
| `medium` | Amber |
| `low` | Green |
| `informative` | Blue |

Severity filter buttons in the toolbar toggle a `Set<PrivacySeverity>` (`enabledSeverities`), and counts per severity are computed via `useMemo` over `entries`.

**Category icons** map `PrivacyCategory` string values to Lucide icons: `microphone → Mic`, `camera → Camera`, `location → MapPin`, `health → Heart`, `photos → Image`, `motion_sensors → Activity`, `bluetooth → Bluetooth`, `wifi → Wifi`, `game_center → Gamepad2`, `homekit → Home`, `safetykit → ShieldAlert`, `sensorkit → Radar`, `activity_recognition → Footprints`, `usage_stats → BarChart3`.

Sources: [gui/src/components/tabs/PrivacyTab.tsx:1-531]()

---

## Feature Registration

All monitoring tabs are registered in [gui/src/lib/features.ts]() as `PanelFeature` entries. Only entries matching the current `platform:mode` key are displayed in the sidebar.

**Panel features by platform:mode**

```mermaid
graph TD
    subgraph "fruity:app"
        FA1["xpc_tab → xpc"]
        FA2["flutter_channels_tab → flutterChannels"]
        FA3["privacy_tab → privacy"]
        FA4["nsurl_tab → nsurl"]
    end

    subgraph "fruity:daemon"
        FD1["xpc_tab → xpc"]
        FD2["privacy_tab → privacy"]
        FD3["nsurl_tab → nsurl"]
    end

    subgraph "droid:app"
        DA1["jni_trace_tab → jni"]
        DA2["flutter_channels_tab → flutterChannels"]
        DA3["privacy_tab → privacy"]
    end

    subgraph "droid:daemon"
        DD1["jni_trace_tab → jni"]
    end
```

Note: `CryptoResultsView` and `HookResultsView` are rendered as sub-views within the hooks panel, not as standalone `PanelFeature` entries.

Sources: [gui/src/lib/features.ts:114-282]()

---

## Backend: Relay and Persistence

When the agent emits an event via Frida's `send()`, the server-side `setup()` function in [src/relay.ts:32-278]() handles it in the `script.message.connect()` handler. For each relevant subject, it:

1. Calls `socket.emit(event, payload)` to forward to the browser in real time.
2. Calls `store.append(payload)` to persist to SQLite.

**Relay routing table**

| Agent `subject` | `socket.emit(event)` | Store method |
|---|---|---|
| `"xpc"` | `xpc` | `stores.xpc.append(event)` |
| `"jni"` | `jni` | `stores.jni.append(event)` |
| `"flutter"` | `flutter` | `stores.flutter.append(event)` |
| `"crypto"` | `crypto` | `stores.crypto.append(msg, data)` |
| `"hook"` | `hook` | `stores.hooks.append(msg)` |
| `"privacy"` | `privacy` | `stores.privacy.append(msg)` |

Sources: [src/relay.ts:193-236]()

### Store and Schema Mapping

Each event type has a corresponding Drizzle table and store class:

| Event | Table | Store class | File |
|---|---|---|---|
| `xpc` | `xpc_logs` | `XPCStore` | `src/lib/store/xpc.ts` |
| `jni` | `jni` | `JNIStore` | `src/lib/store/jni.ts` |
| `flutter` | `flutter` | `FlutterStore` | `src/lib/store/flutter.ts` |
| `crypto` | `crypto` | `CryptoStore` | `src/lib/store/crypto.ts` |
| `hook` | `hooks` | `HookStore` | `src/lib/store/hooks.ts` |
| `privacy` | `privacy` | `PrivacyStore` | `src/lib/store/privacy.ts` |

Sources: [src/lib/schema.ts:42-174]()

### REST Endpoints

History is served and cleared by the `createHistoryRoutes` factory in [src/routes/data.ts:38-104](). Each route pair is instantiated with a path, store constructor, response key, default limit, and optional extra query parameters for filtering.

| Endpoint | Method | Extra filters | Default limit |
|---|---|---|---|
| `/api/history/xpc/:device/:id` | GET/DELETE | `protocol` | 5000 |
| `/api/history/jni/:device/:id` | GET/DELETE | `method` | 5000 |
| `/api/history/flutter/:device/:id` | GET/DELETE | — | 5000 |
| `/api/history/crypto/:device/:id` | GET/DELETE | — | 1000 |
| `/api/hooks/:device/:id` | GET/DELETE | `category` | 1000 |
| `/api/history/privacy/:device/:id` | GET/DELETE | `category`, `severity` | 1000 |

Sources: [src/routes/data.ts:106-217](), [src/routes/data.ts:279-461]()

---

## Component and Data Flow Diagram

```mermaid
graph TD
    subgraph "GUI tabs"
        XPC["FruityXPCTab\n(FruityXPCTab.tsx)"]
        JNI["JNITab\n(DroidJNITab.tsx)"]
        FLT["FlutterMethodChannelsTab\n(FlutterMethodChannelsTab.tsx)"]
        CRY["CryptoResultsView\n(CryptoResultsView.tsx)"]
        HOK["HookResultsView\n(HookResultsView.tsx)"]
        PRI["PrivacyTab\n(PrivacyTab.tsx)"]
    end

    subgraph "Shared hooks / components"
        ULS["useLogStream\n(useLogStream.ts)"]
        LT["LogTable\n(LogTable.tsx)"]
        XTV["XPCTreeView\n(XPCTreeView.tsx)"]
        RW["react-window List"]
    end

    subgraph "Transport"
        SC["socket (SessionContext)"]
        API["fetch /api/*"]
    end

    JNI --> ULS
    FLT --> ULS
    CRY --> ULS
    HOK --> ULS
    PRI --> ULS
    ULS --> SC
    ULS --> API
    JNI --> LT
    FLT --> LT
    PRI --> LT
    XPC --> LT
    XPC --> XTV
    CRY --> RW
    HOK --> RW
```

Sources: [gui/src/hooks/useLogStream.ts](), [gui/src/components/shared/LogTable.tsx](), [gui/src/components/shared/XPCTreeView.tsx](), [gui/src/components/tabs/FruityXPCTab.tsx](), [gui/src/components/tabs/DroidJNITab.tsx](), [gui/src/components/tabs/FlutterMethodChannelsTab.tsx](), [gui/src/components/shared/CryptoResultsView.tsx](), [gui/src/components/shared/HookResultsView.tsx](), [gui/src/components/tabs/PrivacyTab.tsx]()

---

# Page: Data Viewers

# Data Viewers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/scripts/monaco.ts](agent/scripts/monaco.ts)
- [agent/src/droid/modules/lsof.ts](agent/src/droid/modules/lsof.ts)
- [agent/src/droid/tests.ts](agent/src/droid/tests.ts)
- [agent/src/fruity/tests.ts](agent/src/fruity/tests.ts)
- [gui/src/components/tabs/DroidKeystoreTab.tsx](gui/src/components/tabs/DroidKeystoreTab.tsx)
- [gui/src/components/tabs/DroidProvidersTab.tsx](gui/src/components/tabs/DroidProvidersTab.tsx)
- [gui/src/components/tabs/FontPreviewTab.tsx](gui/src/components/tabs/FontPreviewTab.tsx)
- [gui/src/components/tabs/FruityBinaryCookieTab.tsx](gui/src/components/tabs/FruityBinaryCookieTab.tsx)
- [gui/src/components/tabs/FruityKeychainTab.tsx](gui/src/components/tabs/FruityKeychainTab.tsx)
- [gui/src/components/tabs/FruityUserDefaultsTab.tsx](gui/src/components/tabs/FruityUserDefaultsTab.tsx)
- [gui/src/components/tabs/HexPreviewTab.tsx](gui/src/components/tabs/HexPreviewTab.tsx)
- [gui/src/components/tabs/InfoPlistInsights.tsx](gui/src/components/tabs/InfoPlistInsights.tsx)
- [gui/src/components/tabs/SQLiteEditorTab.tsx](gui/src/components/tabs/SQLiteEditorTab.tsx)
- [gui/src/components/tabs/TextEditorTab.tsx](gui/src/components/tabs/TextEditorTab.tsx)
- [scripts/skills.ts](scripts/skills.ts)
- [skills/.gitkeep](skills/.gitkeep)

</details>



This page documents the specialized data viewer and editor tabs within the Grapefruit GUI workspace. These tabs expose structured application data — SQLite databases, keychain items, HTTP cookies, NSUserDefaults, Android Keystore entries, and raw file bytes — directly from the target process. For information about how tabs are opened and managed within the workspace panel system, see page [5.1](). For file browsing (which triggers many of these viewers), see page [5.3]().

---

## Overview

Data viewer tabs sit inside the DockviewReact workspace and are opened via `openSingletonPanel` or `openFilePanel` dispatches (see page [5.1]()). Each tab reads from one of two sources:

- **Agent RPC** — calls forwarded through `fruity` or `droid` handles from `SessionContext`
- **HTTP download** — fetches directly from `/api/download/:device/:pid?path=...`

The tabs are platform-specific unless noted otherwise.

**Data Flow Diagram: Data Viewers in the System**

```mermaid
graph TD
    subgraph GUI["GUI (React)"]
        SQLiteEditorTab["SQLiteEditorTab"]
        FruityKeychainTab["FruityKeychainTab"]
        FruityBinaryCookieTab["FruityBinaryCookieTab"]
        FruityUserDefaultsTab["FruityUserDefaultsTab"]
        HexPreviewTab["HexPreviewTab"]
        FontPreviewTab["FontPreviewTab"]
        TextEditorTab["TextEditorTab"]
        DroidKeystoreTab["DroidKeystoreTab"]
        DroidProvidersTab["DroidProvidersTab"]
    end

    subgraph RPC["Agent RPC via SessionContext"]
        fruity["fruity handle\n(AsyncFruityRPC)"]
        droid["droid handle\n(AsyncDroidRPC)"]
    end

    subgraph HTTP["HTTP Server"]
        download["/api/download/:device/:pid"]
    end

    subgraph Agent["Frida Agent"]
        sqlite_mod["sqlite module"]
        keychain_mod["keychain module"]
        cookies_mod["cookies module"]
        userdefaults_mod["userdefaults module"]
        keystore_mod["keystore module"]
        provider_mod["provider module"]
        fs_mod["fs module (preview)"]
    end

    SQLiteEditorTab -->|"sqlite.tables / sqlite.dump"| fruity
    SQLiteEditorTab -->|"sqlite.tables / sqlite.dump"| droid
    FruityKeychainTab -->|"keychain.list / keychain.remove"| fruity
    FruityBinaryCookieTab -->|"cookies.list / cookies.update / cookies.remove"| fruity
    FruityUserDefaultsTab -->|"userdefaults.enumerate / update / remove"| fruity
    DroidKeystoreTab -->|"keystore.aliases / keystore.info"| droid
    DroidProvidersTab -->|"provider.list / provider.query"| droid
    TextEditorTab -->|"fs.preview"| fruity
    TextEditorTab -->|"fs.preview"| droid

    HexPreviewTab -->|"GET binary"| download
    FontPreviewTab -->|"GET font"| download

    fruity --> sqlite_mod
    fruity --> keychain_mod
    fruity --> cookies_mod
    fruity --> userdefaults_mod
    fruity --> fs_mod
    droid --> sqlite_mod
    droid --> keystore_mod
    droid --> provider_mod
```

Sources: [gui/src/components/tabs/SQLiteEditorTab.tsx:1-174](), [gui/src/components/tabs/FruityKeychainTab.tsx:1-100](), [gui/src/components/tabs/FruityBinaryCookieTab.tsx:1-80](), [gui/src/components/tabs/FruityUserDefaultsTab.tsx:1-110](), [gui/src/components/tabs/HexPreviewTab.tsx:1-81](), [gui/src/components/tabs/FontPreviewTab.tsx:1-60](), [gui/src/components/tabs/TextEditorTab.tsx:1-100](), [gui/src/components/tabs/DroidKeystoreTab.tsx:1-100](), [gui/src/components/tabs/DroidProvidersTab.tsx:1-80]()

---

## Tab Summary

| Component | Platform | Data Source | Writable |
|-----------|----------|-------------|----------|
| `SQLiteEditorTab` | iOS + Android | `sqlite.tables` / `sqlite.dump` | No |
| `FruityKeychainTab` | iOS | `keychain.list` / `keychain.remove` | Delete only |
| `FruityBinaryCookieTab` | iOS | `cookies.list` / `cookies.update` / `cookies.remove` | Yes |
| `FruityUserDefaultsTab` | iOS | `userdefaults.enumerate` / `update` / `remove` | Yes |
| `HexPreviewTab` | iOS + Android | `/api/download` HTTP | No |
| `TextEditorTab` | iOS + Android | `fs.preview` via RPC | No |
| `FontPreviewTab` | iOS + Android | `/api/download` HTTP | No |
| `DroidKeystoreTab` | Android | `keystore.aliases` / `keystore.info` | No |
| `DroidProvidersTab` | Android | `provider.list` / `provider.query` | No |

---

## SQLiteEditorTab

**File:** [gui/src/components/tabs/SQLiteEditorTab.tsx]()

**Params interface:**
```ts
interface SQLiteEditorTabParams {
  path: string;
}
```

This tab opens any SQLite database file on the target device by absolute path. It works for both iOS (`fruity.sqlite`) and Android (`droid.sqlite`), selected by checking `platform` from `useSession`.

**Layout:** A horizontal `ResizablePanelGroup` (`autoSaveId="sqlite-editor"`) with two panels:

- **Left panel (30%)** — searchable table name list. Calls `sqlite.tables(fullPath)` via `useQuery`. A text `Input` filters the list client-side.
- **Right panel (70%)** — data grid. Clicking a table name calls `sqlite.dump(fullPath, tableName)` via `useMutation`, returning a `DumpResult`.

**`DumpResult` structure** (from `@agent/common/sqlite`):

| Field | Type | Description |
|-------|------|-------------|
| `header` | `Array<{name: string, type: string}>` | Column names and declared SQL types |
| `data` | `Array<Array<unknown>>` | Row data as 2D array, column-indexed |

NULL values are rendered as the string `"NULL"`.

Query behavior:
- `useQuery` with `staleTime: 0, gcTime: 0` — always refetches on mount, no cache.
- `useMutation` for the dump — triggered on row click, disables the table list during loading.

Sources: [gui/src/components/tabs/SQLiteEditorTab.tsx:25-174]()

---

## FruityKeychainTab

**File:** [gui/src/components/tabs/FruityKeychainTab.tsx]()

Displays iOS keychain items returned by `fruity.keychain.list(withBiometricId)`. The `withBiometricId` boolean is toggled by a checkbox in the toolbar; changing it triggers a new query with a different `queryKey`.

**Data type:** `KeyChainItem` (from `@agent/fruity/modules/keychain`)

**Column layout** (TanStack Table with `enableColumnResizing`):

| Column key | Description |
|------------|-------------|
| `service` | Service identifier |
| `account` | Account name |
| `label` | Human-readable label |
| `entitlementGroup` | Keychain access group |
| `prot` | Protection class (filterable) |
| `clazz` | Item class (filterable) |
| `acl` | Access control list |
| (expand) | Chevron for expandable row |
| (actions) | Delete button |

**Row expansion:** Clicking a row toggles it open to show a formatted hex dump of `item.raw` (base64 decoded in the browser by `hexDump()`). The expanded sub-row also provides:
- **Download** — decodes `item.raw` from base64, creates a `Blob`, and triggers a browser download named `{service}-{account}.bin`.
- **Copy** — decodes to UTF-8 and copies to clipboard via `navigator.clipboard.writeText`.

**Filtering:** `prot` and `clazz` columns have in-header `Popover` filter dropdowns with `Checkbox` items. The `filteredItems` memo applies both filters. `clearFilters` resets both `Set` states.

**Expand/Collapse All:** The toolbar has `expandAll` and `collapseAll` buttons that directly manipulate the TanStack Table `ExpandedState`.

Sources: [gui/src/components/tabs/FruityKeychainTab.tsx:83-600]()

---

## FruityBinaryCookieTab

**File:** [gui/src/components/tabs/FruityBinaryCookieTab.tsx]()

Reads and mutates iOS HTTP cookies from `NSHTTPCookieStorage` via the `fruity.cookies` module.

**Data type:** `Cookie` (from `@agent/fruity/modules/cookies`)  
**Predicate type:** `CookiePredicate` — `{ name, domain, path }` — used to target a specific cookie.

**Column layout:**

| Column key | Editable |
|------------|----------|
| `domain` | No |
| `name` | No |
| `value` | Yes (inline `Input`) |
| `expiresDate` | Yes (calendar + time `Popover`) |
| `path` | No |
| `isSecure` | No |
| `isHTTPOnly` | No |
| `isSessionOnly` | No |
| actions | Delete |

**Editing mechanics:**

- **Value:** Clicking the value cell enters editing mode, displaying an `Input` pre-filled with `cookie.value`. Enter/Escape confirm/cancel. Save calls `fruity.cookies.update(predicate, "value", editValue)`.
- **Expires:** Clicking the date cell opens a `Popover` with a `Calendar` component and a `<input type="time">`. Save calls `fruity.cookies.update(predicate, "expiresDate", timestamp)`.

**Toolbar actions:**
- `refetch` — re-runs `fruity.cookies.list()`.
- **Clear** — calls `fruity.cookies.clear()` (behind a confirmation dropdown).
- **Remove** — per-row delete calls `fruity.cookies.remove(predicate)`.

All mutations invalidate the `["cookies"]` query key via `useQueryClient`.

Sources: [gui/src/components/tabs/FruityBinaryCookieTab.tsx:45-567]()

---

## FruityUserDefaultsTab

**File:** [gui/src/components/tabs/FruityUserDefaultsTab.tsx]()

Displays the NSUserDefaults dictionary from `fruity.userdefaults.enumerate()`, which returns a `Record<string, UserDefaultsEntry>`. The component reshapes this to `UserDefaultsItem[]` by adding `key` to each entry.

**`UserDefaultsEntry`** fields (from `@agent/fruity/modules/userdefaults`):

| Field | Description |
|-------|-------------|
| `type` | `"string"`, `"number"`, `"date"`, `"data"`, `"array"`, `"dict"`, or other |
| `readable` | Human-readable string representation of the value |
| `value` | Raw underlying value |

**Column layout** (TanStack Table, resizable):

| Column | Notes |
|--------|-------|
| `type` | Color-coded badge by type |
| `key` | Font-mono, full key text |
| `readable` | Editable for `string` and `date` types |
| actions | Edit (pencil) and Delete (trash) |

**Type-specific editing:**

- **String type:** Inline `Input` field. Save calls `fruity.userdefaults.update(key, newStringValue)`.
- **Date type:** A `Popover` containing a `Calendar` component plus three `Input` fields for HH/MM/SS. The final timestamp is submitted as a Unix timestamp (seconds) via `fruity.userdefaults.update(key, timestamp)`.

**Search filter:** Applied client-side on `key` and `readable` fields.

Sources: [gui/src/components/tabs/FruityUserDefaultsTab.tsx:63-506]()

---

## HexPreviewTab

**File:** [gui/src/components/tabs/HexPreviewTab.tsx]()

**Params interface:**
```ts
interface HexPreviewTabParams {
  path: string;
}
```

Fetches the full file from the HTTP endpoint `/api/download/${device}/${pid}?path=...` and renders it in the `HexView` component from `@/components/shared/HexView`.

The file URL is assembled from `device` and `pid` obtained via `useSession`. The `useQuery` key is `["hexPreview", device, pid, fullPath]`.

**Stride selector:** A `<select>` element allows choosing 8, 16 (default), or 32 bytes per row. The value is typed as `Stride` (from `HexView`).

`TextEditorTab` links to `HexPreviewTab` when a file fails UTF-8 decoding, by calling `openSingletonPanel` with `component: "hexPreview"` and the same path.

Sources: [gui/src/components/tabs/HexPreviewTab.tsx:1-81](), [gui/src/components/tabs/TextEditorTab.tsx:179-186]()

---

## TextEditorTab

**File:** [gui/src/components/tabs/TextEditorTab.tsx]()

**Params interface:**
```ts
interface TextEditorTabParams {
  path: string;
}
```

Reads file content via `fs.preview(fullPath)` (limited-size agent RPC call). The `fs` handle is selected from `fruity.fs` or `droid.fs` based on `platform`.

**Content type detection:** Uses the [Magika](https://github.com/google/magika) library (`Magika.create()`, initialized once via `useEffect`). `magika.identifyBytes(u8)` returns a prediction label. The label is mapped to a Monaco editor language identifier via the `MAGIKA_TO_SYNTAX` lookup table.

**Syntax detection mapping examples:**

| Magika label | Monaco language |
|-------------|-----------------|
| `appleplist` | `xml` |
| `proto` | `protobuf` |
| `shell` | `shell` |
| `txtutf8` / `txtascii` | `plaintext` |
| `kotlin` | `kotlin` |

**Language selector:** A `Select` dropdown in the toolbar lets the user override the auto-detected language from the `LANGUAGES` list.

**UTF-8 fallback:** If `TextDecoder` with `{ fatal: true }` throws, the tab renders an error with a button that calls `openSingletonPanel` to open the file in `HexPreviewTab` instead.

**Editor options:** Read-only, word wrap on, minimap disabled, line numbers shown, folding enabled, auto-layout enabled. Theme follows `useTheme()`.

Sources: [gui/src/components/tabs/TextEditorTab.tsx:21-269]()

---

## FontPreviewTab

**File:** [gui/src/components/tabs/FontPreviewTab.tsx]()

**Params interface:**
```ts
interface FontPreviewTabParams {
  path: string;
}
```

Downloads the font file from `/api/download/${device}/${pid}?path=...` and registers it with the browser's `FontFace` API under the name `"PreviewFont"`.

**Interactive controls:**

| Control | Behavior |
|---------|----------|
| Bold/Italic/Underline toggles (`ToggleGroup`) | Sets CSS `fontWeight`, `fontStyle`, `textDecoration` |
| Size slider (`Slider`, 12–200px) | Sets `fontSize` in inline style |
| Editable text area (`contentEditable` div) | Preview text rendered in loaded font |

**State persistence via `localStorage`:**
- `font_preview_text` — preview sentence, restored on mount.
- `font_preview_size` — font size in px, restored on mount.

A `MutationObserver` on the `contentEditable` div keeps `localStorage` in sync as the user types. Paste events are intercepted to strip HTML formatting (plain text only).

Sources: [gui/src/components/tabs/FontPreviewTab.tsx:14-198]()

---

## DroidKeystoreTab

**File:** [gui/src/components/tabs/DroidKeystoreTab.tsx]()

Lists Android `KeyStore` aliases and shows detailed key metadata for the selected alias.

**Data types** (from `@agent/droid/modules/keystore`):
- `KeystoreAlias` — `{ alias, algorithm, entryType }`
- `KeyInfo` — full key details

**Two-panel layout:**

```mermaid
graph LR
    subgraph "DroidKeystoreTab"
        AliasListPane["AliasRow list\n(react-window List)\nkeystore.aliases()"]
        DetailPane["KeyDetail component\nkeystore.info(alias)"]
    end
    AliasListPane -->|"selected alias"| DetailPane
```

**`KeyDetail` sections:**

| Section | Fields displayed |
|---------|-----------------|
| Key Properties | alias, algorithm, keySize, entryType, origin, purposes |
| Crypto Config | blockModes, digests, encryptionPaddings, signaturePaddings |
| Security Properties | isInsideSecureHardware, isUserAuthenticationRequired, auth validity, biometric invalidation, trusted presence |
| Validity | keyValidityStart, keyValidityForOriginationEnd, keyValidityForConsumptionEnd |

`purposes` is decoded from a bitmask by `decodePurposes()` into strings like `ENCRYPT`, `SIGN`, etc. `origin` is decoded by `decodeOrigin()` into `GENERATED`, `IMPORTED`, or `UNKNOWN`.

Sources: [gui/src/components/tabs/DroidKeystoreTab.tsx:1-352]()

---

## DroidProvidersTab

**File:** [gui/src/components/tabs/DroidProvidersTab.tsx]()

Enumerates Android content providers registered in the app's manifest and provides an interactive query pane.

**Data types** (from `@agent/droid/modules/provider`):
- `ProviderEntry` — `{ name, authority, exported }`
- `QueryOptions` — `{ projection?, selection?, selectionArgs?, sortOrder? }`
- `QueryResult` — `{ columns: string[], rows: Array<Array<unknown>> }`

**Two-panel layout:**

```mermaid
graph LR
    subgraph "DroidProvidersTab"
        ListPane["Provider list\n(react-window List)\nprovider.list()"]
        QueryPane["QueryPane\nprovider.query(uri, options)"]
    end
    ListPane -->|"selected authority → content://authority/"| QueryPane
```

**`QueryPane` form fields:**

| Field | Notes |
|-------|-------|
| Content URI | Pre-filled from selected authority; editable |
| Projection | Comma-separated column names |
| Selection | SQL WHERE clause (`name=?`) |
| Selection Args | Comma-separated, split into array |
| Sort Order | e.g., `name ASC` |

Query executes on button click or Enter key. Results render in `ResultsTable`, which shows a scrollable HTML table with columns from `result.columns` and rows from `result.rows`. NULL cells are rendered as italic `NULL` text. The row count is shown below the table. When no results are returned but the query succeeded, an `Alert` is shown.

Sources: [gui/src/components/tabs/DroidProvidersTab.tsx:139-352]()

---

## Shared Patterns

**Component and RPC mapping diagram:**

```mermaid
graph TD
    subgraph "SessionContext handles"
        FruityRPC["fruity\n(AsyncFruityRPC)"]
        DroidRPC["droid\n(AsyncDroidRPC)"]
    end

    subgraph "iOS-only tabs"
        FKT["FruityKeychainTab\nfruity.keychain.list()\nfruity.keychain.remove()"]
        FBCT["FruityBinaryCookieTab\nfruity.cookies.list()\nfruity.cookies.update()\nfruity.cookies.remove()\nfruity.cookies.clear()"]
        FUDT["FruityUserDefaultsTab\nfruity.userdefaults.enumerate()\nfruity.userdefaults.update()\nfruity.userdefaults.remove()"]
    end

    subgraph "Android-only tabs"
        DKT["DroidKeystoreTab\ndroid.keystore.aliases()\ndroid.keystore.info()"]
        DPT["DroidProvidersTab\ndroid.provider.list()\ndroid.provider.query()"]
    end

    subgraph "Cross-platform tabs"
        SQLite["SQLiteEditorTab\n(fruity|droid).sqlite.tables()\n(fruity|droid).sqlite.dump()"]
        Text["TextEditorTab\n(fruity|droid).fs.preview()"]
        Hex["HexPreviewTab\nGET /api/download"]
        Font["FontPreviewTab\nGET /api/download"]
    end

    FruityRPC --> FKT
    FruityRPC --> FBCT
    FruityRPC --> FUDT
    FruityRPC --> SQLite
    FruityRPC --> Text

    DroidRPC --> DKT
    DroidRPC --> DPT
    DroidRPC --> SQLite
    DroidRPC --> Text
```

Sources: [gui/src/components/tabs/SQLiteEditorTab.tsx:33-35](), [gui/src/components/tabs/TextEditorTab.tsx:145](), [gui/src/components/tabs/HexPreviewTab.tsx:21](), [gui/src/components/tabs/FontPreviewTab.tsx:24]()

**Common patterns used across all data viewer tabs:**

- **`useFruityQuery` / `useDroidQuery`** — wrappers from `@/lib/queries` that bind the RPC call to a specific platform handle and React Query key. All queries use `useSession` internally.
- **`useFruityMutation` / `useDroidMutation`** — same pattern for write operations; mutations typically call `queryClient.invalidateQueries` on success.
- **TanStack Table** (`useReactTable`, `getCoreRowModel`, `flexRender`) — used in `FruityKeychainTab`, `FruityBinaryCookieTab`, and `FruityUserDefaultsTab` for resizable column tables.
- **`ResizablePanelGroup` / `ResizablePanel`** — used in `SQLiteEditorTab`, `DroidKeystoreTab`, and `DroidProvidersTab` for split-pane layouts.
- **`react-window` `List`** — used in `DroidKeystoreTab` and `DroidProvidersTab` for virtualized alias/provider lists.

---

# Page: Frida Agents

# Frida Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/bun.lock](agent/bun.lock)
- [agent/package.json](agent/package.json)
- [agent/patches/frida-compile@19.0.4.patch](agent/patches/frida-compile@19.0.4.patch)
- [agent/src/common/threads.ts](agent/src/common/threads.ts)
- [agent/src/droid/index.ts](agent/src/droid/index.ts)
- [agent/src/droid/router.ts](agent/src/droid/router.ts)
- [agent/src/fruity/index.ts](agent/src/fruity/index.ts)
- [agent/src/fruity/router.ts](agent/src/fruity/router.ts)
- [gui/src/App.tsx](gui/src/App.tsx)
- [gui/src/components/panels/ThreadsPanel.tsx](gui/src/components/panels/ThreadsPanel.tsx)
- [gui/src/components/shared/CrashDialog.tsx](gui/src/components/shared/CrashDialog.tsx)
- [gui/src/components/ui/alert-dialog.tsx](gui/src/components/ui/alert-dialog.tsx)
- [gui/src/components/ui/button.tsx](gui/src/components/ui/button.tsx)
- [gui/src/components/ui/calendar.tsx](gui/src/components/ui/calendar.tsx)
- [gui/src/components/ui/popover.tsx](gui/src/components/ui/popover.tsx)

</details>



This page covers the architecture of the Frida agents injected into target processes: how they are structured, built, and how they expose functionality to the backend server. This page introduces the overall agent system and the contracts both agents share.

For iOS-specific agent modules, see [iOS Agent (Fruity)](#6.1). For Android-specific modules, see [Android Agent (Droid)](#6.2). For modules shared between both platforms, see [Common Agent Modules](#6.3). For how the backend connects to and communicates with agents, see [WebSocket & RPC Layer](#4.2).

---

## Overview

Grapefruit includes two separately compiled Frida agents, one per target platform:

| Agent | Source Entry Point | Output Bundle | Target Platform |
|---|---|---|---|
| **fruity** | `agent/src/fruity/index.ts` | `agent/dist/fruity.js` | iOS |
| **droid** | `agent/src/droid/index.ts` | `agent/dist/droid.js` | Android |

Both agents are compiled from TypeScript into self-contained JavaScript bundles using `frida-compile`. Once the backend injects an agent into a target process via Frida, the agent exposes a fixed `rpc.exports` contract that the server calls over a Socket.IO session.

Sources: [agent/package.json:12-14](), [agent/src/fruity/index.ts:1-47](), [agent/src/droid/index.ts:1-16]()

---

## Build System

Agents are compiled using `frida-compile`, which bundles all TypeScript source files into a single JavaScript file suitable for injection by Frida.

The build scripts in `agent/package.json`:

```
build:fruity   → frida-compile src/fruity/index.ts -o dist/fruity.js
build:droid    → frida-compile src/droid/index.ts -o dist/droid.js
build:transport → frida-compile src/transport.ts -o dist/transport.js
```

A patched version of `frida-compile@19.0.4` is used (see `agent/patches/frida-compile@19.0.4.patch`), which inverts the `--sourceMaps`/`--noSourceMaps` flag logic so that source maps are included by default.

Key runtime dependencies bundled into agents:

| Package | Purpose |
|---|---|
| `frida-objc-bridge` | ObjC runtime access (iOS) |
| `frida-java-bridge` | Java runtime access (Android) |
| `frida-swift-bridge` | Swift runtime access (iOS) |
| `frida-remote-stream` | Streaming data back to the server |

Sources: [agent/package.json:11-46](), [agent/patches/frida-compile@19.0.4.patch:1-18]()

---

## The `rpc.exports` Contract

Both agents expose the same four-function `rpc.exports` interface. This is the sole communication boundary between the Frida agent (running inside the target process) and the backend server.

**Diagram: `rpc.exports` Interface**

```mermaid
graph LR
    Server["Backend Server\n(src/session.ts)"]
    Agent["Frida Agent\n(fruity.js / droid.js)"]

    Server -->|"invoke(namespace, method, args)"| Agent
    Server -->|"interfaces()"| Agent
    Server -->|"restore(rules: TapRule[])"| Agent
    Server -->|"snapshot()"| Agent
    Agent -->|"return value / events"| Server
```

| Export | Signature | Description |
|---|---|---|
| `invoke` | `(namespace: string, method: string, args?: unknown[])` | Dispatch a call to a named module method |
| `interfaces` | `()` | Return the module registry (namespace → method list) |
| `restore` | `(rules: TapRule[])` | Re-install tap/hook rules after a session resumes |
| `snapshot` | `()` | Return the current set of active tap rules |

Sources: [agent/src/fruity/index.ts:26-47](), [agent/src/droid/index.ts:7-16]()

---

## Module Router Pattern

Each agent delegates `invoke` calls to a flat registry of namespaced modules, implemented in `registry.ts` (one per platform). The router file (`fruity/router.ts` or `droid/router.ts`) imports all module namespaces and assembles them into a single exported object. The `invoke` function looks up `router[namespace][method]` and calls it with the provided arguments.

**Diagram: Dispatch Path for an `invoke` Call**

```mermaid
flowchart TD
    RPC["rpc.exports.invoke(namespace, method, args)"]
    Registry["registry.ts\ninvoke()"]
    Router["router.ts\nexport default { ...modules }"]

    subgraph iOS_Modules["fruity/router.ts modules"]
        FM1["classdump"]
        FM2["fs"]
        FM3["keychain"]
        FM4["webview"]
        FM5["hooks/index"]
        FM6["taps"]
        FMC["...20+ more"]
    end

    subgraph Common_Modules["@/common/"]
        CM1["memory"]
        CM2["symbol"]
        CM3["sqlite"]
        CM4["threads"]
        CM5["native"]
        CM6["script"]
        CM7["syslog"]
    end

    RPC --> Registry
    Registry --> Router
    Router --> FM1 & FM2 & FM3 & FM4 & FM5 & FM6 & FMC
    Router --> CM1 & CM2 & CM3 & CM4 & CM5 & CM6 & CM7
```

The iOS agent wraps each `invoke` call inside an `NSAutoreleasePool` when the ObjC runtime is available, ensuring proper memory management for all ObjC objects created during the call.

Sources: [agent/src/fruity/index.ts:27-39](), [agent/src/fruity/router.ts:1-65](), [agent/src/droid/router.ts:1-49]()

---

## iOS Agent Initialization

The iOS entry point (`agent/src/fruity/index.ts`) performs several setup steps before exposing `rpc.exports`:

1. **`setupExceptionHandler()`** — imported from `@/common/exception.js`, installs a global native exception handler to catch crashes and report them to the GUI (see `CrashDialog` in the GUI).
2. **`enableLifeCycleHook()`** — imported from `./observers/lifecycle.js`, hooks into app lifecycle events (e.g., foreground/background transitions).
3. **Idle timer disable** — schedules a call on the ObjC main queue to call `UIApplication.sharedApplication().setIdleTimerDisabled_(true)`, preventing the device from auto-locking during analysis.

Sources: [agent/src/fruity/index.ts:1-25]()

---

## Android Agent Initialization

The Android entry point (`agent/src/droid/index.ts`) is simpler: it imports `invoke` and `interfaces` from `./registry.js` and `taps` from `./taps.js`, then directly assigns `rpc.exports`. There is no ObjC pool wrapping, lifecycle hooking, or idle timer logic.

Sources: [agent/src/droid/index.ts:1-16]()

---

## Module Registries Side by Side

The following table maps each module namespace to its platform availability:

| Namespace | iOS (fruity) | Android (droid) | Source |
|---|---|---|---|
| `fs` | ✓ | ✓ | platform-specific |
| `crypto` | ✓ | ✓ | platform-specific |
| `hook` | ✓ | ✓ | platform-specific |
| `rn` | ✓ | ✓ | platform-specific |
| `lsof` | ✓ | ✓ | platform-specific |
| `taps` | ✓ | ✓ | platform-specific |
| `memory` | ✓ | ✓ | `@/common/memory` |
| `native` | ✓ | ✓ | `@/common/hooks/native` |
| `sqlite` | ✓ | ✓ | `@/common/sqlite` |
| `symbol` | ✓ | ✓ | `@/common/symbol` |
| `script` | ✓ | ✓ | `@/common/script` |
| `syslog` | ✓ | ✓ | `@/common/syslog` |
| `threads` | ✓ | ✓ | `@/common/threads` |
| `classdump` | ✓ | — | `fruity/modules/classdump` |
| `keychain` | ✓ | — | `fruity/modules/keychain` |
| `cookies` | ✓ | — | `fruity/modules/cookies` |
| `userdefaults` | ✓ | — | `fruity/modules/userdefaults` |
| `webview` | ✓ | — | `fruity/modules/webview` |
| `jsc` | ✓ | — | `fruity/modules/jsc` |
| `info` | ✓ | — | `fruity/modules/info` |
| `url` | ✓ | — | `fruity/modules/url` |
| `ui` | ✓ | — | `fruity/modules/ui` |
| `uidevice` | ✓ | — | `fruity/modules/uidevice` |
| `objc` | ✓ | — | `fruity/hooks/objc` |
| `entitlements` | ✓ | — | `fruity/modules/entitlements` |
| `checksec` | ✓ | — | `fruity/modules/checksec` |
| `geolocation` | ✓ | — | `fruity/modules/geolocation` |
| `plugins` | ✓ | — | `fruity/modules/plugins` |
| `classes` | — | ✓ | `droid/modules/classes` |
| `activities` | — | ✓ | `droid/modules/activities` |
| `services` | — | ✓ | `droid/modules/services` |
| `receivers` | — | ✓ | `droid/modules/receivers` |
| `manifest` | — | ✓ | `droid/modules/manifest` |
| `keystore` | — | ✓ | `droid/modules/keystore` |
| `provider` | — | ✓ | `droid/modules/provider` |
| `app` | — | ✓ | `droid/modules/app` |
| `device` | — | ✓ | `droid/modules/device` |

Sources: [agent/src/fruity/router.ts:1-65](), [agent/src/droid/router.ts:1-49]()

---

## The TapRule System

Both agents implement the tap system — a mechanism to install persistent monitoring hooks (network interception, crypto logging, etc.) that persist across RPC calls and can be serialized and restored between sessions.

The shared type `TapRule` is defined in `agent/src/common/taps.ts`. Each platform-specific `taps.ts` file (`fruity/taps.ts` and `droid/taps.ts`) implements:

- **`restore(rules: TapRule[])`** — takes a list of previously active rules and reinstalls the corresponding hooks. Called by `rpc.exports.restore` when the backend re-attaches.
- **`snapshot()`** — returns the current set of active `TapRule` objects. Called by `rpc.exports.snapshot` so the server can persist state.

This allows the GUI to survive page reloads or reconnections without losing active monitoring rules, since the server can restore the agent's tap state using the last saved snapshot.

**Diagram: Tap Lifecycle**

```mermaid
sequenceDiagram
    participant GUI as "Web GUI"
    participant Server as "Backend Server"
    participant Agent as "Frida Agent"

    GUI->>Server: "Enable tap (e.g. NSURLSession)"
    Server->>Agent: "invoke('taps', 'start', [rule])"
    Agent->>Agent: "installs Frida hook"
    Agent-->>Server: "events via Socket.IO"
    Server-->>GUI: "real-time event stream"

    Note over Server,Agent: "On reconnect"
    Server->>Agent: "rpc.exports.snapshot()"
    Agent-->>Server: "TapRule[]"
    Server->>Agent: "rpc.exports.restore(rules)"
    Agent->>Agent: "reinstalls hooks"
```

Sources: [agent/src/fruity/index.ts:41-46](), [agent/src/droid/index.ts:10-15]()

---

## Directory Layout

```
agent/
├── src/
│   ├── fruity/
│   │   ├── index.ts          ← iOS rpc.exports + init
│   │   ├── registry.ts       ← invoke() dispatcher
│   │   ├── router.ts         ← module registry object
│   │   ├── taps.ts           ← iOS tap restore/snapshot
│   │   ├── crypto/           ← iOS crypto monitoring
│   │   ├── hooks/            ← iOS ObjC hook system
│   │   ├── modules/          ← iOS platform modules
│   │   └── observers/        ← lifecycle observers
│   ├── droid/
│   │   ├── index.ts          ← Android rpc.exports
│   │   ├── registry.ts       ← invoke() dispatcher
│   │   ├── router.ts         ← module registry object
│   │   ├── taps.ts           ← Android tap restore/snapshot
│   │   ├── crypto/           ← Android crypto monitoring
│   │   ├── hooks/            ← Android Java hook system
│   │   └── modules/          ← Android platform modules
│   └── common/               ← Shared modules (both platforms)
│       ├── memory.ts
│       ├── symbol.ts
│       ├── sqlite.ts
│       ├── threads.ts
│       ├── script.ts
│       ├── syslog.ts
│       ├── taps.ts           ← TapRule type definition
│       ├── exception.ts
│       └── hooks/
│           └── native.ts
└── dist/
    ├── fruity.js             ← compiled iOS bundle
    ├── droid.js              ← compiled Android bundle
    └── transport.js          ← compiled transport bundle
```

Sources: [agent/src/fruity/index.ts:1-10](), [agent/src/droid/index.ts:1-5](), [agent/src/fruity/router.ts:24-30](), [agent/src/droid/router.ts:18-24](), [agent/package.json:12-14]()

---

# Page: iOS Agent (Fruity)

# iOS Agent (Fruity)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/common/threads.ts](agent/src/common/threads.ts)
- [agent/src/droid/index.ts](agent/src/droid/index.ts)
- [agent/src/droid/router.ts](agent/src/droid/router.ts)
- [agent/src/fruity/index.ts](agent/src/fruity/index.ts)
- [agent/src/fruity/router.ts](agent/src/fruity/router.ts)
- [gui/src/App.tsx](gui/src/App.tsx)
- [gui/src/components/panels/ThreadsPanel.tsx](gui/src/components/panels/ThreadsPanel.tsx)
- [gui/src/components/shared/CrashDialog.tsx](gui/src/components/shared/CrashDialog.tsx)
- [gui/src/components/ui/alert-dialog.tsx](gui/src/components/ui/alert-dialog.tsx)
- [gui/src/components/ui/button.tsx](gui/src/components/ui/button.tsx)
- [gui/src/components/ui/calendar.tsx](gui/src/components/ui/calendar.tsx)
- [gui/src/components/ui/popover.tsx](gui/src/components/ui/popover.tsx)

</details>



This page documents the iOS Frida agent (`fruity`): its entry point, initialization sequence, the `rpc.exports` contract it exposes, and the full module registry it registers. The scope here is the top-level wiring — what runs on startup and what namespaces are available to the server. For individual module implementations, see the child pages: [iOS Core Modules](#6.1.1), [iOS Introspection Modules](#6.1.2), [NSURLSession Network Interception](#6.1.3), and [iOS Hook System](#6.1.4). For common modules shared with the Android agent, see [Common Agent Modules](#6.3). For how the server connects to and calls into this agent, see [WebSocket & RPC Layer](#4.2).

---

## Entry Point

The iOS agent entry point is [agent/src/fruity/index.ts]().

**Initialization sequence (module load time):**

1. `setupExceptionHandler()` — imported as `init` from `@/common/exception.js`, installed synchronously at module load time.
2. `setImmediate(enableLifeCycleHook)` — imported as `init` from `./observers/lifecycle.js`, deferred until after the current call stack completes to avoid interfering with app startup.
3. **Idle timer disable** — if `ObjC.available` and `ObjC.classes.UIApplication` is present, the agent schedules a call on the main queue to invoke `UIApplication.sharedApplication().setIdleTimerDisabled_(true)`. This prevents the device from auto-locking during an analysis session.

Sources: [agent/src/fruity/index.ts:1-24]()

---

## `rpc.exports` Contract

The agent exposes three functions through Frida's `rpc.exports` mechanism. These are the only entry points the server backend can call into.

| Export | Signature | Purpose |
|---|---|---|
| `invoke` | `(namespace: string, method: string, args?: unknown[]) => unknown` | Dispatches a call to a registered module method |
| `interfaces` | (value, not a function) | Returns the registry of available namespaces/methods |
| `restore` | `(rules: TapRule[]) => void` | Re-applies a saved set of tap rules (e.g. after reconnect) |
| `snapshot` | `() => TapRule[]` | Returns the currently active tap rules |

### `invoke` and the `NSAutoreleasePool` Wrapper

Every call to `invoke` is wrapped in an `NSAutoreleasePool` if ObjC is available. This ensures that Objective-C objects allocated during the call are released at the end of each invocation, preventing memory leaks from temporary ObjC objects created in the agent's RPC handlers.

```
invoke(namespace, method, args)
  └─ if ObjC: NSAutoreleasePool.alloc().init()
       └─ invoke(namespace, method, args)  [from registry.ts]
     finally: pool.release()
  └─ else: invoke(namespace, method, args) directly
```

Sources: [agent/src/fruity/index.ts:26-47]()

---

## Module Registry

The iOS agent router is defined in [agent/src/fruity/router.ts](). It imports and re-exports all modules as a single default object. The server uses the keys of this object as namespaces, and the exported functions within each module as callable methods.

**Initialization guard:** If `UIKit` is not found in the process, a warning is emitted ([agent/src/fruity/router.ts:32-34]()). Some modules (e.g. `ui`, `cookies`) depend on UIKit APIs and may not function correctly in non-UIKit processes such as extensions or daemons.

### Module Registry Diagram

**iOS Agent (fruity) module registry**

```mermaid
graph TD
    subgraph "agent/src/fruity/index.ts"
        rpc["rpc.exports\n(invoke, interfaces, restore, snapshot)"]
    end

    subgraph "agent/src/fruity/router.ts"
        router["default export\n(namespace registry)"]
    end

    subgraph "iOS-specific (agent/src/fruity/modules/)"
        checksec["checksec"]
        classdump["classdump"]
        cookies["cookies"]
        entitlements["entitlements"]
        fs["fs"]
        geolocation["geolocation"]
        info["info"]
        jsc["jsc"]
        keychain["keychain"]
        lsof["lsof"]
        plugins["plugins"]
        ui["ui"]
        uidevice["uidevice"]
        url["url"]
        userdefaults["userdefaults"]
        webview["webview"]
    end

    subgraph "iOS hooks (agent/src/fruity/hooks/)"
        hook["hook"]
        objc["objc"]
    end

    subgraph "iOS crypto (agent/src/fruity/crypto/)"
        crypto["crypto"]
    end

    subgraph "iOS runtime (agent/src/fruity/)"
        taps["taps"]
        rn_ios["rn"]
    end

    subgraph "Common (agent/src/common/)"
        memory["memory"]
        native["native"]
        sqlite["sqlite"]
        symbol["symbol"]
        script["script"]
        syslog["syslog"]
        threads["threads"]
    end

    rpc --> router
    router --> checksec & classdump & cookies & entitlements & fs & geolocation
    router --> info & jsc & keychain & lsof & plugins & ui & uidevice & url & userdefaults & webview
    router --> hook & objc
    router --> crypto
    router --> taps & rn_ios
    router --> memory & native & sqlite & symbol & script & syslog & threads
```

Sources: [agent/src/fruity/router.ts:1-65]()

---

## Full Module Table

| Namespace | Source File | Category | Description |
|---|---|---|---|
| `checksec` | `fruity/modules/checksec.js` | iOS | Binary security checks (PIE, stack canary, ARC, etc.) |
| `classdump` | `fruity/modules/classdump.js` | iOS | ObjC class hierarchy, method/ivar/protocol introspection |
| `cookies` | `fruity/modules/cookies.js` | iOS | `NSHTTPCookieStorage` CRUD |
| `crypto` | `fruity/crypto/index.js` | iOS | Crypto API interception |
| `entitlements` | `fruity/modules/entitlements.js` | iOS | App entitlement inspection |
| `fs` | `fruity/modules/fs.js` | iOS | `NSFileManager`-backed file system operations |
| `geolocation` | `fruity/modules/geolocation.js` | iOS | Location spoofing |
| `hook` | `fruity/hooks/index.js` | iOS | Managed hook groups (pasteboard, biometric, etc.) |
| `info` | `fruity/modules/info.js` | iOS | `NSBundle` info, URL schemes, process info |
| `jsc` | `fruity/modules/jsc.js` | iOS | `JSContext` enumeration and script evaluation |
| `keychain` | `fruity/modules/keychain.js` | iOS | `SecItemCopyMatching` keychain access |
| `lsof` | `fruity/modules/lsof.js` | iOS | Open file descriptors |
| `objc` | `fruity/hooks/objc.js` | iOS | User-defined ObjC method hooks |
| `plugins` | `fruity/modules/plugins.js` | iOS | App extension/plugin enumeration |
| `rn` | `fruity/modules/rn.js` | iOS | React Native integration |
| `taps` | `fruity/taps.js` | iOS | NSURLSession / network tap lifecycle |
| `ui` | `fruity/modules/ui.js` | iOS | UI inspection |
| `uidevice` | `fruity/modules/uidevice.js` | iOS | `UIDevice` info |
| `url` | `fruity/modules/url.js` | iOS | URL scheme handling / deep link testing |
| `userdefaults` | `fruity/modules/userdefaults.js` | iOS | `NSUserDefaults` read/write |
| `webview` | `fruity/modules/webview.js` | iOS | `WKWebView`/`UIWebView` enumeration and JS eval |
| `memory` | `common/memory.js` | Common | Memory read/write/scan |
| `native` | `common/hooks/native.js` | Common | Native function hooks |
| `script` | `common/script.js` | Common | Arbitrary script evaluation |
| `sqlite` | `common/sqlite.js` | Common | SQLite table listing and data dump |
| `symbol` | `common/symbol.js` | Common | Module/import/export/symbol enumeration |
| `syslog` | `common/syslog.js` | Common | System log capture |
| `threads` | `common/threads.js` | Common | Thread enumeration |

Sources: [agent/src/fruity/router.ts:1-65]()

---

## Comparison: iOS vs Android Entry Points

Both agents expose the same `rpc.exports` shape, but the iOS agent adds ObjC-specific initialization steps.

**rpc.exports shape — iOS (fruity) vs Android (droid)**

```mermaid
graph LR
    subgraph "iOS: agent/src/fruity/index.ts"
        f_setup["setupExceptionHandler()"]
        f_lc["setImmediate(enableLifeCycleHook)"]
        f_idle["UIApplication.setIdleTimerDisabled_()"]
        f_rpc["rpc.exports\n{invoke, interfaces, restore, snapshot}"]
        f_pool["NSAutoreleasePool\nwraps each invoke call"]
        f_setup --> f_rpc
        f_lc --> f_rpc
        f_idle --> f_rpc
        f_rpc --> f_pool
    end

    subgraph "Android: agent/src/droid/index.ts"
        d_rpc["rpc.exports\n{invoke, interfaces, restore, snapshot}"]
    end
```

The Android agent ([agent/src/droid/index.ts]()) exposes the same four exports but performs no ObjC wrapping and skips all UIKit/ObjC initialization steps.

Sources: [agent/src/fruity/index.ts:1-47](), [agent/src/droid/index.ts:1-16]()

---

## Tap System

The `restore` and `snapshot` exports delegate directly to `taps.restore(rules)` and `taps.snapshot()` from [agent/src/fruity/taps.ts](). The `TapRule` type is defined in `@/common/taps.js` and is shared between both platforms. The tap system controls which network and runtime interceptions are active. When the server reconnects to an existing session, it calls `restore` with the previously snapshotted rules to re-enable all active monitors. See [iOS Hook System](#6.1.4) and [NSURLSession Network Interception](#6.1.3) for how individual taps are implemented.

Sources: [agent/src/fruity/index.ts:41-46]()

---

# Page: iOS Core Modules

# iOS Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/fruity/modules/cookies.ts](agent/src/fruity/modules/cookies.ts)
- [agent/src/fruity/modules/fs.ts](agent/src/fruity/modules/fs.ts)
- [agent/src/fruity/modules/info.ts](agent/src/fruity/modules/info.ts)
- [agent/src/fruity/modules/keychain.ts](agent/src/fruity/modules/keychain.ts)
- [agent/src/fruity/modules/userdefaults.ts](agent/src/fruity/modules/userdefaults.ts)

</details>



This page documents the five iOS-specific data-access modules that make up the core of the Fruity agent's runtime data layer: `fs`, `info`, `keychain`, `cookies`, and `userdefaults`. These modules run inside the target iOS process and are invoked through the Fruity RPC router.

For details on how these modules are registered and exposed to the server, see the iOS Agent overview [6.1](). For the introspection-oriented modules (class dump, WebView, JSContext), see [6.1.2](). For the network interception layer, see [6.1.3]().

---

## Module Map

**Module map: iOS Core Modules**

```mermaid
graph TD
    router["fruity/router.ts\n(module registry)"]

    router --> fs["fs\nagent/src/fruity/modules/fs.ts"]
    router --> info["info\nagent/src/fruity/modules/info.ts"]
    router --> keychain["keychain\nagent/src/fruity/modules/keychain.ts"]
    router --> cookies["cookies\nagent/src/fruity/modules/cookies.ts"]
    router --> userdefaults["userdefaults\nagent/src/fruity/modules/userdefaults.ts"]

    fs --> NSFileManager["ObjC.classes.NSFileManager"]
    fs --> posix["lib/posix.js\n(isWritable, rename)"]
    fs --> plistLib["fruity/lib/plist.js\n(dump)"]

    info --> NSBundle["ObjC.classes.NSBundle"]
    info --> NSProcess["Process (Frida built-in)"]

    keychain --> Security["Security.framework\n(SecItemCopyMatching, SecItemDelete)"]
    keychain --> securityApi["fruity/native/security.js\n(getSecurityApi)"]

    cookies --> NSHTTPCookieStorage["ObjC.classes.NSHTTPCookieStorage"]

    userdefaults --> NSUserDefaults["ObjC.classes.NSUserDefaults"]
```

Sources: [agent/src/fruity/modules/fs.ts:1-12](), [agent/src/fruity/modules/info.ts:1-11](), [agent/src/fruity/modules/keychain.ts:1-9](), [agent/src/fruity/modules/cookies.ts:1-13](), [agent/src/fruity/modules/userdefaults.ts:1-12]()

---

## `fs` — File System

**File:** `agent/src/fruity/modules/fs.ts`

The `fs` module provides file system access within the target app's sandbox. It mixes ObjC bridge calls (for operations that require `NSFileManager` semantics) with Node-style POSIX calls from Frida's built-in `fs` module (for directory listing, to avoid a memory leak observed with the ObjC dictionary API).

### Key Types

| Type | Purpose |
|---|---|
| `MetaData` | Metadata for a single directory entry (name, dir, size, protection, symlink, created) |
| `DirectoryListing` | Result of `ls()` — wraps `cwd`, `writable` flag, and an array of `MetaData` |
| `FileAttributes` | Full NSFileManager attribute set from `attrs()` — maps ObjC keys to JS types |

[agent/src/fruity/modules/fs.ts:50-80]()

### `roots()` — Sandbox Root Paths

[agent/src/fruity/modules/fs.ts:62-74]()

Returns a `Roots` object containing the `home` (tilde-expanded via `NSString.stringByExpandingTildeInPath`) and `bundle` (from `NSBundle.mainBundle().bundlePath()`). Result is cached after first call. The `RootType` values `'~'` and `'!'` used in the GUI map to these two roots; see [5.3]().

### Exported Functions

| Function | ObjC/POSIX API Used | Notes |
|---|---|---|
| `ls(path)` | `readdirSync` + `lstatSync` | Hidden files (`.` prefix) are skipped. Returns `DirectoryListing`. |
| `rm(path)` | `NSFileManager.removeItemAtPath_error_` | Throws on ObjC error via `throwsError`. |
| `cp(src, dst)` | `NSFileManager.copyItemAtPath_toPath_error_` | Throws on ObjC error. |
| `mv(src, dst)` | `posix.rename` | Direct POSIX rename, not ObjC. |
| `attrs(path)` | `NSFileManager.attributesOfItemAtPath_error_` | Returns typed `FileAttributes` object. |
| `plist(path)` | `NSDictionary.dictionaryWithContentsOfFile_` + `dump()` | Deserializes a plist file. |
| `text(path)` | `NSString.stringWithContentsOfFile_encoding_error_` | UTF-8 only (`NSUTF8StringEncoding = 4`). |
| `data(path)` | `NSData.dataWithContentsOfFile_` | Returns raw `ArrayBuffer` or `null`. |
| `preview(path)` | `NSFileHandle.fileHandleForReadingAtPath_` | Reads first 1 MB via `readDataOfLength_`. |
| `mkdirp(p)` | `NSFileManager.createDirectoryAtPath_withIntermediateDirectories_attributes_error_` | Creates all intermediate directories. |
| `saveText(path, text)` | `NSString.writeToFile_atomically_encoding_error_` | Atomic write, UTF-8. |
| `access(path)` | `posix.isWritable` | Returns boolean. |

[agent/src/fruity/modules/fs.ts:89-256]()

### `throwsError` Helper

[agent/src/fruity/modules/fs.ts:38-48]()

A generic wrapper that allocates an ObjC `NSError**` pointer, invokes the provided function, and raises a JavaScript `Error` using `localizedDescription()` if the error pointer is non-null. Used by `rm`, `cp`, `mkdirp`, `attrs`, and `text`.

### `NS_FILE_ATTR_KEYS` Mapping

[agent/src/fruity/modules/fs.ts:149-168]()

A compile-time mapping from ObjC attribute key constants (e.g., `NSFileCreationDate`) to JavaScript property names (e.g., `created`). This drives the `attrs()` function's result shape via TypeScript mapped types.

---

## `info` — App and Process Information

**File:** `agent/src/fruity/modules/info.ts`

The `info` module exposes static metadata about the running app bundle and the Frida process context.

### Exported Functions

| Function | Returns | Source |
|---|---|---|
| `basics()` | `BasicInfo` | Bundle ID, display name, paths, version strings, home/tmp dirs |
| `urls()` | `URLScheme[]` | Registered URL schemes from `CFBundleURLTypes` |
| `plist()` | Serialized plist | Full `Info.plist` via `dump(NSBundle.mainBundle().infoDictionary())` |
| `processInfo()` | `ProcessInfo` | Platform, arch, pointerSize, pageSize from Frida's `Process` global |

[agent/src/fruity/modules/info.ts:57-116]()

### `BasicInfo` Shape

[agent/src/fruity/modules/info.ts:18-28]()

```
BasicInfo {
  tmp      — Process.getTmpDir()
  home     — Process.getHomeDir()
  id       — bundleIdentifier
  label    — CFBundleDisplayName / CFBundleName / CFBundleAlternateNames
  path     — bundlePath
  main     — executablePath
  version  — CFBundleVersion
  semVer   — CFBundleShortVersionString
  minOS    — MinimumOSVersion
}
```

`getLabel()` [agent/src/fruity/modules/info.ts:30-40]() tries keys in order: `CFBundleDisplayName`, `CFBundleName`, then `CFBundleAlternateNames.firstObject`, falling back to `"N/A"`.

### `URLScheme` Shape

[agent/src/fruity/modules/info.ts:12-16]()

Maps raw `CFBundleURLTypes` dictionary entries (`CFBundleURLName`, `CFBundleURLSchemes`, `CFBundleTypeRole`) to a typed `URLScheme` object.

---

## `keychain` — Keychain Access

**File:** `agent/src/fruity/modules/keychain.ts`

The `keychain` module queries the iOS Security framework via native function calls wrapped in `getSecurityApi()` from `agent/src/fruity/native/security.ts`.

### Keychain Item Classes

[agent/src/fruity/modules/keychain.ts:11-16]()

The `kSecClasses` object maps four symbolic names to their Security framework pointer constants:

| Key | Constant |
|---|---|
| `id` | `kSecClassIdentity` |
| `cert` | `kSecClassCertificate` |
| `generic` | `kSecClassGenericPassword` |
| `internet` | `kSecClassInternetPassword` |

### `KeyChainItem` Interface

[agent/src/fruity/modules/keychain.ts:34-56]()

All fields are optional and map to Security framework attributes:

| Field | Attribute |
|---|---|
| `clazz` | Symbolic class name (`generic`, `internet`, etc.) |
| `entitlementGroup` | `kSecAttrAccessGroup` |
| `service` | `kSecAttrService` |
| `account` | `kSecAttrAccount` (decoded from `NSData` if needed) |
| `label` | `kSecAttrLabel` |
| `data` | `kSecValueData` as UTF-8 string |
| `raw` | `kSecValueData` base64-encoded |
| `acl` | Parsed ACL flags string |
| `prot` | `kSecAttrAccessible` constant name |

### `list(withBiometricId?)` Function

[agent/src/fruity/modules/keychain.ts:170-250]()

Iterates over all four keychain classes. For each class, builds a query `NSMutableDictionary` with `kSecReturnAttributes`, `kSecReturnData`, `kSecReturnRef`, and `kSecMatchLimitAll`. When `withBiometricId` is `false` (the default), sets `kSecUseAuthenticationUIFail` to skip items that require biometric prompts. Calls `SecItemCopyMatching` via the native API bridge, then maps each result to a `KeyChainItem`.

**ACL parsing flow:**

```mermaid
flowchart TD
    A["list() iterates items"] --> B["item.objectForKey_(kSecAttrAccessControl)"]
    B --> C{"access != null?"}
    C -- Yes --> D["dumpACL(item)"]
    C -- No --> E["acl = undefined"]
    D --> F["SecAccessControlGetRequirePassword"]
    D --> G["SecAccessControlGetConstraints"]
    G --> H["Parse kAKSKeyOp*, kACMKeyAcl* keys"]
    H --> I["Yield human-readable flags\ne.g. kSecAccessControlBiometryAny"]
    I --> J["readable.acl = flags.join(' | ')"]
```

[agent/src/fruity/modules/keychain.ts:67-155]()

### `remove(service, account)` Function

[agent/src/fruity/modules/keychain.ts:157-168]()

Deletes a generic password item by `service`+`account`. Throws a typed error for `errSecItemNotFound` (`-25300`).

Sources: [agent/src/fruity/modules/keychain.ts:1-251]()

---

## `cookies` — HTTP Cookie Management

**File:** `agent/src/fruity/modules/cookies.ts`

The `cookies` module operates on `NSHTTPCookieStorage.sharedHTTPCookieStorage()`. All operations are in-process and affect the shared cookie jar for the current `NSURLSession` configuration.

### `Cookie` Interface

[agent/src/fruity/modules/cookies.ts:21-35]()

| Field | Type | Notes |
|---|---|---|
| `name` | `string` | |
| `value` | `string` | |
| `domain` | `string` | |
| `path` | `string` | |
| `version` | `number` | |
| `expiresDate` | `Date \| null` | |
| `isSecure` | `boolean` | |
| `isHTTPOnly` | `boolean` | |
| `portList` | `number[]` | |
| `isSessionOnly` | `boolean` | |
| `sameSitePolicy` | `string?` | Only read if `respondsToSelector_("sameSitePolicy")` |

### Exported Functions

| Function | Description |
|---|---|
| `list()` | Returns all cookies as `Cookie[]` |
| `add(cookie)` | Converts `Cookie` → `NSHTTPCookie` via `NSCookieFromJS`, calls `setCookie_` |
| `update(predicate, field, value)` | Finds a cookie matching `CookiePredicate`, mutates `expiresDate` or `value` field, re-inserts |
| `remove(predicate)` | Finds and calls `deleteCookie_` |
| `clear()` | Calls `removeCookiesSinceDate_` with epoch `0` |

[agent/src/fruity/modules/cookies.ts:187-258]()

### Property Key Resolution

[agent/src/fruity/modules/cookies.ts:37-43]()

`PropertyKey(suffix)` looks up `NSHTTPCookie<suffix>` in the `Foundation` module's export table and wraps the pointer as an `NSString`. This provides the canonical ObjC property dictionary keys used by `NSHTTPCookie.cookieWithProperties_`.

### `NSCookieFromJS` / `JSCookieFromNS`

[agent/src/fruity/modules/cookies.ts:45-149]()

Two conversion functions handle the translation between the JavaScript `Cookie` interface and `NSHTTPCookie` objects. `JSCookieFromNS` guards `sameSitePolicy` access with `respondsToSelector_` since the method is not available on older iOS versions.

---

## `userdefaults` — NSUserDefaults

**File:** `agent/src/fruity/modules/userdefaults.ts`

The `userdefaults` module wraps `NSUserDefaults.standardUserDefaults()` for reading and writing the standard defaults database.

### Supported Value Types

Per the Apple documentation comment in the source [agent/src/fruity/modules/userdefaults.ts:15-20](), defaults values must be property list types. The module maps these to a `UserDefaultsType` discriminant:

| `UserDefaultsType` | ObjC Class |
|---|---|
| `"data"` | `NSData` |
| `"string"` | `NSString` |
| `"number"` | `NSNumber` |
| `"date"` | `NSDate` |
| `"array"` | `NSArray` |
| `"dict"` | `NSDictionary` |

[agent/src/fruity/modules/userdefaults.ts:22-36]()

### `UserDefaultsEntry` / `UserDefaultsDict`

[agent/src/fruity/modules/userdefaults.ts:37-46]()

Each entry carries three fields:
- `type`: one of the `UserDefaultsType` values above
- `readable`: the result of `.toString()` on the ObjC object
- `value`: the result of `toJS(value)` from the ObjC bridge

### Exported Functions

| Function | Description |
|---|---|
| `enumerate()` | Calls `dictionaryRepresentation()`, iterates all keys, returns `UserDefaultsDict` |
| `update(key, value)` | Updates `NSString` (string), `NSDate` (timestamp ms), or `NSData` (base64 string). Throws on type mismatch or unsupported type. |
| `remove(key)` | Calls `removeObjectForKey_`. No existence check required. |

[agent/src/fruity/modules/userdefaults.ts:74-145]()

### `update()` Type Dispatch

[agent/src/fruity/modules/userdefaults.ts:104-140]()

The `update` function reads the current value of the key to determine its ObjC class before writing. Only three type updates are supported:

```mermaid
flowchart TD
    update["update(key, value)"]
    update --> check["objectForKey_(key)"]
    check --> nsstring{"isKindOfClass NSString\nAND value is string"}
    check --> nsdate{"isKindOfClass NSDate\nAND value is number"}
    check --> nsdata{"isKindOfClass NSData\nAND value is string"}
    nsstring --> setString["setObject_forKey_(value, key)"]
    nsdate --> setDate["NSDate.dateWithTimeIntervalSince1970_(value)\nsetObject_forKey_(nsDate, key)"]
    nsdata --> setData["NSData.alloc.initWithBase64EncodedString_options_(value, 0)\nsetObject_forKey_(nsData, key)"]
    nsstring -- "no" --> err["throw Error: type mismatch\nor unsupported type"]
    nsdate -- "no" --> err
    nsdata -- "no" --> err
```

> **Note:** `NSNumber` and `Boolean` are explicitly unsupported for updates — the comment at [agent/src/fruity/modules/userdefaults.ts:97-102]() explains that `NSNumber`/`BOOL` cannot be reliably distinguished at runtime.

Sources: [agent/src/fruity/modules/userdefaults.ts:1-147]()

---

## Cross-Module Data Flow

**Data-access call flow from GUI to ObjC runtime**

```mermaid
sequenceDiagram
    participant GUI as "Web GUI"
    participant Server as "Backend (src/session.ts)"
    participant Agent as "fruity/index.ts\n(rpc.exports.invoke)"
    participant Router as "fruity/router.ts"
    participant Mod as "Core Module\n(fs / info / keychain / cookies / userdefaults)"
    participant ObjC as "ObjC Runtime / Security.framework"

    GUI->>Server: "Socket.IO RPC call\ne.g. fruity.fs.ls(path)"
    Server->>Agent: "Frida RPC invoke('fs', 'ls', [path])"
    Agent->>Router: "router.dispatch('fs', 'ls', args)"
    Router->>Mod: "fs.ls(path)"
    Mod->>ObjC: "readdirSync / NSFileManager / SecItemCopyMatching / etc."
    ObjC-->>Mod: "Raw ObjC objects / POSIX results"
    Mod-->>Router: "Serializable JS value"
    Router-->>Agent: "return value"
    Agent-->>Server: "RPC result"
    Server-->>GUI: "Resolved promise"
```

Sources: [agent/src/fruity/modules/fs.ts:1-12](), [agent/src/fruity/modules/keychain.ts:1-9](), [agent/src/fruity/modules/info.ts:1-11](), [agent/src/fruity/modules/cookies.ts:1-13](), [agent/src/fruity/modules/userdefaults.ts:1-12]()

---

# Page: iOS Introspection Modules

# iOS Introspection Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/droid/lib/weak.ts](agent/src/droid/lib/weak.ts)
- [agent/src/droid/modules/classes.ts](agent/src/droid/modules/classes.ts)
- [agent/src/droid/modules/rn.ts](agent/src/droid/modules/rn.ts)
- [agent/src/fruity/lib/weak.ts](agent/src/fruity/lib/weak.ts)
- [agent/src/fruity/modules/classdump.ts](agent/src/fruity/modules/classdump.ts)
- [agent/src/fruity/modules/jsc.ts](agent/src/fruity/modules/jsc.ts)
- [agent/src/fruity/modules/rn.ts](agent/src/fruity/modules/rn.ts)
- [agent/src/fruity/modules/webview.ts](agent/src/fruity/modules/webview.ts)
- [gui/src/components/shared/SymbolsTableView.tsx](gui/src/components/shared/SymbolsTableView.tsx)
- [gui/src/components/views/ImportsListView.tsx](gui/src/components/views/ImportsListView.tsx)
- [gui/src/context/ReplContext.tsx](gui/src/context/ReplContext.tsx)
- [gui/src/context/useRepl.ts](gui/src/context/useRepl.ts)

</details>



This page covers the iOS agent's runtime introspection capabilities: ObjC class inspection (`classdump`), WebView enumeration and control (`webview`), and JavaScript context inspection (`jsc`). It also documents the `RefTracker` weak-reference utility that underpins the live-object tracking pattern used across all three modules.

These modules are distinct from the iOS data-access modules (file system, keychain, cookies, user defaults) documented in [iOS Core Modules](#6.1.1), and from the network interception layer described in [NSURLSession Network Interception](#6.1.3). They are registered with the fruity router and exposed through the RPC contract described in [iOS Agent (Fruity)](#6.1).

---

## Module Overview

The three introspection modules share a common architectural pattern: they enumerate live Objective-C instances using Frida's `ObjC.choose` / `ObjC.chooseSync`, store references via `RefTracker`, and return serializable descriptors to the server.

**Module map:**

| File | Module ID | Primary Responsibility |
|------|-----------|----------------------|
| `agent/src/fruity/modules/classdump.ts` | `classdump` | ObjC class hierarchy, per-class introspection |
| `agent/src/fruity/modules/webview.ts` | `webview` | UIWebView / WKWebView enumeration, JS eval, navigation |
| `agent/src/fruity/modules/jsc.ts` | `jsc` | JSContext listing, global object dump, script eval |
| `agent/src/fruity/lib/weak.ts` | _(utility)_ | `RefTracker` — handle-keyed weak-reference table |

Sources: [agent/src/fruity/modules/classdump.ts:1-10](), [agent/src/fruity/modules/webview.ts:1-15](), [agent/src/fruity/modules/jsc.ts:1-18](), [agent/src/fruity/lib/weak.ts:1-27]()

---

## RefTracker — Weak-Reference Utility

`RefTracker` is the mechanism all three introspection modules use to keep references to live Objective-C objects that need to survive across RPC calls.

### Implementation

`RefTracker` wraps an `NSMapTable` configured with `strongToWeakObjectsMapTable`. The map table holds a **strong** reference on the key side (a string handle) and a **weak** reference on the value side (the ObjC object). If the host application deallocates the object, the weak slot becomes `nil`, and the next `get()` call throws with a descriptive error.

[agent/src/fruity/lib/weak.ts:1-27]()

**Methods:**

| Method | Behaviour |
|--------|-----------|
| `put(handle, instance)` | Stores `instance` under `handle` in the `NSMapTable` |
| `has(handle)` | Returns `true` if the slot is non-null |
| `get(handle)` | Returns the object or throws `"(handle) has been deallocated"` |

A module-level singleton is created on first use via `getTracker()`. All three introspection modules call `getTracker().put(handle, instance)` when they enumerate live objects, then call `getTracker().get(handle)` when a subsequent RPC call references that handle.

Sources: [agent/src/fruity/lib/weak.ts:3-26]()

---

## classdump — ObjC Class Introspection

The `classdump` module exposes the full Objective-C class graph of the running process. It covers three distinct capabilities: the class hierarchy tree, per-module class listing, and deep per-class inspection.

### Exported Functions

| Function | Signature | Description |
|----------|-----------|-------------|
| `list` | `(scope: string) → string[]` | Lists class names filtered by scope |
| `classesForModule` | `(path: string) → string[]` | Lists classes owned by a specific dylib path |
| `hierarchy` | `() → Tree<string>` | Returns the full superclass tree |
| `inspect` | `(name: string) → ClassDetail` | Returns full introspection for a single class |

Sources: [agent/src/fruity/modules/classdump.ts:43-72](), [agent/src/fruity/modules/classdump.ts:105-122](), [agent/src/fruity/modules/classdump.ts:208-250]()

### Scope Handling in `list`

The `list` function accepts a `scope` string that controls which classes are returned. Three built-in scope values are recognised:

| Scope value | `ModuleMap` filter |
|-------------|-------------------|
| `__global__` | All loaded modules |
| `__app__` | Modules under the main bundle path |
| `__main__` | The process main module only |

Any other string is treated as a filesystem path and matched against module paths directly. The function uses `ObjC.enumerateLoadedClassesSync({ ownedBy })` internally.

[agent/src/fruity/modules/classdump.ts:49-72]()

### `ClassDetail` Type

The `inspect` function returns a `ClassDetail` object:

```
ClassDetail {
  name: string           // class name
  protocols: string[]    // adopted protocol names
  methods: Method[]      // all methods (own + inherited)
  ownMethods: string[]   // selector strings from $ownMethods
  proto: string[]        // superclass chain, root-first
  ivars: Ivar[]          // instance variables
  module: string         // dylib path ($moduleName)
  properties: Record<string, Property>  // declared properties
}
```

**`Method` type:**

| Field | Type | Source |
|-------|------|--------|
| `name` | `string` | Selector string (e.g. `- viewDidLoad`) |
| `impl` | `string` | Pointer address string |
| `types` | `string` | ObjC type encoding |

**`Ivar` type:**

| Field | Type | Source |
|-------|------|--------|
| `name` | `string` | `ivar_getName` |
| `offset` | `number` | `ivar_getOffset` |
| `type` | `string` | `ivar_getTypeEncoding` |

**`Property` type:** A `Record` keyed by attribute characters from the string `"TRC&WNOD"`, mapping each to its value string. These correspond to ObjC property attribute keys (`T` = type encoding, `R` = readonly, `C` = copy, `&` = strong, `W` = weak, `N` = nonatomic, `O` = old-style release, `D` = dynamic).

Sources: [agent/src/fruity/modules/classdump.ts:20-41](), [agent/src/fruity/modules/classdump.ts:74-103](), [agent/src/fruity/modules/classdump.ts:124-163](), [agent/src/fruity/modules/classdump.ts:165-206](), [agent/src/fruity/modules/classdump.ts:208-250]()

### Data Flow for `inspect`

**Diagram: classdump.inspect data flow**

```mermaid
flowchart TD
    A["inspect(name)"] --> B["ObjC.classes[name]"]
    B --> C["clazz.$methods.map(sel → Method)"]
    B --> D["Object.keys(clazz.$protocols)"]
    B --> E["copyIvars(clazz)\n(class_copyIvarList)"]
    B --> F["copyProperties(clazz)\n(class_copyPropertyList)"]
    B --> G["clazz.$ownMethods"]
    B --> H["superClass chain → proto[]"]
    C --> I["ClassDetail"]
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
```

Sources: [agent/src/fruity/modules/classdump.ts:208-250]()

---

## webview — WebView Enumeration and Control

The `webview` module supports both legacy `UIWebView` and modern `WKWebView` instances. Because `UIWebView` has been deprecated since iOS 12 and removed from the App Store review process, both kinds are enumerated separately.

### WebView Kinds

The constant `WebViewKinds = ["UI", "WK"] as const` defines the two supported variants. The `Kind` type is the union of these two literals.

[agent/src/fruity/modules/webview.ts:12-14]()

### Exported Functions

| Function | Signature | Description |
|----------|-----------|-------------|
| `listWK` | `() → Promise<WKWebViewInfo[]>` | Enumerates all live `WKWebView` instances |
| `listUI` | `() → Promise<UIWebViewInfo[]>` | Enumerates all live `UIWebView` instances |
| `evaluate` | `(kind, handle, js) → Promise<string>` | Runs JavaScript in the specified WebView |
| `navigate` | `(kind, handle, url) → Promise<void>` | Loads a URL in the specified WebView |

Sources: [agent/src/fruity/modules/webview.ts:97-244]()

### Returned Info Types

**`WebViewInfo` (base):**

| Field | Type |
|-------|------|
| `handle` | `string` — raw pointer |
| `kind` | `"UI"` or `"WK"` |
| `title` | `string?` |
| `url` | `string?` |

**`WKWebViewInfo` extends `WebViewInfo`:**

| Field | Description |
|-------|-------------|
| `js` | `javaScriptEnabled()` from `WKPreferences` |
| `contentJs` | `allowsContentJavaScript()` from `WKWebpagePreferences` |
| `jsAutoOpenWindow` | `javaScriptCanOpenWindowsAutomatically()` |
| `fileURLAccess` | _(field declared, not currently populated by listWK)_ |
| `universalFileAccess` | _(field declared, not currently populated by listWK)_ |

`UIWebViewInfo` is the same as `WebViewInfo` with no extra fields.

Sources: [agent/src/fruity/modules/webview.ts:65-81]()

### Instance Lifecycle

Enumeration uses the private `choose` helper that wraps `ObjC.choose` in a Promise. Each found instance is registered with `getTracker().put(handle, instance)`. Subsequent `evaluate` or `navigate` calls retrieve the object via `getInstance(kind, handle)` which calls `getTracker().get(handle)`.

All UI operations are dispatched on the main thread via `performOnMainThread` (from `@/fruity/lib/dispatch.js`). JavaScript evaluation on `WKWebView` uses an `ObjC.Block` completion handler callback.

**Diagram: webview module execution model**

```mermaid
sequenceDiagram
    participant RPC as "RPC caller"
    participant listWK as "listWK()"
    participant ObjCChoose as "ObjC.choose(WKWebView)"
    participant RefTracker as "RefTracker.put(handle, instance)"
    participant MainThread as "performOnMainThread"
    participant WKWebView as "WKWebView instance"

    RPC->>listWK: "call"
    listWK->>ObjCChoose: "enumerate live WKWebView instances"
    ObjCChoose-->>listWK: "instances[]"
    listWK->>RefTracker: "put(handle, instance) for each"
    listWK->>MainThread: "dispatch config + title fetch"
    MainThread->>WKWebView: "evaluateJavaScript_completionHandler_('document.title', block)"
    WKWebView-->>MainThread: "title string"
    MainThread-->>RPC: "WKWebViewInfo[]"
```

Sources: [agent/src/fruity/modules/webview.ts:83-95](), [agent/src/fruity/modules/webview.ts:97-130](), [agent/src/fruity/modules/webview.ts:191-193](), [agent/src/fruity/modules/webview.ts:195-219]()

### JavaScript Evaluation

- **`UIWebView`:** calls `stringByEvaluatingJavaScriptFromString_` synchronously on the main thread.
- **`WKWebView`:** calls `evaluateJavaScript_completionHandler_` with an `ObjC.Block`. The block resolves or rejects a Promise depending on whether the `error` argument is non-null.

Title fetching during `listWK` uses `WKGetTitle`, which requires the current thread to be the main thread; it throws `"Invalid thread"` otherwise.

Sources: [agent/src/fruity/modules/webview.ts:161-189](), [agent/src/fruity/modules/webview.ts:195-219]()

---

## jsc — JavaScript Context Introspection

The `jsc` module targets `JSContext` objects — the Objective-C bridge into JavaScriptCore (used by UIWebView internals, some native SDKs, and WebKit). It provides listing, global scope dumping, and script execution.

### Exported Functions

| Function | Signature | Description |
|----------|-----------|-------------|
| `list` | `() → Record<string, string>` | Returns handle → description map for all live `JSContext`s |
| `dump` | `(handle: string) → Record<string, DumpValue>` | Dumps the global object's enumerable keys |
| `run` | `(handle: string, js: string) → string` | Evaluates a script and returns the result string |

Sources: [agent/src/fruity/modules/jsc.ts:19-28](), [agent/src/fruity/modules/jsc.ts:139-180](), [agent/src/fruity/modules/jsc.ts:182-187]()

### `BridgedValue` Type System

When `dump` serialises a global key, it uses the `serialize` function. Each ObjC object is mapped to one of the following `BridgedValue` variants:

| Variant | Condition | Fields |
|---------|-----------|--------|
| `null` | Object is null | — |
| `boolean` | `__NSCFBoolean` instance | — |
| `number` | `NSNumber` instance | float |
| `string` | `NSString` instance | — |
| `BridgedArray` | `NSArray` instance | `type: "array"`, `size` |
| `BridgedDict` | `NSDictionary` instance | `type: "dict"`, `keys[]`, `size` |
| `BridgedInstance` | ObjC instance with `JSExport` protocol | `type: "instance"`, `clazz`, `handle`, `methods{}`, `properties{}` |
| `BridgedClass` | ObjC class object | `type: "class"`, `clazz` |

Function-like values extend this with `FunctionLikeDump`:

| Variant | Condition | Fields |
|---------|-----------|--------|
| `BridgedBlock` | Value is an `NSBlock` | `type: "block"`, `handle`, `invoke` (symbol string) |
| `JsFunction` | JS function (non-native-block) | `type: "function"`, `source` |

The full union `DumpValue = BridgedValue | FunctionLikeDump`.

Sources: [agent/src/fruity/modules/jsc.ts:34-66](), [agent/src/fruity/modules/jsc.ts:68-104](), [agent/src/fruity/modules/jsc.ts:125-137]()

### `BridgedInstance` and JSExport

When `serialize` encounters an ObjC instance, it calls `findJSExport(obj)`. This iterates the object's `$protocols` looking for one that itself has `"JSExport"` in its `.protocols`. If found, the protocol's `methods` and `properties` dictionaries are extracted and returned as the `methods` and `properties` maps of the `BridgedInstance`. If no `JSExport`-conforming protocol is found, `findJSExport` throws.

[agent/src/fruity/modules/jsc.ts:106-123]()

### `dump` Implementation Detail

`dump` calls `jsc.evaluateScript_("Object.keys(this)")` to get the top-level enumerable keys of the global object, then iterates each one. If a key holds a function-like value, it distinguishes between `NSBlock` (native Obj-C block) and a plain JS function by checking `val.isInstanceOf_(funcClass)` and then `obj.isKindOfClass_(ObjC.classes.NSBlock)`. For blocks, it reads the `invoke` field pointer at `handle + pointerSize * 2` and resolves it to a symbol via `DebugSymbol.fromAddress`.

[agent/src/fruity/modules/jsc.ts:139-180]()

### `run` Error Handling

`run` calls `jsc.evaluateScript_(js)`. If the result is undefined and `jsc.exception()` is non-null, it returns `jsc.exception().toString()` instead of the result. Otherwise the result value's `.toString()` is returned.

[agent/src/fruity/modules/jsc.ts:182-187]()

---

## Cross-Module Architecture Diagram

**Diagram: iOS introspection modules — code entities and relationships**

```mermaid
graph TD
    subgraph WeakRef["agent/src/fruity/lib/weak.ts"]
        RT["RefTracker\n(NSMapTable strongToWeak)"]
        getTracker["getTracker()"]
        getTracker --> RT
    end

    subgraph ClassDump["agent/src/fruity/modules/classdump.ts"]
        list["list(scope)"]
        classesForModule["classesForModule(path)"]
        hierarchy["hierarchy()"]
        inspect["inspect(name)"]
        copyIvars["copyIvars(clazz)"]
        copyProperties["copyProperties(clazz)"]
        ObjCRuntime["ObjCRuntime()\n(libobjc.A.dylib NativeFunctions)"]
        inspect --> copyIvars
        inspect --> copyProperties
        copyProperties --> ObjCRuntime
    end

    subgraph WebView["agent/src/fruity/modules/webview.ts"]
        listWK["listWK()"]
        listUI["listUI()"]
        evaluate["evaluate(kind, handle, js)"]
        navigate["navigate(kind, handle, url)"]
        choose["choose(clazz) → Promise"]
        listWK --> choose
        listUI --> choose
        evaluate --> RT
        navigate --> RT
        listWK --> RT
        listUI --> RT
    end

    subgraph JSC["agent/src/fruity/modules/jsc.ts"]
        jsc_list["list()"]
        dump["dump(handle)"]
        run["run(handle, js)"]
        serialize["serialize(obj) → BridgedValue"]
        findJSExport["findJSExport(obj)"]
        dump --> serialize
        serialize --> findJSExport
        jsc_list --> RT
        dump --> RT
        run --> RT
    end
```

Sources: [agent/src/fruity/lib/weak.ts:1-27](), [agent/src/fruity/modules/classdump.ts:43-250](), [agent/src/fruity/modules/webview.ts:83-244](), [agent/src/fruity/modules/jsc.ts:19-187]()

---

## Comparison of Instance-Tracking Patterns

All three modules follow the same handle lifecycle:

**Diagram: handle lifecycle across introspection modules**

```mermaid
sequenceDiagram
    participant GUI as "GUI / RPC client"
    participant Module as "classdump / webview / jsc"
    participant Tracker as "RefTracker (NSMapTable)"
    participant ObjC as "ObjC Runtime"

    GUI->>Module: "list() / listWK() / listUI()"
    Module->>ObjC: "ObjC.choose / chooseSync"
    ObjC-->>Module: "instances[]"
    Module->>Tracker: "put(handle, instance)"
    Module-->>GUI: "descriptors with handle strings"

    GUI->>Module: "inspect(handle) / evaluate(handle, js) / dump(handle)"
    Module->>Tracker: "get(handle)"
    alt "Object still alive"
        Tracker-->>Module: "ObjC.Object"
        Module->>ObjC: "call methods on instance"
        ObjC-->>GUI: "result"
    else "Object deallocated"
        Tracker-->>Module: "throw Error('has been deallocated')"
        Module-->>GUI: "RPC error"
    end
```

Sources: [agent/src/fruity/lib/weak.ts:14-18](), [agent/src/fruity/modules/webview.ts:107-109](), [agent/src/fruity/modules/webview.ts:143-146](), [agent/src/fruity/modules/jsc.ts:21-27]()

---

# Page: NSURLSession Network Interception

# NSURLSession Network Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/droid/hooks/jni.ts](agent/src/droid/hooks/jni.ts)
- [agent/src/fruity/hooks/url/common.ts](agent/src/fruity/hooks/url/common.ts)
- [agent/src/fruity/hooks/url/connection.ts](agent/src/fruity/hooks/url/connection.ts)
- [agent/src/fruity/hooks/url/index.ts](agent/src/fruity/hooks/url/index.ts)
- [agent/src/fruity/hooks/url/lazy.ts](agent/src/fruity/hooks/url/lazy.ts)
- [agent/src/fruity/hooks/url/session.ts](agent/src/fruity/hooks/url/session.ts)
- [agent/src/fruity/hooks/url/websocket.ts](agent/src/fruity/hooks/url/websocket.ts)
- [src/lib/store/nsurl.ts](src/lib/store/nsurl.ts)

</details>



This page covers the iOS agent's network interception subsystem, which instruments `NSURLSession`, `NSURLConnection`, and `NSURLSessionWebSocketTask` to capture HTTP/HTTPS traffic and WebSocket messages from within a target app process.

For information about how captured network events are stored and served via the backend API, see [4.3](). For the GUI component that displays this traffic, see [5.6]().

---

## Module Structure

The interception subsystem lives entirely under `agent/src/fruity/hooks/url/` and is split into five files by concern:

| File | Responsibility |
|------|---------------|
| `index.ts` | Public `start`, `stop`, `status`, `available` API; coordinates all hook installation |
| `common.ts` | Shared `NetworkEvent` types, serialization helpers, request state map, `emitNetworkEvent` |
| `session.ts` | `NSURLSession` task lifecycle hooks: `hookResume`, `hookTaskCompletion`, `hookSessionCreation`, `hookAsyncMethods` |
| `connection.ts` | `NSURLConnection` hooks: `hookConnectionCreation`, `hookAsyncMethods` |
| `websocket.ts` | `NSURLSessionWebSocketTask` send/receive hooks: `hookWebSocketMethods` |
| `lazy.ts` | Lazy delegate class hooking utilities: `hookDelegateClass`, `injectRespondsToSelector` |

Sources: [agent/src/fruity/hooks/url/index.ts:1-110]()

---

## NetworkEvent Union Type

All intercepted network activity is serialized into one of the following event shapes, all sharing a `requestId` and `timestamp` base:

**`NetworkEvent` union type** — defined in `common.ts`:

```
NetworkEvent =
  | RequestWillBeSentEvent   // request start (url, method, headers, body)
  | ResponseReceivedEvent    // HTTP response received (status, headers, mimeType)
  | DataReceivedEvent        // body chunk received (dataLength in bytes)
  | LoadingFinishedEvent     // request completed successfully
  | LoadingFailedEvent       // request failed with NSError
  | MechanismEvent           // describes which API path was used
  | WebSocketMessageEvent    // WS send or receive
```

Each event carries a `requestId` (a UUID string from `NSUUID.UUID().UUIDString()`) that ties all lifecycle events for a single HTTP request together.

`MechanismEvent.mechanism` is a human-readable string such as `"NSURLSessionDataTask (delegate: SomeClass)"` or `"NSURLSessionDownloadTask (completionHandler)"` that identifies how the request was made.

Sources: [agent/src/fruity/hooks/url/common.ts:52-102]()

---

## Serialized Payloads

Events with structured sub-objects use two interfaces for the request and response:

**`SerializedRequest`**

| Field | Type | Source |
|-------|------|--------|
| `url` | `string` | `NSURLRequest.URL().absoluteString()` |
| `method` | `string` | `NSURLRequest.HTTPMethod()` |
| `headers` | `Record<string, string>` | `NSURLRequest.allHTTPHeaderFields()` |
| `body` | `string?` | `NSURLRequest.HTTPBody()` decoded as UTF-8 |

**`SerializedResponse`**

| Field | Type | Source |
|-------|------|--------|
| `url` | `string?` | `NSURLResponse.URL().absoluteString()` |
| `mimeType` | `string?` | `NSURLResponse.MIMEType()` |
| `expectedContentLength` | `number` | `NSURLResponse.expectedContentLength()` |
| `statusCode` | `number?` | `NSHTTPURLResponse.statusCode()` (if HTTP) |
| `headers` | `Record<string, string>?` | `NSHTTPURLResponse.allHeaderFields()` |

Sources: [agent/src/fruity/hooks/url/common.ts:37-51](), [agent/src/fruity/hooks/url/common.ts:152-209]()

---

## Hooking Architecture Overview

**Diagram: Hook entry points and their targets**

```mermaid
graph TD
    start["start()"]
    start --> hookResume_NSCF["hookResume(__NSCFURLSessionTask)"]
    start --> hookResume_NSTask["hookResume(NSURLSessionTask)"]
    start --> hookResume_Local["hookResume(__NSCFLocalSessionTask)"]
    start --> hookTaskCompletion_NSCF["hookTaskCompletion(__NSCFURLSessionTask)"]
    start --> hookTaskCompletion_NS["hookTaskCompletion(NSURLSessionTask)"]
    start --> hookSessionAsyncMethods["hookAsyncMethods() [session.ts]"]
    start --> hookConnectionAsyncMethods["hookAsyncMethods() [connection.ts]"]
    start --> hookWebSocketMethods["hookWebSocketMethods()"]
    start --> hookSessionCreation["hookSessionCreation()"]
    start --> hookConnectionCreation["hookConnectionCreation()"]

    hookResume_NSCF --> delegatePath["-[delegate URLSession:task:didCompleteWithError:] etc"]
    hookSessionCreation --> delegatePath
    hookResume_NSCF -->|"lazy"| hookDelegateClass["hookDelegateClass()"]
    hookResume_NSCF -->|"lazy"| injectRespondsToSelector["injectRespondsToSelector()"]
    hookSessionCreation --> hookDelegateClass
    hookSessionCreation --> injectRespondsToSelector

    hookSessionAsyncMethods --> blockPath["completion block invoke hooking"]
    hookConnectionAsyncMethods --> blockPath
    hookWebSocketMethods --> wsPath["sendMessage: / receiveMessageWithCompletionHandler:"]
```

Sources: [agent/src/fruity/hooks/url/index.ts:54-101]()

---

## Request Identity: `getOrAssignTaskId`

Every `NSURLSessionTask` (or `NSURLConnection`) is assigned a unique request ID using `ObjC.bind`, which attaches arbitrary JavaScript data to an Objective-C object instance.

The `TaskBoundData` interface `{ id?: string }` is stored on the task. The function `getOrAssignTaskId` reads it back if present or generates a new UUID via `nextRequestId()` and binds it before returning.

This ensures that all events for the same task share the same `requestId` regardless of which hook fires first.

Sources: [agent/src/fruity/hooks/url/common.ts:33-35](), [agent/src/fruity/hooks/url/common.ts:142-150](), [agent/src/fruity/hooks/url/common.ts:111-113]()

---

## `hookResume` — Task Start Interception

**File:** `agent/src/fruity/hooks/url/session.ts`

`hookResume` attaches to the `-resume` instance method on the task class. This is the primary entry point for capturing a request as it starts.

**What it does on `onEnter`:**
1. Wraps `args[0]` as an `NSURLSessionTask`.
2. Skips `AVAggregateAssetDownloadTask` instances (media download — not HTTP).
3. **Lazily hooks the delegate**: calls `task.session().delegate()` and passes it to `hookDelegateClass` and `injectRespondsToSelector`. This covers sessions created before the hook was installed.
4. Pre-reads `currentRequest.HTTPBody()` to avoid thread-safety issues with deferred body access.
5. Assigns a request ID via `getOrAssignTaskId`.
6. Emits a `requestWillBeSent` event if the request hasn't been recorded yet.

The hook is installed on whichever classes expose `-resume` on the current iOS version:

| iOS Version | Task class with `-resume` |
|---|---|
| iOS 7 | `__NSCFLocalSessionTask` |
| iOS 8 | `NSURLSessionTask` |
| iOS 9 | `__NSCFURLSessionTask` |
| iOS 14+ | `NSURLSessionTask` |

The `start()` function installs `hookResume` on all available classes to handle all versions.

Sources: [agent/src/fruity/hooks/url/session.ts:163-200](), [agent/src/fruity/hooks/url/index.ts:60-84]()

---

## `hookSessionCreation` — Delegate Hooking at Session Initialization

**File:** `agent/src/fruity/hooks/url/session.ts`

`hookSessionCreation` attaches to `+[NSURLSession sessionWithConfiguration:delegate:delegateQueue:]` (and its `__NSURLSessionLocal` equivalent) to hook delegates at the point the session is created, rather than waiting for the first `resume`.

On `onEnter`, if `args[3]` (the delegate argument) is non-null, it immediately calls `hookDelegateClass` and `injectRespondsToSelector` on that delegate object.

Sources: [agent/src/fruity/hooks/url/session.ts:241-266]()

---

## Lazy Delegate Hooking — `hookDelegateClass` and `injectRespondsToSelector`

**File:** `agent/src/fruity/hooks/url/lazy.ts`

These two functions handle the fact that `NSURLSession` delegates are arbitrary app-defined classes. The hooks must be installed per-class, not per-instance.

### `hookDelegateClass`

Takes a delegate `ObjC.Object` and a `handlers` map of `selector → InvocationListenerCallbacks`. For each selector:
- Looks up the class by `delegate.$className`.
- Checks a `hookedMethods` set keyed by `"ClassName\tSelector"` to avoid double-hooking.
- Calls `getMethodImp` to get the IMP directly (bypasses frida-objc-bridge property accessors).
- Attaches `Interceptor.attach` and records the listener.

### `injectRespondsToSelector`

Some delegates implement `URLSession:dataTask:didReceiveData:` and `URLSession:task:didCompleteWithError:` but **not** `URLSession:dataTask:didReceiveResponse:completionHandler:`. In this case, the URL loading system won't call `didReceiveResponse:completionHandler:` on the delegate, which means the agent never gets notified about the response headers.

`injectRespondsToSelector` patches the delegate class's `-respondsToSelector:` implementation to return `YES` for `URLSession:dataTask:didReceiveResponse:completionHandler:`, causing the system to start delivering that callback. This is only applied if `didReceiveData:` or `didCompleteWithError:` is present but `didReceiveResponse:completionHandler:` is absent.

A `injectedRtsClasses` set prevents the patch from being applied more than once per class. The state is cleared by `reset()` when the tap is stopped.

Sources: [agent/src/fruity/hooks/url/lazy.ts:1-101]()

---

## Delegate Method Handlers

**File:** `agent/src/fruity/hooks/url/session.ts`

The `delegateMethodHandlers` record defines `onEnter` callbacks for the standard `NSURLSessionDelegate` / `NSURLSessionDataDelegate` / `NSURLSessionDownloadDelegate` methods:

| Selector | Action |
|---|---|
| `URLSession:task:willPerformHTTPRedirection:newRequest:completionHandler:` | Finishes current request ID, creates new ID for redirect, emits new `requestWillBeSent` with `redirectResponse` |
| `URLSession:dataTask:didReceiveResponse:completionHandler:` | Records `responseReceived`, notes mechanism with delegate class name |
| `URLSession:dataTask:didReceiveData:` | Records `dataReceived` with chunk bytes |
| `URLSession:task:didCompleteWithError:` | Records `responseReceived` (fallback), then `loadingFailed` or `loadingFinished`; removes request state |
| `URLSession:dataTask:didBecomeDownloadTask:` | Rebinds the request ID from the data task to the newly created download task |
| `URLSession:downloadTask:didWriteData:totalBytesWritten:totalBytesExpectedToWrite:` | Records response (once) and `dataReceived` with byte count |
| `URLSession:downloadTask:didFinishDownloadingToURL:` | Calls `streamFileData` to read the downloaded file and emit its contents as `dataReceived` chunks |

The redirect handler pattern deserves special note: it calls `nextRequestId()` to generate a fresh ID, then rebinds the task to it via `ObjC.bind`, effectively treating the redirect as a new request.

Sources: [agent/src/fruity/hooks/url/session.ts:56-161]()

---

## `hookTaskCompletion` — Fallback Completion Hook

**File:** `agent/src/fruity/hooks/url/session.ts`

Some tasks have neither a delegate nor a completion handler block — for example, tasks created and resumed without either. In this case the delegate and async method hooks never fire for completion.

`hookTaskCompletion` attaches to `-setState:` on the task class. When the new state is `NSURLSessionTaskStateCompleted` (value `3`):
1. It checks `hasRequestState(requestId)` — if the state has already been removed by a delegate or completion handler, it exits (avoiding duplicate events).
2. If still live, it reads `task.response()` and `task.error()` to emit `responseReceived` and `loadingFinished` or `loadingFailed`.

This is a best-effort fallback and only fires once the delegate/CH path hasn't already cleaned up the request state.

Sources: [agent/src/fruity/hooks/url/session.ts:202-239]()

---

## `hookAsyncMethods` — Block-Based Completion Handlers

**File:** `agent/src/fruity/hooks/url/session.ts`

Apps using the block-based `NSURLSession` convenience methods (e.g., `dataTaskWithRequest:completionHandler:`) do not use delegate callbacks. This function hooks those selectors directly.

**Covered selectors and their handler argument index:**

| Selector | Handler Arg Index |
|---|---|
| `dataTaskWithRequest:completionHandler:` | 3 |
| `dataTaskWithURL:completionHandler:` | 3 |
| `downloadTaskWithRequest:completionHandler:` | 3 |
| `downloadTaskWithResumeData:completionHandler:` | 3 |
| `downloadTaskWithURL:completionHandler:` | 3 |
| `uploadTaskWithRequest:fromData:completionHandler:` | 4 |
| `uploadTaskWithRequest:fromFile:completionHandler:` | 4 |

**Block hooking mechanism:**

ObjC blocks are passed as pointers. Their invoke function pointer sits at `blockPtr + 0x10`. The agent:
1. Calls `_Block_copy` on the block pointer to force it onto the heap, making the address stable. The original stack pointer becomes invalid once the runtime copies it internally.
2. Reads `blockPtr.add(0x10).readPointer()` to get the invoke function.
3. Hooks the invoke function via `Interceptor.attach`.
4. In `onLeave` of the outer selector hook, reads the returned task and binds `{ requestId, isDownload }` onto the block via `ObjC.bind`.
5. When the invoke fires, retrieves the bound metadata to emit the correct events (response, data, finished/failed).
6. Calls `_Block_release` to release the extra retain acquired by `_Block_copy`.

A `hookedInvokers` set (keyed by invoke pointer string) ensures each unique block implementation is only attached once.

**Diagram: Block-based completion handler hook flow**

```mermaid
sequenceDiagram
    participant App as "App Code"
    participant NSURLSession as "NSURLSession"
    participant hookSelector as "hookSelector onEnter/onLeave"
    participant hookCompletionInvoke as "hookCompletionInvoke"
    participant common as "common.ts (record*)"

    App->>NSURLSession: "dataTaskWithRequest:completionHandler:"
    NSURLSession->>hookSelector: "onEnter: copy block to heap, hookCompletionInvoke(heapBlock)"
    hookSelector->>hookCompletionInvoke: "attach Interceptor to invokePtr"
    NSURLSession-->>hookSelector: "onLeave: bind {requestId, isDownload} to block"
    hookSelector->>common: "recordRequestWillBeSent, recordMechanism"
    Note over App,NSURLSession: "...request executes..."
    NSURLSession->>hookCompletionInvoke: "invoke(block, data/url, response, error)"
    hookCompletionInvoke->>common: "recordResponseReceived, recordDataReceived, recordLoadingFinished/Failed"
```

Sources: [agent/src/fruity/hooks/url/session.ts:268-416]()

---

## NSURLConnection Interception

**File:** `agent/src/fruity/hooks/url/connection.ts`

The legacy `NSURLConnection` API is covered by two functions parallel to the `NSURLSession` approach:

**`hookConnectionCreation`** — hooks `initWithRequest:delegate:` and `initWithRequest:delegate:startImmediately:`. On `onEnter`, calls `hookDelegateClass` with the delegate argument.

**`hookAsyncMethods` (connection)** — hooks `+[NSURLConnection sendAsynchronousRequest:queue:completionHandler:]`. Like the session version, it hooks the block's invoke function and binds the request ID to the block. Emits `requestWillBeSent` and the mechanism string immediately on entry, then waits for block invocation to emit response/data/finished events.

The delegate method handlers for `NSURLConnection` use the same `getOrAssignConnectionId` helper (backed by `ObjC.bind`) and emit the same event types as the session handlers.

Sources: [agent/src/fruity/hooks/url/connection.ts:1-199]()

---

## WebSocket Interception

**File:** `agent/src/fruity/hooks/url/websocket.ts`

`hookWebSocketMethods` targets `__NSURLSessionWebSocketTask` and `NSURLSessionWebSocketTask` (whichever is available).

**Send path (`sendMessage:completionHandler:`):**
- `onEnter`: calls `recordWebSocketMessage("send", task, message)` immediately to capture the outgoing message while it is still live.
- Also hooks the completion block's invoke to capture send errors, using `ObjC.bind` to snapshot `requestId`, `messageType`, `dataLength`, and `messageText` onto the block before the method returns.

**Receive path (`receiveMessageWithCompletionHandler:`):**
- `onEnter`: binds the task reference to the completion block.
- The invoke hook calls `recordWebSocketMessage("receive", meta.task, message, error)`.

`recordWebSocketMessage` in `common.ts` reads `message.type()` (0 = binary data, 1 = string) and emits a `WebSocketMessageEvent` with the appropriate fields.

WebSocket messages use `task.taskIdentifier().toString()` as the request ID rather than a UUID assigned via `ObjC.bind`, since the task identifier is stable for the lifetime of a WebSocket connection.

Sources: [agent/src/fruity/hooks/url/websocket.ts:1-159](), [agent/src/fruity/hooks/url/common.ts:285-310]()

---

## Request State Lifecycle

The `requestStates` map in `common.ts` (keyed by `requestId`) tracks in-flight request metadata. The `RequestState` interface holds `{ request: NSURLRequest | null, mechanismRecorded?: boolean }`.

**Diagram: RequestState lifecycle across hook functions**

```mermaid
stateDiagram-v2
    [*] --> Active : "getRequestState(requestId) — map entry created"
    Active --> Active : "recordRequestWillBeSent / recordResponseReceived / recordDataReceived"
    Active --> Removed : "recordLoadingFinished → removeRequestState()"
    Active --> Removed : "recordLoadingFailed → removeRequestState()"
    Removed --> [*]
    Active --> CheckFallback : "hookTaskCompletion fires (setState: = 3)"
    CheckFallback --> Active : "hasRequestState() = true → emit events → removeRequestState()"
    CheckFallback --> [*] : "hasRequestState() = false → already handled, skip"
```

Sources: [agent/src/fruity/hooks/url/common.ts:104-139](), [agent/src/fruity/hooks/url/session.ts:202-239]()

---

## Event Emission

All recording functions call `emitNetworkEvent` which calls Frida's `send()` with `{ subject: "nsurl", ...event }`. The binary response body (if any) is sent as the second argument to `send()` — Frida's binary message channel — rather than as part of the JSON payload.

The server-side `NSURLStore.upsert()` method receives these events, applies them to an in-memory `CapturedRequest` object via the `merge()` function, and persists the result to SQLite. Response body bytes are written to a file in the attachments directory. See [4.3]() for details on `NSURLStore`.

Sources: [agent/src/fruity/hooks/url/common.ts:115-121](), [src/lib/store/nsurl.ts:110-165]()

---

## Start / Stop Lifecycle

The public API exported from `index.ts`:

| Function | Behavior |
|---|---|
| `start()` | Guards with `running` flag; installs all hooks; pushes `InvocationListener` handles into the `hooks` array |
| `stop()` | Sets `running = false`; calls `hook.detach()` on every element of `hooks`; clears the array; calls `reset()` from `lazy.ts` to clear `hookedMethods` and `injectedRtsClasses` sets |
| `status()` | Returns `running` boolean |
| `available()` | Returns `ObjC.available` |

The `hooks` array is the shared collection defined in `common.ts`. All hook installation functions push into it so `stop()` can unconditionally detach everything.

Sources: [agent/src/fruity/hooks/url/index.ts:52-109](), [agent/src/fruity/hooks/url/common.ts:109](), [agent/src/fruity/hooks/url/lazy.ts:98-101]()

---

## Full Hook Coverage Map

**Diagram: ObjC classes, selectors, and the agent functions that hook them**

```mermaid
graph LR
    subgraph SessionClasses["NSURLSession Task Classes"]
        NSURLSessionTask["NSURLSessionTask"]
        __NSCFURLSessionTask["__NSCFURLSessionTask"]
        __NSCFLocalSessionTask["__NSCFLocalSessionTask"]
    end

    subgraph SessionFactories["NSURLSession Factory Classes"]
        NSURLSession["NSURLSession"]
        __NSURLSessionLocal["__NSURLSessionLocal"]
    end

    subgraph ConnectionClass["NSURLConnection"]
        NSURLConnection["NSURLConnection"]
    end

    subgraph WebSocketClasses["WebSocket Classes"]
        __NSURLSessionWebSocketTask["__NSURLSessionWebSocketTask"]
        NSURLSessionWebSocketTask["NSURLSessionWebSocketTask"]
    end

    subgraph AgentFunctions["Agent Hook Functions"]
        hookResume["hookResume()\n[-resume]"]
        hookTaskCompletion["hookTaskCompletion()\n[-setState:]"]
        hookSessionCreation["hookSessionCreation()\n[+sessionWithConfiguration:delegate:delegateQueue:]"]
        hookSessionAsync["hookAsyncMethods() [session.ts]\n[dataTaskWith... / uploadTaskWith...]"]
        hookConnectionCreation["hookConnectionCreation()\n[-initWithRequest:delegate:...]"]
        hookConnectionAsync["hookAsyncMethods() [connection.ts]\n[+sendAsynchronousRequest:queue:completionHandler:]"]
        hookWebSocketMethods["hookWebSocketMethods()\n[-sendMessage:completionHandler:]\n[-receiveMessageWithCompletionHandler:]"]
        hookDelegateClass["hookDelegateClass()\nURLSession delegate selectors"]
    end

    NSURLSessionTask --> hookResume
    NSURLSessionTask --> hookTaskCompletion
    __NSCFURLSessionTask --> hookResume
    __NSCFURLSessionTask --> hookTaskCompletion
    __NSCFLocalSessionTask --> hookResume
    NSURLSession --> hookSessionCreation
    NSURLSession --> hookSessionAsync
    __NSURLSessionLocal --> hookSessionCreation
    __NSURLSessionLocal --> hookSessionAsync
    NSURLConnection --> hookConnectionCreation
    NSURLConnection --> hookConnectionAsync
    __NSURLSessionWebSocketTask --> hookWebSocketMethods
    NSURLSessionWebSocketTask --> hookWebSocketMethods
    hookResume --> hookDelegateClass
    hookSessionCreation --> hookDelegateClass
    hookConnectionCreation --> hookDelegateClass
```

Sources: [agent/src/fruity/hooks/url/index.ts:54-101](), [agent/src/fruity/hooks/url/session.ts:163-266](), [agent/src/fruity/hooks/url/connection.ts:98-199](), [agent/src/fruity/hooks/url/websocket.ts:25-159]()

---

# Page: iOS Hook System

# iOS Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/common/threads.ts](agent/src/common/threads.ts)
- [agent/src/droid/router.ts](agent/src/droid/router.ts)
- [agent/src/fruity/hooks/firebase.ts](agent/src/fruity/hooks/firebase.ts)
- [agent/src/fruity/hooks/index.ts](agent/src/fruity/hooks/index.ts)
- [agent/src/fruity/router.ts](agent/src/fruity/router.ts)
- [gui/src/App.tsx](gui/src/App.tsx)
- [gui/src/components/panels/ThreadsPanel.tsx](gui/src/components/panels/ThreadsPanel.tsx)

</details>



This page documents the iOS agent's hook management system: the built-in hook groups, the `createNative` lifecycle API, the `UserHook` interface for user-defined hooks, and the Firebase Firestore monitoring implementation.

For details on native function hooks shared between iOS and Android, see [Common Agent Modules](#6.3). For information on NSURLSession network interception (a separate hook subsystem), see [NSURLSession Network Interception](#6.1.3). The GUI panel that drives hook activation is documented in [Runtime Event Monitoring](#5.7).

---

## Overview

The iOS hook system is implemented in [agent/src/fruity/hooks/index.ts]() and is exposed to the router as the `hook` namespace via [agent/src/fruity/router.ts:8,44](). It provides two distinct capabilities:

1. **Built-in hook groups** — pre-written Frida interceptors for six security-relevant subsystems, activated and deactivated by name at runtime.
2. **User-defined hook reporting** — aggregation of all currently-active ObjC method hooks and native function hooks installed through the REPL.

---

## Hook Groups

The constant `HOOK_GROUPS` at [agent/src/fruity/hooks/index.ts:12-19]() defines the full set of available built-in groups:

| Group name | Source module | Functions called |
|---|---|---|
| `pasteboard` | `./pasteboard.js` | `pasteboard.monitor()` |
| `fileops` | `./fileops.js` | `fileops.monitor()` |
| `deviceid` | `./deviceid.js` | `deviceid.spoof()` |
| `biometric` | `./biometric.js` | `biometric.bypass()` |
| `sqlite` | `./sqlite.js` | `sqlite.open()`, `sqlite.bind()`, `sqlite.prepare()`, `sqlite.exec()` |
| `firebase` | `./firebase.js` | `firebase.query()`, `firebase.write()` |

Each group is mapped to its interceptors by the `get(group)` dispatch function at [agent/src/fruity/hooks/index.ts:21-40]().

**Hook group dispatch diagram:**

```mermaid
flowchart TD
    A["get(group)"] --> B{"group"}
    B -->|"\"pasteboard\""| C["pasteboard.monitor()"]
    B -->|"\"fileops\""| D["fileops.monitor()"]
    B -->|"\"deviceid\""| E["deviceid.spoof()"]
    B -->|"\"biometric\""| F["biometric.bypass()"]
    B -->|"\"sqlite\""| G["sqlite.open()\nsqlite.bind()\nsqlite.prepare()\nsqlite.exec()"]
    B -->|"\"firebase\""| H["firebase.query()\nfirebase.write()"]
    C & D & E & F & G & H --> I["InvocationListener[]"]
```

Sources: [agent/src/fruity/hooks/index.ts:1-43]()

---

## createNative Lifecycle API

The four exported RPC functions — `list`, `status`, `start`, `stop` — are produced by `createNative` from `@/common/hooks/group.js`:

```
[agent/src/fruity/hooks/index.ts:42]
const { list, status, start, stop } = createNative(HOOK_GROUPS, get);
```

`createNative` receives the `HOOK_GROUPS` tuple and the `get` dispatch function. It manages a map of group name → active `InvocationListener[]` instances internally.

| Exported function | Signature | Behavior |
|---|---|---|
| `list` | `() => string[]` | Returns all group names from `HOOK_GROUPS` |
| `status` | `(group: string) => boolean` | Returns whether a group currently has active listeners |
| `start` | `(group: string) => void` | Calls `get(group)`, stores the resulting listeners |
| `stop` | `(group: string) => void` | Calls `.detach()` on each listener for the group |

Sources: [agent/src/fruity/hooks/index.ts:42-43]()

---

## UserHook Interface

User-defined hooks installed interactively through the REPL (via the `objc` and `native` modules) are reported through the `userHooks()` function:

```typescript
// agent/src/fruity/hooks/index.ts:48-54
export interface UserHook {
  type: "objc" | "native";
  module?: string | null;
  cls?: string;
  name: string;
  sig?: { args: string[]; returns: string };
}
```

`userHooks()` ([agent/src/fruity/hooks/index.ts:59-82]()) aggregates both sources:

- **ObjC hooks**: iterates `objc.list()` (from `./objc.js`) — each entry becomes `{ type: "objc", cls, name: sel }`.
- **Native hooks**: iterates `native.list()` (from `@/common/hooks/native.js`) — each entry becomes `{ type: "native", module, name, sig }`.

**UserHook aggregation diagram:**

```mermaid
flowchart LR
    A["userHooks()"] --> B["objc.list()"]
    A --> C["native.list()"]
    B --> D["UserHook\ntype=objc\ncls, name=sel"]
    C --> E["UserHook\ntype=native\nmodule, name, sig"]
    D --> F["UserHook[]"]
    E --> F
```

Sources: [agent/src/fruity/hooks/index.ts:48-82]()

---

## Firebase Firestore Monitoring

The `firebase` hook group is implemented in [agent/src/fruity/hooks/firebase.ts](). It instruments the Firebase iOS SDK (`FirebaseFirestore`) to intercept Firestore queries and writes.

### Data Structures

```typescript
// agent/src/fruity/hooks/firebase.ts:8-17
interface WhereClause {
  field: string;
  value: string;
}

interface QueryInfo {
  type: "collection" | "doc";
  path: string;
  whereClauses: WhereClause[];
}
```

`queryStack: QueryInfo[]` ([agent/src/fruity/hooks/firebase.ts:19]()) is a module-level array that accumulates query state across multiple ObjC method calls before the query is executed. Because Firestore query building is a chain of calls, the stack correlates those calls before emitting a single event.

### query() — Intercepted ObjC Methods

`query()` ([agent/src/fruity/hooks/firebase.ts:137-145]()) composes four internal functions:

| Function | ObjC target | Action |
|---|---|---|
| `hookCollection()` | `FIRFirestore - collectionWithPath:` | Pushes a new `QueryInfo` with `type: "collection"` onto `queryStack` |
| `hookDocument()` | `FIRCollectionReference - documentWithPath:` | Pushes a new `QueryInfo` with `type: "doc"` and emits a `hook`/`firebase` event |
| `hookWhere()` | `FIRQuery - queryWhereField:isEqualTo:` | Appends a `WhereClause` to the top `QueryInfo` on `queryStack` |
| `hookExec()` | `FIRQuery` — 6 execution selectors | Pops the top `QueryInfo` and emits the full query as a `hook`/`firebase` event |

The six execution selectors intercepted by `hookExec()` ([agent/src/fruity/hooks/firebase.ts:96-132]()):
- `- getDocuments`
- `- addSnapshotListener:`
- `- getDocument`
- `- addDocumentSnapshotListener:`
- `- getDocumentsWithCompletion:`
- `- getDocumentWithCompletion:`

### write() — Intercepted Write Methods

`write()` ([agent/src/fruity/hooks/firebase.ts:152-189]()) hooks `FIRDocumentReference` write operations:

| Selector | Type label |
|---|---|
| `- setData:completion:` | `set` |
| `- setData:` | `set` |
| `- updateData:completion:` | `update` |
| `- updateData:` | `update` |

Each write interception calls `toJS(data)` (from `@/fruity/bridge/object.js`) to serialize the NSDictionary argument and formats the event line as `firebase.doc("<path>").<type>(<json>)`.

### Event Shape

All Firebase events are sent via Frida's `send()` with this shape:

```
{
  subject: "hook",
  category: "firebase",
  symbol: "-[ClassName selectorName]",
  dir: "enter",
  line: "firebase.collection(...).where(...)",
  backtrace: bt(this.context),
  extra: { op: "query" | "doc" | "set" | "update", ... }
}
```

`bt(this.context)` is imported from `@/common/hooks/context.js` and provides a formatted backtrace.

**Firebase query lifecycle diagram:**

```mermaid
sequenceDiagram
    participant App as "iOS App"
    participant C as "hookCollection()\nFIRFirestore"
    participant W as "hookWhere()\nFIRQuery"
    participant E as "hookExec()\nFIRQuery"
    participant S as "queryStack[]"
    participant Relay as "send() → relay"

    App->>C: "collectionWithPath:"
    C->>S: "push QueryInfo{type:collection}"
    App->>W: "queryWhereField:isEqualTo:"
    W->>S: "append WhereClause to top"
    App->>E: "getDocumentsWithCompletion:"
    E->>S: "pop QueryInfo"
    E->>Relay: "send hook/firebase event"
```

Sources: [agent/src/fruity/hooks/firebase.ts:1-189]()

---

## Router Registration

The `hook` namespace is registered in the fruity router at [agent/src/fruity/router.ts:8,44](). The full export surface accessible over RPC is:

| RPC path | Function |
|---|---|
| `hook.list` | List available group names |
| `hook.status` | Check if a group is active |
| `hook.start` | Activate a hook group |
| `hook.stop` | Deactivate a hook group |
| `hook.userHooks` | Return all active user-defined hooks |

Sources: [agent/src/fruity/router.ts:8,44](), [agent/src/fruity/hooks/index.ts:42-43]()

---

# Page: Android Agent (Droid)

# Android Agent (Droid)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/common/threads.ts](agent/src/common/threads.ts)
- [agent/src/droid/index.ts](agent/src/droid/index.ts)
- [agent/src/droid/lib/weak.ts](agent/src/droid/lib/weak.ts)
- [agent/src/droid/modules/classes.ts](agent/src/droid/modules/classes.ts)
- [agent/src/droid/modules/lsof.ts](agent/src/droid/modules/lsof.ts)
- [agent/src/droid/modules/rn.ts](agent/src/droid/modules/rn.ts)
- [agent/src/droid/router.ts](agent/src/droid/router.ts)
- [agent/src/droid/tests.ts](agent/src/droid/tests.ts)
- [agent/src/fruity/index.ts](agent/src/fruity/index.ts)
- [agent/src/fruity/lib/weak.ts](agent/src/fruity/lib/weak.ts)
- [agent/src/fruity/modules/jsc.ts](agent/src/fruity/modules/jsc.ts)
- [agent/src/fruity/modules/rn.ts](agent/src/fruity/modules/rn.ts)
- [agent/src/fruity/modules/webview.ts](agent/src/fruity/modules/webview.ts)
- [agent/src/fruity/router.ts](agent/src/fruity/router.ts)
- [agent/src/fruity/tests.ts](agent/src/fruity/tests.ts)
- [gui/src/App.tsx](gui/src/App.tsx)
- [gui/src/components/panels/ThreadsPanel.tsx](gui/src/components/panels/ThreadsPanel.tsx)
- [gui/src/components/shared/CrashDialog.tsx](gui/src/components/shared/CrashDialog.tsx)
- [gui/src/components/tabs/DroidKeystoreTab.tsx](gui/src/components/tabs/DroidKeystoreTab.tsx)
- [gui/src/components/tabs/DroidProvidersTab.tsx](gui/src/components/tabs/DroidProvidersTab.tsx)
- [gui/src/components/tabs/InfoPlistInsights.tsx](gui/src/components/tabs/InfoPlistInsights.tsx)
- [gui/src/components/tabs/TextEditorTab.tsx](gui/src/components/tabs/TextEditorTab.tsx)
- [gui/src/components/ui/alert-dialog.tsx](gui/src/components/ui/alert-dialog.tsx)
- [gui/src/components/ui/button.tsx](gui/src/components/ui/button.tsx)
- [gui/src/components/ui/calendar.tsx](gui/src/components/ui/calendar.tsx)
- [gui/src/components/ui/popover.tsx](gui/src/components/ui/popover.tsx)
- [scripts/skills.ts](scripts/skills.ts)
- [skills/.gitkeep](skills/.gitkeep)

</details>



This page documents the Android Frida agent (`droid`): its entry point, `rpc.exports` contract, module registry, and every platform-specific module it exposes. For the iOS agent, see [iOS Agent (Fruity)](#6.1). For modules shared between both platforms (`memory`, `native`, `sqlite`, `symbol`, `script`, `syslog`, `threads`), see [Common Agent Modules](#6.3). For how the GUI communicates with this agent over Socket.IO, see [WebSocket & RPC Layer](#4.2).

---

## Entry Point

The agent bundle is rooted at [agent/src/droid/index.ts]().

Unlike the iOS agent, the droid entry point has no platform-level initialization code (no `NSAutoreleasePool`, no idle-timer suppression). It simply wires up the four exported RPC symbols:

```
rpc.exports = { invoke, interfaces, restore, snapshot }
```

| Export | Source | Purpose |
|--------|--------|---------|
| `invoke` | `./registry.js` | Dispatches `(namespace, method, args[])` to the module router |
| `interfaces` | `./registry.js` | Returns the full module interface map for GUI type generation |
| `restore` | `./taps.js` | Re-applies a saved array of `TapRule` objects after agent reload |
| `snapshot` | `./taps.js` | Returns the current live `TapRule[]` for session persistence |

Sources: [agent/src/droid/index.ts]()

---

## Module Registry

[agent/src/droid/router.ts]() assembles every capability into a single flat object that the registry dispatches into.

**Droid agent module graph:**

```mermaid
graph TD
    subgraph "agent/src/droid/index.ts"
        rpc["rpc.exports\n{invoke, interfaces, restore, snapshot}"]
    end

    subgraph "agent/src/droid/router.ts"
        router["default export\n(module registry object)"]
    end

    subgraph "Platform Modules (agent/src/droid/modules/)"
        activities["activities"]
        app["app"]
        classes["classes"]
        crypto["crypto/index"]
        device["device"]
        fs["fs"]
        hook["hooks/index"]
        keystore["keystore"]
        lsof["lsof"]
        manifest["manifest"]
        provider["provider"]
        receivers["receivers"]
        rn["rn"]
        services["services"]
    end

    subgraph "Common Modules (@/common/)"
        memory["memory"]
        native["hooks/native"]
        sqlite["sqlite"]
        symbol["symbol"]
        script["script"]
        syslog["syslog"]
        threads["threads"]
    end

    subgraph "agent/src/droid/taps.ts"
        taps["taps"]
    end

    rpc --> router
    router --> activities & app & classes & crypto & device & fs
    router --> hook & keystore & lsof & manifest & provider & receivers & rn & services
    router --> memory & native & sqlite & symbol & script & syslog & threads & taps
```

Sources: [agent/src/droid/router.ts](), [agent/src/droid/index.ts]()

---

## Platform-Specific Module Reference

The table below covers every module defined under `agent/src/droid/modules/`. Common modules are omitted here; see [Common Agent Modules](#6.3).

| Module key | File | Primary exported functions |
|------------|------|---------------------------|
| `activities` | `modules/activities.ts` | `list()`, `start(intent)` |
| `app` | `modules/app.ts` | App-level context/info |
| `classes` | `modules/classes.ts` | `list()`, `inspect(name)` |
| `crypto` | `crypto/index.ts` | Crypto hook tap |
| `device` | `modules/device.ts` | `info()`, `properties()` |
| `fs` | `modules/fs.ts` | `roots()`, `ls()`, `attrs()`, `text()`, `saveText()`, `data()`, `preview()`, `cp()`, `mv()`, `rm()` |
| `hook` | `hooks/index.ts` | `list()`, `status()`, `start()`, `stop()` |
| `keystore` | `modules/keystore.ts` | `aliases()`, `info(alias)` |
| `lsof` | `modules/lsof.ts` | `fds()` |
| `manifest` | `modules/manifest.ts` | Manifest parsing |
| `provider` | `modules/provider.ts` | `list()`, `query(uri, opts?)`, `insert()`, `update()`, `del()` |
| `receivers` | `modules/receivers.ts` | `list()`, `send(intent)` |
| `rn` | `modules/rn.ts` | `arch()`, `list()`, `inject(handle, arch, script)` |
| `services` | `modules/services.ts` | `list()`, `start()`, `stop()` |

Sources: [agent/src/droid/router.ts](), [agent/src/droid/modules/classes.ts](), [agent/src/droid/modules/lsof.ts](), [agent/src/droid/modules/rn.ts](), [agent/src/droid/tests.ts]()

---

## Android Component Modules

### `activities`, `services`, `receivers`

All three modules follow the same list/action pattern. Each exposes a `list()` function that reads the component registry from the running process and returns an array of entries shaped as:

```
{ name: string, exported: boolean, permission: string | null }
```

Additional verbs per module:

| Module | Extra functions |
|--------|----------------|
| `activities` | `start(intentOptions)` — fires an Activity via Intent |
| `services` | `start(intentOptions)`, `stop(intentOptions)` |
| `receivers` | `send(intentOptions)` — fires a broadcast |

Sources: [agent/src/droid/tests.ts:60-140]()

---

### `provider`

Wraps Android's `ContentProvider` API for runtime data access.

**`list()`** returns `ProviderEntry[]`:
```
{ name: string, authority: string, exported: boolean }
```

**`query(uri, options?)`** returns `QueryResult`:
```
{ columns: string[], rows: (string | null)[][] }
```

`QueryOptions` fields: `projection`, `selection`, `selectionArgs`, `sortOrder`.

Additional mutation functions: `insert(uri, values)`, `update(uri, values, selection?, args?)`, `del(uri, selection?, args?)`.

The GUI surfaces this through `DroidProvidersTab`, which calls `api.provider.list()` then `api.provider.query()` with user-supplied parameters.

Sources: [agent/src/droid/tests.ts:142-200](), [gui/src/components/tabs/DroidProvidersTab.tsx:147-151]()

---

### `device`

**`info()`** returns a structured `DeviceInfo` object:
```
{ model, brand, manufacturer, sdk, release, fingerprint }
```

**`properties()`** returns the full Android system property map as `Record<string, string>`, analogous to `getprop` on the shell.

Sources: [agent/src/droid/tests.ts:32-57]()

---

### `fs`

Provides file-system access inside the target app's sandbox and beyond (within process permissions).

**`roots()`** returns `{ home: string }` — the app's data directory path, used as the default starting point in the file explorer.

**`ls(path)`** returns `{ cwd: string, list: MetaData[] }` where each `MetaData` is:
```
{ name, dir, size, created, symlink, writable }
```

**`attrs(path)`** returns `{ uid, gid, perm, size, type, created }`.

Read functions: `text(path)` → `string`, `data(path)` → `ArrayBuffer`, `preview(path)` → `ArrayBuffer` (size-limited).

Write/modify functions: `saveText(path, content)`, `cp(src, dst)`, `mv(src, dst)`, `rm(path)`.

The GUI uses `droid.fs.preview` in `TextEditorTab` [gui/src/components/tabs/TextEditorTab.tsx:145-145]() and in `HexPreviewTab` for binary viewing.

Sources: [agent/src/droid/tests.ts:202-368]()

---

### `keystore`

Inspects entries in the Android Keystore system.

**`aliases()`** returns `KeystoreAlias[]`:
```
{ alias: string, entryType: string, algorithm: string | null }
```

**`info(alias)`** returns `KeyInfo | null`:

| Field | Type | Description |
|-------|------|-------------|
| `alias` | `string` | Keystore alias name |
| `algorithm` | `string` | Key algorithm (e.g. `AES`, `RSA`) |
| `keySize` | `number` | Key size in bits |
| `origin` | `number` | 1=GENERATED, 2=IMPORTED, 4=UNKNOWN |
| `purposes` | `number` | Bitmask: 1=ENCRYPT, 2=DECRYPT, 4=SIGN, 8=VERIFY |
| `blockModes` | `string[]` | Block cipher modes |
| `digests` | `string[]` | Digest algorithms |
| `isInsideSecureHardware` | `boolean \| null` | StrongBox/TEE backed |
| `isUserAuthenticationRequired` | `boolean \| null` | Auth gate |

Sources: [gui/src/components/tabs/DroidKeystoreTab.tsx:17-45](), [gui/src/components/tabs/DroidKeystoreTab.tsx:100-106]()

---

### `lsof`

Enumerates open file descriptors in the current process by reading Linux `/proc/self/fd` and correlating them with `/proc/self/net/tcp`, `tcp6`, `udp`, `udp6`.

**`fds()`** returns `FileDescriptor[]`, which is a union:

```
TcpEntry  { fd, type: "tcp"|"tcp6", localIp, localPort, remoteIp, remotePort, state, inode }
UdpEntry  { fd, type: "udp"|"udp6", localIp, localPort, remoteIp, remotePort, inode }
FileEntry { fd, type: "file", path }
```

The implementation uses native `open`, `read`, `readlink`, `opendir`, `readdir`, `closedir` via `NativeFunction` rather than the Java bridge, so it works even in non-Java processes.

Sources: [agent/src/droid/modules/lsof.ts:1-355]()

---

### `classes`

Provides Java class inspection via `frida-java-bridge`.

**`list()`** calls `Java.enumerateLoadedClassesSync()` and returns a flat `string[]` of all class names currently loaded in the Dalvik/ART runtime.

**`inspect(name)`** returns a `JavaClassDetail` object built from Java Reflection:

```mermaid
classDiagram
    class "JavaClassDetail" {
        +name: string
        +superClass: string|null
        +interfaces: string[]
        +methods: JavaMethod[]
        +ownMethods: string[]
        +fields: JavaField[]
    }

    class "JavaMethod" {
        +name: string
        +returnType: string
        +argumentTypes: string[]
        +isStatic: boolean
    }

    class "JavaField" {
        +name: string
        +type: string
        +isStatic: boolean
    }

    "JavaClassDetail" --> "JavaMethod"
    "JavaClassDetail" --> "JavaField"
```

`ownMethods` is a `string[]` of just the method names from `getDeclaredMethods()`. `methods` is the fully-typed `JavaMethod[]`. The `isStatic` flag is resolved via `java.lang.reflect.Modifier.isStatic(mods)`.

All work inside `perform()`, the common helper that wraps calls in `Java.perform()`.

Sources: [agent/src/droid/modules/classes.ts:1-100]()

---

## React Native Integration (`rn`)

The `rn` module detects and interacts with the React Native runtime embedded in the target app. It mirrors the iOS `rn` module in API shape but uses the Java bridge.

**Supported RN architectures:**

| Arch | Java class |
|------|------------|
| `legacy` | `com.facebook.react.bridge.CatalystInstanceImpl` |
| `bridgeless` | `com.facebook.react.runtime.ReactInstance` |

**`arch()`** checks both class names via `Java.use()` and returns `{ legacy: boolean, bridgeless: boolean }`.

**`list()`** calls `Java.choose()` for each present class, tracks each instance via `RefTracker` (using `System.identityHashCode` as the handle), and returns `RNInstance[]`:
```
{ className, arch, handle }
```

**`inject(handle, arch, script)`** writes a JS bundle to a temp file, then calls the appropriate load method on the tracked instance:

| Arch | Load call |
|------|-----------|
| `legacy` | `instance.loadScriptFromFile(path, url, false)` |
| `bridgeless` | `instance.loadJSBundleFromFile(path, url)` |

The callback mechanism hooks `com.facebook.react.modules.dialog.DialogModule.showAlert` to intercept the return value from injected code, paralleling the iOS hook on `RCTAlertManager`.

`hookBundleLoader()` patches `CatalystInstanceImpl.loadScriptFromFile` to extract bundle bytes and emit them via `sendHermesByteCode` for Hermes bytecode analysis.

Sources: [agent/src/droid/modules/rn.ts:1-135]()

---

## RefTracker (Weak Reference Utility)

[agent/src/droid/lib/weak.ts]() provides `RefTracker`, the Android-side equivalent of the iOS `RefTracker` in `agent/src/fruity/lib/weak.ts`.

Because Dalvik/ART can garbage-collect Java objects independently, `RefTracker` wraps each instance in a `java.lang.ref.WeakReference`:

```
class RefTracker {
  trackers: Map<string, Java.Wrapper>   // handle → WeakReference
  put(handle, instance)                  // wraps in WeakReference.$new()
  get(handle): Java.Wrapper             // dereferences, throws if GC'd
  has(handle): boolean                  // checks liveness, auto-cleans dead refs
}
```

On `get()`, if the reference has been collected, the entry is removed and an error is thrown. The caller (typically `rn.inject`) must handle this gracefully. Handles are typically `System.identityHashCode(instance)` stringified.

**Comparison with iOS RefTracker:**

| | iOS (`fruity/lib/weak.ts`) | Android (`droid/lib/weak.ts`) |
|--|--|--|
| Backing store | `NSMapTable.strongToWeakObjectsMapTable()` | `Map<string, WeakReference>` |
| Handle source | `instance.handle.toString()` | `System.identityHashCode(instance)` |
| Dead-ref behavior | ObjC returns `null` from `objectForKey_` | Java `weakRef.get()` returns `null` |
| Auto-cleanup | No | Yes — `has()` and `get()` prune dead entries |

Sources: [agent/src/droid/lib/weak.ts:1-45](), [agent/src/fruity/lib/weak.ts:1-26]()

---

## TapRule System

The droid agent participates in the same `TapRule` lifecycle as the iOS agent:

- **`taps.restore(rules)`** — called by `rpc.exports.restore` on session reconnect; re-activates any taps that were running before detach.
- **`taps.snapshot()`** — called by `rpc.exports.snapshot`; returns the current active `TapRule[]` so the server can persist them.

The `taps` module lives at [agent/src/droid/taps.ts](). Individual taps are activated by modules (`crypto`, `hook`, etc.) through the common tap registry. For the full `TapRule` type and tap lifecycle, see [Frida Agents](#6).

Sources: [agent/src/droid/index.ts:3-16](), [agent/src/droid/router.ts:16-16]()

---

## Data Flow: GUI → Agent Invocation

The diagram below traces a complete call from a GUI component to an agent module function, mapping each layer to its code entity.

```mermaid
sequenceDiagram
    participant "DroidProvidersTab" as GUI
    participant "useDroidMutation" as Hook
    participant "AsyncDroidRPC" as RPC
    participant "Socket.IO /session" as WS
    participant "rpc.exports.invoke" as Agent
    participant "provider.query()" as Module

    GUI->>Hook: "api.provider.query(uri, opts)"
    Hook->>RPC: "droid.provider.query"
    RPC->>WS: "emit invoke {ns:'provider', method:'query', args}"
    WS->>Agent: "invoke('provider', 'query', [uri, opts])"
    Agent->>Module: "router.provider.query(uri, opts)"
    Module-->>Agent: "QueryResult"
    Agent-->>WS: "return QueryResult"
    WS-->>RPC: "resolve promise"
    RPC-->>Hook: "QueryResult"
    Hook-->>GUI: "mutation.data"
```

Sources: [agent/src/droid/index.ts:7-12](), [agent/src/droid/router.ts:26-49](), [gui/src/components/tabs/DroidProvidersTab.tsx:147-151]()

---

# Page: Common Agent Modules

# Common Agent Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/common/threads.ts](agent/src/common/threads.ts)
- [agent/src/droid/lib/weak.ts](agent/src/droid/lib/weak.ts)
- [agent/src/droid/modules/classes.ts](agent/src/droid/modules/classes.ts)
- [agent/src/droid/modules/rn.ts](agent/src/droid/modules/rn.ts)
- [agent/src/droid/router.ts](agent/src/droid/router.ts)
- [agent/src/fruity/lib/weak.ts](agent/src/fruity/lib/weak.ts)
- [agent/src/fruity/modules/jsc.ts](agent/src/fruity/modules/jsc.ts)
- [agent/src/fruity/modules/rn.ts](agent/src/fruity/modules/rn.ts)
- [agent/src/fruity/modules/webview.ts](agent/src/fruity/modules/webview.ts)
- [agent/src/fruity/router.ts](agent/src/fruity/router.ts)
- [gui/src/App.tsx](gui/src/App.tsx)
- [gui/src/components/panels/ThreadsPanel.tsx](gui/src/components/panels/ThreadsPanel.tsx)
- [gui/src/lib/rpc.ts](gui/src/lib/rpc.ts)
- [src/ws.ts](src/ws.ts)

</details>



This page documents the modules located in `agent/src/common/` that are shared between both the iOS agent (`fruity`) and the Android agent (`droid`). These modules implement platform-independent analysis capabilities built on top of the Frida JavaScript API. They are registered in both agent routers under the same namespace names, giving GUI components a single, consistent RPC surface regardless of which platform is attached.

For platform-specific modules — iOS-only logic like `classdump`, `keychain`, `cookies`, and `userdefaults` — see [iOS Core Modules](#6.1.1). For Android-only modules like `activities`, `manifest`, and `keystore`, see [Android Agent (Droid)](#6.2). For the RPC mechanism that calls into these modules from the GUI, see [WebSocket & RPC Layer](#4.2).

---

## Module Registration

Both routers import all common modules from the `@/common/` path alias and re-export them as named properties of the default export object. The property name becomes the RPC namespace used in GUI calls.

**Common module imports in the fruity router**

[agent/src/fruity/router.ts:24-31]()

**Common module imports in the droid router**

[agent/src/droid/router.ts:18-24]()

**Module-to-source mapping diagram**

```mermaid
graph LR
    subgraph "agent/src/fruity/router.ts"
        FR["fruity router"]
    end
    subgraph "agent/src/droid/router.ts"
        DR["droid router"]
    end
    subgraph "agent/src/common/"
        SYM["symbol.ts"]
        MEM["memory.ts"]
        NAT["hooks/native.ts"]
        SQL["sqlite.ts"]
        SCR["script.ts"]
        SYS["syslog.ts"]
        THR["threads.ts"]
        HRM["hermes.ts"]
    end

    FR -->|"symbol"| SYM
    FR -->|"memory"| MEM
    FR -->|"native"| NAT
    FR -->|"sqlite"| SQL
    FR -->|"script"| SCR
    FR -->|"syslog"| SYS
    FR -->|"threads"| THR

    DR -->|"symbol"| SYM
    DR -->|"memory"| MEM
    DR -->|"native"| NAT
    DR -->|"sqlite"| SQL
    DR -->|"script"| SCR
    DR -->|"syslog"| SYS
    DR -->|"threads"| THR
```

Sources: [agent/src/fruity/router.ts:24-31](), [agent/src/droid/router.ts:18-24]()

---

## CommonRPC Type

The GUI defines a `CommonRPC` type in `gui/src/lib/rpc.ts` that explicitly enumerates the shared surface callable from either platform:

```typescript
export type CommonRPC = Pick<
  AsyncFruityRPC,
  "symbol" | "memory" | "native" | "sqlite" | "script" | "syslog" | "rn" | "threads"
>;
```

This type is derived from `AsyncFruityRPC` (which is itself a `RemoteRPC<FruityRPCRoute>`) since the fruity type registry is used as the canonical reference. The `rn` namespace is included here because both platforms expose matching `arch()`, `list()`, and `inject()` exports, even though their implementations live in platform-specific files rather than `agent/src/common/`.

Sources: [gui/src/lib/rpc.ts:260-263]()

---

## Module Reference

### `symbol` — Module and Symbol Enumeration

**Source:** `agent/src/common/symbol.ts`

Wraps Frida's `Process` and `Module` APIs to enumerate loaded modules and their contents.

| Exported Function | Description |
|---|---|
| `list()` | Returns all loaded modules (`Process.enumerateModules()`) |
| `imports(name)` | Returns imports of the named module |
| `exports(name)` | Returns exports of the named module |
| `sections(name)` | Returns sections of the named module |
| `symbols(name)` | Returns debug symbols for the named module |

Used by: `ModulesPanel`, the imports/exports/symbols/sections detail tabs. See [Binary Analysis](#5.4).

---

### `memory` — Memory Read, Write, and Scan

**Source:** `agent/src/common/memory.ts`

Provides direct memory access and pattern scanning. The `scan` function is asynchronous and emits events progressively via the Socket.IO `memoryScan` channel rather than returning a single result.

**`MemoryScanEvent` type** (defined in `gui/src/lib/rpc.ts`):

[gui/src/lib/rpc.ts:206-213]()

| Field | Type | Description |
|---|---|---|
| `event` | `"match" \| "progress" \| "done"` | Event phase |
| `address` | `string?` | Matched address (on `"match"`) |
| `size` | `number?` | Match size in bytes |
| `current` | `number?` | Bytes scanned so far (on `"progress"`) |
| `total` | `number?` | Total bytes to scan |
| `count` | `number?` | Total matches found (on `"done"`) |

| Exported Function | Description |
|---|---|
| `read(address, size)` | Reads `size` bytes at `address`, returns base64 or hex |
| `write(address, bytes)` | Writes byte array to `address` |
| `scan(pattern)` | Initiates a memory scan; results are streamed as `memoryScan` Socket.IO events |

**Memory scan event flow diagram**

```mermaid
sequenceDiagram
    participant GUI as "GUI (MemoryTab)"
    participant WS as "Socket.IO /session"
    participant Agent as "common/memory.ts"

    GUI->>WS: "rpc('memory', 'scan', [pattern])"
    WS->>Agent: "scan(pattern)"
    Agent-->>WS: "emit 'memoryScan' {event:'progress'}"
    WS-->>GUI: "memoryScan {event:'progress', current, total}"
    Agent-->>WS: "emit 'memoryScan' {event:'match', address, size}"
    WS-->>GUI: "memoryScan {event:'match', address, size}"
    Agent-->>WS: "emit 'memoryScan' {event:'done', count}"
    WS-->>GUI: "memoryScan {event:'done', count}"
```

Sources: [gui/src/lib/rpc.ts:206-213](), [gui/src/lib/rpc.ts:229]()

---

### `native` — Native Function Hooks

**Source:** `agent/src/common/hooks/native.ts`

Wraps Frida's `Interceptor` to attach and detach hooks on native functions by address or export name.

| Exported Function | Description |
|---|---|
| `hook(target, script)` | Attaches an `Interceptor.attach` hook to `target`; `script` contains `onEnter`/`onLeave` logic |
| `unhook(target)` | Detaches a previously attached hook |

Hook output is forwarded as `hook` events on the Socket.IO session namespace. See [Runtime Event Monitoring](#5.7) for the GUI consumer.

---

### `sqlite` — SQLite Database Inspection

**Source:** `agent/src/common/sqlite.ts`

Uses Frida's `SqliteDatabase` API to open, introspect, and query SQLite databases accessible from the target process.

| Exported Function | Description |
|---|---|
| `tables(path)` | Returns the list of table names in the database at `path` |
| `dump(path, table)` | Returns all rows from `table` in the database at `path` |

Used by `SQLiteEditorTab` in the GUI. See [Data Viewers](#5.8).

---

### `script` — Script Evaluation

**Source:** `agent/src/common/script.ts`

Exposes a single `eval` function that executes arbitrary JavaScript within the agent context. This is the backend for the REPL / console panel.

| Exported Function | Description |
|---|---|
| `eval(source)` | Evaluates `source` using Frida's `Script.evaluate` (or equivalent) and returns the result |

The GUI also has a direct `eval` Socket.IO event that bypasses the module router for inline evaluation — the `script.eval` RPC is the routed counterpart used for structured evaluation. See [WebSocket & RPC Layer](#4.2).

---

### `syslog` — System Log Capture

**Source:** `agent/src/common/syslog.ts`

Taps into the system log stream (`NSLog` on iOS, `android.util.Log` on Android via Frida's interception) and forwards entries as `syslog` Socket.IO events on the session namespace.

| Exported Function | Description |
|---|---|
| `start()` | Begins capturing syslog output |
| `stop()` | Stops capturing |

Log entries are streamed in real time and displayed in the bottom log panel of the workspace. See [Workspace & Navigation](#5.1).

---

### `threads` — Thread Enumeration

**Source:** `agent/src/common/threads.ts`

Wraps `Process.enumerateThreads()` and resolves debug symbols for each thread's program counter.

**`ThreadInfo` interface:**

[agent/src/common/threads.ts:1-8]()

| Field | Type | Description |
|---|---|---|
| `id` | `number` | OS thread ID |
| `name` | `string \| null` | Thread name, if available |
| `state` | `string` | Thread state (`"running"`, `"waiting"`, `"stopped"`, etc.) |
| `pc` | `string` | Program counter address as hex string |
| `symbol` | `string \| null` | Debug symbol name at `pc`, if resolvable |
| `moduleName` | `string \| null` | Module owning `pc`, if resolvable |

**`list()` implementation:**

[agent/src/common/threads.ts:10-22]()

`list()` calls `Process.enumerateThreads()` and for each thread runs `DebugSymbol.fromAddress(t.context.pc)` to resolve symbol metadata.

The GUI `ThreadsPanel` calls `api.threads.list()` via the `usePlatformQuery` hook and renders results in a virtualized list, filterable by thread ID, name, symbol, or module name.

Sources: [agent/src/common/threads.ts:1-22](), [gui/src/components/panels/ThreadsPanel.tsx:26-29]()

---

### `rn` — React Native Integration

**Sources:** `agent/src/fruity/modules/rn.ts`, `agent/src/droid/modules/rn.ts`, `agent/src/common/hermes.ts`

While `rn` is not implemented in `agent/src/common/`, both platform implementations share types and utilities from `agent/src/common/hermes.ts`, and they export an identical API surface — hence its inclusion in `CommonRPC`.

**Shared types from `agent/src/common/hermes.ts`:**

| Type | Description |
|---|---|
| `RNArch` | `"legacy" \| "bridgeless"` |
| `RNInstance` | `{ className, arch, handle }` |

**Common exported API (both platforms):**

| Exported Function | iOS class | Android class |
|---|---|---|
| `arch()` | Checks for `RCTCxxBridge` / `RCTInstance` | Checks for `CatalystInstanceImpl` / `ReactInstance` |
| `list()` | `ObjC.choose(cls)` on known RN classes | `Java.choose(className)` on known RN classes |
| `inject(handle, arch, script)` | `enqueueApplicationScript:url:onComplete:` / `loadJSBundle:` | `loadScriptFromFile` / `loadJSBundleFromFile` |

The `inject` function writes the script to a temp file, loads it into the live React Native runtime, and receives the result via a hooked alert dialog callback (`ensureCallbackHook`). Hermes bundle detection is handled by `sendHermesByteCode` in `hermes.ts`, which emits the bundle as a `hermes` Socket.IO event.

Sources: [agent/src/fruity/modules/rn.ts:1-187](), [agent/src/droid/modules/rn.ts:1-135](), [gui/src/lib/rpc.ts:260-263]()

---

## Module Summary Table

| RPC Namespace | Source File | Frida APIs Used | GUI Consumer |
|---|---|---|---|
| `symbol` | `agent/src/common/symbol.ts` | `Process.enumerateModules`, `Module.enumerateImports/Exports/Symbols/Sections` | ModulesPanel, detail tabs |
| `memory` | `agent/src/common/memory.ts` | `Memory.readByteArray`, `Memory.writeByteArray`, `Memory.scan` | Memory tabs |
| `native` | `agent/src/common/hooks/native.ts` | `Interceptor.attach`, `Interceptor.detach` | HookResultsView |
| `sqlite` | `agent/src/common/sqlite.ts` | `SqliteDatabase.open` | SQLiteEditorTab |
| `script` | `agent/src/common/script.ts` | Script evaluation | REPL / console |
| `syslog` | `agent/src/common/syslog.ts` | Platform log interception | Bottom log panel |
| `threads` | `agent/src/common/threads.ts` | `Process.enumerateThreads`, `DebugSymbol.fromAddress` | ThreadsPanel |
| `rn` | `fruity/modules/rn.ts`, `droid/modules/rn.ts` | Platform runtime injection + `hermes.ts` | React Native panel |

Sources: [agent/src/fruity/router.ts:24-65](), [agent/src/droid/router.ts:18-49](), [gui/src/lib/rpc.ts:260-263]()