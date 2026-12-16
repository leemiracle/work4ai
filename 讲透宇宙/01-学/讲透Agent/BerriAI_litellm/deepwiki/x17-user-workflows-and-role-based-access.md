<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page User Workflows and Role-Based Access · fetched 2026-11-13 -->

# User Workflows and Role-Based Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/proxy/auth/route_checks.py](litellm/proxy/auth/route_checks.py)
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

This document details the role-based access control (RBAC), user workflows, UI filtering, UI settings endpoints, and underlying authentication flows within the LiteLLM proxy server and admin dashboard. It covers user role hierarchies (`LitellmUserRoles`), backend route authorization checks (`RouteChecks`, `_PROXY_ADMIN_VIEW_ONLY_BLOCKED_ROUTES`), UI capability evaluators, SSO identity federation (`ui_sso.py`), and configuration persistence via UI settings endpoints (`proxy_setting_endpoints.py`).

For core proxy authentication mechanisms, see [Authentication and Authorization](3.2). For team and organization-level API management, refer to [Team Management](3.5.2) and [User and Organization Management](3.5.3).

Sources: [ui/litellm-dashboard/src/utils/roles.ts:1-75](), [ui/litellm-dashboard/src/components/leftnav.tsx:1-80](), [litellm/proxy/auth/route_checks.py:27-68]()

## User Role Types and Normalization

The LiteLLM proxy and dashboard classify users into administrative, operational, and standard roles. These are defined in backend types (`LitellmUserRoles`) and mapped onto frontend role hierarchy checkers.

| Role Name | Internal Code / Enum | Description | Key Capabilities |
|-----------|----------------------|-------------|------------------|
| **App Owner** | `app_owner`, `demo_app_owner` | Highest-level system deployment owner | Full system, config, and credential access |
| **Admin** | `proxy_admin`, `app_admin` | Global proxy administrator | Manage all global models, users, teams, and settings |
| **Admin Viewer** | `proxy_admin_viewer` | Read-only global administrator | View all global resources and spend logs without write permissions |
| **Org Admin** | `org_admin` | Organization-scoped administrator | Manage members, teams, and usage within assigned organizations |
| **Internal User** | `internal_user` | Standard user account | Create personal virtual keys, test in playground, view personal usage |
| **Internal Viewer** | `internal_user_viewer` | Read-only internal user | View personal metrics without key generation or modification rights |
| **App User** | `app_user` | Scoped application user | Minimal interaction tier |

Role names retrieved from JWT tokens or session cookies are normalized via helper functions like `effectiveSessionRole` to map legacy strings to canonical UI labels.

Sources: [ui/litellm-dashboard/src/utils/roles.ts:6-42](), [litellm/proxy/_types.py:1-50]()

## Role Capability Matrix and Authorization Logic

Authorization decisions are delegated to capability resolver layers in the dashboard and enforced on the server via `RouteChecks` and view-only restriction sets.

```mermaid
graph TB
    subgraph "Code_Entity_Space"
        HasCap["hasCapability(role, capability, isOrgAdmin)"]
        RouteChecksCls["RouteChecks.should_call_route()"]
        BlockedRoutes["_PROXY_ADMIN_VIEW_ONLY_BLOCKED_ROUTES"]
    end

    subgraph "Role_Identifiers"
        ProxyAdmin["LitellmUserRoles.PROXY_ADMIN"]
        ViewOnlyAdmin["LitellmUserRoles.PROXY_ADMIN_VIEW_ONLY"]
        InternalUser["LitellmUserRoles.INTERNAL_USER"]
    end

    subgraph "System_Capabilities"
        ViewGlobalSpend["viewGlobalSpend"]
        ManageUsers["/user/new & /user/delete"]
    end

    ProxyAdmin -->|Grants| ViewGlobalSpend
    ProxyAdmin -->|Grants| ManageUsers
    ViewOnlyAdmin -->|BlocksWrites| BlockedRoutes
    InternalUser -->|DeniesAdminCaps| ViewGlobalSpend

    RouteChecksCls -.->|Inspects| BlockedRoutes
    HasCap -.->|Evaluates| ProxyAdmin

    classDef default fill:none,stroke:#333,stroke-width:1px;
```

**Role Capability and Route Authorization Bridge Diagram**

### Backend Enforcement Mechanics
- **View-Only Admin Restrictions**: The backend constant `_PROXY_ADMIN_VIEW_ONLY_BLOCKED_ROUTES` explicitly enumerates write endpoints (such as `/user/new`, `/team/new`, `/model/new`, and bulk operations) that raise authorization failures when called by `proxy_admin_viewer` roles [litellm/proxy/auth/route_checks.py:27-68]().
- **Route Authorization Check**: `RouteChecks.should_call_route()` intercepts management routes, checking both virtual key permissions and role boundaries before allowing downstream execution [litellm/proxy/auth/route_checks.py:112-136]().

Sources: [ui/litellm-dashboard/src/utils/capabilities.ts:1-35](), [litellm/proxy/auth/route_checks.py:27-68]()

## Authentication, Session Management, and SSO Flows

LiteLLM supports multi-provider Single Sign-On (Google, Microsoft Azure AD, Okta/Generic OIDC, and SAML) through `ui_sso.py`.

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant SSOEndpoint as "ui_sso.py:/sso/callback"
    participant UserTable as "UserRepository<br/>LiteLLM_UserTable"
    participant JWTHandler as "JWTHandler<br/>handle_jwt.py"

    Browser->>SSOEndpoint: "GET /sso/callback (Auth Code)"
    SSOEndpoint->>SSOEndpoint: "process_sso_jwt_access_token()"
    SSOEndpoint->>UserTable: "Upsert user record (email, role)"
    UserTable-->>SSOEndpoint: "User row object"
    SSOEndpoint->>JWTHandler: "encode_jwt(user_metadata)"
    JWTHandler-->>SSOEndpoint: "Signed JWT string"
    SSOEndpoint-->>Browser: "Redirect to /ui with token cookie"
```

**SSO Authentication Flow Bridge Diagram**

### Key Authentication Implementation Details
- **SSO Callback Handling**: `process_sso_jwt_access_token` parses provider tokens and maps claims into user records [litellm/proxy/management_endpoints/ui_sso.py:25-45]().
- **Role Syncing**: Group mappings configured via `RoleMappings` automatically map IdP security groups to LiteLLM internal roles during login [litellm/types/proxy/management_endpoints/ui_sso.py:65-85]().
- **API Security Enforcement**: Protected backend routes depend on `user_api_key_auth` to inspect and validate incoming bearer tokens or session cookies [litellm/proxy/auth/user_api_key_auth.py:1-50]().

Sources: [litellm/proxy/management_endpoints/ui_sso.py:1-186](), [litellm/proxy/auth/user_api_key_auth.py:1-40]()

## Role-Based Navigation System and UI Filtering

### Sidebar Navigation Architecture

The Next.js dashboard sidebar component (`ui/litellm-dashboard/src/components/leftnav.tsx`) filters navigation sections dynamically based on the current user's role and capability permissions.

| Menu Group | Items Included | Visibility & Access Control Rule |
|------------|----------------|----------------------------------|
| **AI GATEWAY** | Virtual Keys, Playground, Models + Endpoints, Agentic, Guardrails, MCP Servers | Virtual Keys open to all users; Playground requires `rolesWithWriteAccess`; Agentic workflows require capability checks (`viewWorkflowRuns`) [ui/litellm-dashboard/src/components/leftnav.tsx:117-195]() |
| **OBSERVABILITY** | Usage, Cost Optimization, Logs, Guardrails Monitor | Usage and Cost Optimization available to admins and internal users; Guardrails Monitor requires `viewGuardrailUsage` capability [ui/litellm-dashboard/src/components/leftnav.tsx:197-230]() |
| **ADMIN SETTINGS** | Users, Teams, Organizations, UI Settings, Caching | Restricted strictly to `all_admin_roles` or specific org-admin scope boundaries [ui/litellm-dashboard/src/components/leftnav.tsx:231-270]() |

Sources: [ui/litellm-dashboard/src/components/leftnav.tsx:1-275]()

## UI Settings Configuration Endpoints

Administrators configure feature availability and branding globally via the UI Settings interface (`UISettings.tsx`). Backend persistence and retrieval are handled by `/get/ui_settings` and `/update/ui_settings` inside `litellm/proxy/ui_crud_endpoints/proxy_setting_endpoints.py`.

```mermaid
graph TD
    subgraph "Code_Entity_Space: proxy_setting_endpoints.py"
        GetUISettings["update_ui_settings()"]
        UISettingsRepo["UISettingsRepository"]
        ConfigTable["LiteLLM_UISettings Table"]
    end

    subgraph "UI Component Space"
        UISettingsUI["UISettings.tsx"]
        ToggleFlags["disable_model_add_for_internal_users<br/>disable_agents_for_internal_users"]
    end

    UISettingsUI -->|POST /update/ui_settings| GetUISettings
    GetUISettings -->|Upserts JSON| UISettingsRepo
    UISettingsRepo -->|Persists| ConfigTable
    ConfigTable -.->|Loads Settings| GetUISettings
    GetUISettings -.->|Returns JSON| UISettingsUI

    classDef default fill:none,stroke:#333,stroke-width:1px;
```

**UI Settings Data Flow Bridge Diagram**

### Key Configuration Parameters
- `disable_model_add_for_internal_users`: Controls whether internal users can add new models to the proxy [litellm/proxy/ui_crud_endpoints/proxy_setting_endpoints.py:180-181]().
- `disable_agents_for_internal_users`: Restricts access to agent execution features [litellm/proxy/ui_crud_endpoints/proxy_setting_endpoints.py:185-186]().
- `enabled_ui_pages_internal_users`: List defining which sidebar pages are visible to standard internal accounts.

Sources: [litellm/proxy/ui_crud_endpoints/proxy_setting_endpoints.py:1-200](), [ui/litellm-dashboard/src/components/Settings/AdminSettings/UISettings/UISettings.tsx:48-120]()

## Role-Specific Workflows

### Internal User Workflow
1. **Authentication**: User signs in via enterprise SSO (`ui_sso.py`), acquiring a scoped JWT session cookie.
2. **Key Management**: Navigates to the **Virtual Keys** interface to mint and inspect personal development tokens.
3. **Playground Interaction**: Exercises permitted models in the chat playground (subject to `disable_model_add_for_internal_users` policies).
4. **Usage Visibility**: Views personal token usage and spend logs.

### Administrator Workflow
1. **Global Gateway Administration**: Manages global provider connections, endpoints, and load balancing rules via **Models + Endpoints**.
2. **Team Provisioning**: Creates teams, allocates multi-tenant budgets, and attaches fine-grained object permissions using team management handlers.
3. **Audit & Compliance**: Monitors spend logs, guardrail violations, and review queues using proxy admin privileges.

### Organization Administrator Workflow
1. **Scoped Supervision**: Filters teams and users tied to their assigned organization ID (`_resolve_org_filter_for_user_search`).
2. **Deleted Team Retrieval**: Accesses soft-deleted organizational resources via scoped permissions.

Sources: [litellm/proxy/management_endpoints/internal_user_endpoints.py:34-42](), [litellm/proxy/ui_crud_endpoints/proxy_setting_endpoints.py:40-60]()

---

