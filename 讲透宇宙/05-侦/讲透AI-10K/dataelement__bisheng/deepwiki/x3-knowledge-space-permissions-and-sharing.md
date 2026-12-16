<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/bisheng · extra page Knowledge Space Permissions and Sharing · fetched 2026-11-19 -->

# Knowledge Space Permissions and Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/approval-module/SKILL.md](.claude/skills/approval-module/SKILL.md)
- [src/backend/bisheng/approval/domain/services/approval_runtime_handler_factory.py](src/backend/bisheng/approval/domain/services/approval_runtime_handler_factory.py)
- [src/backend/bisheng/approval/domain/services/approver_resolver.py](src/backend/bisheng/approval/domain/services/approver_resolver.py)
- [src/backend/bisheng/approval/domain/services/channel_subscribe_scenario_handler.py](src/backend/bisheng/approval/domain/services/channel_subscribe_scenario_handler.py)
- [src/backend/bisheng/approval/domain/services/knowledge_space_subscribe_scenario_handler.py](src/backend/bisheng/approval/domain/services/knowledge_space_subscribe_scenario_handler.py)
- [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py](src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py)
- [src/backend/bisheng/permission/application/business_authorization.py](src/backend/bisheng/permission/application/business_authorization.py)
- [src/backend/bisheng/permission/application/control_state.py](src/backend/bisheng/permission/application/control_state.py)
- [src/backend/bisheng/permission/application/resource_api.py](src/backend/bisheng/permission/application/resource_api.py)
- [src/backend/bisheng/permission/application/resource_authorization.py](src/backend/bisheng/permission/application/resource_authorization.py)
- [src/backend/bisheng/permission/application/runtime.py](src/backend/bisheng/permission/application/runtime.py)
- [src/backend/bisheng/permission/application/sql_runtime.py](src/backend/bisheng/permission/application/sql_runtime.py)
- [src/backend/bisheng/permission/domain/models/__init__.py](src/backend/bisheng/permission/domain/models/__init__.py)
- [src/backend/bisheng/permission/domain/models/grant.py](src/backend/bisheng/permission/domain/models/grant.py)
- [src/backend/bisheng/permission/domain/repositories/creation_rollback_repository.py](src/backend/bisheng/permission/domain/repositories/creation_rollback_repository.py)
- [src/backend/bisheng/permission/domain/services/permission_action_service.py](src/backend/bisheng/permission/domain/services/permission_action_service.py)
- [src/backend/test/approval/test_channel_subscription_approval_integration.py](src/backend/test/approval/test_channel_subscription_approval_integration.py)
- [src/backend/test/approval/test_knowledge_space_subscription_approval_integration.py](src/backend/test/approval/test_knowledge_space_subscription_approval_integration.py)
- [src/backend/test/knowledge/test_file_visible_candidate_pagination.py](src/backend/test/knowledge/test_file_visible_candidate_pagination.py)
- [src/backend/test/knowledge/test_upload_permission_rollback.py](src/backend/test/knowledge/test_upload_permission_rollback.py)
- [src/backend/test/open_api/test_service_account_absent_resource_grants.py](src/backend/test/open_api/test_service_account_absent_resource_grants.py)
- [src/backend/test/open_api/test_service_account_creator_delete.py](src/backend/test/open_api/test_service_account_creator_delete.py)
- [src/backend/test/permission/test_creation_rollback.py](src/backend/test/permission/test_creation_rollback.py)
- [src/backend/test/permission/test_creation_rollback_repository.py](src/backend/test/permission/test_creation_rollback_repository.py)
- [src/backend/test/permission/test_f048_effective_roster.py](src/backend/test/permission/test_f048_effective_roster.py)
- [src/backend/test/permission/test_f048_knowledge_file_adapter.py](src/backend/test/permission/test_f048_knowledge_file_adapter.py)
- [src/backend/test/permission/test_f048_list_action_cost.py](src/backend/test/permission/test_f048_list_action_cost.py)
- [src/backend/test/permission/test_f048_permission_service.py](src/backend/test/permission/test_f048_permission_service.py)
- [src/backend/test/permission/test_f048_projection_sql_runtime.py](src/backend/test/permission/test_f048_projection_sql_runtime.py)
- [src/backend/test/permission/test_f048_resource_api.py](src/backend/test/permission/test_f048_resource_api.py)
- [src/backend/test/permission/test_stale_projection_fail_soft.py](src/backend/test/permission/test_stale_projection_fail_soft.py)
- [src/backend/test/tool/test_tool_executor_permissions.py](src/backend/test/tool/test_tool_executor_permissions.py)
- [src/frontend/client/src/components/permission/SourceBadge.tsx](src/frontend/client/src/components/permission/SourceBadge.tsx)
- [src/frontend/client/src/pages/knowledge/SpaceDetail/LoadMore.tsx](src/frontend/client/src/pages/knowledge/SpaceDetail/LoadMore.tsx)
- [src/frontend/client/src/pages/knowledge/hooks/useFileManager.test.ts](src/frontend/client/src/pages/knowledge/hooks/useFileManager.test.ts)
- [src/frontend/platform/src/test/toolLazyPermissions.test.tsx](src/frontend/platform/src/test/toolLazyPermissions.test.tsx)

</details>



This page details the permission and sharing mechanisms for Knowledge Spaces within Bisheng. It covers the core permission service, how resource visibility is projected, the role of subscription and approval handlers, and the unified permission controls applied to Knowledge Spaces. The system leverages a ReBAC (Relationship-Based Access Control) model powered by OpenFGA to manage fine-grained access.

## Knowledge Permission Service

The `KnowledgePermissionService` [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:47-48]() is the primary entry point for performing permission checks on Knowledge Libraries (which include Knowledge Spaces). It provides methods to check, batch check, filter, and ensure specific actions on knowledge resources.

### Core Permission Checks

The service interacts with the underlying F048 permission system to determine if a `UserPayload` (representing the logged-in user) has the authorization to perform a given `action` on a `knowledge_id`.

- `check_action_async(login_user, knowledge_id, action)`: Asynchronously checks if a user can perform a single action on a knowledge library [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:51-62]().
- `check_action_sync(login_user, knowledge_id, action)`: Synchronous wrapper for `check_action_async` [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:64-78]().
- `batch_check_business_actions(login_user, resource_type, resource_ids, actions)`: Checks multiple actions across multiple resources efficiently [src/backend/bisheng/permission/application/business_authorization.py:115-121](). This is used by `get_knowledge_action_map_async` [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:81-98]() to retrieve a map of allowed actions for a list of knowledge IDs.
- `filter_knowledge_ids_by_action_async(login_user, knowledge_ids, action)`: Filters a list of knowledge IDs, returning only those for which the user can perform the specified action [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:116-142]().
- `ensure_action_async(login_user, knowledge_id, action)`: Raises an `UnAuthorizedError` if the user is not allowed to perform the action [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:144-156](). This method is used to enforce specific permissions like `edit`, `delete`, `visible`, and `use` for Knowledge Spaces [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:167-201]().

### Permission Flow for Knowledge Spaces

When a user attempts an action on a Knowledge Space, the request flows through the following components:

1.  **`KnowledgePermissionService`**: Initiates the permission check.
2.  **`check_business_action`** [src/backend/bisheng/permission/application/business_authorization.py:31-38()]: This function acts as a business-level entry point to the F048 permission system. It resolves the `PermissionActor` (the user or service account) and the `VerifiedPermissionTarget` (the specific resource).
3.  **`F048PermissionRuntime`**: The core runtime for F048, which performs the actual permission evaluation using OpenFGA.
4.  **`PermissionRelationApplication`**: Manages the relationships (tuples) in OpenFGA.

```mermaid
sequenceDiagram
    participant User as "User Action (e.g., View Space)"
    participant KPS as "KnowledgePermissionService"
    participant BAZ as "business_authorization.py"
    participant F048RT as "F048PermissionRuntime"
    participant OpenFGA as "OpenFGA (ReBAC Store)"
    participant DB as "SQL Database"

    User->>KPS: Request Action (e.g., `ensure_knowledge_read_async`)
    KPS->>BAZ: `check_business_action(login_user, "knowledge_library", knowledge_id, "visible")`
    BAZ->>BAZ: Resolve `PermissionActor`
    BAZ->>BAZ: Resolve `VerifiedPermissionTarget` (via `ResourceAuthorizationRegistry`)
    BAZ->>F048RT: `check_action(actor, target, action)`
    F048RT->>OpenFGA: Check tuple (e.g., `user:alice can view knowledge_library:123`)
    OpenFGA-->>F048RT: Result (True/False)
    F048RT-->>BAZ: Result
    BAZ-->>KPS: Result
    alt Action Allowed
        KPS-->>User: Success
    else Action Denied
        KPS-->>User: `UnAuthorizedError`
    end
```
Sources:
- [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:47-48]()
- [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:51-62]()
- [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:64-78]()
- [src/backend/bisheng/permission/application/business_authorization.py:115-121]()
- [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:81-98]()
- [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:116-142]()
- [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:144-156]()
- [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:167-201]()
- [src/backend/bisheng/permission/application/business_authorization.py:31-38]()

## Resource Visibility Projection

Resource visibility projection is a critical aspect of the F048 permission system, ensuring that the permissions defined in the SQL database are accurately reflected in the OpenFGA store for efficient authorization checks.

The `F048PermissionRuntime` [src/backend/bisheng/permission/application/runtime.py:115-117]() is responsible for coordinating this projection. It uses a `ProjectionService` [src/backend/bisheng/permission/application/runtime.py:136]() to manage the synchronization of permission tuples to OpenFGA.

Key components involved:
- **`SqlPermissionControlState`** [src/backend/bisheng/permission/application/control_state.py:98-99()]: Manages the SQL-backed state of grants, modes, and other permission-related data. It provides methods to retrieve the current catalog, resource permission modes, and manage projection states.
- **`PermissionResourceSnapshot`** [src/backend/bisheng/permission/application/control_state.py:84-96()]: A snapshot of a resource's permission-related state, including its `tenant_id`, `resource_type`, `resource_id`, `version`, `context_version`, `mode`, `parent_type`, `parent_id`, and `projection_state`. This snapshot is used to track the synchronization status with OpenFGA.
- **`ProjectionService`**: Handles the actual creation, update, and deletion of tuples in OpenFGA based on changes in the SQL database. It generates `ProjectionPlan`s and `ProjectionTupleDelta`s to represent these changes.
- **`RedisConsistencyMarker`**: Used to ensure eventual consistency between the SQL database and OpenFGA. It marks when a projection is pending or completed.

When a resource's permissions change (e.g., a new grant is added, a mode is changed, or a resource is moved/deleted), the system generates a `ProjectionPlan` [src/backend/bisheng/permission/domain/services/projection_plan.py:39-41]() and executes it. This plan outlines the necessary tuple additions and removals in OpenFGA to reflect the new state.

```mermaid
graph TD
    subgraph "SQL Database"
        A[ResourcePermissionMode]
        B[PermissionGrant]
        C[PermissionGrantAssignee]
        D[PermissionVisibleSourceProjection]
    end

    subgraph "Bisheng Backend"
        E[SqlPermissionControlState]
        F[ProjectionService]
        G[F048PermissionRuntime]
        H[RedisConsistencyMarker]
    end

    subgraph "OpenFGA"
        I[OpenFGA Store]
    end

    A -- "Changes" --> E
    B -- "Changes" --> E
    C -- "Changes" --> E
    D -- "Changes" --> E

    E -- "Retrieves State" --> G
    G -- "Generates ProjectionPlan" --> F
    F -- "Applies Tuple Deltas" --> I
    I -- "Tuple Updates" --> H
    H -- "Marks Consistency" --> G
```
Sources:
- [src/backend/bisheng/permission/application/runtime.py:115-117]()
- [src/backend/bisheng/permission/application/runtime.py:136]()
- [src/backend/bisheng/permission/application/control_state.py:98-99]()
- [src/backend/bisheng/permission/application/control_state.py:84-96]()
- [src/backend/bisheng/permission/domain/services/projection_plan.py:39-41]()

## Subscription and Approval Handlers

For Knowledge Spaces, subscription and approval mechanisms are integrated to manage access requests, especially for spaces with `AuthTypeEnum.APPROVAL` [src/backend/test/approval/test_knowledge_space_subscription_approval_integration.py:25](). This ensures that joining a private Knowledge Space requires explicit approval.

The core components are:
- **`ApprovalGate`**: A unified gateway for all approval scenarios [src/backend/bisheng/approval/domain/services/approval_gate.py](). When a user attempts to subscribe to a Knowledge Space that requires approval, the request goes through `ApprovalGate.request_or_pass()` [src/backend/bisheng/approval/domain/services/approval_gate.py:85-86]().
- **`KnowledgeSpaceSubscribeScenarioHandler`** [src/backend/bisheng/approval/domain/services/knowledge_space_subscribe_scenario_handler.py:46-47()]: This handler is specifically designed for Knowledge Space subscription requests. It defines the logic for:
    - `validate()`: Validating the request.
    - `build_title()`: Creating a title for the approval request.
    - `build_detail()`: Providing detailed information for the approval.
    - `build_business_link()`: Generating a link to the business resource (the Knowledge Space).
    - `resolve_approvers()`: Determining who needs to approve the request. This can involve `knowledge_space_owner`, `knowledge_space_manager`, or `space_admin` roles, and falls back to direct DB queries if permission storage is unavailable [src/backend/bisheng/approval/domain/services/knowledge_space_subscribe_scenario_handler.py:10-43]().
    - `on_approved()`: Executed when the approval is granted. It updates the `MembershipStatusEnum` to `ACTIVE` and calls `sync_permissions` to update the ReBAC grants [src/backend/bisheng/approval/domain/services/knowledge_space_subscribe_scenario_handler.py:113-125]().
    - `on_rejected()` / `on_withdrawn()` / `on_cancelled()`: Handlers for when the request is rejected, withdrawn, or cancelled, typically setting the membership status to `REJECTED` [src/backend/bisheng/approval/domain/services/knowledge_space_subscribe_scenario_handler.py:128-148]().

A similar handler, `ChannelSubscribeScenarioHandler` [src/backend/bisheng/approval/domain/services/channel_subscribe_scenario_handler.py:28-29](), exists for channel subscriptions, demonstrating the generic nature of the approval system.

```mermaid
sequenceDiagram
    participant User as "User (Client UI)"
    participant KSS as "KnowledgeSpaceService"
    participant AG as "ApprovalGate"
    participant KSSH as "KnowledgeSpaceSubscribeScenarioHandler"
    participant Approver as "Approver (Approval Center)"
    participant DB as "SQL Database"
    participant F048RT as "F048PermissionRuntime"
    participant OpenFGA as "OpenFGA"

    User->>KSS: `subscribe_space(space_id)`
    KSS->>DB: Check `AuthTypeEnum` for space
    alt AuthTypeEnum.APPROVAL
        KSS->>DB: `async_upsert_space_member_status(PENDING)`
        KSS->>AG: `request_or_pass(scenario_code="knowledge_space_subscribe_request", ...)`
        AG->>KSSH: `resolve_approvers()`
        KSSH->>DB: Query `SpaceChannelMemberDao` (fallback)
        KSSH-->>AG: Approver IDs
        AG->>DB: Create `ApprovalInstance` and `ApprovalTask`
        AG-->>KSS: `decision="pending"`
        KSS-->>User: Subscription Status: PENDING
        Approver->>Approver: Reviews task in Approval Center
        Approver->>AG: `decide_task(task_id, "approve")`
        AG->>KSSH: `on_approved(instance_id, payload_snapshot)`
        KSSH->>DB: Update `MembershipStatusEnum` to ACTIVE
        KSSH->>KSSH: `sync_permissions(space_id, user_id, role, is_active=True)`
        KSSH->>F048RT: Update ReBAC grants
        F048RT->>OpenFGA: Add/Update tuples
        OpenFGA-->>F048RT: Confirmation
        F048RT-->>KSSH: Confirmation
        KSSH-->>AG: Success
        AG-->>Approver: Approval completed
    else AuthTypeEnum.PUBLIC or AuthTypeEnum.PRIVATE (no approval)
        KSS->>DB: `async_upsert_space_member_status(ACTIVE)`
        KSS->>KSS: `sync_direct_space_user_permissions(...)`
        KSS->>F048RT: Update ReBAC grants
        F048RT->>OpenFGA: Add/Update tuples
        OpenFGA-->>F048RT: Confirmation
        F048RT-->>KSS: Confirmation
        KSS-->>User: Subscription Status: SUBSCRIBED
    end
```
Sources:
- [src/backend/test/approval/test_knowledge_space_subscription_approval_integration.py:25]()
- [src/backend/bisheng/approval/domain/services/approval_gate.py]()
- [src/backend/bisheng/approval/domain/services/approval_gate.py:85-86]()
- [src/backend/bisheng/approval/domain/services/knowledge_space_subscribe_scenario_handler.py:46-47]()
- [src/backend/bisheng/approval/domain/services/knowledge_space_subscribe_scenario_handler.py:10-43]()
- [src/backend/bisheng/approval/domain/services/knowledge_space_subscribe_scenario_handler.py:113-125]()
- [src/backend/bisheng/approval/domain/services/knowledge_space_subscribe_scenario_handler.py:128-148]()
- [src/backend/bisheng/approval/domain/services/channel_subscribe_scenario_handler.py:28-29]()

## Unified Permission Controls for Spaces

Bisheng implements a unified permission control system for Knowledge Spaces, leveraging the F048 ReBAC model. This system ensures consistent authorization across various resource types and actions.

### Resource Authorization Registry

The `ResourceAuthorizationRegistry` [src/backend/bisheng/permission/application/resource_authorization.py]() is responsible for resolving business resources into `VerifiedPermissionTarget` objects. This involves:
1.  **Resource Type and ID**: Identifying the specific resource (e.g., `knowledge_library:123`, `knowledge_file:456`).
2.  **Actor**: Determining the `PermissionActor` (user, service account, etc.) performing the action.
3.  **Action**: The specific action being requested (e.g., "visible", "edit", "delete").
4.  **Resource-Specific Logic**: Each resource type (like `knowledge_library` or `knowledge_file`) has an adapter that provides resource-specific validation and data loading. For Knowledge Files, `F048KnowledgeFilePermissionAdapter` [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:16-18]() handles this.

### Permission Models and Actions

The F048 system uses permission models and actions to define what can be done.
- **`PermissionModel`**: Defines a set of actions and their relationships.
- **`PermissionAction`**: Represents a specific action (e.g., "read", "write", "delete", "visible", "use").
- **`ResourcePermissionMode`**: Defines the permission mode for a specific resource (e.g., "INHERIT", "PRIVATE", "PUBLIC"). This mode dictates how permissions are evaluated for that resource.

### Grant Management

Permissions are managed through "grants". A grant associates a subject (user, group, department) with a resource and a permission model.
- **`PermissionGrant`**: Represents a grant of a specific permission model to a subject on a resource.
- **`PermissionGrantAssignee`**: Links a grant to a specific assignee (user, department, etc.).
- **`GrantSourceService`**: Manages the sources of grants, allowing for dynamic grant creation (e.g., when a user creates a resource, they automatically get a "manager" grant).

### Example: Knowledge File Permissions

For Knowledge Files, the `F048KnowledgeFilePermissionAdapter` [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:16-18]() and `KnowledgeFileDaoPermissionLoader` [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:17-18]() are crucial.
- The `KnowledgeFileDaoPermissionLoader` loads `KnowledgeFilePermissionRecord`s [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:18-19]() from the database, which contain information about the file's tenant, resource type, ID, status, owner, permission version, context version, parent, and mode.
- The adapter then uses this record to resolve the `VerifiedPermissionTarget` and perform checks via the `F048PermissionRuntime`. This ensures that actions on individual files respect the permissions set on their parent Knowledge Space or folder, as well as any direct grants.

```mermaid
graph TD
    A[User/Service Account] --> B(PermissionActor)
    C[Knowledge Space/File] --> D(Resource Type & ID)
    E[Action (e.g., "visible", "edit")]

    B & D & E --> F{ResourceAuthorizationRegistry.resolve()}
    F --> G(VerifiedPermissionTarget)

    G --> H{F048PermissionRuntime.check_action()}
    H --> I(OpenFGA Store)
    I -- "Check Tuples" --> J{Permission Decision}

    subgraph "SQL Database"
        K[ResourcePermissionMode]
        L[PermissionGrant]
        M[PermissionModel]
        N[PermissionAction]
    end

    K & L & M & N --> I
    J -- "Allowed" --> O[Access Granted]
    J -- "Denied" --> P[UnAuthorizedError]

    subgraph "Knowledge File Specifics"
        Q[KnowledgeFileDaoPermissionLoader]
        R[KnowledgeFilePermissionRecord]
        S[F048KnowledgeFilePermissionAdapter]
        Q --> R
        R --> S
        S --> F
    end
```
Sources:
- [src/backend/bisheng/permission/application/resource_authorization.py]()
- [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:16-18]()
- [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:17-18]()
- [src/backend/bisheng/knowledge/domain/services/knowledge_permission_service.py:18-19]()

---

