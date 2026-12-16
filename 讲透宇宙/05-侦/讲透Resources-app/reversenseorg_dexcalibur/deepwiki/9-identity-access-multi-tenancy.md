<!-- source: DeepWiki mcp.deepwiki.com · repo reversenseorg/dexcalibur · page 9 Identity, Access & Multi-tenancy · fetched 2026-11-16 -->

# Identity, Access & Multi-tenancy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/user/UserAccount.ts](src/user/UserAccount.ts)
- [src/user/UserService.ts](src/user/UserService.ts)
- [src/user/auth/AuthenticationService.ts](src/user/auth/AuthenticationService.ts)
- [src/user/session/SessionData.ts](src/user/session/SessionData.ts)
- [src/user/session/SessionService.ts](src/user/session/SessionService.ts)
- [src/user/session/SessionSettings.ts](src/user/session/SessionSettings.ts)
- [src/user/session/SessionStore.ts](src/user/session/SessionStore.ts)
- [src/user/session/UserSession.ts](src/user/session/UserSession.ts)
- [src/webapi/DelegateWebApi.ts](src/webapi/DelegateWebApi.ts)
- [src/webapi/settings.web.api.ts](src/webapi/settings.web.api.ts)

</details>



## Purpose and Scope
This page provides a high-level overview of Dexcalibur's identity, authentication, session management, access control (RBAC/ABAC), and multi-tenancy architecture. Dexcalibur handles multi-user environments, isolated workspaces, project permissions, and integration with external identity providers (OIDC, local authentication, API keys). 

As a parent page, this document outlines the core subsystems and links to detailed child pages:
- [Authentication & Sessions](#9.1)
- [Access Control (RBAC/ABAC)](#9.2)
- [Organizations, Applications & Licensing](#9.3)

Sources:
- `src/user/auth/AuthenticationService.ts:1-170` [src/user/auth/AuthenticationService.ts]()
- `src/user/UserService.ts:1-110` [src/user/UserService.ts]()

---

## 9.1 Authentication & Sessions

Dexcalibur uses `AuthenticationService` [src/user/auth/AuthenticationService.ts:141-170]() and `UserService` [src/user/UserService.ts:80-110]() to manage user accounts (`UserAccount`) and handle authentication through modular strategies including local username/password, OIDC (OpenID Connect), passwordless methods, and API keys. Sessions are managed via `UserSession` [src/user/session/UserSession.ts:76-90](), backed by `SessionStore` [src/user/session/SessionStore.ts:56-75]() and coordinated by `SessionService` [src/user/session/SessionService.ts:50-70]() to integrate with Express and ensure secure cookie handling and expiration tracking.

```mermaid
graph TD
    subgraph "Natural Language Space -> Code Entity Space"
      Req["Incoming HTTP Request"] --> AuthSvc["AuthenticationService"]
      AuthSvc --> LocalStrat["LocalStrategy / OidcAuthModule"]
      LocalStrat --> UserAcct["UserAccount"]
      AuthSvc --> SessSvc["SessionService"]
      SessSvc --> UserSess["UserSession"]
      UserSess --> SessStore["SessionStore"]
      SessStore --> DB[(MongodbDbCollection)]
    end
```
*Diagram 1: Authentication and Session Pipeline mapping natural concepts to code entities.*

For technical details, configuration parameters, and implementation specifics, see [Authentication & Sessions](#9.1).

Sources:
- `src/user/auth/AuthenticationService.ts:141-170` [src/user/auth/AuthenticationService.ts]()
- `src/user/UserAccount.ts:100-114` [src/user/UserAccount.ts]()
- `src/user/UserService.ts:80-110` [src/user/UserService.ts]()
- `src/user/session/UserSession.ts:76-90` [src/user/session/UserSession.ts]()
- `src/user/session/SessionStore.ts:56-75` [src/user/session/SessionStore.ts]()
- `src/user/session/SessionService.ts:50-70` [src/user/session/SessionService.ts]()

---

## 9.2 Access Control (RBAC/ABAC)

Access control across global settings, project scopes, and organizational boundaries is governed by `AccessControlManager` [src/user/auth/AuthenticationService.ts:42-43]() and associated control models. Dexcalibur implements Role-Based Access Control (RBAC) and Attribute-Based Access Control (ABAC) using classes like `AccessControl`, roles, user groups, and security zones (`SecurityZone`) to restrict API routes and project resources.

```mermaid
graph TD
    subgraph "Authorization Space"
      ReqContext["DelegateRequest / UserSession"] --> ACM["AccessControlManager"]
      ACM --> ProjACL["ProjectAccessControl"]
      ACM --> OrgACL["OrganizationAccessControl"]
      ACM --> GlobACL["GlobalAccessControl"]
      ProjACL --> Check["Role & Attribute Evaluation"]
    end
```
*Diagram 2: Access control enforcement workflow connecting requests to security rule evaluators.*

For detailed breakdowns of roles, attributes, and permission enforcement, see [Access Control (RBAC/ABAC)](#9.2).

Sources:
- `src/user/auth/AuthenticationService.ts:42-43` [src/user/auth/AuthenticationService.ts]()
- `src/user/UserService.ts:46-66` [src/user/UserService.ts]()
- `src/security/SecurityZone.ts:1-20` [src/security/SecurityZone.ts]()

---

## 9.3 Organizations, Applications & Licensing

Multi-tenancy and hierarchy management are structured around organizations (`OrganizationUnit`), user memberships, application units (`ApplicationUnit`), external marketplace connections (such as the Play Store), billing, and licensing components. These structures allow multiple teams or tenants to isolate their respective reverse engineering projects and asset repositories within the same Dexcalibur engine instance.

For full architecture details regarding organizational partitioning and licensing models, see [Organizations, Applications & Licensing](#9.3).

Sources:
- `src/user/auth/AuthenticationService.ts:48-51` [src/user/auth/AuthenticationService.ts]()
- `src/user/UserAccount.ts:43-88` [src/user/UserAccount.ts]()

---

