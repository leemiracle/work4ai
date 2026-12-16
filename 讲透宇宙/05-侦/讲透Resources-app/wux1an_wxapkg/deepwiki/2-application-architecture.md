<!-- source: DeepWiki mcp.deepwiki.com · repo wux1an/wxapkg · page 2 Application Architecture · fetched 2026-11-16 -->

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.go](app.go)
- [assets/screenshot.png](assets/screenshot.png)
- [main.go](main.go)

</details>



## Overview

The `wxapkg` application is structured around the Wails v2 desktop framework, bridging a Go backend service with a Vue 3 and PrimeVue frontend [main.go:7-10](). The architecture coordinates window lifecycle management, system-level file operations, package scanning, decryption, and real-time frontend event handling through generated IPC bindings [main.go:21-32](), [app.go:20-23]().

```mermaid
flowchart TB
    subgraph "Frontend Layer"
        A["App.vue"]
    end
    subgraph "Wails IPC & Runtime Layer"
        B["wailsjs/go/main/AppService"]
        C["runtime.EventsEmit"]
    end
    subgraph "Go Backend Layer"
        D["main.go"]
        E["app.go: AppService"]
        F["wechat: WxapkgItem"]
    end
    A -->|"RPC Call"| B
    B -->|"IPC Bridge"| E
    E -->|"Emit Event unpack:progress-changed"| C
    C -->|"Event Listener"| A
    D -->|"NewAppService()"| E
    E -->|"storeItem()"| F
```

Sources: [main.go:18-31](), [app.go:20-37](), [app.go:130-133]()

```mermaid
flowchart LR
    subgraph "Go Binaries"
        A["main.go:main()"] --> B["app.go:NewAppService()"]
        B --> C["app.go:UnpackWxapkgItem()"]
    end
    subgraph "WeChat Engine"
        C --> D["wechat.NewUnpacker()"]
    end
    subgraph "Frontend"
        E["frontend/src/App.vue"] --> F["wailsjs/go/main/AppService"]
        F --> B
    end
```

Sources: [main.go:18-31](), [app.go:25-27](), [app.go:127-134]()

---

## Application Entrypoint and Wails Runtime

The application entrypoint is defined in `main.go`, responsible for bootstrapping the Go runtime, embedding frontend assets via `embed.FS`, and registering backend services with the Wails framework [main.go:12-32](). 

For technical details, see [Application Entrypoint and Wails Runtime](#2.1).

Sources: [main.go:1-36]()

---

## AppService Backend API

The core backend business logic resides in `app.go` under the `AppService` struct [app.go:20-23](). It manages state through a thread-safe `sync.Map` store [app.go:22]() and provides exposed RPC methods for path scanning, file dialogs, clipboard utilities, and unpack orchestration [app.go:47-134]().

For technical details, see [AppService Backend API](#2.2).

Sources: [app.go:20-176]()

---

## Frontend–Backend Bindings and Events

Communication across the IPC barrier relies on auto-generated Wails JavaScript/TypeScript bindings (`AppService.js` and `models.ts`) [app.go:127-134](). Asynchronous background operations communicate updates back to the frontend through the Wails runtime event channel using events like `unpack:progress-changed` [app.go:130-133]().

For technical details, see [Frontend–Backend Bindings and Events](#2.3).

Sources: [app.go:127-134]()

---

