<!-- source: DeepWiki mcp.deepwiki.com · repo makeplane/plane · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/api/plane/api/urls/cycle.py](apps/api/plane/api/urls/cycle.py)
- [apps/api/plane/api/views/asset.py](apps/api/plane/api/views/asset.py)
- [apps/api/plane/api/views/cycle.py](apps/api/plane/api/views/cycle.py)
- [apps/api/plane/api/views/issue.py](apps/api/plane/api/views/issue.py)
- [apps/api/plane/api/views/module.py](apps/api/plane/api/views/module.py)
- [apps/api/plane/app/views/asset/base.py](apps/api/plane/app/views/asset/base.py)
- [apps/api/plane/app/views/asset/v2.py](apps/api/plane/app/views/asset/v2.py)
- [apps/api/plane/app/views/issue/link.py](apps/api/plane/app/views/issue/link.py)
- [apps/api/plane/app/views/issue/subscriber.py](apps/api/plane/app/views/issue/subscriber.py)
- [apps/api/plane/db/models/asset.py](apps/api/plane/db/models/asset.py)
- [apps/api/plane/settings/storage.py](apps/api/plane/settings/storage.py)
- [apps/api/plane/space/views/asset.py](apps/api/plane/space/views/asset.py)
- [apps/api/plane/tests/contract/api/test_api_write_roles.py](apps/api/plane/tests/contract/api/test_api_write_roles.py)
- [apps/api/plane/tests/contract/api/test_external_api_guest_issue_visibility.py](apps/api/plane/tests/contract/api/test_external_api_guest_issue_visibility.py)
- [apps/api/plane/tests/contract/api/test_generic_asset.py](apps/api/plane/tests/contract/api/test_generic_asset.py)
- [apps/api/plane/tests/contract/api/test_generic_asset_project_scope.py](apps/api/plane/tests/contract/api/test_generic_asset_project_scope.py)
- [apps/api/plane/tests/contract/api/test_work_item_link_relation_project_scope.py](apps/api/plane/tests/contract/api/test_work_item_link_relation_project_scope.py)
- [apps/api/plane/tests/contract/app/test_asset_role_scope_app.py](apps/api/plane/tests/contract/app/test_asset_role_scope_app.py)
- [apps/api/plane/tests/contract/app/test_issue_id_project_scope_app.py](apps/api/plane/tests/contract/app/test_issue_id_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_space_asset_comment_scope_app.py](apps/api/plane/tests/contract/app/test_space_asset_comment_scope_app.py)
- [apps/api/plane/tests/contract/app/test_space_asset_mutation_scope_app.py](apps/api/plane/tests/contract/app/test_space_asset_mutation_scope_app.py)
- [apps/api/plane/tests/contract/app/test_static_asset_disposition_app.py](apps/api/plane/tests/contract/app/test_static_asset_disposition_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_asset_routes_project_scope_app.py](apps/api/plane/tests/contract/app/test_workspace_asset_routes_project_scope_app.py)
- [apps/api/plane/tests/unit/settings/__init__.py](apps/api/plane/tests/unit/settings/__init__.py)
- [apps/api/plane/tests/unit/settings/test_storage.py](apps/api/plane/tests/unit/settings/test_storage.py)
- [apps/api/plane/tests/unit/views/test_issue_link.py](apps/api/plane/tests/unit/views/test_issue_link.py)

</details>



This page provides a reference for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Plane repository. It connects natural language product features and user-facing terminology to their precise backend models, frontend components, and architectural services.

## Core Domain Entities

The following table defines the primary data models used to organize work, projects, and users within the Plane platform.

| Term | Definition | Key Code Entities |
| :--- | :--- | :--- |
| **Work Item / Issue** | The fundamental unit of task tracking containing metadata such as states, priorities, assignees, and comments. | `Issue` [[apps/api/plane/api/views/issue.py:1-71]()], `IssueLink` [[apps/api/plane/app/views/issue/link.py:20-29]()] |
| **Cycle** | A time-bound container for work items, typically used for sprint planning and progress burn-down tracking. | `Cycle` [[apps/api/plane/api/views/cycle.py:39-40]()], `CycleIssue` [[apps/api/plane/api/views/cycle.py:40-41]()] |
| **Module** | A logical grouping of work items to represent milestones, releases, or epics within a project. | `Module` [[apps/api/plane/api/views/module.py:31-35]()], `ModuleIssue` [[apps/api/plane/api/views/module.py:35-36]()] |
| **State** | The workflow stage of a work item (e.g., "Backlog", "Todo", "In Progress", "Done"), mapped to state groups. | `State`, `StateGroup` [[apps/api/plane/api/views/issue.py:70-83]()] |
| **Workspace** | The top-level administrative boundary encompassing multiple projects, members, and organization settings. | `Workspace` [[apps/api/plane/api/views/asset/v2.py:22-22]()] |
| **Project** | A container within a workspace where work items, cycles, modules, views, and pages reside. | `Project` [[apps/api/plane/api/views/issue.py:70-78]()] |

Sources: [[apps/api/plane/api/views/issue.py:1-83](), [apps/api/plane/api/views/cycle.py:39-48](), [apps/api/plane/api/views/module.py:31-41]()]

### Entity Relationship Diagram

The following entity relationship diagram maps core domain concepts to Django database models.

```mermaid
erDiagram
    WORKSPACE ||--o{ PROJECT : "contains"
    PROJECT ||--o{ ISSUE : "tracks"
    PROJECT ||--o{ CYCLE : "schedules"
    PROJECT ||--o{ MODULE : "categorizes"
    ISSUE ||--o{ ISSUE_LINK : "has"
    ISSUE ||--o{ FILE_ASSET : "attaches"
    
    WORKSPACE {
        uuid id "PK"
        string slug "slug"
    }
    
    PROJECT {
        uuid id "PK"
        uuid workspace_id "FK"
        string identifier "identifier"
    }
    
    ISSUE {
        uuid id "PK"
        uuid project_id "FK"
        string name "name"
        int sequence_id "sequence_id"
    }
    
    CYCLE {
        uuid id "PK"
        uuid project_id "FK"
        string name "name"
    }
    
    MODULE {
        uuid id "PK"
        uuid project_id "FK"
        string name "name"
    }
```
Sources: [[apps/api/plane/api/views/issue.py:70-83](), [apps/api/plane/api/views/cycle.py:39-47](), [apps/api/plane/api/views/module.py:31-41]()]

---

## Editor & Collaboration Jargon

Terms and architectural components related to rich-text authoring and real-time collaborative editing.

*   **`EditorRefApi`**: A custom imperative handle exposed by editor components to let parent widgets control the editor instance programmatically (e.g., clearing content, focusing, inserting nodes).
*   **`FileAsset`**: The backend model managing uploaded files, attachments, and profile/cover media, integrated with S3 presigned URLs.
    *   Implementation: [[apps/api/plane/api/views/asset/v2.py:22-22](), [apps/api/plane/settings/storage.py:22-26]()]
*   **Hocuspocus / Live Server**: An Express-based real-time server that coordinates WebSockets and Yjs CRDT document synchronization.

Sources: [[apps/api/plane/api/views/asset/v2.py:22-28](), [apps/api/plane/settings/storage.py:22-38]()]

### Editor Collaboration Flow Diagram

The following diagram illustrates how user input flows from React components through Tiptap and Yjs to the live collaboration server.

```mermaid
sequenceDiagram
    participant User as "React UI"
    participant Hook as "useEditor"
    participant Tiptap as "Tiptap Core"
    participant Yjs as "Y.Doc CRDT"
    participant LiveServer as "Hocuspocus Live Server"

    User->>Hook: "Type content"
    Hook->>Tiptap: "dispatch transaction"
    Tiptap->>Yjs: "update state vector"
    Yjs-->>LiveServer: "WebSocket binary sync"
    LiveServer-->>Yjs: "Broadcast update"
```
Sources: [[apps/api/plane/api/views/issue.py:1-71](), [apps/api/plane/app/views/asset/base.py:1-25]()]

---

## Technical Abbreviations & Infrastructure

| Abbreviation | Full Term | Context in Plane |
| :--- | :--- | :--- |
| **AIO** | All-In-One | A unified Docker image bundling all services (Web, API, Worker, Redis, Postgres) for single-container deployments. |
| **DRF** | Django REST Framework | The toolkit utilized for structuring the backend Python API endpoints. |
| **CRDT** | Conflict-free Replicated Data Type | The underlying mathematical structure used by Yjs for real-time concurrent editing. |
| **SWR** | Stale-While-Revalidate | Data fetching strategy used across frontend views. |
| **MobX** | MobX | State management library used for complex reactive state stores in shared packages. |

Sources: [[README.md:31-47](), [CONTRIBUTING.md:35-46]()]

---

## Codebase Structure Terms

*   **`apps/api`**: The core Django application managing database models, background tasks, and REST APIs. [[CONTRIBUTING.md:51-51]()]
*   **`apps/web`**: The main React-based frontend application for project management. [[README.md:73-77]()]
*   **`apps/admin`**: The administrative console for instance setup and configuration (God mode). [[README.md:46-46]()]
*   **`apps/space`**: The public-facing client interface for deploy boards and external shared spaces. [[apps/api/plane/space/views/asset.py:19-21]()]
*   **`packages/`**: Shared monorepo packages including design systems (`propel`), i18n, types, and rich text editors.

Sources: [[CONTRIBUTING.md:49-52](), [apps/api/plane/space/views/asset.py:19-21]()]