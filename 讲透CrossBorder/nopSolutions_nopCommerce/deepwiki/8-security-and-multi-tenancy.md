<!-- source: DeepWiki mcp.deepwiki.com · repo nopSolutions/nopCommerce · page 8 Security and Multi-tenancy · fetched 2026-11-17 -->

# Security and Multi-tenancy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Catalog/SpecificationAttribute.cs](src/Libraries/Nop.Core/Domain/Catalog/SpecificationAttribute.cs)
- [src/Libraries/Nop.Core/Domain/Common/Address.cs](src/Libraries/Nop.Core/Domain/Common/Address.cs)
- [src/Libraries/Nop.Core/Domain/Common/SearchTerm.cs](src/Libraries/Nop.Core/Domain/Common/SearchTerm.cs)
- [src/Libraries/Nop.Core/Domain/Customers/CustomerRole.cs](src/Libraries/Nop.Core/Domain/Customers/CustomerRole.cs)
- [src/Libraries/Nop.Core/Domain/Security/AclRecord.cs](src/Libraries/Nop.Core/Domain/Security/AclRecord.cs)
- [src/Libraries/Nop.Core/Domain/Security/PermissionRecord.cs](src/Libraries/Nop.Core/Domain/Security/PermissionRecord.cs)
- [src/Libraries/Nop.Core/Domain/Stores/Store.cs](src/Libraries/Nop.Core/Domain/Stores/Store.cs)
- [src/Libraries/Nop.Core/Domain/Stores/StoreMapping.cs](src/Libraries/Nop.Core/Domain/Stores/StoreMapping.cs)
- [src/Libraries/Nop.Core/IStoreContext.cs](src/Libraries/Nop.Core/IStoreContext.cs)
- [src/Libraries/Nop.Core/IWorkContext.cs](src/Libraries/Nop.Core/IWorkContext.cs)
- [src/Libraries/Nop.Core/Infrastructure/IStartupTask.cs](src/Libraries/Nop.Core/Infrastructure/IStartupTask.cs)
- [src/Libraries/Nop.Core/TypeConverterRegistrationStartUpTask.cs](src/Libraries/Nop.Core/TypeConverterRegistrationStartUpTask.cs)
- [src/Libraries/Nop.Data/Mapping/Builders/Common/SearchTermBuilder.cs](src/Libraries/Nop.Data/Mapping/Builders/Common/SearchTermBuilder.cs)
- [src/Libraries/Nop.Data/Migrations/UpgradeTo500/SearchTermMigration.cs](src/Libraries/Nop.Data/Migrations/UpgradeTo500/SearchTermMigration.cs)
- [src/Libraries/Nop.Services/Common/Caching/SearchTermCacheEventConsumer.cs](src/Libraries/Nop.Services/Common/Caching/SearchTermCacheEventConsumer.cs)
- [src/Libraries/Nop.Services/Common/ISearchTermService.cs](src/Libraries/Nop.Services/Common/ISearchTermService.cs)
- [src/Libraries/Nop.Services/Common/SearchTermService.cs](src/Libraries/Nop.Services/Common/SearchTermService.cs)
- [src/Libraries/Nop.Services/Security/IPermissionService.cs](src/Libraries/Nop.Services/Security/IPermissionService.cs)
- [src/Libraries/Nop.Services/Security/PermissionService.cs](src/Libraries/Nop.Services/Security/PermissionService.cs)
- [src/Libraries/Nop.Services/Stores/IStoreService.cs](src/Libraries/Nop.Services/Stores/IStoreService.cs)
- [src/Libraries/Nop.Services/Stores/StoreService.cs](src/Libraries/Nop.Services/Stores/StoreService.cs)
- [src/Presentation/Nop.Web.Framework/WebStoreContext.cs](src/Presentation/Nop.Web.Framework/WebStoreContext.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/SecurityModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/SecurityModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Security/PermissionEditPopup.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Security/PermissionEditPopup.cshtml)

</details>



This section provides a high-level overview of the security framework and multi-store architecture in nopCommerce. The system is designed to handle complex authorization requirements through a granular Permission/ACL system and supports multiple front-end stores running from a single installation through sophisticated context resolution.

## Security and Authorization Overview

Security in nopCommerce is primarily governed by the **Access Control List (ACL)** system. This system bridges `Customer` entities with `PermissionRecord` entities via `CustomerRole`. 

The core of this logic resides in the `PermissionService` [src/Libraries/Nop.Services/Security/PermissionService.cs:15-16](), which provides methods to authorize actions based on the current user's roles. Permissions are often grouped by categories (e.g., "Catalog", "Orders") to simplify administration in the management console.

### Key Security Components

| Component | Description | Code Entity |
| :--- | :--- | :--- |
| **Permission Record** | Defines a specific securable action (e.g., "Access Admin Area"). | `PermissionRecord` [src/Libraries/Nop.Core/Domain/Security/PermissionRecord.cs]() |
| **Customer Role** | A grouping of users that can be assigned permissions. | `CustomerRole` [src/Libraries/Nop.Core/Domain/Customers/CustomerRole.cs:6-7]() |
| **Authorization Engine** | The service responsible for checking if a customer has a specific permission. | `IPermissionService.AuthorizeAsync` [src/Libraries/Nop.Services/Security/IPermissionService.cs:59-98]() |
| **Admin UI Factory** | Prepares the security matrix for the administration panel. | `SecurityModelFactory` [src/Presentation/Nop.Web/Areas/Admin/Factories/SecurityModelFactory.cs:17-18]() |

For a deep dive into how these entities interact and how to implement custom permissions, see **[Permissions and Access Control](#8.1)**.

**Sources:** [src/Libraries/Nop.Services/Security/PermissionService.cs:15-49](), [src/Libraries/Nop.Services/Security/IPermissionService.cs:59-109](), [src/Libraries/Nop.Core/Domain/Customers/CustomerRole.cs:6-36]().

---

## Multi-tenancy and Store Infrastructure

nopCommerce supports multi-tenancy through its **Multi-Store** feature. This allows a single database and application instance to host multiple distinct websites, each with its own domain, theme, catalog visibility, and configuration settings.

### Store Resolution Logic
The system identifies the "Current Store" during the request lifecycle by inspecting the incoming HTTP `Host` header. The `WebStoreContext` [src/Presentation/Nop.Web.Framework/WebStoreContext.cs:16-17]() compares this header against the configured `Hosts` field in the `Store` entity [src/Core/Nop.Core/Domain/Stores/Store.cs:54]().

### Security and Store Relationship
Multi-tenancy is also a security boundary. Many entities (Products, Categories, Manufacturers) support **Store Mapping**. This ensures that data is isolated so that a customer browsing Store A cannot see or access entities restricted to Store B. This is managed via the `AclService` and `StoreMappingService`.

### Code-to-System Mapping: Store Context

The following diagram illustrates how the system resolves the environment context for a multi-tenant request.

**Store Resolution Workflow**
```mermaid
graph TD
    Request["HTTP Request"] --> H["HeaderNames.Host"]
    H --> WSC["WebStoreContext.GetCurrentStoreAsync()"]
    WSC --> SS["IStoreService.GetAllStoresAsync()"]
    SS --> DB[("Store Table")]
    WSC --> Match{"Host Match?"}
    Match -- "Yes" --> S["Specific Store Entity"]
    Match -- "No" --> D["Default Store (First)"]
    S --> WC["IWorkContext"]
    D --> WC["IWorkContext"]
    WC --> BusinessLogic["Business Logic / Services"]
```

**Sources:** [src/Presentation/Nop.Web.Framework/WebStoreContext.cs:58-72](), [src/Libraries/Nop.Services/Stores/StoreService.cs:128-138](), [src/Libraries/Nop.Core/Domain/Stores/Store.cs:9-54]().

---

## Technical Infrastructure Summary

The interaction between security and multi-tenancy is facilitated by two primary context interfaces:

1.  **`IStoreContext`**: Responsible for determining which store is currently being accessed [src/Libraries/Nop.Core/IStoreContext.cs]().
2.  **`IWorkContext`**: Responsible for determining the state of the current user, including the `Customer` entity, current `Language`, and `Currency` [src/Libraries/Nop.Core/IWorkContext.cs:12-75]().

### Entity Security Relationship Diagram

This diagram shows how security entities relate to the organizational structure of the application.

**Security Entity Model**
```mermaid
classDiagram
    class Customer {
        +int Id
        +string Username
    }
    class CustomerRole {
        +int Id
        +string SystemName
        +bool IsSystemRole
    }
    class PermissionRecord {
        +int Id
        +string SystemName
        +string Category
    }
    class PermissionRecordCustomerRoleMapping {
        +int PermissionRecordId
        +int CustomerRoleId
    }
    class Store {
        +int Id
        +string Url
        +string Hosts
    }

    Customer "1" --> "*" CustomerRole : "Member of"
    CustomerRole "1" -- "*" PermissionRecordCustomerRoleMapping : "Mapped to"
    PermissionRecord "1" -- "*" PermissionRecordCustomerRoleMapping : "Mapped to"
    CustomerRole "*" -- "*" Store : "Can be Store-specific via ACL"
```

For more details on the infrastructure supporting SEO, URL slugs, and store-specific settings, see **[Multi-Store and SEO Infrastructure](#8.2)**.

**Sources:** [src/Libraries/Nop.Core/Domain/Customers/CustomerRole.cs:6-58](), [src/Libraries/Nop.Services/Security/PermissionService.cs:63-75](), [src/Libraries/Nop.Core/IWorkContext.cs:12-18](), [src/Libraries/Nop.Core/Domain/Stores/Store.cs:9-64]().

---

