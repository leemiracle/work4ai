<!-- source: DeepWiki mcp.deepwiki.com · repo makeplane/plane · extra page Projects, Workspaces, and Members APIs · fetched 2026-11-19 -->

# Projects, Workspaces, and Members APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/migration-check.yml](.github/workflows/migration-check.yml)
- [apps/api/.dockerignore](apps/api/.dockerignore)
- [apps/api/.python-version](apps/api/.python-version)
- [apps/api/Dockerfile.dev](apps/api/Dockerfile.dev)
- [apps/api/plane/api/serializers/__init__.py](apps/api/plane/api/serializers/__init__.py)
- [apps/api/plane/api/serializers/cycle.py](apps/api/plane/api/serializers/cycle.py)
- [apps/api/plane/api/serializers/member.py](apps/api/plane/api/serializers/member.py)
- [apps/api/plane/api/serializers/module.py](apps/api/plane/api/serializers/module.py)
- [apps/api/plane/api/serializers/project.py](apps/api/plane/api/serializers/project.py)
- [apps/api/plane/api/urls/member.py](apps/api/plane/api/urls/member.py)
- [apps/api/plane/api/urls/module.py](apps/api/plane/api/urls/module.py)
- [apps/api/plane/api/urls/project.py](apps/api/plane/api/urls/project.py)
- [apps/api/plane/api/views/__init__.py](apps/api/plane/api/views/__init__.py)
- [apps/api/plane/api/views/member.py](apps/api/plane/api/views/member.py)
- [apps/api/plane/api/views/project.py](apps/api/plane/api/views/project.py)
- [apps/api/plane/app/permissions/project.py](apps/api/plane/app/permissions/project.py)
- [apps/api/plane/app/serializers/draft.py](apps/api/plane/app/serializers/draft.py)
- [apps/api/plane/app/serializers/notification.py](apps/api/plane/app/serializers/notification.py)
- [apps/api/plane/app/serializers/page.py](apps/api/plane/app/serializers/page.py)
- [apps/api/plane/app/serializers/user.py](apps/api/plane/app/serializers/user.py)
- [apps/api/plane/app/views/analytic/advance.py](apps/api/plane/app/views/analytic/advance.py)
- [apps/api/plane/app/views/analytic/base.py](apps/api/plane/app/views/analytic/base.py)
- [apps/api/plane/app/views/analytic/project_analytics.py](apps/api/plane/app/views/analytic/project_analytics.py)
- [apps/api/plane/app/views/base.py](apps/api/plane/app/views/base.py)
- [apps/api/plane/app/views/cycle/archive.py](apps/api/plane/app/views/cycle/archive.py)
- [apps/api/plane/app/views/estimate/base.py](apps/api/plane/app/views/estimate/base.py)
- [apps/api/plane/app/views/module/archive.py](apps/api/plane/app/views/module/archive.py)
- [apps/api/plane/app/views/project/base.py](apps/api/plane/app/views/project/base.py)
- [apps/api/plane/app/views/project/invite.py](apps/api/plane/app/views/project/invite.py)
- [apps/api/plane/app/views/project/member.py](apps/api/plane/app/views/project/member.py)
- [apps/api/plane/app/views/search/base.py](apps/api/plane/app/views/search/base.py)
- [apps/api/plane/app/views/search/issue.py](apps/api/plane/app/views/search/issue.py)
- [apps/api/plane/app/views/view/base.py](apps/api/plane/app/views/view/base.py)
- [apps/api/plane/app/views/workspace/base.py](apps/api/plane/app/views/workspace/base.py)
- [apps/api/plane/app/views/workspace/cycle.py](apps/api/plane/app/views/workspace/cycle.py)
- [apps/api/plane/app/views/workspace/draft.py](apps/api/plane/app/views/workspace/draft.py)
- [apps/api/plane/app/views/workspace/member.py](apps/api/plane/app/views/workspace/member.py)
- [apps/api/plane/app/views/workspace/module.py](apps/api/plane/app/views/workspace/module.py)
- [apps/api/plane/app/views/workspace/user.py](apps/api/plane/app/views/workspace/user.py)
- [apps/api/plane/app/views/workspace/user_preference.py](apps/api/plane/app/views/workspace/user_preference.py)
- [apps/api/plane/authentication/utils/workspace_project_join.py](apps/api/plane/authentication/utils/workspace_project_join.py)
- [apps/api/plane/bgtasks/analytic_plot_export.py](apps/api/plane/bgtasks/analytic_plot_export.py)
- [apps/api/plane/space/serializer/issue.py](apps/api/plane/space/serializer/issue.py)
- [apps/api/plane/space/utils/grouper.py](apps/api/plane/space/utils/grouper.py)
- [apps/api/plane/tests/contract/api/test_api_permission_parity.py](apps/api/plane/tests/contract/api/test_api_permission_parity.py)
- [apps/api/plane/tests/contract/api/test_cycles.py](apps/api/plane/tests/contract/api/test_cycles.py)
- [apps/api/plane/tests/contract/api/test_project_members_roster_scope.py](apps/api/plane/tests/contract/api/test_project_members_roster_scope.py)
- [apps/api/plane/tests/contract/app/test_avatar_url_annotation.py](apps/api/plane/tests/contract/app/test_avatar_url_annotation.py)
- [apps/api/plane/tests/contract/app/test_deploy_board_cross_workspace_scope_app.py](apps/api/plane/tests/contract/app/test_deploy_board_cross_workspace_scope_app.py)
- [apps/api/plane/tests/contract/app/test_deploy_board_project_scope_app.py](apps/api/plane/tests/contract/app/test_deploy_board_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_draft_to_issue_owner_scope_app.py](apps/api/plane/tests/contract/app/test_draft_to_issue_owner_scope_app.py)
- [apps/api/plane/tests/contract/app/test_member_preference_scope_app.py](apps/api/plane/tests/contract/app/test_member_preference_scope_app.py)
- [apps/api/plane/tests/contract/app/test_project_invite_list_scope_app.py](apps/api/plane/tests/contract/app/test_project_invite_list_scope_app.py)
- [apps/api/plane/tests/contract/app/test_project_join_cross_project_activation.py](apps/api/plane/tests/contract/app/test_project_join_cross_project_activation.py)
- [apps/api/plane/tests/contract/app/test_project_member_is_active_authz.py](apps/api/plane/tests/contract/app/test_project_member_is_active_authz.py)
- [apps/api/plane/tests/contract/app/test_project_self_join_role_app.py](apps/api/plane/tests/contract/app/test_project_self_join_role_app.py)
- [apps/api/plane/tests/contract/app/test_search_guest_scope_app.py](apps/api/plane/tests/contract/app/test_search_guest_scope_app.py)
- [apps/api/plane/tests/contract/app/test_undecorated_action_authz_app.py](apps/api/plane/tests/contract/app/test_undecorated_action_authz_app.py)
- [apps/api/plane/tests/contract/app/test_user_owned_fk_scope_app.py](apps/api/plane/tests/contract/app/test_user_owned_fk_scope_app.py)
- [apps/api/plane/tests/contract/app/test_view_create_membership_app.py](apps/api/plane/tests/contract/app/test_view_create_membership_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_analytics_project_scope_app.py](apps/api/plane/tests/contract/app/test_workspace_analytics_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_cycles_modules_project_scope_app.py](apps/api/plane/tests/contract/app/test_workspace_cycles_modules_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_draft_project_membership_app.py](apps/api/plane/tests/contract/app/test_workspace_draft_project_membership_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_member_mass_assignment_app.py](apps/api/plane/tests/contract/app/test_workspace_member_mass_assignment_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_stats_grouping_project_scope_app.py](apps/api/plane/tests/contract/app/test_workspace_stats_grouping_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_user_preference_app.py](apps/api/plane/tests/contract/app/test_workspace_user_preference_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_user_profile_scope_app.py](apps/api/plane/tests/contract/app/test_workspace_user_profile_scope_app.py)
- [apps/api/plane/tests/unit/utils/test_grouper.py](apps/api/plane/tests/unit/utils/test_grouper.py)
- [apps/api/plane/tests/unit/views/test_routed_action_authorization.py](apps/api/plane/tests/unit/views/test_routed_action_authorization.py)
- [apps/api/plane/utils/analytics_plot.py](apps/api/plane/utils/analytics_plot.py)
- [apps/api/plane/utils/grouper.py](apps/api/plane/utils/grouper.py)
- [apps/api/plane/utils/permissions/project.py](apps/api/plane/utils/permissions/project.py)
- [packages/utils/src/module.ts](packages/utils/src/module.ts)

</details>



## Purpose and Scope
This wiki page provides a comprehensive technical overview of the project endpoints, workspace-level resources, membership controls, invitation flows, draft issues, views, global search, and analytics APIs within the Plane Django backend architecture (`apps/api/plane/`). It details data flows, serializer validations, custom permissions, and database annotations utilized by these subsystems.

---

## 1. Project Endpoints and Serializers

Projects serve as containers for work items, cycles, modules, pages, and states within a workspace. Project endpoints are implemented via `ProjectViewSet` (`apps/api/plane/app/views/project/base.py`) [apps/api/plane/app/views/project/base.py:48-100]() and `ProjectListCreateAPIEndpoint` (`apps/api/plane/api/views/project.py`) [apps/api/plane/api/views/project.py:81-148]().

### Data Architecture and Annotations
When querying projects, the backend annotates querysets with metadata such as user favorites, member roles, deployed board anchors, and intake counts using Django subqueries and database aggregations:

```python
# apps/api/plane/app/views/project/base.py
class ProjectViewSet(BaseViewSet):
    serializer_class = ProjectListSerializer
    model = Project
    webhook_event = "project"
    use_read_replica = True
    ...
```
[apps/api/plane/app/views/project/base.py:48-53]()

- **`ProjectCreateSerializer` & `ProjectUpdateSerializer`**: Located in `apps/api/plane/api/serializers/project.py` [apps/api/plane/api/serializers/project.py:22-197](), these serializers validate unique identifiers, verify that project leads and default assignees belong actively to the workspace, and generate fallback randomized icon properties (`logo_props`) if none are supplied.

```mermaid
graph TD
    A["Client Request"] --> B["ProjectListCreateAPIEndpoint.get"]
    B --> C["ProjectViewSet.get_queryset"]
    C --> D["Database Read Replica"]
    D --> E["Annotate: is_favorite, member_role, anchor, sort_order"]
    E --> F["ProjectListSerializer"]
    F --> G["JSON Response"]
```
*Figure 1: Project Retrieval and Annotation Flow*

Sources:
- `apps/api/plane/app/views/project/base.py:48-144` [apps/api/plane/app/views/project/base.py:48-144]()
- `apps/api/plane/api/views/project.py:81-204` [apps/api/plane/api/views/project.py:81-204]()
- `apps/api/plane/api/serializers/project.py:22-197` [apps/api/plane/api/serializers/project.py:22-197]()

---

## 2. Project Members and Invitations APIs

Membership within projects is governed by `ProjectMemberViewSet` (`apps/api/plane/app/views/project/member.py`) [apps/api/plane/app/views/project/member.py:37-43](), while invitations are handled by `ProjectInvitationsViewset` and `UserProjectInvitationsViewset` (`apps/api/plane/app/views/project/invite.py`) [apps/api/plane/app/views/project/invite.py:39-181]().

### Member Roster Management and Role Hierarchy
When adding members to a project via `ProjectMemberViewSet.create`:
1. Workspace roles are verified to ensure project members are not assigned roles inconsistent with their workspace privileges.
2. Existing inactive memberships (`is_active=False`) are updated and reactivated.
3. New `ProjectMember` and `ProjectUserProperty` records are bulk-created.
4. Asynchronous notification emails are dispatched via Celery tasks (`project_add_user_email`).

```mermaid
graph TD
    A["ProjectMemberViewSet.create"] --> B["Validate Workspace Roles"]
    B --> C["Check Existing ProjectMember Records"]
    C --> D["Bulk Update Reactivated Members"]
    C --> E["Bulk Create New ProjectMembers & Issue Properties"]
    E --> F["Trigger project_add_user_email Celery Task"]
    F --> G["Return ProjectMemberRoleSerializer Data"]
```
*Figure 2: Project Member Addition Flow*

### Invitation Workflows
- **`ProjectInvitationsViewset`**: Restricted to project admins (`ROLE.ADMIN`), handling email validation, JWT token generation for invites, and dispatching invitation background jobs [apps/api/plane/app/views/project/invite.py:57-130]().
- **`UserProjectInvitationsViewset`**: Allows authenticated workspace members to bulk-join accessible projects, enforcing network-level restrictions (e.g., secret projects require workspace admin privileges) [apps/api/plane/app/views/project/invite.py:132-181]().

Sources:
- `apps/api/plane/app/views/project/member.py:37-164` [apps/api/plane/app/views/project/member.py:37-164]()
- `apps/api/plane/app/views/project/invite.py:39-181` [apps/api/plane/app/views/project/invite.py:39-181]()

---

## 3. Workspace Drafts, Views, Search, and Analytics APIs

### Workspace Draft Issues
`WorkspaceDraftIssueViewSet` (`apps/api/plane/app/views/workspace/draft.py`) manages draft work items before formal publication [apps/api/plane/app/views/workspace/draft.py:67-116](). It annotates draft items with aggregate arrays for labels, assignees, and modules:

```python
# apps/api/plane/app/views/workspace/draft.py
class WorkspaceDraftIssueViewSet(BaseViewSet):
    model = DraftIssue

    def get_queryset(self):
        return (
            DraftIssue.objects.filter(workspace__slug=self.kwargs.get("slug"))
            .select_related("workspace", "project", "state", "parent")
            .prefetch_related("assignees", "labels", "draft_issue_module__module")
            ...
```
[apps/api/plane/app/views/workspace/draft.py:67-74]()

### Workspace Views
`WorkspaceViewViewSet` (`apps/api/plane/app/views/view/base.py`) handles custom filter views across a workspace [apps/api/plane/app/views/view/base.py:53-83](). It ensures locking mechanisms prevent unauthorized edits and verifies that guest roles only access views they own [apps/api/plane/app/views/view/base.py:93-137]().

### Global Search Endpoint
`GlobalSearchEndpoint` (`apps/api/plane/app/views/search/base.py`) provides unified querying across workspaces, projects, issues, cycles, modules, and pages [apps/api/plane/app/views/search/base.py:46-120](). For issues, it parses whole integers to match `sequence_id` fields while respecting project visibility constraints and guest permissions [apps/api/plane/app/views/search/base.py:83-120]().

### Analytics Endpoint
`AnalyticsEndpoint` (`apps/api/plane/app/views/analytic/base.py`) aggregates workspace work item distributions across axes (e.g., states, labels, assignees, cycles, modules) [apps/api/plane/app/views/analytic/base.py:38-169](). It validates requested dimensions against `VALID_ANALYTICS_FIELDS` and `VALID_YAXIS`, queries active project memberships, and builds graph payloads [apps/api/plane/app/views/analytic/base.py:41-76]().

Sources:
- `apps/api/plane/app/views/workspace/draft.py:67-116` [apps/api/plane/app/views/workspace/draft.py:67-116]()
- `apps/api/plane/app/views/view/base.py:53-137` [apps/api/plane/app/views/view/base.py:53-137]()
- `apps/api/plane/app/views/search/base.py:46-120` [apps/api/plane/app/views/search/base.py:46-120]()
- `apps/api/plane/app/views/analytic/base.py:38-169` [apps/api/plane/app/views/analytic/base.py:38-169]()

---

## 4. Permissions and Authorization Architecture

Access control for projects and workspaces relies on Django REST Framework `BasePermission` classes located in `apps/api/plane/app/permissions/project.py` [apps/api/plane/app/permissions/project.py:13-182]() and mirrored in `apps/api/plane/utils/permissions/project.py` [apps/api/plane/utils/permissions/project.py:13-162]().

### Key Permission Classes
- **`ProjectBasePermission`**: Enforces that safe methods (`GET`, `HEAD`, `OPTIONS`) require active workspace membership, `POST` requests require workspace admin/member standing, and mutations require active project admin membership or workspace admin rights [apps/api/plane/app/permissions/project.py:13-54]().
- **`ProjectMemberPermission`**: Restricts project membership administration to authorized roles on the target project [apps/api/plane/app/permissions/project.py:101-133]().
- **`ProjectAdminPermission`**: Validates project admin status or workspace admin privileges overlapping with project membership [apps/api/plane/app/permissions/project.py:169-182]().

```mermaid
graph TD
    A["API Request"] --> B{"Request Method"}
    B -- "SAFE_METHODS" --> C["Check WorkspaceMember is_active=True"]
    B -- "POST" --> D["Check WorkspaceMember Role [ADMIN, MEMBER]"]
    B -- "PUT/PATCH/DELETE" --> E["Check ProjectMember Role (ADMIN or Workspace ADMIN)"]
    C --> F["Allow or Deny"]
    D --> F
    E --> F
```
*Figure 3: Project Authorization Evaluation Logic*

Sources:
- `apps/api/plane/app/permissions/project.py:13-182` [apps/api/plane/app/permissions/project.py:13-182]()
- `apps/api/plane/utils/permissions/project.py:13-163` [apps/api/plane/utils/permissions/project.py:13-162]()

---

