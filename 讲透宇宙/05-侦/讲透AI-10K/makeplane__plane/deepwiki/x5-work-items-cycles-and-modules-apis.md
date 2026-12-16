<!-- source: DeepWiki mcp.deepwiki.com · repo makeplane/plane · extra page Work Items, Cycles, and Modules APIs · fetched 2026-11-19 -->

# Work Items, Cycles, and Modules APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/plane/api/serializers/issue.py](apps/api/plane/api/serializers/issue.py)
- [apps/api/plane/api/serializers/state.py](apps/api/plane/api/serializers/state.py)
- [apps/api/plane/api/urls/cycle.py](apps/api/plane/api/urls/cycle.py)
- [apps/api/plane/api/views/cycle.py](apps/api/plane/api/views/cycle.py)
- [apps/api/plane/api/views/intake.py](apps/api/plane/api/views/intake.py)
- [apps/api/plane/api/views/issue.py](apps/api/plane/api/views/issue.py)
- [apps/api/plane/api/views/module.py](apps/api/plane/api/views/module.py)
- [apps/api/plane/api/views/state.py](apps/api/plane/api/views/state.py)
- [apps/api/plane/app/permissions/__init__.py](apps/api/plane/app/permissions/__init__.py)
- [apps/api/plane/app/permissions/base.py](apps/api/plane/app/permissions/base.py)
- [apps/api/plane/app/serializers/favorite.py](apps/api/plane/app/serializers/favorite.py)
- [apps/api/plane/app/serializers/issue.py](apps/api/plane/app/serializers/issue.py)
- [apps/api/plane/app/serializers/state.py](apps/api/plane/app/serializers/state.py)
- [apps/api/plane/app/views/cycle/base.py](apps/api/plane/app/views/cycle/base.py)
- [apps/api/plane/app/views/cycle/issue.py](apps/api/plane/app/views/cycle/issue.py)
- [apps/api/plane/app/views/intake/base.py](apps/api/plane/app/views/intake/base.py)
- [apps/api/plane/app/views/issue/activity.py](apps/api/plane/app/views/issue/activity.py)
- [apps/api/plane/app/views/issue/attachment.py](apps/api/plane/app/views/issue/attachment.py)
- [apps/api/plane/app/views/issue/base.py](apps/api/plane/app/views/issue/base.py)
- [apps/api/plane/app/views/issue/comment.py](apps/api/plane/app/views/issue/comment.py)
- [apps/api/plane/app/views/issue/link.py](apps/api/plane/app/views/issue/link.py)
- [apps/api/plane/app/views/issue/reaction.py](apps/api/plane/app/views/issue/reaction.py)
- [apps/api/plane/app/views/issue/relation.py](apps/api/plane/app/views/issue/relation.py)
- [apps/api/plane/app/views/issue/sub_issue.py](apps/api/plane/app/views/issue/sub_issue.py)
- [apps/api/plane/app/views/issue/subscriber.py](apps/api/plane/app/views/issue/subscriber.py)
- [apps/api/plane/app/views/issue/version.py](apps/api/plane/app/views/issue/version.py)
- [apps/api/plane/app/views/module/base.py](apps/api/plane/app/views/module/base.py)
- [apps/api/plane/app/views/module/issue.py](apps/api/plane/app/views/module/issue.py)
- [apps/api/plane/app/views/state/base.py](apps/api/plane/app/views/state/base.py)
- [apps/api/plane/app/views/workspace/favorite.py](apps/api/plane/app/views/workspace/favorite.py)
- [apps/api/plane/tests/contract/api/test_api_write_roles.py](apps/api/plane/tests/contract/api/test_api_write_roles.py)
- [apps/api/plane/tests/contract/api/test_cycle_issue_project_scope.py](apps/api/plane/tests/contract/api/test_cycle_issue_project_scope.py)
- [apps/api/plane/tests/contract/api/test_external_api_guest_issue_visibility.py](apps/api/plane/tests/contract/api/test_external_api_guest_issue_visibility.py)
- [apps/api/plane/tests/contract/api/test_intake_issue_update.py](apps/api/plane/tests/contract/api/test_intake_issue_update.py)
- [apps/api/plane/tests/contract/api/test_issue_assignee_label_validation.py](apps/api/plane/tests/contract/api/test_issue_assignee_label_validation.py)
- [apps/api/plane/tests/contract/api/test_issue_audit_fields.py](apps/api/plane/tests/contract/api/test_issue_audit_fields.py)
- [apps/api/plane/tests/contract/api/test_issue_read_only_fields.py](apps/api/plane/tests/contract/api/test_issue_read_only_fields.py)
- [apps/api/plane/tests/contract/api/test_project_archive_scope.py](apps/api/plane/tests/contract/api/test_project_archive_scope.py)
- [apps/api/plane/tests/contract/api/test_state_admin_scope.py](apps/api/plane/tests/contract/api/test_state_admin_scope.py)
- [apps/api/plane/tests/contract/api/test_work_item_link_relation_project_scope.py](apps/api/plane/tests/contract/api/test_work_item_link_relation_project_scope.py)
- [apps/api/plane/tests/contract/app/test_cycle_issue_app.py](apps/api/plane/tests/contract/app/test_cycle_issue_app.py)
- [apps/api/plane/tests/contract/app/test_favorite_entity_scope_app.py](apps/api/plane/tests/contract/app/test_favorite_entity_scope_app.py)
- [apps/api/plane/tests/contract/app/test_guest_issue_subresource_scope_app.py](apps/api/plane/tests/contract/app/test_guest_issue_subresource_scope_app.py)
- [apps/api/plane/tests/contract/app/test_intake_issue_read_only_fields_app.py](apps/api/plane/tests/contract/app/test_intake_issue_read_only_fields_app.py)
- [apps/api/plane/tests/contract/app/test_issue_history_app.py](apps/api/plane/tests/contract/app/test_issue_history_app.py)
- [apps/api/plane/tests/contract/app/test_issue_history_scope_app.py](apps/api/plane/tests/contract/app/test_issue_history_scope_app.py)
- [apps/api/plane/tests/contract/app/test_issue_id_project_scope_app.py](apps/api/plane/tests/contract/app/test_issue_id_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_issue_read_only_fields_app.py](apps/api/plane/tests/contract/app/test_issue_read_only_fields_app.py)
- [apps/api/plane/tests/contract/app/test_module_issue_destroy_app.py](apps/api/plane/tests/contract/app/test_module_issue_destroy_app.py)
- [apps/api/plane/tests/contract/app/test_module_project_scope_app.py](apps/api/plane/tests/contract/app/test_module_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_state_admin_scope_app.py](apps/api/plane/tests/contract/app/test_state_admin_scope_app.py)
- [apps/api/plane/tests/contract/app/test_sub_issue_cross_project_scope_app.py](apps/api/plane/tests/contract/app/test_sub_issue_cross_project_scope_app.py)
- [apps/api/plane/tests/factories.py](apps/api/plane/tests/factories.py)
- [apps/api/plane/tests/unit/serializers/test_issue_serializer_api.py](apps/api/plane/tests/unit/serializers/test_issue_serializer_api.py)
- [apps/api/plane/tests/unit/views/test_issue_link.py](apps/api/plane/tests/unit/views/test_issue_link.py)
- [apps/api/plane/utils/cycle_transfer_issues.py](apps/api/plane/utils/cycle_transfer_issues.py)
- [apps/api/plane/utils/serializers.py](apps/api/plane/utils/serializers.py)

</details>



This document provides a deep technical architecture review of Plane's core domain APIs: Work Items (Issues), Sub-issues, Relations, Comments, Attachments, Cycles, Modules, Intake queues, and State mappings. It details the Django REST Framework (DRF) viewsets, serializers, validation pipelines, and query optimization patterns implemented across the API and application layers.

---

## 1. Work Items API and Serializer Validation Pipeline

The Work Item subsystem manages the entire lifecycle of an issue within a project. The primary write and validation logic is centralized in serializers such as `IssueSerializer` [apps/api/plane/api/serializers/issue.py:46-182]() and `IssueCreateSerializer` [apps/api/plane/app/serializers/issue.py:82-197](), backed by endpoint handlers in `apps/api/plane/api/views/issue.py` and `apps/api/plane/app/views/issue/base.py`.

### Validation & Relationship Enforcement
When creating or updating a work item, the serializer context passes `project_id` and `workspace_id` to enforce strict relational boundaries:
- **Assignees**: Validated against active `ProjectMember` records where the role meets threshold permissions (`role__gte=15`) [apps/api/plane/api/serializers/issue.py:125-140](). Providing foreign or inactive member IDs triggers an immediate `ValidationError` and rejects the entire request [apps/api/plane/tests/contract/api/test_issue_assignee_label_validation.py:77-126]().
- **Labels**: Checked against `Label` instances belonging explicitly to the target project [apps/api/plane/api/serializers/issue.py:142-152]().
- **States & Parents**: Verified to prevent cross-project or cross-workspace contamination [apps/api/plane/api/serializers/issue.py:154-171]().
- **HTML Content**: Sanitized via `validate_html_content` to prevent injection or malformed markup [apps/api/plane/api/serializers/issue.py:111-118]().

```mermaid
graph TD
    Client[ClientAPIRequest] -->|POST/PATCH payload| IssueSerializer[IssueSerializer.validate]
    IssueSerializer --> CheckAssignees["ProjectMember.objects.filter(project_id)"]
    IssueSerializer --> CheckLabels["Label.objects.filter(project_id)"]
    IssueSerializer --> CheckState["State.objects.filter(project_id)"]
    CheckAssignees -->|Invalid ID| Err1[ValidationError 400]
    CheckLabels -->|Foreign Label| Err2[ValidationError 400]
    CheckState -->|Invalid State| Err3[ValidationError 400]
    CheckAssignees -->|Valid| SaveIssue[Database Write Issue]
    CheckLabels -->|Valid| SaveIssue
    CheckState -->|Valid| SaveIssue
```

*Sources: [apps/api/plane/api/serializers/issue.py:46-182](), [apps/api/plane/app/serializers/issue.py:82-197](), [apps/api/plane/tests/contract/api/test_issue_assignee_label_validation.py:61-138]()*

---

## 2. Sub-Issues, Relations, Comments, and Attachments APIs

Extended work item features operate as modular sub-resources nested under project and issue identifiers.

### Sub-Issues
Retrieved through `SubIssuesEndpoint` [apps/api/plane/app/views/issue/sub_issue.py:33-176](), sub-issues inherit project permission guards via `ProjectEntityPermission` [apps/api/plane/app/views/issue/sub_issue.py:34](). The queryset dynamically annotates aggregations such as `cycle_id`, `link_count`, `attachment_count`, `sub_issues_count`, and array aggregates for labels, assignees, and modules [apps/api/plane/app/views/issue/sub_issue.py:42-137]().

### Issue Relations
Managed by `IssueRelationViewSet` [apps/api/plane/app/views/issue/relation.py:56-158](), relations link issues via typed mappings (e.g., `blocked_by`, `duplicate`, `relates_to`, `start_before`, `finish_before`). A security guard helper function `issue_in_project` [apps/api/plane/app/views/issue/relation.py:37-53]() ensures the referenced `issue_id` belongs to the URL's workspace and project, preventing cross-tenant information disclosure.

### Comments and Reactions
`IssueCommentViewSet` [apps/api/plane/app/views/issue/comment.py:33-151]() handles threaded commentary on work items. Comment writes are restricted to `COMMENT_WRITABLE_FIELDS` (`comment_html`, `comment_json`, `access`) [apps/api/plane/app/views/issue/comment.py:30](), while actors, timestamps, and relations are automatically bound by the server. Background tasks emit activity logs (`issue_activity.delay`) and webhooks (`model_activity.delay`) [apps/api/plane/app/views/issue/comment.py:123-143]().

### Attachments
Attachments are managed via `IssueAttachmentEndpoint` and `IssueAttachmentV2Endpoint` [apps/api/plane/app/views/issue/attachment.py:32-163](). Version 2 supports presigned S3/MinIO upload URLs by generating a `FileAsset` entity with `EntityTypeContext.ISSUE_ATTACHMENT` and validating MIME types against `settings.ATTACHMENT_MIME_TYPES` [apps/api/plane/app/views/issue/attachment.py:133-161]().

```mermaid
graph TD
    SubReq[GET SubIssuesEndpoint] --> AnnotateSub["Annotate cycle_id, link_count, sub_issues_count"]
    RelReq[GET IssueRelationViewSet] --> SecurityCheck["issue_in_project() validation"]
    CommentReq[POST IssueCommentViewSet] --> BindComment["Bind actor & project, trigger model_activity"]
    AttachReq[POST IssueAttachmentV2Endpoint] --> PresignS3["Generate presigned S3 URL & FileAsset"]
```

*Sources: [apps/api/plane/app/views/issue/sub_issue.py:33-176](), [apps/api/plane/app/views/issue/relation.py:37-158](), [apps/api/plane/app/views/issue/comment.py:33-151](), [apps/api/plane/app/views/issue/attachment.py:32-163]()*

---

## 3. Cycles and Modules APIs

Cycles and Modules organize work items into time-boxed sprints or logical groupings.

### Cycle Architecture
`CycleListCreateAPIEndpoint` [apps/api/plane/api/views/cycle.py:82-170]() queries cycles filtered by workspace slug and project ID. It annotates aggregate counts across issue state groups (`total_issues`, `completed_issues`, `cancelled_issues`, `started_issues`, `unstarted_issues`, `backlog_issues`) by joining through the `CycleIssue` through-model [apps/api/plane/api/views/cycle.py:103-166]().

### Module Architecture
`ModuleListCreateAPIEndpoint` [apps/api/plane/api/views/module.py:79-174]() operates similarly for project modules, linking via `ModuleIssue` and `ModuleLink` tables while prefetching leads, members, and custom link metadata [apps/api/plane/api/views/module.py:88-101]().

```mermaid
graph TD
    CycleQuery[CycleListCreateAPIEndpoint] --> CycleAnnotate["Annotate State Group Counts: total, completed, started"]
    ModuleQuery[ModuleListCreateAPIEndpoint] --> ModuleAnnotate["Annotate Module Issue Groups via ModuleIssue table"]
    CycleQuery --> CycleIssueModel[CycleIssue Through-Model]
    ModuleQuery --> ModuleIssueModel[ModuleIssue Through-Model]
```

*Sources: [apps/api/plane/api/views/cycle.py:82-170](), [apps/api/plane/api/views/module.py:79-174]*()

---

## 4. Intake and State APIs

The intake queue provides a triage mechanism for incoming work requests before they enter standard project backlogs.

### Intake Issue Management
`IntakeIssueListCreateAPIEndpoint` [apps/api/plane/api/views/intake.py:57-182]() governs the intake workflow:
- **Feature Flag Verification**: Confirms `project.intake_view` is enabled and an `Intake` configuration exists [apps/api/plane/api/views/intake.py:74-75]().
- **Triage State Binding**: Automatically assigns incoming items to the project's designated triage state retrieved via `State.triage_objects` [apps/api/plane/api/views/intake.py:180]().
- **Guest Restriction**: Restricted guests are isolated to view or submit only intake issues they created themselves [apps/api/plane/api/views/intake.py:87-90]().

```mermaid
graph TD
    IntakeReq[POST IntakeIssueListCreateAPIEndpoint] --> CheckIntakeEnabled["Verify project.intake_view == True"]
    CheckIntakeEnabled --> FetchTriageState["State.triage_objects.filter(project_id)"]
    FetchTriageState --> CreateIntakeIssue["Create IntakeIssue and parent Issue"]
    CreateIntakeIssue --> TriggerTask[Trigger issue_activity background task]
```

*Sources: [apps/api/plane/api/views/intake.py:57-182]*()

---

