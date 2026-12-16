<!-- source: DeepWiki mcp.deepwiki.com · repo argoproj/argo-workflows · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/jsonschema/schema.json](api/jsonschema/schema.json)
- [api/openapi-spec/swagger.json](api/openapi-spec/swagger.json)
- [cmd/argo/main.go](cmd/argo/main.go)
- [cmd/argoexec/commands/root.go](cmd/argoexec/commands/root.go)
- [cmd/argoexec/main.go](cmd/argoexec/main.go)
- [cmd/workflow-controller/main.go](cmd/workflow-controller/main.go)
- [docs/fields.md](docs/fields.md)
- [docs/variables.md](docs/variables.md)
- [manifests/base/crds/full/argoproj.io_clusterworkflowtemplates.yaml](manifests/base/crds/full/argoproj.io_clusterworkflowtemplates.yaml)
- [manifests/base/crds/full/argoproj.io_cronworkflows.yaml](manifests/base/crds/full/argoproj.io_cronworkflows.yaml)
- [manifests/base/crds/full/argoproj.io_workflows.yaml](manifests/base/crds/full/argoproj.io_workflows.yaml)
- [manifests/base/crds/full/argoproj.io_workflowtemplates.yaml](manifests/base/crds/full/argoproj.io_workflowtemplates.yaml)
- [pkg/apis/workflow/v1alpha1/generated.pb.go](pkg/apis/workflow/v1alpha1/generated.pb.go)
- [pkg/apis/workflow/v1alpha1/generated.proto](pkg/apis/workflow/v1alpha1/generated.proto)
- [pkg/apis/workflow/v1alpha1/openapi_generated.go](pkg/apis/workflow/v1alpha1/openapi_generated.go)
- [pkg/apis/workflow/v1alpha1/workflow_types.go](pkg/apis/workflow/v1alpha1/workflow_types.go)
- [pkg/apis/workflow/v1alpha1/workflow_types_test.go](pkg/apis/workflow/v1alpha1/workflow_types_test.go)
- [pkg/apis/workflow/v1alpha1/zz_generated.deepcopy.go](pkg/apis/workflow/v1alpha1/zz_generated.deepcopy.go)
- [workflow/common/common.go](workflow/common/common.go)
- [workflow/controller/controller.go](workflow/controller/controller.go)
- [workflow/controller/controller_test.go](workflow/controller/controller_test.go)
- [workflow/controller/operator.go](workflow/controller/operator.go)
- [workflow/controller/operator_test.go](workflow/controller/operator_test.go)
- [workflow/controller/workflowpod.go](workflow/controller/workflowpod.go)
- [workflow/controller/workflowpod_test.go](workflow/controller/workflowpod_test.go)
- [workflow/executor/executor.go](workflow/executor/executor.go)
- [workflow/executor/executor_test.go](workflow/executor/executor_test.go)
- [workflow/validate/validate.go](workflow/validate/validate.go)
- [workflow/validate/validate_dag_test.go](workflow/validate/validate_dag_test.go)
- [workflow/validate/validate_test.go](workflow/validate/validate_test.go)

</details>



## Purpose and Scope

This document provides a comprehensive architectural overview of Argo Workflows, explaining the design of its major components, their interactions, and the patterns used throughout the system. It covers the three-tier architecture (user interfaces, API/service layer, and core orchestration), the Kubernetes-native controller pattern, workflow execution lifecycle, and key subsystems.

For detailed information about specific components, refer to:
- System-level component interactions: [System Overview](#2.1)
- Controller implementation details: [Workflow Controller](#2.2)
- API gateway and server: [Argo Server](#2.3)
- Pod execution mechanisms: [Workflow Executors](#2.4)
- Data model and CRDs: [Custom Resource Definitions](#2.5)

## System Components Overview

Argo Workflows is built as a Kubernetes-native workflow orchestration engine with three primary components:

| Component | Binary | Primary Responsibility |
|-----------|--------|------------------------|
| **Workflow Controller** | `workflow-controller` | Watches Workflow CRDs, reconciles desired state, creates/manages pods |
| **Argo Server** | `argo-server` | REST/gRPC API gateway, UI serving, authentication/authorization |
| **Workflow Executor** | `argoexec` | Runs in workflow pods as init/wait containers, handles artifacts and I/O |

```mermaid
graph TB
    subgraph "User Layer"
        CLI["argo CLI"]
        UI["Web UI"]
        SDK["Client SDKs"]
    end
    
    subgraph "API Layer"
        ArgoServer["Argo Server<br/>(argo-server)"]
    end
    
    subgraph "Control Plane"
        Controller["WorkflowController<br/>(workflow/controller/controller.go)"]
        K8sAPI["Kubernetes API Server"]
    end
    
    subgraph "Data Plane"
        WorkflowPods["Workflow Pods"]
        Executor["WorkflowExecutor<br/>(workflow/executor/executor.go)"]
    end
    
    subgraph "Storage"
        etcd["etcd<br/>(Workflow CRDs)"]
        ArtifactStorage["Artifact Storage<br/>(S3/GCS/etc)"]
        Archive["WorkflowArchive<br/>(sqldb.WorkflowArchive)"]
    end
    
    CLI --> ArgoServer
    UI --> ArgoServer
    SDK --> K8sAPI
    SDK --> ArgoServer
    
    ArgoServer --> K8sAPI
    Controller --> K8sAPI
    
    K8sAPI --> etcd
    
    Controller --> WorkflowPods
    WorkflowPods --> Executor
    
    Executor --> ArtifactStorage
    Controller --> Archive
    ArgoServer --> Archive
```

**Sources:** [workflow/controller/controller.go:96-164](), [workflow/executor/executor.go:57-100](), [workflow/controller/operator.go:89-90](), [api/openapi-spec/swagger.json:20-25]()

## Kubernetes-Native Architecture

Argo Workflows leverages Kubernetes primitives and patterns extensively:

### Controller Pattern

The `WorkflowController` implements the standard Kubernetes controller pattern with informers, work queues, and reconciliation loops. It manages several informers to watch for changes in Workflows, Pods, and ConfigMaps.

```mermaid
graph LR
    subgraph "Informer Architecture"
        WfInformer["wfInformer<br/>(cache.SharedIndexInformer)"]
        PodInformer["PodController<br/>(pod.Controller)"]
        CMInformer["typedConfigMapInformer"]
        
        WfInformer --> WfQueue["wfQueue<br/>(workqueue.TypedRateLimitingInterface)"]
        PodInformer --> WfQueue
        CMInformer --> WfQueue
    end
    
    subgraph "Reconciliation"
        Worker["Worker Goroutines"]
        WfQueue --> Worker
        Worker --> Operate["wfOperationCtx.operate()"]
        Operate --> Reapply["woc.reapplyUpdate()"]
    end
    
    subgraph "Kubernetes API"
        K8sAPI["Kubernetes API"]
        Reapply --> K8sAPI
        K8sAPI --> WfInformer
        K8sAPI --> PodInformer
    end
```

**Sources:** [workflow/controller/controller.go:132-144](), [workflow/controller/operator.go:74-130](), [workflow/controller/operator_test.go:66-144]()

### Custom Resource Definitions

Workflows are defined as Kubernetes Custom Resources, stored in etcd and managed through the standard Kubernetes API. The system supports several CRD types:

| CRD | Purpose |
|-----|---------|
| `Workflow` | Individual workflow execution instance [pkg/apis/workflow/v1alpha1/workflow_types.go:182-187]() |
| `WorkflowTemplate` | Reusable workflow definition (namespaced) |
| `ClusterWorkflowTemplate` | Reusable workflow definition (cluster-scoped) |
| `CronWorkflow` | Scheduled workflow execution [pkg/apis/workflow/v1alpha1/openapi_generated.go:55]() |
| `WorkflowTaskSet` | HTTP/Plugin template execution state [workflow/controller/controller.go:159]() |

**Sources:** [pkg/apis/workflow/v1alpha1/workflow_types.go:182-187](), [workflow/controller/controller.go:132-160]()

## Three-Tier Architecture

### Tier 1: User Interaction Layer

Users interact with Argo Workflows through multiple interfaces:

- **CLI (`argo`)**: Command-line tool for workflow submission, monitoring, and management.
- **Web UI**: React/TypeScript single-page application.
- **Client SDKs**: Go, Java, and Python (Hera) libraries for programmatic access.
- **Direct Kubernetes API**: Native access to Workflow CRDs.

### Tier 2: API and Service Layer

The **Argo Server** acts as an API gateway providing gRPC and HTTP/REST services. It handles authentication and serves the static UI components. The API includes services for archived workflows, cron workflows, and standard workflow operations.

**Sources:** [api/openapi-spec/swagger.json:20-82](), [workflow/controller/controller.go:151-156]()

### Tier 3: Core Orchestration Layer

The **Workflow Controller** is the core orchestration engine. It manages the `wfQueue` for reconciliation and the `wfArchiveQueue` for offloading workflow status to external databases.

**Sources:** [workflow/controller/controller.go:144-145](), [workflow/controller/controller.go:149-151]()

## Workflow Execution Data Flow

The complete lifecycle of a workflow from submission to completion involves validation, CRD creation, and reconciliation loops.

```mermaid
graph TB
    subgraph "1. Submission"
        Submit["Workflow Submitted"]
        Validate["validate.Workflow()"]
        CreateCRD["Create Workflow CRD"]
        
        Submit --> Validate
        Validate --> CreateCRD
    end
    
    subgraph "2. Controller Reconciliation"
        Informer["wfInformer detects change"]
        Enqueue["Add to wfQueue"]
        Dequeue["Worker dequeues"]
        OperateCtx["newWorkflowOperationCtx()"]
        Operate["woc.operate()"]
        
        CreateCRD --> Informer
        Informer --> Enqueue
        Enqueue --> Dequeue
        Dequeue --> OperateCtx
        OperateCtx --> Operate
    end
    
    subgraph "3. Pod Creation"
        ExecuteTemplate["woc.executeTemplate()"]
        PodBuilder["podBuilder.build()"]
        CreatePod["kubeclientset.Create(pod)"]
        
        Operate --> ExecuteTemplate
        ExecuteTemplate --> PodBuilder
        PodBuilder --> CreatePod
    end
```

**Sources:** [workflow/validate/validate.go:153-176](), [workflow/controller/operator.go:74-130](), [workflow/controller/workflowpod.go:109-181]()

### Key Methods in Workflow Execution

| Method | Location | Purpose |
|--------|----------|---------|
| `operate()` | [workflow/controller/operator.go:63]() | Main reconciliation logic for a single workflow. |
| `reapplyUpdate()` | [workflow/controller/operator_test.go:66]() | Safely persists workflow status updates back to the API server. |
| `build()` | [workflow/controller/workflowpod.go:102-108]() | Pure logic to construct a Pod specification from template inputs. |

## Pod Execution Architecture

Argo supports two primary pod layouts: the legacy init/wait container model and the v4.1 **init-less pod layout**.

### Init-less Pod Layout (v4.1)
In the init-less layout, the `argoexec` binary is provided via a Kubernetes image volume (`argoexec-bin`) rather than being copied by an init container. A `supervisor` container manages the lifecycle.

```mermaid
graph LR
    subgraph "Init-less Workflow Pod"
        MainCtr["Main Container<br/>(User Workload)"]
        SuperCtr["Supervisor Container<br/>(argoexec supervisor)"]
        
        MainCtr --- SuperCtr
    end
    
    subgraph "Volumes"
        ArgoBin["argoexec-bin<br/>(Image Volume)"]
        VarArgo["var-run-argo<br/>(EmptyDir)"]
    end
    
    ArgoBin -->|"Mount"| MainCtr
    VarArgo -->|"Shared State"| MainCtr
    VarArgo -->|"Shared State"| SuperCtr
```

**Sources:** [workflow/controller/workflowpod.go:57-68](), [workflow/common/common.go:18-20](), [workflow/executor/executor.go:133-134]()

## Workflow Operation Context

The `wfOperationCtx` (woc) struct is the central data structure for workflow reconciliation, holding the state and configuration needed to process a single workflow.

| Field | Type | Purpose |
|-------|------|---------|
| `wf` | `*wfv1.Workflow` | The original workflow object from the informer. |
| `execWf` | `*wfv1.Workflow` | The merged workflow (with templates) used for execution. |
| `scope` | `*variables.Scope` | Single source of truth for variable and parameter state. |
| `activePods` | `int64` | Tracks active pods to enforce parallelism limits. |
| `deadline` | `time.Time` | Prevents a single reconciliation from starving the workqueue. |

**Sources:** [workflow/controller/operator.go:74-130]()

## Template Execution Models

Argo supports multiple execution models, primarily `Steps` and `DAG`.

- **Steps**: Sequential or parallel groups of steps.
- **DAG**: Graph-based dependencies.
- **ContainerSet**: Multiple containers running within a single pod.

For details, see [Template Execution Models](#2.6).

## State Management and Persistence

### Hydration and Archiving
The controller uses a `hydrator` to handle workflows that are too large for etcd by offloading node status to a database (`OffloadNodeStatusRepo`). The `WorkflowArchive` handles long-term persistence.

**Sources:** [workflow/controller/controller.go:149-151](), [workflow/controller/operator_test.go:79-86]()

### Synchronization
The `syncManager` and `throttler` manage concurrency using semaphores and mutexes to control parallel execution across workflows and namespaces.

**Sources:** [workflow/controller/controller.go:146-153](), [workflow/controller/operator.go:136-137]()

## Summary

Argo Workflows implements a sophisticated Kubernetes-native architecture with clear separation of concerns:

1. **Workflow Controller**: Reconciliation engine that watches CRDs and orchestrates execution.
2. **Argo Server**: API gateway providing REST/gRPC access, authentication, and UI serving.
3. **Workflow Executor**: Lightweight runtime in pods handling artifacts, parameters, and I/O.

For detailed information on specific subsystems, see the child pages: [Workflow Controller](#2.2), [Argo Server](#2.3), [Workflow Executors](#2.4), [Custom Resource Definitions](#2.5), [Template Execution Models](#2.6), [Workflow Lifecycle and Reconciliation](#2.7), [Artifact System](#2.8), [Persistence and Archiving](#2.9), and [Synchronization](#2.10).

---

