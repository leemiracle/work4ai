<!-- source: DeepWiki mcp.deepwiki.com · repo coder/coder · extra page OAuth2 Provider · fetched 2026-11-13 -->

# OAuth2 Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/httpapi/queryparams.go](coderd/httpapi/queryparams.go)
- [coderd/httpapi/queryparams_test.go](coderd/httpapi/queryparams_test.go)
- [coderd/oauth2.go](coderd/oauth2.go)
- [coderd/oauth2_test.go](coderd/oauth2_test.go)
- [coderd/oauth2provider/authorize.go](coderd/oauth2provider/authorize.go)
- [coderd/oauth2provider/authorize_internal_test.go](coderd/oauth2provider/authorize_internal_test.go)
- [coderd/oauth2provider/authorize_test.go](coderd/oauth2provider/authorize_test.go)
- [coderd/oauth2provider/revoke.go](coderd/oauth2provider/revoke.go)
- [coderd/oauth2provider/tokens.go](coderd/oauth2provider/tokens.go)
- [coderd/oauth2provider/tokens_internal_test.go](coderd/oauth2provider/tokens_internal_test.go)
- [coderd/oauth2provider/tokens_test.go](coderd/oauth2provider/tokens_test.go)
- [codersdk/oauth2.go](codersdk/oauth2.go)

</details>



## Purpose and Scope

The `coderd/oauth2provider` package lets Coder act as an OAuth2 authorization server for registered applications. The server-facing flow includes authorization, token exchange and revocation; client management APIs expose application and secret operations, and dynamic client registration is represented in the application model. The available implementation excerpts show authorization-scope negotiation, token-scope validation, API routing, and SDK types. They do not show the full token, revocation, or dynamic registration handlers, so those parts are described only at the endpoint and data-model level. [coderd/oauth2.go:116-149](), [coderd/oauth2provider/authorize.go:149-167](), [coderd/oauth2provider/tokens.go:30-60](), [codersdk/oauth2.go:17-49]()

Sources: `coderd/oauth2.go:116-149`, `coderd/oauth2provider/authorize.go:149-167`, `coderd/oauth2provider/tokens.go:30-60`, `codersdk/oauth2.go:17-49`

---

## Core Components and Data Flow Overview

The OAuth2 implementation is split between `coderd`, which exposes HTTP handlers, and `coderd/oauth2provider`, which supplies application handlers and authorization/token logic. The management API routes delegate to package functions such as `ListApps`, `CreateApp`, and `CreateAppSecret`; the authorization GET handler delegates to `ShowAuthorizePage`. The SDK defines the application and endpoint response shapes and provides client methods for the management API. [coderd/oauth2.go:25-52](), [coderd/oauth2.go:75-101](), [coderd/oauth2.go:116-135](), [codersdk/oauth2.go:17-49](), [codersdk/oauth2.go:55-75]()

### Key HTTP Endpoints and Corresponding Handlers

| Endpoint | Role and code evidence |
|---|---|
| `GET /oauth2/authorize` | Authorization request that displays the authorization page; routed through `getOAuth2ProviderAppAuthorize` to `oauth2provider.ShowAuthorizePage`. [coderd/oauth2.go:116-135]() |
| `POST /oauth2/authorize` | Processes authorization consent; the API documentation describes the POST authorization request, while the handler implementation is outside the shown excerpt. [coderd/oauth2.go:137-149]() |
| `POST /oauth2/token` | Token endpoint is part of the provider surface. The shown token-package excerpt documents scope checks and conversion to API-key scopes, but does not include the endpoint handler or route. [coderd/oauth2provider/tokens.go:30-60](), [coderd/oauth2provider/tokens.go:96-160]() |
| `POST /oauth2/revoke` | Revocation endpoint is part of the provider surface. Its handler is `oauth2provider.RevokeToken`. [coderd/oauth2provider/revoke.go:70-71]() |
| Dynamic client registration | The SDK model marks applications as dynamically registered and exposes authorization, token, and revocation endpoint metadata. The registration handler implementation is not included in the shown file contents. [codersdk/oauth2.go:31-49]() |
| `/api/v2/oauth2-provider/apps` | Authenticated application-management endpoints include list, get, create, update, and delete operations. [coderd/oauth2.go:17-76]() |
| `/api/v2/oauth2-provider/apps/{app}/secrets` | Authenticated secret-management endpoints include list, create, and delete operations; the API documentation explicitly identifies public clients as unable to have secrets. [coderd/oauth2.go:79-114]() |

Sources: `coderd/oauth2.go:17-149`, `coderd/oauth2provider/revoke.go:70-71`, `coderd/oauth2provider/tokens.go:30-60`, `coderd/oauth2provider/tokens.go:96-160`, `codersdk/oauth2.go:31-49`

### Implementation Map: HTTP Routes to Provider Entities

This diagram maps the externally named OAuth2 operations to the route methods and package entities visible in the code. The token, revocation, and registration handler details are not present in the supplied excerpts. [coderd/oauth2.go:25-52](), [coderd/oauth2.go:116-149](), [codersdk/oauth2.go:37-49]()

```mermaid
flowchart LR
  AuthorizeGET["GET /oauth2/authorize"] --> getAuthorize["API.getOAuth2ProviderAppAuthorize"]
  getAuthorize --> ShowAuthorizePage["oauth2provider.ShowAuthorizePage"]
  AuthorizePOST["POST /oauth2/authorize"] --> postAuthorize["API authorization POST route"]
  TokenPOST["POST /oauth2/token"] --> TokenEndpoint["OAuth2 token endpoint"]
  RevokePOST["POST /oauth2/revoke"] --> RevokeToken["oauth2provider.RevokeToken"]
  RegisterPOST["Dynamic client registration"] --> RegistrationEndpoint["OAuth2 registration endpoint"]
  AppsRoute["/api/v2/oauth2-provider/apps"] --> AppsHandlers["oauth2provider.ListApps / CreateApp / UpdateApp / DeleteApp"]
  SecretsRoute["/api/v2/oauth2-provider/apps/{app}/secrets"] --> SecretHandlers["oauth2provider.GetAppSecrets / CreateAppSecret / DeleteAppSecret"]
  AppsHandlers --> AppModel["database.OAuth2ProviderApp"]
  SecretHandlers --> SecretModel["database.OAuth2ProviderAppSecret"]
```

Sources: `coderd/oauth2.go:25-52`, `coderd/oauth2.go:75-149`, `coderd/oauth2provider/revoke.go:70-71`, `codersdk/oauth2.go:17-49`

---

## OAuthApps Management and Data Models

### Application and Endpoint Models

`codersdk.OAuth2ProviderApp` represents an OAuth2 application in API responses. It includes an ID, name, ordered redirect URIs, a deprecated `callback_url` field, icon, scope, client type, and a `dynamically_registered` flag. The `Endpoints` object exposes authorization, token, and token-revocation endpoint strings; device authorization is optional. The SDK describes an empty scope as unrestricted, while a configured non-empty value containing no names grants nothing. [codersdk/oauth2.go:17-49]()

The management request types support ordered redirect URIs, with the first URI primary. `callback_url` remains a deprecated compatibility field. Creation accepts a scope string; update uses a pointer scope so omission can mean “leave unchanged,” while an empty string clears the allowlist. [codersdk/oauth2.go:92-105](), [codersdk/oauth2.go:122-139]()

The `database.OAuth2ProviderApp` type is used by authorization and token-scope code. The excerpts show its `Scope` and `ID` being used for authorization checks and logging, and its `ClientType` being distinguished between public and confidential clients in tests. The database model definition itself is not included in the supplied contents. [coderd/oauth2provider/authorize.go:160-167](), [coderd/oauth2provider/tokens.go:69-93](), [coderd/oauth2provider/tokens_internal_test.go:35-40]()

### Management API Delegation

The `coderd` API methods are thin delegators to `oauth2provider` handlers. They pass the database, access URL, auditor, and logger as needed. In particular, create/update/delete operations receive audit-related dependencies, while list/get and secret retrieval use their corresponding provider functions. [coderd/oauth2.go:25-114]()

The SDK’s `OAuth2ProviderApps`, `OAuth2ProviderApp`, `PostOAuth2ProviderApp`, `PutOAuth2ProviderApp`, and `DeleteOAuth2ProviderApp` methods call the `/api/v2/oauth2-provider/apps` routes and decode successful responses. [codersdk/oauth2.go:55-90](), [codersdk/oauth2.go:107-168]()

Sources: `codersdk/oauth2.go:17-49`, `codersdk/oauth2.go:92-168`, `coderd/oauth2.go:25-114`, `coderd/oauth2provider/authorize.go:160-167`, `coderd/oauth2provider/tokens.go:69-93`

### SDK and Management API: Code Entity Map

This diagram associates application-management concepts with the concrete SDK methods, API handler methods, and provider-package functions shown in the code. [codersdk/oauth2.go:55-168](), [coderd/oauth2.go:25-114]()

```mermaid
flowchart LR
  SDKList["Client.OAuth2ProviderApps"] --> AppsPath["GET /api/v2/oauth2-provider/apps"]
  SDKCreate["Client.PostOAuth2ProviderApp"] --> AppsPathPost["POST /api/v2/oauth2-provider/apps"]
  SDKUpdate["Client.PutOAuth2ProviderApp"] --> AppPathPut["PUT /api/v2/oauth2-provider/apps/{app}"]
  SDKDelete["Client.DeleteOAuth2ProviderApp"] --> AppPathDelete["DELETE /api/v2/oauth2-provider/apps/{app}"]
  AppsPath --> APIList["API.oAuth2ProviderApps"]
  AppsPathPost --> APICreate["API.postOAuth2ProviderApp"]
  AppPathPut --> APIUpdate["API.putOAuth2ProviderApp"]
  AppPathDelete --> APIDelete["API.deleteOAuth2ProviderApp"]
  APIList --> ListApps["oauth2provider.ListApps"]
  APICreate --> CreateApp["oauth2provider.CreateApp"]
  APIUpdate --> UpdateApp["oauth2provider.UpdateApp"]
  APIDelete --> DeleteApp["oauth2provider.DeleteApp"]
  AppModel["OAuth2ProviderApp"] --> SDKResponse["codersdk.OAuth2ProviderApp"]
```

Sources: `codersdk/oauth2.go:55-168`, `coderd/oauth2.go:25-76`

---

## Authorization Endpoint and Scope Negotiation

The authorization request supports `response_type=code`, a client ID, optional state, redirect URI, requested scopes, a PKCE challenge, and an optional RFC 8707 resource indicator. The API documentation specifies `S256` as the PKCE method and documents the authorization GET as returning an HTML page or redirecting with an OAuth2 error. [coderd/oauth2.go:116-149]()

The authorization package canonicalizes scope aliases, removes duplicates, filters retired scopes, and rejects unknown or unsupported scopes. `canonicalScopes` maps aliases such as `all` and `application_connect` to their canonical RBAC names. `requestedScopes` permits externally requestable scopes, ignores retired scopes when accompanied by supported scopes, and rejects requests that contain only retired scopes. [coderd/oauth2provider/authorize.go:51-84]()

`negotiateScope` determines the code’s granted scope. With no allowlist and no requested scope, it grants `coder:all`; with a request, it uses the request after validation. With a configured allowlist and no request, it uses the grantable entries in the allowlist. For explicit requests, the implementation checks permission coverage rather than requiring requested scope names to match allowlist entries exactly. [coderd/oauth2provider/authorize.go:149-167](), [coderd/oauth2provider/authorize_internal_test.go:103-167]()

The allowlist is interpreted against the external scope catalog. `grantableScopes` filters unsupported entries, canonicalizes aliases, and deduplicates the remaining values. `firstScopeBeyondCeiling` uses `rbac.FirstScopeNotCovered` to compare permissions conferred by scopes, allowing a composite scope such as `coder:workspaces.access` to cover a narrower permission such as `workspace:ssh`. [coderd/oauth2provider/authorize.go:95-147](), [coderd/rbac/scopes.go:154-171]()

The external catalog is intentionally curated: it includes selected low-level resource/action scopes and composite `coder:*` scopes, plus compatibility aliases. Internal-only scopes are not requestable through this catalog. [coderd/rbac/scopes_catalog.go:11-14](), [coderd/rbac/scopes_catalog.go:89-110](), [coderd/rbac/scopes_catalog.go:128-148]()

### Scope Negotiation Flow

```mermaid
flowchart TD
  Request["Authorization request scope"] --> Canonical["canonicalScopes"]
  Canonical --> Requested["requestedScopes"]
  Requested -->|Unknown or retired-only| InvalidScope["errUnknownScope"]
  Requested --> AllowlistCheck["negotiateScope"]
  AllowlistCheck --> NoAllowlist{"noScopeAllowlist"}
  NoAllowlist -->|No requested scopes| AllGrant["coder:all"]
  NoAllowlist -->|Requested scopes| RequestedGrant["Canonical requested scopes"]
  AllowlistCheck --> ConfiguredAllowlist{"Allowlist configured"}
  ConfiguredAllowlist -->|No request| Grantable["grantableScopes"]
  ConfiguredAllowlist -->|Explicit request| Coverage["firstScopeBeyondCeiling"]
  Coverage -->|Not covered| Reject["errScopeNotAllowed"]
  Coverage -->|Covered| RequestedGrant
  Grantable -->|No grantable entries| NoGrantable["errNoGrantableScope"]
  Grantable -->|Grantable entries| AllowlistGrant["Canonical allowlist grant"]
  AllGrant --> AuthorizationCode["Authorization code carries granted scope"]
  RequestedGrant --> AuthorizationCode
  AllowlistGrant --> AuthorizationCode
```

Sources: `coderd/oauth2provider/authorize.go:51-60`, `coderd/oauth2provider/authorize.go:62-84`, `coderd/oauth2provider/authorize.go:95-160`, `coderd/oauth2provider/authorize.go:160-167`

Sources: `coderd/oauth2provider/authorize.go:51-84`, `coderd/oauth2provider/authorize.go:95-167`

---

## Token Exchange and Revocation Endpoints

The shown token-package code focuses on enforcing the scope boundary when a grant is redeemed or an access token is minted:

- `checkScopeStillCovered` rechecks a code’s granted scope against the app’s current registered scope allowlist. This protects code redemption if the app’s allowlist was narrowed after authorization. The function’s comments explicitly distinguish this from refresh behavior: refresh does not perform this recheck, so a registration change does not interrupt an existing session. [coderd/oauth2provider/tokens.go:62-93]()
- `narrowAccessScope` ensures a token request can select a subset of the original grant but cannot widen it. If the request omits scope, the function uses the whole grant. [coderd/oauth2provider/tokens.go:96-138]()
- `scopeStringToAPIKeyScopes` converts the stored scope string to `database.APIKeyScopes`. It rejects empty or whitespace-only scope strings and any name not valid as an API-key scope, preventing an invalid or empty grant from turning into an unrestricted key. [coderd/oauth2provider/tokens.go:140-161]()

The token package defines shared validation errors for bad secrets, codes, tokens, failed PKCE verification, invalid resources, conflicting client credentials, and invalid or changed scopes. The shared client-authentication error messages explicitly warn against sending `client_secret` in the URL query string and detect conflicting credentials between the HTTP Authorization header and request body. The excerpt does not include the handlers that apply these checks or the token storage operations. [coderd/oauth2provider/tokens.go:30-60]()

The `POST /oauth2/revoke` endpoint is handled by `oauth2provider.RevokeToken`. This function extracts the revocation request, validates client credentials (for confidential clients), and then revokes either a refresh token or an API key. It handles various error conditions, including tokens not belonging to the client, invalid token formats, and non-revocable tokens, often returning `HTTP 200 OK` even for invalid tokens to avoid revealing token existence, as per RFC 7009. [coderd/oauth2provider/revoke.go:70-167]()

Sources: `coderd/oauth2provider/revoke.go:70-167`, `coderd/oauth2provider/tokens.go:30-60`, `coderd/oauth2provider/tokens.go:62-93`, `coderd/oauth2provider/tokens.go:96-161`

---

## MCP OAuth and Dynamic Client Registration

The application response model includes `DynamicallyRegistered`, indicating whether an app registered through Dynamic Client Registration rather than being created by an administrator. It also supplies OAuth endpoint metadata—authorization, token, and token-revocation URLs—because the SDK model notes that OAuth2 does not define a standard discovery location for these endpoints. Device authorization is optional. [codersdk/oauth2.go:31-49]()

The supplied source excerpts do not include the DCR handler or MCP OAuth client implementation. Consequently, they do not establish the DCR registration request fields, registration policy, MCP-specific handshake sequence, or persistence details. The application and endpoint fields provide the visible integration boundary: clients can learn whether registration was dynamic and obtain the authorization, token, and revocation endpoint values from the app representation. [codersdk/oauth2.go:31-49]()

Sources: `codersdk/oauth2.go:31-49`

---

## Mermaid Diagrams

### OAuth2 Authorization, Grant, and API-Key Scope Flow

The code entities in this diagram connect user authorization and scope policy to token scope validation. The token-minting endpoint’s complete handler is not present in the supplied excerpt; the diagram stops at the shown API-key-scope conversion boundary. [coderd/oauth2.go:116-149](), [coderd/oauth2provider/authorize.go:149-167](), [coderd/oauth2provider/tokens.go:62-161](), [coderd/rbac/scopes_catalog.go:128-148]()

```mermaid
flowchart LR
  Browser["OAuth2 client browser"] --> AuthorizeGET["GET /oauth2/authorize"]
  AuthorizeGET --> ShowPage["oauth2provider.ShowAuthorizePage"]
  Browser --> AuthorizePOST["POST /oauth2/authorize"]
  AuthorizePOST --> Negotiate["negotiateScope"]
  Negotiate --> Catalog["rbac.IsExternalScope"]
  Negotiate --> Coverage["rbac.FirstScopeNotCovered"]
  Negotiate --> Grant["Authorization code granted scope"]
  Grant --> RedeemCheck["checkScopeStillCovered"]
  RedeemCheck --> Narrow["narrowAccessScope"]
  Narrow --> Convert["scopeStringToAPIKeyScopes"]
  Convert --> KeyScopes["database.APIKeyScopes"]
  TokenRequest["POST /oauth2/token"] --> RedeemCheck
```

Sources: `coderd/oauth2.go:116-149`, `coderd/oauth2provider/authorize.go:149-167`, `coderd/oauth2provider/tokens.go:62-161`, `coderd/rbac/scopes_catalog.go:128-148`

### SDK, API, and OAuth2 Endpoint Metadata

This diagram maps the SDK’s application representation to the management routes and the OAuth endpoint metadata fields. It does not imply that the supplied excerpts include the DCR or MCP flow implementations. [codersdk/oauth2.go:17-49](), [codersdk/oauth2.go:55-75](), [coderd/oauth2.go:25-52]()

```mermaid
flowchart LR
  SDKApp["codersdk.OAuth2ProviderApp"] --> ClientType["ClientType"]
  SDKApp --> DynamicFlag["DynamicallyRegistered"]
  SDKApp --> EndpointMetadata["OAuth2AppEndpoints"]
  EndpointMetadata --> AuthorizationURL["Authorization"]
  EndpointMetadata --> TokenURL["Token"]
  EndpointMetadata --> RevokeURL["TokenRevoke"]
  EndpointMetadata --> DeviceURL["DeviceAuth optional"]
  SDKMethod["Client.OAuth2ProviderApps"] --> AppsRoute["GET /api/v2/oauth2-provider/apps"]
  AppsRoute --> APIMethod["API.oAuth2ProviderApps"]
  APIMethod --> ProviderMethod["oauth2provider.ListApps"]
```

Sources: `codersdk/oauth2.go:17-49`, `codersdk/oauth2.go:55-75`, `coderd/oauth2.go:25-27`

---

## References

- Authorization request API documentation and route delegation: [coderd/oauth2.go:116-149]()
- Application and secret management API delegation: [coderd/oauth2.go:25-114]()
- Scope negotiation, canonicalization, and permission coverage: [coderd/oauth2provider/authorize.go:51-167]()
- Token scope validation and API-key scope conversion: [coderd/oauth2provider/tokens.go:30-161]()
- Token revocation endpoint implementation: [coderd/oauth2provider/revoke.go:70-167]()
- External scope catalog and aliases: [coderd/rbac/scopes_catalog.go:11-14](), [coderd/rbac/scopes_catalog.go:89-148]()
- RBAC composite scope permissions: [coderd/rbac/scopes.go:127-171]()
- SDK application models and endpoint metadata: [codersdk/oauth2.go:17-49]()
- SDK application-management methods: [codersdk/oauth2.go:55-168]()

---

