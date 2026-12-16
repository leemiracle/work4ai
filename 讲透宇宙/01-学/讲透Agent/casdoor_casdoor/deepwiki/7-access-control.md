<!-- source: DeepWiki mcp.deepwiki.com · repo casdoor/casdoor · page 7 Access Control · fetched 2026-11-13 -->

# Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/casbin_api.go](controllers/casbin_api.go)
- [controllers/enforcer.go](controllers/enforcer.go)
- [controllers/model.go](controllers/model.go)
- [controllers/permission.go](controllers/permission.go)
- [object/adapter_safe.go](object/adapter_safe.go)
- [object/enforcer.go](object/enforcer.go)
- [object/model.go](object/model.go)
- [object/permission.go](object/permission.go)
- [object/permission_enforcer.go](object/permission_enforcer.go)
- [object/role.go](object/role.go)
- [routers/authz_filter.go](routers/authz_filter.go)
- [routers/auto_signin_filter.go](routers/auto_signin_filter.go)
- [routers/base.go](routers/base.go)
- [routers/cors_filter.go](routers/cors_filter.go)

</details>



This document covers the authorization and access control system in Casdoor, which provides fine-grained permission management using Casbin as the underlying policy engine. The system implements Role-Based Access Control (RBAC) with support for hierarchical roles, resource-based permissions, and flexible policy models.

For information about user authentication and identity management, see [User Authentication System](#2). For token-based access control and OAuth flows, see [Token and OAuth System](#6).

## Core Architecture

The access control system is built around four main components that work together to provide comprehensive authorization capabilities:

```mermaid
graph TB
    subgraph "Access Control Core [object/]"
        Permission["Permission Struct<br/>object/permission.go"]
        Role["Role Struct<br/>object/role.go"]
        Model["Model Struct<br/>object/model.go"]
        Enforcer["Enforcer Struct<br/>object/enforcer.go"]
    end

    subgraph "Policy Engine [Casbin]"
        CasbinEnforcer["casbin.Enforcer"]
        CasbinModel["casbin.Model"]
        CasbinAdapter["xormadapter.Adapter"]
        PolicyTable["permission_rule table"]
    end

    subgraph "API Layer [controllers/]"
        EnforcerAPI["Enforcer API<br/>controllers/enforcer.go"]
        CasbinAPI["Casbin API<br/>controllers/casbin_api.go"]
    end

    Permission --> CasbinEnforcer
    Role --> Permission
    Model --> CasbinModel
    Enforcer --> CasbinEnforcer

    CasbinEnforcer --> CasbinAdapter
    CasbinAdapter --> PolicyTable
    CasbinModel --> CasbinEnforcer

    EnforcerAPI --> Enforcer
    CasbinAPI --> CasbinEnforcer
```

**Sources:** [object/permission.go:26-60](), [object/role.go:29-44](), [object/model.go:26-36](), [object/enforcer.go:27-40]()

The system operates on a multi-layered architecture where high-level permissions are translated into Casbin policies for enforcement. Each permission can specify users, roles, resources, actions, and domains, which are then converted into policy rules that Casbin can evaluate.

## Permission System

The `Permission` struct serves as the central entity for defining access control rules. It links subjects (users, groups, roles) to objects (resources) and actions:

```mermaid
graph TD
    subgraph "Permission Entity [object/permission.go]"
        PermissionEntity["Permission Struct"]

        subgraph "Subjects"
            Users["Users []string<br/>Direct user IDs"]
            Groups["Groups []string<br/>Group IDs"]
            Roles["Roles []string<br/>Role IDs"]
            SourceGroups["SourceGroups []string<br/>(runtime only)"]
            SourceRoles["SourceRoles []string<br/>(runtime only)"]
        end

        subgraph "Objects & Actions"
            Resources["Resources []string<br/>Protected resources"]
            Actions["Actions []string<br/>Allowed operations"]
            ResourceType["ResourceType string<br/>e.g., 'Application'"]
        end

        subgraph "Policy Configuration"
            Model["Model string<br/>Casbin model ID"]
            Adapter["Adapter string<br/>Storage adapter ID"]
            Effect["Effect string<br/>'allow' or 'deny'"]
            Domains["Domains []string<br/>Multi-tenant scopes"]
            IsEnabled["IsEnabled bool<br/>Active status"]
            ExpireTime["ExpireTime string<br/>RFC3339 timestamp"]
        end

        subgraph "Workflow & Metadata"
            Submitter["Submitter string"]
            Approver["Approver string"]
            ApproveTime["ApproveTime string"]
            State["State string"]
        end

    end

    PermissionEntity --> Users
    PermissionEntity --> Groups
    PermissionEntity --> Roles
    PermissionEntity --> SourceGroups
    PermissionEntity --> SourceRoles
    PermissionEntity --> Resources
    PermissionEntity --> Actions
    PermissionEntity --> ResourceType
    PermissionEntity --> Model
    PermissionEntity --> Adapter
    PermissionEntity --> Effect
    PermissionEntity --> Domains
    PermissionEntity --> IsEnabled
    PermissionEntity --> ExpireTime
    PermissionEntity --> Submitter
    PermissionEntity --> Approver
    PermissionEntity --> ApproveTime
    PermissionEntity --> State
```

**Sources:** [object/permission.go:26-60](), [object/permission_enforcer.go:124-152]()

### Permission Policy Generation

When a permission is created or updated via `AddPermission` or `UpdatePermission`, the system generates Casbin policies through the `getPolicies` function. These are then synchronized to the underlying storage using a Casbin Enforcer. The `UpdatePermission` function handles the removal of old policies and addition of new ones to ensure consistency. The `checkPermissionValid` and `checkPermissionModel` functions ensure that the permission's configuration, including its associated Casbin model, is valid before saving.

**For details, see [Permissions and Roles](#7.1)**.

**Sources:** [object/permission.go:113-137](), [object/permission.go:139-160](), [object/permission.go:162-202](), [object/permission_enforcer.go:124-152]()

## Role-Based Access Control (RBAC)

The role system supports hierarchical role relationships and group-based assignments. Roles are defined in `object/role.go` and can contain other roles, creating a directed graph of permissions.

| Role Property | Description | Usage |
|---------------|-------------|-------|
| `Users` | Direct user assignments | Individual user → role mapping |
| `Groups` | Group-based assignments | Group → role mapping |
| `Roles` | Sub-role relationships | Role hierarchy support (parent-child) |
| `Domains` | Multi-tenant isolation | Domain-scoped roles |
| `SourceGroups` | (runtime only) Indicates which groups granted this role | Used during role resolution for a user |

**Sources:** [object/role.go:29-44]()

### Role Hierarchy Resolution

The system resolves role hierarchies through recursive functions like `getRolesInRole` [object/permission_enforcer.go:195-238](). When a permission is assigned to a role, all users belonging to that role or its descendant roles inherit the permission. The `UpdateRole` function triggers a `roleChangeTrigger` [object/role.go:127-131]() that updates policies for all affected permissions.

**For details, see [Permissions and Roles](#7.1)**.

**Sources:** [object/role.go:95-149](), [object/role.go:233-257](), [object/permission_enforcer.go:195-238]()

## Policy Enforcement Engine

The enforcement process uses Casbin to evaluate access requests against stored policies. The `Enforcer` struct in `object/enforcer.go` manages the lifecycle of a `casbin.Enforcer` instance, including its `Model` and `Adapter`.

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant CasbinAPI as "controllers/casbin_api.go"
    participant GetInitEnf as "object.GetInitializedEnforcer()"
    participant EnforcerObj as "object.Enforcer"
    participant Casbin as "casbin.Enforcer"

    Client->>CasbinAPI: "POST /api/enforce<br/>[sub, obj, act]"
    CasbinAPI->>GetInitEnf: "enforcerId"
    GetInitEnf->>EnforcerObj: "InitEnforcer()"
    EnforcerObj->>Casbin: "casbin.NewEnforcer(model, adapter)"
    CasbinAPI->>Casbin: "Enforce(sub, obj, act)"
    Casbin-->>CasbinAPI: "true/false result"
    CasbinAPI-->>Client: "Authorization decision"
```

**Sources:** [controllers/casbin_api.go:36-170](), [object/enforcer.go:139-181](), [object/enforcer.go:183-196]()

### Enforcement Pipeline

Enforcement can be triggered via direct API calls or internal middleware like `AuthzFilter`. The system supports:
1.  **Single Enforcement**: Checking one request against a specific enforcer via `/api/enforce` [controllers/casbin_api.go:36-170]().
2.  **Batch Enforcement**: Evaluating multiple requests simultaneously via `/api/batch-enforce` [controllers/casbin_api.go:182-272]().
3.  **Internal Authz**: The `authz.IsAllowed` function is used by `AuthzFilter` [routers/authz_filter.go:30-31]() to check internal API permissions. The `AuthzFilter` determines the subject and object of the request using functions like `getSubject` [routers/authz_filter.go:109-121]() and `getObject` [routers/authz_filter.go:123-229]().

**For details, see [Authorization Enforcement](#7.2)**.

**Sources:** [routers/authz_filter.go:30-31](), [routers/authz_filter.go:109-121](), [routers/authz_filter.go:123-229](), [controllers/casbin_api.go:36-170](), [controllers/casbin_api.go:182-272]()

## Models and Adapters

### Casbin Models
The `Model` entity defines the authorization logic structure (e.g., RBAC) using Casbin's configuration syntax. The `ModelText` field contains the raw Casbin configuration. The `initModel` function [object/model.go:234-244]() parses this text into a `casbin.Model` object.

**Sources:** [object/model.go:26-36](), [object/model.go:234-244](), [object/permission_enforcer.go:96-122]()

### Adapters
Adapters handle the persistence of policy rules. Casdoor uses `xorm-adapter` [github.com/casdoor/xorm-adapter/v3]() to store rules in the database. The `setEnforcerAdapter` function [object/permission_enforcer.go:74-94]() allows dynamic selection of tables based on the `Adapter` name, defaulting to `permission_rule`. The `object.SafeAdapter` [object/adapter_safe.go:8-24]() wraps the `xormadapter.Adapter` to provide thread-safe operations.

**Sources:** [object/permission_enforcer.go:74-94](), [object/adapter_safe.go:8-24]()

## API Integration

The access control system exposes management and enforcement capabilities via the `ApiController`:

| Endpoint | Purpose | Code Reference |
|----------|---------|----------------|
| `/api/enforce` | Single authorization check | `controllers/casbin_api.go:Enforce` |
| `/api/batch-enforce` | Batch authorization checks | `controllers/casbin_api.go:BatchEnforce` |
| `/api/get-policies` | Retrieve Casbin rules | `controllers/enforcer.go:GetPolicies` |
| `/api/get-filtered-policies` | Retrieve filtered Casbin rules | `controllers/enforcer.go:GetFilteredPolicies` |
| `/api/update-policy` | Update a Casbin rule | `controllers/enforcer.go:UpdatePolicy` |
| `/api/get-enforcers` | List configured enforcers | `controllers/enforcer.go:GetEnforcers` |
| `/api/add-enforcer` | Add a new enforcer | `controllers/enforcer.go:AddEnforcer` |
| `/api/update-enforcer` | Update an existing enforcer | `controllers/enforcer.go:UpdateEnforcer` |
| `/api/delete-enforcer` | Delete an enforcer | `controllers/enforcer.go:DeleteEnforcer` |

**Sources:** [controllers/casbin_api.go:36-170](), [controllers/casbin_api.go:182-272](), [controllers/enforcer.go:34-68](), [controllers/enforcer.go:107-119](), [controllers/enforcer.go:129-137](), [controllers/enforcer.go:148-157](), [controllers/enforcer.go:167-199](), [controllers/enforcer.go:209-226]()

---

