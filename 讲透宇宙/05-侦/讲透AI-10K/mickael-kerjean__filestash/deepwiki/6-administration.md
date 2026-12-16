<!-- source: DeepWiki mcp.deepwiki.com · repo mickael-kerjean/filestash · page 6 Administration · fetched 2026-11-19 -->

# Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/boot/router_backoffice.js](public/assets/boot/router_backoffice.js)
- [public/assets/pages/adminpage/ctrl_activity_audit.js](public/assets/pages/adminpage/ctrl_activity_audit.js)
- [public/assets/pages/adminpage/ctrl_activity_form.js](public/assets/pages/adminpage/ctrl_activity_form.js)
- [public/assets/pages/adminpage/ctrl_activity_viewer.css](public/assets/pages/adminpage/ctrl_activity_viewer.css)
- [public/assets/pages/adminpage/ctrl_storage.css](public/assets/pages/adminpage/ctrl_storage.css)
- [public/assets/pages/adminpage/ctrl_storage_component_authentication.js](public/assets/pages/adminpage/ctrl_storage_component_authentication.js)
- [public/assets/pages/adminpage/ctrl_storage_component_backend.js](public/assets/pages/adminpage/ctrl_storage_component_backend.js)
- [public/assets/pages/adminpage/ctrl_storage_state.js](public/assets/pages/adminpage/ctrl_storage_state.js)
- [public/assets/pages/ctrl_adminpage.js](public/assets/pages/ctrl_adminpage.js)
- [server/pkg/admin/middleware.go](server/pkg/admin/middleware.go)
- [server/pkg/compress/nocgo.go](server/pkg/compress/nocgo.go)
- [server/pkg/frontend/static/about.html](server/pkg/frontend/static/about.html)

</details>



The Administration section in Filestash provides a high-level web-based interface for configuring the server, managing storage backends, and monitoring system activity. This page serves as a central hub for administrative capabilities, which are further detailed in their respective child pages.

## Admin Interface and Session Management

The administrative interface is protected by a dedicated session mechanism. Access is controlled via a password hashed with `bcrypt` [server/ctrl/admin.go:60-63](). Successful authentication generates an `AdminToken` [server/ctrl/admin.go:66](), which is encrypted using a derived secret key [server/ctrl/admin.go:67]() and stored in a secure cookie named `filestash_admin` [server/ctrl/admin.go:73]().

The admin area is served as a separate Single Page Application (SPA). The `ctrl_adminpage.js` [public/assets/pages/ctrl_adminpage.js:6]() controller ensures that only authenticated administrators can access these pages by wrapping them with the `AdminOnly` decorator [public/assets/pages/ctrl_adminpage.js:4](). This decorator redirects unauthenticated users to the admin login page [public/assets/pages/ctrl_adminpage.js:8](). The server-side `AdminOnly` middleware [server/pkg/admin/middleware.go:15]() performs similar checks for API requests.

For details on the setup wizard, configuration options, and the audit trail, see [Admin Interface](#6.1).

### Admin Authentication Flow
The following diagram illustrates the relationship between the administrative controller and the security primitives used to manage sessions.

```mermaid
flowchart TD
    subgraph "Admin Session Management"
        A["AdminSessionAuthenticate"] --> |"bcrypt.Compare"| B["Config: auth.admin"]
        A --> |"Encrypt"| C["COOKIE_NAME_ADMIN"]
        D["AdminSessionGet"] --> |"Decrypt"| E["SECRET_KEY_DERIVATE_FOR_ADMIN"]
        E --> |"Validate"| F["AdminToken.IsValid"]
    end

    subgraph "Code Entities"
        ctrl_admin_go["server/ctrl/admin.go"]
        admin_middleware_go["server/pkg/admin/middleware.go"]
        ctrl_adminpage_js["public/assets/pages/ctrl_adminpage.js"]
        decorator_admin_only_js["public/assets/pages/adminpage/decorator_admin_only.js"]
    end

    A -.-> ctrl_admin_go
    D -.-> ctrl_admin_go
    B -.-> admin_middleware_go
    F -.-> admin_middleware_go
    ctrl_adminpage_js --> |"Uses"| decorator_admin_only_js
    decorator_admin_only_js --> |"Checks AdminOnly"| admin_middleware_go
```
Sources:
- [server/ctrl/admin.go:47-84]()
- [server/pkg/admin/middleware.go:15-42]()
- [public/assets/pages/ctrl_adminpage.js:4-14]()

## Backend Management

Filestash abstracts different storage protocols through the `IBackend` interface. The admin interface allows for dynamic discovery of available drivers [server/ctrl/admin.go:87-94]() and their respective configuration forms. Administrators can also manage authentication middleware such as LDAP or SAML through the `AdminAuthenticationMiddleware` [server/ctrl/admin.go:96-104]().

The frontend components `ctrl_storage_component_backend.js` [public/assets/pages/adminpage/ctrl_storage_component_backend.js:14]() and `ctrl_storage_component_authentication.js` [public/assets/pages/adminpage/ctrl_storage_component_authentication.js:20]() handle the UI for managing storage backends and authentication middleware, respectively. These components interact with `ctrl_storage_state.js` [public/assets/pages/adminpage/ctrl_storage_state.js:10]() to manage the state of enabled backends and middleware.

For details on configuring and managing storage backends, see [Backend Management](#6.2).

Sources:
- [server/ctrl/admin.go:86-104]()
- [public/assets/pages/adminpage/ctrl_storage_component_backend.js:14-134]()
- [public/assets/pages/adminpage/ctrl_storage_component_authentication.js:20-274]()
- [public/assets/pages/adminpage/ctrl_storage_state.js:10-141]()

## Workflow Engine

Filestash includes a workflow system designed to automate tasks based on system events or schedules. This engine integrates with the core hooks system to trigger actions such as email notifications or API calls when specific file operations occur. The admin interface provides a dedicated controller, `ctrl_workflow.js` [public/assets/boot/router_backoffice.js:3](), for managing these workflows.

For details on triggers, actions, and the job execution model, see [Workflow Engine](#6.3).

Sources:
- [public/assets/boot/router_backoffice.js:3]()

## Search System

The administration of search involves managing full-text search (FTS) capabilities. Filestash supports a search pipeline that can utilize an indexer (typically SQLite FTS5) or fall back to stateless search methods. The search system is extensible via the `SearchEngine` hook.

For details on the crawler, indexer pipeline, and search configuration, see [Search System](#6.4).

## System Monitoring and Logging

Administrators can monitor system health through logs and telemetry. The system maintains an `access.log` [server/common/log.go:17]() and provides an endpoint to fetch recent log entries [server/ctrl/admin.go:106-136](). Logging levels (DEBUG, INFO, WARN, ERROR) can be adjusted dynamically [server/common/log.go:90-118](). The `ctrl_activity_audit.js` [public/assets/pages/adminpage/ctrl_activity_audit.js:11]() and `ctrl_activity_form.js` [public/assets/pages/adminpage/ctrl_activity_form.js:10]() frontend components are responsible for displaying and configuring activity logs and audit trails.

For details on the journal package, tracing, and telemetry, see [Observability: Journal and Tracing](#6.5).

### Logging and Telemetry Architecture
The system uses a middleware-based approach to capture request data, which can be sent to a telemetry service if enabled in the configuration via `log.telemetry` [server/middleware/telemetry.go:82]().

```mermaid
flowchart LR
    subgraph "Request Pipeline"
        MC["NewMiddlewareChain"] --> L["logger (middleware)"]
        L --> |"Config: log.enable"| S["Log.Stdout"]
        L --> |"Config: log.telemetry"| T["Telemetry.Record"]
    end

    subgraph "Storage/Output"
        S --> AL["access.log"]
        T --> F["Telemetry.Flush"]
        F --> |"HTTP POST"| EXT["downloads.filestash.app/event"]
    end

    subgraph "Code Components"
        middleware_idx["server/middleware/index.go"]
        middleware_tel["server/middleware/telemetry.go"]
        common_log["server/common/log.go"]
        ctrl_admin_go["server/ctrl/admin.go"]
        ctrl_activity_audit_js["public/assets/pages/adminpage/ctrl_activity_audit.js"]
        ctrl_activity_form_js["public/assets/pages/adminpage/ctrl_activity_form.js"]
    end

    L -.-> middleware_tel
    MC -.-> middleware_idx
    AL -.-> common_log
    ctrl_activity_audit_js --> |"getAudit()"| ctrl_admin_go
    ctrl_activity_form_js --> |"getAdminConfig(), saveConfig()"| ctrl_admin_go
```

| Component | Function | File |
|-----------|----------|------|
| `Log` | Global logger instance for system events | [server/common/log.go:12]() |
| `logger` | Middleware function capturing HTTP metrics | [server/middleware/telemetry.go:39]() |
| `FetchLogHandler` | API endpoint for viewing logs in Admin UI | [server/ctrl/admin.go:106]() |
| `Telemetry.Flush` | Periodic task sending anonymized usage data | [server/middleware/telemetry.go:108]() |
| `HealthHandler` | Endpoint for automated health checks | [server/ctrl/report.go:30]() |
| `ctrl_activity_audit.js` | Frontend controller for displaying audit logs | [public/assets/pages/adminpage/ctrl_activity_audit.js:11]() |
| `ctrl_activity_form.js` | Frontend controller for configuring activity logging | [public/assets/pages/adminpage/ctrl_activity_form.js:10]() |

Sources:
- [server/common/log.go:11-32]()
- [server/middleware/telemetry.go:39-93]()
- [server/middleware/index.go:21-26]()
- [server/ctrl/admin.go:106-136]()
- [server/ctrl/report.go:30-130]()
- [public/assets/pages/adminpage/ctrl_activity_audit.js:11-66]()
- [public/assets/pages/adminpage/ctrl_activity_form.js:10-59]()

---

