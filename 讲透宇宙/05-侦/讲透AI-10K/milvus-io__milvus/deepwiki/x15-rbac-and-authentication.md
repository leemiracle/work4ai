<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page RBAC and Authentication · fetched 2026-11-19 -->

# RBAC and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/metastore/kv/datacoord/constant.go](internal/metastore/kv/datacoord/constant.go)
- [internal/metastore/kv/rootcoord/kv_catalog.go](internal/metastore/kv/rootcoord/kv_catalog.go)
- [internal/metastore/kv/rootcoord/kv_catalog_test.go](internal/metastore/kv/rootcoord/kv_catalog_test.go)
- [internal/metastore/mocks/mock_datacoord_catalog.go](internal/metastore/mocks/mock_datacoord_catalog.go)
- [internal/metastore/mocks/mock_rootcoord_catalog.go](internal/metastore/mocks/mock_rootcoord_catalog.go)
- [internal/proxy/authentication_interceptor.go](internal/proxy/authentication_interceptor.go)
- [internal/proxy/authentication_interceptor_test.go](internal/proxy/authentication_interceptor_test.go)
- [internal/proxy/hook_interceptor.go](internal/proxy/hook_interceptor.go)
- [internal/proxy/hook_interceptor_test.go](internal/proxy/hook_interceptor_test.go)
- [internal/proxy/privilege_interceptor.go](internal/proxy/privilege_interceptor.go)
- [internal/proxy/privilege_interceptor_test.go](internal/proxy/privilege_interceptor_test.go)
- [internal/rootcoord/broker.go](internal/rootcoord/broker.go)
- [internal/rootcoord/broker_test.go](internal/rootcoord/broker_test.go)
- [internal/rootcoord/meta_table.go](internal/rootcoord/meta_table.go)
- [internal/rootcoord/meta_table_test.go](internal/rootcoord/meta_table_test.go)
- [internal/rootcoord/mock_test.go](internal/rootcoord/mock_test.go)
- [internal/rootcoord/mocks/meta_table.go](internal/rootcoord/mocks/meta_table.go)
- [internal/rootcoord/root_coord.go](internal/rootcoord/root_coord.go)
- [internal/rootcoord/root_coord_test.go](internal/rootcoord/root_coord_test.go)
- [internal/util/hookutil/constant.go](internal/util/hookutil/constant.go)
- [internal/util/hookutil/default.go](internal/util/hookutil/default.go)
- [internal/util/hookutil/hook.go](internal/util/hookutil/hook.go)
- [internal/util/hookutil/hook_test.go](internal/util/hookutil/hook_test.go)
- [pkg/util/constant.go](pkg/util/constant.go)
- [pkg/util/funcutil/policy.go](pkg/util/funcutil/policy.go)

</details>



## Purpose and Scope

This document describes Milvus's Role-Based Access Control (RBAC) and authentication system, which provides user credential management, role-based permissions, and privilege enforcement across the cluster. The system is managed by `RootCoord` and enforced by `Proxy` nodes through a set of gRPC and stream interceptors.

For information about Proxy's request validation, see [Proxy Service](#2.1). For metadata storage architecture, see [Metadata Table and Catalog](#2.2.1).

---

## System Overview

The RBAC and authentication system consists of three main subsystems:
1. **Credential Management**: User authentication with encrypted passwords (`internalpb.CredentialInfo`).
2. **Role Management**: User-to-role assignments with default (`admin`, `public`) and custom roles.
3. **Privilege Management**: Fine-grained permissions on database objects, objects privileges, and privilege groups.

**Milvus Access Control Flow**
```mermaid
graph TB
    subgraph "Client Layer"
        Client["Client with Credentials"]
    end
    
    subgraph "Proxy Interceptors [internal/proxy/]"
        AuthInt["AuthenticationInterceptor<br/>Verify Credentials"]
        PrivInt["PrivilegeInterceptor<br/>Check Enforcer"]
        HookInt["HookInterceptor<br/>External Extension"]
    end
    
    subgraph "RootCoord [internal/rootcoord/root_coord.go]"
        MetaTable["MetaTable<br/>IMetaTable Interface"]
        Catalog["Catalog<br/>RootCoordCatalog"]
    end
    
    subgraph "Storage"
        Etcd["Etcd/TiKV<br/>KV Store"]
    end
    
    Client --> AuthInt
    AuthInt --> PrivInt
    PrivInt --> HookInt
    HookInt --> MetaTable
    MetaTable --> Catalog
    Catalog --> Etcd
```

**Sources:** `[internal/rootcoord/root_coord.go:132-180]()`, `[internal/proxy/privilege_interceptor.go:43-57]()`, `[internal/proxy/authentication_interceptor.go:64-81]()`

---

## Credential Management

### Credential Data Model

User credentials consist of a username, encrypted password, and a timetick for versioning. The `internalpb.CredentialInfo` structure is the primary exchange format managed within `RootCoord` and stored via the catalog layer.

| Field | Type | Description |
|-------|------|-------------|
| `Username` | `string` | Unique user identifier |
| `Sha256Password` | `string` | SHA256-encrypted password |
| `Tenant` | `string` | Multi-tenancy identifier (default: `""`) |
| `TimeTick` | `uint64` | Version timestamp for idempotency |

**Sources:** `[pkg/util/constant.go:50-58]()`, `[internal/metastore/kv/rootcoord/kv_catalog.go:131-139]()`

### Credential Operations Flow

Milvus uses persistence and broadcast mechanisms to ensure all components synchronize credential updates when a user is created, altered, or dropped.

**Credential Mutation Flow**
```mermaid
sequenceDiagram
    participant Client
    participant Proxy
    participant RootCoord as "RootCoord (Core)"
    participant MetaTable as "IMetaTable"
    participant Catalog as "Catalog"
    
    Client->>Proxy: Alter/Drop User Request
    Proxy->>RootCoord: RPC Request
    RootCoord->>MetaTable: Check and Apply Credential
    MetaTable->>Catalog: Txn Save / Remove
    Catalog->>RootCoord: Persist KV in Etcd/TiKV
    MetaTable->>MetaTable: Update Local Metadata Cache
```

**Key Implementation Details:**
- **Timetick-based Idempotency**: Operations with lower timeticks than the stored state are ignored to prevent race conditions during concurrent modifications.
- **Persistence**: Credentials are saved via the `Catalog` using `kc.Txn.Save` (`[internal/metastore/kv/rootcoord/kv_catalog.go:138-138]()`).

**Sources:** `[internal/rootcoord/meta_table.go:88-126]()`, `[internal/metastore/kv/rootcoord/kv_catalog.go:131-154]()`

---

## Privilege Enforcement Interceptors

Milvus implements RBAC enforcement at the Proxy layer using unary and stream gRPC interceptors.

### Authentication Interceptor
The `GrpcAuthInterceptor` and `AuthenticationInterceptorWithMetaCache` verify user identity by checking credentials against the metadata cache or handling API keys (`[internal/proxy/authentication_interceptor.go:64-81]`, `[internal/proxy/authentication_interceptor.go:88-141]()`). If `AuthorizationEnabled` is set to true, it extracts tokens from incoming gRPC metadata (`[internal/proxy/authentication_interceptor.go:100-106]()`).

### Privilege Interceptor
The `PrivilegeInterceptor` is the core of the RBAC authorization pipeline:
1. **Resolution**: Resolves database names from the request context (`[internal/proxy/privilege_interceptor.go:105-105]()`).
2. **Alias Resolution**: Optionally resolves collection aliases to physical collection names for permission checks (`[internal/proxy/privilege_interceptor.go:130-139]()`).
3. **Enforcement**: Verifies if the resolved user roles possess the required object privilege (`[internal/proxy/privilege_interceptor.go:82-88]()`).

### Hook Interceptor
Integrates external extensions via callback hooks to report authorization actions and telemetry (`[internal/proxy/privilege_interceptor.go:50-52]()`).

**Sources:** `[internal/proxy/privilege_interceptor.go:43-57]()`, `[internal/proxy/privilege_interceptor.go:59-139]()`, `[internal/proxy/authentication_interceptor.go:64-141]()`

---

## Role and Privilege Model

### System Roles
Milvus defines built-in roles in `pkg/util/constant.go`:
- `admin`: Full cluster-wide administrative privileges (`[pkg/util/constant.go:53-53]()`).
- `public`: Default base role assigned to all connections (`[pkg/util/constant.go:54-54]()`).

### Object Privileges
Privileges are categorized by object types (`ObjectType_Collection`, `ObjectType_Global`, `ObjectType_Database`). For instance, `ObjectType_Collection` supports operations such as `PrivilegeLoad`, `PrivilegeSearch`, `PrivilegeInsert`, and `PrivilegeDelete` (`[pkg/util/constant.go:88-127]()`).

**Sources:** `[pkg/util/constant.go:52-59]`, `[pkg/util/constant.go:88-149]()`

---

## Storage Architecture

### Key Schema in Metastore
Metadata is persisted in a KV store (Etcd or TiKV) via the `Catalog` abstraction (`[internal/metastore/kv/rootcoord/kv_catalog.go:44-53]()`).

| Metadata Type | Key Builder / Prefix |
|-------|------|
| Databases | `BuildDatabaseKey(dbID)` (`[internal/metastore/kv/rootcoord/kv_catalog.go:132-132]()`) |
| Collections | `BuildCollectionKey(dbID, collectionID)` (`[internal/metastore/kv/rootcoord/kv_catalog.go:55-60]()`) |
| Partitions | `BuildPartitionKey(collectionID, partitionID)` (`[internal/metastore/kv/rootcoord/kv_catalog.go:66-68]()`) |
| Aliases | `BuildAliasKeyWithDB(dbID, aliasName)` (`[internal/metastore/kv/rootcoord/kv_catalog.go:102-108]()`) |

**Sources:** `[internal/metastore/kv/rootcoord/kv_catalog.go:44-115]()`, `[internal/metastore/kv/rootcoord/kv_catalog.go:131-154]()`

---

## MetaTable Interface

The `IMetaTable` interface defines the contract for RBAC, users, roles, and metadata operations within `RootCoord` (`[internal/rootcoord/meta_table.go:88-126]()`).

**Key Interface Methods:**
- `AddCredential(ctx, credInfo)`: Registers a user credential (`[internal/rootcoord/mock_test.go:87-87]()`).
- `GetCredential(ctx, username)`: Retrieves user credentials (`[internal/rootcoord/mock_test.go:88-88]()`).
- `OperatePrivilege(ctx, tenant, entity, operateType)`: Grants or revokes privileges (`[internal/rootcoord/mock_test.go:97-97]()`).
- `CreatePrivilegeGroup(ctx, groupName)`: Creates custom privilege groups (`[internal/rootcoord/mock_test.go:104-104]()`).

**Sources:** `[internal/rootcoord/meta_table.go:76-126]`, `[internal/rootcoord/mock_test.go:64-107]()`

---

