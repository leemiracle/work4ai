<!-- source: DeepWiki mcp.deepwiki.com · repo e-m-b-a/embark · page 5 User Management and Security · fetched 2026-11-16 -->

# User Management and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embark/reporter/tests.py](embark/reporter/tests.py)
- [embark/uploader/tests.py](embark/uploader/tests.py)
- [embark/users/admin.py](embark/users/admin.py)
- [embark/users/apps.py](embark/users/apps.py)
- [embark/users/decorators.py](embark/users/decorators.py)
- [embark/users/forms.py](embark/users/forms.py)
- [embark/users/models.py](embark/users/models.py)
- [embark/users/tests.py](embark/users/tests.py)
- [embark/users/urls.py](embark/users/urls.py)
- [embark/users/views.py](embark/users/views.py)

</details>



This document covers EMBArk's comprehensive user management and security systems, including authentication, authorization, API key management, and user account lifecycle management. The system provides both web-based session authentication and API key authentication for programmatic access.

For information about the overall system architecture, see [Overview](#1). For details on the web interface components, see [User Interface](#4).

## Authentication System

EMBArk implements a dual authentication system supporting both web-based session authentication and API key authentication for programmatic access.

### Web Authentication Flow

```mermaid
sequenceDiagram
    participant Browser as "Web Browser"
    participant LoginView as "embark_login"
    participant Django as "Django Auth"
    participant Database as "User Database"
    
    Browser->>LoginView: "POST /login/ with credentials"
    LoginView->>Django: "authenticate(username, password)"
    Django->>Database: "Query User model"
    Database-->>Django: "User object"
    Django-->>LoginView: "Authenticated user"
    LoginView->>Django: "login(request, user)"
    LoginView-->>Browser: "Redirect to uploader-home"
```

The web authentication system centers around the `embark_login` view which processes user credentials using Django's built-in authentication framework. Upon successful authentication, the system establishes a session and redirects users to the main application interface.

**Sources:** [embark/users/views.py:92-116](), [embark/users/urls.py:12]()

### API Key Authentication

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Decorator as "require_api_key"
    participant Database as "User Database"
    participant View as "Protected View"
    
    Client->>Decorator: "Request with Authorization header"
    Decorator->>Database: "User.objects.get(api_key=key)"
    alt "Valid API Key"
        Database-->>Decorator: "User object"
        Decorator->>Client: "Set request.api_user"
        Decorator->>View: "Execute protected view"
        View-->>Client: "JSON response"
    else "Invalid API Key"
        Database-->>Decorator: "User.DoesNotExist"
        Decorator-->>Client: "401 Unauthorized"
    end
```

The `require_api_key` decorator provides API authentication by validating API keys sent in the `Authorization` header or as a GET parameter. This enables programmatic access to EMBArk's functionality.

**Sources:** [embark/users/decorators.py:10-29](), [embark/users/views.py:345-348]()

## User Registration and Activation

### Registration Process

The user registration system implements a multi-step process with optional email verification:

| Step | Component | Description |
|------|-----------|-------------|
| 1 | `SignUpForm` | Validates user input and password requirements |
| 2 | `User.objects.create()` | Creates inactive user account |
| 3 | `default_token_generator` | Generates activation token |
| 4 | Email dispatch | Sends activation link (if `EMAIL_ACTIVE=True`) |
| 5 | `activate_user()` | Activates account and assigns default permissions |

```mermaid
flowchart TD
    Start["User submits registration form"] 
    Validate["SignUpForm validation"]
    CreateUser["Create User with is_active=False"]
    AddToGroup["Add to New_User group"]
    GenToken["Generate activation token"]
    EmailCheck{"EMAIL_ACTIVE?"}
    SendEmail["Send activation email"]
    AutoActivate["Auto-activate user"]
    SetPermissions["Set default permissions"]
    Redirect["Redirect to login"]
    
    Start --> Validate
    Validate --> CreateUser
    CreateUser --> AddToGroup
    AddToGroup --> GenToken
    GenToken --> EmailCheck
    EmailCheck -->|True| SendEmail
    EmailCheck -->|False| AutoActivate
    SendEmail --> Redirect
    AutoActivate --> SetPermissions
    SetPermissions --> Redirect
```

**Sources:** [embark/users/views.py:46-88](), [embark/users/views.py:276-298](), [embark/users/forms.py:17-57]()

## Permission System

EMBArk implements a granular permission system with specific permissions for different functional areas:

### Permission Hierarchy

```mermaid
graph TD
    User["User Model"] --> Permissions["User Permissions"]
    
    Permissions --> UserPerm["user_permission"]
    Permissions --> TrackerPerm["tracker_permission"] 
    Permissions --> UpdaterPerm["updater_permission"]
    Permissions --> UploaderMin["uploader_permission_minimal"]
    Permissions --> UploaderAdv["uploader_permission_advanced"]
    Permissions --> PorterPerm["porter_permission"]
    Permissions --> ReporterPerm["reporter_permission"]
    Permissions --> DashMin["dashboard_permission_minimal"]
    Permissions --> DashAdv["dashboard_permission_advanced"]
    Permissions --> WorkerPerm["worker_permission"]
    Permissions --> SettingsPerm["settings_permission"]
    
    UserPerm --> BasicAccess["Basic user interface access"]
    TrackerPerm --> DeviceTracking["Device tracking functionality"]
    UploaderMin --> FileUpload["Basic firmware upload"]
    UploaderAdv --> AdvUpload["Advanced upload features"]
    DashMin --> ViewReports["View analysis reports"]
    DashAdv --> ManageAnalyses["Manage analysis lifecycle"]
    WorkerPerm --> WorkerConfig["Configure distributed workers"]
    SettingsPerm --> SystemConfig["System configuration access"]
```

The permission system controls access to specific views using Django's `@permission_required` decorator. New users automatically receive a default permission set upon activation.

**Sources:** [embark/users/models.py:24-38](), [embark/users/views.py:282-295]()

### Permission Enforcement

Views are protected using permission decorators that verify user authorization:

```python
@permission_required("users.user_permission", login_url='/')
@login_required(login_url='/' + settings.LOGIN_URL)
def protected_view(request):
    # View implementation
```

**Sources:** [embark/users/views.py:35](), [embark/users/views.py:214-216]()

## API Authentication Implementation

### API Key Generation

Users can generate API keys through the web interface, which creates a secure token for programmatic access:

```mermaid
flowchart LR
    User["Authenticated User"] --> GenerateKey["generate_api_key view"]
    GenerateKey --> CreateToken["secrets.token_urlsafe(32)"]
    CreateToken --> SaveKey["Save to user.api_key field"]
    SaveKey --> DisplayKey["Display key to user"]
    DisplayKey --> APIAccess["Enable API access"]
```

The `generate_api_key` view creates a 32-byte URL-safe token that serves as the user's API authentication credential.

**Sources:** [embark/users/views.py:336-342](), [embark/users/tests.py:56-69]()

### API Key Validation

The `require_api_key` decorator validates API keys for protected endpoints:

```python
def require_api_key(view_func):
    @wraps(view_func)
    def _wrapped_view(*args, **kwargs):
        request = args[0] if isinstance(args[0], HttpRequest) else args[1]
        api_key = request.headers.get("Authorization") or request.GET.get("api_key")
        if not api_key:
            return JsonResponse({"error": "Missing API key"}, status=401)
        try:
            user = User.objects.get(api_key=api_key)
            request.api_user = user
        except User.DoesNotExist:
            return JsonResponse({'error': 'Invalid API key'}, status=401)
        return view_func(*args, **kwargs)
    return _wrapped_view
```

**Sources:** [embark/users/decorators.py:10-29]()

## User Model and Team Management

### User Model Structure

The `User` model extends Django's `AbstractUser` with additional fields for EMBArk-specific functionality:

| Field | Type | Purpose |
|-------|------|---------|
| `timezone` | CharField | User's preferred timezone |
| `email` | EmailField | Unique email address |
| `team` | ForeignKey | Associated team membership |
| `is_active_member` | BooleanField | Team membership status |
| `api_key` | CharField | API authentication token |

**Sources:** [embark/users/models.py:17-23]()

### Team Management

The `Team` model enables group-based user organization:

```mermaid
erDiagram
    Team {
        string name PK
        boolean is_active
        datetime created
        datetime modified
    }
    
    User {
        string username
        string email
        string timezone
        string api_key
        boolean is_active_member
        int team_id FK
    }
    
    Team ||--o{ User : "has members"
```

Teams provide organizational structure and can be used for access control and resource management.

**Sources:** [embark/users/models.py:10-15]()

## Security Features

### Password Management

EMBArk provides comprehensive password management functionality:

- **Password Change**: Authenticated users can change passwords through `password_change` view
- **Password Reset**: Users can reset forgotten passwords via email using `reset_password` view
- **Password Validation**: Enforces Django's password validation rules during registration

**Sources:** [embark/users/views.py:129-172](), [embark/users/views.py:321-330]()

### Account Security

#### Account Deactivation

Users can deactivate their accounts through a secure process:

```mermaid
sequenceDiagram
    participant User as "User"
    participant AccDelete as "acc_delete view"
    participant Email as "Email System"
    participant Database as "User Database"
    
    User->>AccDelete: "Request account deletion"
    AccDelete->>Email: "Send confirmation email"
    alt "Email enabled"
        Email-->>User: "Confirmation email"
        User->>AccDelete: "Confirm via email link"
    else "Email disabled"
        AccDelete->>Database: "Deactivate immediately"
    end
    AccDelete->>Database: "Set is_active=False"
    AccDelete-->>User: "Redirect to login"
```

**Sources:** [embark/users/views.py:178-205]()

### Session Management

EMBArk leverages Django's session framework with custom enhancements:

- **Timezone Persistence**: User timezone preferences are stored in session
- **Session Security**: Sessions are managed through Django's secure session framework
- **Admin Visibility**: Session data is visible in Django admin for debugging

**Sources:** [embark/users/views.py:104](), [embark/users/admin.py:18-26]()

### Testing and Validation

The system includes comprehensive tests covering:

- API key generation and validation
- Authentication workflows
- User registration processes
- Permission enforcement
- Security boundary testing

**Sources:** [embark/users/tests.py](), [embark/uploader/tests.py:20-36](), [embark/reporter/tests.py:117-123]()

---

