<!-- source: DeepWiki mcp.deepwiki.com · repo mickael-kerjean/filestash · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [public/assets/components/decorator_shell_filemanager.css](public/assets/components/decorator_shell_filemanager.css)
- [public/assets/components/decorator_shell_filemanager.js](public/assets/components/decorator_shell_filemanager.js)
- [public/assets/pages/filespage/ctrl_filesystem.css](public/assets/pages/filespage/ctrl_filesystem.css)
- [public/assets/pages/filespage/ctrl_filesystem.js](public/assets/pages/filespage/ctrl_filesystem.js)
- [public/assets/pages/filespage/ctrl_submenu.css](public/assets/pages/filespage/ctrl_submenu.css)
- [public/assets/pages/filespage/ctrl_submenu.js](public/assets/pages/filespage/ctrl_submenu.js)
- [public/assets/pages/filespage/helper.js](public/assets/pages/filespage/helper.js)
- [public/assets/pages/filespage/model_files.js](public/assets/pages/filespage/model_files.js)
- [public/assets/pages/filespage/state_config.js](public/assets/pages/filespage/state_config.js)
- [public/assets/pages/filespage/state_selection.js](public/assets/pages/filespage/state_selection.js)
- [public/assets/pages/filespage/thing.css](public/assets/pages/filespage/thing.css)
- [public/assets/pages/filespage/thing.js](public/assets/pages/filespage/thing.js)
- [server/common/constants.go](server/common/constants.go)
- [server/common/index.go](server/common/index.go)
- [server/pkg/env/whitelabel.go](server/pkg/env/whitelabel.go)
- [server/pkg/extension/registry.go](server/pkg/extension/registry.go)
- [server/pkg/frontend/about.go](server/pkg/frontend/about.go)
- [server/pkg/frontend/plugin.go](server/pkg/frontend/plugin.go)
- [server/pkg/frontend/report.go](server/pkg/frontend/report.go)
- [server/pkg/frontend/static.go](server/pkg/frontend/static.go)
- [server/pkg/frontend/static/loader.html](server/pkg/frontend/static/loader.html)
- [server/pkg/kernel/static/404.html](server/pkg/kernel/static/404.html)
- [server/plugin/index.go](server/plugin/index.go)
- [server/plugin/plg_authenticate_wordpress/README.md](server/plugin/plg_authenticate_wordpress/README.md)
- [server/plugin/plg_handler_console/generator.go](server/plugin/plg_handler_console/generator.go)
- [server/plugin/plg_handler_console/index.go](server/plugin/plg_handler_console/index.go)
- [server/plugin/plg_security_scanner/index.go](server/plugin/plg_security_scanner/index.go)

</details>





This glossary defines technical terms, architectural concepts, and domain-specific jargon used within the Filestash codebase.

## Core Concepts

### IBackend
The primary interface that all storage connectors (S3, FTP, SFTP, etc.) must implement. It abstracts file operations into a unified set of methods like `Ls`, `Cat`, `Stat`, `Put`, and `Rm`.
*   **Implementation**: Backends are registered via `Backend.Register(name, implementation)` [server/plugin/plg_backend_s3/index.go:38-38]().
*   **Data Flow**: The server receives a request, identifies the backend from the session, and calls the corresponding `IBackend` method [server/ctrl/files.go:146-146]().

### App Context (`ctx *App`)
A struct passed through the request lifecycle containing the current session, the initialized `IBackend` instance, and the HTTP request/response context.
*   **Definition**: Found in `server/common/types.go`.
*   **Usage**: Used in controllers to access backend capabilities [server/ctrl/files.go:79-79]().

### Virtual Layer
A frontend abstraction that allows for "optimistic UI" updates and managing local-only state (like pending uploads or temporary moves) before they are committed to the physical storage backend.
*   **Code Pointers**: `withVirtualLayer` in [public/assets/pages/filespage/ctrl_submenu.js:35-43]() and [public/assets/pages/filespage/thing.js:14-17]().

---

## System Architecture Diagram

The following diagram bridges Natural Language concepts to the specific Code Entities that implement them.

### Mapping: UI to Backend Logic
```mermaid
graph TD
    subgraph "Frontend (JS Space)"
        A["File Browser UI"] --> B["ctrl_filesystem.js"]
        B --> C["model_files.js"]
        C --> D["Ajax Request (/api/files/ls)"]
    end

    subgraph "Backend (Go Space)"
        D --> E["ctrl.FileLs"]
        E --> F["IBackend Interface"]
        F --> G["plg_backend_s3.S3Backend"]
        F --> H["plg_backend_ftp.FtpBackend"]
    end

    style G stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
```
**Sources**: [public/assets/pages/filespage/ctrl_filesystem.js:16-16](), [server/ctrl/files.go:79-79](), [server/plugin/plg_backend_s3/index.go:29-35]()

---

## Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AppCache** | An internal caching mechanism used for range requests and temporary file storage to improve performance on slow backends. | [server/ctrl/files.go:37-37](), [server/ctrl/files.go:68-71]() |
| **Middleware** | Functions that wrap HTTP handlers to provide cross-cutting concerns like Authentication, CORS, and Rate Limiting. | [server/middleware/http.go:14-15]() |
| **Hooks** | A global registry used for plugin extensibility, allowing plugins to trigger actions on events like `Onload`. | [server/plugin/index.go:49-49](), [server/common/index.go:39-39]() |
| **FormElement** | A structural definition used to dynamically generate configuration UIs in the Admin panel and Login forms. | [server/common/index.go:19-19]() |
| **TUS** | The protocol used for resumable, chunked file uploads, handled via a dedicated uploader. | [server/ctrl/files.go:76-76]() |
| **WhiteLabel** | A mode where Filestash branding is removed, controlled via configuration checks in headers. | [server/pkg/env/whitelabel.go:10-10]() |
| **BUILD_REF** | A constant used for cache busting of static assets in the browser. | [server/common/constants.go:14-14]() |
| **Thing** | A frontend abstraction for a file or folder entry in the file browser. | [public/assets/pages/filespage/thing.js:1-25]() |

---

## Data Flow: Authentication & Session

Filestash uses an encrypted session model where backend credentials are encrypted and stored in the user's browser cookies.

```mermaid
sequenceDiagram
    participant User as "Browser (UI)"
    participant SessionCtrl as "ctrl.SessionAuthenticate"
    participant Model as "model.NewBackend"
    participant Crypto as "common.EncryptString"

    User->>SessionCtrl: POST /api/session (Credentials)
    SessionCtrl->>Model: Validate Credentials
    Model-->>SessionCtrl: Backend Instance
    SessionCtrl->>Crypto: Encrypt(Credentials, SECRET_KEY)
    Crypto-->>SessionCtrl: Obfuscated String
    SessionCtrl->>User: Set-Cookie (token.Inject)
```

### Key Components:
1.  **OAuth Integration**: Some backends support an OAuth flow, triggered during authentication if the backend implements `OAuthToken` [server/ctrl/session.go:67-74]().
2.  **Secret Key**: The `SECRET_KEY_DERIVATE_FOR_USER` is used to ensure the server can decrypt the session on subsequent requests [server/ctrl/session.go:98-98]().
3.  **Audit Logging**: Successful and failed logins are recorded in the audit trail using `Log.Stdout` [server/ctrl/session.go:62-62](), [server/ctrl/session.go:108-108]().
4.  **Token Injection**: The encrypted session is injected into the response via the `token.Inject` helper [server/ctrl/session.go:104-104]().

**Sources**: [server/ctrl/session.go:54-115](), [server/common/config.go:71-71]()

---

## File Operations Glossary

### `FileLs`
The controller responsible for listing directory contents. It handles permission checks via `AuthorisationMiddleware`, populates `Metadata` for UI actions, and generates ETags for caching [server/ctrl/files.go:79-191]().

### `FileCat`
The controller for downloading or viewing file content. It supports HTTP Range requests for streaming media and utilizes `AppCache` to store temporary files for range-based access [server/ctrl/files.go:193-250]().

### `Metadata`
A struct representing the capabilities of a specific file or folder (e.g., `CanRename`, `CanDelete`). This is often determined by the backend or middleware and sent to the frontend to toggle UI buttons [server/ctrl/files.go:95-98](), [server/plugin/plg_backend_s3/index.go:182-192]().

### `Form` / `FormElement`
The schema used to define what inputs a backend needs for authentication. For example, S3 requires `access_key_id` and `secret_access_key` [server/plugin/plg_backend_s3/index.go:103-180]().

### `Static Asset Serving`
The mechanism for serving the SPA files. It includes logic for applying git-style patches to static files at runtime [server/ctrl/static.go:154-159]() and serving compressed versions (Gzip/Brotli) [server/ctrl/static.go:163-198]().

**Sources**: [server/ctrl/files.go:1-250](), [server/ctrl/static.go:1-201](), [server/common/config.go:29-51]()