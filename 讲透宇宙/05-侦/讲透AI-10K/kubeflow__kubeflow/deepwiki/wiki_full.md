# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)

</details>



Kubeflow is the foundation of tools for AI Platforms on Kubernetes [README.md:9-9](). It provides a comprehensive ecosystem of tools for each stage of the AI lifecycle—from experimentation and development to training, tuning, and serving. This repository serves primarily as a **gateway** to Kubeflow subprojects and shared project metadata; actual development occurs within individual subproject repositories [README.md:26-29]().

For detailed architectural information, see [Architecture](#1.1). For release information and roadmaps, see [Roadmap and Releases](#1.2). For contribution guidelines and governance, see [Development Practices](#1.3).

Sources: [README.md:9-29]()

## The Kubeflow Ecosystem

The platform is organized into four distinct categories to ensure a composable, modular, and scalable experience:

*   **Kubeflow Subprojects**: Independently developed tools that form the core functionality [README.md:11-20]().
*   **Kubeflow Community Distribution**: A modular and portable distribution of these subprojects tested to work together [README.md:12-13]().
*   **Kubeflow Ecosystem**: Kubernetes-native projects that integrate with and complement Kubeflow [README.md:13-15]().
*   **Kubeflow Packaged Distributions**: Downstream distributions provided by vendors or specific community packages [README.md:20-21]().

For a deep dive into the modular structure and the topology of subprojects, see [Architecture](#1.1).

Sources: [README.md:11-21]()

### Code Entity Map: Subproject Gateway Structure

```mermaid
graph TD
    subgraph "kubeflow/kubeflow"
        README["README.md"]
        ROADMAP["ROADMAP.md"]
        CONTRIB["CONTRIBUTING.md"]
    end

    subgraph "Subprojects and Ecosystem"
        SUB["Subprojects"]
        ECO["Kubeflow Ecosystem"]
        DIST["Community Distribution"]
    end

    README -->|"links to"| SUB
    README -->|"links to"| ECO
    ROADMAP -->|"tracks via"| SUB
    CONTRIB -->|"guides to"| DIST
```

Sources: [README.md:26-29](), [ROADMAP.md:3-7](), [CONTRIBUTING.md:1-6]()

## Governance and Community

Kubeflow is a community-led project maintained by **Working Groups** under the guidance of the Kubeflow Outreach Committee, Kubeflow Distribution Committee, and Kubeflow Steering Committee [README.md:31-38]().

For details on the ownership model and how to contribute, see [Development Practices](#1.3).

Sources: [README.md:31-41]()

## Roadmap and Release Strategy

Kubeflow follows a federated tracking model. Because each subproject is independent, detailed component-level roadmap items are tracked in the relevant subproject repositories, release issues, milestones, and release notes, as referenced in `ROADMAP.md` [ROADMAP.md:1-7]().

For the current release status and subproject roadmap links, see [Roadmap and Releases](#1.2).

Sources: [ROADMAP.md:1-7]()

## Gateway Configuration and Contribution Entry

As a metadata gateway, this repository uses core documentation files like `README.md`, `ROADMAP.md`, and `CONTRIBUTING.md` to direct contributors and users to the correct subproject repositories and community resources [README.md:26-29](), [CONTRIBUTING.md:1-6]().

### Code Entity Map: Repository Gateway and Guides

```mermaid
graph LR
    subgraph "kubeflow/kubeflow Repository"
        RM["README.md"]
        RD["ROADMAP.md"]
        CO["CONTRIBUTING.md"]
    end

    subgraph "External Resources"
        OFFICIAL["official documentation"]
        COMMUNITY["community guide"]
        TABLES["subproject tables"]
    end

    RM -->|"references"| OFFICIAL
    RD -->|"links via"| TABLES
    CO -->|"directs to"| COMMUNITY
```

Sources: [README.md:23-24](), [ROADMAP.md:7-7](), [CONTRIBUTING.md:6-6]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [README.md](README.md)

</details>



This document details the overall architecture of Kubeflow as a federated, modular platform. Kubeflow is not a single monolithic application, but rather a composable collection of independent subprojects, tools, and Kubernetes-native operators that integrate to provide a comprehensive machine learning lifecycle on Kubernetes [README.md:9-15]().

## Modular Platform Overview

Kubeflow is designed around a composable and portable paradigm. The root repository (`kubeflow/kubeflow`) acts primarily as a metadata gateway and community entry point rather than housing functional component code [README.md:26-30](). 

The architecture is categorized into four main tiers:
1. **Kubeflow Subprojects**: Independently developed components (e.g., `kubeflow/trainer`, `kubeflow/pipelines`, `kubeflow/katib`) that form the core functional units [README.md:20-21]().
2. **Kubeflow Community Distribution**: The reference composition of these subprojects, bundled together for standard platform deployment via `kubeflow/community-distribution` [.github/ISSUE_TEMPLATE/config.yml:75-77]().
3. **Kubeflow Ecosystem**: Third-party or complementary Kubernetes-native projects (such as `kserve/kserve`) that integrate seamlessly with Kubeflow [README.md:13-15]().
4. **Kubeflow Packaged Distributions**: Downstream distributions curated and packaged by vendors and cloud providers [README.md:20-21]().

Sources: [README.md:9-24](), [README.md:26-30](), [.github/ISSUE_TEMPLATE/config.yml:75-77]()

## Subproject Topology and Code Entity Mapping

The following diagram bridges the natural language concepts of the Kubeflow platform to their corresponding repository and code entity spaces, illustrating how the root gateway routes issues and connects subprojects.

### System Topology Diagram
```mermaid
graph TD
    subgraph "Root Gateway [kubeflow/kubeflow]"
        README["README.md"]
        ISSUE_CFG[".github/ISSUE_TEMPLATE/config.yml"]
    end

    subgraph "UI & Platform Subprojects"
        DASH["kubeflow/dashboard"]
        PROF["ProfileController"]
        NOTE["kubeflow/notebooks"]
    end

    subgraph "ML Training & Operators"
        TRAIN["kubeflow/trainer"]
        KATIB["kubeflow/katib"]
        MPI["kubeflow/mpi-operator"]
        SPARK["kubeflow/spark-operator"]
    end

    subgraph "ML Lifecycle & Serving"
        PIPE["kubeflow/pipelines"]
        KSERVE["kserve/kserve"]
        HUB["kubeflow/hub"]
        SDK["kubeflow/sdk"]
    end

    subgraph "Distribution Layer"
        DIST["kubeflow/community-distribution"]
    end

    ISSUE_CFG -->|"contact_links"| DASH
    ISSUE_CFG -->|"contact_links"| TRAIN
    ISSUE_CFG -->|"contact_links"| KATIB
    ISSUE_CFG -->|"contact_links"| PIPE
    ISSUE_CFG -->|"contact_links"| KSERVE
    
    DASH --- PROF
    TRAIN --- MPI
    TRAIN --- SPARK
    DIST -->|"bundles"| DASH
    DIST -->|"bundles"| TRAIN
    DIST -->|"bundles"| PIPE
```
Sources: [README.md:1-41](), [.github/ISSUE_TEMPLATE/config.yml:1-77]()

## Implementation: Metadata Gateway & Issue Routing

The root repository implements its gateway role by configuring `.github/ISSUE_TEMPLATE/config.yml`, which explicitly disables blank issues and directs users and contributors to specific subproject repositories where development and issue tracking occur [.github/ISSUE_TEMPLATE/config.yml:1-77]().

### Subproject Repository Routing Table
| Subproject / Component | Repository Target | Role in Architecture |
| :--- | :--- | :--- |
| Central Dashboard | `kubeflow/dashboard` [.github/ISSUE_TEMPLATE/config.yml:68]() | Main web UI and platform entry point |
| Profile Controller | `kubeflow/dashboard` [.github/ISSUE_TEMPLATE/config.yml:72]() | Multi-user namespace isolation and RBAC management |
| Kubeflow Trainer | `kubeflow/trainer` [.github/ISSUE_TEMPLATE/config.yml:64]() | Distributed training orchestration |
| Kubeflow Pipelines | `kubeflow/pipelines` [.github/ISSUE_TEMPLATE/config.yml:48]() | Graph-based ML workflow orchestration |
| Katib | `kubeflow/katib` [.github/ISSUE_TEMPLATE/config.yml:20]() | Hyperparameter tuning and AutoML |
| KServe | `kserve/kserve` [.github/ISSUE_TEMPLATE/config.yml:16]() | Standardized model serving on Kubernetes |
| Hub (Model Registry) | `kubeflow/hub` [.github/ISSUE_TEMPLATE/config.yml:28]() | Central repository for model versioning and artifacts |
| SDK | `kubeflow/sdk` [.github/ISSUE_TEMPLATE/config.yml:52]() | Programmatic Python client interfaces |
| Community Distribution | `kubeflow/community-distribution` [.github/ISSUE_TEMPLATE/config.yml:76]() | Reference deployment manifests and composition |

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-77](), [README.md:26-30]()

## Federated Governance Architecture

Governance in Kubeflow mirrors its federated code structure. Oversight is split between cross-project committees and domain-specific working groups.

### Governance to Code Entity Mapping
```mermaid
graph LR
    subgraph "Governance Bodies"
        KSC["Steering Committee"]
        KDC["Distribution Committee"]
        KOC["Outreach Committee"]
    end

    subgraph "Code Entity Space"
        ROOT_OWNERS["/OWNERS"]
        SUB_OWNERS["subproject/OWNERS"]
        DIST_REPO["kubeflow/community-distribution"]
    end

    KSC -->|"Supervises"| ROOT_OWNERS
    KDC -->|"Maintains Standards"| DIST_REPO
    KOC -->|"Manages Community"| README["README.md"]
    ROOT_OWNERS -->|"Delegates Authority"| SUB_OWNERS
```
Sources: [README.md:31-41]()

## Key Subproject Implementation Summary

*   **Training and Orchestration**: Custom Resource Definitions (CRDs) manage distributed jobs via `kubeflow/trainer`, `kubeflow/mpi-operator`, and `kubeflow/spark-operator` [.github/ISSUE_TEMPLATE/config.yml:39-41,55-57,63-65]().
*   **Workflow Pipelines**: `kubeflow/pipelines` executes complex computational DAGs for data ingestion, training, and evaluation [.github/ISSUE_TEMPLATE/config.yml:47-49]().
*   **Serving and Registry**: `kserve/kserve` and `kubeflow/hub` provide inference endpoints, model scaling, and registry metadata tracking [.github/ISSUE_TEMPLATE/config.yml:15-18,27-30]().

Sources: [README.md:9-25](), [.github/ISSUE_TEMPLATE/config.yml:1-77]()

---

# Page: Roadmap and Releases

# Roadmap and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)

</details>



## Purpose and Scope

Kubeflow is a federated platform composed of independently developed subprojects [ROADMAP.md:1-3](). This page documents the release cadence and the federated roadmap strategy. Because Kubeflow functions as a modular ecosystem rather than a monolithic application, roadmap items, release issues, and milestones are maintained at the subproject level [ROADMAP.md:3-5](). This repository (`kubeflow/kubeflow`) serves as a metadata gateway to these distributed efforts.

Sources: [ROADMAP.md:1-5]()

## Federated Tracking Model

Kubeflow utilizes a decentralized tracking model [ROADMAP.md:3-5](). While the community coordinates on a shared "Community Distribution" release (e.g., v1.9, v1.10), the technical details and schedules for individual components are managed within their respective repositories.

### Roadmap and Milestone Data Flow

The following diagram illustrates how individual subproject roadmaps and release issues aggregate into the broader Kubeflow vision.

**Subproject Roadmap Aggregation**
```mermaid
graph TD
    subgraph "Subproject Code Entity Space"
        TRAINER["kubeflow/trainer"]
        KATIB["kubeflow/katib"]
        KFP["kubeflow/pipelines"]
        KSERVE["kserve/kserve"]
        DASH["kubeflow/dashboard"]
    end

    subgraph "Tracking Entities"
        TR_ROADMAP["ROADMAP.md / Release Issues"]
        KA_ROADMAP["Milestones / Issues"]
        KP_ROADMAP["GitHub Projects"]
    end

    TRAINER --> TR_ROADMAP
    KATIB --> KA_ROADMAP
    KFP --> KP_ROADMAP

    subgraph "Meta-Repository Space"
        ROOT_ROADMAP["kubeflow/kubeflow/ROADMAP.md"]
        DOCS_TABLES["kubeflow.org/docs Tables"]
    end

    TR_ROADMAP -- "Linked in" --> ROOT_ROADMAP
    KA_ROADMAP -- "Linked in" --> ROOT_ROADMAP
    KP_ROADMAP -- "Linked in" --> ROOT_ROADMAP
    
    ROOT_ROADMAP -- "References" --> DOCS_TABLES
```
Sources: [ROADMAP.md:1-7]()

## Release Cadence and Strategy

The project aims for a structured release schedule where each major release synchronizes the versions of subprojects to ensure compatibility and a unified installation experience [ROADMAP.md:3-5]().

### Subproject Mapping

Detailed component-level roadmap items are tracked in the relevant subproject repositories [ROADMAP.md:3-5](). The official documentation provides a mapping of these subprojects to their respective repositories and roadmap links [ROADMAP.md:7]().

| Entity | Role in Roadmap | Reference Location |
| :--- | :--- | :--- |
| **Subproject Repositories** | Feature tracking, bug fixes, and milestones [ROADMAP.md:3-5]() | Individual repo `ROADMAP.md` or GitHub Issues |
| **Release Issues** | Coordination of subproject inclusion in a KF release [ROADMAP.md:3-5]() | Subproject Issue Trackers |
| **Meta-Roadmap** | High-level pointers to subproject roadmaps [ROADMAP.md:7]() | [ROADMAP.md:7]() |

**Mapping Roadmap Links to Code Entities**
```mermaid
flowchart LR
    A["User/Contributor"] -- "Consults" --> B["kubeflow/kubeflow/ROADMAP.md"]
    B -- "Redirects to" --> C["kubeflow.org/docs Subproject Tables"]
    
    subgraph "Subproject Entities"
        C -- "Link" --> D["kubeflow/trainer/ROADMAP.md"]
        C -- "Link" --> E["kubeflow/katib/milestones"]
        C -- "Link" --> F["kubeflow/pipelines/issues"]
    end
```
Sources: [ROADMAP.md:3-7]()

## Key Documentation Links

The `ROADMAP.md` file in the root of this repository is the primary entry point for understanding the current trajectory of the platform [ROADMAP.md:1-7]().

* **Primary Roadmap Entry:** [ROADMAP.md:1-7]()
* **Subproject Table:** The comprehensive list of subprojects, their repositories, and roadmap links is maintained on the official documentation site as referenced in [ROADMAP.md:7]().

Sources: [ROADMAP.md:1-7]()

## Release History and Versioning

Kubeflow follows a structured versioning system where the platform version acts as a manifest of specific subproject versions [ROADMAP.md:3-5]().

```mermaid
flowchart TD
    subgraph "Release Manifest"
        V["Kubeflow Release Version"]
    end

    subgraph "Component Versions"
        V --> C1["Training Operator v1.x"]
        V --> C2["Katib v0.x"]
        V --> C3["Pipelines v2.x"]
        V --> C4["Central Dashboard v1.x"]
    end
```

Sources: [ROADMAP.md:3-5]()

---

# Page: Development Practices

# Development Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/OWNERS](.github/OWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [OWNERS](OWNERS)

</details>



## Purpose and Scope

This document details the development practices, code ownership models, and automated enforcement mechanisms within the `kubeflow/kubeflow` repository and the broader Kubeflow ecosystem. As a meta-repository, this project serves as a gateway for contributions, relying on a hierarchical ownership structure and Prow-based automation to manage the federated nature of Kubeflow subprojects.

Sources: [OWNERS:1-15](), [.github/OWNERS:1-8]()

## Code Ownership Model

Kubeflow utilizes a hierarchical `OWNERS` file system to delegate authority and manage review gates. This ensures that while the project is modular, there is always a clear path for approval.

### OWNERS File Hierarchy

The repository employs a tiered approval system:
*   **Root OWNERS**: Contains backup approvers who have project-wide authority. They intervene if subproject-specific maintainers are unavailable. [OWNERS:1-9]()
*   **Per-Directory OWNERS**: Fine-grained `OWNERS` files exist within specific directories to grant localized authority to subject matter experts. [OWNERS:1-1]()
*   **Specialized OWNERS**: The `.github/` directory has its own set of approvers specifically for managing CI/CD configurations, issue templates, and GitHub-specific automation. [.github/OWNERS:1-3]()

### Role Definitions
*   **Approvers**: Individuals authorized to apply the `/approve` label to Pull Requests, signaling that the code is ready for merge. [OWNERS:3-9]()
*   **Emeritus Approvers**: Former maintainers who have transitioned out of active review roles but are recognized for their historical contributions. [OWNERS:11-15](), [.github/OWNERS:4-8]()

### Approver Structure

| Scope | Approvers | Emeritus |
| :--- | :--- | :--- |
| **Global (Root)** | `andreyvelich`, `chasecadet`, `franciscojavierarceo`, `juliusvonkohout`, `thesuperzapper`, `zijianjoy` | `james-jwu`, `jbottum`, `johnugeorge`, `terrytangyuan` |
| **GitHub Config** | `kimwnasptd`, `thesuperzapper` | `DavidSpek`, `elikatsis`, `StefanoFioravanzo`, `yanniszark` |

Sources: [OWNERS:1-15](), [.github/OWNERS:1-8]()

## Contribution Guidelines

The entry point for all new contributors is the `CONTRIBUTING.md` file, which directs developers to the centralized Kubeflow contributor guide.

### Contribution Flow and Review Gates

Kubeflow uses Prow (a Kubernetes-based CI/CD system) and GitHub bots to enforce development standards. The process from code submission to merge is governed by automated "gates."

### Prow Review Gate Enforcement Workflow
```mermaid
graph TD
    SubmitPR["Pull Request Submission"] --> ProwBot["Prow/GitHub Bot Automation"]
    ProwBot --> LabelCheck["Check /lgtm and /approve labels"]
    ProwBot --> OwnerCheck["Validate against OWNERS hierarchy"]
    
    subgraph ReviewGateEnforcement ["Review Gate Enforcement"]
        OwnerCheck --> ApproverNode["Approver in OWNERS File"]
        ApproverNode --> ApproveCmd["/approve command"]
        ReviewerNode["Reviewer"] --> LGTMCmd["/lgtm command"]
    end
    
    ApproveCmd --> MergeReady["Merge to Master"]
    LGTMCmd --> MergeReady
    
    style SubmitPR stroke-dasharray: 5 5
```

Sources: [CONTRIBUTING.md:1-6](), [OWNERS:1-9]()

## Development Automation

The repository relies on structured metadata and bot-driven interactions to manage the scale of the project.

### Prow and Bot Interaction

The Prow bot monitors Pull Requests and matches the files changed against the `OWNERS` file in the relevant directory. 

1.  **PR Initialization**: When a PR is opened, the bot identifies the necessary approvers based on the file paths.
2.  **Review Phase**: Reviewers provide technical feedback. Once satisfied, they use the `/lgtm` (Looks Good To Me) command.
3.  **Approval Phase**: An approver listed in the specific directory's `OWNERS` file (or a root backup approver) must issue the `/approve` command. [OWNERS:1-9]()
4.  **Merge**: The PR is only merged once both `lgtm` and `approved` labels are present and CI tests pass.

### Repository Metadata Entities

The following diagram maps the natural language concepts of "Ownership" and "Contribution" to the specific files and entities in the codebase.

### Metadata and Code Entity Mapping
```mermaid
graph LR
    subgraph CodeEntitySpace ["Code Entity Space"]
        RootOwners["OWNERS"] 
        GithubOwners[".github/OWNERS"]
        ContribGuide["CONTRIBUTING.md"]
    end

    subgraph LogicAutomation ["Logic & Automation"]
        BackupApprovers["approvers list"]
        EmeritusList["emeritus_approvers list"]
        ReviewGates["Prow Automation"]
    end

    RootOwners -->|"defines"| BackupApprovers
    RootOwners -->|"defines"| EmeritusList
    GithubOwners -->|"restricts"| ReviewGates
    ContribGuide -->|"points to"| ExternalDocs["kubeflow.org/docs/about/contributing/"]
```

Sources: [OWNERS:1-15](), [.github/OWNERS:1-8](), [CONTRIBUTING.md:1-6]()

## Component and Subproject Development

While this repository contains root configuration, most feature development occurs in subproject repositories (e.g., Katib, Pipelines, Trainer). Contributors should follow the subproject-specific guidelines linked in the main contributor guide. [CONTRIBUTING.md:6]()

### Key Development Principles
*   **Fine-grained Ownership**: Developers are encouraged to maintain `OWNERS` files at the deepest possible directory level to prevent bottlenecks at the root level. [OWNERS:1-2]()
*   **Documentation First**: Changes to the core platform or metadata should be accompanied by updates to relevant guides, as linked in the `CONTRIBUTING.md`. [CONTRIBUTING.md:1-6]()

Sources: [OWNERS:1-2](), [CONTRIBUTING.md:1-6]()

---

# Page: Kubeflow Subprojects

# Kubeflow Subprojects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [README.md](README.md)

</details>



This page provides a high-level overview of the independently developed subprojects that collectively form the Kubeflow platform. Kubeflow is not a single monolithic application but a federated ecosystem of specialized tools designed to handle every stage of the AI lifecycle on Kubernetes [README.md:13-15]().

## Modular Development Model

Kubeflow follows a distributed development model where the `kubeflow/kubeflow` meta-repository serves primarily as a metadata gateway and overview portal [README.md:26-28](). Actual code development, issue tracking, and releases occur within individual subproject repositories. This allows each component to maintain its own release cadence and specialized Working Group (WG) focus while remaining composable within the broader Kubeflow Community Distribution [README.md:11-13]().

The following diagram illustrates the relationship between the central gateway and the distributed subproject repositories.

### Subproject Repository Topology
```mermaid
graph TD
    subgraph "MetaRepository"
        [kubeflow/kubeflow]
    end

    subgraph "PlatformUI"
        [kubeflow/dashboard]
        [kubeflow/notebooks]
    end

    subgraph "TrainingOrchestration"
        [kubeflow/trainer]
        [kubeflow/pipelines]
        [kubeflow/mpi-operator]
        [kubeflow/spark-operator]
    end

    subgraph "AutoMLServing"
        [kubeflow/katib]
        [kserve/kserve]
        [kubeflow/hub]
        [kubeflow/sdk]
    end

    [kubeflow/kubeflow] -->|MetadataGateway| [kubeflow/dashboard]
    [kubeflow/kubeflow] -->|MetadataGateway| [kubeflow/trainer]
    [kubeflow/kubeflow] -->|MetadataGateway| [kubeflow/katib]
    [kubeflow/kubeflow] -->|MetadataGateway| [kubeflow/pipelines]
```
Sources: [README.md:26-30](), [.github/ISSUE_TEMPLATE/config.yml:15-61]()

## Subproject Categories

To manage the complexity of the platform, subprojects are grouped into logical categories based on their role in the AI lifecycle.

### Platform and UI Subprojects
These subprojects provide the user-facing interface and administrative foundation of Kubeflow.
*   **Central Dashboard**: The primary web interface for interacting with Kubeflow components (`kubeflow/dashboard`) [.github/ISSUE_TEMPLATE/config.yml:67-69]().
*   **Profile Controller**: Manages multi-user isolation and user namespaces (co-located with the dashboard repository) [.github/ISSUE_TEMPLATE/config.yml:71-73]().
*   **Kubeflow Notebooks**: Provides managed Jupyter, RStudio, and VS Code environments (`kubeflow/notebooks`) [.github/ISSUE_TEMPLATE/config.yml:43-45]().

For details, see [Platform and UI Subprojects](#2.1).

Sources: [README.md:20-21](), [.github/ISSUE_TEMPLATE/config.yml:43-74]()

### ML Training and Orchestration Subprojects
These subprojects focus on the execution of machine learning workloads and the automation of data science pipelines.
*   **Kubeflow Trainer**: The next-generation operator for distributed model training (`kubeflow/trainer`) [.github/ISSUE_TEMPLATE/config.yml:63-65]().
*   **Kubeflow Pipelines (KFP)**: Orchestrates end-to-end ML workflows (`kubeflow/pipelines`) [.github/ISSUE_TEMPLATE/config.yml:47-49]().
*   **Specialized Operators**: Includes the **MPI Operator** (`kubeflow/mpi-operator`) and the **Spark Operator** (`kubeflow/spark-operator`) for specialized distributed computing workloads [.github/ISSUE_TEMPLATE/config.yml:39-42](), [.github/ISSUE_TEMPLATE/config.yml:55-58]().

For details, see [ML Training and Orchestration Subprojects](#2.2).

Sources: [README.md:20-21](), [.github/ISSUE_TEMPLATE/config.yml:39-66]()

### AutoML, Serving, and SDK Subprojects
These subprojects cover advanced model optimization, production deployment, and developer tooling.
*   **Katib**: Handles hyperparameter tuning, neural architecture search, and general AutoML (`kubeflow/katib`) [.github/ISSUE_TEMPLATE/config.yml:19-22]().
*   **KServe**: Provides high-performance, scalable model serving and inference (`kserve/kserve`) [.github/ISSUE_TEMPLATE/config.yml:15-18]().
*   **Kubeflow Hub**: (Formerly Model Registry) Manages model storage, versioning, and metadata (`kubeflow/hub`) [.github/ISSUE_TEMPLATE/config.yml:27-30]().
*   **Kubeflow SDK**: The Python client library for programmatic interaction with the platform (`kubeflow/sdk`) [.github/ISSUE_TEMPLATE/config.yml:51-54]().
*   **Extensions and Integrations**: Includes MLflow integration (`kubeflow/mlflow-integration`) and MCP server implementations (`kubeflow/mcp-server`) [.github/ISSUE_TEMPLATE/config.yml:31-38]().

For details, see [AutoML, Serving, and SDK Subprojects](#2.3).

Sources: [README.md:20-21](), [.github/ISSUE_TEMPLATE/config.yml:15-38](), [.github/ISSUE_TEMPLATE/config.yml:51-54]()

## Integration and Issue Routing

Because development is decentralized, the Kubeflow project uses a structured routing system defined in `.github/ISSUE_TEMPLATE/config.yml` to direct user issues to the appropriate subproject repository trackers.

### Issue Routing Configuration
```mermaid
graph LR
    [config_yml] -->|DashboardProfile| [kubeflow/dashboard]
    [config_yml] -->|Training| [kubeflow/trainer]
    [config_yml] -->|Inference| [kserve/kserve]
    [config_yml] -->|Pipelines| [kubeflow/pipelines]
    [config_yml] -->|AutoML| [kubeflow/katib]
    [config_yml] -->|ModelRegistry| [kubeflow/hub]
```
Sources: [.github/ISSUE_TEMPLATE/config.yml:1-77]()

| Subproject | Repository Path | Issue Tracker |
| :--- | :--- | :--- |
| **Central Dashboard** | `kubeflow/dashboard` | [.github/ISSUE_TEMPLATE/config.yml:67-69]() |
| **Profile Controller** | `kubeflow/dashboard` | [.github/ISSUE_TEMPLATE/config.yml:71-73]() |
| **Notebooks** | `kubeflow/notebooks` | [.github/ISSUE_TEMPLATE/config.yml:43-45]() |
| **Trainer** | `kubeflow/trainer` | [.github/ISSUE_TEMPLATE/config.yml:63-65]() |
| **Pipelines** | `kubeflow/pipelines` | [.github/ISSUE_TEMPLATE/config.yml:47-49]() |
| **Katib** | `kubeflow/katib` | [.github/ISSUE_TEMPLATE/config.yml:19-21]() |
| **KServe** | `kserve/kserve` | [.github/ISSUE_TEMPLATE/config.yml:15-17]() |
| **Hub / Model Registry** | `kubeflow/hub` | [.github/ISSUE_TEMPLATE/config.yml:27-29]() |
| **MLflow Integration** | `kubeflow/mlflow-integration` | [.github/ISSUE_TEMPLATE/config.yml:31-33]() |
| **SDK** | `kubeflow/sdk` | [.github/ISSUE_TEMPLATE/config.yml:51-53]() |

Sources: [README.md:26-30](), [.github/ISSUE_TEMPLATE/config.yml:1-77]()

---

# Page: Platform and UI Subprojects

# Platform and UI Subprojects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/OWNERS](.github/OWNERS)

</details>



This page details the user-facing and platform management subprojects of Kubeflow. These components provide the visual interface, multi-tenancy foundation, and interactive notebook management for the entire platform [.github/ISSUE_TEMPLATE/config.yml:43-74]().

## Distributed Subproject Model

Kubeflow development is decentralized across specialized repositories. The root repository acts as a metadata gateway, while the functional code for the UI and platform resides in independent upstream repositories [.github/ISSUE_TEMPLATE/config.yml:43-74]().

| Subproject | Repository | Primary Role |
|------------|------------|--------------|
| **Central Dashboard** | `kubeflow/dashboard` | Main UI entry point and sidebar navigation. [.github/ISSUE_TEMPLATE/config.yml:67-70]() |
| **Profile Controller** | `kubeflow/dashboard` | Multi-tenancy and User Profile management. [.github/ISSUE_TEMPLATE/config.yml:71-74]() |
| **Kubeflow Notebooks** | `kubeflow/notebooks` | Management of interactive development environments. [.github/ISSUE_TEMPLATE/config.yml:43-45]() |

Sources:
- [.github/ISSUE_TEMPLATE/config.yml:43-45]()
- [.github/ISSUE_TEMPLATE/config.yml:67-74]()

## Central Dashboard and Profile Controller

The Central Dashboard (`kubeflow/dashboard`) serves as the hub for the Kubeflow user experience, aggregating views from other subprojects into a unified interface. Co-located with the dashboard is the **Profile Controller**, which manages the lifecycle of `Profile` Custom Resources (CRs) to enforce multi-tenancy [.github/ISSUE_TEMPLATE/config.yml:67-74]().

### Data Flow and Multi-tenancy

The Profile Controller is responsible for creating Kubernetes namespaces and associated RBAC for users, while the Dashboard queries these profiles to determine access control.

Title: Central Dashboard and Profile Controller Architecture
```mermaid
graph TD
    subgraph "kubeflow/dashboard"
        CD["CentralDashboardUI"]
        PC["ProfileControllerBackend"]
    end

    subgraph "KubernetesCluster"
        CR["ProfileCustomResource"]
        NS["UserNamespace"]
        RBAC["RoleBindingsAndQuotas"]
    end

    subgraph "UpstreamSubprojects"
        KFP["PipelinesUI"]
        KTB["KatibUI"]
    end

    CD -- "Queries" --> CR
    PC -- "Watches" --> CR
    PC -- "Reconciles" --> NS
    PC -- "Applies" --> RBAC
    CD -- "IFramesAndProxies" --> KFP
    CD -- "IFramesAndProxies" --> KTB
```

Sources:
- [.github/ISSUE_TEMPLATE/config.yml:67-74]()

## Kubeflow Notebooks

Kubeflow Notebooks (`kubeflow/notebooks`) provides a web interface for managing interactive development environments. This subproject handles the creation of `Notebook` resources, which are subsequently reconciled by the Notebook Controller into Kubernetes `StatefulSets` [.github/ISSUE_TEMPLATE/config.yml:43-45]().

### Notebook Lifecycle Architecture

The following diagram maps the UI interaction to the underlying code entities and controllers managed within the `kubeflow/notebooks` subproject.

Title: Kubeflow Notebooks Lifecycle Architecture
```mermaid
flowchart TD
    subgraph "kubeflow/notebooks"
        JWA["JupyterWebAppAngular"]
        Form["NotebookFormPageComponent"]
        Service["NotebookServiceAPI"]
    end

    subgraph "KubernetesControlPlane"
        API["K8sAPIServer"]
        NC["NotebookControllerReconciler"]
    end

    subgraph "DataEntities"
        NB_CR["NotebookCustomResource"]
        STS["StatefulSetEntity"]
        PVC["PersistentVolumeClaimEntity"]
    end

    JWA -- "SubmitForm" --> Form
    Form -- "POST /api/namespaces/{ns}/notebooks" --> Service
    Service -- "Create" --> API
    API -- "Persists" --> NB_CR
    NC -- "Watches" --> NB_CR
    NC -- "Generates" --> STS
    NC -- "Generates" --> PVC
```

Sources:
- [.github/ISSUE_TEMPLATE/config.yml:43-45]()

## Issue Tracking and Routing

Because the platform layer is split across repositories, Kubeflow uses a centralized routing system in the gateway repository to direct users to the correct issue tracker [.github/ISSUE_TEMPLATE/config.yml:1-77]().

| Component | Issue Repository | Template Route |
|-----------|------------------|----------------|
| Central Dashboard | `kubeflow/dashboard` | `Issues - Kubeflow Platform - Central Dashboard` [.github/ISSUE_TEMPLATE/config.yml:67-70]() |
| Profile Controller | `kubeflow/dashboard` | `Issues - Kubeflow Platform - Profile Controller` [.github/ISSUE_TEMPLATE/config.yml:71-74]() |
| Notebooks | `kubeflow/notebooks` | `Issues - Kubeflow Notebooks` [.github/ISSUE_TEMPLATE/config.yml:43-45]() |

The gateway repository configuration disables blank issues to ensure that platform-specific bugs are reported directly in the upstream repositories where the code resides [.github/ISSUE_TEMPLATE/config.yml:1-1]().

Sources:
- [.github/ISSUE_TEMPLATE/config.yml:1-1]()
- [.github/ISSUE_TEMPLATE/config.yml:43-45]()
- [.github/ISSUE_TEMPLATE/config.yml:67-74]()

---

# Page: ML Training and Orchestration Subprojects

# ML Training and Orchestration Subprojects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [README.md](README.md)

</details>



This page documents the subprojects responsible for distributed machine learning training and workflow orchestration within the Kubeflow ecosystem. These subprojects provide the core execution engines for scalable ML workloads on Kubernetes.

## Purpose and Scope

The ML Training and Orchestration layer extends Kubernetes to handle the specialized requirements of ML workloads. It transitions from general-purpose container orchestration to ML-specific lifecycle management, covering:

- **Distributed Training**: Managing synchronized groups of pods (workers, parameter servers, launchers) for frameworks like PyTorch, TensorFlow, and MPI.
- **Workflow Orchestration**: Defining and executing multi-stage ML pipelines as directed acyclic graphs (DAGs).
- **Big Data Processing**: Integrating Apache Spark for data preprocessing and large-scale analytics.

## Subproject Overview

The following table maps the primary subprojects to their respective repositories and issue trackers:

| Subproject | Repository | Purpose |
|------------|------------|---------|
| **Kubeflow Trainer** | [kubeflow/trainer](https://github.com/kubeflow/trainer) | Unified operator for distributed training (PyTorch, TF, etc.) |
| **Kubeflow Pipelines** | [kubeflow/pipelines](https://github.com/kubeflow/pipelines) | Workflow orchestration and metadata tracking |
| **MPI Operator** | [kubeflow/mpi-operator](https://github.com/kubeflow/mpi-operator) | Support for Message Passing Interface (MPI) workloads |
| **Spark Operator** | [kubeflow/spark-operator](https://github.com/kubeflow/spark-operator) | Management of Apache Spark applications on Kubernetes |

Sources: [.github/ISSUE_TEMPLATE/config.yml:39-65]()

## Kubeflow Trainer (kubeflow/trainer)

Kubeflow Trainer is the evolution of the standalone training operators (formerly `tf-operator`, `pytorch-operator`, etc.). It provides a unified controller to manage distributed training jobs across various frameworks.

### Code-to-Entity Mapping: Trainer Controller

The diagram below illustrates how the `kubeflow/trainer` logic maps to Kubernetes API entities.

```mermaid
graph TD
    subgraph "Kubernetes API Space"
        TJ_CRD["TrainingJob CRD"]
        POD_RES["Pod Resources"]
        SVC_RES["Service Resources"]
    end

    subgraph "Code Entity Space (kubeflow/trainer)"
        CONTROLLER["TrainerController Struct"]
        RECONCILER["Reconcile(Request) Method"]
        SCHEME["Register(Scheme)"]
    end

    TJ_CRD -.->|"Watched by"| CONTROLLER
    CONTROLLER --> RECONCILER
    RECONCILER -->|"Creates/Updates"| POD_RES
    RECONCILER -->|"Configures Networking"| SVC_RES
    SCHEME -->|"Defines GVK for"| TJ_CRD
```

Sources: [.github/ISSUE_TEMPLATE/config.yml:63-65]()

## Kubeflow Pipelines (kubeflow/pipelines)

Kubeflow Pipelines (KFP) is a platform for building and deploying portable, scalable machine learning workflows based on Docker containers.

### Pipeline Execution Data Flow

KFP orchestrates the transition from high-level Python DSL to low-level Kubernetes execution.

```mermaid
graph LR
    subgraph "User Space"
        SDK["KFP SDK (Python)"]
    end

    subgraph "Orchestration Space (kubeflow/pipelines)"
        API["Pipeline API Server"]
        DB["Metadata Store (MySQL/MLMD)"]
        PERSIST["Persistence Agent"]
    end

    subgraph "Execution Space"
        ARGO["Workflow Engine (Argo/Tekton)"]
        PODS["Task Pods"]
    end

    SDK -->|"Upload YAML/Zip"| API
    API -->|"Store Definition"| DB
    API -->|"Trigger Run"| ARGO
    ARGO -->|"Spawn"| PODS
    PERSIST -->|"Watch Status"| PODS
    PERSIST -->|"Update State"| DB
```

Sources: [.github/ISSUE_TEMPLATE/config.yml:47-49]()

## Specialized Operators

### MPI Operator (kubeflow/mpi-operator)
The MPI Operator makes it easy to run all-reduce type distributed training on Kubernetes. It manages the `MPIJob` custom resource, which orchestrates a "Launcher" pod and multiple "Worker" pods, handling the necessary SSH passwordless authentication and hostfile generation automatically.

### Spark Operator (kubeflow/spark-operator)
The Spark Operator manages the lifecycle of `SparkApplication` resources. It automates the submission of Spark jobs using `spark-submit` internally and handles the creation of the Spark Driver and Executor pods, providing native Kubernetes integration for Apache Spark.

### Code-to-Entity Mapping: Operator Infrastructure

```mermaid
graph TD
    subgraph "mpi-operator Codebase"
        MPI_CTRL["MPIJobController"]
        CONFIG_MAP["ConfigMap Generator"]
    end

    subgraph "spark-operator Codebase"
        SPARK_CTRL["SparkApplicationController"]
        SUBMIT["SparkSubmit Wrapper"]
    end

    subgraph "K8s Cluster"
        MPI_CR["MPIJob CR"]
        SPARK_CR["SparkApplication CR"]
        LAUNCHER["Launcher Pod"]
        DRIVER["Driver Pod"]
    end

    MPI_CR -.-> MPI_CTRL
    MPI_CTRL --> LAUNCHER
    MPI_CTRL --> CONFIG_MAP
    SPARK_CR -.-> SPARK_CTRL
    SPARK_CTRL --> SUBMIT
    SUBMIT --> DRIVER
```

Sources: [.github/ISSUE_TEMPLATE/config.yml:39-42](), [.github/ISSUE_TEMPLATE/config.yml:55-58]()

## Integration with the Community Distribution

These subprojects are independently developed but are integrated into the **Kubeflow Community Distribution**. Issues discovered during end-to-end usage of these components within a Kubeflow deployment should be routed to their specific repositories using the GitHub issue configuration.

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-77]()

---

# Page: AutoML, Serving, and SDK Subprojects

# AutoML, Serving, and SDK Subprojects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [README.md](README.md)

</details>



This page documents the specialized subprojects within the Kubeflow ecosystem responsible for automated machine learning (AutoML), model inference (Serving), model lifecycle management (Hub/Model Registry), programmatic interaction (SDK), as well as tracking extensions like MLflow integration and Model Context Protocol (MCP) servers [.github/ISSUE_TEMPLATE/config.yml:15-62](). These subprojects extend core platform capabilities into advanced lifecycle stages.

## Katib: AutoML and Hyperparameter Tuning

**Katib** (`kubeflow/katib`) is the Kubeflow subproject dedicated to automated machine learning [.github/ISSUE_TEMPLATE/config.yml:19-21](). It provides a Kubernetes-native framework for hyperparameter tuning, neural architecture search (NAS), and early stopping experiments.

### Implementation and Architecture
Katib operates via Custom Resource Definitions (CRDs) that manage experiment lifecycles. The core controller manages the `Experiment` resource, which spawns `Suggestions` (using optimization algorithms such as Bayesian Optimization or Random Search) and `Trials` (individual execution runs).

### Data Flow
1.  **Experiment Creation**: A user applies an `Experiment` CRD defining search spaces and objectives.
2.  **Suggestion Generation**: The Katib controller requests parameter combinations from the `Suggestion` service.
3.  **Trial Execution**: The controller creates `Trial` resources that instantiate Kubernetes Jobs or TrainJobs.
4.  **Metric Collection**: Metrics collectors scrape training logs or metrics APIs and report back.

| Component | Responsibility |
| :--- | :--- |
| **Katib Controller** | Orchestrates `Experiment` and `Trial` custom resources. |
| **Suggestion Service** | Computes hyperparameter sets via optimization libraries. |
| **Metrics Collector** | Scrapes logs or APIs for optimization objectives. |

**Sources:**
- [.github/ISSUE_TEMPLATE/config.yml:19-21]()

## KServe: Model Serving and Inference

**KServe** (`kserve/kserve`) provides a scalable, standardized serverless inference platform [.github/ISSUE_TEMPLATE/config.yml:15-17](). It serves as the primary model serving solution across the Kubeflow ecosystem.

### Key Capabilities
KServe abstracts horizontal autoscaling (including scale-to-zero), Istio/Knative networking, and health checking. It implements both V1 legacy prediction protocols and the V2 Open Inference Protocol.

### System Entity Mapping
The diagram below maps natural language components to code-level entities within KServe.

**Diagram: KServe InferenceService Logic**
```mermaid
graph TD
    subgraph "KServeNamespace"
        ISVC["InferenceServiceCRD"]
        KC["KServeControllerManager"]
        
        subgraph "InferenceDataPlane"
            PRD["PredictorPod"]
            EXP["ExplainerPod"]
            TRF["TransformerPod"]
        end
    end

    ISVC -->|Reconcile| KC
    KC -->|Creates| PRD
    KC -->|Optional| EXP
    KC -->|Optional| TRF
    
    PRD -->|Uses| "StorageInitializer"
    "StorageInitializer" -->|Downloads| "ModelArtifacts"
```

**Sources:**
- [.github/ISSUE_TEMPLATE/config.yml:15-17]()

## Kubeflow Hub (formerly Model Registry)

**Kubeflow Hub** (`kubeflow/hub`) manages model metadata, artifacts, and versioning [.github/ISSUE_TEMPLATE/config.yml:27-30](). Transitioning from its former name "Model Registry", Hub tracks registered models, model versions, and artifact storage locations.

### Purpose and Implementation
*   **Registered Models**: Logical groupings of related machine learning models.
*   **Model Versions**: Specific iterations or checkpoints of a model.
*   **Model Artifacts**: Pointers to storage locations (e.g., S3, GCS).

**Sources:**
- [.github/ISSUE_TEMPLATE/config.yml:27-30]()

## Kubeflow SDK

The **Kubeflow SDK** (`kubeflow/sdk`) provides a programmatic interface for engineers and data scientists to interact with Kubeflow components [.github/ISSUE_TEMPLATE/config.yml:51-54]().

### Functionality
The SDK wraps subproject APIs to allow:
1.  **Pipeline Construction**: Defining directed acyclic graphs (DAGs) using Python decorators.
2.  **Experiment Management**: Programmatically interacting with Katib.
3.  **Model Deployment**: Interacting with KServe.

### Programmatic Data Flow
The diagram below maps client-side Python execution to cluster-level Custom Resources and APIs.

**Diagram: SDK to Subproject Communication**
```mermaid
graph LR
    subgraph "ClientEnvironment"
        SDK["KubeflowSDKPythonPackage"]
        NB["JupyterNotebook"]
    end

    subgraph "KubeflowCluster"
        API["KubernetesAPIServer"]
        KPB["PipelinesBackend"]
        KTB["KatibManager"]
        KSV["KServeController"]
    end

    NB --> SDK
    SDK -->|REST/gRPC| KPB
    SDK -->|CustomResourceApply| API
    API -->|Watch/Reconcile| KTB
    API -->|Watch/Reconcile| KSV
```

**Sources:**
- [.github/ISSUE_TEMPLATE/config.yml:51-54]()

## MLflow Integration and MCP Servers

Kubeflow also supports integration packages and Model Context Protocol (MCP) server subprojects to bridge external experiment trackers and specialized servers [.github/ISSUE_TEMPLATE/config.yml:31-38,59-62]().

### MLflow Integration
**MLflow Integration** (`kubeflow/mlflow-integration`) bridges MLflow tracking and model registry workflows with Kubeflow pipelines and training components [.github/ISSUE_TEMPLATE/config.yml:31-34]().

### MCP Servers
The platform maintains specialized Model Context Protocol (MCP) servers, including the core MCP server (`kubeflow/mcp-server`) and the Apache Spark History Server integration (`kubeflow/mcp-apache-spark-history-server`), providing structured context interfaces for cluster services [.github/ISSUE_TEMPLATE/config.yml:35-38,59-62]().

**Sources:**
- [.github/ISSUE_TEMPLATE/config.yml:31-38,59-62]()

## Subproject Issue Routing

Individual subprojects maintain their own issue trackers, coordinated via meta-repository configurations [.github/ISSUE_TEMPLATE/config.yml:15-62]().

| Subproject | Repository | Purpose |
| :--- | :--- | :--- |
| **KServe** | `kserve/kserve` | Model Serving & Inference [.github/ISSUE_TEMPLATE/config.yml:15-17]() |
| **Katib** | `kubeflow/katib` | AutoML & Hyperparameter Tuning [.github/ISSUE_TEMPLATE/config.yml:19-21]() |
| **Hub** | `kubeflow/hub` | Model Registry & Versioning [.github/ISSUE_TEMPLATE/config.yml:27-30]() |
| **SDK** | `kubeflow/sdk` | Python Programmatic Interface [.github/ISSUE_TEMPLATE/config.yml:51-54]() |
| **MLflow Integration** | `kubeflow/mlflow-integration` | MLflow Tracking and Registry Bridges [.github/ISSUE_TEMPLATE/config.yml:31-34]() |
| **MCP Server** | `kubeflow/mcp-server` | Model Context Protocol Server [.github/ISSUE_TEMPLATE/config.yml:35-38]() |

**Sources:**
- [.github/ISSUE_TEMPLATE/config.yml:15-62]()

---

# Page: Community and Governance

# Community and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OWNERS](OWNERS)
- [README.md](README.md)

</details>



The Kubeflow project is a community-led initiative designed to provide a modular and scalable foundation for AI platforms on Kubernetes [README.md:9-13](). Because Kubeflow is composed of multiple independent subprojects, its governance and community structures are designed to facilitate federated development while maintaining a cohesive platform identity.

This page provides a high-level overview of the organizational bodies that oversee the project and the mechanisms used to manage contributions across the ecosystem. For detailed information, see the child pages:
- [Governance Structure](#3.1)
- [Contributing to Kubeflow](#3.2)

## Governance Structure

Kubeflow operates under a multi-tier governance model that separates high-level strategy, ecosystem standards, and day-to-day technical execution. The primary units of development are the Working Groups, which focus on specific functional areas of the platform [README.md:33-34]().

Strategic oversight is provided by three main committees:
*   **Kubeflow Steering Committee:** The top-level governing body responsible for the overall project health and direction [README.md:38-38]().
*   **Kubeflow Distribution Committee:** Oversees the standards and requirements for the Kubeflow Community Distribution to ensure interoperability [README.md:37-37]().
*   **Kubeflow Outreach Committee:** Focuses on community growth, marketing, and user engagement [README.md:36-36]().

Technical authority is codified in `OWNERS` files located throughout the repositories. These files define the individuals authorized to approve changes, with the root `OWNERS` file (`[OWNERS:1-15]()`) serving as a backup for fine-grained files found in specific subdirectories [OWNERS:1-3]().

For details on the roles and responsibilities of these bodies, see [Governance Structure](#3.1).

### Governance Hierarchy and Code Authority

The following diagram illustrates how the natural language governance bodies map to the code-level authority defined in the repository.

**Governance to Code Mapping**
```mermaid
graph TD
    subgraph "Governance Space (Natural Language)"
        KSC["Kubeflow Steering Committee"]
        KDC["Kubeflow Distribution Committee"]
        KOC["Kubeflow Outreach Committee"]
        WG["Working Groups"]
    end

    subgraph "Code Entity Space (kubeflow/kubeflow)"
        ROOT_OWNERS["/OWNERS Root Approvers"]
        SUB_OWNERS[".github/OWNERS"]
    end

    KSC -.->|"Backup Authority"| ROOT_OWNERS
    WG -.->|"Technical Implementation"| SUB_OWNERS
    KDC -.->|"Distribution Standards"| ROOT_OWNERS
    
    ROOT_OWNERS --- ApproverNodes["andreyvelich, chasecadet, etc."]
```
**Sources:** [README.md:33-38](), [OWNERS:1-15]()

## Contributing to Kubeflow

Contributions to Kubeflow are welcomed across all subprojects, ranging from documentation updates to core feature development [README.md:40-41](). Because the project is federated, development primarily happens in individual subproject repositories rather than this meta-repository [README.md:28-29]().

Key elements of the contribution workflow include:
*   **Entry Point:** Official documentation and repository guides direct new contributors on how to engage with the community [README.md:40-41]().
*   **Issue Routing:** The project uses structured issue templates and community channels to direct bug reports and feature requests to the appropriate subproject repository.
*   **Review Process:** Changes are gated by the `OWNERS` file hierarchy, ensuring that domain experts review code within their specific areas of responsibility [OWNERS:1-3]().

For details on the pull request workflow, contribution guidelines, and issue filing, see [Contributing to Kubeflow](#3.2).

### Contributor Workflow and Routing

The following diagram shows how a contributor interacts with the project's metadata and routing systems to engage with the correct subproject.

**Contribution Routing Workflow**
```mermaid
graph LR
    subgraph "Contributor Entry"
        START["New Contributor"] --> GUIDE["README Community Docs"]
        START --> ISSUES["Issue Templates"]
    end

    subgraph "Subproject Repositories"
        TRAINER["kubeflow/trainer"]
        PIPELINES["kubeflow/pipelines"]
        KATIB["kubeflow/katib"]
    end

    subgraph "Review Gates"
        OWNERS_FILE["OWNERS approvers"]
    end

    ISSUES -.->|"Route to Subproject"| TRAINER
    ISSUES -.->|"Route to Subproject"| PIPELINES
    GUIDE -.->|"External Docs"| WEB["kubeflow.org docs"]
    
    TRAINER --- OWNERS_FILE
    PIPELINES --- OWNERS_FILE
    KATIB --- OWNERS_FILE
```
**Sources:** [README.md:28-41](), [OWNERS:1-9]()

***

**Sources:**
* [README.md:9-41]()
* [OWNERS:1-15]()

---

# Page: Governance Structure

# Governance Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/OWNERS](.github/OWNERS)
- [OWNERS](OWNERS)
- [README.md](README.md)

</details>



The purpose and scope of this page is to detail the Kubeflow community governance model, outlining the roles of the Kubeflow Steering Committee, Distribution Committee, Outreach Committee, and Working Groups, and explaining how `OWNERS` files map governance responsibilities to code repositories and CI/CD pipelines.

## Governance Hierarchy

The governance structure is organized into a multi-tier hierarchy where strategic oversight is provided by committees, while day-to-day development and technical decisions are handled by Working Groups.

### 1. Kubeflow Steering Committee (KSC)
The **Kubeflow Steering Committee (KSC)** serves as the top-level governing body for the entire project [README.md:38-38](). It is responsible for the overall health of the project, high-level strategy, and resolving conflicts that cannot be settled at the Working Group level.

### 2. Kubeflow Distribution Committee
The **Kubeflow Distribution Committee** oversees the standards and requirements for the **Kubeflow Community Distribution** [README.md:37-37](). This committee ensures that various packaged versions of Kubeflow maintain consistency, portability, and meet the definition of what constitutes a "Kubeflow Distribution" [README.md:12-15]().

### 3. Kubeflow Outreach Committee
The **Kubeflow Outreach Committee** focuses on community growth, marketing, and ecosystem engagement [README.md:36-36](). Its role is to expand the contributor base and promote Kubeflow adoption through documentation, events, and community advocacy.

### 4. Working Groups (WGs)
**Working Groups** are the primary units of development within Kubeflow [README.md:33-34](). Each WG is responsible for one or more subprojects (e.g., Training, Pipelines, AutoML). They operate with significant autonomy, maintaining their own roadmaps, release cycles, and contributor ladders.

**Sources:**
- [README.md:12-15]()
- [README.md:33-38]()

---

## Technical Governance and Ownership

Kubeflow implements technical governance through a distributed ownership model enforced by `OWNERS` files. This model maps the governance hierarchy directly to the codebase and automated CI/CD workflows.

### OWNERS File Implementation
The repository utilizes a hierarchical approval system. While development is federated across subprojects, this root repository manages shared metadata and project-wide configurations.

| File Path | Role in Governance | Description |
|:---|:---|:---|
| `/OWNERS` | **Global Backup Approvers** | Contains a list of high-level maintainers who act as a fallback for the entire repository [OWNERS:1-9](). |
| `/.github/OWNERS` | **Automation & CI/CD Governance** | Specifically controls changes to GitHub workflows, issue templates, and repository-level automation [/.github/OWNERS:1-3](). |

### Contributor Roles in Code
The governance model defines specific roles within the `OWNERS` files to manage the lifecycle of contributions:

*   **Approvers**: Members with the authority to review and merge pull requests (`andreyvelich`, `chasecadet`, `franciscojavierarceo`, `juliusvonkohout`, `thesuperzapper`, `zijianjoy` in `/OWNERS`) [OWNERS:3-9]().
*   **Emeritus Approvers**: Former maintainers who are no longer active but are recognized for their historical contributions (`james-jwu`, `jbottum`, `johnugeorge`, `terrytangyuan`) [OWNERS:11-15]().

### Mapping Governance to Repository Structure
The following diagram illustrates how the governance bodies interact with the technical implementation of ownership in the Kubeflow ecosystem.

**Governance to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Governance Space"
        KSC["Kubeflow Steering Committee"]
        KDC["Kubeflow Distribution Committee"]
        KOC["Kubeflow Outreach Committee"]
        WGs["Working Groups (WGs)"]
    end

    subgraph "Code Entity Space (Root Repo)"
        RootOwners["/OWNERS (Backup Approvers)"]
        GithubOwners["/.github/OWNERS (CI/CD Governance)"]
        IssueTemplates["/.github/ISSUE_TEMPLATE/"]
    end

    subgraph "Subproject Repositories"
        SubRepo["kubeflow/{subproject}"]
        SubOwners["{subproject}/OWNERS"]
    end

    KSC --> RootOwners
    WGs --> SubOwners
    KDC --> IssueTemplates
    RootOwners -.->|"Backs up"| SubOwners
    GithubOwners --> IssueTemplates
```

**Sources:**
- [OWNERS:1-15]()
- [/.github/OWNERS:1-8]()
- [README.md:28-29]()

---

## Development Workflow and Data Flow

Governance is enforced through the interaction between the `OWNERS` files and the Prow/GitHub bot automation. This ensures that no code enters the ecosystem without being vetted by the appropriate governance body.

**Data Flow: Contribution Approval Process**
```mermaid
sequenceDiagram
    participant C as Contributor
    participant GH as GitHub / Prow Bot
    participant O as OWNERS (Approvers)
    participant WG as Working Group Maintainer

    C->>GH: Submit Pull Request (PR)
    GH->>GH: Scan /OWNERS and sub-directory OWNERS
    GH->>O: Request Review (if root/meta change)
    GH->>WG: Request Review (if subproject logic)
    
    alt Review Approved
        O->>GH: /lgtm and /approve
        GH->>GH: Merge PR
    else Changes Requested
        WG->>C: Feedback / Request Changes
    end
```

### Key Functions of the Ownership Model
1.  **Fine-grained Control**: The project relies on fine-grained `OWNERS` files within sub-directories to delegate authority to specific Working Groups [OWNERS:1-2]().
2.  **Gateway Repository**: This repository (`kubeflow/kubeflow`) acts as a metadata gateway [README.md:28-28](). Governance here focuses on shared assets, such as the `logo/` directory and project-wide documentation.
3.  **Subproject Autonomy**: Actual development happens in individual subproject repositories [README.md:29-29](), where each WG maintains its own independent governance and `OWNERS` hierarchy.

**Sources:**
- [README.md:26-30]()
- [OWNERS:1-2]()
- [/.github/OWNERS:1-3]()

---

# Page: Contributing to Kubeflow

# Contributing to Kubeflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page details the technical workflows, governance mechanisms, and issue routing systems that facilitate contributions to the Kubeflow project. As a federated project, Kubeflow relies on a distributed contribution model where the root `kubeflow/kubeflow` repository serves as a gateway to specialized subproject repositories.

Sources: [CONTRIBUTING.md:1-6](), [/.github/ISSUE_TEMPLATE/config.yml:1-77]()

## Contributor Entry Point

The primary entry point for new contributors is the `CONTRIBUTING.md` file located at the root of the repository [CONTRIBUTING.md:1-6](). This document directs contributors to the comprehensive external [Kubeflow Contributor Guide](https://www.kubeflow.org/docs/about/contributing/), which contains detailed community standards, setup instructions, and development practices [CONTRIBUTING.md:6-6]().

Sources: [CONTRIBUTING.md:1-6]()

## Pull Request Workflow and Code Ownership

Kubeflow utilizes a hierarchical ownership model to manage code reviews and merge permissions. This system is enforced via `OWNERS` files, which are processed by Prow/GitHub bot automation to gate pull requests.

### OWNERS File Hierarchy
The root `OWNERS` file defines the top-level backup approvers for the repository [OWNERS:1-9](). The project's philosophy is to minimize reliance on root-level approvers in favor of fine-grained ownership within subdirectories or specific subproject repositories [OWNERS:1-2]().

*   **Approvers**: Users listed in the `approvers` block have the authority to provide the `/approve` label on Pull Requests, which is a prerequisite for merging [OWNERS:3-9]().
*   **Emeritus Approvers**: This section tracks former maintainers who are no longer active in the day-to-day approval process [OWNERS:11-15]().

### Workflow Data Flow
The following diagram illustrates how a contribution moves from a local environment through the ownership gates.

**Contribution and Approval Pipeline**
```mermaid
graph TD
    subgraph "Contributor Space"
        A["Local Development"] --> B["Fork & Branch"]
        B --> C["Pull Request (PR)"]
    end

    subgraph "Automation & Review (GitHub/Prow)"
        C --> D{"Bot Checks"}
        D -- "Lint/Test" --> E["Reviewers Assigned"]
        E -- "/lgtm" --> F{"OWNERS Gate"}
        F -- "/approve" --> G["Merge to Main"]
    end

    subgraph "Code Entity Space"
        F -. "Reference" .-> H["OWNERS File"]
        H -. "Backup Approvers" .-> I["approvers: [andreyvelich, ...]"]
    end
```
Sources: [OWNERS:1-15](), [CONTRIBUTING.md:1-6]()

## Issue Routing System

To maintain a clean issue tracker and ensure bugs or feature requests reach the correct maintainers, the `kubeflow/kubeflow` repository implements a strict routing policy via the GitHub Issue Template configuration in `/.github/ISSUE_TEMPLATE/config.yml` [/.github/ISSUE_TEMPLATE/config.yml:1-77]().

### Template Configuration
The repository disables blank issues (`blank_issues_enabled: false`) to prevent unformatted or misdirected reports [/.github/ISSUE_TEMPLATE/config.yml:1-1](). Instead, it provides a curated list of `contact_links` that direct users to the appropriate subproject repository [/.github/ISSUE_TEMPLATE/config.yml:2-77]().

### Subproject Routing Map
The following table maps Kubeflow components to their respective issue trackers as defined in the configuration:

| Component | Target Repository URL | Configuration Reference |
| :--- | :--- | :--- |
| **Community & Governance** | `https://github.com/kubeflow/community/issues` | [/.github/ISSUE_TEMPLATE/config.yml:11-13]() |
| **KServe** | `https://github.com/kserve/kserve/issues` | [/.github/ISSUE_TEMPLATE/config.yml:15-17]() |
| **Katib** | `https://github.com/kubeflow/katib/issues` | [/.github/ISSUE_TEMPLATE/config.yml:19-21]() |
| **Kale** | `https://github.com/kubeflow/kale/issues` | [/.github/ISSUE_TEMPLATE/config.yml:23-25]() |
| **Hub (Model Registry)** | `https://github.com/kubeflow/hub/issues` | [/.github/ISSUE_TEMPLATE/config.yml:27-29]() |
| **MLflow Integration** | `https://github.com/kubeflow/mlflow-integration/issues` | [/.github/ISSUE_TEMPLATE/config.yml:31-33]() |
| **MCP Server** | `https://github.com/kubeflow/mcp-server/issues` | [/.github/ISSUE_TEMPLATE/config.yml:35-37]() |
| **MPI Operator** | `https://github.com/kubeflow/mpi-operator/issues` | [/.github/ISSUE_TEMPLATE/config.yml:39-41]() |
| **Notebooks** | `https://github.com/kubeflow/notebooks/issues` | [/.github/ISSUE_TEMPLATE/config.yml:43-45]() |
| **Pipelines** | `https://github.com/kubeflow/pipelines/issues` | [/.github/ISSUE_TEMPLATE/config.yml:47-49]() |
| **SDK** | `https://github.com/kubeflow/sdk/issues` | [/.github/ISSUE_TEMPLATE/config.yml:51-53]() |
| **Spark Operator** | `https://github.com/kubeflow/spark-operator/issues` | [/.github/ISSUE_TEMPLATE/config.yml:55-57]() |
| **MCP Apache Spark History Server** | `https://github.com/kubeflow/mcp-apache-spark-history-server/issues` | [/.github/ISSUE_TEMPLATE/config.yml:59-61]() |
| **Trainer** | `https://github.com/kubeflow/trainer/issues` | [/.github/ISSUE_TEMPLATE/config.yml:63-65]() |
| **Central Dashboard** | `https://github.com/kubeflow/dashboard/issues` | [/.github/ISSUE_TEMPLATE/config.yml:67-69]() |
| **Profile Controller** | `https://github.com/kubeflow/dashboard/issues` | [/.github/ISSUE_TEMPLATE/config.yml:71-73]() |
| **Community Distribution** | `https://github.com/kubeflow/community-distribution/issues` | [/.github/ISSUE_TEMPLATE/config.yml:75-77]() |

**Issue Routing Logic**
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["Contributor/User"] -- "Wants to file bug" --> UI["GitHub New Issue UI"]
    end

    subgraph "Code Entity Space: .github/ISSUE_TEMPLATE/config.yml"
        UI -- "Blocked" --> Blank["blank_issues_enabled: false"]
        UI -- "Selection" --> Links["contact_links"]
        
        Links -- "Training Bug" --> Trainer["kubeflow/trainer"]
        Links -- "UI Bug" --> Dash["kubeflow/dashboard"]
        Links -- "Workflow Bug" --> Pipe["kubeflow/pipelines"]
        Links -- "Governance" --> Comm["kubeflow/community"]
    end

    Trainer --> Target1["https://github.com/kubeflow/trainer/issues"]
    Dash --> Target2["https://github.com/kubeflow/dashboard/issues"]
    Pipe --> Target3["https://github.com/kubeflow/pipelines/issues"]
    Comm --> Target4["https://github.com/kubeflow/community/issues"]
```
Sources: [/.github/ISSUE_TEMPLATE/config.yml:1-77]()

## Community Engagement
Beyond code contributions, the project provides links for documentation and community interaction:
*   **Documentation**: Redirects to the official site [/.github/ISSUE_TEMPLATE/config.yml:3-5]().
*   **Slack**: Provides channels for real-time collaboration [/.github/ISSUE_TEMPLATE/config.yml:7-9]().
*   **Governance**: Issues related to community structure are routed to the `kubeflow/community` repository [/.github/ISSUE_TEMPLATE/config.yml:11-13]().

Sources: [/.github/ISSUE_TEMPLATE/config.yml:1-77](), [CONTRIBUTING.md:1-6](), [OWNERS:1-15]()

---

# Page: Repository Assets and Metadata

# Repository Assets and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [logo/icon.svg](logo/icon.svg)

</details>



This page provides an overview of the non-code assets and repository-level configuration files maintained within the Kubeflow meta-repository. While the repository primarily serves as a gateway for the ecosystem, it houses critical branding identity files and the configuration necessary for cross-project governance and version control.

## Branding and Logo Assets

The Kubeflow project maintains a consistent visual identity through a set of SVG assets located in the `logo/` directory. These assets define the project's color palette and geometric iconography. The primary colors utilized in these vectors include:
*   **Primary Blue:** `#4279f4` [logo/horizontal.svg:4]()
*   **Deep Blue:** `#0028aa` [logo/horizontal.svg:5]()
*   **Accent Blues:** `#014bd1`, `#bedcff`, `#6ca1ff`, and `#a1c3ff` [logo/horizontal.svg:6-9]()

The repository includes primary variants such as `icon.svg` to accommodate different layout requirements and geometric "K" marks [logo/icon.svg:1-13]().

For details on usage guidelines and technical specifications, see [Branding and Logo Assets](#4.1).

Sources:
* [logo/horizontal.svg:1-15]()
* [logo/icon.svg:1-13]()
* [logo/stacked.svg:1-15]()

## Repository Configuration

As a meta-repository, this project contains configuration files that govern how the repository is managed, licensed, and protected.

### Version Control and IDE Metadata
The `.gitignore` file is configured to exclude local development artifacts, ensuring that environment-specific files do not enter the version control system. This includes:
*   **IDE Configuration:** `.vscode/` and `.idea/` [.gitignore:2-3]()
*   **Temporary Files:** Vim swap files (`*.swp`, `*.swo`) and macOS metadata (`.DS_Store`) [.gitignore:4-9]()

### Licensing and Governance
The project is distributed under the **Apache License 2.0**, as defined in the root `LICENSE` file [LICENSE:2-4](). Governance is further supported by the `.github/` directory, which contains the `OWNERS` file for permission management and issue templates designed to route technical reports to the appropriate subproject repositories.

For details on repository settings and governance files, see [Repository Configuration](#4.2).

Sources:
* [.gitignore:1-9]()
* [LICENSE:1-126]()

## Asset and Configuration Mapping

The following diagrams illustrate how the physical files in the repository correspond to the project's branding and operational metadata.

### Visual Identity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        B1["PrimaryBrandColor"]
        B2["SecondaryBrandColor"]
        V1["WideLayoutLogo"]
        V2["SquareProfileIcon"]
        V3["VerticalStackedLogo"]
    end

    subgraph CodeEntitySpace
        C1["fill4279f4"]
        C2["fill0028aa"]
        F1["horizontal.svg"]
        F2["icon.svg"]
        F3["stacked.svg"]
    end

    F1 --> V1
    F2 --> V2
    F3 --> V3
    C1 --> B1
    C2 --> B2
    F1 --> C1
    F1 --> C2
```
Sources:
* [logo/horizontal.svg:4-13]()
* [logo/icon.svg:5-6]()
* [logo/stacked.svg:5-6]()

### Repository Metadata Structure
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        M1["ProjectLicensing"]
        M2["DeveloperEnvironmentExclusions"]
        M3["IssueRoutingLogic"]
        M4["AccessControl"]
    end

    subgraph CodeEntitySpace
        E1["LICENSE"]
        E2[".gitignore"]
        E3[".github/ISSUE_TEMPLATE/config.yml"]
        E4[".github/OWNERS"]
    end

    E1 --> M1
    E2 --> M2
    E3 --> M3
    E4 --> M4
```
Sources:
* [LICENSE:2-6]()
* [.gitignore:1-9]()

---

# Page: Branding and Logo Assets

# Branding and Logo Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logo/horizontal.svg](logo/horizontal.svg)
- [logo/icon.svg](logo/icon.svg)
- [logo/stacked.svg](logo/stacked.svg)

</details>



This page documents the visual identity assets of the Kubeflow project. These assets are centrally maintained in the `logo/` directory of the root repository to ensure brand consistency across all subprojects, documentation, and community distributions.

## Visual Identity Overview

The Kubeflow branding is defined by a geometric icon composed of multiple polygons and specific vector typography. The assets are provided in Scalable Vector Graphics (SVG) format to support high-fidelity scaling across different resolutions and media types.

### Primary Color Palette

The Kubeflow identity utilizes a blue-centric color palette. The following hex codes are defined within the SVG paths:

| Color Role | Hex Code | Implementation Context |
|:---|:---|:---|
| **Primary Blue** | `#4279f4` | Main icon body and "Kube" text [logo/horizontal.svg:4,12](), [logo/stacked.svg:5,11]() |
| **Deep Blue** | `#0028aa` | Icon base and "flow" text [logo/horizontal.svg:5,13](), [logo/stacked.svg:6,12]() |
| **Mid Blue** | `#014bd1` | Side polygon shading [logo/icon.svg:7](), [logo/stacked.svg:7]() |
| **Accent Blue (Light)** | `#bedcff` | Top-left accent polygon [logo/icon.svg:8](), [logo/stacked.svg:8]() |
| **Accent Blue (Medium)** | `#6ca1ff` | Bottom-left accent polygon [logo/icon.svg:9](), [logo/stacked.svg:9]() |
| **Accent Blue (Sky)** | `#a1c3ff` | Top-right accent polygon [logo/icon.svg:10](), [logo/stacked.svg:10]() |

**Sources:**
- [logo/horizontal.svg:4-13]()
- [logo/icon.svg:5-10]()
- [logo/stacked.svg:5-12]()

---

## Logo Variants

The repository provides three primary layout variants to accommodate different spatial requirements.

### 1. Square Icon (`icon.svg`)
The standalone geometric icon without typography. 
- **Dimensions:** 256x256 pixels [logo/icon.svg:2]()
- **Usage:** Favicons, profile pictures, and compact UI elements where text would be illegible.
- **Structure:** Encapsulated in a `g` element with `data-name="Layer 2"` [logo/icon.svg:3]().

### 2. Horizontal Logo (`horizontal.svg`)
The standard wide-format logo containing the icon on the left and "Kubeflow" typography on the right.
- **Dimensions:** 1280x256 pixels [logo/horizontal.svg:2]()
- **Usage:** Website headers, navigation bars, and presentation slides.
- **Implementation:** The typography is split into two `path` groups:
    - "Kube" segment using `#4279f4` [logo/horizontal.svg:12]()
    - "flow" segment using `#0028aa` [logo/horizontal.svg:13]()

### 3. Stacked Logo (`stacked.svg`)
A vertical arrangement where the icon is positioned above the "Kubeflow" typography.
- **Dimensions:** 256x256 pixels [logo/stacked.svg:2]()
- **Usage:** Social media posts, printed collateral, or center-aligned layouts.
- **Implementation:** Uses a transformation matrix `matrix(.85002 0 0 .85002 10.306 11.309)` to scale the combined assets into the square viewport [logo/stacked.svg:3]().

**Sources:**
- [logo/icon.svg:1-13]()
- [logo/horizontal.svg:1-15]()
- [logo/stacked.svg:1-15]()

---

## Technical Implementation and Structure

The assets are constructed using standard SVG XML. The icon itself is a composite of six distinct paths that create a 3D-effect geometric shape through color layering.

### SVG Asset Composition

The following diagram illustrates the relationship between the SVG files and their internal components, connecting natural language concepts to code-level SVG elements (`icon.svg`, `horizontal.svg`, `stacked.svg`).

**Logo Asset Component Mapping**
```mermaid
graph TD
    subgraph "Files in /logo/"
        ICON["icon.svg"]
        HORIZ["horizontal.svg"]
        STACK["stacked.svg"]
    end

    subgraph "Code Entities (SVG Elements)"
        PATH_ICON["path (Geometric Shapes) [logo/icon.svg:5-10]"]
        PATH_KUBE["path (Kube Text) [logo/horizontal.svg:12]"]
        PATH_FLOW["path (flow Text) [logo/horizontal.svg:13]"]
        TRANSFORM["g transform (Matrix) [logo/stacked.svg:3]"]
    end

    ICON --> PATH_ICON
    HORIZ --> PATH_ICON
    HORIZ --> PATH_KUBE
    HORIZ --> PATH_FLOW
    
    STACK --> TRANSFORM
    TRANSFORM --> PATH_ICON
    TRANSFORM --> PATH_KUBE
    TRANSFORM --> PATH_FLOW
```
**Sources:**
- [logo/icon.svg:3-11]()
- [logo/horizontal.svg:3-14]()
- [logo/stacked.svg:3-12]()

### Typography and Geometry Details

The typography is not rendered as a font-family but as vectorized paths to ensure consistent rendering across all platforms without requiring font installation.

**Visual Element Data Flow**
```mermaid
graph LR
    subgraph "Visual Data Layers"
        SHAPE["Geometric Icon [logo/icon.svg:5]"]
        TXT_L["'Kube' Vector [logo/horizontal.svg:12]"]
        TXT_R["'flow' Vector [logo/horizontal.svg:13]"]
    end

    subgraph "Color Application"
        PRIMARY["#4279f4 (Primary Blue)"]
        DEEP["#0028aa (Deep Blue)"]
    end

    SHAPE --> PRIMARY
    SHAPE --> DEEP
    TXT_L --> PRIMARY
    TXT_R --> DEEP

    subgraph "Final Asset Assembly"
        icon.svg["icon.svg (Shape Only) [logo/icon.svg:2]"]
        horizontal.svg["horizontal.svg (Shape + TXT_L + TXT_R) [logo/horizontal.svg:2]"]
        stacked.svg["stacked.svg (Shape / TXT_L + TXT_R) [logo/stacked.svg:2]"]
    end
```

| Asset File | Transformation Matrix | ViewBox |
|:---|:---|:---|
| `icon.svg` | `matrix(1.2742 0 0 1.2745 -46.441 11.393)` [logo/icon.svg:4]() | `0 0 256 256` [logo/icon.svg:2]() |
| `horizontal.svg` | `matrix(1.5553 0 0 1.5553 -62.492 -17.331)` [logo/horizontal.svg:3]() | `0 0 1280 256` [logo/horizontal.svg:2]() |
| `stacked.svg` | `matrix(.85002 0 0 .85002 10.306 11.309)` [logo/stacked.svg:3]() | `0 0 256 256` [logo/stacked.svg:2]() |

**Sources:**
- [logo/icon.svg:2-4]()
- [logo/horizontal.svg:2-3]()
- [logo/stacked.svg:2-3]()

---

# Page: Repository Configuration

# Repository Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/OWNERS](.github/OWNERS)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This page documents the repository-level configuration for the Kubeflow meta-repository. As a gateway repository, its configuration is designed to maintain project standards, enforce legal compliance via the Apache 2.0 license, and route community engagement to the appropriate subproject repositories.

## Version Control and IDE Hygiene

The repository maintains a `.gitignore` file to ensure that environment-specific metadata and temporary editor files do not enter the version control system. This configuration targets three primary categories: IDE configurations, OS-generated files, and editor swap files.

| Category | Patterns | Purpose |
| :--- | :--- | :--- |
| **VS Code** | `.vscode/` | Prevents local workspace settings and extensions from being committed [.gitignore:2-2](). |
| **JetBrains** | `.idea/` | Prevents IntelliJ/PyCharm project metadata from being committed [.gitignore:3-3](). |
| **Vim** | `*~`, `*.swp`, `*.swo` | Filters out temporary swap and backup files generated during CLI editing [.gitignore:4-6](). |
| **macOS** | `.DS_Store` | Filters out directory metadata files generated by Finder [.gitignore:9-9](). |

Sources:
- [.gitignore:1-9]()

## Legal and Licensing

The repository is licensed under the **Apache License, Version 2.0**. This license governs the terms and conditions for use, reproduction, and distribution of the work, including derivative works.

Key definitions within the `LICENSE` file include:
*   **Source**: The preferred form for making modifications, including configuration files and documentation [LICENSE:27-29]().
*   **Contribution**: Any work of authorship intentionally submitted to the Licensor for inclusion in the Work [LICENSE:49-54]().
*   **Grant of Copyright License**: Contributors grant a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable license to reproduce and distribute the Work [LICENSE:67-72]().

Sources:
- [LICENSE:1-126]()

## GitHub Metadata and Governance

The `.github/` directory contains critical configuration for project governance and automated issue routing.

### Code Ownership (`.github/OWNERS`)
The `.github/OWNERS` file defines the individuals responsible for approving changes to the repository's GitHub-specific configurations. This follows the standard ownership model used across the Kubeflow ecosystem [.github/OWNERS:1-3]().

*   **Approvers**: Active maintainers with the authority to review and merge PRs affecting this directory, including `kimwnasptd` and `thesuperzapper` [.github/OWNERS:1-3]().
*   **Emeritus Approvers**: Former maintainers who retain recognition but are no longer active in the day-to-day approval process, including `DavidSpek`, `elikatsis`, `StefanoFioravanzo`, and `yanniszark` [.github/OWNERS:4-8]().

Sources:
- [.github/OWNERS:1-8]()

### Issue Routing and Template Configuration
To maintain the modularity of the Kubeflow platform, this repository disables blank issues and uses a configuration file to redirect reporters to the specific subproject repositories where the codebase actually resides.

#### Issue Redirection Logic
The following diagram illustrates how the issue template configuration acts as a traffic controller for the community.

**Issue Routing Data Flow**
```mermaid
graph TD
    User["Contributor/User"] -- "Navigates to /issues/new" --> GitHubUI["GitHubIssueInterface"]
    GitHubUI -- "Reads" --> Config["config.yml"]
    Config -- "blank_issues_enabled: false" --> Disable["DisableGenericIssue"]
    
    subgraph ContactLinks ["External Routing"]
        Config --> Dash["kubeflow/dashboard"]
        Config --> Pipe["kubeflow/pipelines"]
        Config --> Train["kubeflow/trainer"]
        Config --> Katib["kubeflow/katib"]
        Config --> KServe["kserve/kserve"]
    end

    Dash -- "URL" --> DashboardRepo["https://github.com/kubeflow/dashboard/issues"]
    Pipe -- "URL" --> PipelineRepo["https://github.com/kubeflow/pipelines/issues"]
    Train -- "URL" --> TrainerRepo["https://github.com/kubeflow/trainer/issues"]
```

Sources:
- [.github/ISSUE_TEMPLATE/config.yml:1-62]()

### Subproject Mapping Table
The contact links in the configuration file map logical Kubeflow components to their physical GitHub repositories.

| Component | Target Repository URL |
| :--- | :--- |
| **Central Dashboard** | `https://github.com/kubeflow/dashboard/issues` |
| **Profile Controller** | `https://github.com/kubeflow/dashboard/issues` |
| **Pipelines** | `https://github.com/kubeflow/pipelines/issues` |
| **Trainer** | `https://github.com/kubeflow/trainer/issues` |
| **Katib** | `https://github.com/kubeflow/katib/issues` |
| **Hub (Model Registry)** | `https://github.com/kubeflow/hub/issues` |
| **KServe** | `https://github.com/kserve/kserve/issues` |
| **MPI Operator** | `https://github.com/kubeflow/mpi-operator/issues` |
| **Spark Operator** | `https://github.com/kubeflow/spark-operator/issues` |
| **Community Distribution** | `https://github.com/kubeflow/community-distribution/issues` |

**Code Entity to Repository Association**
```mermaid
classDiagram
    class GithubConfig {
        +boolean blank_issues_enabled
        +List contact_links
    }
    class ContactLink {
        +String name
        +String url
        +String about
    }
    GithubConfig "1" -- "*" ContactLink : contains
    
    ContactLink <|-- DashboardLink : "Issues - Kubeflow Platform"
    ContactLink <|-- PipelinesLink : "Issues - Kubeflow Pipelines"
    ContactLink <|-- KServeLink : "Issues - KServe"
    
    DashboardLink : url = "kubeflow/dashboard"
    PipelinesLink : url = "kubeflow/pipelines"
    KServeLink : url = "kserve/kserve"
```

Sources:
- [.github/ISSUE_TEMPLATE/config.yml:11-62]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [OWNERS](OWNERS)
- [README.md](README.md)

</details>



This glossary provides technical definitions for Kubeflow-specific terminology, governance roles, and subproject identifiers. It serves as a reference for onboarding engineers to understand the relationship between conceptual terms and their implementation across the federated repository structure.

### Project Taxonomy

The Kubeflow ecosystem is categorized into distinct layers of distribution and development.

| Term | Definition |
| :--- | :--- |
| **Kubeflow Subproject** | An independently developed component (e.g., Katib, Pipelines) with its own roadmap, maintainers, and repository [README.md:11-12](). |
| **Kubeflow Community Distribution** | The composable, modular collection of subprojects packaged together as a cohesive platform [README.md:12-13](). |
| **Kubeflow Ecosystem** | A broader set of Kubernetes-native projects that integrate with or extend Kubeflow functionality [README.md:13-15](). |
| **Kubeflow Packaged Distribution** | Specific downstream distributions of Kubeflow provided by vendors or cloud providers [README.md:20-21](). |

**Sources:**
- [README.md:11-21]()

---

### Subproject Identifiers

Each subproject is mapped to a specific GitHub repository. The `kubeflow/kubeflow` repository acts as a metadata gateway, routing issues and contributions to these specific entities.

#### Subproject Mapping Diagram
The following diagram maps the logical subproject names to their physical repository destinations as defined in the project's issue routing configuration.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["KubeflowTrainer"]
        B["KubeflowHub"]
        C["Katib"]
        D["KServe"]
        E["CentralDashboard"]
    end

    subgraph "Code Entity Space (Repositories)"
        A_Repo["kubeflow/trainer"]
        B_Repo["kubeflow/hub"]
        C_Repo["kubeflow/katib"]
        D_Repo["kserve/kserve"]
        E_Repo["kubeflow/dashboard"]
    end

    A --> A_Repo
    B --> B_Repo
    C --> C_Repo
    D --> D_Repo
    E --> E_Repo

    style A_Repo font-family:monospace
    style B_Repo font-family:monospace
    style C_Repo font-family:monospace
    style D_Repo font-family:monospace
    style E_Repo font-family:monospace
```

**Sources:**
- [.github/ISSUE_TEMPLATE/config.yml:15-58]()
- [README.md:28-29]()

---

### Governance and Roles

Kubeflow follows a distributed governance model where authority is delegated to specific committees and working groups.

*   **KSC (Kubeflow Steering Committee):** The top-level governing body providing project-wide guidance [README.md:38-38]().
*   **KDC (Kubeflow Distribution Committee):** Oversees the standards and releases of the Community Distribution [README.md:37-37]().
*   **KOC (Kubeflow Outreach Committee):** Manages community engagement and growth [README.md:36-36]().
*   **WG (Working Group):** The primary unit of development; each subproject typically falls under the jurisdiction of a specific WG [README.md:33-34]().
*   **Approver:** An individual with the authority to review and merge code changes. Root-level approvers are defined in the top-level `OWNERS` file as backups for sub-directory owners [OWNERS:1-9]().
*   **Emeritus Approver:** Former maintainers who have transitioned out of active approval duties [OWNERS:11-15]().

**Sources:**
- [README.md:33-38]()
- [OWNERS:1-15]()

---

### System Metadata and Configuration

Terms related to the internal organization of the `kubeflow/kubeflow` repository.

*   **Issue Routing:** The mechanism using `.github/ISSUE_TEMPLATE/config.yml` to prevent "blank issues" and redirect users to subproject-specific trackers [.github/ISSUE_TEMPLATE/config.yml:1-62]().
*   **Fine-grained OWNERS:** The practice of placing `OWNERS` files in specific sub-directories to delegate authority to component specialists rather than relying on global maintainers [OWNERS:1-2]().
*   **Model Registry (Legacy):** The previous name for what is now known as **Kubeflow Hub** [.github/ISSUE_TEMPLATE/config.yml:27-29]().

#### Repository Routing Logic
This diagram illustrates how the `config.yml` logic processes incoming requests to the meta-repository.

```mermaid
flowchart TD
    Start["User creates Issue"] --> CheckBlank{"Is Blank Issue?"}
    CheckBlank -- "Yes (blank_issues_enabled: false)" --> Block["Blocked by GitHub UI"]
    CheckBlank -- "No" --> Route{"Match 'contact_links'?"}
    
    Route -- "Trainer" --> Redirect["Redirect to kubeflow/trainer"]
    Route -- "Pipelines" --> Redirect2["Redirect to kubeflow/pipelines"]
    Route -- "Community" --> Redirect3["Redirect to kubeflow/community"]
    
    subgraph "config.yml Logic"
        CheckBlank
        Route
    end
```

**Sources:**
- [.github/ISSUE_TEMPLATE/config.yml:1-62]()
- [OWNERS:1-2]()
- [README.md:31-41]()