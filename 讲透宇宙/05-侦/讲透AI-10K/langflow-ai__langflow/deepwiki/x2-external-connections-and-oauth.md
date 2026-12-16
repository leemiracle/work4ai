<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · extra page External Connections and OAuth · fetched 2026-11-19 -->

# External Connections and OAuth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/migration-validation.yml](.github/workflows/migration-validation.yml)
- [design/dedicated-integrations/decisions/desktop-oauth-ownership.md](design/dedicated-integrations/decisions/desktop-oauth-ownership.md)
- [scripts/ci/authz_endpoint_matrix.json](scripts/ci/authz_endpoint_matrix.json)
- [src/backend/base/langflow/api/v1/connections.py](src/backend/base/langflow/api/v1/connections.py)
- [src/backend/base/langflow/services/connection/oauth/broker.py](src/backend/base/langflow/services/connection/oauth/broker.py)
- [src/backend/base/langflow/services/connection/oauth/config.py](src/backend/base/langflow/services/connection/oauth/config.py)
- [src/backend/base/langflow/services/connection/oauth/providers.py](src/backend/base/langflow/services/connection/oauth/providers.py)
- [src/backend/base/langflow/services/connection/policy.py](src/backend/base/langflow/services/connection/policy.py)
- [src/backend/base/langflow/services/connection/service.py](src/backend/base/langflow/services/connection/service.py)
- [src/backend/tests/unit/alembic/test_migration_execution.py](src/backend/tests/unit/alembic/test_migration_execution.py)
- [src/backend/tests/unit/alembic/test_migration_revision_discovery.py](src/backend/tests/unit/alembic/test_migration_revision_discovery.py)
- [src/backend/tests/unit/api/v1/test_connection_action_policy.py](src/backend/tests/unit/api/v1/test_connection_action_policy.py)
- [src/backend/tests/unit/api/v1/test_connection_oauth.py](src/backend/tests/unit/api/v1/test_connection_oauth.py)
- [src/backend/tests/unit/api/v1/test_connection_registrations.py](src/backend/tests/unit/api/v1/test_connection_registrations.py)
- [src/backend/tests/unit/services/connection/test_oauth_providers.py](src/backend/tests/unit/services/connection/test_oauth_providers.py)
- [src/backend/tests/unit/services/connection/test_policy.py](src/backend/tests/unit/services/connection/test_policy.py)
- [src/backend/tests/unit/services/connection/test_refresh_skew.py](src/backend/tests/unit/services/connection/test_refresh_skew.py)
- [src/backend/tests/unit/services/triggers/test_listener_supervisor.py](src/backend/tests/unit/services/triggers/test_listener_supervisor.py)
- [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/__tests__/AddConnectionDialog.reauthorize.test.tsx](src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/__tests__/AddConnectionDialog.reauthorize.test.tsx)
- [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/__tests__/scopes.test.ts](src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/__tests__/scopes.test.ts)
- [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx](src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx)
- [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/helpers/scopes.ts](src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/helpers/scopes.ts)

</details>



## Purpose and Scope

This page describes Langflow’s external integration connections: the `/connections` API surface, operator-configured OAuth registrations, the OAuth broker’s consent setup, credential persistence and runtime resolution, token-refresh considerations, and the frontend connection-setup flow. The API is implemented in `connections.py`; OAuth configuration and broker logic live under `services/connection/oauth`; and the supplied frontend implementation is `AddConnectionDialog.tsx`. [src/backend/base/langflow/api/v1/connections.py:1-26]() [src/backend/base/langflow/services/connection/oauth/config.py:1-42]() [src/backend/base/langflow/services/connection/oauth/broker.py:1-25]() [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:1-53]()

Sources: `src/backend/base/langflow/api/v1/connections.py`, `src/backend/base/langflow/services/connection/oauth/config.py`, `src/backend/base/langflow/services/connection/oauth/broker.py`, `src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx`

---

## 1. Connections API and Routing Architecture

The API router is mounted with the `/connections` prefix and uses `_ConnectionRoute` as its route class. That route wrapper intercepts OAuth callback and browser-handoff requests: it first reads the query parameters for the handler, then clears the raw query string from the request scope before FastAPI continues processing the request. This is intended to keep consent parameters out of URLs rendered by dependency errors or access logs. [src/backend/base/langflow/api/v1/connections.py:47-64]()

### Rate limiting and access boundaries

The module defines separate rate-limit namespaces for connection operations, metadata reads, tests, health checks, OAuth start, callback, and browser handoff. The comments explain that metadata reads use a separate allowance because the Connections UI polls while consent is pending, and that OAuth start and callback traffic should not consume the ordinary CRUD budget. Authenticated routes are keyed per user; the unauthenticated OAuth handoff and callback are keyed per client IP. [src/backend/base/langflow/api/v1/connections.py:70-96]()

Instance-owned connections have an additional operator boundary: all users can see and use them, but only superusers may create them, and only superusers may change, reauthorize, or remove them. The module records write and delete as the instance-operator actions. [src/backend/base/langflow/api/v1/connections.py:66-69]()

OAuth start request and response models are defined in the API module. `OAuthStartRequest` forbids extra fields, requires a registration ID matching a restricted identifier pattern, and accepts a nonempty list of scopes. `OAuthStartResponse` returns an `authorization_url`. [src/backend/base/langflow/api/v1/connections.py:120-130]()

`OAuthRegistrationRead` is the credential-free representation exposed for connection selection. Its documented purpose is to give callers the registration ID and scope ceiling without exposing client IDs, secrets, private keys, or redirect URIs. [src/backend/base/langflow/api/v1/connections.py:132-148]()

**Diagram: OAuth route sanitization and API request boundary**

```mermaid
flowchart TD
    Client["Client request"] --> Route["connections.py: _ConnectionRoute"]
    Route --> OAuthPath{"OAuth callback or browser path?"}
    OAuthPath -->|"Yes"| ReadQuery["Read request.query_params"]
    ReadQuery --> ClearQuery["Clear request.scope query_string"]
    OAuthPath -->|"No"| Handler["FastAPI route handler"]
    ClearQuery --> Handler
```

Sources: `src/backend/base/langflow/api/v1/connections.py:47-64`

### API and service responsibilities

The API module imports `DatabaseConnectionResolverService`, connection policy helpers, connection models, rate-limit functions, OAuth broker functions, and OAuth configuration types. This places HTTP request validation and route handling at the API layer, while persistence, runtime credential resolution, OAuth exchanges, and policy enforcement are delegated to service modules. [src/backend/base/langflow/api/v1/connections.py:11-43]()

The connection service describes itself as database-backed persistence and runtime resolution. It uses `ConnectionRef`, `ConnectionResolutionRequest`, `ResolvedCredential`, and status types from LFX, and imports the OAuth broker, OAuth configuration, and database-locking helper. [src/backend/base/langflow/services/connection/service.py:1-44]()

Sources: `src/backend/base/langflow/api/v1/connections.py`, `src/backend/base/langflow/services/connection/service.py`

---

## 2. OAuth Configuration and Registration Model

`OAuthRegistration` is an immutable Pydantic model for operator-provided OAuth configuration. It supports `google`, `microsoft`, and `slack`; profiles `user` and `bot`; ownership values `customer` and `langflow`; deployment contexts `self_managed`, `hosted`, and `desktop`; and public or confidential clients. Registration values include client identifiers, optional secret material, redirect URI, scopes, tenant restrictions, and an optional Slack signing secret. [src/backend/base/langflow/services/connection/oauth/config.py:29-49]()

The model uses `SecretStr` for sensitive fields, rejects extra fields, and hides input values in validation errors. Its validator enforces registration-specific constraints before a registration is usable. [src/backend/base/langflow/services/connection/oauth/config.py:29-30]()

### Validation rules

| Concern | Configuration rule |
|---|---|
| Redirect URI | Must have a hostname, no embedded username or password, no query or fragment, and the exact callback path `/api/v1/connections/oauth/{provider}/callback`. The scheme must be HTTPS, except HTTP is permitted for loopback hosts. [src/backend/base/langflow/services/connection/oauth/config.py:51-69]() |
| Desktop context | Requires a public client and a loopback callback. [src/backend/base/langflow/services/connection/oauth/config.py:70-72]() |
| Self-managed ownership | Requires a customer-owned registration. [src/backend/base/langflow/services/connection/oauth/config.py:73-75]() |
| Public-client secrets | Public clients cannot include a private key or, except for the Google Desktop case, a client secret. [src/backend/base/langflow/services/connection/oauth/config.py:76-82]() |
| Confidential-client credentials | Requires exactly one of a client secret or private key. [src/backend/base/langflow/services/connection/oauth/config.py:83-85]() |
| Microsoft certificate authentication | A private key is restricted to Microsoft and requires a 64-character hexadecimal SHA-256 certificate thumbprint. [src/backend/base/langflow/services/connection/oauth/config.py:86-91]() |
| Bot profile | Restricted to confidential Slack clients. [src/backend/base/langflow/services/connection/oauth/config.py:92-94]() |
| Slack signing secret | A registration-level signing secret is accepted only for Slack. [src/backend/base/langflow/services/connection/oauth/config.py:95-101]() |
| Scopes | Each scope must be a nonempty individual name without whitespace or commas. [src/backend/base/langflow/services/connection/oauth/config.py:102-104]() |
| Tenant restrictions | Google tenant restrictions require `openid` and `email`; Microsoft requires a fixed tenant UUID and checks it against any allowed-tenant list. [src/backend/base/langflow/services/connection/oauth/config.py:105-119]() |

`OAuthRegistration.fingerprint()` hashes a JSON representation of configuration while excluding rotatable secrets and certificate/signing material. The method’s comment states that the fingerprint binds consent and existing grants to the provider, client, tenant, profile, redirect, and configured scope ceiling. [src/backend/base/langflow/services/connection/oauth/config.py:122-126]()

### Registration context and hosted configuration

The provider tests demonstrate that the default OAuth context is `self_managed`. They also exercise a hosted registration that is rejected while hosted OAuth is disabled and accepted when the setting is enabled. The tests check that registration secrets do not appear in the settings representation or JSON dump, and that environment access and logging redact OAuth credential fields. [src/backend/tests/unit/services/connection/test_oauth_providers.py:54-87]()

The configuration validator allows a narrowly scoped Google Desktop exception: a public Google Desktop registration may carry a client secret parameter for the token endpoint. The provider tests verify that it is not placed in the authorization URL and that PKCE remains in use. [src/backend/base/langflow/services/connection/oauth/config.py:76-82]() [src/backend/tests/unit/services/connection/test_oauth_providers.py:104-142]()

**Diagram: Registration validation from operator configuration to usable registration**

```mermaid
flowchart TD
    Input["Operator OAuth registration"] --> Model["OAuthRegistration"]
    Model --> Validate["validate_registration"]
    Validate --> Redirect["Validate callback URI"]
    Validate --> Client["Validate client type and credentials"]
    Validate --> Provider["Validate provider profile and tenant rules"]
    Validate --> Scopes["Validate scope entries"]
    Redirect --> Result["Validated registration"]
    Client --> Result
    Provider --> Result
    Scopes --> Result
    Validate -->|"Invalid configuration"| Error["OAuthError"]
```

Sources: `src/backend/base/langflow/services/connection/oauth/config.py:29-49`, `src/backend/base/langflow/services/connection/oauth/config.py:51-120`

Sources: `src/backend/base/langflow/services/connection/oauth/config.py`, `src/backend/tests/unit/services/connection/test_oauth_providers.py`

---

## 3. OAuth Broker and Token Lifecycle

The broker module implements one-time consent setup and OAuth exchanges that can run on multiple workers under database locks. Its `start(...)` function looks up the configured registration and checks that its provider matches the connection. It also verifies that the registration profile matches the connection’s executing identity and that the requested scope list is nonempty and within the registration’s configured scope ceiling. [src/backend/base/langflow/services/connection/oauth/broker.py:1-2] [src/backend/base/langflow/services/connection/oauth/broker.py:47-60]()

### Starting consent

`start(...)` creates random state, browser-binding, and PKCE verifier values. It loads or creates the `ConnectionOAuth` binding for the connection, records a new generation, the initiating user, registration ID and fingerprint, hashes of state and browser binding, an encrypted verifier, requested scopes, and an expiry ten minutes in the future. [src/backend/base/langflow/services/connection/oauth/broker.py:64-84]()

For Desktop OAuth, `start(...)` constructs a URL using the configured loopback callback origin and changes the path to the `/browser` handoff route. For non-Desktop contexts, it delegates authorization URL construction to `providers.authorization_url(...)`. [src/backend/base/langflow/services/connection/oauth/broker.py:85-98]()

### Desktop browser handoff

`bind_desktop_browser(...)` redeems a Desktop handoff once. It performs an atomic database update matching the state digest, handoff digest, and unexpired binding, replacing the handoff digest with a digest for a newly generated browser value. If no row matches, it raises an `OAuthError` indicating the handoff is invalid, expired, or already used. [src/backend/base/langflow/services/connection/oauth/broker.py:101-120]()

After consuming the handoff, the broker checks that the registration still exists, is Desktop-configured for the requested provider, and has the same fingerprint as the one stored when consent began. It also checks that the connection and initiating user remain available and that the user is active; then it checks write permission before decrypting the PKCE verifier and building the provider authorization URL. [src/backend/base/langflow/services/connection/oauth/broker.py:121-145]()

### Credential persistence and runtime resolution

The connection service serializes supplied credentials into a versioned JSON payload containing access token, optional refresh token, token type, and optional expiry. It encrypts that payload using `auth_utils.encrypt_api_key`; failures are raised as `ConnectionSecretError`. The corresponding decrypt helper decodes the encrypted payload and rejects empty or invalid data. [src/backend/base/langflow/services/connection/service.py:145-178]()

Runtime resolution uses `ConnectionResolutionRequest` and returns `ResolvedCredential` values. The service defines route families permitted to resolve explicitly shared connections, limits foreign share candidates, and treats pending or revoked connection statuses as credential-free. It also best-effort audits connection-resolution authorization denials without allowing audit failures to crash resolution. [src/backend/base/langflow/services/connection/service.py:74-90] [src/backend/base/langflow/services/connection/service.py:93-130]()

### Token refresh skew

The supplied test inventory includes `test_refresh_skew.py`, indicating dedicated coverage for refresh-skew behavior. The contents of that test and the implementation of the refresh decision are not included in the provided file excerpts, so this page does not assign a specific skew duration or describe the exact refresh threshold. [src/backend/tests/unit/services/connection/test_refresh_skew.py:1]()

**Diagram: Consent setup and Desktop handoff code path**

```mermaid
sequenceDiagram
    participant API as "connections.py"
    participant Broker as "oauth/broker.py: start"
    participant DB as "ConnectionOAuth"
    participant Browser as "Desktop browser handoff"
    participant Providers as "oauth/providers.py"

    API->>Broker: "start(session, row, user_id, registration_id, scopes)"
    Broker->>Broker: "Validate provider, identity, and scope ceiling"
    Broker->>DB: "Persist digests, encrypted verifier, fingerprint, and expiry"
    alt "Desktop registration"
        Broker-->>API: "Return configured loopback /browser URL"
        API->>Browser: "bind_desktop_browser(provider, state, handoff)"
        Browser->>DB: "Atomically consume handoff and rotate browser digest"
        Browser->>Providers: "Build authorization URL"
    else "Non-Desktop registration"
        Broker->>Providers: "Build authorization URL"
    end
```

Sources: `src/backend/base/langflow/services/connection/oauth/broker.py:47-98`, `src/backend/base/langflow/services/connection/oauth/broker.py:101-145`

Sources: `src/backend/base/langflow/services/connection/oauth/broker.py`, `src/backend/base/langflow/services/connection/service.py`, `src/backend/tests/unit/services/connection/test_refresh_skew.py`

---

## 4. Frontend Integration: ConnectionsPage and AddConnectionDialog

The supplied frontend implementation is `AddConnectionDialog.tsx`, located under the Connections page in Settings. The dialog receives provider data, whether the user can create instance-owned connections, optional existing connection data for reauthorization, and an optional deployment context. It uses connection query and mutation hooks for registrations, connection creation/deletion, OAuth start, and pending-connection polling. [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:16-38] [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:65-84] [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:112-128]()

### Dialog state and registration selection

The dialog starts at `details` for a new connection and `scopes` when reauthorizing an existing connection. Its state includes provider, connection name and display name, identity, ownership, selected scopes, registration ID, authorization state, polling baseline, and pending connection row. [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:62-63] [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:90-110]()

While open, it loads flow types with `useGetTypes({ enabled: open })` and queries OAuth registrations for the selected provider. It filters registration candidates by provider and by the selected identity’s `user` or `bot` profile. It resolves the selected registration using `resolveRegistrationId(...)` and marks the registration as missing when the query succeeded but no matching registration is available. [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:84-88] [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:127-154]()

Identity choices are derived from the selected provider’s capabilities. When creating a connection, an effect updates the selected identity if it is not among the provider’s available identities. Reauthorization skips that adjustment. [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:156-170]()

### Scope discovery and consent

The `scopes.ts` helpers derive scope requirements from provider capabilities and component templates. `scopeRequirements(...)` finds the relevant component by `component_ref`, locates a `connection_ref` template field, and uses capability-level scopes when present, otherwise falling back to the template’s required and conditional scopes. [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/helpers/scopes.ts:37-69] [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/helpers/scopes.ts:75-95]()

Scope selection respects the registration’s scope ceiling. The helper functions preserve the registration’s scope spelling for requests, include registration scopes used by OAuth itself, and distinguish scopes that are unavailable under the selected ceiling. Default scopes include component scopes and recognized identity/refresh scopes such as `openid`, `email`, `profile`, and `offline_access`. [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/helpers/scopes.ts:108-168]()

For reauthorization, the helper builds an option list from requestable scopes and previously granted scopes, tracks grants that fall outside the current registration ceiling, and selects existing grants by default. Its documentation notes that backend `oauth/start` compares requested scopes against the registration ceiling verbatim, even though scope coverage matching can normalize provider-specific spellings. [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/helpers/scopes.ts:170-196]()

The dialog defines a ten-minute consent timeout and opens a blank consent window directly from the user click so that popup blockers are less likely to block it. The pending-connection polling hook is enabled only while authorization is in a waiting or untracked state and a polling baseline exists. [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:55-60] [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:112-118]()

The component imports `openAuthorizationUrl` and `resolveRegistrationId` from the customization authorization module, and uses `usePendingConnectionPoll` and `hasConsentLanded` from the connections query layer. The supplied excerpt does not include the rest of the dialog implementation, so detailed descriptions of its later click handlers and completion rendering are not inferred here. [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:25-38]()

**Diagram: Frontend scope derivation and registration ceiling**

```mermaid
flowchart LR
    Provider["IntegrationProviderRead.capabilities"] --> Requirements["scopeRequirements"]
    Types["useGetTypes: APIDataType"] --> Component["findComponentByRef"]
    Component --> Requirements
    Requirements --> Scopes["uniqueScopes"]
    Scopes --> Ceiling["scopesForRegistration"]
    Registration["useOAuthRegistrationsQuery"] --> Ceiling
    Ceiling --> Dialog["AddConnectionDialog selected scopes"]
    Dialog --> Start["useStartOAuthMutation"]
```

Sources: `src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:16-38`, `src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:84-154`, `src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/helpers/scopes.ts:37-95`, `src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/helpers/scopes.ts:97-168`

### Reauthorization test coverage

The reauthorization tests model providers, OAuth registrations, connection rows, component connection-reference scopes, and the pending-connection poll. They cover consent scope behavior for both create and reauthorize modes, including displaying action names and risks, and set up mocked OAuth-start and connection mutations. [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/__tests__/AddConnectionDialog.reauthorize.test.tsx:18-48] [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/__tests__/AddConnectionDialog.reauthorize.test.tsx:65-156] [src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/__tests__/AddConnectionDialog.reauthorize.test.tsx:190-229]()

Sources: `src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx`, `src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/helpers/scopes.ts`, `src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/__tests__/AddConnectionDialog.reauthorize.test.tsx`

---

## 5. End-to-End OAuth and Resolution Bridge

This diagram connects the user-facing connection workflow to the implementation entities that configure OAuth, establish consent, persist connection credentials, and resolve credentials during execution. The API module owns the `/connections` router; the broker implements consent setup; `OAuthRegistration` validates operator configuration; and `DatabaseConnectionResolverService` is the API-imported service used for connection resolution. [src/backend/base/langflow/api/v1/connections.py:23-27] [src/backend/base/langflow/api/v1/connections.py:64] [src/backend/base/langflow/services/connection/oauth/config.py:29-42] [src/backend/base/langflow/services/connection/oauth/broker.py:47-98] [src/backend/base/langflow/services/connection/service.py:1-2]()

**Diagram: Natural-language connection workflow mapped to code entities**

```mermaid
flowchart TB
    subgraph Frontend["Frontend connection setup"]
        Dialog["AddConnectionDialog"]
        ScopeHelper["scopeRequirements"]
        StartMutation["useStartOAuthMutation"]
        PollHook["usePendingConnectionPoll"]
        Dialog --> ScopeHelper
        Dialog --> StartMutation
        Dialog --> PollHook
    end

    subgraph API["Connections HTTP API"]
        Router["connections.py: router"]
        RouteClass["_ConnectionRoute"]
        RequestModel["OAuthStartRequest"]
        Router --> RouteClass
        Router --> RequestModel
    end

    subgraph OAuth["OAuth configuration and consent"]
        Registration["OAuthRegistration"]
        BrokerStart["oauth/broker.py: start"]
        DesktopBind["bind_desktop_browser"]
        ProviderURL["providers.authorization_url"]
        Registration --> BrokerStart
        BrokerStart --> DesktopBind
        BrokerStart --> ProviderURL
    end

    subgraph Runtime["Credential storage and resolution"]
        ConnectionService["connection/service.py"]
        Payload["_credential_payload"]
        Encrypt["_encrypt_credential_payload"]
        Resolver["DatabaseConnectionResolverService"]
        ConnectionService --> Payload
        Payload --> Encrypt
        ConnectionService --> Resolver
    end

    StartMutation --> Router
    Router --> BrokerStart
    PollHook --> Router
    ProviderURL --> Dialog
    BrokerStart --> ConnectionService
```

Sources: `src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:16-38`, `src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/helpers/scopes.ts:75-95`, `src/backend/base/langflow/api/v1/connections.py:23-27`, `src/backend/base/langflow/api/v1/connections.py:47-64`, `src/backend/base/langflow/services/connection/oauth/config.py:29-42`, `src/backend/base/langflow/services/connection/oauth/broker.py:47-98`, `src/backend/base/langflow/services/connection/service.py:145-178`

**Diagram: Registration identity and scope contract across UI and broker**

```mermaid
flowchart LR
    Capabilities["IntegrationProviderRead.capabilities"] --> Identity["AddConnectionDialog identity"]
    Identity --> CandidateFilter["registrations provider/profile filter"]
    Registrations["OAuthRegistrationRead"] --> CandidateFilter
    Capabilities --> Requirements["scopeRequirements"]
    Types["APIDataType connection_ref template"] --> Requirements
    Requirements --> ScopeList["scopesForRegistration"]
    Registrations --> ScopeList
    ScopeList --> Request["OAuthStartRequest registration_id and scopes"]
    Request --> Broker["oauth/broker.py: start"]
    Broker --> Checks["provider, identity, and registration scope ceiling"]
```

Sources: `src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx:127-154`, `src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/helpers/scopes.ts:75-95`, `src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/helpers/scopes.ts:125-148`, `src/backend/base/langflow/api/v1/connections.py:120-124`, `src/backend/base/langflow/services/connection/oauth/broker.py:47-60`

Sources: `src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/components/AddConnectionDialog.tsx`, `src/frontend/src/pages/SettingsPage/pages/ConnectionsPage/helpers/scopes.ts`, `src/backend/base/langflow/api/v1/connections.py`, `src/backend/base/langflow/services/connection/oauth/config.py`, `src/backend/base/langflow/services/connection/oauth/broker.py`, `src/backend/base/langflow/services/connection/service.py`

---

