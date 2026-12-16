<!-- source: DeepWiki mcp.deepwiki.com · repo casdoor/casdoor · page 9 Data Synchronization · fetched 2026-11-13 -->

# Data Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [object/syncer.go](object/syncer.go)
- [object/syncer_activedirectory.go](object/syncer_activedirectory.go)
- [object/syncer_azuread.go](object/syncer_azuread.go)
- [object/syncer_cron.go](object/syncer_cron.go)
- [object/syncer_database.go](object/syncer_database.go)
- [object/syncer_dingtalk.go](object/syncer_dingtalk.go)
- [object/syncer_googleworkspace.go](object/syncer_googleworkspace.go)
- [object/syncer_googleworkspace_test.go](object/syncer_googleworkspace_test.go)
- [object/syncer_group.go](object/syncer_group.go)
- [object/syncer_interface.go](object/syncer_interface.go)
- [object/syncer_keycloak.go](object/syncer_keycloak.go)
- [object/syncer_lark.go](object/syncer_lark.go)
- [object/syncer_okta.go](object/syncer_okta.go)
- [object/syncer_public_api.go](object/syncer_public_api.go)
- [object/syncer_sync.go](object/syncer_sync.go)
- [object/syncer_user.go](object/syncer_user.go)
- [object/syncer_util.go](object/syncer_util.go)
- [object/syncer_wecom.go](object/syncer_wecom.go)

</details>



The Data Synchronization system enables Casdoor to maintain bidirectional data consistency with external databases and identity providers. This system allows organizations to integrate Casdoor with existing user databases, ensuring that user information remains synchronized across systems without requiring manual data migration or duplication.

For information about LDAP authentication and directory services integration, see [LDAP Integration](#9.2). For details about bidirectional user synchronization with external databases and supported platforms (DingTalk, Lark, Azure AD, etc.), see [Database Syncers](#9.1).

## Architecture Overview

The synchronization system is built around the `Syncer` entity, which acts as a configuration bridge between Casdoor's internal user store and external data sources. Each syncer defines connection parameters, field mappings, and synchronization behaviors for a specific external system.

### System Components

```mermaid
graph TB
    subgraph "Casdoor Core [object]"
        UserStore["User Store<br/>(Casdoor Database)"]
        SyncerMgmt["Syncer Struct<br/>object/syncer.go"]
        CronMgmt["Cron Job Manager<br/>object/syncer_cron.go"]
    end
    
    subgraph "Synchronization Engine [object]"
        SyncLogic["syncUsers()<br/>object/syncer_sync.go"]
        UserMapping["createUserFromOriginalUser()<br/>object/syncer_util.go"]
        HashCalc["calculateHash()<br/>object/syncer_user.go"]
        Provider["SyncerProvider Interface<br/>GetSyncerProvider()"]
    end
    
    subgraph "External Systems"
        DB["DatabaseSyncerProvider<br/>(SQL DBs)"]
        API["API Providers<br/>(DingTalk, Lark, WeCom)"]
        Cloud["Cloud Providers<br/>(Azure AD, Okta, SCIM)"]
        AD["ActiveDirectorySyncerProvider<br/>(LDAP)"]
    end
    
    subgraph "Management Interface [web]"
        SyncerUI["SyncerEditPage.js<br/>(React Component)"]
        TableColumnUI["SyncerTableColumnTable.js<br/>(Column Mapping)"]
    end
    
    UserStore --> SyncLogic
    SyncerMgmt --> SyncLogic
    SyncLogic --> UserMapping
    SyncLogic --> HashCalc
    SyncLogic --> Provider
    
    Provider --> DB
    Provider --> API
    Provider --> Cloud
    Provider --> AD
    
    CronMgmt --> SyncLogic
    SyncerUI --> SyncerMgmt
    TableColumnUI --> SyncerUI
    
    SyncLogic --> UserStore
```

**Sources:** [object/syncer.go:36-68](), [object/syncer_sync.go:23-173](), [object/syncer_user.go:124-138](), [object/syncer_interface.go:56-84]()

## Syncer Configuration

The `Syncer` struct defines all configuration parameters needed to establish and maintain synchronization. Each syncer belongs to an organization and maps external data to Casdoor `User` objects.

### Core Syncer Structure

| Field | Type | Purpose |
|-------|------|---------|
| `Owner` | string | Organization that owns this syncer [object/syncer.go:37]() |
| `Type` | string | Syncer type (e.g., "Database", "DingTalk", "Lark", "WeCom", "Azure AD", "Active Directory") [object/syncer.go:42]() |
| `DatabaseType` | string | SQL dialect ("mysql", "postgres", "mssql", "oracle") [object/syncer.go:43]() |
| `TableColumns` | []*TableColumn | Mapping between external columns and Casdoor fields [object/syncer.go:58]() |
| `SyncInterval` | int | Frequency of sync jobs in seconds [object/syncer.go:62]() |
| `IsReadOnly` | bool | If true, Casdoor will not write back to the external source [object/syncer.go:63]() |

**Sources:** [object/syncer.go:36-68]()

### Table Column Mapping

The `TableColumn` struct defines how external data attributes map to Casdoor user fields. This mapping supports data type conversion and change detection via hashing.

```mermaid
graph LR
    subgraph "External Source Data"
        Ext1["External Field: 'userid'"]
        Ext2["External Field: 'email'"]
    end
    
    subgraph "TableColumn [object/syncer.go]"
        Map1["Name: 'userid'<br/>CasdoorName: 'Id'<br/>IsKey: true"]
        Map2["Name: 'email'<br/>CasdoorName: 'Email'<br/>IsHashed: true"]
    end
    
    subgraph "User Entity [object/user.go]"
        User1["User.Id"]
        User2["User.Email"]
    end
    
    Ext1 --> Map1 --> User1
    Ext2 --> Map2 --> User2
```

**Sources:** [object/syncer.go:27-34](), [object/syncer_util.go:138-267]()

## Synchronization Logic

Casdoor uses a hash-based algorithm to detect changes and perform bidirectional updates.

### Hash-Based Conflict Resolution

Casdoor maintains two hash fields on the `User` object to track synchronization state:
1. `Hash`: The current MD5 hash of the user's mapped fields in Casdoor calculated via `calculateHash` [object/syncer_user.go:106-117]().
2. `PreHash`: The hash of the user's fields as they were during the last successful synchronization [object/syncer_sync.go:91-141]().

### Sync Workflow

1. **Fetch Data**: Retrieve all users from the Casdoor organization via `GetUsers` and from the external provider via `getOriginalUsers` [object/syncer_sync.go:30-50]().
2. **Identify New Users**: Users present in the external source but missing in Casdoor are added via `AddUsersInBatch` [object/syncer_sync.go:145-150]().
3. **Detect Changes**: 
   - If `user.Hash == user.PreHash` but `user.Hash != oHash`, the external source has changed; update Casdoor via `updateUserForOriginalFields` [object/syncer_sync.go:91-102]().
   - If `user.PreHash == oHash` and `user.Hash != user.PreHash`, Casdoor has changed; update the external source via `updateUser` (if not read-only) [object/syncer_sync.go:104-114]().
4. **Trigger Webhooks**: Successful synchronization of new users triggers the `new-user-syncer` webhook via `TriggerWebhookForUser` [object/syncer_sync.go:151-155]().

**Sources:** [object/syncer_sync.go:23-173](), [object/syncer_user.go:52-104]()

## Integration Types

### Database Syncers
Standard SQL databases are supported. Casdoor can connect directly or via an SSH tunnel [object/syncer.go:45-54](). For details, see [Database Syncers](#9.1).

### API-based Syncers (Social/Enterprise)
For platforms like DingTalk, WeCom, and Lark, Casdoor uses specific API providers. These syncers typically do not synchronize passwords, as authentication is handled via the platform's OAuth/SSO flow [object/syncer_user.go:77-85](). To enable login binding, provider-specific columns (e.g., `wecom`, `dingtalk`, `lark`) are updated during sync [object/syncer_user.go:89-96]().
Specific implementations include `DingtalkSyncerProvider` [object/syncer_dingtalk.go:31-33](), `LarkSyncerProvider` [object/syncer_lark.go:30-32](), and `WecomSyncerProvider` [object/syncer_wecom.go:30-32]().

### Cloud & Identity Providers
Casdoor implements providers for modern identity standards and cloud platforms, including Azure AD, Keycloak, and Okta.
- `AzureAdSyncerProvider` [object/syncer_azuread.go:31-33]() handles synchronization with Azure AD.
- `ActiveDirectorySyncerProvider` [object/syncer_activedirectory.go:74-76]() provides integration with Active Directory via LDAP.
- `GoogleWorkspaceSyncerProvider` [object/syncer_googleworkspace.go:31-33]() for Google Workspace.
- `OktaSyncerProvider` [object/syncer_okta.go:31-33]() for Okta.
- `KeycloakSyncerProvider` [object/syncer_keycloak.go:31-33]() for Keycloak.
- `SCIMSyncerProvider` [object/syncer_scim.go:31-33]() for SCIM-compliant providers.

### LDAP Integration
Casdoor supports both acting as an LDAP client (to sync users from an existing directory) and as an LDAP/RADIUS server. LDAP users can be manually synced or automatically synchronized via the `LdapAutoSynchronizer`. For details, see [LDAP Integration](#9.2).

**Sources:** [object/syncer_user.go:77-96](), [object/syncer_dingtalk.go:31-33](), [object/syncer_lark.go:30-32](), [object/syncer_wecom.go:30-32](), [object/syncer_azuread.go:31-33](), [object/syncer_activedirectory.go:74-76](), [object/syncer_googleworkspace.go:31-33](), [object/syncer_okta.go:31-33](), [object/syncer_keycloak.go:31-33](), [object/syncer_scim.go:31-33]()

---

