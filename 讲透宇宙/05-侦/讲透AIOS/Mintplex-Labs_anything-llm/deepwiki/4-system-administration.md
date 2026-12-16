<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 4 System Administration · fetched 2026-11-16 -->

# System Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/App.jsx](frontend/src/App.jsx)
- [frontend/src/components/Modals/Password/MultiUserAuth.jsx](frontend/src/components/Modals/Password/MultiUserAuth.jsx)
- [frontend/src/components/Modals/Password/SingleUserAuth.jsx](frontend/src/components/Modals/Password/SingleUserAuth.jsx)
- [frontend/src/components/Modals/Password/index.jsx](frontend/src/components/Modals/Password/index.jsx)
- [frontend/src/components/PrivateRoute/index.jsx](frontend/src/components/PrivateRoute/index.jsx)
- [frontend/src/components/SettingsSidebar/index.jsx](frontend/src/components/SettingsSidebar/index.jsx)
- [frontend/src/components/UserMenu/AccountModal/index.jsx](frontend/src/components/UserMenu/AccountModal/index.jsx)
- [frontend/src/components/lib/Modal/index.jsx](frontend/src/components/lib/Modal/index.jsx)
- [frontend/src/components/lib/PasswordInput/index.jsx](frontend/src/components/lib/PasswordInput/index.jsx)
- [frontend/src/models/admin.js](frontend/src/models/admin.js)
- [frontend/src/models/system.js](frontend/src/models/system.js)
- [frontend/src/pages/Admin/Users/NewUserModal/index.jsx](frontend/src/pages/Admin/Users/NewUserModal/index.jsx)
- [frontend/src/pages/Admin/Users/UserRow/EditUserModal/index.jsx](frontend/src/pages/Admin/Users/UserRow/EditUserModal/index.jsx)
- [frontend/src/pages/GeneralSettings/Security/index.jsx](frontend/src/pages/GeneralSettings/Security/index.jsx)
- [frontend/src/pages/OnboardingFlow/Steps/UserSetup/index.jsx](frontend/src/pages/OnboardingFlow/Steps/UserSetup/index.jsx)
- [frontend/src/utils/paths.js](frontend/src/utils/paths.js)
- [server/endpoints/admin.js](server/endpoints/admin.js)
- [server/endpoints/system.js](server/endpoints/system.js)
- [server/models/user.js](server/models/user.js)

</details>



## Purpose and Scope

This document provides an overview of AnythingLLM's system administration capabilities, including authentication, user management, API key management, event logging, background jobs, and mobile connectivity. It covers the core administrative infrastructure that enables both single-user and multi-user deployments.

For detailed information about specific subsystems:
- Authentication mechanisms and session management: see [Authentication System](#4.1)
- User roles, permissions, and CRUD operations: see [Multi-User Management](#4.2)
- API key generation and management: see [API Key Management](#4.3)
- Event logging and telemetry collection: see [Event Logging and Telemetry](#4.4)
- Background job scheduling and execution: see [Scheduled Jobs and Background Workers](#4.5)
- Mobile device management and push notifications: see [Mobile Connections](#4.6)

For configuration of AI providers and system settings, see [Configuration System](#3).

---

## System Administration Overview

AnythingLLM supports two distinct operational modes:

1. **Single-User Mode**: Password-based authentication using the `AUTH_TOKEN` environment variable. In this mode, the system operates with a global password, and all API keys are shared.
2. **Multi-User Mode**: User account-based authentication with role-based access control (RBAC), individual API keys, and workspace permissions.

The system automatically detects the operational mode via `SystemSettings.isMultiUserMode()` [server/endpoints/system.js:200]() and adjusts authentication behavior accordingly. Transitioning from single-user to multi-user mode is a one-way operation triggered via the `/system/enable-multi-user` endpoint [server/endpoints/system.js:636](), which creates an initial admin user and migrates existing browser extension API keys [server/endpoints/system.js:671]().

Sources: [server/endpoints/system.js:196-210](), [server/endpoints/system.js:636-689](), [frontend/src/models/system.js:241-249]()

---

## Authentication Architecture

### Authentication Flow Diagram

The following diagram maps the logical authentication flow to the specific code entities responsible for processing requests and managing state.

```mermaid
graph TB
    subgraph "Frontend Layer [frontend/src/models/system.js]"
        LoginUI["Login UI"]
        SessionToken["JWT Session Token<br/>localStorage: 'anythingllm_authToken'"]
        AuthCheck["System.checkAuth()"]
        RefreshUserFrontend["System.refreshUser()"]
        RecoverAccountFrontend["System.recoverAccount()"]
        ResetPasswordFrontend["System.resetPassword()"]
    end
    
    subgraph "Express Endpoints [server/endpoints/system.js]"
        RequestToken["app.post('/request-token')"]
        CheckToken["app.get('/system/check-token')"]
        RefreshUserBackend["app.get('/system/refresh-user')"]
        RecoverAccountBackend["app.post('/system/recover-account')"]
        ResetPasswordBackend["app.post('/system/reset-password')"]
    end
    
    subgraph "Auth Logic & Middleware"
        MultiUserCheck["SystemSettings.isMultiUserMode()"]
        UserFromSession["userFromSession(request, response)"]
        MakeJWT["makeJWT(userOrToken)"]
        PasswordRecoveryModule["PasswordRecovery module"]
    end
    
    subgraph "Data Layer [Prisma / SQLite]"
        UserModel["User Model [server/models/user.js]"]
        SettingsModel["SystemSettings [server/models/systemSettings.js]"]
        TemporaryAuthTokenModel["TemporaryAuthToken [server/models/temporaryAuthToken.js]"]
    end
    
    LoginUI -->|POST credentials| RequestToken
    RequestToken --> MultiUserCheck
    
    MultiUserCheck -->|true| UserModel
    UserModel -->|bcrypt.compareSync| MakeJWT
    
    MakeJWT --> SessionToken
    SessionToken -->|Header: Authorization| AuthCheck
    AuthCheck --> CheckToken
    CheckToken --> UserFromSession
    
    UserFromSession -->|Decodes JWT| UserModel
    
    RefreshUserFrontend --> RefreshUserBackend
    RefreshUserBackend --> UserFromSession
    
    RecoverAccountFrontend --> RecoverAccountBackend
    RecoverAccountBackend --> PasswordRecoveryModule
    PasswordRecoveryModule --> TemporaryAuthTokenModel
    
    ResetPasswordFrontend --> ResetPasswordBackend
    ResetPasswordBackend --> PasswordRecoveryModule
    PasswordRecoveryModule --> UserModel
```

Sources: [server/endpoints/system.js:126-237](), [server/utils/http/index.js:10-21](), [frontend/src/models/system.js:127-150](), [server/endpoints/system.js:56-60](), [server/models/temporaryAuthToken.js]()

### Session Management

Sessions are managed using JWT tokens. The frontend periodically validates tokens using the `/system/check-token` endpoint [server/endpoints/system.js:127]() and refreshes user data via `/system/refresh-user` [server/endpoints/system.js:157]() to keep the user object synchronized with the database (e.g., checking for suspension).

- **Token Validation**: `System.checkAuth()` is called by the frontend to verify the current token is still valid. [frontend/src/models/system.js:127-136]()
- **User Refresh**: `System.refreshUser()` updates the local user state from the server session. [frontend/src/models/system.js:155-166]()
- **Middleware**: The `validatedRequest` middleware is used across most system and admin endpoints to ensure a valid session or API key is present. [server/endpoints/system.js:128]()

### Password Recovery System

Multi-user mode includes a password recovery mechanism using one-time recovery codes:

- **Recovery**: Users can submit their username and codes to `/system/recover-account`. This is handled by the `recoverAccount` function from the `PasswordRecovery` utility [server/endpoints/system.js:59]().
- **Reset**: If codes are valid, a temporary reset token allows the user to set a new password via `/system/reset-password`. This uses the `resetPassword` function from the `PasswordRecovery` utility [server/endpoints/system.js:60]().

Sources: [server/endpoints/system.js:424-471](), [frontend/src/models/system.js:167-202](), [server/endpoints/system.js:59-62]()

---

## User Roles and Permission Model

### Role Hierarchy and Middleware

AnythingLLM uses a tiered permission system defined by `ROLES` in `multiUserProtected.js`.

```mermaid
graph TD
    subgraph "Roles [server/utils/middleware/multiUserProtected.js]"
        Admin["ROLES.admin"]
        Manager["ROLES.manager"]
        Default["ROLES.default"]
    end

    subgraph "Middleware Enforcement"
        Strict["strictMultiUserRoleValid([roles])"]
        Flex["flexUserRoleValid([roles])"]
    end

    subgraph "Admin Operations [server/endpoints/admin.js]"
        UserCRUD["User Management<br/>/admin/users"]
        WSCrud["Workspace Management<br/>/admin/workspaces"]
        Prefs["System Preferences<br/>/admin/system-preferences"]
        Invites["Invite Management<br/>/admin/invites"]
    end

    Admin --> Strict
    Manager --> Strict
    Strict --> UserCRUD
    Strict --> WSCrud
    Strict --> Invites
    
    Admin --> Flex
    Flex --> Prefs
```

Sources: [server/utils/middleware/multiUserProtected.js:48-50](), [server/endpoints/admin.js:22-25](), [server/endpoints/admin.js:38-50](), [server/endpoints/admin.js:162-173]()

### Role Capabilities

| Role | Capabilities | Implementation Note |
|------|-------------|---------------------|
| **admin** | Full system access, including provider configuration, logs, and mobile management. | Verified via `strictMultiUserRoleValid([ROLES.admin])` |
| **manager** | Can manage users, invites, and workspaces. | Verified via `strictMultiUserRoleValid([ROLES.admin, ROLES.manager])` |
| **default** | Basic chat access to permitted workspaces. | Default role for new users [server/models/user.js:111](). |

Sources: [server/utils/middleware/multiUserProtected.js:24-51](), [server/endpoints/admin.js:40](), [server/models/user.js:51-59]()

---

## Multi-User Mode Activation

The transition to multi-user mode is handled by `app.post("/system/enable-multi-user")`. This process:
1. Validates that the system is currently in single-user mode. [server/endpoints/system.js:640]()
2. Creates the primary administrator account using the provided credentials. [server/endpoints/system.js:659]()
3. Updates the `multi_user_mode` setting in the database. [server/endpoints/system.js:670]()
4. Migrates existing browser extension API keys to the new admin user. [server/endpoints/system.js:671]()

Sources: [server/endpoints/system.js:636-689](), [frontend/src/models/system.js:229-240]()

---

## API Key Management

API keys allow programmatic access to the AnythingLLM Developer API.

- **Single-User Mode**: API keys are global and managed via `/system/api-keys`. [server/endpoints/system.js:1054]()
- **Multi-User Mode**: API keys are owned by specific users and managed via `/admin/api-keys`. [server/endpoints/admin.js:517]()
- **Validation**: The `validApiKey` middleware extracts the `X-Api-Key` header and validates it against the `ApiKey` model. [server/models/apiKeys.js]()

Sources: [server/endpoints/system.js:1054-1127](), [server/endpoints/admin.js:517-569](), [frontend/src/models/admin.js:217-238]()

---

## Event Logging and Telemetry

AnythingLLM maintains an audit trail of administrative and security events.

### Event Log System
Events are recorded using `EventLogs.logEvent(event, metadata, userId)`. Common logged events include:
- `failed_login_invalid_username`: Recorded when a login attempt fails due to non-existent user. [server/endpoints/system.js:216]()
- `user_created`: Recorded when a new user is added by an admin. [server/endpoints/admin.js:70]()
- `invite_created`: Recorded when a new workspace invitation is generated. [server/endpoints/admin.js:192]()

### Telemetry
The system sends anonymous telemetry for significant events to help the maintainers understand feature adoption. This can be managed in the privacy settings.

Sources: [server/models/eventLogs.js](), [server/models/telemetry.js](), [server/endpoints/system.js:1151-1188]()

---

## Background Jobs and Mobile

AnythingLLM includes advanced administration features for automation and remote access.

- **Scheduled Jobs**: A Bree-based job runner manages tasks like document syncing and orphan cleanup. Admins can monitor job execution history via the UI. For details, see [Scheduled Jobs and Background Workers](#4.5).
- **Mobile Connections**: Admins can manage mobile device registration and push notifications for remote chat access. For details, see [Mobile Connections](#4.6).

Sources: [server/endpoints/system.js:64-65](), [frontend/src/utils/paths.js:181-201]()

---

## Administrative Endpoints Reference

### System Endpoints (`server/endpoints/system.js`)
- `GET /ping`: Basic health check. [server/endpoints/system.js:81]()
- `GET /onboarding`: Checks if initial setup is complete. [server/endpoints/system.js:96]()
- `POST /system/update-env`: Updates system environment variables. [server/endpoints/system.js:691]()

### Admin Endpoints (`server/endpoints/admin.js`)
- `GET /admin/users`: Lists all registered users. [server/endpoints/admin.js:38]()
- `POST /admin/users/new`: Creates a new user account. [server/endpoints/admin.js:52]()
- `GET /admin/invites`: Lists active workspace invitations. [server/endpoints/admin.js:162]()
- `GET /admin/workspaces`: Lists all workspaces for management. [server/endpoints/admin.js:225]()

Sources: [server/endpoints/system.js:78-1232](), [server/endpoints/admin.js:35-569]()

---

