<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 4 System Administration · fetched 2026-11-19 -->

# System Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/App.jsx](frontend/src/App.jsx)
- [frontend/src/components/SettingsSidebar/index.jsx](frontend/src/components/SettingsSidebar/index.jsx)
- [frontend/src/models/admin.js](frontend/src/models/admin.js)
- [frontend/src/models/system.js](frontend/src/models/system.js)
- [frontend/src/utils/paths.js](frontend/src/utils/paths.js)
- [server/endpoints/admin.js](server/endpoints/admin.js)
- [server/endpoints/api/admin/index.js](server/endpoints/api/admin/index.js)
- [server/endpoints/system.js](server/endpoints/system.js)
- [server/utils/http/index.js](server/utils/http/index.js)

</details>



## Purpose and Scope

This document provides a high-level overview of AnythingLLM's system administration architecture, covering authentication, user management, API key management, event logging, background jobs, and mobile device connectivity. It outlines the core administrative infrastructure that supports both single-user and multi-user deployments.

This is a parent section. For in-depth technical details, implementation specifics, and advanced configuration options, please refer to the dedicated child pages:
- **Authentication System**: For details on authentication modes, JWT token lifecycle, session synchronization, simple SSO, middleware, and password recovery, see [Authentication System](#4.1).
- **Multi-User Management**: For details on user roles (`admin`, `manager`, `default`), CRUD operations, invitations, and workspace-level permissions, see [Multi-User Management](#4.2).
- **API Key Management**: For details on generating and managing user-scoped API keys, browser extension keys, and migration flows, see [API Key Management](#4.3).
- **Event Logging and Telemetry**: For details on audit trails (`EventLogs`), security logging, and anonymous telemetry collection, see [Event Logging and Telemetry](#4.4).
- **Scheduled Jobs and Background Workers**: For details on the Bree-based background runner, cron scheduling, execution lifecycles, and document sync tasks, see [Scheduled Jobs and Background Workers](#4.5).
- **Mobile Connections**: For details on the `MobileDevice` model, registration endpoints, push notifications, and mobile settings UI, see [Mobile Connections](#4.6).

For system-wide configuration, environment variables, and provider setups, see [Configuration System](#3).

Sources: [server/endpoints/system.js:1-80](), [server/endpoints/admin.js:1-35]()

---

## System Administration Overview

AnythingLLM operates in two distinct administrative modes:

1. **Single-User Mode**: Utilizes global authentication via the `AUTH_TOKEN` environment variable. In this mode, individual user accounts are disabled, and all users share the same instance access context.
2. **Multi-User Mode**: Enables role-based access control (RBAC), individual user accounts, isolated sessions, and granular workspace permissions.

The application detects operational mode via `SystemSettings.isMultiUserMode()` [server/endpoints/system.js:200](). Transitioning from single-user to multi-user mode is handled via administrative setup endpoints, which instantiate the primary administrator and migrate existing assets such as browser extension keys.

```mermaid
graph TD
    subgraph "System State Layer"
        SystemSettingsModel["SystemSettings [server/models/systemSettings.js]"]
        MultiUserCheck["isMultiUserMode()"]
    end

    subgraph "Operational Modes"
        SingleUser["Single-User Mode<br/>(AUTH_TOKEN / Global)"]
        MultiUser["Multi-User Mode<br/>(RBAC / User Accounts)"]
    end

    SystemSettingsModel --> MultiUserCheck
    MultiUserCheck -->|False| SingleUser
    MultiUserCheck -->|True| MultiUser
```

Sources: [server/endpoints/system.js:196-210](), [server/models/systemSettings.js]()

---

## Authentication System

Authentication controls access to endpoints and secures user sessions. In single-user mode, access is governed by shared tokens or static passwords. In multi-user mode, authentication relies on JSON Web Tokens (JWT) issued during login and validated on subsequent requests.

The server utilizes middleware such as `validatedRequest` and `userFromSession` to decode JWT credentials from authorization headers and map them to database user entities. Password recovery utilizes temporary tokens (`TemporaryAuthToken`) to allow secure resets via email or recovery codes.

For complete details on authentication modes, JWT token creation (`makeJWT`), session synchronization, middleware enforcement, and password recovery mechanisms, see [Authentication System](#4.1).

```mermaid
graph TB
    subgraph "Client Request Space"
        ClientReq["HTTP Request with Authorization Bearer Token"]
    end

    subgraph "Middleware Entity Space [server/utils/http/index.js]"
        UserFromSession["userFromSession(request, response)"]
        DecodeJWT["decodeJWT(token)<br/>JWT.verify(token, process.env.JWT_SECRET)"]
    end

    subgraph "Data Entity Space [server/models/user.js]"
        UserModel["User.get({ id: valid.id })"]
    end

    ClientReq --> UserFromSession
    UserFromSession --> DecodeJWT
    DecodeJWT -->|Valid ID| UserModel
    UserModel -->|User Record| UserFromSession
```

Sources: [server/utils/http/index.js:39-65](), [server/endpoints/system.js:135-201]()

---

## Multi-User Management and RBAC

Multi-user environments rely on a strict role-based access control (RBAC) model defined across administrative endpoints and protection middleware. Users are assigned one of three primary roles: `admin`, `manager`, or `default`.

- **Admin**: Full system privileges, configuration management, user administration, and log inspection.
- **Manager**: Can manage users, generate invites, and configure workspaces, but cannot modify core system-level environment settings.
- **Default**: Standard user with restricted chat and workspace-assigned access.

Authorization is enforced via wrapper middleware like `strictMultiUserRoleValid([ROLES.admin, ROLES.manager])` on admin routes.

For details on role capabilities, user CRUD workflows, invitation generation, and workspace permission assignments, see [Multi-User Management](#4.2).

```mermaid
graph TD
    subgraph "Role Definition Space [server/utils/middleware/multiUserProtected.js]"
        RoleAdmin["ROLES.admin"]
        RoleManager["ROLES.manager"]
        RoleDefault["ROLES.default"]
    end

    subgraph "Enforcement Middleware"
        StrictValid["strictMultiUserRoleValid([ROLES.admin, ROLES.manager])"]
    end

    subgraph "Endpoint Entity Space [server/endpoints/admin.js]"
        AdminUsers["app.get('/admin/users')"]
        AdminNewUser["app.post('/admin/users/new')"]
        AdminInvites["app.get('/admin/invites')"]
    end

    RoleAdmin --> StrictValid
    RoleManager --> StrictValid
    StrictValid --> AdminUsers
    StrictValid --> AdminNewUser
    StrictValid --> AdminInvites
```

Sources: [server/utils/middleware/multiUserProtected.js:20-55](), [server/endpoints/admin.js:38-50](), [server/endpoints/admin.js:168-180]()

---

## API Key Management

API keys enable programmatic access to AnythingLLM's Developer API. Depending on the deployment mode, API keys are handled globally or tied directly to individual user accounts. 

- In single-user mode, API keys are shared and managed centrally.
- In multi-user mode, keys are tied to user permissions and managed via administrative interfaces.
- Browser extension API keys (`BrowserExtensionApiKey`) allow extension-based integrations to interact with the active instance securely.

For details on key generation, validation via `validApiKey` middleware, and migration strategies between operational modes, see [API Key Management](#4.3).

Sources: [server/endpoints/admin.js:517-569](), [server/models/apiKeys.js](), [server/models/browserExtensionApiKey.js]()

---

## Event Logging and Telemetry

AnythingLLM maintains an audit trail of sensitive administrative actions, authentication failures, and system events to support monitoring and debugging.

- **Event Logs**: The `EventLogs` model records structured entries via `EventLogs.logEvent(event, metadata, userId)` for actions such as `user_created`, `user_deleted`, `invite_created`, and invalid login attempts.
- **Telemetry**: Anonymous telemetry reports feature usage to core maintainers to aid roadmap prioritization. Telemetry collection respects user privacy preferences set in the UI.

For details on audit log schemas, retention, and telemetry configuration, see [Event Logging and Telemetry](#4.4).

Sources: [server/models/eventLogs.js](), [server/models/telemetry.js](), [server/endpoints/admin.js:70-77]()

---

## Scheduled Jobs and Background Workers

Background automation is driven by a Bree-based job runner managed through the `BackgroundService`. Scheduled tasks execute maintenance operations, recurring data synchronizations, and document processing pipeline updates.

Administrators can configure cron schedules, inspect execution history, and trigger manual runs using the Scheduled Jobs settings interface.

For details on job scheduling, the `ScheduledJob` model, execution lifecycles, and worker threads, see [Scheduled Jobs and Background Workers](#4.5).

Sources: [server/endpoints/system.js:64-65](), [frontend/src/utils/paths.js:193-201]()

---

## Mobile Connections

AnythingLLM supports remote connectivity and push notifications for companion mobile apps. The `MobileDevice` model tracks registered devices, authentication bindings, and notification preferences.

Administrators manage registered client devices and test notification pipelines directly from the Mobile Connections settings panel.

For details on the mobile API endpoints, device registration workflows, and push notification delivery, see [Mobile Connections](#4.6).

Sources: [server/models/mobileDevice.js](), [server/endpoints/system.js:67](), [frontend/src/utils/paths.js:181-189]()

---

## Administrative Endpoints Reference

The system administration backend exposes core utility, setup, and management endpoints across system and admin routers:

### System Endpoints (`server/endpoints/system.js`)
- `GET /ping`: Returns server health status `{ online: true }` [server/endpoints/system.js:85]().
- `GET /onboarding`: Evaluates whether initial system setup is finished [server/endpoints/system.js:102]().
- `GET /system/check-token`: Validates the active user session token [server/endpoints/system.js:135]().
- `GET /system/refresh-user`: Syncs session user object state with database records [server/endpoints/system.js:165]().

### Admin Endpoints (`server/endpoints/admin.js`)
- `GET /admin/users`: Retrieves all registered user accounts (Admin/Manager only) [server/endpoints/admin.js:38]().
- `POST /admin/users/new`: Provisions a new user account with specified roles [server/endpoints/admin.js:52]().
- `DELETE /admin/user/:id`: Removes a user account and associated keys [server/endpoints/admin.js:135]().
- `GET /admin/invites`: Lists active workspace invitations [server/endpoints/admin.js:168]().

Sources: [server/endpoints/system.js:82-201](), [server/endpoints/admin.js:38-180]()

---

