<!-- source: DeepWiki mcp.deepwiki.com · repo harness/harness · page 8 Authentication and Authorization · fetched 2026-11-13 -->

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [app/api/auth/infraprovider.go](app/api/auth/infraprovider.go)
- [app/api/controller/infraprovider/create_config.go](app/api/controller/infraprovider/create_config.go)
- [app/api/controller/infraprovider/delete_config.go](app/api/controller/infraprovider/delete_config.go)
- [app/api/controller/infraprovider/delete_resource.go](app/api/controller/infraprovider/delete_resource.go)
- [app/api/controller/infraprovider/find.go](app/api/controller/infraprovider/find.go)
- [app/api/controller/infraprovider/list.go](app/api/controller/infraprovider/list.go)
- [app/api/handler/infraprovider/delete.go](app/api/handler/infraprovider/delete.go)
- [app/api/handler/space/events.go](app/api/handler/space/events.go)
- [app/api/handler/space/list_infraproviders.go](app/api/handler/space/list_infraproviders.go)
- [app/api/handler/user/delete_favorite.go](app/api/handler/user/delete_favorite.go)
- [app/api/request/context.go](app/api/request/context.go)
- [app/api/request/favorite.go](app/api/request/favorite.go)
- [app/services/infraprovider/create_config.go](app/services/infraprovider/create_config.go)
- [app/services/infraprovider/delete_config.go](app/services/infraprovider/delete_config.go)
- [app/services/infraprovider/delete_resource.go](app/services/infraprovider/delete_resource.go)
- [app/services/infraprovider/update_config.go](app/services/infraprovider/update_config.go)
- [ssh/log.go](ssh/log.go)
- [ssh/middleware.go](ssh/middleware.go)
- [ssh/server.go](ssh/server.go)
- [ssh/wire.go](ssh/wire.go)
- [types/enum/membership_role.go](types/enum/membership_role.go)
- [types/enum/permission.go](types/enum/permission.go)
- [types/enum/resource.go](types/enum/resource.go)
- [web/src/components/FavoriteStar/FavoriteStar.tsx](web/src/components/FavoriteStar/FavoriteStar.tsx)

</details>



## Purpose and Scope

This document describes the authentication and authorization mechanisms in the Harness Gitness platform. Authentication (`authn`) verifies the identity of users and services, while authorization (`authz`) determines what actions authenticated principals can perform on resources.

For detailed implementation details, see the following child pages:
- [Authentication Flow](#8.1) — Detailed explanation of JWT, session management, and SSH key authentication.
- [Authorization and RBAC](#8.2) — Deep dive into the permission model, resource hierarchy, and access control enforcement.

---

## System Architecture

The authentication and authorization system is built around several core components that work together to secure access to resources. The `JWTAuthenticator` is the primary entry point for HTTP requests, while the `Authorizer` handles permission checks against the hierarchical space model. For SSH-based Git operations, a dedicated SSH server handles public key verification.

### Auth Layer Components

```mermaid
graph TB
    subgraph "Authentication Layer"
        JWTAuth["JWTAuthenticator<br/>app/auth/authn/jwt.go"]
        SSHServer["ssh.Server<br/>ssh/server.go"]
        Extract["extractToken()<br/>Headers/Cookies/Query"]
        PKHandler["publicKeyHandler<br/>ssh/server.go"]
    end
    
    subgraph "Authorization Layer"
        Authz["Authorizer<br/>app/auth/authz"]
        RBAC["MembershipRole<br/>types/enum/membership_role.go"]
        Perms["Permission Enums<br/>types/enum/permission.go"]
    end
    
    subgraph "Storage & Context"
        PrincipalStore["store.PrincipalStore"]
        Session["auth.Session"]
    end
    
    JWTAuth --> Extract
    SSHServer --> PKHandler
    Extract --> PrincipalStore
    PKHandler --> PrincipalStore
    PrincipalStore --> Session
    Session --> Authz
    Authz --> RBAC
    RBAC --> Perms
```

**Sources:** [app/auth/authn/jwt.go:42-61](), [types/enum/permission.go:18-20](), [types/enum/membership_role.go:20-31](), [ssh/server.go:88-108]()

---

## Authentication Flow

Authentication in Gitness is primarily handled via JSON Web Tokens (JWT) for HTTP and Public Key authentication for SSH. The `JWTAuthenticator` extracts tokens from the `Authorization` header (Bearer or Basic), cookies, or query parameters.

### Key Authentication Entities

| Entity | Role | Location |
|---|---|---|
| `JWTAuthenticator` | Main logic for parsing and verifying JWTs. | [app/auth/authn/jwt.go:42]() |
| `extractToken` | Helper to find tokens in request headers or cookies. | [app/auth/authn/jwt.go:174]() |
| `ssh.Server` | Handles SSH connections for Git operations (clone/push/pull). | [ssh/server.go:88]() |
| `publicKeyHandler` | Verifies SSH keys against the `publickey.SSHAuthService`. | [ssh/server.go:150-153]() |
| `GitBasicAuth` | Renders the `WWW-Authenticate` header for Git CLI clients. | [app/api/render/render.go:143]() |

For more details on token stores and SSH authentication, see [Authentication Flow](#8.1).

**Sources:** [app/auth/authn/jwt.go:63-129](), [ssh/server.go:137-177](), [app/api/render/render.go:143-147]()

---

## Authorization and RBAC

Gitness uses a Role-Based Access Control (RBAC) system where permissions are assigned to roles, and roles are assigned to principals within a specific space or repository.

### Permission and Resource Model

Permissions are defined as string constants in `types/enum/permission.go` and are grouped by `ResourceType`.

```mermaid
graph LR
    subgraph "ResourceType Enum<br/>types/enum/resource.go"
        RT_Space["ResourceTypeSpace"]
        RT_Repo["ResourceTypeRepo"]
        RT_Infra["ResourceTypeInfraProvider"]
    end

    subgraph "Permission Enum<br/>types/enum/permission.go"
        P_View["PermissionRepoView"]
        P_Push["PermissionRepoPush"]
        P_InfraView["PermissionInfraProviderView"]
    end

    subgraph "RBAC Roles<br/>types/enum/membership_role.go"
        Role_Reader["MembershipRoleReader"]
        Role_Contrib["MembershipRoleContributor"]
        Role_Owner["MembershipRoleSpaceOwner"]
    end

    RT_Repo --> P_View
    RT_Repo --> P_Push
    RT_Infra --> P_InfraView
    Role_Reader --> P_View
    Role_Contrib --> P_Push
    Role_Owner --> P_InfraView
```

**Sources:** [types/enum/permission.go:20-158](), [types/enum/resource.go:20-34](), [types/enum/membership_role.go:140-144]()

### Membership Roles

Roles define a collection of permissions. For example, the `contributor` role includes permissions to push code and review pull requests, while the `reader` role is restricted to viewing.

| Role | Primary Permissions |
|---|---|
| `reader` | `repo_view`, `space_view`, `pipeline_view`, `infraprovider_view` |
| `contributor` | All `reader` + `repo_push`, `repo_review`, `gitspace_create` |
| `executor` | All `reader` + `pipeline_execute`, `secret_access`, `gitspace_use` |
| `space_owner` | Full administrative control, including `space_delete` and `repo_create`. |

**Sources:** [types/enum/membership_role.go:33-114](), [types/enum/membership_role.go:124-137]()

### Enforcement Pattern

Controllers enforce authorization by calling the `authorizer` before executing business logic. A common pattern is using helper functions in the `apiauth` package.

**Example: InfraProvider Check**
In `infraprovider.Controller`, the `List` method explicitly checks for `enum.PermissionInfraProviderView` using `apiauth.CheckInfraProvider`.

```go
// Example enforcement in app/api/controller/infraprovider/list.go
err = apiauth.CheckInfraProvider(ctx, c.authorizer, session, space.Path, "", enum.PermissionInfraProviderView)
```

**Sources:** [app/api/controller/infraprovider/list.go:37-40](), [app/api/auth/infraprovider.go:21-23](), [app/api/controller/infraprovider/delete_config.go:36-39]()

For more details on the hierarchy and specific enforcement patterns, see [Authorization and RBAC](#8.2).

---

