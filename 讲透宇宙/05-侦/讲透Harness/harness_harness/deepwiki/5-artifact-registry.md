<!-- source: DeepWiki mcp.deepwiki.com · repo harness/harness · page 5 Artifact Registry · fetched 2026-11-13 -->

# Artifact Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



The Artifact Registry is a core component of the Harness platform that provides robust storage, management, and distribution capabilities for software packages. It supports a wide array of formats including Docker, Helm, Maven, NPM, Python, and others, allowing teams to manage software supply chains across different environments.

For information about CI/CD pipeline integration with artifacts, see [CI/CD Pipeline System](#4).

## Architecture Overview

The Artifact Registry follows a layered architecture with clear separation of concerns. It handles requests via a specialized metadata controller and routes them to package-specific logic or OCI-compliant handlers.

### System Components

```mermaid
flowchart TD
    subgraph ClientInterfaces["Client Interfaces"]
        WebUI["Web UI\n(AR MFE)"]
        CLI["CLI Clients\n(Docker, Helm, Maven, etc.)"]
        RESTAPI["REST API"]
    end

    subgraph APILayer["API Layer"]
        Router["router.APIRouter"]
        MetadataAPI["metadata.APIController"]
        OpenAPI["OpenAPI Contracts\n(artifact package)"]
    end

    subgraph StoreLayer["Store Interfaces"]
        RegistryRepo["RegistryRepository"]
        TagRepo["TagRepository"]
        ArtifactRepo["ArtifactRepository"]
        ManifestRepo["ManifestRepository"]
        BlobRepo["BlobRepository"]
        UpstreamRepo["UpstreamProxyConfigRepository"]
    end

    subgraph StorageLayer["Storage Layer"]
        Database[("Database\n(PostgreSQL/SQLite)")]
        CAS[("Content-Addressable Storage\n(S3/GCS/Local)")]
    end

    WebUI --> RESTAPI
    CLI --> Router
    RESTAPI --> Router
    
    Router --> MetadataAPI
    MetadataAPI --> OpenAPI
    
    MetadataAPI --> RegistryRepo
    MetadataAPI --> TagRepo
    MetadataAPI --> ArtifactRepo
    MetadataAPI --> ManifestRepo
    MetadataAPI --> BlobRepo
    MetadataAPI --> UpstreamRepo
    
    RegistryRepo --> Database
    TagRepo --> Database
    ArtifactRepo --> Database
    
    BlobRepo --> CAS
```

**Dual Storage Strategy**: The registry uses two storage paths depending on package type:
- **OCI Path**: Docker and Helm packages use `Tag → Manifest → Blob` hierarchy following OCI Distribution Spec [registry/app/store/database.go:77-151]().
- **File Path**: Maven, NPM, Python, and Generic use `Image → Artifact → Node` with hierarchical file system abstraction [registry/app/store/database/artifact.go:55-67]().

Sources:
- [registry/app/api/controller/metadata/base.go:34-70]()
- [registry/app/store/database.go:15-780]()
- [web/package.json:25-26]()

## Data Model

The data model organizes artifacts and their metadata using a relational schema for tracking versions, tags, and registry configurations.

### Core Entity Relationships

```mermaid
erDiagram
    REGISTRY ||--o{ IMAGE : contains
    IMAGE ||--o{ ARTIFACT : has_versions
    REGISTRY ||--o{ TAG : labels
    TAG }o--|| MANIFEST : points_to
    MANIFEST ||--o{ BLOB : references

    REGISTRY {
        int64 id
        string name
        string package_type
        string registry_type
    }
    IMAGE {
        int64 id
        string image_name
        int64 registry_id
    }
    ARTIFACT {
        int64 id
        string artifact_uuid
        string artifact_version
        json_RawMessage artifact_metadata
    }
    TAG {
        int64 id
        string tag_name
        int64 tag_manifest_id
    }
```

### Store Interface Mapping

The data model is accessed through repository interfaces defined in [registry/app/store/database.go]():

| Interface | Purpose | Code Entity |
|-----------|---------|-------------|
| `RegistryRepository` | Manage registry instances | `registry/app/store/database/registry.go` |
| `TagRepository` | Manage OCI tags and version aliases | [registry/app/store/database/tag.go:62-72]() |
| `ArtifactRepository` | Manage versioned artifact records | [registry/app/store/database/artifact.go:43-53]() |
| `ManifestRepository` | Manage OCI manifest layers | [registry/app/store/database.go:77-151]() |
| `BlobRepository` | Manage physical data blobs | [registry/app/store/database.go:36-53]() |

For details, see [Artifact Registry Architecture and Data Model](#5.1).

Sources:
- [registry/app/store/database.go:36-151]()
- [registry/app/store/database/artifact.go:55-67]()
- [registry/app/store/database/tag.go:75-85]()

## Package Types Support

The registry supports multiple formats defined in the `PackageType` enum [registry/app/api/openapi/contracts/artifact/types.gen.go:34-46]().

### Supported Formats and Handlers

Each package type has specific client setup generation in `APIController.GenerateClientSetupDetails` [registry/app/api/controller/metadata/get_client_setup_details.go:99-142]():

| Package Type | Client Setup Logic | Storage Strategy |
|--------------|--------------------|------------------|
| `DOCKER` | `generateDockerClientSetupDetail` | OCI |
| `MAVEN` | `generateMavenClientSetupDetail` | File-based |
| `NPM` | `generateNpmClientSetupDetail` | File-based |
| `PYTHON` | `generatePythonClientSetupDetail` | File-based |
| `HELM` | `generateHelmClientSetupDetail` | OCI |
| `GO` | `generateGoClientSetupDetail` | File-based |
| `RPM` | `generateRpmClientSetupDetail` | File-based |

For details, see [Package Type Handlers and Client Setup](#5.3).

Sources:
- [registry/app/api/controller/metadata/get_client_setup_details.go:108-130]()
- [registry/app/api/openapi/contracts/artifact/types.gen.go:34-46]()

## Storage and File Management

The registry abstracts storage through a driver system (S3, GCS, Local) and utilizes content-addressable storage (CAS) for blobs to ensure deduplication.

For details, see [Storage System and File Management](#5.2).

Sources:
- [registry/app/store/database.go:36-53]()
- [registry/app/api/controller/metadata/get_artifact_files.go:1-50]()

## Upstream Proxy Configuration

The registry can act as a proxy for external registries (e.g., DockerHub, PyPI), caching artifacts locally to improve build performance and reliability. It supports various authentication modes including `AccessKeySecretKey`, `Anonymous`, and `UserPassword` [registry/app/api/openapi/contracts/artifact/types.gen.go:20-25]().

For details, see [Upstream Proxy Configuration](#5.5).

Sources:
- [registry/app/api/openapi/contracts/artifact/types.gen.go:101-113]()
- [registry/app/api/controller/metadata/utils.go:180-203]()

## Security and Scanning

The registry includes a Dependency Firewall and security scanning system to track vulnerabilities and enforce organizational policies.

- **Security Violations**: Tracks vulnerabilities found during scans.
- **Exemptions**: Manages CRUD for security policy exemptions [web/src/ar/strings/types.ts:85-115]().
- **Scan Status**: Surfaces vulnerability data via the `ScanBadge` component [web/src/ar/components/Badge/ScanBadge.tsx:1-40]().

For details, see [Security Scanning and Dependency Firewall](#5.6).

Sources:
- [web/src/ar/components/Badge/ScanBadge.tsx:1-40]()
- [web/src/ar/pages/violations-list/ViolationsListPage.tsx:1-50]()

## Artifact Registry UI

The UI is implemented as a Micro Frontend (MFE) using React and Webpack Module Federation [web/package.json:26](). It utilizes factory patterns to handle different package types dynamically.

- **Factories**: Uses `RepositoryFactory` and `VersionFactory` to render package-specific metadata and instructions [web/src/ar/pages/repository-details/RepositoryFactory.tsx:1-30]().
- **Routes**: Defines registry-specific navigation and pages in the AR MFE [web/src/ar/MFEAppTypes.ts:1-100]().

For details, see [Artifact Registry UI and Micro-Frontend](#5.4).

Sources:
- [web/src/ar/MFEAppTypes.ts:1-100]()
- [web/src/ar/pages/version-details/VersionFactory.tsx:1-30]()

---

