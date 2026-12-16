# Page: Overview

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

# Page: Ecosystem and Integrations

# Ecosystem and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [README.md](README.md)
- [USERS.md](USERS.md)
- [docs/README.md](docs/README.md)
- [docs/access-token.md](docs/access-token.md)
- [docs/argo-server-sso-argocd.md](docs/argo-server-sso-argocd.md)
- [docs/argo-server-sso.md](docs/argo-server-sso.md)
- [docs/client-libraries.md](docs/client-libraries.md)
- [docs/configure-artifact-repository.md](docs/configure-artifact-repository.md)
- [docs/rest-api.md](docs/rest-api.md)
- [docs/use-cases/ci-cd.md](docs/use-cases/ci-cd.md)
- [docs/use-cases/data-processing.md](docs/use-cases/data-processing.md)
- [docs/use-cases/infrastructure-automation.md](docs/use-cases/infrastructure-automation.md)
- [docs/use-cases/machine-learning.md](docs/use-cases/machine-learning.md)
- [docs/use-cases/other.md](docs/use-cases/other.md)
- [docs/walk-through/artifacts.md](docs/walk-through/artifacts.md)
- [docs/walk-through/hardwired-artifacts.md](docs/walk-through/hardwired-artifacts.md)
- [docs/walk-through/index.md](docs/walk-through/index.md)

</details>



## Purpose and Scope

This document describes how Argo Workflows integrates with external tools, platforms, and services, and how it serves as a foundational workflow engine for machine learning, data science, and CI/CD ecosystems. It covers integration patterns, client libraries, storage backends, and the broader Argo project suite.

For information about internal system architecture, see [System Overview](). For details on artifact storage implementation, see [Artifact System](). For operational deployment patterns, see [Installation and Deployment]().

## Integration Architecture Overview

```mermaid
graph TB
    subgraph "Core Workflow Engine"
        WFC["workflow-controller<br/>(operator.go)"]
        ArgoServer["argo-server<br/>(API Gateway)"]
        CRDs["Workflow CRDs<br/>(workflow_types.go)"]
    end
    
    subgraph "Argo Project Suite"
        ArgoEvents["Argo Events<br/>(Event Sources & Sensors)"]
        ArgoCD["Argo CD<br/>(GitOps Controller)"]
        ArgoRollouts["Argo Rollouts<br/>(Progressive Delivery)"]
    end
    
    subgraph "ML/Data Science Layer"
        Kubeflow["Kubeflow Pipelines<br/>(ML Pipeline Backend)"]
        Katib["Katib<br/>(Hyperparameter Tuning)"]
        Metaflow["Metaflow<br/>(Netflix Data Science)"]
        Hera["Hera SDK<br/>(Python DSL)"]
    end
    
    subgraph "Client Access"
        CLI["argo CLI<br/>(cmd/argo)"]
        HeraClient["hera.workflows<br/>(Python Library)"]
        GoSDK["workflow.NewWorkflowServiceClient<br/>(Go SDK)"]
        JavaSDK["io.argoproj.workflow.v1alpha1.WorkflowServiceApi<br/>(Java SDK)"]
    end
    
    subgraph "Storage Backends"
        S3["S3Driver<br/>(workflow/artifacts/s3)"]
        GCS["GCSDriver<br/>(workflow/artifacts/gcs)"]
        Azure["AzureDriver<br/>(workflow/artifacts/azure)"]
        HTTP["HTTPDriver<br/>(workflow/artifacts/http)"]
    end
    
    ArgoEvents -->|"EventBinding"| WFC
    ArgoCD -->|"Deploys"| WFC
    WFC -->|"Coordinates"| ArgoRollouts
    
    Kubeflow -->|"WorkflowSpec"| CRDs
    Katib -->|"Experiment CRD"| CRDs
    Metaflow -->|"Batch Orchestration"| WFC
    Hera -->|"w.create()"| ArgoServer
    
    CLI --> ArgoServer
    HeraClient --> ArgoServer
    GoSDK --> ArgoServer
    JavaSDK --> ArgoServer
    
    WFC --> S3
    WFC --> GCS
    WFC --> Azure
    WFC --> HTTP
    
    ArgoServer --> CRDs
    WFC --> CRDs
```

**Diagram: Ecosystem Integration Points with Code Entities**

Sources: [README.md:55-72](), [docs/README.md:55-72](), [docs/client-libraries.md:1-42]()

## Argo Project Suite

Argo Workflows is part of the Argo project, a CNCF graduated project that includes four complementary tools for Kubernetes-native application delivery and orchestration.

### Argo Events

Argo Events provides event-driven workflow automation by triggering Argo Workflows based on external events. It implements event sources (webhooks, message queues, file systems) and sensors that bind events to workflow execution.

**Integration Pattern:**

```mermaid
graph LR
    EventSource["EventSource<br/>(Custom Resource)"]
    Sensor["Sensor<br/>(Custom Resource)"]
    WFSubmit["Submit Workflow<br/>(WorkflowSpec)"]
    
    EventSource -->|"Event Stream"| Sensor
    Sensor -->|"Trigger Policy"| WFSubmit
```

**Diagram: Argo Events to Workflows Integration**

The integration enables automation patterns like CI/CD pipelines triggered by git commits or webhooks. The Argo Server provides a webhook triggering mechanism to support these flows.

Sources: [README.md:59,119](), [docs/README.md:59,119](), [docs/use-cases/infrastructure-automation.md:12]()

### Argo CD

Argo CD is a declarative GitOps continuous delivery tool for Kubernetes. It commonly deploys Argo Workflows installations and can invoke workflows as post-sync hooks for validation or migration tasks.

**Common Integration Patterns:**
- Argo CD deploys the `workflow-controller` and `argo-server` deployments.
- Argo Workflows can use Argo CD's Dex instance for SSO authentication by configuring the `sso` block in the `workflow-controller-configmap`.
- As of v4.1, integrations continue to leverage the `sso` configuration for unified identity across the Argo suite.

Sources: [README.md:59](), [docs/argo-server-sso-argocd.md:1-5](), [docs/argo-server-sso.md:5-9]()

## Machine Learning and Data Science Integrations

Argo Workflows serves as the execution engine for several major ML and data science platforms, providing container orchestration, DAG execution, and artifact management.

### Kubeflow Pipelines

Kubeflow Pipelines (KFP) is a comprehensive ML pipeline platform that uses Argo Workflows as its backend execution engine. Kubeflow translates its pipeline definitions into Argo `WorkflowSpec` objects.

| Component | Kubeflow Implementation | Argo Workflows Mapping |
|-----------|------------------------|------------------------|
| Pipeline Definition | KFP DSL (Python) | `WorkflowSpec` with DAG template |
| Component | KFP Component YAML | Container template in `spec.templates[]` |
| Parameters | Input/Output Parameters | `spec.arguments.parameters[]` |
| Artifacts | Artifact passing | `spec.templates[].outputs.artifacts[]` |

Sources: [README.md:63](), [docs/README.md:63](), [docs/use-cases/machine-learning.md:20]()

### Katib

Katib is a Kubernetes-native hyperparameter tuning system that generates and manages Argo Workflows for running ML experiment trials. Each trial configuration spawns a separate Workflow with parameterized model training steps.

Sources: [README.md:61](), [docs/README.md:61](), [docs/use-cases/machine-learning.md:23]()

### Netflix Metaflow

Metaflow is Netflix's Python framework for data science and ML workflows. It can execute workflows on Kubernetes using Argo Workflows as the orchestration backend, translating Metaflow decorators and flow definitions into Argo workflow specifications.

Sources: [README.md:64](), [docs/README.md:64](), [docs/use-cases/machine-learning.md:13]()

### Hera Python SDK

Hera is the recommended Python SDK for Argo Workflows, providing a Pythonic interface for defining workflows without writing YAML. It supports turning Python functions into `script` templates and defining complex DAGs.

**Code Entity Mapping:**

```mermaid
graph TB
    subgraph "Hera Python DSL"
        HeraWorkflow["hera.workflows.Workflow"]
        HeraDAG["hera.workflows.DAG"]
        HeraScript["@script decorator"]
    end
    
    subgraph "Generated Argo Spec"
        WorkflowSpec["WorkflowSpec"]
        DAGTemplate["DAGTemplate"]
        ScriptTemplate["ScriptTemplate"]
    end
    
    subgraph "Submission"
        HeraCreate["w.create()"]
        ArgoAPI["WorkflowService.CreateWorkflow"]
    end
    
    HeraWorkflow -->|"Serializes to"| WorkflowSpec
    HeraDAG -->|"Generates"| DAGTemplate
    HeraScript -->|"Compiles to"| ScriptTemplate
    
    HeraCreate -->|"gRPC/HTTP"| ArgoAPI
```

**Diagram: Hera SDK to Argo Workflows Code Entity Mapping**

Sources: [README.md:36,60](), [docs/README.md:36,60](), [docs/client-libraries.md:39-66]()

## Client SDKs and Access Patterns

Argo Workflows provides multiple programmatic access methods. Authentication is typically handled via an access token or SSO.

### SDK Comparison

| Language | Project | Access Pattern |
|----------|---------|----------------|
| **Go** | Argo Workflows Go SDK | Direct K8s Client or Argo Server gRPC/HTTP |
| **Java** | Argo Workflows Java SDK | Argo Server API (Auto-generated via OpenAPI) |
| **Python** | Hera | Python DSL with Argo Server submission |
| **Typescript** | Juno | Workflow generator for Typescript |

Sources: [docs/client-libraries.md:10-18](), [docs/client-libraries.md:21-32](), [docs/client-libraries.md:34-37](), [docs/client-libraries.md:68-72]()

### Access Token Usage

To automate tasks with the Argo Server API or CLI, users generate a Bearer token. This token is derived from a Kubernetes ServiceAccount secret. As of v2.12, Argo Server issues a JWE token for users with a default 10h expiry.

```bash
# Example of using the token with curl
curl https://localhost:2746/api/v1/workflows/argo -H "Authorization: $ARGO_TOKEN"
```

Sources: [docs/access-token.md:1-58](), [docs/rest-api.md:1-8](), [docs/argo-server-sso.md:29-31]()

## Storage Backend Integrations

The artifact system supports a wide range of storage backends. Configuration is primarily managed via the `workflow-controller-configmap` or `ArtifactRepositoryRef`.

### Supported Artifact Repositories

| Name | Inputs | Outputs | Garbage Collection |
|---|---|---|---|
| **S3 (AWS/MinIO)** | Yes | Yes | Yes |
| **GCS** | Yes | Yes | Yes |
| **Azure Blob** | Yes | Yes | Yes |
| **OSS (Alibaba)** | Yes | Yes | Yes |
| **Artifactory** | Yes | Yes | No |
| **Git** | Yes | No | No |
| **HTTP** | Yes | Yes | No |
| **Plugin** | Yes | Yes | Possible |

Sources: [docs/configure-artifact-repository.md:8-20](), [docs/walk-through/artifacts.md:158-163]()

### Authentication for Storage

Storage backends support various authentication mechanisms:
- **AWS S3**: IAM Roles for Service Accounts (IRSA), IAM Access Keys, or IAM Assume Role.
- **MinIO**: AccessKey and SecretKey stored in Kubernetes Secrets.
- **GCS**: Service account keys or workload identity.

Sources: [docs/configure-artifact-repository.md:33-218]()

## Community and Adoption

Argo Workflows is a CNCF graduated project used by over 200 organizations, including Adobe, BlackRock, Bloomberg, Capital One, GitHub, Google, and NVIDIA. The project maintains an active community with monthly meetings and regular user surveys.

Sources: [README.md:22,53,126-132](), [USERS.md:10-172]()

---

# Page: Community and Adoption

# Community and Adoption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.markdownlint.yaml](.markdownlint.yaml)
- [.readthedocs.yml](.readthedocs.yml)
- [CODEOWNERS](CODEOWNERS)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [OWNERS](OWNERS)
- [README.md](README.md)
- [USERS.md](USERS.md)
- [dev/nix/README.md](dev/nix/README.md)
- [docs/README.md](docs/README.md)
- [docs/client-libraries.md](docs/client-libraries.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/running-nix.md](docs/running-nix.md)
- [docs/service-account-secrets.md](docs/service-account-secrets.md)
- [docs/use-cases/ci-cd.md](docs/use-cases/ci-cd.md)
- [docs/use-cases/data-processing.md](docs/use-cases/data-processing.md)
- [docs/use-cases/infrastructure-automation.md](docs/use-cases/infrastructure-automation.md)
- [docs/use-cases/machine-learning.md](docs/use-cases/machine-learning.md)
- [docs/use-cases/other.md](docs/use-cases/other.md)
- [docs/walk-through/index.md](docs/walk-through/index.md)
- [docs/webhdfs.md](docs/webhdfs.md)

</details>



This page documents the Argo Workflows community structure, engagement channels, governance model, and adoption across industries. It provides information about how the community operates, contribution pathways, and organizations using Argo Workflows in production. For information about the broader Argo ecosystem integrations, see [Ecosystem and Integrations](#1.1). For technical details on contributing code, see [Developer Guide](#5).

## CNCF Project Status

Argo is a **Cloud Native Computing Foundation (CNCF)** graduated project [README.md:22](). The project maintains high security and operational standards, evidenced by its [OpenSSF Best Practices](https://bestpractices.coreinfrastructure.org/projects/3830) badge and [OpenSSF Scorecard](https://api.securityscorecards.dev/projects/github.com/argoproj/argo-workflows) status [README.md:3-4](). Participation in the project is governed by the [CNCF Code of Conduct](https://github.com/cncf/foundation/blob/main/code-of-conduct.md) [README.md:131]().

**Sources:** [README.md:3-4,22,131]()

## Community Engagement Channels

### Communication Platforms

```mermaid
graph TB
    subgraph "Synchronous Communication"
        Slack["CNCF Slack"]
        UserChannel["#argo-workflows<br/>User discussions and support"]
        ContribChannel["#argo-wf-contributors<br/>Development discussions"]
        
        Slack --> UserChannel
        Slack --> ContribChannel
    end
    
    subgraph "Asynchronous Communication"
        GitHub["GitHub Repository"]
        Issues["Issues<br/>Bug reports, feature requests"]
        Discussions["GitHub Discussions<br/>Q&A and announcements"]
        PRs["Pull Requests<br/>Code contributions"]
        
        GitHub --> Issues
        GitHub --> Discussions
        GitHub --> PRs
    end
    
    subgraph "Regular Meetings"
        CommunityMeeting["Community Meeting<br/>Monthly<br/>Users & Maintainers"]
    end
    
    subgraph "Documentation Resources"
        Surveys["User Surveys<br/>2020, 2021, 2023"]
        Blog["Argo Blog<br/>blog.argoproj.io"]
    end
    
    UserChannel --> CommunityMeeting
    CommunityMeeting --> Blog
    CommunityMeeting --> Surveys
```

**Community Meeting:** The project hosts monthly community meetings where maintainers and the community showcase demos and discuss the current and future state of the project [README.md:126-129](). Information, minutes, and recordings are available at https://bit.ly/argo-wf-cmty-mtng [README.md:129]().

**Slack Channels:**
- `#argo-workflows`: Primary channel for user discussions and support [README.md:6]().
- `argoproj` Slack workspace: Central hub for all Argo projects [README.md:6]().

**Sources:** [README.md:6,126-132]()

## Community Governance and Roles

### Role Hierarchy and Code Entities

```mermaid
graph TB
    subgraph "Governance Structure"
        Lead["Lead<br/>Project leadership and direction"]
        Approver["Approver<br/>Code review and merge authority"]
        Reviewer["Reviewer<br/>Code review authority"]
    end
    
    subgraph "Code Entities"
        OwnersFile["OWNERS file<br/>Defines Leads and Approvers"]
        CodeOwnersFile["CODEOWNERS file<br/>Automates PR assignment by path"]
        MaintainersMD["MAINTAINERS.md<br/>List of active maintainers & affiliations"]
    end
    
    Lead --> OwnersFile
    Approver --> OwnersFile
    Reviewer --> OwnersFile
    
    OwnersFile --> MaintainersMD
    CodeOwnersFile --> Approver
    
    subgraph "Organization Assignments"
        ApproverDocs["@argoproj/argo-workflows-approvers-docs"]
        ApproverGlobal["@argoproj/argo-workflows-approvers"]
    end
    
    CodeOwnersFile -- "/docs/**" --> ApproverDocs
    CodeOwnersFile -- "*" --> ApproverGlobal
```

The project maintains a structured hierarchy for code stewardship. Current role assignments are managed via the `OWNERS` file [OWNERS:1-20]() and the `MAINTAINERS.md` file [MAINTAINERS.md:10-26]().

| Role | Key Individuals (Examples) | Affiliation | Source |
|------|----------------------------|-------------|--------|
| **Lead** | Yuan Tang (terrytangyuan), Alan Clucas (Joibel) | Red Hat, Pipekit | [MAINTAINERS.md:12-13]() |
| **Approver** | Jesse Suen, Julie Vogelman, Mason Malone | Akuity, Intuit, Adobe | [MAINTAINERS.md:14-18]() |
| **Reviewer** | Alex Collins, Saravanan Balasubramanian | Intuit | [MAINTAINERS.md:20-21]() |

The `CODEOWNERS` file ensures that specific subsystems are reviewed by the appropriate experts. For example, documentation and community files are specifically routed to documentation approvers [CODEOWNERS:7-14]().

**Sources:** [OWNERS:1-20](), [MAINTAINERS.md:1-26](), [CODEOWNERS:1-16]()

## Adoption Overview

### User Community Statistics

Argo Workflows is the most popular workflow execution engine for Kubernetes [README.md:34](). It is designed to be cloud-agnostic and container-native, removing the overhead of legacy VM-based environments [README.md:37-38]().

**Total Adoption:** Over **200 organizations** are officially using Argo Workflows in production [README.md:53](), [USERS.md:12]().

### Notable Adopters

The official adopter list spans multiple high-scale industries [USERS.md:14-218]():

| Industry | Notable Organizations |
|----------|----------------------|
| **Enterprise Tech** | Adobe, Alibaba Group, Google, GitHub, IBM, NVIDIA, Oracle, Red Hat |
| **Financial Services** | BlackRock, Bloomberg, Capital One, HSBC, Intuit, Prudential |
| **E-commerce/Media** | ByteDance, Canva, Mixpanel, Nikkei, Priceline.com |
| **Infrastructure/Cloud** | Alibaba Cloud, Datadog, DigitalOcean, Equinor, Mirantis, New Relic |
| **Bio/Healthcare** | Cyrus Biotechnology, Karius, Microba, PathAI |

### Ecosystem Projects

Several major open-source projects utilize Argo Workflows as their underlying orchestration engine [README.md:57-68]():

- **Kubeflow Pipelines:** Orchestrates machine learning pipelines [README.md:63]().
- **Netflix Metaflow:** Leverages Argo for production-ready ML systems [README.md:64](), [docs/use-cases/machine-learning.md:13]().
- **Hera:** The recommended Python SDK for defining workflows as Python code [README.md:60](), [docs/client-libraries.md:39-41]().
- **Katib:** Handles hyperparameter tuning experiments [README.md:61]().
- **Argo Events:** Provides event-driven triggering for workflows [README.md:59]().

**Sources:** [README.md:53-68](), [USERS.md:1-232](), [docs/use-cases/machine-learning.md:11-27](), [docs/client-libraries.md:39-66]()

## Support and Educational Resources

### Interactive Learning
- **Interactive Training:** A dedicated [Killercoda course](https://killercoda.com/argoproj/course/argo-workflows/) provides hands-on experience [README.md:46]().
- **Demo Environment:** A live environment is maintained at [workflows.apps.argoproj.io](https://workflows.apps.argoproj.io/workflows/argo) for users to explore the UI and features [README.md:47]().

### Client SDKs
To facilitate adoption across different developer ecosystems, the community supports multiple SDKs [docs/client-libraries.md:10-18]():
- **Go SDK:** Features both a Kubernetes CRD client and an Argo Server gRPC/HTTP client [docs/client-libraries.md:21-27]().
- **Hera (Python):** Allows users to turn Python functions into script templates using `@script()` decorators [docs/client-libraries.md:39-66]().
- **Java SDK:** Auto-generated using OpenAPI Generator [docs/client-libraries.md:34-37]().
- **Juno (Typescript):** Provides types and validation for writing workflows in Typescript [docs/client-libraries.md:68-72]().

**Sources:** [README.md:42-48](), [docs/client-libraries.md:1-153]()

---

# Page: Architecture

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

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/argo/commands/server.go](cmd/argo/commands/server.go)
- [cmd/argo/main.go](cmd/argo/main.go)
- [cmd/argoexec/commands/root.go](cmd/argoexec/commands/root.go)
- [cmd/argoexec/main.go](cmd/argoexec/main.go)
- [cmd/workflow-controller/main.go](cmd/workflow-controller/main.go)
- [docs/argo-server.md](docs/argo-server.md)
- [docs/cli/argo_server.md](docs/cli/argo_server.md)
- [docs/conditional-artifacts-parameters.md](docs/conditional-artifacts-parameters.md)
- [docs/cron-backfill.md](docs/cron-backfill.md)
- [docs/cron-workflows.md](docs/cron-workflows.md)
- [docs/security.md](docs/security.md)
- [docs/template-defaults.md](docs/template-defaults.md)
- [docs/tolerating-pod-deletion.md](docs/tolerating-pod-deletion.md)
- [docs/variables.md](docs/variables.md)
- [docs/walk-through/scripts-and-results.md](docs/walk-through/scripts-and-results.md)
- [docs/workflow-concepts.md](docs/workflow-concepts.md)
- [docs/workflow-notifications.md](docs/workflow-notifications.md)
- [docs/workflow-restrictions.md](docs/workflow-restrictions.md)
- [pkg/apiclient/argo-kube-client.go](pkg/apiclient/argo-kube-client.go)
- [sdks/java/client/docs/IoArgoprojWorkflowV1alpha1CronWorkflowStatus.md](sdks/java/client/docs/IoArgoprojWorkflowV1alpha1CronWorkflowStatus.md)
- [server/apiserver/argoserver.go](server/apiserver/argoserver.go)
- [server/static/static.go](server/static/static.go)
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



This page provides a high-level technical overview of the Argo Workflows three-tier architecture. Argo Workflows is implemented as a Kubernetes Custom Resource Definition (CRD) and follows the operator pattern to manage the lifecycle of container-native workflows.

## High-Level Architecture

The system is organized into three distinct layers: the User Interface/CLI tier, the API/Service tier (`argo-server`), and the Core Orchestration tier (`workflow-controller` and `argoexec`).

```mermaid
graph TB
    subgraph "User Tier"
        CLI["argo CLI"]
        UI["Web UI (React)"]
        SDK["SDKs (Python/Java/Go)"]
    end

    subgraph "API & Service Tier"
        AS["argo-server"]
        AUTH["Auth (SSO/RBAC)"]
        ARCH["Workflow Archive"]
    end

    subgraph "Core Orchestration Tier"
        WFC["workflow-controller"]
        CRD["Workflow CRDs"]
        PODS["Execution Pods"]
        EXEC["argoexec (Emissary)"]
    end

    subgraph "Data & Storage"
        K8S["Kubernetes API"]
        DB["Persistence (Postgres/MySQL)"]
        ART["Artifact Storage (S3/GCS/etc)"]
    end

    CLI --> AS
    UI --> AS
    SDK --> AS
    AS --> AUTH
    AS --> K8S
    AS --> DB
    WFC --> K8S
    WFC --> PODS
    PODS --> EXEC
    EXEC --> ART
    WFC --> DB
    K8S --> CRD
```

**Sources:** [workflow/controller/controller.go:96-160](), [server/apiserver/argoserver.go:89-110]()

## 1. API & Service Layer (`argo-server`)

The `argo-server` acts as the primary gateway for all user interactions. It exposes both gRPC and HTTP/REST interfaces, managed via the `grpc-gateway` [server/apiserver/argoserver.go:19]().

### Key Components
- **Gatekeeper**: Handles multi-mode authentication (Client, Server, SSO) and RBAC checks via `auth.NewGatekeeper` [server/apiserver/argoserver.go:172-175]().
- **Workflow Service**: Provides CRUD operations for workflows and templates [server/apiserver/argoserver.go:64]().
- **Archive Service**: Interfaces with external SQL databases via `sqldb.WorkflowArchive` to store and retrieve historical workflow data [server/apiserver/argoserver.go:66]().
- **Static UI**: Serves the React-based web interface from the `ui` package [server/apiserver/argoserver.go:68]().

```mermaid
classDiagram
    class ArgoServer {
        +gatekeeper auth.Gatekeeper
        +configController config.Controller
        +Run(ctx, port)
    }
    class Gatekeeper {
        +Context(ctx)
        +RBAC(ctx)
    }
    ArgoServer --> Gatekeeper : "uses for auth"
    ArgoServer --> WorkflowService : "registers v1alpha1.WorkflowService"
    ArgoServer --> ArchiveService : "registers v1alpha1.ArchivedWorkflowService"
```

**Sources:** [server/apiserver/argoserver.go:85-110](), [server/apiserver/argoserver.go:149-182]()

## 2. Core Orchestration Layer (`workflow-controller`)

The `WorkflowController` is a Kubernetes operator that manages the lifecycle of `Workflow` objects. It implements the control loop that reconciles the desired state (Workflow spec) with the actual state (Pods and Status) [workflow/controller/controller.go:96-160]().

### Reconciliation Logic
1. **Informer**: Uses `wfInformer` to watch for changes in `Workflow` resources [workflow/controller/controller.go:132]().
2. **WorkQueue**: `wfQueue` queues workflow keys for processing by workers [workflow/controller/controller.go:144]().
3. **Operator Logic**: The `wfOperationCtx` (WOC) represents the context for a single workflow's evaluation [workflow/controller/operator.go:74-130](). The `operate()` function is the entry point for reconciliation [workflow/controller/operator_test.go:63]().
4. **Pod Management**: The `podBuilder` and `WorkflowController.PodController` handle the creation and monitoring of Kubernetes Pods [workflow/controller/workflowpod.go:109-182]().

```mermaid
graph LR
    subgraph "Controller Loop"
        INF["wfInformer"] --> Q["wfQueue"]
        Q --> OP["wfOperationCtx.operate()"]
        OP --> PB["podBuilder.build()"]
        PB --> K8S["K8s API (Pod Creation)"]
    end
```

**Sources:** [workflow/controller/controller.go:96-160](), [workflow/controller/operator.go:74-130](), [workflow/controller/workflowpod.go:109-182]()

## 3. Workflow Executors (`argoexec`)

The `WorkflowExecutor` binary (often called the Emissary) runs inside every workflow pod. It is responsible for the "last mile" of execution [workflow/executor/executor.go:57-100]().

### Responsibilities
- **Artifact Handling**: Manages input/output artifacts using drivers like S3, GCS, or Plugins [workflow/executor/executor.go:127-130]().
- **Status Reporting**: Reports progress to the controller by patching pod annotations or using `WorkflowTaskResult` [workflow/executor/executor.go:84-99]().
- **Emissary Pattern**: The `ContainerRuntimeExecutor` interacts with the container runtime to capture output and wait for completion [workflow/executor/executor.go:157-173]().
- **Init-less Mode**: A v4.1 feature where the `supervisor` replaces the `wait` container, enabled via `InitlessPod` configuration [workflow/executor/executor.go:134]().

**Sources:** [workflow/executor/executor.go:57-141](), [workflow/common/common.go:15-20]()

## Data Flow: Submitting a Workflow

The following sequence diagram shows the interaction between components when a user submits a workflow.

```mermaid
sequenceDiagram
    participant User as "User (CLI/UI)"
    participant AS as "argoServer"
    participant K8S as "K8s API Server"
    participant WFC as "WorkflowController"
    participant Pod as "Execution Pod (argoexec)"

    User->>AS: Submit Workflow Request
    AS->>AS: gatekeeper.Context() (Validate Auth)
    AS->>K8S: Create Workflow Resource
    K8S-->>WFC: Watch Event (wfInformer)
    WFC->>WFC: wfOperationCtx.operate()
    WFC->>K8S: Create Pod (via podBuilder)
    K8S-->>Pod: Schedule Pod
    Pod->>Pod: argoexec: Init (Artifacts)
    Pod->>Pod: Execute User Container
    Pod->>Pod: argoexec: Wait/Upload Artifacts
    Pod->>K8S: Update Pod Status/Annotations
    K8S-->>WFC: Watch Event (Pod Informer)
    WFC->>K8S: Update Workflow Status (reapplyUpdate)
```

**Sources:** [server/apiserver/argoserver.go:172-175](), [workflow/controller/operator.go:74-130](), [workflow/controller/operator_test.go:66-90](), [workflow/executor/executor.go:157-173]()

## System Persistence

Argo Workflows utilizes multiple storage backends to ensure scalability and durability:

| Storage Type | Component | Purpose |
|--------------|-----------|---------|
| **Kubernetes etcd** | Controller | Stores `Workflow` CRDs and `Pod` states. |
| **SQL (Postgres/MySQL)** | `sqldb` Package | Offloads large node statuses (`offloadNodeStatusRepo`) and archives workflows (`wfArchive`) [workflow/controller/controller.go:149-151](). |
| **Object Store (S3/GCS)** | `artifacts` Package | Stores workflow artifacts (logs, data files) via the executor [workflow/executor/executor.go:45-47](). |

**Sources:** [workflow/controller/controller.go:148-152](), [workflow/executor/executor.go:52-54]()

---

# Page: Workflow Controller

# Workflow Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/argo/main.go](cmd/argo/main.go)
- [cmd/argoexec/commands/root.go](cmd/argoexec/commands/root.go)
- [cmd/argoexec/main.go](cmd/argoexec/main.go)
- [cmd/workflow-controller/main.go](cmd/workflow-controller/main.go)
- [docs/environment-variables.md](docs/environment-variables.md)
- [docs/scaling.md](docs/scaling.md)
- [docs/variables.md](docs/variables.md)
- [test/e2e/smoke/basic-invalid.yaml](test/e2e/smoke/basic-invalid.yaml)
- [util/informer/transform.go](util/informer/transform.go)
- [util/informer/transform_test.go](util/informer/transform_test.go)
- [util/unstructured/unstructured.go](util/unstructured/unstructured.go)
- [workflow/common/common.go](workflow/common/common.go)
- [workflow/common/parse.go](workflow/common/parse.go)
- [workflow/common/util.go](workflow/common/util.go)
- [workflow/common/util_test.go](workflow/common/util_test.go)
- [workflow/controller/controller.go](workflow/controller/controller.go)
- [workflow/controller/controller_test.go](workflow/controller/controller_test.go)
- [workflow/controller/dag.go](workflow/controller/dag.go)
- [workflow/controller/dag_test.go](workflow/controller/dag_test.go)
- [workflow/controller/healthz.go](workflow/controller/healthz.go)
- [workflow/controller/healthz_test.go](workflow/controller/healthz_test.go)
- [workflow/controller/indexes/configmap_index.go](workflow/controller/indexes/configmap_index.go)
- [workflow/controller/indexes/configmap_index_test.go](workflow/controller/indexes/configmap_index_test.go)
- [workflow/controller/indexes/indexes.go](workflow/controller/indexes/indexes.go)
- [workflow/controller/indexes/labels.go](workflow/controller/indexes/labels.go)
- [workflow/controller/indexes/labels_test.go](workflow/controller/indexes/labels_test.go)
- [workflow/controller/indexes/workflow_index.go](workflow/controller/indexes/workflow_index.go)
- [workflow/controller/indexes/workflow_index_test.go](workflow/controller/indexes/workflow_index_test.go)
- [workflow/controller/informer/tolerant_cluster_workflow_template_informer.go](workflow/controller/informer/tolerant_cluster_workflow_template_informer.go)
- [workflow/controller/informer/tolerant_workflow_template_informer.go](workflow/controller/informer/tolerant_workflow_template_informer.go)
- [workflow/controller/ns_watcher.go](workflow/controller/ns_watcher.go)
- [workflow/controller/operator.go](workflow/controller/operator.go)
- [workflow/controller/operator_test.go](workflow/controller/operator_test.go)
- [workflow/controller/pod/controller.go](workflow/controller/pod/controller.go)
- [workflow/controller/pod/controller_test.go](workflow/controller/pod/controller_test.go)
- [workflow/controller/steps.go](workflow/controller/steps.go)
- [workflow/controller/steps_test.go](workflow/controller/steps_test.go)
- [workflow/controller/taskresult.go](workflow/controller/taskresult.go)
- [workflow/controller/workflowpod.go](workflow/controller/workflowpod.go)
- [workflow/controller/workflowpod_test.go](workflow/controller/workflowpod_test.go)
- [workflow/executor/executor.go](workflow/executor/executor.go)
- [workflow/executor/executor_test.go](workflow/executor/executor_test.go)
- [workflow/validate/validate.go](workflow/validate/validate.go)
- [workflow/validate/validate_dag_test.go](workflow/validate/validate_dag_test.go)
- [workflow/validate/validate_test.go](workflow/validate/validate_test.go)

</details>



The Workflow Controller is the core orchestration engine of Argo Workflows, responsible for managing the lifecycle of workflow executions within a Kubernetes cluster. It implements the Kubernetes operator pattern to continuously reconcile the desired state of workflows with their actual state, creating and managing pods to execute workflow tasks.

This document details the internal architecture, reconciliation logic, and pod management capabilities of the workflow controller.

## Controller Startup and Operation

The workflow controller startup process involves several initialization steps before beginning the main reconciliation loops:

```mermaid
graph TD
    START["main()"]
    NEW_CONTROLLER["NewWorkflowController()"]
    INIT_DB["initDB()"]
    CREATE_INFORMERS["Create Informers"]
    CREATE_MANAGERS["Create SynchronizationManager"]
    START_INFORMERS["Start Informers"]
    WAIT_CACHE["WaitForCacheSync()"]
    START_WORKERS["Start Worker Goroutines"]
    
    START --> NEW_CONTROLLER
    NEW_CONTROLLER --> INIT_DB
    INIT_DB --> CREATE_INFORMERS
    CREATE_INFORMERS --> CREATE_MANAGERS
    CREATE_MANAGERS --> START_INFORMERS
    START_INFORMERS --> WAIT_CACHE
    WAIT_CACHE --> START_WORKERS
    
    subgraph "Worker Goroutines"
        WF_WORKER["runWorker()"]
        ARCHIVE_WORKER["runArchiveWorker()"]
        GC_CONTROLLER["runGCcontroller()"]
        POD_CONTROLLER["runPodController()"]
        CRON_CONTROLLER["runCronController()"]
    end
    
    START_WORKERS --> WF_WORKER
    START_WORKERS --> ARCHIVE_WORKER
    START_WORKERS --> GC_CONTROLLER
    START_WORKERS --> POD_CONTROLLER
    START_WORKERS --> CRON_CONTROLLER
```

**Controller Startup Process**

Sources: [workflow/controller/controller.go:282-396](), [workflow/controller/controller.go:126-164]()

### Workflow Processing Pipeline

The workflow processing pipeline follows these steps:

1.  **Informer Event**: Workflow CRD changes trigger informer callbacks.
2.  **Queue Addition**: Workflow key is added to the `wfQueue` [workflow/controller/controller.go:144]().
3.  **Worker Processing**: Worker goroutine dequeues the workflow key in `runWorker()`.
4.  **Workflow Retrieval**: Current workflow state is fetched from the local informer cache.
5.  **Operation Context**: A new `wfOperationCtx` is created for the workflow [workflow/controller/operator.go:74-130]().
6.  **Reconciliation**: The `operate()` method reconciles the workflow state [workflow/controller/operator.go:185-534]().
7.  **Persistence**: Updated workflow state is persisted back to the API server via `persistUpdates()` [workflow/controller/operator.go:727-827]().
8.  **Archiving**: Completed workflows are added to `wfArchiveQueue` for database persistence [workflow/controller/controller.go:145]().

Sources: [workflow/controller/controller.go:132-145](), [workflow/controller/operator.go:185-534](), [workflow/controller/operator.go:727-827]()

## Architecture Overview

The Workflow Controller follows the standard Kubernetes controller pattern, consisting of informers, work queues, and reconciliation loops that respond to changes in workflow custom resources.

```mermaid
graph TB
    subgraph "Kubernetes API Server"
        WF_CRD["Workflow CRDs"]
        POD_API["Pod API"]
        CM_API["ConfigMap API"]
        NS_API["Namespace API"]
    end
    
    subgraph "Workflow Controller"
        WFC["WorkflowController"]
        WF_INFORMER["wfInformer"]
        POD_CONTROLLER["PodController"]
        WF_QUEUE["wfQueue"]
        WOC["wfOperationCtx"]
        OPERATOR["operate()"]
        SYNC_MANAGER["syncManager"]
        THROTTLER["throttler"]
    end
    
    subgraph "Worker Processes"
        WF_WORKERS["Workflow Workers"]
        POD_WORKERS["Pod Workers"]
        GC_WORKERS["GC Workers"]
        CRON_WORKERS["Cron Workers"]
    end
    
    subgraph "External Storage"
        SQL_DB["SQL Database"]
        ARTIFACTS["Artifact Repository"]
    end
    
    WF_CRD --> WF_INFORMER
    POD_API --> POD_CONTROLLER
    CM_API --> WFC
    NS_API --> WFC
    
    WF_INFORMER --> WF_QUEUE
    POD_CONTROLLER --> WF_QUEUE
    
    WF_QUEUE --> WF_WORKERS
    WF_WORKERS --> WOC
    WOC --> OPERATOR
    WOC --> SYNC_MANAGER
    WOC --> THROTTLER
    
    OPERATOR --> POD_API
    OPERATOR --> WF_CRD
    OPERATOR --> SQL_DB
    OPERATOR --> ARTIFACTS
```

**Workflow Controller Architecture**

Sources: [workflow/controller/controller.go:96-164](), [workflow/controller/operator.go:74-130]()

## Core Components

### WorkflowController

The `WorkflowController` struct serves as the main coordinator, containing all necessary clients, informers, and configuration needed to manage workflows.

| Component | Type | Purpose |
| :--- | :--- | :--- |
| `wfInformer` | `cache.SharedIndexInformer` | Watches workflow CRD changes [workflow/controller/controller.go:132]() |
| `PodController` | `*pod.Controller` | Manages workflow pod lifecycle [workflow/controller/controller.go:136]() |
| `wfQueue` | `workqueue.TypedRateLimitingInterface[string]` | Queues workflows for processing [workflow/controller/controller.go:144]() |
| `throttler` | `sync.Throttler` | Controls workflow parallelism [workflow/controller/controller.go:146]() |
| `syncManager` | `*sync.Manager` | Handles workflow synchronization [workflow/controller/controller.go:153]() |
| `wfArchive` | `sqldb.WorkflowArchive` | Archives completed workflows [workflow/controller/controller.go:151]() |
| `hydrator` | `hydrator.Interface` | Manages node status compression/offloading [workflow/controller/controller.go:150]() |

Sources: [workflow/controller/controller.go:96-164]()

### wfOperationCtx

The `wfOperationCtx` represents the execution context for a single workflow operation, containing the workflow state and all necessary resources for reconciliation.

```mermaid
graph LR
    WOC["wfOperationCtx"]
    WOC --> WF["wf: *wfv1.Workflow"]
    WOC --> ORIG["orig: *wfv1.Workflow"]
    WOC --> EXEC_WF["execWf: *wfv1.Workflow"]
    WOC --> CONTROLLER["controller: *WorkflowController"]
    WOC --> SCOPE["scope: *variables.Scope"]
    WOC --> VOLUMES["volumes: []apiv1.Volume"]
    WOC --> DEADLINE["deadline: time.Time"]
    WOC --> ACTIVE_PODS["activePods: int64"]
    WOC --> TASK_SET["taskSet: map[string]wfv1.Template"]
```

**wfOperationCtx Structure**

Sources: [workflow/controller/operator.go:74-130]()

## Workflow Reconciliation Process

The core reconciliation logic is implemented in the `operate()` method, which processes each workflow through a series of phases to ensure desired state is achieved.

### Key Reconciliation Steps

1.  **Workflow Setup**: Merges workflow spec with templates and defaults via `setExecWorkflow` [workflow/controller/operator.go:210]().
2.  **Artifact Repository Resolution**: Ensures artifact storage is configured via `artifactRepositories.Get` [workflow/controller/operator.go:218-223]().
3.  **Task Result Reconciliation**: Processes outputs from completed tasks via `taskResultReconciliation` [workflow/controller/operator.go:250]().
4.  **Synchronization**: Manages workflow-level locks and semaphores via `syncManager` [workflow/controller/operator.go:265]().
5.  **Pod Reconciliation**: Syncs pod state with workflow node state via `podReconciliation` [workflow/controller/operator.go:305]().
6.  **Template Execution**: Creates new pods for pending workflow nodes via `executeTemplate` [workflow/controller/operator.go:336]().
7.  **Lifecycle Management**: Handles exit handlers and cleanup via `executeWfLifeCycleHook` [workflow/controller/operator.go:413]().
8.  **Persistence**: Updates workflow status and archives completed workflows via `persistUpdates` [workflow/controller/operator.go:532]().

Sources: [workflow/controller/operator.go:185-534]()

## Pod Lifecycle Management

The workflow controller creates and manages pods that execute individual workflow steps. Pod creation is handled through the `createWorkflowPod` method.

### Pod Architecture

Argo Workflows supports a standard sidecar-based execution and a newer "init-less" pod layout.

```mermaid
graph TB
    subgraph "Workflow Pod"
        subgraph "Init Containers"
            INIT["init (argoexec init)"]
        end
        
        subgraph "Main Containers"
            MAIN["main (User workload)"]
            WAIT["wait (argoexec wait)"]
            SUPERVISOR["supervisor (init-less only)"]
        end
        
        subgraph "Volumes"
            VAR_ARGO["var-run-argo"]
            TMP_DIR["tmp-dir-argo"]
            ARTIFACTS_VOL["input-artifacts"]
        end
    end
    
    INIT --> ARTIFACTS_VOL
    INIT --> VAR_ARGO
    MAIN --> VAR_ARGO
    WAIT --> VAR_ARGO
    WAIT --> ARTIFACTS_VOL
    SUPERVISOR --> VAR_ARGO
```

**Workflow Pod Container Architecture**

Sources: [workflow/controller/workflowpod.go:38-63](), [workflow/controller/workflowpod.go:109-181](), [workflow/common/common.go:15-23]()

### Pod Creation Logic

The `createWorkflowPod` function translates a Workflow Template into a Kubernetes Pod specification:

*   **Existence Check**: Prevents duplicate pod creation for the same node [workflow/controller/workflowpod.go:124]().
*   **Deadline Calculation**: Determines `activeDeadlineSeconds` based on `workflowDeadline` and template-level `activeDeadlineSeconds` [workflow/controller/workflowpod.go:179-197]().
*   **Main Container Defaults**: Merges controller-level `MainContainer` defaults with the user's container spec using `strategicpatch.StrategicMergePatch` [workflow/controller/workflowpod.go:152-174]().
*   **Retry Strategy**: If a retry strategy is defined, it applies node anti-affinity via `scheduleOnDifferentHost` to avoid failing on the same host repeatedly [workflow/controller/workflowpod.go:78-92]().
*   **Init-less Mode**: Configures the pod to use the `supervisor` container and image volumes instead of the traditional `init` container [workflow/controller/workflowpod.go:57-63]().

Sources: [workflow/controller/workflowpod.go:118-206]()

## DAG and Steps Execution

The controller handles complex orchestration through recursive template execution:

*   **DAG Execution**: Managed by `dagContext`. It resolves dependencies using `GetTaskDependencies` and assesses overall phase using `assessDAGPhase` [workflow/controller/dag.go:24-140]().
*   **Steps Execution**: Managed by `stepsContext`. It executes step groups sequentially and handles `withItems`/`withParam` expansion [workflow/controller/steps.go:27-169]().
*   **Recursion Protection**: Tracks `currentStackDepth` and enforces `maxAllowedStackDepth` (default 100) to prevent infinite loops in recursive templates [workflow/controller/controller.go:76](), [workflow/controller/operator.go:129]().

Sources: [workflow/controller/dag.go:24-140](), [workflow/controller/steps.go:42-188](), [workflow/controller/controller.go:76-129]()

## Leader Election

The workflow controller uses Kubernetes leader election to ensure high availability and prevent multiple instances from reconciling the same workflows simultaneously. This is typically configured via the `--leader-elect` flag.

Sources: [workflow/controller/controller.go:282-396]()

---

# Page: Argo Server

# Argo Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/argo/commands/server.go](cmd/argo/commands/server.go)
- [docs/cli/argo_server.md](docs/cli/argo_server.md)
- [pkg/apiclient/argo-kube-client.go](pkg/apiclient/argo-kube-client.go)
- [server/apiserver/argoserver.go](server/apiserver/argoserver.go)
- [server/clusterworkflowtemplate/cluster_workflow_template_server.go](server/clusterworkflowtemplate/cluster_workflow_template_server.go)
- [server/clusterworkflowtemplate/cluster_workflow_template_server_test.go](server/clusterworkflowtemplate/cluster_workflow_template_server_test.go)
- [server/cronworkflow/cron_workflow_server.go](server/cronworkflow/cron_workflow_server.go)
- [server/cronworkflow/cron_workflow_server_test.go](server/cronworkflow/cron_workflow_server_test.go)
- [server/event/dispatch/operation.go](server/event/dispatch/operation.go)
- [server/event/dispatch/operation_test.go](server/event/dispatch/operation_test.go)
- [server/event/event_server.go](server/event/event_server.go)
- [server/event/event_server_test.go](server/event/event_server_test.go)
- [server/static/static.go](server/static/static.go)
- [server/workflow/workflow_server.go](server/workflow/workflow_server.go)
- [server/workflow/workflow_server_test.go](server/workflow/workflow_server_test.go)
- [server/workflowtemplate/workflow_template_server.go](server/workflowtemplate/workflow_template_server.go)
- [server/workflowtemplate/workflow_template_server_test.go](server/workflowtemplate/workflow_template_server_test.go)
- [test/e2e/testdata/log-problems.yaml](test/e2e/testdata/log-problems.yaml)
- [util/logs/workflow-logger.go](util/logs/workflow-logger.go)

</details>



The Argo Server is the API and UI server component of Argo Workflows that provides user-facing interfaces for interacting with workflows. It serves as the primary entry point for users through REST/gRPC APIs and a web-based user interface, handling authentication, authorization, and request routing to underlying Kubernetes resources.

This document covers the server architecture, API implementation, and service layer. For information about the workflow controller that orchestrates workflow execution, see [Workflow Controller](2.2). For details about the web UI itself, see [Web UI](3.2).

## Architecture Overview

The Argo Server follows a layered architecture that exposes workflow management capabilities through multiple interfaces while integrating with Kubernetes and external storage systems. The server process is started via `argo server` command which initializes both gRPC and HTTP servers.

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["argo CLI"]
        WebUI["Web UI<br/>React SPA"]
        SDKs["Client SDKs<br/>Go/Java/Python"]
    end
    
    subgraph "argoServer struct"
        HTTPServer["http.Server<br/>grpc-gateway + static"]
        GRPCServer["*grpc.Server<br/>API services"]
        Gatekeeper["auth.Gatekeeper<br/>interceptor"]
        Cache["*cache.ResourceCache<br/>informers"]
    end
    
    subgraph "Service Implementations"
        WorkflowSvc["workflowServer"]
        WfTemplateSvc["WorkflowTemplateServiceServer"] 
        CronWfSvc["CronWorkflowServiceServer"]
        ArchiveSvc["ArchivedWorkflowServiceServer"]
        InfoSvc["InfoServiceServer"]
        EventSvc["eventServer"]
    end
    
    subgraph "Storage & APIs"
        K8sAPI["*kubernetes.Clientset"]
        WfClient["versioned.Interface"]
        SQLStore["sqldb.WorkflowArchive"]
        ArtifactStore["artifacts.ArtifactServer"]
    end
    
    CLI --> HTTPServer
    WebUI --> HTTPServer
    SDKs --> GRPCServer
    
    HTTPServer --> GRPCServer
    GRPCServer --> Gatekeeper
    Gatekeeper --> WorkflowSvc
    Gatekeeper --> WfTemplateSvc
    Gatekeeper --> CronWfSvc
    Gatekeeper --> ArchiveSvc
    Gatekeeper --> InfoSvc
    Gatekeeper --> EventSvc
    
    WorkflowSvc --> K8sAPI
    WorkflowSvc --> WfClient
    WorkflowSvc --> Cache
    WfTemplateSvc --> WfClient
    CronWfSvc --> WfClient
    ArchiveSvc --> SQLStore
    HTTPServer --> ArtifactStore
```

Sources: [server/apiserver/argoserver.go:89-110](), [server/apiserver/argoserver.go:210-280](), [server/apiserver/argoserver.go:334-380](), [server/apiserver/argoserver.go:382-473]()

## Core Server Components

The `argoServer` struct in [server/apiserver/argoserver.go:89-110]() contains the main server configuration and dependencies:

### Server Structure

| Field | Type | Purpose |
|-------|------|---------|
| `baseHRef` | `string` | Base URL path for UI routing |
| `tlsConfig` | `*tls.Config` | TLS configuration for HTTPS |
| `hsts` | `bool` | Enable HTTP Strict Transport Security |
| `namespace` | `string` | Kubernetes namespace for server |
| `managedNamespace` | `string` | Namespace watched by controller |
| `clients` | `*types.Clients` | Kubernetes client set |
| `gatekeeper` | `auth.Gatekeeper` | Authentication/authorization |
| `oAuth2Service` | `sso.Interface` | SSO provider integration |
| `configController` | `config.Controller` | Watches controller ConfigMap |
| `eventQueueSize` | `int` | Event queue buffer size |
| `eventWorkerCount` | `int` | Number of event workers |
| `eventAsyncDispatch` | `bool` | Async event processing |
| `xframeOptions` | `string` | X-Frame-Options header value |
| `accessControlAllowOrigin` | `string` | CORS header value |
| `apiRateLimiter` | `limiter.Store` | Rate limiting store |
| `allowedLinkProtocol` | `[]string` | Allowed URL protocols |
| `cache` | `*cache.ResourceCache` | Resource informer cache |
| `restConfig` | `*rest.Config` | Kubernetes REST config |

The `types.Clients` struct contains:

```mermaid
graph TB
    subgraph "types.Clients"
        Kubernetes["Kubernetes<br/>kubernetes.Interface"]
        Workflow["Workflow<br/>versioned.Interface"]
        Dynamic["Dynamic<br/>dynamic.Interface"]
        Events["Events<br/>events.Interface"]
    end
```

Sources: [server/apiserver/argoserver.go:89-110](), [cmd/argo/commands/server.go:88-93]()

### Server Initialization Flow

The server initialization follows this sequence:

```mermaid
sequenceDiagram
    participant CLI as "argo server"
    participant Main as "cmd/argo/commands/server.go"
    participant API as "apiserver.NewArgoServer"
    participant Server as "argoServer.Run"
    
    CLI->>Main: Parse flags & config
    Main->>Main: Setup clients & auth modes
    Main->>API: NewArgoServer(ctx, opts)
    API->>API: Setup gatekeeper & SSO
    API->>Server: server.Run(ctx, port)
    Server->>Server: Configure persistence
    Server->>Server: Create workflow server
    Server->>Server: Create gRPC server
    Server->>Server: Create HTTP server
    Server->>Server: Start listeners
    Server->>Server: Run workflow server
```

Sources: [cmd/argo/commands/server.go:69-191](), [server/apiserver/argoserver.go:149-183](), [server/apiserver/argoserver.go:202-303]()

## API Layer Implementation

The Argo Server provides both gRPC and HTTP/REST APIs through a dual-server setup using `grpc-gateway` for HTTP-to-gRPC translation.

### Protocol Support

```mermaid
graph LR
    subgraph "Client Requests"
        RESTClient["REST/HTTP Clients"]
        GRPCClient["gRPC Clients"]
    end
    
    subgraph "Server Layer"
        HTTPHandler["HTTP Handler<br/>(grpc-gateway)"]
        GRPCHandler["gRPC Server"]
        Interceptors["Interceptors<br/>(Auth, Logging, etc.)"]
    end
    
    subgraph "Service Layer"
        Services["Service Implementations"]
    end
    
    RESTClient --> HTTPHandler
    GRPCClient --> GRPCHandler
    HTTPHandler --> GRPCHandler
    GRPCHandler --> Interceptors
    Interceptors --> Services
```

Sources: [server/apiserver/argoserver.go:334-380](), [server/apiserver/argoserver.go:382-473]()

### gRPC Server Configuration

The gRPC server is configured with multiple interceptors in [server/apiserver/argoserver.go:334-380](). The interceptors are applied in order using `grpc_middleware.ChainUnaryServer()` at [server/apiserver/argoserver.go:347-355]():

**Unary Interceptor Chain:**

| Order | Interceptor | Source | Purpose |
|-------|-------------|--------|---------|
| 1 | `grpc_prometheus.UnaryServerInterceptor` | grpc-ecosystem | Records Prometheus metrics for each RPC |
| 2 | `grpcutil.LoggerUnaryServerInterceptor` | util/grpc | Logs gRPC method invocations |
| 3 | `grpcutil.PanicLoggerUnaryServerInterceptor` | util/grpc | Catches panics, logs and returns error |
| 4 | `grpcutil.ErrorTranslationUnaryServerInterceptor` | util/grpc | Translates errors to appropriate gRPC status codes |
| 5 | `as.gatekeeper.UnaryServerInterceptor()` | server/auth | Validates credentials, enriches context with clients |
| 6 | `grpcutil.RatelimitUnaryServerInterceptor` | util/grpc | Enforces API rate limits per client |
| 7 | `grpcutil.SetVersionHeaderUnaryServerInterceptor` | util/grpc | Adds Argo version to response headers |

**Server Options:**

The gRPC server is initialized with these options at [server/apiserver/argoserver.go:340-365]():
- `grpc.MaxRecvMsgSize(MaxGRPCMessageSize)` - Maximum size of received messages.
- `grpc.MaxSendMsgSize(MaxGRPCMessageSize)` - Maximum size of sent messages.

The `MaxGRPCMessageSize` variable is initialized at [server/apiserver/argoserver.go:136-140]() from the `GRPC_MESSAGE_SIZE` environment variable, defaulting to 100MB.

Sources: [server/apiserver/argoserver.go:334-380](), [server/apiserver/argoserver.go:136-140]()

## Service Layer Architecture

Each service in the Argo Server implements a specific gRPC service interface and handles the business logic for its domain.

### Workflow Service Implementation

The `workflowServer` struct in [server/workflow/workflow_server.go:58-69]() manages workflow operations.

```mermaid
graph TB
    subgraph "workflowServer struct"
        InstanceIDService["instanceIDService<br/>instanceid.Service"]
        OffloadNodeStatusRepo["offloadNodeStatusRepo<br/>sqldb.OffloadNodeStatusRepo"]
        Hydrator["hydrator<br/>hydrator.Interface"]
        WfArchive["wfArchive<br/>sqldb.WorkflowArchive"]
        WfLister["wfLister<br/>store.WorkflowLister"]
        WfReflector["wfReflector<br/>*cache.Reflector"]
        WftmplStore["wftmplStore<br/>servertypes.WorkflowTemplateStore"]
        CwftmplStore["cwftmplStore<br/>servertypes.ClusterWorkflowTemplateStore"]
        WfDefaults["wfDefaults<br/>*wfv1.Workflow"]
    end
    
    subgraph "Service Methods"
        CreateWf["CreateWorkflow()"]
        GetWf["GetWorkflow()"]
        ListWf["ListWorkflows()"]
        WatchWf["WatchWorkflows()"]
        DeleteWf["DeleteWorkflow()"]
    end
    
    InstanceIDService --> CreateWf
    Hydrator --> GetWf
    WfLister --> ListWf
    WfReflector --> WatchWf
```

Sources: [server/workflow/workflow_server.go:58-69](), [server/workflow/workflow_server.go:107-184]()

### Workflow Service Methods

| Method | Description | Key Operations |
|--------|-------------|----------------|
| `CreateWorkflow` | Creates a new workflow | Validates spec, applies instance labels, creates via `wfClient` [server/workflow/workflow_server.go:107-154]() |
| `GetWorkflow` | Retrieves a workflow | Fetches from K8s, performs status hydration if offloaded [server/workflow/workflow_server.go:156-184]() |
| `ListWorkflows` | Lists workflows | Filters by instance ID and namespace [server/workflow/workflow_server.go:186-218]() |
| `WorkflowLogs` | Streams workflow logs | Aggregates logs from multiple pods via `util/logs.WorkflowLogs` [util/logs/workflow-logger.go:65-178]() |

Sources: [server/workflow/workflow_server.go:107-218](), [util/logs/workflow-logger.go:65-178]()

### Event Service and Dispatching

The server handles `WorkflowEventBinding` through the `EventService`. The `Operation` struct in [server/event/dispatch/operation.go:32-39]() manages the dispatching of events to workflow templates.

| Function | Purpose |
|----------|---------|
| `NewOperation` | Creates an operation context for a specific event payload [server/event/dispatch/operation.go:46-58]() |
| `Dispatch` | Iterates through bindings and executes `dispatch` for each [server/event/dispatch/operation.go:62-86]() |
| `dispatch` | Evaluates expressions and creates a workflow if the selector matches [server/event/dispatch/operation.go:88-171]() |

Sources: [server/event/dispatch/operation.go:32-171]()

## Authentication and Authorization

The server uses a pluggable authentication system through the `Gatekeeper` interface.

### Authentication Modes

The server supports multiple modes via the `auth.Modes` type [server/apiserver/argoserver.go:119]():
- `client`: Uses Kubernetes service account tokens.
- `server`: Uses the server's own service account.
- `sso`: Integrates with OIDC/OAuth2 providers.

### Creator Labeling

When a workflow or template is created, the server identifies the user and applies labels:
- `creator.LabelCreator(ctx, req.Workflow)` is called during `CreateWorkflow` [server/workflow/workflow_server.go:119]().
- `creator.LabelCreator(ctx, req.CronWorkflow)` is called during `CreateCronWorkflow` [server/cronworkflow/cron_workflow_server.go:66]().
- This extracts identity from the context (e.g., SSO claims) and adds labels like `workflows.argoproj.io/creator` [server/workflow/workflow_server.go:119]().

Sources: [server/workflow/workflow_server.go:119](), [server/cronworkflow/cron_workflow_server.go:66](), [server/apiserver/argoserver.go:154-171]()

## HTTP Server and Static Assets

The HTTP server serves both API endpoints (via `grpc-gateway`) and static web UI assets.

### HTTP Route Configuration

The HTTP server in [server/apiserver/argoserver.go:382-473]() routes requests:

| Route Pattern | Handler | Purpose |
|--------------|---------|---------|
| `/api/` | `gwmux` | REST to gRPC translation [server/apiserver/argoserver.go:437]() |
| `/artifacts/` | `artifactServer` | Serve output artifacts [server/apiserver/argoserver.go:445]() |
| `/oauth2/` | `oAuth2Service` | SSO flow handlers [server/apiserver/argoserver.go:451-452]() |
| `/metrics` | `promhttp` | Prometheus metrics [server/apiserver/argoserver.go:453]() |
| `/` | `static` | React UI files [server/apiserver/argoserver.go:471]() |

Sources: [server/apiserver/argoserver.go:382-473]()

### Rate Limiting

Argo Server implements per-IP rate limiting using a token bucket algorithm [server/apiserver/argoserver.go:176-179]().
- Default limit is 1000 requests per second [cmd/argo/commands/server.go:222]().
- Configured via `APIRateLimit` in `ArgoServerOpts` [server/apiserver/argoserver.go:130]().
- Uses `httplimit.IPKeyFunc` to identify clients by IP [server/apiserver/argoserver.go:394]().

Sources: [server/apiserver/argoserver.go:176-182](), [server/apiserver/argoserver.go:393-396](), [cmd/argo/commands/server.go:222]()

## Configuration and Startup

The server is configured primarily through CLI flags in `cmd/argo/commands/server.go`.

### Key CLI Options

| Flag | Default | Description |
|------|---------|-------------|
| `--port` | 2746 | Port to listen on [cmd/argo/commands/server.go:195]() |
| `--secure` | true | Whether to use TLS [cmd/argo/commands/server.go:198]() |
| `--auth-mode` | client | Authentication strategy [cmd/argo/commands/server.go:145-150]() |
| `--namespaced` | false | Run in namespaced mode [cmd/argo/commands/server.go:159]() |
| `--api-rate-limit` | 1000 | Max requests/IP/sec [cmd/argo/commands/server.go:222]() |

Sources: [cmd/argo/commands/server.go:195-222]()

### Startup Sequence

1. `NewServerCommand` defines the `server` sub-command [cmd/argo/commands/server.go:39]().
2. `RunE` initializes Kubernetes clients and TLS configuration [cmd/argo/commands/server.go:69-143]().
3. `apiserver.NewArgoServer` creates the server instance with requested auth modes [cmd/argo/commands/server.go:185]().
4. `server.Run` starts the gRPC and HTTP listeners [cmd/argo/commands/server.go:190]().

Sources: [cmd/argo/commands/server.go:39-191](), [server/apiserver/argoserver.go:202-303]()

---

# Page: Workflow Executors

# Workflow Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [cmd/argoexec/commands/agent.go](cmd/argoexec/commands/agent.go)
- [cmd/argoexec/commands/auxiliary.go](cmd/argoexec/commands/auxiliary.go)
- [cmd/argoexec/commands/data.go](cmd/argoexec/commands/data.go)
- [cmd/argoexec/commands/emissary.go](cmd/argoexec/commands/emissary.go)
- [cmd/argoexec/commands/emissary_link_artifacts_test.go](cmd/argoexec/commands/emissary_link_artifacts_test.go)
- [cmd/argoexec/commands/emissary_read_template_test.go](cmd/argoexec/commands/emissary_read_template_test.go)
- [cmd/argoexec/commands/emissary_ready_test.go](cmd/argoexec/commands/emissary_ready_test.go)
- [cmd/argoexec/commands/emissary_test.go](cmd/argoexec/commands/emissary_test.go)
- [cmd/argoexec/commands/emissary_windows_test.go](cmd/argoexec/commands/emissary_windows_test.go)
- [cmd/argoexec/commands/init.go](cmd/argoexec/commands/init.go)
- [cmd/argoexec/commands/resource.go](cmd/argoexec/commands/resource.go)
- [cmd/argoexec/commands/wait.go](cmd/argoexec/commands/wait.go)
- [docs/empty-dir.md](docs/empty-dir.md)
- [docs/faq.md](docs/faq.md)
- [docs/initless-pod.md](docs/initless-pod.md)
- [docs/sidecar-injection.md](docs/sidecar-injection.md)
- [docs/windows.md](docs/windows.md)
- [docs/workflow-executors.md](docs/workflow-executors.md)
- [docs/workflow-pod-security-context.md](docs/workflow-pod-security-context.md)
- [examples/hello-hybrid.yaml](examples/hello-hybrid.yaml)
- [examples/hello-windows.yaml](examples/hello-windows.yaml)
- [pkg/plugins/executor/objectmeta.go](pkg/plugins/executor/objectmeta.go)
- [server/artifacts/artifact_server.go](server/artifacts/artifact_server.go)
- [server/artifacts/artifact_server_test.go](server/artifacts/artifact_server_test.go)
- [test/e2e/artifacts_test.go](test/e2e/artifacts_test.go)
- [test/e2e/resource_template_test.go](test/e2e/resource_template_test.go)
- [test/e2e/signals_test.go](test/e2e/signals_test.go)
- [test/e2e/testdata/artifactgc/artgc-step-wf-tmpl-no-gc.yaml](test/e2e/testdata/artifactgc/artgc-step-wf-tmpl-no-gc.yaml)
- [test/e2e/testdata/artifactgc/artgc-template-no-gc.yaml](test/e2e/testdata/artifactgc/artgc-template-no-gc.yaml)
- [test/e2e/testdata/resource-templates/failed.yaml](test/e2e/testdata/resource-templates/failed.yaml)
- [test/e2e/testdata/signaled-workflow.yaml](test/e2e/testdata/signaled-workflow.yaml)
- [test/e2e/workflow_test.go](test/e2e/workflow_test.go)
- [workflow/controller/agent.go](workflow/controller/agent.go)
- [workflow/controller/agent_test.go](workflow/controller/agent_test.go)
- [workflow/controller/artifact_gc.go](workflow/controller/artifact_gc.go)
- [workflow/controller/artifact_gc_test.go](workflow/controller/artifact_gc_test.go)
- [workflow/controller/workflowpod_build_test.go](workflow/controller/workflowpod_build_test.go)
- [workflow/controller/workflowpod_deps.go](workflow/controller/workflowpod_deps.go)
- [workflow/controller/workflowpod_initless_test.go](workflow/controller/workflowpod_initless_test.go)
- [workflow/controller/workflowpod_layout.go](workflow/controller/workflowpod_layout.go)
- [workflow/controller/workflowpod_submit.go](workflow/controller/workflowpod_submit.go)
- [workflow/executor/agent.go](workflow/executor/agent.go)
- [workflow/executor/agent_test.go](workflow/executor/agent_test.go)
- [workflow/executor/emissary/emissary.go](workflow/executor/emissary/emissary.go)
- [workflow/executor/resource.go](workflow/executor/resource.go)
- [workflow/executor/resource_test.go](workflow/executor/resource_test.go)

</details>



## Purpose and Scope

This document describes the Workflow Executor architecture, which runs inside each workflow pod to manage artifact I/O, monitor execution progress, and coordinate container lifecycle. As of v3.4, the **Emissary** is the only supported executor.

The executor is implemented as the `argoexec` binary and runs in multiple containers within each workflow pod: the **init** container (artifact loading) and the **wait** container (artifact saving and status reporting). It also acts as the entrypoint for the **main** container to manage subprocesses without requiring elevated privileges.

**Sources:** [workflow/executor/executor.go:58-91](), [docs/workflow-executors.md:1-8]()

## Emissary Architecture

The Emissary executor works by replacing the main container's command with `argoexec emissary`. This allows it to wrap the user process, capturing exit codes and outputs without requiring Docker socket access or privileged security contexts.

### Data Flow and File Coordination

The executor uses a shared `emptyDir` volume (usually at `/var/run/argo`) to coordinate between the init, main, and wait containers.

```mermaid
graph TD
    subgraph "Workflow Pod"
        Init["init (argoexec init)"]
        Main["main (argoexec emissary)"]
        Wait["wait (argoexec wait)"]
    end

    subgraph "Shared Volume (/var/run/argo)"
        Binary["/argoexec (binary)"]
        Tmpl["/template (JSON)"]
        subgraph "Container State (/var/run/argo/ctr/main/)"
            Exit["exitcode"]
            Stdout["stdout"]
            Signal["signal"]
        end
        subgraph "Outputs (/var/run/argo/outputs/)"
            Params["parameters/"]
            Arts["artifacts/"]
        end
    end

    Init -->|1. Copy| Binary
    Init -->|2. Write| Tmpl
    Init -->|3. Load| Params
    
    Main -->|4. Execute Subprocess| Main
    Main -->|5. Write| Exit
    Main -->|6. Write| Stdout
    
    Wait -->|7. Watch| Exit
    Wait -->|8. Read| Params
    Wait -->|9. Upload| Arts
    Wait -->|10. Signal| Signal
```

**Diagram: Emissary Execution Sequence**

| Container | Function | Key Code Entities |
|-----------|----------|-------------------|
| **Init** | Prepares the environment and loads artifacts. | `NewInitCommand` [cmd/argoexec/commands/init.go](), `loadArtifacts` [workflow/executor/executor.go:195-256]() |
| **Main** | Runs the user command as a subprocess. | `NewEmissaryCommand` [cmd/argoexec/commands/emissary.go:46-56](), `runEmissary` [cmd/argoexec/commands/emissary.go:61-180]() |
| **Wait** | Collects results and uploads artifacts. | `NewWaitCommand` [cmd/argoexec/commands/wait.go:13-26](), `waitContainer` [cmd/argoexec/commands/wait.go:28-39]() |

**Sources:** [workflow/executor/emissary/emissary.go:27-49](), [cmd/argoexec/commands/emissary.go:50-221]()

## Init-less Pod Layout (v4.1 Beta)

Introduced in v4.1, the init-less pod layout aims to reduce pod startup latency by eliminating the Kubernetes init container. In this mode, the **supervisor** container and the **main** container start concurrently.

### Synchronization Mechanism
Because the containers start at the same time, the `main` container must wait for the supervisor to finish staging input artifacts and writing the template file. This is gated by the `ARGO_WAIT_FOR_READY` environment variable [cmd/argoexec/commands/emissary.go:138]().

- The `main` container calls `waitForSupervisorReady` [cmd/argoexec/commands/emissary.go:140]().
- Once ready, it calls `stageInputArtifacts` [cmd/argoexec/commands/emissary.go:171]() to symlink artifacts from the mounted volume into the expected paths.
- If the supervisor fails during pre-main setup, the `main` container exits with code `65` (`ExitCodeSupervisorPreMainFailure`) [cmd/argoexec/commands/emissary.go:147]().

**Sources:** [cmd/argoexec/commands/emissary.go:138-177](), [docs/initless-pod.md]()

## Command Resolution and Image Index

The Emissary executor must know the original `command` of the container to wrap it. It determines this using a prioritized resolution strategy:

1.  **Workflow Spec**: The `command` field defined in the Workflow YAML.
2.  **Image Index Cache**: A cache maintained by the controller in the `images` configuration item.
3.  **Container Image**: The default entrypoint/cmd defined in the Docker image metadata.

The controller creates a cache entry using `image:version` as the key. If an image tag is updated without changing the version (e.g., `:latest`), the executor may use a stale command from the cache.

**Sources:** [docs/workflow-executors.md:35-47]()

## Implementation Details

### WorkflowExecutor Struct
The `WorkflowExecutor` struct is the central logic handler for `argoexec`. It maintains the state of the current node execution.

```go
type WorkflowExecutor struct {
	PodName             string
	Template            wfv1.Template
	RuntimeExecutor     ContainerRuntimeExecutor
	// ... other fields
}
```

**Sources:** [workflow/executor/executor.go:59-91]()

### ContainerRuntimeExecutor Interface
The `ContainerRuntimeExecutor` interface abstracts the operations required to interact with the user's container. The `emissary` implementation fulfills this by reading/writing to the shared filesystem.

```mermaid
classDiagram
    class ContainerRuntimeExecutor {
        <<interface>>
        +GetFileContents(containerName, sourcePath) string
        +CopyFile(ctx, containerName, sourcePath, destPath, compressionLevel) error
        +GetOutputStream(ctx, containerName, combinedOutput) io.ReadCloser
        +Wait(ctx, containerNames) error
        +Kill(ctx, containerNames, gracePeriod) error
    }
    class emissary {
        +Init(tmpl) error
        +GetFileContents()
        +Wait()
        +Kill()
    }
    ContainerRuntimeExecutor <|-- emissary
```

**Sources:** [workflow/executor/executor.go:98-114](), [workflow/executor/emissary/emissary.go:50-54]()

## Resource Templates
For `resource` templates (e.g., `action: apply`), the executor uses `kubectl` to interact with the Kubernetes API directly from the pod.

- **Command Generation**: `getKubectlArguments` constructs the CLI call [workflow/executor/resource.go:113-174]().
- **Execution**: `runKubectl` executes the command [workflow/executor/resource.go:46]().
- **Wait Logic**: `WaitResource` monitors the resource for `successCondition` or `failureCondition` using GJSON to parse the live manifest [workflow/executor/resource.go:200-235]().

**Sources:** [workflow/executor/resource.go:36-85](), [workflow/executor/resource.go:113-174](), [workflow/executor/resource.go:200-235]()

## Security Contexts

The Emissary executor is designed to be highly secure:
- **Non-Root Support**: It can run in pods with `runAsNonRoot: true`. It uses UID `8737` by default for the `argoexec` sidecar [docs/workflow-executors.md:17]().
- **Privilege Escalation**: It does not require `allowPrivilegeEscalation: true`.
- **Signal Handling**: The `wait` container sends signals to the `main` container by writing to the `/var/run/argo/ctr/main/signal` file, which the `emissary` process in the main container watches and propagates to the subprocess [cmd/argoexec/commands/emissary.go:193-210]().

**Sources:** [docs/workflow-executors.md:14-17](), [cmd/argoexec/commands/emissary.go:193-210]()

## Error Handling

The executor implements a `HandleError` defer function to ensure that any panic or terminal error is written to the Kubernetes **Termination Message**.

**Sources:** [workflow/executor/executor.go:173-185]()

### Common Exit Codes
- **0**: Success.
- **64**: Emissary internal error [cmd/argoexec/commands/emissary.go:62]().
- **65**: Supervisor pre-main failure (Init-less mode) [cmd/argoexec/commands/emissary.go:147]().
- **Other**: The exit code of the user's subprocess is propagated.

**Sources:** [cmd/argoexec/commands/emissary.go:62-69](), [docs/workflow-executors.md:49-51]()

---

# Page: Custom Resource Definitions

# Custom Resource Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/jsonschema/schema.json](api/jsonschema/schema.json)
- [api/openapi-spec/swagger.json](api/openapi-spec/swagger.json)
- [docs/fields.md](docs/fields.md)
- [manifests/base/crds/full/argoproj.io_clusterworkflowtemplates.yaml](manifests/base/crds/full/argoproj.io_clusterworkflowtemplates.yaml)
- [manifests/base/crds/full/argoproj.io_cronworkflows.yaml](manifests/base/crds/full/argoproj.io_cronworkflows.yaml)
- [manifests/base/crds/full/argoproj.io_workfloweventbindings.yaml](manifests/base/crds/full/argoproj.io_workfloweventbindings.yaml)
- [manifests/base/crds/full/argoproj.io_workflows.yaml](manifests/base/crds/full/argoproj.io_workflows.yaml)
- [manifests/base/crds/full/argoproj.io_workflowtasksets.yaml](manifests/base/crds/full/argoproj.io_workflowtasksets.yaml)
- [manifests/base/crds/full/argoproj.io_workflowtemplates.yaml](manifests/base/crds/full/argoproj.io_workflowtemplates.yaml)
- [pkg/apis/workflow/v1alpha1/cron_workflow_types.go](pkg/apis/workflow/v1alpha1/cron_workflow_types.go)
- [pkg/apis/workflow/v1alpha1/cron_workflow_types_test.go](pkg/apis/workflow/v1alpha1/cron_workflow_types_test.go)
- [pkg/apis/workflow/v1alpha1/generated.pb.go](pkg/apis/workflow/v1alpha1/generated.pb.go)
- [pkg/apis/workflow/v1alpha1/generated.proto](pkg/apis/workflow/v1alpha1/generated.proto)
- [pkg/apis/workflow/v1alpha1/openapi_generated.go](pkg/apis/workflow/v1alpha1/openapi_generated.go)
- [pkg/apis/workflow/v1alpha1/workflow_types.go](pkg/apis/workflow/v1alpha1/workflow_types.go)
- [pkg/apis/workflow/v1alpha1/workflow_types_test.go](pkg/apis/workflow/v1alpha1/workflow_types_test.go)
- [pkg/apis/workflow/v1alpha1/zz_generated.deepcopy.go](pkg/apis/workflow/v1alpha1/zz_generated.deepcopy.go)
- [test/e2e/cluster_workflow_template_test.go](test/e2e/cluster_workflow_template_test.go)
- [test/e2e/cron_test.go](test/e2e/cron_test.go)
- [test/e2e/testdata/cluster-workflow-template-nested-template.yaml](test/e2e/testdata/cluster-workflow-template-nested-template.yaml)
- [test/e2e/workflow_template_test.go](test/e2e/workflow_template_test.go)
- [workflow/common/convert.go](workflow/common/convert.go)
- [workflow/common/convert_test.go](workflow/common/convert_test.go)
- [workflow/cron/controller.go](workflow/cron/controller.go)
- [workflow/cron/operator.go](workflow/cron/operator.go)
- [workflow/cron/operator_test.go](workflow/cron/operator_test.go)

</details>



This document describes the Custom Resource Definitions (CRDs) that form the foundation of Argo Workflows' Kubernetes-native architecture. It covers the structure, fields, and relationships of the core CRD types that users interact with to define and manage workflow executions.

For information about how workflows are executed and reconciled by the controller, see [Workflow Controller](#2.2). For details on template execution patterns, see [Template Execution Models](#2.6). For workflow lifecycle state management, see [Workflow Lifecycle and Reconciliation](#2.7).

## Overview of CRD Architecture

Argo Workflows defines multiple Custom Resource Definitions that extend the Kubernetes API. These CRDs are registered with the Kubernetes API server and allow users to declare workflow specifications as native Kubernetes resources.

```mermaid
graph TB
    subgraph "Primary CRDs"
        Workflow["Workflow<br/>(workflows.argoproj.io)"]
        CronWorkflow["CronWorkflow<br/>(cronworkflows.argoproj.io)"]
        WorkflowTemplate["WorkflowTemplate<br/>(workflowtemplates.argoproj.io)"]
        ClusterWorkflowTemplate["ClusterWorkflowTemplate<br/>(clusterworkflowtemplates.argoproj.io)"]
    end
    
    subgraph "Supporting CRDs"
        WorkflowEventBinding["WorkflowEventBinding"]
        WorkflowTaskSet["WorkflowTaskSet"]
        WorkflowArtifactGCTask["WorkflowArtifactGCTask"]
        WorkflowTaskResult["WorkflowTaskResult"]
    end
    
    subgraph "Core Components"
        Template["Template"]
        WorkflowSpec["WorkflowSpec"]
        WorkflowStatus["WorkflowStatus"]
    end
    
    CronWorkflow --> WorkflowSpec
    WorkflowTemplate --> WorkflowSpec
    ClusterWorkflowTemplate --> WorkflowSpec
    Workflow --> WorkflowSpec
    Workflow --> WorkflowStatus
    
    WorkflowSpec --> Template
    
    style Workflow fill:#e1f5ff
    style WorkflowSpec fill:#ffe1e1
```

**Sources:** [pkg/apis/workflow/v1alpha1/workflow_types.go:182-187](), [manifests/base/crds/full/argoproj.io_workflows.yaml:1-15]()

## Core CRD Types

### Workflow

The `Workflow` CRD represents a single workflow execution instance. It is the primary resource that users submit to initiate workflow runs.

**Structure:**

```mermaid
graph LR
    Workflow["Workflow"]
    TypeMeta["metav1.TypeMeta<br/>apiVersion, kind"]
    ObjectMeta["metav1.ObjectMeta<br/>name, namespace, labels"]
    Spec["WorkflowSpec<br/>Desired state"]
    Status["WorkflowStatus<br/>Current state"]
    
    Workflow --> TypeMeta
    Workflow --> ObjectMeta
    Workflow --> Spec
    Workflow --> Status
```

| Field | Type | Description |
|-------|------|-------------|
| `apiVersion` | string | Always `argoproj.io/v1alpha1` |
| `kind` | string | Always `Workflow` |
| `metadata` | ObjectMeta | Standard Kubernetes metadata |
| `spec` | WorkflowSpec | Workflow specification defining templates and execution parameters |
| `status` | WorkflowStatus | Runtime status including node states, phase, and outputs |

**Key Attributes:**
- Short name: `wf` [pkg/apis/workflow/v1alpha1/workflow_types.go:177-177]()
- Scope: Namespaced
- Printer columns: Status, Age, Message [pkg/apis/workflow/v1alpha1/workflow_types.go:178-180]()

**Sources:** [pkg/apis/workflow/v1alpha1/workflow_types.go:182-187](), [manifests/base/crds/full/argoproj.io_workflows.yaml:3-15]()

### WorkflowTemplate

The `WorkflowTemplate` CRD defines reusable workflow specifications that can be referenced by `Workflow` resources. It is namespace-scoped and allows teams to share common workflow patterns.

| Field | Type | Description |
|-------|------|-------------|
| `apiVersion` | string | Always `argoproj.io/v1alpha1` |
| `kind` | string | Always `WorkflowTemplate` |
| `metadata` | ObjectMeta | Standard Kubernetes metadata |
| `spec` | WorkflowSpec | Workflow specification (same as Workflow.spec) |

**Key Attributes:**
- Short names: `wftmpl`
- Scope: Namespaced
- No status field (templates are static definitions)

**Sources:** [pkg/apis/workflow/v1alpha1/workflow_types.go:3218-3226](), [manifests/base/crds/full/argoproj.io_workflowtemplates.yaml:3-15]()

### ClusterWorkflowTemplate

The `ClusterWorkflowTemplate` CRD is similar to `WorkflowTemplate` but is cluster-scoped, allowing workflow templates to be shared across all namespaces.

| Field | Type | Description |
|-------|------|-------------|
| `apiVersion` | string | Always `argoproj.io/v1alpha1` |
| `kind` | string | Always `ClusterWorkflowTemplate` |
| `metadata` | ObjectMeta | Standard Kubernetes metadata (no namespace) |
| `spec` | WorkflowSpec | Workflow specification (same as Workflow.spec) |

**Key Attributes:**
- Short names: `clusterwftmpl`, `cwft`
- Scope: Cluster
- Can be referenced from workflows in any namespace

**Sources:** [pkg/apis/workflow/v1alpha1/workflow_types.go:3211-3216](), [manifests/base/crds/full/argoproj.io_clusterworkflowtemplates.yaml:3-16]()

### CronWorkflow

The `CronWorkflow` CRD defines scheduled workflow executions using cron syntax. It automatically creates `Workflow` instances based on the specified schedule.

**Structure:**

```mermaid
graph LR
    CronWorkflow["CronWorkflow"]
    ObjectMeta["ObjectMeta"]
    Spec["CronWorkflowSpec"]
    Status["CronWorkflowStatus"]
    WorkflowSpec["WorkflowSpec<br/>(embedded)"]
    
    CronWorkflow --> ObjectMeta
    CronWorkflow --> Spec
    CronWorkflow --> Status
    Spec --> WorkflowSpec
```

| Field | Type | Description |
|-------|------|-------------|
| `apiVersion` | string | Always `argoproj.io/v1alpha1` |
| `kind` | string | Always `CronWorkflow` |
| `metadata` | ObjectMeta | Standard Kubernetes metadata |
| `spec` | CronWorkflowSpec | Scheduling configuration and workflow spec |
| `status` | CronWorkflowStatus | Active workflows and last schedule time |

**CronWorkflowSpec Key Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `schedules` | []string | Cron schedule expressions (v3.6+) [manifests/base/crds/full/argoproj.io_cronworkflows.yaml:56-63]() |
| `workflowSpec` | WorkflowSpec | The workflow specification to execute |
| `concurrencyPolicy` | string | Allow/Forbid/Replace concurrent executions [manifests/base/crds/full/argoproj.io_cronworkflows.yaml:43-50]() |
| `suspend` | *bool | Whether to suspend scheduling [manifests/base/crds/full/argoproj.io_cronworkflows.yaml:88-91]() |
| `timezone` | string | Timezone for schedule evaluation [manifests/base/crds/full/argoproj.io_cronworkflows.yaml:92-96]() |
| `successfulJobsHistoryLimit` | *int32 | Number of successful runs to retain [manifests/base/crds/full/argoproj.io_cronworkflows.yaml:83-87]() |
| `failedJobsHistoryLimit` | *int32 | Number of failed runs to retain [manifests/base/crds/full/argoproj.io_cronworkflows.yaml:51-55]() |

**Key Attributes:**
- Short names: `cwf`, `cronwf` [manifests/base/crds/full/argoproj.io_cronworkflows.yaml:12-14]()
- Scope: Namespaced [manifests/base/crds/full/argoproj.io_cronworkflows.yaml:16-16]()

**Sources:** [pkg/apis/workflow/v1alpha1/workflow_types.go:3274-3288](), [manifests/base/crds/full/argoproj.io_cronworkflows.yaml:3-15]()

### WorkflowTaskSet

`WorkflowTaskSet` is used for offloading task status from the `Workflow` object to avoid exceeding the Kubernetes ETCD 1MB limit. This is particularly critical for large DAGs or long Step sequences.

**Sources:** [manifests/base/crds/full/argoproj.io_workflowtasksets.yaml:1-15]()

### WorkflowEventBinding

`WorkflowEventBinding` maps incoming events (from Argo Events or other sources) to workflow templates. It enables event-driven workflow execution by defining how event payloads are transformed into workflow arguments.

**Sources:** [manifests/base/crds/full/argoproj.io_workfloweventbindings.yaml:1-15]()

## WorkflowSpec Structure

The `WorkflowSpec` is the core specification structure shared by `Workflow`, `WorkflowTemplate`, `ClusterWorkflowTemplate`, and embedded in `CronWorkflow`.

### Key WorkflowSpec Fields

| Field | Type | Description |
|-------|------|-------------|
| `templates` | []Template | List of template definitions |
| `entrypoint` | string | Name of the template to start execution |
| `arguments` | Arguments | Parameters and artifacts passed to the entrypoint [pkg/apis/workflow/v1alpha1/generated.proto:34-44]() |
| `serviceAccountName` | string | Service account for all workflow pods |
| `parallelism` | *int64 | Maximum parallel pods |
| `podGC` | *PodGC | Pod garbage collection strategy [pkg/apis/workflow/v1alpha1/workflow_types.go:133-155]() |
| `ttlStrategy` | *TTLStrategy | Time-to-live after completion [pkg/apis/workflow/v1alpha1/workflow_types.go:288-295]() |
| `synchronization` | *Synchronization | Concurrency control (Mutex/Semaphore) [pkg/apis/workflow/v1alpha1/generated.proto:182-186]() |
| `affinity` | *Affinity | Scheduling constraints for all pods in the workflow [manifests/base/crds/full/argoproj.io_cronworkflows.yaml:134-138]() |

**Sources:** [pkg/apis/workflow/v1alpha1/workflow_types.go:298-471]()

## Template Structure

Each `Template` in the `templates` array defines a unit of execution.

**Template Types** (defined in [pkg/apis/workflow/v1alpha1/workflow_types.go:45-57]()):

| Type | Description |
|------|-------------|
| `Container` | Executes a single container [pkg/apis/workflow/v1alpha1/workflow_types.go:48-48]() |
| `ContainerSet` | Executes multiple containers in one pod [pkg/apis/workflow/v1alpha1/workflow_types.go:49-49]() |
| `Steps` | Sequential/parallel step execution [pkg/apis/workflow/v1alpha1/workflow_types.go:50-50]() |
| `Script` | Executes a script with specialized output capture [pkg/apis/workflow/v1alpha1/workflow_types.go:51-51]() |
| `DAG` | Executes tasks based on dependency graph [pkg/apis/workflow/v1alpha1/workflow_types.go:53-53]() |
| `Suspend` | Pauses workflow for manual approval [pkg/apis/workflow/v1alpha1/workflow_types.go:54-54]() |
| `HTTP` | Makes HTTP requests [pkg/apis/workflow/v1alpha1/workflow_types.go:56-56]() |
| `Plugin` | Executes external plugin [pkg/apis/workflow/v1alpha1/workflow_types.go:57-57]() |

**Sources:** [pkg/apis/workflow/v1alpha1/workflow_types.go:648-801]()

## WorkflowStatus and NodeStatus

The `WorkflowStatus` tracks the runtime state, while `NodeStatus` tracks individual steps/tasks.

**Node Phases** (defined in [pkg/apis/workflow/v1alpha1/workflow_types.go:81-96]()):
- `Pending`: Waiting to run [pkg/apis/workflow/v1alpha1/workflow_types.go:85-85]()
- `Running`: Active execution [pkg/apis/workflow/v1alpha1/workflow_types.go:87-87]()
- `Succeeded`: Finished without error [pkg/apis/workflow/v1alpha1/workflow_types.go:89-89]()
- `Failed`: Exited with non-zero code [pkg/apis/workflow/v1alpha1/workflow_types.go:93-93]()
- `Error`: Internal system error [pkg/apis/workflow/v1alpha1/workflow_types.go:95-95]()

**Sources:** [pkg/apis/workflow/v1alpha1/workflow_types.go:1531-1622](), [pkg/apis/workflow/v1alpha1/workflow_types.go:1629-1744]()

## v4.0 CEL Validation Rules

Argo Workflows v4.0 introduces extensive Common Expression Language (CEL) validation rules directly in the CRDs to provide immediate feedback upon submission. These are evaluated by the Kubernetes API server.

**Key Validation Constraints:**

1. **Artifact Location Constraint**: Ensures at most one backend is specified for an artifact location.
   - [pkg/apis/workflow/v1alpha1/generated.proto:136-136]()
   - Rule: `(has(self.s3) ? 1 : 0) + (has(self.git) ? 1 : 0) + (has(self.http) ? 1 : 0) + (has(self.artifactory) ? 1 : 0) + (has(self.hdfs) ? 1 : 0) + (has(self.raw) ? 1 : 0) + (has(self.oss) ? 1 : 0) + (has(self.gcs) ? 1 : 0) + (has(self.azure) ? 1 : 0) + (has(self.plugin) ? 1 : 0) <= 1`

2. **CronWorkflow Schedule Pattern**: Validates cron syntax at the API level using regex patterns.
   - [manifests/base/crds/full/argoproj.io_cronworkflows.yaml:60-60]()
   - Pattern: `^(@(yearly|annually|monthly|weekly|daily|midnight|hourly)|@every\s+([0-9]+(ns|us|µs|ms|s|m|h))+|([A-Za-z0-9*,/?-]+\s+){4}[A-Za-z0-9*,/?-]+)$`

3. **Template Cost Budget**: CEL rules are optimized to stay under the Kubernetes validation budget.
   - [pkg/apis/workflow/v1alpha1/workflow_types.go:34-41]()

**Sources:** [pkg/apis/workflow/v1alpha1/workflow_types.go:34-42](), [pkg/apis/workflow/v1alpha1/generated.proto:136-136]()

## Code Entity Mapping

The following diagram bridges the high-level CRD concepts to the internal Go implementation and generation pipeline.

```mermaid
graph TB
    subgraph "Go Definition Space"
        WfStruct["Workflow struct<br/>(workflow_types.go)"]
        CronWfStruct["CronWorkflow struct<br/>(workflow_types.go)"]
    end

    subgraph "Generation Space"
        DeepCopy["DeepCopyInto()<br/>(zz_generated.deepcopy.go)"]
        OpenAPI["GetOpenAPIDefinitions()<br/>(openapi_generated.go)"]
        Proto["generated.pb.go"]
    end

    subgraph "Kubernetes Entity Space"
        CRD["CustomResourceDefinition<br/>(argoproj.io/v1alpha1)"]
        Validation["CEL Validation Rules<br/>(+kubebuilder:validation)"]
    end

    WfStruct --> DeepCopy
    WfStruct --> OpenAPI
    CronWfStruct --> Proto
    
    OpenAPI --> CRD
    Validation --> CRD
```

**Sources:** [pkg/apis/workflow/v1alpha1/workflow_types.go:182-187](), [pkg/apis/workflow/v1alpha1/zz_generated.deepcopy.go:19-22](), [pkg/apis/workflow/v1alpha1/openapi_generated.go:15-16](), [pkg/apis/workflow/v1alpha1/generated.pb.go:1-10]()

## Implementation Data Flow

The lifecycle of a CRD from submission to execution involves the following data path:

```mermaid
graph LR
    subgraph "API Layer"
        Swagger["swagger.json"]
        Schema["api/jsonschema/schema.json"]
    end

    subgraph "Validation & Conversion"
        CEL["CEL Validation<br/>(K8s API Server)"]
        Unmarshal["MustUnmarshalWorkflow()<br/>(workflow_types_test.go)"]
    end

    subgraph "Logic Layer"
        CronOp["cronWfOperationCtx.Run()<br/>(cron/operator.go)"]
        Convert["ConvertCronWorkflowToWorkflowWithProperties()<br/>(cron/operator.go)"]
    end

    Swagger --> CEL
    Schema --> CEL
    CEL --> Unmarshal
    Unmarshal --> CronOp
    CronOp --> Convert
```

**Sources:** [api/openapi-spec/swagger.json:1-19](), [api/jsonschema/schema.json:1-4](), [pkg/apis/workflow/v1alpha1/workflow_types_test.go:191-191](), [workflow/cron/operator.go:92-94](), [workflow/cron/operator.go:129-129]()

---

# Page: Template Execution Models

# Template Execution Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/container-set-template.md](docs/container-set-template.md)
- [docs/enhanced-depends-logic.md](docs/enhanced-depends-logic.md)
- [pkg/apis/workflow/v1alpha1/anystring_test.go](pkg/apis/workflow/v1alpha1/anystring_test.go)
- [pkg/apis/workflow/v1alpha1/container_set_template_types.go](pkg/apis/workflow/v1alpha1/container_set_template_types.go)
- [pkg/apis/workflow/v1alpha1/container_set_template_types_test.go](pkg/apis/workflow/v1alpha1/container_set_template_types_test.go)
- [pkg/apis/workflow/v1alpha1/plugin_types_test.go](pkg/apis/workflow/v1alpha1/plugin_types_test.go)
- [pkg/apis/workflow/v1alpha1/validation_utils.go](pkg/apis/workflow/v1alpha1/validation_utils.go)
- [pkg/apis/workflow/v1alpha1/validation_utils_test.go](pkg/apis/workflow/v1alpha1/validation_utils_test.go)
- [pkg/plugins/spec/plugin_types_test.go](pkg/plugins/spec/plugin_types_test.go)
- [sdks/java/client/docs/IoArgoprojWorkflowV1alpha1ContainerSetRetryStrategy.md](sdks/java/client/docs/IoArgoprojWorkflowV1alpha1ContainerSetRetryStrategy.md)
- [test/e2e/functional/dag-omitted-output-ref.yaml](test/e2e/functional/dag-omitted-output-ref.yaml)
- [test/e2e/functional/dag-skipped-output-ref.yaml](test/e2e/functional/dag-skipped-output-ref.yaml)
- [test/e2e/functional/steps-skipped-output-ref.yaml](test/e2e/functional/steps-skipped-output-ref.yaml)
- [test/e2e/smoke/basic-invalid.yaml](test/e2e/smoke/basic-invalid.yaml)
- [util/archive/archive.go](util/archive/archive.go)
- [util/archive/archive_test.go](util/archive/archive_test.go)
- [util/template/resolve_var.go](util/template/resolve_var.go)
- [util/template/resolve_var_test.go](util/template/resolve_var_test.go)
- [util/template/validate_test.go](util/template/validate_test.go)
- [workflow/common/ancestry.go](workflow/common/ancestry.go)
- [workflow/common/ancestry_test.go](workflow/common/ancestry_test.go)
- [workflow/common/parse.go](workflow/common/parse.go)
- [workflow/common/util.go](workflow/common/util.go)
- [workflow/common/util_test.go](workflow/common/util_test.go)
- [workflow/controller/dag.go](workflow/controller/dag.go)
- [workflow/controller/dag_test.go](workflow/controller/dag_test.go)
- [workflow/controller/scope.go](workflow/controller/scope.go)
- [workflow/controller/scope_test.go](workflow/controller/scope_test.go)
- [workflow/controller/steps.go](workflow/controller/steps.go)
- [workflow/controller/steps_test.go](workflow/controller/steps_test.go)

</details>



This page explains the template execution models in Argo Workflows, which define how tasks are organized, scheduled, and executed within your workflows. It covers the core logic for Steps and DAG templates, including dependency resolution, parameter scoping, and the specialized ContainerSet model.

## Overview

Argo Workflows provides several execution models implemented in the workflow controller. The entry point for template execution is the `executeTemplate` function within the workflow operation context.

1.  **Steps** - Sequential step groups with parallel execution within groups, implemented via `stepsContext` and `executeSteps`.
2.  **DAG (Directed Acyclic Graph)** - Dependency-driven task execution using `dagContext` and dependency resolution algorithms.
3.  **ContainerSet** - A high-performance model running multiple containers within a single Pod, allowing for `emptyDir` data sharing.
4.  **Basic Templates** - Single container, script, resource, suspend, HTTP, and plugin templates.

Sources: [pkg/apis/workflow/v1alpha1/workflow_types.go:33-48](), [workflow/controller/operator.go:4320-4429]()

## Steps Execution Model

The Steps execution model organizes workflow tasks as a sequence of step groups. Tasks within a group run in parallel, while groups are executed sequentially.

### Implementation Architecture

The `executeSteps` function manages the lifecycle of a steps template. It initializes a `stepsContext` to track the boundary ID and local scope.

```mermaid
graph TD
    subgraph "controller/steps.go"
        executeSteps["executeSteps()"]
        stepsContext["stepsContext struct"]
        executeStepGroup["executeStepGroup()"]
        expandStepGroup["expandStepGroup()"]
    end
    
    subgraph "controller/scope.go"
        wfScope["wfScope struct"]
        createScope["createScope()"]
        buildLocalScope["buildLocalScope()"]
    end

    executeSteps --> stepsContext
    stepsContext --> wfScope
    executeSteps --> executeStepGroup
    executeStepGroup --> expandStepGroup
    executeStepGroup --> buildLocalScope
```

**Key Entities:**
*   `stepsContext`: Holds the `boundaryID` (the node ID of the steps template) and the `scope` for parameter resolution. [workflow/controller/steps.go:27-40]()
*   `NodeTypeStepGroup`: A virtual node created for each element in the `tmpl.Steps` slice. [workflow/controller/steps.go:74-75]()
*   `expandStepGroup`: Handles `withItems` and `withParam` expansion, creating multiple parallel steps from a single definition. [workflow/controller/steps_test.go:151-155]()

Sources: [workflow/controller/steps.go:27-40](), [workflow/controller/steps.go:42-80]()

### Execution Flow
1.  **Initialization**: `executeSteps` creates a `NodeTypeSteps` node. [workflow/controller/steps.go:45-46]()
2.  **Sequential Processing**: The controller iterates through `tmpl.Steps`. If a group is not fulfilled, it stops and waits. [workflow/controller/steps.go:70-79]()
3.  **Outbound Connectivity**: The controller connects the outbound nodes of the previous step group as parents to the current group. [workflow/controller/steps.go:97-107]()
4.  **Aggregation**: After a group completes, `processAggregateNodeOutputs` collects outputs from expanded children (e.g., from `withParam`) into a JSON list for the next steps to consume. [workflow/controller/steps.go:156-159]()

Sources: [workflow/controller/steps.go:81-110](), [workflow/controller/steps.go:131-168]()

## DAG Execution Model

The DAG (Directed Acyclic Graph) model executes tasks as soon as their dependencies are satisfied.

### Implementation Architecture

The DAG logic resides in `workflow/controller/dag.go`. It uses a `dagContext` to track visited nodes and cached dependency logic.

```mermaid
graph TD
    subgraph "controller/dag.go"
        executeDAG["executeDAG()"]
        dagContext["dagContext struct"]
        resolveDependencies["resolveDependencies()"]
        assessDAGPhase["assessDAGPhase()"]
    end
    
    subgraph "common/ancestry.go"
        GetTaskDependencies["GetTaskDependencies()"]
    end

    executeDAG --> dagContext
    dagContext --> resolveDependencies
    resolveDependencies --> GetTaskDependencies
    executeDAG --> assessDAGPhase
```

**Key Data Structures:**
*   `dagContext`: Caches `dependencies` and `dependsLogic` (resolved boolean strings) to avoid expensive regex re-computation during the reconciliation loop. [workflow/controller/dag.go:50-59]()
*   `dependencies`: A map of task names to the list of tasks they depend on. [workflow/controller/dag.go:52]()

Sources: [workflow/controller/dag.go:24-68](), [workflow/controller/dag.go:106-115]()

### Enhanced Depends Logic
Argo supports complex boolean logic in the `depends` field (e.g., `(A.Succeeded || B.Failed) && !C.Skipped`).

*   **Resolution**: `common.GetTaskDependencies` parses the `depends` string. [workflow/controller/dag.go:107]()
*   **Expansion**: If a task name is provided without a result (e.g., `depends: A`), it is expanded to `(A.Succeeded || A.Skipped || A.Daemoned)`. [workflow/controller/dag.go:54-56]()
*   **Evaluation**: The controller evaluates these expressions against the current `NodeStatus` phases. [workflow/common/ancestry_test.go:34-41]()

Sources: [docs/enhanced-depends-logic.md:10-24](), [workflow/common/ancestry_test.go:122-129]()

## ContainerSet Template

Introduced in v3.1, `containerSet` allows multiple containers to run in a single Pod. This is highly efficient for small, interdependent tasks as it eliminates Pod startup overhead and allows `emptyDir` sharing.

### Execution Characteristics
*   **Resource Requests**: The Pod's total resource request is the sum of all container requests in the set. [docs/container-set-template.md:58-59]()
*   **Graph within Pod**: You can specify `dependencies` between containers inside the `containerSet`. The [emissary executor](workflow-executors.md) coordinates the process starts based on these internal dependencies. [docs/container-set-template.md:61-62]()
*   **Retry Strategy**: v3.3+ supports an inner `retryStrategy` where the executor re-runs the command inside the *same* container without creating a new Pod. [docs/container-set-template.md:124-129]()

Sources: [docs/container-set-template.md:5-14](), [docs/container-set-template.md:78-81]()

## Variable Scoping and Resolution

Variables are managed via the `wfScope` and the `util/variables` package.

### Scope Resolution
When a template executes, the controller builds a local scope:
1.  **Inputs**: Parameters and artifacts from the template definition are added. [workflow/controller/scope.go:34-43]()
2.  **Aggregation**: For `withItems` or `withParam`, outputs are aggregated into JSON arrays (e.g., `{{steps.name.outputs.parameters}}`). [workflow/controller/steps.go:156-159]()
3.  **Skipped Nodes**: If a node is skipped or omitted, `addSkippedNodeOutputsToScope` populates the scope with default values or `nil` (absent optionals) so downstream tasks don't hang waiting for non-existent variables. [workflow/controller/scope.go:117-142]()

### Absent Optionals
If a task references an output from a skipped node that has no default, it is considered an "absent optional".
*   `markAbsentOptionalArgs`: Replaces these references with a sentinel value `common.AbsentOptionalArgumentValue` before textual substitution to prevent terminal errors. [workflow/controller/scope.go:92-106]()

Sources: [workflow/controller/scope.go:24-45](), [workflow/controller/scope.go:108-151]()

## Comparison Summary

| Feature | Steps | DAG | ContainerSet |
| :--- | :--- | :--- | :--- |
| **Primary Unit** | Step Groups | Tasks | Containers |
| **Scheduling** | Sequential Groups | Dependency-based | Single Pod (Simultaneous) |
| **Data Sharing** | Artifacts/Parameters | Artifacts/Parameters | `emptyDir` / Shared Volume |
| **Logic** | Implicit (Sequence) | Explicit (`depends`) | Internal `dependencies` |
| **Overhead** | Medium (Multiple Pods) | Medium (Multiple Pods) | Low (Single Pod) |

Sources: [docs/container-set-template.md:5-14](), [workflow/controller/steps.go:42-80](), [workflow/controller/dag.go:226-318]()

---

# Page: Workflow Lifecycle and Reconciliation

# Workflow Lifecycle and Reconciliation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/argo/main.go](cmd/argo/main.go)
- [cmd/argoexec/commands/root.go](cmd/argoexec/commands/root.go)
- [cmd/argoexec/main.go](cmd/argoexec/main.go)
- [cmd/workflow-controller/main.go](cmd/workflow-controller/main.go)
- [docs/variables.md](docs/variables.md)
- [examples/webhdfs-input-output-artifacts.yaml](examples/webhdfs-input-output-artifacts.yaml)
- [test/e2e/daemon_pod_test.go](test/e2e/daemon_pod_test.go)
- [test/e2e/expectedfailures/exit-handler-fail-missing-output.yaml](test/e2e/expectedfailures/exit-handler-fail-missing-output.yaml)
- [test/e2e/hooks_test.go](test/e2e/hooks_test.go)
- [test/e2e/retry_test.go](test/e2e/retry_test.go)
- [test/e2e/testdata/daemoned-pod-completed.yaml](test/e2e/testdata/daemoned-pod-completed.yaml)
- [test/e2e/workflow_configmap_substitution_test.go](test/e2e/workflow_configmap_substitution_test.go)
- [test/e2e/workflow_inputs_orverridable_test.go](test/e2e/workflow_inputs_orverridable_test.go)
- [workflow/common/common.go](workflow/common/common.go)
- [workflow/common/configmap.go](workflow/common/configmap.go)
- [workflow/controller/controller.go](workflow/controller/controller.go)
- [workflow/controller/controller_test.go](workflow/controller/controller_test.go)
- [workflow/controller/exec_control.go](workflow/controller/exec_control.go)
- [workflow/controller/exec_control_test.go](workflow/controller/exec_control_test.go)
- [workflow/controller/exit_handler.go](workflow/controller/exit_handler.go)
- [workflow/controller/hooks.go](workflow/controller/hooks.go)
- [workflow/controller/hooks_test.go](workflow/controller/hooks_test.go)
- [workflow/controller/operator.go](workflow/controller/operator.go)
- [workflow/controller/operator_test.go](workflow/controller/operator_test.go)
- [workflow/controller/retry_tweak.go](workflow/controller/retry_tweak.go)
- [workflow/controller/retry_tweak_test.go](workflow/controller/retry_tweak_test.go)
- [workflow/controller/workflowpod.go](workflow/controller/workflowpod.go)
- [workflow/controller/workflowpod_test.go](workflow/controller/workflowpod_test.go)
- [workflow/executor/executor.go](workflow/executor/executor.go)
- [workflow/executor/executor_test.go](workflow/executor/executor_test.go)
- [workflow/util/retry/retry.go](workflow/util/retry/retry.go)
- [workflow/util/retry/retry_test.go](workflow/util/retry/retry_test.go)
- [workflow/validate/validate.go](workflow/validate/validate.go)
- [workflow/validate/validate_dag_test.go](workflow/validate/validate_dag_test.go)
- [workflow/validate/validate_test.go](workflow/validate/validate_test.go)

</details>



## Purpose and Scope

This document details the workflow reconciliation loop, node phase state machine, retry logic, suspension mechanisms, and health checking in Argo Workflows. It explains how the controller continuously evaluates and advances workflow execution, handles failures, and maintains workflow state consistency.

For information about the workflow controller architecture and work queues, see [Workflow Controller](2.2). For details on template execution models, see [Template Execution Models](2.6). For pod creation and management details, see [Workflow Executors](2.4).

## Reconciliation Loop Architecture

The workflow controller operates on a continuous reconciliation loop pattern. The controller watches workflow resources, enqueues them for processing, and repeatedly evaluates each workflow's current state against its desired state.

### Controller Data Flow

```mermaid
graph TB
    WfInformer["wfInformer<br/>(SharedIndexInformer)"]
    WfQueue["wfQueue<br/>(TypedRateLimitingInterface)"]
    RunWorker["runWorker()"]
    ProcessNextItem["processNextWorkflowItem()"]
    WfOpCtx["wfOperationCtx"]
    Operate["operate()"]
    PersistUpdates["persistUpdates()"]
    
    WfInformer -->|"Add/Update/Delete"| WfQueue
    WfQueue -->|"Get()"| RunWorker
    RunWorker --> ProcessNextItem
    ProcessNextItem -->|"newWorkflowOperationCtx()"| WfOpCtx
    WfOpCtx --> Operate
    Operate --> PersistUpdates
    PersistUpdates -->|"Update CRD"| K8sAPI["Kubernetes API"]
    K8sAPI -->|"Watch events"| WfInformer
    PersistUpdates -->|"Requeue if needed"| WfQueue
```

**Sources:** [workflow/controller/controller.go:132-144](), [workflow/controller/operator.go:148-183](), [workflow/controller/operator.go:190-534]()

### Core Components

The `WorkflowController` struct contains the primary controller state:

| Component | Type | Purpose |
|-----------|------|---------|
| `wfInformer` | `cache.SharedIndexInformer` | Watches workflow resources from Kubernetes API [workflow/controller/controller.go:132]() |
| `wfQueue` | `workqueue.TypedRateLimitingInterface[string]` | Queues workflows for processing with rate limiting [workflow/controller/controller.go:144]() |
| `workflowKeyLock` | `syncpkg.KeyLock` | Locks workflows for exclusive modification [workflow/controller/controller.go:147]() |
| `hydrator` | `hydrator.Interface` | Compresses/decompresses large workflow status [workflow/controller/controller.go:150]() |
| `syncManager` | `*sync.Manager` | Manages synchronization locks and semaphores [workflow/controller/controller.go:153]() |

The `wfOperationCtx` struct represents the context for a single workflow reconciliation operation:

| Field | Type | Purpose |
|-------|------|---------|
| `wf` | `*wfv1.Workflow` | Current workflow object being reconciled [workflow/controller/operator.go:76]() |
| `orig` | `*wfv1.Workflow` | Original workflow for creating patches [workflow/controller/operator.go:78]() |
| `updated` | `bool` | Whether workflow needs persistence [workflow/controller/operator.go:81]() |
| `deadline` | `time.Time` | Maximum time for this operation (default 30s) [workflow/controller/operator.go:108]() |
| `activePods` | `int64` | Number of active pods for parallelism control [workflow/controller/operator.go:111]() |
| `workflowDeadline` | `*time.Time` | Workflow-level deadline [workflow/controller/operator.go:114]() |
| `preExecutionNodeStatuses` | `map[string]wfv1.NodeStatus` | Node phases before execution [workflow/controller/operator.go:118]() |

**Sources:** [workflow/controller/controller.go:96-164](), [workflow/controller/operator.go:73-130]()

## Workflow Phase State Machine

Workflows progress through a well-defined set of phases during their lifecycle.

```mermaid
stateDiagram-v2
    [*] --> WorkflowUnknown
    WorkflowUnknown --> WorkflowPending: "Synchronization lock not acquired"
    WorkflowUnknown --> WorkflowRunning: "markWorkflowRunning()"
    
    WorkflowPending --> WorkflowRunning: "Lock acquired"
    WorkflowPending --> WorkflowSucceeded: "Shutdown with terminate strategy"
    
    WorkflowRunning --> WorkflowSucceeded: "All nodes succeeded"
    WorkflowRunning --> WorkflowFailed: "Node failed"
    WorkflowRunning --> WorkflowError: "System error"
    WorkflowRunning --> WorkflowPending: "Lost sync lock"
    
    WorkflowSucceeded --> [*]
    WorkflowFailed --> [*]
    WorkflowError --> [*]
```

### Phase Transitions

| From Phase | To Phase | Trigger | Location |
|-----------|----------|---------|----------|
| `WorkflowUnknown` | `WorkflowRunning` | Initial start, PDB created | [workflow/controller/operator.go:294]() |
| `WorkflowUnknown`/`WorkflowPending` | `WorkflowPending` | Synchronization lock not acquired | [workflow/controller/operator.go:263-273]() |
| `WorkflowPending` | `WorkflowRunning` | PVCs created successfully | [workflow/controller/operator.go:368]() |
| `WorkflowRunning` | `WorkflowSucceeded` | Entrypoint node succeeded | [workflow/controller/operator.go:508]() |
| `WorkflowRunning` | `WorkflowFailed` | Entrypoint node failed | [workflow/controller/operator.go:511]() |
| `WorkflowRunning` | `WorkflowError` | Entrypoint node errored | [workflow/controller/operator.go:513]() |

**Sources:** [workflow/controller/operator.go:286-534](), [workflow/controller/operator.go:393-401]()

## Node Phase State Machine

Individual nodes (representing template executions) progress through their own phase lifecycle.

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Running: "Pod created"
    Pending --> Skipped: "When condition false"
    Pending --> Omitted: "Dependencies skipped"
    
    Running --> Succeeded: "Pod succeeded"
    Running --> Failed: "Pod failed"
    Running --> Error: "System error"
    
    Failed --> Running: "Retry triggered"
    Error --> Running: "Retry triggered"
    
    Succeeded --> [*]
    Failed --> [*]
    Error --> [*]
    Skipped --> [*]
    Omitted --> [*]
```

### Node Phase Characteristics

| Phase | Fulfilled? | Failed? | Description |
|-------|-----------|---------|-------------|
| `NodePending` | No | No | Node initialized but not yet running |
| `NodeRunning` | No | No | Pod is executing |
| `NodeSucceeded` | Yes | No | Execution completed successfully |
| `NodeFailed` | Yes | Yes | Execution failed (exit code ≠ 0) |
| `NodeError` | Yes | Yes | System error occurred |
| `NodeSkipped` | Yes | No | Node skipped due to `when` condition |
| `NodeOmitted` | Yes | No | Node omitted because dependencies skipped |

**Sources:** [workflow/controller/operator.go:393-401](), [workflow/controller/operator.go:116-118]()

## The Reconciliation Process

The `operate()` function is the heart of workflow reconciliation. It is called repeatedly for each workflow until the workflow completes.

```mermaid
graph TB
    Start["operate()"]
    SetExecWf["setExecWorkflow()<br/>Merge WF + WFT + defaults"]
    ResolveArtRepo["Resolve artifact repository"]
    AddGCFinalizer["addArtifactGCFinalizer()"]
    TaskResultRecon["taskResultReconciliation()<br/>Process executor outputs"]
    ArtifactGC["garbageCollectArtifacts()"]
    CheckCompleted["Check completed label"]
    SyncLock["Try acquire synchronization lock"]
    PopulatePreExec["Populate preExecutionNodeStatuses"]
    CheckPhase{"wf.Status.Phase?"}
    CreatePDB["createPDBResource()"]
    MarkRunning["markWorkflowRunning()"]
    PodRecon["podReconciliation()"]
    CheckSuspended{"ShouldSuspend()?"}
    CreatePVCs["createPVCs()"]
    ExecuteTemplate["executeTemplate()<br/>entrypoint"]
    ExecuteLifecycleHook["executeWfLifeCycleHook()"]
    TaskSetRecon["taskSetReconciliation()"]
    CheckFulfilled{"node.Fulfilled()?"}
    ExecuteOnExit["Execute OnExit handler"]
    MarkFinal["Mark workflow final phase"]
    DeletePVCs["deletePVCs()"]
    PersistUpdates["persistUpdates()"]
    End["End"]
    
    Start --> SetExecWf
    SetExecWf --> ResolveArtRepo
    ResolveArtRepo --> AddGCFinalizer
    AddGCFinalizer --> TaskResultRecon
    TaskResultRecon --> ArtifactGC
    ArtifactGC --> CheckCompleted
    CheckCompleted -->|"completed=true"| PersistUpdates
    CheckCompleted -->|"Not completed"| SyncLock
    SyncLock -->|"Not acquired"| PersistUpdates
    SyncLock -->|"Acquired"| PopulatePreExec
    PopulatePreExec --> CheckPhase
    CheckPhase -->|"Unknown"| CreatePDB
    CreatePDB --> MarkRunning
    CheckPhase -->|"Other"| PodRecon
    MarkRunning --> CheckSuspended
    PodRecon --> CheckSuspended
    CheckSuspended -->|"Yes"| PersistUpdates
    CheckSuspended -->|"No"| CreatePVCs
    CreatePVCs --> ExecuteTemplate
    ExecuteTemplate --> ExecuteLifecycleHook
    ExecuteLifecycleHook --> TaskSetRecon
    TaskSetRecon --> CheckFulfilled
    CheckFulfilled -->|"No"| PersistUpdates
    CheckFulfilled -->|"Yes"| ExecuteOnExit
    ExecuteOnExit --> MarkFinal
    MarkFinal --> DeletePVCs
    DeletePVCs --> PersistUpdates
    PersistUpdates --> End
```

### Key Reconciliation Steps

1. **Set Execution Workflow** - Merges workflow spec with WorkflowTemplate and defaults via `setExecWorkflow` [workflow/controller/operator.go:210-216]().
2. **Resolve Artifact Repository** - Determines artifact storage location [workflow/controller/operator.go:218-233]().
3. **Task Result Reconciliation** - Processes outputs from completed pods via `taskResultReconciliation` [workflow/controller/operator.go:238]().
4. **Artifact Garbage Collection** - Deletes old artifacts if configured via `garbageCollectArtifacts` [workflow/controller/operator.go:240-248]().
5. **Synchronization Lock Acquisition** - Attempts to acquire workflow-level locks [workflow/controller/operator.go:254-274]().
6. **Pod Reconciliation** - Updates node status based on pod state via `podReconciliation` [workflow/controller/operator.go:308-327]().
7. **Template Execution** - Executes the entrypoint template via `executeTemplate` [workflow/controller/operator.go:371-391]().
8. **Lifecycle Hooks** - Executes lifecycle hooks if configured via `executeWfLifeCycleHook` [workflow/controller/operator.go:427-439]().
9. **Exit Handler Execution** - Runs OnExit template if defined [workflow/controller/operator.go:446-484]().
10. **Workflow Phase Marking** - Sets final workflow phase [workflow/controller/operator.go:496-519]().

**Sources:** [workflow/controller/operator.go:190-534]()

### Persist Updates

The `persistUpdates()` function saves workflow changes to Kubernetes.

```mermaid
graph TB
    PersistStart["persistUpdates()"]
    CheckUpdated{"updated?"}
    LogChanges["Log changes (diff)"]
    UpdateDuration["UpdateResourceDurations()"]
    UpdateProgress["UpdateProgress()"]
    Dehydrate["Dehydrate()<br/>Compress nodes"]
    ReleaseLocks["Release sync locks if completed"]
    RemoveTaskSets["removeCompletedTaskSetStatus()"]
    Update["wfClient.Update()"]
    CheckError{"Error?"}
    CheckConflict{"Conflict?"}
    CheckTooLarge{"Entity too large?"}
    ReapplyUpdate["reapplyUpdate()"]
    PersistSize["persistWorkflowSizeLimitErr()"]
    RecordEvents["recordNodePhaseChangeEvents()"]
    WriteBackInformer["writeBackToInformer()"]
    CleanupPods["queuePodsForCleanup()"]
    End["End"]
    
    PersistStart --> CheckUpdated
    CheckUpdated -->|"No"| End
    CheckUpdated -->|"Yes"| LogChanges
    LogChanges --> UpdateDuration
    UpdateDuration --> UpdateProgress
    UpdateProgress --> Dehydrate
    Dehydrate --> ReleaseLocks
    ReleaseLocks --> RemoveTaskSets
    RemoveTaskSets --> Update
    Update --> CheckError
    CheckError -->|"No error"| RecordEvents
    CheckError -->|"Error"| CheckTooLarge
    CheckTooLarge -->|"Yes"| PersistSize
    CheckTooLarge -->|"No"| CheckConflict
    CheckConflict -->|"Yes"| ReapplyUpdate
    CheckConflict -->|"No"| End
    ReapplyUpdate --> RecordEvents
    PersistSize --> End
    RecordEvents --> WriteBackInformer
    WriteBackInformer --> CleanupPods
    CleanupPods --> End
```

The `reapplyUpdate()` function handles optimistic locking conflicts by fetching the latest workflow version and applying a JSON patch [workflow/controller/operator.go:878-958]().

**Sources:** [workflow/controller/operator.go:727-829](), [workflow/controller/operator.go:878-958]()

## Pod Reconciliation

Pod reconciliation updates node status based on actual pod state in Kubernetes. The controller lists workflow pods by label and iterates through them to assess their status [workflow/controller/operator.go:308-327]().

### Pod Status Assessment

The controller determines the node phase from pod state:

| Pod Phase | Container States | Node Phase | Notes |
|-----------|-----------------|------------|-------|
| `Pending` | N/A | `NodePending` or `NodeRunning` | Running if all init containers passed |
| `Running` | N/A | `NodeRunning` | Pod executing |
| `Succeeded` | All succeeded | `NodeSucceeded` | Successful completion |
| `Failed` | Any failed | `NodeFailed` or `NodeError` | Error if system failure detected |
| `Unknown` | N/A | `NodeError` | Kubernetes lost track of pod |

**Sources:** [workflow/controller/operator.go:308-327](), [workflow/controller/workflowpod.go:100-108]()

## Retry Logic

The retry mechanism allows failed nodes to be re-executed based on a `RetryStrategy`. The controller uses `processNodeRetries` to evaluate if a retry is necessary [workflow/controller/operator.go:3180-3220]().

### Retry Strategy Configuration

The strategy includes limits, policies, and backoff parameters:

* **Limit**: Maximum number of retry attempts.
* **RetryPolicy**: Controls which phases trigger a retry (`Always`, `OnFailure`, `OnError`, `OnTransientError`).
* **Backoff**: Configuration for exponential backoff between retries.
* **Expression**: A CEL expression that must evaluate to true for a retry to occur.

### Retry Policies

| Policy | Retries On | Description |
|--------|-----------|-------------|
| `Always` | Failed, Error | Retries on any failure or error |
| `OnFailure` | Failed | Only retries on application failures (exit code ≠ 0) |
| `OnError` | Error | Only retries on system errors |
| `OnTransientError` | Error (transient) | Only retries on transient errors matching regex pattern |

**Sources:** [workflow/controller/operator.go:3180-3220](), [workflow/controller/workflowpod.go:78-92]()

## Suspension and Resume

Workflows can be suspended manually or via a `suspend` template. When `ShouldSuspend()` returns true, the reconciliation loop halts further execution [workflow/controller/operator.go:330-333]().

### Suspension Mechanisms

1. **Manual Suspension**: Set `spec.suspend: true` via API or CLI.
2. **Template Suspension**: Use a `suspend` template with an optional `duration`.
3. **Approval Suspension**: A suspend template without duration acts as an approval gate.

**Sources:** [workflow/controller/operator.go:330-333]()

## Deadlines and Timeouts

Argo Workflows enforces multiple levels of timeouts to prevent resource starvation.

| Level | Configuration | Enforcement |
|-------|---------------|-------------|
| **Operation** | `MAX_OPERATION_TIME` | Controller requeues if `operate()` exceeds the limit (default 30s) [workflow/controller/operator.go:149]() |
| **Workflow** | `spec.activeDeadlineSeconds` | Controller terminates workflow if elapsed [workflow/controller/operator.go:607-617]() |
| **Template** | `template.activeDeadlineSeconds` | Applied to pod `activeDeadlineSeconds` [workflow/controller/workflowpod.go:162-164]() |

**Sources:** [workflow/controller/operator.go:149](), [workflow/controller/operator.go:607-617](), [workflow/controller/workflowpod.go:162-164]()

## Health Checking

The controller exposes a `/healthz` endpoint. It considers a workflow "unreconciled" if it is running but hasn't been updated within the expected duration [workflow/controller/controller.go:155-156]().

```mermaid
graph TB
    HealthzReq["GET /healthz"]
    IsLeader{"Leader elected?"}
    CountUnreconciled["Count workflows not reconciled recently"]
    CheckCount{"Count > 0?"}
    Return 200["Return 200 OK"]
    Return 500["Return 500 Error"]
    
    HealthzReq --> IsLeader
    IsLeader -->|"No"| Return 200
    IsLeader -->|"Yes"| CountUnreconciled
    CountUnreconciled --> CheckCount
    CheckCount -->|"No"| Return 200
    CheckCount -->|"Yes"| Return 500
```

**Sources:** [workflow/controller/controller.go:155-164](), [cmd/workflow-controller/main.go:144]()

## Error Handling and Recovery

### Error Types

| Error | Code | Recovery |
|-------|------|----------|
| `ErrDeadlineExceeded` | Timeout | Requeue workflow [workflow/controller/operator.go:134]() |
| `ErrParallelismReached` | Forbidden | Requeue and wait [workflow/controller/operator.go:136]() |
| `ErrMaxDepthExceeded` | Timeout | Fail workflow [workflow/controller/operator.go:141]() |

### Panic Recovery

The `operate()` function uses a `defer` block to recover from panics, ensuring the workflow is marked with an error phase and metrics are recorded [workflow/controller/operator.go:196-206]().

**Sources:** [workflow/controller/operator.go:133-144](), [workflow/controller/operator.go:196-206]()

---

# Page: Artifact System

# Artifact System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [cmd/argoexec/commands/auxiliary.go](cmd/argoexec/commands/auxiliary.go)
- [cmd/argoexec/commands/emissary.go](cmd/argoexec/commands/emissary.go)
- [cmd/argoexec/commands/emissary_link_artifacts_test.go](cmd/argoexec/commands/emissary_link_artifacts_test.go)
- [cmd/argoexec/commands/emissary_read_template_test.go](cmd/argoexec/commands/emissary_read_template_test.go)
- [cmd/argoexec/commands/emissary_ready_test.go](cmd/argoexec/commands/emissary_ready_test.go)
- [cmd/argoexec/commands/emissary_test.go](cmd/argoexec/commands/emissary_test.go)
- [cmd/argoexec/commands/emissary_windows_test.go](cmd/argoexec/commands/emissary_windows_test.go)
- [docs/initless-pod.md](docs/initless-pod.md)
- [docs/parallelism.md](docs/parallelism.md)
- [examples/input-artifact-azure.yaml](examples/input-artifact-azure.yaml)
- [pkg/apiclient/workflow/workflow.go](pkg/apiclient/workflow/workflow.go)
- [pkg/apiclient/workflowtemplate/workflowtemplate.go](pkg/apiclient/workflowtemplate/workflowtemplate.go)
- [server/artifacts/artifact_server.go](server/artifacts/artifact_server.go)
- [server/artifacts/artifact_server_test.go](server/artifacts/artifact_server_test.go)
- [test/e2e/artifacts_test.go](test/e2e/artifacts_test.go)
- [test/e2e/signals_test.go](test/e2e/signals_test.go)
- [test/e2e/testdata/artifactgc/artgc-step-wf-tmpl-no-gc.yaml](test/e2e/testdata/artifactgc/artgc-step-wf-tmpl-no-gc.yaml)
- [test/e2e/testdata/artifactgc/artgc-template-no-gc.yaml](test/e2e/testdata/artifactgc/artgc-template-no-gc.yaml)
- [test/e2e/testdata/signaled-workflow.yaml](test/e2e/testdata/signaled-workflow.yaml)
- [workflow/artifactrepositories/artifactrepositories.go](workflow/artifactrepositories/artifactrepositories.go)
- [workflow/artifactrepositories/artifactrepositories_test.go](workflow/artifactrepositories/artifactrepositories_test.go)
- [workflow/artifacts/artifacts.go](workflow/artifacts/artifacts.go)
- [workflow/artifacts/azure/azure.go](workflow/artifacts/azure/azure.go)
- [workflow/artifacts/azure/azure_test.go](workflow/artifacts/azure/azure_test.go)
- [workflow/artifacts/common/common.go](workflow/artifacts/common/common.go)
- [workflow/artifacts/gcs/gcs.go](workflow/artifacts/gcs/gcs.go)
- [workflow/artifacts/gcs/gcs_test.go](workflow/artifacts/gcs/gcs_test.go)
- [workflow/artifacts/git/git.go](workflow/artifacts/git/git.go)
- [workflow/artifacts/git/git_test.go](workflow/artifacts/git/git_test.go)
- [workflow/artifacts/hdfs/hdfs.go](workflow/artifacts/hdfs/hdfs.go)
- [workflow/artifacts/http/http.go](workflow/artifacts/http/http.go)
- [workflow/artifacts/http/http_test.go](workflow/artifacts/http/http_test.go)
- [workflow/artifacts/logging/driver.go](workflow/artifacts/logging/driver.go)
- [workflow/artifacts/oss/oss.go](workflow/artifacts/oss/oss.go)
- [workflow/artifacts/raw/raw.go](workflow/artifacts/raw/raw.go)
- [workflow/artifacts/raw/raw_test.go](workflow/artifacts/raw/raw_test.go)
- [workflow/artifacts/s3/errors.go](workflow/artifacts/s3/errors.go)
- [workflow/artifacts/s3/errors_test.go](workflow/artifacts/s3/errors_test.go)
- [workflow/artifacts/s3/s3.go](workflow/artifacts/s3/s3.go)
- [workflow/artifacts/s3/s3_test.go](workflow/artifacts/s3/s3_test.go)
- [workflow/controller/artifact_gc.go](workflow/controller/artifact_gc.go)
- [workflow/controller/artifact_gc_test.go](workflow/controller/artifact_gc_test.go)
- [workflow/executor/emissary/emissary.go](workflow/executor/emissary/emissary.go)
- [workflow/sync/multi_throttler.go](workflow/sync/multi_throttler.go)
- [workflow/sync/multi_throttler_test.go](workflow/sync/multi_throttler_test.go)

</details>



The artifact system manages input and output artifacts across multiple storage backends (S3, GCS, Azure, Git, HTTP, HDFS, OSS, Raw). It provides a driver-based architecture with a common interface for loading, saving, and streaming artifacts. The system integrates with the Workflow Executor for artifact operations during pod execution and exposes HTTP APIs via the Argo Server for artifact access and management.

## Core Artifact Types

The `Artifact` struct defines artifact metadata and storage configuration. Key fields include:

| Field | Type | Purpose |
|-------|------|---------|
| `Name` | `string` | Artifact identifier within template |
| `Path` | `string` | Container path for artifact |
| `From` | `string` | Reference to artifact from previous step |
| `ArtifactLocation` | `ArtifactLocation` | Storage backend configuration |
| `ArtifactGC` | `*ArtifactGC` | Garbage collection strategy override |

The `ArtifactLocation` struct provides mutually exclusive storage backend configurations:

```go
type ArtifactLocation struct {
    ArchiveLogs *bool
    S3          *S3Artifact
    Git         *GitArtifact
    HTTP        *HTTPArtifact
    HDFS        *HDFSArtifact
    Raw         *RawArtifact
    OSS         *OSSArtifact
    GCS         *GCSArtifact
    Azure       *AzureArtifact
    Plugin      *PluginArtifact
}
```

Sources: [pkg/apis/workflow/v1alpha1/workflow_types.go:2750-2844](), [pkg/apis/workflow/v1alpha1/workflow_types.go:2864-2920]()

## Architecture Overview

Artifact Architecture: Driver Factory and Storage Backends
```mermaid
graph TB
    subgraph "ArtifactServer (server/artifacts)"
        AS["ArtifactServer"]
        GA["getArtifact()"]
        UIA["UploadInputArtifact()"]
        GAAD["getArtifactAndDriver()"]
    end
    
    subgraph "Driver Factory (workflow/artifacts)"
        NEWDRV["NewDriver()"]
        NEWDRVINT["newDriver()"]
    end
    
    subgraph "Storage Drivers"
        S3DRV["s3.ArtifactDriver"]
        OSSDRV["oss.ArtifactDriver"] 
        GCSDRV["gcs.ArtifactDriver"]
        GITDRV["git.ArtifactDriver"]
        HTTPDRV["http.ArtifactDriver"]
        AZUREDRV["azure.ArtifactDriver"]
        PLGDRV["plugin.ArtifactDriver"]
    end
    
    subgraph "common.ArtifactDriver"
        IFACE["<<interface>>"]
        LOAD["Load()"]
        SAVE["Save()"]
        SAVESTR["SaveStream()"]
        OPENSTR["OpenStream()"]
        DELETE["Delete()"]
    end
    
    AS --> GAAD
    GAAD --> NEWDRV
    NEWDRV --> NEWDRVINT
    
    NEWDRVINT --> S3DRV
    NEWDRVINT --> OSSDRV
    NEWDRVINT --> GCSDRV
    NEWDRVINT --> GITDRV
    NEWDRVINT --> HTTPDRV
    NEWDRVINT --> AZUREDRV
    NEWDRVINT --> PLGDRV
    
    S3DRV -.implements.-> IFACE
    OSSDRV -.implements.-> IFACE
    GCSDRV -.implements.-> IFACE
    GITDRV -.implements.-> IFACE
    HTTPDRV -.implements.-> IFACE
    AZUREDRV -.implements.-> IFACE
    PLGDRV -.implements.-> IFACE
```

The `NewDriver` function in `workflow/artifacts/artifacts.go` inspects the `ArtifactLocation` fields to instantiate the appropriate driver. The `ArtifactServer` uses this factory to service HTTP requests.

Sources: [workflow/artifacts/artifacts.go:29-35](), [server/artifacts/artifact_server.go:39-47]()

## Storage Driver Interface

All drivers implement `common.ArtifactDriver` defined in `workflow/artifacts/common/common.go`:

```go
type ArtifactDriver interface {
    Load(ctx context.Context, artifact *wfv1.Artifact, path string) error
    Save(ctx context.Context, path string, artifact *wfv1.Artifact) error
    SaveStream(ctx context.Context, reader io.Reader, artifact *wfv1.Artifact) error
    OpenStream(ctx context.Context, artifact *wfv1.Artifact) (io.ReadCloser, error)
    Delete(ctx context.Context, artifact *wfv1.Artifact) error
    ListObjects(ctx context.Context, artifact *wfv1.Artifact) ([]string, error)
    IsDirectory(ctx context.Context, artifact *wfv1.Artifact) (bool, error)
}
```

### v4.1 SaveStream Feature
Introduced in v4.1, `SaveStream` allows uploading artifacts directly from an `io.Reader` without requiring the file to be present on the local filesystem. This is used by the Argo Server for the new **Input Artifact Upload** feature.

Sources: [workflow/artifacts/common/common.go:22-30](), [server/artifacts/artifact_server.go:81-129]()

## Artifact Lifecycle and Pod Execution

The artifact system is integrated into the workflow execution lifecycle through the emissary executor.

### Init-less Pod Layout (v4.1)
In v4.1, the `emissary` executor supports an "init-less" pod layout. In this mode, the `supervisor` (replacing the legacy `wait` container) writes the template and the `main` container blocks until the supervisor signals readiness.

Artifact Staging in Emissary
```mermaid
graph TB
    subgraph "cmd/argoexec/commands/emissary.go"
        RUN["runEmissary()"]
        WFREADY["waitForSupervisorReady()"]
        STAGE["stageInputArtifacts()"]
    end
    
    subgraph "workflow/executor/emissary"
        EMIS["Emissary"]
    end
    
    RUN --> WFREADY
    WFREADY --> STAGE
    STAGE --> EMIS
```

Sources: [cmd/argoexec/commands/emissary.go:61-177](), [cmd/argoexec/commands/emissary.go:138-151]()

## Artifact Garbage Collection

Argo Workflows implements a garbage collection (GC) system with configurable strategies.

### GC Strategies
| Strategy | Trigger |
|----------|---------|
| `OnWorkflowCompletion` | Workflow reaches terminal phase |
| `OnWorkflowDeletion` | Workflow resource deleted from cluster |
| `Never` | No automatic deletion (default) |

The controller adds the `workflows.argoproj.io/artifact-gc` finalizer to track GC progress.

Sources: [workflow/controller/artifact_gc.go:31-54](), [workflow/controller/artifact_gc.go:107-122]()

### GC Execution Flow
The controller identifies artifacts to delete via `findArtifactsToGC` and creates Pods to execute the deletions using the appropriate drivers.

Sources: [workflow/controller/artifact_gc.go:127-193]()

## Storage Backend Details

### S3 (AWS/MinIO)
Uses the MinIO Go SDK. Supports `AddressingStyle` (Path vs Virtual Hosted), IAM roles, and server-side encryption.
Sources: [workflow/artifacts/s3/s3.go:121-136](), [workflow/artifacts/s3/s3.go:152-185]()

### OSS (Alibaba Cloud)
Supports Alibaba Cloud credentials chains and SDK-based authentication.
Sources: [workflow/artifacts/oss/oss.go:33-39](), [workflow/artifacts/oss/oss.go:92-125]()

### GCS (Google Cloud Storage)
Supports Service Account keys and Workload Identity.
Sources: [workflow/artifacts/gcs/gcs.go:31-33](), [workflow/artifacts/gcs/gcs.go:76-82]()

### Git
Clones repositories using `go-git`. It is read-only; `Save` and `SaveStream` return `CodeBadRequest`.
Sources: [workflow/artifacts/git/git.go:29-36](), [workflow/artifacts/git/git.go:81-88]()

## v4.0 Artifact Driver Plugins
Plugins allow extending storage backends. The `plugin.ArtifactDriver` proxies requests to external plugin implementations.
Sources: [workflow/artifacts/artifacts.go:17](), [test/e2e/artifacts_test.go:51-63]()

## v4.1 Input Artifact Upload
The `ArtifactServer` now supports uploading input artifacts via `UploadInputArtifact`. This allows users to supply artifact data at runtime via the UI or CLI. The server enforces a hard cap on upload size via `ARGO_SERVER_MAX_ARTIFACT_UPLOAD_BYTES`.

Sources: [server/artifacts/artifact_server.go:81-129](), [server/artifacts/artifact_server.go:143-151]()

---

# Page: Persistence and Archiving

# Persistence and Archiving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/offloading-large-workflows.md](docs/offloading-large-workflows.md)
- [docs/synchronization-config.md](docs/synchronization-config.md)
- [docs/synchronization.md](docs/synchronization.md)
- [docs/workflow-archive.md](docs/workflow-archive.md)
- [persist/sqldb/backfill_nodes.go](persist/sqldb/backfill_nodes.go)
- [persist/sqldb/explosive_offload_node_status_repo.go](persist/sqldb/explosive_offload_node_status_repo.go)
- [persist/sqldb/migrate.go](persist/sqldb/migrate.go)
- [persist/sqldb/mocks/OffloadNodeStatusRepo.go](persist/sqldb/mocks/OffloadNodeStatusRepo.go)
- [persist/sqldb/mocks/WorkflowArchive.go](persist/sqldb/mocks/WorkflowArchive.go)
- [persist/sqldb/null_workflow_archive.go](persist/sqldb/null_workflow_archive.go)
- [persist/sqldb/offload_node_status_repo.go](persist/sqldb/offload_node_status_repo.go)
- [persist/sqldb/selector.go](persist/sqldb/selector.go)
- [persist/sqldb/sqldb.go](persist/sqldb/sqldb.go)
- [persist/sqldb/workflow_archive.go](persist/sqldb/workflow_archive.go)
- [persist/sqldb/workflow_archive_mysql_test.go](persist/sqldb/workflow_archive_mysql_test.go)
- [pkg/apiclient/http1/archived-workflows-service-client.go](pkg/apiclient/http1/archived-workflows-service-client.go)
- [pkg/apiclient/workflowarchive/workflow-archive.pb.go](pkg/apiclient/workflowarchive/workflow-archive.pb.go)
- [pkg/apiclient/workflowarchive/workflow-archive.pb.gw.go](pkg/apiclient/workflowarchive/workflow-archive.pb.gw.go)
- [pkg/apiclient/workflowarchive/workflow-archive.proto](pkg/apiclient/workflowarchive/workflow-archive.proto)
- [sdks/java/client/docs/ArchivedWorkflowServiceApi.md](sdks/java/client/docs/ArchivedWorkflowServiceApi.md)
- [server/utils/list_options.go](server/utils/list_options.go)
- [server/utils/list_options_test.go](server/utils/list_options_test.go)
- [server/workflow/store/lister.go](server/workflow/store/lister.go)
- [server/workflow/store/sqlite_store.go](server/workflow/store/sqlite_store.go)
- [server/workflow/store/sqlite_store_test.go](server/workflow/store/sqlite_store_test.go)
- [server/workflowarchive/archived_workflow_server.go](server/workflowarchive/archived_workflow_server.go)
- [server/workflowarchive/archived_workflow_server_test.go](server/workflowarchive/archived_workflow_server_test.go)
- [test/e2e/fixtures/persistence.go](test/e2e/fixtures/persistence.go)
- [util/file/fileutil.go](util/file/fileutil.go)
- [util/file/fileutil_test.go](util/file/fileutil_test.go)
- [util/sqldb/mysql_test_helper.go](util/sqldb/mysql_test_helper.go)
- [workflow/controller/estimation/estimator_factory.go](workflow/controller/estimation/estimator_factory.go)
- [workflow/controller/estimation/estimator_factory_test.go](workflow/controller/estimation/estimator_factory_test.go)
- [workflow/controller/indexes/uid_index.go](workflow/controller/indexes/uid_index.go)
- [workflow/packer/packer_test.go](workflow/packer/packer_test.go)

</details>



This page documents the technical implementation of workflow persistence, node status offloading, and archival in Argo Workflows. It details how the system bridges the gap between Kubernetes-native storage (etcd) and external relational databases (PostgreSQL/MySQL/MariaDB).

## Architecture Overview

Argo Workflows uses a hybrid storage model. While active workflow metadata resides in Kubernetes Custom Resources, large status data and long-term history are managed via the `Persistence` subsystem.

### System Interaction Diagram

```mermaid
graph TD
    subgraph "Kubernetes Layer"
        WF_CRD["Workflow CRD (etcd)"]
    end

    subgraph "Workflow Controller [workflow/controller]"
        OPERATOR["Operator Logic"]
        HYDRATOR["Hydrator [workflow/hydrator]"]
        ARCHIVER["Archive Worker"]
    end

    subgraph "Persistence Layer [persist/sqldb]"
        REPO_OFFLOAD["OffloadNodeStatusRepo [persist/sqldb/offload_node_status_repo.go]"]
        REPO_ARCHIVE["WorkflowArchive [persist/sqldb/workflow_archive.go]"]
        SESSION["SessionProxy [util/sqldb/session_proxy.go]"]
    end

    subgraph "External DB (Postgres/MySQL)"
        TBL_OFFLOAD["argo_workflows (Nodes)"]
        TBL_ARCHIVE["argo_archived_workflows"]
        TBL_LABELS["argo_archived_workflows_labels"]
    end

    WF_CRD <--> OPERATOR
    OPERATOR <--> HYDRATOR
    HYDRATOR <--> REPO_OFFLOAD
    OPERATOR --> ARCHIVER
    ARCHIVER --> REPO_ARCHIVE
    REPO_OFFLOAD --> SESSION
    REPO_ARCHIVE --> SESSION
    SESSION --> TBL_OFFLOAD
    SESSION --> TBL_ARCHIVE
    SESSION --> TBL_LABELS
```
**Sources:** [persist/sqldb/workflow_archive.go:93-108](), [server/workflowarchive/archived_workflow_server.go:32-37](), [test/e2e/fixtures/persistence.go:15-19]()

---

## Node Status Offloading (Hydration/Dehydration)

Kubernetes etcd has a 1MB limit per resource. Large workflows with thousands of nodes often exceed this. Argo solves this by "dehydrating" the `status.nodes` field into an external database.

### Implementation Details
The `OffloadNodeStatusRepo` interface in `persist/sqldb/offload_node_status_repo.go` is responsible for moving data between the Workflow object and the database.

1.  **Dehydration**: Before saving a Workflow to the Kubernetes API, the controller checks if the node status is too large. If offloading is enabled, it calls `Save()`. The system generates a version hash using FNV-1a to ensure data integrity [persist/sqldb/offload_node_status_repo.go:63-72]().
2.  **Hydration**: When the controller or server reads a Workflow, it checks if it has offloaded nodes. It calls `Get()` to fetch the JSON node map and populate the Workflow object [persist/sqldb/offload_node_status_repo.go:124-150]().

### Database Schema (Offload)
The table `argo_workflows` (default name) stores the offloaded nodes:
- `clustername`: Name of the K8s cluster [persist/sqldb/offload_node_status_repo.go:44]().
- `uid`: The Workflow UID [persist/sqldb/offload_node_status_repo.go:22]().
- `version`: A content hash of the node status [persist/sqldb/offload_node_status_repo.go:23]().
- `nodes`: The JSON-encoded `map[string]NodeStatus` [persist/sqldb/offload_node_status_repo.go:47]().

**Sources:** [persist/sqldb/offload_node_status_repo.go:21-48](), [persist/sqldb/migrate.go:17-27](), [docs/workflow-archive.md:59-60]()

---

## Workflow Archiving

The Workflow Archive provides long-term storage for completed workflows, allowing them to be deleted from the Kubernetes cluster while remaining accessible via the Argo UI/CLI.

### Data Flow
Archiving is handled by the `workflowArchive` implementation.

1.  **Persistence**: The `ArchiveWorkflow` function marshals the entire Workflow object into JSON and inserts it into the `argo_archived_workflows` table [persist/sqldb/workflow_archive.go:110-148]().
2.  **Label Indexing**: To support high-performance filtering, labels are extracted and stored in a normalized table `argo_archived_workflows_labels` [persist/sqldb/workflow_archive.go:150-173]().
3.  **Postgres Null Handling**: For PostgreSQL backends, the system replaces `\u0000` characters in the JSON with a replacement string to avoid database errors [persist/sqldb/workflow_archive.go:118-120]().

### Archive Data Flow Diagram

```mermaid
sequenceDiagram
    participant C as Controller
    participant W as workflowArchive [persist/sqldb/workflow_archive.go]
    participant DB as SQL Database

    C->>W: ArchiveWorkflow(ctx, wf)
    activate W
    W->>W: json.Marshal(wf)
    Note over W: Handle Postgres Nulls if needed
    W->>DB: DELETE FROM argo_archived_workflows WHERE uid=...
    W->>DB: INSERT INTO argo_archived_workflows (metadata, workflow)
    loop Every Label
        W->>DB: INSERT INTO argo_archived_workflows_labels (key, value)
    end
    W-->>C: Success
    deactivate W
```
**Sources:** [persist/sqldb/workflow_archive.go:110-176](), [docs/workflow-archive.md:5-13]()

### The Archived Workflow Server
The `archivedWorkflowServer` in `server/workflowarchive/archived_workflow_server.go` implements the API for the UI and CLI.

| Function | Code Entity | Purpose |
| :--- | :--- | :--- |
| List | `ListArchivedWorkflows` | Queries DB with filters/pagination using `sutils.ListOptions` [server/workflowarchive/archived_workflow_server.go:44-50](). |
| Get | `GetArchivedWorkflow` | Retrieves full JSON and hydrates offloaded nodes [server/workflowarchive/archived_workflow_server.go:107-124](). |
| Delete | `DeleteArchivedWorkflow` | Removes records from archive and label tables [server/workflowarchive/archived_workflow_server.go:126-152](). |

**Sources:** [server/workflowarchive/archived_workflow_server.go:44-152](), [persist/sqldb/workflow_archive.go:76-91]()

---

## Authentication and Security

### IAM-based Authentication
As of v4.1, the controller supports short-lived cloud IAM tokens for PostgreSQL to avoid static passwords [docs/workflow-archive.md:52-59]().

- **Azure**: Uses Microsoft Entra ID via `azureToken` configuration [docs/workflow-archive.md:63-78]().
- **AWS**: Uses RDS IAM authentication via `awsRDSToken` [docs/workflow-archive.md:85-100]().

**Sources:** [docs/workflow-archive.md:52-105]()

---

## Schema and Migrations

Argo manages its own SQL schema using a custom migration engine defined in `persist/sqldb/migrate.go`.

### Key Tables
- `argo_archived_workflows`: Primary storage for archived JSON [persist/sqldb/workflow_archive.go:29]().
- `argo_archived_workflows_labels`: Indexed labels for searching [persist/sqldb/workflow_archive.go:30]().
- `schema_history`: Tracks the current migration version [persist/sqldb/migrate.go:12]().

### Migration Logic
The `MigrateChanges` function defines a sequence of `sqldb.Change` objects. It handles database-specific syntax for PostgreSQL and MySQL/MariaDB.

```go
// Example of database-specific migration logic in persist/sqldb/migrate.go
sqldb.ByType(dbType, sqldb.TypedChanges{
    sqldb.MySQL:    sqldb.AnsiSQLChange(`alter table argo_archived_workflows change column id uid varchar(128)`),
    sqldb.Postgres: sqldb.AnsiSQLChange(`alter table argo_archived_workflows rename column id to uid`),
})
```
**Sources:** [persist/sqldb/migrate.go:15-100](), [docs/workflow-archive.md:112-123]()

---

## Disaster Recovery and TTL

### Archive Garbage Collection
To prevent unbounded database growth, the controller runs a background process to delete expired archives.
- **TTL**: Configured via `persistence.archiveTTL` [docs/workflow-archive.md:138-140]().
- **Function**: `DeleteExpiredWorkflows(ctx, ttl)` calculates the cutoff based on the `finishedat` column [persist/sqldb/workflow_archive.go:87]().

### Compression
Argo can compress workflow data before persistence. Supported algorithms include `gzip` (default), `zstd`, and `brotli` [util/file/fileutil.go:40-43]().
- **Configuration**: Set via `WORKFLOW_COMPRESSION_ALGORITHM` environment variable [util/file/fileutil.go:40]().
- **Level**: Configured via `WORKFLOW_COMPRESSION_LEVEL` [util/file/fileutil.go:48]().

**Sources:** [persist/sqldb/workflow_archive.go:87](), [docs/workflow-archive.md:131-145](), [util/file/fileutil.go:159-195]()

---

# Page: Synchronization

# Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/offloading-large-workflows.md](docs/offloading-large-workflows.md)
- [docs/synchronization-config.md](docs/synchronization-config.md)
- [docs/synchronization.md](docs/synchronization.md)
- [docs/workflow-archive.md](docs/workflow-archive.md)
- [persist/sqldb/workflow_archive_mysql_test.go](persist/sqldb/workflow_archive_mysql_test.go)
- [util/file/fileutil.go](util/file/fileutil.go)
- [util/file/fileutil_test.go](util/file/fileutil_test.go)
- [util/sqldb/mysql_test_helper.go](util/sqldb/mysql_test_helper.go)
- [workflow/controller/operator_concurrency_test.go](workflow/controller/operator_concurrency_test.go)
- [workflow/packer/packer_test.go](workflow/packer/packer_test.go)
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

</details>



The Synchronization subsystem in Argo Workflows provides mechanisms to control the concurrency of Workflows and Templates. It ensures that critical sections or resource-intensive tasks do not exceed defined limits, supporting both local (controller-specific) and distributed (cross-cluster/multi-controller) locking strategies [docs/synchronization.md:1-13]().

## System Architecture

Synchronization is managed by the `SyncManager`, which orchestrates the lifecycle of locks, including acquisition, re-acquisition during controller restarts, and release upon completion [workflow/sync/sync_manager.go:32-43]().

### Synchronization Workflow

The following diagram illustrates the interaction between the Workflow Controller, the `SyncManager`, and the underlying lock implementations.

**Synchronization Component Interaction**
```mermaid
graph TD
    subgraph "Controller Layer"
        WFC["WorkflowController"]
        OP["Operator Logic"]
    end

    subgraph "Sync Subsystem"
        SM["sync.Manager"]
        PQ["priorityQueue"]
        SEM["prioritySemaphore"]
        DB_SEM["databaseSemaphore"]
    end

    subgraph "Persistence Layer"
        CM["ConfigMap (K8s API)"]
        DB["SQL Database (sync_limit table)"]
    end

    WFC -->|"Initialize"| SM
    OP -->|"TryAcquire"| SM
    SM -->|"GetSyncLimit"| CM
    SM -->|"SyncQueries"| DB
    SM -->|"add"| PQ
    SM -->|"acquire"| SEM
    SM -->|"acquire"| DB_SEM
```
**Sources:** [workflow/sync/sync_manager.go:32-43](), [workflow/sync/semaphore.go:15-23](), [workflow/sync/database_semaphore.go:14-23](), [docs/synchronization.md:66-74]()

---

## Lock Types and Implementation

Argo Workflows supports two primary lock primitives: **Mutexes** (binary locks) and **Semaphores** (n-resource locks). These can be backed by different providers.

### 1. Local Locks (ConfigMap-backed)
Local locks are managed in-memory by a single controller. For semaphores, the concurrency limit is defined in a Kubernetes `ConfigMap` [docs/synchronization.md:15-20]().

*   **Mechanism**: The `SyncManager` uses a `GetSyncLimit` function to fetch limits. For local semaphores, this is typically a ConfigMap lookup [workflow/sync/sync_manager.go:36](). If the limit changes, the manager uses `resize()` on the `prioritySemaphore` to adjust the available slots in the `sema.Weighted` implementation [workflow/sync/semaphore.go:89-104]().
*   **Scope**: Typically scoped to the namespace of the Workflow, but can be cross-namespace if the controller has appropriate RBAC permissions [docs/synchronization.md:183-190]().

### 2. Database-backed Locks (Cross-Cluster)
Introduced to support multi-controller and cross-cluster synchronization, these locks use an external SQL database (PostgreSQL, MySQL, or MariaDB) as the source of truth [docs/synchronization.md:66-72]().

*   **Heartbeat**: Controllers maintain a heartbeat via `dbControllerHeartbeat` to ensure that locks held by crashed controllers can be eventually released [workflow/sync/sync_manager.go:103]().
*   **Limit Table**: The `sync_limit` table stores the maximum allowed concurrency for a given lock name [docs/synchronization.md:105-111]().
*   **IAM Authentication**: As of v4.1, database connections can use AWS RDS IAM or Azure Entra ID tokens instead of static passwords [docs/workflow-archive.md:50-105]().

| Lock Feature | Local (ConfigMap) | Database-backed |
| :--- | :--- | :--- |
| **Storage** | Controller Memory / K8s API | SQL DB (`sync_limit` table) |
| **Scalability** | Single Controller | Multi-Cluster / Multi-Controller |
| **Configuration** | `configMapKeyRef` | `database: true` |
| **Limit Source** | ConfigMap Data | `SyncQueries.GetSemaphoreLimit` |

**Sources:** [docs/synchronization.md:15-103](), [workflow/sync/sync_manager.go:83-99](), [workflow/sync/semaphore.go:89-104](), [workflow/sync/database_semaphore.go:58-71]()

---

## The Sync Manager Lifecycle

The `Manager` struct in `workflow/sync/sync_manager.go` is the central entity for all synchronization operations.

### Key Functions and Entities

| Entity | Function/Role | Reference |
| :--- | :--- | :--- |
| `NewLockManager` | Constructor that initializes the manager and sets up `sessionProxy` for DB connections. | [workflow/sync/sync_manager.go:63-73]() |
| `priorityQueue` | Maintains a list of `item` structs waiting for a lock, ordered by priority and creation time. | [workflow/sync/semaphore.go:35](), [workflow/sync/semaphore.go:153-164]() |
| `reacquire` | Re-establishes locks in-memory during controller startup based on existing Workflow status. | [workflow/sync/semaphore.go:190-197]() |
| `CheckWorkflowExistence` | Background process that releases locks held by Workflows that no longer exist in the cluster. | [workflow/sync/sync_manager.go:119-151]() |

### Data Flow: Acquiring a Lock

**Lock Acquisition Logic**
```mermaid
sequenceDiagram
    participant WFC as WorkflowController
    participant SM as sync.Manager
    participant SEM as prioritySemaphore
    participant K8s as Kubernetes API

    WFC->>SM: TryAcquire(wf, nodeID, syncSpec)
    SM->>SEM: getLimit(ctx)
    SEM->>K8s: Get ConfigMap (via limitGetter)
    K8s-->>SEM: Limit Value
    SEM-->>SM: Available Slots
    alt Slots Available
        SM->>SEM: acquire(holderKey)
        SEM-->>WFC: status=true (Lock Granted)
    else No Slots
        SM->>SEM: addToQueue(holderKey, priority, time)
        SEM-->>WFC: status=false (Wait in Pending)
    end
```
**Sources:** [workflow/sync/sync_manager.go:107-151](), [workflow/sync/semaphore.go:173-179](), [workflow/sync/semaphore.go:210-216]()

---

## Configuration

Synchronization behavior is configured globally in the `workflow-controller-configmap` [workflow/sync/sync_manager.go:18]().

### ConfigMap Schema
*   **`semaphoreLimitCacheSeconds`**: Duration to cache the limit from ConfigMaps or DB to reduce API/DB pressure [workflow/sync/sync_manager.go:77-79]().
*   **`pollSeconds`**: Interval for the `backgroundNotifier` to check for pending workflows that can now run [workflow/sync/sync_manager.go:102]().
*   **`heartbeatSeconds`**: Frequency of controller heartbeats to the database [workflow/sync/sync_manager.go:103]().

**Sources:** [workflow/sync/sync_manager.go:76-86](), [workflow/sync/sync_manager.go:101-105](), [docs/synchronization.md:188-195]()

---

## Implementation Details: Holder Keys

The system uses "Holder Keys" to track which entity owns a lock. These keys are versioned to ensure backward compatibility [workflow/sync/sync_manager.go:153-181]().

*   **Workflow Level**: Represents a lock on the entire workflow. Format is `namespace/workflowName`.
*   **Template Level**: Represents a lock on a specific node/step. Format is `namespace/workflowName/nodeID`.

When the controller restarts, it reads the `status.synchronization` field from the Workflow CRD and calls `reacquire()` to rebuild the `syncLockMap` state. The `reacquire` function is designed to ignore the limit to ensure that already-held locks are respected even if the limit was lowered while the controller was offline [workflow/sync/semaphore.go:190-197]().

**Sources:** [workflow/sync/sync_manager.go:153-181](), [workflow/sync/semaphore.go:142-150](), [workflow/sync/semaphore.go:190-197]()

---

# Page: User Guide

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [docs/assets/videos.png](docs/assets/videos.png)
- [docs/crd-installer.md](docs/crd-installer.md)
- [docs/high-availability.md](docs/high-availability.md)
- [docs/installation.md](docs/installation.md)
- [docs/kubectl.md](docs/kubectl.md)
- [docs/quick-start.md](docs/quick-start.md)
- [docs/training.md](docs/training.md)
- [docs/walk-through/argo-cli.md](docs/walk-through/argo-cli.md)
- [examples/coinflip.yaml](examples/coinflip.yaml)
- [examples/dag-coinflip.yaml](examples/dag-coinflip.yaml)
- [examples/dag-diamond-steps.yaml](examples/dag-diamond-steps.yaml)
- [examples/dag-diamond.yaml](examples/dag-diamond.yaml)
- [examples/dag-multiroot.yaml](examples/dag-multiroot.yaml)
- [examples/dag-nested.yaml](examples/dag-nested.yaml)
- [examples/dag-targets.yaml](examples/dag-targets.yaml)
- [examples/hello-world.yaml](examples/hello-world.yaml)
- [examples/resubmit.yaml](examples/resubmit.yaml)
- [manifests/README.md](manifests/README.md)
- [manifests/quick-start-minimal.yaml](manifests/quick-start-minimal.yaml)
- [manifests/quick-start-mysql.yaml](manifests/quick-start-mysql.yaml)
- [manifests/quick-start-postgres.yaml](manifests/quick-start-postgres.yaml)
- [test/e2e/expectedfailures/dag-fail.yaml](test/e2e/expectedfailures/dag-fail.yaml)
- [test/e2e/functional/dag-targets-input-param.yaml](test/e2e/functional/dag-targets-input-param.yaml)
- [test/e2e/functional/dag-targets.yaml](test/e2e/functional/dag-targets.yaml)

</details>



This page provides a quick start guide for installing Argo Workflows and submitting your first workflow. It covers the installation process, verification steps, and basic workflow submission to familiarize you with core concepts.

---

## Prerequisites

Argo Workflows requires a Kubernetes cluster. For quick testing, local clusters such as **minikube**, **kind**, **k3s/k3d**, or **Docker Desktop** are supported [docs/quick-start.md:7-15]().

**Required:**
- Kubernetes cluster [docs/quick-start.md:9]()
- `kubectl` configured to access your cluster [docs/quick-start.md:9]()
- Cluster permissions to create namespaces, CRDs, and RBAC resources.

---

## Installation Options

Argo Workflows provides different installation manifests depending on your requirements. The manifests include the core Custom Resource Definitions (CRDs) such as `clusterworkflowtemplates.argoproj.io` [manifests/quick-start-minimal.yaml:5]().

### Installation Architecture

Title: "Argo Workflows Installation Components"
```mermaid
graph TB
    subgraph "Installation Components"
        CRDs["Custom Resource Definitions<br/>Workflow, WorkflowTemplate<br/>ClusterWorkflowTemplate<br/>CronWorkflow"]
        
        subgraph "Namespace: argo"
            WFC["workflow-controller<br/>Deployment"]
            Server["argo-server<br/>Deployment"]
            RBAC["RBAC Resources<br/>ServiceAccounts<br/>Roles/ClusterRoles"]
        end
        
        subgraph "Optional: Database"
            DB["PostgreSQL/MySQL<br/>StatefulSet + Service"]
        end
    end
    
    Install["kubectl apply -f<br/>quick-start-*.yaml"] --> CRDs
    Install --> WFC
    Install --> Server
    Install --> RBAC
    Install -.->|postgres/mysql variant| DB
    
    WFC -->|"reconciles"| CRDs
    Server -->|"queries"| DB
```

**Sources:** [docs/quick-start.md:21-35](), [docs/installation.md:3-42](), [manifests/quick-start-postgres.yaml:1-23]()

### Quick Start Installation

To install a non-production version of Argo Workflows, specify the version and apply the manifest:

```bash
ARGO_WORKFLOWS_VERSION="vX.Y.Z"
kubectl create namespace argo
kubectl apply --server-side -n argo -f "https://github.com/argoproj/argo-workflows/releases/download/${ARGO_WORKFLOWS_VERSION}/quick-start-minimal.yaml"
```

**Note:** As of version 4.0, manifests must be applied using `--server-side` to accommodate full CRD validation information and bypass Kubernetes size limits [docs/installation.md:24-30]().

### Installation Scopes

Argo can be installed in three primary modes:
*   **Cluster Install**: Watches and executes workflows in all namespaces (default) [docs/installation.md:41]().
*   **Namespace Install**: Executes workflows only in the namespace it is installed in (typically `argo`) [docs/installation.md:42]().
*   **Managed Namespace Install**: Executes workflows in a separate namespace from the one it is installed in [docs/installation.md:43]().

---

## Installing the Argo CLI

The Argo CLI is the primary tool for interacting with the workflow engine [docs/quick-start.md:39](). It allows for subcommands like `submit`, `list`, `get`, and `logs` [docs/quick-start.md:46-74]().

---

## Submitting Your First Workflow

### Workflow Submission Flow

The following diagram bridges the user's intent to the internal code execution flow.

Title: "Workflow Submission to Execution Path"
```mermaid
graph LR
    subgraph "User Space"
        CLI["argo submit<br/>CLI Command"]
        YAML["hello-world.yaml<br/>Workflow CRD"]
    end
    
    subgraph "Kubernetes Control Plane"
        APIServer["kube-apiserver"]
        ETCD["etcd<br/>Resource Storage"]
    end
    
    subgraph "Controller Logic (Code Entity Space)"
        WFC["WorkflowController<br/>(workflow-controller)"]
        Informer["WorkflowInformer<br/>(List/Watch)"]
        Operator["operator.go<br/>(Reconcile Loop)"]
    end
    
    CLI --> YAML
    YAML --> APIServer
    APIServer --> ETCD
    ETCD --> Informer
    Informer --> WFC
    WFC --> Operator
    Operator -->|"Creates Pod"| APIServer
```

**Sources:** [docs/quick-start.md:43-47](), [examples/hello-world.yaml:1-17]()

### Hello World Example

Create a workflow using the `hello-world.yaml` template:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Workflow
metadata:
  generateName: hello-world-
spec:
  entrypoint: hello-world
  templates:
  - name: hello-world
    container:
      image: busybox
      command: [echo]
      args: ["hello world"]
```

Submit via the CLI:

```bash
# Submit and watch progress
argo submit -n argo --watch https://raw.githubusercontent.com/argoproj/argo-workflows/main/examples/hello-world.yaml
```

**Sources:** [examples/hello-world.yaml:1-17](), [docs/quick-start.md:45-50]()

### Basic Operations

*   **List Workflows**: `argo list -n argo` [docs/quick-start.md:55]()
*   **Get Details**: `argo get -n argo @latest` [docs/quick-start.md:66]()
*   **View Logs**: `argo logs -n argo @latest` [docs/quick-start.md:74]()

---

## Accessing the Web UI

The Web UI provides a graphical interface for workflow management.

1.  **Port-Forwarding**:
    ```bash
    kubectl -n argo port-forward service/argo-server 2746:2746
    ```
    *Note: If using Helm, the service name may be `argo-workflows-server` [docs/quick-start.md:86]().*
2.  **Access**: Navigate to `https://localhost:2746` [docs/quick-start.md:88]().
    *   **Note**: Use `https`. Self-signed certificates will trigger a browser TLS warning [docs/quick-start.md:89-90]().

**Sources:** [docs/quick-start.md:77-92]()

---

## Core Concepts

### High Availability (HA)
*   **Workflow Controller**: Can run multiple replicas with **Leader Election** enabled [docs/high-availability.md:41-42](). If disabled via `LEADER_ELECTION_DISABLE=true`, the deployment must use the `Recreate` strategy to avoid clobbering workflow status updates during rollouts [docs/high-availability.md:16-34]().
*   **Argo Server**: Horizontally scalable and can be load-balanced. A minimum of two replicas is recommended for HA [docs/high-availability.md:62-65]().

### Orchestration Models
Argo supports complex orchestration including:
*   **Steps**: Sequential execution of templates [examples/coinflip.yaml:17-18]().
*   **DAGs**: Directed Acyclic Graphs where tasks define dependencies via `depends` [examples/dag-coinflip.yaml:14-26]().
*   **Conditionals**: Using `when` expressions based on previous step results [examples/coinflip.yaml:22-25]().
*   **Scripts**: Templates that execute source code directly (e.g., Python) [examples/coinflip.yaml:27-34]().

**Sources:** [docs/high-availability.md:1-65](), [examples/coinflip.yaml:1-46](), [examples/dag-coinflip.yaml:1-52]()

---

## Next Steps
*   For hands-on browser-based training, visit the [Killercoda course](https://killercoda.com/argoproj/course/argo-workflows/) [docs/training.md:10-11]().
*   Review the [examples directory](https://github.com/argoproj/argo-workflows/tree/main/examples) for advanced patterns like DAGs and synchronization.

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/argo/commands/archive/delete.go](cmd/argo/commands/archive/delete.go)
- [cmd/argo/commands/archive/get.go](cmd/argo/commands/archive/get.go)
- [cmd/argo/commands/archive/list.go](cmd/argo/commands/archive/list.go)
- [cmd/argo/commands/clustertemplate/lint.go](cmd/argo/commands/clustertemplate/lint.go)
- [cmd/argo/commands/completion.go](cmd/argo/commands/completion.go)
- [cmd/argo/commands/cron/lint.go](cmd/argo/commands/cron/lint.go)
- [cmd/argo/commands/delete.go](cmd/argo/commands/delete.go)
- [cmd/argo/commands/get.go](cmd/argo/commands/get.go)
- [cmd/argo/commands/lint.go](cmd/argo/commands/lint.go)
- [cmd/argo/commands/list.go](cmd/argo/commands/list.go)
- [cmd/argo/commands/logs.go](cmd/argo/commands/logs.go)
- [cmd/argo/commands/resubmit.go](cmd/argo/commands/resubmit.go)
- [cmd/argo/commands/resume.go](cmd/argo/commands/resume.go)
- [cmd/argo/commands/retry.go](cmd/argo/commands/retry.go)
- [cmd/argo/commands/root.go](cmd/argo/commands/root.go)
- [cmd/argo/commands/stop.go](cmd/argo/commands/stop.go)
- [cmd/argo/commands/submit.go](cmd/argo/commands/submit.go)
- [cmd/argo/commands/suspend.go](cmd/argo/commands/suspend.go)
- [cmd/argo/commands/template/lint.go](cmd/argo/commands/template/lint.go)
- [cmd/argo/commands/terminate.go](cmd/argo/commands/terminate.go)
- [cmd/argo/commands/wait.go](cmd/argo/commands/wait.go)
- [cmd/argo/commands/watch.go](cmd/argo/commands/watch.go)
- [cmd/argo/lint/formatter_pretty.go](cmd/argo/lint/formatter_pretty.go)
- [cmd/argo/lint/formatter_pretty_test.go](cmd/argo/lint/formatter_pretty_test.go)
- [cmd/argo/lint/formatter_simple.go](cmd/argo/lint/formatter_simple.go)
- [cmd/argo/lint/formatter_simple_test.go](cmd/argo/lint/formatter_simple_test.go)
- [cmd/argo/lint/lint.go](cmd/argo/lint/lint.go)
- [cmd/argo/lint/lint_test.go](cmd/argo/lint/lint_test.go)
- [docs/cli/argo.md](docs/cli/argo.md)
- [docs/cli/argo_archive.md](docs/cli/argo_archive.md)
- [docs/cli/argo_archive_delete.md](docs/cli/argo_archive_delete.md)
- [docs/cli/argo_archive_get.md](docs/cli/argo_archive_get.md)
- [docs/cli/argo_archive_list.md](docs/cli/argo_archive_list.md)
- [docs/cli/argo_auth.md](docs/cli/argo_auth.md)
- [docs/cli/argo_auth_token.md](docs/cli/argo_auth_token.md)
- [docs/cli/argo_cluster-template_lint.md](docs/cli/argo_cluster-template_lint.md)
- [docs/cli/argo_completion.md](docs/cli/argo_completion.md)
- [docs/cli/argo_cron.md](docs/cli/argo_cron.md)
- [docs/cli/argo_cron_create.md](docs/cli/argo_cron_create.md)
- [docs/cli/argo_cron_delete.md](docs/cli/argo_cron_delete.md)
- [docs/cli/argo_cron_get.md](docs/cli/argo_cron_get.md)
- [docs/cli/argo_cron_lint.md](docs/cli/argo_cron_lint.md)
- [docs/cli/argo_cron_list.md](docs/cli/argo_cron_list.md)
- [docs/cli/argo_cron_resume.md](docs/cli/argo_cron_resume.md)
- [docs/cli/argo_cron_suspend.md](docs/cli/argo_cron_suspend.md)
- [docs/cli/argo_delete.md](docs/cli/argo_delete.md)
- [docs/cli/argo_lint.md](docs/cli/argo_lint.md)
- [docs/cli/argo_list.md](docs/cli/argo_list.md)
- [docs/cli/argo_resubmit.md](docs/cli/argo_resubmit.md)
- [docs/cli/argo_resume.md](docs/cli/argo_resume.md)
- [docs/cli/argo_retry.md](docs/cli/argo_retry.md)
- [docs/cli/argo_stop.md](docs/cli/argo_stop.md)
- [docs/cli/argo_suspend.md](docs/cli/argo_suspend.md)
- [docs/cli/argo_template_lint.md](docs/cli/argo_template_lint.md)
- [docs/cli/argo_terminate.md](docs/cli/argo_terminate.md)
- [docs/cli/argo_version.md](docs/cli/argo_version.md)

</details>



This document provides a comprehensive reference for the Argo Workflows command-line interface (CLI). The CLI allows users to submit, manage, monitor, and control workflows from the terminal.

## Overview

The Argo CLI is the primary tool for interacting with Argo Workflows. As of v4.0, it continues to support multiple communication modes including direct Kubernetes API access and Argo Server (gRPC/HTTP1) modes [cmd/argo/commands/root.go:40-93]().

### CLI Architecture

```mermaid
flowchart TD
    User(["User"]) -->|"executes commands"| CLI["argo CLI"]
    CLI -->|"connects to"| Server["Argo Server"]
    CLI -->|"can use"| K8sAPI["Kubernetes API directly"]
    Server -->|"manages"| K8sAPI
    K8sAPI -->|"creates/updates"| WF[("Workflow CRDs")]
    WF -->|"watched by"| Controller["Workflow Controller"]
    Controller -->|"creates/manages"| Pods["Workflow Pods"]
```

Sources: [cmd/argo/commands/root.go:34-93](), [cmd/argo/commands/client/client.go]()

### Command Structure

The CLI is built using the `cobra` library, with commands defined in `cmd/argo/commands/` [cmd/argo/commands/root.go:8-25]().

```mermaid
flowchart LR
    argo["argo"] --> submit["submit"]
    argo --> list["list"]
    argo --> get["get"]
    argo --> logs["logs"]
    argo --> wait["wait"]
    argo --> watch["watch"]
    argo --> retry["retry"]
    argo --> resubmit["resubmit"]
    argo --> suspend["suspend"]
    argo --> resume["resume"]
    argo --> delete["delete"]
    argo --> stop["stop"]
    argo --> convert["convert (v4.0)"]
    argo --> lint["lint"]
```

Sources: [cmd/argo/commands/root.go:98-125]()

## Global Options

The CLI uses `viper` to bind flags to environment variables prefixed with `ARGO_` [cmd/argo/commands/root.go:172-174]().

| Option | Environment Variable | Description |
|--------|----------------------|-------------|
| `--argo-server` | `ARGO_SERVER` | API server host:port (e.g. localhost:2746) [cmd/argo/commands/root.go:58]() |
| `--namespace`, `-n` | `ARGO_NAMESPACE` | Namespace scope for the request [cmd/argo/commands/root.go:74]() |
| `--secure`, `-e` | `ARGO_SECURE` | Use TLS with Argo Server (default: true) [docs/cli/argo.md:97]() |
| `--insecure-skip-verify`, `-k`| `ARGO_INSECURE_SKIP_VERIFY` | Skip certificate validation [docs/cli/argo.md:88]() |
| `--argo-http1` | `ARGO_HTTP1` | Use HTTP/1.1 instead of gRPC/HTTP2 [cmd/argo/commands/root.go:88]() |
| `--loglevel` | `ARGO_LOGLEVEL` | Logging level: debug, info, warn, error [cmd/argo/commands/root.go:160]() |

Sources: [cmd/argo/commands/root.go:50-93](), [docs/cli/argo.md:70-104]()

## Command Execution Flow

Most commands follow a standardized initialization pattern using `client.NewAPIClient` and `apiClient.NewWorkflowServiceClient` [cmd/argo/commands/get.go:36-40]().

```mermaid
sequenceDiagram
    participant User
    participant CLI as "argo CLI (cobra.Command)"
    participant Client as "client.NewAPIClient"
    participant Service as "WorkflowServiceClient"
    participant Server as "Argo Server / K8s API"
    
    User->>CLI: Execute command (e.g., get)
    CLI->>Client: Initialize Context & Auth
    Client-->>CLI: Return APIClient
    CLI->>Service: Create specific service client
    CLI->>Service: Call API (e.g., GetWorkflow)
    Service->>Server: gRPC/HTTP Request
    Server-->>Service: Workflow Object
    Service-->>CLI: Response
    CLI->>CLI: printWorkflow() / printer.PrintWorkflows()
    CLI-->>User: Formatted Output (YAML/JSON/Table)
```

Sources: [cmd/argo/commands/get.go:34-55](), [cmd/argo/commands/list.go:94-113](), [cmd/argo/commands/submit.go:66-93]()

## Workflow Management Commands

### Submit

Submits a workflow from a file, stdin, or an existing resource [cmd/argo/commands/submit.go:34-59]().

| Option | Description |
|--------|-------------|
| `--from` | Submit from an existing resource (e.g., `cronwf/my-wf`) [cmd/argo/commands/submit.go:102]() |
| `--parameter`, `-p` | Override input parameters [cmd/argo/commands/submit.go:95]() |
| `--wait`, `-w` | Block until workflow completion [cmd/argo/commands/submit.go:97]() |
| `--watch` | Stream workflow status updates [cmd/argo/commands/submit.go:98]() |
| `--log` | Tail logs until completion [cmd/argo/commands/submit.go:99]() |
| `--strict` | Perform strict schema validation (default: true) [cmd/argo/commands/submit.go:100]() |

Sources: [cmd/argo/commands/submit.go:25-120]()

### List

Retrieves workflows based on filters. It supports chunked listing for large datasets via `--chunk-size` [cmd/argo/commands/list.go:124]().

| Option | Description |
|--------|-------------|
| `--all-namespaces`, `-A` | Show workflows from all namespaces [cmd/argo/commands/list.go:115]() |
| `--status` | Filter by phase (Pending, Running, Succeeded, etc.) [cmd/argo/commands/list.go:118]() |
| `--since` | Workflows created after relative duration (e.g., `1h`) [cmd/argo/commands/list.go:123]() |
| `--older` | Workflows finished before relative duration [cmd/argo/commands/list.go:117]() |
| `--selector`, `-l` | Kubernetes label selector [cmd/argo/commands/list.go:126]() |

Sources: [cmd/argo/commands/list.go:58-129]()

### Get

Displays details of one or more workflows. Supports the `@latest` alias to fetch the most recent workflow [cmd/argo/commands/get.go:31]().

| Option | Description |
|--------|-------------|
| `--output`, `-o` | Format: `name`, `json`, `yaml`, `short`, `wide` [cmd/argo/commands/get.go:19]() |
| `--node-field-selector` | Filter nodes within the workflow [cmd/argo/commands/get.go:62]() |

Sources: [cmd/argo/commands/get.go:16-64]()

### Delete

Deletes workflows. Supports bulk deletion via filters used in `list` [cmd/argo/commands/delete.go:25-28]().

| Option | Description |
|--------|-------------|
| `--all` | Delete all workflows in the namespace [cmd/argo/commands/delete.go:98]() |
| `--force` | Force delete by removing finalizers [cmd/argo/commands/delete.go:108]() |
| `--dry-run` | Print names without deleting [cmd/argo/commands/delete.go:107]() |

Sources: [cmd/argo/commands/delete.go:18-110]()

## Execution Control

### Logs

Tails logs for a workflow or a specific pod/container. Defaults to the `main` container [cmd/argo/commands/logs.go:97]().

| Option | Description |
|--------|-------------|
| `--container`, `-c` | Container name (default: `main`) [cmd/argo/commands/logs.go:97]() |
| `--follow`, `-f` | Stream logs [cmd/argo/commands/logs.go:98]() |
| `--since` | Relative duration for logs [cmd/argo/commands/logs.go:100]() |
| `--grep` | Client-side filtering of log lines [cmd/argo/commands/logs.go:103]() |

Sources: [cmd/argo/commands/logs.go:15-108]()

### Suspend & Resume

Controls the execution flow of running workflows.
- `suspend`: Halts the execution of a workflow [cmd/argo/commands/root.go:110]().
- `resume`: Continues a suspended workflow [cmd/argo/commands/root.go:106]().

### Stop & Terminate

- `stop`: Gracefully stops a workflow, allowing exit handlers to run [cmd/argo/commands/root.go:115]().
- `terminate`: Immediately kills the workflow pods without running exit handlers [cmd/argo/commands/root.go:117]().

### Retry & Resubmit

- `retry`: Reruns failed nodes in the same workflow object [cmd/argo/commands/retry.go:42]().
  - `--restart-successful`: Restarts successful nodes matching a selector [cmd/argo/commands/retry.go:101]().
- `resubmit`: Creates a new workflow object based on a previous one [cmd/argo/commands/resubmit.go:39]().
  - `--memoized`: Re-uses successful steps from the previous run [cmd/argo/commands/resubmit.go:94]().

Sources: [cmd/argo/commands/retry.go:34-106](), [cmd/argo/commands/resubmit.go:31-98]()

## Validation and Conversion

### Lint

Validates workflow manifests against the schema. Supports `offline` mode to validate without a Kubernetes cluster [cmd/argo/commands/lint.go:50]().
- **Kinds**: Can lint `workflows`, `workflowtemplates`, `cronworkflows`, and `clusterworkflowtemplates` [cmd/argo/commands/lint.go:17]().
- **Output**: Supports `pretty` (detailed) and `simple` formats [cmd/argo/commands/lint.go:24-25]().

Sources: [cmd/argo/commands/lint.go:19-54]()

### Convert (New in v4.0)

Converts workflow manifests from legacy formats to the current v4.0 specification [cmd/argo/commands/root.go:99](). This is primarily used for migrating deprecated fields and ensuring compatibility with the new CEL validation rules.

Sources: [cmd/argo/commands/root.go:99]()

## Sub-resource Commands

### Archive

Manages the workflow archive database, allowing retrieval of workflows that have been deleted from the Kubernetes cluster.

| Subcommand | Description |
|------------|-------------|
| `list` | List archived workflows [docs/cli/argo_archive_list.md]() |
| `get` | View details of an archived workflow [docs/cli/argo_archive_get.md]() |
| `delete` | Remove a workflow from the archive [docs/cli/argo_archive_delete.md]() |

Sources: [cmd/argo/commands/archive/list.go](), [cmd/argo/commands/archive/get.go](), [cmd/argo/commands/archive/delete.go]()

### Cron

Manages `CronWorkflow` resources.

| Subcommand | Description |
|------------|-------------|
| `create` | Create a new CronWorkflow [docs/cli/argo_cron_create.md]() |
| `list` | List CronWorkflows [docs/cli/argo_cron_list.md]() |
| `get` | View CronWorkflow details [docs/cli/argo_cron_get.md]() |
| `suspend` | Suspend a CronWorkflow schedule [docs/cli/argo_cron_suspend.md]() |
| `resume` | Resume a CronWorkflow schedule [docs/cli/argo_cron_resume.md]() |
| `delete` | Delete a CronWorkflow [docs/cli/argo_cron_delete.md]() |
| `lint` | Validate CronWorkflow manifests [docs/cli/argo_cron_lint.md]() |

Sources: [cmd/argo/commands/cron/lint.go](), [docs/cli/argo_cron.md]()

## Utility Commands

### Wait & Watch

- `wait`: Blocks until specified workflows reach a terminal state (Succeeded, Failed, Error) [cmd/argo/commands/wait.go:14]().
- `watch`: Provides a dynamic TUI-like view of a workflow's execution progress [cmd/argo/commands/watch.go:15]().

Sources: [cmd/argo/commands/wait.go:10-37](), [cmd/argo/commands/watch.go:10-39]()

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/workflow-inputs.md](docs/workflow-inputs.md)
- [ui/__mocks__/react-markdown.js](ui/__mocks__/react-markdown.js)
- [ui/__mocks__/remark-breaks.js](ui/__mocks__/remark-breaks.js)
- [ui/__mocks__/remark-gfm.js](ui/__mocks__/remark-gfm.js)
- [ui/jest.config.js](ui/jest.config.js)
- [ui/package.json](ui/package.json)
- [ui/src/app-router.tsx](ui/src/app-router.tsx)
- [ui/src/assets/images/argo.png](ui/src/assets/images/argo.png)
- [ui/src/assets/images/argo_o.svg](ui/src/assets/images/argo_o.svg)
- [ui/src/assets/images/argologo.svg](ui/src/assets/images/argologo.svg)
- [ui/src/assets/images/stars.gif](ui/src/assets/images/stars.gif)
- [ui/src/cron-workflows/cron-workflow-details.tsx](ui/src/cron-workflows/cron-workflow-details.tsx)
- [ui/src/cron-workflows/cron-workflow-list.tsx](ui/src/cron-workflows/cron-workflow-list.tsx)
- [ui/src/event-sources/event-source-details.tsx](ui/src/event-sources/event-source-details.tsx)
- [ui/src/index.html](ui/src/index.html)
- [ui/src/login/login.scss](ui/src/login/login.scss)
- [ui/src/login/login.test.tsx](ui/src/login/login.test.tsx)
- [ui/src/login/login.tsx](ui/src/login/login.tsx)
- [ui/src/plugins/plugin-list.tsx](ui/src/plugins/plugin-list.tsx)
- [ui/src/reports/reports.tsx](ui/src/reports/reports.tsx)
- [ui/src/sensors/sensor-details.tsx](ui/src/sensors/sensor-details.tsx)
- [ui/src/shared/components/clipboard-text.tsx](ui/src/shared/components/clipboard-text.tsx)
- [ui/src/shared/components/parameters-input.tsx](ui/src/shared/components/parameters-input.tsx)
- [ui/src/shared/components/timestamp.tsx](ui/src/shared/components/timestamp.tsx)
- [ui/src/shared/components/tooltip.test.tsx](ui/src/shared/components/tooltip.test.tsx)
- [ui/src/shared/components/tooltip.tsx](ui/src/shared/components/tooltip.tsx)
- [ui/src/shared/cookie.ts](ui/src/shared/cookie.ts)
- [ui/src/workflow-templates/workflow-template-list.tsx](ui/src/workflow-templates/workflow-template-list.tsx)
- [ui/src/workflows/components/workflow-node-info/workflow-node-info.tsx](ui/src/workflows/components/workflow-node-info/workflow-node-info.tsx)
- [ui/src/workflows/components/workflows-list/workflows-list.tsx](ui/src/workflows/components/workflows-list/workflows-list.tsx)
- [ui/webpack.config.js](ui/webpack.config.js)
- [ui/yarn.lock](ui/yarn.lock)

</details>



## Purpose and Scope

The Argo Workflows Web UI is a React-based single-page application (SPA) that provides a graphical interface for viewing, managing, and monitoring workflows. This document covers the UI architecture, technology stack, component structure, build system, and key features including workflow visualization and node management.

The UI is compiled into static assets and served by the Argo Server. It provides high-level abstractions for complex Kubernetes resources including Workflows, CronWorkflows, and EventBindings.

---

## Architecture Overview

The Web UI follows a standard React SPA architecture with client-side routing and communicates with the Argo Server through REST and gRPC-Web APIs.

**Diagram: Web UI System Architecture**

```mermaid
graph TB
    subgraph "Browser"
        UI["Web UI<br/>(React SPA)"]
        Router["react-router 4<br/>Client-side routing"]
        StateManagement["State Management<br/>RxJS observables"]
    end
    
    subgraph "HTTP Client Layer"
        Superagent["superagent<br/>HTTP requests"]
        ArgoUIServices["services/<br/>API client modules"]
    end
    
    subgraph "Argo Server"
        HTTPServer["HTTP/HTTPS Server"]
        StaticHandler["/assets/*<br/>Static file handler"]
        APIEndpoints["/api/v1/*<br/>REST endpoints"]
        GRPCGateway["gRPC-Web gateway"]
    end
    
    subgraph "Static Assets (Embedded)"
        IndexHTML["ui/src/index.html"]
        BundleJS["dist/app/main.[hash].js"]
        BundleCSS["dist/app/main.[hash].css"]
    end
    
    subgraph "Core UI Components"
        WorkflowList["WorkflowsList<br/>workflows-list.tsx"]
        WorkflowNodeInfo["WorkflowNodeInfo<br/>workflow-node-info.tsx"]
        LogViewer["xterm.js terminal"]
        WorkflowGraph["WorkflowGraph<br/>dagre layout"]
    end
    
    UI --> Router
    UI --> StateManagement
    Router --> WorkflowList
    
    WorkflowList --> ArgoUIServices
    ArgoUIServices --> Superagent
    Superagent --> HTTPServer
    
    HTTPServer --> StaticHandler
    HTTPServer --> APIEndpoints
    
    StaticHandler --> IndexHTML
    
    APIEndpoints -.->|Workflow CRUD| ArgoUIServices
```

**Sources:**
- [ui/package.json:1-99]()
- [ui/src/workflows/components/workflows-list/workflows-list.tsx:1-60]()
- [ui/webpack.config.js:19-111]()

---

## Technology Stack

The UI leverages modern web technologies with React as the foundation and TypeScript for type safety.

### Core Framework and Language

| Technology | Version | Purpose |
|------------|---------|---------|
| React | ^18.3.1 | UI component framework [ui/package.json:34]() |
| TypeScript | ^4.6.4 | Static typing and compilation [ui/package.json:93]() |
| react-router | ^4.3.1 | Client-side routing [ui/package.json:40]() |
| react-dom | ^18.3.1 | React rendering for browser [ui/package.json:37]() |

### UI Component Libraries

| Library | Version | Purpose |
|---------|---------|---------|
| argo-ui | git#54f36c7 | Shared component library (Page, SlidingPanel, Layout) [ui/package.json:22]() |
| @fortawesome/fontawesome-free | ^6.5.1 | Icon library [ui/package.json:52]() |
| classnames | ^2.5.1 | Conditional CSS class composition [ui/package.json:25]() |

### Domain-Specific Libraries

| Library | Version | Purpose |
|---------|---------|---------|
| monaco-editor | ^0.45.0 | Code editor for YAML/JSON workflow editing [ui/package.json:32]() |
| dagre | ^0.8.5 | Graph layout algorithm for workflow visualization [ui/package.json:28]() |
| chart.js | ^2.9.4 | Charts for workflow metrics and statistics [ui/package.json:23]() |
| xterm | ^4.19.0 | Terminal emulator for log streaming [ui/package.json:46]() |
| react-markdown | ^8.0.7 | Markdown rendering for descriptions [ui/package.json:38]() |

---

## Component Structure and Navigation

The UI is organized into feature-based directories, each containing list and detail views for specific Kubernetes CRDs. The `AppRouter` defines the primary navigation paths and sidebar items.

### Primary Resource Views

| Resource | Route Path | Icon |
|----------|------------|------|
| Workflows | `/workflows` | `fa-stream` |
| Workflow Templates | `/workflow-templates` | `fa-window-maximize` |
| Cron Workflows | `/cron-workflows` | `fa-clock` |
| Event Flow | `/event-flow` | `fa-broadcast-tower` |
| Reports | `/reports` | `fa-chart-bar` |

**Sources:** [ui/src/app-router.tsx:97-154]()

### State and Query Management

The UI uses `useQueryParams` to synchronize component state with the browser URL, enabling deep-linking of filtered views.

**Diagram: State to URL Mapping**

```mermaid
graph LR
    subgraph "WorkflowsList State [ui/src/workflows/components/workflows-list/workflows-list.tsx]"
        S1["namespace"]
        S2["phases"]
        S3["labels"]
        S4["pagination"]
    end

    subgraph "URL Parameters"
        P1["?namespace=..."]
        P2["&phase=..."]
        P3["&label=..."]
        P4["&limit=..."]
    end

    subgraph "History [ui/src/shared/history.ts]"
        H1["history.push()"]
        H2["history.replace()"]
    end

    S1 --> H1
    S2 --> H1
    S3 --> H1
    S4 --> H1
    H1 --> P1
    H1 --> P2
    H1 --> P3
    H1 --> P4
```

**Sources:** [ui/src/workflows/components/workflows-list/workflows-list.tsx:135-160](), [ui/src/shared/history.ts:1-20]()

---

## Key Features

### Workflow Node Information
The `WorkflowNodeInfo` component provides a detailed view of individual workflow nodes (Pods, Steps, DAGs). It displays:
- **Phase and Status:** Visual indicators of success, failure, or running state [ui/src/workflows/components/workflow-node-info/workflow-node-info.tsx:109-111]().
- **Duration and Progress:** Real-time tickers for active nodes and progress percentages [ui/src/workflows/components/workflow-node-info/workflow-node-info.tsx:122-126]().
- **Memoization:** Details on cache hits/misses for memoized steps [ui/src/workflows/components/workflow-node-info/workflow-node-info.tsx:128-151]().
- **Resources Duration:** Cumulative resource usage (e.g., CPU/Memory seconds) [ui/src/workflows/components/workflow-node-info/workflow-node-info.tsx:170-175]().

### Rich Descriptions and Tooltips
Argo Workflows supports Markdown in parameter descriptions. The UI uses a custom `Tooltip` component that wraps `react-markdown` with GitHub Flavored Markdown (GFM) and line-break support.

- **Markdown Support:** Renders bold, italics, code, and links in tooltips [ui/src/shared/components/tooltip.tsx:29-32]().
- **Link Handling:** Intercepts clicks on links within tooltips to handle them via `openLinkWithKey` [ui/src/shared/components/tooltip.tsx:11-24]().

**Sources:** [ui/src/shared/components/tooltip.tsx:1-39](), [docs/workflow-inputs.md:120-137]()

### Workflow Filtering and Operations
The `WorkflowsList` component provides advanced filtering and batch operations:
- **Namespace Filtering:** Scoping views to specific Kubernetes namespaces [ui/src/workflows/components/workflows-list/workflows-list.tsx:65]().
- **Batch Operations:** Support for RETRY, RESUBMIT, SUSPEND, RESUME, STOP, TERMINATE, and DELETE across multiple selected workflows [ui/src/workflows/components/workflows-list/workflows-list.tsx:48-56]().
- **Namespace Autocomplete (v4.1):** Enhanced namespace selection with autocomplete support.

---

## Build and Development

### Build Pipeline
The build system uses Webpack 5 to bundle assets. The production build is optimized via `NODE_ENV=production` and utilizes `esbuild-loader` for fast compilation.

**Sources:** [ui/package.json:9](), [ui/webpack.config.js:40-49]()

### Development Tools
- **Hot Reload:** `webpack-dev-server` provides a local environment with live reloading [ui/package.json:10]().
- **Linting:** ESLint and TypeScript (tsc) ensure code quality [ui/package.json:11]().
- **Testing:** Jest and React Testing Library are used for unit and integration tests [ui/package.json:12]().
- **E2E Testing:** Playwright is used for end-to-end testing [ui/package.json:13]().

### Test Environment
The Jest environment is configured with `jsdom` and includes mocks for `react-markdown` and `remark` plugins to handle the complex markdown rendering logic during testing.

**Sources:** [ui/jest.config.js:1-18](), [ui/src/shared/components/tooltip.test.tsx:1-41]()

---

## API Integration

The UI interacts with the Argo Server via specialized service modules. These services wrap `superagent` calls to the REST API.

| Service | File Path |
|---------|-----------|
| Workflow Service | `ui/src/shared/services/workflow-service.ts` |
| Workflow Template Service | `ui/src/shared/services/workflow-template-service.ts` |
| Cron Workflow Service | `ui/src/shared/services/cron-workflow-service.ts` |

**Sources:** [ui/src/workflows/components/workflows-list/workflows-list.tsx:24](), [ui/src/workflow-templates/workflow-template-list.tsx:22]()

---

# Page: Client SDKs

# Client SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/argo/commands/client/conn.go](cmd/argo/commands/client/conn.go)
- [cmd/argo/commands/client/conn_test.go](cmd/argo/commands/client/conn_test.go)
- [cmd/argo/commands/cp.go](cmd/argo/commands/cp.go)
- [cmd/argo/commands/cp_test.go](cmd/argo/commands/cp_test.go)
- [docs/tls.md](docs/tls.md)
- [errors/errors.go](errors/errors.go)
- [errors/errors_test.go](errors/errors_test.go)
- [persist/sqldb/workflow_archive_test.go](persist/sqldb/workflow_archive_test.go)
- [pkg/apiclient/apiclient.go](pkg/apiclient/apiclient.go)
- [pkg/apiclient/apiclient_test.go](pkg/apiclient/apiclient_test.go)
- [pkg/apiclient/argo-server-client.go](pkg/apiclient/argo-server-client.go)
- [pkg/apiclient/argo-server-opts.go](pkg/apiclient/argo-server-opts.go)
- [pkg/apiclient/argo-server-opts_test.go](pkg/apiclient/argo-server-opts_test.go)
- [pkg/apiclient/http1-client.go](pkg/apiclient/http1-client.go)
- [pkg/apiclient/http1/facade.go](pkg/apiclient/http1/facade.go)
- [pkg/apiclient/http1/facade_test.go](pkg/apiclient/http1/facade_test.go)
- [pkg/apiclient/workflow/workflow.pb.go](pkg/apiclient/workflow/workflow.pb.go)
- [pkg/apiclient/workflow/workflow.proto](pkg/apiclient/workflow/workflow.proto)
- [sdks/go/alternate_auth/go.mod](sdks/go/alternate_auth/go.mod)
- [sdks/go/alternate_auth/go.sum](sdks/go/alternate_auth/go.sum)
- [sdks/go/basic-workflow/go.mod](sdks/go/basic-workflow/go.mod)
- [sdks/go/basic-workflow/go.sum](sdks/go/basic-workflow/go.sum)
- [sdks/go/grpc-client/go.mod](sdks/go/grpc-client/go.mod)
- [sdks/go/grpc-client/go.sum](sdks/go/grpc-client/go.sum)
- [sdks/go/watch-workflow/go.mod](sdks/go/watch-workflow/go.mod)
- [sdks/go/watch-workflow/go.sum](sdks/go/watch-workflow/go.sum)
- [sdks/go/workflow-template/go.mod](sdks/go/workflow-template/go.mod)
- [sdks/go/workflow-template/go.sum](sdks/go/workflow-template/go.sum)
- [sdks/java/client/docs/WorkflowServiceApi.md](sdks/java/client/docs/WorkflowServiceApi.md)
- [ui/src/shared/services/workflows-service.ts](ui/src/shared/services/workflows-service.ts)
- [ui/src/workflows/components/workflow-details/workflow-details.tsx](ui/src/workflows/components/workflow-details/workflow-details.tsx)
- [util/kubeconfig/kubeconfig.go](util/kubeconfig/kubeconfig.go)
- [util/kubeconfig/kubeconfig_test.go](util/kubeconfig/kubeconfig_test.go)

</details>



## Purpose and Scope

This document describes the client SDKs available for programmatically interacting with Argo Workflows from Go, Java, and Python applications. It covers the two primary access patterns (direct Kubernetes API access and Argo Server API access), client initialization, authentication, and the available API services.

For information about the CLI tool, see [CLI Reference](3.2). For information about the REST/gRPC API endpoints exposed by Argo Server, see [API Reference](3.9). For writing workflow definitions in Python, see the Hera Python SDK section below.

---

## Available SDKs

Argo Workflows provides official and community-supported client libraries for three languages:

| Language | Status | Access Methods | Implementation |
|----------|--------|----------------|----------------|
| **Go** | Official | Direct K8s API, Argo Server gRPC/HTTP | Native CRD types and gRPC clients |
| **Java** | Official | Argo Server HTTP | Auto-generated from OpenAPI spec |
| **Python (Hera)** | Community-recommended | Argo Server Primarily | Provides Pythonic workflow definition |

**Sources:** [sdks/go/grpc-client/go.mod:8-11](), [sdks/java/client/docs/WorkflowServiceApi.md:1-20]()

---

## Access Patterns

Client SDKs support two distinct patterns for accessing Argo Workflows, each with different trade-offs:

### Access Pattern Comparison

```mermaid
graph TB
    subgraph "ClientApplication"
        SDK["Client SDK"]
    end
    
    subgraph "AccessPattern1:DirectKubernetes"
        K8sClient["Kubernetes Client<br/>(CRD Direct Access)"]
        K8sAPI["Kubernetes API Server"]
        CRDs["Workflow CRDs<br/>(etcd)"]
    end
    
    subgraph "AccessPattern2:ArgoServer"
        ServerClient["Argo Server Client<br/>(apiclient.Client)"]
        ArgoServer["Argo Server"]
        GRPCEndpoints["gRPC Services<br/>WorkflowService"]
        HTTPEndpoints["HTTP/REST Gateway<br/>(apiclient.ArgoServerOpts)"]
    end
    
    SDK -->|"Pattern 1"| K8sClient
    K8sClient --> K8sAPI
    K8sAPI --> CRDs
    
    SDK -->|"Pattern 2"| ServerClient
    ServerClient --> ArgoServer
    ArgoServer --> GRPCEndpoints
    ArgoServer --> HTTPEndpoints
    GRPCEndpoints --> K8sAPI
    HTTPEndpoints --> K8sAPI
```

**Sources:** [cmd/argo/commands/client/conn.go:60-94](), [util/kubeconfig/kubeconfig.go:41-55]()

### Direct Kubernetes API Access

Direct access interacts with Workflow CRDs through the Kubernetes API Server without going through Argo Server. This pattern is suitable for in-cluster applications or custom controllers.

**Authentication:** Uses standard Kubernetes authentication mechanisms. The `kubeconfig` utility package provides functions to convert these into REST configurations.

**Key functions:**
- `kubeconfig.DefaultRestConfig()`: Returns the default REST config from the filesystem [util/kubeconfig/kubeconfig.go:27-31]().
- `kubeconfig.GetRestConfig(token)`: Converts a basic or bearer token into a `restclient.Config` [util/kubeconfig/kubeconfig.go:41-55]().

### Argo Server API Access

Access through Argo Server provides features like workflow archiving, SSO, and rate limiting. The Go SDK facilitates this via `apiclient.NewClientFromOptsWithContext` [cmd/argo/commands/client/conn.go:77-93]().

**Key characteristics:**
- Supports gRPC and HTTP/1.1 protocols.
- Can be configured for secure (TLS) or insecure communication [cmd/argo/commands/client/conn.go:55-57]().
- Uses `ARGO_SERVER` and `ARGO_TOKEN` environment variables by default [cmd/argo/commands/client/conn.go:50-51](), [cmd/argo/commands/client/conn.go:116-117]().

---

## Go SDK

The Go SDK is the most feature-complete and is used by the `argo` CLI itself.

### Client Initialization and Configuration

The SDK provides tools for setting up connections, including support for proxies and custom headers.

```mermaid
classDiagram
    class ArgoServerOpts {
        +URL string
        +Path string
        +Secure bool
        +HTTP1 bool
        +InsecureSkipVerify bool
        +Headers []string
    }
    class apiclient_Opts {
        +ArgoServerOpts ArgoServerOpts
        +InstanceID string
        +AuthSupplier func() string
    }
    class apiclient_Client {
        <<interface>>
        +NewWorkflowServiceClient()
        +NewCronWorkflowServiceClient()
    }
    ArgoServerOpts --* apiclient_Opts
    apiclient_Opts ..> apiclient_Client : creates
```

**Sources:** [cmd/argo/commands/client/conn.go:21-32](), [cmd/argo/commands/client/conn.go:47-58](), [cmd/argo/commands/client/conn.go:77-80]()

### Usage Examples (sdks/go/)

The codebase includes several examples demonstrating SDK usage:

1.  **Basic Workflow:** Demonstrates direct CRD manipulation using `k8s.io/client-go` [sdks/go/basic-workflow/go.mod:7-12]().
2.  **gRPC Client:** Shows how to use the generated gRPC client to interact with Argo Server [sdks/go/grpc-client/go.mod:7-11]().
3.  **Watching Workflows:** Implements a watcher to track workflow status changes [sdks/go/watch-workflow/go.mod:7-13]().
4.  **Workflow Templates:** Demonstrates managing reusable templates [sdks/go/workflow-template/go.mod:7-12]().

---

## Java SDK

The Java SDK is located in `sdks/java/` and is auto-generated to match the Argo Server's OpenAPI specification.

**Status:** Official, maintained via code generation.

**Key Components:**
- **WorkflowServiceApi:** The primary class for workflow operations like `createWorkflow`, `listWorkflows`, and `terminateWorkflow` [sdks/java/client/docs/WorkflowServiceApi.md:1-50]().
- **Models:** Java classes representing Argo CRDs (Workflow, CronWorkflow, etc.).

**Sources:** [sdks/java/client/docs/WorkflowServiceApi.md:1-100]()

---

## Python SDK (Hera)

Hera is the community-recommended Python SDK. It is designed to be Pythonic, allowing users to define workflows as Python code rather than YAML.

**Access Method:** Primarily interacts with the Argo Server API.

---

## Authentication Mechanisms

The `kubeconfig` utility handles complex authentication scenarios for the SDKs:

| Scheme | Description | Function |
|--------|-------------|----------|
| **Basic** | Username/Password encoded in Base64 | `GetBasicRestConfig` [util/kubeconfig/kubeconfig.go:58-66]() |
| **Bearer** | Token-based (e.g., ServiceAccount) | `GetBearerRestConfig` [util/kubeconfig/kubeconfig.go:69-76]() |
| **Exec** | External plugin-based (e.g., `aws-iam-authenticator`) | `GetBearerToken` (ExecProvider) [util/kubeconfig/kubeconfig.go:145-186]() |

**Sources:** [util/kubeconfig/kubeconfig.go:21-24](), [util/kubeconfig/kubeconfig.go:117-126]()

### Log Streaming

The SDKs support streaming logs by leveraging the `WorkflowService` and Kubernetes log streaming. The Go SDK uses `k8s.io/client-go` for lower-level log retrieval when accessing the cluster directly.

**Sources:** [sdks/go/watch-workflow/go.mod:11-12](), [cmd/argo/commands/client/conn.go:124-126]()

---

# Page: Workflow Templates

# Workflow Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/artifact-visualization.md](docs/artifact-visualization.md)
- [docs/assets/artifact-visualization-demo.png](docs/assets/artifact-visualization-demo.png)
- [docs/async-pattern.md](docs/async-pattern.md)
- [docs/cluster-workflow-templates.md](docs/cluster-workflow-templates.md)
- [docs/rest-examples.md](docs/rest-examples.md)
- [docs/walk-through/custom-template-variable-reference.md](docs/walk-through/custom-template-variable-reference.md)
- [docs/walk-through/volumes.md](docs/walk-through/volumes.md)
- [docs/workflow-of-workflows.md](docs/workflow-of-workflows.md)
- [docs/workflow-submitting-workflow.md](docs/workflow-submitting-workflow.md)
- [docs/workflow-templates.md](docs/workflow-templates.md)
- [examples/artifacts-workflowtemplate.yaml](examples/artifacts-workflowtemplate.yaml)
- [examples/workflow-of-workflows.yaml](examples/workflow-of-workflows.yaml)
- [examples/workflow-template/hello-world.yaml](examples/workflow-template/hello-world.yaml)
- [examples/workflow-template/templates.yaml](examples/workflow-template/templates.yaml)
- [pkg/apis/workflow/v1alpha1/cluster_workflow_template_types.go](pkg/apis/workflow/v1alpha1/cluster_workflow_template_types.go)
- [pkg/apis/workflow/v1alpha1/common.go](pkg/apis/workflow/v1alpha1/common.go)
- [pkg/apis/workflow/v1alpha1/workflow_template_types.go](pkg/apis/workflow/v1alpha1/workflow_template_types.go)
- [workflow/controller/operator_workflow_template_ref_test.go](workflow/controller/operator_workflow_template_ref_test.go)
- [workflow/templateresolution/context.go](workflow/templateresolution/context.go)
- [workflow/templateresolution/context_test.go](workflow/templateresolution/context_test.go)
- [workflow/util/merge.go](workflow/util/merge.go)
- [workflow/util/merge_test.go](workflow/util/merge_test.go)

</details>



Workflow Templates provide a mechanism in Argo Workflows for defining reusable workflow specifications. They allow you to create standardized workflow patterns that can be referenced and executed across multiple workflows, promoting code reuse and consistency. This page covers the concepts, structure, and usage of namespace-scoped `WorkflowTemplates` and cluster-scoped `ClusterWorkflowTemplates`.

## Overview

`WorkflowTemplate` and `ClusterWorkflowTemplate` are Kubernetes Custom Resource Definitions (CRDs) that define reusable workflow specifications. These templates serve as blueprints that can be instantiated multiple times with different parameters, enabling workflow pattern reuse across an organization.

A `Workflow` can reference a template using the `workflowTemplateRef` field in its `WorkflowSpec`, which causes the controller to resolve the template's specification into the workflow's execution context.

**WorkflowTemplate Reference System**
```mermaid
graph TB
    subgraph "Template Resources"
        WT["WorkflowTemplate CRD<br/>namespace: argo<br/>name: my-template"]
        CWT["ClusterWorkflowTemplate CRD<br/>name: cluster-template"]
    end
    
    subgraph "Workflow Instances"
        WF1["Workflow<br/>spec.workflowTemplateRef.name=my-template"]
        WF2["Workflow<br/>spec.workflowTemplateRef.name=my-template"]
        WF3["Workflow<br/>spec.workflowTemplateRef.name=cluster-template<br/>spec.workflowTemplateRef.clusterScope=true"]
    end
    
    subgraph "Controller Processing"
        NewContext["templateresolution.NewContext"]
        Resolve["templateresolution.ResolveTemplate"]
        WfTmplGetter["templateresolution.WorkflowTemplateNamespacedGetter"]
        CwfTmplGetter["templateresolution.ClusterWorkflowTemplateGetter"]
    end
    
    WF1 --> NewContext
    WF2 --> NewContext
    WF3 --> NewContext
    NewContext --> Resolve
    Resolve --> WfTmplGetter
    Resolve --> CwfTmplGetter
    WfTmplGetter --> WT
    CwfTmplGetter --> CWT
```

Sources:
- [pkg/apis/workflow/v1alpha1/workflow_template_types.go:14-18]()
- [workflow/templateresolution/context.go:66-87]()
- [docs/workflow-templates.md:7-10]()

## Types of Workflow Templates

Argo Workflows provides two types of workflow templates, each with a different scope:

| Template Type | Scope | Resource Name | Short Names | API Group |
|---------------|-------|--------------|------------|-----------|
| `WorkflowTemplate` | Namespace | `workflowtemplates` | `wftmpl` | `argoproj.io` |
| `ClusterWorkflowTemplate` | Cluster | `clusterworkflowtemplates` | `clusterwftmpl`, `cwft` | `argoproj.io` |

### WorkflowTemplate (Namespace-Scoped)

`WorkflowTemplates` are confined to a specific namespace. They can only be accessed by workflows within the same namespace unless referenced by other templates in a way that the controller can resolve [docs/workflow-templates.md:7-9]().

### ClusterWorkflowTemplate (Cluster-Scoped)

`ClusterWorkflowTemplates` are accessible across all namespaces in the cluster [docs/cluster-workflow-templates.md:7-9](). They are useful for defining organization-wide templates and are accessed by setting `clusterScope: true` in the `templateRef` or `workflowTemplateRef` [docs/cluster-workflow-templates.md:33-35]().

Sources:
- [pkg/apis/workflow/v1alpha1/workflow_template_types.go:12-12]()
- [docs/cluster-workflow-templates.md:7-9]()
- [pkg/apis/workflow/v1alpha1/cluster_workflow_template_types.go:1-20]()

## Structure and Components

Both `WorkflowTemplate` and `ClusterWorkflowTemplate` resources contain a `WorkflowSpec` [pkg/apis/workflow/v1alpha1/workflow_template_types.go:17-17](). As of v2.7, all fields in `WorkflowSpec` (except `priority`) are supported in `WorkflowTemplates` [docs/workflow-templates.md:57-58]().

**Code Entity Mapping: Template Resolution Interfaces**
```mermaid
classDiagram
    class TemplateHolder {
        <<interface>>
        +GetTemplateByName(name string) *Template
        +GetResourceScope() ResourceScope
        +GetPodMetadata() *Metadata
    }
    
    class WorkflowTemplate {
        +Spec WorkflowSpec
        +GetTemplateByName(name string)
    }
    
    class ClusterWorkflowTemplate {
        +Spec WorkflowSpec
        +GetTemplateByName(name string)
    }
    
    class TemplateContext {
        -wftmplGetter WorkflowTemplateNamespacedGetter
        -cwftmplGetter ClusterWorkflowTemplateGetter
        -tmplBase TemplateHolder
        +ResolveTemplate(ctx, tmplHolder)
        +GetTemplateFromRef(ctx, tmplRef)
    }

    TemplateHolder <|-- WorkflowTemplate
    TemplateHolder <|-- ClusterWorkflowTemplate
    TemplateContext o-- TemplateHolder : tmplBase
```

Key differences in parameter handling:
- **Global Parameters**: Can be instantiated in the `Workflow` and referenced in the `WorkflowTemplate` via `{{workflow.parameters.NAME}}` [docs/workflow-templates.md:132-146]().
- **Local Parameters**: Values must be supplied at the template definition inside the `WorkflowTemplate` or passed via `arguments` [docs/workflow-templates.md:167-185]().

Sources:
- [pkg/apis/workflow/v1alpha1/common.go:17-24]()
- [pkg/apis/workflow/v1alpha1/workflow_template_types.go:45-52]()
- [docs/workflow-templates.md:57-58]()
- [docs/workflow-templates.md:130-146]()

## Template Resolution and Merging

The `TemplateContext` in `workflow/templateresolution/context.go` is the primary engine for resolving references [workflow/templateresolution/context.go:66-77](). When a `Workflow` references a `WorkflowTemplate`, the controller merges the specifications.

### Argument Merging Priority
When merging parameters, the following order of preference applies [workflow/controller/operator_workflow_template_ref_test.go:86-108]():
1. `Workflow` (highest precedence)
2. `WorkflowTemplate` (via `workflowTemplateRef`)
3. `WorkflowDefault` (lowest precedence)

### Strict Mode and Security
When using `workflowTemplateRef`, the system can be configured in "Strict/Secure" mode. This limits the fields a user can override in a `Workflow` to prevent privilege escalation [workflow/util/merge.go:17-36]().

| Allowed Override Fields | Implementation Detail |
|-------------------------|-----------------------|
| `Arguments` | [workflow/util/merge.go:22-22]() |
| `Entrypoint` | [workflow/util/merge.go:23-23]() |
| `ServiceAccountName` | **Blocked** by default in strict mode [workflow/util/merge.go:21-36]() |
| `PodSpecPatch` | **Blocked** by default in strict mode [workflow/util/merge.go:21-36]() |

Operators can extend this list using the `WORKFLOW_USER_OVERRIDE_ALLOWLIST` environment variable [workflow/util/merge.go:45-52]().

Sources:
- [workflow/util/merge.go:19-36]()
- [workflow/util/merge.go:190-205]()
- [workflow/controller/operator_workflow_template_ref_test.go:86-108]()

## Implementation Details: Resolution Flow

The resolution logic handles both full workflow references (`workflowTemplateRef`) and individual step/task references (`templateRef`).

**Resolution Logic Sequence**
```mermaid
sequenceDiagram
    participant WOC as "workflow.workflowOperationCtx"
    participant TPL as "templateresolution.TemplateContext"
    participant K8s as "K8s API / Listers"

    WOC->>TPL: ResolveTemplate(ctx, step)
    TPL->>TPL: GetTemplate(ctx, step)
    
    alt step has templateRef
        TPL->>TPL: GetTemplateFromRef(ctx, tmplRef)
        alt clusterScope == true
            TPL->>K8s: Get ClusterWorkflowTemplate
        else
            TPL->>K8s: Get WorkflowTemplate
        end
        K8s-->>TPL: Return TemplateHolder
        TPL->>TPL: TemplateHolder.GetTemplateByName(tmplName)
    else step has templateName
        TPL->>TPL: GetTemplateByName(ctx, name)
    end
    
    TPL-->>WOC: Return resolved *Template
```

### Key Functions
- `ResolveTemplate`: The entry point for digging into references and returning a merged template [workflow/templateresolution/context.go:178-178]().
- `GetTemplateFromRef`: Fetches the `TemplateHolder` (WT or CWT) and retrieves the specific template by name [workflow/templateresolution/context.go:124-152]().
- `MergeTo`: Performs a strategic merge of a patch workflow (usually the template) into a target workflow [workflow/util/merge.go:190-205]().

Sources:
- [workflow/templateresolution/context.go:102-165]()
- [workflow/util/merge.go:190-205]()

## Advanced Patterns

### Workflow of Workflows
This pattern involves a parent workflow triggering child workflows using `resource` templates that create new `Workflow` objects [docs/workflow-of-workflows.md:7-10](). These child workflows often use `workflowTemplateRef` to define their logic, allowing for highly modular system designs [docs/workflow-of-workflows.md:79-80]().

```yaml
# Child creation via Resource Template
- name: resource-with-argument
  resource:
    action: create
    manifest: |
      apiVersion: argoproj.io/v1alpha1
      kind: Workflow
      spec:
        workflowTemplateRef:
          name: {{inputs.parameters.workflowtemplate}}
```

### Asynchronous Job Pattern
`WorkflowTemplates` are frequently used to encapsulate the "Trigger and Wait" pattern [docs/async-pattern.md:12-16](). This involves a container step to trigger an external job followed by a `suspend` step [docs/async-pattern.md:57-62](). The `suspend` step is later resumed via an API call using `nodeFieldSelector` to match the external job's UUID [docs/async-pattern.md:70-80]().

Sources:
- [docs/workflow-of-workflows.md:7-12]()
- [docs/async-pattern.md:12-16]()
- [docs/async-pattern.md:70-80]()

## CLI Management

The `argo` CLI provides dedicated commands for managing these resources:

| Command | Description |
|---------|-------------|
| `argo template create` | Create a namespace-scoped `WorkflowTemplate` [docs/workflow-of-workflows.md:37-37]() |
| `argo cluster-template create` | Create a `ClusterWorkflowTemplate` [docs/cluster-workflow-templates.md:128-130]() |
| `argo submit --from` | Submit a workflow directly from a template [docs/cluster-workflow-templates.md:143-143]() |

Sources:
- [docs/cluster-workflow-templates.md:128-133]()
- [docs/cluster-workflow-templates.md:143-143]()
- [docs/workflow-of-workflows.md:37-37]()

---

# Page: Cron Workflows

# Cron Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/argo-server.md](docs/argo-server.md)
- [docs/conditional-artifacts-parameters.md](docs/conditional-artifacts-parameters.md)
- [docs/cron-backfill.md](docs/cron-backfill.md)
- [docs/cron-workflows.md](docs/cron-workflows.md)
- [docs/security.md](docs/security.md)
- [docs/template-defaults.md](docs/template-defaults.md)
- [docs/tolerating-pod-deletion.md](docs/tolerating-pod-deletion.md)
- [docs/walk-through/scripts-and-results.md](docs/walk-through/scripts-and-results.md)
- [docs/workflow-concepts.md](docs/workflow-concepts.md)
- [docs/workflow-notifications.md](docs/workflow-notifications.md)
- [docs/workflow-restrictions.md](docs/workflow-restrictions.md)
- [pkg/apis/workflow/v1alpha1/cron_workflow_types.go](pkg/apis/workflow/v1alpha1/cron_workflow_types.go)
- [pkg/apis/workflow/v1alpha1/cron_workflow_types_test.go](pkg/apis/workflow/v1alpha1/cron_workflow_types_test.go)
- [sdks/java/client/docs/IoArgoprojWorkflowV1alpha1CronWorkflowStatus.md](sdks/java/client/docs/IoArgoprojWorkflowV1alpha1CronWorkflowStatus.md)
- [test/e2e/cluster_workflow_template_test.go](test/e2e/cluster_workflow_template_test.go)
- [test/e2e/cron_test.go](test/e2e/cron_test.go)
- [test/e2e/testdata/cluster-workflow-template-nested-template.yaml](test/e2e/testdata/cluster-workflow-template-nested-template.yaml)
- [test/e2e/workflow_template_test.go](test/e2e/workflow_template_test.go)
- [workflow/common/convert.go](workflow/common/convert.go)
- [workflow/common/convert_test.go](workflow/common/convert_test.go)
- [workflow/cron/controller.go](workflow/cron/controller.go)
- [workflow/cron/operator.go](workflow/cron/operator.go)
- [workflow/cron/operator_test.go](workflow/cron/operator_test.go)

</details>



This document covers CronWorkflows in Argo Workflows - a feature that enables scheduled execution of workflows using cron expressions. CronWorkflows wrap regular Workflow specifications with scheduling and lifecycle management capabilities.

## Overview

CronWorkflows provide time-based scheduling for Argo Workflows, similar to Kubernetes CronJobs but for workflow execution. A CronWorkflow contains a `WorkflowSpec` template and scheduling configuration, automatically creating `Workflow` resources according to the specified cron schedule [docs/cron-workflows.md:5-8]().

The system consists of a dedicated controller that watches `CronWorkflow` custom resources, manages their schedules using the `robfig/cron` library, and creates `Workflow` instances at scheduled times [workflow/cron/controller.go:39-58](). Each created workflow is tracked and managed according to concurrency policies and history limits [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:45-60]().

**CronWorkflow Architecture:**

```mermaid
graph TB
    subgraph "CronWorkflow System"
        CWF["CronWorkflow Resource"]
        CTRL["Controller"]
        CRON["cronFacade"]
        OP["cronWfOperationCtx"]
    end
    
    subgraph "Kubernetes Resources"
        WF["Workflow Resources"]
        PODS["Workflow Pods"]
    end
    
    subgraph "External Systems"
        CRONLIB["robfig/cron/v3"]
        STORAGE["Workflow Storage"]
    end
    
    CWF --> CTRL
    CTRL --> CRON
    CRON --> CRONLIB
    CTRL --> OP
    OP --> WF
    WF --> PODS
    OP --> STORAGE
    
    CRONLIB -.-> OP
```
Sources: [workflow/cron/controller.go:39-58](), [workflow/cron/operator.go:42-57](), [workflow/cron/operator.go:13-13]()

## CronWorkflow Specification

The `CronWorkflowSpec` defines both the scheduling configuration and the workflow template to execute. The core structure includes scheduling parameters, concurrency policies, and the embedded `WorkflowSpec` [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:45-73]().

**CronWorkflow Type Structure:**

```mermaid
graph LR
    subgraph "v1alpha1.CronWorkflow"
        SPEC["CronWorkflowSpec"]
        STATUS["CronWorkflowStatus"]
        META["metav1.ObjectMeta"]
    end
    
    subgraph "Spec Fields"
        WFSPEC["WorkflowSpec"]
        SCHED["Schedules []string"]
        CONC["ConcurrencyPolicy"]
        HIST["HistoryLimits"]
        STOP["StopStrategy"]
        TZ["Timezone string"]
        WHEN["When string"]
    end
    
    subgraph "Status Fields"
        ACTIVE["Active []ObjectReference"]
        LAST["LastScheduledTime"]
        COND["Conditions"]
        COUNTS["Succeeded/Failed int64"]
    end
    
    SPEC --> WFSPEC
    SPEC --> SCHED
    SPEC --> CONC
    SPEC --> HIST
    SPEC --> STOP
    SPEC --> TZ
    SPEC --> WHEN
    
    STATUS --> ACTIVE
    STATUS --> LAST
    STATUS --> COND
    STATUS --> COUNTS
```
Sources: [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:18-73](), [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:82-102]()

### Scheduling Configuration

| Field | Type | Description |
|-------|------|-------------|
| `schedules` | `[]string` | List of cron expressions (v3.6+) [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:67-70]() |
| `timezone` | `string` | IANA timezone for schedule evaluation [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:61-62]() |
| `startingDeadlineSeconds` | `*int64` | Grace period for missed executions [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:53-56]() |
| `suspend` | `bool` | Suspends scheduling when true [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:51-52]() |
| `when` | `string` | Expression evaluated on schedule hit; workflow runs only if true [docs/cron-workflows.md:55]() |

The system supports multiple schedules (v3.6+). Multiple schedules allow complex patterns where a workflow needs to run at different intervals [docs/cron-workflows.md:47]().

Sources: [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:46-73](), [workflow/cron/operator.go:119-125]()

### Concurrency Policies

The `ConcurrencyPolicy` controls how overlapping workflow executions are handled [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:33-41]():

| Policy | Behavior |
|--------|----------|
| `Allow` | Permits concurrent workflow executions [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:38]() |
| `Forbid` | Skips new executions if previous ones are running [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:39]() |
| `Replace` | Terminates running workflows before starting new ones [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:40]() |

Sources: [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:33-41](), [workflow/cron/operator.go:246-286]()

### History Management

CronWorkflows automatically clean up completed workflows based on configured limits [workflow/cron/operator.go:409-415]():

- `successfulJobsHistoryLimit`: Number of successful workflows to retain (default: 3) [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:57-58]()
- `failedJobsHistoryLimit`: Number of failed workflows to retain (default: 1) [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:59-60]()

The cleanup process in `syncCronWorkflow` sorts workflows by completion time and removes the oldest ones exceeding the limits [workflow/cron/operator.go:425-468]().

Sources: [workflow/cron/operator.go:409-468]()

## Controller Architecture

The `CronController` manages the lifecycle of all CronWorkflow resources. It uses Kubernetes informers to watch for changes and maintains an internal `cronFacade` for timing [workflow/cron/controller.go:41-59]().

**Controller Components:**

```mermaid
graph TB
    subgraph "Controller"
        INF["cronWfInformer"]
        QUEUE["cronWfQueue"]
        CRON["cronFacade"]
        WORKERS["runCronWorker"]
        KEYLOCK["keyLock"]
    end
    
    subgraph "Processing Flow"
        WATCH["Watch CronWorkflows"]
        ENQUEUE["Enqueue Changes"]
        PROCESS["processNextCronItem"]
        SCHEDULE["scheduleCronWorkflow"]
        SYNC["syncAll"]
    end
    
    subgraph "External Dependencies"
        K8S["dynamicInterface"]
        WFINF["WorkflowLister"]
        METRICS["Metrics"]
        WFTMPL["WorkflowTemplateInformer"]
        CWFTMPL["ClusterWorkflowTemplateInformer"]
    end
    
    INF --> WATCH
    WATCH --> ENQUEUE
    ENQUEUE --> QUEUE
    QUEUE --> WORKERS
    WORKERS --> PROCESS
    PROCESS --> SCHEDULE
    SCHEDULE --> CRON
    KEYLOCK --> PROCESS
    
    SYNC -.-> CRON
    
    K8S --> INF
    WFINF --> SYNC
    PROCESS --> METRICS
    WFTMPL --> PROCESS
    CWFTMPL --> PROCESS
```
Sources: [workflow/cron/controller.go:41-59](), [workflow/cron/controller.go:103-138](), [workflow/cron/controller.go:145-180]()

### Key Controller Methods

- `Run(ctx context.Context)`: Starts the controller with dynamic informers and worker goroutines [workflow/cron/controller.go:103-138]().
- `processNextCronItem(ctx context.Context)`: Processes individual CronWorkflow changes from the rate-limited queue [workflow/cron/controller.go:145-180]().
- `syncAll(ctx context.Context)`: Periodic reconciliation of all CronWorkflows and their child workflows [workflow/cron/controller.go:262-311]().
- `syncCronWorkflow(ctx context.Context, cronWf *v1alpha1.CronWorkflow)`: Handles history cleanup and active workflow reconciliation [workflow/cron/controller.go:313-343]().
- `scheduleCronWorkflow(cronWf *v1alpha1.CronWorkflow)`: Registers the CronWorkflow with the internal cron engine [workflow/cron/controller.go:220-244]().

Sources: [workflow/cron/controller.go:103-138](), [workflow/cron/controller.go:140-214](), [workflow/cron/controller.go:262-311]()

## Workflow Execution Flow

When a schedule triggers, the `cronWfOperationCtx.Run()` method is called [workflow/cron/operator.go:92-94](). This context handles validation, policy enforcement, and workflow submission [workflow/cron/operator.go:96-145]().

**Execution Flow:**

```mermaid
graph TB
    subgraph "Trigger Phase"
        SCHED["Schedule Trigger"]
        RUN["Run()"]
        VALIDATE["validateCronWorkflow"]
        POLICY["enforceRuntimePolicy"]
    end
    
    subgraph "Conversion Phase"
        CONVERT["ConvertCronWorkflowToWorkflowWithProperties"]
        NAME["getChildWorkflowName"]
    end
    
    subgraph "Submission Phase"
        SUBMIT["util.SubmitWorkflow"]
        TRACK["Update Status.Active"]
        PERSIST["persistUpdate"]
    end
    
    subgraph "Policy Checks"
        SUSPEND["Check Suspend"]
        WHEN["Evaluate When Expression"]
        CONCUR["Check ConcurrencyPolicy"]
        STOP["checkStopingCondition"]
    end
    
    SCHED --> RUN
    RUN --> VALIDATE
    VALIDATE --> STOP
    STOP --> POLICY
    POLICY --> SUSPEND
    SUSPEND --> WHEN
    WHEN --> CONCUR
    CONCUR --> CONVERT
    CONVERT --> NAME
    NAME --> SUBMIT
    SUBMIT --> TRACK
    TRACK --> PERSIST
```
Sources: [workflow/cron/operator.go:92-145](), [workflow/cron/operator.go:246-286](), [workflow/cron/operator.go:111-125]()

### Workflow Naming and Metadata

Created workflows follow a naming pattern: `{cronworkflow-name}-{scheduled-time-unix}` [workflow/cron/util.go:14-16](). The system propagates specific labels from the CronWorkflow and adds owner references [workflow/common/convert.go:15-21](), [workflow/common/convert.go:106-106]().

The `ConvertCronWorkflowToWorkflowWithProperties` function handles the conversion process, setting up owner references and copying labels/annotations from `workflowMetadata` [workflow/common/convert.go:34-57](), [workflow/common/convert.go:97-105]().

Sources: [workflow/common/convert.go:15-57](), [workflow/cron/operator.go:129-131]()

## Advanced Features

### Stop Strategies (v3.6+)

The `StopStrategy` allows automatic stopping of CronWorkflows based on an expression [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:76-80]():

```yaml
stopStrategy:
  expression: "cronworkflow.failed >= 3"
```

The expression is evaluated using `govaluate` and can reference `cronworkflow.succeeded` and `cronworkflow.failed` variables [workflow/cron/operator.go:529-549]().

Sources: [workflow/cron/operator.go:529-549](), [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:76-80]()

### Multiple Schedules (v3.6+)

CronWorkflows support multiple cron expressions in the `schedules` field [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:67-70](). The controller processes all schedules and triggers execution for any that match the current time [workflow/cron/controller.go:202-209]().

Sources: [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:67-70](), [workflow/cron/controller.go:202-209]()

### Timezone Handling

The system supports IANA timezone specifications for accurate scheduling [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:61-62](). The `GetScheduleWithTimezoneString` method handles prefixing cron expressions with `CRON_TZ=` directives for the underlying cron engine [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:149-151]().

Sources: [pkg/apis/workflow/v1alpha1/cron_workflow_types.go:61-62](), [docs/cron-workflows.md:75-113]()

### Outstanding Workflow Recovery

The `shouldOutstandingWorkflowsBeRun` mechanism handles missed executions when the controller restarts [workflow/cron/operator.go:308-355](). It checks for schedules that should have run since `LastScheduledTime` and creates workflows if they fall within the `startingDeadlineSeconds` window [workflow/cron/operator.go:338-348]().

Sources: [workflow/cron/operator.go:308-355]()

## API and Security

### API Access

The CronWorkflow API is exposed through Argo Server and supports standard CRUD operations. Argo Server rate limits API requests by default to 1000 per IP per second [docs/argo-server.md:180-180]().

### Security and RBAC

The workflow controller requires specific RBAC permissions to manage CronWorkflows, including `list`, `get`, and `update` verbs for the `cronworkflows` resource [docs/security.md:13-17](). Users typically need read access to visualize these in the UI [docs/security.md:73-73]().

Sources: [docs/argo-server.md:180-180](), [docs/security.md:13-79]()

---

# Page: Artifact Management

# Artifact Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/access-token.md](docs/access-token.md)
- [docs/argo-server-sso-argocd.md](docs/argo-server-sso-argocd.md)
- [docs/argo-server-sso.md](docs/argo-server-sso.md)
- [docs/configure-artifact-repository.md](docs/configure-artifact-repository.md)
- [docs/rest-api.md](docs/rest-api.md)
- [docs/walk-through/artifacts.md](docs/walk-through/artifacts.md)
- [docs/walk-through/hardwired-artifacts.md](docs/walk-through/hardwired-artifacts.md)
- [examples/input-artifact-azure.yaml](examples/input-artifact-azure.yaml)
- [workflow/artifacts/artifacts.go](workflow/artifacts/artifacts.go)
- [workflow/artifacts/azure/azure.go](workflow/artifacts/azure/azure.go)
- [workflow/artifacts/azure/azure_test.go](workflow/artifacts/azure/azure_test.go)
- [workflow/artifacts/common/common.go](workflow/artifacts/common/common.go)
- [workflow/artifacts/gcs/gcs.go](workflow/artifacts/gcs/gcs.go)
- [workflow/artifacts/gcs/gcs_test.go](workflow/artifacts/gcs/gcs_test.go)
- [workflow/artifacts/git/git.go](workflow/artifacts/git/git.go)
- [workflow/artifacts/git/git_test.go](workflow/artifacts/git/git_test.go)
- [workflow/artifacts/hdfs/hdfs.go](workflow/artifacts/hdfs/hdfs.go)
- [workflow/artifacts/http/http.go](workflow/artifacts/http/http.go)
- [workflow/artifacts/http/http_test.go](workflow/artifacts/http/http_test.go)
- [workflow/artifacts/logging/driver.go](workflow/artifacts/logging/driver.go)
- [workflow/artifacts/oss/oss.go](workflow/artifacts/oss/oss.go)
- [workflow/artifacts/raw/raw.go](workflow/artifacts/raw/raw.go)
- [workflow/artifacts/raw/raw_test.go](workflow/artifacts/raw/raw_test.go)
- [workflow/artifacts/s3/errors.go](workflow/artifacts/s3/errors.go)
- [workflow/artifacts/s3/errors_test.go](workflow/artifacts/s3/errors_test.go)
- [workflow/artifacts/s3/s3.go](workflow/artifacts/s3/s3.go)
- [workflow/artifacts/s3/s3_test.go](workflow/artifacts/s3/s3_test.go)

</details>



Artifact Management in Argo Workflows provides a unified system for handling input and output files across different storage backends. This system enables workflows to consume artifacts from various sources and persist outputs to different storage systems through a pluggable driver architecture.

For information about workflow template definitions and execution models, see [Template Execution Models](#2.6). For details about the overall system architecture, see [Architecture](#2).

## Overview

The artifact management system consists of three main components:

1. **Artifact Drivers**: Storage backend implementations for different systems (S3, GCS, Git, etc.) implementing a common interface.
2. **Artifact Server**: HTTP server within the Argo Server providing REST APIs for artifact access and browsing.
3. **Driver Factory**: Component responsible for instantiating appropriate drivers based on artifact configuration and resolving credentials.

### Implementation and Data Flow

The following diagram illustrates how the `NewDriver` factory bridges the gap between the `Workflow` CRD specification and the underlying Go implementation of storage drivers.

**Artifact System: Code Entity Map**
```mermaid
graph TB
    subgraph "CRD Specification Space (wfv1.Artifact)"
        SPEC["wfv1.Artifact"]
        S3_SPEC["Artifact.S3"]
        GCS_SPEC["Artifact.GCS"]
        OSS_SPEC["Artifact.OSS"]
        GIT_SPEC["Artifact.Git"]
        AZURE_SPEC["Artifact.Azure"]
    end
    
    subgraph "Code Implementation Space (Go)"
        FACTORY["artifacts.NewDriver()"]
        INTERFACE["common.ArtifactDriver"]
        
        S3_DRV["s3.ArtifactDriver"]
        GCS_DRV["gcs.ArtifactDriver"]
        OSS_DRV["oss.ArtifactDriver"]
        GIT_DRV["git.ArtifactDriver"]
        AZURE_DRV["azure.ArtifactDriver"]
        PLUG_DRV["plugin.ArtifactDriver"]
    end
    
    SPEC --> FACTORY
    S3_SPEC -.-> S3_DRV
    GCS_SPEC -.-> GCS_DRV
    OSS_SPEC -.-> OSS_DRV
    GIT_SPEC -.-> GIT_DRV
    AZURE_SPEC -.-> AZURE_DRV
    
    FACTORY --> INTERFACE
    INTERFACE -.-> S3_DRV
    INTERFACE -.-> GCS_DRV
    INTERFACE -.-> OSS_DRV
    INTERFACE -.-> GIT_DRV
    INTERFACE -.-> AZURE_DRV
    INTERFACE -.-> PLUG_DRV
```
Sources: [workflow/artifacts/artifacts.go:26-35](), [workflow/artifacts/common/common.go:11-32](), [workflow/artifacts/s3/s3.go:121-135](), [workflow/artifacts/azure/azure.go:29-34]()

## Artifact Driver Interface

All storage backends implement the `ArtifactDriver` interface, providing a consistent API for artifact operations. This abstraction allows the workflow executor and the Argo Server to interact with files regardless of the underlying storage technology.

| Method | Purpose |
|--------|---------|
| `Load()` | Download artifact from remote storage to a local filesystem path. |
| `OpenStream()` | Open a `io.ReadCloser` for streaming data directly from storage. |
| `Save()` | Upload a local file or directory to the remote storage backend. |
| `SaveStream()` | Stream data from an `io.Reader` directly to storage (v4.1 feature). |
| `Delete()` | Remove an artifact from storage (used in Garbage Collection). |
| `ListObjects()` | List contents of a directory-style artifact. |
| `IsDirectory()` | Determine if the artifact key represents a directory/prefix. |

Sources: [workflow/artifacts/common/common.go:11-32]()

## Driver Factory (`NewDriver`)

The `NewDriver` function in `workflow/artifacts/artifacts.go` serves as the central factory. It performs the following technical steps:
1. **Secret Resolution**: Uses a `resource.Interface` to fetch Kubernetes secrets for credentials such as `accessKeySecret`, `secretKeySecret`, or `serviceAccountKey`. [workflow/artifacts/artifacts.go:48-67]()
2. **Configuration Mapping**: Maps the `wfv1.Artifact` fields to driver-specific structs (e.g., mapping `art.S3.Endpoint` to `s3.ArtifactDriver.Endpoint`). [workflow/artifacts/artifacts.go:95-109]()
3. **Tracing Injection**: Wraps HTTP clients with OpenTelemetry instrumentation via `tracing.WrapHTTPArtifactClient`. [workflow/artifacts/artifacts.go:164-164]()
4. **Logging Wrapper**: Wraps the resulting driver in a logging decorator to capture operation metadata. [workflow/artifacts/artifacts.go:34-34]()

Sources: [workflow/artifacts/artifacts.go:29-190]()

## Supported Storage Backends

### S3-Compatible Storage
The S3 driver supports AWS S3 and MinIO. It uses the MinIO Go SDK for core operations.
- **Authentication**: Supports IRSA (IAM Roles for Service Accounts), static Access/Secret keys, and IAM Assume Role. [docs/configure-artifact-repository.md:145-218]()
- **Encryption**: Supports KMS (`KmsKeyID`), Server-Side Encryption with Customer Keys (SSE-C), and standard SSE. [workflow/artifacts/s3/s3.go:78-83](), [workflow/artifacts/artifacts.go:69-85]()
- **Addressing Styles**: Supports "path", "virtual-hosted", or "auto-detect" addressing styles. [workflow/artifacts/s3/s3.go:88-92]()

### Google Cloud Storage (GCS)
The GCS driver utilizes the official Google Cloud Storage Go SDK.
- **Authentication**: Supports Service Account JSON keys or Workload Identity (defaulting to the pod's identity). [workflow/artifacts/gcs/gcs.go:76-82]()
- **Directory Handling**: GCS is flat; the driver simulates hierarchy by listing objects with prefixes and handling delimiters. [workflow/artifacts/gcs/gcs.go:187-217]()

### Azure Blob Storage
The Azure driver provides integration with Azure Blob Storage.
- **Authentication**: Supports Shared Key, SAS (Shared Access Signature) tokens, and `azidentity.NewDefaultAzureCredential` for Managed Identity/SDK credentials. [workflow/artifacts/azure/azure.go:52-81]()
- **Implementation**: Uses `azblob` and `container` clients from the Azure SDK for Go. [workflow/artifacts/azure/azure.go:16-19]()

### Alibaba Cloud OSS
The OSS driver provides integration with Alibaba Cloud Object Storage Service.
- **Transient Errors**: Implements specific retry logic for codes like `RequestTimeout` and `QuotaExceeded.Refresh`. [workflow/artifacts/oss/oss.go:41-49]()
- **Security**: Supports `SecurityToken` for temporary credentials and `UseSDKCreds` for provider chains. [workflow/artifacts/oss/oss.go:101-118]()

### Git Repositories
The Git driver allows using a repository as an input artifact.
- **Logic**: Uses `go-git` to perform `PlainClone` and `Checkout`. [workflow/artifacts/git/git.go:127-186]()
- **Limitation**: Git is currently only supported as an **input** artifact; `Save()` and `SaveStream()` return a `CodeBadRequest` error. [workflow/artifacts/git/git.go:81-88]()

### HTTP and Artifactory
The HTTP driver handles generic URLs and JFrog Artifactory.
- **Authentication**: Supports Basic Auth, OAuth2 (Client Credentials flow), and Client Certificates. [workflow/artifacts/artifacts.go:113-164]()
- **SaveStream Feature**: Supports streaming uploads. If `SaveStreamViaFile` is enabled, it buffers to a temp file to support 307 redirects (common in WebHDFS). [workflow/artifacts/http/http.go:171-181]()

## v4.0 Plugin-Based Artifact Drivers

Starting in v4.0, Argo Workflows supports external artifact drivers via a plugin mechanism. This allows users to implement custom storage backends without modifying the core Argo codebase.

**Plugin Driver Data Flow**
```mermaid
graph LR
    subgraph "Argo Workflow Controller"
        DRV["plugin.ArtifactDriver"]
    end
    
    subgraph "External Plugin Service"
        SVC["Plugin HTTP Server"]
        STORE["Custom Storage (e.g. IPFS, FTP)"]
    end
    
    DRV -- "HTTP POST /api/v1/artifact.load" --> SVC
    DRV -- "HTTP POST /api/v1/artifact.save" --> SVC
    SVC <--> STORE
```
Sources: [workflow/artifacts/artifacts.go:17-17](), [workflow/artifacts/plugin/plugin.go:1-20]()

## v4.1 Input Artifact Upload and SaveStream

v4.1 introduces enhanced capabilities for artifact ingestion and streaming.

### Input Artifact Upload
Users can upload files directly through the Argo UI before submitting a workflow.
- **Storage**: Files are written to `uploads/{namespace}/{uuid}/{filename}` in the configured artifact repository. [docs/configure-artifact-repository.md:35-36]()
- **Cleanup**: Operators should configure lifecycle/TTL rules on the `uploads/` prefix to reclaim space from abandoned uploads (workflows never submitted). [docs/configure-artifact-repository.md:40-41]()

### SaveStream Feature
The `SaveStream` method allows drivers to upload data directly from an `io.Reader` without first writing the entire content to the local disk. This is particularly useful for large datasets or streaming outputs from processes.
- **Implementation**: Most drivers (S3, GCS, OSS, Azure) implement this by passing the reader directly to their respective SDK's upload functions. [workflow/artifacts/s3/s3.go:235-245](), [workflow/artifacts/oss/oss.go:215-225]()
- **HTTP/WebHDFS**: The HTTP driver can optionally buffer the stream to a temp file (`SaveStreamViaFile`) to support protocols requiring request retries or redirects. [workflow/artifacts/http/http.go:171-175]()

## Artifact Server and API

The Argo Server hosts an `ArtifactServer` that facilitates artifact downloads via the UI and CLI.

**Request Lifecycle: Code Flow**
```mermaid
sequenceDiagram
    participant User as HTTP Client
    participant AS as server/artifacts/ArtifactServer
    participant GK as auth.Gatekeeper
    participant HY as hydrator.Hydrator
    participant DF as artifacts.NewDriver
    
    User->>AS: GET /artifacts/{namespace}/{workflow}/{node}/{artifact}
    AS->>GK: Context Check (RBAC)
    AS->>HY: Hydrate(workflow)
    Note over AS,HY: Fetches workflow from DB/K8s
    AS->>DF: NewDriver(artifactSpec)
    DF-->>AS: ArtifactDriver Instance
    AS->>User: Stream data (driver.OpenStream)
```
Sources: [server/artifacts/artifact_server.go:34-42](), [server/artifacts/artifact_server.go:78-150]()

## Garbage Collection (GC)

Artifact GC ensures that storage costs are managed by deleting artifacts when they are no longer needed.
- **Strategies**: `OnWorkflowCompletion` (deleted when the workflow finishes) or `OnWorkflowDeletion` (deleted when the CRD is removed). [docs/walk-through/artifacts.md:162-163]()
- **Implementation**: The controller identifies artifacts with GC policies and calls the `Delete()` method on the corresponding `ArtifactDriver`. [workflow/artifacts/common/common.go:21-21]()
- **Support Matrix**: Supported by S3, GCS, Azure, and OSS. Not supported by Git, Raw, or HTTP. [docs/configure-artifact-repository.md:8-19]()

## emptyDir Usage Patterns

For high-performance local scratch space, workflows often use `emptyDir` volumes. While not a managed "artifact backend" in the sense of remote storage, `emptyDir` is frequently used as the `path` for artifacts that are only needed during the lifecycle of a single Pod, or to store large intermediate files before they are uploaded to a persistent backend.

Sources: [docs/walk-through/artifacts.md:69-92]()

---

# Page: Variables and Parameters

# Variables and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/enhanced-depends-logic.md](docs/enhanced-depends-logic.md)
- [examples/expression-destructure-json-complex.yaml](examples/expression-destructure-json-complex.yaml)
- [test/e2e/expr_lang_test.go](test/e2e/expr_lang_test.go)
- [test/e2e/functional/dag-omitted-output-ref.yaml](test/e2e/functional/dag-omitted-output-ref.yaml)
- [test/e2e/functional/dag-skipped-output-ref.yaml](test/e2e/functional/dag-skipped-output-ref.yaml)
- [test/e2e/functional/steps-skipped-output-ref.yaml](test/e2e/functional/steps-skipped-output-ref.yaml)
- [util/archive/archive.go](util/archive/archive.go)
- [util/archive/archive_test.go](util/archive/archive_test.go)
- [util/expr/env/env.go](util/expr/env/env.go)
- [util/template/expression_template.go](util/template/expression_template.go)
- [util/template/expression_template_test.go](util/template/expression_template_test.go)
- [util/template/replace.go](util/template/replace.go)
- [util/template/replace_test.go](util/template/replace_test.go)
- [util/template/resolve_var.go](util/template/resolve_var.go)
- [util/template/resolve_var_test.go](util/template/resolve_var_test.go)
- [util/template/simple_template.go](util/template/simple_template.go)
- [util/template/template.go](util/template/template.go)
- [util/template/template_test.go](util/template/template_test.go)
- [util/template/validate_test.go](util/template/validate_test.go)
- [workflow/common/ancestry.go](workflow/common/ancestry.go)
- [workflow/common/ancestry_test.go](workflow/common/ancestry_test.go)
- [workflow/controller/scope.go](workflow/controller/scope.go)
- [workflow/controller/scope_test.go](workflow/controller/scope_test.go)

</details>



## Purpose and Scope

This page details the variables and parameters system in Argo Workflows. It covers the internal mechanisms for parameter passing, scope resolution, expression evaluation, and variable substitution. It describes how the controller manages data flow between workflow nodes and the implementation of the expression template engine.

For information about template definitions, see [Template Execution Models](./2.6). For artifact passing (which handles file-based data), see [Artifact System](./2.8).

## Overview

Variables and parameters provide the dynamic data backbone of Argo Workflows, enabling:
- Passing values into templates via `inputs`.
- Referencing metadata (e.g., `workflow.name`).
- Accessing outputs from previous steps/tasks (e.g., `steps.a.outputs.result`).
- Advanced logic via the Expression Template engine.

The core substitution logic resides in the `util/template` package, which handles both simple tag replacement and complex expression evaluation [util/template/replace.go:1-20]().

## Variable Syntax and Evaluation

Argo Workflows supports two primary substitution modes:

| Mode | Syntax | Implementation |
| :--- | :--- | :--- |
| **Simple** | `{{variable}}` | `simpleReplace` [util/template/simple_template.go:1-15]() |
| **Expression** | `{{=expression}}` | `expressionReplace` [util/template/expression_template.go:205-230]() |

### The Expression Template Engine
Expression templates (prefixed with `=`) use the `expr-lang` library [util/template/expression_template.go:15-17](). This engine provides a robust environment for runtime logic, including:
- **Sprig Functions**: A large library of helper functions (e.g., `sprig.int`, `sprig.upper`) [util/expr/env/env.go:6-28]().
- **JSON Handling**: Built-in `jsonpath` and `toJson` functions [util/expr/env/env.go:26-38]().
- **Safe Navigation**: Support for nil-coalescing (`??`) and optional chaining (`?.`) to handle missing optional parameters [util/template/expression_template.go:166-178]().

### Late-Binding Variables
Certain variables are considered "late-binding" because their values are only known at specific execution points. These include `item`, `retries`, and `workflow.status` [util/template/expression_template.go:30-41](). The engine identifies these identifiers to prevent premature resolution [util/template/expression_template.go:59-73]().

## Variable Scoping and Resolution

### Scope Implementation
The `wfScope` struct manages the variables available during template execution [workflow/controller/scope.go:24-27](). It encapsulates a `variables.Scope` and provides methods to resolve references against the current execution context.

```mermaid
classDiagram
    class wfScope {
        -tmpl *v1alpha1.Template
        -scope *variables.Scope
        +createScope(tmpl) wfScope
        +resolveVar(v string) (string, any, error)
        +getParametersAny(globals) map[string]any
    }
    class wfOperationCtx {
        -globalParams common.Parameters
        +addSkippedNodeOutputsToScope(...)
    }
    wfOperationCtx ..> wfScope : builds
    wfScope ..> TemplateEngine : calls Replace
```
**Diagram: Variable Scope Entities**
*Sources: [workflow/controller/scope.go:24-45](), [workflow/controller/operator.go:85-87]()*

### Resolution Logic
When the controller encounters a tag, it calls `resolveVar` which looks up the value in the scope's internal map [workflow/controller/scope.go:155-163](). 

**Handling Absent Optionals:**
If a task is skipped or omitted, it may not produce an output. Argo uses a sentinel value `common.AbsentOptionalArgumentValue` to prevent substitution errors, allowing downstream templates to use their own defaults [workflow/controller/scope.go:92-106](). The `addSkippedNodeOutputsToScope` function ensures that these missing outputs are explicitly registered in the scope as `nil` (skipped) rather than being left undefined, which would cause the workflow to hang [workflow/controller/scope.go:108-151]().

## DAG Parameter Aggregation and Dependencies

In Directed Acyclic Graphs (DAGs), parameters flow between tasks based on the `depends` or `dependencies` fields.

### Enhanced Depends Logic
The `depends` field allows for boolean logic and status-specific dependencies (e.g., `task-a.Succeeded || task-b.Failed`) [docs/enhanced-depends-logic.md:10-23]().
- **Operands**: `<task-name>.<result>` where result can be `Succeeded`, `Failed`, `Errored`, `Skipped`, `Omitted`, or `Daemoned` [workflow/common/ancestry.go:22-31]().
- **Logic Resolution**: The controller expands simple task names into a default success condition: `(task.Succeeded || task.Skipped || task.Daemoned)` [workflow/common/ancestry.go:124-137]().

### Ancestry and Data Flow
The controller calculates task ancestry to ensure data is available. `GetTaskAncestry` returns a list of ancestor tasks ordered by their finish time, facilitating the resolution of global artifacts and parameters [workflow/common/ancestry.go:141-167]().

```mermaid
graph TD
    DAG["DAGTask.Depends"] --> Parser["GetTaskDependencies (ancestry.go)"]
    Parser --> Logic["expandDependency (ancestry.go)"]
    Logic --> Eval["Expression Evaluation"]
    Eval --> Scope["wfScope.scope (scope.go)"]
    Scope --> Execution["Pod Creation / Template Execution"]
```
**Diagram: DAG Dependency to Scope Flow**
*Sources: [workflow/common/ancestry.go:52-88](), [workflow/controller/scope.go:117-142]()*

## Variable Substitution Implementation

The substitution process involves multiple passes to handle nested tags (e.g., `{{outer-{{inner}}}}`).

1. **Pass 1**: The engine identifies the innermost tags.
2. **Pass 2**: Tags are resolved and replaced textually.
3. **Pass 3**: If new tags are revealed (from the values of previous tags), the process repeats [util/template/template_test.go:93-119]().

### Strict vs. Non-Strict Replacement
- **Non-Strict**: Used when some variables might not be available yet (e.g., during initial workflow validation). Unresolved tags are left as-is [util/template/replace_test.go:30-34]().
- **Strict**: Used during actual pod creation. Any missing required identifier triggers an error [util/template/expression_template.go:75-102](). The `guardVisitor` ensures that identifiers protected by nil-coalescing (`??`) do not trigger strict missing-variable errors [util/template/expression_template.go:157-178]().

## Performance and Limits

### Offloading Large Parameters
If parameters or template results are too large to fit within Kubernetes resource limits (e.g., in the Workflow object status), Argo offloads them to an external database or ConfigMap. The `wfOperationCtx` handles this dehydration/hydration process during reconciliation [workflow/controller/operator.go:71-119]().

### Recursion Depth
The controller tracks `currentStackDepth` in the `wfOperationCtx` to prevent infinite recursion in template references [workflow/controller/operator.go:116-119]().

**Sources:**
- Expression Engine: [util/template/expression_template.go:1-102](), [util/expr/env/env.go:1-51]()
- Scope Management: [workflow/controller/scope.go:1-163]()
- DAG Logic: [workflow/common/ancestry.go:1-183](), [docs/enhanced-depends-logic.md:1-78]()
- Substitution Tests: [util/template/replace_test.go:1-106](), [util/template/template_test.go:1-152]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/jsonschema/schema.json](api/jsonschema/schema.json)
- [api/openapi-spec/swagger.json](api/openapi-spec/swagger.json)
- [docs/fields.md](docs/fields.md)
- [docs/swagger.md](docs/swagger.md)
- [manifests/base/crds/full/argoproj.io_clusterworkflowtemplates.yaml](manifests/base/crds/full/argoproj.io_clusterworkflowtemplates.yaml)
- [manifests/base/crds/full/argoproj.io_cronworkflows.yaml](manifests/base/crds/full/argoproj.io_cronworkflows.yaml)
- [manifests/base/crds/full/argoproj.io_workflows.yaml](manifests/base/crds/full/argoproj.io_workflows.yaml)
- [manifests/base/crds/full/argoproj.io_workflowtemplates.yaml](manifests/base/crds/full/argoproj.io_workflowtemplates.yaml)
- [persist/sqldb/workflow_archive_test.go](persist/sqldb/workflow_archive_test.go)
- [pkg/apiclient/_.primary.swagger.json](pkg/apiclient/_.primary.swagger.json)
- [pkg/apiclient/workflow/workflow.pb.go](pkg/apiclient/workflow/workflow.pb.go)
- [pkg/apiclient/workflow/workflow.proto](pkg/apiclient/workflow/workflow.proto)
- [pkg/apis/workflow/v1alpha1/generated.pb.go](pkg/apis/workflow/v1alpha1/generated.pb.go)
- [pkg/apis/workflow/v1alpha1/generated.proto](pkg/apis/workflow/v1alpha1/generated.proto)
- [pkg/apis/workflow/v1alpha1/openapi_generated.go](pkg/apis/workflow/v1alpha1/openapi_generated.go)
- [pkg/apis/workflow/v1alpha1/workflow_types.go](pkg/apis/workflow/v1alpha1/workflow_types.go)
- [pkg/apis/workflow/v1alpha1/workflow_types_test.go](pkg/apis/workflow/v1alpha1/workflow_types_test.go)
- [pkg/apis/workflow/v1alpha1/zz_generated.deepcopy.go](pkg/apis/workflow/v1alpha1/zz_generated.deepcopy.go)
- [sdks/java/client/docs/ArtifactServiceApi.md](sdks/java/client/docs/ArtifactServiceApi.md)
- [sdks/java/client/docs/WorkflowServiceApi.md](sdks/java/client/docs/WorkflowServiceApi.md)
- [ui/src/shared/services/workflows-service.ts](ui/src/shared/services/workflows-service.ts)
- [ui/src/workflows/components/workflow-details/workflow-details.tsx](ui/src/workflows/components/workflow-details/workflow-details.tsx)

</details>



This page provides comprehensive documentation for Argo Workflows' REST and gRPC APIs, including OpenAPI specifications, service endpoints, and data models. The APIs enable programmatic interaction with workflows, templates, and related resources.

For information about using the CLI to interact with workflows, see [CLI Reference](#3.2). For details about the Web UI interface, see [Web UI](#3.3).

## API Architecture Overview

Argo Workflows exposes both REST and gRPC APIs through the `argo-server` component. The APIs are automatically generated from Go type definitions and Protocol Buffer specifications, ensuring consistency between the two interfaces.

Title: API Gateway and Service Layer
```mermaid
graph TB
    subgraph "Client Applications"
        CLI["argo CLI"]
        WebUI["Web UI"]
        SDK["Client SDKs"]
        Custom["Custom Applications"]
    end
    
    subgraph "argo-server"
        GRPC["gRPC API Server"]
        REST["REST API (grpc-gateway)"]
        Auth["auth.Gatekeeper"]
    end
    
    subgraph "Core Services"
        WFS["workflow.WorkflowServer"]
        AWFS["workflowarchive.ArchivedWorkflowServer"] 
        CWTS["clusterworkflowtemplate.ClusterWorkflowTemplateServer"]
        WTS["workflowtemplate.WorkflowTemplateServer"]
        CWS["cronworkflow.CronWorkflowServer"]
        IS["info.InfoServer"]
        ES["event.EventServer"]
        AS["artifacts.ArtifactServer"]
    end
    
    subgraph "Data Layer"
        K8S["Kubernetes API"]
        DB["sqldb.WorkflowArchive"]
        ARTIFACTS["artifacts.ArtifactServer"]
        OFFLOAD["sqldb.OffloadNodeStatusRepo"]
    end
    
    CLI --> GRPC
    WebUI --> REST
    SDK --> GRPC
    Custom --> REST
    
    REST --> GRPC
    GRPC --> Auth
    
    Auth --> WFS
    Auth --> AWFS
    Auth --> CWTS
    Auth --> WTS
    Auth --> CWS
    Auth --> IS
    Auth --> ES
    Auth --> AS
    
    WFS --> K8S
    WFS --> OFFLOAD
    AWFS --> DB
    CWTS --> K8S
    WTS --> K8S
    CWS --> K8S
    IS --> K8S
    ES --> K8S
    
    WFS --> ARTIFACTS
    AWFS --> ARTIFACTS
```
Sources: [api/openapi-spec/swagger.json:1-20](), [pkg/apis/workflow/v1alpha1/generated.proto:1-20]()

The REST API is implemented using `grpc-gateway`, which automatically translates HTTP requests to gRPC calls. This architecture provides a consistent interface while supporting both protocol preferences. The server handles authentication, rate limiting, and routing requests to the appropriate service implementations.

## API Services

The Argo Workflows API is organized into several core services, each handling specific resource types and operations.

Title: API Service Methods and Capabilities
```mermaid
graph LR
    subgraph "Workflow Management"
        WFS["WorkflowService<br/>- ListWorkflows<br/>- CreateWorkflow<br/>- GetWorkflow<br/>- DeleteWorkflow<br/>- WatchWorkflows<br/>- WatchEvents<br/>- SubmitWorkflow<br/>- ResubmitWorkflow<br/>- RetryWorkflow<br/>- ResumeWorkflow<br/>- SuspendWorkflow<br/>- StopWorkflow<br/>- TerminateWorkflow<br/>- LintWorkflow<br/>- PodLogs"]
        
        AWFS["ArchivedWorkflowService<br/>- ListArchivedWorkflows<br/>- GetArchivedWorkflow<br/>- DeleteArchivedWorkflow<br/>- ResubmitArchivedWorkflow<br/>- RetryArchivedWorkflow<br/>- ListArchivedWorkflowLabelKeys<br/>- ListArchivedWorkflowLabelValues"]
    end
    
    subgraph "Template Management"
        WTS["WorkflowTemplateService<br/>- ListWorkflowTemplates<br/>- CreateWorkflowTemplate<br/>- GetWorkflowTemplate<br/>- UpdateWorkflowTemplate<br/>- DeleteWorkflowTemplate<br/>- LintWorkflowTemplate"]
        
        CWTS["ClusterWorkflowTemplateService<br/>- ListClusterWorkflowTemplates<br/>- CreateClusterWorkflowTemplate<br/>- GetClusterWorkflowTemplate<br/>- UpdateClusterWorkflowTemplate<br/>- DeleteClusterWorkflowTemplate<br/>- LintClusterWorkflowTemplate"]
    end
    
    subgraph "Scheduling"
        CWS["CronWorkflowService<br/>- ListCronWorkflows<br/>- CreateCronWorkflow<br/>- GetCronWorkflow<br/>- UpdateCronWorkflow<br/>- DeleteCronWorkflow<br/>- ResumeCronWorkflow<br/>- SuspendCronWorkflow<br/>- LintCronWorkflow"]
    end
    
    subgraph "System Services"
        IS["InfoService<br/>- GetInfo<br/>- GetVersion<br/>- GetUserInfo<br/>- CollectEvent<br/>- GetColumns"]
        
        ES["EventService<br/>- ListWorkflowEventBindings<br/>- ReceiveEvent"]
        
        AS["ArtifactService<br/>- GetInputArtifact<br/>- GetInputArtifactByUID<br/>- GetOutputArtifact<br/>- GetOutputArtifactByUID<br/>- GetArtifactFile<br/>- SearchArtifacts"]
    end
```
Sources: [api/openapi-spec/swagger.json:19-390]()

### Core API Endpoints

The following table summarizes the primary REST API endpoints:

| Service | Endpoint Pattern | Purpose |
|---------|------------------|---------|
| `WorkflowService` | `/api/v1/workflows/{namespace}` | Workflow CRUD operations |
| `ArchivedWorkflowService` | `/api/v1/archived-workflows` | Archived workflow management |
| `WorkflowTemplateService` | `/api/v1/workflow-templates/{namespace}` | Template management (namespaced) |
| `ClusterWorkflowTemplateService` | `/api/v1/cluster-workflow-templates` | Template management (cluster-scoped) |
| `CronWorkflowService` | `/api/v1/cron-workflows/{namespace}` | Scheduled workflow management |
| `InfoService` | `/api/v1/info` | System information and metadata |
| `EventService` | `/api/v1/events/{namespace}` | Event-driven workflow triggers |
| `ArtifactService` | `/api/v1/artifacts/{namespace}/{name}` | Artifact access and management |

Sources: [api/openapi-spec/swagger.json:19-390]()

## Data Models and Schemas

The API data models are defined using Go structs in the `v1alpha1` package with JSON and Protobuf serialization tags. Core resource types follow Kubernetes API conventions.

Title: Core Resource Hierarchy and Relationships
```mermaid
graph TB
    subgraph "Core Resources"
        Workflow["Workflow<br/>- metadata: ObjectMeta<br/>- spec: WorkflowSpec<br/>- status: WorkflowStatus"]
        
        WorkflowTemplate["WorkflowTemplate<br/>- metadata: ObjectMeta<br/>- spec: WorkflowSpec"]
        
        ClusterWorkflowTemplate["ClusterWorkflowTemplate<br/>- metadata: ObjectMeta<br/>- spec: WorkflowSpec"]
        
        CronWorkflow["CronWorkflow<br/>- metadata: ObjectMeta<br/>- spec: CronWorkflowSpec<br/>- status: CronWorkflowStatus"]
    end
    
    subgraph "Specification Types"
        WorkflowSpec["WorkflowSpec<br/>- templates: []Template<br/>- entrypoint: string<br/>- arguments: Arguments<br/>- volumes: []Volume<br/>- serviceAccountName: string<br/>- ttlStrategy: TTLStrategy<br/>- podGC: PodGC<br/>- artifactGC: WorkflowLevelArtifactGC"]
        
        Template["Template<br/>- name: string<br/>- inputs: Inputs<br/>- outputs: Outputs<br/>- container: Container<br/>- script: ScriptTemplate<br/>- dag: DAGTemplate<br/>- steps: []ParallelSteps<br/>- http: HTTP<br/>- plugin: Plugin"]
        
        CronWorkflowSpec["CronWorkflowSpec<br/>- schedules: []string<br/>- workflowSpec: WorkflowSpec<br/>- concurrencyPolicy: string<br/>- suspend: bool<br/>- timezone: string"]
    end
    
    subgraph "Status Types"
        WorkflowStatus["WorkflowStatus<br/>- phase: NodePhase<br/>- startedAt: Time<br/>- finishedAt: Time<br/>- nodes: map[string]NodeStatus<br/>- artifactRepositoryRef: ArtifactRepositoryRefStatus<br/>- artifactGCStatus: ArtGCStatus"]
        
        NodeStatus["NodeStatus<br/>- id: string<br/>- name: string<br/>- displayName: string<br/>- phase: NodePhase<br/>- type: NodeType<br/>- children: []string<br/>- outputs: Outputs<br/>- resourcesDuration: ResourcesDuration"]
    end
    
    Workflow --> WorkflowSpec
    Workflow --> WorkflowStatus
    WorkflowTemplate --> WorkflowSpec
    ClusterWorkflowTemplate --> WorkflowSpec
    CronWorkflow --> CronWorkflowSpec
    
    WorkflowSpec --> Template
    WorkflowStatus --> NodeStatus
```
Sources: [pkg/apis/workflow/v1alpha1/workflow_types.go:180-185](), [pkg/apis/workflow/v1alpha1/generated.proto:33-44](), [manifests/base/crds/full/argoproj.io_cronworkflows.yaml:56-63]()

### Key Data Types

The API uses several fundamental types defined in the `v1alpha1` package:

- **`Workflow`**: The primary execution unit containing templates and runtime status [pkg/apis/workflow/v1alpha1/workflow_types.go:182-187]().
- **`WorkflowSpec`**: Defines the workflow structure, templates, and execution parameters [manifests/base/crds/full/argoproj.io_workflows.yaml:55-126]().
- **`Template`**: Individual workflow steps with various execution types (Container, Script, DAG, Steps, HTTP, Plugin) [pkg/apis/workflow/v1alpha1/workflow_types.go:43-59]().
- **`NodeStatus`**: Runtime status of individual workflow nodes [pkg/apis/workflow/v1alpha1/generated.pb.go:198]().
- **`Arguments`**: Parameters and artifacts passed between workflow components [pkg/apis/workflow/v1alpha1/generated.proto:34-44]().
- **`Artifact`**: File or data artifacts with storage location information [pkg/apis/workflow/v1alpha1/generated.proto:60-105]().
- **`ArtifactGC`**: Configuration for artifact garbage collection [pkg/apis/workflow/v1alpha1/generated.proto:108-118]().
- **`PodGC`**: Configuration for pod garbage collection [pkg/apis/workflow/v1alpha1/workflow_types.go:135-157]().
- **`NodePhase`**: Enumeration of node states (Pending, Running, Succeeded, Skipped, Failed, Error, Omitted) [pkg/apis/workflow/v1alpha1/workflow_types.go:83-98]().

### Template Types

Argo Workflows supports multiple template types for different execution patterns:

Title: Supported Template Execution Models
```mermaid
graph TD
    Template["Template"]
    
    Container["TemplateTypeContainer<br/>container: Container"]
    ContainerSet["TemplateTypeContainerSet<br/>containerSet: ContainerSetTemplate"]
    Script["TemplateTypeScript<br/>script: ScriptTemplate"]
    Resource["TemplateTypeResource<br/>resource: ResourceTemplate"]
    DAG["TemplateTypeDAG<br/>dag: DAGTemplate"]
    Steps["TemplateTypeSteps<br/>steps: []ParallelSteps"]
    Suspend["TemplateTypeSuspend<br/>suspend: SuspendTemplate"]
    Data["TemplateTypeData<br/>data: Data"]
    HTTP["TemplateTypeHTTP<br/>http: HTTP"]
    Plugin["TemplateTypePlugin<br/>plugin: Plugin"]
    
    Template --> Container
    Template --> ContainerSet
    Template --> Script
    Template --> Resource
    Template --> DAG
    Template --> Steps
    Template --> Suspend
    Template --> Data
    Template --> HTTP
    Template --> Plugin
```
Sources: [pkg/apis/workflow/v1alpha1/workflow_types.go:47-59]()

## Code Generation and Schema Maintenance

The API implementation leverages extensive code generation to maintain consistency between Go definitions, Protobuf, and OpenAPI/JSON schemas.

Title: API Schema Generation Pipeline
```mermaid
graph LR
    subgraph "Source Definitions"
        GoTypes["Go Structs<br/>pkg/apis/workflow/v1alpha1"]
        ProtoTypes["Protocol Buffers<br/>generated.proto"]
    end
    
    subgraph "Code Generation"
        OpenAPIGen["openapi-gen"]
        ProtoGen["protoc-gen-gogo"]
        DeepCopyGen["deepcopy-gen"]
    end
    
    subgraph "Generated Artifacts"
        OpenAPIGo["openapi_generated.go"]
        ProtoPB["generated.pb.go"]
        DeepCopyGo["zz_generated.deepcopy.go"]
        Swagger["swagger.json"]
        JSONSchema["schema.json"]
    end
    
    GoTypes --> OpenAPIGen
    GoTypes --> ProtoGen
    GoTypes --> DeepCopyGen
    
    OpenAPIGen --> OpenAPIGo
    ProtoGen --> ProtoPB
    DeepCopyGen --> DeepCopyGo
    
    OpenAPIGo --> Swagger
    Swagger --> JSONSchema
```
Sources: [pkg/apis/workflow/v1alpha1/openapi_generated.go:4-15](), [pkg/apis/workflow/v1alpha1/generated.pb.go:1-5](), [pkg/apis/workflow/v1alpha1/zz_generated.deepcopy.go:4-16](), [api/openapi-spec/swagger.json:1-12](), [api/jsonschema/schema.json:1-4]()

### Schema Components
- **OpenAPI Spec**: The [api/openapi-spec/swagger.json]() file provides the full REST API definition, used for generating documentation and client libraries.
- **JSON Schema**: The [api/jsonschema/schema.json]() file provides validation rules for workflow manifests, used by IDEs and the `argo lint` command.
- **Protobuf**: The [pkg/apis/workflow/v1alpha1/generated.proto]() and [pkg/apis/workflow/v1alpha1/generated.pb.go]() files define the binary gRPC interface.
- **DeepCopy**: The [pkg/apis/workflow/v1alpha1/zz_generated.deepcopy.go]() file provides required methods for Kubernetes controller runtime compatibility.

## Request and Response Patterns

### Standard List Parameters
Most `List` operations in the API support standard Kubernetes-style options:

| Parameter | Type | Description |
|-----------|------|-------------|
| `listOptions.labelSelector` | string | Filter by labels [api/openapi-spec/swagger.json:30]() |
| `listOptions.fieldSelector` | string | Filter by fields [api/openapi-spec/swagger.json:36]() |
| `listOptions.limit` | int64 | Maximum number of results [api/openapi-spec/swagger.json:74]() |
| `listOptions.continue` | string | Token for pagination [api/openapi-spec/swagger.json:80]() |
| `listOptions.watch` | boolean | Stream resource updates [api/openapi-spec/swagger.json:42]() |

### Response Formats
API responses use standard JSON formats. Successful responses typically return the requested object or a list of objects, while errors follow the `grpc-gateway` error structure. [api/openapi-spec/swagger.json:1-10]()

Sources: [api/openapi-spec/swagger.json:20-82](), [pkg/apis/workflow/v1alpha1/workflow_types.go:1-32]()

---

# Page: Operations Guide

# Operations Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [config/controller.go](config/controller.go)
- [config/controller_test.go](config/controller_test.go)
- [docs/workflow-controller-configmap.md](docs/workflow-controller-configmap.md)
- [docs/workflow-controller-configmap.yaml](docs/workflow-controller-configmap.yaml)
- [manifests/quick-start-minimal.yaml](manifests/quick-start-minimal.yaml)
- [manifests/quick-start-mysql.yaml](manifests/quick-start-mysql.yaml)
- [manifests/quick-start-postgres.yaml](manifests/quick-start-postgres.yaml)
- [util/sqldb/connection_timeout_test.go](util/sqldb/connection_timeout_test.go)
- [util/sqldb/sqldb.go](util/sqldb/sqldb.go)
- [util/sqldb/sqldb_test.go](util/sqldb/sqldb_test.go)
- [workflow/controller/config.go](workflow/controller/config.go)
- [workflow/controller/config_test.go](workflow/controller/config_test.go)

</details>



This guide provides comprehensive operational documentation for deploying, configuring, and maintaining Argo Workflows in production environments. It covers installation procedures, configuration management, authentication, monitoring, resource management, and high availability for cluster operators and platform teams.

For workflow creation and API usage, see [User Guide](#3). For development and extension topics, see [Developer Guide](#5). For architectural details, see [Architecture](#2).

## Operational Architecture Overview

Argo Workflows consists of three main operational components that require separate deployment, configuration, and operational considerations. The system utilizes a `workflow-controller-configmap` to manage global settings and supports persistent storage via SQL databases.

### Deployment Components

```mermaid
graph TB
    subgraph "Control Plane - argo namespace"
        [workflow-controller] --> [Config]
        [argo-server] --> [Config]
        [Config] -- "config/config.go" --> [workflow-controller-configmap]
    end
    
    subgraph "Persistence Layer"
        [workflow-controller] -- "persist/sqldb" --> [SQL_DB]
        [SQL_DB] -- "Postgres/MySQL" --> [Tables]
    end
    
    subgraph "Workflow Execution"
        [workflow-controller] -- "Reconcile" --> [Workflow_Pods]
        [Workflow_Pods] -- "argoexec" --> [Emissary_Executor]
    end
    
    subgraph "Monitoring"
        [workflow-controller] -- "Prometheus" --> [Metrics_9090]
        [workflow-controller] -- "Liveness" --> [Healthz_6060]
    end

    style [workflow-controller-configmap] stroke-dasharray: 5 5
```

Sources: [config/config.go:26-28](), [workflow/controller/config.go:21-35](), [docs/workflow-controller-configmap.yaml:1-6]()

## Component Configuration

### Installation and Deployment
Argo Workflows can be installed using official release manifests (minimal, PostgreSQL, or MySQL variants). As of version 4.1, a CRD installer image is introduced to manage large schema updates. Installation options include cluster-wide, namespace-scoped, or managed-namespace patterns.

For details, see [Installation and Deployment](#4.1).
Sources: [manifests/quick-start-minimal.yaml:1-16](), [manifests/quick-start-postgres.yaml:1-16](), [manifests/quick-start-mysql.yaml:1-16]()

### Configuration Management
The `workflow-controller-configmap` is the central source of truth for the `Config` struct defined in `config/config.go`. It manages critical operational parameters such as `parallelism`, `namespaceParallelism`, and `resourceRateLimit` to prevent API server flooding. The controller dynamically updates these settings via the `updateConfig` function.

For details, see [Configuration](#4.2).
Sources: [config/config.go:68-75](), [workflow/controller/config.go:21-35](), [docs/workflow-controller-configmap.yaml:19-35]()

## Security and Authentication

### Authentication and Authorization
Argo Server supports multiple authentication modes. SSO configuration is managed within the `Config` struct under the `SSO` field. RBAC is enforced through Kubernetes ServiceAccounts, and the controller can be restricted to specific namespaces using the `namespace` selector in the configuration.

For details, see [Authentication and Authorization](#4.3).
Sources: [config/config.go:118-120](), [docs/workflow-controller-configmap.yaml:16-17]()

### Security Hardening
Operational security includes configuring `executor` and `mainContainer` customizations globally. Version 4.1 introduces the `InitlessPod` configuration, which omits the `argoexec` init container in favor of an image-volume based binary delivery for enhanced security and performance.

For details, see [Security](#4.4).
Sources: [config/config.go:35-40](), [config/config.go:137-144](), [workflow/controller/config.go:139-145]()

## Health and Monitoring

### Monitoring and Observability
The controller exposes Prometheus metrics and OpenTelemetry (OTLP) tracing. The `MetricsConfig` and `TelemetryConfig` structures in the code define how these are emitted. Structured logging and tracing spans (added in v4.1) provide deep visibility into the reconciliation loop.

For details, see [Monitoring and Observability](#4.5).
Sources: [config/config.go:60-67](), [workflow/controller/config.go:22-27]()

### Garbage Collection
Resource lifecycle is managed through several fields in the `Config` struct, including `PodGCGracePeriodSeconds` and `PodGCDeleteDelayDuration`. Artifact GC policies ensure that external storage (S3, GCS, etc.) is cleaned up alongside completed workflows.

For details, see [Garbage Collection](#4.6).
Sources: [config/config.go:92-100](), [docs/workflow-controller-configmap.yaml:113-117]()

## Scaling and Lifecycle

### High Availability and Scaling
Scaling is handled through `instanceID` segregation, allowing multiple controllers to operate in a single cluster without conflict. Persistence configuration enables `NodeStatusOffload` to SQL databases, reducing the pressure on the Kubernetes `etcd` for large workflows. Version 4.1 adds hot-reload support for `namespaceParallelism`.

For details, see [High Availability and Scaling](#4.7).
Sources: [config/config.go:50-58](), [workflow/controller/config.go:37-65](), [docs/workflow-controller-configmap.yaml:7-14]()

### Upgrading
Upgrades involve migrating database schemas and CRDs. The controller includes a `Migrate` function that automatically handles DB table updates unless `SkipMigration` is set. Version 4.0 and 4.1 introduced breaking changes regarding how mutexes, semaphores, and schedules are defined.

For details, see [Upgrading](#4.8).
Sources: [workflow/controller/config.go:96-109](), [util/sqldb/sqldb.go:28-43]()

## Operations Reconciliation Logic

This diagram maps the controller's internal configuration update logic to the system entities.

```mermaid
sequenceDiagram
    participant CM as ConfigMap (K8s)
    participant WFC as WorkflowController (workflow/controller/config.go)
    participant TH as Throttler
    participant DB as SQL Database (util/sqldb)

    CM->>WFC: Update Event
    WFC->>WFC: updateConfig(ctx)
    WFC->>TH: UpdateParallelism(Config.Parallelism)
    WFC->>TH: UpdateNamespaceParallelismDefault(Config.NamespaceParallelism)
    Note over WFC, DB: If Persistence Enabled
    WFC->>DB: NewSessionProxy(...)
    WFC->>DB: ConfigureDBSession(ConnectionPool)
    WFC->>WFC: initDB(ctx) / Migrate(...)
```

Sources: [workflow/controller/config.go:21-56](), [workflow/controller/config.go:96-109](), [config/controller.go:38-57]()

---

# Page: Installation and Deployment

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [docs/assets/videos.png](docs/assets/videos.png)
- [docs/crd-installer.md](docs/crd-installer.md)
- [docs/high-availability.md](docs/high-availability.md)
- [docs/installation.md](docs/installation.md)
- [docs/kubectl.md](docs/kubectl.md)
- [docs/quick-start.md](docs/quick-start.md)
- [docs/training.md](docs/training.md)
- [docs/walk-through/argo-cli.md](docs/walk-through/argo-cli.md)
- [manifests/README.md](manifests/README.md)
- [manifests/base/argo-server/argo-server-deployment.yaml](manifests/base/argo-server/argo-server-deployment.yaml)
- [manifests/base/workflow-controller/kustomization.yaml](manifests/base/workflow-controller/kustomization.yaml)
- [manifests/base/workflow-controller/workflow-controller-deployment.yaml](manifests/base/workflow-controller/workflow-controller-deployment.yaml)
- [manifests/base/workflow-controller/workflow-controller-priorityclass.yaml](manifests/base/workflow-controller/workflow-controller-priorityclass.yaml)
- [manifests/cluster-install/kustomization.yaml](manifests/cluster-install/kustomization.yaml)
- [manifests/namespace-install/kustomization.yaml](manifests/namespace-install/kustomization.yaml)
- [manifests/quick-start-minimal.yaml](manifests/quick-start-minimal.yaml)
- [manifests/quick-start-mysql.yaml](manifests/quick-start-mysql.yaml)
- [manifests/quick-start-postgres.yaml](manifests/quick-start-postgres.yaml)
- [manifests/quick-start/minimal/kustomization.yaml](manifests/quick-start/minimal/kustomization.yaml)
- [manifests/quick-start/mysql/kustomization.yaml](manifests/quick-start/mysql/kustomization.yaml)
- [manifests/quick-start/postgres/kustomization.yaml](manifests/quick-start/postgres/kustomization.yaml)
- [manifests/quick-start/sso/kustomization.yaml](manifests/quick-start/sso/kustomization.yaml)

</details>



This page documents the installation and deployment of Argo Workflows to a Kubernetes cluster. It covers installation methods, deployment patterns, container images, and RBAC configuration required for operation. It specifically addresses the changes introduced in v4.1, including the CRD installer image.

For information about upgrading existing installations, see [Security](#4.4). For configuration options after installation, see [Configuration](#4.2).

## Prerequisites

Argo Workflows requires:

- **Kubernetes cluster**: Version 1.24 or later.
- **kubectl**: Configured with access to target cluster.
- **Cluster permissions**: Ability to create CustomResourceDefinitions, ServiceAccounts, Roles/ClusterRoles, and Deployments.

The installation will create four primary CustomResourceDefinitions:
- `workflows.argoproj.io`
- `workflowtemplates.argoproj.io`
- `clusterworkflowtemplates.argoproj.io` [[manifests/quick-start-minimal.yaml:5-16]()]
- `cronworkflows.argoproj.io`

**Sources**: [[docs/quick-start.md:7-16]()], [[manifests/quick-start-minimal.yaml:1-16]()]

## Installation Methods Overview

```mermaid
graph TB
    User["Operator"]
    
    subgraph "Installation Methods"
        QuickStart["Quick-Start Manifests<br/>Single YAML file"]
        Kustomize["Kustomize<br/>Customizable"]
        Helm["Helm Chart<br/>Community maintained"]
        CRDInstaller["CRD Installer Image<br/>(v4.1 New)"]
    end
    
    subgraph "Deployment Variants"
        Minimal["quick-start-minimal.yaml<br/>No persistence"]
        Postgres["quick-start-postgres.yaml<br/>With PostgreSQL"]
        MySQL["quick-start-mysql.yaml<br/>With MySQL"]
    end
    
    subgraph "Scope Options"
        Namespace["namespace-install<br/>Single namespace"]
        Cluster["cluster-install<br/>Cluster-wide"]
        Managed["managed-namespace<br/>Remote namespace"]
    end
    
    subgraph "Kubernetes Resources"
        CRDs["CustomResourceDefinitions"]
        Controller["workflow-controller<br/>Deployment"]
        Server["argo-server<br/>Deployment"]
        RBAC["ServiceAccounts<br/>Roles/ClusterRoles"]
        Database["Database<br/>(optional)"]
    end
    
    User --> QuickStart
    User --> Kustomize
    User --> Helm
    User --> CRDInstaller
    
    QuickStart --> Minimal
    QuickStart --> Postgres
    QuickStart --> MySQL
    
    Kustomize --> Namespace
    Kustomize --> Cluster
    Kustomize --> Managed
    
    CRDInstaller --> CRDs
    Minimal --> CRDs
    Postgres --> CRDs
    MySQL --> CRDs
    Namespace --> CRDs
    Cluster --> CRDs
    
    CRDs --> Controller
    CRDs --> Server
    CRDs --> RBAC
    
    Postgres --> Database
    MySQL --> Database
```

**Sources**: [[docs/installation.md:9-42]()], [[docs/managed-namespace.md:5-11]()], [[docs/crd-installer.md]()]

## Quick-Start Installation

Quick-start manifests provide the fastest installation path. As of version 4.0, these manifests use **Full CRDs** with complete validation information. Due to Kubernetes size limits, they **must** be applied using `--server-side` [[docs/installation.md:24-27]()].

### Minimal Installation (No Persistence)

```bash
kubectl create namespace argo
kubectl apply --server-side -n argo -f https://github.com/argoproj/argo-workflows/releases/latest/download/quick-start-minimal.yaml
```

This installs:
- All CRDs (including `ClusterWorkflowTemplate` [[manifests/quick-start-minimal.yaml:9]()])
- `workflow-controller` deployment
- `argo-server` deployment  
- Required ServiceAccounts and RBAC
- No database (workflows stored only in etcd)

### PostgreSQL Installation

```bash
kubectl apply --server-side -n argo -f https://github.com/argoproj/argo-workflows/releases/latest/download/quick-start-postgres.yaml
```

Adds to minimal installation:
- PostgreSQL StatefulSet
- Workflow archival to PostgreSQL database [[manifests/quick-start-postgres.yaml]()]

### MySQL Installation

```bash
kubectl apply --server-side -n argo -f https://github.com/argoproj/argo-workflows/releases/latest/download/quick-start-mysql.yaml
```

Adds to minimal installation:
- MySQL StatefulSet
- Workflow archival to MySQL database [[manifests/quick-start-mysql.yaml]()]

**Sources**: [[docs/quick-start.md:30-35]()], [[docs/installation.md:24-30]()], [[manifests/quick-start-postgres.yaml]()], [[manifests/quick-start-mysql.yaml]()]

## v4.1 CRD Installer Image

Introduced in v4.1, the **CRD Installer Image** is designed for environments where the installation tooling cannot perform Kubernetes server-side apply. The full CRDs are bundled into the `argo-workflows-crdinstaller` image [[.dockerignore:34-35]()].

If your deployment system (e.g., certain older CI/CD tools) fails to apply the large CRD manifests due to the `kubectl.kubernetes.io/last-applied-configuration` annotation size limit, this installer image provides a workaround by applying the CRDs directly from within the cluster [[docs/installation.md:31-32]()].

**Sources**: [[docs/installation.md:31-32]()], [[.dockerignore:34-35]()]

## Deployment Scopes

Argo Workflows supports three primary deployment patterns:

1.  **Cluster Install**: Watches and executes workflows in all namespaces. This is the default in official manifests [[docs/installation.md:39]()]. It utilizes the `cluster-install` kustomization which includes full CRDs [[manifests/cluster-install/kustomization.yaml:1-6]()].
2.  **Namespace Install**: Only executes workflows in the namespace where it is installed (typically `argo`). Uses `namespace-install.yaml` [[docs/installation.md:40]()].
3.  **Managed Namespace Install**: Executes workflows in a separate namespace from the controller. Requires the `--namespaced` and `--managed-namespace` flags [[docs/managed-namespace.md:8-10]()].

**Sources**: [[docs/installation.md:37-42]()], [[docs/managed-namespace.md:1-11]()], [[manifests/cluster-install/kustomization.yaml:1-6]()]

## RBAC and High Availability

### Workflow Controller HA

The controller can run in high-availability mode with multiple replicas using leader election.

- **Single Replica**: Recommended for most cases. Set `LEADER_ELECTION_DISABLE=true` to reduce API traffic [[docs/high-availability.md:16-18]()]. Use `strategy.type: Recreate` to prevent duplicate reconciliations during rollouts [[docs/high-availability.md:28-34]()].
- **Multi-Replica**: Enable leader election. Only one replica is active; others are on standby [[docs/high-availability.md:41-46]()]. The controller uses `LEADER_ELECTION_IDENTITY` derived from the Pod name [[manifests/base/workflow-controller/workflow-controller-deployment.yaml:30-34]()].

### RBAC Configuration

Workflows run using a `ServiceAccount`. If `spec.serviceAccountName` is omitted, the `default` account is used, which is **not recommended for production** [[docs/workflow-rbac.md:3-9]()].

The minimum permissions for the executor (>= v3.4) are:
```yaml
rules:
  - apiGroups: [argoproj.io]
    resources: [workflowtaskresults]
    verbs: [create, patch]
```
[[docs/workflow-rbac.md:15-28]()]

**Sources**: [[docs/high-availability.md:11-53]()], [[docs/workflow-rbac.md:1-28]()], [[manifests/base/workflow-controller/workflow-controller-deployment.yaml:30-34]()]

## Deployment Components

### Component Architecture Mapping

```mermaid
graph LR
    subgraph "Deployment: workflow-controller"
        WC_Pod["Pod: workflow-controller"]
        WC_SA["SA: argo"]
        WC_PC["PriorityClass: workflow-controller"]
    end
    
    subgraph "Deployment: argo-server"
        AS_Pod["Pod: argo-server"]
        AS_SA["SA: argo-server"]
    end

    WC_Pod --- WC_SA
    WC_Pod --- WC_PC
    AS_Pod --- AS_SA

    subgraph "Code Entities"
        WC_Bin["Binary: workflow-controller"]
        AS_Bin["Binary: argo server"]
    end

    WC_Pod --> WC_Bin
    AS_Pod --> AS_Bin
```

| Component | Image | Default Port | Role |
|-----------|-------|--------------|------|
| `workflow-controller` | `quay.io/argoproj/workflow-controller:latest` | 9090 (metrics), 6060 (health) | Orchestrates workflow lifecycle [[manifests/base/workflow-controller/workflow-controller-deployment.yaml:18-38]()] |
| `argo-server` | `quay.io/argoproj/argocli:latest` | 2746 (web/API) | API Gateway and Web UI [[manifests/base/argo-server/argo-server-deployment.yaml:17-29]()] |

**Sources**: [[manifests/base/workflow-controller/workflow-controller-deployment.yaml]()], [[manifests/base/argo-server/argo-server-deployment.yaml]()], [[docs/high-availability.md:60-65]()]

## Security Contexts

Both components are configured with restrictive security contexts by default:
- `runAsNonRoot: true` [[manifests/base/argo-server/argo-server-deployment.yaml:20]()]
- `readOnlyRootFilesystem: true` [[manifests/base/argo-server/argo-server-deployment.yaml:19]()]
- `allowPrivilegeEscalation: false` [[manifests/base/workflow-controller/workflow-controller-deployment.yaml:22]()]
- `capabilities.drop: [ALL]` [[manifests/base/argo-server/argo-server-deployment.yaml:23-24]()]

**Sources**: [[manifests/base/argo-server/argo-server-deployment.yaml:18-24]()], [[manifests/base/workflow-controller/workflow-controller-deployment.yaml:19-25]()]

## Installation Verification

### Verify Controller Health
The controller exposes a health endpoint on port 6060:
```bash
kubectl -n argo get pods -l app=workflow-controller
# Check livenessProbe configuration
```
[[manifests/base/workflow-controller/workflow-controller-deployment.yaml:39-47]()]

### Accessing the UI
The server uses HTTPS by default on port 2746:
```bash
kubectl -n argo port-forward service/argo-server 2746:2746
```
Navigate to `https://localhost:2746` [[docs/quick-start.md:79-88]()].

**Sources**: [[manifests/base/workflow-controller/workflow-controller-deployment.yaml:39-47]()], [[docs/quick-start.md:79-92]()]

---

**Page Sources**: [[docs/installation.md]()], [[docs/quick-start.md]()], [[docs/high-availability.md]()], [[docs/managed-namespace.md]()], [[docs/workflow-rbac.md]()], [[manifests/quick-start-minimal.yaml]()], [[manifests/quick-start-postgres.yaml]()], [[manifests/quick-start-mysql.yaml]()], [[manifests/base/workflow-controller/workflow-controller-deployment.yaml]()], [[manifests/base/argo-server/argo-server-deployment.yaml]()], [[manifests/cluster-install/kustomization.yaml]()], [[.dockerignore]()]

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [config/controller.go](config/controller.go)
- [config/controller_test.go](config/controller_test.go)
- [config/image.go](config/image.go)
- [config/node_events.go](config/node_events.go)
- [config/rbac.go](config/rbac.go)
- [config/retention_policy.go](config/retention_policy.go)
- [config/sso.go](config/sso.go)
- [config/workflow_events.go](config/workflow_events.go)
- [docs/environment-variables.md](docs/environment-variables.md)
- [docs/scaling.md](docs/scaling.md)
- [docs/workflow-controller-configmap.md](docs/workflow-controller-configmap.md)
- [docs/workflow-controller-configmap.yaml](docs/workflow-controller-configmap.yaml)
- [hack/docs/configdoc.go](hack/docs/configdoc.go)
- [util/informer/transform.go](util/informer/transform.go)
- [util/informer/transform_test.go](util/informer/transform_test.go)
- [util/sqldb/connection_timeout_test.go](util/sqldb/connection_timeout_test.go)
- [util/sqldb/sqldb.go](util/sqldb/sqldb.go)
- [util/sqldb/sqldb_test.go](util/sqldb/sqldb_test.go)
- [util/unstructured/unstructured.go](util/unstructured/unstructured.go)
- [workflow/controller/config.go](workflow/controller/config.go)
- [workflow/controller/config_test.go](workflow/controller/config_test.go)
- [workflow/controller/healthz.go](workflow/controller/healthz.go)
- [workflow/controller/healthz_test.go](workflow/controller/healthz_test.go)
- [workflow/controller/informer/tolerant_cluster_workflow_template_informer.go](workflow/controller/informer/tolerant_cluster_workflow_template_informer.go)
- [workflow/controller/informer/tolerant_workflow_template_informer.go](workflow/controller/informer/tolerant_workflow_template_informer.go)
- [workflow/controller/ns_watcher.go](workflow/controller/ns_watcher.go)
- [workflow/controller/pod/controller.go](workflow/controller/pod/controller.go)
- [workflow/controller/pod/controller_test.go](workflow/controller/pod/controller_test.go)
- [workflow/controller/taskresult.go](workflow/controller/taskresult.go)
- [workflow/convert/legacy_types.go](workflow/convert/legacy_types.go)
- [workflow/convert/legacy_types_test.go](workflow/convert/legacy_types_test.go)

</details>



This document provides technical documentation for the configuration of Argo Workflows, specifically detailing how the Workflow Controller and Argo Server are configured via environment variables, ConfigMaps, and internal data structures.

## Overview

Argo Workflows follows a Kubernetes-native configuration pattern. The primary configuration source is a `ConfigMap` (typically named `workflow-controller-configmap`), which is supplemented by environment variables for operational tuning and command-line flags for bootstrap settings.

### Configuration Data Flow

The following diagram illustrates how configuration is ingested from Kubernetes resources into the internal logic of the Workflow Controller.

**Figure 1: Configuration Ingestion and Entity Mapping**
```mermaid
graph TD
    subgraph "Kubernetes Space"
        CM["ConfigMap: workflow-controller-configmap"]
        ENV["Environment Variables"]
        SECRET["Secrets (DB/Artifact Credentials)"]
    end

    subgraph "Code Entity Space"
        CC["config.Controller (Interface)"]
        CS["config.Config (Struct)"]
        WFC["controller.WorkflowController (Struct)"]
        
        CC_GET["config.controller.Get()"]
        PARSE["config.parseConfigMap()"]
        UPDATE["controller.WorkflowController.updateConfig()"]
    end

    CM -->|Read| CC_GET
    CC_GET --> PARSE
    PARSE -->|Unmarshal| CS
    CS -->|Apply| UPDATE
    UPDATE -->|Configure| WFC
    ENV -->|Lookup| WFC
    SECRET -->|Inject| CS
```
Sources: [config/config.go:28-144](), [config/controller.go:14-36](), [workflow/controller/config.go:21-93]()

---

## ConfigMap Configuration

The `workflow-controller-configmap` is the central repository for cluster-wide settings. It can be structured either as a single `config` key containing a YAML block or as individual keys for top-level configuration fields.

### Key Configuration Structs
The internal representation of the configuration is defined in `config/config.go`.

| Field | Type | Description |
| :--- | :--- | :--- |
| `instanceID` | `string` | Label selector to segregate workflows for specific controller instances. [config/config.go:58-58]() |
| `parallelism` | `int` | Global limit on total parallel workflows. [config/config.go:69-69]() |
| `namespaceParallelism` | `int` | Limit on parallel workflows per namespace. [config/config.go:72-72]() |
| `persistence` | `*PersistConfig` | Database configuration for archiving and offloading. [config/config.go:78-78]() |
| `artifactRepository` | `ArtifactRepository` | Default storage settings for workflow artifacts. [config/config.go:45-45]() |
| `resourceRateLimit` | `*ResourceRateLimit` | Throttling for Pod creation to protect the K8s API. [config/config.go:75-75]() |
| `initlessPod` | `*InitlessPodConfig` | Opt-in pod layout omitting argoexec init container (v4.1+). [config/config.go:143-143]() |

### Parsing Logic
The function `parseConfigMap` in `config/controller.go` handles the flexible structure of the ConfigMap. If a `config` key exists, it is used exclusively; otherwise, the function iterates through all keys to reconstruct a YAML document for unmarshaling. [config/controller.go:38-57]()

Sources: [config/config.go:28-144](), [config/controller.go:38-57](), [docs/workflow-controller-configmap.yaml:1-101]()

---

## Environment Variables

Environment variables are used for low-level performance tuning, experimental features, and operational overrides.

### Controller Runtime Overrides
| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `ARGO_AGENT_TASK_WORKERS` | `16` | Number of workers in the agent pod. [docs/environment-variables.md:13-13]() |
| `HEALTHZ_AGE` | `5m` | Threshold for identifying unreconciled workflows in health checks. [workflow/controller/healthz.go:21-21]() |
| `ARGO_TRACE` | `""` | Enables verbose tracing in Argo components. [docs/environment-variables.md:21-21]() |
| `RECENTLY_DELETED_POD_DURATION` | `2m` | Delay before marking task results as completed for deleted pods. [workflow/controller/taskresult.go:75-75]() |
| `MAX_RECURSION_DEPTH` | `100` | Protects against infinite template recursion. [docs/scaling.md:167-169]() |

Sources: [docs/environment-variables.md:1-25](), [workflow/controller/healthz.go:20-22](), [workflow/controller/taskresult.go:74-76](), [docs/scaling.md:165-170]()

---

## Persistence and Database Configuration

Argo Workflows supports SQL databases (PostgreSQL/MySQL) for archiving and status offloading. The `sqldb.SessionProxy` manages the connection lifecycle, including support for AWS RDS IAM and Azure AD authentication. [util/sqldb/sqldb.go:64-109]()

### Persistence Implementation Flow

**Figure 2: Database Initialization and Persistence Flow**
```mermaid
sequenceDiagram
    participant WFC as controller.WorkflowController
    participant SP as sqldb.SessionProxy
    participant MIG as persist.Migrate
    participant OFF as persist.OffloadNodeStatusRepo

    WFC->>WFC: updateConfig()
    Note over WFC: Detects persistence config
    WFC->>SP: NewSessionProxy()
    WFC->>WFC: initDB()
    WFC->>MIG: Migrate(clusterName, tableName)
    Note over MIG: Runs SQL migrations [workflow/controller/config.go:108]
    
    rect rgba(0, 0, 0, 0.05)
    Note right of WFC: If NodeStatusOffload enabled
    WFC->>OFF: NewOffloadNodeStatusRepo()
    end
```
Sources: [workflow/controller/config.go:37-80](), [workflow/controller/config.go:96-109](), [util/sqldb/sqldb.go:28-43]()

### Node Status Offloading
When `persistence.nodeStatusOffload` is enabled, the controller uses `persist.NewOffloadNodeStatusRepo` to manage workflow nodes. This is critical for workflows exceeding the 1MB Kubernetes resource limit. [workflow/controller/config.go:57-62]()

---

## Artifact Repository Configuration

The `artifactRepository` defines where data generated by workflow steps is stored. This is configured in the `ArtifactRepository` struct. [config/config.go:45-45]()

### Key Features
- **S3/MinIO**: Configured via the `s3` block, supporting custom `keyFormat` for bucket organization. [docs/workflow-controller-configmap.yaml:119-142]()
- **Artifact Drivers (v4.0+)**: Support for plugin-based drivers defined in the `artifactDrivers` list. [config/config.go:124-125]()
- **Archive Logs**: Automatically archive main container logs as artifacts. [docs/workflow-controller-configmap.yaml:116-117]()

Sources: [config/config.go:45-45](), [docs/workflow-controller-configmap.yaml:105-142]()

---

## Scaling and Rate Limiting

### Resource Rate Limiting
To protect the Kubernetes API server, the controller uses a `rate.Limiter` for Pod creation.
- **Implementation**: `WorkflowController.newRateLimiter()` creates a limiter based on `resourceRateLimit.limit` and `resourceRateLimit.burst`. [workflow/controller/config.go:111-114]()
- **Usage**: Throttles the creation of workflow pods during high concurrency. [docs/scaling.md:87-93]()

### Client-Side Throttling
The Kubernetes client QPS and Burst can be tuned via CLI flags `--qps` and `--burst` to prevent client-side throttling during large-scale operations. [docs/scaling.md:55-64]()

Sources: [workflow/controller/config.go:111-114](), [docs/scaling.md:52-93]()

---

## Health and Monitoring Configuration

### Liveness Probe (`/healthz`)
The controller implements a custom health check in `workflow/controller/healthz.go`. It considers the controller unhealthy if it is the leader and workflows exceed the `HEALTHZ_AGE` without any progress being made. [workflow/controller/healthz.go:33-122]()

### Metrics and Telemetry
- **MetricsConfig**: Configures Prometheus metrics emission, defaulting to `localhost:9090/metrics`. [config/config.go:60-62]()
- **TelemetryConfig**: Configures OpenTelemetry emission. [config/config.go:64-66]()

Sources: [workflow/controller/healthz.go:33-122](), [config/config.go:60-66]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/argo/commands/client/conn.go](cmd/argo/commands/client/conn.go)
- [cmd/argo/commands/client/conn_test.go](cmd/argo/commands/client/conn_test.go)
- [cmd/argo/commands/cp.go](cmd/argo/commands/cp.go)
- [cmd/argo/commands/cp_test.go](cmd/argo/commands/cp_test.go)
- [docs/access-token.md](docs/access-token.md)
- [docs/argo-server-sso-argocd.md](docs/argo-server-sso-argocd.md)
- [docs/argo-server-sso.md](docs/argo-server-sso.md)
- [docs/configure-artifact-repository.md](docs/configure-artifact-repository.md)
- [docs/rest-api.md](docs/rest-api.md)
- [docs/tls.md](docs/tls.md)
- [docs/walk-through/artifacts.md](docs/walk-through/artifacts.md)
- [docs/walk-through/hardwired-artifacts.md](docs/walk-through/hardwired-artifacts.md)
- [errors/errors.go](errors/errors.go)
- [errors/errors_test.go](errors/errors_test.go)
- [pkg/apiclient/apiclient.go](pkg/apiclient/apiclient.go)
- [pkg/apiclient/apiclient_test.go](pkg/apiclient/apiclient_test.go)
- [pkg/apiclient/argo-server-client.go](pkg/apiclient/argo-server-client.go)
- [pkg/apiclient/argo-server-opts.go](pkg/apiclient/argo-server-opts.go)
- [pkg/apiclient/argo-server-opts_test.go](pkg/apiclient/argo-server-opts_test.go)
- [pkg/apiclient/http1-client.go](pkg/apiclient/http1-client.go)
- [pkg/apiclient/http1/facade.go](pkg/apiclient/http1/facade.go)
- [pkg/apiclient/http1/facade_test.go](pkg/apiclient/http1/facade_test.go)
- [pkg/apiclient/info/info.pb.go](pkg/apiclient/info/info.pb.go)
- [pkg/apiclient/info/info.proto](pkg/apiclient/info/info.proto)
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
- [util/kubeconfig/kubeconfig.go](util/kubeconfig/kubeconfig.go)
- [util/kubeconfig/kubeconfig_test.go](util/kubeconfig/kubeconfig_test.go)
- [workflow/creator/creator.go](workflow/creator/creator.go)
- [workflow/creator/creator_test.go](workflow/creator/creator_test.go)

</details>



## Purpose and Scope

This document covers authentication and authorization mechanisms in Argo Workflows, specifically for the Argo Server API component. It explains how users and clients authenticate to the Argo Server, the different authentication modes available (Client, Server, SSO), and how authorization decisions are made using Kubernetes RBAC and SSO-based claims.

## Authentication Architecture

The Argo Server implements a multi-mode authentication system coordinated by the `Gatekeeper` component. The gatekeeper acts as the central authentication and authorization enforcement point for both gRPC and HTTP requests.

### Authentication Flow

```mermaid
graph TB
    Client["Client Request<br/>(CLI, UI, API)"]
    
    subgraph "Argo_Server"
        HTTPMux["HTTP Mux"]
        GRPCServer["gRPC Server"]
        
        subgraph "Gatekeeper_auth.gatekeeper"
            AuthModes["auth.Modes.GetMode()"]
            SSO["sso.Interface.Authorize()"]
            ClientAuth["auth.ClientForAuthorization"]
            ServerAuth["rest.Config"]
        end
        
        Interceptors["gRPC/HTTP Interceptors"]
        ResourceCache["cache.ResourceCache<br/>(for SSO RBAC)"]
    end
    
    subgraph "Kubernetes_API"
        K8sAuth["K8s Authentication"]
        RBAC["K8s RBAC"]
        ServiceAccounts["Service Accounts"]
    end
    
    Client --> HTTPMux
    Client --> GRPCServer
    
    HTTPMux --> Interceptors
    GRPCServer --> Interceptors
    
    Interceptors --> Gatekeeper_auth.gatekeeper
    
    Gatekeeper_auth.gatekeeper --> AuthModes
    AuthModes --> SSO
    AuthModes --> ClientAuth
    AuthModes --> ServerAuth
    
    SSO --> ResourceCache
    ClientAuth --> K8sAuth
    ServerAuth --> K8sAuth
    
    K8sAuth --> RBAC
    K8sAuth --> ServiceAccounts
    
    Gatekeeper_auth.gatekeeper --> RBAC
```
**Sources:** [server/auth/gatekeeper.go:48-69](), [server/auth/gatekeeper.go:160-213]()

### Core Components

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `Gatekeeper` | Central authentication/authorization enforcement interface | [server/auth/gatekeeper.go:48-53]() |
| `auth.Modes` | Type managing enabled authentication modes (`client`, `server`, `sso`) | [server/auth/gatekeeper.go:58]() |
| `sso.Interface` | SSO provider integration (OAuth2/OIDC) | [server/auth/sso/sso.go:43-48]() |
| `types.Claims` | Structure for extracted JWT/OIDC claims | [server/auth/types/claims.go:12-22]() |
| `ResourceCache` | Caches Kubernetes resources for performing SSO RBAC checks | [server/auth/gatekeeper.go:68]() |

**Sources:** [server/auth/gatekeeper.go:48-69](), [server/auth/types/claims.go:12-22]()

## Authentication Modes

Argo Server supports three authentication modes that can be enabled individually or in combination via the `--auth-mode` flag [docs/argo-server-sso.md:21-25]().

### Client Mode
Client mode authenticates requests using Kubernetes credentials passed from the client.
- **Usage:** `--auth-mode client`
- **Authentication:** The server uses the provided token to create a new Kubernetes client via `clientForAuthorization` [server/auth/gatekeeper.go:183-189]().
- **Authorization:** Relies on Kubernetes RBAC for the specific user/service account associated with the token. The `argo` CLI uses `GetAuthString` to retrieve these tokens from local `kubeconfig` or environment variables [cmd/argo/commands/client/conn.go:115-131]().

### Server Mode
Server mode authenticates requests using the Argo Server's own service account credentials.
- **Usage:** `--auth-mode server`
- **Authorization:** Every request is authorized using the Argo Server's service account permissions [server/auth/gatekeeper.go:190-192]().
- **Warning:** This mode is insecure for multi-tenant environments as it gives all users the same level of access as the server itself.

### SSO Mode
SSO mode integrates with external OIDC identity providers.
- **Usage:** `--auth-mode sso`
- **Token Type:** Argo Server issues a JWE (JSON Web Encryption) token for users which is opaque and has a default expiry of 10h [docs/argo-server-sso.md:29-31]().
- **Implementation:** The server uses an internal `sso` struct to manage OIDC providers and token verification [server/auth/sso/sso.go:54-69]().
- **Cookie Limits:** As of v4.1, the server uses symmetric AEAD (A256GCM) to ensure encrypted tokens fit within the 4KB browser cookie limit [server/auth/sso/sso.go:193-198]().

## SSO and RBAC Integration

Argo Workflows allows mapping SSO users/groups to Kubernetes Service Accounts to enforce fine-grained RBAC.

### SSO RBAC Data Flow

```mermaid
graph TD
    subgraph "SSO_Auth_Process"
        Token["JWE Token"] --> Authorize["sso.sso.Authorize()"]
        Authorize --> Claims["types.Claims"]
    end

    subgraph "RBAC_Mapping"
        Claims --> MatchRule["rbac-rule Annotation Check"]
        MatchRule --> ServiceAccount["Map to K8s ServiceAccount"]
    end

    subgraph "Execution_Context"
        ServiceAccount --> Clients["servertypes.Clients"]
        Clients --> Context["gatekeeper.ContextWithRequest()"]
    end
```
**Sources:** [server/auth/gatekeeper.go:193-206](), [docs/argo-server-sso.md:50-95]()

### Claims Extraction and Mapping
The system extracts user information into `types.Claims` [server/auth/types/claims.go:12-22](). If RBAC is enabled, the server performs the following:
1. **Rule Evaluation:** It evaluates expressions defined in ServiceAccount annotations: `workflows.argoproj.io/rbac-rule` [docs/argo-server-sso.md:87]().
2. **Precedence:** If multiple rules match, it uses `workflows.argoproj.io/rbac-rule-precedence` to select the correct account [docs/argo-server-sso.md:94]().
3. **Namespace Delegation:** RBAC can be delegated to specific namespaces using `SSO_DELEGATE_RBAC_TO_NAMESPACE=true` [docs/argo-server-sso.md:119-122]().

### SSO Token Security
- **Encryption:** Tokens are encrypted using a key stored in a Kubernetes secret named `sso` [server/auth/sso/sso.go:34]().
- **Revocation:** Deleting the `sso` secret and restarting the Argo Server revokes all existing tokens by forcing the generation of a new encryption key [docs/argo-server-sso.md:33-40]().

## Artifact Repository Authentication

Authentication to artifact repositories is handled separately from API authentication. Argo supports various backends including S3, GCS, and Azure [docs/configure-artifact-repository.md:8-20]().

| Backend | Authentication Methods | Documentation |
|---------|------------------------|---------------|
| **S3** | IAM Roles for Service Accounts (IRSA), Access Keys, Assume Role | [docs/configure-artifact-repository.md:213-240]() |
| **MinIO** | AccessKey/SecretKey Secrets, TLS with custom CA | [docs/configure-artifact-repository.md:101-150]() |
| **GCS** | Google Service Account keys, Workload Identity | [docs/configure-artifact-repository.md:12]() |

For S3, IRSA is the recommended mechanism, requiring an annotation on the ServiceAccount: `eks.amazonaws.com/role-arn` [docs/configure-artifact-repository.md:226-236]().

## Implementation Details

### Gatekeeper Interceptors
The `Gatekeeper` provides gRPC interceptors to wrap every API call:
- `UnaryServerInterceptor`: Validates single requests [server/auth/gatekeeper.go:88-96]().
- `StreamServerInterceptor`: Validates streaming requests (like logs) [server/auth/gatekeeper.go:98-102]().

### Context Injection
Once authenticated, the `Gatekeeper` injects clients and claims into the request context using specific keys:
- `WfKey`: The Workflow client [server/auth/gatekeeper.go:42]().
- `KubeKey`: The Kubernetes client [server/auth/gatekeeper.go:44]().
- `ClaimsKey`: The authenticated user's claims [server/auth/gatekeeper.go:45]().

These can be retrieved within handlers using helper functions like `GetClaims(ctx)` [server/auth/gatekeeper.go:133-136]().

### Creator Labeling
When a workflow is created, the server can automatically label the workflow with the identity of the user. The `workflow/creator` package extracts information from the context's claims and applies DNS-friendly labels:
- `workflows.argoproj.io/creator`: Subject of the user [workflow/creator/creator.go:61]().
- `workflows.argoproj.io/creator-email`: Email of the user [workflow/creator/creator.go:61]().

**Sources:** [workflow/creator/creator.go:27-58](), [workflow/creator/creator_test.go:31-39]()

---

# Page: Security

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [docs/empty-dir.md](docs/empty-dir.md)
- [docs/faq.md](docs/faq.md)
- [docs/resource-duration.md](docs/resource-duration.md)
- [docs/sidecar-injection.md](docs/sidecar-injection.md)
- [docs/windows.md](docs/windows.md)
- [docs/workflow-executors.md](docs/workflow-executors.md)
- [docs/workflow-pod-security-context.md](docs/workflow-pod-security-context.md)
- [examples/hello-hybrid.yaml](examples/hello-hybrid.yaml)
- [examples/hello-windows.yaml](examples/hello-windows.yaml)
- [util/tls/tls.go](util/tls/tls.go)
- [util/tls/tls_test.go](util/tls/tls_test.go)

</details>



This document covers security configuration and best practices for deploying and operating Argo Workflows in production environments. It focuses on pod security contexts, executor security, RBAC permissions, and compliance with Kubernetes security standards.

For authentication and authorization mechanisms, see [Authentication and Authorization](#4.3). For general operational configuration, see [Configuration](#4.2).

## Overview

Argo Workflows provides multiple layers of security controls:

1.  **Pod Security Contexts**: Configure workflow pods to run as non-root users with restricted capabilities.
2.  **Executor Security**: The emissary executor operates without privileged access.
3.  **Component Security**: The controller and server enforce security best practices by default.
4.  **TLS Configuration**: Support for encrypted communication via X509 key pairs and secrets.
5.  **Pod Security Standards**: Compliance with Kubernetes security policies.

```mermaid
graph TB
    subgraph "Security Layers"
        PSS["Pod Security Standards<br/>PSA/PSP Enforcement"]
        PodSec["Pod Security Context<br/>runAsNonRoot, readOnlyRootFilesystem"]
        ExecSec["Executor Security<br/>No Privileged Access"]
        TLS["TLS Configuration<br/>util/tls/tls.go"]
        CompSec["Component Security<br/>Controller & Server Hardening"]
    end
    
    subgraph "Workflow Execution"
        WF["Workflow Pod"]
        InitC["Init Container<br/>argoexec"]
        MainC["Main Container<br/>User Workload"]
        WaitC["Wait Container<br/>argoexec"]
    end
    
    PSS --> PodSec
    PodSec --> WF
    ExecSec --> InitC
    ExecSec --> WaitC
    TLS --> Server["argo-server"]
    CompSec --> Controller["workflow-controller"]
    CompSec --> Server
    
    Controller --> WF
    Server --> WF
```

**Diagram: Argo Workflows Security Architecture**

Sources: [docs/workflow-pod-security-context.md:1-58](), [docs/workflow-executors.md:1-51](), [util/tls/tls.go:1-185]()

## Pod Security Context

### Running Workflows as Non-Root

By default, workflow pods run as root [docs/workflow-pod-security-context.md:14-14](). Running as non-root is a security best practice required for clusters enforcing Pod Security Standards via Pod Security Admission (PSA) [docs/workflow-pod-security-context.md:5-11]().

**Basic Configuration**

Configure the security context in the workflow specification:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Workflow
metadata:
  generateName: security-context-
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 8737 # or any non-root user
```

Sources: [docs/workflow-pod-security-context.md:18-29]()

### Global Configuration via Workflow Defaults

Security context settings can be applied globally using workflow defaults, ensuring all workflows in the system inherit the same security posture [docs/workflow-pod-security-context.md:34-36]().

### Common Issues with Non-Root Execution

**Warning**: Workflows may unintentionally require root access. Common issues include:

*   Writing to paths outside mounted volumes (e.g., `mkdir /my-dir` requires root) [docs/workflow-pod-security-context.md:31-32]().
*   Artifact paths in the base layer (e.g., `/tmp`) when not using `emptyDir` volumes [docs/empty-dir.md:1-4]().

**Solution**: Use `emptyDir` volume mounts for all writable output paths. Input artifacts are automatically mounted to an `emptyDir` if needed [docs/empty-dir.md:8-10]().

## Executor Security

### Emissary Executor Security Features

The `emissary` executor is the only supported executor as of v3.4 [docs/workflow-executors.md:7-8](). It provides the following security characteristics:

| Security Feature | Description |
| :--- | :--- |
| No privileged access | Operates without `privileged: true` [docs/workflow-executors.md:15-15](). |
| Service Account Isolation | Cannot escape the privileges of the pod's service account [docs/workflow-executors.md:16-16](). |
| Non-root Support | Explicitly supports running as non-root [docs/workflow-executors.md:17-17](). |
| Disk-based communication | Reads and writes to container disk rather than network APIs for artifacts [docs/workflow-executors.md:19-20](). |

Sources: [docs/workflow-executors.md:9-23]()

### Non-Root Executor Image

Argo provides a dedicated non-root executor image at `quay.io/argoproj/argoexec:<version>-nonroot` [docs/workflow-pod-security-context.md:46-46]().

*   **Default User**: Runs as user `8737` by default [docs/workflow-pod-security-context.md:40-40]().
*   **Configuration**: Can be set as the default in the `workflow-controller-configmap` [docs/workflow-pod-security-context.md:48-58]().
*   **Flexibility**: Can still run as root if `runAsUser: 0` is specified [docs/workflow-pod-security-context.md:44-44]().

### Image Index and Command Resolution

To avoid unnecessary privileges or API calls, the emissary executor determines the command to run in this order:
1. Command specified in the workflow spec [docs/workflow-executors.md:39-39]().
2. Command from the image index cache (`images` configuration in ConfigMap) [docs/workflow-executors.md:40-43]().
3. Command from the container image manifest [docs/workflow-executors.md:41-41]().

Sources: [docs/workflow-executors.md:37-47]()

## TLS Configuration

The `util/tls` package manages certificate generation and TLS configuration for both server and client components.

### Implementation Details

| Function | Role | Source |
| :--- | :--- | :--- |
| `GenerateX509KeyPairTLSConfig` | Generates a self-signed P256 ECDSA key pair for the server. | [util/tls/tls.go:117-129]() |
| `GetServerTLSConfigFromSecret` | Loads TLS certificates from a Kubernetes Secret (keys `tls.crt` and `tls.key`). | [util/tls/tls.go:131-152]() |
| `GetClientTLSConfig` | Creates a TLS 1.2+ config for clients, supporting CA verification and client certs. | [util/tls/tls.go:158-185]() |

```mermaid
classDiagram
    class TLSUtils {
        +GenerateX509KeyPairTLSConfig(tlsMinVersion uint16)
        +GetServerTLSConfigFromSecret(ctx, kubectlConfig, secretName, tlsMinVersion, ns)
        +GetClientTLSConfig(clientCert, clientKey, caCert, insecure)
    }
    class CertificateManager {
        -generate()
        -generatePEM()
        -pemBlockForKey(priv)
    }
    TLSUtils ..> CertificateManager : uses
```

**Diagram: TLS Configuration Logic**

Sources: [util/tls/tls.go:33-185]()

### Argo Server TLS Requirements

Since v3.0, the Argo Server listens for HTTPS by default [docs/faq.md:13-14]().
*   **Secure Mode**: Uses TLS 1.2 minimum version by default in client configs [util/tls/tls.go:161-161]().
*   **Secret Keys**: Certificates must be stored in secrets using keys `tls.crt` [util/tls/tls.go:27-27]() and `tls.key` [util/tls/tls.go:30-30]().

## Sidecar Security and Termination

Systems like Istio or Anthos inject sidecars that run as PID 1, which can be difficult to terminate once the main workload finishes [docs/sidecar-injection.md:3-9]().

### Termination via `kubectl exec`

For injected sidecars, the emissary executor mimics Kubernetes termination behavior:
1.  Sends `SIGTERM` to PID 1 [docs/sidecar-injection.md:34-34]().
2.  Waits for `terminationGracePeriodSeconds` [docs/sidecar-injection.md:35-35]().
3.  Sends `SIGKILL` to PID 1 [docs/sidecar-injection.md:36-36]().

If `runAsNonRoot` prevents killing PID 1, or if `/bin/sh` is missing, users can override the kill command using pod annotations like `workflows.argoproj.io/kill-cmd-istio-proxy` [docs/sidecar-injection.md:43-59]().

Sources: [docs/sidecar-injection.md:21-59]()

## Windows Container Security

Argo Workflows supports Windows containers on hybrid clusters [docs/windows.md:1-8]().

*   **Isolation**: Process namespace sharing (PNS) is not supported on Windows, making the emissary executor the standard choice [docs/windows.md:111-111]().
*   **Path Mapping**: Artifact paths are automatically mapped to the `C:` drive (e.g., `/message` becomes `C:\message`) [docs/windows.md:88-98]().
*   **Volume Constraints**: Volume mounts on Windows can only target directories, not individual files [docs/windows.md:107-108]().

Sources: [docs/windows.md:86-112]()

---

# Page: Monitoring and Observability

# Monitoring and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/metrics.md](docs/metrics.md)
- [docs/new-features.md](docs/new-features.md)
- [docs/tracing.md](docs/tracing.md)
- [docs/upgrading.md](docs/upgrading.md)
- [test/e2e/metrics_test.go](test/e2e/metrics_test.go)
- [ui/src/modals/new-version-modal.tsx](ui/src/modals/new-version-modal.tsx)
- [util/sync/db/mocks/SyncQueries.go](util/sync/db/mocks/SyncQueries.go)
- [util/sync/db/queries.go](util/sync/db/queries.go)
- [util/telemetry/attributes.go](util/telemetry/attributes.go)
- [util/telemetry/builder/metrics_helpers.go](util/telemetry/builder/metrics_helpers.go)
- [util/telemetry/builder/metrics_list.go](util/telemetry/builder/metrics_list.go)
- [util/telemetry/builder/values.yaml](util/telemetry/builder/values.yaml)
- [util/telemetry/instrument.go](util/telemetry/instrument.go)
- [util/telemetry/metrics.go](util/telemetry/metrics.go)
- [util/telemetry/metrics_helpers.go](util/telemetry/metrics_helpers.go)
- [util/telemetry/metrics_list.go](util/telemetry/metrics_list.go)
- [util/telemetry/operators.go](util/telemetry/operators.go)
- [workflow/controller/operator_metrics_test.go](workflow/controller/operator_metrics_test.go)
- [workflow/metrics/callbacks.go](workflow/metrics/callbacks.go)
- [workflow/metrics/counter_log.go](workflow/metrics/counter_log.go)
- [workflow/metrics/gauge_pod_phase.go](workflow/metrics/gauge_pod_phase.go)
- [workflow/metrics/gauge_workflow_condition.go](workflow/metrics/gauge_workflow_condition.go)
- [workflow/metrics/gauge_workflow_phase.go](workflow/metrics/gauge_workflow_phase.go)
- [workflow/metrics/leader.go](workflow/metrics/leader.go)
- [workflow/metrics/leader_test.go](workflow/metrics/leader_test.go)
- [workflow/metrics/metrics.go](workflow/metrics/metrics.go)
- [workflow/metrics/metrics_custom.go](workflow/metrics/metrics_custom.go)
- [workflow/metrics/metrics_custom_test.go](workflow/metrics/metrics_custom_test.go)
- [workflow/metrics/metrics_test.go](workflow/metrics/metrics_test.go)
- [workflow/metrics/util.go](workflow/metrics/util.go)
- [workflow/metrics/work_queue.go](workflow/metrics/work_queue.go)
- [workflow/metrics/work_queue_test.go](workflow/metrics/work_queue_test.go)

</details>



Argo Workflows provides a comprehensive observability suite designed for Kubernetes-native environments. This includes standardized health checks, Prometheus and OpenTelemetry (OTLP) metrics, distributed tracing, and structured logging. In v4.0, the observability stack was unified under the OpenTelemetry standard while maintaining backward compatibility with Prometheus scraping. v4.1 introduced specific enhancements to reconciliation monitoring and tracing spans.

## Health Check Endpoint

The `WorkflowController` exposes a `/healthz` HTTP endpoint used for Kubernetes liveness and readiness probes. It returns HTTP 200 when the system is operating correctly and HTTP 500 (Internal Server Error) when reconciliation stalls.

### Health Check Logic

The health check does not just verify if the process is running; it ensures the controller is actively making progress on workflows.

```mermaid
graph TD
    subgraph "healthz.go: Healthz()"
        [Start] --> [LeaderCheck]
        [LeaderCheck] -- "No" --> [NotLeader]
        [LeaderCheck] -- "Yes" --> [GetWfs]
        [GetWfs] --> [AgeCheck]
        [AgeCheck] -- "No" --> [Healthy]
        [AgeCheck] -- "Yes" --> [ProgressCheck]
        [ProgressCheck] -- "Yes" --> [Healthy]
        [ProgressCheck] -- "No" --> [Unhealthy]
    end
    [Start] ["HTTP GET /healthz"]
    [LeaderCheck] {"IsLeader()?"}
    [NotLeader] ["Return 200 OK<br/>(Followers are healthy)"]
    [GetWfs] ["List Workflows from Informer<br/>(Unreconciled)"]
    [AgeCheck] {"Any Workflow Age > HEALTHZ_AGE?"}
    [Healthy] ["Return 200 OK"]
    [ProgressCheck] {"Any workflow from last check<br/>successfully reconciled?"}
    [Unhealthy] ["Return 500 Error<br/>(Reconciliation Stalled)"]
```

The logic relies on comparing the current set of unreconciled workflows against the `lastUnreconciledWorkflows` map [workflow/controller/healthz.go:89-103](). If a workflow exceeds the `HEALTHZ_AGE` (default 5m) and the set of unreconciled workflows has not changed since the last check, the controller is deemed unhealthy [workflow/controller/healthz.go:77-100]().

**Sources:** [workflow/controller/healthz.go:21-122](), [docs/environment-variables.md:21]()

---

## Metrics System

Argo Workflows v4.0 utilizes a unified telemetry provider that supports both Prometheus scraping and OpenTelemetry Protocol (OTLP) [docs/metrics.md:16-21](). Metrics are categorized into **Controller Metrics** (operational state) and **Custom Metrics** (user-defined workflow data).

### Controller Metrics

These metrics monitor the health and performance of the controller itself. Key metrics follow the "Four Golden Signals" pattern [docs/metrics.md:77-85]():

| Metric Name | Type | Description |
|-------------|------|-------------|
| `queue_latency` | Histogram | Time workflows spend in the work queue [docs/metrics.md:81](). |
| `workers_busy` | Gauge | Number of active worker goroutines [docs/metrics.md:83](). |
| `k8s_request_total` | Counter | Total K8s API requests by verb and resource [util/telemetry/metrics_list.go:134-150](). |
| `error_count` | Counter | Total errors encountered during reconciliation [workflow/metrics/metrics.go:60](). |
| `log_messages` | Counter | Count of log lines emitted by level (info, warn, error) [util/telemetry/metrics_list.go:215-225](). |
| `client_rate_limiter_latency` | Histogram | Wait time spent blocking on client-go rate limiter [docs/metrics.md:91-97](). |

### Custom Metrics

Users can define metrics within the Workflow `spec.templates[].metrics` field [workflow/controller/operator_metrics_test.go:26-34](). These are processed by the controller during workflow execution. Metric names and labels must be valid Prometheus/OpenTelemetry identifiers [workflow/metrics/util.go:18-21]().

```mermaid
classDiagram
    class Metrics {
        +UpsertCustomMetric(ctx, spec, ownerKey, valueFunc)
        +customMetricsGC(ctx, ttl)
    }
    class customMetricUserData {
        +values map[string]*customMetricValue
    }
    class customMetricValue {
        +prometheusValue float64
        +rtValueFunc func() float64
        +lastUpdated time.Time
    }
    class Instrument {
        +GetName()
        +GetUserdata()
    }
    Metrics "1" --> "*" Instrument : manages
    Instrument "1" --> "1" customMetricUserData : stores in UserData
    customMetricUserData "1" --> "*" customMetricValue : contains
```

*   **Real-time Metrics:** Gauges can be marked as `realtime: true`. These use a `rtValueFunc` to calculate values (like duration) dynamically during the scrape [workflow/metrics/metrics_custom.go:226-228]().
*   **Garbage Collection:** Custom metrics are automatically cleaned up based on a TTL (default 24h) to prevent cardinality explosion [workflow/metrics/metrics.go:72](), [workflow/metrics/metrics_test.go:54-96]().

**Sources:** [docs/metrics.md:25-75](), [workflow/metrics/metrics.go:22-75](), [workflow/metrics/metrics_custom.go:1-210](), [workflow/metrics/util.go:13-50]()

---

## OpenTelemetry Tracing

Argo Workflows supports OTLP tracing to provide visibility into the reconciliation loop and task execution. In v4.1, additional spans were added to track internal controller operations.

### Trace Data Flow

The controller wraps key reconciliation steps in spans using the `telemetry.Tracing` utility.

1.  **Reconcile Span:** Created when the controller starts processing a workflow from the queue.
2.  **Task Result Span:** Created during the reconciliation of `WorkflowTaskResults`.
3.  **Persistence Span:** Tracks the time taken to save the Workflow object back to the Kubernetes API.

Tracing can be configured via `OTEL_EXPORTER_OTLP_ENDPOINT` and protocol-specific environment variables like `OTEL_EXPORTER_OTLP_METRICS_PROTOCOL` [util/telemetry/metrics.go:66-82]().

**Sources:** [docs/upgrading.md:85-103](), [util/telemetry/metrics.go:63-102]()

---

## Workflow Reconciliation Monitoring

Operational observability is centered on the `wfOperationCtx`, which manages the lifecycle of a single reconciliation "tick" for a workflow.

### Task Result Reconciliation

The controller monitors `WorkflowTaskResult` objects to update workflow status without requiring a full Pod update. This is critical for high-scale environments.

```mermaid
sequenceDiagram
    participant IT [TaskResultInformer]
    participant WFC [WorkflowController]
    participant WOC [wfOperationCtx]
    participant DB [K8s API]

    IT->>WFC: AddRateLimited(wfKey)
    WFC->>WOC: taskResultReconciliation(ctx)
    WOC->>WOC: Get task results from Indexer
    alt Results Exist
        WOC->>WOC: MarkTaskResultComplete()
        WOC->>WOC: Update NodeStatus.Outputs
    end
    WOC->>DB: Persist Workflow Status
```

The controller also tracks pod-related issues through metrics such as `pod_missing`, `pod_pending_count`, and `pod_restarts_total` [util/telemetry/metrics_list.go:234-281]().

**Sources:** [workflow/metrics/metrics.go:44-67](), [util/telemetry/metrics_list.go:234-281]()

---

## Structured Logging (v4.0+)

In v4.0, logging was overhauled to use structured logging (`slog`).

*   **Context-Aware Logging:** Most functions now require a `context.Context` which carries a logger [docs/upgrading.md:91-95]().
*   **Log Levels:** The available levels are `debug`, `info`, `warn`, and `error` [docs/upgrading.md:93-95]().
*   **Implementation:** The controller uses `logging.RequireLoggerFromContext(ctx)` to ensure consistent field propagation (e.g., workflow name, namespace) across call stacks [workflow/controller/healthz.go:34](), [workflow/metrics/metrics.go:41]().

**Sources:** [docs/upgrading.md:91-95](), [workflow/controller/healthz.go:24-34]()

---

## Configuration Summary

| Environment Variable | Default | Description |
|----------------------|---------|-------------|
| `OTEL_EXPORTER_OTLP_ENDPOINT` | `""` | Set to enable OTLP metrics and tracing export [util/telemetry/metrics.go:66](). |
| `HEALTHZ_AGE` | `5m` | Threshold for reconciliation stall detection [workflow/controller/healthz.go:21](). |
| `ARGO_PPROF` | `false` | Enable Go pprof endpoints for profiling [docs/environment-variables.md:17](). |
| `INFORMER_WRITE_BACK` | Removed | Removed in v4.1 as alternative mechanisms prevent reprocessing [docs/upgrading.md:34-40](). |

**Sources:** [docs/upgrading.md:34-40](), [util/telemetry/metrics.go:66-82](), [workflow/controller/healthz.go:21-22]()

---

# Page: Garbage Collection

# Garbage Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [cmd/argoexec/commands/auxiliary.go](cmd/argoexec/commands/auxiliary.go)
- [cmd/argoexec/commands/emissary.go](cmd/argoexec/commands/emissary.go)
- [cmd/argoexec/commands/emissary_link_artifacts_test.go](cmd/argoexec/commands/emissary_link_artifacts_test.go)
- [cmd/argoexec/commands/emissary_read_template_test.go](cmd/argoexec/commands/emissary_read_template_test.go)
- [cmd/argoexec/commands/emissary_ready_test.go](cmd/argoexec/commands/emissary_ready_test.go)
- [cmd/argoexec/commands/emissary_test.go](cmd/argoexec/commands/emissary_test.go)
- [cmd/argoexec/commands/emissary_windows_test.go](cmd/argoexec/commands/emissary_windows_test.go)
- [docs/cost-optimisation.md](docs/cost-optimisation.md)
- [docs/initless-pod.md](docs/initless-pod.md)
- [examples/gc-ttl.yaml](examples/gc-ttl.yaml)
- [server/artifacts/artifact_server.go](server/artifacts/artifact_server.go)
- [server/artifacts/artifact_server_test.go](server/artifacts/artifact_server_test.go)
- [test/e2e/artifacts_test.go](test/e2e/artifacts_test.go)
- [test/e2e/signals_test.go](test/e2e/signals_test.go)
- [test/e2e/testdata/artifactgc/artgc-step-wf-tmpl-no-gc.yaml](test/e2e/testdata/artifactgc/artgc-step-wf-tmpl-no-gc.yaml)
- [test/e2e/testdata/artifactgc/artgc-template-no-gc.yaml](test/e2e/testdata/artifactgc/artgc-template-no-gc.yaml)
- [test/e2e/testdata/signaled-workflow.yaml](test/e2e/testdata/signaled-workflow.yaml)
- [workflow/controller/artifact_gc.go](workflow/controller/artifact_gc.go)
- [workflow/controller/artifact_gc_test.go](workflow/controller/artifact_gc_test.go)
- [workflow/executor/emissary/emissary.go](workflow/executor/emissary/emissary.go)

</details>



This page documents the garbage collection (GC) and resource management systems in Argo Workflows. These systems automatically clean up completed workflows, associated Kubernetes resources (pods, PVCs), artifacts, and internal tracking objects to prevent cluster resource exhaustion.

## Overview

Argo Workflows implements multiple independent garbage collection mechanisms:

| Resource Type | GC Mechanism | Controller | Configuration |
|---------------|--------------|------------|---------------|
| Workflows | TTL Strategy + Retention Policies | GC Controller | `ttlStrategy`, `retentionPolicy` |
| Pods | Controller-managed cleanup | Workflow Controller | `podGC` configmap settings |
| Artifacts | Workflow Controller Pods | Workflow Controller | `artifactGC` workflow spec |
| PVCs | Finalizer-based deletion | Workflow Controller | `ARGO_REMOVE_PVC_PROTECTION_FINALIZER` |
| WorkflowTaskResults | Age-based cleanup | Workflow Controller | `RECENTLY_DELETED_POD_DURATION` |

**Sources:** [docs/cost-optimisation.md:40-70](), [workflow/controller/artifact_gc.go:25-54](), [workflow/controller/taskresult.go:71-78]()

## System Architecture

```mermaid
graph TB
    subgraph "Kubernetes API Server"
        WF["Workflow (CRD)"]
        Pods["Pods"]
        PVCs["PersistentVolumeClaims"]
        TaskResults["WorkflowTaskResult (CRD)"]
    end
    
    subgraph "Workflow Controller"
        WFCtrl["WorkflowController"]
        WOC["wfOperationCtx"]
        TaskReconciler["taskResultReconciliation"]
        ArtGC["garbageCollectArtifacts"]
    end
    
    subgraph "External Storage"
        S3["Artifact Storage"]
    end
    
    WF -->|"watches"| WFCtrl
    WFCtrl -->|"instantiates"| WOC
    WOC -->|"manages lifecycle"| Pods
    WOC -->|"triggers"| ArtGC
    ArtGC -->|"spawns GC Pods"| Pods
    Pods -->|"deletes"| S3
    
    TaskReconciler -->|"reads"| TaskResults
    TaskReconciler -->|"updates status"| WF
    
    WOC -->|"removes finalizer"| PVCs
```

**Diagram: Garbage Collection Data Flow**

**Sources:** [workflow/controller/artifact_gc.go:56-76](), [workflow/controller/artifact_gc.go:127-160](), [workflow/controller/taskresult.go:79-146]()

## Workflow TTL Strategy

The TTL (Time To Live) strategy automatically deletes workflows after a specified duration following completion. This is handled by the `ttlStrategy` field in the Workflow spec.

**Workflow Spec Example:**
```yaml
spec:
  ttlStrategy:
    secondsAfterCompletion: 10 # TTL after completion
    secondsAfterSuccess: 5     # TTL after success
    secondsAfterFailure: 5     # TTL after failure
```
[examples/gc-ttl.yaml:4-12]()

The controller evaluates these fields to determine when a workflow should be removed from the cluster. If `secondsAfterCompletion` is set, it acts as a default that can be overridden by status-specific fields [examples/gc-ttl.yaml:1-12]().

**Sources:** [examples/gc-ttl.yaml:1-12](), [docs/cost-optimisation.md:60-70]()

## Pod Garbage Collection

Pods created by workflows are not deleted by Kubernetes by default. The `podGC` strategy defines when the controller should delete pods to save cluster resources.

| Strategy | Description |
|----------|-------------|
| `OnPodCompletion` | Deletes the pod as soon as it finishes. |
| `OnPodSuccess` | Deletes the pod only if it succeeded. |
| `OnWorkflowCompletion` | Deletes all pods when the workflow finishes. |
| `OnWorkflowSuccess` | Deletes all pods only if the workflow succeeded. |

**Sources:** [docs/cost-optimisation.md:55-55](), [docs/cost-optimisation.md:68-70]()

## Artifact Garbage Collection

Argo Workflows can automatically delete artifacts from external storage (S3, GCS, etc.) when a workflow is completed or deleted. This feature is gated by the `ARGO_ARTIFACT_GC_ENABLED` environment variable (defaults to `true`) [workflow/controller/artifact_gc.go:28-28]().

### Implementation Logic

The `wfOperationCtx` handles artifact GC through several key functions:
1. `addArtifactGCFinalizer`: Adds `workflows.argoproj.io/artifact-gc` finalizer to the workflow if `HasArtifactGC()` returns true [workflow/controller/artifact_gc.go:30-54]().
2. `garbageCollectArtifacts`: Orchestrates the deletion based on the current workflow state [workflow/controller/artifact_gc.go:56-76]().
3. `artifactGCStrategiesReady`: Determines if the workflow is in a state (Completed or Deleted) that triggers GC [workflow/controller/artifact_gc.go:107-122]().
4. `processArtifactGCStrategy`: Spawns Pods to perform the actual deletion. It groups artifacts by the required ServiceAccount and Pod Metadata to minimize Pod overhead [workflow/controller/artifact_gc.go:127-160]().

### Artifact GC Strategies
- `OnWorkflowCompletion`: Artifacts are deleted as soon as the workflow finishes [workflow/controller/artifact_gc.go:111-113]().
- `OnWorkflowDeletion`: Artifacts are deleted only when the Workflow object itself is deleted [workflow/controller/artifact_gc.go:116-118]().

**Sources:** [workflow/controller/artifact_gc.go:78-104](), [workflow/controller/artifact_gc.go:107-122](), [workflow/controller/artifact_gc.go:30-54]()

## Persistent Volume Claim (PVC) Management

When workflows use `volumeClaimTemplates`, PVCs are created. The `Volume Claim GC` strategy determines when these are removed. By default, claims are only deleted when a workflow is successful [docs/cost-optimisation.md:38-38]().

The environment variable `ARGO_REMOVE_PVC_PROTECTION_FINALIZER` (default `true`) allows the controller to remove the `kubernetes.io/pvc-protection` finalizer from PVCs to ensure that deletion is not blocked by terminating pods.

**Sources:** [docs/cost-optimisation.md:38-38]()

## WorkflowTaskResult Reconciliation

`WorkflowTaskResult` objects pass data (outputs, progress) from the executor to the controller. The controller reconciles these into the workflow status and cleans them up based on age.

```mermaid
graph TD
    subgraph "Code Entities"
        TRInformer["newWorkflowTaskResultInformer"]
        TRReconcile["taskResultReconciliation"]
        MarkComplete["MarkTaskResultComplete"]
    end

    subgraph "Data"
        TR["WorkflowTaskResult"]
        WFS["WorkflowStatus"]
    end

    TRInformer -->|"watches"| TR
    TRReconcile -->|"processes"| TR
    TRReconcile -->|"updates"| WFS
    TRReconcile -->|"calls"| MarkComplete
```

**Diagram: Task Result Lifecycle**

### Cleanup Durations
- `RECENTLY_DELETED_POD_DURATION`: (Default `2m`) The grace period to wait for a task result after a pod is deleted [workflow/controller/taskresult.go:71-73]().
- `TASK_RESULT_TIMEOUT_DURATION`: (Default `10m`) The timeout before marking a task result as completed even if the pod still exists [workflow/controller/taskresult.go:75-77]().

**Sources:** [workflow/controller/taskresult.go:26-69](), [workflow/controller/taskresult.go:79-146]()

## Emissary Resource Cleanup

The Emissary executor uses a shared `emptyDir` volume at `/var/run/argo` for internal communication. In the init-less pod mode, the `supervisor` container and `main` container use this volume to exchange exit codes and artifact status [workflow/executor/emissary/emissary.go:28-49]().

Key cleanup actions in the executor:
- `RemoveAll()`: The Artifact Server ensures multipart form temp files are removed after upload [server/artifacts/artifact_server.go:155-159]().
- `signal` file: The auxiliary container writes to `/var/run/argo/ctr/${containerName}/signal` to terminate sub-processes, which is then cleaned up by the receiving container [workflow/executor/emissary/emissary.go:46-49]().

**Sources:** [workflow/executor/emissary/emissary.go:28-49](), [server/artifacts/artifact_server.go:155-159](), [cmd/argoexec/commands/emissary.go:64-69]()

---

# Page: High Availability and Scaling

# High Availability and Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [docs/assets/videos.png](docs/assets/videos.png)
- [docs/crd-installer.md](docs/crd-installer.md)
- [docs/environment-variables.md](docs/environment-variables.md)
- [docs/high-availability.md](docs/high-availability.md)
- [docs/installation.md](docs/installation.md)
- [docs/kubectl.md](docs/kubectl.md)
- [docs/quick-start.md](docs/quick-start.md)
- [docs/scaling.md](docs/scaling.md)
- [docs/training.md](docs/training.md)
- [docs/walk-through/argo-cli.md](docs/walk-through/argo-cli.md)
- [manifests/README.md](manifests/README.md)
- [util/informer/transform.go](util/informer/transform.go)
- [util/informer/transform_test.go](util/informer/transform_test.go)
- [util/unstructured/unstructured.go](util/unstructured/unstructured.go)
- [workflow/controller/healthz.go](workflow/controller/healthz.go)
- [workflow/controller/healthz_test.go](workflow/controller/healthz_test.go)
- [workflow/controller/informer/tolerant_cluster_workflow_template_informer.go](workflow/controller/informer/tolerant_cluster_workflow_template_informer.go)
- [workflow/controller/informer/tolerant_workflow_template_informer.go](workflow/controller/informer/tolerant_workflow_template_informer.go)
- [workflow/controller/ns_watcher.go](workflow/controller/ns_watcher.go)
- [workflow/controller/operator_concurrency_test.go](workflow/controller/operator_concurrency_test.go)
- [workflow/controller/pod/controller.go](workflow/controller/pod/controller.go)
- [workflow/controller/pod/controller_test.go](workflow/controller/pod/controller_test.go)
- [workflow/controller/taskresult.go](workflow/controller/taskresult.go)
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

</details>



## Purpose and Scope

This document describes the high availability (HA) and scaling capabilities of the Argo Workflows controller and server. It covers leader election for active-passive HA, horizontal scaling patterns using instance IDs, worker concurrency configuration, and rate limiting mechanisms. It also details the synchronization subsystem used for cross-cluster and local resource locking, including the hot-reload of namespace parallelism added in v4.1.

---

## Leader Election for High Availability

The workflow controller supports running multiple replicas in an active-passive configuration using Kubernetes leader election. Only one controller instance is active at a time, while others remain on standby.

### Leader Election Architecture

```mermaid
graph TB
    subgraph "Kubernetes Cluster"
        Lease["Lease Resource<br/>'workflow-controller'"]
        
        subgraph "Controller Replicas"
            Controller1["workflow-controller Pod 1<br/>LEADER"]
            Controller2["workflow-controller Pod 2<br/>STANDBY"]
        end
    end
    
    Controller1 -->|"Acquires Lock via<br/>leaderelection.RunOrDie"| Lease
    Controller2 -.->|"Watches via<br/>resourcelock.LeaseLock"| Lease
    
    Controller1 -->|"Starts wfController.Run()"| Workers["Worker Pools"]
    
    Sources: [cmd/workflow-controller/main.go:165-183]()
```

**Leader Election Components**

Sources: [cmd/workflow-controller/main.go:165-183]()

### Configuration and Failover

Leader election is enabled by default unless the `LEADER_ELECTION_DISABLE` environment variable is set to `"true"` [cmd/workflow-controller/main.go:138-140](). The controller uses the `LEADER_ELECTION_IDENTITY` environment variable to identify itself during the election process [cmd/workflow-controller/main.go:146-149]().

Key parameters are sourced from environment variables:
*   `LEADER_ELECTION_LEASE_DURATION`: Default `15s` [cmd/workflow-controller/main.go:171]().
*   `LEADER_ELECTION_RENEW_DEADLINE`: Default `10s` [cmd/workflow-controller/main.go:172]().
*   `LEADER_ELECTION_RETRY_PERIOD`: Default `5s` [cmd/workflow-controller/main.go:173]().

The leader election uses a `resourcelock.LeaseLock` targeting a resource named `workflow-controller` (or `workflow-controller-<instanceID>`) within the deployment namespace [cmd/workflow-controller/main.go:151-154](), [cmd/workflow-controller/main.go:166-169]().

Sources: [cmd/workflow-controller/main.go:138-183]()

---

## Horizontal Scaling and Sharding

While the controller itself uses active-passive HA for a single set of workflows, horizontal scaling is achieved through sharding using **Instance IDs** or **Namespace isolation**.

### Instance ID Architecture

```mermaid
graph LR
    subgraph "Workflows"
        WF1["Workflow A<br/>label: controller-instanceid=i1"]
        WF2["Workflow B<br/>label: controller-instanceid=i2"]
    end

    subgraph "Controllers"
        Ctrl1["Controller 1<br/>Config: InstanceID=i1"]
        Ctrl2["Controller 2<br/>Config: InstanceID=i2"]
    end

    WF1 --- Ctrl1
    WF2 --- Ctrl2

    Sources: [docs/scaling.md:109-124]()
```

### Configuration
1.  **Instance ID**: By setting `instanceID` in the `workflow-controller-configmap`, a controller will only process workflows that have a matching `workflows.argoproj.io/controller-instanceid` label [docs/scaling.md:111-124]().
2.  **Namespace Isolation**: Running the controller with the `--namespaced` flag restricts it to a single namespace. Multiple controllers can be deployed across different namespaces to distribute load [docs/scaling.md:105-107](), [cmd/workflow-controller/main.go:70-73]().
3.  **Managed Namespaces**: The `--managed-namespace` flag allows a controller to watch a specific namespace other than the one it is deployed in [cmd/workflow-controller/main.go:71](), [cmd/workflow-controller/main.go:117-123]().

Sources: [docs/scaling.md:103-124](), [cmd/workflow-controller/main.go:53-73]()

---

## Controller Scalability Patterns

Scalability is managed by adjusting the concurrency of worker pools, tuning Kubernetes API interactions, and leveraging memory optimizations introduced in v4.1.

### Worker Pool Tuning
The controller utilizes several worker pools to handle different lifecycle events. These can be tuned via CLI flags:

| Flag | Default | Purpose |
| :--- | :--- | :--- |
| `--workflow-workers` | (32) | Concurrent workflow reconciliations [cmd/workflow-controller/main.go:63](). |
| `--workflow-ttl-workers` | (4) | Concurrent TTL-based deletions [cmd/workflow-controller/main.go:64](). |
| `--pod-cleanup-workers` | (4) | Concurrent pod garbage collection [cmd/workflow-controller/main.go:65](). |
| `--cron-workflow-workers` | (8) | Concurrent cron schedule evaluations [cmd/workflow-controller/main.go:66](). |
| `--workflow-archive-workers` | (4) | Concurrent database archiving tasks [cmd/workflow-controller/main.go:67](). |

Sources: [cmd/workflow-controller/main.go:53-73](), [docs/scaling.md:18-29]()

### API Rate Limiting and Performance
To prevent overwhelming the Kubernetes API server, the controller implements client-side rate limiting:
*   **QPS/Burst**: Configured via `--qps` (default 20) and `--burst` (default 30) [docs/scaling.md:52-60](), [cmd/workflow-controller/main.go:68-69]().
*   **Resource Rate Limit**: Specifically limits Pod creation requests per second via the `resourceRateLimit` setting in the ConfigMap [docs/scaling.md:77-90]().
*   **Memory Optimization (v4.1)**: The controller now strips `metadata.managedFields` from objects before caching them in informers, significantly reducing memory usage per cached object [docs/scaling.md:18-20](). This is implemented via `informerutil.StripManagedFields` [workflow/controller/taskresult.go:56-57]().

Sources: [docs/scaling.md:18-102](), [cmd/workflow-controller/main.go:101-102](), [workflow/controller/taskresult.go:56-57]()

---

## Cross-Cluster Synchronization

Argo Workflows provides a synchronization subsystem to manage shared resources (mutexes and semaphores) across workflows.

### Sync Manager Architecture

```mermaid
graph TD
    subgraph "Manager [workflow/sync/sync_manager.go]"
        M["Manager Struct"]
        DB["sqldb.SessionProxy"]
        SLM["syncLockMap"]
    end

    subgraph "Lock Types"
        S["prioritySemaphore"]
        MX["mutex"]
    end

    M --> SLM
    SLM --> S
    SLM --> MX
    M --> DB
    
    S -->|"Queries"| DB
    MX -->|"Queries"| DB

    Sources: [workflow/sync/sync_manager.go:32-43](), [workflow/sync/semaphore.go:15-23]()
```

### Implementation Details
*   **Storage**: Synchronization can be backed by Kubernetes ConfigMaps (local) or a SQL database (cross-cluster/persistence) [workflow/sync/sync_manager.go:63-73]().
*   **Dynamic Limits**: v4.1 supports counters for mutexes and semaphores. The `Manager` uses a `GetSyncLimit` function to resolve limits, which can be hot-reloaded from ConfigMaps [workflow/sync/sync_manager.go:26-30](), [workflow/sync/sync_manager.go:87-97]().
*   **Heartbeat**: When using database-backed synchronization, the `Manager` runs a `dbControllerHeartbeat` to ensure lock ownership is maintained and stale locks are released [workflow/sync/sync_manager.go:101-104]().
*   **Priority Queuing**: Semaphores use a `priorityQueue` to manage pending workflows based on their creation time and priority [workflow/sync/semaphore.go:15-23](), [workflow/sync/semaphore.go:152-164]().
*   **Cleanup**: The `CheckWorkflowExistence` function periodically verifies that workflows holding or pending locks still exist in the cluster, releasing orphaned locks if the workflow is gone [workflow/sync/sync_manager.go:119-151]().

Sources: [workflow/sync/sync_manager.go:26-151](), [workflow/sync/semaphore.go:15-164]()

---

## Argo Server Scaling

The Argo Server (API Gateway) also supports scaling through multiple replicas and rate limiting.

### Server HA and Scaling Features
*   **Multi-Replica**: Multiple Argo Server pods can run behind a LoadBalancer [server/apiserver/argoserver.go:89-110]().
*   **API Rate Limiting**: Limits requests per IP using a memory store. Configured via `--api-rate-limit` [server/apiserver/argoserver.go:106](), [server/apiserver/argoserver.go:176-182](), [cmd/argo/commands/server.go:56]().
*   **Resource Caching**: The server can cache Workflows, WorkflowTemplates, and ClusterWorkflowTemplates in an in-memory SQLite database to reduce Kubernetes API load and improve UI responsiveness [pkg/apiclient/argo-kube-client.go:41-66](), [pkg/apiclient/argo-kube-client.go:139-178]().
*   **GRPC Tuning**: Message sizes can be adjusted via the `GRPC_MESSAGE_SIZE` environment variable (default 100MB) [server/apiserver/argoserver.go:134-140]().

Sources: [server/apiserver/argoserver.go:89-182](), [cmd/argo/commands/server.go:39-191](), [pkg/apiclient/argo-kube-client.go:41-178]()

---

# Page: Upgrading

# Upgrading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.features/released/v4.0.0/deprecate-36.md](.features/released/v4.0.0/deprecate-36.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [CHANGELOG-2-x-x.md](CHANGELOG-2-x-x.md)
- [CHANGELOG-3-x-x.md](CHANGELOG-3-x-x.md)
- [CHANGELOG.md](CHANGELOG.md)
- [_typos.toml](_typos.toml)
- [dev/nix/node-packages.nix](dev/nix/node-packages.nix)
- [dev/nix/package.json](dev/nix/package.json)
- [docs/metrics.md](docs/metrics.md)
- [docs/new-features.md](docs/new-features.md)
- [docs/public-api.md](docs/public-api.md)
- [docs/releases.md](docs/releases.md)
- [docs/tested-kubernetes-versions.md](docs/tested-kubernetes-versions.md)
- [docs/upgrading.md](docs/upgrading.md)
- [hack/changelog.sh](hack/changelog.sh)
- [hack/docs/copy-readme.sh](hack/docs/copy-readme.sh)
- [hack/docs/tested-versions.sh](hack/docs/tested-versions.sh)
- [hack/k8s-versions.sh](hack/k8s-versions.sh)
- [hack/pull-build-images.sh](hack/pull-build-images.sh)
- [hack/recurl.sh](hack/recurl.sh)
- [hack/ssh_known_hosts](hack/ssh_known_hosts)
- [hack/update-image-tags.sh](hack/update-image-tags.sh)
- [hack/update-ssh-known-hosts.sh](hack/update-ssh-known-hosts.sh)
- [test/e2e/agent_test.go](test/e2e/agent_test.go)
- [test/e2e/metrics_test.go](test/e2e/metrics_test.go)
- [ui/src/modals/new-version-modal.tsx](ui/src/modals/new-version-modal.tsx)
- [workflow/controller/operator_metrics_test.go](workflow/controller/operator_metrics_test.go)
- [workflow/metrics/metrics.go](workflow/metrics/metrics.go)
- [workflow/metrics/metrics_test.go](workflow/metrics/metrics_test.go)
- [workflow/metrics/util.go](workflow/metrics/util.go)
- [workflow/metrics/work_queue_test.go](workflow/metrics/work_queue_test.go)

</details>



This document provides procedures and guidelines for upgrading Argo Workflows to newer versions. It covers version compatibility, breaking changes (specifically for v4.0 and v4.1), upgrade procedures, and rollback strategies.

For information about installation procedures, see [Installation and Deployment](4.1). For configuration changes after upgrading, see [Configuration](4.2).

## Overview

Argo Workflows follows an `x.y.z` versioning scheme where:
- **Major versions** (`x`) are reserved for significant architectural changes.
- **Minor versions** (`y`) may contain breaking changes and new features.
- **Patch versions** (`z`) contain only bug fixes and minor features.

**Important**: Argo Workflows does _not_ use Semantic Versioning. Minor version upgrades may introduce breaking changes. Breaking changes are typically identified in commit messages with a `!` (e.g., `feat!: breaking change`).

Sources: [docs/releases.md:7-11](), [docs/upgrading.md:5-6]()

## Version Compatibility

### Component Version Requirements

The `workflow-controller`, `argo-server`, and `argo` CLI should be the same version. Version skew between these components is not officially supported.

```mermaid
graph LR
    subgraph "Version Alignment"
        Controller["workflow-controller<br/>v4.x.y"]
        Server["argo-server<br/>v4.x.y"]
        CLI["argo CLI<br/>v4.x.y"]
    end
    
    Controller -.-> K8s["Kubernetes<br/>Tested Versions"]
    Server -.-> K8s
    
    style Controller stroke-dasharray: 5 5
    style Server stroke-dasharray: 5 5
```

Sources: [docs/releases.md:23-25]()

### Kubernetes Version Support

Argo Workflows is tested against two minor versions of Kubernetes. While generally backward compatible with newer K8s versions due to reliance on stable APIs (Pods, ConfigMaps), only the tested versions are officially supported for each release.

Sources: [docs/releases.md:42-53]()

## Upgrade Procedures

### Step-by-Step Upgrade

#### 1. Update Custom Resource Definitions (CRDs)
Official release manifests now default to "full" CRDs with validation information. This enables `kubectl explain` and Kubernetes Validating Admission Policies. In v4.1, a new `argo-workflows-crdinstaller` image is provided to simplify this process in air-gapped or restricted environments.

```bash
# Apply full CRDs for v4.0.0
kubectl apply --server-side --kustomize https://github.com/argoproj/argo-workflows/manifests/base/crds/full?ref=v4.0.0
```

Sources: [docs/upgrading.md:96-108](), [docs/new-features.md:53-57](), [CHANGELOG.md:63-63]()

#### 2. Upgrade Workflow Controller and Server
Update the deployment images to the target version. For v4.1.2, note that SSO session tokens have changed; users will be logged out once upon upgrade.

Sources: [docs/upgrading.md:8-15](), [CHANGELOG.md:11-13]()

## Version-Specific Migration Notes

### Upgrading to v4.1.2
*   **SSO Session Tokens**: The token format has changed to fix oversized cookies. Existing session cookies will fail to validate, requiring a one-time re-login for UI and CLI users.

Sources: [docs/upgrading.md:8-15](), [CHANGELOG.md:11-13]()

### Upgrading to v4.1
*   **Controller Cache Optimization**: The controller now strips `metadata.managedFields` from objects in its informer caches to reduce memory footprint. This is internal and does not affect objects in the Kubernetes API.
*   **Removal of INFORMER_WRITE_BACK**: The `INFORMER_WRITE_BACK` environment variable has been removed. New internal mechanisms prevent reprocessing, making this toggle unnecessary.
*   **CLI Archive Commands**: `argo archive get`, `delete`, `resubmit`, and `retry` now accept workflow names in addition to UIDs.

Sources: [docs/upgrading.md:17-40](), [CHANGELOG.md:88-88]()

### Upgrading to v4.0
*   **Removed Deprecated Fields**: Features deprecated in v3.6 have been removed. This includes singular versions of synchronization and scheduling fields.
*   **Python SDK Removal**: The official Python SDK (`argo-workflows` on PyPI) is removed. Users must migrate to [Hera](https://github.com/argoproj-labs/hera).
*   **Metric Name Validation**: Custom metrics and labels must now be valid Prometheus/OpenTelemetry names (alphanumeric and `_` only).

| Deprecated Field | Migration Path |
|------------------|----------------|
| `schedule` (CronWorkflow) | Use `schedules` (plural) |
| `mutex` (Workflow/Template) | Use `mutexes` (plural) |
| `semaphore` (Workflow/Template) | Use `semaphores` (plural) |
| `podPriority` | Use `podPriorityClassName` |

Sources: [docs/upgrading.md:67-95](), [workflow/metrics/util.go:18-21](), [docs/metrics.md:40-42]()

### Upgrading to v4.0.7 / v3.7.16
*   **Output Resolution**: Referencing an output parameter of a `Skipped` or `Omitted` step now resolves to a `valueFrom.default`, a consumer `default`, or `nil` in expressions. If unhandled, the node fails terminally instead of hanging.

Sources: [docs/upgrading.md:41-66]()

## Post-Upgrade Verification

### Health and Metrics
Verify the controller health via the `/healthz` endpoint. Monitor the `deprecated_feature` metric to identify legacy field usage.

```mermaid
graph TD
    subgraph "Natural Language Space"
        MetricsEndpoint["Metrics API"]
        DeprecationCheck["Deprecation Monitoring"]
    end

    subgraph "Code Entity Space"
        NewMetrics["workflow/metrics/metrics.go:New()"]
        AddDeprecation["telemetry.AddDeprecationCounter"]
        MetricsStruct["type Metrics struct"]
    end

    MetricsEndpoint --- NewMetrics
    DeprecationCheck --- AddDeprecation
    NewMetrics --- MetricsStruct
    NewMetrics --- AddDeprecation
```

Sources: [workflow/metrics/metrics.go:13-35](), [docs/metrics.md:123-138]()

### Legacy Field Conversion Logic
The system uses internal "Legacy" types to handle the transition of deprecated fields during the upgrade phase.

```mermaid
classDiagram
    class LegacySynchronization {
        +Semaphore *SemaphoreRef
        +Mutex *Mutex
        +Semaphores []*SemaphoreRef
        +Mutexes []*Mutex
        +ToCurrent() Synchronization
    }
    class LegacyWorkflowSpec {
        +Templates []LegacyTemplate
        +ToCurrent() WorkflowSpec
    }
    LegacyWorkflowSpec --> LegacySynchronization : uses
    note for LegacySynchronization "Handles removal of singular mutex/semaphore"
```

Sources: [workflow/convert/legacy_types.go:14-49](), [workflow/convert/legacy_types.go:69-98]()

## Rollback Procedures

1.  **Revert Controller/Server Images**: Revert deployment images to the previous version.
2.  **CRD Compatibility**: v4.x CRDs are generally compatible with v3.x controllers, but if issues arise, revert CRDs using pre-upgrade backups.
3.  **SSO Sessions**: If rolling back from v4.1.2, users may need to log in again as the session token format will revert.
4.  **Configuration**: Restore any removed environment variables (like `INFORMER_WRITE_BACK`) if the older version requires them.

Sources: [docs/upgrading.md:10-15](), [docs/upgrading.md:34-40](), [CHANGELOG.md:11-13]()

---
Sources:
- [CHANGELOG.md:1-90]()
- [docs/releases.md:7-53]()
- [docs/upgrading.md:1-108]()
- [docs/metrics.md:1-138]()
- [docs/new-features.md:1-65]()
- [workflow/metrics/metrics.go:13-72]()
- [workflow/convert/legacy_types.go:1-176]()
- [workflow/metrics/util.go:13-50]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/builder/Dockerfile](.devcontainer/builder/Dockerfile)
- [.devcontainer/builder/devcontainer-lock.json](.devcontainer/builder/devcontainer-lock.json)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/pre-build.sh](.devcontainer/pre-build.sh)
- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/regression.yaml](.github/ISSUE_TEMPLATE/regression.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.windows](Dockerfile.windows)
- [Makefile](Makefile)
- [community/README.md](community/README.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/running-locally.md](docs/running-locally.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [gomod2nix.toml](gomod2nix.toml)
- [hack/cherry-pick.sh](hack/cherry-pick.sh)
- [hack/release-notes.md](hack/release-notes.md)
- [server/auth/webhook/bitbucket.go](server/auth/webhook/bitbucket.go)
- [server/auth/webhook/bitbucketserver.go](server/auth/webhook/bitbucketserver.go)
- [server/auth/webhook/gitlab.go](server/auth/webhook/gitlab.go)

</details>



This guide helps developers build, test, and contribute to the Argo Workflows codebase. It covers the build system, development environment setup, code generation pipeline, and testing infrastructure. This page provides an overview; see child pages for detailed information on specific topics.

For information on contributing PRs and community participation, see [Contributing](#5.7). For hands-on setup instructions, see [Development Environment](#5.2) and [Building from Source](#5.1).

---

## Project Structure Overview

The Argo Workflows repository is organized into several key areas, each serving a specific purpose in the build and runtime system.

```mermaid
graph TB
    subgraph "Source Code"
        cmd["cmd/<br/>workflow-controller/<br/>argo/<br/>argoexec/"]
        pkg["pkg/<br/>Core Libraries"]
        api["api/<br/>Protobuf Definitions"]
        ui_src["ui/<br/>React TypeScript"]
    end
    
    subgraph "Build System"
        Makefile["Makefile<br/>Build Orchestration"]
        Dockerfile["Dockerfile<br/>Multi-stage Builds"]
        go_mod["go.mod<br/>Go Dependencies"]
    end
    
    subgraph "Generated Artifacts"
        dist["dist/<br/>Compiled Binaries"]
        ui_dist["ui/dist/app/<br/>Built UI Assets"]
        manifests["manifests/<br/>K8s YAMLs"]
        swagger["pkg/apiclient/*.swagger.json"]
    end
    
    subgraph "Testing Infrastructure"
        test_e2e["test/e2e/<br/>E2E Test Suites"]
        test_unit["*_test.go<br/>Unit Tests"]
        ci_workflows[".github/workflows/"]
    end
    
    cmd --> dist
    ui_src --> ui_dist
    pkg --> dist
    api --> swagger
    
    Makefile --> dist
    Makefile --> ui_dist
    Makefile --> manifests
    
    Dockerfile --> dist
    
    ci_workflows --> test_e2e
    ci_workflows --> test_unit
```

**Sources:** [Makefile:1-100](), [Dockerfile:1-131](), [go.mod:1-5]()

---

## Build System Architecture

The build system is centered around a comprehensive `Makefile` that orchestrates compilation, code generation, testing, and image building. The build process produces multiple artifacts for different deployment targets.

### Core Build Targets

The following diagram maps `make` targets to their output artifacts and source dependencies:

```mermaid
graph LR
    subgraph "Make Targets"
        make_controller["make dist/workflow-controller"]
        make_cli["make dist/argo"]
        make_argoexec["make dist/argoexec"]
        make_ui["make argo-ui"]
        make_codegen["make codegen"]
    end
    
    subgraph "Binaries"
        controller_bin["dist/workflow-controller"]
        cli_bin["dist/argo"]
        argoexec_bin["dist/argoexec"]
    end
    
    subgraph "UI Artifacts"
        ui_bundle["ui/dist/app/index.html"]
    end
    
    subgraph "Generated Code"
        deepcopy["zz_generated.deepcopy.go"]
        openapi["openapi_generated.go"]
        proto["generated.proto"]
        swagger_files["*.swagger.json"]
    end
    
    subgraph "Source Files"
        controller_src["cmd/workflow-controller/"]
        cli_src["cmd/argo/"]
        argoexec_src["cmd/argoexec/"]
        ui_src["ui/src/"]
        types["pkg/apis/workflow/v1alpha1/"]
    end
    
    make_controller --> controller_bin
    make_cli --> cli_bin
    make_argoexec --> argoexec_bin
    make_ui --> ui_bundle
    make_codegen --> deepcopy
    make_codegen --> openapi
    make_codegen --> proto
    
    controller_src --> controller_bin
    cli_src --> cli_bin
    argoexec_src --> argoexec_bin
    ui_src --> ui_bundle
    types --> deepcopy
    types --> openapi
    types --> proto
```

**Key Makefile Targets:**

| Target | Purpose | Output |
|--------|---------|--------|
| `dist/workflow-controller` | Build workflow controller binary | `dist/workflow-controller` |
| `dist/argo` | Build Argo CLI (includes UI) | `dist/argo` |
| `dist/argoexec` | Build workflow executor binary | `dist/argoexec` |
| `codegen` | Generate code from types | Multiple generated files |
| `test` | Run unit tests | Test reports |
| `start` | Start controller/server locally | Running processes via Tilt |

**Sources:** [Makefile:64-89](), [Makefile:92-96](), [Dockerfile:48-80]()

### Build Metadata Injection

Build metadata is injected at compile time via linker flags (`LDFLAGS`). This allows binaries to report version information:

```mermaid
graph LR
    subgraph "Git Information"
        git_commit["GIT_COMMIT<br/>git rev-parse HEAD"]
        git_tag["GIT_TAG<br/>git describe --tags"]
        git_tree_state["GIT_TREE_STATE<br/>clean/dirty"]
        build_date["BUILD_DATE<br/>ISO 8601 timestamp"]
    end
    
    subgraph "Linker Flags"
        ldflags["LDFLAGS<br/>-X github.com/argoproj/argo-workflows/v4.version=<br/>-X github.com/argoproj/argo-workflows/v4.buildDate=<br/>-X github.com/argoproj/argo-workflows/v4.gitCommit="]
    end
    
    subgraph "Binary Output"
        binary["dist/argo<br/>dist/workflow-controller<br/>dist/argoexec"]
        version_cmd["argo version"]
    end
    
    git_commit --> ldflags
    git_tag --> ldflags
    git_tree_state --> ldflags
    build_date --> ldflags
    
    ldflags --> binary
    binary --> version_cmd
```

**Sources:** [Makefile:33-50](), [Dockerfile:2-4](), [go.mod:1]()

---

## Code Generation Pipeline

Argo Workflows uses extensive code generation to maintain consistency between API definitions, Kubernetes CRDs, OpenAPI schemas, and client SDKs. The `make codegen` target orchestrates this pipeline using tools like `controller-gen`, `openapi-gen`, and `protoc`. For details, see [Code Generation](#5.4).

**Sources:** [Makefile:92-93](), [Makefile:150-160]()

---

## Multi-Stage Docker Builds

The `Dockerfile` uses Docker's multi-stage build feature to create optimized images for different components. This approach allows for efficient layer caching and minimal final image sizes.

### Docker Build Stages

```mermaid
graph TB
    subgraph "Base Images"
        golang_base["golang:1.26.5-alpine3.23<br/>builder stage"]
        node_base["node:20-alpine<br/>argo-ui stage"]
        distroless["gcr.io/distroless/static-debian13<br/>Final runtime"]
    end
    
    subgraph "Build Stages"
        argoexec_build["argoexec-build<br/>FROM builder<br/>make dist/argoexec"]
        controller_build["workflow-controller-build<br/>FROM builder<br/>make dist/workflow-controller"]
        argocli_build["argocli-build<br/>FROM builder<br/>make dist/argo"]
        ui_build["argo-ui<br/>FROM node<br/>yarn build"]
    end
    
    subgraph "Final Images"
        argoexec_image["argoexec<br/>FROM distroless<br/>COPY argoexec"]
        controller_image["workflow-controller<br/>FROM distroless<br/>COPY workflow-controller"]
        argocli_image["argocli<br/>FROM distroless<br/>COPY argo"]
        crd_installer["argo-workflows-crdinstaller<br/>FROM kubectl<br/>COPY manifests"]
    end
    
    golang_base --> argoexec_build
    golang_base --> controller_build
    golang_base --> argocli_build
    node_base --> ui_build
    
    argoexec_build --> argoexec_image
    controller_build --> controller_image
    argocli_build --> argocli_image
    ui_build --> argocli_build
    
    distroless --> argoexec_image
    distroless --> controller_image
    distroless --> argocli_image
```

**Build Arguments:**

The Dockerfile accepts build arguments for version metadata:

- `GIT_COMMIT`: Git commit hash [Dockerfile:2]()
- `GIT_TAG`: Git tag [Dockerfile:3]()
- `GIT_TREE_STATE`: Git tree state [Dockerfile:4]()

**Sources:** [Dockerfile:1-155](), [go.mod:3]()

---

## Testing Infrastructure

Argo Workflows has a comprehensive testing strategy spanning unit tests and E2E tests. The project uses `gotestsum` for running tests and generating reports. For details, see [Testing Framework](#5.3).

**Sources:** [Makefile:78-87](), [Makefile:88-90]()

---

## Development Environment

Local development is facilitated through several methods, primarily leveraging `Tilt` for rapid iteration.

### Local Development Workflow

```mermaid
graph TB
    subgraph "Local Processes"
        controller_local["workflow-controller<br/>dist/workflow-controller"]
        server_local["argo-server<br/>dist/argo server"]
    end
    
    subgraph "Kubernetes Cluster"
        k3s_local["K3S cluster<br/>k3d-default"]
        workflow_pods["Workflow pods"]
    end
    
    controller_local --> k3s_local
    server_local --> k3s_local
    k3s_local --> workflow_pods
```

**Development Options:**
1. **Dev Container:** Prebuilt images containing all tools for `amd64` and `arm64` [docs/running-locally.md:15-22]().
2. **Tilt:** Orchestrates building images and running them in-cluster with hot-reload [docs/running-locally.md:70-84]().
3. **K3D:** Fast local Kubernetes cluster setup via `make k3d-up` [docs/running-locally.md:51-59]().

**Sources:** [Makefile:56](), [docs/running-locally.md:3-10](), [.devcontainer/devcontainer.json:1-8]()

---

## Summary

This developer guide provides an overview of the Argo Workflows development infrastructure:

- **Build System:** Comprehensive Makefile orchestrating compilation and image building [Makefile:1-100]().
- **Docker:** Multi-stage Dockerfile for optimized images, including a new CRD installer stage [Dockerfile:1-155]().
- **Environment:** Automated setup via Dev Containers and K3D [docs/running-locally.md:1-60]().
- **Dependencies:** Managed via `go.mod` and `gomod2nix.toml` for Nix environments [go.mod:1-100](), [gomod2nix.toml:1-50]().

For detailed information on specific topics, see the child pages:
- [Building from Source](#5.1)
- [Development Environment](#5.2)
- [Testing Framework](#5.3)
- [Code Generation](#5.4)
- [UI Development](#5.5)
- [Extending Argo Workflows](#5.6)
- [Contributing](#5.7)

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-gomod2nix.yml](.github/workflows/update-gomod2nix.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.windows](Dockerfile.windows)
- [Makefile](Makefile)
- [dev/nix/conf.nix](dev/nix/conf.nix)
- [dev/nix/flake.lock](dev/nix/flake.lock)
- [dev/nix/flake.nix](dev/nix/flake.nix)
- [dev/nix/gomod2nix.toml](dev/nix/gomod2nix.toml)
- [dev/nix/node-env.nix](dev/nix/node-env.nix)
- [devenv.lock](devenv.lock)
- [devenv.nix](devenv.nix)
- [devenv.yaml](devenv.yaml)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [gomod2nix.toml](gomod2nix.toml)
- [server/auth/webhook/bitbucket.go](server/auth/webhook/bitbucket.go)
- [server/auth/webhook/bitbucketserver.go](server/auth/webhook/bitbucketserver.go)
- [server/auth/webhook/gitlab.go](server/auth/webhook/gitlab.go)

</details>



## Purpose and Scope

This document describes the build system for Argo Workflows, including how to compile binaries from source, build Docker images, and manage dependencies. It covers the Makefile-based build system, Go module management, Docker multi-stage builds, and the Nix-based development environment.

For information about setting up a local development environment, see [Development Environment](#5.2). For details about the testing framework, see [Testing Framework](#5.3). For the code generation process, see [Code Generation](#5.4).

---

## Build System Architecture

Argo Workflows uses a **Makefile-based build system** that orchestrates Go compilation, UI bundling, Docker image creation, and code generation. The system is designed to support both local development (often using Tilt or Nix) and multi-architecture release builds.

**Build System Flow**

```mermaid
graph TB
    subgraph "Source Files"
        GoCode["Go Source Code<br/>cmd/, pkg/, workflow/"]
        UICode["UI Source Code<br/>ui/src/"]
        ProtoFiles["Protobuf Definitions<br/>pkg/apiclient/"]
        CRDTypes["CRD Type Definitions<br/>pkg/apis/workflow/v1alpha1/"]
    end
    
    subgraph "Code Generation"
        ProtoGen["protoc<br/>Generate .pb.go, .swagger.json"]
        OpenAPIGen["openapi-gen<br/>Generate openapi_generated.go"]
        DeepCopyGen["controller-gen<br/>Generate zz_generated.deepcopy.go"]
        CRDManifests["Generate CRD Manifests<br/>manifests/base/crds/"]
    end
    
    subgraph "Build Artifacts"
        Binaries["Binaries<br/>dist/argo<br/>dist/workflow-controller<br/>dist/argoexec"]
        UIBundle["UI Bundle<br/>ui/dist/app/index.html"]
        Images["Docker Images<br/>argocli, workflow-controller<br/>argoexec, argoexec-nonroot"]
    end
    
    subgraph "Release Targets"
        MultiArchBinaries["Multi-arch Binaries<br/>linux/amd64, arm64, etc.<br/>darwin/amd64, arm64<br/>windows/amd64"]
        MultiArchImages["Multi-arch Images<br/>linux/amd64, linux/arm64<br/>windows/amd64"]
    end
    
    CRDTypes --> OpenAPIGen
    CRDTypes --> DeepCopyGen
    CRDTypes --> CRDManifests
    ProtoFiles --> ProtoGen
    
    OpenAPIGen --> GoCode
    DeepCopyGen --> GoCode
    ProtoGen --> GoCode
    
    GoCode --> Binaries
    UICode --> UIBundle
    
    UIBundle --> Binaries
    Binaries --> Images
    
    Binaries --> MultiArchBinaries
    Images --> MultiArchImages
```

Sources: [Makefile:1-131](), [Dockerfile:1-140]()

---

## Go Module Management

The project uses Go 1.26.5 [go.mod:3-3](). Dependencies are managed via `go.mod` and `go.sum`.

### Dependency Synchronization (Nix)
For developers using Nix, the project maintains `gomod2nix.toml` to ensure reproducible builds within the Nix sandbox. This file is automatically updated via a GitHub Action whenever `go.mod` or `go.sum` changes [.github/workflows/update-gomod2nix.yml:1-11]().

**Go Module Entity Mapping**
```mermaid
graph LR
    subgraph "Go Code Space"
        GOMOD["go.mod"]
        GOSUM["go.sum"]
    end
    
    subgraph "Nix Code Space"
        GOMOD2NIX["gomod2nix.toml"]
        FLAKE["dev/nix/flake.nix"]
    end
    
    GOMOD -- "defines version" --> GOMOD2NIX
    GOSUM -- "provides hashes" --> GOMOD2NIX
    GOMOD2NIX -- "imported by" --> FLAKE
```
Sources: [go.mod:1-100](), [gomod2nix.toml:1-50](), [dev/nix/flake.nix:12-15]()

---

## Build Variables and Metadata

The build system injects metadata into binaries via Go linker flags. This allows components to report their version, build date, and git status.

**Linker Flags (`LDFLAGS`) Injection** at [Makefile:218-226]():
- `version`: The version string (e.g., `v4.1.0` or `latest`).
- `buildDate`: ISO 8601 timestamp of the build.
- `gitCommit`: The full SHA of the current git commit.
- `gitTreeState`: Indicates if the working directory was `clean` or `dirty`.

**Version Determination Logic** at [Makefile:40-50]():
```makefile
RELEASE_TAG           := $(shell if [[ "$(GIT_TAG)" =~ ^v[0-9]+\.[0-9]+\.[0-9]+.*$$ ]]; then echo "true"; else echo "false"; fi)
VERSION               := latest
ifeq ($(RELEASE_TAG),true)
VERSION               := $(GIT_TAG)
endif
```
Sources: [Makefile:33-50](), [Makefile:218-226]()

---

## Core Build Targets

### Binaries
The Makefile defines targets for the three primary components:

| Target | Entry Point | Description |
|--------|-------------|-------------|
| `dist/argo` | `cmd/argo` | The CLI and Argo Server API gateway. |
| `dist/workflow-controller` | `cmd/workflow-controller` | The core orchestration engine. |
| `dist/argoexec` | `cmd/argoexec` | The executor that runs inside workflow pods. |

**Build Command Example** (for `argoexec`) [Makefile:354-359]():
```makefile
dist/argoexec: $(ARGOEXEC_PKG_FILES) go.sum
	CGO_ENABLED=0 go build -v -gcflags '${GCFLAGS}' -ldflags '${LDFLAGS} -extldflags -static' -o $@ ./cmd/argoexec
```

### UI Assets
The React-based Web UI is built using Yarn. The Makefile target `ui/dist/app/index.html` triggers the production build [Makefile:291-301]().
- **Source:** `ui/src/`
- **Build Command:** `yarn --cwd ui build` [Dockerfile:54-54]()
- **Integration:** The `dist/argo` target depends on these assets when `STATIC_FILES=true` [Makefile:324-324]().

Sources: [Makefile:231-359](), [Dockerfile:39-55]()

---

## Docker Image Builds

The project uses a **multi-stage Dockerfile** to produce optimized, distroless production images and specialized development images.

### Production Images
Production images use `gcr.io/distroless/static-debian13` as a base for security and minimal footprint [Dockerfile:93-93]().

| Image Target | User ID | Entrypoint |
|--------------|---------|------------|
| `argoexec` | root | `argoexec` [Dockerfile:110-114]() |
| `argoexec-nonroot` | 8737 | `argoexec` [Dockerfile:101-107]() |
| `workflow-controller` | 8737 | `workflow-controller` [Dockerfile:118-126]() |
| `argocli` | 8737 | `argo` [Dockerfile:130-140]() |

### Specialized Images
- **CRD Installer:** A new image `argo-workflows-crdinstaller` based on `kubectl` is used to apply CRDs via server-side apply [Dockerfile:144-154]().
- **Dev Images:** Images like `workflow-controller-dev` include the **Delve** debugger (`dlv`) to support remote debugging via Tilt [Dockerfile:162-171]().

**Binary to Image Association**
```mermaid
graph TD
    subgraph "Compilation Stage"
        CONTROLLER_BIN["dist/workflow-controller"]
        CLI_BIN["dist/argo"]
        EXEC_BIN["dist/argoexec"]
    end

    subgraph "Docker Production Images"
        WC_IMG["workflow-controller (Image)"]
        CLI_IMG["argocli (Image)"]
        EXEC_IMG["argoexec (Image)"]
    end

    CONTROLLER_BIN -- "COPY into" --> WC_IMG
    CLI_BIN -- "COPY into" --> CLI_IMG
    EXEC_BIN -- "COPY into" --> EXEC_IMG
```
Sources: [Dockerfile:93-194](), [Makefile:364-388]()

---

## Cross-Compilation and Architecture Support

The build system supports multiple architectures through `GOARCH` and `TARGET_PLATFORM` variables.

### Cross-Compilation Targets
Binaries can be built for specific OS/Architecture combinations using pattern rules [Makefile:321-322]():
- `dist/argo-linux-amd64`
- `dist/argo-darwin-arm64`
- `dist/argo-windows-amd64` [Dockerfile.windows:53-53]()

### Windows Support
A dedicated `Dockerfile.windows` is provided for building the `argoexec` binary for Windows containers, utilizing `powershell` and `chocolatey` to set up the build environment [Dockerfile.windows:13-25]().

Sources: [Makefile:303-310](), [Dockerfile.windows:1-61]()

---

## Nix-based Build Environment

The project provides a `devenv.nix` configuration to create a self-contained development environment with all required build tools [devenv.nix:1-40]().

**Key Features:**
- **Toolchain Pining:** Pins Go, Node.js, Yarn, and Protobuf versions in `dev/nix/conf.nix` [dev/nix/conf.nix:9-30]().
- **Smart Sync:** Automatically populates `.go/src` with dependency source code to support tools that expect a standard `GOPATH` layout [devenv.nix:85-122]().
- **In-cluster Dev:** Replaces host-process flows with a Tilt-based stack running in a local `k3d` cluster [devenv.nix:33-40]().

Sources: [devenv.nix:1-142](), [dev/nix/flake.nix:1-170](), [dev/nix/conf.nix:1-62]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/builder/Dockerfile](.devcontainer/builder/Dockerfile)
- [.devcontainer/builder/devcontainer-lock.json](.devcontainer/builder/devcontainer-lock.json)
- [.devcontainer/builder/devcontainer.json](.devcontainer/builder/devcontainer.json)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/pre-build.sh](.devcontainer/pre-build.sh)
- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/regression.yaml](.github/ISSUE_TEMPLATE/regression.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/update-gomod2nix.yml](.github/workflows/update-gomod2nix.yml)
- [.gitignore](.gitignore)
- [argo-proto.yaml](argo-proto.yaml)
- [community/README.md](community/README.md)
- [dev/nix/conf.nix](dev/nix/conf.nix)
- [dev/nix/flake.lock](dev/nix/flake.lock)
- [dev/nix/flake.nix](dev/nix/flake.nix)
- [dev/nix/gomod2nix.toml](dev/nix/gomod2nix.toml)
- [dev/nix/node-env.nix](dev/nix/node-env.nix)
- [devenv.lock](devenv.lock)
- [devenv.nix](devenv.nix)
- [devenv.yaml](devenv.yaml)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/running-locally.md](docs/running-locally.md)
- [hack/cherry-pick.sh](hack/cherry-pick.sh)
- [hack/embeddoc/go.mod](hack/embeddoc/go.mod)
- [hack/embeddoc/go.sum](hack/embeddoc/go.sum)
- [hack/embeddoc/main.go](hack/embeddoc/main.go)
- [hack/proto-export/main.go](hack/proto-export/main.go)
- [hack/release-notes.md](hack/release-notes.md)
- [pkg/client/informers/externalversions/workflow/v1alpha1/clusterworkflowtemplate.go](pkg/client/informers/externalversions/workflow/v1alpha1/clusterworkflowtemplate.go)
- [pkg/client/informers/externalversions/workflow/v1alpha1/cronworkflow.go](pkg/client/informers/externalversions/workflow/v1alpha1/cronworkflow.go)
- [pkg/client/informers/externalversions/workflow/v1alpha1/workflowartifactgctask.go](pkg/client/informers/externalversions/workflow/v1alpha1/workflowartifactgctask.go)
- [sdks/go/README.md](sdks/go/README.md)

</details>



This page describes how to set up and run Argo Workflows locally for development. The typical setup involves running a local Kubernetes cluster (K3S via k3d), building and running the `workflow-controller` and `argo-server` binaries locally, and optionally using a pre-configured development container or a Nix-based environment.

## Prerequisites

### Required Tools

Development requires Go, Docker, and a local Kubernetes cluster. The project pins specific versions for consistency across the development team.

| Tool | Purpose | Version / Reference |
|------|---------|---------|
| Go | Compiling Go binaries | 1.23.0+ (from [dev/nix/conf.nix:3]()) |
| Docker | Building executor images | Latest stable |
| k3d | Local K3S cluster | Latest (used in [docs/running-locally.md:39]()) |
| Tilt | Image builds & in-cluster runs | Latest (used in [docs/running-locally.md:40]()) |
| Yarn | UI dependency management | Classic (from [docs/running-locally.md:35]()) |
| protoc | Protocol Buffer compilation | Latest (from [docs/running-locally.md:37]()) |

### Host Configuration

Add these entries to `/etc/hosts` for service resolution to match the local development profiles and ensure components can reach backing services:
```text
127.0.0.1 dex
127.0.0.1 minio
127.0.0.1 postgres
127.0.0.1 mysql
127.0.0.1 azurite
```

**Sources:** [docs/running-locally.md:32-49](), [dev/nix/conf.nix:3]()

## Setup Options

### Option 1: Development Container

Prebuilt development container images are provided for `amd64` and `arm64` via `quay.io/argoproj/argo-workflows-devcontainer`. The container runs [k3d](https://k3d.io/) via docker-in-docker (DinD), providing a fully isolated cluster.

**Development Container: Environment and Port Mappings**
```mermaid
graph TB
    subgraph "Host Machine"
        VSCode["VS Code / DevContainer CLI"]
        Browser["Browser (localhost:8080)"]
    end

    subgraph "Dev Container [argo-workflows-devcontainer]"
        DIND["Docker-in-Docker"]
        K3D["K3D Cluster [k3s-default]"]
        Source["/home/vscode/go/src/github.com/argoproj/argo-workflows"]
        
        subgraph "Processes"
            WFC["workflow-controller"]
            AS["argo server"]
        end
    end
    
    VSCode --> Source
    DIND --> K3D
    K3D --> WFC
    K3D --> AS
    AS -.-> Browser
    
    subgraph "Forwarded Ports [devcontainer.json]"
        P2746["2746: Argo Server"]
        P8080["8080: Web UI"]
        P9000["9000: MinIO"]
        P5432["5432: Postgres"]
        P10350["10350: Tilt UI"]
    end
```

The container initializes via `.devcontainer/pre-build.sh`, which performs the following:
1. Fixes permissions for the Go path [ .devcontainer/pre-build.sh:5-7 ]().
2. Creates the k3d cluster using `make k3d-up` [ .devcontainer/pre-build.sh:11 ]().
3. Patches CoreDNS to allow workflows to reach `host.docker.internal` for connecting to host-side databases or APIs [ .devcontainer/pre-build.sh:16-17 ]().

**Sources:** [.devcontainer/devcontainer.json:1-58](), [.devcontainer/pre-build.sh:1-17](), [docs/running-locally.md:14-29]()

### Option 2: Nix-based Environment (Flakes)

The project uses Nix Flakes and `devenv` for a reproducible development shell. This manages specific tool versions, including specialized Go tools like `controller-gen` and `buf`.

**Nix Environment Tooling Versions**
| Tool | Version | File Reference |
|------|---------|----------------|
| controller-tools | 0.18.0 | [dev/nix/flake.nix:34]() |
| buf | 1.65.0 | [dev/nix/flake.nix:42]() |
| go-swagger | 0.33.1 | [dev/nix/flake.nix:39]() |
| nodejs | 22 | [dev/nix/flake.nix:79]() |

The Nix configuration in `dev/nix/flake.nix` provides a `buildGoApplication` logic that filters source files to prevent unnecessary rebuilds when documentation or examples change [dev/nix/flake.nix:53-73]().

**Sources:** [dev/nix/flake.nix:1-170](), [dev/nix/conf.nix:1-20]()

## Running Locally

### Component Execution via Tilt

The standard development workflow uses [Tilt](https://tilt.dev/) to orchestrate building and running components. Tilt handles the "inner loop" by watching source files and performing incremental updates.

```bash
make start
```

This command performs the following:
1. **Cluster Verification**: Runs `make k3d-up` to ensure a local cluster is running [docs/running-locally.md:76]().
2. **Binary Compilation**: Compiles the controller, server, and executor on the host.
3. **In-Cluster Deployment**: Builds small images and imports them into k3d, recreating pods in ~10 seconds [docs/running-locally.md:94-96]().
4. **UI Hot-Reload**: Runs `yarn start` for the React UI on `http://localhost:8080` [docs/running-locally.md:79]().

**Local Development: Code to Entity Mapping**
```mermaid
graph LR
    subgraph "Host Runtime"
        TILT["Tilt Engine"]
        YARN["yarn start (UI)"]
    end

    subgraph "Code Entry Points"
        WFC_MAIN["cmd/workflow-controller/main.go"]
        AS_MAIN["cmd/argo/main.go"]
        UI_SRC["ui/src/index.tsx"]
    end

    subgraph "K3D Cluster (Namespace: argo)"
        K8S_API["kube-apiserver"]
        WFC_POD["workflow-controller pod"]
        AS_POD["argo-server pod"]
    end

    WFC_MAIN -- watched by --> TILT
    AS_MAIN -- watched by --> TILT
    TILT -- deploys --> WFC_POD
    TILT -- deploys --> AS_POD
    UI_SRC -- hot-reload --> YARN
    WFC_POD -- watches --> K8S_API
    AS_POD -- serves --> K8S_API
```

**Sources:** [docs/running-locally.md:68-98](), [Makefile:1-100]()

### Development Profiles

Profiles determine which backing services are deployed alongside the core controller. These are passed to Tilt via the `PROFILE` variable [docs/running-locally.md:104]().

| Profile | Purpose | Services |
|---------|---------|----------|
| `minimal` (default) | Basic workflow execution | MinIO |
| `mysql` | Persistence testing | MinIO, MySQL |
| `postgres` | Persistence testing | MinIO, PostgreSQL |
| `sso` | Authentication testing | MinIO, Dex |

**Sources:** [docs/running-locally.md:102-117]()

## Database Management

For profiles using databases, the project provides `make` targets to manage state and access.

*   **Access**: `make postgres-cli` or `make mysql-cli` [docs/running-locally.md:114-115]().
*   **Backups**: `make postgres-dump` creates a SQL dump in the `db-dumps/` directory [docs/running-locally.md:117-120]().
*   **Restoration**: Piping a dump into the CLI: `make postgres-cli < db-dumps/dump.sql` [docs/running-locally.md:123-124]().

**Sources:** [docs/running-locally.md:117-125](), [.gitignore:47]()

## Contribution Workflow

When preparing a contribution, developers are expected to follow the pull request checklist:
1. **Pre-commit Hooks**: Run `make pre-commit -B` to execute linting and formatting [ .github/pull_request_template.md:5 ]().
2. **Conventional Commits**: Ensure commit messages follow the Conventional Commits specification [ .github/pull_request_template.md:6-7 ]().
3. **Feature Metadata**: For new features, run `make feature-new` to generate a feature description file [ .github/pull_request_template.md:9 ]().

**Sources:** [docs/CONTRIBUTING.md:45-70](), [.github/pull_request_template.md:1-37]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/changelog.yaml](.github/workflows/changelog.yaml)
- [.github/workflows/cherry-pick-single.yml](.github/workflows/cherry-pick-single.yml)
- [.github/workflows/ci-build.yaml](.github/workflows/ci-build.yaml)
- [.github/workflows/dependabot-reviewer.yml](.github/workflows/dependabot-reviewer.yml)
- [.github/workflows/devcontainer.yaml](.github/workflows/devcontainer.yaml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/pr-feature.yaml](.github/workflows/pr-feature.yaml)
- [.github/workflows/pr-readiness-test.yaml](.github/workflows/pr-readiness-test.yaml)
- [.github/workflows/pr-readiness.yaml](.github/workflows/pr-readiness.yaml)
- [.github/workflows/pr.yaml](.github/workflows/pr.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/retest.yaml](.github/workflows/retest.yaml)
- [.github/workflows/sdks.yaml](.github/workflows/sdks.yaml)
- [.github/workflows/snyk.yml](.github/workflows/snyk.yml)
- [.github/workflows/stale.yaml](.github/workflows/stale.yaml)
- [.mockery.yaml](.mockery.yaml)
- [pkg/apiclient/workflow/mocks/WorkflowServiceClient.go](pkg/apiclient/workflow/mocks/WorkflowServiceClient.go)
- [pkg/apiclient/workflowtemplate/mocks/WorkflowTemplateServiceClient.go](pkg/apiclient/workflowtemplate/mocks/WorkflowTemplateServiceClient.go)
- [server/auth/mocks/Gatekeeper.go](server/auth/mocks/Gatekeeper.go)
- [server/auth/sso/mocks/Interface.go](server/auth/sso/mocks/Interface.go)
- [test/e2e/argo_server_test.go](test/e2e/argo_server_test.go)
- [test/e2e/cli_test.go](test/e2e/cli_test.go)
- [test/e2e/fixtures/e2e_suite.go](test/e2e/fixtures/e2e_suite.go)
- [test/e2e/fixtures/given.go](test/e2e/fixtures/given.go)
- [test/e2e/fixtures/then.go](test/e2e/fixtures/then.go)
- [test/e2e/fixtures/when.go](test/e2e/fixtures/when.go)
- [test/e2e/functional_test.go](test/e2e/functional_test.go)
- [workflow/artifactrepositories/mocks/Interface.go](workflow/artifactrepositories/mocks/Interface.go)
- [workflow/executor/mocks/ContainerRuntimeExecutor.go](workflow/executor/mocks/ContainerRuntimeExecutor.go)
- [workflow/sync/mocks/Throttler.go](workflow/sync/mocks/Throttler.go)
- [workflow/util/util.go](workflow/util/util.go)
- [workflow/util/util_test.go](workflow/util/util_test.go)

</details>



This document explains the testing framework for Argo Workflows, covering the end-to-end (E2E) test framework, unit testing patterns, test fixtures, and CI automation.

## Purpose and Scope

Argo Workflows employs a multi-layered testing strategy to ensure stability across diverse Kubernetes environments:
1.  **Unit Tests**: Validate individual functions and components (e.g., `workflow/util/util_test.go`).
2.  **E2E Tests**: Validate full system behavior using a real Kubernetes cluster, testing the interaction between the controller, server, and executor.
3.  **CI Test Matrix**: Ensures compatibility across multiple Kubernetes versions and platforms (Linux/Windows) via GitHub Actions [.github/workflows/ci-build.yaml:125-180]().

## E2E Test Framework (Given/When/Then)

The E2E framework uses a BDD-style fluent API provided by `fixtures.E2ESuite` [test/e2e/fixtures/e2e_suite.go:67-82](). It abstracts Kubernetes API interactions into a "Natural Language" space.

### Test Architecture

```mermaid
graph TD
    subgraph "Natural Language Space (Test Definition)"
        G["Given()"] -->|"Setup State"| W["When()"]
        W -->|"Action/Trigger"| T["Then()"]
    end

    subgraph "Code Entity Space (Implementation)"
        G -.-> G_Impl["test/e2e/fixtures/given.go"]
        W -.-> W_Impl["test/e2e/fixtures/when.go"]
        T -.-> T_Impl["test/e2e/fixtures/then.go"]
        
        W_Impl -->|"Submit"| WFC["v1alpha1.WorkflowInterface"]
        W_Impl -->|"Wait"| Watch["Watch API / Poll"]
        T_Impl -->|"Verify"| Assert["testify/assert"]
    end

    subgraph "Infrastructure"
        WFC --> K8s["Kubernetes API Server"]
        K8s --> Controller["Workflow Controller"]
    end
```
**Sources:** [test/e2e/fixtures/e2e_suite.go:84-104](), [test/e2e/fixtures/when.go:32-50]()

### Key Components

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `E2ESuite` | Base suite providing K8s clients and setup/teardown logic. | [test/e2e/fixtures/e2e_suite.go:67-82]() |
| `Given` | Prepares test data (Workflows, Templates, EventBindings). | `test/e2e/fixtures/given.go` |
| `When` | Executes actions like `SubmitWorkflow` or `CreateCronWorkflow`. | [test/e2e/fixtures/when.go:52-67](), [test/e2e/fixtures/when.go:190-207]() |
| `Then` | Performs assertions on phases (e.g., `ToBeSucceeded`). | `test/e2e/fixtures/then.go` |

### Data Flow: Workflow Submission to Verification

```mermaid
sequenceDiagram
    participant Test as "functional_test.go"
    participant When as "fixtures.When"
    participant Client as "v1alpha1.WorkflowInterface"
    participant K8s as "K8s API"

    Test->>When: SubmitWorkflow()
    When->>When: label(workflow)
    When->>Client: Create(ctx, workflow)
    Client->>K8s: POST /apis/argoproj.io/v1alpha1/...
    K8s-->>When: Return Workflow Object
    Test->>When: WaitForWorkflow(ToBeSucceeded)
    loop Polling
        When->>Client: Get(workflowName)
        Client-->>When: Workflow Status
    end
    When-->>Test: Done
```
**Sources:** [test/e2e/fixtures/when.go:52-67](), [test/e2e/fixtures/when.go:211-231]()

## Unit Testing Patterns

Unit tests in Argo Workflows typically use the `testify/assert` and `testify/require` libraries.

### Controller & Utility Testing
Utilities in `workflow/util` are tested using fake clientsets to simulate Kubernetes interactions without a real cluster.
*   **Mocking**: Uses `argofake.NewClientset()` to mock the Workflow API [workflow/util/util_test.go:27](), [workflow/util/util_test.go:52]().
*   **Dry Run**: Tests verify that `SubmitWorkflow` with `DryRun: true` does not persist objects but validates the spec [workflow/util/util_test.go:34-58]().
*   **Resubmit Logic**: `TestResubmitWorkflowWithOnExit` ensures status cleanup during formulation [workflow/util/util_test.go:61-86]().

### Argo Server Testing
The API layer is tested via `ArgoServerSuite` using `httpexpect` to validate REST/gRPC-gateway endpoints [test/e2e/argo_server_test.go:36-40]().
*   **Probes**: Validates readiness probes for both HTTP/1.1 and HTTP/2.0 [test/e2e/argo_server_test.go:88-107]().
*   **Authentication**: Tests include Bearer Token extraction and RBAC integration [test/e2e/argo_server_test.go:42-47](), [test/e2e/argo_server_test.go:59-65]().
*   **Metrics**: Verifies Prometheus metrics like `grpc_server_handling_seconds_bucket` [test/e2e/argo_server_test.go:148-169]().

## Test Fixtures and Environment

### Configuration
The framework uses environment variables to control behavior:
*   `E2E_WAIT_TIMEOUT`: Default timeout for wait conditions (Default: 60s + bias) [test/e2e/fixtures/e2e_suite.go:50]().
*   `E2E_INITLESS`: Toggles between `wait` and `supervisor` auxiliary container names [test/e2e/fixtures/e2e_suite.go:60-65]().
*   `KUBECONFIG`: Path to the cluster configuration, essential for `CLISuite` in `KUBE` mode [test/e2e/cli_test.go:53](), [test/e2e/cli_test.go:81]().

### Cleanup Logic
`E2ESuite.DeleteResources()` ensures a clean state by deleting Workflows, CronWorkflows, and Pods before each test [test/e2e/fixtures/e2e_suite.go:116-123](). It explicitly removes finalizers to prevent hung deletions during CI [test/e2e/fixtures/e2e_suite.go:169-176]().

## CI Test Matrix and Automation

Argo Workflows uses GitHub Actions to run tests across a matrix of environments, including Linux and Windows.

### CI Workflow Jobs
The `ci-build.yaml` defines several critical testing jobs:
1.  **Unit Tests**: Runs `make test` with Go 1.26 on Ubuntu [.github/workflows/ci-build.yaml:125-137]().
2.  **Windows Unit Tests**: Targets `workflow/controller` and `server` on `windows-2022` [.github/workflows/ci-build.yaml:155-168]().
3.  **E2E Tests**: Triggered based on modified files, covering `codegen`, `ui`, and `e2e-tests` [.github/workflows/ci-build.yaml:21-29]().

### Build Tags
Tests are filtered using Go build tags to manage execution time and environment requirements:
*   `api`: Argo Server and event binding tests [test/e2e/argo_server_test.go:1]().
*   `cli`: CLI specific tests including `argo completion` and `argo version` [test/e2e/cli_test.go:1]().
*   `corefunctional`: Core workflow execution logic like `TestArchiveStrategies` and `TestWorkflowTTL` [test/e2e/functional_test.go:1]().

### Multi-Architecture Releases
The release process ensures images are tested and built for both `linux/amd64` and `linux/arm64` [.github/workflows/release.yaml:45-48](), with Windows support for `argoexec` [.github/workflows/release.yaml:145]().

**Sources:** [.github/workflows/ci-build.yaml:21-67](), [.github/workflows/ci-build.yaml:125-168](), [.github/workflows/release.yaml:45-48](), [test/e2e/fixtures/e2e_suite.go:42-65](), [test/e2e/cli_test.go:71-87]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Dockerfile.windows](Dockerfile.windows)
- [Makefile](Makefile)
- [api/jsonschema/schema.json](api/jsonschema/schema.json)
- [api/openapi-spec/swagger.json](api/openapi-spec/swagger.json)
- [docs/executor_swagger.md](docs/executor_swagger.md)
- [docs/fields.md](docs/fields.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [gomod2nix.toml](gomod2nix.toml)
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
- [pkg/plugins/executor/swagger.yml](pkg/plugins/executor/swagger.yml)
- [server/auth/webhook/bitbucket.go](server/auth/webhook/bitbucket.go)
- [server/auth/webhook/bitbucketserver.go](server/auth/webhook/bitbucketserver.go)
- [server/auth/webhook/gitlab.go](server/auth/webhook/gitlab.go)

</details>



This document describes the code generation pipeline in Argo Workflows, which automatically generates Kubernetes CRDs, API bindings, client SDKs, protobuf definitions, and various other code artifacts from Go type definitions.

For information about the build system and compilation, see [Building from Source](#5.1). For testing generated code, see [Testing Framework](#5.3).

## Overview

Argo Workflows uses extensive code generation to maintain consistency between Go type definitions, Kubernetes CRDs, gRPC/REST APIs, and client SDKs. The primary source of truth is the Go type definitions in `pkg/apis/workflow/v1alpha1/workflow_types.go`, which drive the generation of:

- **DeepCopy methods** for Kubernetes object copying.
- **OpenAPI schemas** for CRD validation and JSON schema exports.
- **Protobuf definitions** for efficient serialization and gRPC service definitions.
- **gRPC/REST API code** for the Argo Server via gRPC-gateway.
- **Swagger specifications** for API documentation and SDK generation.
- **Kubernetes CRD manifests** for cluster installation (Full and Minimal variants).
- **Client SDKs** (Java SDK is generated; Go types serve as the native client).
- **Mock implementations** for unit testing.
- **Documentation** including field references and CLI help.

All code generation is orchestrated via the `make codegen` target in the `Makefile`.

**Sources:** [Makefile:353-359](), [pkg/apis/workflow/v1alpha1/workflow_types.go:1-50](), [go.mod:33-40]()

## Code Generation Pipeline

The pipeline follows a specific order of operations where Go types are first converted to intermediary formats (Protobuf, OpenAPI) which then feed into secondary generators for SDKs and manifests.

### Code Generation Data Flow
"Pipeline Flow: Source to Artifacts"
```mermaid
graph TB
    subgraph "Source Definitions"
        Types["pkg/apis/workflow/v1alpha1/workflow_types.go<br/>Go Type Definitions"]
        Proto["API Protobuf<br/>Service Definitions"]
        Comments["Code Comments<br/>& Annotations"]
    end
    
    subgraph "Generation Tools"
        ControllerGen["controller-gen<br/>CRD Generation"]
        DeepCopyGen["deepcopy-gen<br/>DeepCopy Methods"]
        OpenAPIGen["openapi-gen<br/>OpenAPI Schemas"]
        GoToProtobuf["go-to-protobuf<br/>Proto Files"]
        Protoc["protoc<br/>with plugins"]
        Mockery["mockery<br/>Mock Generation"]
        DocGen["Custom Scripts<br/>Documentation"]
    end
    
    subgraph "Generated Artifacts"
        DeepCopy["zz_generated.deepcopy.go"]
        OpenAPI["openapi_generated.go"]
        ProtoDef["generated.proto"]
        ProtoGo["generated.pb.go"]
        GatewayGo["*.pb.gw.go"]
        SwaggerJSON["*.swagger.json"]
        CRDs["CRD YAML Manifests"]
        Mocks["Mock Implementations"]
        Docs["Generated Documentation"]
        JavaSDK["Java SDK"]
    end
    
    Types --> DeepCopyGen
    Types --> OpenAPIGen
    Types --> GoToProtobuf
    Types --> ControllerGen
    
    Proto --> Protoc
    
    DeepCopyGen --> DeepCopy
    OpenAPIGen --> OpenAPI
    GoToProtobuf --> ProtoDef
    
    ProtoDef --> Protoc
    Protoc --> ProtoGo
    Protoc --> GatewayGo
    Protoc --> SwaggerJSON
    
    OpenAPI --> CRDs
    ControllerGen --> CRDs
    
    Types --> Mockery
    Mockery --> Mocks
    
    Comments --> DocGen
    DocGen --> Docs
    
    SwaggerJSON --> JavaSDK
    ProtoDef --> JavaSDK
```

**Sources:** [Makefile:353-386](), [Makefile:468-484](), [pkg/apis/workflow/v1alpha1/openapi_generated.go:1-15]()

## DeepCopy Generation

Kubernetes requires all API types to implement `DeepCopy()` methods for safe object copying within the controller's cache and reconciliation loops. These are automatically generated in `pkg/apis/workflow/v1alpha1/zz_generated.deepcopy.go` using the `deepcopy-gen` tool.

The generated code implements:
- `DeepCopyInto(out *T)`: Copies the receiver into the provided object.
- `DeepCopy()`: Creates a new instance and calls `DeepCopyInto`.
- `DeepCopyObject()`: Implements the `runtime.Object` interface for top-level resources like `Workflow` and `CronWorkflow`.

**Example Implementation:**
[pkg/apis/workflow/v1alpha1/zz_generated.deepcopy.go:126-144]() shows the `DeepCopyInto` implementation for the `Artifact` struct, handling pointer types like `Mode` and `ArchiveStrategy`.

**Sources:** [pkg/apis/workflow/v1alpha1/zz_generated.deepcopy.go:1-20](), [pkg/apis/workflow/v1alpha1/workflow_types.go:181-182]()

## OpenAPI Schema Generation

OpenAPI schemas define the structure and validation rules for Kubernetes CRDs. The `pkg/apis/workflow/v1alpha1/openapi_generated.go` file is generated using the `openapi-gen` tool.

The generated definitions in `GetOpenAPIDefinitions` map Go types to their OpenAPI representations, incorporating validation rules from `+kubebuilder:validation` tags.

**Example Validation Mapping:**
[pkg/apis/workflow/v1alpha1/workflow_types.go:135-136]() defines the `PodGCStrategy` enum, which is then reflected in the OpenAPI definitions generated in `openapi_generated.go`.

**Sources:** [pkg/apis/workflow/v1alpha1/openapi_generated.go:1-16](), [pkg/apis/workflow/v1alpha1/workflow_types.go:135-157]()

## Protobuf and gRPC Generation

Argo Workflows uses a multi-stage Protobuf pipeline to support both gRPC and REST (via gRPC-gateway) APIs.

### Stage 1: Go to Protobuf
The `go-to-protobuf` tool analyzes Go types and generates `pkg/apis/workflow/v1alpha1/generated.proto`. This ensures that the Protobuf messages match the Kubernetes-style Go structs.

**Sources:** [pkg/apis/workflow/v1alpha1/generated.proto:1-20](), [Makefile:151-155]()

### Stage 2: Protoc Compilation
The `protoc` compiler, using `gogoprotobuf` plugins, generates the Go serialization code (`generated.pb.go`).

"Natural Language to Protobuf Code Entity Space"
```mermaid
graph LR
    subgraph "Go Code (Source)"
        WFStruct["type Workflow struct"]
        WFSpec["type WorkflowSpec struct"]
    end

    subgraph "Protobuf (Intermediary)"
        WFProto["message Workflow"]
        WFSpecProto["message WorkflowSpec"]
    end

    subgraph "Generated Go (Entity)"
        WFReset["func (m *Workflow) Reset()"]
        WFMarshal["func (m *Workflow) Marshal()"]
        WFUnmarshal["func (m *Workflow) Unmarshal()"]
    end

    WFStruct -->|go-to-protobuf| WFProto
    WFSpec -->|go-to-protobuf| WFSpecProto
    
    WFProto -->|protoc-gen-gogofast| WFReset
    WFProto -->|protoc-gen-gogofast| WFMarshal
    WFProto -->|protoc-gen-gogofast| WFUnmarshal
```

**Sources:** [pkg/apis/workflow/v1alpha1/generated.proto:182-187](), [Makefile:151-155]()

## CRD Manifest Generation

Kubernetes CRD manifests are generated using `controller-gen`. Argo Workflows generates two versions of CRDs:
1.  **Full**: Contains complete descriptions for every field, useful for documentation and IDE integration.
2.  **Minimal**: Strips descriptions to reduce the size of the CRD, preventing issues with the Kubernetes 1MB object size limit.

**Generated Resources:**
- `Workflow`: [pkg/apis/workflow/v1alpha1/workflow_types.go:182-187]()
- `CronWorkflow`: [pkg/apis/workflow/v1alpha1/workflow_types.go:55-58]() (Status definition)

**Sources:** [Makefile:394-397](), [pkg/apis/workflow/v1alpha1/workflow_types.go:175-187]()

## SDK and Specification Generation

### Swagger (OpenAPI 2.0)
The unified Swagger specification is maintained in `api/openapi-spec/swagger.json`. This file is generated by merging individual service swagger files produced by `protoc-gen-swagger`.

**Sources:** [api/openapi-spec/swagger.json:1-20](), [Makefile:155-156]()

### JSON Schema
A JSON schema version of the API is maintained in `api/jsonschema/schema.json`, providing a language-agnostic way to validate workflow manifests.

**Sources:** [api/jsonschema/schema.json:1-10]()

### Java SDK
The Java SDK is generated from the Swagger specification. This process is triggered by `make codegen`. It uses the OpenAPI Generator to create Java models and API clients that mirror the Go structures.

**Sources:** [Makefile:359](), [go.mod:117-127]()

## Documentation Generation

The `docs/fields.md` file is a comprehensive field reference for all Argo CRDs. It is generated by a script that parses the Go types and comments in `pkg/apis/workflow/v1alpha1/workflow_types.go` and associates them with examples from the `examples/` directory.

"Code Comments to Documentation Space"
```mermaid
graph TD
    subgraph "Go Code Space"
        DocComment["// ArtifactGC describes..."]
        StructField["ArtifactGC ArtifactGC `json:'artifactGC'...`"]
    end

    subgraph "Generator Script"
        Parser["hack/docs/gen-field-docs.sh"]
    end

    subgraph "Markdown Space"
        MDHeading["### ArtifactGC"]
        MDDesc["ArtifactGC describes how to delete artifacts..."]
    end

    DocComment --> Parser
    StructField --> Parser
    Parser --> MDHeading
    Parser --> MDDesc
```

**Sources:** [docs/fields.md:1-20](), [pkg/apis/workflow/v1alpha1/workflow_types.go:107-118]()

## Verification and CI

The CI pipeline enforces that all generated code is committed and up-to-date. The build system verifies this by running generation and checking for git diffs.

1.  **Job Setup**: The `Dockerfile` includes stages like `argoexec-build` and `workflow-controller-build` that invoke the `Makefile` targets.
2.  **Execution**: Runs `make dist/argo` and other distribution targets.
3.  **Verification**: If any files change after running generation during a build, the process ensures the binary reflects the latest schema.

**Sources:** [Dockerfile:68-89](), [Makefile:353-359]()

---

# Page: UI Development

# UI Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/workflow-inputs.md](docs/workflow-inputs.md)
- [ui/__mocks__/react-markdown.js](ui/__mocks__/react-markdown.js)
- [ui/__mocks__/remark-breaks.js](ui/__mocks__/remark-breaks.js)
- [ui/__mocks__/remark-gfm.js](ui/__mocks__/remark-gfm.js)
- [ui/jest.config.js](ui/jest.config.js)
- [ui/package.json](ui/package.json)
- [ui/src/app-router.tsx](ui/src/app-router.tsx)
- [ui/src/assets/images/argo.png](ui/src/assets/images/argo.png)
- [ui/src/assets/images/argo_o.svg](ui/src/assets/images/argo_o.svg)
- [ui/src/assets/images/argologo.svg](ui/src/assets/images/argologo.svg)
- [ui/src/assets/images/stars.gif](ui/src/assets/images/stars.gif)
- [ui/src/cron-workflows/cron-workflow-details.tsx](ui/src/cron-workflows/cron-workflow-details.tsx)
- [ui/src/cron-workflows/cron-workflow-list.tsx](ui/src/cron-workflows/cron-workflow-list.tsx)
- [ui/src/event-sources/event-source-details.tsx](ui/src/event-sources/event-source-details.tsx)
- [ui/src/index.html](ui/src/index.html)
- [ui/src/login/login.scss](ui/src/login/login.scss)
- [ui/src/login/login.test.tsx](ui/src/login/login.test.tsx)
- [ui/src/login/login.tsx](ui/src/login/login.tsx)
- [ui/src/plugins/plugin-list.tsx](ui/src/plugins/plugin-list.tsx)
- [ui/src/reports/reports.tsx](ui/src/reports/reports.tsx)
- [ui/src/sensors/sensor-details.tsx](ui/src/sensors/sensor-details.tsx)
- [ui/src/shared/components/clipboard-text.tsx](ui/src/shared/components/clipboard-text.tsx)
- [ui/src/shared/components/parameters-input.tsx](ui/src/shared/components/parameters-input.tsx)
- [ui/src/shared/components/timestamp.tsx](ui/src/shared/components/timestamp.tsx)
- [ui/src/shared/components/tooltip.test.tsx](ui/src/shared/components/tooltip.test.tsx)
- [ui/src/shared/components/tooltip.tsx](ui/src/shared/components/tooltip.tsx)
- [ui/src/shared/cookie.ts](ui/src/shared/cookie.ts)
- [ui/src/workflow-templates/workflow-template-list.tsx](ui/src/workflow-templates/workflow-template-list.tsx)
- [ui/src/workflows/components/workflow-node-info/workflow-node-info.tsx](ui/src/workflows/components/workflow-node-info/workflow-node-info.tsx)
- [ui/src/workflows/components/workflows-list/workflows-list.tsx](ui/src/workflows/components/workflows-list/workflows-list.tsx)
- [ui/webpack.config.js](ui/webpack.config.js)
- [ui/yarn.lock](ui/yarn.lock)

</details>



This document covers the technical architecture and development practices for the Argo Workflows web UI, a React and TypeScript application that provides a user interface for workflow management. For general UI usage information, see [Web UI](#3.3). For API integration, see [API Reference](#3.9).

## Technology Stack

The Argo Workflows UI is built on modern web technologies with a focus on type safety and developer experience.

### Core Framework

The UI is built using **React 18.3.1** with **TypeScript 4.6.4** for type-safe component development. The application uses functional components with hooks as the primary development pattern.

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 18.3.1 | UI component library |
| TypeScript | 4.6.4 | Type-safe development |
| React Router | 4.3.1 | Client-side routing |
| RxJS | 7.8.1 | Reactive state management |
| superagent | 10.2.3 | HTTP client for API calls |

Sources: [ui/package.json:21-48]()

### Key Dependencies

The UI integrates several specialized libraries for workflow visualization and editing:

- **monaco-editor** (0.45.0): Provides the VS Code editor experience for editing workflow manifests. [ui/package.json:32]()
- **dagre** (0.8.5): Graph layout algorithm for rendering workflow DAGs. [ui/package.json:28]()
- **Chart.js** (2.9.4): Visualization of workflow metrics and statistics. [ui/package.json:23]()
- **argo-ui**: Shared UI components from the Argo project ecosystem. [ui/package.json:22]()
- **xterm** (4.19.0): Terminal emulator for log streaming. [ui/package.json:46]()

Sources: [ui/package.json:22-48]()

## Build System

The UI uses Webpack 5 as its build system with specialized loaders for different asset types.

```mermaid
graph TB
    subgraph "Source Files"
        TS["TypeScript Files<br/>src/**/*.tsx, *.ts"]
        SCSS["SCSS Stylesheets<br/>src/**/*.scss"]
        Assets["Assets<br/>fonts, images"]
    end
    
    subgraph "Webpack Processing"
        ESBuild["esbuild-loader<br/>Fast TypeScript compilation"]
        SassLoader["sass-loader<br/>SCSS compilation"]
        MonacoPlugin["monaco-editor-webpack-plugin<br/>Editor assets"]
        CopyPlugin["copy-webpack-plugin<br/>Static assets"]
    end
    
    subgraph "Output"
        Bundle["dist/app/<br/>JavaScript bundles"]
        CSS["dist/app/<br/>CSS files"]
        StaticAssets["dist/app/<br/>Static resources"]
    end
    
    TS --> ESBuild
    SCSS --> SassLoader
    Assets --> CopyPlugin
    
    ESBuild --> Bundle
    SassLoader --> CSS
    MonacoPlugin --> StaticAssets
    CopyPlugin --> StaticAssets
```

Sources: [ui/webpack.config.js:19-67](), [ui/webpack.config.js:76-111]()

### Build Commands

The build process is managed through npm scripts defined in `package.json`:

| Command | Purpose | Environment |
|---------|---------|-------------|
| `yarn build` | Production build with minification | `NODE_ENV=production` |
| `yarn start` | Development server with hot reload | Development |
| `yarn lint` | ESLint + TypeScript type checking | Any |
| `yarn test` | Run Jest test suite | Test |
| `yarn e2e` | Run Playwright E2E tests | Test |

The production build process:
1. Cleans the `dist` directory. [ui/package.json:9]()
2. Compiles TypeScript with `esbuild-loader` for performance. [ui/webpack.config.js:41-43]()
3. Processes SCSS to CSS using `sass-loader`, `raw-loader`, and `style-loader`. [ui/webpack.config.js:51-53]()
4. Bundles Monaco Editor assets separately via `MonacoWebpackPlugin`. [ui/webpack.config.js:109]()
5. Minifies and optimizes output via Webpack's production mode. [ui/webpack.config.js:20]()

Sources: [ui/package.json:8-17](), [ui/webpack.config.js:19-111]()

### Webpack Configuration

The build uses several specialized Webpack plugins:

- **esbuild-loader**: Replaces `babel-loader` for faster TypeScript compilation. [ui/webpack.config.js:42]()
- **MonacoWebpackPlugin**: Handles Monaco Editor's web workers and language features (JSON and YAML). [ui/webpack.config.js:109]()
- **HtmlWebpackPlugin**: Generates `index.html` with proper asset injection and base href support. [ui/webpack.config.js:76-80]()
- **CopyWebpackPlugin**: Copies static assets, fonts, and OpenAPI/JSON schemas to the output directory. [ui/webpack.config.js:81-108]()

Sources: [ui/webpack.config.js:3-111]()

## Development Workflow

### Local Development Server

The development server runs on `webpack-dev-server` with hot module replacement and proxying:

```bash
yarn start
```

This starts a server that proxies API requests to `localhost:2746` (Argo Server) while handling client-side routing via `historyApiFallback`. [ui/webpack.config.js:113-142]()

Sources: [ui/package.json:10](), [ui/webpack.config.js:113-142]()

### Code Quality Tools

The project enforces code quality through multiple tools:

- **ESLint**: Configured with `@typescript-eslint/eslint-plugin`, `eslint-plugin-react`, and `eslint-plugin-prettier`. [ui/package.json:74-82]()
- **TypeScript Checking**: The lint script runs `tsc --noEmit` to perform type checking without emitting output files. [ui/package.json:11]()
- **Prettier**: Integrated with `@ianvs/prettier-plugin-sort-imports` to automatically organize imports. [ui/package.json:53](), [ui/package.json:86]()

Sources: [ui/package.json:11](), [ui/package.json:53](), [ui/package.json:74-82](), [ui/package.json:86]()

## Testing Framework

The UI uses Jest as its test runner for unit/component tests and Playwright for end-to-end testing.

### Jest Configuration

The `jest.config.js` file sets up the testing environment using `jsdom` and `ts-jest`.

```mermaid
graph LR
    subgraph "Test Setup"
        Config["jest.config.js<br/>preset: ts-jest"]
        Setup["setupTests.ts<br/>@testing-library/jest-dom"]
    end
    
    subgraph "Test Execution"
        TSJest["ts-jest<br/>TypeScript transformation"]
        JSDOM["jsdom<br/>DOM simulation"]
    end
    
    subgraph "Test Files"
        Tests["src/**/*.test.tsx<br/>Component tests"]
        Mocks["__mocks__/<br/>Module mocks"]
    end
    
    Config --> TSJest
    Setup --> JSDOM
    TSJest --> Tests
    JSDOM --> Tests
    Mocks --> Tests
```

Sources: [ui/jest.config.js:1-18](), [ui/package.json:84]()

### Component Testing

Component tests verify behavior by interacting with the DOM. The `Tooltip` component tests, for example, mock `react-markdown` and `argo-ui` to verify that markdown content is rendered correctly and links are handled via `openLinkWithKey`. [ui/src/shared/components/tooltip.test.tsx:49-62]()

Sources: [ui/src/shared/components/tooltip.test.tsx:1-117]()

## Component Architecture

The UI is organized into functional areas, each managing its own state and API interactions.

### Navigation and Routing

The `AppRouter` component defines the main layout and sidebar navigation, including routes for Workflows, Templates, Cron Workflows, and Event-related resources. [ui/src/app-router.tsx:97-156]()

Sources: [ui/src/app-router.tsx:50-160]()

### Workflow Management

The `WorkflowsList` component is the primary entry point for viewing and managing workflows. It handles filtering, pagination, and batch actions. [ui/src/workflows/components/workflows-list/workflows-list.tsx:60-110]()

```mermaid
graph TD
    subgraph "WorkflowsList Component Space"
        WL["WorkflowsList<br/>(workflows-list.tsx)"]
        WF["WorkflowFilters<br/>(workflow-filters.tsx)"]
        WT["WorkflowsToolbar<br/>(workflows-toolbar.tsx)"]
        WC["WorkflowCreator<br/>(workflow-creator.tsx)"]
    end

    subgraph "State & Data Flow"
        NS["namespace state"]
        PH["phases state"]
        LB["labels state"]
        WFS["workflows data"]
    end

    subgraph "API Services"
        WS["services.workflow.list"]
    end

    WL --> WF
    WL --> WT
    WL --> WC
    WF --> NS
    WF --> PH
    WF --> LB
    NS & PH & LB --> WS
    WS --> WFS
    WFS --> WL
```

Sources: [ui/src/workflows/components/workflows-list/workflows-list.tsx:60-150]()

### Node Details and Information

The `WorkflowNodeInfo` component provides detailed status for individual workflow nodes, including duration, phase, memoization status, and resource usage. [ui/src/workflows/components/workflow-node-info/workflow-node-info.tsx:100-176]()

Sources: [ui/src/workflows/components/workflow-node-info/workflow-node-info.tsx:58-176]()

### Monaco Editor Integration

The UI integrates `monaco-editor` for editing workflow manifests. It uses `react-monaco-editor` as a React wrapper. [ui/package.json:39]()

```mermaid
graph TB
    subgraph "Editor Components"
        RE["react-monaco-editor"]
        ME["monaco-editor"]
    end
    
    subgraph "Argo UI Integration"
        WC["WorkflowCreator"]
        CWC["CronWorkflowCreator"]
        WTC["WorkflowTemplateCreator"]
    end
    
    RE --> ME
    WC --> RE
    CWC --> RE
    WTC --> RE
```

Sources: [ui/package.json:32](), [ui/package.json:39](), [ui/webpack.config.js:109]()

## Dependency Management

### Yarn Lock and Deduplication

The project uses Yarn with a lock file. It includes a `deduplicate` script using `yarn-deduplicate` to minimize duplicate packages in the dependency tree. [ui/package.json:16](), [ui/package.json:97]()

Sources: [ui/package.json:16](), [ui/package.json:97](), [ui/yarn.lock:1]()

### Node.js Version

The project requires Node.js 20 or higher. [ui/package.json:19]()

Sources: [ui/package.json:18-20]()

## Additional Libraries

### Utility Libraries

- **classnames** (2.5.1): Utility for conditionally joining CSS class names. [ui/package.json:25]()
- **moment** (2.30.1): Date/time manipulation. [ui/package.json:31]()
- **cron-parser** (4.9.0) & **cronstrue** (2.50.0): Cron expression handling. [ui/package.json:26-27]()
- **yaml** (2.8.3): YAML parsing and serialization. [ui/package.json:47]()
- **react-markdown** (8.0.7): Markdown rendering with GFM and line-break support. [ui/package.json:38](), [ui/src/shared/components/tooltip.tsx:30]()

Sources: [ui/package.json:21-48](), [ui/src/shared/components/tooltip.tsx:1-39]()

---

# Page: Extending Argo Workflows

# Extending Argo Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/events.md](docs/events.md)
- [docs/executor_plugins.md](docs/executor_plugins.md)
- [docs/executor_swagger.md](docs/executor_swagger.md)
- [docs/http-template.md](docs/http-template.md)
- [docs/plugin-directory.md](docs/plugin-directory.md)
- [docs/plugins.md](docs/plugins.md)
- [docs/retries.md](docs/retries.md)
- [docs/webhooks.md](docs/webhooks.md)
- [examples/http-success-condition.yaml](examples/http-success-condition.yaml)
- [examples/retry-conditional.yaml](examples/retry-conditional.yaml)
- [examples/workflow-event-binding/github-path-filter-workfloweventbinding.yaml](examples/workflow-event-binding/github-path-filter-workfloweventbinding.yaml)
- [examples/workflow-event-binding/github-path-filter-workflowtemplate.yaml](examples/workflow-event-binding/github-path-filter-workflowtemplate.yaml)
- [pkg/plugins/executor/swagger.yml](pkg/plugins/executor/swagger.yml)
- [server/auth/webhook/github.go](server/auth/webhook/github.go)
- [server/auth/webhook/interceptor.go](server/auth/webhook/interceptor.go)
- [server/auth/webhook/interceptor_test.go](server/auth/webhook/interceptor_test.go)
- [test/e2e/executor_plugins_test.go](test/e2e/executor_plugins_test.go)
- [test/e2e/manifests/plugins/hello-executor-plugin-configmap.yaml](test/e2e/manifests/plugins/hello-executor-plugin-configmap.yaml)
- [test/e2e/manifests/plugins/kustomization.yaml](test/e2e/manifests/plugins/kustomization.yaml)
- [test/e2e/manifests/plugins/massive-executor-plugin-configmap.yaml](test/e2e/manifests/plugins/massive-executor-plugin-configmap.yaml)
- [test/e2e/testdata/plugins/executor/massive-executor-workflow.yaml](test/e2e/testdata/plugins/executor/massive-executor-workflow.yaml)
- [util/file/watch.go](util/file/watch.go)
- [workflow/controller/exit_handler_test.go](workflow/controller/exit_handler_test.go)
- [workflow/controller/http_template.go](workflow/controller/http_template.go)
- [workflow/controller/http_template_test.go](workflow/controller/http_template_test.go)
- [workflow/controller/plugin_template.go](workflow/controller/plugin_template.go)
- [workflow/controller/taskset.go](workflow/controller/taskset.go)
- [workflow/controller/taskset_test.go](workflow/controller/taskset_test.go)

</details>



This document provides a comprehensive guide to extending Argo Workflows functionality. It covers the major extension mechanisms available in the system, focusing on Resource Templates, Container Runtime Executors, custom argoexec commands, artifact integrations, and the plugin systems introduced in more recent versions.

## Extension Points Overview

Argo Workflows provides several concrete mechanisms for extending its functionality:

```mermaid
flowchart TD
    subgraph "Extension Points"
        direction TB
        E1["ResourceTemplate"]
        E2["ContainerRuntimeExecutor"]
        E3["ArtifactRepository"]
        E4["ArgoexecCommands"]
        E5["WorkflowHooks"]
        E6["Plugins"]
    end
    
    Developer["Developer"] --> ExtensionAPI["Extension APIs"]
    ExtensionAPI --> E1
    ExtensionAPI --> E2 
    ExtensionAPI --> E3
    ExtensionAPI --> E4
    ExtensionAPI --> E5
    ExtensionAPI --> E6
    
    E1 --> KubectlOperations["kubectl operations"]
    E2 --> ContainerExecution["Container execution"]
    E3 --> ArtifactStorage["Artifact storage"]
    E4 --> CustomExecution["Custom execution logic"]
    E5 --> LifecycleEvents["Workflow lifecycle events"]
    E6 --> CustomTemplates["Custom template types"]
```

Sources:
- [workflow/controller/taskset.go:113-135]()
- [docs/executor_plugins.md:1-15]()

## Plugin System and the Argo Agent

Starting with v3.2, Argo Workflows introduced the **Argo Agent** and **Executor Plugins**. This architecture allows for executing templates (like HTTP or Plugin templates) without spawning a heavy-duty Pod for every task. Instead, a lightweight "Agent Pod" handles these requests.

### Agent Architecture and Data Flow

The Argo Agent communicates with the controller via the `WorkflowTaskSet` CRD. The controller creates these task sets to offload execution from the main controller loop.

```mermaid
sequenceDiagram
    participant Controller as "wfOperationCtx (Controller)"
    participant TaskSet as "WorkflowTaskSet (CRD)"
    participant Agent as "Argo Agent Pod"
    participant Plugin as "Executor Plugin (Sidecar)"

    Controller->>TaskSet: createTaskSet() with Spec.Tasks [workflow/controller/taskset.go:172-206]
    Controller->>Agent: reconcileAgentPod() [workflow/controller/taskset.go:106-111]
    Agent->>TaskSet: Watch for changes
    Agent->>Plugin: POST /api/v1/template.execute [docs/executor_swagger.md:36-40]
    Plugin-->>Agent: ExecuteTemplateResponse (Phase, Message, Outputs) [docs/executor_swagger.md:56-64]
    Agent->>TaskSet: Update Status.Nodes
    TaskSet-->>Controller: reconcileTaskSet() updates wf status [workflow/controller/taskset.go:137-170]
```

Sources:
- [workflow/controller/taskset.go:101-111]()
- [workflow/controller/taskset.go:137-170]()
- [workflow/controller/taskset.go:172-206]()
- [docs/executor_swagger.md:36-64]()

### Executor Plugins

Executor Plugins are HTTP services that implement a specific API contract defined in Swagger/OpenAPI. They can be globally enabled via `ARGO_EXECUTOR_PLUGINS=true` or at the workflow level via `ARGO_WORKFLOW_LEVEL_EXECUTOR_PLUGINS=true` [docs/executor_plugins.md:5-12]().

**Key Code Entities**:
- `WorkflowTaskSet`: The primary resource for coordinating agent-based tasks [workflow/controller/taskset.go:182-203]().
- `mergePatchTaskSet`: Function used by the controller to update task status and remove completed nodes [workflow/controller/taskset.go:21-31]().
- `ExecuteTemplateArgs`: The model sent to plugins containing the workflow and template context [docs/executor_swagger.md:44-47]().

**Discovery**:
Plugins are discovered as `ExecutorPlugin` resources. The controller loads them from the workflow's namespace or the Argo installation namespace [docs/executor_plugins.md:219-227]().

Sources:
- [docs/executor_plugins.md:5-33]()
- [workflow/controller/taskset.go:182-203]()
- [pkg/plugins/executor/swagger.yml:1-104]()

## HTTP Templates

HTTP Templates allow workflows to perform asynchronous HTTP requests. They are processed as `TaskSet` nodes [workflow/controller/taskset.go:119-121]().

```yaml
- name: http-call
  http:
    url: "https://example.com/api"
    method: "GET"
    successCondition: "response.statusCode == 200"
```

The `successCondition` uses an expression environment containing `request` and `response` objects [docs/http-template.md:34-42]().

Sources:
- [docs/http-template.md:5-44]()
- [workflow/controller/taskset.go:113-135]()

## Webhook Integrations

Argo Server provides a webhook endpoint at `/api/v1/events/{namespace}/{discriminator}` [docs/events.md:5-9]().

### Webhook Interceptor Architecture

The `Interceptor` in the Argo Server handles authentication for various Git providers by verifying secrets stored in the `argo-workflows-webhook-clients` Secret [server/auth/webhook/interceptor_test.go:102-111]().

| Provider | Header Check | Reference |
|----------|--------------|-----------|
| GitHub | `X-Github-Event`, `X-Hub-Signature-256` | [server/auth/webhook/interceptor_test.go:63-69]() |
| GitLab | `X-Gitlab-Event`, `X-Gitlab-Token` | [server/auth/webhook/interceptor_test.go:70-76]() |
| Bitbucket | `X-Event-Key`, `X-Hook-UUID` | [server/auth/webhook/interceptor_test.go:49-55]() |

**WorkflowEventBinding**:
This resource maps incoming event payloads to workflow parameters using an expression environment containing `payload`, `metadata` (headers), and `discriminator` [docs/events.md:153-169]().

Sources:
- [docs/events.md:5-39]()
- [docs/events.md:78-93]()
- [server/auth/webhook/interceptor_test.go:49-77]()

## Artifact Driver Plugins (v4.0)

Introduced in v4.0, artifact driver plugins allow extending the artifact system beyond built-in types like S3 or GCS. The `Artifact` model includes a `plugin` field for custom implementation [pkg/plugins/executor/swagger.yml:105-212]().

Artifacts can also use `fromExpression` to dynamically determine their source at runtime [pkg/plugins/executor/swagger.yml:125-127]().

Sources:
- [pkg/plugins/executor/swagger.yml:105-212]()
- [docs/executor_swagger.md:202-230]()

## Conditional Retries

The `retryStrategy` can be extended using `expression` to re-evaluate whether a retry should occur based on the `lastRetry` context [docs/retries.md:88-91]().

```mermaid
flowchart TD
    subgraph "Retry Decision Logic"
        Start([Attempt Finished]) --> Policy{retryPolicy Match?}
        Policy -->|Yes| Expr{Expression Match?}
        Expr -->|Yes| Limit{Limit Exceeded?}
        Limit -->|No| Retry[Perform Retry]
        Policy -->|No| Fail[Final Failure]
        Expr -->|No| Fail
        Limit -->|Yes| Fail
    end
```

Available variables in the retry expression include `lastRetry.exitCode`, `lastRetry.status`, `lastRetry.duration`, and `lastRetry.message` [docs/retries.md:93-118]().

Sources:
- [docs/retries.md:31-65]()
- [docs/retries.md:92-124]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cspell.json](.cspell.json)
- [.devcontainer/builder/Dockerfile](.devcontainer/builder/Dockerfile)
- [.devcontainer/builder/devcontainer-lock.json](.devcontainer/builder/devcontainer-lock.json)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/pre-build.sh](.devcontainer/pre-build.sh)
- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/regression.yaml](.github/ISSUE_TEMPLATE/regression.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.markdownlint.yaml](.markdownlint.yaml)
- [.readthedocs.yml](.readthedocs.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CODEOWNERS](CODEOWNERS)
- [MAINTAINERS.md](MAINTAINERS.md)
- [OWNERS](OWNERS)
- [community/README.md](community/README.md)
- [dev/nix/README.md](dev/nix/README.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/doc-changes.md](docs/doc-changes.md)
- [docs/pull-requests.md](docs/pull-requests.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/running-locally.md](docs/running-locally.md)
- [docs/running-nix.md](docs/running-nix.md)
- [docs/service-account-secrets.md](docs/service-account-secrets.md)
- [docs/webhdfs.md](docs/webhdfs.md)
- [hack/cherry-pick.sh](hack/cherry-pick.sh)
- [hack/release-notes.md](hack/release-notes.md)
- [properdocs.yml](properdocs.yml)

</details>



This document describes the process for contributing code, documentation, and other improvements to Argo Workflows. It covers the pull request workflow, code review process, and community engagement guidelines.

For information about setting up your development environment, see [Development Environment](#5.2). For details about the build system, see [Building from Source](#5.1). For testing practices, see [Testing Framework](#5.3).

## Contribution Workflow Overview

Contributing to Argo Workflows follows a standard GitHub pull request workflow with automated validation and human review. The project welcomes contributions from the community and maintains a structured process to ensure code quality and maintainability.

```mermaid
graph TB
    Start["Contributor identifies issue/feature"]
    Fork["Fork repository"]
    Branch["Create feature branch"]
    Develop["Make changes locally"]
    LocalTest["Run local validation: make pre-commit -B"]
    Commit["Commit with semantic prefix & DCO sign-off"]
    Push["Push to fork"]
    PR["Create Pull Request (Draft)"]
    
    subgraph "Automated Checks"
        PRTitle["PR title validation"]
        DCO["DCO Check"]
        UnitTests["Unit Tests"]
        E2ETests["E2E Tests"]
        Codegen["Codegen validation"]
        Lint["Lint validation"]
    end
    
    Review["Maintainer review (Approvers/Reviewers)"]
    Feedback{"Changes requested?"}
    Update["Update PR & address comments"]
    Approve["Approval + LGTM"]
    Merge["Merge to main"]
    
    Start --> Fork
    Fork --> Branch
    Branch --> Develop
    Develop --> LocalTest
    LocalTest --> Commit
    Commit --> Push
    Push --> PR
    
    PR --> PRTitle
    PR --> DCO
    PR --> UnitTests
    PR --> E2ETests
    PR --> Codegen
    PR --> Lint
    
    UnitTests --> Review
    E2ETests --> Review
    Codegen --> Review
    Lint --> Review
    
    Review --> Feedback
    Feedback -->|Yes| Update
    Update --> PRTitle
    Feedback -->|No| Approve
    Approve --> Merge
```

**Sources:**
- [.github/pull_request_template.md:1-20]()
- [OWNERS:1-20]()
- [docs/CONTRIBUTING.md:49-70]()

## Pull Request Requirements

### Semantic Commit Prefixes
All pull request titles must follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) conventions. This is required for the release notes generator to categorize changes correctly [.github/pull_request_template.md:6-7]().

| Prefix | Purpose |
|--------|---------|
| `feat:` | New features |
| `fix:` | Bug fixes |
| `docs:` | Documentation changes |
| `test:` | Test additions/changes |
| `chore:` | Build/tooling changes |
| `refactor:` | Code refactoring |
| `perf:` | Performance improvements |

### Developer Certificate of Origin (DCO)
All commits must be **signed-off** (using `git commit -s`) to certify that the contributor has the right to submit the code under the project's license [.github/pull_request_template.md:6-6]().

### PR Lifecycle
1. **Create as Draft**: PRs should be opened as drafts initially [.github/pull_request_template.md:10-10]().
2. **Ready for Review**: Once all CI builds are green, mark the PR as "Ready for review" [.github/pull_request_template.md:10-10]().
3. **Automated Retesting**: Members can use the `/retest` comment to re-run failing test cases [docs/CONTRIBUTING.md:125-125]().

**Sources:**
- [.github/pull_request_template.md:1-37]()
- [docs/CONTRIBUTING.md:84-96]()

## Local Development Workflow

Contributors are encouraged to use the provided development environments to ensure consistency with the CI pipeline.

### Dev Container
The fastest way to get started is using the [Dev Container](https://containers.dev/), which includes all necessary tools (Go, Yarn, Docker, K3d) [docs/running-locally.md:14-16]().
- **VS Code**: Opens the folder and offers to use the container automatically [docs/running-locally.md:20-20]().
- **CLI**: Run `make devcontainer-up` and then `devcontainer exec --workspace-folder . /bin/bash` [docs/running-locally.md:21-21]().
- **Networking**: Backing services are mapped to `127.0.0.1` for `dex`, `minio`, `postgres`, `mysql`, and `azurite` [.devcontainer/devcontainer.json:14-18]().

### Validation Commands
Before pushing, run these commands locally:
- `make pre-commit -B`: Fixes codegen and lint problems [.github/pull_request_template.md:5-5]().
- `make start`: Runs the Workflow Controller, Server, and UI in the local cluster via Tilt [docs/running-locally.md:73-84]().
- `make test`: Runs unit tests.

**Sources:**
- [docs/running-locally.md:1-128]()
- [.devcontainer/devcontainer.json:1-58]()

## Release and Patching Process

Argo Workflows follows a structured release cycle managed by project Approvers [docs/releasing.md:5-5]().

### Patch Releases
Patch releases (e.g., `v3.3.5`) are released from minor release branches (e.g., `release-3.3`) [docs/releasing.md:19-19]().
- **Cherry-picking**: Members can use the `cherry-pick/x.y` label on PRs to move fixes from `main` to a release branch [docs/CONTRIBUTING.md:127-133]().
- **Manual Script**: Release managers use `./hack/cherry-pick.sh <branch> <type>` to batch process fixes [docs/releasing.md:24-33]().

### Feature Releases
Feature releases involve major or minor version increments and require at least one Release Candidate (RC) [docs/releasing.md:54-58]().
- **RC Tagging**: RCs are tagged on the `main` branch (e.g., `3.6.0-rc1`) [docs/releasing.md:66-67]().
- **Feature Updates**: Managers run `make features-update VERSION=vX.Y.Z` to prepare documentation [docs/releasing.md:122-122]().

**Sources:**
- [docs/releasing.md:1-163]()
- [docs/CONTRIBUTING.md:121-133]()

## Community Roles and Triaging

The Argo project defines specific roles for community members to manage the codebase and issues.

### Roles
The project defines four designated roles [docs/CONTRIBUTING.md:30-37]():
- **Member**: Project members who can triage and retest.
- **Reviewer**: Authorized to review code and provide feedback [OWNERS:13-20]().
- **Approver**: Authorized to review and merge code changes [OWNERS:5-11]().
- **Lead**: Project leadership [OWNERS:1-3]().

### Issue Triaging
New bugs are triaged by members using priority labels [docs/CONTRIBUTING.md:97-103]():
- **P0**: Immediate attention required.
- **P1**: High priority (or >= 5 "👍" reactions).
- **P2**: Medium priority (or 3-4 "👍" reactions).
- **P3**: Low priority.

### Code Ownership
Code ownership is defined in the `OWNERS` and `CODEOWNERS` files to automate review assignments.

```mermaid
graph LR
    subgraph "Issue Management"
        Report["Bug Report (.github/ISSUE_TEMPLATE/bug_report.yaml)"]
        Triaging["Triage by Member"]
        Labeling["Priority Labels (P0-P3)"]
        Stale["Stale Bot (.github/workflows/stale.yaml)"]
    end

    subgraph "Code Ownership Entities"
        Proto["*.proto"] --> JO["@joibel, @terrytangyuan"]
        Docs["/docs/**"] --> AA["@argoproj/argo-workflows-approvers-docs"]
        Core["Default Ownership"] --> AA_ALL["@argoproj/argo-workflows-approvers"]
    end

    Report --> Triaging
    Triaging --> Labeling
    Triaging --> Stale
```

**Sources:**
- [OWNERS:1-20]()
- [CODEOWNERS:1-16]()
- [docs/CONTRIBUTING.md:30-43]()
- [docs/CONTRIBUTING.md:97-120]()

## Community Engagement
The Argo community is driven by governance and organizational structures described in the [Argoproj Community README](https://github.com/argoproj/argoproj/blob/main/community/README.md) [community/README.md:6-6]().

- **Community Meetings**: Monthly meetings for users and maintainers [docs/CONTRIBUTING.md:11-15]().
- **Contributor Meetings**: Twice monthly technical discussions [docs/CONTRIBUTING.md:17-21]().
- **Slack**: Channels include `#argo-workflows` for usage and `#argo-wf-contributors` for development [docs/CONTRIBUTING.md:25-29]().
- **Generative AI Policy**: Contributions using AI tools must follow the [Argo Generative AI policy](https://github.com/argoproj/argoproj/blob/main/community/genai.md) and be declared in the PR template [community/README.md:8-8](), [.github/pull_request_template.md:34-37]().

**Sources:**
- [community/README.md:1-8]()
- [docs/CONTRIBUTING.md:1-29]()
- [.github/pull_request_template.md:34-37]()

---

# Page: Use Cases

# Use Cases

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



This page provides an overview of real-world applications of Argo Workflows across different domains. It explains the core capabilities that make Argo Workflows suitable for various workload types and introduces the major use case categories. For detailed examples and resources specific to each category, see the child pages: Machine Learning Workflows ([Machine Learning Workflows](#6.1)), Data Processing Pipelines ([Data Processing Pipelines](#6.2)), CI/CD Workflows ([CI/CD Workflows](#6.3)), and Infrastructure Automation ([Infrastructure Automation](#6.4)).

Sources: [README.md:24-30](), [docs/README.md:24-30]()

## Overview

Argo Workflows is designed as a container-native workflow engine for orchestrating parallel jobs on Kubernetes. Its implementation as a Kubernetes CRD (`CustomResourceDefinition`) enables declarative workflow definitions that integrate natively with Kubernetes infrastructure, making it suitable for compute-intensive workloads across multiple domains [README.md:13-21]().

The system's core strengths for real-world use cases include:

- **Container-native design**: Each workflow step executes in a container, enabling language-agnostic execution [README.md:18-18]().
- **Kubernetes integration**: Native access to Kubernetes resources, volumes, secrets, and RBAC [README.md:102-106]().
- **Multiple execution models**: Support for both `DAG` (dependency-based) and `Steps` (sequential) templates [README.md:92-92]().
- **Artifact management**: Built-in support for passing data between steps via S3, GCS, Azure, and other backends [README.md:87-87]().
- **Scalability**: Parallel execution with configurable limits and resource management [README.md:107-107]().
- **Extensibility**: Integration with broader Argo ecosystem (Events, CD, Rollouts) and external tools [README.md:59-68]().

Sources: [README.md:13-21](), [README.md:32-38](), [README.md:87-113]()

## Core Use Case Categories

### Machine Learning and Data Science
Argo Workflows serves as the execution backend for major ML platforms including `Kubeflow Pipelines`, `Katib`, and `Netflix Metaflow` [README.md:61-64](). Common patterns include model training pipelines, hyperparameter tuning experiments, and data preprocessing workflows. For details, see [Machine Learning Workflows](#6.1).

Sources: [docs/use-cases/machine-learning.md:1-31](), [README.md:61-64]()

### Data Processing
Batch data processing, ETL pipelines, and large-scale data transformations leverage Argo's parallel execution capabilities and artifact handling [README.md:20-20](). Integration with data processing frameworks like `Spark` enables scalable data workflows. For details, see [Data Processing Pipelines](#6.2).

Sources: [docs/use-cases/data-processing.md:1-14](), [README.md:20-20]()

### CI/CD Pipelines
Continuous integration and deployment workflows utilize Argo's container execution model for build, test, and deployment automation [README.md:29-29](). Integration with `Argo CD` and `Argo Rollouts` enables GitOps-based delivery patterns. For details, see [CI/CD Workflows](#6.3).

Sources: [README.md:136-137](), [docs/README.md:141-142]()

### Infrastructure Automation
Event-driven infrastructure workflows leverage `Argo Events` to respond to external triggers [README.md:59-59](). Common patterns include cluster provisioning, backup automation, and maintenance workflows. For details, see [Infrastructure Automation](#6.4).

Sources: [README.md:28-28](), [README.md:59-59]()

## Workflow Execution Models by Use Case

This diagram maps high-level use cases to specific code-defined execution structures such as `DagTemplate` and `Steps`.

### Diagram: Domain to Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space (Use Cases)"
        ML["Machine Learning<br/>Model Training, Experiments"]
        Data["Data Processing<br/>ETL, Batch Jobs"]
        CICD["CI/CD<br/>Build, Test, Deploy"]
        Infra["Infrastructure<br/>Provisioning, Automation"]
    end
    
    subgraph "Code Entity Space (Argo CRD Templates)"
        DAG["DagTemplate<br/>Parallel with Dependencies"]
        Steps["Steps<br/>Sequential Stages"]
        Script["ScriptTemplate<br/>Inline Code"]
        Container["Container<br/>Single Workload"]
        Resource["ResourceTemplate<br/>K8s Resources"]
    end
    
    ML --> DAG
    ML --> Script
    ML --> Container
    
    Data --> DAG
    Data --> Container
    Data --> Resource
    
    CICD --> Steps
    CICD --> Container
    
    Infra --> Resource
    Infra --> Steps
    Infra --> DAG
```

Sources: [README.md:87-113](), [examples/steps.yaml:11-23](), [examples/sidecar-dind.yaml:13-35]()

## Feature Utilization Matrix

| Feature | ML/Data Science | Data Processing | CI/CD | Infrastructure |
|---------|----------------|-----------------|-------|----------------|
| **DAG Templates** | Primary | Primary | Secondary | Common |
| **Steps Templates** | Secondary | Secondary | Primary | Primary |
| **Script Templates** | Primary | Common | Secondary | Secondary |
| **Container Templates** | Primary | Primary | Primary | Common |
| **Resource Templates** | Secondary | Common | Secondary | Primary |
| **Artifact Storage** | Essential | Essential | Common | Rare |
| **Parallelism Limits** | Common | Essential | Secondary | Secondary |
| **CronWorkflow** | Common | Common | Secondary | Primary |

Sources: [README.md:83-125](), [docs/README.md:83-125]()

## Integration Ecosystem by Use Case

The following diagram illustrates how external systems interact with the core `Workflow` controller and server.

### Diagram: System Integration and Data Flow

```mermaid
graph TB
    subgraph "ML Platforms"
        Katib["Katib<br/>(Hyperparameter Tuning)"]
        Metaflow["Netflix Metaflow<br/>(Data Science)"]
        Hera["Hera Python SDK"]
    end
    
    subgraph "Argo Core Entities"
        Workflow["Workflow CRD"]
        WFT["WorkflowTemplate"]
        Controller["workflow-controller"]
        Server["argo-server"]
    end
    
    subgraph "Infrastructure & CI"
        ArgoEvents["Argo Events"]
        ArgoCD["Argo CD"]
        K8s["K8s API Server"]
    end
    
    subgraph "Artifact Drivers"
        S3["S3/MinIO"]
        GCS["GCS"]
        OSS["Alibaba OSS"]
    end
    
    Katib --> Workflow
    Metaflow --> Workflow
    Hera --> Server
    
    ArgoEvents --> Server
    ArgoCD --> Workflow
    
    Workflow --> Controller
    WFT --> Controller
    Controller --> K8s
    
    Controller --> S3
    Controller --> GCS
    Controller --> OSS
```

Sources: [README.md:55-68](), [docs/client-libraries.md:23-27](), [README.md:87-87]()

## Access Patterns

Users interact with Argo Workflows through multiple interfaces:

### Python SDK (Hera)
The recommended Python SDK for ML and data science. It allows turning Python functions into `script` templates [docs/client-libraries.md:41-43]().
```python
@script()
def echo(message: str):
    print(message)
```
Sources: [docs/client-libraries.md:39-66](), [README.md:36-36]()

### CLI and API
The `argo` CLI and the REST/gRPC API (via `argo-server`) provide programmatic control for CI/CD and automation [README.md:91-91](), [README.md:120-120]().

### Web UI
Provides visualization of complex `DAG` and `Steps` structures, essential for monitoring long-running data or ML jobs [README.md:86-86]().

Sources: [README.md:86-120](), [docs/client-libraries.md:1-18]()

## Community and Adoption
Over 200 organizations officially use Argo Workflows [USERS.md:12-12](). Notable adopters include Adobe, BlackRock, GitHub, Google, and NVIDIA [USERS.md:20-144](). Participation is governed by the CNCF Code of Conduct [CODE_OF_CONDUCT.md:1-5]().

Sources: [USERS.md:1-200](), [README.md:51-53](), [CODE_OF_CONDUCT.md:1-5]()

---

# Page: Machine Learning Workflows

# Machine Learning Workflows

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
- [examples/arguments-artifacts.yaml](examples/arguments-artifacts.yaml)
- [examples/arguments-parameters.yaml](examples/arguments-parameters.yaml)
- [examples/artifact-passing.yaml](examples/artifact-passing.yaml)
- [examples/ci.yaml](examples/ci.yaml)
- [examples/conditionals.yaml](examples/conditionals.yaml)
- [examples/input-artifact-git.yaml](examples/input-artifact-git.yaml)
- [examples/input-artifact-http.yaml](examples/input-artifact-http.yaml)
- [examples/input-artifact-s3.yaml](examples/input-artifact-s3.yaml)
- [examples/loops-maps.yaml](examples/loops-maps.yaml)
- [examples/loops.yaml](examples/loops.yaml)
- [examples/nested-workflow.yaml](examples/nested-workflow.yaml)
- [examples/scripts-python.yaml](examples/scripts-python.yaml)
- [examples/volumes-existing.yaml](examples/volumes-existing.yaml)
- [examples/volumes-pvc.yaml](examples/volumes-pvc.yaml)

</details>



This document describes how Argo Workflows is used to orchestrate machine learning (ML) pipelines, including model training, hyperparameter tuning, evaluation, and deployment workflows. It covers integration patterns with ML-specific tools like Kubeflow Pipelines, Katib, and Metaflow, as well as best practices for resource management, artifact handling, and Python-first development workflows using the Hera SDK.

## ML Workflow Characteristics

Machine learning workflows differ from general batch processing workflows in several key aspects that Argo Workflows is designed to handle:

### Compute-Intensive Operations
ML workflows typically involve long-running compute operations (training, inference) that require:
- GPU/TPU resource allocation via `resources.limits`.
- Node selection with specialized hardware via `nodeSelector`.
- Tolerations for dedicated GPU nodes via `tolerations`.
- Resource usage calculation per step is automatically handled by the controller [README.md:115-115]().

### Large Artifact Management
ML models and datasets are managed through the artifact system:
- Input artifacts for datasets via `Inputs.Artifacts`.
- Output artifacts for trained models via `Outputs.Artifacts`.
- Supported backends include S3, GCS, Azure Blob Storage, Alibaba Cloud OSS, and Git [README.md:87-87]().
- Artifact passing between steps using the `from` keyword [examples/artifact-passing.yaml:16-19]().

### Hyperparameter Exploration
Parallel execution of training jobs with different hyperparameters:
- DAG templates with parallel tasks.
- Parameter passing and loops via `withItems` [examples/loops.yaml:16-19]() or `withParam`.
- Parallelism limits to control resource usage via `parallelism`.

### Workflow Structure for ML Training Pipeline

The following diagram illustrates the relationship between Workflow CRD entities and the resulting execution environment for an ML pipeline.

**ML Pipeline Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["Train Model with GPU"]
        DataDep["Dataset Dependency"]
        ParallelT["Parallel Tuning"]
    end

    subgraph "Code Entity Space (CRD)"
        WF["Workflow CRD"]
        WFSpec["WorkflowSpec"]
        Tmpl["Template"]
        DAG["DagTemplate"]
        Res["ResourceRequirements"]
    end

    subgraph "Execution Space (Kubernetes)"
        Pod["Pod (Executor: Emissary)"]
        GPU["nvidia.com/gpu"]
        S3["S3 Artifact Store"]
    end

    UserReq --> WF
    WF --> WFSpec
    WFSpec --> Tmpl
    Tmpl --> Res
    Res --> GPU
    
    DataDep --> DAG
    DAG --> S3
    
    ParallelT --> WFSpec
    WFSpec -->|parallelism| Pod
```

**Sources:** [README.md:13-22](), [docs/use-cases/machine-learning.md:1-27](), [examples/artifact-passing.yaml:1-39]()

## Common ML Workflow Patterns

### Model Training Pipeline
A typical training workflow uses the DAG template to express data dependencies:

| Component | Template Type | Purpose | Key Fields |
|-----------|--------------|---------|------------|
| Data Preparation | `script` | Clean and transform raw data | `script.source`, `outputs.artifacts` |
| Model Training | `container` | Train ML model | `container.image`, `container.resources`, `inputs.artifacts` |
| Model Evaluation | `script` | Compute metrics | `inputs.artifacts`, `outputs.result` |
| Model Registration | `container` | Save to model registry | `inputs.artifacts`, `inputs.parameters` |

The `script` template is particularly useful for ML as it allows running arbitrary snippets of code (e.g., Python) to produce results [examples/scripts-python.yaml:1-5]().

**Sources:** [README.md:92-98](), [examples/scripts-python.yaml:26-34](), [examples/artifact-passing.yaml:21-39]()

### Hyperparameter Tuning Pattern
The use of `withItems` or `withParam` enables dynamic parallelism where a list of hyperparameter configurations generates multiple parallel training tasks.

**Hyperparameter Search Logic**
```mermaid
graph LR
    subgraph "Controller"
        GenParams["Template: gen-params<br/>Outputs: hyperparams JSON"]
    end
    
    subgraph "Parallel Training"
        TrainLoop["DAGTask: train-loop<br/>withParam: {{tasks.gen-params.outputs.result}}"]
        T1["Pod: train(lr=0.001)"]
        T2["Pod: train(lr=0.01)"]
        T3["Pod: train(lr=0.1)"]
    end
    
    GenParams --> TrainLoop
    TrainLoop --> T1
    TrainLoop --> T2
    TrainLoop --> T3
```

**Sources:** [examples/scripts-python.yaml:17-24](), [examples/loops.yaml:10-19](), [README.md:94-95]()

## Integration with ML Ecosystem

Argo Workflows serves as the underlying execution engine for several high-level ML platforms [README.md:57-68]().

### Kubeflow Pipelines (KFP)
KFP uses Argo Workflows to execute pipelines defined in Python. The KFP SDK compiles Python DSL into Argo `Workflow` CRDs [README.md:63-63]().
- **Caching**: KFP leverages Argo's memoization features to skip steps if inputs haven't changed [README.md:99-99]().

### Katib Hyperparameter Tuning
Katib orchestrates experiments by creating an Argo `Workflow` for each `Trial` [README.md:61-61](). It manages thousands of automatic ML experiments by interacting with the Argo API [docs/use-cases/machine-learning.md:23-23]().

### Netflix Metaflow
Metaflow allows data scientists to write workflows in Python and execute them on Argo [README.md:64-64](). It bridges the gap between local prototypes and production-ready cloud-native distributed ML pipelines [docs/use-cases/machine-learning.md:13-14]().

**Sources:** [README.md:55-68](), [docs/use-cases/machine-learning.md:11-27]()

## Python-First Development with Hera

Hera is the recommended Python SDK for Argo Workflows, particularly favored by the ML community for its "Workflow as Code" approach [README.md:36-36]().

**Hera to Argo Mapping**
```mermaid
graph TD
    subgraph "Hera Python SDK"
        HeraWF["hera.workflows.Workflow"]
        HeraScript["@script() decorator"]
        HeraDAG["hera.workflows.DAG"]
    end

    subgraph "Argo CRD Entities"
        ArgoWF["argoproj.io/v1alpha1.Workflow"]
        ArgoScript["Template.Script"]
        ArgoDAG["Template.DAG"]
    end

    HeraWF -->|Serializes to| ArgoWF
    HeraScript -->|Maps to| ArgoScript
    HeraDAG -->|Maps to| ArgoDAG
```

**Key Hera Features:**
- Converts Python functions directly into `Script` templates using decorators [docs/client-libraries.md:41-50]().
- Simplifies complex DAG definitions using the `>>` operator [docs/client-libraries.md:61-61]().
- Enables writing entire workflows in native Python code [docs/client-libraries.md:52-64]().

**Sources:** [docs/client-libraries.md:39-66](), [docs/use-cases/machine-learning.md:5-6]()

## Artifact Management for ML Workloads

ML workflows heavily rely on the artifact system for managing datasets and model weights.

### Supported ML Artifact Stores
- **S3**: Common for AWS, GCS, or Minio [examples/input-artifact-s3.yaml:1-7]().
- **Git**: Used for training code and versioned configuration [examples/input-artifact-git.yaml:1-4]().
- **HTTP**: Useful for downloading public datasets or binaries like `kubectl` [examples/input-artifact-http.yaml:1-18]().

### Large Dataset Handling
For CI and ML tasks, `volumeClaimTemplates` are often used to provide a shared workspace across steps, which is more efficient for very large datasets than artifact passing [examples/ci.yaml:18-25]().

**Sources:** [README.md:87-87](), [examples/input-artifact-s3.yaml:22-44](), [examples/ci.yaml:71-74]()

## Resource Management and GPU Scheduling

### Resource Specification
GPU allocation and resource limits are specified within the `container` definition of a template [examples/ci.yaml:63-74]().

### Scheduling Constraints
- **Node Selection**: Targets specific GPU types using node selectors [README.md:105-105]().
- **Parallelism**: The `parallelism` limit in the workflow spec prevents overwhelming cluster resources during hyperparameter sweeps [README.md:107-107]().
- **Timeouts**: Step-level timeouts ensure that hung training jobs do not consume resources indefinitely [README.md:97-97]().

**Sources:** [README.md:97-107](), [examples/ci.yaml:18-25]()

## Metrics and Monitoring

ML workflows use Prometheus metrics to track pipeline health and performance [README.md:112-112]().
- **Custom Metrics**: Workflows can emit custom Prometheus metrics to monitor training progress [README.md:121-121]().
- **UI Visualization**: The Argo UI provides a visual DAG view to monitor the status of complex ML pipelines in real-time [README.md:86-86]().

**Sources:** [README.md:86-121](), [docs/use-cases/machine-learning.md:17-17]()

---

# Page: Data Processing Pipelines

# Data Processing Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [README.md](README.md)
- [USERS.md](USERS.md)
- [docs/README.md](docs/README.md)
- [docs/client-libraries.md](docs/client-libraries.md)
- [docs/memoization.md](docs/memoization.md)
- [docs/use-cases/ci-cd.md](docs/use-cases/ci-cd.md)
- [docs/use-cases/data-processing.md](docs/use-cases/data-processing.md)
- [docs/use-cases/infrastructure-automation.md](docs/use-cases/infrastructure-automation.md)
- [docs/use-cases/machine-learning.md](docs/use-cases/machine-learning.md)
- [docs/use-cases/other.md](docs/use-cases/other.md)
- [docs/walk-through/index.md](docs/walk-through/index.md)
- [docs/work-avoidance.md](docs/work-avoidance.md)
- [examples/arguments-artifacts.yaml](examples/arguments-artifacts.yaml)
- [examples/arguments-parameters.yaml](examples/arguments-parameters.yaml)
- [examples/artifact-passing.yaml](examples/artifact-passing.yaml)
- [examples/artifact-path-placeholders.yaml](examples/artifact-path-placeholders.yaml)
- [examples/ci.yaml](examples/ci.yaml)
- [examples/conditionals.yaml](examples/conditionals.yaml)
- [examples/init-container.yaml](examples/init-container.yaml)
- [examples/input-artifact-git.yaml](examples/input-artifact-git.yaml)
- [examples/input-artifact-http.yaml](examples/input-artifact-http.yaml)
- [examples/input-artifact-s3.yaml](examples/input-artifact-s3.yaml)
- [examples/loops-maps.yaml](examples/loops-maps.yaml)
- [examples/loops.yaml](examples/loops.yaml)
- [examples/memoize-simple.yaml](examples/memoize-simple.yaml)
- [examples/nested-workflow.yaml](examples/nested-workflow.yaml)
- [examples/recursive-for-loop.yaml](examples/recursive-for-loop.yaml)
- [examples/scripts-python.yaml](examples/scripts-python.yaml)
- [examples/validation_test.go](examples/validation_test.go)
- [examples/volumes-existing.yaml](examples/volumes-existing.yaml)
- [examples/volumes-pvc.yaml](examples/volumes-pvc.yaml)
- [examples/work-avoidance.yaml](examples/work-avoidance.yaml)
- [workflow/controller/cache/cache.go](workflow/controller/cache/cache.go)
- [workflow/controller/cache/configmap_cache.go](workflow/controller/cache/configmap_cache.go)
- [workflow/controller/cache_test.go](workflow/controller/cache_test.go)

</details>



This page demonstrates practical patterns for building data processing pipelines with Argo Workflows. It focuses on ETL workflows, parameter aggregation, data transformation templates, and artifact handling patterns commonly used in batch data processing.

For machine learning pipelines, see [Machine Learning Workflows](#6.1). For CI/CD workflows, see [CI/CD Workflows](#6.3).

## Overview

Argo Workflows enables data engineers to build scalable batch processing pipelines using two execution models:

| Template Type | Common Use Cases | Key Features |
|--------------|------------------|--------------|
| **DAG** | Multi-source ETL, parallel data processing, fan-out/fan-in patterns | Task dependencies with boolean logic, parallel task execution |
| **Steps** | Sequential data transformations, staged ETL pipelines | Ordered step groups, built-in sequential processing |

Data pipelines commonly use artifacts for passing data files between tasks and parameters for passing metadata, row counts, file paths, and control flow information.

**Sources:** [README.md:18-20](), [docs/README.md:18-20](), [docs/README.md:92]()

## ETL Workflow Patterns

### Basic Extract-Transform-Load Pipeline

A typical ETL workflow extracts data from sources, transforms it, and loads it into a destination. This example uses a DAG template for parallel extraction:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Workflow
metadata:
  generateName: etl-pipeline-
spec:
  entrypoint: etl
  templates:
  - name: etl
    dag:
      tasks:
      - name: extract-customers
        template: extract
        arguments:
          parameters: [{name: source, value: "customers_db"}]
      - name: extract-orders
        template: extract
        arguments:
          parameters: [{name: source, value: "orders_db"}]
      - name: transform-data
        depends: "extract-customers && extract-orders"
        template: transform
        arguments:
          artifacts:
          - name: customers
            from: "{{tasks.extract-customers.outputs.artifacts.data}}"
          - name: orders
            from: "{{tasks.extract-orders.outputs.artifacts.data}}"
```

```mermaid
graph TB
    subgraph "Code Entity Space: DAG Controller"
        DAGContext["workflow/controller/dag.go: dagContext"]
        ExecuteDAG["executeDAG()"]
        EvalLogic["evaluateDependsLogic()"]
    end

    subgraph "Natural Language Space: Workflow Logic"
        ExtractC["Task: extract-customers"]
        ExtractO["Task: extract-orders"]
        Transform["Task: transform-data<br/>(Depends: C AND O)"]
    end

    ExtractC --> Transform
    ExtractO --> Transform
    
    ExecuteDAG --> EvalLogic
    EvalLogic -.-> Transform
```

**Diagram: Mapping DAG dependencies to Controller evaluation logic.**

The DAG controller evaluates task dependencies using logic that checks if all dependency tasks are fulfilled before executing downstream tasks.

**Sources:** [README.md:19](), [docs/README.md:19](), [README.md:92]()

### Sequential Steps Pipeline

For linear ETL workflows where phases must complete in order, use the Steps template. The controller processes step groups sequentially.

```yaml
  templates:
  - name: main
    steps:
    - - name: extract
        template: extract-data
    - - name: transform-customers
        template: transform
        arguments:
          artifacts: [{name: input, from: "{{steps.extract.outputs.artifacts.customers}}"}]
      - name: transform-orders
        template: transform
        arguments:
          artifacts: [{name: input, from: "{{steps.extract.outputs.artifacts.orders}}"}]
```

**Sources:** [README.md:92](), [docs/README.md:92](), [examples/ci.yaml:32-51]()

## Parameter Aggregation Patterns

### Collecting Results from Parallel Tasks

A common data processing pattern involves running parallel tasks and aggregating their results. When a task uses `withItems` or `withParam`, the controller expands it into multiple nodes.

```yaml
      - name: test
        template: run-hello
        arguments:
          parameters:
          - name: os-image
            value: "{{item.image}}:{{item.tag}}"
        withItems:
        - { image: 'debian', tag: '9.1' }
        - { image: 'alpine', tag: '3.6' }
```

```mermaid
graph LR
    subgraph "Code Entity Space: Controller Logic"
        Expansion["workflow/controller/operator.go: expandTemplate()"]
        WithItems["withItems/withParam"]
        NodeStatus["wfv1.NodeStatus"]
    end

    subgraph "Natural Language Space: Task Expansion"
        InputList["List: ['debian', 'alpine']"]
        Task1["Task Instance 1 (debian)"]
        Task2["Task Instance 2 (alpine)"]
        Result["Aggregated Outputs"]
    end

    InputList --> WithItems
    WithItems --> Expansion
    Expansion --> Task1
    Expansion --> Task2
    Task1 --> NodeStatus
    Task2 --> NodeStatus
    NodeStatus --> Result
```

**Diagram: Task expansion and parameter aggregation flow.**

**Sources:** [examples/ci.yaml:42-51](), [README.md:94-95]()

## Artifact Handling Patterns

### Multi-Backend Artifact Storage

Argo Workflows supports multiple artifact storage backends for data processing, defined in the `inputs` and `outputs` sections of templates.

| Backend | Configuration Field | Reference |
|---------|---------------------|-----------|
| **S3** | `s3` | [examples/input-artifact-s3.yaml:22-44]() |
| **Git** | `git` | [examples/input-artifact-git.yaml:17-19]() |
| **HTTP** | `http` | [docs/README.md:87]() |

### Work Avoidance and Memoization

Data processing steps are often expensive. Argo provides two mechanisms to avoid redundant work:

1.  **Memoization**: Automatically skips steps if inputs match a previous execution. Result metadata and outputs are stored in `ConfigMaps` [docs/memoization.md:17-21]().
2.  **Work Avoidance**: Manual implementation using marker files on persistent volumes, often used for tasks without explicit outputs in versions prior to 3.5 [docs/work-avoidance.md:5-9]().

```yaml
# Memoization Example
templates:
  - name: print-message
    memoize:
      key: "{{inputs.parameters.message}}"
      maxAge: "10s"
      cache:
        configMap:
          name: print-message-cache
```

The `configMapCache` struct in `workflow/controller/cache/configmap_cache.go` handles the persistence of these results, validating that the target ConfigMap has the label `workflows.argoproj.io/configmap-type: Cache` [workflow/controller/cache/configmap_cache.go:25-58]().

**Sources:** [docs/memoization.md:7-44](), [workflow/controller/cache/configmap_cache.go:25-39](), [docs/work-avoidance.md:5-25](), [workflow/controller/cache_test.go:17-32]()

## Data Transformation Templates

### Script-Based Transformations

The `script` template type enables inline data transformations (e.g., Python, Node.js) without building custom container images for every small logic change.

```yaml
  - name: build-golang-example
    container:
      image: golang:1.8
      command: [sh, -c]
      args: ["go build -v ."]
```

**Sources:** [examples/ci.yaml:53-74](), [docs/README.md:110]()

### Integration with Data Tools

Argo Workflows serves as a foundation for several high-level data tools and SDKs:

*   **Hera (Python SDK)**: Recommended for writing Pythonic workflows, allowing Python functions to be converted into script templates [docs/client-libraries.md:39-66]().
*   **Netflix Metaflow**: Uses Argo as an orchestrator for production ML/Data flows [README.md:64](), [docs/README.md:140]().
*   **Juno (Typescript SDK)**: A workflow generator for Typescript users [docs/client-libraries.md:68-150]().

**Sources:** [README.md:55-68](), [docs/README.md:55-68](), [docs/client-libraries.md:1-153]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [README.md](README.md)
- [USERS.md](USERS.md)
- [cmd/argo/commands/common/submit.go](cmd/argo/commands/common/submit.go)
- [docs/README.md](docs/README.md)
- [docs/client-libraries.md](docs/client-libraries.md)
- [docs/use-cases/ci-cd.md](docs/use-cases/ci-cd.md)
- [docs/use-cases/data-processing.md](docs/use-cases/data-processing.md)
- [docs/use-cases/infrastructure-automation.md](docs/use-cases/infrastructure-automation.md)
- [docs/use-cases/machine-learning.md](docs/use-cases/machine-learning.md)
- [docs/use-cases/other.md](docs/use-cases/other.md)
- [docs/walk-through/index.md](docs/walk-through/index.md)
- [docs/walk-through/sidecars.md](docs/walk-through/sidecars.md)
- [examples/arguments-artifacts.yaml](examples/arguments-artifacts.yaml)
- [examples/arguments-parameters.yaml](examples/arguments-parameters.yaml)
- [examples/artifact-disable-archive.yaml](examples/artifact-disable-archive.yaml)
- [examples/artifact-passing.yaml](examples/artifact-passing.yaml)
- [examples/ci.yaml](examples/ci.yaml)
- [examples/conditionals.yaml](examples/conditionals.yaml)
- [examples/continue-on-fail.yaml](examples/continue-on-fail.yaml)
- [examples/daemon-nginx.yaml](examples/daemon-nginx.yaml)
- [examples/daemon-step.yaml](examples/daemon-step.yaml)
- [examples/dag-daemon-task.yaml](examples/dag-daemon-task.yaml)
- [examples/dag-disable-failFast.yaml](examples/dag-disable-failFast.yaml)
- [examples/default-pdb-support.yaml](examples/default-pdb-support.yaml)
- [examples/influxdb-ci.yaml](examples/influxdb-ci.yaml)
- [examples/input-artifact-git.yaml](examples/input-artifact-git.yaml)
- [examples/input-artifact-http.yaml](examples/input-artifact-http.yaml)
- [examples/input-artifact-s3.yaml](examples/input-artifact-s3.yaml)
- [examples/loops-maps.yaml](examples/loops-maps.yaml)
- [examples/loops.yaml](examples/loops.yaml)
- [examples/nested-workflow.yaml](examples/nested-workflow.yaml)
- [examples/parallelism-nested-dag.yaml](examples/parallelism-nested-dag.yaml)
- [examples/parallelism-nested-workflow.yaml](examples/parallelism-nested-workflow.yaml)
- [examples/scripts-python.yaml](examples/scripts-python.yaml)
- [examples/validator.go](examples/validator.go)
- [examples/volumes-existing.yaml](examples/volumes-existing.yaml)
- [examples/volumes-pvc.yaml](examples/volumes-pvc.yaml)
- [hack/featuregen/components.go](hack/featuregen/components.go)

</details>



## Purpose and Scope

This document describes how Argo Workflows functions as a CI/CD platform for continuous integration and deployment pipelines on Kubernetes. It covers workflow patterns for building, testing, and deploying applications, event-driven pipeline triggers, artifact management, and integration with other Argo projects like Argo CD and Argo Events.

Argo Workflows is a container-native engine, meaning every step in a CI/CD pipeline runs in its own container, providing clean isolation and environment consistency.

**Sources:** [docs/use-cases/ci-cd.md:1-13](), [README.md:13-30]()

## Core CI/CD Capabilities

Argo Workflows provides several features that make it suitable for CI/CD pipelines:

| Feature | Purpose in CI/CD |
|---------|------------------|
| **WorkflowTemplates** | Define reusable pipeline stages (build, test, deploy) [examples/ci.yaml:27-52]() |
| **CronWorkflows** | Schedule periodic builds or maintenance tasks [README.md:90-90]() |
| **Webhooks** | Trigger workflows on Git events (push, PR, merge) [README.md:119-119]() |
| **Artifacts** | Pass build outputs between pipeline stages [examples/artifact-passing.yaml:1-39]() |
| **Exit Hooks** | Send notifications or cleanup on pipeline completion [README.md:103-103]() |
| **Retry Strategy** | Handle transient failures in builds or deployments [README.md:98-98]() |
| **Parallelism** | Run multiple tests or builds concurrently [examples/ci.yaml:42-51]() |

**Sources:** [README.md:87-127](), [examples/ci.yaml:1-89](), [examples/artifact-passing.yaml:1-39]()

## CI/CD Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Sources"
        GitWebhook["Git Webhook<br/>(push, PR)"]
        CronTrigger["CronWorkflow<br/>scheduled builds"]
        ManualTrigger["argo submit<br/>manual trigger"]
        EventTrigger["Argo Events<br/>event-driven"]
    end
    
    subgraph "Workflow Definition"
        WFTemplate["WorkflowTemplate<br/>reusable pipeline"]
        CWFT["ClusterWorkflowTemplate<br/>org-wide templates"]
        Workflow["Workflow<br/>pipeline instance"]
    end
    
    subgraph "Pipeline Stages"
        Checkout["Checkout Code<br/>Git artifact"]
        Build["Build Container<br/>Script/Container template"]
        Test["Run Tests<br/>DAG parallel execution"]
        Scan["Security Scan<br/>Container template"]
        Publish["Publish Artifact<br/>S3/GCS/Artifactory"]
    end
    
    subgraph "Deployment Integration"
        ArgoCD["Argo CD<br/>GitOps deployment"]
        K8sResource["Resource Template<br/>direct K8s apply"]
        CustomDeploy["HTTP Template<br/>custom deployment API"]
    end
    
    subgraph "Notifications"
        ExitHook["OnExit Hook<br/>slack/email"]
        Metrics["Prometheus Metrics<br/>pipeline duration"]
    end
    
    GitWebhook --> Workflow
    CronTrigger --> Workflow
    ManualTrigger --> Workflow
    EventTrigger --> Workflow
    
    WFTemplate -.defines.-> Workflow
    CWFT -.defines.-> WFTemplate
    
    Workflow --> Checkout
    Checkout --> Build
    Build --> Test
    Build --> Scan
    Test --> Publish
    Scan --> Publish
    
    Publish --> ArgoCD
    Publish --> K8sResource
    Publish --> CustomDeploy
    
    Workflow --> ExitHook
    Workflow --> Metrics
    
    style Workflow fill:#e1f5ff
    style WFTemplate fill:#ffe1e1
    style Build fill:#e1ffe1
```

**Diagram: CI/CD Pipeline Flow in Argo Workflows**

This architecture shows how workflows are triggered and defined through templates. The `Workflow` CRD represents a pipeline instance, while `WorkflowTemplate` and `ClusterWorkflowTemplate` provide reusable definitions across the cluster.

**Sources:** [README.md:13-30](), [examples/ci.yaml:1-52](), [examples/influxdb-ci.yaml:1-45]()

## Event-Driven CI/CD Triggers

```mermaid
graph LR
    subgraph "External Events"
        GitPush["Git Push Event"]
        GitPR["Pull Request"]
        DockerRegistry["Container Registry<br/>base image update"]
        Schedule["Cron Schedule"]
    end
    
    subgraph "Argo Events Components"
        EventSource["EventSource<br/>webhook/calendar/resource"]
        Sensor["Sensor<br/>event processing"]
        Trigger["WorkflowTrigger<br/>submit workflow"]
    end
    
    subgraph "Argo Server"
        WorkflowService["WorkflowService API<br/>cmd/argo/commands/common/submit.go"]
        WebhookEndpoint["/api/v1/webhooks"]
    end
    
    subgraph "Workflow Execution"
        WFController["Workflow Controller<br/>Operator logic"]
        WFInstance["Workflow Instance<br/>ci-pipeline-xyz"]
    end
    
    GitPush --> EventSource
    GitPR --> EventSource
    DockerRegistry --> EventSource
    Schedule --> EventSource
    
    EventSource --> Sensor
    Sensor --> Trigger
    
    Trigger --> WorkflowService
    GitPush -.direct webhook.-> WebhookEndpoint
    
    WorkflowService --> WFInstance
    WebhookEndpoint --> WFInstance
    
    WFController --> WFInstance
```

**Diagram: Event-Driven Pipeline Triggering**

Argo Events provides sophisticated event-driven triggering. For simpler scenarios, direct webhooks to the Argo Server can trigger workflows via the `WorkflowService` API, which is also utilized by the CLI for submission [cmd/argo/commands/common/submit.go:1-50]().

**Sources:** [README.md:59-63](), [README.md:119-120](), [cmd/argo/commands/common/submit.go:1-50]()

## Building and Testing Patterns

### Container Image Builds
Argo Workflows supports various build strategies. A common pattern uses `git` artifacts to fetch source code and `volumeClaimTemplates` to provide a persistent workspace for compilers or build tools.

```yaml
# Source: examples/ci.yaml
  templates:
  - name: build-golang-example
    inputs:
      artifacts:
      - name: code
        path: /go/src/github.com/golang/example
        git:
          repo: https://github.com/golang/example.git
          revision: "{{inputs.parameters.revision}}"
    container:
      image: golang:1.8
      command: [sh, -c]
      args: ["go build -v ."]
      volumeMounts:
      - name: workdir
        mountPath: /go
```

**Sources:** [examples/ci.yaml:53-74](), [examples/input-artifact-git.yaml:1-62]()

### Parallel Test Execution
Pipelines often use `withItems` or `DAG` (Directed Acyclic Graph) structures to run tests across multiple environments simultaneously.

```yaml
# Source: examples/ci.yaml
    - - name: test
        template: run-hello
        arguments:
          parameters:
          - name: os-image
            value: "{{item.image}}:{{item.tag}}"
        withItems:
        - { image: 'debian', tag: '9.1' }
        - { image: 'alpine', tag: '3.6' }
        - { image: 'ubuntu', tag: '17.10' }
```

**Sources:** [examples/ci.yaml:42-51](), [examples/influxdb-ci.yaml:101-124]()

## Artifact Management in CI/CD

Artifacts are the primary way to pass data (binaries, test reports, logs) between stages. Argo supports S3, GCS, Git, and HTTP backends.

```mermaid
graph TB
    subgraph "Source Stage"
        GitArtifact["Git Artifact<br/>examples/input-artifact-git.yaml"]
        HTTPArtifact["HTTP Artifact<br/>examples/input-artifact-http.yaml"]
    end
    
    subgraph "Build/Test Stage"
        CompiledBinary["Output Artifact<br/>examples/artifact-passing.yaml"]
        CoverageReport["Output Artifact<br/>examples/influxdb-ci.yaml"]
    end
    
    subgraph "Storage Backend"
        S3["S3 Bucket<br/>examples/input-artifact-s3.yaml"]
        GitRepo["Git Repository"]
        OSS["Alibaba Cloud OSS"]
    end
    
    GitArtifact --> CompiledBinary
    CompiledBinary --> S3
    CoverageReport --> OSS
```

**Diagram: Artifact Flow in CI/CD Pipelines**

**Sources:** [examples/artifact-passing.yaml:1-39](), [examples/input-artifact-s3.yaml:1-48](), [examples/input-artifact-git.yaml:1-62](), [examples/influxdb-ci.yaml:54-71]()

## Deployment Integration

### Argo CD and Rollouts
Argo Workflows often serves as the "CI" part of a "CI/CD" stack, where the final step triggers an Argo CD sync or updates a Git repository to trigger a GitOps deployment.

- **Resource Templates:** Workflows can directly create or update Kubernetes resources (Deployments, Services) using the `resource` template type.
- **HTTP Templates:** Call Argo CD APIs to trigger application synchronization.
- **Git Write-back:** Use a container step to update an image tag in a Helm chart or Kustomize overlay.

**Sources:** [README.md:28-30](), [docs/use-cases/ci-cd.md:1-13]()

## Complex CI Example: InfluxDB Pipeline
The InfluxDB CI example demonstrates a sophisticated real-world pipeline including checkout, parallel builds, unit testing, and end-to-end (e2e) testing using a `daemon` container for the database server.

```mermaid
graph TD
    Checkout["Step: Checkout"]
    Build["Step: Build"]
    Unit["Step: Test-Unit"]
    Cov["Step: Test-Cov"]
    E2E["Step: Test-E2E"]
    Daemon["Daemon: InfluxDB Server"]

    Checkout --> Build
    Checkout --> Unit
    Build --> E2E
    Unit --> Cov
    Daemon -.-> E2E
```

**Diagram: InfluxDB CI Pipeline Structure**

Key features used:
- **Daemon steps:** Running a database in the background for integration tests [examples/influxdb-ci.yaml:192-216]().
- **Artifact dependencies:** Passing the compiled `influxd` binary to the e2e test stage [examples/influxdb-ci.yaml:43-44]().
- **Readiness Probes:** Ensuring the daemon is ready before clients connect [examples/influxdb-ci.yaml:204-209]().

**Sources:** [examples/influxdb-ci.yaml:1-229]()

## Best Practices for CI/CD

1.  **Use WorkflowTemplates:** Store reusable logic in `WorkflowTemplate` or `ClusterWorkflowTemplate` to avoid duplication across projects [README.md:88-88]().
2.  **Clean up Resources:** Use `TTLStrategy` or `PodGC` policies to prevent completed CI pods from cluttering the cluster [README.md:114-114]().
3.  **Volume Management:** Use `volumeClaimTemplates` for large workspaces (e.g., node_modules, maven repo) to ensure performance during the build [examples/ci.yaml:18-25]().
4.  **Security:** Use `accessKeySecret` and `secretKeySecret` for artifact credentials rather than hardcoding them [examples/input-artifact-s3.yaml:39-44]().
5.  **Validation:** Use the JSON schema to validate CI workflow YAMLs during local development or in pre-commit hooks [examples/validator.go:14-81]().

**Sources:** [README.md:83-125](), [examples/ci.yaml:18-25](), [examples/input-artifact-s3.yaml:34-44](), [examples/validator.go:14-81]()

---

# Page: Infrastructure Automation

# Infrastructure Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [README.md](README.md)
- [USERS.md](USERS.md)
- [cmd/argoexec/commands/data.go](cmd/argoexec/commands/data.go)
- [cmd/argoexec/commands/init.go](cmd/argoexec/commands/init.go)
- [cmd/argoexec/commands/resource.go](cmd/argoexec/commands/resource.go)
- [cmd/argoexec/commands/wait.go](cmd/argoexec/commands/wait.go)
- [docs/README.md](docs/README.md)
- [docs/client-libraries.md](docs/client-libraries.md)
- [docs/managed-namespace.md](docs/managed-namespace.md)
- [docs/use-cases/ci-cd.md](docs/use-cases/ci-cd.md)
- [docs/use-cases/data-processing.md](docs/use-cases/data-processing.md)
- [docs/use-cases/infrastructure-automation.md](docs/use-cases/infrastructure-automation.md)
- [docs/use-cases/machine-learning.md](docs/use-cases/machine-learning.md)
- [docs/use-cases/other.md](docs/use-cases/other.md)
- [docs/walk-through/index.md](docs/walk-through/index.md)
- [examples/k8s-orchestration.yaml](examples/k8s-orchestration.yaml)
- [test/e2e/resource_template_test.go](test/e2e/resource_template_test.go)
- [test/e2e/testdata/resource-templates/failed.yaml](test/e2e/testdata/resource-templates/failed.yaml)
- [test/e2e/workflow_test.go](test/e2e/workflow_test.go)
- [workflow/executor/resource.go](workflow/executor/resource.go)
- [workflow/executor/resource_test.go](workflow/executor/resource_test.go)

</details>



## Purpose and Scope

This document describes how Argo Workflows is used for infrastructure automation use cases, including resource provisioning, configuration management, disaster recovery, and operational workflows. It covers the workflow patterns, template types, and integration points that make Argo Workflows suitable for managing infrastructure at scale on Kubernetes.

Argo Workflows is implemented as a Kubernetes CRD [README.md:16-16](), allowing it to orchestrate parallel jobs natively on Kubernetes [README.md:15-15](). It is specifically designed for container-native orchestration without the overhead of legacy VM-based environments [README.md:37-38]().

---

## Infrastructure Automation Patterns

Infrastructure automation with Argo Workflows encompasses several key patterns that leverage the workflow engine's ability to orchestrate parallel jobs, manage dependencies, and handle failures gracefully.

### Resource Provisioning

Workflows can provision cloud resources and Kubernetes resources using the `Resource` template type. The `WorkflowExecutor` handles these via `ExecResource` [workflow/executor/resource.go:36-85](), which executes `kubectl` actions against manifests [workflow/executor/resource.go:37-37]().

### Configuration Management

Infrastructure configuration can be applied and validated through workflows. The executor supports `kubectl` actions like `apply`, `create`, `patch`, and `delete` [cmd/argoexec/commands/resource.go:18-18](). For patching, it supports multiple merge strategies including `strategic`, `json`, and `merge` [workflow/executor/resource.go:135-140]().

### Disaster Recovery and Reliability

Workflows can orchestrate backup and restore operations. Argo provides robust application-level retries. The `ExecResource` function specifically uses `retry.OnError` with `argoerr.IsTransientErr` to handle flaky infrastructure operations [workflow/executor/resource.go:43-51]().

**Sources:**
- [README.md:13-39]()
- [workflow/executor/resource.go:36-174]()
- [cmd/argoexec/commands/resource.go:16-94]()

---

## Workflow Execution Architecture for Infrastructure Tasks

The following diagram maps the natural language "Resource Management" concepts to the "Code Entity Space" within the `argoexec` and `executor` components.

### Infrastructure Execution Data Flow
Title: Resource Template Execution Flow
```mermaid
graph TB
    subgraph "Argo CLI / Controller"
        Cmd["argoexec resource (action)"]
    end

    subgraph "argoexec Command Layer (cmd/argoexec/commands/resource.go)"
        NewResCmd["NewResourceCommand() : line 16"]
        ExecRes["execResource() : line 33"]
    end

    subgraph "Workflow Executor Logic (workflow/executor/resource.go)"
        WE_ExecRes["WorkflowExecutor.ExecResource() : line 36"]
        GetArgs["getKubectlArguments() : line 113"]
        RunKube["runKubectl() : line 46"]
        WaitRes["WaitResource() : line 200"]
    end

    subgraph "External Entities"
        K8sAPI["Kubernetes API Server"]
        Manifest["Manifest File (YAML/JSON)"]
    end

    Cmd --> NewResCmd
    NewResCmd --> ExecRes
    ExecRes --> WE_ExecRes
    WE_ExecRes --> GetArgs
    GetArgs --> Manifest
    WE_ExecRes --> RunKube
    RunKube --> K8sAPI
    ExecRes --> WaitRes
```

**Sources:**
- [cmd/argoexec/commands/resource.go:16-94]()
- [workflow/executor/resource.go:36-200]()

---

## Core Components for Infrastructure Workflows

### Resource Template Handling
The `ResourceTemplate` allows workflows to perform CRUD operations on Kubernetes objects. 

- **Action Support**: Supports `get`, `create`, `apply`, `delete`, and `patch` [cmd/argoexec/commands/resource.go:18-18]().
- **Self-Link Inference**: Since `SelfLink` is deprecated in K8s, the executor uses `inferObjectSelfLink` [workflow/executor/resource.go:87-111]() to construct resource paths like `apis/{group}/{version}/namespaces/{ns}/{plural}/{name}` [workflow/executor/resource.go:107-109]().
- **Condition Matching**: Infrastructure tasks often need to wait for a resource to reach a state (e.g., a Deployment becoming ready). This is handled by `WaitResource` [workflow/executor/resource.go:200-200]() using `SuccessCondition` and `FailureCondition` [workflow/executor/resource.go:202-203]().

### Managed Namespace Operations
For infrastructure automation spanning multiple teams, Argo supports "Managed Namespaces". This allows the controller to operate in a specific namespace without requiring cluster-wide privileges [docs/managed-namespace.md:9-11](). This is configured via the `--managed-namespace` flag [docs/managed-namespace.md:21-22]().

**Sources:**
- [workflow/executor/resource.go:87-203]()
- [cmd/argoexec/commands/resource.go:58-86]()
- [docs/managed-namespace.md:1-30]()

---

## Event-Driven Infrastructure Automation

Argo Workflows integrates with Argo Events to trigger infrastructure automation based on external triggers (e.g., Git commits, cloud pub/sub messages).

### Event-to-Workflow Mapping
Title: Event-Driven Automation Logic
```mermaid
graph LR
    subgraph "External Trigger"
        Webhook["HTTP POST / Webhook"]
    end

    subgraph "Argo Events Logic"
        Sensor["Sensor (Logic)"]
        Trigger["Trigger (Action)"]
    end

    subgraph "Kubernetes Resources"
        EVB["WorkflowEventBinding (CRD)"]
        WFT["WorkflowTemplate (CRD)"]
        WF["Workflow (Instance)"]
    end

    Webhook --> Sensor
    Sensor --> Trigger
    Trigger --> EVB
    EVB -- "matches selector" --> WFT
    WFT -- "submits" --> WF
```

### Automation Triggers
Infrastructure workflows are often triggered by the `WorkflowEventBinding` CRD, which bridges events to `WorkflowTemplates`. This allows for:
- **Parameter Injection**: Mapping event data to workflow arguments.
- **Payload Filtering**: Executing workflows only when specific infrastructure conditions are met.

**Sources:**
- [README.md:59-59]()
- [README.md:119-119]()

---

## Infrastructure Resource Management Details

### The `kubectl` Execution Logic
The executor does not just wrap `kubectl`; it manages the lifecycle of the resource command, including transient error handling.

| Feature | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Retry Logic** | Uses `retry.OnError` with `IsTransientErr` | [workflow/executor/resource.go:43-51]() |
| **Patching** | Supports `strategic`, `json`, and `merge` types | [workflow/executor/resource.go:135-140]() |
| **Manifest Source** | Can load from `manifest` string or `manifestFrom` artifact | [cmd/argoexec/commands/resource.go:64-73]() |
| **Output Capture** | Captures resource state as JSON for parameter extraction | [workflow/executor/resource.go:126-126]() |

### Resource Output Parameters
Infrastructure workflows often need to capture the ID or IP of a created resource.
1. The executor runs the action with `-o json` [workflow/executor/resource.go:170-171]().
2. It parses the result into an `unstructured.Unstructured` object [workflow/executor/resource.go:69-70]().
3. It uses `SaveResourceParameters` to extract specific fields into workflow variables [cmd/argoexec/commands/resource.go:87-87]().

**Sources:**
- [workflow/executor/resource.go:36-174]()
- [cmd/argoexec/commands/resource.go:64-92]()

---

## Security and RBAC for Automation

Infrastructure automation requires careful permission management:
- **Service Accounts**: Workflows can run with specific `serviceAccountName` to limit their footprint [test/e2e/resource_template_test.go:168-171]().
- **Token Automounting**: Can be disabled for higher security [test/e2e/resource_template_test.go:169-169]().
- **Owner References**: Resource templates can set `setOwnerReference: true` so that created infrastructure is garbage collected when the workflow is deleted [test/e2e/resource_template_test.go:34-34]().
- **Executor Context**: The `argoexec wait` command ensures artifacts are saved and cleanup is performed after the main infrastructure container finishes [cmd/argoexec/commands/wait.go:13-39]().

**Sources:**
- [test/e2e/resource_template_test.go:34-171]()
- [cmd/argoexec/commands/wait.go:13-39]()
- [docs/managed-namespace.md:27-30]()

---

# Page: Glossary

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