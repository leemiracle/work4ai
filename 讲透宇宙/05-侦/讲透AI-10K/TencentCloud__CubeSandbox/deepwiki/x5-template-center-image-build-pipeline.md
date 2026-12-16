<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/CubeSandbox · extra page Template Center & Image Build Pipeline · fetched 2026-11-19 -->

# Template Center & Image Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeMaster/cmd/cubemastercli/commands/cubebox/template_watch.go](CubeMaster/cmd/cubemastercli/commands/cubebox/template_watch.go)
- [CubeMaster/pkg/base/db/models/snapshot_runtime_ref.go](CubeMaster/pkg/base/db/models/snapshot_runtime_ref.go)
- [CubeMaster/pkg/base/db/models/template_image.go](CubeMaster/pkg/base/db/models/template_image.go)
- [CubeMaster/pkg/localcache/template_locality.go](CubeMaster/pkg/localcache/template_locality.go)
- [CubeMaster/pkg/service/httpservice/cube/cube.go](CubeMaster/pkg/service/httpservice/cube/cube.go)
- [CubeMaster/pkg/service/httpservice/cube/routes.go](CubeMaster/pkg/service/httpservice/cube/routes.go)
- [CubeMaster/pkg/service/httpservice/cube/routes_test.go](CubeMaster/pkg/service/httpservice/cube/routes_test.go)
- [CubeMaster/pkg/service/httpservice/cube/snapshot.go](CubeMaster/pkg/service/httpservice/cube/snapshot.go)
- [CubeMaster/pkg/service/httpservice/cube/template.go](CubeMaster/pkg/service/httpservice/cube/template.go)
- [CubeMaster/pkg/service/httpservice/cube/template_commit.go](CubeMaster/pkg/service/httpservice/cube/template_commit.go)
- [CubeMaster/pkg/service/httpservice/cube/template_commit_test.go](CubeMaster/pkg/service/httpservice/cube/template_commit_test.go)
- [CubeMaster/pkg/service/httpservice/cube/template_from_image.go](CubeMaster/pkg/service/httpservice/cube/template_from_image.go)
- [CubeMaster/pkg/service/httpservice/cube/template_from_image_baseurl_test.go](CubeMaster/pkg/service/httpservice/cube/template_from_image_baseurl_test.go)
- [CubeMaster/pkg/service/httpservice/cube/template_test.go](CubeMaster/pkg/service/httpservice/cube/template_test.go)
- [CubeMaster/pkg/templatecenter/artifact_build.go](CubeMaster/pkg/templatecenter/artifact_build.go)
- [CubeMaster/pkg/templatecenter/artifact_cleanup.go](CubeMaster/pkg/templatecenter/artifact_cleanup.go)
- [CubeMaster/pkg/templatecenter/cache.go](CubeMaster/pkg/templatecenter/cache.go)
- [CubeMaster/pkg/templatecenter/cache_query_test.go](CubeMaster/pkg/templatecenter/cache_query_test.go)
- [CubeMaster/pkg/templatecenter/distribution.go](CubeMaster/pkg/templatecenter/distribution.go)
- [CubeMaster/pkg/templatecenter/fingerprint.go](CubeMaster/pkg/templatecenter/fingerprint.go)
- [CubeMaster/pkg/templatecenter/image_job_runner.go](CubeMaster/pkg/templatecenter/image_job_runner.go)
- [CubeMaster/pkg/templatecenter/job_constants.go](CubeMaster/pkg/templatecenter/job_constants.go)
- [CubeMaster/pkg/templatecenter/job_repo.go](CubeMaster/pkg/templatecenter/job_repo.go)
- [CubeMaster/pkg/templatecenter/redo.go](CubeMaster/pkg/templatecenter/redo.go)
- [CubeMaster/pkg/templatecenter/request_validation.go](CubeMaster/pkg/templatecenter/request_validation.go)
- [CubeMaster/pkg/templatecenter/snapshot_runtime_ref.go](CubeMaster/pkg/templatecenter/snapshot_runtime_ref.go)
- [CubeMaster/pkg/templatecenter/snapshot_runtime_ref_test.go](CubeMaster/pkg/templatecenter/snapshot_runtime_ref_test.go)
- [CubeMaster/pkg/templatecenter/store.go](CubeMaster/pkg/templatecenter/store.go)
- [CubeMaster/pkg/templatecenter/store_alias_docker_test.go](CubeMaster/pkg/templatecenter/store_alias_docker_test.go)
- [CubeMaster/pkg/templatecenter/store_test.go](CubeMaster/pkg/templatecenter/store_test.go)
- [CubeMaster/pkg/templatecenter/template_commit.go](CubeMaster/pkg/templatecenter/template_commit.go)
- [CubeMaster/pkg/templatecenter/template_commit_test.go](CubeMaster/pkg/templatecenter/template_commit_test.go)
- [CubeMaster/pkg/templatecenter/template_image.go](CubeMaster/pkg/templatecenter/template_image.go)
- [CubeMaster/pkg/templatecenter/template_image_test.go](CubeMaster/pkg/templatecenter/template_image_test.go)
- [CubeMaster/pkg/templatecenter/template_request.go](CubeMaster/pkg/templatecenter/template_request.go)
- [Cubelet/services/cubebox/check.go](Cubelet/services/cubebox/check.go)
- [Cubelet/services/cubebox/check_test.go](Cubelet/services/cubebox/check_test.go)
- [docs/guide/troubleshooting/templates.md](docs/guide/troubleshooting/templates.md)
- [docs/zh/guide/troubleshooting/templates.md](docs/zh/guide/troubleshooting/templates.md)

</details>



This section provides an in-depth technical overview of the **Template Center** implementation in CubeMaster and the standalone CubeTemplateCenter service. It covers the comprehensive template lifecycle management from template definitions, aliases, image build jobs, redo logic, artifact building, distribution and garbage collection (GC), replica management, caching, and the snapshot-based template commit from running sandboxes.

---

## Purpose and Scope

The Template Center is a core CubeMaster subsystem dedicated to managing sandbox templates and their lifecycle. Templates in CubeSandbox represent reusable sandbox root filesystem images that can be rapidly instantiated for sandbox creation, enabling sub-100ms boot times. 

The Template Center package (`pkg/templatecenter`) in CubeMaster together with the standalone CubeTemplateCenter service handle:

- Definitions of templates and their versions
- Alias management for human-friendly naming and reference
- Creation and tracking of long-running asynchronous image build jobs
- Redo logic for retrying failed template builds
- Root filesystem artifact building, distribution to nodes, and GC of unused artifacts
- Management of per-node replicas, tracking their status and compatibility
- Caching of template requests and information for efficient access
- Template commit functionality to persist state snapshots from running sandboxes into new templates

This page documents the internal data flow, key functions, core domain types, and subsystem modules involved in orchestrating these complex interactions.

---

## Architecture Overview

The Template Center serves as an orchestration and control-plane layer operating atop the node-level Cubelet agents that execute sandbox sandboxes. It manages persistent state in a SQL database (via GORM models) and dispatches work via jobs that build and distribute read-only template rootfs images. It maintains replica records per node to track template readiness and issues retries or garbage collection as needed.

The CubeTemplateCenter service is a dedicated, independent service responsible for executing the actual image build pipeline asynchronously and reporting status via callbacks. CubeMaster mainly orchestrates and records build jobs on the master side.

### Core Concepts and Data Flow

```mermaid
flowchart TD
  A["CreateTemplateFromImageReq"] --> B["normalizeTemplateImageRequest"]
  B --> C["SubmitTemplateFromImageWithoutBuild"]
  C --> D["Persist template image job record (PENDING)"]
  D --> E["Dispatch build job to CubeTemplateCenter service (remote)"]
  E --> F["CubeTemplateCenter: Pull OCI image, build ext4 artifact"]
  F --> G["RootfsArtifact ready"]
  G --> H["finishTemplateImageJobAfterArtifact"]
  H --> I["Distribute artifact to Cubelet nodes"]
  I --> J["Create per-node template replicas"]
  J --> K["Update template definition with replicas"]
  K --> L["Alias claim & status aggregation"]
  L --> M["Job records updated to READY"]
```

- User submits a request to create a template from an OCI image.
- Request is normalized to defaults, validated, and assigned a generated template ID.
- A template image job record is persisted with PENDING and phase "pulling".
- The job is forwarded to CubeTemplateCenter for actual image pulling and building.
- When the artifact (ext4 rootfs) is built successfully, the job runner distributes it to nodes.
- Template replica records are created on each node.
- Template definitions are updated with the new replica information.
- The alias for the template is claimed if applicable and overall template status aggregated.
- The job record is updated as READY, completing the build lifecycle.

---

## Template Requests: Normalization and Validation

Template requests for building from images are represented by data types such as `CreateTemplateFromImageReq` and variants. The normalization function `normalizeTemplateImageRequest` enforces:

- Setting default instance type (`cubebox`) and network type (`tap`)
- Trimming and validating the input image reference format
- Rejecting unsupported backend storage settings
- Generating a new template ID prefixed with `tpl-` if omitted
- Deduplicating and sorting exposed ports
- Normalizing or dropping ivshmem flags

This prevents invalid or incomplete requests early and ensures consistent internal representation.

---

## Template Image Build Jobs

Templates are built via asynchronous image jobs tracked by `TemplateImageJob` records in the database, with important fields:

- `JobID`: unique ID for the build job
- `TemplateID`: ID of the template being built
- `RequestID`: client request trace ID
- `AttemptNo`: sequence of build attempts to allow retries
- `Status` and `Phase`: track job lifecycle (e.g., PENDING, PULLING, BUILDING_EXT4, DISTRIBUTING)
- `ArtifactID`: ID of the rootfs artifact when built
- `RequestJSON`: snapshot of the normalized request for reproducibility

Functions:

- `SubmitTemplateFromImage` persists the initial job in PENDING state but does **not** start a local build.
- The job is forwarded externally to CubeTemplateCenter to perform image pulling and building.
- After build completion, `finishTemplateImageJobAfterArtifact` handles distribution and marking replicas.

**Retry & Redo Logic**

Template image jobs support redo semantics allowing either selective retry of failed nodes or full rebuilds:

- `RedoTemplateFromImageReq` allows specifying:
  - `FailedOnly`: redo only replicas that failed to build/distribute
  - `DistributionScope`: target specific nodes by ID or IP

- The system determines a resume phase on redo (e.g. `BUILDING_EXT4`, `DISTRIBUTING`, `SNAPSHOTTING`) based on last known job phase and replica states and avoids rebuilding fully ready artifacts unless necessary.

---

## Template Definition and Replicas

A `TemplateInfo` persists the canonical specification of a template:

- Metadata like `TemplateID`, `InstanceType`, version, display name
- Status (`READY`, `FAILED`, etc.)
- List of `ReplicaStatus` entries representing the distributed copies of the template on nodes
- Extra metadata such as stored image info, origin sandbox, and build job ID

Each `ReplicaStatus` tracks a node-local copy of the template artifact with:

- Node ID and IP
- Instance type and spec string
- Current build status and phase (e.g. distributing, ready, failed)
- Artifact ID on that node
- Versioning and compatibility status for runtime dependencies

The Template Center ensures replicas are created, monitored, cleaned up, and retried if stale or missing.

---

## Artifact Build, Distribution, and Garbage Collection

The rootfs artifact produced by the build is stored typically as an ext4 image file with metadata. Key parts:

- CubeTemplateCenter constructs the artifact remotely and reports it as ready.
- Master `finishTemplateImageJobAfterArtifact` distributes the artifact to nodes within the distribution scope.
- Per-node Cubelet agents receive and locally cache these rootfs artifacts for fast sandbox boots.
- The system tracks distribution success and failure counts, failing the job if no nodes end up ready.
- When templates become obsolete or deleted, the Template Center triggers garbage collection to remove unused artifacts and associated replicas.

---

## Template Aliases Management

Templates can be assigned human-readable aliases for easy user reference. The alias system enforces:

- Aliases only allowed for canonical templates (not snapshots)
- Alias uniqueness ensured by DB unique index
- Alias set, transferred, or cleared via `SetTemplateAlias` API
- Errors handled cleanly, with clear user feedback for conflicts or invalid alias usage

The alias is stored in the template definition and used by the client REST API for lookups.

---

## Template Commit from Running Sandbox

Beyond static image builds, CubeMaster supports committing a running sandbox’s current state as a new template snapshot to preserve changes:

- The HTTP handler `/cube/sandbox/commit` handles requests to commit a sandbox snapshot.
- It normalizes the request and generates a new template ID.
- Based on sandbox ID, the system resolves host node and IP via cache or direct queries.
- Submits a template commit job by calling `SubmitTemplateCommit`.
- Commits include optional overrides to control instance/network type or annotations.
- The commit job proceeds similarly to a standard template from image build job.

This enables workflows where users iteratively develop inside sandboxes and persist baseline images as templates.

---

## Key Functions and Classes

| Function / Type                            | Role / Responsibility                                           | Location (lines)                     |
|------------------------------------------|-----------------------------------------------------------------|------------------------------------|
| `normalizeTemplateImageRequest`          | Sanitizes and normalizes incoming template create requests       | `template_image_test.go:33-160`     |
| `SubmitTemplateFromImage`                 | Persists job in DB and initiates remote build                   | `template_image.go:95-161`           |
| `finishTemplateImageJobAfterArtifact`    | Handles distribution of built artifact, replica creation, status aggregation | `image_job_runner.go:60-157`          |
| `normalizeRedoTemplateImageRequest`      | Validates and clones redo requests                              | `redo.go:22-37`                     |
| `determineRedoResumePhase`                | Computes resume phase for redo jobs                             | `redo.go:109-132`                   |
| `TemplateInfo`                           | Core template metadata, including replicas                      | `store.go:131-157`                   |
| `ReplicaStatus`                          | Per-node replica state and diagnostic information               | `store.go:104-129`                   |
| `SetTemplateAlias`                       | API to set/clear aliases on templates                           | `template.go:108-151`                |
| HTTP handler `/cube/sandbox/commit`       | Handles committing sandbox snapshots as templates               | `template_commit.go:57-166`          |

---

## Data Model Summary (Simplified)

| Entity               | Key Fields                                | Description                             |
|----------------------|-------------------------------------------|---------------------------------------|
| `TemplateImageJob`    | JobID, TemplateID, RequestID, Status, Phase, AttemptNo, ArtifactID, RequestJSON | Represents a build job lifecycle       |
| `TemplateInfo`        | TemplateID, Status, Version, Replicas, JobID, CreatedAt, Alias | Metadata for a template                |
| `ReplicaStatus`       | NodeID, Status, Phase, ArtifactID, ErrorMessage, CompatStatus | Tracks template replica on a node     |

---

## Process Flow Diagram: Template Image Build and Distribution

```mermaid
flowchart LR
  subgraph Client Side
    Req[("CreateTemplateFromImageReq")]
  end

  subgraph Master Side (CubeMaster)
    NReq["normalizeTemplateImageRequest"]
    Submit["SubmitTemplateFromImageWithoutBuild"]
    PersistJob["Persist TemplateImageJob (PENDING)"]
    UpdateJob["Update Job Status"]
    Distribute["finishTemplateImageJobAfterArtifact"]
    CreateReplicas["CreateTemplateReplicasOnNodes"]
    Finalize["Finalize Template (claim alias, update status)"]
  end

  subgraph Build Service (CubeTemplateCenter)
    Build["Pull OCI Image & Build ext4 Artifact"]
  end

  subgraph Cubelet Nodes
    ReceiveArtifact["Receive Rootfs Artifact"]
    CacheArtifact["Cache Artifact Locally"]
    ReportStatus["Report Replica Status"]
  end

  Req --> NReq --> Submit --> PersistJob --> Build 

  Build -->|Artifact Ready| Distribute
  Distribute --> CreateReplicas --> Finalize
  CreateReplicas --> ReceiveArtifact --> CacheArtifact --> ReportStatus --> UpdateJob --> Finalize
```

---

## Component Interaction: Template Commit from Sandbox Flow

```mermaid
flowchart TD
  Client["User submits commit request"]
  HTTPHandler["/cube/sandbox/commit handler"]
  ResolveHost["Resolve sandbox host node & IP"]
  SubmitCommit["templatecenter.SubmitTemplateCommit"]

  CommitJob["Template Commit Build Job"]
  BuildService["CubeTemplateCenter (build service)"]
  DistributeArtifacts["Distribute commit artifacts"]
  UpdateReplicas["Update Replica Records"]

  Client --> HTTPHandler --> ResolveHost --> SubmitCommit --> CommitJob --> BuildService --> DistributeArtifacts --> UpdateReplicas
```

---

## Caching and Performance

The Template Center utilizes caching layers (e.g., `localcache`) to track sandbox host mappings, node health, and template requests:

- Cached sandbox and node metadata reduce DB queries for lookup
- Cached image job pull progress tracks build status for clients
- Normalization caches enable stable lookup of stored template requests

These caches enable responsive API handling and smooth coordination between components.

---

## Error Handling and Edge Cases

- Errors like duplicate templates, invalid aliases, missing templates, or attempts in progress map to explicit error constants and codes (`ErrDuplicateTemplate`, `ErrTemplateAttemptInProgress`, etc.).
- Build job retry/redos respect existing attempts and phases, avoiding rebuild loops.
- Distribution failure differentiates zero expected target nodes vs all nodes failing.
- Template commit API sanitizes internal errors and auto-generates IDs to ensure consistent state.

---

## Related Troubleshooting Notes

- Custom template builds may timeout due to HTTP probe misconfigurations or nested virtualization pitfalls.
- Template image build failures often relate to insufficient disk space during OCI image unpacking.
- Network CIDR conflicts between host LAN and sandbox IP range can cause template creation timeout errors.

---

# References and Sources

- Template Image Request Normalization and Tests: `CubeMaster/pkg/templatecenter/template_image_test.go:33-202`  
- Template Image Job Submission and Normalization: `CubeMaster/pkg/templatecenter/template_image.go:95-161`  
- Redo Logic and Target Resolution: `CubeMaster/pkg/templatecenter/redo.go:22-216`  
- Template Info and Replica Data Structures: `CubeMaster/pkg/templatecenter/store.go:94-157`  
- Image Job Runner - Distribution and Replicas Creation: `CubeMaster/pkg/templatecenter/image_job_runner.go:45-157`  
- HTTP Handlers for Template Commit and Template API: `CubeMaster/pkg/service/httpservice/cube/template_commit.go:57-166`, `CubeMaster/pkg/service/httpservice/cube/template.go:23-152`  
- Template and Commit Tests for validation and expected behavior:  
  - `CubeMaster/pkg/templatecenter/template_image_test.go`  
  - `CubeMaster/pkg/service/httpservice/cube/template_commit_test.go`  
- Templates Troubleshooting Guide (English and Chinese):  
  - `docs/guide/troubleshooting/templates.md`  
  - `docs/zh/guide/troubleshooting/templates.md`  

---

This completes the technical documentation for the Template Center and Image Build Pipeline in CubeSandbox.

---

