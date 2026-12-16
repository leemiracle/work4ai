<!-- source: DeepWiki mcp.deepwiki.com · repo unopim/unopim · page 11 User Management · fetched 2026-11-17 -->

# User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lang/en_US/validation.php](lang/en_US/validation.php)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Settings/ChannelAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/ChannelAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Settings/CurrencyAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/CurrencyAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Settings/LocaleAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/LocaleAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php)
- [packages/Webkul/Admin/tests/Feature/DataTransfer/ImportTest.php](packages/Webkul/Admin/tests/Feature/DataTransfer/ImportTest.php)
- [packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php](packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php)
- [packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php](packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php)
- [packages/Webkul/User/src/Database/Factories/AdminFactory.php](packages/Webkul/User/src/Database/Factories/AdminFactory.php)
- [packages/Webkul/User/tests/Feature/RoleTest.php](packages/Webkul/User/tests/Feature/RoleTest.php)
- [packages/Webkul/User/tests/Feature/UserTest.php](packages/Webkul/User/tests/Feature/UserTest.php)

</details>



The User Management system in UnoPim is responsible for managing administrator accounts, roles, and permissions that control access to the admin interface. This system enables secure authentication and granular authorization through a role-based access control (RBAC) model.

For information about the API authentication system, see [API Authentication](#8.2).

## Core Components

The User Management system consists of several key components that work together to provide comprehensive user administration capabilities.

```mermaid
graph TD
    subgraph "User Management Components"
        AdminModel["Admin Model"]
        RoleModel["Role Model"]
        ACLSystem["ACL System"]
        UserController["User Controller"]
        RoleController["Role Controller"]
    end

    subgraph "UI Components"
        UserDataGrid["User DataGrid"]
        UserForm["User Form"]
        RoleForm["Role Form"]
        AccountSettings["Account Settings"]
    end

    subgraph "Security Components"
        AuthMiddleware["Auth Middleware"]
        ACLMiddleware["ACL Middleware"]
        Validation["Validation Rules"]
    end

    AdminModel --> RoleModel
    ACLSystem --> RoleModel
    
    UserController --> AdminModel
    UserController --> RoleModel
    RoleController --> RoleModel
    
    UserDataGrid --> AdminModel
    UserForm --> AdminModel
    RoleForm --> RoleModel
    AccountSettings --> AdminModel
    
    AuthMiddleware --> AdminModel
    ACLMiddleware --> ACLSystem
    Validation --> UserForm
    Validation --> RoleForm
```

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:17-29](), [packages/Webkul/User/tests/Feature/RoleTest.php:1-9]()

## Admin Model

The Admin model represents administrator users who can access the UnoPim admin interface. Each admin account is associated with a role that determines their access permissions.

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| name | string | The administrator's display name |
| email | string | Email address used for login (unique) |
| password | string | Hashed password for authentication |
| role_id | integer | Foreign key to the assigned role |
| status | boolean | Whether the account is active (1) or inactive (0) |
| timezone | string | User's preferred timezone |
| ui_locale_id | integer | Foreign key to UI language preference |
| image | string | Path to profile image (optional) |
| api_token | string | Token for API authentication |

Sources: [packages/Webkul/User/src/Database/Factories/AdminFactory.php:24-33](), [packages/Webkul/User/tests/Feature/UserTest.php:6]()

## Role and Permission System

UnoPim implements a role-based access control system where each administrator is assigned a role that defines their permissions.

### Role Types

Roles can have one of two permission types:

1. **All**: Grants complete access to all system functionality
2. **Custom**: Allows specific permissions to be assigned to the role

Custom roles contain an array of specific permission codes that control access to different parts of the admin interface.

```mermaid
graph TD
    subgraph "Role-Permission System"
        Admin["Admin User"]
        Role["Role"]
        PermissionType["Permission Type<br>- All<br>- Custom"]
        Permissions["Permissions Array<br>(for Custom type)"]
        
        ACLMiddleware["ACL Middleware"]
        Route["Admin Routes"]
    end
    
    Admin -->|"has one"| Role
    Role -->|"has"| PermissionType
    PermissionType -->|"if Custom"| Permissions
    
    ACLMiddleware -->|"checks"| Role
    ACLMiddleware -->|"guards"| Route
    
    Permissions -->|"controls access to"| Route
```

Sources: [packages/Webkul/User/tests/Feature/RoleTest.php:44-62](), [packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php]()

### Permission Structure

Permissions are organized hierarchically, with parent permissions granting access to child permissions. For example, a user with the `settings` permission can access all settings modules, while a user with only `settings.users` can only access user management.

Sources: [packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php:12-18](), [packages/Webkul/Admin/tests/Feature/Acl/Settings/UserAclTest.php]()

## User Management Operations

The UserController handles all operations related to administrator accounts.

### Listing Users

Users are displayed in a DataGrid with filtering and sorting capabilities:

```mermaid
sequenceDiagram
    participant Client
    participant UserController
    participant UserDataGrid
    participant AdminRepository

    Client->>UserController: GET /admin/settings/users
    UserController->>UserDataGrid: app(UserDataGrid::class)->toJson()
    UserDataGrid->>AdminRepository: Query users
    AdminRepository-->>UserDataGrid: Return users collection
    UserDataGrid-->>UserController: Return formatted JSON
    UserController-->>Client: Return DataGrid view
```

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:35-44](), [packages/Webkul/User/tests/Feature/UserTest.php:29-45]()

### Creating Users

New admin users are created with:

1. Basic information (name, email)
2. Password (hashed using bcrypt)
3. Role assignment
4. UI locale and timezone
5. Status (active/inactive)
6. Optional profile image

The system also generates an API token for new users.

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:49-86](), [packages/Webkul/User/tests/Feature/UserTest.php:47-66]()

### Updating Users

User information can be updated, with special validation to ensure:

1. Critical users (those with "All" permission type) aren't deactivated if they're the last admin with full access
2. The last admin with "All" access doesn't have their role changed

Profile images can be:
- Uploaded new
- Kept unchanged
- Removed entirely

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:111-150](), [packages/Webkul/User/tests/Feature/UserTest.php:68-94]()

### Deleting Users

Users can be deleted unless:

1. They are the last admin user in the system
2. They are attempting to delete themselves

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:157-187](), [packages/Webkul/User/tests/Feature/UserTest.php:190-205]()

## Account Management

Administrators can manage their own account settings, including:

1. Personal information (name, email)
2. Password changes
3. Timezone and locale preferences
4. Profile image

Account updates require current password verification for security.

Sources: [packages/Webkul/User/tests/Feature/UserTest.php:262-399]()

## Security Mechanisms

The User Management system implements several security measures:

### Validation Rules

Strict validation is enforced for:
- Email format
- Password confirmation
- Name requirements
- Required fields

```mermaid
flowchart TD
    UserInput["User Input"]
    ValidationRules["Validation Rules"]
    UserController["User Controller"]
    Database["Database"]
    
    UserInput -->|"submitted to"| ValidationRules
    ValidationRules -->|"if valid"| UserController
    ValidationRules -->|"if invalid"| ErrorResponse["Error Response"]
    UserController -->|"creates/updates"| Database
```

Sources: [packages/Webkul/User/tests/Feature/UserTest.php:207-225](), [lang/en_US/validation.php]()

### System Integrity Protection

Several safeguards prevent system lockout:

1. Cannot delete the last admin user
2. Cannot deactivate the last admin with full access
3. Self-deletion is prevented
4. Role changes are restricted if it would remove all admins with full access

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:250-289](), [packages/Webkul/User/tests/Feature/UserTest.php:254-260]()

## ACL (Access Control List) System

The ACL system controls which parts of the admin interface users can access based on their role's permissions.

### Permission Checking Flow

```mermaid
flowchart TD
    Request["Admin Request"]
    AuthMiddleware["Auth Middleware"]
    ACLMiddleware["ACL Middleware"]
    AdminUser["Admin User"]
    Role["User's Role"]
    RoutePermission["Required Permission for Route"]
    
    Request -->|"passes through"| AuthMiddleware
    AuthMiddleware -->|"authenticated as"| AdminUser
    AdminUser -->|"has"| Role
    Request -->|"passes through"| ACLMiddleware
    ACLMiddleware -->|"checks"| Role
    ACLMiddleware -->|"against"| RoutePermission
    
    RoutePermission -->|"if allowed"| AllowAccess["Allow Access"]
    RoutePermission -->|"if denied"| DenyAccess["Return 401 Unauthorized"]
```

The ACL system is used throughout the admin interface to limit access to specific functionalities. For example, a user with the `settings.users` permission can view the users list but without `settings.users.create` they cannot create new users.

Sources: [packages/Webkul/Admin/tests/Feature/Acl/Settings/RoleAclTest.php](), [packages/Webkul/Admin/tests/Feature/Acl/Settings/ChannelAclTest.php](), [packages/Webkul/Admin/tests/Feature/Acl/Settings/LocaleAclTest.php](), [packages/Webkul/Admin/tests/Feature/Acl/Settings/CurrencyAclTest.php]()

## Event System Integration

The User Management system triggers events at key points to allow other components to respond to user-related actions:

1. Before and after user creation: `user.admin.create.before`, `user.admin.create.after`
2. Before and after user updates: `user.admin.update.before`, `user.admin.update.after`
3. Before and after user deletion: `user.admin.delete.before`, `user.admin.delete.after`
4. After password updates: `admin.password.update.after`

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:68-81](), [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:123-145]()

## Integration with Other Components

The User Management system interacts with several other UnoPim components:

1. **File Storage**: For handling profile images
2. **Localization**: For managing UI language preferences
3. **Data Transfer**: User ID is tracked with import/export jobs
4. **Notification System**: Users receive notifications for system events

Sources: [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php:266-286]()

## Best Practices for User Management

When administering the UnoPim system, follow these best practices:

1. **Principle of Least Privilege**: Assign users only the permissions they need to perform their job functions
2. **Regular Audits**: Periodically review user accounts and remove unnecessary access
3. **Strong Passwords**: Enforce strong password policies
4. **Role-Based Administration**: Create roles that align with job functions rather than creating permissions for individual users
5. **Deactivation vs. Deletion**: Consider deactivating accounts rather than deleting them to maintain audit history

---

