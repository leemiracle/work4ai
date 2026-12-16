<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page SCIM and SSO Integration · fetched 2026-11-19 -->

# SCIM and SSO Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/proxy/management_endpoints/scim/scim_transformations.py](litellm/proxy/management_endpoints/scim/scim_transformations.py)
- [litellm/proxy/management_endpoints/scim/scim_v2.py](litellm/proxy/management_endpoints/scim/scim_v2.py)
- [litellm/proxy/management_endpoints/sso/saml_sso.py](litellm/proxy/management_endpoints/sso/saml_sso.py)
- [litellm/proxy/management_endpoints/types.py](litellm/proxy/management_endpoints/types.py)
- [litellm/proxy/management_endpoints/ui_sso.py](litellm/proxy/management_endpoints/ui_sso.py)
- [litellm/proxy/ui_crud_endpoints/proxy_setting_endpoints.py](litellm/proxy/ui_crud_endpoints/proxy_setting_endpoints.py)
- [litellm/repositories/user_repository.py](litellm/repositories/user_repository.py)
- [litellm/types/proxy/management_endpoints/internal_user_endpoints.py](litellm/types/proxy/management_endpoints/internal_user_endpoints.py)
- [litellm/types/proxy/management_endpoints/scim_v2.py](litellm/types/proxy/management_endpoints/scim_v2.py)
- [litellm/types/proxy/management_endpoints/team_endpoints.py](litellm/types/proxy/management_endpoints/team_endpoints.py)
- [litellm/types/proxy/management_endpoints/ui_sso.py](litellm/types/proxy/management_endpoints/ui_sso.py)
- [litellm/types/proxy/management_endpoints/user_requests.py](litellm/types/proxy/management_endpoints/user_requests.py)
- [tests/integration/authorization/test_sso_blank_identity.py](tests/integration/authorization/test_sso_blank_identity.py)
- [tests/integration/management/test_sso_sign_in.py](tests/integration/management/test_sso_sign_in.py)
- [tests/unit/proxy/management_endpoints/scim/test_scim_v2_endpoints.py](tests/unit/proxy/management_endpoints/scim/test_scim_v2_endpoints.py)
- [tests/unit/proxy/management_endpoints/test_internal_user_endpoints.py](tests/unit/proxy/management_endpoints/test_internal_user_endpoints.py)
- [tests/unit/proxy/management_endpoints/test_saml_sso.py](tests/unit/proxy/management_endpoints/test_saml_sso.py)
- [tests/unit/proxy/management_endpoints/test_team_default_params.py](tests/unit/proxy/management_endpoints/test_team_default_params.py)
- [tests/unit/proxy/management_endpoints/test_ui_sso.py](tests/unit/proxy/management_endpoints/test_ui_sso.py)
- [tests/unit/proxy/test_redis_auth_cache_flag.py](tests/unit/proxy/test_redis_auth_cache_flag.py)
- [tests/unit/proxy/ui_crud_endpoints/test_proxy_setting_endpoints.py](tests/unit/proxy/ui_crud_endpoints/test_proxy_setting_endpoints.py)
- [tests/unit/proxy/utils/prisma_and_spend/test_prisma_client_writes.py](tests/unit/proxy/utils/prisma_and_spend/test_prisma_client_writes.py)

</details>



## Purpose and Scope
This page documents the implementation and configuration of Single Sign-On (SSO) and System for Cross-domain Identity Management (SCIM) within the LiteLLM Proxy server (`litellm/proxy/proxy_server.py`) [litellm/proxy/management_endpoints/ui_sso.py:1-9](). These systems enable enterprise environments to manage user authentication, automated role assignment, team provisioning, and deprovisioning via external Identity Providers (IdPs) such as Google, Microsoft Entra ID, Okta, and SCIM-compliant identity directories.

---

## 1. Overview and Core Components

LiteLLM provides a robust SSO framework supporting OpenID Connect (OIDC) and OAuth2 flows. The architecture bridges external identity attributes (groups, roles, and organizational units) into LiteLLM's internal multi-tenant permission model (`LitellmUserRoles`) [litellm/proxy/management_endpoints/types.py:12-20]().

### Key Architectural Components
- **SSO Handlers**: Specialized authentication and callback processing classes such as `GoogleSSOHandler` and `MicrosoftSSOHandler` defined in `litellm/proxy/management_endpoints/ui_sso.py` [litellm/proxy/management_endpoints/ui_sso.py:115-117]().
- **JWT Management**: Handled by `JWTHandler` to issue, encode, and verify secure bearer tokens for the Admin UI and programmatic API authentication [litellm/proxy/auth/handle_jwt.py:95-95]().
- **Role Mapping Engine**: Translation logic mapping IdP group claims to internal roles (`LitellmUserRoles`) [litellm/types/proxy/management_endpoints/ui_sso.py:73-93]().
- **SCIM v2 Endpoints**: Enterprise REST endpoints for automated identity lifecycle management [litellm/proxy/management_endpoints/scim/scim_v2.py:1-5]().
- **SSO Configuration Repository**: Persistence layer managing SSO settings in the database via `SSOConfigRepository` [litellm/repositories/table_repositories.py:154-154]().

Sources:
- `litellm/proxy/management_endpoints/ui_sso.py:115-117` [litellm/proxy/management_endpoints/ui_sso.py:115-117]()
- `litellm/proxy/auth/handle_jwt.py:95-95` [litellm/proxy/auth/handle_jwt.py:95-95]()
- `litellm/types/proxy/management_endpoints/ui_sso.py:73-93` [litellm/types/proxy/management_endpoints/ui_sso.py:73-93]()
- `litellm/proxy/management_endpoints/scim/scim_v2.py:1-5` [litellm/proxy/management_endpoints/scim/scim_v2.py:1-5]()
- `litellm/repositories/table_repositories.py:154-154` [litellm/repositories/table_repositories.py:154-154]()

---

## 2. SSO Implementation and Data Flow

The SSO process executes an OIDC Authorization Code Flow, augmented with automatic user record creation and team provisioning in LiteLLM's database tables.

### Diagram: SSO Code Entity Architecture Flow

```mermaid
sequenceDiagram
    participant User as "EndUser"
    participant UI as "NextJS_AdminUI"
    participant Proxy as "litellm_proxy_server"
    participant SSOHandler as "ui_sso.py:SSOAuthenticationHandler"
    participant JWT as "handle_jwt.py:JWTHandler"
    participant DB as "PrismaClient"

    User->>UI: "ClickLoginWithSSO"
    UI->>Proxy: "GET /sso/key/generate"
    Proxy->>SSOHandler: "initialize_sso_flow()"
    SSOHandler->>User: "RedirectToIdPAuth"
    User->>Proxy: "GET /sso/callback"
    Proxy->>SSOHandler: "authenticate_user()"
    SSOHandler->>JWT: "JWTHandler.encode_jwt()"
    JWT-->>Proxy: "SignedAccessToken"
    Proxy->>DB: "prisma.models.LiteLLM_UserTable.upsert()"
    DB-->>Proxy: "UserRecord"
    Proxy-->>User: "RedirectToUIWithCookie"
```

Sources:
- `litellm/proxy/management_endpoints/ui_sso.py:4-8` [litellm/proxy/management_endpoints/ui_sso.py:4-8]()
- `litellm/proxy/auth/handle_jwt.py:95-95` [litellm/proxy/auth/handle_jwt.py:95-95]()

---

## 3. Provider Configuration and Environment Mapping

LiteLLM supports dynamic configuration resolution via database repositories and environment variables, handled by `SSOConfig` [litellm/types/proxy/management_endpoints/ui_sso.py:109-185]().

### Supported Provider Variables

| Provider | Client ID Variable | Client Secret Variable | Additional Environment Configuration |
| :--- | :--- | :--- | :--- |
| **Google** | `GOOGLE_CLIENT_ID` | `GOOGLE_CLIENT_SECRET` | - |
| **Microsoft** | `MICROSOFT_CLIENT_ID` | `MICROSOFT_CLIENT_SECRET` | `MICROSOFT_TENANT` |
| **Okta/Generic OIDC** | `GENERIC_CLIENT_ID` | `GENERIC_CLIENT_SECRET` | `GENERIC_AUTHORIZATION_ENDPOINT`, `GENERIC_TOKEN_ENDPOINT` |
| **SAML** | - | - | `SAML_IDP_METADATA_URL`, `SAML_IDP_METADATA_XML` |

Sources:
- `litellm/types/proxy/management_endpoints/ui_sso.py:109-185` [litellm/types/proxy/management_endpoints/ui_sso.py:109-185]()
- `tests/unit/proxy/management_endpoints/test_ui_sso.py:121-128` [tests/unit/proxy/management_endpoints/test_ui_sso.py:121-128]()

---

## 4. Role and Team Mapping Engine

LiteLLM translates external IdP group claims into internal permission roles via role-mapping utilities [litellm/proxy/management_endpoints/types.py:71-92]().

### Internal Role Hierarchy (`LitellmUserRoles`)
1. `proxy_admin`: Full administrative control over keys, users, models, and global spend limits.
2. `proxy_admin_viewer`: Read-only administrative access across all organizational logs and spend stats.
3. `internal_user`: Standard user capable of generating keys and managing personal quotas.
4. `internal_user_viewer`: Read-only access to personal usage and keys.

### Diagram: Role Mapping Code Entities

```mermaid
classDiagram
    class SSOAuthenticationHandler {
        +authenticate_user()
        +process_sso_jwt_access_token()
    }
    class MicrosoftSSOHandler {
        +openid_from_response()
        +get_microsoft_callback_response()
    }
    class RoleMappingEngine {
        +get_litellm_user_role()
        +highest_privilege_role()
    }
    class LitellmUserRoles {
        <<enumeration>>
        PROXY_ADMIN
        PROXY_ADMIN_VIEWER
        INTERNAL_USER
        INTERNAL_USER_VIEW_ONLY
    }

    SSOAuthenticationHandler <|-- MicrosoftSSOHandler : "inherits"
    SSOAuthenticationHandler --> RoleMappingEngine : "delegates"
    RoleMappingEngine --> LitellmUserRoles : "assigns"
```

Sources:
- `litellm/proxy/management_endpoints/ui_sso.py:34-34` [litellm/proxy/management_endpoints/ui_sso.py:34-34]()
- `litellm/proxy/management_endpoints/types.py:15-20` [litellm/proxy/management_endpoints/types.py:15-20]()
- `litellm/proxy/management_endpoints/types.py:71-92` [litellm/proxy/management_endpoints/types.py:71-92]()

---

## 5. CLI Authentication

Developers can authenticate programmatic sessions using the `litellm login` command, which interfaces with proxy CLI SSO endpoints via session caching (`CLI_SSO_SESSION_CACHE_KEY_PREFIX`) [litellm/constants.py:56-56]().

### CLI Authentication Lifecycle
1. The user executes `litellm login`.
2. The CLI initiates the flow via proxy startup endpoints.
3. The CLI launches a local browser directed to the proxy authentication endpoint.
4. Upon successful IdP validation, tokens are issued and securely stored locally.

Sources:
- `litellm/constants.py:56-57` [litellm/constants.py:56-57]()
- `litellm/proxy/management_endpoints/ui_sso.py:4-9` [litellm/proxy/management_endpoints/ui_sso.py:4-9]()

---

## 6. SCIM v2 User Provisioning

LiteLLM implements SCIM v2 protocol endpoints (`litellm/proxy/management_endpoints/scim/scim_v2.py`) to support automated user lifecycle management from identity providers [litellm/proxy/management_endpoints/scim/scim_v2.py:1-5]().

### Provisioning Data Flow
SCIM resource mutations are processed through transformation modules (`ScimTransformations`) and mapped directly to persistence models (`LiteLLM_UserTable` and `LiteLLM_TeamTable`) [litellm/proxy/management_endpoints/scim/scim_transformations.py:19-90]().

### Diagram: SCIM Provisioning Code Entities

```mermaid
graph TD
    subgraph ScimEndpoints["scim_v2.py"]
        U_EP["create_user(/scim/v2/Users)"]
        G_EP["create_group(/scim/v2/Groups)"]
    end

    subgraph TransformationLayer["scim_transformations.py"]
        TR["ScimTransformations"]
    end

    subgraph DatabaseModels["schema.prisma"]
        UT["LiteLLM_UserTable"]
        TT["LiteLLM_TeamTable"]
    end

    U_EP --> TR
    G_EP --> TR
    TR --> UT
    TR --> TT
```

### Implementation Details
- **User Creation**: `create_user` handles incoming `POST /scim/v2/Users` requests [litellm/proxy/management_endpoints/scim/scim_v2.py:1-5]().
- **Transformation**: `ScimTransformations.transform_litellm_user_to_scim_user` serializes internal database representations into standard SCIM JSON schemas [litellm/proxy/management_endpoints/scim/scim_transformations.py:26-90]().

Sources:
- `litellm/proxy/management_endpoints/scim/scim_v2.py:1-5` [litellm/proxy/management_endpoints/scim/scim_v2.py:1-5]()
- `litellm/proxy/management_endpoints/scim/scim_transformations.py:26-90` [litellm/proxy/management_endpoints/scim/scim_transformations.py:26-90]()

---

## 7. UI SSO Management System

The Admin UI enables live configuration of SSO providers and role mapping rules through endpoints defined in `proxy_setting_endpoints.py` [litellm/proxy/ui_crud_endpoints/proxy_setting_endpoints.py:34-38]().

### Management Features
- **Provider Settings CRUD**: Settings are resolved via `resolve_sso_config` and persisted into the database store (`SSOConfigRepository`) [litellm/proxy/ui_crud_endpoints/proxy_setting_endpoints.py:34-38]().
- **Role Mapping Configuration**: Matrix configuration links IdP groups to `LitellmUserRoles`.

Sources:
- `litellm/proxy/ui_crud_endpoints/proxy_setting_endpoints.py:34-38` [litellm/proxy/ui_crud_endpoints/proxy_setting_endpoints.py:34-38]()
- `litellm/repositories/table_repositories.py:154-154` [litellm/repositories/table_repositories.py:154-154]()

---

