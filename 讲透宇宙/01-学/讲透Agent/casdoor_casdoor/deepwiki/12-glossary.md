<!-- source: DeepWiki mcp.deepwiki.com · repo casdoor/casdoor · page 12 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [authz/authz.go](authz/authz.go)
- [controllers/account.go](controllers/account.go)
- [controllers/auth.go](controllers/auth.go)
- [controllers/casbin_api.go](controllers/casbin_api.go)
- [controllers/enforcer.go](controllers/enforcer.go)
- [controllers/model.go](controllers/model.go)
- [controllers/permission.go](controllers/permission.go)
- [controllers/token.go](controllers/token.go)
- [controllers/types.go](controllers/types.go)
- [controllers/user.go](controllers/user.go)
- [controllers/verification.go](controllers/verification.go)
- [controllers/wellknown_oidc_discovery.go](controllers/wellknown_oidc_discovery.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [object/adapter_safe.go](object/adapter_safe.go)
- [object/check.go](object/check.go)
- [object/check_util.go](object/check_util.go)
- [object/enforcer.go](object/enforcer.go)
- [object/model.go](object/model.go)
- [object/permission.go](object/permission.go)
- [object/permission_enforcer.go](object/permission_enforcer.go)
- [object/provider.go](object/provider.go)
- [object/role.go](object/role.go)
- [object/token.go](object/token.go)
- [object/token_jwt.go](object/token_jwt.go)
- [object/token_oauth.go](object/token_oauth.go)
- [object/token_oauth_util.go](object/token_oauth_util.go)
- [object/token_standard_jwt.go](object/token_standard_jwt.go)
- [object/user.go](object/user.go)
- [object/user_util.go](object/user_util.go)
- [object/wellknown_oidc_discovery.go](object/wellknown_oidc_discovery.go)
- [routers/authz_filter.go](routers/authz_filter.go)
- [routers/auto_signin_filter.go](routers/auto_signin_filter.go)
- [routers/base.go](routers/base.go)
- [routers/cors_filter.go](routers/cors_filter.go)
- [routers/router.go](routers/router.go)
- [routers/static_filter.go](routers/static_filter.go)
- [routers/theme_filter.go](routers/theme_filter.go)
- [web/src/locales/de/data.json](web/src/locales/de/data.json)
- [web/src/locales/en/data.json](web/src/locales/en/data.json)
- [web/src/locales/es/data.json](web/src/locales/es/data.json)
- [web/src/locales/fr/data.json](web/src/locales/fr/data.json)
- [web/src/locales/ja/data.json](web/src/locales/ja/data.json)
- [web/src/locales/pt/data.json](web/src/locales/pt/data.json)
- [web/src/locales/tr/data.json](web/src/locales/tr/data.json)
- [web/src/locales/vi/data.json](web/src/locales/vi/data.json)
- [web/src/locales/zh/data.json](web/src/locales/zh/data.json)

</details>



This glossary provides technical definitions and code pointers for Casdoor-specific terminology, domain concepts, and architectural components. It is designed to assist onboarding engineers in navigating the codebase.

## Core Identity Entities

Casdoor follows a multi-tenant hierarchy where organizations own users and applications.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Organization** | The top-level tenant. It defines password policies, themes, and provides isolation for users and applications. | [object/organization.go:51-109]() |
| **User** | An identity belonging to an organization. Users store profile data, credentials, and social platform links. | [object/user.go:58-142]() |
| **Application** | A client that integrates with Casdoor. It defines allowed grant types, redirect URLs, and UI customization. | [web/src/locales/en/data.json:24-181]() |
| **Provider** | An external service integration (OAuth, SMS, Email, Storage, or Logging). | [web/src/locales/en/data.json:142-142]() |
| **Token** | Represents an active session or OAuth grant, containing access and refresh token hashes. | [object/token.go:26-49]() |

### Entity Relationship Diagram
This diagram maps the natural language hierarchy to the backend data structures.

"Natural Language Space to Code Entity Space: Identity Hierarchy"
```mermaid
graph TD
    subgraph "Code Entity Space (Backend Models)"
        Org["object.Organization"]
        App["object.Application"]
        Usr["object.User"]
        Tok["object.Token"]
    end

    Org -->|"owns"| Usr
    Org -->|"owns"| App
    App -->|"generates"| Tok
    Usr -->|"belongs to"| Org
    Tok -->|"references"| Usr
    Tok -->|"belongs to"| App
```
Sources: [object/organization.go:51-109](), [object/user.go:58-142](), [object/token.go:26-49]()

## Authentication & Session Concepts

### ManagedAccounts
A feature allowing a single Casdoor user to link multiple external identities (e.g., from different providers) to one account.
*   **ManagedAccount Struct**: Stores the provider name and the external user ID. [object/token_jwt.go:151-151]()
*   **User Mapping**: The `UserWithoutThirdIdp` struct (and the main `User` struct) includes a `ManagedAccounts` slice to track these links. [object/token_jwt.go:151-151]()

### Token Management
Casdoor handles JWTs and OAuth tokens through specialized structures.
*   **Claims**: The standard JWT payload which embeds the `User` object for "Fat Tokens". [object/token_jwt.go:28-40]()
*   **Token Hashing**: To protect tokens in the database, Casdoor stores a `sha256` hash of the Access/Refresh tokens in `AccessTokenHash` and `RefreshTokenHash`. [object/token.go:38-39]()
*   **getTokenHash**: The function responsible for generating the 64-character hex string hash using `sha256.Sum256`. [object/token.go:171-178]()

### Multi-Factor Authentication (MFA)
Casdoor supports several MFA methods, managed via organization settings.
*   **PreferredMfaType**: Stores the user's chosen MFA method (e.g., TOTP, SMS). [object/token_jwt.go:134-134]()
*   **RecoveryCodes**: A list of backup codes for account recovery if MFA is lost. [object/token_jwt.go:135-135]()

Sources: [object/token_jwt.go:28-151](), [object/token.go:38-178]()

## Authorization & Access Control

Casdoor utilizes **Casbin** for internal API protection and provides it as a service for applications.

### Internal Enforcers
*   **Global Enforcer**: The central `Enforcer` variable in the `authz` package is used for API-level permission checks. [authz/authz.go:27-27]()
*   **InitApi**: Initializes the global enforcer with a default set of permission rules for Casdoor's own RESTful API. [authz/authz.go:29-156]()
*   **IsAllowed**: The core function that determines if a subject (user) can perform an action on an object (API resource). [authz/authz.go:158-209]()

### API Routing & Filtering
The backend uses Beego for routing and custom filters for authorization.
*   **InitAPI**: Defines the RESTful namespace and route-to-controller mappings. [routers/router.go:32-117]()
*   **AuthzFilter**: A middleware-style filter that extracts the subject, object, and action from a request to perform an `IsAllowed` check. [routers/authz_filter.go:123-242]()

"Natural Language Space to Code Entity Space: Authorization & Routing"
```mermaid
graph LR
    subgraph "Natural Language"
        Request["Incoming HTTP Request"]
        AuthCheck["Permission Check"]
    end

    subgraph "Code Entity Space"
        Router["routers.InitAPI"]
        Filter["routers.AuthzFilter"]
        AuthzLogic["authz.IsAllowed"]
        Casbin["casbin.Enforcer"]
    end

    Request --> Router
    Router --> Filter
    Filter --> AuthzLogic
    AuthzLogic --> Casbin
    Casbin -->|decision| AuthCheck
```
Sources: [routers/router.go:32-117](), [authz/authz.go:27-209](), [routers/authz_filter.go:123-242]()

## MCP (Model Context Protocol) Integration
Casdoor includes support for MCP, allowing AI agents to interact with Casdoor as a tool server.
*   **MCP Server**: Represented by the `Server` object, defining endpoints and provider configurations. [object/server.go:24-46]()
*   **mcp.IsAllowed**: Special authorization logic for MCP requests, allowing specific paths like `tools/list` or `ping` by default. [authz/authz.go:159-165]()

Sources: [object/server.go:24-46](), [authz/authz.go:159-165]()

## Glossary of Technical Abbreviations

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **C14N10** | XML Canonicalization v1.0, used in SAML signatures. | [web/src/locales/en/data.json:70-71]() |
| **DPoP** | Demonstrating Proof-of-Possession at the Application Layer (RFC 9449). | [object/token.go:48-48]() |
| **PKCE** | Proof Key for Code Exchange, used to secure OAuth flows. Uses `codeChallenge` and `code_verifier`. | [object/token.go:44-44](), [controllers/auth.go:177-178]() |
| **Impersonation** | Allowing an admin to log in as another user for troubleshooting. | [routers/router.go:100-101]() |
| **SCIM** | System for Cross-domain Identity Management, supported for user provisioning. | [authz/authz.go:115-115]() |

Sources: [web/src/locales/en/data.json:70-71](), [object/token.go:44-48](), [controllers/auth.go:177-178](), [routers/router.go:100-101](), [authz/authz.go:115-115]()