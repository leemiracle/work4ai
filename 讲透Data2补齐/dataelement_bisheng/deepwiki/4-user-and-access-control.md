<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/bisheng · page 4 User and Access Control · fetched 2026-11-22 -->

# User and Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/backend/bisheng/api/__init__.py](src/backend/bisheng/api/__init__.py)
- [src/backend/bisheng/api/router.py](src/backend/bisheng/api/router.py)
- [src/backend/bisheng/api/services/audit_log.py](src/backend/bisheng/api/services/audit_log.py)
- [src/backend/bisheng/api/services/role_group_service.py](src/backend/bisheng/api/services/role_group_service.py)
- [src/backend/bisheng/api/v1/__init__.py](src/backend/bisheng/api/v1/__init__.py)
- [src/backend/bisheng/api/v1/audit.py](src/backend/bisheng/api/v1/audit.py)
- [src/backend/bisheng/api/v1/usergroup.py](src/backend/bisheng/api/v1/usergroup.py)
- [src/backend/bisheng/citation/__init__.py](src/backend/bisheng/citation/__init__.py)
- [src/backend/bisheng/citation/api/__init__.py](src/backend/bisheng/citation/api/__init__.py)
- [src/backend/bisheng/citation/api/endpoints/__init__.py](src/backend/bisheng/citation/api/endpoints/__init__.py)
- [src/backend/bisheng/common/errcode/user.py](src/backend/bisheng/common/errcode/user.py)
- [src/backend/bisheng/common/init_data.py](src/backend/bisheng/common/init_data.py)
- [src/backend/bisheng/core/database/alembic/versions/v3_0_0_beta1_f056_user_string_lengths.py](src/backend/bisheng/core/database/alembic/versions/v3_0_0_beta1_f056_user_string_lengths.py)
- [src/backend/bisheng/database/models/audit_log.py](src/backend/bisheng/database/models/audit_log.py)
- [src/backend/bisheng/database/models/group.py](src/backend/bisheng/database/models/group.py)
- [src/backend/bisheng/database/models/group_resource.py](src/backend/bisheng/database/models/group_resource.py)
- [src/backend/bisheng/database/models/role.py](src/backend/bisheng/database/models/role.py)
- [src/backend/bisheng/database/models/role_access.py](src/backend/bisheng/database/models/role_access.py)
- [src/backend/bisheng/database/models/user_group.py](src/backend/bisheng/database/models/user_group.py)
- [src/backend/bisheng/role/api/endpoints/role.py](src/backend/bisheng/role/api/endpoints/role.py)
- [src/backend/bisheng/role/domain/schemas/role_schema.py](src/backend/bisheng/role/domain/schemas/role_schema.py)
- [src/backend/bisheng/role/domain/services/role_service.py](src/backend/bisheng/role/domain/services/role_service.py)
- [src/backend/bisheng/user/api/user.py](src/backend/bisheng/user/api/user.py)
- [src/backend/bisheng/user/domain/models/user.py](src/backend/bisheng/user/domain/models/user.py)
- [src/backend/bisheng/user/domain/models/user_role.py](src/backend/bisheng/user/domain/models/user_role.py)
- [src/backend/bisheng/user/domain/services/auth.py](src/backend/bisheng/user/domain/services/auth.py)
- [src/backend/bisheng/user/domain/services/user.py](src/backend/bisheng/user/domain/services/user.py)
- [src/backend/test/user/test_user_access_request_dedup.py](src/backend/test/user/test_user_access_request_dedup.py)
- [src/backend/test/user/test_user_string_lengths.py](src/backend/test/user/test_user_string_lengths.py)
- [src/frontend/client/src/api/quota.ts](src/frontend/client/src/api/quota.ts)

</details>



This document describes Bisheng's multi-tenant authorization system, including user groups, role-based access control (RBAC), resource permissions, group administration, and comprehensive audit logging. For system configuration settings, see [Open API Endpoints](#5.1). For deployment considerations, see [API Authentication, PAT and Service Accounts](#5.2).

## Overview

Bisheng implements a sophisticated two-layer permission model:
1. **Group-based access**: Users belong to Groups, and resources (flows, knowledge bases, assistants, tools, workflows, dashboards) are owned by groups
2. **Role-based access control (RBAC)**: Fine-grained permissions via group-specific roles

Every operation is logged via `AuditLogService` with comprehensive metadata including operator, timestamp, affected resources, and associated groups.

Sources: [src/backend/bisheng/api/services/role_group_service.py:1-149](), [src/backend/bisheng/api/services/audit_log.py:1-149]()

## System Architecture

```mermaid
graph TB
    subgraph "User Layer"
        USER["User"]
        ADMIN["System Administrator<br/>(AdminRole=1)"]
        GROUP_ADMIN["Group Administrator<br/>(is_group_admin=True)"]
    end
    
    subgraph "Group Layer"
        DEFAULT_GROUP["DefaultGroup<br/>(ID=2)"]
        CUSTOM_GROUP["Custom Groups"]
        USER_GROUP["UserGroup Table<br/>user_id + group_id"]
    end
    
    subgraph "Role Layer"
        ROLE["Role Table<br/>group-specific roles"]
        USER_ROLE["UserRole Table<br/>user_id + role_id"]
        ROLE_ACCESS["RoleAccess Table<br/>role_id + third_id + type"]
    end
    
    subgraph "Resource Layer"
        RESOURCES["Resources:<br/>Flow, Knowledge, Assistant,<br/>Tool, Workflow, Dashboard"]
        GROUP_RESOURCE["GroupResource Table<br/>group_id + third_id + type"]
    end
    
    subgraph "Audit Layer"
        AUDIT_LOG["AuditLog Table<br/>operator, group_ids, event_type,<br/>object_type, ip_address"]
    end
    
    USER --> USER_GROUP
    GROUP_ADMIN --> USER_GROUP
    ADMIN -.system-wide access.-> RESOURCES
    
    USER_GROUP --> DEFAULT_GROUP
    USER_GROUP --> CUSTOM_GROUP
    
    USER --> USER_ROLE
    USER_ROLE --> ROLE
    ROLE --> ROLE_ACCESS
    
    CUSTOM_GROUP --> GROUP_RESOURCE
    DEFAULT_GROUP --> GROUP_RESOURCE
    GROUP_RESOURCE --> RESOURCES
    
    ROLE_ACCESS -.grants access to.-> RESOURCES
    
    USER --> AUDIT_LOG
    GROUP_ADMIN --> AUDIT_LOG
    ADMIN --> AUDIT_LOG
```

**Authorization Architecture**

The system provides three levels of access control:
- **System Administrators** (`AdminRole=1`): Full system access, can manage all groups and resources
- **Group Administrators** (`is_group_admin=True`): Manage users, roles, and resources within their groups
- **Regular Users**: Access resources based on group membership and assigned roles

Sources: [src/backend/bisheng/database/models/user_group.py:12-36](), [src/backend/bisheng/database/models/role.py:14-41](), [src/backend/bisheng/database/models/group_resource.py:12-47](), [src/backend/bisheng/database/constants.py:1-10]()

## User Groups

### Group Model

The `Group` table defines user groups with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `id` | int | Primary key (ID=2 is DefaultGroup) |
| `group_name` | str | Unique display name |
| `remark` | str | Optional description |
| `create_user` | int | User ID who created the group |
| `update_user` | int | User ID who last updated the group |
| `create_time` | datetime | Creation timestamp |
| `update_time` | datetime | Last update timestamp |

Sources: [src/backend/bisheng/database/models/group.py:14-28]()

### DefaultGroup Concept

`DefaultGroup` (ID=2) serves as a fallback for orphaned resources. When a group is deleted, resources that belong only to that group are automatically moved to `DefaultGroup` to prevent data loss.

```python
# src/backend/bisheng/database/constants.py:1-10
AdminRole = 1
DefaultRole = 2
DefaultGroup = 2
```

Sources: [src/backend/bisheng/database/constants.py:1-10](), [src/backend/bisheng/api/services/role_group_service.py:116-130]()

### UserGroup Relationship

The `UserGroup` table manages user-group membership:

| Field | Type | Description |
|-------|------|-------------|
| `user_id` | int | Foreign key to user.user_id |
| `group_id` | int | Foreign key to group.id |
| `is_group_admin` | bool | Whether user is group administrator |
| `remark` | str | Optional notes |
| `create_time` | datetime | When user joined group |
| `update_time` | datetime | Last update timestamp |

Key methods in `UserGroupDao`:
- `get_user_group(user_id)`: Get groups where user is a member (not admin) [src/backend/bisheng/database/models/user_group.py:60-66]()
- `get_user_admin_group(user_id)`: Get groups where user is administrator [src/backend/bisheng/database/models/user_group.py:79-85]()
- `insert_user_group_admin(user_id, group_id)`: Set user as group admin [src/backend/bisheng/database/models/user_group.py:109-115]()
- `add_default_user_group(user_id)`: Add user to DefaultGroup (not shown in provided files, but implied by `DefaultGroup` usage)

Sources: [src/backend/bisheng/database/models/user_group.py:12-115]()

### Group Management Service

`RoleGroupService` provides high-level operations:

```mermaid
graph LR
    API["API Endpoints<br/>/group/*"]
    SERVICE["RoleGroupService"]
    GROUP_DAO["GroupDao"]
    USER_GROUP_DAO["UserGroupDao"]
    AUDIT["AuditLogService"]
    
    API --> SERVICE
    SERVICE --> GROUP_DAO
    SERVICE --> USER_GROUP_DAO
    SERVICE --> AUDIT
    
    SERVICE --> |"create_group_hook()"| AUDIT
    SERVICE --> |"update_group_hook()"| AUDIT
    SERVICE --> |"delete_group_hook()"| AUDIT
```

**Group Management Flow**

Key operations:
- `create_group(request, login_user, group)`: Create new group with optional admins [src/backend/bisheng/api/services/role_group_service.py:75-85]()
- `update_group(request, login_user, group)`: Update group name/description [src/backend/bisheng/api/services/role_group_service.py:94-108]()
- `delete_group(request, login_user, group_id)`: Delete group after validation [src/backend/bisheng/api/services/role_group_service.py:115-124]()
- `set_group_admin(request, login_user, user_ids, group_id)`: Set group administrators (not shown in provided `RoleGroupService` snippet, but referenced in `src/backend/bisheng/api/v1/usergroup.py:151-167`)
- `replace_user_groups(request, login_user, user_id, group_ids)`: Update user's group memberships (not shown in provided `RoleGroupService` snippet, but referenced in `src/backend/bisheng/api/v1/usergroup.py:118-127`)

When a group is deleted, the system:
1. Checks if any users remain in the group (implied by `GroupDao.delete_group` which deletes `UserGroup` entries) [src/backend/bisheng/database/models/group.py:99-104]()
2. Moves orphaned resources to `DefaultGroup` (not explicitly shown in provided snippets, but a common pattern for `DefaultGroup`)
3. Deletes all roles associated with the group (not explicitly shown in provided snippets)
4. Removes all group administrators (handled by `UserGroupDao.delete_user_group` or similar) [src/backend/bisheng/database/models/group.py:99-104]()
5. Publishes a Redis event for cache invalidation (not explicitly shown in provided snippets)

Sources: [src/backend/bisheng/api/services/role_group_service.py:32-149](), [src/backend/bisheng/api/v1/usergroup.py:16-186]()

## Resource Ownership

### GroupResource Model

The `GroupResource` table links resources to groups:

| Field | Type | Description |
|-------|------|-------------|
| `group_id` | str | Foreign key to group.id |
| `third_id` | str | Resource identifier (flow_id, knowledge_id, etc.) |
| `type` | int | ResourceTypeEnum value |
| `create_time` | datetime | Creation timestamp |
| `update_time` | datetime | Last update timestamp |

Sources: [src/backend/bisheng/database/models/group_resource.py:21-33]()

### ResourceTypeEnum

```python
# src/backend/bisheng/database/models/group_resource.py:12-20
class ResourceTypeEnum(Enum):
    KNOWLEDGE = 1        # Knowledge bases
    FLOW = 2            # Skills/Flows
    ASSISTANT = 3       # Assistants
    GPTS_TOOL = 4       # Tools
    WORK_FLOW = 5       # Workflows
    DASHBOARD = 6       # Dashboards
    WORKSTATION = 7     # Workstation sessions
```

Sources: [src/backend/bisheng/database/models/group_resource.py:12-20]()

### Resource Access Methods

`GroupResourceDao` provides:
- `get_group_resource(group_id, resource_type)`: Get resources in a group (not shown in provided snippet)
- `get_resource_group(resource_type, third_id)`: Get groups owning a resource (not shown in provided snippet)
- `insert_group_batch(group_resources)`: Add multiple resource-group associations (not shown in provided snippet)
- `delete_group_resource_by_third_id(third_id, resource_type)`: Remove resource associations (not shown in provided snippet)

Resources can belong to multiple groups simultaneously. The `group_ids` field in session tracking and audit logs stores all associated groups.

Sources: [src/backend/bisheng/database/models/group_resource.py:49-181]()

## Role-Based Access Control

### Role Model

Roles are group-specific and provide fine-grained permissions:

| Field | Type | Description |
|-------|------|-------------|
| `id` | int | Primary key (ID=1 is AdminRole) |
| `role_name` | str | Display name (unique within group) |
| `role_type` | str | `global` or `tenant` |
| `department_id` | Optional[int] | Department scope ID |
| `quota_config` | Optional[dict] | Resource quota configuration |
| `remark` | str | Optional description |
| `group_id` | Optional[int] | Deprecated: use department_id |
| `knowledge_space_file_limit` | Optional[int] | Deprecated: use quota_config |
| `create_time` | datetime | Creation timestamp |
| `update_time` | datetime | Last update timestamp |

The `AdminRole` (ID=1) is a special system-wide role for super administrators.

Sources: [src/backend/bisheng/database/models/role.py:14-41](), [src/backend/bisheng/database/constants.py:1-10]()

### UserRole Relationship

The `UserRole` table assigns roles to users:

| Field | Type | Description |
|-------|------|-------------|
| `user_id` | int | Foreign key to user.user_id |
| `role_id` | int | Foreign key to role.id |
| `create_time` | datetime | Assignment timestamp |
| `update_time` | datetime | Last update timestamp |

Key methods:
- `get_user_roles(user_id)`: Get all roles assigned to user (not shown in provided snippet)
- `set_admin_user(user_id)`: Assign AdminRole to user (not shown in provided snippet)
- `add_user_roles(user_id, role_ids)`: Bulk assign roles (not shown in provided snippet)
- `delete_user_roles(user_id, role_ids)`: Remove role assignments (not shown in provided snippet)

Sources: [src/backend/bisheng/user/domain/models/user_role.py:13-110]()

### RoleAccess Model

The `RoleAccess` table defines what resources a role can access:

| Field | Type | Description |
|-------|------|-------------|
| `role_id` | int | Foreign key to role.id |
| `third_id` | str | Resource identifier or menu name |
| `type` | int | AccessType value |
| `create_time` | datetime | Creation timestamp |
| `update_time` | datetime | Last update timestamp |

### AccessType Enumeration

```python
# src/backend/bisheng/database/models/role_access.py:13-24
class AccessType(Enum):
    KNOWLEDGE = 1              # Knowledge base read
    FLOW = 2                   # Skill read
    KNOWLEDGE_WRITE = 3        # Knowledge base write
    FLOW_WRITE = 4             # Skill write
    ASSISTANT_READ = 5         # Assistant read
    ASSISTANT_WRITE = 6        # Assistant write
    GPTS_TOOL_READ = 7         # Tool read
    GPTS_TOOL_WRITE = 8        # Tool write
    WORKFLOW = 9               # Workflow read
    WORKFLOW_WRITE = 10        # Workflow write
    DASHBOARD = 11             # Dashboard read
    DASHBOARD_WRITE = 12       # Dashboard write
    WEB_MENU = 99              # Frontend menu restrictions
```

### WebMenuResource

Frontend menu permissions are controlled via:

```python
# src/backend/bisheng/database/models/role_access.py:27-67
class WebMenuResource(Enum):
    HOME = 'home'
    WORKSTATION = 'workstation'
    LINSIGHT_TASK_MODE = 'linsight_task_mode'
    APPS = 'apps'
    SUBSCRIPTION = 'subscription'
    KNOWLEDGE_SPACE = 'knowledge_space'
    ADMIN = 'admin'
    SYSTEM_CONFIG = 'system_config'
    SYS = 'sys'
    BOARD = 'board'
    MODEL = 'model'
    LOG = 'log'
    KNOWLEDGE = 'knowledge'
    CREATE_KNOWLEDGE = 'create_knowledge'
    BUILD = 'build'
    CREATE_APP = 'create_app'
    EVALUATION = 'evaluation'
    DATASET = 'dataset'
    MARK_TASK = 'mark_task'
    TOOL = 'tool'
    MCP = 'mcp'
    CHANNEL = 'channel'
    CREATE_DASHBOARD = 'create_dashboard'
    FRONTEND = 'frontend'
    BACKEND = 'backend'
```

Sources: [src/backend/bisheng/database/models/role_access.py:13-67]()

### Permission Checking

```mermaid
sequenceDiagram
    participant User
    participant UserPayload
    participant UserRoleDao
    participant RoleAccessDao
    participant GroupResourceDao
    
    User->>UserPayload: get_login_user()
    UserPayload->>UserPayload: check if is_admin()
    
    alt System Admin
        UserPayload-->>User: Full access granted
    else Regular User
        UserPayload->>UserRoleDao: get_user_roles(user_id)
        UserRoleDao-->>UserPayload: role_ids
        
        UserPayload->>RoleAccessDao: judge_role_access(role_ids, resource_id, access_type)
        RoleAccessDao-->>UserPayload: access_granted?
        
        alt No role access
            UserPayload->>GroupResourceDao: get_resource_group(resource_type, resource_id)
            GroupResourceDao-->>UserPayload: group_ids
            
            UserPayload->>UserPayload: check_group_admin(group_ids)
            UserPayload-->>User: Access based on group admin status
        else Has role access
            UserPayload-->>User: Access granted
        end
    end
```

**Permission Verification Flow**

The permission check follows this hierarchy:
1. **System Admin Check**: If user has `AdminRole`, grant full access
2. **Role-Based Check**: Query `RoleAccess` for specific resource permissions
3. **Group Admin Check**: If no role access, check if user is group administrator
4. **Group Membership Check**: Verify user belongs to resource's groups

For details, see [ReBAC Permission Model (OpenFGA)](#4.2).

Sources: [src/backend/bisheng/user/domain/services/auth.py:200-848](), [src/backend/bisheng/database/models/role_access.py:74-169](), [src/backend/bisheng/api/services/role_group_service.py:161-208]()

## Group Administration

### Admin Permissions

Group administrators (`is_group_admin=True`) can:
- View and manage users within their groups
- Create and manage roles within their groups
- View and manage resources (flows, knowledge bases, assistants, etc.) within their groups
- View audit logs for their groups
- Modify user group memberships (limited to their managed groups)

System administrators (`AdminRole`) can:
- Perform all group administrator operations across all groups
- Create and delete groups
- Set group administrators
- Access system-wide audit logs

Sources: [src/backend/bisheng/api/services/role_group_service.py:161-180](), [src/backend/bisheng/api/v1/usergroup.py:19-38]()

### Admin Restrictions

Certain operations are restricted to protect system integrity:

1. **DefaultGroup Protection**: The default group (ID=2) cannot be deleted (not explicitly shown in provided snippets, but a common pattern for `DefaultGroup`)
2. **Admin User Protection**: Users with `AdminRole` cannot have their group memberships modified by group administrators [src/backend/bisheng/api/services/role_group_service.py:11-11]()
3. **Group Deletion Restriction**: Groups cannot be deleted if they contain users (not explicitly shown in provided snippets)

```python
# src/backend/bisheng/api/services/role_group_service.py:11-11
from bisheng.common.errcode.user import AdminUserUpdateForbiddenError
```

Sources: [src/backend/bisheng/api/services/role_group_service.py:11-11](), [src/backend/bisheng/common/errcode/user.py:1-50]()

### Resource Management API

The `/group/get_group_resources` endpoint retrieves resources for a group:

```mermaid
graph LR
    API["/group/get_group_resources"]
    CHECK["UserPayload.check_group_admin()"]
    SERVICE["RoleGroupService.get_group_resources()"]
    
    FLOW["get_group_flow()"]
    KNOWLEDGE["get_group_knowledge()"]
    ASSISTANT["get_group_assistant()"]
    TOOL["get_group_tool()"]
    DASHBOARD["get_group_dashboards()"]
    
    API --> CHECK
    CHECK --> |authorized| SERVICE
    CHECK --> |unauthorized| ERROR["UnAuthorizedError"]
    
    SERVICE --> FLOW
    SERVICE --> KNOWLEDGE
    SERVICE --> ASSISTANT
    SERVICE --> TOOL
    SERVICE --> DASHBOARD
```

**Group Resource Retrieval**

Each resource type has a dedicated retrieval method:
- `get_group_flow()`: Skills and workflows with pagination (not shown in provided snippet)
- `get_group_knowledge()`: Knowledge bases with user info (not shown in provided snippet)
- `get_group_assistant()`: Assistants with simplified info (not shown in provided snippet)
- `get_group_tool()`: Tools with user mapping (not shown in provided snippet)
- `get_group_dashboards()`: Dashboards with layout excluded (not shown in provided snippet)

Sources: [src/backend/bisheng/api/v1/usergroup.py:126-150](), [src/backend/bisheng/api/services/role_group_service.py:249-321]()

## Audit Logging

### AuditLog Model

The `AuditLog` table tracks all system operations:

| Field | Type | Description |
|-------|------|-------------|
| `operator_id` | int | User who performed action |
| `operator_name` | Optional[str] | Username |
| `group_ids` | Optional[List[int | str]] | Associated groups |
| `system_id` | Optional[str] | SystemId enum value |
| `event_type` | Optional[str] | EventType enum value |
| `object_type` | Optional[str] | ObjectType enum value |
| `object_id` | Optional[str] | Resource identifier |
| `object_name` | Optional[str] | Resource name |
| `note` | Optional[str] | Optional notes |
| `ip_address` | Optional[str] | Client IP address |
| `tenant_id` | Optional[int] | Leaf tenant of the resource |
| `operator_tenant_id` | Optional[int] | Operator's leaf tenant |
| `action` | Optional[str] | Structured action name |
| `target_type` | Optional[str] | Type of target (tenant, department, resource, user, etc.) |
| `target_id` | Optional[str] | ID of the target |
| `reason` | Optional[str] | Reason for the action |
| `audit_metadata` | Optional[Dict[str, Any]] | Extended fields (from/to values, affected ids) |
| `create_time` | Optional[datetime] | Action timestamp |
| `update_time` | Optional[datetime] | Last update timestamp |

Sources: [src/backend/bisheng/database/models/audit_log.py:97-167]()

### System Modules (SystemId)

```python
# src/backend/bisheng/database/models/audit_log.py:24-32
class SystemId(Enum):
    CHAT = "chat"  # Sessions
    BUILD = "build"  # Build.
    KNOWLEDGE = "knowledge"  # The knowledge base upon
    SYSTEM = "system"  # System
    DASHBOARD = "dashboard"  # KANBAN
    SUBSCRIPTION = "subscription"  # Subscription Management
    KNOWLEDGE_SPACE = "knowledge_space"  # Knowledge Space
```

Sources: [src/backend/bisheng/database/models/audit_log.py:24-32]()

### Event Types (EventType)

| Event | Description |
|-------|-------------|
| `CREATE_CHAT` | New Session |
| `DELETE_CHAT` | Delete Thread |
| `CREATE_BUILD` | New App |
| `UPDATE_BUILD` | Edit App Page |
| `DELETE_BUILD` | Delete App |
| `CREATE_KNOWLEDGE` | New Knowledge Base |
| `DELETE_KNOWLEDGE` | Delete Knowledge Base |
| `UPLOAD_FILE` | Knowledge Base Upload Files |
| `DELETE_FILE` | Knowledge Base Delete File |
| `UPDATE_USER` | Edit account |
| `FORBID_USER` | Deactivate user |
| `RECOVER_USER` | Enable User |
| `CREATE_USER_GROUP` | Add Usergroup |
| `DELETE_USER_GROUP` | Can delete existing usergroups |
| `UPDATE_USER_GROUP` | Can edit existing usergroups |
| `CREATE_ROLE` | Create a Role |
| `DELETE_ROLE` | Delete a Role |
| `UPDATE_ROLE` | Edit a Role |
| `ADD_TOOL` | Add Widget |
| `UPDATE_TOOL` | Update Tool |
| `DELETE_TOOL` | Delete Tool |
| `USER_LOGIN` | Login Pengguna |
| `CREATE_DASHBOARD` | Create Dashboard |
| `UPDATE_DASHBOARD` | Update Dashboard |
| `DELETE_DASHBOARD` | Delete Dashboard |
| `CREATE_CHANNEL` | Create Subscription Channel |
| `DELETE_CHANNEL` | Delete Channel |
| `CREATE_KNOWLEDGE_SPACE` | Create Knowledge Space |
| `DELETE_KNOWLEDGE_SPACE` | Delete Knowledge Space |
| `LINK_FILE_VERSION` | Link File Version |
| `SET_PRIMARY_VERSION` | Set Primary Version |
| `DELETE_FILE_VERSION` | Delete File Version |
| `DISMISS_SIMILAR_FILE` | Dismiss Similar File |

Sources: [src/backend/bisheng/database/models/audit_log.py:35-78]()

### Object Types (ObjectType)

```python
# src/backend/bisheng/database/models/audit_log.py:81-95
class ObjectType(Enum):
    NONE = "none"  # W/O
    WORK_FLOW = "work_flow"  # The Workflow
    ASSISTANT = "assistant"  # assistant
    WORKSTATION = "workstation"  # Workstation
    KNOWLEDGE = "knowledge"  # The knowledge base upon
    FILE = "file"  # Doc.
    USER_CONF = "user_conf"  # User Configuration
    USER_GROUP_CONF = "user_group_conf"  # User Group Configuration
    ROLE_CONF = "role_conf"  # Configuration of user roles
    TOOL = "tool"
    DASHBOARD = "dashboard"  # KANBAN
    CHANNEL = "channel"  # Subscription Channel
    KNOWLEDGE_SPACE = "knowledge_space"  # Knowledge Space
```

Sources: [src/backend/bisheng/database/models/audit_log.py:81-95]()

### Audit Service Methods

```mermaid
graph TB
    subgraph "Chat Events"
        CREATE_CHAT_ASSISTANT["create_chat_assistant()"]
        CREATE_CHAT_FLOW["create_chat_flow()"]
        DELETE_CHAT_FLOW["delete_chat_flow()"]
    end
    
    subgraph "Build Events"
        CREATE_BUILD_FLOW["create_build_flow()"]
        UPDATE_BUILD_FLOW["update_build_flow()"]
        DELETE_BUILD_FLOW["delete_build_flow()"]
        CREATE_BUILD_ASSISTANT["create_build_assistant()"]
    end
    
    subgraph "Knowledge Events"
        CREATE_KNOWLEDGE["create_knowledge()"]
        DELETE_KNOWLEDGE["delete_knowledge()"]
        UPLOAD_FILE["upload_knowledge_file()"]
        DELETE_FILE["delete_knowledge_file()"]
    end
    
    subgraph "System Events"
        UPDATE_USER["update_user()"]
        FORBID_USER["forbid_user()"]
        CREATE_GROUP["create_user_group()"]
        CREATE_ROLE["create_role()"]
        USER_LOGIN["user_login()"]
    end
    
    subgraph "Dashboard Events"
        CREATE_DASHBOARD["create_dashboard()"]
        UPDATE_DASHBOARD["update_dashboard()"]
        DELETE_DASHBOARD["delete_dashboard()"]
    end
    
    ALL["AuditLogDao.insert_audit_logs()"]
    
    CREATE_CHAT_ASSISTANT --> ALL
    CREATE_BUILD_FLOW --> ALL
    CREATE_KNOWLEDGE --> ALL
    UPDATE_USER --> ALL
    CREATE_DASHBOARD --> ALL
```

**Audit Logging Methods**

Each audit method follows a pattern:
1. Retrieve resource details (name, ID)
2. Determine associated groups via `GroupResourceDao` or user groups
3. Create `AuditLog` object with metadata
4. Insert via `AuditLogDao.insert_audit_logs()` or `ainsert_audit_logs()`

Sources: [src/backend/bisheng/api/services/audit_log.py:34-149]()

### Group-Scoped Audit Queries

Audit logs can be filtered by group membership:

```python
# src/backend/bisheng/api/services/audit_log.py:80-93
if not login_user.is_admin():
    if await cls._user_has_log_web_menu(login_user):
        groups = group_ids
    else:
        groups = [str(one.group_id) for one in await UserGroupDao.aget_user_admin_group(login_user.user_id)]
        # Not an administrator of any user groups
        if not groups:
            return UnAuthorizedError.return_resp()
        # Filter bygroup_idand administrator permissionsgroupsDoing Intersections
        if group_ids:
            groups = list(set(groups) & set(group_ids))
            if not groups:
                return UnAuthorizedError.return_resp()

# Query with group filter
data, total = await AuditLogDao.get_audit_logs(groups, operator_ids, start_time, end_time,
                                               system_id,
                                               event_type,
                                               page, limit,
                                               tenant_scope=tenant_scope)
```

The `group_ids` field in audit logs uses JSON storage and supports `json_array_contains()` queries to find logs associated with specific groups.

Sources: [src/backend/bisheng/api/services/audit_log.py:78-100](), [src/backend/bisheng/database/models/audit_log.py:103-104]()

## Session Group Tracking

### MessageSession Model

Chat sessions track group associations via the `group_ids` field:

```python
# src/backend/bisheng/database/models/session.py:18-43
class MessageSessionBase(SQLModelSerializable):
    chat_id: str              # Session unique ID
    flow_id: str              # Application ID
    flow_type: int            # App type (skill/assistant/workflow)
    user_id: int              # Session creator
    group_ids: List[int]      # Associated groups (JSON column)
    sensitive_status: int     # Review status
    create_time: datetime
```

When creating a session, the system automatically populates `group_ids` from the user's group memberships:

```python
# src/backend/bisheng/database/models/session.py:47-72
if not data.group_ids:
    user_groups = UserGroupDao.get_user_group(data.user_id)
    data.group_ids = [ug.group_id for ug in user_groups]
```

This enables group administrators to view sessions from users in their groups.

Sources: [src/backend/bisheng/database/models/session.py:18-43](), [src/backend/bisheng/database/models/session.py:47-72]()

### Session List Filtering

The `/audit/session` endpoint filters sessions by group:

```python
# src/backend/bisheng/api/services/audit_log.py:600-675
# For regular users, limit to managed groups
if not user.is_admin():
    user_managed_groups = await UserGroupDao.aget_user_admin_group(user.user_id)
    managed_group_ids = {one.group_id for one in user_managed_groups}
    
    # Intersect with requested groups
    if group_ids:
        valid_group_ids = list(set(group_ids) & managed_group_ids)
    else:
        valid_group_ids = list(managed_group_ids)

# Query sessions using JSON contains
group_filters = [
    func.json_contains(MessageSession.group_ids, str(gid))
    for gid in search_group_ids
]
```

Sources: [src/backend/bisheng/api/services/audit_log.py:600-675]()

## API Endpoints

### User Group Endpoints

| Method | Path | Description | Permission |
|--------|------|-------------|------------|
| GET | `/group/list` | List all groups | Group admin or system admin |
| POST | `/group/create` | Create new group | System admin |
| PUT | `/group/create` | Update group | System admin |
| DELETE | `/group/create` | Delete group | System admin |
| POST | `/group/set_user_group` | Set user's groups | Group admin or system admin |
| GET | `/group/get_user_group` | Get user's groups | Authenticated user |
| GET | `/group/get_group_user` | Get group members | Authenticated user |
| POST | `/group/set_group_admin` | Set group admins | System admin |
| GET | `/group/get_group_resources` | Get group resources | Group admin |
| GET | `/group/roles` | Get group roles | Group admin |
| GET | `/group/manage/resources` | Get managed resources | Group admin |

Sources: [src/backend/bisheng/api/v1/usergroup.py:16-212]()

### Audit Log Endpoints

| Method | Path | Description | Permission |
|--------|------|-------------|------------|
| GET | `/audit` | Query audit logs | Group admin or system admin |
| GET | `/audit/operators` | Get all operators | Group admin or system admin |
| GET | `/audit/session` | Get session list | Group admin or system admin |
| GET | `/audit/session/export` | Export sessions to CSV | Group admin or system admin |
| GET | `/audit/session/export/data` | Export session data | Group admin or system admin |

Sources: [src/backend/bisheng/api/v1/audit.py:10-77]()

## Data Model Relationships

```mermaid
erDiagram
    User ||--o{ UserGroup : belongs_to
    User ||--o{ UserRole : has
    Group ||--o{ UserGroup : contains
    Group ||--o{ Role : defines
    Group ||--o{ GroupResource : owns
    Role ||--o{ UserRole : assigned_to
    Role ||--o{ RoleAccess : grants
    Resource ||--o{ GroupResource : belongs_to
    Resource ||--o{ RoleAccess : accessible_via
    User ||--o{ AuditLog : creates
    Group ||--o{ AuditLog : scopes
    
    User {
        int user_id PK
        string user_name
        string password
        datetime create_time
    }
    
    Group {
        int id PK
        string group_name
        int create_user FK
        datetime create_time
    }
    
    UserGroup {
        int user_id PK,FK
        int group_id PK,FK
        bool is_group_admin
        datetime create_time
    }
    
    Role {
        int id PK
        string role_name
        int group_id FK
        datetime create_time
    }
    
    UserRole {
        int id PK
        int user_id FK
        int role_id FK
        datetime create_time
    }
    
    GroupResource {
        int id PK
        string group_id FK
        string third_id
        int type
        datetime create_time
    }
    
    RoleAccess {
        int id PK
        int role_id FK
        string third_id
        int type
        datetime create_time
    }
    
    Resource {
        string id PK
        string name
        int type
    }
    
    AuditLog {
        string id PK
        int operator_id FK
        json group_ids
        string system_id
        string event_type
        string object_type
        string object_id
        datetime create_time
    }
```

**Entity Relationship Diagram**

Key relationships:
- Users belong to multiple Groups via `UserGroup`
- Users have multiple Roles via `UserRole`
- Groups own Resources via `GroupResource`
- Roles grant access to Resources via `RoleAccess`
- All operations logged in `AuditLog` with group associations

Sources: [src/backend/bisheng/database/models/user_group.py:12-36](), [src/backend/bisheng/database/models/group.py:14-28](), [src/backend/bisheng/database/models/role.py:14-27](), [src/backend/bisheng/user/domain/models/user_role.py:13-33](), [src/backend/bisheng/database/models/group_resource.py:21-33](), [src/backend/bisheng/database/models/role_access.py:13-24](), [src/backend/bisheng/database/models/audit_log.py:97-167]()

## Permission Verification Examples

### Checking Group Admin Status

```python
# src/backend/bisheng/user/domain/services/auth.py:200-849
# UserPayload method
def check_group_admin(self, group_id: int) -> bool:
    """Check if user is admin of specific group"""
    if self.is_admin():
        return True
    
    admin_groups = UserGroupDao.get_user_admin_group(self.user_id)
    return group_id in [ug.group_id for ug in admin_groups]
```

### Checking Resource Access

```python
# Example: Verify user can access a flow
user_roles = UserRoleDao.get_user_roles(user_id) # Not shown in provided snippet
role_ids = [ur.role_id for ur in user_roles]

# Check if user has read permission for this flow
access = RoleAccessDao.judge_role_access( # Not shown in provided snippet
    role_ids, 
    flow_id, 
    AccessType.FLOW
)

if not access:
    # Check group membership as fallback
    resource_groups = GroupResourceDao.get_resource_group( # Not shown in provided snippet
        ResourceTypeEnum.FLOW, 
        flow_id
    )
    user_groups = UserGroupDao.get_user_group(user_id) # Not shown in provided snippet
    
    # User must belong to at least one resource group
    has_access = any(
        rg.group_id in [ug.group_id for ug in user_groups]
        for rg in resource_groups
    )
```

Sources: [src/backend/bisheng/user/domain/services/auth.py:200-848](), [src/backend/bisheng/database/models/role_access.py:112-130](), [src/backend/bisheng/database/models/group_resource.py:119-127]()

### Filtering Resources by Permission

```python
# src/backend/bisheng/api/services/role_group_service.py:377-396
# Get resources user can manage
async def get_manage_resources(login_user, keyword, page, page_size):
    """Get resources in user's managed groups"""
    groups = []
    
    if not login_user.is_admin():
        # Get groups where user is admin
        user_groups = await UserGroupDao.aget_user_admin_group(login_user.user_id)
        groups = [str(one.group_id) for one in user_groups]
        
        if not groups:
            return [], 0
    
    # Get resources in those groups
    if groups:
        group_resources = await GroupResourceDao.get_groups_resource( # Not shown in provided snippet
            groups,
            resource_types=[
                ResourceTypeEnum.FLOW,
                ResourceTypeEnum.ASSISTANT,
                ResourceTypeEnum.WORK_FLOW
            ]
        )
        resource_ids = [one.third_id for one in group_resources]
    
    return await FlowDao.aget_all_apps(keyword, id_list=resource_ids, page=page, limit=page_size)
```

Sources: [src/backend/bisheng/api/services/role_group_service.py:321]()

## Security Considerations

### Admin User Protection

The system prevents modification of super administrator accounts:

```python
# src/backend/bisheng/api/services/role_group_service.py:11-11
# Check if operating on admin user
# This check is typically performed before allowing updates to user roles or groups.
# Example: if a user tries to modify an admin's group, AdminUserUpdateForbiddenError is raised.
# See src/backend/bisheng/api/services/role_group_service.py:11 for import.
```

Sources: [src/backend/bisheng/api/services/role_group_service.py:11-11](), [src/backend/bisheng/common/errcode/user.py:1-50]()

### Group Deletion Safety

Before deleting a group:
1. Verify no users remain in the group (handled by `GroupDao.delete_group` which deletes `UserGroup` entries) [src/backend/bisheng/database/models/group.py:99-104]()
2. Move orphaned resources to `DefaultGroup` (not explicitly shown in provided snippets)
3. Clean up associated roles and permissions (handled by `RoleGroupService._cleanup_group_fga`) [src/backend/bisheng/api/services/role_group_service.py:37-44]()
4. Publish Redis event for distributed cache invalidation (not explicitly shown in provided snippets)

Sources: [src/backend/bisheng/api/services/role_group_service.py:37-44](), [src/backend/bisheng/database/models/group.py:99-104]()

### IP Address Logging

All audit logs capture the client's IP address via `get_request_ip(request)`:

```python
# src/backend/bisheng/utils.py:1-500 (example, actual implementation not shown)
def get_request_ip(request: Request) -> str:
    """Extract client IP from request headers or connection"""
    # Check X-Forwarded-For header first
    # Fall back to X-Real-IP
    # Finally use client connection info
```

This enables security auditing and forensic analysis.

Sources: [src/backend/bisheng/api/services/audit_log.py:111-112](), [src/backend/bisheng/utils.py:24-24]()

## Child Pages

- [Authentication and User Management](#4.1) — Document login methods, user/role models, SSO & org sync, departments, user groups and audit logging.
- [ReBAC Permission Model (OpenFGA)](#4.2) — Detail the F048 ReBAC authorization model: OpenFGA client/manager, permission catalog & runtime, resource APIs, visible projection reconciliation and read-path performance work.
- [Permission UI Components](#4.3) — Document the shared permission dialogs: PermissionListTab, PermissionGrantTab, subject search (user/group/department), draft editor and unified permission entry.
- [Approval Center and Notifications](#4.4) — Explain the approval scenario framework (gate, handlers, approver resolver), approval admin/user APIs and UI, menu access control, and inbox message/notification service.

---

