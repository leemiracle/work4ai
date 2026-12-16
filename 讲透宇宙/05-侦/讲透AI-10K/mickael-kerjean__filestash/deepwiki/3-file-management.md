<!-- source: DeepWiki mcp.deepwiki.com · repo mickael-kerjean/filestash · page 3 File Management · fetched 2026-11-19 -->

# File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/components/modal.css](public/assets/components/modal.css)
- [public/assets/components/modal.js](public/assets/components/modal.js)
- [public/assets/pages/ctrl_filespage.js](public/assets/pages/ctrl_filespage.js)
- [public/assets/pages/filespage/ctrl_newitem.css](public/assets/pages/filespage/ctrl_newitem.css)
- [public/assets/pages/filespage/ctrl_newitem.js](public/assets/pages/filespage/ctrl_newitem.js)
- [public/assets/pages/filespage/modal_delete.js](public/assets/pages/filespage/modal_delete.js)
- [public/assets/pages/filespage/modal_rename.js](public/assets/pages/filespage/modal_rename.js)
- [public/assets/pages/filespage/modal_share.css](public/assets/pages/filespage/modal_share.css)
- [public/assets/pages/filespage/modal_share.js](public/assets/pages/filespage/modal_share.js)
- [server/pkg/files/handler_cat.go](server/pkg/files/handler_cat.go)
- [server/pkg/files/handler_ls.go](server/pkg/files/handler_ls.go)
- [server/pkg/files/handler_mkdir.go](server/pkg/files/handler_mkdir.go)
- [server/pkg/files/handler_mv.go](server/pkg/files/handler_mv.go)
- [server/pkg/files/handler_rm.go](server/pkg/files/handler_rm.go)
- [server/pkg/files/handler_save.go](server/pkg/files/handler_save.go)
- [server/pkg/files/handler_touch.go](server/pkg/files/handler_touch.go)
- [server/pkg/files/handler_watch.go](server/pkg/files/handler_watch.go)
- [server/routes.go](server/routes.go)

</details>



The File Management system in Filestash handles all file operations across storage backends via the unified `IBackend` interface, providing a consistent API for browsing, organizing, and manipulating files. This parent page provides a high-level architectural overview of the file operation pipeline, request routing, and caching mechanisms.

For child page details, see:
- [File Browser Interface](#3.1)
- [File Upload System](#3.2)
- [Storage Backend Abstraction](#3.3)
- [Sharing and Public Links](#3.4)

## Architecture & Server Routing

File management endpoints are routed via `server/routes.go` under the `/api/files` prefix, dispatching requests through middleware chains (`ApiHeaders`, `SecureHeaders`, `SessionStart`, `LoggedInOnly`, `PluginInjector`) to specific handler functions in `server/pkg/files/`.

```mermaid
graph TD
    subgraph "HTTP Routing Space"
        Router["server.Build mux.Router<br/>server/routes.go"]
        RouteLs["GET /api/files/ls<br/>files.FileLs"]
        RouteSave["POST/PATCH /api/files/save<br/>files.FileSave"]
        RouteCat["GET /api/files/cat<br/>files.FileCat"]
        RouteRm["POST /api/files/rm<br/>files.FileRm"]
    end

    subgraph "Backend Operation Space"
        BackendLs["ctx.Backend.Ls()<br/>server/pkg/files/handler_ls.go"]
        BackendSave["ctx.Backend.Save()<br/>server/pkg/files/handler_save.go"]
        BackendCat["ctx.Backend.Cat()<br/>server/pkg/files/handler_cat.go"]
        BackendRm["ctx.Backend.Rm()<br/>server/pkg/files/handler_rm.go"]
    end

    Router --> RouteLs --> BackendLs
    Router --> RouteSave --> BackendSave
    Router --> RouteCat --> BackendCat
    Router --> RouteRm --> BackendRm

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Title: File Routing and Execution Pipeline
Sources: `[server/routes.go:60-77]()`, `[server/pkg/files/handler_ls.go:30-105]()`, `[server/pkg/files/handler_save.go:26-95]()`

## File Operation Pipeline

The server-side file pipeline coordinates permission checks, authorization middleware, journal logging, and backend interactions. Each operation validates user permissions using `permissions` checks and `Hooks.Get.AuthorisationMiddleware()` before invoking storage backend methods.

```mermaid
sequenceDiagram
    participant Client as Frontend SPA
    participant Handler as files.FileLs / FileSave / FileRm
    participant Auth as AuthorisationMiddleware
    participant Backend as ctx.Backend
    participant Journal as journal.PublishFS

    Client->>Handler: HTTP Request (/ls, /save, /rm, /mv, /mkdir, /touch)
    Handler->>Journal: PublishFS() audit log
    Handler->>Auth: Authorisation Middleware check
    Auth-->>Handler: Authorization granted/denied
    Handler->>Backend: Invoke Ls() / Save() / Rm() / Mv() / Mkdir() / Touch()
    Backend-->>Handler: Storage result / error
    Handler-->>Client: SendSuccessResult / SendErrorResult
```
Title: Server File Operation Pipeline
Sources: `[server/pkg/files/handler_ls.go:30-146]()`, `[server/pkg/files/handler_save.go:26-128]()`, `[server/pkg/files/handler_rm.go:14-45]()`, `[server/pkg/files/handler_mv.go:14-56]()`, `[server/pkg/files/handler_mkdir.go:14-45]()`, `[server/pkg/files/handler_touch.go:14-45]()`

## File System Operations Summary

The table below maps the REST API endpoints to their underlying Go handler functions and storage backend operations:

| Endpoint | HTTP Method | Handler Function | Backend Method | Source File |
| :--- | :--- | :--- | :--- | :--- |
| `/api/files/ls` | GET | `files.FileLs` | `Ls()` | `[server/pkg/files/handler_ls.go:30]()` |
| `/api/files/cat` | GET/HEAD | `files.FileCat` | `Cat()` / `Stat()` | `[server/pkg/files/handler_cat.go:44]()` |
| `/api/files/save` | POST/PATCH | `files.FileSave` | `Save()` / `Init()` | `[server/pkg/files/handler_save.go:26]()` |
| `/api/files/rm` | POST | `files.FileRm` | `Rm()` | `[server/pkg/files/handler_rm.go:14]()` |
| `/api/files/mv` | POST | `files.FileMv` | `Mv()` | `[server/pkg/files/handler_mv.go:14]()` |
| `/api/files/mkdir` | POST | `files.FileMkdir` | `Mkdir()` | `[server/pkg/files/handler_mkdir.go:14]()` |
| `/api/files/touch` | POST | `files.FileTouch` | `Touch()` | `[server/pkg/files/handler_touch.go:14]()` |
| `/api/files/watch` | GET | `files.FileWatch` | Journal Subscriptions | `[server/pkg/files/handler_watch.go:19]()` |

Sources: `[server/routes.go:60-77]()`, `[server/pkg/files/handler_ls.go:30-146]()`, `[server/pkg/files/handler_save.go:26-128]()`, `[server/pkg/files/handler_cat.go:44-230]()`, `[server/pkg/files/handler_rm.go:14-45]()`, `[server/pkg/files/handler_mv.go:14-56]()`, `[server/pkg/files/handler_mkdir.go:14-45]()`, `[server/pkg/files/handler_touch.go:14-45]()`, `[server/pkg/files/handler_watch.go:19-94]()`

## Real-time File Watching (`FileWatch`)

The `files.FileWatch` handler provides Server-Sent Events (SSE) streaming for real-time filesystem synchronization. It subscribes to `journal.FileOp` events using `journal.Subscribe` and filters changes matching the current user session and chroot path [server/pkg/files/handler_watch.go:19-94]().

Sources: `[server/pkg/files/handler_watch.go:19-94]()`

## Frontend File Management Structure

The frontend file browser UI is orchestrated by `public/assets/pages/ctrl_filespage.js`, which mounts the filesystem component (`ctrl_filesystem.js`), submenu actions (`ctrl_submenu.js`), new item creation (`ctrl_newitem.js`), and upload dropzones (`ctrl_upload.js`).

- **File Browser Interface**: For details on virtual scrolling, the `Thing` abstraction, selection state, and IndexedDB caching, see [File Browser Interface](#3.1).
- **File Upload System**: For details on the TUS chunked upload protocol, concurrent task queues (`MAX_WORKERS`), and directory traversal, see [File Upload System](#3.2).
- **Storage Backend Abstraction**: For details on the `IBackend` interface and multi-backend support, see [Storage Backend Abstraction](#3.3).
- **Sharing and Public Links**: For details on share links, proof verification, and WebDAV gateways, see [Sharing and Public Links](#3.4).

Sources: `[public/assets/pages/ctrl_filespage.js:1-68]()`, `[public/assets/pages/filespage/ctrl_newitem.js:1-50]()`

---

