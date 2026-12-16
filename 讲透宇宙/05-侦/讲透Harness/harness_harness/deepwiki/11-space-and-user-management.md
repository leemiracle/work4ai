<!-- source: DeepWiki mcp.deepwiki.com · repo harness/harness · page 11 Space and User Management · fetched 2026-11-13 -->

# Space and User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/migrate/create_repo.go](app/api/controller/migrate/create_repo.go)
- [app/api/controller/repo/create.go](app/api/controller/repo/create.go)
- [app/api/controller/repo/create_fork.go](app/api/controller/repo/create_fork.go)
- [app/api/controller/repo/find.go](app/api/controller/repo/find.go)
- [app/api/controller/repo/helper.go](app/api/controller/repo/helper.go)
- [app/api/controller/repo/import.go](app/api/controller/repo/import.go)
- [app/api/controller/repo/update_public_access.go](app/api/controller/repo/update_public_access.go)
- [app/api/controller/repo/update_public_access_test.go](app/api/controller/repo/update_public_access_test.go)
- [app/api/controller/space/create.go](app/api/controller/space/create.go)
- [app/api/controller/space/import.go](app/api/controller/space/import.go)
- [app/api/controller/space/import_repositories.go](app/api/controller/space/import_repositories.go)
- [app/api/controller/space/list_repositories.go](app/api/controller/space/list_repositories.go)
- [app/api/request/common.go](app/api/request/common.go)
- [app/api/request/repo.go](app/api/request/repo.go)
- [app/store/database/repo.go](app/store/database/repo.go)
- [app/store/database/repo_test.go](app/store/database/repo_test.go)
- [app/store/database/space.go](app/store/database/space.go)
- [app/store/database/space_test.go](app/store/database/space_test.go)
- [types/repo.go](types/repo.go)
- [types/space.go](types/space.go)
- [web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss](web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss)
- [web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss.d.ts](web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss.d.ts)
- [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx](web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx)
- [web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss](web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss)
- [web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss.d.ts](web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss.d.ts)
- [web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx](web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx)
- [web/src/components/CopyButton/CopyButton.tsx](web/src/components/CopyButton/CopyButton.tsx)
- [web/src/hooks/useGetRepositoryMetadata.ts](web/src/hooks/useGetRepositoryMetadata.ts)
- [web/src/pages/Repository/EmptyRepositoryInfo.tsx](web/src/pages/Repository/EmptyRepositoryInfo.tsx)
- [web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss](web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss)
- [web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss.d.ts](web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss.d.ts)
- [web/src/pages/Repository/RepositoryHeader/RepositoryHeader.tsx](web/src/pages/Repository/RepositoryHeader/RepositoryHeader.tsx)
- [web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx](web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx)
- [web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss](web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss)
- [web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss.d.ts](web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss.d.ts)
- [web/src/pages/SpaceAccessControl/SpaceAccessControl.tsx](web/src/pages/SpaceAccessControl/SpaceAccessControl.tsx)

</details>



This section covers the management of hierarchical namespaces (Spaces) and the administration of users and access control within the Gitness platform. Spaces serve as the primary organizational unit for repositories, pipelines, and secrets, while User Management handles the lifecycle of principals and their permissions.

## Space Management

Spaces are hierarchical containers that allow for logical grouping of resources. They support nested structures, enabling organizations to mirror their internal hierarchy. The `space.Controller` manages the lifecycle of these entities, including creation, updates, and deletion.

### Key Components
*   **Hierarchical Paths**: Gitness uses a path-based resolution system where each space has a unique path (e.g., `org/team/project`). This is managed by the `SpaceStore` and cached via `SpacePathCache` [app/store/database/space.go:43-50]().
*   **Recursive Resolution**: The system supports recursive path resolution to find spaces by their full string reference, handling both top-level and nested segments [app/store/database/space.go:155-187]().
*   **Bulk Repository Import**: Spaces support the bulk import of repositories from external providers. The `ImportRepositories` and `Import` methods in the controller coordinate with the `importer` service to migrate multiple repositories asynchronously [app/api/controller/space/import_repositories.go:48-67](), [app/api/controller/space/import.go:48-71]().
*   **Public Access**: Visibility is governed at the space level, impacting all child resources. The `publicAccess` service checks if public access is supported before allowing a space or repository to be marked as public [app/api/controller/repo/create.go:82-93]().

### Space Operations Flow
The following diagram illustrates the relationship between the UI and the backend controller logic for space and repository operations within spaces.

**Space and Repository Creation Flow**
```mermaid
graph TD
    subgraph "web/src (Frontend)"
        A["NewSpaceModalButton"] -- "POST /api/v1/spaces" --> B["Space Creation"]
        C["NewRepoModalButton"] -- "POST /api/v1/repos" --> D["Repo Creation"]
        E["ImportSpaceForm"] -- "POST /api/v1/spaces/import" --> F["Bulk Import"]
    end

    subgraph "app/api/controller (Backend)"
        B --> G["space.Controller.Create"]
        D --> H["repo.Controller.Create"]
        F --> I["space.Controller.Import"]
        H --> J["repo.Controller.getSpaceCheckAuthRepoCreation"]
    end

    subgraph "app/store/database (Data Layer)"
        G --> K["SpaceStore.Create"]
        H --> L["RepoStore.Create"]
        K --> M[("Table: spaces")]
        L --> N[("Table: repositories")]
    end

    style G stroke-width:2px
    style H stroke-width:2px
```
Sources: [app/api/controller/repo/create.go:72-107](), [app/api/controller/space/import.go:79-125](), [app/store/database/space.go:61-74](), [app/store/database/repo.go:64-102]().

For details, see [Space Management](#11.1).

## User Management and Access Control

User Management handles registration, authentication, and the assignment of permissions within spaces. Gitness implements a Role-Based Access Control (RBAC) system where users (Principals) are granted memberships to spaces with specific roles.

### Key Components
*   **Principals and Members**: A `Principal` represents a user or service account [types/repo.go:121](). Membership is established at the space level, and permissions are checked against the `auth.Session` of the actor [app/api/controller/repo/create.go:72-77]().
*   **Access Control UI**: The `SpaceAccessControl` page and `AddNewMember` component allow administrators to manage who has access to a specific namespace [web/src/pages/SpaceAccessControl/SpaceAccessControl.tsx](), [web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx]().
*   **Clone Credentials**: To interact with repositories via CLI, users can generate temporary credentials. The `CloneButtonTooltip` triggers the `CloneCredentialDialog`, which interacts with the backend to provide the necessary Git authentication details [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx:108-131]().

### Code Entity Mapping
The diagram below bridges the natural language concepts of "Users" and "Spaces" to the internal code structures used for storage and authorization.

**Entity Relationship Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        U["User"]
        S["Space"]
        R["Repository"]
    end

    subgraph "Code Entity (types/)"
        TP["types.Principal"]
        TS["types.Space"]
        TR["types.Repository"]
    end

    subgraph "Database Store (app/store/database/)"
        PS["PrincipalStore"]
        SS["SpaceStore"]
        RS["RepoStore"]
    end

    U -- "maps to" --> TP
    S -- "maps to" --> TS
    R -- "maps to" --> TR
    TP -- "stored via" --> PS
    TS -- "stored via" --> SS
    TR -- "stored via" --> RS
    TS -- "parent of" --> TR
```
Sources: [types/repo.go:42-87](), [app/store/database/repo.go:57-62](), [app/store/database/space.go:54-58]().

### Access Control Features
*   **Resource Limiting**: The backend enforces limits on the number of repositories a space can contain via `resourceLimiter` [app/api/controller/repo/create.go:122-124]().
*   **Audit Logging**: Significant actions like repository creation or imports are recorded in the audit trail using `auditService.Log` [app/api/controller/repo/import.go:113-125]().

For details, see [User Management and Access Control](#11.2).

## Summary Table of Space and User Operations

| Feature | Backend Controller / Service | Frontend Component |
| :--- | :--- | :--- |
| **Space Creation** | `space.Controller.Create` | `NewSpaceModalButton` |
| **Space Path Lookup** | `SpaceStore.FindByRef` | `SpaceSelector` |
| **Repository Creation** | `repo.Controller.Create` | `NewRepoModalButton` |
| **Forking** | `repo.Controller.CreateFork` | `RepositoryHeader` |
| **Access Management** | `apiauth.Check` | `SpaceAccessControl` |
| **Clone Credentials** | `urlProvider.GenerateGITCloneURL` | `CloneCredentialDialog` |

Sources: [app/api/controller/repo/create.go:69-72](), [app/api/controller/repo/create_fork.go:64-69](), [app/store/database/space.go:150-154](), [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx:40-47]().

---

