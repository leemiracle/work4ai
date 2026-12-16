<!-- source: DeepWiki mcp.deepwiki.com · repo harness/harness · page 14 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/gitspace/action.go](app/api/controller/gitspace/action.go)
- [app/api/controller/gitspace/controller.go](app/api/controller/gitspace/controller.go)
- [app/api/controller/gitspace/create.go](app/api/controller/gitspace/create.go)
- [app/api/controller/gitspace/delete.go](app/api/controller/gitspace/delete.go)
- [app/api/controller/gitspace/find.go](app/api/controller/gitspace/find.go)
- [app/api/controller/gitspace/wire.go](app/api/controller/gitspace/wire.go)
- [app/api/controller/infraprovider/controller.go](app/api/controller/infraprovider/controller.go)
- [app/api/controller/infraprovider/wire.go](app/api/controller/infraprovider/wire.go)
- [app/api/controller/pullreq/merge.go](app/api/controller/pullreq/merge.go)
- [app/api/controller/pullreq/pr_create.go](app/api/controller/pullreq/pr_create.go)
- [app/api/controller/pullreq/pr_state.go](app/api/controller/pullreq/pr_state.go)
- [app/api/controller/pullreq/pr_update.go](app/api/controller/pullreq/pr_update.go)
- [app/api/controller/repo/controller.go](app/api/controller/repo/controller.go)
- [app/api/controller/repo/wire.go](app/api/controller/repo/wire.go)
- [app/api/controller/space/controller.go](app/api/controller/space/controller.go)
- [app/api/controller/space/list_gitspaces.go](app/api/controller/space/list_gitspaces.go)
- [app/api/controller/space/wire.go](app/api/controller/space/wire.go)
- [app/api/openapi/pullreq.go](app/api/openapi/pullreq.go)
- [app/api/openapi/space.go](app/api/openapi/space.go)
- [app/api/request/pullreq.go](app/api/request/pullreq.go)
- [app/router/api.go](app/router/api.go)
- [app/services/gitspace/find.go](app/services/gitspace/find.go)
- [app/services/gitspace/gitspace.go](app/services/gitspace/gitspace.go)
- [app/services/gitspacedeleteevent/handler.go](app/services/gitspacedeleteevent/handler.go)
- [app/services/gitspaceinfraevent/handler.go](app/services/gitspaceinfraevent/handler.go)
- [app/services/importer/wire.go](app/services/importer/wire.go)
- [app/services/infraprovider/find.go](app/services/infraprovider/find.go)
- [app/services/infraprovider/infraprovider.go](app/services/infraprovider/infraprovider.go)
- [app/services/infraprovider/list.go](app/services/infraprovider/list.go)
- [app/services/pullreq/handlers_branch.go](app/services/pullreq/handlers_branch.go)
- [app/services/pullreq/handlers_mergeable.go](app/services/pullreq/handlers_mergeable.go)
- [app/services/pullreq/service.go](app/services/pullreq/service.go)
- [app/services/wire.go](app/services/wire.go)
- [app/store/database.go](app/store/database.go)
- [app/store/database/gitspace_config.go](app/store/database/gitspace_config.go)
- [app/store/database/gitspace_instance.go](app/store/database/gitspace_instance.go)
- [app/store/database/infra_provider_config.go](app/store/database/infra_provider_config.go)
- [app/store/database/infra_provider_resource.go](app/store/database/infra_provider_resource.go)
- [app/store/database/pullreq.go](app/store/database/pullreq.go)
- [app/store/database/wire.go](app/store/database/wire.go)
- [cli/operations/server/config.go](cli/operations/server/config.go)
- [cmd/gitness/wire.go](cmd/gitness/wire.go)
- [cmd/gitness/wire_gen.go](cmd/gitness/wire_gen.go)
- [registry/app/api/controller/metadata/artifact_mapper.go](registry/app/api/controller/metadata/artifact_mapper.go)
- [registry/app/api/controller/metadata/base.go](registry/app/api/controller/metadata/base.go)
- [registry/app/api/controller/metadata/get_artifact_detail.go](registry/app/api/controller/metadata/get_artifact_detail.go)
- [registry/app/api/controller/metadata/get_artifact_files.go](registry/app/api/controller/metadata/get_artifact_files.go)
- [registry/app/api/controller/metadata/get_artifacts.go](registry/app/api/controller/metadata/get_artifacts.go)
- [registry/app/api/controller/metadata/get_artifacts_docker_details.go](registry/app/api/controller/metadata/get_artifacts_docker_details.go)
- [registry/app/api/controller/metadata/get_artifacts_helm_details.go](registry/app/api/controller/metadata/get_artifacts_helm_details.go)
- [registry/app/api/controller/metadata/get_artifacts_labels.go](registry/app/api/controller/metadata/get_artifacts_labels.go)
- [registry/app/api/controller/metadata/get_artifacts_summary.go](registry/app/api/controller/metadata/get_artifacts_summary.go)
- [registry/app/api/controller/metadata/get_artifacts_version_summary.go](registry/app/api/controller/metadata/get_artifacts_version_summary.go)
- [registry/app/api/controller/metadata/get_artifacts_versions.go](registry/app/api/controller/metadata/get_artifacts_versions.go)
- [registry/app/api/controller/metadata/get_client_setup_details.go](registry/app/api/controller/metadata/get_client_setup_details.go)
- [registry/app/api/controller/metadata/get_registries.go](registry/app/api/controller/metadata/get_registries.go)
- [registry/app/api/controller/metadata/get_registry.go](registry/app/api/controller/metadata/get_registry.go)
- [registry/app/api/controller/metadata/get_registry_artifacts.go](registry/app/api/controller/metadata/get_registry_artifacts.go)
- [registry/app/api/controller/metadata/update_artifact.go](registry/app/api/controller/metadata/update_artifact.go)
- [registry/app/api/controller/metadata/utils.go](registry/app/api/controller/metadata/utils.go)
- [registry/app/api/openapi/api.yaml](registry/app/api/openapi/api.yaml)
- [registry/app/api/openapi/contracts/artifact/services.gen.go](registry/app/api/openapi/contracts/artifact/services.gen.go)
- [registry/app/api/openapi/contracts/artifact/types.gen.go](registry/app/api/openapi/contracts/artifact/types.gen.go)
- [registry/app/store/database.go](registry/app/store/database.go)
- [registry/app/store/database/artifact.go](registry/app/store/database/artifact.go)
- [registry/app/store/database/registry.go](registry/app/store/database/registry.go)
- [registry/app/store/database/tag.go](registry/app/store/database/tag.go)
- [registry/app/store/database/upstream_proxy.go](registry/app/store/database/upstream_proxy.go)
- [registry/types/artifact.go](registry/types/artifact.go)
- [registry/types/tag.go](registry/types/tag.go)
- [registry/types/upstream_proxy_config.go](registry/types/upstream_proxy_config.go)
- [store/database/config.go](store/database/config.go)
- [store/database/pool/pool.go](store/database/pool/pool.go)
- [types/config.go](types/config.go)
- [types/enum/gitspace_state_type.go](types/enum/gitspace_state_type.go)
- [types/enum/pullreq.go](types/enum/pullreq.go)
- [types/gitspace.go](types/gitspace.go)
- [types/infra_provider.go](types/infra_provider.go)
- [types/pullreq.go](types/pullreq.go)
- [types/pullreq_activity_payload.go](types/pullreq_activity_payload.go)
- [web/package.json](web/package.json)
- [web/src/ar/MFEAppTypes.ts](web/src/ar/MFEAppTypes.ts)
- [web/src/ar/common/types.ts](web/src/ar/common/types.ts)
- [web/src/ar/components/Badge/ScanBadge.tsx](web/src/ar/components/Badge/ScanBadge.tsx)
- [web/src/ar/components/Badge/ScanCategoryBadge.tsx](web/src/ar/components/Badge/ScanCategoryBadge.tsx)
- [web/src/ar/hooks/useGetRepositoryTypes.ts](web/src/ar/hooks/useGetRepositoryTypes.ts)
- [web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts](web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts)
- [web/src/ar/pages/repository-details/RepositoryFactory.tsx](web/src/ar/pages/repository-details/RepositoryFactory.tsx)
- [web/src/ar/pages/upstream-proxy-details/components/AuthenticationFormInput/constants.tsx](web/src/ar/pages/upstream-proxy-details/components/AuthenticationFormInput/constants.tsx)
- [web/src/ar/pages/upstream-proxy-details/components/RepositoryUrlInput/constants.ts](web/src/ar/pages/upstream-proxy-details/components/RepositoryUrlInput/constants.ts)
- [web/src/ar/pages/upstream-proxy-details/strings/strings.en.yaml](web/src/ar/pages/upstream-proxy-details/strings/strings.en.yaml)
- [web/src/ar/pages/upstream-proxy-details/types.ts](web/src/ar/pages/upstream-proxy-details/types.ts)
- [web/src/ar/pages/version-details/VersionFactory.tsx](web/src/ar/pages/version-details/VersionFactory.tsx)
- [web/src/ar/pages/version-details/components/VersionActions/ReEvaluateMenuItem.tsx](web/src/ar/pages/version-details/components/VersionActions/ReEvaluateMenuItem.tsx)
- [web/src/ar/pages/version-details/strings/strings.en.yaml](web/src/ar/pages/version-details/strings/strings.en.yaml)
- [web/src/ar/pages/violations-list/ViolationsListPage.tsx](web/src/ar/pages/violations-list/ViolationsListPage.tsx)
- [web/src/ar/pages/violations-list/__tests__/mockData.ts](web/src/ar/pages/violations-list/__tests__/mockData.ts)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss](web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss.d.ts](web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss.d.ts)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx](web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/BasicInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/BasicInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/EvaluationInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/EvaluationInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/FixInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/FixInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/InformationMetrics.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/InformationMetrics.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetails.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetails.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss.d.ts](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss.d.ts)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationFailureDetails.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationFailureDetails.tsx)
- [web/src/ar/pages/violations-list/hooks/useViolationDetailsModal/useViolationDetailsModal.tsx](web/src/ar/pages/violations-list/hooks/useViolationDetailsModal/useViolationDetailsModal.tsx)
- [web/src/ar/pages/violations-list/strings/strings.en.yaml](web/src/ar/pages/violations-list/strings/strings.en.yaml)
- [web/src/ar/pages/violations-list/utils.ts](web/src/ar/pages/violations-list/utils.ts)
- [web/src/ar/strings/strings.en.yaml](web/src/ar/strings/strings.en.yaml)
- [web/src/ar/strings/types.ts](web/src/ar/strings/types.ts)
- [web/yarn.lock](web/yarn.lock)

</details>



This page provides a comprehensive reference for codebase-specific terminology, domain concepts, and technical jargon used throughout the Gitness platform. It maps high-level system concepts to their specific implementations in the Go backend and React frontend.

## Core System Concepts

### Space
A **Space** is the primary organizational unit in Gitness, acting as a container for repositories, pipelines, secrets, and other resources. Spaces are hierarchical, meaning a space can contain multiple sub-spaces.
*   **Backend Implementation:** `types.Space` [app/store/database.go:175-188]() defines the data structure and `SpaceStore` handles persistence.
*   **Path Resolution:** Spaces use a hierarchical path system managed by the `SpacePathStore` [app/store/database.go:157-172]().

### Principal
A **Principal** is any entity that can be authenticated and authorized within the system. There are three main types: `User`, `ServiceAccount`, and `Service`.
*   **Code Reference:** Managed via the `PrincipalStore` [app/store/database.go:30-140]().
*   **Information View:** `PrincipalInfoView` [app/store/database.go:144-147]() provides a simplified view for fetching principal details like display names and emails.

### Repository (Repo)
A **Repository** represents a Git repository hosted on the platform. It belongs to a Space and contains the actual Git data plus platform-specific metadata.
*   **Backend Implementation:** Managed via `RepoStore` [app/store/database.go:210-230]().
*   **Git Abstraction:** All Git-level operations are abstracted through the `git.Interface` [app/router/api.go:122-122]().

---

## Pull Request Terminology

### Merge Check Status
The status of a Pull Request regarding its ability to be merged into the target branch without conflicts.
*   **Values:** `Unchecked`, `Mergeable`, `Conflict`.
*   **Code Reference:** `enum.MergeCheckStatus` [types/pullreq.go:65-68]().
*   **Logic:** Updated via `UpdateMergeOutcome` [types/pullreq.go:83-104]().

### Dry Run (Merge)
A process that simulates a merge to check for conflicts and rule violations without actually modifying the Git references.
*   **Implementation:** The `Merge` function in the controller accepts a `DryRun` flag in `MergeInput` [app/api/controller/pullreq/merge.go:46-57]().

### Pull Request Activity
Events that occur within a PR's lifecycle, such as comments, status changes, or code reviews.
*   **Data Model:** `PullReq` [types/pullreq.go:25-81]() tracks an `ActivitySeq` [types/pullreq.go:54-54]() to maintain chronological order.

---

## Gitspace & Infrastructure Concepts

### Gitspace
A cloud-based development environment (CDE) that provides a pre-configured IDE and runtime for a repository.
*   **GitspaceConfig:** The definition of the environment (image, IDE, resource requirements) [app/store/database/gitspace_config.go]().
*   **GitspaceInstance:** The actual running instance of a config [app/store/database/gitspace_instance.go]().

### Infrastructure Provider
A service that provisions the underlying resources (like Docker containers or VMs) for a Gitspace.
*   **Resource Management:** Handled by `InfraProviderResourceView` [app/store/database.go:149-154]().

---

## Artifact Registry Terminology

### Registry Repository
A container for artifacts (packages) of a specific type (e.g., Docker, Maven, NPM).
*   **Backend Implementation:** `RegistryRepository` [registry/app/store/database.go:200-210]() (referenced via store interfaces).
*   **Package Types:** Defined in `artifact.PackageType` [registry/app/api/controller/metadata/get_client_setup_details.go:108-128]().

### Manifest & Blob
Low-level storage entities for OCI-compliant and generic artifacts.
*   **Manifest:** Describes the artifact content and layers [registry/app/store/database.go:77-151]().
*   **Blob:** The actual binary data content-addressed by digest [registry/app/store/database.go:36-53]().

---

## Technical Mapping Diagrams

### Entity Relationship: Natural Language to Code Space
The following diagram illustrates how conceptual entities in the user's mind map to specific Go types and Store interfaces in the backend.

**Diagram: System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConcept["'A User'"]
        RepoConcept["'A Repository'"]
        PRConcept["'A Pull Request'"]
        SpaceConcept["'A Project/Folder'"]
        ArtifactConcept["'A Package/Image'"]
    end

    subgraph "Code Entity Space (Go Types & Stores)"
        UserType["types.User"]
        PrincipalStore["store.PrincipalStore"]
        
        RepoType["types.Repository"]
        RepoStore["store.RepoStore"]
        
        PRType["types.PullReq"]
        PRStore["store.PullReqStore"]
        
        SpaceType["types.Space"]
        SpaceStore["store.SpaceStore"]

        ManifestType["types.Manifest"]
        ManifestRepo["store.ManifestRepository"]
    end

    UserConcept --> UserType
    UserType -.-> PrincipalStore
    
    RepoConcept --> RepoType
    RepoType -.-> RepoStore
    
    PRConcept --> PRType
    PRType -.-> PRStore
    
    SpaceConcept --> SpaceType
    SpaceType -.-> SpaceStore

    ArtifactConcept --> ManifestType
    ManifestType -.-> ManifestRepo

    PRType -- "target_repo_id" --> RepoType
    RepoType -- "parent_id" --> SpaceType
```
**Sources:** [app/store/database.go:30-230](), [types/pullreq.go:25-81](), [registry/app/store/database.go:77-151]()

### Workflow Mapping: Pull Request Merge Logic
This diagram bridges the UI action of "Merging" to the underlying controller and service logic.

**Diagram: PR Merge Workflow Mapping**
```mermaid
sequenceDiagram
    participant UI as "Web Frontend"
    participant Ctrl as "pullreq.Controller.Merge"
    participant Locker as "locker.Locker"
    participant Store as "pullreq.PullReqStore"
    participant Git as "git.Interface"

    Note over UI: User triggers Merge action
    UI->>Ctrl: POST /v1/repos/{repo}/pullreq/{num}/merge
    
    Ctrl->>Ctrl: sanitize() [merge.go:59]
    Ctrl->>Locker: LockPR(repoID, prNum) [merge.go:160]
    
    Ctrl->>Store: FindByNumber(repoID, prNum) [merge.go:172]
    
    alt is DryRun
        Note over Ctrl: Perform validation only
    else is Actual Merge
        Ctrl->>Git: Merge(...) [merge.go:206]
    end
    
    Ctrl-->>UI: Return types.MergeResponse
```
**Sources:** [app/api/controller/pullreq/merge.go:46-210](), [app/store/database.go:191-207]()

---

## Glossary Table

| Term | Definition | Key Code Pointers |
| :--- | :--- | :--- |
| **Bypass** | Overriding branch protection rules during a merge or push. | `BypassRules` in `MergeInput` [app/api/controller/pullreq/merge.go:53-53]() |
| **Wire** | The compile-time dependency injection tool used to initialize the system. | `cmd/gitness/wire.go` [cmd/gitness/wire.go:1-20](), `wire_gen.go` [cmd/gitness/wire_gen.go:1-100]() |
| **MFE** | Micro-Frontend architecture used for Artifact Registry. | `MFEAppTypes.ts` [web/src/ar/MFEAppTypes.ts]() |
| **SHA** | A hexadecimal string representing a Git commit or object. | `sha.SHA` type in `PullReqFilter` [types/pullreq.go:169-169]() |
| **Client Setup** | Commands generated for developers to configure local tools (Docker, Maven, etc.) to talk to Gitness. | `GenerateClientSetupDetails` [registry/app/api/controller/metadata/get_client_setup_details.go:99-142]() |
| **Upstream Proxy** | A registry configuration that proxies and caches requests to external registries. | `useGetUpstreamRepositoryPackageTypes` [web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts]() |
| **Diff Stats** | Summary of changes in a PR (additions, deletions, files changed). | `types.DiffStats` [types/pullreq.go:137-142]() |
| **Instance ID** | Unique identifier for a Gitness installation, usually the hostname. | `InstanceID` in `Config` [types/config.go:31-33]() |

**Sources:** [app/api/controller/pullreq/merge.go:46-90](), [types/pullreq.go:128-176](), [registry/app/api/controller/metadata/get_client_setup_details.go:1-150](), [cmd/gitness/wire_gen.go:1-150]()