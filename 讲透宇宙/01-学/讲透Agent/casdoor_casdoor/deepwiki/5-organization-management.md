<!-- source: DeepWiki mcp.deepwiki.com · repo casdoor/casdoor · page 5 Organization Management · fetched 2026-11-13 -->

# Organization Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/application.go](controllers/application.go)
- [controllers/organization.go](controllers/organization.go)
- [controllers/provider.go](controllers/provider.go)
- [object/application.go](object/application.go)
- [object/organization.go](object/organization.go)

</details>



This document covers Casdoor's organization management system, which provides the foundation for multi-tenant architecture and entity isolation. Organizations serve as the primary container for users, applications, and configuration settings, enabling secure tenant separation and customizable user management policies.

For information about user management within organizations, see [User Management](#2.1). For application configuration and organization-specific settings, see [Application Management](#3).

## Organization Structure

Organizations in Casdoor are defined by the `Organization` struct in `object/organization.go`, which contains comprehensive configuration settings for tenant management, user policies, and branding customization.

### Core Organization Entity

```mermaid
classDiagram
    class Organization {
        +string Owner
        +string Name
        +string CreatedTime
        +string DisplayName
        +string WebsiteUrl
        +string Logo
        +string PasswordType
        +string PasswordSalt
        +string[] PasswordOptions
        +string[] CountryCodes
        +string DefaultAvatar
        +string DefaultApplication
        +ThemeData ThemeData
        +string MasterPassword
        +float64 OrgBalance
        +AccountItem[] AccountItems
        +MfaItem[] MfaItems
        +string IpWhitelist
        +string KerberosRealm
        +float64 UserBalance
        +string BalanceCurrency
    }
    class AccountItem {
        +string Name
        +bool Visible
        +string ViewRule
        +string ModifyRule
        +string Regex
        +string Tab
    }
    class MfaItem {
        +string Name
        +string Rule
    }
    class ThemeData {
        +string ThemeType
        +string ColorPrimary
        +int BorderRadius
        +bool IsCompact
        +bool IsEnabled
    }
    Organization "1" *-- "many" AccountItem : "configures visibility via accountItems"
    Organization "1" *-- "many" MfaItem : "defines MFA via mfaItems"
    Organization "1" *-- "1" ThemeData : "has branding in themeData"
```

**Sources:** [object/organization.go:29-113]()

### Organization Operations

The system provides comprehensive CRUD operations for organization management. Backend logic is primarily handled in `object/organization.go`, while the `ApiController` in `controllers/organization.go` (referenced by frontend backends) exposes these to the frontend.

| Function | File Reference | Description |
|----------|----------------|-------------|
| `GetOrganization` | [object/organization.go:177-183]() | Retrieves a single organization by ID (owner/name). |
| `GetOrganizations` | [object/organization.go:120-134]() | Retrieves a list of organizations, optionally filtered by name. |
| `AddOrganization` | [controllers/organization.go:159-204]() | Controller method to add an organization with default items. |
| `UpdateOrganization` | [controllers/organization.go:128-149]() | Controller method to update organization fields. |
| `DeleteOrganization` | [controllers/organization.go:207-211]() | Controller method to remove an organization. |

**Sources:** [object/organization.go:115-183](), [controllers/organization.go:128-211]()

## Multi-Tenancy Architecture

Organizations provide the foundation for Casdoor's multi-tenant architecture. Each organization acts as an isolated tenant with its own users, applications, and configuration. For deep technical details on isolation, see [Multi-Tenancy](#5.1).

### Tenant Isolation Model

```mermaid
graph TB
    subgraph "Global_Admin_Scope"
        ["built-in_Organization"]
        ["Global_Admin_Users"]
    end
    
    subgraph "Tenant_Organization_A"
        ["Organization_A"]
        ["Users_A"]
        ["Applications_A"]
    end
    
    subgraph "Tenant_Organization_B"
        ["Organization_B"]
        ["Users_B"]
        ["Applications_B"]
    end
    
    ["built-in_Organization"] --> ["Organization_A"]
    ["built-in_Organization"] --> ["Organization_B"]
    
    ["Organization_A"] --> ["Users_A"]
    ["Organization_A"] --> ["Applications_A"]
    
    ["Organization_B"] --> ["Users_B"]
    ["Organization_B"] --> ["Applications_B"]
```

**Sources:** [object/application.go:93](), [object/organization.go:52-53]()

### Organization Change Propagation

When an organization's primary identifier changes, the system invokes logic to maintain referential integrity across users, applications, and permissions. This is critical for maintaining the owner-name relationship in the database. For details, see [Multi-Tenancy](#5.1).

**Sources:** [object/organization.go:177-183](), [controllers/organization.go:128-149]()

## Organization Configuration

Organizations contain extensive configuration options that control user management policies and financial systems. For a full breakdown of these fields, see [Organization Settings](#5.2).

### Security and Identity Policies

Organizations define policies that apply to all users within the tenant, such as password complexity and IP restrictions.

| Configuration | Purpose |
|---------------|---------|
| `PasswordOptions` | Complexity requirements like "AtLeast6" or "NoRepeat". [object/organization.go:64]() |
| `IpWhitelist` | Restricts access to specific IP ranges for the organization. [object/organization.go:82]() |
| `MfaItems` | Defines multi-factor authentication rules (e.g., "Required" or "Optional"). [object/organization.go:95]() |
| `KerberosRealm` | Configuration for Kerberos-based authentication within the org. [object/organization.go:104]() |

**Sources:** [object/organization.go:64-108]()

### Financial Sub-system (OrgBalance)

The `Organization` struct includes fields for managing financial credits and balances, which can be distributed to users or used for provider quotas. For details, see [Organization Settings](#5.2).

*   `OrgBalance`: The total balance available to the organization. [object/organization.go:109]()
*   `UserBalance`: The default balance assigned to new users. [object/organization.go:110]()
*   `BalanceCurrency`: The currency unit (e.g., "USD", "CNY"). [object/organization.go:112]()

## Account Items and User Field Control

Organizations use `AccountItem` configurations to define which user fields (from the `User` struct in `object/user.go`) are visible and editable. For details, see [Organization Settings](#5.2).

### Field Visibility and Modification Rules

The `AccountItem` struct defines rules that the backend enforces. The frontend checks these rules in `UserEditPage.js` via `isGroupsVisible()` and similar helpers to conditionally render UI components.

```mermaid
flowchart TD
    subgraph "Frontend"
        A[UserEditPage.js] --> B{Check AccountItem Rules}
    end

    subgraph "Backend"
        C[object.Organization.AccountItems]
        D[object.AccountItem.ViewRule]
        E[object.AccountItem.ModifyRule]
    end

    B -- "Queries" --> C
    C --> D
    C --> E
    B -- "Renders UI based on rules" --> F[Render/Hide UI Component]
```

**Sources:** [object/organization.go:29-36]()

## Frontend Organization Management

The web interface provides comprehensive organization management through `OrganizationListPage.js` and `OrganizationEditPage.js`.

### Organization List and Initialization

The `OrganizationListPage` allows administrators to view all tenants. When a new organization is created via `newOrganization()`, it is initialized with a standard set of `AccountItems` that define default visibility for user profiles.

**Sources:** [controllers/organization.go:188-189]()

### Organization Edit Interface

The `OrganizationEditPage` provides a UI for modifying organization-specific settings, including the `ThemeEditor` for branding, directory integration tables, and the `AccountTable` for field rules.

**Sources:** [object/organization.go:78](), [object/organization.go:98]()

---

