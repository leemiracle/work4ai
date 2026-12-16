<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page User and Organization Management · fetched 2026-11-13 -->

# User and Organization Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/integrations/otel/model/spans.py](litellm/integrations/otel/model/spans.py)
- [litellm/proxy/auth/auth_checks.py](litellm/proxy/auth/auth_checks.py)
- [litellm/proxy/auth/handle_jwt.py](litellm/proxy/auth/handle_jwt.py)
- [litellm/proxy/auth/user_api_key_auth.py](litellm/proxy/auth/user_api_key_auth.py)
- [litellm/proxy/common_utils/http_parsing_utils.py](litellm/proxy/common_utils/http_parsing_utils.py)
- [litellm/proxy/hooks/proxy_track_cost_callback.py](litellm/proxy/hooks/proxy_track_cost_callback.py)
- [litellm/proxy/management_endpoints/customer_endpoints.py](litellm/proxy/management_endpoints/customer_endpoints.py)
- [litellm/proxy/management_endpoints/internal_user_endpoints.py](litellm/proxy/management_endpoints/internal_user_endpoints.py)
- [litellm/proxy/management_endpoints/key_management_endpoints.py](litellm/proxy/management_endpoints/key_management_endpoints.py)
- [litellm/proxy/management_endpoints/organization_endpoints.py](litellm/proxy/management_endpoints/organization_endpoints.py)
- [litellm/proxy/management_endpoints/team_endpoints.py](litellm/proxy/management_endpoints/team_endpoints.py)
- [litellm/proxy/spend_tracking/spend_log_api_key_scope.py](litellm/proxy/spend_tracking/spend_log_api_key_scope.py)
- [litellm/proxy/spend_tracking/spend_management_endpoints.py](litellm/proxy/spend_tracking/spend_management_endpoints.py)
- [litellm/proxy/spend_tracking/spend_tracking_utils.py](litellm/proxy/spend_tracking/spend_tracking_utils.py)
- [litellm/types/proxy/auth/user_api_key_auth.py](litellm/types/proxy/auth/user_api_key_auth.py)
- [tests/integration/providers/test_vertex_passthrough_wire.py](tests/integration/providers/test_vertex_passthrough_wire.py)
- [tests/integration/spend/test_fail_closed_team_member_budget.py](tests/integration/spend/test_fail_closed_team_member_budget.py)
- [tests/unit/proxy/auth/test_auth_checks_object_access_and_lookup.py](tests/unit/proxy/auth/test_auth_checks_object_access_and_lookup.py)
- [tests/unit/proxy/auth/test_custom_auth_end_user_budget.py](tests/unit/proxy/auth/test_custom_auth_end_user_budget.py)
- [tests/unit/proxy/auth/test_user_api_key_auth.py](tests/unit/proxy/auth/test_user_api_key_auth.py)
- [tests/unit/proxy/auth/test_user_api_key_auth_request_flow.py](tests/unit/proxy/auth/test_user_api_key_auth_request_flow.py)
- [tests/unit/proxy/common_utils/test_http_parsing_utils.py](tests/unit/proxy/common_utils/test_http_parsing_utils.py)
- [tests/unit/proxy/hooks/test_proxy_track_cost_callback.py](tests/unit/proxy/hooks/test_proxy_track_cost_callback.py)
- [tests/unit/proxy/management_endpoints/test_customer_endpoints.py](tests/unit/proxy/management_endpoints/test_customer_endpoints.py)
- [tests/unit/proxy/management_endpoints/test_key_management_endpoints.py](tests/unit/proxy/management_endpoints/test_key_management_endpoints.py)
- [tests/unit/proxy/management_endpoints/test_organization_endpoints.py](tests/unit/proxy/management_endpoints/test_organization_endpoints.py)
- [tests/unit/proxy/management_endpoints/test_team_endpoints.py](tests/unit/proxy/management_endpoints/test_team_endpoints.py)
- [tests/unit/proxy/pass_through_endpoints/test_llm_passthrough_endpoints.py](tests/unit/proxy/pass_through_endpoints/test_llm_passthrough_endpoints.py)
- [tests/unit/proxy/pass_through_endpoints/test_vertex_passthrough_load_balancing.py](tests/unit/proxy/pass_through_endpoints/test_vertex_passthrough_load_balancing.py)
- [tests/unit/proxy/proxy_server/test_proxy_config.py](tests/unit/proxy/proxy_server/test_proxy_config.py)
- [tests/unit/proxy/spend_tracking/test_budget_reservation.py](tests/unit/proxy/spend_tracking/test_budget_reservation.py)
- [tests/unit/proxy/spend_tracking/test_spend_management_endpoints.py](tests/unit/proxy/spend_tracking/test_spend_management_endpoints.py)
- [tests/unit/proxy/spend_tracking/test_spend_query_optimization.py](tests/unit/proxy/spend_tracking/test_spend_query_optimization.py)
- [tests/unit/proxy/spend_tracking/test_spend_tracking_utils.py](tests/unit/proxy/spend_tracking/test_spend_tracking_utils.py)
- [tests/unit/proxy/test_proxy_server_endpoints_and_startup.py](tests/unit/proxy/test_proxy_server_endpoints_and_startup.py)
- [tests/unit/proxy/utils/proxy_logging/test_post_call_failure_hook.py](tests/unit/proxy/utils/proxy_logging/test_post_call_failure_hook.py)
- [tests/unit/proxy/vector_store_endpoints/test_vector_store_tenant_guard.py](tests/unit/proxy/vector_store_endpoints/test_vector_store_tenant_guard.py)

</details>



## Purpose and Scope

This page documents user creation, organization management, hierarchical permissions, and multi-tenant architecture in the LiteLLM proxy, including customer/end-user management endpoints. Users represent internal members with assigned roles, whereas organizations provide a multi-tenant scoping mechanism for teams, users, budgets, and object permissions.

For related team-level operations, see **3.5.2 Team Management**. For API key generation tied to user scopes, see **3.5.1 API Key Management**. For database storage models, see **3.5.4 Database Schema and Models**.

Sources: [litellm/proxy/management_endpoints/internal_user_endpoints.py:1-13](), [litellm/proxy/management_endpoints/organization_endpoints.py:1-12]()

---

## User Roles and Permission Model

LiteLLM Proxy enforces Role-Based Access Control (RBAC) via the `LitellmUserRoles` enum, evaluated during authentication checks in `user_api_key_auth` [litellm/proxy/auth/user_api_key_auth.py:34-56]().

### User Role Hierarchy

Title: "User Role Hierarchy"
```mermaid
graph TB
    subgraph "AdminSpace["Admin Space"]"
        PROXY_ADMIN["LitellmUserRoles.PROXY_ADMIN"] --> PROXY_ADMIN_VIEWER["LitellmUserRoles.PROXY_ADMIN_VIEW_ONLY"]
        PROXY_ADMIN_VIEWER --> ORG_ADMIN["LitellmUserRoles.ORG_ADMIN"]
    end
    
    subgraph "InternalUserSpace["Internal User Space"]"
        ORG_ADMIN --> INTERNAL_USER["LitellmUserRoles.INTERNAL_USER"]
        INTERNAL_USER --> INTERNAL_USER_VIEWER["LitellmUserRoles.INTERNAL_USER_VIEW_ONLY"]
    end
    
    subgraph "ServiceSpace["Service Space"]"
        INTERNAL_USER_VIEWER --> TEAM["LitellmUserRoles.TEAM"]
        TEAM --> CUSTOMER["LitellmUserRoles.CUSTOMER"]
    end
```
Sources: [litellm/proxy/auth/user_api_key_auth.py:34-56]()

### Role Definitions and Privileges

| Role Name | Enum Symbol (`LitellmUserRoles`) | Scope & Capabilities |
| :--- | :--- | :--- |
| **Proxy Admin** | `PROXY_ADMIN` | Full administrative access across the entire platform. |
| **Proxy Admin Viewer** | `PROXY_ADMIN_VIEW_ONLY` | Read-only access to all keys, logs, and spend analytics. |
| **Organization Admin** | `ORG_ADMIN` | Administrative privileges scoped to specific organizations via membership repositories. |
| **Internal User** | `INTERNAL_USER` | Can create/delete personal API keys and view self-spend. |
| **Internal User Viewer** | `INTERNAL_USER_VIEW_ONLY` | Read-only access to personal keys and metrics. |

Sources: [litellm/proxy/auth/user_api_key_auth.py:34-56]()

---

## User Management

Internal users are managed via FastAPI endpoints defined in `internal_user_endpoints.py` and persisted via `UserRepository` interacting with `LiteLLM_UserTable`.

### User Management Request Flow

Title: "User Management Request Flow"
```mermaid
graph TD
    subgraph "CodeEntitySpace["Code Entity Space"]"
        API_NEW["new_user"] --> FN_NEW["UserRepository.table.create"]
        API_UPD["user_update"] --> FN_UPD["UserRepository.table.update"]
        API_LST["get_users"] --> FN_LST["UserRepository.table.find_many"]
    end

    subgraph "RepositoryStorageSpace["Repository and Database Storage"]"
        FN_NEW --> REPO["UserRepository"]
        FN_UPD --> REPO
        FN_LST --> REPO
        REPO --> DB["PrismaClient.litellm_usertable"]
    end
```
Sources: [litellm/proxy/management_endpoints/internal_user_endpoints.py:1-174]()

* **Parameter Defaults:** Unconfigured fields on new users inherit values from default user generators.
* **Duplicate Prevention:** Unique email addresses and user IDs are validated at the repository level.
* **Password Encryption:** Credentials are hashed securely prior to database write operations via `hash_password` [litellm/proxy/management_endpoints/internal_user_endpoints.py:94-94]().

Sources: [litellm/proxy/management_endpoints/internal_user_endpoints.py:1-174]()

---

## Organization Management

Organizations provide multi-tenant containment layers above teams, grouping entities with shared budgets and object permissions (such as vector stores and MCP servers). All `/organization/*` endpoints require a valid enterprise license via `_enterprise_license_required` [litellm/proxy/management_endpoints/organization_endpoints.py:104-119]().

### Organization Endpoints & Data Flow

Title: "Organization Endpoints and Data Flow"
```mermaid
graph TD
    subgraph "ManagementEndpoints["Organization Management Endpoints"]"
        ORG_NEW["router.post.organization.new"] --> HANDLE_NEW["OrganizationRepository"]
        ORG_UPD["router.post.organization.update"] --> HANDLE_UPD["ObjectPermissionRepository"]
        ORG_MEM["router.post.organization.member_add"] --> HANDLE_MEM["OrganizationMembershipRepository"]
    end

    subgraph "RepositoriesDatabase["Database and Repositories"]"
        HANDLE_NEW --> DB_PRISMA["PrismaClient"]
        HANDLE_UPD --> DB_PRISMA
        HANDLE_MEM --> DB_PRISMA
    end
```
Sources: [litellm/proxy/management_endpoints/organization_endpoints.py:73-82]()

### Key Organization Operations
* **Object Permissions Upsert:** When updating organizations with attached vector stores or access policies, permissions are managed via `ObjectPermissionRepository` [litellm/proxy/management_endpoints/organization_endpoints.py:75-75]().
* **Daily Spend Analytics:** Organization-level spend tracking utilizes daily rollup queries and aggregation methods.
* **Multi-Tenant Scoping:** Organizations enforce hierarchical resource isolation across multiple teams and projects.

Sources: [litellm/proxy/management_endpoints/organization_endpoints.py:73-82]()

---

## Multi-Tenant Architecture and Customer Management

The proxy partitions tenants hierarchically across databases, tracking spend and access control at each level.

### Customer (End-User) Management
External end-users (customers of proxy consumers) are managed through `EndUserRepository` [litellm/proxy/management_endpoints/customer_endpoints.py:50-50]() and customer endpoints (`customer_endpoints.py`). They support granular rate limits, spend quotas, and blocking flags without requiring internal proxy accounts.

Sources: [litellm/proxy/management_endpoints/customer_endpoints.py:1-125]()

---

## SCIM and SSO Integration

Automated user provisioning is supported via SCIM v2 protocols and internal identity mapping.

* **Metadata Mapping:** Identity Provider (IdP) roles and entitlements map directly into user metadata fields (`SCIM_ROLES_METADATA_KEY` and `SCIM_ENTITLEMENTS_METADATA_KEY`) [litellm/proxy/management_endpoints/internal_user_endpoints.py:118-122]().
* **Provisioning Persistence:** Provisioned entities are stored in `LiteLLM_UserTable` with synchronized permission groups.

Sources: [litellm/proxy/management_endpoints/internal_user_endpoints.py:118-122]()

---
Sources: [litellm/proxy/management_endpoints/internal_user_endpoints.py:1-174](), [litellm/proxy/management_endpoints/organization_endpoints.py:73-119](), [litellm/proxy/management_endpoints/customer_endpoints.py:1-125](), [litellm/proxy/auth/user_api_key_auth.py:34-56]()

---

