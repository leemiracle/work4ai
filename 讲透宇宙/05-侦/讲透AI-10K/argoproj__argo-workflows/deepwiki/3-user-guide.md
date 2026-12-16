<!-- source: DeepWiki mcp.deepwiki.com · repo argoproj/argo-workflows · page 3 User Guide · fetched 2026-11-19 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [README.md](README.md)
- [USERS.md](USERS.md)
- [docs/README.md](docs/README.md)
- [docs/client-libraries.md](docs/client-libraries.md)
- [docs/use-cases/ci-cd.md](docs/use-cases/ci-cd.md)
- [docs/use-cases/data-processing.md](docs/use-cases/data-processing.md)
- [docs/use-cases/infrastructure-automation.md](docs/use-cases/infrastructure-automation.md)
- [docs/use-cases/machine-learning.md](docs/use-cases/machine-learning.md)
- [docs/use-cases/other.md](docs/use-cases/other.md)
- [docs/walk-through/index.md](docs/walk-through/index.md)
- [examples/README.md](examples/README.md)
- [examples/sidecar-dind.yaml](examples/sidecar-dind.yaml)
- [examples/sidecar-nginx.yaml](examples/sidecar-nginx.yaml)
- [examples/sidecar.yaml](examples/sidecar.yaml)
- [examples/steps.yaml](examples/steps.yaml)

</details>



This guide provides comprehensive documentation for users interacting with Argo Workflows. It covers the primary interfaces for submitting, managing, and monitoring workflows, as well as key concepts like templates, scheduling, artifacts, and parameters.

**Scope**: This document focuses on user-facing operations and workflow authoring. For information about installing and configuring Argo Workflows, see [Operations Guide](#4). For details about the underlying architecture and controller behavior, see [Architecture](#2). For extending or modifying Argo Workflows, see [Developer Guide](#5).

## User Interaction Model

Argo Workflows provides multiple interfaces for users to interact with the system. All interfaces ultimately interact with the same underlying Kubernetes Custom Resources and Argo Server APIs.

### User Interface to Code Entity Mapping
The following diagram bridges the natural language interface names to their corresponding code implementations and resource definitions.

```mermaid
graph TB
    subgraph "User_Interface_Layer"
        ["argo CLI"] -- "cmd/argo/commands" --> CLI
        ["Web UI"] -- "ui/src" --> UI
        ["SDKs"] -- "sdks/go, sdks/java, Hera" --> SDK
    end
    
    subgraph "Service_Layer_Argo_Server"
        AS["ArgoServer<br/>pkg/apiserver/server.go"]
        WS["WorkflowService<br/>pkg/apiserver/workflow/workflow_server.go"]
        CWS["CronWorkflowService<br/>pkg/apiserver/cronworkflow/cron_workflow_server.go"]
    end
    
    subgraph "Kubernetes_Entity_Space_CRDs"
        WF["Workflow<br/>pkg/apis/workflow/v1alpha1/workflow_types.go"]
        WFT["WorkflowTemplate<br/>pkg/apis/workflow/v1alpha1/workflow_template_types.go"]
        CWF["CronWorkflow<br/>pkg/apis/workflow/v1alpha1/cron_workflow_types.go"]
    end
    
    CLI --> AS
    UI --> AS
    SDK --> AS
    AS --> WS
    AS --> CWS
    WS --> WF
    WS --> WFT
    CWS --> CWF
```

**Sources**: [README.md:15-16](), [docs/client-libraries.md:21-41](), [README.md:120](), [README.md:86]()

### Interface Overview

- **[Getting Started](#3.1)**: Quick start guide covering installation, first workflow submission, and basic concepts. [README.md:73-77]()
- **[CLI Reference](#3.2)**: The `argo` binary provides commands like `submit`, `list`, `get`, `logs`, `retry`, and the new `convert` command in v4.0. [README.md:120]()
- **[Web UI](#3.3)**: A React-based interface for visualizing workflow DAGs and logs. Features include a workflow drawer, node info panel, and v4.1 enhancements like namespace autocomplete. [README.md:86](), [README.md:124]()
- **[Client SDKs](#3.4)**: Support for Go, Java, Python (Hera), and TypeScript (Juno). [docs/client-libraries.md:10-18]()

## Core Workflow Resources

Argo Workflows is implemented as a Kubernetes CRD [README.md:16](). Users define logic using several primary resource types.

### Resource Hierarchy and Relationships
This diagram illustrates how user-defined resources in the "Code Entity Space" relate to one another during execution.

```mermaid
graph LR
    subgraph "Template_Definition"
        CWFT["ClusterWorkflowTemplate<br/>Non-namespaced"]
        WFT["WorkflowTemplate<br/>Namespaced"]
    end

    subgraph "Execution_Logic"
        CWF["CronWorkflow<br/>Specifies schedule"]
        WF["Workflow<br/>The Runtime Instance"]
    end

    WFT -- "referenced by" --> WF
    CWFT -- "referenced by" --> WF
    CWF -- "instantiates" --> WF
```

- **[Workflow Templates](#3.5)**: Reusable `WorkflowTemplate` and `ClusterWorkflowTemplate` resources for storing commonly used workflows in the cluster. [README.md:88]()
- **[Cron Workflows](#3.6)**: `CronWorkflow` resources for scheduled execution using standard cron syntax, supporting concurrency policies and timezone handling. [README.md:90]()

**Sources**: [README.md:88-90](), [examples/steps.yaml:3-8]()

## Workflow Features and Composition

Users can model complex logic using native Kubernetes constructs and Argo-specific features.

### Orchestration Patterns
- **DAG and Steps**: Workflows can be declared as a sequence of steps or a Directed Acyclic Graph (DAG). [README.md:92]()
- **Conditionals and Loops**: Support for `when` expressions and `withItems`/`withParam` iterations. [README.md:94-96]()
- **Exit Hooks**: Templates that run at the end of a workflow for notifications or cleanup. [README.md:103]()
- **Retries and Timeouts**: Configurable at both the step and workflow level. [README.md:97-98]()

### Data and Artifacts
- **[Variables and Parameters](#3.8)**: Passing data between steps via parameters, utilizing the expression template engine for evaluation. [README.md:93-95]()
- **[Artifact Management](#3.7)**: Handling files using backends like S3, GCS, or Git. Supports plugin-based drivers (v4.0) and input artifact upload (v4.1). [README.md:87]()

### Sidecars and Specialized Steps
Argo allows running auxiliary containers alongside the main logic, such as Docker-in-Docker (DinD) for CI/CD or Nginx for testing.

| Feature | Description | Example |
|---------|-------------|---------|
| **Sidecars** | Auxiliary containers in the same Pod | [examples/sidecar-nginx.yaml:13-16]() |
| **DinD** | Docker-in-Docker sidecars for builds | [examples/sidecar-dind.yaml:22-35]() |
| **Script Steps** | Inline code execution (e.g., Python, Bash) | [README.md:110]() |
| **Daemoned Steps** | Long-running steps that persist for the workflow duration | [README.md:108]() |

**Sources**: [README.md:92-110](), [examples/steps.yaml:11-23](), [examples/sidecar-dind.yaml:1-35]()

## API and Integration

For programmatic interaction, Argo Server exposes a comprehensive interface.

- **[API Reference](#3.9)**: Documentation for the REST and gRPC APIs, including the Swagger/OpenAPI spec. [README.md:91]()
- **Ecosystem**: Integration with [Argo Events](https://github.com/argoproj/argo-events), [Kubeflow](https://github.com/kubeflow/pipelines), and [Metaflow](https://metaflow.org). [README.md:55-68]()

**Sources**: [README.md:55-71](), [docs/client-libraries.md:1-18]()

---

