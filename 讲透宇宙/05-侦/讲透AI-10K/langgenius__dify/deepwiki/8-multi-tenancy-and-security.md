<!-- source: DeepWiki mcp.deepwiki.com · repo langgenius/dify · page 8 Multi-Tenancy and Security · fetched 2026-11-19 -->

# Multi-Tenancy and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/controllers/console/workspace/account.py](api/controllers/console/workspace/account.py)
- [api/controllers/console/workspace/agent_providers.py](api/controllers/console/workspace/agent_providers.py)
- [api/controllers/console/workspace/endpoint.py](api/controllers/console/workspace/endpoint.py)
- [api/controllers/console/workspace/members.py](api/controllers/console/workspace/members.py)
- [api/controllers/console/workspace/model_providers.py](api/controllers/console/workspace/model_providers.py)
- [api/controllers/console/workspace/models.py](api/controllers/console/workspace/models.py)
- [api/controllers/console/workspace/plugin.py](api/controllers/console/workspace/plugin.py)
- [api/controllers/console/workspace/workspace.py](api/controllers/console/workspace/workspace.py)
- [api/core/plugin/plugin_service.py](api/core/plugin/plugin_service.py)
- [api/repositories/credentials/query_repository.py](api/repositories/credentials/query_repository.py)
- [api/services/account_education_service.py](api/services/account_education_service.py)
- [api/services/account_errors.py](api/services/account_errors.py)
- [api/services/account_ports.py](api/services/account_ports.py)
- [api/services/credentials/query.py](api/services/credentials/query.py)
- [api/services/entities/account_entities.py](api/services/entities/account_entities.py)
- [api/services/plugin/plugin_parameter_gateway.py](api/services/plugin/plugin_parameter_gateway.py)
- [api/services/plugin/plugin_parameter_service.py](api/services/plugin/plugin_parameter_service.py)
- [api/tests/e2e_tests/containers/services/test_plugin_parameter.py](api/tests/e2e_tests/containers/services/test_plugin_parameter.py)
- [api/tests/unit_tests/controllers/console/workspace/test_agent_providers.py](api/tests/unit_tests/controllers/console/workspace/test_agent_providers.py)
- [api/tests/unit_tests/controllers/console/workspace/test_endpoint.py](api/tests/unit_tests/controllers/console/workspace/test_endpoint.py)
- [api/tests/unit_tests/controllers/console/workspace/test_members.py](api/tests/unit_tests/controllers/console/workspace/test_members.py)
- [api/tests/unit_tests/controllers/console/workspace/test_model_providers.py](api/tests/unit_tests/controllers/console/workspace/test_model_providers.py)
- [api/tests/unit_tests/controllers/console/workspace/test_models.py](api/tests/unit_tests/controllers/console/workspace/test_models.py)
- [api/tests/unit_tests/controllers/console/workspace/test_plugin.py](api/tests/unit_tests/controllers/console/workspace/test_plugin.py)
- [api/tests/unit_tests/controllers/console/workspace/test_plugin_parameter.py](api/tests/unit_tests/controllers/console/workspace/test_plugin_parameter.py)
- [api/tests/unit_tests/controllers/console/workspace/test_workspace.py](api/tests/unit_tests/controllers/console/workspace/test_workspace.py)
- [api/tests/unit_tests/repositories/credentials/test_query_repository.py](api/tests/unit_tests/repositories/credentials/test_query_repository.py)
- [api/tests/unit_tests/services/test_account_education_service.py](api/tests/unit_tests/services/test_account_education_service.py)
- [packages/contracts/generated/api/console/account/errors.gen.ts](packages/contracts/generated/api/console/account/errors.gen.ts)
- [packages/contracts/generated/api/console/account/orpc.gen.ts](packages/contracts/generated/api/console/account/orpc.gen.ts)
- [packages/contracts/generated/api/console/account/types.gen.ts](packages/contracts/generated/api/console/account/types.gen.ts)
- [packages/contracts/generated/api/console/account/zod.gen.ts](packages/contracts/generated/api/console/account/zod.gen.ts)
- [web/service/common.ts](web/service/common.ts)

</details>



## Purpose and scope

This page maps Dify’s tenant and workspace concepts to the code entities and security mechanisms visible in this code cluster. It introduces resource-scoped permissions, RBAC, and workspace membership at a high level; implementation details are covered by the child pages. [api/controllers/console/workspace/models.py:8-25]()

Sources: [api/controllers/console/workspace/models.py:8-25]()

---

## 8.1. Tenant Model and Resource Isolation

A tenant is the boundary used to scope workspace membership and RBAC operations. The code references `Tenant`, `Account`, and `TenantAccountJoin`; membership records include a tenant ID, account ID, and role. [api/controllers/console/workspace/workspace.py:27-34]()

RBAC also distinguishes workspace-level checks from resource-scoped checks for apps, datasets, agents, and KnowledgeFS. Resource initialization queries `App`, `Dataset`, or `Agent` records by `tenant_id`, then prepares access bindings for those resources. [api/controllers/console/workspace/models.py:20-25]()

### Tenant and resource mapping

This diagram bridges workspace concepts to the tenant-scoped models and resource lookups used in code.

```mermaid
graph LR
  subgraph "Natural Language Space"
    Workspace["Workspace"]
    Member["Workspace Member"]
    Resource["Workspace Resource"]
  end

  subgraph "Code Entity Space"
    Tenant["Tenant"]
    Account["Account"]
    Join["TenantAccountJoin"]
    App["App"]
    Dataset["Dataset"]
    Agent["Agent"]
  end

  Workspace --> Tenant
  Member --> Account
  Tenant --> Join
  Account --> Join
  Tenant -->|"tenant_id query"| App
  Tenant -->|"tenant_id query"| Dataset
  Tenant -->|"tenant_id query"| Agent
  Resource --> App
  Resource --> Dataset
  Resource --> Agent
```

Sources: [api/controllers/console/workspace/workspace.py:27-34](), [api/controllers/console/workspace/models.py:20-25]()

For details, see [Tenant Model and Resource Isolation](#8.1).

---

## 8.2. Authentication Methods and Flows

Authentication methods, user sign-in endpoints, password updates, and token flows are coordinated through controllers and services such as `AccountPasswordPayload` [api/controllers/console/workspace/account.py:127-137]() and web app authentication functions like `webAppLogin` and `sendWebAppEMailLoginCode` [web/service/common.ts:15-49](). Token management (access tokens, refresh tokens, CSRF validation) ensures secure session boundaries across API requests.

For details, see [Authentication Methods and Flows](#8.2).

Sources: [api/controllers/console/workspace/account.py:127-137](), [web/service/common.ts:15-49]()

---

## 8.3. Role-Based Access Control

The code defines RBAC scopes for workspace-level and resource-level checks, along with permission scenes for apps, datasets, agents, KnowledgeFS, workspace management, plugins, tools, and other capabilities. [api/controllers/console/workspace/models.py:8-25]()

When RBAC is enabled, decorators such as `rbac_permission_required` and `is_admin_or_owner_required` obtain the current account and tenant, then enforce authorization rules before the wrapped view executes. For example, workspace credential mutations and model provider management routes enforce these strict checks. [api/controllers/console/workspace/models.py:226-230]()[api/controllers/console/workspace/model_providers.py:13-22]()

### From permission scenes to route checks

This diagram connects the human-facing idea of authorization to the scope, permission, and enforcement symbols used in code.

```mermaid
graph LR
  subgraph "Natural Language Space"
    Authorization["Authorization"]
    WorkspaceAccess["Workspace Access"]
    ResourceAccess["Resource Access"]
  end

  subgraph "Code Entity Space"
    Scope["RBACCheck"]
    Permission["RBACPermission"]
    Decorator["rbac_permission_required"]
    CurrentContext["with_current_tenant_id"]
    AdminCheck["is_admin_or_owner_required"]
    Workspace["Workspace"]
  end

  Authorization --> Decorator
  WorkspaceAccess --> Scope
  ResourceAccess --> Scope
  Scope --> Permission
  Decorator --> CurrentContext
  Decorator --> AdminCheck
  AdminCheck --> Workspace
```

Sources: [api/controllers/console/workspace/models.py:8-25](), [api/controllers/console/workspace/model_providers.py:13-22]()

---

## 8.4. Workspace and Member Management

Workspace membership is represented by structures such as `TenantAccountRole` [api/controllers/console/workspace/workspace.py:94]() and member payloads like `MemberInvitePayload` [api/controllers/console/workspace/members.py:58-67](). Workspaces support listing members, inviting users via email, updating member roles, and handling owner transfers with dedicated validation payloads (`OwnerTransferPayload`) [api/controllers/console/workspace/members.py:82-85](). Custom configuration options like workspace branding logos are managed via `WorkspaceCustomConfigPayload` [api/controllers/console/workspace/workspace.py:47-50]().

For details, see [Workspace and Member Management](#8.4).

Sources: [api/controllers/console/workspace/workspace.py:47-50](), [api/controllers/console/workspace/members.py:58-85]()

---

## 8.5. Account Lifecycle Management

Account creation, profile updates (`AccountProfilePatchPayload`) [api/controllers/console/workspace/account.py:91-105](), password management (`AccountPasswordPayload`) [api/controllers/console/workspace/account.py:127-137](), account deletion requests, and email changes (`ChangeEmailSendPayload`, `ChangeEmailValidityPayload`) [api/controllers/console/workspace/account.py:161-171]() govern the account lifecycle. Two-phase verification flows ensure security during critical account modifications.

For details, see [Account Lifecycle Management](#8.5).

Sources: [api/controllers/console/workspace/account.py:91-171]()

---

## Summary

The code shown here connects tenant-scoped membership to resource access: `TenantAccountJoin` associates accounts with tenants, resource queries select records by `tenant_id`, and RBAC scopes and permission scenes identify workspace- or resource-level checks. Route decorators enforce those checks when workspace management or sensitive operations are invoked [api/controllers/console/workspace/models.py:8-25]().

For implementation details, see:

- [Tenant Model and Resource Isolation](#8.1)
- [Authentication Methods and Flows](#8.2)
- [Role-Based Access Control](#8.3)
- [Workspace and Member Management](#8.4)
- [Account Lifecycle Management](#8.5)

Sources: [api/controllers/console/workspace/models.py:8-25](), [api/controllers/console/workspace/workspace.py:27-34]()

---

