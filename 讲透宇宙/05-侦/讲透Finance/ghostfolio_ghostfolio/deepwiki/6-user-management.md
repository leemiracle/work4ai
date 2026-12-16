<!-- source: DeepWiki mcp.deepwiki.com · repo ghostfolio/ghostfolio · page 6 User Management · fetched 2026-11-12 -->

# User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/auth/auth.controller.ts](apps/api/src/app/auth/auth.controller.ts)
- [apps/api/src/app/auth/auth.service.ts](apps/api/src/app/auth/auth.service.ts)
- [apps/api/src/app/auth/web-auth.service.ts](apps/api/src/app/auth/web-auth.service.ts)
- [apps/api/src/app/import/import-data.dto.ts](apps/api/src/app/import/import-data.dto.ts)
- [apps/api/src/app/import/import.controller.ts](apps/api/src/app/import/import.controller.ts)
- [apps/api/src/app/import/import.module.ts](apps/api/src/app/import/import.module.ts)
- [apps/api/src/app/import/import.service.ts](apps/api/src/app/import/import.service.ts)
- [apps/api/src/app/user/user.controller.ts](apps/api/src/app/user/user.controller.ts)
- [apps/api/src/app/user/user.service.ts](apps/api/src/app/user/user.service.ts)
- [apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.component.ts](apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.component.ts)
- [apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.html](apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.html)
- [apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.scss](apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.scss)
- [apps/client/src/app/components/user-account-access/create-or-update-access-dialog/create-or-update-access-dialog.component.ts](apps/client/src/app/components/user-account-access/create-or-update-access-dialog/create-or-update-access-dialog.component.ts)
- [apps/client/src/app/components/user-account-access/create-or-update-access-dialog/create-or-update-access-dialog.html](apps/client/src/app/components/user-account-access/create-or-update-access-dialog/create-or-update-access-dialog.html)
- [apps/client/src/app/components/user-account-access/user-account-access.component.ts](apps/client/src/app/components/user-account-access/user-account-access.component.ts)
- [apps/client/src/app/components/user-account-settings/user-account-settings.component.ts](apps/client/src/app/components/user-account-settings/user-account-settings.component.ts)
- [apps/client/src/app/components/user-account-settings/user-account-settings.html](apps/client/src/app/components/user-account-settings/user-account-settings.html)
- [apps/client/src/app/pages/i18n/i18n-page.html](apps/client/src/app/pages/i18n/i18n-page.html)
- [apps/client/src/app/pages/register/register-page.component.ts](apps/client/src/app/pages/register/register-page.component.ts)
- [apps/client/src/app/pages/register/register-page.html](apps/client/src/app/pages/register/register-page.html)
- [apps/client/src/app/services/web-authn.service.ts](apps/client/src/app/services/web-authn.service.ts)
- [prisma/schema.prisma](prisma/schema.prisma)

</details>



## Purpose and Scope

The User Management system in Ghostfolio handles user authentication, authorization, profile management, settings, preferences, and permissions. It defines how users interact with the application, controls access to features based on roles and subscription status, and manages user data and preferences throughout the application lifecycle. This document covers the core user model, authentication methods, permission system, user settings, and how the UI adapts based on user state.

For details specifically about authentication and authorization mechanisms, see [Authentication and Authorization](#6.1).

For information about the user service and settings management, see [User Service and Settings](#6.2).

## User Model and Data Structure

### Core User Entity Model

The User model is central to Ghostfolio's user management system, connecting to various other entities defined in the Prisma schema:

```mermaid
classDiagram
    User "1" --> "1" Settings : has
    User "1" --> "n" Account : owns
    User "1" --> "n" Access : grants/receives
    User "1" --> "1" Analytics : tracks
    User "1" --> "n" Order : performs
    User "1" --> "n" AuthDevice : registers
    
    class User {
        id: String
        accessToken: String
        role: Role
        createdAt: DateTime
        updatedAt: DateTime
    }
    
    class Settings {
        userId: String
        settings: Json
    }
    
    class Account {
        id: String
        userId: String
        name: String
        currency: String
    }
    
    class Access {
        id: String
        userId: String
        granteeUserId: String
        permissions: AccessPermission[]
    }
    
    class Analytics {
        userId: String
        activityCount: Int
        lastRequestAt: DateTime
    }
```

Sources:
- [prisma/schema.prisma:12-27]()
- [prisma/schema.prisma:29-51]()
- [prisma/schema.prisma:68-79]()
- [prisma/schema.prisma:179-184]()
- [apps/api/src/app/user/user.service.ts:35-46]()

### User Settings Structure

Ghostfolio provides extensive user settings that control display preferences, financial parameters, and localization. These are managed via `UserController` and stored in the `Settings` model.

Sources:
- [apps/api/src/app/user/user.controller.ts:153-193]()
- [apps/client/src/app/components/user-account-settings/user-account-settings.component.ts:157-179]()

## User Service Implementation

The `UserService` is the core backend service for user management, handling everything from CRUD operations to security token generation.

```mermaid
flowchart TD
    US[UserService] --> PS[PrismaService]
    US --> CS[ConfigurationService]
    US --> SS[SubscriptionService]
    
    subgraph "Key Methods"
        US_Get[getUser]
        US_Create[createUser]
        US_Token[generateAccessToken]
        US_Setting[updateUserSetting]
    end
    
    US_Get --> |"fetch"| PS
    US_Token --> |"salt"| CS
    US_Setting --> |"emit"| PortfolioChangedEvent
```

Sources:
- [apps/api/src/app/user/user.service.ts:55-66]()
- [apps/api/src/app/user/user.service.ts:85-97]()
- [apps/api/src/app/user/user.service.ts:99-107]()

The `UserService` provides several key functionalities:
1.  **Authentication**: Generates and validates hashed access tokens using `createAccessToken` [apps/api/src/app/user/user.service.ts:72-83]().
2.  **Profile Retrieval**: `getUser` aggregates account counts, activity history, and subscription status [apps/api/src/app/user/user.service.ts:99-164]().
3.  **Settings Management**: `updateUserSetting` merges incoming changes into the user's JSON settings object [apps/api/src/app/user/user.controller.ts:176-180]().

## Permissions System

The permissions system controls access to features based on user role (e.g., `ADMIN`, `USER`, `DEMO`) and subscription status.

-   **Role-Based Access**: Defined in `permissions.ts` and enforced via `HasPermissionGuard` [apps/api/src/app/user/user.controller.ts:1-2]().
-   **Feature Gating**: Certain actions, like high-volume imports, are restricted based on `SubscriptionType` [apps/api/src/app/import/import.controller.ts:60-70]().
-   **Portfolio Sharing**: The `Access` model allows users to grant specific permissions (like `READ_RESTRICTED`) to other users [prisma/schema.prisma:12-27]().

Sources:
- [apps/api/src/app/user/user.service.ts:41-44]()
- [apps/api/src/app/import/import.controller.ts:41-42]()

## Client-Side User Management

On the frontend, user state is managed by the client-side `UserService`. Components like `GfUserAccountSettingsComponent` allow users to modify their profiles.

-   **Settings UI**: Users can change `baseCurrency`, `language`, and `locale` [apps/client/src/app/components/user-account-settings/user-account-settings.html:12-164]().
-   **Security**: Users can generate new security tokens or delete their accounts, which requires validating the current token [apps/client/src/app/components/user-account-settings/user-account-settings.component.ts:181-207]().
-   **Access Management**: The `GfUserAccountAccessComponent` handles the UI for granting portfolio access to other users [apps/client/src/app/components/user-account-access/user-account-access.component.ts:55-123]().

Sources:
- [apps/client/src/app/components/user-account-settings/user-account-settings.component.ts:69-112]()
- [apps/client/src/app/components/user-account-access/user-account-access.component.ts:1-35]()

## Authentication Flow

Ghostfolio supports multiple authentication methods including Security Tokens (Access Tokens), Google OAuth, and OpenID Connect.

```mermaid
sequenceDiagram
    participant U as User
    participant C as Angular Client
    participant A as NestJS API (UserController)
    participant S as UserService
    
    U->>C: Enter Security Token
    C->>A: POST /user/access-token (validate)
    A->>S: validateAccessToken(token, userId)
    S->>S: createAccessToken(token, salt)
    A-->>C: JWT Auth Token
    C->>C: TokenStorageService.saveToken()
```

Sources:
- [apps/api/src/app/user/user.controller.ts:130-151]()
- [apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.html:6-26]()
- [apps/client/src/app/pages/register/register-page.component.ts:80-104]()

For details on the implementation of these flows, see [Authentication and Authorization](#6.1).

---

