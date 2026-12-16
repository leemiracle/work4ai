<!-- source: DeepWiki mcp.deepwiki.com · repo MISP/MISP · page 3 User Management and Access Control · fetched 2026-11-19 -->

# User Management and Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/Component/ACLComponent.php](app/Controller/Component/ACLComponent.php)
- [app/Controller/RolesController.php](app/Controller/RolesController.php)
- [app/Controller/UsersController.php](app/Controller/UsersController.php)
- [app/Model/Role.php](app/Model/Role.php)
- [app/Model/User.php](app/Model/User.php)
- [app/View/Elements/genericElements/SideMenu/side_menu.ctp](app/View/Elements/genericElements/SideMenu/side_menu.ctp)
- [app/View/Elements/global_menu.ctp](app/View/Elements/global_menu.ctp)
- [app/View/Roles/admin_add.ctp](app/View/Roles/admin_add.ctp)
- [app/View/Roles/admin_edit.ctp](app/View/Roles/admin_edit.ctp)
- [app/View/Roles/index.ctp](app/View/Roles/index.ctp)
- [app/View/Roles/view.ctp](app/View/Roles/view.ctp)
- [app/View/Users/admin_add.ctp](app/View/Users/admin_add.ctp)
- [app/View/Users/admin_edit.ctp](app/View/Users/admin_edit.ctp)
- [app/View/Users/admin_email.ctp](app/View/Users/admin_email.ctp)
- [app/View/Users/admin_index.ctp](app/View/Users/admin_index.ctp)
- [app/View/Users/change_pw.ctp](app/View/Users/change_pw.ctp)
- [app/View/Users/edit.ctp](app/View/Users/edit.ctp)
- [app/View/Users/terms.ctp](app/View/Users/terms.ctp)
- [app/View/Users/view.ctp](app/View/Users/view.ctp)

</details>



MISP implements a comprehensive security model that controls user identity, authentication, and authorization. The system is built around three core concepts: **Users** (individual accounts), **Roles** (permission templates), and **Organisations** (ownership and access control). Access to data and functionality is determined by a combination of role-based permissions, organization membership, and data distribution levels.

## Related Pages

- **[User Authentication and Sessions](#3.1)** - Detailed coverage of authentication mechanisms including password-based login, API keys, external authentication, TOTP/OTP, and session management.
- **[Access Control Lists and Permissions](#3.2)** - In-depth explanation of the ACL system, permission checks, distribution levels, and data visibility.
- **[Organizations and Sharing Groups](#3.3)** - Organization management, sharing group mechanics, and inter-organizational data sharing.

## System Architecture Overview

### Core Data Models

MISP's security system is built around several interconnected models that define user identity and access rights. The `User` model [app/Model/User.php:20]() is the central entity, with each user belonging to exactly one `Organisation` and assigned one `Role`.

**User Management Code Entity Space**

```mermaid
erDiagram
    "User" ||--|| "Role" : "role_id"
    "User" ||--|| "Organisation" : "org_id"
    "User" ||--o{ "UserSetting" : "user_id"
    "User" ||--o{ "AuthKey" : "user_id"
    "User" ||--o{ "UserLoginProfile" : "user_id"
    "Role" ||--o{ "User" : "has many"
    "Organisation" ||--o{ "User" : "has many"
    
    "User" {
        int id
        string email
        string password
        string authkey
        string gpgkey
        text certif_public
        boolean disabled
        boolean change_pw
        timestamp date_modified
    }
    
    "Role" {
        int id
        string name
        boolean perm_site_admin
        boolean perm_admin
        boolean perm_sync
        boolean perm_auth
        int permission
    }
    
    "Organisation" {
        int id
        string name
        string uuid
        boolean local
    }
```

Sources:
- [app/Model/User.php:10-20]() - User model properties and associations.
- [app/Model/Role.php:7-39]() - Role model and hasMany User association.
- [app/Controller/UsersController.php:21-25]() - User pagination and containment logic.

## Authentication and Session Management

MISP implements authentication through the `AppController::beforeFilter()` method, which runs before every controller action. The system supports a variety of authentication methods from standard passwords to advanced OIDC and certificate-based flows.

### Authentication Methods

| Method | Implementation | Configuration |
|--------|---------------|-------------------|
| **Password** | `BlowfishConstantPasswordHasher` | `Auth.authenticate` |
| **API Key** | `AuthKey` system | `Security.advanced_authkeys` |
| **TOTP/MFA** | Google Authenticator / Paper tokens | `Security.otp_disabled` |
| **External** | CustomAuth / OIDC / LDAP | `Plugin.CustomAuth_enable` |

The `UsersController` handles the lifecycle of these sessions, including login [app/Controller/UsersController.php:30](), OTP verification [app/Controller/UsersController.php:30](), and password resets.

For details, see [User Authentication and Sessions](#3.1).

Sources:
- [app/Controller/UsersController.php:27-44]() - Publicly allowed actions and auth filtering.
- [app/Model/User.php:8]() - Blowfish password hashing usage.
- [app/View/Users/view.ctp:50-73]() - TOTP status and generation UI logic.

## Access Control Lists and Permissions

Authorization in MISP is governed by the `ACLComponent` [app/Controller/Component/ACLComponent.php:4](). This component defines the `ACL_LIST` constant, which maps every controller action to a specific set of required permissions.

### Role-Based Access Control (RBAC)

Permissions are defined at the `Role` level. A role consists of various boolean flags such as `perm_site_admin`, `perm_add`, `perm_publish`, and `perm_sync`. The `Role` model also uses a `permission` virtual field to categorize users into four levels: Read Only (0), Manage Own (1), Manage Org (2), and Manage & Publish (3) [app/Model/Role.php:51-62]().

**Permission Enforcement Space**

```mermaid
flowchart TD
    Request["Incoming Request"] --> "ACLComponent::checkAccess()"
    "ACLComponent::checkAccess()" --> Lookup{"Lookup ACL_LIST"}
    Lookup --> ActionRule["Action: events/add"]
    ActionRule --> Check{"Check User Role"}
    Check -->|"perm_add == 1"| Allow["Allow Action"]
    Check -->|"perm_add == 0"| Deny["403 Forbidden"]
    
    subgraph "ACL_LIST Entities"
        Rule1["'add' => ['perm_add']"]
        Rule2["'admin_edit' => ['perm_site_admin']"]
        Rule3["'restSearch' => ['*']"]
    end
```

For details, see [Access Control Lists and Permissions](#3.2).

Sources:
- [app/Controller/Component/ACLComponent.php:15-109]() - ACL_LIST permission mapping.
- [app/Model/Role.php:55-105]() - Permission constants and level conversion logic.
- [app/Controller/UsersController.php:51-53]() - Manual authorization checks for profile viewing.

## Organizations and Sharing Groups

Organizations are the primary unit of data ownership. Every piece of data in MISP is associated with an organization via `org_id` (the current owner) or `orgc_id` (the original creator).

### Data Visibility
- **Organizations**: Users can generally see all data belonging to their own organization.
- **Sharing Groups**: Provide a mechanism for fine-grained access control across different organizations, allowing data to be shared with specific sets of organizations or MISP instances.
- **Site Admins**: Users with `perm_site_admin` have global visibility across all organizations on the local instance.

The `UsersController` ensures that organization admins can only manage users within their own `org_id` [app/Controller/UsersController.php:170-173]().

For details, see [Organizations and Sharing Groups](#3.3).

Sources:
- [app/Model/User.php:68-76]() - Organisation ID validation for users.
- [app/View/Users/admin_index.ctp:121-125]() - Organization column in user administration.
- [app/Controller/UsersController.php:170-173]() - Org-admin restriction logic.

## User Profile Management

Users can manage their own profiles, including PGP keys [app/View/Users/edit.ctp:27](), S/MIME certificates [app/View/Users/edit.ctp:34](), and notification preferences [app/View/Users/edit.ctp:43-47](). Administrators have an extended view for managing account status, roles, and security settings like `change_pw` (force password change) or `disabled` (account suspension) [app/View/Users/admin_edit.ctp:105-112]().

Sources:
- [app/Controller/UsersController.php:46-82]() - User profile view logic.
- [app/View/Users/view.ctp:3-19]() - Notification type definitions and UI rendering.
- [app/View/Users/admin_edit.ctp:70-85]() - Administrative user editing fields.

---

