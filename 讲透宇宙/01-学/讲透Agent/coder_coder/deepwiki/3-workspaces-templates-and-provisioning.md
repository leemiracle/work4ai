<!-- source: DeepWiki mcp.deepwiki.com · repo coder/coder · page 3 Workspaces, Templates and Provisioning · fetched 2026-11-13 -->

# Workspaces, Templates and Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/autobuild/lifecycle_executor.go](coderd/autobuild/lifecycle_executor.go)
- [coderd/autobuild/lifecycle_executor_test.go](coderd/autobuild/lifecycle_executor_test.go)
- [coderd/coderdtest/coderdtest.go](coderd/coderdtest/coderdtest.go)
- [coderd/database/queries/provisionerjobs.sql](coderd/database/queries/provisionerjobs.sql)
- [coderd/database/queries/workspaces.sql](coderd/database/queries/workspaces.sql)
- [coderd/provisionerjobs.go](coderd/provisionerjobs.go)
- [coderd/provisionerjobs_test.go](coderd/provisionerjobs_test.go)
- [coderd/workspacebuilds.go](coderd/workspacebuilds.go)
- [coderd/workspacebuilds_test.go](coderd/workspacebuilds_test.go)
- [coderd/workspaces.go](coderd/workspaces.go)
- [coderd/workspaces_test.go](coderd/workspaces_test.go)
- [codersdk/provisionerdaemons.go](codersdk/provisionerdaemons.go)
- [codersdk/workspacebuilds.go](codersdk/workspacebuilds.go)
- [codersdk/workspaces.go](codersdk/workspaces.go)
- [docs/reference/api/builds.md](docs/reference/api/builds.md)
- [docs/reference/api/organizations.md](docs/reference/api/organizations.md)
- [docs/reference/api/templates.md](docs/reference/api/templates.md)
- [docs/reference/api/workspaces.md](docs/reference/api/workspaces.md)
- [enterprise/coderd/workspaces_test.go](enterprise/coderd/workspaces_test.go)

</details>





## Purpose and scope

This page summarizes how workspace and template concepts relate to build records, provisioning jobs, and scheduled lifecycle actions. It is an overview; implementation details are covered in the child pages linked below. The SDK models a workspace as a template deployment, and the API exposes workspace metadata and build records through separate handlers. [codersdk/workspaces.go:30-32]() [coderd/workspaces.go:63-73]() [coderd/workspacebuilds.go:43-56]()

Sources: [codersdk/workspaces.go:30-32](), [coderd/workspaces.go:63-73](), [coderd/workspacebuilds.go:43-56]()

---

## Workspace Lifecycle Overview

A workspace is associated with an owner, organization, and template; its SDK representation includes the latest build, health, scheduling fields, and whether it is a prebuild. [codersdk/workspaces.go:30-82]() Workspace builds record a transition such as `start`, `stop`, or `delete`; the workspace-build API returns build data together with related job and template-version information. [codersdk/workspaces.go:120-127]() [coderd/workspacebuilds.go:51-107]()

The control plane provides handlers for workspace metadata and build records. The workspace list query joins workspace data to the latest build and uses build status and transition to derive workspace status filters. [coderd/workspaces.go:63-73]() [coderd/workspaces.go:171-195]() [coderd/database/queries/workspaces.sql:100-121]() [coderd/database/queries/workspaces.sql:167-212]()

**Diagram: Workspace lifecycle concepts mapped to code entities**

```mermaid
graph LR
  Workspace["Workspace"]
  SDKModel["codersdk.Workspace"]
  WorkspaceAPI["API.workspace (GET /api/v2/workspaces/{workspace})"]
  Build["Workspace build"]
  BuildModel["codersdk.WorkspaceBuild"]
  BuildAPI["API.workspaceBuild (GET /api/v2/workspacebuilds/{workspacebuild})"]
  Query["GetWorkspaces (coderd/database/queries/workspaces.sql)"]
  Transition["start / stop / delete"]

  Workspace --> SDKModel
  Workspace --> WorkspaceAPI
  Workspace --> Build
  Build --> BuildModel
  Build --> BuildAPI
  Build --> Transition
  Query --> Workspace
```

The diagram connects user-facing workspace and build concepts to SDK models, API handlers, and the `GetWorkspaces` database query. [codersdk/workspaces.go:30-32]() [codersdk/workspaces.go:120-127]() [coderd/workspaces.go:63-73]() [coderd/workspacebuilds.go:43-56]() [coderd/database/queries/workspaces.sql:100-121]()

Sources: [codersdk/workspaces.go:30-32](), [codersdk/workspaces.go:120-127](), [coderd/workspaces.go:63-73](), [coderd/workspaces.go:171-195](), [coderd/workspacebuilds.go:43-56](), [coderd/database/queries/workspaces.sql:100-121](), [coderd/database/queries/workspaces.sql:167-212]()

For details, see [Workspace & Build APIs](#3.1).

---

## Templates and Template Versions

Workspace creation uses a template or a specific template version, but not both; when the request specifies a template ID, the active template version is used. [docs/reference/api/workspaces.md:22-26]() The workspace SDK model carries template identity and active-version information, while build records are associated with a template version. [codersdk/workspaces.go:42-50]() [coderd/workspacebuilds.go:65-80]()

The template API reference describes organization-scoped template listing and fields such as active version, provisioning type, and scheduling settings. [docs/reference/api/templates.md:8-24]() For details on template APIs, versions, composition, and examples, see [Templates and Template Builder](#3.2).

**Diagram: Template selection and workspace build entities**

```mermaid
graph LR
  Template["Template"]
  TemplateAPI["GET /api/v2/organizations/{organization}/templates"]
  Version["Template version"]
  CreateRequest["codersdk.CreateWorkspaceRequest"]
  Workspace["codersdk.Workspace"]
  Build["Workspace build"]
  Job["Provisioner job"]

  TemplateAPI --> Template
  Template --> Version
  CreateRequest -->|"template_id or template_version_id"| Version
  Version --> Build
  Build --> Job
  Workspace --> Build
```

This diagram maps template selection to the request and build entities documented by the API and represented in the workspace-build handler. [docs/reference/api/templates.md:8-24]() [docs/reference/api/workspaces.md:22-26]() [coderd/workspacebuilds.go:65-80]()

Sources: [docs/reference/api/workspaces.md:22-26](), [codersdk/workspaces.go:42-50](), [coderd/workspacebuilds.go:65-80](), [docs/reference/api/templates.md:8-24]()

---

## Provisioner Subsystem Overview

Workspace builds are linked to provisioner jobs: the workspace-build API loads job and template-version data when preparing a build response. [coderd/workspacebuilds.go:65-80]() The API’s workspace and build packages import `provisionerjobs` and `provisionerdserver`, reflecting the control plane’s connection to job storage and provisioner dispatch. [coderd/workspaces.go:23-46]() [coderd/workspacebuilds.go:23-38]()

The repository’s test harness can start an in-memory provisioner daemon and includes the `provisioner/echo` implementation and `provisionersdk` protocol packages. [coderd/coderdtest/coderdtest.go:103-108]() [coderd/coderdtest/coderdtest.go:159-166]() For implementation details, see [Provisioner Subsystem](#3.3).

**Diagram: Provisioning concepts mapped to code entities**

```mermaid
graph LR
  WorkspaceBuild["Workspace build"]
  ProvisionerJobs["database/provisionerjobs"]
  Dispatch["provisionerdserver"]
  Runner["provisionerd"]
  Protocol["provisionersdk/proto"]
  Echo["provisioner/echo"]

  WorkspaceBuild --> ProvisionerJobs
  ProvisionerJobs --> Dispatch
  Dispatch --> Runner
  Runner --> Protocol
  Runner --> Echo
```

The diagram shows the code entities associated with workspace-build job data and the provisioner components visible in the API packages and test harness. [coderd/workspacebuilds.go:23-38]() [coderd/workspacebuilds.go:65-80]() [coderd/coderdtest/coderdtest.go:103-108]()

Sources: [coderd/workspaces.go:23-46](), [coderd/workspacebuilds.go:23-38](), [coderd/workspacebuilds.go:65-80](), [coderd/coderdtest/coderdtest.go:103-108](), [coderd/coderdtest/coderdtest.go:159-166]()

---

## Autobuild and Lifecycle Management

`autobuild.Executor` handles scheduled workspace start and stop actions. It consumes ticks, runs lifecycle work, records execution duration, and can send per-run transition and error statistics. [coderd/autobuild/lifecycle_executor.go:37-68]() [coderd/autobuild/lifecycle_executor.go:109-135]() Before automated work, it checks for a provisioner daemon that is active and suitable for the organization and requested tags. [coderd/autobuild/lifecycle_executor.go:137-168]()

For details on the executor, schedules, quotas, and workspace/build APIs, see [Workspace & Build APIs](#3.1).

Sources: [coderd/autobuild/lifecycle_executor.go:37-68](), [coderd/autobuild/lifecycle_executor.go:109-135](), [coderd/autobuild/lifecycle_executor.go:137-168]()

---

## Prebuilt Workspaces

The workspace SDK model identifies prebuilt workspaces with `IsPrebuild` and describes the transition from a prebuild to a regular workspace after it is claimed. [codersdk/workspaces.go:76-82]() Prebuild presets, reconciliation, claiming, membership, and metrics are covered in [Prebuilt Workspaces](#3.4).

Sources: [codersdk/workspaces.go:76-82]()

---

## Summary Table: Concepts and Key Code Locations

| Concept | Role in the lifecycle | Key code location |
|---|---|---|
| Workspace | Template deployment with owner, organization, build, health, and schedule fields. [codersdk/workspaces.go:30-82]() | `codersdk.Workspace` [codersdk/workspaces.go:30-32]() |
| Workspace build | Records a workspace transition and is returned with related job and template-version data. [codersdk/workspaces.go:120-127]() [coderd/workspacebuilds.go:65-107]() | `API.workspaceBuild` [coderd/workspacebuilds.go:51-56]() |
| Template | Workspace creation can select a template or a template version. [docs/reference/api/workspaces.md:22-26]() | Templates API reference [docs/reference/api/templates.md:8-24]() |
| Provisioner job | Build response data includes its associated job and template version. [coderd/workspacebuilds.go:65-80]() | `provisionerjobs` [coderd/workspacebuilds.go:23-38]() |
| Autobuild executor | Processes lifecycle ticks and reports transitions, errors, and duration. [coderd/autobuild/lifecycle_executor.go:109-135]() | `autobuild.Executor` [coderd/autobuild/lifecycle_executor.go:37-68]() |
| Prebuilt workspace | A workspace model marked by `IsPrebuild`, which changes after claiming. [codersdk/workspaces.go:76-82]() | `codersdk.Workspace.IsPrebuild` [codersdk/workspaces.go:76-82]() |

Sources: [codersdk/workspaces.go:30-82](), [codersdk/workspaces.go:120-127](), [docs/reference/api/workspaces.md:22-26](), [docs/reference/api/templates.md:8-24](), [coderd/workspacebuilds.go:23-38](), [coderd/workspacebuilds.go:65-107](), [coderd/autobuild/lifecycle_executor.go:37-68](), [coderd/autobuild/lifecycle_executor.go:109-135]()

---

## Navigation to Child Pages

- For workspace and build handlers, `wsbuilder`, dynamic parameters, lifecycle execution, schedules, and quotas, see [Workspace & Build APIs](#3.1).
- For template and template-version APIs, template composition, and examples, see [Templates and Template Builder](#3.2).
- For job dispatch, provisioner runners and protocols, and provisioning implementations, see [Provisioner Subsystem](#3.3).
- For prebuild presets, reconciliation, claiming, membership, and metrics, see [Prebuilt Workspaces](#3.4).

Sources: [coderd/workspaces.go:63-73](), [coderd/workspacebuilds.go:43-56](), [coderd/autobuild/lifecycle_executor.go:109-135](), [codersdk/workspaces.go:76-82]()

---

