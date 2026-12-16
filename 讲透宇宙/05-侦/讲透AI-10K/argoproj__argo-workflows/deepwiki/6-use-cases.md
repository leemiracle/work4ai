<!-- source: DeepWiki mcp.deepwiki.com · repo argoproj/argo-workflows · page 6 Use Cases · fetched 2026-11-19 -->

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

