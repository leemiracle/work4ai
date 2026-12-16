<!-- source: DeepWiki mcp.deepwiki.com · repo apple/foundationdb · page 9 Multi-tenancy and Metacluster · fetched 2026-11-19 -->

# Multi-tenancy and Metacluster

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/sphinx/source/api-general.rst](documentation/sphinx/source/api-general.rst)
- [documentation/sphinx/source/api-reference.rst](documentation/sphinx/source/api-reference.rst)
- [documentation/sphinx/source/api-version-upgrade-guide.rst](documentation/sphinx/source/api-version-upgrade-guide.rst)
- [documentation/sphinx/source/getting-started-linux.rst](documentation/sphinx/source/getting-started-linux.rst)
- [documentation/sphinx/source/getting-started-mac.rst](documentation/sphinx/source/getting-started-mac.rst)
- [documentation/sphinx/source/special-keys.rst](documentation/sphinx/source/special-keys.rst)
- [fdbclient/SystemData.cpp](fdbclient/SystemData.cpp)
- [fdbclient/include/fdbclient/SystemData.h](fdbclient/include/fdbclient/SystemData.h)

</details>



This page provides a high-level overview of FoundationDB's multi-tenancy and metacluster features. Multi-tenancy allows a single physical database to be securely partitioned into isolated tenant subspaces, while metacluster enables the management of multiple physical clusters as a single logical unit.

For detailed information on tenant creation, keyspace prefixing, and tenant-aware transactions, see [Tenant Management](#9.1).
For an in-depth explanation of the management cluster, data clusters, and tenant group distribution, see [Metacluster Architecture](#9.2).

## Multi-tenancy Overview

FoundationDB's multi-tenancy system partitions the keyspace to provide logical isolation between different tenants' data. Each tenant is assigned a unique prefix that is automatically prepended to all keys in transactions performed under that tenant's context. This ensures that applications operating within a tenant context only interact with their own data.

## Tenant Key Prefixing Architecture

```mermaid
flowchart TD
    subgraph "Logical View"
        T1["Tenant 1"]
        T2["Tenant 2"]
        T3["Tenant 3"]
    end
    
    subgraph "Physical Storage"
        KS["FDB Keyspace"]
        subgraph "Tenant Prefixes"
            P1["Prefix 1 (8 bytes)"]
            P2["Prefix 2 (8 bytes)"]
            P3["Prefix 3 (8 bytes)"]
        end
    end
    
    T1 --> P1
    T2 --> P2 
    T3 --> P3
    
    P1 -.-> KS
    P2 -.-> KS
    P3 -.-> KS
```

Sources:
- [fdbclient/include/fdbclient/Tenant.h:32-55]()
- [fdbclient/Tenant.cpp:32-55]()

### Tenant Data Model

Each tenant in FoundationDB is assigned:

1.  A unique 64-bit tenant ID.
2.  An 8-byte prefix derived from the tenant ID.
3.  A human-readable name.
4.  Optional metadata such as tenant group assignment.

When a client operates within a tenant context, the tenant prefix is automatically prepended to all keys, creating logical isolation without requiring application code changes. For more details, see [Tenant Management](#9.1).

## Tenant Data Model

```mermaid
classDiagram
    direction LR
    class TenantMapEntry {
        int64_t id
        Key prefix
        TenantName tenantName
        TenantLockState lockState
        Optional~UID~ tenantLockId
        Optional~TenantGroupName~ tenantGroup
        int64_t configurationSequenceNum
        +setId(int64_t id)
        +configure(StringRef param, Value value)
        +toJson()
        +matchesConfiguration(TenantMapEntry)
    }
    
    class TenantGroupEntry {
        +toJson()
    }
    
    class MetaclusterTenantMapEntry {
        TenantState tenantState
        ClusterName assignedCluster
        +fromTenantMapEntry(TenantMapEntry)
    }
    
    TenantMapEntry <|-- MetaclusterTenantMapEntry
    TenantMapEntry "many" --> "0..1" TenantGroupEntry : "grouped in"
```

Sources:
- [fdbclient/include/fdbclient/Tenant.h:77-118]()
- [fdbclient/Tenant.cpp:114-152]()
- [fdbclient/include/metacluster/Metacluster.h]()

## Metacluster Architecture

A metacluster consists of a management cluster and one or more data clusters. The management cluster stores metadata about tenants and orchestrates operations across data clusters, while data clusters store the actual tenant data. This architecture allows for scaling and managing a large number of tenants across multiple physical FoundationDB clusters. For more details, see [Metacluster Architecture](#9.2).

## Metacluster Architecture Overview

```mermaid
flowchart TD
    MC["Management Cluster"]
    subgraph "Data Clusters"
        DC1["Data Cluster A"]
        DC2["Data Cluster B"]
        DC3["Data Cluster C"]
    end
    
    subgraph "Management Functions"
        MD["MetaclusterMetadata"]
        TM["TenantManagement"]
        RA["ResourceAllocation"]
    end
    
    MC --> MD
    MC --> TM
    MC --> RA
    
    TM --> DC1
    TM --> DC2
    TM --> DC3
    
    subgraph "Tenant Data"
        T1["Tenant 1"]
        T2["Tenant 2"]
        T3["Tenant 3"]
        T4["Tenant 4"]
        T5["Tenant 5"]
    end
    
    DC1 --> T1
    DC1 --> T2
    DC2 --> T3
    DC3 --> T4
    DC3 --> T5
```

Sources:
- [fdbclient/include/metacluster/Metacluster.h]()
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:46-92]()
- [fdbclient/include/fdbclient/TenantManagement.actor.h:40-54]()

### Key Components

1.  **Management Cluster**: Stores metadata about the metacluster, including tenant information and assignments.
2.  **Data Clusters**: Store the actual tenant data and maintain local metadata about the tenants they host.
3.  **Tenant Groups**: Allow for logical grouping of tenants, ensuring related tenants are placed on the same data cluster.

## Tenant Identifiers and Prefixes

Each tenant in FoundationDB is identified by:

1.  **Tenant Name**: A human-readable identifier.
2.  **Tenant ID**: A 64-bit identifier that determines the tenant's key prefix.
3.  **Tenant Prefix**: An 8-byte prefix derived from the tenant ID.

In a metacluster setup, the tenant ID contains a prefix (first 16 bits) that identifies the metacluster, allowing for tenant ID reuse across different metaclusters.

## Tenant ID and Key Structure

```mermaid
graph LR
    subgraph "Tenant ID Structure"
        direction TB
        idspace["Tenant ID (64 bits)"]
        prefix["Metacluster Prefix<br>(16 bits)"]
        tenantID["Tenant-specific ID<br>(48 bits)"]
        
        idspace --- prefix
        idspace --- tenantID
    end
    
    subgraph "Key Structure"
        direction TB
        key["Complete Key"]
        tenantPrefix["Tenant Prefix<br>(8 bytes)"]
        userKey["User Key"]
        
        key --- tenantPrefix
        key --- userKey
    end
    
    idspace --> tenantPrefix
```

Sources:
- [fdbclient/include/fdbclient/TenantManagement.actor.h:43-54]()
- [fdbclient/Tenant.cpp:32-55]()
- [fdbclient/include/fdbclient/Tenant.h:32-55]()

## Key Concepts

### Tenant Isolation

Tenants provide logical isolation through key prefixing. Each tenant's data is stored under a unique 8-byte prefix derived from its tenant ID. This ensures that:

1.  Tenants cannot access each other's data.
2.  Tenant data is contiguous within the keyspace.
3.  Operations within a tenant are isolated from other tenants.

### Tenant Groups

Tenant groups allow related tenants to be placed on the same data cluster within a metacluster. This is useful for:

1.  Ensuring data locality for related tenants.
2.  Managing capacity across data clusters.
3.  Allocating resources to groups of related tenants.

### Tenant Management System

The tenant management system is responsible for:

1.  **Creating and deleting tenants**: Allocating tenant IDs and maintaining metadata.
2.  **Tenant configuration**: Managing tenant settings and group membership.
3.  **Tenant assignment**: Placing tenants on appropriate data clusters in a metacluster.
4.  **Capacity management**: Ensuring clusters don't exceed their tenant limits.

## Tenant Management System Architecture

```mermaid
flowchart TD
    subgraph "API Layer"
        direction TB
        TenantAPI["TenantAPI"]
        MetaclusterAPI["MetaclusterAPI"]
        SpecialKeys["TenantSpecialKeys"]
    end
    
    subgraph "Metadata Layer"
        direction TB
        TMeta["TenantMetadata"]
        MMeta["MetaclusterMetadata"]
    end
    
    subgraph "Storage Layer"
        direction TB
        tnmap["tenantMap()"]
        tnidx["tenantNameIndex()"]
        tngrp["tenantGroupMap()"]
        tncount["tenantCount()"]
        mcreg["metaclusterRegistration()"]
        dcmeta["dataClusterMetadata()"]
    end
    
    TenantAPI --> TMeta
    MetaclusterAPI --> MMeta
    MetaclusterAPI --> TenantAPI
    SpecialKeys --> TenantAPI
    
    TMeta --> tnmap
    TMeta --> tnidx
    TMeta --> tngrp
    TMeta --> tncount
    
    MMeta --> mcreg
    MMeta --> dcmeta
```

Sources:
- [fdbclient/include/fdbclient/TenantManagement.actor.h:40-185]()
- [fdbclient/include/fdbclient/Tenant.h:200-240]()
- [fdbclient/include/fdbclient/TenantSpecialKeys.actor.h:39-68]()
- [fdbclient/include/metacluster/Metacluster.h]()

## Managing Tenants

For detailed information on tenant management operations, see [Tenant Management](#9.1).

### Tenant Creation

Creating a tenant involves:

1.  Allocating a unique tenant ID.
2.  Creating a tenant entry in the tenant map.
3.  For metaclusters, assigning the tenant to a data cluster.
4.  Setting up any tenant group relationships.

## Tenant Creation Flow

```mermaid
sequenceDiagram
    participant Client
    participant TenantAPI["TenantAPI"]
    participant MetaDB["Management DB (metacluster)"]
    participant DataDB["Data Cluster DB"]
    
    alt Standalone Mode
        Client->>TenantAPI: createTenant(name, config)
        TenantAPI->>TenantAPI: getNextTenantId()
        TenantAPI->>TenantAPI: createTenantTransaction()
        Note over TenantAPI: Set tenant map entry<br>Set tenant name index<br>Update tenant count
        TenantAPI-->>Client: TenantMapEntry
    else Metacluster Mode
        Client->>MetaDB: createTenant(name, config)
        MetaDB->>MetaDB: Select target cluster
        Note over MetaDB: Based on tenant group<br>and cluster capacity
        MetaDB->>MetaDB: Reserve tenant ID
        MetaDB->>DataDB: Register tenant
        DataDB->>DataDB: createTenantTransaction()
        DataDB-->>MetaDB: Success
        MetaDB->>MetaDB: Mark tenant READY
        MetaDB-->>Client: Success
    end
```

Sources:
- [fdbclient/include/fdbclient/TenantManagement.actor.h:267-324]()
- [fdbclient/include/fdbclient/TenantSpecialKeys.actor.h:107-171]()
- [fdbserver/workloads/TenantManagementWorkload.actor.cpp:353-410]()

### Tenant Configuration

Tenants can be configured with:

1.  **Tenant Groups**: For logical grouping and co-location.
2.  **Lock State**: For managing access control (unlocked, read-only, locked).
3.  **In a metacluster**: Assignment to specific data clusters.

```
Transaction flow for configuring a tenant:
1. Retrieve current tenant entry
2. Apply configuration changes
3. Update tenant map with new configuration
4. Update tenant group mappings if necessary
```

Sources:
- [fdbclient/Tenant.cpp:148-162]()
- [fdbclient/include/fdbclient/TenantManagement.actor.h:484-487]()
- [fdbclient/include/fdbclient/TenantSpecialKeys.actor.h:177-196]()

### Tenant Deletion

Deleting a tenant:
1.  Verifies the tenant is empty (contains no data).
2.  Removes tenant mappings from the metadata.
3.  Creates a tombstone record to prevent ID reuse.
4.  In metaclusters, updates both management and data clusters.

Sources:
- [fdbclient/include/fdbclient/TenantManagement.actor.h:384-437]()
- [fdbclient/include/fdbclient/TenantSpecialKeys.actor.h:215-240]()

## Metacluster Management

For detailed information on metacluster management operations, see [Metacluster Architecture](#9.2).

### Creating a Metacluster

Creating a metacluster involves:

1.  Setting a unique tenant ID prefix for the metacluster.
2.  Configuring the management cluster.
3.  Setting up metacluster metadata.

```
Metacluster creation process:
1. Verify cluster is not already part of a metacluster
2. Ensure the tenant mode is appropriately set
3. Set up metacluster registration entry
4. Initialize the tenant ID prefix
```

Sources:
- [fdbclient/metacluster/Metacluster.actor.cpp]()
- [fdbcli/MetaclusterCommands.actor.cpp:111-136]()

### Managing Data Clusters

In a metacluster, operations include:

1.  **Registering data clusters**: Adding clusters to the metacluster.
2.  **Configuring clusters**: Setting capacity limits and tenant assignment policies.
3.  **Removing clusters**: Detaching clusters from the metacluster.
4.  **Restoring clusters**: Bringing back clusters after failure.

## Metacluster Management Operations

```mermaid
sequenceDiagram
    participant Admin
    participant MgmtAPI["MetaclusterAPI"]
    participant MgmtDB["Management Cluster"]
    participant DataDB["Data Cluster"]
    
    alt Register Cluster
        Admin->>MgmtAPI: registerCluster(name, connStr, config)
        MgmtAPI->>MgmtDB: Create DataClusterEntry
        Note over MgmtDB: Store capacity settings<br>Set autoTenantAssignment
        MgmtAPI->>DataDB: Set MetaclusterRegistrationEntry
        Note over DataDB: Set clusterType=METACLUSTER_DATA
        MgmtAPI-->>Admin: Success
    else Remove Cluster
        Admin->>MgmtAPI: removeCluster(name, force)
        MgmtAPI->>MgmtDB: Check cluster is empty (if !force)
        MgmtAPI->>MgmtDB: Remove cluster metadata
        MgmtAPI->>DataDB: Remove metacluster registration
        Note over DataDB: Clear MetaclusterRegistrationEntry
        MgmtAPI-->>Admin: Success
    else Configure Cluster
        Admin->>MgmtAPI: configureCluster(name, config)
        MgmtAPI->>MgmtDB: Update DataClusterEntry
        Note over MgmtDB: Update capacity<br>Update autoTenantAssignment
        MgmtAPI-->>Admin: Success
    end
```

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:394-585]()
- [fdbclient/metacluster/Metacluster.actor.cpp]()
- [fdbcli/MetaclusterCommands.actor.cpp:152-230]()

### Tenant Assignment and Management

In a metacluster, the management cluster handles:

1.  **Tenant placement**: Deciding which data cluster receives a tenant.
2.  **Tenant capacity management**: Ensuring clusters don't exceed tenant limits.
3.  **Tenant group co-location**: Keeping related tenants together.
4.  **Cross-cluster operations**: Managing tenants across multiple clusters.

When creating a tenant in a metacluster:

```
1. Management cluster selects a target data cluster
   - Based on tenant group (tenants in same group go to same cluster)
   - Based on capacity and assignment policy
2. Management cluster creates tenant metadata
3. Management cluster registers tenant with data cluster
4. Data cluster creates local tenant entry
```

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:52-92]()
- [fdbcli/TenantCommands.actor.cpp:217-227]()

## Multi-Tenancy Implementation Details

### Tenant State Storage

Tenant metadata is stored in special system keys with the following structure:

| Metadata Type | Method | Prefix | Purpose |
|---------------|--------|--------|---------|
| Tenant Map | `tenantMap()` | `\xff/tenant/map/` | Maps tenant IDs to tenant entries |
| Tenant Name Index | `tenantNameIndex()` | `\xff/tenant/nameIndex/` | Maps tenant names to IDs |
| Last Tenant ID | `lastTenantId()` | `\xff/tenant/lastId` | Tracks last used tenant ID |
| Tenant Count | `tenantCount()` | `\xff/tenant/count` | Tracks total tenant count |
| Tenant Group Map | `tenantGroupMap()` | `\xff/tenant/tenantGroup/map/` | Maps tenant groups to their entries |
| Tenant Group Index | `tenantGroupTenantIndex()` | `\xff/tenant/tenantGroup/tenantIndex/` | Maps groups to their tenants |
| Tenant Tombstones | `tenantTombstones()` | `\xff/tenant/tombstones/` | Tracks deleted tenant IDs |
| Tombstone Cleanup | `tombstoneCleanupData()` | `\xff/tenant/tombstoneCleanup` | Manages tombstone lifecycle |
| Tenant ID Prefix | `tenantIdPrefix()` | `\xff/tenant/idPrefix` | Stores metacluster tenant prefix |
| Last Modification | `lastTenantModification()` | `\xff/tenant/lastModification` | Tracks last tenant change |

Sources:
- [fdbclient/include/fdbclient/Tenant.h:200-245]()
- [fdbclient/Tenant.cpp:197-210]()

### Tenant ID Allocation

Tenant IDs are 64-bit integers with:
- High 16 bits: Metacluster tenant prefix (0-32767)
- Low 48 bits: Tenant-specific ID

This structure allows:
1.  Different metaclusters to reuse the same tenant-specific IDs.
2.  Up to 2^48 unique tenants per metacluster.
3.  Up to 2^16 different metaclusters.

Sources:
- [fdbclient/include/fdbclient/TenantManagement.actor.h:43-54]()
- [fdbclient/include/fdbclient/TenantManagement.actor.h:130-153]()

### Tenant Data Isolation

For each tenant:

1.  A unique 8-byte prefix is derived from the tenant ID.
2.  All keys in transactions are prefixed with this value.
3.  Range reads and writes are clamped to the tenant's prefix.

This ensures cross-tenant isolation without application changes.

Sources:
- [fdbclient/Tenant.cpp:32-55]()

## Metacluster State Management

A metacluster maintains the following state:

1.  **Metacluster Registration**: Identifies a cluster as either management or data.
2.  **Data Cluster Metadata**: Information about registered data clusters.
3.  **Tenant Metadata**: Tenant to data cluster mappings and configuration.
4.  **Tenant Group Metadata**: Group definitions and tenant-to-group mappings.

```
Metacluster Registration Entry:
- Cluster Type (management/data)
- Cluster ID
- Metacluster ID
- Tenant ID Prefix
- Protocol Version
```

```
Data Cluster Metadata:
- Connection string
- Capacity configuration
- Auto-tenant assignment settings
- Current allocation status
```

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:165-205]()
- [fdbclient/metacluster/MetaclusterConsistency.actor.cpp]()

## Tenant and Metacluster Operations

### Tenant CRUD Operations

The tenant management API provides operations for:

| Operation | Function | Description | Implementation |
|-----------|----------|-------------|----------------|
| Create Tenant | `createTenant()` | Creates a new tenant with optional configuration | [fdbclient/include/fdbclient/TenantManagement.actor.h:267-324]() |
| Get Tenant | `getTenant()`, `tryGetTenant()` | Retrieves tenant metadata | [fdbclient/include/fdbclient/TenantManagement.actor.h:64-98]() |
| Configure Tenant | `configureTenant()` | Updates tenant configuration | [fdbclient/include/fdbclient/TenantManagement.actor.h:484-487]() |
| Delete Tenant | `deleteTenant()` | Removes a tenant (must be empty) | [fdbclient/include/fdbclient/TenantManagement.actor.h:384-437]() |
| List Tenants | `listTenants()` | Lists tenants with optional filtering | [fdbclient/TenantManagement.actor.cpp]() |
| Rename Tenant | `renameTenant()` | Changes a tenant's name | [fdbclient/TenantManagement.actor.cpp]() |
| Lock/Unlock Tenant | `lockTenant()`, `unlockTenant()` | Controls tenant write access | [fdbclient/TenantManagement.actor.cpp]() |

Sources:
- [fdbcli/TenantCommands.actor.cpp:177-309]()
- [fdbclient/include/fdbclient/TenantManagement.actor.h:262-479]()
- [fdbclient/include/fdbclient/TenantSpecialKeys.actor.h:107-240]()

### Metacluster Operations

The metacluster API provides operations for:

| Operation | Function | Description | Implementation |
|-----------|----------|-------------|----------------|
| Create Metacluster | `createMetacluster()` | Converts a cluster to a management cluster | [fdbclient/metacluster/Metacluster.actor.cpp]() |
| Decommission | `decommissionMetacluster()` | Removes metacluster configuration | [fdbclient/metacluster/Metacluster.actor.cpp]() |
| Register Cluster | `registerCluster()` | Adds a data cluster to the metacluster | [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:394-498]() |
| Remove Cluster | `removeCluster()` | Removes a data cluster | [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:502-585]() |
| Configure Cluster | `configureCluster()` | Updates cluster configuration | [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:245-354]() |
| List Clusters | `listClusters()` | Lists data clusters | [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:178-215]() |
| Get Cluster | `getCluster()` | Gets a specific data cluster's metadata | [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:217-243]() |
| Restore Cluster | `restoreCluster()` | Reattaches a data cluster after failure | [fdbserver/workloads/MetaclusterRestoreWorkload.actor.cpp:234-354]() |

Sources:
- [fdbcli/MetaclusterCommands.actor.cpp:111-336]()
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:81-585]()
- [fdbserver/workloads/MetaclusterRestoreWorkload.actor.cpp:207-354]()

## Resource Management and Capacity Limits

### Tenant Limits

FoundationDB enforces limits on:

1.  **Total tenant count**: Configurable limit to prevent exhausting tenant IDs.
2.  **Tenant groups per cluster**: Allows controlling tenant density.
3.  **Tenant data size**: Quotas for tenant storage (implementation varies).

```
When creating tenants, the system checks:
1. If tenant count < MAX_TENANTS_PER_CLUSTER
2. In metaclusters, if target cluster has capacity for:
   - The tenant itself
   - The tenant group (if specified and not already allocated)
```

Sources:
- [fdbserver/workloads/TenantCapacityLimits.actor.cpp:107-175]()
- [fdbclient/include/fdbclient/TenantManagement.actor.h:230-243]()

### Metacluster Resource Management

For metaclusters, the management cluster maintains:

1.  **Capacity tracking**: Monitors tenant and tenant group allocations per cluster.
2.  **Auto-tenant assignment**: Can be enabled/disabled per cluster.
3.  **Tenant placement**: Algorithms for distributing tenants across clusters.

```
Tenant assignment algorithm:
1. If tenant is part of a group, place with the group
2. If tenant specifies a target cluster, use it if capacity allows
3. Otherwise, select a cluster with available capacity
4. Mark capacity as allocated in the cluster metadata
```

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:71-92]()
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:245-354]()

## Error Handling and Recovery

### Tenant Operation Failures

FoundationDB handles various failure modes:

| Error | Cause | Handling |
|-------|-------|----------|
| `tenant_already_exists` | Duplicate tenant name | Creation fails |
| `tenant_not_found` | Tenant does not exist | Read/delete fails |
| `tenant_not_empty` | Tenant contains data | Deletion fails |
| `cluster_no_capacity` | Tenant limit reached | Creation fails |
| `invalid_tenant_name` | Name starts with "\xff" | Creation fails |
| `invalid_metacluster_operation` | Operation not valid for cluster type | Operation fails |

### Metacluster Recovery

For metacluster recovery scenarios:

1.  **Data cluster recovery**: Restore operations to reattach data clusters.
2.  **Tenant consistency checking**: Validation of tenant metadata across clusters.
3.  **Force operations**: Override safety checks during recovery.

```
Recovery scenarios:
1. Temporary management cluster loss: Recreate and restore
2. Data cluster loss: Remove or restore from backup
3. Data cluster network partition: Reconnect when available
```

Sources:
- [fdbserver/workloads/MetaclusterRestoreWorkload.actor.cpp:207-354]()
- [fdbcli/MetaclusterCommands.actor.cpp:232-336]()

## Command Line Interface and Tools

### Managing Tenants via CLI

The `fdbcli` tool provides commands for tenant management:

```
# Create a tenant
tenant create <name> [tenant_group=<GROUP_NAME>] [assigned_cluster=<CLUSTER_NAME>] [ignore_capacity_limit]

# Get tenant information
tenant get <name> [JSON]
tenant getId <id> [JSON]

# List tenants
tenant list [BEGIN] [END] [limit=<LIMIT>] [offset=<OFFSET>] [state=<STATE1>,<STATE2>,...] [tenant_group=<GROUP>] [JSON]

# Configure a tenant
tenant configure <name> [unset] tenant_group=<GROUP_NAME> [ignore_capacity_limit]
tenant configure <name> assigned_cluster=<CLUSTER_NAME> [ignore_capacity_limit]
tenant configure <name> tenant_state=ready

# Delete a tenant
tenant delete <name>
tenant deleteId <id>

# Rename a tenant
tenant rename <old_name> <new_name>
```

Sources:
- [fdbcli/TenantCommands.actor.cpp:177-309]()
- [fdbcli/TenantCommands.actor.cpp:353-457]()
- [fdbcli/TenantCommands.actor.cpp:694-1000]()

### Managing Metaclusters via CLI

The `fdbcli` tool provides commands for metacluster management:

```
# Create a metacluster
metacluster create_experimental <NAME> <TENANT_ID_PREFIX>

# Decommission a metacluster
metacluster decommission

# Register a data cluster
metacluster register <NAME> connection_string=<CONNECTION_STRING>
    [max_tenant_groups=<NUM_GROUPS> | auto_tenant_assignment=<enabled|disabled>] ...

# Remove a data cluster
metacluster remove [FORCE] <NAME>

# Configure a data cluster
metacluster configure <NAME> [max_tenant_groups=<NUM_GROUPS>] [connection_string=<CONNECTION_STRING>]
    [auto_tenant_assignment=<enabled|disabled>]

# List clusters in a metacluster
metacluster list_clusters [BEGIN] [END] [LIMIT]

# Get cluster information
metacluster get_cluster <NAME>

# Restore a data cluster
metacluster restore <NAME> [dryrun] connection_string=<CONNECTION_STRING>
    <restore_known_data_cluster|repopulate_from_data_cluster> [force_join|force_reuse_tenant_id_prefix]
```

Sources:
- [fdbcli/MetaclusterCommands.actor.cpp:111-210]()
- [fdbcli/MetaclusterCommands.actor.cpp:232-336]()
- [fdbcli/tests/metacluster_fdbcli_tests.py:74-146]()

## Conclusion

The multi-tenancy and metacluster features in FoundationDB provide powerful capabilities for:

1.  **Logical isolation**: Securely partitioning data between tenants.
2.  **Resource management**: Controlling tenant capacity and placement.
3.  **Multi-cluster management**: Operating multiple physical clusters as one logical unit.
4.  **Operational simplicity**: Unified management interface for tenants across clusters.

These features enable FoundationDB to serve as a robust foundation for multi-tenant applications and services that require strong isolation with shared infrastructure.

---

