<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMined/PySyft · page 4 User Management · fetched 2026-11-19 -->

# User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/syft/src/syft/client/__init__.py](packages/syft/src/syft/client/__init__.py)
- [packages/syft/src/syft/client/api.py](packages/syft/src/syft/client/api.py)
- [packages/syft/src/syft/client/client.py](packages/syft/src/syft/client/client.py)
- [packages/syft/src/syft/protocol/protocol_version.json](packages/syft/src/syft/protocol/protocol_version.json)
- [packages/syft/src/syft/service/action/action_object.py](packages/syft/src/syft/service/action/action_object.py)
- [packages/syft/src/syft/service/action/action_service.py](packages/syft/src/syft/service/action/action_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/code/user_code_service.py](packages/syft/src/syft/service/code/user_code_service.py)
- [packages/syft/src/syft/service/dataset/dataset.py](packages/syft/src/syft/service/dataset/dataset.py)
- [packages/syft/src/syft/service/dataset/dataset_service.py](packages/syft/src/syft/service/dataset/dataset_service.py)
- [packages/syft/src/syft/service/job/job_service.py](packages/syft/src/syft/service/job/job_service.py)
- [packages/syft/src/syft/service/job/job_stash.py](packages/syft/src/syft/service/job/job_stash.py)
- [packages/syft/src/syft/service/notification/email_templates.py](packages/syft/src/syft/service/notification/email_templates.py)
- [packages/syft/src/syft/service/notification/notification_service.py](packages/syft/src/syft/service/notification/notification_service.py)
- [packages/syft/src/syft/service/notification/notification_stash.py](packages/syft/src/syft/service/notification/notification_stash.py)
- [packages/syft/src/syft/service/notification/notifications.py](packages/syft/src/syft/service/notification/notifications.py)
- [packages/syft/src/syft/service/notifier/notifier.py](packages/syft/src/syft/service/notifier/notifier.py)
- [packages/syft/src/syft/service/notifier/notifier_service.py](packages/syft/src/syft/service/notifier/notifier_service.py)
- [packages/syft/src/syft/service/notifier/notifier_stash.py](packages/syft/src/syft/service/notifier/notifier_stash.py)
- [packages/syft/src/syft/service/notifier/smtp_client.py](packages/syft/src/syft/service/notifier/smtp_client.py)
- [packages/syft/src/syft/service/policy/policy.py](packages/syft/src/syft/service/policy/policy.py)
- [packages/syft/src/syft/service/project/project.py](packages/syft/src/syft/service/project/project.py)
- [packages/syft/src/syft/service/project/project_service.py](packages/syft/src/syft/service/project/project_service.py)
- [packages/syft/src/syft/service/project/project_stash.py](packages/syft/src/syft/service/project/project_stash.py)
- [packages/syft/src/syft/service/queue/base_queue.py](packages/syft/src/syft/service/queue/base_queue.py)
- [packages/syft/src/syft/service/queue/queue.py](packages/syft/src/syft/service/queue/queue.py)
- [packages/syft/src/syft/service/queue/queue_stash.py](packages/syft/src/syft/service/queue/queue_stash.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)
- [packages/syft/src/syft/service/request/request_service.py](packages/syft/src/syft/service/request/request_service.py)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py)
- [packages/syft/src/syft/service/settings/settings.py](packages/syft/src/syft/service/settings/settings.py)
- [packages/syft/src/syft/service/settings/settings_service.py](packages/syft/src/syft/service/settings/settings_service.py)
- [packages/syft/src/syft/service/user/user.py](packages/syft/src/syft/service/user/user.py)
- [packages/syft/src/syft/service/user/user_service.py](packages/syft/src/syft/service/user/user_service.py)
- [packages/syft/src/syft/types/syft_object.py](packages/syft/src/syft/types/syft_object.py)
- [packages/syft/tests/syft/api_test.py](packages/syft/tests/syft/api_test.py)
- [packages/syft/tests/syft/blob_storage/blob_storage_test.py](packages/syft/tests/syft/blob_storage/blob_storage_test.py)
- [packages/syft/tests/syft/notifications/fixtures.py](packages/syft/tests/syft/notifications/fixtures.py)
- [packages/syft/tests/syft/notifications/notification_serde_test.py](packages/syft/tests/syft/notifications/notification_serde_test.py)
- [packages/syft/tests/syft/notifications/notification_service_test.py](packages/syft/tests/syft/notifications/notification_service_test.py)
- [packages/syft/tests/syft/notifications/notification_stash_test.py](packages/syft/tests/syft/notifications/notification_stash_test.py)
- [packages/syft/tests/syft/service/dataset/dataset_service_test.py](packages/syft/tests/syft/service/dataset/dataset_service_test.py)
- [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py](packages/syft/tests/syft/service/sync/sync_resolve_single_test.py)
- [packages/syft/tests/syft/settings/fixtures.py](packages/syft/tests/syft/settings/fixtures.py)
- [packages/syft/tests/syft/settings/settings_service_test.py](packages/syft/tests/syft/settings/settings_service_test.py)
- [packages/syft/tests/syft/settings/settings_stash_test.py](packages/syft/tests/syft/settings/settings_stash_test.py)
- [packages/syft/tests/syft/transforms/transform_methods_test.py](packages/syft/tests/syft/transforms/transform_methods_test.py)
- [packages/syft/tests/syft/users/fixtures.py](packages/syft/tests/syft/users/fixtures.py)
- [packages/syft/tests/syft/users/user_code_test.py](packages/syft/tests/syft/users/user_code_test.py)
- [packages/syft/tests/syft/users/user_serde_test.py](packages/syft/tests/syft/users/user_serde_test.py)
- [packages/syft/tests/syft/users/user_service_test.py](packages/syft/tests/syft/users/user_service_test.py)
- [packages/syft/tests/syft/users/user_stash_test.py](packages/syft/tests/syft/users/user_stash_test.py)
- [packages/syft/tests/syft/users/user_test.py](packages/syft/tests/syft/users/user_test.py)
- [packages/syft/tests/syft/zmq_queue_test.py](packages/syft/tests/syft/zmq_queue_test.py)
- [tests/integration/local/twin_api_sync_test.py](tests/integration/local/twin_api_sync_test.py)

</details>



This page documents PySyft's user management system, which handles authentication, authorization, roles, and permissions. The user management system works closely with various other components of PySyft to provide secure access to data and computational resources.

For information about authentication and authorization specifically, see [Authentication and Authorization](#4.1).

## Overview of User Management

PySyft's user management system provides a comprehensive framework for managing user identities, roles, permissions, and access control within the privacy-preserving machine learning ecosystem. The system enables secure authentication, granular authorization, and user-specific operations while maintaining privacy guarantees.

```mermaid
graph TD
    subgraph "User Management System"
        User[("User")]
        Roles["Service Roles"]
        Auth["Authentication"]
        Perm["Permissions"]
        Req["Request Workflow"]
        
        User --> Roles
        User --> Auth
        Roles --> Perm
        Perm --> Req
    end
    
    subgraph "Related Systems"
        Code["User Code"]
        Job["Job System"]
        Dataset["Dataset Access"]
        Action["Action Objects"]
        Notif["Notifications"]
    end
    
    User --> Code
    Perm --> Code
    Perm --> Dataset
    Perm --> Action
    Req --> Job
    Req --> Notif
```

Sources:
- [packages/syft/src/syft/service/user/user.py:75-170](packages/syft/src/syft/service/user/user.py:75-170)
- [packages/syft/src/syft/service/user/user_service.py:60-83](packages/syft/src/syft/service/user/user_service.py:60-83)
- [packages/syft/src/syft/service/code/user_code.py:110-170](packages/syft/src/syft/service/code/user_code.py:110-170)

## User Model

The core of PySyft's user management is the `User` class. This class represents a registered user in the system and contains all necessary attributes to identify, authenticate, and assign permissions.

### User Attributes

A user in PySyft has the following key attributes:

| Attribute | Description |
|-----------|-------------|
| `id` | Unique identifier (UID) for the user |
| `email` | User's email address (must be unique) |
| `name` | User's full name |
| `verify_key` | Cryptographic key used to verify the user's identity |
| `signing_key` | Cryptographic key used to sign requests |
| `role` | Service role determining the user's permissions |
| `institution` | Organization the user belongs to |
| `notifications_enabled` | Settings for different notification channels |
| `created_at` | Timestamp when the user was created |

Sources:
- [packages/syft/src/syft/service/user/user.py:75-114](packages/syft/src/syft/service/user/user.py:75-114)

### User Roles

PySyft implements role-based access control through the `ServiceRole` enum. Each role has different permission levels and capabilities within the system.

```mermaid
graph TD
    subgraph "ServiceRole Hierarchy"
        ADMIN["ADMIN"]
        DATA_OWNER["DATA_OWNER"]
        DATA_SCIENTIST["DATA_SCIENTIST"]
        GUEST["GUEST"]
        
        ADMIN --> DATA_OWNER
        DATA_OWNER --> DATA_SCIENTIST
        DATA_SCIENTIST --> GUEST
    end
    
    subgraph "Role Permission Constants"
        ADMIN_LEVEL["ADMIN_ROLE_LEVEL"]
        DATA_OWNER_LEVEL["DATA_OWNER_ROLE_LEVEL"]
        DATA_SCIENTIST_LEVEL["DATA_SCIENTIST_ROLE_LEVEL"]
        GUEST_LEVEL["GUEST_ROLE_LEVEL"]
    end
    
    ADMIN --> ADMIN_LEVEL
    DATA_OWNER --> DATA_OWNER_LEVEL
    DATA_SCIENTIST --> DATA_SCIENTIST_LEVEL
    GUEST --> GUEST_LEVEL
```

The main roles in the system are:

1. **ADMIN**: Full access to all system functions, including user management, configuration, and approval of requests.
2. **DATA_OWNER**: Can upload, manage, and control access to datasets.
3. **DATA_SCIENTIST**: Can submit code to operate on datasets (with proper approval).
4. **GUEST**: Limited access to basic functionality.

Sources:
- [packages/syft/src/syft/service/user/user_roles.py](packages/syft/src/syft/service/user/user_roles.py)
- [packages/syft/src/syft/service/user/user_service.py:109-125](packages/syft/src/syft/service/user/user_service.py:109-125)

### User Views

Since the `User` class contains sensitive information like password hashes, PySyft implements a `UserView` class that exposes only the necessary information for client-side operations. This separation ensures that sensitive user data is not accidentally exposed.

Sources:
- [packages/syft/src/syft/service/user/user.py:248-285](packages/syft/src/syft/service/user/user.py:248-285)

## Authentication

PySyft implements a secure authentication system based on cryptographic keys and password verification.

### Login Process

```mermaid
sequenceDiagram
    participant Client
    participant HTTPConnection
    participant UserService
    participant UserStash
    
    Client->>HTTPConnection: login(email, password)
    HTTPConnection->>UserService: exchange_credentials(email, password)
    UserService->>UserStash: get_by_email(email)
    UserStash-->>UserService: User
    UserService->>UserService: verify password
    
    alt Password Valid
        UserService-->>HTTPConnection: SyftSigningKey
        HTTPConnection-->>Client: SyftSigningKey
    else Password Invalid
        UserService-->>HTTPConnection: CredentialsError
        HTTPConnection-->>Client: CredentialsError
    end
```

The login process follows these steps:

1. Client submits email and password credentials
2. Server retrieves the user by email
3. Password is verified against the stored hash
4. If valid, a signing key is returned to the client
5. Client uses this signing key for subsequent API calls

Sources:
- [packages/syft/src/syft/client/client.py:588-606](packages/syft/src/syft/client/client.py:588-606)
- [packages/syft/src/syft/service/user/user_service.py:126-166](packages/syft/src/syft/service/user/user_service.py:126-166)

### Registration Process

New users can be created through the registration process, which includes:

1. Collecting user information (email, name, password, etc.)
2. Validating the password meets security requirements
3. Generating cryptographic keys for the user
4. Hashing the password with a salt for secure storage
5. Assigning the appropriate role
6. Storing the user in the database

Sources:
- [packages/syft/src/syft/client/client.py:635-650](packages/syft/src/syft/client/client.py:635-650)
- [packages/syft/src/syft/service/user/user_service.py:109-125](packages/syft/src/syft/service/user/user_service.py:109-125)

### Password Management

PySyft implements secure password management:

- Passwords are salted and hashed using bcrypt
- Password reset functionality with tokens
- Password validation to ensure strong passwords
- Rate limiting for password attempts

Sources:
- [packages/syft/src/syft/service/user/user.py:364-400](packages/syft/src/syft/service/user/user.py:364-400)
- [packages/syft/src/syft/service/user/user_service.py:126-216](packages/syft/src/syft/service/user/user_service.py:126-216)

## Authorization and Permissions

PySyft implements a sophisticated authorization system that controls access to resources based on user roles and explicit permissions.

### Role-Based Access Control

Service methods are annotated with the minimum role level required to access them:

```python
@service_method(
    path="code.submit",
    name="submit",
    roles=GUEST_ROLE_LEVEL,  # Even guests can submit code
    unwrap_on_success=False,
)
```

```python
@service_method(
    path="code.update",
    name="update",
    roles=ADMIN_ROLE_LEVEL,  # Only admins can update code
    autosplat=["code_update"],
    unwrap_on_success=False,
)
```

This role-based access control is enforced automatically by the service method decorator.

Sources:
- [packages/syft/src/syft/service/code/user_code_service.py:67-80](packages/syft/src/syft/service/code/user_code_service.py:67-80)
- [packages/syft/src/syft/service/code/user_code_service.py:138-144](packages/syft/src/syft/service/code/user_code_service.py:138-144)

### Permission Model for Actions

Beyond role-based access, PySyft implements a granular permission system using the `ActionObjectPermission` class. This allows specific users to be granted access to specific resources:

```mermaid
graph TD
    ActionPerm["ActionPermission Enum"]
    ActionObjPerm["ActionObjectPermission"]
    ActionStash["ActionObjectStash"]
    
    subgraph "Permission Types"
        READ["READ"]
        WRITE["WRITE"]
        EXECUTE["EXECUTE"]
        ALL_READ["ALL_READ"]
        ALL_EXECUTE["ALL_EXECUTE"]
    end
    
    ActionPerm --> READ
    ActionPerm --> WRITE
    ActionPerm --> EXECUTE
    ActionPerm --> ALL_READ
    ActionPerm --> ALL_EXECUTE
    
    READ --> ActionObjPerm
    WRITE --> ActionObjPerm
    EXECUTE --> ActionObjPerm
    
    ActionObjPerm --> ActionStash
    
    ActionObjPerm --> |"uid: UID"| Resource["Resource (Action Object)"]
    ActionObjPerm --> |"credentials: SyftVerifyKey"| User["User"]
    ActionObjPerm --> |"permission: ActionPermission"| Capability["Capability"]
```

Each permission consists of:
- The resource ID (UID)
- The user's verify key (credentials)
- The type of permission granted

Sources:
- [packages/syft/src/syft/service/action/action_permissions.py](packages/syft/src/syft/service/action/action_permissions.py)
- [packages/syft/src/syft/service/action/action_service.py:92-205](packages/syft/src/syft/service/action/action_service.py:92-205)

## Request Workflow

A key aspect of PySyft's user management is the request workflow, which allows users to request access to resources and other users (typically data owners) to approve or deny these requests.

### Request Lifecycle

```mermaid
stateDiagram-v2
    [*] --> PENDING: User submits request
    PENDING --> APPROVED: Data owner approves
    PENDING --> REJECTED: Data owner rejects
    APPROVED --> [*]: Access granted
    REJECTED --> [*]: Access denied
```

Sources:
- [packages/syft/src/syft/service/request/request.py:63-78](packages/syft/src/syft/service/request/request.py:63-78)
- [packages/syft/src/syft/service/code/user_code.py:120-126](packages/syft/src/syft/service/code/user_code.py:120-126)

### Request Components

A request in PySyft contains:

1. Information about the requesting user (verify key, name, email, institution)
2. Information about the approving user (verify key)
3. A list of changes to be applied if approved
4. Timestamps for request creation and updates
5. Status tracking information

```mermaid
classDiagram
    class Request {
        +UID id
        +SyftVerifyKey requesting_user_verify_key
        +String requesting_user_name
        +String requesting_user_email
        +String requesting_user_institution
        +SyftVerifyKey approving_user_verify_key
        +DateTime request_time
        +DateTime updated_at
        +UID server_uid
        +String request_hash
        +List~Change~ changes
        +List~ChangeStatus~ history
        +List~String~ tags
        +approve()
        +deny(reason)
    }
    
    class Change {
        +LinkedObject linked_obj
        +apply(context)
        +undo(context)
    }
    
    class UserCodeStatusChange {
        +LinkedObject linked_obj
        +LinkedObject linked_user_code
        +apply(context)
        +undo(context)
    }
    
    Request --> "many" Change
    Change <|-- UserCodeStatusChange
```

The `Request` class is the main entity tracking the request process, while various types of `Change` objects represent the specific access or permission changes being requested.

Sources:
- [packages/syft/src/syft/service/request/request.py:339-400](packages/syft/src/syft/service/request/request.py:339-400)
- [packages/syft/src/syft/service/request/request.py:82-206](packages/syft/src/syft/service/request/request.py:82-206)

### Approval Process

The approval process involves:

1. A data scientist submitting a request (e.g., to execute code on private data)
2. The data owner reviewing the request
3. The data owner approving or denying the request
4. If approved, the system applying the requested changes
5. Notifications being sent to relevant parties

Sources:
- [packages/syft/src/syft/service/request/request.py:606-648](packages/syft/src/syft/service/request/request.py:606-648)
- [packages/syft/src/syft/service/request/request.py:650-671](packages/syft/src/syft/service/request/request.py:650-671)

## User Code Execution

A critical aspect of PySyft's user management is controlling who can execute code on private data. This is managed through the `UserCode` and `UserCodeStatus` classes.

### User Code Status

When a user submits code to execute on private data, the system creates a `UserCodeStatus` object to track the approval status:

```mermaid
stateDiagram-v2
    [*] --> PENDING: Code submitted
    PENDING --> APPROVED: All owners approve
    PENDING --> DENIED: Any owner denies
    APPROVED --> [*]: Code can execute
    DENIED --> [*]: Code blocked
```

The `UserCodeStatusCollection` tracks the approval decisions from all relevant data owners:

```python
status_dict: dict[ServerIdentity, ApprovalDecision] = {}
```

Sources:
- [packages/syft/src/syft/service/code/user_code.py:120-126](packages/syft/src/syft/service/code/user_code.py:120-126)
- [packages/syft/src/syft/service/code/user_code.py:183-353](packages/syft/src/syft/service/code/user_code.py:183-353)

### Code Execution Permissions

The execution of user code is controlled by several factors:

1. The user's role (some roles cannot execute certain types of code)
2. Input policies (what data the code can access)
3. Output policies (what results can be returned)
4. Approval status (has the code been approved by data owners)

Sources:
- [packages/syft/src/syft/service/action/action_service.py:350-394](packages/syft/src/syft/service/action/action_service.py:350-394)

## Notification Integration

The user management system integrates with PySyft's notification system to keep users informed about important events:

1. New user registrations
2. Password reset requests
3. Request submissions, approvals, and denials
4. Job completions and failures

Sources:
- [packages/syft/src/syft/service/notifier/notifier_service.py:60-67](packages/syft/src/syft/service/notifier/notifier_service.py:60-67)
- [packages/syft/src/syft/service/user/user_service.py:126-166](packages/syft/src/syft/service/user/user_service.py:126-166)

## Administrative Functions

The system provides several administrative functions for managing users:

1. User creation, updating, and deletion
2. Role assignment and modification
3. Password reset and account recovery
4. User search and listing
5. Setting user-specific permissions

Sources:
- [packages/syft/src/syft/service/user/user_service.py:109-125](packages/syft/src/syft/service/user/user_service.py:109-125)
- [packages/syft/src/syft/service/user/user_service.py:217-260](packages/syft/src/syft/service/user/user_service.py:217-260)

## Integration with Client API

The user management system is integrated with PySyft's client API to provide a seamless experience for users:

```mermaid
sequenceDiagram
    participant Client
    participant Connection
    participant APIRegistry
    participant Server
    
    Client->>Connection: login(email, password)
    Connection->>Server: verify credentials
    Server-->>Connection: SyftSigningKey
    Connection-->>Client: SyftSigningKey
    
    Client->>Connection: get_api(credentials)
    Connection->>Server: get API for user
    Server-->>Connection: SyftAPI
    Connection-->>Client: SyftAPI
    
    Client->>APIRegistry: set_api_for(server_uid, user_verify_key, api)
    
    Client->>APIRegistry: api_for(server_uid, user_verify_key)
    APIRegistry-->>Client: cached SyftAPI instance
```

The `APIRegistry` class acts as a central repository for API instances, allowing efficient reuse of API objects by caching them based on the server UID and user verify key.

Sources:
- [packages/syft/src/syft/client/api.py:126-168](packages/syft/src/syft/client/api.py:126-168)
- [packages/syft/src/syft/client/client.py:588-606](packages/syft/src/syft/client/client.py:588-606)

## Conclusion

PySyft's user management system provides a comprehensive framework for managing user identities, authentication, authorization, and permissions within a privacy-preserving machine learning environment. By integrating with other core systems like requests, jobs, and notifications, it ensures secure and controlled access to sensitive data and computational resources.

Sources:
- [packages/syft/src/syft/service/user/user.py](packages/syft/src/syft/service/user/user.py)
- [packages/syft/src/syft/service/user/user_service.py](packages/syft/src/syft/service/user/user_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)

---

