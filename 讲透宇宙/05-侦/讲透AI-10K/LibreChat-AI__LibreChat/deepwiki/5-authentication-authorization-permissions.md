<!-- source: DeepWiki mcp.deepwiki.com · repo LibreChat-AI/LibreChat · page 5 Authentication, Authorization & Permissions · fetched 2026-11-19 -->

# Authentication, Authorization & Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/controllers/AuthController.js](api/server/controllers/AuthController.js)
- [api/server/controllers/AuthController.spec.js](api/server/controllers/AuthController.spec.js)
- [api/server/controllers/auth/LoginController.js](api/server/controllers/auth/LoginController.js)
- [api/server/services/AuthService.js](api/server/services/AuthService.js)
- [api/server/services/AuthService.spec.js](api/server/services/AuthService.spec.js)
- [api/strategies/jwtStrategy.js](api/strategies/jwtStrategy.js)
- [api/strategies/jwtStrategy.spec.js](api/strategies/jwtStrategy.spec.js)
- [api/strategies/localStrategy.js](api/strategies/localStrategy.js)
- [api/strategies/openIdJwtStrategy.js](api/strategies/openIdJwtStrategy.js)
- [api/strategies/openIdJwtStrategy.spec.js](api/strategies/openIdJwtStrategy.spec.js)
- [api/strategies/openidStrategy.js](api/strategies/openidStrategy.js)
- [api/strategies/openidStrategy.spec.js](api/strategies/openidStrategy.spec.js)
- [api/typedefs.js](api/typedefs.js)
- [e2e/specs/mock/scenarios/reset-password-failure.spec.ts](e2e/specs/mock/scenarios/reset-password-failure.spec.ts)
- [packages/api/src/auth/openid.spec.ts](packages/api/src/auth/openid.spec.ts)
- [packages/api/src/auth/openid.ts](packages/api/src/auth/openid.ts)
- [packages/api/src/auth/passwordReset.ts](packages/api/src/auth/passwordReset.ts)
- [packages/api/src/utils/env.spec.ts](packages/api/src/utils/env.spec.ts)
- [packages/api/src/utils/env.ts](packages/api/src/utils/env.ts)
- [packages/api/src/utils/oidc.spec.ts](packages/api/src/utils/oidc.spec.ts)
- [packages/api/src/utils/oidc.ts](packages/api/src/utils/oidc.ts)

</details>



This section provides a high-level overview of the authentication, authorization, and permission architecture in LibreChat. It details how the system handles user identity verification, multi-strategy authentication, session persistence, and role-based access control (RBAC). Detailed technical specifications are delegated to child pages.

---

## 5.1 Overview of Auth Architecture

LibreChat separates authentication (verifying identity) from authorization (enforcing permissions). The core architecture comprises three primary subsystems:
- **AuthService & Token Layer**: Manages user registration, local credentials, password hashing via `bcrypt`, password reset tokens, email verification, and JWT issuance/revocation [api/server/services/AuthService.js:1-74]().
- **Identity Providers (IdP)**: Integrates third-party federated logins via Passport strategies (OpenID Connect, OAuth social logins, LDAP, and SAML), handling token validation, mapping, and session refresh coordination [api/strategies/openidStrategy.js:1-136](), [api/strategies/openIdJwtStrategy.js:1-152]().
- **Permissions & ACL**: Enforces resource-level access control through `PermissionService`, managing role definitions, user groups, and secure resource sharing links.

For registration flows, JWT lifecycles, and session management, see [AuthService, Tokens & Sessions](#5.1).
For OpenID Connect, social logins, LDAP, and SAML configurations, see [Identity Providers: OpenID, Social, LDAP & SAML](#5.2).
For ACL entries, role permissions, and resource sharing, see [ACL, Roles & Resource Sharing](#5.3).

Sources: [api/server/services/AuthService.js:1-74](), [api/strategies/openidStrategy.js:1-136](), [api/strategies/openIdJwtStrategy.js:1-152]()

---

## 5.2 User Identity, Tokens & Sessions

User authentication supports both local accounts (via `passport-local`) and federated tokens. User records store hashed secrets, 2FA states, and federation identifiers. Session state is maintained through durable database records and cryptographically signed cookies.

Local authentication verifies credentials using `passportLogin` in `api/strategies/localStrategy.js`, matching email records and comparing password hashes before issuing session credentials [api/strategies/localStrategy.js:18-61]().

### Diagram: Natural Language to Code Entities for Authentication Flow

Title: "AuthPipelineCodeEntities"
```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    ClientReq["Client Login Request"] --> ServerAPI["Express Server API Routing"]
  end
  subgraph "CodeEntitySpace"
    ServerAPI --> LocalStrat["localStrategy.js: passportLogin"]
    ServerAPI --> AuthCtrl["AuthController.js: registrationController"]
    LocalStrat --> AuthSvc["AuthService.js: logoutUser"]
    AuthCtrl --> AuthReg["AuthService.js: registerUser"]
    AuthReg --> TokenModel["packages/data-schemas/src/schema/token.ts"]
  end
```
Sources: [api/strategies/localStrategy.js:18-61](), [api/server/controllers/AuthController.js:66-90](), [api/server/services/AuthService.js:236-260]()

---

## 5.3 Federated Identity Providers & OpenID Connect

Federated authentication uses Passport strategies to bridge external identity providers. OpenID Connect implementations handle token exchange, JWKS verification via `jwks-rsa`, and automatic user provisioning [api/strategies/openIdJwtStrategy.js:130-158]().

To maintain session continuity across service calls without hammering the upstream IdP, LibreChat employs a robust OpenID session refresh mechanism featuring refresh flights and token bridges managed in controllers and recovery services [api/server/controllers/AuthController.js:100-136]().

### Diagram: Linking OpenID Connect Token Validation to Code Entities

Title: "OpenIDJWTValidationArchitecture"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    BearerToken["Incoming Bearer Token"] --> JwtValidation["JWT Signature & Audience Check"]
  end
  subgraph "CodeEntitySpace"
    JwtValidation --> Strategy["openIdJwtStrategy.js: openIdJwtLogin"]
    Strategy --> JwksClient["jwks-rsa: passportJwtSecret"]
    Strategy --> UserLookup["models/index.js: findUser"]
    UserLookup --> CacheStore["cache/getLogStores.js: CacheKeys.AUTH_USER_DOC"]
  end
```
Sources: [api/strategies/openIdJwtStrategy.js:130-158](), [api/strategies/openIdJwtStrategy.js:1-35]()

---

## 5.4 Access Control, Roles & Resource Sharing

Authorization is governed by a flexible Role-Based Access Control (RBAC) and Access Control List (ACL) model. 
- **PermissionService**: Evaluates user entitlements against requested resource actions.
- **Roles & User Groups**: Assigns system or custom roles (such as `SystemRoles.ADMIN` or `SystemRoles.USER`) to partition capabilities.
- **Sharing**: Generates cryptographically safe share tokens and ACL entries enabling granular access to conversations and artifacts.

For full architectural details on access control rules, see [ACL, Roles & Resource Sharing](#5.3).

Sources: [api/server/services/AuthService.js:1-15]()

---

## Links to Child Pages

- [AuthService, Tokens & Sessions](#5.1) — Registration/login flows, JWT, refresh, logout, password reset emails, 2FA, client AuthContext.
- [Identity Providers: OpenID, Social, LDAP & SAML](#5.2) — Passport strategies, OIDC session refresh, social logins, LDAP/SAML configuration.
- [ACL, Roles & Resource Sharing](#5.3) — PermissionService, ACL entries, role permissions, user groups, people picker, shared links.

---

## Summary Table: Auth Modules & Responsibilities

| Module / File Path | Primary Responsibility |
|-------------------|------------------------|
| `api/server/services/AuthService.js` | User registration, password reset tokens, logout, session lifecycle |
| `api/server/controllers/AuthController.js` | Express request handlers for authentication, registration, and refresh |
| `api/strategies/localStrategy.js` | Local email/password Passport strategy and validation |
| `api/strategies/openidStrategy.js` | OpenID Connect client configuration and authorization parameters |
| `api/strategies/openIdJwtStrategy.js` | JWKS-based JWT extraction and stateless Bearer validation |

Sources: [api/server/services/AuthService.js:1-74](), [api/server/controllers/AuthController.js:66-90](), [api/strategies/localStrategy.js:1-81](), [api/strategies/openidStrategy.js:1-136](), [api/strategies/openIdJwtStrategy.js:1-152]()

---

