<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 11 Authentication and Security · fetched 2026-11-19 -->

# Authentication and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/open_webui/env.py](backend/open_webui/env.py)
- [backend/open_webui/models/auths.py](backend/open_webui/models/auths.py)
- [backend/open_webui/models/oauth_sessions.py](backend/open_webui/models/oauth_sessions.py)
- [backend/open_webui/models/users.py](backend/open_webui/models/users.py)
- [backend/open_webui/routers/auths.py](backend/open_webui/routers/auths.py)
- [backend/open_webui/utils/auth.py](backend/open_webui/utils/auth.py)
- [backend/open_webui/utils/oauth.py](backend/open_webui/utils/oauth.py)
- [backend/open_webui/utils/webhook.py](backend/open_webui/utils/webhook.py)

</details>



## Purpose and scope

This page outlines how Open WebUI organizes authentication, authorization, and related security concerns. It is a parent-page overview: use the linked child pages for protocol flows, configuration, and implementation details. The authentication router brings together user-session endpoints, authentication utilities, MFA routing, and access-control helpers [backend/open_webui/routers/auths.py:64-90]().

Sources: [backend/open_webui/routers/auths.py:64-90]()

## Overview of Authentication Methods

Authentication supports multiple paths, including password sign-in, OAuth, LDAP, trusted headers, and API keys. The `auths` router imports the relevant request models, authentication helpers, and configuration; its routes use `MfaRoute` and a sign-in rate limiter [backend/open_webui/routers/auths.py:12-40](), [backend/open_webui/routers/auths.py:43-106](). Password hashing and validation are provided by `get_password_hash` and `validate_password` [backend/open_webui/utils/auth.py:172-195](). For details, see [Authentication Methods](#11.1).

### Authentication components at a glance

```mermaid
flowchart LR
    Request[""Authentication request""] --> AuthRouter[""routers/auths.py: router""]
    AuthRouter --> Password[""Password helpers: utils/auth.py""]
    AuthRouter --> OAuth[""OAuth integration: utils/oauth.py""]
    AuthRouter --> LDAP[""LDAP support: ldap3 in routers/auths.py""]
    AuthRouter --> Trusted[""Trusted-header configuration""]
    AuthRouter --> APIKey[""API-key models and helpers""]
    AuthRouter --> Identity[""models/users.py: Users""]
    AuthRouter --> Authorization[""utils/access_control.py""]
```

Sources: [backend/open_webui/routers/auths.py:12-89](), [backend/open_webui/utils/auth.py:15-40](), [backend/open_webui/models/auths.py:27-38](), [backend/open_webui/models/users.py:142-171]()

## OAuth and OpenID Connect Integration

OAuth functionality is organized around `open_webui.utils.oauth`, which imports Authlib's Starlette OAuth client and defines client metadata types. OAuth sessions are managed via encrypted database models in `open_webui.models.oauth_sessions` using Fernet encryption [backend/open_webui/utils/oauth.py:16-32](), [backend/open_webui/models/oauth_sessions.py:62-100](). For details, see [OAuth Integration](#11.2).

### OAuth code entities

```mermaid
flowchart LR
    Provider[""OAuth provider""] --> ClientTypes[""OAuthClientMetadata""]
    ClientTypes --> ClientInfo[""OAuthClientInformationFull""]
    ClientInfo --> OAuthMgr[""get_system_oauth_token""]
    OAuthMgr --> SessionRecord[""OAuthSession database model""]
```

Sources: [backend/open_webui/utils/oauth.py:16-32](), [backend/open_webui/utils/oauth.py:104-122](), [backend/open_webui/utils/oauth.py:132-163](), [backend/open_webui/models/oauth_sessions.py:21-37]()

## LDAP and Active Directory Integration

The authentication router imports `ldap3` connection, server, TLS, and DN/filter utilities, and defines LDAP configuration-key mappings for server connection, account search, TLS, and group settings [backend/open_webui/routers/auths.py:16-18](), [backend/open_webui/routers/auths.py:151-170](). For setup and provisioning details, see [LDAP Integration](#11.3).

Sources: [backend/open_webui/routers/auths.py:16-18](), [backend/open_webui/routers/auths.py:151-170]()

## Access Control and Role-Based Access Control (RBAC)

The `User` database model stores a user's role alongside identity and profile data. The authentication router imports `get_permissions` and `has_permission` from `utils.access_control`, connecting identity handling to permission checks [backend/open_webui/routers/auths.py:65-65](). For roles, groups, access grants, and SCIM, see [Access Control and RBAC](#11.4).

### Identity and authorization code entities

```mermaid
flowchart LR
    AuthRouter[""routers/auths.py""] --> CurrentUser[""get_current_user""]
    AuthRouter --> AdminUser[""get_admin_user""]
    AuthRouter --> PermissionFns[""get_permissions and has_permission""]
    PermissionFns --> UserModel[""models/users.py: UserModel""]
    UserModel --> Role[""User.role""]
```

Sources: [backend/open_webui/routers/auths.py:65-80]()

## Token and Session Management

Authentication models define token response shapes, API-key forms, MFA challenges, and credential records. The utility module sets `SESSION_SECRET` from `WEBUI_SECRET_KEY` and declares `HS256` as its JWT algorithm [backend/open_webui/models/auths.py:43-54](), [backend/open_webui/utils/auth.py:47-49](). Sign-in and OAuth token exchange have configured rate limiters in the authentication router [backend/open_webui/routers/auths.py:96-106](). For lifecycle and revocation details, see [Token and Session Management](#11.5).

Sources: [backend/open_webui/models/auths.py:43-54](), [backend/open_webui/utils/auth.py:47-49](), [backend/open_webui/routers/auths.py:96-106]()

## Client-side Encryption Module

Client-side encryption is a separate topic from the backend authentication and OAuth-session mechanisms described above. For the Rust/WASM crate, encryption build tooling, and frontend bindings, see [Client-side Encryption Module](#11.6).

Sources: [backend/open_webui/models/auths.py:43-54]()

## How the topics fit together

Authentication establishes a user identity; the user model holds account role and profile data, while access-control helpers provide the permission-checking interface used by the authentication router. OAuth adds provider-backed identity and encrypted OAuth-session storage, and token/session management covers credentials and their lifecycle [backend/open_webui/routers/auths.py:65-80](), [backend/open_webui/models/auths.py:43-54]().

```mermaid
flowchart TD
    Methods[""Authentication methods""] --> Identity[""User identity""]
    Identity --> Roles[""User.role""]
    Roles --> Permissions[""get_permissions and has_permission""]
    Methods --> Tokens[""Token and session management""]
    OAuth[""OAuth integration""] --> Tokens
    LDAP[""LDAP integration""] --> Identity
    Encryption[""Client-side encryption module""] -. "separate child topic" .-> Security[""Security topics""]
```

Sources: [backend/open_webui/routers/auths.py:12-40](), [backend/open_webui/routers/auths.py:65-80](), [backend/open_webui/models/auths.py:43-54]()

## Child pages

- [Authentication Methods](#11.1) — JWT, sessions, API keys, trusted headers, and login/signup UI.
- [OAuth Integration](#11.2) — OAuth flows, client registration, token refresh, and encrypted sessions.
- [LDAP Integration](#11.3) — LDAP/AD authentication, provisioning, and group synchronization.
- [Access Control and RBAC](#11.4) — Roles, permissions, access grants, SCIM, and groups.
- [Token and Session Management](#11.5) — Token lifecycle, Redis session storage, revocation, and expiry.
- [Client-side Encryption Module](#11.6) — Rust/WASM encryption, build tooling, and frontend bindings.

Sources: [backend/open_webui/routers/auths.py:12-90](), [backend/open_webui/models/auths.py:43-54]()

---

