<!-- source: DeepWiki mcp.deepwiki.com · repo aureuserp/aureuserp · page 9 User and Security Management · fetched 2026-11-17 -->

# User and Security Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [config/sanctum.php](config/sanctum.php)
- [plugins/webkul/security/database/migrations/2025_08_21_082229_alter_roles_table.php](plugins/webkul/security/database/migrations/2025_08_21_082229_alter_roles_table.php)
- [plugins/webkul/security/database/migrations/2025_08_21_101646_alter_users_table.php](plugins/webkul/security/database/migrations/2025_08_21_101646_alter_users_table.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/role/pages/create-role.php](plugins/webkul/security/resources/lang/en/filament/resources/role/pages/create-role.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/user.php](plugins/webkul/security/resources/lang/en/filament/resources/user.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/user/pages/edit-user.php](plugins/webkul/security/resources/lang/en/filament/resources/user/pages/edit-user.php)
- [plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageCurrency.php](plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageCurrency.php)
- [plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageUsers.php](plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageUsers.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource.php](plugins/webkul/security/src/Filament/Resources/RoleResource.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/CreateRole.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/CreateRole.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/ViewRole.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/ViewRole.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource.php](plugins/webkul/security/src/Filament/Resources/UserResource.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php](plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/ViewUsers.php](plugins/webkul/security/src/Filament/Resources/UserResource/Pages/ViewUsers.php)
- [plugins/webkul/security/src/Models/Company.php](plugins/webkul/security/src/Models/Company.php)
- [plugins/webkul/security/src/Models/Role.php](plugins/webkul/security/src/Models/Role.php)
- [plugins/webkul/security/src/Models/User.php](plugins/webkul/security/src/Models/User.php)
- [plugins/webkul/security/src/Policies/CompanyPolicy.php](plugins/webkul/security/src/Policies/CompanyPolicy.php)
- [plugins/webkul/security/src/Policies/RolePolicy.php](plugins/webkul/security/src/Policies/RolePolicy.php)
- [plugins/webkul/security/src/Policies/TeamPolicy.php](plugins/webkul/security/src/Policies/TeamPolicy.php)
- [plugins/webkul/security/src/Policies/UserPolicy.php](plugins/webkul/security/src/Policies/UserPolicy.php)
- [plugins/webkul/security/tests/Feature/API/V1/AuthTest.php](plugins/webkul/security/tests/Feature/API/V1/AuthTest.php)
- [plugins/webkul/security/tests/Feature/Workflows/TokenRevocationTest.php](plugins/webkul/security/tests/Feature/Workflows/TokenRevocationTest.php)

</details>



This section provides a high-level overview of user management, role-based access control (RBAC), multi-factor authentication (MFA), API token handling via Laravel Sanctum, and multi-company permission scoping within AureusERP. 

For detailed technical breakdowns, consult the child pages:
- [User Management](#9.1) — Covers `UserResource` form sections, `is_default` flags, localization/status fields, profile management, MFA columns, and user-company relationships.
- [Roles and Permissions](#9.2) — Covers `RoleResource`, `resource_permission` enums, team memberships, Filament Shield integration, policies, and permission key generation.

---

## Architecture Overview

The AureusERP security subsystem combines several packages (`Webkul\Security`, `spatie/laravel-permission`, `bezhansalleh/filament-shield`, and Laravel Sanctum) to secure web panels and API endpoints.

```mermaid
graph TD
    User["Webkul\Security\Models\User"] -->|hasRoles| SpatieRole["Spatie\Permission\Models\Role"]
    User -->|hasOwnershipScope| Policy["Webkul\Security\Policies\UserPolicy"]
    User -->|hasMany| Company["Webkul\Support\Models\Company"]
    User -->|allowedCompanies| Allowed["user_allowed_companies pivot"]
    RoleResource["Webkul\Security\Filament\Resources\RoleResource"] -->|extends| FilamentShield["BezhanSalleh\FilamentShield"]
    UserResource["Webkul\Security\Filament\Resources\UserResource"] -->|configures| User
    
    subclass UserEntity [User]
    subclass RoleEntity [Role]
```

Sources: [plugins/webkul/security/src/Models/User.php:31-38](), [plugins/webkul/security/src/Filament/Resources/UserResource.php:25-36](), [plugins/webkul/security/src/Filament/Resources/RoleResource.php:31-40]()

---

## Authentication, MFA and API Tokens

Authentication in AureusERP supports standard session logins via Filament admin panels as well as stateless API requests using Laravel Sanctum [config/sanctum.php:40-85]().

### Multi-Factor Authentication (MFA)
The security `User` model integrates with Filament's built-in multi-factor authentication features [plugins/webkul/security/src/Models/User.php:6-11](), supporting:
- App-based TOTP authentication (`HasAppAuthentication` and `HasAppAuthenticationRecovery`)
- Email-based multi-factor authentication (`HasEmailAuthentication`)

### Sanctum API Tokens
API consumers authenticate through Laravel Sanctum (`guard => ['web']` in [config/sanctum.php:40]()). Users can generate or revoke API tokens programmatically. For example, password updates automatically trigger token revocation via `revokeApiTokens()` in `Webkul\Security\Models\User` [plugins/webkul/security/src/Models/User.php:145-148](), called from `EditUser` [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php:35-50]().

Sources: [plugins/webkul/security/src/Models/User.php:6-11](), [plugins/webkul/security/src/Models/User.php:145-148](), [config/sanctum.php:40-85](), [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php:35-50]()

---

## User Management Overview

User accounts are administered centrally through `UserResource` [plugins/webkul/security/src/Filament/Resources/UserResource.php:25-164]() and backed by `Webkul\Security\Models\User` [plugins/webkul/security/src/Models/User.php:31-186](). 

Key aspects documented in the child page include:
- **Form Sections**: Grouping into General Information, Permissions, Avatar, Language & Status, and Multi-Company contexts [plugins/webkul/security/resources/lang/en/filament/resources/user.php:20-60]().
- **System Protection**: The `is_default` flag and admin validation rules ensure the primary administrator account and last remaining admin role cannot be inadvertently removed [plugins/webkul/security/src/Filament/Resources/UserResource.php:75-116]().
- **Partner Synchronization**: Automatic creation and updating of linked `Partner` entities upon user save [plugins/webkul/security/src/Models/User.php:136-185]().

For detailed form definitions and table views, see [User Management](#9.1).

Sources: [plugins/webkul/security/src/Filament/Resources/UserResource.php:25-164](), [plugins/webkul/security/src/Models/User.php:31-186](), [plugins/webkul/security/resources/lang/en/filament/resources/user.php:20-60]()

---

## Roles, Permissions and Policies

Role-based access is powered by Spatie Permission and managed in the UI via `RoleResource` [plugins/webkul/security/src/Filament/Resources/RoleResource.php:31-106](). 

Key concepts covered in the child page:
- **Filament Shield Integration**: Automatic discovery of resources, pages, and widgets to generate granular permissions [plugins/webkul/security/src/Filament/Resources/RoleResource.php:152-187]().
- **System Role Safeguards**: `Role` model hooks prevent modification or deletion of core system roles (`admin`, `super_admin`) [plugins/webkul/security/src/Models/Role.php:25-42]().
- **Policies**: Fine-grained authorization logic implemented in classes like `UserPolicy` [plugins/webkul/security/src/Policies/UserPolicy.php:9-116](), checking record ownership and scope permissions.

For detailed breakdown of permission sync modes and form schemas, see [Roles and Permissions](#9.2).

Sources: [plugins/webkul/security/src/Filament/Resources/RoleResource.php:31-106](), [plugins/webkul/security/src/Models/Role.php:25-42](), [plugins/webkul/security/src/Policies/UserPolicy.php:9-116]()

---

## Multi-Company Permissions & Scoping

Users operate within specific company boundaries enforced by the multi-tenant architecture:
- **Default Company**: Defined via `default_company_id`, establishing the primary tenant context on login [plugins/webkul/security/src/Models/User.php:47]().
- **Allowed Companies**: Linked via the `user_allowed_companies` pivot table, determining which company switchers are available to the user [plugins/webkul/security/src/Models/User.php:118-121]().
- **Resource Permission Scope**: The `resource_permission` attribute (`PermissionType` enum) dictates whether a user has `GLOBAL`, `INDIVIDUAL`, or `GROUP`-level data visibility [plugins/webkul/security/src/Models/User.php:48]().

```mermaid
flowchart LR
    User["Webkul\Security\Models\User"] -->|defaultCompany| Default["Company Context"]
    User -->|allowedCompanies| Allowed["Allowed Companies List"]
    User -->|resource_permission| Enum["PermissionType (GLOBAL/INDIVIDUAL/GROUP)"]
    User -->|canAccessPanel| Panel["Filament Admin Panel"]
```

Sources: [plugins/webkul/security/src/Models/User.php:47-56](), [plugins/webkul/security/src/Models/User.php:118-126]()

---

