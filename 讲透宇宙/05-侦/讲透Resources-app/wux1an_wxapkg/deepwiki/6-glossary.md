<!-- source: DeepWiki mcp.deepwiki.com · repo wux1an/wxapkg · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.go](app.go)
- [assets/screenshot.png](assets/screenshot.png)
- [frontend/src/App.vue](frontend/src/App.vue)
- [wechat/core.go](wechat/core.go)

</details>



## Purpose and Scope

This page defines the core codebase-specific terms, data structures, types, and architectural mechanisms used across the `wxapkg` repository. It serves as a centralized reference for developers navigating the Go backend, Wails IPC layer, and Vue 3 frontend. Every term includes direct code pointers and structural context to bridge natural language concepts with code entities.

```mermaid
graph TD
    subgraph "Domain Concepts"
        Wxapkg["wxapkg Format"]
        WxId["wxid Key"]
    end

    subgraph "Core Go Structures [wechat/core.go]"
        Item["WxapkgItem"]
        Options["UnpackOptions"]
        ScanRes["PathScanResult"]
        Status["StatusType"]
    end

    subgraph "Engine & IPC [app.go]"
        Unpacker["Unpacker"]
        Service["AppService (Wails Binding)"]
        Event["EventUnpackProgress"]
    end

    Wxapkg --> Item
    WxId --> Options
    Item --> Unpacker
    Options --> Unpacker
    ScanRes --> Service
    Status --> Item
    Service --> Event
```

Sources: [wechat/core.go:1-97](), [app.go:20-176]()

---

## Core Domain Terms

### wxapkg
The proprietary package file format used by WeChat Mini Programs to bundle compiled JavaScript, templates, stylesheets, and assets. These files start with a magic byte `0xBE` and end with `0xED` when unencrypted [wechat/core.go:167-173]().

Sources: [wechat/core.go:167-173]()

### wxid
A 18-character string identifier for a WeChat Mini Program, matching the regular expression `^wx[0-9a-f]{16}$` [wechat/core.go:17](). In encrypted packages, the `wxid` doubles as the decryption key [wechat/core.go:146-148]().

Sources: [wechat/core.go:17-18](), [wechat/core.go:146-148]()

---

## Data Structures & Types

### WxapkgItem
A Go struct representing a discovered mini program package or directory, containing metadata, location, encryption keys, and current unpacking state [wechat/core.go:36-53](). Exposed to the frontend via Wails bindings [frontend/src/App.vue:12]().

**Fields:**
- `UUID`: Unique identifier for tracking state within `sync.Map` [app.go:22]().
- `WxId`: Mini program identifier.
- `Location`: Absolute path to the `.wxapkg` file or container directory.
- `EncryptKey`: Decryption key (typically the `wxid`).
- `UnpackStatus`: Current execution status (`StatusType`) [wechat/core.go:46]().
- `UnpackProgress`: Calculated percentage complete (`0.0` to `100.0`) [wechat/core.go:49]().

Sources: [wechat/core.go:36-53](), [app.go:20-23]()

### UnpackOptions
A configuration struct passed from the frontend to control decryption and post-processing beautification during extraction [wechat/core.go:27-34]().

**Fields:**
- `EnableDecrypt`: Boolean flag to trigger decryption [wechat/core.go:28]().
- `EnableJsBeautify`: Flag to format extracted JavaScript files [wechat/core.go:29]().
- `EnableHtmlBeautify`: Flag to format HTML/WXML structures [wechat/core.go:30]().
- `EnableJsonBeautify`: Flag to format JSON configuration files [wechat/core.go:31]().
- `OutputDir`: Base directory for output [wechat/core.go:32]().
- `SavePath`: Final computed destination path [wechat/core.go:33]().

Sources: [wechat/core.go:27-34]()

### PathScanResult
A return structure encapsulating default platform path discovery results and associated log output [wechat/core.go:79-82](). Returned by `AppService.GetDefaultPaths()` [app.go:72-74]().

**Fields:**
- `Paths`: Slice of strings representing detected WeChat installation/applet directories [wechat/core.go:80]().
- `Logs`: Detailed string log of the path discovery process [wechat/core.go:81]().

Sources: [wechat/core.go:79-82](), [app.go:72-74]()

### StatusType
A string-based type representing the lifecycle state of an unpacking task [wechat/core.go:19-25]().

**Constants:**
- `StatusTypeRunning`: Task is currently executing (`"running"`) [wechat/core.go:22]().
- `StatusTypeFinished`: Task completed successfully (`"finished"`) [wechat/core.go:23]().
- `StatusTypeError`: Task failed with an error (`"error"`) [wechat/core.go:24]().

Sources: [wechat/core.go:19-25]()

---

## Engine & Controller Classes

### Unpacker
The core Go engine responsible for initializing, analyzing, decrypting, and extracting `.wxapkg` packages [wechat/core.go:90-97](). Managed via `NewUnpacker` [wechat/core.go:99-107]() and executed via `UnpackWithStatusCallback` [wechat/core.go:256]().

Sources: [wechat/core.go:90-107](), [wechat/core.go:256]()

### AppService
The main backend service controller exposed to the Wails runtime [app.go:20-23](). Handles IPC requests from the Vue frontend such as scanning, unpacking orchestration, dialogs, and clipboard utilities [app.go:47-176]().

Sources: [app.go:20-176]()

---

## Architecture & IPC Mechanisms

### Wails Binding
The auto-generated JavaScript/TypeScript bridge (`wailsjs/go/...`) that connects frontend Vue components to Go backend methods on `AppService` [frontend/src/App.vue:14]().

```mermaid
sequenceDiagram
    participant Vue as App.vue (Frontend)
    participant Binding as AppService.js (Wails Binding)
    participant Go as AppService (Go Backend)

    Vue->>Binding: UnpackWxapkgItem(item, options)
    Binding->>Go: IPC Call -> UnpackWxapkgItem()
    Go->>Go: storeItem() & NewUnpacker()
    Go-->>Binding: Return (Async Promise)
    Binding-->>Vue: Resolve
```

Sources: [frontend/src/App.vue:14](), [app.go:20-23](), [app.go:127-134]()

### EventUnpackProgress
The Wails runtime event channel string (`"unpack:progress-changed"`) emitted by the backend whenever an item's unpack progress or status updates [app.go:132](). Subscribed to in the Vue frontend using `window.runtime.EventsOn` [frontend/src/App.vue:204-206]().

Sources: [app.go:127-134](), [frontend/src/App.vue:204-206]()

---

## Configuration & Feature Flags

### Beautify Flags
Boolean flags inside `UnpackOptions` that determine whether decompiled/extracted source code is automatically formatted for readability:
- `EnableJsBeautify`: Controls JavaScript code beautification [wechat/core.go:29]().
- `EnableHtmlBeautify`: Controls HTML/WXML structure beautification [wechat/core.go:30]().
- `EnableJsonBeautify`: Controls JSON configuration beautification [wechat/core.go:31]().

Sources: [wechat/core.go:27-34]()