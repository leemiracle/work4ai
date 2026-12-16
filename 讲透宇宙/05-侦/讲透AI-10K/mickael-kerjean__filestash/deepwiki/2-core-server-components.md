<!-- source: DeepWiki mcp.deepwiki.com · repo mickael-kerjean/filestash · page 2 Core Server Components · fetched 2026-11-19 -->

# Core Server Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/main.go](cmd/main.go)
- [server/common/constants.go](server/common/constants.go)
- [server/common/index.go](server/common/index.go)
- [server/pkg/env/whitelabel.go](server/pkg/env/whitelabel.go)
- [server/pkg/extension/registry.go](server/pkg/extension/registry.go)
- [server/pkg/files/handler_cat.go](server/pkg/files/handler_cat.go)
- [server/pkg/files/handler_ls.go](server/pkg/files/handler_ls.go)
- [server/pkg/files/handler_mkdir.go](server/pkg/files/handler_mkdir.go)
- [server/pkg/files/handler_mv.go](server/pkg/files/handler_mv.go)
- [server/pkg/files/handler_rm.go](server/pkg/files/handler_rm.go)
- [server/pkg/files/handler_save.go](server/pkg/files/handler_save.go)
- [server/pkg/files/handler_touch.go](server/pkg/files/handler_touch.go)
- [server/pkg/files/handler_watch.go](server/pkg/files/handler_watch.go)
- [server/pkg/frontend/about.go](server/pkg/frontend/about.go)
- [server/pkg/frontend/plugin.go](server/pkg/frontend/plugin.go)
- [server/pkg/frontend/report.go](server/pkg/frontend/report.go)
- [server/pkg/frontend/static.go](server/pkg/frontend/static.go)
- [server/pkg/frontend/static/loader.html](server/pkg/frontend/static/loader.html)
- [server/pkg/kernel/static/404.html](server/pkg/kernel/static/404.html)
- [server/pkg/sdk/auth.go](server/pkg/sdk/auth.go)
- [server/pkg/sdk/files.go](server/pkg/sdk/files.go)
- [server/pkg/sdk/index.go](server/pkg/sdk/index.go)
- [server/pkg/sdk/token.go](server/pkg/sdk/token.go)
- [server/pkg/sdk/utils.go](server/pkg/sdk/utils.go)
- [server/routes.go](server/routes.go)

</details>



This page documents the fundamental server-side components that power Filestash. It focuses on the server's core architecture, initialization process, request routing, and how requests flow through middleware chains to controllers. For detailed explorations of specific subsystems, refer to the child pages for configuration, static assets, the plugin system, and runtime extensions.

## Server Architecture and Request Lifecycle

Filestash uses a modular server architecture built around `gorilla/mux` routing [server/routes.go:10-23]() and custom middleware chains. Incoming HTTP requests pass through security headers, rate limiters, session loaders, and plugin injectors before reaching endpoint controllers in packages like `files`, `admin`, `session`, or `share`.

```mermaid
flowchart TB
    subgraph "Routing & Middleware [server/routes.go]"
        Router["mux.Router\nserver/routes.go"]
        MiddlewareChain["NewMiddlewareChain()\nserver/middleware/"]
    end

    subgraph "Controllers [server/pkg/]"
        FileCat["files.FileCat\nserver/pkg/files/handler_cat.go"]
        FileSave["files.FileSave\nserver/pkg/files/handler_save.go"]
        FileLs["files.FileLs\nserver/pkg/files/handler_ls.go"]
        SessionAuth["session.SessionAuthenticate\nserver/pkg/session/"]
    end

    Request["HTTP Request"] --> Router
    Router --> MiddlewareChain
    MiddlewareChain --> FileCat
    MiddlewareChain --> FileSave
    MiddlewareChain --> FileLs
    MiddlewareChain --> SessionAuth
```

Sources: [server/routes.go:23-105](), [server/pkg/files/handler_cat.go:44-75](), [server/pkg/files/handler_save.go:26-95]()

## Server Initialization

The server initialization process is coordinated by `cmd/main.go`, which configures logging, loads configuration files, discovers extensions, registers plugin hooks, and builds the HTTP multiplexer before starting the server starter plugin.

```mermaid
sequenceDiagram
    participant main as "cmd/main.go"
    participant config as "server/pkg/config"
    participant extension as "server/pkg/extension"
    participant workflow as "server/pkg/workflow"
    participant server as "server"

    main->>main: InitLogger()
    main->>config: InitConfig()
    main->>extension: extension.Discovery()
    main->>extension: extension.InitPluginList()
    main->>workflow: workflow.Init()
    main->>server: server.Build(router)
    main->>server: server.PluginRoutes(router)
    main->>main: Hooks.Get.Starter()()
```

The initialization sequence guarantees that configuration stores are ready, plugins are compiled or loaded via zip discovery [cmd/main.go:26-31](), and HTTP endpoints declared by plugins and core packages are registered on the `mux.Router` before listening for network connections [cmd/main.go:35-47]().

Sources: [cmd/main.go:26-51](), [server/common/constants.go:12-31]()

## Configuration System

Filestash manages application configuration through a structured schema model supporting environment variables, dot-notation access via `Config.Get()`, and `config.json` persistence. The configuration engine dynamically generates form definitions used by the admin UI.

For complete details on schema definitions, secret key derivation, and configuration persistence, see [Configuration System](#2.1).

Sources: [server/common/index.go:204](), [server/pkg/sdk/utils.go:25-72]()

## Static Asset Serving

Static assets, including the Single Page Application (SPA) bundles, are served with compression (Gzip/Brotli), ETag caching, and chunk registration. The server supports git-style static patching and manages the initialization sequence (`ignitionSequence()` and `liftoff()`) along with `BUILD_REF` cache busting.

For details on the bundler pipeline and frontend asset integration, see [Static Asset Serving](#2.2).

Sources: [server/routes.go:102-105]()

## Plugin System

Extensibility is provided via a hook-based architecture (`Hooks.Register.*`) spanning multiple categories (OSS, Enterprise, Custom, Apps). It defines storage integration through the `IBackend` interface and leverages extension discovery for packaged zip plugins and middleware/workflow adapters.

For an in-depth breakdown of hook points and backend implementations, see [Plugin System](#2.3).

Sources: [server/common/index.go:38](), [cmd/main.go:28-42]()

## Runtime Extensions and Rust/WASM SDK

Filestash supports WebAssembly (WASM) runtime plugins executed via `wazero`. These runtime extensions are packaged with a `manifest.json` descriptor and can leverage a comprehensive Rust SDK (`lib.rs`, `app.rs`, `form.rs`, `http.rs`, `authentication.rs`, `authorisation.rs`, `ffi.rs`) to interact with the host environment under strict memory, file system, and socket permissions.

For documentation on writing WASM plugins and utilizing the SDK cookbook examples, see [Runtime Extensions and Rust/WASM SDK](#2.4).

Sources: [cmd/main.go:13-16]()

---

