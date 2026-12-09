<!-- source: DeepWiki mcp.deepwiki.com · repo pachyderm/pachyderm · page 5 Authentication and Authorization · fetched 2026-11-28 -->

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/auth/auth.go](src/auth/auth.go)
- [src/auth/auth.pb.go](src/auth/auth.pb.go)
- [src/auth/auth.proto](src/auth/auth.proto)
- [src/client/transaction.gen.go](src/client/transaction.gen.go)
- [src/client/transaction.go](src/client/transaction.go)
- [src/internal/client/transaction.gen.go](src/internal/client/transaction.gen.go)
- [src/internal/middleware/auth/interceptor.go](src/internal/middleware/auth/interceptor.go)
- [src/internal/testpachd/mock_pachd.go](src/internal/testpachd/mock_pachd.go)
- [src/server/auth/cmds/cmds.go](src/server/auth/cmds/cmds.go)
- [src/server/auth/cmds/cmds_test.go](src/server/auth/cmds/cmds_test.go)
- [src/server/auth/server/api_server.go](src/server/auth/server/api_server.go)
- [src/server/auth/server/oidc.go](src/server/auth/server/oidc.go)
- [src/server/auth/server/roles.go](src/server/auth/server/roles.go)
- [src/server/auth/server/testing/admin_test.go](src/server/auth/server/testing/admin_test.go)
- [src/server/auth/server/testing/auth_test.go](src/server/auth/server/testing/auth_test.go)
- [src/server/auth/testing/auth.go](src/server/auth/testing/auth.go)

</details>



This document describes Pachyderm's authentication and authorization system, which controls access to Pachyderm resources and provides secure user identity management. The auth system is a critical component that ensures only authorized users can access specific resources within a Pachyderm cluster.

## System Architecture

The authentication and authorization system in Pachyderm consists of several key components that work together to secure the cluster.

```mermaid
graph TD
    subgraph "Client Side"
        Client["Client Applications"] -->|"Uses"| PachCTL["pachctl CLI"]
        PachCTL -->|"Auth Commands"| AuthAPI["Auth API"]
    end
    
    subgraph "Server Side"
        AuthAPI -->|"Requests"| APIServer["auth.APIServer"]
        APIServer -->|"Stores Auth Data"| Postgres[(PostgreSQL)]
        APIServer -->|"Stores OIDC States"| ETCD[(etcd)]
        APIServer -->|"Authenticates via"| OIDC["OIDC Provider"]
        
        GRPCInterceptor["Auth gRPC Interceptor"] -->|"Enforces"| Permissions["Permission Checks"]
        Permissions -->|"Consults"| APIServer
        
        APIServer -->|"Manages"| RoleBindings["Role Bindings"]
        APIServer -->|"Manages"| TokenManagement["Token Management"]
        APIServer -->|"Manages"| Groups["Group Membership"]
    end
    
    Client -->|"API Requests"| GRPCInterceptor
    GRPCInterceptor -->|"Allowed Requests"| Services["Pachyderm Services"]
```

**Sources:** 
- [src/server/auth/server/api_server.go:41-93](). Architecture of the apiServer struct
- [src/internal/middleware/auth/interceptor.go:1-89](). gRPC interceptor for auth enforcement
- [src/auth/auth.go:18-60](). User types and prefixes

## Authentication

Authentication is the process of verifying a user's identity. Pachyderm supports several authentication methods.

### User Types

Pachyderm recognizes different types of users, each with a specific prefix:

| Prefix | Type | Description |
|--------|------|-------------|
| `user:` | External User | User authenticated via an identity provider |
| `robot:` | Robot User | Automated user for programmatic access |
| `pipeline:` | Pipeline | A PPS pipeline with specific permissions |
| `pach:` | System User | Internal Pachyderm system user |
| `internal:` | Internal User | User for background tasks |
| `group:` | Group | A collection of users |

Special users include:
- `pach:root` - The root admin user created at auth activation

**Sources:**
- [src/auth/auth.go:18-59](). User prefix constants
- [src/server/auth/server/api_server.go:473-505](). Root user setup during activation 

### OIDC Authentication Flow

Pachyderm integrates with OpenID Connect (OIDC) providers for user authentication:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "pachctl CLI"
    participant AuthSvc as "Auth Service"
    participant OIDC as "OIDC Provider"
    participant ETCD as "etcd"
    
    User->>CLI: pachctl auth login
    CLI->>AuthSvc: GetOIDCLogin()
    AuthSvc->>ETCD: Store state token
    AuthSvc->>CLI: Return login URL and state
    CLI->>User: Display URL and open browser
    User->>OIDC: Authenticate with provider
    OIDC->>AuthSvc: Callback with auth code
    AuthSvc->>OIDC: Exchange code for token
    OIDC->>AuthSvc: Return ID token with claims
    AuthSvc->>ETCD: Store user email in session
    AuthSvc->>AuthSvc: Generate Pachyderm token
    User->>CLI: pachctl auth login continues
    CLI->>AuthSvc: Authenticate(oidc_state)
    AuthSvc->>CLI: Return Pachyderm token
    CLI->>User: Stores token in config
```

**Sources:**
- [src/server/auth/server/oidc.go:31-328](). OIDC authentication implementation
- [src/server/auth/cmds/cmds.go:30-52](). Client-side OIDC login process
- [src/server/auth/cmds/cmds.go:282-341](). Login command implementation

### Token Management

After authentication, users receive a token that they use for subsequent requests:

- **Auth Tokens**: Created during login or via `get-robot-token`
- **Token Storage**: Securely stored in PostgreSQL
- **Token Revocation**: Tokens can be revoked using `pachctl auth revoke`
- **Token Expiration**: Tokens can have optional TTL (Time-To-Live)

**Sources:**
- [src/server/auth/cmds/cmds.go:412-464](). Robot token generation
- [src/server/auth/cmds/cmds.go:466-517](). Token revocation
- [src/server/auth/server/api_server.go:578-644](). Token authentication

## Authorization

Authorization determines what actions authenticated users can perform on resources.

### Role-Based Access Control Model

Pachyderm implements role-based access control (RBAC):

```mermaid
graph TD
    subgraph "Authorization Model"
        Principal["Principal (user/robot/pipeline)"] -->|"Assigned to"| RoleBinding["Role Binding"]
        RoleBinding -->|"References"| Role["Role"]
        Role -->|"Contains"| Permissions["Permissions"]
        RoleBinding -->|"Applies to"| Resource["Resource"]
        Resource -->|"Types include"| ResourceTypes["Cluster/Project/Repo/etc."]
    end
```

**Sources:**
- [src/server/auth/server/roles.go:1-35](). Role definitions
- [src/auth/auth.go:60-118](). Role constants
- [src/server/auth/server/authorize.go](). Role authorization implementation

### Built-in Roles

Pachyderm provides several built-in roles:

| Role | Level | Description |
|------|-------|-------------|
| `clusterAdmin` | Cluster | Full access to all APIs |
| `repoOwner` | Repo | Read, write, and modify repo role bindings |
| `repoWriter` | Repo | Read from and write to a repo |
| `repoReader` | Repo | Read from a repo |
| `projectOwner` | Project | Manage project role bindings and delete resources |
| `projectWriter` | Project | Create resources in a project |
| `projectViewer` | Project | View resources in a project |
| `projectCreator` | Cluster | Create new projects |

**Sources:**
- [src/server/auth/server/roles.go:37-324](). Role definitions and permissions
- [src/auth/auth.go:60-118](). Role constant definitions

### Permissions

Permissions are fine-grained capabilities that control specific operations. Roles are composed of multiple permissions. The permission enum in the codebase defines over 100 specific permissions, such as:

- `REPO_READ` - Read access to repositories
- `REPO_WRITE` - Write access to repositories
- `CLUSTER_AUTH_ACTIVATE` - Ability to activate auth
- `PROJECT_MODIFY_BINDINGS` - Modify project role bindings

**Sources:**
- [src/auth/auth.proto:149-356](). Permission enum definition
- [src/internal/middleware/auth/interceptor.go:22-252](). Permission requirements for API endpoints

### Role Bindings

Role bindings associate principals with roles on specific resources:

```mermaid
graph TD
    subgraph "Role Binding Example"
        RB["Role Binding"] -->|"Resource"| Repo["Repository: myrepo"]
        RB -->|"Entries"| E1["Entry 1"]
        RB -->|"Entries"| E2["Entry 2"]
        E1 -->|"Principal"| P1["user:alice@example.com"]
        E1 -->|"Roles"| R1["repoOwner"]
        E2 -->|"Principal"| P2["robot:jenkins"]
        E2 -->|"Roles"| R2["repoWriter"]
    end
```

**Sources:**
- [src/auth/auth.proto:137-146](). RoleBinding message definition
- [src/server/auth/server/api_server.go:646-802](). Role binding evaluation logic

## Authorization Flow

When a client makes an API request, the authorization process follows this flow:

```mermaid
sequenceDiagram
    participant Client
    participant Interceptor as "Auth Interceptor"
    participant Auth as "Auth Service"
    
    Client->>Interceptor: API Request with Token
    Interceptor->>Auth: Extract token, authenticate user
    Auth->>Interceptor: Return user info if token valid
    Interceptor->>Auth: Authorize(user, resource, permission)
    
    Auth->>Auth: Check cluster role bindings
    alt Has required permission at cluster level
        Auth->>Interceptor: Authorized
    else Needs resource-level check
        Auth->>Auth: Check project role bindings (if applicable)
        Auth->>Auth: Check resource role bindings
        Auth->>Interceptor: Return authorization decision
    end
    
    Interceptor->>Client: Allow/deny request
```

**Sources:**
- [src/server/auth/server/api_server.go:646-689](). Role binding evaluation
- [src/server/auth/server/api_server.go:728-755](). Authorize implementation
- [src/internal/middleware/auth/interceptor.go:255-400](). gRPC interceptor logic

## Activating Authentication

The auth system starts in a deactivated state and must be explicitly activated. Upon activation, a root token is generated that grants admin access to the cluster.

```bash
# Basic activation
pachctl auth activate

# Activation with custom root token
pachctl auth activate --supply-root-token

# Activation with OIDC configuration
pachctl auth activate --issuer http://identity-provider:1658/ \
  --client-id pachd \
  --redirect http://pachyderm:30657/authorization-code/callback
```

**Sources:**
- [src/server/auth/cmds/cmds.go:64-240](). Auth activation command
- [src/server/auth/server/api_server.go:447-471](). Activate implementation

## Command Line Interface

The auth system is managed through the `pachctl auth` commands:

### Authentication Commands

```bash
# Log in to Pachyderm
pachctl auth login

# Show current user
pachctl auth whoami

# Create a robot token
pachctl auth get-robot-token myrobot

# Log out
pachctl auth logout
```

### Authorization Commands

```bash
# Check permissions on a repo
pachctl auth check repo myrepo

# Get role bindings for a repo
pachctl auth get repo myrepo

# Set role bindings for a repo
pachctl auth set repo myrepo repoWriter user:alice@example.com

# Check permissions on a project
pachctl auth check project myproject

# Get role bindings for a project
pachctl auth get project myproject

# Set role bindings for a project
pachctl auth set project myproject projectWriter user:bob@example.com
```

**Sources:**
- [src/server/auth/cmds/cmds.go:282-341](). Login command
- [src/server/auth/cmds/cmds.go:386-410](). Whoami command
- [src/server/auth/cmds/cmds.go:577-647](). Check repo command
- [src/server/auth/cmds/cmds.go:616-647](). Set repo role binding command
- [src/server/auth/cmds/cmds.go:649-676](). Get repo role binding command

## Group Management

Pachyderm supports user groups for simplified permission management:

```bash
# Get groups for current user
pachctl auth get-groups

# Get groups for a specific user
pachctl auth get-groups user:alice@example.com
```

OIDC identity providers can automatically populate group membership based on claims in the ID token.

**Sources:**
- [src/server/auth/cmds/cmds.go:519-551](). Get groups command
- [src/server/auth/server/oidc.go:369-370](). Syncing group membership from ID token
- [src/server/auth/server/api_server.go:400-404](). Group membership implementation

## Integration with Pachyderm Components

The auth system integrates with other Pachyderm components:

1. **PFS (Pachyderm File System)**: Controls access to repositories and files
2. **PPS (Pipeline Processing System)**: Manages pipeline permissions
3. **Transactions**: Supports auth operations as part of atomic transactions

**Sources:**
- [src/client/transaction.go:230-266](). Auth client in transaction builder
- [src/server/auth/server/api_server.go:929-982](). Auth integration with pipelines
- [src/server/auth/server/api_server.go:157-195](). Auth bootstrap environment

## Conclusion

Pachyderm's authentication and authorization system provides a robust security layer for controlling access to resources. The system supports OIDC-based authentication, role-based access control, and fine-grained permissions, making it suitable for enterprise deployments with complex security requirements.

For more advanced use cases and enterprise features, see the Enterprise documentation.

---

