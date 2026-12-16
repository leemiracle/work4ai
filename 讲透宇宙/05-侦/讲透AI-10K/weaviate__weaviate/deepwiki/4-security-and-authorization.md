<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · page 4 Security and Authorization · fetched 2026-11-19 -->

# Security and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adapters/handlers/rest/doc.go](adapters/handlers/rest/doc.go)
- [adapters/handlers/rest/embedded_spec.go](adapters/handlers/rest/embedded_spec.go)
- [adapters/handlers/rest/operations/schema/schema_objects_indexes_get.go](adapters/handlers/rest/operations/schema/schema_objects_indexes_get.go)
- [adapters/handlers/rest/operations/weaviate_api.go](adapters/handlers/rest/operations/weaviate_api.go)
- [client/authz/authz_client.go](client/authz/authz_client.go)
- [client/operations/operations_client.go](client/operations/operations_client.go)
- [client/schema/schema_client.go](client/schema/schema_client.go)
- [client/weaviate_client.go](client/weaviate_client.go)
- [cluster/proto/api/rbac_requests.go](cluster/proto/api/rbac_requests.go)
- [cluster/raft_rbac_apply_endpoints.go](cluster/raft_rbac_apply_endpoints.go)
- [cluster/raft_rbac_query_endpoints.go](cluster/raft_rbac_query_endpoints.go)
- [cluster/rbac/manager.go](cluster/rbac/manager.go)
- [cluster/rbac/manager_test.go](cluster/rbac/manager_test.go)
- [cluster/rbac/migration.go](cluster/rbac/migration.go)
- [cluster/rbac/migration_test.go](cluster/rbac/migration_test.go)
- [cluster/store_namespace_admission_test.go](cluster/store_namespace_admission_test.go)
- [entities/models/d_b_user_info.go](entities/models/d_b_user_info.go)
- [entities/models/permission.go](entities/models/permission.go)
- [openapi-specs/schema.json](openapi-specs/schema.json)
- [test/acceptance/authz/roles_test.go](test/acceptance/authz/roles_test.go)
- [test/acceptance/authz/users_test.go](test/acceptance/authz/users_test.go)
- [test/helper/rbac.go](test/helper/rbac.go)
- [usecases/auth/authentication/anonymous/middleware.go](usecases/auth/authentication/anonymous/middleware.go)
- [usecases/auth/authentication/anonymous/middleware_test.go](usecases/auth/authentication/anonymous/middleware_test.go)
- [usecases/auth/authentication/composer/token_validation.go](usecases/auth/authentication/composer/token_validation.go)
- [usecases/auth/authentication/composer/token_validation_test.go](usecases/auth/authentication/composer/token_validation_test.go)
- [usecases/auth/authorization/authorizer.go](usecases/auth/authorization/authorizer.go)
- [usecases/auth/authorization/controller.go](usecases/auth/authorization/controller.go)
- [usecases/auth/authorization/conv/casbin_converter.go](usecases/auth/authorization/conv/casbin_converter.go)
- [usecases/auth/authorization/conv/casbin_types.go](usecases/auth/authorization/conv/casbin_types.go)
- [usecases/auth/authorization/conv/casbin_types_test.go](usecases/auth/authorization/conv/casbin_types_test.go)
- [usecases/auth/authorization/rbac/authorizer.go](usecases/auth/authorization/rbac/authorizer.go)
- [usecases/auth/authorization/rbac/authorizer_test.go](usecases/auth/authorization/rbac/authorizer_test.go)
- [usecases/auth/authorization/rbac/enforcer_bench_test.go](usecases/auth/authorization/rbac/enforcer_bench_test.go)
- [usecases/auth/authorization/rbac/manager.go](usecases/auth/authorization/rbac/manager.go)
- [usecases/auth/authorization/rbac/manager_test.go](usecases/auth/authorization/rbac/manager_test.go)
- [usecases/auth/authorization/rbac/model.go](usecases/auth/authorization/rbac/model.go)
- [usecases/auth/authorization/rbac/model_test.go](usecases/auth/authorization/rbac/model_test.go)
- [usecases/auth/authorization/rbac/up_down_grades_test.go](usecases/auth/authorization/rbac/up_down_grades_test.go)
- [usecases/auth/authorization/types.go](usecases/auth/authorization/types.go)
- [usecases/auth/authorization/types_test.go](usecases/auth/authorization/types_test.go)
- [usecases/config/authentication_test.go](usecases/config/authentication_test.go)

</details>



## Purpose and Scope

This document provides a high-level overview of Weaviate's security system, focusing on authentication and authorization workflows. It covers the Role-Based Access Control (RBAC) framework, the underlying permission model, and how policies are enforced throughout the system.

For detailed information on each sub-topic within this domain, please refer to the following child pages:
- [Authentication Methods](#4.1) — Covers OIDC, API keys, built-in users, and environment-configured user authentication.
- [RBAC Authorization System](#4.2) — Explains the RBAC model implementation, Casbin integration, and policy lifecycle.
- [Permission Model and Authorization Domains](#4.3) — Details authorization domains, resource hierarchy, actions, and permission scoping.
- [Built-in Roles and Role Management](#4.4) — Discusses built-in roles, custom roles, and role assignment strategies.

---

## Overview

Weaviate’s security system is logically divided into two primary layers:

1. **Authentication:** Responsible for verifying the identity of requesters, yielding an authenticated principal identity.
2. **Authorization:** Governs what authenticated principals are permitted to do, via the enforcement of fine-grained RBAC policies.

All incoming API requests flow through an authentication middleware that constructs a `models.Principal` identity representation, which then proceeds to the authorization layer powered by the RBAC Manager. Authorization decisions are made based on policies stored and enforced by Casbin, enriched with Weaviate-specific logic such as namespace awareness.

### Request Flow to Code Entity Space

Below is a detailed diagram illustrating the translation from conceptual request flow ("Natural Language Space") to the key code entities involved in authentication and authorization enforcement ("Code Entity Space"):

```mermaid
graph TB
    subgraph "API Layer (Natural Language Space)"
        Request["Incoming Request"]
    end

    subgraph "Authentication (Code Entity Space)"
        AuthMiddleware["rest/handlers_authn.go"]
        Principal["models.Principal"]
    end

    subgraph "Authorization (Code Entity Space)"
        Manager["rbac.Manager (usecases/auth/authorization/rbac/manager.go)"]
        Enforcer["casbin.SyncedCachedEnforcer"]
        Matcher["namespaceAwareMatcher (rbac/model.go)"]
    end

    subgraph "Storage"
        PolicyCSV["rbac/policy.csv on disk"]
    end

    Request --> AuthMiddleware
    AuthMiddleware -->|creates| Principal
    Principal --> Manager
    Manager -->|enforces via| Enforcer
    Enforcer -->|uses| Matcher
    Enforcer -.->|reads/writes| PolicyCSV
    Manager -->|grants access to| Business["Business Logic"]
```

**Sources:**  
[usecases/auth/authorization/rbac/manager.go:41-62](),  
[usecases/auth/authorization/rbac/authorizer.go:59-134](),  
[usecases/auth/authorization/rbac/model.go:46-61]()

---

## Authentication Methods

Weaviate supports multiple authentication schemes, which ultimately produce a `models.Principal` representing the authenticated identity. User identities may be external (OIDC) or internal (database managed users or environment-supplied).

### Authentication Types

| Authentication Method | Description                        | UserTypeInput           | UserTypeOutput       |
|-----------------------|----------------------------------|------------------------|---------------------|
| OIDC                  | External OpenID Connect providers| `"oidc"`               | `"oidc"`            |
| API Keys (DB users)   | Users created via Weaviate API   | `"db"`                 | `"db_user"`         |
| Env-configured Users   | Fixed users via environment variables | N/A                  | `"db_env_user"`     |

The `models.Principal` structure includes additional metadata such as attached groups (OIDC claims), user namespace bindings (when enabled), and role & permission claims.

Groups derived from OIDC are prefixed internally by `conv.OIDC_GROUP_NAME_PREFIX`, typically `"group:"`, to distinguish them from direct user subjects in the Casbin policies.

For deeper coverage of authentication mechanisms and user types, see the child page [Authentication Methods](#4.1).

**Sources:**  
[openapi-specs/schema.json:8-31](),  
[usecases/auth/authorization/conv/casbin_types.go:27-32](),  
[usecases/auth/authorization/rbac/manager.go:91-114]()

---

## RBAC System Architecture

Weaviate leverages the Casbin library to provide policy enforcement grounded in Role-Based Access Control (RBAC). The core orchestrator is `rbac.Manager`, which initializes and manipulates the Casbin enforcer with Weaviate-specific policies.

### Casbin Integration and System Components

The Casbin enforcer uses a custom RBAC model defined as:

```txt
[request_definition]
r = sub, obj, act, ns

[policy_definition]
p = sub, obj, act, dom

[role_definition]
g = _, _

[policy_effect]
e = some(where (p.eft == allow))

[matchers]
m = g(r.sub, p.sub) && namespaceAwareMatcher(r.obj, p.obj, r.ns) && regexMatch(r.act, p.act)
```

This model includes a namespace-aware matcher to respect Weaviate’s multi-tenancy and namespace enablement.

```mermaid
graph LR
    subgraph "RBAC Manager (usecases/auth/authorization/rbac)"
        Manager["Manager (manager.go)"]
        Init["Init() → casbin.SyncedCachedEnforcer"]
    end

    subgraph "Casbin Core"
        Enforcer["SyncedCachedEnforcer"]
        Model["Custom RBAC Model String (MODEL)"]
        Matcher["namespaceAwareMatcherFunc (rbac/model.go)"]
    end

    Init -->|creates & configures| Enforcer
    Init -->|loads| Model
    Init -->|registers matcher| Matcher
    Manager -->|uses| Enforcer
```

Key components:  
- `rbac.Manager`: High-level API for role and permission lifecycle, and authorizer integration [manager.go:50-74]()  
- Casbin custom model loaded from `rbac/model.go` [model.go:46-62]()  
- Conversion helpers for Casbin format in `conv` package [conv/casbin_types.go:12-24]()  

For a thorough explanation on roles, policies, and Casbin integration, consult [RBAC Authorization System](#4.2).

**Sources:**  
[usecases/auth/authorization/rbac/model.go:46-62,87-153](),  
[usecases/auth/authorization/rbac/manager.go:60-89]()

---

## Authorization Domains and Permission Model

Weaviate organizes permissions into domains, reflecting logical areas of the system for more fine-grained access control.

### Authorization Domains and Resource Patterns

| Domain       | Constant Name           | Example Resource Pattern                                      |
|--------------|------------------------|---------------------------------------------------------------|
| Data         | `DataDomain`            | `data/collections/{Collection}/shards/{Shard}/objects/{Object}`|
| Collections  | `CollectionsDomain`     | `schema/collections/{Collection}/shards/{Shard}`             |
| Users        | `UsersDomain`           | `users/{User}`                                                |
| Roles        | `RolesDomain`           | `roles/{Role}`                                                |
| Backups      | `BackupsDomain`         | `backups/collections/{Collection}`                           |
| Nodes        | `NodesDomain`           | `nodes/verbosity/{Verbosity}/collections/{Collection}`       |
| Groups       | `GroupsDomain`          | `groups/{Group}`                                              |
| Cluster      | `ClusterDomain`         | `cluster/.*`                                                 |
| MCP          | `McpDomain`             | `mcp`                                                        |
| Replicate    | `ReplicateDomain`       | `replicate/collections/{Collection}/shards/{Shard}`          |
| Aliases      | `AliasesDomain`         | `aliases/collections/{Collection}/aliases/{Alias}`            |
| Namespaces   | `NamespacesDomain`      | `namespaces/{Namespace}`                                     |

This modular domain definition allows scalable, scoped policy definitions.

**Sources:**  
[usecases/auth/authorization/types.go:42-57](),  
[usecases/auth/authorization/conv/casbin_types.go:66-89]()

### Permission Model Structure

Each permission combines an *action* string with one or more domain-specific resource selectors. Actions enumerate capabilities such as `create_data`, `read_roles`, `assign_and_revoke_users`, or `manage_namespaces`.

A typical `Permission` model representation:

```go
type Permission struct {
    Action      *string               `json:"action"`         // e.g., "read_data", required
    Data        *PermissionData       `json:"data,omitempty"` // domain-specific fields (collection, tenant, object)
    Collections *PermissionCollections`json:"collections,omitempty"`
    Users       *PermissionUsers      `json:"users,omitempty"`
    Roles       *PermissionRoles      `json:"roles,omitempty"`
    // ... other domain-specific permission subsets
}
```

Wildcards (`"*"`) can be used in collections, tenants, or objects to indicate permission applies across all.

Full list of supported actions includes:

- manage_backups, read_cluster, create_data, read_data, update_data, delete_data, read_nodes
- create_roles, read_roles, update_roles, delete_roles
- create_collections, read_collections, update_collections, delete_collections
- assign_and_revoke_users, create_users, read_users, update_users, delete_users
- create_tenants, read_tenants, update_tenants, delete_tenants
- create_replicate, read_replicate, update_replicate, delete_replicate
- create_aliases, read_aliases, update_aliases, delete_aliases
- assign_and_revoke_groups, read_groups
- create_mcp, read_mcp, update_mcp
- manage_namespaces

For details on permission fields and validation, see [entities/models/permission.go] and the child page [Permission Model and Authorization Domains](#4.3).

**Sources:**  
[entities/models/permission.go:32-71](),  
[usecases/auth/authorization/types.go:58-110](),  
[openapi-specs/schema.json:154-185]()

---

## Built-in Roles and Role Management

Weaviate includes several built-in roles providing foundational access control semantics. These roles are instantiated and managed by the RBAC Manager, with special handling for namespace-enabled clusters.

| Role     | Description                             | Code Constant                                  |
|----------|---------------------------------------|-----------------------------------------------|
| Root     | Superuser: full wildcard CRUD across all domains | `authorization.Root` [types.go:235]()           |
| Admin    | Full privilege within scoped namespace (if enabled) | `authorization.Admin` [types.go:233]()          |
| Viewer   | Read-only access to data and schema   | `authorization.Viewer` [types.go:232]()         |
| Read-Only| Global read-only over all domains (environment-defined) | `authorization.ReadOnly` [types.go:236]()       |

### Namespace Awareness in Roles

When namespaces are enabled in the cluster, the `Admin` and `Viewer` roles are automatically narrowed to enforce tenancy boundaries, while `Root` remains globally unrestricted.

Re-registration and policy application of these pre-defined roles happen during startup in the function `applyPredefinedRoles` found in `rbac/model.go`.

```mermaid
graph LR
    Start["Startup: rbac.Manager.New()"]
    Apply["applyPredefinedRoles()"]
    RemoveOldPolicies["Remove old built-in role policies"]
    AddWildcards["Add wildcard policies for Root/ReadOnly"]
    AddScopedPolicies["Add tenant-scoped policies for Admin/Viewer"]
    AssignUsers["Assign roles to configured root users"]

    Start --> Apply
    Apply --> RemoveOldPolicies
    RemoveOldPolicies --> AddWildcards
    AddWildcards --> AddScopedPolicies
    AddScopedPolicies --> AssignUsers
```

This design ensures safe and predictable access control even in complex multi-tenant environments.

For comprehensive coverage, see [Built-in Roles and Role Management](#4.4).

**Sources:**  
[usecases/auth/authorization/types.go:230-258](),  
[usecases/auth/authorization/rbac/model.go:156-208]()

---

## REST API Endpoints for Security and Authorization

The REST API provides endpoints under the `authz` namespace for role and permission management, as well as for role assignments to users and groups.

| Endpoint                             | Operation ID             | Handler Function                                   |
|------------------------------------|--------------------------|---------------------------------------------------|
| `POST /v1/authz/roles`              | `authz.createRole`       | `authz.CreateRoleHandler` [rest/operations/weaviate_api.go:207]()  |
| `POST /v1/authz/users/{id}/assign` | `authz.assignRoleToUser` | `authz.AssignRoleToUserHandler` [rest/operations/weaviate_api.go:118]() |
| `POST /v1/authz/groups/{id}/assign`| `authz.assignRoleToGroup`| `authz.AssignRoleToGroupHandler` [rest/operations/weaviate_api.go:114]() |
| `GET /v1/authz/roles`               | `authz.getRoles`         | `authz.GetRolesHandler` [rest/operations/weaviate_api.go:210]()   |
| `GET /v1/authz/roles/{id}`          | `authz.getRole`          | `authz.GetRoleHandler` [rest/operations/weaviate_api.go:209]()    |
| `DELETE /v1/authz/roles/{id}`       | `authz.deleteRole`       | `authz.DeleteRoleHandler` [rest/operations/weaviate_api.go:208]() |
| `POST /v1/authz/roles/{id}/permissions` | `authz.addPermissions` | `authz.AddPermissionsHandler` [rest/operations/weaviate_api.go:90]() |
| `DELETE /v1/authz/roles/{id}/permissions` | `authz.removePermissions` | `authz.RemovePermissionsHandler` [rest/operations/weaviate_api.go:211]() |
| `GET /v1/authz/users/{id}/roles`    | `authz.getRolesForUser`  | `authz.GetRolesForUserHandler` [rest/operations/weaviate_api.go:212]() |
| `DELETE /v1/authz/users/{id}/revoke`| `authz.revokeRoleFromUser`| `authz.RevokeRoleFromUserHandler` [rest/operations/weaviate_api.go:213]() |
| `DELETE /v1/authz/groups/{id}/revoke`| `authz.revokeRoleFromGroup`| `authz.RevokeRoleFromGroupHandler` [rest/operations/weaviate_api.go:118]() |

These REST endpoints provide the external contract for managing role-based access and permission assignments.

**Sources:**  
[adapters/handlers/rest/operations/weaviate_api.go:90,114,117,118,207-213](),  
[openapi-specs/schema.json:54-137]()

---

# Summary

Weaviate implements a layered, extensible security model allowing trusted authentication via multiple methods, followed by fine-grained, namespace-aware authorization using RBAC enabled by Casbin. Built-in roles and policies establish baseline access, while API endpoints support managing custom roles and permissions. The authorization domains provide a clear resource structure that policy rules map to, enabling secure and scalable access control.

For detailed guides, configuration, and APIs of each sub-domain, please consult the child pages:
- [Authentication Methods](#4.1)
- [RBAC Authorization System](#4.2)
- [Permission Model and Authorization Domains](#4.3)
- [Built-in Roles and Role Management](#4.4)

---

**Sources:**  
- openapi-specs/schema.json:8-31,54-137  
- adapters/handlers/rest/operations/weaviate_api.go:90-122,207-213  
- usecases/auth/authorization/rbac/manager.go:41-114,60-89  
- usecases/auth/authorization/rbac/model.go:46-62,87-153,156-208  
- usecases/auth/authorization/conv/casbin_types.go:12-32,66-91  
- usecases/auth/authorization/types.go:42-58,228-258  
- entities/models/permission.go:32-71

---

