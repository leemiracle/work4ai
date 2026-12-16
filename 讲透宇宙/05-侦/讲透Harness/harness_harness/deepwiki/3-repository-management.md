<!-- source: DeepWiki mcp.deepwiki.com · repo harness/harness · page 3 Repository Management · fetched 2026-11-13 -->

# Repository Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/migrate/create_repo.go](app/api/controller/migrate/create_repo.go)
- [app/api/controller/repo/create.go](app/api/controller/repo/create.go)
- [app/api/controller/repo/create_fork.go](app/api/controller/repo/create_fork.go)
- [app/api/controller/repo/helper.go](app/api/controller/repo/helper.go)
- [app/api/controller/repo/import.go](app/api/controller/repo/import.go)
- [app/api/controller/repo/update_public_access.go](app/api/controller/repo/update_public_access.go)
- [app/api/controller/repo/update_public_access_test.go](app/api/controller/repo/update_public_access_test.go)
- [app/api/controller/space/create.go](app/api/controller/space/create.go)
- [app/api/controller/space/import.go](app/api/controller/space/import.go)
- [app/api/controller/space/import_repositories.go](app/api/controller/space/import_repositories.go)
- [app/api/request/common.go](app/api/request/common.go)
- [app/api/request/repo.go](app/api/request/repo.go)
- [app/store/database/repo.go](app/store/database/repo.go)
- [app/store/database/repo_test.go](app/store/database/repo_test.go)
- [app/store/database/space.go](app/store/database/space.go)
- [app/store/database/space_test.go](app/store/database/space_test.go)
- [types/repo.go](types/repo.go)
- [types/space.go](types/space.go)
- [web/src/components/NoResultCard/NoResultCard.module.scss](web/src/components/NoResultCard/NoResultCard.module.scss)
- [web/src/components/NoResultCard/NoResultCard.tsx](web/src/components/NoResultCard/NoResultCard.tsx)
- [web/src/components/ResourceListingPagination/ResourceListingPagination.tsx](web/src/components/ResourceListingPagination/ResourceListingPagination.tsx)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss.d.ts](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss.d.ts)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.tsx](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.tsx)
- [web/src/hooks/useUpdateQueryParams.ts](web/src/hooks/useUpdateQueryParams.ts)
- [web/src/icons/Launch.svg](web/src/icons/Launch.svg)
- [web/src/pages/PullRequests/PullRequests.module.scss](web/src/pages/PullRequests/PullRequests.module.scss)
- [web/src/pages/PullRequests/PullRequests.module.scss.d.ts](web/src/pages/PullRequests/PullRequests.module.scss.d.ts)
- [web/src/pages/PullRequests/PullRequests.tsx](web/src/pages/PullRequests/PullRequests.tsx)
- [web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.tsx](web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.tsx)
- [web/src/pages/RepositoriesListing/FeatureMap/FeatureMap.tsx](web/src/pages/RepositoriesListing/FeatureMap/FeatureMap.tsx)
- [web/src/pages/RepositoriesListing/FeatureMap/featureRoadmap.json](web/src/pages/RepositoriesListing/FeatureMap/featureRoadmap.json)
- [web/src/pages/RepositoriesListing/RepositoriesListing.module.scss](web/src/pages/RepositoriesListing/RepositoriesListing.module.scss)
- [web/src/pages/RepositoriesListing/RepositoriesListing.module.scss.d.ts](web/src/pages/RepositoriesListing/RepositoriesListing.module.scss.d.ts)
- [web/src/pages/RepositoriesListing/RepositoriesListing.tsx](web/src/pages/RepositoriesListing/RepositoriesListing.tsx)
- [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx](web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx)
- [web/src/pages/RepositoryCommits/RepositoryCommits.tsx](web/src/pages/RepositoryCommits/RepositoryCommits.tsx)
- [web/src/pages/RepositoryTags/RepositoryTagsContent/RepositoryTagsContent.tsx](web/src/pages/RepositoryTags/RepositoryTagsContent/RepositoryTagsContent.tsx)
- [web/src/pages/RepositoryTags/RepositoryTagsContentHeader/RepositoryTagsContentHeader.tsx](web/src/pages/RepositoryTags/RepositoryTagsContentHeader/RepositoryTagsContentHeader.tsx)
- [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx](web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx)
- [web/src/pages/WebhookNew/WehookForm.tsx](web/src/pages/WebhookNew/WehookForm.tsx)
- [web/src/pages/Webhooks/Webhooks.module.scss](web/src/pages/Webhooks/Webhooks.module.scss)
- [web/src/pages/Webhooks/Webhooks.module.scss.d.ts](web/src/pages/Webhooks/Webhooks.module.scss.d.ts)
- [web/src/pages/Webhooks/Webhooks.tsx](web/src/pages/Webhooks/Webhooks.tsx)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss.d.ts](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss.d.ts)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.tsx](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.tsx)

</details>



The Repository Management system in Gitness provides the core infrastructure for organizing, creating, and browsing Git repositories. It handles the hierarchical organization of repositories within spaces, manages metadata, and provides the primary interface for repository lifecycles.

## Sub-pages
- [Repository Data Model and Storage](#3.1) — Document the repository data model, storage layer, and database schema for repositories and related entities. Cover `types/repo.go`, `RepoStore`, space hierarchy, soft deletion, fork tracking, and the Git interface abstraction.
- [Repository Listing and Creation UI](#3.2) — Explain the repository listing page, including filtering, sorting, import progress tracking, and SSE updates. Cover `RepositoriesListing`, `NewRepoModalButton`, `SpaceSelector`, and the home/sign-in pages.
- [Repository Content Browsing](#3.3) — Detail the folder content view, file browsing, lazy loading of commit details, and Git blame functionality. Cover `FolderContent`, `FileContent`, `SourceCodeViewer`, `CommitsView`, `ContentHeader`, and the file editor.
- [Branch, Tag, and Commit Management](#3.4) — Document branch and tag management UI, divergence calculation, and commit history viewing. Cover `BranchesContent`, `TagsContent`, `RepositoryCommits`, `BranchTagSelect`, and the backend branch/tag/commit controllers.
- [Repository Import System](#3.5) — Explain the repository import functionality for pulling repositories from external SCM providers (GitHub, GitLab, etc.). Cover the importer service, provider types, linked repositories, fork sync, and the multi-repo bulk import pipeline.

## System Overview

The system is architected around a layered pattern where the frontend interacts with RESTful controllers, which in turn utilize specialized stores for database persistence and a Git abstraction layer for disk-level Git operations.

### High-Level Architecture
```mermaid
graph TB
    subgraph "Frontend Layer"
        RL["RepositoriesListing.tsx"]
        NRB["NewRepoModalButton.tsx"] 
        UGRM["useGetRepositoryMetadata"]
    end
    
    subgraph "Backend API Layer"
        RC["repo.Controller"]
        RH["repo.Handler"]
        RI["repo.Import"]
    end
    
    subgraph "Persistence Layer"
        RS["RepoStore (SQL)"]
        GI["git.Interface (Git Engine)"]
    end
    
    subgraph "Data Entities"
        T_REPO["types.Repository"]
        T_CORE["types.RepositoryCore"]
    end
    
    RL --> RH
    NRB --> RH
    RH --> RC
    RI --> RC
    RC --> RS
    RC --> GI
    RS --> T_REPO
    T_REPO --> T_CORE
```
Sources: [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:148-165](), [app/store/database/repo.go:57-62](), [types/repo.go:42-85](), [app/api/controller/repo/create.go:72-107]()

## Repository Data Model

Repositories are represented by the `Repository` struct, which includes metadata such as identifiers, paths, descriptions, and statistics (fork counts, pull request counts). A lighter `RepositoryCore` struct is used for operations requiring only basic identity and path information.

Key attributes of a repository include:
- **Hierarchy**: Linked to a parent space via `ParentID` [types/repo.go:46]().
- **Git Identity**: Tracks the internal `GitUID` and `DefaultBranch` [types/repo.go:64-65]().
- **State Management**: Supports soft deletion via the `Deleted` timestamp and lifecycle states via `enum.RepoState` [types/repo.go:55,75]().
- **Stats**: Aggregates counts for forks and pull requests (open, merged, closed) [types/repo.go:69-73]().

For details on the database schema and storage implementation, see [Repository Data Model and Storage](#3.1).

Sources: [types/repo.go:25-35](), [types/repo.go:42-85](), [app/store/database/repo.go:64-102]()

## Repository Listing and Discovery

The primary entry point for users is the `RepositoriesListing` component. It provides a searchable, sortable table of repositories within the current space context.

- **Real-time Updates**: Uses `useSpaceSSE` to listen for `repository_import_completed` events to update the UI without manual refreshes [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:187-193]().
- **Search & Sort**: Supports server-side filtering and sorting by name, creation date, or last push [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:95-101]().
- **Contextual Scope**: Can display repositories recursively from sub-spaces using the `recursive` query parameter [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:154-164]().

For details on the listing UI and filtering logic, see [Repository Listing and Creation UI](#3.2).

Sources: [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:103-165](), [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:187-193](), [app/api/request/common.go:32-33]()

## Repository Creation and Import

Gitness supports creating empty repositories, initializing with templates, or importing from external providers.

- **Creation Logic**: The `repo.Controller.Create` method handles repository initialization, including Git repository creation and database persistence within a transaction [app/api/controller/repo/create.go:72-153]().
- **Import System**: The `Import` method triggers the `importer.Run` service, which handles the asynchronous migration of code and pipelines from providers like GitHub or GitLab [app/api/controller/repo/import.go:48-102]().
- **Bulk Import**: The `ImportRepositories` method in the space controller allows for importing multiple repositories into a single space in one operation [app/api/controller/space/import_repositories.go:48-135]().

For details on the import pipeline and provider adapters, see [Repository Import System](#3.5).

Sources: [app/api/controller/repo/create.go:72-153](), [app/api/controller/repo/import.go:48-102](), [app/api/controller/space/import_repositories.go:48-135]()

## Reference and Webhook Management

Repositories allow for management of Git references and external integrations via webhooks.

- **Branch and Tag Management**: Dedicated UI components like `TagsContent` provide interfaces for viewing, searching, and deleting Git references [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx:47-80]().
- **Webhooks**: The `Webhooks` component allows users to configure HTTP callbacks for repository events such as pushes or pull request updates [web/src/pages/Webhooks/Webhooks.tsx:65-94]().
- **Pull Request Discovery**: The `PullRequests` page lists all PRs for a repository, supporting filtering by state (Open, Merged, Closed) and author [web/src/pages/PullRequests/PullRequests.tsx:77-157]().

For details on branch and tag operations, see [Branch, Tag, and Commit Management](#3.4). For webhook configuration, see [Webhook Management](#7.1).

Sources: [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx:47-80](), [web/src/pages/Webhooks/Webhooks.tsx:65-94](), [web/src/pages/PullRequests/PullRequests.tsx:77-157]()

---

