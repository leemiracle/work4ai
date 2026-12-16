<!-- source: DeepWiki mcp.deepwiki.com · repo argoproj/argo-workflows · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.features/released/v4.0.0/deprecate-36.md](.features/released/v4.0.0/deprecate-36.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [CHANGELOG-2-x-x.md](CHANGELOG-2-x-x.md)
- [CHANGELOG-3-x-x.md](CHANGELOG-3-x-x.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.windows](Dockerfile.windows)
- [GOVERNANCE.md](GOVERNANCE.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [USERS.md](USERS.md)
- [_typos.toml](_typos.toml)
- [dev/nix/node-packages.nix](dev/nix/node-packages.nix)
- [dev/nix/package.json](dev/nix/package.json)
- [docs/README.md](docs/README.md)
- [docs/client-libraries.md](docs/client-libraries.md)
- [docs/use-cases/ci-cd.md](docs/use-cases/ci-cd.md)
- [docs/use-cases/data-processing.md](docs/use-cases/data-processing.md)
- [docs/use-cases/infrastructure-automation.md](docs/use-cases/infrastructure-automation.md)
- [docs/use-cases/machine-learning.md](docs/use-cases/machine-learning.md)
- [docs/use-cases/other.md](docs/use-cases/other.md)
- [docs/walk-through/index.md](docs/walk-through/index.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [gomod2nix.toml](gomod2nix.toml)
- [hack/changelog.sh](hack/changelog.sh)
- [server/auth/webhook/bitbucket.go](server/auth/webhook/bitbucket.go)
- [server/auth/webhook/bitbucketserver.go](server/auth/webhook/bitbucketserver.go)
- [server/auth/webhook/gitlab.go](server/auth/webhook/gitlab.go)

</details>



Argo Workflows is an open-source container-native workflow engine for orchestrating parallel jobs on Kubernetes. This page introduces the project, its core purpose, its position in the cloud-native ecosystem, and highlights from the v4.0 and v4.1 releases.

## What is Argo Workflows?

Argo Workflows is implemented as a Kubernetes Custom Resource Definition (CRD), allowing users to define workflows where each step is a container [README.md:13-16](). It allows modeling multi-step workflows as a sequence of tasks or as a Directed Acyclic Graph (DAG) [README.md:18-19]().

As a **CNCF Graduated Project**, it is designed from the ground up for containers without the overhead of legacy VM-based environments [README.md:22-37]().

### Core Purpose and Capabilities

| Capability | Description |
|---|---|
| **Container-Native** | Each step in a workflow is a container, ensuring isolation and reproducibility [README.md:18](). |
| **Workflow Models** | Supports both `Steps` (sequential/parallel groups) and `DAG` (dependency-based) declarations [README.md:92](). |
| **CRD-Based** | Workflows are native Kubernetes objects: `Workflow`, `WorkflowTemplate`, `CronWorkflow`, and `ClusterWorkflowTemplate` [README.md:16,88,90](). |
| **Artifact Management** | Built-in support for S3, GCS, Azure Blob, Git, and more [README.md:87](). |

**Sources:** [README.md:13-38](), [README.md:87-92]()

## Release Highlights (v4.0 & v4.1)

The recent v4.x releases introduce significant architectural improvements and feature enhancements:

### v4.0 Highlights
*   **Artifact Driver Plugins**: Extends the artifact system to support custom storage backends via a plugin architecture [README.md:87]().
*   **CEL Validation**: Integration of Common Expression Language (CEL) rules within CRDs for high-performance, server-side validation of workflow specs.
*   **Structural Refactoring**: Transition to a more modular internal package structure (v4) to support long-term maintainability [go.mod:1]().

### v4.1 Highlights
*   **Init-less Pod Layout**: A beta feature (requiring Kubernetes image volumes) that allows running workflows without an init container [Makefile:102]().
*   **DRA Resource Claims**: Added first-class support for Dynamic Resource Allocation (DRA) resource claims [CHANGELOG.md:78]().
*   **CRD Installer**: A new `argo-workflows-crdinstaller` image to simplify the application of CRDs during deployment [CHANGELOG.md:63](), [Dockerfile:144-154]().
*   **Enhanced UI**: Improvements including namespace filter autocomplete and full tag value hovers [CHANGELOG.md:81,89]().

**Sources:** [go.mod:1](), [Makefile:102](), [CHANGELOG.md:63,78,81,89](), [Dockerfile:144-154]()

## System Entity Map

The following diagram bridges the natural language concepts of the "Workflow Engine" to the specific code entities that implement them.

**Workflow Concept to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        W[/"Workflow Definition"/]
        S[/"Schedule"/]
        T[/"Reusable Template"/]
        A[/"Data Artifact"/]
    end

    subgraph "Code Entity Space"
        WF["Workflow (CRD)"]
        CWF["CronWorkflow (CRD)"]
        WFT["WorkflowTemplate (CRD)"]
        ART["Artifact (struct)"]
        
        subgraph "Execution Controllers"
            WC["workflow-controller"]
            AE["argoexec (executor)"]
        end
    end

    W --> WF
    S --> CWF
    T --> WFT
    A --> ART
    
    WF --> WC
    WC --> AE
```

**Sources:** [README.md:13-16](), [README.md:87-92](), [Dockerfile:105,124,138]()

## Cloud-Native Ecosystem

Argo Workflows sits at the center of the Kubernetes automation ecosystem, providing the execution engine for various high-level platforms.

### Ecosystem and Integrations
Argo Workflows is the engine behind **Kubeflow Pipelines** and integrates deeply with **Argo Events** for event-driven automation [README.md:59-63](). It also powers ML platforms like **Netflix Metaflow** and **Katib** [README.md:61-64]().
For details, see [Ecosystem and Integrations](#1.1).

### Community and Adoption
With over **200+ organizations** officially using it, including Adobe, GitHub, and Google, Argo Workflows has one of the largest communities in the CNCF ecosystem [USERS.md:6-100]().
For details, see [Community and Adoption](#1.2).

## High-Level Component Interaction

This diagram illustrates how the core system components interact to process a workflow from submission to execution.

**Component Interaction Flow**

```mermaid
sequenceDiagram
    participant User as "User (CLI/UI)"
    participant AS as "argo-server (argocli)"
    participant K8s as "Kubernetes API"
    participant WC as "workflow-controller"
    participant AE as "argoexec (executor)"

    User->>AS: Submit Workflow
    AS->>K8s: Create Workflow CRD
    K8s-->>WC: Watch Event
    WC->>K8s: Create Pod for Step
    K8s->>AE: Launch Container
    AE->>AE: Execute Logic & Manage Artifacts
    AE->>K8s: Update Pod Status
    WC->>K8s: Update Workflow Status
```

**Sources:** [README.md:15-16](), [Dockerfile:107,126,140](), [CHANGELOG.md:80]()

---

*   For technical details on system components, see [Architecture](#2).
*   For instructions on using the CLI or UI, see [User Guide](#3).
*   For deployment and security configuration, see [Operations Guide](#4).

---

