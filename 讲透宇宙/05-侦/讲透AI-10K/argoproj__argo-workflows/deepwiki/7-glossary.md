<!-- source: DeepWiki mcp.deepwiki.com · repo argoproj/argo-workflows · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.features/released/v4.0.0/deprecate-36.md](.features/released/v4.0.0/deprecate-36.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [CHANGELOG-2-x-x.md](CHANGELOG-2-x-x.md)
- [CHANGELOG-3-x-x.md](CHANGELOG-3-x-x.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [README.md](README.md)
- [USERS.md](USERS.md)
- [_typos.toml](_typos.toml)
- [api/jsonschema/schema.json](api/jsonschema/schema.json)
- [api/openapi-spec/swagger.json](api/openapi-spec/swagger.json)
- [cmd/argo/main.go](cmd/argo/main.go)
- [cmd/argoexec/commands/root.go](cmd/argoexec/commands/root.go)
- [cmd/argoexec/main.go](cmd/argoexec/main.go)
- [cmd/workflow-controller/main.go](cmd/workflow-controller/main.go)
- [dev/nix/node-packages.nix](dev/nix/node-packages.nix)
- [dev/nix/package.json](dev/nix/package.json)
- [docs/README.md](docs/README.md)
- [docs/client-libraries.md](docs/client-libraries.md)
- [docs/fields.md](docs/fields.md)
- [docs/use-cases/ci-cd.md](docs/use-cases/ci-cd.md)
- [docs/use-cases/data-processing.md](docs/use-cases/data-processing.md)
- [docs/use-cases/infrastructure-automation.md](docs/use-cases/infrastructure-automation.md)
- [docs/use-cases/machine-learning.md](docs/use-cases/machine-learning.md)
- [docs/use-cases/other.md](docs/use-cases/other.md)
- [docs/variables.md](docs/variables.md)
- [docs/walk-through/index.md](docs/walk-through/index.md)
- [hack/changelog.sh](hack/changelog.sh)
- [manifests/base/crds/full/argoproj.io_clusterworkflowtemplates.yaml](manifests/base/crds/full/argoproj.io_clusterworkflowtemplates.yaml)
- [manifests/base/crds/full/argoproj.io_cronworkflows.yaml](manifests/base/crds/full/argoproj.io_cronworkflows.yaml)
- [manifests/base/crds/full/argoproj.io_workflows.yaml](manifests/base/crds/full/argoproj.io_workflows.yaml)
- [manifests/base/crds/full/argoproj.io_workflowtemplates.yaml](manifests/base/crds/full/argoproj.io_workflowtemplates.yaml)
- [pkg/apiclient/info/info.pb.go](pkg/apiclient/info/info.pb.go)
- [pkg/apiclient/info/info.proto](pkg/apiclient/info/info.proto)
- [pkg/apis/workflow/v1alpha1/generated.pb.go](pkg/apis/workflow/v1alpha1/generated.pb.go)
- [pkg/apis/workflow/v1alpha1/generated.proto](pkg/apis/workflow/v1alpha1/generated.proto)
- [pkg/apis/workflow/v1alpha1/openapi_generated.go](pkg/apis/workflow/v1alpha1/openapi_generated.go)
- [pkg/apis/workflow/v1alpha1/workflow_types.go](pkg/apis/workflow/v1alpha1/workflow_types.go)
- [pkg/apis/workflow/v1alpha1/workflow_types_test.go](pkg/apis/workflow/v1alpha1/workflow_types_test.go)
- [pkg/apis/workflow/v1alpha1/zz_generated.deepcopy.go](pkg/apis/workflow/v1alpha1/zz_generated.deepcopy.go)
- [server/auth/gatekeeper.go](server/auth/gatekeeper.go)
- [server/auth/gatekeeper_test.go](server/auth/gatekeeper_test.go)
- [server/auth/mode.go](server/auth/mode.go)
- [server/auth/mode_test.go](server/auth/mode_test.go)
- [server/auth/sso/sso.go](server/auth/sso/sso.go)
- [server/auth/sso/sso_test.go](server/auth/sso/sso_test.go)
- [server/auth/types/claims.go](server/auth/types/claims.go)
- [server/auth/types/claims_test.go](server/auth/types/claims_test.go)
- [server/info/info_server.go](server/info/info_server.go)
- [server/info/info_server_test.go](server/info/info_server_test.go)
- [workflow/common/common.go](workflow/common/common.go)
- [workflow/controller/controller.go](workflow/controller/controller.go)
- [workflow/controller/controller_test.go](workflow/controller/controller_test.go)
- [workflow/controller/operator.go](workflow/controller/operator.go)
- [workflow/controller/operator_concurrency_test.go](workflow/controller/operator_concurrency_test.go)
- [workflow/controller/operator_test.go](workflow/controller/operator_test.go)
- [workflow/controller/workflowpod.go](workflow/controller/workflowpod.go)
- [workflow/controller/workflowpod_test.go](workflow/controller/workflowpod_test.go)
- [workflow/creator/creator.go](workflow/creator/creator.go)
- [workflow/creator/creator_test.go](workflow/creator/creator_test.go)
- [workflow/executor/executor.go](workflow/executor/executor.go)
- [workflow/executor/executor_test.go](workflow/executor/executor_test.go)
- [workflow/sync/cached_limit_test.go](workflow/sync/cached_limit_test.go)
- [workflow/sync/common.go](workflow/sync/common.go)
- [workflow/sync/database_mutex_test.go](workflow/sync/database_mutex_test.go)
- [workflow/sync/database_semaphore.go](workflow/sync/database_semaphore.go)
- [workflow/sync/database_semaphore_test.go](workflow/sync/database_semaphore_test.go)
- [workflow/sync/multiple_test.go](workflow/sync/multiple_test.go)
- [workflow/sync/mutex.go](workflow/sync/mutex.go)
- [workflow/sync/mutex_test.go](workflow/sync/mutex_test.go)
- [workflow/sync/semaphore.go](workflow/sync/semaphore.go)
- [workflow/sync/semaphore_test.go](workflow/sync/semaphore_test.go)
- [workflow/sync/sync_manager.go](workflow/sync/sync_manager.go)
- [workflow/sync/sync_manager_test.go](workflow/sync/sync_manager_test.go)
- [workflow/validate/validate.go](workflow/validate/validate.go)
- [workflow/validate/validate_dag_test.go](workflow/validate/validate_dag_test.go)
- [workflow/validate/validate_test.go](workflow/validate/validate_test.go)

</details>



This glossary defines core technical terms, domain concepts, and jargon used within the Argo Workflows codebase. It is designed to assist onboarding engineers in navigating the system's architecture and implementation details, including recent updates in v4.1.

## Core Domain Concepts

### Workflow (WF)
The primary Custom Resource (CRD) representing a directed graph of executable units.
*   **Implementation**: Defined as a Go struct `Workflow` in [pkg/apis/workflow/v1alpha1/workflow_types.go:182-187]().
*   **Data Flow**: The Workflow is reconciled by the `WorkflowController` which manages its lifecycle from `Pending` to `Succeeded`/`Failed`.

### WorkflowTemplate (WFTmpl)
A reusable, namespace-scoped workflow definition that can be referenced by other workflows.
*   **Implementation**: Managed via `wftmplInformer` in [workflow/controller/controller.go:134]().
*   **Code Pointer**: Resolution of templates is handled by the `TemplateContext` in [workflow/templateresolution/context.go]().

### ClusterWorkflowTemplate (CWFTmpl)
A cluster-scoped version of a `WorkflowTemplate`, allowing for sharing templates across namespaces.
*   **Implementation**: Informers are initialized in [workflow/controller/controller.go:135]().

### CronWorkflow (CronWF)
A resource that creates Workflows on a schedule using cron syntax.
*   **Implementation**: Managed by the `CronController` defined in [workflow/cron/controller.go]().
*   **Validation**: Specific name length limits apply to CronWorkflows (max 52 chars) to accommodate timestamp suffixes generated at runtime [workflow/validate/validate.go:102-106]().

---

## Orchestration & Execution

### Workflow Controller
The central operator that watches for Workflow events and reconciles the state of the cluster with the Workflow spec.
*   **Class**: `WorkflowController` [workflow/controller/controller.go:96-164]().
*   **Key Function**: `operate(ctx)` in [workflow/controller/operator.go:580-700]() is the entry point for a single reconciliation loop.

### Workflow Operation Context (WOC)
A short-lived object created for a single reconciliation of a specific Workflow. It carries the state required to make execution decisions.
*   **Class**: `wfOperationCtx` [workflow/controller/operator.go:74-130]().
*   **Purpose**: Tracks `activePods`, `globalParams`, and `currentStackDepth` to prevent infinite recursion [workflow/controller/operator.go:109-129]().

### Executor (argoexec)
The binary that runs inside Workflow Pods to manage the execution of the main container, capture outputs, and upload artifacts.
*   **Class**: `WorkflowExecutor` [workflow/executor/executor.go:57-100]().
*   **Interface**: `ContainerRuntimeExecutor` [workflow/executor/executor.go:157-173]() abstracts interactions with the container runtime (e.g., getting file contents, killing containers).

### Init-less Pod Layout
A v4.1 optimization that eliminates the need for an init container by mounting the `argoexec` binary via a Kubernetes image volume directly into the main container.
*   **Implementation**: Enabled by the `ARGO_INITLESS_POD` environment variable [workflow/executor/executor.go:133-134]().
*   **Volume Configuration**: Uses `ArgoExecBinImageVolumeName` and `ArgoExecBinPath` [workflow/controller/workflowpod.go:57-63]().

### DRA Resource Claims
Dynamic Resource Allocation (DRA) support introduced in v4.1, allowing workflows to request specialized hardware resources.
*   **Implementation**: Added as first-class resource claims in the workflow spec [CHANGELOG.md:78]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CRD** | Custom Resource Definition. Argo uses `workflows.argoproj.io`, etc. | [pkg/apis/workflow/v1alpha1/workflow_types.go:175-177]() |
| **DAG** | Directed Acyclic Graph. A template type that defines tasks with dependencies. | [pkg/apis/workflow/v1alpha1/workflow_types.go:53]() |
| **Steps** | A template type that defines a sequence of execution steps. | [pkg/apis/workflow/v1alpha1/workflow_types.go:50]() |
| **Node** | An individual element in the workflow's execution graph (Pod, DAG, StepGroup). | [pkg/apis/workflow/v1alpha1/workflow_types.go:100-116]() |
| **Hydration** | Loading "offloaded" node status from a database back into the Workflow object. | [workflow/controller/operator_test.go:75-79]() |
| **Offloading** | Storing large node status maps in an external DB to avoid K8s 1MB object limits. | [workflow/controller/controller.go:149]() |
| **Memoization** | Caching the output of a template to skip execution if inputs haven't changed. | [workflow/controller/controller.go:158]() |
| **CEL** | Common Expression Language. Used for validation rules in CRDs. | [pkg/apis/workflow/v1alpha1/workflow_types.go:34-41]() |

---

## System Mapping Diagrams

### Natural Language to Code Entity Mapping: Orchestration
The following diagram bridges the gap between high-level orchestration concepts and their specific implementation classes and functions.

Title: "Orchestration Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Reconciliation Loop"]
        B["Workflow State"]
        C["Pod Creation"]
        D["Template Resolution"]
    end

    subgraph "CodeEntitySpace"
        A1["WorkflowController.wfQueue"]
        A2["wfOperationCtx.operate()"]
        B1["wfv1.WorkflowStatus"]
        B2["wfv1.NodeStatus"]
        C1["podBuilder.build()"]
        D1["templateresolution.Context"]
    end

    A -- "triggers" --> A1
    A1 -- "handled by" --> A2
    B -- "represented by" --> B1
    B1 -- "contains" --> B2
    C -- "logic in" --> C1
    D -- "managed by" --> D1
```
Sources: [workflow/controller/controller.go:144](), [workflow/controller/operator.go:74](), [workflow/controller/workflowpod.go:100-109](), [workflow/validate/validate.go:156]()

### Natural Language to Code Entity Mapping: Execution
This diagram maps the execution lifecycle from the perspective of the Workflow Pod, including the v4.1 init-less path.

Title: "Execution Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        E["Container Runtime"]
        F["Artifact Management"]
        G["Progress Reporting"]
        H["Init-less Setup"]
    end

    subgraph "CodeEntitySpace"
        E1["executor.ContainerRuntimeExecutor"]
        F1["executor.WorkflowExecutor.saveArtifacts()"]
        G1["executor.WorkflowExecutor.progressFile"]
        H1["common.ArgoExecBinImageVolumeName"]
    end

    E -- "abstracted by" --> E1
    F -- "method" --> F1
    G -- "monitored via" --> G1
    H -- "volume name" --> H1
```
Sources: [workflow/executor/executor.go:157](), [workflow/executor/executor.go:89](), [workflow/controller/workflowpod.go:60]()

---

## Detailed Implementation Terms

### Node Phase
The state of a specific node in the workflow. Possible values include `Pending`, `Running`, `Succeeded`, `Skipped`, `Failed`, `Error`, and `Omitted`.
*   **Implementation**: `NodePhase` [pkg/apis/workflow/v1alpha1/workflow_types.go:80-98]().

### Artifact Repository
The configuration for where artifacts (S3, GCS, etc.) are stored.
*   **Implementation**: `ArtifactRepository` [pkg/apis/workflow/v1alpha1/workflow_types.go:103]() in `wfOperationCtx`.
*   **v4.1 Feature**: Supports `SaveStream` for streaming large artifact uploads [CHANGELOG.md:15]().

### Synchronization (Mutex/Semaphore)
Mechanisms to limit concurrency across workflows or templates.
*   **Implementation**: Managed by `SyncManager` [workflow/sync/sync_manager.go]().
*   **Requeue Logic**: Workflows are requeued on transient sync lock errors instead of failing [CHANGELOG.md:10]().

### Recursion Guard
The system tracks `currentStackDepth` and enforces `maxStackDepth` (default 100) to prevent circular template references.
*   **Implementation**: [workflow/controller/operator.go:129]() and [workflow/controller/controller.go:129]().

### Pod Builder
A pure component responsible for constructing the Kubernetes Pod specification for a workflow node.
*   **Class**: `podBuilder` [workflow/controller/workflowpod.go:100-109]().
*   **Logic**: Separates immutable inputs (`podBuilderInputs`) from the build process to ensure deterministic pod generation.

Sources: [pkg/apis/workflow/v1alpha1/workflow_types.go](), [workflow/controller/operator.go](), [workflow/controller/controller.go](), [workflow/executor/executor.go](), [workflow/controller/workflowpod.go](), [CHANGELOG.md]()