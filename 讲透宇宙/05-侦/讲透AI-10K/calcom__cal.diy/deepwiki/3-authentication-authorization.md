<!-- source: DeepWiki mcp.deepwiki.com · repo calcom/cal.diy · page 3 Authentication & Authorization · fetched 2026-11-19 -->

# Authentication & Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/(use-page-wrapper)/auth/error/page.tsx](apps/web/app/(use-page-wrapper)/auth/error/page.tsx)
- [apps/web/modules/settings/security/two-factor-auth-view.tsx](apps/web/modules/settings/security/two-factor-auth-view.tsx)
- [apps/web/modules/users/components/AdminPasswordBanner.test.tsx](apps/web/modules/users/components/AdminPasswordBanner.test.tsx)
- [apps/web/modules/users/components/AdminPasswordBanner.tsx](apps/web/modules/users/components/AdminPasswordBanner.tsx)
- [packages/features/auth/lib/getServerSession.ts](packages/features/auth/lib/getServerSession.ts)
- [packages/features/auth/lib/next-auth-options.test.ts](packages/features/auth/lib/next-auth-options.test.ts)
- [packages/features/auth/lib/next-auth-options.ts](packages/features/auth/lib/next-auth-options.ts)
- [packages/features/auth/lib/userFromSessionUtils.ts](packages/features/auth/lib/userFromSessionUtils.ts)
- [packages/features/data-table/__tests__/filterSegments/create.test.ts](packages/features/data-table/__tests__/filterSegments/create.test.ts)
- [packages/features/data-table/__tests__/filterSegments/delete.test.ts](packages/features/data-table/__tests__/filterSegments/delete.test.ts)
- [packages/features/data-table/__tests__/filterSegments/get.test.ts](packages/features/data-table/__tests__/filterSegments/get.test.ts)
- [packages/features/data-table/__tests__/filterSegments/update.test.ts](packages/features/data-table/__tests__/filterSegments/update.test.ts)
- [packages/features/schedules/services/ScheduleService.ts](packages/features/schedules/services/ScheduleService.ts)
- [packages/prisma/index.ts](packages/prisma/index.ts)
- [packages/trpc/server/middlewares/sessionMiddleware.ts](packages/trpc/server/middlewares/sessionMiddleware.ts)
- [packages/trpc/server/routers/publicViewer/procedures/event.ts](packages/trpc/server/routers/publicViewer/procedures/event.ts)
- [packages/types/next-auth.d.ts](packages/types/next-auth.d.ts)

</details>



The Cal.diy authentication system is a multi-layered architecture designed to support diverse identity providers, multi-tenant organizations, and secure API access. It primarily leverages **NextAuth.js** for the web application and a custom **NestJS-based** layer for the Platform API (v2).

## System Architecture

The authentication flow bridges the web application session (NextAuth) with the backend data layer (Prisma). It ensures that users are not only identified but also authorized based on their organizational context and security status (e.g., 2FA enforcement).

### Auth Flow & Entity Mapping
The following diagram illustrates how high-level authentication concepts map to specific code entities and how they interact during a session lifecycle.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserLogin["User Login"]
        SessionMgmt["Session Management"]
        AccessControl["Access Control"]
    end

    subgraph "Code Entity Space"
        NP["next-auth-options.ts"]
        GSS["getServerSession.ts"]
        GUS["getUserSession.ts"]
        SMW["sessionMiddleware.ts"]
        UR["UserRepository.ts"]
        PA["Prisma Client Extensions"]
    end

    UserLogin --> NP
    NP -- "validates via" --> UR
    SessionMgmt --> GSS
    GSS -- "caches in" --> LRU["LRUCache"]
    AccessControl --> SMW
    SMW -- "calls" --> GUS
    GUS -- "fetches" --> GSS
    UR -- "respects" --> PA
```
**Sources:** [packages/features/auth/lib/next-auth-options.ts:151-163](), [packages/features/auth/lib/getServerSession.ts:26-42](), [packages/trpc/server/middlewares/sessionMiddleware.ts:7-17](), [packages/prisma/index.ts:79-83]()

---

## Web Authentication (NextAuth.js)

The core of the web application's identity management is built on NextAuth.js. It supports multiple `IdentityProviders` including Google, Azure AD (OIDC), SAML, and standard Credentials (Email/Password).

- **Identity Providers:** Managed via `getIdentityProvider` and configured within the `AuthOptions` [packages/features/auth/lib/next-auth-options.ts:5-51]().
- **Session Strategy:** Uses JWT-based sessions. The `getServerSession` implementation is a slimmed-down, high-performance version that utilizes an `LRUCache` to minimize database hits for session validation [packages/features/auth/lib/getServerSession.ts:26-39]().
- **Security States:** Includes logic for `INACTIVE_ADMIN`, a state where a user has administrative privileges but hasn't met security requirements like 2FA or a strong password [packages/types/next-auth.d.ts:43-45](). This state is communicated to the user via the `AdminPasswordBanner` [apps/web/modules/users/components/AdminPasswordBanner.tsx:32-35]().

For details, see [NextAuth.js Configuration & Session Management](#3.1).

**Sources:** [packages/features/auth/lib/next-auth-options.ts:47-50](), [packages/features/auth/lib/getServerSession.ts:57-62](), [apps/web/modules/users/components/AdminPasswordBanner.tsx:9-30]()

---

## Authorization & Guards

Authorization is enforced at multiple levels, primarily through tRPC middlewares for the web app and NestJS guards for the API.

### tRPC Middlewares
The system uses specialized middlewares to protect procedures:
- `isAuthed`: Basic check to ensure a valid session and user exist [packages/trpc/server/middlewares/sessionMiddleware.ts:7-24]().
- `isAdminMiddleware`: Restricts access to global platform admins [packages/trpc/server/middlewares/sessionMiddleware.ts:26-32]().
- `isOrgAdminMiddleware`: Restricts access to organization-level owners or admins [packages/trpc/server/middlewares/sessionMiddleware.ts:35-41]().

### Data Access Security
Security is also enforced at the database level using Prisma extensions. The `excludeLockedUsersExtension` automatically prevents locked accounts from being returned in standard queries, ensuring that even if a session exists, a locked user cannot perform operations [packages/prisma/index.ts:68-83]().

**Sources:** [packages/trpc/server/middlewares/sessionMiddleware.ts:7-41](), [packages/prisma/index.ts:68-83]()

---

## API v2 Authentication

The Platform API (v2) operates independently of the web session, utilizing its own authentication strategies tailored for headless integration.

- **Strategies:** Supports API Keys and OAuth 2.0 Bearer tokens.
- **Client Types:** Distinguishes between standard `OAuthClient` and `PlatformOAuthClient` for managed infrastructure.
- **Permission Guards:** Uses a granular role-based access control (RBAC) system to manage permissions across different API domains.

For details, see [API v2 Authentication & OAuth Clients](#3.2).

---

## Authentication State Machine

The following diagram shows the transition of a user from an unauthenticated state to an active session, including security checks and organizational logic.

```mermaid
stateDiagram-v2
    [*] --> Unauthenticated
    Unauthenticated --> Authenticating : "Credentials / OAuth"
    Authenticating --> Locked : "Account Locked (Prisma Extension)"
    Authenticating --> InactiveAdmin : "Admin missing 2FA/Password"
    Authenticating --> Authenticated : "Success"
    
    state Authenticated {
        [*] --> SessionActive
        SessionActive --> SessionCached : "LRUCache.set()"
        SessionActive --> OrgJoined : "Auto-link via domain"
    }
    
    InactiveAdmin --> AdminBanner : "Display Warning"
    AdminBanner --> Authenticated : "Security Requirements Met"
    Locked --> AuthErrorPage : "Display Error"
```
**Sources:** [packages/features/auth/lib/next-auth-options.ts:170-172](), [packages/features/auth/lib/getServerSession.ts:147-151](), [apps/web/modules/users/components/AdminPasswordBanner.tsx:32-35](), [packages/features/auth/lib/next-auth-options.ts:129-145]()

---

## Key Components

| Component | Description | File Path |
| :--- | :--- | :--- |
| `authorizeCredentials` | Validates email/password, checks rate limits, and account locks. | [packages/features/auth/lib/next-auth-options.ts:151]() |
| `getServerSession` | High-performance session retrieval with LRU caching and profile enrichment. | [packages/features/auth/lib/getServerSession.ts:39]() |
| `getUserSession` | Utility to extract user and session data from tRPC context. | [packages/trpc/server/middlewares/sessionMiddleware.ts:10]() |
| `AdminPasswordBanner` | UI component that warns admins in the `INACTIVE_ADMIN` state. | [apps/web/modules/users/components/AdminPasswordBanner.tsx:32]() |
| `TwoFactorAuthView` | Client-side view for managing 2FA status and triggering session refreshes. | [apps/web/modules/settings/security/two-factor-auth-view.tsx:27]() |

**Sources:** [packages/features/auth/lib/next-auth-options.ts:151](), [packages/features/auth/lib/getServerSession.ts:39](), [packages/trpc/server/middlewares/sessionMiddleware.ts:10](), [apps/web/modules/users/components/AdminPasswordBanner.tsx:32](), [apps/web/modules/settings/security/two-factor-auth-view.tsx:27]()

---

