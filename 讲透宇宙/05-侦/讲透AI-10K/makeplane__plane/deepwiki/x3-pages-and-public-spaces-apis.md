<!-- source: DeepWiki mcp.deepwiki.com · repo makeplane/plane · extra page Pages and Public Spaces APIs · fetched 2026-11-19 -->

# Pages and Public Spaces APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/plane/app/permissions/page.py](apps/api/plane/app/permissions/page.py)
- [apps/api/plane/app/urls/api.py](apps/api/plane/app/urls/api.py)
- [apps/api/plane/app/urls/page.py](apps/api/plane/app/urls/page.py)
- [apps/api/plane/app/views/__init__.py](apps/api/plane/app/views/__init__.py)
- [apps/api/plane/app/views/exporter/base.py](apps/api/plane/app/views/exporter/base.py)
- [apps/api/plane/app/views/page/base.py](apps/api/plane/app/views/page/base.py)
- [apps/api/plane/app/views/page/version.py](apps/api/plane/app/views/page/version.py)
- [apps/api/plane/bgtasks/issue_activities_task.py](apps/api/plane/bgtasks/issue_activities_task.py)
- [apps/api/plane/license/api/views/instance.py](apps/api/plane/license/api/views/instance.py)
- [apps/api/plane/space/views/intake.py](apps/api/plane/space/views/intake.py)
- [apps/api/plane/space/views/issue.py](apps/api/plane/space/views/issue.py)
- [apps/api/plane/space/views/project.py](apps/api/plane/space/views/project.py)
- [apps/api/plane/tests/contract/app/test_export_history_scope.py](apps/api/plane/tests/contract/app/test_export_history_scope.py)
- [apps/api/plane/tests/contract/app/test_export_order_by_allowlist_app.py](apps/api/plane/tests/contract/app/test_export_order_by_allowlist_app.py)
- [apps/api/plane/tests/contract/app/test_issue_subresource_scope_app.py](apps/api/plane/tests/contract/app/test_issue_subresource_scope_app.py)
- [apps/api/plane/tests/contract/app/test_page_guest_view_scope_app.py](apps/api/plane/tests/contract/app/test_page_guest_view_scope_app.py)
- [apps/api/plane/tests/contract/app/test_page_order_by_allowlist_app.py](apps/api/plane/tests/contract/app/test_page_order_by_allowlist_app.py)
- [apps/api/plane/tests/contract/app/test_page_version_project_scope_app.py](apps/api/plane/tests/contract/app/test_page_version_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_spaces_board_object_scope_app.py](apps/api/plane/tests/contract/app/test_spaces_board_object_scope_app.py)
- [apps/api/plane/tests/unit/bg_tasks/test_issue_activity_scope.py](apps/api/plane/tests/unit/bg_tasks/test_issue_activity_scope.py)
- [apps/api/plane/utils/order_queryset.py](apps/api/plane/utils/order_queryset.py)
- [apps/api/plane/utils/permissions/page.py](apps/api/plane/utils/permissions/page.py)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/pages/(detail)/[pageId]/page.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/pages/(detail)/[pageId]/page.tsx)
- [packages/constants/src/auth/core.ts](packages/constants/src/auth/core.ts)
- [packages/constants/src/auth/extended.ts](packages/constants/src/auth/extended.ts)
- [packages/types/src/instance/auth-ee.ts](packages/types/src/instance/auth-ee.ts)
- [packages/types/src/instance/base.ts](packages/types/src/instance/base.ts)
- [packages/types/src/instance/index.ts](packages/types/src/instance/index.ts)
- [packages/types/src/users.ts](packages/types/src/users.ts)
- [packages/types/src/workspace.ts](packages/types/src/workspace.ts)

</details>



## Purpose and Scope

This page details the backend architecture, API endpoints, serialization layers, versioning, permission frameworks, and public deploy board (Spaces) integrations for pages and public projects within the Plane monorepo (`https://github.com/makeplane/plane`). It covers the authenticated workspace page management APIs implemented in `PageViewSet`, the security scoping enforced by `ProjectPagePermission`, and the unauthenticated public Spaces API surface (`ProjectIssuesPublicEndpoint`, `IntakeIssuePublicViewSet`, and deploy board endpoints) designed for external collaboration boards.

Sources:
- `apps/api/plane/app/views/page/base.py`
- `apps/api/plane/app/permissions/page.py`
- `apps/api/plane/space/views/issue.py`
- `apps/api/plane/space/views/intake.py`
- `apps/api/plane/space/views/project.py`

---

## Page API Architecture and Endpoints (`PageViewSet`)

Pages in Plane are hierarchical, project-associated documents supporting rich text content (`description_json`, `description_binary`, `description_html`), labels, favorites, and locking. The core CRUD operations and custom query transformations are managed by `PageViewSet` [apps/api/plane/app/views/page/base.py:77-186]().

### Queryset Filtering and Annotations

The `get_queryset()` method of `PageViewSet` builds a highly optimized queryset scoped to the active workspace (`slug`) and project (`project_id`) [apps/api/plane/app/views/page/base.py:83-143](). Key features include:
- **Favorite Exists Annotation**: Annotates each page with an `is_favorite` boolean via `UserFavorite` subqueries [apps/api/plane/app/views/page/base.py:84-104]().
- **Project Association**: Filters pages linked via `ProjectPage` where the project is active and unarchived [apps/api/plane/app/views/page/base.py:94-98, 141-141]().
- **Query Parameter Sanitization**: Protects against Django ORM `order_by` injection vulnerabilities by sanitizing user-supplied `order_by` parameters against `PAGE_ORDER_BY_ALLOWLIST` [apps/api/plane/utils/order_queryset.py:79-84, 135-156]() and pinning favorites first [apps/api/plane/app/views/page/base.py:113-121]().
- **Aggregations**: Collects `label_ids` and `project_ids` using PostgreSQL `ArrayAgg` and `Coalesce` [apps/api/plane/app/views/page/base.py:128-140]().

```python
class PageViewSet(BaseViewSet):
    serializer_class = PageSerializer
    model = Page
    permission_classes = [ProjectPagePermission]
    search_fields = ["name"]
```
*(Excerpt from `PageViewSet` definition)* [apps/api/plane/app/views/page/base.py:77-82]()

### Creation and Hierarchical Management

When creating a page (`create`), `PageViewSet` initializes serializers with contextual attributes (`project_id`, `owned_by_id`, and rich text payloads) and triggers an asynchronous transaction task `page_transaction.delay(...)` to track history [apps/api/plane/app/views/page/base.py:145-168](). 

For recursive operations such as archiving or unarchiving a page and all of its nested descendant pages, raw SQL with recursive Common Table Expressions (CTEs) is executed via database cursors (`unarchive_archive_page_and_descendants`) [apps/api/plane/app/views/page/base.py:61-75]().

Sources:
- `apps/api/plane/app/views/page/base.py`
- `apps/api/plane/utils/order_queryset.py`

---

## Page Permissions and Security (`ProjectPagePermission`)

Access control for workspace and project pages is governed by `ProjectPagePermission`, a custom Django REST Framework permission class [apps/api/plane/app/permissions/page.py:18-22]().

### Permission Evaluation Flow

1. **Authentication Check**: Anonymous requests are immediately rejected (`request.user.is_anonymous`) [apps/api/plane/app/permissions/page.py:28-29]().
2. **Project Membership**: Validates active membership in the target project via `_check_project_member_access` [apps/api/plane/app/permissions/page.py:73-86]().
3. **Object Scoping**: When a `page_id` is supplied, the view ensures the page belongs to the workspace and maintains an active, non-deleted `ProjectPage` relation to the project [apps/api/plane/app/permissions/page.py:41-55](). This mitigates cross-project ID leakage within the same tenant [apps/api/plane/tests/contract/app/test_page_guest_view_scope_app.py:1-40]().
4. **Role and Visibility Rules**:
   - Page owners (`page.owned_by_id == user_id`) bypass strict role restrictions [apps/api/plane/app/permissions/page.py:57-59]().
   - Guest roles (`ROLE.GUEST`) are restricted unless `guest_view_all_features` is enabled on the project [apps/api/plane/app/permissions/page.py:61-64]().
   - HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`) are gated by role (`ADMIN`, `MEMBER`, `GUEST`) [apps/api/plane/app/permissions/page.py:105-134]().

Sources:
- `apps/api/plane/app/permissions/page.py`
- `apps/api/plane/utils/permissions/page.py`

---

## Public Spaces (Deploy Board) API Surface

Plane allows projects and issues to be published externally via "Deploy Boards" (`DeployBoard` model). The `plane.space` app provides unauthenticated (`AllowAny`) or read-optimized endpoints under `/api/public/anchor/<anchor>/...` [apps/api/plane/space/views/issue.py:106-107]().

### Deploy Board Resolution and Settings

Public endpoints resolve their parent entity via a unique UUID or slug anchor:
- **`ProjectDeployBoardPublicSettingsEndpoint`**: Retrieves public deploy board configuration and metadata using the URL `anchor` [apps/api/plane/space/views/project.py:19-25]().
- **`WorkspaceProjectDeployBoardEndpoint`**: Lists public projects within a workspace [apps/api/plane/space/views/project.py:28-51]().
- **`ProjectMembersEndpoint`**: Returns active project members visible on the public board [apps/api/plane/space/views/project.py:65-86]().

### Public Issues and Intake Endpoints

- **`ProjectIssuesPublicEndpoint`**: Fetches filtered, ordered, and grouped issues for a public project board using `Issue.issue_objects` (which excludes draft, archived, and triage states) [apps/api/plane/space/views/issue.py:106-123]() and annotates sub-issue, link, and attachment counts [apps/api/plane/space/views/issue.py:137-156]().
- **`IntakeIssuePublicViewSet`**: Manages public intake submissions on a deploy board, verifying that intake instances are bound to the board's project and sanitizing HTML content via `validate_html_content` to prevent stored XSS [apps/api/plane/space/views/intake.py:32-170]().

### Object-ID Scoping and Security (`WEB-8283`)

To prevent cross-tenant or cross-project data manipulation on public boards, helper guards bind caller-supplied object IDs to the deploy board's project and workspace:
- `_issue_in_board_scope(issue_id, project_deploy_board)` ensures written interactions (comments, votes, reactions) target valid issues exposed by that specific board [apps/api/plane/space/views/issue.py:76-87]().
- `_comment_in_board_scope(comment_id, project_deploy_board)` validates external comment access levels [apps/api/plane/space/views/issue.py:90-97]().

Sources:
- `apps/api/plane/space/views/issue.py`
- `apps/api/plane/space/views/intake.py`
- `apps/api/plane/space/views/project.py`
- `apps/api/plane/tests/contract/app/test_spaces_board_object_scope_app.py`

---

## Architectural Diagrams

### Diagram 1: Page API Data Flow & Request Processing
This diagram bridges natural language concepts to code entities for page requests, depicting how `PageViewSet` interacts with serializers, security permissions, and background tasks.

```mermaid
graph TD
    Client["Client Request"] --> APIRouter["URL Router apps/api/plane/app/urls/page.py"]
    APIRouter --> ViewSet["PageViewSet apps/api/plane/app/views/page/base.py"]
    
    subgraph SecurityLayer
        ViewSet --> Perm["ProjectPagePermission apps/api/plane/app/permissions/page.py"]
        Perm --> Sanitizer["sanitize_order_by apps/api/plane/utils/order_queryset.py"]
    end

    subgraph DataLayer
        Sanitizer --> QS["PageViewSet.get_queryset()"]
        QS --> DB[(PostgreSQL Database: pages, project_pages)]
    end

    subgraph AsyncProcessing
        ViewSet -->|Create/Update| Task["page_transaction apps/api/plane/bgtasks/page_transaction_task.py"]
    end

    DB --> Serializer["PageSerializer / PageDetailSerializer"]
    Serializer --> Response["HTTP 200/201 Response"]
```
Sources:
- `apps/api/plane/app/views/page/base.py`
- `apps/api/plane/app/permissions/page.py`
- `apps/api/plane/utils/order_queryset.py`

### Diagram 2: Public Spaces Deploy Board Resolution & Scoping
This diagram illustrates the flow for public Spaces (deploy board) requests, mapping public API endpoints to anchor resolution and object-scoping security checks.

```mermaid
graph TD
    PublicClient["Public User / Browser"] --> PublicRouter["Public URL Router /api/public/anchor/<anchor>"]
    
    PublicRouter --> Endpoint1["ProjectIssuesPublicEndpoint apps/api/plane/space/views/issue.py"]
    PublicRouter --> Endpoint2["IntakeIssuePublicViewSet apps/api/plane/space/views/intake.py"]
    PublicRouter --> Endpoint3["ProjectDeployBoardPublicSettingsEndpoint apps/api/plane/space/views/project.py"]

    subgraph ScopeValidation
        Endpoint1 --> BoardLookup["DeployBoard.objects.filter(anchor=anchor)"]
        BoardLookup --> ScopeCheck["_issue_in_board_scope() apps/api/plane/space/views/issue.py"]
    end

    ScopeCheck --> PublicDB[(PostgreSQL Database: DeployBoard, Issue, IntakeIssue)]
    PublicDB --> PublicResponse["JSON Response (Public Board Data)"]
```
Sources:
- `apps/api/plane/space/views/issue.py`
- `apps/api/plane/space/views/intake.py`
- `apps/api/plane/space/views/project.py`
- `apps/api/plane/tests/contract/app/test_spaces_board_object_scope_app.py`

---

