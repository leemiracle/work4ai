<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 14 User Management and Permissions · fetched 2026-11-22 -->

# User Management and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cognee/alembic/versions/b1c2d3e4f5a6_add_user_api_key_table.py](cognee/alembic/versions/b1c2d3e4f5a6_add_user_api_key_table.py)
- [cognee/alembic/versions/c7e2a9b4d1f3_add_created_and_last_used_to_user_api_key.py](cognee/alembic/versions/c7e2a9b4d1f3_add_created_and_last_used_to_user_api_key.py)
- [cognee/api/v1/api_keys/routers/__init__.py](cognee/api/v1/api_keys/routers/__init__.py)
- [cognee/api/v1/api_keys/routers/get_api_key_management_router.py](cognee/api/v1/api_keys/routers/get_api_key_management_router.py)
- [cognee/api/v1/integrations/routers/get_integrations_router.py](cognee/api/v1/integrations/routers/get_integrations_router.py)
- [cognee/modules/integrations/plugin_keys.py](cognee/modules/integrations/plugin_keys.py)
- [cognee/modules/integrations/plugins.py](cognee/modules/integrations/plugins.py)
- [cognee/modules/session_lifecycle/visibility.py](cognee/modules/session_lifecycle/visibility.py)
- [cognee/modules/users/api_key/create_api_key.py](cognee/modules/users/api_key/create_api_key.py)
- [cognee/modules/users/api_key/delete_api_key.py](cognee/modules/users/api_key/delete_api_key.py)
- [cognee/modules/users/api_key/exceptions.py](cognee/modules/users/api_key/exceptions.py)
- [cognee/modules/users/api_key/get_api_keys.py](cognee/modules/users/api_key/get_api_keys.py)
- [cognee/modules/users/api_key/hash_api_key.py](cognee/modules/users/api_key/hash_api_key.py)
- [cognee/modules/users/authentication/api_key/api_key_jwt_strategy.py](cognee/modules/users/authentication/api_key/api_key_jwt_strategy.py)
- [cognee/modules/users/authentication/get_api_key_backend.py](cognee/modules/users/authentication/get_api_key_backend.py)
- [cognee/modules/users/get_fastapi_users.py](cognee/modules/users/get_fastapi_users.py)
- [cognee/modules/users/get_user_manager.py](cognee/modules/users/get_user_manager.py)
- [cognee/modules/users/models/UserApiKey.py](cognee/modules/users/models/UserApiKey.py)
- [cognee/tests/unit/modules/integrations/test_get_integrations_router.py](cognee/tests/unit/modules/integrations/test_get_integrations_router.py)
- [cognee/tests/unit/modules/integrations/test_plugin_additive_keys.py](cognee/tests/unit/modules/integrations/test_plugin_additive_keys.py)
- [cognee/tests/unit/modules/integrations/test_plugin_provisioning.py](cognee/tests/unit/modules/integrations/test_plugin_provisioning.py)
- [cognee/tests/unit/modules/users/test_get_by_token_single_session.py](cognee/tests/unit/modules/users/test_get_by_token_single_session.py)

</details>



Cognee provides a comprehensive user management and authorization framework designed to support secure, multi-tenant AI applications. This system manages user identity verification, tenant and role hierarchical structures, fine-grained permissions, and API key lifecycle management. It integrates deeply with Cognee’s relational database backend and extends popular libraries such as `FastAPI Users` to suit the specific needs of semantic knowledge graph operations and persistent AI agent memory.

This parent page offers a high-level overview of the key components and workflows for user management and access control in Cognee. Detailed documentation for each sub-area is available in dedicated child pages:

- [Authentication System](#14.1)
- [Tenants, Roles, and Permissions](#14.2)
- [Agent Memory Decorator](#14.3)

---

## System Overview Diagram

This diagram illustrates the architectural flow and key code entities involved in user authentication, identity management, tenant scoping, role assignment, and permission enforcement within Cognee, bridging natural language system concepts with exact code entities.

**User Management Architecture**
```mermaid
graph TD
    subgraph "AuthenticationLayer"
        FU["FastAPIUsers"]
        GUM["get_user_manager"]
        UM["UserManager"]
        SUDB["SQLAlchemyUserDatabase"]

        GUM --> UM
        UM --> SUDB
        UM --> FU
    end

    subgraph "IdentityAndAccessModels"
        U["User"]
        UAK["UserApiKey"]
        T["Tenant"]
        R["Role"]
        ACL["ACL"]
        P["Permission"]
        UR["UserRole"]
        UT["UserTenant"]

        U --> UAK
        U -- "belongs_to" --> UT
        UT -- "references" --> T
        U -- "assigned_to" --> UR
        UR -- "references" --> R
        R -- "member_of" --> T
        ACL -- "references" --> U
        ACL -- "references" --> P
    end

    subgraph "PermissionLogic"
        U --> GIDFU["get_document_ids_for_user"]
        T --> ST["select_tenant"]
        T --> GTR["get_tenant_roles"]
        R --> GUIR["get_users_in_role"]
    end
```

Sources:
- [cognee/modules/users/models/User.py:1-40]()
- [cognee/modules/users/get_user_manager.py:32-132]()
- [cognee/modules/users/tenants/methods/select_tenant.py:14-65]()
- [cognee/modules/users/permissions/methods/get_document_ids_for_user.py:12-56]()
- [cognee/modules/users/models/UserTenant.py:1-12]()
- [cognee/modules/users/models/UserRole.py:1-12]()

---

## Authentication System

Cognee leverages `FastAPI Users` as the foundation for its authentication system, tailoring it with multiple authentication methods suitable both for interactive users and programmatic clients. It supports JWT bearer tokens, persistent API keys managed via the `UserApiKey` model [cognee/modules/users/models/UserApiKey.py:10-25](), and conditional authentication controlled by environment flags.

User identity resolution and API key token validation are managed by `UserManager.get_by_token` [cognee/modules/users/get_user_manager.py:83-115](), which securely queries hashed API keys (`prepare_api_key` [cognee/modules/users/api_key/hash_api_key.py:35-39]()) and tracks key usage via `_touch_api_key_last_used` [cognee/modules/users/get_user_manager.py:117-129](). Default accounts are lazily created via `create_default_user` [cognee/modules/users/methods/create_default_user.py:10-47]() to streamline initial onboarding. For details on FastAPI Users integration, token handling, and configuration, see [Authentication System](#14.1).

Sources:
- [cognee/modules/users/get_user_manager.py:32-129]()
- [cognee/modules/users/models/UserApiKey.py:10-25]()
- [cognee/modules/users/api_key/hash_api_key.py:35-39]()
- [cognee/modules/users/methods/get_default_user.py:15-39]()
- [cognee/modules/users/methods/create_default_user.py:10-47]()

---

## Tenants, Roles, and Permissions

Cognee supports a multi-tenant architecture where users belong to **Tenants**—representing isolated organizations or projects. Users can operate within specific active tenant contexts set via `select_tenant` [cognee/modules/users/tenants/methods/select_tenant.py:14-65](). Tenant owners manage membership using `add_user_to_tenant` [cognee/modules/users/tenants/methods/add_user_to_tenant.py:17-69](), while new tenants are created via `create_tenant` [cognee/modules/users/tenants/methods/create_tenant.py:13-55]().

Roles within a tenant can be provisioned using `create_role` [cognee/modules/users/roles/methods/create_role.py:14-53]() and managed via role deletion or membership assignment helpers [cognee/modules/users/roles/methods/delete_role.py:18-64](), [cognee/modules/users/roles/methods/remove_user_from_role.py:19-51](). Furthermore, fine-grained access control to datasets and documents is enforced via access control lists, implemented through functions like `get_document_ids_for_user` [cognee/modules/users/permissions/methods/get_document_ids_for_user.py:12-56](). For comprehensive details on tenants, roles, and dataset permissions, see [Tenants, Roles, and Permissions](#14.2).

Sources:
- [cognee/modules/users/tenants/methods/select_tenant.py:14-65]()
- [cognee/modules/users/tenants/methods/create_tenant.py:13-55]()
- [cognee/modules/users/tenants/methods/add_user_to_tenant.py:17-69]()
- [cognee/modules/users/roles/methods/create_role.py:14-53]()
- [cognee/modules/users/roles/methods/delete_role.py:18-64]()
- [cognee/modules/users/roles/methods/remove_user_from_role.py:19-51]()
- [cognee/modules/users/permissions/methods/get_document_ids_for_user.py:12-56]()

---

## Permission Resolution Flow

This sequence diagram demonstrates how Cognee resolves permissions for a user requesting access to documents, an operation core to many API calls.

**Authorization Resolution Flow**
```mermaid
sequenceDiagram
    participant App as "ApplicationLayer"
    participant Perms as "get_document_ids_for_user"
    participant RelationalEngine as "RelationalEngine"

    App->>Perms: "get_document_ids_for_user(user_id, dataset_ids)"
    Perms->>RelationalEngine: "select(Dataset.id)...join(ACL)...where(...)"
    RelationalEngine-->>Perms: "readable_dataset_ids"
    loop For each readable_dataset_id
        Perms->>RelationalEngine: "get_dataset_data(dataset_id)"
        RelationalEngine-->>Perms: "data_list"
    end
    Perms-->>App: "document_ids"
```

Sources:
- [cognee/modules/users/permissions/methods/get_document_ids_for_user.py:12-56]()

---

## API Key Management

For programmatic access, Cognee supports API keys associated with users via the `UserApiKey` model [cognee/modules/users/models/UserApiKey.py:10-25](). API keys are managed through REST endpoints provided by `get_api_key_management_router` [cognee/api/v1/api_keys/routers/get_api_key_management_router.py:21-112](), supporting creation (`create_api_key` [cognee/modules/users/api_key/create_api_key.py:44-64]()), listing (`get_api_keys` [cognee/modules/users/api_key/get_api_keys.py]()), and deletion (`delete_api_key` [cognee/modules/users/api_key/delete_api_key.py:16-37]()). Plugin agents can also provision additive keys safely under concurrency limits (`add_plugin_agent_key` [cognee/modules/integrations/plugin_keys.py:50-84]()).

**API Key Lifecycle and Resolution**
```mermaid
graph TD
    subgraph "APIKeyManagement"
        AKMR["get_api_key_management_router"]
        CAK["create_api_key"]
        DAK["delete_api_key"]
        PAK["add_plugin_agent_key"]
        UAK["UserApiKey"]

        AKMR --> CAK
        AKMR --> DAK
        CAK --> UAK
        PAK --> UAK
    end

    subgraph "TokenValidation"
        UM["UserManager"]
        GBT["get_by_token"]
        HAK["prepare_api_key"]

        UM --> GBT
        GBT --> HAK
        HAK --> UAK
    end
```

Sources:
- [cognee/api/v1/api_keys/routers/get_api_key_management_router.py:21-112]()
- [cognee/modules/users/api_key/create_api_key.py:44-64]()
- [cognee/modules/users/api_key/delete_api_key.py:16-37]()
- [cognee/modules/integrations/plugin_keys.py:50-84]()
- [cognee/modules/users/get_user_manager.py:83-115]()
- [cognee/modules/users/models/UserApiKey.py:10-25]()

---

## Agent Memory Decorator

The `@agent_memory` decorator facilitates automatic session-aware memory management for AI agents operating within Cognee. It injects agent memory configuration parameters at runtime, scoped by user and tenant identity, ensuring context isolation.

Metrics computation routines such as `get_pipeline_run_metrics` [cognee/modules/metrics/operations/get_pipeline_run_metrics.py:30-95]() tie execution outputs back to the appropriate processing context. For a comprehensive technical guide on leveraging the `@agent_memory` decorator, see the [Agent Memory Decorator](#14.3) child page.

Sources:
- [cognee/modules/metrics/operations/get_pipeline_run_metrics.py:30-95]()

---

# Navigation to Child Pages

- For in-depth details on user authentication flows, token handling, and API key strategies, see [Authentication System](#14.1).
- To understand multi-tenant concepts, role-based access control, and tenant membership management, see [Tenants, Roles, and Permissions](#14.2).
- For how AI agent memory integrates with contextual user identity and persistent session tracing, see [Agent Memory Decorator](#14.3).

---

