<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/FACT_core · page 8 Security and User Management · fetched 2026-11-16 -->

# Security and User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/manage_users.py](src/manage_users.py)
- [src/test/integration/web_interface/test_filter.py](src/test/integration/web_interface/test_filter.py)
- [src/test/unit/test_manage_users.py](src/test/unit/test_manage_users.py)
- [src/test/unit/web_interface/security/test_user_role_db_interface.py](src/test/unit/web_interface/security/test_user_role_db_interface.py)
- [src/web_interface/components/component_base.py](src/web_interface/components/component_base.py)
- [src/web_interface/frontend_main.py](src/web_interface/frontend_main.py)
- [src/web_interface/security/authentication.py](src/web_interface/security/authentication.py)
- [src/web_interface/security/decorator.py](src/web_interface/security/decorator.py)
- [src/web_interface/security/privileges.py](src/web_interface/security/privileges.py)
- [src/web_interface/security/user_role_db_interface.py](src/web_interface/security/user_role_db_interface.py)
- [src/web_interface/static/js/show_analysis_summary.js](src/web_interface/static/js/show_analysis_summary.js)
- [src/web_interface/templates/generic_view/tags.html](src/web_interface/templates/generic_view/tags.html)
- [src/web_interface/templates/summary.html](src/web_interface/templates/summary.html)

</details>



## Purpose and Scope

This document describes FACT's authentication and authorization system, including user management, role-based access control, and privilege enforcement. The system implements a hierarchical role model with granular permissions to control access to various FACT features.

For information about system configuration including authentication settings, see [Configuration](#2.2). For REST API authentication details, see [REST API](#9).

---

## Authentication System

FACT uses Flask-Security to provide authentication through two mechanisms: traditional form-based login and API key-based authentication for programmatic access.

### Flask-Security Integration

The authentication system is initialized in `add_flask_security_to_app()` which creates a SQLAlchemy database and user datastore:

```mermaid
graph TB
    subgraph "Authentication Flow"
        Login["Form-Based Login<br/>CustomLoginForm"]
        APIKey["API Key Auth<br/>Authorization header"]
        Security["Flask-Security<br/>Security instance"]
    end
    
    subgraph "User Storage"
        UserModel["User Model<br/>SQLAlchemy"]
        RoleModel["Role Model<br/>SQLAlchemy"]
        RolesUsers["roles_users<br/>Association table"]
    end
    
    subgraph "Validation"
        SessionMgr["Session Manager<br/>Flask session"]
        RequestLoader["Request Loader<br/>load_user_from_request"]
    end
    
    Login --> Security
    APIKey --> RequestLoader
    RequestLoader --> Security
    Security --> SessionMgr
    Security --> UserModel
    UserModel --> RolesUsers
    RoleModel --> RolesUsers
```

**Sources:** [src/web_interface/security/authentication.py:15-27](), [src/web_interface/security/authentication.py:30-52]()

### User and Role Models

The database schema defines two primary models with a many-to-many relationship:

| Model | Fields | Description |
|-------|--------|-------------|
| `User` | `id`, `api_key`, `email`, `password`, `active`, `confirmed_at`, `roles`, `fs_uniquifier` | User account with authentication credentials |
| `Role` | `id`, `name`, `description` | Named role with associated privileges |

The `User` model includes an auto-generated `api_key` field created by `_build_api_key()` using 32 bytes of random data encoded in base64.

**Sources:** [src/web_interface/security/authentication.py:30-52]()

### Form-Based Login

The system uses a `CustomLoginForm` that allows usernames instead of requiring email addresses:

```python
class CustomLoginForm(LoginForm):
    email = StringField('username', [DataRequired()])
```

This form is passed to Flask-Security during initialization at [src/web_interface/security/authentication.py:21-24]().

**Sources:** [src/web_interface/security/authentication.py:21-24]()

### API Key Authentication

API key authentication is handled through the `Authorization` HTTP header. The request loader checks for API keys in incoming requests:

```mermaid
graph LR
    Request["HTTP Request"] --> Header["Authorization header"]
    Header --> Loader["load_user_from_request"]
    Loader --> Query["user_datastore.find_user"]
    Query --> User["User object"]
    Query --> None["None"]
    User --> Authenticated["Authenticated"]
    None --> Anonymous["Anonymous"]
```

**Sources:** [src/web_interface/security/authentication.py:55-63]()

### Authentication Configuration

Authentication can be enabled or disabled via configuration. When disabled, the `roles_accepted` decorator allows all requests through:

```python
def roles_accepted(*roles, no_role_needed: bool = False):
    if not config.frontend.authentication.enabled or no_role_needed:
        return fn(*args, **kwargs)
    return original_decorator(*roles)(fn)(*args, **kwargs)
```

**Sources:** [src/web_interface/security/decorator.py:8-18]()

---

## Role-Based Access Control

FACT implements a hierarchical role system with 5 roles and 13 distinct privileges.

### Role Hierarchy

```mermaid
graph TB
    Superuser["superuser<br/>Full system access"]
    Senior["senior_analyst<br/>Analysis + submission"]
    Analyst["analyst<br/>Analysis only"]
    GuestAnalyst["guest_analyst<br/>Basic viewing"]
    Guest["guest<br/>Status only"]
    
    Superuser -->|"higher privilege"| Senior
    Senior -->|"higher privilege"| Analyst
    Analyst -->|"higher privilege"| GuestAnalyst
    GuestAnalyst -->|"higher privilege"| Guest
    
    Superuser -.->|"inherits all privileges"| All["All 13 privileges"]
    Senior -.->|"excludes"| Admin["Administrative privileges"]
    Analyst -.->|"excludes"| Submission["Submission privileges"]
    GuestAnalyst -.->|"limited to"| Basic["Basic viewing"]
    Guest -.->|"limited to"| Status["Status only"]
```

The roles are defined in `ROLES` list at [src/web_interface/security/privileges.py:1]().

**Sources:** [src/web_interface/security/privileges.py:1]()

### Privilege System

The system defines 13 privileges organized into functional categories:

| Category | Privileges | Roles |
|----------|-----------|-------|
| **Administrative** | `delete`, `manage_users`, `view_logs` | `superuser` only |
| **Analysis Submission** | `submit_analysis`, `cancel_analysis`, `download` | `superuser`, `senior_analyst` |
| **Search** | `advanced_search`, `pattern_search`, `basic_search` | `superuser`, `senior_analyst`, `analyst` (guest_analyst for basic) |
| **General** | `compare`, `comment`, `view_analysis`, `view_profile` | Varies by privilege |
| **Basic** | `status` | All roles |

The privilege mapping is defined in the `PRIVILEGES` dictionary:

**Sources:** [src/web_interface/security/privileges.py:3-18]()

### Privilege Enforcement

Privileges are enforced through two mechanisms:

#### 1. Route Decorators

The `@roles_accepted` decorator protects route handlers:

```python
@roles_accepted('superuser', 'senior_analyst')
def delete_firmware(self, uid):
    # Only superuser and senior_analyst can execute
```

**Sources:** [src/web_interface/security/decorator.py:8-18]()

#### 2. Runtime Checks

The `user_has_privilege()` function performs runtime privilege checks:

```python
def user_has_privilege(user, privilege='delete'):
    return _auth_is_disabled(user) or any(user.has_role(role) for role in PRIVILEGES[privilege])
```

This function returns `True` if authentication is disabled or if the user has any role that grants the specified privilege.

**Sources:** [src/web_interface/security/authentication.py:76-77]()

```mermaid
graph TB
    Route["Route Handler"] --> Decorator["@roles_accepted"]
    Decorator --> AuthCheck{"Authentication<br/>enabled?"}
    AuthCheck -->|"No"| Allow["Allow access"]
    AuthCheck -->|"Yes"| RoleCheck{"User has<br/>required role?"}
    RoleCheck -->|"Yes"| Allow
    RoleCheck -->|"No"| Deny["HTTP 403 Forbidden"]
    
    Runtime["Runtime Check"] --> PrivFunc["user_has_privilege"]
    PrivFunc --> AuthCheck2{"Authentication<br/>enabled?"}
    AuthCheck2 -->|"No"| ReturnTrue["Return True"]
    AuthCheck2 -->|"Yes"| PrivCheck{"User role in<br/>PRIVILEGES[privilege]?"}
    PrivCheck -->|"Yes"| ReturnTrue
    PrivCheck -->|"No"| ReturnFalse["Return False"]
```

**Sources:** [src/web_interface/security/decorator.py:8-18](), [src/web_interface/security/authentication.py:76-77]()

---

## User Management Interfaces

FACT provides two interfaces for user management: a command-line tool and a web-based interface.

### CLI Tool: manage_users.py

The `manage_users.py` script provides an interactive terminal interface for user administration:

```mermaid
graph TB
    CLI["manage_users.py"] --> ArgParse["setup_argparse<br/>-C config file"]
    ArgParse --> LoadConfig["config.load"]
    LoadConfig --> CreateApp["create_app"]
    CreateApp --> AddSecurity["add_flask_security_to_app"]
    AddSecurity --> PromptLoop["prompt_loop"]
    
    subgraph "Actions Class"
        CreateUser["create_user"]
        DeleteUser["delete_user"]
        CreateRole["create_role"]
        AddRole["add_role_to_user"]
        RemoveRole["remove_role_from_user"]
        GetAPIKey["get_apikey_for_user"]
        ListUsers["list_all_users"]
        Help["help"]
        Exit["exit"]
    end
    
    PromptLoop --> Actions["Actions instance"]
    Actions --> CreateUser
    Actions --> DeleteUser
    Actions --> CreateRole
    Actions --> AddRole
    Actions --> RemoveRole
    Actions --> GetAPIKey
    Actions --> ListUsers
    Actions --> Help
    Actions --> Exit
```

**Sources:** [src/manage_users.py:42-247]()

#### Available Actions

The `Actions` class implements the following operations:

| Action | Method | Description |
|--------|--------|-------------|
| `create_user` | `create_user()` | Create new user with password validation |
| `delete_user` | `delete_user()` | Remove existing user |
| `create_role` | `create_role()` | Create new role |
| `add_role_to_user` | `add_role_to_user()` | Assign role to user |
| `remove_role_from_user` | `remove_role_from_user()` | Remove role from user |
| `get_apikey_for_user` | `get_apikey_for_user()` | Retrieve user's API key |
| `list_all_users` | `list_all_users()` | Display all users and their roles |
| `help` | `help()` | Show available actions |
| `exit` | `exit()` | Quit application |

**Sources:** [src/manage_users.py:51-186]()

#### User Creation Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as manage_users.py
    participant Validator as ActionValidatorReverse
    participant Actions
    participant Store as user_datastore
    participant DB
    
    User->>CLI: create_user
    CLI->>Validator: Check username not exists
    Validator-->>CLI: Valid
    CLI->>User: Prompt password
    User->>CLI: Enter password
    CLI->>CLI: password_is_legal()
    CLI->>Actions: create_user()
    Actions->>Store: create_user(email, hash_password, roles=['guest'])
    Store->>DB: INSERT user
    Actions->>DB: session.commit()
    DB-->>User: User created
```

New users are automatically assigned the `guest` role by default at [src/manage_users.py:100]().

**Sources:** [src/manage_users.py:86-101](), [src/helperFunctions/web_interface.py]()

#### Role Management

The CLI uses `WordCompleter` for tab completion and validators to ensure data integrity:

- `ActionValidator`: Ensures item exists before operation (e.g., user must exist before deletion)
- `ActionValidatorReverse`: Ensures item doesn't exist (e.g., username must be unique)

**Sources:** [src/manage_users.py:86-160](), [src/web_interface/security/terminal_validators.py]()

### Web-Based User Management

The `UserManagementRoutes` component provides web interface for user administration, initialized in `WebFrontEnd._setup_app()`:

```python
UserManagementRoutes(**base_args, user_db=self.user_db, user_db_interface=self.user_datastore)
```

This component extends `ComponentBase` and uses the `@AppRoute` decorator to register endpoints.

**Sources:** [src/web_interface/frontend_main.py:46](), [src/web_interface/components/user_management_routes.py]()

---

## Database Layer

### User Role Database Interface

The `UserRoleDbInterface` class extends `SQLAlchemyUserDatastore` with additional methods:

```mermaid
graph TB
    Interface["UserRoleDbInterface"] --> BaseClass["SQLAlchemyUserDatastore<br/>Flask-Security"]
    
    subgraph "Extended Methods"
        ListUsers["list_users()<br/>Query all users"]
        ListRoles["list_roles()<br/>Query all roles"]
        PassCheck["password_is_correct()<br/>Verify password"]
        ChangePass["change_password()<br/>Update password"]
        UserExists["user_exists()<br/>Check user exists"]
        RoleExists["role_exists()<br/>Check role exists"]
    end
    
    Interface --> ListUsers
    Interface --> ListRoles
    Interface --> PassCheck
    Interface --> ChangePass
    Interface --> UserExists
    Interface --> RoleExists
    
    ListUsers --> UserModel["User.query.all()"]
    ListRoles --> RoleModel["Role.query.all()"]
    PassCheck --> VerifyPass["verify_password()"]
    ChangePass --> HashPass["hash_password()"]
```

**Sources:** [src/web_interface/security/user_role_db_interface.py:5-27]()

### Database Operations

Key database operations implemented:

#### Password Management

```python
def password_is_correct(self, user_name, password):
    user = self.find_user(email=user_name)
    return verify_password(password, user.password)

def change_password(self, user_name, password):
    user = self.find_user(email=user_name)
    user.password = hash_password(password)
    self.put(user)
```

Passwords are hashed using Flask-Security's `hash_password()` function which uses the configured salt.

**Sources:** [src/web_interface/security/user_role_db_interface.py:12-19]()

#### User and Role Queries

```python
def list_users(self):
    return self.user_model.query.all()

def user_exists(self, user_name):
    user = self.find_user(email=user_name)
    return bool(user)
```

**Sources:** [src/web_interface/security/user_role_db_interface.py:6-23]()

### Integration with Flask Application

The security system is integrated into the Flask application in two locations:

1. **Web Frontend**: Initialized in `WebFrontEnd._setup_app()` at [src/web_interface/frontend_main.py:36]()
2. **CLI Tool**: Initialized in `main()` at [src/manage_users.py:239]()

Both use the same `add_flask_security_to_app()` function to ensure consistent behavior.

```mermaid
graph TB
    subgraph "Web Frontend"
        WebMain["WebFrontEnd.__init__"] --> SetupApp["_setup_app()"]
        SetupApp --> CreateApp1["create_app()"]
        CreateApp1 --> AddSec1["add_flask_security_to_app()"]
        AddSec1 --> Routes["UserManagementRoutes"]
    end
    
    subgraph "CLI Tool"
        CLIMain["manage_users.main()"] --> LoadCfg["config.load()"]
        LoadCfg --> CreateApp2["create_app()"]
        CreateApp2 --> AddSec2["add_flask_security_to_app()"]
        AddSec2 --> Loop["prompt_loop()"]
    end
    
    AddSec1 --> SecurityFunc["add_flask_security_to_app()"]
    AddSec2 --> SecurityFunc
    SecurityFunc --> CreateDatastore["create_user_datastore()"]
    CreateDatastore --> Security["Flask-Security instance"]
```

**Sources:** [src/web_interface/frontend_main.py:34-36](), [src/manage_users.py:235-241]()

---

## Security Configuration

Authentication configuration is managed through the TOML configuration file. Key settings include:

| Setting | Location | Description |
|---------|----------|-------------|
| `authentication.enabled` | `config.frontend.authentication.enabled` | Enable/disable authentication system |
| `authentication.user_database` | Flask config `SQLALCHEMY_DATABASE_URI` | Database connection string for user storage |
| `authentication.password_salt` | Flask config `SECURITY_PASSWORD_SALT` | Salt for password hashing |

When authentication is disabled, all privilege checks pass automatically through `_auth_is_disabled()` at [src/web_interface/security/authentication.py:71-73]().

**Sources:** [src/web_interface/security/decorator.py:12](), [src/web_interface/security/authentication.py:71-77]()

---

## Testing Infrastructure

The security system includes comprehensive test coverage:

### Unit Tests

- **User Creation and Retrieval**: Verify user creation, querying, and password validation ([src/test/unit/web_interface/security/test_user_role_db_interface.py:23-29]())
- **Role Management**: Test role creation and existence checks ([src/test/unit/web_interface/security/test_user_role_db_interface.py:58-62]())
- **Password Security**: Ensure passwords are hashed, not stored in plaintext ([src/test/unit/test_manage_users.py:115-124]())

### Integration Tests

The CLI tool is tested through simulated user interactions using `PromptSession` with `create_pipe_input()`:

```python
@use_memory_db
def test_integration_try_actions(action_and_inputs, prompt):
    action_and_inputs.append('exit')
    for action in action_and_inputs:
        prompt.input.send_text(f'{action}\n')
    test_app, store, db = _setup_frontend()
    start_user_management(test_app, store, db, prompt.session)
```

The `@use_memory_db` decorator configures an in-memory SQLite database for isolated testing.

**Sources:** [src/test/unit/test_manage_users.py:56-90](), [src/test/unit/test_manage_users.py:13-21]()

---

## Summary

FACT's security system provides:

1. **Dual Authentication**: Form-based login for web users and API key authentication for programmatic access
2. **Hierarchical RBAC**: 5 roles with 13 granular privileges controlling access to system features
3. **Flexible Management**: Both CLI (`manage_users.py`) and web-based interfaces for user administration
4. **Configurable Security**: Can be enabled/disabled through configuration, with automatic bypass when disabled
5. **Database Integration**: SQLAlchemy-based storage with Flask-Security providing authentication primitives

The system ensures that destructive operations (delete, manage_users) are restricted to superusers, submission capabilities to senior_analyst and above, and provides graduated access levels for viewing and searching firmware data.

---

