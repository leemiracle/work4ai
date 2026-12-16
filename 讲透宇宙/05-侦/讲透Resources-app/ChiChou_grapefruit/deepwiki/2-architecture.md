<!-- source: DeepWiki mcp.deepwiki.com · repo ChiChou/grapefruit · page 2 Architecture · fetched 2026-11-16 -->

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

