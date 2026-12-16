<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCTI-Platform/opencti · page 5 Authentication and Security · fetched 2026-11-19 -->

# Authentication and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-test-docs.yml](.github/workflows/ci-test-docs.yml)
- [docs/docs/administration/assets/authentication-strategies.png](docs/docs/administration/assets/authentication-strategies.png)
- [docs/docs/administration/assets/login-message-configuration1.png](docs/docs/administration/assets/login-message-configuration1.png)
- [docs/docs/administration/assets/login-message-configuration2.jpeg](docs/docs/administration/assets/login-message-configuration2.jpeg)
- [docs/docs/administration/assets/login-message-illustration1.jpeg](docs/docs/administration/assets/login-message-illustration1.jpeg)
- [docs/docs/administration/assets/login-message-illustration2.png](docs/docs/administration/assets/login-message-illustration2.png)
- [docs/docs/administration/assets/platform_banner.png](docs/docs/administration/assets/platform_banner.png)
- [docs/docs/administration/assets/sso-oidc-configuration-example.png](docs/docs/administration/assets/sso-oidc-configuration-example.png)
- [docs/docs/administration/assets/sso-oidc-groups-example.png](docs/docs/administration/assets/sso-oidc-groups-example.png)
- [docs/docs/administration/authentication-via-ui.md](docs/docs/administration/authentication-via-ui.md)
- [docs/docs/administration/merging.md](docs/docs/administration/merging.md)
- [docs/docs/administration/policies.md](docs/docs/administration/policies.md)
- [docs/docs/administration/segregation.md](docs/docs/administration/segregation.md)
- [docs/docs/administration/users.md](docs/docs/administration/users.md)
- [docs/docs/deployment/configuration.md](docs/docs/deployment/configuration.md)
- [docs/docs/deployment/telemetry.md](docs/docs/deployment/telemetry.md)
- [docs/docs/usage/dashboards-share.md](docs/docs/usage/dashboards-share.md)
- [opencti-platform/opencti-graphql/config/default.json](opencti-platform/opencti-graphql/config/default.json)
- [opencti-platform/opencti-graphql/src/config/conf.js](opencti-platform/opencti-graphql/src/config/conf.js)
- [opencti-platform/opencti-graphql/src/database/raw-file-storage.ts](opencti-platform/opencti-graphql/src/database/raw-file-storage.ts)
- [opencti-platform/opencti-graphql/src/domain/xtm-auth.ts](opencti-platform/opencti-graphql/src/domain/xtm-auth.ts)
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js](opencti-platform/opencti-graphql/src/http/httpPlatform.js)
- [opencti-platform/opencti-graphql/src/manager/platformUsageMetricsManager.ts](opencti-platform/opencti-graphql/src/manager/platformUsageMetricsManager.ts)
- [opencti-platform/opencti-graphql/src/telemetry/platformHealthMetrics.ts](opencti-platform/opencti-graphql/src/telemetry/platformHealthMetrics.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-identity-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-identity-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/platformUsageMetricsManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/platformUsageMetricsManager-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/01-database/file-storage-used-size-test.ts](opencti-platform/opencti-graphql/tests/03-integration/01-database/file-storage-used-size-test.ts)

</details>



This document provides a high-level overview of the authentication mechanisms, authorization model, and security features implemented in OpenCTI. It covers how the platform identifies users, enforces access controls, manages sessions, and handles enterprise licensing.

For detailed technical implementation, see the following child pages:
- [Authentication System](#5.1) — Detailed strategies (Local, LDAP, OpenID, SAML, OAuth), Passport.js integration, database-driven `AuthenticationProvider` module, CyberArk secrets integration, XTM JWT auth, and platform crypto / multi-token HMAC.
- [Authorization and Access Control](#5.2) — Capability system, Role-Based Access Control (RBAC), user/group/organization hierarchy, marking definitions, organization restriction, effective confidence level, authorized members, dissemination/exclusion lists, user merge, and request access workflow.
- [Session Management](#5.3) — Session storage in Redis or in-memory, session lifecycle, cookie handling, session timeout via `TimeoutLock`, and `sessionStore` implementations.
- [Enterprise Edition and Licensing](#5.4) — Enterprise Edition license model, license verification, XTM Hub registration and client, feature gating, and EE-only features.

---

## Authentication System

OpenCTI utilizes `passport.js` as the foundation for authentication middleware integration, supporting multiple authentication strategies ranging from local database credentials to enterprise single sign-on (SSO) providers [opencti-platform/opencti-graphql/src/http/httpPlatform.js:4-4](). 

The platform supports local authentication (via hashed passwords using `bcryptjs`), LDAP directories, OpenID Connect (OIDC), SAML 2.1, and HTTP header/certificate-based authentications [docs/docs/administration/authentication-via-ui.md:13-23](). The configuration is managed dynamically through a database-driven `AuthenticationProvider` module rather than static environment files [opencti-platform/opencti-graphql/src/config/conf.js:46-46](). Additionally, API token generation utilizes a secure multi-token HMAC cryptographic verification scheme [opencti-platform/opencti-graphql/src/domain/xtm-auth.ts:1-12]().

For details, see [Authentication System](#5.1).

Sources:  
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js:4-4]()  
- [docs/docs/administration/authentication-via-ui.md:13-23]()  
- [opencti-platform/opencti-graphql/src/config/conf.js:46-46]()  
- [opencti-platform/opencti-graphql/src/domain/xtm-auth.ts:1-12]()

---

## Authorization and Access Control

Authorization in OpenCTI combines a capability-based system with Role-Based Access Control (RBAC) and strict data segregation [docs/docs/administration/users.md:1-5](). Permissions are structured around discrete capabilities (e.g., `KNOWLEDGE_KNUPDATE`, `SETTINGS_SETACCESSES`) assigned to roles and grouped within user-organization hierarchies [docs/docs/administration/users.md:13-20]().

Data segregation is enforced via marking definitions (such as TLP and PAP levels) and organization-level restrictions [docs/docs/administration/segregation.md:1-17](). The platform also calculates an effective confidence level per user to govern interaction with sensitive knowledge, while dissemination and exclusion lists control external data sharing.

For details, see [Authorization and Access Control](#5.2).

Sources:  
- [docs/docs/administration/users.md:1-20]()  
- [docs/docs/administration/segregation.md:1-17]()

---

## Session Management

User sessions are managed using `express-session` backed by either a Redis cluster or an in-memory session store [opencti-platform/opencti-graphql/config/default.json:96-107](). Session identifiers are securely signed using derived platform cryptographic keys [opencti-platform/opencti-graphql/src/database/session.js:14-17]().

The platform supports configurable session timeouts (`app:session_timeout`), absolute limits, and idle locking via the frontend `TimeoutLock` component [docs/docs/deployment/configuration.md:43-44](). Administrators can also forcibly terminate active sessions (`killUserSessions`) to enforce security policies immediately after credential modifications [opencti-platform/opencti-graphql/src/database/session.js:66-142]().

For details, see [Session Management](#5.3).

Sources:  
- [opencti-platform/opencti-graphql/config/default.json:96-107]()  
- [opencti-platform/opencti-graphql/src/database/session.js:14-142]()  
- [docs/docs/deployment/configuration.md:43-44]()

---

## Enterprise Edition and Licensing

The Enterprise Edition (EE) subsystem provides license verification, client registration with the XTM Hub, and UI feature gating [opencti-platform/opencti-graphql/config/default.json:6-6](). 

Licenses are verified cryptographically upon platform startup and periodically refreshed. Depending on the validity of the license, advanced automation, expanded access controls, and specialized connectors are enabled or hidden within the React frontend and GraphQL API middleware.

For details, see [Enterprise Edition and Licensing](#5.4).

Sources:  
- [opencti-platform/opencti-graphql/config/default.json:6-6]()

---

## Security Integrations and Background Tasks

Platform background tasks (managed by `taskManager.js`) execute under the permission context of the user who initiated them, ensuring that bulk actions, merges, and automated playbooks strictly respect RBAC and data marking constraints [opencti-platform/opencti-graphql/src/manager/taskManager.js:90-133](). 

Furthermore, OpenCTI integrates with enterprise secret management systems such as **CyberArk CCP** to dynamically fetch sensitive backend credentials, mitigating risks associated with plain-text configuration files.

Sources:  
- [opencti-platform/opencti-graphql/src/manager/taskManager.js:90-133]()

---

## Security Architecture Code Mapping

Title: "Authentication and Authorization Code Entity Architecture"
```mermaid
graph TD
    subgraph "HTTP & Routing Layer"
        HTTP["httpPlatform.js"] --> Passport["passport.authenticate()"]
    end

    subgraph "Strategy & Provider Domain"
        Passport --> AuthProv["authenticationProvider-domain.ts"]
        AuthProv --> UserDom["user-domain.js"]
    end

    subgraph "Authorization & Crypto Core"
        UserDom --> Access["access.ts (isUserHasCapability)"]
        UserDom --> Crypto["platformCrypto.ts (generateTokenHmac)"]
    end

    subgraph "Database & Storage"
        Crypto --> DB["Elasticsearch / OpenSearch Middleware"]
    end
```
Sources:  
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js:3-15]()  
- [opencti-platform/opencti-graphql/src/domain/user.js:1-126]()  
- [opencti-platform/opencti-graphql/src/utils/access.ts:1-123]()  

Title: "Session and State Management Code Entity Architecture"
```mermaid
graph LR
    subgraph "Session Layer"
        Req["Incoming Request"] --> SessMid["express-session Middleware"]
        SessMid --> Store["sessionStore-redis.js / sessionStore-memory.js"]
    end

    subgraph "Redis Infrastructure"
        Store --> RedisDB["Redis Cache & Stream Bus"]
    end

    subgraph "Frontend UI Components"
        Timeout["TimeoutLock.tsx"] -.->|Idle Monitoring| SessMid
    end
```
Sources:  
- [opencti-platform/opencti-graphql/src/database/session.js:1-142]()  
- [opencti-platform/opencti-graphql/src/database/sessionStore-redis.js:1-103]()  
- [opencti-platform/opencti-front/src/private/components/TimeoutLock.tsx:1-50]()

---

