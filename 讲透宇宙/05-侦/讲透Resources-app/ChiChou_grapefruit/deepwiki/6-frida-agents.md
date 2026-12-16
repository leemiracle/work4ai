<!-- source: DeepWiki mcp.deepwiki.com · repo ChiChou/grapefruit · page 6 Frida Agents · fetched 2026-11-16 -->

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

